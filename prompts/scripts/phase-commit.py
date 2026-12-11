#!/usr/bin/env python3
"""A fázis zárása egy hívásban: írási határ → felsorolások → titok-védelem → `cycle-status.md` →
stage és commit a fázis pontos üzenetével → önellenőrzés → a záró üzenet farka.

Miért kell: a fázis-záró commitot a modell öt lépésben, leírásból végezte, és tíz skill
saját, kézi commit-blokkot hordozott — más-más `git add` listával. Egy elfelejtett
`git add`, egy saját megfogalmazású commit-üzenet (amelyre a későbbi fázisok nem
találnak rá), vagy egy hiányzó script miatt csendben kimaradt lépés csak később derült
ki. A script egy helyen tudja, fázisonként mit kell commitolni, és mindig ugyanazt a
sorrendet futtatja.

Használat:

  phase-commit.py --phase <fázis> --cycle specs/<ciklus> [--keep <fájl>]… [--add <fájl>]…
                  [--message <üzenet>] [--result pass|stop] [--failure-description <út>]
                  [--rerun] [--bugfix XX] [--no-close] [--conventions conventions.md]

  --phase   a fázistábla egy sora (lent); a skill csak ezt adja meg, és `--add`-dal azt,
            amit csak ő tud (egy új fájl neve). `git add .` nincs.
  --keep    a felhasználó saját fájlja a ciklus mappáján kívül (az írási határ így nem
            állít meg rajta, és a commit sem viszi).
  --message a commit üzenete, ahol a tábla ezt kéri (a `06` záró commitja, a quick-flow
            commitjai a `conventions.md` commit-formátumával, a `report-bug` felfüggesztés
            előtti commitja).
  --result / --failure-description  a `phase-close.py`-nak továbbadva (megállásnál `stop`).
  --no-close  a záró üzenet farka nélkül (egy hurok feladó ága, ahol a fázis a felhasználót
              kérdezi, nem a következő fázisra küld).

Sorrend:
  1. No-VCS projekt: nincs commit, csak a záró üzenet farka (`phase-close.py`).
  2. `write-scope-check.py`, ahol a tábla kéri — `OUTSIDE` → `exit 1`, commit nélkül, a
     fájllistával: kérdezd meg a felhasználót fájlonként (az övé → `--keep <fájl>`; az
     ágensé → visszaállítás a kiírt `Alap:` commitra), és hívd újra.
  2/a. Idegen, nem követett út a `specs/` alatt (minden ciklusos fázisnál, ahol az írási határ
     nem fut — ott az írási határ fogja meg): az aktuális ciklus mappáján kívüli, nem követett,
     nem gitignore-olt út, amely a fázis stage-listájában sincs (a `--add` útjaival — a `01`
     `specs/roadmap.md`-je, a `08` `specs/test-conventions.md`-je a fázis saját fájlja) →
     `exit 1`, commit nélkül, az utak listájával (mappánként összevonva): egy tesztfutás
     terméke → törlés és a teszt javítása (ideiglenes mappába írjon); szándékos fájl →
     `--keep <út>` (a felhasználó jóváhagyásával).
  2/b. `list-format-check.py` a ciklus mappájának commitolatlan `.md` fájljain, csak a
     hozzáadott sorokon (`git diff -U0 HEAD`; az új fájl egészében; a generált
     `cycle-status.md` nélkül) — egy sorba írt felsorolás → `exit 1`, commit nélkül, a
     jelölt sorokkal: bontsd őket egymás alatti listává, és hívd újra. A régi sorok (egy
     korábbi commit szövege, a riportok append-only része) nem állítanak meg.
  3. `secrets-check.py` — `exit 1` → `exit 1`, commit nélkül (a követett titokfájl kivétele
     a követésből: `git rm --cached <fájl>`). A `report-bug-fix` / `report-bug-new` fázisnál a
     hibaanyag mappáját (`bugfix-XX/`, illetve az új ciklus `bugfix-01/`-ét) `--paths`-szal
     adja át: ott a titoknak látszó literál is megállít. A script `stdout`-ja és `stderr`-je
     (az ok és a teendő) is kiíródik.
  4. `cycle-status.py <ciklus> --write`.
  4/b. Gyakorló telepítésben (`alespec-install.json`: `"training_mode": true`) a stage-elendő,
     hatókörbeli Markdown-fájlok (`specs/cycle-*/**/*.md`, `specs/roadmap.md`, `conventions.md`)
     elejére a gyakorló figyelmeztetés kerül (`training_banner.py`, idempotens) — a 2. és a
     2/b. lépés így a blokk nélküli változást méri. Nem gyakorló telepítésben nem ír semmit.
  5. Stage a tábla szerint, commit a pontos üzenettel, önellenőrzés (`git log -1`, a
     stage-elt utak tiszták; eltérésnél `exit 1`). A `07` és a `validate-quick-flow` sikeres
     lezárásánál (`--result pass`) a stage után, a commit előtt a stage-elt fa kódját a
     `--folder` utolsó zöld teljes körének validált kódjával veti össze (`pr-round.py`
     `compare_round`, a kör ideiglenes fájából; ujjlenyomat nélküli körnél nincs összevetés).
     Eltérésnél `exit 1`, commit nélkül — az index a hívás előtti állapotába áll vissza (a
     stage előtt készült másolatából), a munkafa érintetlen —, és a fájlok osztályonként, a
     teendővel: a validált kódban lévő, nem követett, a commit által nem vitt fájl (a kód
     része → `--add <fájl>`; egy tesztfutás terméke → `.gitignore`-sor és `--add .gitignore`,
     újravalidálás nélkül), illetve a zöld kör óta változott vagy azóta bekerült fájl (új
     validálási kör kell).
  6. A `phase-close.py` kimenete változatlanul, a stdout végén, ahol a tábla kéri.

A CI-ben (`AS_CI_RUN=1`, a `ci-run-skill.sh` adja) a commit üzenetének végére ` [skip ci]`
kerül (ha még nincs benne), és az önellenőrzés az így képzett üzenetet veti össze: a CI
feltolt fej-commitja így nem indít új PR-kört.

Fázistábla (`cycle-NN: <tag>`, ha nincs `--message`):
  01                 01-cycles            specs/roadmap.md + <ciklus>/cycle-design-input.md
                                          + <ciklus>/plugins/ (a `cycle_open_sources` és az
                                          `after_cycle_open` mappája) + <ciklus>/cycle-sources.md
  01-repair          01-cycles            specs/roadmap.md (+ <ciklus>/plugins/ és
                                          <ciklus>/cycle-sources.md, `--cycle`-lal)
  02                 02-spec              a mappa (+ specs/roadmap.md, ha a spec `TMP-NN` sort
                                          deklarál) · írási határ
  03a / 03b / 04     03a-code-plan / 03b-test-plan / 04-tasks   a mappa · írási határ
  05                 05-analyze           a mappa
  06                 --message            tasks.md, cycle-status.md, ale-spec.version,
                                          test-report/implement/, plugins/ (a pontok mappái)
  07                 07-validate          a mappa + a módosított követett fájlok + --add
  08                 08-doc-sync          előtte `alespec-version --stamp`; a mappa,
                                          docs-generated/, a módosított README-k,
                                          specs/test-conventions.md (`--rerun` → „(újrafuttatás)”)
  manual-test-plan   manual-test-plan     hurok-marker mellett csak a manual-test-plan.md,
                                          különben a mappa · záró üzenet nélkül
  quick-flow-1 / -2  --message            a mappa · írási határ · záró üzenet nélkül; a
                                          `quick-flow-1` a fázishatár (PE1) őre is: megáll,
                                          ha a mappában `tasks.md` áll, amely az alap commitban
                                          (HEAD) nincs, és az alapban a `spec-plan.md` még nem
                                          `ready_for_tasks` (az első jóváhagyás) — a 2. és a
                                          3. fázisból való visszalépés átmegy
  quick-flow-impl    --message            előtte `alespec-version --stamp`; a mappa + a
                                          módosított követett fájlok + --add
  validate-quick-flow --message           előtte `alespec-version --stamp`; ugyanígy
  synchronize-cycle  synchronize-cycle    a `suspended.md` törlése (a script törli és stage-eli)
  report-bug-presuspend --message         a futó ciklus mappája + minden követett változás (a kód;
                                          új fájl: `--add`) · záró üzenet nélkül
  report-bug-suspend suspended (report-bug)  csak a suspended.md · záró üzenet nélkül
  report-bug-fix     report-bug XX        csak a bugfix-XX/ (`--bugfix XX`, vagy az egyetlen
                                          változott bugfix-mappa)
  report-bug-new     report-bug           az új mappa + specs/roadmap.md
  external-review-start  <fázis>-review-start  a külső review levétele a CIKLUS ágán (az
                                          `external-review-check.py start` hívja; `--review-of`
                                          kötelező): a mappa és a változott roadmap minden
                                          függő változása, a tárgy dokumentuma (`spec.md` /
                                          `plan.md`) viszont `git rm --cached` — a munkafában
                                          marad, a review-ág rakja vissza; a commit üres is
                                          lehet (a levétel jele) · a fázis írási határa · záró
                                          üzenet nélkül; megáll, ha a `HEAD` review-ág
  external-review    <fázis>-review [(PR #N)]  a spec / terv külső review-jának commitja a
                                          review-ágon (`--review-of 02|03b`, kötelező;
                                          `--pr N` → ` (PR #N)`): CSAK a tárgy dokumentuma, a
                                          fázis eredményfájlja (`<spec|plan>-pr-result-<N>.md`),
                                          a tárgy review-pontjainak mappája
                                          (`plugins/spec_review/` · `plugins/plan_code_review/`,
                                          `plugins/plan_test_review/`) és a generált
                                          `cycle-status.md` / `ale-spec.version`; más változás a
                                          ciklus mappájában vagy a roadmapon → `exit 1`, commit
                                          nélkül, a fájlokkal (review alatt csak a dokumentum
                                          változhat) · a fázis írási határa · záró üzenet
                                          nélkül; megáll, ha a `HEAD` nem
                                          `<a ciklus ága>--review-<fázis>`
  external-review-reject  <fázis>-review-rejected [(PR #N)]  az elutasított review piszkozata és
                                          eredményfájlja a CIKLUS ágán (`--review-of`, `--pr`;
                                          az `external-review-check.py reject` után)
  add-cycle-before-current  add-cycle-before-current  az előrevett ciklus mappája + specs/roadmap.md
                                          + specs/renumber-log.md (a `cycle-renumber.py` után)
  small-change       --message            ciklusmappa nélkül (`--cycle` nem kell): a munkafa
                                          minden változása (a `test-runs/` nélkül), a
                                          `version-bump.py --small-change` CHANGED sorai is;
                                          a commit után `PR submission: no` mellett
                                          fast-forward a fő branch-re (`git merge --ff-only`;
                                          ha nem lehet, megáll, és nem olvaszt) és az ág
                                          törlése; PR-rel az ág marad; push nincs
  abandon            --message            egy ciklus elvetése (`cycle-open.py --abandon` után,
                                          a FŐ ágon állva, `--cycle` nem kell): rövid ág a fő
                                          ágról (`abandon-cycle-NN`), csak a specs/roadmap.md
                                          commitja (`chore: cycle-NN elvetve — <ok>`), majd az
                                          apró út mintájára `PR submission: no` mellett
                                          `--ff-only` a fő ágra és az ág törlése; PR-rel az ág
                                          marad, a push parancsát kiírja

A `02` / `03b` záró commitja előtt (a `02` `Kapu`-bélyegének őre előtt) a külső review
kapuja: `external-review-check.py can-close --phase <fázis>` — a fázis eredményfájlja
(`spec-pr-result-<N>.md` / `plan-pr-result-<N>.md`) mellett csak elfogadott review-val (a
ciklus ágán, a beolvasztó commit a `HEAD` alatt, nyitott tétel nélkül) megy tovább; `exit 1` commit nélkül, az okkal és a paranccsal; a
szolgáltató hibája `exit 2`. Kivonat-fájl nélkül a mai út, szolgáltató-hívás nélkül.

Kilépő kódok: 0 = commitolva (vagy No-VCS) · 1 = megállás commit nélkül (`OUTSIDE`, titok,
fő ágon áll, az önellenőrzés eltérése, bukott git-lépés) — a kimenet a javasolt lépéssel és
a paranccsal · 2 = használati hiba vagy hiányzó keret-script (a javaslat: újratelepítés,
`/as-version --verify`)
"""
import argparse
import os
import re
import shutil
import subprocess
import tempfile
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import doc, fld, sec, st, ui  # noqa: E402
from cycle_ids import fmt, parse  # noqa: E402

HERE = Path(__file__).resolve().parent
PY = sys.executable or "python3"

# fázis → (tag | None = --message kötelező, írási határ, stage-szabály, phase-close fázis | None,
#          verzió-bélyeg fázisneve | None)
PHASES = {
    "01": ("01-cycles", False, "roadmap+design", "01", None),
    "01-repair": ("01-cycles", False, "roadmap", "01", None),
    "02": ("02-spec", True, "cycle+tmp", "02", None),
    "03a": ("03a-code-plan", True, "cycle", "03a", None),
    "03b": ("03b-test-plan", True, "cycle", "03b", None),
    "04": ("04-tasks", True, "cycle", "04", None),
    "05": ("05-analyze", False, "cycle", "05", None),
    "06": (None, False, "implement", "06", None),
    "07": ("07-validate", False, "cycle+tracked", "07", None),
    "08": ("08-doc-sync", False, "doc-sync", "08", "08-doc-sync"),
    "manual-test-plan": ("manual-test-plan", False, "manual-test-plan", None, None),
    "quick-flow-1": (None, True, "cycle", None, None),
    "quick-flow-2": (None, True, "cycle", None, None),
    "quick-flow-impl": (None, False, "cycle+tracked", "quick-flow", "quick-flow-implement"),
    "validate-quick-flow": (None, False, "cycle+tracked", "validate-quick-flow", "validate-quick-flow"),
    "synchronize-cycle": ("synchronize-cycle", False, "suspended-removed", "synchronize-cycle", None),
    # the running cycle's work before the suspension: the folder AND every tracked change (the code of a
    # cycle in 06–09) — the branch switch that follows needs a clean tree; a new file goes with `--add`
    "report-bug-presuspend": (None, False, "cycle+tracked", None, None),
    "report-bug-suspend": ("suspended (report-bug)", False, "suspended", None, None),
    "report-bug-fix": ("report-bug {bugfix}", False, "bugfix", "report-bug", None),
    "report-bug-new": ("report-bug", False, "cycle+roadmap", "report-bug", None),
    # the removal of the reviewed document from the cycle branch (`external-review-check.py start`): the PR's
    # three-way diff then shows the whole document, as a new file
    "external-review-start": ("{review}-review-start", True, "review-start", None, None),
    # on the review branch only the document and the files that belong to it, written by machine
    "external-review": ("{review}-review{pr}", True, "review", None, None),
    # the rejected review's draft and result file, back on the cycle branch (`external-review-check.py reject`)
    "external-review-reject": ("{review}-review-rejected{pr}", True, "cycle", None, None),
    "add-cycle-before-current": ("add-cycle-before-current", False, "cycle+roadmap+log",
                                 "add-cycle-before-current", None),
    "small-change": (None, False, "small-change", "small-change", None),
    "abandon": (None, False, "roadmap", None, None),
}
NO_CYCLE_PHASES = ("01-repair", "small-change", "abandon")
NEEDED_SCRIPTS = ("write-scope-check.py", "list-format-check.py", "secrets-check.py",
                  "cycle-status.py", "phase-close.py", "alespec-version.py")
LOOP_MARKERS = ("[analyze-loop]", "[validate-loop]")
# A validálás sikeres lezárása csak zöld záró kapuval commitolható: a kapu a kör bizonyítékait
# méri (a `run-tests.py` `results.json`-ja, a review, a DoD, a számláló) — egy kézzel írt riport
# és kézzel `Kész`-re állított státusz különben fázis-commitot kapna.
CLOSE_GATE_PHASES = ("07", "validate-quick-flow")
# A tervezési fázisok, amelyekre külső review (PR / MR) kérhető: a záró commitjuk előtt az
# `external-review-check.py can-close` dönt (a fázis eredményfájlja nélkül nem hív szolgáltatót).
REVIEW_PHASES = ("02", "03b")
# The phases with the `cycle` stage rule that may write the roadmap (closing their cycle's input items,
# appending items for later cycles): a changed `specs/roadmap.md` is staged with them.
ROADMAP_WRITERS = ("03a", "03b", "04", "05", "external-review-start", "external-review-reject", "quick-flow-1",
                   "quick-flow-2")
# The external review's phases (`--review-of` required) and what may change on the review branch: the subject's
# document, the phase's result file, the subject's review points' folders and the two generated files.
REVIEW_COMMIT_PHASES = ("external-review-start", "external-review", "external-review-reject")
REVIEW_DOC = {"02": "spec.md", "03b": "plan.md"}
REVIEW_SUBJECT = {"02": "spec", "03b": "plan"}
REVIEW_POINT_DIRS = {"02": ("plugins/spec_review/",), "03b": ("plugins/plan_code_review/", "plugins/plan_test_review/")}
GENERATED = ("cycle-status.md", "ale-spec.version")


def review_allowed(rel, phase):
    """Whether a path relative to the cycle folder may change on the review branch of `phase`."""
    if rel == REVIEW_DOC[phase] or rel in GENERATED:
        return True
    if re.fullmatch(re.escape(REVIEW_SUBJECT[phase]) + r"-pr-result-\d+\.md", rel):
        return True
    return any(rel.startswith(d) for d in REVIEW_POINT_DIRS[phase])


def review_stray(root, cycle, phase):
    """The changed paths of the working tree in the cycle folder and the roadmap that may not change on the
    review branch (`external-review`)."""
    own = cycle.as_posix().rstrip("/") + "/"
    out_ = []
    for p in changed_paths(root):
        if p == "specs/roadmap.md":
            out_.append(p)
        elif p.startswith(own) and not review_allowed(p[len(own):], phase):
            out_.append(p)
    return sorted(set(out_))


def git(args, cwd=None):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        return subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", env=env)
    except FileNotFoundError:
        return None


def out(args, cwd=None):
    r = git(args, cwd)
    return r.stdout if r is not None and r.returncode == 0 else None


def run_script(name, *argv, cwd=None):
    return subprocess.run([PY, str(HERE / name), *argv], cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def say(text, err=False):
    print(text, file=sys.stderr if err else sys.stdout)


def stop(code, text):
    say(text, err=True)
    return code


def conv_field(conventions, key):
    try:
        text = Path(conventions).read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    return m.group(1).strip() if m else None


def is_no_vcs(conventions):
    value = conv_field(conventions, "f_vcs")
    if not value:
        return False
    value = value.strip("_*`\"„” ").lower()
    return value.startswith("nincs") or value.startswith("no ") or value == "no"


def _agc():
    """Az `analyze-gate-check.py` modulja — vagy None, ha nem tölthető be (a mérő hiánya nem akasztja meg a
    commitot)."""
    import importlib.util
    path = HERE / "analyze-gate-check.py"
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("analyze_gate_check_pcm", path)
    agc = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(agc)
    except Exception:  # noqa: BLE001
        return None
    return agc


def cycle_open_sources_problems(root, cycle_dir):
    """Az SRC1 mérése a `01` roadmap-blokkján (a `cycle_open_sources` pont nyoma, a blokk mezője) — ugyanaz a
    szabály, amelyet a `02` kapuja (`analyze-gate-check.py --temp-only`) mér; élő próbán a hiányzó mező csak a
    `02`-ben derült ki, ahol a skill a `01` fájljához már nem nyúlhat. → a hibák szövege."""
    agc = _agc()
    roadmap = root / "specs" / "roadmap.md"
    if agc is None or not roadmap.is_file():
        return []
    block = agc.roadmap_cycle_block(cycle_dir, roadmap.read_text(encoding="utf-8"))
    if block is None:
        return []
    return [ui(key, **params) for key, params in
            agc.source_trace_problems(cycle_dir, "cycle_open_sources", "roadmap.md", block, field=True)]


def implement_sources_problems(cycle_dir):
    """Az SRC1 mérése a `06` naplóján (`analyze-gate-check.py` `source_point_runs` /
    `source_trace_problems` — egy szabály a `06` lezárásának és a `07` belépőjének) → a hibák
    szövege; üres lista, ha rendben van, vagy a mérő nem tölthető be."""
    agc = _agc()
    if agc is None:
        return []
    rel = "test-report/implement/check-log.md"
    runs = agc.source_point_runs(cycle_dir, "implement_sources")
    if not runs:
        return []
    log = cycle_dir / rel
    if not log.is_file():
        return [ui("ag_src1_missing", doc=rel, point="implement_sources", section=sec("implement_sources"),
                   names=", ".join(f"`{n}`" for n in runs))]
    return [ui(key, **params) for key, params in
            agc.source_trace_problems(cycle_dir, "implement_sources", rel, log.read_text(encoding="utf-8"))]


def main_branch(conventions):
    value = conv_field(conventions, "f_main_branch")
    m = re.match(r"[\w./-]+", (value or "").strip("`").strip())
    return m.group(0) if m else "main"


def phase_close(args, close_phase):
    argv = ["--phase", close_phase, "--result", args.result, "--conventions", args.conventions]
    if args.cycle:
        argv += ["--cycle", args.cycle]
    if args.failure_description:
        argv += ["--failure-description", args.failure_description]
    r = run_script("phase-close.py", *argv)
    if r.stdout:
        sys.stdout.write(r.stdout if r.stdout.endswith("\n") else r.stdout + "\n")
    if r.returncode != 0:
        say(r.stderr.strip(), err=True)
    return r.returncode


def head_status(root, rel):
    """A fájl státusza az alap commitban (HEAD) — kisbetűs szöveg, vagy None."""
    text = out(["show", f"HEAD:{rel}"], root)
    if text is None:
        return None
    m = re.search(r"\*\*" + re.escape(fld("f_status")) + r":\*\*[ \t]*(.+)",
                  "\n".join(text.splitlines()[:25]))
    return re.sub(r"\[[^\]]*\]", "", m.group(1)).replace("`", "").strip().lower() if m else ""


def spec_gate_stamp_missing(spec):
    """A `Tervezésre kész` spec `Kapu` sorának értéke, ha nem hordozza a `--paths-only` és a
    `--temp-only` `PASS` bélyegét; különben (más státusz, nincs spec) üres szöveg."""
    if not spec.is_file():
        return ""
    text = spec.read_text(encoding="utf-8")
    m = re.search(r"\*\*" + re.escape(fld("f_status")) + r":\*\*[ \t]*(.+)", "\n".join(text.splitlines()[:25]))
    status = re.sub(r"\[[^\]]*\]", "", m.group(1)).replace("`", "").strip().lower() if m else ""
    if not status.startswith(st("ready_for_plan").lower()):
        return ""
    g = re.search(r"^\*\*" + re.escape(fld("f_gate")) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    value = g.group(1).strip() if g else ""
    if "--paths-only" in value and "--temp-only" in value and "PASS" in value:
        return ""
    return value or "—"


def pe1_violation(root, cycle):
    """A quick-flow 1. fázisának őre: a `tasks.md` az első jóváhagyás előtt keletkezett —
    a mappában áll (a lemezen vagy az indexben), az alap commitban nincs, és az alapban a
    `spec-plan.md` (régi ciklusban `spec.md`) még nem `ready_for_tasks`."""
    tasks = f"{cycle.as_posix()}/tasks.md"
    if not ((root / tasks).exists() or (out(["ls-files", "--", tasks], root) or "").strip()):
        return None
    if git(["cat-file", "-e", f"HEAD:{tasks}"], root).returncode == 0:
        return None            # visszalépés a 3. fázisból: a tasks.md már commitolva
    for name in ("spec-plan.md", "spec.md"):
        status = head_status(root, f"{cycle.as_posix()}/{name}")
        if status is not None:
            return None if status.startswith(st("ready_for_tasks").lower()) else tasks
    return tasks


def changed_paths(root):
    """A munkafa változott és új (nem ignorált) útjai."""
    text = out(["status", "--porcelain", "--untracked-files=all"], root) or ""
    return [line[3:].split(" -> ")[-1].strip('"') for line in text.splitlines() if line.strip()]


def removed_doc_ranges(root, path):
    """An untracked file that the external review's removal took off the branch (`cycle-NN: <phase>-review-start`,
    the last commit that deleted it): the lines added since its version before the removal — [(from, to)] —; on the
    review branch and after the rejection the document is new to git, but its old lines were measured when they
    were written. None = the whole file (any other untracked file)."""
    sha = (out(["log", "-1", "--format=%H %s", "--diff-filter=D", "--", path], root) or "").strip()
    if not sha or not re.match(r"^\S+ cycle-\d+(?:\.\d+)?: (02|03b)-review-start\b", sha):
        return None
    old = out(["show", f"{sha.split()[0]}^:{path}"], root)
    if old is None:
        return None
    import difflib
    new = (root / path).read_text(encoding="utf-8").splitlines()
    ranges = []
    for tag, _i1, _i2, j1, j2 in difflib.SequenceMatcher(None, old.splitlines(), new, autojunk=False).get_opcodes():
        if tag in ("replace", "insert") and j2 > j1:
            ranges.append((j1 + 1, j2))
    return ranges


def added_md_lines(root, cycle):
    """A ciklus mappájának commitolatlan `.md` fájljai és a hozzáadott soraik:
    {út: [(tól, ig)] | None} — `None` = az egész fájl (új, még nem követett fájl). A generált
    `cycle-status.md` nem számít."""
    text = out(["status", "--porcelain", "-z", "--untracked-files=all", "--", cycle.as_posix()],
               root) or ""
    entries, result = text.split("\0"), {}
    i = 0
    while i < len(entries):
        entry = entries[i]
        i += 1
        if len(entry) < 4:
            continue
        code, path = entry[:2], entry[3:]
        if code[0] in "RC":
            i += 1                      # a rename eredeti útja
        if (not path.endswith(".md") or Path(path).name == "cycle-status.md"
                or not (root / path).is_file()):
            continue
        if code == "??":
            ranges = removed_doc_ranges(root, path)
            if ranges is None or ranges:
                result[path] = ranges
            continue
        diff = out(["diff", "-U0", "HEAD", "--", path], root)
        if diff is None:
            result[path] = None
            continue
        ranges = []
        for m in re.finditer(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", diff, re.MULTILINE):
            start, count = int(m.group(1)), int(m.group(2) or 1)
            if count:
                ranges.append((start, start + count - 1))
        if ranges:
            result[path] = ranges
    return result


def stage_list(args, rule, cycle, root):
    """(git add útvonalak, `git add -u` kell-e) a tábla szabálya szerint."""
    c = cycle.as_posix()
    paths, tracked = [], False
    # a ciklus forrásfájlja (`cycle-sources.md`, az `01` írja a Jira-bemenetből és a megadott
    # oldalakból) — csak ha áll
    sources = [f"{c}/cycle-sources.md"] if (root / c / "cycle-sources.md").is_file() else []
    if rule == "roadmap+design":
        paths = ["specs/roadmap.md", f"{c}/cycle-design-input.md", f"{c}/plugins"] + sources
    elif rule == "roadmap":
        # a `01-repair` (a C ág) az `after_cycle_open` és a `cycle_open_sources` pont mappáját és a
        # `cycle-sources.md`-t is viszi
        paths = ["specs/roadmap.md"] + ([f"{c}/plugins"] + sources if args.cycle and args.phase == "01-repair" else [])
    elif rule == "cycle":
        paths = [c]
        # a planning phase (and its external review's draft) closes the roadmap's input items of its cycle
        # (`→ incorporated`) and appends items for later cycles: a changed roadmap goes with the phase
        # (adam-demo: the review's draft commit left it behind, uncommitted)
        if args.phase in ROADMAP_WRITERS and "specs/roadmap.md" in changed_paths(root):
            paths.append("specs/roadmap.md")
    elif rule == "review-start":
        paths = [c]
        if "specs/roadmap.md" in changed_paths(root):
            paths.append("specs/roadmap.md")
    elif rule == "review":
        own = c.rstrip("/") + "/"
        paths = [f"{c}/{REVIEW_DOC[args.review_of]}"] + [
            p for p in changed_paths(root) if p.startswith(own) and review_allowed(p[len(own):], args.review_of)]
    elif rule == "cycle+tmp":
        paths = [c]
        spec = root / c / "spec.md"
        if (spec.is_file() and re.search(r"\bTMP-\d{2}\b", spec.read_text(encoding="utf-8"))) \
                or "specs/roadmap.md" in changed_paths(root):
            paths.append("specs/roadmap.md")
    elif rule == "cycle+roadmap":
        paths = [c, "specs/roadmap.md"]
    elif rule == "cycle+roadmap+log":
        paths = [c, "specs/roadmap.md"] + (["specs/renumber-log.md"]
                                           if (root / "specs" / "renumber-log.md").is_file() else [])
    elif rule == "cycle+tracked":
        paths, tracked = [c], True
    elif rule == "implement":
        paths = [f"{c}/tasks.md", f"{c}/cycle-status.md", f"{c}/ale-spec.version",
                 f"{c}/test-report/implement", f"{c}/plugins"]
    elif rule == "doc-sync":
        paths = [c, "docs-generated"]
        if (root / "specs" / "test-conventions.md").is_file():
            paths.append("specs/test-conventions.md")
        paths += [p for p in changed_paths(root) if Path(p).name.lower().startswith("readme")]
    elif rule == "manual-test-plan":
        tasks = root / c / "tasks.md"
        marker = tasks.is_file() and any(m in tasks.read_text(encoding="utf-8") for m in LOOP_MARKERS)
        paths = [f"{c}/manual-test-plan.md"] if marker else [c]
    elif rule == "suspended":
        paths = [f"{c}/suspended.md"]
    elif rule == "suspended-removed":
        paths = [f"{c}/suspended.md"]
    elif rule == "bugfix":
        paths = [f"{c}/bugfix-{args.bugfix}"]
    elif rule == "small-change":
        paths = [p for p in changed_paths(root) if not p.startswith("test-runs/")]
    # A 4. lépés generált fájljai (`cycle-status.md`, `ale-spec.version`) minden ciklusmappás
    # commitba bekerülnek — különben a szűk szabályú fázisok (`01`, a hibajegy, a jelölő) után
    # a munkafa piszkos maradna.
    if rule not in ("small-change", "roadmap") and (root / c).is_dir():
        for gen in ("cycle-status.md", "ale-spec.version"):
            g = f"{c}/{gen}"
            if g not in paths and c not in paths:
                paths.append(g)
    paths += list(args.add or [])
    existing = [p for p in paths if (root / p).exists() or rule == "suspended-removed"
                or (out(["ls-files", "--", p], root) or "").strip()]
    return existing, tracked


def foreign_specs(root, cycle, staged, keep):
    """A `specs/` alatti, az aktuális ciklus mappáján kívüli, nem követett, nem gitignore-olt utak,
    amelyek sem a fázis stage-listájában (`staged`), sem a `--keep` útjai között nincsenek —
    mappánként összevonva (`specs/<mappa>/`), rendezve."""
    text = out(["status", "--porcelain", "-z", "--untracked-files=all", "--", "specs/"], root) or ""
    own = cycle.as_posix().rstrip("/") + "/"
    allowed = [x.rstrip("/") for x in list(staged) + list(keep) if x]
    found = set()
    for item in text.split("\0"):
        if not item.startswith("?? "):
            continue
        path = item[3:]
        if path.startswith(own) or any(path == a or path.startswith(a + "/") for a in allowed):
            continue
        parts = path.split("/")
        found.add("/".join(parts[:2]) + "/" if len(parts) > 2 else path)
    return sorted(found)


def _pr_round():
    """A `pr-round.py` modulként (a kötőjeles név miatt importlib)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("_pr_round", HERE / "pr-round.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def index_path(root):
    """A valódi git-index útja, vagy None."""
    rel = (out(["rev-parse", "--git-path", "index"], root) or "").strip()
    if not rel:
        return None
    path = Path(rel)
    return path if path.is_absolute() else root / path


def fingerprint_mismatch(args, cycle, root):
    """A stage-elt fa kódja és a `--folder` utolsó zöld teljes körének validált kódja.
    → None (egyezik, vagy nincs mivel összevetni) · a megállás sorai (lista) · `False` (a git hibája)."""
    prr = _pr_round()
    last, data, commit, why = prr._green_round(root / cycle, args.folder)
    if why or not data or not prr._round_fingerprint(data):
        return None
    if git(["cat-file", "-e", f"{commit}^{{commit}}"], root).returncode != 0:
        return None
    staged = (out(["write-tree"], root) or "").strip()
    if not staged:
        return False
    cmp = prr.compare_round(data, commit, target=staged, root=str(root))
    if cmp["state"] == "error":
        return False
    if cmp["state"] == "same":
        return None
    lines = [ui("pcm_fp_head", phase=args.phase, v1=commit[:12], folder=args.folder)]
    if cmp["untracked"]:
        lines.append(ui("pcm_fp_untracked"))
        lines += [f"  - {p}" for p in cmp["untracked"][:20]] + (["  - …"] if len(cmp["untracked"]) > 20 else [])
        lines.append(ui("pcm_fp_untracked_todo"))
    if cmp["changed"] is None:
        lines.append(ui("pcm_fp_changed", files=ui("prr_w_files_unknown")))
    elif cmp["changed"]:
        lines.append(ui("pcm_fp_changed", files=prr.short_files(cmp["changed"], 20)))
    if cmp["changed"] is None or cmp["changed"]:
        lines.append(ui("pcm_fp_changed_todo"))
    lines.append(ui("pcm_fp_restored"))
    return lines


def small_change_merge(args, root, branch):
    """`PR submission: no` → `git switch <fő>` + `git merge --ff-only <ág>` + az ág törlése;
    ha nem lehet fast-forward, visszavált az ágra, és megáll (`exit 1`). PR-rel nincs teendő."""
    from doc_parsers import pr_submission
    if pr_submission(args.conventions):
        say(ui("pcm_sc_pr", branch=branch))
        return 0
    main = main_branch(args.conventions)
    r = git(["switch", main], root)
    if r is None or r.returncode != 0:
        return stop(1, ui("pcm_git_failed", step=f"git switch {main}", v1=((r.stderr if r else "") or "").strip()[-300:]))
    r = git(["merge", "--ff-only", branch], root)
    if r is None or r.returncode != 0:
        git(["switch", branch], root)
        return stop(1, ui("pcm_sc_not_ff", branch=branch, main=main))
    git(["branch", "-d", branch], root)
    say(ui("pcm_sc_merged", branch=branch, main=main))
    return 0


def abandon_commit(args, root):
    """Az elvetés commitja: a fő ágon álló, módosított `specs/roadmap.md` egy rövid ágra, a
    commit, és PR nélkül fast-forward vissza a fő ágra (az ág törlésével)."""
    main = main_branch(args.conventions)
    current = (out(["symbolic-ref", "--quiet", "--short", "HEAD"], root) or "").strip()
    if current != main:
        return stop(1, ui("pcm_ab_not_on_main", main=main, current=current or "—"))
    if not (out(["status", "--porcelain", "--", "specs/roadmap.md"], root) or "").strip():
        return stop(1, ui("pcm_nothing", phase=args.phase))
    r = run_script("secrets-check.py")
    if r.returncode == 1:
        say("\n".join(t for t in ((r.stdout or "").rstrip(), (r.stderr or "").rstrip()) if t))
        return stop(1, ui("pcm_secrets"))
    cid = parse(args.message)
    branch = f"abandon-cycle-{fmt(cid)}" if cid else "abandon-cycle"
    for step in (["switch", "-c", branch], ["add", "--", "specs/roadmap.md"], ["commit", "-q", "-m", args.message]):
        r = git(step, root)
        if r is None or r.returncode != 0:
            return stop(1, ui("pcm_git_failed", step="git " + " ".join(step[:2]),
                              v1=((r.stderr if r else "") or "").strip()[-300:]))
    sha = (out(["log", "-1", "--format=%h"], root) or "").strip()
    say(ui("pcm_committed", sha=sha, message=args.message.splitlines()[0]))
    from doc_parsers import pr_submission
    if pr_submission(args.conventions):
        say(ui("pcm_ab_pr", branch=branch))
        return 0
    r = git(["switch", main], root)
    if r is None or r.returncode != 0:
        return stop(1, ui("pcm_git_failed", step=f"git switch {main}", v1=((r.stderr if r else "") or "").strip()[-300:]))
    r = git(["merge", "--ff-only", branch], root)
    if r is None or r.returncode != 0:
        git(["switch", branch], root)
        return stop(1, ui("pcm_sc_not_ff", branch=branch, main=main))
    git(["branch", "-d", branch], root)
    say(ui("pcm_sc_merged", branch=branch, main=main))
    return 0


def main():
    ap = argparse.ArgumentParser(description=doc(__doc__.splitlines()[0], "pcm_doc"))
    ap.add_argument("--phase", required=True, choices=sorted(PHASES), help=ui("pcm_h_phase"))
    ap.add_argument("--cycle", help=ui("pcm_h_cycle"))
    ap.add_argument("--keep", action="append", default=[], help=ui("pcm_h_keep"))
    ap.add_argument("--add", action="append", default=[], help=ui("pcm_h_add"))
    ap.add_argument("--message", help=ui("pcm_h_message"))
    ap.add_argument("--result", choices=("pass", "stop"), default="pass")
    ap.add_argument("--failure-description", default=None)
    ap.add_argument("--rerun", action="store_true", help=ui("pcm_h_rerun"))
    ap.add_argument("--no-close", action="store_true", help=ui("pcm_h_no_close"))
    ap.add_argument("--bugfix", help=ui("pcm_h_bugfix"))
    ap.add_argument("--review-of", choices=REVIEW_PHASES, help=ui("pcm_h_review_of"))
    ap.add_argument("--pr", type=int, help=ui("pcm_h_pr"))
    ap.add_argument("--conventions", default="conventions.md")
    ap.add_argument("--folder", default="validate", help=ui("pcm_h_folder"))
    args = ap.parse_args()

    tag, scope_check, rule, close_phase, stamp_phase = PHASES[args.phase]
    if args.no_close:
        close_phase = None

    # A hívott keret-scriptek megléte — nincs csendes kihagyás.
    missing = [n for n in NEEDED_SCRIPTS if not (HERE / n).is_file()]
    if missing:
        return stop(2, ui("pcm_script_missing", v1=", ".join(missing)))
    if not args.cycle and args.phase not in NO_CYCLE_PHASES:
        return stop(2, ui("pcm_cycle_required", phase=args.phase))
    if tag is None and not args.message:
        return stop(2, ui("pcm_message_required", phase=args.phase))
    if args.phase in REVIEW_COMMIT_PHASES and not args.review_of:
        return stop(2, ui("pcm_review_of_required"))

    top = out(["rev-parse", "--show-toplevel"])
    # 1. No-VCS: commit nincs, a záró üzenet jön.
    if not top or is_no_vcs(args.conventions):
        say(ui("pcm_no_vcs"))
        apply_training_banner(args, Path.cwd())
        if close_phase:
            return 2 if phase_close(args, close_phase) else 0
        return 0
    root = Path(top.strip())
    if args.phase == "abandon":
        return abandon_commit(args, root)
    cycle = Path(args.cycle.rstrip("/")) if args.cycle else Path("specs")
    num = parse(cycle.name)
    if not num and args.phase not in NO_CYCLE_PHASES:
        return stop(2, ui("pcm_bad_cycle", cycle=cycle.as_posix()))
    if rule == "bugfix" and not args.bugfix:
        cands = sorted({Path(p).parts[2] for p in changed_paths(root)
                        if p.startswith(cycle.as_posix() + "/bugfix-") and len(Path(p).parts) > 2})
        if len(cands) != 1:
            return stop(2, ui("pcm_bugfix_required", v1=", ".join(cands) or "—"))
        args.bugfix = cands[0].split("-", 1)[1]

    branch = (out(["symbolic-ref", "--quiet", "--short", "HEAD"], root) or "").strip()
    if branch and branch == main_branch(args.conventions):
        return stop(1, ui("pcm_on_main", branch=branch))
    if args.phase == "external-review" and not branch.endswith(f"--review-{args.review_of}"):
        return stop(1, ui("pcm_review_branch", branch=branch or "—", phase=args.review_of))
    if args.phase == "external-review-reject" and re.search(r"--review-(02|03b)$", branch):
        return stop(1, ui("pcm_review_reject_branch", branch=branch))
    if args.phase == "external-review-start" and re.search(r"--review-(02|03b)$", branch):
        return stop(1, ui("pcm_review_start_branch", branch=branch))
    # Under review only the document changes (and the files written for it by machine): the rest goes after the
    # acceptance, with the phase's closing commit on the cycle branch.
    if args.phase == "external-review":
        stray = review_stray(root, cycle, args.review_of)
        if stray:
            return stop(1, ui("pcm_review_only_doc", doc=(cycle / REVIEW_DOC[args.review_of]).as_posix(),
                              files="\n".join(f"  - {p}" for p in stray[:20]) + ("\n  - …" if len(stray) > 20 else "")))

    # 2. Az írási határ.
    if scope_check:
        scope_phase = "quick-flow" if args.phase.startswith("quick-flow") else (
            PHASES[args.review_of][0] if args.phase in REVIEW_COMMIT_PHASES else tag)
        argv = [cycle.as_posix(), "--phase", scope_phase, "--conventions", args.conventions]
        for k in args.keep:
            argv += ["--keep", k]
        r = run_script("write-scope-check.py", *argv)
        if r.returncode == 1:
            say(r.stdout.rstrip())
            return stop(1, ui("pcm_outside", phase=args.phase, cycle=cycle.as_posix()))
        if r.returncode != 0:
            say(r.stdout.rstrip())
            return stop(2, ui("pcm_scope_error", v1=(r.stderr or "").strip()[-300:]))

    # 2/a. Idegen, nem követett út a `specs/` alatt (ahol az írási határ nem fut — ott az fogja meg).
    if not scope_check and args.phase not in NO_CYCLE_PHASES:
        foreign = foreign_specs(root, cycle, stage_list(args, rule, cycle, root)[0], args.keep)
        if foreign:
            return stop(1, ui("pcm_foreign_specs", phase=args.phase, cycle=cycle.as_posix(),
                              paths="\n".join(f"  - {f}" for f in foreign)))

    # 2/b. Felsorolások egymás alatt — a ciklus mappájának új sorai.
    if rule not in ("small-change", "roadmap") and (root / cycle).is_dir():
        added = added_md_lines(root, cycle)
        if added:
            argv = list(added)
            for path, ranges in added.items():
                argv += [x for a, b in (ranges or []) for x in ("--lines", f"{path}:{a}-{b}")]
            r = run_script("list-format-check.py", *argv, cwd=root)
            if r.returncode == 1:
                say(r.stdout.rstrip())
                return stop(1, ui("pcm_list_format", phase=args.phase, cycle=cycle.as_posix()))
            if r.returncode != 0:
                return stop(2, ui("pcm_step_failed", step="list-format-check.py",
                                  v1=(r.stderr or r.stdout or "").strip()[-300:]))

    # A fázishatár őre (PE1) a quick-flow 1. fázisán.
    if args.phase == "quick-flow-1":
        bad = pe1_violation(root, cycle)
        if bad:
            return stop(1, ui("pcm_qf_pe1", tasks=bad))

    # 2/b2. A `06` lezárása: a kód a taskok commitjaiban van — a fázis-commit csak a ciklus
    # mappáját viszi, így egy commitolatlan kódváltozás a `Validálásra kész` mellett kint maradna.
    if rule == "implement":
        from framework_files import FrameworkFiles, code_excluded
        frame = FrameworkFiles(root)
        left = [p for p in changed_paths(root) if not code_excluded(p, frame)]
        if left:
            return stop(1, ui("pcm_implement_code_left", files=", ".join(left[:8]) + (" …" if len(left) > 8 else "")))

    # 2/b2r. A külső review kapuja (a `02` / `03b` lezárása): a fázis eredményfájlja
    # mellett csak elfogadott review-val — a 2/b3 előtt, hogy egy nyitott review a saját okával álljon meg.
    if args.phase in REVIEW_PHASES:
        if not (HERE / "external-review-check.py").is_file():
            return stop(2, ui("pcm_script_missing", v1="external-review-check.py"))
        r = run_script("external-review-check.py", "can-close", "--cycle", cycle.as_posix(), "--phase", args.phase,
                       "--conventions", args.conventions, cwd=root)
        if r.returncode == 1:
            say("\n".join(x for x in ((r.stdout or "").rstrip(), (r.stderr or "").rstrip()) if x))
            return stop(1, ui("pcm_review_open", phase=args.phase, cycle=cycle.as_posix()))
        if r.returncode != 0:
            return stop(2, ui("pcm_step_failed", step="external-review-check.py can-close",
                              v1=(r.stderr or r.stdout or "").strip()[-300:]))

    # 2/b3. A `02` lezárása: a `Tervezésre kész` spec `Kapu` sora a két gépi ellenőrzés bélyegét
    # hordozza — a `03a` belépője erre épít, és egy kitöltetlen sorral a spec ellenőrizetlenül zárna.
    if args.phase == "02":
        bad = spec_gate_stamp_missing(root / cycle / "spec.md")
        if bad:
            return stop(1, ui("pcm_spec_gate_stamp", v1=fld("f_gate"), cycle=cycle.as_posix(), got=bad))

    # 2/b3/2. A `03b` lezárása: ha a `03b` a specet helyben javította (egy jóváhagyással), a `spec.md` eltér a
    # HEAD-től — ilyenkor a `02` bélyeg-módjai újrafutottak, és a `Kapu` sor friss bélyeget hordoz
    if args.phase == "03b":
        spec_rel = (cycle / "spec.md").as_posix()
        r = subprocess.run(["git", "diff", "HEAD", "--", spec_rel], cwd=root, capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            bad = spec_gate_stamp_missing(root / cycle / "spec.md")
            gate_re = re.compile(r"^\+\*\*" + re.escape(fld("f_gate")) + r":\*\*", re.MULTILINE)
            if bad or not gate_re.search(r.stdout):
                return stop(1, ui("pcm_spec_changed_no_stamp", v1=fld("f_gate"), cycle=cycle.as_posix(),
                                  got=bad or "—"))

    # 2/b3a. A `01` lezárása: ha a `cycle_open_sources` ponton példány futott, a roadmap ciklus-blokkja a
    # Források-mezőt hordozza (SRC1) — a lezárás itt áll meg, nem a `02` kapujában
    if args.phase in ("01", "01-repair"):
        bad = cycle_open_sources_problems(root, root / cycle)
        if bad:
            return stop(1, ui("pcm_src1_roadmap", cycle=cycle.as_posix(), problems="; ".join(bad)))

    # 2/b3b. A `06` lezárása: ha az `implement_sources` ponton példány futott, a `check-log.md`
    # Források-alszakasza példányonként egy sort hordoz — ugyanaz a mérés (SRC1), amelyet a `07`
    # belépője végez; a lezárás itt áll meg, nem a következő fázisban
    if args.phase == "06" and args.result == "pass":
        bad = implement_sources_problems(root / cycle)
        if bad:
            return stop(1, ui("pcm_src1_open", cycle=cycle.as_posix(), problems="; ".join(bad)))

    # 2/b4. A `08` ciklus mellett: a doksi-szinkron munkafájljai a ciklus mappájában állnak — a
    # gyökér `temp/` csak a ciklus nélküli bootstrapé, nem követett, és a commit nem viszi.
    if args.phase == "08":
        stray = [f"temp/{n}" for n in ("doc-sync-plan.md", "doc-sync-questions.md") if (root / "temp" / n).is_file()]
        if stray:
            return stop(1, ui("pcm_doc_sync_temp", files=", ".join(stray), cycle=cycle.as_posix()))
        # a terv minden tétele kész, és nincs nyitott kérdés — ugyanaz a feltétel, amelyet a `09a`
        # belépője mér; a lezárás itt áll meg, nem a következő fázisban
        open_items = []
        for name, pat in (("doc-sync-plan.md", r"^\s*[-*]\s+\[ \]"), ("doc-sync-questions.md", r"^\s*[-*]\s+\[ \]\s*Q")):
            f = root / cycle / name
            if f.is_file():
                n = sum(1 for line in f.read_text(encoding="utf-8").splitlines() if re.match(pat, line))
                if n:
                    open_items.append(f"{cycle.as_posix()}/{name}: {n}")
        if open_items:
            return stop(1, ui("pcm_doc_sync_open", items="; ".join(open_items)))

    # 2/c. A validálás záró kapuja (a sikeres lezárásnál).
    if args.phase in CLOSE_GATE_PHASES and args.result == "pass":
        if not (HERE / "validate-gate-check.py").is_file():
            return stop(2, ui("pcm_script_missing", v1="validate-gate-check.py"))
        r = run_script("validate-gate-check.py", cycle.as_posix(), "--folder", args.folder, "--stage", "close",
                       "--conventions", args.conventions, cwd=root)
        if r.returncode != 0:
            say((r.stdout or "").rstrip())
            return stop(1, ui("pcm_close_gate", phase=args.phase, cycle=cycle.as_posix(), folder=args.folder))

    # 3. A titok-védelem — a hibaanyag mappájában a titoknak látszó literál is megállít.
    strict = []
    if rule == "bugfix":
        strict = [f"{cycle.as_posix()}/bugfix-{args.bugfix}"]
    elif args.phase == "report-bug-new":
        strict = [f"{cycle.as_posix()}/bugfix-01"]
    r = run_script("secrets-check.py", *(["--paths", *strict] if strict else []))
    if r.returncode == 1:
        say("\n".join(t for t in ((r.stdout or "").rstrip(), (r.stderr or "").rstrip()) if t))
        return stop(1, ui("pcm_secrets"))
    if r.returncode != 0:
        return stop(2, ui("pcm_step_failed", step="secrets-check.py", v1=(r.stderr or "").strip()[-300:]))

    # A verzió-bélyeg, ahol a tábla kéri.
    if stamp_phase:
        r = run_script("alespec-version.py", "--stamp", cycle.as_posix(), "--phase", stamp_phase)
        if r.returncode != 0:
            return stop(2, ui("pcm_step_failed", step="alespec-version.py --stamp",
                              v1=(r.stderr or r.stdout or "").strip()[-300:]))

    # 4. A generált `cycle-status.md`.
    if rule != "small-change" and (root / cycle).is_dir():
        r = run_script("cycle-status.py", cycle.as_posix(), "--write", cwd=root)
        if r.returncode != 0:
            return stop(2, ui("pcm_step_failed", step="cycle-status.py --write",
                              v1=(r.stderr or r.stdout or "").strip()[-300:]))

    # 4/b. A gyakorló mód figyelmeztetése a commitba kerülő hatókörbeli fájlok elején.
    apply_training_banner(args, root)

    # 5. Stage, commit, önellenőrzés.
    paths, tracked = stage_list(args, rule, cycle, root)
    # A validált kód összevetése a commitolandóval: a stage előtt a valódi index másolata — egy
    # eltérésnél ez áll vissza, így a felhasználó előzetes stage-e is megmarad.
    fp_check = args.phase in CLOSE_GATE_PHASES and args.result == "pass"
    backup_dir = tempfile.mkdtemp(prefix="alespec-pcm-") if fp_check else None
    real_index = index_path(root) if fp_check else None
    backup = Path(backup_dir) / "index" if backup_dir else None
    if fp_check and real_index is not None and real_index.is_file():
        shutil.copy2(real_index, backup)
    try:
        rc = stage_and_commit(args, rule, cycle, root, num, tag, paths, tracked, fp_check, real_index, backup)
    finally:
        if backup_dir:
            shutil.rmtree(backup_dir, ignore_errors=True)
    if rc is not None:
        return rc

    # Az apró út: PR nélkül fast-forward a fő branch-re, és az ág törlése.
    if rule == "small-change":
        rc = small_change_merge(args, root, branch)
        if rc:
            return rc

    # 6. A záró üzenet farka.
    if close_phase:
        return 2 if phase_close(args, close_phase) else 0
    return 0


def apply_training_banner(args, root):
    """A 4/b. lépés: gyakorló telepítésben a stage-elendő, hatókörbeli Markdown-fájlok elejére a
    figyelmeztetés (`training_banner.py`); egyébként semmi."""
    try:
        import training_banner
    except ImportError:
        return
    if not training_banner.training_mode(HERE):
        return
    rule = PHASES[args.phase][2]
    cycle = Path(args.cycle.rstrip("/")) if args.cycle else Path("specs")
    paths, tracked = stage_list(args, rule, cycle, root)
    training_banner.apply(root, list(paths) + (changed_paths(root) if tracked else []))


def stage_and_commit(args, rule, cycle, root, num, tag, paths, tracked, fp_check, real_index, backup):
    """Az 5. lépés: stage, a validált kód összevetése (`fp_check`), commit, önellenőrzés.
    → None (commitolva) vagy a kilépő kód."""
    if rule == "suspended-removed" and (root / cycle / "suspended.md").exists():
        (root / cycle / "suspended.md").unlink()       # a jelölő törlése; a stage alább viszi
    if paths:
        r = git(["add", "-A", "--"] + paths, root)
        if r is None or r.returncode != 0:
            return stop(1, ui("pcm_git_failed", step="git add", v1=((r.stderr if r else "") or "").strip()[-300:]))
    # the removal: the document leaves the cycle branch's index, it stays in the working tree
    removed = f"{cycle.as_posix()}/{REVIEW_DOC[args.review_of]}" if rule == "review-start" else None
    if removed:
        r = git(["rm", "--cached", "-q", "--ignore-unmatch", "--", removed], root)
        if r is None or r.returncode != 0:
            return stop(1, ui("pcm_git_failed", step="git rm --cached",
                              v1=((r.stderr if r else "") or "").strip()[-300:]))
    if tracked:
        r = git(["add", "-u"], root)
        if r is None or r.returncode != 0:
            return stop(1, ui("pcm_git_failed", step="git add -u", v1=((r.stderr if r else "") or "").strip()[-300:]))
        for k in args.keep:
            git(["reset", "-q", "--", k], root)
    if fp_check:
        lines = fingerprint_mismatch(args, cycle, root)
        if lines is False:
            restore_index(real_index, backup, root)
            return stop(2, ui("pcm_step_failed", step="git write-tree / ls-tree", v1="—"))
        if lines:
            restore_index(real_index, backup, root)
            return stop(1, "\n".join(lines))
    nn = fmt(num) if num else ""
    message = args.message or f"cycle-{nn}: " + tag.format(
        bugfix=args.bugfix or "", review=args.review_of or "", pr=f" (PR #{args.pr})" if args.pr else "")
    if args.rerun and args.phase == "08":
        message += " " + ui("pcm_rerun_suffix")
    if os.environ.get("AS_CI_RUN") == "1" and "[skip ci]" not in message:
        message = message.rstrip() + " [skip ci]"
    staged = out(["diff", "--cached", "--name-only"], root) or ""
    if not staged.strip() and not removed:
        return stop(1, ui("pcm_nothing", phase=args.phase))
    # the removal's commit is the mark of the review even when the document was never on the cycle branch
    r = git(["commit", "-q", "-m", message] + (["--allow-empty"] if removed else []), root)
    if r is None or r.returncode != 0:
        return stop(1, ui("pcm_git_failed", step="git commit",
                          v1=((r.stderr if r else "") + (r.stdout if r else "")).strip()[-300:]))
    subject = (out(["log", "-1", "--format=%s"], root) or "").strip()
    leftover = (out(["status", "--porcelain", "--"] + paths, root) or "").strip() if paths else ""
    if removed:
        leftover = "\n".join(ln for ln in leftover.splitlines() if ln[3:].strip('"') != removed)
    if subject != message.splitlines()[0] or leftover:
        return stop(1, ui("pcm_self_check", subject=subject, message=message.splitlines()[0],
                          v1=leftover.replace("\n", "; ") or "—"))
    sha = (out(["log", "-1", "--format=%h"], root) or "").strip()
    say(ui("pcm_committed", sha=sha, message=message.splitlines()[0]))
    return None


def restore_index(real_index, backup, root):
    """Az index a stage előtti másolatából; ha a hívás előtt nem volt index, a `HEAD` szerint."""
    if real_index is None:
        return
    if backup is not None and backup.is_file():
        shutil.copy2(backup, real_index)
    else:
        git(["read-tree", "HEAD"], root)


if __name__ == "__main__":
    sys.exit(main())
