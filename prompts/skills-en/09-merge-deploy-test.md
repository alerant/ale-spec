---
phase: 09
name: as-merge-deploy-test
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md status: <status:done>"
  - "specs/cycle-NN-<name>/plan.md status: <status:done> (a quick-flow cycle has no plan.md)"
  - "specs/cycle-NN-<name>/spec.md status: <status:done> (in a quick-flow cycle: spec-plan.md)"
  - "specs/cycle-NN-<name>/test-report/validate/validation-report.md — the last closed round is a green full round, and its table has no open Must fix (the review gate of 07)"
  - "conventions.md `## <sec:cv_review_and_merge>` — `PR submission: no` (otherwise STOP)"
output:
  - "specs/cycle-NN-<name>/test-report/dev-test/ — the evidence of the dev test, if there is a deploy section (results.json, the test reports, deploy-log.md; on failure failed-validation-NN.md)"
  - "specs/cycle-NN-<name>/cycle-status.md — generated cycle status"
  - "Merged cycle branch (local merge according to the Merge strategy of conventions.md)"
  - "specs/roadmap.md — the cycle marked as closed"
prev: as-doc-sync
next: as-write-spec
scripts:
  - "scripts/version-bump.py — bumping VERSION before the deploy; --restore on failure"
  - "scripts/run-tests.py — the dev test from the machine table of the plan (--phase dev-test), in a quick-flow cycle from the project-level table"
  - "scripts/report-gate-check.py — the report artifacts of the dev test (TR3)"
  - "scripts/failed-validation.py — the number and the closing of the dev-test failure description (--folder dev-test)"
  - "scripts/pr-round.py — the verdict of the fix loop of the dev test (verdict --folder dev-test) and the failure description of ds22 (describe)"
  - "scripts/ds22-gate-check.py — the gate of the generated documentation after a fix of the loop"
  - "scripts/notify.py — notification on failure"
  - "scripts/cycle-status.py — the generated cycle-status.md (--write)"
  - "scripts/drift-check.py — the gate of a pending drift and the check of the incorporation"
  - "scripts/contract-guard.py — whether a cell of the machine table fixed in place really is mechanical"
shared:
  - "shared/drift.md"
  - "shared/list-format.md"
---
# 09 — Merge, deploy and dev test (isolated path, without a PR)
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/drift.md#drift-gate -->

---

We develop software in spec driven development. The development is split into cycles. Every cycle is an independently developable, independently testable part of the whole implementation.

This is **phase 9 of the process (0–9)**: 0-init · 1-cycles · 2-spec · 3-plan · 4-tasks · 5-analyze · 6-implement · 7-validate (tests + review) · 8-doc-sync · **9-merge-deploy-test ←**.

> **The code review is NOT in this phase (RV1).** The `as-reviewer` subagent and the self-healing review loop moved into the **`07-validate`** phase. By the time you get here the review is already clean — in this skill the *review* is the **human approval** (RD8), not one more agent run.

> **🔴 Without a PR the cycle closes with the dev test — and there is no pre-merge test round.** This path is meant for a POC, an experimental or a single-developer project: the quality gate is the local `07` (the validation), and a second test round before the merge adds no new information. If `conventions.md` has a **deploy section** (`## <sec:cv_deploy>`), the cycle is deployed to the test environment **before** the merge, and the dev test runs there — from the merged and version-bumped cycle branch, so it measures exactly what lands. The merge comes only after a green dev test; on a failure `main` stays **untouched**. Without a deploy section the cycle is merged after the version bump. If a project wants more checks, the PR path is for it (`PR submission: yes`).

---


<!-- INCLUDE:shared/list-format.md -->

## <field:f_prerequisite>

0. **Cycle identification:** if the user gave a cycle/file, use that; otherwise offer the newest `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before moving on. **In a quick-flow cycle** (the folder has `spec-plan.md` and no `plan.md`) the folder is `specs/cycle-NN_quick-flow_<cycle-name>/`, and the branch of the cycle follows it: substitute this in the commands below.

1. **`conventions.md` existence check:** read `conventions.md` in the project root — the `## <sec:cv_merge_strategy>`, the `## <sec:cv_review_and_merge>` and (if present) the `## <sec:cv_deploy>` section. If the file does not exist, STOP — go back to phase `00`.

1.b **🔴 Topology gate — the only hard enforcement in this family.** The `PR submission` field of the `## <sec:cv_review_and_merge>` section decides:
   - **`no`** → this is the right skill, go on.
   - **`yes`** → **STOP, error.** This skill may only be used in the PR-less (single-step) mode: <!-- INCLUDE:lang/09-merge.md#pr-kotelezo --> Do not bypass the PR — code pushed onto `main` cannot be taken back afterwards, and bypassing the PR is a **policy violation**, not a matter of convenience.
   - **`n/a` (No-VCS project, BD11)** → in this project the cycle closes after `08-doc-sync`: no skill of the merge family runs. Say so; **before closing the roadmap entry** bump the version: `python3 <platform-scripts-mappa>/version-bump.py specs/cycle-NN-<cycle-name> --no-vcs` (it steps from the local `VERSION`; the `version-bump.json` trace written into the cycle folder protects against a double bump; `exit 1`/`2` → STOP, as in step 2/b). Then close the cycle on the roadmap and stop.

2. **Working-tree check:** run `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> You work on the cycle's **own feature branch**; switching to the main branch happens later, in the Merge step, after the user's confirmation (RD8) — do not switch here.

2.b **Worktree situation (W1):** this phase switches to the main branch, so **it has to run in the worktree that contains `main`**. Check:

   ```bash
   git worktree list
   git rev-parse --git-common-dir     # if it is not `.git`, we are in a linked worktree
   ```

   - **A single worktree** → nothing to do, the steps below are fine as they are.
   - **We are in a linked worktree** → **STOP.** `git switch main` would be refused here ("already used by worktree"). The `06`–`09` stretch runs in the **main** worktree: the cycle has to be moved back there (`git worktree remove ../<cycle-worktree>`, then `git switch feature/cycle-NN-<cycle-name>` in the main worktree) and continued from there. Commit the uncommitted content first — do **not** use `--force`.
   - **There is ANOTHER worktree on a `cycle-*` branch** → that is a cycle being planned in parallel. It does **not** block the merge (the other cycle is at `05` at most), but say so after the merge: before `06` the other cycle has to bring in the fresh `main` and rerun `05` (PW2).

3. **Status gate:** on a PASS the validation sets the status of the cycle's documents to `<status:done>`. Check:
   - the status of `tasks.md`: `<status:done>` — and **no `[validate-loop]` marker** on it (the marker means a stuck loop)
   - in the full flow the status of `plan.md` and `spec.md` is also `<status:done>` (in a quick-flow cycle this point is skipped: there the status of `tasks.md` is the entry gate)

   If any of them is not `<status:done>`, the validation has not run successfully — go back to phase `07` (in a quick-flow cycle: `/as-validate-quick-flow`).

4. **Review gate (RV1):** `validate-gate-check.py specs/cycle-NN-<cycle-name> --review-only` gives `exit 0`: the last closed round of the validation report is a full round, its review exists (`test-report/validate/round-NN/code-review.md`), and the "<sec:round_findings>" table of the round has no open `<status:must_fix>`. If not, the review gate of 07 has not closed — **STOP**, go back to phase `07`. **Do not merge without a review**, and do not run the review here "quickly": that is the job of 07, with its own fixing loop and stopping limits.

5. **Doc-sync gate (full flow only):** the `08-doc-sync` phase must have run on the validated code. Check that the `doc-sync-plan.md` of the cycle exists, has no unfinished `[ ]` item, has no open `doc-sync-questions.md` question, and the DS22 gate was green. If this is not true, go back to the `08-doc-sync` phase.

---

## Your task

Closing the cycle takes **five steps, in a fixed order**:

1. **Pre-merge doc-sync check** (DS23.2) — has code changed since `08` (in a quick-flow cycle skipped: there is no doc-sync).
2. **Integration update:** **bringing the main branch into the cycle branch** (rebase or merge, W2/RM5), then the **version bump** (`version-bump.py`).
3. **Deploy to the test environment and dev test** — only if `conventions.md` has a deploy section: confirmation → deploy → health check → dev test → evidence into the `test-report/dev-test/` folder; on a failure a **fix loop** (the validating skill into the `dev-test/` folder), then deploy and dev test again.
4. **Merge** after a mandatory user confirmation (RD8), then **deleting the cycle branch**. <!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->
5. **Roadmap closing** and the generated `cycle-status.md`.

> **🔴 The order is not interchangeable.** The deploy and the dev test run **before** the merge, from the cycle branch. Done the other way round, at the moment of a failure the whole diff of the cycle would already sit on `main`, and carrying the fix back would be a **second** merge. This way, on a failure `main` stays **untouched**, the test environment goes back to the previous version, the fix goes on the cycle branch, and the merge happens once.

**A failure of the dev test starts a fix loop** (on the pattern of the PR round): the validating skill (`/as-validate`, in a quick-flow cycle `/as-validate-quick-flow`) runs into the `test-report/dev-test/` folder, with its own fixing agents and shared counter — this skill itself starts no subagent. The manual way back (failure description → the receiving phase → `07` → `08` → here) comes only after the loop ran out, a non-fixable case or an environment error. For every other failing check (the gates of the doc-sync, the review, the merge) routing back stays.

---

## 1. Pre-merge doc-sync check (DS23.2)

_In a quick-flow cycle this step is skipped — jump to step 2._

The `08-doc-sync` and the review gate of `07` are **independent gates**. The as-reviewer gives code items only (per round, `test-report/validate/round-NN/code-review.md`); the correctness of the generated documentation is guaranteed by the DS22 gate of `08-doc-sync` itself.

1. **Has code changed since the closing commit of `08-doc-sync`?**
   ```bash
   BASE=$(git log --format=%H -1 --grep="^cycle-NN: 08-doc-sync")
   git diff --name-only "$BASE" HEAD
   ```
   - If **not** (an empty list, or only paths under `specs/`), there is nothing to do.
   - If **yes**, restart `08-doc-sync` on the final code:
     ```text
     /as-doc-sync input: @specs/cycle-NN-<cycle-name>
     ```
2. Wait until the DS22 gate of `08-doc-sync` is green, there is no open `doc-sync-questions.md` question, and every item of `doc-sync-plan.md` is ticked.
3. After the doc-sync has run, come back here.

It is **forbidden** to manufacture any code finding here or to turn the doc-sync into a review: code → the review gate of `07`; documentation → `doc-sync-plan.md` / `doc-sync-questions.md` + the DS22 gate.

---

## 2. Integration update — bringing the main branch into the cycle branch (W2 / RM5)

The green tests of `07` and the docs of `08` were made **on the base** the cycle branch forked from. If the main branch has moved on in the meantime, the merge would create a **combination that has never been tested**:

```bash
git fetch origin
git log --oneline HEAD..origin/main
```

_In a remote-less (local-only) repository work with the local `main` instead of `origin/main`, without `git fetch`. In place of `main` goes the **<field:f_main_branch>** field of the `## <sec:cv_git_conventions>` section of `conventions.md`._

_The command **deliberately has no `$( )` substitution**: `HEAD..origin/main` gives the same commit set as the `merge-base` form, but several CLIs (e.g. Antigravity/Gemini) do not let command substitution be allowlisted for security reasons — such a line would ask for permission on every run._

- **Empty list → the main branch has NOT moved on.** There is nothing to bring in: `07` measured exactly this code. Go on with step 2/b.
  - _(Cross-check: does the main-branch SHA in the **<field:f_analyzed_state>** field of `analyze-report.md` show the same — if not, `05` closed on an older base, and the revalidation rule below applies.)_
- **Not empty → the main branch has to be brought into the cycle branch:**

1. **Bringing in** (the same mechanics as step BR1 of `05`). The choice is not a matter of taste:
   - the branch is **not pushed** (`git rev-parse --verify origin/feature/cycle-NN-<cycle-name>` gives an error) → `git rebase origin/main` (linear history; the `cycle-NN: <phase>` commit messages survive, so the `git log --grep` based searches work),
   - the branch **is pushed** → `git merge origin/main` into the cycle branch (the rebase would need a force-push).
   - On a conflict the rules of *Handling a merge conflict* below apply — do **not** resolve the generated docs (`docs-generated/`) and `specs/test-conventions.md` by hand: rerunning `08` restores them.
2. **Revalidation against the brought-in base.** BEFORE bringing in, note the tip of the cycle branch (`PRE=$(git rev-parse HEAD)`), then look at what came in: `git diff --name-only "$PRE" HEAD`. By the kind of the hits:
   - **source code or tests changed** → **STOP**, back to `07` on the fresh base (`/as-validate`, in a quick-flow cycle `/as-validate-quick-flow`). There is no pre-merge test round on this path, so the code merged with the fresh base has to be measured by the local validation; after its PASS come back here.
   - **only `docs-generated/`, `conventions.md` or `specs/test-conventions.md` changed** → **STOP**, back to `08`. After a green DS22 gate come back here.
   - **only the `specs/cycle-MM-*/` folders of other cycles changed** → nothing to do, go on with step 2/b.

**Do not ask for a separate permission to bring it in** (you work on the cycle's own branch, it is not destructive) — but **always say so** when you route back to `07`/`08`, because that is a phase change.

**The branch stated — the evidence line.** In one line you record which branch ran: `not moved` (empty list) · `only other cycles` (with the range brought in: `<PRE>..<HEAD>`) · `sent back to 07` / `sent back to 08` (with the range brought in). The line of `not moved` and `only other cycles` goes into the deploy log (`deploy-log.md`, the *Main-branch check* part, if there is a deploy) and into the closing message; sending back is a **STOP** before the deploy (no `deploy-log.md` is made then), so its line — with the range brought in and the command — goes into the STOP message. This way it shows afterwards on what base the dev test and the merge ran.

## 2/b. Version bump — BEFORE the deploy

The cycle produces exactly **one** version. The bump happens **after** bringing in the main branch and **before** the deploy — so the version that lands is the one that goes onto the test environment, and the tag of the package is the bumped `VERSION`. **A single script call**:

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/version-bump.py specs/cycle-NN-<cycle-name> --base origin/main
```

_In a remote-less repository `--base main`; in place of `main` goes the `<field:f_main_branch>` field._

- **The target is always computed from the `VERSION` of `main`, not from the working tree** — so a rerun (e.g. after fixing a dev test) never bumps twice. The step type: a `major` value of the **<field:f_version_step>** field of `plan.md` (in a quick-flow cycle `spec-plan.md`) → `MAJOR`; the `bugfix-for-NN` part of the cycle name → `PATCH`; otherwise `MINOR`.
- **`exit 0`** → `VERSION` and the files modified by the **<field:f_version_sync_command>** of the `## <sec:cv_versioning>` section of `conventions.md` are in the working tree; the `CHANGED` lines of the output list them, together with the `version-bump.json` trace written into the cycle folder. **Commit it now, onto the cycle branch** — so the deploy installs a committed state, and the deploy log records the identifier of this commit:
  ```bash
  git add VERSION specs/cycle-NN-<cycle-name>/version-bump.json <the files of the CHANGED lines>
  git commit -m "cycle-NN: 09 - version <X.Y.Z>"
  ```
- **`exit 1`** → the sync command failed, and the script **reverted** the bump. **STOP** with the output: the deploy and the merge do not run, `main` is untouched. Fix the command (changing `conventions.md` is part of the cycle, GC1), and rerun this step.
- **`exit 2`** → there is no `VERSION` on `main`, it is not a semver form, or the <field:f_version_step> value is unknown — **STOP** with the text of the error (`VERSION` is created by `00`).

---

## 3. Deploy to the test environment and dev test

**The state of the deploy section decides — read from one place:** `python3 <platform-scripts-mappa>/run-tests.py --deploy-state --conventions conventions.md` (`exit 2` → the section is incomplete or contradicts itself: STOP, with the printed error and the command in it). The five values of the **<field:f_deploy_state>** go to three branches:
- **`ready`** → steps 3/a–3/e below run. Note two lines of the output: **<field:f_deploy_diagnostics>** (the diagnostics of the failure branch, or that it is not set) and the **last successful deploy** line (the `DEPLOY_LAST_SUCCESS` trace of `.alespec-env/deploy.env`; if it is "not run yet", this is the **first run** of the deploy chain).
- **`undecided` · `needed` · `planned`** → the remote deploy is not ready yet (we do not know whether there will be one · needed, but how is not worked out · worked out, but not built yet): say in one sentence that you skip the deploy and the dev test, and why (the state verbatim), and jump to step 4; the closing message also gives the recommendation and the exact command — decide, or build the deployment: `/as-project-setup deploy` —, and `cycle-status.md` shows the open deploy state, not "no deploy". In a quick-flow cycle the same.
- **`not-needed`** → say in one sentence that this project has no deploy (with the reason), and jump to step 4. _(If in that case the machine table of the plan has a `<status:phase_dev_test>` row, that is an error of the plan: the gate of `05` and `run-tests.py` both stop it — `exit 3`.)_

The fields of the deploy section: **<field:f_deploy_env>** (name and address) · **<field:f_deploy_command>** (verbatim; the `{version}` placeholder is replaced by the bumped version) · **<field:f_deploy_tag>** (the bumped `VERSION`) · **<field:f_deploy_health_check>** (a command against the target host) · **<field:f_deploy_rollout_timeout>** · **<field:f_deploy_rollback_command>** · optionally **<field:f_deploy_running_version>**. The section may also be grouped under sub-headings (`### <sec:cv_deploy_where>` · `<sec:cv_deploy_prereq>` · `<sec:cv_deploy_build>` · `<sec:cv_deploy_verify>` · `<sec:cv_deploy_rollback>`) and may carry further **optional** fields: **<field:f_deploy_allowed_targets>** (only these may be touched — you do not deploy to any other target) · **<field:f_deploy_access>** · **<field:f_deploy_precheck>** · **<field:f_deploy_tools>** · **<field:f_deploy_secrets>** (variable names) · **<field:f_deploy_network>** · **<field:f_deploy_registry>** · **<field:f_deploy_when_to_use>**. Use the fields **by name**; **if the new fields are missing (a flat, old section), the behaviour is the old one.** **If the <field:f_deploy_rollback_command> field is empty, the deploy does NOT start:** STOP, and ask for it to be filled in — without a rollback a failed dev test would leave the test environment on a faulty version.

> **Local run — containerization is not required (RM10).** On this path everything starts from the developer's machine, so the tests of the dev test do **not** have to be fully containerizable.

### 3/a. Confirmation — before every deploy

**First the prerequisite check** (only if <field:f_deploy_precheck> is filled in): run its command BEFORE the confirmation, and compare it with the expected result. A mismatch (not logged in, wrong namespace) → **STOP** with the output, and you do not ask for the confirmation: the deploy cannot even start, and a fast failure is cheaper than a half-done deploy.

**The running version and the plan's intent.** Before the question run the **<field:f_deploy_running_version>** command (if it is filled in), and print the running version. Read the **<field:f_self_deploys>** field of the `<sec:plan_deployment>` subsection of the plan. The confirmation offers **three choices**: deploy · no (STOP) · **the deploy is skipped, the dev test runs on the running instance**. If the field is `yes`, recommend the third one as the default, quoting the plan's line verbatim at the start of the question; without the field the deploy is the recommended one. The decision is the user's.

Ask, and **wait for an explicit confirmation** — the deploy overwrites a shared environment. **If the chain has not run yet** (no last successful deploy according to `--deploy-state`), say it at the start of the question: *this is the first run of the deploy chain — nobody has tried the command on this environment yet, a failure is most likely a fault of the chain, not of the cycle*:
<!-- INCLUDE:lang/09-merge.md#deploy-megerosites -->

If the user also approved the merge, in step 4 you **do not ask again**; if only the deploy, you do before the merge. On a negative answer stop: the cycle branch lives on with the bumped version, `main` is untouched.

**If the user chooses the skip:** 3/b is skipped, the trace goes into `deploy-log.md`, and `DEPLOY_LAST_SUCCESS` is not written (the bumped version was not deployed):
```bash
python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md \
  --deploy-skip "<the plan's field: quote | the user's decision>" \
  --deploy-dir specs/cycle-NN-<cycle-name>/test-report/dev-test
```
After that 3/c (health check) and 3/d (dev test) run the same way, on the running instance; a failure goes into the fix loop. After a fix of the loop the question comes **again** (the fixed code is no longer the same as the running one — skipping is then rarely right). In 3/e the `--deploy-success` call is left out.

### 3/b. Deploy

Run the **<field:f_deploy_command>** field **verbatim** (the value of `VERSION` in place of `{version}`), from the project root, saving its output into the evidence folder:

```bash
mkdir -p specs/cycle-NN-<cycle-name>/test-report/dev-test
<the build and deploy command> > specs/cycle-NN-<cycle-name>/test-report/dev-test/deploy.log 2>&1
```

Meanwhile write the **deploy log** (`test-report/dev-test/deploy-log.md`) — what (the cycle, the commit, the tag), where (the target environment), with which command, when, with what exit code, and then the result of the health check:
<!-- INCLUDE:lang/09-merge.md#deploy-naplo-sablon -->

A non-zero exit code → the *Failure of the dev test* section.

### 3/c. Health check — until it is green, the dev test does not start

Run the **<field:f_deploy_health_check>** command repeatedly (with a few seconds' pauses) until it is green, for at most the time of the **<field:f_deploy_rollout_timeout>**. Write the result (the time of the first green answer, or the expiry of the timeout with the last output) into the deploy log. If the <field:f_deploy_health_check> gives an **expected result**, compare the output with it. If the <field:f_deploy_running_version> field is filled in, run it, and record: does the running version match the tag and `VERSION` (a wrong version turns up before the dev test fails). **An expired timeout or a different running version** → *Failure of the dev test*.

### 3/d. Dev test

**In the full flow** the `<status:phase_dev_test>` rows of the machine table of the plan **and** the permanent `<status:phase_dev_test>` set of the project-level table of `conventions.md` run, in one round (the runner appends the rows of the project table itself; for the same category the row of the cycle wins):

```bash
python3 <platform-scripts-mappa>/run-tests.py \
  specs/cycle-NN-<cycle-name>/plan.md \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/dev-test \
  --phase <status:phase_dev_test>
```

**In a quick-flow cycle** the categories of the **<field:f_dev_test_categories>** field of `spec-plan.md` run, from the project-level table of `conventions.md` (one `--only` per category):

```bash
python3 <platform-scripts-mappa>/run-tests.py --table-source conventions \
  --only <category-1> --only <category-2> \
  --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/dev-test \
  --phase <status:phase_dev_test>
```

_If the field is missing, the dev test does not know what to run: **STOP**, and ask the user which categories measure the deployed system — the answer goes into the field of `spec-plan.md`; then run: `python3 <platform-scripts-mappa>/contract-guard.py specs/cycle-NN_quick-flow_<cycle-name>`, and write the line of its output about the changed dev-test categories into the deploy log (the plan changes here without a drift, but it has to be visible). If its value is explicitly `<status:dev_test_none>` (with a reason), the evidence of the dev test is the health check: write it into the deploy log, and go on with step 3/e._

- **`exit 0`** → the dev test is green, `results.json` and the report artifacts are in the `test-report/dev-test/` folder.
- **`exit 1`** → a failure → the *Failure of the dev test* section.
- **a `<ui:mk_note_ph1>` line "nothing to run"** → neither the table of the plan nor the permanent set of the project table has a `<status:phase_dev_test>` row, although the project has a deploy (if only the cycle's own row is missing, the permanent set runs, and that is fine). Look at the `<sec:plan_deployment>` subsection of `plan.md`: **if it states with a reason** — `**<field:f_dev_test>:** <status:dev_test_none> — <reason>` —, the evidence of the dev-test is the health check: write this line (with the reason) into the deploy log in place of the dev-test, and continue with step 3/e. **If it is silent** (neither a row nor a stated `<status:dev_test_none>`, or one without a reason), that is a content gap in the plan: you **do not write** `plan.md`, and you do not ask the user what to write into it — *The failure of the dev-test* follows, with `06` as the suggested phase in the failure description (`06` opens a `<status:drift_reason_missed>` drift by its own rule, with the user's approval).
- **`exit 3`** → the table has a **cell or placeholder error** (the script prints the row and the field). This is a **mechanical** error of the plan, not a code bug, and it does not lead back to a design phase: **you fix it in place**, without asking, in the table the row came from (the machine table of `plan.md`; in a quick-flow cycle and for the rows of the permanent set, the project-level table of `conventions.md`) — only the faulty cell changes, not the other columns of the row. Then `run-tests.py <the same table> --lint`, and if you fixed `plan.md`, `python3 <platform-scripts-mappa>/contract-guard.py specs/cycle-NN-<cycle-name>`. A green lint and `VERDICT: CLEAN` → the dev test runs again (the deploy is not repeated), and the fix goes into the commit of the cycle end. If the fix would change another column of the row too, or `contract-guard.py` reports a content change → you restore the fix, and *The failure of the dev test* follows (a content gap of the plan, `06`).
- **`exit 4`** → an **environment error**: a `${…}` variable of a cell is set nowhere — the variable has to be set (the environment or the project's `.alespec-secrets/` folder), not the plan —, or a category declared non-local points at a local target. If the target of the command is wrong and it can be resolved in favour of the already declared `<field:f_environment>`, that is mechanical, like `exit 3`. Otherwise *The failure of the dev test*, without a proposed phase.
- **`exit 2`** → there is no machine table: a configuration gap → *The failure of the dev test*, without a proposed phase.

### 3/e. Report gate and closing

```bash
python3 <platform-scripts-mappa>/report-gate-check.py \
  conventions.md specs/cycle-NN-<cycle-name> \
  --report-subdir test-report/dev-test
```

The gate demands the artifacts of the TR3 table of `conventions.md` if the `**<field:f_report_phases>:**` field lists the `<status:phase_dev_test>` phase (otherwise it skips itself) — and only the rows whose `Run categories` column names a category that ran in the dev test (by the `results.json` of the folder; after a dev test that ran only a remote category, the unit and the coverage rows are skipped, with a reason). If the gate misses a report, run the report-generating command of the row so that its output lands in the `test-report/dev-test/` folder — **you do not copy the report of another round or phase over**: it is not the evidence of the dev test, and the gate rejects a byte-identical HTML report as `COPY`. A failure (a missing, stale or copied artifact) → *Failure of the dev test*.

After a green dev test (unless the deploy was skipped) **the trace of the successful deploy** goes into `.alespec-env/deploy.env` (not into `conventions.md` — a rule edited by people, it keeps no state), and you commit it on the cycle branch together with the evidence:

```bash
python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md --deploy-success <X.Y.Z>
git add .alespec-env/deploy.env specs/cycle-NN-<cycle-name>/test-report/dev-test
git commit -m "cycle-NN: 09 - dev test green, deploy <X.Y.Z>"
```

A failure description born earlier from this folder gets closed:

```bash
python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN-<cycle-name> \
  --folder dev-test --timestamp "<YYYY-MM-DD HH:MM>"
```

### Failure of the dev test — the fix loop

A failure is **not a reopening**, it is the continuation of the still open cycle — and **not a manual way back**: a failure of the dev test starts the same fix loop as the PR round (`09b`), only the round folder is `test-report/dev-test/`. In this order:

1. **The evidence stays** (`test-report/dev-test/`: `deploy-log.md`, `deploy.log`, `results.json`, the test reports) — **do not delete it, do not overwrite it**.
2. **Diagnostics, then the rollback of the test environment — with one call, in this order** (the log of the running instance and the events of the target environment are lost after the rollback):
   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md \
     --deploy-failure specs/cycle-NN-<cycle-name>/test-report/dev-test
   ```
   The script first runs the command of **<field:f_deploy_diagnostics>** into `diagnostics.log`, then the **<field:f_deploy_rollback_command>** field verbatim (`rollback.log`). Write its output into the deploy log. **Do not run the rollback command by hand before the script.** `exit 1` → the rollback failed too: state it **with emphasis** in the closing message that the test environment stands on the faulty version, and the loop does not start (*Stop*).
3. **An environment error or the cycle's error?** **An environment error** — not a code error, the fix loop does not help with it: the prerequisite check failed; the target environment cannot be reached (access, network, registry, namespace); the runner of the dev test returned `exit 4` or `exit 2`; or this is the **first run** of the deploy chain (per 3/a), and the deploy or the health check failed (the chain's error, not the cycle's). Then the *Stop* comes, `<field:f_fv_phase>`: none — environment error; no loop, the counter does not grow. **Every other failure** (the package does not start, the health check is red because of the cycle's code, a test of the dev test fails) goes into the fix loop.
4. **The fix loop — the validating skill into the `dev-test/` folder.** The version bump **stays** (the full round of the loop runs the trial deploy with the bumped version). Run the validating skill by the type of the cycle:

   ```
   /as-validate input: @specs/cycle-NN-<cycle-name> round-folder: dev-test
   ```

   _(in a quick-flow cycle: `/as-validate-quick-flow input: @specs/cycle-NN_quick-flow_<cycle-name> round-folder: dev-test`.)_

   - The skill runs by its own rules (its parameter table for the `dev-test` folder): the **first round starts from the evidence of the dev test failure** (the failed items of the `results.json` of `test-report/dev-test/`, the error of the health check or of the deploy with `diagnostics.log` — as `DT-NN` items among the findings of the round), the fixing agents fix, and the full round runs a **trial deploy** with the bumped version after the tests, the static layer and the review (if the project has a trial target); at most **three fix attempts on one shared counter** (`test-report/dev-test/failure-counter.json`); in a non-fixable case it stops immediately and writes a failure description into the `dev-test/` folder.
   - **If your platform cannot start a skill from a skill**, stop, and give the user the command above; after the validation run this skill again — it continues from step 3 (the last closed round of `dev-test/` is a green full round → point 5).
   - **The verdict of the loop** is mechanical:
     ```bash
     python3 <platform-scripts-mappa>/pr-round.py verdict specs/cycle-NN-<cycle-name> --folder dev-test
     ```
     `PASS` → point 5; `exit 1` (the three attempts ran out) or `exit 2` (not fixable, a human decision) → *Stop*.
5. **After a green loop:** in the full flow the gate of the generated documentation (the code changed) — `python3 <platform-scripts-mappa>/ds22-gate-check.py docs-generated/ --marker cycle-NN --spec-file specs/cycle-NN-<cycle-name>/spec.md --plan-file specs/cycle-NN-<cycle-name>/plan.md`; `exit 1` → you do not fix the generated documentation: a failure description for `08` (`python3 <platform-scripts-mappa>/pr-round.py describe specs/cycle-NN-<cycle-name> --kind ds22 --folder dev-test --details-file <the file of the output>`), and *Stop* — `08` processes it on its re-run-after-a-closed-phase branch. After a green gate **back to step 3/a**: the fixed code is no longer the same as the running instance, so again confirmation (with the three choices; a skip is rarely right here) → deploy → health check → dev test (the second exit of the loop: a failure again → this section again, on the same counter). After a green dev test step 3/e writes `DEPLOY_LAST_SUCCESS`, and closes the open failure descriptions of `dev-test/`.

### Stop — the loop ran out, not fixable, or an environment error

1. **Restoring the version bump** — the bump was committed (2/b), the script restores the files to the state before the bump in the working tree and the index:
   ```bash
   python3 <platform-scripts-mappa>/version-bump.py specs/cycle-NN-<cycle-name> --restore
   ```
2. **The failure description:** if the validating skill already wrote it (the loop stopped), that one counts — do not write a second. On an environment error and a stop before the loop you write it; do not count the sequence number by hand —
   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py next specs/cycle-NN-<cycle-name> --folder dev-test
   ```
   — and write the printed `test-report/dev-test/failed-validation-NN.md` with this template (the **Check** is the dev test, the **Evidence** is `test-report/dev-test/` and `diagnostics.log` — if <field:f_deploy_diagnostics> is not given, write that the cause cannot be traced after the rollback; into the *What the loop tried* section the result of the deploy and the health check, and if it ran, a summary of the rounds of the loop; *In which phase the error may be*: a code error → `06`; a content gap of the dev test's test or of the plan → also `06`, `06` opens a drift by its own rule; in a quick-flow cycle `tasks.md`; an environment error → no phase, retry after the error is removed). **If this was the first run of the chain**, the description describes the error of the **deploy chain** (the command, getting the package there, the configuration of the target environment), not the cycle's:
   <!-- INCLUDE:lang/07-validate.md#failed-validation-sablon -->

   Before the description you verify the cause (the `Root cause` and `How it was checked` fields — the `deploy-snapshot.md` of the diagnostics: what the deployed instance got; with a search: does the code read the configuration key), the predecessor's cause is not inherited; then the gate: `python3 <platform-scripts-mappa>/failed-validation.py check specs/cycle-NN-<cycle-name>/test-report/dev-test/failed-validation-NN.md` (`exit 1` → fix the missing element).
3. **Commit onto the cycle branch** — the evidence, the restored bump and the failure description together; `main` is untouched:
   ```bash
   git add specs/cycle-NN-<cycle-name>/test-report/dev-test VERSION <the files of the CHANGED lines of step 2/b>
   git commit -m "cycle-NN: 09 - dev test failed (failed-validation-NN)"
   ```
4. **Notification:**
   ```bash
   python3 <platform-scripts-mappa>/notify.py --phase dev-test \
     --cycle specs/cycle-NN-<cycle-name> --status fail \
     --body "<the cause of the failure> — test-report/dev-test/failed-validation-NN.md"
   ```
   If the `Notification channel` is `none`, this step is left out.
5. **The continuation in front of the user:** regenerate `cycle-status.md` (step 5, point 2), print this message verbatim, and stop:
   <!-- INCLUDE:lang/09-merge.md#dev-teszt-bukas-uzenet -->

The manual way (the receiving phase runs again with the failure description, and the chain returns here the usual way: `07` → `08` → this skill, from step 2) comes **only after the stop**: the bump is recalculated, the deploy and the dev test run again, and after a green dev test step 3/e closes the failure description. If the failure **does not belong to this cycle** (a regression of another cycle, an environment error), the description proposes no phase: the decision is a human one (a new cycle can start for it, `/as-add-cycles`).

---

## 4. Merge — according to the Merge strategy of conventions.md

Only if the dev test **was green** — or did not run for lack of a deploy section.

Read the `## <sec:cv_merge_strategy>` section of `conventions.md`, and proceed by the **<field:f_provider>** field. **The way of the merge is decided by the <field:f_merge_type> field** (`squash` · `merge commit` · `rebase`): exactly the branch of the command block below runs that matches the value of the field. **If the field is missing, or its value is not one of these three, stop before the merge**, and ask the user which way to merge (propose adding the field to `conventions.md`) — there is no silent default. **A user confirmation is MANDATORY before the merge** (RD8) — merging into the main branch and deleting the branch are destructive, they cannot be carried out without a confirmation. If in step 3/a the user also approved the merge, that is the confirmation.

### Confirmation (mandatory)

Ask, and **wait for an explicit confirmation**:
<!-- INCLUDE:lang/09-merge.md#RD8-merge-megerosites -->
> **At the end of the answer put direct, clickable links to `test-report/validate/validation-report.md`, the review of the last round (`test-report/validate/round-NN/code-review.md`) and — if there was a dev test — `test-report/dev-test/`.**

Do not move on before the confirmation.

### The merge

After the confirmation:
```bash
# 0. The commit of the evidence of the dev test onto the cycle branch (if there was a dev test; the bump was already committed in 2/b)
git add specs/cycle-NN-<cycle-name>/test-report
git commit -m "cycle-NN: 09 - dev test evidence, version <X.Y.Z>"   # so the evidence is part of the merge commit (PE1)

# 1. Switch to the main branch (the <field:f_main_branch> field of the `## <sec:cv_git_conventions>`
#    section of conventions.md, resp. the PR target of `## <sec:cv_merge_strategy>` — `main` by default)
git switch main

# 2–3. The merge by <field:f_merge_type> — EXACTLY ONE branch runs. The message is the title of the cycle
#      and the goal of the plan (in a quick-flow cycle from spec-plan.md).
#   squash — one commit on the main branch, without the commits of the cycle branch:
git merge --squash feature/cycle-NN-<cycle-name>
git commit -m "cycle-NN: 09-merge - <title>" -m "<goal and approach from plan.md>"
#   merge commit — a merge commit with two parents, with the commits of the cycle branch:
git merge --no-ff feature/cycle-NN-<cycle-name> -m "cycle-NN: 09-merge - <title>" -m "<goal and approach from plan.md>"
#   rebase — the cycle branch onto the top of the main branch (on a conflict, the rule below), then fast-forward:
git switch feature/cycle-NN-<cycle-name> && git rebase main && git switch main
git merge --ff-only feature/cycle-NN-<cycle-name>

# 4. Deleting the local cycle branch — ONLY AFTER the green dev test
git branch -D feature/cycle-NN-<cycle-name>
```

> **🔴 Delete the cycle branch behind the verification.** On the isolated path the dev test and all its fixes run **on the same branch** — if we deleted it right after the merge, the evidence of a failure and its fix would have no vehicle. The deletion is therefore the last step.

> **W3 — if the cycle branch is still checked out in a worktree**, `git branch -D` refuses ("used by worktree"). In that case first `git worktree remove <path>` (if there is uncommitted content, commit first, without `--force`), and only then delete the branch. An abandoned entry is tidied by `git worktree prune`.

### Handling a merge conflict

If a merge conflict occurs during the merge:

**A roadmap conflict is not a question:** if `specs/roadmap.md` is among the conflicting files, first run `python3 <platform-scripts-mappa>/roadmap-merge.py --file specs/roadmap.md` — the script merges the three git versions (common ancestor, the cycle branch, the main branch) cycle section by cycle section, and `git add`s the result (during a rebase too; there again at every stopped commit, then `git rebase --continue`). `exit 0` → the roadmap is resolved; `exit 1` → both sides rewrote the same section substantively: STOP, the script names the section. For the other conflicting files the rule is unchanged.

1. **Do NOT invent the resolution.** List the conflicting files (`git status`).
2. For each conflicting file look at both sides (the version of the main branch and of the cycle branch), and by `plan.md` / `spec.md` decide which is the right one — or whether the two have to be merged together.
3. If the resolution is clear from the intent of the cycle, resolve it, rerun the relevant check, then commit.
4. **If the resolution is not clear** (both sides contain substantive, conflicting logic), STOP — tell the user the conflicting files and the two sides, and ask for a decision.

---

## 5. Roadmap, cycle-status and closing

**Without a PR the cycle is closed by the green dev test and the merge** (without a deploy section by the merge): after the merge the cycle **can be closed**.

1. **Roadmap:** mark the cycle as closed in `specs/roadmap.md` (`✅` / `(done)`), and commit it.
2. **Generated cycle status:**
   ```bash
   python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name> --write
   ```
   `cycle-status.md` is a **generated file, not written by hand**: a rendering of the evidence, never a source — no gate ever reads it. Commit it together with the roadmap update — with the `ale-spec.version` file of the cycle folder too, if the phase wrote it (otherwise it stays uncommitted in the closed cycle).
3. Tell the user that the cycle is closed, and give the starting prompt of the next cycle:
   **In a bugfix cycle** (the name has a `bugfix-for-MM` part) look at the **<field:f_suspended_cycle>** field of `bugfix-01/bug-report.md`: if it names a suspended cycle, say the return in the closing message too — `git switch <the suspended branch>`, then `/as-synchronize-cycle input: @specs/<the suspended cycle>` (its marker stops every phase skill until then).

<!-- INCLUDE:lang/09-merge.md#zaro-uzenet -->
