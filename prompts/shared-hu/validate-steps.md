<!-- Forrás-jegyzet: a validálási kör lépései — gyors tesztek, statikus réteg
     (a statikus ellenőrzések listája, Sonar + kódreview, a találatok összevonása egy
     javító-menetbe), nehéz tesztek és regresszió. A 07-validate és a validate-quick-flow skill emeli be
     (build-time INCLUDE). A szöveg flow-semleges; ahol a validáló skillek eltérnek (a
     kör mappája, a terv fájlja, a tesztek forrása), a hívó skill paramétertáblájára
     mutat. Egy helyen szerkeszd. -->
### 1. Gyors tesztek — a legolcsóbb kapu (`run-tests.py`, fallback: `as-test-runner`)

> **Körtípus (VD10):** a **teljes gyors készlet minden körben fut** — teljes és gyors körben egyaránt (VD10/4) —, mert másodpercekbe kerül, és elkapja, ha egy javítás máshol tört el valamit. **Sonar itt nem fut** (az a 2. lépés).
>
> **Ha ez a lépés bukik, a kör itt véget ér:** sem a statikus réteg (2.), sem a nehéz tesztek (3.) nem indulnak el. Nem fordítunk review-t és E2E-stacket olyan kódra, ami a unit-tesztek szintjén törött.

#### 1/a. Tesztek — **előbb szkripttel, subagent csak ha az nem megy**

> **🔴 A nyers teszt-log soha ne kerüljön kontextusba.** A futtatás és a darabszámolás gépi munka: ezt a `run-tests.py` végzi a `<terv-fájl>` (lásd a hívó skill paramétertábláját) **gépi futtatási táblájából**, és 10-20 sorban válaszol. Az `as-test-runner` subagent a **fallback**, nem az alapeset.

```bash
python3 <platform-scripts-mappa>/run-tests.py \
  specs/cycle-NN-<cycle-name>/<terv-fájl> \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN \
  --type gyors --phase <status:phase_validate>
```

- **`exit 0/1`** → a kimenet kategóriánként tartalmazza a **kiadott parancsot** és a `X passed / Y failed / Z skipped` darabszámokat, bukásnál a bukott tesztek **pontos nevét** — ezek mennek szó szerint a `failure-counter.py --failed-item` értékeibe. A gépi eredmény a kör-mappa `results.json`-jában marad.
- **`exit 2`** → a `<terv-fájl>`-ban **nincs gépi futtatási tábla** (régi ciklus vagy hiányos plan). Ilyenkor **esel vissza az `as-test-runner` subagentre** (lásd 1/b), és a kör riportjában jelezd egy sorban, hogy a plan gépi táblája hiányzik — a `08-doc-sync`/`03` felé ez javítandó tétel, de **nem** a kör FAIL-je.
- **`exit 4`** → a tábla **környezet-hibás**: egy nem-lokálisnak deklarált kategória lokális célra mutat (EV5) — vagy egy cella `${…}` változója sehol nincs beállítva (ezt a belépő kapu a kör előtt már megfogja; ilyenkor a változót kell beállítani, nem a tervet). **Ne futtass** — a zöld eredmény ilyenkor nem a telepített komponensről szólna. Ha a parancs célpontja téves (a deklarált `<field:f_environment>` a helyes), az **mechanikus** hiba: a parancs célpontját te igazítod a deklarált környezethez (VD3b), és a kör újraindul. Ha a `<field:f_environment>` oszlop a téves, az tartalmi változás — a hívó `drift` paramétere szerint. A be nem állított változó környezeti hiány: **a hurok megáll** (VD5, a 2. nem javítható eset).
- **A kimenet kategóriánként kiírja a KÖRNYEZETET is** (`@ dev`, `@ lokális`), és a `results.json`-ba is bekerül. **Ezt vidd be a kör lépés-táblájába**: a riportból utólag látszania kell, hol volt zöld a teszt — egy zöld JUnit XML önmagában nem árulja el, melyik hostot szólította meg.
- **A nem követett fájlok `⚠` sorai** (nem megállítók): a kör elején a validált kódba került, nem követett fájl, a futás után a tesztfutás által a munkafába írt út. A sort a kör riportjába (`validation-report.md`) a kör soraként átviszed, és a záró commit előtt fájlonként döntesz (a kód része → `--add <fájl>`; egy tesztfutás terméke → `.gitignore`-sor és `--add .gitignore`, illetve a teszt javítása, hogy ideiglenes mappába írjon) — különben a záró commit ezen megáll.
- **`exit 3`** → a tábla **helyőrző-hibás**: a behelyettesítés dupla útvonal-prefixet ad (`test-report/test-report/…` vagy `test-report/specs/…`, TR5/c). **Ne futtass semmit, és NE ess vissza az `as-test-runner`-re** — a szkript kiírja, melyik sor és melyik mező hibás. Ez a futtatási tábla **mechanikus** hibája, nem kód-bug: a cellát te javítod a `<terv-fájl>`-ban (`{round}` = teljes útvonal, `{phase}` = fázis-mappa — lásd 0/a; egy ismeretlen `<field:f_phase>` érték elírása szintén), utána a két kapu (VD3a), és ugyanaz a kör indul újra (VD3b) — ez nem javítási kísérlet.
- Gyors körben egyetlen bukott kategória visszaigazolásához: `--only <kategória>`.

> **🔴 `EV6` — forgalmi bizonyíték a futtatás UTÁN.** Az `EV1–EV5` a **célpontot** védi a futtatás **előtt** (host a parancsban, elérhetőségi probe, `localhost`-tilalom). Az `EV6` a **forgalmat** védi a futtatás **után**: *egy zöld teszt nem bizonyítja, hogy egyáltalán elindult kérés.* Egy éles ciklusban a dev környezetre szánt E2E tesztek **egyetlen dev kérést sem** indítottak (a teszt-törzsek üres vázak voltak), a kör `rest-logs` mappája mégis telinek látszott — 50 naplófájllal, amelyek mind korábbi körből örökölt, `127.0.0.1`-es bejegyzések voltak.
>
> Ezért minden nem-lokális `<field:f_environment>`-ű kategóriára a szkript megnézi, hogy a `conventions.md` `## <sec:cv_test_reporting>` (TR3) táblájában deklarált **audit-artefaktumok** közt van-e olyan, amely **(a)** a kör alatt keletkezett és **(b)** tartalmazza a cél-hostot. Bukásnál a kategória `FAIL` (a `results.json`-ba is bekerül) — a javítás **nem** a napló bemásolása, hanem hogy a teszt tényleg megszólítsa a cél-környezetet (`VD3`).
>
> **Óvatossági ág:** ha a TR3 tábla **nem deklarál** audit-artefaktumot, az `EV6` csak **javaslat** (`·` sor, a `results.json` `suggestions` kulcsában) — nem minden projekt vállal REST-audit naplót, és egy ilyen projektet nem bukatunk meg olyanért, amit nem is vállalt. A `--conventions` alapértéke a repó gyökerében lévő `conventions.md`; ha nem létezik, a check kimarad.

#### 1/b. Fallback: `as-test-runner` subagent

Ha a `run-tests.py` `exit 2`-t adott (nincs gépi tábla), hívd az `as-test-runner` subagentet a gyors (unit/integration) tesztek lefuttatására. A subagent **strukturált összefoglalót** ad vissza (lásd az agent kontraktusát) — a nyers teszt-logot nem kéred vissza.

> **🔴 Ha a subagent `## Futtatás blokkolva (EX1)` szekcióval tér vissza** — egyes platformokon (pl. Antigravity) a subagent **nem tud parancs-jóváhagyást kérni**, ezért nem tud tesztet futtatni —, akkor:
> 1. **Ne indítsd újra** a subagentet, és **ne fogadd el** semmilyen becsült eredményét (a jelentésben nem is lesz).
> 2. **Futtasd le te magad** a `run-tests.py`-t: fő ágensként nálad a jóváhagyás működik. Ez a platformon az **egyetlen** működő út, ezért ott a `<terv-fájl>` gépi futtatási táblája nem opcionális.
> 3. **Ha a tábla is hiányzik** (`exit 2`) **és** a subagent is blokkolt: a tesztek ezen a platformon nem futtathatók automatikusan → **STOP + humán** a „Hol járunk" fejléccel: *„A tesztek nem futtathatók: a `<terv-fájl>`-ban nincs gépi futtatási tábla, az `as-test-runner` subagent pedig ezen a platformon nem tud parancsot futtatni (EX1). Két megoldás: (a) egészítsük ki a `<terv-fájl>`-t a gépi táblával a 03 fázisban, vagy (b) engedélyezd a szükséges parancsokat a platform auto-futtatási listáján."* Ez a megállás ága (VD5, a 2. nem javítható eset), hibaleírással. **Soha ne zárd PASS-ra a kört futtatás nélkül.**

> **🔴 A hívásban kötelezően add át a kör riport-mappáját** (TR5): `specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/` — az aktuális `## <sec:round> N` sorszámával. A subagent minden artefaktumot (beleértve a `sonar-report.md`/`.html`-t) ide tesz. Add át azt is, **mely kategóriákat** futtatja ebben a körben, hogy gyors körben ne generáljon félrevezető riportot a nem futott kategóriákhoz.

**A subagent két forrásból dolgozik, semmi másból (TR4):** minden **ciklus-specifikus** technikai részletet (parancsok, URL-ek, portok, teszt-userek, token-szerzés, indítási sorrend, előfeltételek) a **`<terv-fájl>`** `<sec:testing_strategy>` / `<sec:regression_impact>` / `<sec:e2e_infrastructure>` szekcióiból vesz — ezért írta a 03 fázis kötelezően **önhordóra** a plant (TC1/a) —, a **projekt-szintű eszköz-információt** (futtató, mappastruktúra, riport-tábla, Sonar-parancsok) pedig a `conventions.md`-ből. A `test-conventions.md`-t **nem olvassa**, régi ciklusokból nem dolgozik, és **nem találgat**. Az indításkor **hivatkozz rá explicit**, hogy a plan a ciklus-specifikus igazságforrás.

**Bizonyíték-ellenőrzés (TR1/TR2):** a `run-tests.py` ezt **automatikusan teljesíti** (a parancsot és a darabszámokat gépi forrásból adja, és a `0 passed / 0 failed` esetet magától FAIL-nek jelöli — `TR2`). A lenti szabályok a **fallback ágra** (`as-test-runner` subagent) vonatkoznak: minden kategóriánál ott kell lennie a **kiadott parancsnak** és a **darabszámoknak** (`X passed / Y failed / Z skipped`). Ha egy kategóriánál hiányzik a bizonyíték, vagy `0 passed / 0 failed` szerepel, azt **ne fogadd el PASS-nak**:
- Ha a `<terv-fájl>` Tesztelési stratégiája szerint annak a kategóriának léteznie kell → ez **FAIL** (`--failed-item "<kategória>: 0 teszt futott"`), nem zöld eredmény.
- Ha a plan szerint a kategória szándékosan nem létezik → `N/A`, és ezt írd is ki a kör lépés-táblájába.
- Ha a subagent bizonyíték nélkül jelentett, **kérd újra** tőle a hiányzó adatot, mielőtt döntesz. A saját feltételezésed nem pótolja a futtatást.

> **Az `EV7` javaslat-sorai a NEM-lokális kategóriák env-változóit mérik.** Ha a parancs `REMOTE_BASE_URL=…`-t állít, de ez a változónév a futtatott teszt-kódban nem szerepel, akkor a beállítás **dekoráció**: a „dev" futás bájtra ugyanaz volt, mint a lokális — miközben a parancs, a `results.json` `<field:f_environment>` mezője és a napló mind devnek látszik. A sor **nem állítja meg a futást** (egy `pytest.ini`-ből olvasott kapcsoló hamis pozitív lenne), de a `results.json` `suggestions` tömbjébe is bekerül: nézd meg, melyik változót olvassa valójában a kód, és vagy a kódot kösd be, vagy a parancsot javítsd a **tényleges** kapcsolóra.

**Plan-hiány kezelése (TR4) — nem kód-bug, ne indíts rá fixert.** Ha a jelentés `## Plan-hiány (TR4)` szekciója nem üres (a runner azért hagyott ki egy tesztcsoportot, mert egy futtatási részlet nincs a `<terv-fájl>`-ban — pl. nincs leírva a lokális Keycloak indítása, hiányzik a teszt-user vagy a token-szerzés):

1. **Nézd meg magad a `<terv-fájl>`-ban** — a runner tévedhetett, vagy más szekcióban van. Ha ott van, add át neki explicit, és futtasd újra azt a csoportot.
2. **Ha tényleg hiányzik:** ez a **terv hiánya**, nem az implementációé — a javító ágens nem tudja megjavítani (nem a kód a hibás), ezért **ne indíts javítót rá**. A terv hibája a VD3b szerint megy: ha a hiányzó futtatási részlet a projekt meglévő forrásaiból (a `conventions.md`, a repó) egyértelműen pótolható, az mechanikus kiegészítés, te írod be; különben tartalmi hiány — a hívó `drift` paramétere szerint (teljes flow: drift, `<status:drift_reason_missed>` okkal). A drift indoklása **tételesen felsorolja, mi hiányzik** és melyik teszthez kell — például: *„A(z) `<tesztcsoport>` nem futtatható: a `<terv-fájl>` nem tartalmazza a(z) `<hiányzó adat>`-ot (pl. a lokális Keycloak indítási parancsát és a teszt-user adatait). Ez tervezési hiány, nem kód-hiba — az `as-test-runner` szándékosan nem találgat. A `<sec:testing_strategy>` szekciót kell önhordóan kiegészíteni (TC1/a)."* A terv státuszához nem nyúlsz: a drift beépítése után a dokumentum a helyén változik.
3. **A lefutott tesztcsoportok eredményét ettől függetlenül naplózd** a kör riportjába — a kör FAIL, a kihagyott csoport a lépés-táblában „<status:skipped> — plan-hiány" sorként jelenik meg.

### 2. Statikus réteg — statikus ellenőrzések, Sonar + kódreview egy batchben (RV1/RV2/VD13)

> **Miért itt, a nehéz tesztek ELŐTT (VD13)?** A statikus ellenőrzések, a Sonar és a review **nem igényelnek futó stacket** — és mindkettő olyan hibákat talál, amiknek a javítása **megváltoztatja a kódot**. Ha a nehéz tesztek (E2E + regresszió) előbb futnának, minden statikus finding ára egy eldobott E2E-futás lenne: a fix után a stack-et úgyis újra fel kell húzni. A hurok költségének nagy részét épp ez adja (VD10), ezért a sorrend: **olcsó → statikus → drága**.
>
> **Körtípus (VD10/RV2):** **teljes** körben mind fut. **Gyors** körben csak az(ok), ami(k) a visszaigazolandó bukás forrása volt(ak):
> - statikus ellenőrzés bukása (`static: <név>`) → csak az az ellenőrzés fut újra (`--only <név>`);
> - Sonar-eredetű bukás (`Sonar QG: …`) → a Sonar-elemzés és a kapu újra fut, a review nem;
> - review-tétel (`MF-NN`) → az `as-reviewer` gyors körös futása: megkapja az előző kör review-ját és a javítás diffjét, és az előző kör nyitott tételeiről mondja meg, lezárultak-e (a teljes diff újra-review-ja tilos);
> - egyébként a lépés **kimarad**, a lépés-táblába `<status:skipped> — gyors kör` sor kerül.
>
> **Az ellenőrzések eredményét EGYÜTT értékeled** — lásd a 2/c pontot. Ne indíts javítást a statikus ellenőrzések vagy a Sonar findingjeire, amíg a review is le nem futott ugyanabban a körben.

#### 2/a. Statikus ellenőrzések és a Sonar Quality Gate — `static-checks.py` + `sonar-gate.py` (ne riportot olvass)

**Egy lista, helyben és a PR körében is.** A statikus és biztonsági ellenőrzéseket (a Sonar-elemzés indítása, lint, típus-ellenőrzés, függőség- és titok-szkenner) a `conventions.md` `## <sec:cv_static_checks>` táblája sorolja fel, soronként a parancs szó szerint — a pipeline csak a környezetet adja, a parancsot nem. A futtatás és az ítélet gépi:

```bash
python3 <platform-scripts-mappa>/static-checks.py \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN
```

- **`exit 0`** → minden ellenőrzés zöld, és az elemzések (a `Bukás` oszlopban `sonar-gate`) elindultak;
- **`exit 1`** → legalább egy ellenőrzés bukott: a kiírt `static: <név>` itemek a kör bukott elemei (`Must fix`), a napló a kör mappájában (`static-<név>.log`) — ezt a javító ágens kapja, te nem olvasod el;
- **`exit 4`** → egy elemzés **el sem indult** (a parancsa nem nulla kóddal tért vissza, egy SARIF-ot adó eszköz nem adott SARIF-ot, vagy a `local` módú Sonar szerver nem indítható — a script a keret saját, címkés konténerét kérdés nélkül elindítja vagy létrehozza, ha nem fut, és a ciklus első elemzése előtt alap-scant futtat; egy hitelesítést követelő vagy címke nélküli konténer is ez az eset —, vagy a helyi gépre mutató `remote` Sonar nem fut: annak elindításáról a felhasználót kérdezed, nem indítod magadtól): ez környezeti hiba, nem a kód bukása — **a hurok megáll** (VD5, a 2. nem javítható eset);
- **SARIF-küszöbös sor** (`sarif: <fájl> ≥ <súlyosság>`): a küszöb feletti találat **tételenként** bukott elem (`static: <név>: <szabály> <fájl:sor> (<súlyosság>)`), a küszöb alatti csak a riportba kerül; a javító ágens a tételeket kapja, nem a nyers naplót;
- **`exit 2`** → a `conventions.md`-ben **nincs ilyen szekció**: ez projekt-konfigurációs hiány — a statikus lépés nem találgat parancsot. **STOP + humán**: kérd a szekció pótlását a `00-project-setup` sablonja szerint (ha a projektnek nincs ilyen ellenőrzése, egy kimondottan üres listával). Magad ne írd át a `conventions.md`-t.

**A keret helyi Sonar-konténere (`local` mód) a validálás végén leáll** — a PASS és a megállás ágán is, a lezáró commit előtt: `python3 <platform-scripts-mappa>/sonar_common.py stop-local conventions.md` (csak akkor állítja le, ha ez a futás indította; a tár megmarad, a következő validálás `start`-tal indítja, alap-scan nélkül).

Ha a lista tartalmaz Sonar-elemzést, utána a kaput a `sonar-gate.py` értékeli az API-ból — a `sonar-report.md`/`.html` bizonyítéknak marad, de **nem olvasod el**:

```bash
python3 <platform-scripts-mappa>/sonar-gate.py \
  --out specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/sonar-report.md
```

A kilépő kód dönt, nem a saját ítéleted:
- **`0`** → Quality Gate OK (a `MINOR`/`INFO` találatok nem blokkolnak);
- **`1`** → QG FAIL **finding miatt** — a kiírt `BLOCKER`/`CRITICAL`/`MAJOR` lista a javító-taskok forrása (a szűrés már megtörtént, nem neked kell);
- **`3`** → QG FAIL **küszöb miatt, blokkoló finding nélkül** — ez a **QG1 ág** (lásd lent): tilos üres hibalistával fixert indítani;
- **`0` és `VERDICT: SKIPPED`** → a futásban döntő mező (a fejlesztő gépén a `Sonar mode in cycle`, a központi CI-ben a `Sonar mode in CI`) `none`-t mond, a réteg nem fut: ez **nem** zöld Quality Gate (a riport is ezt mondja), tételt nem vesz fel;
- **`2`** → használati hiba (nincs URL/projectKey/token, vagy a döntő Sonar-mező hiányzik/ismeretlen) → a kapu az `as-test-runner` subagenten keresztül fut, a régi módon; ha így sem kérdezhető le, az környezeti hiba — **a hurok megáll** (VD5, a 2. nem javítható eset).

> **A Sonarról az `as-test-runner` hívásában is rendelkezz** — a subagent nem találgat: ha nem mondod meg, **futtatja**. Mivel az elemzést a statikus lépés indítja, az `as-test-runner` hívásában írd ki explicit, hogy *„Sonar: kihagyva ebben a körben"* — kivéve, ha a `sonar-gate.py` `exit 2`-je miatt épp rá bízod a kaput (akkor *„Sonar: fusson"*). A jelentésben ilyenkor `kihagyva (a hívó kérésére)` áll, ami **nem** PASS és **nem** N/A: a kör értékelésénél ne minősítsd zöldnek, és ne is vegyél fel rá javítandó tételt.

A subagent jelentése alapján:
- **Quality Gate PASS / N/A:** a kör-mappába került `sonar-report.html` és `.md` riportok tájékoztató jellegű `MINOR`/`INFO` találatai nem akadályozzák a validálást.
- **Quality Gate FAIL vagy bármelyik gyors teszt FAIL:** **ne indítsd el a 3. lépést (nehéz tesztek)** — a kör eredménye FAIL, lépj a naplózásra, majd a hurok FAIL ágára. A javítás munkalistájának összeállításakor csak a `BLOCKER`, `CRITICAL` és `MAJOR` szintű Sonar-találatokat tekintsd kötelezően javítandó akadálynak (a subagent az összeset jelenti, a szűrés itt, nálad történik).
- **Quality Gate FAIL, de nincs `BLOCKER`/`CRITICAL`/`MAJOR` találat (QG1 — a `sonar-gate.py` `exit 3`-a):** a kaput nem finding, hanem **küszöb** buktatta (lefedettség, duplikáció, új kód minőségi kapuja) — a szkript kiírja, melyik feltétel és milyen értékkel. Ilyenkor **tilos** üres hibalistával fixert indítani — a hurok üresben forogna. Teendő:
  - Ha a `sonar-report.md`-ből egyértelmű a bukott feltétel és az **kód-oldalon javítható** (tipikusan: hiányzó teszt-lefedettség az új kódon) → vedd fel konkrét tételként a munkalistára (pl. *„Fedd le tesztekkel a `<fájl>` új ágait — a QG coverage küszöbe X% alatt van"*), és a `--failed-item` neve a bukott feltétel legyen (pl. `Sonar QG: coverage on new code`).
  - Ha a bukott feltétel **nem a ciklus hatókörében** javítható (pl. örökölt duplikáció, projekt-szintű küszöb) → ez nem kód-bug: **a hurok megáll** (VD5, a 7. nem javítható eset), a hibaleírás megnevezi a bukott feltételt, és két javaslatot ad (a küszöb felülvizsgálata a `conventions.md`-ben, vagy külön ciklus). Ne indíts javítást.

#### 2/b. Kódreview — `as-reviewer` subagent (RV1)

> A review a **gyors tesztek után, de a nehéz tesztek előtt** fut: a diff ilyenkor már fordul és unit-szinten zöld, tehát nem félkész kódot nézünk, viszont a findingjai még azelőtt javíthatók, hogy bármi drágát futtattunk volna rá.

1. **Indítsd az `as-reviewer` subagentet** (a telepített definíciója, a nevén hívva), átadva neki:
   - **a ciklus diffjét, fájlként:** a ciklus branch és a fő branch közötti diffet (a `conventions.md` Merge stratégiájában megnevezett target branch-hez képest) **a `review-diff.py` írja fájlba, te az útját adod át** — ne bízd a subagentre: több platformon nem tud parancsot futtatni (EX1). A diff a ciklus kódjára szűkül — ez a fázis egyik legnagyobb token-tétele —, és a te kontextusodba sem kerül:
     ```
     python3 <platform-scripts-mappa>/review-diff.py --target <target> --exclude <generált-könyvtár> \
       --out specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/review-input/review.diff
     ```
     A `--exclude` a `conventions.md`-ben **generáltként** megnevezett könyvtár (tipikusan `dist/`, `build/`, `docs-generated/`), könyvtáranként egy kapcsoló; **gyors körben** `--since <pillanatkép>` is: az előző kör `scope-before.json`-jának `stash` értéke (ha üres, a `head`-é) — így a diff csak a javításé. A diff alapja a target branch és a `HEAD` merge-bázisa, a másik oldala a **munkafa** (a követett és a nem gitignore-olt új fájlok): a javító hurok commitolatlan javításai is benne vannak. **Kimarad:** a `specs/**`, a lockfile-ok, a generált könyvtárak és **a keret fájljai** — a telepített keretfájlok (minden `alespec-install.json` listája és maguk a nyilvántartások), a `conventions.md` és a `.alespec-*/` mappák a `.alespec-hooks/` kivételével (a hookot a projekt tölti ki — az a projekt kódja). Indok: a tervezési dokumentumok diffjének átnézése **tiszta duplikáció** — a `spec.md`-t, a `<terv-fájl>`-t és a `conventions.md`-t az as-reviewer amúgy is **teljes fájlként, külön** megkapja, és az ítéletét azok **aktuális** tartalmához méri, nem a változásukhoz; a keret fájljait a telepítő vagy a `00` írja, nem a ciklus — a változásuk nem a ciklus munkája; a generált kimenet és a lockfile-ok pedig nem review-tárgyak. **A teszteket NE zárd ki** — a teszt-kód review-ja a legértékesebbek közé tartozik (egy hiányzó mock-stub például csak ott látszik). A `review-input/` mappa elrejti magát a git elől: nem commitolódik, a commitokból újra előállítható. A script egyetlen összesítő sort ír (a fájlok száma a diffben, a kimaradt keretfájlok száma) — add át a subagentnek a review fejlécének `<field:f_what_reviewed>` sorához. `exit 2` (nincs git, a target nem oldható fel) → környezeti hiba, nem kód-bug: a review nem indítható, **a hurok megáll** (VD5, a 2. nem javítható eset), a hibaleírás a script hibasorát idézi.
   - a `conventions.md`-t, a `<terv-fájl>`-t és a `spec.md`-t,
   - **a kör review-jának útvonalát:** `specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/code-review.md` — minden kör saját fájlt kap, egy korábbi kör review-ja sosem íródik felül;
   - **gyors körben:** az előző kör review-ját is (`…/<val-mappa>/round-<előző>/code-review.md`), azzal az explicit kéréssel, hogy az előző kör nyitott tételeiről mondja meg, lezárultak-e, és csak a javítás diffjét nézze (a teljes diffet nem).
2. A subagent a jelentést a kör mappájába menti: **`specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/code-review.md`**.
   > **Ha a subagent nem fut le, vagy nem készít `code-review.md`-t:** ez **nem** kód-bug, ezért **nem indítasz fixert**. A teendőt a **hiba típusa** dönti el — ne mérlegelj, nézd meg a hibaüzenet szövegét:
   > - **Platform-korlát** (a szövegben kvóta/keret/limit szerepel — pl. „usage limit", „quota exceeded", „reached its usage limit", vagy egy keret-reset dátum): **NE próbáld újra.** A második hívás determinisztikusan ugyanabba fut, és egy kört pazarol el. Ugorj azonnal a megállás ágára (VD5, a 2. nem javítható eset), és a hibaleírásba és a konzol-üzenetbe **másold be a hibaüzenetet szó szerint** (a reset-dátummal együtt) — a döntés (admin-engedély, várakozás a resetig, másik modell-pool) a felhasználóé, nem a tiéd.
   > - **Minden más hiba** (időtúllépés, egyszeri összeomlás, üres válasz): próbáld újra **egyszer**.
   >
   > Ha a subagent így sem futtatható: **STOP + humán** a „Hol járunk" fejléccel — kérdezd meg, hogy próbáljam-e újra, vagy végezzem el a review-t közvetlenül az `as-reviewer.md` szempontjai szerint a fő ágensben.
   >
   > **🔴 Ha a fallback ágra mész (a review a fő ágensben készül), a jelentés eredetét KÖTELEZŐ jelölni.** A fallback más modellen és szűkebb kontextusban fut, mint az `as-reviewer` subagent, ezért rendszeresen gyengébb lelet — aki később a riportot olvassa, ezt lássa:
   > - a kör `code-review.md`-jének fejlécébe egy sor: **Készítette:** fő ágens (fallback) — az as-reviewer subagent nem volt futtatható: <ok>;
   > - a kör lépés-táblájában a lépés neve `kódreview — a fő ágens végezte (az as-reviewer nem volt futtatható)` legyen, **soha ne** `as-reviewer subagent`;
   > - az `## <sec:closing_summary>` szekcióba írd be, hogy a subagent-review pótlása ajánlott;
   > - és egy **második kötelező sor** a fejlécbe: **Szempontlista:** mind a <N> pont végigjárva (vagy a kihagyott pont megnevezése, indoklással). Enélkül a fallback szigora ismét önbevallás.

   > **🔴 Fallback módban UGYANEZT a listát kell végigjárnod, tételesen (RV-FB1).** A fallback nem „egy gyors diff-összegzés": az `as-reviewer` subagent szempontlistája alább **szó szerint** ott van, és fallback esetén **te** vagy a reviewer. Menj végig **minden** ponton, és a `code-review.md`-ben nevezd meg, hol teljesül vagy hol nem — különösen a **Teszt lefedettség** ponton: egy éles ciklusban épp a fallback ág futott, és épp ez a pont maradt ki, ezért nem derült ki, hogy a „megírt" tesztek üres vázak (`assert True`). A fallback jelölése (fentebb) az **eredetet** rögzíti, nem a szigor csökkentését engedi meg.

<!-- INCLUDE:shared/review-checklist.md -->

3. **Értékeld a jelentést:**
   - **A fejlécben `<field:f_review_state>` = `<status:review_running>`** → az as-reviewer **nem fejezte be** a jelentést (megszakadt futás — RV-INC). A review-kapu **nem zárható le vele**: sem zöldre, sem FAIL-re. A már kiírt tételek viszont **valósak, csak hiányosak** — ne dobd el és ne írd felül őket; kezeld a lépést a 2. pont hiba-ága szerint, és a részleges tételeket vidd tovább a következő review bemenetébe. A `validate-gate-check.py` ezt gépileg is elbukja.
   - **A `## <status:must_fix>` szakasz üres** (és a fejlécben `<field:f_review_state>` = `<status:review_finished>`) → a review-kapu ✓. Ha a Sonar is zöld, a statikus réteg zöld → mehet a 3. lépés (nehéz tesztek).
   - **Van tétel a `## <status:must_fix>` szakaszban** → a **kör FAIL** (nem külön hurok!): a tételek a kör „<sec:round_findings>” táblájába kerülnek (a `round-log.py close --findings-file` fájl `findings` listája), és a naplózásnál `--failed-item`-ként adod át őket.
     > **🔴 Item-név review-tételnél:** a kör `code-review.md`-jében szereplő tétel **azonosítója** legyen (`MF-01`, `MF-02`, …), soha ne a parafrazeált szövege — a leállási korlát szó szerinti névegyezésre épül (ugyanaz a szabály, mint a `DoD-NN`-nél). Ha az as-reviewer nem adott azonosítót, **pótold a `code-review.md`-ben** sorfolytonosan, mielőtt naplózol.
   - **A `<status:suggested>` és a `<status:nice_to_have>` tétel:** **nem blokkol**, és nem kérdezel róla — a saját hatáskörödben döntesz. Ha a tétel a ciklus hatókörén belül van és kockázat nélkül javítható, a javítás része lesz (a következő kör úgyis leteszteli); ha hatókörön kívül esik vagy bizonytalan, nem javítod — ne kezdj scope creepet. Mindkét esetben a kör táblájába kerül, és a `<field:f_what_became>` mutatja a sorsát (`<status:finding_fixed>`, vagy `<status:finding_wontfix> — <indok>`). **Soha nem** kerül a `--failed-item`-ek közé.

#### 2/c. A findingok összevonása — egy fix-batch (VD13)

A bukott statikus ellenőrzések, a Sonar `BLOCKER`/`CRITICAL`/`MAJOR` találatai és a nyitott `<status:must_fix>` findingok **ugyanannak a körnek a bukott elemei**: egy munkalistára kerülnek, egy `failure-counter.py` hívásba, és **egy javító-menetben** javulnak (statikus és Sonar-eredetűek → `as-implement-fixer`, review-eredetűek → `as-review-fixer`; ha mindkettő van, a hurok 7. pontja szerinti sorrendben: előbb az `as-implement-fixer`, utána ugyanabban az iterációban az `as-review-fixer`). Így egy körhöz **egy** pillanatkép és **egy** kapu-pár tartozik (VD3a), és egy javítási kísérlet a közös számlálón.

**Ha a statikus réteg bármelyik fele bukik, a nehéz teszteket (3.) NE indítsd el** — a kör eredménye FAIL, lépj a 4. lépés kapuira csak annyiban, amennyi bizonyíték már rendelkezésre áll, majd a naplózásra és a hurok FAIL ágára.

### 3. Nehéz tesztek és regressziós ellenőrzések (`as-test-runner` subagent)

> **Körtípus (VD10):** **teljes** körben a nehéz tesztek + a **teljes** regressziós készlet fut. **Gyors** körben ez a lépés **kimarad** — kivétel: ha a javítandó bukás maga nehéz teszt volt, akkor **kizárólag az az egy item** fut (VD10/3).

Csak akkor futtasd, ha az **1. és a 2. lépés is zöld volt** — a nehéz tesztek csak olyan diffre érdemesek, ami már statikusan tiszta. **Elsődlegesen szkripttel** — ugyanaz a tábla, más típus-szűrő:

```bash
python3 <platform-scripts-mappa>/run-tests.py \
  specs/cycle-NN-<cycle-name>/<terv-fájl> \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN \
  --type nehez --phase <status:phase_validate> --append
```

A tábla `<field:f_preparation>` oszlopa (a tábla végén) indítja a stacket és építi a csomagot — egy futtatható szkripttel —, a `<field:f_prerequisite>` csak **ellenőriz** (elérhetőségi próba), a `Takarítás` bont — akkor is, ha a futtatás elszállt. **Az előkészítés vagy az előfeltétel bukása környezeti hiba, nem tesztbukás:** a futtató a sort `ENV` státusszal írja, és `exit 4`-gyel tér vissza — a kör az első érthető üzenettel megáll (melyik sor, melyik parancs, a kimenet vége), javító ágens nem indul, és a `failure-counter.py` csak `--result ENV` nyomot kap (nem számlálódik); a záró üzenet a környezet rendbetételét kéri, utána a kör újraindítását, a hibaleírás `<field:f_fv_phase>`-a „nincs — környezeti hiba”. A régi, `<field:f_preparation>` oszlop nélküli táblában az `<field:f_prerequisite>` a régi jelentésével fut (a lint javasolja az áthelyezést). `exit 2` (nincs gépi tábla) esetén hívd az `as-test-runner` subagentet, most a nehéz tesztek (E2E + regresszió) lefuttatására — a `tasks.md` `TREG` jelölésű taskjai és a `<terv-fájl>` `<sec:regression_impact>` táblázata alapján. **Ugyanazt a kör-mappát add át, mint az 1. lépésben** (TR5) — egy körhöz egy mappa tartozik, a gyors és a nehéz tesztek artefaktumai egymás mellé kerülnek, és az `--append` a gyors menet `results.json`-jához fűz, hogy a kör-lefedettség kapuja mindkét menetet lássa. A subagent felelőssége a szükséges backend szolgáltatások/konténerek elindítása, a portütközés-elhárítás és az ideiglenes erőforrások takarítása (lásd az agent kontraktusát).

> **⚠ Átmeneti port-módosítás:** ha a subagent jelentése ideiglenes config-/port-csere kell, ellenőrizd, hogy a jelentés szerint sikeresen visszaállt-e az eredeti állapot; ha nem, állítsd vissza te (`git checkout -- <fájl>`), mielőtt a validate fázis véget ér — ez nem kerülhet be a ciklus diffjébe.

### 3/b. A próba-telepítés — ha a ciklus a telepítést érinti

> **Körtípus (VD10):** csak **teljes** körben fut, a nehéz tesztek **után**, a DoD- és a riport-kapuk **előtt**. **Gyors** körben kimarad (a következő teljes kör újra telepít).

Csak akkor futtasd, ha az 1–3. lépés zöld volt. A lépés a projekt hookját hívja (`.alespec-hooks/sandbox.sh`), egy **próba-célba** telepít — a közös fejlesztői környezet futó példányához **nem nyúl** —, és maga dönti el, kell-e futnia (a ciklus érinti-e a telepítést: teljes flow-ban a terv **<field:f_deploy_affected>** mezője, quick-flow-ban a ciklus diffje a `conventions.md` `## <sec:cv_deploy_conditions>` táblájának `files` mintáira; és a próba-telepítés **<field:f_trial_deploy_status>** és **<field:f_trial_deploy_mode>** mezője):

```bash
python3 <platform-scripts-mappa>/run-tests.py \
  specs/cycle-NN-<cycle-name>/<terv-fájl> \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN \
  --sandbox [--version <próba-verzió>]
```

A sorrendet a script tartja: `down` (a megszakadt futás maradéka) → `up` → `smoke` → bukáskor `diag` a lebontás **előtt** → mindig `down`; a kör mappájába `sandbox-log.md` és a `sandbox/` almappa (a diagnosztika és a smoke eredménye) kerül, a kör `results.json`-jához `sandbox` kategória fűződik. **Kilépő kód:**

| exit | jelentés | mit teszel |
|---|---|---|
| `0` | zöld, **vagy kimondott kimaradás** (a ciklus nem érinti a telepítést · nincs próba-cél: `not-needed` · még nem kész: `undecided` / `needed` / `planned`) | a kör lépés-táblájába a `próba-telepítés` sora a script kimenetének okával; az `undecided` / `needed` / `planned` állapotnál a záró üzenet egy mondatban ajánlja: döntsétek el a próba-telepítést, parancs: `/as-project-setup deploy` |
| `1` | a próba-telepítés bukott (a telepítés, az indulás vagy a smoke) | a kör FAIL; a tétel a diagnosztikával (`round-NN/sandbox/diag/`) az `as-implement-fixer`-hez megy, **ugyanazon a számlálón**, mint a többi bukás (a javító hurok szabályai szerint) |
| `4` | környezeti hiba (a próba-cél nem érhető el, hiányzó eszköz vagy hozzáférés) | **nem kódhiba:** a kör megáll az első érthető üzenettel, javító ágens **nem** indul, a számláló **nem** nő; a záró üzenet a környezet rendbetételét kéri, utána a kör újraindítását |
| `2` | ellentmondás (a próba-telepítés `ready`, de a hook váz; vagy a deploy-szakasz mezői hiányosak, ellentmondók) vagy ismeretlen hook-kód | megállás: a projekt-beállítás befejezetlen (`/as-project-setup deploy`), emberi döntés |

A próba-telepítés a `.alespec-env/deploy.env` `DEPLOY_LAST_SUCCESS` sorát **nem** írja — az a valódi, beolvasztott telepítés nyoma. A hookhoz (`.alespec-hooks/**`) a javító ágens nem nyúl: az a projekt fájlja; a telepítő készletet (a feltétel-tábla `files` mintái) viszont javíthatja.

### 3/c. A dev deploy — ha a ciklus a telepítést érinti, és a projekt kéri

> **Körtípus (VD10):** csak **teljes** körben fut, a próba-telepítés **után**, a DoD- és a riport-kapuk **előtt**. **Gyors** körben kimarad (a következő teljes kör újra telepít).

Csak akkor futtasd, ha az 1–3/b. lépés zöld volt. A lépés a ciklus kódját a **közös dev-környezetre** telepíti (a `conventions.md` `## <sec:cv_deploy>` parancsaival), health-checket és dev-tesztet futtat, és maga dönti el, kell-e futnia: a ciklus a `## <sec:cv_deploy_conditions>` feltételei szerint érinti-e a telepítést (teljes flow-ban a terv **<field:f_deploy_affected>** mezője, quick-flow-ban a ciklus diffje a `files` mintákra), a **<field:f_dev_deploy_validate>** `yes`-e, a **<field:f_dev_deploy_route>** illik-e a projekt útjára, és a **<field:f_deploy_state>** `ready`-e. A PR körében (`pr-validate`) nem telepít; a ciklusvég javító hurkában (`dev-test` kör-mappa) `ready` deploy mellett mindig fut, a léptetett verzióval:

```bash
python3 <platform-scripts-mappa>/run-tests.py \
  specs/cycle-NN-<cycle-name>/<terv-fájl> \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN \
  --dev-deploy [--version <próba-verzió>]
```

A sorrendet a script tartja: az előfeltétel-ellenőrzés (ha ki van töltve) → a deploy a verzióval (a `{version}` helyén üresen a ciklus-címke, `<VERSION>-cycle-NN-<rövid commit>`) → a health-check a **<field:f_deploy_rollout_timeout>**-ig → a futó verzió lekérdezése (ha ki van töltve) → a `<status:phase_dev_test>` sorok (teljes flow-ban a terv gépi táblája a projekt-tábla állandó készletével, quick-flow-ban a projekt-tábla) → bukáskor a **<field:f_deploy_diagnostics>**. A kör mappájába `dev-deploy/` kerül (a `dev-deploy.md` és a naplók), a kör `results.json`-jához `dev-deploy` kategória. A `dev-test` kör-mappában a lépés új kísérlet-blokkot nyit a `test-report/dev-test/dev-test-report.md`-ben, és a dev-teszt eredményét a mappa gyökerébe is írja (a ciklusvég riport-kapuja ebből dolgozik); a kör `dev-deploy.md`-je a kísérlet-blokkra mutat. **Kilépő kód:**

| exit | jelentés | mit teszel |
|---|---|---|
| `0` | zöld, **vagy kimondott kimaradás** (nem érinti a telepítést · `no` · `undecided` · az útvonal nem erre az útra szól · a deploy nem `ready` · a PR köre) | a kör lépés-táblájába a `dev deploy` sora a script kimenetének okával; `undecided` vagy nem kész deploy mellett a záró üzenet egy mondatban ajánlja: döntsétek el, parancs: `/as-project-setup deploy` |
| `1` | a deploy, a health-check, a futó verzió vagy a dev-teszt bukott | a kör FAIL; a tétel a diagnosztikával (`round-NN/dev-deploy/`) az `as-implement-fixer`-hez megy, **ugyanazon a számlálón**; a dev-környezet a bukott verzión marad — a következő teljes kör újra telepít, a visszaállítás a hurok megállásáé |
| `4` | környezeti hiba (bukott előfeltétel-ellenőrzés, elérhetetlen cél, a dev-teszt környezeti hibája, vagy a deploy-lánc első futásának bukása) | **nem kódhiba:** a kör megáll az első érthető üzenettel, javító ágens **nem** indul, a számláló **nem** nő; a megállásnál a visszaállítás fut (*Megállás*) |
| `2` | ellentmondás (a deploy-szakasz vagy a feltétel-tábla hiányos, ellentmondó; a dev-teszt sora cellahibás) | megállás: a projekt-beállítás (`/as-project-setup deploy`) vagy a tábla javítása, emberi döntés |

**Egy megerősítés, a futás elején** — a hívó skill kéri, ha a `--dev-deploy --dry-run` `DEV-DEPLOY: <ui:mk_dd_yes>`-t ír; ez a hurok minden körére szól (a javító kör újra telepíthet). A `dev-test` kör-mappában nem kérdezel: a ciklusvég megerősítése a hurok köreire is szól. A lépés a `.alespec-env/deploy.env` `DEPLOY_LAST_SUCCESS` sorát **nem** írja, és a teszt-környezetet **nem** állítja vissza: zöld végén a példány marad, a visszaállítás a hurok megállásakor fut (`run-tests.py --deploy-failure <a kör-mappa>`, lásd *Megállás*).

### 3/d. A `08` kapuinak korai jelzése — figyelmeztetés

**Teljes** körben, a 3/c után (ha a projektnek van teszt-leltára, a quick-flow-ban is): a generált dokumentáció két saját kapuja **figyelmeztetésként** fut — nem bukás, nem javító tétel, a számláló nem nő:

```bash
python3 <platform-scripts-mappa>/test-inventory-check.py --conventions conventions.md
python3 <platform-scripts-mappa>/tc8-gate-check.py specs/test-conventions.md
```

A kör blokkjába egy sor: „a `08` kapui: N új tesztfájl leltár nélkül · M regiszter-hiba” — a `08` ebből tudja, mi vár rá. A javítás a `08`-é (a validálás javító köre a `docs-generated/**`-hoz és a `specs/test-conventions.md`-hez nem nyúlhat).

**Egy funkció csak akkor kész, ha minden teszt, a Sonar és a kódreview is átment.** Részleges PASS nem elfogadható: ha bármelyik teszt, a Sonar vagy a review hibázik, az egész validate FAIL.
