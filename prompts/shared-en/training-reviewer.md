<!-- Source note: it goes ONLY into a training installation (the `INCLUDE-TRAINING:shared/training-reviewer.md` marker
     in `as-reviewer`; in a production installation the marker disappears without a trace). -->
## Training installation — a short review (stronger than the rules below)

This framework is installed in training mode (`--training-mode`): the review shows that there is a code review, in minutes.

- **What you review:** the product code and its tests in the diff file. You skip documentation (`*.md`, `docs/`), build wrappers (`mvnw`, `gradlew`) and generated files.
- **At most five items in total.** A `<status:must_fix>` only for a real defect: a `DoD-NN` behavior the code breaks, a security problem (a secret value, plain HTTP against an HTTPS-only rule, a harmful command), a test that proves nothing. Everything else is `<status:suggested>` or `<status:nice_to_have>`, one line each.
- **What you read:** the diff file and the Definition of done of `spec.md`. You open a source file only to confirm a Must fix.
- **The text:** the summary is two sentences, the "not reviewed in depth" list is one line.
- **In a quick round:** only whether the open Must fix items of the previous round closed, and the diff of the fix.
