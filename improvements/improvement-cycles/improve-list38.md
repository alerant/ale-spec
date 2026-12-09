# `list38` — a párhuzamos task-jelölés valóban megjelenik; gyakorló módban az elemzés egy kör után, a megállt validálás kérdéssel továbbenged; a visszaküldési pingpong gépiesen lehetetlen; a list37 maradékai

> **Állapot:** `Specifikáció alatt` (2026-12-09) — felvéve a `brainstorm: 18` munkafájlból, hét nyitott kérdéssel
> **Branch:** `improve-list38`
>
> A kör célja a Felhasználó szavaival (2026-12-09, az `improvements/brainstorm/18-parhuzamos-taskok-es-list37-nyitottak.md`
> munkafájl): *„a `04-write-tasks` a független feladatokat valóban jelölje `⟂`-vel, hogy a `06` párhuzamosan szerkeszthesse
> őket”*; gyakorló módban *„az analízis ne küldjön vissza sehova, készítse el a riportot egy kör után, és utána engedjen tovább
> a `06`-ra, akkor is, ha talált `Must fix` tételt”*; a `04` ↔ `03a`/`03b` visszaküldési pingpong ellen *„fontos, hogy ez ne
> tudjon előfordulni még Copilottal sem”*; gyakorló módban *„a validálás ne tudja megakasztani a folyamatot … kérdezzen rá …
> és a ciklust lezártra lehet állítani — csak gyakorló módban, és minden kapu vegye figyelembe”*; és a list37 nyitva hagyott
> tételei ne vesszenek el. Kiinduló pont: `main` `d2e1eb29`.

## 1. A kör hatóköre

**Benne:**

- **A párhuzamos jelölés (`⟂`):** a `04` szabálya mérhető feltétellel (rendes és gyakorló `04`, mindkét nyelv), a gépi kapu
  egy nem blokkoló jelzése a hiányzó jelölésre.
- **Gyakorló `05`:** egyetlen elemzési kör, javító lépés és záró ellenőrzés nélkül; gyakorló elfogadással zár, és a `06`
  (meg minden, ami az elemzés ítéletét olvassa) ezt elfogadja — csak gyakorló telepítésben.
- **A visszaküldési pingpong gépies megszüntetése:** egy új script, amelyen át **egyedül** írható visszaküldött tétel; egy
  futás egy köteg; kemény korlát küldő → célfázis páronként; gyakorló módban nincs visszaküldés; a kapu elutasítja a
  kézzel írt tételt. Mellé a szabály (`NX3`) bővítése: előbb minden hiány összegyűjtése, és küszöb — a fázis által eldönthető
  apróság feltevés, nem visszaküldés.
- **Gyakorló validálás végleges megállása:** a megállás ága kérdez, és igen esetén a ciklus gyakorló elfogadással lezárul;
  minden kapu egyetlen közös függvényből olvassa a gyakorló elfogadást.
- **A list37 maradékai:** a `03b` belépő kapujának kis rése, az `E16` szűkített élő próbája, a natív Windows-próba sorsa,
  és a kör eleji alap-futás a keret-tesztben.

**Kívül:**

- A `06` párhuzamos szerkesztésének nyereségmérése élő futással (a munkafájl 3. mérési pontjának második fele): a `06`
  szabálya (`prompts/skills-hu/06-implement.md:248`) ma is helyes, a hiány a `04`-ben van; élő mérés csak a `Q6` válasza
  szerint.
- A quick-flow (`as-quick-flow`): nincs `⟂` jelölése és nincs visszaküldése (7/o kérdés megválaszolva: a szabály nem
  érvényes rá; 7/q: a mérete nem nő).
- A rendes (nem gyakorló) `05` és `07` hurka: nem változik; a gyakorló elfogadás rendes telepítésben semmit nem lazít.

## 2. A mért állapot (2026-12-09, `main` `d2e1eb29`)

### 2.1 A párhuzamos jelölés

- **A szabály ma** — `prompts/skills-hu/04-write-tasks.md:191` (en `:191`): *„ha egy task egy másikkal egyszerre
  elvégezhető …, jelöld `⟂ Tkkk` suffixszel. Csak akkor jelöld, ha a párhuzamosítás valóban időt takarít meg.”* — a modell
  belátására bízza. `:193`: a `[CHECK]` soha nem párhuzamos a saját tesztjével. A gyakorló `04`
  (`prompts/skills-hu/training/04-write-tasks.md:116`, en `:116`): *„csak diszjunkt fájlhalmazú taskok között”* — szintén
  nem kötelező.
- **A kapu csak a hibás jelölést bünteti** — `prompts/scripts/analyze-gate-check.py:474` `check_parallel_symmetry`
  (`T4`, egyirányú `⟂` → `Must fix`). A **hiányzó** `⟂`-re nincs ellenőrzés; a `T`-kódok közül `T1`–`T6` foglalt, `T7` szabad.
- **A `06` oldala** — `prompts/skills-hu/06-implement.md:248–249` (en ugyanott): `⟂ Tkkk` → *„hívd meg mindkét szerkesztést
  párhuzamosan”*. Helyes, nem változik.
- **A dokumentáció** — `docs/{hu,en}/cycle-artifacts.md:375` *Párhuzamos feladatok (`⟂`)* öt példával.
- **Mérés a valódi ciklusokon** (a gépen lévő projektek `specs/cycle-*/tasks.md` fájljai, `grep -c '⟂'` / a task-sorok
  száma, 2026-12-09): 45 nem üres `tasks.md`-ből **12**-ben van `⟂` — mind a régebbi ciklusokban (pl. egy 33 taskos lista
  20 jelöléssel, egy 46 taskos 14-gyel); a későbbi ciklusokban szinte eltűnt: az egyik projekt `cycle-30` utáni 9 listájából
  egyben (4 jelölés), egy másik projekt mind a 13 listájában (8–153 task) **nulla**. Az ötletgyűjtés élő esete (egy
  edu-projekt 323 soros `tasks.md`-je, a `glab api`-val olvasva) szintén nulla — benne `T006`–`T008` (három `[RED]` három
  külön tesztfájlba) és `T023`–`T032` (tíz `[RED]` integrációs teszt, mind külön `*IT.java`) jogosan jelölhető lett volna.
  A tendencia: a „csak ha valóban időt takarít meg” mondat mellett a modell a biztonságos utat választja.

### 2.2 Gyakorló `05`

- `prompts/skills-hu/training/05-analyze.md` (410 sor, en 410): `:57–62` két elemzés → egy javító lépés célfázisonként
  (`02` → `03` → `04` fixer) → 2. iteráció záró ellenőrzésként (`--since HEAD`) → `PASS` / `FAIL`. Frontmatter `:15–17`: a
  három fixer subagent.
- A `FAIL` ág megáll: `:381–398` — `[analyze-loop]` marad, `after_analyze --stopped`, `phase-commit.py --phase 05 --no-close`,
  kérdés a folytatásról.
- A `06` belépője `PASS`-t kér: `prompts/skills-hu/06-implement.md:7` (frontmatter), és a `:74` a riport
  `<field:f_analyzed_state>` mezőjét olvassa. **Gépi kapu nincs rá** — a `PASS`-t csak a próza kéri.
- Az elemzés ítéletét olvasó scriptek: `analyze-gate-check.py --report-only` (RC1–RC10, `:4934`), `cycle-status.py:352`
  (`ph_analyze`), `phase-close.py:435`; és a `manual-test-plan` belépője (MT1, `analyze-report.md` = `PASS`).
- Minta: a gyakorló `07` már ismeri a gyakorló elfogadást (`prompts/skills-hu/training/07-validate.md:14`, a végállapot
  `PASS (gyakorló elfogadás)` — `training-round.py:691`).

### 2.3 A visszaküldés

- A szabály: `prompts/shared-hu/input-from-next.md` (40 sor, `NX1`–`NX5`); `NX3` (`:27`): *beír, szól, parancsot ad, megáll* —
  nem kéri az összes hiány előzetes összegyűjtését; `NX1` (`:12`) csak a felhasználó által egy válasszal eldönthetőt veszi ki,
  a fázis által eldönthető apróságot nem.
- A `04`: `prompts/skills-hu/04-write-tasks.md:112`, `:308–309` (nem specifikálható task → visszaküldés `03a`/`03b`-nek);
  a gyakorló `04` (`training/04-write-tasks.md:139`) ugyanígy megáll és visszaküld. A gyakorló `03a` (`:96`, `:271`) a
  `02`-nek, a gyakorló `03b` (`:107`, `:256`) a `03a`-nak / `02`-nek küld vissza.
- **A tételt a modell írja kézzel** — `prompts/scripts/` alatt nincs író script; a kapu csak olvas:
  `doc_parsers.open_send_back_items` (`doc_parsers.py:1992`) és `analyze-gate-check.py:4777` `check_send_back` (`NX4`: nyitott
  tétel → `Must fix`). Nincs felső korlát, nincs kötegfogalom; `NX6` szabad kód.
- **Az élő eset** (az ötletgyűjtés mérése, egy edu-projekt `plan-input-from-next.md`-je, 2026-12-09): öt tétel, az
  N02–N05 egyenként a `04`-től; 13:33 és 14:02 között hét `03a`/`03b` futás felváltva, `tasks.md` még nem született. Az
  N04 (ellentmondó mondat) és az N05 (egy ellenőrzés futtatási módja) a `04` által is eldönthető lett volna. A keret:
  `v5.0.0+21`, gyakorló mód, a `02` és a `03b` Copilottal.
- Egy másik résztvevő esete (a `03b` → `02` visszaküldés egy merge utáni DoD miatt): a list37 `P14` (`doc_parsers`
  `dod_outside_cycle`, `doc_parsers.py`-ban 1 találat) már kezeli — ez a kör csak az `E` próbában ellenőrzi.

### 2.4 Gyakorló validálás megállása

- `prompts/skills-hu/training/07-validate.md:83`: a 2. kör után a nyitott tételek gyakorló elfogadással maradnak; *„megállás
  csak nem javítható okból”*. A megállás ága `:196–215`: `round-log.py … --final "FAIL (megállt)"`, `failure-counter.py
  --result STOP`, `failed-validation-NN.md`, és nincs elfogadás — a ciklus áll.
- `prompts/scripts/training-accept.py` (96 sor): csak lezárt kör utáni nyitott tételekre ad rekordot (`exit 1`, ha nincs
  lezárt kör), nem gyakorló telepítésben `exit 2`; az `active()` függvény a rekordot az utolsó lezárt körre érvényesíti.
- **Kik olvassák ma a gyakorló elfogadást:** két **másolt** betöltő — `cycle-status.py:289` és `validate-gate-check.py:144`
  `training_accepted()` (mindkettő `importlib`-bel tölti be a `training-accept.py`-t) —, és a `training-round.py` (`:505`,
  `:685`).
- **Kik olvassák az ítéletet, de az elfogadást nem:** `phase-close.py:629` `validated()` és `pr-round.py:221`
  `_green_round()` — mindkettő az utolsó lezárt kör **eredményét** nézi (`"pass" in closed[-1]["result"]`); a gyakorló
  elfogadás utáni kör eredménye `FAIL`, a `PASS (gyakorló elfogadás)` csak a riport végállapota → **a mai elfogadást sem
  látják** (mért rés, nem csak a megállásra). A `08` belépője (`08-doc-sync.md:77`) és a `09` belépője
  (`09-merge-deploy-test.md:81`) prózában a `<status:done>`-t kéri — ezt a gyakorló elfogadás ma is beállítja.

### 2.5 A list37 maradékai

- **`E16`** (`improve-list37.md:535`, `:620`, `:627`): élő gyakorló ciklus `02`–`09` gépi ágenssel — a Felhasználó
  döntésével nem futott; nyitott.
- **Natív Windows-konzol / Windows PowerShell 5.1** (`improve-list37.md:618`, `:627`): a `pwsh`-konténerben zöld; a natív
  konzol konténerben nem mérhető.
- **A `03b` belépője** (`prompts/skills-hu/03b-write-test-plan.md:141`, en ugyanott): *„A kód-tervet NEM javítod”* a
  `--plan-code-only` `exit 1` ágán; a kis rés helyben javítása (list37) csak a terv-írás közben él, a belépő kapu bukásán nem.
- **A záró keret-teszt** (`improve-list37.md:619`): 960 pass · 165 fail; a bukásokból 16 a `main`-en is bukott (elavult
  T1/T1′ várakozás) — a kör nem látta előre, mi az öröksége.

### 2.6 A tesztek

- `tests/lib/t0scripts.py:11839` `REQUIRED_SCRIPT_CASES`; a gyakorló elfogadás esete `:11490` (`training-accept.py` rendes →
  `2`, gyakorló → `0`). A gyakorló telepítés szerkezete: `tests/lib/t0.py:990` `training_content_problems`, `:1059`
  `_training_case`.

## 3. Döntések

**A párhuzamos jelölés**

- **`L38-D1` — a `04` szabálya mérhető feltétellel.** Egy csoporton belül a `[RED]` / `[GREEN]` taskok, amelyek **külön
  fájlba írnak, és nincs köztük függőség** (egyik sem hívja / importálja a másik termékét), **kötelezően** `⟂`-t kapnak;
  a kihagyás a kivétel, a csoport fejléce alatt egy sorral: `<field:f_no_parallel>: <fél mondatos indok>` (új kulcs a
  `status-keys.json`-ban, hu/en). A „csak ha valóban időt takarít meg” mondat kikerül. Rendes és gyakorló `04`, mindkét nyelv;
  a `lang/{hu,en}/04-write-tasks.md` példája kiegészül egy jelölt `[RED]`-hármassal. *(A szigorúság a `Q1` válaszától függ.)*
- **`L38-D2` — a kapu nem blokkoló jelzése (`T7`).** `analyze-gate-check.py`: egy csoportban ≥ 3 egymást követő `[RED]` /
  `[GREEN]` task, amelyek fájl-oszlopai diszjunktak, `⟂` nélkül és `<field:f_no_parallel>` sor nélkül → `<status:suggested>`
  (a függőséget a kapu nem látja — ezért nem `Must fix`). Az üzenet a `ui` táblából (`ag_task_parallel_missing`), a `05`
  így felhozza; a gyakorló profil is méri (javaslat, nem blokk).

**Gyakorló `05`**

- **`L38-D3` — egyetlen kör.** A gyakorló `05`: a mechanikus kapu + a két elemzés + a riport kapuja (`--report-only`), utána
  **nincs** fixer-hívás, javító lépés, záró ellenőrzés és kérdés. A riport minden tételt tartalmaz (`Must fix` / `Suggested`
  / `Nice to have`, a javítási javaslattal és a célfázissal). A frontmatterből kikerül a három fixer subagent és az
  `iter-NN/analyze-task.md` kimenet; a fájl rövidül.
- **`L38-D4` — gyakorló elfogadás.** Új zárás: ha maradt `<status:must_fix>`, a riport státusza `<status:pass_training>`
  (új kulcs: hu `PASS (gyakorló elfogadás)`, en `PASS (training acceptance)` — a `07` végállapotával azonos szó), a fejléc
  és a záró üzenet kimondja, hány `Must fix` maradt nyitva, és hogy ezek rendes módban megállítanák a ciklust. Tiszta
  elemzésnél `PASS`. Az `after_analyze` pont mindkét esetben a PASS-ágon fut (`--stopped` nélkül); a záró farok a `06`-ot adja.
- **`L38-D5` — az elemzés ítéletének olvasói elfogadják, csak gyakorló telepítésben.** A `06` belépője (frontmatter `:7`
  és a belépő lépés), a `manual-test-plan` belépője (MT1), az `analyze-gate-check.py --report-only` RC-szabályai, a
  `cycle-status.py` (`ph_analyze`) és a `phase-close.py` (`05`-ág) a `<status:pass_training>`-et gyakorló telepítésben
  `PASS`-nak veszik, rendes telepítésben ismeretlen státusznak (`exit 2` / megállás). A telepítés módja a
  `training_banner.training_mode()`-ból.
- **`L38-D6` — a nyitva maradt `Must fix` a `06`-nak.** *(A `Q2` válaszától függ.)*

**A visszaküldési pingpong — gépiesen**

- **`L38-D7` — egyetlen író: `input-from-next.py`.** Új script (`prompts/scripts/input-from-next.py`), alparancsok:
  `add --cycle <mappa> --from <fázis> --to <fázis> --items-file <json>` (egy köteg: az összes tétel egy hívásban; a
  script írja a tételeket a `lang/<L>/input-from-next.md#NX2-tetel-formatum` alakjában, mindegyik mellé egy gépi
  sort: `<!-- nx: <küldő>→<cél> köteg=<n> -->`), `close --cycle --id <azonosító> --note <szöveg>` (a fogadó lezárása),
  `check` (a korlát és az érvényesség, a kapu ezt hívja modulként), `status` (kötegek páronként). Minden szöveg a `ui`
  táblából. A `REQUIRED_SCRIPT_CASES`-be kerül.
- **`L38-D8` — kemény korlát.** A script a fájl gépi soraiból számol, nem a modell: küldő → célfázis páronként a második
  köteg után *(a pontos szám a `Q3` válaszától függ)* `add` → `exit 1`, és kiírja a kiutat (*„dönts feltevéssel, a
  döntés a saját `*-questions.md`-be lezárt kérdésként kerül; vagy tegyél fel a felhasználónak egy kérdést ajánlással”*).
  Ugyanaz a köteg-sorszám nem nyitható újra, amíg az előző köteg nyitott tétele áll (`exit 1`).
- **`L38-D9` — a kapu elutasítja a kézzel írt tételt (`NX6`).** `analyze-gate-check.py`: egy `*-input-from-next.md` tétel
  gépi sor nélkül → `Must fix`, a javító paranccsal (*a tételt az `input-from-next.py add` írja*). A `doc_parsers.
  open_send_back_items` a gépi sort is visszaadja (`batch`, `pair`). Régi, gépi sor nélküli nyitott tételt nem tűrünk el
  (a felhasználóval javíttatjuk, a hibaüzenet megmondja, hogyan).
- **`L38-D10` — gyakorló módban nincs visszaküldés.** A script `training_mode` mellett minden `add`-ot elutasít (`exit 1`,
  saját üzenettel: *gyakorló módban a fázis dönt*). A gyakorló `03a`, `03b`, `04` szövegéből kikerül a visszaküldés ága;
  helyette a `shared/training-decisions.md` szerint dönt, és a döntés lezárt kérdésként a saját `*-questions.md`-be kerül
  (`<status:training_model_decision>`).
- **`L38-D11` — a szabály (`NX3`, `NX1`) bővítése, mindkét nyelven.** (a) **Mindent egyszerre:** a küldő a visszaküldés
  előtt végigmegy a teljes bemeneten, és minden hiányt **egy** `add` hívásban ad át. (b) **Küszöb:** csak az a hiány megy
  vissza, amely nélkül a fázis nem tud dolgozni (nincs fájl, nincs elfogadási feltétel, két különböző viselkedés közül kell
  választani); az ellentmondó mondatot és a végrehajtási részletet a fázis maga dönti el, **feltevésként**, lezárt
  kérdésként a saját `*-questions.md`-jébe (`→ feltevés: …`), és az `05` elemzése ellenőrzi. (c) Ha a script `exit 1`-et ad
  (korlát), a fázis a kiírt kiutat követi — nem próbálkozik újra. A rendes `03a`, `03b`, `04` a scriptet hívja.

**Gyakorló validálás megállása**

- **`L38-D12` — kérdés a megállásnál (csak gyakorló mód).** A gyakorló `07` és a gyakorló `validate-quick-flow` megállás-ága
  a hibaleírás megírása után egy kérdést tesz fel, ajánlással (`igen`): *„Gyakorló módban a ciklus ennek ellenére lezárható:
  a hibaleírás megmarad, a riport `FAIL (megállt)` marad, a ciklus gyakorló elfogadással továbbmegy. Lezárjam?”* — igen →
  `training-accept.py --stopped` rekord; nem → a mai megállás. *(A hatókör — a `09` dev-teszt hurka és a PR-kör — a `Q4`
  válaszától függ.)*
- **`L38-D13` — egy rekord, egy script.** `training-accept.py --stopped --failure <failed-validation-NN.md>`: a megállt kör
  és a hibaleírás a rekordban (`stopped: true`); csak gyakorló telepítésben (`exit 2` egyébként); kör nélkül is
  (ha a megállás az első kör előtt történt). A skill csak a felhasználó igenje után hívja.
- **`L38-D14` — minden kapu egy közös függvényből.** Új modul-függvény: `training_banner.training_accepted(cycle, folder)` →
  a rekord vagy `None`; nem gyakorló telepítésben mindig `None`. A két másolt betöltő (`cycle-status.py:289`,
  `validate-gate-check.py:144`) helyett ezt hívja minden olvasó: `validate-gate-check.py`, `cycle-status.py`,
  `training-round.py`, `phase-close.py` `validated()`, `pr-round.py` `_green_round()` / `fresh_decision`, és a `08` / `09`
  belépője (a szövegük a közös függvény kimenetére hivatkozik). Az elfogadás mellett a `FAIL (megállt)` figyelmeztető sor,
  nem blokk. **Ez a mai, körkorlát utáni elfogadás rését is zárja** (2.4: a `validated()` és a `_green_round()` ma sem látja).
- **`L38-D15` — lezárt állapot.** Igen után a tervezési dokumentumok `<status:done>` (mint a mai gyakorló elfogadásnál), a
  `cycle-status.md` kimondja: *„lezárva gyakorló elfogadással (a validálás megállt)”* (új `ui` kulcs).
- **`L38-D16` — rács-teszt.** T0 eset: felsorolja a `prompts/scripts/` alatti scripteket, amelyek a validálás ítéletét
  olvassák (`round_report.closed_rounds` / `last_closed_round` / `report_path(…, "validate")` hívók), és bukik, ha egy
  közülük nem a `training_banner.training_accepted`-et hívja, vagy ha bárhol újra megjelenik egy saját `training-accept.py`
  betöltő.

**A list37 maradékai**

- **`L38-D17` — a `03b` belépője.** *(A `Q5` válaszától függ.)*
- **`L38-D18` — az `E16` szűkített élő próbája.** *(A `Q6` válaszától függ.)*
- **`L38-D19` — a natív Windows-próba.** *(A `Q7` válaszától függ.)*
- **`L38-D20` — alap-futás a kör elején.** Az `asdev-impl-improvement-from-spec` első lépése: ha a `tests/results/` alatt
  nincs `auto` futás a kör kiinduló `main` commitján, lefuttatja (`--type auto`, a kiinduló commit munkafájában), és a
  bukó esetek listáját a Napló „örökölt bukások” sorába írja; a záró futás ítélete nem változik (`can-merge` zöldet kér),
  de a kör a saját bukásait az örököltektől elválasztva látja. `framework-development.md` 6.5 és a skill szövege.

## 4. Kérdések

| # | Kérdés | Állapot | Válasz | Hova került |
|---|---|---|---|---|
| `Q1` | A `⟂` szabály szigorúsága: kötelező jelölés kivétel-sorral + a kapu nem blokkoló jelzése (`T7` `Suggested`), vagy marad ajánlás, csak a kapu jelez? | nyitva | — | `L38-D1`, `L38-D2` |
| `Q2` | Gyakorló `05`: a nyitva maradt `Must fix` tételekből kapjon-e a `06` valamit (pl. egy `implement-input-from-prev.md` figyelmeztetést), vagy csak a riportban maradnak? | nyitva | — | `L38-D6` |
| `Q3` | A visszaküldési korlát rendes módban: küldő → célfázis páronként hány köteg (1, vagy 1 + 1 újabb)? | nyitva | — | `L38-D8` |
| `Q4` | A megállt gyakorló validálás lezárása: csak a `07` / `validate-quick-flow` megállás-ágán, vagy a `09` dev-teszt hurkán és a PR-körön (`09b`) is? | nyitva | — | `L38-D12` |
| `Q5` | A `03b` belépő kapujának kis `Must fix` rése (a kód-félben) javítható-e helyben, ugyanazzal az egy jóváhagyással, mint a terv-írás közbeni kis rés? | nyitva | — | `L38-D17` |
| `Q6` | Élő próbák: fusson-e az `E16` szűkített változata (`02`–`04` gyakorló módban, egy apró projekten) és a pingpong-eset visszajátszása Copiloton is — tokenköltséggel, a Felhasználóval? | nyitva | — | `L38-D18`, 6. |
| `Q7` | A natív Windows-konzol / PowerShell 5.1 próbája: nyitva marad (egy Windows-gépen, a Felhasználóval), vagy elengedjük a konténeres eredménnyel? | nyitva | — | `L38-D19` |

## 5. Végrehajtási csomagok

| # | Mit | Döntések |
|---|---|---|
| `P1` | a `⟂` szabály: `04` (hu, en), gyakorló `04` (hu, en), `lang/{hu,en}/04-write-tasks.md` példa, `status-keys.json` (`f_no_parallel`, `ag_task_parallel_missing`); `analyze-gate-check.py` `T7`; T0 esetek (jelölt / jelöletlen / kivétel-sor / függő pár) | `L38-D1`, `L38-D2` |
| `P2` | gyakorló `05` egy kör: `training/05-analyze.md` (hu, en) átírása, `<status:pass_training>` kulcs; az olvasók: `06` (hu, en, frontmatter + belépő), `manual-test-plan` (hu, en), `analyze-gate-check.py --report-only`, `cycle-status.py`, `phase-close.py`; T0 (`training-mode/*` szerkezet: egy iteráció, nincs fixer), szkript-esetek (rendes telepítésben a gyakorló státusz megáll) | `L38-D3`–`L38-D6` |
| `P3` | `input-from-next.py` (`add`, `close`, `check`, `status`), `doc_parsers` (gépi sor, `batch`, `pair`), `analyze-gate-check.py` `NX6`, `ui` kulcsok; T0 esetek (köteg, korlát, kézzel írt tétel, gyakorló elutasítás, régi tétel üzenete), `REQUIRED_SCRIPT_CASES` | `L38-D7`–`L38-D9` |
| `P4` | a szabály: `shared/input-from-next.md` (hu, en) `NX1`/`NX3`, `lang/{hu,en}/input-from-next.md`; a rendes `03a`, `03b`, `04` (hu, en) a scriptet hívja; a gyakorló `03a`, `03b`, `04` (hu, en) visszaküldés nélkül, `training-decisions` szerint | `L38-D10`, `L38-D11` |
| `P5` | `training_banner.training_accepted`; a két másolt betöltő ki; `validate-gate-check.py`, `cycle-status.py`, `training-round.py`, `phase-close.py`, `pr-round.py` rá; a `08`, `09` belépő szövege (hu, en); T0 rács-teszt | `L38-D14`, `L38-D16` |
| `P6` | a megállás kérdése: gyakorló `07`, gyakorló `validate-quick-flow` (hu, en); `training-accept.py --stopped --failure`; `cycle-status.py` szöveg; T0 esetek (rendes → `2`, gyakorló → rekord, a kapuk átengednek, rendes módban megállnak) | `L38-D12`, `L38-D13`, `L38-D15` |
| `P7` | a `03b` belépője (a `Q5` szerint) | `L38-D17` |
| `P8` | alap-futás: `asdev-impl-improvement-from-spec` skill, `framework-development.md` 6.5 | `L38-D20` |
| `P9` | a meta-prompt: a szkript-tábla (`input-from-next.py`, `training_banner.py`, `training-accept.py`), a 7/* elv-kérdés a gépies garanciáról, a 14. ellenőrző pont; a záró keret-teszt; az élő próbák (a `Q6` / `Q7` szerint) | mind |

## 6. Elfogadási próbák

- `E1` — a rendes és a gyakorló `04` (hu, en) szövegében nincs „csak ha valóban időt takarít meg”, és van a kötelező
  feltétel + a `<field:f_no_parallel>` kivétel; `lang-parity-check.py` (alap + `--strict`) zöld.
- `E2` — `T7`: egy három diszjunkt fájlú `[RED]`-ből álló csoport `⟂` nélkül → `Suggested`; ugyanez kivétel-sorral vagy
  jelölve → nincs jelzés; két task → nincs jelzés (T0).
- `E3` — gyakorló `05` (hu, en): nincs fixer subagent a frontmatterben, egy iteráció, a `Must fix`-et hagyó riport
  `<status:pass_training>`, a záró farok a `06`-ot adja (T0 szerkezet + szkript-eset).
- `E4` — rendes telepítésben a `<status:pass_training>` riport mellett a `cycle-status.py`, a `phase-close.py` és a
  `--report-only` nem enged tovább; gyakorló telepítésben igen (T0).
- `E5` — `input-from-next.py`: egy `add` több tétellel egy köteg; a korlát feletti `add` `exit 1` a kiút szövegével;
  gyakorló telepítésben minden `add` `exit 1`; a gépi sor nélküli tétel a kapuban `NX6` `Must fix` (T0).
- `E6` — a rendes `03a`, `03b`, `04` (hu, en) a scriptet hívja, kézi tétel-írás utasítása nincs bennük; a gyakorló három
  fázis szövegében nincs visszaküldés-ág (T0 szerkezet + grep).
- `E7` — a pingpong-eset visszajátszása (egy apró, a 2.3 alakját utánzó `tests/t0-data/` cikluson, gépi ágens nélkül, a
  script hívásaival): legfeljebb a korlátnyi köteg jön létre, gyakorló módban egy sem (T0).
- `E8` — `training-accept.py --stopped`: rendes telepítésben `exit 2`; gyakorló telepítésben rekord; utána a
  `validate-gate-check.py`, `phase-close.py validated()`, `pr-round.py` `_green_round`, `cycle-status.py` átenged ⚠ sorral;
  rendes telepítésben ugyanez a fa megáll (T0).
- `E9` — a rács-teszt (`L38-D16`) zöld, és egy szándékosan visszatett saját betöltővel piros (T0).
- `E10` — a mai körkorlát utáni gyakorló elfogadás után a `phase-close.py` a `synchronize-cycle` ágon validáltnak látja a
  ciklust (a 2.4 rés zárva; T0).
- `E11` — a `03b` belépője a `Q5` szerint (T0 vagy szöveg).
- `E12` — `product-text-check.py`, `docs-tree-check.py`, `lang-parity-check.py --strict`, `improvement-status.py --check`
  zöld; a 9. szakasz minden sora átvezetve.
- `E13` — az élő próbák a `Q6` / `Q7` szerint (ha futnak: legfeljebb egy visszaküldési köteg rendes módban, gyakorló
  módban egy sem; a `02`–`04` gyakorló módban kérdés nélkül zár).

### 6.1 Tesztelés

`type: auto` — a kör scripteket, prompt-szöveget és kapukat változtat; ezeket a tokenmentes rétegek mérik (T0: az új
`input-from-next.py`, a `T7` / `NX6` kapu, a gyakorló elfogadás olvasói és a rács-teszt szkript-esetekként, a gyakorló
fájlok szerkezete a `training-mode/*` esetekben; T1/T1′: a telepítő nem változik, a referencia-jegyzéket a prompt-változás
miatt el kell fogadni). A végponttól végpontig futás nem kért; a gyakorló mód élő viselkedését a `Q6` szerinti élő próba
méri, a keret-teszten kívül. Felmentett kihagyás nincs.

`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list38.md` (2026-12-09):

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list38.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 1125; becsült idő: 25.8 perc
```

```framework-test
type: auto
skip_exemptions: []
```

## 7. Napló

- 2026-12-09 — Felvéve a `brainstorm: 18` munkafájlból; a tények újramérve a `main` `d2e1eb29`-en (2. szakasz). Új mérés a
  munkafájlhoz képest: a `⟂` a valódi ciklusokban (2.1), és hogy a `phase-close.py validated()` és a `pr-round.py
  _green_round()` a mai, körkorlát utáni gyakorló elfogadást sem látja (2.4).

## 8. Végrehajtási utasítás

- Sorrend: `P5` (a közös függvény, mert a `P2` és a `P6` olvasói erre épülnek) → `P1` → `P2` → `P3` → `P4` → `P6` → `P7` →
  `P8` → `P9`.
- Csomagonként egy commit (`feat|fix|docs: improve-list38 Pk — <fél mondat>`), benne a csomag dokumentáció-sorai mindkét
  nyelven; csomagonként a célzott tesztek, a teljes készlet csak a végén.
- Megállás: ha egy olvasó a `P5` után sem a közös függvényen át dönt; ha a `T7` a valódi ciklusok mintáin (2.1) hamis
  jelzést ad függő párra, és ez nem szűrhető a fájl-oszlopból — akkor a Felhasználóhoz.

## 9. Dokumentáció

Mérés: `grep -rl` a `⟂`, `input-from-next`, `gyakorló elfogadás` / `training acceptance`, `training-accept`, `gyakorló` /
`training mode` fogalmakra a `docs/hu`, `docs/en` fákban, a nyitólapokon, az `ale-spec-directory-structure.md`-ben, a
`framework-development.md`-ben és a meta-promptban (2026-12-09).

| Oldal | Szakasz | Változás | Döntés |
|---|---|---|---|
| `docs/{hu,en}/cycle-artifacts.md` | *A `tasks.md` jelölői — TDD* → *Párhuzamos feladatok (`⟂`)* (`:375`) | a kötelező feltétel és a kivétel-sor; a kapu jelzése | `L38-D1`, `L38-D2` |
| `docs/{hu,en}/cycle-artifacts.md` | *Visszaküldés (`*-input-from-next.md`)* (`:106`) | a script, a köteg, a korlát, a gépi sor; gyakorló módban nincs | `L38-D7`–`L38-D11` |
| `docs/{hu,en}/cycle-artifacts.md` | a gyakorló elfogadás rekordja (`training-accept`) | a `--stopped` rekord | `L38-D13` |
| `docs/{hu,en}/full-flow.md` | *Visszaküldés a tervezési szakaszban* (`:270`); a folyamat gyakorló-sorai (`:313`, `:318`, `:332`) | a korlát és a feltevés; a `05` egy köre; a megállt validálás lezárása | `L38-D3`, `L38-D8`, `L38-D11`, `L38-D12` |
| `docs/{hu,en}/self-healing-loops.md` | a gyakorló bevezető (`:5`); *Az 05-analyze önjavító hurok*; *Az 07-validate önjavító hurok* | gyakorló módban az elemzésnek nincs hurka; a megállás kérdése | `L38-D3`, `L38-D12` |
| `docs/{hu,en}/quality-gates.md` | *A terv kapui és a drift őrei* — *A gyakorló profil* (`:233`), *A visszaküldött tétel* (`:239`) | `T7`; `NX6`; a gyakorló státusz | `L38-D2`, `L38-D5`, `L38-D9` |
| `docs/{hu,en}/troubleshooting.md` | a visszaküldés sorai (`:95`, `:96`); *Szójegyzék* (`:107`, `NX1`–`NX5` sor `:142`) | „a visszaküldés korlátja elfogyott” sor a kiúttal; a szójegyzékbe `NX6`, `T7` | `L38-D8`, `L38-D9`, `L38-D2` |
| `docs/{hu,en}/installation.md` | *Gyakorló mód (`--training-mode`)* (`:88`) | az elemzés egy köre, a visszaküldés hiánya, a megállt validálás lezárása | `L38-D3`, `L38-D10`, `L38-D12` |
| `docs/{hu,en}/lightweight-flow.md` | a gyakorló sorok (`:128`, `:136`, `:143`) | a `validate-quick-flow` megállásának kérdése | `L38-D12` |
| `docs/{hu,en}/skills-and-agents.md` | a `03a`, `03b`, `04`, `05` sor (`:14`–`:17`) | a visszaküldés scripten át; a gyakorló `05` | `L38-D3`, `L38-D7` |
| `docs/{hu,en}/plugins.md` | gyakorló telepítés (`:59`) | az `after_analyze` gyakorló elfogadásnál a PASS-ágon | `L38-D4` |
| `ale-spec-directory-structure.md` | a shared-tábla `input-from-next.md` sora (`:105`); a szkript-tábla (`:160` körül, `:213`); a ciklusmappa fa (`:402`–`:403`) | az új `input-from-next.py`, a `training_banner.py` közös függvénye, a `training-accept.py --stopped` | `L38-D7`, `L38-D13`, `L38-D14` |
| `improvements/framework-development.md` | 6.5 *The result and closing the round* | az alap-futás a kör elején | `L38-D20` |
| `improvements/meta-improve-prompts.md` | szkript-tábla; shared-tábla (`input-from-next.md`); „How the workflow is built” `04` sor; 7/* — a gépies garancia elve; 14. pont | az új script és a közös függvény; a kérdés: „ha egy szabályt egy betű szerint olvasó modell megkerülhet, van-e gépi őre?” | mind |
| `README.md`, `README-HU.md` | gyakorló mód említése | **mért: nem érintett** (csak a kapcsolót említik, a viselkedést nem) | — |
| `docs/{hu,en}/concepts.md`, `conventions.md`, `alespec-sdlc.md`, `quick-start.md`, `upgrade.md`, `centralized-ci.md` | gyakorló mód említése | **mért: nem érintett** (a kapcsolót / a telepítést említik, nem a `05` / `07` viselkedését); az `upgrade.md` a kiadás jegyzetében dől el | — |
