<!--
  A `03a-write-code-plan` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/03a-write-code-plan.md#<horgony>`.
  A blokkok SZÓ SZERINT kerültek ide — ne fogalmazd át, ne egységesítsd.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:plan-questions-cim -->
# Cycle NN: <cím> — Plan kérdések

<!-- ANCHOR:statusz-megerosites -->
*"A kód-terv minőségellenőrzése átment és minden kérdés lezárt. Készen áll a plan kód-fele a teszt-tervezésre? Ha megerősíted, átállítom `<status:ready_for_test_plan>` státuszra."*

<!-- ANCHOR:zaro-uzenet -->
**A záró üzenet:** a fázis saját mondata, utána a `phase-commit.py` kimenete — ez a hívás **commitol is** (a *Fázis-záró commit* szabályai szerint: írási határ, titok-védelem, `cycle-status.md`, a commit a pontos üzenettel, önellenőrzés), és a kimenete végén a záró farok áll: futtasd, és **szó szerint** add tovább; utána semmi. A farok a commit sorát, a következő lépés leírásának linkjét, a `/clear` felszólítást és a parancsot adja, ebben a sorrendben:

> *"A kód-terv kész. Folytathatjuk a teszt-tervvel."*

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase 03a --cycle specs/cycle-NN-<cycle-name>
```

_Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben:_
> `Commit: <azonosító> — <üzenet>`
> <doc-link:`/as-write-test-plan`|skills-and-agents#as-write-test-plan>
> *Az új fázis megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:*
> ```
> /as-write-test-plan input: @specs/cycle-NN-<cycle-name>/plan.md
> ```
