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

**Ha visszaküldött tételt zártál le** (`plan-input-from-next.md`, NX5): a fázis saját mondata megnevezi a lezárt tételt és a küldőt; a `phase-commit.py`-t `--no-close`-szal hívod — a script farka a következő fázis parancsát adná, a visszaküldés után viszont a küldő folytat —, és a farkat kézzel adod, ugyanebben a sorrendben, a küldő parancsával:

> *„A kód-terv kész; a visszaküldött `Nnn` tételt (forrás: `<03b | 04>`) lezártam. A küldő folytatja.”*

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase 03a --cycle specs/cycle-NN-<cycle-name> --no-close
```

> `Commit: <azonosító> — <üzenet>`
> <doc-link:`/as-write-test-plan`|skills-and-agents#as-write-test-plan> · <doc-link:`/as-write-tasks`|skills-and-agents#as-write-tasks> — a küldőé
> *Az új fázis megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd a küldő parancsát (a kettő közül a tétel `forrás` mezője szerintit):*
> ```
> /as-write-test-plan input: @specs/cycle-NN-<cycle-name>
> /as-write-tasks input: @specs/cycle-NN-<cycle-name>/plan.md
> ```

**Ha visszaküldtél** (`spec-input-from-next.md`, NX3): nincs fázis-záró commit és farok — a fázis nem zárult le. Az üzeneted a visszaküldés értesítése (a fájl, az azonosító, a miért, a célfázis parancsa, NX3); utána semmi.
