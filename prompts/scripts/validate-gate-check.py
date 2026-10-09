#!/usr/bin/env python3
"""07-validate gyűjtőkapu — a fázis apró, determinisztikus ellenőrzései egyben.

Miért kell: ezek mind tiszta regex-kérdések, mégis ma mindegyikért be kell
olvasni egy-egy fájlt a fő kontextusba (spec.md, tasks.md, code-review.md,
validate-input-from-prev.md, validation-report.md). Egyetlen szkript-hívás
kiváltja mindet, és tíz sorban válaszol.

Két szakasz:

  --stage start   (a fázis elején, az Előfeltétel lépéshez)
    · tasks.md státusza `Validálásra kész` (vagy `[validate-loop]` markeres
      folytatás), plan.md / spec.md státusza elfogadható értéken áll
    · a `[validate-loop]` marker jelenléte → megszakadt hurok jelzése
    · nyitott `validate-input-from-prev.md` tételek felsorolása (IP1, INFO)
    · a validálás tesztsorainak `${VAR}` hivatkozásai be vannak-e állítva (a
      környezetben vagy a `.alespec-secrets/` mappában) — a hiány a kör ELŐTT állít meg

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
    · a tesztek átnézése (`round-NN/test-review.md`, a `test-reviewer` írja a zöld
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

from lang_keys import fld, sec, st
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
    def __init__(self):
        self.failed = False

    def ok(self, msg):
        print(f"  ✓ {msg}")

    def info(self, msg):
        print(f"  · {msg}")

    def bad(self, msg):
        print(f"  ✗ {msg}")
        self.failed = True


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
        rep.bad("tasks.md nem található")
        return
    status = get_status(path) or "—"
    if stage == "start":
        pr_round_done = (folder in ("pr-validate", "dev-test") and st("done").lower() in status
                         and "[validate-loop]" not in status)
        if st("ready_for_validate").lower() in status:
            rep.ok(f"tasks.md státusz: {status}")
        elif pr_round_done:
            # a PR köre és a ciklusvég dev-teszt hurka a helyi, zöld validálás UTÁN fut:
            # a tasks.md már `Kész`
            rep.ok(f"tasks.md státusz: {status} (a {folder} körében elfogadott)")
        else:
            back = "a quick-flow 3. fázisára" if is_quick_flow(cycle) else "a 06-ra"
            rep.bad(f"tasks.md státusz: '{status}' — a validálás "
                    f"`{st('ready_for_validate')}`-t vár (vissza {back})")
        if "[validate-loop]" in status:
            rep.info("`[validate-loop]` marker → megszakadt önjavító hurok folytatása")
        return
    main, fixes = split_sections(text)
    open_main = len(re.findall(r"^\s*- \[ \]", main, re.MULTILINE))
    open_fix = len(re.findall(r"^\s*- \[ \]", fixes, re.MULTILINE))
    if open_main == 0:
        rep.ok("tasks.md: minden alap-task `[x]`")
    else:
        rep.bad(f"tasks.md: {open_main} nyitott task a fő szekciókban")
    if open_fix:
        rep.bad(f"tasks.md: {open_fix} nyitott javító-task ({' / '.join(FIX_SECTIONS)})")
    if "[validate-loop]" in (status or ""):
        rep.info("`[validate-loop]` marker még fent van (PASS-nál le kell venni)")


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
    beépített drift `## drift-NN` taskjait az `implement-fixer` a kör mappájába naplózza,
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
        rep.info("check-log.md: nincs (a CK1 join kimarad — régi ciklusban nem feltétlenül van napló)")
        return
    if tasks_text is None:
        return                      # a check_tasks már jelezte
    rows = _log_table_rows(log_text) + _round_task_rows(cycle)
    if not rows:
        rep.info("check-log.md: nincs értelmezhető tábla-sor (a CK1 join kimarad)")
        return

    row_map, sloppy = {}, []
    for lineno, task_cell, cmd_cell, _result in rows:
        ids = TASK_ID_RE.findall(task_cell)
        if len(ids) != 1:
            sloppy.append(f"{lineno}. sor: `{task_cell}`")
            continue
        row_map.setdefault(ids[0], []).append(cmd_cell)
    if sloppy:
        rep.bad(f"check-log.md: {len(sloppy)} sor `Task` cellája nem PONTOSAN egy azonosító "
                f"(intervallum/felsorolás tilos — CK1): " + " · ".join(sloppy[:5])
                + " — a várt alak egy task-azonosító (`T012`, `T030a`), task nélküli javításnál a "
                  "hibaleírás számával: `TFV02` (a `failed-validation-02.md` javítása)")
    else:
        rep.ok(f"check-log.md: mind a {len(rows)} sor egyetlen task-azonosítóhoz tartozik (CK1)")

    exempt = _exemptions(log_text, "CK-DEVIATION")
    checks = [(tid, cmd) for tid, marker, cmd in parse_task_markers(tasks_text) if marker == "CHECK"]
    if not checks:
        rep.info("tasks.md: nincs `[CHECK]` task (a CK1 join kimarad)")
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
        rep.bad(f"check-log.md: {len(missing)} `[CHECK]` taskhoz nincs saját naplósor (CK1): "
                + ", ".join(missing[:10])
                + " — futtasd egyenként, vagy indokolj `CK-DEVIATION:` sorral")
    if unfiltered:
        rep.bad(f"check-log.md: {len(unfiltered)} `[CHECK]` naplósora nem tartalmazza a task "
                f"parancsának teszt-szűrőjét (összevont/szűrő nélküli futás — CK1): "
                + ", ".join(unfiltered[:10]))
    if not missing and not unfiltered:
        rep.ok(f"minden `[CHECK]` task ({len(checks)}) szó szerint, egyenként futott (CK1)")
    if exempt:
        rep.info(f"CK-DEVIATION felmentés: {', '.join(sorted(exempt))}")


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
        rep.info("check-log.md: nincs (a RED1 join kimarad)")
        return
    if tasks_text is None:
        return
    reds = [tid for tid, marker, _cmd in parse_task_markers(tasks_text) if marker == "RED"]
    if not reds:
        rep.info("tasks.md: nincs `[RED]` task (a RED1 join kimarad)")
        return
    failing = set()
    for _lineno, task_cell, _cmd, result in _log_table_rows(log_text) + _round_task_rows(cycle):
        ids = TASK_ID_RE.findall(task_cell)
        if len(ids) == 1 and "✗" in result:
            failing.add(ids[0])
    exempt = _exemptions(log_text, "RED-EXEMPT")
    missing = [t for t in reds if t not in failing and t not in exempt]
    if missing:
        rep.bad(f"check-log.md: {len(missing)} `[RED]` taskhoz nincs bukott (`✗`) futás (RED1): "
                + ", ".join(missing[:10])
                + " — a tesztnek BUKNIA kell, mielőtt a task lezárul; ha nem tud bukni, "
                  "`RED-EXEMPT: <task> — <indok>` sor a napló jegyzet-szekciójában")
    else:
        rep.ok(f"minden `[RED]` task ({len(reds)}) bukás-bizonyítékkal zárult (RED1)")
    if exempt:
        rep.info(f"RED-EXEMPT felmentés: {', '.join(sorted(exempt))}")


def check_dod(cycle, rep, stage):
    if is_quick_flow(cycle):
        rep.info("quick-flow ciklus: nincs DoD-kapu (a spec-plan.md-ben nincs `DoD-NN`)")
        return
    path = cycle / "spec.md"
    text = read(path)
    if text is None:
        rep.bad("spec.md nem található")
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
                rep.bad("spec.md: a DoD-pontoknak nincs `DoD-NN` azonosítójuk (DI1) — pótold, "
                        "mielőtt naplózol (a számláló szó szerinti névegyezésre épül)")
                return
        rep.info("spec.md: nem találtam `DoD-NN` azonosítót")
        return
    dupes = {i for i in ids if ids.count(i) > 2}   # a hivatkozások miatt >2 a gyanús
    if dupes:
        rep.info(f"spec.md: `DoD-{'/'.join(sorted(dupes))}` többször szerepel (hivatkozás vagy duplikátum)")
    rep.ok(f"spec.md: {len(set(ids))} DoD-pont, mind azonosítóval (DI1)")
    if stage == "close":
        open_dod = [l.strip() for l in lines if re.match(r"^\s*- \[ \]", l)]
        if open_dod:
            rep.bad(f"spec.md: {len(open_dod)} DoD-pont még nincs kipipálva: "
                    + ", ".join(re.search(r"DoD-\d+", l).group(0) for l in open_dod))
        else:
            rep.ok("spec.md: minden DoD-pont `[x]`")


def check_input_from_prev(cycle, rep, stage):
    path = cycle / "validate-input-from-prev.md"
    text = read(path)
    if text is None:
        rep.info("validate-input-from-prev.md: nincs (nem hiba)")
        return
    open_items = re.findall(r"^\s*- \[ \].*$", text, re.MULTILINE)
    if not open_items:
        rep.ok("validate-input-from-prev.md: minden tétel lezárva (IP1)")
    elif stage == "start":
        rep.info(f"validate-input-from-prev.md: {len(open_items)} nyitott tétel — "
                 "dolgozd fel a test-runner indítása ELŐTT:")
        for item in open_items[:10]:
            print(f"      {item.strip()}")
    else:
        rep.bad(f"validate-input-from-prev.md: {len(open_items)} nyitott tétel (IP1) — "
                "PASS előtt mindet le kell zárni")


def _check_legacy_review(path, label, rep, required):
    """Egy régi ciklus egyetlen review-jelentésének kapuja: létezés ·
    befejezettség (RV-INC) · nincs `Must fix` tétel. A jelentés diagnózis (pipa
    nincs benne): minden `Must fix` szakaszbeli tétel nyitott."""
    text = read(path)
    if text is None:
        if required:
            rep.bad(f"{label} nem található — a review-kapu (RV1) nem futott le")
        else:
            rep.info(f"{label}: még nincs (a review nem futott)")
        return
    if rr.review_unfinished(text):
        rep.bad(f"{label}: a jelentés befejezetlen ({fld('f_review_state')}: "
                f"{st('review_running')}) — a reviewer futása megszakadt, a review-kapu "
                "(RV1) nem zárható le vele; a kiírt tételek részlegesek (RV-INC)")
        return
    ids = rr.review_must_fix_ids(text)
    if ids:
        rep.bad(f"{label}: nyitott {st('must_fix')} — " + ", ".join(ids))
    else:
        rep.ok(f"{label}: nincs nyitott {st('must_fix')} (RV1)")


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
        _check_legacy_review(legacy, f"{legacy.relative_to(cycle).as_posix()} (régi, egyetlen review)",
                             rep, strict)
    else:
        # befejezetlen review bármelyik kör mappájában → a kör nem zárható (RV-INC)
        for path in round_reviews:
            if rr.review_unfinished(read(path)):
                rep.bad(f"{path.relative_to(cycle).as_posix()}: a review befejezetlen "
                        f"({fld('f_review_state')}: {st('review_running')}) — a reviewer futása "
                        "megszakadt, a kör nem zárható le vele (RV-INC)")
        if not closed:
            if strict:
                rep.bad("validation-report.md: nincs lezárt kör — a review-kapu (RV1) nem mérhető")
        else:
            last = closed[-1]
            label = f"{sec('round')} {last['num']}"
            open_mf = rr.open_must_fix(last["block"])
            if open_mf:
                msg = (f"{label}: nyitott {st('must_fix')} a „{sec('round_findings')}” "
                       f"táblában — " + ", ".join(open_mf))
                if strict:
                    rep.bad(msg)
                else:
                    rep.info(msg + " (a kör FAIL — a javítás következik)")
            else:
                rep.ok(f"{label}: nincs nyitott {st('must_fix')} a „{sec('round_findings')}” "
                       "táblában (RV1)")
            if strict:
                review = rr.review_path(cycle, last["num"], BASE)
                if last["type"] != "full":
                    rep.bad(f"{label} nem {st('round_type_full')} — PASS csak teljes körből adható (VD10/1)")
                elif not review.exists():
                    rep.bad(f"{label}: nincs `{review.relative_to(cycle).as_posix()}` — "
                            "a teljes kör review-ja nem futott le (RV1)")
                else:
                    rep.ok(f"{label}: a kör review-ja megvan "
                           f"(`{review.relative_to(cycle).as_posix()}`)")


TEST_REVIEW_STEP_RE = re.compile(r"tesztek átnézés|teszt-?átnézés|test[- ]?review", re.IGNORECASE)


def _failed_before_test_review(block):
    """A tesztek átnézése ELŐTT bukott lépések. Maga az átnézés (és ami utána jön)
    nem számít: ha a `test-reviewer` `TMF-NN`-t talál, a saját lépése `✗` — ez a
    kör eredménye, nem az időzítés hibája."""
    out = []
    for row in rr.steps(block):
        if TEST_REVIEW_STEP_RE.search(row["name"]):
            break
        if row["result"].lstrip().startswith("✗"):
            out.append(row["name"])
    return out


def check_test_review(cycle, rep, stage, require):
    """A tesztek átnézése (`test-reviewer`) — csak a zöld teljes kör végén fut.

    A `--require-test-review` (PASS előtt, ha a hívó skillben van `test-reviewer`):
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
            rep.bad(f"{rel}: a tesztek átnézése befejezetlen "
                    f"({fld('f_review_state')}: {st('review_running')}) — a kör nem zárható le vele")
        # Az időzítés őre: a tesztek átnézése csak a zöld teljes kör végén fut — gyors
        # körben és bukott lépést tartalmazó körben nem (egy „előrehozott” átnézés egy
        # még változó tesztkészletet ítél meg, és a kör eredményét elfedi).
        m = re.match(r"round-(\d+)$", path.parent.name)
        rnd = by_num.get(int(m.group(1))) if m else None
        if rnd is None:
            continue
        if rnd["type"] == "light":
            rep.bad(f"{rel}: a tesztek átnézése gyors körben futott — csak a zöld teljes kör "
                    "végén futhat")
        elif _failed_before_test_review(rnd["block"]):
            rep.bad(f"{rel}: a tesztek átnézése bukott lépést tartalmazó körben futott "
                    f"({', '.join(_failed_before_test_review(rnd['block']))}) — csak a zöld "
                    "teljes kör végén futhat")
    if not require:
        return
    if not closed:
        rep.bad("validation-report.md: nincs lezárt kör — a tesztek átnézése nem mérhető")
        return
    last = closed[-1]
    label = f"{sec('round')} {last['num']}"
    path = rr.test_review_path(cycle, last["num"], BASE)
    rel = path.relative_to(cycle).as_posix()
    if last["type"] != "full":
        return                      # a review-kapu már bukatta (PASS csak teljes körből)
    text = read(path)
    if text is None:
        rep.bad(f"{label}: nincs `{rel}` — a tesztek átnézése (test-reviewer) a zöld "
                "teljes kör végén nem futott le")
        return
    in_table = {r["id"] for r in rr.findings(last["block"])}
    missing = [i for i in rr.test_review_must_fix_ids(text) if i not in in_table]
    if missing:
        rep.bad(f"{label}: a `{rel}` {st('must_fix')} tételei hiányoznak a kör "
                f"„{sec('round_findings')}” táblájából: " + ", ".join(missing))
    else:
        rep.ok(f"{label}: a tesztek átnézése megvan (`{rel}`), a tételei a kör táblájában")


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
        rep.bad(f"{path.relative_to(cycle).as_posix()}: a „{field}” `06`, de a {last['num']}. kör nyitott "
                f"tétele spec-ütközéssel jelölt ({', '.join(f'{i} → {t}' for i, t in marked)}) — a "
                "helyes javítás egy jóváhagyott `DoD` / spec-mondat szövegével ütközik: a kimenet drift "
                "(`drift-NN`) vagy a felhasználó döntése, nem a `06`")
    else:
        rep.ok(f"{path.relative_to(cycle).as_posix()}: a spec-ütközéssel jelölt tétel mellett a "
               f"„{field}” nem a `06` ({phase})")


def check_report(cycle, rep, stage):
    if stage == "start":
        return
    path = rr.report_path(cycle, BASE)
    rel = path.relative_to(cycle).as_posix()
    text = read(path)
    if text is None:
        rep.bad(f"{rel} nem található (VD9)")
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
                 else "a riport régi gépi naplója")
    closed = [b for b in blocks if not rr.is_open_round(b)]
    if not rounds:
        rep.bad(f"{rel}: nincs `## {sec('round')} N` blokk — a riport üres (VD9-guard)")
    elif len(closed) < n_runs:
        rep.bad(f"{rel}: {len(closed)} lezárt kör-blokk, de {n_runs} naplózott futás "
                f"({log_label}) — hiányzó kör-blokk(ok)")
    else:
        rep.ok(f"{rel}: {len(rounds)} kör-blokk, {n_runs} naplózott futás")
    real_runs = [r for r in runs if str(r.get("result", "")).upper() not in ("STOP", "DRIFT")]
    if real_runs and str(real_runs[-1].get("result", "")).upper() == "PASS":
        rtype = str(real_runs[-1].get("round_type", "")).strip().lower()
        if rtype and rtype not in ("full", "teljes", "teljes kör", "full round"):
            rep.bad(f"{log_label}: az utolsó, PASS futás típusa `{rtype}` — PASS csak teljes "
                    "(megerősítő) körből adható")
    missing = [n for n in rounds if not rr.round_dir(cycle, n, BASE).is_dir()]
    if missing:
        rep.bad("hiányzó kör-mappa: " + ", ".join(f"{BASE}/round-{n:02d}" for n in missing) + " (TR5)")
    elif rounds:
        rep.ok(f"minden körhöz létezik a `{BASE}/round-NN/` mappa (TR5)")
    if any(rr.is_open_round(b) for b in blocks):
        rep.info(f"van még nyitott (`{st('in_progress').lower()}`) kör-blokk — a `round-log.py close` nem futott le")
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
            rep.bad(f"{rel}: a {b['num']}. kör „{sec('round_fixed_items')}” táblája megvan, de a "
                    f"„{sec('round_verdict')}” szakaszból hiányzik a javítás utáni két kapu ítélete "
                    "(`round-log.py fix --verdict 'write-scope=…;contract=…'`)")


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
TEST_CASE_MAP_RE = re.compile(r"`([^`]{4,})`\s*(?:→|->|=>)\s*`?(T[CS]-\d+)`?")
JUNIT_SUITE_TAGS = ("testsuite",)


def _plan_test_case_map(plan_text):
    """{teszt-függvény neve: [TC-ID, …]} a plan adatlapjainak `f_test_cases` soraiból."""
    field = fld("f_test_cases")
    out = {}
    for line in plan_text.splitlines():
        clean = line.strip()
        if field.lower() not in clean.lower():
            continue
        if clean.lstrip("*_ ").lower().startswith("_<"):
            continue                # a sablon dőlt helyőrző-sora, nem adat
        for name, tid in TEST_CASE_MAP_RE.findall(clean):
            name = name.strip().strip("`*_")
            if len(name) < 4 or name.startswith("<"):
                continue
            out.setdefault(name, []).append(tid)
    return out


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
        rep.info(f"a plan adatlapjaiban nincs `{fld('f_test_cases')}` leképezés "
                 f"(teszt-függvény → `TC-NN`) — az SK1 join kimarad, pedig a "
                 f"`{round_dir.name}` körben {len(skipped)} `skipped` eset van (TA1)")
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
        rep.bad(f"a {label} eset a `{round_dir.name}` körben `skipped` volt, de a plan "
                f"bizonyítéknak jelöli (SK1) — a kihagyott teszt nem bizonyíték: nem "
                f"ellenőriz semmit, mégis zöldnek látszik. Futtasd le (állítsd be a "
                f"kihagyás feltételét adó env-változót), vagy írj "
                f"`SKIP-EXEMPT: <teszt> — <miért nem futtatható ebben a körben>` sort a "
                f"`check-log.md` `## {sec('notes')}` szekciójába")
    if excused:
        rep.info("SKIP-EXEMPT felmentés: " + ", ".join(excused))
    if not hits:
        rep.ok(f"`{round_dir.name}`: a {len(skipped)} `skipped` eset egyike sem szolgál "
               f"plan-beli bizonyítékként (SK1)"
               + (f" — {len(excused)} `SKIP-EXEMPT` felmentéssel" if excused else ""))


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
            rep.bad(f"spec-plan.md: nincs `**{fld('f_validation_categories')}:**` mező (RUN1) — "
                    "a kör-lefedettség nem mérhető")
            return
        if not expected:
            rep.info(f"validálási kategóriák: nincs („{raw}”) — a RUN1 join kimarad")
            return
    else:
        plan_text = read(cycle / "plan.md")
        if plan_text is None:
            return                      # a hiányzó plant a fázis-belépő kapu méri
        rt = _load_run_tests_module()
        if rt is None:
            rep.info("run-tests.py nem tölthető be a scriptek mellől — a RUN1 join kimarad")
            return
        try:
            matrix = rt.parse_matrix(plan_text)
        except Exception as exc:
            rep.info(f"a plan gépi futtatási táblája nem értelmezhető ({exc}) — a RUN1 join kimarad")
            return
        if not matrix:
            rep.info(f"plan.md: nincs `{sec('machine_run_table')}` szekció — a RUN1 join kimarad "
                     "(a tábla hiányát a `03b` `S1` kapuja méri)")
            return

        expected = []
        for row in matrix:
            if "validate" in rt.row_phases(row):
                expected.append(row["kategoria"])
        if not expected:
            rep.info(f"a gépi futtatási tábla egyetlen sora sem fut a "
                     f"`{st('phase_validate')}` fázisban — a RUN1 join kimarad (ezt a PH1 méri)")
            return
    # A telepítést érintő ciklus teljes körében a próba-telepítés lépése is kötelező
    # (`homokozó` / `helyi klaszter` módnál): a `results.json`-ban `sandbox` sor áll —
    # lefutott, bukott, vagy a script kimondott kimaradásával.
    rt = _load_run_tests_module()
    if rt is not None and "sandbox" not in {_norm_category(c) for c in expected}:
        try:
            conv = Path(CONVENTIONS)
            info = rt.deploy_state(conv.read_text(encoding="utf-8"))
            if info.get("trial_deploy") in ("trial_sandbox", "trial_local_cluster") \
                    and rt.cycle_deploy_affected(cycle, conv)[0]:
                expected = list(expected) + ["sandbox"]
        except (OSError, AttributeError):
            pass
    source = ("a spec-plan.md validálási kategóriái" if quick
              else f"a plan `{st('phase_validate')}`-fázisú kategóriái")
    rerun = ("run-tests.py --table-source conventions --only <kategória> --append" if quick
             else "run-tests.py --phase validate")

    report_text = read(rr.report_path(cycle, BASE))
    if report_text is None:
        return                      # a check_report már jelezte

    # A kör-blokkok: `## <Kör> N — <dátum> — <kör-típus> — <eredmény>` (a régebbi,
    # más nyelven vagy régi szóval nyitott riportokat is felismeri — round_report).
    blocks = rr.rounds(report_text)
    full_rounds = [b for b in blocks if b["type"] == "full"]
    if not full_rounds:
        rep.info(f"validation-report.md: nincs `{st('round_type_full')}` típusú kör-blokk — "
                 "a RUN1 join kimarad (PASS csak teljes körből adható — VD10/1)")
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
            rep.bad(f"a `round-{n:02d}` kör típusa {st('round_type_full')}, de nincs `results.json` "
                    f"(RUN1) — a kört NEM a gépi futtatási táblából hajtották. A validálás a "
                    f"`run-tests.py`-jal futtat, és az írja a `results.json`-t; kézi "
                    f"parancsokból nincs gépi nyoma, mely kategória futott le — és egyetlen "
                    f"`EV` kapu sem fut le. Futtasd a kört a `run-tests.py`-jal")
            continue
        try:
            entries = json.loads(results_path.read_text(encoding="utf-8")).get("results", [])
        except Exception as exc:
            rep.bad(f"a `round-{n:02d}` `results.json`-ja nem olvasható ({exc}) — RUN1")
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
            rep.info(f"`round-{n:02d}` bukott kör, a(z) „{stopped[0]}” lépés után megállt — "
                     "a le nem futott kategória nem RUN1-hiba: " + ", ".join(missing))
            excused_total += len(missing)
            missing = []
        for cat in missing:
            rep.bad(f"a `round-{n:02d}` körből ({st('round_type_full')}) hiányzik a `{cat}` "
                    f"kategória (RUN1) — {source} között szerepel, "
                    f"de a kör `results.json`-jában nem szerepel. Vagy futtasd le "
                    f"(`{rerun}`), vagy — ha ebben a körben tudatosan "
                    f"nem futtatható — rögzítsd a kör lépés-táblájában kihagyottként, indokkal "
                    f"(`round-log.py step --skip-category '{cat}|<miért>'`)")
        if excused:
            excused_total += len(excused)
            rep.info(f"`round-{n:02d}` kihagyott kategória (indokkal): " + ", ".join(excused))
        if not missing:
            covered_rounds += 1
    if ignored:
        rep.info("RUN1: kihagyott kör(ök) — megszakadt vagy még nyitott blokk: "
                 + ", ".join(f"round-{int(n):02d}" for n in ignored))
    if covered_rounds == len(full_rounds) - len(ignored):
        rep.ok(f"minden lezárt kör ({st('round_type_full')}: {len(full_rounds) - len(ignored)}) lefedi "
               f"{source} közül mind a(z) {len(expected)} kategóriát (RUN1)"
               + (f" — ebből {excused_total} indokolt kihagyással" if excused_total else ""))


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
    Paraméterezett teszt: `test_foo[dsp01]` → `test_foo-dsp01` (EGY szint marad,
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
        return [("(közvetlen fájlok)", scope_dir)]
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
        rep.info(f"`{round_dir.name}`: nincs `rest-logs/<local|remote>/` alszint — az RL1/RL2 "
                 "kimarad (a teszt-szerinti napló-konvenció nincs használatban ebben a "
                 "projektben; a bevezetését a `conventions.md` TR3 kitöltési szabályai írják le)")
        return

    rt = _load_run_tests_module()
    if rt is None:
        rep.info("run-tests.py nem tölthető be a scriptek mellől — az RL1 tartalom-vizsgálata "
                 "kimarad (onnan jön a host-értelmezés és a szöveges kiterjesztés-lista)")
        return
    agc = _load_analyze_module()
    if agc is None:
        rep.info("analyze-gate-check.py nem tölthető be a scriptek mellől — az RL1/RL2 kimarad "
                 "(onnan jön a `TS-NN` fejléc-parser a hatókör-címkével)")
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
                    " (a `conventions.md` / `specs/test-conventions.md` nem elérhető, ezért a "
                    "port-forward felmentés nem alkalmazható — add meg a `--conventions` kapcsolóval)")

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
                    excused.append(f"`{rel}` (deklarált port-forward: "
                                   f"{', '.join(sorted(hosts & exempt_hosts))})")
                    continue
                rl1_failed = True
                rep.bad(f"a `{unit_name}` teszt naplói a `remote/` mappában állnak "
                        f"(`{rel}`), de egyik sem tartalmaz nem-lokális címet (RL1) — a "
                        f"„remote\" futás LOKÁLIS futás volt. Ez pontosan az a hibaosztály, "
                        f"ahol minden teszt zöld lesz, miközben a TELEPÍTETT komponenst senki "
                        f"nem szólította meg. Ha `port-forward` mögött fut, vedd fel a "
                        f"`Környezetek és végpontok` táblába `remote` környezetű sorként, a "
                        f"lokálisnak látszó címmel{no_decl_hint}")
            elif hosts and not (hosts - remote_hosts):
                rl1_failed = True
                rep.bad(f"a `{unit_name}` teszt naplói a `local/` mappában állnak (`{rel}`), de "
                        f"MINDEN logolt cím nem-lokális ({', '.join(sorted(remote_hosts))}) — RL1. "
                        f"Fordított tévedés: a teszt valójában `remote`, de `local`-nak jelölték. "
                        f"Javítsd a teszt jelölését ÉS a plan `TS-NN` fejlécének hatókör-címkéjét "
                        f"— különben a `[remote]` forgatókönyvek bizonyítéka hiányozni fog")

    if not rl1_failed:
        rep.ok(f"`{round_dir.name}`: {len(scope_dirs)} hatókör-mappa, {checked} teszt-napló — "
               f"az útvonal és a tartalom nem mond ellent (RL1)"
               + (f" — {len(excused)} deklarált port-forward felmentéssel" if excused else ""))
    if excused:
        rep.info("RL1 port-forward felmentés: " + ", ".join(excused))

    # ── RL2 — címke ↔ bizonyíték join ────────────────────────────────────────
    plan_text = read(cycle / "plan.md")
    if plan_text is None:
        return                      # a hiányzó plant a fázis-belépő kapu méri
    try:
        blocks = agc.parse_ts_blocks(plan_text)
    except Exception as exc:
        rep.info(f"a plan `TS-NN` blokkjai nem értelmezhetők ({exc}) — az RL2 join kimarad")
        return
    remote_ids = {b["id"] for b in blocks if b.get("scope") == "remote"}
    explicit = _plan_func_scopes(plan_text)
    if not remote_ids and "remote" not in explicit.values():
        rep.info("a plan egyetlen `[remote]` forgatókönyvet sem tartalmaz — az RL2 join kimarad "
                 "(a remote-lefedettséget a `03b` `EV9` kapuja méri)")
        return

    case_map = _plan_test_case_map(plan_text)
    # A leképezés `TC-NN`/`TS-NN`-re mutat, a hatókör viszont a `TS-NN`-en van. Ha egy
    # függvény CSAK `TC-NN`-re hivatkozik (unit-eset), az definíció szerint izolált,
    # tehát `local` — nem hiányzó remote, kimarad az RL2-ből.
    remote_funcs = {name for name, ids in case_map.items() if set(ids) & remote_ids}
    remote_funcs |= {name for name, sc in explicit.items() if sc == "remote"}
    remote_funcs -= {name for name, sc in explicit.items() if sc == "local"}
    if not remote_funcs:
        rep.info(f"a plan `{fld('f_test_cases')}` leképezéseiből egyetlen teszt-függvény sem "
                 f"köthető `[remote]` forgatókönyvhöz — az RL2 join kimarad (a leképezés hiányát "
                 f"a `TA1` méri a `03b` lezárásakor)")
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
        # `test_foo-dsp01` mappára is — enélkül minden paraméterezett teszt hamisan
        # hiányzónak látszana.
        if any(d == want or d.startswith(want) for d in have):
            continue
        if want in exempt_dirs or any(want.startswith(e) or e.startswith(want) for e in exempt_dirs):
            rl2_excused.append(name)
            continue
        missing.append(name)

    for name in missing:
        ids = ", ".join(sorted(set(case_map.get(name, [])) & remote_ids)) or "[remote]"
        rep.bad(f"a `{name}` teszt a plan {ids} `[remote]` forgatókönyvéhez tartozik, de a "
                f"`{round_dir.name}` körben nincs `rest-logs/remote/{_scope_dir_name(name)}/` "
                f"naplója (RL2) — vagy nem futott le, vagy nem indított forgalmat. A címke "
                f"SZÁNDÉK, a napló BIZONYÍTÉK: a kettő együtt mondja meg, hogy a teszt tényleg "
                f"a telepített komponenst szólította meg. Felmentés: "
                f"`SCOPE-EXEMPT: {name} — <indok>` a `check-log.md` `## {sec('notes')}` "
                f"szekciójában")
    if rl2_excused:
        rep.info("RL2 SCOPE-EXEMPT felmentés: " + ", ".join(rl2_excused))
    if not missing:
        rep.ok(f"`{round_dir.name}`: mind a {len(remote_funcs)} `[remote]` teszt-függvényhez van "
               f"`rest-logs/remote/` napló (RL2)"
               + (f" — ebből {len(rl2_excused)} `SCOPE-EXEMPT` felmentéssel" if rl2_excused else ""))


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
        rep.bad("spec-plan.md: nincs státusz-sor — a quick-flow 1. fázisa nem zárult le")
    elif spec in (st("ready_for_tasks").lower(), st("done").lower()):
        rep.ok(f"spec-plan.md státusz: {spec}")
    else:
        rep.bad(f"spec-plan.md státusz: '{spec}' — várt: "
                f"`{st('ready_for_tasks')}` vagy `{st('done')}` (vissza a quick-flow 1. fázisára)")
    cats, raw = quick_flow_categories(cycle)
    if cats is None:
        rep.bad(f"spec-plan.md: nincs `**{fld('f_validation_categories')}:**` mező — a validálás "
                "nem tudja, mely kategóriákat futtassa (a quick-flow 1. fázisának hiánya)")
    elif not cats:
        rep.info(f"validálási kategóriák: nincs („{raw}”) — tesztet nem futtatsz, a review és "
                 "a statikus ellenőrzések futnak")
    else:
        rep.info("validálási kategóriák (a `run-tests.py --table-source conventions` "
                 "`--only` értékei): " + ", ".join(cats))


def check_start_statuses(cycle, rep):
    if is_quick_flow(cycle):
        check_quick_flow_start(cycle, rep)
        return
    plan = get_status(cycle / "plan.md")
    spec = get_status(cycle / "spec.md")
    if plan is None:
        rep.info("plan.md: nincs státusz-sor")
    elif plan in (st("ready_for_tasks").lower(), st("done").lower()):
        rep.ok(f"plan.md státusz: {plan}")
    else:
        rep.bad(f"plan.md státusz: '{plan}' — várt: "
                f"`{st('ready_for_tasks')}` vagy `{st('done')}`")
    if spec is None:
        rep.info("spec.md: nincs státusz-sor")
    elif spec in (st("ready_for_plan").lower(), st("done").lower()):
        rep.ok(f"spec.md státusz: {spec}")
    else:
        rep.bad(f"spec.md státusz: '{spec}' — várt: "
                f"`{st('ready_for_plan')}` vagy `{st('done')}`")


def check_env_variables(cycle, rep, conventions_path):
    """A validálás tesztsorainak `${VAR}` hivatkozásai be vannak-e állítva — a kör
    ELŐTT, név szerint (nem egy kategória két másodperces bukásaként).

    A `.alespec-secrets/` mappát a `run-tests.py` is betölti; itt ugyanaz a betöltő fut, így
    ami innen hiányzik, az a futtatónak is hiányozna. A teljes flow-ban a terv
    `validate` fázisú sorai, a quick-flow-ban a `conventions.md` projekt-szintű
    táblájának a `spec-plan.md`-ben felsorolt kategóriái számítanak."""
    rt = _load_run_tests_module()
    if rt is None:
        rep.info("run-tests.py nem tölthető be a scriptek mellől — a változó-ellenőrzés kimarad")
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
            rep.bad(f"a `${{{name}}}` változó se a környezetben, se a `.alespec-secrets/` mappában nincs "
                    f"beállítva — a gépi tábla {', '.join(f'`{c}`' for c in cats)} sora "
                    "hivatkozik rá. Állítsd be (`.alespec-secrets/<fájl>`: `NÉV=érték`, vagy env var), "
                    "mielőtt a kör indul")
    elif any(cell_variables(r) for r in rows):
        rep.ok("a tesztsorok változói be vannak állítva")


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
    parser = argparse.ArgumentParser(description="07-validate determinisztikus gyűjtőkapu.")
    parser.add_argument("cycle_dir", help="a ciklus mappája (specs/cycle-NN-<name>)")
    parser.add_argument("--stage", choices=["start", "close"], default="close")
    parser.add_argument("--require-review", action="store_true",
                        help="PASS előtt: az utolsó lezárt kör teljes kör, a review-ja megvan, "
                             "és nincs nyitott Must fix a „Megállapítások” táblájában")
    parser.add_argument("--review-only", action="store_true",
                        help="CSAK a review-kapu (RV1) fut — a `--folder` validálási riportjának "
                             "utolsó lezárt köre —, a kör többi checkje nélkül. A merge-kapu hívja "
                             "így (`as-merge`: `--folder pr-validate`; ha a PR köre kihagyta a "
                             "validálást, a `pr-validate/skipped.md` mellett a helyi `validate/` "
                             "utolsó köre számít)")
    parser.add_argument("--folder", default=rr.DEFAULT_BASE,
                        help="a kör mappája a test-report/ alatt: validate (alap) | pr-validate | dev-test")
    parser.add_argument("--require-test-review", action="store_true",
                        help="PASS előtt: az utolsó lezárt teljes kör mappájában van befejezett "
                             "test-review.md, és a Must fix tételei a kör táblájában állnak")
    parser.add_argument("--conventions", default="conventions.md",
                        help="a projekt conventions.md-je — az RL1 port-forward felmentéséhez. "
                             "A `Környezetek és végpontok` táblát a kapu a "
                             "`specs/test-conventions.md`-ben is keresi (TC1/c szerint az a "
                             "koordináta-regiszter). Ha egyik sem létezik, a felmentés nem "
                             "alkalmazható — a check attól még fut")
    args = parser.parse_args()
    global CONVENTIONS
    CONVENTIONS = args.conventions

    cycle = Path(args.cycle_dir)
    if not cycle.is_dir():
        print(f"HIBA: nincs ilyen ciklusmappa: {cycle}", file=sys.stderr)
        return 2
    global BASE
    BASE = args.folder

    rep = Report()
    if args.review_only:
        print(f"review-kapu (RV1) — {cycle}")
        skipped = cycle / "test-report" / BASE / "skipped.md"
        if (BASE != rr.DEFAULT_BASE and skipped.exists()
                and not rr.report_path(cycle, BASE).exists()):
            # A PR köre kihagyta a validálást (a helyi PASS ugyanarra a kódra szól):
            # a merge-kapu a helyi kör táblájából olvas, a `skipped.md` mutatóján át.
            rep.info(f"`{skipped.relative_to(cycle).as_posix()}`: a {BASE} kör kihagyva — "
                     f"a helyi `{rr.DEFAULT_BASE}/` utolsó lezárt köre számít")
            BASE = rr.DEFAULT_BASE
        check_review(cycle, rep, "close", require_review=True)
        print("EREDMÉNY: " + ("BUKOTT — a fenti ✗ pontokat rendezd" if rep.failed else "OK"))
        return 1 if rep.failed else 0

    print(f"07-validate kapu — {cycle} — szakasz: {args.stage}")
    if args.stage == "start":
        check_start_statuses(cycle, rep)
        check_env_variables(cycle, rep, args.conventions)
    check_tasks(cycle, rep, args.stage, args.folder)
    check_command_integrity(cycle, rep, args.stage)
    check_red_proof(cycle, rep, args.stage)
    check_dod(cycle, rep, args.stage)
    check_input_from_prev(cycle, rep, args.stage)
    check_review(cycle, rep, args.stage, args.require_review)
    check_test_review(cycle, rep, args.stage, args.require_test_review)
    check_report(cycle, rep, args.stage)
    check_run_coverage(cycle, rep, args.stage)
    check_skipped_evidence(cycle, rep, args.stage)
    check_rest_log_scope(cycle, rep, args.stage, conventions_path=args.conventions)

    print("EREDMÉNY: " + ("BUKOTT — a fenti ✗ pontokat rendezd" if rep.failed else "OK"))
    return 1 if rep.failed else 0


if __name__ == "__main__":
    sys.exit(main())
