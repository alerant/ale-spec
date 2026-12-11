<!--
  SHARED git preflight description for the BRANCH-OPENING phases (00, 01) — BD13. This is
  NOT a standalone skill/agent, but a shared text block that the installer
  (install-helper.py) embeds INLINE at build time into the installed version of the
  referencing skill (in place of the `INCLUDE:shared/git-preflight.md` marker).
  Only 00 and 01 reference it (they are the ones creating a branch); phases 02–09 do
  NOT — their own, short working-tree check is enough for them (02 additionally checks
  the existence of the branch created in 01, and 09 switches branches at the merge).
  It has no frontmatter: its content is copied in verbatim. Edit it here.
-->

### Git preflight (branch-opening phase — `00` / `01`)

> This description applies to the **branch-opening** phases (`00-project-setup`, `01-add-cycles`) — they are the ones branching off `main`. Phases `02`–`09` do **not** use it.

#### One call, the output decides

Run (`00` with `--cycle feature/project-setup`, `01` with the folder of the cycle, if it is already known):

```bash
python3 <platform-scripts-mappa>/git-preflight.py --json [--cycle <the folder or branch of the cycle>]
```

The script measures the working tree once, mechanically (the No-VCS flag, the worktree situation, HEAD, the dirty tree, the unpushed commits, the freshness of the main branch after `git fetch`, and in a linked worktree the tool folder), and **does not pull, does not switch branches**. The `next` field of the JSON tells the step, `message` the recommendation with the exact command — pass that on to the user:

| `next` | what it means | what you do |
|---|---|---|
| `no-vcs` | per `conventions.md` there is no version control | **every git step is skipped** in this phase (no branch opening, `git pull`, commit); the phase only does its non-git work |
| `dirty` | uncommitted changes in the working tree (the `dirty` list) | list the files, and ask **in one round**: <!-- INCLUDE:lang/git-preflight.md#BD13-commit-vagy-folytas --> — after the answer run the script again |
| `tools-missing` | linked worktree, the tool folder is missing (PW4) | run the `worktree-setup.py` command in `message`, then the script again |
| `foreign-cycle` | HEAD is on the branch of another cycle that is not closed | **decision gate (PW3)** — below |
| `resume` | HEAD is already on the branch of the own cycle | a resume: `git switch -c`, `git switch` and `git pull` are **forbidden**, you do not warn |
| `push-first` | unpushed commits on the main branch | ask the user to sort them out (push / move), and wait; `git pull` and branching off only after that |
| `pull` | the main branch is not fresh | `python3 <platform-scripts-mappa>/git-preflight.py --pull` (a `git pull --ff-only` that writes back a local secret file the pull would delete), then branching off can go |
| `branch` | a clean, fresh main branch (or a linked worktree with a detached HEAD on a fresh `origin/<main branch>`) | branching off can go — the phase opens the branch of the cycle by its own logic (`00` at once, `01` AFTER the cycle name is settled — BD5) |
| `detached` | a detached HEAD somewhere else | pass on the recommendation, and wait for the user's decision |

**The files of the ale-spec install (`00` only).** In the `00` call (`--cycle feature/project-setup`) the uncommitted files the installer wrote — the `.alespec-*/` and `.ci/` files, the framework lines of `.gitignore`, the registered files of the platform folder — are not in `dirty` but in the `install_files` list: they are **no obstacle**, you do **not** commit them on the main branch and do not ask about them. They go onto the setup branch, and `setup-branch.py` commits them there (`chore: ale-spec install files`).

#### Decision gate (PW3) — `foreign-cycle`

Already **in your first reply**, in **one single** question, offer both paths, and wait for the answer — do not start planning until then. In a linked worktree path **A)** cannot be taken (the main branch is checked out in the main worktree): there the user either closes the other cycle and moves back to the main worktree, or a new worktree opens per **B)**.

<!-- INCLUDE:lang/git-preflight.md#PW3-soros-vagy-parhuzamos -->

- **A) Serial continuation** — the user closes the current cycle (merge or PR according to `## <sec:cv_merge_strategy>`), then **they switch to `main`** themselves (they do the switch, because of possible open work). Wait until they sort it out, then run the script again.
- **B) Parallel planning in a worktree** — the other cycle stays open, and this phase runs in a **linked worktree**. The cycle number comes from `cycle-open.py --next` (BQ2), but the name of the cycle is not known yet, so the worktree is created with a **detached** HEAD on a fresh `origin/main`; the branch is opened in it later by the phase, according to BD5:
  ```bash
  git fetch origin
  git worktree add --detach ../<project>-cNN origin/main
  python3 <platform-scripts-mappa>/worktree-setup.py ../<project>-cNN   # PW4
  ```
  **PW4 — replenishing the tool directories (a mandatory step).** The worktree only receives the files **tracked by git**; the configuration of the agentic tools (`.claude/`, `.agents/`, `.codex/`, `.cursor/`, `.github/`, `AGENTS.md`, `CLAUDE.md`, …) may be gitignored depending on the project, and the installed documentation (`.alespec-docs/`) always is — in that case the `as-*` skills, the subagents and the gate scripts **are missing** in the new worktree, and the agent starting there is blind. `worktree-setup.py` replenishes them: it copies the **missing** files from the root of the main worktree (it never overwrites and never deletes an existing one, so it is idempotent). If something else has to be brought over as well, it can be extended with the `--extra <path>` switch.

  **PW5 — moving over and STOP (the phase ends here).** The agent is bound to the current directory: after creating the worktree, do **NOT** plan any further in this session, do not create a cycle folder and do not write into the roadmap. Emit the message below — filled in with the **ABSOLUTE path** of the worktree and the **start command** of the tool in use — and then **stop**:

  <!-- INCLUDE:lang/git-preflight.md#PW3-worktree-ujrainditas -->

  After the restart, the phase runs from the beginning **in the worktree**: there the switch to `main` is skipped (it stays checked out in the main worktree), and the script gives `branch` there (the detached HEAD stands on the fresh `origin/main`).

**Which one to recommend:** if the other cycle **cannot be closed yet** (open work, implementation in progress, the `06`–`09` stretch), **B)** is the recommended one — the boundary of the parallelism is described in the *Parallel cycles* block (`06` does not start while the worktree of another cycle is open, PW1/PW2). If the other cycle is practically done, **A)** is the simpler one.

The branch name is put together by the template of the **<field:f_branch_naming>** field of `## <sec:cv_git_conventions>` of `conventions.md`; by default `feature/cycle-NN-<name>` (the **folder name** is independently always plainly `cycle-NN-<name>`, without a prefix — BD3).
