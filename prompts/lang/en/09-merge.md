<!--
  The PROJECT-LANGUAGE blocks of `09-merge` (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/09-merge.md#<anchor>`.
  The blocks were moved here VERBATIM — do not rephrase, do not unify.
  The ANCHOR lines are NOT part of the inlined text, they are delimiters only (8.9).
  CAUTION: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:RD8-merge-megerosites -->
> *"Validation and review are clean (07), the doc-sync gate is green. I am ready to merge according to the `<provider>` strategy (`feature/cycle-NN-<cycle-name>` → `<target branch>`). May I proceed?"*

_On the branch of skipping the dev test — this question is always asked:_
> *"Validation and review are clean (07), the doc-sync gate is green. **The dev test was skipped** — your decision, after an environment error: `<the reason>`; the failure description: `test-report/dev-test/failed-validation-NN.md`, root cause: `<the Root cause line>`. The cycle is merged **without a dev test** according to the `<provider>` strategy (`feature/cycle-NN-<cycle-name>` → `<target branch>`). May I proceed?"*

<!-- ANCHOR:zaro-uzenet -->
> *"Validation and code review succeeded in 07, the doc-sync gate is green, and I closed the cycle according to the Merge strategy in `conventions.md` (`<local merge: squash | merge commit | rebase — by the Merge type` / `PR created>`). The cycle closed successfully, and it produced version `<X.Y.Z>` (`VERSION`). The main-branch check (`pr-round.py fresh`): `<the OK line of its output>`. `<on the branch of skipping the dev test: “We skipped the dev test because of an environment error (<the reason>; test-report/dev-test/failed-validation-NN.md): the cycle was merged without a dev test.”>`"*
>
> *In a support-code cycle (the bump `VERSION_STEP=NONE`) instead of the first two sentences: "The validation closed with a support-code round (only the fast tests — the cycle has no product change, so the code review was skipped), the doc-sync gate is green, and I closed the cycle according to the Merge strategy in `conventions.md`. The version did not change (`<X.Y.Z>`), there was no deploy and no dev test."*

Then the output of `phase-close.py`, **verbatim** — the script chooses the next step from the roadmap (is there a next, still open cycle; for a bugfix cycle, if a suspended cycle waits for it, its continuation). If the last line of the output is the switch-back question, wait for the answer — this is the only exception to “verbatim, nothing after”:

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase 09 --result pass --cycle specs/cycle-NN-<cycle-name>
```

_If the script cannot run, the tail by hand, in the same order — ONE command according to the roadmap:_
> `Commit: <identifier> — <message>`
> <there is a next, open cycle on the roadmap: <doc-link:`/as-write-spec`|skills-and-agents#as-write-spec> | there is none: <doc-link:`/as-add-cycles`|skills-and-agents#as-add-cycles>>
> *Before starting the new cycle, be sure to run a `/clear` command to empty the context, then use this command:*
> ```
> <a next cycle: /as-write-spec input: @specs/roadmap.md, cycle: cycle-NN-<cycle-name> | none: /as-add-cycles>
> ```

_For a bugfix cycle, if the `Suspended cycle` field of `bugfix-01/bug-report.md` names a cycle and it is still suspended, instead of the command its continuation:_
> `Commit: <identifier> — <message>`
> *<doc-link:`/as-synchronize-cycle`|skills-and-agents#as-synchronize-cycle>*
> ⚠ *The bugfix cycle is done — the suspended cycle can continue now: `<cycle-NN-name>`, branch `<branch>`; it stopped at: <its first unclosed phase>.*
> *Before it, run a `/clear` command to empty the context:*
> ```
> /as-synchronize-cycle input: @specs/<cycle-NN-name>
> ```
> *Shall I switch back to the `<branch>` branch now?*

<!-- ANCHOR:pr-kotelezo -->
> *"According to the `## Review and merge` section of `conventions.md`, this project **submits PRs** (`PR submission: yes`). `/as-merge-deploy-test` may only be used in the PR-less mode — with a PR the end of the cycle is two separate steps:*
> ```
> /as-create-pr input: @specs/cycle-NN-<cycle-name>
> /as-merge     input: @specs/cycle-NN-<cycle-name>
> ```
> *Start with `/as-create-pr`."*

<!-- ANCHOR:pr-felesleges -->
> *"According to the `## Review and merge` section of `conventions.md`, this project does **not submit PRs** (`PR submission: no`) — the cycle closes with the `/as-merge-deploy-test` skill, in a single step. Should I open a PR anyway (e.g. because this cycle needs an external review), or shall we switch to `/as-merge-deploy-test`?"*

<!-- ANCHOR:gh-belepes -->
> *"To open the PR you have to be logged in with the `gh` CLI — you are not logged in now (`gh auth status` gave an error). Open a **new terminal**, and run:*
> ```
> gh auth login
> ```
> *Once you are logged in, run again:*
> ```
> /as-create-pr input: @specs/cycle-NN-<cycle-name>
> ```"

<!-- ANCHOR:glab-belepes -->
> *"To open the merge request you have to be logged in with the `glab` CLI — you are not logged in now (`glab auth status` gave an error). Open a **new terminal**, and run (with a self-managed GitLab, with the `--hostname <host>` switch):*
> ```
> glab auth login
> ```
> *Once you are logged in, run again:*
> ```
> /as-create-pr input: @specs/cycle-NN-<cycle-name>
> ```"

<!-- ANCHOR:deploy-megerosites -->
> *"The cycle is ready for the test environment as version `<X.Y.Z>` (`<commit>`). **What:** the tip of the `feature/cycle-NN-<cycle-name>` branch, `<package / image>:<X.Y.Z>`. **Where:** `<target environment>`. **Command:** `<the build and deploy command, verbatim>`. **If the dev test fails:** after the diagnostics the fix loop starts, without human intervention — the rounds of the loop **deploy the fixed code again** with the bumped version and run the dev test, without a separate question (this approval covers the rounds of the loop too); `<rollback command>` runs only when the loop stops, then the version bump is reverted, and `main` stays untouched. May I deploy?"*
>
> *Choices: **deploy** · **no** (stop, `main` untouched) · **the deploy is skipped, the dev test runs on the running instance** (running version: `<the query result>`). `<If the plan's <field:f_self_deploys> field is yes: “According to the plan the cycle deploys itself: <the field text> — so I recommend the skip.”>` `<Only if failed-validation.py env-open exits 0: · **the dev test is skipped, the cycle is merged without a dev test** (with a mandatory reason — the last dev test failed because of an environment error: `failed-validation-NN.md`, root cause: <the Root cause line>; the recommendation is fixing the environment and the deploy)>`*

<!-- ANCHOR:dev-teszt-riport-sablon -->
```markdown
# Dev test report — cycle-NN-<cycle-name>

- **Result:** `<PASS | FAIL | skipped>`
- **Attempts:** <N>
- **Last updated:** <YYYY-MM-DD HH:MM>

## Attempt <N> — <YYYY-MM-DD HH:MM> — <in progress | PASS | FAIL | skipped>

| | |
|---|---|
| **What** | cycle branch: `feature/cycle-NN-<cycle-name>` · commit: `<SHA>` · version: `<X.Y.Z>` · tag: `<package / image>:<X.Y.Z>` |
| **Where** | `<target environment: name and address>` |
| **Command** | `<the build and deploy command, verbatim>` |
| **When** | `<YYYY-MM-DD HH:MM>` |
| **Exit code** | `<0 or the error code>` — the full output: `deploy.log` |

### Main-branch check

- **Result:** `<the OK line of the pr-round.py fresh output>`

### Health check

- **Command:** `<the health-check command>`
- **Result:** `<green, first green response at <HH:MM:SS> / the timeout (<timeout>) expired, last output: …>`
- **Running version:** `<matches the tag / differs: … / not queried>`

### Dev-test

- `<category>` (<environment>) — <X> passed / <Y> failed / <Z> skipped — `<PASS | FAIL>`
- Exit code: `<code>` · [`results.json`](results.json)

### Report gate

- `<the summary line of report-gate-check.py, verbatim>`

### Rollback

- Command: `<the rollback command>` · exit code: `<code>` · [`rollback.log`](rollback.log) · [`diagnostics.log`](diagnostics.log)

### What followed

- <Fix loop — [validation-report.md](validation-report.md) | Stop — [failed-validation-NN.md](failed-validation-NN.md)>
```

_The header and the `## Attempt` heading are written by `--dev-test-attempt`, the **Dev-test** section by the run of `--phase dev-test`, the **Rollback** part by `--deploy-failure`. You write the deploy part (the table, the Main-branch check, the Health check), the **Report gate** line and — only for a failed attempt — the **What followed** line, to the end of the block. When the deploy is skipped, the line of `--deploy-skip` stands in place of the table._

<!-- ANCHOR:fo-ag-stop -->
> **[CYCLE END · stopped · the main branch]**
> *"The cycle end stopped before the deploy and the merge: <the STOP line of pr-round.py fresh, verbatim>. `main` is untouched, nothing changed on the cycle branch. To do, in this order — a `/clear` before each:"*
> ```
> <the commands of the pr-round.py fresh output, in order, verbatim>
> ```
> *The synchronisation brings in the fresh main branch, the validation measures the brought-in code (in the full flow the doc sync then updates the documentation), and the rerun of the cycle end starts with the same check: only a cycle validated green on today's main branch goes on to the deploy and the merge."*
> *If the STOP line names untracked files, the action in the output is not a chain of commands but, for each file, the commit or a `.gitignore` line and its commit, then the cycle end again — without validation: after the commit the validated code matches the committed one.*

<!-- ANCHOR:dev-teszt-bukas-uzenet -->
> **[DEV TEST · failed · `<the cause in one word: deploy / health check / test / report gate>`]**
> *"The dev test failed, and <the fix loop did not get it green after <N> fix attempts / the error cannot be fixed in the loop / an environment error — the fix loop did not start; if the environment cannot be fixed in time, on a re-run of `/as-merge-deploy-test` the dev test can be skipped with a reason, and the cycle is merged without a dev test>; `main` is untouched. The evidence is in the `test-report/dev-test/` folder (together with the rounds of the loop). The test environment <is back on the previous version / the rollback failed too — the environment stands on the faulty `<X.Y.Z>` version and has to be fixed by hand>, the version bump has been reverted. The next step is recorded in a failure description: `test-report/dev-test/failed-validation-NN.md` — the fault is probably in phase <proposed phase>, because <reason>. <one or two sentences on what the receiving phase has to take into account>. From there the flow returns here the usual way: … → 07 → 08 → `/as-merge-deploy-test`; the version bump is recalculated, and the deploy and the dev test run again."*

Then the output of `phase-close.py`, **verbatim** — the script chooses the command from the `<field:f_fv_phase>` field of the failure description:

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase 09 --result stop --cycle specs/cycle-NN-<cycle-name> --failure-description specs/cycle-NN-<cycle-name>/test-report/dev-test/failed-validation-NN.md
```

_If the script cannot run, the tail by hand, in the same order:_
> `Commit: <identifier> — <message>`
> *<doc-link:the stop route|self-healing-loops#failed-validation>*
> *Run a `/clear` command, then continue like this:*
> ```
> /as-implement input: @specs/cycle-NN-<cycle-name>/test-report/dev-test/failed-validation-NN.md
> ```
>
> _The command belongs to the proposed phase: code, or a content gap of the plan → `/as-implement` (it opens a drift for the gap of the plan) · in a quick-flow cycle (`spec-plan.md`, `tasks.md` or the code) → `/as-quick-flow` · environment fault → no phase: after the fault is removed, `/as-merge-deploy-test input: @specs/cycle-NN-<cycle-name>` — if the environment cannot be fixed in time, the same command also offers skipping the dev test (with a reason; the cycle is merged without a dev test)._
> **At the end of the answer: a clickable link to the failure description and to `dev-test-report.md`.**

<!-- ANCHOR:zaro-uzenet-create-pr -->
> *"The PR is open: `<PR link>`. The cycle branch is pushed and `cycle-status.md` is updated. The cycle is still open: the PR round closes it — bringing in the main branch, the validation into the `test-report/pr-validate/` folder, and the merge. In isolated SDD `as-merge` does this. In centralized SDD the CI/CD starts it automatically when the PR is opened, without the merge: after the green check you (or the approver of the PR) merge the PR at the provider."*

Then the output of `phase-close.py`, **verbatim**. If its last line is the switch-back question (on the centralized path a suspended cycle waits), wait for the answer — this is the only exception to “verbatim, nothing after”:

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase 09a --result pass --cycle specs/cycle-NN-<cycle-name>
```

_If the script cannot run, the tail by hand, in the same order — ONE according to the `SDD mode` field of `conventions.md`:_

_Isolated SDD (`SDD mode: isolated`):_
> `Commit: <identifier> — <message>`
> *<doc-link:`/as-merge`|skills-and-agents#as-merge>*
> *Before it, run a `/clear` command to empty the context:*
> ```
> /as-merge input: @specs/cycle-NN-<cycle-name>
> ```

_Centralized SDD (`SDD mode: centralized`) — without `/clear` and without a command:_
> `Commit: <identifier> — <message>`
> *<doc-link:the PR round in the central CI|centralized-ci>*
> <ui:pc_09a_centralized>

_For a bugfix cycle, if the `Suspended cycle` field of `bugfix-01/bug-report.md` names a cycle and it is still suspended, instead of the command its continuation:_
> `Commit: <identifier> — <message>`
> *<doc-link:`/as-synchronize-cycle`|skills-and-agents#as-synchronize-cycle>*
> ⚠ *The bugfix cycle is done — the suspended cycle can continue now: `<cycle-NN-name>`, branch `<branch>`; it stopped at: <its first unclosed phase>.*
> <ui:pc_resume_09a_centralized>
> *Before it, run a `/clear` command to empty the context:*
> ```
> /as-synchronize-cycle input: @specs/<cycle-NN-name>
> ```
> *Shall I switch back to the `<branch>` branch now?*

<!-- ANCHOR:zaro-uzenet-merge -->
> *"The validation of the PR round was green (or explicitly skipped, because the local validation was for this same code), its evidence is in the `test-report/pr-validate/` folder, and the cycle has been merged into the main branch — the cycle is closed, and it produced version `<X.Y.Z>` (`VERSION`)."*

Then the output of `phase-close.py`, **verbatim** — the script chooses the next step from the roadmap (for a bugfix cycle, if a suspended cycle waits for it, its continuation). If the last line of the output is the switch-back question, wait for the answer — this is the only exception to “verbatim, nothing after”:

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase 09b --result pass --cycle specs/cycle-NN-<cycle-name>
```

_If the script cannot run, the tail by hand, in the same order — ONE command according to the roadmap:_
> `Commit: <identifier> — <message>`
> <there is a next, open cycle on the roadmap: <doc-link:`/as-write-spec`|skills-and-agents#as-write-spec> | there is none: <doc-link:`/as-add-cycles`|skills-and-agents#as-add-cycles>>
> *Before starting the next cycle, run a `/clear` command:*
> ```
> <a next cycle: /as-write-spec input: @specs/roadmap.md, cycle: cycle-NN-<cycle-name> | none: /as-add-cycles>
> ```

_For a bugfix cycle, if the `Suspended cycle` field of `bugfix-01/bug-report.md` names a cycle and it is still suspended, instead of the command its continuation:_
> `Commit: <identifier> — <message>`
> *<doc-link:`/as-synchronize-cycle`|skills-and-agents#as-synchronize-cycle>*
> ⚠ *The bugfix cycle is done — the suspended cycle can continue now: `<cycle-NN-name>`, branch `<branch>`; it stopped at: <its first unclosed phase>.*
> *Before it, run a `/clear` command to empty the context:*
> ```
> /as-synchronize-cycle input: @specs/<cycle-NN-name>
> ```
> *Shall I switch back to the `<branch>` branch now?*
