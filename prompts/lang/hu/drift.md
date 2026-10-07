<!--
  A drift-fájlok PROJEKT-NYELVI sablonjai.
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/drift.md#<horgony>`. A mezőneveket és az állapot-értékeket gép olvassa
  (`drift-check.py`, `contract-guard.py`): a tokenek a nyelvi kulcsokból oldódnak fel.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
-->

<!-- ANCHOR:drift-sablon -->
# drift-NN — <rövid cím>

**<field:f_drift_state>:** <status:drift_pending>
**<field:f_drift_document>:** <spec | plan>
**<field:f_drift_created_by>:** <06-implement | 07-validate | pr-validate | 02/03 újrafutás (a felhasználó kérésére)> · <ÉÉÉÉ-HH-NN>
**<field:f_drift_reason>:** <<status:drift_reason_infeasible> | <status:drift_reason_missed> | <status:drift_reason_new>>
**<field:f_drift_affected>:** <CSAK a láncot nyitó fájlban: spec · plan · tasks — a nem érintett rész: `plan: <status:drift_not_affected> — <miért>`>
**<field:f_drift_dod_weakening>:** <nincs | VAN — DoD-NN: <elhagyva / lazítva: mi és miért>>
**<field:f_drift_approved_by>:** <— | jóváhagyáskor: <ki>, <dátum>>

## <sec:drift_reasoning>

<mi derült ki, melyik fázisban, a bizonyíték (`fájl:sor`, kimenet); <status:drift_reason_new>-nél: miért nem várhat a következő ciklusig>

## <sec:drift_items>

| # | hely | mi változik | régi | új | <field:f_drift_ids> |
|---|---|---|---|---|---|
| 1 | <`[P-…]` és pont, `TS-NN`, `DoD-NN`, vagy „gépi futtatási tábla”> | <mi> | <régi érték> | <új érték> | <DoD-NN, TS-NN, TC-NN, [P-…], run-table: <Kategória>/<Fázis>> |

## <sec:drift_rejection>

<csak <status:drift_rejected> állapotban>
<!-- ANCHOR:modositasok-sablon -->
## <sec:changes_log>

| drift | ok-kategória | mi változott | jóváhagyta | dátum | drift-fájl |
|---|---|---|---|---|---|
| drift-NN | <ok-kategória> | <mi változott, az érintett azonosítókkal> | <ki> | <ÉÉÉÉ-HH-NN> | `<spec|plan>-drift-NN.md` |
