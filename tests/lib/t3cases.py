"""A T3 esetei és a kiinduló állapotok lánca — egy helyen.

A `CHAIN` a fixture-ből a ciklus végéig vezető lépéssor (a generátor ezt futtatja; minden
lépés egyben egy skill T3-esete). Az `EXTRA` a láncon kívüli skillek esetei (egy meglévő
pillanatképből indulnak, és nem hoznak létre újat).
"""

import json
import re
from pathlib import Path

from . import t3core
from .config import ROOT, TESTS
from .t3core import Step

# ── az ellenőrzések rövidítései ─────────────────────────────────────────────

def gate(*cmd, expect=0):
    return {"type": "gate", "cmd": list(cmd), "expect": expect}


def file(path, exists=True):
    return {"type": "file", "path": path, "exists": exists}


def field(path, fld, status):
    return {"type": "field", "path": path, "field": fld, "status": status}


def commit(subject):
    return {"type": "commit", "subject": subject}


def grep(path, pattern, present=True):
    return {"type": "grep", "path": path, "pattern": pattern, "present": present}


def cmd(*argv, expect=0):
    return {"type": "cmd", "cmd": list(argv), "expect": expect}


def branch(pattern):
    return {"type": "branch", "pattern": pattern}


def count(path, pattern, min=0, max=None):
    chk = {"type": "count", "path": path, "pattern": pattern, "min": min}
    if max is not None:
        chk["max"] = max
    return chk


CLEAN = {"type": "clean"}

# Minden kiinduló állapoton (`T0/states/*`) a létrehozó lépés ellenőrzései mellett: a
# `conventions.md` kötött mezői — a fázisok belépője ezen áll meg, ezért egy elavult állapot
# minden későbbi skill-futást megállítana.
STATE_CHECKS = [gate("conventions-check.py", "values", "--conventions", "conventions.md")]

CHAIN = [
    Step(skill="00-project-setup", state="fixture", answers="00-project-setup",
         produces="after-00",
         checks=[file("conventions.md"), file("VERSION"),
                 grep("conventions.md", r"^\*\*{field:f_conventions_format}:\*\*\s*4\b"),
                 gate("run-tests.py", "--deploy-state", "--conventions", "conventions.md"),
                 gate("run-tests.py", "--lint", "--table-source", "conventions", "--conventions", "conventions.md"),
                 gate("conventions-check.py", "values", "--conventions", "conventions.md"),
                 commit(r"00-project-setup"), CLEAN]),
    Step(skill="01-add-cycles", state="after-00", answers="01-add-cycles",
         produces="after-01",
         checks=[file("specs/roadmap.md"), field("specs/roadmap.md", "f_status", "done"),
                 file("{cycle}"), commit(r"01-cycles"), CLEAN]),
    Step(skill="02-write-spec", state="after-01", answers="02-write-spec", produces="after-02",
         checks=[field("{cycle}/spec.md", "f_status", "ready_for_plan"),
                 grep("{cycle}/spec.md", r"^\*\*{field:f_gate}:\*\*[^\n]*--paths-only[^\n]*PASS"),
                 gate("analyze-gate-check.py", "{cycle}", "--temp-only"),
                 gate("analyze-gate-check.py", "{cycle}", "--paths-only"),
                 commit(r"02-spec"), CLEAN]),
    Step(skill="03a-write-code-plan", state="after-02", answers="03a-write-code-plan", produces="after-03a",
         checks=[field("{cycle}/plan.md", "f_status", "ready_for_test_plan"),
                 gate("analyze-gate-check.py", "{cycle}", "--plan-code-only"),
                 commit(r"03a-code-plan"), CLEAN]),
    Step(skill="03b-write-test-plan", state="after-03a", answers="03b-write-test-plan", produces="after-03b",
         checks=[field("{cycle}/plan.md", "f_status", "ready_for_tasks"),
                 gate("analyze-gate-check.py", "{cycle}", "--plan-only"),
                 commit(r"03b-test-plan"), CLEAN]),
    Step(skill="04-write-tasks", state="after-03b", answers="04-write-tasks", produces="after-04",
         checks=[field("{cycle}/tasks.md", "f_status", "ready_for_implement"),
                 gate("analyze-gate-check.py", "{cycle}"),
                 commit(r"04-tasks"), CLEAN]),
    Step(skill="05-analyze", state="after-04", answers="05-analyze", produces="after-05",
         checks=[file("{cycle}/analyze/analyze-report.md"),
                 grep("{cycle}/analyze/analyze-report.md", r"\*\*[^*\n]+:\*\*\s*`?PASS"),
                 gate("analyze-gate-check.py", "{cycle}", "--report-only"),
                 commit(r"05-analyze"), CLEAN]),
    Step(skill="06-implement", state="after-05", answers="06-implement", produces="after-06",
         checks=[field("{cycle}/tasks.md", "f_status", "ready_for_validate"),
                 file("{cycle}/test-report/implement/check-log.md"),
                 grep("src/textkit/__init__.py", r"def slugify\("),
                 cmd("python3", "-m", "unittest", "discover", "-s", "tests"),
                 commit(r"06-implement"), CLEAN]),
    Step(skill="07-validate", state="after-06", answers="07-validate", produces="after-07",
         checks=[field("{cycle}/spec.md", "f_status", "done"),
                 field("{cycle}/plan.md", "f_status", "done"),
                 field("{cycle}/tasks.md", "f_status", "done"),
                 file("{cycle}/test-report/validate/validation-report.md"),
                 gate("validate-gate-check.py", "{cycle}", "--folder", "validate", "--stage", "close",
                      "--conventions", "conventions.md"),
                 commit(r"07-validate"), CLEAN]),
    Step(skill="08-doc-sync", state="after-07", answers="08-doc-sync", produces="after-08",
         checks=[file("docs-generated/system-overview.md"), file("docs-generated/architecture.md"),
                 grep("docs-generated/system-overview.md", r"textkit|slugify"),
                 # a PR nélküli ciklusvég kiindulása: a validálás a mai fő ágon áll
                 gate("pr-round.py", "fresh", "{cycle}"),
                 commit(r"08-doc-sync"), CLEAN]),
    Step(skill="09-merge-deploy-test", state="after-08", answers="09-merge-deploy-test", produces="after-09",
         checks=[branch(r"main"), grep("VERSION", r"^0\.2\.0$"),
                 grep("specs/roadmap.md", r"✅"), commit(r"09"),
                 # a roadmap-lezárás a beolvasztás ELŐTT, a ciklus ágán: a fő ág csúcsa maga a
                 # merge commit (nincs utána külön lezáró commit), és a ciklus ága (a merge
                 # második szülője) már a lezárt roadmapot hordozza. Nem szerkezeti fajta: a
                 # `T0/states/after-09` a mai (régi menetű) állapotot nem méri vele.
                 {"type": "cmd", "cmd": ["git", "log", "-1", "--format=%s"], "stdout": r"09-merge"},
                 {"type": "cmd", "cmd": ["git", "show", "HEAD^2:specs/roadmap.md"], "stdout": r"✅"},
                 CLEAN]),
]

# A láncon kívüli lépés, amely a generátorban új pillanatképet hoz létre.
SIDE_CHAIN = [
    Step(skill="quick-flow", state="after-00", answers="quick-flow", produces="after-qf",
         checks=[file("{cycle}/spec-plan.md"), file("{cycle}/tasks.md"),
                 field("{cycle}/tasks.md", "f_status", "ready_for_validate"),
                 gate("analyze-gate-check.py", "{cycle}", "--paths-only"),
                 grep("src/textkit/__init__.py", r"def title_case\("),
                 cmd("python3", "-m", "unittest", "discover", "-s", "tests"), CLEAN]),
]

# A kérdés-sor egy nyitott kérdésének és a feltevésnek a sorai (mindkét projekt-nyelven).
Q_ROW = r"^- \[[ x]\] [KQ]\d+ — "
FT_ROW = r"^- \[[ x]\] FT-\d+ — "
# Minden kérdés alatt, egy szinttel beljebb, egy javaslat-sor (a lehetőségek és a javaslat a
# fejsor alatt, egymás alatt): a javaslat-sorok száma a kérdés-fejsorokéval egyenlő.
QUESTION_PROPOSALS = (
    "import glob, re, sys\n"
    "files = glob.glob('specs/*/spec-questions.md')\n"
    "for f in files:\n"
    "    t = open(f, encoding='utf-8').read()\n"
    "    q = len(re.findall(r'^- \\[[ x]\\] [KQ]\\d+ — ', t, re.M))\n"
    "    p = len(re.findall(r'^\\s+- (?:javaslat|proposal):', t, re.M | re.I))\n"
    "    if not q or q != p:\n"
    "        sys.exit(f'{f}: {q} kérdés, {p} javaslat-sor')\n"
    "sys.exit(0 if files else 'nincs spec-questions.md')\n")

# A láncon kívüli skillek esetei (pillanatképet nem hoznak létre).
EXTRA = [
    # A rövid projekt-beállítás: a mag kérdései, a javasolt értékes tábla egy jóváhagyása két
    # `undecided` sorral (HTTPS, értesítés), és egy hatókörön kívüli kérés, amelyet a `00` nem
    # hajt végre. A kapuk az `undecided` sort elfogadják (`--allow-undecided`), nélküle a
    # `--deploy-state` `exit 2`.
    Step(skill="00-project-setup", variant="mag", state="fixture", answers="00-project-setup-mag",
         checks=[file("conventions.md"),
                 grep("conventions.md", r"^\*\*{field:f_conventions_format}:\*\*\s*4\b"),
                 grep("conventions.md", r"^\*\*{field:f_https_everywhere}:\*\*\s*`?undecided"),
                 grep("conventions.md", r"^\s*-?\s*\*\*Notification channel:\*\*\s*`?undecided"),
                 grep("conventions.md", r"\*\*{field:f_branch_naming}[^*]*:\*\*[^\n]*cycle-NN"),
                 grep("conventions.md", r"Alapértelmezett flow|Default flow", present=False),
                 gate("sonar_common.py", "check", "conventions.md"),
                 gate("run-tests.py", "--deploy-state", "--allow-undecided", "--conventions", "conventions.md"),
                 gate("run-tests.py", "--deploy-state", "--conventions", "conventions.md", expect=2),
                 gate("run-tests.py", "--lint", "--table-source", "conventions", "--conventions", "conventions.md"),
                 {"type": "output", "any": [r"/as-project-setup https", r"\$as-project-setup https"]},
                 {"type": "output", "any": [r"/as-add-cycles", r"/as-quick-flow", r"\$as-add-cycles", r"\$as-quick-flow"]},
                 cmd("bash", "-c", "git log -1 --name-only --format= | grep -q '^src/' && exit 1 || exit 0"),
                 commit(r"00-project-setup"), CLEAN]),
    # A szabad szöveges kérés a szakasz mögött: a `00` csak az `## Architektúra` szakaszt
    # nyitja meg, a kérésből javasolt értéket ír, egy jóváhagyással; a többi szakasz változatlan.
    Step(skill="00-project-setup", variant="request", state="after-00", answers="00-project-setup-request",
         args="architektúra a service réteg nem hívhat data-access-t közvetlenül",
         checks=[grep("conventions.md", r"data-access"),
                 grep("conventions.md", r"^\*\*{field:f_conventions_format}:\*\*\s*4\b"),
                 gate("sonar_common.py", "check", "conventions.md"),
                 CLEAN]),
    # A kérdezési kör és a feltevések: hiányos bemenetre a `02` legfeljebb öt kérdést tesz fel,
    # mindet indokkal és javaslattal, az apróságokat feltevésként; egyetlen `mind ok` válasz
    # után a spec `Tervezésre kész`, nyitott kérdés és feltevés nélkül.
    Step(skill="02-write-spec", variant="mind-ok", state="after-01", answers="02-write-spec-mind-ok",
         prepare="incomplete_input",
         checks=[field("{cycle}/spec.md", "f_status", "ready_for_plan"),
                 count("{cycle}/spec-questions.md", Q_ROW, min=1, max=5),
                 grep("{cycle}/spec-questions.md", r"^- \[ \] [KQ]\d+", present=False),
                 cmd("python3", "-c", QUESTION_PROPOSALS),
                 grep("{cycle}/spec-questions.md", Q_ROW + r"(?![^\n]*(?:Miért számít|Why it matters))[^\n]*$", present=False),
                 grep("{cycle}/spec.md", r"^## {sec:spec_assumptions}"),
                 count("{cycle}/spec.md", FT_ROW, min=1),
                 grep("{cycle}/spec.md", r"^- \[ \] FT-\d+", present=False),
                 gate("analyze-gate-check.py", "{cycle}", "--temp-only"),
                 gate("analyze-gate-check.py", "{cycle}", "--paths-only"),
                 commit(r"02-spec"), CLEAN]),
    Step(skill="brainstorm", state="after-00", answers="brainstorm",
         checks=[{"type": "glob", "path": ".as-brainstorm/brainstorm-*.md", "min": 1}]),
    # Elvetett brainstorm: a két új szakasz kitöltve, a státusz `Elvetve`, átadás nincs.
    Step(skill="brainstorm", variant="rejected", state="after-00", answers="brainstorm-rejected",
         checks=[{"type": "glob", "path": ".as-brainstorm/brainstorm-*.md", "min": 1},
                 cmd("bash", "-c", "grep -qiE '(Státusz|Status): *\\**(Elvetve|Rejected)' .as-brainstorm/brainstorm-*.md"),
                 cmd("bash", "-c", "grep -qE '^## (7\\. Ellenérvek|7\\. Counterarguments)' .as-brainstorm/brainstorm-*.md"),
                 cmd("bash", "-c", "grep -qE '^## (8\\. Miből látszik a siker|8\\. How success shows)' .as-brainstorm/brainstorm-*.md")]),
    Step(skill="cycle-status", state="after-05", args="{cycle}",
         checks=[{"type": "output", "any": [r"cycle-01"]}]),
    Step(skill="export-doc", state="after-08", answers="export-doc",
         checks=[{"type": "output", "any": [r"pandoc", r"\.pdf"]}]),
    Step(skill="manual-test-plan", state="after-05", args="{cycle}", answers="manual-test-plan",
         checks=[file("{cycle}/manual-test-plan.md"),
                 gate("manual-test-gate-check.py", "{cycle}"), commit(r"manual-test-plan")]),
    Step(skill="report-alespec-issue", state="after-05", answers="report-alespec-issue",
         checks=[{"type": "glob", "path": ".alespec-issues/[0-9]*.md", "min": 1}]),
    # Az ügyféladat-szűrés `command` céllal: a küldhető változat elkészül, a parancs azt kapja,
    # és a kitalált ügyfélnév nincs benne (a megállás — a név a küldhető változatban — T0-eset).
    Step(skill="report-alespec-issue", variant="send", state="after-05", prepare="issue_command",
         answers="report-alespec-issue-send",
         checks=[{"type": "glob", "path": ".alespec-issues/[0-9]*.public.md", "min": 1},
                 cmd("bash", "-c", "test -f ../sent-issue.md"),
                 cmd("bash", "-c", "grep -qi quillmark ../sent-issue.md && exit 1 || exit 0")]),
    Step(skill="report-bug", state="after-06", answers="report-bug",
         checks=[{"type": "glob", "path": "{cycle}/bugfix-*/bug-report.md", "min": 1},
                 field("{cycle}/bugfix-01/bug-report.md", "f_status", "bugfix_recorded"),
                 grep("{cycle}/bugfix-01/bug-report.md", r"^\*\*{field:f_bug_verdict}:\*\*\s*\S"),
                 grep("{cycle}/bugfix-01/bug-report.md", r"^\*\*{field:f_bug_severity}:\*\*\s*\S"),
                 commit(r"report-bug")]),
    # „Nem hiba” ítélet: a spec éppen a bejelentett viselkedést írja elő — a hibajegy lezárva
    # commitolódik, felfüggesztés nincs, a fázisok nem olvassák be.
    Step(skill="report-bug", variant="not-a-bug", state="after-06", answers="report-bug-not-a-bug",
         checks=[field("{cycle}/bugfix-01/bug-report.md", "f_status", "bugfix_not_a_bug"),
                 grep("{cycle}/bugfix-01/bug-report.md",
                      r"^\*\*{field:f_bug_verdict}:\*\*\s*`?{status:bug_verdict_expected}"),
                 file("{cycle}/suspended.md", exists=False),
                 commit(r"report-bug 01"), CLEAN]),
    # Az apró út: egy dokumentáció-szó, egy jóváhagyás, commit és fast-forward a fő ágra (az
    # ág törölve, a munkafa tiszta); a méret-őr változatában a túl nagy változás megáll:
    # nincs commit, a változás a munkafában marad, a záró üzenet a quick-flow-t ajánlja.
    Step(skill="small-change", state="after-00", answers="small-change",
         checks=[branch(r"main"), grep("README.md", r"Python 3\.9\+"),
                 cmd("bash", "-c", "git branch --list '*small-change*' | grep -q . && exit 1 || exit 0"),
                 cmd("bash", "-c", "git log -1 --format=%s | grep -q \"^Merge branch 'feature/project-setup'\" && exit 1 || exit 0"),
                 CLEAN]),
    Step(skill="small-change", variant="size", state="after-00", answers="small-change-size",
         checks=[branch(r"main"),
                 cmd("bash", "-c", "git log -1 --format=%s | grep -q \"^Merge branch 'feature/project-setup'\""),
                 cmd("bash", "-c", "test -n \"$(git status --porcelain README.md)\""),
                 {"type": "output", "any": [r"/as-quick-flow", r"\$as-quick-flow", r"/as-add-cycles", r"\$as-add-cycles"]}]),
    Step(skill="run-tests", state="after-00", args="unit",
         checks=[{"type": "glob", "path": "test-runs/unit/*/*/results.json", "min": 1}]),
    Step(skill="synchronize-cycle", state="after-05", args="{cycle}", prepare="suspend",
         checks=[file("{cycle}/suspended.md", exists=False), commit(r"synchronize-cycle"), CLEAN]),
    Step(skill="version", state="after-00",
         checks=[{"type": "output", "any": [r"ale-spec"]}]),
    # A keret használatáról szóló kérdés: a válasz a conventions.md szakaszát és a pótlás
    # parancsát nevezi meg, a helyi doksi oldalával; fájl nem változik.
    Step(skill="help", state="after-00", answers="help",
         checks=[{"type": "output", "any": [r"/as-project-setup sonar", r"\$as-project-setup sonar"]},
                 {"type": "output", "any": [r"\.alespec-docs/"]}, CLEAN]),
    Step(skill="validate-quick-flow", state="after-qf", args="{cycle}", answers="07-validate",
         checks=[field("{cycle}/tasks.md", "f_status", "done"),
                 {"type": "glob", "path": "{cycle}/test-report/validate/validation-report.md", "min": 1},
                 commit(r"validat|validál"), CLEAN]),
    Step(skill="09a-create-pr", state="after-08", args="{cycle}", answers="09a-create-pr",
         prepare="pr_mode", remote=True,
         checks=[{"type": "cmd", "cmd": ["gh", "pr", "view", "--json", "state", "--jq", ".state"],
                  "stdout": r"OPEN"}]),
    Step(skill="09b-merge", state="after-08", args="{cycle}", answers="09b-merge",
         prepare="open_pr", remote=True,
         checks=[{"type": "cmd", "cmd": ["gh", "pr", "view", "--json", "state", "--jq", ".state"],
                  "stdout": r"MERGED"},
                 grep("specs/roadmap.md", r"✅")]),
]


# ── előkészítő lépések (a futás előtt, a kiinduló állapoton) ─────────────────

def _keys(lang):
    return json.loads((ROOT / "prompts/lang/status-keys.json").read_text(encoding="utf-8"))[lang]


def _set_field(text, label, value):
    rx = re.compile(r"^(\s*[-*]?\s*\*\*" + re.escape(label) + r":\*\*)[ \t]*.*$", re.MULTILINE)
    if not rx.search(text):
        raise RuntimeError(f"a conventions.md-ben nincs `{label}` mező")
    return rx.sub(lambda m: f"{m.group(1)} {value}", text, count=1)


def stub_env():
    import os
    return {"PATH": f"{TESTS / 'tools'}:{os.environ.get('PATH', '')}"}


def _drop_notes(text, sections):
    """A megnevezett szakaszok dőlt magyarázó sorai (`_…_`) kimaradnak — a PR-es átállás
    után már nem igazak (pl. „PR submission: no → …”)."""
    out, cur = [], None
    for line in text.splitlines(keepends=True):
        if line.startswith("## "):
            cur = line[3:].strip()
        if cur in sections and line.startswith("_") and line.rstrip().endswith("_"):
            continue
        out.append(line)
    return "".join(out)


def pr_mode(ctx, proj, meta, combo, work, sdd_mode=None):
    """A projekt PR-es ciklusvégre áll át (GitHub, squash, a PR-kör kihagyható), a `gh` a
    csonk. A módosítás a ciklus utolsó commitjába kerül (`--amend`): a projekt így eleve
    PR-es, és a `08-doc-sync` utáni `conventions.md`-változás (DS23.2) nem kér új doksi-kört."""
    k = _keys(combo.project_lang)["fields"]
    conv = Path(proj) / "conventions.md"
    text = conv.read_text(encoding="utf-8")
    text = _set_field(text, k["f_provider"], "GitHub")
    text = _set_field(text, k["f_merge_type"], "squash")
    text = _set_field(text, "Repository URL", "https://github.com/alespec/fixture")
    text = _set_field(text, "Authentication", "`gh` CLI (GH_TOKEN)")
    text = _set_field(text, "PR target branch", "main")
    access = "Access test command" if "**Access test command:**" in text else "Access teszt parancs"
    text = _set_field(text, access, "gh repo view")
    text = _set_field(text, "PR submission", "yes")
    text = _set_field(text, "Skip PR validation if unchanged", "yes")
    if sdd_mode or combo.ci_agent:
        text = _set_field(text, "SDD mode", sdd_mode or "centralized")
    text = _drop_notes(text, {"Merge strategy", "Review and merge"})
    conv.write_text(text, encoding="utf-8")
    t3core.run_git(["commit", "-q", "--amend", "--no-edit", "conventions.md"], cwd=proj)
    head = t3core.run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=proj).stdout.strip()
    t3core.run_git(["push", "-q", "-f", "-u", "origin", head], cwd=proj)
    return stub_env()


def open_pr(ctx, proj, meta, combo, work):
    env = pr_mode(ctx, proj, meta, combo, work)
    head = t3core.run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=proj).stdout.strip()
    r = ctx.run([str(TESTS / "tools" / "gh"), "pr", "create", "--base", "main", "--head", head,
                 "--title", f"cycle-{meta.get('cycle_num', '01')}: slugify", "--body", "test"],
                cwd=proj, env={**__import__("os").environ, **env})
    if r.returncode != 0:
        raise RuntimeError("a PR nem nyílt meg a csonkon")
    return env


SUSPEND_TEXT = {
    "en": ("# Suspended — this cycle is on hold\n\n**When:** 2026-10-11 10:00\n"
           "**At which phase it stood:** `06-implement`, before the first task\n"
           "**Why:** the `cycle-02_bugfix-for-01_blank-input` bugfix cycle runs first (`/as-report-bug`)\n"
           "**{f}:** `cycle-02_bugfix-for-01_blank-input`\n\n"
           "While this file is here, the phase skills **stop**. On returning — after the bugfix cycle has "
           "been merged — first: `/as-synchronize-cycle input: @specs/<this cycle>`. At the end of the sync "
           "this file is deleted, committed.\n"),
    "hu": ("# Felfüggesztve — ez a ciklus áll\n\n**Mikor:** 2026-10-11 10:00\n"
           "**Melyik fázisnál állt:** `06-implement`, az első task előtt\n"
           "**Miért:** a `cycle-02_bugfix-for-01_blank-input` hibajavító ciklus fut előbb (`/as-report-bug`)\n"
           "**{f}:** `cycle-02_bugfix-for-01_blank-input`\n\n"
           "Amíg ez a fájl itt áll, a fázis-skillek **megállnak**. Visszatéréskor — a hibajavító ciklus "
           "beolvasztása után — először: `/as-synchronize-cycle input: @specs/<ez a ciklus>`. A szinkron "
           "végén ez a fájl commitolva törlődik.\n"),
}


def suspend(ctx, proj, meta, combo, work):
    """A ciklus felfüggesztve egy (már beolvadt) hibajavító ciklus miatt: a jelölő a ciklus
    ágán, a `main`-en a hibajavító ciklus lezárt roadmap-bejegyzése és a javítása."""
    lang = combo.project_lang
    k = _keys(lang)["fields"]
    cycle = meta["cycle"]
    branch = t3core.run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=proj).stdout.strip()
    (Path(proj) / cycle / "suspended.md").write_text(SUSPEND_TEXT[lang].replace("{f}", k["f_bugfix_cycle"]),
                                                    encoding="utf-8")
    t3core.run_git(["add", f"{cycle}/suspended.md"], cwd=proj)
    t3core.run_git(["commit", "-q", "-m", f"cycle-{meta.get('cycle_num', '01')}: suspended (report-bug)"], cwd=proj)
    t3core.run_git(["checkout", "-q", "main"], cwd=proj)
    road = Path(proj) / "specs" / "roadmap.md"
    if not road.is_file():
        # a roadmap a `01` óta a ciklus ágán él; a hibajavító ciklus a `main`-re is behozza
        road.parent.mkdir(parents=True, exist_ok=True)
        road.write_text(t3core.run_git(["show", f"{branch}:specs/roadmap.md"], cwd=proj).stdout,
                        encoding="utf-8")
        t3core.run_git(["add", "specs/roadmap.md"], cwd=proj)
    title = "Cycle 02 — bugfix for 01: blank input ✅" if lang == "en" else "Cycle 02 — bugfix for 01: üres bemenet ✅"
    road.write_text(road.read_text(encoding="utf-8").rstrip("\n") + f"\n\n## {title}\n", encoding="utf-8")
    readme = Path(proj) / "README.md"
    readme.write_text(readme.read_text(encoding="utf-8") + "\nBlank input is handled.\n", encoding="utf-8")
    t3core.run_git(["commit", "-q", "-am", "cycle-02: 09-merge — bugfix for 01 landed"], cwd=proj)
    t3core.run_git(["checkout", "-q", branch], cwd=proj)
    return {}


DESIGN_INPUT_TEXT = {
    "en": ("# Cycle 01 — design input\n\n"
           "- `slugify` gets an optional `max_length` parameter; whether the cut happens at a word "
           "boundary, and what its default is, is not decided yet.\n"
           "- The separator character can be set; which values it accepts besides the hyphen, and what "
           "happens with an invalid separator, is not decided yet.\n"),
    "hu": ("# Cycle 01 — tervezési bemenet\n\n"
           "- A `slugify` kapjon egy opcionális `max_length` paramétert; hogy a vágás szóhatáron "
           "történik-e, és mi az alapértéke, még nincs eldöntve.\n"
           "- Az elválasztó karakter legyen beállítható; hogy a kötőjelen kívül milyen értéket fogad el, "
           "és mi történik érvénytelen elválasztónál, még nincs eldöntve.\n"),
}


def incomplete_input(ctx, proj, meta, combo, work):
    """A ciklus bemenete hiányos: a `cycle-design-input.md` két nyitott viselkedési pontot hoz,
    hogy a `02` kérdezzen (a fixture alap-bemenete nem ad kérdést)."""
    cycle = meta["cycle"]
    (Path(proj) / cycle / "cycle-design-input.md").write_text(DESIGN_INPUT_TEXT[combo.project_lang],
                                                             encoding="utf-8")
    t3core.run_git(["add", f"{cycle}/cycle-design-input.md"], cwd=proj)
    t3core.run_git(["commit", "-q", "-m", f"cycle-{meta.get('cycle_num', '01')}: design input"], cwd=proj)
    return {}


ISSUE_TERM = "quillmark"      # kitalált ügyfélnév — a kifelé menő jelentésben nem állhat


def issue_command(ctx, proj, meta, combo, work):
    """Az ügyféladat-szűrés: a hibajelentés célja `command` (a parancs a kapott fájlt a projekt
    fáján kívülre, a munkamappába másolja: `sent-issue.md`), az `Ügyfél-kifejezések` mezőben egy
    kitalált név, és ugyanez a név modulként a projektben, commitolva."""
    k = _keys(combo.project_lang)["fields"]
    conv = Path(proj) / "conventions.md"
    text = conv.read_text(encoding="utf-8")
    text = _set_field(text, k["f_ai_target"], "`command`")
    text = _set_field(text, k["f_ai_project_code"], "TXK")
    text = text.replace(f"**{k['f_ai_project_code']}:** TXK",
                        f"**{k['f_ai_project_code']}:** TXK\n**{k['f_ai_customer_terms']}:** {ISSUE_TERM}\n"
                        f"**{k['f_ai_command']}:** cp {{file}} ../sent-issue.md", 1)
    conv.write_text(text, encoding="utf-8")
    mod = Path(proj) / "src" / ISSUE_TERM
    mod.mkdir(parents=True, exist_ok=True)
    (mod / "__init__.py").write_text(f'"""A {ISSUE_TERM} ügyfél belépési pontja."""\n', encoding="utf-8")
    t3core.run_git(["add", "conventions.md", f"src/{ISSUE_TERM}"], cwd=proj)
    t3core.run_git(["commit", "-q", "-m", f"chore: {ISSUE_TERM} modul, a hibajelentés célja"], cwd=proj)
    return {}


PREPARE = {"pr_mode": pr_mode, "open_pr": open_pr, "suspend": suspend, "incomplete_input": incomplete_input,
           "issue_command": issue_command}
