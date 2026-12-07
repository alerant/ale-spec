---
name: asdev-report-bug
description: Intake of a framework bug as a bug-fix round — updates main, asks for the available information, reproduces the bug on today's main, opens a bugfix/<slug> branch, and writes the fix list (bugfix-<date>-<slug>.md + -tasks.md). Status → In specification.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "[short description of the bug]"
---

# asdev-report-bug — intake of a bug-fix round

You take up a bug of the framework (ale-spec) itself in a shorter list with the same format as
a main round, so that `validate` and `impl` then run on it unchanged. (A bug of the target
project is recorded by the product's `as-report-bug` — that is something else.)

**Before every step — after every answer of the User too — the model guard**
(`improvements/improvement-prompts/asdev-common.md` 1.): if you are not `claude-opus-5-5`, stop.

## 1. Reading

`improvements/improvement-prompts/asdev-common.md` (the round's language and vocabulary in 2.
and 4., the bug-fix template in 6.); from the meta-prompt (`improvements/meta-improve-prompts.md`)
the **Your task** section and its paragraph about defect reports from projects;
`improvements/framework-development.md`.

## 2. Updating `main`

```bash
git status --porcelain     # if not empty: stop — "the working tree is not clean"
git switch main && git pull --ff-only
```

## 3. The information

Ask for it — one question at a time, and only what is still missing (take what is there from
the argument and the session):

- what happened, and what the correct behaviour would have been;
- how it can be reproduced (command, input, platform);
- on which framework version it showed (tag, branch, commit — if known);
- if they know: which file, script or skill is affected.

Then **measure**: reproduce the bug on today's `main` (in the scratchpad, with a trial project
if needed), and find its source (`grep -n`, `git log -S`). If the bug does not appear on
today's `main`, say so (which commit fixed it), and ask whether a list is still needed.

## 4. The name, the branch and the two files

Recommend a `<slug>` (`[a-z0-9-]`, short, naming the bug), and ask whether it is good.

```bash
git switch -c bugfix/<slug>
```

Write `improvements/improvement-cycles/bugfix-<today>-<slug>.md` and the `-tasks.md` by the
bug-fix template, in the User's language: header (`In specification` / `Specifikáció alatt`,
`Branch:` `bugfix/<slug>`), scope, **measured state** (the reproduction and the source,
file:line), decisions, package(s), tests (including the test that reproduces the bug), below
them **6.1 Testing** (the `framework-test` block — `type: auto`, `e2e` only on request — and
the output of `python3 tests/run-framework-test.py --auto --dry-run --plan <list>`, as for a
main round), log, execution instructions, **Documentation** (with grep measurement, as for a
main round). What cannot be decided by measurement is a question — with context.

During specification you write only these two files and the status table.

## 5. The intake commit

```bash
python3 improvements/scripts/improvement-status.py
python3 improvements/scripts/improvement-status.py --check
git add improvements/improvement-cycles/bugfix-<today>-<slug>.md improvements/improvement-cycles/bugfix-<today>-<slug>-tasks.md improvements/improvement-status.md
git commit -m "docs: bugfix-<slug> — intake"      # Hungarian round: "docs: bugfix-<slug> — felvétel"
```

No push.

## 6. Closing message

- the two files, the branch, the commit; the row in the "Bug fixes" part of the table;
- the next step: `/asdev-validate-improvement bugfix-<today>-<slug>`.

Do **not** recommend `/clear` here.
