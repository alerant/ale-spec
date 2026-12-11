<!-- Source note: goes into the stop branch of the training `07-validate` and `validate-quick-flow` with `INCLUDE`, and
     into the stop branch of `09` and `09b` with `INCLUDE-TRAINING` (in a normal installation the marker vanishes there). -->
**Training installation — a stopped validation can be closed.** In this installation the stop is not the end of the line. If the failure description is there (`failed-validation.py check` is green), and you are not running in the CI (`AS_CI_RUN` is not set — in the CI there is no question and no acceptance), ask this question, with a recommendation:

> *"In training mode the cycle can be closed even so: the failure description stays, the report stays `FAIL (stopped)`, the cycle goes on with a training acceptance. Shall I close it? Recommended: yes."*

- **Yes** → the record (at the root of the round folder, `training-accept.json`, `stopped: true`):
  ```bash
  python3 <platform-scripts-mappa>/training-accept.py specs/cycle-NN-<cycle-name> --folder <val-folder> \
    --stopped --failure specs/cycle-NN-<cycle-name>/test-report/<val-folder>/failed-validation-NN.md \
    --reason "<the reason of the stop, one sentence>" --timestamp "<YYYY-MM-DD HH:MM>"
  ```
  You do **not** close the failure description. The closing gate, the phase close, the script of the PR round and `/as-cycle-status` see the record through the common reader: the ✗ lines are ⚠ warnings, the status line: "closed with a training acceptance (the validation stopped)". The `<val-folder>` is the round folder: in the validating skill the one from the caller, in `09` `dev-test`, in `09b` `pr-validate`. The calling skill gives the continuation below.
- **No** → the stop by the steps below, unchanged.

If the record is already there (the validating skill asked the question, and the answer was yes — `training-accept.py … --folder <val-folder> --show`), you do not ask again: the continuation is that of the yes branch.
