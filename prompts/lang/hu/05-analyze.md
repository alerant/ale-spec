<!--
  A `05-analyze` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/05-analyze.md#<horgony>`.
  A blokkok SZÓ SZERINT kerültek ide — ne fogalmazd át, ne egységesítsd.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:analyze-report-struktura -->
# Cycle NN: <cím> — Analyze report

**Státusz:** IN_PROGRESS | PASS | FAIL
**Futás:** YYYY-MM-DD HH:MM
**Aktuális lépés:** <Iteráció N · elemzés | Iteráció N · a felhasználó döntésére vár | Iteráció N · javítás | lezárva>
**Iterációk:** <n> / <max X>
**Elemzett állapot:** main @ `<SHA>` · ciklus ág `<branch>` @ `<SHA>` · a friss main behozása: <igen | nem kellett>

## Összefoglaló

_Egy-két mondat: hány iteráció volt, iterációnként mennyi megállapítás született, és hogyan zárult az
elemzés. Emberi nyelven, a tervezési dokumentumok megnyitása nélkül is érthetően._

_Minden iteráció négy elemzést futtat egyszerre — duplikáció és alulspecifikáció · ambiguitás és
lefedettség · konvenció-ütközés · végrehajthatóság —, plusz a mechanikus kaput._

## Hurok-napló

### Iteráció 1 — első diagnózis

#### Checks run

| Check | Ran | Findings |
|---|---|---|
| duplikáció | ✓ | <darab és súlyosság, pl. „1 Suggested" — vagy „0 — <mit néztünk meg>"> |
| ambiguitás | ✓ | … |
| alulspecifikáció | ✓ | … |
| konvenció-ütközés | ✓ | … |
| lefedettség | ✓ | … |
| végrehajthatóság | ✓ | … |
| mechanikus kapu | ✓ | … |

##### Executability checks

| Check | Result |
|---|---|
| A taskok által futtatott scriptek és fájlok | <pl. „Mind létezik, vagy egy korábbi task létrehozza." — hibánál: „Hiba — lásd `AX-01`."> |
| A terv szövegében ígért tesztek | … |
| Kinek a fájljait írja elő a terv | … |
| Státusz-frissítő task | … |
| A taskok jelölése | … |
| A megosztott környezetet módosító lépések | … |
| A fájl- és sorhivatkozások | … |
| Az ágensnek szóló szöveg a dokumentumokban | … |

#### Megállapítások és a felhasználó döntése

| Azonosító | Kategória | Súlyosság | Mi a baj (röviden) | Célfázis | A felhasználó kérte a javítást |
|---|---|---|---|---|---|
| `G-01` | mechanikus kapu — <a kapu szabálya> | Must fix | <a kapu üzenete> | 03-plan | kötelező |
| `AX-01` | végrehajthatóság | Must fix — <a kritérium neve> (`MKn`) | <egy mondat> | 04-tasks | kötelező |
| `AF-01` | duplikáció | Suggested | <egy mondat> | 03-plan | [x] |
| `AN-01` | konvenció-ütközés | Nice to have | <egy mondat> | 03-plan | [ ] |

_A `kötelező` sort a hurok kérdés nélkül javítja; a `[x]` / `[ ]` a felhasználó döntése, és utána nem
változik; a „döntésed kell" sornál a hurok áll, és a „Hogyan lenne helyes" mezőben a döntendő kérdés
olvasható._

**Az iteráció task-listája:** `analyze/iter-01/analyze-task.md` (a `kötelező` és az `[x]` sorok).

#### Részletek

- **AX-01** · végrehajthatóság · Must fix — <a kritérium neve> (`MKn`) · `tasks.md:NN`
      **Bizonyíték:** <a kritérium által előírt konkrétum, `fájl:sor` hivatkozással — teljes mondatban>
      **Miért blokkol:** <mi történne a `06` implementálásban vagy a `07` validálásban, ha így marad>
      **Hogyan lenne helyes:** <a dokumentum célállapota, a javítás előtti nézőpontból — vagy, ha döntés kell, a döntendő kérdés>
      **Célfázis:** <02-spec | 03-plan | 04-tasks>
- **AF-01** · duplikáció · Suggested · `plan.md:NN`, `plan.md:MM`
      **Az ellentmondás:** <mit mond az egyik dokumentum, hol (`fájl:sor`) ↔ mit mond a másik, hol (`fájl:sor`); egyoldalú hiánynál: mi hiányzik, és mi várná el>
      **Miért blokkolhat:** <a konkrét következmény>
      **Hogyan lenne helyes:** <a célállapot>
      **Célfázis:** <02-spec | 03-plan | 04-tasks>

#### Javítás

- **Célfázis:** <a legkorábbi érintett fázis> · **Javító ágens:** <as-spec-fixer | as-plan-fixer | as-tasks-fixer> · **Újragenerált fázisok:** <…> · **Mi keletkezett:** <egy-két mondat>
- **Kérdések:** <a feltett kérdések (`FÁZIS/Knn`) és a válaszok, vagy „nem volt">
- **Eredmény:** FAIL → Iteráció 2

### Iteráció 2 — újraelemzés az Iteráció 1 javításai után

_Ugyanez a szerkezet. Egy nem javult tétel ugyanazzal az azonosítóval, „visszatérő, Iteráció 1-ből"
jelöléssel jelenik meg; ha két javítás után is visszajön, a cellája „döntésed kell". Amit egy korábbi
iterációban a felhasználó nem kért, azt a döntés nem kérdezi újra._

### Iteráció 3 — újraelemzés

_Nincs megállapítás._ **Eredmény:** PASS

## A jóváhagyott terv lefedettsége

_A lezáró iteráció kapu-kimenetéből, egyszer. A `Lefedve` oszlop azt mondja meg, hogy a követelménytől
a taskig megvan-e a lánc; ha egy elemzés szerint a task tartalmilag nem fedi le a követelményt, vagy
nem fog lefutni, a sor `✗`, és a `Megjegyzés` a megállapításra mutat._

| Követelmény | Plan-szekciók | Taskok | Lefedve | Megjegyzés |
|---|---|---|---|---|
| `DoD-01` — <a követelmény röviden> | `[P-…]` | T001, T003 | ✓ | |

**Támogató plan-szekciók (nem egy DoD-hoz tartoznak)**

| Plan szekció | Taskok | Megjegyzés |
|---|---|---|
| `[P-…]` | T002 | <a támogató jelölés indoka a tervből> |

**`DoD-NN`-en túli követelmények:** <nincs hiány | felsorolás>

## Jelmagyarázat

_Azonosítók: `G` = mechanikus kapu · `AF` = duplikáció és alulspecifikáció · `AC` = ambiguitás és
lefedettség · `AN` = konvenció-ütközés · `AX` = végrehajthatóság._

_Súlyosság: `Must fix` — kötelező, kérdés nélkül javítjuk · `Suggested` — javasolt javítás, amely
blokkolhat · `Nice to have` — nem blokkoló finomítás._

_`Must fix` kritériumok: `MK1` lefedettségi rés · `MK2` ellentmondó konkrétum · `MK3`
végrehajthatatlan task · `MK4` bizonyíthatatlan kész · `MK5` kötelező szabály megsértése · `MK6`
veszélyes művelet védelem nélkül._

<!-- ANCHOR:analyze-task-struktura -->
# Cycle NN: <cím> — Analyze task-lista · Iteráció N

**Riport:** `../analyze-report.md` — Iteráció N
**Állapot:** <n> nyitott · <n> javítás alatt · <n> kérdés · <n> kész

_Pontosan az iteráció táblájának `kötelező` és `[x]` sorai — sem több, sem kevesebb (a „döntésed kell"
sor akkor, ha a felhasználó válasza javítást kér). A javító ágensek ebből kapják a bemenetüket; a
listát csak az orchestrátor írja. Egy lezárt iteráció listája nem íródik át._

- [ ] **AX-01** · végrehajthatóság · Must fix · célfázis: 04-tasks
      **Mit kell tenni:** <a riport „Hogyan lenne helyes" mezője szó szerint: a javítás célállapota, saját kiegészítés nélkül>
      **Hol:** `fájl:sor` <(+ a másik oldal: `fájl:sor`)>
      **Állapot:** nyitott | javítás alatt | kérdés (<FÁZIS>/K<nn>) | kész

<!-- ANCHOR:zaro-uzenet -->
   **A záró üzenet:** a fázis saját mondata, utána a `phase-commit.py` kimenete — ez a hívás **commitol is** (a *Fázis-záró commit* szabályai szerint: írási határ, titok-védelem, `cycle-status.md`, a commit a pontos üzenettel, önellenőrzés), és a kimenete végén a záró farok áll: futtasd, és **szó szerint** add tovább; utána semmi. A farok a commit sorát, a következő lépés leírásának linkjét, a `/clear` felszólítást és a parancsot adja, ebben a sorrendben:

   > *"Az analízis konzisztensnek találta a tervezési dokumentumokat. Folytathatjuk a 6. lépéssel (implement)."*

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase 05 --cycle specs/cycle-NN-<cycle-name>
   ```

   _Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben:_
   > `Commit: <azonosító> — <üzenet>`
   > <doc-link:`/as-implement`|skills-and-agents#as-implement>
   > *Az új fázis megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:*
   > ```
   > /as-implement input: @specs/cycle-NN-<cycle-name>/tasks.md
   > ```
