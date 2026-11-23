<!-- Source note: the WRITE BOUNDARY of the planning phases — nothing outside the cycle
     folder (WB1), translating a file-change request into the plan (WB2), and the
     machine check of the boundary before the phase-closing commit (WB3). Included
     per anchor: `02`, `03a`, `03b`, `04` include the `#wb-rule` and `#wb-request`
     anchors next to the scope rules of the phase, and the `#wb-check` anchor right
     before the phase-closing commit block; `as-spec-fixer`, `as-plan-fixer`, `as-tasks-fixer`
     include only the `#wb-rule` anchor (the `05` loop runs the script itself after
     the fixers).
     The script is called by this block, not by the shared `phase-commit.md`: that one
     is also included by `07` and `manual-test-plan`, where the code commits of `06`
     would cause a false STOP.
     The user-facing sentences live in the anchors of `lang/write-boundary.md`.
     Edit it in one place. -->
<!-- ANCHOR:wb-rule -->
### Write boundary: nothing outside the cycle folder (WB1)

> **🔴 A planning phase writes only inside the cycle folder** (`specs/cycle-NN-<cycle-name>/`). Outside the folder you create, modify and delete **nothing**: source, configuration, template, script, `conventions.md`, `specs/test-conventions.md`, `docs-generated/`, roadmap, another cycle's folder — **not even when the user explicitly asks for it.** The job of planning is to put the change into the plan; carrying it out is the job of `06`.

- **The only exception belongs to `02` (in its fix mode, in `as-spec-fixer`, too):** it adds the `TMP-NN` removal row of the spec's temporary structures to the `## <sec:roadmap_removal_items>` table of `specs/roadmap.md` (together with the table skeleton if the table does not exist yet) — only the row of its own cycle. Every other part of the roadmap is forbidden for `02` too, and the whole roadmap for the other planning phases — **with one exception, for every phase:** appending an item meant for a later cycle to the `<sec:roadmap_input_from_prev>` subsection of the target cycle or to the `<sec:roadmap_input_future>` section (IP1, rule 5); you do not touch the existing text there either.
- **The exception of the convention request:** if the user asks for a change of `conventions.md` that is not part of the cycle but a project convention, and the request affects several sections or runs to several lines, you write the request into the gitignored `.alespec-requests/conventions-NN.md` request file (with the next free number), and give the `/as-project-setup request: <file>` command — you do not touch `conventions.md`. The folder is not tracked, the write boundary does not see it.
- **The exception of the secret protection:** if the phase-closing call stops on a tracked (or staged for the commit) private key, you ask **key by key** where it comes from — (a) a locally generated test / development key, (b) a key of a shared development environment, (c) a key of an external service —, and you name where it would go (from `git remote -v`: whether the remote is shared). For (b) and (c) you recommend taking it out of tracking (the file out of the commit, into `.gitignore`), and you write to the list only on the user's explicit, repeated yes. You write one new line into the `.alespec-env/secret-exceptions.txt` exception list (`<path> # <origin>: <the user's reason>` — in the user's words, not in your wording), and you commit it in the separate `chore` commit narrowed to the list, as the output says — only after the user's yes, and you change nothing else in the list. **The list lets only the framework's secret protection through** — not the platform's permission system, not the server's push protection, and not the git history: a real key stays in the history.
- **As a fixer agent** (in the analyze loop) the same boundary applies: if fixing an item would need a file outside the folder to change, you do not touch the file — you write the change into your own document (according to the rule of the phase, see below: WB2), and you name the file in the summary.
- **Why this strict:** the phase-closing commit commits only the cycle folder. A file rewritten outside the folder stays uncommitted in the working tree, nobody notices, and later it slips into the commit of an implementation task — while no plan, task or test knows about the change.

<!-- ANCHOR:wb-request -->
### If the user asks for a file change during planning (WB2)

A request like "let's rewrite the template too" or "the OpenShift config should have debug on as well" is, during planning, a **specification request**: it goes into the plan, not into the file. **You write it into your own document**, with the concrete content (what, in which file, to what):

| Phase | Where the request goes |
|---|---|
| `02` | as behaviour or as an acceptance criterion into `spec.md` if the request changes the behaviour of the system; if it is only a technical detail, into `plan-input-from-prev.md` (IP1) |
| `03a` | as a `[P-…]` entry in the `<sec:planned_changes>` section, with the mandatory `**<field:f_purpose>:**` line |
| `03b` | for a test artifact (test file, fixture, mock, seed data) as a `[P-…]` entry in the `<sec:planned_changes>` section; for any other file this belongs to the code plan — say so, and send it back to `03a` (`plan-input-from-next.md`, the send-back rule) |
| `04` | as a task in `tasks.md` if the plan already contains it (`[P-…]`); if not, this is a gap in the plan — say so, and send it back to `03a` (`plan-input-from-next.md`, the send-back rule) |

In your response say what you did — with this sentence, filling in the placeholders:

<!-- INCLUDE:lang/write-boundary.md#WB2-tervbe-irtam -->

**If it is not clear whether the request is part of the cycle** (it may belong to a later cycle, or the user is just thinking aloud), do not decide for them: ask, in a single question. If it belongs to a later cycle, it goes into the roadmap, by appending only (rule 5 of IP1); if it is a detailed item meant for the next cycle, into the `spec-input-for-upcoming.md` of your own cycle, with a one-line pointer into the roadmap (rule 8 of IP1).

**If the request affects `conventions.md`** (a gate setting, the threshold of the code analyzer, a test command), first you have its way decided with one question: <!-- INCLUDE:lang/conventions-redirect.md#ket-ut-kerdes --> **Part of the cycle** → it goes into the plan by the table above (updating `conventions.md` is part of the cycle: the plan records it, `06` carries it out), with the WB2 sentence. **A project convention** → you do not write it into the plan, you do not touch `conventions.md`, and your answer says: <!-- INCLUDE:lang/conventions-redirect.md#parancs --> You write the file of a long request by the exception of WB1.

<!-- ANCHOR:wb-check -->
### Checking the write boundary — part of the phase-closing commit (WB3)

The phase-closing call (`phase-commit.py`, in the template of the closing message) **checks the write boundary itself, before the commit** (`write-scope-check.py`; skipped on the No-VCS branch): it looks at the uncommitted changes of the working tree and at the cycle branch's own commits since the previous phase-closing commit (not at the commits brought in from the main branch), and it lists every path that falls outside the cycle folder and is not an allowed exception of the phase.

If it finds one, the call stops **with `exit 1`, without a commit**, with the file list (`VERDICT: OUTSIDE`) and the `Alap:` (base) line. The working tree may hold the user's own work too, so **you restore nothing on your own.** Ask about the listed files one by one, with this question:

  <!-- INCLUDE:lang/write-boundary.md#WB3-fajl-kerdes -->

- **The user's own change** → the file stays as it is; pass it with `--keep <file>` in the next call. The phase-closing commit does **not** take it.
- **Yours (the agent's)** → bring the file back to the state of the commit in the `Alap:` line (`git checkout <base> -- <file>`; if it did not exist there yet, delete it), and if the request belongs to the plan, write it in according to WB2. If the restored file had changed in one of your own commits earlier, pass it with `--add <file>`, so that the commit takes the restoration too.
- Once every file is decided, call the same `phase-commit.py` command again (with the `--keep` / `--add` additions). If the call gives `exit 2` (no git, wrong folder, the main branch cannot be resolved), print the error to the user and ask how to go on; do not silently step over it.
