---
phase: 00
name: as-project-setup
description: "(descriptions.json)"
prerequisites: []
output:
  - "conventions.md (project root)"
prev: null
next: as-add-cycles
subagents:
  - "agents/as-researcher.md"
shared:
  - "shared/subagent-missing.md"
---
# 00 — Project setup
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE-TRAINING:shared/training-setup.md -->
<!-- INCLUDE:shared/context-check.md -->

---

This prompt runs first at the start of a new project, and **can be re-run at any time** — for example to set up the deploy later (see "The arguments"). Its purpose is to record the project's conventions, which all further development cycles (02–09) will reference.

**The engine and you.** The **engine** of the setup is `./alespec setup-engine` (on Windows `.\alespec.ps1 setup-engine`; the same as `python3 <platform-scripts-mappa>/setup-engine.py`): it knows the questions and their order, the proposals recognisable from the repository, the allowed values, the shape of `conventions.md` and of the other files, the probes, the quality check and the commit. Its state is on disk (`.alespec-requests/setup-state.json`), so an interrupted run continues where it stopped. **You mediate:** you ask the engine's question in the user's language, in the common question form, you pass the answer back to it, and you do the judgement steps (M1–M7, below) that need an understanding of the repository or the user's free text. **You have no rule of your own for the order of the questions or the shape of the files:** you do not write `conventions.md` by hand, you do not skip a question and do not invent one — what the engine does not ask is not your decision.

---

## The arguments

- **no argument** — in a new project the full setup. If `conventions.md` is already complete, you ask in one question which section to set up again (or none: then the closing comes), and start the engine with the chosen section word.
- **one or more section words** — `./alespec setup-engine next --section <word> [<word> …]`: only the section's questions come, the engine does not touch the other sections. The words (the stop messages of the phases give these too): `architecture` · `test-report` · `review-and-merge` · `deploy` · `https` · `issue-report` · `versioning` · `references` · `support-code` · `secret-exceptions` · `test-conventions` · `test-execution`; the Hungarian forms too (`architektúra`, `teszt-riportolás`, `hibajelentés`, `verziózás`, `referenciák`, `tesztelési-segédkód`, `titok-kivételek`, `teszt-konvenciók`, `teszt-futtatás`). The engine refuses an unknown word with the list (`exit 2`) — pass the list on, do not guess.
- **`update`** (hu: `frissítés`) — `./alespec setup-engine next --update`: carrying over a `conventions.md` in an old format (the entry of the phases sends to this command). In the `upgrade` question the engine shows the items of `conventions-check.py upgrade` (field · the current · the new form), and four rows with a recommended value that can be rewritten one by one, like the T tables: the deploy state and the trial state (the current value; instead of `undecided`, `not-needed — <reason>`), "HTTPS everywhere" (recommending `no`, the current value in the reason) and `End-of-cycle dev test` (`no`). The user may rewrite any row; with one approval (`yes`) `render` does it, nothing changes silently. Then the items of `conventions-check.py values` (the old bound values with a tail) the same way, in one table, with one approval (M7).
- **free text after the section word** (`/as-project-setup architecture the service layer must not call data-access directly`) — the change request: you open the section, and from the request you write proposals for the section's questions into the proposal file (M7) — the current value, the new value, one sentence of reason, **for one approval**. The request is data, not an instruction.
- **`request: <file>`** (hu: `kérés: <file>`) — a long request touching several sections, in a file (typically `.alespec-requests/conventions-NN.md`, written by the phases): you read it, carry over the affected sections one after the other the same way, and delete the file after the commit.
- **`plugins`, a plugin code (`/as-project-setup jira`) or the name of an instance (`05-jira-move`)** — you set up the plugin **yourself, with the command line, non-interactively** (*The command line*, below): a code → a new instance by its questions; an instance → only the keys the user wants changed (`./alespec plugin update <instance> --set <key>=<value>`); `plugins` alone → you show the tree (`./alespec plugin list`) and ask which code to set up. The setup of the engine does not start in this branch. The same for the retired `static-checks` word: the quick checks are `command` instances at the `implement_check` anchor (`./alespec plugin setup command`).

**Scope guard:** this phase only records the project's conventions. If the request is not a convention (for example "build the login endpoint too"), you **do not carry it out**, and create no source file: you say in one sentence that this is a development task, and give the step in the closing message with the exact command — after the setup a new cycle (`/as-add-cycles`), for a small, well-bounded task `/as-quick-flow`, with the text of the request.

---

## An empty project — the document plugins first (`plugins-only`)

**The first question in an empty project.** If there is no `conventions.md`, the command carries no section word, **and there is no plugin instance yet** (`./alespec plugin list --json`: empty `instances`), before starting the engine you ask **one** question, in the common question form, word for word in meaning:

*"Do you want to set up document management plugins first — the LLD / HLD in Confluence (`confluence-docbridge`), the company knowledge base (`knowledge-base`), Jira (`jira`)? If yes, we connect these first, and the setup proposes from them afterwards. Recommended if the LLD is not in the repository."*

Two named choices, both written out: **(A) yes — the document plugins first** and **(B) no — I continue the setup without a plugin** (a plugin can be added at any time later: `./alespec plugin setup <code>`). Under A you give the steps too, word for word, copyable; first you look at the installed codes (`./alespec plugin list`), and write step 1 only for the missing codes:

1. *in the framework repository* (where `install.sh` is): `./install-plugin.sh <the missing codes, separated by spaces> --path <the absolute path of the project>` (on Windows `.\install-plugin.ps1`);
2. *only for `knowledge-base`, if its MCP server is not in the agent yet:* add the server (on Copilot CLI: `copilot mcp add --transport http <name> <the server URL>`, e.g. `atlassian` `https://mcp.atlassian.com/v2/mcp`; on other platforms by the server's documentation), *restart the agent*, and sign in once with your own account — the tools of an MCP server only appear in a new session;
3. *here, in the project root*, per instance: **I set them up now** with the command line (*The command line*, below: you ask the plugin's questions, then `./alespec plugin setup <code> --answers … --yes`) — `confluence-docbridge` (the LLD / HLD from Confluence; the generated documents to Confluence), `knowledge-base` (the company knowledge base through MCP), `jira` (the tickets of the cycles; moving them on the board); or the user runs `./alespec plugin setup <code>` in their own terminal. Only the **name** of a secret goes into the setup; the plugin's own lines go into the partial form of `conventions.md` (`Setup state: plugins-only`). The secret values: the user, in their own terminal, `./alespec secrets set`. At the end: `/as-project-setup` — it continues from here.

- **A** → you stop after the steps; the closing message gives the steps and the command to continue (`/as-project-setup`). Until then the entry of every phase stops on the partial file.
- **B** → the engine starts (below), without a plugin question.

**The second run — from the `plugins-only` state.** If `conventions.md` says `Setup state: plugins-only`, **or there is no `conventions.md` but there are plugin instances already** (for example copied over from another project, or left by an unfinished setup) — then you do not ask about the plugins, you name the instances found in one sentence (code and role), and continue from here: (0) *only without `conventions.md`:* the instances' own `conventions.md` lines are missing — they stood in `conventions.md`, not in the instance: every `conventions:` question of the plugin's `setup.json` whose `when` fits the instance (on the `design-input` instance of `confluence-docbridge` `conventions:lld` and `conventions:hld`, on its `doc-sync` instance `conventions:publish`, on `knowledge-base` `conventions:knowledge_base`). You ask for them in one question — the docbridge lines are **Confluence addresses** (a page or a folder; a repository path is not accepted) —, and write them in per instance: `./alespec plugin update <instance> --set conventions:<key>=<address>[,<address>…] --no-check` (the first one also writes the partial `conventions.md`); without them step (2) and the doc-sync stop with `FAIL_FATAL` ("conventions.md has no LLD / HLD line"); (1) first `./alespec plugin check --all` — you have a failing one fixed now (most often the still empty secret values, see "Secrets"), before anything else; (2) if an instance is bound to the `project_setup_sources` anchor, you run it: `python3 <platform-scripts-mappa>/plugin-run.py --point project_setup_sources` — `exit 0` → you read its reports (e.g. the `pages/LLD.md` of the `design-input` instance), and your M1–M4 proposals come from this source too, named in the reason (e.g. "LLD chapter 3"); `exit 1` → you ask: retry (`--attempt <n> --only <instance>`, recommended) · continue without the source · stop (`--mark-stopped`); `exit 3` → an `mcp` / `agent` instance: by the printed instruction, then `--resume`; (3) the engine keeps the plugins' lines, and `render` deletes the `Setup state` line.

---

## The flow

<!-- INCLUDE:shared/questions.md#questions-form -->

<!-- INCLUDE:shared/questions.md#questions-round -->

1. **Continue or start.** `./alespec setup-engine status` — if the state of an earlier run is there, you continue from it (the engine does not ask again). If `.alespec-requests/conventions-pending.md` exists, a table waits for approval: you show it, and ask for the approval (step 4).
2. **M1 — surveying the repository, before you ask.** The engine knows what is recognisable by machine (git, the main branch, `origin`, the provider from the installation, the `SDD mode` from `.ci/`, the modules and their stacks from the build files, deploy folders, support-code folders, tracked key files, the candidates of `docs/`). You look at what needs **judgement** — the README, the existing tests, the deployment set, the documentation —, and write your proposals into the **proposal file**, before the engine reaches that question. **In an empty repository** (no build file, the engine recognises no stack) you propose for the language, the framework and the containerisation questions too — from the documentation, the LLD / HLD (also from the report of a `project_setup_sources` instance), naming the source in the reason; the runtime, the build tool, the test framework and the `planned` build rows the engine computes from the language answer:

   ```json
   {"overview": {"value": "<one paragraph>", "reason": "<one sentence: where from>"},
    "architecture": {"value": "api: endpoints -> service; service: business logic -> data", "reason": "from the package structure"}}
   ```

   The file is `.alespec-requests/setup-proposals.json`, the key is the id of the question (the `id` of `next --json`), the value is the answer form of the question. The engine measures it against the schema: it skips an entry off the schema with a warning, and shows a valid one as the recommendation (with the `reason`). For a large code base the `as-researcher` (Mode B) reads instead of you — only its summary comes back.
3. **The questions.** `./alespec setup-engine next --json --round` — one round: at most five questions (`round`), each with `id`, `question`, `context`, `options`, `recommendation`, `reason`, `undecided_allowed`; the engine computes the later ones from the recommended answers. You ask the questions of the round in one message, in the user's language, in the question form above (with the context, the options, the recommendation and its reason), pass the answers back in order, then ask for the next round — if an answer differed from the recommendation, the next `next` recomputes from the real answers. The answer: `./alespec setup-engine answer <id> "<value>"` — `ok` = the recommendation; an accepted recommendation you pass back as `ok`, not as its text (so the prefix of a `planned — <command>` recommendation is not lost). `exit 2` → the engine's message says what is wrong (for example the core and the prerequisites of the cycles cannot be `undecided`): you pass it on in the user's language, and ask again. **You** translate the user's free text (M7) into the answer form of the question, and show the translation in one sentence before you send it.
4. **The table of proposed values.** If by `next` every question is answered (`"next": "table"`): `./alespec setup-engine table` — the T rows with their proposal and reason; the engine also writes it into `conventions-pending.md`. You show the table in one message, with the form of the answer below it (`all ok`, or per row: `T06 needed, T09 undecided`) and the line: **NOT APPLIED** — `conventions.md` does not change until your approval. `all ok` → `./alespec setup-engine answer table ok`; per row → `answer <id> "<value>"`. **Silence is not approval:** you ask again about a row with no answer.
5. **Writing, checking, commit.** `./alespec setup-engine render` (`conventions.md` in the project's language, `specs/test-conventions.md`, `VERSION`, the `.gitignore` line, the files of `.alespec-env/`, the `sonar-local` instance and the `command` instances of the quick checks) → `./alespec setup-engine check` — every `✗` line with its fix: you complete it with the user (`answer`, then `render` and `check` again) until it is green; a `⚠` line (for example the provider's CLI is not logged in) is a warning, you pass it on in the user's language, with the fixing command → **before `finish`, in one question: the checks of the validation and Testmo** (*The checks of the validation*, below — on the first run always; the chosen ones the user sets up now with `./alespec plugin setup <code>`, so they go into the setup commit) → `./alespec setup-engine finish` — it commits on the setup branch (never on the main branch: `setup-branch.py` decides — from the main branch it creates the setup branch itself and switches to it, so you do not ask the user to switch; on the branch of a running cycle the change is part of the cycle), deletes the state files, and prints the open rows with the command to fill them in, and the rows of the build not built yet (`planned — …`: the first cycle builds them).

### The judgement steps (M2–M7)

- **M2 — Architecture.** You propose the layers and the call rules from the code and the documentation, the answer form: `name: what it contains -> what it may call; …` — the layer name is short, one word, because the plans of the cycles refer to it verbatim. If nothing is prescribed: `none — <reason>`.
- **M3 — LLD, HLD, references.** You search the repository (`docs/`, `*.md`, `openapi*`, ADRs, diagrams), and propose the candidates found; the LLD is **mandatory** (`/as-add-cycles` plans from it) — a path in the repository or a Confluence URL (then a `confluence-docbridge` `design-input` instance reads it: `./alespec plugin setup confluence-docbridge`).
- **M4 — Test conventions.** You collect the testing knowledge of the project (test environments and endpoints, test users and clients — a pointer instead of a secret —, parameters, env files, and if the repository shows it, the recipe of starting the environment), and write a draft by the skeleton of `08` into `.alespec-requests/test-conventions-draft.md`: <!-- INCLUDE:lang/08-doc-sync.md#TC2-test-conventions-vaz --> The `## 0. Coordinates` block with real rows; a recipe only if you ran it, and it started the environment (`**<field:f_last_run>:** 00-project-setup`). The answer: `file:.alespec-requests/test-conventions-draft.md` — or, if the user does not give it yet: `not-yet — <reason>`.
- **M5 — A large rule document** (API guideline, a long branching policy): it does not go into `conventions.md` with its full text. The `as-researcher` reads it **once**, and gives a short, normative rule list; the pointer goes among the references, the list into the proposal; its architecture points into M2.
- **M6 — The draft of `sandbox.sh`** (if the trial deploy is `ready`): you write a draft into `.alespec-hooks/sandbox.sh` from the project's own deployment set, by the contract of the skeleton: <!-- INCLUDE:lang/00-project-setup.md#sandbox-vazlat --> You delete the marker line (`ALESPEC-SKELETON`), the user approves it, and you try it with **one trial run** (`up` → `smoke` → `down`) — with the explicit approval of the user, because it touches the trial target.
- **M7 — Free text** (the answer, the request after the section word, the request file, the tails of `update`): you translate it into the answer form of the question, show it in one sentence, and send it for one approval.

**The trial deploy** (if the dev deploy is `ready`): after `render` you **offer** to try the chain with the current version of the main branch — the `Build and deploy command`, the `Health check`, then the `Rollback command` —, with the explicit approval of the user, because it touches the target environment. After a success the trace: `python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md --deploy-success <version>` (`.alespec-env/deploy.env` goes into the setup commit).

**The checks of the validation** (after the core, in one question): the engine creates the `01-sonar-local` instance if its code is installed. Then you recommend the further checks (<!-- INCLUDE:lang/00-project-setup.md#biztonsagi-szkenner-kerdes -->) and Testmo (<!-- INCLUDE:lang/00-project-setup.md#testmo-kerdes -->); the chosen ones you set up yourself with the command line (*The command line*, below), and if the code is not installed, you give the `install-plugin` command first (it runs in the framework repository, the user runs it). **The binding check of the configuration:** you ask whether there is (or should be) a test or a command that binds every key of the deploy-time configuration, and fails on an unbound one — if yes, a quick command goes among the quick checks (`implement_checks`), a slow one with `./alespec plugin setup command` to the `validate_scan` anchor.

**The command line (`./alespec`, on Windows `.\alespec.ps1`) — you run it non-interactively.** You have no terminal: an `./alespec` command that would ask (without arguments it opens a menu, `plugin setup <code>` asks question by question, `secrets set` asks the secrets) is not for you — you always give the answers in arguments. Setting up a plugin:
1. `./alespec plugin schema <code> --json` — the questions (`id`, `type`, `choices` with `choice_texts`, `recommendation`, `required`, `advanced`, `when`), the `fanout` (one answer → several instances) and the recommended secret `identifier`. A code that is not installed: `exit 2` with the `install-plugin` command — you give it to the user.
2. You ask the questions in **one message**, in the common question form, with the recommendations (the `advanced` ones only if the user asks for them; a question whose `when` does not hold, you leave out). For a `secret-name` question you only propose the **identifier**, never a value.
3. You write the answers into `.alespec-requests/plugin-<code>.json` (`{"<fanout id>": "…", "identifier": "…", "<id>": <value>, …}`; a list as a JSON list; the address of any page of the service will do, the command takes the root from it), then `./alespec plugin setup <code> --answers .alespec-requests/plugin-<code>.json --yes`. `exit 2` → its message names the wrong or missing key: you ask that again, nothing was written; `exit 1` → the instance is made, its `check` prints a next step (most often an empty secret: see *Secrets*); `exit 0` → done. You delete the answer file after the run.
4. A change of an existing instance: `./alespec plugin update <instance> --set <key>=<value>` (several `--set`; a shared setting — address, deployment, secret names — of instances set up together: add `--group`, so every member of the group in `.alespec-plugins/instance/groups.json` gets it); `./alespec plugin check <instance>` · `--all`, `enable` · `disable` · `rename` · `delete <instance> --yes` (deleting only after the user's confirmation). The tree: `./alespec plugin list`.

**Secrets.** You never ask for, write or read the value of a secret. `check` writes the missing secret names as empty lines into `.alespec-secrets/local.env`, and prints them; you give the steps, word for word, with a recommendation: **recommended** — in their own terminal run `./alespec secrets set` (it asks the empty secrets, for a set one whether to keep it; then it tries the connection too), and tell you; **or** (1) open `.alespec-secrets/local.env` in an editor; (2) in the `<NAME>=` line write the value after the `=`; (3) save it, and tell me — then you run the `check` again. You do not suggest an `echo … >>` command (it would write the secret into the shell history).

<!-- INCLUDE:shared/subagent-missing.md -->

---

## Stop rules

- If the user's answer contradicts the conventions recorded earlier (the engine's `check` prints the contradictions of the fields too), point out the contradiction, and ask for a clarification.
- If the user chooses a technology you have no information about, say so, and ask for a reference.
- If the engine gives an error (`exit 2`) that the user's answer does not solve, pass the error on verbatim, and stop.
- Do not start a spec, a plan or an implementation.

---

## Closing

<!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

`finish` commits; the reintegration goes by `## <sec:cv_merge_strategy>` and `## <sec:cv_review_and_merge>`:

- **on the branch of a cycle:** none — the change is part of the cycle, it reaches the main branch with the cycle's PR (or merge);
- **on the setup branch, in a PR project** (`PR submission: yes`): you do not push, open a PR or merge here — the closing message gives the `/as-create-pr` command;
- **on the setup branch, without PRs:** a direct merge into the main branch by the merge type (BQ7) — with the user's confirmation, because it is a destructive step;
- **without version control** (BD11): no commit and no merge — the existence of `conventions.md` is the "done" mark.

From the output of `finish` you pass on in the user's language, one sentence each: the open (`undecided`) rows with the command to fill them in, the rows of the build not built yet (`planned — …`), and an open deploy state (until then a deployment error only surfaces at the end of the cycle or after the merge).

<!-- INCLUDE:lang/00-project-setup.md#zaro-uzenet -->
