<!-- Source note: it goes ONLY into a training installation (the `INCLUDE-TRAINING:shared/training-fixer.md` marker
     in `as-implement-fixer` and `as-review-fixer`; in a production installation the marker disappears without a trace). -->
## Training installation — a light fix (stronger than the Fix mode below)

This framework is installed in training mode (`--training-mode`): the fix shows the self-fixing, in a few minutes.

- **Only the items of the work list** (`validate-task.md`), only in the files they name or their fix obviously needs (a build file, a configuration file, a test of the cycle).
- **You do not read** `plan.md`, `tasks.md`, the phase skill or the whole spec: the line of the item and its evidence are enough.
- **One verification:** the `check` line of the item, or the fast test command. You do not run the heavy tests, a full build or `verify`, unless the check of the item says so.
- **You do not write** `check-log.md`, and you do not tick `tasks.md`.
- **One pass:** a fix you cannot finish in a few edits → `ESCALATION`, and the item stays open (the training acceptance carries it).
- **A coverage item:** the FAST test command must write the report (Maven: the JaCoCo `report` goal bound to the `test` phase), and `sonar-project.properties` gets the report path and the split of the sources and the tests (`sonar.sources`, `sonar.tests`, `sonar.java.binaries`) — the scanner CLI does not read the `sonar.*` properties of the build file.
- **The return summary:** one `FIXED: <the id of the work list, verbatim> | <what changed> | <the files>` line per item (and an `ESCALATION:` / `QUESTION:` line, if there is one) — nothing else.
