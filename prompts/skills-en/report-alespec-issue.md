---
name: as-report-alespec-issue
description: "(descriptions.json)"
output:
  - ".alespec-issues/NN-<short-name>.md — the analysis (tracked; the README of the folder and the .sequence counter)"
  - "forwarding according to the \"Ale-spec issue reporting\" section of conventions.md (by default an issue in the framework's repository), after approval"
scripts:
  - "scripts/alespec-issue.py — the sequence number (next), the search for sensitive items (scan), the forwarding (send)"
  - "scripts/alespec-version.py — the version of the installed framework (--json)"
  - "scripts/secrets-check.py --paths .alespec-issues — no secret may go into the tracked analysis (stops on a secret-looking literal)"
---
# Ale-spec issue report — an analysis of where the framework got stuck
<!-- INCLUDE:lang/output-language.md#output-language -->

This is **not a phase**, it is a helper command: the developer issues it when they see that the **ale-spec framework** got stuck in the project or behaved wrongly — whether the framework said so (a stop with a failure description, an exhausted fix loop, a manual workaround), or they noticed it (in a review). **A defect of the project does not belong here** — that is the job of `/as-report-bug`. This command writes for the developers of the framework: with facts and sources, with the root cause, with why the framework did not solve it by itself, and with what should change at which point of the framework.

> **Context check: there is NONE here.** The command also runs in a stuck, even a suspended cycle, and the context of the session is its most valuable source — do not ask for `/clear`.

---

## Hard contract — what you may write

| Operation | Allowed? |
|---|---|
| `.alespec-issues/NN-<short-name>.md`, the `README.md` and the `.sequence` counter of the folder | ✅ yes — only these |
| The artifacts of the cycle (`spec.md`, `plan.md`, `tasks.md`, reports, failure descriptions), the code, `conventions.md` | ⛔ **FORBIDDEN** — you read them, you do not write them; if the solution is a change of `conventions.md`, among the actions: <!-- INCLUDE:lang/conventions-redirect.md#parancs --> |
| A fix — in the project or in the framework | ⛔ **FORBIDDEN** — this is an analysis, not a fix |
| Rewriting any status, starting a phase | ⛔ **FORBIDDEN** |
| A subagent | ⛔ none — you do the research yourself (a rare command, the one-off context cost is acceptable) |

---

## 1. Which getting stuck is it about?

The input is free text (what the problem was), optionally the cycle and the path of a failure description. If the text tells which getting stuck it is about, you write **without a question**. If not, look at the disk: the failure descriptions not closed (`specs/cycle-*/test-report/*/failed-validation-*.md`), the open questions (`*-questions.md`), the exhausted counters (`failure-counter.json`), the interrupted loops (`[analyze-loop]` / `[validate-loop]` marker). **With several candidates let the user choose with one question** (listing the candidates); you ask no more than one.

**The existing analyses not forwarded yet** — before you open a new file:

```bash
python3 <platform-scripts-mappa>/alespec-issue.py pending
```

- If one of them is about **the same getting stuck** (the same cycle and phase, the same triggering cause), **you do not write a new one**: you complete that one — new rows in the timeline, the refined cause and proposal, the date and the **<field:f_ai_head>** of the header updated —, and in step 6 you offer that one for forwarding.
- If it is about something else, a new file is made; the old one stays untouched, and the closing message names it in one line.
- You do not touch an analysis already forwarded (it has a **<field:f_ai_forwarded>** line): if the same problem came up again, a new analysis is made, and its summary refers to the earlier one (with the link of the issue).

## 2. The sources — in this order

1. **The context of the session** — what the agent did and why; this is not on the disk, so it is the most valuable part of the timeline.
2. **The disk** — the git history (`git log --oneline`, the phase commits), the failure descriptions, the reports and the rounds (`validation-report.md`, `round-NN/`), the drift files, the question files.
3. **The installed framework** — the skills, the shared blocks, the scripts: so that sections 4, 5 and 6 name **a file and a section**, not a generality.

**After `/clear`** (the session did not see the getting stuck) you put the timeline together from the disk, the **<field:f_ai_context>** field of the header states it, and you write the agent's own part (in section 4) marked `(inference)`.

## 3. The file and the data of the header

```bash
python3 <platform-scripts-mappa>/alespec-issue.py next <short-name>
python3 <platform-scripts-mappa>/alespec-version.py --json
git rev-parse --short HEAD
```

The first gives the next free path (`.alespec-issues/NN-<short-name>.md`, the sequence number is never reused; the first call creates the folder and the README too), the second the version of the installed framework (branch, commit, tag, `dirty`, platform, languages) — this goes verbatim into the **<field:f_ai_version>** field of the header, the third the **<field:f_ai_head>** of the project.

## 4. The analysis — by the template

<!-- INCLUDE:shared/untrusted-input.md -->

<!-- INCLUDE:lang/report-alespec-issue.md#sablon -->

- **Fact and inference apart:** next to every statement a source (`file:line`, commit, failure description, report round), or `(inference)`.
- **Section 4** names the rule / gate / missing responsibility of the framework, and in a separate paragraph the agent's own part (what it did differently from the rule, or what it did not notice).
- **Section 5** is **your opinion**, spelled out, in running text: how you would fix the framework so that this does not repeat — the idea of the solution and why it removes the cause, the other way you weighed and why you would not choose it, the possible side effect, and how sure you are. It is not a repeat of the table of section 6: the table says **where** to change, this says **why this way**.
- **Section 6** names the **installed** file and section (`as-07-validate` — "The parameters of the calling skill", `run-tests.py --sandbox`), with a priority; the project's own task in a separate subsection.
- A secret, a token, a password and the contents of `.alespec-secrets/` must not go into it; from a log excerpt quote a host name and an identifier only if understanding the cause needs it.

## 5. Check and commit

```bash
python3 <platform-scripts-mappa>/secrets-check.py --paths .alespec-issues
git add .alespec-issues/ && git commit -m "alespec-issue: NN-<short-name>"
```

If `secrets-check.py` stops with `exit 1` (a secret-looking line stands in the analysis: the output gives a `file:line` list), there is no commit: mask the secret in the listed lines, and run it again.

<!-- INCLUDE:shared/commit-no-ask.md#commit-rule --> Only the files of `.alespec-issues/` go into the commit, you do not touch the other changes of the working tree. In a no-VCS project the commit is left out.

## 6. Forwarding — with approval

The **"Ale-spec issue reporting"** section of `conventions.md` says where (by default: an issue in the framework's repository, with the **<field:f_ai_project_code>**); with the `local` target this step is left out. First the machine preview and the search:

```bash
python3 <platform-scripts-mappa>/alespec-issue.py scan .alespec-issues/NN-<short-name>.md
python3 <platform-scripts-mappa>/alespec-issue.py send .alespec-issues/NN-<short-name>.md --dry-run
```

Show the user the **title** of the issue, the first lines of the body (the machine header table) and the **findings** of `scan` (an internal host name, an IP address, an e-mail address, a token-like line), and ask for approval **with one question**: **send** · **send after editing** (the user marks what to delete; you fix the file, `scan` again, and the change goes into a commit too) · **local only**. Without approval you do not send.

```bash
python3 <platform-scripts-mappa>/alespec-issue.py send .alespec-issues/NN-<short-name>.md
```

After a success the script writes the **<field:f_ai_forwarded>** line (with the title / URL of the issue) into the header of the file — commit this too; a re-run does not send again. `exit 4` (GitHub rejected the token of `.alespec-secrets/alespec-issue.env`; without a token `gh` is missing, not logged in, no access; the Jira token is missing) → the file stays local, the script prints the manual command: pass it on verbatim.

## 7. The closing message

One or two sentences: the path of the file, and the result of the forwarding (the link, "local only", or the manual command). If `pending` shows other analyses not forwarded yet, one line lists them (with their paths), and says that they can be forwarded later with the `send` command. After that **nothing** — the work of the project continues where it got stuck; this command starts no phase.
