# Troubleshooting

← [Back to the main page](../../README.md) · [Page index](README.md)

When a phase or a script stops, its output always says three things: **what happened**, **what the recommendation is** and **the exact command**. This page collects the common stops in one table (symptom → cause → action), and below it the glossary: the meaning of the short identifiers (`KF1`, `CE4`, `TS7` …) you see in script output and in the files installed into the project. The installer's errors: [Updating, uninstalling, troubleshooting](upgrade.md).

## Symptom, cause, action

| Symptom | Cause | Action |
|---|---|---|
| A phase stops right at the start: "`conventions.md` in an old format" | `conventions.md` was made with an earlier framework version (the format marker is missing). | `/as-project-setup update` — it carries it over to the new form in one table, with one approval. |
| A phase stops on an `undecided` field | The phase needs a setting you did not decide at the project setup. | The output names the section: `/as-project-setup <section>` (for example `deploy`, `https`, `review-and-merge`). |
| `/as-create-pr` stops: "you are not logged in with the `gh` CLI" | `gh auth status` failed: there is no `gh` login on the machine — or the `GITHUB_TOKEN` environment variable holds the token of another account, which overrides the login (`gh auth login` does not overwrite it). | `gh auth login` in a new terminal (take `GITHUB_TOKEN` out of that terminal if it belongs to another account), then `/as-create-pr` again. |
| The report gate: "COPY — … is byte-identical with …" | An HTML report (a file, or a folder with HTML in it) was copied over from another round or phase folder instead of being generated in this round — it is no evidence about this round. | Run the report-generating command of the row so that its output lands in the round folder (the gate prints the folder); do not copy reports between folders. |
| The dev test's report gate asks for a unit or coverage report, or stops: "the table … is in the old form" (`exit 2`) | The `## Test reporting` table of `conventions.md` has no `Run categories` column, so the gate cannot tell which rows the dev test produced. | `/as-project-setup update` — it proposes the categories row by row (unit report → `unit`, REST audit log → the local `rest-e2e` categories …), one approval; then the gate asks only for the rows of the categories that ran. |
| A phase (or the gate of the plan) stops: "## Architecture (the section is missing)" | `conventions.md` carries the format marker, but a non-core section (for example `## Architecture`) is missing from it — this is not "none prescribed", it is an undecided setting. | The command in the output: `/as-project-setup architecture` (for the other sections their own word, for example `test-report`, `versioning`); if the project really prescribes no architecture, the single line of the section: `none prescribed`. |
| "The cycle is suspended" | Because of a bugfix cycle a `suspended.md` stands in the folder of the cycle. | After the bugfix cycle is merged: `/as-synchronize-cycle input: @specs/<cycle>`. |
| "The main branch is ahead" | Another cycle was merged into the main branch meanwhile. | `/as-synchronize-cycle input: @specs/<cycle>` — it brings in the fresh main branch. |
| The phase-closing commit stops on files outside the cycle folder | The planning phases may write only the cycle folder; there is a change outside. | Per file: if it is your work, call it again with `--keep <file>`; if it is the agent's, restore it to the printed base commit. |
| The commit stops on the secret protection | A secret file under `.alespec-secrets/` is tracked, a private key stands in a tracked file, or a secret-looking line stands in the bug material / the analysis. | A tracked secret file: take it out of tracking in a separate commit outside the cycle (`git rm --cached <file>`, `git commit`); a private key: the agent asks key by key where it comes from (a locally generated test / development key, a key of a shared development environment, a key of an external service); if it is a locally generated test key and should stay tracked, one line in the `.alespec-env/secret-exceptions.txt` exception list (`<path> # <origin>: <your reason>`), in a separate `chore` commit narrowed to the list (the agent writes it on your answer) — the list lets only the framework's secret protection through, it is not a platform approval; for a key of a shared environment or an external service the agent recommends taking it out of tracking; if it need not be tracked, take it out of tracking, also in a separate commit — the phase commit must not carry the staged deletion; a secret-looking line: mask it (`API_TOKEN=***`) at the printed `file:line`, and call the same again. |
| The platform blocks the commit (the agent reports that the platform's permission system refused a git call) | The permission system of the agent's platform — for example a private key stands in the commit; this is not the framework's gate, and the exception list does not let it through either. | The agent does not retry, and does not look for a workaround: it says which call got stuck, and gives the exact command. You decide whether to run it yourself (on Claude Code `! <command>`), or take the file out of the commit (`git restore --staged <file>`, and into `.gitignore`). |
| `failure-counter.py` stops with `exit 2`: "the folder given stands under `test-report/`" | The call got a round or phase folder (`…/test-report/validate`) instead of the folder of the cycle; the script does not fix it silently, because otherwise a `test-report/validate/test-report/validate/` tree would be born. | Call it again with the command printed in the output (the root of the cycle, with `--folder <folder>` if needed). The log did not change, and this does not use up a fix attempt. |
| `/as-quick-flow` stops on a return: "a modified or new file stands outside the folder of the cycle" | You returned to an existing quick-flow cycle (`spec-plan.md` stands in the folder), phase 3 has not started, and a file outside the folder of the cycle changed in the working tree — no code may be made during planning. | The output gives three ways, file by file: your own work → commit it outside the cycle, or set it aside (`git stash`); your file that has to stay → the printed `main-ahead-check.py … --keep <file>` call (not lasting); the agent's → a restore to the `Base:` commit. |
| "You stand on the main branch" at a commit | The commit of a phase can only be made on the cycle branch. | Switch to the cycle branch, and repeat. |
| "A framework script is missing" | The installation is older, or a file is missing from the installed framework. | `/as-version --verify`, then re-run the installer. |
| Opening the cycle stops on the branch-name template | The branch-name field is not a template (an old project), or `<jira>` stands in it without a ticket number. | An old field: `/as-project-setup update`; `<jira>`: give the ticket number (`--jira <key>`). |
| The working tree is "dirty" when a cycle or a small change starts | There is an uncommitted change in the working tree. | Commit or set aside your own change, and call it again. |
| `run-tests.py` `exit 4`: the environment is wrong | A non-local test category points to a local target, or the reachability probe failed. | The real target host should stand in the command of the table, and the target should be reachable; otherwise a green result would not be about the deployed component. |
| The validation stops, a `failed-validation-NN.md` is made | An error was left after three fix attempts, or it cannot be fixed within the round. | The failure description names the recommended phase; the closing message gives the exact command (for example `/as-implement input: @…/failed-validation-NN.md`). |
| The consistency gate of the doc-sync fails | The generated documentation and the code differ (a rename, a missing diagram, the folder index). | The questions go into `doc-sync-questions.md`; after the answers the phase runs again. |
| The size guard of the small-change path stops | The change is too big (by default above 3 files / 30 lines), or it touches a test file. | The output gives the command: up to three times the limit `/as-quick-flow input: <the description>`, above it `/as-add-cycles`. The change stays in the working tree. |
| The small-change path does not merge: "no fast-forward possible" | The main branch moved ahead meanwhile. | Bring in the main branch (`git rebase <main branch>`), and run the printed merge command. |
| `/as-version --verify`: a modified or missing framework file | An installed framework file was rewritten locally, or it is missing. | Re-run the installer (the local change shows as a conflict — the installer asks). |
| "The subagent is not installed on this platform" | The platform does not know the name of the agent — an installation error. | Reinstall the framework, then restart the step. |
| "Python not found" at a skill command | The Python command chosen at installation does not run on the machine today. | Try it with `python3`, `python`, then `py -3`; re-running the installer fixes it for good. |
| The phase-closing step stops without a commit: a list written into one line | A new line of a document of the cycle holds a list written into one paragraph (`(1) … (2) …`, `(a) … (b) …`, `1) … 2) …`); the gate does not look at the old lines. | Break the printed lines (`file:line`) into a list with one item per line — numbered if the order matters, otherwise `-`; `<br>` in a table cell —, and call the phase-closing step again. |
| A planning phase would say "done", but a later phase sent back | A later planning phase found a gap in its document, and wrote it into a `*-input-from-next.md` file (what is missing, what it waits for). | Run the target phase with the command printed by the sender: it reopens its document, works the item in and closes it, and its closing message gives the command of the sender. The "Sent back" line of `/as-cycle-status` shows it too. Until then do not commit and do not discard the half-done work of the sender. |
| The gate of the plan stops on an open sent-back item | An item of a `*-input-from-next.md` is still open — until the target phase closes it, the plan cannot be closed. | The output names the target phase and its command: run that. |

## Glossary

Short identifiers stand in script output and in the files installed into the project (the templates of `conventions.md`, of the bug report and of `test-conventions.md`) — the names of the framework's rules. Their meaning in one sentence:

| Identifier | Where you see it | What it means |
|---|---|---|
| `BD1`–`BD15` | `conventions.md`, git section | The git and branch rules: an own branch per cycle from the main branch, the branch-name template, the folder name, the project without version control. |
| `BQ7` | `conventions.md`, Merge strategy | Without a decision or a remote the cycle merges directly into the main branch. |
| `RM8` | `conventions.md`, Review and merge | The switch table of the cycle end (PR submission, SDD mode, skipping the PR round), with English literals. |
| `VS1` | the plan's gate | The allowed value of the `Version step` field of `plan.md`. |
| `VP1`, `VP2` | `version-bump.py`, the cycle end | The two verification points: the local validation and the pre-merge round of the cycle end (the PR round or the dev test); on a failed version sync the second does not run. |
| `LG2`, `LG17` | `conventions.md` | The language setting is fixed at installation; there is no language field in the project. |
| `KT1`–`KT7` | `conventions.md`, Test execution; `/as-run-tests` | The project-level test run table (the source of the out-of-cycle runs). |
| `TP1`, `TP4`, `TP4/b` | the plan's gate, `run-tests.py` | The coverage of the test plan and the columns of the machine run table (in a fixed order). |
| `PH1`–`PH3`, `PS1` | `run-tests.py`, the plan's gate | The `Phase` column of the run table (which phase runs the row), the lint of the table, and with a `ready` deploy the `package-smoke` row. |
| `G1`–`G7`, `S1`–`S3` | `run-tests.py --lint`, the planning gate | The syntax of a table cell (a command only, without explanatory text) and the presence of the mandatory sections. |
| `TR1`–`TR7` (`TR5/b`, `TR5/c`) | `conventions.md`, Test reporting; the report gate | The artifacts of the test report: what goes into the round folder (only the rows of the run categories that ran in the round), how fresh it is (and that it is not a copy of another round's report), and carrying over a structure change. |
| `RL1`, `RL2` | `conventions.md`, the validation gate | The per-test subfolders of the REST logs, and whether the remote test really called a remote address. |
| `EV1`–`EV12` | the planning gate, `run-tests.py` | The rules of the target environment: local or remote, the target host in the command, a reachability probe, the deployment before the validation. |
| `TS1`–`TS8`, `TD0`–`TD7` | the planning gate | The blocks of the test scenarios and the recipe of their design (dimensions, observation, countability, negative control). |
| `TA1`, `TI1`, `TI2`, `TX1`, `TT1` | the planning gate | The test datasheet, the form of the test identifiers, the task ↔ test link (every test to run is a separate checkbox), and the table of the test coverage. |
| `C1`–`C7`, `D1`, `DI1`, `SC1` | the planning gate | The coverage chain (`DoD-NN` → plan section → task) and the form of the DoD points; `C7`: the source of a setting given at deploy time. |
| `KF1`, `KO1`, `KX3`, `WY1`, `PID1` | the planning gate | The mandatory parts of the plan: the configuration lifecycle, the environment coordinates, taking over the elaborated blocks of the spec verbatim, the purpose of the entries, the stable `[P-…]` identifiers. |
| `GA1`, `GC1`, `HT1`–`HT3`, `DA1`–`DA3` | the planning gate | The stamp of the gate run in the header; the gate configuration moves together with the structure; the HTTP addresses and the TLS connections; a contradiction of the fields that affect deployment. |
| `RP1`, `R1`, `A2`, `V1`, `V2` | the planning gate (`--paths-only`) | The path format (code relative to the repo root, a doc link relative to the file) and the presence of the contract blocks of the spec in the plan. |
| `TMP1`–`TMP5` | the spec's gate (`--temp-only`) | The temporary structures (a compatibility version, a feature flag) and the removal items of the roadmap match in both directions. |
| `FT1` | the spec's gate (`--temp-only`), the planning gate | An unapproved assumption (`- [ ] FT-NN`) stands in the spec — until then the spec cannot be closed; the user approves the assumption. |
| `MK1`–`MK6`, `SH1` | the report of the analysis (`05`) | The category code of the findings (for example a coverage gap), and the parallel slices of the analysis. |
| `QG1` | `sonar-gate.py` | The Sonar gate failed on a threshold, without a concrete finding — it is not to be answered with an empty fix list. |
| `CK1`, `TFV…`, `TDT…` | the validation gate, `check-log.md` | The label of a fix in the log: a task identifier, for a fix without a task the number of the failure description (`TFV02`). |
| `RV1`, `SK1`, `TB1`–`TB3`, `RUN1` | the validation gate | Whether the review can be closed; a skipped test is not evidence; an empty test or one that checks nothing; every category ran in the round. |
| `VD9`, `VD10` | the validation | The `Type` of a test category (`gyors` / `nehez`) decides what runs in the fast round. |
| `IP1` | the handover files between phases | Closing a handed-over item (`*-input-from-prev.md`). |
| `NX1`–`NX5` (`NX4`) | the planning phases, the gate of the plan | The send-back: a later planning phase writes the gap it found in the document of an earlier phase into `*-input-from-next.md`, and gives the command of the target phase; `NX4`: while the item is open, the gate of the plan stops. |
| `LS1` | the planning and the validating phases | A list in the documents of the cycle is always one item per line; the phase-closing commit stops on a list written into one line. |
| `RED1` | the bug report template, the validation | Every `[RED]` task needs a failed run — the reproducing test fails first, and is green after the fix. |
| `DS2`–`DS25` | the doc-sync, `ds22-gate-check.py` | The rules of the documentation sync; `DS22` is the consistency gate. |
| `TC1`–`TC13` (`TC1/a`, `TC1/c`, `TC10/b`) | `specs/test-conventions.md`, `tc8-gate-check.py` | The rules of the register of recurring test expectations; `TC8` is its gate. |
| `LD1`–`LD8` | `docs-generated/test-description.md`, `test-inventory-check.py` | The rules of the test inventory; `LD5` is its gate. |
| `MG1`–`MG10`, `MT5`–`MT11` | `manual-test-gate-check.py` | The checks of the gate of the manual test plan and the structure of the plan. |
| `CE1`–`CE14` (`CE4/b`, `CE7/b`) | the log of the centralized CI | The steps of the PR round in CI (`ci-run-review-merge.sh`): prerequisites, validation, version bump, merge, notification. |
| `CS6` | notification | A notification about the failures of the cycle end. |
| `EX1` | the `## Run blocked (EX1)` heading of a subagent's output | The subagent could not run its command (the platform's permission blocked it); it made up no result — the caller runs the script itself, or the phase stops. |
| `PW4` | `worktree-setup.py` | Filling in the tool folders in a fresh git worktree. |
| `PC1`–`PC3`, `PE1` | the phase-closing commit | The phase-closing commit goes without asking, and the phase ends with the closing message. |

## See also

- [Concepts](concepts.md) — why the framework works this way, and what it does not claim;
- [Updating, uninstalling, troubleshooting](upgrade.md) — the stops of the installer.
