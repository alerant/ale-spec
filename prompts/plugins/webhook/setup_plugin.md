# webhook — setup interview

Read by the model during `/as-project-setup <instance>`. Ask one question at a time; for every
question say in one sentence what it is about and give your recommendation. Write only the
instance's `.alespec-plugins/<instance>/config.json` (`run` and `plugin_settings`); never ask for
and never write a secret value.

What the plugin does: it posts a short message to a Slack or Microsoft Teams incoming webhook.
A failed delivery (webhook unreachable, non-2xx answer) is `SKIPPED` with the reason — a notifier
never stops a phase. E-mail is not this plugin: for e-mail create a `command` instance that runs
e.g. `msmtp` (or `sendmail`) with the message.

## 1. Where it runs (`run`)

The plugin has no default binding. Offer the 09 anchors (recommended: one of them per instance,
priority 10):

- `after_merge_deploy_test` — the end of `/as-merge-deploy-test` (deploy and dev test done or stopped);
- `after_create_pr` — after `/as-create-pr` created the PR (or stopped);
- `after_merge` — the end of `/as-merge`; **on the central CI it is the close of the PR round
  (no merge happens there)**, run once on every exit, without a model.

Write e.g. `"run": [{"point": "after_merge", "priority": 10}]`.

## 2. `format`

`slack` or `teams`. Slack: an "Incoming Webhook" URL of a Slack app. Teams: the URL of a Teams
Workflows flow "Post to a channel when a webhook request is received" (the plugin sends one
Adaptive Card).

## 3. `url_env` — the name of the secret

The webhook URL is a credential: only its variable NAME goes into the config. Propose the name
`<INSTANCE>_<NN>_WEBHOOK_URL` — the instance's name part in capitals with `-` → `_`, and its
sequence number, e.g. instance `03-team-slack` → `TEAM_SLACK_03_WEBHOOK_URL`. The developer may
override it. Then tell them where the value goes (do not ask for it):

- locally: `.alespec-secrets/local.env` (git-ignored; create it if missing), one line `TEAM_SLACK_03_WEBHOOK_URL=https://...`;
- on CI: the CI secret store, exposed to the job as the environment variable of the same name.

## 4. `text` and `title` (optional)

The default text is `ale-spec {cycle}: {point} on {branch} - {outcome}`, the default title
`ale-spec {cycle}`. Placeholders: `{cycle}`, `{cycle_dir}`, `{point}`, `{phase}`, `{branch}`,
`{outcome}`, `{where}` (`CI` / `local`), `{run_url}` (the CI run's link, empty locally),
`{instance}`. `{outcome}` is guessed from the cycle's files (a newer `failed-validation-NN.md` →
"stopped - human decision needed (...)", a report → "passed", otherwise "finished"; at
`after_merge` on CI "PR round closed (CI, no merge); " in front). Recommend the default.

## 5. `skip_in_ci` / `only_in_ci`

Both default to `false`. Recommend `only_in_ci: true` when the team wants to hear only about the
CI's PR round, `skip_in_ci: true` when the notification is for local runs only. Never both.

## 6. Check

Finish with:

```
python3 <platform-scripts-folder>/plugin-run.py --check <instance>
```

`PASS` → done. `FAIL_FATAL` → show the message and the instructions (typically: the secret named
in `url_env` is not set yet — put it into `.alespec-secrets/local.env`), then run the check again.
