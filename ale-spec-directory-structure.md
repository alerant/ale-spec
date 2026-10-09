# Ale-spec — directory structure reference

This document describes **what every folder and file is for** — both in this repository and in a target project after installation. It is the detailed companion of the framework documentation: the landing page [`README.md`](README.md) (Hungarian: [`README-HU.md`](README-HU.md)) and the topic pages under [`docs/en/`](docs/en/README.md) (Hungarian: [`docs/hu/`](docs/hu/README.md)).

There are **two distinct trees** to keep apart:

| Tree | What it is | Who maintains it |
|---|---|---|
| **This repository** (`alespec/`) | The **source of truth** of the framework: the prompts, the shared blocks, the language content and the gate scripts. No project ever runs from here directly. | The framework maintainer, by hand |
| **The target project** | What `install.sh` copies in (platform folders + scripts) **plus** everything the flow produces during work (`specs/`, `docs-generated/`, reports). | The installer + the phases 00–09 |

---

## 1. This repository — the framework source

The framework consists of a single folder, `prompts/`, plus the installer in the root. Everything under `prompts/` exists in **two prompt-language trees** (`-hu` / `-en`) with identical file names and identical structure; the tables below name the `-hu` variant, but every row has an `-en` pair.

### 1.1 The repository root

| Path | What it is for |
|---|---|
| `README.md` | The **landing page** in **English**: what the framework is, what makes it different, the process diagram, the two verification points, the installation quickstart, the command table and the table of contents pointing into `docs/en/`. It states; it does not expand — the details live on the topic pages. Hard limit: **400 lines** (`docs-tree-check.py`, `DG5`). |
| `README-HU.md` | The same landing page in **Hungarian**, with the same section structure. The two files are kept in sync by hand; a structural change belongs in both, and `docs-tree-check.py` measures the heading and diagram parity of the pair. |
| `ale-spec-directory-structure.md` | This file — the detailed folder/file reference. |
| `framework-development.md` | For the **developers of the framework** (Hungarian only): how the framework itself is developed — the development rounds and their two stages (specification, then execution), the mandatory checks before every commit, the machine-readable status of a round and who changes it, the state table `prompts/improvement-status.md`, versions and releases. Not installed into a target project, and outside the scope of `lang-parity-check.py` and `product-text-check.py`. |
| `install.sh` / `install.ps1` | The installer entry points (Linux/macOS and Windows PowerShell). They collect the target folder, the platform, the two languages and the mode of the cycle end interactively, or accept them as flags (`--platform`, `--prompt-lang`, `--project-lang`, `--path`, `--force`, `--sdd-mode`, `--ci-agent`, `--ci-agent-command`, and `--docs-base-url` / `--docs-url-template` for the documentation links of the closing messages), then hand the work to `prompts/scripts/install-helper.py`. With `--sdd-mode centralized` the installer also writes the `.ci/` folder into the project root, with the chosen CI agent **wired in**. |
| `history` | Machine-specific installer memory (`LAST_PROJECT_PATH`, `LAST_PLATFORM`, `LAST_INSTALL`) so that a reinstall can offer the previous target. Excluded by `.gitignore`. |
| `docs/` | The hand-written documentation of the framework, in four folders. `en/` + `hu/` — the **topic pages** the landing page links to: 14 pages per branch with **identical file names** (the content is in the language of the branch), plus a `README.md` page index in each. `assets/` — the illustrations the pages reference (e.g. `worktree-vscode-source-control.png`). `talks/` — presentation material, not part of the documentation tree. Nothing here is generated, and none of it is installed into a target project. The parity of the two language branches and the resolution of every relative link is guarded by `prompts/scripts/docs-tree-check.py` (`DG1`–`DG6`). |
| `prompts/` | Everything the framework consists of — see below. |

### 1.2 `prompts/skills-<lang>/` — the phase skills

A **skill is a recipe**: a static methodology that the **main agent** runs. The folder name carries the **prompt language** (`skills-hu/` ↔ `skills-en/`); the two trees are fully symmetrical, with identical file names and identical structure.

| File | What it is for |
|---|---|
| `00-project-setup.md` | Project setup (can be re-run at any time, e.g. to set up Sonar or the deploy later): it interviews the user about the conventions (tech stack, ports, test tooling, report table, merge strategy, Sonar, the deploy — where the target environment downloads the package from, failure diagnostics, `package-smoke` or a stated exception, an offered trial deploy; the deployment as a cornerstone: the real dev deploy and, separately, the trial deploy — `Deploy files`, `Trial deploy` (`sandbox` · `local cluster` · `none — <reason>` · `not decided yet`), a draft of `.alespec-hooks/sandbox.sh` from the project's deployment set with a trial run) and writes `conventions.md` (and `.alespec-env/`, `.alespec-hooks/sandbox.sh`). Runs once per project, on its own `feature/project-setup` branch. |
| `01-add-cycles.md` | Cycle management: it creates/maintains `specs/roadmap.md`, allocates the next cycle number (by scanning branches, BQ2), creates the cycle folder and the cycle branch. This is where the parallel-worktree offer (PW3) lives. |
| `02-write-spec.md` | Writes `spec.md`: business behaviour, requirements, test specification, Definition of Done with `DoD-NN` identifiers. It filters environment coordinates out of the spec (KX) and hands them on instead of deleting them. |
| `03a-write-code-plan.md` | Writes the **code half** of `plan.md`: the self-contained technical execution plan — environment coordinates (KO1), the target environment (EV1), the planned changes with a purpose (WY1), the configuration lifecycle (KF1; a `Dev deploy` cell naming a source injected at deploy time references a `[P-…]` change of the deployment template or the existing template file — gate `C7`), the schema artifacts and the reverse coverage (SC1). It closes with `analyze-gate-check.py --plan-code-only` and the `Ready for test planning` status. |
| `03b-write-test-plan.md` | Writes the **test half** of the same `plan.md`: the `TS-NN` test scenarios (TS1–TS8, with the `.http` form), the machine-readable run table (TP4/PH1), the E2E infrastructure (TP3), the `package-smoke` row next to a `ready` deploy (`PS1`), the regression impact and the test specification (TI1, the `TA1` data sheets, spec coverage TS7). Its entry gate runs `--plan-code-only` itself; it closes with the full `--plan-only` gate. The longest skill in the framework. |
| `04-write-tasks.md` | Writes `tasks.md`: the checkboxed task list with `[RED]`/`[GREEN]`/`[CHECK]`/`[OPS]` markers, and the plan links (`[P-…]`, PID1). |
| `05-analyze.md` | Cross-phase consistency check and the self-healing loop that follows it. A read-only orchestrator: it runs the mechanical gate, starts four parallel analyses per iteration, puts the findings to the user (only the `Suggested` / `Nice to have` ones — a `Must fix` is fixed without a question), and drives the fixer subagents from the iteration's work list. |
| `06-implement.md` | Implementation: it works through the task list **in a single run** (IM1), ticks the tasks, writes `check-log.md`, and commits per task. Its **Fix mode** section is the delegation target of `implement-fixer`/`review-fixer`. |
| `07-validate.md` | Validation + code review in one loop: fast tests → the static layer (the checks of `conventions.md` + Sonar + the `reviewer`) → heavy tests → the DoD/gates → the `test-reviewer`. The most script-driven phase. The round, step and loop parts are shared blocks (`validate-round` / `validate-steps` / `validate-loop`) that `validate-quick-flow` includes as well; the caller gives only the round folder (`validate/` or `pr-validate/`) and whether the loop may fix. Its entry stops next to a `ready` deploy without a `package-smoke` row or a stated exception (`PS1`). |
| `08-doc-sync.md` | Keeps `docs-generated/` and `specs/test-conventions.md` up to date: plan → mechanical execution → an objective gate. Not a self-healing subagent loop. |
| `09-merge-deploy-test.md` | **The PR-less path (09).** Brings `main` into the cycle branch and bumps the version, then — if `conventions.md` has a deploy section — deploys to the test environment after a confirmation and runs the dev test (`test-report/dev-test/`), and only then merges, with mandatory manual confirmation (RD8). There is no pre-merge test round on this path: the local `07` is the quality gate. When the chain has never run (no `DEPLOY_LAST_SUCCESS` in `.alespec-env/deploy.env`), the confirmation says it is the first run of the deploy chain. A failed dev test first saves the diagnostics (`diagnostics.log`), then rolls back (`run-tests.py --deploy-failure`), then **starts the fix loop**: the validating skill into `test-report/dev-test/` (the first round from the evidence of the failure, a trial deploy on the bumped version, a shared counter; verdict: `pr-round.py verdict --folder dev-test`), after a green loop it deploys and runs the dev test again; only when the loop runs out, on a non-fixable case or an environment error it restores the version and writes a `failed-validation-NN.md`; a green one writes the trace of the deploy (`--deploy-success`). With `PR submission: yes` it stops with an error. |
| `09a-create-pr.md` | **The PR path, step 1 (09a).** Pushes the cycle branch and opens the PR according to the merge strategy of `conventions.md`; the PR description is the `code-review.md` of the last green round. It does not merge, and it does not close the roadmap (the PR round and the merge in `09b` close it). |
| `09b-merge.md` | **Step 2 (09b), the PR round.** Brings in the main branch and bumps the version, runs the validation into `test-report/pr-validate/` (`as-validate`, in a quick-flow cycle `as-validate-quick-flow` — the same skill as on the developer's machine, with the fix loop; skipped with a `skipped.md` if the local PASS is for this same code), runs the gate of the generated documentation if the validation fixed something, asks the provider about mergeability (the approval takes over the role of RD8), and merges. `ci-run-review-merge.sh` carries out the same four steps (`CE11`). |
| `brainstorm.md` | *(Not a phase.)* Exploratory ideation **before** the flow, with a persistent working file in `.as-brainstorm/`. It writes nothing outside that folder (BS1). |
| `report-bug.md` | *(Not a phase.)* Recording an out-of-turn bug and routing it: a `bugfix-XX/` bug report in the running cycle, or a separate `cycle-KK_bugfix-for-MM_<slug>` cycle that suspends the running one (`suspended.md`). |
| `synchronize-cycle.md` | *(Not a phase.)* Resyncing a cycle when the main branch moved ahead or after a bug fix: branch A (suspended cycle) and branch C (main branch ahead, no marker) bring in the fresh main branch and hand over by where the cycle stands (past the analysis → `05`, in planning → the next phase, quick-flow → its continuation); branch B tells which phases to walk again. |
| `quick-flow.md` | *(A separate route.)* The simplified three-phase flow (`spec-plan.md` → `tasks.md` → implementation) for small tasks, in a cycle folder named `specs/cycle-NN_quick-flow_<cycle-name>/` (QF22); the spec and the plan are merged into one artifact, which is what the file name says (QF21). Both artifacts carry a status field, and the shared `path-format` / `dereferencing` / `conventions-change` blocks are inlined into it (`artifact-voice` is not — its size was not worth it). |
| `validate-quick-flow.md` | *(The closing step of the separate route.)* The validation of a quick-flow cycle — the sibling of `07`, built from the same shared blocks (`validate-round` / `validate-steps` / `validate-loop`): the same round, fix loop and stop, without a DoD gate and a test review; the tests come from the project-level table of `conventions.md`, filtered to the validation categories of `spec-plan.md`. Its PASS writes `tasks.md` → `Done`; it runs on the developer's machine (`test-report/validate/`) and in the PR round (`pr-validate/`). |
| `cycle-status.md` | *(Helper command.)* Reports the status of the cycles; it runs `cycle-status.py`. |
| `version.md` | *(Helper command.)* The installed ale-spec version of the running platform (branch, commit, release tag), in one line; it runs `alespec-version.py`. |
| `export-doc.md` | *(Helper command.)* Versioned PDF export from the markdown docs; it runs `export-doc.py`. |
| `manual-test-plan.md` | *(Helper command.)* Assembles the manual test plan (`manual-test-plan.md`) for a human to walk the cycle through. Zero feedback into the flow (MT4). |
| `run-tests.md` | *(Helper command.)* Runs tests **outside a cycle**, per category, from the project-level run table of `conventions.md` (KT1/KT4); it runs `run-tests.py --table-source conventions` and writes into the gitignored `test-runs/` tree. Its result is **never cycle evidence**. |

### 1.3 `prompts/agents-<lang>/` — the specialist agents

An **agent is a specialist executor**: a dedicated system prompt that a skill starts **as a Task tool subagent**, so that the reading it does never lands in the main context.

| File | What it is for | Read-only |
|---|---|---|
| `analyzer.md` | Cross-phase **semantic** consistency diagnosis (categories 1–5) in phase 05, in three parallel rounds with a scope parameter. The only agent on the most expensive model tier. Category 3 also asks whether an error-handling DoD item states the end result of a failing secondary step (cleanup, release) after a successful primary one. | yes |
| `analyzer-exec.md` | **Executability** diagnosis (category 6) from the plan + tasks + the gate's inventory, in parallel with the `analyzer`; 6.i: does the deploy-time configuration of the KF1 table reach the package. | yes |
| `reviewer.md` | Code review on the cycle diff as step 2 of a validation round → `round-NN/code-review.md` with `MF-NN` / `SG-NN` / `NH-NN` identifiers. It marks a spec conflict (`[spec-conflict: DoD-NN]`) when the item comes from following a `DoD-NN` literally or the correct fix would clash with it; the identifier stands only in an item line. | yes |
| `researcher.md` | Codebase and document research (Mode A for 03, Mode B for 00/01/02/06 and the brainstorm). The cheapest tier; its contract is "a summary, never raw file content". | yes |
| `test-reviewer.md` | The test review at the end of the green full round of 07: it measures the tests against `test-conventions.md`, the spec and the plan → `round-NN/test-review.md` with `TMF-NN` / `TSG-NN` / `TNH-NN` identifiers. A test beyond the boundary is a content error (the route of the drift), never a sending back to `02` / `03b`; it marks a spec conflict the same way. For an error-branch test it asks whether the desired end result (the primary result / error kept) is asserted, not just the code named in the `DoD`; a `DoD` whose literal reading turns a success into an error is a `Must fix` with the marking. | yes |
| `test-runner.md` | The mechanical execution of tests/Sonar/E2E in 07 — a factual summary, no PASS/FAIL decision. The fallback when `plan.md` has no machine-readable run table. | no |
| `doc-sync-planner.md` | The read-only planner of phase 08: a per-file tickable plan **plus** the finished replacement texts (a surgical patch). | yes |
| `spec-fixer.md` · `plan-fixer.md` · `tasks-fixer.md` | The fix-mode entry points of the 05 loop for phases 02/03/04. Thin wrappers: the fix-mode section and the phase's quality gate are inlined into them at build time, so they never read a phase skill. | no |
| `implement-fixer.md` | The fix-mode entry point of the validation loop for test/Sonar/DoD failures, working from the round's `validate-task.md`. Its escalation / question goes to the orchestrator, whose classification decides (content → drift, otherwise → stop). Before the report: the fast checks of the project (into the round's `self-check/`) and a fixed list of questions on its own diff (`SELF-CHECK:`); an "inherited" failure only with evidence run on the pre-fix state (`INHERITED:`, a temporary worktree from `scope-before.json`). | no |
| `review-fixer.md` | The fix-mode entry point of the validation loop for review findings, working from the round's `validate-task.md`. Its escalation goes to the orchestrator, whose classification decides (content → drift, otherwise → stop) — it does not direct anything to a design phase. The same self-check and the same rule for an "inherited" failure. | no |

### 1.4 `prompts/shared-<lang>/` — shared text blocks

These are **not** skills or agents: they are blocks that a skill (or an agent prompt) references with a `<!-- INCLUDE:shared/<file> -->` marker, and that the installer **inlines at build time**. This is what makes an installed SKILL complete on its own while the rule lives in exactly one place.

| File | What it defines | Who includes it |
|---|---|---|
| `context-check.md` | The phase-opening context check (is the context fresh, has `/clear` been run), the stop on a suspended cycle, and the stop when the main branch is ahead (`main-ahead-check.py`). | every phase skill |
| `python-cmd.md` | The platform-dependent Python invocation (`python3` / `python` / `py -3`). | every skill that calls a script |
| `git-preflight.md` | The no-VCS gate, the working-tree check, the fresh/clean `main` requirement and resume detection. | `00`, `01` |
| `parallel-cycles.md` | Parallel cycles: the 01–05 design window in a worktree (PW1–PW5) and the gate before 06. | `01`, `06` |
| `input-from-prev.md` | The handover mechanism between phases (IP1) and the item format; an item meant for a later cycle goes into the roadmap at once, by appending only (the target entry's `Input from prev cycle` subsection, or `Input for future cycles`); one item lives in one place. | `01`, `02`, `03`, `04`, `07` |
| `plan-self-contained.md` | The most important rule of phase 03: `plan.md` is self-contained — the consumer table and the self-test. | `03a`, `03b` |
| `dereferencing.md` | The abstraction level of the input is not the abstraction level of the plan — a reference has to be resolved from the source. | `03a`, `03b`, `plan-fixer` |
| `spec-artifact-transfer.md` | KX3: an elaborated spec artifact is lifted over verbatim, without truncation. | `03a`, `03b`, `plan-fixer` |
| `plan-section-ids.md` | PID1: the stable `[P-…]` section identifiers `tasks.md` refers to, and who issues them (03a/03b). | `03a`, `03b` |
| `conventions-change.md` | GC1: when and how a cycle may modify `conventions.md`, and which gate reads which section. | `03` + its quality gate |
| `version-major.md` | The four signals of a `MAJOR` version step — on any of them the phase must ask, with a proposal; an approved `MAJOR` goes into the `Version step` field of `plan.md`. | `02`, `03a` |
| `bugfix-input.md` | The `bugfix-XX/` bug reports as an input — `02` carries the behavior (DoD + a reproducing test case), `03a` the realization; the first reading phase writes the `Incorporated` status. | `02`, `03a` |
| `reopen-on-input.md` | RO1–RO4: a phase whose document is already done reopens it when an open input waits in the cycle (a `Recorded` bug report, an `Open` validation failure description, or the previous document closed again after its own closing), incorporates it, sets the input's status, and closes with the usual confirmation and commit; without an input the phase stops as before. | `02`, `03a`, `03b`, `04`, `06` |
| `drift.md` | DR1–DR7: a change to the approved spec and plan — a mechanical fix on the spot, or a numbered, approved drift (`spec-drift-NN.md`, `plan-drift-NN.md`, the `## drift-NN` section of `tasks.md`), incorporated in place with a `(drift-NN)` marker and a `Changes` log; the start gate of a pending drift (`drift-check.py`). Embedded per anchor. The quick-flow has no drift. DR1's mechanical list also covers a run prerequisite proven during the run (an env variable, a start flag, a port) in the e2e-infrastructure / environment-coordinates section of the plan. | `06`, `07` (both anchors); `02`, `03a`, `03b` (`#drift-rules`); `08`, `09`, `09a` (`#drift-gate`) |
| `commit-no-ask.md` | PC2/PC3: the phase-closing commit without asking (the platform's default rule overridden explicitly), and the working-tree check at the start of a phase. Two single-paragraph anchors, embeddable inline. | every committing skill (`#commit-rule`); the working-tree check of `02`–`09a` and `validate-quick-flow` (`#worktree-check`) |
| `path-format.md` | RP1: a code reference is relative to the repo root, a document link to the file's own directory. | the quality gate of `02`/`03`/`04` |
| `artifact-voice.md` | AV1: skill text must not bleed into `spec.md`/`plan.md`/`tasks.md`. | `02`, `03`, `04` |
| `phase-commit.md` | PC1: the phase-closing commit procedure and the phase boundary (PE1). Step 5 lists the mandatory elements of the closing message in one place — commit → the link to the next step's description → `/clear` → the command — and has `phase-close.py` write them; PE1 points to the same tail. | `02`, `03`, `04`, `05`, `07` |
| `validate-round.md` | The round folder, the round types (full / quick), opening and closing a round (the four forms of the `State`), resuming an interrupted run, the re-validation after an incorporated failure description, and the report (four sections; the row of a skipped category only via `--skip-category`). | `07`, `validate-quick-flow` |
| `validate-steps.md` | The steps of a round: fast tests → the static layer → heavy tests, and how the findings are merged. Step 3/b: the trial deploy (only in a full round of a cycle that affects the deployment: the project hook through `run-tests.py --sandbox`, the exit codes and what to do). | `07`, `validate-quick-flow` |
| `validate-loop.md` | The validation loop: at most three fix attempts on one shared counter, the full confirming round, protection of the tests, the fixer agents, the stop cases and the `failed-validation-NN.md` description, the commits. The classification (VD3b, including the reverse direction: a correct fix clashing with a `DoD-NN`, the `[spec-conflict]` marking, the fixer's escalation) runs BEFORE the stop for exhaustion — a content error becomes a drift even after the three attempts; `06` only for a code-level decision; nothing sends anyone back to a design phase. | `07`, `validate-quick-flow` |
| `write-boundary.md` | WB1–WB3: a planning phase writes nothing outside the cycle folder (the only exception: the own `TMP-NN` roadmap row of `02`), a file-change request during planning goes into the plan, and `write-scope-check.py` runs before the phase-closing commit. Included per anchor. | `02`, `03a`, `03b`, `04`, `spec-fixer`, `plan-fixer`, `tasks-fixer` |
| `subagent-missing.md` | If the platform does not know a subagent's name, that is an installation error: the skill does not write, summarize or define the prompt itself, does not offer the main agent taking over, but stops and asks for a reinstall (the sentence lives in `lang/<lang>/subagent-missing.md`). | every skill that calls a subagent (`00`–`03b`, `05`–`08`, `brainstorm`, `validate-quick-flow`); the quick-flow carries it as one sentence |
| `test-scenario-design.md` | TD0–TD7: the **generating** recipe for test scenarios — the dimension inventory, the observation quartet, countability, the negative control, a calibration sample and a self-check. | `03` + `plan-fixer` |
| `review-checklist.md` | The review criteria of the code review (including the decidable `TB1` question about an empty test body) and the `<status:must_fix>` vs `<status:suggestion>` dividing line. The spec-deviation point covers the reverse direction too (the code follows a `DoD-NN` literally but is wrong → `Must fix` with `[spec-conflict: DoD-NN]`). | the `reviewer` agent **and** the reviewer-fallback block of `07` (RV-FB1) |
| `quality-check-{spec,tasks}.md` · `quality-check-plan-{code,test}.md` | The quality gate of phase 02/03/04, run before the closing. The gate of 03 is **split**: `03a` includes `-code`, `03b` includes `-test`, and the `plan-fixer` includes **both**. | the skill **and** its fixer agent |
| `fix-mode-{spec,plan,tasks,implement}.md` | The Fix-mode section: of phase 02/03/04 (the analyze-loop entry point), and of 06 (`implement` — the validation-loop entry point of `implement-fixer` and `review-fixer`: the fixed-form `FIXED:` report, the classification of the escalation by the orchestrator). | the skill **and** its fixer agent |
| `questions-tasks.md` | The question-register order of phase 04 (`tasks-questions.md`). | `04` + `tasks-fixer` |

### 1.5 `prompts/lang/` — the project-language content

This is the **only** place where the two language axes meet. The **prompt language** decides which `-<lang>` tree is installed; the **project language** decides which slice of this folder is baked in. Both are decided at install time and wired in (no language field remains in the project).

| Path | What it is for |
|---|---|
| `status-keys.json` | The dictionary of the project-language **section names, field names and status values**, with an `hu` and an `en` slice. The `<sec:…>` / `<field:…>` / `<status:…>` tokens of the prompts are resolved from it at build time. **A new section name goes into this JSON first, and only then becomes a token.** |
| `hu/` · `en/` | The project-language blocks: user-facing sentences and artifact templates, in `<!-- ANCHOR:<anchor> -->` sections, referenced from a prompt by `<!-- INCLUDE:lang/<file>.md#<anchor> -->`. Identical file names and identical anchors in both. |
| `<lang>/descriptions.json` | The skill/agent descriptors (the text shown by the slash-command list) — their only source: the source frontmatter carries the `"(descriptions.json)"` marker, and the installer writes the text in its place. |

### 1.6 `prompts/scripts/` — automation and the deterministic gates

The installer copies **every `*.py` and `*.sh`** into the target project's platform scripts folder, except the maintainer tools marked below (`install-helper.py`, `lang-parity-check.py`, `docs-tree-check.py`, `product-text-check.py`, `improvement-status.py`, `acceptance-check.sh`, and the deprecated `init-project.sh`). The point of these scripts is that a machine-decidable question is answered by a script and not by an LLM: it is cheaper, it produces no false alarm, and its result is an exit code rather than an opinion.

| Script | Phase | What it decides / does | Copied into the project |
|---|---|---|---|
| `install-helper.py` | — | The engine of the installer: model + effort assignment, file copying, `INCLUDE` inlining (BD14), token resolution, resolving `<platform-scripts-folder>` (BD15). | **no** |
| `lang-parity-check.py` | — | The parity gate of the two prompt trees: file list, INCLUDE markers, frontmatter, rule IDs, heading structure, code blocks, imperative count, language tokens. `--strict` for closing a PR. | **no** |
| `docs-tree-check.py` | — | The gate of the framework's own `docs/` tree: file-set and section parity between `docs/en` and `docs/hu`, resolution of every relative link and heading anchor, set equality of the page indexes with the actual pages, the **400-line hard limit** of the landing pages plus the ban on the generated `<!-- TOC -->` marker, and mermaid-diagram parity (`DG1`–`DG6`); it also resolves every `<doc:…>` / `<doc-link:…>` documentation token of the prompt source — the page exists in both languages, the anchor in both (a heading anchor or an explicit `<a id="…">`) (`DG7`) —, and checks that every closing / continuation message offering a next step carries one (`DG8`). `--doc-links` lists the tokens (source file:line → page#anchor, resolved in both languages). | **no** |
| `improvement-status.py` | — | Generates `prompts/improvement-status.md`, the state table of the framework's development rounds, from the machine-readable status line of each round's header, the fixed history table `prompts/improvement-history.json` (for the old rounds with a free-text header) and git (start, merge, release tag). `--check` (`exit 1`) fails when the committed table differs from what it would generate now; it warns (without failing) on a stale header. | **no** |
| `lang_keys.py` | — | The shared language-key loader **imported by every gate script**: it resolves the section names, field names and status values from the `lang-keys.json` written next to the scripts by the installer (or, when run inside this repo, from the `hu` slice of `prompts/lang/status-keys.json`). This is why the gates match on the language of the project rather than on hardcoded text. Not a standalone command. | yes |
| `doc_parsers.py` | — (import) | The **shared parser module** of the gates and the runners: the machine-readable run table (an escaped `\|` is one cell for every reader), the split and the lint of its cells (`G1`–`G7`, `S1`), the `${VAR}` references, the `TS-NN` blocks, the `DoD` rows, the drift files and the state of the deploy section (with `Deploy files` and `Trial deploy`; `deploy_affected_by_paths` — the shared file-pattern signal of a cycle that affects the deployment; `sandbox_hook_state` — missing / skeleton / filled). The `DoD` rows (`dod_rows`) are keyed by the `DoD-NN` identifier, independently of the checkbox — a mere change of form is not a content change for `contract-guard.py`. | yes |
| `drift-check.py` | 06, 07, 08, cycle end | The drift state of a cycle: a pending drift (`exit 1` — the phase does not start), an incomplete incorporation (`exit 3`), the next free number (`--next`). | yes |
| `analyze-gate-check.py` | 05 (+ 03/04) | The mechanical gate: plan↔task references, markers, `DoD-NN`, mandatory tables, executed artifacts, plan anchors, artifact voice, the coverage chain, `TS1–TS8`, `TA1` (test artifact data sheet), `WY1` (the purpose of a planned change), `PH1` (run phase), `TP4/b` (the run table follows the framework's column schema — `run-tests.py` reads with fixed column positions), `TT1` (test coverage in tasks.md), `TI1`/`TI2`/`TX1` (the shared `TS-NN`/`TC-NN` test namespace, one test per `[CHECK]`), `T6` (colliding `[CHECK]` outputs), `GA1` (gate stamp), `EV1–EV5`, `EV8`/`EV9`/`EV10` (the `[local]`/`[remote]` scope label on the `TS-NN` header, remote coverage in a non-local cycle, and label ↔ machine table consistency). It also **generates** the two report tables, the `## Inventory` for the analyzer-exec, and the `--emit-slices` slices for the semantic rounds. `D1` also flags a `DoD-NN` row without a checkbox in the `Definition of done` section (it is no longer skipped silently). `C7`: a KF1 `Dev deploy` cell naming a source injected at deploy time needs a `[P-…]` reference or an existing template file (the keywords in `status-keys.json`). | yes |
| `run-tests.py` | 07 | Runs the tests from the machine-readable table of `plan.md`, so the raw test log never enters the LLM context. `--append` adds a run to the existing `results.json` of the round instead of overwriting it (the earliest `started_at` is kept; a different `cycle`/`table_source` → `exit 2`) — this is how the fast and heavy passes of a validation round give one piece of evidence. The retired `post-merge` value of the `Phase` column is ignored with a warning (a row carrying only that value is skipped), so the table of a running project does not break. It stops **before** the run on a wrong path base (`exit 3`) or a wrong test target (`exit 4`), and flags as a suggestion (`EV7`) an env variable set in a non-local category's command whose name does not appear in the test code being run. It recognises the table header structurally, so an English-language table is parsed correctly too. `PS1` (in `--lint`): next to a `ready` deploy a `package-smoke` row or the stated exception. The deploy helpers: `--deploy-state` (also the package registry, the failure diagnostics, the last successful deploy, the `Deploy files`, the `Trial deploy` mode and the state of the hook — next to a `ready` deploy a missing field, and a skeleton hook next to `sandbox` / `local cluster`, is `exit 2`), `--deploy-success <version>` (writes `.alespec-env/deploy.env`), `--deploy-failure <folder>` (diagnostics first, then the rollback). `--sandbox [--version <v>]`: the trial deploy as the last test step of a full round — the project's `.alespec-hooks/sandbox.sh` (`down` → `up` → `smoke` → on a failure `diag` → `down`), `sandbox-log.md` into the round folder, a `sandbox` row appended to `results.json` (a stated skip with its reason; `4` → `ENV`, `exit 4`; a skeleton hook next to `sandbox` / `local cluster` or an unknown hook code → `exit 2`); a `sandbox` row of the machine table is a declaration, the table run does not execute it. | yes |
| `round-log.py` | 07 | Opens/fills/closes the `## Round N` blocks of `validation-report.md` and creates the `round-NN/` folder with a matching number. The block has four sections (`Test steps` → `Findings` → `Fixed items` → `Round verdict`), each with an explaining line; `close` writes the `State` (`new` / `open` — decided from the previous round's table, both open — / `closed` / `not fixing`), `fix --item … --scope-json … --fixer … --verdict` writes the fixed items (checked against the `changed` set of the write-scope gate) and completes the verdict; `open --revalidation` records the re-validation in the header and in the first sentence of the verdict. | yes |
| `failure-counter.py` | 07 | The run log of the loop and its stop: at most three fix attempts on one shared counter (`exit 3`), an item that comes back after two fixes (`exit 4`); `--result STOP` closes a validation that waits for a human. A markdown log (`--header`) keeps the old per-item limits. | yes |
| `failed-validation.py` | 07, `validate-quick-flow`, `09b` / the PR round | The number (`next` — never reused) and the closing (`close` — after the next green run) of the failure descriptions `failed-validation-NN.md` in a validation folder. A description born from the gate of the generated documentation is closed only by the next green run of that gate (`close --ds22`). `list --status incorporated` lists the incorporated descriptions with their cycle-relative path (the entry of the validation recognizes a re-validation with it). | yes |
| `pr-round.py` | `09b`, `ci-run-review-merge.sh`, `ci-run-skill.sh` | The deterministic helper of the PR round: `skip` (may the validation be skipped: the commit of the green local full round already contains the tip of the main branch and there has been no code change since — writes `pr-validate/skipped.md`), `verdict` (the outcome of the validation from the failure counter: PASS · exhausted fix attempts → `exit 1` · a non-fixable halt → `exit 2`), `comment` (the PR comment in the project language: fix attempts, fixed items, changed test files, evidence, and on a halt the continuation), `describe` (the failure description of a halt detected by the CI: a merge conflict, the generated documentation gate), `open-ds22`. `verdict`: a stop with a drift proposal (the suggested phase of the failure description is `drift-NN`) is `NOT-FIXABLE` (a human decision, `exit 2`), never `EXHAUSTED`. | yes |
| `phase-close.py` | the closing message of every phase (`shared/phase-commit.md`, the closing templates), `quick-flow`, `report-bug`, `synchronize-cycle` | The mandatory tail of the closing message, from the state on disk: the commit line → the link to the description of the next step → the `/clear` prompt → the command. It chooses the one command: the `PR submission` field (`08`, `validate-quick-flow`), the next open cycle of the roadmap (`09`, `09b`), the `Suggested phase` of a failure description (a stop), an `Incorporated` failure description after `06` (then `/as-validate input: @…/failed-validation-NN.md` with the explaining sentence), the phase statuses of the cycle (`report-bug`, `synchronize-cycle`); a missing field → `exit 2`. The links come from `phase-close-links.json`, generated by the installer from the resolved `<doc-link:…>` tokens. | yes |
| `main-ahead-check.py` | every skill that inlines `context-check.md` | Is the main branch ahead of the cycle branch: `git fetch` (a network error is only a warning), then `git log HEAD..origin/<main branch>` (without a remote, the local main branch); if so, it prints the fact, the newest commits and the copyable `/as-synchronize-cycle` command, `exit 1` — the skill stops. The exceptions are known by the script from `--skill`: the synchronization itself, the cycle end, `00`/`01`, the helpers outside a cycle (`brainstorm`, `report-bug`, `export-doc`, `run-tests`) and a CI run; `as-cycle-status` only warns. No-VCS → `exit 0`. | yes |
| `static-checks.py` | 07 | Runs the static and security checks listed in `## Static and security checks` of `conventions.md`, verbatim, into the round folder; before the `sonar` row in `local` mode it starts the framework's container and runs the base scan if the key of the cycle is missing (a `remote` server on the local machine that is not running is not started: `exit 4`); an analysis that does not even start is `exit 4`. | yes |
| `dod-check.py` | 07 | Joins the DoD points with the round's JUnit results through the `· _evidence:_` fields (DI1/DI2). A test case has **three** states: a `<skipped>` case is not a `PASS` but `?` — a silently skipped test is not evidence (`SK1`). | yes |
| `contract-guard.py` | 07 | The VD3a contract-integrity gate: protected paths + cheating patterns in the diff. Its 4th check reads the `MF-NN` items of the review from the item lines of the `Must fix` and the "Items of the previous round" sections only (`round_report.review_all_mf_ids`) — a mention in free text is not an item. | yes |
| `write-scope-check.py` | 02–05, quick-flow (+ the fix round of validation) | The write boundary of the planning phases (`WB3`): lists every change outside the cycle folder — the uncommitted working tree and the cycle branch's own non-merge commits since the previous phase-closing commit (found by its `cycle-NN: <tag>` message, so it survives a rebase; commits brought in from the main branch do not count). The only allowed roadmap writes are the own `TMP-NN` row of `02` and the own entry of the quick-flow cycle. A snapshot mode (`--snapshot` / `--compare`) checks the scope of a validation fix round. It never restores anything — the caller asks the user file by file. Exit `0` / `1` / `2`. In validation mode `--compare … --json <file>` also writes the machine list of the changed files (`verdict`, `changed`, `outside`) — `round-log.py fix --scope-json` checks the fixed items against it; `.alespec-env/**` is forbidden for the fixer. The snapshot also records `stash` (`git stash create` — the uncommitted state of the loop, without touching the working tree): the pre-fix state for proving an "inherited" failure. `.alespec-hooks/**` is forbidden for the validation fixer (the project's hook); the deployment set is writable. | yes |
| `secrets_env.py` | 07, `notify.py`, `static-checks.py`, CI entry point | The loader of the project's `.alespec-secrets/` and `.alespec-env/` folders: reads the `NAME=value` lines **as text** (never `source`), exports them into the process environment in the order **env var → `.alespec-secrets/` → `.alespec-env/`** (the already-set env var wins), prints only the name, never the value; a missing folder is not an error. A secret-looking name (`*_TOKEN`, `*_PASSWORD`, `*_KEY`, except `SONAR_PROJECT_KEY`) in `.alespec-env/` gives a warning; the old layout (the framework's old `secrets/` folder without the new one) stops with `exit 2` and the list of manual steps. Imported by `sonar-gate.py`, `notify.py`, `static-checks.py`; the bash twin is `load_secrets` in `ci-run-review-merge.sh`. Not a standalone command. | yes |
| `local-tls.py` | 03b test preparation, the mocks, `as-run-tests` | The local certificates of the HTTPS tests: a local CA and a server certificate for `--hosts` (SAN), into the gitignored `.alespec-tls/<run>/` (`--out`), a new CA per run, the old runs cleaned up; `--negative` also produces the expired, not-yet-valid, wrong-host and foreign-CA cases; `--json` gives the paths; `--reuse <run>` reuses one run. `cryptography`, else `openssl`, else `exit 4`. | yes |
| `secrets-check.py` | before the closing commit of `06`, `07`, the quick-flow, `as-validate-quick-flow`; CI `CE6` | Stops (`exit 1`) if a file under `.alespec-secrets/` other than `README.md` is tracked by git (`git ls-files`), and prints the action (`git rm --cached`); warns (no failure) about a secret-looking name in the tracked `.alespec-env/`, and about a secret-looking literal in the project's `.alespec-hooks/`. A tracked file holding a private key (a PEM `PRIVATE KEY` block, `*.key`, `*.p12`, `*.pfx`) stops with `exit 1`. | yes |
| `sonar_common.py` | `sonar-gate.py`, `static-checks.py`, `roadmap-close.py`, CI `CE-PRE` | The shared rules of the Sonar layer: reading the `Sonar mode` field (`local` · `remote` · `none`, no implicit default; the old settings layout → `exit 2` with the manual steps), the data from `.alespec-env/sonar.env`, the per-cycle key `<project-key>-cycle-NN` in both modes, the reachability check. In `local` mode it manages the framework's own labelled container (`ensure-local` creates or starts it, bound to `127.0.0.1`, without a token; `stop-local` stops it only if this run started it; `init-local` picks a free port; `delete-key` removes the key of a closed cycle) and runs the base scan from the merge base. A small CLI for the entry point too. `check` also warns (no failure) if in `local` mode the scanner command gets a token or the project names its own Sonar report generator. | yes |
| `roadmap-close.py` | `09b`, CI `CE7/b` | Writes `✅` after the heading of the cycle in `specs/roadmap.md` (idempotent); `exit 1` if there is no such heading. In `local` Sonar mode it also deletes the key of the cycle from the framework's server (a failure is only a line). Runs after the merge gate is green and **before** the merge. | yes |
| `sonar-gate.py` | 07 | Reads the Sonar Quality Gate of the cycle key from the Web API (the address from `.alespec-env/`, the token mandatory in `remote` mode); a separate exit code for "failed on a threshold without a blocking finding" (QG1). | yes |
| `validate-gate-check.py` | 07 | The collective gate: statuses, open tasks/DoD ticks, IP1 items, open Must Fix findings, round block ↔ folder match, round coverage (`RUN1`: every `validate`-phase category of the plan's machine table appears in the round's `results.json`; a missing `results.json` means the round was not driven from the table), skip evidence (`SK1`: a `skipped` case that the plan marks as `TC-NN` evidence), and the scope of the REST log (`RL1`: does a `rest-logs/remote/<test>/` log really contain a non-local address — a declared port-forward address is exempt; `RL2`: the label ↔ evidence join — every `[remote]` scenario has a log in the round). The test-review timing guard: a `round-NN/test-review.md` in a quick round or in a round with a failed step is `exit 1`. | yes |
| `test-substance-check.py` | 06/07 | `TB1`: no vacuous body (`assert True`, `pass`, a body without an assertion) in the test files listed in the `TA1` data sheets of the plan; `TB2`: the test selector of a `[CHECK]` command actually exists in the test file. | yes |
| `report-gate-check.py` | 06/07 | The TR3 gate: are the reports required by `conventions.md` present in the phase folder; plus the report-phase query (`--phases`, TR6) and the `test-report/` layout guard (TR5/c). Next to a `sandbox` row that ran or failed: `sandbox-log.md`, and on a failure a non-empty `sandbox/diag/`. | yes |
| `ds22-gate-check.py` | 08 | The DS22 Layer 1 core gate: no discontinued/renamed identifier in the docs, folder-index set equality, coverage-marker bump. | yes |
| `tc8-gate-check.py` | 08 | The TC8 gate on `specs/test-conventions.md`: path existence, dangling reference, secret check, `Last run` marker. Returns `0` with "skipped" if the file does not exist. | yes |
| `manual-test-gate-check.py` | — | The gate of `as-manual-test-plan` (MG1–MG10): header status, mandatory sections, test group completeness, bidirectional DoD coverage, `curl` ↔ ```http symmetry, `TG-NN` identifiers. | yes |
| `worktree-setup.py` | — | PW4: copies the missing agentic tool folders into a worktree opened for a parallel cycle. It never overwrites an existing file and never copies a git-tracked one. | yes |
| `cycle-status.py` | — / every phase | The runner of the `as-cycle-status` skill (interactive TUI or direct output), **and the generator of `cycle-status.md`** (`--write`): it renders from the evidence what has run and what is left, reading the `## Review and merge` section of `conventions.md` for whether the project submits PRs (then it also shows the PR round from `test-report/pr-validate/`). The file is a rendering, never a source — no gate reads it —, and the shared phase-closing commit procedure regenerates it. The same `--write` call also writes the cycle's `ale-spec.version` (the version line of the last closed phase, only when it differs from the previous line — via `alespec-version.py`). | yes |
| `alespec-version.py` | `as-version`, `cycle-status.py --write`, 08, the quick-flow, `as-validate-quick-flow` | Reads the `alespec-install.json` of **its own platform** (one level above its scripts folder; it does not look at the other platforms) and prints one line: the source (release tag only from a tagged commit of `main` / `master`, otherwise branch @ commit), the date, the platform, the two languages, and an uncommitted source. `--json`: the raw data. `--stamp <cycle> --phase <phase>`: appends `<phase>: <the line>` to the cycle's `ale-spec.version` when the version (branch, commit, `dirty`, platform) differs from the last line. A missing file: `exit 2` (with `--stamp`: the line `unknown version`, `exit 0`). | yes |
| `version-bump.py` | 09 / 09b / CI `CE4/b`; `cycle-status.py` (`--dry-run`) | The bump of the product version: reads the `VERSION` of the **main branch** (never the working tree — a re-run never bumps twice), the step type from the `Version step: major` field of `plan.md`/`spec-plan.md` or the `bugfix-for-NN` tag of the cycle name, writes `VERSION`, runs the `Version sync command`, restores on a failed sync, and writes the `version-bump.json` trace into the cycle folder. `--dry-run` · `--restore` · `--no-vcs`. Exit `0` / `1` sync failed, restored / `2` usage error. |
| `notify.py` | 09 / 09b, `ci-run-review-merge.sh` | The standardized notification (CS6) — on every halt, with the path of the failure description, and in the PR round also after a fix that closed green: `--channel slack\|teams\|command\|none`. **The secret lives in an environment variable and the script reads it itself** — never as a command-line argument, because the text of the command ends up in the transcript, in `check-log.md` and in the CI log. A missing env var is a speaking error (`exit 2`): a silent notifier is worse than none. | yes |
| `export-doc.py` | — | The runner of the `as-export-doc` skill: pandoc + `mermaid-filter` + xelatex → a versioned PDF. | yes |

### 1.6.a `prompts/ci/` — the CI entry points of the centralized path

A **separate file class** (`CE13`), and deliberately not part of the `prompts/scripts/` sweep. These scripts are called by the **pipeline**, from a fixed place — and a pipeline file cannot know a platform-dependent path (`.claude/` · `.cursor/` · `.agents/` · `.codex/` · `.github/`). Their content is **agent-specific** rather than platform-specific: the command of the CI agent chosen at install time is **wired into them**, so there is nothing to resolve at run time.

They are installed into the **`.ci/` folder in the project root**, and only with `--sdd-mode centralized` — in an isolated project the folder is not created at all, and that absence is information: `00-project-setup` cross-checks it against the `SDD mode` field of `conventions.md`.

| Path | What it is for | Installed |
|---|---|---|
| `ci-run-skill.sh` | The adapter of the centralized path: `.ci/ci-run-skill.sh <skill> [<cycle-path>] [--folder <folder>] [--no-fix]` → `exit 0` green / `1` failure / `2` a human decision is needed. One script, four agent branches (Claude Code · Cursor · Copilot) + a `command` escape hatch, **wired in by the installer** (together with the prompt language, in which the two caller parameters of the validation are written: `--folder pr-validate` → `round-folder: pr-validate`, `--no-fix` → `may-fix: no`). `as-validate` picks the validating skill by the cycle type (`plan.md` → `as-validate`, `spec-plan.md` → `as-validate-quick-flow`). **The verdict comes from the deterministic gates, not from the agent** (measured: `cursor-agent` exits with `0` even after an authentication failure): for the validation `pr-round.py verdict` and `validate-gate-check.py --folder <folder> --require-review`. Without a cycle path it **resolves the cycle from the PR diff** (`--resolve-cycle`, `origin/<base>...HEAD` → exactly one `specs/cycle-*/` folder, otherwise `exit 2`; one PR = one cycle). It finds the platform scripts folder itself, by probing the five known locations (`AS_SCRIPTS_DIR` remains as an override). **🔴 Antigravity is not wired in as a CI agent** — the 2026-09-22 "no headless mode" measurement concerned the IDE binary (`antigravity chat`); the headless mode of the `agy` CLI (`agy -p`) is not handled by this adapter yet, so on a CI the `command` branch is the honest answer, and the installer rejects `antigravity` outright. `--selftest` is run by `00-project-setup` so that an obsolete switch surfaces when the project starts, not on a live PR. | → `<project>/.ci/` |
| `ci-run-review-merge.sh` | The **single entry point of the PR round** (the step codes are in a table in its header): `.ci/ci-run-review-merge.sh [--cycle <path>] [--dry-run] [--local]` → `exit 0` merged or waiting for approval / `1` failure (the fix attempts ran out, or a fork PR failed without fixes) / `2` a human decision is needed (a non-fixable case). It takes over the pipeline's checkout (`CE1`), checks the installation (`CE2`) and every prerequisite before the expensive step (`CE-PRE`: env vars by NAME, a push dry-run, a notification dry-run, the static checks list), merges the main branch in (`CE4`, never a rebase) and bumps the version (`CE4/b`), then the validation (`CE5`): skipped if the local PASS is for this same code (`pr-round.py skip` → `pr-validate/skipped.md`), otherwise `ci-run-skill.sh as-validate --folder pr-validate` under `AS_VALIDATE_TIMEOUT` and the write-scope gate, and after a fix the gate of the generated documentation; then it pushes the evidence (`CE6`), puts up the status check (`CE7`) and asks the provider whether the PR can be merged (`CE8`). After a fix a PR comment and a notification go out even on green. Any halt: restore the bump → evidence commit + push → red status → PR comment with the continuation → notification (`CE-FAIL`). Re-runnable: a green status on the head SHA jumps straight to `CE8` (`CE9`). A PR from a fork: validation without fixes, no push, no comment, no merge. `--local`: the same round from the developer's machine, with the local `gh` / `claude` logins instead of the tokens, guarded by a clean working tree and a fully pushed branch. **Merging is implemented for GitHub; Azure DevOps stops at `CE8` with `exit 2`**. | → `<project>/.ci/` |
| `ci-status.sh` | The **machine status check** `alespec/review-and-test-runner`: `.ci/ci-status.sh <success\|failure\|pending> [--url] [--sha] [--only-if-missing]` · `--query`. GitHub Commit Status API through `gh`; Azure DevOps PR Status API with the PR `{id}` (**under development**, not run against a real organisation). A **separate script** so that the pipeline's `always()` branch can put up the red status even when the main script died; `--only-if-missing` never overwrites a final status already in place. By default it writes onto the **remote tip** of the source branch, not the local `HEAD`. | → `<project>/.ci/` |

`prompts/ci/pipelines/` holds **examples** only, which the installer does not copy: `github-pr-round.example.yml` (the PR round on GitHub Actions — the narrowest token rights, a fork PR without the fix loop, the job time limit sized as one full validation round × 4 plus a reserve) and `github-test-management.example.yml` (a test-management upload after the merge, outside the framework). The CI team of the project copies them out and edits them as its own.

> **`.ci/` is owned by the framework.** A reinstall **overwrites** it, so the CI team of the project must not edit it. What belongs to the project — secrets, runner pool, organisational rules — lives in the **pipeline file** (`.github/workflows/`, `azure-pipelines.yml`), which the installer **does not create and never overwrites**. The name is dot-prefixed on purpose: every tool folder of the framework is (`.claude` · `.agents` · `.codex` · `.cursor` · `.github` · `.gemini`), the `AGENT_PATHS` list of `worktree-setup.py` handles exactly that set, and the name itself says that this is not project source but an installed tool — so the project may gitignore it.

> **The `README.md` of every `.alespec-*` folder belongs to the framework:** the installer rewrites it on every run from `prompts/lang/<lang>/<name>-readme.md` (`env`, `secrets`, `hooks`, `tls`, `issues`), its first line says it is generated, and the installer prints "refreshed" when the content changed; the other files of the folders are never touched.
>
> **`.alespec-hooks/` is owned by the project** — the opposite rule. The installer (in **both** modes) creates the folder and the skeleton of `sandbox.sh` from `prompts/hooks/<lang>/sandbox.sh` **only if it is missing**, and never overwrites or deletes an existing file (only the folder's `README.md` belongs to the framework). The hook is the project's trial deploy (`up` · `smoke` · `diag` · `down`): the full validation round calls it locally, in the PR round and in the fix loop of the PR-less cycle end. Its contract and two filled-in examples: the deploy section of the conventions page of the documentation.

### 1.7 The remaining files under `prompts/`

| Path | What it is for |
|---|---|
| `improvement-status.md` | The **generated** state table of the framework's development rounds (status, branch, start, merge, release, note) — written by `scripts/improvement-status.py`, never edited by hand. Repository maintenance, not installed. |
| `improvement-history.json` | The fixed history table behind it: the status of the old rounds whose header is free text. It does not grow — a new round always starts with a machine-readable header, which overrides its row here. Repository maintenance, not installed. |
| `hooks/<lang>/sandbox.sh` | The **skeleton** of the project's trial deploy hook, per project language (the header carries the contract: the four subcommands, the env inputs, the exit codes `0` / `1` / `3` / `4`, the marker line that tells the framework it is still a skeleton). The installer copies it to `.alespec-hooks/sandbox.sh` only if that file is missing. |
| `models.json` | The model + effort configuration per platform: the three tiers (`deep_reasoning_agent` / `default` / `research_agent`) as `{model, effort}`, plus the agents that differ from the default as rows named after themselves. The installer bakes the values into the agent files. |

---

## 2. A target project after installation

Nothing from this repository runs in place. `install.sh` writes the prompts, the agents and the scripts into the target project in the native format of the chosen platform, and the framework then creates the rest **while you work**.

### 2.1 What the installer writes in

The installer writes **nothing into the project root** except the root files that are the tools' own conventions (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.mcp.json`) — and, with `--sdd-mode centralized`, the **`.ci/` folder** with the CI entry points (`CE13`; see 1.6.a). In an isolated project `.ci/` is not created.

| Platform | Skills | Subagents | Scripts |
|---|---|---|---|
| Claude Code | `.claude/skills/as-<name>/SKILL.md` | `.claude/agents/<name>.md` (frontmatter `model` + `effort`) | `.claude/scripts/` |
| Cursor (Agent CLI) | `.cursor/skills/as-<name>/SKILL.md` | `.cursor/agents/<name>.md` (`model: <id>[effort=…]`, `readonly`) | `.cursor/scripts/` |
| Antigravity (`agy` 1.2.11+) | `.agents/skills/<name>/SKILL.md` | `.agents/agents/<name>/agent.md` (frontmatter `model` = **tier**, `tools` = Antigravity tool names, built from the `agents-<lang>/<name>.md` source) | `.agents/scripts/` |
| Antigravity — legacy (deprecated, `antigravity-legacy`) | `.agents/skills/<name>/SKILL.md` | `.agents/agents/<name>/agent.json` (`model` = **tier**; a CLI from `agy` 1.2.11 on does not load it) | `.agents/scripts/` |
| Codex CLI | `.agents/skills/as-<name>/SKILL.md` | `.codex/agents/<name>.toml` (`model`, `model_reasoning_effort`, `sandbox_mode`) | `.codex/scripts/` |
| GitHub Copilot | `.github/skills/as-<name>/SKILL.md` (the body is loaded when the skill is invoked) | `.github/agents/<name>.agent.md` | `.github/scripts/` |

> ⚠️ **Codex and Antigravity share `.agents/skills/`**, so in practice only one of the two can be installed into a given project. The installer warns about this and asks before continuing.

In the platform folder, next to the scripts folder, the installer writes **`alespec-install.json`** — which ale-spec state was installed (source branch, commit, `dirty`, release tag, time, platform, languages, the base of the documentation link); one file per platform, overwritten at every installation, read by `alespec-version.py` (`/as-version`).

Next to the scripts the installer also places **`lang-keys.json`** — the slice of `status-keys.json` for the chosen project language. This is what makes the gate scripts search for and write the section titles, field names and status values in the language of the project.

### 2.2 What the framework creates while you work

```
<target project>/
├── conventions.md
├── VERSION
├── .alespec-secrets/
│   ├── README.md
│   └── local.env
├── .alespec-env/
│   ├── README.md
│   ├── sonar.env
│   └── deploy.env
├── .alespec-hooks/
│   ├── README.md
│   └── sandbox.sh
├── .alespec-tls/
│   ├── README.md
│   └── <run>/   (ca.pem, server.pem, keys, negative/ — gitignored)
├── specs/
│   ├── roadmap.md
│   ├── test-conventions.md
│   └── cycle-NN-<cycle-name>/
├── docs-generated/
│   ├── README.md
│   ├── system-overview.md
│   ├── architecture.md
│   ├── CHANGELOG.md
│   ├── design-drift.md
│   ├── test-description.md
│   └── <component>/README.md
├── test-runs/
├── export/
└── .as-brainstorm/
    └── brainstorm-NN-<slug>.md
```

| Path | What it is for | Who owns it |
|---|---|---|
| `conventions.md` | The project-specific technical agreements in one place: tech stack, ports, project references, test conventions, the **test reporting table** (TR3 — this is what the report gate reads), the report phases (TR6), the merge strategy, the Sonar settings, the git/branching conventions. Several deterministic gates read from here, so if a cycle changes something the gate looks for here, **updating it is part of that cycle** (GC1). | `00`, and a cycle under GC1 |
| `VERSION` | The version of the **product**: one line of semver. Created by `00` (it asks for the initial value), bumped on the merge branch of the cycle end, after bringing in the main branch, by `version-bump.py` — `MINOR` for a normal cycle, `PATCH` for a bugfix cycle, `MAJOR` on an approved `Version step: major`. A native version file (`pom.xml`, `package.json`) is only touched by the project's `Version sync command`. Committed. | `00`, the merge branch (`09` / `09c` / CI `CE4/b`) |
| `.alespec-secrets/` | The secrets needed for **local** runs: files of `NAME=value` lines (e.g. `local.env`) plus a `README.md` that names the variables (names only, never a value). The installer creates the folder and the README and writes `.alespec-secrets/*` + `!.alespec-secrets/README.md` into the project's `.gitignore`; on Claude Code it also adds a `permissions.deny` rule for `.alespec-secrets/**`, so the agent cannot read it (on other platforms the README tells the developer to configure that by hand). The scripts load it through `secrets_env.py`. | installer (`00` references it) |
| `.alespec-env/` | The framework's **non-secret**, machine-read settings, `NAME=value` lines: `sonar.env` (`SONAR_MODE`, `SONAR_HOST`, `SONAR_PORT`, `SONAR_SCHEME`, `SONAR_PROJECT_KEY`; in `local` mode the container and volume name) and `deploy.env` (`DEPLOY_LAST_SUCCESS=<date> <version>`, the trace of the last successful deploy). **Tracked.** Loaded by the same `secrets_env.py`, after `.alespec-secrets/` (the env var wins over both). Never a credential: a secret-looking name gives a warning. The validation fixer may not write it (`write-scope-check.py`). | `00` (`sonar.env`), `00` trial deploy and `09` (`deploy.env`) |
| `.alespec-hooks/` | The **project's** hooks, called by the framework: `sandbox.sh` — the trial deploy (`up` · `smoke` · `diag` · `down`, exit `0` / `1` / `3` not filled in / `4` environment error). The installer creates the skeleton only if it is missing and never overwrites it; `00` drafts its content from the project's own deployment set (`Trial deploy: sandbox` / `local cluster`). **Tracked.** No secret in it: it reads `.alespec-secrets/` (`secrets-check.py` warns about a secret-looking literal). The validation fixer may not write it. | the project (`00` drafts it) |
| `.alespec-tls/` | The **local** certificates of the HTTPS tests: `local-tls.py` generates a local CA and server certificates (and the negative cases) per run into `<run>/`. **Gitignored** except the `README.md` (`.alespec-tls/*` + `!.alespec-tls/README.md`, written by the installer). | `local-tls.py` |
| `specs/roadmap.md` | The cycle list with dependencies and test criteria; a cycle is closed here **before the merge** (`09b`: after the green merge gate, on the cycle's branch), so the closing is part of the PR. | `01`, `09` |
| `specs/test-conventions.md` | What has to be tested in **every** cycle, per component, as-built — with a mandatory coordinate block (TC13) and the recipe register. **Nothing runs from it automatically** (TC1/a): a recipe only executes if 02/03 has consciously lifted it into the cycle's spec/plan. | `08` |
| `docs-generated/` | The generated, as-built documentation. It is the deliverable — it must be committed and must not go into `.gitignore`. Every file carries a header block (DS17) with `Covered` / `Last updated` / `Generator/scope`. | `08` |
| `test-runs/` | The result tree of the **out-of-cycle** test runs: `test-runs/<category>/<UTC-timestamp>/<env>/`, with `results.json` in the root of each run and a `latest.json` per category in the root of the tree. Machine-dependent and regenerable → it belongs in `.gitignore`. **It is never cycle evidence**: `dod-check.py` and `report-gate-check.py` reject a path under it with `exit 2`. | `as-run-tests` |
| `export/` | Versioned PDF exports (`<name>-v<N>.pdf`). Binary, it grows per cycle and can be regenerated at any time → it belongs in `.gitignore`. | `as-export-doc` |
| `.as-brainstorm/` | The persistent working files of the ideation sessions. Raw thinking, not a deliverable → gitignored; what is worth keeping is distilled into the cycle's `cycle-design-input.md`. | `as-brainstorm` |

**Inside `docs-generated/`** — every file carries a header block (DS17) with `Covered` / `Last updated` / `Generator/scope`, and all of them are owned by `08-doc-sync`:

| File | What it is for |
|---|---|
| `README.md` | The folder's index/manifest — one line per file. A new generated file must be added, and a stale entry removed (set equality with the actual content, DS21). |
| `system-overview.md` | The as-built description of behaviour at onboarding/stakeholder altitude: capabilities/flows, consolidated sequences, the state model. `02-write-spec` reads it back as the current-truth starting point (DS5). |
| `architecture.md` | How the system is built and how it runs — components, build, deployment, ops. Its exclusive owner is 08 (the architecture-writing task of 06 has been retired, DS4). |
| `CHANGELOG.md` | A detailed, incremental, per-cycle change log of what changed in the behaviour/documentation of the system. |
| `design-drift.md` | The deviations of the implemented system from the HLD/LLD intent (DS20). A resolved deviation is not deleted, it moves to the "Closed deviations" section. |
| `test-description.md` | The **test inventory** (LD1–LD8): the `TL-NNN` items per category — environment (`local`/`remote`), goal, steps with a concrete command, expected result, run command, recipe reference, last run, source cycle. It answers *which tests exist and what they prove*; `specs/test-conventions.md` answers *how I run them* (field-level ownership — the two never carry the same field, and the `R-NN` ↔ `TL-NNN` reference is two-way). The `TL-NNN` is never reused, and a retired item stays in the file with a `Retired` marking. Its completeness is a **hard gate** (`test-inventory-check.py`, LD5), measured against the test files discovered from the globs of `conventions.md`. |
| `<component>/README.md` | The component READMEs. An **existing** component's README is owned by 08; only a **new** component's first README may be written by 06. |
| _(project-specific extra docs)_ | Any further generated doc. The skill does not hardcode them: the folder walk finds them and the header scope decides whether a cycle affects them. |

### 2.3 One cycle folder — `specs/cycle-NN-<cycle-name>/`

```
specs/cycle-NN-<cycle-name>/
├── cycle-design-input.md
├── spec.md
├── spec-questions.md
├── plan.md
├── plan-questions.md
├── tasks.md
├── tasks-questions.md
├── spec-input-from-prev.md
├── plan-input-from-prev.md
├── tasks-input-from-prev.md
├── validate-input-from-prev.md
├── analyze/
│   ├── analyze-report.md
│   ├── iter-01/
│   │   ├── analyze-task.md
│   │   └── gate-findings.md
│   └── slices/
├── imp-decision.md
├── doc-sync-plan.md
├── doc-sync-questions.md
├── manual-test-plan.md
├── cycle-status.md
├── ale-spec.version
├── version-bump.json
├── suspended.md
├── bugfix-XX/
│   └── bug-report.md
└── test-report/
    ├── implement/
    │   └── check-log.md
    ├── validate/
    │   ├── validation-report.md
    │   ├── failure-counter.json
    │   ├── failed-validation-01.md
    │   ├── round-01/
    │   │   ├── code-review.md
    │   │   ├── test-review.md
    │   │   ├── validate-task.md
    │   │   └── results.json
    │   └── round-02/
    ├── pr-validate/
    │   ├── skipped.md
    │   └── round-01/
    └── dev-test/
        ├── results.json
        ├── deploy-log.md
        └── diagnostics.log
```

| File / folder | Phase | What it is for |
|---|---|---|
| `cycle-design-input.md` | created by `01`, **filled in by the user**, consumed by `02`+`03` | The user's own free-form cycle specification (expectations, an outline, examples). Filling it in is optional; no phase ever rewrites it. `02` processes its behavioural part, `03` lifts its technical part into the plan. |
| `spec.md` | `02` | Business behaviour, requirements, mock strategy, test specification, and the Definition of Done with stable `DoD-NN` identifiers and `· _evidence:_` fields (DI1/DI2). |
| `spec-plan.md` | `quick-flow` | **Only on the simplified route:** the merged spec + technical outline of the cycle, in place of the `spec.md` + `plan.md` pair (QF21), in a folder named `cycle-NN_quick-flow_<cycle-name>` (QF22). A cycle started before the rename keeps its `spec.md` and its folder name; the gates accept both. |
| `plan.md` | `03` | The **self-contained** technical execution plan: affected components, planned changes, the mandatory `## Environment coordinates` (KO1), the machine-readable run table (TP4), the `TS-NN` test scenarios (TS1–TS8, with the `.http` form), the test artifact data sheets (TA1), the purpose of every planned change (WY1) and the target environment (EV1). The only source the `test-runner` reads. |
| `tasks.md` | `04` | The checkboxed task list with `[RED]`/`[GREEN]`/`[CHECK]`/`[OPS]` markers and the plan links (`[P-…]`, PID1). While a validation loop runs it carries the `[validate-loop]` marker on its status; the fix work list lives in the round folder, not here. |
| `spec-questions.md` · `plan-questions.md` · `tasks-questions.md` | `02` · `03` · `04` | The open questions of the given phase. A phase can only be closed with no `- [ ]` left; a closed question stays as `[x]` with the decision. |
| `*-input-from-prev.md` (4 files) | written upstream, consumed downstream | The handover between phases (IP1): information that is valuable but does not belong in the current phase. `spec-` (01→02), `plan-` (01,02→03), `tasks-` (02,03→04), `validate-` (03,04→07). Created only if there is something to hand over — `spec-input-from-prev.md` too (it is no exception). An item that comes from an earlier cycle is not copied here: it lives only in the roadmap entry's `Input from prev cycle` subsection. |
| `analyze/analyze-report.md` | `05` | The PASS/FAIL consistency report: the six categories, the two coverage tables generated by the gate, the executability inventory and the Loop log. |
| `analyze/iter-NN/analyze-task.md` | `05` | The work list of one iteration: the `Must fix` items and those whose fix the user asked for — the fixer subagents work exclusively from its open items. Next to it `gate-findings.md`, the log of the mechanical gate. |
| `analyze/slices/` | `05` | The input slices cut out by the gate for the three semantic analyses. A working file; gitignored. |
| `imp-decision.md` | `06` | The implementation decision log: non-obvious solutions and the stops after the 3-attempt rule. |
| `doc-sync-plan.md` | `08` | The `doc-sync-planner`'s per-file tickable plan plus the finished replacement texts. The anchor of the execution and of resuming after an interruption. |
| `doc-sync-questions.md` | `08` | The decision points and gate failures of the doc-sync (`Knn`). |
| `manual-test-plan.md` | *(not a phase)* | The manual test plan produced by `as-manual-test-plan`: startup, test data, `TG-NN` manual test groups, bidirectional DoD coverage. Zero feedback into the flow. |
| `test-report/validate/validation-report.md` | `07`, `validate-quick-flow` | The report of the validation on the developer's machine: one `## Round N` block per round (written by `round-log.py`) in four sections — "Test steps", "Findings" (the `State` column: `new` · `open` · `closed` · `not fixing`), "Fixed items" (what changed, in which file, checked against the changed files) and "Round verdict" (after a fix with the verdict of the two gates), each with an explaining line — and a summary; in a re-validation the header names the incorporated failure description. A round is a **full round** (every test, the full review, the DoD gate) or a **quick round** (the check after a fix); only a full round can give `PASS`. After a `/clear` this is the place the validation can be reconstructed from. Beside it `failure-counter.json`: the counter of the fix attempts (three at most, one shared counter; written by `failure-counter.py`). |
| `test-report/validate/round-NN/code-review.md` | `07` | The `reviewer`'s findings of the round: `MF-NN` Must fix (blocking) · `SG-NN` Suggested · `NH-NN` Nice to have, with no tick or state on the items — their fate is in the findings table of the report. Next to it `test-review.md` (the `test-reviewer`, `TMF-NN`; full round only) and, after a failed round, `validate-task.md` — the work list of the fix. |
| `test-report/pr-validate/` | `09b` / the PR round | The validation of the PR round: the same set as `validate/` (the report, the counter, `round-NN/` per round, `failed-validation-NN.md` on a halt), its own numbering — the same skill, only another folder. On a skip only `skipped.md` (which local round, which commit, the SHA of the main branch) — the merge gate then reads the last round of `validate/`. |
| `test-report/dev-test/` | `as-merge-deploy-test` | The dev test of the PR-less cycle end: `results.json`, the reports, `deploy.log` and `deploy-log.md` (what was deployed, where, with which tag, the health-check result); on a failure `diagnostics.log` (saved before the rollback) and `rollback.log`. Only with a deploy section in `conventions.md`. |
| `test-report/<folder>/failed-validation-NN.md` | validating skill · `as-merge-deploy-test` | The description of a validation or dev test that waits for a human: what failed, why the loop stopped, the suggested phase and the copyable continuation command. Status `Open` → `Incorporated` → `Closed`; numbered per folder, never reused. |
| `test-report/implement/check-log.md` | `06` | The append-only log of the `[CHECK]` runs: time, task, attempt, the command actually issued and the counts — including the failed attempts. |
| `test-report/implement/` | `06` | An official phase folder (TR6). Beyond `check-log.md` it holds the full report set of the closing state as well, if `conventions.md` lists `implement` among the report phases. |
| `test-report/validate/round-NN/` | `07` | One folder per validation round with every artifact of that round: the test reports (per the report table), `sonar-report.md`/`.html`, `results.json`, the static checks' output, the review files and the work list (see above). Its number matches the `## Round N`; earlier rounds are never overwritten. |
| `test-report/post-merge/` · `test-report/ci-code-review.md` | legacy | The pre-merge round and the PR review of old cycles; a new cycle does not produce them. |
| `cycle-status.md` | generated, every phase | What has run, what is left, and an overall status — written by `cycle-status.py --write`, regenerated at every phase-closing commit and committed. A **rendering, never a source**: no gate reads it, and it must not be edited by hand. |
| `ale-spec.version` | generated, phase closings | Which ale-spec version the cycle was made with: `<phase>: <the line of /as-version>`; a new line only when the version differs from the last one — written by `cycle-status.py --write` and `alespec-version.py --stamp`, committed with the phase. |
| `version-bump.json` | 09 / 09b / CI `CE4/b` | The trace of the version bump (`from` · `to` · `step` · `changed`): `--restore` works from it, and in a no-VCS project it guards against a double bump. |
| `bugfix-XX/bug-report.md` | `as-report-bug` → `02` / `03a` | A bug report with a status field (`Recorded` → `Incorporated (cycle-NN, <phase>)`); an input of the planning phases, and in a separate bugfix cycle (`bugfix-01/`) the pointer back to the suspended cycle. |
| `suspended.md` | `as-report-bug` / `as-synchronize-cycle` | The suspension marker: while it stands, the phase skills stop and point to `/as-synchronize-cycle`. |
| `later-cycles-input.md` | `02` / `03a` / `03b` / `04` → `01` | Items that came up in planning but belong to a later cycle (the item, which cycle, why). The planning phases do not write the roadmap; `01-add-cycles` collects the open items of every cycle folder when it maintains the roadmap, offers them, and marks the incorporated ones. Created only when there is something to hand over. |

**Three things worth knowing about this folder:**

1. **The folder name never carries a branch prefix.** The branch may be `feature/cycle-07-oidc-login` (or something the naming strategy of `conventions.md` prescribes), but the folder is always plain `cycle-NN-<name>`.
2. **The `test-report/` top level is a closed list** (TR5/c): `implement/`, `validate/`, `pr-validate/`, `dev-test/` (and the legacy `validation-report.md`, `code-review.md`, `ci-code-review.md`, `post-merge/`, `review/`). Anything else there is a **path defect** (a wrong base pasted into a parameter expecting a different one), to be deleted — the cleanup prohibition covers only the `round-NN/` folders, whose evidence is never overwritten or deleted.
3. **The question files are never pruned.** A closed question stays as `[x]` with the decision next to it; the same applies to the `*-input-from-prev.md` items (`→ incorporated: …` / `→ rejected: …`).

---

## 3. What to commit and what to ignore

| Path | Commit? | Why |
|---|---|---|
| `specs/**` (spec, plan, tasks, questions, reports) | **yes** | The design documents and the evidence are the deliverable; after a `/clear` this is the only place the work can be reconstructed from. |
| `.alespec-secrets/*` (except `.alespec-secrets/README.md`) | **never** | The secrets of local runs. The installer gitignores them; `secrets-check.py` stops the closing commit of the code phases if one is tracked anyway. |
| `.alespec-env/**` | **yes** | The framework's non-secret machine settings (the Sonar data, the trace of the last successful deploy) — every developer and the CI must see the same values. |
| `.alespec-hooks/**` | **yes** | The project's own hooks (the trial deploy) — the CI of the PR round runs the same file. |
| `.alespec-tls/*` (except `.alespec-tls/README.md`) | **never** | Locally generated CAs, certificates and keys; `secrets-check.py` stops a tracked private key anywhere in the repo. |
| `specs/cycle-*/analyze/slices/` | no | Generated input slices; the folder hides itself with a `.gitignore`. |
| `docs-generated/**` | **yes** | The living documentation is a deliverable. |
| `test-runs/**` | no | The results of the out-of-cycle, convenience runs: machine-dependent, regenerable, and never cycle evidence — in version control they are only noise. |
| `export/**` | no | Binary, regenerable from the version-controlled markdown. |
| `.as-brainstorm/**` | no | Raw thinking; the distillate goes into `cycle-design-input.md`, and that is what gets committed. |
| The platform folders (`.claude/`, `.agents/`, `.codex/`, `.cursor/`, `.github/`) | project decision | Whichever way you decide, note that a worktree only receives git-**tracked** files — for the gitignored case `worktree-setup.py` (PW4) supplies them. |
