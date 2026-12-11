---
name: as-external-review-create
description: "(descriptions.json)"
output:
  - "<the cycle branch>--review-<phase> — the review branch, with the commit of the phase's draft"
  - "a PR (on GitLab an MR) opened to the cycle branch"
  - "specs/cycle-NN-<name>/external-review/pr-<N>-<spec|plan>.md — the header of the digest file (Waiting)"
next: as-external-review-process
scripts:
  - "scripts/main-ahead-check.py — the entry"
  - "scripts/external-review-check.py — can-create: the conditions and the target phase"
  - "scripts/phase-commit.py — the commit of the draft and of the header (--phase external-review)"
---
# External review create — a PR / MR on the draft of the spec or the plan
<!-- INCLUDE:lang/output-language.md#output-language -->

This is **not a phase** but a helper command: it asks for an external review on the **complete, but not yet set to done** draft of phase `02`, `03a` or `03b` of the full flow — it opens a PR (on GitLab an MR) from a review branch to the cycle branch. **Until someone else has accepted the PR, the phase does not close** (`phase-commit.py` refuses the closing commit). In every other situation you **reject** the request, with the reason — the conditions are measured by the script, not by you. If the user does not ask for a review, the phase closes the usual way; this skill is opt-in.

> **Context check: there is NONE here.** The skill is typically called at the end of the phase, in the same session.

---

## Hard contract — what you may do

| Action | Allowed? |
|---|---|
| Switching to the review branch (`<the cycle branch>--review-<phase>`), or creating it from the cycle branch | ✅ yes |
| The commit of the phase's draft and of the header of the digest file — only with the `phase-commit.py --phase external-review` call | ✅ yes |
| Pushing the cycle branch (fast-forward only), pushing the review branch | ✅ yes |
| Opening the PR / MR to the cycle branch | ✅ yes — without a separate confirmation: calling the skill is the decision |
| Rewriting the content or the **status** of the document (`spec.md`, `plan.md`), closing the phase | ⛔ **FORBIDDEN** |
| Merging or approving the PR, a `--force` push | ⛔ **FORBIDDEN** — the acceptance is the reviewer's job |
| Entering any phase at the end | ⛔ **FORBIDDEN** — you hand over |

<!-- INCLUDE:shared/path-format.md -->

---

## 1. The entry and the conditions

<!-- INCLUDE:shared/python-cmd.md -->

The cycle follows from the current branch (the cycle branch or its review branch); if it is not clear, ask. First the entry:

```bash
python3 <platform-scripts-mappa>/main-ahead-check.py --skill as-external-review-create --cycle specs/<the folder of the cycle>
```

`exit 1` → **STOP**: write out its output verbatim, with the command in it. `exit 2` → **STOP**: the reason printed.

Then the conditions — **one call**, it also gives the target phase (the skill has no phase argument: where the cycle stands follows from the state of the documents):

```bash
python3 <platform-scripts-mappa>/external-review-check.py can-create --cycle specs/<the folder of the cycle> --json
```

- `exit 1` → **rejection**: pass on the text of `error` verbatim, and stop. The reason may be: a quick-flow cycle (it recommends switching to the full flow), a provider other than GitHub / GitLab, a project without version control, no draft yet, the document already set to done, an open question or assumption, a failing closing gate, an already open review, an open item in the digest of the previous review, `HEAD` not on the cycle branch, uncommitted changes outside the cycle's folder and the roadmap, no `origin`, the remote cycle branch ahead. Fixing it is not your job — **except the uncommitted changes:** there, after the error text, offer to commit them on the current branch (the recommendation; the subject `cycle-NN: work before the external review`), or to set them aside (`git stash`); with the user's yes do it, and run `can-create` again.
- `exit 2` → **STOP**: the measurement did not run (the reason printed).
- `exit 0` → the fields of the JSON: `phase` (the target phase: `02` · `03a` · `03b`), `subject` (`spec` | `plan`), `cycle_branch`, `review_branch`, `on_review_branch`, `previous` (the digest file of the previous, closed review and its state, or `null`), `remote_has_cycle_branch`.

## 2. The review branch and the commit of the draft

1. **The branch:**
   - `on_review_branch: true` → you stay (after a rejected review you reworked the draft here);
   - otherwise, if the local review branch has a commit not on the cycle branch (`git log --oneline <cycle_branch>..<review_branch>` is not empty) → `git switch <review_branch>`; if git refuses because of the working tree, **stop**, and ask the user;
   - otherwise `git switch -C <review_branch>` — the branch starts from the cycle branch, the draft of the working tree goes with it.
2. **The commit of the draft:**

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase external-review --review-of <phase> --cycle specs/<the folder of the cycle>
   ```

   The subject is `cycle-NN: <phase>-review`. If the script says there is nothing to commit (the draft is already committed), go on; on any other `exit 1` do what the output says (for example a file outside the folder of the cycle), and call it again.

## 3. Push and the PR

1. **The cycle branch** to the remote: `git push origin <cycle_branch>` — fast-forward only, never `--force` (for a review of `03a` / `03b` this way the closing commit of `02` is up too, and the base of the PR exists on the remote).
2. **The review branch:** `git push -u origin <review_branch>`.
3. **The PR / MR** to the cycle branch — the title and the description from the template, filled in (the description into a temporary file outside the folder of the cycle — for example the system's temporary folder —, because it does not go into the commit):

   <!-- INCLUDE:lang/external-review-create.md#pr-cim -->

   ```md
   <!-- INCLUDE:lang/external-review-create.md#pr-leiras -->
   ```

   - **GitHub:** `gh pr create --base <cycle_branch> --head <review_branch> --title "<title>" --body-file <the description file>`
   - **GitLab:** `glab mr create --source-branch <review_branch> --target-branch <cycle_branch> --title "<title>" --description "$(cat <the description file>)" --yes` (without `--yes` `glab` would ask interactively)

   The output is the URL of the PR / MR; the number (`<N>`) is the end of the URL. If the call fails (no login, no permission), **stop**: pass on the output — the review branch and the commits stay, the call can be repeated.

## 4. The digest file

The number of the PR is known only now — the file is born now, without a temporary name: `specs/<the folder of the cycle>/external-review/pr-<N>-<subject>.md`, from this template (in the **<field:f_er_previous>** field the `previous`, if any) — the `external-review/` folder may not exist yet: create it first (`mkdir -p`):

```md
<!-- INCLUDE:lang/external-review.md#kivonat-fejlec -->
```

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase external-review --review-of <phase> --pr <N> --cycle specs/<the folder of the cycle>
git push origin <review_branch>
```

The subject is `cycle-NN: <phase>-review (PR #<N>)`.

## 5. Closing message

<!-- INCLUDE:lang/external-review-create.md#zaro-uzenet -->

**In a No-VCS project, with a Bitbucket or Local provider and in a quick-flow cycle** the skill does not run: `can-create` rejects, and the phase closes the usual way.
