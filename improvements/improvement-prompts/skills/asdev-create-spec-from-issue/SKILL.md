---
name: asdev-create-spec-from-issue
description: Bug-fix round from a GitHub issue URL or an issue file (for example a project's as-report-alespec-issue report) — compares the report's version with today's main, writes the measured state into the fix list, opens a bugfix/<slug> branch, and after confirmation puts the issue's labels on. Status → In specification.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "<issue URL or file>"
---

# asdev-create-spec-from-issue — bug-fix round from an issue

**Before every step — after every answer of the User too — the model guard**
(`improvements/improvement-prompts/asdev-common.md` 1.): if you are not `claude-opus-5-5`, stop.

## 1. Reading

`improvements/improvement-prompts/asdev-common.md` (the round's language and vocabulary in 2.
and 4., the token check in 5., the bug-fix template in 6.); from the meta-prompt
(`improvements/meta-improve-prompts.md`) the **Your task** section, the token rule of the
"GitHub release" paragraph and the paragraph about defect reports from projects;
`improvements/framework-development.md` section 1.

## 2. Loading the issue

**URL** (`https://github.com/<owner>/<repo>/issues/<number>`):

1. the repo key from the repository's name: `ale-spec` → `ale-spec`, `ale-spec-test` →
   `ale-spec-test`; we have no token for any other repository — stop;
2. checking the token (`asdev-common.md` 5.) — on `401`, `403`/`404` stop;
3. ```bash
   GH_TOKEN="$(gh_token <repo-key>)" env -u GITHUB_TOKEN gh issue view <URL> \
     --json number,title,body,labels,author,createdAt,url,state
   ```

**File** (a `.alespec-issues/NN-<name>.md` or the text of an issue): read it. The label step
(5.) is then skipped.

**Recognition:** the `[CODE]` prefix of the title is the project's code; at the start of the
body the machine header table (`| Mező | Érték |` or `| Field | Value |`) has the rows:
`Projekt-kód` / `Project code`, `Ciklus` / `Cycle`, `Fázis` / `Phase`,
`Ágens-platform` / `Agent platform`, `ale-spec verzió` / `ale-spec version`,
`ale-spec branch`, `ale-spec commit`, `ale-spec tag`, `Dátum` / `Date`. If the table is
missing, the report was written by hand — ask for the missing fields, or leave them `—`.

## 3. Measuring — on today's `main`

The report is about an **installed** version, and the framework may have changed since:

- the change between the report's commit and today's `main` on the affected files
  (`git log --oneline <commit>..main -- <files>`; if the commit is unknown, from the tag);
- reproducing the bug on today's `main` (scratchpad, a trial project if needed);
- finding the source (`grep -n`, `git log -S`).

**The measured state goes into the list, not the report's text.** If the bug no longer
appears on today's `main`, say so (which commit fixed it), and ask whether a list is still
needed. If not ("not relevant / already fixed"), and the source was a URL: after one
confirmation close it with the reason `not planned`, with a comment (which commit fixed it, or
why it is not relevant); the `reported` label comes off:

```bash
GH_TOKEN="$(gh_token <repo-key>)" env -u GITHUB_TOKEN gh issue edit <number> -R <owner/repo> --remove-label reported
GH_TOKEN="$(gh_token <repo-key>)" env -u GITHUB_TOKEN gh issue close <number> -R <owner/repo> --reason "not planned" --comment "<why>"
```

## 4. `main`, the branch and the two files

```bash
git status --porcelain     # if not empty: stop
git switch main && git pull --ff-only
git switch -c bugfix/<slug>
```

Recommend the `<slug>` from the issue (`[a-z0-9-]`, short), and ask whether it is good. The
list (`improvements/improvement-cycles/bugfix-<today>-<slug>.md`) and the `-tasks.md` follow
the bug-fix template, in the User's language; after the two machine lines of the header comes
the **`> **Source:** <issue-URL>`** line (Hungarian: `Forrás:`; for several issues separated
by commas; when starting from a file the line is left out and the file's path goes into the
goal paragraph) — `improvement-gate.py issues <list>` reads it at merge —, then the project's
code and the report's version. The Documentation section with grep measurement — a row for every decision
(`asdev-common.md` 6.; `improvement-gate.py doc-check <list>` green before the commit); 6.1 Testing
with the `framework-test` block (`type: targeted`; a cycle trial is asked at the end of the
implementation) and the reasoning: which cases the round's diff will select.

```bash
python3 improvements/scripts/improvement-status.py
python3 improvements/scripts/improvement-status.py --check
git add improvements/improvement-cycles/bugfix-<today>-<slug>.md improvements/improvement-cycles/bugfix-<today>-<slug>-tasks.md improvements/improvement-status.md
git commit -m "docs: bugfix-<slug> — intake"      # Hungarian round: "docs: bugfix-<slug> — felvétel"
```

## 5. The issue's labels and the "in progress" mark (only for a URL)

`alespec-issue.py` creates a missing label when it sends, but without write access the label
is left out (and an older framework version did not even create it); so the framework's side
checks them and puts them on afterwards, from the header table — with the same rule as
`alespec-issue.py`:

- `alespec-issue`;
- `project:<code>` (the `[CODE]` prefix or the `Projekt-kód` / `Project code` row);
- `phase:<word>` — the **first word** of the `Fázis` / `Phase` field (`as-implement, 06` →
  `phase:as-implement`), if present;
- `platform:<platform>` — from the `Ágens-platform` / `Agent platform` field, if present;
- `in-progress` — a round took it up; it comes off at merge (the issue closes then);
- `reported` (the report's status label) **comes off**: an issue that has been taken up is
  no longer "reported" — at intake and at the `not planned` close too (if it is not on the
  issue, that is not an error).

You create a missing label with the same colour and description as the script
(`LABEL_SPECS` in `alespec-issue.py`), so that it is uniform in the repository:

| label | `--color` | `--description` |
|---|---|---|
| `alespec-issue` | `5319e7` | `Analysis sent by as-report-alespec-issue` |
| `project:*` | `0e8a16` | `Project that sent the report` |
| `phase:*` | `1d76db` | `Framework phase where the problem occurred` |
| `platform:*` | `c5def5` | `Agent platform of the report` |
| `in-progress` | `0075ca` | `Taken up by an improvement cycle` |

See which labels exist in the repository, and which are already on the issue:

```bash
GH_TOKEN="$(gh_token <repo-key>)" env -u GITHUB_TOKEN gh label list -R <owner/repo> --limit 1000 --json name
```

**You ask for one confirmation** for the outward-facing steps together — show: which labels
you create in the repository (`alespec-issue` and `in-progress` too, if missing), which you
put on the issue, and the comment (in the round's language). Only after a yes:

```bash
GH_TOKEN="$(gh_token <repo-key>)" env -u GITHUB_TOKEN gh label create "<label>" --color <colour> --description "<description>" -R <owner/repo>   # for the missing ones, from the table above
GH_TOKEN="$(gh_token <repo-key>)" env -u GITHUB_TOKEN gh issue edit <number> -R <owner/repo> --add-label "<l1>,<l2>,…,in-progress" --remove-label reported
GH_TOKEN="$(gh_token <repo-key>)" env -u GITHUB_TOKEN gh issue comment <number> -R <owner/repo> --body "Taken up: \`<branch>\`, \`<list>\`."
```

If the User says no, the step is skipped; the list does not depend on it.

## 6. Closing message

- the issue, the two files, the branch, the commit; the labels put on (or skipped);
- the next step: `/asdev-validate-improvement bugfix-<today>-<slug>`.

Do **not** recommend `/clear` here.
