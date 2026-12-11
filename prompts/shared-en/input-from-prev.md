<!--
  SHARED description of the HANDOVER BETWEEN PHASES (`*-input-from-prev.md`) — IP1.
  This is NOT a standalone skill/agent, but a shared text block that the installer
  (install-helper.py) embeds INLINE at build time into the installed version of the
  referencing skill (in place of the `INCLUDE:shared/input-from-prev.md` marker).
  Referenced by: 01-add-cycles, 02-write-spec, 03a-write-code-plan, 03b-write-test-plan, 04-write-tasks,
  07-validate. The quick-flow does NOT (it is three-phase and runs in one context); its
  phase 1 handles the items of `spec-input-for-upcoming.md` by its own rule.
  The skill writes its own, phase-specific part AROUND the marker (what it reads,
  which files it may write) — this block contains only the shared rules.
  It has no frontmatter: its content is copied in verbatim. Edit it here.
-->

**What it is for (IP1):** in a phase, information often surfaces that is **valuable but does not belong there** — too technical, too detailed, or simply the business of the next phase. So far the skills instructed to **delete** it (e.g. 02: "if a sentence names a technology, a file name, a function → that belongs in the plan, delete it from the spec"), that is, the information was lost. These files give it a destination instead of the bin. These files carry forward; backwards — when a later planning phase finds a gap in the document of an earlier phase — the channel is `*-input-from-next.md` (the send-back rule), not these.

**The files** — all in the folder of the cycle (`specs/cycle-NN-<cycle-name>/`):

| File | Who may write it | Who consumes it |
|---|---|---|
| `spec-input-from-prev.md` | 01-add-cycles | **02**-write-spec |
| `plan-input-from-prev.md` | 01, 02 | **03**-write-plan |
| `tasks-input-from-prev.md` | 02, 03 | **04**-write-tasks |
| `validate-input-from-prev.md` | 03, 04 | **07**-validate |
| `implement-input-from-prev.md` — only in a **training installation**: the `<status:must_fix>` items the analysis left open | the training **05**-analyze (with a training acceptance) | **06**-implement |
| the `<sec:roadmap_input_from_prev>` subsection of the entry of the target cycle in the roadmap (or the `<sec:roadmap_input_future>` section) — an item meant for a **later cycle** (rule 5) | any phase (planning, `06`, `07`), by appending only | **02** of the target cycle; the items of `<sec:roadmap_input_future>` are assigned by **01**-add-cycles |
| `spec-input-for-upcoming.md` — a detail-rich item meant for the **next cycle** (rule 8); in the folder of the **own** cycle | any phase of the cycle (planning, `06`, `07`), appended to the end of the file only | when the next cycle is taken up, **01**-add-cycles (or phase 1 of quick-flow) takes it over into the `spec-input-from-prev.md` of the new cycle; if the next cycle had already been taken up, its **02** follows the roadmap pointer |

**One phase may write into several files** in the same run, if the information has to be spread out (e.g. a technical detail coming up in 02 goes into the `plan-input`, and the testing prerequisite following from it goes into the `validate-input`).

> **06-implement** deliberately does **not** get such a file: it reads `plan.md` and `tasks.md` anyway, so an implementation detail belongs there, not into a separate channel. The single exception is the training installation: there the training `05` hands over the `<status:must_fix>` items left open in `implement-input-from-prev.md`. A detailed item meant for the next cycle, however, it writes into `spec-input-for-upcoming.md` (rule 8).

**Item format** (a checkbox list, following the pattern of the question files):

```md
<!-- INCLUDE:lang/input-from-prev.md#IP1-tetel-formatum -->
```

**Rules:**

1. **We never delete.** A closed item is marked with `[x]`, and a one-line note is written next to it (`→ incorporated: <where>` or `→ rejected: <why>`). The text and the decision stay.
2. **It does not block** — in contrast to the open questions of `*-questions.md`, an open `[ ]` item **does not stop** the phase along the way. **But no open item may remain when the phase is closed:** it is a mandatory point of the quality check that every item is either **incorporated** or **explicitly dropped with a justification**. Silently stepping over it is forbidden.
3. **It does not ask.** The boundary towards `*-questions.md`: a **question** = "I do not know, you decide"; the **input-from-prev** = "I do know, but it does not belong here". If an item **also** is a question to be decided, then raise it as a question in the `*-questions.md` of your own phase — the input file only hands over, it does not ask.
4. **Do not create an empty skeleton.** The file **comes into existence only** if there is something to write into it — this applies to all four, `spec-input-from-prev.md` included. If there is no information to hand over, the file should not exist — the consuming phase does not treat its absence as an error (it knows about the channel from the text of the skill, not from the presence of the file).
   > **An empty skeleton is not a call to fill it in:** if there is no item to hand over, the list should stay empty — do not invent items so that "the file is not empty".
5. **What belongs not into the next phase but into a later CYCLE** (except a **detail-rich** item meant for the next cycle — rule 8) (or an item we postpone to the next cycle) goes **into the roadmap at once**, **by appending only**, naming the source cycle and phase: into the `### <sec:roadmap_input_from_prev>` subsection of the entry of the target cycle (if it does not exist yet, the appending creates it at the end of the entry); if the target cycle is not in the roadmap yet, into the `## <sec:roadmap_input_future>` section at the end of the roadmap — that is assigned by `01-add-cycles` when it adds the cycle. This is the only roadmap write allowed to every phase (the exception of the write boundary; `write-scope-check.py` allows only appending and the closing of an existing item — `[x]` + a note, the text unchanged). `02` of the target cycle reads the subsection of the entry as input. Format:

   ```md
   <!-- INCLUDE:lang/input-from-prev.md#IP5-kesobbi-ciklus-formatum -->
   ```

   Only information meant for the further phases of the **current cycle** goes into the four handover files. A roadmap input item is not deleted when closed either (rule 1), and it may stay open when the phase closes — its owner is `02` of the target cycle, and until the assignment `01`. (The `later-cycles-input.md` files of older cycles are still assigned by `01`; no new item goes there.)

   **One item, one place.** An item that comes from an earlier cycle has one single place: the `### <sec:roadmap_input_from_prev>` subsection of the roadmap entry of the target cycle — `01` does not copy it into the handover files (not into `spec-input-from-prev.md` either). `02` of the target cycle decides when processing it: behaviour goes into `spec.md` (`→ incorporated: …`); a technical detail goes into `plan-input-from-prev.md`, and it closes the roadmap item with `[x] → handed on: plan-input-from-prev.md`.
6. **The self-healing loops (the fix modes of 05/07/09) ignore these files completely** — they neither read nor write them. The fix mode is a targeted correction for a `<status:must_fix>` list; re-running the handover mechanism there would only be cost and noise. (The **read-only diagnosis** of 05 is a separate matter: it does report if an item was left open — see the 05 skill.)
7. **Do not rewrite the artifact of another phase.** If a plan-level detail comes up in 02, you write it into `plan-input-from-prev.md` — **not** into `plan.md` (which does not even exist yet, or is not managed by your phase).
8. **A detailed item meant for the next cycle — `spec-input-for-upcoming.md`.** If an item is meant for the **next** cycle and carries more concrete data than one sentence (a field list, an error case matrix, an example request / response, a verbatim constraint of the user), one roadmap line would lose its detail. Then:
   - **The only place of the detail** is the `spec-input-for-upcoming.md` of the folder of the **own** cycle: you append it **to the end of the file**, in the format below (a checkbox, naming the source cycle and phase), and **only if it is not in it yet** — a match of content, not of text; you do not rewrite an existing item. It comes into existence only with an item (rule 4). `06` and `07` write this file too.
   - **A one-line pointer goes into the roadmap**, by appending only — it does **not repeat** the detail, it only names the topic and the file. First check whether `01` has already taken up the next cycle (`NN+1`: its entry is in the roadmap, or its folder / branch exists): if so, and its `spec.md` is not approved yet, the pointer goes into the `### <sec:roadmap_input_from_prev>` subsection of its entry; otherwise (not taken up yet, or its `02` has already closed) into the `## <sec:roadmap_input_future>` section.
   - A **short** item that fits into one sentence, and an item meant **not for the next** but for a later cycle, stay on the route of rule 5.
   - **Taking over and closing.** When a new cycle is taken up, `01` takes the items over into the `spec-input-from-prev.md` of the new cycle (first from the file of the previous cycle, then as a safety net every open item of every other `specs/cycle-*/spec-input-for-upcoming.md` — except one whose pointer stands open in the `### <sec:roadmap_input_from_prev>` subsection of an already taken-up cycle: that one belongs to that cycle); if the next cycle had already been taken up, its `02` follows the pointer and works directly from the source file; phase 1 of quick-flow asks. Whoever takes over, hands on or processes the item **closes it in the source** (`[x] … → taken over: …` / `→ handed on: …` / `→ incorporated: …` / `→ discarded: …`), and the roadmap pointer the same way. This is the only write **in the folder of another cycle**: only closing an existing item, the text unchanged — `write-scope-check.py` sees every other change as a violation.
   - When the source phase closes, the item may stay open (an exception to rule 2) — its owner is the one who takes it over.

   Format (the file and the roadmap pointer):

   ```md
   <!-- INCLUDE:lang/input-from-prev.md#IP8-kovetkezo-ciklus-formatum -->
   ```
