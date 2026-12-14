---
phase: 09a
name: as-create-pr
description: "(descriptions.json)"
prerequisites:
  - "full flow: specs/cycle-NN-<name>/tasks.md, plan.md, spec.md status: <status:done>, and the doc-sync (08) done"
  - "quick-flow: specs/cycle-NN-<name>/tasks.md, spec-plan.md status: <status:done>, and the narrow doc-sync (the validation's PASS branch) done — there is no 08"
  - "one call measures both: validate-gate-check.py <cycle> --pr-ready"
  - "specs/cycle-NN-<name>/test-report/validate/validation-report.md — no open Must fix in the table of the last closed round (the review gate of 07)"
  - "conventions.md `## <sec:cv_review_and_merge>` — `PR submission: yes`"
output:
  - "A pushed cycle branch + an opened PR at the provider of conventions.md"
  - "specs/cycle-NN-<name>/cycle-status.md — generated cycle status, committed before the push"
  - "specs/roadmap.md — the cycle closed (✅) on the cycle branch, part of the PR"
prev: as-doc-sync (full flow) · as-validate-quick-flow (quick-flow)
next: as-merge
scripts:
  - "scripts/validate-gate-check.py — the entry gate (--pr-ready, by flow)"
  - "scripts/roadmap-close.py — closing the cycle in the roadmap (✅), before the push, on the cycle branch"
  - "scripts/cycle-status.py — the generated cycle-status.md (--write)"
  - "scripts/plugin-run.py — the phase's plugin anchors (before_create_pr, after_create_pr)"
  - "scripts/drift-check.py — the gate of a pending drift and the check of the incorporation"
shared:
  - "shared/drift.md"
  - "shared/file-writes.md"
---
# 09a — Creating the PR
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/file-writes.md -->

<!-- INCLUDE:shared/drift.md#drift-gate -->

---

We develop software in spec driven development. The development is split into cycles. Every cycle is an independently developable, independently testable part of the whole implementation.

This is the **first step of the end of the cycle on the two-step (PR) path**: **9a-create-pr ←** · 9b-merge.

> **Why two skills and not one interrupted phase.** Once the PR appears, **external actors** have a say in the process (the PR approver, the CI/CD). The skill boundary is the best interruption tolerance (principle 13): the trace left on disk is the **phase boundary** itself, not a marker — the agent after a `/clear` knows where things stand from which skill is called next.

> **The topology is decided by the presence of a PR, not by the mode.** This chain is the same in **isolated** SDD too if there is a PR submission — the only difference is that on the isolated path the developer runs the PR round on their machine with `as-merge`, on the centralized path the CI does it, without merging.

---

## The PR of the setup — without a cycle

If the command comes **without a cycle** (`/as-create-pr`, without `input:`), and the working tree is on a setup branch (its name carries `project-setup` — `/as-project-setup` opened it, `setup-branch.py`), this is **the PR of the setup**: the gates of the cycle (status, review, doc-sync, `cycle-status.md`, roadmap, plugin anchors) are skipped. On another branch, without a cycle, point 0 below (identifying the cycle) comes.

1. **`conventions.md`, login, working tree:** points 1, 1.c, 1.d and 2 of the prerequisites the same way (`PR submission: no` is a question here too; with an unclean working tree the usual rule).
2. **Integration update (W2):** according to section 2 below (`git fetch origin`, bringing in the main branch) — on a conflict do not invent the resolution: STOP.
3. **Pushing and the PR — with a single push:**
   ```bash
   git push -u origin <the setup branch>
   ```
   The title of the PR is `project setup: <the main change in half a sentence>`, its description the list of the setup's commits and the changed files (`git log --oneline origin/<main branch>..HEAD`, `git diff --stat origin/<main branch>...HEAD`) — on GitHub `gh pr create --base <target> --head <branch> --title … --body …`, on GitLab `glab mr create --source-branch <branch> --target-branch <target> --title … --description … --yes`, on Bitbucket according to the access command of `conventions.md`. **Do not merge** the PR.
4. **Closing message:** the link of the PR in one sentence, then the output of `phase-close.py`, verbatim:
   ```bash
   python3 <platform-scripts-mappa>/phase-close.py --phase 09a --result pass
   ```

---

## <field:f_prerequisite>

0. **Identifying the cycle** (not on the setup branch without a cycle — see above): if the user named a cycle/file — or, in a machine run, the adapter passed it (`input: @specs/…`) —, use that, and do not ask back for confirmation; otherwise offer the most recent `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before moving on.

1. **`conventions.md`:** read the `## <sec:cv_merge_strategy>` and the `## <sec:cv_review_and_merge>` section. If the file does not exist, STOP — they should return to phase `00`.

1.b **Topology check — here it is a QUESTION, not an error.** If the `PR submission` field is `no`, the project works without PRs. This is **not a policy violation**: a superfluous PR is harmless and revocable (the two directions are not symmetric). Ask, and wait for the answer:
   <!-- INCLUDE:lang/09-merge.md#pr-felesleges -->
   If the user chooses `as-merge-deploy-test`, redirect there and stop.

1.c **GitHub login — before any other work.** If the provider of `## <sec:cv_merge_strategy>` is GitHub (the PR is opened by `gh pr create`): run `gh auth status`. A non-zero exit code → **STOP**, before the doc-sync probe, bringing in the main branch and the push — do not try to log in with another token or another way:
   <!-- INCLUDE:lang/09-merge.md#gh-belepes -->
   With another provider this point is skipped. In a non-interactive (CI) run `gh auth status` is green next to `GH_TOKEN`; if it is not, by the CI rule below the question = STOP.

1.d **GitLab login — before any other work.** If the provider of `## <sec:cv_merge_strategy>` is GitLab (the merge request — the GitLab PR — is opened by `glab mr create`): run `glab auth status` (with a self-managed GitLab, on the host given by `GITLAB_HOST`). A non-zero exit code → **STOP**, before the doc-sync probe, bringing in the main branch and the push — do not try to log in with another token or another way:
   <!-- INCLUDE:lang/09-merge.md#glab-belepes -->
   With Bitbucket and a local provider this point is skipped. In a non-interactive (CI) run `glab auth status` is green next to `GITLAB_TOKEN`; if it is not, by the CI rule below the question = STOP.

2. **Working tree check:** `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> We do **not** switch branches here: we stay on the own branch of the cycle, that is what we push.

3. **The gate of opening the PR — one call:**

   ```bash
   python3 <platform-scripts-mappa>/validate-gate-check.py specs/cycle-NN-<cycle-name> --pr-ready
   ```

   The script knows the cycle's flow from the files (`plan.md` → full; `spec-plan.md` without `plan.md` → quick-flow), and measures by flow: the documents `<status:done>` (full: `spec.md`, `plan.md`, `tasks.md`; quick-flow: `tasks.md` `<status:done>` and `spec-plan.md` `<status:ready_for_tasks>` — the validation writes `<status:done>` into `tasks.md` only), no `[validate-loop]` marker, the review gate (RV1 — the description of the PR is built from the round's review, a PR opened with an open Must fix discredits the review), the doc-sync (full: `doc-sync-plan.md` without an unfinished item or an open question, a green DS22; quick-flow: the narrow doc-sync's DS22 with the cycle's marker — it asks for no `doc-sync-plan.md` and no `08`), and DS23.2 (below, section 1). `exit 0` → go on. `exit 1` → **STOP**: pass on the ✗ lines verbatim — each names the command that makes it up too (in the full flow `/as-validate` or `/as-doc-sync`, in the quick-flow `/as-validate-quick-flow`). `exit 2` → **STOP**: the reason printed.
---

## Plugin anchors

At the phase's two anchors the project's plugin instances run (`.alespec-plugins/`; the anchor runner is `plugin-run.py`; their folder is `test-report/create-pr/plugins/<anchor>/`, hidden from git). No bound instance → one line, and go on.

- **`before_create_pr`** — **now**, after the prerequisites, before the work:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point before_create_pr --cycle-dir specs/cycle-NN-<cycle-name>
  ```

  `exit 2` → stop, a human decides: the phase does not start working, `after_create_pr` runs with `--stopped` (there every `FAIL_*` only warns). It runs in the central CI too (the CI may run the PR opening as well); the CI pre-checks the instances of both anchors before starting the agent.
- **`after_create_pr`** — after the phase's work, before the closing message (below); a `FAIL_*` only warns here.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | a `plugin-run.py` call does not return `exit 0`, or you interpret its output (the exit codes, the model call, `--resume`, the re-run) -->

---

## Your task

1. **Pre-merge doc-sync check** (DS23.2) — has code changed since `08` (in the quick-flow since the last green validation round): the entry gate (`--pr-ready`) measures it.
2. **Integration update:** bringing the main branch into the cycle branch (W2) — so that we do not open the PR on an obsolete base.
3. **Opening the PR with a single push:** the commit of the roadmap closing and the generated cycle status, pushing the cycle branch and creating the PR. <!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->
4. **Handover:** on the isolated path to `as-merge`, on the centralized path to the CI; if the PR is merged on the provider's web page, `as-finish-pr` closes after the merge.

> **🔴 The validation of the PR round does NOT run here.** On this path the validation of the code merged with the fresh main branch happens in the **`as-merge`** phase, **before** the code reaches the main branch. Here only the PR is opened.

In this phase there is **no self-healing loop and no subagent**.

---

## 1. Pre-merge doc-sync check (DS23.2)

The entry gate (`validate-gate-check.py --pr-ready`) has measured it already, in its `DS23.2` line:

- **full flow:** has code changed since the cycle's last `08-doc-sync` commit — if so, the action is `/as-doc-sync input: @specs/cycle-NN-<cycle-name>` (on the final code);
- **quick-flow:** has code changed since the last green validation round (by the round's commit and code fingerprint — the quick-flow has no `08`, the generated documentation is updated by the validation's PASS branch with the narrow doc-sync) — if so, the action is `/as-validate-quick-flow input: @specs/cycle-NN-<cycle-name>`, which reruns the narrow doc-sync too; you do **not** recommend `/as-doc-sync` then.

Continue only after a green gate.

---

## 2. Integration update (W2)

```bash
git fetch origin
git log --oneline HEAD..origin/main
```

_In place of `main` comes the **<field:f_main_branch>** field of the `## <sec:cv_git_conventions>` section of `conventions.md`. There is **deliberately no `$( )` substitution** in the command (allowlistability)._

- **An empty list** → continue with opening the PR.
- **A non-empty list** → bring the main branch into the cycle branch (`git rebase origin/main` if the branch is not pushed yet; `git merge origin/main` if it already is), then look at what came in (`git diff --name-only "$PRE" HEAD`):
  - **source code or a test changed** → the validation of `as-merge` will run on it anyway; if the change brought in touches the scope of the cycle, **STOP**, back to the validation (full flow: `07`, `/as-validate`; quick-flow: `/as-validate-quick-flow`).
  - **only `docs-generated/` / `conventions.md` / `specs/test-conventions.md`** → **STOP**, back to the doc-sync (full flow: `08`, `/as-doc-sync`; quick-flow: `/as-validate-quick-flow` — the narrow doc-sync is part of the validation).
  - **only the `specs/cycle-MM-*/` folders of other cycles** → nothing to do.

On a conflict the *Handling a merge conflict* rules of `as-merge-deploy-test` apply: do not invent the resolution, and in an ambiguous case STOP + ask.

---

## 3. Opening the PR

1. **Closing the roadmap and the generated cycle status — before the push:**
   <!-- INCLUDE:shared/python-cmd.md -->
   ```bash
   python3 <platform-scripts-mappa>/roadmap-close.py specs/cycle-NN-<cycle-name>
   python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name> --write
   ```
   `roadmap-close.py` writes a `✅` after the heading of the cycle (`exit 1`: no such heading — **STOP**, do not guess). So the closing is **part of the PR**: if the PR is merged on the provider's web page, the closed roadmap gets to `main` without a separate closing commit. If the PR is rejected, the cycle goes on on its own branch, and the new PR carries the same. `cycle-status.md` is a **generated file**: a rendering of the evidence, never a source. If the roadmap, `cycle-status.md` or the `ale-spec.version` file of the cycle folder changed, commit them onto the cycle branch — only these three files; if none changed, there is no commit:
   ```bash
   # in a training installation the warning at the top of the files (otherwise it writes nothing)
   python3 <platform-scripts-mappa>/training_banner.py specs/roadmap.md specs/cycle-NN-<cycle-name>/cycle-status.md
   git add specs/roadmap.md specs/cycle-NN-<cycle-name>/cycle-status.md specs/cycle-NN-<cycle-name>/ale-spec.version
   git commit -m "cycle-NN: 09a-create-pr"
   ```
2. **Pushing the branch — a single push:**
   ```bash
   git push -u origin feature/cycle-NN-<cycle-name>
   ```
3. **Creating the PR** according to the provider and the target branch of the `## <sec:cv_merge_strategy>` section of `conventions.md`. Let the PR description be the content of the review of the last (PASS) round (`test-report/validate/round-NN/code-review.md`, with the concrete round number):
   - **GitHub:** `gh pr create --base <target> --head feature/cycle-NN-<cycle-name> --title "cycle-NN: <title>" --body-file specs/cycle-NN-<cycle-name>/test-report/validate/round-NN/code-review.md`
   - **GitLab:** `glab mr create --source-branch feature/cycle-NN-<cycle-name> --target-branch <target> --title "cycle-NN: <title>" --description "$(cat specs/cycle-NN-<cycle-name>/test-report/validate/round-NN/code-review.md)" --yes` (without `--source-branch` and `--yes` `glab` would ask interactively)
   - **Bitbucket:** according to the access command of `conventions.md`, over the REST API or the CLI.
4. **Do NOT merge the PR**, and do **not** switch to the main branch — on the isolated path the merge is the job of `as-merge`, on the centralized path (and if the PR is merged on the provider's web page) it is up to a human on the PR; accepting the PR is a human decision on both paths. After the PR is opened, **do not commit and do not push** onto the cycle branch: every push on the PR starts a new CI round.

> **A non-interactive (CI) run:** if the skill would want to ask something in this mode (a missing target branch, an ambiguous provider configuration), **the question = STOP**: write the question into `specs/cycle-NN-<cycle-name>/create-pr-questions.md`, run the `after_create_pr` anchor on the stop branch (`plugin-run.py --point after_create_pr --cycle-dir specs/cycle-NN-<cycle-name> --stopped` — its plugin instances, for example a notification, learn from the question file what happened), and the adapter returns with `exit 2`. Do not invent an answer.

---

## 4. Closing and handover

**The `after_create_pr` anchor — after opening the PR, before the closing message:** `python3 <platform-scripts-mappa>/plugin-run.py --point after_create_pr --cycle-dir specs/cycle-NN-<cycle-name>` — once; its plugin instances (for example a `webhook` notification, a `jira` comment) learn from the cycle's files what happened. A `FAIL_*` is only a warning line in the closing message here (the phase's work has already happened); `exit 3` → a call of an `mcp` / `agent` instance, then the printed `--resume`. The anchor's folder (`test-report/<…>/plugins/`) hides itself from git — no commit is needed.

1. Give the user the PR link and the next step. **The DoD items outside the cycle** (the items of the spec marked `[outside the cycle: …]`): list them, each with who verifies it (CI / release / by hand) — the cycle did not prove them, they stay open for the PR's run and after the merge. If there is no such item, this line is left out. `phase-close.py` gives the closing tail according to the `SDD mode` field of `conventions.md`: on the isolated path the next command is `/as-merge`, with one line saying that if the PR is merged on the provider's web page, `/as-finish-pr` closes after the merge; on the centralized path the CI runs the PR round, after the green check the developer merges the PR at the provider, and **after the merge** `/as-finish-pr` closes the cycle on their machine (on a rule-based cycle end — `.ci/README.md`, `CI_AGENT="none"` — the framework does not run on CI: the rules of the provider take the PR, and the tail is `/as-finish-pr` the same way). For a bugfix or a priority cycle the continuation of the suspended cycle is given by the tail of the closing step (`/as-merge` or `/as-finish-pr`), not by this one.

<!-- INCLUDE:lang/09-merge.md#zaro-uzenet-create-pr -->
