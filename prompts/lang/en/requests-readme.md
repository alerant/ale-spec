> Generated file — the installer overwrites it on every run; put your own notes into another file.

# `.alespec-requests/` — change requests for `conventions.md`

This folder holds the **change requests** for the project convention (`conventions.md`) until `/as-project-setup` processes them. Its content **does not go into the repository**: `.gitignore` excludes it with the `.alespec-requests/*` rule, except `README.md`.

## What goes here

- `conventions-NN.md` — one request: which section (sections) it affects, what has to change in it, and why.
- `conventions-pending.md` — the proposal of `/as-project-setup` waiting for approval (the table, the date, the mode, the framework version and the `sha256` of `conventions.md`). The setup engine writes it (`setup-engine.py table`) and deletes it at the close; the entry of the phases signals it while it stands here.
- `setup-state.json` — the state of the setup engine (the answered questions, the section, the mode): an interrupted setup continues from here, without asking again. Deleted at the close (`setup-engine.py finish`).
- `setup-proposals.json` — the model's proposals for the questions that need judgement (repository survey, architecture, references, test conventions …), per question `{"value": …, "reason": …}`; the engine measures them against the schema and offers them as recommendations. Deleted at the close.

## Who writes it, who reads it

- **Written** by a phase (for example the spec or the plan writing) when the conversation shows that `conventions.md` should change, and the change is not part of the cycle but a project convention — but the request affects several sections, or runs to several lines. The phase itself does not touch `conventions.md`; it writes the request here, and gives a command to copy. You can edit it before you issue the command.
- **Read** by `/as-project-setup request: .alespec-requests/conventions-NN.md` (in Hungarian `kérés: …`): it opens only the affected sections, writes a proposed value from the request, with one approval.
- `/as-project-setup` **deletes** the file of the processed request at the end.

A short request affecting one section can go without a file: `/as-project-setup <section> <the request in one sentence>`.
