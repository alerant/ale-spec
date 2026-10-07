<!--
  The PROJECT-LANGUAGE templates of the drift files.
  The installer embeds this file at build time in place of the INCLUDE markers,
  according to the chosen PROJECT language (`PROJECT_LANG`); the marker form is
  `lang/drift.md#<anchor>`. The field names and the state values are read by
  machine (`drift-check.py`, `contract-guard.py`): the tokens resolve from the
  language keys. The ANCHOR lines are NOT part of the embedded text, only delimiters (8.9).
-->

<!-- ANCHOR:drift-sablon -->
# drift-NN — <short title>

**<field:f_drift_state>:** <status:drift_pending>
**<field:f_drift_document>:** <spec | plan>
**<field:f_drift_created_by>:** <06-implement | 07-validate | pr-validate | 02/03 re-run (at the user's request)> · <YYYY-MM-DD>
**<field:f_drift_reason>:** <<status:drift_reason_infeasible> | <status:drift_reason_missed> | <status:drift_reason_new>>
**<field:f_drift_affected>:** <ONLY in the file opening the chain: spec · plan · tasks — the part not affected: `plan: <status:drift_not_affected> — <why>`>
**<field:f_drift_dod_weakening>:** <none | YES — DoD-NN: <dropped / relaxed: what and why>>
**<field:f_drift_approved_by>:** <— | at approval: <who>, <date>>

## <sec:drift_reasoning>

<what came to light, in which phase, the evidence (`file:line`, output); for <status:drift_reason_new>: why it cannot wait until the next cycle>

## <sec:drift_items>

| # | place | what changes | old | new | <field:f_drift_ids> |
|---|---|---|---|---|---|
| 1 | <`[P-…]` and point, `TS-NN`, `DoD-NN`, or "machine-readable run table"> | <what> | <old value> | <new value> | <DoD-NN, TS-NN, TC-NN, [P-…], run-table: <Category>/<Phase>> |

## <sec:drift_rejection>

<only in the <status:drift_rejected> state>
<!-- ANCHOR:modositasok-sablon -->
## <sec:changes_log>

| drift | reason category | what changed | approved by | date | drift file |
|---|---|---|---|---|---|
| drift-NN | <reason category> | <what changed, with the affected identifiers> | <who> | <YYYY-MM-DD> | `<spec|plan>-drift-NN.md` |
