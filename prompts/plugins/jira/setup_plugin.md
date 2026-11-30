# jira — setup interview

Read by the model during `/as-project-setup <instance>`. Ask one question at a time; for every
question say in one sentence what it is about and give your recommendation. Write only the
instance's `.alespec-plugins/<instance>/config.json` (`run` and `plugin_settings`); never ask for
and never write a secret value.

What the plugin does: one Jira operation per instance, on the issue whose key is in the cycle's
branch name (the branch template's `<jira>` placeholder — `cycle-open.py --jira`). Several
operations = several instances (e.g. `02-jira-read`, `04-jira-comment`, `05-jira-done`). A
failed call (no key in the branch, server unreachable, HTTP error, unknown transition) is
`SKIPPED` with the reason; it never stops a phase.

## 1. `operation`

- `read` — the issue's fields into the instance's `out_dir` (`issue.json` and a short
  `issue.md`), so a later plugin or the agent can read them (e.g. at `before_validate`);
- `comment` — a comment from the `text` template (e.g. at `after_create_pr`);
- `transition` — a status change by the transition's NAME (e.g. "Done").

## 2. Where it runs (`run`)

No default binding. Recommended anchors: `after_merge_deploy_test`, `after_create_pr`,
`after_merge` (for `read`: `before_validate`). Write e.g.
`"run": [{"point": "after_create_pr", "priority": 20}]`.

**`after_merge` on the central CI is the close of the PR round — no merge happens there.** A
merge-bound instance (typically a `transition` to "Done" at `after_merge`) must have
`skip_in_ci: true`; recommend it explicitly in that case.

## 3. The server: `base_url` and `deployment`

`base_url`: e.g. `https://yourcompany.atlassian.net` (no `/rest/...`). `deployment`:

- `cloud` — Basic auth with the account e-mail and an API token: ask for `user_env`, the NAME of
  the variable holding the e-mail (propose `<INSTANCE>_<NN>_USER`);
- `datacenter` — a personal access token (Bearer); no `user_env`.

## 4. `token_env` — the name of the secret

Only the variable NAME goes into the config. Propose `<INSTANCE>_<NN>_TOKEN` — the instance's
name part in capitals with `-` → `_`, and its sequence number, e.g. instance `02-jira-comment` →
`JIRA_COMMENT_02_TOKEN` (and for Cloud `JIRA_COMMENT_02_USER`). The developer may override it.
Tell them where the values go (do not ask for them):

- locally: `.alespec-secrets/local.env` (git-ignored; create it if missing), one line each, e.g.
  `JIRA_COMMENT_02_TOKEN=...`, `JIRA_COMMENT_02_USER=name@example.com`;
- on CI: the CI secret store, exposed to the job as environment variables of the same names.
  The CI preflight (`plugin-run.py --preflight`) stops before the agent if one is missing.

## 5. Operation details

- `comment`: `text` — default `ale-spec {cycle}: {point} on {branch} - {outcome}`; placeholders
  `{issue}`, `{cycle}`, `{cycle_dir}`, `{point}`, `{phase}`, `{branch}`, `{outcome}`, `{where}`,
  `{instance}`.
- `transition`: `transition` — the transition name as shown in Jira (matched case-insensitively,
  also against the target status name).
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
secret named in `token_env` / `user_env` not set yet), then run the check again. The check does
not call Jira.
