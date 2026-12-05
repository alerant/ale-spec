# confluence — setup interview

Read by the model during `/as-project-setup <instance>`. Ask one question at a time; for every
question say in one sentence what it is about and give your recommendation. Write only the
instance's `.alespec-plugins/<instance>/config.json` (`run` and `plugin_settings`); never ask for
and never write a secret value.

What the plugin does: after the green gate of `/as-doc-sync` (anchor `after_doc_sync`) it
publishes the project's generated documents to Confluence — every top-level file of
`docs-generated/` and, per test category, `docs-generated/test-inventory/<category>/<category>-inventory.md`
(not the single `TI-*.md` items) — one page each, under the target folder or parent page. An
existing page is updated in place (a new version; unchanged content makes none), so the page links
stay. The script reads and uploads the files; the model never sees them. A failure (server
unreachable, HTTP error, missing token at run time) is `SKIPPED` with a `⚠` warning: the doc-sync
commit never waits for Confluence, and the developer publishes again with
`plugin-run.py --point after_doc_sync --cycle-dir <cycle> --only <instance>`.

## 1. The target — `conventions.md`, not the config

The target is the `conventions.md` line `**Generált dokumentumok a Confluence-ben:**` /
`**Generated docs in Confluence:**` (section *Project references*): the URL of a Confluence folder
(`https://<site>.atlassian.net/wiki/spaces/<KEY>/folder/<id>`) or of a parent page
(`.../wiki/spaces/<KEY>/pages/<id>/...`), then one sentence. If the line is missing or says
`nincs` / `none`, stop here and run `/as-project-setup references` first (recommend a folder made
for the generated documents).

## 2. Where it runs (`run`)

Default `after_doc_sync` (priority 50). Keep it: the gate is green there and the documents are
final. Recommend no other anchor.

## 3. The server and the secrets

- `base_url` — leave it empty: it comes from the target URL (`https://<site>.atlassian.net`). Set
  it only if the API is reached at another address.
- `deployment` — `cloud` (Confluence Data Center has no REST v2; not supported).
- `user_env` and `token_env` — the NAMES of the variables holding the account e-mail and an
  Atlassian API token (one token of the account works for Jira and Confluence). Propose
  `<INSTANCE>_<NN>_USER` / `<INSTANCE>_<NN>_TOKEN` — e.g. instance `06-confluence` →
  `CONFLUENCE_06_USER`, `CONFLUENCE_06_TOKEN`. If the project already has a `jira` instance with
  the same account, the developer may reuse its variable names. Tell them where the values go (do
  not ask for them): locally `.alespec-secrets/local.env` (the check prepares the empty lines);
  on CI the secret store. The account needs write access to the target space.

## 4. `title_prefix`, `skip_in_ci`, `only_in_ci`

`title_prefix` — the page titles are `<prefix> — <path in docs-generated without .md>` (e.g.
`adam-demo — architecture`); empty means the project folder's name. Confluence titles are unique
in a space: recommend the project's name. `skip_in_ci` / `only_in_ci` default `false`, never both
(`after_doc_sync` does not run in central CI).

## 5. Check

Finish with:

```
python3 <platform-scripts-folder>/plugin-run.py --check <instance>
```

Order: the settings → the check prepares the empty secret lines → the developer types the e-mail
and the token into `local.env` (never you) → the check again. Off CI the check reads the target:
`PASS` → done; HTTP 401 / 403 → the token or the e-mail is wrong, or the account lacks access;
404 → the target URL is wrong (`/as-project-setup references`). On CI the check only looks at the
secrets.
