#!/usr/bin/env python3
import json
import os
import sys
import re
import subprocess
from pathlib import Path

from lang_keys import commands, fld, sec, st, ui
from doc_parsers import UNDECIDED, flag_on, is_undecided, read_review_and_merge as _read_review_and_merge
from doc_parsers import open_send_back_items, send_back_command
import round_report as rr

# A státusz-összehasonlítás mindenhol KISBETŰS, ezért a kulcsokat is így vesszük.
_S_DONE = st("done").lower()
_S_READY_PLAN = st("ready_for_plan").lower()
_S_READY_TEST_PLAN = st("ready_for_test_plan").lower()
_S_UNDER_REVIEW = st("under_review").lower()
_S_READY_TASKS = st("ready_for_tasks").lower()
_S_READY_IMPL = st("ready_for_implement").lower()
_S_READY_VALIDATE = st("ready_for_validate").lower()
_MTP_PLANNED = st("mtp_planned").lower()
_MTP_AS_BUILT = st("mtp_as_built").lower()

# Színek ANSI escape kódokkal
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RED = "\033[91m"
DIM = "\033[2m"
BOLD = "\033[1m"
RESET = "\033[0m"

# A fázis-állapotok BELSŐ, nyelvfüggetlen kódjai. A megjelenítés a `_S_LABEL`
# táblán át a projekt-nyelvre oldódik fel (`lang_keys.ui`) — azóta a
# `cycle-status.md` COMMITOLT fájl, tehát egy angol projekt repójába nem mehet
# magyar címke.
DONE = "DONE"
# Közvetett bizonyíték: a fázis lefutott (a rákövetkező állapotokból következik),
# de a saját artefaktuma nem áll rendelkezésre az ellenőrzéshez.
INDIRECT = "DONE*"
IN_PROGRESS = "IN_PROGRESS"
NOT_RUN = "NOT_RUN"
NOT_APPLICABLE = "N/A"
# An open planning phase whose closing gate is already green: rerunning the phase closes it.
GATE_GREEN = "GATE_GREEN"
MTP_PLANNED_STATE = "PLANNED"
MTP_AS_BUILT_STATE = "AS_BUILT"


def _s_label(state):
    """A belső állapot-kód → projekt-nyelvi megjelenítés."""
    return {
        DONE: ui("s_done"),
        INDIRECT: ui("s_done_indirect"),
        IN_PROGRESS: ui("s_in_progress"),
        NOT_RUN: ui("s_not_run"),
        NOT_APPLICABLE: ui("s_not_applicable"),
        GATE_GREEN: ui("s_gate_green"),
        MTP_PLANNED_STATE: ui("s_planned"),
        MTP_AS_BUILT_STATE: ui("s_as_built"),
    }.get(state, state)

DELETED_TITLES = ("Törölt ciklusok", "Deleted cycles")


def deleted_cycle_names():
    """A roadmap `## <sec:roadmap_deleted>` szakaszában álló ágnevek (backtickben, `cycle-NN`-nel)
    — egy elvetett ciklus mappája nem nyitott ciklus."""
    try:
        text = Path("specs/roadmap.md").read_text(encoding="utf-8")
    except OSError:
        return set()
    try:
        titles = {t.lower() for t in DELETED_TITLES} | {sec("roadmap_deleted").lower()}
    except Exception:          # noqa: BLE001
        titles = {t.lower() for t in DELETED_TITLES}
    out, inside = set(), False
    for line in text.splitlines():
        m = re.match(r"^##\s+(.*?)\s*$", line)
        if m and not line.startswith("###"):
            inside = m.group(1).strip().lower() in titles
            continue
        if inside:
            out |= {t.rsplit("/", 1)[-1] for t in re.findall(r"`([^`\s]+)`", line) if re.search(r"cycle-\d+", t)}
    return out


def _cycle_open():
    """The `cycle-open.py` module (a hyphenated name: loaded by path)."""
    import importlib.util
    spec_ = importlib.util.spec_from_file_location("cycle_open", Path(__file__).resolve().parent / "cycle-open.py")
    mod = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(mod)
    return mod


def open_cycle_branches():
    """(the current branch, the open cycle branches of `cycle-open.py list_open`) — ([], None) outside git or on
    any error: the branch awareness only warns, it never stops the output."""
    try:
        co = _cycle_open()
        top = co.out(["rev-parse", "--show-toplevel"])
        if not top:
            return None, []
        root = Path(top.strip())
        text = co.conv_text(root / "conventions.md")
        if co.is_no_vcs(text):
            return None, []
        current = (co.out(["rev-parse", "--abbrev-ref", "HEAD"], root) or "").strip() or None
        return current, co.list_open(root, text, True)[1]
    except Exception:  # noqa: BLE001 — a warning aid, never a stop
        return None, []


def branch_of(cycle_path, opens):
    """The open branch record of the cycle folder, or None."""
    rel = f"specs/{Path(cycle_path).name}"
    return next((o for o in opens if o.get("folder") == rel), None)


def is_stub_folder(cycle_path):
    """A folder in a git work tree whose every file is ignored (no tracked file, no untracked one that counts)."""
    if not Path(cycle_path).is_dir():
        return False
    # tracked files, and untracked files that are not ignored (a cycle not committed yet is not a stub)
    r = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", str(cycle_path)],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        return False
    return not r.stdout.strip() and any(Path(cycle_path).iterdir())


def get_cycles():
    specs_dir = Path("specs")
    if not specs_dir.exists() or not specs_dir.is_dir():
        return []
    
    cycles = []
    gone = deleted_cycle_names()
    # Keresünk minden cycle- sorszámmal rendelkező mappát (az elvetett ciklusé kimarad)
    for d in specs_dir.iterdir():
        if d.is_dir() and (d.name.startswith("cycle-") or "cycle" in d.name) and not any(g.endswith(d.name) for g in gone):
            cycles.append(d)
            
    # Azonosító szerinti rendezés (`cycle_ids`: cycle-01 → cycle-02; a beszúrt hibajavító
    # `cycle-12.1_…` a 12-es és a 13-as közé)
    def extract_num(path):
        from cycle_ids import parse
        return parse(path.name) or (999,)
        
    cycles.sort(key=extract_num)
    return cycles

def get_cycle_title_and_desc(cycle_path):
    # Próbáljuk a spec.md-ből beolvasni (quick-flow ciklusban: spec-plan.md)
    spec_file = cycle_path / "spec.md"
    if not spec_file.exists():
        spec_file = cycle_path / "spec-plan.md"
    if spec_file.exists():
        try:
            with open(spec_file, 'r', encoding='utf-8') as f:
                content = f.read()
            # Megkeressük az első H1-et vagy címsort
            title_match = re.search(r'^#\s+(.*)$', content, re.MULTILINE)
            if title_match:
                title = title_match.group(1).strip()
                # Eltávolítjuk a felesleges "Ciklus NN" sallangot
                clean_title = re.sub(r'^(Ciklus\s*\d+\s*[—-]\s*|Cycle\s*\d+\s*[—-]\s*)', '', title, flags=re.IGNORECASE)
                return clean_title
        except Exception:
            pass

    # Próbáljuk a roadmap.md-ből
    roadmap_file = Path("specs/roadmap.md")
    if roadmap_file.exists():
        try:
            with open(roadmap_file, 'r', encoding='utf-8') as f:
                roadmap_content = f.read()
            # Megkeressük a ciklus nevét a roadmap-ben
            pattern = rf'\|\s*`?{re.escape(cycle_path.name)}`?\s*\|\s*([^|]+)\|'
            match = re.search(pattern, roadmap_content, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        except Exception:
            pass

    # Fallback
    name_parts = cycle_path.name.split('-')
    if len(name_parts) > 2:
        return " ".join(name_parts[2:]).capitalize()
    return cycle_path.name.capitalize()

def get_status_from_file(file_path):
    if not file_path.exists():
        return None
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        # Soronként elemezzük a fájlt, megtisztítva a markdown formázásoktól
        for line in content.splitlines():
            line_clean = line.strip().lstrip('-').strip().replace('**', '').replace('*', '').replace('`', '').strip()
            # Ha a megtisztított sor "Státusz:" vagy "státusz:" kezdetű
            if re.match(r'^' + re.escape(fld("f_status")) + r'\s*:', line_clean,
                        re.IGNORECASE):
                parts = line_clean.split(':', 1)
                if len(parts) > 1:
                    return parts[1].strip().lower()
    except Exception:
        pass
    return None

def count_checkboxes(file_path):
    """(kipipált, összes) markdown-checkbox a fájlban. A státusz-mező nélküli,
    régi quick-flow feladatlistákhoz (QF3): ott a pipák az egyetlen jel."""
    if not file_path.exists():
        return (0, 0)
    try:
        content = file_path.read_text(encoding='utf-8')
    except Exception:
        return (0, 0)
    boxes = re.findall(r'^\s*[-*]\s+\[([ xX])\]', content, re.MULTILINE)
    return (sum(1 for b in boxes if b in 'xX'), len(boxes))

def _with_progress(label, tasks_file):
    """A Megvalósítás sor címkéje a haladással: `<címke> (kész/összes)`. A fejlécet
    a pipák nem írják felül — ez csak kijelzés; pipák nélkül a címke változatlan."""
    checked, total = count_checkboxes(tasks_file)
    return f"{label} ({checked}/{total})" if total else label


def get_manual_test_plan_state(cycle_path):
    """A kézi tesztterv (`/as-manual-test-plan`, MT8) állapota egyetlen
    megjelenítendő stringként.

    SZÁNDÉKOSAN nem az `analyze_cycle()` `phases` listájába megy (MT14): a
    ciklus összesített státusza a `phases` minden elemének KÉSZ-ségéből
    származik, tehát egy nem-fázis sor ott azt okozná, hogy egy lemergelt,
    lezárt ciklus is örökre FOLYAMATBAN maradjon (és visszakerüljön a nyitott
    ciklusok listájába). Ezért külön helper + külön kiírt sor."""
    plan_file = cycle_path / "manual-test-plan.md"
    if not plan_file.exists():
        return NOT_RUN
    status = get_status_from_file(plan_file)
    if status == _MTP_PLANNED:
        return MTP_PLANNED_STATE
    if status == _MTP_AS_BUILT:
        return MTP_AS_BUILT_STATE
    return IN_PROGRESS

def _git(args):
    """(returncode, stdout). returncode None, ha a git nem elérhető vagy ez nem repo."""
    try:
        r = subprocess.run(["git"] + args, capture_output=True, text=True, timeout=5)
        return r.returncode, r.stdout.strip()
    except Exception:
        return None, ""

def removed_for_review(cycle_path):
    """The document that is off the cycle branch under external review (the removal commit of
    `external-review-check.py start`; the review branch carries it — an untracked copy may still stand in the
    working tree of an interrupted request): (document name, review branch) or None — the measurement is
    `external-review-check.py`'s (`half_created`)."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "external_review_check_cs", Path(__file__).resolve().parent / "external-review-check.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        rc, top = _git(["rev-parse", "--show-toplevel"])
        if rc != 0 or not top:
            return None
        half = mod.half_created(Path(top), Path(cycle_path))
    except Exception:          # noqa: BLE001 — the line is only an addition
        return None
    if not half:
        return None
    return mod.DOC[half[0]], half[1]


def get_report_verdict(file_path, max_lines=40):
    """A riport fejlécében lévő státusz-sor értéke (pl. `**Jelenlegi státusz:** PASS`).
    None, ha a fájl nem létezik vagy nincs benne fejléc-státusz."""
    if not file_path.exists():
        return None
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.read().splitlines()[:max_lines]
    except Exception:
        return None
    for line in lines:
        clean = line.strip().lstrip('-').strip().replace('**', '').replace('*', '').replace('`', '').strip()
        # Mindkét projekt-nyelv fejléce (`Státusz:` / `Status:`): egy angol riportnál a
        # csak magyar minta a szövegtörzs „PASS" előfordulására esne vissza — az analyze-
        # riport iterációs naplójában a FAIL-os iteráció is említi a PASS-t.
        m = re.match(r'^(?:jelenlegi\s+|végleges\s+|összesített\s+|current\s+|final\s+)?(?:státusz|status)\s*:\s*(.+)$', clean, re.IGNORECASE)
        if m:
            return m.group(1).strip().lower()
    return None

def is_roadmap_cycle_closed(cycle_name):
    """A roadmap.md-ben a ciklus le van-e zárva (a merge-ág: `✅` vagy `(kész)` a cím mellett).

    A ciklust a `VP2` + merge zárja: a merge-ág a
    beolvasztáskor írja a `✅`-t. A régi `⏳ verifikációra vár` jelölés megszűnt."""
    roadmap = Path("specs/roadmap.md")
    if not roadmap.exists():
        return False
    from cycle_ids import heading_matches, parse
    num = parse(cycle_name)
    if not num:
        return False
    try:
        content = roadmap.read_text(encoding='utf-8')
    except Exception:
        return False
    for line in content.splitlines():
        if not line.lstrip().startswith('#'):
            continue
        # a pontos azonosító: a `12` lezárt címsora nem zárja a `12.1`-et
        if heading_matches(line.strip(), num):
            if '✅' in line or re.search(r'\((?:kész|done|lezárva|closed)\)', line, re.IGNORECASE):
                return True
    return False

def is_cycle_branch_merged(cycle_name):
    """True/False, ha a ciklus ágának állapota megállapítható; None, ha nem
    (nincs git, nincs azonosítható alap-ág, vagy nincs ciklus-ág)."""
    rc, branches = _git(["for-each-ref", "--format=%(refname:short)", "refs/heads"])
    if rc != 0:
        return None
    names = branches.splitlines()
    base = next((b for b in ("main", "master", "develop", "trunk") if b in names), None)
    if base is None:
        return None
    cycle_branches = [b for b in names if cycle_name in b and b != base]
    if not cycle_branches:
        # nincs ciklus-ág: lehet merge utáni törlés, de az sem biztos, hogy létezett
        return None
    for b in cycle_branches:
        rc_anc, _ = _git(["merge-base", "--is-ancestor", b, base])
        if rc_anc != 0:
            return False  # létező, még be nem olvasztott ciklus-ág
    return True

# ── `## Review and merge` (RM8) — a ciklusvég kapcsolótáblája ────────────────
# A szekciónév, a mezőnevek és az értékek ANGOL LITERÁLOK, ezért itt
# nincs nyelvi feloldás: amit gép olvas, az nyelvfüggetlen.


def read_review_and_merge(conventions_path=Path("conventions.md")):
    """A `## Review and merge` szekció mezői — a közös olvasó (`doc_parsers`)."""
    return _read_review_and_merge(conventions_path)


def _flag_on(value):
    return flag_on(value)


def training_accepted(cycle_path, folder=rr.DEFAULT_BASE):
    """A gyakorló elfogadás (`training-accept.py`) rekordja az utolsó lezárt körre, vagy None.

    Gyakorló telepítésben (`--training-mode`) a validálás a körkorlát után a nyitott tételekkel
    együtt továbbmehet; a rekord a kör-mappában áll, és csak az utolsó lezárt körre érvényes.
    Ilyenkor a nyitott tétel nem tartja `IN PROGRESS`-ben a validálást — a ciklus a szabály
    szerint már továbblépett (doc-sync, merge), és a ✗ sorok a záró kapuban is
    figyelmeztetéssé váltak."""
    import training_banner
    return training_banner.training_accepted(cycle_path, folder)


def stopped_acceptances(cycle_path):
    """The stopped validations closed with the User's yes (`training-accept.py --stopped`), one line each —
    the round folders `validate`, `dev-test`, `pr-validate`."""
    out = []
    for folder in (rr.DEFAULT_BASE, "dev-test", "pr-validate"):
        rec = training_accepted(cycle_path, folder)
        if rec and rec.get("stopped"):
            out.append(ui("cs_stopped_accepted", folder=folder, failure=rec.get("failure") or "—"))
    return out


def pr_round_state(cycle_path):
    """A PR körének állapota a COMMITOLT bizonyítékból (`test-report/pr-validate/`).

    A riport végállapota dönt (PASS és nincs nyitott `Must fix`); a `skipped.md` a
    kimondott kihagyás nyoma (a helyi PASS ugyanarra a kódra szól). Önbevallást nem
    fogadunk el — a tényt a bizonyítékból vezetjük le."""
    folder = cycle_path / "test-report" / "pr-validate"
    report = rr.report_path(cycle_path, "pr-validate")
    if report.exists():
        closed = rr.closed_rounds(report.read_text(encoding="utf-8"))
        verdict = get_report_verdict(report) or ""
        review_open = (bool(closed) and bool(rr.open_must_fix(closed[-1]["block"]))
                       and not training_accepted(cycle_path, "pr-validate"))
        return (DONE if "pass" in verdict and not review_open else IN_PROGRESS), str(report)
    if (folder / "skipped.md").exists():
        return DONE, str(folder / "skipped.md")
    if folder.is_dir() and any(folder.iterdir()):
        return IN_PROGRESS, str(folder)
    return NOT_RUN, ""


# The open planning phases: the mode of their closing gate and their command.
PLANNING_GATES = (("ph_code_plan", ("--plan-code-only",), "/as-write-code-plan"),
                  ("ph_test_plan", ("--plan-only",), "/as-write-test-plan"),
                  ("ph_tasks", (), "/as-write-tasks"))


def gate_green(cycle_path, mode_args):
    """Is the closing gate of the phase green? Read only (`--verbose`: no gate stamp is written)."""
    try:
        r = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "analyze-gate-check.py"),
                            *mode_args, "--verbose", str(cycle_path)], capture_output=True, text=True,
                           timeout=120, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return False
    return r.returncode == 0


def mark_green_gates(cycle_path, phases):
    """The first open planning phase becomes `GATE_GREEN` if its closing gate passes; [(label, command)]."""
    out = []
    # under external review the cycle is locked: the next step is the review round, not the phase
    if any(get_status_from_file(Path(cycle_path) / f) == _S_UNDER_REVIEW for f in ("spec.md", "plan.md")) \
            or removed_for_review(cycle_path):
        return out
    for i, (name, state) in enumerate(phases):
        if state != IN_PROGRESS:
            continue
        spec_ = next((g for g in PLANNING_GATES if ui(g[0]) == name), None)
        if spec_ is None:
            continue
        if gate_green(cycle_path, spec_[1]):
            phases[i] = (name, GATE_GREEN)
            out.append((name, commands(f"{spec_[2]} {cycle_path.name}")))
        break
    return out


def next_cmd(name, cycle_path):
    """The command of a planning phase, for the GATE GREEN line."""
    spec_ = next((g for g in PLANNING_GATES if ui(g[0]) == name), None)
    return commands(f"{spec_[2]} {Path(cycle_path).name}") if spec_ else "—"


def analyze_cycle(cycle_path, with_gate=False):
    # Ellenőrizzük a flow típusát
    plan_file = cycle_path / "plan.md"
    # A `plan.md` csak a 03a-ban jön létre: előtte (01, 02) a teljes flow ciklusát
    # a mappanév különbözteti meg a quick-flow-étól (`cycle-NN_quick-flow_…`,
    # ugyanaz a jel, mint a write-scope-check.py-ban), ha `spec-plan.md` sincs.
    is_full_flow = plan_file.exists() or (
        "_quick-flow_" not in cycle_path.name
        and not (cycle_path / "spec-plan.md").exists()
    )

    phases = []
    
    spec_file = cycle_path / "spec.md"
    # A quick-flow spec+terv összevont artefaktuma a `spec-plan.md`; a régi,
    # átnevezés előtt indult ciklusokban `spec.md` — mindkettőt elfogadjuk
    # (ugyanaz a visszafelé kompatibilitás, mint a `task.md` → `tasks.md` esetén).
    if not is_full_flow:
        quick_spec_file = cycle_path / "spec-plan.md"
        if quick_spec_file.exists() or not spec_file.exists():
            spec_file = quick_spec_file
    tasks_file = cycle_path / "tasks.md"
    # az aktuális hely a ciklus analyze/ almappája; a régi (ciklus-gyökér) hely
    # visszafelé kompatibilitásból marad
    analyze_file = cycle_path / "analyze" / "analyze-report.md"
    if not analyze_file.exists():
        analyze_file = cycle_path / "analyze-report.md"
    # az aktuális hely a `test-report/validate/validation-report.md` (a régebbi, a
    # `test-report/` gyökerében álló riportot a round_report olvassa); a két korábbi
    # név visszafelé kompatibilitásból marad
    validate_file_1 = rr.report_path(cycle_path)
    validate_file_2 = cycle_path / "test-report/as-validate-decision.md"
    validate_file_3 = cycle_path / "test-report/validate-decision.md"
    doc_sync_file = cycle_path / "doc-sync-plan.md"
    # a review a 07-validate 2. lépése (RV1) — körönként a kör mappájában
    # (`test-report/validate/round-NN/code-review.md`); a „van-e nyitott Must fix"
    # tényt a validálási riport utolsó lezárt körének táblája adja. A régi, egyetlen
    # review-fájl (`test-report/code-review.md`, a ciklus gyökerében még régebbi)
    # visszafelé kompatibilitásból marad.
    review_file = cycle_path / "test-report/code-review.md"
    review_file_legacy = cycle_path / "code-review.md"

    # under external review the document is on the review branch, not on the cycle branch
    away = removed_for_review(cycle_path)
    away = away[0] if away else None

    if is_full_flow:
        # --- FULL FLOW (00-09) ---
        # 1. Spec
        spec_status = get_status_from_file(spec_file) or (_S_UNDER_REVIEW if away == "spec.md" else None)
        if spec_status:
            if spec_status in [_S_READY_PLAN, _S_READY_TASKS, _S_READY_IMPL,
                               _S_READY_VALIDATE, _S_DONE]:
                phases.append((ui("ph_spec"), DONE))
            else:
                phases.append((ui("ph_spec"), IN_PROGRESS))
        else:
            phases.append((ui("ph_spec"), NOT_RUN))

        # 2. Plan — a 03 hasítása óta KÉT sor, ugyanabból a státusz-mezőből:
        # a `03a-write-code-plan` a kód-tervet zárja `ready_for_test_plan`-re, a
        # `03b-write-test-plan` a teszt-tervet `ready_for_tasks`-ra. Egy `done`
        # plan mindkettőt KÉSZ-re teszi, tehát az összesített ciklus-státusz
        # logikája nem sérül.
        plan_status = get_status_from_file(plan_file) or (_S_UNDER_REVIEW if away == "plan.md" else None)
        # a teljes terv külső review alatt (`under_review`): a kód-terv kész, a
        # teszt-terv a review lezárásáig folyamatban
        _CODE_PLAN_DONE = [_S_READY_TEST_PLAN, _S_UNDER_REVIEW, _S_READY_TASKS, _S_READY_IMPL,
                           _S_READY_VALIDATE, _S_DONE]
        _TEST_PLAN_DONE = [_S_READY_TASKS, _S_READY_IMPL, _S_READY_VALIDATE, _S_DONE]
        if plan_status:
            if plan_status in _CODE_PLAN_DONE:
                phases.append((ui("ph_code_plan"), DONE))
            else:
                phases.append((ui("ph_code_plan"), IN_PROGRESS))
            if plan_status in _TEST_PLAN_DONE:
                phases.append((ui("ph_test_plan"), DONE))
            elif plan_status in (_S_READY_TEST_PLAN, _S_UNDER_REVIEW):
                phases.append((ui("ph_test_plan"), IN_PROGRESS))
            else:
                phases.append((ui("ph_test_plan"), NOT_RUN))
        else:
            phases.append((ui("ph_code_plan"), NOT_RUN))
            phases.append((ui("ph_test_plan"), NOT_RUN))

        # 3. Tasks
        tasks_status = get_status_from_file(tasks_file)
        if tasks_status:
            if tasks_status in [_S_READY_IMPL, _S_READY_VALIDATE, _S_DONE]:
                phases.append((ui("ph_tasks"), DONE))
            else:
                phases.append((ui("ph_tasks"), IN_PROGRESS))
        else:
            phases.append((ui("ph_tasks"), NOT_RUN))

        # 4. Analyze — a fejléc státusz-sora a döntő. A puszta "PASS" előfordulás a
        # szövegtörzsben félrevezet (a körnaplóban a FAIL-körök is említik a PASS-t).
        if analyze_file.exists():
            verdict = get_report_verdict(analyze_file)
            if verdict is not None:
                # a gyakorló elfogadás (`<status:pass_training>`) csak gyakorló telepítésben PASS
                import training_banner
                analyze_done = training_banner.analyze_passed(verdict)
            else:
                # régi, fejléc nélküli riportok: visszaesés a korábbi heurisztikára
                try:
                    analyze_done = "PASS" in analyze_file.read_text(encoding='utf-8')
                except Exception:
                    analyze_done = False
            phases.append((ui("ph_analyze"),
                           DONE if analyze_done else IN_PROGRESS))
        elif tasks_status in [_S_READY_IMPL, _S_READY_VALIDATE, _S_DONE]:
            # nincs riport, de a tasks státusza már túllépett az analyze-on
            phases.append((ui("ph_analyze"), INDIRECT))
        else:
            phases.append((ui("ph_analyze"), NOT_RUN))

        # 5. Megvalósítás
        if tasks_status:
            if tasks_status in [_S_READY_VALIDATE, _S_DONE]:
                phases.append((ui("ph_implement"), DONE))
            elif tasks_status == _S_READY_IMPL:
                phases.append((_with_progress(ui("ph_implement"), tasks_file), IN_PROGRESS))
            else:
                phases.append((ui("ph_implement"), NOT_RUN))
        else:
            phases.append((ui("ph_implement"), NOT_RUN))

        # 6. Validálás (tesztek + kódreview — RV1)
        # Ha van riport, az dönt — a tasks.md státusza NEM írja felül (a 07 állítja `Kész`-re,
        # így önmagában körkörös bizonyíték lenne).
        val_file = next((f for f in (validate_file_1, validate_file_2, validate_file_3)
                         if f.exists()), None)
        review_open = False
        closed = rr.closed_rounds(val_file.read_text(encoding='utf-8')) if val_file else []
        if closed and not (review_file.exists() or review_file_legacy.exists()):
            review_open = (bool(rr.open_must_fix(closed[-1]["block"]))
                           and not training_accepted(cycle_path))
        else:
            for rf in (review_file, review_file_legacy):
                if rf.exists():
                    try:
                        review_open = "- [ ]" in rf.read_text(encoding='utf-8')
                    except Exception:
                        review_open = False
                    break
        if val_file is not None:
            verdict = get_report_verdict(val_file)
            if verdict is None:
                try:
                    verdict = "pass" if "PASS" in val_file.read_text(encoding='utf-8') else ""
                except Exception:
                    verdict = ""
            if ("pass" in verdict or training_accepted(cycle_path)) and not review_open:
                phases.append((ui("ph_validate"), DONE))
            else:
                phases.append((ui("ph_validate"), IN_PROGRESS))
        elif tasks_status == _S_DONE:
            # nincs riport, de a 07 lezárta a ciklus státuszait
            phases.append((ui("ph_validate"), INDIRECT))
        elif tasks_status == _S_READY_VALIDATE:
            phases.append((ui("ph_validate"), IN_PROGRESS))
        else:
            phases.append((ui("ph_validate"), NOT_RUN))

        # 7. Doc-sync — a terv-tételek pipái (DS10) a bizonyíték
        if doc_sync_file.exists():
            try:
                with open(doc_sync_file, 'r', encoding='utf-8') as f:
                    doc_content = f.read()
                # Ha van még befejezetlen checkbox
                doc_status = IN_PROGRESS if "- [ ]" in doc_content else DONE
            except Exception:
                doc_status = IN_PROGRESS
        else:
            doc_status = NOT_RUN
        phases.append((ui("ph_doc_sync"), doc_status))

        # 8. Merge — a 09 tényleges kimeneteiből (roadmap-lezárás, beolvasztott ciklus-ág),
        # NEM a doc-sync-plan.md puszta létezéséből: az a terv legyártásakor jön létre,
        # üres checkboxokkal, tehát semmit nem mond a merge-ről.
        if tasks_status != _S_DONE or doc_status not in (DONE, INDIRECT):
            phases.append((ui("ph_merge"), NOT_RUN))
        elif is_roadmap_cycle_closed(cycle_path.name):
            phases.append((ui("ph_merge"), DONE))
        else:
            merged = is_cycle_branch_merged(cycle_path.name)
            if merged is False:
                phases.append((ui("ph_merge"), IN_PROGRESS))
            elif merged is True:
                phases.append((ui("ph_merge"), DONE))
            else:
                phases.append((ui("ph_merge"), INDIRECT))


    else:
        # --- SIMPLIFIED (LIGHTWEIGHT) FLOW ---
        # QF3: a quick-flow második artefaktuma `tasks.md`; a `task.md` (egyes
        # szám) a QF2/QF3 előtti ciklusoké — a régi hely visszafelé
        # kompatibilitásból marad, ahogy az analyze/ és a test-report/ esetén is.
        if not tasks_file.exists():
            legacy_tasks_file = cycle_path / "task.md"
            if legacy_tasks_file.exists():
                tasks_file = legacy_tasks_file
        tasks_label = f'{ui("ph_tasks_light")} ({tasks_file.name})'
        spec_label = f'{ui("ph_spec_plan")} ({spec_file.name})'
        spec_status = get_status_from_file(spec_file)
        tasks_status = get_status_from_file(tasks_file)

        # 1. Spec
        if spec_status:
            if tasks_file.exists():
                phases.append((spec_label, DONE))
            else:
                phases.append((spec_label, IN_PROGRESS))
        elif spec_file.exists():
            # Státusz-mező nélküli (QF2 előtti) ciklus: a bizonyíték KÖZVETETT —
            # a spec megvan, és ha a feladatlista is elkészült belőle, a fázis lezárult.
            phases.append((spec_label,
                           INDIRECT if tasks_file.exists() else IN_PROGRESS))
        else:
            phases.append((spec_label, NOT_RUN))

        # 2. Tasks — a jóváhagyott (`Implementálásra kész`) feladatlista már kész fázis
        if tasks_status:
            if tasks_status in [_S_READY_IMPL, _S_READY_VALIDATE, _S_DONE]:
                phases.append((tasks_label, DONE))
            else:
                phases.append((tasks_label, IN_PROGRESS))
        elif tasks_file.exists():
            phases.append((tasks_label, INDIRECT))
        else:
            phases.append((tasks_label, NOT_RUN))

        # 3. Megvalósítás — a 3. fázis a `tasks.md`-t `Validálásra kész`-re zárja; a
        # validálás előtti quick-flow ciklusok egyből `Kész`-re
        if tasks_status:
            if tasks_status in [_S_READY_VALIDATE, _S_DONE]:
                phases.append((ui("ph_implement_light"), DONE))
            elif tasks_status == _S_READY_IMPL:
                phases.append((_with_progress(ui("ph_implement_light"), tasks_file), IN_PROGRESS))
            else:
                phases.append((ui("ph_implement_light"), NOT_RUN))
        elif tasks_file.exists():
            # Státusz nélkül a pipák az egyetlen jel (QF3 visszafelé-kompatibilitás).
            checked, total = count_checkboxes(tasks_file)
            if total and checked == total:
                phases.append((ui("ph_implement_light"), INDIRECT))
            elif checked:
                phases.append((_with_progress(ui("ph_implement_light"), tasks_file), IN_PROGRESS))
            else:
                phases.append((ui("ph_implement_light"), NOT_RUN))
        else:
            phases.append((ui("ph_implement_light"), NOT_RUN))

        # 4. Validálás (`as-validate-quick-flow`) — a riport dönt, mint a teljes flow-ban
        # (a PASS írja a `tasks.md` `Kész`-ét, tehát az önmagában körkörös bizonyíték).
        # A validálás bevezetése előtt lezárt quick-flow ciklusnak nincs riportja: N/A.
        val_file = rr.report_path(cycle_path)
        if val_file.exists():
            closed = rr.closed_rounds(val_file.read_text(encoding="utf-8"))
            verdict = get_report_verdict(val_file) or ""
            review_open = (bool(closed) and bool(rr.open_must_fix(closed[-1]["block"]))
                           and not training_accepted(cycle_path))
            phases.append((ui("ph_validate"),
                           DONE if "pass" in verdict and not review_open else IN_PROGRESS))
        elif tasks_status == _S_READY_VALIDATE:
            phases.append((ui("ph_validate"), IN_PROGRESS))
        elif tasks_status == _S_DONE:
            phases.append((ui("ph_validate"), NOT_APPLICABLE))
        else:
            phases.append((ui("ph_validate"), NOT_RUN))

    # A PR köre (`test-report/pr-validate/`) — CSAK ha a projektben van PR feladás
    # (`## Review and merge` → `PR submission: yes`), mindkét flow-ban.
    # A még el nem döntött (`undecided`) mező nem bukás: a generált nézet kimondja.
    rm = read_review_and_merge()
    if _flag_on(rm.get("pr submission")):
        state, _ = pr_round_state(cycle_path)
        # A szolgáltatón beolvasztott PR (`09c`): a PR köre a CI-é vagy a jóváhagyóé, helyben nem hagy
        # nyomot — a beolvasztás után a nyom nélküli kör közvetett bizonyíték (KÉSZ*), nem hátralévő munka;
        # különben a lezárt ciklus örökre FOLYAMATBAN maradna.
        if state == NOT_RUN and any(name == ui("ph_merge") and st_ == DONE for name, st_ in phases):
            state = INDIRECT
        phases.append((ui("ph_pr_validate"), state))
    elif is_undecided(rm.get("pr submission")):
        phases.append((ui("ph_pr_validate"), UNDECIDED))

    if with_gate and is_full_flow:
        mark_green_gates(cycle_path, phases)
    # Ciklus szintű összesített státusz meghatározása (az N/A — a fázis abban a
    # ciklusban még nem létezett — nem hátralévő munka)
    all_done = all(p[1] in (DONE, INDIRECT, NOT_APPLICABLE) for p in phases)
    any_started = any(p[1] in (DONE, INDIRECT, IN_PROGRESS, GATE_GREEN) for p in phases)
    
    overall_status = DONE if all_done else (IN_PROGRESS if any_started else NOT_RUN)
    
    return is_full_flow, phases, overall_status

# ── `--write` — a generált `cycle-status.md` ──────────────
# A fájl RENDERING, nem forrás: a bizonyítékból generáljuk, és KAPU SOHA NEM
# OLVASSA. A keret két dolgot kezel élesen külön: a DÖNTÉST perzisztálni kell
# (nem levezethető), a TÉNYT viszont levezetni a bizonyítékból, sosem
# önbevallásból. A „mi futott le" a második kategória — ha az ágens kézzel írná
# bele, hogy `VP2: PASS`, azzal a `report-gate-check.py` mellett egy önbevalló
# bizonyíték-csatorna nyílna. Egy hazudó státuszfájl rosszabb, mint a semmi.
_PHASE_EVIDENCE = [
    ("ph_spec", "spec.md"),
    ("ph_code_plan", "plan.md"),
    ("ph_test_plan", "plan.md"),
    ("ph_tasks", "tasks.md"),
    ("ph_analyze", "analyze/analyze-report.md"),
    ("ph_implement", "tasks.md"),
    ("ph_validate", "test-report/validate/validation-report.md"),
    ("ph_doc_sync", "doc-sync-plan.md"),
    ("ph_merge", "specs/roadmap.md"),
    ("ph_pr_validate", "test-report/pr-validate/validation-report.md"),
    ("ph_spec_plan", "spec-plan.md"),
    ("ph_tasks_light", "tasks.md"),
    ("ph_implement_light", "tasks.md"),
]


def _evidence_for(label):
    for key, path in _PHASE_EVIDENCE:
        value = ui(key)
        if label == value or label.startswith(value + " ("):
            return path
    return ""


def cycle_version(cycle_path):
    """A „Verzió" fejléc-sor értéke, vagy None, ha a sor elmarad.

    · lezárt ciklus → az ELŐÁLLÍTOTT verzió: a ciklus mappáját utoljára érintő
      commit `VERSION`-je (`git show <sha>:VERSION`) — determinisztikus, utólag is
      visszakereshető;
    · futó ciklus → a VÁRHATÓ verzió a `version-bump.py --dry-run`-ból, a
      lépés-típussal és a kiinduló értékkel. A futó ág `VERSION`-je még a régi
      értéken áll — a fájl nyers kiírása félrevezető lenne;
    · No-VCS projekt, vagy nincs `VERSION` → None (a sor elmarad)."""
    rc, inside = _git(["rev-parse", "--is-inside-work-tree"])
    if rc != 0 or inside.strip() != "true":
        return None
    if is_roadmap_cycle_closed(cycle_path.name):
        rc, sha = _git(["log", "-1", "--format=%H", "--", str(cycle_path)])
        if rc != 0 or not sha.strip():
            return None
        rc, value = _git(["show", f"{sha.strip()}:VERSION"])
        return value.strip() if rc == 0 and value.strip() else None
    script = Path(__file__).resolve().parent / "version-bump.py"
    if not script.is_file():
        return None
    try:
        proc = subprocess.run([sys.executable, str(script), str(cycle_path), "--dry-run"],
                              capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    vals = dict(line.split("=", 1) for line in proc.stdout.splitlines()
                if line.startswith("VERSION_") and "=" in line)
    if not vals.get("VERSION_NEXT"):
        return None
    if vals.get("VERSION_STEP") == "NONE":
        return f"{vals['VERSION_NEXT']} — {ui('cs_version_none')}"
    return (f"{vals['VERSION_NEXT']} — {ui('cs_version_expected')} "
            f"({vals.get('VERSION_STEP', '?')}, {ui('cs_version_from')}: {vals.get('VERSION_FROM', '?')})")


def suspended_for(cycle_path):
    """A felfüggesztést okozó (hibajavító vagy előrevett) ciklus neve a `suspended.md`-ből (a
    `Hibajavító ciklus` vagy az `Előrevett ciklus` mező; a `main-ahead-check.py` olvasójával), vagy None."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "main_ahead_check", Path(__file__).resolve().parent / "main-ahead-check.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.bugfix_cycle_of(cycle_path)
    except Exception:          # noqa: BLE001 — a név csak kiegészítés
        return None


def suspended_label(cycle_path):
    fix = suspended_for(cycle_path)
    return ui("cs_suspended_for").format(cycle=fix) if fix else ui("cs_suspended")


def suspension_and_bug_reports(cycle_path):
    """(felfüggesztve-e, [(hibajegy, státusz), …]).

    A `suspended.md` jelölőt az `as-report-bug` commitolja a futó ciklus mappájába,
    amikor egy külön hibajavító ciklus miatt leparkolja; az `as-synchronize`
    törli. A `bugfix-XX/bug-report.md` hibajegyek státusza (`Rögzítve` /
    `Bedolgozva (…)`) a fejlécük státusz-mezőjéből jön."""
    suspended = (cycle_path / "suspended.md").is_file()
    reports = []
    for report in sorted(cycle_path.glob("bugfix-*/bug-report.md")):
        state = "?"
        rx = re.compile(r"^\s*\*\*" + re.escape(fld("f_status")) + r":\*\*[ \t]*(.+?)\s*$")
        try:
            for line in report.read_text(encoding="utf-8").splitlines():
                m = rx.match(line)
                if m:
                    state = m.group(1).strip("` ")
                    break
        except OSError:
            pass
        reports.append((report.parent.name, state))
    return suspended, reports


def failed_validations(cycle_path):
    """[(`<mappa>/failed-validation-NN.md`, státusz, javasolt fázis)] a NEM lezárt
    validálási hibaleírásokról (`Nyitott` / `Bedolgozva (…)`), minden ellenőrzés
    mappájából (`validate/`, `pr-validate/`, `dev-test/`). A lezártak csak
    történet — a fejléc azt mutatja, mi vár még bedolgozásra vagy lezárásra."""
    out = []
    closed = st("fv_closed").lower()
    rx_status = re.compile(r"^\s*\*\*" + re.escape(fld("f_status")) + r":\*\*[ \t]*(.+?)\s*$", re.MULTILINE)
    rx_phase = re.compile(r"^\s*\*\*" + re.escape(fld("f_fv_phase")) + r":\*\*[ \t]*(.+?)\s*$", re.MULTILINE)
    for path in sorted(cycle_path.glob("test-report/*/failed-validation-*.md")):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        m = rx_status.search(text)
        state = m.group(1).strip("` ") if m else "?"
        if state.lower().startswith(closed):
            continue
        m = rx_phase.search(text)
        phase = m.group(1).replace("`", "").strip() if m else ""
        out.append((f"{path.parent.name}/{path.name}", state, phase))
    return out


def validation_rounds(cycle_path):
    """A validálási körök összesítése egy sorban (`3 (2 teljes, 1 gyors) — utolsó: FAIL`),
    vagy None, ha még nincs riport. A quick-flow ciklus fejlécébe kerül: ott a
    validálás egyetlen fázis-sora mögött a körök száma a hurok állapota."""
    path = rr.report_path(cycle_path)
    if not path.exists():
        return None
    blocks = rr.rounds(path.read_text(encoding="utf-8"))
    if not blocks:
        return None
    full = sum(1 for b in blocks if b["type"] == "full")
    light = sum(1 for b in blocks if b["type"] == "light")
    support = sum(1 for b in blocks if b["type"] == "support")
    return ui("cs_rounds_breakdown").format(total=len(blocks), full=full, light=light, support=support,
                                            last=blocks[-1]["result"].upper())


def dev_test_loop(cycle_path):
    """A PR nélküli ciklusvég javító hurka (`test-report/dev-test/` körei) egy sorban,
    vagy None, ha a hurok még nem futott."""
    path = Path(cycle_path) / "test-report" / "dev-test" / "validation-report.md"
    if not path.exists():
        return None
    blocks = rr.rounds(path.read_text(encoding="utf-8"))
    if not blocks:
        return None
    full = sum(1 for b in blocks if b["type"] == "full")
    light = sum(1 for b in blocks if b["type"] == "light")
    support = sum(1 for b in blocks if b["type"] == "support")
    return ui("cs_rounds_breakdown").format(total=len(blocks), full=full, light=light, support=support,
                                            last=blocks[-1]["result"].upper())


def pending_drifts(cycle_path):
    """A függő driftek (`jóváhagyásra vár` / `jóváhagyva`, vagy hiányzó lánc-tag)
    egysoros leírásai — a `drift-check.py` szabályai szerint."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "_drift_check", Path(__file__).resolve().parent / "drift-check.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        pending, _incomplete, _errors = mod.evaluate(Path(cycle_path))
        return pending
    except Exception:          # noqa: BLE001 — a státusz-kiírás ne álljon meg rajta
        return []


def deploy_line():
    """A deploy-szakasz nem kész állapotai egy státusz-sorban: a dev deploy és a
    próba-telepítés `needed` / `planned` állapota (a ciklusvég és a
    validálás ilyenkor kimondottan kihagyja), a pótlás parancsával; más állapotban None."""
    try:
        from doc_parsers import deploy_state
        info = deploy_state(Path("conventions.md").read_text(encoding="utf-8"))
    except Exception:          # noqa: BLE001
        return None
    parts = [ui("cs_deploy_open", v1=name, v2=value) for name, value in info["open"]]
    return " · ".join(parts) or None


# ── „Eredmény” — a ciklus egy oldalon (a validálás PASS-a után) ─────────────
# Mi készült el, mi bizonyítja, mi maradt nyitva, és a ciklusvég után a merge
# eredménye — a meglévő bizonyítékból (a `validation-report.md` utolsó lezárt
# körének DoD-táblája és megállapításai, a spec `Kapu:` sora, a merge-jelek).
# Ugyanaz a szabály, mint a fájl többi részére: rendering, kapu nem olvassa.

def _header_field(path, key, max_lines=20):
    """Egy `**<mező>:** <érték>` fejléc-sor értéke, vagy None."""
    try:
        head = "\n".join(path.read_text(encoding="utf-8").splitlines()[:max_lines])
    except OSError:
        return None
    m = re.search(r"^\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.+?)\s*$", head, re.MULTILINE)
    if not m:
        return None
    value = m.group(1).strip()
    return None if not value or value.startswith("_") else value


def _dod_rows(closed):
    """A legutolsó lezárt kör DoD-táblájának sorai: [(azonosító, eredmény, indoklás)]."""
    for r in reversed(closed):
        body = rr._section(r["block"], sec("definition_of_done"))
        if body is None:
            continue
        rows = []
        for line in body.splitlines():
            if not line.strip().startswith("|"):
                continue
            cells = rr._cells(line)
            if len(cells) < 3 or set(cells[0]) <= set("-: ") or not cells[0].startswith("DoD"):
                continue
            rows.append((cells[0], cells[1], cells[2]))
        if rows:
            return rows
    return []


def _junit_case_green(xml_path, name):
    """True, ha a JUnit XML-ben a `name` (`<classname> > <name>`, osztály nélkül csak a
    név — ahogy a `run-tests.py` a bukott tételeket írja) eset zöld: nincs hibája,
    bukása, kihagyása; False, ha nem zöld vagy nincs benne; None, ha nem JUnit-fájl."""
    import xml.etree.ElementTree as ET
    try:
        root = ET.parse(xml_path).getroot()
    except Exception:          # noqa: BLE001 — nem JUnit (vagy nem XML) formátum
        return None
    if root.tag not in ("testsuite", "testsuites"):
        return None
    found = False
    for case in root.iter("testcase"):
        cls, nm = case.get("classname", ""), case.get("name", "")
        full = f"{cls} > {nm}".strip(" >") if cls else nm
        if full != name:
            continue
        if any(case.find(t) is not None for t in ("failure", "error", "skipped")):
            return False
        found = True
    return found


def bug_results(cycle_path, round_path):
    """[(hibajegy, eredmény, teszt)] a ciklus hibajegyeiről: `igazolva`, ha a
    `Reprodukáló teszt neve` mezőben álló teszt a kör `results.json`-jában hivatkozott
    JUnit-fájlok egyikében zöld; `nem hiba` a `Lezárva — nem hiba` hibajegynél;
    egyébként `nem igazolt` (nincs teszt, nem futott, nem zöld, vagy nem JUnit)."""
    out = []
    reports = sorted(Path(cycle_path).glob("bugfix-*/bug-report.md"))
    if not reports:
        return out
    files = []
    try:
        data = json.loads((Path(round_path) / "results.json").read_text(encoding="utf-8"))
        for entry in data.get("results", []):
            ref = entry.get("eredmeny")
            if not ref:
                continue
            if any(ch in Path(ref).name for ch in "*?["):
                hits = sorted(Path(ref).parent.glob(Path(ref).name)) if Path(ref).parent.is_dir() else []
                files.extend(hits or sorted(Path(round_path).glob(Path(ref).name)))
                continue
            for cand in (Path(ref), Path(round_path) / Path(ref).name):
                if cand.is_file():
                    files.append(cand)
                    break
    except (OSError, ValueError, AttributeError):
        pass
    not_a_bug = st("bugfix_not_a_bug").lower()
    for report in reports:
        status = (_header_field(report, "f_status") or "").strip("` ").lower()
        name = (_header_field(report, "f_repro_test_name") or "").strip("` ")
        if status.startswith(not_a_bug):
            out.append((report.parent.name, ui("cs_bug_not_a_bug"), None))
            continue
        green = bool(name) and name != "—" and any(_junit_case_green(f, name) for f in files)
        out.append((report.parent.name, ui("cs_bug_verified" if green else "cs_bug_unverified"),
                    name if name and name != "—" else None))
    return out


def cycle_result(cycle_path, is_full_flow):
    """Az „Eredmény” rész sorai, vagy [], amíg a validálás nem PASS."""
    val = rr.report_path(cycle_path)
    if not val.exists():
        return []
    closed = rr.closed_rounds(val.read_text(encoding="utf-8"))
    if not closed or "pass" not in closed[-1]["result"] or rr.open_must_fix(closed[-1]["block"]):
        return []
    last = closed[-1]
    rel = val.relative_to(cycle_path).as_posix()
    link = f"[`{rel}`]({rel})"
    lines = [f"## {ui('cs_result')}", "", ui("cs_result_note"), ""]
    lines.append(f"**{ui('cs_result_validation')}:** PASS — {link} "
                 f"({ui('cs_result_round').format(n=last['num'])})")
    spec_file = cycle_path / ("spec.md" if is_full_flow else "spec-plan.md")
    gate = _header_field(spec_file, "f_gate") if is_full_flow else None
    if gate:
        lines.append(f"**{ui('cs_result_spec_gate')}:** {gate}")
    merged = is_roadmap_cycle_closed(cycle_path.name) or is_cycle_branch_merged(cycle_path.name) is True
    if merged:
        merge = ui("cs_result_merged")
        pr_report = cycle_path / "test-report" / "pr-validate" / "validation-report.md"
        verdict = get_report_verdict(pr_report) if pr_report.exists() else None
        if verdict:
            merge += " · " + ui("cs_result_pr_round").format(verdict=verdict.upper())
        lines.append(f"**{ui('cs_result_merge')}:** {merge}")
    dod = _dod_rows(closed)
    if dod:
        lines += ["", f"### {sec('definition_of_done')}", "",
                  f"| ID | {ui('cs_result')} | {ui('cs_evidence')} |", "|---|---|---|"]
        lines += [f"| {i} | {res} | {why} — {link} |" for i, res, why in dod]
    wontfix = st("finding_wontfix").lower()
    open_items = [f"`{f['id']}` ({f['severity']}) — {f['what']}"
                  for f in rr.findings(last["block"]) if wontfix in f["fate"].lower()]
    open_items += [f"{ui('cs_pending_drift')}: {d}" for d in pending_drifts(cycle_path)]
    bugs = bug_results(cycle_path, rr.round_dir(cycle_path, last["num"], rr.base_of_report(val)))
    if bugs:
        lines += ["", f"### {ui('cs_bug_reports')}", ""]
        lines += [f"- `{n}` — {res}" + (f" (`{t}`)" if t else "") for n, res, t in bugs]
    lines += ["", f"### {ui('cs_result_open')}", ""]
    lines += [f"- {x}" for x in open_items] or [ui("cs_result_nothing_open")]
    review = rr.review_path(cycle_path, last["num"], rr.base_of_report(val))
    third = (review.relative_to(cycle_path).as_posix(), ui("cs_result_what_reviewed")) if review.exists() \
        else ("tasks.md", ui("cs_result_what_done"))
    files = [(spec_file.name, ui("cs_result_what_asked")), (rel, ui("cs_result_what_proves")), third]
    lines += ["", f"**{ui('cs_result_open_these')}:** "
              + " · ".join(f"[`{n}`]({n}) — {w}" for n, w in files), ""]
    return lines

def render_cycle_status(cycle_path):
    """A `cycle-status.md` tartalma stringként."""
    is_full_flow, phases, overall = analyze_cycle(cycle_path)
    desc = get_cycle_title_and_desc(cycle_path)
    flow_str = ui("cs_flow_full") if is_full_flow else ui("cs_flow_light")

    lines = [f"# {ui('cs_title')} — {cycle_path.name}", ""]
    lines.append(f"> {ui('cs_generated_note')}")
    lines.append("")
    lines.append(f"**{ui('cs_description')}:** {desc}")
    lines.append(f"**{ui('cs_type')}:** {flow_str}")
    version = cycle_version(cycle_path)
    if version:
        lines.append(f"**{ui('cs_version')}:** {version}")
    suspended, reports = suspension_and_bug_reports(cycle_path)
    if suspended:
        lines.append(f"**{fld('f_status')}:** ⏸ {suspended_label(cycle_path)} (`suspended.md`)")
    if reports:
        lines.append(f"**{ui('cs_bug_reports')}:** " + " · ".join(f"`{n}` — {s}" for n, s in reports))
    for item in open_send_back_items(cycle_path):
        lines.append(f"**{ui('cs_send_back')}:** ⏸ " + ui("cs_send_back_item", id=item["id"], file=item["file"],
                     source=item["source"], target=item["target"],
                     cmd=send_back_command(item["target"], cycle_path)))
    for line in stopped_acceptances(cycle_path):
        lines.append(f"**{fld('f_status')}:** ⚠ {line}")
    away = removed_for_review(cycle_path)
    if away:
        lines.append(f"**{fld('f_status')}:** ⏸ " + ui("cs_doc_on_review_branch", doc=away[0], branch=away[1]))
    dline = deploy_line()
    if dline:
        lines.append(f"**{ui('cs_deploy')}:** {dline}")
    drifts = pending_drifts(cycle_path)
    if drifts:
        lines.append(f"**{ui('cs_pending_drift')}:** ⏸ " + " · ".join(drifts)
                     + f" — {ui('cs_pending_drift_note')}")
    fvs = failed_validations(cycle_path)
    if fvs:
        lines.append(f"**{ui('cs_failed_validations')}:** " + " · ".join(
            f"`{n}` — {s}" + (f" → {p}" if p else "") for n, s, p in fvs))
    rounds_line = None if is_full_flow else validation_rounds(cycle_path)
    if rounds_line:
        lines.append(f"**{ui('cs_validation_rounds')}:** {rounds_line}")
    dt_line = dev_test_loop(cycle_path)
    if dt_line:
        lines.append(f"**{ui('cs_dev_test_loop')}:** {dt_line}")
    lines.append(f"**{fld('f_status')}:** {_s_label(overall)}")
    lines.append("")
    lines.extend(cycle_result(cycle_path, is_full_flow))
    lines.append(f"| {ui('cs_phase_col')} | {fld('f_status')} | {ui('cs_evidence')} |")
    lines.append("|---|---|---|")
    for name, state in phases:
        ev = _evidence_for(name)
        lines.append(f"| {name} | {_s_label(state)} | {('`' + ev + '`') if ev else '—'} |")
    if is_full_flow:
        mtp = get_manual_test_plan_state(cycle_path)
        lines.append(f"| {ui('ph_manual_test')} | {_s_label(mtp)} | `manual-test-plan.md` |")
    lines.append("")

    left = [name for name, state in phases if state not in (DONE, INDIRECT, NOT_APPLICABLE)]
    lines.append(f"## {ui('cs_whats_left')}")
    lines.append("")
    if left:
        lines.extend(f"- {name}" for name in left)
    else:
        lines.append(ui("cs_nothing_left"))
    if any(state == INDIRECT for _, state in phases):
        lines.append("")
        lines.append(f"`{ui('s_done_indirect')}` {ui('cs_indirect_note')}")
    lines.append("")
    return "\n".join(lines)


def write_cycle_status(cycle_path):
    """A `cycle-status.md` kiírása a ciklus mappájának GYÖKERÉBE.

    Miért nem a repó gyökerébe: a keret támogat párhuzamos ciklusokat külön
    worktree-kben (PW3/PW4) — egy közös fájlt két ciklus egyszerre írna, és
    minden merge-nél ütközne. Itt a fájl ütközésmentes, a ciklussal utazik, és
    a merge után ugyanazon a stabil útvonalon él a fő branch-en."""
    target = cycle_path / "cycle-status.md"
    target.write_text(render_cycle_status(cycle_path), encoding="utf-8")
    stamp_version(cycle_path)
    return target


# ── `ale-spec.version` — melyik ale-spec verzióval készült a ciklus ──────────
# Ugyanabban a `--write` hívásban, amely a fázis-záró commit előtt fut: a ciklus első
# lezárt fázisa írja az első sort, a későbbi csak akkor fűz hozzá, ha a verzió (branch,
# commit, `dirty`, platform) eltér az utolsó sortól. Az író az `alespec-version.py`
# (a futó platform `alespec-install.json`-jából); hiányzó fájlnál a sor
# `ismeretlen verzió`, és a fázis nem áll meg.
_PHASE_TAGS = {
    "ph_spec": "02-spec", "ph_code_plan": "03a-code-plan", "ph_test_plan": "03b-test-plan",
    "ph_tasks": "04-tasks", "ph_analyze": "05-analyze", "ph_implement": "06-implement",
    "ph_validate": "07-validate", "ph_doc_sync": "08-doc-sync", "ph_merge": "09-merge",
    "ph_pr_validate": "09b-merge", "ph_spec_plan": "quick-flow-spec-plan",
    "ph_tasks_light": "quick-flow-tasks", "ph_implement_light": "quick-flow-implement",
}


def last_closed_phase(cycle_path):
    """A legutolsó lezárt fázis rövid neve a fázis-táblából — vagy None."""
    is_full_flow, phases, _overall = analyze_cycle(cycle_path)
    by_label = {ui(k): k for k in _PHASE_TAGS}
    last = None
    for label, state in phases:
        if state == DONE and label in by_label:
            last = by_label[label]
    if last is None:
        return None
    if last == "ph_validate" and not is_full_flow:
        return "validate-quick-flow"
    return _PHASE_TAGS[last]


def stamp_version(cycle_path):
    phase = last_closed_phase(cycle_path)
    if phase is None:
        return
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "alespec_version", Path(__file__).resolve().parent / "alespec-version.py")
    if spec is None or not Path(spec.origin).is_file():
        return
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.stamp(cycle_path, phase)


def branch_warning(cycle_path):
    """The lines that replace the phase table when the status cannot be judged here: the cycle has an open branch
    that is not the current one, or the folder is a stub. None on the cycle's own branch (unchanged output)."""
    current, opens = open_cycle_branches()
    entry = branch_of(cycle_path, opens)
    if entry and entry["branch"] != current:
        return [ui("cs_wrong_branch", branch=entry["branch"])]
    if is_stub_folder(cycle_path):
        return [ui("cs_stub_folder", folder=f"specs/{cycle_path.name}")
                + (ui("cs_stub_branch", branch=entry["branch"]) if entry else "")]
    return None


def print_open_branches(local_names):
    """The cycles of the open branches that have no real folder here, with the branch name."""
    _current, opens = open_cycle_branches()
    rows = [o for o in opens if o.get("folder") and (o["folder"].split("/", 1)[-1] not in local_names
                                                     or is_stub_folder(Path(o["folder"])))]
    if rows:
        print(f"{BOLD}{ui('cs_open_branches')}{RESET}")
        for o in rows:
            print(ui("cs_open_branch_item", folder=o["folder"].split("/", 1)[-1], branch=o["branch"]))
        print("")
    return rows


def print_cycle_phases(cycle_path):
    name = cycle_path.name
    warning = branch_warning(cycle_path)
    if warning:
        print(f"\n{BOLD}{CYAN}=== {ui('cs_title')}: {name} ==={RESET}")
        for line in warning:
            print(f"{YELLOW}{line}{RESET}")
        print("")
        return
    desc = get_cycle_title_and_desc(cycle_path)
    is_full_flow, phases, overall = analyze_cycle(cycle_path, with_gate=True)
    
    flow_str = ui("cs_flow_full") if is_full_flow else ui("cs_flow_light")
    print(f"\n{BOLD}{CYAN}=== {ui('cs_title')}: {name} ==={RESET}")
    print(f"{BOLD}{ui('cs_description')}:{RESET} {desc}")
    print(f"{BOLD}{ui('cs_type')}:{RESET}  {flow_str}")
    version = cycle_version(cycle_path)
    if version:
        print(f"{BOLD}{ui('cs_version')}:{RESET} {version}")
    suspended, reports = suspension_and_bug_reports(cycle_path)
    if suspended:
        print(f"{BOLD}{YELLOW}⏸ {suspended_label(cycle_path)}{RESET}")
    if reports:
        print(f"{BOLD}{ui('cs_bug_reports')}:{RESET} " + " · ".join(f"{n} — {s}" for n, s in reports))
    for item in open_send_back_items(cycle_path):
        print(f"{BOLD}{YELLOW}⏸ {ui('cs_send_back')}:{RESET} " + ui("cs_send_back_item", id=item["id"],
              file=item["file"], source=item["source"], target=item["target"],
              cmd=send_back_command(item["target"], cycle_path)))
    for line in stopped_acceptances(cycle_path):
        print(f"{BOLD}{YELLOW}⚠ {line}{RESET}")
    away = removed_for_review(cycle_path)
    if away:
        print(f"{BOLD}{YELLOW}⏸ " + ui("cs_doc_on_review_branch", doc=away[0], branch=away[1]) + RESET)
    dline = deploy_line()
    if dline:
        print(f"{BOLD}{ui('cs_deploy')}:{RESET} {dline}")
    drifts = pending_drifts(cycle_path)
    if drifts:
        print(f"{BOLD}{YELLOW}⏸ {ui('cs_pending_drift')}:{RESET} " + " · ".join(drifts)
              + f" — {ui('cs_pending_drift_note')}")
    fvs = failed_validations(cycle_path)
    if fvs:
        print(f"{BOLD}{YELLOW}{ui('cs_failed_validations')}:{RESET} " + " · ".join(
            f"{n} — {s}" + (f" → {p}" if p else "") for n, s, p in fvs))
    rounds_line = None if is_full_flow else validation_rounds(cycle_path)
    if rounds_line:
        print(f"{BOLD}{ui('cs_validation_rounds')}:{RESET} {rounds_line}")
    dt_line = dev_test_loop(cycle_path)
    if dt_line:
        print(f"{BOLD}{ui('cs_dev_test_loop')}:{RESET} {dt_line}")

    status_color = GREEN if overall == DONE else YELLOW
    print(f"{BOLD}{fld('f_status')}:{RESET} {status_color}{_s_label(overall)}{RESET}\n")

    print(f"{BOLD}{ui('cs_phases')}:{RESET}")
    for phase_name, p_status in phases:
        if p_status == DONE:
            p_color = GREEN
        elif p_status == INDIRECT:
            p_color = GREEN + DIM
        elif p_status in (IN_PROGRESS, GATE_GREEN):
            p_color = YELLOW
        else:
            p_color = DIM
        print(f"  {p_color}● {phase_name:<35} → {_s_label(p_status)}{RESET}")
        if p_status == GATE_GREEN:
            print(f"    {GREEN}{ui('cs_gate_green_next', phase=phase_name, cmd=next_cmd(phase_name, cycle_path))}{RESET}")
    if is_full_flow:
        # vizuálisan elkülönített sor (`·`, DIM), hogy ne tűnjön fázisnak
        mtp = get_manual_test_plan_state(cycle_path)
        label = ui("ph_manual_test")
        print(f"  {DIM}· {label:<35} → {_s_label(mtp)}{RESET}")
    if any(p[1] == INDIRECT for p in phases):
        print(f"  {DIM}* {ui('cs_indirect_note')}{RESET}")
    print("")

def text_fallback_menu(cycles):
    print(f"\n{BOLD}{CYAN}=== {ui('cs_list_title')} ==={RESET}\n")
    
    incomplete_cycles = []
    
    for i, cycle in enumerate(cycles):
        is_full_flow, phases, overall = analyze_cycle(cycle)
        desc = get_cycle_title_and_desc(cycle)
        
        status_color = GREEN if overall == DONE else YELLOW
        print(f"  {BOLD}{i+1}. {cycle.name:<25}{RESET} | {status_color}{_s_label(overall):<12}{RESET} | {desc}")
        
        if overall != DONE:
            incomplete_cycles.append(cycle)
            
    if not incomplete_cycles:
        print(ui("cst_all_done", GREEN=GREEN, BOLD=BOLD, RESET=RESET))
        sys.exit(0)
        
    print(ui("cst_unfinished_overview", BOLD=BOLD, RESET=RESET))
    print(ui("cst_choose_number", DIM=DIM, RESET=RESET))
    for idx, cycle in enumerate(incomplete_cycles):
        print(f"  [{idx+1}] {cycle.name}")
        
    try:
        choice = input(ui("cst_choice", BOLD=BOLD, n=len(incomplete_cycles), RESET=RESET)).strip()
        if choice == "":
            print(ui("cst_exit"))
            sys.exit(0)
        val = int(choice) - 1
        if 0 <= val < len(incomplete_cycles):
            print_cycle_phases(incomplete_cycles[val])
        else:
            print(ui("cst_invalid_choice", RED=RED, RESET=RESET))
    except (ValueError, KeyboardInterrupt, EOFError):
        print(ui("cst_exit_nl"))

def curses_menu(stdscr, cycles):
    import curses
    
    # Kurzor kikapcsolása
    curses.curs_set(0)
    
    # Színpárok definiálása
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_GREEN, -1)   # Zöld (KÉSZ)
    curses.init_pair(2, curses.COLOR_YELLOW, -1)  # Sárga (FOLYAMATBAN)
    curses.init_pair(3, curses.COLOR_CYAN, -1)    # Ciklon kék
    curses.init_pair(4, curses.COLOR_WHITE, curses.COLOR_BLUE) # Kiválasztott sor
    
    incomplete_cycles = []
    all_cycle_info = []
    
    for cycle in cycles:
        is_full_flow, phases, overall = analyze_cycle(cycle)
        desc = get_cycle_title_and_desc(cycle)
        all_cycle_info.append((cycle, is_full_flow, phases, overall, desc))
        if overall != DONE:
            incomplete_cycles.append((cycle, is_full_flow, phases, overall, desc))
            
    if not incomplete_cycles:
        return None  # Kilép, ha nincs nyitott ciklus
        
    current_row = 0
    
    while True:
        stdscr.clear()
        height, width = stdscr.getmaxyx()
        
        # Cím sor
        stdscr.attron(curses.A_BOLD | curses.color_pair(3))
        stdscr.addstr(1, 2, ui("cst_tui_title"))
        stdscr.attroff(curses.A_BOLD | curses.color_pair(3))
        stdscr.addstr(2, 2, ui("cst_tui_help"))
        
        # Bal oldali lista: Nem befejezett ciklusok
        col_width = min(40, width // 2 - 2)
        stdscr.addstr(4, 2, "NYITOTT CIKLUSOK:", curses.A_UNDERLINE | curses.A_BOLD)
        
        for idx, (cycle, is_ff, phases, overall, desc) in enumerate(incomplete_cycles):
            x = 2
            y = 5 + idx
            
            if y >= height - 3:
                break
                
            status_char = "●"
            # Szín választása
            color = curses.color_pair(2) # sárga folyamatban
            
            if idx == current_row:
                stdscr.attron(curses.color_pair(4))
                stdscr.addstr(y, x, f" {status_char} {cycle.name:<{col_width-5}} ")
                stdscr.attroff(curses.color_pair(4))
            else:
                stdscr.addstr(y, x, f" ")
                stdscr.attron(color)
                stdscr.addstr(status_char)
                stdscr.attroff(color)
                stdscr.addstr(f" {cycle.name:<{col_width-5}}")
                
        # Jobb oldali panel: A kiválasztott ciklus fázisai
        if incomplete_cycles:
            sel_cycle, sel_ff, sel_phases, sel_overall, sel_desc = incomplete_cycles[current_row]
            rx = width // 2
            
            stdscr.attron(curses.A_BOLD | curses.color_pair(3))
            stdscr.addstr(4, rx, ui("cst_tui_details", name=sel_cycle.name))
            stdscr.attroff(curses.A_BOLD | curses.color_pair(3))
            
            flow_type = ui("cs_flow_full") if sel_ff else ui("cs_flow_light")
            stdscr.addstr(5, rx, f"{ui('cs_type')}:  {flow_type}")
            stdscr.addstr(6, rx, f"{ui('cs_description')}: {sel_desc[:width-rx-10]}")
            
            stdscr.addstr(8, rx, f"{ui('cs_phases')}:", curses.A_UNDERLINE | curses.A_BOLD)
            
            for p_idx, (phase_name, p_status) in enumerate(sel_phases):
                py = 10 + p_idx
                if py >= height - 3:
                    break
                    
                if p_status == DONE:
                    pc = curses.color_pair(1)
                elif p_status == INDIRECT:
                    pc = curses.color_pair(1) | curses.A_DIM
                elif p_status == IN_PROGRESS:
                    pc = curses.color_pair(2)
                else:
                    pc = curses.A_DIM
                    
                stdscr.attron(pc)
                stdscr.addstr(py, rx, f" ● {_s_label(p_status):<12}")
                stdscr.attroff(pc)
                stdscr.addstr(f" {phase_name}")

            if sel_ff:
                py = 10 + len(sel_phases)
                if py < height - 3:
                    stdscr.attron(curses.A_DIM)
                    stdscr.addstr(py, rx, f" · {_s_label(get_manual_test_plan_state(sel_cycle)):<12}")
                    stdscr.attroff(curses.A_DIM)
                    stdscr.addstr(" " + ui("ph_manual_test"))

        stdscr.refresh()
        
        # Billentyűzet olvasása
        key = stdscr.getch()
        
        if key == curses.KEY_UP:
            current_row = (current_row - 1) % len(incomplete_cycles)
        elif key == curses.KEY_DOWN:
            current_row = (current_row + 1) % len(incomplete_cycles)
        elif key in [curses.KEY_ENTER, 10, 13]: # Enter
            return incomplete_cycles[current_row][0]
        elif key == 27: # ESC
            return None

def main():
    args = [a for a in sys.argv[1:] if a != "--write"]
    write_mode = "--write" in sys.argv[1:]

    # Ha van argumentum (konkrét ciklus név vagy elérési út)
    if args:
        arg = args[0]
        # Ha elérési utat adtak meg (pl. specs/cycle-01-...)
        target_path = Path(arg)
        if not target_path.exists():
            # Ha csak nevet adtak meg (pl. cycle-01-...)
            target_path = Path("specs") / arg

        if target_path.exists() and target_path.is_dir():
            if write_mode:
                written = write_cycle_status(target_path)
                print(f"{GREEN}{ui('cs_written')}: {written}{RESET}")
            print_cycle_phases(target_path)
            sys.exit(0)
        else:
            print(ui("cst_cycle_dir_missing", RED=RED, arg=arg, RESET=RESET))
            sys.exit(1)

    if write_mode:
        print(ui("cst_write_needs_cycle", RED=RED, RESET=RESET))
        sys.exit(2)

    cycles = get_cycles()
    stubs = {c.name for c in cycles if is_stub_folder(c)}
    cycles = [c for c in cycles if c.name not in stubs]
    if not sys.stdout.isatty() or not cycles:
        shown = print_open_branches({c.name for c in cycles})
        if not cycles and shown:
            sys.exit(0)
    if not cycles:
        print(ui("cst_no_cycle_dirs", RED=RED, RESET=RESET))
        print(ui("cst_check_specs", DIM=DIM, RESET=RESET))
        sys.exit(1)
        
    # Ellenőrizzük, hogy terminálban vagyunk-e (interaktív TTY)
    if not sys.stdout.isatty():
        # Nem interaktív fallback: csak kilistázunk mindent
        print(f"\n{CYAN}=== {ui('cs_list_title')} ==={RESET}\n")
        for cycle in cycles:
            is_ff, phases, overall = analyze_cycle(cycle)
            desc = get_cycle_title_and_desc(cycle)
            status_color = GREEN if overall == DONE else YELLOW
            print(f"  ● {cycle.name:<25} | {status_color}{_s_label(overall):<12}{RESET} | {desc}")
        print("")
        sys.exit(0)
        
    # Próbáljuk a curses TUI-t futtatni
    try:
        import curses
        selected_cycle = curses.wrapper(curses_menu, cycles)
        if selected_cycle:
            # Kilépés után kiírjuk a kiválasztott ciklus részletes státuszát
            print_cycle_phases(selected_cycle)
    except Exception:
        # Ha a curses nem támogatott vagy meghiúsul (pl. nincs megfelelő TERM változó)
        text_fallback_menu(cycles)

if __name__ == "__main__":
    main()
