<!--
  The PROJECT-LANGUAGE blocks of `report-bug` (9.4 extraction).
  The installer inlines this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/report-bug.md#<anchor>`.
  The ANCHOR lines are NOT part of the inlined text, only delimiters (8.9).
  WARNING: no comment-closing sequence may appear in this leading note.
-->

<!-- ANCHOR:bug-report-sablon -->
# Bug report XX — <short title>

**Status:** Recorded
**Found in:** <release, e.g. `0.30.0` — or `—` if it did not come up in a release>
**Affected cycle:** <cycle-MM — the one that introduced the faulty behavior, or `—`>
**Suspended cycle:** <cycle-NN-<name> · the `feature/…` branch · the phase where it stood — only for a separate bugfix cycle, otherwise `—`>

## Expected behavior

<what the system should do — as a decidable statement>

## Observed behavior

<what it does instead — the error message, status code, log excerpt verbatim>

## Reproducibility and reproduction steps

<always / sometimes / once — and the steps numbered, with the concrete input>

## Reproducing test

<the test that FAILS NOW and turns green after the fix — this becomes the `[RED]` of the fix (RED1). If there is none yet, its behavior-level description: input → expected output>

## Bug material

<Jira ticket, logs, screenshots — the files in this folder, with a relative link>

## Routing

<the phase of the running cycle, the recommendation of the skill and the user's choice — one line each>
<!-- ANCHOR:felfuggesztes-jelolo -->
# Suspended — this cycle is on hold

**When:** <YYYY-MM-DD HH:MM>
**At which phase it stood:** <e.g. `06-implement`, at task 5/12 of `tasks.md`>
**Why:** the `<cycle-NN_bugfix-for-MM_slug>` bugfix cycle runs first (`/as-report-bug`)
**<field:f_bugfix_cycle>:** `<cycle-NN_bugfix-for-MM_slug>`

While this file is here, the phase skills **stop**. On returning — after the bugfix cycle has been merged — first: `/as-synchronize-cycle input: @specs/<this cycle>`. At the end of the sync this file is deleted, committed.
<!-- ANCHOR:hianyzo-adat-kerdes -->
*"One thing is still missing from the bug report: <the missing data — e.g. the reproduction steps / the affected release / the expected behavior>. <a single, concrete question>"*
<!-- ANCHOR:iranyitas-kerdes -->
*"The running cycle (`<cycle-NN-name>`) stands in the `<phase>` phase. My recommendation: <**make it part of the running cycle** — the spec and the plan plan it in as usual | **a separate bugfix cycle** that lands on the main branch before the running cycle>, because <reason: it is still in planning | it is already past planning>. Which do you choose? (For a separate cycle: the full flow or `quick-flow`?)"*
<!-- ANCHOR:zaro-uzenet-futo -->
*"The bug report is recorded: `specs/<cycle-NN-name>/bugfix-XX/bug-report.md` (Recorded). <If the reading phase (`02`, for a bug touching only the realization `03a`) has not closed yet: That phase reads it as input — continue the cycle as usual. | If the reading phase has already closed, or the cycle is past planning: the cycle has to be walked again from the reading phase — run a `/clear`, then:>*

Then the output of `phase-commit.py` (this call commits too, per the *Phase-closing commit*), **verbatim** (the script chooses the command from the phase statuses of the cycle); nothing after it:

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase report-bug-fix --cycle specs/<cycle-NN-name> --bugfix XX
```

_If the script cannot run, the link before the command:_
*<doc-link:`/as-synchronize-cycle`|skills-and-agents#as-synchronize-cycle>*
```
/as-synchronize-cycle input: @specs/<cycle-NN-name>
```
*"*
<!-- ANCHOR:zaro-uzenet-kulon -->
*"The running cycle (`<cycle-NN-name>`) is suspended and committed onto its own branch (with the `suspended.md` marker). The bugfix cycle has started: `specs/<cycle-KK_…bugfix-for-MM_slug>/`, branch `<feature/…>`, the bug report under `bugfix-01/`. The next step — run a `/clear` command before it:*

Then the output of `phase-commit.py` (this call commits too, per the *Phase-closing commit*), **verbatim** (the script chooses the command from the phase statuses of the cycle); nothing after it:

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase report-bug-new --cycle specs/<cycle-KK_…bugfix-for-MM_slug>
```

_If the script cannot run, the link before the command:_
*<doc-link:the bug-fix route|full-flow#bugfix-route>*
```
<full flow: /as-write-spec input: @specs/<cycle-KK_bugfix-for-MM_slug> | quick-flow: /as-quick-flow input: @specs/<cycle-KK_quick-flow_bugfix-for-MM_slug>/bugfix-01/bug-report.md>
```
*After the bugfix cycle has been merged, switch back to the suspended branch and run: `/as-synchronize-cycle input: @specs/<cycle-NN-name>`."*
