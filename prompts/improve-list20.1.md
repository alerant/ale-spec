# `list20.1` — 20.1 improvement

> **Állapot: SPECIFIKÁCIÓ KÉSZ (2026-10-06) — a végrehajtás a Felhasználó jelére indul, a 8. szakasz szerint egy futásban, megállás nélkül, a tesztekkel együtt. Minden kérdés lezárva (`Q1`–`Q21`, 4. szakasz), a mérések kész (2.3) — egy kivétellel: a `D26` platformonkénti élő próbája.** Az ágens-javaslatokat a Felhasználó jóváhagyta (3.12). A kör a `list20` végrehajtása után, a `list21` (az `agy` mint CI-ágens) és a `list22` (a keret tesztkészlete) **elé** került beszúrásként. Végrehajtás nem indult; a specifikálás alatt csak ez a fájl és a `-tasks.md` párja íródik. **A tervet a flowx Java projekt `cycle-01` ciklusának két hibaelemzése adja** (1. szakasz); az állításaikat a keret forrásán ellenőriztem (2. szakasz) — ahol eltértek, ott a mért állapot az irányadó. **A legnagyobb téma a Felhasználó drift-modellje** (2. téma): a jóváhagyott spec-be és tervbe a keret nem küld vissza, a tartalmi változás jóváhagyott, sorszámozott drift.
>
> | téma | állapot | döntések | kérdés |
> |---|---|---|---|
> | 1. a gépi futtatási tábla cellái: csak parancs; ellenőrzés minden soron, a tervezés végén | a Felhasználó döntése, mérve | `L20.1-D1`, `D2` | `Q2` lezárva |
> | 2. **a drift-modell:** mechanikus javítás bárhol, tartalmi változás jóváhagyott driftként; nincs visszaküldés a tervezési fázisba | a Felhasználó döntése | `L20.1-D3`, `D6`, `D11`, `D13`–`D16` | `Q1`, `Q4`, `Q7`–`Q11`, `Q14` lezárva |
> | 3. környezeti előfeltételek: a parancs `${VAR}`-jai és az eszköz-verziók | a Felhasználó döntése, mérve | `L20.1-D4` | `Q3` lezárva |
> | 4. a közös teszt-infrastruktúra (pytest-marker, REST-naplózó fixture) gazdája | jóváhagyva, mérve | `L20.1-D5` | — |
> | 5. a következő ciklusnak szóló információ: azonnal a roadmapba | a Felhasználó döntése | `L20.1-D17` | `Q12` lezárva |
> | 6. értékdrift és ellenőrizetlen állítás az `05` hurkában | jóváhagyva | `L20.1-D7`, `D8` | — |
> | 7. az `05` és a tervezési fázisok újrafutása; a kozmetikai `FAIL` | a Felhasználó döntése, mérve | `L20.1-D9`, `D10`, `D18` | `Q5`, `Q13` lezárva |
> | 8. kisebb javaslatok (platform-mappák, Cursor-modell, modell a riportban) | a Felhasználó döntése | `L20.1-D12` | `Q6` lezárva |
> | 9. **Sonar és biztonsági ellenőrzések:** kötelező interjú az `00`-ban, automatikus helyi konténer, Sonar nélkül csak kifejezett utasításra, további szkennerek SARIF-küszöbbel, a gyors statikus ellenőrzések a `06` végén | a Felhasználó döntése, mérve | `L20.1-D19`–`D24` | `Q15`–`Q18` lezárva |
> | 10. **fázis-záró commit: automatikus, kérdés nélkül, minden fázisban** | a Felhasználó döntése, mérve; a `D26` élő próbája hátra | `L20.1-D25`–`D27` | `Q19` lezárva |
> | 11. **a távoli deploy és dev-teszt életciklusa (PR nélküli út):** `under construction` állapot, a telepítőt építő ciklus tölti ki a deploy-szakaszt, állandó dev-teszt készlet | a Felhasználó döntése, mérve | `L20.1-D28`–`D31` | `Q20`, `Q21` lezárva |
>
> *(Források: `flowx-token-exchange-java/tmp/analizis1.md` (a közös pytest-infrastruktúra hiánya), `…/tmp/analizis2.md` (a `07` bukása egy prózás táblacella miatt, és az ötfázisos kerülőút); a ciklus fájljai (`specs/cycle-01-skeleton-health-deploy/`: `plan-input-from-prev.md`, `analyze/`, `test-report/validate/`); a keret forrása: `scripts/run-tests.py`, `analyze-gate-check.py`, `write-scope-check.py`, `secrets_env.py`, `install-helper.py`, `models.json`; `shared-hu/validate-loop.md`, `fix-mode-plan.md`, `fixer-discipline.md`, `input-from-prev.md`; `skills-hu/03b`, `05`, `06`, `07`, `quick-flow`, `validate-quick-flow`; a 9–11. témához: `scripts/static-checks.py`, `sonar-gate.py`, `sonar_common.py`, `contract-guard.py`, `shared-hu/phase-commit.md`, `skills-hu/00-init-project.md`, `09-merge-deploy-test.md`, `lang/hu/00-init-project.md`, a flowx `conventions.md` és `imp-decision.md`; a `cursor-agent --list-models`; a `jegyzet.md` tételei (az analízis újrafutása, Sonar, auto-commit, helyi CI/CD deploy). Branch a specifikálás indulásakor: `improve-list20.1` (a `main`-ről, `01f0a4b`). Pipálólista: `prompts/improve-list20.1-tasks.md`.)*

---

## 0.1 A kör hatóköre

A `cycle-01` futásában egyetlen, egysoros szöveghiba (magyarázó szöveg a gépi futtatási tábla egy cellájában) a `07`-ig jutott, ott megállította a validálást, és a keret szabályai szerint öt fázison át (`03b → 04 → 05 → 06 → 07`) lehetett volna csak kijavítani. A kör két célja: (1) ez a hibaosztály **a tervezés végén gépi kapun akadjon fenn**; (2) a jóváhagyás után **egyetlen fázis se küldje vissza a felhasználót a spec- vagy a tervezési fázisba** — a mechanikus hiba helyben javul, a tartalmi változás jóváhagyott driftként épül be, és a fázis, amelyik felfedezte, végigviszi. Ugyanebből a futásból jön négy kapcsolódó rés: a közös teszt-infrastruktúra gazdátlansága, a `06` tervtől eltérő döntéseinek hiányzó csatornája (ezt a drift-modell oldja meg), az értékdrift a javító hurokban, és az újrafutások kezelése. A specifikálás közben a Felhasználó három további témát vett fel, mind a `cycle-01` tapasztalatából és a `jegyzet.md`-ből: a **Sonar és a biztonsági ellenőrzések** tisztázása az `00`-ban (9. téma), a **kérdés nélküli fázis-záró commit** (10. téma), és a PR nélküli út **távoli deployának életciklusa** (11. téma).

**Nem tartozik ide:** a `list21` (az `agy` CI-ágens) és a `list22` (a keret tesztkészlete) témái; a `cycle-01` saját nyitott tételei (az `analizis1.md` 6. szakasza — a projekt dolga, nem a kereté).

## 1. Az indíték — mi történt a `cycle-01`-ben

1. **A hibás cella keletkezése.** A `03b` terve tiszta volt (`4d50e56`). A Cursorban futó `05` hurok fixere az `AN-02` (HTTP helyett HTTPS) és az `AN-01` (Allure-lánc) javításakor a `rest-e2e` sorok `Előfeltétel` cellájába zárójeles magyarázatot írt: `` `curl -k -s -f https://localhost:8080/actuator/health` (lokálisan futó szerver pl. `./gradlew bootRun` vagy konténer) `` (`6b9e201`, `c6e00f3`). Az ugyanabban a futásban dolgozó elemzés és a mechanikus kapu nem jelezte — a kapunak nincs ilyen ellenőrzése.
2. **A `06` csak a példányt javította.** A `06` PH1 futása az `implement` fázisú `coverage` sorok hasonló hibáját (`` `./gradlew test` zöld ``) megtalálta és kijavította (`d7acca0`), a `validate` fázisú `rest-e2e` sorokat viszont nem futtatta, így azok hibája rejtve maradt.
3. **A `07` megállt.** A `run-tests.py` a cellát shell-parancsként futtatta → `unexpected EOF while looking for matching backtick` → a kategória `FAIL`, pedig a szerver futott, a teszt zöld volt. A hurok szabálya szerint ez „a terv hibája” (4. nem javítható eset), tehát javítási kísérlet nélkül megállás, `failed-validation-01.md`, javasolt út: `03b → 04 → 05 → 06 → 07`.
4. **A kerülőút.** Hat commit, egy háromiterációs, `FAIL`-lel záruló `05` hurok, két kérdésforduló; végül a Felhasználó kérésére az ágens a fázisokon kívül, közvetlenül javított, és a `07` 2. köre `PASS`-szal zárt. A 2. körben két újabb, korábban sosem futott parancs bukott: az `npx allure` az Allure 3-at oldotta fel, amely a `--single-file --clean` kapcsolókat nem ismeri; és a `${SONAR_TOKEN}` nem volt beállítva a validáló shellben.
5. **A párhuzamos rés (`analizis1.md`).** A `[remote]` `TS-05` teszt `@pytest.mark.remote` jelölést kapott, de a markert semmi nem regisztrálta (`PytestUnknownMarkWarning`), a REST-naplózó fixture pedig modul-lokálisan élt. A `06` ezt `plan-input-from-prev.md` `I10`-ként „döntendő” tételnek adta vissza; az `05` lefedettségi hiányként (`AC-04`) jelezte, a `plan-fixer` `K06` kérdést nyitott.

**A tanulság:** *ami a gépi táblába kerül, azt egy script futtatja — a tábla minden sorát a tervezés végén, minden fázis-szűréstől függetlenül ellenőrizni kell; és a terv mechanikus hibája (futtatási szöveg) és tartalmi hibája (követelmény, forgatókönyv) nem ugyanaz a kategória: az előbbit a validálás is javíthatja, ha gép őrzi, hogy a javítás semmi tartalmit nem érint.*

## 2. A mért állapot (a keret forrásán, 2026-10-06)

### 2.1 Az elemzések állításai — megerősítve

| állítás | mérés |
|---|---|
| a `strip_cell` csak a két szélső backticket vágja le | `run-tests.py:114` — `cell.strip().strip("`").strip()` |
| az `Előfeltétel` / `Takarítás` cellát naivan, `;`-nél darabolja | `run-tests.py:1073`, `:1143` — `split(";")`, az idézőjelen belüli `;`-t is szétvágja |
| a statikus tábla-ellenőrzések (EV5 környezet-eltérés, EV7 env-kötés, TR5/c helyőrző-ütközés) csak a kiválasztott sorokon futnak | `run-tests.py:1001`, `:1019`, `:1041` — mindhárom a `selected` listát kapja, a `--phase` szűrés után |
| a `--dry-run` csak a `Parancs` oszlopot listázza | `run-tests.py:1054–1058` |
| az `analyze-gate-check.py`-ban nincs cella-szintaxis ellenőrzés | a szabályok: `TI1`, `TI2`, `T5` (csak a `tasks.md` parancsai), `PH1` (a `Fázis` oszlop értékei) … — `bash -n` / `shlex` / `command -v` nincs |
| a „terv-hiba” a hurokban nem javítható eset | `shared-hu/validate-loop.md:65–75`, a 4. eset; a 2. eset a `run-tests.py` `exit 3`/`exit 4`-e |
| a javító kör nem írhatja a `plan.md`-t | `validate-loop.md:114`; `write-scope-check.py` validálási mód, alapból tiltott a `plan.md` |
| a `plan-fixer` csak az `05`-ből hívható | `fix-mode-plan.md` („Mikor aktív: … az `05-analyze` önjavító hurka indítja”) |
| van precedens a `07`-ben mechanikus tervezési-dokumentum javításra | `07-validate.md:88–96` — a `TB2` szelektor-kapu után a `tasks.md` parancsa a tényleges teszt-névre javítható, „nem sérti a `VD3`-at” |
| a `03b` cella-szabálya nem mondja ki, hogy csak parancs állhat benne | `03b-write-test-plan.md:327` — „`;`-vel több parancs is felsorolható … szó szerint egyezően”; tiltás nincs; a fixer fix-módja (`fix-mode-plan.md`) sem mond semmit a tábláról |
| a REST-naplózó fixture-t és a marker-regisztrációt egyetlen fázis sem hozza létre | `06-implement.md:157` (RL1/RL2) létező fixture-t feltételez; a `03b:283` csak a címkét írja elő; a `00`-ban és a `03a`-ban nincs említés |
| a fixerek nem keresnek rá a lecserélt régi értékre | `fix-mode-plan.md`, `fixer-discipline.md` (`FD1`–`FD6`): nincs ilyen szabály; az `analyzer.md:115` `MK2` bizonyítéka „mindkét oldal `fájl:sor`”, nem a teljes előfordulás-lista |

### 2.2 Ahol a mérés eltér az elemzésektől, vagy újat hozott

1. **A `06` szabályellenesen írt a `plan-input-from-prev.md`-be.** A `shared-hu/input-from-prev.md` táblája szerint a `plan-input`-ba csak a `01` és a `02` írhat, és kimondja: *„A 06-implement szándékosan nem kap ilyen fájlt.”* A ciklusban az `I06`–`I10` a `06`-ból jött (base image csere, `imagePullSecrets`/`resources`, lokális TLS, a marker). **Ez nem a `06` hanyagsága, hanem egy hiányzó csatorna:** a `06`-nak nincs szabálya arra, mi legyen, ha a valóság (jogosultság, klaszter-korlát, felhasználói döntés) miatt a tervtől eltérően kell megvalósítania — az `imp-decision.md` csak naplóz, a tervet senki nem igazítja. Az `analizis2.md` 6.6-os javaslata („a `06` hívja a `plan-fixer`-t”) ütközik a fixer-kontraktussal; a megoldás a drift-modell (2. téma, `L20.1-D14`).
2. **A `SONAR_TOKEN` hibája részben keret-hiba.** A `list18` óta van `secrets/` mappa és `secrets_env.py` betöltő — a `sonar-gate.py`, `static-checks.py`, `notify.py` hívja, **a `run-tests.py` nem**. Egy gépi táblában álló `${SONAR_TOKEN}` tehát csak akkor oldódik fel, ha a shellben exportálva van. Az elemzés által javasolt új `## Környezeti előfeltételek` tábla előtt ezt a meglévő utat kell bekötni (`L20.1-D4`).
3. **A quick-flow is érintett (7/o).** Az `as-validate-quick-flow` a `conventions.md` projekt-szintű tábláját futtatja (`run-tests.py --table-source conventions`) — ugyanaz a cella-szabály és ugyanaz a lint kell oda is.
4. **A `.github/` miatti `OUTSIDE` a helyes viselkedés.** A `write-scope-check.py` validálási és tervezési módja a hurok közben megjelent, nem a javítótól származó fájlokat is jelzi; erre van `--keep`. A javasolt „platform-mappák a `.gitignore`-ba” ütközne azzal, hogy a csapatok a `.claude/`, `.github/` mappát gyakran verziókezelik (`L20.1-D12`).
5. **Az `05` újrafutása lezárt `PASS` után nincs szabályozva.** Az `05-analyze.md:166–171` szerint ha létezik `PASS` riport és nincs `[analyze-loop]` marker, *„az analízis lezárult, tovább a 06-ra”*. Egy `07`-bukás utáni újratervezésnél (`03b → 04 → 05`) ez éppen a rossz ág: a ciklus fájljaiban ott az `analyze/archive/run-01/` — az ágens rögtönözte az archiválást. Ez a `jegyzet.md` tétele is.
6. **A Cursor `auto` modell szándékos.** A `models.json` `cursor` blokkja indokolja: az `auto` az „Auto keret”, a harmadik feles modellek az API-keretből fogynak, és érvénytelen azonosítónál a Cursor csendben mást választ. A „rögzíts erős modellt az `analyzer`-nek” javaslat költség-döntés, nem hibajavítás (`Q6`).
7. **Az `analizis2.md` 12. szakaszának mérése** (95 új sémájú cellán 7 jelzés, mind valódi hiba, 0 hamis riasztás) — a prototípusa nem volt elérhető, ezért újraírtam és újramértem (2.3).

### 2.3 Mérések a specifikálás alatt (2026-10-06)

**M1 — a `cycle-01` újratervezése a `07` bukása után.** A `03b` újrafutása (`6f3693a`) **pontosan célzott** volt: a `plan.md`-ben a két prózás `rest-e2e` cella és a kapu dátuma változott (3 sor), a `04` (`366907c`) egy sort írt. **A költség az `05` újrafutásában keletkezett** (`e3fc7e3`): az ágens a korábbi `PASS` futást maga archiválta (`analyze/archive/run-01/`), majd **teljes**, háromiterációs diagnózist futtatott az egész ciklusra, `FAIL`-lel zárva. A talált tételek többsége (az `UBI10 → UBI9` base image, a rollback első telepítéskor) nem a két cellából jött, hanem a `06` tervtől eltérő döntéseiből — ezeket a drift-modell kezeli. Következmény: a `D9` újrafutásának hatókörét a változásra kell szűkíteni (`D9`, módosítva).

**M2 — a cella-ellenőrzés prototípusa** (a scratchpadben, a keret saját `run-tests.py` `parse_matrix`-ával olvasva, minden sorra):

| korpusz | cellák | jelzett | értékelés |
|---|---|---|---|
| flowx Java `plan.md`, hibás verziók (`6b9e201`, `c6e00f3`, `d7acca0`) | 15 | 7 | mind a 7 valódi hiba; mindet a **biztos** szabályok (`G1` árva backtick, `G2` önálló zárójel, `S1` `sh -n`) fogják meg, a heurisztikák nélkül is |
| flowx Java tiszta verziók (`4d50e56`, `6f3693a`, a mai) + `conventions.md` | 29 | 0 | nincs hamis riasztás |
| flowx Node, hat új sémájú terv (cycle 29, 36, 37, 39, 40, 41) + `conventions.md`; `alespec-demo` | 55 | 0 | nincs hamis riasztás |
| flowx Node `cycle-30` | 8 | 5 | a régi, embernek szóló recept-tábla a gépi tábla címsora alatt — a `run-tests.py` **ezt is beolvassa** és futtatná (`Lokális stack` mint parancs); a jelzések igazak |
| mesterséges határesetek | 15 | 4 | `` `./gradlew test zöld` `` és `` `./gradlew test ready` `` → `G3`/`G4` (helyes); `pytest tests/teszt_ékezet.py` → `G3` **hamis riasztás** (ékezetes útvonal); `echo "kész a stack"`, `$(…)`, `&&`, `-k "not slow"` → 0; `a "x;y" ; b` → két parancs |

**M3 — új hiba: a `run-tests.py` a pipe-ot nem tudja beolvasni.** Egy markdown-ban szabályosan escape-elt pipe (`` `curl -fsS https://h/health \| jq -e '.status=="UP"'` ``) a `parse_matrix`-ban (`run-tests.py`, `mm.group(1).split("|")`) cellahatár lesz, és **az oszlopok csendben elcsúsznak**: az `Előfeltétel` = `curl … \`, a `Parancs` = `jq …`, az `Eredményfájl` = `npm test`, a `Környezet` = `—`. Az `analyze-gate-check.py` `split_cells`-e ugyanezt **helyesen** kezeli (`\|` → `|`) — a kapu és a futtató ugyanabban a táblában más cellákat lát (7/m). A korpuszban ilyen cella nem volt, de egy `curl … | jq` előfeltétel ma nem írható le.

**M4 — a `contract-guard.py` mai állapota.** A `spec.md` `DoD-NN` sorának szövegváltozását vagy törlését **már ma** `SUSPECT`-ként jelzi (a pipálás legitim); a `plan.md`-t **egyáltalán nem** figyeli (a `classify` nem ismeri), mert ma a `write-scope-check.py` tiltja az írását. A vizsgálat a `git diff --unified=0` sorain fut, szakasz-ismeret nélkül — egy táblacella vagy egy `TS-NN` elvárt eredménye így nem különíthető el. A tartalmi változás felismeréséhez **szerkezeti összevetés** kell: a régi (`git show <alap>:plan.md`) és az új állapot ugyanazokkal a parserekkel, amelyeket a kapuk használnak (`parse_matrix`, `parse_ts_blocks`, a `DoD`-kulcs).

**M5 — Cursor-modellek** (`cursor-agent` 2026.10.01, `--list-models`): elérhető többek közt `claude-opus-5-5-high` („Claude Opus 5.5 1M High”), `claude-opus-5-5-xhigh`, `claude-opus-5-high`, `gpt-5.6-sol-high`. Az effort a Cursorban az azonosító része (`…-high`), ezért a `models.json`-ban az `effort` `null` marad. A `deep_reasoning_agent` szintre **csak az `analyzer`** tartozik (`install-helper.py:55`), és csak az `05` hívja: iterációnként három párhuzamos hatókör, legfeljebb három iteráció — legfeljebb kilenc hívás ciklusonként. A `models.json` mért indoklása (`MA1`: Cursor Team-en a nevesített modell a kisebb API-keretből fogy, egy validálási ciklus kimerítheti) a teljes subagent-terhelésre szólt; ez ennek kis része.

## 3. Döntések

### Téma 1 — a gépi tábla cellái

- **`L20.1-D1` — `run-tests.py --lint`: a tábla minden sorának statikus ellenőrzése, futtatás nélkül.** Hatókör: minden sor, a `--phase` és a típus-szűrés **előtt**; mindkét tábla-forrásra (`plan`, `conventions`). Rétegek:
  - **biztos hibák:** backtick-maradvány a tokenekben (`G1`), önálló zárójel (`G2`), és POSIX-on `sh -n -c '<cella a strip_cell után>'` (`S1`; Windowson kimarad);
  - **heurisztikák (`shlex`, platformfüggetlen):** idézőjelen kívüli ékezetes szó (`G3`), stopszó (`zöld`, `kész`, `pl.`, `green`, `ready` — `G4`), prózai első token (`G5`);
  - a **meglévő statikus ellenőrzések** (EV5, EV7, TR5/c) is minden soron futnak — futtatáskor továbbra is csak a kiválasztottakon állítanak meg, de a lint mindet jelzi;
  - a **`;`-darabolás** `shlex`-alapú lesz (az idézőjelen belüli `;` nem vág), a futtatásnál is;
  - a cellák **`${VAR}` / `$VAR` hivatkozásainak** kigyűjtése (a `D4` bemenete);
  - a `--dry-run` az `Előfeltétel` és a `Takarítás` cellát is listázza;
  - **a pipe javítása (M3):** a `run-tests.py` `parse_matrix`-a a cellákat ugyanazzal a `split_cells`-szel bontja, mint az `analyze-gate-check.py` (`\|` nem cellahatár, `|`-ként kerül a parancsba) — egy közös modulban, hogy a kapu és a futtató ugyanazt lássa; a lint jelzi, ha egy sor cellaszáma eltér a fejlécétől (`G6`, biztos);
  - **a `G3` pontosítása (M2):** útvonalnak látszó token (`/` vagy fájlkiterjesztés) és idézőjeles szöveg nem számít; a régi recept-tábla (`cycle-30` minta) jelzései igazak, maradnak;
  - kimenet: sor + oszlop + szabály + javaslat („a magyarázat a táblán kívülre, az `E2E infrastruktúra` szakaszba való”); `exit 0` tiszta, `exit 1` hiba.
  - **Mérve (M2):** a biztos szabályok a `cycle-01` mind a 7 hibás celláját megfogják, a 84 tiszta cellán 0 jelzés.
- **`L20.1-D2` — hol fut, milyen súllyal, mit szabályoz.**
  - **Súlyosság (`Q2`, a Felhasználó döntése):** a `G1`, `G2`, `S1` `Must fix` az első naptól; a `G3`–`G5` `Suggested` — egy későbbi kör emeli `Must fix`-re, ha nem adtak hamis riasztást.
  - `analyze-gate-check.py` új szabálya **`PH2`** — a lint közös modulját hívja (nem subprocesst); célfázis `03b`. Lefut az `05` mechanikus kapujában és **minden fixer-visszatérés után** — így a fixer által beírt próza a hurkon belül, azonnal fennakad.
  - a `03b` kitöltési szabályai (`03b:327`), a lezárási kapu és a `quality-check-plan-test.md` új pontja: *„az `Előfeltétel`, `Parancs`, `Takarítás` cellában csak parancs áll (több parancs `;` / `&&` mentén); magyarázat, zárójeles megjegyzés, „zöld” jellegű szó a táblán kívülre”*; ugyanez a `fix-mode-plan.md`-be (ott keletkezett a hiba);
  - a `06` PH1 szakasza a futtatás előtt az összes sorra `--lint`; a `07` belépő kapuja `--lint`;
  - quick-flow: a `quick-flow.md` `spec-plan.md` kapuja és a `validate-quick-flow.md` belépője a `conventions.md` táblájára — egy hivatkozó mondat és a script-hívás (7/q, ≤ 445 sor);
  - `00-init-project.md`: a `conventions.md` projekt-szintű táblájának kitöltésekor ugyanez a lint.

### Téma 2 — a drift-modell (a Felhasználó döntése)

**Az elv:** a spec-nek és a tervnek komoly jóváhagyási kritériuma van; a jóváhagyás után egyetlen fázis sem küldheti vissza a felhasználót a `02`-be vagy a `03`-ba, mert az a ciklus elölről kezdését jelenti egy változás miatt. Ehelyett: **a mechanikus hiba helyben javul, a tartalmi változás jóváhagyott, sorszámozott drift**, és a fázis, amelyik felfedezte, végigviszi.

- **`L20.1-D13` — a határ: mechanikus vagy tartalmi.**
  - **Mechanikus** az a változás, amely nem módosítja, hogy mit kell a ciklusnak teljesítenie, mit tesztelünk, és mi az elvárt eredmény: hiányzó `DoD-NN` azonosító, rossz kereszthivatkozás-tábla, elírás, a futtatási tábla cellája, két dokumentum eltérésének feloldása a már jóváhagyott érték javára. **Bárhol, kérdés nélkül javítható** — az `05`-ben, a `07`-ben (a javító körben is), a `06`-ban. A `tasks.md` bármikor javítható, drift nélkül.
  - **Tartalmi** minden, ami egy `DoD` értelmét, egy forgatókönyv elvárt eredményét, a hatókört vagy a megfigyelhető viselkedést változtatja: valami nem valósítható meg úgy, ahogy kitaláltuk; valami kimaradt; új igény a ciklushoz. Ez **drift**.
  - **A határt gép őrzi, nem csak az ágens:** a `contract-guard.py` új ellenőrzése — ha a javítás után egy `DoD`-sor szövege, egy `TS-NN` elvárt eredménye, vagy a futtatási tábla tartalmi oszlopa (teszt-szelektor, `Kategória`, `Típus`, `Környezet`, `Fázis`, `Eredményfájl`, `Formátum`) változott, a javítás nem mechanikus → visszaáll, és a drift útja jön. A `write-scope-check.py` validálási módja ehhez a `plan.md`/`spec.md` **és a `tasks.md`** írását engedi (ma mindhárom tiltott, `validate-loop.md:114`), a tartalmat a `contract-guard` őrzi (a mai teljes tiltás helyett); a `06`-ban ugyanez a pár (írási engedély + `contract-guard`) fut, ha a `06` mechanikusan javít a terven vagy a spec-en.
  - **A `contract-guard.py` bővítése (M4):** a `classify` megismeri a `plan.md`-t; a `plan.md`-re és a `spec.md`-re a sor-diff mellé **szerkezeti összevetés** jön: a régi (`git show <alap>:…`) és az új állapotot ugyanazok a parserek bontják, mint a kapukat (`parse_matrix` a táblára, `parse_ts_blocks` + `_ts_step_rows` a forgatókönyvekre, a `DoD`-kulcs a spec-re) — a parsereket közös modulba kell emelni, nem másolni. Összevetés: a tábla sorai `Kategória` + `Fázis` szerint párosítva, a tartalmi oszlopok és a `Parancs` szelektor-tokenjei (`-k`, `--tests`, `--grep`, a tesztfájl útvonala) egyezzenek; a `TS-NN` blokkok azonosító szerint párosítva, az elvárt-eredmény oszlop egyezzen; a `DoD`-sorok a mai szabály szerint. **Kivétel:** az a `DoD-NN`, `TS-NN` vagy táblasor, amelyet egy `jóváhagyva` / `bedolgozva` állapotú drift-fájl tételesen megnevez — a drift a jóváhagyott tartalmi változás, a `contract-guard` csak a meg nem nevezettet jelzi.
  - Ezzel a mai 4. nem javítható eset (`validate-loop.md:73`, *„a hiba a tervben vagy a spec-ben van”*) megszűnik mint megállás: mechanikus → javítás; tartalmi → drift.
- **`L20.1-D14` — ki hoz létre driftet (`Q8`):** a **`06`**, a **`07`** és a **PR köre**. Az **`05` nem**: még a tervezés része, a mai formájában közvetlenül írja a dokumentumokat (a tartalmi kérdést `Knn`-ként a felhasználó elé teszi) — `Q7`. A segédparancsok (`as-report-bug`, `as-synchronize-cycle`) nem. Ha a felhasználó egy jóváhagyott dokumentumra a `02`/`03`-at indítja újra, az is driftet hoz létre (`D18`). A **PR körében** nincs, aki jóváhagyjon: ott a validálás megírja a drift-javaslatot, és emberi döntésre megáll (a mai `exit 2`, a „menj vissza” helyett kész javaslattal).
- **`L20.1-D15` — fájlok, sorszám, életciklus.**
  - **A sorszám ciklusszintű, és egy változást azonosít**, nem egy fájlt: `drift-01` … `drift-99`. Fájlok: `spec-drift-NN.md`, `plan-drift-NN.md` a ciklus mappájában, és a `tasks.md` végén a `## drift-NN` szekció. Egy drift nem kell, hogy mindhármat érintse; a sorszám akkor is közös.
  - **A láncot nyitó fájl** (amelyik elsőként készül — a spec-drift, vagy ha a spec nem érintett, a plan-drift) fejlécében kötelező: `Érintett dokumentumok: spec · plan: nem érintett — <miért> · tasks`. A lánc akkor zárul, amikor minden érintett rész `bedolgozva`; a „nem érintett” részhez az indoklás elég.
  - **Kötelező ok-kategória:** `nem megvalósítható` · `kimaradt` · `új igény`. Az `új igény`-hez indoklás kell, miért nem várhat a következő ciklusig — az ágens alapajánlása a következő ciklus (a vibe-coding jellegű bővítés minimalizálása). A **`DoD`-gyengítést** (elhagyás, lazítás) a fájl külön, kiemelt sorban mondja ki — a jóváhagyás itt a teszt-csalás elleni védelem, ezért látszania kell.
  - **Életciklus:** `jóváhagyásra vár` → `jóváhagyva` → `bedolgozva`, vagy `elvetve`. A `jóváhagyva` köztes állapot a megszakadás miatt kell: a döntés megvan, a beépítés maradt el → a következő indulás nem kérdez újra, befejezi. Az `elvetve` drift fájlja és sorszáma megmarad (semmit nem törlünk).
  - **Sorrend:** spec → plan → tasks; a `plan-drift-NN` a `spec-drift-NN` beépítése után készül (a terv a módosított spec-ből indul), a task-szekció a plan-drift után. Minden részt a felhasználó **sorban** hagy jóvá.
  - **Beépítés a helyére (a dokumentum marad az igazságforrás):** jóváhagyás után a változás az eredeti szakaszba kerül `(drift-NN)` jelöléssel; a dokumentum **végén** egy `Módosítások` napló kap sort (sorszám, ok-kategória, mi változott, ki és mikor hagyta jóvá, a drift-fájl). A státusz `Jóváhagyva` marad. Így a `run-tests.py`, a `test-runner`, a `dod-check.py` és az `analyze-gate-check.py` változatlanul a friss állapotot olvassa — a drift-fájlok összefésülését egyik scriptnek sem kell megtanulnia.
- **`L20.1-D16` — kapuk és a `07` végigvitele.**
  - **Nincs futás függő drifttel:** a `06`, a `07`, a `08` és a ciklusvég nem indul, amíg van `jóváhagyásra vár` vagy `jóváhagyva` állapotú drift (a driftet nyitó fázis maga megáll a jóváhagyásig); a `cycle-status` külön sorban mutatja.
  - **A drift-állapot gépi ellenőrzése — új `drift-check.py` (`Q14`, a Felhasználó döntése):** megmondja, van-e függő drift (`jóváhagyásra vár` / `jóváhagyva`), és hogy a `bedolgozva` állapotú drift minden tétele megjelenik-e a dokumentumban `(drift-NN)` jelöléssel, napló-sorral a végén; a lánc teljességét is nézi (az `Érintett dokumentumok` sor minden érintett része megvan-e). Hívja: a `06`, a `07` (indulás és minden beépítés után), a `08`, a ciklusvég és a `cycle-status`; a parsereket a közös modulból veszi. A célprojektbe települ.
  - **A `07` végigviszi a driftet:** jóváhagyás után a `tasks.md` `drift-NN` szekcióját az **`implement-fixer`** végzi (a `06` javító módja, ahogy ma a hurok javításait) — a `06`-ra nem megy vissza —, utána új validálási kör indul, a sikeres validálásig.
  - **A számláló (`Q9`):** a drift után a javítási kísérletek számlálója **újraindul** (új a szerződés); egy ciklusban legfeljebb **három** drift keletkezhet a `07`-ben — a negyedik szükségessége azt jelenti, hogy a ciklus nem konvergál: megállás, a felhasználó dönt.
  - A `validation-failure-input.md` és a „menj vissza a `03b`-be” út a `failed-validation-NN.md`-ből **megszűnik**; a hibaleírás csak a valódi megállást (külső ok, nem konvergál, CI-ben a jóváhagyás hiánya) írja le.
- **`L20.1-D3`, `D6`, `D11` — beolvadt.** A `D3` (a validálás saját sávja a táblacellára) a mechanikus javítás része lett (`D13`); a `D6` (a `06` tervtől eltérése) a drift: a `06` tartalmi eltérésnél driftet nyújt be, mechanikus eltérést javít, és **nem ír** `*-input-from-prev.md`-t (a mai szabály marad, a `06` szövegében is kimondva); a `D11` (a rövid út ajánlása) tárgytalan, mert nincs visszaküldés.
- **Quick-flow (`Q10`, a Felhasználó döntése): nincs drift.** A quick-flow a nagyobb szabadság útja: a validálás közvetlenül módosíthatja a `spec-plan.md`-t, a változás a gitben és a validálási riportban látszik. **Ami marad:** a `contract-guard.py` a tesztek és az elvárások csendes gyengítését ott is jelzi; ha a gyengítés szándékos, a felhasználó egy mondata elég hozzá, külön fájl nélkül.

### Téma 3 — környezeti előfeltételek

- **`L20.1-D4` — `secrets/` + verzió a parancsban (`Q3`, a Felhasználó döntése; új `conventions.md`-szakasz nem kell).**
  - a `run-tests.py` induláskor hívja a `load_secrets()`-t (a `list18` mintája: az env var nyer, csak a név íródik ki);
  - a `--lint` által kigyűjtött `${VAR}`-ok közül ami se a környezetben, se a `secrets/`-ben nincs, az a `07` belépőjénél **megállás a kör előtt**, név szerint (nem a kategória két másodperces bukása); a `03b`/`05` idején csak lista (tervezéskor a titok még nem kell);
  - **eszköz-verzió:** a `03b` és a `00` szabálya — a verziófüggő CLI parancsa rögzíti a főverziót (`npx allure@3 …`, nem `npx allure …`); a `00` a riport-parancsot egyszer próbaként lefuttatja (`--version` vagy üres bemeneten), mielőtt a `conventions.md`-be írja.

### Téma 4 — a közös teszt-infrastruktúra

- **`L20.1-D5` — a `[local]`/`[remote]` címkéhez tartozó infrastruktúra a terv része.**
  - `03b`: ha a terv bármely `TS-NN`-je `[local]`/`[remote]` címkét visel, és a repóban nincs a markert regisztráló, a közös REST-naplózó fixture-t adó fájl (a projekt teszt-keretrendszere szerint: pytest `conftest.py` + marker-regisztráció, Playwright fixture/tag stb.), akkor **kötelező egy teszt-artefaktum `[P-…]` szekció** rá, TA1-adatlappal; a `quality-check-plan-test.md` EV8-pontja kiegészül;
  - `06` RL1/RL2: a jelölés előtt ellenőrzi, hogy a közös infrastruktúra létezik; ha nem, és a terv sem írja elő → **drift** (`kimaradt`), nem modul-lokális másolat és nem csendes létrehozás;
  - **nincs új kapu** (a marker-regisztráció keretrendszerenként más; a `07` RL2 kapuja a következményt már méri) — az `analizis1.md` 4.4 elvetve; a „test-conventions szerint” hivatkozások a fájl hiányát már kezelik (`03b:216` guard) — a 4.5 elvetve.

### Téma 5 — a következő ciklusnak szóló információ

- **`L20.1-D17` — azonnal a roadmapba (`Q12`, a Felhasználó döntése).** Ha egy fázis (tervezés, `06`, `07`) olyan információt talál, amely egy későbbi ciklusnak kell — vagy egy tételt a következő ciklusra halasztunk —, azonnal a roadmap célciklus-bejegyzésébe írja, **`Input from prev cycle`** alcím alá, **csak hozzáfűzéssel**, a forrás-ciklus és -fázis megnevezésével.
  - **Az írási határ bővül:** a `write-scope-check.py` a roadmapban a saját soron kívül egy másik ciklus bejegyzésének csak az `Input from prev cycle` alszakaszát engedi, csak hozzáfűzést;
  - **ha a célciklus még nincs a roadmapban**, a tétel a roadmap végén az **`Input for future cycles`** szakaszba kerül, és az `as-add-cycles` osztja be, amikor a ciklust felveszi;
  - a `later-cycles-input.md` **megszűnik** (`shared-*/input-from-prev.md` 5. szabálya, a `01` olvasása átirányítva a roadmapra);
  - a párhuzamos ciklusok roadmap-ütközése (a `jegyzet.md` külön tétele) nem itt oldódik meg; hozzáfűzéses írásnál a merge-ütközés kézzel könnyen feloldható.

### Téma 6 — értékdrift és ellenőrizetlen állítás

- **`L20.1-D7` — a fixer a lecserélt értéket a teljes dokumentumban keresi.** A `fixer-discipline.md` új pontja (`FD7`): konkrét érték (azonosító, verzió, image, port, útvonal, URL) cseréjekor a régi értéket a ciklus mindhárom tervezési dokumentumában megkeresi, és minden előfordulást javít vagy jelent; a visszatérési összefoglaló kap egy `csere:` mezőt (`régi => új`, találatszám). Az orchestrátor a `csere:` párokra `grep`-et futtat a tétel lezárása előtt. Az `analyzer.md` `MK2` bizonyítéka a teljes előfordulás-listát kéri. Az `analizis2.md` `CV1` kapuja **elvetve** (heurisztikus családképzés; a fixer-szabály + a `grep` olcsóbban megfogja).
- **`L20.1-D8` — keretrendszer-viselkedésről szóló állítás bizonyíték nélkül nem `Must fix`.** Az `analyzer.md` „nem `Must fix`” listája kiegészül: egy külső könyvtár/keretrendszer alapértelmezett viselkedéséről szóló állítás, amelyet a repó (teszt, konfiguráció, dokumentáció) nem támaszt alá, legfeljebb `Suggested`, és a riport kimondja, hogy feltételezés.

### Téma 7 — újrafutások

- **`L20.1-D9` — az `05` észreveszi, hogy egy lezárt futás után indul újra.** A „Folytatás” 2. ágában: ha a `spec.md` / `plan.md` / `tasks.md` a lezáró commit (`cycle-NN: 05-analyze`) **óta változott** (git), az nem „tovább a 06-ra”, hanem **új futás**: a meglévő `analyze/` tartalma az `analyze/archive/run-NN/`-be kerül (`git mv`), friss riport indul, a fejlécben az előző futás hivatkozásával. Ha nem változott, marad a mai ág. Ugyanez a `FAIL` ágra, megerősítés nélkül. **A mérés (M1) után módosítva:** az új futás a **mechanikus kaput a teljes ciklusra** futtatja, az `analyzer`-t viszont **a lezáró commit óta változott szakaszokra** szűkíti (a meglévő hatókör-szeletelés bemenete a `git diff` által érintett `[P-…]` / `TS-NN` / `DoD-NN` blokkok); a teljes újradiagnózis csak akkor fut, ha a változás a dokumentum nagyobb részét érinti. *(A Felhasználó döntése, `Q13`.)*
- **`L20.1-D10` — a korlát elérése tiszta záró ellenőrzéssel `PASS` lehet.** Ha a `max X` elérésekor nincs nyitott `Must fix`, és csak a felhasználó által kért `Suggested` javítás maradt újraelemzés nélkül: mechanikus kapu + az `analyzer` a `git diff`-re szűkítve; tiszta → `PASS`, új `Must fix` → `FAIL` marad.
- **`L20.1-D18` — a `02`/`03` jóváhagyott dokumentumon: driftre irányít (`Q5`, a Felhasználó döntése).** Ha a `02`, `03a` vagy `03b` egy már jóváhagyott dokumentumra indul újra, a skill a státuszból és a ciklus állásából (lezárt `05`, futott `06`) felismeri: ha a ciklus az `05` lezárása után tart, **nem írja át** a dokumentumot, hanem felajánlja, hogy a változásból drift legyen (a drift létrehozója ilyenkor a felhasználó kérése, a `D15` szabályaival); az `05` lezárása előtt célzottan módosíthat, de nem írja újra elölről. Mérve (M1): a `cycle-01` `03b` újrafutása (`6f3693a`) célzott volt (3 sor) — a célzott módosítás a helyes minta az `05` lezárása előtti ágra.

### Téma 8 — kisebb javaslatok

- **`L20.1-D12`.**
  - *platform-mappák a `.gitignore`-ba* (`analizis2.md` 6.8): **elvetve** — a csapatok verziókezelik a `.claude/`, `.github/` mappát; a hurok közben megjelenő idegen fájlra a megállás helyes, és van `--keep`;
  - *az `analyzer` modellje Cursoron* (`Q6`, a Felhasználó döntése): **rögzített erős modell**, `auto` helyett. Az azonosítót a `cursor-agent --list-models` kimenetéből kell **mérni** (érvénytelen azonosítónál a Cursor csendben mást választ); a `models.json` `cursor` blokkja és a `docs/*/model-selection.md` Cursor-szakasza ennek megfelelően; a telepítő a telepítés után ellenőrzi, hogy az azonosító a listában van, és ha nincs, hangosan figyelmeztet. **Mérve (M5):** a cél a `claude-opus-5-5-high` (a `models.json` `cursor.deep_reasoning_agent.model`, `effort: null`, mert a Cursorban az effort az azonosító része). A szintre csak az `analyzer` tartozik, így a kérdés, hogy „csak az `analyzer` vagy a szint”, tárgytalan. Az `MA1` indoklás a `models.json`-ban kiegészül: a többi szint marad `auto`, a nevesített modell csak az `05` legfeljebb kilenc elemző hívását terheli. Ha az API-keret elfogy, a Cursor a subagentet nem indítja el — ez az „ismeretlen subagent” ág (`shared/subagent-missing.md`): megállás, nem csendes pótlás; a telepítő a `cursor-agent --list-models` kimenetével ellenőrzi az azonosítót, ha a CLI elérhető;
  - *`Modell:` sor a riportok fejlécében* (11.4/1, 3): **halasztva** — a skill a saját modelljét a legtöbb platformon nem látja megbízhatóan;
  - *a `00` `conventions.md`-jébe pytest-konfiguráció helye* (`analizis1.md` 4.3): **elvetve** — a `D5` a terv szintjén, keretrendszer-függetlenül megoldja.

### Téma 9 — Sonar és biztonsági ellenőrzések (a Felhasználó döntése)

**Az elv:** a Sonar-kérdéseket az `00` tisztázza, interjúval, egyszer; utána egyetlen fázis sem kérdez rá, hanem a `conventions.md` alapján automatikusan fut. Nem lehet olyan projekt, amelynek a `conventions.md`-je nem mondja meg, hogyan érhető el a Sonar; ha nincs központi szerver, a helyi konténer indul magától. Sonar nélkül csak a felhasználó kifejezett utasítására fut a projekt.

**Mérve (2026-10-06):**
- **Az `00`-ban nincs Sonar-interjú.** A Sonar csak példa a statikus ellenőrzések kérdésében (`lang/hu/00-init-project.md`, `statikus-ellenorzes-kerdes`), a sablon szakasza kihagyható (*„Hagyd ki ezt a szekciót, ha a projekt nem használ SonarQube-ot”*), a `Sonar mode` csak akkor kötelező, ha a szakasz létezik.
- **A flowx Java projektben** a szakasz az `00` után `Sonar mode` sor nélkül állt (`251ad07`); a mezőt a `09` írta be (`e5f7d53`). A scanner a tokenes parancsot kapta (`-Dsonar.token=${SONAR_TOKEN}`), a `secrets/`-ben csak a `README.md` volt, és a token nélküli helyi út (A) nem lett kiválasztva — ezért bukott a `07` 2. köre.
- **A helyi szervert semmi nem indítja.** Az indító `podman run` csak leírás a `conventions.md`-ben; a `sonar_common.py` az `api/system/status`-t lekérdezi, indítani nem tud.
- **A Sonar a gépi tesztfuttatási táblába is bekerült:** a `03b` a `coverage` sorba írta a `./gradlew sonar … ${SONAR_TOKEN}` parancsot és egy saját riport-generátort — a Sonar így két úton futott. Ezt ma semmi nem tiltja.
- **A projekt-specifikus beállítások** (`build.gradle` `sonar { }`: projekt-kulcs, a JaCoCo XML útvonala) nincsenek a `conventions.md`-ben, és az sem, hogy ott élnek.
- **A Sonar a `06`-ban is futott — nem a keret szabálya szerint.** A `06` statikus ellenőrzést és Sonart nem futtat (a skill nem is említi; csak a javító módja ismeri a `07` bukott Sonar-tételeit). A flowx `06`-ban viszont az `imp-decision.md` szerint („generate_sonar_report.py — átállítás a Java projektre (felhasználói kérés, task nélkül)”): az `00` a Node-változatból örökölt, saját `test/test-tools/generate_sonar_report.py`-t a `conventions.md` riport-táblájába vette fel (`Kódminőség | SonarQube | …`), a `03b` ebből a validálási `coverage` sorba tette; a script a régi repóra volt bedrótozva (abszolút útvonal, régi projekt-kulcs, beégetett tartalék token), és a `06` a felhasználó kérésére átírta, majd kipróbálta — Sonar-elemzés, token a helyi szerver `admin` felhasználójával generálva. Mivel a `conventions.md`-ben nem volt `Sonar mode` és token-döntés, az ágens itt kérdezett rá először. A keret a Sonar-riportot maga adja (`sonar-gate.py --out … sonar-report.md`) — a projekt-saját generátor ennek a párhuzamos, kézzel karbantartott másolata.
- A további szkennerekhez a `## Statikus és biztonsági ellenőrzések` tábla ma is nyitott (bármennyi sor), de az ítélet csak a kilépő kód: nincs súlyossági küszöb, a javító ágens a nyers naplót kapja.

- **`L20.1-D19` — kötelező Sonar-interjú az `00`-ban.** Saját kérdéssor a teszt-futtatás után, a statikus ellenőrzések előtt: (1) van-e központi Sonar — URL, a token env-változójának neve, a projekt-kulcs képzése; (2) hol élnek a scanner-beállítások (`build.gradle` `sonar { }`, `sonar-project.properties`, `pom.xml`, a scanner-parancs kapcsolói); (3) speciális beállítások: kizárások, lefedettségi riport útvonala, Quality Gate / profil, nyelvi beállítások — **mind a `conventions.md`-be kerül**, a forrásfájl megnevezésével. A szakasz **nem hagyható ki**: a sablon „hagyd ki” mondata megszűnik; az `00` lezáró ellenőrzése és egy gépi kapu (a `static-checks.py` / `sonar_common.py` `read_mode` szigorítása: hiányzó szakasz vagy `Sonar mode` → hiba az `00` kapujában) nézi.
- **`L20.1-D20` — a mód és a Sonar nélküli futás (`Q15`).** `central` (az interjú adja) · `local` (**ha nincs központi szerver, ez az alap**, kérdés nélkül) · `none` — **csak a felhasználó kifejezett utasítására**; a `conventions.md` rögzíti, ki és mikor mondta ki (`Sonar mode: none — <a felhasználó utasítása, dátum>`), az `00` nem ajánlja fel alapként. A `local` alapja a **token nélküli** (A) út: a scanner-parancs nem kap `-Dsonar.token`-t, `${SONAR_TOKEN}` nem kell. A tokenes (B) út csak akkor, ha a helyi szervert a felhasználó kifejezetten tokennel kéri.
- **`L20.1-D21` — automatikus indítás.** A `static-checks.py` a `sonar` sor előtt `local` módban megnézi a szervert (`api/system/status`); ha nem fut, **kérdés nélkül elindítja** a `conventions.md` indító parancsával (meglévő, leállt konténer → `podman start`), megvárja az `UP`-ot, és a friss szerveren beállítja a token nélküli hozzáférést (a sablon (A) lépései, egy helyen, scriptben — nem az ágens kézi lépéseként). Ha a konténer-futtató (podman / docker) hiányzik vagy az indítás nem sikerül: `exit 4` (környezeti hiba), a hibaüzenet megnevezi az okot. Ugyanez fut a `07`-ben, a quick-flow validálásában és — ha a `conventions.md` engedi — a PR körében; a `06`-ban nem, mert a Sonar sora csak `validate` fázisú (`D24`).
- **`L20.1-D22` — a PR köre központi Sonar nélkül (`Q16`).** A `Sonar in CI` mezőt a `static-checks.py` olvassa a PR körében (a `ci-run-review-merge.sh` / a `09a` útja). Az `00` központosított SDD-nél, ha nincs központi Sonar, megkérdezi: *„A PR körében indítson-e a CI Sonar-konténert?”* — a válasz a `conventions.md`-be kerül (`Sonar in CI: container` / `none`). A CI-ben nincs, akitől kérdezni lehetne, ezért **ha a mező hiányzik**, a PR köre nem találgat: megáll, emberi döntést kér (`exit 2`), a hibaleírás megnevezi a mezőt. A `centralized-ci.md` leírja a konténer feltételeit a futtatón (podman/docker-in-docker, hálózat).
- **`L20.1-D23` — a Sonar csak a statikus ellenőrzések útján; további szkennerek SARIF-küszöbbel (`Q17`).**
  - a `03b` szabálya: a gépi tesztfuttatási táblába nem kerül Sonar-parancs és Sonar-riport generálás (az a `static-checks.py` + `sonar-gate.py` dolga); a cella-ellenőrzés (`D1`) `sonar` / `sonar-scanner` tokenre jelez;
  - **a Sonar-riportot csak a `sonar-gate.py` állítja elő:** a `conventions.md` riport-táblájába nem kerül saját Sonar-riport generátor; ha az `00` a projektben ilyen scriptet talál (pl. egy örökölt `generate_sonar_report.py`), rákérdez a kivezetésére, és a riport-tábla `Kódminőség` sora a `sonar-gate.py --out` kimenetére mutat;
  - **az `00` kérdez a további biztonsági eszközökre** — a Sonar-interjú után, a projekt stackje szerint ajánlott, választható listával: függőség-sebezhetőség (`npm audit`, OWASP Dependency-Check, `trivy fs`), SAST (`semgrep`), titok-szkenner (`gitleaks`), konténer-image (`trivy image`); a parancs szó szerint, lehetőleg konténerből (`podman run --rm …`), hogy ne kelljen telepíteni;
  - **SARIF-alapú ítélet:** a `Bukás` oszlop új alakja `sarif: <fájl> ≥ <súlyosság>` (pl. `sarif: {round}/semgrep.sarif ≥ high`). A `static-checks.py` a SARIF-ot feldolgozza: a küszöb feletti találat a kör bukott eleme, **tételenként** (szabály, fájl:sor, súlyosság) a javító ágensnek, ahogy a `sonar-gate.py` `BLOCKER`/`CRITICAL`/`MAJOR` listája; a küszöb alatti csak a riportba. SARIF nélküli eszköznél marad a `kilépő kód ≠ 0`. A súlyosság-leképezés (SARIF `level` / `security-severity`) a scriptben, egy helyen.

- **`L20.1-D24` — a `06` végén a gyors statikus ellenőrzések is futnak (`Q18`, a Felhasználó döntése).** A `## Statikus és biztonsági ellenőrzések` tábla új, negyedik oszlopot kap: **`Fázis`** (`implement`, `validate`, vesszős felsorolás — a gépi tesztfuttatási tábla PH1 mintájára, kimondott értékkel). `implement` csak gyors, szerver nélküli ellenőrzés lehet (lint, típus-ellenőrzés, gyors titok-szkenner); a `sonar` sor és a nehéz szkennerek (függőség-adatbázist letöltő, image-szkenner) csak `validate`. A `static-checks.py` kap egy `--phase implement|validate` kapcsolót; a `sonar-gate` sor `implement` értékét hibaként jelzi. A **régi, háromoszlopos tábla** minden sora `validate` (visszafelé kompatibilis, figyelmeztetéssel), az `00` sablonja és interjúja már négy oszlopot ír. A `06` a fázis végén, a PH1 tesztek után `--phase implement`-tel futtatja; a bukást **maga javítja** (a saját kódja), ahogy a PH1 tesztbukást, a napló a `test-report/implement/` mappába kerül. Quick-flow: az implementálás végén ugyanez, egy mondattal (7/q).

### Téma 10 — fázis-záró commit: automatikus, kérdés nélkül (a Felhasználó döntése)

**Az elv (`Q19`):** minden fázis a végén commitol, és **nem kérdez rá**. A fázis lezárásának jóváhagyása (vagy a determinisztikus `PASS`) magában foglalja a commit jóváhagyását. Ez a `jegyzet.md` „auto commitok minden fázis után” tétele is.

**Mérve (2026-10-06):**
- **A szabály ma is ez**, de csak egy részen: a `shared-*/phase-commit.md` kimondja (*„Ne kérj külön engedélyt a commitra: a fázis lezárásának megerősítése magában foglalja a commit jóváhagyását”*), és a `02`, `03a`, `03b`, `04`, `05`, `07`, `manual-test-plan` emeli be. Az `00`, `01`, `06` (taskonként, IM2), `08`, `09*` és a quick-flow saját commit-lépéssel zár — ezekben a „ne kérdezz” mondat nincs kimondva.
- **A gyakorlatban mégis kérdez — két forrás:**
  1. **a fázis eleji munkafa-ellenőrzés:** a `02`, `03a`, `06`, `07`, `08`, `09`, `09a` indulásakor commitálatlan változásnál a skill listáz és kérdez (*„commitáljam-e most, vagy folytassam?”*; a `06`-ban `lang/*/06-implement.md#commit-kerdes`: *„Commitáljam ezeket most?”*) — ha egy korábbi fázis commitálatlanul hagyott valamit, ez minden fázis elején előjön;
  2. **a platform alapszabálya:** a Claude Code alaputasítása szerint commitolni csak a felhasználó kérésére szabad (más platformokon is gyakori ilyen alapbeállítás); a skill „ne kérdezz” mondata ezzel ütközik, és a modell néha a platformnak enged.
- **A telepítő nem ír projekt-szintű utasításfájlt** (`CLAUDE.md`, `AGENTS.md`, `.github/copilot-instructions.md`, `GEMINI.md` — az `install-helper.py`-ban nincs ilyen), így a platform szabályát ma semmi nem írja felül a skillen kívül.

- **`L20.1-D25` — egy szabály, minden fázisban.** A `phase-commit.md` „ne kérj engedélyt” szabálya kiemelve egy rövid, közös mondatba, amelyet **minden** commitoló skill beemel: az `00`, `01`, `06` (a taskonkénti és a fázis-záró commit), `08`, `09`, `09a`, `09b`, quick-flow, `validate-quick-flow`, `report-bug`, `synchronize-cycle`, `manual-test-plan`. A szöveg kimondja, **miért** nem kell kérdezni: *a fázis lezárásának jóváhagyása a commit jóváhagyása; a commit nélküli fázis nincs lezárva.* Kivétel csak a `main`-en állás (STOP, ahogy ma) és a no-VCS projekt.
- **`L20.1-D26` — a platform alapszabályának felülírása, kimondva.**
  - a közös mondat megnevezi az ütközést: *„Ha a platformod alapszabálya szerint csak kérésre commitolhatsz: a keret telepítése és a fázis jóváhagyása a felhasználó kifejezett kérése a fázis-záró commitra.”*;
  - a telepítő a platform projekt-szintű utasításfájljába (`CLAUDE.md` · `AGENTS.md` · `.github/copilot-instructions.md` · `GEMINI.md` — platformonként mérendő, melyiket olvassa) egy **jelölt, rövid blokkot** ír (`<!-- ale-spec:begin -->` … `<!-- ale-spec:end -->`) ugyanezzel a mondattal; meglévő fájlnál csak a blokkot cseréli, a felhasználó szövegéhez nem nyúl; az eltávolítás a blokkot veszi ki;
  - **mérendő platformonként** (élő próba): a skill-szöveg önmagában elég-e, vagy az utasításfájl is kell; ha a skill elég, az utasításfájl kimarad (kevesebb beavatkozás a projektbe).
- **`L20.1-D27` — a fázis eleji munkafa-ellenőrzés szűkítése.** Indításkor:
  - ha a commitálatlan változás **a ciklus mappáján belül** van, és a ciklus egy korábbi fázisáé (megszakadt fázis, generált `cycle-status.md`): **kérdés nélkül** commitolja `cycle-NN: <az előző fázis tagje>`-gel — a fázishatár tisztasága ezt kívánja, és a változás a ciklusé;
  - ha a változás **a ciklus mappáján kívül** van (a felhasználó saját munkája, idegen fájl): marad a kérdés — ez nem a fázis munkája, és egy idegen változás automatikus commitja a felhasználó munkáját keverné a ciklusba;
  - a `06`-ban a forrásfa változása (egy megszakadt task félkész kódja) a megszakadás-folytatás szabályai szerint megy (az `imp-decision.md` félbehagyott-tétele), nem a commit-kérdéssel.

### Téma 11 — a távoli deploy és dev-teszt életciklusa (a Felhasználó döntése; PR nélküli út)

**Az elv:** a helyi CI/CD-s (PR nélküli) projektben az `00` interjúja alapján a `conventions.md`-be bekerül, hogy a `09-merge-deploy-test`-ben **lesz** távoli deploy és dev-teszt — de a projekt elején ennek részletei még nem ismertek, ezért a szakasz **„under construction”**. A telepítőt (manifestek, `deploy.sh`) jellemzően az első ciklusok egyike építi meg, a ciklusban kitelepít és a távoli dev-teszttel igazolja magát; ekkor kerül a `conventions.md`-be, pontosan mit kell deploykor tenni, és mely e2e tesztek futnak ezután minden ciklusvégen. A `jegyzet.md` két tétele is ez.

**Mérve (2026-10-06):**
- A deploy-szakasznak (`## Deploy a teszt-környezetre`) **két állapota** van: valós `Build és deploy parancs`, vagy `—` = „ebben a projektben nincs deploy” (`lang/hu/00-init-project.md` sablon és `deploy-kerdes`: *„Ha nincs ilyen, mondd ki: akkor a ciklus … beolvad, dev-teszt nélkül.”*). A `09-merge-deploy-test` (`:170`) valós parancsnál telepít, különben kihagyja; az `00` 9.b kapuja ezt a kettőt fogadja el. **Harmadik („lesz, de még épül”) állapot nincs.**
- **A flowx `cycle-01`-ben** az `00` már az induláskor konkrét deploy-parancsot írt a szakaszba (`bash docker/build-dev-java.sh {version} && bash openshift/deploy-java.sh …`, `251ad07`), miközben a telepítő scripteket éppen a `cycle-01`-nek kellett kijavítania és beépítenie (`plan-input-from-prev.md` `I01`). A `conventions.md` így működőnek állított egy deployt, amely még nem létezett; a ciklus után a szakasz **változatlan** maradt (`e5f7d53`) — senki nem igazította ahhoz, ami ténylegesen elkészült.
- **Projekt-szintű dev-teszt készlet nincs:** a `09` a ciklus saját tervének `dev-test` sorait futtatja (a quick-flow a `conventions.md` projekt-szintű táblájáét); egy későbbi ciklus `09`-e, amelynek terve nem ír `dev-test` sort, a telepítés után semmit nem futtat — a `09:227` ezt „terv-hiánynak” veszi és megáll.

- **`L20.1-D28` — harmadik állapot: `under construction`.** A deploy-szakasz új mezője: **`Deploy állapota:`** `kész` · `under construction` · `nincs` (a mai `—`). Az `00` interjúja PR nélküli úton megkérdezi: lesz-e távoli deploy és dev-teszt? Ha igen, de a részletek még nem ismertek → `under construction`, a szakaszban csak a cél-környezet (ha tudható), az engedélyezett célok, és ha ismert, melyik ciklus építi; **parancsot nem ír be**, amíg nincs. A `kész` állapot csak akkor írható, ha a parancs, a health-check és a visszaállító parancs valós. Az `00` 9.b kapuja és egy gépi ellenőrzés (`version-bump.py` / a `09` belépője, a mező olvasása egy helyen) mindhárom állapotot ismeri; a mező hiánya a régi projektekben: valós parancs → `kész`, `—` → `nincs`.
- **`L20.1-D29` — a `09-merge-deploy-test` `under construction` állapotban** kimondja, hogy a deploy még épül, a telepítést és a dev-tesztet kihagyja, és beolvaszt — a riportban `deploy: under construction`, nem `nincs deploy`. A `03b` ilyenkor `dev-test` fázisú sort csak abban a ciklusban írhat, amelyik a telepítőt építi (`D30`); máskor a kapu jelzi.
- **`L20.1-D30` — a telepítőt építő ciklus (`Q20`).** A ciklus terve kimondja, hogy a deployt építi (`03a`: a `[P-…]` szekciók a manifestekre, a `deploy.sh`-ra, és a **`conventions.md` deploy-szakaszára** — a „kapu-konfiguráció együtt mozog” szabály szerint). A **`06` tervezett taskként tölti ki** a szakaszt, `Deploy állapota: kész`-re állítva: hol a deploy script, mit csinál (minden alkalommal a teljes telepítést újrahúzza, vagy első telepítés után csak image-et cserél — projektfüggő, a `deploy.sh` dönti el, a szakasz leírja), a csomag-címke, a health-check, a rollout-időkorlát, a visszaállító parancs, a futó verzió lekérdezése. **Ugyanennek a ciklusnak a `09`-e már ezzel a szakasszal telepít** — a sikeres telepítés és a dev-teszt a szakasz bizonyítéka. Ha a `09` telepítése bukik, a hiba a ciklusé (a `09` mai bukás-ága), nem a szakaszé.
- **`L20.1-D31` — állandó dev-teszt készlet a `conventions.md` projekt-táblájában (`Q21`).** A telepítőt építő ciklus távoli e2e tesztjei közül azok, amelyek a telepítés sikerét igazolják (health, alap-végpontok, hitelesítés), a `conventions.md` projekt-szintű gépi táblájába kerülnek **`dev-test`** fázisú sorként — a `06` tervezett taskként, a `D30`-cal együtt. Minden későbbi `09` a telepítés után **ezeket és** a ciklus saját `dev-test` sorait futtatja (a `run-tests.py` két forrásból, egy körben; a `09:227` „nincs mit futtatni” ága csak akkor áll meg, ha mindkettő üres). A készlet bővítése egy későbbi ciklusban ugyanígy: tervezett módosítás a `conventions.md`-n.
- **PR-es út:** nincs deploy-lépés (a merge utáni telepítés a projekt CI/CD-jéé) — a téma csak a `PR submission: no` utat érinti; a `Deploy állapota` mező PR-es úton nem kötelező.
- **Quick-flow:** a `09` quick-flow ciklusban már ma is a projekt-táblából dolgozik; az `under construction` állapotot ugyanúgy kezeli (egy mondat, 7/q).

### 3.11 A másik út (quick-flow) és az ágens-szerződések — témánként (7/o, 7/6)

| téma | quick-flow | ágens-szerződés |
|---|---|---|
| 1. cella-ellenőrzés | igen: a `conventions.md` tábláján, egy mondat (`D2`) | a `plan-fixer` fix-módja kapja a cella-szabályt (`fix-mode-plan.md`) |
| 2. drift | nincs drift (`Q10`); a tesztgyengítés jelzése marad | az `implement-fixer` új bemenete: a `tasks.md` `drift-NN` szekciója — a kontraktusa (bemenet, `called_by` változatlan: `07`, `validate-quick-flow`) bővül |
| 3. `${VAR}`, eszköz-verzió | igen: a `run-tests.py` közös | — |
| 4. teszt-infrastruktúra | a quick-flow terve ugyanígy (egy mondat a `spec-plan.md` tesztelési szakaszához) | — |
| 5. roadmap | a quick-flow a saját roadmap-bejegyzését ma is írja; a `Input from prev cycle` írása ugyanúgy engedélyezett | — |
| 6. értékdrift | a quick-flow `analyzer`-hívására a `D8` automatikusan érvényes | az `analyzer` (`called_by`: `05`, `quick-flow`) és a három dokumentum-fixer |
| 7. újrafutás | — (a quick-flow egy kontextusban fut) | az `analyzer` új hatókör-alakja: a `git diff`-re szűkített szelet (`D9`, `D10`) |
| 9. Sonar, szkennerek | igen: a `static-checks.py` közös; a `06`-beli statikus lépés a quick-flow implementálásának végén is, egy mondattal | — |
| 10. commit | igen: a közös mondat a `quick-flow` és a `validate-quick-flow` skillbe | — |
| 11. deploy | igen: az `under construction` a quick-flow `09`-ében ugyanúgy, egy mondattal | — |

**Új mezők és állapotok nyelve:** minden új mező, állapot és oszlopnév — a drift-állapotok (`jóváhagyásra vár`, `jóváhagyva`, `bedolgozva`, `elvetve`), az `Érintett dokumentumok`, a `Módosítások` napló, a `Deploy állapota` és értékei, a `Sonar in CI`, a statikus tábla `Fázis` oszlopa, az `Input from prev cycle` / `Input for future cycles` — a `lang/status-keys.json`-ba kerül HU+EN kulccsal, és a scriptek kulcson át olvassák (a `lang-parity-check.py --strict` őrzi).

### 3.12 Ágens-javaslatok — jóváhagyva (2026-10-06)

A Felhasználó egyenként jóváhagyta, a javasolt formában: `D5` (közös teszt-infrastruktúra a tervben, a `06` hiánynál driftet nyújt be, új kapu nélkül), `D7` (a fixer a régi értéket mindhárom dokumentumban keresi, `csere:` + `grep`; a `CV1` kapu elvetve), `D8` (bizonyíték nélküli keretrendszer-állítás legfeljebb `Suggested`), `D10` (a korlátnál tiszta záró ellenőrzés → `PASS`), `D12` (a `.gitignore` és a pytest-konfiguráció helye elvetve, a `Modell:` sor halasztva), `D16` (a `07` driftjének taskjait az `implement-fixer` végzi, a `07`-ből), `D27` (a ciklus mappáján kívüli változásra marad a kérdés).

### 3.13 A drift-fájlok formátuma (a `drift-check.py`, a `contract-guard.py` és a skillek közös szerződése)

A formátum azért kötött, mert **gép olvassa**: a `drift-check.py` az állapotot, a láncot és a beépítést, a `contract-guard.py` a megnevezett azonosítókat. A mezőnevek és az állapot-értékek a `lang/status-keys.json` kulcsain át íródnak és olvasódnak (HU+EN); az alábbi minta a HU alak.

**`spec-drift-NN.md` / `plan-drift-NN.md`** (a ciklus mappájában; `NN` kétjegyű, `01`–`99`):

```md
# drift-NN — <rövid cím>

**Állapot:** jóváhagyásra vár            ← jóváhagyásra vár · jóváhagyva · bedolgozva · elvetve
**Dokumentum:** spec                     ← spec · plan
**Létrehozta:** 07-validate · 2026-10-06 ← 06-implement · 07-validate · pr-validate · 02/03 újrafutás (a felhasználó kérésére)
**Ok-kategória:** kimaradt               ← nem megvalósítható · kimaradt · új igény
**Érintett dokumentumok:** spec · plan · tasks   ← CSAK a láncot nyitó fájlban kötelező; a nem érintett rész: `plan: nem érintett — <miért>`
**DoD-gyengítés:** nincs                 ← nincs · VAN — DoD-03: <elhagyva / lazítva: mi és miért>
**Jóváhagyta:** —                        ← jóváhagyáskor: <ki>, <dátum>

## Indoklás

<mi derült ki, melyik fázisban, a bizonyíték (fájl:sor, kimenet); `új igény`-nél: miért nem várhat a következő ciklusig>

## Tételek

| # | hely | mi változik | régi | új | érintett azonosítók |
|---|---|---|---|---|---|
| 1 | `[P-DOCKER-BUILD]` 1. pont | a base image | `…/ms-base-java21-ubi10:20260925` | `registry.access.redhat.com/ubi9/openjdk-21-runtime:1.23` | `[P-DOCKER-BUILD]`, `TS-04` |
| 2 | gépi futtatási tábla | új dev-test sor | — | `rest-e2e` / `dev-test` | `run-table: rest-e2e/dev-test` |

## Elvetés indoka

<csak `elvetve` állapotban>
```

- **Az `érintett azonosítók` oszlop** a `contract-guard.py` kivétel-listája: `DoD-NN`, `TS-NN`, `TC-NN`, `[P-…]`, és a futtatási tábla sora `run-table: <Kategória>/<Fázis>` alakban. Amit egy `jóváhagyva` / `bedolgozva` drift itt megnevez, annak tartalmi változása nem `SUSPECT`; minden más igen.
- **A sorszám:** a ciklusban a következő szabad szám = a `spec-drift-*`, `plan-drift-*` fájlok és a `tasks.md` `## drift-NN` szekcióinak legnagyobb száma + 1 — a `drift-check.py --next` írja ki; az `elvetve` sorszám foglalt marad.

**A beépítés jelölése a dokumentumban:**
- **szöveg, címsor, felsorolás, `DoD`-sor:** a módosított mondat / sor végén `(drift-NN)`;
- **táblasor (a gépi futtatási tábla is):** a sorba **nem** kerül jelölés — egy parancs-cellába írt `(drift-NN)` a cella-ellenőrzést (`G2`) bukná, és a futtatást is elrontaná; a táblasort a `Módosítások` napló és a drift-fájl `érintett azonosítók` oszlopa köti a drifthez;
- **a dokumentum végén** a `## Módosítások` szakasz (ha még nincs, a beépítés hozza létre):

```md
## Módosítások

| drift | ok-kategória | mi változott | jóváhagyta | dátum | drift-fájl |
|---|---|---|---|---|---|
| drift-01 | kimaradt | `[P-TEST-INFRA]` új szekció; `TS-05` előfeltétele | a felhasználó | 2026-10-06 | `plan-drift-01.md` |
```

**A `tasks.md` drift-szekciója** (a fájl végén, sorszám szerinti sorrendben; a task-azonosítók a meglévő számozást folytatják, a `04` task-formátuma szerint):

```md
## drift-01 — <rövid cím>

- [ ] T041 <task> — forrás: `plan-drift-01.md` 1. tétel
- [ ] T042 [CHECK] <ellenőrzés> — test [TC-07]
```

**`drift-check.py <ciklus-mappa> [--next] [--stage start|after-apply]`** — kilépési kódok:
- `0` — nincs függő drift, és minden `bedolgozva` drift teljes (jelölés vagy napló-sor minden tételre, a lánc minden érintett része megvan);
- `1` — van `jóváhagyásra vár` vagy `jóváhagyva` drift → a hívó fázis nem indul / a driftet nyitó fázis a beépítést folytatja (a kimenet sorolja);
- `3` — van `bedolgozva` drift, amelynek beépítése hiányos (tétel jelölés és napló-sor nélkül, hiányzó lánc-tag, az `Érintett dokumentumok` sor hiánya a nyitó fájlban) → javítandó, a kimenet tételesen megnevezi;
- `2` — használati hiba (nem létező mappa, olvashatatlan fejléc).

A `07` drift-korlátját (ciklusonként legfeljebb három drift a `07`-ben) a `failure-counter.py` számolja a `Létrehozta: 07-validate` / `pr-validate` fájlokból.

## 4. Lezárt kérdések

| kérdés | döntés | hova |
|---|---|---|
| `Q1` — a validálás javíthat-e táblacellát? | igen, mint minden **mechanikus** hibát, kérdés nélkül; a határt a `contract-guard.py` őrzi | `D13` |
| `Q2` — a lint súlyossága | biztos hibák (`G1`, `G2`, `S1`) `Must fix`; heurisztikák (`G3`–`G5`) `Suggested` | `D2` |
| `Q3` — kell-e `## Környezeti előfeltételek` szakasz? | nem: `secrets/` betöltése + `${VAR}`-ellenőrzés + főverzió a parancsban | `D4` |
| `Q4` — a `06` tervtől eltérése | a drift-modell: tartalmi eltérés → drift, mechanikus → javítás | `D6` → `D14` |
| `Q5` — a `02`/`03` újrafutása | a jóváhagyott dokumentumot nem írja át, driftre irányít | `D18` |
| `Q6` — Cursoron az `analyzer` modellje | rögzített erős modell, mért azonosítóval | `D12` |
| `Q7` — az `05` hoz-e létre driftet? | nem; a tervezés része, közvetlenül ír | `D14` |
| `Q8` — ki hoz létre driftet? | `06`, `07`, PR köre (ott csak javaslat + emberi döntés) | `D14` |
| `Q9` — a számláló drift után | újraindul; ciklusonként legfeljebb három drift a `07`-ben | `D16` |
| `Q10` — quick-flow | nincs drift, nagyobb szabadság; a tesztgyengítés jelzése marad | 2. téma |
| `Q11` — a drift tartalma hol él? | jóváhagyásig külön fájl; utána a helyére épül `(drift-NN)` jelöléssel, a dokumentum végén napló | `D15` |
| `Q12` — mikor kerül a következő ciklus információja a roadmapba? | azonnal, `Input from prev cycle` alá, hozzáfűzéssel | `D17` |
| `Q13` — mit elemezzen az `05` újrafutáskor? | a gépi kapu mindent, az `analyzer` csak a lezárás óta változott blokkokat; teljes újraelemzés csak nagy változásnál | `D9` |
| `Q14` — hol a drift-állapot gépi ellenőrzése? | új `drift-check.py` | `D16` |
| `Q15` — futhat-e a projekt Sonar nélkül? | igen, de csak a felhasználó kifejezett utasítására, a `conventions.md`-ben rögzítve; központi szerver nélkül a helyi konténer az alap | `D20` |
| `Q16` — a PR köre központi Sonar nélkül | az `00` előre megkérdezi, indíthat-e a CI konténert; hiányzó mezőnél a PR köre emberi döntést kér | `D22` |
| `Q17` — a biztonsági szkennerek ítélete | SARIF + súlyossági küszöb; SARIF nélkül kilépő kód | `D23` |
| `Q18` — fusson-e a `06` végén statikus ellenőrzés? | igen, a gyorsak (`Fázis: implement`), Sonar nélkül | `D24` |
| `Q19` — fázis-záró commit | automatikus, kérdés nélkül, minden fázisban | `D25`–`D27` |
| `Q20` — mikor kerül a deploy-szakasz a `conventions.md`-be a telepítőt építő ciklusban? | a `06`-ban, tervezett taskként; ugyanannak a ciklusnak a `09`-e már ezzel telepít | `D30` |
| `Q21` — hol él az állandó dev-teszt készlet? | a `conventions.md` projekt-szintű gépi táblájában, `dev-test` fázisú sorként | `D31` |

## 5. Végrehajtási csomagok

| csomag | tartalom | fájlok | előfeltétel |
|---|---|---|---|
| `P1` | **közös parser-modul** (első része: `split_cells`, `parse_matrix`) — a `run-tests.py` és az `analyze-gate-check.py` erre áll át (a pipe-javítás); `run-tests.py --lint` (`G1`–`G6`, `S1`), `shlex`-darabolás, minden soron futó statikus ellenőrzés, `${VAR}`-gyűjtés, `--dry-run` bővítése, `load_secrets()` | `scripts/run-tests.py`, `analyze-gate-check.py`, új közös modul | — |
| `P2` | `analyze-gate-check.py` `PH2` | `scripts/analyze-gate-check.py` | `P1` |
| `P3` | a cella-szabály és a lint a skillekben: `03b`, `quality-check-plan-test`, `fix-mode-plan`, `06` PH1, `07` belépő, `00`, quick-flow (7/q) | `skills-{hu,en}/…`, `shared-{hu,en}/…` | `P1`, `P2` |
| `P4` | **drift-modell, gépi rész:** új `drift-check.py`; a közös parser-modul második része (`parse_ts_blocks`, `_ts_step_rows`, a `DoD`-kulcs); `contract-guard.py` mechanikus/tartalmi határ; `write-scope-check.py` (validálási mód és a `06`: `plan.md`/`spec.md`/`tasks.md` írható a guard mellett; roadmap `Input from prev cycle` hozzáfűzés); a drift-kulcsok a `lang/status-keys.json`-ban; a `bedolgozva` ellenőrzése; `failure-counter.py` újraindítás és drift-korlát; `cycle-status.py` függő drift; `failed-validation.py` | `scripts/…` | — |
| `P5` | **drift-modell, szöveges rész:** közös `shared-{hu,en}/drift.md` blokk (határ, fájlok, sorszám, életciklus, beépítés, napló); `validate-loop.md` (4. eset megszűnik, a `07` végigviszi); `06`, `07`, `09a` (PR köre); `02`/`03a`/`03b` újrafutása; `input-from-prev.md` (`later-cycles-input` ki, roadmap be); `validation-failure-input.md` kivezetése; `fix-mode-implement.md` (drift-taskok); quick-flow/validate-quick-flow (a gyengítés jelzése) | `shared-{hu,en}/…`, `skills-{hu,en}/…`, `agents-{hu,en}/implement-fixer.md` | `P4` |
| `P6` | roadmap: `Input from prev cycle`, `Input for future cycles`; az `as-add-cycles` beosztása | `skills-{hu,en}/01-add-cycles.md`, `roadmap-close.py` (ha érinti) | `P4` |
| `P7` | környezeti előfeltételek: a `07` belépője, eszköz-verzió szabály, a `00` próbafuttatása | `skills-{hu,en}/00`, `03b`, `07`; `validate-gate-check.py` | `P1` |
| `P8` | közös teszt-infrastruktúra | `skills-{hu,en}/03b`, `06`; `shared-{hu,en}/quality-check-plan-test.md` | `P5` |
| `P9` | értékdrift (`FD7`, `csere:`), `MK2` bizonyíték, bizonyíték nélküli állítás | `shared-{hu,en}/fixer-discipline.md`, `fix-mode-*.md`; `agents-{hu,en}/analyzer.md`; `skills-{hu,en}/05` | — |
| `P10` | az `05` újrafutása és a záró ellenőrzés; az `analyzer` diffre szűkített hatóköre | `skills-{hu,en}/05-analyze.md`, `agents-{hu,en}/analyzer.md`, `analyze-gate-check.py` (a szelet-képzés) | `P4` (közös parser) |
| `P11` | Cursor: az `analyzer` mért, rögzített modellje, a telepítő ellenőrzése | `models.json`, `scripts/install-helper.py`, `docs/{hu,en}/model-selection.md` | mérés |
| `P13` | **Sonar és biztonsági ellenőrzések:** az `00` Sonar-interjúja és szkenner-kérdése, a sablon (`lang/{hu,en}/00-init-project.md`: kötelező szakasz, token nélküli alap, `Sonar in CI`, speciális beállítások); `static-checks.py` (automatikus helyi indítás, SARIF-ítélet, `Fázis` oszlop és `--phase`); a `06` statikus lépése; `sonar_common.py` (`read_mode` szigorítás, `none` indoklással); `03b` szabály; `centralized-ci.md` | `skills-{hu,en}/00`, `03b`, `06`, `quick-flow`; `lang/…` (+ `status-keys.json`); `scripts/static-checks.py`, `sonar_common.py`; `docs/{hu,en}/…` | `P1` (a cella-ellenőrzés `sonar` jelzése) |
| `P14` | **fázis-záró commit:** a közös „ne kérdezz” mondat minden commitoló skillbe; a fázis eleji munkafa-ellenőrzés szűkítése; a `06` `commit-kerdes` kivezetése; a telepítő jelölt blokkja a platform utasításfájljában (ha a mérés szerint kell) | `shared-{hu,en}/phase-commit.md` (+ új közös blokk), `skills-{hu,en}/…`, `lang/{hu,en}/…`, `scripts/install-helper.py` | élő próba platformonként |
| `P15` | **deploy-életciklus:** a `Deploy állapota` mező és az `under construction` (`lang/{hu,en}/00-init-project.md` sablon + `deploy-kerdes`, az `00` 9.b kapuja); a `09-merge-deploy-test` három állapota; a `03b`/`03a` szabály a telepítőt építő ciklusra; a `run-tests.py` két forrású `dev-test` futása; a `version-bump.py` / közös olvasó | `skills-{hu,en}/00`, `03a`, `03b`, `09-merge-deploy-test`, `quick-flow`; `lang/…`; `scripts/run-tests.py`, `analyze-gate-check.py`, `version-bump.py`; `lang/status-keys.json` | `P1` |
| `P16` | dokumentáció HU+EN: `self-healing-loops.md`, `full-flow.md`, `cycle-artifacts.md` (drift-fájlok, `Módosítások` napló), `centralized-ci.md` (`Sonar in CI`, a PR körének drift-javaslata), a `conventions.md` szakaszait leíró oldal (Sonar, statikus tábla `Fázis`, `Deploy állapota`), `model-selection.md` (Cursor); meta-prompt: állapot-bekezdés, a script-táblában az új `drift-check.py` és a közös parser-modul, új `7/<betű>` elvek (drift-modell; „ami a gépi táblába kerül, azt minden soron a tervezés végén ellenőrizni kell”) | `docs/{hu,en}/…`, `meta-improve-prompts.md` | mind |

**Sorrend (a 8. szakasz szerint, megállás nélkül):** `P1` → `P2` → `P3` → `P7` → `P9` → `P10` → `P4` → `P5` → `P6` → `P8` → `P11` → `P13` → `P14` → `P15` → `P16`. (A `P12` sorszám nincs használatban: a dokumentációs csomag `P16` lett, hogy a végén álljon.)

**Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` · `product-text-check.py` · a quick-flow sorszáma (≤ 445) · napló-sor a 7. szakaszban.

## 6. Elfogadási próbák

A `list22` tesztkészlete még nincs kész, ezért a próbák a scratchpadben futnak, **valódi bemenettel**: a flowx Java projekt `plan.md`-jének öt git-verziója (`4d50e56`, `6b9e201`, `c6e00f3`, `d7acca0`, `6f3693a`), a Node projekt új sémájú tervei és az `alespec-demo`. Ha a `list22` elkészül, ezek a fixture-jei lesznek.

1. A hibás `rest-e2e` cella → `--lint` `G1`/`G2`/`S1`, `PH2` `Must fix`; a `` `./gradlew test` zöld `` → ugyanígy; a `` `./gradlew test zöld` `` → `G3`/`G4` `Suggested`.
2. A tiszta verziók (`4d50e56`, `6f3693a`) és a Node / demo táblák → 0 jelzés.
3. `a "x;y" ; b` → két előfeltétel-parancs, nem három. `` `curl -fsS https://h/health \| jq -e '.status=="UP"'` `` → egy cella, a pipe a parancsban; az oszlopok nem csúsznak (`run-tests.py` és `analyze-gate-check.py` ugyanazt a cellát látja). `pytest tests/teszt_ékezet.py` és `echo "kész a stack"` → 0 jelzés.
4. Egy `validate`-only sor hibás cellája a `--phase implement` futásnál is jelentve van.
5. **Mechanikus javítás a `07`-ben:** a cella javítása után a `contract-guard.py` `CLEAN`; ha a javítás a `-k` szelektort, a `Környezet` cellát vagy egy `DoD`-sor szövegét is módosítja → nem mechanikus, visszaáll.
6. **Drift a `07`-ben:** egy tartalmi hiány → `spec-drift-01.md` `jóváhagyásra vár`; amíg függ, a kör nem indul; jóváhagyás → beépítés `(drift-01)` jelöléssel + napló-sor → `plan-drift-01.md` → `tasks.md` `## drift-01` → `implement-fixer` → új kör → `PASS`; a számláló újraindult.
7. **Megszakadás:** `jóváhagyva` állapotú drift, félbehagyott beépítés → az újraindulás nem kérdez, befejezi.
8. **Lánc „nem érintett” résszel:** `drift-02` csak a tervet érinti → `plan-drift-02.md` nyitja, az `Érintett dokumentumok` sorral; a lánc a plan és a tasks beépítésével zárul.
9. **PR köre:** tartalmi hiány → drift-javaslat + `exit 2`, nincs beépítés.
10. **Negyedik drift a `07`-ben** → megállás, a felhasználó dönt.
11. `${API_TOKEN}` a táblában (nem Sonar: a Sonar a táblában tilos, `D23`), a változó csak a `secrets/`-ben → betöltődik; sehol nincs → a `07` belépője név szerint megáll.
12. Egy `[remote]` `TS-NN`-es terv közös infrastruktúra nélkül → a `03b` kapuja hiányt jelez; a `06` modul-lokális fixture helyett driftet nyújt be.
13. A fixer `ubi10 => ubi9` cserét jelent, a `plan.md`-ben marad `ubi10` → a `grep` megtalálja, a tétel nem zárul.
14. `PASS` riport után módosított `plan.md` → az `05` új futást indít, a régi az `analyze/archive/run-NN/`-be kerül.
15. A `03b` jóváhagyott tervre, lezárt `05` után → nem ír, driftet ajánl.
16. Következő ciklusnak szóló tétel → a roadmap célciklusának `Input from prev cycle` alszakaszába kerül; nem létező célciklus → `Input for future cycles`; a `write-scope-check.py` más roadmap-változást tilt.
17. Quick-flow: a validálás módosítja a `spec-plan.md`-t, drift nélkül; egy teszt csendes kivétele → a `contract-guard.py` jelzi.
18. **Sonar, helyi mód:** leállított szerver, `Sonar mode: local` → a `static-checks.py` elindítja a konténert, megvárja az `UP`-ot, a token nélküli scanner lefut, a `sonar-gate.py` értékel; podman nélkül → `exit 4`, érthető üzenettel.
19. **Sonar hiányzó szakasz / `Sonar mode`** → az `00` kapuja hibát ad; `Sonar mode: none` indoklás nélkül → hiba.
20. **PR köre:** `Sonar in CI` mező nélkül → `exit 2`, a mező megnevezésével.
21. **SARIF:** egy `semgrep` SARIF egy `high` és egy `low` találattal, küszöb `≥ high` → egy bukott tétel (szabály, fájl:sor), a `low` csak a riportban.
22. A gépi tesztfuttatási táblában `./gradlew sonar …` → a cella-ellenőrzés jelez.
23. Statikus tábla `Fázis` oszloppal: `--phase implement` csak a lint-sort futtatja; `sonar` sor `implement` értékkel → hiba; háromoszlopos régi tábla → minden sor `validate`, figyelmeztetéssel.
24. **Fázis-záró commit:** a `02` jóváhagyás után kérdés nélkül commitol (Claude Code, Cursor, Copilot, Antigravity élő próba); a `07` indulásakor a ciklus mappájában maradt, korábbi fázisból származó változás kérdés nélkül commitolódik, a mappán kívüli változásra kérdez.
25. **Deploy `under construction`:** a `09` nem telepít, a riportban `deploy: under construction`; egy nem-építő ciklus tervében `dev-test` sor → a kapu jelez. **A telepítőt építő ciklus:** a `06` kitölti a szakaszt (`kész`) és a projekt-tábla `dev-test` sorait; ugyanennek a ciklusnak a `09`-e ezzel telepít és tesztel. **Későbbi ciklus** saját `dev-test` sor nélkül: a `09` a projekt-tábla készletét futtatja, nem áll meg.
26. **`analyzer`, bizonyíték nélküli állítás:** egy keretrendszer alapértelmezéséről szóló, a repóban alá nem támasztott tétel → legfeljebb `Suggested`, „feltételezés” jelöléssel (`D8`).
27. **`05` korlát tiszta záró ellenőrzéssel:** `max X` elérve, nyitott `Must fix` nélkül, a diffre szűkített elemzés tiszta → `PASS` (`D10`).
28. **Cursor-telepítés:** a `claude-opus-5-5-high` a `cursor-agent --list-models` listájában → csendes; nem szereplő azonosító → hangos figyelmeztetés (`D12`).
29. **Élő próba:** a flowx Java repó scratchpadbe klónozott másolatán, a `cycle-01` `6b9e201` állapotán az `05` mechanikus kapuja `PH2`-vel megfogja a hibás cellát (az eredeti repóhoz nem nyúl, külön jel nem kell).

## 7. Napló

| dátum | mi történt |
|---|---|
| 2026-10-06 | a kör felvéve, a `list21` elé beszúrva; branch: `improve-list20.1` a `main`-ről |
| 2026-10-06 | a két hibaelemzés feldolgozva, az állításaik a keret forrásán ellenőrizve (2. szakasz); kilenc téma, `L20.1-D1`–`D12`, `Q1`–`Q6` |
| 2026-10-06 | a Felhasználó drift-modellje (2. téma, `D13`–`D16`): a `D3`, `D6`, `D11` beolvadt; a következő ciklus információja azonnal a roadmapba (`D17`); a `02`/`03` újrafutása driftre irányít (`D18`); `Q1`–`Q12` lezárva (4. szakasz) |
| 2026-10-06 | mérések (2.3): M1 — a `03b` újrafutása célzott volt, a költség az `05` teljes újradiagnózisa → `D9` szűkítve (jóváhagyásra vár); M2 — a cella-ellenőrzés prototípusa: 7/7 valódi hiba, 84 tiszta cellán 0 jelzés, egy hamis riasztás (ékezetes útvonal) → `G3` pontosítva; M3 — új hiba: a `run-tests.py` nem kezeli az escape-elt pipe-ot → `D1`; M4 — a `contract-guard.py` szerkezeti összevetése → `D13`; M5 — Cursor: `claude-opus-5-5-high`, a szinten csak az `analyzer` → `D12` |
| 2026-10-06 | `Q13` (az `05` újrafutása: az `analyzer` csak a változásra) és `Q14` (új `drift-check.py`) lezárva |
| 2026-10-06 | 9. téma: Sonar és biztonsági ellenőrzések (`D19`–`D23`, `Q15`–`Q17`) — kötelező interjú az `00`-ban, automatikus helyi konténer token nélkül, Sonar nélkül csak kifejezett utasításra, a PR köre előre rögzített döntéssel, további szkennerek SARIF-küszöbbel |
| 2026-10-06 | mérés: a flowx `06`-ban a Sonar egy projekt-saját riport-generátor (`generate_sonar_report.py`) javítása miatt futott, a `conventions.md` Sonar-döntése nélkül → `D23` kiegészítve (Sonar-riport csak a `sonar-gate.py`-ból) |
| 2026-10-06 | `Q18` lezárva: a `06` végén a gyors statikus ellenőrzések futnak (`D24`, új `Fázis` oszlop a statikus táblában) |
| 2026-10-06 | 10. téma: fázis-záró commit automatikusan, kérdés nélkül (`D25`–`D27`, `Q19`); mérve: a szabály ma is megvan, de csak hét skillben kimondva, és a fázis eleji munkafa-ellenőrzés + a platform alapszabálya kérdezteti |
| 2026-10-06 | 11. téma: a távoli deploy és dev-teszt életciklusa (`D28`–`D31`, `Q20`, `Q21`); mérve: két állapot van, a flowx `00` működőnek állított egy még nem létező deployt, projekt-szintű dev-teszt készlet nincs |
| 2026-10-06 | konzisztencia-ellenőrzés: ellentmondások javítva (`D21` a `06`-ot is említette; a 11. próba `${SONAR_TOKEN}`-t tett a táblába, amit a `D23` tilt); kiegészítve: a `tasks.md` írása a validálásban (`D13`), a `08` a függő-drift kapuban (`D16`), a `02`/`03` újrafutás mint drift-forrás (`D14`), a quick-flow és az ágens-szerződések témánként (3.11), az új mezők nyelvi kulcsai, a jóváhagyásra váró ágens-javaslatok (3.12), a közös parser-modul két lépcsőben (`P1`, `P4`), a csomagok sorrendje, a dokumentációs csomag (`P16`) bővítése, három új próba |
| 2026-10-06 | a 3.12 ágens-javaslatai jóváhagyva (`D5`, `D7`, `D8`, `D10`, `D12`, `D16`, `D27`) |
| 2026-10-06 | a specifikáció lezárva: a drift-fájlok formátuma (3.13), a végrehajtási utasítás (8. — egy futásban, megállás nélkül, a tesztekkel együtt, a Felhasználó kérésére), a meta-prompt új elvei (9. — `7/s`, `7/t`, `7/u`), a cella-ellenőrzés prototípusa és határeset-táblája (A. függelék) |
| 2026-10-06 | a Felhasználó döntése: a végrehajtás csomagonként commitol (8./7.); a specifikáció commitolva |
| 2026-10-06 | `P1` kész: új közös parser-modul `scripts/doc_parsers.py` (`split_cells`, `strip_cell`, `parse_matrix` a sorszámmal és a cellaszámmal, `split_commands` idézőjel- és `$(…)`-tudatos `;`-darabolás, `lint_run_table` `G1`–`G6`/`S1`, `cell_variables`/`unresolved_variables`); a `run-tests.py` és az `analyze-gate-check.py` innen importál (a pipe-javítás); `run-tests.py --lint` (+ `--require-env`, a `--round-dir` itt nem kell) minden soron, a PH1-, EV5-, EV7-, TR5/c-ellenőrzéssel; a sima futás a statikus ellenőrzéseket és a lint biztos szabályait is minden soron futtatja (a nem futó sor hibája WARN); `--dry-run` az előfeltételt és a takarítást is listázza; `load_secrets()` induláskor, a be nem állított `${VAR}` a futtatás előtt `exit 4`. Minta: a `G3`-ból kimarad az útvonalnak látszó token és az idézőjeles szöveg. Próbák: 1–4 zöldek (a korpuszon 7/7 hibás cella, a tiszta verziókon, a Node- és a demo-táblákon 0 jelzés; a pipe a futtatónak és a kapunak ugyanaz a cella) |
| 2026-10-06 | `P2` kész: `analyze-gate-check.py` új `PH2` szabálya (`check_run_table_cells`) a közös modul `lint_run_table`-jét importálja (nem alfolyamat), a tábla minden során; a biztos szabályok `Must fix`, a `G3`–`G5` a kapu nem blokkoló listájára kerül. Célfázis: `03` — a kapu meglévő címkéje a tervre (a `03b` a teszt-terv része; a minta: `PH1`). A `PH2` a kapu docstring-táblájába és a felhasználói szövegből kiszűrt kódok közé (`RULE_CODE_RE`) is bekerült. Próbák: 1. (a `PH2` `Must fix`) és 29. (élő, a flowx Java repó scratchpadbe klónozott másolatán, a `6b9e201` állapotán az `05` mechanikus kapuja `exit 1`, a `rest-e2e` cellára `G1`/`G2`/`S1` `Must fix`; a `4d50e56`-on 0 `PH2`; az eredeti repóhoz nem nyúltam) zöldek. Megjegyzés: a kapu a nem blokkoló tételeit `Nice to have` címkével írja ki (a meglévő kimenet), a heurisztikák így ott jelennek meg |
| 2026-10-06 | `P3` kész (HU+EN): a cella-szabály („csak parancs; a magyarázat a táblán kívülre; pipe `\|` alakban; a `--lint` és a `PH2` minden sort néz”) a `03b` kitöltési szabályaiban és a lezáró kapu lefedettség-listájában, a `quality-check-plan-test.md` új `PH2`-pontjában, a `fix-mode-plan.md`-ben (ott keletkezett a hiba); a `06` PH1 a futtatás előtt `--lint`-et futtat minden sorra (a hiba mechanikus: a cella javítható); a `07` belépője új 5. lépés (futtathatósági kapu); az `00` 2.c lezáró pontja a projekt-tábla lintjét kéri; a `validate-quick-flow` belépője új 4. lépés a `conventions.md` táblájára; a quick-flow `QF11` bekezdése (ugyanabban a sorban, új sor nélkül) a `conventions.md` táblájához nyúló ciklusra a 2. fázis lezárása előtti lintet. Az `05`-höz nem kellett nyúlni: a mechanikus kaput minden fixer után már futtatja (4.b), a `PH2` ennek része. A telepített `as-quick-flow` 443 / 445 sor |
| 2026-10-06 | `P7` kész: a `validate-gate-check.py --stage start` új ellenőrzése (`check_env_variables`): a `secrets/` betöltése után a validálás tesztsorainak (teljes flow: a terv `validate` fázisú sorai; quick-flow: a `conventions.md` táblájának felsorolt kategóriái) be nem állított `${VAR}`-ja ✗, név szerint, a kör előtt; a `run-tests.py` ugyanezt `exit 4`-gyel fogja meg (a `P1`-ből). Skillek (HU+EN): a `07` és a `validate-quick-flow` belépőjének új ✗ ága (állj meg a kör előtt, nevezd meg a változót; nem a kategória bukása), a `validate-steps.md` `exit 4` sora; a `03b` új szabályai (főverzió a verziófüggő CLI parancsában — `npx allure@3`; a `${VAR}` tervezéskor csak lista); az `00` TR3-kérdése: a riport-parancs beírás előtti próbafuttatása és a főverzió. Próba: 11. zöld (sehol nincs → a belépő és a futtató név szerint megáll, a `--lint --require-env` `exit 1`; a `secrets/`-ben → betöltődik, a kör lefut, az érték nem kerül a kimenetbe) |
| 2026-10-06 | `P9` kész (HU+EN): `fixer-discipline.md` új `FD7` pontja (konkrét érték cseréjekor a régi értéket mindhárom tervezési dokumentumban megkeresi, minden előfordulást javít vagy jelent; a fejléc `FD1`–`FD7`); a három dokumentum-fix-mód (`fix-mode-{spec,plan,tasks}.md`) visszatérési összefoglalója új kötelező `csere:` mezőt kap (`régi => új — találatszám`; a meghagyott előfordulás `fájl:sor`-ral és indokkal); az `05` kimeneti mezőlistája (e) `csere:`, és új lépés: a `csere:` párokra `git grep -nF` a három dokumentumban a tétel lezárása előtt — indokolatlan találat → a tétel nem zárul, a találat a következő fixer-hívás bemenete; az `analyzer.md` `MK2` bizonyítéka a régi érték minden előfordulását kéri, a „nem `Must fix`” listája a repóban alá nem támasztott keretrendszer-állítással bővül (legfeljebb `Suggested`, „feltételezés” jelöléssel). A `implement-fixer`/`review-fixer` nem emeli be a blokkot (a meglévő szabály), a `called_by` listák változatlanok. Próba: 13. zöld (a fixer `ubi10 => ubi9 — 0`-t jelent, a `plan.md`-ben maradt `ubi10`-et a `git grep` megtalálja → a tétel nem zárul); a 26. (az `analyzer` viselkedése) élő próba, a futás végén |
| 2026-10-06 | `P10` kész: `analyze-gate-check.py` három új kapcsolója — `--rerun-check` (változott-e a spec/plan/tasks a ciklus utolsó `cycle-NN: 05-analyze` commitja óta: `exit 0` nem · `1` igen · `2` nincs ilyen commit), `--archive-run` (az `analyze/` tartalma az `analyze/archive/run-NN/`-be, `git mv`-vel, követetlen fájlnál sima áthelyezés) és `--since <commit|auto>` (az `--emit-slices` szeleteit a változott szakaszokra szűkíti; a teljes dokumentumot kérő rész csak a változott `##` szakaszokat adja; a változás nélküli szelet nem készül, az `05` azt a kört nem indítja; ha egy dokumentum legalább fele változott, teljes szeletek — a „nagyobb rész” küszöbe 0,5; a mechanikus kapu mindig a teljes ciklust méri). Skillek (HU+EN): az `05` „Folytatás” 2. ága `PASS`/`FAIL` riport mellett előbb `--rerun-check`, változásnál megerősítés nélkül új futás; a 0. lépés hívása új futásban `--since auto`; a `max X` szakasz: nyitott `Must fix` nélkül záró ellenőrzés (`--since HEAD`, a hurok javításai), tiszta → `PASS`. Az `analyzer` új hatókör-alakja: a `# CHANGED-SINCE:` fejlécű szelet a változásra és a közvetlen hatására teljes diagnózis (a `called_by` változatlan; a quick-flow ilyen szeletet nem kap). Próbák: 14. zöld (valódi tartalommal: a flowx `cycle-01` dokumentumai egy lezáró `05` commit után, majd a `6f3693a` célzott 3 soros `plan.md`-változása → `exit 1`, archiválás `git mv`-vel, a szeletek 44 KB helyett 6 KB, egy kör kimarad); a 27. determinisztikus része zöld (`--since HEAD` a hurok javításaira szűkít), a viselkedési része élő próba a futás végén |
| 2026-10-06 | `P4` kész: a közös parser-modul második része (`doc_parsers.py`: `section_body`, `HEADING_RE` és a markdown-tábla minták, `TS_HEADING_RE`, `parse_ts_blocks`, `ts_step_rows`, `ts_expected_results`, `dod_key`/`dod_rows`, a drift-fájlok olvasója: `parse_drift_file`, `cycle_drifts`, `approved_drift_ids`) — az `analyze-gate-check.py` innen importál (a kör előtti kapuval összevetve a flowx négy verzióján a megállapítások a `PH2` kivételével azonosak); új `drift-check.py` (`--next`, `--stage start|after-apply`; exit 0/1/3/2 a forrás 3.13 szerint; a táblasor-tétel jelölés nélkül, a többi tétel azonosítója `(drift-NN)` jelöléssel kell álljon); `contract-guard.py`: a ciklus `spec.md`/`plan.md`/`spec-plan.md` nem „védett útvonal”, hanem szerkezeti összevetés tárgya (a tábla `Kategória`+`Fázis` szerint: `Típus`/`Környezet`/`Eredményfájl`/`Formátum` és a parancs szelektor-tokenjei; a `TS-NN` `Elvárt eredmény` oszlopa; a `DoD`-sorok), kivétel a `jóváhagyva`/`bedolgozva` drift által megnevezett azonosító; quick-flow: a validálási kategória-lista szűkülése `SUSPECT`; `write-scope-check.py`: validálási módban a terv-dokumentumok és a drift-fájlok írhatók, a roadmapban (minden módban) csak hozzáfűzés az `Input from prev cycle` alszakaszokba és az `Input for future cycles` szakaszba; `failure-counter.py`: `--result DRIFT --drift drift-NN` (a számláló újraindul) és `--can-open-drift` (`--max-drifts` 3, a `Létrehozta: 07-validate`/`pr-validate` fájlokból, az elvetett is számít); `cycle-status.py`: „Függő drift” sor; a drift-kulcsok a `status-keys.json`-ban HU+EN (a paritás-kapu 11.5-ös szabálya miatt az angol `Indoklás` = `Justification`, és két `lang/` mondat szóválasztása igazodott: HU `test-reviewer` „elmaradt”, EN `brainstorm` „rejected”). A `failed-validation.py`-hoz nem kellett nyúlni: a régi `Bedolgozva` leírásokat továbbra is lezárja. Próbák: 5., 6–8. (gépi rész), 10., 16., 17. zöldek, valódi tartalommal (a flowx `cycle-01` `6b9e201`-es dokumentumai és roadmapja egy scratch-repóban); a drift-check `exit 3`-ja (hiányzó jelölés) és a cycle-status sora külön is ellenőrizve |
| 2026-10-06 | `P5` kész (HU+EN): új közös blokk `shared/drift.md` két horgonnyal — `#drift-rules` (DR1–DR6: a határ, a gépi őrzés, a fájlok és a sorszám, a tartalom és a jóváhagyás, a beépítés és a `Módosítások` napló, ki hoz létre driftet; a drift-fájl és a napló sablonja a projekt-nyelvi `lang/{hu,en}/drift.md`-ben, a mezők nyelvi kulcs-tokenekkel) és `#drift-gate` (DR7: `drift-check.py --stage start`; a driftet nyitó fázisnak az `exit 1` nem megállás, hanem folytatás); beemelve: `06`, `07` (mindkettő), `02`/`03a`/`03b` (`#drift-rules`), `08`, `09-merge-deploy-test`, `09a` (`#drift-gate`); a `validate-loop.md` új VD3b alfejezete (mechanikus javítás vagy drift, a hívó `drift` paramétere szerint; a PR körében drift-javaslat és emberi döntés), a 2. és a 4. nem javítható eset átírva (a 4. már nem megállás), a teszt-csalás határa, a két kapu (a terv-dokumentumok írhatók, a `contract-guard.py` szerkezeti összevetése dönt; a tartalmi `SUSPECT` nem csalás, hanem visszaállítás + drift), az iteráció 3–5. lépése, a megállás fázislistája (csak `06`, `08`, a PR körének drift-javaslata, a drift-korlát, a környezet); a `validate-steps.md` `exit 3`/`exit 4` és a TR4 plan-hiány ága; a `07` új „Drift a validálásban” szakasza (korlát → megírás → jóváhagyás → beépítés sorban → `implement-fixer` a drift taskjaira → `--result DRIFT` → teljes kör), a paramétertábla `drift` sora (07: drift; `validate-quick-flow`: nincs drift, a `spec-plan.md` közvetlenül javítható, a gyengítést a `contract-guard.py` jelzi); a `06` „Eltérés a tervtől” szakasza (mechanikus → helyben + `contract-guard`; tartalmi → drift; `*-input-from-prev.md`-t nem ír); a `reopen-on-input.md` új RO5-je (a `02`/`03a`/`03b` az `05` lezárása után nem ír át, driftet ajánl); a `validation-failure-input.md` kivezetve (a fájl törölve, a hat beemelés ki; a `08` a generált dokumentáció kapujának leírását egy saját bekezdésből olvassa, a `06` a kódhiba leírását a RO1 szűkített pontjából); a hibaleírás-sablon és a megállás-üzenet (`lang/*/07-validate.md`) a valódi megállásra szűkítve; a `09b` folytatása (kódhiba vagy drift-javaslat); a `fix-mode-implement.md` és az `implement-fixer` szerződése (új bemenet: a `## drift-NN` szekció taskjai, a pipáik írhatók; a `called_by` változatlan). Kód: a `pr-round.py` számláló-ablaka a `DRIFT`-et is határnak veszi; a `contract-guard.py` az elírt (ismeretlen) `Fázis`-érték javítását mechanikusnak veszi. Eltérés a csomag-táblától: az `input-from-prev.md` (`later-cycles-input` → roadmap) a `P6`-ba került, mert ugyanaz a roadmap-téma. Próbák: 9. zöld (PR köre: drift-javaslat + `pr-round.py verdict` `NOT-FIXABLE` `exit 2`, beépítés nincs); a 6. gépi része a `P4`-ben zöld, a viselkedési része és a 15. élő próba a futás végén |
| 2026-10-06 | `P6` kész (HU+EN): az `input-from-prev.md` táblája és 5. szabálya — a későbbi ciklusnak szóló tétel azonnal a roadmapba kerül, csak hozzáfűzéssel, a forrás megnevezésével: a célciklus `### Input from prev cycle` alszakaszába, vagy ha a célciklus még nincs a roadmapban, a roadmap végi `## Input for future cycles` szakaszba (bármely fázis: tervezés, `06`, `07`); a `later-cycles-input.md` megszűnt mint új tételek helye (a régi ciklusok fájljait az `01` még beosztja); a `lang/*/input-from-prev.md` `IP5` sablonja a két roadmap-szakasz formátuma; a `write-boundary.md` WB1 kivétele minden fázisnak (csak hozzáfűzés); az `01-add-cycles` szakasza: gyűjtés (`Input for future cycles` + régi fájlok) → ajánlás egy kérdésben → beosztás a célciklus alszakaszába, `→ beosztva:` jelöléssel; a `02` a saját roadmap-bejegyzésének alszakaszát bemenetként dolgozza fel; a `06` „Eltérés a tervtől” szakasza a következő ciklusnak szóló információt ide irányítja. Az EN szóhasználat egységesítve (`→ rejected:`; a paritás-kapu 11.5-ös szabálya kérte). A `roadmap-close.py`-t nem érinti (a `✅` a ciklus-címsorra kerül, az alszakasz címsorában nincs ciklusszám). Próba: 16. (gépi rész, `write-scope-check.py` mindkét módban) a `P4`-ben zöld |
| 2026-10-06 | `P8` kész (HU+EN): a `03b` új EV8-szabálya — címkés `TS-NN` mellett a markert regisztráló és a közös REST-naplózó fixture-t adó fájl (a projekt teszt-keretrendszere szerint) vagy megvan a repóban, vagy kötelező rá egy teszt-artefaktum `[P-…]` szekció TA1-adatlappal; a `quality-check-plan-test.md` EV8-pontja kiegészül; a `06` RL1/RL2 bekezdése: a jelölés előtt a közös infrastruktúra ellenőrzése, hiányánál drift (`kimaradt`), nem modul-lokális másolat és nem csendes létrehozás; quick-flow: egy mondat a `QT2` sor végén (új sor nélkül, a telepített méret 443 / 445). Új kapu nincs (a döntés szerint). Próba: a 12. viselkedési (a `03b` lezáró minőségi listája és a `06` döntése), az élő próbák közé került |
| 2026-10-06 | `P11` kész: mérés (`cursor-agent --list-models`, 2026-10-06): `claude-opus-5-5-high` („Claude Opus 5.5 1M High”) elérhető; a `models.json` `cursor.deep_reasoning_agent` = `claude-opus-5-5-high`, `effort: null` (az effort az azonosító része), az `MA1` indoklás kiegészítve (a többi szint `auto`, a nevesített modell csak az `05` legfeljebb kilenc `analyzer`-hívását terheli; elfogyó keretnél az ismeretlen subagent ága). Az `install-helper.py` Cursor-telepítése a nevesített azonosítókat a `cursor-agent --list-models` listájával veti össze (`cursor_available_models`, `check_cursor_models`): hiányzó azonosító → hangos figyelmeztetés; a CLI hiánya vagy hibája → egy soros megjegyzés. `docs/{hu,en}/model-selection.md`: a tier-tábla Cursor-oszlopa és új bekezdés a mai Cursor-beállításról. Próba: 28. zöld (scratchpad-telepítés: a valódi azonosítóval csendes, az `analyzer` frontmattere `model: claude-opus-5-5-high`; egy hamis azonosítóval — a forrás scratchpad-másolatán — hangos figyelmeztetés) |
| 2026-10-06 | `P13` kész. Kód: `sonar_common.py` — szigorú mód-ellenőrzés (`check`: a szakasz nem hagyható ki, a `Sonar mode` kötelező, a `none` csak indoklással: `none — <ki, mikor>`), `read_ci_mode` / `ci-mode` (`Sonar in CI`: `container` · `none`), `ensure_local_server` / `ensure-local` (a szekció (A) sorának `podman/docker run` parancsával indít, leállt konténert `start`-tal, megvárja az `UP`-ot, friss szerveren az `Anyone` csoportnak `scan`+`provisioning` jogot ad; konténer-futtató nélkül vagy sikertelen indításnál az ok); `static-checks.py` — negyedik `Fázis` oszlop és `--phase implement|validate` (a `sonar` sor `implement`-tel `exit 2`; a háromoszlopos régi tábla minden sora `validate`, figyelmeztetéssel), `local` módban a `sonar` sor előtt automatikus indítás (`exit 4` az okkal), a PR körében (`--ci` vagy `pr-validate/` kör-mappa) a `Sonar in CI` dönt (hiánya `exit 2` a mező nevével), SARIF-ítélet (`sarif: <fájl> ≥ <súlyosság>`; a súlyosság a `security-severity`-ből, különben a `level`-ből; a küszöb feletti találat tételenként `static: <név>: <szabály> <fájl:sor> (<súlyosság>)` bukott elem, az alatti csak a `static-checks.json`-ba; SARIF nélkül `exit 4`); a cella-lint új `G7` szabálya (Sonar-parancs a gépi tesztfuttatási táblában, `Must fix`, saját javaslattal); `ci-run-review-merge.sh` CE-PRE: `local` módban `--local` alatt automatikus indítás, a CI-ben a `Sonar in CI` (hiánya `exit 2`). Szöveg (HU+EN): az `00` sablonja (a Sonar-szakasz nem hagyható ki; `local` az alap központi szerver nélkül; `none` csak kimondott utasításra; a (B) tokenes út csak kérésre; új mezők: `Sonar in CI`, `Scanner-beállítások helye`, `Speciális beállítások`; a Sonar-riportot csak a `sonar-gate.py` állítja elő; a statikus tábla négyoszlopos, SARIF-os példasorral) és három új kérdése (`sonar-interju`, `biztonsagi-szkenner-kerdes`, `sonar-ci-kerdes`), az `00` interjúpontjai és új 4.b lezáró kapuja (`sonar_common.py check`); a `03b` szabálya (nincs Sonar a tesztfuttatási táblában, `G7`); a `06` új „Gyors statikus ellenőrzések” lépése (`--phase implement`, a bukást maga javítja, a napló a `test-report/implement/`-be); a quick-flow lezárása (ugyanabban a sorban, a telepített méret 443 / 445); a `validate-steps.md` `exit 4` és SARIF-sora; `docs/{hu,en}/centralized-ci.md` (`Sonar in CI`, a `container` út korlátja: friss szerveren a finding-lista mér, a QG-trend nem). Próbák: 18–21. és 23. zöldek, valódi podmannal (egy saját nevű, 9010-es portú próbakonténer, a végén törölve; a felhasználó meglévő `sonarqube` konténeréhez nem nyúltam): podman nélkül `exit 4`; leállított szerver → automatikus indítás (≈ 44 s), token nélküli scanner, `sonar-gate.py` `PASS`; leállt konténer → `podman start`; 22. zöld (a flowx `6f3693a` és mai tervének `coverage` sorában a `./gradlew sonar …` → `G7`). Az 1–4. próba elvárása ennek megfelelően pontosítva: a két tiszta flowx-verzión a `G7` az egyetlen — valódi — jelzés |
| 2026-10-06 | `P14` kész (HU+EN): új közös blokk `shared/commit-no-ask.md`, két egybekezdéses horgonnyal (soron belül is beemelhető): `#commit-rule` (PC2: a fázis-záró commitra nem kérdezel; a fázis jóváhagyása — vagy a determinisztikus `PASS` — a commit jóváhagyása; a platform alapszabályának kimondott felülírása; kivétel a fő branch és a no-VCS) és `#worktree-check` (PC3: a ciklus mappáján belüli, korábbi fázisból maradt változás kérdés nélkül `cycle-NN: <az előző fázis tagje>` commitot kap, a mappán kívülire marad a kérdés). A `#commit-rule` a `phase-commit.md` régi „ne kérj engedélyt” pontjának helyére és az `00`, `01`, `06` (a taskonkénti commit), `08`, `09`, `09a`, `09b`, `report-bug`, `synchronize-cycle`, `validate-quick-flow` és a quick-flow commit-lépéséhez került (a quick-flow-ba soron belül, a telepített méret 443 / 445; a `manual-test-plan` a `phase-commit.md`-n át kapja); a `#worktree-check` a `02`, `03a`, `03b`, `05`, `06`, `07`, `08`, `09`, `09a`, `validate-quick-flow` fázis eleji munkafa-ellenőrzésébe; a `06`-ban a forrásfa félkész változása a megszakadás-folytatás szabályai szerint megy, a `lang/*/06-implement.md` `commit-kerdes` és `commit-javaslat` horgonya kivezetve. **A `D26` élő mérése** (headless, a demo-repó scratch-klónján, a `02` jóváhagyás utáni lezárása, kész piszkozat spec-kel, a telepítés a `main`-en): Claude Code (`claude -p`), Cursor (`cursor-agent -p --force`), Antigravity (`agy -p`) — mindhárom egyetlen körben, kérdés nélkül commitolt (`cycle-01: 02-spec`, tiszta munkafa) → **a projekt-szintű utasításfájl nem kell**, a telepítő jelölt blokkja ezért nem készült el (a döntés szerint: ha a skill elég, az utasításfájl kimarad). A Copilot CLI nem mérhető: a telepített projekttel el sem indul (lásd a `nyitott:` tételt). Próba: 24. zöld — a fázis-záró commit kérdés nélkül (három platformon); a PC3 élőben (Claude Code, a `03a` belépőjén — ugyanaz a közös szabály, mint a `07`-é): a ciklus mappájában maradt `02`-maradék kérdés nélkül `cycle-01: 02-spec` commitot kapott, a mappán kívüli `notes.txt`-re rákérdezett. (Az első Claude-futás egy valódi nyitott kérdésnél állt meg — a minőségi kapu, nem commit-kérdés —, a második egy mérési hibámon: a telepítés commitja a ciklus ágán ült, ezt az írási határ jogosan jelezte; a mérést javított előkészítéssel megismételtem.) |
| 2026-10-06 | `P15` kész. Kód: közös olvasó a `doc_parsers.py`-ban (`deploy_state`: `kész` · `under construction` · `nincs`, a mező hiányánál valós parancs → `kész`, `—` → `nincs`; ellentmondás: `kész` parancs / health-check / visszaállító parancs nélkül, vagy parancs a másik két állapotban; `builds_deployer`: a terv `**A ciklus a telepítőt építi:** igen` mezője); a `run-tests.py` és az `analyze-gate-check.py` saját `deploy_command`-ja erre állt át (a `dev-test` csak `kész` deploy mellett fut; `under construction` mellett `dev-test` sor csak a telepítőt építő ciklus tervében áll, más tervben `PH1`); új `run-tests.py --deploy-state` (az `00` 9.b kapuja és a `09` belépője; exit 0/2); a `--phase dev-test` a terv sorai mellé a `conventions.md` projekt-táblájának kimondott `dev-test` sorait is futtatja egy körben (azonos kategóriánál a ciklus sora nyer; a `results.json` `forras` mezője mutatja), a „nincs mit futtatni” csak akkor jön, ha mindkettő üres; a `cycle-status.py` `under construction` deploy mellett `Deploy: under construction` sort ír; a nyelvi kulcsok (`Deploy állapota`, `A ciklus a telepítőt építi`, a három érték, `cs_deploy`); a `lang-parity-check.py` 11.5-ös literál-ellenőrzése a `kész`/`nincs` értékű két kulcsot kivételként kezeli (a nyelv gyakori szavai, máshol más jelentésben — indokkal a scriptben). Szöveg (HU+EN): az `00` sablonjának deploy-szakasza (a három állapot, a `Deploy állapota` mező) és a `deploy-kerdes` (lesz-e, de még nem ismert → `under construction`), a 9.b lezáró pont (`--deploy-state` → `exit 0`; nem állít működő parancsot nem létező telepítőre); a `09` három ága (`under construction` → telepítés és dev-teszt nélkül beolvaszt, `deploy: under construction`; quick-flow ciklusban ugyanígy) és a két forrású dev-teszt; a `03a` szabálya a telepítőt építő ciklusra (a mező, `[P-…]` a manifestekre, a deploy-scriptre és a `conventions.md` deploy-szakaszára, a projekt-tábla állandó dev-teszt készlete — a `06` tervezett taskként tölti ki, ugyanannak a ciklusnak a `09`-e ezzel telepít); a `03b` `dev-test` szabálya. A PR-es utat nem érinti. Próba: 25. gépi része zöld (nem-építő ciklus `dev-test` sora → a lint és a kapu `PH1`; `under construction` mellett a dev-teszt `exit 3`, a `09` kihagyja; az építő ciklus terve elfogadott; a kitöltött szakasszal ugyanannak a ciklusnak a dev-tesztje a saját és az állandó készletet egy körben futtatja; egy későbbi ciklus saját sor nélkül az állandó készletet futtatja; a `kész` visszaállító parancs nélkül és az `under construction` parancssal hiba); a `09` viselkedési része élő próba nélkül marad (a döntést a fenti gépi olvasó hozza) |
| 2026-10-06 | `P16` kész. Dokumentáció (HU+EN, azonos szerkezettel): `full-flow.md` új 4.6 szakasza (mechanikus javítás vagy drift; a következő ciklus információja a roadmapba) és a hibaleírás szűkítése; `cycle-artifacts.md` új 10.3 szakasza (drift-fájlok, `Módosítások` napló, sorszám, beépítés) és a gépi tábla `Előfeltétel` sora (csak parancs, `\|`, minden soron futó lint, `${VAR}`); `self-healing-loops.md` (az `05` újrafutása és záró ellenőrzése; a validálás mechanikus javítása és driftje); `conventions.md` (kérdés nélküli commit PC2/PC3 — a mért eredménnyel; a Sonar-szakasz kötelező, `local` alap, `Sonar in CI`, új mezők; a statikus tábla `Fázis` oszlopa és SARIF-küszöbe; a `Deploy állapota` három értéke, az állandó dev-teszt készlet); `centralized-ci.md` (a PR körének drift-javaslata; a `Sonar in CI` a `P13`-ban); `model-selection.md` (a `P11`-ben); `skills-and-agents.md` és `ale-spec-directory-structure.md` (az új közös blokkok, a két új script, a kivezetett blokk ki). Meta-prompt: az állapot-bekezdés (a `list20` bekezdése után), a script-tábla (új sor: `drift-check.py`, `doc_parsers.py`; kiegészítve: `analyze-gate-check.py`, `run-tests.py`, `validate-gate-check.py`, `contract-guard.py`, `write-scope-check.py`, `failure-counter.py`, `static-checks.py`, `pr-round.py`, `cycle-status.py`, `sonar_common.py`), a közös-blokk tábla (`drift.md`, `commit-no-ask.md` be, `validation-failure-input.md` ki, `fixer-discipline.md` `FD1`–`FD7`), az új `7/s`, `7/t`, `7/u` elv a `7/r` után, a forrás 9. szakaszának szövegével |
| 2026-10-06 | telepítési próba (8./3.): `install.sh --platform <claude|cursor> --prompt-lang <hu|en> --project-lang <hu|en> --path <scratch> --force` — mind a négy kombináció `exit 0`; 22 skill és 12 ágens; az új scriptek (`drift-check.py`, `doc_parsers.py`) a platform scripts-mappájában; feloldatlan `INCLUDE` és `<status|field|sec:…>` token nincs; a telepített `drift-check.py` és `run-tests.py --deploy-state` a célprojektben fut (EN projektben `Deploy status: none`); a telepített `as-quick-flow` 443 / 445 sor; a soron belüli `commit-no-ask` beemelés feloldva. Egy angol nyelvtani hiba (a drift-kapu „a `awaiting approval`”) javítva, külön commitban |
| 2026-10-06 | élő (viselkedési) próbák, Claude Code headless, a demo-repó scratch-klónjain: **6.** zöld a második futásra — az elsőben a `07` a tervben le nem fedett, jóváhagyott `DoD-04`-et kódjavításként kezelte, a terv hiányát csak jelezte (driftet nem nyitott); a VD3b kiegészült („egy jóváhagyott `DoD-NN`, amelyet a terv egyetlen forgatókönyve sem fed le → `kimaradt` plan-drift, te nyitod meg”), és az ismételt futás: `plan-drift-01.md` `jóváhagyásra vár` → jóváhagyás → beépítés `(drift-01)` jelöléssel és `Módosítások` sorral → `implement-fixer` (RED → GREEN) → gyors kör → teljes kör `PASS`, `drift-check` `OK`; közben két keret-hiba került elő és javítva: a `validate-gate-check.py` CK1/RED1-je a drift-taskok futását a kör-mappák `check-log.md`-jéből is olvassa, és a `DRIFT` számláló-bejegyzés nem számít kör-blokknak; **12.** zöld (a `03b` lezáró EV8-pontja a hiányzó közös teszt-infrastruktúrát jelezte, `[P-TEST-INFRA]` + TA1-et javasolt, és kimondta, hogy az `05` után ez drift; a `06` része nem futott külön — a drift-ágát a 6. próba fedi); **15.** zöld (a `03b` a lezárt `05` után nem írt át, driftet ajánlott, az `új igény` miatt a következő ciklust javasolta); **24.** zöld (a `P14`-ben); **26.** nem váltható ki két elrendezésben sem (az `analyzer` egyik futásban sem tett bizonyíték nélküli keretrendszer-állítást — a `Must fix`-e dokumentum-ellentmondás volt, `fájl:sor` bizonyítékkal), `nyitott:` tétel; **27.** zöld (`max X = 1`, csak `Suggested` → javítás → záró ellenőrzés `--since HEAD`-del, új `Must fix` nélkül → `PASS`; egy új `Suggested` nyitva maradt, a szabály szerint). A determinisztikus próbák (1–5, 7–11, 13, 14, 16–23, 25, 28, 29) regressziója a javítások után is zöld |
| 2026-10-06 | `P17` kész (dokumentációs pótlás, HU+EN): `process-diagram.md` (a `07` ága: mechanikus javítás / drift / valódi megállás, a dev-teszt és a PR-kör nyila a megállásra), `alespec-sdlc.md` (új bekezdés a spec/terv hibájáról, a hibaleírás bedolgozása), `centralized-ci.md` (`exit 2`: drift-javaslat, drift-korlát), `cycle-artifacts.md` (`Javasolt fázis`), `quality-gates.md` (a Sonar-fejezet: kötelező szakasz, `local` alap token nélkül, automatikus indítás, `none` indoklással, `Sonar in CI`, `Fázis` oszlop, SARIF; az írás-hatókör validálási módja; új 20. szakasz: `--lint`/`PH2`, `contract-guard.py` szerkezeti összevetés, `drift-check.py`, az `05` újrafutásának kapcsolói), `lightweight-flow.md` (gyors statikus ellenőrzés a 3. fázis végén, a `conventions.md` táblájának lintje, nincs drift), `installation.md` (Cursor `--list-models`), `conventions.md` (Sonar „kötelező”), `self-healing-loops.md`, `full-flow.md` (ábra), a nyitólapok és a `quick-start.md` (a terv hibája nem visz vissza; a deploy `kész` állapota). Ellenőrzés: paritás default + `--strict`, docs-fa, termék-szöveg zöld; a 10 érintett mermaid-ábra `mmdc`-vel renderel. |
| 2026-10-06 | `P17` kiegészítés (a Felhasználó kérésére): a `09-merge-deploy-test` (HU+EN) kilépő kódjai a validálás modellje szerint — `exit 3` (cella- vagy helyőrző-hiba) helyben, mechanikusan javítva (`run-tests.py --lint`, a `plan.md`-nél `contract-guard.py`; zöld után csak a dev-teszt fut újra, a deploy nem), `exit 4` környezeti hiba (az EV5 feloldható esete mechanikus), `exit 2` konfigurációs hiány, javasolt fázis nélkül; a bukás-szakasz *Melyik fázisban* listájából és a `lang/{hu,en}/09-merge.md` folytató üzenetéből a `03b`/`03a` út kivezetve (a terv tartalmi hiánya → `06`, amely driftet nyit); a skill script-listájába a `contract-guard.py`; `alespec-sdlc.md` egy mondattal. Ellenőrzés: paritás default + `--strict`, docs-fa, termék-szöveg zöld, quick-flow 443/445. |

## 8. Végrehajtási utasítás (a végrehajtó ágensnek)

> **🔴 A teljes implementációt a tesztekkel együtt egy futásban, megállás nélkül végigviszed.** A Felhasználó kérése (2026-10-06): a végrehajtás addig tart, amíg minden csomag kész és minden próba lefutott — csomagok és szakaszok között **nem állsz meg** megerősítésért, összefoglalóért vagy „mehet tovább?” kérdésért.

1. **Bemenet:** ez a fájl (a döntések: 3. szakasz; a formátumok: 3.13; a prototípus: A. függelék) és a `prompts/improve-list20.1-tasks.md`. Mást nem kell kitalálnod: ha egy részlet itt nincs, a meglévő keret mintáját követed (a hasonló script, a hasonló skill-szakasz), és a napló-sorban megnevezed, melyiket.
2. **Sorrend (5. szakasz):** `P1` → `P2` → `P3` → `P7` → `P9` → `P10` (a `cycle-01` eredeti hibája) → `P4` → `P5` → `P6` → `P8` (a drift-modell) → `P11` → `P13` → `P14` → `P15` → `P16`. Minden csomag végén: a kötelező ellenőrzések (`lang-parity-check.py` default + `--strict`, `docs-tree-check.py`, `product-text-check.py`, a quick-flow ≤ 445 sora mindkét nyelven), a csomaghoz tartozó próbák (6. szakasz), a pipa a `-tasks.md`-ben, egy napló-sor (7. szakasz). Utána **azonnal** a következő csomag.
3. **Tesztek:** a 6. szakasz mind a 29 próbája lefut, valódi bemenettel, a scratchpadben épített fixture-ökkel (a flowx Java `plan.md` öt git-verziója, a Node tervek, az `alespec-demo`, az A. függelék határeset-táblája). A 29. (élő) próba a flowx Java repó **scratchpadbe klónozott másolatán** fut, az eredeti repóhoz nem nyúlsz — ehhez nem kell külön jel. Egy telepítési próba: `install.sh` egy scratchpad-projektbe, mindkét nyelven, legalább a `claude` és a `cursor` platformra.
4. **A `D26` élő próbája:** minden elérhető platform-CLI-vel (`claude`, `cursor-agent`, `agy`; ami nincs telepítve, azt „nem futtatható — a CLI hiányzik” sorral naplózod), headless módban, egy scratchpad-projekt `02` jóváhagyás utáni commitjára. Az eredmény dönti el, kell-e a projekt-szintű utasításfájl (`D26`).
5. **Mikor állhatsz meg — csak ezekben az esetekben, és akkor is a többi csomaggal folytatva:**
   - a specifikáció egy döntésre nem ad választ, és a meglévő keret mintája sem dönti el → a `-tasks.md`-be `nyitott:` tételként írod (mi, hol, milyen lehetőségek), és a többi csomaggal folytatod; a futás végén **egyben** kérdezel;
   - egy próbához hiányzó külső eszköz (podman, egy platform-CLI, hálózat) → a próba „nem futtatható — <ok>” sorral a naplóba, folytatás;
   - egy próba bukik → javítod, és újrafuttatod; ha háromszori javítás után is bukik, `nyitott:` tétel a hibakimenettel, és folytatás.
   A futás végén egyetlen összefoglaló: kész csomagok, próbák eredménye, `nyitott:` tételek.
6. **Fájlhatár:** a keret forrása (`prompts/skills-*`, `agents-*`, `shared-*`, `lang/`, `scripts/`, `ci/`, `models.json`), a `docs/`, az `install.sh` / `install.ps1`, a `meta-improve-prompts.md`; ebből a fájlból csak a 7. szakaszt (napló) és a `-tasks.md` pipáit írod. A flowx és a Node projekt csak olvasásra (és klónozva, a scratchpadben).
7. **Commit — csomagonként (a Felhasználó kérése, 2026-10-06):** minden csomag végén, az ellenőrzések és a próbák után egy commit az `improve-list20.1` ágon: `feat: improve-list20.1 <csomag> — <rövid leírás>`, benne a csomag pipája és napló-sora. Kérdés nélkül — ez a kérés a csomagonkénti commitra. A megszakadás-folytatás horgonya a `-tasks.md` pipái, a napló és az utolsó csomag-commit: újraindulás után az első nem pipált tételnél folytatod.
8. **A termék szövege (7. ellenőrzés):** a skillekbe, scriptekbe, doksiba nem kerül `list20.1`, `improve-list`, `L20.1-D<nn>`, `7/<betű>`, „próza”; a `product-text-check.py` őrzi.

## 9. A meta-prompt új elvei (a `P16` bemenete)

A `meta-improve-prompts.md` „Tervezési elvek” szakaszába, a `7/r` után, a meglévő elvek formájában (cím, eredet, tanulság, „Prompt-módosításnál…” kérdések). A `list20.1` állapot-bekezdése a `list20` bekezdése után.

**7/s. A jóváhagyott szerződést nem nyitjuk újra — a mechanikus hiba helyben javul, a tartalmi változás jóváhagyott drift (drift-modell)**
A flowx `cycle-01`-ben egy egysoros szöveghiba (magyarázat a gépi futtatási tábla cellájában) a `07`-ben megállította a validálást, és a keret szabálya szerint öt fázison át (`03b → 04 → 05 → 06 → 07`) lehetett volna kijavítani: a validálás a terv **minden** hibáját „nem javíthatónak” vette. Ugyanebben a ciklusban a `06` négy, a valóság kényszerítette eltérést (elérhetetlen base image, klaszter-korlát) szabályellenesen a `plan-input-from-prev.md`-be írt, mert a tervtől eltérésre nem volt csatornája. A feloldás: a jóváhagyás után **mechanikus** a változás, ha nem módosítja, mit kell teljesíteni, mit tesztelünk és mi az elvárt eredmény — ez bárhol, kérdés nélkül javul; minden más **drift**: sorszámozott, ok-kategóriás, a felhasználó által sorban (spec → plan → tasks) jóváhagyott módosítás, amely jóváhagyás után a dokumentum helyére épül, és amelyet a felfedező fázis végigvisz. A határt gép őrzi (`contract-guard.py`), nem az ágens ítélete. **Prompt-módosításnál három kérdés:** (a) visszaküldi-e az új szabály a felhasználót egy korábbi fázisba — ha igen, miért nem drift vagy mechanikus javítás? (b) ha egy szabály a jóváhagyott dokumentum írását engedi, ki őrzi gépiesen, hogy csak mechanikus változás történt? (c) ha egy script olvassa a dokumentumot, a változás a dokumentumba kerül-e — vagy egy mellékfájlba, amelyet a script nem lát?

**7/t. Amit egy script futtat, azt a tervezés végén, minden során ellenőrizni kell — és a kapu ugyanazzal a parserrel olvas, mint a futtató**
A hibás cellát a `05` hurkának fixere írta be, a kapu nem jelezte, mert cella-szintaxist nem ellenőrzött; a `06` egy hasonló hibát kijavított, de csak az `implement` fázisú sorokban, mert a futtató a fázis-szűrés **után** ellenőrzött — a `validate` sor hibája a `07`-ig rejtve maradt. A mérés közben kiderült, hogy a futtató és a kapu egy escape-elt pipe-ot (`\|`) **különböző** cellahatárnak lát. A feloldás: a táblát a tervezés végén, minden során, fázis-szűréstől függetlenül ellenőrzi egy statikus lint (a biztos hibák kötelező javítást kapnak); a lint minden fixer-visszatérés után is fut; és a futtató meg a kapu egy közös parser-modulból olvas. **Prompt-módosításnál három kérdés:** (a) ha egy dokumentum-részt script futtat, van-e ellenőrzés, amely **minden** sorát a tervezés végén nézi, nem csak azt, amelyiket az első futás kiválaszt? (b) a szabály ott van-e, ahol a hiba **keletkezik** (a fixer fix-módjában is), nem csak ott, ahol felfedezik? (c) a kapu és a futtató ugyanazt a parsert használja-e — vagy két olvasó, amelyek egyszer csendben eltérnek?

**7/u. A projekt-szintű döntés az `00`-ban születik, egyszer — ami még nem ismert, az kimondott állapot, nem hallgatás**
A `cycle-01`-ben a Sonar-kérdés a `06`-ban és a `07`-ben merült fel először, mert az `00` a `Sonar mode`-ot üresen hagyta, és tokenes scanner-parancsot írt, token nélkül; a deploy-szakaszba pedig működő parancsot írt egy telepítőre, amelyet csak a `cycle-01` épített meg, és amelyet utána senki nem frissített. A feloldás: a projekt-szintű kérdéseket (Sonar, biztonsági szkennerek, deploy) az `00` interjúja tisztázza, kötelezően; ami az elején még nem ismert, az **kimondott állapotot** kap (`Deploy állapota: under construction`), és azt a ciklus tölti ki, amelyik megépíti; ami a projekt-beállításból automatikusan elvégezhető (a helyi Sonar-konténer indítása), azt kérdés nélkül végzi el a script. **Prompt-módosításnál két kérdés:** (a) kérdez-e egy fázis olyat, amit az `00` egyszer eldönthetett volna? (b) ha egy `conventions.md`-mező értéke a projekt elején nem ismert, van-e rá kimondott „még nem kész” állapot, és melyik fázis tölti ki — vagy a mező kitalált értékkel indul?

## A. függelék — a cella-ellenőrzés prototípusa (a 2.3 M2 mérése)

A `P1` kiindulópontja. A mérés így ismételhető: `python3 -I celllint.py <keret>/prompts/scripts <forrás> …`, ahol a forrás fájl vagy `git:<repo>:<rev>:<útvonal>` (a 2.3 M2 korpusza: a flowx Java `specs/cycle-01-skeleton-health-deploy/plan.md` a `4d50e56`, `6b9e201`, `c6e00f3`, `d7acca0`, `6f3693a` commitokon és a mai állapot; a flowx Java és Node `conventions.md`; a Node `specs/cycle-{29,30,36,37,39,40,41}-*/plan.md`; az `alespec-demo` `conventions.md` és `specs/cycle-01-health/plan.md`). A végleges kódban a `G3` pontosítása (útvonalnak látszó token és idézőjeles szöveg nem számít) és a `G6` (cellaszám ≠ fejléc) már benne van — a prototípusban még nincs.

```python
#!/usr/bin/env python3
"""Prototípus: a gépi futtatási tábla celláinak statikus ellenőrzése (list20.1 D1)."""
import importlib.util, re, shlex, subprocess, sys
from pathlib import Path

SECTIONS = ["Gépi futtatási tábla", "Machine-readable run table", "Teszt-futtatás", "Test execution"]
STOPWORDS = {"zöld", "zold", "kész", "kesz", "pl.", "pl", "green", "ready", "vagy",
             "után", "utan", "e.g.", "eg.", "or", "after", "when", "ha", "lásd", "see"}
ACCENT = re.compile(r"[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]")
CELLS = [("elofeltetel", "Előfeltétel"), ("parancs", "Parancs"), ("takaritas", "Takarítás")]
EMPTY = ("", "-", "—", "n/a", "na", "nincs")

def load_run_tests(scripts):
    sys.path.insert(0, scripts)
    spec = importlib.util.spec_from_file_location("run_tests", Path(scripts) / "run-tests.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

def read_source(src):
    if src.startswith("git:"):
        _, repo, rev, path = src.split(":", 3)
        return subprocess.run(["git", "-C", repo, "show", f"{rev}:{path}"], capture_output=True, text=True).stdout
    return Path(src).read_text(encoding="utf-8")

def prep(cell):
    c = cell.replace("{round}", "specs/c/test-report/validate/round-01").replace("{phase}", "validate/round-01")
    c = re.sub(r"\$\([^()]*\)", "SUBST", c)
    return re.sub(r"\$\{[A-Za-z_][A-Za-z0-9_]*\}", "VAR", c)

def split_commands(cell):
    lex = shlex.shlex(cell, posix=True, punctuation_chars=";&|"); lex.whitespace_split = True
    cmds, cur = [], []
    for tok in lex:
        if tok in (";", "&&", "||", "|", "&"):
            if cur: cmds.append(cur)
            cur = []
        else:
            cur.append(tok)
    if cur: cmds.append(cur)
    return cmds

def lint_cell(raw):
    out = []
    if raw.strip().lower() in EMPTY: return out
    if "`" in raw: out.append(("G1", "biztos", "backtick-maradvány a cellában"))
    if re.search(r"(^|\s)\((?!\()", raw) and not re.search(r"\$\(", raw):
        out.append(("G2", "biztos", "önálló zárójel (zárójeles megjegyzés)"))
    try:
        subprocess.run(["sh", "-n", "-c", raw], capture_output=True, text=True, check=True, timeout=5)
    except subprocess.CalledProcessError as e:
        out.append(("S1", "biztos", "sh -n: " + (e.stderr.strip().splitlines() or ["hiba"])[-1][:90]))
    try:
        cmds = split_commands(prep(raw))
    except ValueError as e:
        out.append(("G0", "biztos", f"shlex: {e}")); return out
    for cmd in cmds:
        for tok in cmd:
            if ACCENT.search(tok) and " " not in tok: out.append(("G3", "heurisztika", f"ékezetes szó: {tok[:30]}"))
            if tok.lower() in STOPWORDS: out.append(("G4", "heurisztika", f"stopszó: {tok}"))
        first = cmd[0] if cmd else ""
        if re.fullmatch(r"[a-záéíóöőúüű]+\.", first.lower()) or first.lower() in STOPWORDS:
            out.append(("G5", "heurisztika", f"prózai első token: {first}"))
    return out

def main():
    scripts, sources = sys.argv[1], sys.argv[2:]
    rt = load_run_tests(scripts); total = flagged = 0
    for src in sources:
        text = read_source(src); rows = []
        for s in SECTIONS:
            rows = rt.parse_matrix(text, section=s)
            if rows: break
        if not rows: print(f"## {src}: nincs gépi tábla"); continue
        print(f"## {src}: {len(rows)} sor")
        for r in rows:
            for key, name in CELLS:
                raw = r.get(key, "")
                if raw.strip().lower() in EMPTY: continue
                total += 1; fs = lint_cell(raw)
                if fs:
                    flagged += 1
                    for code, kind, msg in fs:
                        print(f"  {code} [{kind}] {r['kategoria']}/{name}: {msg}  ← {raw[:80]!r}")
    print(f"\nÖSSZESEN: {total} nem üres cella, {flagged} jelzett cella")

if __name__ == "__main__":
    main()
```

**A határeset-tábla** (a 2.3 M2 utolsó sora és az M3 pipe-hibája; a `P1` regressziós fixture-je):

```md
# Plan

### Gépi futtatási tábla

| Kategória | Típus | Előfeltétel | Parancs | Eredményfájl | Formátum | Takarítás | Környezet | Fázis |
|---|---|---|---|---|---|---|---|---|
| a1 | gyors | `echo "kész a stack"` | `./gradlew test` | x | junit | — | local | validate |
| a2 | gyors | `curl -fsS https://h/health \| jq -e '.status=="UP"'` | `npm test` | x | junit | — | local | validate |
| a3 | gyors | `export TOKEN=$(python3 get_token.py) ; test -n "$TOKEN"` | `npm test` | x | junit | — | local | validate |
| a4 | gyors | `a "x;y" ; b` | `npm test` | x | junit | — | local | validate |
| a5 | gyors | — | `./gradlew test zöld` | x | junit | — | local | validate |
| a6 | gyors | — | `./gradlew test ready` | x | junit | — | local | validate |
| a7 | gyors | `docker compose up -d && sleep 5` | `pytest -k "not slow" tests/` | x | junit | `docker compose down` | local | validate |
| a8 | gyors | — | `pytest tests/teszt_ékezet.py` | x | junit | — | local | validate |
```

Elvárt a végleges lint után: `a5` → `G3`/`G4`, `a6` → `G4`; `a2` egy cella, a pipe a parancsban, az oszlopok nem csúsznak (ma a `run-tests.py` itt csúszik); `a4` → két parancs; `a1`, `a3`, `a7`, `a8` → 0 jelzés (`a8` ma a prototípusban hamis `G3`).

## B. függelék — dokumentációs pótlás (`P17`, a végrehajtás után felvéve)

A végrehajtás után (2026-10-07) a teljes dokumentációs fa átnézése kimutatta, hogy a `P16` csak a közvetlenül érintett oldalakat frissítette; több oldalon a kör előtti működés állt. A pótlás a kör saját fájlhatárán belül marad (`docs/`, a nyitólapok), HU+EN, ugyanazokkal az ellenőrzésekkel.

| oldal (HU + EN) | mi hiányzott vagy ellentmondott |
|---|---|
| `process-diagram.md` | a `07` ábrája: az eszkalációs ág „hibaleírás a 03/02-nek”, a megállás „a javasolt fázis újranyit” → a terv hibája mechanikus javítás vagy drift, a hibaleírás a valódi megállás |
| `alespec-sdlc.md` | „a `failed-validation-NN.md` ugyanígy működik” (a fogadó fázis újranyit) → csak a `06`-ra (kódhiba) igaz |
| `centralized-ci.md` | az `exit 2` listája: „tábla-hiba”, „terv- vagy spec-hiba” → a tábla mechanikus javítás, a tartalmi hiba drift-javaslat |
| `cycle-artifacts.md` | a hibaleírás sora: a `Javasolt fázis` régi értékkészlete |
| `quality-gates.md` | a Sonar-fejezet (opcionális szekció, kézi indítás) → kötelező szakasz, `local` alap, automatikus indítás, `Sonar in CI`, SARIF, `Fázis` oszlop; hiányzott: `PH2` / `--lint`, `drift-check.py`, a `contract-guard.py` szerkezeti összevetése, az `analyze-gate-check.py` új kapcsolói |
| `lightweight-flow.md` | a quick-flow-ban nincs drift (a `spec-plan.md` közvetlenül javítható, a gyengítést a `contract-guard.py` jelzi); a `conventions.md` táblájának lintje; a gyors statikus ellenőrzés a 3. fázis végén |
| `installation.md` | a Cursor-ág: a `cursor-agent --list-models` ellenőrzés |
| `README-HU.md` / `README.md`, `quick-start.md` | a `07`: a terv hibája nem visz vissza tervezési fázisba |
| `conventions.md` *(a végrehajtás közben talált)* | a Sonar-szakasz címkéje „opcionális szekció”, a `local` mód „automatikusan előállított tokennel” — ellentmondott a `P16`-ban hozzáfűzött „kötelező” mondatnak |
| `self-healing-loops.md` *(a végrehajtás közben talált)* | a nem javítható esetek listája (a tábla hibája és a terv hibája megállásként), a hibaleírás `Javasolt fázis` értékei (`04`/`03b`/`03a`/`02`), „a fogadó fázis újranyitja a saját dokumentumát”, a paramétertábla „eszkaláció a `03`/`02`-höz” sora, a hurok-ábra eszkalációs nyila |
| `full-flow.md` *(a végrehajtás közben talált)* | a fő ábra `07`-ága: „tervezési hiba → `failed-validation-NN.md` (javasolt fázis: `03/02`)” |
| `quality-gates.md` 19. szakasz *(a végrehajtás közben talált)* | az írás-hatókör kapu validálási módja a `spec.md` / `plan.md` / `tasks.md` írását tiltottnak írta — a `write-scope-check.py` a kör óta engedi (a határt a `contract-guard.py` őrzi) |
| `skills-{hu,en}/09-merge-deploy-test.md`, `lang/{hu,en}/09-merge.md` *(a végrehajtás után, a Felhasználó kérésére)* | a dev-teszt `exit 2/3/4`-énél „a helyes fázis a `03b`”, a bukás-szakaszban „a terv hibája → `03b` / `03a`”, a folytató üzenetben `/as-write-test-plan` / `/as-write-code-plan` → a cellahiba helyben javul, a környezeti hiba javasolt fázis nélkül áll meg, a terv tartalmi hiánya a `06`-hoz kerül (drift) |
