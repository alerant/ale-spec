# testmo — setup interview

Read by the model during `/as-project-setup <instance>`. Ask one question at a time; for every
question say in one sentence what it is about and give your recommendation. Write only the
instance's `.alespec-plugins/<instance>/config.json` (`run` and `plugin_settings`); never ask for
and never write a secret value.

What the plugin does: one of two modes per instance (`mode`).

- `results` — the validation's JUnit results (the `junit`-format categories of the round's
  `results.json`) as Testmo automation runs, one per round and test category; then it links the
  uploaded tests to the **test inventory** cases (`TI-<PREFIX>-NNNN`, by the item's run command). Bound
  to `after_validate`; it runs on every outcome — on the stop path the run name gets `· STOPPED`.
- `cases` — the Testmo **repository**:
  - `Test-inventory / <category>` (`inventory_folder`): the project's test inventory
    (`docs-generated/test-inventory/`, the tests that live across cycles — automated and recurring
    manual ones), one case per `TI-…`, found by its `ti-…` tag, so a test reused by a later cycle is
    never a second case. Bound to `after_doc_sync` (the doc-sync updates the inventory at the end of the
    cycle): it syncs the inventory, links the last validation round's results to the cases (a new test
    gets its case just now), and marks a manual group taken into the inventory `alespec-promoted`.
  - `cycles / <cycle folder> / manual`: the `TG-NN` groups of the manual test plan
    (`/as-manual-test-plan`) as **manual test cases** — the one-off manual checks of the cycle a tester
    runs in Testmo: the detailed steps with their calls and expected results, the prerequisite, the
    environment, the `.http` blocks and the cleanup. Bound to `after_manual_test_plan`.
  The plan's `TS-NN` scenarios are not Testmo cases: they are the design of tests that do not exist yet.

A team that uses Testmo usually wants both: **two instances** with the same instance, project and
token — e.g. `05-testmo-cases` and `06-testmo-results`. A Testmo error (expired token,
unreachable server) is a warning and the phase continues, unless `fail_on_upload_error` is true.

## 1. `mode` and the anchor (`run`)

- `results` → `"run": [{"point": "after_validate", "priority": 50}]`;
- `cases` → `"run": [{"point": "after_manual_test_plan", "priority": 50}, {"point": "after_doc_sync", "priority": 50}]`
  (recommended: both — the first runs only when someone makes a manual test plan, the second keeps
  the test inventory current after the doc-sync and links the cycle's results to it).

## 2. The Testmo project: `instance` and `project_id`

`instance`: the Testmo address, e.g. `https://yourcompany.testmo.net` (no `/api/...`).
`project_id`: the project's number (it is in the address of the project's pages in Testmo).

**For the linking** (`results` mode) the Testmo project's **Automation linking** must be on
(Testmo: the project's settings). Without it the results are uploaded but not linked — a
warning, not an error. Tell the developer.

## 2b. Does another app use this Testmo project? — `folder_root` and `source_prefix` together

Ask it right after the project: **does any other application (another project or module) use this
Testmo project?** In Testmo the repository folders and the automation sources are project-wide and
the sources cannot be put in folders: without a project-level name, two apps' `unit` runs fall into
one `unit` source (their trends mix) and their test inventories into one `Test-inventory` folder.

- **yes** (recommended to assume when unsure) — both settings get the project's name (propose the
  project folder's name; the developer may give another): `folder_root` (`cases`: the repository
  folder above `cycles` and the inventory folder, e.g. `adam-demo / Test-inventory`,
  `adam-demo / cycles / cycle-01-… / manual`) and `source_prefix` (`results`: the source names, e.g.
  `adam-demo-unit`, `adam-demo-integration`). Put the same value into **both** instances (`cases` and
  `results`), so the two never part.
- **no** (the project belongs to this app alone) — both stay empty: the project itself keeps the app
  apart, and a prefix only lengthens the names.

## 3. `token_env` — the name of the secret

Only the variable NAME goes into the config. The name comes from the identifier question of `/as-project-setup` (always asked; the names are `<IDENTIFIER>_<NAME>`, no sequence number), ending `_TOKEN`, e.g.
identifier `QA_TESTMO` → `QA_TESTMO_TOKEN`. **For the second instance recommend the first
instance's identifier** (the same token for both). Tell them where the value goes (do not ask
for it):

- locally: `.alespec-secrets/local.env` (git-ignored; create it if missing), one line: `QA_TESTMO_TOKEN=...`
  (the token: Testmo, your profile, API access);
- on CI: the CI secret store under the same name; `TESTMO_TOKEN` is also accepted there.

## 4. `results` only: the uploader and the run

- `uploader` — `rest` (default; the plugin converts JUnit itself, no extra tool) or `cli` (the
  official Testmo CLI, `@testmo/testmo-cli@<cli_version>`, in a container: `runtime` `auto` =
  podman then docker, or `local` = `npx` on the machine). Recommend `rest`; `cli` only if the team
  already relies on the CLI's conversion.
- `milestone` — an existing milestone's name, or empty (default). A missing one is a warning.
- `rounds` — `all` (default: every round of the validation is its own run, the failed ones too) or `last` (only the last round);
- `source_prefix` — put before the Testmo source name (the test category: one source and one run per category, `unit`, `integration` …): set by question 2b (the project's name when the Testmo project is shared, otherwise empty).
- `run_name` — default `{cycle} · {round}{suffix}`; placeholders `{cycle}`, `{round}`,
  `{suffix}`, `{cycle_dir}`, `{branch}`.

## 5. `cases` only: `template` and `folder_root`

- `template` — the case template's name, default `Case (steps)` (it must have a steps field; the
  check looks it up).
- `folder_root` — the parent folder above `cycles` and the inventory folder: set by question 2b (the
  project's name when the Testmo project is shared, otherwise empty).
- `inventory_folder` — the folder of the test inventory's `TI-…` cases (one subfolder per category), next to `cycles`;
  default `Test-inventory`. An existing folder of that name is reused.

## 6. `extra_tags`, `fail_on_upload_error`, `skip_in_ci`, `only_in_ci`

`extra_tags` (list, default empty) go on the run and the cases. `fail_on_upload_error` default
`false` (a Testmo error is a warning); `true` stops the phase on it. `skip_in_ci` / `only_in_ci`
default `false`, never both — the `results` mode also runs in the central CI (the PR round's run
gets `· pr`).

## 7. Check

Finish with:

```
python3 <platform-scripts-folder>/plugin-run.py --check <instance>
```

`PASS` → done. `FAIL_FATAL` → show the message and the instructions (a missing setting, the
secret named in `token_env` not set yet, an unreachable project, an unknown template, no
container runtime for `cli`), then run the check again. The check only reads from Testmo.
