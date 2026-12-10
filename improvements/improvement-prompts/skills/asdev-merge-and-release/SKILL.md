---
name: asdev-merge-and-release
description: Merging an executed improvement round into main (after the gate), refreshing the status table, then at the User's decision a GitHub release — with a version recommendation (A.B.C) from the rounds merged since the previous tag. Push and release only with a separate confirmation. Status → Merged to main.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "<list, e.g. improve-list23 or bugfix-2026-10-10-slug>"
---

# asdev-merge-and-release — merge and release

**Before every step — after every answer of the User too — the model guard**
(`improvements/improvement-prompts/asdev-common.md` 1.): if you are not `claude-opus-5-5`, stop.

## 1. Reading and the gate

1. `improvements/improvement-prompts/asdev-common.md`; from the meta-prompt
   (`improvements/meta-improve-prompts.md`) the **"GitHub release"** paragraph (the release
   procedure, the version-number rule, the content of the release notes, the token) and the
   "round status" paragraph; `improvements/framework-development.md` sections 3–4.
2. The list: the argument, or without one the current branch's name. Its language: the field
   name of its first header line (`asdev-common.md` 2.) — the header, the Log line and the
   commit subjects below are written in it (`asdev-common.md` 4.).
3. The gate:
   ```bash
   python3 improvements/scripts/improvement-gate.py can-merge <list>
   ```
   `exit 1` → **stop**, with the reason (the round is not at `Implementation done` /
   `Végrehajtás kész`, there is an open item in the Execution section, the table is out of
   date, a page of an affected row of the Documentation section did not change in the round's diff, or there is no green **targeted** framework-test run for this list that covers the
   round's diff up to the branch's current state — for a `type: e2e` plan with the end-to-end
   run —, then the run is the task: `python3 tests/run-framework-test.py --auto --plan <list>`),
   and recommend the task. A full-matrix run (`--type auto`) does not count: it is a manual tool.
4. The working tree is clean (`git status --porcelain` empty), otherwise stop.

## 2. The merge

```bash
git switch main && git pull --ff-only
git merge --no-ff --no-commit <branch>      # on a conflict: stop, list the conflicting files
```

In the same (still open) merge commit:

1. the list's header: `` > **Status:** `Merged to main` (<today>) — <half sentence> ``
   (Hungarian: `` > **Állapot:** `Master merge kész` … ``);
2. a line in the list's Log; in the `-tasks.md` D section the merge line ticked;
3. `python3 improvements/scripts/improvement-status.py` (the merge column is still empty — the
   warning is expected here);
4. `git commit -m "Merge <branch> into main (<the round in one sentence>)"`.

Then the table again (the merge column now points to the merge commit):

```bash
python3 improvements/scripts/improvement-status.py
python3 improvements/scripts/improvement-status.py --check
git commit -am "chore: improvement-status — <listNN | bugfix-<slug>> Merged to main"
```

In the `-tasks.md` D section the `chore: improvement-status` line ticked (in the same commit).

### Closing the issues

```bash
python3 improvements/scripts/improvement-gate.py issues <list>    # the URLs of the header's Source: / Forrás: line
```

Empty output → nothing to do. `BLOCKED` (`exit 1`) → an item of the `Source:` line is not an issue
URL: stop and say which. Otherwise check the token (`asdev-common.md` 5.), and **after one
confirmation**, per issue: close it with the reason `completed`, a comment with the merge
commit's short SHA (in the round's language), and remove the `in-progress` label (if it is not
on the issue, that is not an error):

```bash
GH_TOKEN="$(gh_token ale-spec)" env -u GITHUB_TOKEN gh issue close <number> -R alerant/ale-spec --reason completed \
  --comment "Fixed: \`<list>\`, merged into main: <merge-sha>."
GH_TOKEN="$(gh_token ale-spec)" env -u GITHUB_TOKEN gh issue edit <number> -R alerant/ale-spec --remove-label in-progress
```

If only part of an issue was fixed in the round, or part of it had already gone earlier, the
comment says so too (by the list's measured state).

## 3. Should there be a release?

Explain to the User: a release is a `vA.B.C` tag on `main` and a GitHub release with the notes;
the installed projects see this name (`/as-version`). Ask whether there should be a release now.

**If yes — the version recommendation:**

1. the previous tag: `git describe --tags --abbrev=0 --match 'v*' main`;
2. the rounds merged since: the rows of the status table that have a merge but whose release
   is `—` (main rounds and bug fixes);
3. from each such round's list, from its **Decisions** and **Documentation** sections, one
   line per round: is there a **breaking change** — a new mandatory field, table or gate in the
   target project, reinstallation or a manual `conventions.md` adjustment needed → `A`; a new
   capability, backward compatible → `B`; only a fix → `C`;
4. the offer is the step of the strongest level (`A` → `(A+1).0.0`; `B` → `A.(B+1).0`;
   `C` → `A.B.(C+1)`), **with the reason** (which change of which round). The User decides.

If the User asks for no release: ask whether `main` should be pushed (`git push origin main`)
— an outward-facing step, only after confirmation. The skill ends here.

## 4. The release

By the meta-prompt's "GitHub release" procedure, with the chosen `vX.Y.Z`:

1. checking the token (`asdev-common.md` 5.: `ale-spec`, `alerant/ale-spec`) — on
   `401` or a missing right, stop;
2. `git tag -a vX.Y.Z -m "vX.Y.Z — <one sentence in English: which rounds, what matters>"`;
3. regenerating the table (the tag appears in the release column),
   `git commit -am "chore: improvement-status — vX.Y.Z"`;
4. the release notes into the scratchpad (**in English**, the title too, whatever the round's
   language — the meta-prompt's rule): the rounds since the previous tag; **upgrading an existing
   project** (reinstall with `--force`, rerunning `/as-project-setup`, what running cycles must
   do); **breaking changes** per round (the field names from `status-keys.json`, checked in
   both languages); new features; and the mandatory **"Fixed issues"** section:
   ```bash
   python3 improvements/scripts/improvement-gate.py release-issues <previous-tag>
   ```
   the output is one `<URL>\t<list>` per line — one line per issue in the notes: with a
   `#<number>` link, its title and the project's code
   (`GH_TOKEN="$(gh_token ale-spec)" env -u GITHUB_TOKEN gh issue view <number> --json title,labels -R alerant/ale-spec`
   — the code from the `project:` label), which round fixed it, and a half sentence about the
   fix (from the round's list); if only part of an issue was fixed, the line says so. With an
   empty output the section's only sentence is:
   `No reported issue is fixed in this release.` `exit 1` (a bad `Source:` item) →
   stop, and show the gate's reason;
5. **confirmation** — show the exact commands and the notes (with the "Fixed issues"
   section), and only after a yes:
   ```bash
   git push origin main && git push origin vX.Y.Z
   GH_TOKEN="$(gh_token ale-spec)" env -u GITHUB_TOKEN gh release create vX.Y.Z --verify-tag --latest \
     --title "vX.Y.Z — <short English title>" --notes-file <notes> -R alerant/ale-spec
   ```
6. if issues were closed at merge: one more comment on each with the version
   (`Released: vX.Y.Z`, in the round's language), with the same confirmation;
7. in the `-tasks.md` D section the release-decision line ticked (if the file changes after
   the release, a `chore: improvement-status` commit on `main`, push with confirmation).

If the confirmation does not come, the tag and the commits stay local — say what is not out.

## 5. Closing message

- the merge commit and the `chore` commit; the tag (if any), the release URL (if it is out);
- what stayed local (without push).

Do **not** recommend `/clear` here.
