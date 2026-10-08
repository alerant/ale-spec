# Minőségi kapuk, döntési napló és review

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

## 14. Sonar minőségellenőrzés

A validate fázis (07) SonarQube-elemzést futtat. A `conventions.md` `## Sonar minőségellenőrzés` szakasza **kötelező**: az `00` interjúja tölti ki (van-e központi szerver, hol élnek a scanner-beállítások, kizárások, lefedettségi riport, Quality Gate), és utána egyetlen fázis sem kérdez rá — a Sonar a szakasz alapján automatikusan fut. Az `00` kapuja hibát ad, ha a szakasz vagy a `Sonar mode` mező hiányzik.

**A `Sonar mode` mező dönt** (a `conventions.md` Sonar-szekciójában, kötelező, nincs alapértéke): `local` — **a keret kezeli** a szervert: projektenként egy saját, `ale-spec.managed=local` címkés konténer, tartós nevesített kötettel, csak a helyi csatolón (`127.0.0.1:<port>`), **token nélkül**; ha nincs központi szerver, ez az alap · `remote` — minden szerver, amelyet **nem a keret kezel** (a központi szerver, és a fejlesztő gépén tartósan futó, előre beállított, tokenes Sonar is): kötelező adatai a `.alespec-env/sonar.env`-ben (`SONAR_HOST`, `SONAR_PORT`, `SONAR_SCHEME`) és a token (`SONAR_TOKEN`) a `.alespec-secrets/`-ben vagy a környezetben — hiányzó adatnál a `sonar_common.py check` a nevével és a helyével bukik · `none` — a réteg kimarad, de **csak a felhasználó kifejezett utasítására**, indoklással rögzítve (`Sonar mode: none — <ki, mikor>`; indoklás nélkül hiba): a `sonar-gate.py` `VERDICT: SKIPPED`-et ír, és ez **nem** zöld Quality Gate. **Az adatok a `.alespec-env/`-ben** élnek, nem a `conventions.md`-ben (a szakasz a döntéseket tartja); a betöltési sorrend: környezeti változó → `.alespec-secrets/` → `.alespec-env/`. A projekt-kulcs ciklusonként külön, mindkét módban (`<projekt-kulcs>-cycle-NN`, a scanner parancsában `{cycle}`). **A régi beállítás-alak** (lásd a [Telepítés](installation.md) ⚠-dobozát) nem olvasódik: `exit 2` a kézi lépésekkel (vagy `/as-project-setup`). `local` módban a tokent kapó scanner-parancs és a saját Sonar-riport generátor figyelmeztetést ad (nem bukás).

**Folyamat:**
1. **A keret konténere** (`local` mód): a `static-checks.py` a `sonar` sor előtt a keret saját, címkés konténerét indítja — ha nincs, létrehozza (`podman run … --label ale-spec.managed=local -p 127.0.0.1:<port>:9000 -e SONAR_FORCEAUTHENTICATION=false -v <kötet>:/opt/sonarqube/data`), ha leállt, `start`-olja —, megvárja az `UP`-ot, és `UP` szervernél is megnézi a token nélküli hozzáférést. A futás végén a `sonar_common.py stop-local` leállítja — csak azt, amelyet a futás indított; a tár megmarad. Címke nélküli konténerhez (például egy régi, kézzel indított `sonarqube`-hoz) a keret nem nyúl; egy hitelesítést követelő címkés konténer, a hiányzó konténer-futtató vagy a sikertelen indítás `exit 4` (környezeti hiba), az okot megnevező üzenettel. **Az „új kód” mérése:** a ciklus első elemzése előtt egy **alap-scan** fut a ciklus kiinduló állapotán (a fő ággal közös pont), egy önálló helyi klónban (`git clone` + `checkout --detach <merge-base>` — a `git worktree` és a `--shared` klón a scanner-konténerben nem nyitható meg), és minden `local`-scan `-Dsonar.scm.disabled=true`-val és rögzített `sonar.projectVersion`-nel fut (a `static-checks.py` fűzi a sorhoz). Így az „új kód” pontosan a ciklus változása: a ciklus korábban commitolt kódja sem számít „régi”-nek, a régi hiba kívül marad. A tár tartós, ezért az alap-scan ciklusonként egyszer fut; a ciklus lezárása (`roadmap-close.py`) törli a ciklus kulcsát. **`remote` módban** a szervert nem a keret kezeli: ha a címe a helyi gépre mutat, és nem fut, a validálás nem indítja el magától — a felhasználót kérdezi.
2. Scanner futtatása a `conventions.md` „Statikus és biztonsági ellenőrzések” listájából (a projekt teszt-tooling scriptjével) — a lista elemeit a `static-checks.py` futtatja szó szerint, a Sonar-elemzés is ide tartozik. **A Sonar csak ezen az úton fut:** a gépi tesztfuttatási táblába nem kerül Sonar-parancs (a cella-lint jelzi), és a Sonar-riportot csak a `sonar-gate.py` állítja elő — a `conventions.md` riport-táblájába nem kerül projekt-saját Sonar-riport generátor.
3. A riportok az **aktuális validálási kör mappájába** kerülnek (`test-report/validate/round-NN/sonar-report.md` + `.html`); a Quality Gate FAIL non-zero státusszal áll meg.
4. **A Quality Gate kiértékelése determinisztikus — a `sonar-gate.py` végzi a Sonar Web API-ból** (`/api/qualitygates/project_status` + `/api/issues/search`), nem a riport LLM-es elolvasásával. A kilépő kód dönt:
   - **`0`** — QG OK (a `MINOR`/`INFO` találatok nem blokkolnak);
   - **`1`** — QG FAIL **finding miatt**: a kiírt `BLOCKER`/`CRITICAL`/`MAJOR` lista `fájl:sor + üzenet` alakban a javító-taskok forrása (a severity-szűrés már megtörtént);
   - **`3`** — QG FAIL **küszöb miatt, blokkoló finding nélkül** (QG1): a szkript megnevezi a bukott feltételt (pl. `new_coverage: 71.2 (küszöb: < 80)`). Ilyenkor **tilos üres hibalistával fixert indítani** — vagy konkrét lefedettségi task készül, vagy STOP + humán;
   - **`0` + `VERDICT: SKIPPED`** — a `Sonar mode: none` kimondta, hogy a réteg nem fut;
   - **`2`** — használati hiba (hiányzó URL/projectKey/token, vagy hiányzó/ismeretlen `Sonar mode`) → a Sonar a `test-runner` subagenten keresztül fut, a régi módon.

   A `--out` kapcsolóval a szkript a `sonar-report.md` bizonyítékot is legenerálja a kör-mappába (TR3).

   > **⚠ A Quality Gate tipikusan CSAK az új kódot méri.** Egy örökölt `BLOCKER` mellett is lehet `OK` a gate — élő SonarQube-on ellenőrizve. (Egy viszonyítási pont nélküli első elemzés kapuja üres és zöld: `local` módban ezt az alap-scan zárja be, `remote` módban a szerver beállítása dönt.) Ha a projekt ezt a rést be akarja zárni, a `--fail-on BLOCKER` (vagy `BLOCKER,CRITICAL`) kapcsolóval a szkript zöld gate mellett is FAIL-t ad. **Szándékosan opt-in:** régi kódbázison bekapcsolva a hurok a ciklus scope-ján kívüli, örökölt findingokra kezdene javító-taskokat gyártani.
5. **PASS:** a validálás folytatódik. **FAIL:** a hibák a kör riportjába és a kör munkalistájába (`round-NN/validate-task.md`) kerülnek, a `tasks.md` státusza `Validálásra kész [validate-loop]` lesz, és az **07 önjavító hurok** elindítja az `implement-fixer` subagentet (06 fix-mód) a Sonar-hibák javítására, majd gyors körrel újra-validál — legfeljebb három javítási kísérletig (lásd a 16. szakaszt).

**Módosítások detektálása — „új kód”:** `remote` módban a SonarQube a saját beállítása szerint (jellemzően az SCM / Git Blame adatokból és a viszonyítási pontból) választja külön az **új hibákat** az örököltektől. `local` módban a keret **kikapcsolja az SCM-et** (`-Dsonar.scm.disabled=true`), és az „új kód” a ciklus alap-scanjéhez mér: a Sonar a sorokat és a hibákat az előző elemzéshez illeszti, nem a commit dátumához — enélkül a ciklus az alap-scan ELŐTT commitolt kódját „régi kódnak” venné, és a kapu semmit nem mérne (élő SonarQube-on mérve).

**A PR köre `local` Sonar mellett (`Sonar in CI`).** A CI-ben nincs, akitől kérdezni lehetne, ezért központosított SDD-nél, `local` módban az `00` előre megkérdezi, indíthatja-e a CI a keret Sonar-konténerét a futtatón (a friss konténeren az alap-scan minden futásban lefut): a válasz a `conventions.md`-be kerül (`Sonar in CI: container` / `none`). Ha a mező hiányzik, a PR köre nem találgat: emberi döntésre megáll (`exit 2`), és a hibaleírás megnevezi a mezőt. A konténer feltételei a futtatón: [Központosított CI](centralized-ci.md).

**A statikus tábla `Fázis` oszlopa.** A `## Statikus és biztonsági ellenőrzések` tábla negyedik oszlopa mondja meg, melyik fázis futtatja a sort: `implement`, `validate`, vagy mindkettő. `implement` csak gyors, szerver nélküli ellenőrzés lehet (lint, típus-ellenőrzés, gyors titok-szkenner) — ezeket a `06` a fázis végén futtatja (`static-checks.py --phase implement`), és a bukást maga javítja; a `sonar` sor és a nehéz szkennerek csak `validate` fázisúak (a `sonar` sor `implement` értéke hiba). A régi, háromoszlopos tábla minden sora `validate` (figyelmeztetéssel).

**További szkennerek, SARIF-küszöbbel.** Az `00` a Sonar után a projekt stackje szerint további biztonsági eszközöket ajánl (függőség-sebezhetőség: `npm audit`, OWASP Dependency-Check, `trivy fs`; SAST: `semgrep`; titok-szkenner: `gitleaks`; konténer-image: `trivy image`), lehetőleg konténerből futtatva. A `Bukás` oszlop alakja ilyenkor `sarif: <fájl> ≥ <súlyosság>` (pl. `sarif: {round}/semgrep.sarif ≥ high`): a `static-checks.py` feldolgozza a SARIF-ot, a küszöb feletti találat a kör bukott eleme — tételenként (szabály, `fájl:sor`, súlyosság) a javító ágenshez kerül, mint a Sonar `BLOCKER`/`CRITICAL`/`MAJOR` listája —, a küszöb alatti csak a riportba. SARIF nélküli eszköznél a bukás feltétele a nem nulla kilépő kód.

---

## 15. Döntési napló (imp-decision.md)

Az `imp-decision.md` az implement fázis (06) nehéz döntéseinek és zsákutcáinak naplója (`specs/cycle-NN-<cycle-name>/imp-decision.md`). Ha egy task megoldásához legalább 3 sikertelen kísérlet kellett:

```md
## T0XX — <rövid cím>

**Mi volt a gond:** <hiba tömör leírása>
**Mit próbáltunk:** <sikertelen kísérletek röviden>
**Mi lett a megoldás:** <a végül működő megközelítés>
```

---

## 16. Validációs riport (validation-report.md)

A `test-report/validate/validation-report.md` a validate fázis (07) futásait, a statikus ellenőrzések és a SonarQube eredményeit és a teszthibákat követi — **a PR körében ugyanez a fájl a `test-report/pr-validate/` mappában készül**, a quick-flow ciklusokban pedig az `as-validate-quick-flow` írja. **A fájlt nem kézzel írja az orchestrátor:** a `## Kör N` fejezeteket a `round-log.py` nyitja (`open`), tölti (`step`, `fix`) és zárja (`close`) — beleértve a `round-NN/` mappa létrehozását azonos sorszámmal —, az orchestrátor csak a szabad szöveges mezőket adja hozzá (a kör döntése, a DoD-indoklás). A bukások számlálója **nem a riportban él**: a `failure-counter.py` a mellette álló `failure-counter.json` gépi fájlba ír, determinisztikusan, nem az ágens kézzel.

**A riport emberi olvasásra készül.** A tetején egy mondat elmagyarázza a két körtípust: a **teljes kör** minden tesztet, a statikus ellenőrzéseket, a teljes kódreview-t, a Definition of done-t és a végén a tesztek átnézését futtatja — PASS csak ilyen körből adható; a **gyors kör** egy javítás után csak a gyors teszteket, a bukott elemet és a javítás review-ját. Egy kör fejezete:

Négy szakasz, mindegyik címe alatt egy dőlt magyarázó sorral („Mit mutat ez a táblázat: …”):

- **Teszt lépések** — egy lépés egy sor, a kezdés idejével; a kihagyott lépés indokkal szerepel („kihagyva — gyors kör”; egy kihagyott teszt-kategória sorát csak a `round-log.py --skip-category` írhatja, kézzel írt sor nem felmentés); az eredmény cellában egy szó és egy mondat — a következtetés, utána a `test-runner` szó szerinti bizonyítéka (a kiadott parancs és `X passed / Y failed / Z skipped`) —, a tételek felsorolása nélkül;
- **Megállapítások** — egy tábla: `Azonosító` · `Súlyosság` · `Mi a baj` · `Állapot`; a bukott tesztek, a Sonar-tételek, a review-tételek (`MF-NN` / `SG-NN` / `NH-NN`), a tesztek átnézésének tételei (`TMF-NN` / …) és a bukott `DoD-NN` pontok mind itt állnak, a review-tételeknél a kör review-jára mutató linkkel. Az **`Állapot`** a kör lezárásakor érvényes, négy értékkel: `új` (a kör találta), `nyitva` (egy korábbi körből átjött, most is bukik — csak ennél áll a „egymás után N. bukás” számláló), `lezárult` (egy korábbi körben javítva, ez a kör igazolta), `nem javítjuk` (indokkal; `Must fix` nem kaphatja). Az `új` és a `nyitva` egyaránt **nyitott** — a `close` és a merge-kapu (RV1) mindkettőt nyitottnak veszi. A javítás után az állapot nem íródik át; hogy a javítás bevált-e, a következő kör `lezárult` sora mondja meg. Utána a `DoD-NN` tábla és a jegyzetek;
- **Javított tételek** — a kör után futott javítás tételenként: `Tétel` · `Mi változott` · `Fájlok`. A sort a javító ágens kötött alakú jelentéséből (`JAVÍTVA: <azonosító> | <mi változott> | <fájlok>`) a `round-log.py fix --item` írja, és a `Fájlok` oszlopot az írás-hatókör kapu `--json` kimenetének `changed` halmaza ellen ellenőrzi: nem változott fájl nem nevezhető meg, és minden változott fájl (a ciklus `test-report/` mappáján kívül) legalább egy tételhez — vagy egy indokolt `egyéb` sorhoz — tartozik;
- **A kör döntése** — az első mondatot a `close` írja (folytatás / megállás / PASS); javítás után a `fix` kiegészíti a javítók nevével és a javítás utáni két kapu ítéletével (`--verdict 'write-scope=<CLEAN|OUTSIDE>;contract=<CLEAN|REVIEW|SUSPECT>'`). Ha egy javított kör döntéséből az ítélet hiányzik, a `validate-gate-check.py` jelez. Egy hibaleírás bedolgozása utáni újravalidálásnál (`round-log.py open --revalidation`) a riport fejléce és az első kör döntésének első mondata megnevezi a bedolgozott hibaleírást.

A fejezetek **hozzáfűződnek**: korábbi kör nem íródik felül, az `## Összegzés` pedig kigyűjti, mely elemek futottak többször. Egy megszakadt futás „megszakadt” jelölést kap, nem tűnik el. A riport végén nincs gépi napló.

**Leállási korlát:** legfeljebb **három javítási kísérlet**, egy közös számlálón — a teszt-, a statikus, a review- és a kapu-javítás ugyanazt a számlálót fogyasztja, mert a lépések sorosak: egy tesztjavítás új review-t indít, egy review-javítás eltörhet egy tesztet. A `failure-counter.py` `exit 3`-mal áll meg a **negyedik bukott körnél** (akár gyors, akár teljes kör: mindkettő fogyasztja a három javítást), `exit 4`-gyel akkor, ha egy elem két javítás után is visszajön; mindkét esetben a hurok megáll, és `failed-validation-NN.md` hibaleírás készül a javasolt fázissal (a hurok mechanikáját a [4.5 szekció](self-healing-loops.md) írja le). **Egy validálási kör = egy bejegyzés** — részeredményt naplózni tilos.

**A `test-report/` mappa a riportoké is — körönkénti bontásban (TR5):** a `conventions.md` `## Teszt-riportolás` táblájában deklarált artefaktumok (Allure/Playwright HTML, coverage, JUnit XML) minden ciklusban ide kerülnek, és a ciklus git-diffjének részei. Nem a gyökérbe, hanem **körönként külön almappába**, hogy egy önjavító hurok minden köréről megmaradjon a bizonyíték — a riport lépés-táblájában jelzett bukáshoz így megnyitható a hozzá tartozó riport:

```
specs/cycle-NN-<name>/test-report/
├── implement/
│   └── check-log.md            # a 06 [CHECK]-futásainak naplója (parancs, próba, darabszámok)
├── validate/                   # a validálás a fejlesztő gépén
│   ├── validation-report.md    # a riport — több körre átívelő, hozzáfűződő
│   ├── failure-counter.json    # a javítási kísérletek számlálója (gépi fájl)
│   ├── failed-validation-NN.md # megálláskor: a hibaleírás (mappánként külön sorszámozva)
│   ├── round-01/               # az 1. kör összes artefaktuma: results.json, sonar-report.md/.html,
│   │                           #   code-review.md, test-review.md, validate-task.md, check-log.md
│   └── round-02/               # a 2. köré — az 1. körét sosem írja felül
├── pr-validate/                # ugyanez a PR körében (a CI futtatja); kihagyáskor csak skipped.md
└── dev-test/                   # a dev-teszt (csak deploy-szekció mellett): riport, deploy-napló
    ├── diagnostics.log         # bukáskor: a Hiba-diagnosztika kimenete, a visszaállítás előtt
    └── rollback.log            # bukáskor: a visszaállító parancs kimenete
```

A mappanév száma **kötelezően egyezik** a riport `## Kör N` sorszámával. A `report-gate-check.py` kapuja a `--report-subdir test-report/validate/round-NN` kapcsolóval az adott kör mappáját ellenőrzi — **teljes körben kötelezően, gyors körben nem** (gyors körben szándékosan nem fut minden tesztkategória, így a teljes riport-tábla nem is teljesíthető). Körök mappái sosem törlődnek: a bukott köröké a legértékesebb a hibanyomozáshoz.

---

## 17. Reviewer agent (agents/reviewer.md)

**Mikor hívja meg:** A **07 — Validálás és kódreview** fázis, a validálási kör **statikus rétegében** (RV1) — a statikus ellenőrzések és a Sonar Quality Gate mellett. **Teljes** körben a teljes diffet nézi; **gyors** körben a javítás diffjét, az előző kör nyitott tételeivel. Csak akkor indul, ha a **gyors tesztek** (unit/typecheck) zöldek; a nehéz tesztek (E2E/regresszió) ilyenkor **még nem futottak**. Bukott gyors teszt mellett nem indul: fordítani sem lehet a kódot. A sorrend indoka (VD13): a review-findingok javítása megváltoztatja a kódot, ezért olcsóbb előbb review-zni, és csak review-tiszta diffre elkölteni az E2E-stacket.

**Mit csinál:** Task tool subagent-ként átnézi a cycle branch változásait (git diff a fő ág ellen), és strukturált, **gépiesen parszolható** jelentést készít, **a kör saját mappájába**. A fejléc megmondja a `Review állapota` mezőt (a `reviewer` inkrementálisan ír, így egy megszakadt review is felismerhető), a `Kör` sorszámát és hogy `Mit nézett`; utána egy kódmentes összefoglaló és három szakasz, tételenként teljes mondatokkal, `fájl:sor` hellyel:
- **`Must fix`** — blokkolók; `**MF-NN**` azonosítóval. Az `MF-NN` **stabil azonosító**: ezzel követi az orchestrátor, hányadszor bukik egy tétel, ezért újra-review-nál nem szabad újraszámozni.
- **`Suggested`** — javasolt, nem blokkoló javítás, `SG-NN` azonosítóval.
- **`Nice to have`** — nem blokkoló finomítás, `NH-NN` azonosítóval.

**A spec-ütközés jelölése:** ha egy tétel oka egy `DoD-NN` / spec-mondat szó szerinti követése, vagy a helyes javítás ütközne vele, a reviewer a tétel végére `[spec-ütközés: DoD-NN]` jelölést ír. Az orchestrátor a jelölt `Must fix`-et tartalmi hibának veszi: drift jön (a három javítási kísérlet elfogyása után is), nem kódjavítás a `DoD` ellenében, és a hibaleírás egy jelölt tétel mellett nem javasolhatja a `06`-ot (a `validate-gate-check.py` bukik). Az azonosító csak a tételsor elején áll; a szabad szöveg a lezárt tételekre a kör számával hivatkozik.

Egy tétel nincs pipálva és nincs „javítva” állapotban: a **sorsát** (megjavítva, nem a ciklus hatókörében, elvetve) a kör riportjának „Megállapítások” táblája mondja ki. A gyors kör review-jában külön szakasz mutatja az előző kör tételeit.

**Output:** `specs/cycle-NN-<cycle-name>/test-report/validate/round-NN/code-review.md` (a PR körében `pr-validate/round-NN/code-review.md`) — **körönként külön fájl**, ezért egy korábbi kör review-ja nem vész el, és a PR-review sem külön hely, hanem ugyanaz a skill. **Naplót nem ír:** a hurok története és a javítási kísérletek számlálója a riportban és a `failure-counter.json`-ban él.

**A szempontlista közös blokkban él, és a fallback ág is megkapja (RV-FB1).** Az `## Ellenőrzési szempontok` és a `Must fix` vs `Suggested` határvonal a `prompts/shared-hu/review-checklist.md`-ben van egy példányban, és a telepítő **két** helyre emeli be: a `reviewer` promptjába **és** a `07` reviewer-fallback blokkjába. A fallback definíció szerint nem olvassa a subagent promptját — enélkül ott a review „nézd át a diffet" szintre esik vissza, ami egy éles ciklusban pontosan meg is történt. Ebbe a listába került az **üres teszt-törzs eldönthető kérdése** is (`TB1`): asszertáció nélküli új vagy módosított teszt-függvény a diffben → `Must fix`.

A `reviewer` **read-only diagnoszta** (mint az `analyzer`): csak a jelentést írja, javítást nem végez, és nem kérdez. A javítást a `review-fixer` (= 06 fix-mód) végzi a kör munkalistájából, a vezénylést a 07 orchestrátor.

**Visszacsatolási kör:**
- **`Must fix`** → a **kör FAIL-je** (nem külön hurok): a tétel (`MF-NN`) a kör munkalistájára kerül, a `review-fixer` **kérdés nélkül** javítja, majd gyors kör + kötelező teljes megerősítő kör következik **újra-review-val**. A részletes mechanikát lásd a [4.5 szekcióban](self-healing-loops.md).
- **`Suggested` / `Nice to have`** → nem blokkol; az orchestrátor csak akkor javítja, ha a ciklus hatókörén belül marad és kockázatmentes (a következő kör úgyis leteszteli), egyébként a kör táblájában hagyja.
- **Nincs `Must fix` + zöld tesztek** → a tesztek átnézése következik (teljes flow-ban), utána a validálás PASS, tovább a `08-doc-sync`-re.

---

## 18. Test-reviewer agent (agents/test-reviewer.md)

**Mikor hívja meg:** a **07** fázis, **a zöld teljes kör végén** (és csak teljes flow-ban — a quick-flow validálásban nincs). Ekkor minden teszt lefutott és zöld, a review tiszta, a DoD teljesül, a tesztek pedig már nem változnak a körön belül; a kérdés nem az, hogy zöldek-e, hanem hogy **azt ellenőrzik-e, amit kell**.

**Mit csinál:** read-only diagnoszta, mint a `reviewer` — a ciklus teszt-diffjét három dologhoz méri: a `specs/test-conventions.md` visszatérő teszt-elvárásaihoz, a spec teszt-eseteihez és `DoD-NN` pontjaihoz, és a terv `TS-NN` forgatókönyveihez, a kör `results.json`-ja szerint (a teszteket **nem futtatja**). A `reviewer` két teszt-pontja (lefedik-e a tesztek az új logikát, nincs-e üres teszt-törzs) és a `test-substance-check.py` a helyén marad: a `test-reviewer` azt nézi, ami máshol nincs. Ha a hurokban tesztváltozás volt, azt kiemelten nézi.

**Output:** `test-report/validate/round-NN/test-review.md` (a PR körében `pr-validate/round-NN/test-review.md`), ugyanabban a három súlyosságban, `TMF-NN` / `TSG-NN` / `TNH-NN` azonosítókkal. A `Must fix` tétel a kört FAIL-re fordítja: javítás (a hurok szokásos útján), gyors kör, teljes kör, majd a tesztek átnézése újra. **Az időzítést kapu őrzi:** a `validate-gate-check.py` bukik (`exit 1`), ha egy `round-NN/test-review.md` gyors körben vagy bukott lépést tartalmazó körben áll — egy „előrehozott” átnézés egy még változó tesztkészletet ítélne meg. Ha egy `TMF-NN` olyan követelményre mutat, amely se a spec-ben, se a tervben nincs, az tartalmi hiba: drift (a felhasználó jóváhagyásával) — a validálás nem küld vissza specifikálni vagy tervezni. **A hibaág-tesztet a kívánt végeredményhez méri:** cleanup, zár, rollback vagy másodlagos művelet hibájánál az elsődleges eredmény / hiba megmaradását kell állítania; ha a `DoD` szó szerinti olvasata egy sikeres eredményt hibává tesz, a tétel `Must fix`, `[spec-ütközés: DoD-NN]` jelöléssel.

---

## 19. Írás-hatókör kapu (write-scope-check.py)

A tervezési fázisok és a validálás javító köre **meghatározott helyen kívül nem írhat** — és ezt egy script méri, nem az ágens ígérete. A `write-scope-check.py` a lemezről (git) dolgozik, így egy `/clear` vagy megszakadás után is ugyanazt mondja. Két módja van:

- **Tervezési mód** (`--phase <fázis-tag>`): a `02`, `03a`, `03b` és `04` fázis, az `05` javító ágensei és a quick-flow első két fázisa **a ciklus mappáján kívül semmit nem írhat** — akkor sem, ha a felhasználó kifejezetten kéri: a kérés a tervbe kerül („tervbe írtam, a `06` hajtja végre”), a végrehajtás az implementálás dolga. A script a fázis saját változásait nézi: a commitolatlan munkafát (a nem követett fájlokkal) és a ciklus ágának saját, nem-merge commitjait az előző fázis-záró commit óta, így a szinkronizáláskor behozott fő branch-commitok nem számítanak. Kivételek: a `specs/roadmap.md`-ben a ciklus **saját sora** (a `02`-nek és a quick-flow-nak), a bemeneti szakaszokba (`Input from prev cycle`, `Input for future cycles`) csak hozzáfűzés vagy egy tétel lezárása (bármely fázisnak), és **más ciklus `spec-input-for-upcoming.md`-jében egy meglévő tétel lezárása** (`[ ]` → `[x] … → átvéve: …`, a szöveg változatlan — így zárja a forrás-tételt az átvevő `01`, a feldolgozó `02` és a quick-flow); más változás abban a fájlban, és más fájl a másik ciklus mappájában sértés. A fázis-záró commit előtt fut; találatnál a fázis megáll és fájlonként kérdez, **semmit nem állít vissza** automatikusan.
- **Validálási mód** (`--snapshot` a javítás előtt, `--compare --round-dir` utána): a javító kör szabadon írhatja a ciklus kódját és tesztjeit és a saját kör-mappáját; a ciklus `spec.md`, `plan.md`, `tasks.md` és `spec-plan.md` fájlja, valamint a drift-fájljai is írhatók (a mechanikus javítás és a jóváhagyott drift beépítése — hogy a változás mechanikus-e, a `contract-guard.py` szerkezeti összevetése dönti el, lásd a 20. szakaszt); más kör vagy más ciklus mappája, a `conventions.md`, a `specs/test-conventions.md`, a `.ci/`, a pipeline-fájlok és a `VERSION` tiltott. Sértésnél a hurok a javítást visszaállítja, és megáll. A saját ciklus `spec-input-for-upcoming.md`-je (a következő ciklusnak szóló részletes tétel) a `--round-dir` mellett is hozzáfűzhető, más cikluséban csak egy tétel lezárható.

Kilépő kód: `0` tiszta, `1` sértés, `2` használati hiba (például verziókezelés nélküli projekt, ahol a kapu kimarad).

---

## 20. A terv kapui és a drift őrei

A jóváhagyott spec és terv után **egyetlen fázis sem küld vissza** a spec- vagy a tervezési fázisba (a modell: [Teljes flow](full-flow.md#46-a-jóváhagyott-spec-és-terv-változása-mechanikus-javítás-vagy-drift) 4.6). Ehhez négy gépi kapu tartozik — mind script, nem az ágens ítélete.

**A gépi tesztfuttatási tábla lintje (`run-tests.py --lint`, a `05` kapujában `PH2`).** A tábla minden sorát nézi, futtatás nélkül és a fázis-szűrés előtt — így egy cellába írt magyarázó szöveg már a tervezés végén fennakad, nem a `07`-ben. A szabályok a közös `doc_parsers.py`-ban élnek: `G1`–`G7` (cella-szintaxis: csak parancs, a pipe `\|` alakban, magyarázó szöveg nélkül) és `S1`; a `G3`–`G5` heurisztika csak javaslat. A `--require-env` mellett a be nem állított `${VAR}` is hiba (a változó a környezetből vagy a projekt `.alespec-secrets/` mappájából jön; ha sehol nincs, a kör el sem indul, `exit 4`). Az `analyze-gate-check.py` `PH2` szabálya ugyanezt a modult hívja, az `05` mechanikus kapujában és **minden fixer-visszatérés után**; a biztos szabályok `Must fix`-ek. A `06` a tesztek futtatása előtt, a validálás minden kör elején ugyanígy lintel. **A `package-smoke` szabály (`PS1`):** ha a `conventions.md` deploy-szekciója `kész`, kell egy `package-smoke` sor (a terv táblájában, vagy a projekt-szintű táblában, amelyet a ciklus örököl), vagy a deploy-szekcióban kimondott kivétel (`**package-smoke:** none — <ki, mikor, miért>`; indok nélkül hiba). A lint a `03b` lezárásakor, az `05` kapujában és **a validálás belépőjén** (`07`, `validate-quick-flow`) is fut, így a hiány már a validálás elején megállít.

**A mechanikus és a tartalmi változás határa (`contract-guard.py`, szerkezeti összevetés).** A validálás javító köre írhatja a spec-et és a tervet, de csak mechanikusan. A régi (`git show <alap>:…`) és az új állapotot ugyanazok a parserek bontják, mint a kapukat: a futtatási tábla sorai `Kategória` + `Fázis` szerint párosítva (a tartalmi oszlopok és a parancs szelektor-tokenjei — `-k`, `--tests`, `--grep`, a tesztfájl útvonala — egyezzenek); a `TS-NN` blokkok `Elvárt eredmény` oszlopa; a `DoD-NN` sorok (a pipálás legitim; a sort az azonosítója kulcsolja, a jelölőnégyzettől függetlenül, így egy puszta alakcsere — `- **DoD-01:** …` → `- [ ] **DoD-01:** …` — nem tartalmi változás; a jelölőnégyzet hiányát a `02` kapuja, az `analyze-gate-check.py` `D1`-e fogja meg). **A review elnémított tétele:** a kör review-jának `MF-NN` tételeit a script a `Must fix` szakasz és az „Az előző kör tételei” szakasz **tételsoraiból** (`- **MF-NN** …`) gyűjti — a szabad szöveg (összefoglaló, indoklás) egy azonosító-említése nem tétel —, és ezeknek a kör „Megállapítások” táblájában kell állniuk. Ami ezen túl változik, az tartalmi változás: a javítás visszaáll, és a drift útja jön — kivéve az azonosítókat, amelyeket egy `jóváhagyva` / `bedolgozva` drift tételesen megnevez. A quick-flow-ban nincs drift: ott a `spec-plan.md` írása megengedett, de a validálási kategóriák csendes szűkülése gyengítés (`SUSPECT`).

**A drift-állapot (`drift-check.py`).** Függő drift (`jóváhagyásra vár` / `jóváhagyva`) mellett a `06`, a `07`, a `08` és a ciklusvég nem indul (`exit 1`); a `bedolgozva` drift csak akkor kész, ha a változás a dokumentum helyére épült, `(drift-NN)` jelöléssel és a `## Módosítások` napló sorával (különben `exit 3`, tételesen). A `--next` a következő szabad sorszámot adja. A validálásban ciklusonként legfeljebb három drift születhet (`failure-counter.py --can-open-drift`) — ez **külön számláló**, a javítási kísérletek számát nem nézi: a tartalmi hiba a három kísérlet elfogyása után is driftbe megy, mert a besorolás a kimerülés miatti megállás előtt fut. **A spec-ütközés őre** (`validate-gate-check.py`): ha a megálló kör egy nyitott `Must fix` tétele `[spec-ütközés: …]` jelölésű, és a hibaleírás `Javasolt fázis`-a `06`, a kapu bukik — jelölt tételnél a kimenet csak drift vagy a felhasználó döntése lehet.

**Az `05` újrafutása (`analyze-gate-check.py`).** `--rerun-check` — változott-e a spec, a plan vagy a tasks a ciklus utolsó `05` commitja óta (`exit 0` nem · `1` igen · `2` nincs ilyen commit); `--archive-run` — az előző futás `analyze/` tartalma az `analyze/archive/run-NN/` alá kerül; `--since <commit|auto>` — a szemantikus kör csak a változott szeleteket nézi újra. A futások számát korlát zárja, a korlátnál záró ellenőrzés fut ([Önjavító hurkok](self-healing-loops.md)).


**Az architektúra a tervben (`analyze-gate-check.py`, `AT1` / `AT2`).** A `03a` lezáró kapuja (`--plan-code-only`), a `03b` belépője és lezárása és az `05` is méri: a `plan.md`-ben van nem üres `### Architektúra a ciklusban` alszakasz; ha a `conventions.md` nem ír elő architektúrát (nincs `## Architektúra` szakasz, vagy `nincs előírás`), benne a kimondott „A projekt nem ír elő architektúrát” mondat; ha a szakasz rétegtáblát sorol, minden `[P-…]` bejegyzés `Réteg:` mezője a tábla egy rétegneve (vesszővel több) vagy `—`. **Átmenet a terv státusza szerint:** `Piszkozat` / `Nyitott kérdések vannak` mellett a hiány `Must fix`; a már jóváhagyott tervnél figyelmeztetés, `exit 0` — egy futó ciklus nem bukik el a keret frissítése miatt. A hívási irány és az alszakasz tartalma nem gépi: azt az `analyzer` méri a `## Architektúra` szakaszhoz.

**A telepítéskor beadott beállítás a tervben (`analyze-gate-check.py`, `C7`).** A `Konfiguráció-életút` (KF1) tábla `Dev deploy` cellája, ha telepítéskor beadott forrást nevez meg (környezeti változó, titok, ConfigMap/Secret, sablon-paraméter, Helm-érték, mount — a kulcsszólista a `status-keys.json` `ui.kf_deploy_source_words` kulcsában él; kivétel a `—`, az `n/a`, a `nincs`, a „nem releváns” és a „mint lokálisan”), egy `[P-…]` hivatkozást (a telepítési sablon tervezett módosítását) vagy a meglévő sablon fájlját (`fájl` vagy `fájl:sor`) tartalmazza; a fájl létezik a repóban, vagy egy `[P-…]` szakasz hozza létre. Hiánya `Must fix`. Az `05` mechanikus kapujában minden diagnózis előtt (így minden fixer-visszatérés után), és a `03a`/`03b` lezáró kapujában is fut. A tartalmi párja az `analyzer-exec` dolga: tényleg a telepítési sablont módosítja-e a `[P-…]`, tényleg átadja-e az értéket a hivatkozott fájl, nem mondja-e a terv `Telepítés` szakasza, hogy a telepítés nem változik, és titok esetén szerepel-e a neve a deploy-szekció `Szükséges titkok` mezőjében.
---
