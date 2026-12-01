# testmo — setup interview

Read by the model during `/as-project-setup <instance>`. Ask one question at a time; for every
question say in one sentence what it is about and give your recommendation. Write only the
instance's `.alespec-plugins/<instance>/config.json` (`run` and `plugin_settings`); never ask for
and never write a secret value.

What the plugin does: one of two modes per instance (`mode`).

- `results` — the validation's JUnit results (the last round's `results.json` categories with a
  `junit` format) as one Testmo automation run, one thread per category; then it links the
  uploaded automated tests to the plan's `TS-NN` test cases (by the plan's test function → `TS-NN`
  pairs). Bound to `after_validate`; it runs on every outcome — on the stop path the run name gets
  `· STOPPED`.
- `cases` — the test plan's `TS-NN` scenarios as Testmo test cases in a folder named after the
  cycle folder: new ones created, existing ones updated, gone ones tagged `alespec-retired` (never
  deleted). Bound to `after_plan_test`; on the stop path (the plan is not approved) it is `SKIPPED`.
  Bound to `after_manual_test_plan` too, it writes the `TG-NN` groups of the manual test plan
  (`/as-manual-test-plan`) as **manual test cases** into the `manual` subfolder of the cycle folder:
  the detailed steps with their calls and expected results, the prerequisite, the environment, the
  `.http` blocks and the cleanup; the tags (`from-ts-nn`, `dod-nn`) join them to the automated cases.
  It also writes the project's **test inventory** (`docs-generated/test-description.md`, the `TI-NNN`
  items — tests that live across cycles) into **one project-level folder** next to the cycle folders
  (`inventory_folder`, default `Test-inventory`): one case per `TI-NNN`, found by its `ti-nnn` tag, so
  a test reused by a later cycle is never a second case. Bound to `after_doc_sync` too, it syncs only
  the inventory (the doc-sync updates it at the end of the cycle). The `results` mode links an uploaded
  test to its `TI-NNN` case as well, so a reused test collects its results across cycles.

A team that uses Testmo usually wants both: **two instances** with the same instance, project and
token — e.g. `05-testmo-cases` and `06-testmo-results`. A Testmo error (expired token,
unreachable server) is a warning and the phase continues, unless `fail_on_upload_error` is true.

## 1. `mode` and the anchor (`run`)

- `results` → `"run": [{"point": "after_validate", "priority": 50}]`;
- `cases` → `"run": [{"point": "after_plan_test", "priority": 50}, {"point": "after_manual_test_plan", "priority": 50}, {"point": "after_doc_sync", "priority": 50}]`
  (recommended: all three — the second runs only when someone makes a manual test plan, the third
  keeps the test inventory folder current after the doc-sync).

If the plan may change after the 03b close (the 05 fix loop, a drift), a `cases` instance may
also be bound to a later anchor, e.g. `after_analyze` — say this only if the developer asks.

## 2. The Testmo project: `instance` and `project_id`

`instance`: the Testmo address, e.g. `https://yourcompany.testmo.net` (no `/api/...`).
`project_id`: the project's number (it is in the address of the project's pages in Testmo).

**For the linking** (`results` mode) the Testmo project's **Automation linking** must be on
(Testmo: the project's settings). Without it the results are uploaded but not linked — a
warning, not an error. Tell the developer.

## 3. `token_env` — the name of the secret

Only the variable NAME goes into the config. For the first instance propose
`TESTMO_<NN>_TOKEN` (the instance's sequence number), e.g. `TESTMO_05_TOKEN`. **For the second
instance propose the first instance's name** (the same token for both — this departs from the
usual `<INSTANCE>_<NN>_<NAME>` rule on purpose). Tell them where the value goes (do not ask
for it):

- locally: `.alespec-secrets/local.env` (git-ignored; create it if missing), one line: `TESTMO_05_TOKEN=...`
  (the token: Testmo, your profile, API access);
- on CI: the CI secret store under the same name; `TESTMO_TOKEN` is also accepted there.

## 4. `results` only: the uploader and the run

- `uploader` — `rest` (default; the plugin converts JUnit itself, no extra tool) or `cli` (the
  official Testmo CLI, `@testmo/testmo-cli@<cli_version>`, in a container: `runtime` `auto` =
  podman then docker, or `local` = `npx` on the machine). Recommend `rest`; `cli` only if the team
  already relies on the CLI's conversion.
- `milestone` — an existing milestone's name, or empty (default). A missing one is a warning.
- `rounds` — `all` (default: every round of the validation is its own run, the failed ones too) or `last` (only the last round);
- `source_prefix` — put before the Testmo source name (the test category: one source and one run per category, `unit`, `integration` …), e.g. the app name when several apps share a Testmo project;
  empty by default.
- `run_name` — default `{cycle} · {round}{suffix}`; placeholders `{cycle}`, `{round}`,
  `{suffix}`, `{cycle_dir}`, `{branch}`.

## 5. `cases` only: `template` and `folder_root`

- `template` — the case template's name, default `Case (steps)` (it must have a steps field; the
  check looks it up).
- `folder_root` — an optional parent folder above the cycle folders (e.g. the app name); empty by
  default.
- `inventory_folder` — the folder of the test inventory's `TI-NNN` cases, next to the cycle folders;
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
