<!--
  A `03b-write-test-plan` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/03b-write-test-plan.md#<horgony>`.
  A blokkok SZÓ SZERINT kerültek ide — ne fogalmazd át, ne egységesítsd.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:statusz-megerosites -->
*"A teszt-terv minőségellenőrzése átment és minden kérdés lezárt. Készen áll a plan tasks írásra? Ha megerősíted, átállítom `<status:ready_for_tasks>` státuszra."*

<!-- ANCHOR:zaro-uzenet -->
**A záró üzenet:** a fázis saját mondata, utána a `phase-commit.py` kimenete — ez a hívás **commitol is** (a *Fázis-záró commit* szabályai szerint: írási határ, titok-védelem, `cycle-status.md`, a commit a pontos üzenettel, önellenőrzés), és a kimenete végén a záró farok áll: futtasd, és **szó szerint** add tovább; utána semmi. A farok a commit sorát, a következő lépés leírásának linkjét, a `/clear` felszólítást és a parancsot adja, ebben a sorrendben:

> *"A plan kész. Folytathatjuk a 4. lépéssel (tasks)."*

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase 03b --cycle specs/cycle-NN-<cycle-name>
```

_Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben:_
> `Commit: <azonosító> — <üzenet>`
> <doc-link:`/as-write-tasks`|skills-and-agents#as-write-tasks>
> *Az új fázis megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:*
> ```
> /as-write-tasks input: @specs/cycle-NN-<cycle-name>/plan.md
> ```

**Ha visszaküldött tételt zártál le** (`plan-input-from-next.md`, NX5): a fázis saját mondata megnevezi a lezárt tételt és a küldőt; a `phase-commit.py`-t `--no-close`-szal hívod — a script farka a következő fázis parancsát adná, a visszaküldés után viszont a küldő folytat —, és a farkat kézzel adod, ugyanebben a sorrendben, a küldő parancsával:

> *„A terv kész; a visszaküldött `Nnn` tételt (forrás: `<04>`) lezártam. A küldő folytatja.”*

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase 03b --cycle specs/cycle-NN-<cycle-name> --no-close
```

> `Commit: <azonosító> — <üzenet>`
> <doc-link:`/as-write-tasks`|skills-and-agents#as-write-tasks>
> *Az új fázis megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd a küldő parancsát:*
> ```
> /as-write-tasks input: @specs/cycle-NN-<cycle-name>/plan.md
> ```

**Ha visszaküldtél** (`spec-input-from-next.md / plan-input-from-next.md`, NX3): nincs fázis-záró commit és farok — a fázis nem zárult le. Az üzeneted a visszaküldés értesítése (a fájl, az azonosító, a miért, a célfázis parancsa, NX3); utána semmi.
