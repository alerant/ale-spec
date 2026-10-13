<!--
  SHARED "lists one item per line" rule (LS1) — for the skills and agents that write markdown
  into the folder of the cycle. This is NOT a standalone skill/agent but a shared text block that
  the installer (install-helper.py) inlines at build time into the installed version of the
  referencing skill / agent (in place of the `INCLUDE:shared/list-format.md` marker).
  Referenced by: 01, 02, 03a, 03b, 04, 05, 06, 07, 08, 09-merge-deploy-test, manual-test-plan,
  report-bug, validate-quick-flow; as-reviewer, as-test-reviewer, as-doc-sync-planner,
  as-spec-fixer, as-plan-fixer, as-tasks-fixer. The check: list-format-check.py (phase-commit.py
  calls it before the phase-closing commit). It has no frontmatter: its content is copied verbatim.
-->

> **Lists one item per line (LS1).** In a document written into the folder of the cycle (spec, plan, task list, question and hand-over file, drift, report, plan note), a list — two or more items, steps, cases or alternatives of equal rank — is **always a list with one item per line**: numbered (`1.`) if the order matters, otherwise `-`. A `(1) … (2) …`, `(a) … (b) …` or `1) … 2) …` written into one paragraph must not stand. The lead-in sentence can stay, the items go below it, one level deeper. In a table cell, where a list cannot stand, `<br>` separates the items, one item per line; if the cell is still long, the details go below the table, with a reference in the cell.
>
> ❌ `**Level:** four levels: (1) unit for the pure functions, (2) integration with the real database, (3) e2e on the deployed instance, (4) a manual check before the release.`
>
> ✅
> ```md
> **Level:** four levels:
>   1. unit for the pure functions;
>   2. integration with the real database;
>   3. e2e on the deployed instance;
>   4. a manual check before the release.
> ```
>
> The phase-closing commit (`phase-commit.py`) stops on a list written into one line in the new lines of the document, and prints the lines: break them into a list with one item per line, and call it again.
