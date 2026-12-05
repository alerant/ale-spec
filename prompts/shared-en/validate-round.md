<!-- Source note: the shared description of the validation ROUND — handling an
     interrupted run, the round types (full / quick), the report folder and opening the
     round, closing the round and the `validation-report.md` report. The 07-validate
     and the validate-quick-flow skills include it (build-time INCLUDE), PER ANCHOR: the three anchors go to three
     separate places of the skill text, in the order of the skill. The text is
     flow-neutral; where the validating skills differ (the round folder, the plan file, the
     source of the tests, the status write of the PASS, the DoD gate),
     it points to the parameter table of the calling skill. Edit it in one place. -->
<!-- ANCHOR:round-interrupted -->
## Handling an interrupted run

The validation may be interrupted at any time. At a restart (a repeated run):
1. **An idempotent run**: start the validation steps from the beginning — **the first round of the continuation is always a full round** (VD10), because you cannot know what ran intact before the interruption. If the earlier run already logged something into `test-report/<val-folder>/validation-report.md` (the `<val-folder>` is `validate` or `pr-validate`, according to the parameter table of the calling skill), that is to be considered the previous (interrupted) run: **read the last `## <sec:round> N` block** — from this you see how far it got (which steps ran, what failed, whether a fixer was started). Do **not overwrite** the interrupted round: close its block with the `round-log.py close --result INTERRUPTED` call ("<status:round_interrupted>" goes into the header, the `--decision` tells in one sentence how far the run got), and the new round gets a new `## <sec:round> N+1` block. **You do not delete and do not reuse the report folder of the interrupted round (`<val-folder>/round-N/`) either** — the new round gets a new folder (`round-N+1`), so that the partial and the complete evidence do not get mixed (TR5).
2. **Stuck resources**: if you experience a port conflict because of test containers or processes stuck from the earlier interrupted run, kill them, or find a new free port in the way described earlier.
3. **Avoiding a duplicated fix**: the fix worklist is bound to the round (`round-NN/validate-task.md`, in the folder of the failed round). If the list was already made before the interruption, **do not rewrite it and do not open another one next to it** — you continue with its open items (see point 4).

3/b. **The partial findings of an interrupted diagnostician run (RV-INC):** if the previous round was interrupted **during the run of a diagnostician subagent** (`as-reviewer`, `as-test-runner`, `as-analyzer`), the work the subagent had already carried out is typically **not on disk in its entirety** — it writes its report during the run, not with a single closing operation. Before you restart it in the new round:
   - **Look at the partial artifact.** The `as-reviewer` writes incrementally (RV-INC): if `<field:f_review_state>` = `<status:review_running>` stands in the header of the review of the interrupted round (`test-report/<val-folder>/round-NN/code-review.md`, for the test review `round-NN/test-review.md`), the items in it are real, only incomplete — **do not discard them and do not overwrite them**.
   - **Ask the user in one line:** *"Is there any partial finding known from the interrupted `<subagent>` run (from the log or the transcript of the platform) that I should hand over to the new run?"*
   - Hand the entries you receive **and** the findings of the partial artifact over in the input of the new subagent as an **"entries to verify"** block — not as finished findings, but as targeted verification points.

   **Guard:** if there is no such partial finding, continue — this is not an error. Without them, however, the new run **starts blind**, and may overlook an error that was already proven.

4. **Recognizing an interrupted self-healing loop (the `[validate-loop]` marker + the failure counter):** if the status of `tasks.md` bears a `[validate-loop]` marker, an earlier validate loop was interrupted — do **not** start with a clean slate. Find out the state of the loop:
   - Query the state of the counter: `failure-counter.py specs/cycle-NN-<cycle-name> --folder <val-folder> --status` — this gives the last run, the number of fix attempts in the current validation and the failed items. Do not parse it by hand.
   - Look at the worklist of the last closed round (`test-report/<val-folder>/round-NN/validate-task.md`): are there still open `[ ]` items?
     - **If yes** (the fixer agent did not run or was interrupted): a new snapshot, then restarting the appropriate fixer agent on the open items (see "Starting the fixer agents"), the two gates, and a re-validation. This is the same fix attempt — the counter does not step.
     - **If not** (the fix is done, but the re-validation was left out): run the two gates, if the "<sec:round_fixed_items>" table of the round is missing, then the re-validation, and evaluate the result according to the loop.
   - The counter is the basis of the stop — at a continuation the script automatically counts on from there (the counter file is the memory). **Do not zero it, do not rewrite `test-report/<val-folder>/failure-counter.json` by hand.**

<!-- ANCHOR:round-types-open -->
## Round types — the incremental loop (VD10)

> **Not every round is full.** Most of the cost of the loop comes from the heavy tests (the stack up/down, E2E, regression); re-running these immediately after a fix is a waste, because the fix typically targeted a single item, and often does not succeed on the first attempt.
>
> **The step order of the full round serves this too (VD13): cheap → static → expensive.** The plugins of `validate_scan` (code analysis, lint, scanners) and the code review run without a stack, and fixing their items **changes the code** — therefore both come **before** the heavy tests. The other way round, the price of every static finding would be a discarded E2E run.

| Round type | When | What runs |
|---|---|---|
| **A full round** | (a) the **first** round of the phase; (b) the **closing confirming** round | 1. the fast tests → 2. **the static layer: the plugins of `validate_scan` + the code review** (only if 1 is green) → 3. the heavy tests + the regression (only if 1–2 are green) → 3/b. the **trial deploy**, if the cycle affects the deployment, and the plan's decision is not `no` (only if 1–3 are green) → 3/c. the **dev deploy**, if the project asks for it during validation (only if 1–3/b are green) → 4. the DoD/tasks/report gate, and, if the calling skill has it, the test review at the end |
| **A quick round** | every round **after a fix**, until it is green | **the complete fast test set** (unit/typecheck) + **exclusively the failed item(s)** that were a heavy test, a plugin item (only the failed instance: `--only <instance>`) or a review finding — nothing else. For a review item the quick-round run of the `as-reviewer`: it looks at the open items of the previous round and the diff of the fix, and writes into its own round folder (RV2). **The trial deploy and the dev deploy do not run in a quick round** — the next full round confirms the fix of a failed trial deploy or dev deploy |
| **A support-code round** | the cycle has no product change — only test support code changed (the `PRODUCT-CHANGE: no` and `QUICK-CATEGORY: yes` lines of the entry); every round of the phase is such | **only the fast tests** (1.) — the static layer, the heavy tests, the trial deploy, the dev deploy, the DoD, tasks and report gates and the review of the tests are left out, with a `<status:skipped> — no product change` line in the step table. Green → PASS; red → the usual fix loop, then a support-code round again. If a product change comes meanwhile, the round is not valid (the closing gate and the end of the cycle measure again) |

**The course of the loop:**

```
round 1     full round   → FAIL  → fix
round 2     quick round  → FAIL  → fix
round 3     quick round  → green → NOT a PASS! a mandatory confirming round
round 4     full round   → PASS (or FAIL → the loop continues)
```

**Mandatory rules:**

1. **A PASS can only be given from a full round** in which the **code review also ran and is clean** (RV1). A green quick round is **not** a validation — after it a full confirming round starts **immediately**, in the same run, without a fix. ("The unit tests were green, it must be fine" → forbidden.) **The exception is the support-code round:** in a cycle without a product change a green support-code round is a PASS — without a review, because there is no product code to look at.
2. **A quick round is also ONE round** (VD4a): at its end exactly one `failure-counter.py` entry is produced, with the same item names. After a failed quick round a fix comes the same way, on the same shared counter; a green quick round does not reset the counter.
3. **If the failure was a heavy test, a plugin item or a review finding**, that **one** item has to be confirmed in the quick round as well (for a review item with the quick-round run of the `as-reviewer`, which looks at the open items of the previous round), that is, it has to be run (otherwise the fix cannot be confirmed) — but only that, not the whole heavy set. Running a single E2E test case also requires bringing up the stack; if this cannot be solved partially (according to the plan only the whole set can be run), then **that round will be full** — mark it so in the report.
4. **We do not narrow the fast set.** In a quick round the **complete** unit/typecheck suite runs (not only the failed test file) — it costs seconds, but it catches it if the fix broke something elsewhere. Selecting test files is not your business.
5. **The lifecycle of the stack is unchanged:** every heavy-test run is a clean start + cleanup. With the incremental loop this typically happens only 2× in a validation.
6. **The type of the round stands in the header of the `## <sec:round> N` block**: `— <status:round_type_full>`, `— <status:round_type_light>` or `— <status:round_type_support>` (written by `round-log.py open --type full|quick|support`). The beginning of the report explains the three types in one sentence — the script writes it when it creates the file.

---

## The validation steps

### 0. Preparing the report folder — the split per round (TR5)

The `test-report/` folder is split into **two layers**, and this separation has to be kept throughout:

```
specs/cycle-NN-<cycle-name>/test-report/
├── implement/                    ← the check log of 06 (not written by you)
│   └── check-log.md
├── validate/                     ← the validation on the developer's machine (the default of <val-folder>)
│   ├── validation-report.md      ← your report: one chapter per round, APPEND-ONLY (you never overwrite it as a whole)
│   ├── failure-counter.json      ← the failure counter (written by failure-counter.py — you do not edit it by hand)
│   ├── failed-validation-01.md   ← a failure description, if the validation waited for a human (numbered, never reused)
│   ├── round-01/                 ← ALL the artifacts of round 1 (allure/unit/coverage, plugins/<row>/, results.json)
│   │   ├── code-review.md        ← the review of round 1 (RV1) — written by the as-reviewer, evaluated by you
│   │   ├── test-review.md        ← the test review — only at the end of the green full round, written by the as-test-reviewer
│   │   ├── validate-task.md      ← the fix worklist — only after a failed round, written by you
│   │   ├── check-log.md          ← the verifying runs of the fix — written by the fixer agent
│   │   └── scope-before.json     ← the snapshot before the fix (write-scope-check.py)
│   └── round-02/                 ← those of round 2 — it NEVER overwrites those of round 1
├── pr-validate/                  ← the same in the PR round (only if the caller gives this explicitly); on a skip only skipped.md
├── dev-test/                     ← the dev test of the PR-less cycle end after the deploy (not written by you — do not delete it)
├── ci-code-review.md             ← LEGACY: the PR review of old cycles (it is not produced in a new cycle)
├── post-merge/                   ← LEGACY: the pre-merge round of old cycles (it is not produced in a new cycle)
├── validation-report.md          ← LEGACY: the old place of the report (it is not produced in a new cycle)
├── code-review.md                ← LEGACY: the single review of old cycles (it is not produced in a new cycle)
└── review/                       ← LEGACY: it may remain from the 09-review rounds of old cycles (it is not produced in a new cycle)
```

**At the beginning of every round, create its own folder:** `specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN/`, where `NN` is **exactly the ordinal of the `## <sec:round> N` of `validation-report.md`**, zero-padded to two digits (`round-01`, `round-02`, …). This pairing gives the whole meaning of the phase: for a failure read from the step table, the report belonging to it can be opened immediately. **If the folder name and the `## <sec:round> N` drift apart, the log is useless** — check it when closing the round. **You do not re-run into the folder of a failed round:** after the fix a new round comes (`round-log.py open`); `run-tests.py` does not overwrite the failed `results.json` of a `round-NN` folder (`exit 2`) — otherwise the failure and the trace of the fix loop would vanish.

- **You do not delete, do not overwrite, do not clean up the folders of earlier rounds.** Every round is kept, the failed ones too — those are exactly the most valuable for tracking down an error.
- **`validation-report.md` lives in the `test-report/<val-folder>/` folder, next to the rounds** (not in a round folder): this is the report spanning several rounds, written for a human. The failure counter is a separate machine file in the same place (`<val-folder>/failure-counter.json`) — no machine log goes into the report. This way the report, the counter and the round numbering of the local and of the PR round do not get mixed.
- **Hand the path of the round folder over to the `as-test-runner`** at every call — the subagent does not guess it, and if it does not get it, it asks back.

- **The list above is CLOSED (TR5/c).** Under `test-report/` **only** `implement/`, `validate/`, `pr-validate/`, `dev-test/` and the plugin folders of the 09 anchors (`merge-deploy-test/`, `create-pr/`, `merge/` — they hide themselves from git) (with the report, the counter, the failure descriptions and the `round-NN/` folders in them; under `pr-validate/` on a skip the `skipped.md`) and the legacy `validation-report.md` / `code-review.md` / `ci-code-review.md` / `post-merge/` / `review/` may exist. If you find anything else — especially a folder named `test-report/test-report/` or `test-report/specs/` — that is **the trace of a broken path base, not evidence: delete it**, and re-run the step with the correct base. The rule above about not deleting the folders of earlier rounds applies **exclusively to the `<val-folder>/round-NN/` folders**. The layout guard of `report-gate-check.py` measures this deterministically.

#### 0/a. The three path forms of the round folder (TR5/c)

The same folder has **three forms, with three different bases**. The most frequent mistake is copying one form into a parameter that expects the base of another — this does not produce an error message, but a recursive report tree (`test-report/test-report/…`, `test-report/specs/…`), and the evidence lands where the gate cannot find it.

| Form | Base | Where you use it |
|---|---|---|
| `specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN` | repo root | `run-tests.py --round-dir`, the path handed to the `as-test-runner`, the value of the `{round}` placeholder |
| `test-report/<val-folder>/round-NN` | cycle folder | `report-gate-check.py --report-subdir` |
| `<val-folder>/round-NN` | `test-report/` | the `<phase-dir>` placeholder or the `REPORT_PHASE_DIR`-style environment variable of the report commands in `conventions.md`, and the `{phase}` placeholder |

> **🔴 If the report-generating command of `conventions.md` asks for the phase folder through a placeholder or an environment variable, the THIRD form goes there** (`<val-folder>/round-NN`) — never the other two. `run-tests.py` prints the correct value on every run as a `REPORT_PHASE_DIR=` line: **copy that**, not the path you typed just before it.
>
> The scripts accept and normalize all three forms (they signal it with a `<ui:mk_note_tr5c>` line) — but in the machine table of `<plan-file>` (see the parameter table of the calling skill) the two placeholders (`{round}` / `{phase}`) are **not interchangeable**: `run-tests.py` checks this before the run and stops with `exit 3` on a double prefix.

**The report artifacts are part of the cycle — they do NOT have to be excluded from the diff.** The phase-closing commit (`phase-commit.py`) deliberately takes in the whole content of `test-report/`: the own report of the test tool (Allure/Playwright HTML, coverage, JUnit XML) is the only evidence about the run that can be opened afterwards. The defense against the size is the single-file HTML (`--single-file`), not the `.gitignore`. If a `test-report/.gitignore` remained from an earlier cycle that excludes the reports, **delete it** — otherwise the TR3 gate looks for a file that never gets into the repo.

**The reports are mandatory according to the `## <sec:cv_test_reporting>` table of `conventions.md` (TR3)** — the last column of the table is a path **relative to the round folder**. The list is produced by the `as-test-runner`, and before the PASS a deterministic gate checks it (see "The gate of the mandatory test reports").

#### 0/b. OPENING the round in `validation-report.md` (VD9 — mandatory, BEFORE starting the tests)

> **🔴 This is not an end-of-round duty, but the first step of the round.** Writing the report is not an optional side effect: `validation-report.md` is the **mandatory output of the phase**. If you skip this, the failure counter still grows, but the report stays empty — the run looks successful, while nothing can be learned from the report. This is exactly the error that VD9 forbids.

**Do not write it by hand — `round-log.py` does it.** The script creates the file (if there is none), computes the ordinal of the round, opens the `## <sec:round> N` block, and creates the `round-NN/` folder belonging to it — this way the folder name and the round number **structurally** cannot drift apart (TR5):

```bash
python3 <platform-scripts-mappa>/round-log.py open \
  specs/cycle-NN-<cycle-name>/test-report/<val-folder>/validation-report.md \
  --type full --timestamp "2026-08-10 10:32" \
  --trigger "the first run of 07-validate"
```

- The `--timestamp` is a concrete string: get it with a separate `date '+%Y-%m-%d %H:%M'` call and write the printed value in — not `$(date …)` (see the timestamp rule of the loop).
- The value of `--type` is `full`, `quick` or `support` (a support-code round; see "Round types"), the `--trigger` is the trigger of the round in understandable words (the first run of 07-validate / after fix N / a confirming round / the continuation of an interrupted run).
- The last line of the output is the **`round-subdir:`** — hand this path over to `run-tests.py`, to the `as-test-runner` and to the report gate.
- **When continuing an interrupted run** add the `--reuse-open` flag: if the last round is still `in progress`, it does not open a new one.
- **A re-validation after incorporating a failure description** (the entry recognized it, see the entry of the skill): when opening the first round add the `--revalidation <folder>/failed-validation-NN.md` flag (and if the incorporation built in a drift, `--revalidation-drift drift-NN`) — the script writes into the header of the report and into the first sentence of the verdict of the round why the validation runs again.

**Fill the step table as you go — one step is one row.** When the step starts, a "<status:step_started>" row goes in (`--start`), on completion the final result with the same step name: the script overwrites its own "started" row, the `Time` stays the start, the order is the order of execution. If a "<status:step_started>" row stays without a result (you closed it under another name), `round-log.py close` does not close the round:

```bash
python3 <platform-scripts-mappa>/round-log.py step \
  specs/cycle-NN-<cycle-name>/test-report/<val-folder>/validation-report.md \
  --start --step "10:32|fast tests|npm test -- --run"
python3 <platform-scripts-mappa>/round-log.py step \
  specs/cycle-NN-<cycle-name>/test-report/<val-folder>/validation-report.md \
  --step "10:34|fast tests|npm test -- --run|✓ every fast test passed — 43 passed / 0 failed / 0 skipped"
```

- **The result cell states the conclusion first, in human language, then — if needed — the technical detail** (a count, a size, the name of the failed item). An exit code alone is not a result.
- **The report is written for a human: there is no rule code in the step name and in the result** (the codes of the prompt — `VD10`, `TR3`, `RV1` — do not go into the report); instead an understandable half-sentence (`code review`, `test report check`, `skipped — quick round`).
- **The test steps get one row per category, with the environment and the phase** — from the output of `run-tests.py` (`@ <environment> · <ui:mk_phase>: <phases>`; the `kornyezet` and `fazis` fields of `results.json`): `Test category: rest-e2e (remote · validate, dev-test)`. This way, after the round, it is visible which test ran where and in which phase.
- **A test category left out deliberately** is a "skipped" row of the step table, with a reason: `round-log.py step … --skip-category "<category>|<why>"` (e.g. "no VPN in this round"). The round coverage gate (RUN1) accepts this row as an exemption — without a reason it does not. **Only `--skip-category` may write the row of a skipped category:** a "<status:skipped>" row typed in by hand is not an exemption.

This way, even after an interrupted run, it is visible how far it got (see "Handling an interrupted run").

#### 0/c. The start of the validation — the `before_validate` anchor (only in the first round)

**After opening the validation's first round, before the tests, once** the anchor runner runs the plugins of the `before_validate` anchor (for example starting a database, reading a Jira issue) — not in a quick or a confirming round:

```bash
python3 <platform-scripts-mappa>/plugin-run.py --point before_validate \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-01
```

- **`exit 0`** → on to step 1; no bound instance → one line says so;
- **`exit 2`** → **the validation does not start**: a plugin gave `FAIL_*`, or an instance is invalid — STOP + human (VD5), the fix is in the printed lines; then the stop branch, the `after_validate` (`--stopped`) included;
- **`exit 3`** → a call of an `mcp` / `agent` instance (by the shared description of the plugin anchors), then the printed `--resume`.

<!-- ANCHOR:round-close-report -->
### 5. CLOSING the round in `validation-report.md` (VD9 — mandatory, BEFORE the logging script)

> **🔴 This step runs in every round — at a PASS and at a FAIL alike, on every branch.** The order is fixed: **first closing the `## <sec:round> N` block, only then `failure-counter.py`.** The closing prints the identifiers to hand over to the counter (the `failure-counter --failed-item: …` line), so the table of the round and the counter cannot drift apart.

**The block is closed by `round-log.py close`** — the mechanical fields (the result, the step lines, the "<sec:round_findings>" table, the DoD table, the header, the `## <sec:closing_summary>`) are written by the script, you only give the free-text parts:

You pass the free text **in a file**, not in a shell argument: write `round-NN/close.json` into the folder of the round with the file-writing tool, then call the script:

```json
{"steps": ["10:35|checking the test reports|report-gate-check.py …|✓ every required report is there"],
 "findings": [
   {"id": "MF-01", "severity": "Must fix", "what": "verifyToken() accepts the expired key as valid — src/auth.ts:42"},
   {"id": "SG-01", "severity": "Suggested", "what": "the error message is repeated in two places — src/auth.ts:80"},
   {"id": "DoD-03", "severity": "Must fix", "what": "the correlationId is missing from the response of the /verify endpoint"}],
 "dod": [{"id": "DoD-01", "result": "✓", "reason": "the token exchange returns 200"},
         {"id": "DoD-03", "result": "✗", "reason": "the correlationId is missing"}],
 "decision": "FAIL → fix, then a quick round."}
```

```bash
python3 <platform-scripts-mappa>/round-log.py close \
  specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/validation-report.md \
  --result FAIL --timestamp "2026-08-10 10:36" \
  --findings-file specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/close.json
```

The `state` field of an item — the `<field:f_state>` — is one of the four forms (on the example of a later round):

```json
{"findings": [
  {"id": "MF-04", "severity": "Must fix", "what": "the cache keeps the error too — src/cache.ts:12"},
  {"id": "MF-01", "severity": "Must fix", "what": "verifyToken() accepts the expired key — src/auth.ts:42", "state": "<status:finding_open>"},
  {"id": "DoD-03", "severity": "Must fix", "what": "the correlationId is missing", "state": "<status:finding_closed> — it went into the response header"},
  {"id": "NH-01", "severity": "Nice to have", "what": "the log message is long", "state": "<status:finding_wontfix> — outside the scope of the cycle"}]}
```

- **The `findings` list is every finding of the round**, in one table (`<field:f_an_id>` · `<field:f_severity>` · `<field:f_what_is_wrong>` · `<field:f_state>`): the items of the review (`MF-NN` / `SG-NN` / `NH-NN` — a short sentence, the script puts a link to the review of the round next to it, the complete description stays there), the failed tests (with the verbatim name of the `as-test-runner`) and the unfulfilled DoD items (`DoD-NN`, with a complete description). The severity is `Must fix` / `Suggested` / `Nice to have`; a failed test and a failed DoD item are `Must fix`.
- **The `<field:f_state>` is valid at the closing of the round, with four values:** `<status:finding_new>` (this round found it) · `<status:finding_open>` (carried over from an earlier round, it still fails) · `<status:finding_closed> — <what changed>` (fixed in an earlier round, this round confirmed it) · `<status:finding_wontfix> — <reason>` (a `<status:must_fix>` may not get it; the reason goes to the end of the "<field:f_what_is_wrong>" cell). **The `state` can be omitted:** then — and also when `<status:finding_new>` / `<status:finding_open>` is given — the script decides from the table of the previous round whether it is `<status:finding_new>` or `<status:finding_open>`; both are **open**. The "how many times in a row it has failed" counter stands only on an `<status:finding_open>` `<status:must_fix>` row (from the counter). The state is **not** rewritten after the fix: whether the fix worked is told by the `<status:finding_closed>` row of the next round.
- **The result of the round follows from the table:** in a FAIL round at least one open (`<status:finding_new>` / `<status:finding_open>`) `Must fix` stands, in a PASS round none — the script checks both, and stops with `exit 1` on a contradiction; the error message names the item and the right form (the `state` field of a closed item: `<status:finding_closed> — <what changed>`).
- At a PASS (or in case of a STOP/escalation) add the `--final "PASS"` / `--final "FAIL (stopped)"` / `--final "escalated"` flag: this updates the header and regenerates the `## <sec:closing_summary>` section.
- The script modifies **only the open block**; it does not touch a closed round — with one exception: after the fix, before the next round is opened, `round-log.py fix` writes the "<sec:round_fixed_items>" table of the closed round, and completes the "<sec:round_verdict>" section with the fixers and the verdict of the two gates after the fix (see step 8 of the self-healing loop). It does not touch the `<field:f_state>` cells of the "<sec:round_findings>" table.

The content expectations of the block (which you fill with the `steps` / `findings` / `dod` / `decision` fields of the file):

1. **The header line**: the result of the round in place of the `— in progress` (`— PASS` / `— FAIL` / `— <status:round_interrupted>`); the type of the round (`<status:round_type_full>` / `<status:round_type_light>` / `<status:round_type_support>`) should stay.
2. **`### <sec:round_steps>`** — one step is one row, in the order of execution, with the time of the start; in the result first the conclusion, then the **verbatim evidence** of the `as-test-runner` (the command issued + `X passed / Y failed / Z skipped`); at a **skipped** step the reason (`skipped — step 1 failed`, `skipped — the static layer failed`, `skipped — quick round`, `skipped — the plan does not describe how it runs`).
3. **`### <sec:round_findings>`** — every finding, according to the table above. There is no separate "failed items" and "code review" section: the result of the review is a row of the step table (a word and a sentence, without listing the items), the items stand in this table.
4. The **`### <sec:definition_of_done>`** table, the **`### Test reports`**, the **`### Task completion`**, and if there was a fix: the **`### <sec:round_fixed_items>`** (item by item: `<field:f_fixed_item>` · `<field:f_what_changed>` · `<field:f_files>` — `round-log.py fix` writes it from the item-by-item report of the fixing agents, and checks the file list against the files that actually changed according to the write-scope gate).
5. **`### <sec:round_verdict>`** — the first sentence is written by `close` (`--decision`: why a new round starts, or why the loop stopped / converged); after a fix `fix` completes it with the names of the fixers and the verdict of the two gates (`write-scope`: `CLEAN` / `OUTSIDE`, `contract`: `CLEAN` / `REVIEW` / `SUSPECT`).
5.a **Under the title of every section an italic explaining line** ("What this table shows: …") — the script writes it, it is for the reader.
6. **Update the header of the file** (`<field:f_current_status>`, `<field:f_round_count>`, `<field:f_last_updated>`), and when closing the phase (a PASS, a STOP, an escalation — **on all three branches**) the `## <sec:closing_summary>` section as well (the final result, the rounds split into full/quick, the re-run items, the escalation, a temporary environment change).

**A deterministic self-check** — after `round-log.py close`, **before** `failure-counter.py`:

```bash
python3 <platform-scripts-mappa>/validate-gate-check.py specs/cycle-NN-<cycle-name> --folder <val-folder> --stage close --conventions conventions.md
```

This checks the existence of the round block, the `## <sec:round> N` ↔ `round-NN/` match (TR5) and the open items. If it is `exit 1`, **do not run the logging script**, and do not close the phase — sort out the ✗ points printed first.

What it measures beyond that:

- **`RUN1` — round coverage.** In the full round **every** `<status:phase_validate>`-phase category of the machine run table of the plan appears in the `results.json` of the round. A failed round that stopped at the first failed step (the static layer, the review, an environment error) is an exception: its categories that did not run are not a RUN1 error, and they need no skip row. **If there is no `results.json` in the round folder, you did not drive the round from the machine table** — run it with `run-tests.py`, not with hand-issued commands: a manual run leaves no machine trace, not a single `EV` gate runs on it, and a whole test category can drop out of it without a trace. If a category deliberately cannot run in this round (no VPN, say), record it **in the step table of the round** as skipped, with a reason (`round-log.py step --skip-category "<category>|<why>"`) — this way the exemption is bound to the round, not to the whole report.
- **`SK1` — a silent skip is not evidence.** If a case is `skipped` in the JUnit XMLs of the round that the test file data sheet of the plan marks as `TC-NN` evidence in its `<field:f_test_cases>` line, the gate fails: the skipped test **verifies nothing**, yet it looks green. Run it (set the env variable that causes the skip), or — if it really cannot run in this round — write a `SKIP-EXEMPT: <test> — <why>` line into the `## <sec:notes>` section of `check-log.md`. The same rule holds in `dod-check.py`: a `skipped` case yields `?` there, not ✓.

---

## The `validation-report.md` — the complete validation report (VD9)

> **The file is not a one-line run log, but the complete validation report, written for a human.** Afterwards it has to be clear from it **what ran, in what order, with what result, what ran again and why, and what became of each finding** — without anybody having to look up the chat (after a `/clear` that does not even exist). If there is no `## <sec:round> N` block in the file, the phase did **not** do its job.

**Who writes what — the report and the machine counter are two separate files:**

| What | Where | Owner | Content |
|---|---|---|---|
| The header + the `## <sec:round> N` blocks + the `## <sec:closing_summary>` | `test-report/<val-folder>/validation-report.md` | **you (the orchestrator)**, with `round-log.py` | the event log of the run, one chapter per round, **appended — you NEVER overwrite an earlier round** |
| the failure counter | `test-report/<val-folder>/failure-counter.json` | **exclusively `failure-counter.py`** | a machine log for the stop (the number of fix attempts) — not part of the report |
| the review of the round | `test-report/<val-folder>/round-NN/code-review.md` | the `as-reviewer` | the complete description of the review items — the table of the report refers to it with a short sentence and a link |
| the test review | `test-report/<val-folder>/round-NN/test-review.md` | the `as-test-reviewer` (if the calling skill has it) | the complete description of the test items — the table of the report refers to it the same way |
| the fix worklist | `test-report/<val-folder>/round-NN/validate-task.md` | **you**; the fixer agent writes only the tick and the state line | the items of the failed round to be fixed — `tasks.md` is the contract, no fix goes into it |
| the failure description | `test-report/<val-folder>/failed-validation-NN.md` | **you**, at the stop; its status by the receiving phase and the next green validation | if the validation waits for a human: what failed, why it stopped, in which phase the error may be |

**🔴 The writing rule — APPEND-ONLY, you NEVER write the file out as a whole again.** The report is written by `round-log.py`: a new round goes to the end of the file, the script only modifies the block of the last round. If you still have to intervene by hand, you do it with a **targeted edit** (matched on a single anchor text) — rewriting the whole file is forbidden, because with a long report the model "summarizes" or drops the earlier rounds along the way, and the history is irrecoverably lost. What you may overwrite: **exclusively** the 3 lines of the header (`<field:f_current_status>` / `<field:f_round_count>` / `<field:f_last_updated>`), the `## <sec:closing_summary>` section, the **still open** (`in progress`) `## <sec:round> N` block, and — after the fix, before the next round is opened — the "<sec:round_fixed_items>" table of the closed last round and the completion of its "<sec:round_verdict>" (`round-log.py fix`). **You never touch the block of an earlier round** — you do not edit it, do not rearrange it, do not delete it.

**When you write:** in every round — this is step **0/b** and step **5.** of the "Validation steps", not a separate ceremony:
1. **at the beginning of the round (0/b)**: creating the file, if there is none + opening the new `## <sec:round> N` block;
2. **along the way**: the line of every step (an as-test-runner call, a gate, the review) into the step table — the same row at the start and at the end, so that the trace is kept even after an interrupted run;
3. **at the end of the round (5.)**: closing the block + updating the header (and, when the phase is closed, the `## <sec:closing_summary>`) — **before running the logging script**, at a PASS and at a FAIL alike;
4. **after the fix**: the "<sec:round_fixed_items>" table and the completion of the verdict (`round-log.py fix`), before the next round is opened.

### The template of the file

```md
<!-- INCLUDE:lang/07-validate.md#validation-report-sablon -->
```

### Mandatory content elements (without these the report is incomplete)

0. **Without codes** — there is no rule code in the titles, the step names, the cells and the summary; the name of the chapter is "<sec:round> N", the table of the fix within the round is "<sec:round_fixed_items>".
1. **The execution order, with timestamps** — the step table should show what ran, in what order, and **what was left out and why** (e.g. leaving out the heavy tests after failed fast tests). The "<status:skipped>" line is just as important as a step that ran.
2. **The evidence of the `as-test-runner` verbatim** — the command issued and the `X passed / Y failed / Z skipped` counts (TR1), after the conclusion. This is what makes it verifiable afterwards that an actual run stood behind the PASS.
2.a **The own report of the test tool in the folder of the round (TR3/TR5)** — the `**Report folder:**` line in the header of the `## <sec:round> N`, the result of the report check in the step table (which artifacts got in, how big they are). The report lives next to the log, in the own folder of the round; the textual log does not substitute for it, and the report does not substitute for the log. **The number of the folder name and the ordinal of the `## <sec:round> N` must match** — this is what makes the failed step and the evidence belonging to it pairable.
3. **The visibility of the re-runs** — every round is a separate block, and the `## <sec:closing_summary>` lists which items ran several times (this is the answer to the "what ran again" question).
4. **The findings and their state** — the "<sec:round_findings>" table with every finding, and in the `<field:f_state>` column their state at the closing of the round (`<status:finding_new>` · `<status:finding_open>`, how many times in a row it has failed · `<status:finding_closed>` · `<status:finding_wontfix>`, with a reason). The fate of a `<status:suggested>` and a `<status:nice_to_have>` item is visible here as well.
5. **The trace of the fix** — the "<sec:round_fixed_items>" table: item by item what changed, in which file (from the change, not from the free summary of the fixer); in the "<sec:round_verdict>" section the fixers and the verdict of the two gates (VD3a). If the gate found a weakening, **the affected file and the fact of the restoration** should get in as well (into the failure description of the stop).
6. **The verdict of the round in one sentence** — why a new round started, or why the loop stopped.
7. **The type of the round (VD10)** — `<status:round_type_full>`, `<status:round_type_light>` or `<status:round_type_support>` in the header of the `## <sec:round> N`, and in the step table the reason at the skipped steps: "<status:skipped> — quick round" (in a support-code round "<status:skipped> — no product change"). The **Rounds** line of the `## <sec:closing_summary>` should split it: how many full, how many quick, how many support-code rounds. Without this it cannot be verified afterwards whether the PASS came from a full round (or from a support-code round without a product change).

> **The rounds of the review go here as well** (RV1): `validation-report.md` is the **complete** quality history of the cycle — tests and review alike. The review of the round (`round-NN/code-review.md`) is the complete description of the items, not a log: the fate of the items is kept by the round table of the report, the attempt counts and the stopping limits by the failure counter.
