# `list38` — a párhuzamos task-jelölés valóban megjelenik; gyakorló módban az elemzés egy kör után, a megállt validálás kérdéssel továbbenged; a visszaküldési pingpong gépiesen lehetetlen; a list37 maradékai

> **Állapot:** `Végrehajtás alatt` (2026-12-09) — végrehajtás csomagonként, a `P13`-mal kezdve
> **Branch:** `improve-list38`
> **Forrás:** https://github.com/alerant/ale-spec/issues/16, https://github.com/alerant/ale-spec/issues/20, https://github.com/alerant/ale-spec/issues/21, https://github.com/alerant/ale-spec/issues/22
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
- **A telepítő előfeltételei:** az `install.sh` és az `install.ps1` ellenőrzi a szükséges eszközök meglétét és
  minimum verzióját (Python megállít; git, ágens- és szolgáltató-parancs, konténer-futtató figyelmeztet; az export
  eszközei tájékoztatnak).
- **Az asdev eszköz és a keret-teszt angolul:** az `improvements/` fejlesztői scriptjei és telepítője, a keret saját
  teszt-készlete (`tests/`) — súgó, üzenetek, megjegyzések, docstringek — angolra; kivétel az a dokumentáció, amelynek
  magyar párja is van, és a körök fájljai (a Felhasználó nyelvén, ahogy ma).
- **Új tesztstratégia a körökben:** a kör végén nincs többé teljes mátrix-futás minden ágens-típussal; csak az fut, amit a
  kör módosított, és a kör végén a Felhasználót kérdezzük, fusson-e egy teljes ciklus valamelyik ágenssel.
- **A nyitott hibajelentések (a Felhasználó kérése, 2026-12-09):** az `alerant/ale-spec` mind a négy nyitott issue-ja —
  `#16` (a `cycle-status` a fő ágon üres ciklust mutat), `#20` (a `03b` nem tud magától zárni), `#21` (a TLS-kapu a
  `Sources` dokumentációs linkjeit kapcsolatnak veszi), `#22` (az építő ciklus kódterve a teszt-függőség és a plugin
  eszközei nélkül megy át a kapun).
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

### 2.6 A gyakorló tervezési fázisok kapui

- A kapu hívásai a gyakorló fázisokban: `03a` lezárás `--plan-code-only` (`training/03a-write-code-plan.md:243`);
  `03b` belépő `--plan-code-only` (`training/03b-write-test-plan.md:103`) és lezárás `--plan-only` (`:270`); `04` belépő
  `--plan-only` (`training/04-write-tasks.md:57`) és lezárás a teljes kapu (`:152`); a gyakorló `05` 1. köre ismét a teljes
  kapu. A `03b` belépője a `03a` záró mérését, a `04` belépője a `03b` záró mérését ismétli — változatlan dokumentumon
  ugyanazzal az eredménnyel.
- A gyakorló profil (`analyze-gate-check.py:4790–4829`, `TRAINING_SKIPPED`, list37) 28 szabálykódot hagy ki; a blokkoló
  (`f.add`) kódokból (86) gyakorló módban is **59** blokkol (ebből 10 a `05` riportjának `RC` kapuja). A megmaradók egy
  része nem olyan szerkezetet véd, amelyen egy későbbi script elakadna, hanem terv-minőséget (pl. `C5`–`C7`, `DA1`–`DA4`,
  `HT1`, `EV1`–`EV5`, `FT1`, `A1`/`A2`) — ezeken a gyakorló fázis „javít → újrafuttat” körökbe kerül.

### 2.7 A telepítő előfeltételei

- **Python** — `install.sh:1836` `check_python`: a `main` első lépése (`:1850`, a `parse_args` után); a `python3`-at
  lefuttatja, legalább 3.9-et kér, különben angol üzenettel `exit 1`. Az `install.ps1` a választott parancsot próbálja
  (`py -3` → `python` → `python3`, `:1885`). T1: `T1-062`, `T1-063` (`tests/bats/install.bats:532`, `:550`).
- **Ami nincs ellenőrizve:** a `git` megléte és verziója (az `install.sh:784` és az `install.ps1:884` csak a szolgáltató
  felismeréséhez nézi, hiánya esetén csendben kihagyja; a scriptek 13 helyen hívnak `git switch`-et → legalább git 2.23
  kell); a választott ágens parancsa (`claude`, `copilot`, `codex`, `cursor-agent` — csak az `agy` létét nézi a
  `install.sh:500`, `install.ps1:580`); a szolgáltató parancsa (`gh` / `glab`); a konténer-futtató (`podman` / `docker` —
  a `sonar-local`, `zap`, `gitleaks` plugin használja, `prompts/plugins/*`); az export eszközei (`pandoc`, `xelatex`,
  `mermaid-filter` — `export-doc.py:11–17`).
- **Node:** a keret scriptjei Pythonban vannak; a `prompts/scripts/` `node` / `npm` említései a projektek saját
  tesztparancsairól szólnak. Node közvetve kell: a `mermaid-filter` (npm-csomag, a PDF-export) és a Copilot CLI
  telepítéséhez.
- **A dokumentáció:** `README.md:38` / `README-HU.md:38` *Prerequisites* / *Előfeltételek* (csak a Python),
  `docs/{hu,en}/installation.md:9` *Előfeltételek* és a 2. lépés (`:27`).

### 2.8 Az asdev eszköz nyelve

- **Már angol:** a nyolc asdev skill (`improvements/improvement-prompts/skills/*/SKILL.md`), az `asdev-common.md`, az
  `improvement-validator` ágens, a `framework-development.md`, az `improvements/README.md`, a meta-prompt és a generált
  `improvement-status.md`. A bennük álló magyar szavak a magyar kör szókincse (`Állapot:`, `Specifikáció alatt`,
  `javítható` …) — szándékos, a kapu mindkét nyelvet olvassa. (Mérés: magyar betűs szó a kód-részleteken és idézeteken
  kívül — meta-prompt 8 sor, mind idézett termék-szakasznév vagy a tiltott tükörfordítás példája; `framework-development.md`
  3 sor.)
- **Magyar maradék a doksiban:** `framework-development.md:168–169` a `framework-test` blokk megjegyzései (*„tokenmentes”,
  „ugyanez + a végigfutás”, „név és indok — felmentés nélkül minden skip piros”*); a meta-prompt `:466` a 6. és 6.1
  szakaszt csak magyar néven nevezi (`6. Elfogadási próbák`, `### 6.1 Tesztelés`); `:89` `'<magyar tartalék>'`.
- **Magyar az asdev scriptekben:** `improvements/scripts/improvement-gate.py` (136 magyar sor; a kimenet is, pl.
  `ZÁR: improve-list38.md: a státusz … — beolvasztani csak … kört lehet`), `improvement-status.py` (72 sor; pl. `megírva:
  … (57 kör, 1 hibajavítás)`), `improvements/install.sh` (35 sor; pl. `HIBA: ismeretlen kapcsoló`). A `ZÁR` szót az
  `asdev-merge-and-release/SKILL.md:67` idézi.
- **Magyar a keret-tesztben (`tests/`):** a Python-fájlokban (34, a két asdev scripttel együtt, `tokenize`-zal mérve)
  495 megjegyzés-sor, 2225 docstring-sor és 3907 sor magyar szöveg karakterlánc-literálban; a `tests/bats/install.bats`
  69, a `tests/pester/install.Tests.ps1` 51 magyar megjegyzés-sor. A karakterlánc-literálok egy része a futtató
  kimenete (pl. `Keret-teszt — típus: auto`, a `summary.md`), másik része **szándékos magyar termék-adat**: a `hu`
  projektnyelv várt szövegei (a `status-keys.json` magyar szelete, a magyar válaszlapok — `tests/answers/*.hu.md`, a
  `tests/t0-data/`) — ez nem fordítandó.

### 2.9 A kör végi teszt ma

- A szabály: a meta-prompt *Every round defines and runs its own tests* (`improvements/meta-improve-prompts.md:461–479`)
  és a 13. ellenőrző pont (`:510`); a részletek `framework-development.md` 6. (`:128–230`). A kör végén
  `run-framework-test.py --auto --plan <lista>`: `type: auto` = T0 + T1 + T1′, a teljes mátrixszal — 6 platform × 2
  prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = **144** telepítés, list38-ra **1125 eset, ~26 perc** (a
  list37 záró futása 45,2 perc volt, 165 bukással, `improve-list37.md:619`); `type: e2e` = ugyanez + a végigfutás.
- A kapu: `improvement-gate.py can-merge` (`:448`, `:474`, `:492`) zöld, a terv típusával egyező futást kér a
  `tests/results/*/summary.json`-ból; a szűkített futás (`--level`, `--skill`, `--prompt-lang`, `--project-lang`) típusa
  `dev`, ez **nem zárja** a kört (`framework-development.md` 6.2).
- **Ami már megvan a célzott futáshoz:** `tests/lib/deps.py` — a skillek, ágensek, közös blokkok és scriptek függőségi
  leltára (INCLUDE, subagent, script-hivatkozás, import, tranzitívan). A régi, fájlfüggő hatókör kulcsait (`paths`, `extra`)
  a `tests/lib/plan.py:11–26` ma figyelmeztetéssel figyelmen kívül hagyja („a hatókör már nem fájlfüggő”).
- A stratégiát idéző helyek: `asdev-common.md:77`, `:162`, `:180–188`; az `asdev-create-improvement-spec` (`:83–86`), az
  `asdev-impl-improvement-from-spec` (`:62`, `:101`), az `asdev-merge-and-release` (`:29–31`), az
  `asdev-create-spec-from-issue` (`:79–80`), az `asdev-report-bug` (`:58–59`), az `asdev-create-plugin` (`:115`) skill;
  az `improvement-validator` (`:74–78`); az `improvements/README.md` (`:24`, `:55`, `:88`).

### 2.10 A nyitott issue-k, ma mérve

Lekérve 2026-12-09-én (`gh issue list -R alerant/ale-spec --state open`): négy nyitott issue, mind `reported` címkével.
Mindegyik egy projekt saját elemzése (nem javítás); a mai `improve-list38` ágon (`main` `d2e1eb29` + a specifikáció)
újramérve:

- **`#21` — a TLS-kapu a `Sources` linkjeit kapcsolatnak veszi** (order-service, `v5.0.0+21`, list36). **Ma is fennáll.**
  `check_tls_connections` (`prompts/scripts/analyze-gate-check.py:1880`) a célokat a terv **minden sorából** gyűjti
  (`:1890–1892`, `HTTPS_URL_RE` `:1823`); a `Sources — …` alszakaszok és a `- <példány>: <cím> — <URL>` sorok nincsenek
  kivéve, így `HTTPS mindenhol: nem` mellett is kötelező lesz a `TLS-kapcsolatok` tábla (`:1893`), és a sorra a `HT3` pozitív
  és negatív TLS-forgatókönyvet kér. A `check_http_everywhere` (`:1845`) a `HTTP-kivételek` törzsét már kihagyja
  (`_without_section`, `:1837`, `:1863`) — ugyanez a minta kell. A `03a` szabálya (`prompts/skills-en/03a-write-code-plan.md`,
  *TLS connections*) ugyanígy szól: *„and with `no` too, if any address of the plan is `https://`”*.
- **`#22` — az építő ciklus kódterve átmegy a teszt-függőség és a plugin-eszközök nélkül** (order-service). **Ma is
  fennáll.** A `03a` *„The cycle that builds the build system”* bekezdése (`03a-write-code-plan.md:390`) a build-fájlok
  `[P-…]` szakaszát kéri, de nem mondja meg, mit kell futtathatóvá tenniük; a `quality-check-plan-code.md` `GC1` pontja
  (`:53`) csak az egyik irányt nézi (a változás megjelenik-e a `conventions.md`-ben); a kapuban nincs ellenőrzés, amely a
  `**<f_builds_build>:** igen` fejlécet a kötött plugin-példányok parancsaihoz (`.alespec-plugins/*/config.json`) vagy a
  `## Test framework` szakaszhoz mérné. A hiány csak a `06` `implement_check`-jén vagy az első `[RED]` taskon derülne ki.
  A `03b` nem olvassa a `.alespec-plugins/`-t (`03b-write-test-plan.md:158` csak a horgonyokat említi).
- **`#20` — a `03b` nem tud magától zárni** (portal-ui, gyakorló mód). Négy ok, ma mérve: (1) **a beolvasztás utáni
  DoD** — **megoldva a list37-ben**: a `02` *„An item outside the cycle”* jelölése (`02-write-spec.md:310`,
  `[outside the cycle: <ki igazolja>]`, `b84270a2`, a jelentés `8de4ebd`-je után); (2) **a `KT2` a `conventions.md`-t
  méri, amelyet a `03b` nem írhat** — fennáll: a `03b` szabálya (`03b-write-test-plan.md:386`) azt mondja, a szótár
  bővítése „a ciklus része”, de kérésfájlt vagy kész parancsot nem ad; (3) **az `EV5`/`EV10` pár** csak a végén derül
  ki — fennáll (`:400–403`); a kategória-választás az első kérdés-kötegben nem méri; (4) **a zárás nem automatikus** a
  blokkoló elhárítása után — fennáll: a `cycle-status` nem mutatja, hogy „a kapu zöld, csak a fázis újrafuttatása kell”.
- **`#16` — a `cycle-status` a fő ágon üres ciklust mutat, és nem szól a nyitott ciklus-ágról** (FLOWX-JAVA, `v3.1.0`).
  **Ma is fennáll.** `get_cycles()` (`prompts/scripts/cycle-status.py:85`, `:93` `iterdir`) a lemezt olvassa; a
  `cycle-status.py` sehol nem hívja a `cycle-open.py` `list_open`-ját (a `main-ahead-check.py:296–320` csak a
  felfüggesztett ciklus hibajavítóinál használja). A csak ignorált maradványt tartalmazó mappa „MÉG NEM FUTOTT”-ot kap
  (`analyze_cycle`, `:323` csak azt nézi, üres-e a mappa).

### 2.11 A tesztek

- `tests/lib/t0scripts.py:11839` `REQUIRED_SCRIPT_CASES`; a gyakorló elfogadás esete `:11490` (`training-accept.py` rendes →
  `2`, gyakorló → `0`). A gyakorló telepítés szerkezete: `tests/lib/t0.py:990` `training_content_problems`, `:1059`
  `_training_case`.

## 3. Döntések

**A párhuzamos jelölés**

- **`L38-D1` — a `04` szabálya mérhető feltétellel.** Egy csoporton belül a `[RED]` / `[GREEN]` taskok, amelyek **külön
  fájlba írnak, és nincs köztük függőség** (egyik sem hívja / importálja a másik termékét), **kötelezően** `⟂`-t kapnak;
  a kihagyás a kivétel, a csoport fejléce alatt egy sorral: `<field:f_no_parallel>: <fél mondatos indok>` (új kulcs a
  `status-keys.json`-ban, hu/en). A „csak ha valóban időt takarít meg” mondat kikerül. Rendes és gyakorló `04`, mindkét nyelv;
  a `lang/{hu,en}/04-write-tasks.md` példája kiegészül egy jelölt `[RED]`-hármassal. *(`Q1` → A: kötelező jelölés kivétel-sorral
  + a kapu nem blokkoló jelzése.)*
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
- **`L38-D6` — a nyitva maradt `Must fix` a `06`-nak (`Q2` → B).** Gyakorló elfogadásnál a `05` a nyitva maradt
  `<status:must_fix>` tételeket egy új átadó fájlba írja: `implement-input-from-prev.md` (az IP1 táblájának új sora: küldő
  a gyakorló `05`, fogadó a `06`; a tétel alakja az `IP1-tetel-formatum`, benne a riport azonosítója, a javítási javaslat
  és a célfázis). Mért: ma ilyen fájl nincs, és a `06` nem olvas `*-input-from-prev.md`-t
  (`prompts/shared-hu/input-from-prev.md:20–23`). A `06` (hu, en) belépője beolvassa, ha létezik: amit a kódon belül, a
  `tasks.md` hatókörén belül kezelni tud, kezeli, és a `check-log.md`-ben egy sorral jelzi; amit nem (terv- vagy
  spec-szintű), azt nem javítja, csak a záró üzenetben megnevezi. Rendes módban a fájl nem keletkezik (csak a gyakorló `05`
  írja).

**A visszaküldési pingpong — gépiesen**

- **`L38-D7` — egyetlen író: `input-from-next.py`.** Új script (`prompts/scripts/input-from-next.py`), alparancsok:
  `add --cycle <mappa> --from <fázis> --to <fázis> --items-file <json>` (egy köteg: az összes tétel egy hívásban; a
  script írja a tételeket a `lang/<L>/input-from-next.md#NX2-tetel-formatum` alakjában, mindegyik mellé egy gépi
  sort: `<!-- nx: <küldő>→<cél> köteg=<n> -->`), `close --cycle --id <azonosító> --note <szöveg>` (a fogadó lezárása),
  `check` (a korlát és az érvényesség, a kapu ezt hívja modulként), `status` (kötegek páronként). Minden szöveg a `ui`
  táblából. A `REQUIRED_SCRIPT_CASES`-be kerül.
- **`L38-D8` — kemény korlát.** A script a fájl gépi soraiból számol, nem a modell: küldő → célfázis páronként legfeljebb két köteg
  (`Q3` → A: az első, és a célfázis javítása utáni egy újabb): a harmadik `add` → `exit 1`, és kiírja a kiutat (*„dönts feltevéssel, a
  döntés a saját `*-questions.md`-be lezárt kérdésként kerül; vagy tegyél fel a felhasználónak egy kérdést ajánlással”*).
  Új köteg csak akkor nyitható, ha az előző köteg minden tétele lezárt (`close`) — különben `exit 1`.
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
  `training-accept.py --stopped` rekord; nem → a mai megállás. **`Q4` → B: a ciklusvégen is** — a `09` dev-teszt
  hurkának *Megállás* ága (`prompts/skills-hu/09-merge-deploy-test.md:351–365`, `exit 1` / `exit 2`) és a `09b` PR-köre
  (`pr-validate/`, a `pr-round.py verdict` `exit 1` / `exit 2` ága) gyakorló telepítésben ugyanezt kérdezi; igen esetén a
  rekord a `dev-test` / `pr-validate` mappába kerül, a deploy visszaállítása **marad** (a `--deploy-failure` lánc nem
  változik), a merge mehet. A `09` és a `09b` nem kap gyakorló változatot: a kérdés egy feltételes bekezdés
  (*„gyakorló telepítésben …”*), a döntést a `training_banner.training_mode()` adja. A CI-ben (`AS_CI_RUN`) nincs kérdés és
  nincs elfogadás (a gyakorló mód CI-ügynökkel úgysem telepíthető — `docs/hu/troubleshooting.md:11`).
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
- **`L38-D16` — olvasó-leltár teszt.** T0 eset: felsorolja a `prompts/scripts/` alatti scripteket, amelyek a `validate` /
  `dev-test` / `pr-validate` ítéletéből döntenek (`round_report.closed_rounds` / `report_path(…)` hívók és a saját
  `last_closed_round` — ma `training-accept.py:43` és `pr-round.py:134`), és bukik, ha egy közülük nem a
  `training_banner.training_accepted`-et hívja, vagy ha bárhol újra megjelenik egy saját `training-accept.py` betöltő. A
  próba egy megnevezett kivétel-listát enged, indokkal: `round_report.py` (a definíció), `training-accept.py` (a rekord
  írója), `contract-guard.py` (a szerződés-őr — a `:352–355` a review-azonosítókat veti össze, nem ítél).

**A list37 maradékai**

- **`L38-D17` — a `03b` belépője (`Q5` → A).** A `03b` belépő kapujának (`--plan-code-only`) `exit 1` ágán
  (`prompts/skills-hu/03b-write-test-plan.md:141`, en ugyanott): ha **minden** blokkoló tétel kis rés (táblasor, koordináta,
  jelölés, DoD- / teszteset-mondat pontosítása, termelő kód nélkül), ugyanaz az egy jóváhagyás és ugyanaz a nyom, mint a
  terv-írás közbeni kis résnél (lezárt kérdés a `plan-questions.md` / `spec-questions.md`-ben, `helyben javítva a 03b-ben`),
  utána újra `--plan-code-only`; ha van köztük érdemi (új termelő `[P-…]`, architektúra, új vagy elhagyott követelmény), a
  visszaküldés marad — immár az `input-from-next.py`-on át. A gyakorló `03b` (`training/03b-write-test-plan.md:107`)
  a kis rést kérdés nélkül javítja helyben; az érdemi tételről a `shared/training-decisions.md` szerint dönt, feltevésként,
  `<status:training_model_decision>`-nel a `plan-questions.md`-ben — visszaküldés nélkül (`L38-D10`).
- **`L38-D18` — a kör ciklus-próbái: két teljes ciklus Copilottal, az `asdev-cycle-trial`-lal (`Q6` → A; a
  Felhasználó megállapodása, 2026-12-09, a `L38-D28` után átírva).** A kör végén, a zöld célzott futás után, az
  `alerant/ale-spec-test` repón, **csak `copilot`-tal** (más ágens nem kell), az LLD 1. ciklusával (Core), pluginek nélkül
  (hacsak a ciklus nem igényli), teljesen automatizáltan (válaszlapok):
  1. **Rendes telepítés** (nem gyakorló): `/as-project-setup` → `/as-add-cycles` → a ciklus fázisai → a PR feladása
     (`/as-create-pr`); a PR-t a próba elfogadja (jóváhagyás és beolvasztás a GitHubon, a próba tokenjével), majd
     `/as-finish-pr`. A végén visszagyalulás.
  2. **Gyakorló telepítés** (`--training`): ugyanez a lánc, a PR feladásáig, az elfogadásig és az `/as-finish-pr`-ig. A
     végén visszagyalulás.
  A két próba közben mért (a jegyzőkönyvből és a ciklus fájljaiból): (a) gyakorló módban visszaküldési tétel nincs (a
  script elutasítja), a `02`–`04` kérdés nélkül zár (csak az írási határ kérdezhet), a kapu átengedi a „nincs használva”
  szakaszokat, a `05` egy kör után továbbad (`L38-D3`); (b) rendes módban a `04` ↔ `03a`/`03b` visszaküldés legfeljebb
  két köteg, az elsőben minden hiánnyal (ha keletkezik; a mesterséges hiányos-terv esete a `input-from-next.py`
  T0-esetein marad); (c) a `⟂` jelölés a `tasks.md`-ben (`L38-D1`); (d) mindkét próbában a PR megnyílik, beolvad, és az
  `/as-finish-pr` hiba nélkül zár. Ez zárja a list37 `E16`-ját. A titkokat (`local.env`) a Felhasználó írja, a próbák
  előtt. A talált termékhibát a kör javítja, és az érintett próba újrafut.
- **`L38-D19` — a natív Windows-próba (`Q7` újranyitva → A).** Mivel a kör az `install.ps1`-et is módosítja (`L38-D23`),
  a zárás előtt egy élő próba egy Windows-gépen, a Felhasználóval: telepítés Windows PowerShell 5.1-gyel és PowerShell
  7-tel, egyszer minden eszközzel, egyszer egy hiányzó eszközzel (pl. `git` a `PATH`-ból kivéve) — a verziók
  lekérdezése, a figyelmeztetések szövege és kódolása; plusz a list37 menüfájának billentyűkezelése a natív konzolban.
  Ez zárja a list37 nyitott Windows-részét.
- **`L38-D20` — alap-futás, célzottan (a `Q11` után átírva).** Ha a célzott záró futásban (`L38-D25`) bukás van, a
  runner ugyanazokat az eseteket a kör kiinduló `main` commitján is lefuttatja (egy ideiglenes munkafában), és a
  `summary.md` szétválasztja a kör saját bukásait az örököltektől; a Napló „örökölt bukások” sora ebből. A `can-merge`
  ítélete nem változik: zöld célzott futást kér. Teljes mátrix-futás a kör elején sincs.

**A gyakorló tervezési kapuk (a Felhasználó kérése, 2026-12-09: „a plan és a task írásban is vannak cross check kapuk …
traingin-modban egyszerűsítve”)**

- **`L38-D21` — ugyanaz a mérés nem fut kétszer (`Q8` → A).** Gyakorló telepítésben az `analyze-gate-check.py` egy
  `PASS` futás után a ciklus mappájába írja a mért dokumentumok lenyomatát (a mód, a `spec.md` / `plan.md` / `tasks.md`
  sha256-ja, a kapu-script verziója; `analyze/gate-stamp.json`). **A lenyomat a dokumentum törzséből készül, a fejléc gépi
  sorai nélkül** (a státusz-sor, a `<field:f_gate_code>` és a `<field:f_gate>` bélyeg): a kapu `PASS`-a után a gyakorló
  `03a` (`training/03a-write-code-plan.md:250`) és `03b` (`:280`) maga írja ezeket a sorokat, így a teljes fájl
  hash-e soha nem egyezne. A következő hívás ugyanabban a módban vagy szűkebb módban, törzsében bájtra azonos
  dokumentumokon nem mér újra: egy sort ír (*a <fázis> záró mérése érvényes, a dokumentumok nem
  változtak*) és `0`-val lép ki. A hívó fázis — a `03b` és a `04` belépője, a gyakorló `05` 1. köre — tehát továbbra is
  **maga futtatja** a kaput (7/j: az átvevő ellenőriz), csak a script dönt a lenyomatból. Rendes telepítésben a lenyomat
  nem íródik és nem olvasódik.
- **`L38-D22` — kétszintű gyakorló profil a tervezési fázisokban (`Q8` → B).** Gyakorló telepítésben a `03a`, `03b`, `04`
  kapuja (`--plan-code-only`, `--plan-only`, a `04` záró teljes futása) **csak** azokon a szabályokon blokkol, amelyek
  által védett szerkezetet egy későbbi script olvas (új halmaz: `TRAINING_BLOCKING`; jelöltek: `P1`–`P5`, `TI1`/`TI2`/`TS6`,
  `TP4/b`, `PH1`–`PH3`, `G1`, `KT2`, `D1`/`D2`, `T1`–`T6`, `TX1`, `NX4`/`NX6`, `R1`, `TMP1`–`TMP5`, `SRC1`, `BC1` —
  az utóbbi az `L38-D30` szerint); a többi megtartott szabály tétele `<status:suggested>` lesz. A `--plan-categories`
  száraz futása (`L38-D31`) a `KT2`-t és az `EV5`-öt a mai szinten méri. A gyakorló `05` egyetlen köre a **teljes** gyakorló profillal mér
  (a mai blokkoló halmazzal), így ezek a riportba, a nyitva maradtak az `implement-input-from-prev.md`-n át a `06`-hoz
  kerülnek (`L38-D6`). A pontos halmazt a végrehajtás méri szabályonként: melyik script olvassa a szabály által védett
  szerkezetet (a list37 mérésének módszerével); egy szabály csak akkor kerül ki a blokkolók közül, ha a mérés kimondja,
  hogy egyetlen későbbi script sem épít rá. A kimenet a kihagyott és a lefokozott tételek számát kiírja (`ui` kulcs).
  Változatlan marad: a plugin-pontok (`plan_code_review`, `plan_test_review` — a projekt döntése), az írási határ, és a
  `02` két kapuja (`--paths-only`, `--temp-only`).

**A telepítő előfeltételei (a Felhasználó kérése, 2026-12-09: „legyen a ./install.sh-ba minimum szoftver verzió
ellenőrzés, pl node (ha kell) és python … és hogy egyáltalán telepítve vannak-e”)**

- **`L38-D23` — előfeltétel-ellenőrzés a telepítőben (`install.sh` és `install.ps1`, azonos esetekkel).** Egy közös lépés
  (`check_prerequisites`, a `check_python` helyén és kiterjesztéseként), a választások (platform, szolgáltató) után még
  egyszer a választásfüggő eszközökre. Minden sor: az eszköz, a talált verzió, a minimum, mire kell, és hiánynál a
  telepítés módja egy sorban. Három szint:
  - **megáll** (`exit 1`, ahogy ma): nincs Python ≥ 3.9;
  - **figyelmeztet, a telepítés folytatódik:** nincs `git` vagy régebbi 2.23-nál (git nélkül a keret No-VCS módban fut);
    hiányzik a választott ágens parancsa (`claude`, `copilot`, `codex`, `cursor-agent`, `agy` — a meglévő `agy`-vizsgálat
    ide költözik); hiányzik a választott szolgáltató parancsa (`gh` GitHubnál, `glab` GitLabnál); nincs `podman` vagy
    `docker` (a konténeres pluginok — pl. a helyi Sonar — nem futnak nélküle);
  - **tájékoztat:** az export eszközei (`pandoc`, `xelatex`, `mermaid-filter`) — csak a PDF-exporthoz kellenek.
  A verziók minimumát (`git` 2.23, a többi: a végrehajtás méri a keret által használt kapcsolókból, és ahol nincs
  kimutatható minimum, csak a megléte számít) egy helyen tartjuk, a telepítő-segéd egy táblájában (`install-helper.py
  --check-prereqs <platform> <szolgáltató>`, géppel olvasható kimenet), hogy a `.sh` és a `.ps1` ne írja két helyen. **Node
  nincs külön a listán:** a keret nem használja; ahol egy eszköz npm-csomag (`mermaid-filter`, a Copilot CLI), a
  telepítési sor ezt mondja. A szövegek angolok (a telepítő felülete). Új kapcsoló nincs; a `--non-interactive` futás is
  kiírja a figyelmeztetéseket, nem kérdez.

**Az asdev eszköz nyelve (a Felhasználó kérése, 2026-12-09: „az asdev keretrendszerben is legyen minden angolul …
ellenőrizd”; `Q10`)**

- **`L38-D24` — angol fejlesztői eszköz.** Angolra kerül: (a) az `improvement-gate.py`, az `improvement-status.py` és az
  `improvements/install.sh` súgója, minden kimeneti üzenete, megjegyzése és docstringje — a kimeneti jelzőszavak is
  (`ZÁR` → `BLOCKED`, és ami még ilyen; a hívó skillek, az `asdev-common.md`, a `framework-development.md` és a
  meta-prompt idézetei velük együtt); (b) a `framework-development.md:168–169` és a meta-prompt `:89`, `:466` maradéka
  (a 6.1 szakasz angol nevén, mellette zárójelben a magyar kör neve); (c) a keret saját teszt-készlete (`tests/`): a
  futtató (`run-framework-test.py`, `tests/lib/*`) kimenete, a `summary.md` és a `summary.json` szövegei, a
  megjegyzések és a docstringek, a bats- és a Pester-esetek megjegyzései és leírásai. **Nem fordítjuk:** a magyar
  termék-adatot (a `hu` projektnyelv várt szövegei, a magyar válaszlapok, a `tests/t0-data/`), a magyar kör szókincsét a
  kapuban és az `improvement-status.py`-ban (mindkét nyelvet olvassák), a `docs/hu` fát és a `README-HU.md`-t (van
  angol párjuk), a történeti archívumot (`meta-improve-history-hu.md`), a körök fájljait (a Felhasználó nyelvén — változatlan
  szabály, `asdev-common.md` 2.), a brainstorm munkafájlokat és a `jegyzet.md`-t (a Felhasználó saját jegyzete), és a
  termék scriptjeinek (`prompts/scripts/`) megjegyzéseit (a Felhasználó nem kérte ebbe a körbe). A kimeneti üzenetek
  szövegét a meglévő T0-esetek várják (`t0scripts.py` az `improvement-gate` eseteknél) — a várakozás velük együtt változik.
  Őr: egy új T0-eset (`T0/static/asdev-english`) a fenti fájlokban a magyar betűs szót csak karakterlánc-literálban és
  csak a magyar szókincs vagy a megnevezett termék-adat listáján engedi (az engedett minták a scriptben, indokkal).

**A kör végi teszt (a Felhasználó döntése, 2026-12-09, `Q11`)**

- **`L38-D25` — csak az fut, amit a kör módosított.** A kör záró futása **célzott**: a runner a kör diffjéből
  (`git diff <a kör kiinduló commitja>..HEAD`, a munkafa is) számolja ki az eseteket, a `tests/lib/deps.py` függőségi
  leltárával. A szabályok (a pontos leképezést a végrehajtás méri és a runnerben egy táblában rögzíti):
  - változott script (`prompts/scripts/`, `prompts/ci/`, `prompts/plugins/`) → a saját `T0/scripts/<script>/*` és
    plugin-esetei, és azoké a scripteké, amelyek importálják (tranzitívan);
  - változott skill, ágens, közös blokk vagy nyelvi fájl (`prompts/skills-*`, `agents-*`, `shared-*`, `lang/`) → a
    statikus kapuk (`lang-parity-check.py` alap és `--strict`, `product-text-check.py`, `docs-tree-check.py`, a
    `T0/static/*`) és **egy** telepítés nyelvpáronként (`claude`, izolált) — nem a 144-es mátrix; a `training/`
    változásánál a `T0/training-mode/claude`;
  - platform-specifikus kód (`install-helper.py` egy platform-ága, `layout.py`, a CI-ágens) → csak az érintett platform
    vagy CI-ágens telepítései;
  - a telepítő (`install.sh`, `install.ps1`) → a T1 és a T1′ azon esetei, amelyeknek a `# @case` sora a változott
    kapcsolót vagy üzenetet nevezi, és a `T1p/equal`; függvény-szintű változásnál az egész T1/T1′ (~6,5 perc);
  - `docs/`, a nyitólapok → a `docs-tree-check.py` és a `product-text-check.py`;
  - `tests/` → a változott tesztmodul esetei;
  - csak a kör saját fájljai (`improvements/improvement-cycles/`) → nincs futás.
  **A referencia-jegyzék** (`tests/golden/manifest.txt`, 144 telepítés hash-e) nem kíván teljes ellenőrző futást: a
  `--accept` a telepítések kimenetéből, az ellenőrzések nélkül számolja újra. **A küszöb (`Q13` → A): 5 perc** — a
  végrehajtás méri, mennyi ideig tart a `--accept` mind a 144 telepítésre; ha 5 percen belül, a jegyzék teljes marad, és
  minden prompt-változásnál mind a 144-et újraszámolja; ha tovább tart, a jegyzéket csak a célzott kombinációkra
  vezetjük. A mért idő és a választott mód a Naplóba kerül. Új terv-típus:
  `type: targeted` (az alap); az `auto` (teljes mátrix) és az `e2e` kézi futásra megmarad (`--type`), de a kör
  zárásához nem kell, és az asdev skillek nem ajánlják. A `can-merge` zöld **célzott** futást kér, amelynek kiinduló
  commitja a kör kiinduló commitja, és amely a mostani `HEAD`-ig minden változott fájlt lefed (a runner a
  `summary.json`-ba írja a lefedett diff-tartományt és a kiválasztás okait). A `--dry-run` a kiválasztott eseteket okkal
  együtt listázza.
- **`L38-D26` — a kör végén a Felhasználót kérdezzük egy ciklus-próbáról.** Az `asdev-impl-improvement-from-spec` a zöld
  célzott futás után, a zárás előtt **egy kérdést** tesz fel, ajánlással (az ajánlás abból, hogy a kör érintett-e skillt
  vagy fázis-viselkedést): *fusson-e egy fejlesztési ciklus kipróbálásra, és melyik ágenssel* — (a) nem kell; (b) a
  végigfutás (`--type e2e`, `claude` + Haiku, legfeljebb 2,30 + 1 USD, ~20 perc); (c) élő ciklus az
  `asdev-cycle-trial`-lal (`L38-D28`) a választott ágenssel (`claude`, `copilot`, `codex`, `cursor`, `agy` — a Felhasználóval, a titkokat ő
  írja). A válasz és az eredmény a Naplóba kerül; a `can-merge` nem kéri a ciklus-próbát, de ha a válasz (b) volt, a
  zöld `e2e` futást igen. A `framework-test` blokk `type: e2e`-je ezzel kikerül a specifikációból: a döntés a kör végén
  születik.
- **`L38-D27` — a ciklus-próba bemenete: a teszt-LLD (a Felhasználó kérése, 2026-12-09, `Q12`).** A
  `tests/test-LLD.md` (az M1 order-service modul terve: API, szabályok M1-R1–R7, három ciklus elfogadási feltételekkel,
  alapértékek, teszt-szintek, nyitott kérdések; 132 sor) az asdev eszköz része: a Felhasználó fájlja, a specifikáció
  commitja (`a0781cb2`) óta verziókezelt, és az asdev skillek hivatkoznak rá. **Általános viselkedés:** valahányszor egy asdev skill ciklus-próbát ajánl vagy indít (az
  `L38-D26` kérdése, és minden más élő próba, pl. az `L38-D18`), **felajánlja**, hogy a próba ebből az LLD-ből fusson,
  és a Felhasználó dönt: hány ciklust kér (1. Core, 2. az M2/M3 bekötése, 3. a lemondás), és pontosan mely lépéseket
  (pl. csak `01`–`04`, vagy a teljes `00`–`08`). A kérdés ajánlással jön (alapból: az 1. ciklus, a kör által érintett
  fázisokig), a válasz a Naplóba kerül. Az LLD maga **nem** a termék része és nem települ; a mester-példány a
  Confluence-ben él (az LLD fejléce szerint), a repóbeli fájl a tükör, amelyet a próba a kipróbáló projektbe ad. A
  Haikus végigfutás (`--type e2e`) bemenete nem változik (a `textkit`-példa), kivéve ha a Felhasználó a kérdésnél az
  LLD-t választja hozzá is.
- **`L38-D28` — a ciklus-próba képessége: új skill, `asdev-cycle-trial`, az `alerant/ale-spec-test` repóval (a
  Felhasználó kérése, 2026-12-09).** Az asdev eszköz része a GitHubos `alerant/ale-spec-test` próba-repó. Mérve
  (2026-12-09): privát, üres (nincs ág, commit, PR, workflow), alapág `main`; a token a `secrets/gh-api-key`
  `ale-spec-test:` kulcsa alatt, fine-grained, lejár 2027-12-10; olvasás és push (`git push --dry-run`) működik; a PR-,
  státusz- és workflow-írás az első próbán derül ki (`403` → a hiányzó jog pótlása). A skill **a Felhasználó kérésére**
  fut, és ezt teszi:
  1. **Megállapodás** — egy-egy kérdés ajánlással: az ágens (alap: `claude` — Claude Code, Sonnet; kérésre `copilot`,
     `codex`, `cursor`, `agy`), a pluginek (csak ha a Felhasználó kéri vagy a választott lépések igénylik, pl. CI vagy
     Atlassian), a ciklusok száma (az LLD 1–3. ciklusa) és a lépések (pl. `00`–`04`, vagy egy vagy több ciklus a PR
     feladásáig). A megállapodás a próba jegyzőkönyvének elejére kerül.
  2. **Friss klón és szűz állapot** — a repót a scratchpadba frissen klónozza, és üresre állítja: minden ág és címke
     törlése a távoli repóban (a nyitott PR-ek ezzel lezárulnak), majd ellenőrzés, hogy nincs ág (`GET …/branches` →
     `[]`). A `main`-en nincs ág-védelem (a token Administration jog nélkül van).
  3. **Az LLD** — a `tests/test-LLD.md` bemásolása a klón `docs/` mappájába (az első commit).
  4. **Telepítés** — az ale-spec telepítése a választott ágenssel (`install.sh`, a nyelvpár a megállapodás szerint),
     és a választott pluginek; a titkokat (`local.env`) a Felhasználó írja (ez az egyetlen kézi lépés, a próba előtt).
     Ágensenként egy bejelentkezés-ellenőrzés modell-hívás nélkül (pl. `claude auth status`, `codex login status`,
     `cursor-agent status`); ahol ilyen nincs (`copilot`, `agy`), az első lépés hibaüzenete dönt. Mérve (2026-12-09):
     mind az öt CLI telepítve a Felhasználó gépén (`claude` 2.1.340, `copilot` 1.0.122, `codex` 0.147.0,
     `cursor-agent` 2026.10.16, `agy` 1.5.25); a `claude`, a `codex` és a `cursor-agent` bejelentkezve. A költség az
     adott ágens fiókjáról fogy — a megállapodás kimondja.
  5. **A ciklus — teljesen automatizáltan** — a választott ágens CLI-jével, parancssori (nem interaktív) módban sorban
     `/as-project-setup`, `/as-add-cycles`, és a fázisok a megállapodott pontig, akár a PR feladásáig, egy vagy több
     ciklussal. Az indító parancs ágensenként a termék CI-táblájából jön (`prompts/ci/ci-run-skill.sh:396–417`:
     `claude -p … --model sonnet`, `copilot -p … --allow-all-tools`, `codex exec …`, `cursor-agent -p … --force`,
     `agy -p …`), nem egy második leírásból. **A fázisok kérdéseire válaszlap felel** (a Felhasználó döntése,
     2026-12-09: *„b), ez teljesen automatizált teszt kell legyen”*): az LLD-ből előre megírt, lépésenkénti
     válaszlapok (`tests/cycle-trial/answers/<lépés>.<nyelv>.md`, a Haikus végigfutás `tests/answers/` mintájára),
     amelyeket a skill a lépés promptjához fűz; a próba közben senki nem válaszol. A skill minden lépés után a
     megállapodáshoz méri az eredményt; a talált hibát a jegyzőkönyvbe írja, és a próba végén jelenti.
  5a. **Mesterséges előzmény** — ha a próba egy késői lépést mér (pl. a PR feladását, `08`), a skill nem futtatja végig
     az összes korábbi fázist: a próba-projektet **mesterségesen**, ágens nélkül viszi el a lépés előtti állapotig (a
     ciklus fájljai — spec, terv, task-lista, ellenőrzés, a megvalósítás egy minimális, fordítható változata, a
     ciklus-állapot jelzői — az LLD 1. ciklusából előre megírt sablonokból, `tests/cycle-trial/states/<lépés-előtt>/`),
     commitolja és pusholja, majd csak a mért `/as-…` parancsot futtatja a választott ágenssel. A sablonok helyességét
     a meglévő kapuk igazolják (pl. `cycle-status.py`, `phase-close.py`, a lépés belépési kapuja) a próba előtt — ha a
     mesterséges állapotot a lépés kapuja nem fogadja el, az a sablon hibája, nem a terméké.
  **Mit mérünk, azt a Felhasználó dönti el** — és attól függ, mit valósított meg a kör: a megállapodás első
  kérdése a kör diffjéből ajánl (melyik fázis vagy parancs változott → azt a lépést, mesterséges előzménnyel; több
  fázist érintő változásnál egy teljes ciklust), a végső szó a Felhasználóé.
  6. **Jegyzőkönyv** — a megállapodás, a lépések, az eredmények és a talált hibák a hívó kör Naplójába (vagy, ha nincs
     kör, a Felhasználónak).
  7. **Visszagyalulás** — a próba végén (sikernél és bukásnál is) a 2. lépés újra: minden ág és címke törlése, a
     repó üres, a helyi klón törölve.
  Az LLD mockokat vár (*„The repo starts with mock files”*); a szűz repóban nincsenek — ha a próba a 2. ciklust is
  kéri, a mockokat a ciklus maga készíti el, ezt a megállapodásnál a skill megmondja. **A token jogai**
  (`framework-development.md`-be): Contents RW, Pull requests RW, Commit statuses RW, Workflows RW, Actions R,
  Metadata R; Issues és Administration nem kell.

**A nyitott issue-k javítása (a Felhasználó kérése, 2026-12-09: „nézd meg az összes nyitott issue-t … és ha kell, az
összes szükséges javítást is vegyük be”)**

- **`L38-D29` — `#21`: a TLS- és a HTTP-kapu nem olvassa a hivatkozásokat.** A `check_tls_connections` és a
  `check_http_everywhere` a cél-gyűjtés előtt kihagyja (a `_without_section` mintájára) minden `Sources — …` /
  `Források — …` alszakasz törzsét (a terv mindkét felében), és a `- <példány>: <cím> — <URL>` alakú sorokat. Más
  szabad szöveg (*Risks*, *Reverse coverage*) marad mérve — egy valódi szolgáltatás-cím ott is számít. A `03a` *TLS
  connections* szabálya egy mondattal bővül: *egy `Sources`-link vagy dokumentációs hivatkozás nem a rendszer címe; nem
  teszi kötelezővé a táblát*. A `03b` TLS-szabálya: ha egy sor maga mondja, hogy nem a rendszer kapcsolata, a `03b` nem
  ír rá forgatókönyvet, hanem jelzi (rendes módban visszaküldés a `03a`-nak az `input-from-next.py add`-dal;
  gyakorló módban feltevésként, lezárt kérdésként a `plan-questions.md`-ben — `L38-D10`, `L38-D11`). A linkek sémája (`https://`) marad, kattinthatók.
- **`L38-D30` — `#22`: az építő ciklus build-fogyasztói leltára.** Ha a terv fejléce `**<f_builds_build>:** igen`, a
  `03a` a build-szakasz (`[P-BUILD]`) alá egy **build-fogyasztói leltárt** ír: soronként egy parancs, amelyet a
  tervezett buildnek futtatnia kell — (a) a `conventions.md` `planned` sorainak parancsai (`conventions-check.py
  planned`), (b) minden engedélyezett plugin-példány parancsa, amely a ciklus végéig futó horgonyra van kötve
  (`implement_check`, `validate_scan`; `.alespec-plugins/*/config.json`), (c) a `## Test framework` szakasz
  tesztkerete (az ajánlott alapérték is, ha a projekt mást nem döntött). Minden sor megnevezi a tervezett függőséget
  vagy build-plugint, amely futtathatóvá teszi, vagy `nem ebben a ciklusban — <ok>`; egy nem build-eszköz parancsa
  (pl. önálló szkenner) eszköz-előfeltétellel tölthető. **A kapu** (`--plan-code-only` és a teljes mód, új kód `BC1`):
  építő ciklusnál minden Maven/Gradle/npm plugin-előtag vagy cél (pl. `spotless:check`, `sonar:sonar`) a kötött
  példányok és a `planned` sorok parancsaiból szerepeljen a build-szakaszban vagy a *New dependencies*-ben, és a
  leltár létezzen — különben `Must fix`, célfázis `03a` (gyakorló módban is blokkoló: a `03a` maga javítja, nincs
  visszaküldés). Szándékosan szöveg-szintű, gyenge mérés; a fő kontroll a leltár. A `quality-check-plan-code.md` `GC1`
  pontja a fordított iránnyal bővül; a `03b` építő ciklusnál olvassa a `.alespec-plugins/*/config.json`-t is.
- **`L38-D31` — `#20`: a `03b` az elején méri, amit a végén mérne.** (1) A beolvasztás utáni DoD: kész (list37,
  `02-write-spec.md:310`) — nincs teendő, az issue-ban megírjuk. (2)–(3) A `03b` a kötelező első kérdés előtt
  **száraz kapu-futást** végez a tervezett kategóriákra: új mód `analyze-gate-check.py --plan-categories
  <kategória>:<local|remote>,…` — a `KT2`-t (a szótár részhalmaza-e), és az `EV5`/`EV10`-et (távoli forgatókönyvhöz nem
  lokális sor; nem lokális sorban nincs lokális host) a tervezett kategóriákon méri, és az ütközést az első kérdés-köteg
  elé teszi. Ha a `KT2` bukna, a `03b` **maga megírja** a `.alespec-requests/conventions-NN.md` kérést (a szótár-sor, a
  futtatási sorok), és kiírja a pontos `/as-project-setup request: …` parancsot — kérdés nélkül; a `conventions.md`-t
  továbbra sem írja (egy író marad). Az `EV5` hibaüzenete megnevezi a kiutat (külön távoli kategória). (4) A
  `cycle-status.py` egy nyitott tervezési fázisnál lefuttatja a fázis kapuját (csak olvas), és ha zöld, a fázis
  sorában `KAPU ZÖLD — a fázis újrafuttatása zárja` áll, a következő lépés pedig a fázis parancsa.
- **`L38-D32` — `#16`: a `cycle-status` tud a ciklus ágáról.** A `cycle-status.py` a `cycle-open.py` `list_open`
  adataival: (a) ha a kért ciklusnak nyitott ága van, és nem az az aktuális, a kimenet tetején figyelmeztetés: *„Nem a
  ciklus ágán állsz (`<ág>`); az alábbi állapot nem megbízható — `git switch <ág>`”*, és a fázis-állapotokat nem ítéli
  meg; (b) a csak ignorált maradványt tartalmazó mappa (nincs követett fájl) **csonka mappa**: nem kap fázis-állapotot,
  a kimenet a ciklus ágát nevezi meg; (c) a szám nélküli hívás listájába a nyitott ágak ciklusai is bekerülnek, az ág
  nevével; (d) a `main-ahead-check.py` a `cycle-status`-hívásnál a fő ágon állva nem hallgat el, hanem kiírja a nyitott
  ciklus-ágakat; (e) az `as-cycle-status` skill: az ágens a kimenet értelmezése előtt ellenőrzi az aktuális ágat. Az
  ágról olvasás (`git show`/munkafa) **nem** része — a figyelmeztetés és a csonka mappa megakadályozza a hamis
  „MÉG NEM FUTOTT”-ot, és nem kell egy második olvasó-út. A ciklus saját ágán a kimenet változatlan.
- **`L38-D33` — az issue-k életciklusa.** A fejléc `Forrás:` sora a négy issue-t nevezi; a specifikáció commitja után,
  **egy megerősítéssel**, megkapják az `in-progress` címkét (a `reported` le) és egy megjegyzést a körről; a
  beolvasztáskor az `improvement-gate.py issues` szerint zárulnak. A `#20` megjegyzése megnevezi, hogy az (1) ok a
  list37-ben már megoldódott.

**A dokumentáció kötelező (a Felhasználó kérése, 2026-12-09: „az asdev-ben mikor improválunk, mindig legyen kötelezően
része a doc frissítés is, ne kelljen mindig külön mondani”)**

- **`L38-D34` — minden döntésnek van dokumentáció-sora, és a beolvasztás előtt a sorai el is készültek.** Mérve
  (2026-12-09): a szabály ma a felvételnél (`asdev-create-improvement-spec` 4., `asdev-common.md:207`) és a
  végrehajtásnál (`asdev-impl-improvement-from-spec:56`, a csomag commitjában a 9. szakasz sorai) megvan, de (a) a
  specifikáció **későbbi bővítésénél** (új kérdés, új döntés ugyanabban a munkamenetben, `SKILL.md:113`) nincs kimondva,
  és (b) **gépi őr nincs**: ebben a körben a 33 döntésből 5-nek nem volt sora (`L38-D15`, `D16`, `D18`, `D19`, `D33`), a
  négy issue-döntésnek pedig csak egy „majd a végrehajtás méri” sora — a Felhasználónak kellett rákérdeznie. A javítás:
  1. **Szabály** (`asdev-common.md` 6., minden asdev skill, amely kört ír): minden új vagy átírt döntés **ugyanabban a
     lépésben** kapja meg a 9. szakasz sorait, `grep`-mérésből; ha nincs hatása, egy *„mért: nem érintett”* sor nevezi meg
     a döntést. „A végrehajtás méri” sor nem elfogadható. A Felhasználónak ezt nem kell kérnie.
  2. **Gépi őr** — `improvement-gate.py`: (a) új alparancs `doc-check <lista>`: a 3. szakasz minden döntés-azonosítója
     (`LNN-Dk`, a tartományok — `LNN-D29`–`LNN-D32` — is) szerepel a 9. szakasz *Döntés* oszlopában; nem szerepel →
     `BLOCKED` (`L38-D24` után angolul) a hiányzó azonosítókkal; (b) a `can-implement` ezt hívja (validálás után sem
     indulhat végrehajtás hiányzó sorral); (c) a `can-merge` azt is méri, hogy a 9. szakasz minden nem *„nem érintett”*
     sorának oldala megváltozott a kör diffjében (`git diff <kiinduló>...HEAD --name-only`, a `{hu,en}` mindkét fára
     kibontva) — ami nem változott, `BLOCKED` az oldal nevével.
  3. A `improvement-validator` 7. pontja döntésenként is mér (a `doc-check` kimenetét idézi), nem csak a fogalmak
     `grep`-jével; az `asdev-impl-improvement-from-spec` csomagonként a csomag döntéseinek sorait pipálja.
  A lezárt körökre nem fut (a `doc-check` a `Specifikáció alatt` / `Validálva` / `Végrehajtás alatt` állapotú listákra
  kötelező; a lezárt kör a múlt).

## 4. Kérdések

| # | Kérdés | Állapot | Válasz | Hova került |
|---|---|---|---|---|
| `Q1` | A `⟂` szabály szigorúsága: kötelező jelölés kivétel-sorral + a kapu nem blokkoló jelzése (`T7` `Suggested`), vagy marad ajánlás, csak a kapu jelez? | lezárva (2026-12-09) | A — kötelező jelölés kivétel-sorral + `T7` `Suggested` | `L38-D1`, `L38-D2` |
| `Q2` | Gyakorló `05`: a nyitott `Must fix` tételekből kapjon-e a `06` valamit (pl. egy `implement-input-from-prev.md` figyelmeztetést), vagy csak a riportban maradnak? | lezárva (2026-12-09) | B — `implement-input-from-prev.md` a `06`-nak | `L38-D6` |
| `Q3` | A visszaküldési korlát rendes módban: küldő → célfázis páronként hány köteg (1, vagy 1 + 1 újabb)? | lezárva (2026-12-09) | A — páronként legfeljebb két köteg | `L38-D8` |
| `Q4` | A megállt gyakorló validálás lezárása: csak a `07` / `validate-quick-flow` megállás-ágán, vagy a `09` dev-teszt hurkán és a PR-körön (`09b`) is? | lezárva (2026-12-09) | B — a `09` dev-teszt hurka és a `09b` PR-köre is | `L38-D12` |
| `Q5` | A `03b` belépő kapujának kis `Must fix` rése (a kód-félben) javítható-e helyben, ugyanazzal az egy jóváhagyással, mint a terv-írás közbeni kis rés? | lezárva (2026-12-09) | A — helyben javítható, egy jóváhagyással | `L38-D17` |
| `Q6` | Élő próbák: fusson-e az `E16` szűkített változata (`02`–`04` gyakorló módban, egy apró projekten) és a pingpong-eset visszajátszása Copiloton is — tokenköltséggel, a Felhasználóval? | lezárva (2026-12-09) | A — két Copilot-próba (rendes és gyakorló telepítés) az `alerant/ale-spec-test`-en, az `asdev-cycle-trial`-lal (később átírva, a Felhasználó megállapodása) | `L38-D18`, 6. |
| `Q8` | A gyakorló tervezési fázisok kapui: ne mérjen kétszer ugyanazt (lenyomat), és/vagy csak a scriptek által olvasott szerkezet blokkoljon (kétszintű profil)? | lezárva (2026-12-09) | mindkettő (A + B) | `L38-D21`, `L38-D22` |
| `Q9` | Hova kerüljön a telepítő előfeltétel-ellenőrzése: külön kör (list39) vagy a list38? | lezárva (2026-12-09) | B — a list38-ba, új csomagként; a `Q7` újranyitva | `L38-D23`, `L38-D19` |
| `Q10` | Az asdev eszköz nyelve: mi legyen angol? | lezárva (2026-12-09) | *„minden legyen angol, kivéve a dokumentáció, aminek van magyar változata is”*; a körök fájljai: *„mindig olyan nyelven legyenek, ahogy a user beszélget az eszközzel”* (most magyar); a történeti archívum és a termék scriptjeinek megjegyzései nem kerültek a körbe | `L38-D24` |
| `Q11` | A kör végi teszt | lezárva (2026-12-09) | *„a mostani asdev teszt stratégiát elhagyjuk, nem teszeljük sose a kör végén többet végig az összes ágens típussal. Mindig csak azt teszteljük, amit módosítottunk, és meg kell kérdezni majd a user-t hogy valamelyik ágensel csináljon e egy ciklust teszetlni, vagy nem kell.”* | `L38-D25`, `L38-D26`, `L38-D20` |
| `Q12` | A teszt-LLD a ciklus-próbákhoz | lezárva (2026-12-09) | *„mindig ha ciklust kell tesztelni, ezt a teszt LLD-t használja hozzá: tests/test-LLD.md, ez legyen az asdev keretrendszer része”*; pontosítás: *„ezt csak fel lehet ajánlani a user-nek … a user döntése lesz, hogy hány ciklust kér, vagy pontosan milyen lépéseket”* | `L38-D27` |
| `Q7` | A natív Windows-konzol / PowerShell 5.1 próbája: maradjon-e nyitott (egy Windows-gépen, a Felhasználóval), vagy elengedjük a konténeres eredménnyel? | lezárva (2026-12-09), a `Q9` után újranyitva és újra lezárva | először A (nyitott marad, a következő telepítő-körbe); újranyitva: **A — Windows-próba a zárás előtt, a Felhasználóval** | `L38-D19` |
| `Q13` | A referencia-jegyzék (`tests/golden/manifest.txt`, 144 telepítés hash-e) a célzott futásban: küszöb (5 perc), mindig csak a célzott kombinációk, vagy mindig a teljes? (a validálás 20. megállapítása) | lezárva (2026-12-09) | A — 5 perces küszöb: alatta teljes, felette célzott | `L38-D25`, `E23` |

## 5. Végrehajtási csomagok

| # | Mit | Döntések |
|---|---|---|
| `P1` | a `⟂` szabály: `04` (hu, en), gyakorló `04` (hu, en), `lang/{hu,en}/04-write-tasks.md` példa, `status-keys.json` (`f_no_parallel`, `ag_task_parallel_missing`); `analyze-gate-check.py` `T7`; T0 esetek (jelölt / jelöletlen / kivétel-sor / függő pár) | `L38-D1`, `L38-D2` |
| `P2` | gyakorló `05` egy kör: `training/05-analyze.md` (hu, en) átírása, `<status:pass_training>` kulcs; az `implement-input-from-prev.md` (`shared/input-from-prev.md` IP1 sora, hu, en; a `06` belépője olvassa); az olvasók: `06` (hu, en, frontmatter + belépő), `manual-test-plan` (hu, en), `analyze-gate-check.py --report-only`, `cycle-status.py`, `phase-close.py`; T0 (`training-mode/*` szerkezet: egy iteráció, nincs fixer), szkript-esetek (rendes telepítésben a gyakorló státusz megáll) | `L38-D3`–`L38-D6` |
| `P3` | `input-from-next.py` (`add`, `close`, `check`, `status`), `doc_parsers` (gépi sor, `batch`, `pair`), `analyze-gate-check.py` `NX6`, `ui` kulcsok; T0 esetek (köteg, korlát, kézzel írt tétel, gyakorló elutasítás, régi tétel üzenete), `REQUIRED_SCRIPT_CASES` | `L38-D7`–`L38-D9` |
| `P4` | a szabály: `shared/input-from-next.md` (hu, en) `NX1`/`NX3`, `lang/{hu,en}/input-from-next.md`; a rendes `03a`, `03b`, `04` (hu, en) a scriptet hívja; a gyakorló `03a`, `03b`, `04` (hu, en) visszaküldés nélkül, `training-decisions` szerint | `L38-D10`, `L38-D11` |
| `P5` | `training_banner.training_accepted`; a két másolt betöltő ki; `validate-gate-check.py`, `cycle-status.py`, `training-round.py`, `phase-close.py`, `pr-round.py` rá; a `08`, `09` belépő szövege (hu, en); T0 olvasó-leltár teszt | `L38-D14`, `L38-D16` |
| `P6` | a megállás kérdése: gyakorló `07`, gyakorló `validate-quick-flow` (hu, en), a `09` és a `09b` (hu, en) feltételes bekezdése; `training-accept.py --stopped --failure`; `cycle-status.py` szöveg; T0 esetek (rendes → `2`, gyakorló → rekord, a kapuk átengednek, rendes módban megállnak) | `L38-D12`, `L38-D13`, `L38-D15` |
| `P7` | a `03b` belépője: rendes és gyakorló `03b` (hu, en) — a kis rés helyben a belépő kapunál is | `L38-D17` |
| `P8` | *(beolvadt a `P13`-ba: az alap-futás a célzott futás része)* | `L38-D20` |
| `P10` | `analyze-gate-check.py`: a lenyomat (`gate-stamp.json`, írás és újrahasználat, csak gyakorló telepítésben), a `TRAINING_BLOCKING` halmaz szabályonkénti méréssel, a lefokozás és a kimenet `ui` kulcsai; a gyakorló `03a`, `03b`, `04`, `05` (hu, en) szövege a kapu új soráról; T0 esetek | `L38-D21`, `L38-D22` |
| `P11` | a telepítő előfeltételei: `install-helper.py --check-prereqs` (a tábla, a verzió-mérések), `install.sh` és `install.ps1` `check_prerequisites` (a `check_python` és az `agy`-vizsgálat beolvad); T1 és T1′ esetek azonos azonosítóval (hiányzó / régi `git`, hiányzó ágens- és szolgáltató-parancs, hiányzó konténer-futtató, az export-sor; a `T1-062`/`T1-063` megmarad), a `T0/completeness` az új üzenetekre; a referencia-jegyzék elfogadása | `L38-D23` |
| `P12` | angol asdev eszköz és keret-teszt: `improvement-gate.py`, `improvement-status.py`, `improvements/install.sh` (súgó, üzenetek, jelzőszavak, megjegyzések, docstringek); az idéző skillek, `asdev-common.md`, `framework-development.md`, meta-prompt; `tests/` (a futtató kimenete, `summary.*`, megjegyzések, docstringek, bats/Pester leírások — a magyar termék-adat marad); az őr (`T0/static/asdev-english`); a meglévő T0-esetek várakozásai | `L38-D24` |
| `P13` | célzott futás: `tests/run-framework-test.py` és `tests/lib/` (`plan.py` — `type: targeted`, a diff-alapú kiválasztás a `deps.py`-ra, a leképezési tábla, `--dry-run` az okokkal, a `summary.json` lefedett tartománya, az alap-futás az örökölt bukásokhoz — `L38-D20`, a referencia-jegyzék kezelése); `improvement-gate.py can-merge`; az asdev skillek (`create-improvement-spec`, `create-spec-from-issue`, `report-bug`, `create-plugin`, `impl-improvement-from-spec` a kérdéssel, `merge-and-release`), az `improvement-validator`, az `asdev-common.md` 3. és 6.; `framework-development.md` 6.; a meta-prompt szabálya és 13. pontja; `improvements/README.md`; T0 esetek a kiválasztásra (script-, skill-, telepítő-, doksi-változás, csak kör-fájl) | `L38-D20`, `L38-D25`, `L38-D26` |
| `P14` | a teszt-LLD (`tests/test-LLD.md`, már verziókezelt): az `asdev-common.md` új pontja (*the cycle trial*: az LLD felajánlása, a ciklusok és lépések kérdése, ajánlással); az `asdev-impl-improvement-from-spec` záró kérdése (`L38-D26`) erre hivatkozik; `framework-development.md` 6. és az `improvements/README.md` fájl-térképe | `L38-D27` |
| `P15` | az `asdev-cycle-trial` skill és segédscriptje (`improvements/improvement-prompts/skills/asdev-cycle-trial/SKILL.md`, `improvements/scripts/cycle-trial.py`: `reset`, `seed --until <lépés>`, `run <lépés>`, `report`; a válaszlapok és a mesterséges állapotok sablonjai `tests/cycle-trial/` alatt, hu és en; T0 esetek a `reset` és a `seed` kapuhelyességére tokenmentesen; a megállapodás kérdései, a friss klón, a szűz állapot és ellenőrzése, az LLD a `docs/`-ba, a telepítés ágenssel és pluginekkel, a fázisok futtatása az ágens CLI-jével, a jegyzőkönyv, a visszagyalulás) — a telepítése a `.claude/skills/` alá, ahogy a többi asdev skillé; az `asdev-impl-improvement-from-spec` záró kérdése (`L38-D26`) erre a skillre vezet; `asdev-common.md` 5. (az `ale-spec-test` kulcs szerepe), `framework-development.md` 6. (a token jog-táblázata), `improvements/README.md` (skill-tábla) | `L38-D28` |
| `P16` | `#21`: `analyze-gate-check.py` (`check_tls_connections`, `check_http_everywhere` — a `Sources` törzsek és a hivatkozás-sorok kihagyása); a `03a` és a `03b` TLS-mondata (hu, en); T0 esetek (`E29`) | `L38-D29` |
| `P17` | `#22`: a `03a` build-fogyasztói leltára, a `quality-check-plan-code.md` `GC1`, a `03b` olvasási szabálya (hu, en); `analyze-gate-check.py` `BC1` (a `lang/status-keys.json` két nyelvű üzenetei); T0 esetek (`E30`) | `L38-D30` |
| `P18` | `#20`: `analyze-gate-check.py --plan-categories`, az `EV5` üzenete; a `03b` belépő lépése és a kérésfájl megírása; a `cycle-status.py` „KAPU ZÖLD” sora (hu, en); T0 esetek (`E31`) | `L38-D31` |
| `P19` | `#16`: `cycle-status.py` (a nyitott ág figyelmeztetése, a csonka mappa, a szám nélküli lista), `main-ahead-check.py`, az `as-cycle-status` skill (hu, en); T0 esetek (`E32`) | `L38-D32` |
| `P20` | kötelező dokumentáció: `improvement-gate.py` (`doc-check`, a `can-implement` és a `can-merge` bővítése); `asdev-common.md` 6. (a szabály a specifikáció bővítésére is); az `asdev-create-improvement-spec`, `create-spec-from-issue`, `report-bug`, `create-plugin`, `impl-improvement-from-spec` skill, az `improvement-validator` 7. pontja; T0 esetek (`E33`) | `L38-D34` |
| `P9` | a meta-prompt: a szkript-tábla (`input-from-next.py`, `training_banner.py`, `training-accept.py`), a 7/* elv-kérdés a gépies garanciáról, a 15. ellenőrző pont (a `:497` *fourteen* → *fifteen*); a záró keret-teszt; az élő próbák (`L38-D18`, `L38-D19`); a beolvasztáskor a négy issue zárása (`improvement-gate.py issues`, megerősítéssel, `completed`, a merge SHA-val; a `#20` megjegyzése: az (1) ok a list37-ben megoldódott) | mind (köztük `L38-D33`) |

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
  fázis szövegében nincs visszaküldés-ág (T0 szerkezet + grep); a `shared/input-from-next.md` (hu, en) `NX1` / `NX3`
  szövegében ott a „mindent egyszerre”, a küszöb (feltevés) és a korlát utáni kiút (`L38-D11`); `lang-parity-check.py
  --strict` zöld.
- `E7` — a pingpong-eset visszajátszása (egy apró, a 2.3 alakját utánzó `tests/t0-data/` cikluson, gépi ágens nélkül, a
  script hívásaival): legfeljebb a korlátnyi köteg jön létre, gyakorló módban egy sem (T0).
- `E8` — `training-accept.py --stopped`: rendes telepítésben `exit 2`; gyakorló telepítésben rekord; utána a
  `validate-gate-check.py`, `phase-close.py validated()`, `pr-round.py` `_green_round`, `cycle-status.py` átenged ⚠ sorral;
  rendes telepítésben ugyanez a fa megáll (T0).
- `E9` — az olvasó-leltár teszt (`L38-D16`) zöld, és egy szándékosan visszatett saját betöltővel piros (T0).
- `E10` — a mai körkorlát utáni gyakorló elfogadás után a `phase-close.py` a `synchronize-cycle` ágon validáltnak látja a
  ciklust (a 2.4 rés zárva; T0).
- `E11` — a `03b` (rendes és gyakorló, hu, en) belépő kapujának `exit 1` ágán ott a kis rés helyben javítása és a
  visszaküldés feltétele; `lang-parity-check.py` zöld.
- `E12` — `product-text-check.py`, `docs-tree-check.py`, `lang-parity-check.py --strict`, `improvement-status.py --check`
  zöld; a 9. szakasz minden sora átvezetve.
- `E13` — a két Copilot-próba (`L38-D18`, `alerant/ale-spec-test`, az LLD 1. ciklusa): rendes és gyakorló telepítésben
  is a ciklus a PR feladásáig fut, a PR elfogadva és beolvasztva, az `/as-finish-pr` hiba nélkül zár; gyakorló módban
  visszaküldési tétel nincs, a `02`–`04` kérdés nélkül zár; rendes módban a visszaküldés legfeljebb két köteg; a
  `tasks.md`-ben `⟂` vagy kivétel-sor; mindkét próba után a repó üres.
- `E14` — gyakorló `05` `Must fix`-et hagyó elfogadása után a ciklusban `implement-input-from-prev.md` áll a nyitott
  tételekkel; rendes telepítésben nem keletkezik (T0 szerkezet + szkript-eset).
- `E16` — gyakorló telepítésben a `03a` záró `--plan-code-only` `PASS`-a után — a `03a` bélyege és státuszváltása után
  is — a `03b` belépő hívása a törzsében változatlan `plan.md`-n nem mér újra (a lenyomat sora, `exit 0`); a törzs egy
  bájtnyi változása után újra mér; rendes telepítésben mindig mér, és nem ír
  lenyomatot (T0).
- `E17` — gyakorló telepítésben egy `TRAINING_BLOCKING`-on kívüli szabály tétele a tervezési kapuban `Suggested`, a
  gyakorló `05` teljes profilú mérésében `Must fix`; egy `TRAINING_BLOCKING` szabály mindkettőben blokkol; rendes
  telepítésben semmi nem változik (T0). A szabályonkénti mérés táblája a Naplóba kerül.
- `E18` — a telepítő: Python nélkül / 3.8-cal `exit 1` (változatlan); git nélkül, régi gittel, a választott ágens vagy
  szolgáltató parancsa nélkül, konténer-futtató nélkül a telepítés lefut, és a kimenetben az eszköz, a talált és a
  minimum verzió, a cél és a telepítési sor áll; az `.sh` és a `.ps1` kimenete egyezik (T1, T1′ azonos esetek, hamis
  `PATH`-tal).
- `E19` — a `T0/completeness` zöld (minden új üzenetet lefed egy T1/T1′ eset); az `install.sh` bash 3.2-n is fut
  (`T1/bash32/*`).
- `E20` — a natív Windows-próba (`L38-D19`, a Felhasználóval): PowerShell 5.1 és 7 alatt a telepítés lefut, a hiányzó
  eszköz figyelmeztetése olvasható (ékezet- és kódolási hiba nélkül), a menüfa nyilai és az `Enter` működnek.
- `E21` — a `T0/static/asdev-english` zöld; a három asdev script `--help`-je és minden hibakimenete angol (pl. a
  `can-merge` egy nem kész körre: `BLOCKED: …`); a `run-framework-test.py --auto --dry-run` kimenete angol; a magyar kör
  (a list38) továbbra is olvasható a kapunak és a státusz-táblának (`improvement-status.py --check` zöld).
- `E22` — a keret-teszt a fordítás után ugyanannyi esettel és ugyanazzal az eredménnyel fut, mint előtte (a fordítás nem
  változtat viselkedést); a magyar termék-adat (`tests/answers/*.hu.md`, `tests/t0-data/`) bájtra változatlan.
- `E23` — célzott kiválasztás (T0): egy script-változás csak a script és az importálói eseteit választja; egy
  skill-változás a statikus kapukat és nyelvpáronként egy `claude` telepítést; egy telepítő-változás a T1/T1′ érintett
  eseteit; csak kör-fájl változása esetén nincs futás; a `--dry-run` minden esethez kiírja az okát; a referencia-jegyzék
  az 5 perces küszöb szerint teljes vagy célzott (`Q13`), a mért idő a Naplóban.
- `E24` — a `can-merge` zöld célzott futást kér, amely a kiinduló committól a `HEAD`-ig lefed; egy későbbi kód-változás
  után újra kér; teljes mátrix-futás nélkül is zárható a kör (T0 a gate-re).
- `E25` — az `asdev-impl-improvement-from-spec` szövegében a zárás előtt ott a ciklus-próba kérdése a három válasszal és
  ajánlással; a `framework-development.md` 6. és a meta-prompt nem írja elő a teljes mátrixot a kör végén.
- `E26` — a `tests/test-LLD.md` verziókezelt (`a0781cb2` óta); az `asdev-common.md` és az `asdev-impl-improvement-from-spec` a
  ciklus-próba kérdésénél felajánlja, a ciklusok (1–3) és a lépések választásával, ajánlással; a telepített termékben
  nincs nyoma.
- `E28` — tokenmentes (T0): a `cycle-trial.py seed --until <lépés>` minden támogatott lépésre olyan állapotot ad, amelyet
  a lépés belépési kapuja elfogad; a válaszlapok minden lépés kérdéseit lefedik (a lépés kérdés-azonosítói a lapon).
- `E27` — az `asdev-cycle-trial` első futásai a két `E13`-próba (`copilot`, `L38-D18`): előtte és utána az
  `alerant/ale-spec-test` üres (`branches` → `[]`), a klón `docs/` mappájában az LLD, a PR-nyitás és a státusz-írás
  `403` nélkül megy; a jegyzőkönyv a Naplóban. (A skill alapja más körökben a `claude` + Sonnet; ebben a körben nem fut.)
- `E29` — `#21`: `HTTPS mindenhol: nem` mellett egy terv, amelynek egyetlen `https://`-je a `Sources — …`
  alszakaszokban áll, `--plan-code-only` és `--plan-only` alatt is zöld, tábla és `HT2`/`HT3` nélkül; ugyanez a terv egy
  valódi `https://<szolgáltatás>:<port>` címmel a koordinátákban `HT2`-t kap; `HTTPS mindenhol: igen` mellett a tábla
  kötelező marad, a `Sources`-linkek nem célok.
- `E30` — `#22`: építő ciklusnál, egy `implement_check`-re kötött `mvn -B -ntp spotless:check` példánnyal, a
  build-szakaszban a `spotless` nélkül a `--plan-code-only` `BC1` `Must fix`-et ad `03a` célfázissal; a `spotless`-szel
  és a leltárral zöld; nem építő ciklusban (nincs `planned` sor, nincs fejléc) nincs új jelzés; gyakorló telepítésben a
  `BC1` is blokkol (`TRAINING_BLOCKING`); a `quality-check-plan-code.md` `GC1` pontjában a fordított irány, a `03b`
  (hu, en) szövegében a `.alespec-plugins/*/config.json` olvasása (grep).
- `E31` — `#20`: a `--plan-categories` egy szótáron kívüli kategóriára `KT2`-t, egy lokális hostot tartalmazó távoli
  sorra `EV5`-öt ad, kész kérésfájl-javaslattal; a `03b` szövegében a száraz futás az első kérdés előtt áll; a
  `cycle-status` egy zöld kapujú, nyitott `03b`-re `KAPU ZÖLD` sort ír.
- `E32` — `#16`: egy git-repóban a ciklus egy `feature/` ágon él, a fő ágon csak ignorált maradvány van a mappában →
  a `cycle-status` figyelmeztet és megnevezi az ágat, „MÉG NEM FUTOTT” nincs; a szám nélküli lista mutatja az ágat; a
  ciklus ágán a kimenet változatlan; a `main-ahead-check.py` a fő ágon a `cycle-status`-hívásnál kiírja a nyitott
  ciklus-ágakat; az `as-cycle-status` (hu, en) szövegében az ág-ellenőrzés a kimenet értelmezése előtt (grep).
- `E33` — a `improvement-gate.py doc-check` egy listára, amelynek egy döntése nincs a 9. szakaszban, `BLOCKED`-ot ad a
  hiányzó azonosítóval (a tartományt is kibontja); a `can-implement` ugyanígy áll meg; a `can-merge` megáll, ha egy nem
  „nem érintett” sor oldala a kör diffjében nem változott; a list38 maga zöld a `doc-check`-en.
- `E15` — a `09` és a `09b` (hu, en) megállás-ágán ott a gyakorló feltételes kérdés; `training-accept.py --stopped
  --folder dev-test` / `pr-validate` rekord után a `phase-close.py` és a `cycle-status.py` lezártnak látja (T0).
- `E34` — alap-futás (`L38-D20`): egy szándékosan bukó célzott futásnál a runner a kiinduló commiton (ideiglenes
  munkafában) újrafuttatja a bukott eseteket, a `summary.md` két listát ad (saját / örökölt), a `can-merge` ítélete nem
  változik (T0).
- `E35` — a gyakorló `07` és a gyakorló `validate-quick-flow` (hu, en) megállás-ágán ott a kérdés, ajánlással
  (`L38-D12`); a `training-accept.py --stopped` után a `cycle-status.md` az új `ui` sort írja (*„lezárva gyakorló
  elfogadással (a validálás megállt)”*, `L38-D15`) (T0 szerkezet + szkript-eset).

### 6.1 Tesztelés

`type: auto` — a kör scripteket, prompt-szöveget és kapukat változtat; ezeket a tokenmentes rétegek mérik (T0: az új
`input-from-next.py`, a `T7` / `NX6` kapu, a gyakorló elfogadás olvasói és az olvasó-leltár teszt szkript-esetekként, a gyakorló
fájlok szerkezete a `training-mode/*` esetekben; T1/T1′: az előfeltétel-ellenőrzés új esetei azonos azonosítóval, bash 3.2-n is;
a referencia-jegyzéket a prompt-változás miatt el kell fogadni). A végponttól végpontig futás nem kért; a gyakorló mód élő viselkedését a `Q6` szerinti élő próba
méri (`L38-D18`), a keret-teszten kívül. Felmentett kihagyás nincs.

`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list38.md` (2026-12-09):

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list38.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 1125; becsült idő: 25.8 perc
```

**A `Q11` után:** ez a kör az első, amely célzottan zár (`L38-D25`): a `P13` után a blokk `type: targeted`-re vált, és a
`--dry-run` kimenete (a kiválasztott esetek okkal) ide kerül; addig a lenti blokk a mai runner által olvasható alak. A
ciklus-próba kérdése (`L38-D26`) ebben a körben már megválaszolt: a két Copilot-próba az `asdev-cycle-trial`-lal
(`L38-D18`: rendes és gyakorló telepítés, PR-ig, elfogadás, `/as-finish-pr`) és a natív Windows-próba (`L38-D19`).

```framework-test
type: auto
skip_exemptions: []
```

## 7. Napló

- 2026-12-09 — Felvéve a `brainstorm: 18` munkafájlból; a tények újramérve a `main` `d2e1eb29`-en (2. szakasz). Új mérés a
  munkafájlhoz képest: a `⟂` a valódi ciklusokban (2.1), és hogy a `phase-close.py validated()` és a `pr-round.py
  _green_round()` a mai, körkorlát utáni gyakorló elfogadást sem látja (2.4).
- 2026-12-09 — A hét kérdés lezárva, a Felhasználó mind a hétnél az ajánlást választotta: `Q1` A, `Q2` B, `Q3` A, `Q4` B,
  `Q5` A, `Q6` A, `Q7` A (a döntések: `L38-D1`, `L38-D6`, `L38-D8`, `L38-D12`, `L38-D17`–`L38-D19`). Mért a `Q2`-höz: ma
  nincs `implement-input-from-prev.md`, és a `06` nem olvas átadó fájlt (`shared/input-from-prev.md:20–23`).
- 2026-12-09 — A Felhasználó kérésére (*„a plan és a task írásban is vannak cross check kapuk … traingin-modban
  egyszerűsítve”*): mérés (2.6), két javaslat, a Felhasználó mindkettőt választotta (`Q8`) → `L38-D21`, `L38-D22`, `P10`.
- 2026-12-09 — A Felhasználó kérésére: előfeltétel-ellenőrzés a telepítőben; mérés (2.7), a Felhasználó a list38-ba
  kérte (`Q9` → B) → `L38-D23`, `P11`; a `Q7` újranyitva (a kör most már a telepítőt is érinti).
- 2026-12-09 — `Q7` újranyitva és újra lezárva (A): a natív Windows-próba a zárás előtt fut, a Felhasználóval (`L38-D19`,
  `E20`).
- 2026-12-09 — A Felhasználó döntése (`Q11`): a kör végi teljes mátrix-futás megszűnik; csak a módosított rész tesztjei
  futnak, és a kör végén a Felhasználót kérdezzük egy ciklus-próbáról → `L38-D25`, `L38-D26`, `P13`; az `L38-D20`
  átírva (célzott alap-futás), a `P8` beolvadt.
- 2026-12-09 — A Felhasználó kérdésére („a dokumentáció frissítése fel van véve?”) a 9. szakasz pótolva: a négy
  issue-döntés és a ciklus-próba sorai mérve; a Felhasználó kérésére a dokumentáció ezután gépi őrrel kötelező →
  `L38-D34`, `P20`, `E33`; az `L38-D15`, `D16`, `D18`, `D19`, `D33` sora pótolva.
- 2026-12-09 — A Felhasználó kérésére a négy nyitott issue (`#16`, `#20`, `#21`, `#22`) elemezve és újramérve (2.10):
  a `#20` első oka a list37-ben megoldódott, a többi ma is fennáll → `L38-D29`–`L38-D33`, `P16`–`P19`, `E29`–`E32`;
  a fejlécbe `Forrás:` sor.
- 2026-12-09 — A Felhasználó megállapodása a kör ciklus-próbáiról: két próba, csak Copilottal — rendes és gyakorló
  telepítés, egy ciklus a PR feladásáig, elfogadás, `/as-finish-pr` → az `L38-D18` és az `E13` átírva (az adam-demo
  helyett az `alerant/ale-spec-test`); a `P15` ezért a sorrendben a próbák előtt kész.
- 2026-12-09 — A próba-repó: `alerant/ale-spec-test`, a token a Felhasználótól (`secrets/gh-api-key`); mérve: üres,
  privát, olvasás és push rendben. A Felhasználó kérésére a ciklus-próba az asdev eszköz képessége: friss klón, szűz
  állapot, az LLD a `docs/`-ba, telepítés (alap: Claude Code + Sonnet), ciklus(ok) a megállapodásig, visszagyalulás
  → `L38-D28`, `P15` (új skill: `asdev-cycle-trial`). A Felhasználó döntése: teljesen automatizált (válaszlapok az
  LLD-ből); késői lépéshez mesterséges előzmény; hogy mit mérünk, a Felhasználó dönti el, a kör változásai szerint.
- 2026-12-09 — A Felhasználó kérésére (`Q12`): a `tests/test-LLD.md` az asdev eszköz része; minden ciklus-próbánál
  felajánljuk, a ciklusok számáról és a lépésekről a Felhasználó dönt → `L38-D27`, `P14`.
- 2026-12-09 — A Felhasználó kérésére: az asdev eszköz nyelvének ellenőrzése (2.8); a válasz (`Q10`): minden angol,
  kivéve a magyar párral bíró dokumentációt; a körök fájljai a Felhasználó nyelvén maradnak → `L38-D24`, `P12`.

- 2026-12-09 — A `tests/test-LLD.md` a Felhasználó fájlja; a specifikáció commitjával (`a0781cb2`) került
  verziókezelésbe — az `L38-D27`, a `P14` és az `E26` ehhez igazítva.
- 2026-12-09 — Validálás (`improvement-validator`, `improve-list38-validation.md`): 22 megállapítás — 21 javítható,
  átvezetve (a kapu által nyitottnak látott `nyitva` szó a `Q2`/`Q7`-ben, a feladatlista `E`-sorai, az `L38-D33`
  csomagja, az `L38-D21` lenyomata a törzsből, a `BC1` a gyakorló blokkolók közt, az `L38-D8`/`D16`/`D17`/`D29`
  szövege, mért számok és sorszámok, hiányzó dokumentáció-sorok, `E34`, `E35`, bővített `E6`/`E23`/`E30`/`E32`, a
  „rács-teszt” helyett „olvasó-leltár teszt”); 1 döntés kell → `Q13` (A: 5 perces küszöb a referencia-jegyzékre,
  `L38-D25`). Állapot: `Végrehajtásra kész`.
- 2026-12-09 — A Felhasználó kérése a végrehajtás elején: az `alerant/ale-spec-test` próbáiról **teszt-jegyzőkönyv**
  készüljön — melyik `/as-…` parancs hogyan futott (ágens, indító parancs, kilépési kód / kapu-ítélet), hol voltak
  hibák (lépés, kimenet), mi mennyi ideig futott; a végén összesítő tábla. A `P15` az `L38-D28` 6. lépését
  (jegyzőkönyv) így valósítja meg, és a két `E13`-próba jegyzőkönyve ebben az alakban kerül a Naplóba.
- 2026-12-09 — `P13` kész: `tests/lib/targeted.py` (a diff → eset leképezés egy táblában, az okok, az alap-futás
  szétválasztása), a futtató `type: targeted`-je (`--auto` mindig célzott; `--type targeted`, `--since`; a `--dry-run`
  esetenként az okkal; a `summary.json` `targeted` és `baseline` mezője; a `summary.md` „saját / örökölt” része), új
  `T0/gates/*` esetek (a nyelvi paritás alap és `--strict`, a termék-szöveg, a docs-fa a repón), hat
  `T0/scripts/targeted/*` eset (`E23`, `E34`), a `can-merge` célzott futást kér a kör kiinduló commitjától
  (`improvement-gate/can-merge-plan-type` és `bilingual` átírva, `E24`); a skillek, a validátor, az `asdev-common.md`,
  a `framework-development.md` 1. és 6., a meta-prompt szabálya és 13. pontja, az `improvements/README.md`, az
  `ale-spec-directory-structure.md` (`E25` a ciklus-próba kérdésével). **Mért (`Q13`):** a referencia-jegyzék
  elfogadása mind a 144 telepítésre 57 s → a jegyzék teljes marad, prompt-változásnál mind a 144 telepítés fut.
  **Eltérés:** a lista ```framework-test``` blokkja `type: auto` marad — az átírása a validáló commit óta nem
  végrehajtási nyom lenne, és a megszakadt végrehajtás kapuja (`can-implement`) nem engedne tovább; a futtató és a
  kapu a terv `auto`-ját `targeted`-ként olvassa (figyelmeztetéssel). Tesztek: a teljes T0 egyszer (731 pass, 1 fail — az
  új `targeted/reasons` túl szigorú volt, javítva), utána a célzott futás `20261209T175533Z-targeted`: 569 pass,
  4,3 perc; az alap-futás kézi próbája a `d2e1eb29`-en lefutott (két kitalált bukás → „saját”); `docs-tree-check`,
  `product-text-check`, `lang-parity --strict` zöld.
- 2026-12-09 — `P5` kész: `training_banner.training_accepted(cycle, folder)` a gyakorló elfogadás egyetlen olvasója;
  a `cycle-status.py` és a `validate-gate-check.py` másolt betöltője helyett ezt hívja, a `training-accept.py`
  `active()`-ja rá delegál, a `phase-close.py validated()` és a `pr-round.py _green_round()` (rajta át a
  `fresh_decision` és a `skip`) elfogadás mellett zöldnek látja a körkorlát utáni ciklust — a 2.4 rés zárva. **Mért:** a
  `training-round.py` nem olvas ítéletet, csak a `training-accept.py`-t hívja íróként (alfolyamat), ezért ott nincs
  átírandó olvasó. A `08` és a `09` (hu, en) státusz-kapuja egy sorral mondja ki a gyakorló elfogadást és a közös
  olvasót. Új T0: `training-accept/reader-inventory` (`E9`: a terméken zöld, egy visszatett saját betöltővel piros;
  kivételek indokkal: `round_report.py`, `training-accept.py`, `contract-guard.py`, `training_banner.py`) és
  `training-accept/readers-accept` (`E10`: a `validated()` és a `_green_round()` elfogadás előtt nem, után igen,
  éles scriptekkel nem). Célzott futás `20261209T180331Z-targeted`: 443 pass, 144 fail — mind a referencia-jegyzék
  szándékos eltérése (8 script-fájl); az alap-futás élesben is lefutott (144 saját, 0 örökölt); a jegyzék elfogadva
  (`--type auto --level 0 --accept`, 144 telepítés, 0,9 perc). `docs-tree`, `product-text`, `lang-parity` (alap,
  `--strict`) zöld; doksi: `ale-spec-directory-structure.md` (`training_banner.py`, `training-accept.py` sora).
- 2026-12-09 — `P1` kész: a `04` (rendes és gyakorló, hu, en) szabálya kötelező `⟂` a külön fájlba író, nem függő
  `[RED]`/`[GREEN]` taskokra, kivétel-sorral (`<field:f_no_parallel>`, új mező-kulcs; a „csak ha valóban időt takarít
  meg” mondat kikerült); a `lang/{hu,en}/04-write-tasks.md` mintája egy jelölt `[RED]`-hármassal (3. csoport, a
  lefedettségi táblák soraival); `analyze-gate-check.py` `T7` (`ag_task_parallel_missing`, `Suggested`). **Mérés és
  döntés:** a `T7` a gépen lévő 57 valódi `tasks.md`-ből 30-ban jelzett volna — 22 `[RED]`-futam (külön tesztfájlok,
  valóban párhuzamosíthatók) és 52 `[GREEN]`-futam, ezekben gyakori a fájl-oszlopból nem látható függőség (pl. a
  `RedisConfig` a `RedisProperties`-t használja, a `build.gradle` függősége kell a kódhoz) — a 8. szakasz megállási
  feltétele; a Felhasználó döntése (2026-12-09): **a `T7` csak `[RED]`-futamra jelez**, a `04` szabálya marad
  `[RED]`/`[GREEN]`-re. Új T0: `analyze-gate-check/t7-parallel-missing` (`E2`: három `[RED]` → `Suggested`; kivétel-sor,
  jelölés, két task, közös fájl, három `[GREEN]` → nincs jelzés; soha `Must fix`). Doksi: `cycle-artifacts.md` (hu, en,
  *Párhuzamos feladatok*: kötelező feltétel, kivétel-sor, a kapu javaslata), `quality-gates.md` (hu, en, új bekezdés),
  `troubleshooting.md` szójegyzék (`T4`, `T7`). Tesztek: referencia-jegyzék elfogadva (144, 1,0 perc), célzott futás
  `20261209T183521Z-targeted`: 650 pass, 5,7 perc; `lang-parity` (alap, `--strict`), `product-text`, `docs-tree` zöld.
- 2026-12-09 — `P2` kész: a gyakorló `05` (hu, en) egy kör — a kapu, a két elemzés, a riport kapuja; nincs fixer
  (a frontmatterből kikerült a három fixer subagent, az `analyze-task.md` kimenet és a `write-scope-check.py`), nincs
  záró ellenőrzés és kérdés; zárás: `PASS`, vagy nyitott `Must fix` mellett `<status:pass_training>` (új kulcs: hu
  `PASS (gyakorló elfogadás)`, en `PASS (training acceptance)`) és `implement-input-from-prev.md`; az `after_analyze` a
  nem `FAIL` ágon `--stopped` nélkül; `FAIL` csak a nem teljes diagnózisnál. Az IP1 táblája (hu, en) új sort kapott, a
  `06` kivétel-mondattal. **Az olvasók:** a közös olvasó a `training_banner.py`-ban (`is_training_pass()`,
  `analyze_passed()` — a `P5` mintájára); a `cycle-status.py` ezt kérdezi (a `phase-close.py` rajta át olvas — külön
  `05`-ága nincs, ez a mérés eltér a lista szövegétől); az `analyze-gate-check.py --report-only` gyakorló telepítésben
  elfogadja (RC9: kell nyitott `Must fix`, és mind benne az átadó fájlban), rendes telepítésben RC8-cal megáll. A `06`
  és a `manual-test-plan` (hu, en) frontmattere megnevezi; a belépőjük a csak gyakorló telepítésbe kerülő
  `shared/training-analyze-accept.md` és (a `06`-ban) `shared/training-implement-input.md` blokkot kapja
  (`INCLUDE-TRAINING`), így rendes telepítésben a gyakorló státusz ismeretlen marad. Tesztek: a `T0/training-mode/*`
  szerkezet-ellenőrzése (fixer nélkül, egy kör, a gyakorló státusz és az átadó fájl; a `06` és a `manual-test-plan`
  blokkja csak a gyakorló telepítésben); új szkript-eset `training-accept/analyze-pass-training` (`E3`, `E4`, `E14`:
  gyakorló telepítésben a kapu elfogadja és az átadó fájlt kéri, a `cycle-status.py` kész elemzést mutat; rendes
  telepítésben a kapu megáll, az elemzés nincs kész). Doksi: `cycle-artifacts.md` (két tábla), `full-flow.md`,
  `installation.md`, `plugins.md`, `self-healing-loops.md`, `skills-and-agents.md` (`05`, `06`, `manual-test-plan` sora),
  `quality-gates.md`, `troubleshooting.md` (`IP1`), `ale-spec-directory-structure.md` (két shared sor, a
  `training_banner.py` sora, a fa, az 5 fájlos átadó sor, a `training/` bekezdés). Referencia-jegyzék elfogadva (144,
  1,0 perc); célzott futás `20261209T190007Z-targeted`: 651 pass, 5,5 perc (az első futás 6 bukása a saját tesztem
  hibája volt: a tiltott szavakat a telepített szövegben kereste, ahol a közös blokkok jogosan nevezik meg őket — a
  forrásfájlra szűkítve); `lang-parity` (alap, `--strict`), `product-text`, `docs-tree` zöld.
- 2026-12-09 — `P10` kész: `analyze-gate-check.py` — **a lenyomat** (`L38-D21`): gyakorló telepítésben a tervezési mód
  (`--plan-code-only`, `--plan-only`, a `04` záró teljes futása; `--emit-slices` / `--iteration` / `--since` / `--verbose`
  nélkül) `PASS` után `analyze/gate-stamp.json`-t ír (a mód, a `spec.md` / `plan.md` / `tasks.md` és a `conventions.md`
  törzsének sha256-ja — a gyakorló figyelmeztetés, a státusz-sor, a `<field:f_gate_code>` és a `<field:f_gate>` sora
  nélkül —, és a script saját hash-e); a következő, azonos vagy szűkebb módú hívás változatlan törzsön egy sort ír és
  `0`-val lép ki. **A kétszintű profil** (`L38-D22`): a tervezési módban a `TRAINING_BLOCKING`-on kívüli tétel egy külön
  `## Suggested` blokkba kerül, a darabszám-sorral (új `ui` kulcsok: `ag_stamp_reused`, `ag_stamp_written`,
  `ag_training_demoted`). **A szabályonkénti mérés** (a szabály ellenőrző függvényének `sec` / `fld` kulcsai, és hogy
  melyik másik script olvassa őket; a halmaz a kódban kommentként is): a lista jelöltjein (`P1`–`P5`, `TI1`, `TI2`,
  `TS6`, `TP4/b`, `PH1`–`PH3`, `G1`, `KT2`, `D1`, `D2`, `T1`–`T6`, `TX1`, `NX4`, `NX6`, `R1`, `TMP1`–`TMP5`, `SRC1`, `BC1`)
  felül a mérés szerint blokkol: `GA1` és `VS1` (a bélyeg, a verziólépés — `phase-commit.py`, `version-bump.py`), `C6`,
  `EV1`–`EV5`, `EV11`, `EV12`, `DA1`–`DA4`, `HT1` (a környezet és a deploy — `run-tests.py`, `ds22-gate-check.py`), `A1`
  (a futtatott belépési pontok — `run-tests.py`), `S1` (a kötelező táblák, köztük a gépi táblák); egyetlen script sem
  olvassa, tehát a tervezésben `Suggested`: `A2`/`A2b`/`A2c` (fájl:sor horgonyok), `A3` (a dokumentum hangja), `C5` (a
  visszaállítás állapota), `C7` (a deploy-konfiguráció forrása), `FT1` (nyitott feltevés), `V1` (a spec artefaktumának
  átvétele); a gyakorló profil eddig is kihagyott szabályai (`TRAINING_SKIPPED`) változatlanok. A gyakorló `05` a
  `--emit-slices --iteration 1` miatt lenyomat nélkül, teljes profillal mér. A lenyomat a ciklus mappájában van, így a
  fázis-commit viszi (az írási határ a ciklus mappáján belül mindent enged). Gyakorló szöveg: új
  `shared/training-gate-lines.md` (hu, en) a `03a`, `03b`, `04` kapu-hívásai után; a `05` 0. lépése és mappafája. Tesztek:
  új `analyze-gate-check/training-stamp` (`E16`) és `analyze-gate-check/training-demote` (`E17`: `FT1` a tervezésben
  `Suggested`, `--verbose`-zal és rendes telepítésben `Must fix`; `R1` mindkettőben blokkol); a régi
  `analyze-gate-check/l37-training-cycle` harmadik hívása most a lenyomatot használja — az eset ezt méri, és a lenyomat
  törlése után a profil sorát. Doksi: `installation.md` (hu, en, új bekezdés), `quality-gates.md` (hu, en),
  `ale-spec-directory-structure.md` (a kapu sora, a fa, a shared sor). Referencia-jegyzék elfogadva (144, 1,1 perc);
  célzott futás `20261209T192127Z-targeted`: 653 pass, 5,7 perc (az előző futás 2 bukása a `l37-training-cycle` régi
  elvárása volt); `lang-parity` (alap, `--strict`), `product-text`, `docs-tree` zöld.
- 2026-12-09 — `P11` kész: `install-helper.py --check-prereqs [<platform> [<provider>]]` — egy tábla mindkét telepítőnek
  (`PREREQ_GENERAL`: git 2.23, podman / docker, pandoc, xelatex, mermaid-filter; `PREREQ_AGENT`: `claude`, `copilot`,
  `codex`, `cursor-agent`, `agy` 1.2.11; `PREREQ_PROVIDER`: `gh`, `glab`), `warn` / `info` sorokkal (a talált verzió, a
  minimum, mire kell, a telepítési sor; a csak exporthoz kellők `info`). Az `install.sh` `check_prerequisites` és az
  `install.ps1` `Test-Prerequisites` az üdvözlő képernyő után az általánosakat, a választások után az ágens és a
  szolgáltató parancsát kéri le; soha nem állít meg. Eltérés a listától (mért): a `check_python` nem olvadt be, mert a
  segéd maga is Python — a Python-ellenőrzés a segéd hívása előtt marad; az `agy`-menü ajánló jelölése is marad, a
  minimuma (1.2.11) most a táblában is ott van. Teszt: új T1-129, T1-130 (bats és Pester, szűk `PATH`, hamis régi git);
  a teljességi teszt (`catalog.py`) a segéd `PREREQ_MESSAGES` szövegeit is a telepítők hibaüzenetei közé veszi. Doksi:
  `README.md`, `README-HU.md`, `installation.md` (Előfeltételek, 2. lépés), `troubleshooting.md` (két új sor),
  `platform-integration.md` (hu, en), `ale-spec-directory-structure.md`. Referencia-jegyzék elfogadva (144, 1,1 perc).
  Célzott futás `20261209T193653Z-targeted` (24,2 perc, a teljes T1 / T1′ a telepítő-változás miatt): 1058 pass, 2 fail —
  a két új Pester-eset segédfüggvénye a `BeforeAll`-on kívül állt; javítva, a két eset a konténerben újrafuttatva zöld.
  `lang-parity` (alap, `--strict`), `product-text`, `docs-tree` zöld.
- 2026-12-09 — `P3` kész: új `prompts/scripts/input-from-next.py` (`add`, `close [--rejected]`, `check`, `status`) — a
  visszaküldött tételek egyetlen írója: egy `add` egy köteg (JSON tétel-fájl: `missing`, `refs`, `waits`), minden tétel
  alatt gépi sor; küldő → célfázis páronként legfeljebb két köteg, új köteg csak az előző lezárása után (`exit 1`, a
  kiút szövegével); gyakorló telepítésben minden `add` `exit 1`; érvénytelen irány `exit 2`. Eltérés a listától
  (mért): a gépi sor `<!-- nx: <küldő>→<cél> batch=<n> -->` (a `köteg=` helyett), mert a termék két nyelvű, és a sort a
  script olvassa, nem ember. `doc_parsers.send_back_items` (minden tétel: állapot, `pair`, `batch`), az
  `open_send_back_items` erre épül; az `analyze-gate-check.py` `NX6`: a gépi sor nélküli nyitott tétel és a korlát
  feletti pár `Must fix` (a `--plan-code-only` itt is csak a `02` / `03a` tételt nézi); a script a kapuba modulként
  töltődik. 33 új `ui` kulcs (hu, en; a `rejected` a termék `input-from-prev` szóhasználatát követi). A `lang-parity`
  egy szóhasználati eltérést mutatott: az `en` `03b` blokkjában „test-plan quality check” → „test plan quality check”.
  Teszt: új `input-from-next/writer` (`E5`, `E7`: köteg, a nyitott előző köteg, a korlát és a kiút, `status`,
  érvénytelen irány, kézzel írt tétel → `check` és a kapu `NX6`, gyakorló elutasítás fájl nélkül), `REQUIRED_SCRIPT_CASES`
  bővítve; a meglévő `NX_SPEC` / `NX_PLAN` minta gépi sort kapott. Doksi: `cycle-artifacts.md` (a menet: egy köteg,
  korlát, gépi sor, `close`), `quality-gates.md` (a scripten át — szabály-azonosító nélkül, a `DG12` szerint),
  `troubleshooting.md` (két új sor, a szójegyzékben `NX6`), `ale-spec-directory-structure.md` (a script sora, a shared
  sor) — hu, en. Referencia-jegyzék elfogadva (144, 1,2 perc). Célzott futás `20261209T201010Z-targeted`: 1061 pass,
  22,6 perc; `lang-parity` (alap, `--strict`), `product-text`, `docs-tree` zöld.
- 2026-12-09 — `P4` kész: a szabály (`shared/input-from-next.md`, hu, en) — `NX1`: új *A küszöb* bekezdés (csak a
  munkát megakasztó hiány megy vissza; az ellentmondó mondat és a végrehajtási részlet feltevés, lezárt kérdésként;
  gyakorló telepítésben nincs visszaküldés), a tételt csak az `input-from-next.py` írja; `NX3` 1. pont: *Mindent
  egyszerre* — egy köteg, a script hívása, a korlát és a kiút („nem próbálkozol újra”); `NX5`: a lezárás a
  `close`-zal. A `lang/{hu,en}/input-from-next.md` `NX2` mintája gépi sort kapott. A rendes `03a`, `03b`, `04` (hu, en)
  minden tétel-író mondata megnevezi a scriptet (12 hely). A gyakorló `03a`, `03b`, `04` (hu, en): kikerült a
  visszaküldés minden ága (a frontmatter sorai, az `INCLUDE-ON-DEMAND`, a `03a` NX5 belépő-pontja — a helyén „Nincs
  visszaküldés”, a számozás marad —, a `03b` belépő kapujának `1` ága, a megállási listák sorai, a `reopen-on-input`
  feltételéből a visszaküldött tétel); helyette a fázis dönt, lezárt kérdéssel (`<status:training_model_decision>`).
  Az angol szóhasználat: a lezárás `→ rejected`, a termék `input-from-prev` blokkjával egyezően (a `→ discarded` az
  `NX1` / `NX5` és a `cycle-artifacts.md` angol szövegében átírva). Javítás a `P3` naplósorához: az új `ui` kulcs 31,
  nem 33. Teszt: új `input-from-next/rule-texts` (`E6`). Doksi: `full-flow.md` (a köteg, a korlát, a feltevés; gyakorló
  módban nincs visszaküldés), `skills-and-agents.md` (`03a`, `04` sora), `installation.md` (gyakorló mód) — hu, en.
  Referencia-jegyzék elfogadva. Célzott futás `20261209T204042Z-targeted`: 1062 pass, 15,9 perc; `lang-parity` (alap,
  `--strict`), `product-text`, `docs-tree` zöld.
- 2026-12-09 — `P6` kész: `training-accept.py --stopped --failure <failed-validation-NN.md>` (a rekordban
  `stopped: true` és a hibaleírás neve; kör nélkül is — `round: null`, a közös olvasó ezt is egyezőnek veszi; rendes
  telepítésben `exit 2`, `--failure` nélkül `exit 2`). Az olvasók: a `validate-gate-check.py` saját fejléc- és
  ⚠-szöveggel (a megállást nevezi meg), a `cycle-status.py` ⚠ sora „lezárva gyakorló elfogadással (a validálás
  megállt)”, és a validálás fázisa elfogadásnál kész (`DONE`); a `phase-close.py validated()` a riport nélküli, első
  kör előtti megállás rekordját is látja (csak gyakorló telepítésben). A `pr-round.py _green_round()` változatlanul
  a közös olvasón át enged. 8 új `ui` kulcs (hu, en). A kérdés: új `shared/training-stop-accept.md` (hu, en) — a
  gyakorló `07` és `validate-quick-flow` megállás-ágában `INCLUDE`-dal (igen esetén a státuszok `<status:done>`, a
  commit a PASS útja, `--result stop` nélkül), a rendes `09` és `09b` megállás-ágában `INCLUDE-TRAINING`-gel (a
  `09`: a dev-környezet visszaállítása marad, a léptetés visszaállítása kimarad, a beolvasztás „dev-teszt nélkül
  (gyakorló elfogadás)” sorral; a `09b`: a léptetés visszaállítása és az `after_merge --stopped` kimarad, a 3. lépés
  jön). Eltérés a listától (mért): a `09` / `09b` feltételét a telepítő `INCLUDE-TRAINING` jelölője adja (rendes
  telepítésben a szöveg nincs is ott), nem futás közbeni `training_mode()` kérdés — az eredmény ugyanaz, a szöveg
  rövidebb; a `09` / `09b` validálását maga a gyakorló `07` futtatja (`kör-mappa`), így a kérdés elsőként ott hangzik
  el, és a `09` / `09b` a már álló rekordnál nem kérdez újra. Teszt: új `training-accept/stopped` (`E8`: rendes →
  `2`, gyakorló → rekord, a záró kapu `0` ⚠-sorokkal, a `validated()` és a `_green_round()` átenged, a
  `cycle-status` sora; ugyanez rendes scriptekkel megáll; az első kör előtti megállás), a `T0/training-mode/<platform>`
  a blokkot a gyakorló telepítésben megköveteli, a rendesben tiltja. Doksi: `self-healing-loops.md`, `full-flow.md`,
  `lightweight-flow.md`, `installation.md`, `troubleshooting.md` (új sor) — hu, en; `ale-spec-directory-structure.md`
  (a script sora, a shared sor). Referencia-jegyzék elfogadva. Célzott futás `20261209T210858Z-targeted`: 1063 pass,
  20,5 perc; `lang-parity` (alap, `--strict`), `product-text`, `docs-tree` zöld.
- 2026-12-09 — `P7` kész: a `03b` belépő kapujának `exit 1` ága (rendes, hu, en) három esetre bomlik: mind `NX4` →
  a célfázishoz küldés (mint eddig); mind kis rés → helyben javítás az 5. megengedett bővítés szerint, egy
  jóváhagyással, lezárt kérdéssel („helyben javítva a `03b`-ben”), utána újra `--plan-code-only`; van érdemi → STOP,
  visszaküldés a `03a`-nak az `input-from-next.py add`-dal. A gyakorló `03b` (hu, en): a kis rés kérdés nélkül
  helyben, az érdemi tétel feltevés, mindkettő `<status:training_model_decision>`-nel. Közben javítva a `P4` egy
  hibája: a tétel-író mondatok cseréje a magyar `03b:141` „kerülnek” szavát kettévágta („… (NX3)nek”) — ez az egy hely
  volt, az új szöveg már helyes. Teszt: új `input-from-next/03b-entry-gate` (`E11`). Doksi: `full-flow.md` (hu, en: a
  kis rés a belépő kapunál is helyben). Referencia-jegyzék elfogadva. Célzott futás `20261209T213249Z-targeted`:
  1064 pass, 21,1 perc; `lang-parity` (alap, `--strict`), `product-text`, `docs-tree` zöld.
- 2026-12-10 — `P16` kész (`#21`): az `analyze-gate-check.py` új `_without_references()` segédje a cím-gyűjtés előtt
  kiüríti a `Források — …` / `Sources — …` alszakaszok törzsét (a két terv-félben; a sorok száma marad) és a
  `- <példány>: <cím> — <URL>` hivatkozás-sorokat; a `check_tls_connections` (`HT2`/`HT3` célok) és a
  `check_http_everywhere` (`HT1`) ezen gyűjt. Más szabad szöveg (kockázatok, visszafelé lefedettség) mérve marad. A
  `03a` *TLS-kapcsolatok* szabálya (rendes, hu, en) egy mondattal bővül; a `03b` mondata a közös
  `shared/test-scenario-design.md`-be került (hu, en: a sor, amely maga mondja, hogy nem a rendszer kapcsolata —
  rendes módban visszaküldés az `input-from-next.py add`-dal, gyakorló módban feltevés). Teszt: új
  `analyze-gate-check/tls-sources` (`E29`: `nem` mellett csak forrás-linkekkel zöld, valódi címmel `HT2`, `igen`
  mellett a tábla kötelező marad, a forrás-linkek nem célok, a `http://` forrás-link nem `HT1`). Doksi:
  `cycle-artifacts.md`, `quality-gates.md`, `plugins.md` (hu, en). Referencia-jegyzék elfogadva. Célzott futás
  `20261209T224530Z-targeted`: 1065 pass, 17,7 perc; `lang-parity` (alap, `--strict`), `product-text`, `docs-tree`
  zöld.
- 2026-12-10 — `P17` kész (`#22`): új `BC1` az `analyze-gate-check.py`-ban (`check_build_consumers`, a
  `--plan-code-only` és a teljes mód): ha a terv fejléce `**A ciklus a buildet építi:** igen`, a build-szekció
  (`[P-BUILD…]`, vagy a leltárt hordozó `[P-…]`) alatt álljon a `**Build-fogyasztói leltár:**`, és a ciklus végéig
  futó horgonyra (`implement_check`, `validate_scan`) kötött, engedélyezett példányok (`.alespec-plugins/*/config.json`,
  a `plugin_settings` `cmd` / `command` / `*_cmd` / `*_command` kulcsai, a teardown nélkül) és a `conventions.md`
  `planned` sorainak parancsaiból kiolvasott Maven-, Gradle-, npm-nevek (`build_tokens`: `spotless:check` →
  `spotless`) a build-szekcióban, a leltárban vagy a *Új függőségek* alatt szerepeljenek — különben `Must fix`,
  célfázis `03` (a `03a`). A `BC1` már a `TRAINING_BLOCKING` halmazban állt (a lista korábbi felmérése szerint);
  most kapott mérést. Új kulcsok: a `f_build_consumers` mező és 4 `ui` kulcs (hu, en). Szöveg: a rendes `03a` (hu,
  en) új bekezdése a leltárról, a gyakorló `03a` (hu, en) egy pontja, a `quality-check-plan-code.md` `GC1` fordított
  iránya, a rendes `03b` (hu, en) olvasási listája a `.alespec-plugins/*/config.json`-nal. Teszt: új
  `analyze-gate-check/build-consumers` (`E30`: leltár és `spotless` nélkül két `BC1`, a leltárral zöld, nem építő
  ciklusban semmi, letiltott példány nem fogyasztó, a `TRAINING_BLOCKING` tagság, a `GC1` / `03a` / `03b` szövegek).
  Doksi: `full-flow.md`, `alespec-sdlc.md`, `quality-gates.md` (új bekezdés), `troubleshooting.md` (sor és
  szójegyzék) — hu, en; `ale-spec-directory-structure.md`. Referencia-jegyzék elfogadva. Célzott futás
  `20261209T235021Z-targeted`: 1066 pass, 15,7 perc; `lang-parity` (alap, `--strict`), `product-text`, `docs-tree`
  zöld.
- 2026-12-10 — `P18` kész (`#20`): az `analyze-gate-check.py` új `--plan-categories <kategória>:<local|remote>,…`
  módja (önálló ág, csak a `plan.md` cél-környezetét és a `conventions.md`-t olvassa): `KT2` a szótáron kívüli
  kategóriára, `EV5` a tervezett távoli kategóriára, amelynek `conventions.md`-beli parancsa lokális címet hív (a
  kiút megnevezve: `<kategória>-remote`), `EV10` a nem lokális cél-környezetnél, ha nincs távoli kategória; `KT2`
  esetén a kimenet a kérésfájl javaslata a következő szabad `.alespec-requests/conventions-NN.md` helyével és a
  pontos `/as-project-setup kérés: …` paranccsal. A rendes `EV5` üzenete is megnevezi a kiutat (`ag_ev5_way_out`). A
  rendes `03b` (hu, en): a száraz futás az első kérdés előtt; `KT2`-nél a `03b` maga írja a kérést, kérdés nélkül, a
  `conventions.md`-hez nem nyúl. Eltérés (mért): a gyakorló `03b` nem kapta meg — ott nincs kötelező első kérdés,
  és a gépi tábla kapuja a végén ugyanígy blokkol. A `cycle-status.py`: új `KAPU ZÖLD` állapot — egy nyitott
  tervezési fázisnál (`03a` `--plan-code-only`, `03b` `--plan-only`, `04` teljes mód) a fázis záró kapuját
  olvasva futtatja (`--verbose`: bélyeget nem ír), és ha zöld, a sor `KAPU ZÖLD — a fázis újrafuttatása zárja`,
  alatta a fázis parancsa. Eltérés (mért): csak a kiírt nézetben; a generált `cycle-status.md` (`--write`, minden
  fázis-záró commitnál) a státuszok pillanatképe marad, így a commit nem futtat kaput. 12 új `ui` kulcs (hu, en).
  Pontosítás a `P17` sorához: a `BC1` a `P10`-ben került a `TRAINING_BLOCKING` halmazba. Teszt: új
  `analyze-gate-check/plan-categories` (`E31`: `KT2` a kérés-javaslattal és a `conventions-02.md` hellyel, `EV5` a
  kiúttal, zöld, `exit 2` hibás értékre, a `03b` szöveg-sorrendje hu/en, a `cycle-status` `KAPU ZÖLD` sora egy
  nyitott `03b`-n). Doksi: `full-flow.md`, `installation.md`, `quality-gates.md` (új bekezdés), `troubleshooting.md`
  (új sor), `skills-and-agents.md` (`/as-cycle-status`) — hu, en; `ale-spec-directory-structure.md`; az
  `alespec-sdlc.md` sora a `P19`-cel együtt. Referencia-jegyzék elfogadva. Célzott futás
  `20261210T000954Z-targeted`: 1067 pass, 15,6 perc; `lang-parity` (alap, `--strict`), `product-text`, `docs-tree`
  zöld.
- 2026-12-10 — `P19` kész (`#16`): a `cycle-status.py` a `cycle-open.py` `list_open` adataival tud a ciklus
  ágáról (a modult útvonalról tölti; git nélkül vagy hibánál csendben kimarad). (a) Ha a kért ciklusnak nyitott ága
  van, és nem azon állsz, a kiírt nézet tetején `⚠ Nem a ciklus ágán állsz (…) — git switch <ág>`, és a fázisokat
  nem ítéli meg; (b) csonka mappa: minden fájlja ignorált (nincs követett, és nincs nem ignorált követetlen fájl) →
  állapot nélkül, az ág nevével; (c) a ciklus nélküli hívás listája (nem interaktív kimenet, és ha helyben nincs
  valódi ciklus-mappa) a nyitott ágak ciklusait is mutatja, az ág nevével; (d) a `main-ahead-check.py` a fő ágon a
  `cycle-status` hívásnál kiírja a nyitott ciklus-ágakat; (e) az `as-cycle-status` (hu, en) 3. lépése: az ág
  ellenőrzése a kimenet értelmezése előtt, és a `KAPU ZÖLD` jelentése. A ciklus saját ágán a kimenet változatlan.
  Eltérés (mért): a figyelmeztetés csak a kiírt nézetben áll, a generált `cycle-status.md` (`--write`, a ciklus
  ágán fut) változatlan. Közben talált hiba, javítva: az első változat a még nem commitolt ciklus-mappát is
  csonkának vette (`training-accept/stopped`, `training-round/flow` piros a `20261210T002847Z-targeted`
  futásban); a mérés most a `git ls-files --cached --others --exclude-standard`. 6 új `ui` kulcs (hu, en). Teszt:
  új `cycle-status/branch-aware` (`E32`). Doksi: `alespec-sdlc.md` (a `P18` `KAPU ZÖLD` mondatával együtt),
  `skills-and-agents.md` (`/as-cycle-status` sora, a `main-ahead-check.py` bekezdése), `troubleshooting.md` (új sor)
  — hu, en; `ale-spec-directory-structure.md` (a `cycle-status.py` és a `main-ahead-check.py` sora), a meta-prompt
  `cycle-status.md` sora. Referencia-jegyzék elfogadva (a javítás után újra). Célzott futás
  `20261210T010342Z-targeted`: 1068 pass, 15,7 perc; `lang-parity` (alap, `--strict`), `product-text`, `docs-tree`
  zöld.
- 2026-12-10 — `P20` kész: az `improvement-gate.py` új `doc-check <lista>` alparancsa: a 3. szakasz minden
  döntés-azonosítója (`- **\`LNN-Dk\`` fejű pontok; a hibajavító lista `BF-Dk`-ja is) szerepel a 9. szakasz *Döntés*
  oszlopában — a tartomány (`L38-D7`–`L38-D11`) és a puszta `D16` (az előző azonosító előtagjával) is számít;
  hiány → zár a hiányzó azonosítókkal. Csak a `Specifikáció alatt` / `Végrehajtásra kész` / `Végrehajtás alatt`
  listára mér, a lezárt kör a múlt. A `can-implement` a státusz után hívja; a `can-merge` a tábla után, a zöld
  futás előtt méri, hogy a 9. szakasz minden nem „nem érintett” sorának oldala (a *Oldal* oszlop backtickes
  tokenjei, `{hu,en}` mindkét fára, `:<sor>` nélkül; ami egy követett fájlt sem nevez, nem oldal) változott a kör
  diffjében (`git diff <kiinduló>...HEAD`). Az új üzenetek már angolok (a `P12` a többit fordítja; a `ZÁR` előtag
  addig marad). Mérve a list38-on: 34 döntés, mind dokumentálva; 95 oldal-token, mind változott eddig. Szöveg: az
  `asdev-common.md` 6. (a szabály a későbbi bővítésre is, a gépi őr), az `asdev-create-improvement-spec` (a 9.
  szakasz és a bővítés), `create-spec-from-issue`, `report-bug`, `create-plugin`, `impl-improvement-from-spec`
  (a csomag döntéseinek sorai készen), `merge-and-release` (a `can-merge` új oka), az `improvement-validator`
  7. pontja (döntésenként, a `doc-check` idézete); az asdev skillek újratelepítve (`improvements/install.sh`). Doksi:
  `improvements/README.md` (a kapu sora, a parancs-lista), `framework-development.md` (*The ordering gates*), a
  meta-prompt 11. ellenőrző pontja. Teszt: új `improvement-gate/doc-check` (`E33`: hiányzó döntés zár, a tartomány és
  a puszta `D2` számít, a `can-implement` ugyanígy, a `can-merge` a nem változott oldalt nevezi, a „nem érintett” sort
  kihagyja, a lezárt kör nem mért, a list38 zöld). Célzott futás `20261210T012131Z-targeted`: 1069 pass, 15,6 perc;
  `lang-parity` (alap, `--strict`), `product-text`, `docs-tree` zöld.
- 2026-12-10 — `P12` kész (`L38-D24`): az asdev eszköz és a keret-teszt angol. Az `improvement-gate.py`, az
  `improvement-status.py` és az `improvements/install.sh` súgója, üzenetei, megjegyzései angolok (`ZÁR` → `BLOCKED`,
  `HIBA` → `ERROR`; a kör szókincse — állapotnevek, szakaszcímek — a listából olvasva magyar marad, indoklással); a
  futtató kimenete, a `summary.md` szövege és a `summary.json` szöveges értékei angolok (a kulcsok változatlanok); a
  `tests/lib/*.py`, a bats- és a Pester-fájlok megjegyzései, docstringjei, esetnevei angolok, a magyar termék-adat (a
  termék kimenetével összevetett minták, fixture-szöveg, `tests/answers/`, `tests/t0-data/`) bájtra változatlan. Az
  idéző helyek: `asdev-merge-and-release` (`BLOCKED`), meta-prompt; más idézet nincs (grep). Új őr:
  `T0/static/asdev-english` (`tests/lib/asdev_english.py`) — megjegyzés, docstring, bats `@test`, Pester-név magyar betűt
  csak idézett termék-szóban tartalmazhat. Mérve (`E21`/`E22`): a `--help` angol, a list38 olvasható (`can-implement`,
  `doc-check` zöld), az esetszám pontosan eggyel nőtt (1154 → 1155, az őr). A referencia-jegyzék újra elfogadva (a fejléce
  angol lett). Célzott futás `20261210T061533Z-targeted`: 1155 pass, 28,3 perc; `lang-parity` (alap, `--strict`),
  `product-text`, `docs-tree` zöld.
- 2026-12-10 — `P14` kész (`L38-D27`): az `asdev-common.md` új 8. pontja (*The cycle trial — the test LLD*): ciklus-próba
  ajánlásakor vagy indításakor a skill felajánlja a `tests/test-LLD.md`-t, egy kérdéssel a ciklusok számáról (1–3) és a
  lépésekről, ajánlással (alapból az 1. ciklus a kör által érintett fázisokig); a Haikus végigfutás bemenete marad a
  `textkit`. Az `asdev-impl-improvement-from-spec` záró kérdése (b)/(c) esetén erre hivatkozik (`E25`, `E26`); a
  `framework-development.md` 6.5 végén a teszt-LLD bekezdése, az `improvements/README.md` fájl-térképén a sora. A
  telepített termékben nincs nyoma (`prompts/` grep: 0). A skillek újratelepítve. Célzott futás (`--since` a `P12`
  commitja) `20261210T064637Z-targeted`: 2 pass; `lang-parity` (`--strict`), `product-text`, `docs-tree` zöld.

- 2026-12-10 — `P15` kész (`L38-D28`): új asdev skill, az `asdev-cycle-trial` (kilencedik; telepítve a `.claude/skills/`
  alá), és a segédscriptje, az `improvements/scripts/cycle-trial.py`. A script parancsai:
  - `reset`: törli az ágakat és címkéket, majd ellenőrzi, hogy `branches → []`;
  - `clone`: a teszt-LLD a `docs/`-ba, pusholva;
  - `seed` / `snapshot`: mesterséges előzmény a rögzített állapotokból;
  - `run`: a lépés futtatása az ágens CLI-jével, a CI-tábla indító sorával; az idő, a kilépési kód és a commitok a
    jegyzőkönyvbe kerülnek;
  - `merge-pr`;
  - `report`: a Felhasználó kért jegyzőkönyve — melyik `/as-` parancs, melyik ágens, mennyi ideig, hol volt hiba.

  Tartozékok: 24 válaszlap (`tests/cycle-trial/answers/`, hu és en, `00`–`09c`); a tokenmentes T0 esetek
  (`T0/scripts/cycle-trial/{reset-local,seed-gate,answer-sheets}` — `E28`). Dokumentáció: `asdev-common.md` 5. (a
  próba-repó tokenje és jogai) és 8.; `framework-development.md` 5. és 6.5 (a menet és a token jog-táblázata);
  `improvements/README.md` (kilenc skill, ábra, tábla, fájl-térkép); meta-prompt; `ale-spec-directory-structure.md`.

  **Eltérések a listától, a Felhasználó döntései (2026-12-10):**
  1. A mesterséges előzmény sablonjait nem kézzel írtam meg előre: az első élő próba rögzíti őket (`snapshot`). A T0
     egy meglévő fixture-rel (`after-03b-hu`) méri, hogy a `seed` olyan állapotot ad, amelyet a `04` kapuja elfogad.
     Egy rögzítetlen lépésnél a `seed` megáll.
  2. A próba-projekt `local.env`-jét, a pusht, a PR-t és a beolvasztást a skill maga végzi, kérdés nélkül: *„mindent
     neked kell önállóan csinálni … ez demo”*.

  **Eltérések a listától, a mérés szerint:**
  1. A PR-t a próba jóváhagyás nélkül olvasztja be (`merge-pr`): a PR szerzője a token gazdája, és a GitHub elutasítja
     a saját PR jóváhagyását.
  2. Az ágens `gh` hívásai külön configgal (`GH_CONFIG_DIR`) kapják a próba tokenjét, így az ágens saját bejelentkezése
     érintetlen marad.
  3. A lépéslista a `09c-finish-pr`-rel bővült (`L38-D18`).

  A vázlatot egy másolatban, a `P12` futásával párhuzamosan próbáltam ki; az első futás egy hibát talált: a `snapshot`
  a repón kívüli útvonal kiírásánál összeomlott. Javítva.

  Célzott futás (`--since` a `P14` commitja) `20261210T064926Z-targeted`: 420 pass, 3,4 perc; `lang-parity`
  (alap, `--strict`), `product-text`, `docs-tree` zöld.

- **2026-12-11** — **A Felhasználó döntésével kapu nélkül a `main`-be és a `v6.0.0` kiadásba ment** a kör eddigi munkája
  (a nyitott csomagok lezárása nélkül), az `improve-list39` ágon készült munkával együtt: a külső review új modellje
  (a PR szerzőjének köre, a ciklus zárja, a process olvaszt be és zár, csak ember szava számít) és a `v5.0.0` utáni
  javítások. Célzott futás `20261211T121024Z-dev`: 677 pass. A kör `Végrehajtás alatt` marad; a #16, #20, #21, #22
  issue a Felhasználó kérésére lezárva.

## 8. Végrehajtási utasítás

- Sorrend: `P13` (a célzott futás — a kör többi csomagja már ezzel tesztel, és a kör ezzel zár) → `P5` (a közös függvény, mert a `P2` és a `P6` olvasói erre épülnek) → `P1` → `P2` → `P10` → `P11` → `P3` → `P4` → `P6` → `P7` → `P16` → `P17` → `P18` → `P19` → `P20` →
  `P12` → `P14` → `P15` → `P9` (a `P12` a végén, mert a többi csomag új tesztjei és üzenetei is angolul születnek — a `P12` a
  meglévőket fordítja).
- Csomagonként egy commit (`feat|fix|docs: improve-list38 Pk — <fél mondat>`), benne a csomag dokumentáció-sorai mindkét
  nyelven; csomagonként a célzott tesztek; a kör végén is célzott futás (`L38-D25`), teljes mátrix nincs.
- Megállás: ha egy olvasó a `P5` után sem a közös függvényen át dönt; ha a `T7` a valódi ciklusok mintáin (2.1) hamis
  jelzést ad függő párra, és ez nem szűrhető a fájl-oszlopból — akkor a Felhasználóhoz.

## 9. Dokumentáció

Mérés (2026-12-09, két körben — a második az issue-javítások és a ciklus-próba fogalmaira: `TLS`, `HTTPS everywhere`, `Sources —`, `builds the build system`, `KT2`, `EV5`, `alespec-requests`, `cycle-status`, `cycle-open`, `asdev-`, `eight skills`): `grep -rl` a `⟂`, `input-from-next`, `gyakorló elfogadás` / `training acceptance`, `training-accept`, `gyakorló` /
`training mode` fogalmakra a `docs/hu`, `docs/en` fákban, a nyitólapokon, az `ale-spec-directory-structure.md`-ben, a
`framework-development.md`-ben és a meta-promptban (2026-12-09).

| Oldal | Szakasz | Változás | Döntés |
|---|---|---|---|
| `docs/{hu,en}/cycle-artifacts.md` | *A `tasks.md` jelölői — TDD* → *Párhuzamos feladatok (`⟂`)* (`:375`) | a kötelező feltétel és a kivétel-sor; a kapu jelzése | `L38-D1`, `L38-D2` |
| `docs/{hu,en}/cycle-artifacts.md` | *Visszaküldés (`*-input-from-next.md`)* (`:106`) | a script, a köteg, a korlát, a gépi sor; gyakorló módban nincs | `L38-D7`–`L38-D11` |
| `docs/{hu,en}/cycle-artifacts.md` | a gyakorló elfogadás rekordja (`training-accept`) | a `--stopped` rekord | `L38-D13` |
| `docs/{hu,en}/cycle-artifacts.md` | a ciklusmappa fájl-táblája, az `*-input-from-prev.md` sorok (`:21`–`:24`) | új sor: `implement-input-from-prev.md` (írja: gyakorló `05` · fogyasztja: `06`) | `L38-D6` |
| `docs/{hu,en}/self-healing-loops.md`, `full-flow.md`, `troubleshooting.md` | a `09` dev-teszt hurka és a PR-kör megállása | gyakorló telepítésben a megállás kérdése és a gyakorló elfogadás (a deploy visszaállítása marad) | `L38-D12` |
| `docs/{hu,en}/full-flow.md` | *Visszaküldés a tervezési szakaszban* (`:270`); a folyamat gyakorló-sorai (`:313`, `:318`, `:332`) | a korlát és a feltevés; gyakorló módban nincs visszaküldés; a `05` egy köre; a megállt validálás lezárása | `L38-D3`, `L38-D8`, `L38-D10`, `L38-D11`, `L38-D12` |
| `docs/{hu,en}/self-healing-loops.md` | a gyakorló bevezető (`:5`); *Az 05-analyze önjavító hurok*; *Az 07-validate önjavító hurok* | gyakorló módban az elemzésnek nincs hurka; a megállás kérdése | `L38-D3`, `L38-D12` |
| `docs/{hu,en}/quality-gates.md` | *A terv kapui és a drift őrei* — *A gyakorló profil* (hu `:233` / en `:232`), *A visszaküldött tétel* (hu `:239` / en `:238`) | `T7`; `NX6`; a gyakorló státusz; a lenyomat és a kétszintű gyakorló profil (a tervezési fázisokban csak a script-kritikus szabályok blokkolnak) | `L38-D2`, `L38-D5`, `L38-D9`, `L38-D21`, `L38-D22` |
| `docs/{hu,en}/troubleshooting.md` | a visszaküldés sorai (`:95`, `:96`); *Szójegyzék* (`:107`, `NX1`–`NX5` sor `:142`) | „a visszaküldés korlátja elfogyott” sor a kiúttal; a szójegyzékbe `NX6`, `T7` | `L38-D8`, `L38-D9`, `L38-D2` |
| `docs/{hu,en}/installation.md` | *Gyakorló mód (`--training-mode`)* (`:88`) | az elemzés egy köre, a visszaküldés hiánya, a megállt validálás lezárása; a tervezési kapuk egyszerűsítése | `L38-D3`, `L38-D10`, `L38-D12`, `L38-D21`, `L38-D22` |
| `docs/{hu,en}/lightweight-flow.md` | a gyakorló sorok (`:128`, `:136`, `:143`) | a `validate-quick-flow` megállásának kérdése | `L38-D12` |
| `docs/{hu,en}/skills-and-agents.md` | a `03a`, `03b`, `04`, `05` sor (`:14`–`:17`) | a visszaküldés scripten át; a gyakorló `05` | `L38-D3`, `L38-D7` |
| `docs/{hu,en}/plugins.md` | gyakorló telepítés (`:59`) | az `after_analyze` gyakorló elfogadásnál a PASS-ágon | `L38-D4` |
| `ale-spec-directory-structure.md` | a shared-tábla `input-from-next.md` sora (`:105`); a szkript-tábla (`:160` körül, `:213`); a ciklusmappa fa (`:398`–`:403`); az `*-input-from-prev.md` sor (`:455`, „4 files”) | az új `input-from-next.py`, a `training_banner.py` közös függvénye, a `training-accept.py --stopped`; az `implement-input-from-prev.md` a fában és az 5 fájlos átadó sor | `L38-D6`, `L38-D7`, `L38-D13`, `L38-D14` |
| `docs/{hu,en}/full-flow.md` | a `03b` sor, *Visszaküldés a tervezési szakaszban* (`:270`) | a kis rés a belépő kapunál is helyben javítható | `L38-D17` |
| `improvements/framework-development.md` | 6. *The framework's tests* (6.1–6.5, `:128–195`) | a célzott futás (a kiválasztás szabályai, a `targeted` típus, a `can-merge`), az örökölt bukások, a ciklus-próba kérdése; a teljes mátrix kézi eszköz, nem zárási feltétel | `L38-D20`, `L38-D25`, `L38-D26` |
| `improvements/meta-improve-prompts.md` | *Every round defines and runs its own tests* (`:461–479`), 13. pont (`:510`) | a szabály átírása: célzott futás + a Felhasználó kérdése; a *Why* bekezdés az új indokkal | `L38-D25`, `L38-D26` |
| `improvements/improvement-prompts/asdev-common.md` | 3. (*the framework tests* sor, `:77`), 6. (a 6.1 sablonja, `:162`, `:180–188`) | `type: targeted`; a `--dry-run` az okokkal; a ciklus-próba nem a specifikációban, hanem a kör végén dől el | `L38-D25`, `L38-D26` |
| `improvements/README.md` (a fájl-térkép), `improvements/improvement-prompts/asdev-common.md` (új pont), `framework-development.md` 6. | a teszt-LLD helye és szerepe | új sorok | `L38-D27` |
| `improvements/README.md` | a fájl-térkép (`:19–20`, „the eight skills”), *The eight skills and their order* (`:34–51`): a folyamat-ábra és a skill-tábla | kilenc skill; az `asdev-cycle-trial` sora (mikor, mit csinál, az `alerant/ale-spec-test`), a helye az ábrán (a végrehajtás végén, a Felhasználó kérésére); a `tests/test-LLD.md` és a `tests/cycle-trial/` | `L38-D27`, `L38-D28` |
| `improvements/framework-development.md` | „A round is driven by eight developer skills” (`:102`); 6. (a ciklus-próba) | kilenc skill; a ciklus-próba menete, a próba-repó, a token jog-táblázata, a válaszlapok és a mesterséges előzmény | `L38-D28` |
| `improvements/improvement-prompts/asdev-common.md` | a bevezető („every `asdev-` skill”), 5. (a token: az `ale-spec-test` kulcs szerepe) | a próba-repó tokenje és jogai | `L38-D28` |
| `improvements/meta-improve-prompts.md` | a skill-felsorolás (`:438–439`), *Every round defines and runs its own tests* | az `asdev-cycle-trial` helye a körben | `L38-D28` |
| `ale-spec-directory-structure.md` | `improvements/` (`:25`), `tests/` (`:26`) | `improvements/scripts/cycle-trial.py`; a `tests/test-LLD.md` és a `tests/cycle-trial/` (válaszlapok, mesterséges állapotok) — nem települnek | `L38-D27`, `L38-D28` |
| `docs/{hu,en}/cycle-artifacts.md` | *A `TLS connections` tábla és a `HTTP exceptions` lista* (`:181`) | a `Sources`-linkek és a hivatkozás-sorok nem célok; `HTTPS mindenhol: nem` mellett csak valódi szolgáltatás-cím teszi kötelezővé a táblát | `L38-D29` |
| `docs/{hu,en}/quality-gates.md` | *HTTPS mindenhol és a tanúsítványok* (hu `:257` / en `:256`) | a `HT2`/`HT3` cél-gyűjtése kihagyja a `Sources` alszakaszokat | `L38-D29` |
| `docs/{hu,en}/plugins.md` | a `Sources` alszakasz (`:121`) | egy mondat: a kapu nem olvassa kapcsolatként, a link kattintható marad | `L38-D29` |
| `docs/{hu,en}/full-flow.md` | *A ciklus, amely a build-rendszert építi* (`:244`) | a build-fogyasztói leltár (a `planned` sorok, a kötött plugin-példányok, a tesztkeret) és a `BC1` | `L38-D30` |
| `docs/{hu,en}/alespec-sdlc.md` | *Az első ciklus építi a buildet* (hu `:75` / en `:77`) | fél mondat: a terv leltárban sorolja, mit kell a buildnek futtatnia | `L38-D30` |
| `docs/{hu,en}/quality-gates.md` | *A terv kapui és a drift őrei* (a `--plan-code-only` kapuinak felsorolása) | új sor: `BC1`; új mód: `--plan-categories` (`KT2`, `EV5`/`EV10` szárazon, a `03b` elején) | `L38-D30`, `L38-D31` |
| `docs/{hu,en}/full-flow.md` | *Ha a kérés a `conventions.md`-t érinti* (`:234`) | a `03b` maga írja a `.alespec-requests/conventions-NN.md`-t és kiírja a parancsot, kérdés nélkül | `L38-D31` |
| `docs/{hu,en}/installation.md` | *A `.alespec-requests/` mappa* (`:180`) | a `03b` is ír ide (a kategória-szótár kérése) | `L38-D31` |
| `docs/{hu,en}/alespec-sdlc.md` | *Megkeresi a futó ciklust — minden ágon* (hu `:196` / en `:203`) | a `cycle-status` is: a nyitott ciklus-ág figyelmeztetése, a csonka mappa, a lista az ágakkal; a „KAPU ZÖLD” sor | `L38-D31`, `L38-D32` |
| `docs/{hu,en}/troubleshooting.md` | a tervezési fázisok sorai és a *Szójegyzék* | új sorok: `BC1` („a build nem futtatja a … parancsot”), „a `03b` kategória-kérést írt”, „Nem a ciklus ágán állsz” — mit jelent, mit tegyél; a szójegyzékbe `BC1` | `L38-D30`–`L38-D32` |
| `ale-spec-directory-structure.md` | a szkript-tábla `analyze-gate-check.py` (`:160`) és `cycle-status.py` sora | `BC1`, `--plan-categories`; a `cycle-status` ág-tudata | `L38-D30`–`L38-D32` |
| `docs/{hu,en}/lightweight-flow.md` | *Még meg nem épített build* (hu `:149` / en `:148`), *HTTPS a quick-flow-ban* (hu `:145` / en `:144`) | **mért: nem érintett** — a gyors út nem a `03a`/`03b` kapuit futtatja | — |
| `docs/{hu,en}/self-healing-loops.md`, `docs/{hu,en}/troubleshooting.md` | a megállt gyakorló validálás sorai (a `L38-D12` sorai mellett) | a lezárt állapot: a dokumentumok `kész`, a `cycle-status.md` „lezárva gyakorló elfogadással (a validálás megállt)” | `L38-D15` |
| `docs/`, nyitólapok, `ale-spec-directory-structure.md` | — | **mért: nem érintett** — az olvasó-leltár teszt (T0), a két Copilot-próba, a natív Windows-próba és az issue-k életciklusa a keret saját tesztje, illetve a kör menete | `L38-D16`, `L38-D18`, `L38-D19`, `L38-D33` |
| `improvements/improvement-prompts/asdev-common.md` 6. (`:207`), `improvements/README.md` (`improvement-gate.py` sora, `:24`, `:88`), `improvements/framework-development.md` (a kör menete), a meta-prompt (a kapuk leírása, a 9. szakasz szabálya) | a Dokumentáció szakasz | a kötelező sor minden döntésre (bővítéskor is), a `doc-check`, a `can-implement` és a `can-merge` új mérése | `L38-D34` |
| az asdev skillek (`create-improvement-spec:83–86`, `create-spec-from-issue:79–80`, `report-bug:58–59`, `create-plugin:115`, `impl-improvement-from-spec:62`, `:101`, `merge-and-release:29–31`), `improvement-validator:74–78`, `improvements/README.md:24`, `:55`, `:88` | a teszt-lépések | a célzott futás; az `impl` záró kérdése; a validátor 10. pontja az új blokkot méri | `L38-D25`, `L38-D26` |
| `improvements/framework-development.md` | 6.3 *The round's plan* (`:168–169`), 6.2 (a futtató kimenetének idézetei, ha vannak) | a `framework-test` blokk megjegyzései angolul; a kimenet idézetei angolul | `L38-D24` |
| `improvements/improvement-prompts/skills/asdev-merge-and-release/SKILL.md` (`:67`), a többi asdev skill és az `asdev-common.md` 3. | az `improvement-gate.py` kimenetének idézetei | `ZÁR` → az új angol jelzőszó; a többi idézett üzenet | `L38-D24` |
| `improvements/meta-improve-prompts.md` | szkript-tábla; shared-tábla (`input-from-next.md`); „How the workflow is built” `04` sor; 7/* — a gépies garancia elve; 15. pont (`:497` *fourteen* → *fifteen*) | az új script és a közös függvény; a kérdés: „ha egy szabályt egy betű szerint olvasó modell megkerülhet, van-e gépi őre?” | mind |
| `README.md`, `README-HU.md` | *Prerequisites* / *Előfeltételek* (`:38`) | a git, az ágens- és szolgáltató-parancs, a konténer-futtató, az export eszközei — és hogy a telepítő ellenőrzi őket; a gyakorló mód említése nem érintett (mért) | `L38-D23` |
| `docs/{hu,en}/installation.md` | *Előfeltételek* (`:9`), *Telepítés lépései* 2. lépés (`:27`) | az ellenőrzés három szintje, a minimum verziók, mit tesz a telepítő hiánynál | `L38-D23` |
| `docs/{hu,en}/troubleshooting.md` | a telepítő sorai (`:11` környéke) | új sorok: „git is missing / too old”, „the agent CLI was not found” — mit jelent, mit tegyél | `L38-D23` |
| `docs/{hu,en}/concepts.md`, `conventions.md`, `alespec-sdlc.md`, `quick-start.md`, `upgrade.md`, `centralized-ci.md` | gyakorló mód említése | **mért: nem érintett** (a kapcsolót / a telepítést említik, nem a `05` / `07` viselkedését); az `upgrade.md` a kiadás jegyzetében dől el | — |
| `docs/{hu,en}/platform-integration.md` | a telepítő Python-előfeltétele (`:33`) | a többi előfeltétel és az ellenőrzés | `L38-D23` |
| `docs/{hu,en}/skills-and-agents.md` | `/as-implement` sora (`:18`) | bemenet: `implement-input-from-prev.md`; a gyakorló elfogadás belépése | `L38-D5`, `L38-D6` |
| `docs/{hu,en}/skills-and-agents.md` | `/as-manual-test-plan` sora (`:37`, MT1) | a gyakorló elfogadás belépése | `L38-D5` |
| `docs/{hu,en}/skills-and-agents.md` | `/as-cycle-status` sora (`:38`) | a ciklus-ág figyelmeztetése, a csonka mappa, „KAPU ZÖLD” | `L38-D31`, `L38-D32` |
| `docs/{hu,en}/skills-and-agents.md` | a `main-ahead-check.py` bekezdése (`:60`) | a nyitott ciklus-ágak kiírása | `L38-D32` |
| `docs/{hu,en}/troubleshooting.md` | *Szójegyzék*, `IP1` sor (`:141`) | az új átadó fájl (`implement-input-from-prev.md`) | `L38-D6` |
| `ale-spec-directory-structure.md` | `tests/` (`:26`, *„on request E2E”*); `improvements/` (`:25`, *„the eight developer skills”*) | a célzott futás az alap, a teljes mátrix és az `e2e` kézi; kilenc skill, az `asdev-cycle-trial`-lal | `L38-D25`, `L38-D26`, `L38-D28` |
| `improvements/framework-development.md` | a kötelező ellenőrzések táblájának *the framework's tests* sora (`:31`); *The ordering gates* (`:33`); 6.6 *The end-to-end run* (`:195`) | a célzott futás; a `doc-check`, a `can-implement` és a `can-merge` új mérése; az `e2e` nem a tervben, hanem a kör végi kérdésnél dől el | `L38-D25`, `L38-D26`, `L38-D34` |
| `improvements/meta-improve-prompts.md` | *How the workflow is built*, a `cycle-status.md` sora (`:111`) | a `cycle-status` ág-tudata | `L38-D32` |
