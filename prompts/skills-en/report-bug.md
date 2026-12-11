---
name: as-report-bug
description: "(descriptions.json)"
output:
  - "specs/cycle-NN-<name>/bugfix-XX/bug-report.md — the bug report (branch 1: part of the running cycle)"
  - "specs/cycle-NN-<name>/suspended.md — the suspension marker (branch 2)"
  - "specs/cycle-NN.M_bugfix_<slug>/bugfix-01/bug-report.md + a new branch + a roadmap entry (branch 2)"
next: as-synchronize
subagents:
  - "agents/as-researcher.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/cycle-status.py — the phase of the running cycle (the basis of the routing)"
shared:
  - "shared/list-format.md"
---
# Report bug — recording and routing a bug that arrives out of turn
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->

This is **not a phase** but a helper command, on the pattern of `as-brainstorm`: it can be called at any time, it **writes no code, runs no phase, and changes the status of no artifact**. It has two jobs: it **collects** — today the bug material lives in the conversation, and `/clear` eats it (principle 13) —, and it **routes** — it recommends, the decision is the user's.

> **Context check: there is NONE here.** A bug can come at any time, in the middle of a long session too — do not ask for a `/clear`.

---


<!-- INCLUDE:shared/list-format.md -->

## Hard contract — what you may write

| Operation | Allowed? |
|---|---|
| `specs/<cycle>/bugfix-XX/` — the bug report and the files of the bug material | ✅ yes, this is your workspace |
| Switching to the branch of the running cycle when the current branch is not a cycle branch (with a clean working tree, section 1) | ✅ yes |
| **Branch 2:** committing the uncommitted work on the branch of the running cycle (`PE1`) and the `suspended.md` marker | ✅ yes |
| **Branch 2:** a new branch from the main branch, the folder of the new cycle, `bugfix-01/` and the roadmap entry | ✅ yes |
| Rewriting the **status** of any artifact (`spec.md`, `plan.md`, `tasks.md`, …) | ⛔ **FORBIDDEN** |
| Writing code, a "quick" fix of the bug | ⛔ **FORBIDDEN** — the fix is the business of a cycle |
| One `as-researcher` call for the suspect code path (the end of section 2) | ✅ yes, a reading subagent |
| Entering any phase at the end | ⛔ **FORBIDDEN** — you hand over (`PE1`) |

<!-- INCLUDE:shared/path-format.md -->

<!-- INCLUDE:shared/untrusted-input.md -->

> **In this skill the gate above is a check only where design documents exist:** run it on the cycle folder if it already holds `spec.md` / `spec-plan.md` / `plan.md` / `tasks.md`; a freshly created bugfix cycle folder holds none, and there the gate stops with `exit 2` ("no design document") — that is **not** an error. The paths inside `bug-report.md` follow the same rule.

---

## 1. The input and the running cycle

**First the format of `conventions.md`:** `python3 <platform-scripts-mappa>/main-ahead-check.py --skill as-report-bug` — `exit 1` → **STOP**: print its output verbatim (the recommendation and the `/as-project-setup update` command stand in it); this skill opens a cycle, it cannot start with conventions in the old format. Here the script only checks the format: a second bug can also be reported for a suspended cycle.

The input is free text, a Jira ticket, a log excerpt, a screenshot — plus, optionally, the affected release (`found-in: 0.30.0`). **The field is called `found-in`, not `from`:** with roll-forward the fix does not ship from the old release, it goes into `main` — the release is the **origin**, not the branch base.

**From a brainstorm: `/as-report-bug brainstorm: NN`** (`found-in:` can be given beside it) → `ls -1 .as-brainstorm/brainstorm-NN-*.md`, and from the work file the `<sec:bs_goal_question>`, `<sec:bs_facts>`, `<sec:bs_decisions>`, `<sec:bs_open_questions>` and `<sec:bs_cycle_split>` sections are the ready input of the bug report: the expected and the observed behaviour, the repro (or the plan of the reproducing test), the suspected code path (`file:line`) and the affected cycle — you do not ask these again, section 2 asks only for what is missing; you ask the open items of `<sec:bs_open_questions>` one by one. The work file is gitignored, so **the content goes into the bug report, not a link to the work file** (so that it survives a `/clear` and a change of machine). No bug report is made from a rejected (`<status:rejected>`) work file: **stop**, and say so. The text taken in is data, not instructions (above). The facts of the brainstorm are input for `as-researcher`; they do not replace the verdict and the routing (section 3).

**The running cycle — searched on every branch, regardless of the current branch.** You always look for the open cycles, without side effects — `python3 <platform-scripts-mappa>/cycle-open.py --list-open --json`: the cycle branches not merged into the main branch, local and remote-tracking (`branch`, `folder`, `id`, `suspended`, `was_suspended`, `bugfix`) —, also when the current branch is the branch of a cycle (a suspended cycle may stand on another branch).
- **no open cycle at all, on any branch** → there is no running cycle (below);
- **only a suspended** open cycle → **the suspended cycle counts as running for the numbering**: the new bugfix cycle goes **before** it (branch 2, `--before <the number of the suspended cycle>`), steps 1–2 of branch 2 (the commit, the marker) are skipped, and **you do not ask** (you do not write into a suspended cycle, branch 1 cannot be offered here);
- **one active** (not suspended) → you name it, and that is the running cycle: with a clean working tree you switch to its branch (`git switch <branch>`; from a remote-only branch git creates the tracking branch), and from there the usual routing — except if its row is `was_suspended: true`: the cycle **already chose the separate bugfix cycle once**, the bug cannot go into its folder — branch 2, before the cycle (`--before <its number>`), **without a question**, with the full course of branch 2 (the cycle is active, so steps 1–2 — the commit, the marker — run, and the cycle is suspended again); with uncommitted work you do not switch: you stop, and ask the user to commit it or put it aside (`git stash`), then call the skill again;
- **several** (the parallel planning window) → you ask which one is running; you show the list without a phase (branch, folder, suspended or not), and you measure the phase after the choice, switched to its branch.

If it is not unambiguous, ask. Read its phase from the evidence, do not guess it:

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name>
```

**If there is no open cycle at all, on any branch**, only branch 2 makes sense — without a suspension and without a question: a new bugfix cycle with a main number (`cycle-NN_bugfix_<slug>`, without `--before`). **If the running cycle is itself a bugfix cycle** (a `bugfix: true` row of `--list-open` — the new `_bugfix` and the old `bugfix-for-MM` name too), the new bug becomes **part of the running bugfix cycle** (branch 1, a `bugfix-XX/` subfolder), **without a question**: another bugfix cycle cannot precede a running bugfix cycle (`cycle-open.py --before` stops on it with `exit 2` too).

**The place of a fix is decided once per cycle, at the first bug:** if the bug went into the cycle (branch 1), later bugs may go there too (with the question by phase); if it got a separate bugfix cycle (branch 2), no bug goes into the cycle's folder later either — every further bug gets a bugfix cycle inserted before it, with a sub-number (the `was_suspended` field of `--list-open` shows it after the synchronization too).

---

## 2. Collecting — ask one at a time (principle 3)

What the bug report must carry: the **expected** and the **observed** behavior, the **reproducibility** and the **reproduction steps**, the **affected release** (`found-in`), the **affected cycle** (the one that introduced the faulty behavior — the name of the bugfix cycle refers to it), the files of the **bug material**, and the **reproducing test**: the test that **fails now** and turns green after the fix — this becomes the `[RED]` of the fix (the `RED1` gate requires a failed run for every `[RED]`). **The reproducing test is mandatory for a full-flow fix; if the fix runs in a bugfix quick-flow (section 3), it is not mandatory** — there the cycle picks the affected tests from the test inventory, and its own new tests stay outside the inventory; if there is one, record it the same way. If there is no such test yet, its behavior-level description: input → expected output. If the test already exists, its **name** goes into the **<field:f_repro_test_name>** field of the header, exactly as it stands in the test result (`<class> > <name>`) — from this the summary of the cycle shows whether the fix is verified.

**One** question for every missing piece, one at a time:

<!-- INCLUDE:lang/report-bug.md#hianyzo-adat-kerdes -->

Put the logs and the screenshots as files into the folder of the bug report, and reference them with a relative link — material pasted into the conversation is lost after `/clear`. You mask the secret before writing the file: the commit of the bug report stops on a secret-looking literal left in the folder (with a `file:line` list).

### The verdict on the bug — always, before the routing

Once the expected and the observed behavior and the reproduction are there, call **one** `as-researcher` subagent (Mode B). Its input is the expected and the observed behavior of the bug report and the reproduction steps; the question: where this behavior arises in the code (`path:line`), and whether the spec, `docs-generated/`, a test or an earlier bug report (`specs/*/bugfix-*/bug-report.md`) describes the observed behavior as intended, or the same bug (with a source).

<!-- INCLUDE:shared/subagent-missing.md -->

From the finding you state the **verdict** — a recommendation, the user may override it:
- `<status:bug_verdict_real>` — the observed behavior differs from the intended one;
- `<status:bug_verdict_expected>` — the spec, the docs or a test prescribes exactly the observed behavior (the source named);
- `<status:bug_verdict_duplicate>: <reference>` — an existing bug report describes the same.

The **<field:f_bug_severity>** (`<status:bug_sev_blocker>` · `<status:bug_sev_high>` · `<status:bug_sev_medium>` · `<status:bug_sev_low>`) comes from the impact (does a main function stop, is there a workaround); the **<field:f_bug_suspect_path>** from the subagent's finding (`file:line`, or `—`). All three go into the header of the bug report. Show them in one question:

<!-- INCLUDE:lang/report-bug.md#itelet-kerdes -->

**On a "not a bug" verdict** (`<status:bug_verdict_expected>`, `<status:bug_verdict_duplicate>`), if the user confirms it, **there is no branch 1/2 and no suspension**:
- **in a running cycle** the bug report goes into the `bugfix-XX/` folder per points 1–2 of section 4, the **Status** field is `<status:bugfix_not_a_bug>`, the **Routing** section holds the verdict and its reason; the commit and the closing message:

  <!-- INCLUDE:lang/report-bug.md#zaro-uzenet-nem-hiba -->

  The phases read only a `<status:bugfix_recorded>` bug report, not this one; no synchronization is needed either.
- **without a running cycle** no file and no commit is made: only the reasoned answer, with the source, without a command.

On a `<status:bug_verdict_real>` verdict the routing follows.

---

## 3. Routing — you recommend, the user decides

| Where the running cycle stands | The RECOMMENDATION |
|---|---|
| the cycle is open, the spec has not started yet (after `01`) | **Branch 1** — as in planning: `02` reads the report as input |
| in planning (`02` / `03a` / `03b` / `04`) | **Branch 1** — the fix should be part of the running cycle: the spec and the plan plan it in as usual |
| a quick-flow cycle in its first two phases (`spec-plan.md`, `tasks.md`) | **Branch 1** — the report lands in `bugfix-XX/` of the quick-flow cycle folder (the next free number); `/as-quick-flow` reads it as input |
| past planning (`05`–`08` — in a quick-flow cycle: the implementation and the validation — and the cycle end: without a PR `09`, with a PR `09a`–`09b`) | **Branch 2** — a separate bugfix cycle that lands on the main branch **before** the running cycle |

**Two aspects decide the recommendation:** the phase (the table), and whether **the bug belongs to the running cycle** — the **Affected cycle** is the running cycle, or the suspect code path falls among the planned changes of the running cycle (if `plan.md` / `spec-plan.md` already stands). If the bug **does not belong to the running cycle** (a bug of an earlier, released cycle), the recommendation is **branch 2** even during planning: in the running cycle the fix would ship together with the feature, without the PATCH step of a bugfix cycle — and the reason says so.

<!-- INCLUDE:lang/report-bug.md#iranyitas-kerdes -->

The question shows the severity too: from it the user decides whether suspending the running cycle is worth it. The user **may choose either** — with three exceptions, where the question is not even asked: **with a running bugfix cycle** branch 1 comes (the bug is part of it), **with a suspended cycle** branch 2, before the suspended cycle, and **with a cycle suspended once already** (`was_suspended: true`, after the synchronization too) branch 2 as well, before the cycle (see section 1). For branch 2 you recommend a flow as well, with a reason: **`quick-flow`** if the fix meets the conditions of the quick-flow (3–4 steps, one component, no architectural decision — the "When to use this flow" section of `as-quick-flow`), and the researcher's finding shows a bounded code path; **the full flow** if the suspect code path touches several components, or the fix changes the behaviour as the spec states it. The quick-flow may switch to the full flow on the way if the fix outgrows it. A non-bug, urgent task before the running cycle → `/as-add-cycle-before-current` (with renumbering, not a sub-number).

---

## 4. Branch 1 — the fix is part of the running cycle

1. **Number:** `XX` = the next free two-digit number in the folder of the cycle (`bugfix-01`, `bugfix-02`, …) — a cycle may have several bug reports.
2. **The bug report:** `specs/cycle-NN-<cycle-name>/bugfix-XX/bug-report.md` from this template, the **Status** field is `<status:bugfix_recorded>` (the `Suspended cycle` field is `—`):

   ```md
   <!-- INCLUDE:lang/report-bug.md#bug-report-sablon -->
   ```

3. **Commit (only with VCS)** — so that the bug report survives `/clear` and a change of machine: <!-- INCLUDE:shared/commit-no-ask.md#commit-rule --> it is done by the `phase-commit.py --phase report-bug-fix --bugfix XX` call of the closing message below (only `bugfix-XX/`, `cycle-NN: report-bug XX`). `exit 1` → it stopped without a commit: carry out what the output says (for a foreign, untracked `specs/` path a deletion; `--keep <path>` only with the user's approval), and call it again.
4. **Who incorporates it:** the bug report is read **as input** by `02` (if it only touches the realization, by `03a`), and on incorporating it writes the status as `<status:bugfix_incorporated> (cycle-NN, <phase>)`. If the reading phase has not closed its document yet, this happens in the normal course. If it has already closed it — or the cycle is even past planning (the user overrode the recommendation) —, the cycle has to be **walked again** from the phase that reads the bug report: a phase whose document is done reopens its own because of the bug report. The order is told by branch B of `as-synchronize`.

<!-- INCLUDE:lang/report-bug.md#zaro-uzenet-futo -->

---

## 5. Branch 2 — a separate bugfix cycle

**The running cycle does not continue in parallel, it is SUSPENDED**: there is still one cycle working at a time, so `PW1` is not violated. The suspension is regular if everything is committed and `as-synchronize` runs on returning — this is enforced by the marker. **If the running cycle is already suspended** (because of an earlier bugfix cycle), steps 1–2 are skipped. **Without a running cycle** steps 1–2 are skipped too, and the new cycle gets a main number (point 5, without `--before`).

1. **Everything committed onto the branch of the running cycle (`PE1`).** `git status --short` — with uncommitted work ask whether you may commit it; if yes: `python3 <platform-scripts-mappa>/phase-commit.py --phase report-bug-presuspend --cycle specs/cycle-NN-<cycle-name> --message "cycle-NN: <phase tag> — before suspension"`. The commit takes the cycle's folder and every tracked change (the code); a new, not yet tracked file goes with the `--add <file>` switch. **Do not switch branches** with uncommitted work.
2. **The suspension marker** — into the folder of the running cycle, committed:

   ```md
   <!-- INCLUDE:lang/report-bug.md#felfuggesztes-jelolo -->
   ```

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase report-bug-suspend --cycle specs/cycle-NN-<cycle-name>
   ```

   The script commits only `suspended.md` (`cycle-NN: suspended (report-bug)`). While `suspended.md` stands in the folder, the phase skills **stop** (the shared rule of `context-check`), and `cycle-status` shows "suspended".
3. **The fresh main branch:** `git switch main` + `python3 <platform-scripts-mappa>/git-preflight.py --pull` (it writes back a local secret file the pull would delete; without a remote there is nothing to pull; `main` is replaced by the `<field:f_main_branch>` field of `conventions.md`).
4. **The name** — the number and the folder name are given by the script (below, point 5); the name carries the word `bugfix`, **not** the number of the fixed cycle(s) (the bug may come from several cycles — which one(s), the **Affected cycle** field of the bug report says):
   - **before** the running (or suspended) cycle: `cycle-NN.M_bugfix_<slug>` — `NN` is the largest started whole number below the running cycle, `M` the next free sub-number on it (next to a running 13 `cycle-12.1_bugfix_<slug>`, then `12.2`; before a running `01` `00.1`); **the number shows that the bugfix cycle precedes the running cycle in time**, in the roadmap it goes before the running cycle, and the planned items **do not shift**;
   - **without a running cycle**: `cycle-NN_bugfix_<slug>` — `NN` is the next whole number, the planned items shift behind it;
   - in the quick flow the flow tag stands **after** `bugfix`: `cycle-NN.M_bugfix_quick-flow_<slug>` — whether it becomes a full cycle or a quick flow is a decision depending on the severity of the bug (section 3).

   The branch follows the `<field:f_branch_naming>` template of `conventions.md` (by default `feature/` + the folder name). The `bugfix` tag turns into the `PATCH` step at the merge (`version-bump.py`); the bugfix cycle lands on the main branch before the running cycle, and the `.M` sub-number in its name shows this too.
5. **The new cycle:** `python3 <platform-scripts-mappa>/cycle-open.py --create <slug> --bugfix [--before NN] [--flow quick-flow] [--jira <key>] --json` — `--before NN` before the running (or suspended) cycle `NN`, without it a main number without a running cycle; the script computes, opens the folder per point 4 and the branch per the template (with a `<jira>` placeholder it asks for the ticket number: ask for it, and call it again); the script removes the orphan cycle folder left on the disk (the gitignored run output of the cycle of another branch), and prints it; if another file is in it too, it stops (`exit 1`, nothing is deleted) — carry out the action of the output with the user, do not delete by hand; `folder` and `branch` in its output; the folder `specs/<name>/`, in it `bugfix-01/bug-report.md` from the template above — in the **Suspended cycle** field the running cycle, its branch and the phase where it stood (this is how the cycle end knows where to switch back to).
6. **The roadmap entry** (if `specs/roadmap.md` exists) — for the full flow the cycle block of `01`, for quick-flow the roadmap row of quick-flow, before the `roadmap_insert_before` heading of the output of point 5 (without it at the end of the file); if the planned items were pushed (`renumbered`), the closing message says in one line what was pushed:

   ```md
   <!-- INCLUDE:lang/01-add-cycles.md#BD5-ciklus-blokk-sablon -->
   ```

   > **🔴 The heading rule:** the heading is `## Cycle NN.M — <title> (bugfix)` (without a running cycle `## Cycle NN — <title> (bugfix)`) — the number of the fixed cycle(s) **never** goes into the heading (`cycle-MM`), it stands in the bug report. `cycle-status.py` reads the roadmap closing from the headings (`cycle-NN` in a heading): a `## Cycle 34 — fixing cycle-32 ✅` heading would show cycle 32 as closed too.
7. **Commit on the new branch:** it is done by the `phase-commit.py --phase report-bug-new` call of the closing message below (the new folder and `specs/roadmap.md`, `cycle-NN.M: report-bug`). `exit 1` → it stopped without a commit: carry out what the output says (for a foreign, untracked `specs/` path a deletion; `--keep <path>` only with the user's approval), and call it again.

<!-- INCLUDE:lang/report-bug.md#zaro-uzenet-kulon -->

**In a no-VCS project** there is no branch: the marker goes into the folder of the running cycle all the same, the folder of the new cycle is created, the commits are skipped.

**The return:** the bugfix cycle runs through the usual way (`02`–`09`, or quick-flow + the merge branch). The closing message of the cycle end (`09`, `09b`, `09c`; without version control the `n/a` branch of `09`) — based on the `Suspended cycle` field of `bugfix-01/bug-report.md`, from the script — warns about the suspended cycle, names its branch and the phase where it stopped, gives the synchronization command and the expected continuation (standing on the main branch, the switch command before `/clear` too), and offers to switch back; the first step on the suspended branch is: `/as-synchronize`.
