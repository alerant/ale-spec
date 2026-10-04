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

**🔴 A suspended cycle — this rule holds regardless of the counting.** As soon as the folder of the cycle is known (at the entry gate), check whether a `suspended.md` stands in it. If so → **STOP**: `as-report-bug` suspended the cycle because of a separate bugfix cycle, and its plan was made on the old main branch. The first step: `/as-synchronize-cycle input: @specs/<the folder of the cycle>`. Two exceptions: `as-synchronize-cycle` (it resolves the marker) and `as-cycle-status` (it does not stop, it only shows it).
**🔴 The main branch is ahead — at the same place, at the entry gate:** run: `python3 <platform-scripts-mappa>/main-ahead-check.py --skill <the name of this skill> --cycle specs/<the folder of the cycle>` (the script knows the exceptions).
`exit 1` → **STOP**: print its output verbatim, and wait for the answer; on yes, invoke the `/as-synchronize-cycle` command in it if your platform allows (otherwise the copyable command stays). `exit 0` → continue.
