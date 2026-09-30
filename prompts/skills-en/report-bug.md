---
name: as-report-bug
description: "alespec - helper command. Recording and routing a BUG that arrives out of turn, at any time (L16-D10). It collects the bug material (expected and observed behavior, reproduction steps, the affected release, a reproducing test), asks about the missing data one at a time, and recommends based on the phase of the running cycle: the fix should be part of the running cycle (a 'bugfix-XX/' subfolder), or a separate bugfix cycle ('cycle-NN_bugfix-for-MM_<slug>'), for which it suspends the running cycle. It writes no code, runs no phase, changes no status."
output:
  - "specs/cycle-NN-<name>/bugfix-XX/bug-report.md — the bug report (branch 1: part of the running cycle)"
  - "specs/cycle-NN-<name>/suspended.md — the suspension marker (branch 2, L16-D31)"
  - "specs/cycle-KK_bugfix-for-MM_<slug>/bugfix-01/bug-report.md + a new branch + a roadmap entry (branch 2)"
next: as-synchronize-cycle
scripts:
  - "scripts/cycle-status.py — the phase of the running cycle (the basis of the routing)"
---
# Report bug — recording and routing a bug that arrives out of turn
<!-- INCLUDE:lang/output-language.md#output-language -->

This is **not a phase** but a helper command (L16-D10), on the pattern of `as-brainstorm`: it can be called at any time, it **writes no code, runs no phase, and changes the status of no artifact**. It has two jobs: it **collects** — today the bug material lives in the conversation, and `/clear` eats it (principle 13) —, and it **routes** — it recommends, the decision is the user's.

> **Context check: there is NONE here.** A bug can come at any time, in the middle of a long session too — do not ask for a `/clear`.

---

## Hard contract — what you may write

| Operation | Allowed? |
|---|---|
| `specs/<cycle>/bugfix-XX/` — the bug report and the files of the bug material | ✅ yes, this is your workspace |
| **Branch 2:** committing the uncommitted work on the branch of the running cycle (`PE1`) and the `suspended.md` marker | ✅ yes |
| **Branch 2:** a new branch from the main branch, the folder of the new cycle, `bugfix-01/` and the roadmap entry | ✅ yes |
| Rewriting the **status** of any artifact (`spec.md`, `plan.md`, `tasks.md`, …) | ⛔ **FORBIDDEN** |
| Writing code, a "quick" fix of the bug | ⛔ **FORBIDDEN** — the fix is the business of a cycle |
| Entering any phase at the end | ⛔ **FORBIDDEN** — you hand over (`PE1`) |

<!-- INCLUDE:shared/path-format.md -->

---

## 1. The input and the running cycle

The input is free text, a Jira ticket, a log excerpt, a screenshot — plus, optionally, the affected release (`found-in: 0.30.0`). **The field is called `found-in`, not `from`:** with roll-forward (L16-D8) the fix does not ship from the old release, it goes into `main` — the release is the **origin**, not the branch base.

**The running cycle:** the cycle of the current branch (`git branch --show-current` → `cycle-NN…`); if it is not unambiguous, ask. Read its phase from the evidence, do not guess it:

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name>
```

**If there is no running cycle** (you are on the main branch, every cycle is closed), only branch 2 makes sense — without a suspension.

---

## 2. Collecting — ask one at a time (principle 3)

What the bug report must carry: the **expected** and the **observed** behavior, the **reproducibility** and the **reproduction steps**, the **affected release** (`found-in`), the **affected cycle** (the one that introduced the faulty behavior — the name of the bugfix cycle refers to it), the files of the **bug material**, and the **reproducing test**: the test that **fails now** and turns green after the fix — this becomes the `[RED]` of the fix (the `RED1` gate requires a failed run for every `[RED]`). If there is no such test yet, its behavior-level description: input → expected output.

**One** question for every missing piece, one at a time:

<!-- INCLUDE:lang/report-bug.md#hianyzo-adat-kerdes -->

Put the logs and the screenshots as files into the folder of the bug report, and reference them with a relative link — material pasted into the conversation is lost after `/clear`.

---

## 3. Routing (L16-D10) — you recommend, the user decides

| Where the running cycle stands | The RECOMMENDATION |
|---|---|
| in planning (`02` / `03a` / `03b` / `04`) | **Branch 1** — the fix should be part of the running cycle: the spec and the plan plan it in as usual |
| past planning (`05`–`09`) | **Branch 2** — a separate bugfix cycle that lands on the main branch **before** the running cycle |

<!-- INCLUDE:lang/report-bug.md#iranyitas-kerdes -->

The user **may choose either**. For branch 2 also ask whether the full flow or `quick-flow` should run on it (for a small, well-bounded fix `quick-flow` is the natural choice).

---

## 4. Branch 1 — the fix is part of the running cycle

1. **Number:** `XX` = the next free two-digit number in the folder of the cycle (`bugfix-01`, `bugfix-02`, …) — a cycle may have several bug reports.
2. **The bug report:** `specs/cycle-NN-<cycle-name>/bugfix-XX/bug-report.md` from this template, the **Status** field is `<status:bugfix_recorded>` (the `Suspended cycle` field is `—`):

   ```md
   <!-- INCLUDE:lang/report-bug.md#bug-report-sablon -->
   ```

3. **Commit (only with VCS)** — so the bug report survives `/clear` and a change of machine:
   ```bash
   git add specs/cycle-NN-<cycle-name>/bugfix-XX/
   git commit -m "cycle-NN: report-bug XX"
   ```
4. **Who incorporates it:** in planning the next phase reads it **as input** (`02` and `03a`), and on incorporating it writes the status as `<status:bugfix_incorporated> (cycle-NN, <phase>)`. If the cycle is already past planning (the user overrode the recommendation), the cycle has to be **walked again** from the phase that reads the bug report — this is led by branch B of `as-synchronize-cycle`.

<!-- INCLUDE:lang/report-bug.md#zaro-uzenet-futo -->

---

## 5. Branch 2 — a separate bugfix cycle (L16-D11, L16-D16, L16-D31)

**The running cycle does not continue in parallel, it is SUSPENDED** (L16-D16): there is still one cycle working at a time, so `PW1` is not violated. The suspension is regular if everything is committed and `as-synchronize-cycle` runs on returning — this is enforced by the marker.

1. **Everything committed onto the branch of the running cycle (`PE1`).** `git status --short` — with uncommitted work ask whether you may commit it (`cycle-NN: <phase tag> — before suspension`). **Do not switch branches** with uncommitted work.
2. **The suspension marker** — into the folder of the running cycle, committed:

   ```md
   <!-- INCLUDE:lang/report-bug.md#felfuggesztes-jelolo -->
   ```

   ```bash
   git add specs/cycle-NN-<cycle-name>/suspended.md
   git commit -m "cycle-NN: suspended (report-bug)"
   ```

   While `suspended.md` stands in the folder, the phase skills **stop** (the shared rule of `context-check`), and `cycle-status` shows "suspended".
3. **The fresh main branch:** `git switch main` + `git pull --ff-only` (without a remote the `pull` is skipped; `main` is replaced by the `<field:f_main_branch>` field of `conventions.md`).
4. **The name** — a fresh cycle number with the **BQ2** formula of `01-add-cycles` (`KK`), and the descriptive tag pointing at the **affected** cycle (`MM`) (L16-D11):
   - full flow: `cycle-KK_bugfix-for-MM_<slug>`;
   - quick-flow: `cycle-KK_quick-flow_bugfix-for-MM_<slug>` — **the flow tag first, then the bugfix tag** (L16-D28).

   The branch follows the `<field:f_branch_naming>` of `conventions.md` (by default `feature/` + the name). The `bugfix-for-MM` tag turns into the `PATCH` step at the merge (`version-bump.py`), and the "logically precedes" information is not carried by the number but by the fact that it **lands first** on the main branch.
5. **The new cycle:** `git switch -c feature/<name>`, the folder `specs/<name>/`, in it `bugfix-01/bug-report.md` from the template above — in the **Suspended cycle** field the running cycle, its branch and the phase where it stood (this is how the cycle end knows where to switch back to).
6. **The roadmap entry** (if `specs/roadmap.md` exists) — for the full flow the cycle block of `01`, for quick-flow the roadmap row of quick-flow:

   ```md
   <!-- INCLUDE:lang/01-add-cycles.md#BD5-ciklus-blokk-sablon -->
   ```

   > **🔴 The heading rule:** the heading gets the `(bugfix for MM)` form — **never** `cycle-MM`. `cycle-status.py` reads the roadmap closing from the headings (`cycle-NN` in a heading): a `## Cycle 34 — fixing cycle-32 ✅` heading would show cycle 32 as closed too.
7. **Commit on the new branch:**
   ```bash
   git add specs/<name>/ specs/roadmap.md
   git commit -m "cycle-KK: report-bug"
   ```

<!-- INCLUDE:lang/report-bug.md#zaro-uzenet-kulon -->

**In a no-VCS project** there is no branch: the marker goes into the folder of the running cycle all the same, the folder of the new cycle is created, the commits are skipped.

**The return:** the bugfix cycle runs through the usual way (`02`–`09`, or quick-flow + the merge branch). The closing message of the cycle end — based on the `Suspended cycle` field of `bugfix-01/bug-report.md` — states the switch back; after that the first step on the suspended branch is: `/as-synchronize-cycle`.
