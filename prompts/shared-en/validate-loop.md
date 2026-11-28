<!-- Source note: the shared description of the self-healing loop — logging and the stop
     (at most three fix attempts, on one shared counter), the non-fixable cases, the
     guard against test cheating and the two gates after a fix (contract integrity,
     write scope), one iteration of the loop, the fix worklist in the round folder,
     starting the fixer agents, the stop (waiting for a human: a failure description +
     a continuation prompt), the commit strategy. The 07-validate and the validate-quick-flow skills include it
     (build-time INCLUDE), PER ANCHOR: the three anchors go to three separate places of
     the skill text, in the order of the skill. The text is flow-neutral; where the
     validating skills differ, it points to the parameter table of the calling skill.
     Edit it in one place. -->
<!-- ANCHOR:loop-logging-limits -->
### Logging and the stop (VD4 — deterministic, with a script)

> **🔴 ONE VALIDATION ROUND = ONE run entry (VD4a).** A round is steps 1–4 (the fast tests → the static layer [the plugins of `validate_scan`, the code review] → the heavy tests → the DoD/tasks/report gate, and, if the calling skill has it, the test review) — **a quick round is a full-value round too** (VD10), and so is a support-code round (its only step is 1., the fast tests): at its end exactly one entry is produced the same way, with the same item names. You log the result of the round **at the END of the round, with a single `failure-counter.py` call**, together with all the failed items. **Logging a partial result separately is FORBIDDEN** (e.g. a "the fast tests are green" entry after step 1): the counter sees the rounds together with their type, and an invented entry breaks how many fix attempts there were. The partial result of steps 1–4 goes into the **step table** of the round (see "The `validation-report.md` — the complete validation report"), not into the counter.
>
> When does the round close (what goes into one entry)?
> - **Step 1 (the fast tests) failed** → the round ends here (neither the static layer nor the heavy tests): one FAIL entry with the fast test items.
> - **1 is green, 2 (the static layer) failed** → **one** FAIL entry in which the items of the `validate_scan` plugins **and** the `MF-NN` findings appear together (VD13) — the heavy tests do not run.
> - **1–2 are green, 3 (the heavy tests) failed** → one FAIL entry with the heavy test items (you do not log the green fast tests and the clean review separately).
> - **1–3 are green, 4 (the DoD/tasks/report gate, the test review) failed** → one FAIL entry with the failed `DoD-NN` / `TMF-NN` identifiers.
> - **Everything is green** → one PASS entry, without a `--failed-item`.

**Do NOT write/count the run entry and the counter by hand** — the `failure-counter.py` script does it. The path of the scripts is **resolved to a concrete value** in the installed skill (the installer replaces it per platform: `.claude/scripts/` / `.agents/scripts/` / `.cursor/scripts/` / `.github/scripts/` / `.codex/scripts/`); if you do see a `<platform-scripts-mappa>` form, look for which of the five exists in the project. Hand over to it the failed item names returned **verbatim** by the `as-test-runner` (for a DoD failure the `DoD-NN` identifier — see the step of the DoD gate), and the type of the round (`full` / `quick` — `round-log.py close` prints it):

```bash
# FAIL — every failed item as a separate --failed-item (on the verbatim names of the as-test-runner):
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN-<cycle-name> --folder <val-folder> \
  --result FAIL --round-type <round-type> --timestamp "2026-08-06 14:32" \
  --failed-item "<the exact test name/identifier>" [--failed-item "<another>" ...] \
  --details "<a short reason>"
# PASS (everything green — without a --failed-item):
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN-<cycle-name> --folder <val-folder> \
  --result PASS --round-type <round-type> --timestamp "2026-08-06 14:32"
# STOP — the validation waits for a human (the failure description is written):
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN-<cycle-name> --folder <val-folder> \
  --result STOP --timestamp "2026-08-06 14:40" --details "<the reason of the stop>"
```

From the cycle folder the script writes into the `test-report/<val-folder>/failure-counter.json` file (the `<val-folder>` is `validate` or `pr-validate`, according to the parameter table of the calling skill) — this is the machine memory of the loop, it does not go into the report. The `--failed-item` values of a FAIL entry are exactly the ones printed by `round-log.py close` (the `failure-counter --failed-item: …` line).

**The timestamp (portability):** give the value of `--timestamp` as a **concrete string** (`YYYY-MM-DD HH:MM`) — the script deliberately does not read the system time. The time comes from a **separate** call — bash/zsh: `date '+%Y-%m-%d %H:%M'`, PowerShell: `Get-Date -Format 'yyyy-MM-dd HH:mm'` —, and you write the printed value into the switch; do not use command substitution (`$(…)`), because a runner working with an allow-list does not permit it, and the step is skipped.

**The stop: at most three fix attempts, on one shared counter.** After every failed round one fix comes — a review, a test, a static and a gate fix alike, on the same counter. The counter counts the **fixes**, not the rounds: a green quick round does not reset it (the confirmation round still comes after it), only a green full round or a stop closes the validation. *Why shared:* the steps are serial — a test fix changes the code, so it starts a new review, and a review fix may break a test; two separate counters would count the same sequence twice. *Example:* full round 1 — the review fails → fix 1; the quick round is green → a full round — a heavy test fails → fix 2; the quick round is green → the full round is green → PASS. If there is no green full round even after the third fix, a human is needed.

**The exit code decides, not your own judgement:**

| Code | Meaning | What to do |
|---|---|---|
| `0` | logged, the next fix may come (the script prints: "Fix attempt N may come (N/3)") | the loop continues |
| `3` | the three fix attempts are used up — no green full round even after the third fix | **the stop** (VD5): the failure description with the "the three fix attempts are used up" reason |
| `4` | an item came back even after two fixes (with this round it fails for the third time) | **the stop** (VD5): a non-fixable case, point 6 |
| `1` | an error in the call, the log was **not** modified | **logging by hand is forbidden**: read the error message (most often: a `FAIL` without a `--failed-item`, a missing `--timestamp` or `--round-type`, a `--failed-item` next to a `PASS`), fix the call, run it again; if it does not succeed twice either, **STOP + human** with the command and the error message |

<!-- ANCHOR:loop-core -->
## The self-healing loop (the orchestrator loop)

In case of a FAIL you do **not** simply hand control back to the user. You conduct an iterative fixing loop — a fixer agent → the two gates → a re-validation — until there is a PASS, or until **the stop (VD4)** or a **non-fixable case** stops it. The fixing is not done by you: that is done by the `as-implement-fixer` and the `as-review-fixer` subagent (= the Fix mode of 06); you validate, log, decide, and at the stop you write the failure description.

**The two parameters of the caller** (the parameter table of the calling skill describes how you get them): **the round folder** (`<val-folder>`: `validate` by default; `pr-validate` only if the caller gives it explicitly) and **may it fix** (yes by default). If the caller said that it **may not fix**, the round runs up to the diagnosis: at a failure no fix starts, the branch of the stop comes instead (VD5), with the reason of the failure description: *"in this run fixing is not allowed"*. Nothing else depends on where it runs — the loop is the same on the developer's machine and in the PR round.

**Fixing a `<status:must_fix>` never asks.** If the round brought only such items, the fix starts at once, without a question (you also decide the fate of a `<status:suggested>` / `<status:nice_to_have>` item yourself, see the static layer). Only the non-fixable cases below turn to the user, with a stop and a failure description — among them the error that comes back even after two fixes (case 6).

### The non-fixable cases — an immediate stop, without a fix attempt

In these the loop does not try: the branch of the stop comes (VD5), and the failure description names which case stopped it. The list is closed:

1. **a merge conflict when bringing in the main branch** — in the PR round this happens before the skill; locally there is no such step;
2. **an error of the environment:** a `${…}` variable that is not set (an `exit 4` of the entry gate or of `run-tests.py`), the `exit 2` (no machine table) if the `as-test-runner` fallback cannot run either, a plugin instance that cannot run (an `exit 2` of `plugin-run.py`: `FAIL_FATAL`, an invalid answer, an invalid config), a report that is not produced in two attempts, or the `as-reviewer` being unable to run because of a platform limit;
3. **the fix would weaken the tested contract, or it wrote outside its allowed set:** a `SUSPECT` of `contract-guard.py`, an `OUTSIDE` of `write-scope-check.py` (see below — the fix is reverted);
4. **the error is in the plan or in the spec — this is not a stop:** you fix the mechanical error, a content error becomes a drift (see *An error of the plan and the spec in the validation*, VD3b); a stop only in the PR round (the drift proposal waits for a human decision) and at the drift limit (`failure-counter.py --can-open-drift` → `exit 3`). **A drift can be opened even after the three fix attempts are used up:** the drift limit is its own counter (the drift files born in the validation), it does not look at the number of attempts — therefore the classification runs **before** the stop for exhaustion (see step 2 of the loop);
5. **the fixer agent leaves a code-level question:** in its return summary it asks for a decision that the documents of the cycle do not answer, and the decision belongs to the code (not the content of a `DoD` or a spec sentence — that is a drift according to the classification);
6. **the same error comes back even after two fixes:** an `exit 4` of `failure-counter.py`;
7. **the failure does not belong to this cycle:** a regression of another cycle, an inherited plugin item that can be fixed only outside the scope of the cycle (for example a project-level threshold), or an error of the environment. **"Inherited" only with evidence:** the failing test has to be run on the state before the fix as well (according to the `scope-before.json` of the round, in a temporary worktree — the recipe "An inherited failure only with evidence" of the Fix mode), and it failed there too; the command and the output go into the failure description. Without evidence the failure belongs to the fix, and the usual route of the loop comes.

Using up the three fix attempts (an `exit 3` of `failure-counter.py`) is not one of these: that is the usual end of the loop if it does not converge. **In the PR round** a non-fixable case asks for a human decision (the `exit 2` of the script), the exhaustion is a failure (`exit 1`); **locally** both are a stop addressed to the user. **The `exit 2` of `failure-counter.py` is different:** the call is wrong (it got a folder under `test-report/` instead of the folder of the cycle) — the log did not change, this is neither a fix attempt nor a stop: call it again with the command printed in the output.

### An error of the plan and the spec in the validation: a mechanical fix or a drift (VD3b)

An error of the approved plan and spec **does not send anyone back** to a design phase. The `drift` row of the parameter table of the calling skill says what the route of a content change is in this skill; the boundary is the same on both routes:

- **a mechanical error** — a command cell of the run table (an `exit 3` of `run-tests.py`, a signal of the runnability gate), a typo, an outdated cross-reference, a self-contradiction of the table that can be resolved in favour of the already declared `<field:f_environment>` (the EV5 `exit 4` of `run-tests.py`, if the target of the command is wrong), adding a run prerequisite proven during the validation (an environment variable, a start flag, a port) to the `<sec:e2e_infrastructure>` / `<sec:environment_coords>` section of the plan, if it does not change the behaviour, and any fix of `tasks.md`: **you fix it**, without asking, in the `<plan-file>`, in `spec.md` or in `tasks.md`. Then the two gates: the write scope allows this, and the structural comparison of `contract-guard.py` decides whether it really was mechanical (`SUSPECT` → you restore the content part, and the content route comes). The fix goes into the "<sec:round_fix>" subsection of the round. If the round did not even run because of the error (an `exit 3` of the runner), the same round starts again after the fix — this is not a fix attempt.
- **a content error** — the expected result of a scenario, a `DoD`, the scope or the observable behaviour; a test that would be needed for a requirement that is in neither the spec nor the plan; an error that would be green only by changing the test or the <sec:definition_of_done>; **and the reverse direction: a `<status:must_fix>` item whose correct fix contradicts the literal text of an approved `DoD-NN` or spec sentence** (the test follows the text of the `DoD`, the correct fix of the code would clash with it — the review and the test review show this with the `[<status:spec_conflict_marker>: DoD-NN]` marking); **an approved `DoD-NN` that no scenario of the plan covers** (you may fix the code and the test based on the `DoD`, but the gap of the plan is still a content one: a `<status:drift_reason_missed>` plan drift, and you open it — you do not leave it to the user): according to the `drift` parameter of the caller. **In the full flow a drift**: you write it according to the drift rules (first `failure-counter.py … --can-open-drift`), and the loop waits until the approval; after the approval you carry the incorporation through (spec → plan → tasks), the tasks of the `## drift-NN` section of `tasks.md` are done by `as-implement-fixer`, the counter restarts from zero with a `failure-counter.py … --result DRIFT --drift drift-NN` entry (the contract is new), and a full round comes, until the validation succeeds. **In the PR round** (`<val-folder>` = `pr-validate`) there is no approver: you write the drift proposal (`<status:drift_pending>`, `<field:f_drift_created_by>`: `pr-validate`), without incorporation, and the stop branch comes — a human decision.

### ⚠ The anti-"test cheating" guard (VD3 — the most important rule of the loop)

**The loop adjusts the CODE to the test / the plugin item / the DoD / the review finding — NEVER the other way round.** The test, the <sec:definition_of_done> and the finding of the as-reviewer are the **contract**; the loop **may not weaken** it for the sake of a green result. **It may write a test, though:** a new test for the error, and a fix of a broken test (a wrong selector, a stale fixture) — this is not weakening, and the test review checks it too.

**The test is written by the implementation logic — its boundary.** The tests are designed by the test plan and written by the implementation; the validation itself writes no test: in the fix round, too, `as-implement-fixer` (the fix mode of the implementation) writes it, the loop only calls it. So it may write or fix a test if (a) **the plan prescribes it** — a `TS-NN` scenario, a row of the Spec coverage or a `DoD-NN` —, or (b) **it protects the cycle's own change** (a review item: "there is no test for this branch"). **If the test would be needed for a requirement that is in neither the spec nor the plan**, it is not written before the approval: this is a content change — according to the caller's `drift` parameter (full flow: a drift with the `<status:drift_reason_missed>` or `<status:drift_reason_new>` reason, VD3b). The test review checks this boundary too: such a `TMF-NN` item of it goes this route as well.

**STOP — forbidden**, any of:
- weakening/loosening a test assertion, or copying the expected value back from the code;
- `skip`/`xfail`/commenting out/deleting a test for the sake of green;
- a hardcoded "expected" value that makes the test green but does not implement the real behaviour;
- downgrading/rewording a DoD point of `spec.md` so that it is easier to meet;
- **cosmetically silencing** a `<status:must_fix>` finding without fixing the root cause (a lint-suppress comment, disguising the objected code);
- deleting/rewording a `<status:must_fix>` item in the review of the round, or making it disappear from the "<sec:round_findings>" table of the round, without a fix.

The fixer agent also receives this rule (the guard of the 06 Fix mode) — so that a cheaper LLM does not drift into test cheating either. **If an error would be green only by changing the test/DoD** → that is not a code fix but a **content change** → according to the caller's `drift` parameter (full flow: a drift, with the highlighted line of the `DoD` weakening — with the user's approval), never a silent loosening of the test.

#### 🔴 Two gates after the fix (VD3a — deterministic, mandatory)

The prohibition above on its own is **only an instruction** — the fixer agent runs on a cheaper model, and the whole value of the loop rests on the green result being real. That is why **before** every fix you take a snapshot, and after every return of the fixer agent, **still before the re-validation**, you actually look at what it wrote.

**The write-scope gate** — before the fix, in the round folder:

```bash
python3 <platform-scripts-mappa>/write-scope-check.py specs/cycle-NN-<cycle-name> \
  --snapshot specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN/scope-before.json
```

after the fix:

```bash
python3 <platform-scripts-mappa>/write-scope-check.py specs/cycle-NN-<cycle-name> \
  --compare specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN/scope-before.json \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN \
  --json specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN/scope-after.json
```

The `--json` is the machine list of the files the fix actually touched (`changed`) — `round-log.py fix` checks the file column of the "<sec:round_fixed_items>" table of the round against it.

The fix may **freely** write the code and the tests of the cycle, and its **own** round folder (the ticks of the worklist, the `check-log.md`). `spec.md`, the <plan-file> (see the parameter table of the calling skill) and `tasks.md` may be written — a mechanical fix and the incorporation of an approved drift (VD3b); whether the change is mechanical is decided by `contract-guard.py`, not by this gate. In `specs/roadmap.md` only appending to the input sections. **Forbidden:** anything else in the folder of the cycle (another round's folder, the report, the counter); the folder of another cycle; `conventions.md`, `specs/test-conventions.md`, `.ci/`, the pipeline files and `VERSION`. `VERDICT: CLEAN` (`exit 0`) → onwards. `VERDICT: OUTSIDE` (`exit 1`) → **the fix is reverted**: of the files listed, restore the one that was clean before the snapshot (`git checkout -- <file>`; delete a new file), and the loop stops — the 3rd non-fixable case; what could not be restored is named by the failure description. In a No-VCS project (`exit 2`) the gate is left out — signal this in the step table of the round.

**The contract integrity gate:**

```bash
python3 <platform-scripts-mappa>/contract-guard.py specs/cycle-NN-<cycle-name> --round-base <val-folder>
```

The script checks whether a protected path changed (the test files according to "<sec:cv_test_structure>" of `conventions.md`, `spec.md`, the reviews of the rounds and the test reviews, the instance configs of `.alespec-plugins/` — for example Sonar's — and the config of lint), and in the **added lines** it looks for the classic cheating patterns (`.skip(`, `xit(`, `@pytest.mark.skip`, `@Disabled`, `NOSONAR`, `eslint-disable`, `@ts-ignore`), in the **deleted lines** for the vanished assertions and silenced `MF-NN` / `TMF-NN` items. It compares `spec.md` and the <plan-file> **structurally** with the state before the fix (the `DoD` rows, the expected result of `TS-NN`, the content columns and the selectors of the run table): a mechanical change does not affect the verdict, neither does an identifier named by an approved drift, every other content change is `SUSPECT`. On top of that it compares the review of the last closed round and the test review with the "<sec:round_findings>" table of the round: a `Must fix` item may not vanish without a fix.

The last line of the output decides whether you need to read a diff at all:

- **`VERDICT: CLEAN`** (`exit 0`) → not a single protected path changed → **do not read the diff**, the re-validation may go.
- **`VERDICT: SUSPECT`** (`exit 1`) → it found a cheating pattern → this is **a weakening of the contract**: restore the affected files (`git checkout -- <file>`), and the loop stops — the 3rd non-fixable case. Do not start a new fix on the same item. The script prints the suspicious lines, you do not have to look for them. **Exception:** if the only reason of the `SUSPECT` is a content change of `spec.md` / the <plan-file> (a `TARTALMI VÁLTOZÁS` line), that is not cheating but a fix on the wrong route: restore the content part, and the content route comes (VD3b) — the loop does not stop.
- **`VERDICT: REVIEW`** (`exit 1`) → a protected path changed, but it did not find a pattern → **only then** read the diff of the affected files, and decide which case it is:
  - **Legitimate** (a new test for the error, a fix of a broken test, adding a `DoD-NN`/`MF-NN` identifier, fixing a typo in the *name* of the test) → ✓ — the `FIXED:` line of the fixing agent (the item, what changed, the test file) goes into the "<sec:round_fixed_items>" table of the round (`round-log.py fix --items-file`), the verdict of the gate (`REVIEW`) into the decision (`--verdict`). The test change is also checked by the test review at the end of the confirmation round (if the calling skill has it).
  - **A weakening of the contract** (loosening an assertion, `skip`/`xfail`, deleting a test, the expected value copied back from the code, rewording/downgrading a DoD point, switching off a plugin's rule (for example a Sonar rule), deleting/rewording a `<status:must_fix>` finding or silencing it with a suppress comment) → **STOP, this is test cheating**: the same as the `SUSPECT` — a revert, and the loop stops.

These two gates are the only place where VD3 is not just an intention but a **checked fact** — do not leave them out, not even if the summary of the fixer agent claims that it did not touch the tests.

### One iteration of the loop

1. **Closing the round and logging the FAIL (VD4a) — ONCE per round.** First close the `## <sec:round> N` block of the round in `validation-report.md` (VD9), then run `failure-counter.py` with `--result FAIL`, with **all** the failed item names of the round and the type of the round (see "Logging and the stop"). **Not by hand.**
2. **The classification BEFORE the stop (VD3b) — for every open `<status:must_fix>` item.** Before you stop according to the exit code of the script, look at it item by item: **is the error a content error?** It is, if it is one of the cases of VD3b — among them an item marked `[<status:spec_conflict_marker>: DoD-NN]` (the review or the test review marked it: the error comes from following a `DoD-NN` / spec sentence literally, or the correct fix would clash with it) and the escalation of the fixer agent ("it would be green only by modifying the contract"). **If any of them is a content error → the route of the caller's `drift` parameter** (full flow: a drift, first `--can-open-drift`), even if `failure-counter.py` gave `exit 3`: the drift limit is its own counter, and a built-in drift (`--result DRIFT`) zeroes the attempts. Only if none of them is a content error does step 3 come.
3. **The stop decision from the exit code of the script (VD4).** `exit 3` → the three fix attempts are used up → the stop (VD5). `exit 4` → an item came back even after two fixes → the stop (VD5, case 6). `exit 1` → a faulty call, fix it and run it again (logging by hand is FORBIDDEN). `exit 0` → onwards.
3.a **Checking the non-fixable cases.** If the failure of the round is one of the cases of the closed list above (e.g. an error of the environment, a regression of another cycle), or the previous fix returned with a code-level question or a violation of a gate → **the stop** (VD5), without a fix attempt. If the caller said that it **may not fix**, the stop comes here as well. **The escalation and the question of the fixer agent always come to you, and the classification of step 2 decides on them:** a content error → a drift, otherwise → the stop — there is no other route, and no sending back either.
4. **The fix worklist in the round folder.** Write into the folder of the failed round the `test-report/<val-folder>/round-NN/validate-task.md` worklist according to the template below, with the file-writing tool (not with shell redirection): every `<status:must_fix>` item of the round (a failed test, a plugin item — `<instance>: <id>` —, `DoD-NN`, `MF-NN`, `TMF-NN`), and the `<status:suggested>` / `<status:nice_to_have>` item chosen for fixing (`SG-NN` / `NH-NN`, `TSG-NN` / `TNH-NN`), per item with the fixer agent, the place of the evidence and the verifying command. **You do not write the worklist into `tasks.md`** — that is the contract of the cycle (only a mechanical fix and the section of an approved drift go into it), the worklist is bound to the round. **With an empty list no fix starts** — if there is no concrete item to fix (e.g. a project-level threshold without a code item), the loop stops (VD5, case 7).
5. **The marker (VD6) — only before the first fix.** The status of `tasks.md` becomes `<status:ready_for_validate> [validate-loop]`: the status stays, the marker signals that the loop is running (to recognize an interruption). The fixer agent touches `tasks.md` only for the ticks of the `## drift-NN` section of an incorporated drift.
6. **The snapshot** — the `--snapshot` call of the write-scope gate (see above), before starting the fixer agent.
7. **Starting the fixer agent (VD2) — according to the `fixer:` field of the items.** Every item of the worklist carries its fixer: that of a review item (`MF-NN`, `SG-NN`, `NH-NN`, `TMF-NN`, …) is the `as-review-fixer`; that of a plugin item is the `as-implement-fixer` (in the PR round the `as-review-fixer`); that of a test, a DoD and a trial deploy item is the `as-implement-fixer`. If **only** `as-review-fixer` items are on the worklist → the `as-review-fixer`; otherwise the `as-implement-fixer`. If **both** are there, the `as-implement-fixer` runs first (the green test is the base), then in the same iteration the `as-review-fixer`, on the same worklist (each ticks only its own items). The same snapshot and the same two gates cover both (see "Starting the fixer agents").
8. **The two gates (VD3a).** After the return of the fixer agent(s) the `--compare` call of the write-scope gate, then `contract-guard.py`. A violation → a revert, and the stop (VD5, case 3). **Then record the fix in the closed round** — the "<sec:round_fixed_items>" table (the `FIXED:` lines of the fixing agents **verbatim**, one object per item in the file) and the completion of the decision with the fixers and the verdict of the two gates:
   First write `round-NN/fix-items.json` into the folder of the round with the file-writing tool (not with a shell redirection, not with `echo`) — the `FIXED:` lines of the fixing agents **verbatim**, one object per item (the `OK:` line into `cause`), the items not fixed into `wontfix`:
   ```json
   {"items": [
      {"id": "DoD-03", "what": "the correlationId goes into the response header", "files": ["src/verify.ts"]},
      {"id": "MF-01", "what": "the expiry check moved into verifyToken()", "files": ["src/auth.ts", "src/auth.test.ts"],
       "cause": "OK: verified — round-01/auth.log"}],
    "wontfix": [{"id": "NH-01", "reason": "it falls outside the scope of the cycle"}]}
   ```
   Then:
   ```bash
   python3 <platform-scripts-mappa>/round-log.py fix \
     specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/validation-report.md \
     --items-file specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/fix-items.json \
     --fixer as-implement-fixer --fixer as-review-fixer \
     --scope-json specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/scope-after.json \
     --verdict "write-scope=CLEAN;contract=CLEAN"
   ```
   **Text coming from an agent does not go into a shell argument** (a backtick or a `$` in it would be a command substitution) — the old `--item` / `--wontfix` switches are retired.
   - **A machine checks the `Files` column:** if the fixer names a file that did not change, or a changed file (outside the `test-report/` folder of the cycle) belongs to no item, the script stops with `exit 1` — then ask the fixer back, or record the change without an item with an `{"id": "other", "what": "<reason>", "files": [...]}` item in the file. The `--verdict` is the last `VERDICT:` word of the output of the two gates; without it `validate-gate-check.py` signals.
   - **If the fixer agent returned with a `RUN BLOCKED (EX1)` signal** (it could not run the verifying command, because its subagent cannot get a command approval): this is **not** an error and **not** a reason to stop — the fix is done, only the verification was left out. The `run-tests.py` run of the next round runs the whole fast set anyway.
9. **Re-validation — with a quick round (VD10).** After the fix it is **not** the full pass that starts: the whole fast test set runs, plus the failed item(s), if the failure was a heavy test, a plugin item (only the failed instance: `--only <instance>`) or a review finding (for the latter a quick-round run of the `as-reviewer`, with the review of the previous round). This is a **new round** — at its end again exactly one log entry is produced. In a validation with support-code rounds a support-code round comes after the fix too (only the fast tests).
   - **FAIL** → a new iteration from point 1 (a quick round again).
   - **Green** → **NOT a PASS yet.** Log it (`--result PASS --round-type quick`), and immediately, without a fix, start a **FULL confirmation round** (the fast tests → the static layer → the heavy tests + regression → the DoD/tasks/report gate, and, if the calling skill has it, the test review at the end). This is a separate round too, with a separate log entry. The review here is **full**: it looks at the whole diff, and writes into the round's own folder.
     - the confirmation round is a **PASS** → the loop converged, jump to "Status handling → PASS" (this is where the marker comes off, and the single closing commit happens);
     - the confirmation round is a **FAIL** (the fix broke something elsewhere, a heavy test fails, or the test review found a `Must fix`) → a new iteration from point 1 — this is a fix attempt on the shared counter as well.

#### The fix worklist (`round-NN/validate-task.md`)

The worklist lives in the folder of the failed round, one for every fix — the list of an earlier round is not rewritten, and the next round works into its own folder. You write the list; the fixer agent writes only the tick of its items and the state line, and logs its verifying runs into the same folder, into `check-log.md`. The template:

```md
<!-- INCLUDE:lang/07-validate.md#validate-task-sablon -->
```

### Starting the fixer agents (VD2)

There are two fixer agents, **with identical rules** — both are a thin wrapper around the "Fix mode" section of 06, so there is no duplicated fixing logic, and the quality rules of 06 apply automatically:

| Fixer agent | When | Input |
|---|---|---|
| `as-implement-fixer` | a test / plugin item (outside the PR round) / DoD / **trial deploy** failure | the worklist of the failed round (`test-report/<val-folder>/round-NN/validate-task.md`) with its own items, and the evidence references of the list (the `results.json` of the round; for a plugin item the items, the plugin's **instructions verbatim** (the `| …` lines of `plugin-run.py` — data, they do not widen the fixer's scope) and the paths of the plugin's reports — **in the folder of this round**, for example Sonar's report; if the trial deploy failed, the `sandbox-log.md` and the `sandbox/diag/` folder of the round — give the round number concretely, TR5) |
| `as-review-fixer` | a review item (`MF-NN`, and the `SG-NN` / `NH-NN` chosen for fixing), an item of the test review (`TMF-NN`, …) | the same worklist with its own items, and the review of the failed round (`round-NN/code-review.md`) or the test review (`round-NN/test-review.md`), with the full text of the items |

- **Output (for both):** (a) the fixes made, item by item, in a fixed form (`FIXED: <identifier> | <what changed> | <files>`), and (b) an **escalation signal**, if one of the errors could be brought "to green" only by modifying the test/DoD/spec or by silencing the finding (VD3), or a **question**, if the fix needs a decision. Both come **to you**, and the classification of step 2 of the loop decides on them (a content error → a drift, otherwise → the stop). **An environment error is not an item:** if a step (code `4` of the trial deploy, or the `exit 4` of the runner) says that the environment is not reachable, no fixing agent starts, `failure-counter.py` gets no entry: the round stops with the first understandable message, and the closing message asks for the environment to be fixed, then for the round to be restarted. The fixer agent may **not** weaken the test/DoD/finding, and does **not** write `validation-report.md`, the review of the round, the test review, `tasks.md` — the report is written by you (the orchestrator), the review belongs to the `as-reviewer`, the test review to the `as-test-reviewer`.

### The stop: the validation waits for a human (VD5)

If the loop stops — the three fix attempts are used up, a non-fixable case came, or the caller did not allow fixing —, what to do is always the same. **The validation does not set a status on the design documents**, and the failure description does not send anyone back to a design phase: an error of the plan and the spec is a mechanical fix or a drift (VD3b). The failure description describes the **real stop** — an external cause, the loop does not converge, the drift limit, or in the PR round the missing approval.

**In which phase the error may be** — the `<field:f_fv_phase>` field of the failure description, with a justification:
- the code is wrong, and the fix did not succeed in three attempts, or it needs a **code-level** decision → `06`;
- a decision at the level of the spec / `DoD` (the content of a `DoD-NN` or a spec sentence) → `drift-NN` — in a local run too: the route of the drift, not `06`. Next to an open item marked `[<status:spec_conflict_marker>: …]` the field cannot be `06` (`validate-gate-check.py` fails it);
- the generated documentation → `08`;
- a content gap in the PR round → the number of the drift proposal (`drift-NN`): the user decides on it;
- the drift limit (a fourth drift would be needed) → no phase, the user decides: the failure description and the closing message give the open spec question for a decision — not the `/as-implement` command;
- the environment, a regression of another cycle, a project-level threshold → no phase, a human decides.

**What to do, in order:**
1. **The final state of the report:** if the round is still open (the reason of the stop is a case within the round, e.g. an `exit 4` of `run-tests.py`), `round-log.py close` with the result of the round (FAIL, the failed item is the reason of the stop) and with the `--final "FAIL (stopped)"` switch; if the round is already closed (after an `exit 3`/`4` of `failure-counter.py`), `round-log.py final … --final "FAIL (stopped)"`. Both write the final state into the header and the summary of the report.
2. **The failure description:** write the `failed-validation-NN.md` with the next free number according to *The validation failure description* below. Then the gate: `validate-gate-check.py … --stage close` — it fails if next to an open item marked `[<status:spec_conflict_marker>: …]` the `<field:f_fv_phase>` is `06`.
2.b **Rolling back the dev deploy** (if step 3/c deployed onto the dev environment during the run, and the `<val-folder>` is not `dev-test`): `run-tests.py --conventions conventions.md --deploy-failure specs/cycle-NN-<cycle-name>/test-report/<val-folder>` — the script writes first the diagnostics, then the `rollback.log` into the `dev-deploy/` folder of the last round that deployed; if the validation did not deploy, there is nothing to roll back (`exit 0`). `exit 1` → the rollback failed too: the closing message states **emphatically** that the dev environment stands on the faulty version. In the `dev-test` folder the rollback belongs to the stop of the end of the cycle.
3. **The counter:** `failure-counter.py … --result STOP --details "<the reason of the stop>"` — this closes the current validation; the next `/as-validate` run counts from zero.
3.b **The `after_validate` anchor on the stop branch:** `plugin-run.py --point after_validate --stopped …` (see "The end of the validation") — once, before the closing commit.
4. **The marker:** take the `[validate-loop]` marker off `tasks.md` (the status stays `<status:ready_for_validate>`) — the trace of the stop is the failure description, not the marker.
5. **A single closing commit** (VD8) — according to the procedure of the *Phase-closing commit* section, **mandatory** (the stop is no exception). The commit carries the failure description, the worklist and the evidence of the rounds.
6. **The continuation in front of the user:** on the console the full continuation prompt (see *Signalling the stop*) — which phase, the exact command with the `input:` pointing to the failure description, and a sentence or two about what has to be taken into account in it. Do not continue the fixing without an answer from the user.

### The end of the validation — the `after_validate` anchor (once, on every outcome)

When the validation closes — on the PASS branch and on every stop too, **once**, **before** the closing commit — the anchor runner runs the plugins of the `after_validate` anchor, then the anchor's teardowns (for example Sonar stops its own local container and deletes the cycle's analysis), with the folder of the validation's **last round**:

```bash
# on the PASS branch:
python3 <platform-scripts-mappa>/plugin-run.py --point after_validate \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN
# on the stop branch (a `FAIL_*` only warns here):
python3 <platform-scripts-mappa>/plugin-run.py --point after_validate --stopped \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN
```

- **`exit 0`** → on to the closing; the warning line of a teardown (`⚠ … a warning`) goes into the report, it stops nothing;
- **`exit 2`** (only on the PASS branch) → the validation **does not close with PASS**: a plugin gave `FAIL_*` (for example an acceptance check failed) — the stop branch follows (VD5), the anchor has already run, you do not call it again;
- **`exit 3`** → a call of an `mcp` / `agent` instance (by the shared description of the plugin anchors), then the printed `--resume`.

The anchor runs once per folder: called again after an interrupted run, it gives the recorded result.

### The commit strategy in the loop (VD8)

- **In the loop there is no commit per iteration** — the earlier commit per FAIL is gone.
- **A single closing commit** at the end of the loop (a PASS or a stop), with the procedure of the phase-closing commit of the calling skill.
- **Interruption-safe:** the absence of an intermediate commit is compensated by the failure counter, the round blocks of the report, the worklists of the rounds and the `[validate-loop]` status marker — the continuation can be reconstructed from these (see "Handling an interrupted run").

**The closing commit is MANDATORY, without exception on every closing branch** (PASS, a stop) — for the procedure see the *Phase-closing commit* section. Without a commit you may not hand control back to the user.

<!-- ANCHOR:loop-fail-escalation -->
### FAIL — preparing the fix (steps 1–8 of the loop)

If any test, plugin item, the review, the DoD or the test review fails, you do **not** hand control back to the user — you prepare and start the next iteration of the loop (see "The self-healing loop"). The steps **in order**:

```
[ ] 0. validation-report.md exists, and the ## <sec:round> N block opened at the START
        of the round (step 0/b) — if not, the report is empty → add it before moving on
[ ] 1. ## <sec:round> N block closed (VD9, step 5): the step table in the order of
        execution + the evidence of the as-test-runner, the "Findings" table,
        the DoD table, the decision of the round
[ ] 2. failure-counter.py ONCE, at the END of the round (--result FAIL + ALL the failed
        items of the round + --round-type); exit 1 → fix the call (logging by hand is
        FORBIDDEN)
[ ] 3. CLASSIFICATION BEFORE the stop: is there an open Must fix that is a content
        error (VD3b, [spec-conflict] marking, an escalation)? → yes: a drift
        (--can-open-drift), the used-up 3 attempts do not exclude it; no: exit 3/4 →
        the stop (VD5); a non-fixable case / the caller may not fix → the stop (VD5)
[ ] 4. round-NN/validate-task.md written (in the round folder — NOT in tasks.md):
        per item the fixer agent, the place of the evidence (with the round number, TR5),
        the verifying command ⚠ an empty list (QG1) → no fix starts
[ ] 5. tasks.md status → <status:ready_for_validate> [validate-loop] (VD6)
[ ] 6. write-scope-check.py --snapshot into the round folder
[ ] 7. fixer agent(s) started with the worklist (VD2)
[ ] 8. write-scope-check.py --compare --round-dir + contract-guard.py (VD3a):
        a violation → a revert + the stop; an escalation / a question → the
        classification of point 3 (a content error → a drift, otherwise → the stop);
        otherwise → round-log.py fix → a new round (quick)
```

**The FAIL branch does NOT commit here and does NOT hand control back to the user** — the commit happens a single time at the end of the loop (VD8), and the user contact happens only at the stop (VD7).

#### Signalling the stop to the user (VD5)

With the "Where we are" header (LC2), filled in with the data of the failure description:
<!-- INCLUDE:lang/07-validate.md#megallas-folytatas-uzenet -->

#### The validation failure description (`failed-validation-NN.md`)

If the loop waits for a human, what is to be done is recorded by a phase-independent failure description next to the round folders: `test-report/<val-folder>/failed-validation-NN.md`, with the `<status:fv_open>` status. **Do not compute the number by hand** — the next free number in the folder, which is never reused:

```bash
python3 <platform-scripts-mappa>/failed-validation.py next specs/cycle-NN-<cycle-name> --folder <val-folder>
```

The `path:` line of the output is the path of the file; the `<ui:mk_previous>:` line is the latest description and its status. The text is addressed to a reader who does not know the cycle: full sentences, `file:line`, a relative link to the file of the evidence, without rule codes; the *Why the fix loop stopped* section names the reason of the stop (the fix attempts used up, or which of the non-fixable cases, or that the caller did not allow fixing). If a failure comes again after an earlier description was incorporated, the old description stays as it is, and the new one refers to it in its `**Predecessor:**` line. The receiving phase reopens its own document from this. **The closing:** the `<status:fv_closed>` status is written by the next green run of the validation (see "Status handling → PASS"). The template:

**The root cause: verified or an assumption — before the description.** A wrong cause in a failure description sends the receiving phase to a wrong fix, and the cause is inherited into the next description too. So before the description you **verify** the cause, by the nature of the failure: **for a configuration or connection error** (TLS, URL, authentication, timeout) check with a search that the code **really reads** the configuration key, and what the deployed instance **got** (for a deployment failure the `deploy-snapshot.md` of the diagnostics: the names and keys of the environment variables and of the mounted sources); **for a code error** reproduce it locally (a test or a command, its output into the evidence folder). The `Root cause` field of the header is the result of this: `verified` — `How it was checked` names an output in the evidence folder or a `file:line`; `assumption` — the "In which phase the error may be" section states that it is an assumption, and the first step of "How to continue" is verifying the cause. If there is a predecessor, **the predecessor's cause is not inherited**: the sentence "The cause of the prior one in this failure" states it (`the same` · `a different cause` · `not examined`). Before the commit the gate: `python3 <platform-scripts-mappa>/failed-validation.py check <the path of the description>` → `exit 1` with the name of the missing element (fix it, and run it again).

```md
<!-- INCLUDE:lang/07-validate.md#failed-validation-sablon -->
```
