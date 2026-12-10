<!--
  The PROJECT-LANGUAGE blocks of `08-doc-sync` (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/08-doc-sync.md#<anchor>`.
  The blocks were moved here VERBATIM — do not rephrase, do not unify.
  The ANCHOR lines are NOT part of the inlined text, they are delimiters only (8.9).
  CAUTION: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:TC12-promocio-kerdes -->
- [ ] Q03 — Which cycle test should I promote to project level into `test-conventions.md`?

| # | Behavior (this is how it would go in) | Section | Recipe | Suggestion | Justification |
|---|---|---|---|---|---|
| 1 | The mock `/start-process` returns 201 for a valid `processName`, and 400 for a missing body | 2 | R02 | to promote | the contract of the mock lives in every cycle |
| 2 | `/verify` returns 403 with the `TMP_031` errorCode for an expired token | 3 | **a new recipe is needed** (startup + example call are missing) | to promote | every auth change affects it |
| 3 | The one-off run of the migration script of cycle-24 | 2 | R01 | stays cycle-local | one-off data migration, not repeatable |

_Did not run in this cycle (therefore not a candidate): `<test>` — `<why>`._

**Listing the numbers is enough as an answer** (e.g. "1, 2" or "all of them" / "none of them"). I will write the skipped ones into the decision log so that I do not ask about them again in the next cycle.

<!-- ANCHOR:TC12-dontes-naplo-sablon -->
## Non-promoted candidates (decision log)

- The one-off run of the migration script of cycle-24 — decision: `not to promote` (one-off data migration) · cycle-24

<!-- ANCHOR:TC10-tetel-blokk-sablon -->
### L01 — The mock `/start-process` returns 201 for a valid request

- **Goal:** the contract of the FlowX mock stays stable — the client can rely on the documented response.
- **Prerequisite:** `R02` runs (the startup is described there) · the port according to the `local` row of the `0.` block.
- **Steps:**
  1. `POST /start-process` with the `{"processName": "onboarding"}` payload.
  2. The same with an empty body.
- **Expected result:** for step 1 `201` + `{"processInstanceId": "<uuid>"}`; for step 2 `400` + the `MISSING_BODY` errorCode.

<!-- ANCHOR:doc-sync-questions-cim -->
# Cycle NN: <title> — Doc-sync questions

<!-- ANCHOR:DS10-doc-sync-plan-vaz -->
- [ ] <file> — <operation: reconciliation | new | no action> — <what exactly> (scope: <flow/component>)
  <for reconciliation/new, the Replacement text block of the subagent: the current snippet to be replaced → the new text written>

<!-- ANCHOR:DS17-fejlec-blokk -->
> **Covered:** up to cycle-16 · **Last updated:** cycle-16 (2026-06-04) · **Generator/scope:** as-built description of the behavior — every user/business flow and state of the system; source: src/ + closed spec.md files (DS19).

<!-- ANCHOR:DS15-changelog-vaz -->
## cycle-NN — <title> (YYYY-MM-DD)

**What changed in the behavior:** <behavior-level change, per flow>
**What changed in the documents:** <which docs-generated/ files + what>
**Renames (if any):** <old → new identifier>

<!-- ANCHOR:DS-system-overview-vaz -->
> **Covered:** up to cycle-NN · **Last updated:** ... · **Generator/scope:** ...

# <Name of the system> — Operational overview

> Detailed change log: [CHANGELOG.md](./CHANGELOG.md). Deviations from the design: [design-drift.md](./design-drift.md).

## What the system does (summary)
_<1-2 paragraphs: the task of the system, its main capabilities.>_

## Capabilities and flows
_<Structured by capability (NOT by cycle). For every flow: a short description + a consolidated mermaid diagram (sequenceDiagram / graph), with the outdated one replaced.>_

## State model
_<Session, cache/store mapping, token lifecycle.>_

## Endpoint inventory _(conditional — only if the system has a network interface; DS2/DS22 Layer 2)_
_<Endpoint → short description. If there is no network interface, this section is omitted.>_

<!-- ANCHOR:DS20-design-drift-vaz -->
- **<identifier>** — Design: <what the HLD/LLD states>. As-built: <what was implemented>. Justification/status: <why; open or closed>.

<!-- ANCHOR:TC2-test-conventions-vaz -->
> **Last review:** cycle-NN · **Owner:** 08-doc-sync · **Not a runnable source** — the recipe is inlined into the spec.md/plan.md of the cycle by phase 02/03 (TC1/a).

# Test conventions — recurring expectations and recipes

## 0. Coordinates

_Every environment, access and parameter datum **in one place** (TC13). The recipes of section 1 reference these, they do not repeat them._

### Environments and endpoints

| Environment | Component | URL / port | Health endpoint |
|---|---|---|---|
| local | <component> | `http://localhost:PORT` | `/health` |
| remote | <component> | `https://<host>` | `/health/ready` |
| remote | keycloak (port-forward → keycloak.apps.ocp.example) | `http://127.0.0.1:8080` | `/health/ready` |

_**🔴 If an address LOOKS local but leads far away** (`kubectl`/`oc port-forward`, an SSH tunnel), it has to be entered **in a separate row, with the `remote` environment**, naming the real target too — this is the ONLY place where this is visible: a `127.0.0.1:8080` in the log tells nothing about a shared cluster being at the other end. **The shape of the row is fixed, because the `RL1` gate of `07` reads it mechanically:** the `Environment` cell is `remote`, the `URL / port` cell is the **address that looks local**, and the `Component` cell contains the word `port-forward` and the real target (the third row above is the pattern). What `RL1` uses out of this is that it collects the local-looking addresses from the `URL / port` cells of the `remote` rows — these are the **exempted** addresses: if the logs of a `rest-logs/remote/<test>/` folder go ONLY to such addresses, that is not a failure._

### Test users, clients, secrets

| Environment | Name / identifier | Secret | Scope / role |
|---|---|---|---|
| local | `<user>` | `<dev-only password>` | `<realm / role>` |
| remote | `<client-id>` | pointer: `.env.remote` → `<VARIABLE>` | `<scope>` |

### Parameters and env files

| Name | Value / pointer | Where we use it |
|---|---|---|
| `<PARAMETER>` | `<value or pointer>` | `<recipe or component>` |

## 1. Recipe register

### R01 — <name of the component / step>
- **Where it is:** <repo path, image name, registry target, namespace/pod>
- **Access:** <URLs, ports, health endpoint>
- **Test users / parameters:** <user + password (dev-scoped only, TC5!), scope, client-id>
- **Startup:** _(mandatory — TC11)_
  ```bash
  <bringing up the environment: docker compose up / podman run / npm run dev / oc port-forward …>
  <health check: curl -s http://localhost:PORT/health → what you expect back>
  ```
- **Commands:**
  ```bash
  <running the test / build / push / restart — only a verified command that actually ran (TC3)>
  ```
- **Example call:** _(mandatory if the recipe touches an HTTP/gRPC/CLI endpoint — TC11)_
  ```bash
  curl -s -X POST "<full URL>" \
    -H 'Content-Type: application/json' -H 'Authorization: Bearer <how I obtain it>' \
    -d '{"<field>": "<value>"}'
  # Expected response: 200, body: {"<field>": "<value>"}
  ```
- **Shutdown / cleanup:** <how I stop the environment I brought up, what has to be deleted>
- **Prerequisite / order:** <what it needs — referencing another recipe by `R-ID`, what comes before/after it>
- **Scope:** `local` | `shared-remote` — <if shared, phase 03 must ask about it when inlining>
- **Inventory items:** <the `TI-<PREFIX>-NNNN` items from the test inventory that reference this recipe, or `—` — the reference is TWO-WAY (LD6), the gate measures both directions>
- **Last run:** cycle-NN

## 2. Local (mock-based) tests required in every round

**Mandatory report (TR3):** `<artifact in the folder of the validation round>` — source: `conventions.md → ## Test reporting`

| ID | What it verifies | Recipe | Last run |
|---|---|---|---|
| L01 | <self-contained behavior description: for which input what the correct output is — TC10> | R01 | cycle-NN |

### L01 — <the self-contained title of the item>

- **Goal:** <what this test proves — 1 sentence>
- **Prerequisite:** <`R-ID` runs · which data of the `0.` block are needed>
- **Steps:**
  1. <concrete step — call/command/interaction>
  2. <...>
- **Expected result:** <status code, field, value — something that can be decided yes/no>

## 3. Integration / E2E tests required in every round

**Mandatory report (TR3):** `<artifact in the folder of the validation round>` — source: `conventions.md → ## Test reporting`

| ID | What it verifies | Recipe | Prerequisite | Last run |
|---|---|---|---|---|
| I01 | <self-contained behavior description — TC10> | R01, R02 | <`R05` runs (the startup is described there) — TC11> | cycle-NN |

### I01 — <the self-contained title of the item>

- **Goal:** <what this test proves — 1 sentence>
- **Prerequisite:** <`R05` runs · which data of the `0.` block are needed>
- **Steps:**
  1. <concrete step — call/command/interaction>
  2. <...>
- **Expected result:** <status code, field, value — something that can be decided yes/no>

## Non-promoted candidates (decision log)

_(Optional appendix, TC12 — an unnumbered section. Whatever the user did not want at project level goes here; the next cycle will not offer these again.)_

- <self-contained behavior description> — decision: `not to promote` (<justification>) · cycle-NN

<!-- ANCHOR:LD2-tl-adatlap-vaz -->
# TI-<PREFIX>-NNNN — <the self-contained title of the item: on which input what is the correct output>

- **Environment:** local | remote
- **Goal:** <one assertion sentence: what this test proves, and about which capability>
- **Steps:**
  1. <a concrete command / call — issuable verbatim, not a behaviour-level summary>
     - **Expected result:** <a decidable value of this step in backticks: status code, field name, count>
     - **Checked by:** `<the exact name of the test method that checks this step>`
  2. <...>
     - **Expected result:** <...>
     - **Checked by:** `<...>`
- **Run command:** `<the selector-based run in ONE line — it runs only this one test>`
- **Recipe:** <an `R-NN` reference into `specs/test-conventions.md`, or `—` if there is none>
- **Last run:** <YYYY-MM-DD> (local | remote)
- **Source cycle:** cycle-NN

<!-- ANCHOR:LD2-tl-adatlap-pelda -->
# TI-E2E-0014 — The token-init endpoint returns the same hash for the same payload, and 409 for a repeated init

- **Environment:** remote
- **Goal:** it proves that init-hash is idempotent, and that a duplicated init does not create a second session.
- **Steps:**
  1. `curl -s -X POST "https://tmp-dev.example.local/init-hash" -H 'Content-Type: application/json' -d '{"clientRef":"dev01"}'`
     - **Expected result:** `200` + `{"initHash":"<64 hex>"}`
     - **Checked by:** `idempotent init returns the hash`
  2. The same call, with an unchanged payload, within 1 second.
     - **Expected result:** `409` + the `TMP_031` errorCode
     - **Checked by:** `idempotent init rejects the repeat`
  3. `curl -s "https://tmp-dev.example.local/sessions?clientRef=dev01"`
     - **Expected result:** exactly `1` session
     - **Checked by:** `idempotent init keeps one session`
- **Run command:** `npx playwright test test/e2e/init-hash.spec.ts --grep "idempotent init"`
- **Recipe:** R03
- **Last run:** 2026-09-04 (remote)
- **Source cycle:** cycle-16

<!-- ANCHOR:LD3-retired-jeloles -->
# TI-E2E-0007 — The old /init-cache endpoint returns 200 for a valid payload — **Retired**

- **Retired:** the endpoint was renamed to `/init-hash` in cycle-16, the old route is gone. The successor of the item: `TI-E2E-0014`.
- **Source cycle:** cycle-11

<!-- ANCHOR:LD4-leltar-kerdes -->
- [ ] K04 — Which missing data of the test inventory should I fill in?

| # | Item | What is missing / uncertain | Why I do not write it in on my own |
|---|---|---|---|
| 1 | TI-E2E-0018 (`test/e2e/payment.spec.ts`) | what the test proves (goal) and what the expected result is | the name of the test file does not tell it, and it did not run in this cycle — guessing is forbidden |
| 2 | TI-E2E-0009 | the command calls the `old-app.stale.example` host, which `conventions.md` no longer declares | either the item is out of date, or the environment declaration of `conventions.md` — I cannot decide this |

**As an answer it is enough to give the missing data per item** (or "delete it" / "mark it retired", if the test no longer lives).

<!-- ANCHOR:LD11-kezi-promocio -->
- [ ] K05 — Which manual test group should become a recurring manual test in the inventory (`manual/`, `TI-M-NNNN`)?

| # | Group | What it checks | Recommendation | Reason |
|---|---|---|---|---|
| 1 | TG-01 — The home page loads with the released version | the home page and the version number in the header after the install | recurring | it has to be checked the same way after every release |
| 2 | TG-02 — The old records are readable after the migration of cycle-24 | the migrated records in the list | one-off | a one-off data migration, it does not repeat |
| 3 | TG-03 — Signing in in the dev environment | the sign-in and the sign-out in the browser | already in the inventory: `TI-M-0002` | the group refers to the existing item — I update that one, I do not take it again |

**It is enough to answer with the numbers** (e.g. "1" or "all" / "none"). The recurring ones become `TI-M-NNNN` items in the `docs-generated/test-inventory/manual/` folder; the one-off ones stay in the manual test plan of the cycle.

<!-- ANCHOR:DS21-readme-index-vaz -->
- `<file name>` — <one-line description: what it is, who writes it and when>

<!-- ANCHOR:bootstrap-valasztas -->
*"`docs-generated/` does not exist yet, so it has to be put together once now. There are two routes: **(a) describing the whole system from the code** — the planner walks the codebase too, and describes every component of the system (a bigger piece of work, approved per capability); **(b) only the cycle** — the documentation describes only what the cycles of the roadmap describe, the rest stated as \"not described yet\". My recommendation: **<(a) | (b)>**, because <one sentence: the codebase holds more code than the roadmap describes (e.g. `<module>`) | the cycles of the roadmap cover the code>. Which do you choose?"*

<!-- ANCHOR:zaro-uzenet -->
   **The closing message:** the phase's own sentence, then the output of `phase-commit.py` — this call **commits too** (by the rules of the *Phase-closing commit*: the write boundary, secret protection, `cycle-status.md`, the commit with the exact message, the self-check), and the closing tail stands at the end of its output: run it, and pass it on **verbatim**; nothing after it. The tail gives the commit line, the link to the description of the next step, the `/clear` prompt and the command, in this order:

   > *"The documentation is in sync with the implemented system, the consistency gate is green. We can continue with step 9: review & merge (09)."*

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase 08 --cycle specs/cycle-NN-<cycle-name>
   ```

   _If the script cannot run, the tail by hand, in the same order:_
   > `Commit: <identifier> — <message>`
   > <according to the `PR submission` field: `no` and `n/a` (without version control) → <doc-link:`/as-merge-deploy-test`|skills-and-agents#as-merge-deploy-test> · `yes` → <doc-link:`/as-create-pr`|skills-and-agents#as-create-pr>>
   > *Before starting the new phase, be sure to run a `/clear` command to empty the context, then use this command:*
   > ```
   > <ONE command according to the `PR submission` field of the `## Review and merge` section of `conventions.md`:>
   > <no, n/a: /as-merge-deploy-test input: @specs/cycle-NN-<cycle-name> | yes: /as-create-pr input: @specs/cycle-NN-<cycle-name>>
   > ```
