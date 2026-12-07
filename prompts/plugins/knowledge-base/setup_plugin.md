# knowledge-base — setup interview

You configure one instance of the `knowledge-base` plugin: `.alespec-plugins/<instance>/config.json`
(the `run` bindings and the `plugin_settings` key). The plugin reads the company knowledge base
and the cycle's given pages over an MCP server (Atlassian Confluence, Notion, SharePoint, a wiki —
any server with a search and a page-fetch tool) as the source of each phase, and reviews
the cycle's changes against the company standards; its task is built into the plugin's own rule
(`mcp.md`), so no task file is needed. The model does the calls, so the instance runs only where a
model runs — in CI it is `SKIPPED` (`skip_in_ci: true`). Explain each question in one or two
sentences, give a recommendation, and accept the developer's answer.

## Before the questions

Read `conventions.md`: the line `**Céges tudásbázis:**` / `**Company knowledge base:**` should
hold the knowledge base's URL. If it is missing or says `nincs` / `none`, recommend
`/as-project-setup references` first: without it the source anchors read only the cycle's given
pages (`cycle-sources.md`), and the review needs `standard_pages`.

## Questions

1. **Server** (`server`) — the MCP server's name as configured on this platform (for Atlassian:
   usually `atlassian`, for Notion `notion`; Claude Code: `.mcp.json` in the project root or the
   user settings; Copilot CLI: `.github/mcp.json` or `~/.copilot/mcp-config.json`). If it
   is not configured yet, tell the developer to add it by the server's own documentation, restart
   the session and sign in once with their own account (OAuth); the plugin never starts a server,
   and nothing goes into `.alespec-secrets/`.
2. **Tools** (`tools`) and **call limit** (`max_calls`) — if the server is visible in this
   session, list its tools and recommend the fewest that do the job: a search (e.g. a CQL search on Confluence)
   and a page fetch. `max_calls` default 10 (a retry counts); a reader of many given pages may
   need more. **Check tool** (`check_tool`) — optional, a cheap tool that proves the sign-in works.
3. **Where it runs** (`run`) — the default binding is the five source anchors and `validate_scan`:
   - `cycle_open_sources` (01: the cycle's given pages and the knowledge base for the roadmap block),
   - `spec_sources` (02: business rules, the given pages), `plan_code_sources` (03a: design rules),
     `plan_test_sources` (03b: test-writing rules), `implement_sources` (06: coding standards),
   - `validate_scan` (07: the review of the changes against the standards).
   Recommend keeping all six; drop the ones the knowledge base has nothing for. For the review
   recommend the framework field **`on_fatal: ask`** (a lost sign-in asks the developer instead of
   stopping the validation); write it into the config next to `run`.
4. **Standards for the review** (`standard_pages`) — optional list of page URLs holding the coding
   and comment standards. Recommend naming them when the developer knows them (a stable review);
   when empty the review searches the knowledge base.
5. **Project focus** (optional `instructions.md`) — search terms, spaces or pages to prefer,
   standards to stress. If the developer gives any, write a short English `instructions.md` into
   the instance folder (a `## Focus` list); otherwise write none.

`skip_in_ci` stays `true` unless the server has a non-personal login that CI also has.

## Check

At the end run:

    python3 <platform-scripts-folder>/plugin-run.py --check <instance>

For a `knowledge-base` instance the runner only prints that the model does the check: do it
yourself by the `action: check` section of the plugin's `mcp.md` (the settings, the
`conventions.md` line, `check_tool` if set, every tool of `tools` visible). Report `PASS`, or
`FAIL_FATAL` with the next step (most often: add the server to `.mcp.json`, restart the session,
sign in). Do not change the config during the check.
