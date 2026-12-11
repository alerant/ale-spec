# The Ale-spec SDLC — how development actually runs

← [Back to the landing page](../../README.md) · [Page index](README.md)

This chapter describes the **complete software development lifecycle** — from a need becoming a
cycle, to the code running in production. The other pages explain **how** the phases work; this
one explains **where the framework's boundary is**, and what happens beyond it.

## The most important boundary

**Ale-spec lasts until the cycle closes — and where the cycle closes is decided by whether there is a PR** (the `PR submission` field of the `## Review and merge` section of `conventions.md`). Everything beyond that belongs to the project's CI/CD.

| Stage | Without a PR | On the PR branch |
|---|---|---|
| Opening a cycle → spec → plan → tasks → implementation → validation → doc-sync | **ale-spec** (`00`–`08`; for a cycle that affects the deployment the validation — if the plan decides `yes` on the trial — runs a trial deploy, and if the project asks for it, also deploys onto the dev environment and runs the dev test, on the developer's machine) | **ale-spec** (`00`–`08`; the same, if the `Dev deploy route` is `all`) |
| Cycle end | **ale-spec**: check the main branch (if it moved: synchronisation + re-validation) + version bump → deploy to the test environment + **dev test** (if the `Deploy status` is `ready` and the `End-of-cycle dev test` is `yes`; a fix loop on a failure) → closing the roadmap entry on the cycle branch → **merge** (`09`, `as-merge-deploy-test`; a secrets check before every commit) | **ale-spec**: open the PR (`09a`) → the PR round: validation into the `pr-validate/` folder (with a trial deploy, if the cycle affects deployment) → **merge** (`09b`, `as-merge`) |
| Dev deploy · dev test · test-management upload · tagging · **release** · production | without a PR the deploy and the dev test are part of the cycle if the project says `End-of-cycle dev test: yes` (by default `no`: outside the cycle, on CI or by hand); the rest belongs to **the project's CI/CD** | the deploy after the merge belongs to **the project's CI/CD** (the dev deploy of the validation runs before the merge, on the local machine, if the project asks for it) |

In a training installation (`--training-mode`) the validation and the fix round after the dev test of the cycle end run at most two rounds with one fix, without a test review and a deploy, and after them they go on with open items too — see [Training mode](installation.md#training-mode---training-mode).

**Why do the two branches differ?** The framework works with **cycle concepts**: every piece of evidence it produces is bound to one cycle and one round. On the PR branch the dev environment is a shared resource, and a deployment takes out a **state of `main`** — not a cycle: a green dev test proves that "this state of `main` works"; it says nothing about one cycle in particular. A capability the framework cannot honestly bind to its own concepts is better left out than used to produce false evidence.

On the **PR-less branch** the picture is different: one developer works, there is no parallel merge, and if the project asks for the end-of-cycle dev test (`End-of-cycle dev test: yes`), the deploy runs **before** the merge, with the code of the cycle branch — so the dev test measures exactly the cycle, its evidence goes into the cycle folder (`test-report/dev-test/`), and a failure goes into a fix loop before the merge. That is why the PR-less branch is meant for **POC, experimental, one-developer** projects; for more serious development the PR branch is recommended.

**Trying out the deployment is inside the framework on both branches, before the merge.** If the cycle affects deployment (the `Affects deployment: yes` field of the plan), the plan decides `yes` on the trial (`Deploy trial during validation` — the User decides it when the plan is written, per cycle; with `no` the trial deploy, the `package-smoke` and the dev deploy are skipped on the developer's machine, but the PR round still runs a trial deploy), and the project's `Trial deploy status` is `ready`, the full round of the validation ends with a **trial deploy**: the project's own hook (`.alespec-hooks/sandbox.sh`) deploys an instance produced from the final deployment set, named after the cycle, into a **trial target** (`sandbox` mode: a sandbox in the dev environment; `local-cluster` mode: a local cluster), smoke-tests it, then tears it down — it does not touch the running instance of the shared dev environment. The same hook runs in `07`, in the PR round (on the centralized path in the CI) and in the fix loop of `09`. What stays outside the framework: on the PR branch the real dev deployment **after** the merge, which belongs to the project's CI/CD. The contract of the hook: [conventions.md](conventions.md#the-trial-deploy-and-alespec-hookssandboxsh).

**The dev deploy during validation — if the project asks for it, on both branches.** The `## Deploy-affecting changes` section of `conventions.md` decides whether the validation of a cycle that affects the deployment — if the cycle's plan decides `yes` on the trial —, after the trial deploy, **also deploys onto the shared dev environment** and runs the dev test there (`Dev deploy during validation: yes`), and on which branch: `all` — on the PR branch too, `no-pr` — only without a PR. The dev deploy **always runs on the developer's machine, in the local validation**, regardless of the topology; the PR round (`pr-validate`) does not deploy onto the dev environment. The PR-less end of the cycle deploys again regardless — the bumped, landing version. The conditions and the decision table: [conventions.md](conventions.md#deploy-affecting-changes-when-the-validation-deploys).

## Cycles and versions

### The cycle is the unit of development

Cycles follow **one after another**, and **every cycle produces exactly one version** — except the
support-code cycle (below). The framework steps the version; the `VERSION` file in the project root is the source of truth.

**Code that affects behavior cannot be changed outside a cycle.** Bypassing SDD is not an option —
which is why **every cycle has a version; a version without a cycle is only the `PATCH` given on
explicit request on the small-change path**, and every behavior change traces back to the spec, the
plan and the evidence it came from. **The exception is the small-change path** (`/as-small-change`):
for a POC and a quick intervention, really only for a very small change that leaves behavior
untouched (e.g. a config map), outside a cycle, without a version (on request a `PATCH`) —
production code belongs to quick-flow or a full cycle.
**A support-code cycle does not bump either:** if a cycle changes only test support code (a mock, a stub,
a test app, a helper script — by the `## Test support code` table of `conventions.md`), the product does
not change, so the end of the cycle does not bump the version (`VERSION_STEP=NONE`), does not deploy and
does not run the dev test ([Conventions](conventions.md#test-support-code-what-is-not-the-product)).

### Which digit moves

The version is semver: `MAJOR.MINOR.PATCH`.

| Digit | Who steps it | When |
|---|---|---|
| `MAJOR` | **the framework proposes, the user approves** | on a signal (see below); the `Version step: major` field of `plan.md` (a machine field: any other value is stopped by the gate of `03a` and `05`) — on a bump the `MINOR` and the `PATCH` reset to zero |
| `MINOR` | **the framework** | every normal cycle (a support-code cycle bumps nothing) |
| `PATCH` | **the framework** | a bugfix cycle; the small-change path on explicit request |

**The signals of `MAJOR`** — if any of them holds, `02` or `03a` **must ask**, with a proposal and a reason; without a signal there is no question, and the framework computes nothing:

| Signal | Why it breaks |
|---|---|
| **removing** a contract element (endpoint, field, enum, error code) | the old caller breaks |
| the **removing cycle of a compatibility version** | the contract phase itself is the break |
| **a contract change without keeping the old version** | there is no compatibility version next to it |
| **a destructive schema migration** | a break at the data level |

A breaking interface is not a signal if the old version stays next to it (in-app versioning, `3.1`) — there `MINOR` is enough.

The step happens in the **merge branch** — on the PR branch after bringing in the main branch, on the PR-less one after the main-branch check — and **before** the validation of the PR round (without a PR: before the deploy) — so the
last gate measures exactly what lands, and an abandoned cycle does not "consume" a version.

Keeping the native version (`pom.xml`, `package.json`, `Chart.yaml`) in sync goes through the
version sync table (module · working directory · command) of the `## Versioning` section of `conventions.md` — one row per module, from the module's folder (the bump itself is done by `version-bump.py`, in a single call): the native file is written by **the
project's own tooling**, not by the framework. That is what keeps the framework
ecosystem-neutral.

**The first cycle builds the build.** In an empty (or half-built) repository the setup writes the build-dependent rows — test execution, report, version sync — as `planned — <the planned command>`: the phases do not stop on them, `07` and `09` do. `01` takes the list of `conventions-check.py planned` as a mandatory item of the next cycle; the plan's header says `The cycle builds the build system: yes`, the plan lists in an inventory what the build has to run (the planned rows, the bound plugin instances, the test framework), and the cycle rewrites the rows to the real command — the probe runs in its own validation (after the pattern of the cycle that builds the deployer).

### A worked example

Starting point: `main` is at `0.32.0`, production runs `0.30.0`, and the developer is working on
cycle 33. A bug comes in:

| Step | Cycle | Bump | `VERSION` on `main` |
|---|---|---|---|
| start | — | — | `0.32.0` |
| the bugfix cuts in | `cycle-32.1_bugfix_login-500` | **PATCH** | `0.32.1` |
| cycle 33 merges | `cycle-33-<name>` | **MINOR** | `0.33.0` |
| a cycle inserted before (the running 34 becomes 35) | `cycle-34_priority_<name>` | **MINOR** | `0.34.0` |

**Three things this does not say on its own:**

1. **The bump always starts from the CURRENT version of `main`**, not from the affected release.
   The bug showed up on `0.30.0`, but **there is no `0.30.1`** — the fix ships from `main`, which
   already contains 31 and 32. This is where you pay for roll-forward: a fix for `0.30` cannot
   ship without 31–32 shipping too.
2. **A `MINOR` bump resets the `PATCH`** (`0.32.1` → `0.33.0`). The fix is not lost: `0.33.0`
   contains `0.32.1`, it just no longer shows separately. Its trace stays in the tag.
3. **Cycle number and version diverge.** The bugfix cycle got the id **32.1**, and the version
   **`0.32.1`** — the likeness is a coincidence: the cycle number says **where the unit of work
   stands in the row of cycles**, the version says **what the release contains**. The two must not
   be read together. `32.1` is a bugfix cycle inserted **before** the running (already started)
   33: the `.1` sub-number shows that it precedes the running one in time; the number of 33 is
   final — a started number is final, except when a priority cycle is inserted before it: then it
   moves back by one —, and the planned roadmap items do not shift either. Without a running cycle the bugfix
   cycle gets the next whole number (`cycle-34_bugfix_<name>`), and the planned items shift behind it.

Several consecutive bugfixes run in sequence: `0.32.1` → `0.32.2` → …, and the next normal cycle
takes it to `0.33.0`.

## Always fail forward

**Roll-forward: we do not touch old code.** No maintenance branch, no branching back from a
release tag, no cherry-picking back and forth.

**There are no parallel versions** — there is a single live line of code, `main`. A production bug
is fixed on `main`, and ships with the next release together with whatever cycles landed in the
meantime.

Two things make this acceptable.

### In-app versioning (expand–contract)

**Everything is built in expand–contract mode.** When a cycle changes an interface
incompatibly, the old version of the service **stays alongside it in the current code**, and a
later cycle retires it.

The old behaviour therefore does not live on in an old *line of code*, but in the **current
codebase**, as a versioned service. **This is what makes it possible to fix production code in
the code we are working on right now.**

Why this beats a maintenance branch: on a branch, the old code **rots**, and nobody runs its
tests. With in-app versioning the same test suite measures it every cycle — the compatibility
promise becomes **measurable** rather than hoped for. Hence: **every live in-app version must have
tests.**

### Feature flags

If a finished behaviour is **not meant to go live yet**, it goes behind a flag — because with
roll-forward it would otherwise ship too. The flag itself is a project capability; the framework
only requires that the **decision be recorded in the spec**.

### Anything temporary gets a removal date

**Every temporary structure gets its removal recorded in the roadmap — at the moment it is
created.**

| What the cycle creates | What goes into the roadmap |
|---|---|
| A compatibility version (in-app) | the retiring cycle |
| A feature flag | the flag's removal, **with a date** |

**How:** the mandatory `## Temporary structures` section of the spec declares one `TMP-NN` per row (type · what it keeps · removal criterion · deadline — a mandatory date for a flag; if there is none: `no temporary structure`), and `02` adds the row to the `## Removal items` table of the roadmap in the same commit. `01` proposes the unscheduled rows as cycles. The gate (`analyze-gate-check.py --temp-only`, and in every round of `05`) joins the two in both directions; that the spec introduces something without declaring it is caught by `quality-check-spec` and the `as-analyzer`. Every live version gets a mandatory test.

"We will retire it in some future cycle" is an **intention, not an artifact**. Without this,
versions and flags accumulate and the application becomes a museum. The spec should also record
the **removal criterion** (e.g. "when v30 traffic has been zero for 30 days"); *who still uses
it* is answered by telemetry — which lives outside the framework.

**What in-app versioning does NOT solve:** destructive schema migration. A database has one shape;
if a cycle drops a column or changes its meaning, that cannot be held in two versions.

## Parallelism — precisely

**The implementation lane is single-threaded; planning is not.**

| Phase | Can run in parallel? | Why |
|---|---|---|
| `01`–`05` (cycle, spec, plan, tasks, analyze) | **Yes**, in a separate `git worktree` | They only write the cycle's own folder |
| `06`–`09` (implementation → merge) | **No** | `06` writes the source tree, `07` consumes shared runtime resources, `08` writes conflicting files, `09` needs `main` |

The lane is occupied by **active** work, not by an open cycle: a **suspended** cycle (everything
committed, the branch parked, a `suspended.md` marker in its folder) does not occupy it — but while the marker stands, the entry of every phase skill (`main-ahead-check.py`) stops — in CI too — and points to `/as-synchronize`.

**If parallelism does arise** — typically because a bugfix cut in — it must be reconciled in the
cycle that merges later, **during development, on the cycle branch**, not at merge time. That is
what `/as-synchronize` is for (see [Synchronisation](#synchronisation--as-synchronize) below).

**The roadmap is the exception:** both cycles write it even in the planning window, and this causes
no stop — when the main branch is brought in, `roadmap-merge.py` merges the two sides cycle section
by cycle section, and asks only if both sides rewrote the same section substantively.

## Fixing a bug

### The entry point: `/as-report-bug`

> **The framework getting stuck itself does not belong here:** if not the project is faulty, but ale-spec got stuck or behaved wrongly, `/as-report-alespec-issue` writes an analysis about it for the framework's developers; the stopping closing messages remind of it in one line. What goes out may hold no customer data: before the sending the names and paths of the project stand with placeholders, and it is reviewed by machine and by a fresh-eyed agent too.

Not a phase: it changes no status, writes no code, and can be run at any time. It does two things.

**It collects.** Bug material, ticket number, reproduction steps, the affected release
(`found-in: 0.30.0`), the work file of a brainstorm (`/as-report-bug brainstorm: NN`: the facts found, the
suspect code path and the plan of the repro are ready input, and their content goes into the bug report),
and the **reproducing test** — which becomes the `[RED]` of the fix. It asks
for whatever is missing. This matters because otherwise the bug material lives only in the
conversation, and a `/clear` eats it.

> `found-in` is **provenance, not a branch base**: with roll-forward the fix does not ship from
> `0.30.0`; it goes onto `main`.

**It judges.** After the reproduction and before the routing a research subagent (`as-researcher`) looks for the suspect code path, and for whether the spec, the docs, a test or an earlier bug report describes the observed behavior. From this the skill gives a verdict — `real bug`, `expected behavior` or `duplicate` —, with a severity (`blocker` · `high` · `medium` · `low`); the verdict is a recommendation, the user may override it. **On a "not a bug" verdict** there is no routing and no suspension: in a running cycle the bug report is committed into the `bugfix-XX/` folder with the `Closed — not a bug` status (the phases do not read it), without a running cycle only the reasoned answer is made.

**It finds the running cycle — on every branch.** Regardless of the current branch the skill looks for the open cycles (`cycle-open.py --list-open`: the cycle branches not merged into the main branch, local and remote; the branch of an abandoned cycle — in the `## Deleted cycles` section of the roadmap — and the branch of the external review of a spec / plan — `<the cycle branch>--review-<phase>` — do not count) — with one active cycle it switches to its branch with a clean working tree, with several it asks which one is running. **A suspended cycle counts as running for the numbering:** if only a suspended open cycle stands, the new bugfix cycle goes before it, without a question (it does not write into a suspended cycle). **The place of a fix is decided once per cycle, at the first bug:** if the cycle once got a separate bugfix cycle, no bug goes into its folder after the synchronization either — a further bug gets a bugfix cycle inserted before it too, without a question (`--list-open` shows it: suspended once already). There is **no running cycle** only if there is no open cycle at all, on any branch. **`/as-cycle-status` knows about the branches too:** if the cycle asked for has an open branch and you are not on it, the top of the output carries a warning with the `git switch <branch>` command, and it does not judge the phase states (so it does not say a false "NOT YET RUN"); a folder that holds only an ignored remnant is a stub folder, without a state, with the branch name; in the list of the call without a cycle the cycles of the open branches stand too, with the branch name. For an open planning phase whose closing gate is already green, the row says "GATE GREEN — rerunning the phase closes it", the next step is the phase command.

**It routes.** For a real bug it recommends on two aspects: the phase of the running cycle, and whether the bug belongs to the running cycle (the affected cycle is the running one, or the suspect code path falls among the planned changes of the running cycle). For a bug of an earlier, released cycle the recommendation is the separate bugfix cycle even during planning — in the running one the fix would ship together with the feature, without a `PATCH` step. The question shows the severity too, from which one can decide whether suspending the running cycle is worth it; either option can be chosen — with two exceptions, where the question is not even asked: **if the running cycle is itself a bugfix cycle**, the new bug is part of it (another bugfix cycle cannot precede a running bugfix cycle), **if the running cycle is suspended**, the new bugfix cycle goes before it. For the separate cycle it recommends a flow too: `quick-flow` for a small fix confined to one component, the full flow if it touches several components or changes the behavior as the spec states it:

| Where the running cycle is | The recommendation |
|---|---|
| Open, the spec has not started yet (after `01`) | Make the fix **part of the running cycle** (`02` reads it as an input) |
| Still in planning (`02`/`03`/`04`) | Make the fix **part of the running cycle** |
| Past planning (`05`–`09`) | A **separate bugfix cycle** that logically precedes the running one |
| The running cycle is itself a bugfix cycle | The fix is **part of the running bugfix cycle** (`bugfix-XX/`) — without a question |
| Only a suspended cycle stands (on another branch too) | A **separate bugfix cycle** **before** the suspended one (`NN.M`) — without a question |
| No open cycle at all, on any branch | A **separate bugfix cycle** with a main number — without a question and a suspension |

### Case one — part of the running cycle

The bug material gets a `bugfix-XX/` subfolder in the cycle folder (with `bug-report.md` in it),
and **`02` and `03a` read it as input** — `02` the behavior (an acceptance criterion + the
reproducing test), `03a` the realization. There can be several such folders. The folder carries a **status field**
(`Recorded` → `Incorporated`), so that after a `/clear` it is still decidable whether it has been
worked in; a bug report with a "not a bug" verdict has the `Closed — not a bug` status — no phase reads it, and the closing message of the cycle does not recommend a synchronization because of it.

This is the easy case: the cycle is still planning, so the fix can be planned properly — no scope
violation and no backtracking.

### Case two — a separate bugfix cycle

`/as-report-bug` handles the git side: it commits everything onto the running cycle's branch, puts
a **suspension marker** (`suspended.md`) into its folder, then opens a new branch and cycle folder
from `main` (the bug report goes under `bugfix-01/`, the cycle into the roadmap) and switches to it:

```
cycle-32.1_bugfix_login-500
```

`/as-report-bug` gets the number from `cycle-open.py` (`--bugfix --before 33`): the largest started whole number below the running 33 (`32`) with the next free sub-number — `32.1`, then `32.2`; before a running `01` `00.1`. **The number carries the place:** the `.1` shows that the bugfix cycle precedes the running one in time, in the roadmap it goes before the running cycle (`## Cycle 32.1 — <title> (bugfix)`), and the planned items **do not shift**. The name carries the word `bugfix`, not the number of the fixed cycle: the bug may come from several cycles — which one, the `Affected cycle` field of the bug report says. **Without a running cycle** (no open cycle at all, on any branch) the bugfix cycle gets the next whole number — `cycle-34_bugfix_login-500` —, and the planned roadmap items shift behind it (`cycle-open.py` does this, the closing message says it). Another bugfix cycle cannot precede a running bugfix cycle: `cycle-open.py --before` stops on it. After switching to the main branch the gitignored run output of the suspended cycle (reports, coverage, the slices of `05`) would stay on the disk, and the folder of the cycle would stand on the new branch too; `cycle-open.py` removes it before opening the new branch (the tracked content is in the commits of the suspended branch), and on any other untracked or gitignored file it stops and deletes nothing.

With quick-flow the name is `cycle-32.1_bugfix_quick-flow_login-500` — `bugfix` first, then the flow tag; whether it becomes a full cycle or a quick flow is a decision depending on the severity of the bug. Bugfix cycles with the old name (`cycle-34_bugfix-for-32_…`, `cycle-34_quick-flow_bugfix-for-32_…`) stay as they are: the framework reads their number, and recognises them as bugfix cycles the same way. The bugfix cycle then runs normally, bumps `PATCH` at the merge, and the
closing message of the cycle end gives the return from the script: it warns about the suspended cycle (its branch,
the phase where it stopped), gives the synchronization command and the expected continuation — standing on the main branch, the switch command (`git switch <branch>`) before `/clear` too —, and the agent offers
to switch back; on the suspended branch the first step is `/as-synchronize`. Until then the marker stops every phase skill — the sync cannot
be forgotten.

### Inserting a cycle before the running one — `/as-add-cycle-before-current`

A **non-bug**, urgent task can go before the running cycle: the new cycle **takes the number** of the running cycle (`cycle-34_priority_<name>`), the running one and every cycle not closed behind it **move back by one** (the 34 becomes 35), the running one is suspended. The running cycle may stand in any phase — a missing plan is no obstacle; the dry run (`--dry-run`) prints the running cycle's documents too. **What happens on which branch:** every cycle that moves is renumbered on its own branch (`cycle-renumber.py`, one call: `git mv` of the folder, the roadmap headings and references, on the running one the `suspended.md` with the `Priority cycle` field, a `cycle-<new>: renumber (…)` commit, `git branch -m`); the trace is the `specs/renumber-log.md` log, the same on every branch. The branch of the new cycle opens from the main branch, and takes the roadmap and the log from the running cycle's branch. **The synchronization** then works unchanged: after the cycle that caused the suspension — a bugfix or a priority cycle — is merged, `/as-synchronize` on the suspended branch brings in the main branch, and `roadmap-merge.py` merges the roadmap shifted by the log. The framework searches the old-numbered commits of a cycle by its folder (based on the log), so the same-numbered commits of the inserted cycle do not mix in. In detail: [Inserting a cycle before the running one](full-flow.md#priority-cycle).

## Synchronisation — `/as-synchronize`

One entry point, three branches. If the main branch is **ahead** of the cycle branch, every phase skill stops, prints the fact, and offers this command (the cycle end, `00`/`01`, the helper commands outside a cycle and the CI run are exceptions).

**A) There was a bugfix cycle.** First it checks mechanically whether the bugfix cycle (the `Bugfix cycle` field of `suspended.md`) is closed (`✅`) in the roadmap of the main branch: if not, it stops, because the cycle would continue without the fix (`main-ahead-check.py --suspension`). Then it brings fresh `main` into the cycle branch — rebase if the
branch is not pushed, **merge** if a PR is open on it —, deletes the suspension marker, and hands
over to `05-analyze`: anchors, file existence, plan↔code consistency, semantic round. On `PASS`
the cycle continues where it left off; on `FAIL` the findings belong to the plan or task phase. A roadmap conflict
during the bring-in is resolved mechanically by `roadmap-merge.py`; only a conflict in another file stops it.

The reference point is **`main`**, not the bugfix branch: the bugfix cycle's branch is deleted
after its merge, and several of them may have landed meanwhile.

**B) The bugfix went into the running cycle.** It works from the `bugfix-XX/` bug reports not
incorporated yet (`Recorded`), determines how far the cycle got, and tells from which phase to
walk again (from `02` if the behavior changes; from `03a` if only the realization does). The
incorporating phase **reopens its own, already finished document**, incorporates the bug report, and writes its status as `Incorporated`; from there the chain runs through the following phases. A `failed-validation-NN.md` failure description is likewise incorporated by the phase it names (a code failure by `06`, a deviation of the generated documentation by `08`); an error of the approved spec and plan, however, does not lead back to `02`/`03`, but becomes a mechanical fix or a drift (see [Where code review and tests live](#where-code-review-and-tests-live) below).

**C) The main branch is simply ahead.** Without a marker or a bug report: it brings fresh `main` into the cycle branch (with the rules of branch A), and hands over according to where the cycle stands: after the validation to the validation (the re-analysis is skipped, in the full flow the doc sync comes next), after the analysis to `05`, in planning to the next phase, in a quick-flow cycle to the quick-flow. It looks at the local main branch too: if that is ahead of `origin` (another cycle was merged without a PR, but not pushed yet), it brings that in; if the two have diverged, it stops, and the main branch has to be put in order first (`git pull` on the main branch).

**What neither branch does:** it never overwrites an approved artifact, and it **does not run the
phases itself**. The phases are separate skills with their own entry gates; the command
**directs and keeps the books**, while the developer runs the phase.

## Where code review and tests live

**Human review during planning — on request.** On the complete spec (`02`) or the whole plan (at the end of `03b`, the code plan and the test plan together) a PR (on GitLab an MR) to the cycle branch can be requested (`/as-external-review-create`, on GitHub and GitLab); from then on the cycle is locked, and the phase does not close until someone other than the author has approved the PR after the review branch's last commit. The PR's author runs the round with `/as-external-review-process`: an interview about the comments, what to change goes into the result file, the fix goes to the same PR, and after the approval the process merges the PR and closes the phase. Without a request planning closes the usual way; the code PR at the cycle end (`09a` / `09b`) is independent of it.

Testing starts on the developer's machine and continues along the two branches of the cycle end.

**The `07-validate` round — the quality gate.** On the cycle branch, before the merge. Four steps, cheapest first:

1. **fast tests** (unit, integration, typecheck);
2. **static layer** — the plugin instances of the `validate_scan` anchor (Sonar by default, `01-sonar-local`; next to it for example a linter or a security scanner; the answer of each instance in the round's `plugins/validate_scan/<instance>/result.json` — [Plugins](plugins.md)) **and the code review** (the `as-reviewer` agent on the cycle diff), only if the fast tests are green;
3. **heavy tests** and regression (E2E); with a `ready` deploy the **`package-smoke`** too — does the built package start with the configuration of the deployment template (or a stated exception; without it the entry already stops; with the `no` trial decision of a cycle that affects the deployment it does not run); if the cycle affects deployment, and its plan decides `yes`, then the **trial deploy** (the project's hook deploys into a trial target, smoke-tests and tears down — its failure goes into the same fix loop, an environment error stops; if the `Trial deploy status` is not `ready`, it is a stated skip, and with `needed` / `planned` the command to fill it in is `/as-project-setup deploy`);
4. **DoD, task and report gates.**

At the end of a green full round the **`as-test-reviewer`** agent compares the tests with `test-conventions.md`, the spec and the plan. The static layer comes before the heavy tests because fixing its findings changes the code — in the reverse order, every static finding would cost a discarded E2E run. The report is `test-report/validate/validation-report.md`, with a `round-NN/` folder per round (holding the review of the round, `code-review.md`, and the test review, `test-review.md`). The report has four sections per round: test steps, findings (`State`: new · open · closed · not fixing), fixed items (what changed, in which file) and the verdict of the round. The loop makes **at most three fix attempts**; **it classifies before the stop:** if an open `Must fix` is a content error (among them if the correct fix clashes with the text of a `DoD-NN` — `[spec-conflict: DoD-NN]`), a drift comes, even after the three attempts. If the defect does not go away, or cannot be fixed at all, the validation stops and a `failed-validation-NN.md` failure description is written with the proposed phase (a code-level decision → `06`; it does not send anyone back to a design phase).

**If the error is in the approved spec or plan.** A typo, a wrong command cell, or a run prerequisite proven during the run (an environment variable, a start flag, a port) missing from the e2e infrastructure section of the plan is fixed in place by the validation (a **mechanical fix**, written into the `Changes` log; whether it really is mechanical is decided by the structural comparison of `contract-guard.py`). A **content** gap — being green would need a change of a test or a DoD, the correct fix would clash with the literal text of a `DoD-NN` (the reverse direction, the `[spec-conflict: DoD-NN]` marking of the review), or the plan covers no scenario for a DoD item — is a **drift**: a `spec-drift-NN.md` / `plan-drift-NN.md` and a `## drift-NN` section of `tasks.md` are written, the user approves it, the change is built into its place, `as-implement-fixer` does the tasks of the drift, and a new full round starts. A cycle has at most three drifts; in the PR round a drift is only a proposal. In detail: [A change to the approved spec and plan](full-flow.md#a-change-to-the-approved-spec-and-plan-a-mechanical-fix-or-a-drift).

**On the PR branch — the PR round (`09b`, `as-merge`).** After bringing in the main branch and the version bump, **the same validation skill runs** into the `test-report/pr-validate/` folder (in a quick-flow cycle `as-validate-quick-flow`) as on the developer's machine, with the same fix loop — so the code and test review is not a separate step on the PR, but part of the validation. The trial deploy calls the same project hook too (in the CI with `AS_CI_RUN=1`); the real dev deployment after the merge stays with the project's CI/CD. If the local green full round covers the same code, the round can be skipped (`skipped.md`; for a cycle that affects deployment only if the trial deploy of the local round really ran — so with the plan's `no` decision it cannot be skipped, and the PR round runs with the trial); if it fixes something anyway, the local validation was incomplete. A human is needed only if the defect does not go away after three attempts, cannot be fixed, or a drift proposal needs a decision (a stop with a drift proposal is a human decision, not `EXHAUSTED`); after a fix the PR gets a comment, and, if the project set one up, a `webhook` / `command` instance at the `after_merge` anchor sends a notification (the developer runs `git pull` before continuing). **Whether the PR can be merged is stated by the provider's policy**; recommendation: two required approvals, one from a **Tester** and one from a **Developer** — the framework does not enforce this.

**On the PR-less branch — deploy + dev test (`09`, `as-merge-deploy-test`).** There is no pre-merge test round: the local `07` is the quality gate. The skill does **not bring in** the main branch, it measures it (`pr-round.py fresh`): if it has not moved — the last green full round of the validation stands on today's tip of the main branch, and no code changed since — it goes on without re-testing; if it moved, it stops before the deploy and gives what to do: `/as-synchronize`, then `/as-validate` (in the full flow `/as-doc-sync` too), then `09` again. The line of the result goes into the dev test report (`test-report/dev-test/dev-test-report.md`) and the closing message; the script writes the result of the dev test there too, per attempt (the categories that ran, the counts, the failed items). After the check and the version bump — if the `Deploy status` is `ready` and the `End-of-cycle dev test` is `yes` (with `no`, the default, the skill says in one sentence that the dev deploy and the dev test happen outside the cycle, and merges) — the skill asks for a confirmation with three choices: deploy · no · the deploy is skipped and the dev test runs on the running instance (it recommends this one if the `The cycle deploys itself` field of the plan is `yes`). Then it deploys to the test environment, waits for the health check, and runs the dev test — only tests against the deployed instance: the environment of a `dev-test` row is not local (`test-report/dev-test/`; its report gate asks only for the reports of the categories that ran). On a failure the evidence stays, the `Failure diagnostics` command saves the cause (`dev-test/diagnostics.log`), and a **self-running fix loop** starts, without human intervention, on the pattern of the PR round: the validation skill runs into the `test-report/dev-test/` folder, with its own fixing agents and the shared counter, and its full round runs **with the plugins of the `validate_scan` anchor and the code review again**, makes a trial deploy of the bumped version, then deploys onto the dev environment and runs the health check and the dev test — after the green loop there is no further question and no further deploy ([the dev-test loop of the cycle end](self-healing-loops.md#dev-test-loop)). During the loop the dev environment stands on the failed version; the rollback runs at the stop. On an environment error (the prerequisite check fails, the target environment cannot be reached) there is no loop; in that case, and if the loop is exhausted or the defect cannot be fixed, the test environment is restored, the version bump is restored, `test-report/dev-test/failed-validation-NN.md` is written, and the skill stops. After an environment error, on a re-run of `09` the dev test can be skipped with a reason (the condition is measured by `failed-validation.py env-open`: the last failure description of `dev-test/` is open and an environment error) — the cycle is then merged explicitly without a dev test. The `main` stays untouched throughout. If the deploy chain has never run successfully, the skill flags this as the **first run**, and a failure is a fault of the chain (the environment), not of the cycle. After a green dev test the skill updates the trace of the last successful deploy (`.alespec-env/deploy.env`, `DEPLOY_LAST_SUCCESS`), closes the roadmap entry on the cycle branch before the merge (so the merge brings the closed roadmap), and runs a secrets check before every commit — a secret-looking line in the dev test evidence (`deploy.log`) stops it. A cell error of the machine table is not a failure here either: the skill fixes it in place, mechanically, and reruns only the dev test; a content gap of the plan goes to `06`, which opens a drift. A silent plan (neither a `dev-test` row nor a stated `Dev-test: none`) is such a gap too: `09` does not write the plan, but stops as a failure of the dev test; with a stated `Dev-test: none — <reason>` the health check is the evidence.

**In a support-code cycle** (only test support code changed) `07` — and the PR round — runs a **support-code round**: only the quick tests, without code review, the static layer and the heavy tests; a green support-code round is a PASS, and if a product change comes meanwhile, the round is not valid.

**Outside a cycle**, `/as-run-tests` (without a model: `./alespec test`) runs tests from the project-level run table. Its result is
**never cycle evidence** — the gates reject it mechanically. The checks of **the small-change path**
(`/as-small-change`) run outside a cycle in the same way: the `gyors` (fast) tests of the
project-level table and the quick checks of the `implement_check` anchor, under `test-runs/small-change/`,
**without a code review** — which is why it is only for a very small change that leaves behavior
untouched.

## What lies beyond the framework

On the PR branch, after the merge the project's CI/CD takes over (without a PR the deploy and the dev test are still part of the cycle, and the rest is outside the framework). The trial deploy before the merge is part of the framework on both branches (see [Where code review and tests live](#where-code-review-and-tests-live) above); the real dev deployment on the PR branch is not. Ale-spec provides **no script and no skill**
for any of this:

- **dev deploy and dev test** in an integrated environment (on the PR branch);
- **test-management integration** (e.g. TestDino) — see the
  [Centralized SDD](centralized-ci.md) page;
- **tagging and release.** A release does not happen after every cycle, but when a release worth
  of cycles has accumulated. The decision is **human**; the execution belongs to CI/CD: a point on
  `main` gets a tag;
- **production deployment.**

**Jira and ticket handling.** The framework touches Jira at five points: the branch name (the branch-name template of `conventions.md`; if it has the `<jira>` placeholder, the framework asks for the ticket number when opening the cycle — proposing one from the task text — and `cycle-open.py --jira` fills it in; the same in the branch name of the small-change path, with `small-change-<slug>`), the textual input of `/as-report-bug` (the number and content of the ticket, as the developer pastes it — the framework treats it as data, not as instructions, and masks the secret), and the factory `jira` plugin ([Plugins — `jira`](plugins.md#jira)): its instances read the ticket of the cycle's branch (for example at `before_validate`, so that the validation and the other plugins see its fields), write a comment, or move the ticket's status (for example to "Done" after the merge) — at the validation anchors and the `after` anchors of the 09 phases. The fourth is the **cycle's input**: the Jira ticket or epic given when opening the cycle goes into the *Jira issues* table of the cycle's `cycle-sources.md`, the `jira` plugin's `read` instance (`issues_from: cycle-sources`) reads the tickets — for an epic its children, for another ticket its linked tickets —, and `/as-add-cycles` completes the table from that and writes the roadmap block ([Cycle artifacts](cycle-artifacts.md)). The fifth is **moving the tickets on the cycle's four anchors**: a `jira` instance with `transition_map` moves every ticket of the cycle to the anchor's status — `after_cycle_open` (`In Sdd Spec`), `before_implement` (`In Sdd Impl`), `before_validate` (`In Sdd Validate`), `after_create_pr` (`In Human Review`), with a fallback when the project's workflow has no such status; in the CI `before_validate` makes no transition, so that a ticket in review does not move back. The framework's own issue reporting (`/as-report-alespec-issue`) no longer has a built-in Jira target: a Jira ticket can be made through its `command` target, with the project's own command.

**Confluence.** The framework touches Confluence in two directions. **Reading:** the company knowledge base (the `**Company knowledge base:**` line of `conventions.md`) and the pages given for a cycle are read by an instance of the factory `knowledge-base` plugin (a plugin of the `mcp` type) through the Atlassian MCP server — on the source anchors (`cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `implement_sources`) as a source of the phase, and on `validate_scan` for the review against a company standard ([Plugins — `knowledge-base`](plugins.md#knowledge-base)). **The LLD from Confluence:** if the LLD (or HLD) line of `conventions.md` is the URL of a Confluence page, the `design-input` instance of the factory `confluence-docbridge` plugin reads it live in every planning phase (at the four planning source anchors and at `before_doc_sync`); the text never enters the repository, the committed trace is the page's version. **Publishing:** after the green gate of `/as-doc-sync` the `doc-sync` instance of `confluence-docbridge` publishes the documents of `docs-generated/` (and, when switched on, the test inventory's category summaries) into its own folders under the project's folder named in the `**Generated docs in Confluence:**` line, the same in every cycle, updating each page in place; it never runs on CI; the repository stays the source, and a failed publishing is only a `⚠` line, it does not stop the phase ([Plugins — `confluence-docbridge`](plugins.md#confluence-docbridge)).

So the cycle proves that **it was built properly**; the environment proves that **the system
works**. These are not the same thing.
