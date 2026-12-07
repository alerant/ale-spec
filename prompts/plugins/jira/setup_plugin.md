# jira — setup interview

Read by the model during `/as-project-setup <instance>`. Ask one question at a time; for every
question say in one sentence what it is about and give your recommendation. Write only the
instance's `.alespec-plugins/<instance>/config.json` (`run` and `plugin_settings`); never ask for
and never write a secret value.

What the plugin does: one Jira operation per instance, on the issue whose key is in the cycle's
branch name (the branch template's `<jira>` placeholder — `cycle-open.py --jira`), or on the
cycle's issues listed in `cycle-sources.md` (`issues_from: cycle-sources`). Several operations =
several instances (e.g. `02-jira-read`, `04-jira-comment`, `05-jira-move`). A failed call (no key,
no `cycle-sources.md`, server unreachable, HTTP error, unknown transition) is `SKIPPED` with the
reason; it never stops a phase. Issues left out of a transition are `warnings` lines.

## 0. The role of Jira — the first question

Ask first, before anything else: **is Jira only the source of the cycles, or should the plugin move
the issues too?**

- **only the source** — one instance, `operation: read`, `issues_from: cycle-sources`, bound to
  `cycle_open_sources` (and `spec_sources` when the stories' descriptions are the spec's source):
  `/as-add-cycles` writes the Jira input into `cycle-sources.md`, the instance reads it (an epic's
  children, another issue's linked issues), and its `issues.md` is the source of the roadmap block.
  The issues' statuses are left to the team.
- **the source, and the issues follow the cycle** — **recommended** when the team tracks its work on
  a Jira board: the `read` instance above, then a second instance, `operation: transition`,
  `issues_from: cycle-sources`, with a `transition_map` on the anchors of question 5 — every issue
  of the cycle moves with the cycle's phases (e.g. In Progress → In Review), without anyone moving
  it by hand. **And to Done after the merge:** offer a third instance with it (recommended): `operation:
  transition`, `issues_from: cycle-sources`, `transition: Done` (or the project's closing status),
  bound to `after_merge`, with `skip_in_ci: true` (e.g. `07-jira-done`). It cannot be a row of the
  `transition_map`: `skip_in_ci` holds for a whole instance, and the move instance has to run in the
  central CI too (`after_create_pr`), while `after_merge` there only closes the PR round — the real
  merge closes with `/as-finish-pr` (`09c`) or `/as-merge` (`09b`), and there `after_merge` runs. Without
  this instance nothing moves the issues to Done.

One instance is one operation: on the second answer this instance becomes the `read` one (e.g.
`05-jira-read`), and when its setup is done you create the second one (and the Done one) by step 1
of the `plugins` branch (e.g. `06-jira-move`, `07-jira-done`; same server and secret names — reuse
them, no new secret) and run its setup from question 1 with `transition` (the server questions are
already answered: confirm them).
Ask the question even when the developer named only one instance: say in one sentence what moving
the issues gives. A `comment` instance (question 1) is a separate, optional third one — offer it
only when the team asks for comments on the issues.

## 1. `operation`

- `read` — the issue's fields into the instance's `out_dir` (`issue.json` and a short
  `issue.md`; with `issues_from: cycle-sources` the cycle's issues in `issues.json` and
  `issues.md`; the description in the `.md` converted from Jira wiki markup to markdown), so a later plugin or the agent can read them (e.g. at `cycle_open_sources`);
- `comment` — a comment from the `text` template (e.g. at `after_create_pr`);
- `transition` — a status change by the transition's NAME (e.g. "Done"), or by a point →
  status map (`transition_map`, step 5).

Then **`issues_from`**: `branch` (the default — the issue key in the branch name) or
`cycle-sources` (the rows of the `Jira-jegyek` / `Jira issues` table of the cycle's
`cycle-sources.md`; with one row `read` also reads an epic's children or the issue's linked
issues). Recommend `cycle-sources` for `read` on a source anchor and for a `transition_map`;
`comment` always uses the branch key.

## 2. Where it runs (`run`)

No default binding. Recommended anchors: `after_merge_deploy_test`, `after_create_pr`,
`after_merge` (for `read`: `cycle_open_sources`, `spec_sources`, or `before_validate`; for a
`transition_map`: the anchors of its rows, question 5). Write e.g.
`"run": [{"point": "after_create_pr", "priority": 20}]`.

**`after_merge` on the central CI is the close of the PR round — no merge happens there.** A
merge-bound instance (typically a `transition` to "Done" at `after_merge`) must have
`skip_in_ci: true`; recommend it explicitly in that case.

## 3. The server: `base_url` and `deployment`

`base_url`: e.g. `https://yourcompany.atlassian.net` (no `/rest/...`). `deployment`:

- `cloud` — Basic auth with the account e-mail and an API token: ask for `user_env`, the NAME of
  the variable holding the e-mail (ending `_USER`);
- `datacenter` — a personal access token (Bearer); no `user_env`.

## 4. `token_env` — the name of the secret

Only the variable NAME goes into the config. The name comes from the identifier question of `/as-project-setup` (always asked; the names are `<IDENTIFIER>_<NAME>`, no sequence number): the endings are `_TOKEN`
(and for Cloud `_USER`), e.g. identifier `ATLASSIAN` → `ATLASSIAN_TOKEN`, `ATLASSIAN_USER`. When
another instance (another `jira` or a `confluence-docbridge`) already uses the same account,
recommend its identifier: the names are shared.
Tell them where the values go (do not ask for them):

- locally: `.alespec-secrets/local.env` (git-ignored; create it if missing), one line each, e.g.
  `JIRA_COMMENT_TOKEN=...`, `JIRA_COMMENT_USER=name@example.com`;
- on CI: the CI secret store, exposed to the job as environment variables of the same names.
  The CI preflight (`plugin-run.py --preflight`) stops before the agent if one is missing.
  **With central CI a `transition` instance bound to `before_validate` (a `transition_map` row)
  always needs the token in the CI secret store**: the PR round's preflight checks it, although
  the plugin makes no transition on `before_validate` in CI (the issue already in review must
  not move back); `after_create_pr` does move the issues when CI opens the PR.

Order of the setup (keep it): (1) the server, `project_key` and the secret names — the check
then prepares the empty line in `local.env`; (2) the four statuses of question 5; (3) the
developer types the token and the e-mail into `local.env` (never you); (4) the check (step 7)
calls Jira; (5) ask again only the rows it names, then check again.

## 5. Operation details

- `comment`: `text` — default `ale-spec {cycle}: {point} on {branch} - {outcome}`; placeholders
  `{issue}`, `{cycle}`, `{cycle_dir}`, `{point}`, `{phase}`, `{branch}`, `{outcome}`, `{where}`,
  `{instance}`.
- `transition`: `transition` — the transition name as shown in Jira (matched case-insensitively,
  also against the target status name); or, for following the cycle's phases, a
  **`transition_map`** (point → transition or target status name) and **`project_key`** (the
  Jira project key, e.g. `AD`; the check reads the project's statuses with it). Ask the four
  rows one by one, each with the ideal status and the fallback when the project has no such
  status (the developer may name any other status; never write a row without asking):

  | cycle stage | point | ideal | fallback |
  |---|---|---|---|
  | from pulling into the cycle to the end of the task list | `after_cycle_open` | `In Sdd Spec` | `In Progress` |
  | implementation | `before_implement` | `In Sdd Impl` | `In Progress` |
  | from validation to the PR | `before_validate` | `In Sdd Validate` | `In Progress` |
  | after the PR | `after_create_pr` | `In Human Review` | `In Review`, or none (the row is left out) |

  Without a PR (direct merge, `09`) leave the last row out; recommend `before_merge_deploy_test`
  instead only if the team asks. Bind the instance to the anchors of the rows (`run`).
  `skip_issue_types` — issue types left out of the transition (e.g. `["Epic"]`, whose workflow
  has none of these statuses); fill it only when the check names such a type and the developer
  accepts leaving it out.
  With one row in `cycle-sources.md` the transition moves the issue's neighbours too (as `read`
  finds them); with several rows exactly those. An issue already in the target status is left alone; one without the transition now is left
  out with a `warnings` line; a stopped run (`--stopped`) makes no transition.
- `read`: `fields` — default `summary,status,issuetype,priority,assignee,reporter,labels,description`.

## 6. `issue_pattern`, `skip_in_ci`, `only_in_ci`

`issue_pattern` default `[A-Z][A-Z0-9]+-\d+` — change it only if the project's keys look
different. `skip_in_ci` / `only_in_ci` default `false`, never both; see the `after_merge` rule in
step 2.

## 7. Check

Finish with:

```
python3 <platform-scripts-folder>/plugin-run.py --check <instance>
```

`PASS` → done. `FAIL_FATAL` → show the message and the instructions (a missing setting, or a
secret named in `token_env` / `user_env` not set yet), then run the check again.

For a `transition` instance with `transition_map`, off CI, the check calls Jira
(`GET /rest/api/2/project/<project_key>/statuses`): HTTP 401 / 403 → the token or the e-mail is
wrong (the developer fixes `local.env`); a status missing for an issue type → the instructions
name the type, the missing status and the available ones: ask again only the transition_map
rows with a missing status (recommend an available status, e.g. the fallback), or — for a type
like Epic — offer `skip_issue_types`; then run the check again. On CI the check only looks at
the secrets; other instances (`read`, `comment`) never call Jira in the check.
