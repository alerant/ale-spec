---
name: as-small-change
description: "(descriptions.json)"
output:
  - "one commit on an own short branch (`small-change-<slug>` with the branch-name template of conventions.md); without a PR fast-forwarded onto the main branch, with a PR the push and PR-opening command"
  - "test-runs/small-change/<UTC timestamp>/ — the result of the fast tests and the fast static checks (gitignored, not cycle evidence)"
scripts:
  - "scripts/main-ahead-check.py --skill as-small-change — the format of conventions.md and the Review and merge field"
  - "scripts/git-preflight.py --json — it starts on the main branch, with a clean working tree"
  - "scripts/small-change-check.py — the size guard"
  - "scripts/run-tests.py --table-source conventions --type gyors — the fast tests"
  - "scripts/plugin-run.py --point implement_check --strict — the fast checks"
  - "scripts/cycle-open.py --create <slug> --flow small-change — the short branch"
  - "scripts/version-bump.py --small-change — a PATCH bump, only on explicit request"
  - "scripts/phase-commit.py --phase small-change — the commit, the secret protection and the merge"
shared:
  - "shared/python-cmd.md"
  - "shared/commit-no-ask.md"
---
# Small change — a tiny change that leaves behavior untouched, outside a cycle
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->

This is **neither a phase nor a cycle**, but a crutch: **for a POC and a quick intervention, really only for a very small change that leaves behavior untouched** (e.g. rewriting a config map, a typo in a setting). There is no spec, plan, code review or cycle folder; there is one paragraph of plan in the conversation, a size guard, the fast tests, the fast static checks and **one approval**. **For production code this is not the quality route:** there `/as-quick-flow` (a small, bounded task) or a full cycle (`/as-add-cycles`) applies.

> **Context check: there is NONE here** — a small fix can come in the middle of a long session too; do not ask for `/clear`.

**In every run, at the start and in the approval question too, state it in one line:**

<!-- INCLUDE:lang/small-change.md#figyelmeztetes -->

---

## Hard contract — what you may write

| Operation | Allowed? |
|---|---|
| The described small change in the codebase (the files named in the plan) | ✅ yes |
| Writing or modifying a test file | ⛔ **FORBIDDEN** — what needs a test is a behavior change: quick-flow or a full cycle |
| A file under `specs/`, a cycle folder, the roadmap | ⛔ **FORBIDDEN** |
| `conventions.md` | ⛔ **FORBIDDEN** — a convention change is the job of `/as-project-setup`; to the user: <!-- INCLUDE:lang/conventions-redirect.md#parancs --> |
| A commit, opening a branch, a merge by hand (`git commit`, `git switch -c`, `git merge`) | ⛔ **FORBIDDEN** — the scripts below do it |
| A push | ⛔ **FORBIDDEN** — in a PR project the closing message gives the command, the user runs it |

---

## 1. Entry — where it may start

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/main-ahead-check.py --skill as-small-change
python3 <platform-scripts-mappa>/git-preflight.py --json
```

- `main-ahead-check.py` `exit 1` → **STOP**: print its output verbatim (an old-format `conventions.md`, or an undecided **Review and merge** section — the recommendation and the `/as-project-setup …` command are in it).
- By the `next` field of `git-preflight.py`:
  - `no-vcs` → **STOP**, it does not even start: <!-- INCLUDE:lang/small-change.md#no-vcs -->
  - the `head` is not `main` (`own-cycle`, `foreign-cycle`, `detached`) → **STOP**: <!-- INCLUDE:lang/small-change.md#futo-ciklus -->
  - `dirty` → **STOP**: the small-change path starts with a clean working tree, on the main branch; ask the user to commit or set aside their own change, and call it again;
  - `pull` → `python3 <platform-scripts-mappa>/git-preflight.py --pull`, then on; the other values (`branch`, `push-first`, `tools-missing`) → on.

---

## 2. The size verdict in advance — BEFORE writing code

Decide from the description whether the task is small. It is **not small**, and the skill **does not start it**, if the task:
- affects behavior (a different output, a different decision, a different error handling towards a user or a caller);
- is a new feature, a new endpoint, a new command;
- touches several components, or would need a test (a new or a modified test).

Then you write no code; you recommend by the size, with the exact command:

<!-- INCLUDE:lang/small-change.md#elutasitas -->

If it is small: **one paragraph of plan in the conversation** — what you change, in which file (`file:line`), and **one sentence on why it does not affect behavior**. You do not ask a separate approval for it; the approval at the end is one, and it is for the diff.

---

## 3. The change and the size guard

Make the change — only in the files named in the plan. Then:

```bash
python3 <platform-scripts-mappa>/small-change-check.py
```

- `exit 0` → it fits (the limit is the **<field:f_small_change_limit>** field of `conventions.md`, by default 3 files / 30 lines; touching a test file is an overrun too);
- `exit 1` → **STOP**: print its output verbatim — the level and the exact command (up to three times the limit `/as-quick-flow input: …`, above it `/as-add-cycles`) come from the script. **No commit, the change stays in the working tree**: the user can take it on from there on the recommended route.

---

## 4. The checks

Every `gyors` (fast) row of the test table of `conventions.md` and the plugin instances of the `implement_check` anchor (the quick checks) — into one shared, gitignored run folder (`<UTC>` = `date -u +%Y-%m-%dT%H-%MZ`):

```bash
python3 <platform-scripts-mappa>/run-tests.py --table-source conventions --conventions conventions.md \
  --type gyors --round-dir test-runs/small-change/<UTC>/local
python3 <platform-scripts-mappa>/plugin-run.py --point implement_check --strict \
  --round-dir test-runs/small-change/<UTC>
```

- Both `exit 0` → on.
- `run-tests.py` `exit 2` saying there is no `gyors` row → not a failure: in the approval question you state that no fast test ran, and why.
- Any other non-zero code (a failed test, a quick check that failed or did not even start, a table, instance or environment error; a call of an `mcp` / `agent` instance: the printed call, then `--resume`, and its code decides) → **STOP**, with the gist of the output. **No commit, the change stays in the working tree**; recommend by the level of the size guard: <!-- INCLUDE:lang/small-change.md#megallas -->

The result made here is **not cycle evidence** (it stands under `test-runs/`); there is no code review.

---

## 5. One approval

In one question, together with the POC warning: the summary of the diff (`git diff --stat` and the essential lines), the behavior sentence, the result of the checks, and the way of merging (by the **PR submission** field of `conventions.md`: without a PR a fast-forward onto the main branch; with a PR the push and PR-opening command):

<!-- INCLUDE:lang/small-change.md#jovahagyas-kerdes -->

The approval is for the diff, the behavior sentence **and** the merge. If the user asks for a change, make it, and repeat from step 3.

**Version:** by default you **do not bump** — the change goes out with the version of the next cycle. Only if the user **explicitly asks**, the commit carries a `PATCH` bump too (step 6).

---

## 6. Branch, commit, merge — after the approval, without asking

<!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

1. **The short branch** from the main branch (the change comes along with the working tree):

   ```bash
   python3 <platform-scripts-mappa>/cycle-open.py --create <slug> --flow small-change [--jira <key>] --json
   ```

   The `<slug>` is the short, kebab-case name of the change (`config-timeout`). `exit 2` saying `<jira>` stands in the branch-name template → ask for the ticket number, and call it again with `--jira`; another `exit 1`/`2` → pass on the recommendation of the output, and stop.
2. **Only on explicit request — the `PATCH` bump:**

   ```bash
   python3 <platform-scripts-mappa>/version-bump.py --small-change
   ```

   `exit 2` (versioning is not decided, or `VERSION` is missing) → **STOP**, the output gives the `/as-project-setup` command; `exit 1` (the project's sync command failed — the bump was rolled back) → **STOP**, with the output. The commit carries the files of the `CHANGED` lines by itself.
3. **The commit and the merge are one call** — the message by the commit format of `conventions.md` (the Jira prefix too):

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase small-change --message "<the message by conventions.md>"
   ```

   After the secret protection the script commits, and without a PR merges onto the main branch with a fast-forward, then deletes the branch; with a PR the branch stays. `exit 1` (a secret, or no fast-forward possible) → print its output verbatim, and stop — no merge happened.

## 7. Closing message

Pass on the output of `phase-commit.py` **verbatim** (the commit line, the link of the description, without a PR the fact of the merge, with a PR the push command and the PR opening); after it the POC warning in one line, nothing else. You recommend no next skill, and no `/clear` is needed.
