# confluence-docbridge — setup interview

Read by the model during `/as-project-setup <instance>`. Ask one question at a time; for every
question say in one sentence what it is about and give your recommendation. Write the instance's
`.alespec-plugins/<instance>/config.json` (`run` and `plugin_settings`) and the Confluence lines of
`conventions.md`; never ask for and never write a secret value. In an empty project (no
`conventions.md` yet) the setup creates the file in its `plugins-only` state with only these lines
(the rule of `/as-project-setup`, "Plugins in an empty project").

What the plugin does: it is the bridge between the repository and Confluence, in two roles — **one
instance per role**, both from this one code, with one shared Confluence account and token:

| role | what it does | its address in `conventions.md` | its anchors |
|---|---|---|---|
| `design-input` | reads the design documents (LLD, HLD) **live from Confluence** at every phase that plans from them; the repository never holds a copy | the `**LLD …:**` and `**HLD …:**` lines (a page URL) | `project_setup_sources`, `cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `before_doc_sync` |
| `doc-sync` | publishes the generated documents after the green doc-sync gate, one page each, into its own folders under the project's Confluence folder, updating each page in place | the `**Generated docs in Confluence:**` line (a folder or page URL) | `after_doc_sync` |

The script reads and writes Confluence; the model never calls it. Neither role runs on CI.

## 1. What to use it for — the first question

Ask: *what should Confluence do for this project?*

- **the cycle's design input** — the LLD (and the HLD) live in Confluence, and the phases read them
  from there → a `design-input` instance;
- **doc sync** — the generated documents are published to Confluence → a `doc-sync` instance;
- **both** → two instances, made now one after the other, with the same secret names.

Recommend **both** when the LLD is a Confluence page; **doc sync** alone when the design documents
are files in the repository. Name the instances by role: `<NN>-docbridge-design-input` and
`<NN>-docbridge-doc-sync` (`/as-project-setup plugins` gives the free `NN`). Write `role` into each
instance's `plugin_settings`.

## 2. Where they run (`run`) — show it, do not ask

The role decides the anchors; write them into `run` and show them, e.g.

```
13-docbridge-design-input → project_setup_sources (20), cycle_open_sources (20), spec_sources (20),
                            plan_code_sources (20), plan_test_sources (20), before_doc_sync (50)
06-docbridge-doc-sync     → after_doc_sync (50)
```

`design-input`: at the source anchors the page's text is a mandatory source of the phase (the second
run of `/as-project-setup` proposes the stack, the architecture, the tests and the deploy from it,
01 plans the cycles from it, 02 the requirements, 03a / 03b the plans); at `before_doc_sync` it is the
design intent of the design-drift comparison. The text goes into the run's `pages/` folder, hidden
from git — never committed; the committed trace is the page's title, URL and version per phase,
and a version change during the cycle is a `⚠` warning. `doc-sync`: the doc-sync gate is green at
`after_doc_sync`, and `08` is the only phase that writes `docs-generated/`. Recommend no other
anchor: a run at an anchor that is not its role's stops with `FAIL_FATAL`.

## 3. The addresses — the lines of `conventions.md`

- **`design-input`:** the URL of the LLD page — `https://<site>.atlassian.net/wiki/spaces/<KEY>/pages/<id>/...`
  — goes into the `**LLD (Low Level Design):**` line (section *Project references*), as the line's
  pointer; the HLD page, if there is one, into the `**HLD …:**` line. **More pages** (the LLD split
  into several Confluence pages): ask for every URL, and write them as a list right under the line,
  one URL per item, the line itself left empty — every page is read, in this order:

  ```
  - **LLD (Low Level Design):**
    - https://<site>.atlassian.net/wiki/spaces/<KEY>/pages/<id>/<overview>
    - https://<site>.atlassian.net/wiki/spaces/<KEY>/pages/<id>/<time-api>
  ```
 `references` says which lines
  the instance reads: `["LLD", "HLD"]` (default) or `["LLD"]`. A line that keeps a repository path is
  read by the phase itself, as before. If the line already holds a URL or a path, show it and ask
  whether it stays.
- **`doc-sync`:** the URL of the folder (or parent page) where the project lives in Confluence —
  `.../wiki/spaces/<KEY>/folder/<id>` or `.../pages/<id>/...` — into the line
  `**Generált dokumentumok a Confluence-ben:**` / `**Generated docs in Confluence:**`, then one
  sentence (e.g. "the project's folder; the `confluence-docbridge` doc-sync instance keeps the
  generated documents in its own folders under it"). Recommend the project's own folder, not a
  folder of one cycle and not the space's root.

## 4. The server and the secrets — shared by the two instances

- `base_url` — leave it empty: it comes from the address URL (`https://<site>.atlassian.net`).
- `deployment` — `cloud` (Confluence Data Center has no REST v2; not supported).
- `user_env` and `token_env` — the NAMES of the variables holding the account e-mail and an
  Atlassian API token (one token of the account works for Jira and Confluence). A script cannot use
  the Atlassian MCP login of the agent session, hence the token. **The two instances use the same
  names.** The names come from the identifier question of `/as-project-setup` (always asked; the names are `<IDENTIFIER>_<NAME>`, no sequence number), endings `_USER` / `_TOKEN`. If the project already has a
  `jira` instance with the same account, recommend its identifier (no new secret); otherwise
  recommend `ATLASSIAN` (`ATLASSIAN_USER` / `ATLASSIAN_TOKEN`). Tell them where the values go (do not ask for them):
  `.alespec-secrets/local.env` (the check prepares the empty lines). No CI secret is needed. The
  account needs read access to the design pages, and write access to the space of the doc-sync
  folder (it creates folders and pages).

## 5. `doc-sync` only — what to publish, and `title_prefix`

Two parts, each a yes/no (`plugin_settings`):

| part | setting | default | folder under the project's Confluence folder |
|---|---|---|---|
| the generated documents — every top-level file of `docs-generated/` | `sync_docs` | `true` — **recommended** | `<title_prefix> — docs-alespec-autogenerated` |
| the test inventory — per category the summary `docs-generated/test-inventory/<category>/<category>-inventory.md` (never the single `TI-*.md` items) | `sync_test_inventory` | `false` | `<title_prefix> — testinventory-alespec-autogenerated` |

Recommend the documents only: the test inventory normally goes to Testmo (the `testmo` plugin's
`cases` mode). At least one part must be on. Then ask `title_prefix`, proposing the project's name
(empty means the project folder's name): it prefixes the folders and the pages (`<prefix> —
<path in docs-generated without .md>`), because Confluence titles — folders too — are unique in a
space, and a space usually holds several projects or modules.

## 6. Check

Finish each instance with:

```
python3 <platform-scripts-folder>/plugin-run.py --check <instance>
```

Order: the settings and the `conventions.md` lines → the check prepares the empty secret lines →
the developer types the e-mail and the token into `local.env` (never you) → the check again.
`design-input`: the check reads every page and says its title and version; `doc-sync`: it reads
the project's folder and says, per part, whether the plugin's folder exists or the first run
creates it. `PASS` → done; HTTP 401 / 403 → the token or the e-mail is wrong, or the account lacks
access; 404 → the URL is wrong (question 3). On CI the check never calls Confluence.
