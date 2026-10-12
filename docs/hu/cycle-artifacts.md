# Egy ciklus artifact fájljai

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

## 10. Egy ciklus artifact fájljai

Minden ciklus saját mappát kap: `specs/cycle-NN-<cycle-name>/`

| Fájl | Fázis | Tartalom |
|------|-------|----------|
| `spec.md` | 02 | Üzleti viselkedés, követelmények, érintett területek, mock stratégia, Definition of Done. A DoD-pontok **jelölőnégyzetes listaelemek** (`- [ ] **DoD-NN:** …` — a jelölőnégyzet nélküli sort a `02` kapuja `D1`-gyel jelzi), **stabil `DoD-NN` azonosítót** (DI1) és — erősen ajánlottan — **`· _bizonyíték:_`** mezőt kapnak (DI2: tesztnév / `cmd:` / `manual:`), amiből a 07 a `dod-check.py`-jal **gépi joinnal** értékel, LLM-ítélet nélkül. A kötelező **`## Ideiglenes szerkezetek`** szekció minden kompatibilitási verziót és feature flaget, amit a ciklus bevezet, `TMP-NN` sorként deklarál (típus · mit · kivezetési kritérium · határidő, flagnél dátum) — vagy kimondja: `nincs ideiglenes szerkezet`; minden sornak a `specs/roadmap.md` `## Kivezetési tételek` táblájában is ott a párja, amit a `TMP1`–`TMP5` kapu (`--temp-only`) kétirányban joinol. |
| `spec-questions.md` | 02 | A specifikációval kapcsolatos nyitott kérdések. A spec csak akkor `Tervezésre kész`, ha itt nincs `- [ ]`. |
| `plan.md` | 03 | Technikai végrehajtási terv, érintett komponensek, tervezett módosítások, teszt/ellenőrzési stratégia. **Önhordó:** a spec minden tesztesete és `DoD-NN` pontja leképződik plan-tesztesetre (TP1, `Spec-lefedettség` tábla), a `test-conventions.md` receptjei fizikailag bemásolva (TC1/a), a **környezet-felkészítés** (token-beszerzés, stack-indítás, egyedi komponens build/deploy/rollback, seed) szó szerinti parancsokkal (TP3), a kötelező **`## Környezeti koordináták`** szekció (KO1: komponens base URL-ek, portok, health endpointok, szó szerinti indító/leállító parancsok, példa REST hívások a token-beszerzéssel, teszt- és API-userek jelszavakkal, minden paraméter — placeholder és üres cella nélkül, a `C6` kapuval kikényszerítve), a **konfiguráció-életút** minden futtatási módra (KF1; ha a `Dev deploy` cella telepítéskor beadott forrást nevez meg, `[P-…]` hivatkozással vagy a meglévő telepítési sablon fájljával — `C7` —, titoknál a név a deploy-szekció `Szükséges titkok` mezőjében), a **`Telepítést érint`** mező a `Telepítés` alszakaszban (`igen — <mi változik>` / `nem — <miért elég a sima csomag-csere>`; a kapu a `Telepítési fájlok` mintáira eső `[P-…]` fájlokat és a KF1 telepítéskori sorait veti össze vele — `DA1`), mellette az opcionális **`A ciklus maga telepít`** mező (`igen — <mikor, hogyan, melyik verziót>`, ha a ciklus maga telepít; a `09` megerősítése ilyenkor a deploy kihagyását ajánlja, és az `igen` mellett a `Telepítést érint: nem` ellentmondás — `DA1`) és a **fordított lefedettség** (minden plan-képességhez spec-forrás — SC1) — a lezárás előtt kötelező a teljes *Lezárási kapu* (TP2). A három gépi úton olvasott tábla — **Fordított lefedettség**, **Spec-lefedettség** és a **`### Gépi futtatási tábla (run-tests.py)`** (TP4) — felépítését, szerepét és kapuit a [10.2](#102-a-planmd-táblái) szakasz írja le. Szintén kötelező a **`### Teszt-forgatókönyvek`** szekció (TS1): tesztesetenként egy `TS-NN` blokk `DoD-NN` hivatkozással, `Mit tesztelünk` / `Előfeltétel` / lépés-tábla / `Takarítás` sorokkal — a lépés-tábla minden sora **szó szerint futtatható hívást** és **konkrét, ellenőrizhető elvárt eredményt** hordoz, REST-lépéseknél pedig a blokk `.http` alakban is tartalmazza a hívást (TS8) (a „sikeresen lefut" jellegű megfogalmazást a TS3 kemény padlója kizárja). Ez az `as-manual-test-plan` `TG-NN` csoportjainak elsődleges forrása. A forgatókönyvek **tervezését** a `TD0–TD6` recept vezeti (`shared-hu/test-scenario-design.md`): dimenzió-leltár a darabszámhoz (TD1), megfigyelési négyes a tartalomhoz (TD2 — megszámolt mellékhatás, közvetlenül kiolvasott állapot, negatív kontroll), megszámolhatóság (TD3), izoláció-igazolás (TD4), kalibrációs minta (TD5) és lezárás előtti önteszt (TD6). Minden `[P-…]` bejegyzés visel **`Cél és indoklás`** sort (WY1: mi lesz igaz a változás után, milyen bajt szüntet meg, melyik `DoD-NN`-ből következik), a `Spec-lefedettség` tábla minden sora megnevez egy `TS-NN`-t (TS7 — a spec teszteseteit konvertálni kell, nem szabad szövegként átmásolni), és minden `#### <tesztfájl path>` fejléc alatt ott a **teszt-artefaktum adatlap** (TA1: `Futtatás` · `Fixture-ök és tesztadat` · `Teszt-esetek`). Kötelező a **`**Cél-környezet:**`** mező (EV1) és a futtatási tábla **`Környezet`** oszlopa (EV2): nem-lokális kategóriánál a cél-host a **parancsban** áll (EV3), az `Előfeltétel` ugyanoda hív elérhetőségi probe-bal (EV4), és `localhost` tilos (EV5). **Az architektúra a tervben:** a `Cél és megközelítés` alatt **mindig** ott a `### Architektúra a ciklusban` alszakasz (rétegenként, mit kap a ciklus, a fő hívási lánc, a feldolgozási modell következménye — előírás nélkül a kimondott „A projekt nem ír elő architektúrát; …” mondat az érintett modulokkal), és ha a `conventions.md` rétegtáblát ír elő, minden `[P-…]` bejegyzés `Réteg:` mezőt visel (a tábla rétegneve, több réteg vesszővel, nem-kód bejegyzésnél `—`). **A konfigurációs kulcs hatása:** a `Konfiguráció-életút` tábla két további oszlopa a `Hatás` (mit változtat a kulcs a viselkedésen — kapcsolónál mindkét értékre) és az `Igazoló teszt` (`TC-NN` / `TS-NN`, a kód-tervben még `→ 03b`); referencia-implementációnál (a spec `Referencia-implementáció` mezője) egy `Kulcs-paritás` tábla (referencia-kulcs · új kulcs vagy `nincs — <indok>` · hatás) — a kapu: `KF2`. |
| `plan-questions.md` | 03 | A tervezési szakasz nyitott kérdései. A plan csak akkor `Task írásra kész`, ha itt nincs `- [ ]`. |
| `tasks.md` | 04 | Checkboxos task lista (`[RED]`/`[GREEN]`/`[CHECK]`/`[OPS]` jelölésekkel — marker minden taskon kötelező) + prerequisite dokumentumok. Osztott környezetet érintő destruktív `[OPS]` műveletnél kötelező a jóváhagyó és a rollback task. **Plan-kapcsolat (PID1):** minden task a plan stabil `[P-…]` szekció-azonosítójára hivatkozik (nem sorszámra), egy elsődleges forrásra, több task esetén részhatókör-jelöléssel; a csoport-fejlécek felsorolják a lefedett plan-ID-kat, a fájl végén pedig kötelező a `Plan-lefedettség` fordított tábla (plan-szekció → taskok) **és a `Teszt-lefedettség` tábla** (TT1: minden `TS-NN` forgatókönyv és minden gépi tábla-kategória → létrehozó task + futtató task, vagy indok). **Belépő kapu (EG1):** a fázis első lépése az `analyze-gate-check.py --plan-only` tényleges lefuttatása — a plan státusz-mezője önbevallás, bukó kapunál nincs tasks lista. A `[CHECK]` parancsa a plan teszt-adatlapjának egy fájlra szűkített parancsa, és két `[CHECK]` nem írhat `>`-tal ugyanabba a logfájlba (T6). **Teszt-kapcsolat (TI2/TX1):** minden teszt-író és teszt-futtató task a sor végén `— test [TC-01]` / `— test [TS-03]` alakban hivatkozik a plan tesztesetére, és **minden futtatandó teszt külön checkbox** — egy `[CHECK]` pontosan egy azonosítót futtat, teszt-szűrős paranccsal. |
| `tasks-questions.md` | 04 | A tasks szakasz nyitott kérdései (főleg az 05 fix-mód használja). A `tasks.md` csak akkor `Implementálásra kész`, ha itt nincs `- [ ]`. |
| `cycle-design-input.md` | létrehozza: 01 · **kitölti: a felhasználó** · fogyasztja: **02, 03** | Ciklus design input (CD1): a felhasználó saját szavaival írt, szabad formájú ciklus-specifikáció (elvárások, vázlat, példák). A 01 üres sablonként hozza létre a ciklus mappájában és felhívja rá a figyelmet; **kitöltése opcionális**. Ha van benne tartalom, az `as-write-spec` a **viselkedési** részét dolgozza fel (a `roadmap.md` bejegyzése mellett, elsődleges bemenetként), az `as-write-code-plan` pedig automatikusan beolvassa és a **technikai/eljárás-jellegű** részét emeli — önhordóan — a `plan.md`-be. Egyik fázis sem írja át a fájlt. |
| `spec-input-from-prev.md` | írja: 01 · fogyasztja: **02** | Fázisok közötti átadás (IP1): a 01-ben elhangzott, de a roadmap-be nem illő viselkedési részletek. Csak ha van átadandó infó. |
| `plan-input-from-prev.md` | írja: 01, 02 · fogyasztja: **03** | A spec-ből kivett vagy a kutatás során felszínre került technikai/implementációs részletek. |
| `tasks-input-from-prev.md` | írja: 02, 03 · fogyasztja: **04** | Előkészítő lépések és sorrend-megkötések a task-bontáshoz. |
| `validate-input-from-prev.md` | írja: 03, 04 · fogyasztja: **07** | Futtatási előfeltételek és üzemeltetési tudnivalók a validáláshoz (pl. „a stack indítása előtt VPN kell"). |
| `spec-input-for-upcoming.md` | írja: a ciklus bármely fázisa (a `06` és a `07` is) · átveszi: a **következő** ciklus `01`-je vagy quick-flow-ja, felvett ciklusnál a `02`-je | A **következő ciklusnak** szóló, részletgazdag tétel (mezőlista, hibaesetek, példa kérés / válasz). A fájl végére fűzve, csak ha még nincs benne; a roadmapba egysoros mutató. Csak ha van tétele. |
| `analyze/analyze-report.md` | 05 | Kereszt-fázisos konzisztencia jelentés (`PASS` / `FAIL`), **iterációnként** egy fejezet a hurok-naplóban: melyik hat ellenőrzés futott (duplikáció, ambiguitás, alulspecifikáció, konvenció-ütközés, lefedettség, végrehajthatóság — a három szemantikai `as-analyzer`-elemzés, az `as-analyzer-exec` és a mechanikus kapu), a megállapítások táblája (azonosító · súlyosság · mi a baj · célfázis · kérte-e a felhasználó a javítást), a javítás és a végrehajthatósági ellenőrzések. A súlyosság három szint: `Must fix` (blokkol, a javítás kérdés nélkül indul), `Suggested` és `Nice to have` (ezekről a felhasználó dönt). A záró fejezet a jóváhagyott terv lefedettségét mutatja (a kapu generálja). Az iteráció = egy diagnózis + a felhasználó döntése + a javítás. **Az analízis minden fájlja a ciklus `analyze/` almappájában él.** |
| `analyze/iter-NN/analyze-task.md` | 05 | Az **iteráció munkalistája**: a `Must fix` tételek és azok, amelyek javítását a felhasználó kérte. A fixer-subagentek kizárólag ennek nyitott tételein dolgoznak, a hurok egy iteráción belül nem kérdez. Egyetlen írója az orchestrátor. Mellette az `iter-NN/gate-findings.md` a mechanikus kapu naplója. |
| `analyze/slices/` | 05 | A mechanikus kapu `--emit-slices` kimenete: a három szemantikai `as-analyzer`-elemzés bemenete, a tervezési dokumentumok szó szerinti kimetszéseként. `.gitignore`-ral rejti magát, nem kerül commitba — csak munkafájl, a felhasználónak nem kell olvasnia. |
| `imp-decision.md` | 06 | Implementációs döntési napló: nem egyértelmű megoldások és a 3-próba szabály utáni leállások. |
| `test-report/implement/` | 06 | **Hivatalos fázis-mappa (TR6).** Mindig tartalmazza a `check-log.md`-t; ha a `conventions.md` `**Riport-fázisok:**` mezője felsorolja az `implement`-et, akkor a 06 záró állapotának teljes riport-készletét is (ugyanaz a tábla, ugyanaz a `report-gate-check.py` kapu, `--report-subdir test-report/implement`). Ha nem, a bizonyítékot a 07 első TELJES köre adja. |
| `test-report/implement/check-log.md` | 06 | A `[CHECK]` futások append-only naplója: idő, task, hányadik próba, mód (normál / validate-loop), a **ténylegesen kiadott parancs** és a darabszámok (`X passed / Y failed / Z skipped`) — a bukott próbák is. Enélkül az implementációs fázisból csak a `- [x]` pipa maradna, ami állítja a zöldet, de nem bizonyítja (a chat `/clear` után nincs). A sort a `check-log-append.py` írja: a `[CHECK]` parancsot szó szerint futtatja, a darabszámot a futás után azonnal kiolvassa (a kör-mappán kívüli eredményfájlból is), és jelzi, ha az eredményfájl régebbi a futásnál vagy a futtató szerint a teszt gyorsítótárból jött; task nélküli javításnál a `Task` cella `TFV` + a hibaleírás száma (`TFV02`). |
| `test-report/validate/failure-counter.json` | 07 · `as-validate-quick-flow` | A bukás-számláló gépi fájlja, a `failure-counter.py` írja (kézzel nem szerkesztjük): legfeljebb **három javítási kísérlet** egy közös számlálón, és a két javítás után is visszatérő tétel jelzése. A megszakadt futás folytatásakor innen számol tovább. |
| `test-report/validate/round-NN/code-review.md` | 07 | Az `as-reviewer` ágens code review jelentése **körönként**, a kör mappájában (lásd fent): fejléc (a review állapota, a kör, mit nézett), egy kódmentes összefoglaló, és három szakasz — `Must fix` (`MF-NN`, blokkol), `Suggested` (`SG-NN`) és `Nice to have` (`NH-NN`) —, a tételek pipa és állapot nélkül: a tétel sorsát a riport megállapítás-táblájának `Állapot` oszlopa mutatja. Ha a tétel oka egy `DoD-NN` / spec-mondat szó szerinti követése, vagy a helyes javítás ütközne vele, a tétel végén `[spec-ütközés: DoD-NN]` jelölés áll — ebből drift lesz, nem kódjavítás a `DoD` ellenében. Az azonosító csak a tételsor elején áll azonosítóként (`- **MF-NN** — …`); a szabad szövegben a lezárt tételekre a kör számával hivatkozik, azonosító-tartomány nélkül — a gép a tételsorokat olvassa. |
| `test-report/pr-validate/` | 09b · a PR köre | A PR körének validálása: **ugyanaz a készlet, mint a `validate/`** (riport, számláló, `round-NN/` körönként, bukáskor `failed-validation-NN.md`), saját számozással — ugyanaz a skill fut (`as-validate`, quick-flow ciklusban `as-validate-quick-flow`), csak más mappába. Ha a helyi zöld teljes kör ugyanerre a kódra szól, a kör kihagyható: ilyenkor csak a `skipped.md` áll itt (melyik helyi kör, melyik commit, a fő branch SHA-ja), és a merge-kapu a `validate/` utolsó körének táblájából olvas. |
| `test-report/dev-test/` | `as-merge-deploy-test` | A PR nélküli ciklusvég dev-tesztje a deploy után (a deploy paraméterei: [conventions.md](conventions.md#deploy-a-teszt-környezetre-a-telepítés-egy-helyen)): `results.json`, a teszt-riportok, a `deploy.log` és a `deploy-log.md` (mit, hova, melyik címkével telepítettünk, a health-check eredménye). Csak kitöltött `## Deploy a teszt-környezetre` szekció mellett készül. Bukáskor a bizonyíték itt marad, mellette a `diagnostics.log` (a `Hiba-diagnosztika` kimenete, a visszaállítás előtt), a `rollback.log` (a visszaállító parancs kimenete) és a `failed-validation-NN.md`. Zöld dev-teszt után a skill a projekt `.alespec-env/deploy.env` fájljába írja az utolsó sikeres deploy nyomát (`DEPLOY_LAST_SUCCESS=<dátum> <verzió>`), és a bizonyítékkal együtt commitolja; a fájl a ciklus mappáján kívül él, és ha még nincs benne a sor, a következő deploy a lánc első futása. **Bukáskor hurok-mappa is:** a javító hurok körei a `round-NN/` almappákba kerülnek, a riport a `validation-report.md`, a számláló a `failure-counter.json` — ugyanaz a készlet, mint a `validate/` mappában; a `failed-validation-NN.md` csak a hurok kimerülése, nem javítható eset vagy környezeti hiba után készül. |
| `test-report/<mappa>/failed-validation-NN.md` | írja: a validáló skill · `as-merge-deploy-test` | Hibaleírás, ha a validálás vagy a dev-teszt **emberre vár** (kimerült a három javítási kísérlet, vagy a hiba nem javítható a hurokban): mi bukott, miért állt meg a hurok, mit próbált, melyik fázisban lehet a hiba (`Javasolt fázis`: kódhibánál — kódszintű döntésnél — `06`, a generált dokumentáció eltérésénél `08`, spec / `DoD` szintű döntésnél és a PR körében a drift-javaslat `drift-NN` — egy `[spec-ütközés]` jelölésű nyitott tétel mellett nem lehet `06`, a `validate-gate-check.py` őrzi —, quick-flow ciklusban a `tasks.md`; környezeti hibánál és a drift-korlátnál nincs fázis, ember dönt), és a kimásolható folytató parancs (a drift-korlátnál parancs helyett a nyitott spec-kérdés, döntésre). Tervezési fázist (`02`, `03a`, `03b`) a leírás nem címez. A jóváhagyott spec és terv hibája nem ide kerül: az mechanikus javítás vagy drift (lásd a 10.3 pontot). Státusza `Nyitott` → `Bedolgozva` (a fogadó fázis írja) → `Lezárva` (a következő zöld futás után). A számozás **mappánként** folyamatos, sosem használjuk újra. A fogadó fázis újranyitja a saját dokumentumát, és belőle dolgozik; a validálás maga nem változtat a tervezési dokumentumok státuszán. **A kiváltó ok:** a fejléc `Kiváltó ok` mezője `ellenőrzött` (az `Ellenőrzés módja` egy, a bizonyíték-mappában lévő ellenőrzés kimenetét vagy egy `fájl:sor`-t nevez — telepítési bukásnál jellemzően a diagnosztika `deploy-snapshot.md`-je: a telepített példány környezeti változóinak és csatolt forrásainak nevei és kulcsai, értékek nélkül) vagy `feltevés` (akkor a „Hogyan folytasd” első lépése az ok ellenőrzése); előzmény mellett az „Az előzmény oka ennél a bukásnál” mondat (`ugyanaz` · `más ok` · `nem vizsgált`) — az ok nem öröklődik. A commit előtt a `failed-validation.py check` kapu. |
| `test-report/validate/validation-report.md` | 07 · `as-validate-quick-flow` | A validálás riportja a fejlesztő gépén: körönként egy fejezet (`## Kör N`) négy szakasszal — „Teszt lépések” (egy lépés = egy sor), „Megállapítások” (az `Állapot` oszloppal: `új` · `nyitva` · `lezárult` · `nem javítjuk`), „Javított tételek” (tételenként mi változott és melyik fájlban, a változott fájlok ellen ellenőrizve) és „A kör döntése” (javítás után a javítókkal és a két kapu ítéletével) —, mindegyik alatt egy magyarázó sorral, a végén összegzés — a `round-log.py` írja. Egy hibaleírás bedolgozása utáni újravalidálásnál a fejléc `Újravalidálás` sora és az első kör döntése megnevezi a bedolgozott hibaleírást. A fejezet elején áll, hogy a kör **teljes kör** (minden teszt, a teljes review, DoD-kapu) vagy **gyors kör** (a javítás utáni gyors ellenőrzés: gyors tesztek, a bukott elem, a javítás review-ja); `PASS` csak teljes körből adható. Egy megszakadt futás horgonya is. Régi ciklusban a riport a `test-report/` gyökerében áll. |
| `test-report/validate/round-NN/` | 07 · `as-validate-quick-flow` | Körönként külön mappa a kör **összes** artefaktumával: a teszt-riportok (a `conventions.md` `## Teszt-riportolás` táblája szerint), a `sonar-report.md`/`.html`, a `results.json`, a statikus ellenőrzések kimenete, a kör **review-ja** (`code-review.md`: `MF-NN` `Must fix` · `SG-NN` `Suggested` · `NH-NN` `Nice to have`; gyors körben az előző kör tételeinek állapota is), a tesztek átnézése (`test-review.md`, `TMF-NN` tételekkel — a zöld teljes kör végén, csak a teljes flow-ban; gyors körben vagy bukott lépést tartalmazó körben a `validate-gate-check.py` bukik), a javítás utáni írás-hatókör kapu gépi kimenete (`scope-before.json`, `scope-after.json`) és bukott kör után a **javítás munkalistája** (`validate-task.md`). A mappa száma = a `## Kör N` sorszáma; korábbi körök mappái sosem íródnak felül. |
| `test-report/validate/round-NN/sandbox-log.md` · `round-NN/sandbox/` | 07 · `as-validate-quick-flow` | A **próba-telepítés** bizonyítéka (csak telepítést érintő ciklus teljes körében, `homokozó` / `helyi klaszter` módnál): alparancsonként (`down` · `up` · `smoke` · `diag` · `down`) a kilépési kód és a kimenet vége; a `sandbox/result/` a smoke eredménye (lehetőleg JUnit XML), bukáskor a `sandbox/diag/` a diagnosztika (a példány naplója, a cél-környezet eseményei, a generált készlet, a `deploy-snapshot.md`). A kör `results.json`-jában a `sandbox` sor (lefutott, bukott, környezeti hiba, vagy kimondott kimaradás okkal). |
| `…/round-NN/results.json` | 06 · 07 · `as-merge-deploy-test` | A kör gépi eredménye, a `run-tests.py` írja: `started_at` (a kör kezdete — a TR7 frissességi padló), `cycle` (cikluson kívüli futásnál `null`), `table_source`, **`commit`** (a `HEAD` SHA a kör indításakor) és **`dirty`** (`true`, ha egy **követett** fájlon commitolatlan változás volt — az untracked fájlok, pl. a kör saját riportjai, nem számítanak), utána kategóriánként a `results` és a `suggestions`. No-VCS projektben a `commit` és a `dirty` `null`. A kódállapotból kapu nem ítél — audit-nyom: melyik kódon volt zöld; a PR-kör kihagyása is ebből dönt. Az `--append` eltérő `cycle`/`table_source`/`commit`/`dirty` esetén `exit 2`-vel megáll. |
| `ale-spec.version` | írja: `cycle-status.py --write` (a fázis-záró commitok előtt), a `08`, a quick-flow és az `as-validate-quick-flow` záró lépése (`alespec-version.py --stamp`) | Melyik ale-spec verzióval készült a ciklus: soronként `<fázis>: <az /as-version sora>`. Az első lezárt fázis írja az első sort; a későbbi fázis csak akkor fűz hozzá, ha a verzió (branch, commit, commitolatlan forrás, platform) eltér az utolsó sortól — így látszik, ha a ciklus közben újratelepítettétek a keretet, vagy egy fázis más platformon futott. Hiányzó `alespec-install.json` mellett a sor `ismeretlen verzió`, és a fázis nem áll meg. A fázis-záró commit része. |
| `version-bump.json` | `as-merge-deploy-test` / 09b / CI `CE4/b` (No-VCS: a lezáró lépés) | A verzió-léptetés nyoma, a `version-bump.py` írja: `from` · `to` · `step` (`MAJOR`/`MINOR`/`PATCH`) · az ok · a kiinduló ág · a `changed` fájlok. Ebből dolgozik a `--restore` (pl. bukott validálás vagy dev-teszt után), és No-VCS projektben ez az őr a kettős léptetés ellen. Maga a verzió a projekt gyökerében álló **`VERSION`** fájlban él (egy sor semver), nem itt. |
| `bugfix-XX/bug-report.md` | írja: `as-report-bug` · fogyasztja: **02, 03a** (és az `as-synchronize-cycle`) | Egy hibajegy: várt vs. tapasztalt viselkedés, repró, az észlelés kiadása, az érintett ciklus, a reprodukáló teszt (→ a javítás `[RED]`-je), a hibaanyag fájlként. **Státusz** mezője `Rögzítve` → `Bedolgozva (cycle-NN, <fázis>)` — a bedolgozó fázis írja; enélkül a `/clear` után nem eldönthető, hogy a hibajegy beépült-e. Külön hibajavító ciklusban `bugfix-01/`, a `Felfüggesztett ciklus` mezővel, ami megmondja, hova kell visszatérni. |
| `suspended.md` | írja: `as-report-bug` · törli: `as-synchronize-cycle` | A felfüggesztés jelölője: a ciklus le van parkolva, mert egy külön hibajavító ciklus fut előbb — a nevét a `Hibajavító ciklus` mező adja, a `cycle-status` ⏸ sora is ezt mutatja, a szinkron pedig csak akkor törli a jelölőt, ha ez a ciklus a fő branch-en lezárt. Amíg áll, minden fázis-skill **megáll** (`context-check`), és a `cycle-status` kijelzi; commitolt, tehát túléli az ágváltást. |
| `manual-test-plan.md` | *(nem fázis — `/as-manual-test-plan`, az 05 után bármikor)* | Kézi tesztterv: `Környezet és indítás` (komponens, port, health endpoint, szó szerinti indító/leállító parancs), `Tesztadatok` (userek jelszóval, tokenek, seed, takarítás — TC5 titok-szabállyal), `Automata tesztek` (a plan gépi futtatási táblája + az eredmények helye), `TG-NN` **kézi tesztcsoportok** (mit tesztelünk · előfeltétel · lépés-tábla konkrét elvárt eredménnyel · `curl` **és** `.http` blokk · takarítás), `Nem kézzel tesztelhető` (MT10: indoklás + mi fedi), `Lefedettség` (`DoD-NN → TG-NN`) és `Változásnapló`. **Kétmódú:** `Tervezett` (a tervből, valós kódon nem verifikált) vagy `As-built` (a kódhoz ellenőrizve — eltérésnél a kód nyer). Determinisztikus kapu: `manual-test-gate-check.py` (MG1–MG10). **Nulla visszacsatolás:** a 07 és a 09 nem kapuz rá, eredményfájl nem készül. |
| `doc-sync-plan.md` | 08 | Az `as-doc-sync-planner` per-fájl pipálható terve a `docs-generated/` frissítéséhez (mit kell tenni / nincs teendő + drift-megállapítások). A végrehajtás **és** a megszakítás-utáni folytatás determinisztikus horgonya (a fő ágens pipálja). |
| `doc-sync-questions.md` | 08 | A doc-sync döntési pontjai és kapu-bukásai (`Knn`). A fő ágens kérdez egyenként; nyitott `[ ]` kérdésnél a fázis megáll. Sosem törlünk, csak `[x]`. |

### 10.1 Fázisok közötti átadás (`*-input-from-prev.md`)

**Milyen problémát old meg (IP1):** egy fázisban rendszeresen felszínre kerül olyan információ, ami **értékes, de nem oda tartozik** — túl technikai, túl részletes, vagy egyszerűen a következő fázis dolga. A skillek eddig ezt **törlésre** utasították: a `02-write-spec` szó szerint azt írja, hogy „ha egy mondat technológiát, fájlnevet, függvényt nevez meg → az plan-be való, töröld a spec-ből". Vagyis az infó a kukába ment, nem a következő fázisba — a `03` pedig újra felderítette (vagy nem). Ezek a fájlok adnak neki **célt a kuka helyett**.

| Fájl | Ki írhat bele | Ki fogyasztja |
|---|---|---|
| `spec-input-from-prev.md` | 01-add-cycles | **02**-write-spec |
| `plan-input-from-prev.md` | 01, 02 | **03**-write-plan |
| `tasks-input-from-prev.md` | 02, 03 | **04**-write-tasks |
| `validate-input-from-prev.md` | 03, 04 | **07**-validate |
| `spec-input-for-upcoming.md` | a ciklus bármely fázisa (a `06` és a `07` is), csak a fájl végére fűzve — a **következő ciklusnak** szóló, részletgazdag tétel | átveszi: a következő ciklus `01`-je (lánc: az előző ciklus fájlja; gyűjtés: minden más ciklusmappa nyitott tétele) vagy quick-flow-ja (rákérdez: megvalósítja, vagy továbbmásolja); ha a következő ciklus már fel volt véve, annak `02`-je közvetlenül a forrásból, a roadmap-mutatót követve · fogyasztja: a célciklus `02`-je |

Mind a ciklus mappájában (`specs/cycle-NN-<name>/`). **Egy fázis több fájlba is írhat** ugyanabban a futásban, ha az infót szét kell szórni (pl. a 02-ben felmerülő technikai részlet a `plan-input`-ba, a belőle következő tesztelési előfeltétel a `validate-input`-ba). A **06-implement** szándékosan nem kap sajátot: az eleve beolvassa a `plan.md`-t és a `tasks.md`-t, tehát az implementációs részlet oda tartozik.

**A legnagyobb „táplálója" a 02 koordináta-kiszűrése (KX).** A spec-be leggyakrabban **környezeti koordináták és eljárás-leírások** szivárognak be (remote hostok, `localhost` portok, image-nevek, deploy-parancsok, teljes deployment-runbookok a `Teszt specifikáció` szekcióban), mert hasznos infónak tűnnek. A `02-write-spec` ezért egy **kötelező kiszűrő rutint** futtat — új spec írásakor **és** meglévő spec újrafutásakor is —, ami ezeket felismeri és **áthelyezi** (nem törli) a `plan-input-from-prev.md`-be, a spec-ben pedig szimbolikus hivatkozást hagy (`{PUBLIC_BASE_URL}`). Az elhatárolás egyetlen szabályban: **az endpoint-útvonal szerződés (spec), a host / base URL / port / namespace / image / parancs koordináta (plan)**. A `03a-write-code-plan` ennek a tükrét futtatja: ha a spec túl technikai maradt, az adatot **átemeli a planbe** és jelzi a felhasználónak (a `spec.md`-t nem írja át) — mert a `plan.md`-nek **önhordónak** kell lennie: az `as-test-runner` kizárólag azt olvassa, tehát ami nem ott van, az soha nem fut le.

**A fogyasztó oldalon a hivatkozás nem elég (dereferencing).** Az átadott tétel gyakran magas absztrakciós szinten fogalmaz (*„képfájl build és push a registrybe a `build.sh` futtatásával"*). A `03a-write-code-plan` **nem reprodukálhatja a bemenet absztrakciós szintjét**: ha egy tétel scriptre, eljárásra, meglévő tesztre vagy külső API-ra **hivatkozik**, a hivatkozást **fel kell oldania a forrásból** — a script tényleges parancsai, a registry-host, a teljes JSON payload minden kötelező mezővel —, és a konkrétumot a `plan.md`-be írnia, forrás-megjelöléssel. Nagy vagy szétszórt forrásnál az `as-researcher` subagentet hívja, **literál értékeket kérve**; az as-researcher erre kapott egy szűk kivételt a „soha nem nyers fájltartalom" szabálya alól (rövid, szó szerinti részletek: parancs, URL, payload, szignatúra — de nem teljes fájl, és titok helyett pointer). Ez azért kritikus, mert a `04`, a `06` és az `as-test-runner` **már nem látja a spec-et és a forrást**: ami nem került a `plan.md`-be, az számukra nem létezik.

**Tétel-formátum** — checkbox-lista, a kérdés-fájlok mintájára, forrás-megjelöléssel:

```md
- [ ] I01 — [az átadott információ] _(forrás: 02-write-spec)_
- [x] I02 — [az átadott információ] _(forrás: 01-add-cycles)_ → beépítve: plan.md „Tervezett módosítások"
- [x] I03 — [az átadott információ] _(forrás: 02-write-spec)_ → elvetve: a ciklus scope-ján kívül
```

**Szabályok:**

- **Sosem törlünk** — a lezárt tétel `[x]` + egy soros megjegyzés (`→ beépítve: <hova>` / `→ elvetve: <miért>`).
- **Nem blokkol menet közben**, de a **fázis lezárásakor nem maradhat nyitott tétel**: minden fogyasztó fázis minőségellenőrzésében kötelező pont, hogy minden tétel vagy beépült, vagy **explicit indokkal elvetett**. Csendben átlépni tilos — ez a védőháló egy gyengébb modell ellen, amely különben ignorálná a fájlt.
- **Nem kérdez.** Határvonal a `*-questions.md`-hez: a **kérdés** = „nem tudom, döntsd el"; az **input-from-prev** = „tudom, de nem ide tartozik". Ami eldöntendő kérdés is, az kérdésként megy a saját fázis `*-questions.md`-jébe.
- **Üres váz nem készül** — a fájl csak akkor jön létre, ha van mit beleírni; a hiánya nem hiba (ugyanaz az elv, mint a `test-conventions.md`-nél).
- **Ami nem a következő fázisba, hanem egy későbbi CIKLUSBA tartozik**, az a `specs/roadmap.md`-be megy, nem ide. Ami pedig a **jövő összes ciklusában** kell (visszatérő teszt-elvárás), az a `specs/test-conventions.md`-be — annak a `08-doc-sync` a gazdája. **Kivétel a következő ciklusnak szóló, részletgazdag tétel** (mezőlista, hibaeset-mátrix, példa kérés / válasz, a felhasználó szó szerinti megkötése): az a saját ciklus `spec-input-for-upcoming.md`-jébe kerül (a fájl végére, csak ha még nincs benne), a roadmapba pedig egy egysoros mutató, amely a részletet nem ismétli; az átvevő a forrásban és a mutatón zárja a tételt (lánc + gyűjtés az `01`-ben, a felvett ciklus `02`-je a mutatót követi).
- **Az önjavító hurkok fix-módjai (05/07/09) teljesen figyelmen kívül hagyják** ezeket a fájlokat — sem nem olvassák, sem nem írják. A fix-mód célzott javítás egy `Must Fix` listára; az átadás-mechanizmus újrafuttatása ott csak költség és zaj lenne.
- **Az 05-analyze read-only diagnózisa viszont figyeli:** az `s2-coverage` kör a `spec-`/`plan-`/`tasks-input-from-prev.md` nyitott `[ ]` tételét **lefedettségi hiányként** jelzi (a `validate-input`-ot nem, mert annak a fogyasztója utána fut). A `Must Fix` azt nevezi meg, **mi maradt ki** a `spec.md`/`plan.md`/`tasks.md`-ből — nem a pipálást kéri, hiszen a fixer ezeket a fájlokat nem írja.
- A **`quick-flow`** nem érinti: háromfázisú, egy kontextusban fut, nincs mit átadni fázisok között.

**A roadmap-bejegyzés és a `spec-input-from-prev.md` határa.** A roadmap-bejegyzés **összefoglaló**: a viselkedés egy bekezdésben, az érintett komponensek, az előfeltétel, a teszt-kritérium. Az `01` interjújának részletei — konkrét hibaeset, mezőlista, példa kérés/válasz, üzleti szabály, a felhasználó szó szerinti megkötése — a `spec-input-from-prev.md`-be kerülnek, nem a roadmapba; a fájl, mint a többi átadó fájl, csak akkor jön létre, ha van tétele. **Egy tétel egy helyen:** ami egy korábbi ciklusból jön, annak a roadmap-bejegyzés `Input from prev cycle` alszakasza az egyetlen helye — az `01` nem másolja át az átadó fájlokba. A `02` a feldolgozáskor dönt: a viselkedés a `spec.md`-be kerül; a technikai részletet a `plan-input-from-prev.md`-be adja tovább, és a roadmap-tételt `[x] → továbbadva: plan-input-from-prev.md` jelöléssel zárja.

**A `02` bemenetei — melyik fájl mire való:**

| Bemenet | Mi kerül bele | Ki írja |
|---|---|---|
| a roadmap ciklus-bejegyzése | összefoglaló: a viselkedés egy bekezdésben, érintett komponensek, előfeltétel, teszt-kritérium | `01` |
| a bejegyzés `Input from prev cycle` alszakasza | egy **korábbi ciklus** bármely fázisában felmerült, ennek a ciklusnak szóló tétel (egyetlen helye ez) | bármely fázis, csak hozzáfűzéssel; a még fel nem vett ciklusnak szólót az `01` osztja be |
| `cycle-design-input.md` | a felhasználó saját, szabad szövegű ciklus-leírása (elvárások, vázlat, példák) | a felhasználó (vagy az `01` egy brainstormból desztillálva); fázis nem írja |
| `spec-input-from-prev.md` | az `01` interjújának részletei, amelyek a roadmap összefoglalójába nem valók | `01`, csak ha van tétele |

A mechanizmus közös leírása egyetlen helyen él — `prompts/shared-hu/input-from-prev.md` —, amelyet a telepítő **build-time inline** beágyaz a hivatkozó skillek (`01`, `02`, `03`, `04`, `07`) telepített változatába; a skill csak a saját, fázis-specifikus részét írja a marker körül (mit olvas be, mely fájlokba írhat).

### 10.2 A `plan.md` táblái

**A `TLS-kapcsolatok` tábla és a `HTTP-kivételek` lista.** A `Környezeti koordináták` alatt, ha a projekt `HTTPS mindenhol: igen` (vagy a terv bármely címe `https://`): kapcsolatonként egy sor, **a mockok és a segédkomponensek is** — `ID` (`TLS-NN`) · `Irány` (be / ki) · `Cél (host:port)` · `CA-forrás` · `Tanúsítvány-ellenőrzés` (be / ki + a kapcsoló kulcsa és alapértéke) · `Hostnév-ellenőrzés` · `mTLS` (nincs / a kliens-tanúsítvány forrása) · `Telepítéskori forrás` (Secret / ConfigMap / fájl — a KF1-gyel összevetve) · `Helyben` (`local-tls.py` / a projekt eszköze). A teszt-terv minden sorhoz pozitív és negatív `TS-NN`-t tervez (`**TLS:** TLS-NN pozitív|negatív`). A `HTTP-kivételek` lista (`- <host:port vagy komponens> — <indok>`) a HTTPS-t nem tudó komponenseké; minden más `http://` cím `Must fix` (`HT1`).

A `plan.md` három táblát **gépi úton olvasnak** a kapuk és a futtató script. Ezért kötött az oszlopaik sorrendje és tartalma: egy átfogalmazott fejléc vagy egy szabad szöveges cella nem „csak stílus", hanem a kapu vagy a futtató hibaüzenete. A három tábla két kérdésre és egy végrehajtási feladatra felel:

- **Megterveztünk-e mindent, amit a spec kért?** (spec → terv) — a **Spec-lefedettség** (10.2.2) és, a képességek szintjén, a Fordított lefedettség táblát visszafelé olvasva.
- **Van-e a tervben olyan, amit senki nem kért?** (terv → spec) — a **Fordított lefedettség** (10.2.1). Ez a hatókör-túllépés és a kéretlen aranyozás elleni védelem: ami nem vezethető vissza a specre, annak teszt és elfogadási feltétel nélkül jutna fejlesztésre.
- **Mit futtasson a script, és mikor?** — a **Gépi futtatási tábla** (10.2.3).

| Tábla | Ki írja | Mire való | Ki olvassa |
|---|---|---|---|
| Fordított lefedettség | `03a` | terv → spec: minden tervezett képességnek van spec-forrása | `analyze-gate-check.py` (`S3`, `SC2`, `SC3`, `C1`) a `03a` lezárásakor és az `05`-ben |
| Spec-lefedettség | `03b` | spec → terv: a spec minden tesztesete és `DoD-NN`-je legalább egy plan-tesztesetre képződik | `analyze-gate-check.py` (`C3`, `TS7`) a `03b` lezárásakor és az `05`-ben |
| Gépi futtatási tábla | `03b` | a `run-tests.py` receptje: melyik kategória milyen paranccsal, hol és melyik fázisban fut | `run-tests.py`; `analyze-gate-check.py` (`TP4/b`, `PH1`, `EV2`–`EV5`); a `07` (`RUN1`) |

A normál irányt (spec → terv) a keret **két helyen** méri: a képességek szintjén a Fordított lefedettség táblát olvassa visszafelé (minden `DoD-NN`-re vezet-e vissza egy `[P-…]` szekció — `C1`), a tesztek szintjén a Spec-lefedettségből (`C3`, `TS7`). Együtt adják a `DoD-NN → [P-…] → task` láncot.

A példák egy képzeletbeli ciklusból valók: egy fordított proxy kap útvonal-szintű jogosultság-ellenőrzést (a `<host>` és a nevek helyőrzők).

#### 10.2.1 Fordított lefedettség — a scope-kapu (`SC1`)

**Szerep.** Megmondja, hogy a terv minden képessége mögött áll-e valaki kérése. Ha egy sorhoz nincs spec-forrás, a képesség nem kerülhet a tervbe.

**Felépítés.** Két kötelező oszlop. Az első a tervezett módosítások `[P-…]` azonosítója (nem sorszám, nem puszta cím), a második a spec-forrás: egy `DoD-NN`, egy követelmény vagy egy `spec.md`-hely. A teszt- és a támogató szekciók is sort kapnak: a `03a` a kód-oldali sorokat írja, a `03b` új sort hozzáadhat (például a teszt-artefaktumokhoz), meglévőt nem módosít. Ha egy szekció nem egy követelményt valósít meg, hanem másokat szolgál ki (mock, teszt-környezet, segéd-script), a második cella alakja: `támogató — <a támogatott DoD-NN, vagy egy mondatos indok>`. A kapu ezt forrásnak fogadja el, de DoD-pont lefedésének nem számítja.

| Plan-képesség / szekció | Spec-forrás |
|---|---|
| `[P-ROUTE-POLICY]` útvonal-szintű jogosultsági szabályok | DoD-01, DoD-02 |
| `[P-TOKEN-CLAIMS]` a token-claimek kiolvasása a kérésből | DoD-01 |
| `[P-ROUTE-CONFIG]` az útvonal-tábla konfigurációs fájlja | DoD-02 |
| `[P-DENY-LOG]` az elutasított kérések naplózása | DoD-03 |
| `[P-ERROR-PAGE]` a hibaoldal megjelenítése | `spec.md:58` |
| `[P-TEST-IDP]` teszt-azonosításszolgáltató mock | támogató — a DoD-01 és a DoD-02 tesztjeihez kell |

Egy **harmadik oszlop** (például `Indoklás`) megengedett, de csak emberi olvasásra szól: a kapu a sorból kizárólag az első két cellát olvassa.

**Ha egy sorhoz nincs spec-forrás, három út van — negyedik nincs:**

1. **vissza a `02`-be:** a képesség kell, ezért kérj rá `DoD-NN` pontot;
2. **hatókörön kívül:** a plan célkitűzésében kimondod, hogy ebben a ciklusban nem készül el, és kiveszed a tervből;
3. **`plan-questions.md` kérdés**, ha nem tudod eldönteni.

**Mit mér a kapu.** `S3`: a sor első cellája viseli-e a `[P-…]` azonosítót. `SC2`: minden sor második cellája spec-forrást (vagy a fenti támogató jelölést) nevez-e meg — üres cella, `—` vagy szabad szöveg nem forrás. `SC3`: a Tervezett módosítások minden `[P-…]` szekciója szerepel-e a táblában. `C1`: a táblát visszafelé olvasva minden `DoD-NN`-re vezet-e vissza egy `[P-…]` szekció. A `03a` lezárásakor (`--plan-code-only`) és az `05`-ben egyaránt FAIL, ha bármelyik sérül.

#### 10.2.2 Spec-lefedettség (`TP1`)

**Szerep.** Megmondja, hogy a spec minden tesztesete és minden `DoD-NN` pontja megjelenik-e a tervben. Erre azért van szükség, mert az `as-test-runner` és a `run-tests.py` csak a `plan.md`-t olvassa: ami nem került át, azt senki nem futtatja.

**Felépítés.** Három oszlop: `Spec forrás` · `Plan teszteset(ek)` · `Szint`.

| Spec forrás | Plan teszteset(ek) | Szint |
|---|---|---|
| DoD-01 — jogosulatlan kérés 403-at kap | `TS-01`, `TS-02`, `TC-01` | integrációs |
| DoD-02 — az új útvonal-tábla betöltődik | `TS-03` | unit |
| DoD-03 — az elutasítás bekerül a naplóba | `TS-04`, `TC-02` | E2E |
| a hibaüzenet a felületen is megjelenik | `TS-05` | E2E (böngésző) |
| naplórotáció az éjféli váltásnál | nem automatizálható — kézi `[CHECK]` a végrehajtási sorrend 7. lépésében | — |

**Szabályok.**
- A `Plan teszteset(ek)` cella **kötelezően megnevez legalább egy `TS-NN` forgatókönyvet**. A `TC-…` önmagában nem elég: az egy tábla-sor, a `TS-NN` a végrehajtható forgatókönyv.
- A `Szint` nem szabad választás: a viselkedés természete dönti el. Ami a felhasználói felületen megfigyelhető, ahhoz **böngészős E2E** kell — az API-szintű E2E nem helyettesíti.
- Ha egy eset ebben a ciklusban nem tesztelhető, a sor **marad**, a cellában indoklással. Üresen hagyni vagy kihagyni nem lehet.
- A spec teszt-szerkezetét nem másoljuk át szabad szövegként: konvertáljuk `TS-NN` forgatókönyvekre.

**Mit mér a kapu.** `C3`: a spec minden esete és `DoD-NN` pontja megjelenik-e a táblában (`TP1`). `TS7`: minden sor megnevez-e legalább egy `TS-NN`-t.

#### 10.2.3 Gépi futtatási tábla (`TP4`)

**Az `Előkészítés` oszlop (a gépi tábla és a `conventions.md` projekt-táblája, a tábla végén, a fejlécből felismerve).** Előkészít: stack-indítás, csomag-építés — a nehéz kategóriáknál egyetlen futtatható szkript; az `Előfeltétel` innentől csak ellenőriz (elérhetőségi próba). Az előkészítés vagy az előfeltétel bukása környezeti hiba (`ENV`, `exit 4`), nem tesztbukás; a `Takarítás` ilyenkor is lefut. A régi, oszlop nélküli tábla érvényes marad a régi jelentéssel (a lint javasolja az áthelyezést, `PR2`); a hivatkozott szkript létezését és futtathatóságát a `PR1` (a tervezés kapuja a még nem létező szkriptet elfogadja, ha a terv vagy egy task létrehozza; a `run-tests.py --lint` futtatás előtt nem), a `package-smoke` sor előkészítését a `PS1` nézi. A `06` a fázis végén egyszer lefuttatja azokat a sorokat, amelyeket a fázisban írt vagy módosított.

**Szerep.** A `run-tests.py` receptje. Ha megvan, a `07` a teszteket **szkripttel** futtatja, és a nyers teszt-log nem kerül LLM-kontextusba; ha hiányzik, a `07` a drágább `as-test-runner` subagentre esik vissza, és a `03b`-nek jelez a hiányról. A tábla nem új információ: ugyanazok a parancsok, mint a forgatókönyvekben, gépi alakban.

**Oszlopok** (a sorrend kötött; az utolsó kettő opcionális, de új tervben mindkettő kitöltendő):

| # | Oszlop | Jelentés | Csapda |
|---|---|---|---|
| 1 | `Kategória` | a `conventions.md` `Teszt-futtatás` szekciójának kategória-szótárából való név | új nevet nem találunk ki: két néven gyűlne az eredmény ugyanarról |
| 2 | `Típus` | `gyors` (unit, integrációs, típus-ellenőrzés) vagy `nehéz` (E2E, regresszió) | a gyors kör csak a `gyors` sorokat futtatja, a `nehéz` csak teljes körben fut |
| 3 | `Előfeltétel` | a futás előtti parancs(ok) | `;`-vel több parancs is felsorolható, **mindegyik külön shellben fut** (az idézőjelen belüli `;` nem vág); nem-lokális környezetnél ide kerül az elérhetőségi probe. **Csak parancs** állhat benne — a magyarázat a táblán kívülre, a parancsban álló pipe `\|` alakban; a `run-tests.py --lint` és a kapu `PH2` szabálya a tábla **minden** sorát ellenőrzi, a `Fázis` szűrése nélkül. A `${VAR}` hivatkozások a környezetből és a `.alespec-secrets/` mappából oldódnak fel; ami sehol nincs, az a validálás belépőjénél, a kör előtt állít meg |
| 4 | `Parancs` | a teszt szó szerinti parancsa, lehetőleg gépi riporterrel (`--reporter=junit`, `--junitxml=…`) | a darabszám és a bukott tesztnevek így pontosak, nem becsültek |
| 5 | `Eredményfájl` | a repó gyökeréhez képest relatív útvonal | a script a kör-mappába másolja bizonyítéknak |
| 6 | `Formátum` | `junit` (ajánlott) vagy `text` | a `text` a kimenetből regexszel számol: gyengébb bizonyíték |
| 7 | `Takarítás` | a futás utáni parancs(ok) | **bukáskor is lefut**; `;`-vel több is megadható |
| 8 | `Környezet` | `lokális` vagy `remote` | lásd lent |
| 9 | `Fázis` | melyik fázis futtatja | lásd lent |

**Helyőrzők.** Kettő van, két különböző bázissal: a `{round}` a repó gyökeréhez képest relatív teljes kör-mappa (`specs/cycle-NN-<cycle-name>/test-report/validate/round-02`), a `{phase}` a `test-report/`-hoz képest relatív fázis-mappa (`validate/round-02`). A `{round}` elé **ne írj `test-report/`-ot**: a dupla előtag rekurzív riport-fát építene, ezért a `run-tests.py` `exit 3`-mal, futtatás nélkül megáll.

**`Környezet`.** `remote` minden futás, amely akár egyetlen, nem a saját gépen futó komponenst hív (a saját gépen futó konténer még `lokális`). Nem-lokális sorban a `Parancs` literálisan tartalmazza a cél-hostot — a célpont nem rejtőzhet konfigfájlban —, az `Előfeltétel` pedig egy elérhetőségi probe-ot ugyanarra a hostra, így egy le sem futó deploy nem pipálódhat zöldre. `localhost` vagy `127.0.0.1` nem-lokális sorban `exit 4` (`EV5`): a zöld eredmény nem a telepített komponensről szólna.

**`Fázis`.** Vesszős felsorolás, **minden sorban kitöltve**:

| Érték | Ki futtatja | Mikor jelöld |
|---|---|---|
| `implement` | a `06` fejlesztői hurka (`--phase implement`) | olcsó, gyors ellenőrzés a fejlesztés közben, amit a validálásban egy bővebb kategória úgyis lefed |
| `validate` | a `07` validálása, és a PR körében ugyanezek a sorok | minden, ami a ciklus zöldségét bizonyítja; drága vagy telepített környezetet igénylő kategória. Ide tartozik a **`package-smoke`** is (lokális): elindítja a megépített csomagot (konténer-image, futtatható archívum, bináris) a telepítési sablon konfigurációjával — a változónevek a sablonból, a titkok értéke a `.alespec-secrets/`-ből vagy próbaérték, sosem a repóban —, megvárja a health-checket, majd leállítja |
| `dev-test` | a PR nélküli ciklusvég a deploy után (`--phase dev-test`) | a telepített rendszeren futó kategória (jellemzően `remote`); **csak kitöltött deploy-szekció mellett érvényes**, különben `exit 3`. `kész` deploy mellett legalább egy `dev-test` sor kell (a tervben vagy a `conventions.md` állandó készletében), vagy a terv indokkal kimondja, hogy `Dev-teszt: nincs` — ekkor a health-check a bizonyíték |

Szabályok: a `DoD-NN`-t bizonyító teszt sosem csak `implement`, mert a `07` a validálási kör bizonyítékából joinol; legalább egy kategória `validate` fázisú; `kész` deploy-szekció mellett kell egy `package-smoke` sor (a tervben, vagy a `conventions.md` projekt-szintű táblájában, amelyet a ciklus örököl), vagy a deploy-szekcióban kimondott kivétel (`**package-smoke:** none — <ki, mikor, miért>`); az ismeretlen érték (például elgépelés) `exit 3`, futtatás nélkül. A régi jelölések nem állítanak meg, de új tervbe nem írhatók: az üres cella és a `mindkettő` figyelmeztetéssel `implement` + `validate`-ként fut, a megszűnt `post-merge` figyelmeztetéssel kimarad (ha a sornak más fázisa nincs, a sor is).

**Melyik teszt melyik fázisban fut?** A `Fázis` oszlop az **egyetlen forrás**: a `TS-NN` forgatókönyv fejléce csak a környezetet jelöli (`[local]` / `[remote]`), fázis-címkét nem kap, így nincs mit egymással összevetni és eltéríteni. Az oszlopot olvassa a `run-tests.py` (a `--phase` szűrő), az `analyze-gate-check.py` `PH1` szabálya és a `validate-gate-check.py` `RUN1` szabálya (a teljes körben a plan minden `validate` fázisú kategóriájának le kell futnia). Az ember a **validálási riportból** látja: a lépés-tábla kategóriánként kiírja a környezetet és a fázist (pl. `rest-e2e (remote · validate, dev-test)`). **Figyelmeztetés a `remote` + `validate` párosra (`EV11`):** ha egy nem-lokális kategória a `validate` fázisban fut, a validálás a *már futó* verziót ellenőrzi — a plannak ki kell mondania, hogy a céltelepítés a validálás előtt megtörténik (a `Tervezett módosítások` mondja ki, vagy az `Előfeltétel` a futó verziót ellenőrzi a `Futó verzió lekérdezése` paranccsal), különben az `analyze-gate-check.py` figyelmeztet. A `remote` kategória alapértelmezett fázisa a `dev-test`. PR-es projektben a figyelmeztetés nem szól (ott nincs `dev-test`, a telepítés a CI/CD dolga). A telepítés paramétereinek egyetlen leírása: [conventions.md: Deploy a teszt-környezetre](conventions.md#deploy-a-teszt-környezetre-a-telepítés-egy-helyen); a plan `Környezeti koordináták` szekciója alatti `Telepítés` alszakasz (`EV12`, PR nélküli projektben) erre hivatkozik.

| Kategória | Típus | Előfeltétel | Parancs | Eredményfájl | Formátum | Takarítás | Környezet | Fázis |
|---|---|---|---|---|---|---|---|---|
| unit | gyors | — | `npm test -- --reporter=junit --outputFile={round}/unit.xml` | `unit.xml` | junit | — | lokális | implement, validate |
| rest-e2e | nehéz | `curl -fsS https://<host>/health` | `API_BASE=https://<host> npm run test:e2e -- --reporter=junit --outputFile={round}/e2e.xml` | `e2e.xml` | junit | `./scripts/cleanup-seed.sh` | remote | validate |
| ui | nehéz | `curl -fsS https://<host>/health` | `PLAYWRIGHT_BASE_URL=https://<host> npx playwright test --reporter=junit` | `results.xml` | junit | — | remote | validate |
| smoke | gyors | `curl -fsS https://<host>/health` | `API_BASE=https://<host> npm run test:smoke -- --reporter=junit --outputFile={round}/smoke.xml` | `smoke.xml` | junit | — | remote | dev-test |

**Mit mér a kapu.** `TP4/b`: az oszlopok a keret sémáját követik. `PH1`: a `Fázis` cella érvényes és explicit, van `validate` sor, és a `dev-test` mellett van deploy-szekció. `PH3`: PR nélküli projektben, `kész` deploy mellett `Must fix`, ha sem a terv gépi táblája, sem a `conventions.md` állandó készlete nem ad `dev-test` sort, és a terv `Telepítés` alszakasza sem mondja ki indokkal, hogy `Dev-teszt: nincs — <indok>`; `under construction` deploy mellett nem szól. `PS1` (`run-tests.py --lint`): `kész` deploy mellett van-e `package-smoke` sor vagy indokolt kivétel — a `03b` lezárásakor, az `05` kapujában és a validálás belépőjén (`07`, `validate-quick-flow`) is fut, így a hiány már a validálás elején megállít. `EV2`–`EV5`: a nem-lokális sor cél-hostja, probe-ja. `RUN1`: a validálás végén a plan minden kategóriája lefutott-e (a kihagyott kategóriát a lépés-tábla indokolja — azt a sort csak a `round-log.py --skip-category` írhatja; kézzel írt „kihagyva” sor nem felmentés).

**Rokon tábla.** A `conventions.md` `Teszt-futtatás` szekciójának projekt-szintű táblája azonos oszlop-sémát használ (a `Fázis` ott `—`), ugyanazt a `run-tests.py`-t olvassa, és a ciklusokon kívüli futtatást szolgálja — lásd [Élő dokumentumok](living-docs.md), 11.3.

---

### 10.3 Drift-fájlok és a `Módosítások` napló

A jóváhagyott spec és terv **tartalmi** változása (lásd [Teljes flow](full-flow.md) 4.6) sorszámozott drift. A fájlok a ciklus mappájában élnek, a formátumuk kötött, mert gép olvassa (`drift-check.py`, `contract-guard.py`, `failure-counter.py`):

| Fájl | Mikor | Mit tartalmaz |
|---|---|---|
| `spec-drift-NN.md` | ha a változás a spec-et érinti — ez nyitja a láncot | fejléc: `Állapot` (`jóváhagyásra vár` → `jóváhagyva` → `bedolgozva`, vagy `elvetve`), `Dokumentum`, `Létrehozta`, `Ok-kategória`, `Érintett dokumentumok` (csak a nyitó fájlban), `DoD-gyengítés`, `Jóváhagyta`; az `Indoklás` és a `Tételek` tábla (`érintett azonosítók`: `DoD-NN`, `TS-NN`, `TC-NN`, `[P-…]`, `run-table: <Kategória>/<Fázis>`) |
| `plan-drift-NN.md` | a spec-drift beépítése után, vagy ha a spec nem érintett, ez nyitja a láncot | ugyanez a formátum |
| a `tasks.md` `## drift-NN` szekciója | a plan-drift után | a drift taskjai, a meglévő számozást folytatva |
| `## Módosítások` (a `spec.md` / `plan.md` végén) | minden beépítéskor | soronként egy drift: ok-kategória, mi változott, ki és mikor hagyta jóvá, a drift-fájl |

A sorszám ciklusszintű, és egy változást azonosít, nem egy fájlt (a következő szabadot a `drift-check.py --next` adja; az elvetett is foglalt). Jóváhagyás után a változás a dokumentum helyére épül: szövegnél és `DoD`-sornál `(drift-NN)` jelöléssel, táblasornál jelölés nélkül (azt a napló és a drift-fájl köti) — így a `run-tests.py`, a `dod-check.py` és a kapuk változatlanul a friss állapotot olvassák. A `drift-check.py` mondja meg, van-e függő drift (ilyenkor a `06`, a `07`, a `08` és a ciklusvég nem indul), és hogy a beépítés teljes-e.

## 12. Kérdéskezelés (spec-questions.md / plan-questions.md / tasks-questions.md / doc-sync-questions.md)

**A tanúsítvány-kérdések a spec kérdései.** Ha a spec HTTPS-kapcsolatot ír le, és a bemenet nem mondja meg, honnan jön a megbízott CA, kikapcsolható-e az ellenőrzés (és mi az alapértéke), van-e hostnév-ellenőrzés, kell-e kliens-tanúsítvány, mi történik lejárt vagy ismeretlen tanúsítványnál, és honnan kapja a telepített rendszer a tanúsítványt — a kérdés a `spec-questions.md`-be kerül; a `02` nem találgat.

A spec (02), plan (03) és tasks (04) fázisban az ágens nyitott kérdéseit külön fájlban tartja nyilván. A `tasks-questions.md` elsősorban az 05 önjavító hurok fix-módját szolgálja (de a normál 04 flow is hivatkozhat rá). A **08-doc-sync** ugyanezt a mintát követi a `doc-sync-questions.md`-vel: a döntési pontok és a DS22 kapu-bukások `Knn`-ként ide kerülnek, a fő ágens egyenként kérdez, és nyitott `[ ]` kérdésnél a fázis megáll (a subagent — `as-doc-sync-planner` — sosem kérdez közvetlenül).

**Struktúra** — minden kérdés-nyilvántartóban (a roadmap `Nyitott kérdések` listájában is) ugyanez az alak; a címsort a fázis adja:
```md
# Cycle NN: <cím> — Spec/Plan/Tasks/Doc-sync kérdések

_Válaszként elég a sorszám és a betű; `ok` = a javaslat, `mind ok` = minden nyitott kérdésre a javaslat._

- [ ] K01 — <teljes kérdő mondat>? — Miért számít: <egy mondat> · (a) … · (b) … · javaslat: (a), mert …
- [x] K02 — <teljes kérdő mondat>? → <döntés / válasz röviden>
- [ ] K03 — <teljes kérdő mondat>? — Miért számít: <egy mondat> · (a) … · (b) … · javaslat: (b), mert … _(K02-ből merült fel)_
```

**A kérdés alakja:** teljes kérdő mondat (nem téma-címke és nem egy `DoD-NN`), egy mondat arról, mi múlik rajta, két-három lehetőség és az ágens javaslata, indokkal. Válaszként elég egy szó: `ok` elfogadja a javaslatot, `mind ok` minden nyitott kérdés javaslatát, a `K02 b` egy másik lehetőséget választ; szabad szöveges válasz is lehet.

**Szabályok:**
- **Kérdezési kör (spec és plan):** az ágens a nyitott kérdéseket körönként teszi fel, hatás szerinti sorrendben (hatókör → biztonság → viselkedés → technikai részlet), egy körben **legfeljebb ötöt** — egy üzenettel megválaszolhatók (`mind ok`, vagy `K02 b, K04 ok`). A többi, alacsony hatású pont javasolt alapértékkel feltevésként jön, jóváhagyásra; ha egy válasz új, nagy hatású kérdést nyit, jöhet a következő kör. A roadmap, a tasks és a doc-sync kérdései továbbra is egyenként jönnek.
- A listából **soha nem törlünk** — lezárt kérdést `[x]`-szel jelölünk, a döntés megmarad.
- Új kérdés a lista végére kerül a következő `Knn` számmal.
- A fázis csak akkor zárható le, ha minden kérdés `[x]` és a felhasználó explicit megerősítette.

**Az analyze-hurok kérdés-folyama (05):** az önjavító hurok fixer-subagentjei (`spec/plan/tasks-fixer`) is **ide** írnak kérdést, amihez valódi döntés kell — de **nem kérdeznek közvetlenül a felhasználótól**. A kérdést az **orchestrátor (05-analyze)** teszi fel, a párbeszédben **fázis-prefixszel**: `SPEC/K07`, `PLAN/K03`, `TASKS/K02` (a fájlokban a kérdés sima `Knn` marad — a fájl helye kódolja a fázist). A user-felé minden kérdés fázis-fejlécet kap: `[FÁZIS · iter n/max X · FÁZIS/Knn]`.

**Státuszátmenetek:**

| Állapot | Feltétel |
|---------|----------|
| `Piszkozat` | Fázis indításakor |
| `Nyitott kérdések vannak` | Van legalább egy `[ ]` kérdés |
| `Tervezésre kész` / **`Teszt-tervezésre kész`** / `Task írásra kész` / `Implementálásra kész` | Minden `[x]` + minőségellenőrzés átment + felhasználó megerősítette |

> **A `plan.md` státusz-lánca két lépcsős (03a → 03b):** `Tervezésre kész` (spec) → **`Teszt-tervezésre kész`** (a `03a` zárja a kód-tervet) → `Task írásra kész` (a `03b` zárja a teszt-tervet). A `Teszt-tervezésre kész` **nem** fázis-vég a ciklus szempontjából: a `04`-et ezzel indítani hiba, a belépő kapuja (EG1) meg is fogja.

**Loop-markerek (LC1).** Amikor egy önjavító hurok visszanyit egy dokumentumot javításra, a státusz a fázis-megfelelő nem-kész értéket egy **suffix-markerrel** kapja (pl. `Piszkozat [analyze-loop]`, `Implementálásra kész [validate-loop]`). A marker jelentése egységes: **fix-mód aktív** → a fixer a státuszt automatikusan lépteti (felhasználói megerősítés nélkül; a user csak a kérdéseknél és a végső PASS-nál lép be), és a marker egyben a megszakítás-utáni folytatás horgonya. Lezáráskor (PASS / tiszta review) lekerül; feladáskor (`max X` / 3-próba / `max 5` / eszkaláció) a megrekedt állapot jelzésére a dokumentumon marad.

| Marker | Hurok / visszanyitott dokumentum | Fixer | Napló |
|---|---|---|---|
| `[analyze-loop]` | 05-analyze / tervezési doksik (`spec`/`plan`/`tasks`) | `spec`/`plan`/`as-tasks-fixer` | `analyze/analyze-report.md` (hurok-napló) + `analyze/iter-NN/analyze-task.md` |
| `[validate-loop]` | 07-validate, `as-validate-quick-flow` / `tasks.md` | `as-implement-fixer` (teszt/Sonar/DoD) és `as-review-fixer` (`Must fix`) — mindkettő 06 fix-mód, a kör `validate-task.md` munkalistájából | `validate/validation-report.md` + `validate/failure-counter.json` |

---

## 13. Egységes `Kész` státusz-lifecycle

Minden dokumentum a saját fázis-specifikus záró-státuszát kapja a keletkezésekor (`spec.md` → `Tervezésre kész`, `plan.md` → `Teszt-tervezésre kész`, majd `Task írásra kész`, `tasks.md` → `Implementálásra kész`), majd **`Kész`-re lép, amint a validate (07) PASS lezárja a ciklust**. Így a 08-doc-sync és a ciklusvég merge-ága a `spec.md`/`plan.md`/`tasks.md`-t már egységesen `Kész` státuszban várja.

> **A dokumentum-státusz és a CIKLUS állapota két különböző dolog.** A három dokumentum `Kész` marad a merge után is — azok tényleg elkészültek. Hogy a **ciklus** kész-e, azt a ciklusvég dönti el: PR nélkül a dev-teszt (ha a projektnek van deploy-szekciója, különben a beolvasztás), PR-rel a PR köre és a beolvasztás. Addig a roadmap ciklus-sora nem kap `✅`-t (PR-es úton a merge-kapu zöld eredménye után, a beolvasztás előtt kapja, a ciklus ágán), és a generált `cycle-status.md` mutatja, mi van hátra. Ami a beolvasztás után jön (kiadás, éles környezet), az a projekt CI/CD-jéé, a kereten kívül. Így egyetlen `Kész`-t váró kapu sem bővül tételesen.

---
