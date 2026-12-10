---
name: as-synchronize
description: "(descriptions.json)"
output:
  - "the cycle branch with the fresh main branch (branches A and C)"
  - "deleting specs/cycle-NN-<name>/suspended.md, committed (branch A)"
  - "the list of the phases to walk again and the first command (branch B)"
next: as-analyze
scripts:
  - "scripts/phase-commit.py"
  - "scripts/cycle-status.py — where the cycle stands, and which bug report waits to be incorporated"
---
# Synchronize — synchronizing (the cycle branch, the suspension, the bugfix)
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->

This is **not a phase** but a helper command: it **routes and keeps the books**, the phases are run by the user. **One entry point, three branches** — you read the situation from the disk and from git, not from the conversation:

| What you find | Branch |
|---|---|
| `suspended.md` in the folder of the cycle (`as-report-bug` suspended the cycle because of a separate bugfix cycle, or `as-add-cycle-before-current` because of a priority cycle) | **A** |
| `bugfix-XX/bug-report.md` with the `<status:bugfix_recorded>` status, and the cycle is already past the reading phase | **B** |
| no marker, but the main branch is ahead: new commits landed on it since the cycle branch was branched off (see below, *Whether the main branch is ahead*) | **C** |
| `suspended.md` and a bug report | first **A**, then **B** |
| a bug report, and the main branch is ahead | first **C**, then **B** — the bug report then goes into the plan on the fresh base |
| neither | nothing to do |

<!-- INCLUDE:lang/synchronize-cycle.md#nincs-teendo -->

> **The suspension rule of `context-check` does NOT apply to this skill** — it is exactly this skill that resolves the marker. The gate of the format marker and of the bound-value fields does not stop it either: the updated `conventions.md` of the main branch is brought over exactly by the merge-in; if it is still old afterwards, the entry of the next phase asks for `/as-project-setup update` — do not run that on the cycle's branch before it.

<!-- INCLUDE:shared/context-check.md -->

**Whether the main branch is ahead** (only with VCS; in a No-VCS project branch C does not exist):

```bash
git fetch origin
git log --oneline HEAD..origin/main
git log --oneline HEAD..main
```

_Without a remote only the second line, without `git fetch`; `main` is replaced by the `<field:f_main_branch>` field of `conventions.md`. Either non-empty output → the main branch is ahead — the local main branch counts too: another cycle may have been merged without a PR and not pushed yet._

**The target of bringing it in** (`<target>` in the steps below):
- without a remote, the local `main`;
- the local `main`, if `origin/main` is its ancestor (`git merge-base --is-ancestor origin/main main` → `exit 0`): the local one is ahead;
- `origin/main`, if the local `main` is its ancestor (`git merge-base --is-ancestor main origin/main` → `exit 0`);
- if neither is an ancestor of the other, the two have diverged: **STOP** — the main branch has to be put in order first, then run this skill again:
  ```bash
  git switch main && python3 <platform-scripts-mappa>/git-preflight.py --pull
  ```

---

## What you do NOT do

- **You do not overwrite an approved, committed artifact.** Rewriting `spec.md` → `plan.md` → `tasks.md` would lose the trace of the approval, and the `DoD` would change under code already written. Instead the cycle goes on on the fresh base: if it is already past the analysis, `05` tells on the fresh main branch whether anything has to change — in most cases it is a `PASS`.
- **You run no phase** (`PE1`). The phases are separate skills, with their own entry gate, approval and `/clear` boundary. You tell what comes next, and hand over.
- **You do not look for a bugfix branch.** The branch of the bugfix cycle is typically deleted after the merge, and several of them may have landed meanwhile — the reference point is the **main branch** (see A/2).

<!-- INCLUDE:shared/python-cmd.md -->

---

## Branch A — the cycle that caused the suspension has landed, we return to the suspended cycle

0. **Has the cycle that caused the suspension (a bugfix or a priority cycle) really landed** — a machine check, before deleting the marker:
   ```bash
   python3 <platform-scripts-mappa>/main-ahead-check.py --suspension specs/cycle-NN-<cycle-name>
   ```
   The script reads the cycle that caused the suspension from `suspended.md` (from the `<field:f_bugfix_cycle>` or the `<field:f_priority_cycle>` field), and checks in the `specs/roadmap.md` of the main branch whether it is closed (`✅` — `09b` writes it before the merge). `exit 0` → go on; `exit 1` → **STOP**: the bugfix cycle is not on the main branch yet, the suspended cycle would continue without it — say so, and give the next command of the bugfix cycle (`/as-cycle-status`); `exit 3` → the script could not decide (no cycle name in the marker, no roadmap) — ask the user whether it has been merged.
1. **The cycle branch.** If you are not on the branch of the cycle, switch to it: `git switch <the cycle branch>` — the name follows the `<field:f_branch_naming>` field of the `## <sec:cv_git_conventions>` section of `conventions.md` (the `<field:f_suspended_cycle>` field of the bugfix cycle's bug report names it too). Switch only with a clean working tree; with uncommitted work ask first.
2. **What changed on the main branch since the branching point** — the reference point is `main`, not the bugfix branch:
   ```bash
   git fetch origin
   git diff --name-only "$(git merge-base HEAD <target>)" <target>
   ```
   _(`<target>` per *The target of bringing it in* above: `main` or `origin/main`; `main` is replaced by the `<field:f_main_branch>` field of `conventions.md`.)_
3. **Bringing in the fresh main branch — by the push state, not with a hard-coded rebase:**
   - the branch is **not pushed, and has no PR** (`git ls-remote --heads origin <the cycle branch>` is empty — **and with no `origin` at all** the branch counts as not pushed) → `git rebase <target>`;
   - the branch **is pushed, or has a PR** → `git merge <target>` (rewriting a pushed branch would spoil other people's work).
   **A roadmap conflict is not a question:** if `specs/roadmap.md` is among the conflicting files, first run `python3 <platform-scripts-mappa>/roadmap-merge.py --file specs/roadmap.md` — the script merges the three git versions (common ancestor, the cycle branch, the main branch) cycle section by cycle section, and `git add`s the result (during a rebase too; there again at every stopped commit, then `git rebase --continue`). `exit 0` → the roadmap is resolved; `exit 1` → both sides rewrote the same section substantively: STOP, the script names the section. For the other conflicting files the rule is unchanged.
   On any other conflict **do not invent the resolution**: list the conflicting files, and in an unclear case STOP, the user decides.
4. **Deleting the marker — committed**, from then on the phase skills do not stop: <!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->
   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase synchronize-cycle --cycle specs/cycle-NN-<cycle-name> --no-close
   ```
   The script deletes `suspended.md`, and commits it (`cycle-NN: synchronize-cycle`); the closing message is given by point 5. `exit 1` → it stopped without a commit: carry out what the output says (for a foreign, untracked `specs/` path a deletion; `--keep <path>` only with the user's approval), and call it again.
5. **Handover** — per the section *Handover by where the cycle stands* below.

<!-- INCLUDE:lang/synchronize-cycle.md#zaro-uzenet-a -->

---

## Branch C — the main branch is ahead, without a suspension

It runs when the cycle is not suspended, but new commits landed on the main branch since the branching point (another cycle was merged, a colleague brought in a fix). This is signalled by the entry check of the phase skills, which sends here; the user can also call it directly.

1. **The cycle branch** — as in A/1.
2. **What changed on the main branch** — as in A/2.
3. **Bringing in the fresh main branch** — as in A/3: not pushed and no PR → `rebase`; pushed or has a PR → `merge`; a roadmap conflict is resolved by `roadmap-merge.py`, on any other conflict STOP, the user decides.
4. **There is no marker, nothing to delete.** The `rebase` or the `merge` is the trace itself; no separate commit is needed.
5. **Handover** — per the section *Handover by where the cycle stands* below.

<!-- INCLUDE:lang/synchronize-cycle.md#zaro-uzenet-c -->

---

## Handover by where the cycle stands (branches A and C)

The work of the cycle so far was made on the old base. What comes next depends on where it stands — read it from the evidence:

```bash
python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name>
```

| Where the cycle stands | The next step |
|---|---|
| **past the validation** (the last closed round of `test-report/validate/` is a green full round — `07` is closed; in the full flow and in the quick flow alike) | **the validation** (`/as-validate`, in a quick-flow cycle `/as-validate-quick-flow`): the validation measures the change of the brought-in code, the re-analysis (`/as-analyze`) is skipped. In the full flow then `/as-doc-sync`, then the cycle end. The PR-less cycle end (`/as-merge-deploy-test`) asks for the same: its main-branch check (`pr-round.py fresh`) only lets through a cycle validated green on today's main branch. |
| **past the analysis** (there is an `analyze/analyze-report.md` with `PASS`) | **`05-analyze`** (`/as-analyze`): the plan passed on the old base, the re-analysis looks at it on the fresh base. After `PASS` the cycle continues where it stood. If it were skipped, `06` notices it (the `<field:f_analyzed_state>` field of `analyze-report.md` shows an older main-branch SHA), and the PR-less cycle end stops at its own main-branch check (`pr-round.py fresh`). |
| **still in planning** (`02`–`04`, no analysis yet) | the **next planning phase**, with the usual command — the analysis will run on the fresh base anyway. |
| **quick-flow cycle** (the folder name is `cycle-NN_quick-flow_…`, there is no `plan.md`) | the **continuation of the quick-flow** where it stood (`/as-quick-flow input: @specs/<the folder of the cycle>`) — its closing checks run on the fresh base anyway. |

---

## Branch B — the bug report went into the running cycle, but the cycle is already past the reading phase

In planning (`02`–`04`) the `bugfix-XX/` folder is simply an **input**: the next `02` / `03a` reads and incorporates it in the normal course. The reading phase is **closed** when its document has left the draft status (`02`: `spec.md` is not `<status:draft>`; `03a`: `plan.md` is past the code half). Branch B is the case of the **override** — when the phase reading the bug report has already closed its document, or the user asked for the fix in the running cycle even after planning.

1. **The unincorporated bug reports:** every `specs/cycle-NN-<cycle-name>/bugfix-*/bug-report.md` whose **<field:f_status>** field is `<status:bugfix_recorded>`.
2. **Where the cycle stands:**
   ```bash
   python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name>
   ```
3. **From where it has to be walked again:** if the bug report changes **behavior** (a new or modified acceptance criterion), from `02`; if it only touches the realization, from `03a` — and from there every phase in the usual order (`03a` → `03b` → `04` → `05` → `06` → …), with the usual entry gates and approvals. **A phase whose document is done reopens its own:** by the shared rule of the phase skills a `<status:bugfix_recorded>` bug report is a reason to reopen, the phase incorporates it, and closes it with the usual approval and closing commit; the next phase reopens because the document before it was closed again after its own closing. The phase **extends** the approved artifact, it does not rewrite it.
4. **The trace of the incorporation:** the phase reading the bug report writes its status as `<status:bugfix_incorporated> (cycle-NN, <phase>)` on incorporating it, in its own phase-closing commit. At the end you only check whether a `<status:bugfix_recorded>` bug report is left.

<!-- INCLUDE:lang/synchronize-cycle.md#zaro-uzenet-b -->

> **There is no file-intersection gate:** `05` does the full job; a file intersection would only measure the **code** conflict, not the **spec** conflict.
