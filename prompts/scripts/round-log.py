#!/usr/bin/env python3
"""Validálási kör-napló kezelése — a `validation-report.md` `## Kör N` blokkjai
determinisztikusan, LLM nélkül (07-validate, VD9).

Miért kell: a kör-blokk 90%-a mechanikus (sorszám, időbélyeg, kör-típus,
riport-mappa, lépés-tábla a parancsokkal és darabszámokkal, kapu-exitkódok).
Ha ezt az orchestrátor írja kézzel, az (a) körönként 1-1,5k output token,
(b) instrukció-követésen múlik, hogy egyáltalán elkészül-e, és (c) a teljes
fájl újraírásakor korábbi körök vesznek el. Ez a szkript mindhármat megoldja:
csak hozzáfűz, és csak az UTOLSÓ kör blokkját módosítja.

A riport az embernek szól: gépi napló nincs benne — a bukás-számláló külön
fájlban él (`test-report/<mappa>/failure-counter.json`, a `failure-counter.py`
írja). Egy régebbi riport végén álló gépi napló-szakaszt a szkript a helyén
hagyja, és az új kör-blokkot elé szúrja.

Munkamegosztás:
  - `open`  → a kör ELEJÉN (a tesztek indítása előtt): létrehozza a fájlt, ha
              nincs, megnyitja a `## Kör N` blokkot, és létrehozza a hozzá
              tartozó `round-NN/` mappát (a sorszám így strukturálisan nem
              tud elcsúszni — TR5).
  - `step`  → menet közben: egy lépés = egy sor. A `--start` a lépés indulásakor
              ír egy „elindult, még fut" sort; a lépés befejezésekor ugyanazzal
              a lépés-névvel hívott `step` ezt a sort írja felül (az `Idő` a
              kezdés marad). Egy lépés így sosem kap két sort, és a sorrend a
              végrehajtás sorrendje.
  - `close` → a kör VÉGÉN: lezárja a blokkot (a „Megállapítások" tábla az
              `Állapot` oszloppal, a DoD-tábla, a kör döntésének első mondata), és
              frissíti a fájl fejlécét. Az `Állapot` a kör lezárásakor érvényes:
              `új` / `nyitva` (mindkettő nyitott) / `lezárult` / `nem javítjuk`; a
              javítás után NEM íródik át.
  - `fix`   → a javítás után, a következő kör megnyitása előtt: a lezárt kör
              „Javított tételek" táblája (tételenként: mi változott, mely fájlokban
              — a fájllistát az írás-hatókör kapu `changed` halmaza ellen ellenőrzi),
              és „A kör döntése" kiegészítése a javítókkal és a javítás utáni két kapu
              ítéletével (`--verdict`).

A kör blokkja négy szakasz, mindegyik alatt egy dőlt magyarázó sorral: `Teszt
lépések` → `Megállapítások` (utána a DoD, a jegyzetek) → `Javított tételek` →
`A kör döntése`.
  - `final` → ha a validálás egy már lezárt kör után áll meg: a fejléc
              végállapota és az összegzés, a körök érintése nélkül.

Amit az LLM ad hozzá: a szabad szöveges mezők (mi a baj, a kör döntése,
DoD-indoklás) — minden más gépi forrásból (`run-tests.py --json`,
kapu-exitkódok, a bukás-számláló) jön.

Kilépő kód: 0 = rendben
            1 = használati hiba (hiányzó fájl, nincs nyitott kör, rossz típus,
                PASS-kör nyitott `Must fix` tétellel)
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

from lang_keys import fld, lang, sec, st, ui
import round_report as rr

# Régebbi riportok végén álló gépi napló-szakasz: a szkript nem írja, csak a
# helyén hagyja (az új kör-blokk elé kerül).
_LEGACY_LOG_RE = re.compile(r"^# Validation History\s*$", re.MULTILINE)
_SEC_ROUND = sec("round")
_IN_PROGRESS = st("in_progress").lower()
_TYPE_FULL = st("round_type_full")
_TYPE_LIGHT = st("round_type_light")
_INTERRUPTED = st("round_interrupted")
_STARTED = st("step_started")
ROUND_RE = re.compile(r"^## " + re.escape(_SEC_ROUND) + r" (\d+) —", re.MULTILINE)
# A script által ÍRT tábla-fejlécek is projekt-nyelviek (a szeparátor sor a
# nyelvfüggetlen horgony, az `append_steps` azt keresi).
STEP_TABLE_HEADER = ("| # | " + fld("f_time") + " | " + fld("f_step") + " | " +
                     fld("f_what_ran") + " | " + fld("f_result") + " |")
STEP_TABLE_SEP = "|---|---|---|---|---|"
FINDINGS_HEADER = ("| " + fld("f_an_id") + " | " + fld("f_severity") + " | " +
                   fld("f_what_is_wrong") + " | " + fld("f_state") + " |")
FINDINGS_SEP = "|---|---|---|---|"
FIXED_HEADER = ("| " + fld("f_fixed_item") + " | " + fld("f_what_changed") + " | " +
                fld("f_files") + " |")
FIXED_SEP = "|---|---|---|"
# az `Állapot` zárt értékkészlete (a CLI mindkét nyelv szavát elfogadja)
_NEW, _OPEN, _CLOSED, _WONTFIX = (st("finding_new"), st("finding_open"),
                                  st("finding_closed"), st("finding_wontfix"))
STATE_ALIASES = {
    _NEW: ("új", "uj", "new"),
    _OPEN: ("nyitva", "open"),
    _CLOSED: ("lezárult", "lezarult", "closed"),
    _WONTFIX: ("nem javítjuk", "nem javitjuk", "not fixing", "wontfix", "won't fix"),
}
VERDICT_VALUES = {"write-scope": ("CLEAN", "OUTSIDE"), "contract": ("CLEAN", "REVIEW", "SUSPECT")}
SEVERITIES = {
    st("must_fix"): ("must fix", "must_fix", "mf"),
    st("suggested"): ("suggested", "sg"),
    st("nice_to_have"): ("nice to have", "nice_to_have", "nh"),
}


def split_history(text):
    """(fej, farok) — a farok egy régebbi riport gépi napló-szakasza, ha van."""
    m = _LEGACY_LOG_RE.search(text)
    if not m:
        return text.rstrip("\n") + "\n", ""
    return text[:m.start()], text[m.start():]


def test_report_dir(path):
    """A riport fölötti `test-report/` mappa (a riport a gyökerében vagy egy
    mappa-alkönyvtárában is állhat)."""
    for parent in path.parents:
        if parent.name == "test-report":
            return parent
    return path.parent


def new_file_header(cycle_name, timestamp):
    return (
        f"# {sec('validation_report')} — {cycle_name}\n\n"
        f"**{fld('f_current_status')}:** {_IN_PROGRESS}\n"
        f"**{fld('f_round_count')}:** 0\n"
        f"**{fld('f_last_updated')}:** {timestamp}\n\n"
        f"{ui('vr_round_types_note')}\n\n"
        "---\n\n"
    )


def read_report(path, cycle_name, timestamp):
    if path.exists():
        return path.read_text(encoding="utf-8")
    return new_file_header(cycle_name, timestamp)


def round_numbers(head):
    return [int(m.group(1)) for m in ROUND_RE.finditer(head)]


def last_round_span(head):
    """(start, end) az UTOLSÓ `## Kör N` blokkra a fejben, vagy None. A blokk a
    következő `## ` fejlécig (pl. az Összegzésig) vagy a fej végéig tart."""
    matches = list(ROUND_RE.finditer(head))
    if not matches:
        return None
    start = matches[-1].start()
    nxt = re.search(r"^## (?!#)", head[start + 3:], re.MULTILINE)
    end = start + 3 + nxt.start() if nxt else len(head)
    return start, end



def normalize_final(value):
    """A `--final` érték a projekt nyelvén kerül a fejlécbe — a CLI mindkét nyelv szavát
    elfogadja (`FAIL (megállt)` = `FAIL (stopped)`, `eszkalálva` = `escalated`)."""
    v = (value or "").strip()
    low = v.lower()
    hu = lang() == "hu"
    if low.startswith("fail") and ("megállt" in low or "megallt" in low or "stopped" in low):
        return "FAIL (megállt)" if hu else "FAIL (stopped)"
    if low in ("eszkalálva", "eszkalalva", "escalated"):
        return "eszkalálva" if hu else "escalated"
    return v

def normalize_type(value):
    v = (value or "").strip().lower()
    # A CLI-alakok NYELVFÜGGETLENEK (mindkét nyelv szavait elfogadjuk), a
    # visszaadott — tehát a riportba ÍRT — érték viszont projekt-nyelvi.
    if v in ("teljes", "teljes kör", "full", "full round"):
        return _TYPE_FULL
    if v in ("gyors", "gyors kör", "quick", "quick round", "könnyű", "konnyu", "light"):
        return _TYPE_LIGHT
    return None


def normalize_severity(value):
    v = (value or "").strip().lower()
    for label, aliases in SEVERITIES.items():
        if v == label.lower() or v in aliases:
            return label
    return None


def update_header(head, status=None, rounds=None, timestamp=None):
    if status is not None:
        head = re.sub(r"^\*\*" + re.escape(fld("f_current_status")) + r":\*\*.*$",
                      f"**{fld('f_current_status')}:** {status}", head, count=1,
                      flags=re.MULTILINE)
    if rounds is not None:
        head = re.sub(r"^\*\*" + re.escape(fld("f_round_count")) + r":\*\*.*$",
                      f"**{fld('f_round_count')}:** {rounds}", head, count=1,
                      flags=re.MULTILINE)
    if timestamp is not None:
        head = re.sub(r"^\*\*" + re.escape(fld("f_last_updated")) + r":\*\*.*$",
                      f"**{fld('f_last_updated')}:** {timestamp}", head, count=1,
                      flags=re.MULTILINE)
    return head


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def resolve_round_base(args, path):
    """A kör-mappák alapja: a megadott `--round-base`, különben a riport mappája
    (`test-report/<mappa>/validation-report.md` → `<mappa>`), különben `validate`."""
    if not args.round_base:
        args.round_base = rr.base_of_report(path)
    return args.round_base


def cmd_open(args):
    path = Path(args.report_file)
    tr_dir = test_report_dir(path)
    resolve_round_base(args, path)
    cycle_name = args.cycle_name or tr_dir.parent.name
    rtype = normalize_type(args.type)
    if rtype is None:
        print("HIBA: a --type értéke teljes (full) vagy gyors (quick) lehet.", file=sys.stderr)
        return 1

    text = read_report(path, cycle_name, args.timestamp)
    head, history = split_history(text)

    numbers = round_numbers(head)
    if numbers and args.reuse_open and f"— {_IN_PROGRESS}" in head[last_round_span(head)[0]:]:
        n = numbers[-1]
        print(f"{_SEC_ROUND} {n} már nyitva — újranyitás kihagyva.")
    else:
        n = (max(numbers) if numbers else 0) + 1
        reval = revalidation_sentence(args)
        block = (
            f"## {_SEC_ROUND} {n} — {args.timestamp} — {rtype} — {_IN_PROGRESS}\n\n"
            f"**{fld('f_trigger')}:** {args.trigger}\n"
            f"**{fld('f_report_folder')}:** `test-report/{args.round_base}/round-{n:02d}/`\n"
            + (f"**{fld('f_revalidation')}:** {reval}\n" if reval else "") + "\n"
            f"### {sec('round_steps')}\n\n"
            f"{ui('vr_explain_steps')}\n\n"
            f"{STEP_TABLE_HEADER}\n{STEP_TABLE_SEP}\n\n"
        )
        head = head.rstrip("\n") + "\n\n" + block
        head = update_header(head, status=_IN_PROGRESS, rounds=n, timestamp=args.timestamp)
        if reval:
            head = set_header_line(head, fld("f_revalidation"), reval)

    round_dir = tr_dir / args.round_base / f"round-{n:02d}"
    round_dir.mkdir(parents=True, exist_ok=True)
    write(path, head + history)

    print(f"{_SEC_ROUND} {n} megnyitva ({rtype}).")
    print(f"{fld('f_report_folder')}: {round_dir}")
    print(f"round-subdir: test-report/{args.round_base}/round-{n:02d}")
    return 0


def revalidation_sentence(args):
    """Az újravalidálás oka egy mondatban (a `--revalidation` hibaleírás bedolgozása
    után), vagy None."""
    if not getattr(args, "revalidation", None):
        return None
    drift = (ui("vr_revalidation_drift").format(drift=args.revalidation_drift)
             if getattr(args, "revalidation_drift", None) else "")
    return ui("vr_revalidation").format(path=args.revalidation, drift=drift)


def set_header_line(head, field, value):
    """A fájl-fejléc `**<mező>:**` sora (felülírja, vagy az `Utolsó frissítés` után beszúrja)."""
    rx = re.compile(r"^\*\*" + re.escape(field) + r":\*\*.*$", re.MULTILINE)
    line = f"**{field}:** {value}"
    first_round = ROUND_RE.search(head)
    limit = first_round.start() if first_round else len(head)
    m = rx.search(head, 0, limit)
    if m:
        return head[:m.start()] + line + head[m.end():]
    anchor = re.search(r"^\*\*" + re.escape(fld("f_last_updated")) + r":\*\*.*$", head, re.MULTILINE)
    if anchor and anchor.start() < limit:
        return head[:anchor.end()] + "\n" + line + head[anchor.end():]
    return head


def parse_step(raw):
    """'10:32|gyors tesztek|npm test|✓ minden gyors teszt átment — 43 passed' → 4 mező."""
    parts = [p.strip() for p in raw.split("|")]
    while len(parts) < 4:
        parts.append("—")
    return parts[:4]


def skip_rows(values):
    """`--skip-category 'e2e|nincs VPN ebben a körben'` → kihagyott lépés-sor.

    A kör-lefedettség kapuja (RUN1) ezt a sort olvassa felmentésként: a lépés
    neve a kategória, az eredmény `kihagyva — <indok>`. Indok nélkül nem ír."""
    out = []
    for raw in values or []:
        cat, _, reason = raw.partition("|")
        cat, reason = cat.strip(), reason.strip()
        if not cat or not reason:
            print(f"HIBA: a --skip-category alakja 'kategória|indok' (kaptam: {raw!r}).",
                  file=sys.stderr)
            return None
        out.append(f"—|{fld('f_test_category')}: `{cat}`|—|{st('skipped')} — {reason}")
    return out


def _fmt_cmd(cmd):
    return f"`{cmd}`" if cmd not in ("—", "") and not cmd.startswith("`") else cmd


def append_steps(block, steps, start=False):
    """Lépés-sorok a nyitott kör táblájába — egy lépés = egy sor.

    Ha a táblában már áll ugyanilyen nevű, „elindult, még fut" eredményű sor, a
    szkript azt írja felül (a sorszám és az `Idő` — a kezdés — marad)."""
    if not steps:
        return block
    lines = block.split("\n")
    try:
        sep_idx = lines.index(STEP_TABLE_SEP)
    except ValueError:
        print("HIBA: a nyitott körben nincs lépés-tábla (sérült blokk).", file=sys.stderr)
        return None
    for raw in steps:
        end = sep_idx + 1
        while end < len(lines) and lines[end].startswith("|"):
            end += 1
        t, name, cmd, result = parse_step(raw)
        if start:
            result = _STARTED
        replaced = False
        for idx in range(sep_idx + 1, end):
            cells = [c.strip() for c in lines[idx].strip().strip("|").split("|")]
            # A kategória-lépés neve a befejezéskor `(környezet · fázis)` utótagot kap — az
            # „elindult" sort az utótag előtti névre is illesztjük, különben árván maradna.
            if (len(cells) >= 5 and cells[4] == _STARTED and not start
                    and cells[2].split(" (")[0] == name.split(" (")[0]):
                new_cmd = _fmt_cmd(cmd) if cmd not in ("—", "") else cells[3]
                lines[idx] = f"| {cells[0]} | {cells[1]} | {name} | {new_cmd} | {result} |"
                replaced = True
                break
        if not replaced:
            number = end - sep_idx
            lines[end:end] = [f"| {number} | {t} | {name} | {_fmt_cmd(cmd)} | {result} |"]
    return "\n".join(lines)


def cmd_step(args):
    path = Path(args.report_file)
    if not path.exists():
        print(f"HIBA: nincs ilyen fájl: {path}", file=sys.stderr)
        return 1
    head, history = split_history(path.read_text(encoding="utf-8"))
    span = last_round_span(head)
    if span is None:
        print("HIBA: nincs megnyitott kör — előbb futtasd az `open` alparancsot.", file=sys.stderr)
        return 1
    start, end = span
    block = head[start:end]
    if f"— {_IN_PROGRESS}" not in block.split("\n")[0]:
        print("HIBA: az utolsó kör már le van zárva — lépés-sor csak nyitott körbe kerülhet.",
              file=sys.stderr)
        return 1
    skips = skip_rows(args.skip_category)
    if skips is None:
        return 1
    steps = list(args.step or [])
    if not steps and not skips:
        print("HIBA: adj meg legalább egy --step vagy --skip-category értéket.", file=sys.stderr)
        return 1
    block = append_steps(block, steps, start=args.start)
    if block is None:
        return 1
    block = append_steps(block, skips)
    write(path, head[:start] + block + head[end:] + history)
    print(f"{len(steps) + len(skips)} lépés-sor rögzítve.")
    return 0


def _review_link(report_path, tr_dir, round_base, n, fname=rr.REVIEW_FILE):
    target = tr_dir / round_base / f"round-{n:02d}" / fname
    rel = os.path.relpath(target, report_path.parent).replace(os.sep, "/")
    label = "review" if fname == rr.REVIEW_FILE else fname.rsplit(".", 1)[0]
    return f"([{label}]({rel}))"


def normalize_state(value):
    """Az `Állapot` (a `--finding` 4. mezője) → (állapot, a „ — ” utáni megjegyzés);
    az állapot None, ha a szó nincs a zárt értékkészletben."""
    raw = (value or "").strip()
    word, _, note = raw.partition(" — ")
    low = word.strip().lower()
    for state, aliases in STATE_ALIASES.items():
        if low == state.lower() or low in aliases:
            return state, note.strip()
    return None, note.strip()


def previous_findings(head, before):
    """Az előző lezárt kör „Megállapítások” táblája: {azonosító: sor} (a `before`
    pozíció előtti utolsó lezárt kör)."""
    prev = [r for r in rr.rounds(head[:before]) if not rr.is_open_round(r)]
    return {row["id"]: row for row in rr.findings(prev[-1]["block"])} if prev else {}


def build_findings(args, report_path, tr_dir, n, prev):
    """A „Megállapítások” tábla sorai + a nyitott `Must fix` tételek listája.

    Az `Állapot`: `új` (a kör találta) · `nyitva` (az előző kör nyitott tétele, most
    is bukik — csak ehhez tartozik az „egymás után N. bukás” számláló) · `lezárult`
    · `nem javítjuk` (indokkal; `Must fix` nem kaphatja). Ha a 4. mező üres, `új` vagy
    `nyitva`, a szkript az előző kör táblájából dönti el, melyik."""
    runs = rr.load_counter(tr_dir / args.round_base / "failure-counter.json")
    rows, open_mf = [], []
    for raw in args.finding:
        parts = [p.strip() for p in raw.split("|")]
        while len(parts) < 4:
            parts.append("")
        fid, sev_raw, what, fate = parts[0].strip("`"), parts[1], parts[2], parts[3]
        sev = normalize_severity(sev_raw)
        if not fid or sev is None or not what:
            print(f"HIBA: a --finding alakja 'azonosító|súlyosság|mi a baj|állapot' — "
                  f"a súlyosság {st('must_fix')} / {st('suggested')} / {st('nice_to_have')} "
                  f"(kaptam: {raw!r}).", file=sys.stderr)
            return None, None
        state, note = normalize_state(fate) if fate else (_NEW, "")
        if state is None:
            print(f"HIBA: {fid}: ismeretlen állapot {fate!r} — az érvényes értékek: "
                  f"{_NEW} · {_OPEN} · {_CLOSED} — <mi változott> · {_WONTFIX} — <indok>.",
                  file=sys.stderr)
            return None, None
        if state in (_NEW, _OPEN):
            # új vagy nyitva: az előző kör táblája dönt (nem a hívó emlékezete)
            state = _OPEN if (fid in prev and rr.is_open(prev[fid])) else _NEW
        if state == _WONTFIX:
            if sev == st("must_fix"):
                print(f"HIBA: {fid} {st('must_fix')} — nem kaphat „{_WONTFIX}” állapotot.",
                      file=sys.stderr)
                return None, None
            if not note:
                print(f"HIBA: {fid}: a „{_WONTFIX}” állapothoz indok kell: "
                      f"'{fid}|{sev}|<mi a baj>|{_WONTFIX} — <indok>'.", file=sys.stderr)
                return None, None
        if rr.REVIEW_ID_RE.fullmatch(fid):
            what = f"{what} {_review_link(report_path, tr_dir, args.round_base, n)}"
        elif rr.TEST_REVIEW_ID_RE.fullmatch(fid):
            what = (f"{what} "
                    f"{_review_link(report_path, tr_dir, args.round_base, n, rr.TEST_REVIEW_FILE)}")
        if state == _WONTFIX:
            what = f"{what} — {_WONTFIX}: {note}"   # az indok a cella végén
            note = ""
        cell = state
        if state == _OPEN and sev == st("must_fix"):
            count = rr.consecutive_failures(runs, fid) + 1
            cell = f"{_OPEN} — {ui('vr_fail_in_row').format(n=count)}"
        elif state == _CLOSED and note:
            cell = f"{_CLOSED} — {note}"
        if sev == st("must_fix") and state in (_NEW, _OPEN):
            open_mf.append((fid, state))
        rows.append(f"| {fid} | {sev} | {what} | {cell} |")
    return rows, open_mf


def build_sections(args, findings_rows):
    out = []
    if findings_rows:
        out.append(f"### {sec('round_findings')}\n")
        out.append(ui("vr_explain_findings") + "\n")
        out.append(FINDINGS_HEADER)
        out.append(FINDINGS_SEP)
        out.extend(findings_rows)
        out.append("")
    if args.dod:
        out.append(f"### {sec('definition_of_done')}\n")
        out.append(f"| ID | {fld('f_result')} | {fld('f_reason')} |")
        out.append("|---|---|---|")
        for raw in args.dod:
            parts = [p.strip() for p in raw.split("|")]
            while len(parts) < 3:
                parts.append("—")
            out.append(f"| {parts[0]} | {parts[1]} | {parts[2]} |")
        out.append("")
    if args.note:
        out.append(f"### {sec('notes')}\n")
        for line in args.note:
            out.append(f"- {line}")
        out.append("")
    out.append(f"### {sec('round_verdict')}\n")
    out.append(ui("vr_explain_verdict") + "\n")
    out.append(args.decision or "—")
    out.append("")
    return "\n".join(out)


def rebuild_summary(head):
    """`## <Összegzés>` újragenerálása a körök fejléceiből (gépi adat)."""
    rounds = [r for r in rr.rounds(head) if not rr.is_open_round(r)]
    if not rounds:
        return head
    total = len(rounds)
    full = sum(1 for r in rounds if r["type"] == "full")
    light = sum(1 for r in rounds if r["type"] == "light")
    last = rounds[-1]["header"].rsplit(" — ", 1)[-1].strip()
    summary = (
        f"## {sec('closing_summary')}\n\n"
        f"- **{fld('f_final_result')}:** {last} — {ui('vr_after_rounds').format(n=total)}\n"
        f"- **{fld('f_rounds')}:** "
        f"{ui('vr_rounds_split').format(total=total, full=full, light=light)}\n"
    )
    head = re.sub(r"\n## " + re.escape(sec("closing_summary")) + r"\n.*?(?=\n## |\Z)",
                  "\n", head, flags=re.DOTALL)
    # A lezárt kör-blokk már `---`-re végződik: ne tegyünk elé még egyet.
    head = head.rstrip("\n")
    if head.endswith("---"):
        head = head[:-3].rstrip("\n")
    return head + "\n\n---\n\n" + summary + "\n"


def _row_cells(line):
    if not line.startswith("|"):
        return []
    return [c.strip() for c in line.strip().strip("|").split("|")]


def cmd_close(args):
    path = Path(args.report_file)
    if not path.exists():
        print(f"HIBA: nincs ilyen fájl: {path}", file=sys.stderr)
        return 1
    tr_dir = test_report_dir(path)
    resolve_round_base(args, path)
    head, history = split_history(path.read_text(encoding="utf-8"))
    span = last_round_span(head)
    if span is None:
        print("HIBA: nincs megnyitott kör — a `## Kör N` blokk hiányzik.", file=sys.stderr)
        return 1
    start, end = span
    block = head[start:end]
    if f"— {_IN_PROGRESS}" not in block.split("\n")[0]:
        print("FIGYELEM: az utolsó kör már le van zárva — a blokk felülírás nélkül marad.",
              file=sys.stderr)
        return 1
    n = round_numbers(head)[-1]

    result = {"PASS": "PASS", "FAIL": "FAIL", "INTERRUPTED": _INTERRUPTED}[args.result]
    rows, open_mf = build_findings(args, path, tr_dir, n, previous_findings(head, start))
    if rows is None:
        return 1
    if args.result == "PASS" and open_mf:
        print("HIBA: PASS-kör nem tartalmazhat nyitott " + st("must_fix") + " tételt: "
              + ", ".join(f"{i} ({state})" for i, state in open_mf) + " — a kör FAIL. "
              f"Ha a tétel ebben a körben lezárult, a 4. mező: "
              f"'{open_mf[0][0]}|{st('must_fix')}|<mi a baj>|{_CLOSED} — <mi változott>'; "
              f"a 4. mező nélkül (vagy `{_NEW}` / `{_OPEN}` értékkel) a tétel nyitott.",
              file=sys.stderr)
        return 1
    if args.result == "FAIL" and not open_mf:
        print("HIBA: FAIL-körhöz legalább egy nyitott " + st("must_fix") + " tétel kell "
              "(--finding 'azonosító|Must fix|mi a baj').", file=sys.stderr)
        return 1

    skips = skip_rows(args.skip_category)
    if skips is None:
        return 1
    block = append_steps(block, list(args.step or []) + skips) if (args.step or skips) else block
    if block is None:
        return 1
    if f"| {_STARTED} |" in block and args.result != "INTERRUPTED":
        names = [c[2] for c in (_row_cells(l) for l in block.splitlines())
                 if len(c) >= 5 and c[4] == _STARTED]
        print(f"HIBA: maradt „{_STARTED}” lépés-sor ({', '.join(names)}) — a lépés eredménye "
              f"nem került be. Írd be a `step` paranccsal, UGYANAZZAL a lépés-névvel, mint az "
              f"indításkor (a szkript a név alapján írja felül az „{_STARTED}” sort); a kör "
              "ezután zárható.", file=sys.stderr)
        return 1
    # Az újravalidálás oka (a kör megnyitásakor rögzítve) a döntés első mondata lesz
    reval_rx = re.compile(r"^\*\*" + re.escape(fld("f_revalidation")) + r":\*\*[ \t]*(.*)\n", re.MULTILINE)
    m = reval_rx.search(block)
    if m:
        block = block[:m.start()] + block[m.end():]
        args.decision = m.group(1).strip() + (" " + args.decision if args.decision else "")
    lines = block.rstrip("\n").split("\n")
    lines[0] = re.sub(r"— " + re.escape(_IN_PROGRESS) + r"$", f"— {result}", lines[0])
    # A kör típusa a BLOKK fejlécéből jön, még a fej átírása előtt: az `update_header`
    # megváltoztatja a fej hosszát, így a `start` eltolás utána már elcsúszott.
    rtype = "teljes" if f"— {_TYPE_FULL} —" in lines[0] else "gyors"
    block = "\n".join(lines) + "\n\n" + build_sections(args, rows) + "\n---\n\n"

    head = head[:start] + block + head[end:].lstrip("\n")
    status = {"PASS": "PASS", "FAIL": _IN_PROGRESS, "INTERRUPTED": _IN_PROGRESS}[args.result]
    if args.result == "PASS" and rtype != "teljes":
        status = _IN_PROGRESS     # egy zöld gyors kör nem validálás: a megerősítő teljes kör még hátra van
    if args.final:
        status = normalize_final(args.final)
    head = update_header(head, status=status, rounds=n, timestamp=args.timestamp)
    if args.summary or args.result == "PASS" or args.final:
        head = rebuild_summary(head)

    write(path, head.rstrip("\n") + "\n" + ("\n" + history if history else ""))
    print(f"{_SEC_ROUND} {n} lezárva — {result}.")
    if args.result == "INTERRUPTED":
        return 0
    return record_counter(args, tr_dir, rtype, [i for i, _ in open_mf])


def record_counter(args, tr_dir, rtype, items):
    """A lezárt kör bejegyzése a bukás-számlálóba (`failure-counter.json`), a
    `failure-counter.py`-jal — ugyanazokkal az adatokkal, amelyekből a kör blokkja
    készült. Egy hívás: a lezárás és a könyvelés nem válhat el egymástól (a CI
    verdiktje a számlálóból jön, egy elmaradt bejegyzés a kész kört is elveszítené).
    Kilépő kód: a számlálóé (0 · 1 hibás hívás · 3 elfogyott a javítási kísérlet ·
    4 visszatérő hiba)."""
    counter = Path(__file__).resolve().parent / "failure-counter.py"
    cmd = [sys.executable, str(counter), str(tr_dir.parent), "--folder", args.round_base,
           "--result", args.result, "--round-type", rtype, "--timestamp", args.timestamp]
    for item in items:
        cmd += ["--failed-item", item]
    if args.result == "FAIL" and args.decision:
        cmd += ["--details", args.decision]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    sys.stdout.write(res.stdout)
    sys.stderr.write(res.stderr)
    return res.returncode


def parse_verdict(raw):
    """'write-scope=CLEAN;contract=REVIEW' → {'write-scope': 'CLEAN', 'contract': 'REVIEW'}
    (zárt értékkészlet), vagy None."""
    out = {}
    for part in (raw or "").split(";"):
        key, _, value = part.partition("=")
        key, value = key.strip().lower(), value.strip().upper()
        if key not in VERDICT_VALUES or value not in VERDICT_VALUES[key]:
            return None
        out[key] = value
    return out if set(out) == set(VERDICT_VALUES) else None


def _norm_path(path):
    path = path.strip().strip("`").replace("\\", "/")
    return path[2:] if path.startswith("./") else path


def load_changed(scope_json):
    """Az írás-hatókör kapu `--compare --json` kimenetének `changed` halmaza."""
    import json
    try:
        data = json.loads(Path(scope_json).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return {_norm_path(c) for c in data.get("changed", [])}


def cmd_fix(args):
    """A lezárt kör „Javított tételek” táblája és a döntés kiegészítése a javítás után.

    Tételenként egy sor (`--item 'azonosító|mi változott|fájl1, fájl2'`; a nem
    tételhez kötött változás az `egyéb` sora, indokkal). A fájllistát az írás-hatókör
    kapu `changed` halmaza ellen ellenőrzi (`--scope-json`): a megnevezett fájlnak
    változnia kellett, és minden változott fájl — a ciklus `test-report/` mappáján
    kívül — legalább egy tételhez tartozik. Az `Állapot` cellát NEM írja át."""
    path = Path(args.report_file)
    if not path.exists():
        print(f"HIBA: nincs ilyen fájl: {path}", file=sys.stderr)
        return 1
    head, history = split_history(path.read_text(encoding="utf-8"))
    span = last_round_span(head)
    if span is None:
        print("HIBA: nincs kör a riportban.", file=sys.stderr)
        return 1
    start, end = span
    block = head[start:end]
    if f"— {_IN_PROGRESS}" in block.split("\n")[0]:
        print("HIBA: az utolsó kör még nyitva van — a javítás a lezárt kör után jön "
              "(előbb `close`).", file=sys.stderr)
        return 1

    known = {r["id"]: r for r in rr.findings(block)}
    other = st("fixed_other")
    other_words = {other.lower(), "egyéb", "egyeb", "other"}

    # ── nem javítjuk (Suggested / Nice to have) — a javítás előtti döntés ──
    wont = {}
    for raw in args.wontfix:
        fid, _, reason = raw.partition("|")
        if not fid.strip() or not reason.strip():
            print(f"HIBA: a --wontfix alakja 'azonosító|indok' (kaptam: {raw!r}).", file=sys.stderr)
            return 1
        wont[fid.strip()] = reason.strip()

    # ── a javított tételek ──
    items = []
    for raw in args.item:
        parts = [x.strip() for x in raw.split("|")]
        # opcionális 4. mező: a javító ágens ok-diagnózisa (`OK: ellenőrzött — <bizonyíték>` /
        # `OK: feltevés`) — a „mi változott” cella végére kerül, hogy a riportból látszódjon
        if len(parts) == 4 and parts[3]:
            parts = [parts[0], f"{parts[1]} ({parts[3]})", parts[2]]
        if len(parts) != 3 or not all(parts):
            print(f"HIBA: az --item alakja 'azonosító|mi változott|fájl1, fájl2[|OK: …]' "
                  f"(a nem tételhez kötött változás: '{other}|<indok>|<fájlok>') — kaptam: {raw!r}.",
                  file=sys.stderr)
            return 1
        fid = parts[0].strip("`")
        files = [_norm_path(f) for f in parts[2].split(",") if f.strip()]
        is_other = fid.lower() in other_words
        if not is_other and fid not in known:
            print(f"HIBA: {fid} nincs a kör „{sec('round_findings')}” táblájában.", file=sys.stderr)
            return 1
        items.append((other if is_other else fid, parts[1], files))
    unknown = [f for f in wont if f not in known]
    if unknown:
        print("HIBA: ezek nincsenek a kör „" + sec("round_findings") + "” táblájában: "
              + ", ".join(unknown), file=sys.stderr)
        return 1
    if not items and not wont:
        print("HIBA: adj meg legalább egy --item (vagy --wontfix) értéket.", file=sys.stderr)
        return 1

    if items:
        verdict = parse_verdict(args.verdict)
        if verdict is None:
            print("HIBA: a javítás után a két kapu ítélete kötelező: --verdict "
                  "'write-scope=<CLEAN|OUTSIDE>;contract=<CLEAN|REVIEW|SUSPECT>' "
                  f"(kaptam: {args.verdict!r}).", file=sys.stderr)
            return 1
        if not args.fixer:
            print("HIBA: add meg, ki javított: --fixer implement-fixer / --fixer review-fixer "
                  "(többször megadható).", file=sys.stderr)
            return 1
        if not args.scope_json:
            print("HIBA: a fájllista ellenőrzéséhez kell az írás-hatókör kapu kimenete: "
                  "--scope-json <round-NN>/scope-after.json (`write-scope-check.py --compare … "
                  "--json …`).", file=sys.stderr)
            return 1
        changed = load_changed(args.scope_json)
        if changed is None:
            print(f"HIBA: a {args.scope_json} nem olvasható (a `write-scope-check.py --compare "
                  "--json` kimenete kell).", file=sys.stderr)
            return 1
        named = {f for _, _, files in items for f in files}
        not_changed = sorted(f for f in named if f not in changed)
        if not_changed:
            print("HIBA: a javítás jelentése olyan fájlt nevez meg, amely nem változott: "
                  + ", ".join(not_changed), file=sys.stderr)
            return 1
        cycle_rel = _cycle_rel_of(path)
        exempt = (cycle_rel + "/test-report/") if cycle_rel else None
        uncovered = sorted(c for c in changed
                           if c not in named and not (exempt and c.startswith(exempt)))
        if uncovered:
            print("HIBA: ezek a fájlok változtak, de egyetlen tétel sem nevezi meg őket: "
                  + ", ".join(uncovered) + f" — rendeld őket egy tételhez, vagy egy "
                  f"'{other}|<indok>|<fájlok>' sorhoz.", file=sys.stderr)
            return 1

    lines = block.split("\n")
    for idx, line in enumerate(lines):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 4 or cells[0] not in wont:
            continue
        if normalize_severity(cells[1]) == st("must_fix"):
            print(f"HIBA: {cells[0]} {st('must_fix')} — nem hagyható javítatlanul.", file=sys.stderr)
            return 1
        cells[2] = f"{cells[2]} — {_WONTFIX}: {wont[cells[0]]}"
        cells[3] = _WONTFIX
        lines[idx] = "| " + " | ".join(cells) + " |"
    block = "\n".join(lines)

    if items:
        rows = [f"| {fid} | {what} | {', '.join(f'`{f}`' for f in files)} |"
                for fid, what, files in items]
        title = f"### {sec('round_fixed_items')}"
        verdict_title = f"### {sec('round_verdict')}"
        if title in block:
            # egy második javító menet: a sorok a meglévő tábla végére
            pos = block.index(title)
            nxt = re.search(r"^###? ", block[pos + len(title):], re.MULTILINE)
            ins = pos + len(title) + (nxt.start() if nxt else len(block) - pos - len(title))
            block = block[:ins].rstrip("\n") + "\n" + "\n".join(rows) + "\n\n" + block[ins:]
        else:
            section = (f"{title}\n\n{ui('vr_explain_fixed')}\n\n{FIXED_HEADER}\n{FIXED_SEP}\n"
                       + "\n".join(rows) + "\n\n")
            pos = block.find(verdict_title)
            block = (block[:pos] + section + block[pos:]) if pos != -1 else \
                block.rstrip("\n") + "\n\n" + section
        sentence = (ui("vr_fixed_by").format(fixers=", ".join(dict.fromkeys(args.fixer))) + " "
                    + ui("vr_gates_after_fix").format(ws=verdict["write-scope"], cg=verdict["contract"]))
        pos = block.find(verdict_title)
        if pos != -1:
            tail = block[pos:]
            sep = tail.rfind("\n---")
            body_end = pos + (sep if sep != -1 else len(tail))
            block = block[:body_end].rstrip("\n") + " " + sentence + "\n" + block[body_end:]

    head = head[:start] + block + head[end:]
    write(path, head + history)
    print(f"{_SEC_ROUND} {round_numbers(head)[-1]} — {sec('round_fixed_items')} rögzítve "
          f"({len(items)} sor, {len(wont)} nem javítjuk).")
    return 0


def _cycle_rel_of(report_path):
    """A riporthoz tartozó ciklus mappája a git-gyökérhez képest (`specs/cycle-…`), vagy None."""
    tr = test_report_dir(report_path.resolve())
    cycle = tr.parent
    for parent in cycle.parents:
        if (parent / ".git").exists():
            try:
                return cycle.relative_to(parent).as_posix()
            except ValueError:
                return None
    return None


def cmd_final(args):
    """A fázis végállapota egy már lezárt kör után (pl. a számláló megállást jelzett):
    a fejléc és az `## Összegzés` újragenerálása, a körök érintése nélkül."""
    path = Path(args.report_file)
    if not path.exists():
        print(f"HIBA: nincs ilyen fájl: {path}", file=sys.stderr)
        return 1
    head, history = split_history(path.read_text(encoding="utf-8"))
    span = last_round_span(head)
    if span is None or f"— {_IN_PROGRESS}" in head[span[0]:span[1]].split("\n")[0]:
        print("HIBA: nincs lezárt utolsó kör — előbb `close`.", file=sys.stderr)
        return 1
    head = update_header(head, status=normalize_final(args.final), timestamp=args.timestamp)
    head = rebuild_summary(head)
    write(path, head.rstrip("\n") + "\n" + ("\n" + history if history else ""))
    print(f"végállapot rögzítve: {normalize_final(args.final)}")
    return 0


def _force_utf8_output():
    """Windows-kompatibilitás: a konzol örökölt kódlapja (cp852 / cp1250 / cp1252)
    nem tudja megjeleníteni a kimenet tipográfiai és ékezetes karaktereit (✓, ✗, —, ő),
    és a `print()` ilyenkor `UnicodeEncodeError`-t dob. Ez azért veszélyes, mert a
    kivétel AZUTÁN keletkezne, hogy a szkript a fájlműveletet már elvégezte: a hívó
    ágens hibás kilépő kódot látna egy sikeres művelet után. Ezért a kimenetet
    UTF-8-ra kapcsoljuk, hibatűrő módban (Python 3.7+; régebbin csendben kimarad)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

def main():
    _force_utf8_output()
    parser = argparse.ArgumentParser(
        description="A validation-report.md kör-blokkjainak determinisztikus kezelése (VD9).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_open = sub.add_parser("open", help="új kör megnyitása + round-NN mappa létrehozása")
    p_open.add_argument("report_file")
    p_open.add_argument("--type", required=True, help="teljes (full) | gyors (quick)")
    p_open.add_argument("--timestamp", required=True, help="YYYY-MM-DD HH:MM")
    p_open.add_argument("--trigger", default="07-validate",
                        help="mi indította a kört (első futás / a N. javítás után / megerősítő kör)")
    p_open.add_argument("--round-base", default=None,
                        help="a kör-mappák alapja (alap: a riport mappája — validate vagy pr-validate)")
    p_open.add_argument("--cycle-name", default=None)
    p_open.add_argument("--reuse-open", action="store_true",
                        help="ha az utolsó kör még nyitva van, ne nyisson újat (folytatás)")
    p_open.add_argument("--revalidation", default=None,
                        help="a bedolgozott hibaleírás útja (pl. dev-test/failed-validation-01.md) — "
                             "a riport fejlécébe és a kör döntésének első mondatába")
    p_open.add_argument("--revalidation-drift", default=None,
                        help="a bedolgozáskor beépült drift (drift-NN), ha volt")
    p_open.set_defaults(func=cmd_open)

    p_step = sub.add_parser("step", help="lépés-sor a nyitott körhöz (egy lépés = egy sor)")
    p_step.add_argument("report_file")
    p_step.add_argument("--step", action="append", default=[],
                        help="'idő|lépés|parancs|eredmény' — többször megadható")
    p_step.add_argument("--start", action="store_true",
                        help="a lépés indulása: „elindult, még fut” sor, amelyet a befejezéskor "
                             "ugyanazzal a lépés-névvel hívott step felülír")
    p_step.add_argument("--skip-category", action="append", default=[],
                        help="'kategória|indok' — egy tudatosan kihagyott teszt-kategória sora")
    p_step.set_defaults(func=cmd_step)

    p_close = sub.add_parser("close", help="a nyitott kör lezárása")
    p_close.add_argument("report_file")
    p_close.add_argument("--result", required=True, choices=["PASS", "FAIL", "INTERRUPTED"])
    p_close.add_argument("--timestamp", required=True)
    p_close.add_argument("--round-base", default=None,
                         help="a kör-mappák alapja (alap: a riport mappája — validate vagy pr-validate)")
    p_close.add_argument("--step", action="append", default=[])
    p_close.add_argument("--skip-category", action="append", default=[])
    p_close.add_argument("--finding", action="append", default=[],
                         help="'azonosító|súlyosság|mi a baj (fájl:sor)|állapot' — a "
                              "súlyosság Must fix / Suggested / Nice to have; az állapot "
                              "új · nyitva · lezárult — <mi változott> · nem javítjuk — <indok>; "
                              "elhagyva (vagy új / nyitva) az előző kör táblája dönti el, "
                              "új-e vagy nyitva")
    p_close.add_argument("--dod", action="append", default=[],
                         help="'DoD-01|✓|indoklás'")
    p_close.add_argument("--note", action="append", default=[])
    p_close.add_argument("--decision", default=None)
    p_close.add_argument("--summary", action="store_true", help="`## Összegzés` újragenerálása")
    p_close.add_argument("--final", default=None,
                         help="a fázis végállapota a fejlécbe: 'PASS' | 'FAIL (megállt)' | 'eszkalálva'")
    p_close.set_defaults(func=cmd_close)

    p_fix = sub.add_parser("fix", help="a lezárt kör „Javított tételek” táblája + a döntés kiegészítése")
    p_fix.add_argument("report_file")
    p_fix.add_argument("--item", action="append", default=[],
                       help="'azonosító|mi változott|fájl1, fájl2' — tételenként egy (a nem tételhez "
                            "kötött változás: 'egyéb|indok|fájlok')")
    p_fix.add_argument("--fixer", action="append", default=[],
                       help="a javító ágens neve (implement-fixer / review-fixer; többször megadható)")
    p_fix.add_argument("--verdict", default=None,
                       help="'write-scope=<CLEAN|OUTSIDE>;contract=<CLEAN|REVIEW|SUSPECT>' — a két "
                            "kapu ítélete a javítás után")
    p_fix.add_argument("--scope-json", default=None,
                       help="a `write-scope-check.py --compare … --json` kimenete (a `changed` halmaz)")
    p_fix.add_argument("--wontfix", action="append", default=[],
                       help="'azonosító|indok' — Suggested / Nice to have tétel, amelyet nem javítunk")
    p_fix.set_defaults(func=cmd_fix)

    p_final = sub.add_parser("final", help="a fázis végállapota egy már lezárt kör után")
    p_final.add_argument("report_file")
    p_final.add_argument("--final", required=True,
                         help="'PASS' | 'FAIL (megállt)' — a fejlécbe és az összegzésbe")
    p_final.add_argument("--timestamp", required=True)
    p_final.set_defaults(func=cmd_final)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
