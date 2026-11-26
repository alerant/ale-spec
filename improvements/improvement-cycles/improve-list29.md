# `list29` — Validálás csak a fő alkalmazásra; a dokumentáció oldaltáblájának sorrendje

> **Állapot:** `Specifikáció alatt` (2026-11-26) — felvétel a 19-es brainstormból (T1 + T3)
> **Branch:** `improve-list29`
>
> A kör a Felhasználó két kisebb fejlesztési kérését viszi végig (a `improvements/brainstorm/19-tobb-kisebb-fejlesztes.md`
> beszélgetésből, 2026-11-26; a tényeket a felvételkor újramérve). Kiinduló állapot: `main` `5e0c200`.
>
> **T1** — a Felhasználó szavaival: „egy app-ban mindig van maga az app forráskódja és egy rakat teszt app, és segéd
> script, ami a teszelésre, mockolsára szolgál. A validációt kizárólag a fő app-a szabad futtatni !! amikor csak a
> környezet módosul akkor a verzió léptetés sem értelmezhető. Ha nem változik az app, csak a Mock, akkor ne menjen teljes
> teszt kör. A conventions.md-be kellene rögzíteni, hogy milyen modulokat tesztelünk, reviewzunk, scannelünk és ha nincs
> ilyen ami változott, akkor automatikusan kész a validáció.”
>
> **T3** — a Felhasználó szavaival: „A dokumentációban a főoldal alján és a README.md-ben is van egy táblázat. Ebben a
> page-ek sorrendje nem logikus. Ezt kellene átdolgozni. Kezdődjön a Quick starttal, aztán installation, Troubleshooting a
> végére. Updating, uninstalling, troubleshooting utolsó előtt. Közteseket is találjuk ki.”
>
> A beszélgetés harmadik tétele (T2: a `.alespec-docs/*` a `.gitignore`-ba) **nincs a körben**: a `main`-en kész
> (`a69dc38`, `v3.0.0`; a Felhasználó döntése, 2026-11-26 — lásd 2.3).

## 1. A kör hatóköre

**Benne van:**

- **T1 — a tesztelési segédkód.** A `conventions.md` új, opcionális szakasza a tesztelési segédkód (mock, stub, teszt-app,
  segédscript) glob-mintáit sorolja fel; **minden más termék**. Egyetlen döntési pont (`run-tests.py --product-change`)
  mondja ki a ciklus diffjéből, van-e termék-változás. Ha nincs: a validálás (`07`, `validate-quick-flow`, a PR köre)
  egy új kör-típussal, **csak a gyors tesztekkel**, gépi ítélettel zár (review, statikus ellenőrzés, nehéz tesztek, DoD
  nélkül), és a ciklusvég **nem léptet verziót** (`VERSION_STEP=NONE`), nem telepít, nem dev-tesztel. A kitöltést az
  `/as-project-setup` javasolja, a `conventions-check.py values` méri, menet közben a terv `Kapu-konfiguráció` szabálya
  tartja naprakészen. Hiányzó vagy üres szakasz mellett minden a mai módon megy.
- **T3 — a dokumentáció oldaltáblája.** A négy tábla (`README.md`, `README-HU.md`, `docs/en/README.md`,
  `docs/hu/README.md`) új sorrendet és csoportsorokat kap; a `docs-tree-check.py` új szabálya (`DG13`) a négy tábla
  oldal-sorrendjének egyezését méri.

**Nincs benne:**

- a modulonkénti Teszt / Review / Scan oszlop (a brainstorm „A” útja — később ráépíthető, `L29-D1`);
- a review és a statikus lépés útvonal-szűrése termék-ciklusban (a termék-ciklus a mai teljes kör, a segédkód-változással
  együtt — `L29-D3`);
- a `08-doc-sync` viselkedése segédkód-ciklusban (változatlanul fut — `L29-D9`);
- az `as-quick-flow` és az `as-small-change` (egyik sem validál a `07` gépezetével; az `as-small-change` alapból nem léptet —
  `prompts/skills-hu/small-change.md` frontmatter, „PATCH-léptetés, csak kifejezett kérésre”);
- a T2 (`.alespec-docs/*` a `.gitignore`-ba) — kész a `main`-en; a v3.0.0 előtt commitolt, követett mappával nem
  foglalkozunk (a Felhasználó döntése, 2026-11-26);
- az oldalak tartalma és címe, a projektbe telepített `00-START-HERE.md` (T3).

## 2. A mért állapot (2026-11-26, `main` `5e0c200`)

### 2.1 T1 — a validálás és a ciklusvég ma nem különbözteti meg a terméket a segédkódtól

- **A keret „kód”-fogalma:** minden, ami nem `specs/`, nem `docs-generated/`, nem keretfájl és nem gitignore-olt —
  `prompts/scripts/pr-round.py:309-319` (`_code_diff`, a `framework_files.py`-jal). A mock, a teszt-app és a segédscript
  kódváltozásnak számít.
- **A verzióléptetés minden ciklusvégen lép:** `prompts/scripts/version-bump.py:12-16` — a `plan.md` (quick-flow-ban a
  `spec-plan.md`) `Verzió-lépés: major` mezője → `MAJOR`, a `bugfix` tag → `PATCH`, egyébként `MINOR`; a változott
  fájlokat nem nézi, „nincs léptetés” ága nincs. A gépi kimenet: `VERSION_FROM` / `VERSION_NEXT` / `VERSION_STEP` és
  `CHANGED<TAB><út>` sorok (`:55-61`). Hívói: `09` (`prompts/skills-hu/09-merge-deploy-test.md:128-150`, a commit
  `cycle-NN: 09 - verzió <X.Y.Z>`; `--restore`: `:338`), `09b` (`prompts/skills-hu/09b-merge.md:88`, `--restore`: `:213`),
  a CI `CE4/b` (`prompts/ci/ci-run-review-merge.sh:1003-1022` — a `CHANGED` sorokat általánosan gyűjti), a
  `cycle-status.py` (`--dry-run`, `prompts/scripts/cycle-status.py:629-646`).
- **A validálás belépője már ma illeszti a ciklus diffjét `conventions.md`-globokra:** a `validate-gate-check.py --stage
  start` a `## Telepítést érintő változások` `files` mintáira (`prompts/skills-hu/07-validate.md:110`,
  `prompts/scripts/validate-gate-check.py:990` → `rt.cycle_deploy_affected`). A segédfüggvények a `run-tests.py`-ban:
  `cycle_deploy_affected` (`:1347`), `changed_paths_since_main` (`:1360-1381` — a `merge-base` az `origin/main` /
  `main` / `origin/master` / `master` közül az elsővel, a munkafa változásaival), a CLI `--deploy-affected <ciklus>`
  (`:2101`; a `validate-quick-flow` így hívja: `prompts/skills-hu/validate-quick-flow.md:106`). A glob-illesztő:
  `prompts/scripts/doc_parsers.py:1066-1075` (`deploy_affected_by_paths`); a feltétel-tábla olvasója: `:678-700`.
- **A kör-típus két értékű, és PASS csak teljes körből adható:** `prompts/scripts/round-log.py:175-177` (`teljes` /
  `gyors`), `:642-648` (egy zöld gyors kör `folyamatban` marad); a záró kapu teljes kört kér
  (`validate-gate-check.py:590`, `:650`); a RUN1 a teljes körök `results.json`-ját nézi (`:1006-1029`); a `pr-round.py`
  `_green_round` csak zöld teljes kört fogad el (`:205-221`) — ebből dolgozik a `fresh` (a PR nélküli ciklusvég) és a
  `skip` (a PR köre). A `07`-ben nincs „nincs termék-változás” ág (`grep -n -i "nincs kódváltoz|automatikusan|nem
  változott kód" prompts/skills-hu/07-validate.md` üres).
- **A `conventions.md`:** a szakasz-címek a `prompts/lang/status-keys.json` `cv_*` kulcsai (pl. `cv_deploy_conditions`:
  „Telepítést érintő változások”); a `## Projekt struktúra` szabad szöveg (`prompts/lang/hu/00-project-setup.md:46-54`);
  a `### Tesztfájl-helyek` a tesztfájlok globjai, a `test-inventory-check.py` egyetlen bemenete (`:334-345`) — a
  tesztfájlt írja le, nem a segédkódot. A kötött mezők táblája: `doc_parsers.py:1670-1697` (`BOUND_FIELDS`, a
  `/as-project-setup` szakasz-szava a 6. elem). A nem-mag szakasz hiánya ma `undecided`-nek számít, és megállít
  (`docs/hu/conventions.md` „Architektúra” bekezdése: „a hiányzó szakasz eldöntetlen beállítás”).
- **A setup a repó átnézéséből javasol** kérdezés előtt (`prompts/skills-hu/00-project-setup.md:45`), a mag 2. kérdése
  (tech stack) a struktúrát is lefedi (`:61`); a telepítést érintő `files` sorokra már így javasol (`:124`, T14).
- **Menet közben** a terv `Kapu-konfiguráció` sora viszi a `conventions.md` frissítését, ha a ciklus egy kapu által
  olvasott beállítást változtat (`prompts/skills-hu/03a-write-code-plan.md:68`, GC1); a többi fázis az
  `/as-project-setup <szakasz>` parancsát adja (`prompts/lang/hu/conventions-redirect.md`, a szakasz-szavak listája a
  `#parancs` horgonyban).
- **Névütközés:** a „környezet” szó a keretben foglalt — „környezeti hiba” 86 előfordulás a `prompts/skills-hu`,
  `prompts/lang/hu`, `docs/hu` fában; `Környezet` oszlop (`f_environment`); `## Környezeti változók` (`cv_env_vars`). A
  „segédkód” 1 előfordulás, a „support code” 0 (`grep -r -o -i`).
- **Tesztek ma:** T0-esetek a `tests/lib/t0scripts.py`-ban — `version-bump` 2, `pr-round` 17, `validate-gate-check` 5,
  `run-tests` 21, `conventions-check` 6 (köztük `deploy-conditions`), `round-log` 2; a `REQUIRED_SCRIPT_CASES` (`:9406`).

### 2.2 T3 — négy oldaltábla, egyező, nem logikus sorrenddel

- A négy tábla: `README.md:300-321` és `README-HU.md:300-321` (a nyitólap `## Documentation` / `## Dokumentáció`
  szakasza, `README-HU.md:294`), `docs/en/README.md:10-32` és `docs/hu/README.md:10-32` (az oldalindex; a 16. sor a link
  nélküli „*(in the project)* `.alespec-docs/`” sor). Mind a négyben 22 oldal, ugyanabban a sorrendben: SDLC, routes,
  installation, upgrade, troubleshooting, concepts, (`.alespec-docs/`), existing-project, quick-start, centralized-ci,
  full-flow, model-selection, self-healing-loops, lightweight-flow, skills-and-agents, conventions, cycle-artifacts,
  living-docs, quality-gates, plugins, sonar-plugin, platform-integration, process-diagram.
- A `prompts/scripts/docs-tree-check.py` `DG4` (`:17-19`, `:294-319`) a linkek **halmazát** méri (az oldalindex és a
  nyitólap ≡ a mappa oldalai); link nélküli sort nem néz; a sorrendet és a négy tábla egymás közti egyezését semmi nem
  méri. A `DG5`: a nyitólap ≤ 400 sor (`:20`), ma 321. A mai futás zöld (`48 oldal · 24 fájlpár`).
- A `docs-tree-check.py`-nak nincs T0-esete (a `tests/` csak a `tests/lib/static_text.py:34` `NOT_INSTALLED` listájában
  nevezi); a leírásai: `improvements/framework-development.md:27`, `improvements/meta-improve-prompts.md:207`,
  `ale-spec-directory-structure.md:148`.
- A telepített `00-START-HERE.md` nem sorolja fel az oldalakat (`prompts/lang/en/alespec-docs.md:17-35`).

### 2.3 T2 — kész, nincs a körben

- A telepítő a `.alespec-docs/*` sort minden telepítéskor felveszi, ha hiányzik (`prompts/scripts/install-helper.py:2507-2534`,
  `_SECRETS_GITIGNORE` + `setup_secrets`); bekerült `a69dc38` (2026-10-15), kiadva `v3.0.0`. A `jegyzet.md` sora
  (`c8f0eb3`, 2026-10-14) korábbi. Egy már követett régi mappához a telepítő nem nyúl (`:2508`) — a Felhasználó szerint
  ezzel nem foglalkozunk.

## 3. Döntések

- **`L29-D1` — a segédkód egy listában, minden más termék** (a Felhasználó döntései a brainstormban, 2026-11-26: „B”, majd
  a lista iránya „b”). A `conventions.md` új, **opcionális** szakasza: `## Tesztelési segédkód` / `## Test support code`
  (`cv_support_code`), egy `| Glob | Miért |` táblával (pl. `mocks/**`, `test-apps/**`, `scripts/**`). Ami nincs
  felsorolva, termék — egy elfelejtett sor csak felesleges teljes kört okoz, sosem kihagyott validálást (zárt irány,
  `7/i`: a biztonságos irány az alapértelmezés). Modulonkénti Teszt/Review/Scan oszlop nincs.
- **`L29-D2` — a név: „tesztelési segédkód”**, nem „környezet” (2.1 — a „környezeti hiba”, a `Környezet` oszlop és a
  `## Környezeti változók` ütközése). A kör-típus neve „segédkód-kör” / „support-code round”, a termék-változás jele
  „termék-változás” / „product change”. A D1–D4 brainstorm-döntés tartalmát nem érinti.
- **`L29-D3` — egy döntési pont:** a `run-tests.py` új függvénye (`cycle_product_change(cycle, conventions, repo)`) és
  CLI-kapcsolója (`--product-change <ciklus>`, a `--deploy-affected` mintájára), kimenete
  `PRODUCT-CHANGE: yes|no — <ok>`, és `no`-nál a változott segédkód-fájlok listája. A bemenet a `changed_paths_since_main`
  (2.1), **ebből kimarad**: `specs/`, `docs-generated/`, a keretfájlok és a gitignore-olt utak (a `pr-round.py`
  `_code_diff` kizárásai, közös segédfüggvénybe emelve), a `VERSION` és a ciklus `version-bump.json`-jának `changed`
  fájljai (a `09b`/CI a validálás **előtt** léptet — a szinkron-parancs fájlja, pl. `pom.xml`, különben hamis
  termék-változás lenne). `yes`, ha (a) egy megmaradó fájl egyik segédkód-globra sem esik (**vegyes diff = termék-ciklus**),
  vagy (b) egy változott fájl a `## Telepítést érintő változások` `files` mintájára esik (**a telepítés-érintettség felülír**);
  `no`, ha a szakasz kitöltött, a megmaradó diff nem üres, és minden fájl segédkód. **Hiányzó vagy üres szakasz, és
  üres megmaradó diff → `yes`** (a mai viselkedés). Ugyanezt a függvényt hívja a `validate-gate-check.py`, a `pr-round.py`,
  a `version-bump.py` és — a `--product-change` kapcsolón át — a skillek és a CI; senki nem számolja újra.
- **`L29-D4` — segédkód-ciklusban a validálás csak a gyors teszteket futtatja** (a Felhasználó döntése, „b”). Új
  kör-típus: `support` (`round_type_support`: „segédkód-kör” / „support-code round”), a `round-log.py open --type support`.
  A kör lépései: `run-tests.py … --type gyors` → ítélet; nincs statikus lépés, kódreview, nehéz teszt, DoD-, riport-kapu és
  tesztek átnézése — a lépés-tábla ezeket „kihagyva — nincs termék-változás” sorral mondja ki. Zöld gyors tesztnél a kör
  **PASS** (a `round-log.py` a segédkód-kört PASS-képesnek veszi), a státuszok `Kész`; piros tesztnél a szokásos javító hurok
  (`as-implement-fixer`, a közös számlálóval), utána újra segédkód-kör. A belépő (`validate-gate-check.py --stage start`)
  kiírja a `PRODUCT-CHANGE` sort; a `07` és a `validate-quick-flow` ebből dönt; a PR köre (`round-folder: pr-validate`)
  ugyanezt kapja, mert ugyanaz a skill fut.
- **`L29-D5` — a fogadó oldal újramér** (`7/j`): a záró kapu (`validate-gate-check.py`, a lezárás) és a `pr-round.py`
  `_green_round` (`fresh`, `skip`) a segédkód-kört csak akkor fogadja el zöld, lezáró körnek, ha a
  `cycle_product_change` **most** is `no`-t ad; ha közben termék-változás jött, a segédkód-kör nem érvényes (a
  `fresh`/`skip` a validálás parancsát adja, a záró kapu bukik). A RUN1 segédkód-körnél nem kér teljes kört (a
  `vg_run1_no_round` ág helyett kimondott „segédkód-kör” sor).
- **`L29-D6` — a ciklusvég segédkód-ciklusban nem léptet:** a `version-bump.py` a `cycle_product_change`-et kérdezi;
  `no`-nál `VERSION_STEP=NONE`, `VERSION_NEXT` = `VERSION_FROM`, a `VERSION` és a szinkron-parancs nem fut, a nyom
  (`version-bump.json`, `step: NONE`) megíródik — a `--restore` ebből üres műveletet végez, No-VCS-ben a kettős
  futás ellen is őr; a `--dry-run` (és így a `cycle-status.py`) „nincs léptetés — nincs termék-változás”-t mutat. A
  `CHANGED` sor csak a nyom. A `09`: a léptetés commitja csak a nyomot viszi (`cycle-NN: 09 - verzió <X.Y.Z> (nincs
  léptetés)`), a deploy és a dev-teszt **kimarad**, kimondva (a `DEPLOY_LAST_SUCCESS` nem változik), a beolvasztás a
  szokásos megerősítéssel jön. A `09b` és a CI `CE4/b`: ugyanaz a `NONE` ág (a CI egy naplósort ír, a `CHANGED`
  gyűjtése változatlan). A `--small-change` ág nem változik.
- **`L29-D7` — a kitöltés:** az `/as-project-setup` a repó átnézéséből javasol segédkód-globokat (mock, stub, fixture,
  teszt-app, segédscript mappák) a javasolt értékes táblában, egy sorként (`undecided` nem kell: az üres tábla kimondott
  „nincs segédkód” — a mai viselkedés); szakasz-szó: `support-code` (a `conventions-redirect.md` listájába is). A szakasz
  hiánya **nem** állítja meg a fázisokat (nem kerül a „hiányzó nem-mag szakasz = `undecided`” körbe), és a
  `conventions.md` formátum-jelölője nem lép: új, opcionális szakasz, meglévő struktúra jelentése nem változik (`7/d`
  migrációs őre csak jelentés-váltásnál kell). A `conventions-check.py values` méri: üres `Glob` cella, abszolút út,
  `..`-t tartalmazó minta, ismétlődő sor → hiba a sor helyével és a `/as-project-setup support-code` paranccsal.
- **`L29-D8` — menet közben a terv tartja naprakészen:** a `03a` `Kapu-konfiguráció` sorának felsorolása kiegészül a
  segédkód globjaival (új mock-/teszt-app-mappát hozó ciklus → a `conventions.md` sora task-kal, GC1). Más fázis nem írja
  (a `conventions-redirect.md` `#parancs` útja).
- **`L29-D9` — a `08-doc-sync` segédkód-ciklusban változatlan:** a generált dokumentáció (köztük a teszt-leltár) a
  segédkódról is szólhat; a fázis a mai módon fut.
- **`L29-D10` — az oldaltábla új sorrendje** (a Felhasználó döntése, „b”, 2026-11-26), mind a négy táblában, csoportsorokkal
  a táblán belül (`| **Kezdés** | |` alak; az en címkék zárójelben):
  1. **Kezdés** (*Getting started*): Quick start · Installáció · *(a projektben)* `.alespec-docs/` (csak az oldalindexben)
     · Meglévő kódbázis
  2. **Megértés** (*Understanding*): Fogalmak · Az Ale-spec SDLC · Teljes ciklus vs. quick flow
  3. **A folyamat** (*The process*): Teljes alespec flow (00–09) · Egyszerűsített (lightweight) flow · Az önjavító hurkok ·
     Egy ciklus artifact fájljai · Minőségi kapuk, döntési napló és review · `docs-generated/` — élő dokumentáció
  4. **Beállítás és integráció** (*Setup and integration*): `conventions.md` — Projekt konvenciók · Modellek és
     effort-szintek automatikus választása · Pluginok · A Sonar-plugin beállítása · CICD · Ágens-specifikus integráció
  5. **Referencia** (*Reference*): Skillek, agentek és a frontmatter séma · A részletes folyamatábra
  6. **Üzemeltetés** (*Operations*): Frissítés, eltávolítás, hibaelhárítás · Hibaelhárítás (utolsó)
- **`L29-D11` — `DG13`, az oldaltáblák sorrend-egyezése:** a `docs-tree-check.py` mind a négy táblából kiolvassa a linkelt
  oldalak **sorozatát** (az oldalindexben a `DG4` linkjei; a nyitólapon az a tábla, amelynek link-halmaza a `DG4` halmaza —
  nyelvfüggetlenül, szerkezetből, `7/m`), és bukik, ha az oldalindex ≢ a saját nyelvű nyitólap, vagy az en ≢ a hu. A link
  nélküli sorok (csoportsor, `.alespec-docs/`) nem számítanak. Új T0-eset a `docs-tree-check`-re (eldobható fa,
  `--root`-tal).

## 4. Kérdések

| # | kérdés | állapot | válasz és hová került |
|---|---|---|---|
| Q1 | Milyen alakban rögzítse a `conventions.md` a fő app hatókörét? | lezárva (2026-11-26, brainstorm) | egy lista („B”) → `L29-D1` |
| Q2 | Mit futtasson a validálás, ha csak a segédkód változott? | lezárva (2026-11-26, brainstorm) | csak a gyors teszteket („b”) → `L29-D4` |
| Q3 | A ciklusvég és a kitöltés alapértelmezései (5 pont) | lezárva (2026-11-26, brainstorm) | 1–4 elfogadva → `L29-D3`, `L29-D6`; az 5. → Q4 |
| Q4 | Melyik irányba írjuk a listát (termék vagy segédkód)? | lezárva (2026-11-26, brainstorm) | a segédkód globjai, minden más termék („b”) → `L29-D1`, `L29-D7`, `L29-D8` |
| Q5 | A már követett `.alespec-docs/` kezelése | lezárva (2026-11-26, brainstorm) | nem foglalkozunk vele („a”) → 1., 2.3 |
| Q6 | Az oldaltábla sorrendje és alakja | lezárva (2026-11-26, brainstorm) | a javasolt sorrend csoportsorokkal + sorrend-kapu („b”) → `L29-D10`, `L29-D11` |

Nyitott kérdés nincs.

## 5. Végrehajtási csomagok

- **P1 — a döntési pont** (`L29-D3`). `prompts/scripts/doc_parsers.py`: a `## Tesztelési segédkód` táblájának olvasója
  (`support_code_globs(conventions_text)` — a `_conditions_rows` mintájára, szerkezetből), a glob-illesztés a meglévő
  `_glob_regex`-szel. `prompts/scripts/run-tests.py`: `cycle_product_change(cycle, conventions_path, repo)` és a
  `--product-change <ciklus>` kapcsoló (kimenet, kilépő kód 0; hibás `conventions.md` → `exit 2`); a kizárások
  (`specs/`, `docs-generated/`, keretfájlok, gitignore-olt utak) a `pr-round.py` `_code_diff`-jével közös
  segédfüggvényből, a `VERSION` és a `version-bump.json` `changed` fájljai. Az új UI-szövegek a nyelvi táblában (hu/en).
  T0: `run-tests/product-change-none` (nincs szakasz → `yes`), `-support-only` (`no` + a fájllista), `-mixed` (`yes`),
  `-deploy-override` (segédkód-fájl a `files` mintán → `yes`), `-version-bump-excluded` (csak `VERSION` + szinkronfájl
  + segédkód → `no`). Commit: `feat: improve-list29 P1 — a termék-változás egy döntési pontja (run-tests --product-change)`.
- **P2 — a `conventions.md` szakasza és a kitöltése** (`L29-D1`, `L29-D2`, `L29-D7`, `L29-D8`).
  `prompts/lang/status-keys.json` (`cv_support_code`, hu/en); `prompts/lang/{hu,en}/00-project-setup.md` (a sablon új
  szakasza a `## Telepítést érintő változások` után, dőlt magyarázattal: mi számít segédkódnak, a zárt irány, az üres
  tábla jelentése); `prompts/skills-{hu,en}/00-project-setup.md` (a javasolt értékes tábla sora a repó-átnézés
  javaslatával; a szakasz-szó `support-code`); `prompts/scripts/conventions-check.py` + `doc_parsers.py` (`values`: a
  `L29-D7` hibái); `prompts/lang/{hu,en}/conventions-redirect.md` (`#parancs`: a `support-code` szó);
  `prompts/skills-{hu,en}/03a-write-code-plan.md:68` (`Kapu-konfiguráció`: a segédkód globjai). T0:
  `conventions-check/support-code` (jó tábla, üres cella, abszolút út, `..`, ismétlés; hiányzó szakasz → nincs hiba).
  Commit: `feat: improve-list29 P2 — a tesztelési segédkód szakasza a conventions.md-ben`.
- **P3 — a validálás segédkód-köre** (`L29-D4`, `L29-D5`). `prompts/lang/status-keys.json` (`round_type_support`);
  `prompts/scripts/round-log.py` (`open --type support`, PASS-képes; a riport összegzése a segédkód-köröket külön számolja);
  `prompts/scripts/validate-gate-check.py` (`--stage start`: a `PRODUCT-CHANGE` sor; a záró kapu: segédkód-kör mellett
  újramér, DoD/RUN1/riport-kapu helyett a kimondott sor); `prompts/scripts/pr-round.py` (`_green_round`: a segédkód-kör
  újraméréssel); `prompts/skills-{hu,en}/07-validate.md` (a belépő 3. lépése után az elágazás; a segédkód-kör lépései; a
  javító hurok változatlan), `prompts/lang/{hu,en}/07-validate.md` (a riport-sablon bevezetője: a harmadik kör-típus),
  `prompts/skills-{hu,en}/validate-quick-flow.md` (ugyanez a belépőn). T0: `round-log/support-round-pass`,
  `validate-gate-check/support-round-pass`, `validate-gate-check/support-round-product-since` (a kör után
  termék-változás → bukik), `pr-round/fresh-support-round`, `pr-round/skip-support-round`; ha a `t0chain` `G1`–`G3`
  invariánsai a kör-típust olvassák, egy `SCENARIOS`-eset a segédkód-körrel. Commit:
  `feat: improve-list29 P3 — segédkód-ciklusban a validálás csak a gyors teszteket futtatja`.
- **P4 — a ciklusvég léptetés nélkül** (`L29-D6`). `prompts/scripts/version-bump.py` (`NONE` ág, nyom, `--restore`,
  `--dry-run`, No-VCS); `prompts/scripts/cycle-status.py` (a `NONE` kiírása); `prompts/skills-{hu,en}/09-merge-deploy-test.md`
  (a 2. szakasz `NONE` ága: a commit, a deploy és a dev-teszt kimaradása kimondva); `prompts/skills-{hu,en}/09b-merge.md`
  (a `NONE` ág); `prompts/ci/ci-run-review-merge.sh` (`CE4/b`: a `NONE` naplósora, `ui_text` kulccsal); a
  `prompts/lang/{hu,en}/00-project-setup.md` `## Verziózás` dőlt magyarázata (a segédkód-ciklus nem léptet). T0:
  `version-bump/no-product-change` (`VERSION` érintetlen, `VERSION_STEP=NONE`, a nyom `step: NONE`, a `--restore` üres,
  a `--dry-run` kiírása), `cycle-status/no-bump`. Commit: `feat: improve-list29 P4 — segédkód-ciklusban nincs verzióléptetés,
  deploy és dev-teszt`.
- **P5 — a T1 dokumentációja** (`L29-D1`–`L29-D9`): a 9. szakasz T1-sorai, mindkét nyelven; a meta-prompt script-táblája
  (`run-tests.py`, `version-bump.py`, `round-log.py`, `validate-gate-check.py`, `pr-round.py`, `conventions-check.py`) és
  „A promptok aktuális állapota” `list29`-bekezdése. Commit: `docs: improve-list29 P5 — a tesztelési segédkód a dokumentációban`.
- **P6 — T3: az oldaltábla és a `DG13`** (`L29-D10`, `L29-D11`). A négy tábla átrendezése csoportsorokkal;
  `prompts/scripts/docs-tree-check.py` (`DG13` + a docstring `DG1`–`DG13`); a T0-eset `docs-tree-check/index-order`
  (egyező fa → zöld; az oldalindex ≢ nyitólap → `DG13`; en ≢ hu → `DG13`; csoportsor nem számít) a
  `tests/lib/t0scripts.py`-ban; a `framework-development.md:27`, a meta-prompt `:207` és az
  `ale-spec-directory-structure.md:148` `DG13`-mal. Commit: `feat: improve-list29 P6 — a dokumentáció oldaltáblájának új
  sorrendje és a DG13`.
- **P7 — zárás.** A referencia-jegyzék elfogadása (`--type auto --level 0 --accept`; a Napló megnevezi, mi magyarázza az
  eltérést); a quick-flow mérete (`wc -l`, ≤ 445, mindkét nyelven — a kör nem nyúl hozzá, mérve); a `run-framework-test.py
  --auto --plan` zöld futása, az azonosítója a Naplóba; a régi fogalmak söprése (E8). Státusz `Végrehajtás kész`.

## 6. Elfogadási próbák

- **E1 — a döntési pont** (P1): a `run-framework-test.py --type auto --level 0` `T0/scripts/run-tests/product-change-*`
  esetei zöldek; egy kézi próba a scratchpadben: egy git-tároló `conventions.md`-vel (`| mocks/** | … |`), egy csak
  `mocks/a.py`-t módosító ág → `PRODUCT-CHANGE: no`; egy `src/` fájl hozzáadása → `yes`.
- **E2 — a szakasz** (P2): a telepített `conventions.md`-sablonban (hu és en) a `## Tesztelési segédkód` / `## Test
  support code` szakasz áll; a `conventions-check.py values` a hibás sorra bukik, a hiányzó szakaszra nem; `grep -n
  "support-code" prompts/lang/{hu,en}/conventions-redirect.md` találat; a `03a` `Kapu-konfiguráció` sora nevezi a segédkódot.
- **E3 — a segédkód-kör** (P3): a T0 `round-log/support-round-pass`, `validate-gate-check/support-round-*`,
  `pr-round/*-support-round` zöld; a `07` és a `validate-quick-flow` telepített szövegében az elágazás a `--product-change`
  kimenetére hivatkozik (`grep`), és a segédkód-kör lépés-táblájában a kihagyott lépések kimondva állnak.
- **E4 — nincs léptetés** (P4): a T0 `version-bump/no-product-change` és `cycle-status/no-bump` zöld; a `09` és a `09b`
  telepített szövegében a `NONE` ág áll; a CI `CE4/b` `NONE`-nál nem bukik (a `bash -n` és a T1 CI-esetei zöldek).
- **E5 — a mai viselkedés megmarad**: szakasz nélküli `conventions.md`-vel a meglévő T0-esetek (`run-tests`, `pr-round`,
  `validate-gate-check`, `version-bump`, `t0chain`) változatlanul zöldek.
- **E6 — a sorrend** (P6): a négy táblában az oldalak sorozata a `L29-D10` szerinti (`python3 prompts/scripts/docs-tree-check.py`
  zöld), a hat csoportsor mindkét nyelven áll; egy kézi csere (két sor felcserélése az egyik táblában) → `DG13` bukás;
  a T0 `docs-tree-check/index-order` zöld; a nyitólapok ≤ 400 sor.
- **E7 — a kapuk**: `lang-parity-check.py` (default + `--strict`), `docs-tree-check.py`, `product-text-check.py --check`,
  `improvement-status.py --check` zöld.
- **E8 — söprés**: `grep -r -n -i "PASS csak teljes körből\|PASS only from a full round" docs prompts README*.md` — minden
  találat kimondja a segédkód-kör kivételét, vagy nem a validálás PASS-áról szól; a „minden ciklusvég léptet” típusú
  állítás (`grep -n -i "normál ciklus → .MINOR" docs prompts`) mellett a segédkód-ciklus kivétele áll.

### 6.1 Tesztelés

A kör **`type: auto`**-val zár: a változás scriptekben (`run-tests.py`, `doc_parsers.py`, `round-log.py`,
`validate-gate-check.py`, `pr-round.py`, `version-bump.py`, `cycle-status.py`, `conventions-check.py`,
`docs-tree-check.py`), a CI-scriptben, skill-szövegekben és a doksiban van; minden új script-ágnak T0-esete van
(P1–P4, P6), a telepített fát a T0 referencia-jegyzéke méri (P7 `--accept`), a CI-scriptet a T1. A végigfutás
(`e2e`) a Felhasználó kérése nélkül nem fut; a termék-ciklus útja változatlan (`E5`), az új ágat a T0-esetek fedik.
Felmentett `skip` nincs.

```framework-test
type: auto
skip_exemptions: []
```

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list29.md` kimenete
(2026-11-26):

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list29.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 836; becsült idő: 5.1 perc
```

A becslés a mai esetszámra szól; a P1–P4 és a P6 új T0-esetei (kb. 15) ezt néhány másodperccel növelik.

## 7. Napló

- 2026-11-26: felvétel a `improvements/brainstorm/19-tobb-kisebb-fejlesztes.md` alapján (T1 + T3; a T2 kész a `main`-en);
  a tények újramérve a `main` `5e0c200`-on; a „környezet” név helyett „tesztelési segédkód” (`L29-D2`, mérés: 2.1). A `--auto --dry-run`: T0 + T1 + T1′, 836 eset, ~5,1 perc.

## 8. Végrehajtási utasítás

1. A végrehajtás csak a validálás (`/asdev-validate-improvement improve-list29`) és a Felhasználó jele után indul
   (`improvement-gate.py can-implement`).
2. Sorrend: **P1 → P2 → P3 → P4 → P5 → P6 → P7** (a P3 és a P4 a P1 függvényét hívja; a P5 a P1–P4 kész szövegét írja
   le; a P6 független, de a P5 utáni doksi-állapoton rendez).
3. Csomagonként egy commit (az 5. szakasz tárgyával), előtte a kötelező ellenőrzések (`framework-development.md` 1.:
   `lang-parity-check.py` default + `--strict`, `docs-tree-check.py`, `product-text-check.py --check`,
   `improvement-status.py --check`) és a csomag T0-esetei (`python3 tests/run-framework-test.py --type auto --level 0`).
   Minden változás mindkét prompt-nyelvi fán (`-hu` és `-en`), a doksi mindkét nyelven.
4. Az első végrehajtási commitban a fejléc `Végrehajtás alatt`, a záróban `Végrehajtás kész`, mindkettőben az
   állapot-tábla újragenerálva.
5. **Megállás:** ha a `cycle_product_change` egy meglévő T0-esetet (`E5`) pirosra fordít; ha a `round-log.py` /
   `validate-gate-check.py` kör-típus-kezelése egy meglévő riportot másként olvasna (migrációs kérdés — a Felhasználóé);
   ha a keret-teszt piros, és a hiba a kör hatókörén kívül van.

## 9. Dokumentáció

A megváltozó fogalmak (`grep -l -i -E` a 2026-11-26-i `main`-en): „verzió-léptetés / version-bump / version bump”,
„teljes kör / gyors kör / full round / quick round”, „Telepítést érintő változások”, „kódváltozás / code change”,
„docs-tree-check”, az oldaltábla.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/conventions.md` | „Telepítést érintő változások” (`:221`) után új szakasz | a `## Tesztelési segédkód`: mi számít segédkódnak, a zárt irány, a termék-változás döntése (a kizárások, a vegyes diff, a telepítés felülírása), az üres / hiányzó szakasz, a kitöltés és a `support-code` szó, menet közben a terv | `L29-D1`–`L29-D3`, `L29-D7`, `L29-D8` |
| `docs/{hu,en}/conventions.md` | a nem-mag szakaszok hiánya (az „Architektúra” bekezdés) | kimondva: a segédkód-szakasz hiánya nem `undecided`, nem állít meg | `L29-D7` |
| `docs/{hu,en}/self-healing-loops.md` | „Az 07-validate önjavító hurok (részletes)” (`:103`) és a közös konvenciók (`:263`) | a harmadik kör-típus (segédkód-kör): mikor, mit futtat, PASS-képes, a javító hurok ugyanaz | `L29-D4`, `L29-D5` |
| `docs/{hu,en}/self-healing-loops.md` | „A ciklusvég dev-teszt hurka” (`:247`) | segédkód-ciklusban nincs deploy és dev-teszt | `L29-D6` |
| `docs/{hu,en}/quality-gates.md` | „Validációs riport” (`:60`) | a riport harmadik kör-típusa és a kihagyott lépések sorai | `L29-D4` |
| `docs/{hu,en}/full-flow.md` | „Tesztelési pontok” (`:130`), a magas szintű összefoglalás (`:99`, `:111`) | a `07` belépője és a `09` léptetése segédkód-ciklusban | `L29-D4`, `L29-D6` |
| `docs/{hu,en}/alespec-sdlc.md` | „Melyik számjegy mozog” (`:41`), „Hol van kódreview és hol vannak tesztek” (`:258`) | segédkód-ciklus: nincs léptetés; a validálás csak gyors teszt | `L29-D4`, `L29-D6` |
| `docs/{hu,en}/cycle-artifacts.md` | a fájl-tábla `version-bump.json` sora (`:43`) | `step: NONE` | `L29-D6` |
| `docs/{hu,en}/centralized-ci.md` | „A PR köre — a validálás” (`:81`), a `CE4/b` sorai (`:186`, `:218`), „Futtatási példák” (`:1060`) | a PR köre segédkód-ciklusban; a `CE4/b` `NONE` ága | `L29-D4`, `L29-D6` |
| `docs/{hu,en}/skills-and-agents.md` | a skill-index `as-validate`, `as-validate-quick-flow`, `as-merge-deploy-test`, `as-merge` sora (`:11`–`:26`) | a segédkód-kör és a `NONE` léptetés egy-egy félmondata | `L29-D4`, `L29-D6` |
| `docs/{hu,en}/lightweight-flow.md` | „A kötelező validálás, a bemenetek és az írási határ” (`:139`) | a `validate-quick-flow` segédkód-köre | `L29-D4` |
| `docs/{hu,en}/troubleshooting.md` | a tünet-tábla | „a validálás csak gyors tesztet futtatott” / „nem lépett a verzió” → a `--product-change` kimenete és a `## Tesztelési segédkód` | `L29-D3` |
| `docs/{hu,en}/README.md` | az oldalindex (`:8`–`:32`) | új sorrend, hat csoportsor | `L29-D10` |
| `README.md`, `README-HU.md` | `## Documentation` / `## Dokumentáció` (`:294`–`:321`) | új sorrend, hat csoportsor (a `.alespec-docs/` sor nélkül) | `L29-D10` |
| `README.md`, `README-HU.md` | a többi szakasz (a verzió-léptetés 1-1 említése, a „teljes kör” 1-1) | **mérve, nem érintett**: a ciklusvég általános leírása; a segédkód-ciklus a részletes oldalakon áll | — |
| `ale-spec-directory-structure.md` | a `version-bump.json` sora (`:435`), a `docs-tree-check.py` sora (`:148`), a `README.md`/`docs/` sorai (`:22`, `:31`) | `step: NONE`; `DG13`; az oldaltábla csoportjai | `L29-D6`, `L29-D10`, `L29-D11` |
| `improvements/framework-development.md` | 1. „Kötelező ellenőrzések”, a `docs-tree-check.py` sora (`:27`) | a `DG13` (a négy oldaltábla sorrendje) | `L29-D11` |
| `improvements/framework-development.md` | a többi szakasz | **mérve, nem érintett**: a T1 a termék viselkedése, a kör menetét nem változtatja | — |
| `improvements/meta-improve-prompts.md` | a script-tábla (`:144`–`:208`): `run-tests.py`, `version-bump.py`, `round-log.py`, `validate-gate-check.py`, `pr-round.py`, `conventions-check.py`, `docs-tree-check.py` (`:207`) | az új kapcsoló, a `NONE` ág, a harmadik kör-típus, a `values` szabálya, a `DG13` | `L29-D3`–`L29-D7`, `L29-D11` |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” (`:414`) | a `list29` bekezdése | mind |
| `docs/{hu,en}/process-diagram.md` | a `07` ábrája (`:131`–`:153`) | egy új él a belépőtől: „nincs termék-változás → segédkód-kör (gyors tesztek) → PASS / javító hurok”; a `09` ága (`:173`): segédkód-ciklusban nincs deploy és dev-teszt | `L29-D4`, `L29-D6` |
| `docs/{hu,en}/` többi oldala (`installation`, `upgrade`, `concepts`, `existing-project`, `quick-start`, `model-selection`, `plugins`, `sonar-plugin`, `platform-integration`, `routes`, `living-docs`) | — | **mérve, nem érintett**: a T1 fogalmai nem, vagy csak általános „teljes kör” említéssel szerepelnek (`installation` 1, `living-docs` 1), amelyet a kör nem változtat; a T3 csak az oldalindexet rendezi | — |
