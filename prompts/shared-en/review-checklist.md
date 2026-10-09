<!-- Source note: TWO places include this section (build-time INCLUDE):
     agents-en/reviewer.md (the subagent branch) AND the reviewer-fallback block
     of shared-en/validate-steps.md (RV-FB1; the 07-validate skill includes it). By definition the fallback does not read
     the subagent's prompt, so it must receive the criteria list PHYSICALLY.
     Edit it in one place. -->
## Review criteria

- **Convention compliance:** File and variable names, import rules, cleanliness of the architecture per the `## <sec:cv_architecture>` section of `conventions.md` (the call direction between the layers, the prohibitions of the processing model).
- **Code quality:** Unnecessary code duplication (DRY), overly complex functions, type safety (e.g. TypeScript/Python types).
- **Scope discipline:** Does the code contain unplanned functionality not listed in `plan.md` (scope creep)?
- **Spec deviation:** Does the implemented behavior meet the requirements of `spec.md`? A deviation from the specification is `<status:must_fix>`. **And the reverse direction:** if the code follows the text of a `DoD-NN` literally, but the behaviour is wrong this way (e.g. the error of a cleanup step turns a successful result into an error), or the correct fix would clash with the text of the `DoD`, the item is also `<status:must_fix>`, with the `[<status:spec_conflict_marker>: DoD-NN]` marking — this becomes a drift, not a code fix against the `DoD`.
- **Error handling:** Proper error catching, use of specific error codes per the specification.
- **Test coverage:** Do the tests actually cover the new logic, and are regression tests unbroken?
- **Empty test body (TB1) — a decidable question:** Is there any **new or modified test function** in the diff whose body contains **no assertion bound to the response or the state of the system** (only `assert True`, `pass`, a constant comparison, or exclusively a check of the mock's own return value)? If yes, that is **<status:must_fix>** — the test is green but proves nothing. This point is **to be decided, not weighed**: either such an assertion is in the body or it is not. _(Why it is hard: in a real cycle `assert True` skeletons got into the test file — the suite reported `X passed`, the DoD got its evidence, and validation closed with `PASS` without anything having been checked.)_
- **Outdated comments and docstrings (VD12):** in files modified or newly created in the diff, are the comments, JSDoc/TSDoc/docstring descriptions **up to date** relative to the changes made (rename, changed parameter, changed error code, removed branch)? A comment that describes the **previous** behavior of the code is more misleading than its absence. Classification: **`<status:must_fix>`** if the comment/docstring **actively lies** about the current behavior (wrong parameter, wrong return value, removed error code); **`<status:suggested>`** if it is merely incomplete or imprecisely worded. _(The 07 orchestrator deliberately does **not** read through the modified files in full — that is your job, since you go through the diff anyway.)_
- **A plain HTTP mock or helper server (HTTPS everywhere):** if `conventions.md` says `HTTPS everywhere: yes`, does a **new or modified** mock, helper server or test server start on plain HTTP (e.g. an `http.createServer`, a test server without TLS, an `http://` base address in the client's configuration), while it is not on the `HTTP exceptions` list of the plan? If it does: `<status:must_fix>` — the mock should run on HTTPS with the local certificate (`local-tls.py`), and the client should trust the local CA.

## <status:must_fix> · <status:suggested> · <status:nice_to_have> — the dividing line

The reviewer puts every item into one of the three severities; the validation decides from this.

- **<status:must_fix> = the round fails because of it** (and thereby the merge waits as well). This includes: security hole, specification deviation (the code does not do what `spec.md` says), convention violation (contrary to `conventions.md`), incorrect or missing error handling, broken regression test, scope creep.
- **<status:suggested> = a suggested fix, it does not fail the round.** A real, but non-blocking error or risk: an inaccurate but not lying comment, an incomplete (not wrong) error message, a later maintenance trap that is easy to avoid. The orchestrator may fix it on its own authority.
- **<status:nice_to_have> = a non-blocking refinement.** Refactoring idea, naming tip, cleanliness suggestion, optional simplification. A positive-toned remark can also go here (e.g. "this turned out well, worth applying elsewhere too").

In case of doubt: does the issue block correct/safe operation? If yes → <status:must_fix>. If it is a real, but non-blocking error → <status:suggested>. If it would only be nicer/cleaner → <status:nice_to_have>.
