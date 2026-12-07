<!-- Source note: the common rules of the question registers. `#questions-form` is the form
     of a question (every phase that records questions, and the document fixers);
     `#tasks-questions` is the "Handling open questions" section of 04-write-tasks, extracted
     so that the as-tasks-fixer subagent prompt can inline it too (BD14/b). -->
<!-- ANCHOR:questions-form -->
**The form of a question.** Every question is a **full interrogative sentence** (not a topic label and not a `DoD-NN`), with one sentence on **why it matters** (what depends on the answer), two or three options and **your proposal**, with a one-sentence reason — following the template below: the question and `Why it matters` in the head line, the options and the proposal below it, one per line, one level deeper. The proposal line names only its own letter; a comparison of the options goes into their own lines, not into the proposal's. One word is then enough for the user: `ok` = the proposal, `all ok` = the proposal for every open question, or the number and the letter (`Q02 b`). A free-text answer is valid too. An answered question gets `[x]`, its lines stay unchanged, a one-line summary goes to the end of the head line (`→ …`); `all ok` closes every open question with its own proposal.

```md
<!-- INCLUDE:lang/questions.md#questions-struktura -->
```

<!-- ANCHOR:questions-round -->
**The question round — order and soft cap.** You do not put the open questions one by one, but **in rounds**, **in order of impact**: first the ones about the scope, then security, then behaviour, finally the technical detail. In one round **at most 5** questions go in front of the user, with their full text, so that one message can answer them (`all ok`, or `Q02 b, Q04 ok`). For the remaining, low-impact points write a proposed default, and put them in front of the user **as assumptions**, for one itemised approval (according to the assumption rule of the phase) — the user approves an assumption, you do not decide it. If an answer opens a new, high-impact question, the next round may follow; there is no hard cap. **Only the user closes a question:** never mark one `[x]` with your own proposal — not even when the session looks non-interactive (a one-shot run, nobody seems to answer): write the round, stop, and wait for the answer.

<!-- ANCHOR:plan-assumptions -->
**Assumptions on the plan side.** For the low-impact technical points (a name, a default value, a limit, a library choice between two equal ones) write a proposed default, and add them as **one** `Qnn` question to `plan-questions.md`: the question is "Do you approve these technical defaults?", under it the items numbered, each with a one-sentence reason; proposal: all. The answer may be item by item (`all ok`, or "2 no, 60 s"); an item not approved becomes a new `Qnn`. There is no new plan section for this; the approved value goes to its place in the plan.

<!-- ANCHOR:tasks-questions -->
## Handling open questions (tasks-questions.md)

`tasks-questions.md` is the question register of the tasks phase, following the pattern of `spec-questions.md` / `plan-questions.md`. **Scope:** it is primarily used by the Fix mode (see below), when a task-level decision comes up; the normal 04 flow may also reference it if a question arises, instead of the usual "STOP and report" (e.g. an interruption-safe record when continuing in a new session).

**Structure** (if it does not exist yet, create it in the `specs/cycle-NN-<cycle-name>/` folder, with this heading, and the question list above under it):

```md
<!-- INCLUDE:lang/04-write-tasks.md#tasks-questions-cim -->
```

**Rules** (identical to the spec/plan question register):
- **One** question goes in front of the user at a time — wait for the answer.
- We **never delete** from the list — a closed question is marked with `[x]`, the decision stays.
- A new question goes to the end of the list with the next sequential `Qnn` number.
- **`tasks.md` status interaction:** if there is at least one open `[ ]` question in `tasks-questions.md`, `tasks.md` **cannot be** `<status:ready_for_implement>`. The status stays `<status:draft>` until every question is `[x]`. (In Fix mode, according to the `[analyze-loop]` marked equivalents — see below.)
