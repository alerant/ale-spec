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
  - "specs/cycle-NN-<name>/test-report/dev-test/ — the evidence of the dev test, if there is a deploy section (results.json, the test reports, dev-test-report.md; on failure failed-validation-NN.md)"
  - "specs/cycle-NN-<name>/cycle-status.md — generated cycle status"
  - "Merged cycle branch (local merge according to the Merge strategy of conventions.md)"
  - "specs/roadmap.md — the cycle marked as closed"
prev: as-doc-sync
next: as-write-spec
scripts:
  - "scripts/version-bump.py — bumping VERSION before the deploy; --restore on failure"
  - "scripts/run-tests.py — the dev test from the machine table of the plan (--phase dev-test), in a quick-flow cycle from the project-level table"
  - "scripts/report-gate-check.py — the report artifacts of the dev test (TR3)"
  - "scripts/failed-validation.py — the number and the closing of the dev-test failure description (--folder dev-test), and the condition of skipping the dev test (env-open)"
  - "scripts/pr-round.py — the main-branch check (fresh), the verdict of the fix loop of the dev test (verdict --folder dev-test) and the failure description of ds22 (describe)"
  - "scripts/ds22-gate-check.py — the gate of the generated documentation after a fix of the loop"
  - "scripts/plugin-run.py — the phase's plugin anchors (before_merge_deploy_test, before_deploy, after_deploy, after_merge_deploy_test)"
  - "scripts/cycle-status.py — the generated cycle-status.md (--write)"
  - "scripts/drift-check.py — the gate of a pending drift and the check of the incorporation"
  - "scripts/contract-guard.py — whether a cell of the machine table fixed in place really is mechanical"
  - "scripts/secrets-check.py — before every commit: no tracked secret file, no private key; no secret-looking line in the dev test evidence (--paths)"
  - "scripts/roadmap-close.py — closing the cycle on the roadmap (✅), before the merge, on the cycle branch"
shared:
  - "shared/training-stop-accept.md"
  - "shared/drift.md"
  - "shared/list-format.md"
---
# 09 — Merge, deploy and dev test (isolated path, without a PR)
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/drift.md#drift-gate -->

---

We develop software in spec driven development. The development is split into cycles. Every cycle is an independently developable, independently testable part of the whole implementation.

This is **phase 9 of the process (0–9)**: 0-init · 1-cycles · 2-spec · 3-plan · 4-tasks · 5-analyze · 6-implement · 7-validate (tests + review) · 8-doc-sync · **9-merge-deploy-test ←**.

> **The code review is NOT in this phase (RV1).** The `as-reviewer` subagent and the self-healing review loop moved into the **`07-validate`** phase. By the time you get here the review is already clean — in this skill the *review* is the **human approval** (RD8), not one more agent run.

> **🔴 Without a PR the cycle closes with the local validation — and there is no pre-merge test round.** This path is meant for a POC, an experimental or a single-developer project: the quality gate is the local `07` (the validation), and a second test round before the merge adds no new information. If the deploy section of `conventions.md` is `ready` **and** its **<field:f_cycle_dev_test>** field is `yes`, the cycle is deployed to the test environment **before** the merge, and the dev test runs there — from the merged and version-bumped cycle branch, so it measures exactly what lands. Then the merge comes only after a green dev test; on a failure `main` stays **untouched**. **The single exception:** if the dev test failed because of an environment error (the last, open failure description of the `dev-test/` folder states an environment error), and the environment cannot be fixed in time, on a re-run of the cycle end the user may skip the dev test with a reason — the cycle is then merged explicitly **without a dev test** (*Skipping the dev test after an environment error*, after 3/a). In every other case (the default: **<field:f_cycle_dev_test>** `no`) the cycle is merged after the version bump — the dev deploy and the dev test happen outside the cycle, on CI or by hand. If a project wants more checks, the PR path is for it (`PR submission: yes`).

---


<!-- INCLUDE:shared/list-format.md -->

## <field:f_prerequisite>

0. **Cycle identification:** if the user gave a cycle/file, use that; otherwise offer the newest `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before moving on. **In a quick-flow cycle** (the folder has `spec-plan.md` and no `plan.md`) the folder is `specs/cycle-NN_quick-flow_<cycle-name>/` (for a bugfix cycle `specs/cycle-NN.M_bugfix_quick-flow_<cycle-name>/`), and the branch of the cycle follows it: substitute this in the commands below.

1. **`conventions.md` existence check:** read `conventions.md` in the project root — the `## <sec:cv_merge_strategy>`, the `## <sec:cv_review_and_merge>` and (if present) the `## <sec:cv_deploy>` section. If the file does not exist, STOP — go back to phase `00`.

1.b **🔴 Topology gate — the only hard enforcement in this family.** The `PR submission` field of the `## <sec:cv_review_and_merge>` section decides:
   - **`no`** → this is the right skill, go on.
   - **`yes`** → **STOP, error.** This skill may only be used in the PR-less (single-step) mode: <!-- INCLUDE:lang/09-merge.md#pr-kotelezo --> Do not bypass the PR — code pushed onto `main` cannot be taken back afterwards, and bypassing the PR is a **policy violation**, not a matter of convenience.
   - **`n/a` (No-VCS project, BD11)** → in this project the cycle end is this branch of this skill: the PR skills, the deploy and the merge do not run. Say so; **before closing the roadmap entry** bump the version: `python3 <platform-scripts-mappa>/version-bump.py specs/cycle-NN-<cycle-name> --no-vcs` (it steps from the local `VERSION`; the `version-bump.json` trace written into the cycle folder protects against a double bump; `exit 1`/`2` → STOP, as in step 2). Then close the cycle on the roadmap (`✅`), then give the closing tail: the output of `python3 <platform-scripts-mappa>/phase-close.py --phase 09 --result pass --cycle specs/cycle-NN-<cycle-name>` verbatim (the next cycle of the roadmap; for a bugfix cycle the continuation of the suspended cycle, without a question), and stop.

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
   - in a training installation the validation can also close with a training acceptance (with open items): the status is `<status:done>` then too, `cycle-status.py` shows the validation as done, the open items stay as ⚠ lines — the gates know this from one common reader (`training_banner.py`); do not read or write the record (`training-accept.json`) by hand

   If any of them is not `<status:done>`, the validation has not run successfully — go back to phase `07` (in a quick-flow cycle: `/as-validate-quick-flow`).

4. **Review gate (RV1):** `validate-gate-check.py specs/cycle-NN-<cycle-name> --review-only` gives `exit 0`: the last closed round of the validation report is a full round, its review exists (`test-report/validate/round-NN/code-review.md`), and the "<sec:round_findings>" table of the round has no open `<status:must_fix>`. If not, the review gate of 07 has not closed — **STOP**, go back to phase `07`. **Do not merge without a review**, and do not run the review here "quickly": that is the job of 07, with its own fixing loop and stopping limits.

5. **Doc-sync gate (full flow only):** the `08-doc-sync` phase must have run on the validated code. Check that the `doc-sync-plan.md` of the cycle exists, has no unfinished `[ ]` item, has no open `doc-sync-questions.md` question, and the DS22 gate was green. If this is not true, go back to the `08-doc-sync` phase. **Pre-merge doc-sync check (DS23.2):** that no code changed since the closing commit of `08` is measured mechanically by step 1 (on a code change it gives the command of the validation, then of the doc sync) — you do not look at code here. `08-doc-sync` and the review gate of `07` are independent gates: as-reviewer gives code items only, the correctness of the generated documentation is ensured by the DS22 gate of `08`. It is **forbidden** to produce any code finding here or to turn the doc sync into a review.

---

## Plugin anchors

At the phase's four anchors the project's plugin instances run (`.alespec-plugins/`; the anchor runner is `plugin-run.py`; their folder is `test-report/merge-deploy-test/plugins/<anchor>/`, hidden from git). No bound instance → one line, and go on.

- **`before_merge_deploy_test`** — **now**, after the prerequisites, before the work:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point before_merge_deploy_test --cycle-dir specs/cycle-NN-<cycle-name>
  ```

  `exit 2` → stop, a human decides: the cycle end does not start (`after_merge_deploy_test` runs with `--stopped`).
- **`before_deploy`** and **`after_deploy`** — **per deployment**, before the deploy of 3/b and after the green health check of 3/c (below), with the current `## Attempt N` number of the dev test report (`--attempt <N>`: every deployment gets its own `attempt-NN/` subfolder); after the green fix loop `after_deploy` once more, against the running instance (item 5 of *Failure of the dev test*). `exit 2` → stop, a human decides: after `before_deploy` there is no deploy, after `after_deploy` no dev test; you close by steps 4–6 of *Stop* (commit onto the cycle branch, `after_merge_deploy_test --stopped`, the continuation message) — without a failure description, the fix is in the anchor's printed lines. When the deployment of 3/a is skipped (`--deploy-skip`) the two anchors do not run.
- **`after_merge_deploy_test`** — after the merge, before the closing message; on the stop branch with `--stopped` (below). A `FAIL_*` only warns here.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | a `plugin-run.py` call does not return `exit 0`, or you interpret its output (the exit codes, the model call, `--resume`, the re-run) -->

---

## Your task

Closing the cycle takes **three steps, in a fixed order**:

1. **The main-branch check** (section 1) — a single call: `pr-round.py fresh`. This skill does **not bring in** the main branch: if it has not moved (or a green validation ran after bringing it in), go on, without re-testing; if it moved, **STOP** with the commands of the synchronisation and the validation.
2. **Version bump and deploy to the dev environment from the cycle branch** (sections 2–3/c) — the bump (`version-bump.py`), then, if `conventions.md` has a deploy section: confirmation → deploy → health check.
3. **Dev test and merge** (sections 3/d–5) — the dev test (only tests against the deployed instance) into the `test-report/dev-test/` folder; on a failure a **fix loop** (the validating skill into the `dev-test/` folder), then deploy and dev test again; when green, the **merge** after a mandatory user confirmation (RD8) — before it, on the cycle branch, closing the roadmap entry and the generated `cycle-status.md` —, then **deleting the cycle branch**. <!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

> **🔴 A secrets check before every commit** (the bump, the dev test evidence, the commit of a failure, closing the roadmap entry, the merge): `python3 <platform-scripts-mappa>/secrets-check.py` — before the commit carrying the dev test evidence with `--paths specs/cycle-NN-<cycle-name>/test-report/dev-test`, because `deploy.log` is the full output of the deploy tool, and it can carry a token or a password. `exit 1` → **STOP, without a commit**, with what the output says to do: a secret-looking line in the evidence (the `file:line` list of the output) → you mask the line (for example in `deploy.log`), then the commit again; a tracked secret file or a private key → the way in the output. The exception list does not help here: it only applies to a tracked private key.

> **🔴 The order is not interchangeable.** The deploy and the dev test run **before** the merge, from the cycle branch. Done the other way round, at the moment of a failure the whole diff of the cycle would already sit on `main`, and carrying the fix back would be a **second** merge. This way, on a failure `main` stays **untouched**, the test environment goes back to the previous version, the fix goes on the cycle branch, and the merge happens once.

**A failure of the dev test starts a fix loop** (on the pattern of the PR round): the validating skill (`/as-validate`, in a quick-flow cycle `/as-validate-quick-flow`) runs into the `test-report/dev-test/` folder, with its own fixing agents and shared counter — this skill itself starts no subagent. The manual way back (failure description → the receiving phase → `07` → `08` → here) comes only after the loop ran out, a non-fixable case or an environment error; after an environment error skipping is also a possible way (on a re-run of the cycle end, by the user's decision — the failure description is then closed by the skip). For every other failing check (the gates of the doc-sync, the review, the merge) routing back stays.

---

## 1. The main-branch check — is the cycle branch validated on today's main branch

The green tests of `07` and the documentation of `08` were made **on the base** the cycle branch grew from. If the main branch has moved on in the meantime, the merge would create a **never-tested combination**. **This skill does not bring in the main branch** — it only measures it, with a single call:

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/pr-round.py fresh specs/cycle-NN-<cycle-name>
```

The script takes the name of the main branch from the **<field:f_main_branch>** field of the `## <sec:cv_git_conventions>` section of `conventions.md`; if there is an `origin`, it runs the `git fetch` itself, and looks at the tip of both the local and the remote main branch (without a remote, only the local one). The measurement: the last closed round of `test-report/validate/` is a green full round, it ran on a clean working tree, its commit contains today's tip of the main branch, and no code changed since — in the full flow since the last `08-doc-sync` commit of the cycle (`specs/`, `docs-generated/` and the files of the framework — the installed framework files, `conventions.md` — do not count). If the `results.json` of the round also carries the fingerprint of the code, it decides instead of the clean working tree and the code change: does the content of the validated code match that of `HEAD` — so a round that turned green after the fixing loop is valid after the commits of `07` and `08` as well.

- **`exit 0`** → the main branch has not moved, or a green validation ran after bringing it in: go on with step 2, **without re-testing**. Note the `OK:` line of the output: it goes into the dev test report (*Main-branch check*) and into the closing message.
- **`exit 1`** → **STOP**: the bump, the deploy and the merge do not run, `main` and the cycle branch are untouched. The output names the reason and what to do, with the exact commands, in order — the main branch moved ahead and is not brought in: `/as-synchronize`, then `/as-validate` (in a quick-flow cycle `/as-validate-quick-flow`), in the full flow `/as-doc-sync`, then this skill again; it is brought in, but there is no green full round after it, or code changed since: the same without the synchronisation; the validated code contained untracked files that the commit did not take: for each file the commit (if it is part of the code) or a `.gitignore` line and its commit (if it is a product of a test run), then this skill again — without `/as-validate`. Write it out verbatim, filling in the lines of the output:
<!-- INCLUDE:lang/09-merge.md#fo-ag-stop -->
- **`exit 2`** → a fetch error or a usage error: **STOP** with the printed reason — there is no silent fallback to the local main branch.

**Do not bring in the main branch by hand** (`git rebase` / `git merge` onto the main branch), and do not get around the stop: bringing it in is the job of the synchronisation, measuring the brought-in code is the job of the validation — this skill only lets through a cycle validated green on today's main branch.

**On a continuation steps 1 and 2 are skipped.** (If the trace is `"step": "NONE"` — a support-code cycle, no bump —, step 3 too: go on with step 4.) If the cycle folder holds a `version-bump.json`, the bump is already committed: you are running again after an interrupted cycle end (for example after the fix loop of the dev test). The check was green before the bump; the bump and the fixes of the loop are the cycle end's own changes, and the dev test measures them — go on with step 3. (The *Stop* restores the bump and deletes the trace: after the manual way the check runs again.) **Continuing a skip of the dev test:** if `version-bump.json` stands, **and** the last attempt block of `test-report/dev-test/dev-test-report.md` carries the `<!-- user-skip -->` marker, the skip has already happened — step 3 is skipped (neither `--deploy-state` nor the prerequisite check of 3/a runs): you continue from the **missing steps** of the sequence of *Skipping the dev test after an environment error* — (2) `close --user-skip` (safe to re-run: it skips the closed description, `exit 0`), (3) the report gate, (4) the commit, if it is not there yet —, then (5) step 4. `env-open` may already return `exit 1` (the description is closed): that is no obstacle, the skip has happened.

## 2. Version bump — BEFORE the deploy

The cycle produces exactly **one** version — except a support-code cycle (only test support code changed; below, `VERSION_STEP=NONE`). The bump happens **after** the main-branch check and **before** the deploy — so the version that lands is the one that goes onto the test environment, and the tag of the package is the bumped `VERSION`. **A single script call**:

```bash
python3 <platform-scripts-mappa>/version-bump.py specs/cycle-NN-<cycle-name> --base origin/main
```

_In a remote-less repository `--base main`; in place of `main` goes the `<field:f_main_branch>` field._

- **The target is always computed from the `VERSION` of `main`, not from the working tree** — so a rerun (e.g. after fixing a dev test) never bumps twice. The step type: a `major` value of the **<field:f_version_step>** field of `plan.md` (in a quick-flow cycle `spec-plan.md`) → `MAJOR`; the `bugfix` part of the cycle name (`cycle-NN.M_bugfix_…`, the old `bugfix-for-MM` too) → `PATCH`; otherwise `MINOR`.
- **`exit 0`** → `VERSION` and the files modified by the **<field:f_version_sync_command>** table (one row per module, run from its working directory) of the `## <sec:cv_versioning>` section of `conventions.md` are in the working tree; the `CHANGED` lines of the output list them, together with the `version-bump.json` trace written into the cycle folder. **Commit it now, onto the cycle branch** — so the deploy installs a committed state, and the dev test report records the identifier of this commit:
  ```bash
  python3 <platform-scripts-mappa>/secrets-check.py
  git add VERSION specs/cycle-NN-<cycle-name>/version-bump.json <the files of the CHANGED lines>
  git commit -m "cycle-NN: 09 - version <X.Y.Z>"
  ```
- **`exit 0` and `VERSION_STEP=NONE`** → **a support-code cycle:** the cycle has no product change (by the `## <sec:cv_support_code>` table of `conventions.md`; the same decision as at the entry of the validation), so **there is no bump** — `VERSION` and the sync command did not run, the `CHANGED` line is only the trace. Commit the trace (`secrets-check.py`, then `git add specs/cycle-NN-<cycle-name>/version-bump.json` and `git commit -m "cycle-NN: 09 - version <X.Y.Z> (no bump)"`), and **step 3 — the deploy and the dev test — is skipped**: state it to the user (no product change, nothing to deploy; `DEPLOY_LAST_SUCCESS` does not change), and go on with step 4, with the usual confirmation.
- **`exit 1`** → the sync command failed, and the script **reverted** the bump. **STOP** with the output: the deploy and the merge do not run, `main` is untouched. Fix the command (changing `conventions.md` is part of the cycle, GC1), and rerun this step.
- **`exit 2`** → there is no `VERSION` on `main`, it is not a semver form, or the <field:f_version_step> value is unknown — **STOP** with the text of the error (`VERSION` is created by `00`).

---

## 3. Deploy to the test environment and dev test

**The state of the deploy section decides — read from one place:** `python3 <platform-scripts-mappa>/run-tests.py --deploy-state --conventions conventions.md` (`exit 2` → the section is incomplete or contradicts itself: STOP, with the printed error and the command in it). The four values of the **<field:f_deploy_state>** and the **<field:f_cycle_dev_test>** field go to three branches:
- **`ready` and <field:f_cycle_dev_test>: `yes`** → steps 3/a–3/e below run. **`ready` and `no`** (the default) → say in one sentence: the dev deploy and the dev test happen outside the cycle, on CI or by hand; jump to step 4. Note two lines of the output: **<field:f_deploy_diagnostics>** (the diagnostics of the failure branch, or that it is not set) and the **last successful deploy** line (the `DEPLOY_LAST_SUCCESS` trace of `.alespec-env/deploy.env`; if it is "not run yet", this is the **first run** of the deploy chain).
- **`needed` · `planned`** → the remote deploy is not ready yet (needed, but how is not worked out · worked out, but not built yet): say in one sentence that you skip the deploy and the dev test, and why (the state verbatim), and jump to step 4; the closing message also gives the recommendation and the exact command — decide, or build the deployment: `/as-project-setup deploy` —, and `cycle-status.md` shows the open deploy state, not "no deploy". In a quick-flow cycle the same.
- **`not-needed`** → say in one sentence that this project has no deploy (with the reason), and jump to step 4. _(If in that case the machine table of the plan has a `<status:phase_dev_test>` row, that is an error of the plan: the gate of `05` and `run-tests.py` both stop it — `exit 3`.)_

The fields of the deploy section: **<field:f_deploy_env>** (name and address) · **<field:f_deploy_command>** (verbatim; the `{version}` placeholder is replaced by the bumped version) · **<field:f_deploy_tag>** (the bumped `VERSION`) · **<field:f_deploy_health_check>** (a command against the target host) · **<field:f_deploy_rollout_timeout>** · **<field:f_deploy_rollback_command>** · optionally **<field:f_deploy_running_version>**. The section may also be grouped under sub-headings (`### <sec:cv_deploy_where>` · `<sec:cv_deploy_prereq>` · `<sec:cv_deploy_build>` · `<sec:cv_deploy_verify>` · `<sec:cv_deploy_rollback>`) and may carry further **optional** fields: **<field:f_deploy_allowed_targets>** (only these may be touched — you do not deploy to any other target) · **<field:f_deploy_access>** · **<field:f_deploy_precheck>** · **<field:f_deploy_tools>** · **<field:f_deploy_secrets>** (variable names) · **<field:f_deploy_network>** · **<field:f_deploy_registry>** · **<field:f_deploy_when_to_use>**. Use the fields **by name**; **if the new fields are missing (a flat, old section), the behaviour is the old one.** **If the <field:f_deploy_rollback_command> field is empty, the deploy does NOT start:** STOP, and ask for it to be filled in — without a rollback a failed dev test would leave the test environment on a faulty version.

> **Local run — containerization is not required (RM10).** On this path everything starts from the developer's machine, so the tests of the dev test do **not** have to be fully containerizable.

### 3/a. Confirmation — before the deploy of the end of the cycle, for the rounds of the fix loop too

**First the prerequisite check** (only if <field:f_deploy_precheck> is filled in): run its command BEFORE the confirmation, and compare it with the expected result. A mismatch (not logged in, wrong namespace) → **STOP** with the output, and you do not ask for the confirmation: the deploy cannot even start, and a fast failure is cheaper than a half-done deploy. **Skipping the dev test cannot be offered then either** — the access has to be put right first; the fourth choice is offered only after a successful prerequisite check.

**The running version and the plan's intent.** Before the question run the **<field:f_deploy_running_version>** command (if it is filled in), and print the running version. Read the **<field:f_self_deploys>** field of the `<sec:plan_deployment>` subsection of the plan. The confirmation offers **three choices**: deploy · no (STOP) · **the deploy is skipped, the dev test runs on the running instance**. If the field is `yes`, recommend the third one as the default, quoting the plan's line verbatim at the start of the question; without the field the deploy is the recommended one. The decision is the user's.

**The fourth choice — only after an environment error: the dev test is skipped, the cycle is merged without a dev test.** Before the question run:

```bash
python3 <platform-scripts-mappa>/failed-validation.py env-open specs/cycle-NN-<cycle-name> --folder dev-test
```

- **`exit 0`** → the last failure description of the `dev-test/` folder is open and states an environment error: the fourth choice is offered, with the failure description and the `Root cause` line of the output. Your recommendation is fixing the environment (the deploy); the skip is the user's decision, **with a mandatory reason**.
- **`exit 1`** → you **do not offer** the fourth choice, and if the user asks for it unprompted, you do not accept it either: on a code error, an exhausted loop, a non-fixable case or without a failure description the dev test cannot be skipped — the way of today stays there (the output names the reason).

Ask, and **wait for an explicit confirmation** — the deploy overwrites a shared environment. **If the chain has not run yet** (no last successful deploy according to `--deploy-state`), say it at the start of the question: *this is the first run of the deploy chain — nobody has tried the command on this environment yet, a failure is most likely a fault of the chain, not of the cycle*:
<!-- INCLUDE:lang/09-merge.md#deploy-megerosites -->

If the user also approved the merge, in step 4 you **do not ask again**; if only the deploy, you do before the merge. **On the skip branch this shortcut does not apply:** the question of step 4 is always asked, with the "without a dev test" line. On a negative answer stop: the cycle branch lives on with the bumped version, `main` is untouched.

### Skipping the dev test after an environment error

If the user asks for the fourth choice (and `env-open` returned `exit 0`), ask for the **reason** (mandatory — an empty reason is not accepted), and wait for an **explicit confirmation**. The deploy, the health check and the dev test do not run; `DEPLOY_LAST_SUCCESS` is not written; the version bump stays (the cycle is merged with the bumped version). The order is fixed, the commit is one:

1. **The attempt block with the skip** — the script checks the `env-open` condition itself too (`exit 2` if it is not met, or the reason is empty; the report does not change):
   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md \
     --dev-test-attempt specs/cycle-NN-<cycle-name>/test-report/dev-test --user-skip "<the reason>"
   ```
2. **Closing the failure description** with the skip — the closing line: "the dev test was skipped by the user's decision — <reason> — <time>":
   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN-<cycle-name> \
     --folder dev-test --timestamp "<YYYY-MM-DD HH:MM>" --user-skip "<the reason>"
   ```
3. **The report gate** — the same call as in 3/e; at a block with the `<!-- user-skip -->` marker it does not demand the artifacts of the dev test, it does demand the reason and the link of the failure description (`exit 1` → add what it names).
4. **Commit onto the cycle branch:**
   ```bash
   python3 <platform-scripts-mappa>/secrets-check.py --paths specs/cycle-NN-<cycle-name>/test-report/dev-test
   # in a training installation the warning at the top of the files (otherwise it writes nothing)
   python3 <platform-scripts-mappa>/training_banner.py specs/cycle-NN-<cycle-name>/test-report/dev-test
   git add specs/cycle-NN-<cycle-name>/test-report/dev-test
   git commit -m "cycle-NN: 09 - dev test skipped (<the reason>)"
   ```
5. **Step 4** — the confirmation question is **always** asked here (the common approval of 3/a is not a confirmation here), and it states that the cycle is merged **without a dev test**, quoting the reason and the `Root cause` line of the failure description; the merging commit message and the closing message state it too.

**If the user chooses the skip:** the deploy of 3/b is skipped. First open the attempt block in the dev test report (the first command of 3/b), then the script writes the skip line into the block; `DEPLOY_LAST_SUCCESS` is not written (the bumped version was not deployed):
```bash
python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md \
  --dev-test-attempt specs/cycle-NN-<cycle-name>/test-report/dev-test
python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md \
  --deploy-skip "<the plan's field: quote | the user's decision>" \
  --deploy-dir specs/cycle-NN-<cycle-name>/test-report/dev-test
```
After that 3/c (health check) and 3/d (dev test) run the same way, on the running instance; a failure goes into the fix loop — the rounds of the loop deploy the fixed code with the bumped version (the skip does not apply to the loop), and after a green loop 3/e comes, with `--deploy-success` (the bumped version is deployed by then). Without a failure the `--deploy-success` call is left out in 3/e. On the skipped deployment `before_deploy` and `after_deploy` do not run; the `after_deploy` after the green loop (item 5 of *Failure of the dev test*) does, because the loop deployed.

### 3/b. Deploy

**First the attempt block** in the dev test report (`test-report/dev-test/dev-test-report.md`) — the script opens the `## Attempt N` block, and updates the header (the current result, the number of attempts, the last update); the block of an earlier attempt does not change:

```bash
python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md \
  --dev-test-attempt specs/cycle-NN-<cycle-name>/test-report/dev-test
```

**The `before_deploy` anchor** — after the attempt block, before the deploy (`<N>` is the number of the `## Attempt N` just opened):

```bash
python3 <platform-scripts-mappa>/plugin-run.py --point before_deploy --cycle-dir specs/cycle-NN-<cycle-name> --attempt <N>
```

`exit 2` → no deploy: stop (see *Plugin anchors*).

Then run the **<field:f_deploy_command>** field **verbatim** (the value of `VERSION` in place of `{version}`), from the project root, saving its output into the evidence folder:

```bash
<the build and deploy command> > specs/cycle-NN-<cycle-name>/test-report/dev-test/deploy.log 2>&1
```

Meanwhile write the **deploy part** to the end of the block — what (the cycle, the commit, the tag), where (the target environment), with which command, when, with what exit code, the line of the main-branch check, and then the result of the health check. The rest of the report is machine-written: the header and the heading of the block by `--dev-test-attempt`, the **Dev-test** section by the run of 3/d, the **Rollback** line by `--deploy-failure` — **you do not write these by hand, and you do not fix them**:
<!-- INCLUDE:lang/09-merge.md#dev-teszt-riport-sablon -->

A non-zero exit code → the *Failure of the dev test* section.

### 3/c. Health check — until it is green, the dev test does not start

Run the **<field:f_deploy_health_check>** command repeatedly (with a few seconds' pauses) until it is green, for at most the time of the **<field:f_deploy_rollout_timeout>**. Write the result (the time of the first green answer, or the expiry of the timeout with the last output) into the *Health check* part of the attempt block. If the <field:f_deploy_health_check> gives an **expected result**, compare the output with it. If the <field:f_deploy_running_version> field is filled in, run it, and record: does the running version match the tag and `VERSION` (a wrong version turns up before the dev test fails). **An expired timeout or a different running version** → *Failure of the dev test*.

**The `after_deploy` anchor** — after the green health check, before the dev test, against the running instance (for example a `zap` security scanner), with the same `<N>`:

```bash
python3 <platform-scripts-mappa>/plugin-run.py --point after_deploy --cycle-dir specs/cycle-NN-<cycle-name> --attempt <N>
```

`exit 2` → no dev test: stop (see *Plugin anchors*).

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

_If the field is missing, the dev test does not know what to run: **STOP**, and ask the user which categories measure the deployed system — the answer goes into the field of `spec-plan.md`; then run: `python3 <platform-scripts-mappa>/contract-guard.py specs/cycle-NN_quick-flow_<cycle-name>`, and write the line of its output about the changed dev-test categories into the attempt block (the plan changes here without a drift, but it has to be visible). If its value is explicitly `<status:dev_test_none>` (with a reason), the evidence of the dev test is the health check: run the command above without `--only` — the script runs nothing, it writes the skip line with the reason of the field into the **Dev-test** section (the header `<ui:dtr_skipped>`) —, and go on with step 3/e._

At the end of the run the script writes the **Dev-test** section of the attempt block from its own `results.json` (per category the environment, the counts, the status, the failed items, the exit code and the link; on `exit 2`/`3`/`4` the exit code and the error line), and sets the header to `PASS` / `FAIL`. Without an open attempt block, `exit 2` — first the first command of 3/b.

- **`exit 0`** → the dev test is green, `results.json` and the report artifacts are in the `test-report/dev-test/` folder.
- **`exit 1`** → a failure → the *Failure of the dev test* section.
- **a `<ui:mk_note_ph1>` line "nothing to run"** → neither the table of the plan nor the permanent set of the project table has a `<status:phase_dev_test>` row, although the project has a deploy (if only the cycle's own row is missing, the permanent set runs, and that is fine). Look at the `<sec:plan_deployment>` subsection of `plan.md`: **if it states with a reason** — `**<field:f_dev_test>:** <status:dev_test_none> — <reason>` —, the evidence of the dev-test is the health check: the script has already written the skip line with the reason into the **Dev-test** section (the header `<ui:dtr_skipped>`) — continue with step 3/e. **If it is silent** (neither a row nor a stated `<status:dev_test_none>`, or one without a reason), that is a content gap in the plan: you **do not write** `plan.md`, and you do not ask the user what to write into it — *The failure of the dev-test* follows, with `06` as the suggested phase in the failure description (`06` opens a `<status:drift_reason_missed>` drift by its own rule, with the user's approval).
- **`exit 3` with a `<ui:mk_devtest_local>` line** → the environment of a selected category is local: **the dev test may only run tests against the deployed instance.** This is **not a cell error** — the in-place fix below does **not** apply to this line —, but a decision of the plan: **STOP** — restore the test environment and the bump as at the *Stop* (the `--deploy-failure` call of point 1 of *Stop*, then `version-bump.py … --restore`, a commit onto the cycle branch), without a failure description —, and put the two ways before the user: (a) the category runs against the deployed instance (a non-local `<field:f_environment>`, the command targets the target host); (b) the category leaves the dev test — in a quick-flow cycle from the **<field:f_dev_test_categories>** field of `spec-plan.md`, in the full flow from the `Phase` of the row. The choice is a change of the plan, not a mechanical fix; the plan changes on its own way (in the full flow a drift through `06`), then this skill runs again.
- **`exit 3`** (with another line) → the table has a **cell or placeholder error** (the script prints the row and the field). This is a **mechanical** error of the plan, not a code bug, and it does not lead back to a design phase: **you fix it in place**, without asking, in the table the row came from (the machine table of `plan.md`; in a quick-flow cycle and for the rows of the permanent set, the project-level table of `conventions.md`) — only the faulty cell changes, not the other columns of the row. Then `run-tests.py <the same table> --lint`, and if you fixed `plan.md`, `python3 <platform-scripts-mappa>/contract-guard.py specs/cycle-NN-<cycle-name>`. A green lint and `VERDICT: CLEAN` → the dev test runs again (the deploy is not repeated, so it is not a new attempt: the script writes the section into the same block, in place of the error line), and the fix goes into the commit of the cycle end. If the fix would change another column of the row too, or `contract-guard.py` reports a content change → you restore the fix, and *The failure of the dev test* follows (a content gap of the plan, `06`).
- **`exit 4`** → an **environment error**: a `${…}` variable of a cell is set nowhere — the variable has to be set (the environment or the project's `.alespec-secrets/` folder), not the plan —, or a category declared non-local points at a local target. If the target of the command is wrong and it can be resolved in favour of the already declared `<field:f_environment>`, that is mechanical, like `exit 3`. Otherwise *The failure of the dev test*, without a proposed phase.
- **`exit 2`** → there is no machine table: a configuration gap → *The failure of the dev test*, without a proposed phase.

### 3/e. Report gate and closing

```bash
python3 <platform-scripts-mappa>/report-gate-check.py \
  conventions.md specs/cycle-NN-<cycle-name> \
  --report-subdir test-report/dev-test
```

The gate demands the artifacts of the TR3 table of `conventions.md` if the `**<field:f_report_phases>:**` field lists the `<status:phase_dev_test>` phase (otherwise it skips itself) — and only the rows whose `Run categories` column names a category that ran in the dev test (by the `results.json` of the folder; after a dev test that ran only a remote category, the unit and the coverage rows are skipped, with a reason). If the gate misses a report, run the report-generating command of the row so that its output lands in the `test-report/dev-test/` folder — **you do not copy the report of another round or phase over**: it is not the evidence of the dev test, and the gate rejects a byte-identical HTML report as `COPY`. A failure (a missing, stale or copied artifact) → *Failure of the dev test*.

You write the **summary line of the gate verbatim** into the *Report gate* part of the attempt block (per the template) — for a green and a red gate alike.

After a green dev test (unless the deploy was skipped) **the trace of the successful deploy** goes into `.alespec-env/deploy.env` (not into `conventions.md` — a rule edited by people, it keeps no state), and you commit it on the cycle branch together with the evidence:

```bash
python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md --deploy-success <X.Y.Z>
python3 <platform-scripts-mappa>/secrets-check.py --paths specs/cycle-NN-<cycle-name>/test-report/dev-test
# in a training installation the warning at the top of the files (otherwise it writes nothing)
python3 <platform-scripts-mappa>/training_banner.py specs/cycle-NN-<cycle-name>/test-report/dev-test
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

1. **The evidence stays** (`test-report/dev-test/`: `dev-test-report.md`, `deploy.log`, `results.json`, the test reports) — **do not delete it, do not overwrite it**. A next attempt (the dev deploy of the fix loop, a re-run of 09) opens a new block; the present block stays as it is.
2. **Diagnostics — without a rollback** (the log of the running instance and the events of the target environment are lost after a later deploy or rollback):
   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md \
     --deploy-failure specs/cycle-NN-<cycle-name>/test-report/dev-test --no-rollback
   ```
   The script runs the command of **<field:f_deploy_diagnostics>** into `diagnostics.log`, writes the **Rollback** line into the attempt block itself ("the rollback runs when the loop stops"), and sets the header to `FAIL` — also when the deploy or the health check failed, and the dev test did not run. You do not copy its output over. **You do not run the rollback command now** (neither by hand nor with the script): a round of the fix loop deploys the fixed code again anyway, until then the dev environment stands on the failed version — this is deliberate; the rollback runs when the loop stops (*Stop*, point 1).
3. **An environment error or the cycle's error?** **An environment error** — not a code error, the fix loop does not help with it: the prerequisite check failed; the target environment cannot be reached (access, network, registry, namespace); the runner of the dev test returned `exit 4` or `exit 2`; or this is the **first run** of the deploy chain (per 3/a), and the deploy or the health check failed (the chain's error, not the cycle's). Then the *Stop* comes, `<field:f_fv_phase>`: none — environment error; no loop, the counter does not grow. **Every other failure** (the package does not start, the health check is red because of the cycle's code, a test of the dev test fails) goes into the fix loop.
4. **The fix loop — the validating skill into the `dev-test/` folder.** The version bump **stays** (the full round of the loop runs the trial deploy with the bumped version). The last line of the block of the failed attempt points at the loop (the *What followed* line of the template: `Fix loop — [validation-report.md](validation-report.md)`). Run the validating skill by the type of the cycle — **without stopping**, with the skill call of the platform; the confirmation of 3/a covers the rounds of the loop too, the dev deploys of the loop do not ask:

   ```
   /as-validate input: @specs/cycle-NN-<cycle-name> round-folder: dev-test
   ```

   _(in a quick-flow cycle: `/as-validate-quick-flow input: @specs/cycle-NN_quick-flow_<cycle-name> round-folder: dev-test`.)_

   - The skill runs by its own rules (its parameter table for the `dev-test` folder): the **first round starts from the evidence of the dev test failure** (the failed items of the `results.json` of `test-report/dev-test/`, the error of the health check or of the deploy with `diagnostics.log` — as `DT-NN` items among the findings of the round), the fixing agents fix, and the full round runs a **trial deploy** with the bumped version after the tests, the static layer (with the plugins of `validate_scan`) and the review (if the project has a trial target), then a **dev deploy**: it deploys the fixed code of the cycle with the bumped version onto the dev environment, runs the health check and the dev test — always next to `Deploy status: ready`, regardless of the `## <sec:cv_deploy_conditions>` section —, and every such deploy opens a new attempt block in `dev-test-report.md` (the result goes into the root of the folder too); at most **three fix attempts on one shared counter** (`test-report/dev-test/failure-counter.json`); in a non-fixable case it stops immediately and writes a failure description into the `dev-test/` folder.
   - **If your platform cannot start a skill from a skill** (a platform limit, not a decision), stop, and the closing message gives the user the command above; after the validation run this skill again — it continues from step 3 (the last closed round of `dev-test/` is a green full round → point 5).
   - **The verdict of the loop** is mechanical:
     ```bash
     python3 <platform-scripts-mappa>/pr-round.py verdict specs/cycle-NN-<cycle-name> --folder dev-test
     ```
     `PASS` → point 5; `exit 1` (the three attempts ran out) or `exit 2` (not fixable, a human decision) → *Stop*.
5. **After a green loop:** in the full flow the gate of the generated documentation (the code changed) — `python3 <platform-scripts-mappa>/ds22-gate-check.py docs-generated/ --marker cycle-NN --spec-file specs/cycle-NN-<cycle-name>/spec.md --plan-file specs/cycle-NN-<cycle-name>/plan.md`; `exit 1` → you do not fix the generated documentation: a failure description for `08` (`python3 <platform-scripts-mappa>/pr-round.py describe specs/cycle-NN-<cycle-name> --kind ds22 --folder dev-test --details-file <the file of the output>`), and *Stop* — `08` processes it on its re-run-after-a-closed-phase branch. After a green gate **step 3/e** comes — without a new confirmation and a new deploy: the last, green round of the loop has already deployed and dev-tested the fixed code (the last attempt block of `dev-test-report.md` is `PASS`, the result in the root of the folder). **Before 3/e the `after_deploy` anchor once more**, against the running, fixed instance — `09` does not deploy here, so `before_deploy` does not run: `python3 <platform-scripts-mappa>/plugin-run.py --point after_deploy --cycle-dir specs/cycle-NN-<cycle-name> --attempt <N>`, where `<N>` is the last `## Attempt N` number of `dev-test-report.md` (the loop opens a new block too; on the `--deploy-skip` branch this is the first run of a deploy anchor); `exit 2` → stop (see *Plugin anchors*). Step 3/e continues with the report gate, `DEPLOY_LAST_SUCCESS` (with the bumped version) and the closing of the open failure descriptions of `dev-test/`.

### Stop — the loop ran out, not fixable, or an environment error

<!-- INCLUDE-TRAINING:shared/training-stop-accept.md -->

**The training acceptance here (only in a training installation):** the question comes after point 3 (the failure description), before point 2. **On a yes:** point 1 (restoring the test environment) runs as always; point 2 (restoring the version bump) is **left out** — the cycle merges with the bumped version; `DEPLOY_LAST_SUCCESS` is not written; the commit of point 4 goes with the record; then step 4 (the merge) comes, its question with the line "without the dev test (training acceptance)". **On a no** the points in order.

1. **Rolling back the test environment** — the diagnostics, then the **<field:f_deploy_rollback_command>** verbatim, with one call (the **Rollback** line into the attempt block, the header `FAIL`):
   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md \
     --deploy-failure specs/cycle-NN-<cycle-name>/test-report/dev-test
   ```
   **Do not run the rollback command by hand before the script.** `exit 1` → the rollback failed too: state it **with emphasis** in the closing message that the test environment stands on the faulty version.
2. **Restoring the version bump** — the bump was committed (step 2), the script restores the files to the state before the bump in the working tree and the index:
   ```bash
   python3 <platform-scripts-mappa>/version-bump.py specs/cycle-NN-<cycle-name> --restore
   ```
3. **The failure description:** if the validating skill already wrote it (the loop stopped), that one counts — do not write a second. On an environment error and a stop before the loop you write it; do not count the sequence number by hand —
   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py next specs/cycle-NN-<cycle-name> --folder dev-test
   ```
   — and write the printed `test-report/dev-test/failed-validation-NN.md` with this template (the **Check** is the dev test, the **Evidence** is `test-report/dev-test/` and `diagnostics.log`; the *What failed* section refers to the attempt block of the dev test report — `[dev-test-report.md](dev-test-report.md)`, `Attempt N` —, you do not repeat the counts in free text — if <field:f_deploy_diagnostics> is not given, write that the cause cannot be traced after the rollback; into the *What the loop tried* section the result of the deploy and the health check, and if it ran, a summary of the rounds of the loop; *In which phase the error may be*: a code error → `06`; a content gap of the dev test's test or of the plan → also `06`, `06` opens a drift by its own rule; in a quick-flow cycle `tasks.md`; an environment error → no phase, retry after the error is removed). **If this was the first run of the chain**, the description describes the error of the **deploy chain** (the command, getting the package there, the configuration of the target environment), not the cycle's:
   <!-- INCLUDE:lang/07-validate.md#failed-validation-sablon -->

   Before the description you verify the cause (the `Root cause` and `How it was checked` fields — the `deploy-snapshot.md` of the diagnostics: what the deployed instance got; with a search: does the code read the configuration key), the predecessor's cause is not inherited; then the gate: `python3 <platform-scripts-mappa>/failed-validation.py check specs/cycle-NN-<cycle-name>/test-report/dev-test/failed-validation-NN.md` (`exit 1` → fix the missing element).
   The last line of the block of the failed attempt points at the failure description (the *What followed* line of the template: `Stop — [failed-validation-NN.md](failed-validation-NN.md)`).
4. **Commit onto the cycle branch** — the evidence, the restored bump, the failure description and the generated `cycle-status.md` together; `main` is untouched:
   ```bash
   python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name> --write
   python3 <platform-scripts-mappa>/secrets-check.py --paths specs/cycle-NN-<cycle-name>/test-report/dev-test
   # in a training installation the warning at the top of the files (otherwise it writes nothing)
   python3 <platform-scripts-mappa>/training_banner.py specs/cycle-NN-<cycle-name>/test-report/dev-test specs/cycle-NN-<cycle-name>/cycle-status.md
   git add specs/cycle-NN-<cycle-name>/test-report/dev-test specs/cycle-NN-<cycle-name>/cycle-status.md VERSION <the files of the CHANGED lines of step 2>
   git commit -m "cycle-NN: 09 - dev test failed (failed-validation-NN)"
   ```
5. **The `after_merge_deploy_test` anchor on the stop branch** — once, its plugin instances (notification, Jira) learn from the cycle's files what happened; a `FAIL_*` only warns here:
   ```bash
   python3 <platform-scripts-mappa>/plugin-run.py --point after_merge_deploy_test --cycle-dir specs/cycle-NN-<cycle-name> --stopped
   ```
   `exit 3` → a call of an `mcp` / `agent` instance (by the printed rule), then the printed `--resume`. No bound instance → one line says so.
6. **The continuation in front of the user:** print this message verbatim, and stop:
   <!-- INCLUDE:lang/09-merge.md#dev-teszt-bukas-uzenet -->

The manual way (the receiving phase runs again with the failure description, and the chain returns here the usual way: `07` → `08` → this skill, from step 1) comes **only after the stop**: the bump is recalculated, the deploy and the dev test run again, and after a green dev test step 3/e closes the failure description. If the failure **does not belong to this cycle** (a regression of another cycle, an environment error), the description proposes no phase: the decision is a human one (a new cycle can start for it, `/as-add-cycles`). On an environment error skipping is also possible instead of the manual way: the fourth choice of 3/a on a re-run of `/as-merge-deploy-test` — the failure description is then closed by the skip.

---

## 4. Merge — according to the Merge strategy of conventions.md

Only if the dev test **was green** — or did not run for lack of a deploy section, or the user skipped it after an environment error (*Skipping the dev test after an environment error*).

Read the `## <sec:cv_merge_strategy>` section of `conventions.md`, and proceed by the **<field:f_provider>** field. **The way of the merge is decided by the <field:f_merge_type> field** (`squash` · `merge commit` · `rebase`): exactly the branch of the command block below runs that matches the value of the field. **If the field is missing, or its value is not one of these three, stop before the merge**, and ask the user which way to merge (propose adding the field to `conventions.md`) — there is no silent default. **A user confirmation is MANDATORY before the merge** (RD8) — merging into the main branch and deleting the branch are destructive, they cannot be carried out without a confirmation. If in step 3/a the user also approved the merge, that is the confirmation — **not on the skip branch**: there the question below is always asked, with the "without a dev test" line.

### Confirmation (mandatory)

Ask, and **wait for an explicit confirmation**:
<!-- INCLUDE:lang/09-merge.md#RD8-merge-megerosites -->
> **At the end of the answer put direct, clickable links to `test-report/validate/validation-report.md`, the review of the last round (`test-report/validate/round-NN/code-review.md`) and — if there was a dev test — `test-report/dev-test/dev-test-report.md`.**

Do not move on before the confirmation.

### The merge

After the confirmation:
```bash
# 0. The working tree: the bump (step 2) and the dev test evidence (3/e) are already committed. ONLY IF THE
#    WORKING TREE IS NOT CLEAN (e.g. the cell fixed in place in 3/d), a commit onto the cycle branch, after a secrets check:
python3 <platform-scripts-mappa>/secrets-check.py --paths specs/cycle-NN-<cycle-name>/test-report
git add <the fixed files> && git commit -m "cycle-NN: 09 - fixes of the cycle end"   # only if not clean

# 0/b. Closing the roadmap entry and the generated cycle-status — BEFORE the merge, on the cycle branch (so
#      the merge brings the closed roadmap; no separate closing commit lands on the main branch).
#      `roadmap-close.py` exit 1 → STOP: the cycle has no heading on the roadmap, do not guess.
python3 <platform-scripts-mappa>/roadmap-close.py specs/cycle-NN-<cycle-name>
python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name> --write
python3 <platform-scripts-mappa>/secrets-check.py
# in a training installation the warning at the top of the files (otherwise it writes nothing)
python3 <platform-scripts-mappa>/training_banner.py specs/roadmap.md specs/cycle-NN-<cycle-name>/cycle-status.md
git add specs/roadmap.md specs/cycle-NN-<cycle-name>/cycle-status.md specs/cycle-NN-<cycle-name>/ale-spec.version
git commit -m "cycle-NN: 09 - roadmap closed, cycle-status"

# 1. Switch to the main branch (the <field:f_main_branch> field of the `## <sec:cv_git_conventions>`
#    section of conventions.md, resp. the PR target of `## <sec:cv_merge_strategy>` — `main` by default)
git switch main

# 2–3. The merge by <field:f_merge_type> — EXACTLY ONE branch runs. The message is the title of the cycle
#      and the goal of the plan (in a quick-flow cycle from spec-plan.md). On the branch of skipping the dev test a
#      third paragraph is needed: -m "Without a dev test: <the reason> (root cause: <the Root cause line of the failure description>)".
#   squash — one commit on the main branch, without the commits of the cycle branch:
git merge --squash feature/cycle-NN-<cycle-name>
python3 <platform-scripts-mappa>/secrets-check.py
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

## 5. The closing message

**The `after_merge_deploy_test` anchor — after the merge, before the closing message:** `python3 <platform-scripts-mappa>/plugin-run.py --point after_merge_deploy_test --cycle-dir specs/cycle-NN-<cycle-name>` — once; its plugin instances (for example a `webhook` notification, a `jira` comment) learn from the cycle's files what happened. A `FAIL_*` is only a warning line in the closing message here (the phase's work has already happened); `exit 3` → a call of an `mcp` / `agent` instance, then the printed `--resume`. The anchor's folder (`test-report/<…>/plugins/`) hides itself from git — no commit is needed.

**Without a PR the cycle is closed by the green dev test and the merge** (without a deploy section by the merge): closing the roadmap entry and `cycle-status.md` already happened before the merge, on the cycle branch (step 4, 0/b), the merge brought the closed roadmap. `cycle-status.md` is a **generated file, not written by hand**: a rendering of the evidence, never a source — no gate ever reads it.

Tell the user that the cycle is closed, and give the starting prompt of the next cycle. **The DoD items outside the cycle** (the items of the spec marked `[outside the cycle: …]`): list them, each with who verifies it (CI / release / by hand) — the cycle did not prove them, they stay open after the merge. If there is no such item, this line is left out. **In a bugfix or a priority cycle** (the name has a `bugfix` or `priority` part — `cycle-NN.M_bugfix_…`, the old `bugfix-for-MM` too, `cycle-NN_priority_…`) the return to the suspended cycle is given by the tail of `phase-close.py` (the warning, the branch, the phase where it stopped, standing on the main branch the switch command, the synchronization command and the expected continuation) — do not rewrite it, and do not add your own `git switch` line. If the last line of the tail is the switch-back question, wait for the answer: on yes, if the worktree is clean (`git status --porcelain` is empty), run `git switch <branch>`, and say that `/clear` comes now, then the command of the tail; if the worktree is not clean, do not switch — say which files are not clean. On no you do not switch. If the tail has a `cd` line (the branch is in another worktree), there is no question: the user continues there, in a new session.

<!-- INCLUDE:lang/09-merge.md#zaro-uzenet -->
