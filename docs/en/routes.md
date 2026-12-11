# Full cycle vs quick flow

← [Back to the main page](../../README.md) · [Page index](README.md)

The user has **two routes**; the weight of the task decides which one fits:

1. **The full alespec flow (phases 00–09)** — for larger, more complex developments. Separate `spec.md` → `plan.md` → `tasks.md` documents, with cross-phase `analyze`, `validate`, `doc-sync` and `review` quality gates and self-healing loops. On an empty project it starts with the `00-project-setup` skill, for a new cycle with `01-add-cycles`. The rest of this README describes this route.

2. **The simplified (lightweight) flow** — for small, well-bounded tasks that can be solved in 3-4 steps (e.g. **assembling a configuration**, **writing a simpler script**, a minor fix (for a bug, `/as-report-bug` first)). A single three-phase recipe: `spec-plan.md` → `tasks.md` → implementation, in the `/as-quick-flow` skill. Both artifacts carry a **status field**, so the phase boundary is a committed fact (`/as-cycle-status` reads it from there too). There is no separate plan/as-analyze/as-validate/as-doc-sync phase; it calls the optional agents (`as-researcher`, `as-analyzer`, `as-reviewer`) only when they genuinely help.

**How to decide?**

| Characteristic | Simplified flow | Full alespec flow |
|---|---|---|
| Typical task | configuration, simple script, minor fix (for a bug, `/as-report-bug` first) | new feature, several components, complex logic |
| Size | solvable in 3-4 steps | self-contained, vertically sliceable cycle(s) |
| Documents | `spec-plan.md` + `tasks.md` (both with a status field) | `spec.md` + `plan.md` + `tasks.md` |
| Quality gates | inline + optional agents | `analyze` / `validate` / `doc-sync` / `review` loops |
| Entry point | `/as-quick-flow` | `/as-project-setup` / `/as-add-cycles` |
| The project's first cycle | cannot be (nor a bugfix cycle) | always this — its `08` makes the generated documentation and the test inventory |
| Generated documentation, test inventory | narrow doc-sync after the validation; adds nothing to the inventory (its own tests in the Testmo `automated` folder) | `08-doc-sync`; the new tests become inventory items |
| An urgent task before the running cycle | `/as-add-cycle-before-current` (with quick-flow) | `/as-add-cycle-before-current` (with the full flow) — [inserting a cycle before the running one](full-flow.md#priority-cycle) |

The two routes are **interchangeable**: if during the simplified flow it turns out that the task outgrows it (more code to write, several components, complex design), the skill stops the work and **redirects to the full process** (`01-add-cycles`). And the other way round: `01-add-cycles` and `03a-write-code-plan` will flag it if the task is too simple for a full cycle, and suggest the simplified flow.

**What is neither route: the small-change path (`/as-small-change`).** For a POC and a quick intervention, **really only for a very small change that leaves behavior untouched** (e.g. rewriting a config map) — a crutch, not a quality route. It goes outside a cycle, without a spec, a plan and a code review: one paragraph of plan in the conversation, the change, a size guard measured by a script (`small-change-check.py`; by default 3 files / 30 lines measured against the main branch, no test file may change — the limit in the *Small-change limit* field of `conventions.md`), the `gyors` (fast) tests and the quick checks of the `implement_check` anchor, **one approval**, then an own short branch, a commit and without a PR a fast-forward onto the main branch. **When not this:** if the change affects behavior, is a new feature, touches several components or would need a test, the skill rejects it before writing code, and recommends quick-flow or a full cycle by the size; on an overrun of the size guard (up to three times the limit quick-flow, above it a full cycle) and on any failure there is no commit, the change stays in the working tree. Production code belongs to quick-flow or a full cycle. It does not bump the version by default; on explicit request a `PATCH`, in the same commit.

**Not sure which one you need?** Ask: `/as-help <the task in one sentence>` — it answers about using the framework from the documentation installed into the project, and tells you which command to start with.

## Before either route (optional): `/as-brainstorm`

The **shared antechamber** of the two routes is the `/as-brainstorm` helper command — for the case when the question is not yet the *size*, but **what and how** we want at all. ("How should we implement central certificate management?", "Is it worth extracting auth?") This gap sits **before** the `00–09` flow: `01-add-cycles` already assumes that you know what you want (it only has to be split into cycles), and `/as-quick-flow` assumes the task is small and clear.

**What it does:**
- **Orients itself** in the project: `conventions.md`, `docs-generated/system-overview.md` (the as-built truth), `docs-generated/README.md` (folder index), `specs/roadmap.md` — and, depending on the topic, `architecture.md` and `design-drift.md`. Grinding through the whole `specs/` tree is forbidden.
- **It explores the codebase with cheap, parallel `as-researcher` subagents** (Mode B, read-only, cheapest tier, "never raw file content") — so the context of the conversation carries a list of findings rather than dozens of files.
- **It converses, it does not monologue:** **one** question at a time, for every proposal **2–3 alternatives with trade-offs + an explicit recommendation** — always including "we don't do it / we solve it otherwise" with its cost —, mandatory fitting to the existing system and to `conventions.md`, and sycophancy is forbidden — a risk that was not raised is the agent's fault.
- **It persists:** the material of the session goes into the `.as-brainstorm/brainstorm-NN-<slug>.md` working file with a fixed skeleton (*Goal · Discovered facts with sources · Alternatives · Decisions · Open questions · Proposed cycle split · Counterarguments · How success shows · Log*). After every substantive round it **grows** — it is never rewritten. So it can be continued after a `/clear`, a crash or a return days later: `/as-brainstorm let's continue number 04`.

**Hard limits:** it writes no code, runs no `git`, and modifies **not a single file** outside the `.as-brainstorm/` folder — with one exception: if the `.as-brainstorm/*` line is missing from `.gitignore` (the installer writes it), it adds it on the first run, without asking — an untracked working file would stop `/as-finish-pr`. At the end it **recommends**, but does not enter the next skill; if the topic is a bug of an existing behaviour, the bugfix route (`/as-report-bug brainstorm: NN`), not the quick-flow; for a very small change that leaves behavior untouched (e.g. a config map) it may recommend `/as-small-change` too, with the warning that it is for a POC and a quick intervention, not for production code.

**The bridge towards the flow:** the raw working file is **local and gitignored** (raw thinking, not a deliverable) — whatever is worth keeping is distilled into the cycle's `cycle-design-input.md`, and *that* is what gets committed:

```
/as-brainstorm how should central cert management work
        ↓                      .as-brainstorm/brainstorm-04-central-cert.md   (gitignored)
/as-add-cycles brainstorm: 04
        ↓                      specs/cycle-NN-<name>/cycle-design-input.md    (committed)
/as-write-spec
```

`01-add-cycles` takes the *Proposed cycle split* section as the starting point of the roadmap proposal, asks the unticked items of *Open questions* **as questions** — whatever the working file already answers, it does not ask again —, and carries the success measures of *How success shows* into `cycle-design-input.md`. **A brainstorm can be rejected too:** if the "we don't do it" alternative wins, the working file closes with the `Rejected` status (the reason at the end of Decisions and Log), the closing message proposes no next command, and `01` makes no cycle from a rejected brainstorm — it stops, and says that the brainstorm closed as rejected. **One bridge, one direction:** `02-write-spec` does not read the brainstorm, it reads `cycle-design-input.md`. **Jira and Confluence can be inputs too:** if an instance is bound to the `cycle_open_sources` anchor in the project, `01` also accepts a Jira key or key list and page URLs (Confluence, wiki, SharePoint, …); it writes them into the cycle's `cycle-sources.md`, and the anchor's instances read them from there. **A bug goes over another bridge:** if the brainstorm uncovered a bug of an existing behaviour, the handoff is `/as-report-bug brainstorm: NN` — the bug report is filled from the working file, and the [bugfix route](full-flow.md#bugfix-route) fits its place to the running cycle (part of the running cycle, or a bugfix cycle inserted before it).
