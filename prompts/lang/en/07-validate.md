<!--
  The PROJECT-LANGUAGE blocks of `07-validate` (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/07-validate.md#<anchor>`.
  The blocks were moved here VERBATIM — do not rephrase, do not unify.
  The ANCHOR lines are NOT part of the inlined text, they are delimiters only (8.9).
  CAUTION: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:validation-report-sablon -->
# Validation report — cycle-NN-<cycle-name>

**Current status:** in progress | PASS | FAIL (stopped)
**Number of rounds:** N
**Last updated:** YYYY-MM-DD HH:MM

_Full round: every test, the static checks, a complete code review, the Definition of done and at the end the test review — a PASS can only come from such a round. Quick round: after a fix only the fast tests, the failed item and the review of the fix run. A validation has at most three fix attempts._

---

## Round 1 — YYYY-MM-DD HH:MM — full round — FAIL

**Trigger:** the first run of 07-validate | after fix N | confirming round | the continuation of an interrupted run
**Report folder:** `test-report/validate/round-01/`

### Steps (in execution order)

| # | Time | Step | What it ran | Result |
|---|---|---|---|---|
| 1 | 10:32 | Test category: `unit` (local · implement, validate) | `run-tests.py … --type gyors` | ✓ every fast test passed — 43 passed / 0 failed / 0 skipped |
| 2 | 10:33 | static checks | `static-checks.py --round-dir …/round-01` | ✓ the lint and the dependency check are green, the Sonar analysis started |
| 3 | 10:34 | Sonar quality gate | `sonar-gate.py --out …/round-01/sonar-report.md` | ✓ the gate passed — no blocking finding (MINOR: 3) |
| 4 | 10:41 | code review | `reviewer` — the complete diff (`main…cycle-07`) | ✗ 2 Must fix, 1 Suggested — see the Findings |
| 5 | — | heavy tests | — | skipped — the static layer failed |
| 6 | — | Test category: `rest-e2e` (remote · validate, dev-test) | — | skipped — no VPN in this round |
| 7 | 10:42 | test report check | `report-gate-check.py … --report-subdir test-report/validate/round-01` | ✓ every required report was produced — `unit-report.html` (88 KB) |
| 8 | 10:42 | Definition of done | `dod-check.py … --apply` | ✗ one item is not fulfilled: DoD-03 |
| 9 | — | the test review | — | skipped — the round is not green (it runs only at the end of the green full round) |

_The result cell states the conclusion first, then — if needed — the technical detail; an exit code alone is not a result. One step is one row: what is still running reads "started, still running", and on completion this row is overwritten._

### Findings

| Identifier | Severity | What is wrong | What became of it |
|---|---|---|---|
| MF-01 | Must fix | `verifyToken()` accepts the expired key as valid — `src/auth.ts:42` ([review](round-01/code-review.md)) | fixed in this round — failure 1 in a row |
| MF-02 | Must fix | … ([review](round-01/code-review.md)) | fixed in this round — failure 1 in a row |
| SG-01 | Suggested | the error message is repeated in two places — `src/auth.ts:80` ([review](round-01/code-review.md)) | fixed in this round |
| NH-01 | Nice to have | … ([review](round-01/code-review.md)) | not fixing — it is outside the scope of the cycle |
| DoD-03 | Must fix | the `correlationId` is missing from the response of the `/verify` endpoint | fixed in this round — failure 1 in a row |

_Every finding goes here: the items of the review and the items of the test review (`TMF-NN` …; a short sentence and a link to the review of the round, or to `test-review.md` — the complete description is there), the failed tests, the failed static checks and the unfulfilled DoD items (with a complete description). `What became of it` is one of: fixed in this round · open · not fixing, with a reason; for a `Must fix` item it also shows how many times in a row it has failed._

### Definition of done

| ID | Result | Justification |
|---|---|---|
| DoD-01 | ✓ | the token exchange returns 200 with the `<scope>` scope |
| DoD-03 | ✗ | the `correlationId` is missing from the response |

### Test reports

- The reports that got into the folder of the round, with their size (or: what is missing). _In a quick round the check is left out; list the fast-test reports that were actually produced in this case as well._

### Task completion

- Every task `[x]`: ✓ / ✗ (if ✗: the list of the unfinished tasks)

### Fix

- **The worklist:** `round-01/validate-task.md` — fix attempt 1 of three
- **Fixing agents:** `implement-fixer` 10:45 — its items: DoD-03; `review-fixer` 10:52 — its items: MF-01, MF-02, SG-01
- **The fix:** "the expiry check moved into `verifyToken()`; the `correlationId` goes into the response header"
- **Write scope and contract integrity:** ✓ the fix touched only the code and its own round folder, it did not weaken a test
  _(or: ✗ — a check in `auth.spec.ts` got looser → restored, the loop stopped, failure description: `failed-validation-01.md`)_

### Round verdict

FAIL → fix (N/3), then a quick round. | PASS → the fixes worked, the statuses change to `Done`. | Stopped — the three fix attempts are used up, or a non-fixable case came ([which one]) → a human decision is needed, failure description: `failed-validation-NN.md`.

---

## Round 2 — YYYY-MM-DD HH:MM — quick round — FAIL

_(the same structure; in the step table the rows of the heavy tests and of Sonar read "skipped — quick round", the review only looks at the open items of the previous round)_

---

## Round 3 — YYYY-MM-DD HH:MM — full round — PASS

_(confirming round: every step ran)_

---

## Overall summary

- **Final result:** PASS — after 3 rounds
- **Rounds:** 3 in total — 2 full, 1 quick
- **Re-run items:** `auth.spec.ts > refresh token rotation` (2 rounds), `DoD-03` (2 rounds)
- **Stop / human intervention:** there was none _(or: the name of the failure description and the reason of the stop)_
- **Temporary environment change:** [if there was a port swap: which one, and whether it was restored]

<!-- ANCHOR:LC2-megallas-prefix -->
[VALIDATE · <Failed Item> · fix attempt 3/3]             ← the three fix attempts are used up
[VALIDATE · <Failed Item> · recurring error]             ← it came back even after two fixes
[VALIDATE · <non-fixable case>]                          ← the loop stopped without a fix

<!-- ANCHOR:zaro-uzenet -->
4. Report: *"Validation succeeded. We can continue with step 8: documentation sync (08-doc-sync). Before starting the new phase, be sure to run a `/clear` command to empty the context, then use this command:*
   > ```
   > /as-doc-sync input: @specs/cycle-NN-<cycle-name>
   > ```
   > <doc-link:`/as-doc-sync`|skills-and-agents#as-doc-sync>"*

<!-- ANCHOR:megallas-folytatas-uzenet -->
> **[VALIDATE · <the reason of the stop> · fix attempt N/3]**
> *"The validation stopped, a human decision is needed: <the reason of the stop in one sentence — the three fix attempts are used up / which non-fixable case / the drift limit / in the PR round a drift proposal waits for a decision / the caller did not allow fixing>. What the loop tried: <one sentence>. What is to be done is recorded by a failure description: `test-report/<folder>/failed-validation-NN.md` — the error is probably in the <suggested phase> phase, because <reason>. I did not touch the status of the design documents, and I do not send you back to a design phase: an error of the plan and the spec is a mechanical fix or a drift. Run a `/clear` command, then continue like this:*
> ```
> /as-implement input: @specs/cycle-NN-<cycle-name>/test-report/validate/failed-validation-NN.md
> ```
> *<doc-link:the stop route|self-healing-loops#failed-validation>*
> *<a sentence or two about what has to be taken into account>. From there the process returns here along the usual path (full flow: 06 → 07; in a quick-flow cycle: phase 3 of the quick-flow → `/as-validate-quick-flow`)."*
>
> _The command is that of the suggested phase: code → `/as-implement` · generated documentation → `/as-doc-sync` · in a quick-flow cycle (`tasks.md` or the code) → `/as-quick-flow` · the drift proposal of the PR round → the user decides on `drift-NN`; after the approval `/as-validate input: @specs/cycle-NN-<cycle-name>` carries it through locally · the drift limit → the user decides (the cycle does not converge) · an environment failure → no phase: after fixing the failure `/as-validate input: @specs/cycle-NN-<cycle-name>` (in a quick-flow cycle `/as-validate-quick-flow`)._
> **At the end of the answer: a clickable link to the failure description and to `validation-report.md`.**

<!-- ANCHOR:validate-task-sablon -->
# Fix worklist — cycle-NN-<cycle-name>, round N

**Report:** `../validation-report.md` — round N
**Fix attempt:** N/3
**State:** <n> open · <n> done

_The failed items of the round that this fix corrects: every `Must fix`, and the `Suggested` / `Nice to have` chosen for fixing. The list is written by the orchestrator; the fixer agent writes only the tick of its own items and the `State` line, and logs its verifying runs into the `check-log.md` of this same folder. No fix goes into `tasks.md`. The list of a closed round is not rewritten._

- [ ] **MF-01** · code review · Must fix · fixer: `review-fixer`
      **What is wrong:** <the sentence of the table of the round — the complete description: `code-review.md`, under the identifier>
      **Where:** `src/auth.ts:42`
      **Evidence:** `code-review.md`
      **Check:** `<the command that confirms the fix — verbatim>`
- [ ] **DoD-03** · acceptance criterion · Must fix · fixer: `implement-fixer`
      **What is wrong:** <the complete description of the unfulfilled item>
      **Where:** <`file:line`, if known>
      **Evidence:** `results.json`, the output of `dod-check.py` in the step table of the round
      **Check:** `<the command>`

<!-- ANCHOR:failed-validation-sablon -->
# Failed validation NN — cycle-NN-<cycle-name>

**Status:** Open
**Check:** <the validation on the developer's machine (`test-report/validate/`) | the PR round (`test-report/pr-validate/`) | the dev test (`test-report/dev-test/`) | the gate of the generated documentation in the PR round>
**Evidence:** <the folder of the round, e.g. `test-report/validate/round-03/`>
**Suggested phase:** <`06` | `08` | `drift-NN` — the drift proposal of the PR round | quick-flow: `tasks.md` | none — an environment failure or the drift limit, a human decides>
**Predecessor:** <`failed-validation-MM.md` — if this is a new failure after an earlier description was incorporated; otherwise `—`>
**Created:** <YYYY-MM-DD HH:MM>

## What failed

<in full sentences, understandable for a reader who does not know the cycle: which test, check or acceptance criterion did not pass, and what it showed — with a `file:line` reference, with a relative link to the evidence file>

## Why the fix loop stopped

<the reason of the stop in one or two sentences: the three fix attempts ran out; in the PR round a content change would be needed (a drift proposal, for a human decision); the drift limit (a fourth drift would be needed); an environment failure; a human decision is needed>

## What the loop tried, and why it did not succeed

<one point per attempt: what it changed, and what the result was — if there was no fix attempt, say why>

## Which phase the failure may be in, and why

<the reasoning for the suggested phase: code → `06` · generated documentation → `08` · a content change in the PR round → the drift proposal · in a quick-flow cycle the `tasks.md` · environment or the drift limit → no phase. An error of the plan and the spec does not belong here: that is a mechanical fix or a drift>

## How to continue

<the exact entry command, for example:>
```
/as-implement input: @specs/cycle-NN-<cycle-name>/test-report/validate/failed-validation-NN.md
```
<one or two sentences on what has to be taken into account>

## Incorporation and closing

<A code failure (`06`) and a difference of the generated documentation (`08`) are incorporated by the phase you run with the command above, and on closing it writes the status as `Incorporated (<phase>)`; the user decides on a drift proposal. The description is closed (`Closed`) by the next green run of the check that created it. If a failure comes again instead, this description stays `Incorporated`, and a new description with a new number is made, which refers to this one. The number is continuous within the folder, and is not reused.>
