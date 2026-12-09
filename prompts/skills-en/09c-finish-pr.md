---
phase: 09c
name: as-finish-pr
description: "(descriptions.json)"
prerequisites:
  - "An opened PR for the cycle branch (as-create-pr ran), merged at the provider"
  - "conventions.md `## <sec:cv_review_and_merge>` — `PR submission: yes`"
output:
  - "The main branch brought in on the developer's machine; the cycle closed (the `✅` of the roadmap came with the PR)"
prev: as-create-pr
next: as-write-spec
scripts:
  - "scripts/finish-pr.py — the state of the PR from the provider, bringing in the main branch, the check of the roadmap closing"
  - "scripts/plugin-run.py — the after_merge anchor (on the isolated path)"
shared:
  - "shared/file-writes.md"
---
# 09c — Finishing the PR (after a PR merged at the provider)
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/file-writes.md -->

---

This is the **closing step of the PR cycle end when the PR was merged on the provider's web page**: 9a-create-pr · (9b-merge) · **9c-finish-pr ←**.

> **When it is needed.** The PR is often merged on the provider's web page (by the PR approver, or by the developer), and no alespec runs in the CI — or it runs, but the merge is a human click there as well. Then nothing on the developer's machine notices the merge: this skill closes the cycle. If you start the merge from your machine, that is the job of `/as-merge` (9b) — this skill is not needed after it.

> **What it does NOT do.** It does not validate, does not bump the version, does not ask for the approval, and does not merge: the CI runs the PR round the way the project wants (with an agent or without), and the provider's policy says whether the PR can be merged. The closing of the cycle (`✅` in the roadmap) came in with the PR — `/as-create-pr` wrote it on the cycle branch.

In this phase there is **no self-healing loop, no subagent, and no commit**.

---

## The PR of the setup — without a cycle

If the command comes **without a cycle** (`/as-finish-pr`, without `input:`), the working tree is on the setup branch (`/as-project-setup` opened it, `/as-create-pr` opened its PR): without a cycle argument `finish-pr.py` looks at the PR of the current branch, the roadmap check is skipped, and the `after_merge` anchor does not run either. The exit codes and the tasks are the same (below, step 1); the closing message: `phase-close.py --phase 09c --result pass` (without a cycle — the first open cycle of the roadmap, or `/as-add-cycles`).

---

## <field:f_prerequisite>

0. **Identifying the cycle** (not on the setup branch without a cycle — see above): if the user gave a cycle/file, use it, and do not ask back for confirmation; otherwise offer the latest `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before going on.

1. **`conventions.md`:** read the `## <sec:cv_merge_strategy>` and the `## <sec:cv_review_and_merge>` sections. If the file does not exist, STOP — go back to phase `00`. If its `PR submission` field is `no`, there is no PR in this project: the cycle end is `/as-merge-deploy-test` — say it, and stop.

---

## Your task

### 1. The state of the PR and bringing in the main branch

<!-- INCLUDE:shared/python-cmd.md -->
```bash
python3 <platform-scripts-mappa>/finish-pr.py specs/cycle-NN-<cycle-name>
```

The script asks the provider of `conventions.md` for the PR of the cycle branch (GitHub: `gh pr list`, GitLab: `glab mr list`), and only after a **merged** PR it brings in the main branch (`git fetch`, `git switch <main branch>`, `git merge --ff-only`). Print its output **word for word**. The entry gate (`main-ahead-check.py`) and this script are **two separate calls**: if the gate stops, this one does not run.

- **`exit 0`** → the PR was merged, the main branch is up to date — go on to step 2. If the output has the `⚠` line (the cycle is not closed on the roadmap of the main branch — the PR was opened with an earlier framework version), give its task to the user; the first commit of the next cycle brings the closing, this skill does not commit to the main branch.
- **`exit 1`** → **STOP**: the output says the reason and the task (the PR is still open, it was closed without a merge, there is no PR, the query failed — for example you are not logged in with the `gh` / `glab` CLI —, the working tree is not clean, or bringing in the main branch failed). Do not invent a workaround, do not switch branches by hand.
- **`exit 3`** → the script cannot ask the provider (for example Bitbucket). Ask the user, and wait for the answer:
  > *"I cannot query the state of the PR from the `<provider>` provider. Could you check on the provider's web page: was the PR of the `<branch>` branch merged? (yes / no)"*

  **Yes** → run it again with `--merged` (`finish-pr.py specs/cycle-NN-<cycle-name> --merged`), and evaluate it the same way. **No** → STOP: the merge at the provider comes first.

### 2. The `after_merge` anchor — only on the isolated path

If the `SDD mode` field of `conventions.md` is `isolated`, the plugin anchor after the merge runs now — once; its plugin instances (for example a `webhook` notification, a `jira` comment) know from the files of the cycle what happened:

```bash
python3 <platform-scripts-mappa>/plugin-run.py --point after_merge --cycle-dir specs/cycle-NN-<cycle-name>
```

A `FAIL_*` here is only a warning line in the closing message; `exit 3` → the call of an `mcp` / `agent` instance, then the printed `--resume`. No wired-in instance → one line says so.

**On the centralized path (`SDD mode: centralized`) it does not run:** the CI already ran it at the end of the PR round.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | a `plugin-run.py` call does not return `exit 0`, or you interpret its output (the exit codes, the model call, `--resume`, the re-run) -->

---

## 3. Closing

One sentence: the PR was merged (with its link), the main branch is up to date on your machine, the cycle is closed. **The DoD items outside the cycle** (the items of the spec marked `[outside the cycle: …]`): list them, each with who verifies it (CI / release / by hand) — the cycle did not prove them, they stay open after the merge. If there is no such item, this line is left out. Then the output of `phase-close.py`, **word for word** — the script chooses the next step from the roadmap (whether there is a next, still open cycle; in a bugfix cycle, if a suspended cycle waits for it, its continuation). If the last line of the output is the question of switching back, wait for the answer: on yes, if the working tree is clean (`git status --porcelain` is empty), run `git switch <branch>`, and say that now comes `/clear`, then the command of the tail; on no you do not switch.

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase 09c --result pass --cycle specs/cycle-NN-<cycle-name>
```
