#!/usr/bin/env python3
"""A fázis záró üzenetének kötelező farka — determinisztikusan, a lemez állapotából.

Miért kell: a záró üzenet utolsó elemei (a commit azonosítója, a következő lépés
leírásának linkje, a `/clear` felszólítás és a pontos parancs) egy hosszú munkamenet
végén, a kontextus tömörítése után kimaradhatnak, és ahol két ág van (PR-rel vagy
anélkül, van-e következő ciklus, melyik fázisnak szól egy hibaleírás), a kész,
kimásolható mindkét ág rossz választásra csábít. A script a döntést a fájlokból
hozza meg, és csak a kiválasztott parancsot írja ki.

Kimenet, ebben a sorrendben (a fázis saját mondatai elé kerülhetnek, utána semmi):
  1. a commit sora (`git log -1`; ha a tárgysor nem a fázisé — commit nélküli lépés —,
     „a legutóbbi commit” alakban; No-VCS projektben a „nincs verziókezelő” sor)
  2. a következő lépés leírásának linkje
  3. a `/clear` felszólítás
  4. a parancs kódblokkban — vagy, ha nincs folytató parancs (drift-javaslat, a
     drift-korlát spec-kérdése), annak kimondása
  (5. hibaleírás bedolgozása utáni validálásnál a zárójeles magyarázó mondat)
  Hibajavító ciklus végén (`09`, `09b`, `09c`), ha egy felfüggesztett
  ciklus vár rá, a 4. pont helyén a folytatás-farok: a figyelmeztetés (a felfüggesztett ciklus,
  az ága, a fázis, ahol megállt), egy másik munkafában álló ágnál a `cd` sora, a `/clear` és a
  szinkron parancsa, a szinkron utáni várható lépés, és — interaktív, gites futásban — utolsó
  sorként a visszaváltás kérdése.

A döntések forrása:
  · a `conventions.md` `## Review and merge` `PR submission` mezője (`08`,
    `validate-quick-flow`): `yes` → `/as-create-pr`, `no` és `n/a` (verziókezelő nélkül) →
    `/as-merge-deploy-test` — hiányzó vagy érvénytelen érték → `exit 2` a mező nevével;
  · a `conventions.md` `SDD mode` mezője a `09a` után: `centralized` → a PR körét a CI viszi,
    a beolvasztás a PR-en a fejlesztőé; utána `/as-finish-pr` (szabály alapú zárásnál — a
    `.ci/README.md` `CI_AGENT="none"` sora, belépő nélkül — a PR-t a platform szabályai viszik); `isolated` → `/as-merge`, és egy
    sor arról, hogy a szolgáltatónál beolvasztott PR után az `/as-finish-pr` zár; hibás vagy
    hiányzó érték → `exit 2` a hiba sorával;
  · a `specs/roadmap.md` (`09`, `09b`, `09c`): az első `cycle-NN` címsor a mostani után,
    `✅` nélkül → a spec fázisa, különben `/as-add-cycles`;
  · hibajavító ciklus végén (`09`, `09b`, `09c`) a `bugfix-01/bug-report.md`
    `Felfüggesztett ciklus` mezőjének azonosítója a `cycle-open.py --list-open` soraiban
    (`suspended`, a lezárt ciklus nélkül; verziókezelő nélkül a munkafa mappája a
    `suspended.md`-vel) → a szinkron parancsa a roadmap-következő helyett; ha előtte egy másik
    nyitott hibajavító ciklus áll, annak a folytatása; a fázis és a várható lépés a felfüggesztett
    ciklus mappájából (gites projektben a saját ágáról, `git archive`);
  · a hibaleírás `Javasolt fázis` mezője (megállás, `--failure-description`):
    `06` → `/as-implement`, `08` → `/as-doc-sync`, quick-flow → `/as-quick-flow`,
    `drift-NN` → a felhasználó dönt, a drift-korlát → a spec-kérdés, környezeti
    hiba → az ellenőrzés újrafuttatása;
  · a `06` záró üzenete: ha a ciklusban `Bedolgozva` állapotú hibaleírás áll
    (`dev-test/` vagy `validate/`), a `07` parancsa a hibaleírásra mutat;
  · a `report-bug` és a `synchronize-cycle`: a ciklus fázis-státuszai.

A fázisonkénti effort (Copilot-telepítésben): ha a scriptek mellett áll a `phase-effort.json`
(a telepítő csak Copilot alatt írja: a munkamenet modellje és a skill → effort tábla), és a
kiadott parancs skilljének effortja eltér a lezárt fázisétól, a `/clear` sor helyett az
újraindítás sora áll (`copilot --model <modell> --reasoning-effort <szint>`) — a `/clear` az
effortot nem állítja át. A lezárt fázis szintje a `--phase` kódjából jön (`02`, `03a`, `03b` a
spec- és terv-írás skillje; minden más kód az alapszint), a következőé a parancs első szavából.

A linkek a telepítő által generált táblából jönnek (`phase-close-links.json` a
scriptek mellett — a záró sablonok feloldott `<doc-link:…>` tokenjeiből); a repóban
futtatva a telepítő feloldóját hívja.

Használat:
  phase-close.py --phase <00|01|02|03a|03b|04|05|06|07|08|09|09a|09b|09c|quick-flow|
                          validate-quick-flow|report-bug|synchronize-cycle>
                 --result <pass|stop> [--cycle <ciklus-mappa>]
                 [--failure-description <fájl>] [--conventions conventions.md]

Kilépő kód: 0 = kiírva · 2 = hiányzó / érvénytelen bemenet (a mező vagy a fájl neve a
hibaüzenetben) — alapértéket a script nem választ.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from doc_parsers import fv_phase_kind, pr_submission  # noqa: E402
from lang_keys import commands, fld, lang, st, ui, doc  # noqa: E402

LINKS_FILE = HERE / "phase-close-links.json"
EFFORT_FILE = HERE / "phase-effort.json"
# a `--phase` kódja → a lezárt fázis skillje (a fázisonkénti effort táblájának kulcsa)
PHASE_SKILL = {"02": "as-write-spec", "03a": "as-write-code-plan", "03b": "as-write-test-plan"}
ROADMAP = Path("specs/roadmap.md")
CYCLE_DIR_RE = re.compile(r"(cycle-\d+(?:\.\d+)?[-_][\w.-]+)")


def fail(msg):
    print(ui("pcl_error", msg=msg), file=sys.stderr)
    sys.exit(2)


# ── a link-tábla ───────────────────────────────────────────────────────────────
def load_links():
    """{`oldal#horgony`: a feloldott link-mondat}. Telepítve a `phase-close-links.json`,
    a repóban a telepítő saját feloldója."""
    if LINKS_FILE.is_file():
        try:
            return json.loads(LINKS_FILE.read_text(encoding="utf-8"))
        except ValueError:
            return {}
    helper = HERE / "install-helper.py"
    if not helper.is_file():
        return {}
    import importlib.util
    spec = importlib.util.spec_from_file_location("install_helper", helper)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.PROJECT_LANG = lang() or "hu"
    return mod.build_phase_close_links(HERE.parents[1])


def link(links, key, label):
    entry = links.get(key)
    if isinstance(entry, dict):
        return entry.get("line", "")
    if entry:
        return entry
    return f"{label}: {key}"


# ── a lemez állapota ───────────────────────────────────────────────────────────
def commit_line():
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%h%x09%s"], capture_output=True,
                             text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        out = None
    if out is None or out.returncode != 0 or not out.stdout.strip():
        return ui("pc_no_vcs")
    sha, _, subject = out.stdout.strip().partition("\t")
    phase = getattr(ARGS, "phase", None)
    if not commit_is_phase(subject, phase):
        # A fázis a saját commitja után visszaintegrálhatott (a `00` közvetlen merge-e a fő
        # ágra): ilyenkor a HEAD egy merge-commit, a fázis commitja a beolvasztott ág csúcsa (`HEAD^2`).
        try:
            prev = subprocess.run(["git", "log", "-1", "--format=%h%x09%s", "HEAD^2"],
                                  capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.SubprocessError):
            prev = None
        if prev is not None and prev.returncode == 0 and prev.stdout.strip():
            psha, _, psubject = prev.stdout.strip().partition("\t")
            if psha != sha and commit_is_phase(psubject, phase):
                return ui("pc_commit").format(sha=psha, subject=psubject)
        return ui("pc_commit_previous").format(sha=sha, subject=subject)
    return ui("pc_commit").format(sha=sha, subject=subject)


# A quick-flow commit-üzenete a projekt konvenciója szerinti — a fázis jele nem várható benne.
FREE_SUBJECT_PHASES = ("quick-flow", "validate-quick-flow", "small-change")


def commit_is_phase(subject, phase):
    """A legutóbbi commit ennek a fázisnak a commitja-e: a tárgysor (a `cycle-NN:`
    előtag után) a fázis jelét önálló szóként tartalmazza (`06-implement`, `09 -`,
    `synchronize-cycle`, `suspended (report-bug)`). Commit nélküli lépésnél (pl. a
    szinkron B ága) a legutóbbi commit egy korábbi fázisé — azt nem nevezzük a
    fázis commitjának."""
    if not phase or phase in FREE_SUBJECT_PHASES:
        return True
    rest = re.sub(r"^\s*cycle-\d+(?:\.\d+)?\s*:\s*", "", subject or "", flags=re.IGNORECASE)
    return re.search(r"(?<![\w.])" + re.escape(phase) + r"(?!\w)", rest) is not None


def cycle_rel(cycle):
    p = Path(cycle)
    try:
        return p.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def param_word():
    """A skill-hívás ciklus-paraméterének szava a projekt nyelvén (`ciklus:` / `cycle:`)."""
    return "cycle" if lang() == "en" else "ciklus"


def next_roadmap_cycle(cycle_name):
    """Az első `cycle-NN` címsor a mostani UTÁN, `✅` nélkül — vagy None. Hiányzó
    roadmap → `exit 2`."""
    if not ROADMAP.is_file():
        fail(ui("pcl_no_roadmap", ROADMAP=ROADMAP))
    text = ROADMAP.read_text(encoding="utf-8")
    from cycle_ids import heading_id, ident, parse
    current = parse(cycle_name or "") or (-1,)
    # a címsort a közös illesztő olvassa: a sablon `## Cycle 02 — <cím>` alakja és a `cycle-02` is
    for line in text.splitlines():
        num = heading_id(line)
        if num is not None and num > current and "✅" not in line:
            dm = CYCLE_DIR_RE.search(line)
            return dm.group(1) if dm else ident(num)
    return None


def fv_field(text, key):
    m = re.search(r"^\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    return m.group(1).strip() if m else None


def incorporated_description(cycle):
    """A ciklus `Bedolgozva` állapotú hibaleírása (`dev-test/`, `validate/`) — vagy None."""
    word = st("fv_incorporated").lower()
    for folder in ("dev-test", "validate"):
        base = Path(cycle) / "test-report" / folder
        if not base.is_dir():
            continue
        for p in sorted(base.glob("failed-validation-*.md"), reverse=True):
            status = fv_field(p.read_text(encoding="utf-8"), "f_status") or ""
            if status.lower().startswith(word):
                return p
    return None


def drift_of(text):
    m = re.search(r"\bdrift-\d{2}\b", text or "")
    return m.group(0) if m else None


# ── a fázis-tábla: a következő lépés ──────────────────────────────────────────
def full_flow_next(c, phase):
    """(parancs, link-kulcs) egy teljes flow fázis sikeres lezárása után."""
    w = param_word()
    name = Path(c).name
    table = {
        "01": (f"/as-write-spec input: @specs/roadmap.md, {w}: {name}", "as-write-spec"),
        "02": (f"/as-write-code-plan input: @{c}/spec.md, {w}: {name}", "as-write-code-plan"),
        "03a": (f"/as-write-test-plan input: @{c}/plan.md", "as-write-test-plan"),
        "03b": (f"/as-write-tasks input: @{c}/plan.md", "as-write-tasks"),
        "04": (f"/as-analyze input: @{c}", "as-analyze"),
        "05": (f"/as-implement input: @{c}/tasks.md", "as-implement"),
        "06": (f"/as-validate input: @{c}", "as-validate"),
        "07": (f"/as-doc-sync input: @{c}", "as-doc-sync"),
        "09a": (f"/as-merge input: @{c}", "as-merge"),
        "quick-flow": (f"/as-validate-quick-flow input: @{c}", "as-validate-quick-flow"),
    }
    return table.get(phase)


def cycle_end_next(c):
    """A ciklusvég parancsa a `PR submission` mező szerint (`exit 2`, ha nincs, vagy még
    nincs eldöntve — `undecided`: a mező, a javaslat és a pótlás parancsa)."""
    from doc_parsers import is_undecided, rm_field, undecided_message
    raw = rm_field(ARGS.conventions, "PR submission")
    if is_undecided(raw):
        fail(undecided_message("review_and_merge", name="PR submission"))
    if raw.strip("`*_ ").lower() == "n/a":
        # verziókezelő nélkül a ciklusvég az `as-merge-deploy-test` `n/a` ága (verzió, roadmap
        # `✅`, záró farok); a `pr_submission()` szándékosan nem ismeri: hívói igaz/hamis jelzőt várnak
        return f"/as-merge-deploy-test input: @{c}", "as-merge-deploy-test"
    flag = pr_submission(ARGS.conventions)
    if flag is None:
        fail(ui("pcl_no_pr_submission", conventions=ARGS.conventions))
    if flag:
        return f"/as-create-pr input: @{c}", "as-create-pr"
    return f"/as-merge-deploy-test input: @{c}", "as-merge-deploy-test"


def ci_rules_based(root=Path(".")):
    """Szabály alapú központosított zárás: a `.ci/`-ben nincs belépő, a `README.md`
    `CI_AGENT="none"` sort hordoz (`install.sh --ci-agent none`) — a keret nem fut a CI-ben."""
    ci = root / ".ci"
    if (ci / "ci-run-skill.sh").is_file():
        return False
    try:
        return re.search(r'^CI_AGENT="none"$', (ci / "README.md").read_text(encoding="utf-8"), re.M) is not None
    except OSError:
        return False


def create_pr_tail(links, c):
    """A `09a` farka az `SDD mode` szerint: központosított úton a PR körét a CI viszi, a
    beolvasztás a szolgáltatónál az emberé — utána az `/as-finish-pr` zár; izolált úton a fejlesztő
    gépén az `as-merge`, és egy sor: ha a PR-t a szolgáltatónál olvasztják be, az `/as-finish-pr`."""
    from doc_parsers import bound_field_value
    mode, err = bound_field_value("sdd-mode", ARGS.conventions)
    if err:
        fail(err)
    if mode == "centralized":
        note = "pc_09a_rules" if ci_rules_based() else "pc_09a_centralized"
        return emit(links, f"/as-finish-pr input: @{c}", "as-finish-pr", note_key=note)
    cmd, key = full_flow_next(c, "09a")
    return emit(links, cmd, key, extra=commands(ui("pc_09a_isolated_alt", cycle=c)))


def setup_tail(links):
    """A `00` farka az ág szerint (`setup-branch.py`): egy ciklus ágán a beállítás a ciklus része — a
    ciklus első nyitott fázisa; egy `…project-setup…` ágon, PR-es projektben az `/as-create-pr` (a
    beállítás is PR-rel kerül a fő ágra); különben (PR nélkül a skill már beolvasztott, vagy nincs git)
    az `/as-add-cycles`."""
    branch = (_git_out(["symbolic-ref", "--quiet", "--short", "HEAD"]) or "").strip()
    m = re.search(r"cycle-(\d+(?:\.\d+)?)", branch)
    if m:
        from cycle_ids import parse
        want = parse(f"cycle-{m.group(1)}")
        dirs = sorted(d for d in Path("specs").glob("cycle-*") if d.is_dir() and parse(d.name) == want)
        if dirs:
            cmd, key = first_open_phase_next(cycle_rel(dirs[0]))
            return emit(links, cmd, key, note_key="pc_00_cycle", note_args={"branch": branch})
        return emit(links, "/as-cycle-status", "as-cycle-status", note_key="pc_00_cycle",
                    note_args={"branch": branch})
    if "project-setup" in branch and pr_submission(ARGS.conventions) and _ahead_of_main(branch):
        return emit(links, "/as-create-pr", "as-create-pr", note_key="pc_00_pr", note_args={"branch": branch})
    return emit(links, "/as-add-cycles", "as-add-cycles")


def _ahead_of_main(branch):
    """Van-e az ágon a fő ágon (helyben vagy az `origin`-on) még nem álló commit — a beállítás csak
    akkor kér PR-t; ha nem mérhető (nincs fő ág), igen."""
    try:
        text = Path(ARGS.conventions).read_text(encoding="utf-8")
    except OSError:
        text = ""
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_main_branch")) + r":\*\*[ \t]*`?([\w./-]+)", text, re.MULTILINE)
    main_b = m.group(1) if m else "main"
    refs = [r for r in (f"origin/{main_b}", main_b) if _git_out(["rev-parse", "--verify", "--quiet", r])]
    if not refs:
        return True
    count = (_git_out(["rev-list", "--count", f"{refs[0]}..{branch}"]) or "").strip()
    return not count.isdigit() or int(count) > 0


def setup_pr_tail(links):
    """A beállítás ágának PR-je (`09a` ciklus nélkül): a beolvasztás a szolgáltatónál — utána az
    `/as-finish-pr` (ciklus nélkül)."""
    return emit(links, "/as-finish-pr", "as-finish-pr", note_key="pc_09a_setup")


def _planned_numbers():
    """A roadmap tervezett, még el nem kezdett ciklusainak számai (`cycle-open.py --next --json`
    `planned`: nincs mappája, ága, se helyben, se az `origin`-on) — None, ha nem mérhető."""
    import subprocess
    try:
        r = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "cycle-open.py"), "--next", "--json"],
                           capture_output=True, text=True, timeout=60)
        return {int(e["num"]) for e in json.loads(r.stdout).get("planned", [])}
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        return None


def after_merge_next(c):
    """A beolvasztás utáni lépés: a következő, már megnyitott ciklus spec-je; egy csak tervezett
    (még meg nem nyitott) ciklust az `/as-add-cycles` nyit meg (B mód, `--planned NN`) — az ágat, a
    mappát, a `cycle-design-input.md` sablont, a forrás-pontot (`cycle_open_sources`: a Jira-issue,
    az oldalak), az `after_cycle_open` pontot és a korábbi ciklusok átadott tételeit; a spec ezeket
    nem pótolja."""
    if not c and not ROADMAP.is_file():
        return "/as-add-cycles", "as-add-cycles"
    nxt = next_roadmap_cycle(Path(c).name if c else "")
    if nxt:
        from cycle_ids import parse
        num = parse(nxt)
        planned = _planned_numbers()
        if num and planned is not None and len(num) == 1 and num[0] in planned:
            return "/as-add-cycles", "as-add-cycles"
        return f"/as-write-spec input: @specs/roadmap.md, {param_word()}: {nxt}", "as-write-spec"
    return "/as-add-cycles", "as-add-cycles"


def stop_next(c, desc_path, rerun):
    """(parancs | None, link-kulcs, megjegyzés-kulcs | None, megjegyzés-paraméterek) egy
    megállás után, a hibaleírás `Javasolt fázis` mezője szerint."""
    if not desc_path:
        fail(ui("pcl_need_failure_desc") + fld("f_fv_phase") + ui("pcl_need_failure_desc_tail"))
    p = Path(desc_path)
    if not p.is_file():
        fail(ui("pcl_desc_missing", desc_path=desc_path))
    phase = fv_field(p.read_text(encoding="utf-8"), "f_fv_phase")
    if not phase:
        fail(ui("pcl_desc_field_missing", desc_path=desc_path, v1=fld('f_fv_phase')))
    low = phase.lower().strip("`")
    rel = cycle_rel(p)
    # a döntési sorrend a közös `doc_parsers.fv_phase_kind`-é (a dev-teszt kihagyásának feltétele is ezt hívja)
    kind = fv_phase_kind(phase)
    if kind == "06":
        return f"/as-implement input: @{rel}", "as-implement", None, {}
    if kind == "08":
        return f"/as-doc-sync input: @{rel}", "as-doc-sync", None, {}
    if kind == "quick-flow":
        return f"/as-quick-flow input: @{rel}", "as-quick-flow", None, {}
    # a javasolt drift csak a mező ELEJÉN: a `nincs — … drift-01 elvetve` emberi döntés, nem javaslat
    if kind == "drift":
        return None, "failed-validation", "pc_no_command_drift", {"drift": drift_of(low), "cycle": c}
    if kind == "drift-limit":   # a drift-korlát: a spec-kérdés a felhasználóé
        return None, "failed-validation", "pc_no_command_question", {"path": rel}
    if kind == "env":
        # környezeti hiba: az elhárítása után az ellenőrzés újra
        return rerun, rerun.split()[0].lstrip("/") if rerun else "failed-validation", "pc_env", {}
    # minden más `nincs` (emberi döntés, nem javítható eset): a felhasználó dönt
    return None, "failed-validation", "pc_no_command_question", {"path": rel}


def phase_states(c):
    """A ciklus fázis-táblája a `cycle-status.py` olvasójával: (teljes flow?, [(címke, állapot)])."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("cycle_status", HERE / "cycle-status.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    is_full, phases, _ = mod.analyze_cycle(Path(c))
    by_label = {ui(k): k for k in mod._PHASE_TAGS}
    return is_full, [(by_label.get(label), state) for label, state in phases], mod.DONE


_KEY_TO_PHASE = {"ph_spec": "01", "ph_code_plan": "02", "ph_test_plan": "03a", "ph_tasks": "03b",
                 "ph_analyze": "04", "ph_implement": "05", "ph_validate": "06", "ph_doc_sync": "07"}


def first_open_phase_next(c, shown=None):
    """A ciklus első le nem zárt fázisának parancsa (a fázis-státuszokból). A fájlokat a `c`
    mappából olvassa, a parancsba a `shown` útvonal kerül (alapból maga a `c`)."""
    shown = shown or c
    is_full, phases, done = phase_states(c)
    if not is_full:
        return f"/as-quick-flow input: @{shown}", "as-quick-flow"
    for key, state in phases:
        if key in _KEY_TO_PHASE and state != done:
            return full_flow_next(shown, _KEY_TO_PHASE[key])
    return cycle_end_next(shown)


def unincorporated_bug(c):
    """Az első még be nem dolgozott hibajegy: csak a `Rögzítve` státuszú számít — a
    `Bedolgozva` és a `Lezárva — nem hiba` nem (a fázisok sem olvassák be)."""
    word = st("bugfix_recorded").lower()
    for p in sorted(Path(c).glob("bugfix-*/bug-report.md")):
        status = fv_field(p.read_text(encoding="utf-8"), "f_status") or ""
        if status.lower().startswith(word):
            return p
    return None


def spec_closed(c):
    is_full, phases, done = phase_states(c)
    first = phases[0] if phases else (None, None)
    return first[1] == done


def sync_next(c, shown=None):
    """A szinkron (`synchronize-cycle`) utáni lépés: (parancs, link-kulcs, megjegyzés | None).
    A fájlokat a `c` mappából olvassa, a parancsba a `shown` útvonal kerül — a felfüggesztett
    ciklus várható lépésénél a `c` egy ideiglenes kibontás, a `shown` a `specs/<mappa>`."""
    shown = shown or c
    bug = unincorporated_bug(c)
    is_full, _phases, _done = phase_states(c)
    if not is_full:
        if validated(c):
            return (f"/as-validate-quick-flow input: @{shown}", "as-validate-quick-flow",
                    ui("pc_sync_validated_note_qf"))
        return f"/as-quick-flow input: @{shown}", "main-ahead", None
    if bug is not None:
        return f"/as-write-spec input: @{shown}", "bugfix-route", None
    if validated(c):
        # a validált ciklus: a behozott kódot a validálás méri, az újraelemzés elmarad
        return f"/as-validate input: @{shown}", "as-validate", ui("pc_sync_validated_note")
    if (Path(c) / "analyze" / "analyze-report.md").is_file():
        return f"/as-analyze input: @{shown}", "main-ahead", None
    cmd, _key = first_open_phase_next(c, shown)
    return cmd, "main-ahead", None


# ── a hibajavító ciklus vége: a felfüggesztett ciklus folytatása ─────────────────
def _script_module(name, file):
    """Egy kötőjeles nevű keret-script modulként (a közös olvasói miatt)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _git_out(args):
    try:
        r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def _open_cycles():
    """A `cycle-open.py --list-open --json` sorai (a nyitott ciklus-ágak, `suspended`, `bugfix`, `id`)."""
    try:
        r = subprocess.run([sys.executable, str(HERE / "cycle-open.py"), "--list-open", "--json"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        return json.loads(r.stdout).get("open") or [] if r.returncode == 0 else []
    except (OSError, subprocess.SubprocessError, ValueError):
        return []


def _extract(ref, folder, tmp):
    """A `ref` ág `folder` mappája a `tmp` alá, a mappanév megtartásával (a quick-flow a névből
    ismerszik fel) — `git archive`, a munkafa érintetlen. A kibontott út, vagy None."""
    import io
    import tarfile
    try:
        r = subprocess.run(["git", "archive", "--format=tar", ref, folder], capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    with tarfile.open(fileobj=io.BytesIO(r.stdout)) as tar:
        tar.extractall(tmp, members=[m for m in tar.getmembers()
                                     if not m.name.startswith("/") and ".." not in Path(m.name).parts])
    p = Path(tmp) / folder
    return p if p.is_dir() else None


def _worktree_of(branch):
    """A másik munkafa útja, amelyben az ág ki van véve — vagy None (ebben a munkafában vagy sehol)."""
    text = _git_out(["worktree", "list", "--porcelain"]) or ""
    here = (_git_out(["rev-parse", "--show-toplevel"]) or "").strip()
    path = None
    for line in text.splitlines():
        if line.startswith("worktree "):
            path = line[len("worktree "):].strip()
        elif line.strip() == f"branch refs/heads/{branch}" and path:
            return None if here and Path(path).resolve() == Path(here).resolve() else path
    return None


def _stop_phase(c, fallback):
    """A fázis, ahol a ciklus megállt: az első le nem zárt fázis címkéje — vagy a mező tagja."""
    if c is not None:
        try:
            _full, phases, done = phase_states(c)
        except Exception:          # noqa: BLE001 — olvashatatlan mappa: a mező tagja marad
            phases, done = [], None
        for key, state in phases:
            if key and state != done:
                return ui(key)
    return fallback or "—"


def suspended_resume(c):
    """Hibajavító vagy előrevett ciklus végén a felfüggesztett ciklus folytatása: dict (a
    megnevezett ciklus, az ága, a fázisa, a parancs, a várható lépés, a munkafa, vár-e még, a
    lezárt ciklus fajtája) — vagy None (a mai farok). A felfüggesztett ciklust a hibajavító
    ciklus a `bugfix-01/bug-report.md`, az előrevett a `cycle-design-input.md` `Felfüggesztett
    ciklus` mezőjéből olvassa."""
    from cycle_ids import fmt, is_bugfix, is_priority, parse, to_id
    if not c or not (is_bugfix(Path(c).name) or is_priority(Path(c).name)):
        return None
    kind = "priority" if is_priority(Path(c).name) else "bugfix"
    report = Path(c) / ("cycle-design-input.md" if kind == "priority" else "bugfix-01/bug-report.md")
    if not report.is_file():
        return None
    value = fv_field(report.read_text(encoding="utf-8"), "f_suspended_cycle") or ""
    m = re.search(r"cycle-[\w.-]*\w", value)
    susp_id = parse(m.group(0)) if m else None
    if susp_id is None:
        return None
    tags = [t.strip(" `") for t in value.split("·")]
    field_phase = tags[2] if len(tags) > 2 else None
    own_id = parse(Path(c).name)
    mac = _script_module("main_ahead_check", "main-ahead-check.py")
    no_vcs = mac.is_no_vcs(ARGS.conventions)
    import tempfile
    tmp = tempfile.mkdtemp(prefix="alespec-resume-")
    try:
        if no_vcs:
            # verziókezelő nélkül a felfüggesztett ciklus a munkafában áll, a jelölőjével; a
            # „másik nyitott hibajavító ciklus” itt nem mérhető (nincs ág)
            folder = next((d for d in sorted(Path("specs").glob("cycle-*"))
                           if d.is_dir() and parse(d.name) == susp_id and (d / "suspended.md").is_file()), None)
            if folder is None:
                return None
            target = {"folder": folder.as_posix(), "branch": None, "remote_only": False}
            read_from, waiting = folder, None
        else:
            items = [i for i in _open_cycles() if to_id(i.get("id")) != own_id]
            susp = next((i for i in items if to_id(i.get("id")) == susp_id and i.get("suspended")), None)
            if susp is None:
                return None
            # egy másik nyitott hibajavító ciklus a felfüggesztett előtt: a felfüggesztett még vár
            before = sorted((i for i in items if i.get("bugfix") and to_id(i.get("id"))
                             and to_id(i.get("id")) < susp_id), key=lambda i: to_id(i["id"]))
            target, waiting = (before[0], susp) if before else (susp, None)
            read_from = _extract(target["ref"], target["folder"], tmp) if target.get("folder") else None
        folder = target.get("folder") or f"specs/{m.group(0)}"
        name = Path(folder).name
        cmd = f"/as-synchronize input: @{folder}"
        expected = None
        if read_from is not None:
            try:
                expected = sync_next(str(read_from), folder)[0]
            except SystemExit:
                expected = None
        phase = _stop_phase(read_from, field_phase if waiting is None else None)
        branch = target.get("branch")
        worktree = _worktree_of(branch) if branch else None
        return {"name": name, "branch": branch, "phase": phase, "command": cmd, "expected": expected,
                "worktree": worktree, "no_vcs": no_vcs, "ci": mac.in_ci(False), "kind": kind,
                "waiting": Path(waiting["folder"]).name if waiting and waiting.get("folder")
                else (fmt(susp_id) if waiting else None)}
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


def emit_resume(links, r):
    """A folytatás-farok: a figyelmeztetés, (munkafánál a `cd`, egy másik ágon állva a `git switch`),
    a `/clear` és a szinkron parancsa, a várható lépés, és — interaktív, gites futásban — a
    visszaváltás kérdése."""
    out = [commit_line(), link(links, "skills-and-agents#as-synchronize", "`/as-synchronize`")]
    sfx = "_priority" if r.get("kind") == "priority" else ""
    if r["waiting"]:
        out.append(ui("pc_resume_wait" + sfx, waiting=r["waiting"], name=r["name"], branch=r["branch"],
                      phase=r["phase"]))
    elif r["no_vcs"]:
        out.append(ui("pc_resume_warn_novcs" + sfx, name=r["name"], phase=r["phase"]))
    else:
        out.append(ui("pc_resume_warn" + sfx, name=r["name"], branch=r["branch"], phase=r["phase"]))
    if r["worktree"]:
        out += [ui("pc_resume_worktree", branch=r["branch"]), "```", f"cd {r['worktree']}", "```"]
    elif r["branch"] and not r["waiting"] and not r["ci"] and not r["no_vcs"]:
        # a fő ágon (vagy bárhol máshol) állva: a szinkron a felfüggesztett ciklus ágán fut —
        # a váltás parancsa a `/clear` előtt, hogy aki az utasítást követi, ne hagyja ki
        current = (_git_out(["symbolic-ref", "--short", "-q", "HEAD"]) or "").strip() \
            or (_git_out(["rev-parse", "--short", "HEAD"]) or "").strip() or "HEAD"
        if current != r["branch"]:
            out += [ui("pc_resume_switch", current=current), "```", f"git switch {r['branch']}", "```"]
    out += [effort_line(r["command"]) or ui("pc_clear"), "```", r["command"], "```"]
    if r["expected"]:
        out.append(ui("pc_resume_expected", command=r["expected"]))
    if r["branch"] and not r["worktree"] and not r["ci"] and not r["no_vcs"]:
        out.append(ui("pc_resume_question", branch=r["branch"]))
    print(commands("\n".join(out)))
    return 0


# ── a kimenet ──────────────────────────────────────────────────────────────────
def effort_line(command):
    """Copilot-telepítésben az újraindítás sora, ha a következő skill effortja eltér a lezárt
    fázisétól; különben None (a `/clear` sor marad)."""
    try:
        data = json.loads(EFFORT_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    table = data.get("phase_effort") or {}
    default = table.get("default") or "medium"
    model = (data.get("session") or {}).get("model")
    if not model or not command or ARGS is None:
        return None
    closed = table.get(PHASE_SKILL.get(ARGS.phase, ""), default)
    nxt = table.get(command.split()[0].lstrip("/$"), default)
    return None if nxt == closed else ui("pc_restart_effort", model=model, effort=nxt)


def validated(cycle):
    """A ciklus túl van a validáláson: a `test-report/validate/` utolsó lezárt köre zöld teljes kör, vagy
    zöld segédkód-kör (termék-változás nélküli ciklusban)."""
    import round_report as rr
    try:
        text = rr.report_path(cycle, "validate").read_text(encoding="utf-8")
    except OSError:
        text = ""
    closed = rr.closed_rounds(text) if text else []
    if not closed:
        # a stop before the first round, closed with the User's yes (training installation only)
        import training_banner
        rec = training_banner.training_accepted(cycle, "validate")
        return bool(rec and rec.get("stopped"))
    if closed[-1]["type"] in ("full", "support") and "pass" in closed[-1]["result"]:
        return True
    # training installation: the round limit's acceptance (or a stopped validation closed with the
    # User's yes) lets the cycle go on with the open items — the common reader decides
    import training_banner
    return bool(training_banner.training_accepted(cycle, "validate"))


def emit(links, command, link_key, note_key=None, note_args=None, extra=None, reminder=None):
    out = [commit_line()]
    label = f"`{command.split()[0]}`" if command else link_key
    key = (f"skills-and-agents#{link_key}" if link_key and link_key.startswith("as-")
           else {"failed-validation": "self-healing-loops#failed-validation",
                 "bugfix-route": "full-flow#bugfix-route",
                 "main-ahead": "full-flow#main-ahead"}.get(link_key, link_key))
    out.append(link(links, key, label))
    if command:
        if note_key:
            out.append(ui(note_key).format(**(note_args or {})))
        out.append(effort_line(command) or ui("pc_clear"))
        out.append("```")
        out.append(command)
        out.append("```")
        if extra:
            out.append(extra)
    else:
        out.append(ui(note_key).format(**(note_args or {})))
    if reminder:
        out.append(reminder)
    print(commands("\n".join(out)))
    return 0


def small_change_tail(links):
    """Az apró út farka: a commit sora, a leírás linkje, és PR nélkül a beolvasztás ténye,
    PR-rel a push és a PR-nyitás parancsa. Következő skill-parancs és `/clear` nincs."""
    out = [commit_line(), link(links, "skills-and-agents#as-small-change", "`/as-small-change`")]
    try:
        r = subprocess.run(["git", "symbolic-ref", "--quiet", "--short", "HEAD"],
                           capture_output=True, text=True, timeout=30)
        branch = r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        branch = ""
    if pr_submission(ARGS.conventions):
        out += [ui("pc_small_change_pr", branch=branch), "```", f"git push -u origin {branch}", "```"]
    else:
        out.append(ui("pc_small_change_merged", branch=branch))
    print(commands("\n".join(out)))
    return 0


def main():
    global ARGS
    ap = argparse.ArgumentParser(description=doc(__doc__.split("\n")[0], "pcl_doc"))
    ap.add_argument("--phase", required=True,
                    choices=["00", "01", "02", "03a", "03b", "04", "05", "06", "07", "08", "09", "09a",
                             "09b", "09c", "quick-flow", "validate-quick-flow", "report-bug",
                             "synchronize-cycle", "small-change", "add-cycle-before-current"])
    ap.add_argument("--result", required=True, choices=["pass", "stop"])
    ap.add_argument("--cycle", default=None)
    ap.add_argument("--failure-description", default=None)
    ap.add_argument("--conventions", default="conventions.md")
    ARGS = ap.parse_args()
    if ARGS.phase not in ("00", "small-change", "09a", "09c") and not ARGS.cycle:
        fail(ui("pcl_cycle_required"))
    c = cycle_rel(ARGS.cycle) if ARGS.cycle else None
    if c and not Path(c).is_dir() and ARGS.phase != "01":
        fail(ui("pcl_no_cycle_dir", cycle=ARGS.cycle))
    links = load_links()
    ph, res = ARGS.phase, ARGS.result

    if res == "stop":
        rerun = {"07": f"/as-validate input: @{c}", "validate-quick-flow": f"/as-validate-quick-flow input: @{c}",
                 "09": f"/as-merge-deploy-test input: @{c}", "09b": f"/as-merge input: @{c}"}.get(ph)
        if rerun is None:
            fail(ui("pcl_no_stop", ph=ph))
        cmd, key, note, args = stop_next(c, ARGS.failure_description, rerun)
        # Egy megállás (hibaleírás, kimerült hurok, drift-javaslat) a keret elakadása is
        # lehet: egy sor emlékeztet a hibajelentés parancsára. A sikeres záráson nincs.
        return emit(links, cmd, key, note, args, reminder=ui("pc_alespec_issue"))

    if ph == "00":
        return setup_tail(links)
    if ph == "09a" and not c:
        return setup_pr_tail(links)
    if ph == "09c" and not c:
        cmd, key = after_merge_next(None)
        return emit(links, cmd, key)
    if ph == "small-change":
        return small_change_tail(links)
    if ph == "06":
        desc = incorporated_description(c)
        cmd, key = full_flow_next(c, "06")
        if desc is not None:
            cmd = f"/as-validate input: @{cycle_rel(desc)}"
            return emit(links, cmd, key, extra=ui("pc_revalidation_note"))
        return emit(links, cmd, key)
    if ph in ("08", "validate-quick-flow"):
        cmd, key = cycle_end_next(c)
        return emit(links, cmd, key)
    if ph == "09a":
        return create_pr_tail(links, c)
    if ph in ("09", "09b", "09c"):
        resume = suspended_resume(c)
        if resume is not None:
            return emit_resume(links, resume)
        cmd, key = after_merge_next(c)
        return emit(links, cmd, key)
    if ph == "report-bug":
        # a futó ciklusban: az olvasó fázis (a spec) lezárt → újrajárás a szinkronnal;
        # különben (és egy új hibajavító ciklusban) a ciklus első nyitott fázisa
        if unincorporated_bug(c) is not None and spec_closed(c):
            return emit(links, f"/as-synchronize input: @{c}", "as-synchronize")
        cmd, key = first_open_phase_next(c)
        if cmd.startswith("/as-quick-flow") and unincorporated_bug(c) is not None:
            cmd = f"/as-quick-flow input: @{cycle_rel(unincorporated_bug(c))}"
        from cycle_ids import is_bugfix
        if is_bugfix(Path(c).name):
            # egy új hibajavító ciklus első lépése: a hibajavító út leírása
            return emit(links, cmd, "bugfix-route")
        return emit(links, cmd, key)
    if ph == "synchronize-cycle":
        cmd, key, extra = sync_next(c)
        return emit(links, cmd, key, extra=extra)
    if ph == "add-cycle-before-current":
        # az előrevett ciklus első lépése: teljes flow → a spec; quick-flow → a bemenet fájljával
        cmd, key = first_open_phase_next(c)
        if cmd.startswith("/as-quick-flow"):
            cmd = f"/as-quick-flow input: @{c}/cycle-design-input.md"
        return emit(links, cmd, key)
    nxt = full_flow_next(c, ph)
    if nxt is None:
        fail(ui("pcl_no_next", ph=ph))
    return emit(links, *nxt)


ARGS = None

if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    sys.exit(main())
