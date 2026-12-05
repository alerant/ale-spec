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
**Re-validation:** Re-validation after incorporating `dev-test/failed-validation-01.md` (`drift-03`). _(only in a validation after incorporating a failure description — `round-log.py open --revalidation` writes it, also into the first sentence of the verdict of the round)_

_Full round: every test, the static checks, a complete code review, the Definition of done and at the end the test review — a PASS can come from such a round. Quick round: after a fix only the fast tests, the failed item and the review of the fix run. Support-code round: if the cycle has no product change (only test support code changed), only the fast tests run — a PASS can come from it too. A validation has at most three fix attempts._

---

## Round 1 — YYYY-MM-DD HH:MM — full round — FAIL

**Trigger:** the first run of 07-validate | after fix N | confirming round | the continuation of an interrupted run
**Report folder:** `test-report/validate/round-01/`

### Test steps

_What this table shows: the steps of the round in the order of execution — what ran, and its result in a word and a sentence. The items are in the next table._

| # | Time | Step | What it ran | Result |
|---|---|---|---|---|
| 1 | 10:32 | Test category: `unit` (local · implement, validate) | `run-tests.py … --type gyors` | ✓ every fast test passed — 43 passed / 0 failed / 0 skipped |
| 2 | 10:33 | the plugins of `validate_scan` | `plugin-run.py --point validate_scan --round-dir …/round-01` | ✓ the lint, the dependency check and the code analysis (`01-sonar-local`: the Quality Gate passed, no blocking finding) are green |
| 3 | 10:41 | code review | `as-reviewer` — the complete diff (`main…cycle-07`) | ✗ the review found a blocking item — see the Findings |
| 4 | — | heavy tests | — | skipped — the static layer failed |
| 5 | — | Test category: `rest-e2e` (remote · validate, dev-test) | — | skipped — no VPN in this round |
| 6 | 10:42 | test report check | `report-gate-check.py … --report-subdir test-report/validate/round-01` | ✓ every required report was produced — `unit-report.html` (88 KB) |
| 7 | 10:42 | Definition of done | `dod-check.py … --apply` | ✗ not every item is fulfilled — see the Findings |
| 8 | — | the test review | — | skipped — the round is not green (it runs only at the end of the green full round) |

_The result cell states the conclusion first, then — if needed — the technical detail; an exit code alone is not a result. One step is one row: what is still running reads "started, still running", and on completion this row is overwritten._

### Findings

_What this table shows: every finding of the round and its state at the closing of the round — `new`: this round found it; `open`: carried over from an earlier round, and it still fails; `closed`: fixed in an earlier round, this round confirmed it; `not fixing`: a conscious decision, with a reason._

| Identifier | Severity | What is wrong | State |
|---|---|---|---|
| MF-01 | Must fix | `verifyToken()` accepts the expired key as valid — `src/auth.ts:42` ([review](round-01/code-review.md)) | new |
| MF-02 | Must fix | … ([review](round-01/code-review.md)) | new |
| SG-01 | Suggested | the error message is repeated in two places — `src/auth.ts:80` ([review](round-01/code-review.md)) | new |
| NH-01 | Nice to have | … ([review](round-01/code-review.md)) — not fixing: it is outside the scope of the cycle | not fixing |
| DoD-03 | Must fix | the `correlationId` is missing from the response of the `/verify` endpoint | new |

_Every finding goes here: the items of the review and the items of the test review (`TMF-NN` …; a short sentence and a link to the review of the round, or to `test-review.md` — the complete description is there), the failed tests, the failed static checks and the unfulfilled DoD items (with a complete description). The `State` is valid at the closing of the round, and it is not rewritten after the fix; in a later round the same item is `open — failure 2 in a row` (if it still fails) or `closed — <what changed>` (if that round confirmed it). The counter stands only on the `open` rows._

### Definition of done

| ID | Result | Justification |
|---|---|---|
| DoD-01 | ✓ | the token exchange returns 200 with the `<scope>` scope |
| DoD-03 | ✗ | the `correlationId` is missing from the response |

### Test reports

- The reports that got into the folder of the round, with their size (or: what is missing). _In a quick round the check is left out; list the fast-test reports that were actually produced in this case as well._

### Task completion

- Every task `[x]`: ✓ / ✗ (if ✗: the list of the unfinished tasks)

### Fixed items

_What this table shows: the fix that ran after the round, item by item — what changed, and in which file. The machine compares the file list with the files that actually changed; whether the fix succeeded is shown by the `closed` state in the next round._

| Item | What changed | Files |
|---|---|---|
| DoD-03 | the `correlationId` goes into the response header | `src/verify.ts` |
| MF-01 | the expiry check moved into `verifyToken()` | `src/auth.ts` |
| MF-02 | … | `src/auth.ts`, `src/auth.test.ts` |
| SG-01 | the error message stands in one place | `src/auth.ts` |

_`round-log.py fix` writes the row from the item-by-item report of the fixing agent; it checks the `Files` column against the actual `changed` set of the write-scope gate — a change not tied to an item is an `other` row, with a reason._

### Round verdict

_What this section shows: why a new round starts, why the validation stopped or closed — and if there was a fix, who fixed it, and what the gates said after the fix._

FAIL → fix (N/3), then a quick round. Fixed by: as-implement-fixer, as-review-fixer. The gates after the fix: write scope CLEAN, contract integrity CLEAN. | PASS → the fixes worked, the statuses change to `Done`. | Stopped — the three fix attempts are used up, or a non-fixable case came ([which one]) → a human decision is needed, failure description: `failed-validation-NN.md`.

---

## Round 2 — YYYY-MM-DD HH:MM — quick round — FAIL

_(the same structure; in the step table the row of the heavy tests reads "skipped — quick round", of the static checks only the failed row runs, the review only looks at the open items of the previous round)_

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

<!-- ANCHOR:dev-deploy-megerosites -->
> *"The cycle affects the deployment (`<the condition that holds>`), the plan's decision is `yes` (trying out the deployment during validation), and the project asks for a dev deploy during validation. **What:** the code of the cycle, `<the cycle tag, e.g. 1.4.0-cycle-07-a1b2c3d>`. **Where:** `<target environment>` — the shared dev environment, the running instance is overwritten. **Command:** `<the build and deploy command verbatim>`. **In the rounds of the loop** the fixed code is **deployed again** after a failure, without a separate question; the `<rollback command>` runs only when the loop stops, at a green end the instance stays. May I deploy?"*
>
> *Choice: **deploy** (valid until the end of the run) · **no** (the validation does not start; if the project asks for no dev deploy during validation: `Dev deploy during validation: no — <reason>`, command: `/as-project-setup deploy`)*

<!-- ANCHOR:zaro-uzenet -->
5. Report:
   **The closing message:** the phase's own sentence, then the output of `phase-commit.py` — this call **commits too** (by the rules of the *Phase-closing commit*: the write boundary, secret protection, `cycle-status.md`, the commit with the exact message, the self-check), and the closing tail stands at the end of its output: run it, and pass it on **verbatim**; nothing after it. The tail gives the commit line, the link to the description of the next step, the `/clear` prompt and the command, in this order:

   > *"Validation succeeded. We can continue with step 8: documentation sync (08-doc-sync)."*

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase 07 --cycle specs/cycle-NN-<cycle-name>
   ```

   _If the script cannot run, the tail by hand, in the same order:_
   > `Commit: <identifier> — <message>`
   > <doc-link:`/as-doc-sync`|skills-and-agents#as-doc-sync>
   > *Before starting the new phase, be sure to run a `/clear` command to empty the context, then use this command:*
   > ```
   > /as-doc-sync input: @specs/cycle-NN-<cycle-name>
   > ```

<!-- ANCHOR:megallas-folytatas-uzenet -->
> **[VALIDATE · <the reason of the stop> · fix attempt N/3]**
> *"The validation stopped, a human decision is needed: <the reason of the stop in one sentence — the three fix attempts are used up / which non-fixable case / the drift limit / in the PR round a drift proposal waits for a decision / the caller did not allow fixing>. What the loop tried: <one sentence>. What is to be done is recorded by a failure description: `test-report/<folder>/failed-validation-NN.md` — the error is probably in the <suggested phase> phase, because <reason>. I did not touch the status of the design documents, and I do not send you back to a design phase: an error of the plan and the spec is a mechanical fix or a drift. <a sentence or two about what has to be taken into account>. From there the process returns here along the usual path (full flow: 06 → 07; in a quick-flow cycle: phase 3 of the quick-flow → `/as-validate-quick-flow`)."*

Then the output of `phase-commit.py` (this call commits too, per the *Phase-closing commit*), **verbatim** — the script chooses the command from the `<field:f_fv_phase>` field of the failure description (for a drift proposal and at the drift limit there is no command, but the statement of the decision):

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase 07 --cycle specs/cycle-NN-<cycle-name> --result stop --failure-description specs/cycle-NN-<cycle-name>/test-report/<folder>/failed-validation-NN.md
```

_If the script cannot run, the tail by hand, in the same order:_
> `Commit: <identifier> — <message>`
> *<doc-link:the stop route|self-healing-loops#failed-validation>*
> *Run a `/clear` command, then continue like this:*
> ```
> /as-implement input: @specs/cycle-NN-<cycle-name>/test-report/validate/failed-validation-NN.md
> ```
>
> _The command is that of the suggested phase: code → `/as-implement` · generated documentation → `/as-doc-sync` · in a quick-flow cycle (`tasks.md` or the code) → `/as-quick-flow` · the drift proposal of the PR round → the user decides on `drift-NN`; after the approval `/as-validate input: @specs/cycle-NN-<cycle-name>` carries it through locally · the drift limit → **no command**: you give the open spec question (which `DoD-NN` / spec sentence, and the two possible decisions) to the user for a decision — not `/as-implement` · an environment failure → no phase: after fixing the failure `/as-validate input: @specs/cycle-NN-<cycle-name>` (in a quick-flow cycle `/as-validate-quick-flow`)._
> **At the end of the answer: a clickable link to the failure description and to `validation-report.md`.**

<!-- ANCHOR:validate-task-sablon -->
# Fix worklist — cycle-NN-<cycle-name>, round N

**Report:** `../validation-report.md` — round N
**Fix attempt:** N/3
**State:** <n> open · <n> done

_The failed items of the round that this fix corrects: every `Must fix`, and the `Suggested` / `Nice to have` chosen for fixing. The list is written by the orchestrator; the fixer agent writes only the tick of its own items and the `State` line, and logs its verifying runs into the `check-log.md` of this same folder. No fix goes into `tasks.md`. The list of a closed round is not rewritten._

- [ ] **MF-01** · code review · Must fix · fixer: `as-review-fixer`
      **What is wrong:** <the sentence of the table of the round — the complete description: `code-review.md`, under the identifier>
      **Where:** `src/auth.ts:42`
      **Evidence:** `code-review.md`
      **Check:** `<the command that confirms the fix — verbatim>`
- [ ] **DoD-03** · acceptance criterion · Must fix · fixer: `as-implement-fixer`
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
**Root cause:** <`verified` — the output of a check command in the evidence folder or a code location proves it | `assumption` — not verified yet>
**How it was checked:** <with `verified`: the log of the check command run, in the evidence folder (e.g. `diag/deploy-snapshot.md`, `repro.log`), or `file:line`; with `assumption`: how it can be checked>
**Predecessor:** <`failed-validation-MM.md` — if this is a new failure after an earlier description was incorporated; otherwise `—`>
**The cause of the prior one in this failure:** <`the same` | `a different cause` | `not examined` — if there is a predecessor; the cause is not inherited, it has to be stated; without a predecessor `—`>
**Created:** <YYYY-MM-DD HH:MM>

## What failed

<in full sentences, understandable for a reader who does not know the cycle: which test, check or acceptance criterion did not pass, and what it showed — with a `file:line` reference, with a relative link to the evidence file>

## Why the fix loop stopped

<the reason of the stop in one or two sentences: the three fix attempts ran out; in the PR round a content change would be needed (a drift proposal, for a human decision); the drift limit (a fourth drift would be needed); an environment failure; a human decision is needed>

## What the loop tried, and why it did not succeed

<one point per attempt: what it changed, and what the result was — if there was no fix attempt, say why>

## Which phase the failure may be in, and why

<the reasoning for the suggested phase: code → `06` (only for a code-level decision) · generated documentation → `08` · a content change in the PR round → the drift proposal · in a quick-flow cycle the `tasks.md` · environment or the drift limit → no phase (at the drift limit the open spec question is the user's decision). An error of the plan and the spec does not belong here: that is a mechanical fix or a drift; next to an open item marked `[spec-conflict: …]` the phase cannot be `06`. The failure description does not address a design phase (`02`, `03a`, `03b`) — not even in a note>

## How to continue

<with an `assumption` cause the first step: "First verify the cause: <the command or the code location to look at>" — only then the fixing command. With a `verified` cause the exact entry command, for example:>
```
/as-implement input: @specs/cycle-NN-<cycle-name>/test-report/validate/failed-validation-NN.md
```
<one or two sentences on what has to be taken into account>

## Incorporation and closing

<A code failure (`06`) and a difference of the generated documentation (`08`) are incorporated by the phase you run with the command above, and on closing it writes the status as `Incorporated (<phase>)`; the user decides on a drift proposal. The description is closed (`Closed`) by the next green run of the check that created it. If a failure comes again instead, this description stays `Incorporated`, and a new description with a new number is made, which refers to this one. The number is continuous within the folder, and is not reused.>
