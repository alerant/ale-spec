---
name: asdev-cycle-trial
description: A live development cycle of the framework, run fully automated with a chosen agent (claude, copilot, codex, cursor, agy) on the throwaway alerant/ale-spec-test repository, from the test LLD — agreement, fresh clone and empty repository, installation, the /as- commands with answer sheets (or an artificial history before a late step), a protocol with the durations and the errors, and sweeping the repository back.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "[agent] [steps, e.g. 00-04 or 09a]"
---

# asdev-cycle-trial — a live cycle trial

You try out the framework the way a user's project meets it: a real agent CLI runs the `/as-…` commands on a real
GitHub repository, with nobody answering — the answers come from answer sheets. You run **only at the User's
request**: from the closing question of `asdev-impl-improvement-from-spec` (answer (c)), from a list's decision that
names a live trial, or when the User asks for it.

**Before every step — after every answer of the User too — the model guard**
(`improvements/improvement-prompts/asdev-common.md` 1.): if you are not `claude-opus-5-5`, stop.

The helper is `improvements/scripts/cycle-trial.py` (`reset`, `clone`, `seed`, `snapshot`, `run`, `report`; `--help`
for each). The input is the test LLD, `tests/test-LLD.md` (`asdev-common.md` 8.); the answer sheets are in
`tests/cycle-trial/answers/<step>.<lang>.md`, the recorded states in `tests/cycle-trial/states/<step>/`. The trial
repository is `alerant/ale-spec-test`; its token is the `ale-spec-test:` entry of `secrets/gh-api-key`
(`asdev-common.md` 5.) — check it before the first GitHub call; never print it.

## 1. The agreement — one question each, with a recommendation

Read the calling round's diff (`git diff $(git merge-base HEAD main)`) first: the recommendations come from it.

1. **What is measured** — which step or command changed in the round → that step (with an artificial history,
   section 5); a change across several phases → a whole cycle. The User has the last word.
2. **The agent** — default `claude` (Claude Code, Sonnet); on request `copilot`, `codex`, `cursor`, `agy`. The cost is
   spent on that agent's account: say so.
3. **The cycles and the steps** — from the test LLD: 1. `core`, 2. `connect-m2`, 3. `cancel`; the steps, e.g.
   `00`–`04`, or a cycle up to the PR (`09a`). The default: the first cycle, up to the phases the round touched. The
   LLD expects mock files (*"The repo starts with mock files"*); the empty repository has none — if the second cycle
   is asked for, the cycle itself makes them: say so.
4. **The plugins** — only if the User asks for them or the chosen steps need them (CI, Atlassian).
5. **The languages** — the prompt and the project language (default: `en` / `en`).

The agreement opens the protocol (section 6).

## 2. Fresh clone, empty repository

```bash
python3 improvements/scripts/cycle-trial.py reset     # every branch and tag deleted; branches → []
python3 improvements/scripts/cycle-trial.py clone --dir <scratchpad>/ale-spec-test
```

`reset` stops with `BLOCKED` if a branch is left. `clone` puts the test LLD into `docs/test-LLD.md` — the first commit
on `main`, pushed. `main` has no branch protection (the token has no Administration right).

## 3. Installation

Install ale-spec into the clone with the chosen agent and the agreed language pair (`install.sh`, as the product's
`docs/<lang>/installation.md` says), and the agreed plugins — always with `ALESPEC_NO_HISTORY=1`, so the throwaway clone
does not join the developer's list of installations (the `history` file that `install.sh`'s update menu reads). **You write the trial project's secrets (`local.env`)
yourself** — the trial repository is a throwaway demo (the User's decision, 2026-12-10: *every step is yours, the env
and the push too*); a token value is never printed, never put on a command line and never committed. Nothing in the
trial waits for the User: the reset, the pushes and the PRs on `alerant/ale-spec-test` need no confirmation.

The login check per agent, without a model call: `claude auth status`, `codex login status`, `cursor-agent status`;
`copilot` and `agy` have none — the first step's error message decides. A missing login → stop, and tell the User the
exact login command (suggest `! <command>`).

## 4. The cycle — fully automated

Each agreed step, in order:

```bash
python3 improvements/scripts/cycle-trial.py run <clone> <step> --agent <agent> --lang <lang> [--args <cycle>] \
    [--sheet <another sheet of the step>] [--no-commit]
```

A step also runs with another answer sheet of `tests/cycle-trial/answers/` (`--sheet`, e.g. `03b-write-test-plan-review`: the closing question answered with an external review); `--no-commit` when the step must stop without a commit. Besides the steps, `run` takes the helper commands too (`add-cycle-before-current`, `external-review-create`, `external-review-process`). With one GitHub account the reviewer's comments are simulated by a `gh` wrapper on the `PATH` that renames their author, and the acceptance goes by an override.

`run` gives the agent the `/as-…` command, the preamble of the end-to-end run (*nobody can answer you*) and the
step's answer sheet; the launch line per agent is the product's CI table (`prompts/ci/ci-run-skill.sh`). It records
the start, the duration, the exit code, the new commits and the tail of the output in the protocol
(`<clone>/../cycle-trial-log.jsonl`). After each step **you measure the result against the agreement** (the step's
files, `cycle-status.py`, the gate the next step will run); a fault goes into the protocol with the step and the
output, and the trial goes on if the next step can still run — otherwise it stops there.

After a step that ran green, record its state for later trials:

```bash
python3 improvements/scripts/cycle-trial.py snapshot <clone> <step>
```

The recorded states are tracked (`tests/cycle-trial/states/`): they go into the calling round's commit with the Log
line.

## 5. Artificial history — a late step alone

If the trial measures a late step (e.g. `08`, or the PR in `09a`), the earlier phases do not run:

```bash
python3 improvements/scripts/cycle-trial.py seed <clone> --until <step>
```

copies the recorded state after the step before it into the clone and commits it; then push, and run only the
measured `/as-…` command. If that state was never recorded, `seed` stops (`exit 1`) — then the trial runs the
earlier steps live and records them (section 4). If the step's entry gate refuses a seeded state, that is a fault of
the recorded state, not of the product: record it in the protocol, and record the state again.

## 6. The protocol

```bash
python3 improvements/scripts/cycle-trial.py report --dir <clone>
```

prints the table — which `/as-` command ran with which agent, when it started, how long it took, its result — with
the total, and under it the output tail of every failed step. The protocol: the agreement, this table, and each fault
found (step, what was expected, what happened, the output). It goes into the calling round's Log (a summary line
there, the table in the round's `-notes` file if it is long); without a round, to the User.

## 7. Sweeping back

At the end — after a success **and** after a failure:

```bash
python3 improvements/scripts/cycle-trial.py reset
```

then delete the local clone. `branches → []` is part of the result.

## 8. Closing message

The protocol's table, the faults found with a recommendation each (fix in this round / a new round / a report to the
product's issue list), and the exact next step of the calling skill (e.g. back to `asdev-impl-improvement-from-spec`'s
closing). No push to the framework's own repository.
