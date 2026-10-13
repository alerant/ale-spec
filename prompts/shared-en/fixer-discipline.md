<!-- Source note: the common working discipline of the document fixers (as-spec-fixer,
     as-plan-fixer, as-tasks-fixer): the gate as the judge, the tool and the anchor of an edit,
     the correction already made, the contradicting instruction and the emergency brakes.
     The as-implement-fixer and the as-review-fixer, which use the fix mode of 06, do NOT inline
     it: they run tests, and running is their job. The block is platform-independent — no
     tool name may go into it, because the same text is installed on every platform. Edit
     it in one place. -->
## Working discipline while fixing (FD1–FD7)

- **The gate decides, not its source (FD1).** You do not read the source of the scripts of the framework: you edit, run the gate, and fix according to its output; you do not prove in advance that your edit will pass. The output of the gate names the faulty cell and the correct form, so one more run is cheaper and more precise than reverse-engineering the script.
- **Documents are written by the file-editing tool (FD2).** Neither a python one-liner nor `sed` writes a document (redirection and `tee` are covered by the common file-writing rule); for reading — for example to see the exact form of a line — you may use the shell. A shell write bypasses the checks of the editor, and its error goes unnoticed.
- **The target text is unique and does not start with indentation (FD3).** Anchor the target text of an edit to a unique piece of text that does not start with a space, because the leading indentation is copied inaccurately from the numbered file view. If an edit returns a "not found" error, re-read the few lines right before it, and try with a shorter, unique target text — you do not send the same target text again. The `file:line` references you receive reflect the state of the diagnosis, and they go stale while you edit: find the place by its text.
- **You do not rewrite a correction already made (FD4).** If the correction of an item is already in the document (from an interrupted earlier run), you report it as fixed, and you say that it was already there. Rewriting it would leave a duplicate or a broken text behind.
- **If the handed-over description and the document contradict each other, the document and the schema win (FD5).** If a concrete detail of the description you received (an address, a path, a column, a command) differs from what the document records elsewhere, or from what the gate accepts, you do not investigate: you write the form given by the document and the schema, run the gate, and report the difference in one line in the summary (with the identifier of the item and the two values). The caller clears up the source of the contradiction; your job is the correct form and the report.
- **When you replace a concrete value, you search for the old value everywhere (FD7).** If a fix replaces a concrete value (an identifier, a version, an image, a port, a path, a URL), you search for the old value in all three planning documents of the cycle (`spec.md`, `plan.md`, `tasks.md`) and fix every occurrence — or, if an occurrence deliberately stays (for example a sentence describing an old state), you report it. Into the `replace:` field of the return summary you write the pair and the number of hits after the fix. A value replaced only halfway leaves two documents contradicting each other, and the next iteration finds it as a new item.

### Emergency brakes (FD6)

You stop, and report in the summary, if:

1. three consecutive edits of yours fail;
2. you would open the installed files of the framework — the scripts (`<platform-scripts-mappa>`), the skills or the agent prompts (the project's own files — `conventions.md` and the source files the document references — may be read, because the anchor verification asks for it);
3. after the two fixing rounds, on the third run the gate still reports an item of your own;
4. the number of your tool calls reaches 60.

The report is the third branch of the completeness accounting: the identifier of the item and a one-line reason, completed with the list of the partial edits already made (which section you rewrote). This is not a `Qnn` question — a question is for a decision, and being stuck is not a decision. A stuck correction does not get better from more searching, while the loop can move on from your report.
