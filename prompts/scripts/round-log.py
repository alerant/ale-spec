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
DoD-indoklás) — **fájlban**, nem shell-argumentumban (egy backtick, `$` vagy
idézőjel a szövegben a shellben parancs-helyettesítés vagy idézet-törés lenne):
  close --findings-file <json>  {"findings": [{"id", "severity", "what", "state"}],
                                 "dod": [{"id", "result", "reason"}], "steps": [...],
                                 "notes": [...], "decision": "..."}
  fix --items-file <json>       {"items": [{"id", "what", "files": [...], "cause"}],
                                 "wontfix": [{"id", "reason"}]}
A régi `--item`, `--wontfix`, `--finding`, `--dod` kapcsoló megszűnt (hibát ad,
az új alak javaslatával). Minden más gépi forrásból (`run-tests.py --json`,
kapu-exitkódok, a bukás-számláló) jön.

Kilépő kód: 0 = rendben
            1 = használati hiba (hiányzó fájl, nincs nyitott kör, rossz típus,
                PASS-kör nyitott `Must fix` tétellel)
"""
import argparse
import os
import re
import sys
from pathlib import Path

from lang_keys import fld, lang, sec, st, ui
import round_report as rr
import json

# Régebbi riportok végén álló gépi napló-szakasz: a szkript nem írja, csak a
# helyén hagyja (az új kör-blokk elé kerül).
_LEGACY_LOG_RE = re.compile(r"^# Validation History\s*$", re.MULTILINE)
_SEC_ROUND = sec("round")
_IN_PROGRESS = st("in_progress").lower()
_TYPE_FULL = st("round_type_full")
_TYPE_LIGHT = st("round_type_light")
_TYPE_SUPPORT = st("round_type_support")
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
    if v in ("support", "segédkód", "segédkód-kör", "segedkod", "support-code round", "support code round"):
        return _TYPE_SUPPORT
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


def open_wrong_form(args, path):
    """A gyakori rossz hívás — a ciklus mappája a riport helyett (a többi validálási script
    `<ciklus> --folder <mappa>` alakja), vagy hiányzó `--type` / `--timestamp`: a script nem
    javítja ki csendben, hanem a pontos, kimásolható helyes hívást írja ki (`exit 2`)."""
    folder = args.folder or "validate"
    if path.is_dir():
        if path.parent.name == "test-report":
            report = path / "validation-report.md"
        elif path.name == "test-report":
            report = path / folder / "validation-report.md"
        else:
            report = path / "test-report" / folder / "validation-report.md"
    else:
        report = path
    rtype = args.type or "full"
    cmd = f'python3 {sys.argv[0]} open {report.as_posix()} --type {rtype} --timestamp "<{ui("rl_ts_placeholder")}>"'
    if args.trigger and args.trigger != "07-validate":
        cmd += f' --trigger "{args.trigger}"'
    print(ui("rl_open_wrong_form"), file=sys.stderr)
    print("    date '+%Y-%m-%d %H:%M'", file=sys.stderr)
    print("    " + cmd, file=sys.stderr)
    return 2


def cmd_open(args):
    path = Path(args.report_file)
    if path.is_dir() or not args.type or not args.timestamp:
        return open_wrong_form(args, path)
    tr_dir = test_report_dir(path)
    resolve_round_base(args, path)
    cycle_name = args.cycle_name or tr_dir.parent.name
    rtype = normalize_type(args.type)
    if rtype is None:
        print(ui("rl_bad_type"), file=sys.stderr)
        return 1

    text = read_report(path, cycle_name, args.timestamp)
    head, history = split_history(text)

    numbers = round_numbers(head)
    if numbers and args.reuse_open and f"— {_IN_PROGRESS}" in head[last_round_span(head)[0]:]:
        n = numbers[-1]
        print(ui("rl_already_open", p_SEC_ROUND=_SEC_ROUND, n=n))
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
            print(ui("rl_bad_skip", raw=raw),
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
        print(ui("rl_no_step_table"), file=sys.stderr)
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
        print(ui("rl_no_file", path=path), file=sys.stderr)
        return 1
    head, history = split_history(path.read_text(encoding="utf-8"))
    span = last_round_span(head)
    if span is None:
        print(ui("rl_no_open_round"), file=sys.stderr)
        return 1
    start, end = span
    block = head[start:end]
    if f"— {_IN_PROGRESS}" not in block.split("\n")[0]:
        print(ui("rl_round_closed_no_step"),
              file=sys.stderr)
        return 1
    skips = skip_rows(args.skip_category)
    if skips is None:
        return 1
    steps = list(args.step or [])
    if not steps and not skips:
        print(ui("rl_need_step"), file=sys.stderr)
        return 1
    block = append_steps(block, steps, start=args.start)
    if block is None:
        return 1
    block = append_steps(block, skips)
    write(path, head[:start] + block + head[end:] + history)
    print(ui("rl_steps_logged", v1=len(steps) + len(skips)))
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


def _cell(text):
    """Egy szabad szöveg a markdown tábla cellájába: a `|` nem cellahatár, a sortörés szóköz."""
    return str(text or "").replace("\r", " ").replace("\n", " ").replace("|", "\\|").strip()


def load_json_file(path, key):
    """Az LLM-szöveg fájlja (a fájl-író eszközzel írva, nem shell-argumentum): dict, vagy
    None (a hiba kiírva)."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(ui("rl_bad_json_file", key=key, path=path, exc=exc), file=sys.stderr)
        return None
    if not isinstance(data, dict):
        print(ui("rl_bad_json_file", key=key, path=path, exc="{…}"), file=sys.stderr)
        return None
    return data


def build_findings(args, report_path, tr_dir, n, prev):
    """A „Megállapítások” tábla sorai + a nyitott `Must fix` tételek listája.

    Az `Állapot`: `új` (a kör találta) · `nyitva` (az előző kör nyitott tétele, most
    is bukik — csak ehhez tartozik az „egymás után N. bukás” számláló) · `lezárult`
    · `nem javítjuk` (indokkal; `Must fix` nem kaphatja). Ha a 4. mező üres, `új` vagy
    `nyitva`, a szkript az előző kör táblájából dönti el, melyik."""
    runs = rr.load_counter(tr_dir / args.round_base / "failure-counter.json")
    rows, open_mf = [], []
    for entry in args.findings:
        raw = json.dumps(entry, ensure_ascii=False)
        if not isinstance(entry, dict):
            entry = {}
        fid = str(entry.get("id") or "").strip().strip("`")
        sev_raw = str(entry.get("severity") or "").strip()
        what = _cell(entry.get("what"))
        fate = str(entry.get("state") or "").strip()
        sev = normalize_severity(sev_raw)
        if not fid or sev is None or not what:
            print(ui("rl_bad_finding", v1=st('must_fix'), v2=st('suggested'), v3=st('nice_to_have'), raw=raw), file=sys.stderr)
            return None, None
        state, note = normalize_state(fate) if fate else (_NEW, "")
        if state is None:
            print(ui("rl_bad_fate", fid=fid, fate=fate, p_NEW=_NEW, p_OPEN=_OPEN, p_CLOSED=_CLOSED, p_WONTFIX=_WONTFIX),
                  file=sys.stderr)
            return None, None
        if state in (_NEW, _OPEN):
            # új vagy nyitva: az előző kör táblája dönt (nem a hívó emlékezete)
            state = _OPEN if (fid in prev and rr.is_open(prev[fid])) else _NEW
        if state == _WONTFIX:
            if sev == st("must_fix"):
                print(ui("rl_fid_no_wontfix", fid=fid, v1=st('must_fix'), p_WONTFIX=_WONTFIX),
                      file=sys.stderr)
                return None, None
            if not note:
                print(ui("rl_wontfix_reason", fid=fid, p_WONTFIX=_WONTFIX, sev=sev), file=sys.stderr)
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
        rows.append(f"| {fid} | {sev} | {what} | {_cell(cell)} |")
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
        for entry in args.dod:
            entry = entry if isinstance(entry, dict) else {}
            out.append(f"| {_cell(entry.get('id')) or '—'} | {_cell(entry.get('result')) or '—'} | "
                       f"{_cell(entry.get('reason')) or '—'} |")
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
    support = sum(1 for r in rounds if r["type"] == "support")
    last = rounds[-1]["header"].rsplit(" — ", 1)[-1].strip()
    summary = (
        f"## {sec('closing_summary')}\n\n"
        f"- **{fld('f_final_result')}:** {last} — {ui('vr_after_rounds').format(n=total)}\n"
        f"- **{fld('f_rounds')}:** "
        f"{ui('vr_rounds_split').format(total=total, full=full, light=light, support=support)}\n"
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
        print(ui("rl_no_file", path=path), file=sys.stderr)
        return 1
    tr_dir = test_report_dir(path)
    resolve_round_base(args, path)
    head, history = split_history(path.read_text(encoding="utf-8"))
    span = last_round_span(head)
    if span is None:
        print(ui("rl_no_round_block"), file=sys.stderr)
        return 1
    start, end = span
    block = head[start:end]
    if f"— {_IN_PROGRESS}" not in block.split("\n")[0]:
        print(ui("rl_closed_kept"),
              file=sys.stderr)
        return 1
    n = round_numbers(head)[-1]

    # a szabad szöveg (megállapítások, DoD, lépések, jegyzetek, döntés) fájlból jön
    args.findings, args.dod = [], []
    if args.findings_file:
        data = load_json_file(args.findings_file, "--findings-file")
        if data is None:
            return 1
        args.findings = list(data.get("findings") or [])
        args.dod = list(data.get("dod") or [])
        args.step = list(args.step or []) + [str(x) for x in (data.get("steps") or [])]
        args.note = list(args.note or []) + [str(x) for x in (data.get("notes") or [])]
        if data.get("decision"):
            args.decision = str(data["decision"])

    result = {"PASS": "PASS", "FAIL": "FAIL", "INTERRUPTED": _INTERRUPTED}[args.result]
    rows, open_mf = build_findings(args, path, tr_dir, n, previous_findings(head, start))
    if rows is None:
        return 1
    if args.result == "PASS" and open_mf:
        print(ui("rl_pass_open_item") + st("must_fix") + ui("rl_item_colon")
              + ", ".join(f"{i} ({state})" for i, state in open_mf) + ui("rl_pass_open_item_tail", v1=open_mf[0][0], v2=st('must_fix'), p_CLOSED=_CLOSED, p_NEW=_NEW, p_OPEN=_OPEN),
              file=sys.stderr)
        return 1
    if args.result == "FAIL" and not open_mf:
        print(ui("rl_fail_needs_open") + st("must_fix") + ui("rl_fail_needs_open_tail"), file=sys.stderr)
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
        print(ui("rl_started_left", p_STARTED=_STARTED, v1=', '.join(names)), file=sys.stderr)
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
    rtype = ("teljes" if f"— {_TYPE_FULL} —" in lines[0]
             else "support" if f"— {_TYPE_SUPPORT} —" in lines[0] else "gyors")
    block = "\n".join(lines) + "\n\n" + build_sections(args, rows) + "\n---\n\n"

    head = head[:start] + block + head[end:].lstrip("\n")
    status = {"PASS": "PASS", "FAIL": _IN_PROGRESS, "INTERRUPTED": _IN_PROGRESS}[args.result]
    if args.result == "PASS" and rtype == "gyors":
        status = _IN_PROGRESS     # egy zöld gyors kör nem validálás: a megerősítő teljes kör még hátra van
    # a zöld segédkód-kör (termék-változás nélküli ciklus, csak gyors tesztek) PASS — a záró kapu és a
    # ciklusvég újramér: ha közben termék-változás jött, a kör nem érvényes
    if args.final:
        status = normalize_final(args.final)
    head = update_header(head, status=status, rounds=n, timestamp=args.timestamp)
    if args.summary or args.result == "PASS" or args.final:
        head = rebuild_summary(head)

    write(path, head.rstrip("\n") + "\n" + ("\n" + history if history else ""))
    print(ui("rl_round_closed", p_SEC_ROUND=_SEC_ROUND, n=n, result=result))
    if open_mf:
        print("failure-counter --failed-item: " + " ".join(f'"{i}"' for i, _ in open_mf))
    if args.result != "INTERRUPTED":
        print(f"failure-counter --round-type: {rtype}")
    return 0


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

    Tételenként egy sor (az `--items-file` `items` listájából: `id`, `what`, `files`; a nem
    tételhez kötött változás az `egyéb` tétele, indokkal). A fájllistát az írás-hatókör
    kapu `changed` halmaza ellen ellenőrzi (`--scope-json`): a megnevezett fájlnak
    változnia kellett, és minden változott fájl — a ciklus `test-report/` mappáján
    kívül — legalább egy tételhez tartozik. Az `Állapot` cellát NEM írja át."""
    path = Path(args.report_file)
    if not path.exists():
        print(ui("rl_no_file", path=path), file=sys.stderr)
        return 1
    head, history = split_history(path.read_text(encoding="utf-8"))
    span = last_round_span(head)
    if span is None:
        print(ui("rl_no_round"), file=sys.stderr)
        return 1
    start, end = span
    block = head[start:end]
    if f"— {_IN_PROGRESS}" in block.split("\n")[0]:
        print(ui("rl_last_open"), file=sys.stderr)
        return 1

    known = {r["id"]: r for r in rr.findings(block)}
    other = st("fixed_other")
    other_words = {other.lower(), "egyéb", "egyeb", "other"}

    # ── nem javítjuk (Suggested / Nice to have) — a javítás előtti döntés ──
    data = {}
    if args.items_file:
        data = load_json_file(args.items_file, "--items-file")
        if data is None:
            return 1
    wont = {}
    for entry in data.get("wontfix") or []:
        entry = entry if isinstance(entry, dict) else {}
        fid, reason = str(entry.get("id") or "").strip().strip("`"), _cell(entry.get("reason"))
        if not fid or not reason:
            print(ui("rl_bad_wontfix", raw=json.dumps(entry, ensure_ascii=False)), file=sys.stderr)
            return 1
        wont[fid] = reason

    # ── a javított tételek ──
    items = []
    for entry in data.get("items") or []:
        raw = json.dumps(entry, ensure_ascii=False)
        entry = entry if isinstance(entry, dict) else {}
        fid = str(entry.get("id") or "").strip().strip("`")
        what = _cell(entry.get("what"))
        # opcionális: a javító ágens ok-diagnózisa (`OK: ellenőrzött — <bizonyíték>` /
        # `OK: feltevés`) — a „mi változott” cella végére kerül, hogy a riportból látszódjon
        if entry.get("cause"):
            what = f"{what} ({_cell(entry['cause'])})"
        raw_files = entry.get("files") or []
        if isinstance(raw_files, str):
            raw_files = raw_files.split(",")
        files = [_norm_path(str(f)) for f in raw_files if str(f).strip()]
        if not fid or not what or not files:
            print(ui("rl_bad_item", other=other, raw=raw), file=sys.stderr)
            return 1
        parts = [fid, what, ", ".join(files)]
        is_other = fid.lower() in other_words
        if not is_other and fid not in known:
            print(ui("rl_fid_not_in_table", fid=fid, v1=sec('round_findings')), file=sys.stderr)
            return 1
        items.append((other if is_other else fid, parts[1], files))
    unknown = [f for f in wont if f not in known]
    if unknown:
        print(ui("rl_not_in_table") + sec("round_findings") + ui("rl_not_in_table_tail")
              + ", ".join(unknown), file=sys.stderr)
        return 1
    if not items and not wont:
        print(ui("rl_need_item"), file=sys.stderr)
        return 1

    if items:
        verdict = parse_verdict(args.verdict)
        if verdict is None:
            print(ui("rl_need_verdict", verdict=args.verdict), file=sys.stderr)
            return 1
        if not args.fixer:
            print(ui("rl_need_fixer"), file=sys.stderr)
            return 1
        if not args.scope_json:
            print(ui("rl_need_scope_json"), file=sys.stderr)
            return 1
        changed = load_changed(args.scope_json)
        if changed is None:
            print(ui("rl_scope_json_unreadable", scope_json=args.scope_json), file=sys.stderr)
            return 1
        named = {f for _, _, files in items for f in files}
        not_changed = sorted(f for f in named if f not in changed)
        if not_changed:
            print(ui("rl_unchanged_named")
                  + ", ".join(not_changed), file=sys.stderr)
            return 1
        cycle_rel = _cycle_rel_of(path)
        exempt = (cycle_rel + "/test-report/") if cycle_rel else None
        uncovered = sorted(c for c in changed
                           if c not in named and not (exempt and c.startswith(exempt)))
        if uncovered:
            print(ui("rl_unnamed_changed")
                  + ", ".join(uncovered) + ui("rl_unnamed_changed_tail", other=other), file=sys.stderr)
            return 1

    lines = block.split("\n")
    for idx, line in enumerate(lines):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 4 or cells[0] not in wont:
            continue
        if normalize_severity(cells[1]) == st("must_fix"):
            print(ui("rl_cannot_wontfix", v1=cells[0], v2=st('must_fix')), file=sys.stderr)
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
    print(ui("rl_findings_logged", p_SEC_ROUND=_SEC_ROUND, v1=round_numbers(head)[-1], v2=sec('round_fixed_items'), v3=len(items), v4=len(wont)))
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
        print(ui("rl_no_file", path=path), file=sys.stderr)
        return 1
    head, history = split_history(path.read_text(encoding="utf-8"))
    span = last_round_span(head)
    if span is None or f"— {_IN_PROGRESS}" in head[span[0]:span[1]].split("\n")[0]:
        print(ui("rl_no_closed_round"), file=sys.stderr)
        return 1
    head = update_header(head, status=normalize_final(args.final), timestamp=args.timestamp)
    head = rebuild_summary(head)
    write(path, head.rstrip("\n") + "\n" + ("\n" + history if history else ""))
    print(ui("rl_final_state", v1=normalize_final(args.final)))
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
        description=ui("rl_h112"))
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_open = sub.add_parser("open", help=ui("rl_h113"))
    p_open.add_argument("report_file")
    # A `--type` és a `--timestamp` kötelező, de a hiányukat a `cmd_open` mondja ki — a
    # usage helyett a pontos, kimásolható helyes hívással (`open_wrong_form`).
    p_open.add_argument("--type", default=None, help="teljes (full) | gyors (quick) | support (support-code round)")
    p_open.add_argument("--timestamp", default=None, help="YYYY-MM-DD HH:MM")
    p_open.add_argument("--folder", default=None, help=ui("rl_h_folder"))
    p_open.add_argument("--trigger", default="07-validate",
                        help=ui("rl_h114"))
    p_open.add_argument("--round-base", default=None,
                        help=ui("rl_h115"))
    p_open.add_argument("--cycle-name", default=None)
    p_open.add_argument("--reuse-open", action="store_true",
                        help=ui("rl_h116"))
    p_open.add_argument("--revalidation", default=None,
                        help=ui("rl_h117"))
    p_open.add_argument("--revalidation-drift", default=None,
                        help=ui("rl_h118"))
    p_open.set_defaults(func=cmd_open)

    p_step = sub.add_parser("step", help=ui("rl_h119"))
    p_step.add_argument("report_file")
    p_step.add_argument("--step", action="append", default=[],
                        help=ui("rl_h120"))
    p_step.add_argument("--start", action="store_true",
                        help=ui("rl_h121"))
    p_step.add_argument("--skip-category", action="append", default=[],
                        help=ui("rl_h122"))
    p_step.set_defaults(func=cmd_step)

    p_close = sub.add_parser("close", help=ui("rl_h123"))
    p_close.add_argument("report_file")
    p_close.add_argument("--result", required=True, choices=["PASS", "FAIL", "INTERRUPTED"])
    p_close.add_argument("--timestamp", required=True)
    p_close.add_argument("--round-base", default=None,
                         help=ui("rl_h124"))
    p_close.add_argument("--step", action="append", default=[])
    p_close.add_argument("--skip-category", action="append", default=[])
    p_close.add_argument("--findings-file", default=None, help=ui("rl_h_findings_file"))
    p_close.add_argument("--note", action="append", default=[])
    p_close.add_argument("--decision", default=None)
    p_close.add_argument("--summary", action="store_true", help=ui("rl_h127"))
    p_close.add_argument("--final", default=None,
                         help=ui("rl_h128"))
    p_close.set_defaults(func=cmd_close)

    p_fix = sub.add_parser("fix", help=ui("rl_h129"))
    p_fix.add_argument("report_file")
    p_fix.add_argument("--items-file", default=None, help=ui("rl_h_items_file"))
    p_fix.add_argument("--fixer", action="append", default=[],
                       help=ui("rl_h131"))
    p_fix.add_argument("--verdict", default=None,
                       help=ui("rl_h132"))
    p_fix.add_argument("--scope-json", default=None,
                       help=ui("rl_h_scope_json"))
    p_fix.set_defaults(func=cmd_fix)

    p_final = sub.add_parser("final", help=ui("rl_h134"))
    p_final.add_argument("report_file")
    p_final.add_argument("--final", required=True,
                         help=ui("rl_h135"))
    p_final.add_argument("--timestamp", required=True)
    p_final.set_defaults(func=cmd_final)

    # A régi kapcsolók megszűntek: az ágensből jött szabad szöveg nem utazik shell-argumentumban.
    old = {"--item": "fix --items-file", "--wontfix": "fix --items-file",
           "--finding": "close --findings-file", "--dod": "close --findings-file"}
    for arg in sys.argv[1:]:
        key = arg.split("=", 1)[0]
        if key in old:
            print(ui("rl_old_switch", old=key, new=old[key]), file=sys.stderr)
            return 1
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
