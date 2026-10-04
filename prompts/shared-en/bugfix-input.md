<!-- Source note: the `bugfix-XX/` bug reports as an input (5.1). Inlined by
     the 02 and 03a skills. Edit it in one place. -->
**Bug-report input (`bugfix-XX/`).** If a `bugfix-*/bug-report.md` with the `<status:bugfix_recorded>` status stands in the folder of the cycle (written by `as-report-bug`), it is an **input** — there may be several, read all of them:

- **`02`** carries over the **behavior**: an acceptance criterion (`DoD-NN`) from the expected behavior, a test case in `<sec:test_specification>` from the reproducing test — this becomes the `[RED]` of the fix (`RED1`). The fix **restores** the existing contract; if it does change a contract after all, the rules of the version step and of the temporary structures apply.
- **`03a`** carries over the **realization**: the affected component, the faulty code path from the reproduction steps; the `<field:f_purpose>` line of the `[P-…]` entry references the bug report.
- **The trace of the incorporation:** the bug report is incorporated by the phase that reads it **first** — normally `02` —, which writes its **Status** field as `<status:bugfix_incorporated> (cycle-NN, <phase>)`, in its own phase-closing commit. If the status is already `<status:bugfix_incorporated>`, a later phase does not rewrite it — it uses the bug report as an input.
- **If your document is already done:** a `<status:bugfix_recorded>` bug report is a reason to reopen — its course is told by the section *If your document is already done: reopening on an open input* (RO1–RO4).
- You **do not touch** the files of the bug report (logs, screenshots) — they are evidence.
