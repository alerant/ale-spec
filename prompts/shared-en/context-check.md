## Context check

**A deterministic rule — do not deliberate, count.**

Count **your own, earlier phase-closing messages** in the conversation. A message counts as phase-closing **only** if it contains **all three** elements:

1. a commit identifier, **and**
2. a call to run `/clear`, **and**
3. the `/as-*` command of the next phase.

The counter applies **only to your own, earlier phase-closing messages**. No other content increases it — whatever else you see in the context does not affect the number.

| Counter | What to do |
| --- | --- |
| **0** | **The context is fresh — you continue without asking.** This is the normal case. |
| **≥1** | You ask once (see below), and wait for the answer. |

**Two hard exceptions that override the counting — in both of them asking is forbidden:**

- if this skill call is the **first user message** in the conversation, the counter is **0 by definition**;
- if you are **uncertain** about the number, the counter is **0**.

If (and only if) the counter is **≥1**, ask:

<!-- INCLUDE:lang/context-check.md#kontextus-nem-friss -->

Wait for the answer before continuing.

**🔴 The entry of the phase — regardless of the counting, at the entry gate, with one call:** as soon as the folder of the cycle is known, run: `python3 <platform-scripts-mappa>/main-ahead-check.py --skill <the name of this skill> --cycle specs/<the folder of the cycle>` (for a skill outside a cycle `--cycle` is left out; the script knows the exceptions). The script checks eight things, in this order: its format (with a `planned — …` row — the first cycle builds the build — `/as-quick-flow` does not start: a full cycle builds it first), the value of its bound fields (for example only the value may stand in the `Merge type` field), the plugin instances' own lines (the LLD / HLD, the Confluence folder of the generated documents, the company knowledge base: missing from `conventions.md` or different from the instance's `to-conventions.json` — the command is `./alespec plugin conventions`), the suspended cycle (`suspended.md`), the fields of the skill that are needed and not decided yet (`undecided`), on a return to an existing cycle of the quick-flow the state of the cycle (the `RESUME:` line) and a change outside the folder of the cycle, the lock of a cycle under external review (with a live PR / MR only processing the review, the subject's phase and a command outside the cycle go on — the others stop with the process command), the external review of the spec or the whole plan at the entry of `02` / `03a` / `03b` (silent without a result file; its line asks for the next step by the phase's rule *External review*), and finally whether the main branch is ahead.
`exit 1` → **STOP**: print its output verbatim — with the recommendation and the exact command in it (`/as-project-setup`, `/as-project-setup update`, `/as-synchronize …` or `/as-project-setup <section>`; for the files outside the folder of the cycle you ask file by file, and with the user's file that stays you call it again with `--keep <file>`) —, and wait for the answer; if the user asks for the synchronisation, invoke the `/as-synchronize` command in it if your platform allows (otherwise the copyable command stays). The work of the printed command — rewriting `conventions.md`, applying a proposal of `/as-project-setup`, the synchronisation — you **do not do** in your own run, and you do not offer it either: you only give the command, or on request invoke the skill of the command. `exit 0` → continue; if a `⚠` line stands in the output (for example the unfinished deploy at the spec writing), the phase carries it on by its own rule. `exit 2` → **STOP**: the printed cause (the measurement did not run); pass it on, and do not step over it.
