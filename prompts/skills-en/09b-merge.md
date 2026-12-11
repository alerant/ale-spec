---
phase: 09b
name: as-merge
description: "(descriptions.json)"
prerequisites:
  - "An opened PR for the cycle branch (as-create-pr has run)"
  - "specs/cycle-NN-<name>/test-report/validate/validation-report.md — the local validation closed with a green full round, no open Must fix"
  - "conventions.md `## <sec:cv_review_and_merge>` — `PR submission: yes`"
output:
  - "specs/cycle-NN-<name>/test-report/pr-validate/ — the validation of the PR round (the report, the counter, round-NN/ per round, failed-validation-NN.md on a halt), or on a skip the skipped.md with the evidence"
  - "A merged cycle branch (the PR merged according to the Merge strategy of conventions.md)"
  - "specs/cycle-NN-<name>/cycle-status.md — generated cycle status"
  - "specs/roadmap.md — the cycle closed"
prev: as-create-pr
next: as-write-spec
scripts:
  - "scripts/version-bump.py — bumping VERSION before the validation"
  - "scripts/pr-round.py — the condition for skipping the PR round (skip), the failure description of the generated documentation gate (describe)"
  - "scripts/ds22-gate-check.py — the gate of the generated documentation, if the validation fixed something"
  - "scripts/validate-gate-check.py --review-only --folder pr-validate — the merge gate"
  - "scripts/plugin-run.py — the phase's plugin anchors (before_merge, after_merge)"
  - "scripts/cycle-status.py — the generated cycle-status.md (--write)"
  - "scripts/roadmap-close.py — closing the cycle in the roadmap (✅), before the merge"
  - "scripts/secrets-check.py — before the closing commit: no tracked secret file under .alespec-secrets/"
shared:
  - "shared/training-stop-accept.md"
  - "shared/file-writes.md"
---
# 09b — Merge (with the validation of the PR round)
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/file-writes.md -->

---

This is the **second and last step of the end of the cycle on the PR path**: 9a-create-pr · **9b-merge ←**.

> **🔴 The validation is the gate BEFORE the code reaches the main branch.** The PR round runs **on the cycle branch**, on the code merged with the fresh main branch and bumped — the same validating skill as on the developer's machine (`/as-validate`, in a quick-flow cycle `/as-validate-quick-flow`), with the same tests, static checks and fix loop; only the round folder differs: `test-report/pr-validate/`. The code goes onto the main branch only after a green result. On a halt the shared main branch **stays untouched**, the PR stays open and the cycle branch lives.

> **The PR round is a formal gate, not the primary quality gate.** If the cycle branch was in sync with the fresh main branch before the local validation, the PR round finds nothing new — which is why it may be skipped in that case (2/a). If it fixes something nevertheless, the local validation was incomplete.

> **The place of the confirmation.** In isolated mode the user confirms before the merge (RD8). **In centralized mode the CI does not run this skill:** the CI does the PR round without merging, and after the green check a human merges the PR at the provider — that is a human decision too, and **it leaves a trace at the provider**. `/as-merge` is the path of PR-based projects without a central CI. Mergeability is stated by the policy of the provider; this skill only asks for it (step 3). _A recommendation for the branch policy:_ two required approvals, one from a Tester and one from a Developer, and "dismiss old approvals on a new commit" (on GitHub: *Dismiss stale pull request approvals*) — so that an approval given before the fix commit of the CI does not count.

---

## <field:f_prerequisite>

0. **Identifying the cycle:** the input is the folder of the cycle. In a machine run the adapter passes it — do not ask back. In an interactive run: <!-- INCLUDE:lang/common.md#ciklus-beazonositas -->

1. **`conventions.md`:** `## <sec:cv_merge_strategy>` + `## <sec:cv_review_and_merge>`. If `PR submission` is not `yes`, **STOP** — go to `as-merge-deploy-test`.

2. **Status gate:** in the full flow `tasks.md` / `plan.md` / `spec.md` = `<status:done>`, in a quick-flow cycle `tasks.md` = `<status:done>` — without the `[validate-loop]` marker. The report of the local validation (`test-report/validate/validation-report.md`) closed with a green full round.

3. **Doc-sync gate (only in the full flow):** `doc-sync-plan.md` exists, every item of it is ticked, there is no open question in `doc-sync-questions.md`.

---

## Plugin anchors

At the phase's two anchors the project's plugin instances run (`.alespec-plugins/`; the anchor runner is `plugin-run.py`; their folder is `test-report/merge/plugins/<anchor>/`, hidden from git). No bound instance → one line, and go on.

- **`before_merge`** — **now**, after the prerequisites, before the work:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point before_merge --cycle-dir specs/cycle-NN-<cycle-name>
  ```

  `exit 2` → stop, a human decides: the phase does not start working, `after_merge` runs with `--stopped` (there every `FAIL_*` only warns). In the central CI the merging script runs it too (without a model), before bringing in the main branch.
- **`after_merge`** — after the phase's work, before the closing message (below); a `FAIL_*` only warns here.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | a `plugin-run.py` call does not return `exit 0`, or you interpret its output (the exit codes, the model call, `--resume`, the re-run) -->

---

## Your task — four steps

1. **Bringing in the main branch and bumping the version.**
2. **The validation into the folder of the PR round** (`test-report/pr-validate/`) — or the stated skip, if the local PASS is for this same code.
3. **Mergeability** — according to the policy of the provider.
4. **The merge** — on a halt restoring the bump and the notification.

> **🔴 `ci-run-review-merge.sh` carries out the first three steps of this skill** (`CE11` — the step-code table in the header of the script: `CE4` + `CE4/b` · `CE5` · `CE7` + `CE7/b`, the failure branch `CE-FAIL`); not the fourth — the merge: on the centralized path a human merges the PR after the green check. If the steps of this skill change, the script has to be changed too, and vice versa. On the isolated PR path the developer runs this same skill on their machine.

---

## 1. Bringing in the main branch and bumping the version

```bash
git fetch origin
git log --oneline HEAD..origin/main
```

- **An empty list →** the main branch has not moved ahead, there is nothing to bring in.
- **Not empty →** bring the main branch into the cycle branch. The branch is pushed and there is a PR on it, so the right mechanics is the **merge** (a rebase would need a force-push on a branch under review, and would tear the developer's local branch apart):
  ```bash
  git merge origin/main
  ```
  **A roadmap conflict is not a question:** if `specs/roadmap.md` is among the conflicting files, first run `python3 <platform-scripts-mappa>/roadmap-merge.py --file specs/roadmap.md` — the script merges the three git versions (common ancestor, the cycle branch, the main branch) cycle section by cycle section, and `git add`s the result (during a rebase too; there again at every stopped commit, then `git rebase --continue`). `exit 0` → the roadmap is resolved; `exit 1` → both sides rewrote the same section substantively: STOP, the script names the section. For the other conflicting files the rule is unchanged.

  **On any other conflict do not invent the resolution** — this is a non-fixable case: **STOP**, the main branch is untouched, and tell the user which files conflict. In a machine run the CI entry point writes a failure description (`test-report/pr-validate/failed-validation-NN.md`) and stops with `exit 2`.

After that the **version bump**, with a single script call — BEFORE the validation, so that the round measures what lands:

```bash
python3 <platform-scripts-mappa>/version-bump.py specs/cycle-NN-<cycle-name> --base origin/main
```

- **The target is always computed from the `VERSION` of `main`, not from the working tree** — a re-run never bumps twice. The step type: the `major` value of the **<field:f_version_step>** field of `plan.md` (in a quick-flow cycle `spec-plan.md`) → `MAJOR`; the `bugfix` tag of the cycle name (`cycle-NN.M_bugfix_…`, the old `bugfix-for-MM` too) → `PATCH`; otherwise `MINOR`.
- **`exit 0`** → `VERSION` and the files changed by the **<field:f_version_sync_command>** table (per module, from its working directory; the `CHANGED` lines of the output, with the `version-bump.json` trace) go into the commit and onto the cycle branch **together** with the evidence of the validation — so the bump is part of the merge commit (PE1).
- **`exit 0` and `VERSION_STEP=NONE`** → **a support-code cycle:** the cycle has no product change (by the `## <sec:cv_support_code>` table of `conventions.md`), **there is no bump** — `VERSION` and the sync command did not run, the `CHANGED` line is only the trace, which goes into the commit together with the evidence of the validation. The validation of the PR round is then the support-code round (only the fast tests), on the basis of the same decision; the merge is the usual one.
- **`exit 1`** → the sync command failed, the bump is **restored**: **STOP** with the output, the validation and the merge do not run.
- **`exit 2`** → there is no `VERSION` on `main`, or it is not of semver form — **STOP** (`VERSION` is created by `00`).

---

## 2. The validation into the folder of the PR round

### 2/a. May it be skipped?

If the **`Skip PR validation if unchanged`** field of `## <sec:cv_review_and_merge>` is `yes`, measure whether the green full round of the local validation is for this same code:

<!-- INCLUDE:shared/python-cmd.md -->
```bash
python3 <platform-scripts-mappa>/pr-round.py skip specs/cycle-NN-<cycle-name> \
  --base origin/main --write
```

The condition: the last closed round of the local validation is a green full round, its `results.json` was made on a clean working tree, and its commit (a) already contains the current tip of the main branch, (b) there has been no code change since (outside the `specs/` and `docs-generated/` folders and the files of the framework — the installed framework files, `conventions.md` — so the report commit of the validation, the doc-sync, a reinstallation and opening the PR do not spoil it). If the `results.json` of the round also carries the fingerprint of the code, it decides instead of the clean working tree and (b): does the content of the validated code match that of `HEAD` — so a round that turned green on the uncommitted fixes of the fixing loop is valid as well, if the commit of `07` carried exactly that code.

- **`exit 0`** → the validation **does not run**: the script has written `test-report/pr-validate/skipped.md` (which local round, which commit, the SHA of the main branch). Go to step 3 — in this case the merge gate reads from the table of the local round.
- **`exit 1`** → the output tells why it may not be skipped: the validation runs (2/b). If the reason is an untracked file left out of the commit (it was in the validated code), the output also names the commit or the `.gitignore` line — pass this on to the user; without a fix the validation runs.
- The field is `no` (or missing) → the validation always runs.

### 2/b. The validation

Run the validating skill of the cycle type with the folder of the PR round — the same one the developer ran on their machine:

```
/as-validate input: @specs/cycle-NN-<cycle-name> round-folder: pr-validate
```

_(in a quick-flow cycle — there is `spec-plan.md`, there is no `plan.md`: `/as-validate-quick-flow input: @specs/cycle-NN_quick-flow_<cycle-name> round-folder: pr-validate`; for a bugfix cycle the folder is `cycle-NN.M_bugfix_quick-flow_<cycle-name>`.)_

- The skill runs by its own rules: fast tests → the static layer (the plugins of `validate_scan`, code review) → heavy tests; on a failure the fix loop, with at most **three fix attempts on one shared counter**; in a non-fixable case it stops at once and writes a failure description (`test-report/pr-validate/failed-validation-NN.md`). The details are in the skill.
- **If your platform cannot start a skill from a skill**, stop and give the user the command above; after the validation run this skill again. If the last closed round of `pr-validate/` is a green full round, and only the closing commit of the validation itself came after it, **do not run** the validation again — the gate of step 3 checks it.
- **The validation stopped** (a failure description was written) → the *Halt* section.

### 2/c. The gate of the generated documentation — only if the validation fixed something

If there was a **fix in the PR round** (in `pr-validate/failure-counter.json` a failed round stands before the green full round), the code changed, and `docs-generated/` may be outdated. In the full flow in that case — and also if under `pr-validate/` a not yet closed failure description of an earlier PR round, born from this gate, stands — run the machine gate:

```bash
python3 <platform-scripts-mappa>/ds22-gate-check.py docs-generated/ --marker cycle-NN \
  --spec-file specs/cycle-NN-<cycle-name>/spec.md --plan-file specs/cycle-NN-<cycle-name>/plan.md
```

- **`exit 0`** → go on. Close an earlier description born from this gate now: `python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN-<cycle-name> --folder pr-validate --ds22 --timestamp "<YYYY-MM-DD HH:MM>"`.
- **`exit 1`** → you do **not fix** the generated documentation: the doc-sync is human-driven. Put the output into a file, and have a failure description written from it for `08` — `python3 <platform-scripts-mappa>/pr-round.py describe specs/cycle-NN-<cycle-name> --kind ds22 --details-file <the file of the output>` —, then the *Halt* section.

---

## 3. Mergeability

1. **The merge gate** — the last closed round of the PR round, on a skip the last round of the local validation through the pointer of `skipped.md`:
   ```bash
   python3 <platform-scripts-mappa>/validate-gate-check.py \
     specs/cycle-NN-<cycle-name> --review-only --folder pr-validate
   ```
   There may be no open `<status:must_fix>` in the "<sec:round_findings>" table of the round, and the review of the round may not be unfinished (RV-INC). A failure → **STOP** (the validation did not close with a green full round).

2. **The closing — BEFORE the merge, on the cycle's branch** (so the closing is part of the PR and is on `main` too). Only after a green merge gate: <!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->
   ```bash
   python3 <platform-scripts-mappa>/roadmap-close.py specs/cycle-NN-<cycle-name>
   python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name> --write
   python3 <platform-scripts-mappa>/secrets-check.py
   # in a training installation the warning at the top of the files (otherwise it writes nothing)
   python3 <platform-scripts-mappa>/training_banner.py specs/roadmap.md specs/cycle-NN-<cycle-name>/cycle-status.md
   git add specs/roadmap.md specs/cycle-NN-<cycle-name>/cycle-status.md \
           specs/cycle-NN-<cycle-name>/ale-spec.version \
     && git commit -m "cycle-NN: 09b-merge - roadmap closed" && git push
   ```
   `roadmap-close.py` writes `✅` after the heading of the cycle (`exit 1`: there is no such heading — **STOP**, do not guess); usually `/as-create-pr` already wrote the `✅` into the PR — then the script only says so, and the commit carries the updated `cycle-status.md`. The push adds a commit to the PR, so an old approval at the provider may go stale: the order is intentional, and point 3 of this step measures the new state. **On a stop the roadmap stays untouched** (every stop arriving at this point is before it); if point 3 stops (waiting for approval), the closing is already on the cycle's branch, but it appears on `main` only with the merge.

3. **The state of the PR at the provider** — is it approved, and are the branch protection requirements met:
   ```bash
   gh pr view feature/cycle-NN-<cycle-name> --json state,reviewDecision,mergeStateStatus
   ```
   _(GitLab: the block below; Bitbucket: the access command of `conventions.md`.)_
   - **`reviewDecision: APPROVED` + no blocking check** → on to step 4.
   - **`reviewDecision` empty** (the repo has no required approval: no branch protection, or it asks for no review) **and `mergeStateStatus` is `CLEAN`, `HAS_HOOKS` or `UNSTABLE`** → on to step 4: the provider does not demand an approval, and it declared the PR mergeable. (This is the rule of the CI entry point too. You cannot approve your own PR anyway.)
   - **`mergeStateStatus: UNKNOWN`** → the provider is still computing after the push: ask again every few seconds, for at most a minute, and only then evaluate.
   - **anything else** (an open change request, `REVIEW_REQUIRED`, `BLOCKED`, `DIRTY`, `BEHIND`, a pending required check, a draft PR) → **STOP**: every machine gate is green, the PR is waiting for approval. Without this `RD8` would not be relocated but would **disappear**.

   **GitLab** (with a self-managed GitLab, on the host given by `GITLAB_HOST`) — the state of the merge request from the REST API (`glab mr view -F json` does not give `merge_status`, and gives `detailed_merge_status` only from GitLab 15.6 — empty on older ones):
   ```bash
   IID=$(glab mr view feature/cycle-NN-<cycle-name> -F json | python3 -c 'import json,sys; print(json.load(sys.stdin)["iid"])')
   glab api "projects/:id/merge_requests/$IID"   # state, draft, detailed_merge_status, merge_status, has_conflicts, blocking_discussions_resolved, head_pipeline
   ```
   - **`state` is not `opened`** → **STOP** (the MR is closed or already merged).
   - **There is a non-empty `detailed_merge_status`** (GitLab 15.6+): `mergeable` → on to step 4 (the provider has stated that the approval and the required pipeline are met); `checking`, `unchecked`, `preparing` or `approvals_syncing` → the provider is still computing: ask again every few seconds, for at most a minute; **anything else** (`not_approved`, `requested_changes`, `ci_must_pass`, `ci_still_running`, `conflict`, `need_rebase`, `draft_status`, `discussions_not_resolved`, `blocked_status` …) → **STOP**.
   - **There is no `detailed_merge_status`** (an older GitLab): on to step 4 only if **all** hold — `draft: false`, `has_conflicts: false`, `merge_status: can_be_merged`, `blocking_discussions_resolved: true`, and the `head_pipeline` is either absent or in state `success` / `skipped`. If `merge_status` is `unchecked` / `checking`, or the pipeline is `created` / `pending` / `running` → ask again every few seconds, for at most a minute. **Anything else** (draft, a conflict, `cannot_be_merged`, an open required discussion, a failed pipeline) → **STOP**. The required approval is then enforced by the provider itself at the merge (step 4).
   - The STOP text in both cases: every machine gate is green, the merge request waits for approval (or a fix), with the field that caused it — silence does not let it through.

---

## 4. The merge

According to the **<field:f_provider>** and **<field:f_merge_type>** fields of `## <sec:cv_merge_strategy>` of `conventions.md` — the switch from the value of <field:f_merge_type>: `squash` → `--squash`, `merge commit` → `--merge`, `rebase` → `--rebase`; on a missing or unknown value stop before the merge, and ask:

```bash
gh pr merge feature/cycle-NN-<cycle-name> <--squash | --merge | --rebase> --delete-branch=false
```

**On GitLab** the switch comes from the same field: `squash` → `--squash`, `merge commit` → no switch, `rebase` → `--rebase`; you do not ask for the source branch to be deleted (the branch policy decides — the pair of `--delete-branch=false` above); without `--auto-merge=false` `glab` would only set auto-merge instead of merging while a pipeline runs:

```bash
glab mr merge feature/cycle-NN-<cycle-name> --yes --auto-merge=false [--squash | --rebase]
```

If `glab mr merge` gives an error (for example a missing required approval or a failed required pipeline — on an older GitLab the fields of step 3 do not show these), **STOP** with the error message: the merge request waits for approval (or a fix).

_(Bitbucket: the access command of `conventions.md`. The merge type comes from the <field:f_merge_type> field there too.)_

> **Deleting the cycle branch is not the job of this step** — the branch policy of the provider decides about it. After the merge the cycle closes; what comes after it (dev deploy, dev test, release) belongs to the CI/CD of the project, outside the framework.
>
> **In isolated mode (there is a PR, but the merge happens on your machine)** the **confirmation of the user is mandatory** before the merge (RD8):
> <!-- INCLUDE:lang/09-merge.md#RD8-merge-megerosites -->

### Halt — the validation or a gate did not let it through

<!-- INCLUDE-TRAINING:shared/training-stop-accept.md -->

**The training acceptance here (only in a training installation):** if the failure description is under `test-report/pr-validate/`, the question comes before point 1. **On a yes:** point 1 (restoring the bump) is **left out**; the commit of point 2 goes onto the cycle branch with the record; point 3 (`after_merge --stopped`) does not run; then the *3. Mergeability* step comes — the script of the PR round sees the round as let through with the record. **On a no**, and if the stop has no failure description (a gate stopped), the points in order.

1. **Restore the bump** — the halted round does not take the `VERSION` along, otherwise it would conflict with the main branch moving ahead in the meantime; the re-run after the fix recomputes it:
   ```bash
   python3 <platform-scripts-mappa>/version-bump.py specs/cycle-NN-<cycle-name> --restore
   ```
2. **The evidence is in place — do not delete it, do not overwrite it.** Commit it and push it onto the cycle branch (the `test-report/pr-validate/` folder and the failure description): this way it is visible on the PR. The main branch is untouched, the PR stays open.
3. **The `after_merge` anchor on the stop branch** — once, its plugin instances (notification, Jira) learn from the cycle's files what happened; a `FAIL_*` only warns here:
   ```bash
   python3 <platform-scripts-mappa>/plugin-run.py --point after_merge --cycle-dir specs/cycle-NN-<cycle-name> --stopped
   ```
   `exit 3` → a call of an `mcp` / `agent` instance (by the printed rule), then the printed `--resume`. No bound instance → one line says so.
4. **The continuation belongs to the failure description:** its *How to continue* section gives the exact command (`input: @…/test-report/pr-validate/failed-validation-NN.md`). Write it out to the user word for word. For a code failure `06` continues, and the chain returns here from there; **for a drift proposal** (the PR round found a content gap) the user decides on `drift-NN` — after the approval the local `/as-validate` carries it through (the incorporation, the tasks of the drift, a full round), and the PR round runs again. If the failure **does not belong to this cycle** (a regression of another cycle, an environment failure), the description suggests no phase: the decision is a human one (a new cycle may start for it).

In a machine run the CI entry point does the same, and the continuation also goes into the PR comment.

---

## 5. Closing

**The `after_merge` anchor — after the merge, before the closing message:** `python3 <platform-scripts-mappa>/plugin-run.py --point after_merge --cycle-dir specs/cycle-NN-<cycle-name>` — once; its plugin instances (for example a `webhook` notification, a `jira` comment) learn from the cycle's files what happened. A `FAIL_*` is only a warning line in the closing message here (the phase's work has already happened); `exit 3` → a call of an `mcp` / `agent` instance, then the printed `--resume`. The anchor's folder (`test-report/<…>/plugins/`) hides itself from git — no commit is needed.

The roadmap and `cycle-status.md` were closed before the merge, in point 2 of step 3 (that is where they belong: the closing is part of the PR). Only the announcement of the next step is left here:

1. Announce the next step:
   **For a bugfix or a priority cycle** (the `bugfix` or `priority` tag of the name — `cycle-NN.M_bugfix_…`, the old `bugfix-for-MM` too, `cycle-NN_priority_…`) the return to the suspended cycle is given by the tail of `phase-close.py` (the warning, the branch, the phase where it stopped, standing on the main branch the switch command, the synchronization command and the expected continuation) — do not rewrite it, and do not add your own `git switch` line. If the last line of the tail is the switch-back question, wait for the answer: on yes, if the worktree is clean (`git status --porcelain` is empty), run `git switch <branch>`, and say that `/clear` comes now, then the command of the tail; if the worktree is not clean, do not switch — say which files are not clean. On no you do not switch. If the tail has a `cd` line (the branch is in another worktree), there is no question: the user continues there, in a new session.

<!-- INCLUDE:lang/09-merge.md#zaro-uzenet-merge -->
