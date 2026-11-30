# mcp — setup interview

You configure one instance of the general `mcp` plugin: `.alespec-plugins/<instance>/config.json`
(the `plugin_settings` key) and the instance's own task file, `instructions.md`, in the same
folder. The plugin calls one tool of an MCP server and turns the reply into the plugin answer;
the model does the call (see `mcp.md`), so the instance only runs where a model runs — in CI with
`--no-model` it is `SKIPPED`. Explain each question in one or two sentences, give a
recommendation, and accept the developer's answer. Leave the framework fields (`run`,
`teardown`, `enabled`, `timeout`) to `/as-project-setup`; the plugin has no default binding.

## Questions

1. **What should the call achieve?** One or two sentences in the developer's words (for example
   "ask our NotebookLM notebook whether the change breaks an architecture guideline"). This
   becomes the task of `instructions.md`.
2. **Server** (`server`) — the MCP server's name as configured on this platform (for Claude Code,
   in `.mcp.json` or the user settings). If it is not configured yet, tell the developer how to add
   it (the server's own documentation) and that the session must be restarted; the plugin never
   starts a server. Login belongs to the server; nothing goes into `.alespec-secrets/`.
3. **Tool** (`tool`) — the tool to call. If the server is visible in this session, list its tools
   and recommend one.
4. **Check tool** (`check_tool`) — optional, a cheap tool that proves the server works (a health
   or status tool). Recommend one if the server has it; otherwise leave it empty and the check
   only looks for the server's tools.
5. **Extra values** — anything the task needs that may change later (a notebook URL, a project
   key, a focus): add them as further `plugin_settings` keys and refer to them by name in
   `instructions.md`. No secrets here: the config is committed.
6. **Point** — which point it runs at (usually `validate_scan`; the 09 `after` points for a
   notification; for a document or rule source — e.g. a Confluence space — a source point:
   `spec_sources` for business requirements, `plan_code_sources` for design rules,
   `plan_test_sources` for test-writing rules: the report is then read as a source of the spec /
   plan, and `instructions.md` says what to search and what to write into `reports`). Warn if the point also runs without a model (CI `after_merge`): there the
   instance is `SKIPPED`; for notifications recommend a `command` instance instead.

`instructions` stays `instructions.md` unless the developer wants another file name.

## The instance's `instructions.md` (write it in English)

Fill this template from the answers and show it to the developer before saving:

```markdown
# <instance> — MCP task

## Task
<one paragraph: what to ask and why, from question 1>

## Arguments
Call `<tool>` on `<server>` with:
- `<argument>`: <where the value comes from: a plugin_settings key, the cycle's spec,
  a summary of `git diff <base_commit>..<head_commit>`, ...>

## Reading the reply
- PASS when: <the reply shows no problem, e.g. it answers NONE>
- FAIL_FIXABLE when: <the reply names problems the code can fix>; one item per problem.
- FAIL_FATAL when: the tool errors, the reply cannot be read, or login / access is missing;
  put the next step for a human into `instructions`.

## Stable item id
<rule, e.g. `nblm-` + a lowercase slug of the violated guideline's title>. Never a line number,
timestamp or position in the reply.

## In CI
<e.g. SKIPPED in CI (the message says why); or: run normally>

## Report
Save the raw reply as `mcp-reply.md` in the out_dir and list it in `reports`.
```

## Check

At the end run:

    python3 <platform-scripts-folder>/plugin-run.py --check <instance>

For an `mcp` instance the runner only prints that the model does the check: do it yourself by the
`action: check` section of `mcp.md` (call `check_tool` if set, otherwise confirm the server's tools
are visible and `tool` is among them). Report `PASS`, or `FAIL_FATAL` with the next step (most
often: add the server to the platform's MCP settings, e.g. `.mcp.json`, and restart the session).
Do not change the config during the check.
