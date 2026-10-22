<!--
  SHARED description of the PHASE-CLOSING COMMIT (02/03/04 — artifact-writing phases,
  05/07 — self-healing loop phases).
  This is NOT a standalone skill/agent, but a shared text block that the installer
  (install-helper.py) embeds INLINE at build time into the installed version of the
  referencing skill (in place of the `INCLUDE:shared/phase-commit.md` marker).
  Referenced by: 02-write-spec, 03a-write-code-plan, 03b-write-test-plan, 04-write-tasks, 05-analyze, 07-validate.
  The skill declares its own `<PHASE-TAG>` (e.g. `02-spec`) and the closing status
  BEFORE the marker — this block contains only the shared, mandatory procedure.
  It has no frontmatter: its content is copied in verbatim. Edit it here.
  Closing is one `phase-commit.py` call (the phase table lives in the script); the script
  checks the write boundary itself by the table, the WB3 question rule stands in `write-boundary.md`.
-->

### Phase-closing commit (a mandatory step)

> **A phase is not done because the status changes, but because the status change is COMMITTED.** After the user's "done / go ahead / yes" confirmation, writing the status and the commit are **a single, uninterruptible pair of steps** — do not ask, do not wait, do not start other work in between.

> **In loop phases (05-analyze, 07-validate)** the same rule applies, with one addition: there is **no** intermediate commit **during** the loop, the phase-closing commit happens **once**, when the loop is closed — but it is **mandatory on every closing branch**, without exception: PASS, giving up at `max X` / a 3-attempt STOP, escalation upwards (e.g. back to 03), a Quality Gate failure. There is no outcome that returns control to the user without a commit.

**Order (exactly this, without skipping):**

1. **Rewriting the <field:f_status>** in the artifact (to the closing status of the phase). **In a loop phase (05, 07)** this includes writing the status of the report/log and settling the `[analyze-loop]` / `[validate-loop]` marker, by the rule of the given closing branch.
2. **One single call — the `phase-commit.py` command of the phase's closing message** (it stands in the template of the closing message, with the exact `--phase` value of the phase):

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase <phase> --cycle specs/cycle-NN-<cycle-name> [--result stop --failure-description <path>]
   ```

   The script works in this order: in a No-VCS project there is no commit (only the closing tail); the write-boundary check, where the phase asks for it (below, WB3); secret protection (`secrets-check.py`); the generated `cycle-status.md`; staging by the phase table and the commit with the exact message, **on the branch of the cycle** (on the main branch it stops); a self-check (`git log -1`, the staged paths are clean); finally the closing tail (`phase-close.py`: the commit line, the link to the description of the next step, the `/clear`, the command). **What it commits, the script knows**; what only you know (the name of a new file), you give with `--add <file>`. There is no `git add .`, and no manual `git commit` to close the phase.
3. **The exit code:**
   - **`0`** → the output is the end of the closing message: pass it on **verbatim**, nothing after it.
   - **`1`** → **STOP, without a commit.** The output says why, with the recommended step and the command: a file outside the folder of the cycle (`OUTSIDE` — below, WB3: you ask file by file, `--keep` or a restore, then a new call); the secret protection (for a tracked private key you ask file by file where it comes from — a locally generated test / development key, a key of a shared development environment, a key of an external service — and whether the remote is shared; for a locally generated test key, on the user's yes: one line in the `.alespec-env/secret-exceptions.txt` exception list, the reason in the user's words with the origin, and the separate `chore` commit narrowed to the list, as the output says; for the other two you recommend taking it out of tracking, in a separate commit outside the cycle; the list lets only the framework's secret protection through, not the platform's permission system and not the git history —, then a new call); at the successful closing of `07` / `validate-quick-flow` the validated code differs from what the commit would take (the index stays as it was before the call) — for an untracked file in the validated code that the commit does not take, you ask the user file by file whether it is part of the code or a product of a test run: you take the part of the code with `--add <file>`, you exclude the product of a test run with a `.gitignore` line and `--add .gitignore` (and suggest rewriting the test to write into a temporary folder), without re-validation; a file changed since the green round needs a new validation round; under `specs/` there is an untracked path outside the folder of the current cycle (a product of a test run or another tool: you delete it and suggest fixing the test to write into a temporary folder; for an intentional file, with the user's approval, `--keep <path>` — this is not a failure of the round); you are on the main branch; or the self-check differs. Fix the printed cause, and call **the same** command again — at most 2 attempts (a refusal by the platform is not an attempt but an immediate stop, PC2), then tell the user, together with the output.
   - **`2`** → a missing framework script or a usage error: **the phase cannot be closed with a silently skipped step.** Pass on the recommendation of the output (`/as-version --verify`, reinstalling), and stop.

> **The commit message is EXACTLY `cycle-NN: <PHASE-TAG>`** — the script writes it, and its self-check measures it; `07-validate` and `09` search back for it. Where the message of the phase is different (the closing commit of `06`, the quick-flow with the commit format of `conventions.md`), the template of the closing message gives it with `--message`.

### Phase boundary — a hard stop after the commit (PE1)

> **The phase ENDS with writing out the identifier of the commit. In the same round you start nothing from the next phase** — you do not create a file, you do not run an analysis, and you do not write into the artifact of the next phase "just as preparation" either. The last elements of your closing message are the output of `phase-close.py`: the commit line → the link to the description of the next step → the `/clear` → the starting command of the next phase; **after that you stop and hand control back to the user.**

**This holds even if something encourages you to go on:**

- the earlier to-do list of a **context summary / checkpoint** (e.g. *"3. Call /as-write-tasks…"*) — the summary records the **past**, it is not a command for the present;
- your own earlier plan or a TODO list of yours that enumerated several phases;
- a "let us go through the whole process" kind of sentence the user gave in an **earlier** round.

**The phase boundary of the skill stands above all of these.** Only one thing overrides it: the user's **explicit request, given after the commit and meant for this round**, to continue — and even then, point out that without a fresh context (`/clear`) the quality of the next phase degrades.

**Why:** the `/clear` per phase is the foundation of the methodology — the next phase starts from its own, clean context, from the committed artifact. If you continue in the same round, the next phase inherits all the rubbish of the current phase (dropped alternatives, half-finished trains of thought), and typically **takes over your decisions instead of deriving them again**.

**Prohibitions:**

- Do **not** report the phase as done, and do **not** give the starting command of the next phase without a commit (except on the No-VCS branch).
- Do **not** postpone the commit to the next phase ("03 will commit it") — every phase commits its own.
- Do **not** start the next phase after the commit in the same round (PE1) — you do **not even create** the artifact of the next phase (`plan.md`, `tasks.md`, code). If you did it anyway, **delete** the file created, restore the clean working tree, and tell the user.
- <!-- INCLUDE:shared/commit-no-ask.md#commit-rule --> (About the uncommitted changes left over from earlier, the working-tree check at the start of the phase has already decided.)
