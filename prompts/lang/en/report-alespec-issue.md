# An analysis of the framework getting stuck — project-language blocks

<!-- ANCHOR:sablon -->
```markdown
# <one sentence about the problem — what the framework did wrong, or where it got stuck>

**Date:** <YYYY-MM-DD> _(the sequence numbers and the file:line references are as of this day)_
**<field:f_affected_cycle>:** <specs/cycle-NN-…> — if there is no cycle: `—`
**<field:f_phase>:** <the name of the skill / phase, e.g. `as-validate`, 07> — if none: `—`
**<field:f_ai_head>:** `<the HEAD commit of the project, short form>`
**<field:f_ai_version>:** `<from the output of alespec-version.py --json: branch @ commit, tag, dirty, platform, prompt and project language>`
**<field:f_ai_detected_by>:** <the framework itself — which gate / stop / exhausted loop —, or the developer (review)>
**<field:f_ai_context>:** <available — the timeline from the session and the disk / not available — the timeline from the disk>
**<field:f_ai_state>:** no change was made — this is an analysis, it contains no fix

> Marking: a statement with a source reference (`file:line`, commit, failure description, report round) is a **fact**; one marked `(inference)` is not verified.

## <sec:ai_summary>

<at most three sentences: what happened, what came of it, the gist of the proposal>

## <sec:ai_timeline>

| step | what happened | source |
|---|---|---|
| 1 | <…> | `<file:line` / commit / `test-report/…/failed-validation-NN.md` / `round-NN`> |

## <sec:ai_cause>

<the technical cause — with facts; where it is an assumption, `(inference)`>

## <sec:ai_why_not>

<because of which rule / gate / missing responsibility the framework did not solve it by itself; the agent's own part in a separate paragraph>

## <sec:ai_proposal>

<the agent's own opinion, spelled out: how it would fix the framework so that this does not happen again. What the idea of the solution is, and why it removes the cause of section 3; which other way it weighed, and why it would not choose that; what its side effects may be (on another project, another phase, the existing cycles); how sure it is — whatever is not verified is `(inference)`>

## <sec:ai_changes>

| priority | the installed file (skill / shared block / script) and the section | what has to change |
|---|---|---|
| high | `<e.g. as-07-validate — "The parameters of the calling skill">` | <…> |

### The project's own task

<what is not the framework's fault, but the project's — if none: "none">

## <sec:ai_acceptance>

- <how one can see that the fix works — measurable, understandable without the project's names too>

## <sec:ai_open>

- <what is undecided; if nothing: "none">
```

**Not in it:** a secret, a token, a password, the contents of `.alespec-secrets/`; and the framework's internal development references (development round, decision identifier) — the report speaks from the project's side.

**The sendable version** (`NN-<short-name>.public.md`, this goes out): the same structure, but the paths and names of the project with placeholders — `<app>/…`, `<module>`, `<cluster>`, `<environment>`, the cycle `cycle-NN-<name>` —; no customer, application, person or domain name, ticket number or business data in it. It may refer to the framework's files (an installed skill, a shared block, a script and its section) verbatim; the project code stays.
