# Minőségi kapuk, döntési napló és review

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

## 14. Sonar minőségellenőrzés

A validate fázis (07) — ha a `conventions.md` tartalmaz `## Sonar minőségellenőrzés` szekciót — Podman-alapú SonarQube analízist futtat.

**A `Sonar mode` mező dönt** (a `conventions.md` Sonar-szekciójában, kötelező, nincs alapértéke): `local` — a fejlesztő gépén podmanban futó szerver (token nélkül, vagy automatikusan előállított tokennel; a `--local` CI-belépő token helyett a szerver elérését ellenőrzi a drága lépés előtt) · `central` — központi szerver, a `SONAR_TOKEN` kötelező, a projekt-kulcs ciklusonként külön (`<projekt-kulcs>-cycle-NN`, a scanner parancsában `{cycle}`) · `none` — a réteg kimarad: a `sonar-gate.py` `VERDICT: SKIPPED`-et ír, és ez **nem** zöld Quality Gate. A token a projekt `secrets/` mappájából vagy a környezetből jön.

**Folyamat:**
1. SonarQube szerver indítása (ha még nem fut).
2. Scanner futtatása a `conventions.md` „Statikus és biztonsági ellenőrzések” listájából (a projekt teszt-tooling scriptjével) — a lista elemeit a `static-checks.py` futtatja szó szerint, a Sonar-elemzés is ide tartozik.
3. A riportok az **aktuális validálási kör mappájába** kerülnek (`test-report/validate/round-NN/sonar-report.md` + `.html`); a Quality Gate FAIL non-zero státusszal áll meg.
4. **A Quality Gate kiértékelése determinisztikus — a `sonar-gate.py` végzi a Sonar Web API-ból** (`/api/qualitygates/project_status` + `/api/issues/search`), nem a riport LLM-es elolvasásával. A kilépő kód dönt:
   - **`0`** — QG OK (a `MINOR`/`INFO` találatok nem blokkolnak);
   - **`1`** — QG FAIL **finding miatt**: a kiírt `BLOCKER`/`CRITICAL`/`MAJOR` lista `fájl:sor + üzenet` alakban a javító-taskok forrása (a severity-szűrés már megtörtént);
   - **`3`** — QG FAIL **küszöb miatt, blokkoló finding nélkül** (QG1): a szkript megnevezi a bukott feltételt (pl. `new_coverage: 71.2 (küszöb: < 80)`). Ilyenkor **tilos üres hibalistával fixert indítani** — vagy konkrét lefedettségi task készül, vagy STOP + humán;
   - **`0` + `VERDICT: SKIPPED`** — a `Sonar mode: none` kimondta, hogy a réteg nem fut;
   - **`2`** — használati hiba (hiányzó URL/projectKey/token, vagy hiányzó/ismeretlen `Sonar mode`) → a Sonar a `test-runner` subagenten keresztül fut, a régi módon.

   A `--out` kapcsolóval a szkript a `sonar-report.md` bizonyítékot is legenerálja a kör-mappába (TR3).

   > **⚠ A Quality Gate tipikusan CSAK az új kódot méri.** Egy örökölt (vagy baseline nélküli első elemzésből származó) `BLOCKER` mellett is lehet `OK` a gate — élő SonarQube-on ellenőrizve. Ha a projekt ezt a rést be akarja zárni, a `--fail-on BLOCKER` (vagy `BLOCKER,CRITICAL`) kapcsolóval a szkript zöld gate mellett is FAIL-t ad. **Szándékosan opt-in:** régi kódbázison bekapcsolva a hurok a ciklus scope-ján kívüli, örökölt findingokra kezdene javító-taskokat gyártani.
5. **PASS:** a validálás folytatódik. **FAIL:** a hibák a kör riportjába és a kör munkalistájába (`round-NN/validate-task.md`) kerülnek, a `tasks.md` státusza `Validálásra kész [validate-loop]` lesz, és az **07 önjavító hurok** elindítja az `implement-fixer` subagentet (06 fix-mód) a Sonar-hibák javítására, majd gyors körrel újra-validál — legfeljebb három javítási kísérletig (lásd a 16. szakaszt).

**Módosítások detektálása (SCM & Git Blame):** a SonarQube a `.git` SCM és Git Blame adatokat használja, és a fő ághoz képest (git diff) választja külön az **új hibákat (New Issues)** az örökölt hibáktól. A Quality Gate csak az újonnan módosított sorokra vonatkozik.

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

- **Lépések (végrehajtási sorrendben)** — egy lépés egy sor, a kezdés idejével; a kihagyott lépés indokkal szerepel („kihagyva — gyors kör”); az eredmény cellában előbb a következtetés, utána a `test-runner` szó szerinti bizonyítéka (a kiadott parancs és `X passed / Y failed / Z skipped`);
- **Megállapítások** — egy tábla: `Azonosító` · `Súlyosság` · `Mi a baj` · `Mi lett vele`; a bukott tesztek, a Sonar-tételek, a review-tételek (`MF-NN` / `SG-NN` / `NH-NN`), a tesztek átnézésének tételei (`TMF-NN` / …) és a bukott `DoD-NN` pontok mind itt állnak, a review-tételeknél a kör review-jára mutató linkkel. A `Must fix` sorában a „Mi lett vele” azt is mondja, hányadszor bukik;
- **Javítás** — a javító ágens bemenete (a kör munkalistája), mit változtatott, és mit mondott a két kapu (írás-hatókör, szerződés-integritás);
- a `DoD-NN` tábla és a kör döntése.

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
```

A mappanév száma **kötelezően egyezik** a riport `## Kör N` sorszámával. A `report-gate-check.py` kapuja a `--report-subdir test-report/validate/round-NN` kapcsolóval az adott kör mappáját ellenőrzi — **teljes körben kötelezően, gyors körben nem** (gyors körben szándékosan nem fut minden tesztkategória, így a teljes riport-tábla nem is teljesíthető). Körök mappái sosem törlődnek: a bukott köröké a legértékesebb a hibanyomozáshoz.

---

## 17. Reviewer agent (agents/reviewer.md)

**Mikor hívja meg:** A **07 — Validálás és kódreview** fázis, a validálási kör **statikus rétegében** (RV1) — a statikus ellenőrzések és a Sonar Quality Gate mellett. **Teljes** körben a teljes diffet nézi; **gyors** körben a javítás diffjét, az előző kör nyitott tételeivel. Csak akkor indul, ha a **gyors tesztek** (unit/typecheck) zöldek; a nehéz tesztek (E2E/regresszió) ilyenkor **még nem futottak**. Bukott gyors teszt mellett nem indul: fordítani sem lehet a kódot. A sorrend indoka (VD13): a review-findingok javítása megváltoztatja a kódot, ezért olcsóbb előbb review-zni, és csak review-tiszta diffre elkölteni az E2E-stacket.

**Mit csinál:** Task tool subagent-ként átnézi a cycle branch változásait (git diff a fő ág ellen), és strukturált, **gépiesen parszolható** jelentést készít, **a kör saját mappájába**. A fejléc megmondja a `Review állapota` mezőt (a `reviewer` inkrementálisan ír, így egy megszakadt review is felismerhető), a `Kör` sorszámát és hogy `Mit nézett`; utána egy kódmentes összefoglaló és három szakasz, tételenként teljes mondatokkal, `fájl:sor` hellyel:
- **`Must fix`** — blokkolók; `**MF-NN**` azonosítóval. Az `MF-NN` **stabil azonosító**: ezzel követi az orchestrátor, hányadszor bukik egy tétel, ezért újra-review-nál nem szabad újraszámozni.
- **`Suggested`** — javasolt, nem blokkoló javítás, `SG-NN` azonosítóval.
- **`Nice to have`** — nem blokkoló finomítás, `NH-NN` azonosítóval.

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

**Output:** `test-report/validate/round-NN/test-review.md` (a PR körében `pr-validate/round-NN/test-review.md`), ugyanabban a három súlyosságban, `TMF-NN` / `TSG-NN` / `TNH-NN` azonosítókkal. A `Must fix` tétel a kört FAIL-re fordítja: javítás (a hurok szokásos útján), gyors kör, teljes kör, majd a tesztek átnézése újra. Ha egy `TMF-NN` olyan követelményre mutat, amely se a spec-ben, se a tervben nincs, az nem javítható eset: a hibaleírás a `02`-re vagy a `03b`-re irányít.

---

## 19. Írás-hatókör kapu (write-scope-check.py)

A tervezési fázisok és a validálás javító köre **meghatározott helyen kívül nem írhat** — és ezt egy script méri, nem az ágens ígérete. A `write-scope-check.py` a lemezről (git) dolgozik, így egy `/clear` vagy megszakadás után is ugyanazt mondja. Két módja van:

- **Tervezési mód** (`--phase <fázis-tag>`): a `02`, `03a`, `03b` és `04` fázis, az `05` javító ágensei és a quick-flow első két fázisa **a ciklus mappáján kívül semmit nem írhat** — akkor sem, ha a felhasználó kifejezetten kéri: a kérés a tervbe kerül („tervbe írtam, a `06` hajtja végre”), a végrehajtás az implementálás dolga. A script a fázis saját változásait nézi: a commitolatlan munkafát (a nem követett fájlokkal) és a ciklus ágának saját, nem-merge commitjait az előző fázis-záró commit óta, így a szinkronizáláskor behozott fő branch-commitok nem számítanak. Egyetlen kivétel: a `specs/roadmap.md`-ben a ciklus **saját sora** (a `02`-nek és a quick-flow-nak). A fázis-záró commit előtt fut; találatnál a fázis megáll és fájlonként kérdez, **semmit nem állít vissza** automatikusan.
- **Validálási mód** (`--snapshot` a javítás előtt, `--compare --round-dir` utána): a javító kör szabadon írhatja a ciklus kódját és tesztjeit és a saját kör-mappáját; a `spec.md`, a `plan.md`, a `tasks.md`, más kör vagy más ciklus mappája, a `conventions.md`, a `specs/test-conventions.md`, a `.ci/`, a pipeline-fájlok és a `VERSION` tiltott. Sértésnél a hurok a javítást visszaállítja, és megáll.

Kilépő kód: `0` tiszta, `1` sértés, `2` használati hiba (például verziókezelés nélküli projekt, ahol a kapu kimarad).

---
