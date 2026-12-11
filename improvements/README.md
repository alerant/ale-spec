# `improvements/` — the framework's development toolkit

This folder is needed for the **own development** of the framework (ale-spec): the files of the
development rounds, the skills and agent that drive a round, their scripts and their installer.
**It is not part of the product:** it is not installed into the target project, the product's
installer (`install.sh`, `install.ps1` in the repo root) does not touch it, and it is outside the
scope of `lang-parity-check.py` and `product-text-check.py`. It is written in English, and for
Claude Code only. The skills work in the User's language (English or Hungarian): a round's files
are in the round's language, fixed by the field name of the list's first header line (`Status:` →
English, `Állapot:` → Hungarian).

## The folder's structure

```
improvements/
  improvement-cycles/          the rounds' files: improve-listNN[.M].md + -tasks.md (+ -notes, -validation),
                               and the bug fixes: bugfix-<date>-<slug>.md + -tasks.md
  improvement-prompts/
    asdev-common.md            the shared rules of the nine skills (model guard, commit forms, token, template, the two languages' vocabulary)
    skills/asdev-*/SKILL.md    the source of the nine developer skills
    agents/improvement-validator.md   the source of the checking agent
  scripts/
    improvement-status.py      generating and checking the status table
    cycle-trial.py             the cycle trial's helper: reset, clone, seed, snapshot, run, merge-pr, report (asdev-cycle-trial)
    improvement-gate.py        the gates: next-number, doc-check (every decision has a Documentation row), can-implement (calls doc-check), can-merge (with a green targeted framework-test run, and every affected Documentation page changed), issues (the Source: line), release-issues (the issues fixed in a release)
  ../tests/cycle-trial/        the cycle trial's answer sheets (answers/<step>.<lang>.md) and recorded states (states/<step>/)
  ../tests/test-LLD.md         the test LLD: the input of a cycle trial (asdev tooling, not installed — asdev-common.md 8.)
  meta-improve-prompts.md      the knowledge base: the workflow, the prompt files, the design principles, the rules
  meta-improve-history-hu.md   the rounds' history (Hungarian archive), read only by search
  framework-development.md     the development process: the two stages, the checks, the statuses, the release, the framework's tests
  improvement-status.md        generated table: where each round stands
  improvement-history.json     the fixed rows of the old rounds with free-text headers
  install.sh                   the installer of the skills and the agent
  README.md                    this file
```

## The nine skills and their order

```
  /asdev-create-improvement-spec ─┐
  /asdev-create-plugin ───────────┤
  /asdev-report-bug ──────────────┼─→ /asdev-validate-improvement ─→ /clear ─→ /asdev-impl-improvement-from-spec ─→ /asdev-merge-and-release
  /asdev-create-spec-from-issue ──┘        (always the second step)

  /asdev-brainstorm  — any time, before the round: a conversation about the framework; if it becomes a round,
                       it gives the intake command (/asdev-create-improvement-spec brainstorm: NN)
  /asdev-cycle-trial — at the User's request, typically at the end of the implementation (the closing question's
                       answer (c)): a live cycle on alerant/ale-spec-test from the test LLD
```

| skill | what it does | status after |
|---|---|---|
| `/asdev-create-improvement-spec [goal]` | updates `main`, offers the next number (or a sub-number), opens a branch (`improve-listNN`), writes the list and the `-tasks.md` with the Documentation section, commits | `In specification` (`Specifikáció alatt`) |
| `/asdev-create-plugin [name and goal]` | a new factory plugin: taking up a round tailored to a plugin — `command` type only (an `mcp` / `agent` need is an instance of the factory plugin, a command line is an instance of `command`); the plugin's questions (name, point, the rule of the four statuses, the stable `id`, the `check`, the `plugin_settings`, the names of the secrets), the list's usual packages (the plugin's files modelled on `templates/`, T0 cases, the `plugins.md` row); the implementation follows the usual path | `In specification` |
| `/asdev-report-bug [description]` | asks for the bug's details, reproduces it on today's `main`, opens a `bugfix/<slug>` branch, writes a fix list, commits | `In specification` |
| `/asdev-create-spec-from-issue <URL\|file>` | the same from a GitHub issue (or an issue file); compares the report's version with today's `main`; after confirmation it sets the issue's labels and the `in-progress` label with a "taken up" comment; the `Source:` line goes into the header | `In specification` |
| `/asdev-brainstorm [topic \| NN]` | a conversation about the framework: brainstorming, a question, how something works — from the source, with `file:line`; it writes only its gitignored working file (`improvements/brainstorm/NN-<slug>.md`), does not commit; if it becomes a round, it gives a ready `/asdev-create-improvement-spec` command | — |
| `/asdev-validate-improvement <list>` | has the list checked with fresh eyes by the `improvement-validator` agent, fixes what is fixable, asks about the rest, commits | `Ready for implementation` (`Végrehajtásra kész`) |
| `/asdev-impl-improvement-from-spec <list>` | after the gate (`can-implement`) implements package by package, ticks, commits; at the end of the round it runs the targeted framework test (only what the round changed; stops on a red run), then asks the User whether to try out a development cycle; after an interruption the same command resumes | `In implementation` (`Végrehajtás alatt`) → `Implementation done` (`Végrehajtás kész`) |
| `/asdev-cycle-trial [agent] [steps]` | a live development cycle, fully automated: agrees on the agent (default `claude` + Sonnet), the LLD's cycles and the steps; empties `alerant/ale-spec-test`, clones it fresh, puts the test LLD into `docs/`, installs ale-spec, runs the `/as-` commands with answer sheets (`tests/cycle-trial/answers/`) — a late step alone after an artificial history (`seed`) —, writes a protocol (command, agent, duration, errors) into the calling round's Log, and sweeps the repository back; helper: `improvements/scripts/cycle-trial.py` | — |
| `/asdev-merge-and-release <list>` | after the gate (`can-merge`, also asks for a green targeted framework-test run) merges into `main`, updates the table; closes the issues of the list's `Source:` line (`completed`, a comment with the merge SHA); on request prepares a release with a version-number proposal; push, release and the issue steps only with confirmation | `Merged to main` (`Master merge kész`) |

The skills run **only on a manual call** (`disable-model-invocation: true`) — none of them starts
on its own. The specifying skills (`create`, `create-plugin`, `report-bug`, `from-issue`, `validate`) write only the round's
files and the status table, the conversational `brainstorm` only its own working file. After validation, before implementation, `/clear` is needed so that
`impl` starts with a fresh context.

## Installation

```bash
improvements/install.sh            # with a symbolic link: editing the source takes effect immediately
improvements/install.sh --copy     # by copying
improvements/install.sh --force    # also overwrites a foreign skill / agent of the same name
```

The installer installs into the repo's `.claude/skills/` and `.claude/agents/` folders (`.gitignore`
excludes them), always updates its own earlier installation, and writes the session's model into
`.claude/settings.local.json`. The skills appear in a **new** Claude Code session.

## The model: always Opus 5.5

The frontmatter of the skills and the agent says `model: claude-opus-5-5` — for a skill this applies only to
the first turn, so the installer also sets the session's model (`"model": "claude-opus-5-5"`
in `.claude/settings.local.json`), and every skill checks its own model before every step:
if it is not Opus 5.5, it stops and recommends the `/model claude-opus-5-5` command.

## The gates and the table

```bash
python3 improvements/scripts/improvement-status.py           # regenerating the table
python3 improvements/scripts/improvement-status.py --check   # before every round commit
python3 improvements/scripts/improvement-gate.py next-number [--under N]
python3 improvements/scripts/improvement-gate.py doc-check <list>      # every decision of section 3 has a row in section 9
python3 improvements/scripts/improvement-gate.py can-implement <list>
python3 improvements/scripts/improvement-gate.py can-merge <list>      # also asks for a green targeted tests/run-framework-test.py run covering the round
python3 improvements/scripts/improvement-gate.py issues <list>         # the issue URLs of the header's `Source:` line
python3 improvements/scripts/improvement-gate.py release-issues <tag>  # the issues of the rounds merged since the tag (for the release notes)
```

The details of the process: `framework-development.md`; the rules and the knowledge base:
`meta-improve-prompts.md`; the rounds' history: `meta-improve-history-hu.md` (Hungarian, read by search).
