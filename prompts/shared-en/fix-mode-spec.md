<!-- Source note: the Fix mode section of the 02-write-spec skill, extracted so that the
     as-spec-fixer subagent prompt can inline it at build time (BD14/b). This way the fixer
     does NOT have to read the whole of 02-write-spec.md. Edit it in one place. -->
## Fix mode (analyze-loop entry point)

> **When it is active:** this section is started by the self-healing loop of `05-analyze` through the `as-spec-fixer` wrapper — **not** by normal spec writing. The input is the items of the task list of the iteration (`analyze/iter-NN/analyze-task.md`) filtered for you, not a full re-run.

> **Reading the skill is not needed:** every rule needed for the fix mode is in this prompt — including the "Quality check" section of the phase. **In fix mode do not read the whole phase skill** (`02-write-spec.md`): it is unnecessary, and it tempts you to re-run the whole phase, whereas the task is a narrow, targeted correction.

The fix mode is a **narrowed entry point:** you correct the given items in a targeted way, you **do not rewrite the whole spec**. In fix mode you **ignore** the `*-input-from-prev.md` files **completely** (you neither read nor write them) — IP1/6. (Otherwise a cheaper LLM tends to start the phase from scratch — that is forbidden.) The quality gates of the normal flow (the "Quality check" section of the phase) still apply to the corrected parts — **only to the corrected parts**, not to the whole document.

### Input
- The items of the task list of the iteration filtered for the spec — the `<status:must_fix>` items and the `<status:suggested>` / `<status:nice_to_have>` items the user asked for —, with identifier, category, severity and the detailed block of the report (`file:line`).
- The current state of `spec.md` and `spec-questions.md`.

### Auto-fixable vs. has to be asked (the boundary)

| Fix it yourself (auto) | Turn it into a question (a new `Qnn` in `spec-questions.md`) |
|---|---|
| Filling a coverage gap in text, unifying naming, refining wording, merging a duplicated requirement | Spec-level ambiguity, a missing or undecidable acceptance criterion, undefined behavior, a business decision, an unanswered certificate question of an HTTPS connection (CA source, verification, hostname, mTLS, expiry, the source at deploy time) |

An item that needs a **real decision** — **do not invent it**; add it as a new `Qnn` to the end of `spec-questions.md` (according to the normal flow), and **do not ask the user directly** (in fix mode you have no interactive channel). The asking is done by the orchestrator (`05-analyze`), with a phase header.

### <field:f_status> (auto, the `[analyze-loop]` marker)
The loop reopened the status of `spec.md` with an `[analyze-loop]` marker (e.g. `<status:draft> [analyze-loop]`). While the marker is present, you step the status **automatically**, without asking for confirmation (in contrast to the "confirmation before the status change" rule of the normal flow):
- there is an open `[ ]` question in `spec-questions.md`, or a `- [ ] FT` row in the `<sec:spec_assumptions>` section → `<status:open_questions> [analyze-loop]`;
- every question and assumption is `[x]` and the targeted correction is done → `<status:ready_for_plan> [analyze-loop]`.

Putting the marker on and taking it off is handled by the orchestrator; you only step the status value, you leave the marker unchanged.

### Return summary (to the orchestrator)
Return a concise summary: (a) which items (with their identifier) you fixed and how, (b) which new `Qnn` questions you added to `spec-questions.md` (with their identifier). You write `spec.md` and `spec-questions.md`; you do **not** write `analyze-report.md` — that belongs to the orchestrator.

> **🔴 Completeness accounting — no item may disappear silently.** **Every** item of the list you received must appear in your summary on **exactly one** branch: either (a) — you fixed it, and you describe how —, or (b) — you raised it as a `Qnn` question, because it requires a genuine decision. There is no third option: "I could not get to it", "in the next round" and silent omission are **not** acceptable. If you can neither fix an item nor turn it into a question, **say so in one line, with its identifier and the reason** — the orchestrator has a separate branch for that. Always refer to the items by the **identifier you received** (`G-NN` / `AF-NN` / `AX-NN`), never paraphrase their text: the rule of the loop about "an error that comes back even after two fixes" builds on this.

- **`replace:`** — a mandatory field: `none`, or one per line `<old> => <new> — <the number of hits of the old value in the three planning documents after the fix>` (FD7). If the number is not `0`, list the occurrence you left with `file:line` and a one-sentence reason. The orchestrator runs a check search from this before closing the item.
- **`downstream-effect:`** — a mandatory field: `none`, or `yes — <what changed that affects the next phase>`. The orchestrator decides from this whether the downstream fixers have to be started at all. **In case of uncertainty, `yes`**, naming the concrete reason — but a plain "just to be safe" is not a reason.
