---
name: as-synchronize-cycle
description: "alespec - helper command. Synchronizing a cycle after an out-of-turn bug fix (L16-D12) — ONE entry point, two branches. Branch A: returning to the suspended cycle it brings in the fresh main branch (rebase if not pushed; merge if there is a PR on it), deletes the suspension marker, and hands over to the revalidation (05-analyze). Branch B: for the unincorporated 'bugfix-XX/' bug reports it tells from which phase the cycle has to be walked again. It overwrites no approved artifact, and runs no phase itself."
output:
  - "the cycle branch with the fresh main branch (branch A)"
  - "deleting specs/cycle-NN-<name>/suspended.md, committed (branch A, L16-D31)"
  - "the list of the phases to walk again and the first command (branch B)"
next: as-analyze
scripts:
  - "scripts/cycle-status.py — where the cycle stands, and which bug report waits to be incorporated"
---
# Synchronize cycle — synchronizing a cycle after an out-of-turn bug fix
<!-- INCLUDE:lang/output-language.md#output-language -->

This is **not a phase** but a helper command (L16-D12): it **routes and keeps the books**, the phases are run by the user. **One entry point, two branches** — you read the situation from the disk, not from the conversation:

| What you find in the folder of the cycle | Branch |
|---|---|
| `suspended.md` (`as-report-bug` suspended the cycle because of a separate bugfix cycle) | **A** |
| `bugfix-XX/bug-report.md` with the `<status:bugfix_recorded>` status, and the cycle is already past the reading phase | **B** |
| both | first **A**, then **B** |
| neither | nothing to do |

<!-- INCLUDE:lang/synchronize-cycle.md#nincs-teendo -->

> **The suspension rule of `context-check` does NOT apply to this skill** — it is exactly this skill that resolves the marker.

<!-- INCLUDE:shared/context-check.md -->

---

## What you do NOT do

- **You do not overwrite an approved, committed artifact** (L16-D12/1). Rewriting `spec.md` → `plan.md` → `tasks.md` would lose the trace of the approval, and the `DoD` would change under code already written. Instead: **revalidation** — `05` tells on the fresh main branch whether anything has to change; after most bug fixes it is a `PASS`.
- **You run no phase** (L16-D12/2, `PE1`). The phases are separate skills, with their own entry gate, approval and `/clear` boundary. You tell what comes next, and hand over.
- **You do not look for a bugfix branch.** The branch of the bugfix cycle is typically deleted after the merge, and several of them may have landed meanwhile — the reference point is the **main branch** (see A/2).

<!-- INCLUDE:shared/python-cmd.md -->

---

## Branch A — the bugfix cycle has landed, we return to the suspended cycle

1. **The cycle branch.** If you are not on the branch of the cycle, switch to it (`git switch feature/cycle-NN-<cycle-name>`) — with a clean working tree; with uncommitted work ask first.
2. **What changed on the main branch since the branching point** — the reference point is `main`, not the bugfix branch:
   ```bash
   git fetch origin
   git diff --name-only "$(git merge-base HEAD origin/main)" origin/main
   ```
   _(Without a remote use `main`; `main` is replaced by the `<field:f_main_branch>` field of `conventions.md`.)_
3. **Bringing in the fresh main branch — per `BR1`, not with a hard-coded rebase:**
   - the branch is **not pushed / has no PR** → `git rebase origin/main`;
   - the branch **is pushed** → `git merge origin/main` (rewriting a pushed branch would spoil other people's work).
   On a conflict **do not invent the resolution**: list the conflicting files, and in an unclear case STOP, the user decides.
4. **Deleting the marker — committed** (L16-D31), from here on the phase skills do not stop:
   ```bash
   git rm specs/cycle-NN-<cycle-name>/suspended.md
   git commit -m "cycle-NN: synchronize-cycle"
   ```
5. **Handing over to the revalidation.** The plan of the cycle was made on the old base (the logic of `PW2`): the next step is **always** `05-analyze`, **regardless of where the cycle stands**. If it were skipped, the entry of `09` notices it — the `<field:f_validated_base>` field of `analyze-report.md` shows an older main-branch SHA.

<!-- INCLUDE:lang/synchronize-cycle.md#zaro-uzenet-a -->

---

## Branch B — the bug report went into the running cycle, but the cycle is already past the reading phase

In planning (`02`–`04`) the `bugfix-XX/` folder is simply an **input**: the next `02` / `03a` reads and incorporates it in the normal course. Branch B is the case of the **override** — when the user asked for the fix in the running cycle even after planning.

1. **The unincorporated bug reports:** every `specs/cycle-NN-<cycle-name>/bugfix-*/bug-report.md` whose **Status** field is `<status:bugfix_recorded>`.
2. **Where the cycle stands:**
   ```bash
   python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name>
   ```
3. **From where it has to be walked again:** if the bug report changes **behavior** (a new or modified acceptance criterion), from `02`; if it only touches the realization, from `03a` — and from there every phase in the usual order (`03a` → `03b` → `04` → `05` → `06` → …), with the usual entry gates and approvals. The phase **extends** the approved artifact, it does not rewrite it — per the phase skill's own rules.
4. **The trace of the incorporation:** the phase reading the bug report writes its status as `<status:bugfix_incorporated> (cycle-NN, <phase>)` on incorporating it, in its own phase-closing commit. At the end you only check whether a `<status:bugfix_recorded>` bug report is left.

<!-- INCLUDE:lang/synchronize-cycle.md#zaro-uzenet-b -->

> **There is no file-intersection gate** (L16-D15): `05` does the full job; a file intersection would only measure the **code** conflict, not the **spec** conflict.
