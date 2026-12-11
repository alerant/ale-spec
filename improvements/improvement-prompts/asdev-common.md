# Common rules of the developer skills (`asdev-*`)

Every `asdev-` skill reads this file in its first step. It holds only what the nine skills
share and the meta-prompt does not; **the rules of a round** (the two stages, the
Documentation section, the statuses, the status table, the checklist, the release procedure)
**live in `improvements/meta-improve-prompts.md` and `improvements/framework-development.md`**
— read them from there, do not work from memory, and do not copy them into the text of the
list either.

## 1. The model guard — before every step

The developer skills **always run with `claude-opus-5-5`**. The `model` field of the skill's
frontmatter applies to the first turn only: from the User's next message the session's model
takes over. Therefore:

- **before every step** — especially after every answer of the User — check your own model
  ID (the session tells you: "The exact model ID is …");
- if it is not `claude-opus-5-5`: **stop**, do not continue the step, and write (in the
  User's language):
  > The developer skills run only with Opus 5.5. Switch: `/model claude-opus-5-5`, then
  > call the skill again (`/<skill name> <argument>`).
- the persistent setting is written by `improvements/install.sh` into
  `.claude/settings.local.json` (`"model": "claude-opus-5-5"`); if the session still started
  with another model, mention this too.

## 2. Behaviour

- **The working language is the User's.** You talk to the User in the language they write
  in — questions, progress messages, closing message — even if an issue, an agent or a tool
  output is in another language, or the session's framing text is English. File names,
  commands, identifiers and quoted outputs stay as they are.
  **A round's files are written in the round's language** (the list, the `-tasks.md`, the
  `-validation.md`): at intake it is the User's language; afterwards **the field name of the
  list's first header line fixes it** (`Állapot:` → Hungarian, `Status:` → English; there is
  no separate language line), and it stays so until the end of the round — even if the User
  later writes in the other language. The round's vocabulary (header fields, statuses,
  section titles, commit subjects) is in section 4; the gate (`improvement-gate.py`) and the
  status table read both forms.
- **The specifying skills** (`asdev-create-improvement-spec`, `asdev-create-plugin`,
  `asdev-report-bug`, `asdev-create-spec-from-issue`, `asdev-validate-improvement`) write
  **only the round's files** — the list, the `-tasks.md`, the `-validation.md` — and the
  generated status table (`improvements/improvement-status.md`). No prompt, script,
  documentation, installer or the meta-prompt, not even when the fix is one line. Measuring
  is allowed and required: `grep`, scripts, a trial project in the scratchpad. If a request
  sounds like execution ("let's rewrite"), the change goes into the list. The GitHub steps of
  an issue's life (label, comment, closing — at intake and at merge) are not file writes but
  outward-facing steps: always with a separate confirmation.
- **The conversational skill** (`asdev-brainstorm`) writes **only its own working file**
  (`improvements/brainstorm/NN-<slug>.md`, gitignored) — no prompt, script, documentation or
  round list, it does not commit and does not call GitHub; reading and measuring are allowed.
- **Before a decision question, always explain what it is about:** which file, script or
  step, when it runs, what the two (three) paths are, and what each leads to. One question
  at a time. If you have a recommendation, say it and give the reason in one sentence.
- **No clumsy literal translation** in the text (in Hungarian: natural wording instead of
  calques such as `validált alap`, `triázs`, `próza`; in English: plain words instead of
  jargon). The yardstick: a developer who does not know the framework understands the word.
- **Before an outward-facing step** (push, `gh release create`, issue label, creating a
  label) ask for a separate confirmation, and run it only after the confirmation.
- **The other operating system is tested in a container, not skipped.** On a Linux machine
  the Windows side (`install.ps1`, the `.ps1` scripts, a live key or terminal test) runs in
  the `pwsh` container (`tests/Containerfile`, `podman`; a live test in a real pseudo-terminal
  with keystrokes); on a Windows machine the Linux side (`install.sh`, bash, the bats tests)
  runs in a Linux container (WSL or a Docker / Podman Linux image). A test of the other
  system is never left open only because the machine runs the other one; what the container
  cannot show (the native Windows console, Windows PowerShell 5.1) goes into the Log as the
  remaining open part, with the User's decision.

## 3. Paths and scripts

| what | where |
|---|---|
| the rounds' lists | `improvements/improvement-cycles/improve-listNN[.M].md` + `-tasks.md` (+ `-validation.md`) |
| the bug-fix lists | `improvements/improvement-cycles/bugfix-<YYYY-MM-DD>-<slug>.md` + `-tasks.md` |
| the branch | `improve-listNN[.M]`, for a bug fix `bugfix/<slug>` |
| the status table | `improvements/improvement-status.md` — `python3 improvements/scripts/improvement-status.py` (`--check`) |
| the gates | `python3 improvements/scripts/improvement-gate.py next-number [--under N]`, `can-implement <list>`, `can-merge <list>` (also asks for a green **targeted** framework-test run for this list, based on the round's starting commit — with a `type: e2e` plan including the end-to-end run), `issues <list>` (the issue URLs of the header's `Source:` / `Forrás:` line), `release-issues <tag>` (the issues of the rounds merged since the tag, for the "Fixed issues" section of the release notes) |
| the framework tests | `python3 tests/run-framework-test.py --auto --plan <list>` — the **targeted** run: only the T0 / T1 / T1′ cases that the round's diff (since `git merge-base HEAD main`) can affect, token-free; with a `type: e2e` plan + the end-to-end run (`--dry-run`: the selected cases, each with its reason). The full matrix (`--type auto`) and `--type e2e` are manual runs, not needed to close a round — `framework-development.md` 6. |
| the meta-prompt | `improvements/meta-improve-prompts.md` (the rules); the history of the rounds: `improvements/meta-improve-history-hu.md` (read it only by search, never whole) |
| the description of the process | `improvements/framework-development.md` |
| the checking agent | `improvement-validator` (`improvements/improvement-prompts/agents/`) |

The `<slug>` is lowercase letters, digits and hyphens (`[a-z0-9-]`), short, and names the bug
(`secrets-check-wb1`).

## 4. The round's vocabulary, commit and table

**The two vocabularies** — a round uses the one of its language (section 2) throughout; the
gate and the status table read both:

| what | English round | Hungarian round |
|---|---|---|
| header fields | `Status:`, `Branch:`, `Source:` | `Állapot:`, `Branch:`, `Forrás:` |
| the five statuses, in order | `In specification` → `Ready for implementation` → `In implementation` → `Implementation done` → `Merged to main` | `Specifikáció alatt` → `Végrehajtásra kész` → `Végrehajtás alatt` → `Végrehajtás kész` → `Master merge kész` |
| spec-kit draft status | `Draft` | `Vázlat` |
| list sections | `1. Scope`, `2. Measured state`, `3. Decisions`, `4. Questions`, `5. Execution packages`, `6. Acceptance tests`, `### 6.1 Testing`, `7. Log`, `8. Execution instructions`, `9. Documentation` | `1. A kör hatóköre`, `2. A mért állapot`, `3. Döntések`, `4. Kérdések`, `5. Végrehajtási csomagok`, `6. Elfogadási próbák`, `### 6.1 Tesztelés`, `7. Napló`, `8. Végrehajtási utasítás`, `9. Dokumentáció` |
| the word of an open question (Questions section) | `open` (the state cell of the table) | `nyitva` |
| `-tasks.md` sections | `A. Intake`, `B. Specification`, `C. Execution`, `D. Merge` | `A. Felvétel`, `B. Specifikáció`, `C. Végrehajtás`, `D. Beolvasztás` |
| intake commit | `docs: improve-listNN — intake` / `docs: bugfix-<slug> — intake` | `docs: improve-listNN — felvétel` / `docs: bugfix-<slug> — felvétel` |
| specification commit | `docs: improve-listNN — specification: <what changed>` | `docs: improve-listNN — specifikáció: <mi változott>` |
| validation commit | `docs: improve-listNN — validated, Ready for implementation` (bug fix: `docs: bugfix-<slug> — …`) | `docs: improve-listNN — validálva, Végrehajtásra kész` (bug fix: `docs: bugfix-<slug> — …`) |
| execution commit (shared) | `feat\|fix\|docs: improve-listNN Pk — <half sentence>` | the same |
| closing commit | `docs: improve-listNN — Implementation done` | `docs: improve-listNN — Végrehajtás kész` |

- On every status change you rewrite the header's status line, **and in the same commit**
  you regenerate the table; before committing, `improvement-status.py --check` is green.
- The commit subjects — the gate reads them, so exactly as in the table above.
- At the end of the commit message, the co-author line prescribed by the session.
- **No skill pushes**, except `asdev-merge-and-release`, with a separate confirmation.

## 5. GitHub — the token and its expiry

Where the token lives and how to read it is in the meta-prompt's "GitHub release" paragraph
(the `gh_token` function, `secrets/gh-api-key`, one entry per repository: `ale-spec:`,
`ale-spec-test:`); **never** print, copy or put the token's value into a command-line
argument.

**The trial repository** (`ale-spec-test:`): `alerant/ale-spec-test`, the throwaway repository of the cycle trials
(`asdev-cycle-trial`, 8.). Only `improvements/scripts/cycle-trial.py` uses its token — through `GIT_ASKPASS`, a `curl`
config on standard input and a `gh` configuration of the trial project's own (`GH_CONFIG_DIR`), never on a command
line. Its rights: Contents RW, Pull requests RW, Commit statuses RW, Workflows RW, Actions R, Metadata R (no Issues, no
Administration — `main` has no branch protection). Everything in a trial is the skill's own work: the reset, the pushes,
the PRs, the merge and the trial project's `local.env` need no confirmation (the User's decision, 2026-12-10).

The skills that call GitHub: `asdev-create-spec-from-issue` (reading, label, comment, closing
an irrelevant issue), `asdev-create-improvement-spec` (only with an issue source: the
`in-progress` label (`reported` removed) and a comment), `asdev-merge-and-release` (closing
the issues, the release).

**Before every GitHub call** check the token (`<repo-key>` is `ale-spec` or
`ale-spec-test`, `<owner/repo>` the repository called):

```bash
gh_token() { awk -v r="$1:" '$1==r{f=1;next} /^[^ ]/{f=0} f&&/api-key:/{sub(/.*api-key:[[:space:]]*/,"");print;exit}' secrets/gh-api-key | tr -d '[:space:]'; }
hdr=$(curl -s -o /dev/null -D - -w 'HTTP %{http_code}\n' \
  -K <(printf 'header = "Authorization: Bearer %s"\n' "$(gh_token <repo-key>)") \
  https://api.github.com/repos/<owner/repo>)
echo "$hdr" | grep -iE '^HTTP |^github-authentication-token-expiration:'
```

- **`HTTP 401`**: stop — "the `<repo-key>` token in `secrets/gh-api-key` has expired or been
  revoked; a new one must be set". Do not try another token (the `GITHUB_TOKEN` environment
  variable belongs to a different account).
- **`HTTP 403` / `404`**: the token has no right to this repository — stop, and say which
  right is missing (for issues `Issues: Read and write`, for a release `Contents: Read and
  write`).
- **expiry within 7 days**: warn (with the date) and continue.
- The form of a `gh` call: `GH_TOKEN="$(gh_token <repo-key>)" env -u GITHUB_TOKEN gh … -R <owner/repo>`.

## 6. The list template

**Main round** (`improve-listNN[.M].md`), shown in English; a Hungarian round uses the
Hungarian column of section 4:

```markdown
# `listNN` — <title>

> **Status:** `In specification` (<YYYY-MM-DD>) — <half sentence>
> **Branch:** `improve-listNN`
> **Source:** <issue-URL>, <issue-URL>      (only if the round's source is a GitHub issue; `improvement-gate.py issues` reads it)
>
> <the round's goal in the User's words, with a date; where it starts from (`main` <sha>)>

## 1. Scope                     (in / out)
## 2. Measured state (<date>, `main` <sha>)      (measurement, with file:line references)
## 3. Decisions                 (`LNN-D1` …, each built on a measurement or a closed question)
## 4. Questions                 (`Q1` …, open / closed, the answer and where it went)
## 5. Execution packages        (`P1` … — which decision it carries out)
## 6. Acceptance tests          (`E1` … — measurable, decides whether it is done)
### 6.1 Testing                 (the ```framework-test block + reasoning; the --auto --dry-run output)
## 7. Log                       (dated lines)
## 8. Execution instructions    (order, one commit per package, stopping)
## 9. Documentation             (page | section | change | decision — with grep measurement)
```

**Bug fix** (`bugfix-<date>-<slug>.md`) — the same two header lines (`Branch:` `bugfix/<slug>`),
shorter: `1. Scope`, `2. Measured state` (the bug reproduced on today's `main`),
`3. Decisions` (`BF-D1` …), `4. Questions` (if any), `5. Execution packages`,
`6. Acceptance tests` (including the test that reproduces the bug; below it `### 6.1 Testing`),
`7. Log`, `8. Execution instructions`, `9. Documentation`.

**The `6.1 Testing` subsection** in both (the numbering of the sections does not change — the
gate reads the `## ` titles):

````markdown
### 6.1 Testing

<which skip is exempted, and why; the round closes with the targeted run — the cases its diff
can affect (`tests/run-framework-test.py --auto --dry-run --plan <list>` lists them with the
reasons once the packages exist)>

```framework-test
type: targeted        # targeted = the cases of the round's diff (token-free) | e2e = the same + the end-to-end run
skip_exemptions: []   # - name: <case> / reason: <reason>
```

Whether a development cycle is tried out (the end-to-end run, or a live cycle with
`asdev-cycle-trial`) is not decided here: the implementing skill asks the User at the end of the
round. `type: e2e` goes into the block only if the User answered so then.
````

**The `-tasks.md`** in both:

```markdown
# `<name>` — <title>: task list and status

> Status of the items of `improvements/improvement-cycles/<name>.md`. `[x]` = done, `[ ]` = to do.
> Branch: `<branch>` (from `main` <sha>). Execution starts only after validation, at the User's signal.

## A. Intake
## B. Specification        (one line per `Q…`; one line for the validation)
## C. Execution            (one line per `P…`)
## D. Merge                (merge, `chore: improvement-status`, release decision)
```

The **Documentation section** is always built from measurement: `grep` for the changing
concepts in the `docs/hu` and `docs/en` trees, on the landing pages (`README.md`,
`README-HU.md`), in `ale-spec-directory-structure.md`, in
`improvements/framework-development.md` and in the meta-prompt; a page that is not affected is
stated too, marked "measured".

**Every decision gets its rows in the same step.** A new or rewritten decision — at the intake, and just as much
when the specification is extended later in the session (a new question, a new decision) — gets its rows in the
Documentation section in the same step, from a `grep` measure; a decision without an effect gets a
"measured: not affected" row naming it. "The implementation will measure it" is not a row. The User does not have
to ask for it. The gate measures it: `improvement-gate.py doc-check <list>` blocks on a decision of section 3 without
a row (a range `LNN-D29`–`LNN-D32` counts), `can-implement` calls it, and `can-merge` blocks on an affected row
whose page did not change in the round's diff. The rule holds for the lists in specification, validated or in
implementation; a closed round is the past.

## 7. Closing message

Every skill ends with a short message: what was made (files, commit), and **the exact next
command**. **Only a successful close of `asdev-validate-improvement` recommends `/clear`**
(before execution, so that `impl` starts with a fresh context); the other skills do not.

## 8. The cycle trial — the test LLD

Whenever an asdev skill recommends or starts a **cycle trial** (the closing question of
`asdev-impl-improvement-from-spec`, or a live trial a list's decisions name), it **offers** that the trial runs from
the **test LLD**: `tests/test-LLD.md` — the low-level design of the M1 order-service module (its API, the rules
M1-R1–R7, three cycles with acceptance criteria, defaults, test levels, open questions). The file is part of the
asdev tooling, not of the product: it is not installed, and nothing under `prompts/` names it. Its master copy lives
in Confluence (the LLD's header says where); the repository's file is the mirror the trial gives to the trial
project.

The offer is one question with a recommendation (common rule 2.), and the User decides:

- **how many cycles** — 1. the core (orders in memory, M2 called), 2. wiring M2 / M3, 3. the cancellation;
- **which steps** — e.g. only `01`–`04`, or the whole cycle (`00`–`08`).

The default recommendation: **the first cycle, up to the phases the round touched** (a changed planning phase →
up to that phase; a change of the cycle end → the whole cycle). The answer goes into the Log. The Haiku end-to-end
run (`--type e2e`) keeps its own input (the `textkit` example), unless the User picks the LLD for it too at this
question. How the trial runs is the job of `/asdev-cycle-trial` (agreement, fresh clone of the empty trial
repository, installation, the `/as-` commands with answer sheets, a protocol with the durations and the errors,
sweeping back).

