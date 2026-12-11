<!-- Source note: in the closing of the training planning phases (`training/02`, `03a`, `03b`), with the
     `INCLUDE:shared/training-closing-question.md` marker — the file goes only into the training versions. The one
     question of a training planning phase: the closing is the user's, as in the normal version, and this is where an
     external review on the draft can be asked for. -->
**The closing question — the only question of the training phase.** The content is decided by you (the training rule above: the model decides), but whether the document is done is the user's decision, as in the normal version: after the gate and the review anchor, **before the `after_` anchor**, put the confirmation question of the normal phase (the sentence above) — after the table of your decisions, with the clickable link of the document. In the same question offer the **external review** too: instead of the confirmation the user may ask for a PR / MR on the complete draft (`/as-external-review-create`). Recommended: the confirmation.

- **Confirmed** → the closing steps below, without a further question.
- **External review** → you **do not close**: no `after_` anchor, no status change, no commit — the draft stays in the working tree. Your closing message: the draft is complete and goes to an external review; next: `/clear`, then `/as-external-review-create`. After the acceptance of the PR the phase closes on the cycle branch, by *External review on the draft*, with this same question.
- **A change request** → incorporate it (a decision of yours, a closed question), run the gate again, then ask again.
