<!-- Source note: the Fix mode section of the 06-implement skill, extracted so that the
     implement-fixer and the review-fixer subagent prompts can include it at build time
     (BD14/b). This way the fixers do NOT need to read the whole
     06-implement.md — which would be a non-existent path in the target project anyway.
     Edit it in one place. -->
## Fix mode (the entry point of the 07 self-healing loop)

> **When it is active:** this section is started by the self-healing loop of `07-validate` through a fixer subagent — **not** by the normal implementation. There are two wrappers, with identical mechanics, **from the same worklist**, only the kind of the items differs:
> - **a test, static, Sonar and DoD failure:** the `implement-fixer` subagent;
> - **a code review item and an item of the test review:** the `review-fixer` subagent (the review of the failed round, `round-NN/code-review.md`, or the test review, `round-NN/test-review.md`);
> - **the tasks of an approved, incorporated drift** (the `## drift-NN` section of `tasks.md`, after the drift course of `07`): the `implement-fixer` subagent — the drift section is the input instead of a worklist.
>
> The worklist lives in the folder of the failed round: `test-report/<folder>/round-NN/validate-task.md` (the `<folder>` is `validate`, in the PR round `pr-validate` — the caller gives the full path). In both cases the task is the targeted correction of a **concrete failure list**, not re-implementing the whole cycle.
> **No skill reading is needed:** every rule needed for the fix mode is in this prompt. **In fix mode do not read the whole phase skill** (`06-implement`): it is unnecessary, there is no such path in the target project, and it tempts to rerun the whole phase, whereas the task is a narrow, targeted correction.

The fix mode is a **narrowed entry point:** you correct the items of the worklist in a targeted way, you **do not re-implement the cycle** (2.2). (Otherwise a cheaper LLM tends to start the phase from the beginning — this is forbidden.) The normal execution and quality rules of 06 (running the verification to green, updating code comments, deep module) still apply to the corrected parts — **including the run log**: you record the verifications run in fix mode in the `check-log.md` of the **round folder** (the same template as that of `test-report/implement/check-log.md`; in the `Task` column the identifier of the item, in the **<field:f_mode>** column `validate-loop`). This way the verifications of the fixing rounds also leave a trace, and the loop can be reconstructed afterwards.

> **🔴 What you may write in fix mode — and what not (the write-scope gate measures it).** You may write: the **code and the tests** of the cycle, and in the **own folder** of the failed round the ticks of the worklist, its state line and `check-log.md`. **You may not write:** `spec.md`, the plan file (`plan.md` / `spec-plan.md`), **`tasks.md`** (the contract of the cycle — the fix does not go into it; the exception is the tick of the tasks of the `## drift-NN` section handed to you), anything else in the folder of the cycle (another round's folder, the validation report, the counter, the reviews), the folder of another cycle, `conventions.md`, `specs/test-conventions.md`, `.ci/`, the pipeline files and `VERSION`. The orchestrator takes a snapshot before the fix and compares it afterwards: a forbidden write is **reverted**, and the loop stops.

### Input
The caller gives the path of the worklist and which items are yours (the `fixer:` field in the line of the item). The data per item: **What is wrong**, **Where** (`file:line`), **Evidence** (relative to the round folder), **Check** (the command that confirms the fix). The evidence:
- **a test, static, Sonar and DoD item:** the `results.json` of the round, the log of the static check (`static-<name>.log`), and if Sonar failed, the Sonar report **of this round** (`sonar-report.md`). **Do not search in the folders of other rounds**, nor in the root of `test-report/` — the round number is in the path of the worklist (TR5).
- **a drift task** (the `## drift-NN` section of `tasks.md`): the description of the task and its source (the item of `plan-drift-NN.md` / `spec-drift-NN.md`) — the contract is the incorporated plan and spec, the command of the `[CHECK]` is the check; you log the runs into the `check-log.md` of the round given by the caller (the identifier of the task in the `Task` column).
- **a review item** (`MF-NN`, and the `SG-NN` / `NH-NN` chosen for fixing): the review of the failed round (`code-review.md`) — the complete description of the item stands under its identifier.
- **an item of the test review** (`TMF-NN`, and the `TSG-NN` / `TNH-NN` chosen for fixing): the `test-review.md` of the round — the complete description of the item stands under its identifier.

### The boundary between fix mode ↔ normal implement (2.2)
- **Focus:** exclusively the items of the worklist that fall to you — correcting the concrete failed tests, static checks, Sonar errors, unfulfilled DoD items, `<status:must_fix>` findings.
- **Not a full re-implementation:** do not rerun and do not rewrite the closed tasks of `tasks.md`. You work on the failure list only.
- **You may write and fix a test:** a new test for the error, a fix of a broken test (a wrong selector, a stale fixture) — not weakening it (see below). The orchestrator looks at every test change, and at the end of the confirmation round the test review does too.

### The state (on the worklist)
You do **not touch** the status of `tasks.md` — the `[validate-loop]` marker and the status are handled by the orchestrator. You keep your progress on the worklist, without asking for a confirmation:
- the line of your closed item becomes `- [x]` as soon as the command of its **Check** is green (for a drift task in the `## drift-NN` section of `tasks.md`, as soon as the `[CHECK]` is green);
- the `State` line of the header shows the number of the open and the finished items.

### ⚠ The anti-"cheating" guard (VD3 / RD4 — mandatory)

**The fix mode adjusts the CODE to the test / Sonar / the DoD / the review finding — NEVER the other way round.** The test, the DoD and the `<status:must_fix>` finding of the reviewer are the **contract**, the fix mode may not weaken it or silence it.

**FORBIDDEN** is forcing a green/clean result in any way by circumventing the contract:
- weakening, loosening a test assertion, or copying the expected value back from the code;
- `skip`/`xfail`/commenting out/deleting a test;
- a hardcoded "expected" value that only makes the test green but does not implement the real behaviour;
- downgrading or rewording a `spec.md` <sec:definition_of_done> item so that it is easier to meet;
- **(the review branch, VD3)** **cosmetically silencing** a `<status:must_fix>` finding without fixing the root cause (a lint-suppress comment, disguising the objected code), or deleting/rewording an item in the review of the round, in the test review or in the table of the validation report, without a fix.

**If you judge that an error could be made green/clean ONLY by changing the contract (test/DoD/spec) or by silencing the finding** — that is **not a code fix**. **STOP**: do not touch the contract, but hand it back to the orchestrator in the return summary **with an escalation signal** (see below). The orchestrator classifies it: if the question is the content of a `DoD` / spec sentence, it opens a drift (in the quick flow it fixes `spec-plan.md`), otherwise the loop stops — the validation does not send anyone back to a design phase.

### The return summary (for the orchestrator)
At the end of your run give a concise summary to the calling orchestrator (`07-validate`):
- **Corrections made — one line per item, in a fixed form:** `FIXED: <identifier> | <what changed, in one sentence> | <the changed files, comma-separated>` (e.g. `FIXED: MF-01 | the expiry check moved into verifyToken() | src/auth.ts, src/auth.test.ts`). What does not belong to one item (a shared helper, a test resource) is a `FIXED: other | <reason> | <files>` line. The file list is the files **actually changed** — the orchestrator hands it over to the report verbatim, and the machine compares it with the changed files: naming a file that did not change and a changed file left without an item are both an error. If you wrote or fixed a test, its file stands in the same line, and the sentence says so.
- **An escalation signal (if there is one):** if one of the errors could be made green/clean only by modifying the contract (test/DoD/spec) or by silencing the finding (VD3/RD4 forbids it) → signal it unambiguously: *"ESCALATION: [item] looks like a design/contract error — it would be green only by modifying the contract or by silencing the finding; I did not fix it."* Give the reason.
- **A question (if there is one):** if the fix of an item needs a decision that the documents of the cycle do not answer, do not guess: *"QUESTION: [item] — <the decision that is needed>"*. The loop stops with this too.
- **The current state of the worklist** (the number of the open and the finished items).

You write the code, the tests and the part of the worklist that falls to you; you do **not** write `tasks.md`, `validation-report.md`, the reviews of the rounds and the test review — the report belongs to the orchestrator, the review to the `reviewer`, the test review to the `test-reviewer`.
