---
name: as-manual-test-plan
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<cycle-name>/analyze/analyze-report.md <field:f_status>: PASS (in a training installation <status:pass_training> too)"
  - "in a quick-flow cycle (no plan.md): specs/cycle-NN-<cycle-name>/tasks.md <field:f_status>: <status:ready_for_implement>, <status:ready_for_validate> or <status:done>"
output:
  - "specs/cycle-NN-<cycle-name>/manual-test-plan.md — the manual test plan (in <status:mtp_planned> or <status:mtp_as_built> mode)"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/manual-test-gate-check.py — the deterministic quality gate"
  - "scripts/plugin-run.py — the after_manual_test_plan anchor (for example the Testmo manual cases)"
shared:
  - "shared/phase-commit.md"
  - "shared/list-format.md"
---
# Manual test plan (`as-manual-test-plan`) — a helper command
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

---

This is **not a phase:** it is not part of the `00–09` chain, it **does not touch** the status chain of the cycle (`spec.md` / `plan.md` / `tasks.md`), and it can be re-run any time. It produces a single thing: `specs/cycle-NN-<cycle-name>/manual-test-plan.md`, with which a **human** can walk through the functionality of the cycle by hand — starts the components, runs the call sequences, compares what came back with what was expected, and knows where to look for the results of the automated tests.

**You do not explore, you assemble.** About 90% of the content is already existing data in the documents of the cycle — your job is to collect it, carry it over without truncation, and arrange it into a human execution order.

---


<!-- INCLUDE:shared/list-format.md -->

## Cheat sheet

| Section | In one sentence |
|---|---|
| Prerequisite (MT1) | `analyze-report.md` = `PASS`. Without it **STOP** and back to `05` — that <sec:environment_coords> of `plan.md` is filled in is guaranteed by the mechanical gate of `05`, and that is the single real input of this phase. **In a simplified (quick-flow) cycle** — where there is no `plan.md` — the gate looks at the status of `tasks.md` (QF8). |
| Two modes (MT3) | It is decided from the status of `tasks.md`: `<status:mtp_planned>` (there is no finished code yet) or `<status:mtp_as_built>` (the code is finished: `<status:ready_for_validate>` or `<status:done>`). The user may override it. |
| Coverage (MT6) | Every test group leads back to a `DoD-NN` or to a spec test case, and every `DoD-NN` has a group **or** an MT10 justification. **You do not invent a new requirement.** |
| Output (MT4) | **Exclusively** `manual-test-plan.md` (and the folder of the `after_manual_test_plan` anchor, if an instance is bound to it). There is no result file, no execution log, and neither `07` nor `09` gates on it. |
| Anchor | `after_manual_test_plan` — after the gate, before the commit, at every run (for example the Testmo `cases` instance: the `TG-NN` groups as manual test cases). A failure only warns. |
| Re-run (MT7) | It merges without a question: the manual content stays, the generated sections are refreshed, the change goes into <sec:mt_changelog>. |
| Gate (MT5) | `manual-test-gate-check.py` — deterministic. `exit 0` → commit; `exit 1` → fixing (max 2 rounds); `exit 2` → STOP. |
| Commit (MT9) | `cycle-NN: manual-test-plan`. `phase-commit.py` commits — **during a loop** only `manual-test-plan.md`. |

---

## What it produces — and from what

| What the manual test plan needs | The existing source |
|---|---|
| starting a component, port, health endpoint | `plan.md` → <sec:environment_coords> / <sec:components_endpoints> (KO1) |
| REST call sequences, `curl` | `plan.md` → <sec:rest_calls_examples> |
| test data, users, passwords | `plan.md` → <sec:test_api_users> + <sec:other_parameters> (the TC5 secret rule) |
| network prerequisites | `plan.md` → <sec:network_access_prereqs> |
| **the test groups themselves: steps, calls, expected result** | **`plan.md` → <sec:plan_test_scenarios> (`TS-NN`) — this is the primary source of the `TG-NN` groups** |
| what we test with a group | `spec.md` → <sec:test_specification> + <sec:definition_of_done> (`DoD-NN`) |
| automated test commands | `plan.md` → <sec:machine_run_table> |
| **the inventory of the existing tests — the THIRD source of the `TG-NN` groups** | **`docs-generated/test-inventory/` (`TI-…` items) — LD9** |
| where the results go | `conventions.md` → `## <sec:cv_test_reporting>` (TR3 + the TR5 round-folder marker) |

---

## <field:f_prerequisite>

0. **Cycle identification:** if the user gave a cycle/file, use that; otherwise offer the most recent `specs/cycle-*` folder for confirmation — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — and wait for the answer before moving on.

1. **`conventions.md` existence check:** read `conventions.md` in the root of the project. If it does not exist, **STOP** — tell the user to return to the `00` project setup phase (`/as-project-setup`), and do not continue.

2. **🔴 Entry gate (MT1) — two equivalent entry points.** First decide which flow the cycle belongs to: if there **is** a `plan.md` in the cycle folder, branch (a) runs; if there is **not**, branch (b).

   **(a) Full flow (there is a `plan.md`) — the analyze gate:** read the `<field:f_status>` field of the header of `specs/cycle-NN-<cycle-name>/analyze/analyze-report.md`. _(If the file is not there, look at the old place in the root of the cycle as well — `specs/cycle-NN-<cycle-name>/analyze-report.md`.)_ **If the file does not exist, or its status is not `PASS`, STOP:**

   <!-- INCLUDE:lang/manual-test-plan.md#analyze-kapu-stop -->

   <!-- INCLUDE-TRAINING:shared/training-analyze-accept.md -->

   **Do not start writing a plan**, and do not try to invent the missing coordinates: without a `PASS` it is not guaranteed that <sec:environment_coords> is filled in, and the plan is usable precisely because it stands there with concrete values.

   **(b) Simplified (quick-flow) cycle (there is NO `plan.md`) — the status gate (QF8):** in this flow there was no analyze phase either, so branch (a) is not applicable. Instead, read the `<field:f_status>` field of the `tasks.md` of the cycle (the quick-flow cycle folder is named `cycle-NN_quick-flow_<cycle-name>`; cycles started before the marker keep `cycle-NN-<cycle-name>`), and accept **exactly three values**: `<status:ready_for_implement>`, `<status:ready_for_validate>` (Phase 3 is closed, the validation is still ahead) or `<status:done>`. The statuses are **not ordered**, so there is no "at least this" comparison here — check the three accepted values item by item. For anything else (`<status:draft>`, a missing status field, a missing `tasks.md`) **STOP**:

   <!-- INCLUDE:lang/manual-test-plan.md#quick-flow-kapu-stop -->

   If the gate let you through, the input is `spec-plan.md` (`spec.md` in cycles started before the rename) — see the quick-flow paragraph of the "Reading the input" section.

3. **Working-tree check (only with VCS):** run: `git status --short`. If the status of `tasks.md` bears an `[analyze-loop]` or `[validate-loop]` marker, **do not offer the folder of the cycle for a commit** — signal in one line that a loop is running, and that the phase-closing commit is path-scoped for that reason (MT9). Otherwise it is enough to signal the uncommitted items in one line: this command only writes a new file, it does not touch the existing work. (In a No-VCS project the step is left out.)

---

## Choosing the mode (MT3)

The mode is decided by the status of `tasks.md`:

| `tasks.md` status | Mode |
|---|---|
| `<status:ready_for_implement>` (or the file is missing, or it bears an `[analyze-loop]` marker) | `<status:mtp_planned>` |
| `<status:ready_for_validate>` or `<status:done>` (with a `[validate-loop]` marker as well) | `<status:mtp_as_built>` |

**Write out the chosen mode to the user in one line**, with the justification, before you start working:

<!-- INCLUDE:lang/manual-test-plan.md#mod-bejelentes -->

The user may override it (with a `mode: planned` / `mode: as-built` input) — in that case their choice is the valid one, and write this out in one line as well.

---

## Reading the input (minimal context)

Read **only** these sections, not the whole files:

- **`plan.md`:** <sec:environment_coords> (and its subsections: <sec:components_endpoints>, <sec:rest_calls_examples>, <sec:test_api_users>, <sec:other_parameters>, <sec:network_access_prereqs>), <sec:testing_strategy>, <sec:machine_run_table>;
- **`spec.md`:** <sec:definition_of_done> (with the `DoD-NN` identifiers), <sec:test_specification>;
- **`conventions.md`:** `## <sec:cv_test_reporting>` (together with the TR5 `<field:f_artifact_path_base>` marker), `## <sec:cv_git_conventions>` (to decide the No-VCS branch);
- **`docs-generated/test-inventory/`** — the test inventory, if it exists (LD9): the **goal / steps / expected result** fields of the `TI-…` items.

> **The inventory is the THIRD input (LD9).** The "I assemble, I do not discover" principle is strongest here: a `TI-…` item **already** carries the concrete steps and the concrete expected result, so the `TG-NN` group can be **assembled** from it — it does not have to be invented again. What you must do in that case: in the header of the `TG-NN`, beside the `DoD-NN`, **name the covered `TI-…`s as well** (`### TG-03 — <name>  (DoD-02, DoD-05 · TS-03 · TI-E2E-0014, TI-E2E-0018)`). This `TI` ↔ `TG` join strengthens the MT6 coverage too: it becomes visible which existing test a manual step builds on, and which `TG-NN` is the one that has no automated pair. **You do NOT write the inventory** — its owner is `08-doc-sync`. If the file does not exist, this input is skipped, and the `TS-NN` blocks of `plan.md` remain the primary source.

> **Reusing a recurring manual test (MG12).** The `manual/` category of the inventory (`TI-M-…`) holds the **recurring** manual tests of the project (a check before every release, for example). If the manual testing of the cycle needs such a check, you **do not describe it again**: the `TG-NN` group is assembled from the existing `TI-M-…` item (its steps and expected values verbatim), and its heading names it (`### TG-04 — <name>  (DoD-03 · TI-M-0002)`). The gate measures that a `TI-…` reference of the heading is an existing, not retired item (`MG12`). Whether a new manual group of the cycle becomes a recurring test is asked of the user by the doc-sync at the end of the cycle (LD11).

> **In a simplified (quick-flow) cycle the `plan.md` does not exist (QF8).** Read from `spec-plan.md` instead: the **technical outline** (affected files, key elements, <sec:execution_order>, error-handling decision) provides the coordinates in place of <sec:environment_coords>, and the **Mandatory Testing Strategy** provides the `<field:f_target_env>` field, the `[local]` / `[remote]` scope labels, the reachability probes and the test steps — form the `TG-NN` groups from these. The **selector-scoped commands** of the test steps of `tasks.md` go into the automated tests block (there is no machine run table in this flow). Instead of `DoD-NN` identifiers, reference the goal points of `spec-plan.md`, and trace the MT6 coverage back to those.

> **🔴 Carrying over without truncation (the KX2/KX3 analogy).** The `curl` examples, payloads, users, passwords and commands taken from <sec:environment_coords> are carried over **verbatim, with their full value**. It is **FORBIDDEN** to condense them, to replace them with a placeholder (`<TOKEN>`, `...`), or to replace them with a "see the plan" reference: `manual-test-plan.md` is read by a **human** who does not open `plan.md`. For the paths the RP1 convention applies — an absolute, machine-specific or `file://` form is **FORBIDDEN** in the document.

---

## The as-built check — only in `<status:mtp_as_built>` mode

For every coordinate carried over (route, port, env variable, config key) **find the real source in the code** (route definitions, config files, compose/manifest). On a difference:

- **the code wins** — the real value goes into the plan;
- the difference goes into <sec:mt_changelog> in the form `plan.md <sec:environment_coords>: <old> → code: <new>`;
- **signal in one line** in your answer to the user that the coordinates of `plan.md` are stale — this is a signal for the promotion of `08-doc-sync` too.

In `<status:mtp_planned>` mode this step is **left out**: do not read code and do not guess, the header warning states that the steps are not verified on real code:

<!-- INCLUDE:lang/manual-test-plan.md#mod-tervezett-figyelmeztetes -->

---

## The skeleton of the document (MT11)

The shared context comes first (startup, test data, automated tests), and after it one **self-contained** block per test group. Follow this skeleton:

<!-- INCLUDE:lang/manual-test-plan.md#dokumentum-sablon -->

**Fixed formal rules** (the gate builds on these):

- the form of the test-group header is `### TG-NN — <name>  (DoD-NN[, DoD-NN...][ · TS-NN[, TS-NN...]][ · TI-<PREFIX>-NNNN[, TI-<PREFIX>-NNNN...]])` — the `DoD-NN`s it covers, then the `TS-NN` scenarios of `plan.md` it was assembled from (none in a quick-flow cycle), then the covered `TI-…` inventory items; a named `TS-NN` must exist in `plan.md` (the gate checks it: MG11);
- the `TG-NN` identifiers are **unique** within the file and numbered without gaps;
- for a UI test the "Call / operation" cell contains the **exact URL** and the click step; for REST a `curl`, and the group also has at least one code block with an `http` infostring (the VSCode REST Client / IntelliJ `.http` form);
- the `<field:f_expected_result>` cell of every step row is **concrete** (a status code, a field name, a screen element) — "it works" and "it runs flawlessly" are not acceptable;
- **a manual step does not run an automated test** (`mvn test`/`verify`, `-Dtest=`, `gradle test`, `pytest`, `npm test`, `npx playwright test` …): a manual step is black-box, a call and a visible result. The automated test is the machine run of <sec:mt_automated_tests>; if the group also relies on what HTTP does not show (an internal state, a stored value), the group's `<field:f_auto_covered>` line names it (`Class#method`), not a step. A `DoD-NN` that only an automated run proves (the full build, the run of the E2E suite) goes into the <sec:mt_not_manual> table (the gate measures it: MG13);
- the `<field:f_steps>` cell says in **plain words** what the tester does (*"fetching the tariff list"*, *"the format of the fees"*) — without an internal label (*"read state:"*, *"counted:"*, *"(direct response)"*); the reader of the step is a manual tester who does not know the framework's terms;
- whatever is not applicable for this cycle gets a `—`; **you may not leave a cell empty**.

---

## Forming the test groups (MT6 + MT10)

1. Every group proves **one coherent behavior**, and its header lists the `DoD-NN` items it covers and the `TS-NN` scenarios it was assembled from — the Testmo plugin (and any reader) joins the manual case to the automated scenario by these.
2. The content of the group is assembled from the cases of <sec:test_specification> in `spec.md` and from the sequences of <sec:rest_calls_examples> in `plan.md` — **you do not invent a new requirement**, and you do not add an exploratory group.
3. Every group has **test data** and a **cleanup** (`<field:f_cleanup>`). **The group can be carried out on its own:** it goes into Testmo group by group, where the rest of the document is not visible. Therefore:
   - the test data stands **in place**, with its concrete value (the customer, the line, the state); a reference to section 2 is allowed only beside the value, not instead of it (*"Section 2 customer"* on its own is not test data);
   - the `<field:f_prerequisite>` names **by name** the environment row(s) of section 1 the group needs (the component's name, without its parenthesised note): the Testmo case gets only these; a section or step number (*"section 1, step 2"*) is not enough;
   - when a step is a shell command (`grep`, `cmp`, a redirection into a file), the `<field:f_prerequisite>` states the shell and the working folder (*"bash, from the repository root"*).
4. **A `DoD-NN` that cannot be tested manually (MT10):** whatever cannot be checked by hand (an internal refactor, a lint rule, a coverage threshold, a CI configuration) goes into the <sec:mt_not_manual> table: `DoD-NN` + **a one-sentence justification** + which automated test or gate covers it. Do not invent a meaningless manual step instead.
5. The <sec:mt_coverage> table lists the `DoD-NN → TG-NN` pairs, and it **has to match** the group headers.

---

## The automated tests and the place of the test results

- The rows of the <sec:mt_automated_tests> table are the rows of <sec:machine_run_table> in `plan.md` — the **command is carried over verbatim**.
- Resolve the place of the result from the `## <sec:cv_test_reporting>` table of `conventions.md` and from the TR5 `<field:f_artifact_path_base>` marker.
- **`<field:f_test_results_so_far>`:**
  - in `<status:mtp_planned>` mode the **future** paths, with a `_(does not exist yet)_` mark;
  - in `<status:mtp_as_built>` mode the **actually existing** files (`test-report/implement/check-log.md`, and if there has already been a validation, `test-report/validate/round-NN/...`). **List only what is really there** — the gate checks this.

---

## Re-run — a silent merge with a change log (MT7)

If `manual-test-plan.md` already exists, work **without a question**, and signal in one line:

<!-- INCLUDE:lang/manual-test-plan.md#ujrafutas-bejelentes -->

- refresh the generated sections (1–5.);
- **keep** the **manual additions** in them (a line or paragraph that cannot be traced back to the inputs);
- **do not renumber** the `TG-NN` identifiers — the existing ones stay, the new ones go to the end of the row;
- write a <sec:mt_changelog> entry: date, mode, what you added / modified / what became stale and why.

---

## The quality checklist (before the gate)

- [ ] The `<field:f_status>` field of the header is one of the two allowed values, and the `<field:f_mode>` field justifies it.
- [ ] All six mandatory sections are present, and in sections 1–4 there is **no placeholder and no empty table cell**.
- [ ] Every component row has a concrete startup command.
- [ ] Every `TG-NN` group has a `<field:f_what_we_test>`, a `<field:f_prerequisite>`, a step table and a `<field:f_cleanup>`, and every step has a concrete expected result.
- [ ] Every `DoD-NN` is covered: in a group header **or** in the <sec:mt_not_manual> table, with a justification.
- [ ] Where there is a `curl`, there is an `http` code block as well.
- [ ] There is no absolute, machine-specific or `file://` path to a file inside the repo, and no `../` pointing out of the repo (RP1).

---

## The deterministic gate (`manual-test-gate-check.py`)

After the prompt-level list, running the gate is **mandatory** — it measures the mechanically decidable part of the points above, without false alarms:

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/manual-test-gate-check.py specs/cycle-NN-<cycle-name>
```

**Exit code:**

- **`0`** → clean, the commit may go.
- **`1`** → there is a `✗` line: fix the points written out, and run it again. **At most 2 fixing attempts**, after that **STOP**: write out the output of the gate and ask.
- **`2`** → a usage or prerequisite error (a non-existent cycle folder, a missing `manual-test-plan.md`, an invalid header status) → **STOP**, with the line to be supplied. Do not work around this on your own.

---

## Stopping rules

1. **There is no `PASS` analyze report** (Prerequisite 2.) → STOP, with the `/as-analyze` command.
2. There is a **placeholder or an empty cell** in the <sec:environment_coords> section of `plan.md` that cannot be resolved from the code either → **STOP**, and signal that one has to go back to `03`. (The gate of `05` should rule this out — if it happens anyway, that is telling.)
3. Neither **a manual step nor an MT10 justification** can be formed for a `DoD-NN` → **ask** (one question at a time, and wait for the answer).
4. The gate **fails even after two fixing rounds** → STOP, with the output of the gate.
5. The commit check **fails twice** (see step 4 of the *Phase-closing commit* block) → STOP.

---

## The plugin anchor (`after_manual_test_plan`)

After the gate's `0`, **before the commit**, at every run (a re-run too — every call is a new run):

```bash
python3 <platform-scripts-mappa>/plugin-run.py --point after_manual_test_plan --cycle-dir specs/cycle-NN-<cycle-name>
```

- No instance bound → one line, and on.
- The instances get the parsed plan in their input (`cycle.manual`: the mode, the startup commands, the `TG-NN` groups with their steps). The common one is the `cases` instance of `testmo`: it writes the groups as **manual test cases** into the `manual` subfolder of the cycle's Testmo folder, next to the automated `TS-NN` cases.
- A failure **only warns** (this is a helper command, not a phase): pass the `⚠` lines on verbatim, and go on to the commit.
- The folder of the anchor (`specs/cycle-NN-<cycle-name>/plugins/after_manual_test_plan/run-NN/`) goes into the commit with the plan.

---

## The phase-closing commit (MT9)

The value of `<PHASE-TAG>` is: **`manual-test-plan`** — so the message of the commit is `cycle-NN: manual-test-plan`.

The call (without the closing tail: this skill closes with its own sentence):

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase manual-test-plan --cycle specs/cycle-NN-<cycle-name>
```

> **⛔ Loop guard — the script knows it.** If `tasks.md` bears an `[analyze-loop]` or `[validate-loop]` marker, the script stages **exclusively** `manual-test-plan.md` — not the folder of the cycle: according to the VD8 rule of `07-validate` there is **no** intermediate commit during the loop, `test-report/`, the `DoD-NN` check marks and the fixing tasks stand uncommitted on purpose, and the interruption handling of `07` recognises from this that it continues an interrupted loop. Without a marker it takes the folder of the cycle. There is no manual `git add` here.

> **Step 2 of the shared block (writing the status) means the OWN `<field:f_status>` field of `manual-test-plan.md` here** (`<status:mtp_planned>` / `<status:mtp_as_built>`) — **not** the status of `spec.md` / `plan.md` / `tasks.md`. This command does not touch the status chain of the cycle.

<!-- INCLUDE:shared/phase-commit.md -->

---

## The closing feedback

The PE1 section of the shared block (the phase boundary + the command of the next phase) is **not applicable** here: this is not a phase, there is no "next phase". The command ends with the closing message:

<!-- INCLUDE:lang/manual-test-plan.md#zaro-uzenet -->

---

## What NOT to do

- **Do not write a result file** (`manual-test-results.md`) and do not keep a checkable execution log (MT4) — the fate of the bugs found belongs to the user.
- **Do not touch the status chain of the cycle** and the artifacts of `07` / `08` / `09`.
- **Do not invent a new requirement** and do not add an exploratory test group (MT6).
- **Do not condense** the `curl` calls, payloads and commands taken from the plan.
- **Do not write the secrets into it**: a cluster, registry, VPN, IAM or production credential appears only as a pointer (TC5).
- **Do not ask** on a re-run whether to refresh the file (MT7) — merge without a question.
