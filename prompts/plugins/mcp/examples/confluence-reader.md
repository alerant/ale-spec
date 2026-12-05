# <instance> — MCP task (example: the cycle's given Confluence pages)

<!-- Example of an `mcp` instance's instructions.md. Copy it into `.alespec-plugins/<instance>/`,
     replace the <...> parts, and bind the instance to `cycle_open_sources` and / or
     `spec_sources` (the pages the developer gave for the cycle: an LLD, a requirement page).
     Suggested plugin_settings: "server": "atlassian", "tools": ["getConfluencePage"],
     "max_calls": 10, "skip_in_ci": true. Tool names differ between MCP servers: list the
     server's tools during the setup and use those. -->

## Task
Read the Confluence pages given for this cycle and write a faithful summary of each as a source
of the roadmap block (`cycle_open_sources`) or the spec (`spec_sources`).

## Which pages
Read `<cycle.dir>/cycle-sources.md`, the table `Confluence-oldalak` (English installs:
`Confluence pages`): columns URL, title, purpose, phase. Take every row (at `cycle_open_sources`
the rows of phase `01`; at `spec_sources` all rows). If the file or the table is missing, or the
table has no row, answer `SKIPPED` ("no Confluence page was given for the cycle").

## Arguments
- For each row, call the page tool with the page id taken from the URL (the number after
  `/pages/`); ask for the body as markdown when the tool offers it.
- With more rows than `max_calls`, read them in table order and stop at the limit.

## Reading the reply
- PASS when: every page (or every page up to the limit) was read. The summary goes to
  `confluence-sources.md` in the out_dir: one section per page with its title, URL, the row's
  purpose, and what the page says about it (requirements, decisions, interfaces, open questions),
  in the page's own terms; never add content the page does not hold.
- FAIL_FATAL when: no page could be read because of a tool error, login or access (the next step
  for a human in `instructions`).
- A single page that could not be read, or the `max_calls` limit reached, does not change the
  status: one `warnings` line each, with the URL.

## Stable item id
`cf-` + the page id (only used with FAIL_FATAL items).

## In CI
SKIPPED (`skip_in_ci: true`): the MCP login is personal and does not exist in CI.

## Report
Save every raw reply as `mcp-reply-<n>.md` and the summary as `confluence-sources.md`; list them
all in `reports`.
