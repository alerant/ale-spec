<!-- Source note: the steps of a validation round — the fast tests, the static
     layer (the list of static checks, Sonar + the code review, merging the findings into
     one fix batch), the heavy tests and the regression. The 07-validate and the validate-quick-flow skills include
     it (build-time INCLUDE). The text is flow-neutral; where the validating skills differ
     (the round folder, the plan file, the source of the tests), it points to the
     parameter table of the calling skill. Edit it in one place. -->
### 1. The fast tests — the cheapest gate (`run-tests.py`, fallback: `as-test-runner`)

> **The round type (VD10):** the **complete fast set runs in every round** — in a full and in a quick round alike (VD10/4) —, because it costs seconds, and it catches it if a fix broke something elsewhere. **Sonar does not run here** (that is step 2).
>
> **If this step fails, the round ends here:** neither the static layer (2.) nor the heavy tests (3.) start. We do not spend a review and an E2E stack on code that is broken at the level of the unit tests.

#### 1/a. The tests — **with a script first, a subagent only if that does not work**

> **🔴 The raw test log should never get into the context.** Running and counting is machine work: this is done by `run-tests.py` from the **machine-readable run table** of `<plan-file>` (see the parameter table of the calling skill), and it answers in 10-20 lines. The `as-test-runner` subagent is the **fallback**, not the base case.

```bash
python3 <platform-scripts-mappa>/run-tests.py \
  specs/cycle-NN-<cycle-name>/<plan-file> \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN \
  --type gyors --phase <status:phase_validate>
```

- **`exit 0/1`** → the output contains, per category, the **command issued** and the `X passed / Y failed / Z skipped` counts, and on a failure the **exact names** of the failed tests — these go verbatim into the `--failed-item` values of `failure-counter.py`. The machine result stays in the `results.json` of the round folder.
- **`exit 2`** → there is **no machine-readable run table** in `<plan-file>` (an old cycle or an incomplete plan). In that case you **fall back to the `as-test-runner` subagent** (see 1/b), and in the report of the round state in one line that the machine table of the plan is missing — for `08-doc-sync`/`03` this is an item to fix, but it is **not** the FAIL of the round.
- **`exit 4`** → the table has an **environment error**: a category declared non-local points at a local target (EV5) — or a `${…}` variable of a cell is set nowhere (the entry gate catches this before the round already; then the variable has to be set, not the plan changed). **Do not run it** — a green result would then not be about the deployed component. If the target of the command is wrong (the declared `<field:f_environment>` is the right one), that is a **mechanical** error: you align the target of the command with the declared environment yourself (VD3b), and the round restarts. If the `<field:f_environment>` column is the wrong one, that is a content change — according to the caller's `drift` parameter. A variable that is not set is a missing piece of the environment: **the loop stops** (VD5, the 2nd non-fixable case).
- **The output also prints the ENVIRONMENT per category** (`@ dev`, `@ local`), and it goes into `results.json` too. **Carry this into the step table of the round**: it must be visible afterwards from the report where the test was green — a green JUnit XML on its own does not reveal which host it addressed.
- **The `⚠` lines about untracked files** (not stopping): at the start of the round an untracked file that got into the validated code, after the run a path the test run wrote into the work tree. Carry the line into the report of the round (`validation-report.md`) as a row of the round, and before the closing commit decide file by file (part of the code → `--add <file>`; a product of a test run → a `.gitignore` line and `--add .gitignore`, or fixing the test to write into a temporary folder) — otherwise the closing commit stops on it.
- **`exit 3`** → the table has a **placeholder error**: the substitution produces a double path prefix (`test-report/test-report/…` or `test-report/specs/…`, TR5/c). **Do not run anything, and do NOT fall back to the `as-test-runner`** — the script prints which row and which field is wrong. This is a **mechanical** error of the run table, not a code bug: you fix the cell in `<plan-file>` yourself (`{round}` = the full path, `{phase}` = the phase folder — see 0/a; a typo in an unknown `<field:f_phase>` value as well), then the two gates (VD3a), and the same round starts again (VD3b) — this is not a fix attempt.
- To confirm a single failed category in a quick round: `--only <category>`.

> **🔴 `EV6` — traffic evidence AFTER the run.** `EV1–EV5` protect the **target** **before** the run (host in the command, a reachability probe, the `localhost` ban). `EV6` protects the **traffic** **after** the run: *a green test does not prove that any request was even issued.* In a real cycle the E2E tests meant for the dev environment issued **not a single dev request** (the test bodies were empty shells), yet the round's `rest-logs` folder looked full — with 50 log files that were all `127.0.0.1` entries inherited from an earlier round.
>
> So, for every category with a non-local `<field:f_environment>`, the script checks whether any of the **audit artifacts** declared in the `## <sec:cv_test_reporting>` (TR3) table of `conventions.md` **(a)** came into being during the round and **(b)** contains the target host. On failure the category is a `FAIL` (it goes into `results.json` too) — and the fix is **not** copying a log in, but making the test actually address the target environment (`VD3`).
>
> **Cautious branch:** if the TR3 table declares **no** audit artifact, `EV6` is only a **suggestion** (a `·` line, under the `suggestions` key of `results.json`) — not every project takes on a REST audit log, and we do not fail a project for something it never signed up for. The default for `--conventions` is the `conventions.md` at the repo root; if it does not exist, the check is skipped.

#### 1/b. The fallback: the `as-test-runner` subagent

If `run-tests.py` returned `exit 2` (there is no machine table), call the `as-test-runner` subagent to run the fast (unit/integration) tests. The subagent returns a **structured summary** (see the contract of the agent) — you do not ask for the raw test log back.

> **🔴 If the subagent returns with a `## Run blocked (EX1)` section** — on some platforms (e.g. Antigravity) the subagent **cannot ask for command approval**, therefore it cannot run a test —, then:
> 1. **Do not restart** the subagent, and **do not accept** any estimated result of it (there will not even be one in the report).
> 2. **Run `run-tests.py` yourself**: as the main agent, approval works for you. On that platform this is the **only** working path, which is why the machine-readable run table of `<plan-file>` is not optional there.
> 3. **If the table is missing as well** (`exit 2`) **and** the subagent is blocked too: the tests cannot be run automatically on this platform → **STOP + human** with the "Where we are" header: *"The tests cannot be run: there is no machine-readable run table in `<plan-file>`, and the `as-test-runner` subagent cannot run a command on this platform (EX1). Two solutions: (a) let us complete `<plan-file>` with the machine table in phase 03, or (b) allow the necessary commands on the auto-run list of the platform."* This is the branch of the stop (VD5, the 2nd non-fixable case), with a failure description. **Never close the round as a PASS without a run.**

> **🔴 In the call you must hand over the report folder of the round** (TR5): `specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN/` — with the ordinal of the current `## <sec:round> N`. The subagent puts every artifact (including `sonar-report.md`/`.html`) here. Hand over as well **which categories** it runs in this round, so that in a quick round it does not generate a misleading report for the categories that did not run.

**The subagent works from two sources and nothing else (TR4):** it takes every **cycle-specific** technical detail (commands, URLs, ports, test users, obtaining a token, the start order, the prerequisites) from the `<sec:testing_strategy>` / `<sec:regression_impact>` / `<sec:e2e_infrastructure>` sections of **`<plan-file>`** — this is why phase 03 wrote the plan **self-containedly** by obligation (TC1/a) —, and the **project-level tool information** (the runner, the folder structure, the report table, the Sonar commands) from `conventions.md`. It does **not read** `test-conventions.md`, it does not work from old cycles, and it does **not guess**. At the start, **reference it explicitly** that the plan is the cycle-specific source of truth.

**Evidence check (TR1/TR2):** `run-tests.py` fulfills this **automatically** (it gives the command and the counts from a machine source, and it marks the `0 passed / 0 failed` case as a FAIL by itself — `TR2`). The rules below apply to the **fallback branch** (the `as-test-runner` subagent): for every category the **command issued** and the **counts** (`X passed / Y failed / Z skipped`) have to be there. If the evidence is missing for a category, or `0 passed / 0 failed` appears, do **not accept it as a PASS**:
- If, according to the Testing strategy of `<plan-file>`, that category should exist → this is a **FAIL** (`--failed-item "<category>: 0 tests ran"`), not a green result.
- If, according to the plan, the category deliberately does not exist → `N/A`, and write this out into the step table of the round as well.
- If the subagent reported without evidence, **ask it again** for the missing datum before you decide. Your own assumption does not substitute for the run.

> **The suggestion lines of `EV7` measure the env variables of NON-local categories.** If the command sets `REMOTE_BASE_URL=…` but that variable name does not appear in the test code being run, then the setting is **decoration**: the "dev" run was byte for byte the same as the local one — while the command, the `<field:f_environment>` field of `results.json` and the log all look like dev. The line **does not stop the run** (a switch read from a `pytest.ini` would be a false positive), but it also lands in the `suggestions` array of `results.json`: look at which variable the code actually reads, and either wire up the code or fix the command to the **actual** switch.

**Handling a plan deficiency (TR4) — it is not a code bug, do not start a fixer on it.** If the `## Plan deficiency (TR4)` section of the report is not empty (the runner left out a test group because a runtime detail is not in `<plan-file>` — e.g. starting the local Keycloak is not described, the test user or obtaining the token is missing):

1. **Look in `<plan-file>` yourself** — the runner may have been wrong, or it may be in another section. If it is there, hand it over to it explicitly, and run that group again.
2. **If it really is missing:** this is a deficiency of the **plan**, not of the implementation — the fixer agent cannot fix it (the code is not the fault), therefore **do not start a fixer on it**. An error of the plan goes according to VD3b: if the missing run detail can be filled in unambiguously from the existing sources of the project (`conventions.md`, the repo), that is a mechanical addition, you write it in; otherwise it is a content gap — according to the caller's `drift` parameter (full flow: a drift, with the `<status:drift_reason_missed>` reason). The justification of the drift **lists item by item what is missing** and for which test — for example: *"`<test group>` cannot be run: `<plan-file>` does not contain `<the missing datum>` (e.g. the start command of the local Keycloak and the data of the test user). This is a design deficiency, not a code error — the `as-test-runner` deliberately does not guess. The `<sec:testing_strategy>` section has to be completed self-containedly (TC1/a)."* You do not touch the status of the plan: after the incorporation of the drift the document changes in place.
3. **Log the result of the test groups that did run regardless** into the report of the round — the round is a FAIL, and the skipped group appears in the step table as a "<status:skipped> — plan deficiency" line.

### 2. The static layer — the static checks, Sonar + the code review in one batch (RV1/RV2/VD13)

> **Why here, BEFORE the heavy tests (VD13)?** The static checks, Sonar and the review **do not require a running stack** — and both find errors whose fixing **changes the code**. If the heavy tests (E2E + regression) ran first, the price of every static finding would be a discarded E2E run: after the fix the stack has to be brought up again anyway. Most of the cost of the loop comes exactly from this (VD10), therefore the order is: **cheap → static → expensive**.
>
> **The round type (VD10/RV2):** in a **full** round all of them run. In a **quick** round only the one(s) that were the source of the failure to be confirmed:
> - a failure of a static check (`static: <name>`) → only that check runs again (`--only <name>`);
> - a Sonar-originated failure (`Sonar QG: …`) → the Sonar analysis and the gate run again, the review does not;
> - a review item (`MF-NN`) → the quick-round run of the `as-reviewer`: it receives the review of the previous round and the diff of the fix, and tells about the open items of the previous round whether they closed (a re-review of the whole diff is forbidden);
> - otherwise the step **is left out**, and a `<status:skipped> — quick round` line goes into the step table.
>
> **You evaluate the result of the checks TOGETHER** — see point 2/c. Do not start a fix on the findings of the static checks or of Sonar until the review has also run in the same round.

#### 2/a. The static checks and the Sonar Quality Gate — `static-checks.py` + `sonar-gate.py` (do not read a report)

**One list, locally and in the PR round as well.** The static and security checks (starting the Sonar analysis, lint, type check, dependency and secret scanner) are listed by the `## <sec:cv_static_checks>` table of `conventions.md`, per row with the command verbatim — the pipeline only provides the environment, not the command. The run and the verdict are machine-made:

```bash
python3 <platform-scripts-mappa>/static-checks.py \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN
```

- **`exit 0`** → every check is green, and the analyses (`sonar-gate` in the `Failure` column) started;
- **`exit 1`** → at least one check failed: the printed `static: <name>` items are failed items of the round (`Must fix`), the log is in the round folder (`static-<name>.log`) — the fixer agent gets this, you do not read it;
- **`exit 4`** → an analysis **did not even start** (its command returned with a non-zero code, a tool giving SARIF gave no SARIF, or the Sonar server of the `local` mode cannot be started — the script starts or creates the framework's own labelled container without asking if it does not run, and runs a base scan before the first analysis of the cycle; a container that requires authentication or carries no label is this case too —, or a `remote` Sonar pointing to the local machine does not run: you ask the user about starting it, you do not start it yourself): this is an error of the environment, not a failure of the code — **the loop stops** (VD5, the 2nd non-fixable case);
- **a row with a SARIF threshold** (`sarif: <file> ≥ <severity>`): a finding above the threshold is a failed item **one by one** (`static: <name>: <rule> <file:line> (<severity>)`), one below goes into the report only; the fixer agent gets the items, not the raw log;
- **`exit 2`** → there is **no such section** in `conventions.md`: this is a project configuration deficiency — the static step does not guess a command. **STOP + human**: ask for the section to be added according to the template of `00-project-setup` (if the project has no such check, with an explicitly empty list). Do not rewrite `conventions.md` yourself.

**The framework's local Sonar container (`local` mode) stops at the end of the validation** — on the PASS and on the stop branch too, before the closing commit: `python3 <platform-scripts-mappa>/sonar_common.py stop-local conventions.md` (it stops it only if this run started it; the storage stays, the next validation starts it with `start`, without a base scan).

If the list contains a Sonar analysis, after it the gate is evaluated by `sonar-gate.py` from the API — `sonar-report.md`/`.html` stays as evidence, but you **do not read it**:

```bash
python3 <platform-scripts-mappa>/sonar-gate.py \
  --out specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN/sonar-report.md
```

The exit code decides, not your own judgement:
- **`0`** → the Quality Gate is OK (the `MINOR`/`INFO` hits do not block);
- **`1`** → QG FAIL **because of a finding** — the printed `BLOCKER`/`CRITICAL`/`MAJOR` list is the source of the fixing tasks (the filtering has already happened, you do not have to do it);
- **`3`** → QG FAIL **because of a threshold, without a blocking finding** — this is the **QG1 branch** (see below): starting a fixer with an empty failure list is forbidden;
- **`0` and `VERDICT: SKIPPED`** → the field deciding in the run (on the developer's machine `Sonar mode in cycle`, in the central CI `Sonar mode in CI`) says `none`, the layer does not run: this is **not** a green Quality Gate (the report says so too), and it adds no item;
- **`2`** → a usage error (there is no URL/projectKey/token, or the deciding Sonar field is missing/unknown) → the gate runs through the `as-test-runner` subagent, the old way; if it cannot be queried that way either, that is an error of the environment — **the loop stops** (VD5, the 2nd non-fixable case).

> **Give an instruction about Sonar in the call of the `as-test-runner` too** — the subagent does not guess: if you do not tell it, it **runs it**. Since the analysis is started by the static step, write out explicitly in the call of the `as-test-runner` that *"Sonar: skipped in this round"* — unless, because of an `exit 2` of `sonar-gate.py`, you are just handing the gate to it (then *"Sonar: should run"*). In the report `skipped (at the request of the caller)` then stands, which is **not** a PASS and **not** an N/A: when evaluating the round do not qualify it as green, and do not add an item to fix for it either.

Based on the report of the subagent:
- **Quality Gate PASS / N/A:** the informative `MINOR`/`INFO` hits of the `sonar-report.html` and `.md` reports that got into the round folder do not obstruct the validation.
- **Quality Gate FAIL or any fast test FAIL:** **do not start step 3 (the heavy tests)** — the result of the round is a FAIL, move on to the logging, then to the FAIL branch of the loop. When putting together the fix worklist, consider only the `BLOCKER`, `CRITICAL` and `MAJOR` level Sonar hits as obstacles that must be fixed (the subagent reports all of them, the filtering happens here, at you).
- **Quality Gate FAIL, but there is no `BLOCKER`/`CRITICAL`/`MAJOR` hit (QG1 — the `exit 3` of `sonar-gate.py`):** the gate was failed not by a finding but by a **threshold** (coverage, duplication, the quality gate on new code) — the script prints which condition and with what value. In that case starting a fixer with an empty failure list is **forbidden** — the loop would spin idle. What to do:
  - If the failed condition is unambiguous from `sonar-report.md` and it **can be fixed on the code side** (typically: missing test coverage on the new code) → add it as a concrete item to the worklist (e.g. *"Cover the new branches of `<file>` with tests — the coverage threshold of the QG is below X%"*), and let the name of the `--failed-item` be the failed condition (e.g. `Sonar QG: coverage on new code`).
  - If the failed condition **cannot be fixed within the scope of the cycle** (e.g. inherited duplication, a project-level threshold) → this is not a code bug: **the loop stops** (VD5, the 7th non-fixable case), the failure description names the failed condition, and gives two suggestions (reviewing the threshold in `conventions.md`, or a separate cycle). Do not start a fix.

#### 2/b. The code review — the `as-reviewer` subagent (RV1)

> The review runs **after the fast tests but before the heavy tests**: the diff compiles by then and is green at unit level, so we are not looking at half-finished code, while its findings can still be fixed before we ran anything expensive on it.

1. **Start the `as-reviewer` subagent** (its installed definition, called by its name), handing over to it:
   - **the diff of the cycle, as a file:** the diff between the cycle branch and the main branch (against the target branch named in the Merge strategy of `conventions.md`) **is written into a file by `review-diff.py`, you hand over its path** — do not entrust it to the subagent: on several platforms it cannot run a command (EX1). The diff is narrowed down to the code of the cycle — this is one of the largest token items of the phase —, and it does not get into your context either:
     ```
     python3 <platform-scripts-mappa>/review-diff.py --target <target> --exclude <generated-directory> \
       --out specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN/review-input/review.diff
     ```
     `--exclude` is a directory named as **generated** in `conventions.md` (typically `dist/`, `build/`, `docs-generated/`), one switch per directory; **in a quick round** `--since <snapshot>` as well: the `stash` value of the `scope-before.json` of the previous round (if it is empty, the `head` value) — so the diff is only that of the fix. The base of the diff is the merge base of the target branch and `HEAD`, its other side is the **worktree** (the tracked files and the new files that are not gitignored): the uncommitted fixes of the fixing loop are in it too. **Left out:** `specs/**`, the lock files, the generated directories and **the files of the framework** — the installed framework files (the list of every `alespec-install.json` and the registries themselves), `conventions.md` and the `.alespec-*/` folders except `.alespec-hooks/` (the hook is filled in by the project — it is the code of the project). The reason: reviewing the diff of the design documents is **pure duplication** — the as-reviewer receives `spec.md`, `<plan-file>` and `conventions.md` **as complete files, separately** anyway, and measures its judgement against their **current** content, not against their change; the files of the framework are written by the installer or by `00`, not by the cycle — their change is not the work of the cycle; while generated output and lock files are not subjects of a review. **Do NOT exclude the tests** — reviewing the test code is among the most valuable parts (a missing mock stub, for instance, is only visible there). The `review-input/` folder hides itself from git: it is not committed, it can be produced again from the commits. The script writes a single summary line (the number of files in the diff, the number of framework files left out) — hand it over to the subagent for the `<field:f_what_reviewed>` line of the header of the review. `exit 2` (no git, the target cannot be resolved) → an error of the environment, not a code bug: the review cannot be started, **the loop stops** (VD5, the 2nd non-fixable case), the failure description quotes the error line of the script.
   - `conventions.md`, `<plan-file>` and `spec.md`,
   - **the path of the review of the round:** `specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN/code-review.md` — every round gets its own file, the review of an earlier round is never overwritten;
   - **in a quick round:** the review of the previous round as well (`…/<val-folder>/round-<previous>/code-review.md`), with the explicit request to tell about the open items of the previous round whether they closed, and to look only at the diff of the fix (not at the complete diff).
2. The subagent saves the report into the folder of the round: **`specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN/code-review.md`**.
   > **If the subagent does not run, or does not produce a `code-review.md`:** this is **not** a code bug, therefore you do **not** start a fixer. The **type of the error** decides what to do — do not deliberate, look at the text of the error message:
   > - **A platform limit** (the text mentions a quota/allowance/limit — e.g. "usage limit", "quota exceeded", "reached its usage limit", or an allowance reset date): **do NOT retry.** The second call runs deterministically into the same thing, and wastes a round. Jump straight to the branch of the stop (VD5, the 2nd non-fixable case), and **copy the error message verbatim** into the failure description and the console message (together with the reset date) — the decision (an admin permission, waiting for the reset, another model pool) belongs to the user, not to you.
   > - **Every other error** (a timeout, a one-off crash, an empty answer): retry **once**.
   >
   > If the subagent cannot be run even so: **STOP + human** with the "Where we are" header — ask whether I should retry it, or carry out the review directly according to the aspects of `as-reviewer.md` in the main agent.
   >
   > **🔴 If you go down the fallback branch (the review is produced in the main agent), marking the origin of the report is MANDATORY.** The fallback runs on a different model and in a narrower context than the `as-reviewer` subagent, therefore it is systematically a weaker finding set — whoever reads the report later must see this:
   > - one line into the header of the `code-review.md` of the round: **Produced by:** the main agent (fallback) — the as-reviewer subagent could not be run: <reason>;
   > - in the step table of the round the name of the step should be `code review — done by the main agent (the as-reviewer could not be run)`, **never** `as-reviewer subagent`;
   > - write into the `## <sec:closing_summary>` section that making up for the subagent review is recommended;
   > - and a **second mandatory line** in the header: **Criteria list:** all <N> points walked through (or the omitted point named, with a justification). Without this, the rigor of the fallback is once again self-declaration.

   > **🔴 In fallback mode you must walk through THE SAME list, point by point (RV-FB1).** The fallback is not "a quick diff summary": the `as-reviewer` subagent's criteria list is **verbatim** below, and in a fallback **you** are the reviewer. Go through **every** point, and name in `code-review.md` where it is met and where it is not — especially at the **Test coverage** point: in a real cycle it was precisely the fallback branch that ran, and precisely this point that was skipped, which is why it never came to light that the "written" tests were empty shells (`assert True`). Marking the fallback (above) records the **origin**; it does not license lower rigor.

<!-- INCLUDE:shared/review-checklist.md -->

3. **Evaluate the report:**
   - **`<field:f_review_state>` = `<status:review_running>` in the header** → the as-reviewer **did not finish** the report (an interrupted run — RV-INC). The review gate **cannot be closed with it**: neither to green, nor to FAIL. The items already written out, however, are **real, only incomplete** — do not discard them and do not overwrite them; handle the step according to the error branch of point 2, and carry the partial items over into the input of the next review. `validate-gate-check.py` fails this mechanically as well.
   - **The `## <status:must_fix>` section is empty** (and the header says `<field:f_review_state>` = `<status:review_finished>`) → the review gate is ✓. If Sonar is green as well, the static layer is green → step 3 (the heavy tests) may go.
   - **There is an item in the `## <status:must_fix>` section** → the **round is a FAIL** (not a separate loop!): the items go into the "<sec:round_findings>" table of the round (the `findings` list of the `round-log.py close --findings-file` file), and you hand them over as `--failed-item`s at the logging.
     > **🔴 The item name for a review item:** it should be the **identifier** of the item appearing in the `code-review.md` of the round (`MF-01`, `MF-02`, …), never its paraphrased text — the stopping limit builds on a literal name match (the same rule as with `DoD-NN`). If the as-reviewer did not give an identifier, **add it in `code-review.md`** consecutively, before you log.
   - **A `<status:suggested>` and a `<status:nice_to_have>` item:** it **does not block**, and you do not ask about it — you decide on your own authority. If the item is within the scope of the cycle and can be fixed without risk, it becomes part of the fix (the next round will test it anyway); if it falls outside the scope or is uncertain, you do not fix it — do not start a scope creep. In both cases it goes into the table of the round, and `<field:f_what_became>` shows its fate (`<status:finding_fixed>`, or `<status:finding_wontfix> — <reason>`). It **never** goes among the `--failed-item`s.

#### 2/c. Merging the findings — one fix batch (VD13)

The failed static checks, the `BLOCKER`/`CRITICAL`/`MAJOR` hits of Sonar and the open `<status:must_fix>` findings are **failed items of the same round**: they go onto one worklist, into one `failure-counter.py` call, and they get fixed **in one fixer run** (the static and Sonar-originated ones → the `as-implement-fixer`, the review-originated ones → the `as-review-fixer`; if there are both, in the order of point 7 of the loop: first the `as-implement-fixer`, then, in the same iteration, the `as-review-fixer`). This way **one** snapshot and **one** pair of gates belong to one round (VD3a), and one fix attempt on the shared counter.

**If either half of the static layer fails, do NOT start the heavy tests (3.)** — the result of the round is a FAIL, move on to the gates of step 4 only as far as the evidence already available allows, then to the logging and to the FAIL branch of the loop.

### 3. The heavy tests and the regression checks (the `as-test-runner` subagent)

> **The round type (VD10):** in a **full** round the heavy tests + the **complete** regression set run. In a **quick** round this step **is left out** — the exception: if the failure to be fixed was itself a heavy test, then **exclusively that one item** runs (VD10/3).

Run it only if **steps 1 and 2 were both green** — the heavy tests are only worth it on a diff that is already statically clean. **Primarily with a script** — the same table, a different type filter:

```bash
python3 <platform-scripts-mappa>/run-tests.py \
  specs/cycle-NN-<cycle-name>/<plan-file> \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN \
  --type nehez --phase <status:phase_validate> --append
```

The `<field:f_preparation>` column of the table (at its end) brings the stack up and builds the package — with one runnable script —, `<field:f_prerequisite>` only **checks** (a reachability probe), `Cleanup` tears down — even if the run blew up. **A failure of the preparation or of the prerequisite is an environment error, not a test failure:** the runner writes the row with an `ENV` status, and returns `exit 4` — the round stops with the first understandable message (which row, which command, the tail of the output), no fixing agent starts, and `failure-counter.py` only gets a `--result ENV` trace (it is not counted); the closing message asks for the environment to be fixed, then for the round to be restarted, the `<field:f_fv_phase>` of the failure description is "none — environment error". In an old table without the `<field:f_preparation>` column `<field:f_prerequisite>` runs with its old meaning (the lint suggests moving it). In case of `exit 2` (there is no machine table), call the `as-test-runner` subagent, now to run the heavy tests (E2E + regression) — based on the tasks marked `TREG` in `tasks.md` and the `<sec:regression_impact>` table of `<plan-file>`. **Hand over the same round folder as in step 1** (TR5) — one folder belongs to one round, and the artifacts of the fast and the heavy tests go next to each other, and `--append` adds to the `results.json` of the fast pass, so that the round coverage gate sees both passes. It is the responsibility of the subagent to start the necessary backend services/containers, to resolve port conflicts and to clean up the temporary resources (see the contract of the agent).

> **⚠ A temporary port modification:** if the report of the subagent says a temporary config/port swap was needed, check whether, according to the report, the original state was successfully restored; if not, restore it yourself (`git checkout -- <file>`) before the validate phase ends — this must not get into the diff of the cycle.

### 3/b. The trial deploy — if the cycle affects the deployment

> **The round type (VD10):** it runs only in a **full** round, **after** the heavy tests and **before** the DoD and report gates. In a **quick** round it is left out (the next full round deploys again).

Run it only if steps 1–3 were green. The step calls the project's hook (`.alespec-hooks/sandbox.sh`), deploys into a **trial target** — it **does not touch** the running instance of the shared development environment —, and decides by itself whether it has to run (whether the cycle affects the deployment: in the full flow the **<field:f_deploy_affected>** field of the plan, in the quick-flow the diff of the cycle against the `files` patterns of the `## <sec:cv_deploy_conditions>` table of `conventions.md`; and the **<field:f_trial_deploy_status>** and **<field:f_trial_deploy_mode>** fields of the trial deploy):

```bash
python3 <platform-scripts-mappa>/run-tests.py \
  specs/cycle-NN-<cycle-name>/<plan-file> \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN \
  --sandbox [--version <trial-version>]
```

The script keeps the order: `down` (the leftover of an interrupted run) → `up` → `smoke` → on a failure `diag` **before** the teardown → always `down`; `sandbox-log.md` and the `sandbox/` subfolder (the diagnostics and the smoke result) go into the round folder, and a `sandbox` category is appended to the `results.json` of the round. **Exit code:**

| exit | meaning | what you do |
|---|---|---|
| `0` | green, **or a stated skip** (the cycle does not affect the deployment · no trial target: `not-needed` · not ready yet: `undecided` / `needed` / `planned`) | the `trial deploy` row in the step table of the round, with the reason from the script's output; with `undecided` / `needed` / `planned` the closing message recommends in one sentence: decide the trial deploy, command: `/as-project-setup deploy` |
| `1` | the trial deploy failed (the deploy, the start or the smoke) | the round FAILs; the item goes to `as-implement-fixer` with the diagnostics (`round-NN/sandbox/diag/`), **on the same counter** as every other failure (by the rules of the fix loop) |
| `4` | an environment error (the trial target cannot be reached, a missing tool or access) | **not a code error:** the round stops with the first understandable message, **no** fixing agent starts, the counter does **not** grow; the closing message asks for the environment to be fixed, then for the round to be restarted |
| `2` | a contradiction (the trial deploy is `ready`, but the hook is a skeleton; or the fields of the deploy section are incomplete, contradictory) or an unknown hook code | stop: the project setup is unfinished (`/as-project-setup deploy`), a human decision |

The trial deploy does **not** write the `DEPLOY_LAST_SUCCESS` line of `.alespec-env/deploy.env` — that is the trace of the real, merged deploy. The fixing agent does not touch the hook (`.alespec-hooks/**`): it is the project's file; it may fix the deployment set (the `files` patterns of the condition table), though.

### 3/c. The dev deploy — if the cycle affects the deployment, and the project asks for it

> **The round type (VD10):** it runs only in a **full** round, **after** the trial deploy and **before** the DoD and report gates. In a **quick** round it is left out (the next full round deploys again).

Run it only if steps 1–3/b were green. The step deploys the code of the cycle **onto the shared dev environment** (with the commands of `## <sec:cv_deploy>` of `conventions.md`), runs the health check and the dev test, and decides by itself whether it has to run: whether the cycle affects the deployment by the conditions of `## <sec:cv_deploy_conditions>` (in the full flow the **<field:f_deploy_affected>** field of the plan, in the quick-flow the diff of the cycle against the `files` patterns), whether **<field:f_dev_deploy_validate>** is `yes`, whether the **<field:f_dev_deploy_route>** fits the path of the project, and whether the **<field:f_deploy_state>** is `ready`. The PR round (`pr-validate`) does not deploy; in the fix loop of the end of the cycle (the `dev-test` round folder) it always runs next to a `ready` deploy, with the bumped version:

```bash
python3 <platform-scripts-mappa>/run-tests.py \
  specs/cycle-NN-<cycle-name>/<plan-file> \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-folder>/round-NN \
  --dev-deploy [--version <trial-version>]
```

The script keeps the order: the prerequisite check (if filled in) → the deploy with the version (in place of `{version}`, if empty, the cycle tag `<VERSION>-cycle-NN-<short commit>`) → the health check until the **<field:f_deploy_rollout_timeout>** → the running version query (if filled in) → the `<status:phase_dev_test>` rows (in the full flow the machine table of the plan with the permanent set of the project table, in the quick-flow the project table) → on failure the **<field:f_deploy_diagnostics>**. `dev-deploy/` goes into the round folder (`dev-deploy.md` and the logs), a `dev-deploy` category is appended to the `results.json` of the round. In the `dev-test` round folder the step opens a new attempt block in `test-report/dev-test/dev-test-report.md`, and also writes the result of the dev test into the root of the folder (the report gate of the end of the cycle works from it); the `dev-deploy.md` of the round points to the attempt block. **Exit code:**

| exit | meaning | what you do |
|---|---|---|
| `0` | green, **or a stated skip** (does not affect the deployment · `no` · `undecided` · the route is not meant for this path · the deploy is not `ready` · the PR round) | the `dev deploy` row in the step table of the round with the reason from the script's output; next to `undecided` or an unfinished deploy the closing message recommends in one sentence: decide it, command: `/as-project-setup deploy` |
| `1` | the deploy, the health check, the running version or the dev test failed | the round FAILs; the item goes with the diagnostics (`round-NN/dev-deploy/`) to `as-implement-fixer`, **on the same counter**; the dev environment stays on the failed version — the next full round deploys again, the rollback belongs to the stop of the loop |
| `4` | an environment error (a failed prerequisite check, an unreachable target, an environment error of the dev test, or a failure of the first run of the deploy chain) | **not a code error:** the round stops with the first understandable message, **no** fixing agent starts, the counter does **not** grow; at the stop the rollback runs (*The stop*) |
| `2` | a contradiction (the deploy section or the condition table is incomplete, contradictory; a row of the dev test has a cell error) | stop: fixing the project setup (`/as-project-setup deploy`) or the table, a human decision |

**One confirmation, at the start of the run** — the calling skill asks for it if `--dev-deploy --dry-run` prints `DEV-DEPLOY: <ui:mk_dd_yes>`; it covers every round of the loop (a fixing round may deploy again). In the `dev-test` round folder you do not ask: the confirmation of the end of the cycle covers the rounds of the loop too. The step does **not** write the `DEPLOY_LAST_SUCCESS` line of `.alespec-env/deploy.env`, and does **not** roll the test environment back: at a green end the instance stays, the rollback runs when the loop stops (`run-tests.py --deploy-failure <the round folder>`, see *The stop*).

### 3/d. The early signal of the gates of `08` — a warning

In a **full** round, after 3/c (if the project has a test inventory, in the quick-flow too): the two own gates of the generated documentation run **as a warning** — not a failure, not a fixing item, the counter does not grow:

```bash
python3 <platform-scripts-mappa>/test-inventory-check.py --conventions conventions.md
python3 <platform-scripts-mappa>/tc8-gate-check.py specs/test-conventions.md
```

One line into the block of the round: "the gates of `08`: N new test files without an inventory · M register errors" — `08` knows from it what awaits it. The fix belongs to `08` (the fix round of the validation may not touch `docs-generated/**` and `specs/test-conventions.md`).

**A feature is only done if every test, Sonar and the code review passed as well.** A partial PASS is not acceptable: if any test, Sonar or the review fails, the whole validate is a FAIL.
