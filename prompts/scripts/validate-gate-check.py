#!/usr/bin/env python3
"""07-validate gyűjtőkapu — a fázis apró, determinisztikus ellenőrzései egyben.

Miért kell: ezek mind tiszta regex-kérdések, mégis ma mindegyikért be kell
olvasni egy-egy fájlt a fő kontextusba (spec.md, tasks.md, code-review.md,
validate-input-from-prev.md, validation-report.md). Egyetlen szkript-hívás
kiváltja mindet, és tíz sorban válaszol.

Két szakasz:

  --stage start   (a fázis elején, az Előfeltétel lépéshez)
    · tasks.md státusza `Validálásra kész` (vagy `[validate-loop]` markeres
      folytatás; a `pr-validate` és a `dev-test` mappánál a `Kész` is; a `validate`
      mappánál a `Kész` csak akkor, ha a `pr-round.py fresh` döntése a validálás
      oka — a fő ág behozva, de utána nincs zöld teljes kör, vagy azóta kód
      változott; ilyenkor a remote fő ágát a `fresh` lekéri), plan.md / spec.md
      státusza elfogadható értéken áll
    · a `[validate-loop]` marker jelenléte → megszakadt hurok jelzése
    · nyitott `validate-input-from-prev.md` tételek felsorolása (IP1, INFO)
    · a validálás tesztsorainak `${VAR}` hivatkozásai be vannak-e állítva (a
      környezetben vagy a `.alespec-secrets/` mappában) — a hiány a kör ELŐTT állít meg
    · `--folder validate` mellett: ha az utolsó lezárt zöld teljes kör `results.json`-ja
      ujjlenyomat nélküli (egy régebbi keret-verzióval készült), egy nem megállító sor —
      a ciklusvég ezt a kört nem fogadja el, ez a validálás új, ujjlenyomatos kört ír

  --stage close   (alapértelmezett — a kör lezárása / PASS előtt)
    · tasks.md: nincs nyitott `- [ ]` (egy régebbi ciklus javító-szekcióit külön
      jelzi — a javítás munkalistája ma a kör mappájában él)
    · check-log.md: a `[CHECK]` parancsok szó szerint, taskonként futottak (CK1) —
      egy naplósor = egy task-azonosító, és a naplózott parancs hordozza a task
      teszt-szűrőjét (`CK-DEVIATION:` sorral felmenthető)
    · check-log.md: minden `[RED]` taskhoz van bukott (`✗`) futás (RED1) —
      `RED-EXEMPT:` sorral felmenthető
    · spec.md: minden DoD-pontnak van `DoD-NN` azonosítója, egyediek,
      és nincs köztük nyitott `- [ ]` (DI1)
    · validate-input-from-prev.md: nincs nyitott `[ ]` tétel (IP1)
    · a kör review-ja (`validate/round-NN/code-review.md`) befejezett (a
      `Review állapota` nem `folyamatban` — RV-INC), és a validálási riport
      utolsó lezárt körének „Megállapítások" táblájában nincs nyitott
      `Must fix` (RV1; a `--require-review` nélkül ez csak INFO, mert egy FAIL
      kör nyitott tétellel zárul)
    · a tesztek átnézése (`round-NN/test-review.md`, az `as-test-reviewer` írja a zöld
      teljes kör végén): befejezett; a `--require-test-review` mellett az utolsó
      lezárt teljes körben megvan, és a `TMF-NN` tételei a kör táblájában állnak
    · validation-report.md (`test-report/<mappa>/`): van legalább egy `## Kör N`
      blokk, a lezárt körök száma nem kevesebb a bukás-számláló
      (`<mappa>/failure-counter.json`) futásainál (VD9-guard), és minden körhöz
      létezik a `<mappa>/round-NN/` mappa (TR5)
    · kör-lefedettség (RUN1): minden teljes kör `results.json`-ja tartalmazza a
      plan gépi futtatási táblájának minden `validate`-fázisú kategóriáját —
      hiányzó `results.json` = a kört nem a táblából hajtották
      (a kör lépés-táblájának indokolt „kihagyva" sorával felmenthető)
    · skip-bizonyíték (SK1): az utolsó kör JUnit XML-jeiben nincs olyan `skipped`
      eset, amelyet a plan adatlapja `TC-NN` bizonyítékként jelöl
      (`SKIP-EXEMPT: <teszt> — <indok>` sorral felmenthető)
    · REST-napló hatóköre (RL1): az utolsó kör
      `rest-logs/<local|remote>/<teszt>/` mappái közül a `remote/` alattiak
      tartalmaznak-e valóban nem-lokális címet (a `local/` alattiak pedig nem
      csak távolit) — a `Környezetek és végpontok` tábla `remote` sorainak
      lokálisnak látszó címei (port-forward) felmentettek
    · címke ↔ bizonyíték join (RL2): minden `[remote]`-nak jelölt `TS-NN`
      forgatókönyv teszt-függvényéhez van-e `rest-logs/remote/<teszt>/` napló
      ebben a körben (`SCOPE-EXEMPT: <teszt> — <indok>` sorral felmenthető)

A `<mappa>` a `--folder` értéke: `validate` (alap, a fejlesztő gépén) vagy
`pr-validate` (a PR körében).

QUICK-FLOW CIKLUS (nincs `plan.md`, van `spec-plan.md` — az `as-validate-quick-flow`
hívja): a belépő a `spec-plan.md` státuszát nézi (`Task írásra kész` / `Kész`) a
`plan.md` / `spec.md` helyett, és kiírja a validálás kategóriáit; DoD-kapu nincs
(a `spec-plan.md`-ben nincs `DoD-NN`); a RUN1 a `spec-plan.md`
`Validálási kategóriák` mezőjének kategóriáit kéri számon minden lezárt teljes
kör `results.json`-jában (a régebbi ciklusok `Post-merge test categories` mezőjét
is elfogadja). A mező hiánya a lezáráskor bukás; a `nincs` érték kimondott
„nincs mit futtatni".

Kilépő kód: 0 = minden vizsgált kapu rendben
            1 = legalább egy kapu bukott (a kör nem zárható PASS-ra)
            2 = használati hiba (nem létező ciklusmappa)

A `--require-review` nélkül a hiányzó review és a nyitott `Must fix` csak INFO
(pl. az első, tesztekre bukó körben a review el sem indult). PASS előtt add meg
— akkor az utolsó lezárt körnek teljes körnek kell lennie, a review-jának
léteznie kell, és nyitott `Must fix` nem maradhat.
"""
import argparse
import json
import re
import sys
from pathlib import Path

from lang_keys import commands, fld, sec, st, ui
import round_report as rr

# A validálás a javítás munkalistáját a kör mappájába írja (`round-NN/validate-task.md`);
# a `tasks.md` szerződés. A régebbi ciklusok `tasks.md`-jében még állhat a három
# régi javító-szekció (mindkét nyelven) — a nyitott taskjaik ugyanúgy blokkolnak.
FIX_SECTIONS = tuple(f"## {name}" for name in (
    "Validációs javítások", "Review javítások", "Post-merge javítások",
    "Validation fixes", "Review fixes", "Post-merge fixes"))
BASE = rr.DEFAULT_BASE          # a kör mappája (`--folder`): validate | pr-validate


def read(path):
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return None


def get_status(path):
    text = read(path)
    if text is None:
        return None
    for line in text.splitlines():
        clean = line.strip().lstrip("-").strip().replace("**", "").replace("*", "").replace("`", "").strip()
        if re.match(r"^" + re.escape(fld("f_status")) + r"\s*:", clean, re.IGNORECASE):
            return clean.split(":", 1)[1].strip().lower()
    return None


class Report:
    def __init__(self, accepted=False, stopped=False):
        self.failed = False
        # gyakorló elfogadás (`training-accept.py`): a ✗ figyelmeztetés lesz, a kapu átenged
        self.accepted = accepted
        # a megállt validálás elfogadása (`--stopped`): a figyelmeztetés a megállást nevezi meg
        self.stopped = stopped
        self.waived = 0

    def ok(self, msg):
        print(f"  ✓ {msg}")

    def info(self, msg):
        print(f"  · {msg}")

    def bad(self, msg):
        if self.accepted:
            print(f"  ⚠ {msg} — {ui('vg_training_waived_stopped' if self.stopped else 'vg_training_waived')}")
            self.waived += 1
            return
        print(f"  ✗ {msg}")
        self.failed = True


def training_accepted(cycle, folder):
    """A gyakorló elfogadás rekordja az utolsó lezárt körre (csak gyakorló telepítésben), vagy None —
    the common reader."""
    import training_banner
    return training_banner.training_accepted(cycle, folder)


def split_sections(text):
    """(fő rész, javító-szekciók szövege) a tasks.md-ből."""
    idx = len(text)
    for marker in FIX_SECTIONS:
        pos = text.find(marker)
        if pos != -1:
            idx = min(idx, pos)
    return text[:idx], text[idx:]


def check_tasks(cycle, rep, stage, folder=None):
    path = cycle / "tasks.md"
    text = read(path)
    if text is None:
        rep.bad(ui("vg_no_tasks"))
        return
    status = get_status(path) or "—"
    if stage == "start":
        pr_round_done = (folder in ("pr-validate", "dev-test") and st("done").lower() in status
                         and "[validate-loop]" not in status)
        revalidate = (folder == "validate" and st("done").lower() in status
                      and "[validate-loop]" not in status)
        if st("ready_for_validate").lower() in status:
            rep.ok(ui("vg_tasks_status", status=status))
        elif pr_round_done:
            # a PR köre és a ciklusvég dev-teszt hurka a helyi, zöld validálás UTÁN fut:
            # a tasks.md már `Kész`
            rep.ok(ui("vg_tasks_status_folder", status=status, folder=folder))
        elif revalidate:
            # a validált ciklus újra-validálása: csak ha a PR nélküli ciklusvég ellenőrzése
            # (`pr-round.py fresh`) a validálás okával áll meg — a fő ág behozva, de utána
            # nincs zöld teljes kör, vagy azóta kód változott
            check_revalidate(cycle, rep, status)
        else:
            back = ui("vg_c233") if is_quick_flow(cycle) else ui("vg_w_to_06")
            rep.bad(ui("vg_tasks_bad_status", status=status, v1=st('ready_for_validate'), back=back))
        if "[validate-loop]" in status:
            rep.info(ui("vg_loop_resume"))
        return
    main, fixes = split_sections(text)
    open_main = len(re.findall(r"^\s*- \[ \]", main, re.MULTILINE))
    open_fix = len(re.findall(r"^\s*- \[ \]", fixes, re.MULTILINE))
    if open_main == 0:
        rep.ok(ui("vg_tasks_done"))
    else:
        rep.bad(ui("vg_open_main", open_main=open_main))
    if open_fix:
        rep.bad(ui("vg_open_fix", open_fix=open_fix, v1=' / '.join(FIX_SECTIONS)))
    if "[validate-loop]" in (status or ""):
        rep.info(ui("vg_loop_marker"))


def _pr_round():
    """A `pr-round.py` modulként (a kötőjeles név miatt importlib)."""
    import importlib.util
    path = Path(__file__).resolve().parent / "pr-round.py"
    spec = importlib.util.spec_from_file_location("_pr_round", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _fresh_decision(cycle):
    """A `pr-round.py fresh` döntése modulként — nem a kimenet szövegéből; a hívó a döntés
    fajtáját (`kind`) és a sorait kapja."""
    return _pr_round().fresh_decision(cycle, CONVENTIONS)


def check_fingerprint(cycle, rep, folder):
    """A `validate` mappánál (a ciklusvég csak ezt olvassa): ha az utolsó lezárt zöld teljes kör
    `results.json`-ja ujjlenyomat nélküli, egy nem megállító sor — a ciklusvég ezt a kört nem
    fogadja el, ez a validálás új, ujjlenyomatos kört ír. Ha a `check_revalidate` már kiírta
    ugyanezt az okot, nem ismétlődik."""
    if folder != "validate" or getattr(rep, "no_fp_reported", False):
        return
    try:
        module = _pr_round()
        num = module.green_round_without_fingerprint(cycle)
        if num is None:
            return
        rep.info(ui("vg_round_no_fingerprint", v1=num, now=module.fingerprint_now_line()))
    except Exception:          # noqa: BLE001 — figyelmeztetés, nem kapu
        return


def check_revalidate(cycle, rep, status):
    """`Kész` `tasks.md` a `validate` mappánál: elfogadva, ha a `fresh` döntése a validálás
    oka; a `fresh` zöldje mellett (nincs ok), a szinkron okánál, a nem követett fájl okánál
    (`untracked` — a teendő a ciklusvégé, nem a validálásé) és a döntés hibájánál ✗."""
    try:
        res = _fresh_decision(cycle)
    except Exception as exc:          # noqa: BLE001 — a döntés hiánya nem csendes elfogadás
        rep.bad(ui("vg_revalidate_error", v1=str(exc)[:300]))
        return
    reason = " ".join(" ".join(res["lines"][:1]).split())
    if res["kind"] == "validate":
        rep.ok(ui("vg_tasks_status_revalidate", status=status))
        rep.info(res.get("reason") or reason)
        rep.no_fp_reported = bool(res.get("no_fingerprint"))
    elif res["kind"] == "sync":
        rep.bad(ui("vg_revalidate_sync", status=status))
        for line in res["lines"]:
            rep.info(commands(line.strip()))
    elif res["kind"] == "untracked":
        rep.bad(ui("vg_revalidate_untracked", status=status))
        for line in res["lines"]:
            rep.info(commands(line.strip()))
    elif res["kind"] == "error":
        rep.bad(ui("vg_revalidate_error", v1=reason))
    else:
        rep.bad(ui("vg_revalidate_none", status=status))


TASK_ID_RE = re.compile(r"\bT[A-Z]*\d+[a-z]?\b")
TASK_LINE_RE = re.compile(r"^\s*- \[[ xX]\]\s+(T[A-Z]*\d+[a-z]?)\s+\[(RED|GREEN|CHECK|OPS)\]")


def parse_task_markers(text):
    """[(task-azonosító, marker, parancs)] a tasks.md sorai alapján.

    A parancs a sor ELSŐ backtickes szakasza (a sablon szerint:
    `- [ ] T004 [CHECK] Futtasd: \\`<parancs>\\` — plan [P-…] — test [TC-01]`).
    """
    out = []
    for line in text.splitlines():
        m = TASK_LINE_RE.match(line)
        if not m:
            continue
        cmd = re.search(r"`([^`]+)`", line)
        out.append((m.group(1), m.group(2), cmd.group(1).strip() if cmd else ""))
    return out


def _log_table_rows(text):
    """A check-log.md tábla adatsorai: [(sorszám, task-cella, parancs-cella, eredmény-cella)].

    A fejléc `Task` cellájából olvassuk ki a task-oszlop indexét (ez a szó mindkét
    nyelvi fán ugyanaz); ha nincs fejléc, a sablon szerinti 2. cella. A parancs- és
    eredmény-cellát TARTALOM alapján ismerjük fel (backtick, ill. ✓/✗), hogy a
    nyelvfüggő fejlécnevekre ne kelljen támaszkodni.
    """
    rows, task_idx = [], None
    for lineno, line in enumerate(text.splitlines(), start=1):
        if not line.strip().startswith("|"):
            continue
        # a `\|` (egy parancs-cellában álló shell-pipe) nem cellahatár
        cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if len(cells) < 4:
            continue
        lowered = [c.lower() for c in cells]
        if "task" in lowered and not any(TASK_ID_RE.search(c) for c in cells):
            task_idx = lowered.index("task")
            continue
        if all(set(c) <= {"-", ":", " "} for c in cells):
            continue
        idx = task_idx if task_idx is not None and task_idx < len(cells) else 1
        cmd = next((c for c in cells[idx + 1:] if "`" in c), "")
        result = next((c for c in cells[idx + 1:] if "✓" in c or "✗" in c), "")
        rows.append((lineno, cells[idx], cmd, result))
    return rows


def _selector(cmd):
    """A parancs TESZT-SZŰRŐ része, vagy None. Csak literál mintát ítélünk (CK1/TB2)."""
    m = re.search(r"::[\w:.\[\]-]+", cmd)
    if m:
        return m.group(0)
    m = re.search(r"(?:-t|--test-name-pattern|--testNamePattern)\s+(\"[^\"]+\"|'[^']+'|\S+)", cmd)
    if m:
        return m.group(1).strip("\"'")
    m = re.search(r"-k\s+(\"[^\"]+\"|'[^']+'|\S+)", cmd)
    if m:
        pattern = m.group(1).strip("\"'")
        if re.search(r"\b(and|or|not)\b", pattern):
            return None          # logikai kifejezés — nem ítélünk (BD10)
        return pattern
    return None


def _norm(text):
    return re.sub(r"\s+", " ", text.replace("`", "").replace('"', "").replace("'", "")).strip().lower()


def _exemptions(text, prefix, key_re=r"T[A-Z]*\d+[a-z]?"):
    """{kulcs: indok} a `<PREFIX>: <kulcs> — <indok>` alakú felmentő sorokból.

    A `key_re` alapértéke a TASK-azonosító (`CK-DEVIATION`, `RED-EXEMPT`) —
    ezekre a hívásokra a viselkedés változatlan. A `RUN-EXEMPT` KATEGÓRIA-nevet,
    a `SKIP-EXEMPT` TESZT-függvénynevet kulcsol; azok saját mintát adnak.
    Szándékosan EGY parser marad: három külön felmentés-értelmező csendben
    szétcsúszna egymástól."""
    out = {}
    for m in re.finditer(prefix + r":\s*\**\s*`?(" + key_re + r")`?\s*\**\s*[—–-]+\s*(\S.*)", text):
        out[m.group(1)] = m.group(2).strip()
    return out


def _check_log(cycle):
    return cycle / "test-report" / "implement" / "check-log.md"


def _round_task_rows(cycle):
    """A validálási körök `check-log.md`-jeinek TASK-sorai (`T…` azonosítóval): egy
    beépített drift `## drift-NN` taskjait az `as-implement-fixer` a kör mappájába naplózza,
    nem az implementálás naplójába. A javító tételek (`MF-NN`, teszt-nevek) sorai
    kimaradnak — azok nem a `tasks.md` taskjai."""
    out = []
    for path in sorted((cycle / "test-report").glob("*/round-*/check-log.md")):
        text = read(path) or ""
        for lineno, task_cell, cmd_cell, result in _log_table_rows(text):
            if len(TASK_ID_RE.findall(task_cell)) == 1 and \
                    TASK_ID_RE.fullmatch(task_cell.strip().strip("`*")):
                out.append((f"{path.parent.name}:{lineno}", task_cell, cmd_cell, result))
    return out


def check_command_integrity(cycle, rep, stage):
    """CK1 — a [CHECK] taskok parancsai szó szerint, egyenként futottak-e.

    1. a check-log.md minden sorának `Task` cellája PONTOSAN egy azonosító
       (intervallum/felsorolás → rep.bad);
    2. minden `[CHECK]` taskhoz van legalább egy naplósor a saját azonosítójával;
    3. a naplósor `Parancs` cellája tartalmazza a task parancsának TESZT-SZŰRŐ
       részét (`::<fn>`, `-t "<név>"`, `-k <minta>`), ha a task parancsában van
       ilyen — különben összevont/szűrő nélküli futás.

    Miért kell: egy éles ciklusban nyolc `[CHECK]` task helyett egyetlen, szűrő
    nélküli futás került a naplóba, a `Task` cellájában intervallummal — így sem a
    `tasks.md` és a kód szétcsúszása, sem a `[RED]` taskok zöldsége nem derült ki.
    Eltérés-ág: a jegyzet-szekció `CK-DEVIATION: <task> — <indok>` sora felmenti.
    """
    if stage != "close":
        return
    tasks_text = read(cycle / "tasks.md")
    log_path = _check_log(cycle)
    log_text = read(log_path)
    if log_text is None:
        rep.info(ui("vg_no_checklog"))
        return
    if tasks_text is None:
        return                      # a check_tasks már jelezte
    rows = _log_table_rows(log_text) + _round_task_rows(cycle)
    if not rows:
        rep.info(ui("vg_checklog_empty"))
        return

    row_map, sloppy = {}, []
    for lineno, task_cell, cmd_cell, _result in rows:
        ids = TASK_ID_RE.findall(task_cell)
        if len(ids) != 1:
            sloppy.append(ui("vg_w_row", lineno=lineno, task_cell=task_cell))
            continue
        row_map.setdefault(ids[0], []).append(cmd_cell)
    if sloppy:
        rep.bad(ui("vg_ck1_not_single", v1=len(sloppy)) + " · ".join(sloppy[:5])
                + ui("vg_ck1_not_single_tail"))
    else:
        rep.ok(ui("vg_ck1_single_ok", v1=len(rows)))

    exempt = _exemptions(log_text, "CK-DEVIATION")
    checks = [(tid, cmd) for tid, marker, cmd in parse_task_markers(tasks_text) if marker == "CHECK"]
    if not checks:
        rep.info(ui("vg_no_check_task"))
        return
    missing, unfiltered = [], []
    for tid, cmd in checks:
        if tid in exempt:
            continue
        logged = row_map.get(tid)
        if not logged:
            missing.append(tid)
            continue
        sel = _selector(cmd)
        if sel and not any(_norm(sel) in _norm(c) for c in logged):
            unfiltered.append(f"{tid} (`{sel}`)")
    if missing:
        rep.bad(ui("vg_ck1_no_row", v1=len(missing))
                + ", ".join(missing[:10])
                + ui("vg_ck1_no_row_tail"))
    if unfiltered:
        rep.bad(ui("vg_ck1_no_filter", v1=len(unfiltered))
                + ", ".join(unfiltered[:10]))
    if not missing and not unfiltered:
        rep.ok(ui("vg_ck1_ok", v1=len(checks)))
    if exempt:
        rep.info(ui("vg_ck_deviation", v1=', '.join(sorted(exempt))))


def check_red_proof(cycle, rep, stage):
    """RED1 — minden [RED] taskhoz van bukott futás a check-log.md-ben.

    Egy `assert True` stub fizikailag nem tud vörös lenni: ez az egyetlen
    NEM ítélet-igényes jel arra, hogy a teszt ellenőriz valamit. A join a
    `tasks.md` `[RED]` markereit veti össze a napló `✗` sorainak
    task-azonosítóival; a `RED-EXEMPT: <task> — <indok>` sorok felmentenek
    (meglévő tesztet frissítő, joggal zöld regressziós task).

    A `Task` cella szigorú, egy-azonosítós parse-olása a CK1 dolga
    (`check_command_integrity`) — e nélkül ez a join egyetlen összevont
    futással megetethető lenne.
    """
    if stage != "close":
        return
    tasks_text = read(cycle / "tasks.md")
    log_text = read(_check_log(cycle))
    if log_text is None:
        rep.info(ui("vg_no_checklog_red"))
        return
    if tasks_text is None:
        return
    reds = [tid for tid, marker, _cmd in parse_task_markers(tasks_text) if marker == "RED"]
    if not reds:
        rep.info(ui("vg_no_red_task"))
        return
    failing = set()
    for _lineno, task_cell, _cmd, result in _log_table_rows(log_text) + _round_task_rows(cycle):
        ids = TASK_ID_RE.findall(task_cell)
        if len(ids) == 1 and "✗" in result:
            failing.add(ids[0])
    exempt = _exemptions(log_text, "RED-EXEMPT")
    missing = [t for t in reds if t not in failing and t not in exempt]
    if missing:
        rep.bad(ui("vg_red1_no_fail", v1=len(missing))
                + ", ".join(missing[:10])
                + ui("vg_red1_no_fail_tail"))
    else:
        rep.ok(ui("vg_red1_ok", v1=len(reds)))
    if exempt:
        rep.info(ui("vg_red_exempt", v1=', '.join(sorted(exempt))))


def check_dod(cycle, rep, stage):
    if is_quick_flow(cycle):
        rep.info(ui("vg_qf_no_dod"))
        return
    path = cycle / "spec.md"
    text = read(path)
    if text is None:
        rep.bad(ui("vg_no_spec"))
        return
    lines = [l for l in text.splitlines() if re.search(r"\bDoD-\d+", l)]
    ids = re.findall(r"\bDoD-(\d+)\b", text)
    if not ids:
        # van-e egyáltalán DoD szekció checkboxokkal?
        m = re.search(r"^#+\s*" + re.escape(sec("definition_of_done")) + r".*$",
                      text, re.MULTILINE | re.IGNORECASE)
        if m:
            tail = text[m.end():]
            nxt = re.search(r"^#+\s", tail, re.MULTILINE)
            block = tail[: nxt.start()] if nxt else tail
            if re.search(r"^\s*- \[[ x]\]", block, re.MULTILINE):
                rep.bad(ui("vg_dod_no_ids"))
                return
        rep.info(ui("vg_no_dod_id"))
        return
    dupes = {i for i in ids if ids.count(i) > 2}   # a hivatkozások miatt >2 a gyanús
    if dupes:
        rep.info(ui("vg_dod_dup", v1='/'.join(sorted(dupes))))
    rep.ok(ui("vg_dod_ids_ok", v1=len(set(ids))))
    if stage == "close" and support_last_round(cycle)[0] is not None and not support_last_round(cycle)[1]:
        rep.info(ui("vg_dod_support"))
    elif stage == "close":
        from doc_parsers import outside_cycle_mark
        # a „cikluson kívül” pontot a záró kapu nem kéri kipipálva (a beolvasztás / a deploy után igazolható)
        open_dod = [l.strip() for l in lines if re.match(r"^\s*- \[ \]", l) and not outside_cycle_mark(l)[0]]
        outside_n = sum(1 for l in lines if re.match(r"^\s*- \[ \]", l) and outside_cycle_mark(l)[0])
        if outside_n:
            rep.info(ui("vg_dod_outside", n=outside_n))
        if open_dod:
            rep.bad(ui("vg_dod_unticked", v1=len(open_dod))
                    + ", ".join(re.search(r"DoD-\d+", l).group(0) for l in open_dod))
        else:
            rep.ok(ui("vg_dod_all_ticked"))


def check_input_from_prev(cycle, rep, stage):
    path = cycle / "validate-input-from-prev.md"
    text = read(path)
    if text is None:
        rep.info(ui("vg_no_input_prev"))
        return
    open_items = re.findall(r"^\s*- \[ \].*$", text, re.MULTILINE)
    if not open_items:
        rep.ok(ui("vg_input_prev_closed"))
    elif stage == "start":
        rep.info(ui("vg_input_prev_open", v1=len(open_items)))
        for item in open_items[:10]:
            print(f"      {item.strip()}")
    else:
        rep.bad(ui("vg_input_prev_open_pass", v1=len(open_items)))


CHECK_LOG_REL = "test-report/implement/check-log.md"


def check_implement_sources(cycle, rep, stage):
    """SRC1 — az `implement_sources` forrás-pont nyoma a `06` naplójában: ha a ponton példány futott,
    a `check-log.md` `## <Források — kódolási szabályok>` alszakasza példányonként egy sort hordoz
    (a mérés az `analyze-gate-check.py` `source_trace_problems`-é — egy szabály a két kapunak)."""
    agc = _load_analyze_module()
    if agc is None:
        return
    runs = agc.source_point_runs(cycle, "implement_sources")
    text = read(cycle / CHECK_LOG_REL)
    if text is None:
        if runs:
            rep.bad("SRC1 " + ui("ag_src1_missing", doc=CHECK_LOG_REL, point="implement_sources",
                                 section=sec("implement_sources"),
                                 names=", ".join(f"`{n}`" for n in runs)))
        return
    problems = agc.source_trace_problems(cycle, "implement_sources", CHECK_LOG_REL, text)
    for key, params in problems:
        rep.bad("SRC1 " + ui(key, **params))
    if runs and not problems:
        rep.ok(ui("vg_src1_ok", n=len(runs), doc=CHECK_LOG_REL))


def _check_legacy_review(path, label, rep, required):
    """Egy régi ciklus egyetlen review-jelentésének kapuja: létezés ·
    befejezettség (RV-INC) · nincs `Must fix` tétel. A jelentés diagnózis (pipa
    nincs benne): minden `Must fix` szakaszbeli tétel nyitott."""
    text = read(path)
    if text is None:
        if required:
            rep.bad(ui("vg_review_missing", label=label))
        else:
            rep.info(ui("vg_review_not_yet", label=label))
        return
    if rr.review_unfinished(text):
        rep.bad(ui("vg_report_incomplete", label=label, v1=fld('f_review_state'), v2=st('review_running')))
        return
    ids = rr.review_must_fix_ids(text)
    if ids:
        rep.bad(f"{label}: nyitott {st('must_fix')} — " + ", ".join(ids))
    else:
        rep.ok(ui("vg_no_open", label=label, v1=st('must_fix')))


def check_review(cycle, rep, stage, require_review):
    """RV1 — a review-kapu.

    · A `07` review-ja körönként a kör mappájában áll
      (`test-report/validate/round-NN/code-review.md`); a „van-e nyitott
      `Must fix`" tényt a validálási riport UTOLSÓ lezárt körének
      „Megállapítások" táblája adja (`Mi lett vele` = `nyitva`), nem a review.
      A `--require-review` (PASS előtt) azt is megköveteli, hogy az utolsó
      lezárt kör teljes kör legyen, a review-ja létezzen és befejezett legyen.
    · A PR köre ugyanígy, a `test-report/pr-validate/` mappában (`--folder`).
    · Régi ciklus (körönkénti review nélkül): a `test-report/code-review.md`
      nyitott `- [ ] **MF-NN**` sorai."""
    if stage == "start":
        return
    strict = require_review
    report_text = read(rr.report_path(cycle, BASE))
    closed = rr.closed_rounds(report_text)
    round_reviews = sorted((cycle / "test-report" / BASE).glob("round-*/code-review.md"))
    legacy = cycle / "test-report" / "code-review.md"
    if not legacy.exists():
        legacy = cycle / "code-review.md"

    if not round_reviews and legacy.exists():
        _check_legacy_review(legacy, ui("vg_legacy_review", path=legacy.relative_to(cycle).as_posix()),
                             rep, strict)
    else:
        # befejezetlen review bármelyik kör mappájában → a kör nem zárható (RV-INC)
        for path in round_reviews:
            if rr.review_unfinished(read(path)):
                rep.bad(ui("vg_review_incomplete", v1=path.relative_to(cycle).as_posix(), v2=fld('f_review_state'), v3=st('review_running')))
        if not closed:
            if strict:
                rep.bad(ui("vg_no_closed_round_rv"))
        else:
            last = closed[-1]
            label = f"{sec('round')} {last['num']}"
            open_mf = rr.open_must_fix(last["block"])
            if open_mf:
                msg = (ui("vg_c234", label=label, v1=st('must_fix'), v2=sec('round_findings'), v3=", ".join(open_mf)))
                if strict:
                    rep.bad(msg)
                else:
                    rep.info(msg + ui("vg_round_fail_fix"))
            else:
                rep.ok(ui("vg_no_open_table", label=label, v1=st('must_fix'), v2=sec('round_findings')))
            if strict:
                review = rr.review_path(cycle, last["num"], BASE)
                sup, product, why = support_last_round(cycle)
                if sup is not None and not product:
                    rep.ok(ui("vg_support_round_ok", label=label))
                elif sup is not None:
                    rep.bad(ui("vg_support_round_product", label=label, why=why))
                elif last["type"] != "full":
                    rep.bad(ui("vg_not_full", label=label, v1=st('round_type_full')))
                elif not review.exists():
                    rep.bad(ui("vg_no_review", label=label, v1=review.relative_to(cycle).as_posix()))
                else:
                    rep.ok(ui("vg_review_ok", label=label, v1=review.relative_to(cycle).as_posix()))


TEST_REVIEW_STEP_RE = re.compile(r"tesztek átnézés|teszt-?átnézés|test[- ]?review", re.IGNORECASE)


def _failed_before_test_review(block):
    """A tesztek átnézése ELŐTT bukott lépések. Maga az átnézés (és ami utána jön)
    nem számít: ha az `as-test-reviewer` `TMF-NN`-t talál, a saját lépése `✗` — ez a
    kör eredménye, nem az időzítés hibája."""
    out = []
    for row in rr.steps(block):
        if TEST_REVIEW_STEP_RE.search(row["name"]):
            break
        if row["result"].lstrip().startswith("✗"):
            out.append(row["name"])
    return out


def check_test_review(cycle, rep, stage, require):
    """A tesztek átnézése (`as-test-reviewer`) — csak a zöld teljes kör végén fut.

    A `--require-test-review` (PASS előtt, ha a hívó skillben van `as-test-reviewer`):
    az utolsó lezárt teljes kör mappájában van befejezett `test-review.md`, és a
    review `Must fix` tételei (`TMF-NN`) mind ott állnak a kör táblájában, egyik
    sem nyitott (a nyitott `Must fix` sort a review-kapu már jelzi)."""
    if stage == "start":
        return
    report_text = read(rr.report_path(cycle, BASE))
    closed = rr.closed_rounds(report_text)
    by_num = {r["num"]: r for r in rr.rounds(report_text)}
    for path in sorted((cycle / "test-report" / BASE).glob(f"round-*/{rr.TEST_REVIEW_FILE}")):
        rel = path.relative_to(cycle).as_posix()
        if rr.review_unfinished(read(path)):
            rep.bad(ui("vg_tr_incomplete", rel=rel, v1=fld('f_review_state'), v2=st('review_running')))
        # Az időzítés őre: a tesztek átnézése csak a zöld teljes kör végén fut — gyors
        # körben és bukott lépést tartalmazó körben nem (egy „előrehozott” átnézés egy
        # még változó tesztkészletet ítél meg, és a kör eredményét elfedi).
        m = re.match(r"round-(\d+)$", path.parent.name)
        rnd = by_num.get(int(m.group(1))) if m else None
        if rnd is None:
            continue
        if rnd["type"] == "light":
            rep.bad(ui("vg_tr_quick", rel=rel))
        elif _failed_before_test_review(rnd["block"]):
            rep.bad(ui("vg_tr_failed_round", rel=rel, v1=', '.join(_failed_before_test_review(rnd['block']))))
    if not require:
        return
    if not closed:
        rep.bad(ui("vg_no_closed_round_tr"))
        return
    last = closed[-1]
    label = f"{sec('round')} {last['num']}"
    path = rr.test_review_path(cycle, last["num"], BASE)
    rel = path.relative_to(cycle).as_posix()
    if last["type"] != "full":
        return                      # gyors kör: a review-kapu már bukatta; segédkód-kör: nincs tesztek átnézése
    text = read(path)
    if text is None:
        rep.bad(ui("vg_no_test_review", label=label, rel=rel))
        return
    in_table = {r["id"] for r in rr.findings(last["block"])}
    missing = [i for i in rr.test_review_must_fix_ids(text) if i not in in_table]
    if missing:
        rep.bad(ui("vg_test_review_missing_items", label=label, rel=rel, v1=st('must_fix'), v2=sec('round_findings')) + ", ".join(missing))
    else:
        rep.ok(ui("vg_test_review_ok", label=label, rel=rel))


def check_spec_conflict_stop(cycle, rep, closed):
    folder = cycle / "test-report" / BASE
    if not closed or not folder.is_dir():
        return
    field = fld("f_fv_phase")
    phase_rx = re.compile(r"^\*\*" + re.escape(field) + r":\*\*[ \t]*(.*)$", re.MULTILINE)
    status_rx = re.compile(r"^\*\*" + re.escape(fld("f_status")) + r":\*\*[ \t]*(.*)$", re.MULTILINE)
    closed_word = st("fv_closed").lower()
    open_fvs = []
    for path in sorted(folder.glob("failed-validation-*.md")):
        text = read(path) or ""
        sm = status_rx.search(text)
        if sm and sm.group(1).strip().lower().startswith(closed_word):
            continue
        pm = phase_rx.search(text)
        if pm:
            open_fvs.append((path, pm.group(1).strip()))
    if not open_fvs:
        return
    last = closed[-1]
    marked = rr.marked_open_must_fix(last["block"], read(rr.review_path(cycle, last["num"], BASE)),
                                     read(rr.test_review_path(cycle, last["num"], BASE)))
    if not marked:
        return
    path, phase = open_fvs[-1]
    if re.match(r"^`?0?6\b", phase):
        rep.bad(ui("vg_spec_conflict_06", v1=path.relative_to(cycle).as_posix(), field=field, v2=last['num'], v3=', '.join(f'{i} → {t}' for i, t in marked)))
    else:
        rep.ok(ui("vg_spec_conflict_ok", v1=path.relative_to(cycle).as_posix(), field=field, phase=phase))


def check_report(cycle, rep, stage):
    if stage == "start":
        return
    path = rr.report_path(cycle, BASE)
    rel = path.relative_to(cycle).as_posix()
    text = read(path)
    if text is None:
        rep.bad(ui("vg_report_missing", rel=rel))
        return
    blocks = rr.rounds(text)
    rounds = [b["num"] for b in blocks]
    counter = rr.counter_path(cycle, BASE)
    runs = rr.load_counter(counter)
    # a STOP-bejegyzés a validálás megállása, a DRIFT egy beépített drift (a számláló
    # újraindulása) — egyik sem kör, nem kell hozzájuk kör-blokk
    n_runs = (sum(1 for r in runs if str(r.get("result", "")).upper() not in ("STOP", "DRIFT"))
              if counter.exists()
              else len(re.findall(r"^\s*- \*\*Run \d+", text, re.MULTILINE)))
    log_label = (counter.relative_to(cycle).as_posix() if counter.exists()
                 else ui("vg_c227"))
    closed = [b for b in blocks if not rr.is_open_round(b)]
    if not rounds:
        rep.bad(ui("vg_report_no_round", rel=rel, v1=sec('round')))
    elif len(closed) < n_runs:
        rep.bad(ui("vg_round_blocks_missing", rel=rel, v1=len(closed), n_runs=n_runs, log_label=log_label))
    else:
        rep.ok(ui("vg_round_blocks", rel=rel, v1=len(rounds), n_runs=n_runs))
    real_runs = [r for r in runs if str(r.get("result", "")).upper() not in ("STOP", "DRIFT")]
    if real_runs and str(real_runs[-1].get("result", "")).upper() == "PASS":
        rtype = str(real_runs[-1].get("round_type", "")).strip().lower()
        support = rtype in ("support", "segédkód", "segédkód-kör", "support-code round")
        if support:
            sup, product, why = support_last_round(cycle)
            if sup is None or product:
                rep.bad(ui("vg_last_pass_support", log_label=log_label, why=why or rtype))
        elif rtype and rtype not in ("full", "teljes", "teljes kör", "full round"):
            rep.bad(ui("vg_last_pass_type", log_label=log_label, rtype=rtype))
    missing = [n for n in rounds if not rr.round_dir(cycle, n, BASE).is_dir()]
    if missing:
        rep.bad(ui("vg_missing_round_dir") + ", ".join(f"{BASE}/round-{n:02d}" for n in missing) + " (TR5)")
    elif rounds:
        rep.ok(ui("vg_round_dirs_ok", BASE=BASE))
    if any(rr.is_open_round(b) for b in blocks):
        rep.info(ui("vg_open_round_block", v1=st('in_progress').lower()))
    # A spec-ütközés őre: ha a megálló kör egy nyitott `Must fix` tétele spec-ütközéssel
    # jelölt, a hibaleírás nem javasolhatja a `06`-ot — a kimenet csak drift vagy a
    # felhasználó döntése lehet (a kód helyes javítása egy `DoD-NN` szövegével ütközik).
    check_spec_conflict_stop(cycle, rep, closed)
    # A javítás nyoma: egy javított kör döntésében a két kapu ítélete (`round-log.py fix
    # --verdict`) — enélkül nem látszik, hogy a javítás után lefutott-e az írás-hatókör és
    # a szerződés-integritás kapu.
    verdict_re = rr.gates_verdict_re()
    for b in closed:
        if rr.has_fixed_section(b["block"]) and not verdict_re.search(rr.verdict_text(b["block"])):
            rep.bad(ui("vg_no_verdict", rel=rel, v1=b['num'], v2=sec('round_fixed_items'), v3=sec('round_verdict')))


# ── SK1 — A NÉMA SKIP NEM BIZONYÍTÉK ────────────────────────────────────────
# Miért kell: egy éles ciklus egyetlen NEM vacuous tesztje `pytest.skip(...)`-pel
# lépett ki (`RUN_DEV_E2E != "true"`), a JUnit XML-ben `skipped` esetként. A
# `dod-check.py` viszont a `<skipped>` esetet `PASS`-ként indexelte — vagyis egy
# némán kihagyott dev-teszt szolgált `DoD-NN` BIZONYÍTÉKKÉNT. A javítás két
# helyen történik: a `dod-check.py`-ban a skip önálló állapot lett (nem
# bizonyíték), itt pedig bukik a kör, ha egy kihagyott teszt a plan lefedettségi
# leképezésében bizonyítékként szerepel.
#
# A join kulcsa a `03b` tesztfájl-adatlapjának `f_test_cases` mezősora:
# `**Teszt-esetek:** \`<teszt-függvény>\` → \`TC-01\` · …`
JUNIT_SUITE_TAGS = ("testsuite",)


def _plan_test_case_map(plan_text):
    """A közös leképezés (`doc_parsers.plan_test_case_map`)."""
    from doc_parsers import plan_test_case_map
    return plan_test_case_map(plan_text)


def _skipped_cases(round_dir):
    """[(teszt-kulcs, forrás-fájl)] a kör-mappa JUnit XML-jeinek `skipped` eseteiből."""
    import xml.etree.ElementTree as ET
    out = []
    for xml in sorted(Path(round_dir).rglob("*.xml")):
        try:
            root = ET.parse(xml).getroot()
        except Exception:
            continue
        suites = [root] if root.tag in JUNIT_SUITE_TAGS else root.iter("testsuite")
        for suite in suites:
            for case in suite.iter("testcase"):
                if case.find("skipped") is None:
                    continue
                cls = case.get("classname", "")
                name = case.get("name", "")
                out.append((f"{cls} > {name}".strip(" >") or name, xml.name))
    return out


def _last_round_dir(cycle):
    base = cycle / "test-report" / BASE
    if not base.is_dir():
        return None
    dirs = sorted((d for d in base.iterdir()
                   if d.is_dir() and re.fullmatch(r"round-\d+", d.name)),
                  key=lambda d: int(d.name.split("-")[1]))
    return dirs[-1] if dirs else None


def check_skipped_evidence(cycle, rep, stage):
    """SK1 — a plan által bizonyítéknak jelölt teszt nem lehet `skipped`.

    A kihagyott teszt nem ellenőriz semmit: egyetlen `pytest.skip` / `it.skip` /
    `@Disabled` a teszt elején elég lenne ahhoz, hogy a `DoD-NN` „bizonyítékot"
    kapjon. A join a plan adatlapjainak `teszt-függvény → TC-NN` leképezését veti
    össze az UTOLSÓ kör JUnit XML-jeinek `skipped` eseteivel.
    Felmentés: `SKIP-EXEMPT: <teszt-név> — <indok>` a `check-log.md`
    jegyzet-szekciójában (a `RED-EXEMPT` mintájára).
    """
    if stage != "close":
        return
    plan_text = read(cycle / "plan.md")
    if plan_text is None:
        return
    round_dir = _last_round_dir(cycle)
    if round_dir is None:
        return                      # a hiányzó kör-mappát a check_report (TR5) méri
    skipped = _skipped_cases(round_dir)
    if not skipped:
        return                      # nincs kihagyott eset — nincs mit ítélni
    case_map = _plan_test_case_map(plan_text)
    if not case_map:
        rep.info(ui("vg_sk1_no_mapping", v1=fld('f_test_cases'), name=round_dir.name, v2=len(skipped)))
        return

    log_text = read(_check_log(cycle)) or ""
    exempt = _exemptions(log_text, "SKIP-EXEMPT", key_re=r"[\w./:\[\]>-]+(?:[ \t][\w./:\[\]>-]+)*")
    exempt_norm = {_norm(k) for k in exempt}

    hits, excused = [], []
    for case_key, source in skipped:
        key_norm = _norm(case_key)
        for name, ids in case_map.items():
            if _norm(name) not in key_norm:
                continue
            label = f"`{case_key}` → {', '.join(sorted(set(ids)))} ({source})"
            if any(e in key_norm or _norm(name) in e for e in exempt_norm):
                excused.append(label)
            else:
                hits.append(label)
            break

    for label in hits:
        rep.bad(ui("vg_sk1_skipped_evidence", label=label, name=round_dir.name, v1=sec('notes')))
    if excused:
        rep.info(ui("vg_skip_exempt") + ", ".join(excused))
    if not hits:
        rep.ok(ui("vg_sk1_ok", name=round_dir.name, v1=len(skipped))
               + (ui("vg_sk1_exempted", v1=len(excused)) if excused else ""))


# ── RUN1 — KÖR-LEFEDETTSÉG ───────────────────────────────────────────────────
# Miért kell: egy éles ciklus PASS-ra zárt úgy, hogy a plan gépi futtatási
# táblájában deklarált `dev` kategória SOHA nem futott le — se nem íródott meg
# a dev-módja. Két ágens is elemezte a validálási problémákat, egyik sem vette
# észre, mert ez HIÁNY-állítás („egy deklarált kategória nem futott le"), amit
# egy LLM-review szerkezetileg rosszul lát. Determinisztikusan viszont triviális:
# a plan táblája ↔ a kör `results.json`-ja join.
#
# A `run-tests.py` a TÁBLÁBÓL futtat és a kör-mappába írja a `results.json`-t.
# Ha a mappában nincs `results.json`, akkor a kört NEM a táblából hajtották,
# hanem ad-hoc kézi parancsokból — és onnantól egyetlen `EV` kapu sem fut le,
# és nincs gépi nyoma, melyik kategória futott.

_RUN_TESTS_MODULE = None
CONVENTIONS = "conventions.md"


def _load_run_tests_module():
    """A `run-tests.py` betöltése modulként (a kötőjeles név miatt importlib).

    A tábla parse-olója (`parse_matrix`) és a fázis-értelmezője (`row_phases`)
    ott él; SZÁNDÉKOSAN nem írjuk meg másodszor — egy harmadik tábla-értelmezés
    a kapu és a futtató csendes szétcsúszását adná (a `run-tests.py` maga is így
    emeli be a `report-gate-check.py`-t)."""
    global _RUN_TESTS_MODULE
    if _RUN_TESTS_MODULE is not None:
        return _RUN_TESTS_MODULE or None
    import importlib.util
    path = Path(__file__).resolve().parent / "run-tests.py"
    if not path.exists():
        _RUN_TESTS_MODULE = False
        return None
    spec = importlib.util.spec_from_file_location("_run_tests", path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:
        _RUN_TESTS_MODULE = False
        return None
    _RUN_TESTS_MODULE = module
    return module


_SUPPORT_CACHE = {}


def support_last_round(cycle):
    """(az utolsó lezárt kör, ha zöld segédkód-kör, különben None; van-e most termék-változás; az ok) — a
    fogadó oldal újramér: a segédkód-kör csak akkor zárja le a validálást, ha a ciklusban most sincs
    termék-változás (a `run-tests.py` `cycle_product_change`-e)."""
    key = (str(cycle), BASE)
    if key in _SUPPORT_CACHE:
        return _SUPPORT_CACHE[key]
    closed = rr.closed_rounds(read(rr.report_path(cycle, BASE)))
    last = closed[-1] if closed else None
    if not last or last["type"] != "support" or "pass" not in last["result"]:
        out = (None, False, "")
    else:
        product, why = product_change(cycle)
        out = (last, product, why)
    _SUPPORT_CACHE[key] = out
    return out


def product_change(cycle):
    """(van-e termék-változás, az ok) — a hibás segédkód-tábla és a mérés hibája termék-változás."""
    rt = _load_run_tests_module()
    if rt is None:
        return True, ui("vg_no_runtests_pc")
    try:
        res = rt.cycle_product_change(cycle, CONVENTIONS, ".")
    except Exception as exc:   # noqa: BLE001 — a döntés hibája a teljes kör
        return True, str(exc)
    if res["errors"]:
        return True, ui("vg_pc_errors", v1=sec("cv_support_code"))
    return res["product_change"], res["reason"]


def quick_category(cycle):
    """(van-e futtatható gyors kategória, az ok): a `07`-ben a terv gépi táblájának `validate` fázisú
    `gyors` sora; a quick-flow-ban a `Validálási kategóriák` mező kategóriái közt a `conventions.md`
    táblájában `gyors` típusú. `nincs`, üres metszet vagy hiányzó gépi tábla → nincs."""
    rt = _load_run_tests_module()
    if rt is None:
        return False, ui("vg_no_runtests_pc")
    if is_quick_flow(cycle):
        cats, raw = quick_flow_categories(cycle)
        name = fld("f_validation_categories")
        if not cats:
            return False, ui("vg_qc_qf_no", v1=name, raw=raw or "—")
        try:
            matrix = rt.parse_matrix(Path(CONVENTIONS).read_text(encoding="utf-8"), sec("cv_test_execution"))
        except (OSError, Exception):   # noqa: BLE001
            matrix = []
        if not matrix:
            return False, ui("vg_qc_no_table")
        wanted = {_norm_category(c) for c in cats}
        hits = [r["kategoria"] for r in matrix
                if _norm_category(r["kategoria"]) in wanted and r["tipus"].startswith("gyor")]
        if not hits:
            return False, ui("vg_qc_qf_no", v1=name, raw=raw or "—")
        return True, ui("vg_qc_qf_yes", v1=name, v2=", ".join(f"`{h}`" for h in hits))
    plan_text = read(cycle / "plan.md")
    try:
        matrix = rt.parse_matrix(plan_text or "")
    except Exception:   # noqa: BLE001
        matrix = []
    if not matrix:
        return False, ui("vg_qc_no_table")
    hits = [r["kategoria"] for r in matrix if r["tipus"].startswith("gyor") and "validate" in rt.row_phases(r)]
    if not hits:
        return False, ui("vg_qc_plan_no")
    return True, ui("vg_qc_plan_yes", v1=", ".join(f"`{h}`" for h in hits))


def check_product_change(cycle, rep, folder):
    """A belépő két sora: `PRODUCT-CHANGE: yes|no — <ok>`, és `no`-nál `QUICK-CATEGORY: yes|no — <ok>`.
    A skill ebből dönt: `no` + `yes` → segédkód-kör (csak a gyors tesztek); minden más → a teljes kör.
    A ciklusvég javító hurka (`dev-test`) kivétel: ott mindig teljes kör fut."""
    if folder == "dev-test":
        return
    product, why = product_change(cycle)
    print(ui("rt_pc_line", v1="yes" if product else "no", why=why))
    if not product:
        quick, qwhy = quick_category(cycle)
        print(ui("vg_qc_line", v1="yes" if quick else "no", why=qwhy))


def _norm_category(value):
    """Kategória-név normalizálás a joinhoz: a plan celláiban `` `R06` `` és
    `**e2e**` alak is előfordul, a `results.json`-ban a nyers név áll."""
    return (value or "").strip().strip("`*_").strip().lower()


def _step_exemptions(block):
    """{kategória: indok} a kör lépés-táblájának kihagyott kategória-soraiból.

    A sor alakja (a `round-log.py --skip-category` írja):
    `| n | — | <Teszt-kategória>: `<kategória>` | — | kihagyva — <indok> |`.
    Indok nélküli „kihagyva" sor nem felmentés."""
    out = {}
    skipped = st("skipped").lower()
    for line in block.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        m = re.search(r"`([^`]+)`", cells[2])
        res = cells[4]
        if not m or not res.lower().startswith(skipped):
            continue
        reason = re.sub(r"^" + re.escape(skipped) + r"\s*[—–-]+\s*", "", res, flags=re.IGNORECASE).strip()
        if reason and reason.lower() != skipped:
            out[m.group(1)] = reason
    return out


def check_run_coverage(cycle, rep, stage):
    """RUN1 — TELJES körben lefutott-e a plan MINDEN `validate`-fázisú kategóriája.

    Csak TELJES körre mér: a könnyű kör (VD10) SZÁNDÉKOSAN futtat
    részhalmazt, ott a check minden javító körben hamis pozitívot adna.
    Ha a planban nincs gépi tábla, a check kimarad (`info`) — a régi, lezárt
    ciklusokat bukató kapu használhatatlan, és a tábla hiányát az `S1` amúgy is
    méri a `03b` lezárásakor.
    A bukott (nem PASS), bukott lépést tartalmazó kör hiányzó kategóriája csak
    `info`: a hurok az első bukott lépésnél megáll.
    Felmentés: az ADOTT kör lépés-táblájának kihagyott kategória-sora indokkal
    (`round-log.py --skip-category '<kategória>|<indok>'`); a régebbi riportok
    `RUN-EXEMPT: <kategória> — <indok>` sorát is elfogadja.
    """
    if stage != "close":
        return
    quick = is_quick_flow(cycle)
    if quick:
        # quick-flow: a validálás kategóriái a `spec-plan.md` mezőjéből — a parancsuk a
        # `conventions.md` projekt-szintű táblájában él (`--table-source conventions`)
        expected, raw = quick_flow_categories(cycle)
        if expected is None:
            rep.bad(ui("vg_qf_no_categories_run1", v1=fld('f_validation_categories')))
            return
        if not expected:
            rep.info(ui("vg_no_categories", raw=raw))
            return
    else:
        plan_text = read(cycle / "plan.md")
        if plan_text is None:
            return                      # a hiányzó plant a fázis-belépő kapu méri
        rt = _load_run_tests_module()
        if rt is None:
            rep.info(ui("vg_no_runtests_run1"))
            return
        try:
            matrix = rt.parse_matrix(plan_text)
        except Exception as exc:
            rep.info(ui("vg_table_unparsable", exc=exc))
            return
        if not matrix:
            rep.info(ui("vg_plan_no_table", v1=sec('machine_run_table')))
            return

        expected = []
        for row in matrix:
            if "validate" in rt.row_phases(row):
                expected.append(row["kategoria"])
        if not expected:
            rep.info(ui("vg_no_phase_rows", v1=st('phase_validate')))
            return
    # A telepítést érintő ciklus teljes körében a próba-telepítés lépése is kötelező
    # (próba-cél mellett: `Próba-telepítés állapota: ready`): a `results.json`-ban `sandbox` sor áll —
    # lefutott, bukott, vagy a script kimondott kimaradásával.
    rt = _load_run_tests_module()
    # A validálás dev deployja (ha a ciklus a feltételek szerint a telepítést érinti, és a
    # projekt kéri — `run-tests.py --dev-deploy` döntése): a `dev-deploy` sor a kör `results.json`-jában.
    if rt is not None and "dev-deploy" not in {_norm_category(c) for c in expected}:
        try:
            if rt.dev_deploy_decision(CONVENTIONS, cycle, BASE)[0] is True:
                expected = list(expected) + ["dev-deploy"]
        except (OSError, AttributeError):
            pass
    if rt is not None and "sandbox" not in {_norm_category(c) for c in expected}:
        try:
            conv = Path(CONVENTIONS)
            info = rt.deploy_state(conv.read_text(encoding="utf-8"))
            if info.get("trial_target") \
                    and rt.cycle_deploy_trial(cycle, conv, ci=Path(str(BASE)).name == "pr-validate")[0]:
                expected = list(expected) + ["sandbox"]
        except (OSError, AttributeError):
            pass
    source = (ui("vg_c228") if quick
              else ui("vg_c229", v1=st('phase_validate')))
    rerun = (ui("vg_c230") if quick
             else "run-tests.py --phase validate")

    report_text = read(rr.report_path(cycle, BASE))
    if report_text is None:
        return                      # a check_report már jelezte

    # A kör-blokkok: `## <Kör> N — <dátum> — <kör-típus> — <eredmény>` (a régebbi,
    # más nyelven vagy régi szóval nyitott riportokat is felismeri — round_report).
    blocks = rr.rounds(report_text)
    sup, product, _why = support_last_round(cycle)
    if sup is not None and not product:
        rep.info(ui("vg_run1_support", v1=sup["num"]))
        return
    full_rounds = [b for b in blocks if b["type"] == "full"]
    if not full_rounds:
        rep.info(ui("vg_run1_no_round", v1=st('round_type_full')))
        return

    # A MEGSZAKADT és a még NYITOTT kör kimarad: a 07 szerint a megszakadt kört
    # nem írjuk felül, hanem `megszakadt` eredménnyel lezárjuk és új kört nyitunk
    # — egy ilyen, részleges bizonyítékú kört visszamenőleg bukatni hamis pozitív
    # lenne (a fejlesztő nem tudja utólag lefuttatni). A nyitott blokkot a
    # `check_report` amúgy is jelzi.
    covered_rounds, excused_total, ignored = 0, 0, []
    for b in full_rounds:
        number, block = b["num"], b["block"]
        if rr.is_open_round(b) or rr.is_interrupted(b):
            ignored.append(number)
            continue
        exempt = {_norm_category(k): v for k, v in _step_exemptions(block).items()}
        exempt.update({_norm_category(k): v
                       for k, v in _exemptions(block, "RUN-EXEMPT",
                                               key_re=r"[^\s—–]+(?:[ \t][^\s—–]+)*").items()})
        n = int(number)
        results_path = rr.round_dir(cycle, n, BASE) / "results.json"
        if not results_path.exists():
            rep.bad(ui("vg_no_results_json", n=n, v1=st('round_type_full')))
            continue
        try:
            entries = json.loads(results_path.read_text(encoding="utf-8")).get("results", [])
        except Exception as exc:
            rep.bad(ui("vg_results_unreadable", n=n, exc=exc))
            continue
        ran = {_norm_category(e.get("kategoria")) for e in entries}
        missing, excused = [], []
        for cat in expected:
            key = _norm_category(cat)
            if key in ran:
                continue
            (excused if key in exempt else missing).append(cat)
        stopped = rr.failed_steps(block) if b["result"] != "pass" else []
        if missing and stopped:
            # A bukott kör a hurok szerint az első bukott lépésnél megáll (a statikus
            # réteg, a review vagy egy környezeti hiba után a nehéz tesztek már nem
            # futnak): a hiányzó kategória itt nem lefedettségi hiba. A PASS-t adó
            # kör mindent lefed — azt ez a kivétel nem érinti.
            rep.info(ui("vg_failed_round", n=n, v1=stopped[0]) + ", ".join(missing))
            excused_total += len(missing)
            missing = []
        for cat in missing:
            rep.bad(ui("vg_category_missing", n=n, v1=st('round_type_full'), cat=cat, source=source, rerun=rerun))
        if excused:
            excused_total += len(excused)
            rep.info(ui("vg_category_skipped", n=n) + ", ".join(excused))
        if not missing:
            covered_rounds += 1
    if ignored:
        rep.info(ui("vg_run1_skipped_rounds")
                 + ", ".join(f"round-{int(n):02d}" for n in ignored))
    if covered_rounds == len(full_rounds) - len(ignored):
        rep.ok(ui("vg_run1_ok", v1=st('round_type_full'), v2=len(full_rounds) - len(ignored), source=source, v3=len(expected))
               + (ui("vg_run1_excused", excused_total=excused_total) if excused_total else ""))


# ── RL1/RL2 — A REST-NAPLÓ SZERKEZETE ÉS A CÍMKE ↔ BIZONYÍTÉK JOIN ──────────
# Miért kell: az eddigi bizonyítékok mind KATEGÓRIA-szemcsések. A `results.json`
# a DEKLARÁLT környezetet írja, az `EV6` a körben keletkezett napló tartalmát nézi
# kategória-szinten, a JUnit XML pedig hostot nem rögzít. Azt, hogy egy KONKRÉT
# teszt hol futott, semmi nem mondta meg — a `rest-logs/` egy LAPOS HALOM volt.
# Egy éles ciklusban 50 naplófájl állt egy mappában, mind egy korábbi körből
# örökölt és `127.0.0.1`-es: a mappa TELINEK LÁTSZOTT.
#
# A `03b` oldalán a `TS-NN` fejléce `[local]`/`[remote]` címkét kap (SZÁNDÉK —
# `EV8`/`EV9`/`EV10`); itt a napló teszt-szerinti almappába kerül (BIZONYÍTÉK):
#
#     <kör-mappa>/<kategória>/rest-logs/<local|remote>/<teszt-név>/
#
# Az érték a kettő JOINJÁBAN van:
#   RL1 — útvonal ↔ TARTALOM: a `remote/` alatti napló tartalmaz-e valóban
#         nem-lokális címet (és a `local/` alatti nem csak távolit).
#   RL2 — címke ↔ BIZONYÍTÉK: minden `[remote]`-nak jelölt forgatókönyv tesztje
#         termelt-e egyáltalán remote naplót ebben a körben.
# Egy `[remote]`-nak jelölt teszt, amelynek naplói `local/` alá kerültek — vagy
# amelynek egyáltalán nincs naplója — ÖNELLENTMONDÁS.
#
# A besorolás NEM a hívott címből jön (azt a naplózó fixture a teszt SAJÁT
# jelöléséből választja), mert a cím mindkét irányban téved: egy `oc port-forward`
# mögötti `127.0.0.1` remote, egy compose service-név pedig local. Ezért az
# ÚTVONAL önmagában nem bizonyíték — a bizonyíték a mappa TARTALMA (RL1) —, a
# port-forward pedig DEKLARÁLT: a `Környezetek és végpontok` tábla `remote`
# környezetű sorainak lokálisnak látszó címei a felmentett címek.
#
# Régi ciklus nem bukhat: ha a kör-mappában nincs `local/`/`remote/` alszint,
# a konvenció nincs használatban — `info`, nem bukás.

_ANALYZE_MODULE = None


def _load_analyze_module():
    """Az `analyze-gate-check.py` betöltése modulként (a kötőjeles név miatt importlib).

    A `TS-NN` fejléc-parser (`parse_ts_blocks`, benne a `scope` mezővel) ott él;
    SZÁNDÉKOSAN nem írjuk meg harmadszor — a `03b` kapuja és a `07` kapuja
    ugyanabból az EGY parse-olóból dolgozik, különben a címke-értelmezésük
    csendben szétcsúszhatna. A fájl importálható: minden futtatható kódja
    `main()`-ben és `if __name__ == "__main__":` alatt van."""
    global _ANALYZE_MODULE
    if _ANALYZE_MODULE is not None:
        return _ANALYZE_MODULE or None
    import importlib.util
    path = Path(__file__).resolve().parent / "analyze-gate-check.py"
    if not path.exists():
        _ANALYZE_MODULE = False
        return None
    spec = importlib.util.spec_from_file_location("_analyze_gate", path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:
        _ANALYZE_MODULE = False
        return None
    _ANALYZE_MODULE = module
    return module


# A `03b` sablonja SZÓ SZERINT ezt a szabályt írja elő a célprojektnek
# (`00-project-setup.md`, TR3 kitöltési szabályok) — a két oldalnak UGYANÚGY kell
# normalizálnia, különben az RL2 néma hamis pozitívokat ad.
def _scope_dir_name(name):
    """Teszt-függvénynév → útvonal-biztos mappanév.

    `[^A-Za-z0-9._-]` → `-`, a széleken lévő `-` levágva, kisbetűsítés NINCS.
    Paraméterezett teszt: `test_foo[dev01]` → `test_foo-dev01` (EGY szint marad,
    a paraméter nem lesz külön alkönyvtár — a függvénynév-prefix így is megmarad,
    és a `_plan_test_case_map()` a függvénynévre joinol)."""
    return re.sub(r"[^A-Za-z0-9._-]", "-", (name or "").strip()).strip("-")


# `` `test_foo` → `TC-01` [remote] `` — a függvény szintjén FELÜLÍRT hatókör
# (vegyes hatókörű tesztfájlnál; a `03b` sablonja ezt engedi meg).
FUNC_SCOPE_RE = re.compile(r"`([^`]{4,})`\s*(?:→|->|=>)\s*`?T[CS]-\d+`?\s*\[(local|remote)\]",
                           re.IGNORECASE)


def _plan_func_scopes(plan_text):
    """{teszt-függvény: 'local'|'remote'} a `f_test_cases` sorok EXPLICIT címkéiből."""
    field = fld("f_test_cases")
    out = {}
    for line in plan_text.splitlines():
        clean = line.strip()
        if field.lower() not in clean.lower():
            continue
        for name, scope in FUNC_SCOPE_RE.findall(clean):
            out[name.strip().strip("`*_")] = scope.lower()
    return out


def _declared_local_looking_hosts(texts, agc, rt):
    """A DEKLARÁLT port-forward címek: a `remote` környezetű táblasorok
    lokálisnak látszó címei (`| remote | keycloak (port-forward → …) |
    \\`http://127.0.0.1:8080\\` | … |`).

    Nem találgat: a sor ALAKJÁBÓL dolgozik — nem-lokális `Környezet` cella +
    lokálisnak látszó URL. Ez az egyetlen hely, ahol egyáltalán LÁTSZIK, hogy egy
    „lokális" cím mögött osztott klaszter van."""
    out = set()
    for text in texts:
        for line in (text or "").splitlines():
            stripped = line.strip()
            if not stripped.startswith("|"):
                continue
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if len(cells) < 3 or agc._env_is_local(cells[0]):
                continue
            for host in rt.HOST_RE.findall(stripped):
                if rt.LOCAL_HOST_RE.search(host):
                    out.add(host)
    return out


def _scope_units(scope_dir):
    """A hatókör-mappa vizsgálati egységei: a `<teszt-név>/` alkönyvtárak.

    Ha nincs alkönyvtár, de vannak közvetlen fájlok, MAGA a mappa az egység —
    így a „scope-olt, de teszt-szerint nem bontott" napló is ítélet alá kerül,
    ahelyett hogy csendben kimaradna."""
    subs = sorted(d for d in scope_dir.iterdir() if d.is_dir())
    if subs:
        return [(d.name, d) for d in subs]
    if any(p.is_file() for p in scope_dir.iterdir()):
        return [(ui("vg_c232"), scope_dir)]
    return []


def _logged_hosts(unit_dir, rt):
    """Az egység szöveges naplófájljaiban szereplő hostok."""
    hosts = set()
    for path in sorted(unit_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in rt.AUDIT_TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        hosts |= set(rt.HOST_RE.findall(text))
    return hosts


def check_rest_log_scope(cycle, rep, stage, conventions_path=None):
    """RL1/RL2 — a REST-napló hatóköre: útvonal ↔ tartalom, és címke ↔ bizonyíték."""
    if stage != "close":
        return
    round_dir = _last_round_dir(cycle)
    if round_dir is None:
        return                      # a hiányzó kör-mappát a check_report (TR5) méri

    # A `local`/`remote` szint egy NAPLÓ-mappa alatt áll (`rest-logs`, `audit-logs`, …).
    # A szűkítés szándékos: egy máshova tartozó, `local`/`remote` nevű könyvtár ne
    # kerüljön ítélet alá.
    scope_dirs = [d for d in sorted(round_dir.rglob("*"))
                  if d.is_dir() and d.name in ("local", "remote")
                  and "log" in d.parent.name.lower()]
    if not scope_dirs:
        rep.info(ui("vg_rl_no_sublevel", name=round_dir.name))
        return

    rt = _load_run_tests_module()
    if rt is None:
        rep.info(ui("vg_rl_no_runtests"))
        return
    agc = _load_analyze_module()
    if agc is None:
        rep.info(ui("vg_rl_no_analyze"))
        return

    # ── A port-forward FELMENTÉS bemenete ────────────────────────────────────
    # A `Környezetek és végpontok` tábla a `specs/test-conventions.md` koordináta-
    # regiszterében áll (TC1/c), de projektenként a `conventions.md`-ben is lehet —
    # ezért MINDKETTŐT beolvassuk. Ha egyik sem elérhető, a check FUT TOVÁBB, csak a
    # felmentés nem alkalmazható; az üzenet ezt kimondja.
    decl_texts, decl_sources = [], []
    for label, path in (("conventions.md", Path(conventions_path) if conventions_path else None),
                        ("test-conventions.md", cycle.parent / "test-conventions.md")):
        if path is not None and path.is_file():
            decl_texts.append(read(path) or "")
            decl_sources.append(label)
    exempt_hosts = _declared_local_looking_hosts(decl_texts, agc, rt)
    no_decl_hint = ("" if decl_sources else
                    ui("vg_c231"))

    # ── RL1 — útvonal ↔ tartalom ─────────────────────────────────────────────
    # A bukást LOKÁLISAN tartjuk számon: a `rep.failed` az egész futásra vonatkozik,
    # abból nem derülne ki, hogy az RL1 maga rendben volt-e.
    checked, excused, rl1_failed = 0, [], False
    for scope_dir in scope_dirs:
        for unit_name, unit_dir in _scope_units(scope_dir):
            checked += 1
            hosts = _logged_hosts(unit_dir, rt)
            remote_hosts = {h for h in hosts if not rt.LOCAL_HOST_RE.search(h)}
            rel = unit_dir.relative_to(round_dir)
            if scope_dir.name == "remote":
                if remote_hosts:
                    continue
                if hosts & exempt_hosts:
                    excused.append(ui("vg_c235", rel=rel, v1=', '.join(sorted(hosts & exempt_hosts))))
                    continue
                rl1_failed = True
                rep.bad(ui("vg_rl1_local_remote", unit_name=unit_name, rel=rel, no_decl_hint=no_decl_hint))
            elif hosts and not (hosts - remote_hosts):
                rl1_failed = True
                rep.bad(ui("vg_rl1_remote_local", unit_name=unit_name, rel=rel, v1=', '.join(sorted(remote_hosts))))

    if not rl1_failed:
        rep.ok(ui("vg_rl1_ok", name=round_dir.name, v1=len(scope_dirs), checked=checked)
               + (ui("vg_rl1_port_forward", v1=len(excused)) if excused else ""))
    if excused:
        rep.info(ui("vg_rl1_pf_exempt") + ", ".join(excused))

    # ── RL2 — címke ↔ bizonyíték join ────────────────────────────────────────
    plan_text = read(cycle / "plan.md")
    if plan_text is None:
        return                      # a hiányzó plant a fázis-belépő kapu méri
    try:
        blocks = agc.parse_ts_blocks(plan_text)
    except Exception as exc:
        rep.info(ui("vg_ts_unparsable", exc=exc))
        return
    remote_ids = {b["id"] for b in blocks if b.get("scope") == "remote"}
    explicit = _plan_func_scopes(plan_text)
    if not remote_ids and "remote" not in explicit.values():
        rep.info(ui("vg_rl2_no_remote"))
        return

    case_map = _plan_test_case_map(plan_text)
    # A leképezés `TC-NN`/`TS-NN`-re mutat, a hatókör viszont a `TS-NN`-en van. Ha egy
    # függvény CSAK `TC-NN`-re hivatkozik (unit-eset), az definíció szerint izolált,
    # tehát `local` — nem hiányzó remote, kimarad az RL2-ből.
    remote_funcs = {name for name, ids in case_map.items() if set(ids) & remote_ids}
    remote_funcs |= {name for name, sc in explicit.items() if sc == "remote"}
    remote_funcs -= {name for name, sc in explicit.items() if sc == "local"}
    if not remote_funcs:
        rep.info(ui("vg_rl2_no_mapping", v1=fld('f_test_cases')))
        return

    have = set()
    for scope_dir in scope_dirs:
        if scope_dir.name != "remote":
            continue
        have |= {d.name for d in scope_dir.iterdir() if d.is_dir()}

    log_text = read(_check_log(cycle)) or ""
    scope_exempt = _exemptions(log_text, "SCOPE-EXEMPT", key_re=r"[\w./:\[\]-]+")
    exempt_dirs = {_scope_dir_name(k) for k in scope_exempt}

    missing, rl2_excused = [], []
    for name in sorted(remote_funcs):
        want = _scope_dir_name(name)
        # PREFIX-illesztés: a plan `test_foo` bejegyzése illeszkedik a paraméterezett
        # `test_foo-dev01` mappára is — enélkül minden paraméterezett teszt hamisan
        # hiányzónak látszana.
        if any(d == want or d.startswith(want) for d in have):
            continue
        if want in exempt_dirs or any(want.startswith(e) or e.startswith(want) for e in exempt_dirs):
            rl2_excused.append(name)
            continue
        missing.append(name)

    for name in missing:
        ids = ", ".join(sorted(set(case_map.get(name, [])) & remote_ids)) or "[remote]"
        rep.bad(ui("vg_rl2_no_log", name=name, ids=ids, name2=round_dir.name, v1=_scope_dir_name(name), v2=sec('notes')))
    if rl2_excused:
        rep.info(ui("vg_rl2_exempt") + ", ".join(rl2_excused))
    if not missing:
        rep.ok(ui("vg_rl2_ok", name=round_dir.name, v1=len(remote_funcs))
               + (ui("vg_rl2_exempted", v1=len(rl2_excused)) if rl2_excused else ""))


def is_quick_flow(cycle):
    """Quick-flow ciklus: nincs `plan.md`, a spec és a terv a `spec-plan.md`."""
    return not (cycle / "plan.md").exists() and (cycle / "spec-plan.md").exists()


# A `spec-plan.md` kategória-sora: `**<Validálási kategóriák>:** a, b · **<Dev-teszt
# kategóriák>:** c`. A régebbi quick-flow ciklusok egyetlen, angol nevű mezője
# (`Post-merge test categories`) a validálás kategóriáiként olvasódik.
_LEGACY_QF_CATEGORIES = "Post-merge test categories"


def quick_flow_categories(cycle):
    """(kategóriák listája, nyers érték) a `spec-plan.md`-ből, vagy (None, None),
    ha a mező hiányzik. A `nincs` / `none` érték → ([], nyers érték)."""
    text = read(cycle / "spec-plan.md") or ""
    for name in (fld("f_validation_categories"), _LEGACY_QF_CATEGORIES):
        m = re.search(r"\*\*" + re.escape(name) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
        if not m:
            continue
        raw = re.split(r"\s+·\s+|\*\*", m.group(1))[0].strip().strip("`").strip()
        if re.match(r"^(nincs|none)\b", raw, re.IGNORECASE):
            return [], raw
        cats = [c.strip().strip("`*").strip() for c in raw.split(",")]
        return [c for c in cats if c and not c.startswith("<")], raw
    return None, None


def check_quick_flow_start(cycle, rep):
    spec = get_status(cycle / "spec-plan.md")
    if spec is None:
        rep.bad(ui("vg_qf_no_status"))
    elif spec in (st("ready_for_tasks").lower(), st("done").lower()):
        rep.ok(ui("vg_qf_status", spec=spec))
    else:
        rep.bad(ui("vg_qf_bad_status", spec=spec, v1=st('ready_for_tasks'), v2=st('done')))
    cats, raw = quick_flow_categories(cycle)
    if cats is None:
        rep.bad(ui("vg_qf_no_categories", v1=fld('f_validation_categories')))
    elif not cats:
        rep.info(ui("vg_no_categories_review", raw=raw))
    else:
        rep.info(ui("vg_categories") + ", ".join(cats))
    check_quick_flow_inventory(cycle, rep, cats)


def quick_flow_inventory_section(text):
    """The body of the `spec-plan.md`'s `## <Érintett leltár-tesztek>` section, or None."""
    lines = (text or "").splitlines()
    title = sec("qf_inventory_tests").lower()
    for i, line in enumerate(lines):
        m = re.match(r"^(#{2,4})\s+(.*)$", line)
        if m and title in m.group(2).lower():
            body = []
            for nxt in lines[i + 1:]:
                h = re.match(r"^(#{1,6})\s", nxt)
                if h and len(h.group(1)) <= len(m.group(1)):
                    break
                body.append(nxt)
            return "\n".join(body)
    return None


def check_quick_flow_inventory(cycle, rep, cats):
    """D12: the quick-flow picks its affected tests from the test inventory. The `spec-plan.md` names them in
    `## <Érintett leltár-tesztek>` (`TI-…` rows, or `nincs` + a reason); every named item exists, is not retired,
    and its category is among the validation categories — so the validation runs it, and its result is linked to
    its Testmo inventory case (as `TR1`/`TR4` in the full flow)."""
    import doc_parsers as dp
    items = dp.read_inventory(cycle.parent.parent if cycle.parent.name == "specs" else Path("."))
    if items is None:
        rep.info(ui("vg_qf_inv_none", path=dp.INVENTORY_DIR))
        return
    body = quick_flow_inventory_section(read(cycle / "spec-plan.md"))
    if body is None:
        rep.bad(ui("vg_qf_inv_no_section", v1=sec("qf_inventory_tests")))
        return
    ids = []
    for m in dp.TI_NUM_RE.finditer(body):
        if m.group(0).upper() not in ids:
            ids.append(m.group(0).upper())
    if not ids:
        if re.search(r"\b(nincs|none)\b", body, re.IGNORECASE):
            rep.info(ui("vg_qf_inv_empty_ok", v1=sec("qf_inventory_tests")))
        else:
            rep.bad(ui("vg_qf_inv_empty", v1=sec("qf_inventory_tests")))
        return
    by_id = {str(i.get("id") or "").upper(): i for i in items}
    bad = 0
    for ti in ids:
        it = by_id.get(ti)
        if it is None:
            bad += 1
            rep.bad(ui("vg_qf_inv_unknown", ti=ti, path=dp.INVENTORY_DIR))
        elif it.get("retired"):
            bad += 1
            rep.bad(ui("vg_qf_inv_retired", ti=ti, v1=st("retired")))
        elif cats is not None and (it.get("category") or "") not in cats:
            bad += 1
            rep.bad(ui("vg_qf_inv_category", ti=ti, cat=it.get("category") or "?", v1=fld("f_validation_categories")))
    if not bad:
        rep.ok(ui("vg_qf_inv_ok", n=len(ids), v1=", ".join(ids[:8]) + (" …" if len(ids) > 8 else "")))


def check_deploy_drift(cycle, rep, folder):
    """A belépő újramérése a diffből (teljes flow): ha a ciklus fő ág óta változott fájljai a
    `conventions.md` `## Telepítést érintő változások` egy `files` mintájára esnek, de a terv
    `Telepítést érint` mezője nem `igen`, a terv tartalmilag hiányos — a validálás nem indul, a
    drift útja jön (a ciklusvég javító hurka — `dev-test` — kivétel: a terv ott már átment)."""
    if folder == "dev-test" or is_quick_flow(cycle):
        return
    plan_text = read(cycle / "plan.md")
    rt = _load_run_tests_module()
    if plan_text is None or rt is None:
        return
    try:
        info = rt.deploy_state(Path(CONVENTIONS).read_text(encoding="utf-8"))
    except OSError:
        return
    active = info["state"] == "ready" or info.get("trial_status") in ("ready", "planned", "needed")
    if not active:
        return
    from doc_parsers import deploy_affected_by_paths, deploy_affected_field, deploy_trial_field
    field = deploy_affected_field(plan_text)
    if field["value"] == "yes":
        # A terv kipróbálási döntése kötelező a telepítést érintő ciklusban — csendes alapérték
        # nincs. A PR körében (`pr-validate`) a tény dönt, ott nem kell.
        if folder != "pr-validate" and deploy_trial_field(plan_text)["value"] is None:
            rep.bad(ui("vg_deploy_trial_missing", name=fld("f_deploy_trial"), v1=fld("f_deploy_affected"),
                       cycle=cycle.as_posix(), folder=folder))
        return
    if not info["deploy_files"]:
        return
    hits = deploy_affected_by_paths(rt.changed_paths_since_main("."), info["deploy_files"])
    if not hits:
        return
    rep.bad(ui("vg_deploy_drift", v1=", ".join(f"`{h}`" for h in hits[:6]), v2=sec("cv_deploy_conditions"),
               name=fld("f_deploy_affected"), found=field["raw"] or "—", cycle=cycle.as_posix(), folder=folder))


def check_start_statuses(cycle, rep):
    if is_quick_flow(cycle):
        check_quick_flow_start(cycle, rep)
        return
    plan = get_status(cycle / "plan.md")
    spec = get_status(cycle / "spec.md")
    if plan is None:
        rep.info(ui("vg_plan_no_status"))
    elif plan in (st("ready_for_tasks").lower(), st("done").lower()):
        rep.ok(ui("vg_plan_status", plan=plan))
    else:
        rep.bad(ui("vg_plan_bad_status", plan=plan, v1=st('ready_for_tasks'), v2=st('done')))
    if spec is None:
        rep.info(ui("vg_spec_no_status"))
    elif spec in (st("ready_for_plan").lower(), st("done").lower()):
        rep.ok(ui("vg_spec_status", spec=spec))
    else:
        rep.bad(ui("vg_spec_bad_status", spec=spec, v1=st('ready_for_plan'), v2=st('done')))


def check_env_variables(cycle, rep, conventions_path):
    """A validálás tesztsorainak `${VAR}` hivatkozásai be vannak-e állítva — a kör
    ELŐTT, név szerint (nem egy kategória két másodperces bukásaként).

    A `.alespec-secrets/` mappát a `run-tests.py` is betölti; itt ugyanaz a betöltő fut, így
    ami innen hiányzik, az a futtatónak is hiányozna. A teljes flow-ban a terv
    `validate` fázisú sorai, a quick-flow-ban a `conventions.md` projekt-szintű
    táblájának a `spec-plan.md`-ben felsorolt kategóriái számítanak."""
    rt = _load_run_tests_module()
    if rt is None:
        rep.info(ui("vg_no_runtests_vars"))
        return
    from doc_parsers import cell_variables, parse_matrix, unresolved_variables
    from secrets_env import load_secrets
    load_secrets(quiet=True)
    if is_quick_flow(cycle):
        cats, _raw = quick_flow_categories(cycle)
        text = read(Path(conventions_path)) or ""
        rows = parse_matrix(text, sec("cv_test_execution"))
        wanted = {c.lower() for c in (cats or [])}
        rows = [r for r in rows if r["kategoria"].lower() in wanted]
    else:
        rows = [r for r in parse_matrix(read(cycle / "plan.md") or "")
                if "validate" in rt.row_phases(r)]
    missing = unresolved_variables(rows)
    if missing:
        for name, cats in missing.items():
            rep.bad(ui("vg_var_unset", name=name, v1=', '.join(f'`{c}`' for c in cats)))
    elif any(cell_variables(r) for r in rows):
        rep.ok(ui("vg_vars_ok"))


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

# ── --pr-ready: the entry gate of `09a`, by flow ──────────────────

def _pr_round_module():
    """`pr-round.py` (a hyphenated name) as a module: the quick flow's DS23.2 measures the way `pr-round.py fresh`
    does — the last green round's commit and code fingerprint."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("_pr_round", Path(__file__).resolve().parent / "pr-round.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _pr_main_branch(conventions):
    m = re.search(r"\*\*" + re.escape(fld("f_main_branch")) + r":\*\*[ \t]*`?([\w./-]+)", read(Path(conventions)) or "")
    return m.group(1) if m else "main"


def _status_done(path):
    value = get_status(path)
    return value is not None and value.startswith(st("done").lower()), value


def check_pr_ready(cycle, args):
    """`--pr-ready` — one call on the entry of `09a`: the flow from the files (`plan.md` → full; `spec-plan.md`
    without `plan.md` → quick-flow), then per flow the documents `done`, no `[validate-loop]` marker, the review gate
    (the training acceptance counts, as at `--review-only`), the doc-sync (full: `doc-sync-plan.md` without an open
    item, no open question, DS22 green; quick-flow: the narrow doc-sync's DS22 with the cycle's marker — no
    `doc-sync-plan.md`, no `08`), and DS23.2 (full: no code change since the last `08-doc-sync` commit; quick-flow: no
    code change since the last green validation round, by its commit and fingerprint). `exit 1` → the missing
    condition and the command that makes it up."""
    import subprocess
    quick = is_quick_flow(cycle)
    name = cycle.as_posix().rstrip("/")
    validate_cmd = f"/as-validate-quick-flow input: @{name}" if quick else f"/as-validate input: @{name}"
    doc_sync_cmd = validate_cmd if quick else f"/as-doc-sync input: @{name}"
    print(ui("vg_pr_title", cycle=cycle, flow="quick-flow" if quick else "full"))
    rep = Report()
    # 1. the documents
    docs = ("spec-plan.md", "tasks.md") if quick else ("spec.md", "plan.md", "tasks.md")
    for doc in docs:
        done_, value = _status_done(cycle / doc)
        want = st("done")
        if doc == "spec-plan.md":
            # the quick-flow's validation writes `done` into `tasks.md` only: the approved `spec-plan.md` stays
            # `ready_for_tasks` (the entry of the validation accepts the same two values)
            done_ = done_ or bool(value and value.startswith(st("ready_for_tasks").lower()))
            want = f"{st('ready_for_tasks')} / {st('done')}"
        if done_:
            rep.ok(ui("vg_pr_doc_done", doc=doc))
        else:
            rep.bad(ui("vg_pr_doc_not_done", doc=doc, value=value or "—", done=want, cmd=validate_cmd))
    tasks = read(cycle / "tasks.md") or ""
    if "[validate-loop]" in tasks:
        rep.bad(ui("vg_pr_validate_loop", cmd=validate_cmd))
    # 2. the review gate (RV1) — the training acceptance counts as a valid closing
    accept = training_accepted(cycle, BASE)
    rev = Report(accepted=bool(accept), stopped=bool(accept and accept.get("stopped")))
    check_review(cycle, rev, "close", require_review=True)
    if rev.failed:
        rep.bad(ui("vg_pr_review_bad", cmd=validate_cmd))
    # 3. the doc-sync
    here = Path(__file__).resolve().parent
    if not quick:
        plan = cycle / "doc-sync-plan.md"
        if not plan.is_file():
            rep.bad(ui("vg_pr_no_doc_sync_plan", cmd=doc_sync_cmd))
        elif re.search(r"(?m)^\s*[-*]\s+\[ \]", read(plan) or ""):
            rep.bad(ui("vg_pr_doc_sync_open", cmd=doc_sync_cmd))
        if re.search(r"(?m)^\s*[-*]\s+\[ \]\s*Q", read(cycle / "doc-sync-questions.md") or ""):
            rep.bad(ui("vg_pr_doc_sync_questions", cmd=doc_sync_cmd))
    ds22 = [sys.executable, str(here / "ds22-gate-check.py"), "docs-generated/"]
    if quick:
        from cycle_ids import fmt, parse
        cid = parse(cycle.name)
        ds22 += ["--marker", f"cycle-{fmt(cid)}" if cid else cycle.name, "--spec-file", str(cycle / "spec-plan.md")]
        # the narrow doc-sync's files (QD3): `docs-generated/` changed on the cycle's branch, without the inventory
        main = _pr_main_branch(args.conventions)
        mb = subprocess.run(["git", "merge-base", main, "HEAD"], capture_output=True, text=True)
        if mb.returncode == 0 and mb.stdout.strip():
            diff = subprocess.run(["git", "diff", "--name-only", mb.stdout.strip(), "HEAD", "--", "docs-generated/"],
                                  capture_output=True, text=True, encoding="utf-8", errors="replace")
            for path in diff.stdout.splitlines():
                rel = path.split("/", 1)[-1]
                # the index (`README.md`) carries no marker; the inventory has its own gate
                if path.strip() and rel != "README.md" and not rel.startswith("test-inventory/") and Path(path).is_file():
                    ds22 += ["--changed-file", rel]
    if Path("docs-generated").is_dir():
        r = subprocess.run(ds22, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode == 0:
            rep.ok(ui("vg_pr_ds22_ok"))
        else:
            # the failing checks: the `FAIL` lines and their detail lines
            tail = [ln for ln in (r.stdout + r.stderr).splitlines()
                    if ("FAIL" in ln or "MISSING" in ln or ln.startswith("  - ")) and not ln.startswith("## ")][:8]
            rep.bad(ui("vg_pr_ds22_bad", cmd=doc_sync_cmd) + "".join(f"\n      {ln}" for ln in tail))
    else:
        rep.bad(ui("vg_pr_no_docs_generated", cmd=doc_sync_cmd))
    # 4. DS23.2 — has code changed since the doc-sync (full) / the green round (quick-flow)?
    try:
        pr = _pr_round_module()
    except Exception as exc:      # the measurement did not run — the gate does not guess
        print(ui("vg_pr_no_pr_round", error=str(exc)), file=sys.stderr)
        return 2
    if quick:
        last, data, commit, why = pr._green_round(cycle)
        why = why or pr._round_clean(data, commit)
        if not why and not pr._ancestor(commit, "HEAD"):
            why = ui("prr_fresh_round_off_branch", v1=commit[:12])
        if not why:
            fp = pr._round_fingerprint(data)
            if fp:
                cmp = pr.compare_round(data, commit)
                if cmp["state"] in ("changed", "old_formula", "untracked"):
                    why = ui("prr_fresh_fingerprint_changed", v1=commit[:12], files=pr.changed_text(cmp)) \
                        if cmp["state"] == "changed" else ui("vg_pr_round_state", state=cmp["state"], v1=commit[:12])
                elif cmp["state"] == "error":
                    return 2
            else:
                code, _changed = pr._code_diff(commit)
                if code == 1:
                    why = ui("prr_run_no_fp_code_changed", v1=commit[:12])
                elif code != 0:
                    return 2
        if why:
            rep.bad(ui("vg_pr_ds23_quick", why=pr._strip_run(why) if hasattr(pr, "_strip_run") else why,
                       cmd=validate_cmd))
        else:
            rep.ok(ui("vg_pr_ds23_ok_quick", v1=commit[:12]))
    else:
        ds = pr._last_doc_sync(cycle)
        if ds is None:
            rep.bad(ui("vg_pr_no_doc_sync_commit", cmd=doc_sync_cmd))
        else:
            code, changed = pr._code_diff(ds)
            if code == 1:
                rep.bad(ui("vg_pr_ds23_full", v1=ds[:12], files=", ".join(changed[:8]) + (" …" if len(changed) > 8 else ""),
                           cmd=doc_sync_cmd))
            elif code != 0:
                return 2
            else:
                rep.ok(ui("vg_pr_ds23_ok_full", v1=ds[:12]))
    print(ui("vg_result") + (ui("vg_failed_fix_above") if rep.failed else "OK"))
    return 1 if rep.failed else 0


def main():
    _force_utf8_output()
    parser = argparse.ArgumentParser(description=ui("vg_h188"))
    parser.add_argument("cycle_dir", help=ui("vg_h189"))
    parser.add_argument("--stage", choices=["start", "close"], default="close")
    parser.add_argument("--require-review", action="store_true",
                        help=ui("vg_h190"))
    parser.add_argument("--review-only", action="store_true",
                        help=ui("vg_h191"))
    parser.add_argument("--folder", default=rr.DEFAULT_BASE,
                        help=ui("vg_h192"))
    parser.add_argument("--require-test-review", action="store_true",
                        help=ui("vg_h193"))
    parser.add_argument("--conventions", default="conventions.md",
                        help=ui("vg_h194"))
    parser.add_argument("--pr-ready", action="store_true", help=ui("vg_h_pr_ready"))
    args = parser.parse_args()
    global CONVENTIONS
    CONVENTIONS = args.conventions

    cycle = Path(args.cycle_dir)
    if not cycle.is_dir():
        print(ui("vg_no_cycle_dir", cycle=cycle), file=sys.stderr)
        return 2
    # Az el nem döntött (`undecided`) teszt-riport: a kapu nem talál ki helyette értéket.
    from doc_parsers import stop_if_undecided
    if stop_if_undecided("test_report", CONVENTIONS):
        return 2
    global BASE
    BASE = args.folder
    if args.pr_ready:
        return check_pr_ready(cycle, args)

    accept = training_accepted(cycle, BASE) if args.stage == "close" else None
    rep = Report(accepted=bool(accept), stopped=bool(accept and accept.get("stopped")))
    if accept and accept.get("stopped"):
        print(ui("vg_training_accept_stopped", failure=accept.get("failure") or "—"))
    elif accept:
        print(ui("vg_training_accept", round=accept.get("round"), items=", ".join(accept.get("items") or []) or "—"))
    if args.review_only:
        print(ui("vg_review_title", cycle=cycle))
        skipped = cycle / "test-report" / BASE / "skipped.md"
        if (BASE != rr.DEFAULT_BASE and skipped.exists()
                and not rr.report_path(cycle, BASE).exists()):
            # A PR köre kihagyta a validálást (a helyi PASS ugyanarra a kódra szól):
            # a merge-kapu a helyi kör táblájából olvas, a `skipped.md` mutatóján át.
            rep.info(ui("vg_base_round_skipped", v1=skipped.relative_to(cycle).as_posix(), BASE=BASE, DEFAULT_BASE=rr.DEFAULT_BASE))
            BASE = rr.DEFAULT_BASE
        check_review(cycle, rep, "close", require_review=True)
        print(ui("vg_result") + (ui("vg_failed_fix_above") if rep.failed else "OK"))
        return 1 if rep.failed else 0

    print(ui("vg_title", cycle=cycle, stage=args.stage))
    if args.stage == "start":
        check_start_statuses(cycle, rep)
        check_env_variables(cycle, rep, args.conventions)
        check_deploy_drift(cycle, rep, args.folder)
        check_product_change(cycle, rep, args.folder)
    check_tasks(cycle, rep, args.stage, args.folder)
    if args.stage == "start":
        check_fingerprint(cycle, rep, args.folder)
    check_command_integrity(cycle, rep, args.stage)
    check_red_proof(cycle, rep, args.stage)
    check_dod(cycle, rep, args.stage)
    check_input_from_prev(cycle, rep, args.stage)
    check_implement_sources(cycle, rep, args.stage)
    check_review(cycle, rep, args.stage, args.require_review)
    check_test_review(cycle, rep, args.stage, args.require_test_review)
    check_report(cycle, rep, args.stage)
    check_run_coverage(cycle, rep, args.stage)
    check_skipped_evidence(cycle, rep, args.stage)
    check_rest_log_scope(cycle, rep, args.stage, conventions_path=args.conventions)

    print(ui("vg_result") + (ui("vg_failed_fix_above") if rep.failed else "OK"))
    return 1 if rep.failed else 0


if __name__ == "__main__":
    sys.exit(main())
