## The training validation — one script, at most two rounds, one fix

The training validation **shows everything** that runs in production too — the tests, the plugins of the `validate_scan` anchor (Sonar, for example), the code review, the self-fixing with its two gates, the artifacts and the `after_validate` anchor (Testmo, for example) —, but it finishes in **about ten minutes**: at most **two rounds** and **one fix**, and after round 2 the cycle **goes on even** with open items (*training acceptance*). This does not guarantee real quality — in training mode that is not the goal.

**The machine part of a round is one call of `training-round.py`** (it runs only in a training installation; a production installation refuses it). You do **not** call `round-log.py open/close`, `run-tests.py`, `plugin-run.py --point validate_scan`, `review-diff.py`, `dod-check.py`, `test-substance-check.py`, `report-gate-check.py`, `failure-counter.py`, `write-scope-check.py`, `contract-guard.py` or `training-accept.py` one by one — the script does it, in the right order, and writes every step into the step table of the report. Your work: the review agent, the fixer agents, the statuses and the commit.

### 1. Round 1 — full

```bash
python3 <platform-scripts-mappa>/training-round.py run specs/cycle-NN-<cycle-name> --type full \
  [--folder <val-folder>] [--revalidation <val-folder>/failed-validation-NN.md] [--exclude <generated directory> …]
```

In the quick flow add `--category <validation category> …` (the categories of the entry gate). The script knows the flow from the cycle (`spec-plan.md` and no `plan.md` → quick-flow) — no `--flow` is needed; if you give one and it contradicts the cycle, it stops with `exit 2`, with the right call. The script: opens the round; in round 1 runs the `before_validate` anchor and catches up a missed plugin anchor (an instance bound later, the Testmo test cases for example); runs the quick tests and the `validate_scan` anchor; writes the diff of the review into a file; runs the **heavy tests always** (even if a quick test or a plugin failed — so every proof is made once); writes the skipped rows (trial deploy, dev deploy, test review — training mode); in the full flow runs the DoD, the test-substance and the report gate (the reports of `conventions.md` too).

- **`exit 0`** → the review (step 2);
- **`exit 2`** → stop: the printed reason (an invalid plugin instance, a missing `## <sec:cv_test_reporting>` section) — the "Stop" branch below. **Exception — a `fatal-ask: "<instance>"` line in the output** (the `FAIL_FATAL` of an `on_fatal: ask` instance on `validate_scan`): ask the User by the shared description of the plugin anchors (retry · continue without it with `--accept-skip <instance> --reason "<why>"` · stop), recommending the retry; after the retry or the continue, the same command with `--after-scan`, and the closing message says in a `⚠` line which check was skipped;
- **`exit 3`** → an `mcp` / `agent` plugin instance calls the model: by the shared description of the plugin anchors, then the same command with `--after-scan`;
- **`exit 4`** → an environment error (the tests did not start): the "Stop" branch, with the printed output.

### 2. The review — one call

Start `as-reviewer` **once**, with: the path of the diff file and the summary line (the `Next:` line of the output), `conventions.md`, `<plan-file>` and `spec.md`, and the path of the review of the round (`round-NN/code-review.md`). **In round 2** only if a review item was among the fixed items — then with the review of round 1, for the open items and the diff of the fix.

### 3. Closing the round

```bash
python3 <platform-scripts-mappa>/training-round.py close specs/cycle-NN-<cycle-name> [--folder <val-folder>]
```

The script builds the findings of the round from its machine data and the review (`round-NN/close.json`): the failed tests, the plugin items (`<instance>: <id>`), the unproven `DoD-NN` items and the `<status:must_fix>` items of the review are open; the `<status:suggested>` / `<status:nice_to_have>` items are `<status:finding_wontfix> — training mode`; it closes the round and logs it (`--max-fixes 1`).

- **`exit 0`** → green round: the "PASS" steps below.
- **`exit 1`** → the fix comes (step 4): the work list is ready (`round-NN/validate-task.md`), the output names which fixer gets which items, and the command of round 2.
- **`exit 3`** → no more fix (round 2, or there is no fixable item — an unproven `DoD-NN` is not fixable by code): **training acceptance** (step 5).

With `may-fix: no` add `--no-fix`: then `exit 3` is the "Stop" branch, not an acceptance.

### 4. The fix — once, after round 1

1. `python3 <platform-scripts-mappa>/training-round.py fix-begin specs/cycle-NN-<cycle-name>` (the snapshot).
2. **The fixers — one call each:** `as-implement-fixer` if it has items, then `as-review-fixer` if it has items — **with the prompt printed by `close`, verbatim** (the path of the work list and the round folder). You add no instruction or restriction of your own ("do not touch the configuration", "only write tests"): the work list says what each item needs. No asking back, no second attempt, no fixing by hand.
3. `python3 <platform-scripts-mappa>/training-round.py fix-end specs/cycle-NN-<cycle-name> --fixer <the fixer that ran> [--fixer …] --fixed "<a FIXED: line of the fixer, verbatim>" [--fixed …]` — one `--fixed` per `FIXED:` line (an `ESCALATION:` / `QUESTION:` item gets none: it stays open). The script makes the record of the fix from them (`round-NN/fix-items.json`; a shortened id is matched to the finding of the round, a missing file list comes from the write-scope gate), runs the two gates of the self-fixing (write scope, contract integrity) and records the fix.
If no fixer gave a `FIXED:` line (all `ESCALATION:` / `QUESTION:`), call `fix-end` without `--fixed`: `exit 3` → no round 2, the training acceptance comes (step 5).
4. `exit 1` → restore the printed files (`git checkout -- <file>`, a new file is deleted); the item stays open. `exit 2` → the printed error (the record of the fix), fix the call and run it again.
5. **Round 2 — quick:** the command printed by `close` (`training-round.py run … --type quick [--only <instance>]`): the quick tests, only the failed plugin instance, and the heavy tests again (so the last round holds the complete results — the DoD gate and the `after_validate` upload, Testmo for example, look at it). Then step 2 (only if a review item was fixed) and step 3.

### 5. Training acceptance

```bash
python3 <platform-scripts-mappa>/training-round.py accept specs/cycle-NN-<cycle-name> [--folder <val-folder>]
```

It writes `training-accept.json` with the open items (the closing gate turns its remaining ✗ lines into warnings from it) and the end state of the report. Then the "PASS" steps; the closing message by "The closing message" below.

### The closing message — fixed, short

**The closing commit** is the command printed by `close` (a green round) or `accept` — it adds the new files of the fix (`--add`), so nothing of the fix stays out of the commit. After the `after_validate` anchor, the statuses and this commit, the closing message is exactly this, in this order — **no summary of your own**, no list of the rounds (the report holds them):

1. only after a training acceptance: `⚠ Training acceptance: <N> items stayed open (<ids>) — in a production install the validation would stop here.`
2. one sentence with the clickable link of `validation-report.md` (PASS / training acceptance, the number of rounds);
3. the output of `phase-commit.py` **verbatim, from its `Commit:` line to the end** — the commit, the link to the description of the next step, the `/clear` prompt and the command of the next step. Nothing after it.

### The rules of speed

- You **do not read** the reports, the raw test log or the diff — the output of the script is enough.
- **No manual test run, build or check** beyond the script (no `clean verify`, no formatter by hand): what the script did not run is not evidence in this round.
- One round = one `run` and one `close`; one review per round; one fix with one call per fixer.
- You do not write the round blocks of `validation-report.md` by hand: the script writes the steps, the findings and the decision.
- The `after_validate` anchor (Testmo, for example) runs **once**, at the end of the validation.
