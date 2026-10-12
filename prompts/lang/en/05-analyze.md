<!--
  The PROJECT-LANGUAGE blocks of `05-analyze` (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/05-analyze.md#<anchor>`.
  The blocks were moved here VERBATIM — do not rephrase, do not unify.
  The ANCHOR lines are NOT part of the inlined text, they are delimiters only (8.9).
  CAUTION: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:analyze-report-struktura -->
# Cycle NN: <title> — Analyze report

**Status:** IN_PROGRESS | PASS | FAIL
**Run:** YYYY-MM-DD HH:MM
**Current step:** <Iteration N · analysis | Iteration N · waiting for the user's decision | Iteration N · fixing | closed>
**Iterations:** <n> / <max X>
**Analyzed state:** main @ `<SHA>` · cycle branch `<branch>` @ `<SHA>` · fresh main brought in: <yes | not needed>

## Summary

_One or two sentences: how many iterations there were, how many findings each iteration produced, and
how the analysis closed. In human language, understandable without opening the design documents._

_Every iteration runs four analyses at the same time — duplication and under-specification · ambiguity
and coverage · convention conflict · executability —, plus the mechanical gate._

## Loop log

### Iteration 1 — first diagnosis

#### Checks run

| Check | Ran | Findings |
|---|---|---|
| duplication | ✓ | <count and severity, e.g. "1 Suggested" — or "0 — <what was looked at>"> |
| ambiguity | ✓ | … |
| under-specification | ✓ | … |
| convention conflict | ✓ | … |
| coverage | ✓ | … |
| executability | ✓ | … |
| mechanical gate | ✓ | … |

##### Executability checks

| Check | Result |
|---|---|
| The scripts and files run by the tasks | <e.g. "All of them exist, or an earlier task creates them." — on an error: "Error — see `AX-01`."> |
| The tests promised in the text of the plan | … |
| Whose files the plan prescribes | … |
| Status-updating task | … |
| The marking of the tasks | … |
| The steps that modify a shared environment | … |
| The file and line references | … |
| Text addressed to the agent in the documents | … |

#### Findings and the user's decision

| Identifier | Category | Severity | What is wrong (in short) | Target phase | The user asked for the fix |
|---|---|---|---|---|---|
| `G-01` | mechanical gate — <the rule of the gate> | Must fix | <the message of the gate> | 03-plan | mandatory |
| `AX-01` | executability | Must fix — <the name of the criterion> (`MKn`) | <one sentence> | 04-tasks | mandatory |
| `AF-01` | duplication | Suggested | <one sentence> | 03-plan | [x] |
| `AN-01` | convention conflict | Nice to have | <one sentence> | 03-plan | [ ] |

_The loop fixes a `mandatory` row without asking; `[x]` / `[ ]` is the decision of the user, and it
does not change afterwards; at a "your decision needed" row the loop stops, and the question to decide
is in the "How it would be correct" field._

**The task list of the iteration:** `analyze/iter-01/analyze-task.md` (the `mandatory` and the `[x]` rows).

#### Details

- **AX-01** · executability · Must fix — <the name of the criterion> (`MKn`) · `tasks.md:NN`
      **Evidence:** <the specifics the criterion prescribes, with a `file:line` reference — in a full sentence>
      **Why it blocks:** <what would happen in the `06` implementation or the `07` validation if it stays like this>
      **How it would be correct:** <the target state of the document, from the point of view before the fix — or, if a decision is needed, the question to decide>
      **Target phase:** <02-spec | 03-plan | 04-tasks>
- **AF-01** · duplication · Suggested · `plan.md:NN`, `plan.md:MM`
      **The contradiction:** <what one document says, where (`file:line`) ↔ what the other says, where (`file:line`); for a one-sided gap: what is missing, and what would expect it>
      **Why it may block:** <the concrete consequence>
      **How it would be correct:** <the target state>
      **Target phase:** <02-spec | 03-plan | 04-tasks>

#### Fix

- **Target phase:** <the earliest affected phase> · **Fixing agent:** <as-spec-fixer | as-plan-fixer | as-tasks-fixer> · **Regenerated phases:** <…> · **What came out:** <one or two sentences>
- **Questions:** <the questions asked (`PHASE/Qnn`) and the answers, or "there were none">
- **Result:** FAIL → Iteration 2

### Iteration 2 — re-analysis after the fixes of Iteration 1

_The same structure. An item that did not improve appears with the same identifier, marked "recurring,
from Iteration 1"; if it comes back even after two fixes, its cell is "your decision needed". What the
user did not ask for in an earlier iteration is not asked about again._

### Iteration 3 — re-analysis

_No findings._ **Result:** PASS

## Coverage of the approved plan

_From the gate output of the closing iteration, once. The `Covered` column tells whether the chain
from the requirement to the task exists; if an analysis finds that the task does not cover the
requirement in substance, or will not run, the row is `✗`, and the `Note` points to the finding._

| Requirement | Plan sections | Tasks | Covered | Note |
|---|---|---|---|---|
| `DoD-01` — <the requirement in short> | `[P-…]` | T001, T003 | ✓ | |

**Supporting plan sections (not tied to one DoD)**

| Plan section | Tasks | Note |
|---|---|---|
| `[P-…]` | T002 | <the reason of the supporting marking from the plan> |

**Requirements beyond `DoD-NN`:** <no gap | a list>

## Legend

_Identifiers: `G` = mechanical gate · `AF` = duplication and under-specification · `AC` = ambiguity and
coverage · `AN` = convention conflict · `AX` = executability._

_Severity: `Must fix` — mandatory, fixed without asking · `Suggested` — a suggested fix that may
block · `Nice to have` — a non-blocking refinement._

_`Must fix` criteria: `MK1` coverage gap · `MK2` contradicting specifics · `MK3` unexecutable task ·
`MK4` unprovable done · `MK5` violation of a mandatory rule · `MK6` dangerous operation without
protection._

<!-- ANCHOR:analyze-task-struktura -->
# Cycle NN: <title> — Analyze task list · Iteration N

**Report:** `../analyze-report.md` — Iteration N
**State:** <n> open · <n> being fixed · <n> question · <n> done

_Exactly the `mandatory` and `[x]` rows of the table of the iteration — no more, no less (a "your
decision needed" row when the answer of the user asks for a fix). The fixing agents get their input
from this; only the orchestrator writes the list. The list of a closed iteration is not rewritten._

- [ ] **AX-01** · executability · Must fix · target phase: 04-tasks
      **What has to be done:** <the "How it would be correct" field of the report, verbatim: the target state of the fix, without additions of your own>
      **Where:** `file:line` <(+ the other side: `file:line`)>
      **State:** open | being fixed | question (<PHASE>/Q<nn>) | done

<!-- ANCHOR:zaro-uzenet -->
   **The closing message:** the phase's own sentence, then the output of `phase-commit.py` — this call **commits too** (by the rules of the *Phase-closing commit*: the write boundary, secret protection, `cycle-status.md`, the commit with the exact message, the self-check), and the closing tail stands at the end of its output: run it, and pass it on **verbatim**; nothing after it. The tail gives the commit line, the link to the description of the next step, the `/clear` prompt and the command, in this order:

   > *"The analysis found the design documents consistent. We can continue with step 6 (implement)."*

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase 05 --cycle specs/cycle-NN-<cycle-name>
   ```

   _If the script cannot run, the tail by hand, in the same order:_
   > `Commit: <identifier> — <message>`
   > <doc-link:`/as-implement`|skills-and-agents#as-implement>
   > *Before starting the new phase, be sure to run a `/clear` command to empty the context, then use this command:*
   > ```
   > /as-implement input: @specs/cycle-NN-<cycle-name>/tasks.md
   > ```
