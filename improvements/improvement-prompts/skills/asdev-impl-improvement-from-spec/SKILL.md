---
name: asdev-impl-improvement-from-spec
description: Executing a validated improvement round (improve-list or bug-fix list) — after the gate (improvement-gate.py can-implement) it executes package by package, ticks the -tasks.md and commits; it does not stop until done, or until the User's decision is needed. Status → In implementation → Implementation done.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "<list, e.g. improve-list23 or bugfix-2026-10-10-slug>"
---

# asdev-impl-improvement-from-spec — executing the round

You execute a validated round's list, by the list's **8. Execution instructions**.

**Before every step — after every answer of the User too — the model guard**
(`improvements/improvement-prompts/asdev-common.md` 1.): if you are not `claude-opus-5-5`, stop.

## 1. The gate — first, always

```bash
python3 improvements/scripts/improvement-gate.py can-implement <list>
```

- `exit 0`: go ahead.
- `exit 1`: **stop.** Print the gate's reason, and recommend: `/asdev-validate-improvement <list>`.
  You do not override the gate with your own judgement, and you do not patch the list so that
  it passes.

The gate also lets it through with `In implementation` (`Végrehajtás alatt`), if since the
validation only the traces of execution changed (ticks, the status line, Log lines) — that is
the continuation of an interrupted execution.

## 2. Reading

1. `improvements/improvement-prompts/asdev-common.md`.
2. `improvements/meta-improve-prompts.md` — the whole file; the checklist of **Your task**
   applies to every package (both language trees, the measuring script, the quick-flow,
   interruption, the agent contract, the product text, the status, `descriptions.json`,
   `RETIRED`, the documentation). The rounds' history
   (`improvements/meta-improve-history-hu.md`) only by search.
3. `improvements/framework-development.md` — the table of mandatory checks and the
   framework's tests (section 6).
4. The list and the `-tasks.md` **in full**. The round's language is the field name of the
   list's first header line (`asdev-common.md` 2.): Log lines, the status line and the commit
   subjects are written in it (`asdev-common.md` 4.).
5. The branch: the list's `Branch:` line. If you are not on it and the working tree is clean,
   switch to it; if it is not clean, stop.

**When continuing** (`In implementation`): the anchor is the first `[ ]` item of section C of
the `-tasks.md`, the list's Log and the last package commit (`git log --oneline -10`). Look at
any uncommitted change in the working tree before you write anything — if you cannot decide
which package it belongs to, ask.

## 3. Package by package

You execute the packages in the list's order; **one commit per package**:

1. carrying out the package's decisions (code, prompt on both language trees, documentation in
   both languages — the rows of section 9 of the list that belong to the package go into the
   same commit);
2. the package's tests; the **mandatory checks** by the table of `framework-development.md`
   (language parity default and `--strict`, the docs tree, the product text, the quick-flow
   size if affected, the status table), and from the framework's tests the token-free levels
   the package touches (`python3 tests/run-framework-test.py --type auto --level 0` …; an
   intended change of the reference manifest is `--type auto --level 0 --accept`, justified in
   the Log); the end-to-end run (`--level e2e`) per package only if the list prescribes it — it
   costs tokens;
3. the tick in the `-tasks.md`, one line in the list's Log (what was made, what turned up — the
   results of the tests too);
4. in the **first** package's commit the header becomes `In implementation`
   (`Végrehajtás alatt`); the table regenerated;
5. `python3 improvements/scripts/improvement-status.py --check`, then
   `git commit -m "feat|fix|docs: improve-listNN Pk — <half sentence>"`.

During execution **only** the ticks, the status line and new Log lines change on the list. If
a claim of the list proves false during execution (a line number shifted, a file is elsewhere),
you carry out the right thing and write it into the Log — you do not rewrite the list's text.

## 4. When you stop

**You do not stop until it is done** — except if:

- a test brings a failure that needs the User's decision (two valid paths, the scope would
  grow, a decision of the list cannot be carried out according to the measurement);
- an outward-facing step comes (push, GitHub, an external service) that the list prescribes —
  it needs confirmation;
- a live test needs the User's hand (interactive login, another machine).

When stopping: what is done is committed; a line in the Log about the reason for stopping; to
the User the question with context, and that after the answer the same command continues.

## 5. The framework test and the closing commit

1. Every C item ticked.
2. **For a main round** (`improve-list…`): the round's summary paragraph — in English, under
   the "Round summaries" section of `improvements/meta-improve-history-hu.md`
   (`**`improvements/improvement-cycles/improve-listNN.md` EXECUTED** (<date>): …` — what
   changed, and the round's lesson in one sentence) — **in the last package's commit**, before
   the framework test (the test already measures this state).
3. **The framework test** with the round's plan, on a clean working tree — by the plan's
   `type:` (`auto`: T0 + T1 + T1′, token-free; `e2e`: the same + the end-to-end run):
   ```bash
   python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/<list>.md
   ```
   A red run → you do **not** write `Implementation done`: you fix it (after the pattern of the
   package it belongs to, in a new commit), and rerun it; if the fix needs a decision, you stop
   (section 4).
4. The green run's ID (`tests/results/<folder>`), the layers that ran — for `e2e` also the
   end-to-end run's cost, time and the retried steps — go into the Log; the header becomes
   `Implementation done` (`Végrehajtás kész`); the closing line in the Log; the table
   regenerated, `--check` green.
5. `git commit -m "docs: improve-listNN — Implementation done"` (Hungarian round:
   `docs: improve-listNN — Végrehajtás kész`) — this commit writes **only the round's own
   files** (the list, the `-tasks.md`, the status table): so `can-merge` sees the green run as
   valid for this branch; a change to any other file asks for a new run.

No push.

## 6. Closing message

- a summary of the packages and tests, the items left open (if any);
- the next step: `/asdev-merge-and-release <list>`.

Do **not** recommend `/clear` here.
