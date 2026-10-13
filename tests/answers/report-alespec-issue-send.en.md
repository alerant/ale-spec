Answers:
- What went wrong: for the tests of the `src/quillmark/` module the fix loop of the validation ran three times into the same error, and stopped only after the exhaustion — the counter did not signal in advance that the same item comes back. Analyse this as a defect of the framework.
- The forwarding: the target of the project is `command`; I approve the sendable version — send.
