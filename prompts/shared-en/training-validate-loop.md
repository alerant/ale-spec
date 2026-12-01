## The training fix loop — at most three rounds, then the cycle goes on

The training validation **shows everything** that runs in production too — the tests, the plugins of the `validate_scan` anchor (Sonar, for example), the code review, the self-fixing with its two gates, the artifacts and the `after_validate` anchor (Testmo, for example) —, but it finishes **in minutes**: at most **three rounds** and **two fixes**, and after the third round the cycle **goes on even** with open items (*training acceptance*). This does not guarantee real quality — in training mode that is not the goal.

### The rounds

| Round | Type | What runs |
|---|---|---|
| 1. | full (`round-log.py open --type full`) | the steps above: quick tests → the `validate_scan` anchor + `as-reviewer` → heavy tests → DoD, tasks and report gate |
| 2. and 3. — only after a fix | quick (`--type quick`) | the **whole** quick test set; the failed plugin instance(s) again, **only** those (`plugin-run.py --point validate_scan --only <instance> --round-dir …`); if a review item was in the fix, the quick-round run of `as-reviewer` (the open items of the previous round and the diff of the fix); the DoD, tasks and report gate. **The heavy tests do not run again** — their result stays from round 1 |

There is **no** confirming full round: a green quick round is the end of the validation.

### The fix after a failed round (after round 1 and round 2)

1. **Closing the round and logging:** `round-log.py close … --result FAIL`, then **one** `failure-counter.py … --result FAIL --max-fixes 2 --failed-item …` call. `exit 0` → the fix may come; `exit 3` or `exit 4` → no more fixes: **training acceptance** (below).
2. **The work list** in the folder of the failed round (`round-NN/validate-task.md`, with the file-writing tool): **only the `<status:must_fix>` items** — a failed test, a plugin item (`<instance>: <id>`), `DoD-NN`, `MF-NN`; for each item the fixer (`as-implement-fixer` or `as-review-fixer`), the place of the evidence and the checking command. `<status:suggested>` and `<status:nice_to_have>` items are not fixed in training mode. An empty list (no code-level item, for example only a project-level threshold) → no fix: training acceptance.
3. **Snapshot:** `write-scope-check.py specs/cycle-NN-<cycle-name> --snapshot <the round folder>/scope-before.json`.
4. **The fixers — one call each:** if there is a test, DoD or plugin item, `as-implement-fixer` once; if there is a review item, after it `as-review-fixer` once — on the same work list, with the path of the failed round's folder. No asking back, no second attempt on the same item, no fixing by hand. An escalation ("it would only be green by changing the test or the DoD") or a question → the item stays open (the next round or the training acceptance carries it).
5. **The two gates — the evidence of the self-fixing, never skipped:** `write-scope-check.py … --compare <the round folder>/scope-before.json --round-dir <the round folder> --json <the round folder>/scope-after.json`, then `contract-guard.py specs/cycle-NN-<cycle-name> --round-base <val-folder>`. `OUTSIDE` or `SUSPECT` → the listed files are restored (`git checkout -- <file>`, a new file is deleted), and the item stays open. `REVIEW` → you read only the diff of the affected files; a weakened test → restore, otherwise fine.
6. **Recording the fix:** `round-NN/fix-items.json` (the fixers' `FIXED:` lines verbatim, one object per item), then `round-log.py fix … --items-file … --fixer <the fixers that ran> --scope-json … --verdict "write-scope=<…>;contract=<…>"`.
7. **A new round — quick**, by the table above, into the next `round-NN` folder.

### The end of the validation

- **A green round** (any) → the "PASS" steps below. If the green round was a quick round, before the PASS a training acceptance without items: `training-accept.py specs/cycle-NN-<cycle-name> --folder <val-folder> --reason "green quick round, without a confirming round (training mode)" --timestamp "<YYYY-MM-DD HH:MM>"`.
- **Round 3 failed too, or `failure-counter.py` gave `exit 3` / `exit 4`, or there is no fixable item** → **training acceptance**, then the "PASS" steps:
  1. closing the round with the open items: in the findings of `close.json` the state of the `<status:must_fix>` items left open is `<status:finding_wontfix> — training mode, round limit reached`; `round-log.py close … --result PASS --note "Training acceptance: <N> open items — <ids>"`;
  2. `failure-counter.py … --result PASS --round-type <the round's type>`;
  3. `training-accept.py specs/cycle-NN-<cycle-name> --folder <val-folder> --item <id> [--item …] --reason "on with the open items after the round limit (training mode)" --timestamp "<YYYY-MM-DD HH:MM>"` — from it the closing gate (`validate-gate-check.py`, which `phase-commit.py` calls too) knows that its remaining ✗ lines are warnings;
  4. the first line of the closing message: `⚠ Training acceptance: <N> items stayed open (<ids>) — in a production install the validation would stop here.`
- **A stop only in a non-fixable case** — an environment error (`run-tests.py` `exit 4`, an unreachable server), missing configuration (`conventions.md` or the `test-reporting` section), a missing `${…}` variable: these are not code items, the training acceptance does not step over them either; the "Stop" branch below comes, with a failure description.

### The rules of speed

- You **do not read** the reports, the raw test log or the diff — the summary of the scripts' output is enough; a diff only on the `REVIEW` verdict of `contract-guard.py`.
- One round = one `round-log.py open` and one `close`; one fix = at most two fixer calls.
- Sonar and the other `validate_scan` instances run in a quick round only for the failed instance (`--only`); the review runs in a quick round only if a review item was in the fix.
- The `after_validate` anchor (Testmo, for example) runs **once**, at the end of the validation.
