---
name: asdev-create-improvement-spec
description: Intake of a new improvement round of the framework — updates main, offers the next number (or a sub-number), opens a branch, and from the meta-prompt writes the list and the -tasks.md, with the Documentation section. Status → In specification.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "[the goal of the round]"
---

# asdev-create-improvement-spec — intake of a new improvement round

You take up a new improvement round of the framework (ale-spec) and carry it to the end of
the specification. Output: `improvements/improvement-cycles/improve-listNN[.M].md` and
`-tasks.md`, a branch (`improve-listNN[.M]`) and an intake commit. Execution is **not** your
job.

**Before every step — after every answer of the User too — the model guard**
(`improvements/improvement-prompts/asdev-common.md` 1.): if you are not `claude-opus-5-5`, stop.

## 1. Reading

1. `improvements/improvement-prompts/asdev-common.md` — the common rules, the round's
   language and vocabulary, the template, the commit forms.
2. `improvements/meta-improve-prompts.md` — the whole file: the workflow, the prompt files,
   the scripts, the **Design principles** (especially the `7/*` rounds) and the rules and
   checklist of the **Your task** section. The rounds' history
   (`improvements/meta-improve-history-hu.md`) only by search (`grep -n` for the concepts of
   the goal), never whole.
3. `improvements/framework-development.md`.

## 2. Updating `main`

```bash
git status --porcelain     # if not empty: stop — "the working tree is not clean", and list it
git switch main && git pull --ff-only
```

If the `pull` is not a fast-forward, stop and say why.

## 3. The number

```bash
python3 improvements/scripts/improvement-gate.py next-number            # the next main number
python3 improvements/scripts/improvement-gate.py next-number --under N  # the free N.M under N
```

Explain the choice: a **main number** opens a round with a new topic; a **sub-number**
(`N.M`) refines or continues an existing round (`N`) — then the User tells you the `N`, and
you recommend the result of `--under N`. There is no deeper level (`N.M.K`). Ask which one it
should be; recommend the main number if the goal does not continue an existing round.

If the goal is not in the argument, ask for it (in one sentence: what the round should
achieve). If the argument is `brainstorm: NN`: read the working file
`improvements/brainstorm/NN-*.md` — the goal, the decisions and the `Proposed round cut` are
the round's starting input; at intake you **re-measure** the facts in it on today's `main`.

## 4. The branch and the two files

```bash
git switch -c improve-listNN      # from the updated main
```

Write the list and the `-tasks.md` by the common template (`asdev-common.md` 6.), **in the
User's language** (`asdev-common.md` 2.: the field name of the first header line fixes the
round's language):

- the two machine lines of the header: `` > **Status:** `In specification` (<today>) — <half sentence> ``
  (Hungarian: `` > **Állapot:** `Specifikáció alatt` … ``) and `` > **Branch:** `improve-listNN` ``;
  if the round's source is a GitHub issue, after them the
  `` > **Source:** <issue-URL>, <issue-URL> `` line (Hungarian: `Forrás:`; at merge the issues
  are closed from it: `improvement-gate.py issues <list>`);
- the goal in the User's words, and the commit of the starting `main`;
- **2. Measured state**: measure before you write a decision — `grep -n`, `wc -l`, running
  the scripts, a trial in the scratchpad if needed; with file:line references. If the round's
  source is a project's bug report, you compare the report's installed version with today's
  `main`, and the measured state goes here, not the report's text;
- **3. Decisions** and **4. Questions**: what cannot be decided by measurement is a question
  — you ask it by the common rule (with context, one at a time), and write the answer into
  the question table and into the decision;
- **9. Documentation — always.** `grep` for the changing concepts in the `docs/hu` and
  `docs/en` trees, on the landing pages, in `ale-spec-directory-structure.md`, in
  `improvements/framework-development.md` and in the meta-prompt; every hit is a line (page,
  section, change, decision), a page that is not affected is stated, "measured". **Every decision has its
  rows** (`asdev-common.md` 6.), at the intake and at every later extension; check it with
  `python3 improvements/scripts/improvement-gate.py doc-check <list>` before the commit.
- **6.1 Testing — always** (by the template, `asdev-common.md` 6.): the ```` ```framework-test ````
  block — `type: targeted` (the round closes with the cases its diff can affect; whether a
  development cycle is tried out is asked at the end of the implementation, not here);
  `skip_exemptions` with reasons —, and the reasoning: which kinds of files the round will
  change, so which cases the targeted run will select (`python3 tests/run-framework-test.py
  --auto --dry-run --plan <list>` lists them once the packages exist).

During specification you write **only these two files** and the status table (common rule 2.).

## 5. The intake commit

```bash
python3 improvements/scripts/improvement-status.py
python3 improvements/scripts/improvement-status.py --check
git add improvements/improvement-cycles/improve-listNN.md improvements/improvement-cycles/improve-listNN-tasks.md improvements/improvement-status.md
git commit -m "docs: improve-listNN — intake"      # Hungarian round: "docs: improve-listNN — felvétel"
```

No push. **If the round's source is a GitHub issue** (`Source:` line): after the commit,
**after one confirmation**, mark them "in progress" — checking the token (`asdev-common.md`
5.), creating the missing `in-progress` label, the label (the `reported` report label removed
— if it is not on the issue, that is not an error) and one comment per issue (in the round's
language):

```bash
GH_TOKEN="$(gh_token ale-spec)" env -u GITHUB_TOKEN gh label create in-progress --color 0075ca --description "Taken up by an improvement cycle" -R alerant/ale-spec   # if missing
GH_TOKEN="$(gh_token ale-spec)" env -u GITHUB_TOKEN gh issue edit <number> -R alerant/ale-spec --add-label in-progress --remove-label reported
GH_TOKEN="$(gh_token ale-spec)" env -u GITHUB_TOKEN gh issue comment <number> -R alerant/ale-spec --body "Taken up: \`improve-listNN\`, \`improvements/improvement-cycles/improve-listNN.md\`."
```

This is not a file write but an outward-facing step: without a yes it is skipped. The
specification may go on in this session afterwards (questions, measurements, extending the
list; a new or rewritten decision gets its Documentation rows in the same step, `doc-check` green) — you
commit the further changes at the User's request
(`docs: improve-listNN — specification: <what changed>`; Hungarian:
`docs: improve-listNN — specifikáció: <mi változott>`).

## 6. Closing message

- the paths of the two files, the branch, the commit;
- the number of open questions (if any);
- **the next step**, if the specification is done: `/asdev-validate-improvement improve-listNN`
  — no execution without validation.

Do **not** recommend `/clear` here.
