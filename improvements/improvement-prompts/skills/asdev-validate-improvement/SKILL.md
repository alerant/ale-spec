---
name: asdev-validate-improvement
description: Validating an improvement round (improve-list or bug-fix list) — always the second step, no execution without it. Has the improvement-validator agent check the list with fresh eyes, fixes the fixable findings itself, asks about those that need a decision, and commits when all is well. Status → Ready for implementation.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "<list, e.g. improve-list23 or bugfix-2026-10-10-slug>"
---

# asdev-validate-improvement — validating the round

You have an independent agent examine a specified round's list, carry the findings over, and
when no finding stays open, set the round to `Ready for implementation` (Hungarian round:
`Végrehajtásra kész`). This is **always the second step** after `create` / `report-bug` /
`from-issue`: without it the gate of `asdev-impl-improvement-from-spec`
(`improvement-gate.py can-implement`) does not let it through.

**Before every step — after every answer of the User too — the model guard**
(`improvements/improvement-prompts/asdev-common.md` 1.): if you are not `claude-opus-5-5`, stop.

## 1. Reading and the list

1. `improvements/improvement-prompts/asdev-common.md`; from the meta-prompt
   (`improvements/meta-improve-prompts.md`) the **Your task** section;
   `improvements/framework-development.md`.
2. The list: the argument (`improve-list23`, `list23`, `23`, `bugfix-2026-10-10-slug`), or
   without one the current branch's name (`improve-listNN` → `improve-listNN.md`;
   `bugfix/<slug>` → the only `bugfix-*-<slug>.md`). If it is ambiguous, ask.
3. Check: the current branch is the one in the list's `Branch:` line (if not, and the working
   tree is clean, switch to it; if it is not clean, stop); the status is `In specification`
   (or `Ready for implementation` — then it is a revalidation, because the list changed since
   the validation; Hungarian: `Specifikáció alatt` / `Végrehajtásra kész`). The round's
   language is the field name of its first header line (`asdev-common.md` 2.): what you write
   into the list, the `-tasks.md` and the commit subject is in that language.

## 2. The checking agent

Start the `improvement-validator` agent (the Agent tool, `subagent_type: improvement-validator`)
with this task:

> Validate this round: list `improvements/improvement-cycles/<name>.md`, task list
> `<name>-tasks.md`. Write your findings here: `improvements/improvement-cycles/<name>-validation.md`.

If the agent is not available (the installation is missing: `improvements/install.sh`), stop
and say so — you do not do the validation in its place, because the independent eye is the
point of it.

## 3. Carrying the findings over

Read the `-validation.md`.

- **`fixable`** (Hungarian round: `javítható`): fix it in the list or in the `-tasks.md` — whatever you can, yourself. If the
  suggestion is built on a measurement, repeat the measurement before rewriting.
- **`decision needed`** (Hungarian round: `döntés kell`): put it to the User as a question, by the common rule — with context
  (which file, script, step; the options and their consequences), one at a time. You write the
  answer into section **4. Questions** of the list (a new `Q…` row, closed, "where it went"),
  and carry it into the decision; a ticked line goes into the `-tasks.md` B section.
- At the end of the `-validation.md` you write a **"Carried over"** section (Hungarian round: `Átvezetés`): one line per
  finding — fixed / question → `Q…` / not a finding (with the reason).

If the findings substantially changed a decision or a package, start the agent once more (a
new `-validation.md` round, appended below the old content). At most three rounds; if after
the third there is still a new `decision needed` finding, stop and say which.

## 4. Open questions

The round can be `Ready for implementation` only if there is no open question — the gate
measures it the same way: in the `-tasks.md` B section there is no `` `Q…` `` line in state
`[ ]`, and in the list's Questions section there is no open marker (Hungarian `nyitva`, English
`open`).

## 5. The validating commit

1. The header: `` > **Status:** `Ready for implementation` (<today>) — <half sentence> ``
   (Hungarian: `` > **Állapot:** `Végrehajtásra kész` … ``).
2. A line in the list's Log: the validation, the number of findings, what became of them.
3. In the `-tasks.md` B section the validation line ticked.
4. ```bash
   python3 improvements/scripts/improvement-status.py
   python3 improvements/scripts/improvement-status.py --check
   git add improvements/improvement-cycles/<name>.md improvements/improvement-cycles/<name>-tasks.md \
           improvements/improvement-cycles/<name>-validation.md improvements/improvement-status.md
   git commit -m "docs: improve-listNN — validated, Ready for implementation"
   # Hungarian round: "docs: improve-listNN — validálva, Végrehajtásra kész"
   # bug fix: "docs: bugfix-<slug> — validated, Ready for implementation" (or the Hungarian form)
   python3 improvements/scripts/improvement-gate.py can-implement <name>   # exit 0 is needed
   ```
   If the gate does not let it through, fix the reason (and a new validating commit), or stop
   with it.

From here on execution **may not** change the list apart from the ticks, the status line and
new lines of the Log — if it still must, that is a revalidation.

## 6. Closing message

- the result of the validation (findings: fixed / turned into a decision by a question), the
  commit;
- **a warning: `/clear` is needed before execution**, so that `impl` starts with a fresh
  context, without the conversation of the specification;
- the exact next commands:

  ```
  /clear
  /asdev-impl-improvement-from-spec <name>
  ```
