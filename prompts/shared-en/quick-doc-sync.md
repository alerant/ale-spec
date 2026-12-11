<!-- Source note: the quick-flow's narrow doc-sync (QD1–QD8). The PASS path of validate-quick-flow
     includes it, before the closing commit. It does NOT copy the rules of the full 08-doc-sync:
     where they are the same, it refers to the section of the 08; edit it in one place. -->
### The narrow doc-sync — the quick-flow cycle's documentation (QD1–QD8)

The quick-flow and the bugfix quick-flow **update the generated documentation** at the end of the cycle as well — without it `docs-generated/` drifts away from reality, and the next cycle's spec works from a stale "current truth". This step is the **narrow, fast version** of the full `08-doc-sync`: without the planner subagent, without a `doc-sync-plan.md` and without a bootstrap, with the mechanical affectedness rule. **It runs only in the `validate` round folder** (the PR round and the fix loop of the dev test do not run it again).

- **QD1 — Prerequisite.** `docs-generated/system-overview.md` exists (because of the first-cycle guard it always does: the project's first cycle is a full cycle). If it still does not: **stop**, do not build documentation — the full `/as-doc-sync` is needed (a one-off bootstrap); this step can be run again afterwards.
- **QD2 — The cycle's own tests (outside the inventory).** The quick-flow adds **nothing** to the test inventory — no new item, no change. One call collects the cycle's new tests into the cycle folder:

  ```bash
  python3 <platform-scripts-mappa>/test-inventory-check.py --record-quick-flow specs/<the cycle folder>
  ```

  `quick-flow-tests.md` comes from the cycle's diff (a new test file as a whole, the new test methods of an inventoried file by name); **do not edit it by hand**. The inventory gate and the `08` of a later full cycle do not require them and do not take them in; in Testmo they are the cases of the `cycles/<cycle>/automated` folder (the Testmo plugin's `results` mode makes them at the end of the validation).
- **QD3 — The affected `docs-generated/` files.** For every file of `docs-generated/` (except `test-inventory/`) the mechanical affectedness rule of the `08` (DS24e): **affected** when the cycle's diff (`git diff --name-only <main branch>...HEAD`) moves a component, flow, endpoint or configuration that the file's header scope (DS17) declares as covered — you rewrite **only the affected sections** (the stale text replaced, not appended to), and raise the header's coverage marker to the cycle's id (`cycle-NN` / `cycle-NN.M`); **you do not touch an unaffected file**. The technical outline of `spec-plan.md` is the source of the intent, the code (`src/` or the project's code folders) is the primary truth. Rewording, "polishing", rewriting a whole file is **forbidden**. You touch `architecture.md` only if the diff affects it.
- **QD4 — `design-drift.md`.** If the implementation departs from a designed statement of `docs-generated/`, and this cycle does not resolve it by updating the documentation (e.g. a deliberate, temporary departure), a line among the open departures of `docs-generated/design-drift.md`, with the cycle's id. The deferring line "waits for the next full cycle" **is gone** — this step updates the docs.
- **QD5 — Folder index.** If a new file appeared in `docs-generated/`, `docs-generated/README.md` gets an index line (DS21 — the gate measures set equality).
- **QD6 — `specs/test-conventions.md`: one question.** The item-by-item promotion questions (the `08`'s TC12) do **not** run here. One question to the User, with context: *"Is there a test of this cycle whose run recipe (start, URL, test user, prerequisite) you would raise to project level in `specs/test-conventions.md`?"* — with a recommendation (default: none). On yes, you add the item self-contained by the `08`'s TC10–TC11 rule, and `tc8-gate-check.py` must be green.
- **QD7 — Gates, all green before the commit.**

  ```bash
  python3 <platform-scripts-mappa>/ds22-gate-check.py docs-generated/ --marker <cycle-NN> \
    --changed-file <every file changed in QD3> --spec-file specs/<the cycle folder>/spec-plan.md
  python3 <platform-scripts-mappa>/test-inventory-check.py
  ```

  (`tc8-gate-check.py` only after the yes of QD6.) On a failure you fix the items of the output (a missing index line, a marker not raised, a contract anchor that did not land), and the gate runs again. After the QD2 list the inventory gate does not require the cycle's own tests; if it still misses a test file, that file is not the cycle's (an earlier, uninventoried one): **do not take it in**, say so to the User, and recommend the `08` of the next full cycle.
- **QD8 — The `after_doc_sync` anchor** (the documentation's plugins — e.g. the Confluence publication, the Testmo `cases` mode):

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point after_doc_sync --cycle-dir specs/<the cycle folder>
  ```

  `exit 0` → on; `exit 2` → a human decides, no commit until then. The documentation's changes go into the closing commit of the validation (the changed tracked files; new files with `--add`).
