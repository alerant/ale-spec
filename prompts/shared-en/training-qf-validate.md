## The training quick-flow validation — one round, no fix

The training validation of a quick-flow cycle is **one round**: the tests, the `command` plugins of the `validate_scan` anchor, **your own short review** of the diff, then PASS or a training acceptance. There is no review agent, no fixer and no second round; a model-run plugin instance (`mcp`, `agent`) of `implement_check` and `validate_scan` is `SKIPPED` here (the script does it). The result does not guarantee real quality — in training mode that is not the goal.

**1. The round — one call:**

```bash
python3 <platform-scripts-mappa>/training-round.py run <the cycle folder> --type full --flow quick-flow \
  --category <validation category> … [--folder <val-folder>] [--revalidation <val-folder>/failed-validation-NN.md]
```

(`--type support` for a support-code round; without a category when the field is `none`.) The script opens the round, runs the quick tests, the `validate_scan` anchor, writes the diff into a file, runs the heavy tests and writes the skipped rows. `exit 0` → step 2. A `fatal-ask: "<instance>"` line → ask the User (retry · continue without it with `--accept-skip <instance> --reason "<why>"` · stop), then the same command with `--after-scan`. `exit 3` → an instance calls the model: by the output, then the same command with `--after-scan`. `exit 2` / `exit 4` → **stop**: say the printed reason, and that after fixing it `/as-validate-quick-flow input: @<the cycle folder>` continues the round.

**2. Your own review — no agent:** read only the diff file of the `Next:` line, and check it in a few points against `spec-plan.md`: does it do what the goal says; is the main error branch handled; does a test cover the change; is there a secret, a hard-wired host or a left-over debug line; is `README.md` updated. Write `<the round folder>/code-review.md` in this format, with `<status:review_finished>` (a problem that breaks the behavior is `<status:must_fix>`, the rest `<status:suggested>` / `<status:nice_to_have>`; an empty section stays):

```md
<!-- INCLUDE:lang/reviewer.md#RV1-code-review-formatum -->
```

**3. Closing the round:**

```bash
python3 <platform-scripts-mappa>/training-round.py close <the cycle folder> [--folder <val-folder>] [--no-fix]
```

`exit 0` → PASS. `exit 3` → open items: **training acceptance**, no fix: `python3 <platform-scripts-mappa>/training-round.py accept <the cycle folder> [--folder <val-folder>]` (with `may-fix: no` — `--no-fix` — `exit 3` is the stop of the calling skill instead).

**4. The end:** `plugin-run.py --point after_validate --round-dir <the round folder>` (`exit 2` → no PASS: stop as in step 1), `tasks.md` → `<status:done>` (not in the `dev-test` round folder), then the commit command printed by `close` / `accept`. The closing message, in this order, without a summary of your own: after an acceptance `⚠ Training acceptance: <N> items stayed open (<ids>) — in a production install the validation would stop here.`; one sentence with the clickable link of `validation-report.md`; the output of `phase-commit.py` **verbatim, from its `Commit:` line to the end**.

**Speed:** you do not read the reports or the raw test log, you run no test, build or check by hand, and you do not write the report's round block — the script does.
