<!--
  The shared, project-language text of the CONVENTION REQUEST: what a phase says when a
  change of `conventions.md` comes up, but the phase may not write the file. Both anchors
  are ONE paragraph, so they can be included inline too (in a list item, a table cell).
  `#ket-ut-kerdes`: the question of a planning phase (part of the cycle, or a project convention);
  `#parancs`: the `/as-project-setup` command to copy, with the section words and the request file.
  Included by: `write-boundary` (WB2), `05`, `06`, `07`, `08`, `small-change`, `brainstorm`,
  `report-alespec-issue`; the quick-flow, because of its size limit, in one sentence, without the block.
  Edit it in one place. WARNING: no comment-closing sequence may go into this leading note.
-->
<!-- ANCHOR:ket-ut-kerdes -->
*"Should this change of `conventions.md` be part of the cycle (it moves together with the code of the cycle — the plan records it, the implementation carries it out), or a project convention (`/as-project-setup` changes it, independently of the cycle)? Recommendation: <part of the cycle if the code of the cycle brings it — a new report row, a new test category —; otherwise a project convention> — because <one sentence>."*
<!-- ANCHOR:parancs -->
*"I do not touch `conventions.md` here — the project convention is changed by `/as-project-setup`. Issue (after the phase is closed, with `/clear` or in a new session): `/as-project-setup <section> <the request in one sentence>`, where `<section>` is the word of the affected section: `architecture` · `test-report` · `review-and-merge` · `deploy` · `notification` · `https` · `issue-report` · `versioning` · `references` · `support-code` · `code-analysis` · `sonar` · `static-checks`. For a longer request affecting several sections I wrote the request into the `.alespec-requests/conventions-NN.md` file, and the command is: `/as-project-setup request: .alespec-requests/conventions-NN.md`."*
