<!--
  The PROJECT-LANGUAGE blocks of `input-from-next` (the send-back).
  The installer inlines this file at build time in place of the INCLUDE markers, by the
  chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/input-from-next.md#<anchor>`.
  The ANCHOR lines are NOT part of the inlined text, only delimiters.
  NOTE: do not put a comment-closing sequence into this leading note.
-->

<!-- ANCHOR:NX2-tetel-formatum -->
# Cycle NN: <title> — sent-back items

- [ ] N01 — source: 03b (test plan), YYYY-MM-DD · target phase: 02
  - **What is missing:**
    - there is no test case in the spec for `DoD-07`;
    - the expected result of `TS-12` cannot be decided ("runs successfully").
  - **References:** `DoD-07`, `TS-12`
  - **What the sender waits for:** the two test cases in the test specification of `spec.md`, with a concrete expected value.
  <!-- nx: 03b→02 batch=1 -->
- [x] N02 — source: 04 (task list), YYYY-MM-DD · target phase: 03a → incorporated: plan.md `[P-04]` (the run order of the migration)
  - **What is missing:**
    - `[P-04]` does not say whether the schema migration runs before or after the service starts.
  - **References:** `[P-04]`
  - **What the sender waits for:** the order in the `[P-04]` entry.
  <!-- nx: 04→03a batch=1 -->
<!-- ANCHOR:NX3-uzenet -->
**Sent back** — I found a gap in the document of an earlier phase that is not mine to fill:

- the file: [`<the target file>`](<path relative to the folder of the cycle>), the item: `Nnn`;
- why: <one sentence — what is missing, and why it is the target phase's business>;
- my phase stops here; my half-done document stays in the working tree — do not commit it and do not discard it, the phase-closing commit of the target phase carries it.

The target phase reopens its document, works the item in, closes it, and sends back here. The description of the target phase: <doc-link:`/as-write-spec`|skills-and-agents#as-write-spec> · <doc-link:`/as-write-code-plan`|skills-and-agents#as-write-code-plan> · <doc-link:`/as-write-test-plan`|skills-and-agents#as-write-test-plan> — the target phase's of them. *Run a `/clear` command, then the command of the target phase (one of the three, by the `target phase` field of the item):*

```
/as-write-spec cycle-NN-<cycle-name>
/as-write-code-plan input: @specs/cycle-NN-<cycle-name>
/as-write-test-plan input: @specs/cycle-NN-<cycle-name>
```
