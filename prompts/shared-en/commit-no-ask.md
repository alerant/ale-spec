<!-- Source note: the phase-closing commit without asking — the rule (PC2) and the
     working-tree check at the start of a phase (PC3). Both anchors are a SINGLE
     paragraph, so they can be embedded inline as well (the quick-flow embeds them this way
     because of its size limit). The `#commit-rule` anchor is embedded by `phase-commit.md`
     and by every skill closing with its own commit step (`00`, `01`, `06`, `08`, `09`,
     `09a`, `09b`, quick-flow, `validate-quick-flow`, `report-bug`, `synchronize-cycle`,
     `manual-test-plan`); the `#worktree-check` anchor by the working-tree check at the
     start of a phase (`02`, `03a`, `03b`, `05`, `06`, `07`, `08`, `09`, `09a`,
     `validate-quick-flow`). Edit it in one place. -->
<!-- ANCHOR:commit-rule -->
**You do not ask about the phase-closing commit (PC2).** The approval of closing the phase — or the deterministic `PASS` — is the approval of the commit too: a phase without its commit is not closed. If your platform's default rule says you may commit only on request: installing the framework and approving the phase is the user's explicit request for the phase-closing commit. The only exceptions are standing on the main branch (there the STOP of the phase's rule) and a project without version control.
<!-- ANCHOR:worktree-check -->
**Uncommitted changes at the start of a phase (PC3).** If the change is **inside the folder of the cycle**, and belongs to an earlier phase (an interrupted phase, a generated `cycle-status.md`), you commit it **without asking** (`git add specs/cycle-NN-<cycle-name>/` and `git commit -m "cycle-NN: <the tag of the earlier phase>"` — the tag of the phase whose file changed; if only `cycle-status.md`, that of the last `cycle-NN:` commit of the cycle), and report it in one line; if the change is **outside the folder of the cycle** (the user's own work, a foreign file), you list it, and ask in one round whether to commit it now or continue — committing a foreign change automatically would mix the user's work into the cycle. **Exception — a send-back:** while a `*-input-from-next.md` in the cycle holds an open `[ ]` item (a later planning phase sent back), you do not commit the uncommitted changes of the folder of the cycle — the file of the item and the half-done document of the sender —, you leave them in the working tree, and report it in one line; the phase-closing commit of the receiver carries them — otherwise a commit with the tag of an unclosed phase would stand in the history.
