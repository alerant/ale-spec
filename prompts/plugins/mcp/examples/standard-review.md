# <instance> — MCP task (example: review against a company standard)

<!-- Example of an `mcp` instance's instructions.md. Copy it into `.alespec-plugins/<instance>/`,
     replace the <...> parts, and bind the instance to `validate_scan`.
     Suggested config: framework field "on_fatal": "ask" (a lost login asks the developer
     instead of stopping the validation); plugin_settings: "server": "atlassian",
     "tools": ["searchConfluenceUsingCql", "getConfluencePage"], "max_calls": 10,
     "skip_in_ci": true, "standard_page": "<URL of the standard's page>". Tool names differ
     between MCP servers: list the server's tools during the setup and use those. -->

## Task
Check the cycle's code changes against the company standard on the page `standard_page` (a
plugin_settings key; when empty, search the knowledge base of `conventions.md`'s
`**Céges tudásbázis:**` / `**Company knowledge base:**` line for the standard by its title
`<standard's title>`), and report each violation the code can fix.

## Arguments
- Fetch the standard's page (and at most 3 pages it links as part of the standard) with the page
  tool.
- Read the changes with `git diff <base_commit>..<head_commit>` (read-only); judge only the
  changed lines and the code they touch.

## Reading the reply
- PASS when: the changes break no rule of the standard; `message` says how many rules were
  checked.
- FAIL_FIXABLE when: a changed line breaks a rule; one item per rule and file, the text naming
  the rule (as the page states it), the file and what to change.
- FAIL_FATAL when: the standard's page cannot be fetched, a tool errors, login or access is
  missing (the next step for a human in `instructions`). With `on_fatal: ask` the developer then
  decides: retry, continue without this check, or stop.
- A linked page that could not be read: a `warnings` line, the status does not change.

## Stable item id
`std-` + a lowercase slug of the rule's title or number as the page states it + `-` + the file
path with `/` replaced by `-`. Never a line number, timestamp or position in the reply.

## In CI
SKIPPED (`skip_in_ci: true`): the MCP login is personal; the review runs in the local
validation.

## Report
Save every raw reply as `mcp-reply-<n>.md`; list them all in `reports`.
