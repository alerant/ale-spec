# Egy ciklus artifact fájljai

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

## Egy ciklus artifact fájljai

Minden ciklus saját mappát kap: `specs/cycle-NN-<cycle-name>/`

**Gyakorló telepítésben** (`--training-mode`) minden itt felsorolt Markdown-fájl, a `specs/roadmap.md` és a `conventions.md` egy piros figyelmeztető blokkal kezdődik (`> [!CAUTION]` · „❗ **GYAKORLÓ MÓD — ÉLES (PRODUCTION) HASZNÁLATRA TILOS.** …”) — a fázis-záró commit teszi be; az elemzés ott egy-két iterációt (`iter-01`, javítás után `iter-02`) hagy, a validálás legfeljebb két kört (`round-01`–`round-02`), és ha a 2. kör után nyitott tétel maradt, a `test-report/validate/training-accept.json` rögzíti a gyakorló elfogadást — ezzel a `/as-cycle-status` a validálást KÉSZ-nek mutatja (a ciklus a szabály szerint továbbment), nem FOLYAMATBAN-nak. Lásd [Gyakorló mód](installation.md#gyakorló-mód---training-mode).

| Fájl | Fázis | Tartalom |
|------|-------|----------|
| `spec.md` | 02 | Üzleti viselkedés, követelmények, érintett területek, mock stratégia, Definition of Done. A DoD-pontok **jelölőnégyzetes listaelemek** (`- [ ] **DoD-NN:** …` — a jelölőnégyzet nélküli sort a `02` kapuja hibaként jelzi), **stabil `DoD-NN` azonosítót** és — erősen ajánlottan — **`· _bizonyíték:_`** mezőt kapnak (tesztnév / `cmd:` / `manual:`), amiből a 07 a `dod-check.py`-jal **gépi joinnal** értékel, LLM-ítélet nélkül. Ha egy pont csak a beolvasztás vagy a deploy után igazolható, a sora végén `[cikluson kívül: <ki ellenőrzi — CI / kiadás / kézzel>]` jelölés áll: ilyen ponthoz nem kell forgatókönyv és lefedettségi sor, a `07` nem kér bizonyítékot és nem várja kipipálva, a ciklus záró üzenete pedig felsorolja, ki ellenőrzi. A kötelező **`## Ideiglenes szerkezetek`** szekció minden kompatibilitási verziót és feature flaget, amit a ciklus bevezet, `TMP-NN` sorként deklarál (típus · mit · kivezetési kritérium · határidő, flagnél dátum) — vagy kimondja: `nincs ideiglenes szerkezet`; minden sornak a `specs/roadmap.md` `## Kivezetési tételek` táblájában is ott a párja, amit az ideiglenes szerkezetek kapuja (`--temp-only`) kétirányban joinol. A `Kockázatok` előtti **`Feltevések (jóváhagyandó)`** szakasz az apró pontok javasolt alapértékei (`- [ ] FT-NN — <alapérték> — <indok>`), amelyeket a felhasználó egy kérdésben, tételesen hagy jóvá; amíg van `- [ ] FT`, a spec nem `Tervezésre kész`, az elvetett feltevésből kérdés lesz. A fejléc `Kapu:` sora a lezáráskor futó két gépi ellenőrzés nyoma (`analyze-gate-check --paths-only, --temp-only — PASS (<dátum>)`); csak nyom, belépő kapu nem olvassa. Ha a `spec_sources` forrás-ponton plugin-példány futott, a spec egy **`## Források — üzleti követelmények`** alszakaszt is hordoz (példányonként `- <példány>: <cím> — <URL>` vagy `- <példány>: nincs forrás — <ok>`; a `plan.md` két felében ugyanígy a „Források — tervezési szabályok” és a „Források — tesztírási szabályok”). |
| `spec-questions.md` | 02 | A specifikációval kapcsolatos nyitott kérdések. A spec csak akkor `Tervezésre kész`, ha itt nincs `- [ ]` — és ha külső review-t kértél rá, a review elfogadva. Az elvetett feltevésből is itt lesz kérdés. |
| `plan.md` | 03 | Technikai végrehajtási terv, érintett komponensek, tervezett módosítások, teszt/ellenőrzési stratégia. **Önhordó:** a spec minden tesztesete és `DoD-NN` pontja leképződik plan-tesztesetre (a `Spec-lefedettség` tábla), a `test-conventions.md` receptjei fizikailag bemásolva, a **környezet-felkészítés** (token-beszerzés, stack-indítás, egyedi komponens build/deploy/rollback, seed) szó szerinti parancsokkal, a kötelező **`## Környezeti koordináták`** szekció (komponens base URL-ek, portok, health endpointok, szó szerinti indító/leállító parancsok, példa REST hívások a token-beszerzéssel, teszt- és API-userek jelszavakkal, minden paraméter — placeholder és üres cella nélkül, amit a terv kapuja ki is kényszerít; ha a ciklus semmit nem futtat egy cím ellen, a tábla helyett egyetlen sor: `nincs futó környezet ebben a ciklusban`), a **konfiguráció-életút** minden futtatási módra (ha a `Dev deploy` cella telepítéskor beadott forrást nevez meg, `[P-…]` hivatkozással vagy a meglévő telepítési sablon fájljával — ezt a kapu ellenőrzi —, titoknál a név a deploy-szekció `Szükséges titkok` mezőjében), a **`Telepítést érint`** mező a `Telepítés` alszakaszban (az alszakasz csak akkor áll a tervben, ha a projekt telepít: a dev deploy `ready`, vagy a próba-telepítés `needed` / `planned` / `ready`; `igen — <mi változik>` / `nem — <miért elég a sima csomag-csere>`; a kapu a `conventions.md` `## Telepítést érintő változások` táblája szerint a `files` mintákra eső `[P-…]` fájlokat és a `config` feltételt kiváltó konfiguráció-életút-sorokat veti össze vele), `igen` mellett a **`Telepítés kipróbálása a validálásban`** döntés (`igen | nem — <indok>`, a Felhasználó válasza; `nem`-nél a fejlesztő gépén a próba-telepítés, a `package-smoke` és a dev deploy kimarad), ha a projekt a validálásban dev deployt kér, a **`Dev deploy a validálásban`** (`igen — <mely feltétel>`) és a **`Dev-konfiguráció`** mező (`<fájl vagy ConfigMap / Secret>` — a dev-környezet értékeinek helye, a lefedett paraméterekkel), mellette az opcionális **`A ciklus maga telepít`** mező (`igen — <mikor, hogyan, melyik verziót>`, ha a ciklus maga telepít; a `09` megerősítése ilyenkor a deploy kihagyását ajánlja, és az `igen` mellett a `Telepítést érint: nem` ellentmondás, amit a kapu jelez) és a **fordított lefedettség** (minden plan-képességhez spec-forrás) — a lezárás előtt kötelező a teljes *Lezárási kapu*. A három gépi úton olvasott tábla — **Fordított lefedettség**, **Spec-lefedettség** és a **`### Gépi futtatási tábla (run-tests.py)`** — felépítésükről, szerepükről és kapuikról lent, [A `plan.md` táblái](#a-planmd-táblái) szakaszban olvashatsz. Szintén kötelező a **`### Teszt-forgatókönyvek`** szekció: tesztesetenként egy `TS-NN` blokk `DoD-NN` hivatkozással, `Mit tesztelünk` / `Előfeltétel` / lépés-tábla / `Takarítás` sorokkal — a lépés-tábla minden sora **szó szerint futtatható hívást** és **konkrét, ellenőrizhető elvárt eredményt** hordoz, REST-lépéseknél pedig a blokk `.http` alakban is tartalmazza a hívást (a „sikeresen lefut" jellegű megfogalmazást a kapu kemény padlója kizárja). Ez az `as-manual-test-plan` `TG-NN` csoportjainak elsődleges forrása. A forgatókönyvek **tervezését** a forgatókönyv-tervezés receptje vezeti (`shared-hu/test-scenario-design.md`): dimenzió-leltár a darabszámhoz, megfigyelési négyes a tartalomhoz (megszámolt mellékhatás, közvetlenül kiolvasott állapot, negatív kontroll), megszámolhatóság, izoláció-igazolás, kalibrációs minta és lezárás előtti önteszt. Minden `[P-…]` bejegyzés visel **`Cél és indoklás`** sort (mi lesz igaz a változás után, milyen bajt szüntet meg, melyik `DoD-NN`-ből következik), a `Spec-lefedettség` tábla minden sora megnevez egy `TS-NN`-t (a spec teszteseteit konvertálni kell, nem szabad szövegként átmásolni), és minden `#### <tesztfájl path>` fejléc alatt ott a **teszt-artefaktum adatlap** (`Futtatás` · `Fixture-ök és tesztadat` · `Teszt-esetek`). Kötelező a **`**Cél-környezet:**`** mező és a futtatási tábla **`Környezet`** oszlopa: nem-lokális kategóriánál a cél-host a **parancsban** áll, az `Előfeltétel` ugyanoda hív elérhetőségi probe-bal, és `localhost` tilos. **Az architektúra a tervben:** a `Cél és megközelítés` alatt **mindig** ott a `### Architektúra a ciklusban` alszakasz (rétegenként, mit kap a ciklus, a fő hívási lánc, a feldolgozási modell következménye — előírás nélkül a kimondott „A projekt nem ír elő architektúrát; …” mondat az érintett modulokkal), és ha a `conventions.md` rétegtáblát ír elő, minden `[P-…]` bejegyzés `Réteg:` mezőt visel (a tábla rétegneve, több réteg vesszővel, nem-kód bejegyzésnél `—`). **A konfigurációs kulcs hatása:** a `Konfiguráció-életút` tábla két további oszlopa a `Hatás` (mit változtat a kulcs a viselkedésen — kapcsolónál mindkét értékre) és az `Igazoló teszt` (`TC-NN` / `TS-NN`, a kód-tervben még `→ 03b`); referencia-implementációnál (a spec `Referencia-implementáció` mezője) egy `Kulcs-paritás` tábla (referencia-kulcs · új kulcs vagy `nincs — <indok>` · hatás); a két új oszlop kitöltését és a kulcs-paritást a terv kapuja ellenőrzi. A `Kockázatok és döntési pontok` alatt a **döntés-tábla** (`### Döntések és egyszerűbb alternatívák`): minden új réteg, absztrakció, függőség vagy eltérő hívás mellett az elvetett, egyszerűbb alternatíva és az, miért nem elég (vagy egy `nincs ilyen döntés` sor; a tábla meglétét és azt, hogy minden új függőségnek van-e sora, a kapu ellenőrzi). |
| `plan-questions.md` | 03 | A tervezési szakasz nyitott kérdései. A plan csak akkor `Task írásra kész`, ha itt nincs `- [ ]` — és ha a teljes tervre külső review-t kértél, a review elfogadva. |
| `tasks.md` | 04 | Checkboxos task lista (`[RED]`/`[GREEN]`/`[CHECK]`/`[OPS]` jelölésekkel — marker minden taskon kötelező; a jelölők jelentése és példák: [A `tasks.md` jelölői — TDD](#a-tasksmd-jelölői--tdd)) + prerequisite dokumentumok. Osztott környezetet érintő destruktív `[OPS]` műveletnél kötelező a jóváhagyó és a rollback task. **Plan-kapcsolat:** minden task a plan stabil `[P-…]` szekció-azonosítójára hivatkozik (nem sorszámra), egy elsődleges forrásra, több task esetén részhatókör-jelöléssel; a csoport-fejlécek felsorolják a lefedett plan-ID-kat, a fájl végén pedig kötelező a `Plan-lefedettség` fordított tábla (plan-szekció → taskok) **és a `Teszt-lefedettség` tábla** (minden `TS-NN` forgatókönyv és minden gépi tábla-kategória → létrehozó task + futtató task, vagy indok). **Belépő kapu:** a fázis első lépése az `analyze-gate-check.py --plan-only` tényleges lefuttatása — a plan státusz-mezője önbevallás, bukó kapunál nincs tasks lista. A `[CHECK]` parancsa a plan teszt-adatlapjának egy fájlra szűkített parancsa, és két `[CHECK]` nem írhat `>`-tal ugyanabba a logfájlba. **Teszt-kapcsolat:** minden teszt-író és teszt-futtató task a sor végén `— test [TC-01]` / `— test [TS-03]` alakban hivatkozik a plan tesztesetére, és **minden futtatandó teszt külön checkbox** — egy `[CHECK]` pontosan egy azonosítót futtat, teszt-szűrős paranccsal. |
| `tasks-questions.md` | 04 | A tasks szakasz nyitott kérdései (főleg az 05 fix-mód használja). A `tasks.md` csak akkor `Implementálásra kész`, ha itt nincs `- [ ]`. |
| `cycle-design-input.md` | létrehozza: 01 (az előrevett ciklusnál az `as-add-cycle-before-current`, a feladattal és a `Felfüggesztett ciklus` mezővel — a ciklusvég ebből tudja, hova kell visszatérni) · **kitölti: a felhasználó** · fogyasztja: **02, 03** (quick-flow-ban az `as-quick-flow`) | Ciklus design input: a felhasználó saját szavaival írt, szabad formájú ciklus-specifikáció (elvárások, vázlat, példák). A 01 üres sablonként hozza létre a ciklus mappájában és felhívja rá a figyelmet; **kitöltése opcionális**. Ha van benne tartalom, az `as-write-spec` a **viselkedési** részét dolgozza fel (a `roadmap.md` bejegyzése mellett, elsődleges bemenetként), az `as-write-code-plan` pedig automatikusan beolvassa és a **technikai/eljárás-jellegű** részét emeli — önhordóan — a `plan.md`-be. Egyik fázis sem írja át a fájlt. |
| `cycle-sources.md` | írja: 01 (a ciklusnyitás, a `cycle_open_sources` pont előtt; a pont után kiegészíti), bővíti: 02 (a spechez megadott oldalakkal) · olvassa: a forrás-pontok példányai | A ciklus gépi olvasású forráslistája, csak ha a projektben a `cycle_open_sources` pontra példány van kötve, és a Felhasználó Jira-kulcsot vagy oldalt adott. Két tábla: *Jira-jegyek* (`\| kulcs \| típus \| cím \| szerep \|`; a szerep `fő` · `gyerek` · `hivatkozott` · `megadott` — egy kulcsnál egy `fő` sor, kulcslistánál az első `fő`, a többi `megadott`; a `gyerek` és a `hivatkozott` sorokat a pont után a `jira` példány eredménye adja) és *Megadott oldalak* (`\| URL \| cím \| mire való \| fázis \|`; a fázis `01` vagy `02`, a meglévő sor nem íródik át). A Jira-táblát a `jira` plugin `read` példánya, az oldal-táblát az `mcp` olvasó példányok olvassák. Az `01` záró commitjával kerül a gitbe. A quick-flow és az apró út nem írja. |
| `spec-input-from-prev.md` | írja: 01 · fogyasztja: **02** | Fázisok közötti átadás: a 01-ben elhangzott, de a roadmap-be nem illő viselkedési részletek. Csak ha van átadandó infó. |
| `plan-input-from-prev.md` | írja: 01, 02 · fogyasztja: **03** | A spec-ből kivett vagy a kutatás során felszínre került technikai/implementációs részletek. |
| `tasks-input-from-prev.md` | írja: 02, 03 · fogyasztja: **04** | Előkészítő lépések és sorrend-megkötések a task-bontáshoz. |
| `validate-input-from-prev.md` | írja: 03, 04 · fogyasztja: **07** | Futtatási előfeltételek és üzemeltetési tudnivalók a validáláshoz (pl. „a stack indítása előtt VPN kell"). |
| `implement-input-from-prev.md` | írja: a gyakorló 05 · fogyasztja: **06** | Csak gyakorló telepítésben, gyakorló elfogadásnál: az elemzés nyitva maradt `Must fix` tételei, a riport azonosítójával, a javítási javaslattal és a célfázissal. A `06` a kódon belül kezelhetőket kezeli, a többit a záró üzenetben megnevezi. |
| `spec-input-for-upcoming.md` | írja: a ciklus bármely fázisa (a `06` és a `07` is) · átveszi: a **következő** ciklus `01`-je vagy quick-flow-ja, felvett ciklusnál a `02`-je | A **következő ciklusnak** szóló, részletgazdag tétel (mezőlista, hibaesetek, példa kérés / válasz). A fájl végére fűzve, csak ha még nincs benne; a roadmapba egysoros mutató. Csak ha van tétele. |
| `spec-input-from-next.md` | írja: 03a, 03b · fogyasztja: **02** | Visszaküldés: egy későbbi tervezési fázis hiányt talált a spec-ben, és ide írta az okát (mi hiányzik, hivatkozások, mire vár). Csak tétellel jön létre; a spec fázis a nyitott tételre újranyit. |
| `plan-input-from-next.md` | írja: 03b (a kód-félnek), 04 · fogyasztja: **03a** vagy **03b**, a tétel célfázisa szerint | Visszaküldés a terv egyik felének, ugyanígy. |
| `spec-pr-result-<N>.md` / `plan-pr-result-<N>.md` | írja: `as-external-review-create` (a fejléc), `as-external-review-process` (a körök, az elfogadás, az elutasítás) · fogyasztja: a tárgy fázisa — **02** (spec), **03a** / **03b** (terv) — a tételek bedolgozásához | A kész spec-re vagy a teljes tervre kért **külső review** (PR / MR) eredményfájlja, a ciklus mappájában: a fejléc (állapot, PR, tárgy, célfázis, review-ág, az átnézésre küldött commit, előző PR), alatta körönként a megjegyzések kivonata és a `- [ ] Rnn` tételek. Csak kérésre jön létre; amíg a review él, a dokumentum státusza `PR feldolgozás alatt`, és a ciklus zárva — lásd lent, *Külső review a spec-re és a tervre*. |
| `analyze/analyze-report.md` | 05 | Kereszt-fázisos konzisztencia jelentés (`PASS` / `FAIL`), **iterációnként** egy fejezet a hurok-naplóban: melyik hat ellenőrzés futott (duplikáció, ambiguitás, alulspecifikáció, konvenció-ütközés, lefedettség, végrehajthatóság — a három szemantikai `as-analyzer`-elemzés, az `as-analyzer-exec` és a mechanikus kapu), a megállapítások táblája (azonosító · súlyosság · mi a baj · célfázis · kérte-e a felhasználó a javítást), a javítás és a végrehajthatósági ellenőrzések. A súlyosság három szint: `Must fix` (blokkol, a javítás kérdés nélkül indul), `Suggested` és `Nice to have` (ezekről a felhasználó dönt). A záró fejezet a jóváhagyott terv lefedettségét mutatja (a kapu generálja). Az iteráció = egy diagnózis + a felhasználó döntése + a javítás. **Az analízis minden fájlja a ciklus `analyze/` almappájában él.** |
| `analyze/iter-NN/analyze-task.md` | 05 | Az **iteráció munkalistája**: a `Must fix` tételek és azok, amelyek javítását a felhasználó kérte. A fixer-subagentek kizárólag ennek nyitott tételein dolgoznak, a hurok egy iteráción belül nem kérdez. Egyetlen írója az orchestrátor. Mellette az `iter-NN/gate-findings.md` a mechanikus kapu naplója. |
| `analyze/slices/` | 05 | A mechanikus kapu `--emit-slices` kimenete: a három szemantikai `as-analyzer`-elemzés bemenete, a tervezési dokumentumok szó szerinti kimetszéseként. `.gitignore`-ral rejti magát, nem kerül commitba — csak munkafájl, a felhasználónak nem kell olvasnia. A mappa fájljai és egy szelet felépítése: [Az elemzés szeletei](self-healing-loops.md#az-elemzés-szeletei-analyzeslices). |
| `imp-decision.md` | 06 | Implementációs döntési napló: nem egyértelmű megoldások és a 3-próba szabály utáni leállások. |
| `test-report/implement/` | 06 | **Hivatalos fázis-mappa.** Mindig tartalmazza a `check-log.md`-t; ha a `conventions.md` `**Riport-fázisok:**` mezője felsorolja az `implement`-et, akkor a 06 záró állapotának riportjait is — a fázisban lefutott kategóriák sorait (ugyanaz a tábla, ugyanaz a `report-gate-check.py` kapu, `--report-subdir test-report/implement`). Ha nem, a bizonyítékot a 07 első TELJES köre adja. Az `implement_check` pont plugin-válaszai kísérletenként: `plugins/implement_check/attempt-NN/<példány>/` (a `07` javítóinak önellenőrzéséé a kör `self-check/plugins/implement_check/…` almappájában, az apró úté a `test-runs/small-change/<UTC>/plugins/implement_check/…` alatt). |
| `test-report/implement/check-log.md` | 06 | A `[CHECK]` futások append-only naplója: idő, task, hányadik próba, mód (normál / validate-loop), a **ténylegesen kiadott parancs** és a darabszámok (`X passed / Y failed / Z skipped`) — a bukott próbák is. Enélkül az implementációs fázisból csak a `- [x]` pipa maradna, ami állítja a zöldet, de nem bizonyítja (a chat `/clear` után nincs). A sort a `check-log-append.py` írja: a `[CHECK]` parancsot szó szerint futtatja, a darabszámot a futás után azonnal kiolvassa (a kör-mappán kívüli eredményfájlból is), és jelzi, ha az eredményfájl régebbi a futásnál vagy a futtató szerint a teszt gyorsítótárból jött; task nélküli javításnál a `Task` cella `TFV` + a hibaleírás száma (`TFV02`). |
| `test-report/validate/failure-counter.json` | 07 · `as-validate-quick-flow` | A bukás-számláló gépi fájlja, a `failure-counter.py` írja (kézzel nem szerkesztjük): legfeljebb **három javítási kísérlet** egy közös számlálón, és a két javítás után is visszatérő tétel jelzése. A megszakadt futás folytatásakor innen számol tovább. A script a ciklus mappáját kapja, az útvonalat maga képzi. |
| `test-report/validate/round-NN/code-review.md` | 07 | Az `as-reviewer` ágens code review jelentése **körönként**, a kör mappájában (lásd fent): fejléc (a review állapota, a kör, mit nézett), egy kódmentes összefoglaló, és három szakasz — `Must fix` (`MF-NN`, blokkol), `Suggested` (`SG-NN`) és `Nice to have` (`NH-NN`) —, a tételek pipa és állapot nélkül: a tétel sorsát a riport megállapítás-táblájának `Állapot` oszlopa mutatja. Ha a tétel oka egy `DoD-NN` / spec-mondat szó szerinti követése, vagy a helyes javítás ütközne vele, a tétel végén `[spec-ütközés: DoD-NN]` jelölés áll — ebből drift lesz, nem kódjavítás a `DoD` ellenében. Az azonosító csak a tételsor elején áll azonosítóként (`- **MF-NN** — …`); a szabad szövegben a lezárt tételekre a kör számával hivatkozik, azonosító-tartomány nélkül — a gép a tételsorokat olvassa. |
| `test-report/pr-validate/` | 09b · a PR köre | A PR körének validálása: **ugyanaz a készlet, mint a `validate/`** (riport, számláló, `round-NN/` körönként, bukáskor `failed-validation-NN.md`), saját számozással — ugyanaz a skill fut (`as-validate`, quick-flow ciklusban `as-validate-quick-flow`), csak más mappába. Ha a helyi zöld teljes kör ugyanerre a kódra szól, a kör kihagyható: ilyenkor csak a `skipped.md` áll itt (melyik helyi kör, melyik commit, a fő branch SHA-ja), és a merge-kapu a `validate/` utolsó körének táblájából olvas. |
| `test-report/dev-test/` | `as-merge-deploy-test` | A PR nélküli ciklusvég dev-tesztje a deploy után (csak `ready` deploy és `Ciklusvégi dev-teszt: igen` mellett) — csak a telepített példány elleni teszt eredménye (a `dev-test` sor környezete nem lokális) (a deploy paraméterei: [conventions.md](conventions.md#deploy-a-teszt-környezetre-a-telepítés-egy-helyen)): `results.json`, a dev-tesztben lefutott kategóriák teszt-riportjai (a riport-kapu csak ezeket kéri), a `deploy.log` és a **`dev-test-report.md`** — a dev-teszt egyetlen, ember által olvasható riportja: egy fejléc (a jelenlegi eredmény: `PASS` · `FAIL` · `kihagyva`, a kísérletek száma, az utolsó frissítés) és kísérletenként egy `## Kísérlet N — <időpont> — <eredmény>` blokk (mit, hova, melyik címkével telepítettünk, a fő ág-ellenőrzés `OK:` sora, a health-check eredménye, a gépi **Dev-teszt** szakasz — kategóriánként a darabszám, a státusz, a bukott tételek, a kilépő kód, a `results.json` linkje —, a riport-kapu sora, bukásnál a **Visszaállítás** sora és egy mutató: a javító hurok `validation-report.md`-jére vagy a hibaleírásra). Egy új kísérlet (a zöld hurok utáni újra-deploy, a ciklusvég újrafuttatása) új blokkot nyit, a korábbi nem változik; a blokkot és a gépi részeket a `run-tests.py` írja. **Környezeti hiba után** a felhasználó okkal kihagyhatja a dev-tesztet: ilyenkor egy kísérlet-blokk a kihagyás sorával (az ok, a hibaleírás linkje), a fejléc `kihagyva — <ok>`, a hibaleírást a kihagyás zárja, a ciklus dev-teszt nélkül olvad be. A `validation-report.md` ebben a mappában csak a javító hurok riportja. Csak kitöltött `## Deploy a teszt-környezetre` szekció mellett készül. Bukáskor a bizonyíték itt marad, mellette a `diagnostics.log` (a `Hiba-diagnosztika` kimenete, a visszaállítás előtt), a `rollback.log` (a visszaállító parancs kimenete) és a `failed-validation-NN.md`. Zöld dev-teszt után a skill a projekt `.alespec-env/deploy.env` fájljába írja az utolsó sikeres deploy nyomát (`DEPLOY_LAST_SUCCESS=<dátum> <verzió>`), és a bizonyítékkal együtt commitolja; a fájl a ciklus mappáján kívül él, és ha még nincs benne a sor, a következő deploy a lánc első futása. **Bukáskor hurok-mappa is:** a javító hurok körei a `round-NN/` almappákba kerülnek, a riport a `validation-report.md`, a számláló a `failure-counter.json` — ugyanaz a készlet, mint a `validate/` mappában; a körök `round-NN/dev-deploy/` mappájában a hurok dev deployja (a léptetett verzióval), és minden ilyen telepítés új kísérlet-blokkot nyit a `dev-test-report.md`-ben, az eredményt a mappa gyökerébe is írva (a kör `dev-deploy.md`-je a blokkra mutat); a `diagnostics.log` a hurok előtt készül, a `rollback.log` csak a hurok megállásakor; a `failed-validation-NN.md` csak a hurok kimerülése, nem javítható eset vagy környezeti hiba után készül. |
| `test-report/merge-deploy-test/` · `test-report/create-pr/` · `test-report/merge/` | `as-merge-deploy-test` · `as-create-pr` · `as-merge` (a központi CI-ben a PR körének zárása) | A 09-es fázisok pontjainak plugin-válaszai: `plugins/<pont>/<példány>/` (a `before_deploy` és az `after_deploy` telepítésenként: `plugins/<pont>/attempt-NN/<példány>/`, ahol `NN` a dev-teszt riportjának kísérlet-száma; benne `input.json`, `result.json` és a plugin riportjai — például egy `webhook` példány `message.json`-ja, egy `jira` `read` példány `issue.json`-ja). Mindhárom mappa elrejti magát a git elől (saját `.gitignore`-ja `*`): a fázis a pont után már nem commitol, ezek a fejlesztő gépén maradnak. **A dev-teszt bizonyítéka a `dev-test/`-ben marad**; a `merge-deploy-test/` a fázis pluginjaié ([Pluginok](plugins.md#out-dir)). |
| `test-report/<mappa>/failed-validation-NN.md` | írja: a validáló skill · `as-merge-deploy-test` | Hibaleírás, ha a validálás vagy a dev-teszt **emberre vár** (kimerült a három javítási kísérlet, vagy a hiba nem javítható a hurokban): mi bukott, miért állt meg a hurok, mit próbált, melyik fázisban lehet a hiba (`Javasolt fázis`: kódhibánál — kódszintű döntésnél — `06`, a generált dokumentáció eltérésénél `08`, spec / `DoD` szintű döntésnél és a PR körében a drift-javaslat `drift-NN` — egy `[spec-ütközés]` jelölésű nyitott tétel mellett nem lehet `06`, a `validate-gate-check.py` őrzi —, quick-flow ciklusban a `tasks.md`; környezeti hibánál és a drift-korlátnál nincs fázis, ember dönt), és a kimásolható folytató parancs (a drift-korlátnál parancs helyett a nyitott spec-kérdés, döntésre). Tervezési fázist (`02`, `03a`, `03b`) a leírás nem címez. A jóváhagyott spec és terv hibája nem ide kerül: az mechanikus javítás vagy drift (lásd [Drift-fájlok és a `Módosítások` napló](#drift-fájlok-és-a-módosítások-napló)). Státusza `Nyitott` → `Bedolgozva` (a fogadó fázis írja) → `Lezárva` (a következő zöld futás után). A számozás **mappánként** folyamatos, sosem használjuk újra. A fogadó fázis újranyitja a saját dokumentumát, és belőle dolgozik; a validálás maga nem változtat a tervezési dokumentumok státuszán. **A kiváltó ok:** a fejléc `Kiváltó ok` mezője `ellenőrzött` (az `Ellenőrzés módja` egy, a bizonyíték-mappában lévő ellenőrzés kimenetét vagy egy `fájl:sor`-t nevez — telepítési bukásnál jellemzően a diagnosztika `deploy-snapshot.md`-je: a telepített példány környezeti változóinak és csatolt forrásainak nevei és kulcsai, értékek nélkül) vagy `feltevés` (akkor a „Hogyan folytasd” első lépése az ok ellenőrzése); előzmény mellett az „Az előzmény oka ennél a bukásnál” mondat (`ugyanaz` · `más ok` · `nem vizsgált`) — az ok nem öröklődik. A commit előtt a `failed-validation.py check` kapu. |
| `test-report/validate/validation-report.md` | 07 · `as-validate-quick-flow` | A validálás riportja a fejlesztő gépén: körönként egy fejezet (`## Kör N`) négy szakasszal — „Teszt lépések” (egy lépés = egy sor), „Megállapítások” (az `Állapot` oszloppal: `új` · `nyitva` · `lezárult` · `nem javítjuk`), „Javított tételek” (tételenként mi változott és melyik fájlban, a változott fájlok ellen ellenőrizve) és „A kör döntése” (javítás után a javítókkal és a két kapu ítéletével) —, mindegyik alatt egy magyarázó sorral, a végén összegzés — a `round-log.py` írja, a szabad szöveget a kör mappájának `close.json` / `fix-items.json` fájljából véve. Egy hibaleírás bedolgozása utáni újravalidálásnál a fejléc `Újravalidálás` sora és az első kör döntése megnevezi a bedolgozott hibaleírást. A fejezet elején áll, hogy a kör **teljes kör** (minden teszt, a teljes review, DoD-kapu) vagy **gyors kör** (a javítás utáni gyors ellenőrzés: gyors tesztek, a bukott elem, a javítás review-ja); `PASS` teljes körből adható, vagy — termék-változás nélküli ciklusban — segédkód-körből (csak a gyors tesztek). Egy megszakadt futás horgonya is. Régi ciklusban a riport a `test-report/` gyökerében áll. |
| `test-report/validate/round-NN/` | 07 · `as-validate-quick-flow` | Körönként külön mappa a kör **összes** artefaktumával: a teszt-riportok (a `conventions.md` `## Teszt-riportolás` táblája szerint — a körben lefutott kategóriák sorai), a `results.json`, a validálás pontjainak plugin-válaszai (`plugins/<pont>/<példány>/` — a `before_validate` az első, a `validate_scan` minden, az `after_validate` az utolsó körben: benne az `input.json`, a `result.json` és a plugin riportjai, például a Sonarnál a `plugins/validate_scan/01-sonar-local/sonar-report.md`; a takarítás válasza a `teardown/` almappában; a pont-futtató állapota a `plugins/<pont>/plugin-run.json`-ban; [Pluginok](plugins.md#out-dir)), a kör **review-ja** (`code-review.md`: `MF-NN` `Must fix` · `SG-NN` `Suggested` · `NH-NN` `Nice to have`; gyors körben az előző kör tételeinek állapota is), a tesztek átnézése (`test-review.md`, `TMF-NN` tételekkel — a zöld teljes kör végén, csak a teljes flow-ban; gyors körben vagy bukott lépést tartalmazó körben a `validate-gate-check.py` bukik), a review bemenete (`review-input/review.diff` — a ciklus diffje a keret fájljai nélkül, a `review-diff.py` írja; a mappa elrejti magát a git elől, **nem commitolódik**, a commitokból újra előállítható), a javítás utáni írás-hatókör kapu gépi kimenete (`scope-before.json`, `scope-after.json`), a kör-napló szabad szöveges bemenete (`close.json`: a megállapítások, a DoD-indoklás és a kör döntése; javítás után `fix-items.json`: a javítók `JAVÍTVA:` sorai szó szerint — az orchestrátor írja fájlba, a `round-log.py` a fájl útját kapja, nem parancssori argumentumot) és bukott kör után a **javítás munkalistája** (`validate-task.md`). A mappa száma = a `## Kör N` sorszáma; korábbi körök mappái sosem íródnak felül. |
| `test-report/validate/round-NN/dev-deploy/` | 07 · `as-validate-quick-flow` | A **validálás dev deployjának** bizonyítéka (csak telepítést érintő ciklus teljes körében, ha a terv kipróbálási döntése `igen`, és a projekt kéri — `Dev deploy a validálásban: yes`, `ready` deploy): `dev-deploy.md` (lépésenként a kilépési kód és a napló linkje), `deploy.log`, `health.log`, a dev-teszt `results.json`-ja és naplója, bukáskor `diagnostics.log`, a megálláskor `rollback.log`; a kör `results.json`-jában `dev-deploy` sor. A `run-tests.py --dev-deploy` írja. |
| `test-report/validate/round-NN/sandbox-log.md` · `round-NN/sandbox/` | 07 · `as-validate-quick-flow` | A **próba-telepítés** bizonyítéka (csak telepítést érintő ciklus teljes körében, ha a terv kipróbálási döntése `igen`, `ready` próba-telepítésnél — `sandbox` vagy `local-cluster` mód): alparancsonként (`down` · `up` · `smoke` · `diag` · `down`) a kilépési kód és a kimenet vége; a `sandbox/result/` a smoke eredménye (lehetőleg JUnit XML), bukáskor a `sandbox/diag/` a diagnosztika (a példány naplója, a cél-környezet eseményei, a generált készlet, a `deploy-snapshot.md`). A kör `results.json`-jában a `sandbox` sor (lefutott, bukott, környezeti hiba, vagy kimondott kimaradás okkal). |
| `…/round-NN/results.json` | 06 · 07 · `as-merge-deploy-test` | A kör gépi eredménye, a `run-tests.py` írja: `started_at` (a kör kezdete — ehhez méri a riport-kapu, hogy a riportok frissek-e), `cycle` (cikluson kívüli futásnál `null`), `table_source`, **`commit`** (a `HEAD` SHA a kör indításakor) és **`dirty`** (`true`, ha egy **követett** fájlon commitolatlan változás volt — az untracked fájlok, pl. a kör saját riportjai, nem számítanak), **`code_fingerprint`** (a ciklus kódjának ujjlenyomata a munkafa szerinti tartalomból: a követett és a nem gitignore-olt új fájlok, a `specs/`, a `docs-generated/`, a `test-runs/`, a `README*`, a `.gitignore` fájlok és a keret fájljai nélkül), **`code_tree`** (a munkafa ideiglenes git-fája — ebből nevezhetők meg az eltérő fájlok) és **`fingerprint_version`** (az ujjlenyomat képletének változata), utána kategóriánként a `results` (a kategória-tétel `formatum` mezője a futtatási tábla `Formátum` cellája, például `junit` — ebből látja egy eredmény-feltöltő plugin, mely riportot olvashat) és a `suggestions`. No-VCS projektben a kódállapot mezői `null`-ok. A PR nélküli ciklusvég és a PR-kör kihagyása ebből dönt: ha van ujjlenyomat, a `HEAD` kódjával veti össze — így a javító hurok commitolatlan javításain zöldült kör is érvényes, ha a commitolt kód ugyanaz. Ha a `code_tree` ebben a tárolóban megvan, a két oldal a fákból számolódik, a mai ignore-szabályokkal: a kör idején nem követett, a commitba nem került és ma ignorált út kimarad. Fa nélkül (egy másik gépen készült kör) a tárolt ujjlenyomat dönt; a `fingerprint_version` nélküli, régi képlettel készült kör eltérésénél a megállás ezt nevezi meg. Az `--append` eltérő `cycle`/`table_source`/`commit`/`dirty`/`code_fingerprint` esetén `exit 2`-vel megáll; az ujjlenyomatnál megnevezi az eltérő fájlokat, és a nem követett fájlt (tipikusan egy gitignore-olatlan build-kimenetet) a `.gitignore`-ba javasolja. |
| `ale-spec.version` | írja: `cycle-status.py --write` (a fázis-záró commitok előtt), a `08`, a quick-flow és az `as-validate-quick-flow` záró lépése (`alespec-version.py --stamp`) | Melyik ale-spec verzióval készült a ciklus: soronként `<fázis>: <az /as-version sora>`. Az első lezárt fázis írja az első sort; a későbbi fázis csak akkor fűz hozzá, ha a verzió (branch, commit, commitolatlan forrás, platform) eltér az utolsó sortól — így látszik, ha a ciklus közben újratelepítettétek a keretet, vagy egy fázis más platformon futott. Hiányzó `alespec-install.json` mellett a sor `ismeretlen verzió`, és a fázis nem áll meg. A fázis-záró commit része. |
| `version-bump.json` | `as-merge-deploy-test` / 09b / a központosított CI verzió-léptető lépése (No-VCS: a lezáró lépés) | A verzió-léptetés nyoma, a `version-bump.py` írja: `from` · `to` · `step` (`MAJOR`/`MINOR`/`PATCH`, vagy `NONE` a segédkód-ciklusban: nincs léptetés, a `from` = a `to`, a `changed` üres) · az ok · a kiinduló ág · a `changed` fájlok. Ebből dolgozik a `--restore` (pl. bukott validálás vagy dev-teszt után), és No-VCS projektben ez az őr a kettős léptetés ellen. Maga a verzió a projekt gyökerében álló **`VERSION`** fájlban él (egy sor semver), nem itt. |
| `bugfix-XX/bug-report.md` | írja: `as-report-bug` · fogyasztja: **02, 03a** (és az `as-synchronize`; a `Felfüggesztett ciklus` mezőt a ciklusvég záró üzenete — `09`, `09a`, `09b`) | Egy hibajegy: az ítélet (`valódi hiba` · `elvárt viselkedés` · `duplikátum`), a súlyosság, a gyanús kódút (`fájl:sor`), várt vs. tapasztalt viselkedés, repró, az észlelés kiadása, az érintett ciklus, a reprodukáló teszt (→ a javítás `[RED]`-je) és a **neve** (`Reprodukáló teszt neve`, ahogy a teszt-eredményben áll — ebből mutatja a ciklus összefoglalója, hogy a javítás igazolt-e), a hibaanyag fájlként. **Státusz** mezője `Rögzítve` → `Bedolgozva (cycle-NN, <fázis>)` — a bedolgozó fázis írja; „nem hiba” ítéletnél `Lezárva — nem hiba` (ezt a fázisok nem olvassák be); enélkül a `/clear` után nem eldönthető, hogy a hibajegy beépült-e. Külön hibajavító ciklusban `bugfix-01/`, a `Felfüggesztett ciklus` mezővel, ami megmondja, hova kell visszatérni. |
| `suspended.md` | írja: `as-report-bug`, `as-add-cycle-before-current` · törli: `as-synchronize` | A felfüggesztés jelölője: a ciklus le van parkolva, mert egy hibajavító vagy egy előrevett ciklus fut előbb — a nevét a `Hibajavító ciklus` / `Előrevett ciklus` mező adja, a `cycle-status` ⏸ sora is ezt mutatja, a szinkron pedig csak akkor törli a jelölőt, ha ez a ciklus a fő branch-en lezárt. Amíg áll, minden fázis-skill **megáll**: a belépő script (`main-ahead-check.py`) nézi meg, CI-ben és verziókezelés nélkül is, és a `cycle-status` kijelzi; commitolt, tehát túléli az ágváltást. |
| `specs/renumber-log.md` (a `specs/` alatt, nem a ciklus mappájában) | írja: `as-add-cycle-before-current` (`cycle-renumber.py`) · olvassa: a commit-keresők (`cycle_ids.py`), a `roadmap-merge.py`, a `cycle-open.py --list-open` | Az átszámozási napló: csak hozzáfűzött, minden érintett ágon ugyanaz. Soronként a futó ciklus elé szúrt ciklus, a küszöb (attól felfelé minden nem lezárt ciklus eggyel hátrébb) és az átnevezett mappák és ágak (régi → új). Ebből tudja a keret egy átszámozott ciklus régi számú commitjait, és ebből fésüli össze a roadmapot a szinkronban. |
| `manual-test-plan.md` | *(nem fázis — `/as-manual-test-plan`, az 05 után bármikor)* | Kézi tesztterv: `Környezet és indítás` (komponens, port, health endpoint, szó szerinti indító/leállító parancs), `Tesztadatok` (userek jelszóval, tokenek, seed, takarítás — a titok-szabállyal: valódi hitelesítő adat csak hivatkozásként), `Automata tesztek` (a plan gépi futtatási táblája + az eredmények helye), `TG-NN` **kézi tesztcsoportok** (mit tesztelünk · előfeltétel, amely megnevezi a szükséges környezet-sorokat és a konkrét tesztadatot · lépés-tábla konkrét elvárt eredménnyel — kézi lépés nem futtat automatikus tesztet · `curl` **és** `.http` blokk · takarítás · opcionálisan az automatikus tesztek, amelyek a HTTP-n nem látszó részt fedik), `Nem kézzel tesztelhető` (indoklás + mi fedi), `Lefedettség` (`DoD-NN → TG-NN`) és `Változásnapló`. **Kétmódú:** `Tervezett` (a tervből, valós kódon nem verifikált) vagy `As-built` (a kódhoz ellenőrizve — eltérésnél a kód nyer). Determinisztikus kapu: `manual-test-gate-check.py`. A `TG-NN` csoport fejléce megnevezi a lefedett `DoD-NN`-eket és azokat a `TS-NN` forgatókönyveket, amelyekből összeállt; a kapu után minden futáskor az `after_manual_test_plan` plugin-pont fut (például a `testmo` `cases` példánya: a csoportok kézi tesztesetként a Testmóban; mappa: `<c>/plugins/after_manual_test_plan/run-NN/`). **Nulla visszacsatolás:** a 07 és a 09 nem kapuz rá, eredményfájl nem készül. |
| `doc-sync-plan.md` | 08 | Az `as-doc-sync-planner` per-fájl pipálható terve a `docs-generated/` frissítéséhez (mit kell tenni / nincs teendő + drift-megállapítások). A végrehajtás **és** a megszakítás-utáni folytatás determinisztikus horgonya (a fő ágens pipálja). |
| `doc-sync-questions.md` | 08 | A doc-sync döntési pontjai és kapu-bukásai (`Knn`). A fő ágens kérdez egyenként; nyitott `[ ]` kérdésnél a fázis megáll. Sosem törlünk, csak `[x]`. |
| `plugins/<pont>/<példány>/` | 01–08 | A fázisok plugin-pontjainak válaszai (`input.json`, `result.json` és a plugin riportjai; a pont-futtató állapota a `plugins/<pont>/plugin-run.json`-ban), a fázis záró commitjával együtt kerülnek a gitbe. Ide ír minden `before_` és `after_` pont és a `doc_sync_scan`; a három review-pont (`spec_review`, `plan_code_review`, `plan_test_review`) futásonként és kísérletenként: `plugins/<pont>/run-NN/attempt-NN/<példány>/`; az öt forrás-pont (`cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `implement_sources`) kísérletenként: `plugins/<pont>/attempt-NN/<példány>/` — például `plugins/cycle_open_sources/attempt-01/<példány>/`, `plugins/implement_sources/attempt-01/<példány>/` (a riportjuk a roadmap ciklus-blokkjának, a spec / terv, illetve a kódolás forrása; az `implement_sources` nyoma a `test-report/implement/check-log.md` `## Források — kódolási szabályok` alszakasza). Kivétel: az `analyze_scan` az iteráció mappájában (`analyze/iter-NN/plugins/analyze_scan/<példány>/`), az `implement_check` a `test-report/implement/` alatt, a validálás pontjai a kör mappájában (`round-NN/plugins/<pont>/<példány>/`), a 09-es pontok a `test-report/<fázis>/` alatt (lásd fent). A pontok: [Pluginok — a pontok referenciája](plugins.md#point-reference). |

### Fázisok közötti átadás (`*-input-from-prev.md`)

**Milyen problémát old meg:** egy fázisban rendszeresen felszínre kerül olyan információ, ami **értékes, de nem oda tartozik** — túl technikai, túl részletes, vagy egyszerűen a következő fázis dolga. A skillek eddig ezt **törlésre** utasították: a `02-write-spec` szó szerint azt írja, hogy „ha egy mondat technológiát, fájlnevet, függvényt nevez meg → az plan-be való, töröld a spec-ből". Vagyis az infó a kukába ment, nem a következő fázisba — a `03` pedig újra felderítette (vagy nem). Ezek a fájlok adnak neki **célt a kuka helyett**.

| Fájl | Ki írhat bele | Ki fogyasztja |
|---|---|---|
| `spec-input-from-prev.md` | 01-add-cycles | **02**-write-spec |
| `plan-input-from-prev.md` | 01, 02 | **03**-write-plan |
| `tasks-input-from-prev.md` | 02, 03 | **04**-write-tasks |
| `validate-input-from-prev.md` | 03, 04 | **07**-validate |
| `implement-input-from-prev.md` — csak gyakorló telepítésben | a gyakorló **05**-analyze (gyakorló elfogadásnál) | **06**-implement |
| `spec-input-for-upcoming.md` | a ciklus bármely fázisa (a `06` és a `07` is), csak a fájl végére fűzve — a **következő ciklusnak** szóló, részletgazdag tétel | átveszi: a következő ciklus `01`-je (lánc: az előző ciklus fájlja; gyűjtés: minden más ciklusmappa nyitott tétele) vagy quick-flow-ja (rákérdez: megvalósítja, vagy továbbmásolja); ha a következő ciklus már fel volt véve, annak `02`-je közvetlenül a forrásból, a roadmap-mutatót követve · fogyasztja: a célciklus `02`-je |

Mind a ciklus mappájában (`specs/cycle-NN-<name>/`). **Egy fázis több fájlba is írhat** ugyanabban a futásban, ha az infót szét kell szórni (pl. a 02-ben felmerülő technikai részlet a `plan-input`-ba, a belőle következő tesztelési előfeltétel a `validate-input`-ba). A **06-implement** szándékosan nem kap sajátot: az eleve beolvassa a `plan.md`-t és a `tasks.md`-t, tehát az implementációs részlet oda tartozik.

**A legnagyobb „táplálója" a 02 koordináta-kiszűrése.** A spec-be leggyakrabban **környezeti koordináták és eljárás-leírások** szivárognak be (remote hostok, `localhost` portok, image-nevek, deploy-parancsok, teljes deployment-runbookok a `Teszt specifikáció` szekcióban), mert hasznos infónak tűnnek. A `02-write-spec` ezért egy **kötelező kiszűrő rutint** futtat — új spec írásakor **és** meglévő spec újrafutásakor is —, ami ezeket felismeri és **áthelyezi** (nem törli) a `plan-input-from-prev.md`-be, a spec-ben pedig szimbolikus hivatkozást hagy (`{PUBLIC_BASE_URL}`). Az elhatárolás egyetlen szabályban: **az endpoint-útvonal szerződés (spec), a host / base URL / port / namespace / image / parancs koordináta (plan)**. A `03a-write-code-plan` ennek a tükrét futtatja: ha a spec túl technikai maradt, az adatot **átemeli a planbe** és jelzi a felhasználónak (a `spec.md`-t nem írja át) — mert a `plan.md`-nek **önhordónak** kell lennie: az `as-test-runner` kizárólag azt olvassa, tehát ami nem ott van, az soha nem fut le.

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

**A roadmap-bejegyzés és a `spec-input-from-prev.md` határa.** A roadmap-bejegyzés **összefoglaló**: a viselkedés egy bekezdésben, az érintett komponensek, az előfeltétel, a teszt-kritérium. Az `01` interjújának részletei — konkrét hibaeset, mezőlista, példa kérés/válasz, üzleti szabály, a felhasználó szó szerinti megkötése — a `spec-input-from-prev.md`-be kerülnek, nem a roadmapba (kivétel a teljes roadmap-tervezés: egy későbbi ciklusnak szóló részlet a célciklus bejegyzésének `Input from prev cycle` alszakaszába kerül — más ciklus mappáját az `01` nem hozza létre); a fájl, mint a többi átadó fájl, csak akkor jön létre, ha van tétele. **Egy tétel egy helyen:** ami egy korábbi ciklusból jön, annak a roadmap-bejegyzés `Input from prev cycle` alszakasza az egyetlen helye — az `01` nem másolja át az átadó fájlokba. A `02` a feldolgozáskor dönt: a viselkedés a `spec.md`-be kerül; a technikai részletet a `plan-input-from-prev.md`-be adja tovább, és a roadmap-tételt `[x] → továbbadva: plan-input-from-prev.md` jelöléssel zárja.

**A `02` bemenetei — melyik fájl mire való:**

| Bemenet | Mi kerül bele | Ki írja |
|---|---|---|
| a roadmap ciklus-bejegyzése | összefoglaló: a viselkedés egy bekezdésben, érintett komponensek, előfeltétel, teszt-kritérium | `01` |
| a bejegyzés `Input from prev cycle` alszakasza | egy **korábbi ciklus** bármely fázisában felmerült, ennek a ciklusnak szóló tétel (egyetlen helye ez) | bármely fázis, csak hozzáfűzéssel; a még fel nem vett ciklusnak szólót az `01` osztja be |
| `cycle-design-input.md` | a felhasználó saját, szabad szövegű ciklus-leírása (elvárások, vázlat, példák) | a felhasználó (vagy az `01` egy brainstormból desztillálva, a brainstorm sikermérőivel — *Miből látszik a siker*); fázis nem írja |
| `spec-input-from-prev.md` | az `01` interjújának részletei, amelyek a roadmap összefoglalójába nem valók | `01`, csak ha van tétele |

A mechanizmus közös leírása egyetlen helyen él — `prompts/shared-hu/input-from-prev.md` —, amelyet a telepítő **build-time inline** beágyaz a hivatkozó skillek (`01`, `04`, `07`) telepített változatába, a `02`, `03a`, `03b`-be pedig igény szerint betöltött blokként (a skill akkor olvassa be az `alespec-blocks/` fájlját, ha egy átadó fájlt olvas vagy ír); a skill csak a saját, fázis-specifikus részét írja a marker körül (mit olvas be, mely fájlokba írhat).

### Visszaküldés (`*-input-from-next.md`)

**Milyen problémát old meg:** egy későbbi tervezési fázis gyakran ott derít ki egy hiányt, ahol már nem az ő dolga pótolni — a teszt-terv a spec-ből hiányzó tesztesetet, a feladatlista a tervből hiányzó koordinátát. Eddig a fázis csak annyit mondott, hogy futtasd újra a korábbi skillt; hogy miért, azt a korábbi fázis sehonnan nem tudta meg. Ezek a fájlok rögzítik az okot.

| Fájl | Ki írja | Ki fogyasztja |
|---|---|---|
| `spec-input-from-next.md` | `03a`, `03b` | **02** |
| `plan-input-from-next.md` | `03b` (a kód-félnek), `04` (bármelyik félnek) | **03a** vagy **03b**, a tétel `célfázis` mezője szerint |

**A menet:**

1. A küldő előbb végigmegy a teljes bemenetén, és minden hiányt **egy** `input-from-next.py add` hívásban ad át (egy köteg): a script a célfájl végére írja a tételeket — forrás, célfázis, mi hiányzik (egymás alatti listában), hivatkozások (`DoD-NN`, `TS-NN`, `[P-…]`, a kapu kimenete), mire vár —, mindegyiket egy gépi sorral (`<!-- nx: <küldő>→<cél> batch=<n> -->`). A korlátot a script ezekből a sorokból számolja: küldő → célfázis páronként legfeljebb két köteg (az első, és a célfázis javítása utáni egy újabb), új köteg csak az előző lezárása után; e fölött a script megtagadja (`exit 1`), és kiírja a kiutat: a fázis feltevéssel dönt (lezárt kérdés a saját `*-questions.md`-jében), vagy egy kérdést tesz fel a felhasználónak ajánlással. Gyakorló telepítésben nincs visszaküldés.
2. Megmondja, melyik fájlba és melyik azonosítóval írta, a célfázis bemásolható parancsát adja, és megáll. A saját félkész dokumentumát nem commitolja — ne commitold és ne dobd el te sem: a célfázis fázis-záró commitja viszi (a fázis eleji munkafa-ellenőrzés ilyenkor nem commitol).
3. A célfázis a nyitott tételt nyitott bemenetnek látja: újranyitja a dokumentumát, bedolgozza a hiányt, a tételt a lezárás előtt az `input-from-next.py close` hívással `[x]`-re zárja (`→ beépítve: …`, vagy indokkal és jóváhagyással `→ elvetve: …`), és a záró üzenete a küldő parancsát adja.
4. Amíg a tétel nyitott, a terv kapuja megáll rajta ([Minőségi kapuk](quality-gates.md)), és az `/as-cycle-status` is kiírja, a parancsával. A gépi sor nélküli (kézzel írt) tétel is megállítja a kaput.

**A kis rés nem visszaküldés.** Ha a `03b` a terv kód-felében vagy a spec-ben kis rést talál (egy táblasor, egy koordináta, egy jelölés, egy DoD- vagy teszteset-mondat pontosítása, termelő kód nélkül), nem küldi vissza: megmutatja a konkrét változást (mostani → új, egy mondat indokkal), és egy jóváhagyásra maga írja be. A nyoma lezárt kérdés a `plan-questions.md`-ben, spec-javításnál a `spec-questions.md`-ben („helyben javítva a `03b`-ben”); utána a kód-terv kapuja újrafut, spec-javításnál a `02` két gépi ellenőrzése is, és a spec `Kapu:` sora friss bélyeget kap — enélkül a `03b` fázis-záró commitja megáll. Visszaküldés csak érdemi változásnál jár (új termelő `[P-…]`, architektúra, új vagy elhagyott követelmény), vagy ha a felhasználó így választja.

**A két csatorna határa:** az `*-input-from-prev.md` előre visz („tudom, de nem ide tartozik”), az `*-input-from-next.md` vissza („hiányzik, és nem az én dolgom pótolni”). A visszaküldés csak a tervezési szakaszban él, az elemzés (`05`) lezárásáig; utána a jóváhagyott dokumentum változása drift.

```md
# Cycle 01: <cím> — visszaküldött tételek

- [ ] N01 — forrás: 03b (teszt-terv), 2026-10-13 · célfázis: 02
  - **Mi hiányzik:**
    - a `DoD-07`-hez nincs teszteset a spec-ben;
    - a `TS-12` elvárt eredménye nem eldönthető („sikeresen lefut”).
  - **Hivatkozások:** `DoD-07`, `TS-12`
  - **Mire vár a küldő:** a két teszteset a spec teszt-specifikációjában, konkrét elvárt értékkel.
```

### Külső review a spec-re és a tervre (`<spec|plan>-pr-result-<N>.md`)

**Milyen problémát old meg:** a spec és a terv a ciklus legfontosabb döntéseit hordozza, és ezeket a csapat gyakran a lezárás **előtt** akarja átnézni — nem a ciklusvégi kód-PR-en, amikor már minden épült rájuk. A keret ezért kérésre, a tervezés közben is ad egy emberi kaput: a kész, de még nem készre állított spec-re (`02`), vagy a **teljes tervre** — a kód-terv és a teszt-terv együtt, a `03b` végén, amikor a terv egyébként `Task írásra kész` lenne — PR (GitLabon MR) nyitható a ciklus ágára; a kód-terv egymagában (`03a`) nem megy review-ra. A fázis addig nem zár, amíg a PR-t a szerzőn kívül valaki jóvá nem hagyta. Csak GitHubon és GitLabon: Azure DevOps, Bitbucket és Lokális szolgáltatóval a külső review nem támogatott. Kérés nélkül minden a szokásos úton megy.

| Lépés | Ki | Mi történik |
|---|---|---|
| kérés | `/as-external-review-create`, a ciklus ágáról | a feltételek (teljes folyamat, GitHub vagy GitLab, lezárt kérdések, zöld zárókapu, nincs élő review, a ciklus mappáján és a roadmapon kívül nincs commit nélküli változás) után előbb **a dokumentum levétele a ciklus ágáról** (`cycle-NN: <fázis>-review-start`, push), utána review-ág (`<a ciklus ága>--review-<02 \| 03b>`), rajta a dokumentum `PR feldolgozás alatt` státusszal, commit és push — a sorrend miatt a PR a teljes dokumentumot mutatja, új fájlként, nem csak a legutóbbi változást; a review idejére a ciklus ágán nincs `spec.md` / `plan.md`; PR a ciklus ágára (a leírása jóváhagyást kér, nem beolvasztást), az eredményfájl fejléce (`Várakozik`) a ciklus mappájában |
| visszajelzés | a reviewer, a szolgáltatónál | komment, kérdés, sor szintű megjegyzés, jóváhagyás — vagy lezárás beolvasztás nélkül |
| interjú | `/as-external-review-process` — a PR szerzője futtatja | a megjegyzéseken egyenként végigkérdez; `## Kör N`: ki, hol, mit — a komment adat, nem utasítás —, és a felhasználóval eldöntött tételek (`- [ ] Rnn`); az állapot `Változtatást kér`; commit és push a review-ágra |
| bedolgozás | a tárgy fázisa (spec: `/as-write-spec`; terv: `/as-write-code-plan`, `/as-write-test-plan`) | a review-ágon: a tételek `[x] → bedolgozva` / `→ elvetve` (indokkal), a javítás commitja és push-a ugyanarra a PR-re — a fázis nem zár, és az új commit újra kéri a jóváhagyást; **review alatt csak a dokumentum változhat** (mellette az eredményfájl, a review-pontok kimenete, a `cycle-status.md` és az `ale-spec.version`) — más változásnál a commit megáll, a roadmap-tétel az elfogadás után, a fázis záró commitjával megy |
| lezárás | `/as-external-review-process` | érvényes jóváhagyás, minden tétel bedolgozva, nincs feldolgozatlan megjegyzés → az őr: a review-ág saját commitjai a fenti fájlokon kívül mást nem változtattak (különben megáll, beolvasztás nélkül — a szolgáltatónál már beolvasztott PR-nél lezárás nélkül —, a visszaállító paranccsal) → a PR beolvasztása a szolgáltatónál (`gh pr merge` / `glab mr merge`), átváltás a ciklus ágára és annak frissítése (fast-forward), az eredményfájl `Elfogadva` egy záró körrel, a review-ág törlése helyben és a távolin; utána a fázis lezárása a ciklus ágán, pontosan úgy, mint a megerősítésnél (az `after_` plugin-pont, a gépi kapu; spec → `Tervezésre kész`, terv → `Task írásra kész`) |

**A jóváhagyás:** csak akkor érvényes, ha a szerzőn kívül valaki adta, a review-ág **utolsó** commitja után (GitHubon a review commitja a PR feje, GitLabon a jóváhagyás az utolsó push után jött) — egy bedolgozott javítás után újra kell jóváhagyni. Ha a szerző maga olvasztotta be a PR-t más jóváhagyása nélkül (ágvédelem nélkül lehetséges), a process egyszer rákérdez a felülbírálásra: kifejezett igenre az eredményfájlba `Elfogadva — felülbírálva: <ki>, <miért>` kerül, és a fázis zárhat; különben a kiút egy új review-kör.

**Az elutasítás:** a beolvasztás nélkül lezárt PR. A process a lezárás okát is végigkérdezi, utána a ciklus ágára hozza a piszkozatot és az eredményfájlt (`Elutasítva`), a dokumentum `Piszkozat` lesz, a review-ág törlődik (commit: `cycle-NN: <fázis>-review-rejected (PR #N)`) — a dokumentum így újra a ciklus ágán van; egy új kérés megint leveszi, a következő PR is egészben mutatja. A tételeket a fázis a ciklus ágán dolgozza be, utána a szokásos záró kérdése jön: kész, vagy új külső review.

**A zár és az őrök:** amíg a review él (az eredményfájl `Várakozik` vagy `Változtatást kér`, van review-ág, vagy a dokumentum `PR feldolgozás alatt`), a ciklus zárva: minden parancs belépője (`main-ahead-check.py`) megáll, és a PR mellett egy `/clear` után az `/as-external-review-process pr: <N>` parancsot adja. Átmegy a process, a create, a tárgy saját fázisa (a bedolgozáshoz), a cikluson kívüli parancsok (`help`, `cycle-status`, `brainstorm`, `project-setup`, `small-change`, `export-doc`, `run-tests`) és az `/as-add-cycles`: a ciklus elvetése a review-kör mellett az egyetlen kiút, és a nyitott PR-t is lezárja (`gh pr close` / `glab mr close`); az `/as-report-bug` és az `/as-add-cycle-before-current` is megáll. Eredményfájl nélkül is zár a **félbemaradt kérés** (a dokumentum már lekerült a ciklus ágáról, de a review-ág vagy a PR nem készült el): minden parancs megáll, a tárgy fázisa is, és az `/as-external-review-create` újrahívását adja — az onnan folytatja. A `02` / `03b` záró commitját a `phase-commit.py` megtagadja, amíg a review nincs elfogadva, a `HEAD` nem a ciklus ága, a beolvasztó commit nincs a ciklus ágán, vagy nyitott tétel áll ([Minőségi kapuk](quality-gates.md)).

```md
# PR review eredménye — PR #12 (spec)

**Státusz:** Változtatást kér
**PR:** https://github.com/acme/shop/pull/12 (#12)
**Tárgy:** spec
**Célfázis:** 02
**Review-ág:** `feature/cycle-03-login--review-02`
**Átnézésre küldött commit:** `4f2a9c1`
**Előző PR:** —

## Kör 1 — 2026-11-25

**A PR állapota:** nyitott
**Feldolgozott visszajelzés:** `PRR_kwDO1`, `2051`

### Kivonat

- kiss-anna — `specs/cycle-03-login/spec.md:42` — a `DoD-04` nem mondja meg, hány sikertelen próba után zár a fiók → R01
- nagy-bela — általános — a jelszó-visszaállítás nem ennek a ciklusnak a része → nem módosítunk: a 05-ös ciklus hatóköre

### Tételek

- [ ] R01 — a `DoD-04`-be a zárolás küszöbe (5 sikertelen próba) (← kiss-anna)
```

### A `plan.md` táblái

**A `TLS-kapcsolatok` tábla és a `HTTP-kivételek` lista.** A `Környezeti koordináták` alatt, ha a projekt `HTTPS mindenhol: igen` (vagy a terv bármely címe `https://`): kapcsolatonként egy sor, **a mockok és a segédkomponensek is** — `ID` (`TLS-NN`) · `Irány` (be / ki) · `Cél (host:port)` · `CA-forrás` · `Tanúsítvány-ellenőrzés` (be / ki + a kapcsoló kulcsa és alapértéke) · `Hostnév-ellenőrzés` · `mTLS` (nincs / a kliens-tanúsítvány forrása) · `Telepítéskori forrás` (Secret / ConfigMap / fájl — a konfiguráció-életút táblájával összevetve) · `Helyben` (`local-tls.py` / a projekt eszköze). A nem releváns cella üres vagy `—` lehet. A teszt-terv minden sorhoz pozitív és negatív `TS-NN`-t tervezhet (`**TLS:** TLS-NN pozitív|negatív`) — a kapu ezt javasolja, nem kötelező. Amit nem a projekt készít (a platform saját komponense), az is sor marad, a `Helyben` cellája pedig `— (nem tesztelhető: <ok>)`: ilyen sorhoz a terv nem kér és nem javasol tesztpárt, és a „minden `https://` cím a táblában” szabálynak a sor elég; ok nélkül a jelölés `Must fix`. Ha a `Helyben` cella üres, vagy `—` jelölés nélkül, a kód-terv kapuja javaslatot ad, így a kérdés már a `03a`-ban előjön. A `HTTP-kivételek` lista (`- <host:port vagy komponens> — <indok>`) a HTTPS-t nem tudó komponenseké. A teszt-félnek saját listája van: a `HTTP-kivételek (teszt)` alszakasz az `E2E infrastruktúra` alatt, ugyanilyen sorokkal — a teszt-terv fázisa írja, ha egy helyi mock vagy segédszerver TLS nélkül fut (jellemzően egy átemelt teszt-recept címe); a kód-terv listájához a teszt-terv nem nyúl. Minden más `http://` cím `Must fix` — a teszt-részben álló a teszt-tervnek, a többi a kód-tervnek szól. A `Források — …` alszakaszok linkjei és a `- <példány>: <cím> — <URL>` hivatkozás-sorok nem célok: `HTTPS mindenhol: nem` mellett csak egy valódi szolgáltatás-cím teszi kötelezővé a táblát.

A `plan.md` három táblát **gépi úton olvasnak** a kapuk és a futtató script. Ezért kötött az oszlopaik sorrendje és tartalma: egy átfogalmazott fejléc vagy egy szabad szöveges cella nem „csak stílus", hanem a kapu vagy a futtató hibaüzenete. A három tábla két kérdésre és egy végrehajtási feladatra felel:

- **Megterveztünk-e mindent, amit a spec kért?** (spec → terv) — a **[Spec-lefedettség](#spec-lefedettség)** és, a képességek szintjén, a Fordított lefedettség táblát visszafelé olvasva.
- **Van-e a tervben olyan, amit senki nem kért?** (terv → spec) — a **[Fordított lefedettség](#fordított-lefedettség--a-scope-kapu)**. Ez a hatókör-túllépés és a kéretlen aranyozás elleni védelem: ami nem vezethető vissza a specre, annak teszt és elfogadási feltétel nélkül jutna fejlesztésre.
- **Mit futtasson a script, és mikor?** — a **[Gépi futtatási tábla](#gépi-futtatási-tábla)**.

| Tábla | Ki írja | Mire való | Ki olvassa |
|---|---|---|---|
| Fordított lefedettség | `03a` | terv → spec: minden tervezett képességnek van spec-forrása | `analyze-gate-check.py` a `03a` lezárásakor és az `05`-ben |
| Spec-lefedettség | `03b` | spec → terv: a spec minden tesztesete és `DoD-NN`-je legalább egy plan-tesztesetre képződik | `analyze-gate-check.py` a `03b` lezárásakor és az `05`-ben |
| Gépi futtatási tábla | `03b` | a `run-tests.py` receptje: melyik kategória milyen paranccsal, hol és melyik fázisban fut | `run-tests.py`; `analyze-gate-check.py`; a `07` validálási kapuja (`validate-gate-check.py`) |

A normál irányt (spec → terv) a keret **két helyen** méri: a képességek szintjén a Fordított lefedettség táblát olvassa visszafelé (minden `DoD-NN`-re vezet-e vissza egy `[P-…]` szekció), a tesztek szintjén a Spec-lefedettségből. Együtt adják a `DoD-NN → [P-…] → task` láncot.

A példák egy képzeletbeli ciklusból valók: egy fordított proxy kap útvonal-szintű jogosultság-ellenőrzést (a `<host>` és a nevek helyőrzők).

#### Fordított lefedettség — a scope-kapu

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

**Mit mér a kapu.** Négy dolgot: a sor első cellája viseli-e a `[P-…]` azonosítót; minden sor második cellája spec-forrást (vagy a fenti támogató jelölést) nevez-e meg — üres cella, `—` vagy szabad szöveg nem forrás; a Tervezett módosítások minden `[P-…]` szekciója szerepel-e a táblában; és a táblát visszafelé olvasva minden `DoD-NN`-re vezet-e vissza egy `[P-…]` szekció. A `03a` lezárásakor (`--plan-code-only`) és az `05`-ben egyaránt FAIL, ha bármelyik sérül (a kimenetben látott azonosítókat a [Hibaelhárítás](troubleshooting.md) magyarázza).

#### Spec-lefedettség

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

**Mit mér a kapu.** Hogy a spec minden esete és `DoD-NN` pontja megjelenik-e a táblában, és hogy minden sor megnevez-e legalább egy `TS-NN`-t.

#### Gépi futtatási tábla

**Az `Előkészítés` oszlop (a gépi tábla és a `conventions.md` projekt-táblája, a tábla végén, a fejlécből felismerve).** Előkészít: stack-indítás, csomag-építés — a nehéz kategóriáknál egyetlen futtatható szkript; az `Előfeltétel` innentől csak ellenőriz (elérhetőségi próba). Az előkészítés vagy az előfeltétel bukása környezeti hiba (`ENV`, `exit 4`), nem tesztbukás; a `Takarítás` ilyenkor is lefut. A régi, oszlop nélküli tábla érvényes marad a régi jelentéssel (a lint javasolja az áthelyezést); a lint azt is nézi, hogy a hivatkozott szkript létezik-e és futtatható-e (a tervezés kapuja a még nem létező szkriptet elfogadja, ha a terv vagy egy task létrehozza; a `run-tests.py --lint` futtatás előtt nem), és a `package-smoke` sor előkészítését is. A `06` a fázis végén egyszer lefuttatja azokat a sorokat, amelyeket a fázisban írt vagy módosított.

**A `Munkakönyvtár` oszlop (a gépi tábla és a `conventions.md` projekt-táblája, a tábla végén, a fejlécből felismerve).** A sor parancsai ebből a mappából futnak, a repó gyökeréhez képest; üres vagy `—` = a gyökér (a régi, oszlop nélküli tábla így változatlanul fut). Az `Eredményfájl` útja a munkakönyvtárhoz képest értendő, a `{round}` abszolút útra oldódik. A `run-tests.py --lint` a nem létező mappát jelzi. A buildet építő ciklus (`**A ciklus a buildet építi:** igen` a terv fejlécében) a `planned — …` sor **valódi** parancsát írja a táblába; `planned` sor a terv gépi táblájában nem állhat.

**Szerep.** A `run-tests.py` receptje. Ha megvan, a `07` a teszteket **szkripttel** futtatja, és a nyers teszt-log nem kerül LLM-kontextusba; ha hiányzik, a `07` a drágább `as-test-runner` subagentre esik vissza, és a `03b`-nek jelez a hiányról. A tábla nem új információ: ugyanazok a parancsok, mint a forgatókönyvekben, gépi alakban.

**Oszlopok** (a sorrend kötött; az utolsó kettő opcionális, de új tervben mindkettő kitöltendő):

| # | Oszlop | Jelentés | Csapda |
|---|---|---|---|
| 1 | `Kategória` | a `conventions.md` `Teszt-futtatás` szekciójának kategória-szótárából való név | új nevet nem találunk ki: két néven gyűlne az eredmény ugyanarról |
| 2 | `Típus` | `gyors` (unit, integrációs, típus-ellenőrzés) vagy `nehéz` (E2E, regresszió) | a gyors kör csak a `gyors` sorokat futtatja, a `nehéz` csak teljes körben fut |
| 3 | `Előfeltétel` | a futás előtti parancs(ok) | `;`-vel több parancs is felsorolható, **mindegyik külön shellben fut** (az idézőjelen belüli `;` nem vág); nem-lokális környezetnél ide kerül az elérhetőségi probe. **Csak parancs** állhat benne — a magyarázat a táblán kívülre, a parancsban álló pipe `\|` alakban; a `run-tests.py --lint` és a terv kapuja a tábla **minden** sorát ellenőrzi, a `Fázis` szűrése nélkül. A `${VAR}` hivatkozások a környezetből és a `.alespec-secrets/` mappából oldódnak fel; ami sehol nincs, az a validálás belépőjénél, a kör előtt állít meg |
| 4 | `Parancs` | a teszt szó szerinti parancsa, lehetőleg gépi riporterrel (`--reporter=junit`, `--junitxml=…`) | a darabszám és a bukott tesztnevek így pontosak, nem becsültek |
| 5 | `Eredményfájl` | a repó gyökeréhez képest relatív útvonal; lehet minta is (`target/surefire-reports/TEST-*.xml`) | a script a kör-mappába másolja bizonyítéknak — mintánál minden friss találatot a saját nevén a kategória almappájába (`<kör>/<kategória>/`, így két azonos mintájú kategória nem olvassa egymás fájljait), a darabszámokat összeadva |
| 6 | `Formátum` | `junit` (ajánlott) vagy `text` | a `text` a kimenetből regexszel számol: gyengébb bizonyíték; a `unittest -v`/`pytest -v` tesztenkénti sorait névvel is rögzíti (a DoD tesztnév-bizonyítéka ebből is igazolható) |
| 7 | `Takarítás` | a futás utáni parancs(ok) | **bukáskor is lefut**; `;`-vel több is megadható |
| 8 | `Környezet` | `lokális` vagy `remote` | lásd lent |
| 9 | `Fázis` | melyik fázis futtatja | lásd lent |

**Helyőrzők.** Kettő van, két különböző bázissal: a `{round}` a repó gyökeréhez képest relatív teljes kör-mappa (`specs/cycle-NN-<cycle-name>/test-report/validate/round-02`), a `{phase}` a `test-report/`-hoz képest relatív fázis-mappa (`validate/round-02`). A `{round}` elé **ne írj `test-report/`-ot**: a dupla előtag rekurzív riport-fát építene, ezért a `run-tests.py` `exit 3`-mal, futtatás nélkül megáll.

**`Környezet`.** `remote` minden futás, amely akár egyetlen, nem a saját gépen futó komponenst hív (a saját gépen futó konténer még `lokális`). Nem-lokális sorban a `Parancs` literálisan tartalmazza a cél-hostot — a célpont nem rejtőzhet konfigfájlban —, az `Előfeltétel` pedig egy elérhetőségi probe-ot ugyanarra a hostra, így egy le sem futó deploy nem pipálódhat zöldre. `localhost` vagy `127.0.0.1` nem-lokális sorban `exit 4`: a zöld eredmény nem a telepített komponensről szólna.

**`Fázis`.** Vesszős felsorolás, **minden sorban kitöltve**:

| Érték | Ki futtatja | Mikor jelöld |
|---|---|---|
| `implement` | a `06` fejlesztői hurka (`--phase implement`) | olcsó, gyors ellenőrzés a fejlesztés közben, amit a validálásban egy bővebb kategória úgyis lefed |
| `validate` | a `07` validálása, és a PR körében ugyanezek a sorok | minden, ami a ciklus zöldségét bizonyítja; drága vagy telepített környezetet igénylő kategória. Ide tartozik a **`package-smoke`** is (lokális): elindítja a megépített csomagot (konténer-image, futtatható archívum, bináris) a telepítési sablon konfigurációjával — a változónevek a sablonból, a titkok értéke a `.alespec-secrets/`-ből vagy próbaérték, sosem a repóban —, megvárja a health-checket, majd leállítja |
| `dev-test` | a PR nélküli ciklusvég a deploy után, és ha a projekt kéri, a validálás dev deployja után (`--phase dev-test`) | a telepített rendszeren futó kategória (jellemzően `remote`); **csak `ready` deploy mellett érvényes**, különben `exit 3`. `ready` deploy mellett legalább egy `dev-test` sor kell (a tervben vagy a `conventions.md` állandó készletében), vagy a terv indokkal kimondja, hogy `Dev-teszt: nincs` — ekkor a health-check a bizonyíték |

Szabályok: a `DoD-NN`-t bizonyító teszt sosem csak `implement`, mert a `07` a validálási kör bizonyítékából joinol; legalább egy kategória `validate` fázisú; `ready` deploy mellett kell egy `package-smoke` sor (a tervben, vagy a `conventions.md` projekt-szintű táblájában, amelyet a ciklus örököl), vagy a deploy-szekcióban kimondott kivétel (`**package-smoke:** none — <ki, mikor, miért>`) — a telepítést érintő ciklusban csak, ha a terv kipróbálási döntése `igen`; az ismeretlen érték (például elgépelés) `exit 3`, futtatás nélkül. A régi jelölések nem állítanak meg, de új tervbe nem írhatók: az üres cella és a `mindkettő` figyelmeztetéssel `implement` + `validate`-ként fut, a megszűnt `post-merge` figyelmeztetéssel kimarad (ha a sornak más fázisa nincs, a sor is).

**Melyik teszt melyik fázisban fut?** A `Fázis` oszlop az **egyetlen forrás**: a `TS-NN` forgatókönyv fejléce csak a környezetet jelöli (`[local]` / `[remote]` — azt, hol fut a teszt: a helyi gépről helyi CLI-vel, például `glab`-bal vagy `kubectl get`-tel indított, csak olvasó kézi forgatókönyv távoli rendszer ellen is `[local]`; az automatizált, naplózó forgatókönyvre a `Környezet` oszlop szabálya áll), fázis-címkét nem kap, így nincs mit egymással összevetni és eltéríteni. Az oszlopot olvassa a `run-tests.py` (a `--phase` szűrő), az `analyze-gate-check.py` és a `validate-gate-check.py` (ez utóbbi szerint a teljes körben a plan minden `validate` fázisú kategóriájának le kell futnia). Az ember a **validálási riportból** látja: a lépés-tábla kategóriánként kiírja a környezetet és a fázist (pl. `rest-e2e (remote · validate, dev-test)`). **Figyelmeztetés a `remote` + `validate` párosra:** ha egy nem-lokális kategória a `validate` fázisban fut, a validálás a *már futó* verziót ellenőrzi — a plannak ki kell mondania, hogy a céltelepítés a validálás előtt megtörténik (a `Tervezett módosítások` mondja ki, vagy az `Előfeltétel` a futó verziót ellenőrzi a `Futó verzió lekérdezése` paranccsal), különben az `analyze-gate-check.py` figyelmeztet. A `remote` kategória alapértelmezett fázisa a `dev-test`. PR-es projektben a figyelmeztetés nem szól (ott nincs `dev-test`, a telepítés a CI/CD dolga). A telepítés paramétereinek egyetlen leírása: [conventions.md: Deploy a teszt-környezetre](conventions.md#deploy-a-teszt-környezetre-a-telepítés-egy-helyen); a plan `Környezeti koordináták` szekciója alatti `Telepítés` alszakasz (PR nélküli projektben) erre hivatkozik.

| Kategória | Típus | Előfeltétel | Parancs | Eredményfájl | Formátum | Takarítás | Környezet | Fázis |
|---|---|---|---|---|---|---|---|---|
| unit | gyors | — | `npm test -- --reporter=junit --outputFile={round}/unit.xml` | `unit.xml` | junit | — | lokális | implement, validate |
| rest-e2e | nehéz | `curl -fsS https://<host>/health` | `API_BASE=https://<host> npm run test:e2e -- --reporter=junit --outputFile={round}/e2e.xml` | `e2e.xml` | junit | `./scripts/cleanup-seed.sh` | remote | validate |
| ui | nehéz | `curl -fsS https://<host>/health` | `PLAYWRIGHT_BASE_URL=https://<host> npx playwright test --reporter=junit` | `results.xml` | junit | — | remote | validate |
| smoke | gyors | `curl -fsS https://<host>/health` | `API_BASE=https://<host> npm run test:smoke -- --reporter=junit --outputFile={round}/smoke.xml` | `smoke.xml` | junit | — | remote | dev-test |

**Mit mér a kapu.** Hogy az oszlopok a keret sémáját követik-e. Hogy a `Fázis` cella érvényes és explicit-e, van-e `validate` sor, és a `dev-test` mellett `ready`-e a deploy. PR nélküli projektben, `ready` deploy és `Ciklusvégi dev-teszt: igen` mellett `Must fix`, ha sem a terv gépi táblája, sem a `conventions.md` állandó készlete nem ad `dev-test` sort, és a terv `Telepítés` alszakasza sem mondja ki indokkal, hogy `Dev-teszt: nincs — <indok>`; más deploy-állapotnál nem szól. A `run-tests.py --lint` azt nézi, hogy `ready` deploy mellett van-e `package-smoke` sor vagy indokolt kivétel (a telepítést érintő ciklus `nem` kipróbálási döntésénél nem) — a `03b` lezárásakor, az `05` kapujában és a validálás belépőjén (`07`, `validate-quick-flow`) is fut, így a hiány már a validálás elején megállít. A nem-lokális sornál, hogy a cél-host a parancsban áll-e, és van-e rá elérhetőségi probe. A validálás végén pedig a `validate-gate-check.py` azt ellenőrzi, hogy a plan minden kategóriája lefutott-e (a kihagyott kategóriát a lépés-tábla indokolja — azt a sort csak a `round-log.py --skip-category` írhatja; kézzel írt „kihagyva” sor nem felmentés).

**Rokon tábla.** A `conventions.md` `Teszt-futtatás` szekciójának projekt-szintű táblája azonos oszlop-sémát használ (a `Fázis` ott `—`; a `Munkakönyvtár` oszlop mindkettőben a tábla végén, üres = a gyökér), ugyanazt a `run-tests.py`-t olvassa, és a ciklusokon kívüli futtatást szolgálja — lásd [Élő dokumentumok: cikluson kívüli teszt-futtatás](living-docs.md#test-runs--cikluson-kívüli-teszt-futtatás-as-run-tests).

---

### A `tasks.md` jelölői — TDD

A `tasks.md` minden feladatsora **egy** jelölővel kezdődik. A jelölő azt mondja meg, **milyen fajta munka** a feladat — nem azt, hogy kész-e (azt a sor elején álló `- [ ]` / `- [x]` négyzet mutatja: a `06` pipálja ki, amikor a feladat elkészült). A négy jelölő:

| Jelölő | Mit csinál a feladat | Mikor használjuk |
|---|---|---|
| `[RED]` | **Tesztet ír** — a tesztet a kód előtt, ezért a teszt először **bukik** (a tesztfuttató pirosan jelzi). | Minden teszt-írás és meglévő teszt frissítése. |
| `[GREEN]` | **Kódot vagy konfigot ír** — azt, amitől a teszt **átmegy** (zöldre vált), vagy előkészítő munkát, amire nincs mit előre mérni. | Minden forrás-, konfig- és build-fájl módosítása. |
| `[CHECK]` | **Ellenőriz** — egy szó szerint futtatható parancsot futtat: egy tesztet, vagy a csoport végén buildet, typechecket, lintet. | Minden futtatandó tesztre egy külön sor, és minden csoport végén legalább egy. |
| `[OPS]` | **Műveletet végez**, ami nem a repó fájljainak szerkesztése (szerver, adatbázis, környezet). | Csak repón kívüli műveletre; ami repó-fájlt ír, az sosem `[OPS]`. |

**A TDD (tesztvezérelt fejlesztés) lényege:** a viselkedést előbb egy teszt írja le, és csak utána születik meg a kód. A sorrend: **piros → zöld → ellenőrzés.**

1. `[RED]` — megírod a tesztet. Kód még nincs, a teszt bukik. Ez bizonyítja, hogy a teszt valóban azt méri, amit kell: ha már most átmenne, semmit nem ellenőrizne.
2. `[GREEN]` — megírod a kódot, amitől a teszt átmegy.
3. `[CHECK]` — lefuttatod a tesztet; a zöld eredmény a bizonyíték.

**A szabályok egy helyen:**

- Minden feladatsoron **pontosan egy** jelölő áll.
- Minden `[RED]` mögött van egy `[GREEN]`, amely a tesztjét zöldre váltja — de **nem minden `[GREEN]` előtt kell `[RED]`**: az előkészítő munkára (csomag-váz, függőség, konfig-kulcs, egy új komponens első README-je) nincs előre bukó teszt.
- Egy `[GREEN]` több `[RED]` tesztjét is zöldre válthatja (egy függvény, több teszt).
- **Minden futtatandó teszt külön `[CHECK]` sor**, pontosan egy teszt-azonosítóval (`— test [TC-01]`), szűrős paranccsal — nem egy „futtasd az összes tesztet” sor.
- **Minden csoport `[CHECK]`-kel zárul.** Ahol nincs teszt, ott a záró `[CHECK]` egy build, typecheck vagy lint — így a teszt nélküli `[GREEN]` munka sem marad ellenőrzés nélkül.
- A `⟂` jel a sor végén azt jelenti, hogy két feladat **párhuzamosan** is végezhető — a részletek és példák lent, a *Párhuzamos feladatok* részben.

**1. példa — egy függvény, két teszttel.** A klasszikus eset: két teszt, egy implementáció, két ellenőrzés.

```
## 1. csoport — a slugify függvény  (plan [P-SLUGIFY], [P-TEST-SLUGIFY])
- [ ] T001 [RED]   Írd meg a kisbetűsítés tesztjét — `tests/test_textkit.py` — test [TC-01]
- [ ] T002 [RED]   Írd meg a szóköz → kötőjel tesztjét — `tests/test_textkit.py` — test [TC-02]
- [ ] T003 [GREEN] Implementáld a slugify függvényt — `src/textkit/__init__.py`
- [ ] T004 [CHECK] Futtasd: `python3 -m unittest tests.test_textkit -k test_lowercase` — test [TC-01]
- [ ] T005 [CHECK] Futtasd: `python3 -m unittest tests.test_textkit -k test_spaces` — test [TC-02]
```

A T003 egyedül váltja zöldre a T001 és a T002 tesztjét; a két `[CHECK]` tesztenként külön bizonyítja.

**2. példa — előkészítés teszt nélkül.** A `[GREEN]` itt a lista elején áll, `[RED]` nélkül: egy új csomag váza és egy konfig-kulcs. A csoport záró `[CHECK]`-je egy build és egy typecheck.

```
## 1. csoport — a riport-modul váza  (plan [P-REPORT-SKELETON])
- [ ] T001 [GREEN] Hozd létre a `src/report/` csomagot (`__init__.py`, üres modulok) ⟂ T002
- [ ] T002 [GREEN] Vedd fel a `REPORT_DIR` kulcsot a `config/default.toml`-ba ⟂ T001
- [ ] T003 [CHECK] Futtasd: `python3 -m mypy src/report`
```

Ha egy `[GREEN]` **viselkedést** valósít meg (egy függvény, egy végpont), és nincs előtte `[RED]`, az hiba: ott hiányzik a teszt. Az előkészítés más — nincs még mit mérni rajta.

**3. példa — hibajavítás.** Előbb egy teszt, amely a hibát **reprodukálja** (most bukik, mert a hiba él), utána a javítás.

```
## 1. csoport — az üres bemenet hibája  (plan [P-FIX-EMPTY])
- [ ] T001 [RED]   Írd meg a tesztet: üres szövegre a slugify üres szöveget ad (ma kivételt dob) — test [TC-05]
- [ ] T002 [GREEN] Javítsd a slugify üres-bemenet ágát — `src/textkit/__init__.py`
- [ ] T003 [CHECK] Futtasd: `python3 -m unittest tests.test_textkit -k test_empty` — test [TC-05]
```

**4. példa — böngészős (UI) E2E teszt: a kivétel.** A felületre írt teszt a kész felületen fut, előre nem bukhat. Ezért itt a teszt-író feladat is `[GREEN]`, és a felület **után** áll.

```
## 2. csoport — a bejelentkező oldal  (plan [P-LOGIN-PAGE], [P-TEST-LOGIN-E2E])
- [ ] T010 [GREEN] Készítsd el a bejelentkező oldalt — `web/src/pages/Login.tsx`
- [ ] T011 [GREEN] Írd meg a bejelentkezés E2E tesztjét (a kész felületre) — `e2e/login.spec.ts` — test [TC-08]
- [ ] T012 [CHECK] Futtasd: `npx playwright test e2e/login.spec.ts --grep "sikeres belépés"` — test [TC-08]
```

**5. példa — művelet a repón kívül.** Az `[OPS]` nem fájlt szerkeszt, hanem egy környezetben végez műveletet. Megosztott környezetnél a jóváhagyás és a visszaállítás is külön feladat.

```
## 3. csoport — a teszt-adatbázis  (plan [P-TEST-DB])
- [ ] T020 [OPS]   Kérj jóváhagyást a dev adatbázis séma-bővítésére (megosztott környezet)
- [ ] T021 [OPS]   Futtasd a migrációt a dev adatbázison: `./db migrate --env dev`
- [ ] T022 [OPS]   Visszaállítás, ha a T021 elbukik: `./db rollback --env dev`
- [ ] T023 [CHECK] Futtasd: `./db status --env dev` (a séma verziója az új)
```

#### Párhuzamos feladatok (`⟂`)

**Mit jelent?** A sor végén álló `⟂ Tkkk` azt mondja: ez a feladat és a `Tkkk` **egyszerre is elvégezhető** — az implementáló (`06`) a kettőt egy lépésben, párhuzamosan szerkesztheti, nem kell megvárnia, hogy az egyik elkészüljön. Jelölés nélkül a feladatok sorban, egymás után készülnek.

**Mikor kötelező?** Egy csoporton belül a `[RED]` és `[GREEN]` feladatok, amikor két feltétel együtt teljesül:

1. **A két feladat fájlhalmaza nem fed át** — nincs olyan fájl, amelyet mindkettő ír.
2. **Nincs köztük függőség** — egyik sem használja, futtatja vagy olvassa azt, amit a másik most hoz létre vagy módosít.

Ilyenkor a jelölés **kötelező**. A kihagyás a kivétel: a csoport fejléce alá egy sor kerül, fél mondatos indokkal — `Párhuzamosítás nélkül: <indok>` (pl. „a `RedisConfig` a `RedisProperties`-t használja”). A gépi kapu javaslatot tesz (nem állít meg), ha egy csoportban legalább három egymást követő `[RED]` feladat külön fájlba ír, és se jelölés, se kivétel-sor nincs mellettük; a `[GREEN]` feladatoknál a függőséget a fájl-oszlop nem mutatja, ott a kapu nem jelez.

**A jelölés kölcsönös.** Ha a `T012` mellett `⟂ T013` áll, a `T013` mellett is ott kell lennie a `⟂ T012`-nek; az egyirányú jelölést a gépi kapu hibának veszi. Egy feladat több társat is felsorolhat: `⟂ T013, T014`.

**🔴 Egy `[CHECK]` sosem párhuzamos azzal a feladattal, amely az általa futtatott tesztet vagy kódot írja.** Ha a teszt és a futtatása egyszerre indulna, a `[CHECK]` a régi vagy még hiányzó tesztfájlon futna le, és hamis zöldet adna. Az ellenőrzés gépies: ha a két feladat fájljai közt van közös, vagy az egyik azt futtatja, amit a másik ír — nincs `⟂`.

**6. példa — két független modul: szabad.** Két különböző fájl, egyik sem használja a másikat:

```
- [ ] T012 [GREEN] Implementáld a slugify függvényt — `src/textkit/slug.py` ⟂ T013
- [ ] T013 [GREEN] Implementáld a truncate függvényt — `src/textkit/trunc.py` ⟂ T012
- [ ] T014 [CHECK] Futtasd: `python3 -m unittest tests.test_textkit -k test_slug` — test [TC-01]
- [ ] T015 [CHECK] Futtasd: `python3 -m unittest tests.test_textkit -k test_trunc` — test [TC-02]
```

A `T012` és a `T013` egyszerre készülhet; a két `[CHECK]` csak utánuk jön.

**7. példa — két teszt két külön fájlba: szabad.**

```
- [ ] T001 [RED] Írd meg a slugify tesztjét — `tests/test_slug.py` — test [TC-01] ⟂ T002
- [ ] T002 [RED] Írd meg a truncate tesztjét — `tests/test_trunc.py` — test [TC-02] ⟂ T001
```

**8. példa — ugyanaz a fájl: NEM szabad.** Mindkét feladat a `src/textkit/__init__.py`-t írja; párhuzamosan egymás módosítását írnák felül:

```
- [ ] T020 [GREEN] Vedd fel a slugify exportját — `src/textkit/__init__.py`
- [ ] T021 [GREEN] Vedd fel a truncate exportját — `src/textkit/__init__.py`
```

Itt nincs `⟂`: a `T021` megvárja a `T020`-at.

**9. példa — a teszt és a saját ellenőrzése: NEM szabad.**

```
- [ ] T030 [RED]   Írd meg az üres bemenet tesztjét — `tests/test_slug.py` — test [TC-05]
- [ ] T031 [CHECK] Futtasd: `python3 -m unittest tests.test_slug -k test_empty` — test [TC-05]
```

A `T031` azt a tesztet futtatja, amelyet a `T030` ír — ha egyszerre indulnának, a `[CHECK]` a még meg nem írt teszten futna. Nincs `⟂`.

**10. példa — függőség fájlátfedés nélkül: NEM szabad.** Más-más fájl, de a `T041` a `T040` új függvényét hívja:

```
- [ ] T040 [GREEN] Implementáld a slugify függvényt — `src/textkit/slug.py`
- [ ] T041 [GREEN] Használd a slugify-t a cím-generálóban — `src/blog/title.py`
```

A fájlok különböznek, mégsem párhuzamos: a `T041` arra épül, amit a `T040` hoz létre.

**Röviden:** a jelölő a feladat **fajtája** (tesztírás, kódírás, ellenőrzés, művelet); a négyzet az **állapota**. A `[RED]` → `[GREEN]` → `[CHECK]` sorrend biztosítja, hogy minden új viselkedést egy előbb bukó, utána zöld teszt bizonyítson.

### Drift-fájlok és a `Módosítások` napló

A jóváhagyott spec és terv **tartalmi** változása (lásd [Teljes flow: mechanikus javítás vagy drift](full-flow.md#a-jóváhagyott-spec-és-terv-változása-mechanikus-javítás-vagy-drift)) sorszámozott drift. A fájlok a ciklus mappájában élnek, a formátumuk kötött, mert gép olvassa (`drift-check.py`, `contract-guard.py`, `failure-counter.py`):

| Fájl | Mikor | Mit tartalmaz |
|---|---|---|
| `spec-drift-NN.md` | ha a változás a spec-et érinti — ez nyitja a láncot | fejléc: `Állapot` (`jóváhagyásra vár` → `jóváhagyva` → `bedolgozva`, vagy `elvetve`), `Dokumentum`, `Létrehozta`, `Ok-kategória`, `Érintett dokumentumok` (csak a nyitó fájlban), `DoD-gyengítés`, `Jóváhagyta`; az `Indoklás` és a `Tételek` tábla (`érintett azonosítók`: `DoD-NN`, `TS-NN`, `TC-NN`, `[P-…]`, `run-table: <Kategória>/<Fázis>`) |
| `plan-drift-NN.md` | a spec-drift beépítése után, vagy ha a spec nem érintett, ez nyitja a láncot | ugyanez a formátum |
| a `tasks.md` `## drift-NN` szekciója | a plan-drift után | a drift taskjai, a meglévő számozást folytatva |
| `## Módosítások` (a `spec.md` / `plan.md` végén) | minden beépítéskor | soronként egy drift: ok-kategória, mi változott, ki és mikor hagyta jóvá, a drift-fájl |

A sorszám ciklusszintű, és egy változást azonosít, nem egy fájlt (a következő szabadot a `drift-check.py --next` adja; az elvetett is foglalt). Jóváhagyás után a változás a dokumentum helyére épül: szövegnél és `DoD`-sornál `(drift-NN)` jelöléssel, táblasornál jelölés nélkül (azt a napló és a drift-fájl köti) — így a `run-tests.py`, a `dod-check.py` és a kapuk változatlanul a friss állapotot olvassák. A `drift-check.py` mondja meg, van-e függő drift (ilyenkor a `06`, a `07`, a `08` és a ciklusvég nem indul), és hogy a beépítés teljes-e.

## Kérdéskezelés (spec-questions.md / plan-questions.md / tasks-questions.md / doc-sync-questions.md)

**A tanúsítvány-kérdések a spec kérdései.** Ha a spec HTTPS-kapcsolatot ír le, és a bemenet nem mondja meg, honnan jön a megbízott CA, kikapcsolható-e az ellenőrzés (és mi az alapértéke), van-e hostnév-ellenőrzés, kell-e kliens-tanúsítvány, mi történik lejárt vagy ismeretlen tanúsítványnál, és honnan kapja a telepített rendszer a tanúsítványt — a kérdés a `spec-questions.md`-be kerül; a `02` nem találgat.

A spec (02), plan (03) és tasks (04) fázisban az ágens nyitott kérdéseit külön fájlban tartja nyilván. A `tasks-questions.md` elsősorban az 05 önjavító hurok fix-módját szolgálja (de a normál 04 flow is hivatkozhat rá). A **08-doc-sync** ugyanezt a mintát követi a `doc-sync-questions.md`-vel: a döntési pontok és a doc-sync konzisztencia-kapujának bukásai `Knn`-ként ide kerülnek, a fő ágens egyenként kérdez, és nyitott `[ ]` kérdésnél a fázis megáll (a subagent — `as-doc-sync-planner` — sosem kérdez közvetlenül).

**Struktúra** — minden kérdés-nyilvántartóban (a roadmap `Nyitott kérdések` listájában is) ugyanez az alak; a címsort a fázis adja:
```md
# Cycle NN: <cím> — Spec/Plan/Tasks/Doc-sync kérdések

_Válaszként elég a sorszám és a betű; `ok` = a javaslat, `mind ok` = minden nyitott kérdésre a javaslat._

- [ ] K01 — <teljes kérdő mondat>? — Miért számít: <egy mondat>
  - (a) …
  - (b) …
  - javaslat: (a), mert …
- [x] K02 — <teljes kérdő mondat>? — Miért számít: <egy mondat> → <döntés / válasz röviden>
  - (a) …
  - (b) …
  - javaslat: (a), mert …
- [ ] K03 — <teljes kérdő mondat>? — Miért számít: <egy mondat> _(K02-ből merült fel)_
  - (a) …
  - (b) …
  - javaslat: (b), mert …
```

**A kérdés alakja:** teljes kérdő mondat (nem téma-címke és nem egy `DoD-NN`), egy mondat arról, mi múlik rajta, két-három lehetőség és az ágens javaslata, indokkal — a kérdés és a `Miért számít` a fejsorban, a lehetőségek és a javaslat alatta, egymás alatt. Válaszként elég egy szó: `ok` elfogadja a javaslatot, `mind ok` minden nyitott kérdés javaslatát, a `K02 b` egy másik lehetőséget választ; szabad szöveges válasz is lehet.

**Szabályok:**
- **Kérdezési kör (spec és plan):** az ágens a nyitott kérdéseket körönként teszi fel, hatás szerinti sorrendben (hatókör → biztonság → viselkedés → technikai részlet), egy körben **legfeljebb ötöt** — egy üzenettel megválaszolhatók (`mind ok`, vagy `K02 b, K04 ok`). A többi, alacsony hatású pont javasolt alapértékkel feltevésként jön, jóváhagyásra; ha egy válasz új, nagy hatású kérdést nyit, jöhet a következő kör. A roadmap, a tasks és a doc-sync kérdései továbbra is egyenként jönnek.
- **Feltevések:** a spec `Feltevések (jóváhagyandó)` szakaszának `FT-NN` sorait a felhasználó egy kérdésben, tételesen hagyja jóvá (`mind ok`, vagy „FT-02 nem, 60 mp”); a plan-oldalon az apró technikai alapértékek egyetlen `Knn` kérdésben jönnek. **A hallgatás nem jóváhagyás:** az elvetett vagy meg nem válaszolt feltevésből rendes kérdés lesz. Ezt gépi kapu is őrzi: amíg a specben jóvá nem hagyott (`- [ ] FT`) sor áll, a `02` lezáró ellenőrzése (`analyze-gate-check.py --temp-only`) és a későbbi fázisok spec-kapuja megáll — a spec nem kaphat `Tervezésre kész` státuszt.
- A listából **soha nem törlünk** — lezárt kérdést `[x]`-szel jelölünk, a döntés megmarad.
- **A válasz a dokumentum helyére kerül:** a spec és a plan válasz miatt érvénytelenné vált mondatát az ágens kicseréli, nem ír mellé újat; egy fogalom átnevezésénél az első előfordulásnál egyszer „(korábban: X)” jelölést tesz.
- Új kérdés a lista végére kerül a következő `Knn` számmal.
- A fázis csak akkor zárható le, ha minden kérdés `[x]` és a felhasználó explicit megerősítette.

**Az analyze-hurok kérdés-folyama (05):** az önjavító hurok fixer-subagentjei (`spec/plan/tasks-fixer`) is **ide** írnak kérdést, amihez valódi döntés kell — de **nem kérdeznek közvetlenül a felhasználótól**. A kérdést az **orchestrátor (05-analyze)** teszi fel, a párbeszédben **fázis-prefixszel**: `SPEC/K07`, `PLAN/K03`, `TASKS/K02` (a fájlokban a kérdés sima `Knn` marad — a fájl helye kódolja a fázist). A user-felé minden kérdés fázis-fejlécet kap: `[FÁZIS · iter n/max X · FÁZIS/Knn]`.

**Státuszátmenetek:**

| Állapot | Feltétel |
|---------|----------|
| `Piszkozat` | Fázis indításakor |
| `Nyitott kérdések vannak` | Van legalább egy `[ ]` kérdés |
| `PR feldolgozás alatt` | A kész spec-re vagy a teljes tervre külső review-t kértek (`/as-external-review-create`): a ciklus zárva, amíg az `/as-external-review-process` le nem zárja a kört (elfogadás → a fázis záró-státusza; elutasítás → `Piszkozat`) |
| `Tervezésre kész` / **`Teszt-tervezésre kész`** / `Task írásra kész` / `Implementálásra kész` | Minden `[x]` + minőségellenőrzés átment + felhasználó megerősítette (+ ha a spec-re / a teljes tervre külső review-t kért: a review elfogadva — ekkor a záró-státuszt az `/as-external-review-process` írja) |

> **A `plan.md` státusz-lánca két lépcsős (03a → 03b):** `Tervezésre kész` (spec) → **`Teszt-tervezésre kész`** (a `03a` zárja a kód-tervet) → `Task írásra kész` (a `03b` zárja a teszt-tervet). A `Teszt-tervezésre kész` **nem** fázis-vég a ciklus szempontjából: a `04`-et ezzel indítani hiba, a belépő kapuja meg is fogja.

**Loop-markerek.** Amikor egy önjavító hurok visszanyit egy dokumentumot javításra, a státusz a fázis-megfelelő nem-kész értéket egy **suffix-markerrel** kapja (pl. `Piszkozat [analyze-loop]`, `Implementálásra kész [validate-loop]`). A marker jelentése egységes: **fix-mód aktív** → a fixer a státuszt automatikusan lépteti (felhasználói megerősítés nélkül; a user csak a kérdéseknél és a végső PASS-nál lép be), és a marker egyben a megszakítás-utáni folytatás horgonya. Lezáráskor (PASS / tiszta review) lekerül; feladáskor (`max X` / 3-próba / `max 5` / eszkaláció) a megrekedt állapot jelzésére a dokumentumon marad.

| Marker | Hurok / visszanyitott dokumentum | Fixer | Napló |
|---|---|---|---|
| `[analyze-loop]` | 05-analyze / tervezési doksik (`spec`/`plan`/`tasks`) | `spec`/`plan`/`as-tasks-fixer` | `analyze/analyze-report.md` (hurok-napló) + `analyze/iter-NN/analyze-task.md` |
| `[validate-loop]` | 07-validate, `as-validate-quick-flow` / `tasks.md` | `as-implement-fixer` (teszt, plugin-tétel, DoD) és `as-review-fixer` (`Must fix`; a PR körében a plugin-tételek is) — mindkettő 06 fix-mód, a kör `validate-task.md` munkalistájából, a tétel `javító:` mezője szerint | `validate/validation-report.md` + `validate/failure-counter.json` |

---

## Egységes `Kész` státusz-lifecycle

Minden dokumentum a saját fázis-specifikus záró-státuszát kapja a keletkezésekor (`spec.md` → `Tervezésre kész`, `plan.md` → `Teszt-tervezésre kész`, majd `Task írásra kész`, `tasks.md` → `Implementálásra kész`), majd **`Kész`-re lép, amint a validate (07) PASS lezárja a ciklust**. Így a 08-doc-sync és a ciklusvég merge-ága a `spec.md`/`plan.md`/`tasks.md`-t már egységesen `Kész` státuszban várja. A `spec.md` és a teljes `plan.md` záró-státusza külső review kérésekor csak az elfogadott review után írható be (a záró commit ezt méri — *Külső review a spec-re és a tervre*).

> **A dokumentum-státusz és a CIKLUS állapota két különböző dolog.** A három dokumentum `Kész` marad a merge után is — azok tényleg elkészültek. Hogy a **ciklus** kész-e, azt a ciklusvég dönti el: PR nélkül a dev-teszt (ha a projekt `Deploy állapota` `ready` és a `Ciklusvégi dev-teszt` `igen`, különben a beolvasztás), PR-rel a PR köre és a beolvasztás. Addig a roadmap ciklus-sora nem kap `✅`-t (PR-es úton a merge-kapu zöld eredménye után, a beolvasztás előtt kapja, a ciklus ágán), és a generált `cycle-status.md` mutatja, mi van hátra. **A validálás PASS-a után** a `cycle-status.md` elején egy **„Eredmény”** rész áll: a DoD-pontok ✓/✗-tel és a bizonyíték linkjével (a `validation-report.md` DoD-táblájából), a nyitva hagyott tételek (`nem javítjuk`, függő drift), a spec `Kapu:` sora, a ciklusvég után a merge eredménye, és a három fájl, amelyet érdemes megnyitni (a spec, a validálási riport, a kódreview) — mindkét úton. Ami a beolvasztás után jön (kiadás, éles környezet), az a projekt CI/CD-jéé, a kereten kívül. Így egyetlen `Kész`-t váró kapu sem bővül tételesen.

---
