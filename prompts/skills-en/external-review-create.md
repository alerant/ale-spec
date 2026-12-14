---
name: as-external-review-create
description: "(descriptions.json)"
output:
  - "<the cycle branch>--review-<02|03b> — the review branch, the document on it (taken off the cycle branch for the review: cycle-NN: <02|03b>-review-start)"
  - "a PR (on GitLab an MR) opened to the cycle branch"
  - "specs/cycle-NN-<name>/<spec|plan>-pr-result-<N>.md — the header of the result file (Waiting)"
  - "spec.md / plan.md status: <status:under_review>"
next: as-external-review-process
scripts:
  - "scripts/main-ahead-check.py — the entry"
  - "scripts/external-review-check.py — can-create: the conditions and the target phase; start: the removal, the review branch and the document's commit"
  - "scripts/phase-commit.py — the commit of the result file's header (--phase external-review)"
---
# External review create — a PR / MR on the spec or on the whole plan
<!-- INCLUDE:lang/output-language.md#output-language -->

This is **not a phase** but a helper command: it asks for an external review on the **complete, but not yet set to done** spec (`02`), or on the **whole plan** (the code plan and the test plan together, at the end of `03b`, when the plan would otherwise be `<status:ready_for_tasks>`) — it opens a PR (on GitLab an MR) from a review branch to the cycle branch. **From then on the cycle is locked** until the round closes: no other command runs in it, only processing the review (`/as-external-review-process`) moves it on — the colleague comments and approves at the provider, you go through the comments with the user, the fixes go into the same PR, and after the approval the process merges the PR and closes the phase. In every other situation you **reject** the request, with the reason — the conditions are measured by the script, not by you. If the user does not ask for a review, the phase closes the usual way; this skill is opt-in.

> **Context check: there is NONE here.** The skill is typically called at the end of the phase, in the same session.

---

## Hard contract — what you may do

| Action | Allowed? |
|---|---|
| Taking the document off the cycle branch, the review branch (`<the cycle branch>--review-<02 \| 03b>`), the **<field:f_status>** line of the document → `<status:under_review>` and their commits — only with the `external-review-check.py start` call | ✅ yes — in the document this is the only change |
| The commit of the header of the result file — only with the `phase-commit.py --phase external-review` call | ✅ yes |
| Pushing the review branch (`start` pushes the cycle branch, fast-forward only) | ✅ yes |
| Opening the PR / MR to the cycle branch | ✅ yes — without a separate confirmation: calling the skill is the decision |
| Rewriting the content of the document, closing the phase | ⛔ **FORBIDDEN** |
| Merging or approving the PR, a `--force` push | ⛔ **FORBIDDEN** — the approval is the colleague's, the merge is the process's |
| Entering any phase at the end | ⛔ **FORBIDDEN** — you hand over |

<!-- INCLUDE:shared/path-format.md -->

---

## 1. The entry and the conditions

<!-- INCLUDE:shared/python-cmd.md -->

The cycle follows from the current branch; if it is not clear, ask. First the entry:

```bash
python3 <platform-scripts-mappa>/main-ahead-check.py --skill as-external-review-create --cycle specs/<the folder of the cycle>
```

`exit 1` → **STOP**: write out its output verbatim, with the command in it. `exit 2` → **STOP**: the reason printed.

Then the conditions — **one call**, it also gives the target phase (the skill has no phase argument: where the cycle stands follows from the state of the documents):

```bash
python3 <platform-scripts-mappa>/external-review-check.py can-create --cycle specs/<the folder of the cycle> --json
```

- `exit 1` → **rejection**: pass on the text of `error` verbatim, and stop. The reason may be: a quick-flow cycle (it recommends switching to the full flow), a provider other than GitHub / GitLab (Azure DevOps, Bitbucket, Local: the external review is not supported there), a project without version control, no draft yet, the document already set to done, a plan not complete yet (the plan goes to review only as a whole, after the test plan), an open question or assumption, a failing closing gate, an already live review, an open item in the result file of the previous review, `HEAD` not on the cycle branch, uncommitted changes outside the cycle's folder and the roadmap, no `origin`, the remote cycle branch ahead. Fixing it is not your job — **except the uncommitted changes:** there, after the error text, offer to commit them on the current branch (the recommendation; the subject `cycle-NN: work before the external review`), or to set them aside (`git stash`); with the user's yes do it, and run `can-create` again.
- `exit 2` → **STOP**: the measurement did not run (the reason printed).
- `exit 0` → the fields of the JSON: `phase` (the target phase: `02` · `03b`), `subject` (`spec` | `plan`), `doc`, `cycle_branch`, `review_branch`, `previous` (the result file of the previous, closed review and its state, or `null`), `remote_has_cycle_branch`, `under_review` (the status value), `resume`. **`resume: true`**: an earlier request stopped halfway (the document is already off the cycle branch, there is no result file yet) — say so in one sentence, and go on with section 2: `start` goes on from where it stopped, it opens no second review branch.

## 2. The review branch — one call

```bash
python3 <platform-scripts-mappa>/external-review-check.py start --cycle specs/<the folder of the cycle> --json
```

The script works in this order, and skips a step already done: (1) on the cycle branch it **takes the document off** (`cycle-NN: <phase>-review-start` — the document stays in the working tree, the other pending changes of the cycle folder go with this commit); (2) it pushes the cycle branch (fast-forward only); (3) it opens the review branch from here and puts the document back on it; (4) it sets the **<field:f_status>** line to `<status:under_review>` and commits (`cycle-NN: <phase>-review`). The order is the point: the PR measures from the common ancestor, and as the document is no longer there, **the PR shows the whole document, as a new file** — not only the latest change. For the review there is no `<spec.md | plan.md>` on the cycle branch: on purpose, the merge brings it back.

- `exit 1` → **STOP**: pass on the text of `error` verbatim (for example the push failed, or `HEAD` is not the cycle branch). The call can be repeated — it goes on from where it stopped.
- `exit 2` → **STOP**: the reason printed.
- `exit 0` → the JSON: `phase`, `subject`, `doc`, `cycle_branch`, `review_branch`, `previous`, `resumed` (`true`: a request that stopped halfway went on), `result_file`, `under_review`. `HEAD` is now the review branch. You do not commit by hand, and you do not touch the content of the document.

## 3. Push and the PR

1. **The review branch:** `git push -u origin <review_branch>` (the cycle branch is already on the remote: `start` pushed it).
2. **Is there a PR already?** For a request that stopped halfway (`resumed: true`) the PR may have opened already: **GitHub:** `gh pr list --head <review_branch> --state open --json number,url`; **GitLab:** `glab mr list --source-branch <review_branch>`. If there is one, its number and URL are the ones — you open no new one, section 4 comes.
3. **The PR / MR** to the cycle branch — the title and the description from the template, filled in (the description into a temporary file outside the folder of the cycle — for example the system's temporary folder —, because it does not go into the commit):

   <!-- INCLUDE:lang/external-review-create.md#pr-cim -->

   ```md
   <!-- INCLUDE:lang/external-review-create.md#pr-leiras -->
   ```

   - **GitHub:** `gh pr create --base <cycle_branch> --head <review_branch> --title "<title>" --body-file <the description file>`
   - **GitLab:** `glab mr create --source-branch <review_branch> --target-branch <cycle_branch> --title "<title>" --description "$(cat <the description file>)" --yes` (without `--yes` `glab` would ask interactively)

   The output is the URL of the PR / MR; the number (`<N>`) is the end of the URL. If the call fails (no login, no permission), **stop**: pass on the output — the review branch and the commits stay, the call can be repeated.

## 4. The result file

The number of the PR is known only now — the file is born now, without a temporary name, **in the folder of the cycle**: `specs/<the folder of the cycle>/<subject>-pr-result-<N>.md`, from this template (in the **<field:f_er_previous>** field the `previous`, if any):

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

**In a No-VCS project, with an Azure DevOps, Bitbucket or Local provider and in a quick-flow cycle** the skill does not run: `can-create` rejects, and the phase closes the usual way.
