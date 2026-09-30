# The Ale-spec SDLC — how development actually runs

← [Back to the landing page](../../README.md) · [Page index](README.md)

This chapter describes the **complete software development lifecycle** — from a need becoming a
cycle, to the code running in production. The other pages explain **how** the phases work; this
one explains **where the framework's boundary is**, and what happens beyond it.

## 1. The most important boundary

**Ale-spec ends at the PR merge.** Everything beyond that belongs to the project's CI/CD.

| Stage | Who does it |
|---|---|
| Opening a cycle → spec → plan → tasks → implementation → validation → doc-sync → **merge** | **ale-spec** (`00`–`09`) |
| Dev deploy · dev test · test-management upload · tagging · **release** · production | **the project's CI/CD** |

This is a decision, not a gap. The framework works with **cycle concepts**: every piece of
evidence it produces is bound to one cycle and one round. The dev environment, however, is a
shared resource, and a deployment takes out a **state of `main`** — not a cycle. A green dev test
proves that "this state of `main` works"; it says nothing about one cycle in particular. A
capability the framework cannot honestly bind to its own concepts is better left out than used to
produce false evidence.

## 2. Cycles and versions

### 2.1 The cycle is the unit of development

Cycles follow **one after another**, and **every cycle produces exactly one version**. The
framework steps the version; the `VERSION` file in the project root is the source of truth.

**Code cannot be changed outside a cycle.** Bypassing SDD is not an option — which is why **every
production version has a cycle behind it**, and every change traces back to the spec, the plan and
the evidence it came from.

### 2.2 Which digit moves

The version is semver: `MAJOR.MINOR.PATCH`.

| Digit | Who steps it | When |
|---|---|---|
| `MAJOR` | **the framework proposes, the user approves** | on a signal (see below); the `Version step: major` field of `plan.md` — on a bump the `MINOR` and the `PATCH` reset to zero |
| `MINOR` | **the framework** | every normal cycle |
| `PATCH` | **the framework** | a bugfix cycle |

**The signals of `MAJOR`** — if any of them holds, `02` or `03a` **must ask**, with a proposal and a reason; without a signal there is no question, and the framework computes nothing:

| Signal | Why it breaks |
|---|---|
| **removing** a contract element (endpoint, field, enum, error code) | the old caller breaks |
| the **removing cycle of a compatibility version** | the contract phase itself is the break |
| **a contract change without keeping the old version** | there is no compatibility version next to it |
| **a destructive schema migration** | a break at the data level |

A breaking interface is not a signal if the old version stays next to it (in-app versioning, `3.1`) — there `MINOR` is enough.

The step happens in the **merge branch**, **before** the post-merge test round (`VP2`) — so the
last gate measures exactly what lands, and an abandoned cycle does not "consume" a version.

Keeping the native version (`pom.xml`, `package.json`, `Chart.yaml`) in sync goes through the
optional `Version sync command` field of the `## Versioning` section of `conventions.md` (the bump itself is done by `version-bump.py`, in a single call): the native file is written by **the
project's own tooling**, not by the framework. That is what keeps the framework
ecosystem-neutral.

### 2.3 A worked example

Starting point: `main` is at `0.32.0`, production runs `0.30.0`, and the developer is working on
cycle 33. A bug comes in:

| Step | Cycle | Bump | `VERSION` on `main` |
|---|---|---|---|
| start | — | — | `0.32.0` |
| the bugfix cuts in | `cycle-34_bugfix-for-32` | **PATCH** | `0.32.1` |
| cycle 33 merges | `cycle-33-<name>` | **MINOR** | `0.33.0` |

**Three things this does not say on its own:**

1. **The bump always starts from the CURRENT version of `main`**, not from the affected release.
   The bug showed up on `0.30.0`, but **there is no `0.30.1`** — the fix ships from `main`, which
   already contains 31 and 32. This is where you pay for roll-forward: a fix for `0.30` cannot
   ship without 31–32 shipping too.
2. **A `MINOR` bump resets the `PATCH`** (`0.32.1` → `0.33.0`). The fix is not lost: `0.33.0`
   contains `0.32.1`, it just no longer shows separately. Its trace stays in the tag.
3. **Cycle number and version diverge.** The bugfix cycle got number **34** but version
   **`0.32.1`**. The cycle number says **which unit of work**; the version says **what the release
   contains**. The two must not be read together.

Several consecutive bugfixes run in sequence: `0.32.1` → `0.32.2` → …, and the next normal cycle
takes it to `0.33.0`.

## 3. Always fail forward

**Roll-forward: we do not touch old code.** No maintenance branch, no branching back from a
release tag, no cherry-picking back and forth.

**There are no parallel versions** — there is a single live line of code, `main`. A production bug
is fixed on `main`, and ships with the next release together with whatever cycles landed in the
meantime.

Two things make this acceptable.

### 3.1 In-app versioning (expand–contract)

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

### 3.2 Feature flags

If a finished behaviour is **not meant to go live yet**, it goes behind a flag — because with
roll-forward it would otherwise ship too. The flag itself is a project capability; the framework
only requires that the **decision be recorded in the spec**.

### 3.3 Anything temporary gets a removal date

**Every temporary structure gets its removal recorded in the roadmap — at the moment it is
created.**

| What the cycle creates | What goes into the roadmap |
|---|---|
| A compatibility version (in-app) | the retiring cycle |
| A feature flag | the flag's removal, **with a date** |

**How (L16-D29/L16-D30):** the mandatory `## Temporary structures` section of the spec declares one `TMP-NN` per row (type · what it keeps · removal criterion · deadline — a mandatory date for a flag; if there is none: `no temporary structure`), and `02` adds the row to the `## Removal items` table of the roadmap in the same commit. `01` proposes the unscheduled rows as cycles. The gate (`analyze-gate-check.py --temp-only`, and in every round of `05`) joins the two in both directions; that the spec introduces something without declaring it is caught by `quality-check-spec` and the `analyzer`. Every live version gets a mandatory test.

"We will retire it in some future cycle" is an **intention, not an artifact**. Without this,
versions and flags accumulate and the application becomes a museum. The spec should also record
the **removal criterion** (e.g. "when v30 traffic has been zero for 30 days"); *who still uses
it* is answered by telemetry — which lives outside the framework.

**What in-app versioning does NOT solve:** destructive schema migration. A database has one shape;
if a cycle drops a column or changes its meaning, that cannot be held in two versions.

## 4. Parallelism — precisely

**The implementation lane is single-threaded; planning is not.**

| Phase | Can run in parallel? | Why |
|---|---|---|
| `01`–`05` (cycle, spec, plan, tasks, analyze) | **Yes**, in a separate `git worktree` | They only write the cycle's own folder |
| `06`–`09` (implementation → merge) | **No** | `06` writes the source tree, `07` consumes shared runtime resources, `08` writes conflicting files, `09` needs `main` |

The lane is occupied by **active** work, not by an open cycle: a **suspended** cycle (everything
committed, the branch parked, a `suspended.md` marker in its folder) does not occupy it — but while the marker stands, every phase skill stops and points to `/as-synchronize-cycle`.

**If parallelism does arise** — typically because a bugfix cut in — it must be reconciled in the
cycle that merges later, **during development, on the cycle branch**, not at merge time. That is
what `/as-synchronize-cycle` is for (section 6).

## 5. Fixing a bug

### 5.1 The entry point: `/as-report-bug`

Not a phase: it changes no status, writes no code, and can be run at any time. It does two things.

**It collects.** Bug material, ticket number, reproduction steps, the affected release
(`found-in: 0.30.0`), and the **reproducing test** — which becomes the `[RED]` of the fix. It asks
for whatever is missing. This matters because otherwise the bug material lives only in the
conversation, and a `/clear` eats it.

> `found-in` is **provenance, not a branch base**: with roll-forward the fix does not ship from
> `0.30.0`; it goes onto `main`.

**It routes.** It recommends based on where the running cycle stands — but either option can
always be chosen:

| Where the running cycle is | The recommendation |
|---|---|
| Still in planning (`02`/`03`/`04`) | Make the fix **part of the running cycle** |
| Past planning (`05`–`09`) | A **separate bugfix cycle** that logically precedes the running one |

### 5.2 Case one — part of the running cycle

The bug material gets a `bugfix-XX/` subfolder in the cycle folder (with `bug-report.md` in it),
and **`02` and `03a` read it as input** — `02` the behavior (an acceptance criterion + the
reproducing test), `03a` the realization. There can be several such folders. The folder carries a **status field**
(`Recorded` → `Incorporated`), so that after a `/clear` it is still decidable whether it has been
worked in.

This is the easy case: the cycle is still planning, so the fix can be planned properly — no scope
violation and no backtracking.

### 5.3 Case two — a separate bugfix cycle

`/as-report-bug` handles the git side: it commits everything onto the running cycle's branch, puts
a **suspension marker** (`suspended.md`) into its folder, then opens a new branch and cycle folder
from `main` (the bug report goes under `bugfix-01/`, the cycle into the roadmap) and switches to it:

```
cycle-34_bugfix-for-32_login-500
```

The number is a fresh cycle number; the `bugfix-for-32` tag says whose code was at fault. The
"logically precedes" information is not carried by the number, but by the fact that it **lands on
`main` first**.

With quick-flow the name is `cycle-34_quick-flow_bugfix-for-32_login-500` — the flow tag first,
then the bugfix tag. The bugfix cycle then runs normally, bumps `PATCH` at the merge, and the
closing message of the cycle end states the return: back to the suspended branch, where the first
step is `/as-synchronize-cycle`. Until then the marker stops every phase skill — the sync cannot
be forgotten.

## 6. Synchronisation — `/as-synchronize-cycle`

One entry point, two branches.

**A) There was a bugfix cycle.** It brings fresh `main` into the cycle branch — rebase if the
branch is not pushed, **merge** if a PR is open on it —, deletes the suspension marker, and hands
over to `05-analyze`: anchors, file existence, plan↔code consistency, semantic round. On `PASS`
the cycle continues where it left off; on `FAIL` the findings belong to the plan or task phase.

The reference point is **`main`**, not the bugfix branch: the bugfix cycle's branch is deleted
after its merge, and several of them may have landed meanwhile.

**B) The bugfix went into the running cycle.** It works from the `bugfix-XX/` bug reports not
incorporated yet (`Recorded`), determines how far the cycle got, and tells from which phase to
walk again (from `02` if the behavior changes; from `03a` if only the realization does). The
incorporating phase writes the status of the bug report as `Incorporated`.

**What neither branch does:** it never overwrites an approved artifact, and it **does not run the
phases itself**. The phases are separate skills with their own entry gates; the command
**directs and keeps the books**, while the developer runs the phase.

## 7. Where code review and tests live

The framework knows **two verification points**.

**`VP1` — the `07-validate` round.** On the cycle branch, before the merge. Four steps, cheapest
first:

1. **fast tests** (unit, integration, typecheck);
2. **static layer** — Sonar **and code review** (the `reviewer` agent on the cycle diff), only if
   the fast tests are green;
3. **heavy tests** and regression (E2E);
4. **DoD, task and report gates.**

The static layer comes before the heavy tests because fixing its findings changes the code — in
the reverse order, every static finding would cost a discarded E2E run. A failure in any step
fails the round and starts a self-healing loop.

**`VP2` — the post-merge round.** After bringing in fresh `main`, but still **before** getting
onto the main branch: tests and Sonar on the state merged with `main`. On failure `main` stays
untouched. **This is the last gate**, and the cycle closes with it.

**In PR mode** the review runs twice: the `07` round on the cycle branch (`code-review.md`), and
once more on the PR in CI (`ci-code-review.md`). Neither overwrites the other.

**Outside a cycle**, `/as-run-tests` runs tests from the project-level run table. Its result is
**never cycle evidence** — the gates reject it mechanically.

## 8. What lies beyond the framework

After the merge, the project's CI/CD takes over. Ale-spec provides **no script and no skill**
for any of this:

- **dev deploy and dev test** in an integrated environment;
- **test-management integration** (e.g. TestDino) — see the
  [Centralized SDD](centralized-ci.md) page;
- **tagging and release.** A release does not happen after every cycle, but when a release worth
  of cycles has accumulated. The decision is **human**; the execution belongs to CI/CD: a point on
  `main` gets a tag;
- **production deployment.**

So the cycle proves that **it was built properly**; the environment proves that **the system
works**. These are not the same thing.
