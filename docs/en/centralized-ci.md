# CICD in ale-spec

← [Back to the main page](../../README.md) · [Page index](README.md)

> **⚠ Status: the chain is BEING BUILT.** This page describes the **designed** behaviour and marks what is already in place. What lives today: the `.ci/` folder, the centralized mode of the installer, the `ci-run-skill.sh` adapter with cycle resolution, the `ci-run-review-merge.sh` entry point and the `ci-status.sh` status check — the latter two **measured locally, in a throwaway repository**, not yet on a real CI runner. What does **not** yet: the pipeline templates. The principle of the framework is that we do not promise what has not been tried out — but we do not keep quiet about it either, which is why every section carries the marking.
>
> | part | status |
> |---|---|
> | the `.ci/` file class · wiring the CI agent in at build time · installer flags | ✅ **done** |
> | the `ci-run-skill.sh` adapter (running one skill + the gates + cycle resolution from the PR diff) | ✅ **done** |
> | `ci-run-review-merge.sh` (the entry point of the PR round) · `ci-status.sh` (the status check) | ✅ **done, for GitHub** — measured locally (throwaway repository, `gh` stub); **not yet run on a real CI runner** |
> | Sonar in the PR round: plugin instances (`sonar-local` on the developer's machine, `sonar-remote` in the central CI), at the `validate_scan` anchor | ✅ **done** — each plugin decides itself where it runs (`skip_in_ci` / `only_in_ci`); before the agent the CI checks the enabled `command` instances (`plugin-run.py --preflight`); in CI `sonar-remote` reads the job's environment |
> | the GitHub Actions and Azure Pipelines templates | 🚧 **under development** |
> | PR handling on Azure DevOps (`09a` opening a PR, `09b` merging) | 🚧 **under development** |

---

## What centralized SDD is

The framework has **two modes**, and the dividing line runs at a single point: **the submission of the PR**.

The [training mode](installation.md#training-mode---training-mode) (`--training-mode`) works centralized only on the rule-based route (`--ci-agent none`): ale-spec does not run on CI there; with a CI agent the installer stops, the CI always runs the full validation.

On the **isolated** route everything runs on the developer's machine, all the way to the merge. On the **centralized** route the developer pushes the branch with a single push (the generated cycle status committed before the push) and opens the PR with the `/as-create-pr` phase — so opening the PR starts one round —, **and stops there**. The cycle is already closed in the roadmap in the PR (`✅`), so the merge brings the closed roadmap to the main branch. The cycle closes with the merge; after it, `/as-finish-pr` notices it on the developer's machine: it asks the provider whether the PR was merged, brings in the main branch, and gives the next step (at the end of a bugfix cycle the continuation of the suspended cycle). From there bringing in the main branch, the validation (with a fix loop), the evidence and the green check run **without a human**, on the CI/CD; after the green check **a human merges** the PR at the provider — the CI does not merge. On the **no-PR** branch there is no CI round: there the cycle closes with the deploy to the test environment and the dev test (`as-merge-deploy-test`) — this page describes the PR branch.

What the two modes do **not** change: the `00`–`08` phases, the artifacts, the gate scripts and the evidence logic are identical. The centralized route is not a different process — it is **the same process running in a different place**.

> **The `SDD mode` field is DESCRIPTIVE, not controlling.** Its value comes from the installation: `/as-project-setup` does not ask about it, it writes it from the `.ci/` folder (present → `centralized`, absent → `isolated`; another mode needs a reinstall with the other `--sdd-mode`). It sits in `conventions.md` so that the developer knows which route the project is on — but at run time **no script and no skill branches on it**. Which cycle-end skill runs is decided by the `PR submission` field; whether there is a `.ci/` in the project, by the **installation**; whether a CI round runs at all, by whether a pipeline **calls** the entry point. That is the project's business, not the framework's.

> **Rule-based variant — the framework does not run on CI.** After the centralized answer the installer asks whether ale-spec should run on CI (`--ci-agent none` = no). In that case the developer's side is the same (`/as-create-pr` opens the PR and stops), but the CI part of the chain below **does not run**: the rules of the provider take the PR (required reviewers, the project's own pipeline, the branch policy), and after the merge `/as-finish-pr` closes the cycle. `.ci/` holds only a `README.md` (`CI_AGENT="none"`): no entry point, no CI agent, no selftest; no bringing in of the main branch, no version bump, no validation of the PR round and no check either — if needed, the project's own pipeline does them. Details: [Installation](installation.md#the-mode-of-the-cycle-end-and-the-ci-agent).

SDD lasts **until the PR is merged**. After the merge the framework writes no more cycle files: the cycle closes and its branch may be deleted. The real e2e round deployed into the dev environment is an independent event of the **project's CI/CD**, outside the framework — it does not touch the cycle (see the part on test management under [The pipeline templates](#the-pipeline-templates) below).

---

## The chain end to end

`/as-create-pr` opens the PR on GitHub with the `gh` CLI, so it needs a `gh` login on the developer's machine: without one it stops right at the start, before any other work, and gives the command (`gh auth login` in a new terminal, then the skill again). A `GITHUB_TOKEN` environment variable overrides the login of `gh` — if it belongs to another account, take it out of that terminal. After `/as-create-pr` the **submission of the PR is the triggering event**. From there on there are three actors, and each decides something different.

**The external review of a spec / plan starts no PR round.** The PR of a review requested during planning (`/as-external-review-create`, source `<the cycle branch>--review-<phase>`, target the cycle branch) is not the PR of the cycle: on GitHub the `branches:` filter of the sample does not even start it, on GitLab the job starts (*Pipelines must succeed* would not let an MR without a pipeline be merged either), and the runner exits green at the start.

```mermaid
flowchart TD
    classDef dev   fill:#e0f2fe,stroke:#2563eb,color:#1e293b;
    classDef ci    fill:#f3e8ff,stroke:#8b5cf6,color:#1e293b;
    classDef prov  fill:#dcfce7,stroke:#16a34a,color:#1e293b;
    classDef out   fill:#f1f5f9,stroke:#64748b,color:#1e293b;

    subgraph DEV["<b>🖥️ LOCAL</b>"]
        D1["phases 02–08<br/><i>spec · plan · tasks · analyze<br/>implementation · validation · doc-sync</i>"]:::dev
        D2["<b>/as-create-pr</b> (09a)<br/>push the branch + open the PR"]:::dev
        D3(["it STOPS here<br/><i>the cycle is still open</i>"]):::out
        D1 --> D2 --> D3
    end

    subgraph CI["<b>⚙️ CI/CD</b>"]
        C1["the pipeline CLONES and INSTALLS<br/><i>project + alespec + install.sh</i>"]:::ci
        C2["<b>.ci/ci-run-review-merge.sh</b><br/>the single entry point of the PR round"]:::ci
        C3["bringing in the main branch → validation<br/><i>with a fix loop</i>"]:::ci
        C4["COMMITTING the evidence<br/>and pushing to the PR branch"]:::ci
        C5["writing the STATUS CHECK via API<br/><b>alespec/review-and-test-runner</b>"]:::ci
        C1 --> C2 --> C3 --> C4 --> C5
    end

    subgraph PROV["<b>🔀 PROVIDER</b>"]
        P1{"the branch policy decides:<br/>is EVERY required check green?"}:::prov
        P2(["a HUMAN merges it<br/><i>on the PR, after the green check</i>"]):::out
        P3(["WAITS — it does not proceed by itself"]):::out
        P1 -- "yes" --> P2
        P1 -- "no" --> P3
    end

    D3 -. "the submission of the PR<br/>is the TRIGGERING EVENT" .-> CI
    C5 --> PROV
```

**The three lanes:** **local** — the developer machine, with phases `00`–`09a` · **CI/CD** — runs without a human, from the submission of the PR · **provider** — the branch policy, which states mergeability, and where a human merges after the green check.

**The point in three sentences.** The **validation** (the review in it) is the agent's job, because it takes judgement. Whether the round **proceeds** is decided by a deterministic gate, not by the agent. Whether the PR **may be merged** is decided by the provider's policy, and **the merge itself** by a human — not by the framework.

That last one is not a matter of style. If `conventions.md` stated that "no human approval is needed" while the server required it, the chain would **fail at the last step in every single cycle** — at the most expensive point. So the framework does not decide on behalf of the policy: it **asks**.

---

## The PR round — the validation

The round runs **a single quality role**, on a single checkout (the source branch of the PR): the **validation**. It is the same skill as on the developer's machine (`as-validate`, `as-validate-quick-flow` in a quick-flow cycle), with the same tests, static checks and code review — it only writes into a different folder: under `test-report/pr-validate/`, with one `round-NN/` subfolder per round. The validation runs **with a fix loop**: if the review or a test fails, the fixer agent repairs it and the round runs again. A human is needed only when the failure does not go away after three fix attempts, or cannot be fixed in the first place.

| step | when it runs | what it looks at | who runs it |
|---|---|---|---|
| **bringing in the main branch** | **before** the validation | merges the fresh main branch into the cycle branch and bumps the version | deterministic scripts |
| **validation** | **after** bringing it in | the code **merged with** the main branch: fast tests, static checks and code review, heavy tests, the DoD gate, the review of the tests | the **agent** (`ci-run-skill.sh as-validate`), with the verdict of the gates |

The order is **fail-fast**: if the fast tests fail, the expensive steps do not even start. If the green full round of the local validation already refers to the very same code, the CI round **may be skipped** — see below. **In a support-code cycle** (the cycle changed only test support code, by the `## Test support code` table of `conventions.md`) the version does not change, and the PR round runs a support-code round just like on the developer's machine: only the quick tests, without the static layer, the code review and the heavy tests ([Conventions](conventions.md#test-support-code-what-is-not-the-product)).

**The PR round does not deploy onto the dev environment.** If the project asks for a dev deploy during validation (`conventions.md`: `Dev deploy during validation: yes`, `Dev deploy route: all`), it runs on the developer's machine, in the local validation; the validation of the PR round writes the step as a stated skip into the `results.json` of the round, and does not deploy.

**The trial deploy in the PR round.** If the cycle affects the deployment, the full round of the validation — **regardless of the plan's trial decision** (the plan's `Deploy trial during validation: no` decision only applies to the validation running on the developer's machine), just as on the developer's machine — deploys into a **trial target** with the project's hook (`.alespec-hooks/sandbox.sh`) and smoke-tests it, with `AS_CI_RUN=1` (the hook knows from it that it runs in CI; if the CI reaches another trial target than the developer machine, the hook decides that). Code `1` of the hook is a failure of the round and goes into the fix loop; code `4` (the trial target cannot be reached) is an environment error — the PR round stops, a human decision; code `3` (the skeleton) is a stated skip, and the local, deployment-like trial protects; an unknown code → `exit 2`. The runner has to reach the trial target, and it has to get the hook's secrets as env vars. **The real dev deploy after the merge still belongs to the project's CI/CD.** Skipping the round (`pr-round.py skip`) is valid for a cycle that affects the deployment only if the trial deploy of the local green full round really ran — one replaced by `package-smoke` is not enough. The contract of the hook: [conventions.md — the trial deploy and the hook](conventions.md#the-trial-deploy-and-alespec-hookssandboxsh).

At the end **a single machine check** goes onto the PR:

```
alespec/review-and-test-runner    ✓ / ✗
```

**Why one and not two.** Two checks would run into a circularity: the tests' check would be needed for mergeability, but the tests could start only once the PR is already mergeable. One shared check removes this — and it is what allows **the check to go out AFTER the evidence**. The price, stated plainly: the PR page does not show which half failed; the report, the job log and the PR comment do.

> **The CI round is a FORMAL safety gate, not the primary quality gate.** The same validation has already run on the developer's machine, and `PASS` can only be given from a green full round (in a cycle without a product change, from a green support-code round). If the cycle branch was in sync with the fresh main branch before the local validation, the CI round finds nothing new — so under normal circumstances it **neither fixes nor fails**. It guards against the cases where the developer did not run the validation, wrote the report clean by hand, or the main branch moved on in the meantime and the code brought in gives a different result. If it nevertheless has to fix something, that shows the local validation was incomplete. Details: [The self-healing loops](self-healing-loops.md).

### The three CI scripts

The installer puts three scripts into the `.ci/` folder of the project; the pipeline calls only two of them directly.

| script | what it does | who calls it |
|---|---|---|
| `ci-run-review-merge.sh` | the **entry point of the PR round**: from the PR to the green check, with every check, the evidence, the status check and the failure branch | the pipeline, on every PR event |
| `ci-run-skill.sh` | the **adapter of one skill**: it runs a skill (in the PR round `as-validate`) with the agent wired in at installation, and takes the verdict from the deterministic gates, not from the agent | `ci-run-review-merge.sh` (the validation, the cycle resolution); the pipeline only for `--selftest` and `--resolve-cycle` |
| `ci-status.sh` | the **machine status check** `alespec/review-and-test-runner` on a commit, through the provider's API | `ci-run-review-merge.sh` (idempotency, green check, failure branch); the pipeline's `always()` branch |

The call chain: the pipeline → `ci-run-review-merge.sh` → `ci-run-skill.sh` and `ci-status.sh`; and if the main script died, the pipeline's `always()` branch → `ci-status.sh failure --only-if-missing`. All three read the same environment; a variable shared by several scripts is described once, in the table of `ci-run-review-merge.sh`.

### How `ci-run-review-merge.sh` works inside

The **single entry point** of the PR round. Its contract in one sentence: *starting from the PR it carries the cycle end through — bringing in the main branch, the validation with a fix loop, evidence, status check, closing the roadmap — and wherever it stops it **leaves a trace, runs the closing anchor of the round (`after_merge`), and stops**.* **It does not merge:** after the green check a human merges the PR at the provider.

```
.ci/ci-run-review-merge.sh [--cycle <path>] [--dry-run] [--local]

  exit 0 = green   (every machine gate green, the check is out — waiting for the merge)
  exit 1 = failure (the validation failed: the three fix attempts ran out, or on a
                    fork PR it failed without fixing — evidence on disk)
  exit 2 = a human decision is needed (a case that cannot be fixed: merge conflict,
           environment error, weakening of the contract, a drift proposal — a
           content change in the spec or the plan —, the drift limit, an open
           *-questions.md, a recurring error, the failure of another cycle; the
           gate of the generated documentation; a missing precondition)
```

#### Parameters and environment variables

**Switches.**

| switch | what it does | default | example |
|---|---|---|---|
| `--cycle <path>` | the folder of the cycle to close | resolved from the diff of the PR (`ci-run-skill.sh --resolve-cycle`: exactly one `specs/cycle-*/` folder may change; on a merged PR from the `cycle-NN` number of the branch name) | `--cycle specs/cycle-07-login` |
| `--dry-run` | runs the setup checks and every precondition, prints the plan and the current skip condition, then exits — no agent, no push, no status check | off | `--local --dry-run` |
| `--local` | the same round from the developer's machine, with the machine's own `gh` and agent logins instead of the tokens (see the *Local mode* table under [Secrets](#secrets)) — and with two extra guards: a clean working tree and a branch that is not ahead of origin | off (the CI run) | `--local` |
| `-h`, `--help` | prints the usage | — | exit `2` |

**Environment variables.** "From the runner" means the value the pipeline sets in the `env:` block of the job (the sample pipelines hold all of them); under `--local` most of them are derived from the machine.

| variable | what it is for | required | default | where it comes from (GitHub · Azure · `--local`) |
|---|---|---|---|---|
| *identifying the PR* | | | | |
| `AS_BASE_REF` | the target branch of the PR — the main branch brought in, the base of the cycle resolution | no | `origin/HEAD`, then `main` | `github.base_ref` · `System.PullRequest.TargetBranch` · the base branch of the PR from `gh pr view` |
| `AS_HEAD_REF` | the source branch of the PR — the checkout, the evidence push, the status check; if it ends in `--review-02` / `--review-03a` / `--review-03b`, and the target branch (`AS_BASE_REF`) is exactly the branch without the suffix, the runner exits with one line and `exit 0` (the external review of a spec / plan) | on a detached HEAD | the current branch | `github.head_ref` · `System.PullRequest.SourceBranch` · the current branch |
| `AS_HEAD_SHA` | the source commit at the trigger — if the branch has moved on since, the run says so and evaluates the newer state | no | — | `github.event.pull_request.head.sha` · `System.PullRequest.SourceCommitId` · — |
| `AS_PR_ID` | the number of the PR — the PR comment, the PR analysis of a `sonar-remote` instance | **on Azure**, and if a `sonar-remote` instance runs in the CI | on GitHub found by the pair of branches (`gh pr list`) — the entry point resolves and exports it before the pre-check of the plugin instances | `github.event.pull_request.number` · `System.PullRequest.PullRequestId` · `gh pr list` |
| `AS_PR_FROM_FORK` | `true` / `false` — a PR from a fork: the validation runs without fixing, no push or comment | no | from the runner | the GitHub event file · `SYSTEM_PULLREQUEST_ISFORK` · `false` |
| `AS_PROVIDER` | `github` / `gitlab` / `azure` | no | the `CI_PROVIDER` wired in at installation (`--git-provider`), then from the runner: `TF_BUILD` → azure, `GITHUB_ACTIONS` → github, `GITLAB_CI` → gitlab, else `gh` + token → github | the runner · the runner · the wired `CI_PROVIDER`, failing that `github` if `gh` is installed |
| *secrets* | | | | |
| `GH_TOKEN` / `GITHUB_TOKEN`, `GITLAB_TOKEN`, `SYSTEM_ACCESSTOKEN`, the agent key (`ANTHROPIC_API_KEY` / `CLAUDE_CODE_OAUTH_TOKEN`, `CURSOR_API_KEY`, `GEMINI_API_KEY`), the secrets named in the plugin instance configs (for example the `url_env` of a `webhook` instance, the `token_env` of a `sonar-remote` instance, or `SONAR_TOKEN`) | the provider, the agent, the plugin instances | by the provider and the agent; an instance's, if the instance runs in the CI | — | see the table of [Secrets](#secrets) and its *Local mode* table |
| *the `sonar-remote` plugin (only if the project binds such an instance)* | | | | |
| `SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` | the CI variables of a `sonar-remote` instance: in the CI they override the address, the key and the organization of the instance config — the plugin reads them itself | if a `sonar-remote` instance runs in the CI and its config does not give them (the organization if the server asks for it) | the instance config | CI variables (`vars.*`) · pipeline variables · — |
| *the agent* | | | | |
| `AS_CI_ALLOWED_COMMANDS` · `AS_CI_ALLOWED_TOOLS` | the project's own commands on the allowlist of the agent (`antigravity` in `rules` mode · `claude-code`) — read by `ci-run-skill.sh` | no | — | the `env:` block of the job |
| *overrides* | | | | |
| `AS_PROJECT_ROOT` | the root of the project | no | the parent folder of `.ci/` | — |
| `AS_SCRIPTS_DIR` | the folder of the gate scripts | no | found by the agent wired in (`.claude/scripts`, `.agents/scripts`, …) | — |
| `AS_CONVENTIONS` | the path of `conventions.md` | no | `conventions.md` | — |
| `AS_PYTHON` | the Python interpreter | no | `python3` | — |
| `AS_VALIDATE_TIMEOUT` | the time limit of the whole validation, in seconds — keep the job timeout larger | no | `10800` (3 hours) | the `env:` block of the job |
| `AS_CI_GIT_NAME` · `AS_CI_GIT_EMAIL` | the author of the CI's commits (merge, evidence, roadmap — all with `[skip ci]`) | no | `alespec CI` · `alespec-ci@users.noreply.github.com` | — |

**On a GitLab runner** (merge request pipeline) `AS_HEAD_REF`, `AS_BASE_REF` and `AS_PR_ID`, when empty, come from `CI_MERGE_REQUEST_SOURCE_BRANCH_NAME`, `CI_MERGE_REQUEST_TARGET_BRANCH_NAME` and `CI_MERGE_REQUEST_IID`; an MR from a fork is signalled by `CI_MERGE_REQUEST_SOURCE_PROJECT_ID` differing from `CI_MERGE_REQUEST_PROJECT_ID`, the run link is `CI_PIPELINE_URL`. Without `AS_PR_ID` the MR id comes from `glab mr list` (the source and the target branch, every state, the open one first). The target branch of `--local` comes from the MR on GitLab (`glab mr view <branch> -F json` → `target_branch`), from the PR on GitHub (`gh pr view`) — by the provider, not by which CLI is on the machine.

One variable is set by the entry point itself, not by hand: `AS_ENV_FROM_FILES` (which variable names came from the project's files). The secret store and the `--local` logins are not copied here: their tables are under [Secrets](#secrets). Where this reference and the header block of the script differ, the code decides.

**The steps.** The log and the error messages of the script refer to the steps by short step identifiers ([Troubleshooting](troubleshooting.md#glossary) lists the step identifiers seen in the CI log); the diagram below carries them too. What each step does:

| step | what it does |
|---|---|
| workspace | taking over the pipeline's checkout (source branch, full history) |
| installation | **the pipeline does it**, the script only checks |
| PR target filter | the PR of the external review of a spec / plan (source `<the cycle branch>--review-<phase>`, target exactly the cycle branch) → one line and `exit 0`, before resolving the cycle and checking the token and the agent — without an agent, a check, a comment and a notification; it does not read the `PR target branch` field |
| preconditions | before the expensive step — **first** the format marker of `conventions.md` (`main-ahead-check.py --format-only`; an old or missing marker is `exit 2`, with the to-do: `/as-project-setup update` on the developer's machine, commit, push onto the PR branch), then the env vars (their **names**, never their values), the push probe, the list of static checks · the preflight of the plugin instances (`plugin-run.py --preflight`: the `check` of every enabled `command` instance bound to an anchor that runs in the CI — the three validation anchors, `implement_check`, `before_merge` and `after_merge`; a missing secret is named with the to-do; `mcp` / `agent` instances are skipped here, they cannot be checked without a model) · the trial deploy hook: filled in / skeleton (a skeleton next to a `ready` trial deploy is `exit 2`) · a field of `## Review and merge` that is not decided yet (`undecided`): the CI does not make up a value instead (no silent `no`), it stops — with the name of the field, a recommendation and the command to fill it in (`/as-project-setup review-and-merge`) |
| idempotency | if the green check is already out on the head SHA, the round is done and waits for the merge (`exit 0`); it does not restart on a commit of the CI's own that has already failed |
| the `before_merge` anchor | the start of the PR round: after the idempotency check, before bringing in the main branch, once, without a model (`plugin-run.py --point before_merge --no-model`); on a stop the round closes on the failure branch (`after_merge` on the stop branch, a red check); it does not run under `--dry-run` |
| bringing in the main branch | merging it into the cycle branch (`git merge`, not rebase: a rebase would need a force push), the merge commit with `[skip ci]`; a conflict → `exit 2` |
| version bump | `version-bump.py` runs **before** the validation, so that the round measures what lands; in a support-code cycle there is no bump (`VERSION_STEP=NONE`, one log line), `VERSION_PATHS` is only the trace |
| validation | the decision to skip, otherwise `ci-run-skill.sh as-validate --folder pr-validate` with a timeout and the write-scope gate; after a fix, the gate of the generated documentation · for a cycle that affects the deployment the full round runs a trial deploy with the project hook (`AS_CI_RUN=1`), regardless of the plan's trial decision |
| evidence | commit + push to the source branch with `[skip ci]`; if the head commit to be pushed does not carry it (an agent committed around the framework's commit script), an empty `[skip ci]` commit is put on top before the push |
| status check | the green check on the fresh head SHA |
| closing the roadmap | the roadmap row gets `✅`, `cycle-status.md` is updated: commit + push to the source branch with `[skip ci]`, the green check goes out for the **new** head SHA too — the closing is part of the PR |
| the end of the round | the `after_merge` anchor (the close of the PR round, below), then `exit 0` with the green check — **no merge**: a human merges the PR at the provider, mergeability is stated by the branch policy |
| failure branch | any stop: restoring the bump → evidence → red check → PR comment with the way to continue → the `after_merge` anchor → `exit 1` or `2` |
| identifying the PR | `AS_PR_ID`, otherwise the pair of source and target branch |
| accepted duplication | the order of the steps is also written down in the `09b-merge` skill (see [Limits and measured facts](#limits-and-measured-facts)) |
| the place of the CI entry points | the `.ci/` folder in the project root |
| secrets | only from env vars (see [Secrets](#secrets)) |

```mermaid
flowchart TD
    classDef step  fill:#e0f2fe,stroke:#2563eb,color:#1e293b;
    classDef agent fill:#f3e8ff,stroke:#8b5cf6,color:#1e293b;
    classDef gate  fill:#fef3c7,stroke:#d97706,color:#1e293b;
    classDef fail  fill:#ffedd5,stroke:#ea580c,color:#7c2d12;
    classDef out   fill:#f1f5f9,stroke:#64748b,color:#1e293b;

    START(["PR opened or a new push to the PR branch"]):::out

    subgraph PREP ["<b>① SETUP</b>"]
        CE12["<b>CE1–CE2</b> · TAKING OVER the pipeline's checkout and<br/>the installed framework<br/><i>source branch · full history · .ci/ in place</i>"]:::step
        CEPRE["<b>CE-PRE</b> · preconditions<br/><i>the format and the bound fields of conventions.md · tokens and keys ·<br/>plugin instances · hook · push probe</i>"]:::gate
        CE9{"<b>CE9</b> · is there already a green<br/>check on this commit?"}:::gate
        CE12 --> CEPRE --> CE9
    end

    subgraph MRG ["<b>② BRINGING IN THE MAIN BRANCH</b>"]
        CE4["<b>CE4</b> · merge in<br/><i>git merge origin/main · [skip ci]</i>"]:::step
        G4{"merge conflict?"}:::gate
        CE4B["<b>CE4/b</b> · version bump<br/><i>version-bump.py — VERSION + sync command</i>"]:::step
        CE4 --> G4
        G4 -- "none" --> CE4B
    end

    subgraph VAL ["<b>③ VALIDATION</b>"]
        SK{"may be skipped?<br/><i>the green local full round<br/>refers to this same code</i>"}:::gate
        CE5["<b>CE5</b> · as-validate → pr-validate/<br/><i>with a fix loop, three fix attempts</i>"]:::agent
        G5{"green, and the<br/>write scope intact?"}:::gate
        SK -- "no" --> CE5 --> G5
    end

    subgraph CLS ["<b>④ CLOSING</b>"]
        CE6["<b>CE6</b> · evidence<br/>commit + push to the PR branch<br/><i>every CI commit [skip ci]</i>"]:::step
        CE7["<b>CE7</b> · CHECK written via the API<br/><i>ci-status.sh success</i>"]:::step
        CE7b["<b>CE7/b</b> · roadmap ✅<br/>commit + push + check on the new SHA"]:::step
        CE6 --> CE7 --> CE7b
    end

    FAIL["<b>CE-FAIL</b><br/>① restore the bump<br/>② evidence commit + push<br/>③ RED check · PR comment<br/>④ after_merge anchor (plugin instances)"]:::fail
    OK(["<b>exit 0</b><br/>the green check is out · merging the PR is up to a human"]):::out
    E12(["<b>exit 1</b> failure /<br/><b>exit 2</b> a human decision is needed"]):::out
    SKIP(["<b>exit 0</b><br/><i>the round has already run, the check is out</i>"]):::out

    START --> PREP
    CEPRE -- "missing" --> E2PRE(["<b>exit 2</b><br/>the agent does not start"]):::out
    CE9 -- "no" --> MRG
    CE9 -- "yes (re-run)" --> SKIP
    CE4B --> SK
    SK -- "yes: skipped.md" --> CLS
    G4 -- "there is" --> FAIL
    CE4B -. "failed sync → restored" .-> FAIL
    G5 -- "yes" --> CLS
    G5 -- "no: exhausted / not fixable" --> FAIL
    CE7b --> OK
    FAIL --> E12
```

**The four stages:** **① setup** — it does nothing, it only checks · **② bringing in the main branch** — the merge, then the version bump (before the validation — so the round measures what lands) · **③ validation** — the only agent step, with a fix loop, or the skip · **④ closing** — evidence, status check, closing the roadmap; merging the PR is up to a human.

**What the diagram states** — these are the points of misunderstanding:

- **the validation is the only agent step** — everything else is deterministic; the failure branch calls no agent either;
- **the failure branch always leaves a trace and runs the `after_merge` anchor** (with, for example, a notifier instance on it) — it does not just exit;
- **the status check goes out AFTER the evidence commit** — evidence first, then the verdict;
- **the CI does not merge** — the end of the round is the green check; a human merges the PR, the provider says whether it is mergeable;
- **the green check is `exit 0`** — every machine gate is green, there is no error, the PR waits for the merge;
- **every CI commit carries `[skip ci]`** (bringing in, the phase commit of the validating skill, the evidence, closing the roadmap) — GitHub looks at the message of the head commit of the PR, so the CI's own push does not start a new run without jobs; the loop is still broken by the idempotency. `[skip ci]` on the head commit skips **every** workflow of the repository, the project's own CI too;
- **the setup does not do, it checks** — cloning and installing belong to the pipeline.

#### Step by step

The overview above shows the four stages; the diagram below follows `main()` of the script, function by function — every check, every exit and every way into the failure branch. Dotted arrows lead into the failure branch; an exit that does not go through it (a setup error, a missing precondition) is drawn directly.

```mermaid
flowchart TD
    classDef step  fill:#e0f2fe,stroke:#2563eb,color:#1e293b;
    classDef agent fill:#f3e8ff,stroke:#8b5cf6,color:#1e293b;
    classDef gate  fill:#fef3c7,stroke:#d97706,color:#1e293b;
    classDef fail  fill:#ffedd5,stroke:#ea580c,color:#7c2d12;
    classDef out   fill:#f1f5f9,stroke:#64748b,color:#1e293b;

    ARGS["<b>arguments</b><br/><i>--cycle · --dry-run · --local · -h → exit 2</i>"]:::step
    SEC["<b>load_secrets</b><br/><i>env var → .alespec-secrets/ → .alespec-env/</i><br/>the old secrets/ layout → exit 2"]:::step
    CE1["<b>CE1</b> · ce1_workspace<br/><i>a git work tree with full history · AS_HEAD_REF or the current branch ·<br/>checkout of the remote source branch · AS_HEAD_SHA compared</i>"]:::step
    LG{"--local?"}:::gate
    LGUARD["<b>ce1_local_guard</b><br/><i>no uncommitted tracked change ·<br/>the local branch is not ahead of origin</i>"]:::gate
    CE2["<b>CE2</b> · ce2_install<br/><i>.ci/ci-run-skill.sh · .ci/ci-status.sh · the scripts folder ·<br/>the gate scripts · conventions.md</i>"]:::step
    BASE["<b>the target branch</b><br/><i>AS_BASE_REF → gh pr view under --local →<br/>origin/HEAD → main</i>"]:::step
    CYC["<b>resolve_cycle</b><br/><i>--cycle, or ci-run-skill.sh --resolve-cycle</i>"]:::step
    FORK["<b>detect_fork</b><br/><i>AS_PR_FROM_FORK → SYSTEM_PULLREQUEST_ISFORK →<br/>the GitHub event file</i>"]:::step
    subgraph PRE ["<b>CE-PRE</b> · ce_pre — every check runs, a failed one is marked ✗"]
        P1["① the format marker and the bound fields of conventions.md<br/><i>main-ahead-check.py --format-only</i>"]:::gate
        P2["② an undecided field (Review and merge)<br/>③ PR submission: yes"]:::gate
        P3["④ the provider and its token<br/><i>GH_TOKEN · on GitLab GITLAB_TOKEN · on Azure SYSTEM_ACCESSTOKEN + AS_PR_ID ·<br/>under --local gh auth token / glab auth status</i>"]:::gate
        P4["⑤ the key of the agent<br/><i>ANTHROPIC_API_KEY · CURSOR_API_KEY · GEMINI_API_KEY or the token file ·<br/>under --local claude auth status / agy models</i>"]:::gate
        P5["⑥ the static checks list<br/>⑦ the preflight of the plugin instances<br/><i>plugin-run.py --preflight — the check of the command instances</i>"]:::gate
        P6["⑧ the trial deploy hook <i>(run-tests.py --deploy-state)</i><br/>⑨ the push probe <i>(git push --dry-run; not on a fork)</i>"]:::gate
        P1 --> P2 --> P3 --> P4 --> P5 --> P6
    end
    PREOK{"every precondition<br/>present?"}:::gate
    DRY{"--dry-run?"}:::gate
    PLAN(["the plan and the skip condition<br/><b>exit 0</b>"]):::out
    CE9{"<b>CE9</b> · ce9_state<br/><i>ci-status.sh --query on the head SHA</i>"}:::gate
    CE4["<b>CE4</b> · ce4_merge_base<br/><i>git merge of the target branch with [skip ci] · a roadmap conflict →<br/>roadmap-merge.py · another conflict → pr-round.py describe</i>"]:::step
    CE4B["<b>CE4/b</b> · ce4b_version_bump<br/><i>version-bump.py</i>"]:::step
    subgraph VAL ["<b>CE5</b> · ce5_validate"]
        SKIP{"skip_decision<br/><i>pr-round.py skip</i>"}:::gate
        SNAP["write-scope-check.py --snapshot"]:::step
        RUN["<b>ci-run-skill.sh as-validate --folder pr-validate</b><br/><i>under timeout AS_VALIDATE_TIMEOUT · --no-fix on a fork</i>"]:::agent
        VERD{"pr-round.py verdict<br/>green?"}:::gate
        SCOPE{"write-scope-check.py --compare<br/>inside the scope?"}:::gate
        DOCS{"ce5_docs_gate<br/><i>after a fix: ds22-gate-check.py</i>"}:::gate
        SKIP -- "no" --> SNAP --> RUN --> VERD
        VERD -- "yes" --> SCOPE
        SCOPE -- "yes" --> DOCS
    end
    CE6["<b>CE6</b> · secrets-check.py · cycle-status.py --write ·<br/>push_evidence <i>(commit + push to the source branch; an empty [skip ci] commit on a head without [skip ci])</i>"]:::step
    PUSHED{"pushed?"}:::gate
    MOVED{"has the source branch<br/>moved on meanwhile?"}:::gate
    NOTE["after a fix: pr_comment"]:::step
    CE7["<b>CE7</b> · ci-status.sh success --sha HEAD"]:::step
    CE7B["<b>CE7/b</b> · ce7b_close_roadmap<br/><i>roadmap-close.py · commit + push · ci-status.sh success ·<br/>after_merge: plugin-run.py --no-model</i>"]:::step
    FAIL["<b>CE-FAIL</b> · ce_fail<br/>version-bump.py --restore · the evidence pushed ·<br/>ci-status.sh failure · pr_comment · after_merge --stopped"]:::fail
    TERM["<b>on_term</b><br/><i>TERM or INT during the run</i>"]:::fail
    E0(["<b>exit 0</b> · ce_done<br/>the green check is out · merging the PR is up to a human"]):::out
    E1(["<b>exit 1</b>"]):::out
    E2(["<b>exit 2</b>"]):::out
    EF(["<b>exit 1 or 2</b>"]):::out

    ARGS --> SEC --> CE1 --> LG
    LG -- "yes" --> LGUARD --> CE2
    LG -- "no" --> CE2
    CE2 --> BASE --> CYC --> FORK --> PRE --> PREOK
    CE1 -- "error" --> E2
    CE2 -- "missing" --> E2
    CYC -- "not resolvable" --> E2
    PREOK -- "no" --> E2
    PREOK -- "yes" --> DRY
    DRY -- "yes" --> PLAN
    DRY -- "no" --> CE9
    CE9 -- "success" --> E0
    CE9 -- "failure on a commit of the CI" --> E1
    CE9 -- "none or pending" --> CE4 --> CE4B --> SKIP
    SKIP -- "yes: skipped.md" --> CE6
    DOCS -- "green or not needed" --> CE6
    CE6 --> PUSHED
    PUSHED -- "yes" --> NOTE --> CE7 --> CE7B --> E0
    PUSHED -- "no" --> MOVED
    MOVED -- "yes" --> E1
    CE4 -. "conflict" .-> FAIL
    CE4B -. "failed sync" .-> FAIL
    SKIP -. "cannot be measured" .-> FAIL
    VERD -. "exhausted · not fixable · timeout" .-> FAIL
    SCOPE -. "outside the scope" .-> FAIL
    DOCS -. "red" .-> FAIL
    CE6 -. "a tracked secret" .-> FAIL
    MOVED -. "no" .-> FAIL
    CE7 -. "not written" .-> FAIL
    TERM -.-> FAIL
    FAIL --> EF
```


**Three details that fit into one box on the diagram above but deserve their own explanation:**

**The validation may be skipped when the local validation refers to the very same code.** The skip is allowed by the `Skip PR validation if unchanged: yes` field of `conventions.md`, and the decision is made by `pr-round.py skip`. For a cycle that affects the deployment only if the trial deploy of the local round really ran — so with the plan's `no` trial decision the PR round cannot be skipped, and runs with the trial. Three conditions must hold together: the last closed round of `test-report/validate/` is a **green full round** and ran on a clean working tree; the commit of that round **contains the current tip of the main branch**; and there has been **no code change** since the round (a change in `specs/`, `docs-generated/` or the files of the framework — the installed framework files, `conventions.md` — does not count as a code change; so a reinstallation does not break the skip). If the `results.json` of the round also carries the fingerprint of the code (a round that turned green after the fixing loop ran on uncommitted fixes), whether the code of the head of the PR matches the validated one decides instead of the clean working tree and the code change. If the difference is only an untracked file left out of the commit (it was in the validated code — typically a product of a test run), the output says so, with the action: a commit, if it is part of the code, or a `.gitignore` line and its commit; without a fix the validation runs. If all hold, the script starts no agent but writes the evidence into `test-report/pr-validate/skipped.md` — which local round it relies on, on which commit — and the merge gate reads that local round. If any condition fails (another commit, a main branch that moved ahead, a `dirty` run, a failed round), the full validation runs. `--dry-run` prints what the skip condition is *right now*.

**The fix loop on the CI.** The validation step runs the same loop as on the developer's machine: after a failed round the fixer agent works from the work list of the round, and a fast round and then a full confirming round follow the fix. The stopping rule: **three fix attempts on one shared counter**. The counter is shared because the steps depend on each other in sequence — a test fix triggers a new review, a review fix re-runs the tests — so counting them separately would make no sense. When the three attempts run out, the script stops with `exit 1`. If the failure **cannot be fixed** (seven closed cases: a merge conflict when bringing in; an error in the run table or the environment; the fix would weaken the tested contract or write outside its permitted scope; the error is in the plan or the spec; the fixer agent left a question; the same error returns after two fixes; the failure does not belong to this cycle), the loop does not even begin to fix: `exit 2`, and the failure description names the case. **The classification runs before the exhaustion:** an open `Must fix` that is a content error (the `[spec-conflict: DoD-NN]` marking of the review, the fixer's escalation) goes to the route of the drift even after the three attempts are used up — the escalation and the question of the fixer come to the orchestrator, and the classification decides. **A content error of the plan or the spec in the PR round:** in the CI there is nobody to approve a drift, so the validation writes the drift proposal (`spec-drift-NN.md` / `plan-drift-NN.md`, `awaiting approval`, `Created by: pr-validate`), without incorporation, and stops for a human decision (`exit 2`, the failure description points at the proposal — `pr-round.py verdict` does not classify this as `EXHAUSTED` even if the three attempts are used up); after the approval the local `/as-validate` carries it through, and the PR round runs again. A mechanical error (a run cell, a typo) is fixed by the CI itself as well.

**The tool allowlist of the CI agent.** In CI nobody approves shell commands, and in an untrusted checkout the project `.claude/settings.json` is ignored — so the allowlist lives **in the command** that `ci-run-skill.sh` builds for `claude-code`: file tools, `python3 …` (the scripts of the framework and the tests), and only the **local** git operations (`status`, `diff`, `log`, `show`, `add`, `commit`, `rev-parse`, `ls-files`). The push and the status check belong to the pipeline, the merge to a human — none of them to the agent. The test commands of the project that are not `python3` (e.g. `npm test`) are added with the `AS_CI_ALLOWED_TOOLS` environment variable, comma-separated: `Bash(npm test*),Bash(npx playwright*)`. A closed, disposable runner is still the recommendation.

**The end of the round is the green check — there is no merge.** After closing the roadmap the script closes with one line and `exit 0`: every machine gate is green, the check is out, a human merges the PR at the provider; a re-run building on this check is `exit 0` the same way. On the centralized path **the way** of the merge is chosen by a human on the PR (the merge button of the provider); the `Merge type` field of `conventions.md` belongs to the PR-less end of the cycle and to `/as-merge` (the PR path without a central CI) — the precondition probe of the CI still measures it, because the field is part of the project convention. If the PR is merged by hand during the round, the green of the round does not change, and the `antigravity` sample resolves the cycle before the round (on a merged PR `--resolve-cycle` also works from the branch name), so the evidence artifact is uploaded too.

**The model and effort of the main agent — on every CI branch.** The installer burns them into `.ci/ci-run-skill.sh` from the `<platform>.ci_agent` entry (`model` + `effort`) of `prompts/models.json`, and the command of the agent gets them: `claude-code` → `--model <m> --effort <e>`, `copilot` → `--model <m> --reasoning-effort <e>`, `cursor` → `--model '<m>[effort=<e>]'`, `antigravity` → `--model <m>` (the thinking level is part of the identifier, for example `gemini-4-hydrogen-medium`). The value is the CLI's own identifier, not the tier of the subagents; `@inherit` = no switch, the CLI default runs. With an invalid effort the installation stops with the name of the field. The "· model: …" line of the run log (and `--selftest` too) prints what runs; after a change a reinstall is needed. The defaults and their reasons: [Model selection](model-selection.md).

**The permissions of the `antigravity` branch (the `agy` CLI).** `agy` has no permission switch, and it does not read project-level permissions from the repository — so before the run `ci-run-skill.sh` merges the framework's rule list into the runner's **user** `~/.gemini/antigravity-cli/settings.json` (the existing keys and rules stay). The list (`--ci-agent-permissions rules`, the default): the framework's scripts, **enumerated at run time**, each in two forms (`command(python3 .agents/scripts/<script>.py)` and the same with `python` — a bare `python3` is not on the list, because it would allow arbitrary code); the local `git` subcommands (`status`, `diff`, `log`, `branch`, `show`, `show-ref`, `grep`, `rev-parse`, `ls-files`, `add`, `commit`, and with a narrow prefix `checkout --` and `rm --cached`); `cd`; the reading helper commands (`ls`, `cat`, `grep`, `find`, `test`, `echo`, `date`, `head`, `tail`, `wc`, `mkdir`); and `write_file(<the root of the checkout>)`. The project's own commands come from the **`AS_CI_ALLOWED_COMMANDS`** environment variable — the pair of `AS_CI_ALLOWED_TOOLS` of the `claude-code` branch —, as comma-separated `agy` rules: `command(python -m pytest),command(npm test)`. Matching is a word-wise prefix, without wildcards; in a compound command (`&&`, `||`, `|`) every part needs a rule, and a prefix rule does not allow redirection into a file — that is why the framework's agents write with the file tool. (`command(*)` allows every command, redirection into a file too, even outside the checkout — it is the equivalent of the `skip` mode, not a narrowing.) `agy` skips a step denied for lack of permission silently, with `exit 0`; the CI branch sees it in the `denied_actions` array of the closing `result` event, and stops (see [Limits and measured facts](#limits-and-measured-facts)). **The `skip` mode** (`--ci-agent-permissions skip`) approves every tool call with `--dangerously-skip-permissions`: only on a disposable, isolated runner with a narrow set of secrets — an instruction hidden in the content of a PR could run anything. **The recommendation (measured, same place):** on a disposable runner (e.g. a GitHub-hosted runner) the `skip` mode — the full round went through that way; `rules` (the installer's default) is a strict mode in which a shell form of the model outside the list (command substitution, redirection into a file) stops the round with `exit 2` — worth it where the runner is not disposable and a stop is an acceptable price.

**The write-scope gate.** The fixer agent runs with broad permissions, so after every validation the script checks what it wrote (`write-scope-check.py`, a snapshot comparison — not an absolute allowlist, because the installation itself modifies files). **Forbidden:** `spec.md`, `plan.md`, `tasks.md`, the folder of another round or another cycle, `conventions.md`, `test-conventions.md`, `.ci/`, the pipeline file and `VERSION`. On a violation the commits of the validation are taken back, the failure description names the files, and the script stops with `exit 2`. Without this the tests would go green on code that **never reaches main** — and nobody would notice, because there is no human in the loop. The fixer agent **may write tests but not weaken them**: the contract guard (`contract-guard.py`) stops a suspicious change, and the review of the tests (`as-test-reviewer`, full flow only) is run by the skill after the green full round of the validation.

**After a fix.** If a fix happened in the round, the script puts up a **PR comment** for the host of the cycle (the author of the PR) even on a green close: how many fix attempts it took, what was fixed, whether a test was modified, and where the evidence is. A green run without a fix gets no separate comment. The fix commit is on the PR branch while the local branch is behind, so **the developer runs `git pull` locally first**, before continuing. If the fix also touched the generated documentation (or an earlier `ds22` failure description is still open), `ds22-gate-check.py` runs before the check; on a failure a description addressed to phase `08` is written, and `exit 2`.

**The anchors that run in the CI.** Of the phases' anchors these run in the central CI: the three validation anchors (`before_validate`, `validate_scan`, `after_validate`, in the PR round's validation), `implement_check` (in the fixer agents' self-check), `before_create_pr` and `after_create_pr` (when the CI runs `as-create-pr`), `before_merge` (at the start of the round, see the table) and `after_merge` (the close of the round, below). The other anchors run on the developer's machine ([Plugins — the anchor reference](plugins.md#point-reference)). So that a missing secret does not surface in the middle of an expensive agent run, the CI checks in advance: the preflight of `ci-run-review-merge.sh` (`plugin-run.py --preflight`) checks the instances of the validation anchors, `implement_check`, `before_merge` and `after_merge`, and `ci-run-skill.sh as-create-pr` checks the instances of `before_create_pr` and `after_create_pr` before starting the agent — a missing secret gives `exit 2`, without an agent. **A model instance:** on the validation anchors the `mcp` and `agent` instances run in the CI too, but with `skip_in_ci: true` in `plugin_settings` the runner writes `SKIPPED` in a CI run (`CI=true` or `AS_CI_RUN=1`; a `--local` run is not one) without a model call — for example a review against a company knowledge base that works through the developer's personal MCP login, so it runs only in the local validation ([Plugins — the anchors in the central CI](plugins.md#ci-after-merge)). **The `jira` transition instance** (`transition_map`) makes no transition on `before_validate` in the CI (`SKIPPED`): the PR round reruns the validation anchors, and an issue already in `In Human Review` must not move back; `after_create_pr` does move the issues when the CI opens the PR. The preflight still checks the secrets of the instance bound to `before_validate`, so with central CI its token always belongs in the secret store ([Plugins — `jira`](plugins.md#jira)).

**Closing the round: the `after_merge` anchor.** At the end of the PR round — on the green branch after the check and the roadmap close, and on the failure branch too — the shell runs the plugin instances of the `after_merge` anchor **once** (`plugin-run.py --point after_merge --no-model`, with `--stopped` on the stop branch). In the central CI this anchor is **the close of the PR round, without a merge**: the merge is done by a human after the green check. There is no model here, so `mcp` / `agent` instances are `SKIPPED` ("no model in this context"); a notification belongs to a `webhook` or `command` instance. A failure at this anchor is only a warning line, it does not change the outcome of the round. A merge-bound instance (for example a `jira` instance that moves the issue to "Done") must be set up with `skip_in_ci`. The anchor does not run under `--dry-run`, on a repeated run when the check is already out (the round is already closed), nor when the source branch has moved on meanwhile (the new run closes it). Details: [Plugins — `after_merge` in CI](plugins.md#ci-after-merge).

**Idempotent and re-runnable.** If the green check is already out for the current head SHA, the script skips the steps from bringing in the main branch to the status check and closes with `exit 0` (the PR waits for the merge). If the main branch is already merged in, bringing it in is an empty pass. If bringing it in **brought a new commit**, however, the validation **must re-run**, unless the skip conditions hold — a new merged state needs new evidence. On a commit of the CI's own that has already failed, the round does not restart (`exit 1`, a new push is needed): this breaks the pipeline-level infinite loop.

**What it does NOT do:** it does not clone or install, does not resolve merge conflicts, does not decide in place of the policy, does not open PRs, does not deploy or test after the merge, does not fix the generated documentation (a human drives it, with phase `08`), **does not merge** (after the green check a human merges the PR), and **on a PR opened from a fork it does not fix or push.**

**A PR opened from a fork.** If the PR comes from another repository (a fork), the validation runs with **"may fix: no"**: the round goes as far as the diagnosis (review and tests), and on a failure no fix starts — the failure description is written instead (`exit 1`). There is no push and no PR comment (there is no merge on any PR). The fork state comes from the `AS_PR_FROM_FORK` env var, and without it is derived from the runner's environment (the GitHub event file, Azure `SYSTEM_PULLREQUEST_ISFORK`).

### How `ci-run-skill.sh` works inside

**The adapter of one skill.** `ci-run-review-merge.sh` calls it for the validation of the PR round (`as-validate`) and for the cycle resolution; the pipeline calls it directly for `--selftest` (the CI check of the installation) and `--resolve-cycle` (the evidence artifact of the sample pipeline — BEFORE the PR round, because the PR may be merged by hand during the round; on a merged PR the cycle comes from the branch name). It builds the command of the agent wired in at installation, runs the skill without a human, and takes the verdict **from the deterministic gates** — the exit code of the agent is not a verdict.

```
.ci/ci-run-skill.sh <skill> [<cycle-path>] [--folder <folder>] [--no-fix]
.ci/ci-run-skill.sh --resolve-cycle | --agent | --scripts-dir | --selftest

  exit 0 = green   (the gates of the skill are green)
  exit 1 = failure (a gate failed; for the validation: the fix attempts ran out)
  exit 2 = a human decision is needed, or a usage error (an open question of the
           skill, a step skipped for lack of permission, a cycle that cannot be
           resolved, a missing gate script)
```

#### Parameters and environment variables

**Switches and modes.**

| switch | what it does | default | example |
|---|---|---|---|
| `<skill>` | the skill to run: `as-validate` (by the type of the cycle `as-validate` or `as-validate-quick-flow`), `as-create-pr`; it accepts no other skill (for example `as-merge`) — `exit 2` before the cycle resolution and the agent: the CI does not merge | — | `as-validate` |
| `<cycle-path>` | the folder of the cycle | resolved from the diff of the PR | `specs/cycle-07-login` |
| `--folder <folder>` | the round folder of the validation (only with `as-validate`) — goes into the call as `round-folder:` in the prompt language of the installed skill | `validate` | `--folder pr-validate` |
| `--no-fix` | the validation may not fix (a PR from a fork; only with `as-validate`) — goes into the call as `may-fix: no` | off | `--no-fix` |
| `--resolve-cycle` | prints the cycle resolved from the diff of the PR: `origin/<target>...HEAD` has to touch exactly one `specs/cycle-*/` folder, and a `cycle-NN` in the branch name has to match it; if the diff is empty and `HEAD` is an ancestor of the target branch (the PR was merged), from the `cycle-NN` number of the branch name (exactly one folder with this number under `specs/`), with an informational line on stderr; the real "no cycle" case lists the possible causes | — | exit `0` / `2` |
| `--agent` | prints the name of the agent wired in | — | `claude-code` |
| `--scripts-dir` | prints the folder of the gate scripts (that of the agent's own platform first) | — | `.claude/scripts` |
| `--selftest` | the check of the CI branch: the agent wired in, its burned-in model and effort, its command and executable, the scripts folder and the gate scripts, and per agent the key (`cursor`), the version, the authentication, the permission mode and the writable `~/.gemini` (`antigravity`), the installed skills (`copilot`) | — | exit `0` / `2` |
| `-h`, `--help` | prints the usage | — | exit `2` |

**Environment variables** (a variable shared with `ci-run-review-merge.sh` — `AS_PROJECT_ROOT`, `AS_SCRIPTS_DIR`, `AS_CONVENTIONS`, `AS_PYTHON`, `AS_CI_GIT_NAME`, `AS_CI_GIT_EMAIL` — means the same as in [its table](#parameters-and-environment-variables)):

| variable | what it is for | required | default | where it comes from (GitHub · Azure · `--local`) |
|---|---|---|---|---|
| `AS_BASE_REF` | the target branch of the PR — the base of the cycle resolution | no | `origin/HEAD` | the job · the job · passed on by `ci-run-review-merge.sh` |
| `AS_HEAD_REF` | the source branch — only a cross-check of the resolved cycle against the `cycle-NN` of the branch name | no | the current branch | the job · the job · the current branch |
| `AS_CI_ALLOWED_TOOLS` | the project's test commands on the allowlist of `claude-code`, comma-separated (`Bash(npm test*)`) | no | — | the `env:` block of the job |
| `AS_CI_ALLOWED_COMMANDS` | the project's commands on the rule list of `antigravity` in `rules` mode, comma-separated `agy` rules (`command(npm test)`) | no | — | the `env:` block of the job |
| `ANTHROPIC_API_KEY` / `CLAUDE_CODE_OAUTH_TOKEN` · `CURSOR_API_KEY` · `GEMINI_API_KEY` | the key of the agent — read by the agent CLI (`GEMINI_API_KEY` also gets `modelProvider: gemini` into the runner's `settings.json`) | for the agent wired in | `antigravity`: the token file as a fallback | CI secrets · secret variables · the machine's login (see [Secrets](#secrets)) |
| `AS_PROJECT_ROOT` · `AS_SCRIPTS_DIR` · `AS_CONVENTIONS` · `AS_PYTHON` · `AS_CI_GIT_NAME` · `AS_CI_GIT_EMAIL` | the shared overrides | no | as in the table of `ci-run-review-merge.sh` | — |

The script sets `AS_CI_RUN=1` for the run of the agent itself (the scripts called by the skill know from it that the run is a CI run: the question = stop, and the message of the phase commit gets `[skip ci]`), and for `antigravity` `AGY_CLI_DISABLE_AUTO_UPDATE=true`; neither is set by hand. The agent itself, its model and its permission mode are not variables: the installer wires them in (`--ci-agent`, `--ci-agent-permissions`); the `CI agent command` field of `conventions.md` overrides only the command template.

#### Step by step

```mermaid
flowchart TD
    classDef step  fill:#e0f2fe,stroke:#2563eb,color:#1e293b;
    classDef agent fill:#f3e8ff,stroke:#8b5cf6,color:#1e293b;
    classDef gate  fill:#fef3c7,stroke:#d97706,color:#1e293b;
    classDef fail  fill:#ffedd5,stroke:#ea580c,color:#7c2d12;
    classDef out   fill:#f1f5f9,stroke:#64748b,color:#1e293b;

    MODE{"<b>main</b> · the first argument"}:::gate
    ST["<b>selftest</b><br/><i>agent · command · executable · scripts folder ·<br/>gate scripts · the agent's own checks</i>"]:::step
    RC["<b>resolve_cycle</b><br/><i>AS_BASE_REF → origin/HEAD · git diff BASE...HEAD ·<br/>exactly one specs/cycle-*/ · cross-check with AS_HEAD_REF ·<br/>an empty diff + a merged PR → the cycle-NN of the branch name</i>"]:::step
    INFO["<b>--agent · --scripts-dir</b><br/><i>prints the value</i>"]:::step
    PARSE["<b>the arguments of the skill</b><br/><i>cycle path · --folder · --no-fix ·<br/>the skill name: as-validate · as-validate-quick-flow · as-create-pr</i>"]:::step
    CYC{"cycle path given?"}:::gate
    CYCR["<b>resolve_cycle</b> from the diff of the PR<br/><i>on a merged PR from the branch name</i>"]:::step
    SKILL["<b>the skill</b><br/><i>as-validate → plan.md: as-validate · spec-plan.md: as-validate-quick-flow ·<br/>validate_params: round-folder, may-fix: no</i>"]:::step
    AG["<b>ci_agent · agent_command_for</b><br/><i>the agent wired in at installation · the CI agent command override ·<br/>the model + effort (models.json ci_agent) · claude-code: the allowlist + AS_CI_ALLOWED_TOOLS</i>"]:::step
    AGY{"antigravity?"}:::gate
    PREP["<b>agy_prepare</b><br/><i>version ≥ 1.2.11 · authentication · rules mode:<br/>the rule list + AS_CI_ALLOWED_COMMANDS into settings.json</i>"]:::step
    ID["<b>the git identity</b><br/><i>AS_CI_GIT_NAME · AS_CI_GIT_EMAIL, if the runner has none</i>"]:::step
    QS["<b>questions_snapshot</b><br/><i>the *-questions.md files before the run</i>"]:::step
    RUN["<b>the run of the agent</b><br/><i>AS_CI_RUN=1 · its exit code is NOT a verdict</i>"]:::agent
    EV{"<b>agy_evaluate</b><br/><i>the closing result event:<br/>denied_actions · missing result</i>"}:::gate
    subgraph G ["<b>run_gates</b>"]
        G0{"scripts folder found?"}:::gate
        G1{"an open or new question<br/>in *-questions.md?"}:::gate
        G2{"which skill?"}:::gate
        GV["<b>as-validate</b><br/><i>pr-round.py verdict (1 → exit 1, else → exit 2) ·<br/>validate-gate-check.py --folder --require-review</i>"]:::gate
        GP["<b>as-create-pr</b><br/><i>by the provider: gh pr view / glab mr view</i>"]:::gate
        G0 -- "yes" --> G1
        G1 -- "no" --> G2
        G2 --> GV
        G2 --> GP
    end
    E0(["<b>exit 0</b>"]):::out
    E1(["<b>exit 1</b>"]):::out
    E2(["<b>exit 2</b>"]):::out
    EOUT(["the value printed<br/><b>exit 0</b>, or <b>exit 2</b>"]):::out

    MODE -- "--selftest" --> ST --> EOUT
    MODE -- "--resolve-cycle" --> RC --> EOUT
    MODE -- "--agent · --scripts-dir" --> INFO --> EOUT
    MODE -- "-h · nothing" --> E2
    MODE -- "a skill" --> PARSE --> CYC
    PARSE -- "unknown switch" --> E2
    PARSE -- "unknown skill (as-merge too)" --> E2
    CYC -- "yes" --> SKILL
    CYC -- "no" --> CYCR --> SKILL
    CYCR -- "zero or several cycles" --> E2
    SKILL -- "no plan · --folder outside validation" --> E2
    SKILL --> AG --> AGY
    AG -- "not wired in" --> E2
    AGY -- "yes" --> PREP --> ID
    PREP -- "too old · no authentication" --> E2
    AGY -- "no" --> ID
    ID --> QS --> RUN --> EV
    EV -- "skipped steps · no result" --> E2
    EV -- "evaluated" --> G0
    G0 -- "no" --> E2
    G1 -- "yes" --> E2
    GV -- "green" --> E0
    GV -- "failed" --> E1
    GV -- "a human decision" --> E2
    GP -- "the PR exists / not" --> E0
```

The diagram draws the gate of `as-create-pr` with one arrow: green → `exit 0`, a failed gate → `exit 1`, a missing `gh` / `glab` → `exit 2`. Before the agent of `as-create-pr` the script also runs the `check` of the `command` instances of the `before_create_pr` and `after_create_pr` anchors (`plugin-run.py --preflight --points before_create_pr,after_create_pr`); a missing secret gives `exit 2`, and the agent does not even start. The script checks the skill name **before** the cycle resolution and the agent: the CI runs no merging skill, and an unknown name does not start a paid agent. For the agents other than `antigravity` the agent-evaluation step is skipped (the arrow goes straight to the gates). Whether the PR exists is decided with the CLI of the provider — recognized the same way as by the other two entry points (`AS_PROVIDER` → the wired `CI_PROVIDER` → the runner): `glab mr view` on GitLab, `gh pr view` on GitHub; if the provider cannot be told, first `gh`, then `glab`.

### How `ci-status.sh` works inside

**The machine status check.** It writes the one status check of the round, `alespec/review-and-test-runner`, onto a commit through the provider's API, or reads it back. `ci-run-review-merge.sh` calls it for idempotency (`--query`), for the green check and in the failure branch; the pipeline's `always()` branch calls it if the main script died. It is a separate script because it has to survive the death of the main script.

```
.ci/ci-status.sh <success|failure|pending> [--url <run-url>] [--sha <sha>]
                 [--description <text>] [--only-if-missing]
.ci/ci-status.sh --query [--sha <sha>]

  exit 0 = the status is out (or, with --only-if-missing, it was already out);
           --query: the state printed (success · failure · pending · none)
  exit 1 = the API of the provider returned an error
  exit 2 = a usage or configuration error (a missing token, an unknown provider)
```

#### Parameters and environment variables

**Switches.**

| switch | what it does | default | example |
|---|---|---|---|
| `success` · `failure` · `pending` | the state to write | — | `success` |
| `--query` | prints the current state on the commit instead of writing | — | `--query --sha <sha>` |
| `--sha <sha>` | the commit | the **remote** tip of `AS_HEAD_REF` (`git ls-remote`), then the local `HEAD` | `--sha "$(git rev-parse HEAD)"` |
| `--url <run-url>` | the link of the status | the run of the job (GitHub: `GITHUB_SERVER_URL`, `GITHUB_REPOSITORY`, `GITHUB_RUN_ID` · Azure: `SYSTEM_COLLECTIONURI`, `SYSTEM_TEAMPROJECT`, `BUILD_BUILDID`) | — |
| `--description <text>` | the text of the status | by the state, in the project language | `--description "the job died"` |
| `--only-if-missing` | does not write if a `success` or `failure` is already out on the commit — the `always()` branch does not paint a green round red | off | `failure --only-if-missing` |
| `-h`, `--help` | prints the usage | — | exit `2` |

**Environment variables** (the shared overrides — `AS_PROJECT_ROOT`, `AS_SCRIPTS_DIR`, `AS_PYTHON` — and `AS_PROVIDER`, `AS_PR_ID`, `AS_HEAD_REF` mean the same as in the [table of `ci-run-review-merge.sh`](#parameters-and-environment-variables)):

| variable | what it is for | required | default | where it comes from (GitHub · Azure · `--local`) |
|---|---|---|---|---|
| `AS_PROVIDER` | `github` / `gitlab` / `azure` | no | the wired `CI_PROVIDER`, `TF_BUILD` → azure, `GITHUB_ACTIONS` → github, `GITLAB_CI` → gitlab, else `gh` + token → github | the runner · the runner · the wired `CI_PROVIDER` or `gh` |
| `AS_HEAD_REF` | the source branch — its remote tip is the default commit | no | without it the local `HEAD` | the job · the job · set by `ci-run-review-merge.sh` |
| `AS_PR_ID` | the PR — the Azure PR Status API addresses it | **on Azure** | — | — · `System.PullRequest.PullRequestId` · — |
| `GH_TOKEN` / `GITHUB_TOKEN` | the Commit Status API (`statuses: write`) | on GitHub | — | `secrets.GITHUB_TOKEN` · — · `gh auth token` |
| `GITLAB_TOKEN` | the GitLab Commit Status API (through `glab api`; a project token: `api`, `write_repository`) | on GitLab | — | — · — · the local `glab` login (`glab auth status`) |
| `SYSTEM_ACCESSTOKEN` | the Azure PR Status API | on Azure | — | — · `$(System.AccessToken)` · — |
| `AS_PROJECT_ROOT` · `AS_SCRIPTS_DIR` · `AS_PYTHON` | the shared overrides (the texts in the project language come from the scripts folder) | no | as in the table of `ci-run-review-merge.sh` | — |

On GitLab the check goes through `glab api` (`projects/:id/statuses/<sha>`, `:id` from the repository of the working directory): `failure` is `failed` there, and the query reads `failed` and `canceled` as `failure`, `running` as `pending`. It also reads the runner's own variables: `GITHUB_ACTIONS`, `TF_BUILD`, `GITLAB_CI` (the provider), the variables of the run link, and on Azure `SYSTEM_COLLECTIONURI`, `SYSTEM_TEAMPROJECTID`, `BUILD_REPOSITORY_ID`. ⚠ **The Azure branch has not run against a real Azure DevOps organisation yet**: the call of the PR Status API is in place and keeps the contract, but it is 🚧 under development.

#### Step by step

```mermaid
flowchart TD
    classDef step  fill:#e0f2fe,stroke:#2563eb,color:#1e293b;
    classDef agent fill:#f3e8ff,stroke:#8b5cf6,color:#1e293b;
    classDef gate  fill:#fef3c7,stroke:#d97706,color:#1e293b;
    classDef fail  fill:#ffedd5,stroke:#ea580c,color:#7c2d12;
    classDef out   fill:#f1f5f9,stroke:#64748b,color:#1e293b;

    ARGS["<b>main</b> · the arguments<br/><i>success · failure · pending · --query · --sha ·<br/>--url · --description · --only-if-missing</i>"]:::step
    MODE{"a state or --query given?"}:::gate
    PROV["<b>detect_provider</b><br/><i>AS_PROVIDER → CI_PROVIDER → TF_BUILD → GITHUB_ACTIONS → GITLAB_CI → gh + token</i>"]:::step
    READY{"<b>gh_ready / gl_ready / az_ready</b><br/><i>GitHub: gh + GH_TOKEN · GitLab: glab + GITLAB_TOKEN or glab auth status ·<br/>Azure: SYSTEM_ACCESSTOKEN + AS_PR_ID + the variables of the run</i>"}:::gate
    SHA["<b>resolve_sha</b><br/><i>--sha → the remote tip of AS_HEAD_REF → HEAD</i>"]:::step
    Q{"--query?"}:::gate
    QRY["<b>gh_query / gl_query / az_query</b><br/><i>prints: success · failure · pending · none</i>"]:::step
    OIM{"--only-if-missing, and success<br/>or failure already out?"}:::gate
    DEF["<b>default_run_url</b> · the default description<br/><i>by the state, in the project language</i>"]:::step
    POST["<b>gh_post / gl_post / az_post</b><br/><i>context: alespec/review-and-test-runner</i>"]:::step
    E0(["<b>exit 0</b>"]):::out
    E1(["<b>exit 1</b><br/>an API error"]):::out
    E2(["<b>exit 2</b>"]):::out

    ARGS --> MODE
    ARGS -- "-h · unknown argument" --> E2
    MODE -- "no" --> E2
    MODE -- "yes" --> PROV --> READY
    PROV -- "not found" --> E2
    READY -- "no" --> E2
    READY -- "yes" --> SHA --> Q
    SHA -- "not resolvable" --> E2
    Q -- "yes" --> QRY --> E0
    QRY -- "error" --> E1
    Q -- "no" --> OIM
    OIM -- "yes: it is not overwritten" --> E0
    OIM -- "no" --> DEF --> POST --> E0
    POST -- "error" --> E1
```

### Who does what during setup

The most common misunderstanding is that the script clones and installs. **It does not.** The order is the other way round, and there are two measured reasons for it.

```mermaid
sequenceDiagram
    autonumber
    participant PR as PR / event
    participant PL as Pipeline<br/>(owned by the project)
    participant IN as install.sh<br/>(alespec clone)
    participant CI as .ci/ entry point<br/>(owned by the framework)
    participant SC as platform scripts<br/>(.claude/scripts, …)

    PR->>PL: push to the PR branch
    PL->>PL: project checkout<br/>(ref = head.ref · fetch-depth 0)
    PL->>IN: alespec clone (main)
    PL->>IN: install.sh --force<br/>--sdd-mode centralized --ci-agent …
    IN->>CI: writes .ci/<br/>(the agent WIRED IN)
    IN->>SC: writes out the gate scripts
    PL->>CI: bash .ci/ci-run-review-merge.sh
    Note over CI: the FRESH copy is already running
    CI->>SC: run-tests · plugin-run (the instances of validate_scan) · report-gate
    SC-->>CI: exit 0 / 1 / 2
    CI-->>PL: verdict
```

**1. Self-overwriting.** If the script ran the installer, that would **overwrite its own file** — the installer writes the target file in place, while bash keeps reading by byte offset, so after a file swapped underneath it, it can jump to the wrong place.

**2. Version drift in the orchestration.** The CI always installs the **fresh** framework, while the running script would be the frozen copy from the last install. In the new order the script and the framework come **from the same fresh clone**.

**3. The project's hook.** `.ci/` belongs to the framework, `.alespec-hooks/` to the project: the installer does not overwrite the hook. During setup the CI team checks that the trial deploy hook **also works from the runner** (it reaches the trial target, it gets its secrets as env vars) — the precondition check prints the state of the hook, and stops on a skeleton hook next to a trial target mode.

**The ownership boundary**, which the three lanes of the diagram show:

| what | whose | does the installer overwrite it? |
|---|---|---|
| **the pipeline file** (`.github/workflows/`, `azure-pipelines.yml`) | the **project's** — secrets, runner pool, organisational rules | **never** — the installer does not even create it, it only offers a template |
| **`.ci/`** (`ci-run-skill.sh`, `ci-run-review-merge.sh`, `ci-status.sh`) | the **framework's** (in the platform's file list, `alespec-install.json`) | **yes**, on every reinstall — **do not edit it**: on a locally modified entry point an installation without `--force` stops |
| **the platform scripts folder** (`.claude/scripts/`, …) | the framework's — the **skills** use these too, on the local route as well | yes |

`.ci/` lives in the **project root**, not under the agent folder, for two reasons: the pipeline file sits at a fixed place and cannot know a platform-dependent path; and its content is **agent-specific**, not platform-specific. The dot prefix says in the name that this is not project source but an installed tool — the project may freely gitignore it: ignored, the installer creates it; committed, the installer overwrites it.

> **The CI agent is decided at build time.** There is **no** `CI agent` field in `conventions.md` — the `--ci-agent` flag of the installer wires the command into the entry points in `.ci/`. The old, run-time solution parsed the markdown text: after a reformatted section the field came back **silently empty**, and the CI stopped at the most expensive point. What is decided at build time does not stay a field. `CI agent command` remains — as an **override** of the template of the `command` branch.

---

## What has to be set up at the provider

Four things, and the framework can do none of them for you — plus a recommendation on approvals.

**1. Branch policy on the STATUS NAME, not on the run.** This is the most important and the easiest to get wrong. The policy should require that the status named `alespec/review-and-test-runner` be green — **not** that "the workflow runs".

| | typically today | what is needed |
|---|---|---|
| **GitHub** | the workflow job itself is the check, on the triggering commit | branch protection on the **`alespec/review-and-test-runner` context name** (Commit Status API) |
| **GitLab** | the pipeline running through (*Pipelines must succeed*) | the commit status of the round (`alespec/review-and-test-runner`, through `glab api`) belongs to the pipeline of the commit — *Pipelines must succeed* requires it too |
| **Azure DevOps** | a *Build validation* policy | a **Status policy** (the status of an external service), with the `alespec` genre |

This is exactly the mechanism these were invented for: **the external system states the verdict, not the fact that the build ran.** The status name can be identical on both platforms, and that is what goes into the policy.

**Why the built-in check is not enough.** Because at the end of its own run the round **changes the very commit** it would get the check on — it commits the evidence back. On GitHub a push made with the built-in token **does not trigger a workflow** (this is the protection against infinite loops), so the new head commit would never receive a check and the PR would get stuck. On Azure the push would **restart** validation and the round would spin. This is why the job writes the check **explicitly, via API, onto the SHA it created itself**.

**2. A machine identity, without a licence.** The cycle end running on the CI should not commit and check in a developer's name — the auditability of the centralized route is precisely the point.

| | GitHub | Azure DevOps |
|---|---|---|
| **solution** | a **GitHub App** (e.g. `alespec`) | the **built-in Build Service identity** (`$(System.AccessToken)`) |
| appearance | `alespec[bot]` | `<Project> Build Service (<org>)` |
| **icon** | ✅ the App's uploaded logo | ❌ none |
| licence | consumes no seat | not a member, so consumes no licence |

The service principal / managed identity route was **deliberately rejected**: Azure DevOps adds these to the organisation with an access level, just like users — which at Basic level **may be a licence item**. The build service, however, is certainly free, because it is not a member but the project's own service identity. On Azure the `<Project> Build Service` principal needs **Contribute** (pushing the evidence) and **Contribute to pull requests** (the status check and the comments).

**3. Concurrency: ONE round at a time.** The concurrency group of the pipeline is **repository-level**, not PR-level. The reason is not port collision but the **meaning** of the PR round: if the rounds of two PRs run in parallel, each merges into a main that does not yet contain the other — so **neither piece of evidence describes the state that comes into being after the two merges**. Serialized, the second round brings in the first merge, and the claim stays true. During a long round the rest of the team's PRs wait; the framework takes that on deliberately, because false evidence is more expensive than waiting. A running round is **never cancelled** (`cancel-in-progress: false`): an interrupted validation stays partial.

**4. "Branches up to date".** The round fetches on every run, so the merge is with the fresh main. On top of that the provider's *Require branches to be up to date* policy is **recommended**, because it also makes the lag visible on the PR page.

**GitLab.** Four settings; the README of the sample lists them step by step ([`examples/CI-integration/gitlab/`](../../examples/CI-integration/gitlab/README.md)):

- **a project access token** (*Settings → Access tokens*): at least the Developer role, the `api` and `write_repository` scopes, as the masked CI variable `GITLAB_TOKEN` — the check, the MR comment and the push all go with it; the job's own built-in token is not enough for these;
- **a merge request pipeline**: the job runs on merge request events only, with full history (`GIT_DEPTH: 0`), the push target set with `GITLAB_TOKEN`; It runs on the external review MR of a spec / plan (to the cycle branch) too — do not write a target branch filter into `rules`: the runner exits green at once, so *Pipelines must succeed* does not block it.
- **the merge condition**: *Pipelines must succeed*, and where the edition has it, a required approval with *Remove all approvals when commits are added to the source branch*; the main branch protected;
- **a self-managed GitLab**: `GITLAB_HOST` is the address of the instance; with an own certificate the CA has to be trusted in the runner image (or the `ca_cert` setting of `glab`). On the developer's machine the `--local` round runs with the `glab auth login --hostname <host>` login: the token does not get into a variable, every call goes through `glab`.

**Recommendation: two approvals, one from a Tester and one from a Developer.** The framework does **not enforce** this — mergeability is stated by the provider's policy — but it is worth writing two required approvals into the branch policy: one given by the **Tester** (through the eyes of tests and coverage), the other by a **Developer** (through the eyes of the code). The author of the PR, the host of the cycle, cannot approve their own PR on GitHub anyway; the framework only notifies them. Also switch on *Dismiss stale pull request approvals* — it is off by default — otherwise an approval given before the CI's fix commit stays valid after the fix. If you name the approving group with `CODEOWNERS`, note that it assigns owners to **files** only: it cannot express a required pair by the roles "Tester" and "Developer" — that has to come from the provider's team-level policy.

---

**The model of the main CI agent** is not decided at the provider, but at installation: the `<platform>.ci_agent` entry (model + effort) of `prompts/models.json`, burned into `.ci/ci-run-skill.sh` — at the provider only the key of the agent is needed (below, *Secrets*). To change it: `models.json`, then reinstalling the framework in the pipeline.

## Secrets

**The secret lives in an environment variable and the script reads it itself — never as a command-line argument.** The agent runs shell commands, and the **text** of the command ends up in the transcript, in `check-log.md` and in the CI log: a webhook URL passed as a command-line argument would leak into three places, and it cannot be pulled back from there. On a CI this is **worse**, not milder: the job log is often readable by anyone in the organisation.

**Only the NAME goes into `conventions.md`, never the VALUE.** Locally the secrets live in the **`.alespec-secrets/`** folder at the project root (`NAME=value` lines, gitignored): the scripts (`ci-run-review-merge.sh`, and the plugin instances through the public `alespec_plugin.py` helper module) read it **as text** on startup (not `source`), an already set env var **wins** (in CI the secret store injects it, with no file), and they print only the name, never the value. A plugin instance config (`.alespec-plugins/instance/<instance>/config.json`, tracked) also holds only the **name** of a secret. **Non-secret** machine settings may live in the **tracked** `.alespec-env/` folder — on the CI it is the same file as on the developer's machine; the order: environment variable → `.alespec-secrets/` → `.alespec-env/`. **Old layout** (the framework's old `secrets/` folder without the new one): the CI entry point stops with `exit 2` and lists the manual steps.

| secret | what it is for | who reads it | the name |
|---|---|---|---|
| provider token | git push · writing the status · PR comment | the CI entry point | **fixed**: GitHub `GH_TOKEN` · GitLab `GITLAB_TOKEN` · Azure `SYSTEM_ACCESSTOKEN` |
| agent API key | the validation (review, fixing) | the agent CLI itself | **fixed**: `ANTHROPIC_API_KEY` · `CURSOR_API_KEY` · `GEMINI_API_KEY` (the `antigravity` branch, see below) · … |
| the Sonar server's token (if the project binds a `sonar-remote` instance) | the code analysis at the `validate_scan` anchor | the `sonar-remote` plugin | **configurable**: the `token_env` setting of the instance gives its NAME (for example `SONAR_REMOTE_TOKEN`); in the CI `SONAR_TOKEN` also works as a fallback. The address and the key are not secrets, they stand in the instance config — in the CI `SONAR_HOST_URL`, `SONAR_PROJECT_KEY` and `SONAR_ORGANIZATION` override them (see [Sonar in the central CI](#sonar-in-the-central-ci) below); a `sonar-local` instance has no token |
| notification (Slack / Teams webhook) | a `webhook` instance at the `after_merge` anchor | the `webhook` plugin | **configurable**: the `url_env` setting of the instance gives its NAME (for example `TEAM_SLACK_WEBHOOK_URL`) |
| Atlassian token and the account's e-mail address (if the project binds a `jira` transition instance) | moving the cycle's issues (`after_create_pr`, when the CI opens the PR); with central CI it is **always needed**, because the PR round's preflight runs the `check` of the instance bound to `before_validate` too — although there is no transition there in the CI | the `jira` plugin | **configurable**: the `token_env` and `user_env` settings of the instance give its NAME (for example `ATLASSIAN_TOKEN`, `ATLASSIAN_USER`); on Cloud an account-bound Atlassian Cloud API token |

> **Two different authentications, easy to confuse:** the **git push** goes through the credential helper, the **API call** (status, PR state, merge) through the token. The same token may serve both, but setting them up is a **separate step**.

**The authentication of the `antigravity` branch — two routes.** The primary one is **`GEMINI_API_KEY`** (a CI secret; locally also from `.alespec-secrets/`, which `ci-run-review-merge.sh` loads): the key alone is not enough, the CLI needs a `modelProvider: "gemini"` setting next to it — `ci-run-skill.sh` writes it into the runner's `settings.json`. With a key only Gemini models are available; **with a free key the optional Pro does not run** (`429`, `limit: 0`), and the daily quota (with the former default model, `gemini-3.8-flash-medium`, too) (20 requests per model) is too little even for one validation run — a paid key is needed. **The fallback is the token file** (`~/.gemini/antigravity-cli/antigravity-oauth-token`, put in place by the pipeline; it also works mounted read-only): the token of a personal account, hence only a fallback. The token file is only created on a machine without a keyring (D-Bus) — on a developer machine the CLI logs in to the system keyring —, so a file meant for CI comes from a login done in a container without D-Bus, with a kept `~/.gemini` volume. If both are present, the key wins (the selftest prints it). The runner's `~/.gemini` must be writable: the CLI creates a project setting there.

**Precondition check before the expensive step.** **Before** the agent run the script checks that every required variable is present — not that they are valid, only that they exist — plus, with a write-free `git push --dry-run`, that the push permission really is there. A missing variable → `exit 2`, with a speaking error that prints the **name of the variable**, never its value. The secrets of the plugin instances are checked here by `plugin-run.py --preflight`: the `check` of every enabled `command` instance bound to an anchor that runs in the CI (the three validation anchors, `after_merge`) — so a missing secret of a notifying `webhook` instance stops the round before the agent starts, instead of staying silent at the end. The `check` looks at the secret even when the instance does no work on that anchor in the CI: the `jira` transition instance makes no transition on `before_validate`, yet its token is needed. The `jira` `check` calls no Jira in the CI, it only checks that the secrets exist. **Silently moving on is the worst option:** the developer would believe they would be told if something went wrong.

**Local mode (`--local`) — the same round from the developer's machine, without CI.** The machine usually already has both logins that on a CI have to be passed in as secrets. `--local` accepts them:

| what an env var supplies on a CI | under `--local` |
|---|---|
| `GH_TOKEN` | if it is not set, `gh auth token` supplies it (the local `gh` login); `AS_PROVIDER` defaults to the wired `CI_PROVIDER`, failing that to `github` |
| `GITLAB_TOKEN` | if it is not set, the local `glab` login (`glab auth status`) — the token does not get into a variable, every GitLab call goes through `glab`. A logged-out `glab` → `exit 2` (`glab auth login`) |
| `ANTHROPIC_API_KEY` / `CLAUDE_CODE_OAUTH_TOKEN` (the `claude-code` agent) | not needed: `claude auth status` confirms the local login, and `claude -p` runs with it. A logged-out `claude` → `exit 2` (`claude auth login`) |
| `GEMINI_API_KEY` (the `antigravity` agent) | not needed if the token file is in place, or if `agy` is logged in on the machine (to the keyring too): `--local` accepts a successful `agy models` |
| `AS_HEAD_REF` · `AS_BASE_REF` · `AS_HEAD_SHA` | not needed: the current branch, the base branch of origin (`main`), the head of the branch |
| authentication of the git push | the machine's own credential helper or SSH key |
| the Sonar token | not needed for a `sonar-local` instance: the framework's container runs without a token. A `--local` round runs on the developer's machine, so the instances run by their settings for the machine (`skip_in_ci` / `only_in_ci`); the token of a `sonar-remote` instance is mandatory under `--local` too, if the instance also runs on the machine |

**Two guards that run only locally**, because a CI gets a fresh checkout and the developer's machine does not: the tracked files **must have no uncommitted change**, and the local branch **must not be ahead of origin** — otherwise a half-done local change would reach the PR with the evidence commit, and the review would evaluate something other than what is on the PR. Both are `exit 2`, with what to do.

**Otherwise the round is identical**: review, merging in, tests, evidence push, status check and **merge** — with an open PR on GitHub. For a trial use `--local --dry-run`. For agents other than `claude-code` and `antigravity` (`cursor`, …) the key stays mandatory locally as well: the script cannot check their local login, and `cursor-agent` exits with `0` even without a key.

**The checks of the validation come from the plugin instances, the environment from the pipeline.** The code analysis and the scanners are the plugin instances of the `validate_scan` anchor (`.alespec-plugins/`), the same locally and on the CI — the validation calls them through the anchor runner (`plugin-run.py`); the quick checks of the `implement` phase are instances of the `implement_check` anchor. The pipeline supplies only the environment: the runner image (a container runtime, if an instance analyses in a container), the network and the secrets. On anchors, instances and the factory plugins: [Plugins](plugins.md#anchors).

**Sonar is two separate plugins, not two modes.** `sonar-local` is the framework's own container (the `ale-spec.managed=local` label, `127.0.0.1`, no token, with a base scan; its teardown stops it at the end of the validation) — this is the default instance, `01-sonar-local`, with `skip_in_ci: true` by default, because a CI runner rarely has a container runtime with enough memory. `sonar-remote` is an existing server (a company SonarQube, SonarCloud, a server under a path prefix); in the CI it runs a PR analysis. The usual company setup: `sonar-local` on the machine, a `sonar-remote` instance with `only_in_ci: true` in the CI. Each plugin decides from its environment (`CI=true`) whether the run is meant for it; if not, it answers `SKIPPED` with the reason. Setting them up: [Plugins — `sonar-local`](plugins.md#sonar-local) and [`sonar-remote`](plugins.md#sonar-remote).

**The security of the agent running in the CI.** The agent reads the content of the PR and runs shell commands in an environment full of secrets — this is the largest risk of the round.

- **The fix loop starts only on a PR from the same repository.** On a PR opened from a fork the validation runs without fixing (see the *PR opened from a fork* paragraph under [How `ci-run-review-merge.sh` works inside](#how-ci-run-review-mergesh-works-inside) above): no push and no comment.
- **The token runs with the narrowest rights.** On GitHub the example pipeline asks for `contents: write` (pushing the evidence and the fix), `statuses: write` (the check) and `pull-requests: write` (the comment), nothing else. On Azure: `Contribute` and `Contribute to pull requests` (see [What has to be set up at the provider](#what-has-to-be-set-up-at-the-provider)). On GitLab a project token with the `api` and `write_repository` scopes and the Developer role.
- **Recommendation: a closed, disposable runner environment.** A container or single-use runner whose network is open only to the necessary endpoints (the provider, the agent's API, Sonar, a notifying webhook) and which has no access to anything outside the workspace. That way the damage of a misfired agent run stays on the runner.
- **The remaining risk, stated plainly:** the agent sees the secrets of the job, and the text of the PR (a comment, the content of a file) can smuggle instructions to it. The write-scope gate and the contract guard protect the content of the **repository**, not the secrets. This is why we recommend the loop for repositories with trusted contributors.

### Sonar in the central CI

This section belongs to an instance of the **`sonar-remote` plugin**: it applies if the project wants a Sonar analysis in the PR round of the central CI. That takes a `sonar-remote` instance (`./alespec plugin setup sonar-remote`, its code: `install-plugin.sh sonar-remote`), typically with `only_in_ci: true`, next to the `01-sonar-local` instance on the machine with its default `skip_in_ci: true`. Without a Sonar instance the `SONAR_*` variables are not needed. Setting up the two Sonar plugins on the developer's machine and in the CI, in one place: [Plugins — Sonar in CI](plugins.md#sonar-ci).

**In the CI the job's environment overrides the instance config.** The address, the project key and the organization may also stand in the instance config (they are not secrets); in the CI the plugin prefers the `SONAR_HOST_URL`, `SONAR_PROJECT_KEY` and `SONAR_ORGANIZATION` variables, and reads the token from the variable named in the instance's `token_env`, failing that from `SONAR_TOKEN`. On GitHub: *Settings → Secrets and variables → Actions* — on the **Variables** tab `SONAR_HOST_URL` (for example `https://sonarcloud.io`), `SONAR_PROJECT_KEY` and, if the server asks for it (SonarCloud), `SONAR_ORGANIZATION`; on the **Secrets** tab the token. All of them go into the `env:` block of the job (the sample pipelines already hold them):

```yaml
    env:
      SONAR_HOST_URL: ${{ vars.SONAR_HOST_URL }}
      SONAR_PROJECT_KEY: ${{ vars.SONAR_PROJECT_KEY }}
      SONAR_ORGANIZATION: ${{ vars.SONAR_ORGANIZATION }}
      SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
```

- **A missing variable stops the round before the expensive agent run:** the pre-check of the entry point (`plugin-run.py --preflight`, with the `check` of the `sonar-remote` instance in it) names it with the to-do (`exit 2`). A missing `SONAR_ORGANIZATION` is not an error in itself — the server says whether it needs it.
- **Beyond the variables, the pre-check** also looks at whether the server answers and accepts the token; the entry point resolves and exports the id of the PR (`AS_PR_ID`) before the pre-check.
- **`sonar-local` in the CI:** `SKIPPED` by default (`skip_in_ci: true`). If the runner has podman or docker-in-docker and enough memory, it also runs there with `skip_in_ci: false` — then the base scan runs in every run, because the container starts for a single run.
- **The analysis is a PR analysis:** `sonar-remote` adds the organization and the three PR flags (`sonar.pullrequest.key`, `.branch`, `.base`, from `AS_PR_ID`, `AS_HEAD_REF`, `AS_BASE_REF`) to the scanner command, and reads the Quality Gate of the PR; the key is constant here, without a cycle suffix, and there is no base scan. "New code" is the change of the PR; the analysis of the main branch stays untouched. **Against a Community server** the PR analysis does not work: the plugin first asks the server for its edition (`/api/navigation/global`), and on the Community edition it analyses the cycle project instead of the PR, as on the developer's machine — the key is `<project_key>-cycle-NN` from the instance's `project_key` (`SONAR_PROJECT_KEY` does not count here), with a baseline scan from the cycle's base commit first if the project is not on the server yet; the answer says so ("Community edition: cycle project analysis instead of pull request analysis"). On a paid edition the PR analysis stays.
- **The project must already exist** with the constant key: a `404` here is an error, not "no project yet" — a private project answers `404` to an unauthorized request too, so check the key, the organization and the right of the token.
- **On a SonarCloud project switch off the automatic analysis** (*Administration → Analysis Method*): it cannot run next to an analysis from CI.
- **Azure Pipelines:** the same names are needed as pipeline variables (`SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION`), the token as a secret variable, bound into the environment of the job; there is no recipe or template for it yet (the Azure route is 🚧).

---

## The pipeline templates

> **The templates are files in the framework repository**, in the [`examples/CI-integration/`](../../examples/CI-integration/README.md) folder: [`github-pr-round.example.yml`](../../examples/CI-integration/github/github-pr-round.example.yml) (the PR round with the `claude-code` agent), [`github-pr-round-antigravity.example.yml`](../../examples/CI-integration/github/github-pr-round-antigravity.example.yml) (the same with the `antigravity` agent — the full round has run with it) and [`github-test-management.example.yml`](../../examples/CI-integration/github/github-test-management.example.yml) (a test-management upload outside the cycle); the [README](../../examples/CI-integration/github/README.md) of the folder lists the secrets and variables to set. The Azure Pipelines variant is 🚧 **under development** (because the PR handling — the check and the comment — has not run against a real Azure organization yet) — only among the [Run examples](#run-examples) below. The installer writes **no** pipeline file into the project: the pipeline file is **owned by the project** — copy the sample into `.github/workflows/` by hand and edit it as your own. The GitLab sample: [`gitlab-pr-round.example.yml`](../../examples/CI-integration/gitlab/gitlab-pr-round.example.yml) (a merge request pipeline with the `claude-code` agent; the [README](../../examples/CI-integration/gitlab/README.md) of the folder lists the variables and the merge settings).

The pipeline itself is **short**, because all the orchestration lives in the `.ci/` entry point. It shrinks to four steps:

```
1. project checkout        (ref = head.ref · fetch-depth 0 · persist-credentials)
2. alespec clone         (main — or --branch <tag>)
3. install.sh … --force --sdd-mode centralized --ci-agent …
4. bash .ci/ci-run-review-merge.sh
```

**The `branches:` filter of the GitHub samples:** the PR round starts only on a PR opened to the main branch (the `PR target branch` field of `conventions.md`); the PR of the external review of a spec / plan goes to the cycle branch. An old pipeline without the filter does not run on it either: the runner recognizes it at the start, and exits green.

Plus a fifth one that **always runs**: an `always()` branch that writes the red check if the main script died (timeout, OOM, losing the runner). Without it, because of the policy bound to the status name, the PR would wait **forever, silently**. This is why writing the status lives in **its own script** (`.ci/ci-status.sh`) — if it lived inside the script that just died, there would be nothing left to write it with. The `--only-if-missing` switch makes sure this branch does not overwrite a green check that is already out.

**`--force` does not overwrite everything.** The pipeline's reinstall overwrites the framework files modified locally, but it stops in two cases, with a clear message: if the target project has an **old installation without a file list** (no `"schema": 2` in the registry, or no registry at all, but at least five framework files in the framework folders), and if **the project's own file** stands in one of the framework's places (e.g. an own `.claude/agents/<name>.md`). Both are a one-off local task: deleting the framework folders of the old installation and a local reinstall committed, or renaming the own file — the details are in the troubleshooting of [Updating](upgrade.md). **The Copilot session model** is overwritten at the `--force` reinstall of the pipeline unless the project kept it deliberately; a value kept before (`--on-copilot-settings keep` or an interactive "keep") is not overwritten by `--force` either, the output warns — it can be overwritten with `--on-copilot-settings overwrite`.

**The pipeline carries the installer's flags** (`--platform`, `--prompt-lang`, `--project-lang`, `--sdd-mode`, `--ci-agent`, `--git-provider`), separately at each of the four providers. By the ownership boundary this is fine, and it is **not logic duplication but configuration**; cloning, moreover, is declarative by nature, every CI expresses it natively, and `fetch-depth`/`ref`/`persist-credentials` can **only** be set there.

**Which framework version runs in CI.** A clone without a branch (`git clone --depth 1 <the-url-of-the-alespec-repo>`) takes the remote `HEAD`, i.e. the main branch of the framework (`main`). There is no version-pinning field in `conventions.md`. The consequence, stated plainly: the CI may run the cycle end with a **newer framework version** than the one the developer used for phases `00`–`08`. The protection is the framework's **backward compatibility**; whoever wants a pinned version names it in the clone: `git clone --depth 1 --branch <tag> <the-url-of-the-alespec-repo> …` (the example pipeline shows it in a comment). The version actually installed shows in the installed `alespec-install.json` and in the `ale-spec.version` file of the cycle folder.

### Test management (e.g. TestDino) — in the pipeline, OUTSIDE the cycle

```mermaid
flowchart LR
    classDef ci    fill:#f3e8ff,stroke:#8b5cf6,color:#1e293b;
    classDef ext   fill:#f1f5f9,stroke:#64748b,color:#1e293b,stroke-dasharray: 5 3;

    PR["<b>PR review and merge</b><br/><i>the end of SDD — .ci/ci-run-review-merge.sh</i>"]:::ci
    subgraph DT[" "]
        direction TB
        DEV["<b>dev-test</b><br/><i>project CI/CD</i>"]:::ext
        TM["<b>test manager</b><br/><i>e.g. TestDino — upload</i>"]:::ext
        DEV --> TM
    end
    LIVE["<b>live deploy</b><br/><i>project CI/CD</i>"]:::ext

    PR --> DT
    DT --> LIVE
```

*The purple box is part of the SDD cycle, the dashed ones belong to the project CI/CD: test management receives the dev-test results, outside the cycle.*

Sending test results to an external test management system (**TestDino**, ReportPortal, Qase, or anything else) is the business of the **project's CI**, not of the SDD cycle. This is the same boundary as on the post-merge side: **SDD lasts until the PR is merged**, and what is about trends, flaky tests and the cross-cycle picture cannot be kept by git — so it is not cycle evidence either.

- **The evidence of the cycle remains the committed `test-report/<phase>/` set.** An upload — successful or failed — neither replaces nor invalidates it: a SaaS returning 502 cannot turn a green round red.
- **Its place is in the pipeline**, **after** the `.ci/ci-run-review-merge.sh` call (or in the project's own post-merge job), following the project's own recipe. TestDino streams from the Playwright **reporter chain** — the reporter block goes into the project's `playwright.config.ts`, the token (`TESTDINO_TOKEN`) comes from the pipeline's secret store, **never** from the command line. ⚠ The TestDino reporter package requires **Node ≥ 22.12**: on an older Node it does not even load, and it kills the whole test run.
- **Measured:** the TestDino integration has been tried end to end with a **live account** (2026-09-22). One lesson that holds for every provider: with a wrong token the runner finishes with `exit 0`, **green**, while nothing was uploaded — an upload only counts as done if the **run URL has appeared**.

- **Example:** a GitHub Actions job that, after the merge, deploys to the dev environment, runs the dev test with the TestDino reporter, and checks from the run URL that the upload really happened: [`examples/CI-integration/github/github-test-management.example.yml`](../../examples/CI-integration/github/github-test-management.example.yml). The installer does **not** copy it, and nothing in alespec calls it — it is a template for the project's own CI.



### Run examples

Every example can be **copied verbatim**; the `<…>` placeholders are filled in by the project. The log lines of the scripts are in the language of the project (from the language table); the output excerpts below come from a real run of an English project. **Verified by a real run (2026-10-09):** `--dry-run` and `--local --dry-run` (on a probe project installed in centralized mode, with a bare `origin` repo, in the green case, with a missing token, without `conventions.md` and without a Sonar section, with Hungarian and English as the project language), `ci-run-skill.sh --selftest` and `--resolve-cycle`. Calls touching the provider API (`ci-status.sh`, the full round) cannot run without a live PR — they are written up according to their contract.

**1. Installing in the CI** — the pipeline clones the framework and installs with the full flag set (the script itself neither clones nor installs):

```bash
# without a branch: the main branch of the framework (main); a pinned version: --depth 1 --branch <tag>
git clone --depth 1 <the-url-of-the-alespec-repo> "$RUNNER_TEMP/ale-spec"
"$RUNNER_TEMP/ale-spec/install.sh" --platform claude --prompt-lang en --project-lang hu \
  --path . --force --sdd-mode centralized --ci-agent claude-code
```

**2. The main entry point, the base case** — the mandatory env vars, then a single call:

```bash
export AS_PROVIDER=github
export AS_BASE_REF=main                         # the target branch of the PR
export AS_HEAD_REF=feature/cycle-05-demo        # the source branch of the PR
export AS_HEAD_SHA=<the source commit of the PR>
export GH_TOKEN=<the provider token>            # push · check · PR comment
export ANTHROPIC_API_KEY=<the agent key>        # the CE5 validation
bash .ci/ci-run-review-merge.sh
```

**3. With an explicit cycle** — if the diff of the PR is not unambiguous, or you want to pin it by hand:

```bash
bash .ci/ci-run-review-merge.sh --cycle specs/cycle-05-demo
```

**4. Dry run** — it checks every precondition (the workspace, the installation, resolving the cycle, and the preconditions with the push probe), prints the plan and the current skip condition, and runs **no** agent, writes nothing, pushes nothing:

```bash
bash .ci/ci-run-review-merge.sh --dry-run
```

```text
── The cycle
  ✓ resolved from the PR diff: specs/cycle-05-demo
── CE-PRE — preconditions (before the expensive step)
  ✓ the format of conventions.md: 6
  ✓ GH_TOKEN is set
  ✓ push right on the origin/feature/cycle-05-demo branch (dry-run)
── DRY-RUN — the plan
  cycle: specs/cycle-05-demo · source branch: feature/cycle-05-demo · target branch: main · provider: github
  the condition of the skip now: …
  CE9 → CE4 merge origin/main → CE4/b version bump → CE5 as-validate (pr-validate/,
      can be skipped if the local PASS is for the same code) → CE6 evidence push → CE7 check → CE7/b closing the roadmap (merging the PR is up to a human)
  ✓ every precondition is present — exit 0
```

With a missing token the same stops with `exit 2`, naming the **variable** and the steps that need it — the status check and the PR comment ([Troubleshooting](troubleshooting.md#glossary) lists the step identifiers seen in the CI log).

**5. With Sonar (a `sonar-remote` instance, `only_in_ci: true`)** — the scanner command is the `scanner_command` setting of the instance (by default the official scanner container, which needs podman or docker on the runner). In the CI the data of the server from the job's environment override the instance config (see [Sonar in the central CI](#sonar-in-the-central-ci)); the pre-check of the entry point (`plugin-run.py --preflight`) looks at the variables and the reachability before the expensive step, and the plugin asks the API for the Quality Gate — the token is **mandatory** (otherwise `exit 2`):

```bash
export SONAR_HOST_URL=<the address of the Sonar server>
export SONAR_PROJECT_KEY=<the constant key of the project>
export SONAR_TOKEN=<the Sonar token>
bash .ci/ci-run-review-merge.sh
```

**6. Overriding the timeouts and the CI author.** The estimate for `AS_VALIDATE_TIMEOUT`: the time of one full validation round × 4 (the first round and the confirming rounds after three fix attempts), plus a reserve; the job timeout of the pipeline should be larger, so that the entry point can stop by itself, with the evidence:

```bash
export AS_VALIDATE_TIMEOUT=6300        # the timeout of the whole CE5 validation, s (default: 10800)
export AS_PR_FROM_FORK=false           # true on a fork PR: runs without fixing
export AS_CI_GIT_NAME='alespec CI'     # the author of the CI's commits
export AS_CI_GIT_EMAIL='ci@example.com'
bash .ci/ci-run-review-merge.sh
```

**7. The Azure DevOps variant** — 🚧 **under development**: the PR handling (the PR Status check and the comment) has not run against a real Azure organization yet:

```bash
export AS_PROVIDER=azure
export AS_PR_ID=<the id of the PR>             # mandatory on Azure (CE-ID)
export SYSTEM_ACCESSTOKEN=<the build token>
bash .ci/ci-run-review-merge.sh
```

**7a. The GitLab variant** — in a merge request pipeline `AS_HEAD_REF`, `AS_BASE_REF` and `AS_PR_ID` come from the runner's variables; a `.ci/` installed with `--git-provider gitlab` knows the provider itself:

```bash
export AS_PROVIDER=gitlab                       # optional: the wired CI_PROVIDER or GITLAB_CI tells it too
export GITLAB_TOKEN=<project token>             # api + write_repository: push · check · MR comment
export GITLAB_HOST=<https://gitlab.example>     # with a self-managed GitLab
export ANTHROPIC_API_KEY=<the agent key>        # the CE5 validation
bash .ci/ci-run-review-merge.sh
```

**8. The check by hand / the `always()` branch** — if the main script died, the red check still goes out; `--only-if-missing` does not overwrite a green one already out:

```bash
bash .ci/ci-status.sh failure --only-if-missing --description "the job died"
bash .ci/ci-status.sh --query --sha "$AS_HEAD_SHA"     # success · failure · pending · none
```

**9. A single skill on its own** — the CI adapter (`ci-run-skill.sh`):

```bash
bash .ci/ci-run-skill.sh as-validate specs/cycle-05-demo --folder pr-validate   # one skill, with the verdict of the gates
bash .ci/ci-run-skill.sh --resolve-cycle                 # only the resolved cycle (on a merged PR from the branch name)
bash .ci/ci-run-skill.sh --selftest                      # a trial of the wired-in agent (00 runs it too)
```

With the Copilot agent, `--selftest` also checks that `copilot instruction list` lists no statically loaded framework instruction file (the old installation layout), and that `copilot skill list` knows the `as-validate` skill — the CI invokes the skill by name. Either missing is `exit 2`; the fix is a reinstall.

**10. A GitHub Actions job** — the full, commented job is the [`github-pr-round.example.yml`](../../examples/CI-integration/github/github-pr-round.example.yml) sample (copy it into `.github/workflows/alespec-pr-round.yml`); the essence of its environment and steps:

```yaml
    timeout-minutes: 120      # one full round × 4 + reserve; larger than AS_VALIDATE_TIMEOUT
    env:
      AS_PROVIDER: github
      AS_BASE_REF: ${{ github.base_ref }}
      AS_HEAD_REF: ${{ github.head_ref }}
      AS_HEAD_SHA: ${{ github.event.pull_request.head.sha }}
      AS_PR_ID: ${{ github.event.pull_request.number }}
      AS_VALIDATE_TIMEOUT: '6300'
      GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
      # + the four lines of the sonar-remote instance, if such an instance runs in the CI (see Sonar in the central CI)
    steps:
      - uses: actions/checkout@v4      # ref: head_ref · fetch-depth: 0 · persist-credentials: true
      - run: npm install -g @anthropic-ai/claude-code
      - run: |
          git clone --depth 1 <the-url-of-the-alespec-repo> "$RUNNER_TEMP/ale-spec"
          "$RUNNER_TEMP/ale-spec/install.sh" --platform claude --prompt-lang en --project-lang hu \
            --path . --force --sdd-mode centralized --ci-agent claude-code
      - run: bash .ci/ci-run-review-merge.sh
      - if: always()
        run: bash .ci/ci-status.sh failure --only-if-missing --description "the job died"
```

**11. A full Azure Pipelines job** (`azure-pipelines.yml`) — 🚧 **under development**, with the same structure:

```yaml
trigger: none
pr:
  branches:
    include: [main]

pool:
  vmImage: ubuntu-latest

variables:
  AS_PROVIDER: azure

steps:
  - checkout: self
    fetchDepth: 0
    persistCredentials: true
  - bash: npm install -g @anthropic-ai/claude-code
    displayName: The agent CLI
  - bash: |
      # without a branch: the main branch of the framework (main); a pinned version: --branch <tag>
      git clone --depth 1 <the-url-of-the-alespec-repo> "$(Agent.TempDirectory)/ale-spec"
      "$(Agent.TempDirectory)/ale-spec/install.sh" --platform claude --prompt-lang en --project-lang hu \
        --path . --force --sdd-mode centralized --ci-agent claude-code
    displayName: Installing alespec
  - bash: bash .ci/ci-run-review-merge.sh
    displayName: Bring in the main branch, validate
    env:
      AS_BASE_REF: $(System.PullRequest.TargetBranch)
      AS_HEAD_REF: $(System.PullRequest.SourceBranch)
      AS_HEAD_SHA: $(System.PullRequest.SourceCommitId)
      AS_PR_ID: $(System.PullRequest.PullRequestId)
      SYSTEM_ACCESSTOKEN: $(System.AccessToken)
      ANTHROPIC_API_KEY: $(ANTHROPIC_API_KEY)
  - bash: bash .ci/ci-status.sh failure --only-if-missing --description "the job died"
    displayName: Red check if the main step died
    condition: always()
    env:
      AS_HEAD_REF: $(System.PullRequest.SourceBranch)
      AS_PR_ID: $(System.PullRequest.PullRequestId)
      SYSTEM_ACCESSTOKEN: $(System.AccessToken)
```

_The entry point strips the `refs/heads/` prefix itself; from the detached `refs/pull/N/merge` checkout the workspace step switches over to the source branch._

**12. A local run without CI** — on the developer's machine, on the **pushed** branch of the cycle (clean working tree, every commit pushed), with the machine's existing `gh` and `claude` logins. No `GH_TOKEN`, `ANTHROPIC_API_KEY` / `CLAUDE_CODE_OAUTH_TOKEN` and no git push token is needed, and none for the `01-sonar-local` instance either — it runs without a token on the machine (see *Local mode* in the [Secrets](#secrets) section, and example 13):

```bash
gh auth status && claude auth status --text      # once: are both logged in?
bash .ci/ci-run-review-merge.sh --local --dry-run
```

```text
ci-run-review-merge.sh — /…/proj (local mode)
── CE1 — workspace (taking over the checkout of the pipeline)
  ✓ source branch: feature/cycle-05-demo @ 2614789 · full history
  ✓ local mode: clean worktree, the local branch matches origin
── CE-PRE — preconditions (before the expensive step)
  ✓ the format of conventions.md: 6
  · local mode: GH_TOKEN from the local `gh` login (gh auth token)
  ✓ GH_TOKEN is set
  ✓ local mode: claude-code runs with the local login (claude auth status)
  …
  ✓ every precondition is present — exit 0
```

The **full round** the same way, without `--dry-run` — ⚠ this **really** validates, pushes, puts up the status check and closes the roadmap — it will not merge, you merge the PR afterwards. For a demo, use a throwaway repo or cycle branch:

```bash
bash .ci/ci-run-review-merge.sh --local
```

Without `--local` the script runs in CI mode and asks for the key of the `claude-code` agent from an env var (`✗ ANTHROPIC_API_KEY (or CLAUDE_CODE_OAUTH_TOKEN) is missing`) — it does not look at the local login.

**13. A local run with a local Sonar (podman)** — Sonar is a plugin instance at the `validate_scan` anchor. **(A) The framework's container: the `01-sonar-local` instance.** `/as-project-setup` creates it without a question when it sets up the project; the free port (9100–9399) and the names of the container and the volume are picked by the first run and kept in the instance's machine state (`.alespec-env/local/<instance>.json` — the `local/` folder hides itself from git); no hand-written `podman run` is needed. The setup probe and the pre-check of `--local`:

```bash
python3 .claude/scripts/plugin-run.py --check 01-sonar-local
bash .ci/ci-run-review-merge.sh --local --dry-run
```

```text
── CE-PRE — preconditions (before the expensive step)
  ·   01-sonar-local (sonar-local): PASS — podman is installed; the container is created on the first run; project key `shop`
  · plugin instance preflight fine (1 `check`)
  …
  ✓ every precondition is present — exit 0
```

The container carries the `ale-spec.managed=local` label, is bound to `127.0.0.1`, with a persistent volume; at the end of the validation the teardown of the instance (at the `after_validate` anchor) stops it if the instance started it, and deletes the cycle's Sonar project. The plugin does not touch a container without the label (for example an old, hand-started `sonarqube`). The `--local` round runs on the developer's machine, so the plugin instances do not take it for a CI run (the entry point sets `AS_CI_LOCAL=1`): `01-sonar-local` runs there with its default `skip_in_ci: true`, and a `sonar-remote` with `only_in_ci: true` is `SKIPPED`.

**(B) A tokened local Sonar managed by the user: a `sonar-remote` instance.** If you use your own Sonar running permanently on your machine (the framework does not start and stop it), that is a `sonar-remote` instance (`./alespec plugin setup sonar-remote`): its config holds the address (`scheme: http`, `host: 127.0.0.1`, `port: 9000`), the key and the **name** of the token (`token_env`, for example `SONAR_REMOTE_TOKEN`); you write the value into a file of `.alespec-secrets/` yourself:

```bash
printf 'SONAR_REMOTE_TOKEN=%s\n' "<a tokened>" > .alespec-secrets/local.env
python3 .claude/scripts/plugin-run.py --check 02-sonar-remote
bash .ci/ci-run-review-merge.sh --local --dry-run
```

If the server is not running or refuses the token, the `check` is `FAIL_FATAL`, with the to-do; the plugin does not start the server. **Good to know:** `sonar-local` runs a base scan before the first analysis, so the gate of "new code" measures from the first round; on an SELinux machine the volume of the scanner is `":/usr/src:z"`; both plugins wait for the background processing of the server before they query the Quality Gate. Details: [Plugins — Sonar](plugins.md#sonar).

**14. The exit codes in the pipeline** — `0` every machine gate is green, the check is out, the PR waits for the merge · `1` failure (the three fix attempts ran out, or on a fork PR it failed without fixing; the evidence is up, the red check is out, the `after_merge` anchor has run) · `2` a human decision is needed (conflict, missing plan, a drift proposal, an open `*-questions.md`, a missing precondition): On the PR of the external review of a spec / plan the `0` is not the green of a round: the runner exited before the round (one line in the log says so).

```bash
set +e
bash .ci/ci-run-review-merge.sh
rc=$?
set -e
case "$rc" in
  0) echo "every machine gate is green — a human merges the PR" ;;
  1) echo "failure — the evidence is on the PR branch, the report in the cycle's test-report/ folder"; exit 1 ;;
  2) echo "a human decision is needed — see the job log and the cycle's *-questions.md files"; exit 1 ;;
  *) echo "unexpected exit code: $rc"; exit 1 ;;
esac
```

**15. The version bump in the CI** — the version bump runs **after** the main branch is merged in and **before** the validation: `version-bump.py` computes from the `VERSION` of the main branch, writes `VERSION`, and runs the version sync table (one row per module, from its working directory) of the `## Versioning` section of `conventions.md`; the bump reaches the PR branch with the evidence commit, so it is part of the merge commit. In a support-code cycle (no product change) it does not bump: `VERSION` and the sync command do not run, only the trace goes into the evidence commit. **The pipeline's only job:** the tool of the sync command has to be on the runner — e.g. for a Maven project:

```yaml
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '21'
      # … then the "Bring in the main branch, validate, check" step — CE4/b runs inside it
```

On a failed sync the bump is restored, the validation and the merge do not run, and the failure branch carries the evidence, the red check and the `after_merge` anchor. **Tagging and the release** belong to the project's CI/CD, after the merge, outside the framework.

**16. The `antigravity` CI branch (the `agy` CLI)** — the full GitHub Actions job is the [`github-pr-round-antigravity.example.yml`](../../examples/CI-integration/github/github-pr-round-antigravity.example.yml) sample; the essence:

```bash
set -o pipefail                                                # the official installer: always the latest agy
if ! curl -fsSL https://antigravity.google/cli/install.sh | bash > "$RUNNER_TEMP/agy-install.log" 2>&1; then
  cat "$RUNNER_TEMP/agy-install.log"; exit 1                    # its output only on failure
fi
"$HOME/.local/bin/agy" --version                               # confirms the CLI
export PATH="$HOME/.local/bin:$PATH"
"$RUNNER_TEMP/ale-spec/install.sh" --platform antigravity --prompt-lang en --project-lang hu \
  --path . --force --sdd-mode centralized --ci-agent antigravity --ci-agent-permissions skip
export GEMINI_API_KEY=<a paid key>                             # or the token file in place (see the Secrets section)
export AS_CI_ALLOWED_COMMANDS='command(python -m pytest)'      # needed only in rules mode: the project's test command
bash .ci/ci-run-skill.sh --selftest                            # version, authentication, model, permission mode
bash .ci/ci-run-review-merge.sh
```

**The installer's output goes into a log file:** its own lines start with `ERROR: logging before google.Init` — INFO lines of the Go logging library (the `I` after the prefix), not errors, and no switch silences them; so the log is printed only if the installer fails, and on success the `agy --version` line confirms the CLI (with the full path: a `PATH` written into `$GITHUB_PATH` lives only from the next step on). `ci-run-skill.sh` turns self-update off (`AGY_CLI_DISABLE_AUTO_UPDATE=true` — only the exact `true` works, with `1` or `yes` the updater silently starts), and the log of every run prints the version of `agy`; below 1.2.11 the round stops. **The model** comes from the `antigravity.ci_agent` key of `models.json` (default `gemini-4-hydrogen-medium`, a stronger model is optional; the installer bakes it in, `@inherit` = no `--model`). **Pinning the version:** the official installer has no version parameter, but the platform manifest (`https://antigravity-cli-auto-updater-974169037036.us-central1.run.app/manifests/linux_amd64.json`) gives the `url` and the `sha512` of the versioned package — with this pair noted down, a version can be downloaded and verified without the manifest (download, `sha512sum`, unpack, the `antigravity` binary of the package onto the PATH as `agy`). The storage cannot be listed, so the URL of an old version is only known from a note, and it is not known how long it stays available; the pinned pair has to be bumped by hand.

---

## Failure handling

Wherever the round stops — a merge conflict when bringing in, an exhausted or unfixable validation, an environment error of the trial deploy (code `4` of the hook) — **the same thing happens, in this order**:

0. the version bump is restored (main stays untouched);
1. **committing and pushing the evidence** to the source branch — the report of the failed round is the more important one, and it has to land on the cycle's branch;
2. a **red check** on the fresh head SHA, and a **PR comment** with the way to continue;
3. the plugin instances of the **`after_merge` anchor**, on the stop branch (`--stopped`) — if the project set up a notifying `webhook` or `command` instance there, it sends the message; a failing instance is only a warning here;
4. exiting with `1` (failure) or `2` (a human decision is needed).

**A question means STOP.** If the skill wanted to ask something, the question goes into the `*-questions.md` file of the cycle folder, the `after_merge` anchor runs (with a notifier instance on it, if any), and the adapter returns `exit 2`. What counts as a question: an open `- [ ]` item, or a questions file that was created or changed during the agent's run; an earlier, closed question (`[x]`) stays in the file by the rule of the framework, and does not stop the run. The PR stays open and the developer continues on their own machine. **An invented answer goes unnoticed in a machine run** — there is no human in the loop to notice it.

**If `conventions.md` is missing**, the installation check does not report an installation error: the file is written by the project setup (`/as-project-setup`) and must be committed on the source branch of the PR — the installer does not create it. For a missing `.ci/` file or script, the message points to the installation command of the run examples above. The preflight of the plugin instances (`plugin-run.py --preflight`) looks at the enabled instances of `.alespec-plugins/`: if no instance is bound to the CI anchors, it says so in one line and does not stop; an invalid instance (an unknown anchor in the config, missing code, a missing secret) stops the round (`exit 2`, with the to-do — typically `./alespec plugin update <instance>`).

**On a merge conflict the framework does not guess:** `exit 2` and a question. This rule is not CI-specific, it is merely most important here.

**The notification is the ONLY feedback on the centralized route** when there is no human in front of the screen — which is why it is worth binding a `webhook` (or a `command`) instance to the `after_merge` anchor. If it fails silently, **nobody knows** about the failed cycle. This is why a missing secret is a speaking error in the preflight rather than a silent skip, and why `/as-project-setup` runs the instance's `check` at the end of the setup.

**The loop does the fixing, and a stop comes with a failure description.** An exhausted or unfixable validation writes the failure description `test-report/pr-validate/failed-validation-NN.md` (numbered per folder, closed by the next green run). It says **why** the round stopped and how to continue: which phase it is addressed to (`Suggested phase`), and the ready command — for a code failure `/as-implement input: @…/failed-validation-NN.md`; a question at the level of the spec / `DoD` is not a command but the drift proposal (`drift-NN`), on which the user decides. The validation does not send anyone back to specifying or designing. The PR comment carries the same verbatim, and the message of a notifier instance carries the path of the description. The fix commit is on the PR branch, so the developer **runs `git pull` locally first** and only then continues the phase.

---

## Limits and measured facts

**The Antigravity CI branch — the measured behavior of the `agy` CLI** (2026-10-06–10, `agy` 1.3.0–1.3.3). `agy -p` runs without a display, a TTY and stdin, the slash command and the skill expand, the subagents start from the installed `agent.md`. Its exit code is not a verdict here either, and the CI branch evaluates the closing `result` event **regardless of the exit code**: a tool call skipped for lack of permission shows, next to `exit 0` and `"status":"SUCCESS"`, only in the `denied_actions` array → **stop** (`exit 2`), the gates do not run, because they do not always notice the skipped step; `"status":"ERROR"` — it has come with `exit 0` too, once after finished, green work with a closing `503` — → **warning**, then the gates decide; a provider error during the run (`402`, `429`, `503`) is `exit 3` and an `AGY_ERROR` line on stderr, with a `retryable` field → also a warning; a missing `result` → stop. A prefix rule does not allow redirection into a file (`>`, heredoc), it does allow redirection to `/dev/null` and `2>&1`; `command(*)` and `"toolPermission": "always-proceed"` allow everything. **Run time:** one full `as-validate` on a small Python project ~17–28 minutes (with Pro and Flash models; ~0.6–0.9 million input tokens and 5–11 million cache reads). **A real PR round (2026-10-15, `gemini-3.1-pro-high`):** the validation took 50 minutes — 97 model responses, of them 9 slow ones (85–313 s) together ~34 minutes, the tool calls together ~21 s. The run time is the number of model rounds × the response time, so the default of the main CI agent today is **`gemini-4-hydrogen-medium`** (the fastest measured model, 2026-12-07; the former `gemini-3.8-flash-medium` is no longer in the list of `agy` 1.5.22); a stronger model can be chosen in `models.json` (see [Model selection](model-selection.md)). **Measured in GitHub Actions (2026-10-10, on the PR of a quick-flow cycle, with a paid key, `gemini-3.1-pro-high`):** in `skip` mode the full round went through — validation (the `as-reviewer` subagent from its `agent.md`), gates, evidence, status check, roadmap closing and (back then) the merge; in `rules` mode the chain worked the same way, but in every run the model used some shell form outside the list (command substitution, redirection into a file), and the round stopped on `denied_actions` — today the `rules` mode is a strict mode that "may stop". The runner has no git identity: the author of the agent's commits is given by `ci-run-skill.sh` (`AS_CI_GIT_NAME` / `AS_CI_GIT_EMAIL`, like that of `ci-run-review-merge.sh`). The IDE binary (`antigravity chat`) opens a GUI session and cannot be used in CI — the earlier "no headless mode" measurement concerned that. The details: [Agent-specific integration](platform-integration.md).

**Azure DevOps is `under development`.** What **will be** ready: the pipeline template, the status writing and the plan for the mergeability question, the recipe for the machine identity. What is **not**: opening the PR in `09a` and merging in `09b` — that is, on the Azure branch the chain **stalls at `09a`**. This is why we do not simply write "CI/CD ready: GitHub and Azure DevOps": the reader would take it to mean that their Azure project runs through, and it would stop at the worst possible place — after they had already completed phases `00`–`08`.

**The GitLab branch — measured facts and open points** (2026-11-19, `glab` 1.131.0). The switches are measured from the help of `glab`: `mr create` would ask for a confirmation without `--source-branch` and `--yes`; `mr merge` sets auto-merge by default while a pipeline runs (so the isolated route merges with `--auto-merge=false`); `glab auth login` stores into the keyring of the operating system by default, from where the token cannot be read out reliably — so the `--local` round does not ask for the token, the success of `glab auth status` is enough. Measured against a real, self-managed GitLab 14.3: opening the MR (`--source-branch … --yes`), the merge (`--yes --auto-merge=false`), finding the MR (`glab mr list … --all -F json`, with `source_project_id` and `target_project_id`), the MR comment from standard input and the commit status (`glab api`, `failed`) work, and the check of the round attaches to the pipeline of the MR (the state of `head_pipeline` became `failed` with the red check). **`detailed_merge_status` only exists from GitLab 15.6**: the REST API of 14.3 does not give it, `glab mr view -F json` gives it empty and does not bring `merge_status` either — so mergeability comes from the REST API (`glab api projects/:id/merge_requests/<iid>`), on an older GitLab by `merge_status`, `has_conflicts`, the draft mark, the discussions and the state of the pipeline. In a real merge request pipeline (with an own shell runner) the round ran through: the variables of the merge request pipeline give the source and the target branch and the MR number; the evidence commit with `[skip ci]` only gets a `skipped` pipeline, and the commit status of the round creates an external pipeline on the same commit — it becomes the `head_pipeline` of the MR, so *Pipelines must succeed* sees the verdict of the round (`success` on a green round). The pipeline has to install the dependencies of the project: without them the CI validation stops with an environment error, asking for a human decision.

**The agent's exit code is NOT a verdict.** Measured on 2026-09-22: `cursor-agent` **exits with `0` even after an authentication failure** ("Authentication required…"). This is why the verdict of the phase comes from the **deterministic gates**, not from the agent. It is what makes the five CI branches acceptable: an obsolete switch then causes a **loud** failure rather than a quietly wrong result.

**GitHub keeps at most one run pending per concurrency group.** If a third one arrives, it **drops** the one that was pending — so with three simultaneous PRs the middle round may be skipped. It is not dangerous (without the required check the PR stays blocked, and the pending expectation is visible on the PR page), but it **needs a re-run**. On Azure DevOps the pipeline queue is natively FIFO.

**A race between the check and a new push.** If the developer pushes between the evidence commit and writing the check, the check lands on the earlier SHA while the head is the new one. **This is correct** — new code needs a new review — and it heals itself, because the new push starts a new run. One does need to know, though, that for one round the PR stands with a "missing check".

**The PR round runs on every push**, not only at the end — containerized environment, `compose`, slow. This is deliberate: **new code needs new evidence**. The `Skip PR validation if unchanged` field helps here, but only when the green local full round refers to the very same code and already contains the fresh main branch; after a new push to the PR branch, or after the main branch has moved ahead, the validation runs again.

**Accepted duplication.** The CI entry point re-implements the **step order** of the `09b-merge` skill. The individual steps are not duplicated (each calls the same existing script), but the **order and the failure handling are**: if the steps of the skill change, the script has to be changed too, and vice versa. This is a deliberate, temporary price; the final resolution would be the "thin skill on a thick orchestrator script" rearrangement.

---

## Troubleshooting

| symptom | likely cause | what to look at |
|---|---|---|
| the PR sits at "Expected — Waiting for status to be reported" | the check was not written: the job died, or the `always()` branch is missing from the pipeline | the end of the job log; is there a `ci-status.sh` call on the `always()` branch |
| on a review PR the job closes green with one line, without validation | this is the PR of the external review of a spec / plan (`…--review-<phase>` → the cycle branch) — on purpose | if it happens on the PR of the cycle, the name of the source branch ends in `--review-…`: rename the branch |
| the round is green but the PR is not mergeable | the branch policy waits for a check under a **different name** than the one the job writes | is the status name in the policy exactly `alespec/review-and-test-runner` |
| `exit 2` right at the start, with a variable name | a missing secret or a missing push permission | the **variable name** printed by the precondition check; the Contribute permission of the machine identity |
| "the CI agent is NOT wired into this script" | `.ci/` does not come from the installer (a hand-copied or stale copy) | re-run the installer with `--sdd-mode centralized --ci-agent <name>` |
| "ERROR: agy skipped … tool call(s) for lack of permission" (`denied_actions`, `exit 2`) | the command is not on the runner's rule list — typically the project's test or build command | the listed action; the command as an `agy` rule into `AS_CI_ALLOWED_COMMANDS` (e.g. `command(npm test)`), or `--ci-agent-permissions skip` on a disposable runner |
| "authentication required" (`agy`) | neither `GEMINI_API_KEY` nor a token file — or the key without `modelProvider`, in a call outside `ci-run-skill.sh` | the authentication line of the selftest; the key among the CI secrets (`ci-run-skill.sh` writes `modelProvider`), or the token file under `~/.gemini/antigravity-cli/` |
| `mkdir …/.gemini/config: permission denied` (`agy`, `exit 1`) | the runner's `~/.gemini` is not writable | the home of the runner user; the `~/.gemini` line of the selftest |
| "agy … is too old" | an `agy` below 1.2.11 — it does not load the `agent.md` form of the subagents | update: `agy update` or the official installer |
| `AGY_ERROR` `429` / `RESOURCE_EXHAUSTED` | a free key: the Pro does not run, the daily quota is too little | a paid key |
| `CE-PRE`: "GITLAB_TOKEN is missing" | the masked variable is not set, or it is protected while the MR branch is not | *Settings → CI/CD → Variables*: `GITLAB_TOKEN`, its protection matched to the branches |
| on GitLab the check or the MR comment does not go out (`403`) | the scope or the role of the project token is too small | a project token with the `api` + `write_repository` scopes, at least the Developer role |
| on GitLab "the checkout is SHALLOW" | the job gets a shallow checkout by default | `variables: GIT_DEPTH: "0"` |
| on GitLab the push probe fails | `origin` came with the job's built-in token, which cannot push | the `before_script` of the sample: `origin` from the job's own clone address, with `GITLAB_TOKEN` |
| on GitLab "unable to expand placeholder in path: none of the git remotes … correspond to the GITLAB_HOST" | the host of `origin` has another form than `GITLAB_HOST` (for example an added `:443`) — `glab` does not find the project | `origin` from the job's own clone address, only the credentials replaced (the `before_script` of the sample) |
| the scripts folder is not found | the framework is not installed into this checkout, or the layout is unusual | did step 3 of the pipeline run; override: `AS_SCRIPTS_DIR` |
| `00` stops: `centralized` but no `.ci/` | the project's `conventions.md` says centralized while the installation was isolated | re-run the installer with the centralized flags |
| Sonar is "green", but suspiciously so | a first analysis without a reference point — the gate of "new code" is empty (on the developer's machine the base scan closes this) | for the CI's PR analysis the "new code" setting of the server and the analysis of the main branch on the server; on the machine, whether the plugin's report mentions the base scan |
| the entry point returns `exit 2`: "the old settings layout of the framework" | the project uses the old layout: the framework's old `secrets/` folder without `.alespec-secrets/` — the scripts do not read the old place | the manual steps of the error message (renaming the folder, the lines of `.gitignore` and `permissions.deny`), or re-running `/as-project-setup` |
| `CE-PRE`: "STOP before starting the agent: a plugin instance is not set up", above it the `FAIL_FATAL` of an instance with the name of a missing secret | `plugin-run.py --preflight`: the secret of a `command` instance that runs in the CI (for example a `sonar-remote` or a `webhook`) is not bound into the `env:` block of the job, or is not set on the CI platform | the secret with the printed name on the CI platform (*Settings → Secrets and variables → Actions*), bound into the job (see [Sonar in the central CI](#sonar-in-the-central-ci)); if the instance is not meant for the CI: `skip_in_ci: true` (`./alespec plugin update <instance>`). For the `jira` transition instance the remedy is the token (and on Cloud the e-mail address) in the secret store, not `skip_in_ci`: that would also turn off the `after_create_pr` transition |
| `CE-PRE`: the `FAIL_FATAL` of a `sonar-remote` instance: the server is not reachable, or `401` | `SONAR_HOST_URL` (or the address in the config) is wrong, the runner cannot reach the server, or the token is wrong | the address and the network from the runner; the key, the organization and the rights of the token (a `404` is an error here); on Azure `AS_PR_ID` in the environment of the job |
| `CE-PRE`: "unknown anchor `<name>` in `.alespec-plugins/instance/<instance>/config.json`" | the config of an instance holds a misspelt or non-existent anchor name | fix it to the suggested anchor name (`./alespec plugin update <instance>`), commit and push onto the PR branch |
| `CE-PRE`: "the code is missing: `<code>`" | the code of the instance is not installed for the platform used in the CI | `install-plugin.sh <code> --path <project>` from the framework repository, commit and push — or delete or disable the instance |
| `exit 2` in `CE-PRE`: "`Trial deploy mode: sandbox`, but the hook … skeleton" | the `Trial deploy status` is `ready`, so the project states a trial target, but `.alespec-hooks/sandbox.sh` is still the installer's skeleton | fill in the hook (`/as-project-setup deploy`), or set the status back to `planned` (the hook is not built yet) or to `not-needed — <reason>` |
| `CE-PRE`: "`conventions.md` is in the old format … the PR round does not start, the agent does not run" (`exit 2`) | the format marker at the top of `conventions.md` is missing or older than what the installed framework expects — typically after a framework update in CI, before the project was carried over | on the developer's machine, on the PR branch: `/as-project-setup update` (one approval), then commit and push onto the PR branch — the PR round restarts |
| `CE-PRE`: a field of `conventions.md` is `undecided` (e.g. `PR submission`, `Skip PR validation if unchanged`) | the decision is still open, and the CI does not make up a value instead | decide the field with the printed command (`/as-project-setup review-and-merge`), commit, and run the PR round again |
| the report says "the trial deploy was skipped — the hook is not filled in" | the hook is a skeleton (`exit 3`), and the mode is not a trial target | fine if deliberate (`package-smoke` protects); otherwise fill in the hook |
| cycle resolution returns `exit 2` | the diff of the PR touches no `specs/cycle-*/` path — this is not an SDD cycle's PR | a manual hotfix or a change made outside SDD; the preflight of the next cycle warns about it too |

**The first question is always the same:** *which gate did the verdict come from?* The job log prints the exit code of the gate scripts, and the evidence is there in the cycle's `test-report/` folder, committed to the PR branch — on success and on failure alike. If something is "green but does not add up", look at the evidence, not at the job status.

---

**Related pages:** [The full alespec flow (00–09)](full-flow.md) · [Quality gates, decision log and review](quality-gates.md) · [The self-healing loops](self-healing-loops.md) · [conventions.md — Project conventions](conventions.md) · [Installation](installation.md) · [Agent-specific integration](platform-integration.md)
