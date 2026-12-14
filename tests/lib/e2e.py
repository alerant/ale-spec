"""E2E — the end-to-end run: a single development cycle with the `claude` CLI, with Haiku, at low
effort, in a throwaway project built for the run.

The environment (`E2E/<pair>/env`): a copy of `tests/fixture/` → `git init` + initial commit → a
local bare repository as `origin` → the framework's installation (`install.sh --platform
claude … --sdd-mode isolated`) → the subagent frontmatters rewritten (`model: haiku`, `effort:
low`) → the `gh` stub (`tests/tools/gh`) at the front of `PATH`. Nothing is cached: every step of the
chain starts from the real output of the previous step; on failure the folder stays (the log names it).

Every step is a case (`E2E/<pair>/<step>`); a step waits for its parent to finish, a branch starts on
a copy of its fork point. The main session is `claude -p … --model haiku --effort low
--max-budget-usd <the remaining budget>`; the runner reads the models actually running from the CLI's
events (the main session and the subagents), and fails if any of them is not
`config.E2E_MODEL_ID`. The cost is the sum of the steps' `total_cost_usd`; there are two budgets: the
first attempts' (`config.E2E_BUDGET_USD`) covers the whole run, the step retries'
(`config.E2E_RETRY_BUDGET_USD`) is separate. `E2E/<pair>/total` sums up, also showing the two budgets'
costs separately.

Step retry: a step whose call completed but whose check is red runs once more —
restored from the copy made before the step (the whole workspace folder: the project, the remote
and the `gh` stub's state; and the step's `meta`), the preparation and the planted fault again, the call
from the retry budget. Not retried: a failed preparation, an exhausted budget, a `skip` and a
timeout. If the second attempt is red too, the step and the run are red; the attempts are in the step's
`details` (`attempts`).

`E2E/model-check` is token-free: it tries the model checker on a recorded event stream.
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

from . import deps, layout, matrix
from .cases import Case, Result
from .config import (E2E_BUDGET_USD, E2E_EFFORT, E2E_MODEL, E2E_MODEL_ID, E2E_RETRY_BUDGET_USD,
                     E2E_STEP_TIMEOUT, FIXTURE, HARD_DEADLINE_SECONDS, ROOT, TESTS)

ANSWERS = TESTS / "answers"
TOOLS = TESTS / "tools"
QUEUE = "e2e"
# All of `.alespec-requests/`: the installer's `.gitignore` (`!.alespec-requests/README.md`)
# would override a file-level exclusion (`.gitignore` is stronger than `info/exclude`), not the folder's.
FRAMEWORK_DIRS = (".claude/", ".alespec-env/", ".alespec-hooks/", ".alespec-secrets/", ".alespec-tls/",
                  ".alespec-issues/README.md", ".alespec-plugins/README.md", ".alespec-requests/",
                  ".alespec-docs/", ".ci/",
                  ".gitignore.alespec")
GIT_ENV = {"GIT_AUTHOR_NAME": "alespec-test", "GIT_AUTHOR_EMAIL": "alespec-test@example.invalid",
           "GIT_COMMITTER_NAME": "alespec-test", "GIT_COMMITTER_EMAIL": "alespec-test@example.invalid"}

PREAMBLE = {
    "en": ("This is a non-interactive test run of the framework: nobody can answer you. Do not ask "
           "questions and do not wait for approval — the answers you would ask for are below. If "
           "something is not covered, choose the framework's default, record the choice, and go on. "
           "Approve every confirmation step yourself. Do not start the next phase."),
    "hu": ("Ez a keret nem interaktív tesztfutása: senki nem tud válaszolni. Ne kérdezz, és ne várj "
           "jóváhagyásra — a válaszok, amelyeket kérdeznél, lent állnak. Ha valami nincs benne, válaszd "
           "a keret alapértelmezését, rögzítsd a választást, és menj tovább. Minden megerősítő lépést "
           "magad hagyj jóvá. A következő fázist ne indítsd el."),
}

# A transient provider/network error before the call did anything: retry after a pause.
TRANSIENT = re.compile(r"No route to host|Failed to load models|Error: \[internal\]|"
                       r"error sending request|status\s*5\d\d|rate limit|overloaded", re.IGNORECASE)
TRANSIENT_TRIES = 3
# Missing authentication: a justified `skip` — red without an exemption.
AUTH_MISSING = re.compile(r"not logged in|please (?:run .{0,20})?log ?in\b|no api key|"
                          r"authentication required|invalid api key|HTTP 401|status(?: code)? 401",
                          re.IGNORECASE)
# The CLI's own, locally produced messages (e.g. error, budget stop) — not a model call.
SYNTHETIC_MODELS = {"<synthetic>"}


# ── the steps ────────────────────────────────────────────────────────────────

@dataclass
class Step:
    """One step of the end-to-end run: a skill's run on its parent's output."""
    skill: str                        # the skill's source name (stem), e.g. `02-write-spec`
    after: str = ""                   # the parent step's name (empty: the environment)
    workspace: str = "main"           # the workspace (a branch's own copy)
    args: str = ""                    # the skill call's argument (`{cycle}` substituted)
    answers: str = ""                 # the answer sheet's name (`tests/answers/<name>.<lang>.md`)
    checks: list = field(default_factory=list)
    prepare: str = ""                 # the name of the preparation step before the run (`PREPARE`)
    variant: str = ""                 # a further step of the same skill: `<skill>.<variant>`

    @property
    def name(self):
        return f"{self.skill}.{self.variant}" if self.variant else self.skill


def gate(*cmd, expect=0):
    return {"type": "gate", "cmd": list(cmd), "expect": expect}


def file(path, exists=True):
    return {"type": "file", "path": path, "exists": exists}


def fld(path, name, status):
    return {"type": "field", "path": path, "field": name, "status": status}


def commit(subject):
    return {"type": "commit", "subject": subject}


def grep(path, pattern, present=True):
    return {"type": "grep", "path": path, "pattern": pattern, "present": present}


def cmd(*argv, expect=0, stdout=""):
    return {"type": "cmd", "cmd": list(argv), "expect": expect, "stdout": stdout}


def branch(pattern):
    return {"type": "branch", "pattern": pattern}


CLEAN = {"type": "clean"}

# The framework signals of the test artifact planted before `07` (the two ⚠ lines of `run-tests.py`, the closing
# commit's stop), in both languages — the `stream-json` output also carries the tool results.
RUN_LOG_SIGNALS = [r"k\S*ltek: tmp-out/run\.log", r"munkaf\S*ba \S*rt[^\"]{0,60}tmp-out/run\.log",
                   r"untracked files got into the validated code: tmp-out/run\.log",
                   r"wrote into the work tree[^\"]{0,60}tmp-out/run\.log",
                   r"commit nem viszi:[^\"]{0,40}tmp-out/run\.log", r"not taken by the commit:[^\"]{0,40}tmp-out/run\.log"]
# The fingerprint reasons of `skip` (`prr_run_fingerprint_changed`, `prr_run_untracked_left`), in both languages.
SKIP_FINGERPRINT_REASONS = [r"nem egyezik a HEAD k", r"amelyeket a commit nem vitt",
                            r"does not match the code of HEAD", r"that the commit did not take"]

# The current format of `conventions.md` — the framework's own value (`doc_parsers.CONVENTIONS_FORMAT`), not a
# hard-coded number: after a format bump the end-to-end run's `00` check would otherwise expect the old one.
CONVENTIONS_FORMAT = re.search(r"^CONVENTIONS_FORMAT\s*=\s*(\d+)",
                               (ROOT / "prompts/scripts/doc_parsers.py").read_text(encoding="utf-8"),
                               re.MULTILINE).group(1)

# The main chain (branch 1).
MAIN = [
    Step(skill="00-project-setup", answers="00-project-setup",
         checks=[file("conventions.md"), file("VERSION"),
                 grep("conventions.md", r"^\*\*{field:f_conventions_format}:\*\*\s*" + CONVENTIONS_FORMAT + r"\b"),
                 file(".alespec-plugins/instance/01-sonar-local/config.json"),
                 file(".alespec-plugins/instance/02-fake-check/config.json"),
                 gate("plugin-run.py", "--check", "02-fake-check"),
                 gate("run-tests.py", "--deploy-state", "--conventions", "conventions.md"),
                 gate("run-tests.py", "--lint", "--table-source", "conventions", "--conventions", "conventions.md"),
                 gate("conventions-check.py", "values", "--conventions", "conventions.md"),
                 commit(r"00-project-setup"), CLEAN]),
    # The central test run: it creates `test-runs/` (`00` gitignores it), so the rest of the
    # chain — the fix loop of `07`, the cycle end of `09` — runs on a real project's state. With an
    # existing, gitignored `test-runs/` the code fingerprint was once silently skipped
    # (2026-10-20, a project's cycle end): the chain now produces this situation by itself.
    Step(skill="run-tests", after="00-project-setup", args="unit",
         checks=[{"type": "glob", "path": "test-runs/unit/*/*/results.json", "min": 1},
                 cmd("git", "check-ignore", "-q", "test-runs"), CLEAN]),
    Step(skill="01-add-cycles", after="run-tests", answers="01-add-cycles",
         checks=[file("specs/roadmap.md"), fld("specs/roadmap.md", "f_status", "done"),
                 file("{cycle}"), commit(r"01-cycles"), CLEAN]),
    Step(skill="02-write-spec", after="01-add-cycles", answers="02-write-spec",
         checks=[fld("{cycle}/spec.md", "f_status", "ready_for_plan"),
                 grep("{cycle}/spec.md", r"^\*\*{field:f_gate}:\*\*[^\n]*--paths-only[^\n]*PASS"),
                 gate("analyze-gate-check.py", "{cycle}", "--temp-only"),
                 gate("analyze-gate-check.py", "{cycle}", "--paths-only"),
                 commit(r"02-spec"), CLEAN]),
    Step(skill="03a-write-code-plan", after="02-write-spec", answers="03a-write-code-plan",
         checks=[fld("{cycle}/plan.md", "f_status", "ready_for_test_plan"),
                 gate("analyze-gate-check.py", "{cycle}", "--plan-code-only"),
                 commit(r"03a-code-plan"), CLEAN]),
    Step(skill="03b-write-test-plan", after="03a-write-code-plan", answers="03b-write-test-plan",
         checks=[fld("{cycle}/plan.md", "f_status", "ready_for_tasks"),
                 gate("analyze-gate-check.py", "{cycle}", "--plan-only"),
                 commit(r"03b-test-plan"), CLEAN]),
    Step(skill="04-write-tasks", after="03b-write-test-plan", answers="04-write-tasks",
         checks=[fld("{cycle}/tasks.md", "f_status", "ready_for_implement"),
                 gate("analyze-gate-check.py", "{cycle}"),
                 commit(r"04-tasks"), CLEAN]),
    # Before `05` a task is missing (planted fault, `INJECT`): the fix loop runs.
    Step(skill="05-analyze", after="04-write-tasks", answers="05-analyze",
         checks=[file("{cycle}/analyze/analyze-report.md"),
                 grep("{cycle}/analyze/analyze-report.md", r"\*\*[^*\n]+:\*\*\s*`?PASS"),
                 gate("analyze-gate-check.py", "{cycle}", "--report-only"),
                 commit(r"05-analyze"), CLEAN]),
    Step(skill="06-implement", after="05-analyze", answers="06-implement",
         checks=[fld("{cycle}/tasks.md", "f_status", "ready_for_validate"),
                 file("{cycle}/test-report/implement/check-log.md"),
                 grep("src/textkit/__init__.py", r"def slugify\("),
                 cmd("python3", "-m", "unittest", "discover", "-s", "tests"),
                 commit(r"06-implement"), CLEAN]),
    # Before `07` the return value of `slugify` is broken, and an untracked artifact of an earlier test run
    # is in the working tree (`tmp-out/run.log` — planted faults, `INJECT`): it is in the green round's validated
    # code, the commit does not take it — a project's cycle end stopped on this.
    # The end state is strict (covered by `.gitignore`, untracked, clean working tree), and the step's
    # output has at least one framework signal: the ⚠ line of `run-tests.py` or the closing commit's stop.
    Step(skill="07-validate", after="06-implement", answers="07-validate",
         checks=[fld("{cycle}/spec.md", "f_status", "done"),
                 fld("{cycle}/plan.md", "f_status", "done"),
                 fld("{cycle}/tasks.md", "f_status", "done"),
                 file("{cycle}/test-report/validate/validation-report.md"),
                 gate("validate-gate-check.py", "{cycle}", "--folder", "validate", "--stage", "close",
                      "--conventions", "conventions.md"),
                 cmd("python3", "-m", "unittest", "discover", "-s", "tests"),
                 cmd("git", "check-ignore", "-q", "tmp-out/run.log"),
                 cmd("bash", "-c", "grep -l '\"status\": \"PASS\"' {cycle}/test-report/validate/round-*/plugins/validate_scan/02-fake-check/result.json"),
                 cmd("bash", "-c", "test -z \"$(git ls-files tmp-out)\""),
                 {"type": "output", "any": RUN_LOG_SIGNALS},
                 commit(r"07-validate"), CLEAN]),
    # The cycle end's doc-sync gate asks for the cycle's `doc-sync-plan.md`: its absence must be caught here (and
    # retried here), not at `09` / `09a`, where the step retry no longer makes up for the output of `08`.
    Step(skill="08-doc-sync", after="07-validate", answers="08-doc-sync",
         checks=[file("docs-generated/system-overview.md"), file("docs-generated/architecture.md"),
                 file("{cycle}/doc-sync-plan.md"),
                 grep("docs-generated/system-overview.md", r"textkit|slugify"),
                 # the starting point of the PR-less cycle end: the validation stands on today's main branch
                 gate("pr-round.py", "fresh", "{cycle}"),
                 commit(r"08-doc-sync"), CLEAN]),
    # The isolated closing: the roadmap closing BEFORE the merge, on the cycle's branch — the main branch's tip
    # is the merge commit itself, and the cycle's branch (the merge's second parent) already carries the closed roadmap.
    Step(skill="09-merge-deploy-test", after="08-doc-sync", answers="09-merge-deploy-test",
         checks=[branch(r"main"), grep("VERSION", r"^0\.2\.0$"),
                 grep("specs/roadmap.md", r"✅"), commit(r"09"),
                 cmd("git", "log", "-1", "--format=%s", stdout=r"09-merge"),
                 cmd("git", "show", "HEAD^2:specs/roadmap.md", stdout=r"✅"),
                 CLEAN]),
]

# Branches 2–7: each from the output of a main-chain step, in its own workspace.
BRANCHES = [
    # 2. the centralized closing: the state after `08` switched to a PR cycle end; the PR is opened by `09a`,
    # `09b` merges it on the output of `09a` (the stub's first PR: `1`).
    Step(skill="09a-create-pr", after="08-doc-sync", workspace="pr", args="{cycle}",
         answers="09a-create-pr", prepare="pr_mode",
         checks=[cmd("gh", "pr", "view", "1", "--json", "state", "--jq", ".state", stdout=r"OPEN")]),
    Step(skill="09b-merge", after="09a-create-pr", workspace="pr", args="{cycle}", answers="09b-merge",
         checks=[cmd("gh", "pr", "view", "1", "--json", "state", "--jq", ".state", stdout=r"MERGED"),
                 grep("specs/roadmap.md", r"✅"),
                 # `pr-round.py skip` does not stop on the difference between the validated and the committed code
                 {"type": "output", "any": [], "none": SKIP_FINGERPRINT_REASONS}]),
    # 3. the other path: quick-flow from the state after `00`, then its validation.
    # The entry of `validate-quick-flow` asks for the `**Validálási kategóriák:**` field of `spec-plan.md` (QF23): its
    # absence (for example a field written as a list item) must be caught here and retried here.
    Step(skill="quick-flow", after="00-project-setup", workspace="qf", answers="quick-flow",
         checks=[file("{cycle}/spec-plan.md"), file("{cycle}/tasks.md"),
                 grep("{cycle}/spec-plan.md", r"^\*\*{field:f_validation_categories}:\*\*[ \t]*\S"),
                 fld("{cycle}/tasks.md", "f_status", "ready_for_validate"),
                 gate("analyze-gate-check.py", "{cycle}", "--paths-only"),
                 grep("src/textkit/__init__.py", r"def title_case\("),
                 cmd("python3", "-m", "unittest", "discover", "-s", "tests"), CLEAN]),
    Step(skill="validate-quick-flow", after="quick-flow", workspace="qf", args="{cycle}", answers="07-validate",
         checks=[fld("{cycle}/tasks.md", "f_status", "done"),
                 {"type": "glob", "path": "{cycle}/test-report/validate/validation-report.md", "min": 1},
                 commit(r"validat|validál"), CLEAN]),
    # 4. the small path: one documentation word, one approval, commit and fast-forward to the main branch (the branch
    # deleted, the working tree clean); in the size guard's variant a too large change stops before writing code:
    # no commit, the change stays in the working tree, the closing message recommends quick-flow. Whether there was a
    # commit is shown by `HEAD` and `origin/main` (before the step the runner pushes `main`,
    # `sync_main`), not by the text of the `00` merge commit — the model picks that.
    Step(skill="small-change", after="00-project-setup", workspace="sc", answers="small-change",
         checks=[branch(r"main"), grep("README.md", r"Python 3\.9\+"),
                 cmd("bash", "-c", "git branch --list '*small-change*' | grep -q . && exit 1 || exit 0"),
                 cmd("bash", "-c", "test \"$(git rev-parse HEAD)\" != \"$(git rev-parse origin/main)\""),
                 CLEAN]),
    Step(skill="small-change", variant="size", after="00-project-setup", workspace="sc-size",
         answers="small-change-size",
         checks=[branch(r"main"),
                 cmd("bash", "-c", "test \"$(git rev-parse HEAD)\" = \"$(git rev-parse origin/main)\""),
                 cmd("bash", "-c", "test -n \"$(git status --porcelain README.md)\""),
                 {"type": "output", "any": [r"/as-quick-flow", r"/as-add-cycles"]}]),
    # 7. the support-code cycle: from the state after `00`; the `## Tesztelési segédkód` table of `conventions.md`
    # lists `mocks/**` (`support_mode`), the quick-flow changes only one `mocks/` file, and the validation
    # closes with a support-code round (only the quick tests) on PASS — the end-to-end run of the product-change decision.
    Step(skill="quick-flow", variant="support", after="00-project-setup", workspace="qf-support",
         answers="quick-flow-support", prepare="support_mode",
         checks=[file("{cycle}/spec-plan.md"), file("{cycle}/tasks.md"),
                 grep("{cycle}/spec-plan.md", r"^\*\*{field:f_validation_categories}:\*\*[ \t]*\S"),
                 fld("{cycle}/tasks.md", "f_status", "ready_for_validate"),
                 grep("mocks/fake_store.py", r"def delete\("),
                 cmd("python3", ".claude/scripts/run-tests.py", "--product-change", "{cycle}",
                     stdout=r"PRODUCT-CHANGE: no"),
                 CLEAN]),
    Step(skill="validate-quick-flow", variant="support", after="quick-flow.support", workspace="qf-support",
         args="{cycle}", answers="07-validate",
         checks=[fld("{cycle}/tasks.md", "f_status", "done"),
                 file("{cycle}/test-report/validate/validation-report.md"),
                 commit(r"validat|validál"), CLEAN]),
    # 6. the spec's external review (PR / MR): from the state after `01`, with the GitHub provider (`review_mode`).
    # `02` stops at the confirmation question (the draft is ready, no closing) → `create` opens a PR onto the
    # cycle's branch (the spec taken off the cycle branch first, so the PR shows it whole), the spec
    # `PR feldolgozás alatt`, the cycle locked → in the stub another user requests
    # changes (`review_changes`) → `process` interviews and writes the round into `spec-pr-result-1.md` → `02`
    # works it in on the review branch (fix commit and push, the phase does not close) → the other user approves
    # (`review_approve`) → `process` merges the PR, goes back to the cycle's branch and closes `02` there.
    Step(skill="02-write-spec", variant="review", after="01-add-cycles", workspace="review",
         answers="02-write-spec-review", prepare="review_mode",
         checks=[fld("{cycle}/spec.md", "f_status", ["draft", "open_questions"]),
                 gate("external-review-check.py", "can-create", "--cycle", "{cycle}")]),
    Step(skill="external-review-create", after="02-write-spec.review", workspace="review",
         answers="external-review-create",
         checks=[cmd("gh", "pr", "view", "1", "--json", "state", "--jq", ".state", stdout=r"OPEN"),
                 cmd("gh", "pr", "view", "1", "--json", "baseRefName", "--jq", ".baseRefName",
                     stdout=r"^feature/cycle-01-\S+(?<!--review-02)$"),
                 cmd("gh", "pr", "view", "1", "--json", "headRefName", "--jq", ".headRefName",
                     stdout=r"--review-02$"),
                 cmd("gh", "pr", "view", "1", "--json", "body", "--jq", ".body",
                     stdout=r"ne olvaszd be|do not merge it"),
                 file("{cycle}/spec-pr-result-1.md"),
                 fld("{cycle}/spec-pr-result-1.md", "f_status", "er_waiting"),
                 fld("{cycle}/spec.md", "f_status", "under_review"),
                 commit(r"02-review$"), commit(r"02-review \(PR #1\)$"),
                 # the removal (L40-D1): the cycle branch's tip is `02-review-start` without `spec.md`, and the
                 # PR's three-way diff is the whole `spec.md`, as a new file (every line added, none deleted)
                 cmd("bash", "-c", "b=$(gh pr view 1 --json baseRefName --jq .baseRefName) && "
                     "git log -1 --format=%s \"$b\" | grep -qE '02-review-start$' && "
                     "! git cat-file -e \"$b:{cycle}/spec.md\" 2>/dev/null && "
                     "git diff --numstat \"$b...HEAD\" -- {cycle}/spec.md | awk '$1>0 && $2==0 {n++} END {exit n!=1}'"),
                 cmd("bash", "-c", "python3 .claude/scripts/phase-commit.py --phase 02 --cycle {cycle} 2>&1 "
                     "| grep -qE 'nem zárhat|may not close'"),
                 cmd("bash", "-c", "python3 .claude/scripts/main-ahead-check.py --skill as-write-tasks "
                     "--cycle {cycle} 2>&1 | grep -qE 'külső review alatt áll|under external review'"),
                 cmd("git", "log", "-1", "--format=%s", stdout=r"02-review \(PR #1\)"),
                 branch(r".*--review-02"), CLEAN]),
    Step(skill="external-review-process", after="external-review-create", workspace="review", args="pr: 1",
         answers="external-review-process", prepare="review_changes",
         checks=[grep("{cycle}/spec-pr-result-1.md", r"^##\s+{sec:round}\s+1\b"),
                 grep("{cycle}/spec-pr-result-1.md", r"^\s*- \[ \] R\d+"),
                 fld("{cycle}/spec-pr-result-1.md", "f_status", "er_changes_requested"),
                 fld("{cycle}/spec.md", "f_status", "under_review"),
                 cmd("bash", "-c", "test \"$(git rev-parse HEAD)\" = \"$(git rev-parse @{u})\""),
                 CLEAN]),
    Step(skill="02-write-spec", variant="review-fix", after="external-review-process", workspace="review",
         answers="02-write-spec-review-fix",
         checks=[grep("{cycle}/spec-pr-result-1.md", r"^\s*- \[ \] R\d+", present=False),
                 grep("{cycle}/spec-pr-result-1.md", r"^\s*- \[x\] R\d+.*(bedolgozva|incorporated)"),
                 fld("{cycle}/spec-pr-result-1.md", "f_status", "er_waiting"),
                 fld("{cycle}/spec.md", "f_status", "under_review"),
                 branch(r".*--review-02"),
                 cmd("bash", "-c", "test \"$(git rev-parse HEAD)\" = \"$(git rev-parse @{u})\""),
                 cmd("bash", "-c", "test \"$(git log --format=%s @{u} | grep -c '02-review (PR #1)')\" -ge 2"),
                 CLEAN]),
    Step(skill="external-review-process", variant="close", after="02-write-spec.review-fix", workspace="review",
         args="pr: 1", answers="external-review-process-close", prepare="review_approve",
         checks=[fld("{cycle}/spec.md", "f_status", "ready_for_plan"),
                 fld("{cycle}/spec-pr-result-1.md", "f_status", "er_accepted"),
                 grep("{cycle}/spec-pr-result-1.md", r"^\s*- \[ \] R\d+", present=False),
                 cmd("gh", "pr", "view", "1", "--json", "state", "--jq", ".state", stdout=r"MERGED"),
                 cmd("git", "log", "-1", "--format=%s", stdout=r"02-spec$"),
                 branch(r"feature/cycle-01-[^-]\S*(?<!--review-02)"),
                 cmd("bash", "-c", "test -z \"$(git branch --list '*--review-02')\""),
                 cmd("bash", "-c", "test -z \"$(git ls-remote --heads origin '*--review-02')\""),
                 file("{cycle}/spec.md"), file("{cycle}/spec-pr-result-1.md"),
                 CLEAN]),
]

PREPARE = {}            # preparation steps: name → function(ctx, proj, meta, lang) — filled below
INJECT = {}             # planted faults: the step's name → function(ctx, proj, meta, lang) — filled below
LOOP_CHECKS = {}        # the loop's trace: the step's name → function(proj, meta, lang) -> problems — filled below


def all_steps():
    return MAIN + BRANCHES


def steps_by_name():
    return {s.name: s for s in all_steps()}


def selected_steps(selection):
    """The steps that run: by default all; for `--skill`, the named skills' steps with their ancestors."""
    by_name = steps_by_name()
    if not selection.skills:
        return list(all_steps())
    want = set()
    for s in all_steps():
        if s.skill in selection.skills:
            cur = s
            while cur is not None:
                want.add(cur.name)
                cur = by_name.get(cur.after)
    return [s for s in all_steps() if s.name in want]


# ── the model, the cost, the events ───────────────────────────────────────────

def parse_events(stdout):
    events = []
    for line in (stdout or "").splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                events.append(json.loads(line))
            except ValueError:
                pass
    return events


def models_used(events):
    """(model, where) pairs: the session start, every response (the subagents' too) and the closing
    summary's `modelUsage` — from the CLI, not from the model's self-report."""
    out = []
    for e in events:
        kind = e.get("type")
        if kind == "system" and e.get("model"):
            out.append((e["model"], f"system/{e.get('subtype', '')}"))
        elif kind == "assistant" and isinstance(e.get("message"), dict) and e["message"].get("model"):
            where = "subagent" if e.get("parent_tool_use_id") else "main session"
            out.append((e["message"]["model"], where))
        elif kind == "result":
            for m in (e.get("modelUsage") or {}):
                out.append((m, "result/modelUsage"))
    return [(m, w) for m, w in out if m not in SYNTHETIC_MODELS]


def model_problems(events, want):
    """The unexpected models (exact match); an empty list if every call is `want`."""
    bad = {}
    for model, where in models_used(events):
        if model != want:
            bad.setdefault(model, set()).add(where)
    return [f"not {want}: `{m}` ({', '.join(sorted(w))})" for m, w in sorted(bad.items())]


def result_event(events):
    for e in reversed(events):
        if e.get("type") == "result":
            return e
    return {}


class Budget:
    """A cost budget for the whole run (the first attempts' or the retries'); every call
    gets the remaining budget, divided evenly among the steps running in parallel."""

    def __init__(self, total):
        self.total = total
        self.spent = 0.0
        self.active = 0
        self._lock = threading.Lock()

    def start(self):
        with self._lock:
            self.active += 1
            return max(0.0, self.total - self.spent) / self.active

    def finish(self, cost):
        with self._lock:
            self.active -= 1
            self.spent += cost or 0.0

    @property
    def remaining(self):
        with self._lock:
            return max(0.0, self.total - self.spent)


# ── the run's shared state ───────────────────────────────────────────────────

class Run:
    """One end-to-end run: the workspaces, the steps' done flags, the budget, the results."""

    def __init__(self, lang, model):
        self.lang = lang
        self.model = model or E2E_MODEL
        self.dev_model = bool(model)
        self.budget = Budget(E2E_BUDGET_USD)
        self.retry_budget = Budget(E2E_RETRY_BUDGET_USD)
        self.root = None
        self.done = {}            # step name → threading.Event
        self.ok = {}              # step name → bool
        self.meta = {}            # workspace → {"cycle": …}
        self.steps = {}           # step name → {"cost": …, "seconds": …, "models": …}
        self._lock = threading.Lock()

    def event(self, name):
        with self._lock:
            return self.done.setdefault(name, threading.Event())

    def finish(self, name, ok):
        self.ok[name] = ok
        self.event(name).set()

    def ws(self, name):
        return self.root / name

    def proj(self, workspace):
        return self.ws(workspace) / "proj"

    def remote(self, workspace):
        return self.ws(workspace) / "origin.git"

    def fork(self, src, dst):
        """A branch's workspace is a copy of the fork point (the project and the remote together)."""
        shutil.copytree(self.ws(src), self.ws(dst), symlinks=True)
        run_git(["remote", "set-url", "origin", str(self.remote(dst))], cwd=self.proj(dst))
        self.meta[dst] = dict(self.meta.get(src, {}))


def run_git(args, cwd, check=True):
    import subprocess
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                       env={**os.environ, **GIT_ENV})
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


def exclude_framework(proj):
    """The framework's installed files never go into the project's repository (`.git/info/exclude`)."""
    excl = Path(proj) / ".git" / "info" / "exclude"
    excl.parent.mkdir(parents=True, exist_ok=True)
    lines = excl.read_text(encoding="utf-8").splitlines() if excl.is_file() else []
    excl.write_text("\n".join(lines + [d for d in FRAMEWORK_DIRS if d not in lines]) + "\n", encoding="utf-8")


def set_frontmatter(text, key, value):
    """One frontmatter key rewritten (a missing key goes to the end of the frontmatter)."""
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        raise RuntimeError("no frontmatter")
    body = m.group(1)
    rx = re.compile(rf"^{re.escape(key)}:.*$", re.MULTILINE)
    body = rx.sub(f"{key}: {value}", body, count=1) if rx.search(body) else body + f"\n{key}: {value}"
    return f"---\n{body}\n---\n" + text[m.end():]


def retarget_agents(proj, model, effort):
    """The installed subagents with the run's model and effort; the product's `models.json`
    does not change. Returns the number of rewritten files."""
    n = 0
    for path in sorted((Path(proj) / ".claude" / "agents").glob("*.md")):
        text = set_frontmatter(path.read_text(encoding="utf-8"), "model", model)
        path.write_text(set_frontmatter(text, "effort", effort), encoding="utf-8")
        n += 1
    return n


def build_env(ctx, run, workspace="main", extra_files=None, plugins=("command",)):
    """The environment: fixture copy, git, bare `origin`, installation, frontmatter rewrite. The live
    Testmo branch in its own workspace (`workspace`), with further files beside the fixture (`extra_files`:
    relative path → content, into the initial commit) and further plugin codes (`plugins`)."""
    run.root = Path(tempfile.mkdtemp(prefix=f"alespec-e2e-{run.lang}-"))
    proj, remote = run.proj(workspace), run.remote(workspace)
    ctx.log(f"[workspace: {run.root}]")
    shutil.copytree(FIXTURE, proj, ignore=shutil.ignore_patterns("__pycache__"))
    for rel, text in (extra_files or {}).items():
        (proj / rel).parent.mkdir(parents=True, exist_ok=True)
        (proj / rel).write_text(text, encoding="utf-8")
    run_git(["init", "-q", "-b", "main"], cwd=proj)
    exclude_framework(proj)
    run_git(["add", "-A"], cwd=proj)
    run_git(["commit", "-q", "-m", "fixture"], cwd=proj)
    run_git(["init", "-q", "--bare", "-b", "main", str(remote)], cwd=run.root)
    run_git(["remote", "add", "origin", str(remote)], cwd=proj)
    run_git(["push", "-q", "-u", "origin", "main"], cwd=proj)
    combo = matrix.Combo("claude", run.lang, run.lang)
    res = layout.install(combo, proj)
    ctx.log(res.stdout[-2000:] + ("\n[stderr]\n" + res.stderr[-2000:] if res.stderr else ""))
    if res.returncode != 0:
        raise RuntimeError(f"the installation failed (rc={res.returncode}): {res.stderr[-400:]}")
    # the trial check is an instance of the factory `command` plugin (`02-fake-check`: in the `00` step, per the answer sheet,
    # `./alespec plugin setup command --name fake-check --set … --yes`) — we install its code in the user's role
    pi = subprocess.run([str(ROOT / "install-plugin.sh"), *plugins, "--path", str(proj)], capture_output=True,
                        text=True, stdin=subprocess.DEVNULL, timeout=300, env=dict(os.environ, NO_COLOR="1"))
    ctx.log(pi.stdout[-1000:] + pi.stderr[-1000:])
    if pi.returncode != 0:
        raise RuntimeError(f"install-plugin {' '.join(plugins)} failed (rc={pi.returncode}): {pi.stderr[-400:]}")
    n = retarget_agents(proj, run.model, E2E_EFFORT)
    ctx.log(f"[{n} subagent: model: {run.model}, effort: {E2E_EFFORT}]")
    run.meta[workspace] = {"cycle": ""}


def answers_text(name, lang):
    p = ANSWERS / f"{name}.{lang}.md"
    return p.read_text(encoding="utf-8") if name and p.is_file() else ""


def build_prompt(step, lang, meta):
    args = step.args.replace("{cycle}", meta.get("cycle", ""))
    head = f"/{deps.skills()[step.skill].name}" + (f" {args}" if args else "")
    return "\n\n".join(p for p in (head, PREAMBLE[lang], answers_text(step.answers, lang)) if p)


# In a headless one-shot call the scheduling tools have no place: the model waited 20 minutes for a background
# subagent with `ScheduleWakeup`, and the step ran out of its budget (2026-10-20).
DISALLOWED_TOOLS = ("ScheduleWakeup", "CronCreate", "CronDelete", "Monitor", "RemoteTrigger")


def claude_argv(prompt, model, budget):
    return ["claude", "-p", prompt, "--dangerously-skip-permissions", "--output-format", "stream-json",
            "--verbose", "--model", model, "--effort", E2E_EFFORT, "--max-budget-usd", f"{budget:.2f}",
            "--disallowedTools", ",".join(DISALLOWED_TOOLS)]


def step_env():
    env = {**os.environ, **GIT_ENV}
    env["PATH"] = f"{TOOLS}:{env.get('PATH', '')}"
    # the Testmo token (the live branch runner's environment) is shut off from the model and the project's commands:
    # the trial project's plugin reads it from its own `.alespec-secrets/` file
    env.pop("TESTMO_TOKEN", None)
    return env


def call_claude(ctx, run, step, proj, meta, budget=None):
    """The skill's run from the given budget (by default the first attempts'); (CompletedProcess,
    events, cost, the budget received)."""
    budget = budget or run.budget
    prompt = build_prompt(step, run.lang, meta)
    ctx.log("[prompt]\n" + prompt)
    allowance = budget.start()
    cost = 0.0
    try:
        if allowance < 0.01:
            return None, [], 0.0, allowance
        argv = claude_argv(prompt, run.model, allowance)
        for attempt in range(TRANSIENT_TRIES):
            r = ctx.run(argv, cwd=proj, env=step_env(), timeout=E2E_STEP_TIMEOUT)
            events = parse_events(r.stdout)
            cost += float(result_event(events).get("total_cost_usd") or 0.0)
            if not TRANSIENT.search(r.stderr or "") or len(r.stdout or "") > 4000:
                break
            if attempt + 1 < TRANSIENT_TRIES:
                ctx.log(f"[E2E] transient error — retrying in {20 * (attempt + 1)} s")
                time.sleep(20 * (attempt + 1))
        return r, events, cost, allowance
    finally:
        budget.finish(cost)


# ── the checks ───────────────────────────────────────────────────────────────

def status_keys(lang):
    return json.loads((ROOT / "prompts/lang/status-keys.json").read_text(encoding="utf-8"))[lang]


def _field_value(text, label):
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(label) + r":\*\*[ \t]*(.+)$", text, re.MULTILINE | re.IGNORECASE)
    return m.group(1).strip().strip("`").strip() if m else None


def _expand(pattern, keys):
    pattern = re.sub(r"\{status:([a-z0-9_]+)\}", lambda m: re.escape(keys["status"][m.group(1)]), pattern)
    pattern = re.sub(r"\{field:([a-z0-9_]+)\}", lambda m: re.escape(keys["fields"][m.group(1)]), pattern)
    return re.sub(r"\{sec:([a-z0-9_]+)\}", lambda m: re.escape(keys["sections"][m.group(1)]), pattern)


def run_checks(ctx, step, lang, proj, meta, output=""):
    """The step's checks (gate, field, file, commit, clean working tree); the list of problems."""
    keys = status_keys(lang)
    cycle = meta.get("cycle", "")
    sdir = Path(proj) / layout.SCRIPTS_DIR["claude"]
    problems = []
    for chk in step.checks:
        kind = chk["type"]
        path = chk.get("path", "").replace("{cycle}", cycle)
        if kind == "file":
            if chk.get("exists", True) != (Path(proj) / path).exists():
                problems.append(f"{path}: {'missing' if chk.get('exists', True) else 'should not exist'}")
        elif kind == "glob":
            hits = list(Path(proj).glob(path))
            if len(hits) < chk.get("min", 1):
                problems.append(f"{path}: {len(hits)} hits (at least {chk.get('min', 1)} needed)")
        elif kind == "field":
            target = Path(proj) / path
            if not target.is_file():
                problems.append(f"{path}: missing")
                continue
            label = keys["fields"][chk["field"]]
            want = [keys["status"][s].lower() for s in
                    (chk["status"] if isinstance(chk["status"], list) else [chk["status"]])]
            got = (_field_value(target.read_text(encoding="utf-8"), label) or "").lower()
            if not any(got.startswith(w) for w in want):
                problems.append(f"{path}: `{label}` = {got!r} (expected: {' / '.join(want)})")
        elif kind == "gate":
            argv_ = [c.replace("{cycle}", cycle) for c in chk["cmd"]]
            script = sdir / argv_[0]
            argv_ = (["python3", str(script)] if script.suffix == ".py" else ["bash", str(script)]) + argv_[1:]
            r = ctx.run(argv_, cwd=proj, stdin_devnull=True, timeout=300)
            if r.returncode != chk.get("expect", 0):
                tail = " | ".join((r.stdout + r.stderr).strip().splitlines()[-3:])
                problems.append(f"{' '.join(chk['cmd'])}: rc={r.returncode} (expected {chk.get('expect', 0)}) — {tail[:300]}")
        elif kind == "commit":
            r = run_git(["log", "--all", "--format=%s", "-50"], cwd=proj, check=False)
            if not re.search(chk["subject"], r.stdout, re.MULTILINE):
                problems.append(f"no commit matching the pattern: {chk['subject']!r}")
        elif kind == "output":
            found = any(re.search(p, output, re.IGNORECASE) for p in chk["any"])
            if chk["any"] and not found:
                problems.append(f"not in the output: {' / '.join(chk['any'])}")
            for p in chk.get("none", ()):
                if re.search(p, output, re.IGNORECASE):
                    problems.append(f"in the output, although it must not be: {p}")
        elif kind == "grep":
            target = Path(proj) / path
            text = target.read_text(encoding="utf-8") if target.is_file() else ""
            hit = bool(re.search(_expand(chk["pattern"], keys), text, re.MULTILINE | re.IGNORECASE))
            if hit != chk.get("present", True):
                problems.append(f"{path}: {'no' if chk.get('present', True) else 'a'} match: {chk['pattern']!r}")
        elif kind == "cmd":
            r = ctx.run([c.replace("{cycle}", cycle) for c in chk["cmd"]], cwd=proj, stdin_devnull=True,
                        timeout=300, env=step_env())
            if r.returncode != chk.get("expect", 0):
                problems.append(f"{' '.join(chk['cmd'])}: rc={r.returncode}")
            elif chk.get("stdout") and not re.search(chk["stdout"], r.stdout):
                problems.append(f"{' '.join(chk['cmd'])}: the output does not match ({chk['stdout']!r}): "
                                f"{r.stdout.strip()[:120]!r}")
        elif kind == "branch":
            r = run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=proj, check=False)
            if not re.fullmatch(chk["pattern"], r.stdout.strip()):
                problems.append(f"the current branch {r.stdout.strip()!r} (expected: {chk['pattern']})")
        elif kind == "clean":
            r = run_git(["status", "--porcelain"], cwd=proj, check=False)
            dirty = [l for l in r.stdout.splitlines() if l.strip()]
            if dirty:
                problems.append(f"uncommitted change left: {', '.join(dirty[:5])}")
        else:
            problems.append(f"unknown check: {kind}")
    return problems


def find_cycle(proj):
    specs = Path(proj) / "specs"
    hits = sorted(p.name for p in specs.glob("cycle-*") if p.is_dir()) if specs.is_dir() else []
    return f"specs/{hits[-1]}" if hits else ""


# ── the preparation (before the step, on the parent's output) ───────────────

def _set_field(text, label, value):
    rx = re.compile(r"^(\s*[-*]?\s*\*\*" + re.escape(label) + r":\*\*)[ \t]*.*$", re.MULTILINE)
    if not rx.search(text):
        raise RuntimeError(f"no `{label}` field in conventions.md")
    return rx.sub(lambda m: f"{m.group(1)} {value}", text, count=1)


def _drop_notes(text, sections):
    """The italic explanatory lines (`_…_`) of the named sections are left out — after the switch to PRs
    they are no longer true (e.g. "PR submission: no → …")."""
    out, cur = [], None
    for line in text.splitlines(keepends=True):
        if line.startswith("## "):
            cur = line[3:].strip()
        if cur in sections and line.startswith("_") and line.rstrip().endswith("_"):
            continue
        out.append(line)
    return "".join(out)


def pr_mode(ctx, proj, meta, lang):
    """The project switches to a PR cycle end (GitHub, squash, the PR round can be skipped), `gh` is the
    stub. The change goes into the cycle's last commit (`--amend`): so the project is PR-based from the
    start, and the `conventions.md` change after `08-doc-sync` does not ask for a new docs round."""
    k = status_keys(lang)["fields"]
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
    text = _drop_notes(text, {"Merge strategy", "Review and merge"})
    conv.write_text(text, encoding="utf-8")
    run_git(["commit", "-q", "--amend", "--no-edit", "conventions.md"], cwd=proj)
    head = run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=proj).stdout.strip()
    run_git(["push", "-q", "-f", "-u", "origin", head], cwd=proj)


PREPARE.update({"pr_mode": pr_mode})


def review_mode(ctx, proj, meta, lang):
    """Preparing the spec's external review after `01`: the provider is GitHub (`gh` is the stub),
    squash, the `PR target branch` is `main` — the project after `00` has no remote provider, and without this
    `as-external-review-create` would refuse. The change goes into the `01` commit (`--amend`), and
    the cycle's branch goes up to the remote."""
    k = status_keys(lang)["fields"]
    conv = Path(proj) / "conventions.md"
    text = conv.read_text(encoding="utf-8")
    text = _set_field(text, k["f_provider"], "GitHub")
    text = _set_field(text, k["f_merge_type"], "squash")
    text = _set_field(text, "Repository URL", "https://github.com/alespec/fixture")
    text = _set_field(text, "Authentication", "`gh` CLI (GH_TOKEN)")
    text = _set_field(text, "PR target branch", "main")
    access = "Access test command" if "**Access test command:**" in text else "Access teszt parancs"
    text = _set_field(text, access, "gh repo view")
    text = _drop_notes(text, {"Merge strategy"})
    conv.write_text(text, encoding="utf-8")
    run_git(["commit", "-q", "--amend", "--no-edit", "conventions.md"], cwd=proj)
    head = run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=proj).stdout.strip()
    run_git(["push", "-q", "-f", "-u", "origin", head], cwd=proj)


REVIEW_CHANGES = {
    "hu": "Kérlek, a Definition of done-ba vegyél fel egy példát az egymás utáni elválasztókra is: "
          "`slugify(\"a---b\")` → `\"a-b\"`.",
    "en": "Please add an example for repeated separators to the Definition of done too: "
          "`slugify(\"a---b\")` → `\"a-b\"`.",
}


def _gh_as(ctx, proj, user, *argv):
    env = {**step_env(), "GH_STUB_USER": user}
    r = ctx.run(["gh", *argv], cwd=proj, env=env, stdin_devnull=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(f"gh {' '.join(argv)} ({user}): rc={r.returncode} — {(r.stderr or '')[-200:]}")
    return r


def review_changes(ctx, proj, meta, lang):
    """Before `process`: another user (`reviewer`) requests changes on the PR, with one
    concrete, decidable request."""
    _gh_as(ctx, proj, "reviewer", "pr", "review", "1", "--request-changes", "--body", REVIEW_CHANGES[lang])


def review_approve(ctx, proj, meta, lang):
    """Before the closing `process`: the other user approves the PR after its last commit — the merge is
    the process's."""
    _gh_as(ctx, proj, "reviewer", "pr", "review", "1", "--approve")


PREPARE.update({"review_mode": review_mode, "review_changes": review_changes, "review_approve": review_approve})


SUPPORT_WHY = {"hu": "a teszteléshez írt mock-tár", "en": "the mock store written for testing"}
SUPPORT_HEADER = {"hu": "| Glob | Miért |", "en": "| Glob | Why |"}
MOCK_STORE = ('"""Memóriában tartott kulcs-érték tár — a tesztek mockja (nem a termék része)."""\n\n\n'
              "class FakeStore:\n    def __init__(self):\n        self.data = {}\n\n"
              "    def put(self, key, value):\n        self.data[key] = value\n\n"
              "    def get(self, key):\n        return self.data.get(key)\n")


def support_mode(ctx, proj, meta, lang):
    """Preparing the support-code branch after `00`: the `## Tesztelési segédkód` table of `conventions.md` gets a single
    `mocks/**` row (in the template's empty table, or a missing section at the end), `mocks/fake_store.py`
    is created, both in one commit on `main`, and `main` goes up to the remote — so the quick-flow
    cycle's diff is only the `mocks/` file."""
    title = status_keys(lang)["sections"]["cv_support_code"]
    conv = Path(proj) / "conventions.md"
    text = conv.read_text(encoding="utf-8")
    table = f"{SUPPORT_HEADER[lang]}\n|---|---|\n| `mocks/**` | {SUPPORT_WHY[lang]} |\n"
    rx = re.compile(r"^## " + re.escape(title) + r"[ \t]*\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)
    m = rx.search(text)
    if m:
        body = m.group(1)
        notes = "".join(l for l in body.splitlines(keepends=True) if not l.lstrip().startswith("|"))
        notes = notes.rstrip("\n") + "\n\n" if notes.strip() else "\n"
        text = text[:m.start(1)] + notes + table + "\n" + text[m.end(1):]
    else:
        text = text.rstrip("\n") + f"\n\n## {title}\n\n" + table
    conv.write_text(text, encoding="utf-8")
    store = Path(proj) / "mocks" / "fake_store.py"
    store.parent.mkdir(parents=True, exist_ok=True)
    store.write_text(MOCK_STORE, encoding="utf-8")
    head = run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=proj).stdout.strip()
    if head != "main":
        raise RuntimeError(f"after `00` we are not on `main`: {head}")
    run_git(["add", "conventions.md", "mocks/fake_store.py"], cwd=proj)
    run_git(["commit", "-q", "-m", "test: mock-tár és a tesztelési segédkód táblája"], cwd=proj)
    run_git(["push", "-q", "origin", "main"], cwd=proj)


PREPARE.update({"support_mode": support_mode})


# ── the planted faults (the starters of the fix loops) ───────────────────────

TASK_ROW = re.compile(r"^- \[[ x]\] (T\d+)\b.*$", re.MULTILINE)
PLAN_ID = re.compile(r"\[(P-[A-Za-z0-9_-]+)\]")


def _gate(ctx, proj, *argv):
    script = Path(proj) / layout.SCRIPTS_DIR["claude"] / argv[0]
    return ctx.run(["python3", str(script), *argv[1:]], cwd=proj, stdin_devnull=True, timeout=300)


def drop_task(ctx, proj, meta, lang):
    """Before `05`: one task's row deleted from `tasks.md` — if there is one, the single task of a plan id
    (the gate's "ID without a task", `P4`), otherwise the last `[CHECK]` task (the coverage
    tables point to the nonexistent task). The mechanical gate must give `Must fix`."""
    cycle = meta.get("cycle", "")
    path = Path(proj) / cycle / "tasks.md"
    text = path.read_text(encoding="utf-8")
    rows = [(m, set(PLAN_ID.findall(m.group(0)))) for m in TASK_ROW.finditer(text)]
    uses = {}
    for _, ids in rows:
        for pid in ids:
            uses[pid] = uses.get(pid, 0) + 1
    single = [m for m, ids in rows if ids and any(uses[p] == 1 for p in ids)]
    checks = [m for m, _ in rows if "[CHECK]" in m.group(0)]
    single.sort(key=lambda m: "[CHECK]" not in m.group(0))
    victim = (single or checks[-1:] or [None])[0]
    if victim is None:
        raise RuntimeError(f"{cycle}/tasks.md: no task to delete — the fault cannot be planted")
    path.write_text(text[:victim.start()] + text[victim.end() + 1:], encoding="utf-8")
    ctx.log(f"[planted fault: deleted the {victim.group(1)} task — {victim.group(0)[:160]}]")
    r = _gate(ctx, proj, "analyze-gate-check.py", cycle)
    codes = sorted(set(re.findall(r"^G-\d+ \[([A-Z0-9]+)\]", r.stdout, re.MULTILINE)))
    ctx.log(f"[the gate: rc={r.returncode}, Must fix: {', '.join(codes) or '—'}]")
    if r.returncode == 0 or not codes:
        raise RuntimeError(f"the planted fault has no effect: analyze-gate-check rc={r.returncode}, without Must fix")
    run_git(["commit", "-q", "-am", "chore: tasks.md"], cwd=proj)


def break_return(ctx, proj, meta, lang):
    """Before `07`: the return value of `slugify` is upper case — the existing unit tests are to fail —, and
    after the commit an artifact of an earlier test run in the working tree: an untracked, not gitignored
    `tmp-out/run.log` (instead of an unplanned test — the review would rightly take that as `Must fix`)."""
    path = Path(proj) / "src" / "textkit" / "__init__.py"
    text = path.read_text(encoding="utf-8")
    m = re.search(r"^def slugify\(.*?(?=^\S|\Z)", text, re.MULTILINE | re.DOTALL)
    if not m:
        raise RuntimeError("src/textkit/__init__.py: no `slugify`")
    body, n = re.subn(r"^(\s+)return (.+?)\s*$", r"\1return (\2).upper()", m.group(0), flags=re.MULTILINE)
    if not n:
        raise RuntimeError("no `return` line in `slugify` — the fault cannot be planted")
    path.write_text(text[:m.start()] + body + text[m.end():], encoding="utf-8")
    ctx.log(f"[planted fault: {n} return line(s) of `slugify` with `.upper()`]")
    r = ctx.run(["python3", "-m", "unittest", "discover", "-s", "tests"], cwd=proj, stdin_devnull=True, timeout=300)
    if r.returncode == 0:
        raise RuntimeError("the planted fault has no effect: the unit tests are green")
    run_git(["commit", "-q", "-am", "refactor: slugify"], cwd=proj)
    if run_git(["check-ignore", "-q", "tmp-out/run.log"], cwd=proj, check=False).returncode == 0:
        raise RuntimeError("`tmp-out/` is already gitignored — the test artifact cannot be planted")
    (Path(proj) / "tmp-out").mkdir(exist_ok=True)
    (Path(proj) / "tmp-out" / "run.log").write_text("run\n", encoding="utf-8")
    ctx.log("[planted test artifact: tmp-out/run.log — untracked, not gitignored]")


INJECT.update({"05-analyze": drop_task, "07-validate": break_return})


# ── the loop's trace ─────────────────────────────────────────────────────────

def _blocks(text, level, title):
    """The blocks of level `level` titled `title` (title, body) up to the next title of the same level."""
    rx = re.compile(r"^" + "#" * level + r" +" + re.escape(title) + r"\s+(\d+)\b.*$", re.MULTILINE)
    heads = list(rx.finditer(text))
    nxt = re.compile(r"^#{1," + str(level) + r"} ", re.MULTILINE)
    out = []
    for h in heads:
        end = nxt.search(text, h.end() + 1)
        out.append((h.group(0), text[h.end():end.start() if end else len(text)]))
    return out


def analyze_loop(proj, meta, lang):
    """The loop of `05`: at least two iterations, the first with a `FAIL` result."""
    path = Path(proj) / meta.get("cycle", "") / "analyze" / "analyze-report.md"
    title = status_keys(lang)["sections"]["an_iteration"]
    blocks = _blocks(path.read_text(encoding="utf-8"), 3, title) if path.is_file() else []
    problems = []
    if len(blocks) < 2:
        problems.append(f"the fix loop did not run: {len(blocks)} `### {title}` block(s) (at least 2 needed)")
    elif "FAIL" not in blocks[0][1]:
        problems.append(f"the first `### {title}` block has no `FAIL`")
    return problems


def validate_loop(proj, meta, lang):
    """The loop of `07`: at least one failed round in the counter, at least two rounds in the report."""
    base = Path(proj) / meta.get("cycle", "") / "test-report" / "validate"
    title = status_keys(lang)["sections"]["round"]
    problems = []
    try:
        runs = json.loads((base / "failure-counter.json").read_text(encoding="utf-8")).get("runs", [])
    except (OSError, ValueError):
        runs = []
    if not any(str(r.get("result", "")).upper() == "FAIL" for r in runs):
        problems.append("the fix loop did not run: no failed round in failure-counter.json")
    report = base / "validation-report.md"
    blocks = _blocks(report.read_text(encoding="utf-8"), 2, title) if report.is_file() else []
    if len(blocks) < 2:
        problems.append(f"validation-report.md has {len(blocks)} `## {title}` block(s) (at least 2 needed)")
    return problems


LOOP_CHECKS.update({"05-analyze": analyze_loop, "07-validate": validate_loop})


def support_round(proj, meta, lang):
    """The support-code branch's validation: the last round of `validation-report.md` is a support-code round, `PASS`, and the round's
    `results.json` names only categories of the `gyors` type (no static step, no heavy test)."""
    keys = status_keys(lang)
    base = Path(proj) / meta.get("cycle", "") / "test-report" / "validate"
    report = base / "validation-report.md"
    title = keys["sections"]["round"]
    support = keys["status"].get("round_type_support") or ("segédkód-kör" if lang == "hu" else "support-code round")
    rx = re.compile(r"^## " + re.escape(title) + r" (\d+) — (.*)$", re.MULTILINE)
    heads = list(rx.finditer(report.read_text(encoding="utf-8"))) if report.is_file() else []
    if not heads:
        return [f"validation-report.md has no `## {title} N` block"]
    num, header = int(heads[-1].group(1)), heads[-1].group(2)
    problems = []
    parts = [p.strip().lower() for p in header.split(" — ")]
    if support.lower() not in parts:
        problems.append(f"the last round is not a support-code round: `{heads[-1].group(0).strip()}` (expected: `{support}`)")
    if not parts or "pass" not in parts[-1]:
        problems.append(f"the last round is not PASS: `{heads[-1].group(0).strip()}`")
    results = base / f"round-{num:02d}" / "results.json"
    try:
        entries = json.loads(results.read_text(encoding="utf-8")).get("results", [])
    except (OSError, ValueError):
        return problems + [f"{results.relative_to(proj)}: missing or unreadable"]
    if not entries:
        problems.append(f"{results.relative_to(proj)}: no category ran")
    heavy = [e.get("kategoria") for e in entries if not str(e.get("tipus", "")).lower().startswith("gyor")]
    if heavy:
        problems.append(f"{results.relative_to(proj)}: a non-quick category ran too: {', '.join(map(str, heavy))}")
    return problems


LOOP_CHECKS.update({"validate-quick-flow.support": support_round})


# ── the cases ────────────────────────────────────────────────────────────────

def sync_main(ctx, proj):
    """The user's role before the step: the unpushed commits of the local `main` to `origin`
    (`00` and `09` merge into `main`, but do not push; the next phase's branch-opening preflight
    then waits for the user by design — `push-first`)."""
    ahead = run_git(["rev-list", "--count", "origin/main..main"], cwd=proj, check=False)
    if ahead.returncode == 0 and ahead.stdout.strip() not in ("", "0"):
        run_git(["push", "-q", "origin", "main"], cwd=proj)
        ctx.log(f"[`main` pushed: {ahead.stdout.strip()} commit(s)]")


def _wait(ctx, run, name):
    """Waits for the parent to finish; `None` if green, otherwise the reason of the failure."""
    if not run.event(name).wait(timeout=ctx.remaining()):
        return f"did not run: `{name}` did not finish by the deadline"
    if not run.ok.get(name):
        return f"did not run: failed before it: `{name}`"
    return None


def _env_case(run):
    def go(ctx):
        try:
            if not shutil.which("claude"):
                run.finish("env", False)
                return Result("skip", "the `claude` CLI is not installed on this machine")
            build_env(ctx, run)
        except (RuntimeError, OSError) as exc:
            run.finish("env", False)
            return Result("fail", f"the environment cannot be built: {exc}")
        run.finish("env", True)
        return Result("pass", details={"workspace": str(run.root)})
    return go


def _step_case(run, step, forks):
    def go(ctx):
        parent = step.after or "env"
        blocked = _wait(ctx, run, parent)
        if blocked:
            run.finish(step.name, False)
            return Result("fail", blocked)
        ok = False
        snap = None
        try:
            snap = _snapshot(run, step)
            res = _attempts(ctx, run, step, snap)
            ok = res.status == "pass"
            if ok:
                for ws in forks:
                    run.fork(step.workspace, ws)
                    ctx.log(f"[fork: {ws} ← {step.workspace}]")
            else:
                ctx.log(f"[workspace kept: {run.ws(step.workspace)}]")
            return res
        finally:
            if snap is not None:
                shutil.rmtree(snap[0], ignore_errors=True)
            run.finish(step.name, ok)
    return go


def _snapshot(run, step):
    """The state before the step: the whole workspace folder (the project, the remote and the `gh` stub's
    state files beside it) under `run.root`, and the step's `meta`."""
    src = run.ws(step.workspace)
    dst = run.root / f"{step.workspace}.before"
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, symlinks=True)
    return dst, dict(run.meta.get(step.workspace, {"cycle": ""}))


def _restore(run, step, snap):
    """The state before the step restored — to the same path (the project's `origin` is an absolute path)."""
    src, meta = snap
    ws = run.ws(step.workspace)
    shutil.rmtree(ws)
    shutil.copytree(src, ws, symlinks=True)
    run.meta[step.workspace] = dict(meta)


def _attempt_info(res):
    d = res.details or {}
    return {"status": res.status, "reason": res.reason, "cost_usd": d.get("cost_usd", 0.0),
            "seconds": d.get("seconds", 0.0), "budget_given_usd": d.get("budget_given_usd"),
            "models": d.get("models", [])}


def _attempts(ctx, run, step, snap):
    """The first attempt; if the call completed but its check is red, one retry from the state before the
    step, from the retry budget. Returns the step's result, with the attempts."""
    first, retryable = _run_step(ctx, run, step, run.budget)
    if first.status != "fail" or not retryable:
        return first
    attempts = [_attempt_info(first)]
    if run.retry_budget.remaining < 0.01:
        ctx.log(f"[retry: not started — the retry budget is used up: "
                f"{run.retry_budget.spent:.2f} / {run.retry_budget.total:.2f} USD]")
        details = {**(first.details or {}), "attempts": attempts}
        run.steps[step.name] = details
        return Result("fail", f"{first.reason} (no retry started: the retry budget is used up)"[:400],
                      details=details)
    ctx.log(f"[retry: attempt 1 is red ({first.reason[:200]}) — the state before the step "
            f"restored, attempt 2 from the retry budget]")
    _restore(run, step, snap)
    second, _ = _run_step(ctx, run, step, run.retry_budget)
    attempts.append(_attempt_info(second))
    details = {**(second.details or {}),
               "cost_usd": round(sum(a["cost_usd"] for a in attempts), 4),
               "seconds": round(sum(a["seconds"] for a in attempts), 1),
               "models": sorted({m for a in attempts for m in a["models"]}),
               "budget_given_usd": attempts[0]["budget_given_usd"],
               "attempts": attempts}
    run.steps[step.name] = details
    if second.status == "pass":
        ctx.log("[retry: attempt 2 is green]")
        return Result("pass", details=details)
    return Result(second.status, f"attempt 2 is {second.status} too: {second.reason}"[:400], details=details)


def _run_step(ctx, run, step, budget=None):
    """One attempt; (result, retryable): retryable is a red check of a completed call —
    not a failed preparation, an exhausted budget or a `skip`."""
    budget = budget or run.budget
    retry = budget is not run.budget
    label = "the retry budget" if retry else "the cost budget"
    proj = run.proj(step.workspace)
    meta = run.meta.setdefault(step.workspace, {"cycle": ""})
    ctx.log(f"[project: {proj}]")
    try:
        sync_main(ctx, proj)
        if step.prepare:
            PREPARE[step.prepare](ctx, proj, meta, run.lang)
        if step.name in INJECT:
            INJECT[step.name](ctx, proj, meta, run.lang)
    except RuntimeError as exc:
        return Result("fail", f"the preparation failed: {exc}"), False
    started = time.monotonic()
    r, events, cost, allowance = call_claude(ctx, run, step, proj, meta, budget)
    seconds = time.monotonic() - started
    models = sorted({m for m, _ in models_used(events)})
    info = {"cost_usd": round(cost, 4), "seconds": round(seconds, 1), "models": models,
            "budget_given_usd": round(allowance, 2)}
    run.steps[step.name] = info
    if r is None:
        return Result("fail", f"{label} is used up: {budget.spent:.2f} / {budget.total:.2f} USD, "
                              f"before `{step.name}`", details=info), False
    text = (r.stderr or "") + (r.stdout or "")
    if r.returncode != 0 and AUTH_MISSING.search(r.stderr or ""):
        return Result("skip", "`claude` is not authenticated on this machine", details=info), False
    res = result_event(events)
    for e in events:
        if e.get("type") == "system" and e.get("subtype") == "init":
            ctx.log(f"[init: model={e.get('model')} " + " ".join(f"{k}={v}" for k, v in e.items()
                                                               if "effort" in k.lower()) + "]")
            break
    ctx.log(f"[cost: {cost:.4f} USD · {seconds:.0f} s · models: {', '.join(models) or '—'} · "
            f"budget received: {allowance:.2f} USD{' (retry)' if retry else ''} · result: {res.get('subtype')}]")
    meta["cycle"] = find_cycle(proj) or meta.get("cycle", "")
    problems = []
    exhausted = "budget" in str(res.get("subtype", "")) or budget.remaining <= 0
    if exhausted:
        problems.append(f"{label} is used up: {budget.spent:.2f} / {budget.total:.2f} USD, `{step.name}`")
    if run.dev_model:
        distinct = sorted({m for m, _ in models_used(events)})
        if len(distinct) > 1:
            problems.append(f"the calls' model is not uniform: {', '.join(distinct)}")
    else:
        problems += model_problems(events, E2E_MODEL_ID)
    if not events:
        problems.append(f"the CLI gave no event (rc={r.returncode}): {text.strip()[-200:]!r}")
    problems += run_checks(ctx, step, run.lang, proj, meta, output=r.stdout)
    if step.name in LOOP_CHECKS:
        problems += LOOP_CHECKS[step.name](proj, meta, run.lang)
    for p in problems:
        ctx.log("✗ " + p)
    if problems:
        return Result("fail", f"{len(problems)} check(s) failed — {problems[0]}"[:400], details=info), not exhausted
    return Result("pass", details=info), False


def _total_case(run, names):
    def go(ctx):
        for name in ["env"] + names:
            run.event(name).wait(timeout=ctx.remaining())
        spent, retry_spent = run.budget.spent, run.retry_budget.spent
        seconds = sum(s["seconds"] for s in run.steps.values())
        not_run = [n for n in names if n not in run.steps]
        retried = [n for n in names if len((run.steps.get(n) or {}).get("attempts", [])) > 1]
        details = {"cost_usd": round(spent, 4), "retry_cost_usd": round(retry_spent, 4),
                   "seconds": round(seconds, 1), "budget_usd": run.budget.total,
                   "retry_budget_usd": run.retry_budget.total, "retried": retried,
                   "steps": run.steps, "not_run": not_run,
                   "workspace": str(run.root) if run.root else None}
        ctx.log(json.dumps(details, indent=1, ensure_ascii=False))
        over = []
        if spent > run.budget.total:
            over.append(f"the cost budget is used up: {spent:.2f} / {run.budget.total:.2f} USD")
        if retry_spent > run.retry_budget.total:
            over.append(f"the retry budget is used up: {retry_spent:.2f} / {run.retry_budget.total:.2f} USD")
        if over:
            return Result("fail", "; ".join(over)
                                  + (f"; did not run: {', '.join(not_run)}" if not_run else ""), details=details)
        if all(run.ok.get(n) for n in ["env"] + names):
            if run.root:
                shutil.rmtree(run.root, ignore_errors=True)
            return Result("pass", details=details)
        bad = [n for n in names if not run.ok.get(n)]
        return Result("fail", f"{len(bad)} step(s) not green: {', '.join(bad)}"
                              + (f" — the workspace: {run.root}" if run.root else ""), details=details)
    return go


# A recorded event stream for the model checker's trial: the main session is Haiku, one subagent is not.
_FIXED_EVENTS = [
    {"type": "system", "subtype": "init", "model": E2E_MODEL_ID},
    {"type": "assistant", "parent_tool_use_id": None, "message": {"model": E2E_MODEL_ID}},
    {"type": "assistant", "parent_tool_use_id": "toolu_01", "message": {"model": "claude-sonnet-5"}},
    {"type": "assistant", "parent_tool_use_id": None, "message": {"model": "<synthetic>"}},
    {"type": "result", "subtype": "success", "total_cost_usd": 0.01,
     "modelUsage": {E2E_MODEL_ID: {}, "claude-sonnet-5": {}}},
]


def _model_check(ctx):
    bad = model_problems(_FIXED_EVENTS, E2E_MODEL_ID)
    ctx.log("\n".join(bad))
    clean = [e for e in _FIXED_EVENTS if "claude-sonnet-5" not in json.dumps(e)]
    stale = [{"type": "result", "modelUsage": {"claude-haiku-4-5-20251001": {}}}]
    problems = []
    if not bad or not all("claude-sonnet-5" in b for b in bad):
        problems.append(f"the `claude-sonnet-5` subagent did not fail with its name: {bad}")
    if model_problems(clean, E2E_MODEL_ID):
        problems.append(f"the clean Haiku stream failed: {model_problems(clean, E2E_MODEL_ID)}")
    if not model_problems(stale, E2E_MODEL_ID):
        problems.append("an unrewritten `claude-haiku-4-5-20251001` did not fail")
    return Result("fail", problems[0]) if problems else Result("pass")


def lang_of(selection):
    return getattr(selection, "e2e_lang", None) or "hu"


def cases(selection):
    if getattr(selection, "testmo_live", False):
        return live_cases(selection)
    out = [Case(id="E2E/model-check", layer="E2E", run=_model_check, timeout=60)]
    lang = lang_of(selection)
    pair = f"{lang}-{lang}"
    steps = selected_steps(selection)
    run = Run(lang, getattr(selection, "model", None))
    names = [s.name for s in steps]
    tag = {"langs": pair}
    out.append(Case(id=f"E2E/{pair}/env", layer="E2E", run=_env_case(run), queue=QUEUE,
                    timeout=HARD_DEADLINE_SECONDS, tags={**tag, "after": ""}))
    for s in steps:
        forks = sorted({b.workspace for b in steps if b.after == s.name and b.workspace != s.workspace})
        out.append(Case(id=f"E2E/{pair}/{s.name}", layer="E2E", run=_step_case(run, s, forks), queue=QUEUE,
                        timeout=HARD_DEADLINE_SECONDS,
                        tags={**tag, "skill": s.skill, "workspace": s.workspace,
                              "after": f"E2E/{pair}/{s.after or 'env'}"}))
    out.append(Case(id=f"E2E/{pair}/total", layer="E2E", run=_total_case(run, names), queue=QUEUE,
                    timeout=HARD_DEADLINE_SECONDS, tags={**tag, "after": "*"}))
    return out


def describe(selection):
    """The `--dry-run` lines: the main chain, the branches, the language pair, the model, the budget."""
    if getattr(selection, "testmo_live", False):
        return live_describe(selection)
    lang = lang_of(selection)
    steps = selected_steps(selection)
    model = getattr(selection, "model", None) or E2E_MODEL
    lines = [f"end-to-end run: {lang}-{lang} · model: {model}, effort: {E2E_EFFORT} (the subagents too) · "
             f"budget: {E2E_BUDGET_USD:.2f} USD for the whole run + {E2E_RETRY_BUDGET_USD:.2f} USD for "
             f"step retries"]
    main = [s.name for s in steps if s.workspace == "main"]
    lines.append("  1. main chain: " + " → ".join(main))
    for ws in sorted({s.workspace for s in steps} - {"main"}):
        chain = [s for s in steps if s.workspace == ws]
        lines.append(f"  branch `{ws}` (after `{chain[0].after}`): " + " → ".join(s.name for s in chain))
    return lines


# ── the live Testmo branch (`--testmo-live`) ─────────────────────────────────
# The `00`–`07` steps of the main chain in their own workspace (`testmo`), with their own answer sheets for `00` and
# `03b` (the `unit` category runs with a JUnit-writing runner, the `Formátum` cell of the run table is
# `junit`); before `01` two instances of `testmo` (`05-testmo-cases`, `06-testmo-results`) on the lab
# instance, the token into the trial project's `.alespec-secrets/` file; after `07` (with the planted fault, so
# with at least one failed round) the upload of the failed first round with `--stopped`, and the check on the
# Testmo API. The normal end-to-end run (`all_steps`) does not reach this: only the `--testmo-live` switch and
# `TESTMO_TOKEN` start it. Every Testmo object gets a run-id tag (`e2e-<UTC>`), the
# cases go into a parent folder of the same name.

TESTMO_WS = "testmo"
TESTMO_INSTANCE = "https://dt-demo.testmo.net"
TESTMO_PROJECT = 1
TESTMO_TOKEN_ENV = "TESTMO_TOKEN"
LIVE_ANSWERS = {"00-project-setup": "00-project-setup-testmo", "03b-write-test-plan": "03b-write-test-plan-testmo"}
LIVE_SKILLS = ("00-project-setup", "01-add-cycles", "02-write-spec", "03a-write-code-plan", "03b-write-test-plan",
               "04-write-tasks", "05-analyze", "06-implement", "07-validate")
LIVE_VERIFY = "testmo-verify"
JUNIT_RUNNER_PATH = "tests/junit_runner.py"
JUNIT_RUNNER = '''#!/usr/bin/env python3
"""A `unittest` futtatója JUnit XML kimenettel, függőség nélkül.

    python3 tests/junit_runner.py --out test-results/unit.xml [--start tests]

A tesztek a `unittest` felfedezésével futnak (a kimenet a konzolon is); a JUnit-fájl `classname`-je
`<modul>.<osztály>`, a `name`-je a teszt-metódus, a `time` másodpercben. Kilépő kód: 0 = minden zöld.
"""
import argparse
import os
import sys
import time
import unittest
import xml.etree.ElementTree as ET


class Result(unittest.TextTestResult):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.records, self._start = [], {}

    def startTest(self, test):
        self._start[test.id()] = time.perf_counter()
        super().startTest(test)

    def _add(self, test, status, text="", message=""):
        took = max(time.perf_counter() - self._start.get(test.id(), time.perf_counter()), 0.000001)
        self.records.append((test.id(), status, text, took, message))

    def addSuccess(self, test):
        super().addSuccess(test)
        self._add(test, "passed")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._add(test, "failure", self._exc_info_to_string(err, test), f"{err[0].__name__}: {err[1]}")

    def addError(self, test, err):
        super().addError(test, err)
        self._add(test, "error", self._exc_info_to_string(err, test), f"{err[0].__name__}: {err[1]}")

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self._add(test, "skipped", reason, reason)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--start", default="tests")
    args = ap.parse_args()
    suite = unittest.defaultTestLoader.discover(args.start)
    runner = unittest.TextTestRunner(verbosity=2, resultclass=Result)
    started = time.perf_counter()
    result = runner.run(suite)
    total = time.perf_counter() - started
    root = ET.Element("testsuites")
    s = ET.SubElement(root, "testsuite", name="unittest", tests=str(len(result.records)),
                      failures=str(len(result.failures)), errors=str(len(result.errors)),
                      skipped=str(len(result.skipped)), time=f"{total:.6f}")
    for tid, status, text, took, message in result.records:
        cls, _, name = tid.rpartition(".")
        tc = ET.SubElement(s, "testcase", classname=cls, name=name, time=f"{took:.6f}")
        if status in ("failure", "error"):
            el = ET.SubElement(tc, status, message=(message.splitlines() or [""])[0][:200])
            el.text = text
        elif status == "skipped":
            ET.SubElement(tc, "skipped", message=text)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    ET.ElementTree(root).write(args.out, encoding="utf-8", xml_declaration=True)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
'''


def live_tag():
    return "e2e-" + time.strftime("%Y%m%dt%H%M%Sz", time.gmtime())


def live_steps():
    """The `00`–`07` chain in the `testmo` workspace: a copy of the main chain's steps (with their checks),
    with own answer sheets for `00` and `03b`, with the Testmo preparation before `01`."""
    by_skill = {s.skill: s for s in MAIN}
    out, prev = [], ""
    for skill in LIVE_SKILLS:
        base = by_skill[skill]
        st = Step(skill=skill, after=prev, workspace=TESTMO_WS, args=base.args, variant="testmo",
                  answers=LIVE_ANSWERS.get(skill, base.answers), checks=list(base.checks),
                  prepare="testmo_mode" if skill == "01-add-cycles" else "")
        if skill == "00-project-setup":
            st.checks.insert(-2, grep("conventions.md", r"junit"))
        if skill == "03b-write-test-plan":
            st.checks.insert(-2, cmd("bash", "-c", "grep -l '\"status\": \"PASS\"' "
                                     "{cycle}/plugins/after_plan_test/05-testmo-cases/result.json"))
        out.append(st)
        prev = st.name
    return out


def _instance_config(mode, point, tag):
    return {"plugin": "testmo", "enabled": True, "run": [{"point": point, "priority": 50}], "teardown": [],
            "plugin_settings": {"mode": mode, "instance": TESTMO_INSTANCE, "project_id": str(TESTMO_PROJECT),
                                "token_env": TESTMO_TOKEN_ENV, "extra_tags": [tag], "folder_root": tag}}


def testmo_mode(ctx, proj, meta, lang):
    """Before `01`, on `main` after `00`: the two instances of `testmo` (`cases` on `after_plan_test`,
    `results` on `after_validate`) committed and pushed, the token into the trial project's
    `.alespec-secrets/` file (from the runner's environment, without output), and both instances' `check`."""
    token = os.environ.get(TESTMO_TOKEN_ENV, "")
    if not token:
        raise RuntimeError(f"{TESTMO_TOKEN_ENV} is not in the runner's environment")
    tag = meta.get("testmo_tag") or live_tag()
    meta["testmo_tag"] = tag
    names = (("05-testmo-cases", "cases", "after_plan_test"), ("06-testmo-results", "results", "after_validate"))
    for name, mode, point in names:
        d = Path(proj) / ".alespec-plugins" / "instance" / name
        d.mkdir(parents=True, exist_ok=True)
        (d / "config.json").write_text(json.dumps(_instance_config(mode, point, tag), indent=2) + "\n",
                                       encoding="utf-8")
    sec = Path(proj) / ".alespec-secrets"
    sec.mkdir(exist_ok=True)
    f = sec / "testmo.env"
    f.write_text(f"{TESTMO_TOKEN_ENV}={token}\n", encoding="utf-8")
    f.chmod(0o600)
    if run_git(["check-ignore", "-q", ".alespec-secrets/testmo.env"], cwd=proj, check=False).returncode != 0:
        raise RuntimeError(".alespec-secrets/ is not gitignored — the token must not get into the project")
    run_git(["add", *[f".alespec-plugins/instance/{n}/config.json" for n, _, _ in names]], cwd=proj)
    run_git(["commit", "-q", "-m", "chore: testmo plugin instances (live test run)"], cwd=proj)
    head = run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=proj).stdout.strip()
    run_git(["push", "-q", "origin", head], cwd=proj)
    sdir = Path(proj) / layout.SCRIPTS_DIR["claude"]
    for name, _, _ in names:
        r = ctx.run(["python3", str(sdir / "plugin-run.py"), "--check", name], cwd=proj, env=step_env(),
                    stdin_devnull=True, timeout=120)
        ctx.log(r.stdout[-600:] + r.stderr[-600:])
        if r.returncode != 0:
            raise RuntimeError(f"the check of {name} failed: {(r.stdout + r.stderr).strip()[-300:]}")
    ctx.log(f"[Testmo: two instances, tag and parent folder: {tag}]")


PREPARE.update({"testmo_mode": testmo_mode})
INJECT.update({"07-validate.testmo": break_return})
LOOP_CHECKS.update({"07-validate.testmo": validate_loop})


def _testmo_get(path):
    import urllib.request
    req = urllib.request.Request(f"{TESTMO_INSTANCE}/api/v1/{path}",
                                 headers={"Authorization": "Bearer " + os.environ.get(TESTMO_TOKEN_ENV, ""),
                                          "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8") or "{}")


def _testmo_all(path, params=""):
    out, page = [], 1
    while True:
        sep = "&" if "?" in path or params else "?"
        data = _testmo_get(f"{path}{'?' + params if params else ''}{sep}page={page}&per_page=100")
        out.extend(data.get("result") or [])
        if not data.get("next_page"):
            return out, data.get("expands") or {}
        page = data["next_page"]


def live_verify(proj, cycle, tag):
    """(problems, details): on the Testmo API with the run-id tag — the green run and the `· STOPPED`
    run, the number of cases is the number of the plan's `TS-NN` blocks, and at least one linked result."""
    problems, details = [], {"tag": tag}
    runs, _ = _testmo_all(f"projects/{TESTMO_PROJECT}/automation/runs", f"tags={tag}")
    details["runs"] = [{"name": r.get("name"), "source": r.get("source_id"),
                        "url": f"{TESTMO_INSTANCE}/automation/runs/view/{r.get('id')}"} for r in runs]
    stopped = [r for r in runs if str(r.get("name", "")).endswith("· STOPPED") and "round-01" in r.get("name", "")]
    green = [r for r in runs if re.fullmatch(r"cycle-\d+ · round-\d+", str(r.get("name", "")))]
    if not stopped:
        problems.append(f"no `· STOPPED` run from round-01 ({[r.get('name') for r in runs]})")
    if not green:
        problems.append(f"no green run named `cycle-NN · round-NN` ({[r.get('name') for r in runs]})")
    for r in runs:
        tags = [str(t).lower() for t in r.get("tags") or []]
        if "alespec" not in tags or tag not in tags:
            problems.append(f"the tags of the `{r.get('name')}` run: {tags}")
    # the `cases` mode runs at the closing of 03b: the yardstick is the plan of the 03b closing commit (a new `TS-NN`
    # of a later plan fix — the 05 loop, a drift — does not show up on the 03b instance; the documentation recommends
    # a further point for that)
    h = run_git(["log", "--all", "--format=%H", "--grep=03b-test-plan", "-1"], cwd=proj, check=False).stdout.strip()
    shown = run_git(["show", f"{h}:{cycle}/plan.md"], cwd=proj, check=False) if h else None
    text = shown.stdout if shown is not None and shown.returncode == 0 else \
        ((Path(proj) / cycle / "plan.md").read_text(encoding="utf-8") if (Path(proj) / cycle / "plan.md").is_file() else "")
    want = len(re.findall(r"^#### TS-\d+", text, re.MULTILINE))
    details["ts_blocks_now"] = len(re.findall(r"^#### TS-\d+", (Path(proj) / cycle / "plan.md").read_text(
        encoding="utf-8"), re.MULTILINE)) if (Path(proj) / cycle / "plan.md").is_file() else 0
    folders, _ = _testmo_all(f"projects/{TESTMO_PROJECT}/folders")
    root = next((f for f in folders if f.get("name") == tag and not f.get("parent_id")), None)
    child = next((f for f in folders if root and f.get("parent_id") == root.get("id")), None)
    cases = _testmo_all(f"projects/{TESTMO_PROJECT}/cases", f"folder_id={child['id']}")[0] if child else []
    details.update({"folder": f"{tag} / {child.get('name') if child else '—'}", "cases": len(cases),
                    "ts_blocks": want})
    if not child:
        problems.append(f"no cycle folder under the `{tag}` parent")
    elif not want or len(cases) != want:
        problems.append(f"the number of cases is {len(cases)}, that of the plan's TS-NN blocks {want}")
    linked = 0
    for r in green:
        tests, _ = _testmo_all(f"automation/runs/{r['id']}/tests")
        linked += sum(1 for t in tests if t.get("repository_case_ids"))
    details["linked_tests"] = linked
    if green and not linked:
        problems.append("none of the green run's results is linked to a test case")
    return problems, details


def _live_verify_case(run, after):
    def go(ctx):
        blocked = _wait(ctx, run, after)
        if blocked:
            run.finish(LIVE_VERIFY, False)
            return Result("fail", blocked)
        started = time.monotonic()
        proj, meta = run.proj(TESTMO_WS), run.meta.get(TESTMO_WS, {})
        cycle, tag = meta.get("cycle", ""), meta.get("testmo_tag", "")
        problems = []
        sdir = proj / layout.SCRIPTS_DIR["claude"]
        rd = f"{cycle}/test-report/validate/round-01"
        r = ctx.run(["python3", str(sdir / "plugin-run.py"), "--point", "after_validate", "--round-dir", rd,
                     "--stopped"], cwd=proj, env=step_env(), stdin_devnull=True, timeout=300)
        ctx.log(r.stdout[-1500:] + r.stderr[-800:])
        if r.returncode != 0 or "06-testmo-results (testmo, command): PASS" not in r.stdout:
            problems.append(f"the upload of the failed first round (`--stopped`): rc={r.returncode}")
        try:
            more, details = live_verify(proj, cycle, tag)
            problems += more
        except Exception as exc:  # noqa: BLE001 — a network error is a result of the run too
            details = {"tag": tag}
            problems.append(f"the Testmo API is not readable: {exc}")
        details.update({"cost_usd": 0.0, "seconds": round(time.monotonic() - started, 1), "models": []})
        run.steps[LIVE_VERIFY] = details
        ctx.log(json.dumps(details, indent=1, ensure_ascii=False))
        for p in problems:
            ctx.log("✗ " + p)
        run.finish(LIVE_VERIFY, not problems)
        if problems:
            return Result("fail", f"{len(problems)} check(s) failed — {problems[0]}"[:400], details=details)
        return Result("pass", details=details)
    return go


def _live_env_case(run):
    def go(ctx):
        try:
            if not shutil.which("claude"):
                run.finish("env", False)
                return Result("skip", "the `claude` CLI is not installed on this machine")
            build_env(ctx, run, TESTMO_WS, extra_files={JUNIT_RUNNER_PATH: JUNIT_RUNNER},
                      plugins=("command", "testmo"))
            run.meta[TESTMO_WS]["testmo_tag"] = live_tag()
        except (RuntimeError, OSError) as exc:
            run.finish("env", False)
            return Result("fail", f"the environment cannot be built: {exc}")
        run.finish("env", True)
        return Result("pass", details={"workspace": str(run.root), "tag": run.meta[TESTMO_WS]["testmo_tag"]})
    return go


def live_cases(selection):
    lang = lang_of(selection)
    pair = f"testmo-{lang}-{lang}"
    steps = live_steps()
    run = Run(lang, getattr(selection, "model", None))
    names = [s.name for s in steps] + [LIVE_VERIFY]
    tag = {"langs": f"{lang}-{lang}"}
    out = [Case(id=f"E2E/{pair}/env", layer="E2E", run=_live_env_case(run), queue=QUEUE,
                timeout=HARD_DEADLINE_SECONDS, tags={**tag, "after": ""})]
    for s in steps:
        out.append(Case(id=f"E2E/{pair}/{s.name}", layer="E2E", run=_step_case(run, s, []), queue=QUEUE,
                        timeout=HARD_DEADLINE_SECONDS,
                        tags={**tag, "skill": s.skill, "workspace": s.workspace,
                              "after": f"E2E/{pair}/{s.after or 'env'}"}))
    out.append(Case(id=f"E2E/{pair}/{LIVE_VERIFY}", layer="E2E", run=_live_verify_case(run, steps[-1].name),
                    queue=QUEUE, timeout=HARD_DEADLINE_SECONDS, tags={**tag, "after": f"E2E/{pair}/{steps[-1].name}"}))
    out.append(Case(id=f"E2E/{pair}/total", layer="E2E", run=_total_case(run, names), queue=QUEUE,
                    timeout=HARD_DEADLINE_SECONDS, tags={**tag, "after": "*"}))
    return out


def live_describe(selection):
    lang = lang_of(selection)
    model = getattr(selection, "model", None) or E2E_MODEL
    return [f"live Testmo branch: {lang}-{lang} · model: {model}, effort: {E2E_EFFORT} · budget: {E2E_BUDGET_USD:.2f} USD "
            f"+ {E2E_RETRY_BUDGET_USD:.2f} USD for retries · Testmo: {TESTMO_INSTANCE}, project {TESTMO_PROJECT}",
            "  chain: " + " → ".join(s.name for s in live_steps()) + f" → {LIVE_VERIFY}",
            "  answer sheets: " + ", ".join(f"{v}.{lang}.md" for v in LIVE_ANSWERS.values())]
