<!--
  A `03a-write-code-plan` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/03a-write-code-plan.md#<horgony>`.
  A blokkok SZÓ SZERINT kerültek ide — ne fogalmazd át, ne egységesítsd.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:plan-questions-struktura -->
# Cycle NN: <cím> — Plan kérdések

- [ ] K01 — [kérdés szövege]
- [x] K02 — [kérdés szövege] → [döntés / válasz röviden]
- [ ] K03 — [kérdés szövege] _(K02 megválaszolásából merült fel)_

<!-- ANCHOR:statusz-megerosites -->
*"A kód-terv minőségellenőrzése átment és minden kérdés lezárt. Készen áll a plan kód-fele a teszt-tervezésre? Ha megerősíted, átállítom `<status:ready_for_test_plan>` státuszra."*

<!-- ANCHOR:zaro-uzenet -->
**A záró üzenet:** a fázis saját mondata, utána a `phase-close.py` kimenete — futtasd, és **szó szerint** add tovább; utána semmi. A script a commit sorát, a következő lépés leírásának linkjét, a `/clear` felszólítást és a parancsot adja, ebben a sorrendben:

> *"A kód-terv kész. Folytathatjuk a teszt-tervvel."*

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase 03a --result pass --cycle specs/cycle-NN-<cycle-name>
```

_Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben:_
> `Commit: <azonosító> — <üzenet>`
> <doc-link:`/as-write-test-plan`|skills-and-agents#as-write-test-plan>
> *Az új fázis megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:*
> ```
> /as-write-test-plan input: @specs/cycle-NN-<cycle-name>/plan.md
> ```
