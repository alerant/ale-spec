# agent — setup interview

You configure one instance of the general `agent` plugin: `.alespec-plugins/<instance>/config.json`
(the `plugin_settings` key) and the instance's own task file, `instructions.md`, in the same
folder. At its point a read-only subagent does the task and writes the plugin answer (see
`agent.md`); it runs no commands, so it works from the cycle's diff and changed-file list (the
runner prepares them) and the cycle's files. The instance only runs where a model runs — in CI
with `--no-model` it is `SKIPPED`, and with `skip_in_ci: true` the runner skips it in every CI run
without calling the model. Explain each question in one or two sentences, give a
recommendation, and accept the developer's answer. Leave the framework fields (`run`, `teardown`,
`enabled`, `timeout`) to `/as-project-setup`; the plugin has no default binding.

## Questions

1. **What should the subagent check or produce?** One or two sentences in the developer's words
   (for example "measure the spec's acceptance criteria against the diff", "check that the
   changelog has an entry for the change"). This becomes the task of `instructions.md`.
2. **Subagent level** (`subagent`) — **required, there is no default**: `low`, `medium` or `high`.
   It selects one of the three pre-installed subagents, `as-plugin-agent-low` / `-medium` /
   `-high`; each platform maps it to its own model and effort. The trade-off: `low` is fast and
   cheap, enough for checklist-like tasks (an entry exists, a file is named); `medium` suits most
   review tasks over a normal diff; `high` is slow and costly, for judgement over a large diff or
   subtle criteria (acceptance criteria, security reasoning). Recommend `medium` unless the task
   clearly fits another level, and write the chosen value — never leave it empty.
3. **Outputs of commands** — the subagent cannot run commands. If the task needs a tool's output
   (coverage, a test log), set up a `command` instance with a smaller priority at the same point
   that writes it into its own out_dir, and name that file in `instructions.md`.
4. **Point** — usually `validate_scan` (problems go to the fix loop) or `after_validate`; for a
   document or rule source a source point (`cycle_open_sources`, `spec_sources`,
   `plan_code_sources`, `plan_test_sources`, `implement_sources` — the report becomes a source of
   the roadmap block, the spec, the plan or the coding). Warn if the point also runs without a
   model (CI `after_merge`): there the instance is `SKIPPED`.
5. **In CI** (`skip_in_ci`) — default `false`. Recommend `true` when the task needs something only
   the developer's session has (a personal MCP login, a question to the developer), or when a
   local run is enough: in a CI run the runner then answers `SKIPPED` without calling the model.
6. **When the task cannot be done on `validate_scan`** (`on_fatal`, a framework field written by
   `/as-project-setup`) — `stop` (default: validation stops) or `ask` (validation asks the
   developer: retry · continue without this check · stop). Recommend `ask` when the task depends on
   an outside source that may be down (a knowledge base, a wiki).

`instructions` stays `instructions.md` unless the developer wants another file name. No secrets:
the subagent gets none.

## The instance's `instructions.md` (write it in English)

Fill this template from the answers and show it to the developer before saving. The example is
the `acceptance-check` instance; replace the task for other uses.

```markdown
# <instance> — agent task

## Task
Measure the cycle's acceptance criteria against the change. Read the spec (`<cycle.dir>/spec.md`,
its acceptance criteria section) and the prepared `input/diff.patch` and `input/changed-files.txt`.
For every criterion decide: met (the diff implements it, with evidence), not met, or not
verifiable from the diff.

## Judging
- PASS when: every criterion is met or not verifiable from the diff (list those in the report).
- FAIL_FIXABLE when: a criterion is not met by the change; one item per criterion, the text names
  the criterion and what is missing, with file references.
- FAIL_FATAL when: the spec or its acceptance criteria cannot be found.

## Stable item id
`ac-` + the criterion's number or a lowercase slug of its title (e.g. `ac-3`, `ac-login-lockout`).

## In CI
Run normally (the runner skips it where there is no model).

## Report
Write `acceptance-report.md` in the out_dir: one row per criterion (criterion, verdict,
evidence) and list it in `reports`.
```

## Check

At the end run:

    python3 <platform-scripts-folder>/plugin-run.py --check <instance>

For an `agent` instance the runner only prints that the model does the check: do it yourself by the
`action: check` section of `agent.md` (the config exists, `subagent` is low / medium / high, the
instructions file exists and is not empty). Report `PASS`, or `FAIL_FATAL` with what is missing.
Do not change the config during the check.
