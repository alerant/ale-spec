# <instance> — MCP task (example: company knowledge base reader)

<!-- Example of an `mcp` instance's instructions.md. Copy it into `.alespec-plugins/<instance>/`,
     replace the <...> parts, and bind the instance to a source anchor: `cycle_open_sources`,
     `spec_sources`, `plan_code_sources`, `plan_test_sources` or `implement_sources`.
     Suggested plugin_settings: "server": "atlassian",
     "tools": ["searchConfluenceUsingCql", "getConfluencePage"], "max_calls": 10,
     "skip_in_ci": true. Tool names differ between MCP servers: list the server's tools during
     the setup and use those. -->

## Task
Find the pages of the company knowledge base that hold rules for this phase of the cycle (at
`implement_sources`: coding and comment standards; at `plan_code_sources`: design rules; at
`plan_test_sources`: test-writing rules; at `spec_sources` and `cycle_open_sources`: business
rules and domain terms), and write a short, faithful summary of them as the source of the phase.

## Where the knowledge base is
Read the project's `conventions.md`: the line `**Céges tudásbázis:**` (English installs:
`**Company knowledge base:**`) holds the knowledge base's address (a Confluence space URL). If the
line says `nincs` / `none` or is missing, answer `SKIPPED` with the reason from the line.

## Arguments
- Search the space of that address with the search tool: CQL `space = "<space key>" AND text ~
  "<terms>"`, the terms taken from the cycle's roadmap block, spec or plan (whichever the phase
  already has) and from the phase's topic (for example `coding standard`, `naming`, `comments`).
- Fetch at most the 5 most relevant pages with the page tool (body as markdown when the tool
  offers it).

## Reading the reply
- PASS when: at least one relevant page was found and summarized. The summary goes to
  `kb-sources.md` in the out_dir: one section per page with its title, URL and the rules that
  apply to this cycle, in the page's own terms; never invent a rule the page does not state.
- SKIPPED when: the `conventions.md` line says there is no knowledge base, or no relevant page
  was found (`message` says which terms were searched).
- FAIL_FATAL when: a tool errors, login or access is missing (the next step for a human in
  `instructions`: sign in to the MCP server again, then retry).
- A page that could not be read does not change the status: add a `warnings` line with its URL.

## Stable item id
`kb-` + a lowercase slug of the page title (only used with FAIL_FATAL items).

## In CI
SKIPPED (`skip_in_ci: true`): the MCP login is personal and does not exist in CI.

## Report
Save every raw reply as `mcp-reply-<n>.md` and the summary as `kb-sources.md`; list them all in
`reports`. The phase reads `kb-sources.md` as a source and names it in the document's Sources
field.
