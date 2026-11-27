# `list29` — Validálás csak a fő alkalmazásra; a dokumentáció oldaltáblájának sorrendje

> **Állapot:** `Master merge kész` (2026-11-27) — beolvasztva a main-be; segédkód-ciklus és az oldaltábla új sorrendje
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

- **A keret „kód”-fogalma:** minden, ami nem `specs/`, nem `docs-generated/`, nem keretfájl és nem `.gitignore` fájl —
  `prompts/scripts/pr-round.py:309-319` (`_code_diff`; a `GITIGNORE_RE` a `.gitignore` fájlokat zárja ki,
  `framework_files.py:65`). A validált kód ujjlenyomata és a `phase-commit.py:630` bővebb közös kizárót használ:
  `framework_files.code_excluded(path, frame)` (`:154-158` — `specs/`, `docs-generated/`, `test-runs/`, `README*`,
  `.gitignore`, keretfájlok; `:231`, `:298`); a nem követett kódfájlokat az `untracked_code()` (`:325`) adja. A mock, a teszt-app és a segédscript
  kódváltozásnak számít.
- **A verzióléptetés minden ciklusvégen lép:** `prompts/scripts/version-bump.py:12-16` — a `plan.md` (quick-flow-ban a
  `spec-plan.md`) `Verzió-lépés: major` mezője → `MAJOR`, a `bugfix` tag → `PATCH`, egyébként `MINOR`; a változott
  fájlokat nem nézi, „nincs léptetés” ága nincs. A gépi kimenet: `VERSION_FROM` / `VERSION_NEXT` / `VERSION_STEP` és
  `CHANGED<TAB><út>` sorok (`:55-61`). Hívói: `09` (`prompts/skills-hu/09-merge-deploy-test.md:128-150`, a commit
  `cycle-NN: 09 - verzió <X.Y.Z>`; `--restore`: `:338`), `09b` (`prompts/skills-hu/09b-merge.md:88`, `--restore`: `:213`),
  a CI `CE4/b` (`prompts/ci/ci-run-review-merge.sh:1003-1022` — a `CHANGED` sorokat általánosan gyűjti), a
  `cycle-status.py` (`--dry-run`, `prompts/scripts/cycle-status.py:629-646`).
- **A validálás belépője már ma illeszti a ciklus diffjét `conventions.md`-globokra:** a `validate-gate-check.py --stage
  start` a `## Telepítést érintő változások` `files` mintáira (`prompts/skills-hu/07-validate.md:111`,
  `prompts/scripts/validate-gate-check.py:1384-1410` — `check_deploy_drift`, a `rt.changed_paths_since_main` és a
  `deploy_affected_by_paths` hívásával, `:1406`). A segédfüggvények a `run-tests.py`-ban: `cycle_deploy_affected`
  (`:1347` — teljes flow-ban a terv `Telepítést érint` mezője dönt, quick-flow-ban a diff: `quick_flow_deploy_affected`,
  `:1384`), `changed_paths_since_main` (`:1360-1381` — a `merge-base` a **beégetett** `origin/main` / `main` /
  `origin/master` / `master` közül az elsővel (`:1364`), a munkafa változásaival), a CLI `--deploy-affected <ciklus>`
  (`:2101`; a `validate-quick-flow` így hívja: `prompts/skills-hu/validate-quick-flow.md:106`). A glob-illesztő:
  `prompts/scripts/doc_parsers.py:1066-1075` (`deploy_affected_by_paths`); a feltétel-tábla olvasója: `:678-700`.
- **A kör-típus két értékű, és PASS csak teljes körből adható:** a kör-típus olvasója a `prompts/scripts/round_report.py`
  (`:78-120`: `full_words` / `light_words`, a `rounds()` csak `full` / `light` típust ad; importálja a `round-log`, a
  `validate-gate-check`, a `pr-round`, a `cycle-status`, a `phase-close` és a `contract-guard`);
  `prompts/scripts/round-log.py:175-177` (`teljes` / `gyors`), `:642-648` (egy zöld gyors kör `folyamatban` marad); a
  `failure-counter.py:183` (`ROUND_TYPES`), `:356-366` (zöld nem-teljes kör → `fcn_green_quick`); a
  `validate-gate-check.py:722-726` (az utolsó PASS futás `round_type`-ja nem teljes → `vg_last_pass_type`); a
  `phase-close.py:573-581` (`validated()`: csak `full` + `pass`); a `cycle-status.py:737-753` (teljes / gyors bontás); a
  `pr-round.py:292` (`green_round_without_fingerprint`). A szabályt a megosztott blokkok mondják ki:
  `prompts/shared-hu/validate-round.md:32-60` (a „Kör-típusok” tábla; `:54`: „PASS kizárólag teljes körből adható”),
  `validate-loop.md:13`, `:175`, `validate-steps.md:9`, `:72`, `:160`, `:184`, és a `07-validate.md:311`, `:392`. A záró kapu teljes kört kér
  (`validate-gate-check.py:590`, `:650`); a RUN1 a teljes körök `results.json`-ját nézi (`:1006-1029`); a `pr-round.py`
  `_green_round` csak zöld teljes kört fogad el (`:205-221`) — ebből dolgozik a `fresh` (a PR nélküli ciklusvég) és a
  `skip` (a PR köre). A `07`-ben nincs „nincs termék-változás” ág (`grep -n -i -E "nincs kódváltoz|automatikusan|nem
  változott kód" prompts/skills-hu/07-validate.md` üres).
- **A `conventions.md`:** a szakasz-címek a `prompts/lang/status-keys.json` `cv_*` kulcsai (pl. `cv_deploy_conditions`:
  „Telepítést érintő változások”); a `## Projekt struktúra` szabad szöveg (`prompts/lang/hu/00-project-setup.md:46-54`);
  a `### Tesztfájl-helyek` a tesztfájlok globjai, a `test-inventory-check.py` egyetlen bemenete (`:334-345`) — a
  tesztfájlt írja le, nem a segédkódot. A kötött mezők táblája: `doc_parsers.py:1670-1697` (`BOUND_FIELDS`, a
  `/as-project-setup` szakasz-szava a 6. elem). A nem-mag szakasz hiánya ma `undecided`-nek számít, és megállít
  (`docs/hu/conventions.md:16`, az „Architektúra” sor: „a hiányzó szakasz el nem döntött beállítás”; a nem-mag szakaszok
  felsorolása ugyanott; az `undecided` szabálya: `:32`). A szakasz-szavak listái: `prompts/lang/{hu,en}/conventions-redirect.md`
  (`#parancs`), `prompts/skills-{hu,en}/help.md:42`, `docs/{hu,en}/conventions.md:34`, `docs/{hu,en}/skills-and-agents.md:11`;
  a magyar szakasz-szó a szakasz magyar címéből képződik (`prompts/skills-hu/00-project-setup.md:170`).
- **A setup a repó átnézéséből javasol** kérdezés előtt (`prompts/skills-hu/00-project-setup.md:45`), a mag 2. kérdése
  (tech stack) a struktúrát is lefedi (`:61`); a telepítést érintő `files` sorokra már így javasol (`:124`, T14).
- **Menet közben** a GC1 kanonikus helye a `prompts/shared-{hu,en}/conventions-change.md` „Amit kapu olvas a
  `conventions.md`-ből” táblája (`:8-17`; a 4. feltétel: `:23`, hu és en — „a 07 TELJES köre a frissített `conventions.md`-vel
  validál”), ugyanez a felsorolás a `shared-{hu,en}/quality-check-plan-code.md:53`-on és a `quality-check-tasks.md:75`-ön;
  a `conventions-change.md`-t a quick-flow is beemeli (`prompts/skills-hu/quick-flow.md:86`). A terv `Kapu-konfiguráció` sora viszi a `conventions.md` frissítését, ha a ciklus egy kapu által
  olvasott beállítást változtat (`prompts/skills-hu/03a-write-code-plan.md:68`, GC1); a többi fázis az
  `/as-project-setup <szakasz>` parancsát adja (`prompts/lang/hu/conventions-redirect.md`, a szakasz-szavak listája a
  `#parancs` horgonyban).
- **Névütközés:** a „környezet” szó a keretben foglalt — a „környezeti hiba” (ragozott alakjaival) 86 előfordulás
  (`grep -r -o -i "környezeti hib"`) a `prompts/skills-hu`, `prompts/lang/hu`, `docs/hu` fában; `Környezet` oszlop (`f_environment`); `## Környezeti változók` (`cv_env_vars`). A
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
  `## Környezeti változók` ütközése). A kör-típus neve „segédkód-kör” / „support-code round”, a ciklusé — ha csak
  segédkód változott — „segédkód-ciklus” / „support-code cycle”, a jel „termék-változás” / „product change”. Rövidebb alak
  („segédkör”, „segédciklus”) a termékben nem áll. A D1–D4 brainstorm-döntés tartalmát nem érinti.
- **`L29-D3` — egy döntési pont:** a `run-tests.py` új függvénye (`cycle_product_change(cycle, conventions_path,
  repo=".", base=None)` — `base=None` → a `conventions.md` fő ága, `origin/<név>`, majd `<név>`, majd a beégetett lista) és
  CLI-kapcsolója (`--product-change <ciklus>`, a `--deploy-affected` mintájára), kimenete
  `PRODUCT-CHANGE: yes|no — <ok>`, és `no`-nál a változott segédkód-fájlok listája. A bemenet a `changed_paths_since_main`
  (2.1) **és a nem követett, nem gitignore-olt fájlok** (`git ls-files --others --exclude-standard` — a validált kód ezeket
  is tartalmazza, `framework_files.untracked_code()`), a `changed_paths_since_main` új `base=None` paramétert kap (a
  `cycle_product_change` `base`-e, lásd fent); a két meglévő hívója (`check_deploy_drift`, `validate-gate-check.py:1406`, és
  `quick_flow_deploy_affected`, `run-tests.py:1394`) változatlanul a beégetett listával mér (`E5`). **Ebből kimarad**, amit a meglévő
  `framework_files.code_excluded(p, FrameworkFiles(".", revs=(<base>, "HEAD")))` kizár — ugyanaz a készlet, mint a
  validált kód ujjlenyomatáé (`specs/`, `docs-generated/`, `test-runs/`, `README*`, `.gitignore`, keretfájlok; így a
  `08` által frissített komponens-README sem fordítja `yes`-re a `09` újramérését, `L29-D9`); a `_code_diff` nem
  változik (`E5`), és a **tisztán léptetett** fájlok: egy út csak akkor marad ki, ha a ciklus
  `version-bump.json`-jának `changed` listájában áll, **és** a ciklus a léptetés előtt nem változtatta (a fő ághoz mért
  diffje a nyom `head` commitjáig üres — a `head` mező ma is megvan, `version-bump.py:427`). A `09b`/CI a validálás
  **előtt** léptet, ezért kizárás nélkül minden PR-es ciklus termék-változás lenne; a ciklus saját `pom.xml`-változása
  viszont termék marad, és teljes kört kap (a Felhasználó döntése, `Q7`). **A `conventions.md`** keretfájlként kimarad
  (`framework_files.py:16`), **de** ha a fő ági és a mostani `conventions.md` a `## Tesztelési segédkód` szakaszon kívül
  bármely szakaszban eltér (szakaszonkénti összevetés a `doc_parsers` szakasz-olvasójával), az termék-változás → `yes`:
  így a GC1 4. feltétele (`shared/conventions-change.md:23` — a `07` teljes köre a frissített `conventions.md`-vel)
  érvényes marad, a segédkód-sor felvétele viszont nem okoz teljes kört és léptetést (a Felhasználó döntése, `Q8`). `yes`, ha (a) egy megmaradó fájl egyik segédkód-globra sem esik (**vegyes diff = termék-ciklus**),
  vagy (b) egy változott fájl a `## Telepítést érintő változások` `files` mintájára esik (**a telepítés-érintettség felülír**);
  `no`, ha a szakasz kitöltött, a megmaradó diff nem üres, és minden fájl segédkód. **Hiányzó vagy üres szakasz, és
  üres megmaradó diff → `yes`** (a mai viselkedés). Ugyanezt a függvényt hívja a `validate-gate-check.py` (a belépő
  `PRODUCT-CHANGE` / `QUICK-CATEGORY` sora, a záró kapu), a `pr-round.py` és a `version-bump.py`. A skillek a belépő
  sorából, a `09` / `09b` / CI a `VERSION_STEP=NONE`-ból dönt; a `--product-change` kapcsoló a kézi diagnózisé — senki
  nem számolja újra.
- **`L29-D4` — segédkód-ciklusban a validálás csak a gyors teszteket futtatja** (a Felhasználó döntése, „b”). Új
  kör-típus: `support` (`round_type_support`: „segédkód-kör” / „support-code round”), a `round-log.py open --type support`.
  A kör lépései: `run-tests.py … --type gyors` → ítélet; nincs statikus lépés, kódreview, nehéz teszt, DoD-, riport-kapu és
  tesztek átnézése — a lépés-tábla ezeket „kihagyva — nincs termék-változás” sorral mondja ki. **Ha nincs futtatható gyors kategória**, a segédkód-kör nem
  indul. Ezt a belépő (`validate-gate-check.py --stage start`) mondja ki a `PRODUCT-CHANGE` mellett egy második sorban
  (`QUICK-CATEGORY: yes|no — <ok>`): a `07`-ben a terv futtatási táblájában van-e `validate` fázisú (`rt.row_phases`,
  `validate-gate-check.py:966-968`) `gyors` sor (a `07` gyors lépése `--type gyors --phase validate`-tel fut,
  `shared-hu/validate-steps.md:17-20`); a quick-flow-ban a
  `Validálási kategóriák` mező (`quick-flow.md:152`) kategóriái közt van-e a `conventions.md` táblájában `gyors` típusú;
  `nincs`, üres metszet vagy hiányzó gépi tábla → `no`. A skillek ebből a sorból döntenek, **nem** a `run-tests.py`
  kilépő kódjából (a `07`-ben az `exit 2` a „nincs gépi tábla” esetét is jelenti — `shared-hu/validate-steps.md:40`; a
  `validate-quick-flow` `--only`-val fut, ott a `--type` nem szűr — `validate-quick-flow.md:208`). `no`-nál a mai teljes kör fut, és a lépés-tábla első sora kimondja, hogy a ciklus segédkód-ciklus lenne, de gyors teszt
  nincs (a biztonságos irány, `7/i`; a Felhasználó döntése, `Q9`). Zöld gyors tesztnél a kör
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
  (`version-bump.json`, `step: NONE`) megíródik — a `--restore` ebből üres műveletet végez. No-VCS-ben nincs diff, a
  döntés mindig `yes`: a segédkód-szakasz ott hatástalan (a doksiban kimondva); a `--dry-run` (és így a `cycle-status.py`) „nincs léptetés — nincs termék-változás”-t mutat. A
  `CHANGED` sor csak a nyom. A `09`: a léptetés commitja csak a nyomot viszi (`cycle-NN: 09 - verzió <X.Y.Z> (nincs
  léptetés)`), a deploy és a dev-teszt **kimarad**, kimondva (a `DEPLOY_LAST_SUCCESS` nem változik), a beolvasztás a
  szokásos megerősítéssel jön. A `09b` és a CI `CE4/b`: ugyanaz a `NONE` ág (a CI egy naplósort ír, a `CHANGED`
  gyűjtése változatlan). A `--small-change` ág nem változik.
- **`L29-D7` — a kitöltés:** az `/as-project-setup` a repó átnézéséből javasol segédkód-globokat (mock, stub, fixture,
  teszt-app, segédscript mappák) a javasolt értékes táblában, egy sorként (`undecided` nem kell: az üres tábla kimondott
  „nincs segédkód” — a mai viselkedés); szakasz-szó: `support-code`, magyarul `tesztelési-segédkód` (a szakasz magyar címéből, `00-project-setup.md:170`); mind a
  négy szó-listába (2.1). A szakasz
  hiánya **nem** állítja meg a fázisokat (nem kerül a „hiányzó nem-mag szakasz = `undecided`” körbe), és a
  `conventions.md` formátum-jelölője nem lép: új, opcionális szakasz, meglévő struktúra jelentése nem változik (`7/d`
  migrációs őre csak jelentés-váltásnál kell). A `conventions-check.py values` méri: üres `Glob` cella, abszolút út,
  `..`-t tartalmazó minta, ismétlődő sor → hiba a sor helyével és a `/as-project-setup support-code` paranccsal.
- **`L29-D8` — menet közben a terv tartja naprakészen:** a GC1 táblája (`shared/conventions-change.md:8-17`) új sort kap
  (`## Tesztelési segédkód` · `run-tests.py` `cycle_product_change` (a `07` belépője, a `09` / `09b` / CI léptetése, a
  `pr-round`) · egy fel nem vett mock-mappa felesleges
  teljes kört és léptetést okoz), és ugyanígy a `quality-check-plan-code.md:53`, a `quality-check-tasks.md:75` és a `03a`
  `Kapu-konfiguráció` sorának felsorolása (új mock-/teszt-app-mappát hozó ciklus → a `conventions.md` sora task-kal). A
  GC1 4. feltétele (`conventions-change.md:23`, hu és en — „a 07 TELJES köre a frissített `conventions.md`-vel
  validál”) kivételt kap: ha a ciklus a `conventions.md`-ből csak a `## Tesztelési segédkód` szakaszt, a kódból csak
  segédkódot változtat, a segédkód-kör validál (`Q8`). Más fázis nem írja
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
| Q7 | A léptetett fájlok kizárása a termék-változásból (validálás, 14. lelet) | lezárva (2026-11-26) | „b”: csak a tisztán léptetett fájl marad ki (a nyom `changed` listája és `head` commitja) → `L29-D3`, `P1` |
| Q8 | A `conventions.md` változása termék-változás-e (validálás, 15. lelet) | lezárva (2026-11-26) | „c”: csak a segédkód-szakaszon kívüli szakasz változása termék-változás → `L29-D3`, `P1` |
| Q9 | Segédkód-kör gyors teszt-kategória nélkül (validálás, 16. lelet) | lezárva (2026-11-26) | „a”: a mai teljes kör fut, kimondva → `L29-D4`, `P3` |
| Q10 | Végigfutás-lépés a segédkód-körhöz (validálás, 17. lelet) | lezárva (2026-11-26) | „a”: új `e2e.py`-lépés, a terv `type: auto` marad → `P3`, 6.1 |
| Q11 | A végigfutás-ág és a költségkeret (validálás 2. kör, 5. lelet) | lezárva (2026-11-26) | „b”: az ág marad, a fő keret 2,30 USD → `P3`, 6.1, 9. |

Nyitott kérdés nincs.

## 5. Végrehajtási csomagok

- **P1 — a döntési pont** (`L29-D3`). A kizárás a meglévő `framework_files.code_excluded` (új függvény nem kell).
  `prompts/scripts/doc_parsers.py`: a `## Tesztelési segédkód` táblájának olvasója
  (`support_code_globs(conventions_text)` — a `_conditions_rows` mintájára, szerkezetből), a glob-illesztés a meglévő
  `_glob_regex`-szel. `prompts/scripts/run-tests.py`: `cycle_product_change(cycle, conventions_path, repo=".", base=None)` és a
  `--product-change <ciklus> [--base <ref>]` kapcsoló (kimenet, kilépő kód 0; hibás `conventions.md` → `exit 2`); a
  `changed_paths_since_main` `base` paramétert kap (2.1, `:1364`). Az új UI-szövegek a nyelvi táblában (hu/en).
  T0: `run-tests/product-change-none` (nincs szakasz → `yes`), `-support-only` (`no` + a fájllista), `-mixed` (`yes`),
  `-deploy-override` (segédkód-fájl a `files` mintán → `yes`), `-base` (nem `main` nevű fő ág a `conventions.md`-ben →
  a diff ehhez mér), `-bump-only-excluded` (a léptetés módosította a `VERSION`-t és a `pom.xml`-t, a ciklus csak
  `mocks/`-ot → `no`), `-bump-and-cycle-change` (a ciklus a léptetés előtt maga is módosította a `pom.xml`-t → `yes`),
  `-untracked` (`mocks/` módosítva, új, nem követett `src/b.py` → `yes`), `-readme` (`mocks/` + egy komponens
  `README.md` → `no`), `-conventions-support-only` (a `conventions.md`-ben csak a segédkód-szakasz + `mocks/` → `no`),
  `-conventions-other-section` (a `conventions.md` egy teszt-parancsa + `mocks/` → `yes`). A szakaszonkénti összevetés a
  `doc_parsers.py` új függvénye (`conventions_changed_outside(old_text, new_text, keep=("cv_support_code",))`). Commit: `feat: improve-list29 P1 — a termék-változás egy döntési pontja (run-tests --product-change)`.
- **P2 — a `conventions.md` szakasza és a kitöltése** (`L29-D1`, `L29-D2`, `L29-D7`, `L29-D8`).
  `prompts/lang/status-keys.json` (`cv_support_code`, hu/en); `prompts/lang/{hu,en}/00-project-setup.md` (a sablon új
  szakasza a `## Telepítést érintő változások` után, dőlt magyarázattal: mi számít segédkódnak, a zárt irány, az üres
  tábla jelentése); `prompts/skills-{hu,en}/00-project-setup.md` (a javasolt értékes tábla sora a repó-átnézés
  javaslatával; a szakasz-szó `support-code`); `prompts/scripts/conventions-check.py` + `doc_parsers.py` (`values`: a
  `L29-D7` hibái); `prompts/lang/{hu,en}/conventions-redirect.md` (`#parancs`) és `prompts/skills-{hu,en}/help.md:42`: a `support-code` /
  `tesztelési-segédkód` szó; a GC1: `prompts/shared-{hu,en}/conventions-change.md` (`:8-17` új sora; a 4. feltétel kivétele, `:23` hu és en),
  `quality-check-plan-code.md:53`, `quality-check-tasks.md:75`, `prompts/skills-{hu,en}/03a-write-code-plan.md:68`. T0:
  `conventions-check/support-code` (jó tábla, üres cella, abszolút út, `..`, ismétlés; hiányzó szakasz → nincs hiba).
  Commit: `feat: improve-list29 P2 — a tesztelési segédkód szakasza a conventions.md-ben`.
- **P3 — a validálás segédkód-köre** (`L29-D4`, `L29-D5`). `prompts/lang/status-keys.json` (`round_type_support`; a
  `vr_round_types_note` — `:538` hu, `:3685` en, a `round-log.py:131` minden riport fejlécébe írja — és a
  `vg_last_pass_type` — `:1662`, `:4809` — szövege a harmadik kör-típussal); `prompts/lang/{hu,en}/07-validate.md:19`
  (a riport-sablon bevezetője);
  `prompts/scripts/round_report.py` (`support_words()`, a `rounds()` `support` típusa — a kör-típus egyetlen olvasója);
  `prompts/scripts/round-log.py` (`open --type support`, PASS-képes; a riport összegzése a segédkód-köröket külön számolja);
  `prompts/scripts/failure-counter.py` (`ROUND_TYPES` + a segédkód-kör PASS-a lezáró PASS, `:183`, `:356-366`);
  `prompts/scripts/phase-close.py` (`validated()`, `:573-581`); `prompts/scripts/cycle-status.py` (a bontás harmadik
  száma, `:737-753`);
  `prompts/scripts/validate-gate-check.py` (`--stage start`: a `PRODUCT-CHANGE` és a `QUICK-CATEGORY` sor; a záró kapu: segédkód-kör mellett
  újramér, DoD/RUN1/riport-kapu helyett a kimondott sor; `:722-726` `vg_last_pass_type`: a segédkód-kör PASS-a elfogadott,
  újraméréssel); `prompts/scripts/pr-round.py` (`_green_round` és `:292`: a segédkód-kör újraméréssel);
  `prompts/shared-{hu,en}/validate-round.md` (a „Kör-típusok” tábla harmadik sora; a `:54` szabály kivétele; `:59` és
  `:133` a `--type` értékei, `:201`, `:263` a „Körök” sor harmadik száma), `prompts/skills-{hu,en}/validate-quick-flow.md:46`,
  `:288` (a kivétel); `status-keys.json`: `vg_not_full` (`:1703` hu, `:4850` en), `vg_run1_no_round` (`:1627`, `:4774`);
  `round-log.py` `normalize_type` (`:170-178`): `support` / `segédkód` / `segédkód-kör` / `support-code round`;
  `validate-loop.md` (`:13`, `:175`), `validate-steps.md` (a „Körtípus” bekezdések, `:9`, `:72`, `:160`, `:184`: segédkód-körben
  csak az 1. lépés); `prompts/skills-{hu,en}/07-validate.md` (a belépő 3. lépése után az elágazás; a segédkód-kör lépései;
  a `:311` és a `:392` kivétele; a javító hurok változatlan), `prompts/lang/{hu,en}/07-validate.md` (a riport-sablon bevezetője: a harmadik kör-típus),
  `prompts/skills-{hu,en}/validate-quick-flow.md` (ugyanez a belépőn). T0: `round-log/support-round-pass`,
  `validate-gate-check/support-round-pass`, `validate-gate-check/support-round-product-since` (a kör után
  termék-változás → bukik), `validate-gate-check/support-no-quick-category` (segédkód-ciklus, `gyors` kategória nélkül →
  `QUICK-CATEGORY: no`, teljes kör), `validate-gate-check/support-quick-dev-test-only` (a terv egyetlen `gyors` sora `dev-test` fázisú →
  `QUICK-CATEGORY: no`, teljes kör), `validate-gate-check/support-qf-no-categories` (quick-flow, `Validálási kategóriák:
  nincs` → teljes kör), `pr-round/fresh-support-round`, `pr-round/skip-support-round`, `failure-counter/support-round-pass`,
  `phase-close/support-round`; a `t0chain`-ben (a típust olvassa: `tests/lib/t0chain.py:267`, `pr-round.py:210`) egy
  `SCENARIOS`-eset: `conventions.md` segédkód-szakasszal, egy `mocks/` változás → segédkód-kör PASS → `fresh` zöld; utána egy
  `src/` változás → a `fresh` megáll (`G2`). **Végigfutás-lépés** (`framework-development.md` 6.7; a Felhasználó döntései,
  `Q10`, `Q11`): új, hetedik ág a `tests/lib/e2e.py`-ban a `00` utáni állapot másolatán, saját munkaterülettel
  (`variant="support"`) — egy új előkészítő lépés (`PREPARE`, `support_mode`, a `pr_mode` mintájára,
  `tests/lib/e2e.py:324`, `:701-725`) a `00` utáni `conventions.md`-be a `## Tesztelési segédkód` táblát írja
  `| mocks/** | … |` sorral, commitolja és a `main`-t pusholja (így a quick-flow ciklus diffje csak a `mocks/` fájl), a `quick-flow` egy `mocks/` fájl módosítását
  viszi végig, a `validate-quick-flow` segédkód-körrel PASS-ra zár; az ellenőrzés: a `validation-report.md` utolsó köre
  segédkód-kör, `PASS`, a `results.json` csak gyors kategóriát nevez, tiszta munkafa. Új válaszlap:
  `tests/answers/quick-flow-support.{hu,en}.md` (a feladat: egy `mocks/` fájl módosítása — a meglévő
  `quick-flow.{hu,en}.md` termék-változást kér). **A fő költségkeret 2,00 → 2,30 USD** (`tests/lib/config.py:41`
  `E2E_BUDGET_USD`; a legutóbbi három végigfutás fő keret-fogyasztása 1,76 / 1,95 / 1,62 USD, a quick-flow ág két lépése
  ~0,25 USD — a validálás 2. körének mérése; a Felhasználó döntése, `Q11`); a T0 a konstansból számol (`tests/lib/t0.py:827`). Commit:
  `feat: improve-list29 P3 — segédkód-ciklusban a validálás csak a gyors teszteket futtatja`.
- **P4 — a ciklusvég léptetés nélkül** (`L29-D6`). `prompts/scripts/version-bump.py` (`NONE` ág, nyom, `--restore`,
  `--dry-run`, No-VCS); `prompts/scripts/cycle-status.py` (a `NONE` kiírása); `prompts/skills-{hu,en}/09-merge-deploy-test.md`
  (a 2. szakasz `NONE` ága: a commit, a deploy és a dev-teszt kimaradása kimondva; az 1. szakasz folytatási
  bekezdése, `:127`: `step: NONE` nyomnál a folytatás a 4. lépés); `prompts/skills-{hu,en}/09b-merge.md`
  (a `NONE` ág); `prompts/lang/{hu,en}/09-merge.md:18` (a záró üzenet: segédkód-ciklusban a kódreview kimaradt);
  `prompts/shared-{hu,en}/version-major.md:3` (a segédkód-ciklus nem léptet); `prompts/ci/ci-run-review-merge.sh` (`CE4/b`: a `NONE` naplósora, `ui_text` kulccsal); a
  `prompts/lang/{hu,en}/00-project-setup.md` `## Verziózás` dőlt magyarázata (a segédkód-ciklus nem léptet). T0:
  `version-bump/no-product-change` (`VERSION` érintetlen, `VERSION_STEP=NONE`, a nyom `step: NONE`, a `--restore` üres,
  a `--dry-run` kiírása), `cycle-status/no-bump`, `ci-run-review-merge/ce4b-none` (segédkód-szakasz + csak `mocks/`
  változás → a `CE4/b` naplósora, a `VERSION` érintetlen, a `VERSION_PATHS` csak a nyom; a T0 a CI-scriptet eldobható
  tárolóban futtatja: `tests/lib/t0scripts.py:335`, `:3687`, `:8113`). Commit: `feat: improve-list29 P4 — segédkód-ciklusban nincs verzióléptetés,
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
  eltérést); a quick-flow mérete (`wc -l`, ≤ 445, mindkét nyelven — a `conventions-change.md` beemelése miatt mérve, `L29-D8`); a `run-framework-test.py
  --auto --plan` zöld futása, az azonosítója a Naplóba; a régi fogalmak söprése (E8). Státusz `Végrehajtás kész`. Commit:
  `docs: improve-list29 P7 — zárás, a referencia-jegyzék és a keret-teszt, Végrehajtás kész`.

## 6. Elfogadási próbák

- **E1 — a döntési pont** (P1): a `run-framework-test.py --type auto --level 0` `T0/scripts/run-tests/product-change-*`
  esetei zöldek; egy kézi próba a scratchpadben: egy git-tároló `conventions.md`-vel (`| mocks/** | … |`), egy csak
  `mocks/a.py`-t módosító ág → `PRODUCT-CHANGE: no`; egy `src/` fájl hozzáadása → `yes`.
- **E2 — a szakasz** (P2): a telepített `conventions.md`-sablonban (hu és en) a `## Tesztelési segédkód` / `## Test
  support code` szakasz áll; a `conventions-check.py values` a hibás sorra bukik, a hiányzó szakaszra nem; `grep -n
  "support-code" prompts/lang/{hu,en}/conventions-redirect.md prompts/skills-{hu,en}/help.md` találat; a `## Tesztelési
  segédkód` sor a `shared-{hu,en}/conventions-change.md` táblájában, a 4. feltétel kivétele, és a `quality-check-plan-code.md`,
  `quality-check-tasks.md` felsorolásában; a `03a` `Kapu-konfiguráció` sora nevezi a segédkódot.
- **E3 — a segédkód-kör** (P3): a `python3 tests/run-framework-test.py --type e2e --dry-run` kimenetében az új ág
  (`quick-flow.support → validate-quick-flow.support`) áll, és a kimenetben `keret: 2.30 USD a teljes futásra`; a T0 `round-log/support-round-pass`, `validate-gate-check/support-*`,
  `pr-round/*-support-round`, `failure-counter/support-round-pass`, `phase-close/support-round` és a `fingerprint-chain`
  új esete zöld; a `07` és a `validate-quick-flow` telepített szövegében az elágazás a belépő `PRODUCT-CHANGE` és
  `QUICK-CATEGORY` sorára hivatkozik (`grep`), és a segédkód-kör lépés-táblájában a kihagyott lépések kimondva állnak.
- **E4 — nincs léptetés** (P4): a T0 `version-bump/no-product-change` és `cycle-status/no-bump` zöld; a `09` és a `09b`
  telepített szövegében a `NONE` ág áll; a CI `CE4/b` `NONE`-nál nem bukik (a `bash -n` zöld, a T0 `ci-run-review-merge/ce4b-none` zöld).
- **E5 — a mai viselkedés megmarad**: szakasz nélküli `conventions.md`-vel a meglévő T0-esetek (`run-tests`, `pr-round`,
  `validate-gate-check`, `version-bump`, `t0chain`) változatlanul zöldek.
- **E6 — a sorrend** (P6): a négy táblában az oldalak sorozata a `L29-D10` szerinti (`python3 prompts/scripts/docs-tree-check.py`
  zöld), a hat csoportsor mindkét nyelven áll; egy kézi csere (két sor felcserélése az egyik táblában) → `DG13` bukás;
  a T0 `docs-tree-check/index-order` zöld; a nyitólapok ≤ 400 sor.
- **E7 — a kapuk**: `lang-parity-check.py` (default + `--strict`), `docs-tree-check.py`, `product-text-check.py --check`,
  `improvement-status.py --check` zöld.
- **E8 — söprés**: `grep -r -n -i -E "PASS.? (csak|kizárólag)|PASS.? (can )?only|PASS forrása kizárólag|only a full round" docs prompts README*.md`
  és `grep -r -n -i -E "normál ciklus → .MINOR|normal cycle → .MINOR|pontosan \*\*?egy\*\*? verzió|exactly \*\*?one\*\*? version|minden ciklusnak van verziója|every cycle has a version" docs prompts README*.md`
  (mérve 2026-11-26: az első minta 36, a második 10 találat; „nem erről szól” pl. a `05-analyze.md:508`, az `analyze-gate-check.py:4009` és az `ag_check_not_run`) — minden találat kimondja a segédkód-ciklus kivételét, vagy nem
  erről szól.

### 6.1 Tesztelés

A kör **`type: auto`**-val zár: a változás scriptekben (`run-tests.py`, `doc_parsers.py`, `round_report.py`,
`round-log.py`, `failure-counter.py`, `phase-close.py`, `validate-gate-check.py`, `pr-round.py`, `version-bump.py`,
`cycle-status.py`, `conventions-check.py`, `docs-tree-check.py`), a CI-scriptben, skill-szövegekben, a doksiban, a
`tests/lib/e2e.py`-ban, a `tests/lib/config.py`-ban és egy új válaszlapban (`tests/answers/quick-flow-support.{hu,en}.md`) van; minden új script-ágnak T0-esete van
(P1–P4, P6), a telepített fát a T0 referencia-jegyzéke méri (P7 `--accept`), a CI-script `CE4/b` ágát a T0
(`ci-run-review-merge/ce4b-none`). A végigfutás
(`e2e`) a Felhasználó kérése nélkül nem fut; a termék-ciklus útja változatlan (`E5`), az új ágat a T0-esetek fedik, és a
6.7 szerint egy új végigfutás-ág is készül (`P3`, `Q10`), a fő keret 2,30 USD-re emelésével (`Q11`) — az a
következő `e2e` futáson fut le, ez a kör `auto`-val zár.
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

A becslés a mai esetszámra szól; a P1–P4 és a P6 új T0-esetei (kb. 25, egy `t0chain` forgatókönyvvel) ezt néhány másodperccel növelik.

## 7. Napló

- 2026-11-26: felvétel a `improvements/brainstorm/19-tobb-kisebb-fejlesztes.md` alapján (T1 + T3; a T2 kész a `main`-en);
  a tények újramérve a `main` `5e0c200`-on; a „környezet” név helyett „tesztelési segédkód” (`L29-D2`, mérés: 2.1). A `--auto --dry-run`: T0 + T1 + T1′, 836 eset, ~5,1 perc.
- 2026-11-26: validálás (`improvement-validator`), három kör: 1. kör 21 lelet (17 javítva, 4 kérdés → `Q7`–`Q10`), 2. kör
  14 lelet (13 javítva, 1 kérdés → `Q11`), 3. kör 8 lelet (mind javítva); az átvezetés a `-validation.md` három
  „Átvezetés” szakaszában. Nyitott kérdés nincs.
- 2026-11-27: **P1** kész — `doc_parsers.py`: `support_code` / `support_code_globs` / `support_code_errors` (a
  `## Tesztelési segédkód` táblája; üres cella, abszolút út, `..`, ismétlés → hiba a sor helyével és a
  `/as-project-setup support-code` paranccsal) és `conventions_changed_outside`; `run-tests.py`:
  `cycle_product_change`, `--product-change <ciklus> [--base <ref>]`, a `changed_paths_since_main` `base`
  paramétere (a két régi hívó változatlan). A `cv_support_code` szakasz-kulcs (a lista P2-ben sorolja) és a
  sorhibák `dp_sc_*` szövegei már itt kellettek, mert az olvasó és az `exit 2` ebből dolgozik. A telepítési
  `files` találatot a kizárások utáni fájlokon méri (egy tisztán léptetett `pom.xml` így nem fordít `yes`-re).
  Próbák: E1 kézi (scratchpad: csak `mocks/` → `no` + a fájllista, új `src/b.py` → `yes`, abszolút minta →
  `exit 2`); a 11 új T0-eset zöld; nyelvi paritás (default, `--strict`), `docs-tree-check`, `product-text-check`
  zöld; a teljes T0: 363 zöld, 144 piros — mind a referencia-jegyzék várt eltérése (`doc_parsers.py`,
  `run-tests.py`, `lang-keys.json`; a P7 fogadja el).
- 2026-11-27: **P2** kész — a sablon `## Tesztelési segédkód` / `## Test support code` szakasza a
  `## Telepítést érintő változások` után (üres `| Glob | Miért |` tábla, a dőlt magyarázatban a zárt irány, az
  üres tábla és a No-VCS jelentése); a `00` javasolt értékes táblájának `T15` sora és magyarázó pontja (repó-átnézés:
  mock-, stub-, fixture-, teszt-app-, segédscript-mappák), a szakasz-szó `support-code` / `tesztelési-segédkód`
  a `00` két listájában, a `conventions-redirect.md#parancs`-ban és a `help.md`-ben; a `conventions-check.py
  values` a tábla sorhibáit is méri — a `bound_field_errors`-ba szándékosan nem került, mert azt minden fázis
  belépője futtatja, és a lista nem kér új, fázist megállító kaput; a GC1 táblájának új sora, a 4. feltétel
  kivétele, a `quality-check-plan-code` / `quality-check-tasks` felsorolása és a `03a` `Kapu-konfiguráció` sora
  (mindkét nyelven). Próbák: a `conventions-check/support-code` és a többi 6 `conventions-check` eset zöld; a
  telepített `as-00-project-setup` mindkét nyelven hordozza a szakaszt (scratch-telepítés); a telepített quick-flow
  441 (hu) / 443 (en) sor (≤ 445); nyelvi paritás (default, `--strict`), `docs-tree-check`, `product-text-check`
  zöld; a teljes T0: 364 zöld, 144 piros — mind a referencia-jegyzék várt eltérése (a P7 fogadja el).
- 2026-11-27: **P3** kész — a `support` kör-típus (`round_type_support`: „segédkód-kör” / „support-code round”):
  `round_report.py` (`support_words`, a `rounds()` `support` típusa), `round-log.py` (`open --type support`, a
  zöld segédkód-kör `PASS`-ra írja a riportot, `failure-counter --round-type: support`, az összegzés harmadik
  száma), `failure-counter.py` (lezáró PASS, `fcn_green_support`), `phase-close.py` (`validated()`),
  `cycle-status.py` (a bontás harmadik száma); `validate-gate-check.py --stage start`: a `PRODUCT-CHANGE` és —
  `no`-nál — a `QUICK-CATEGORY` sor (a `07`-ben a terv `validate` fázisú `gyors` sora, quick-flow-ban a
  `Validálási kategóriák` metszete a `conventions.md` táblájának `gyors` soraival; a `dev-test` mappán nem fut);
  a záró kapu a zöld segédkód-kört újraméréssel fogadja (review-kapu, az utolsó PASS futás típusa, a RUN1 és a
  DoD-pipák kimondott sorral), termék-változásnál bukik; `pr-round.py` `_green_round` (`fresh`, `skip`, és így a
  `phase-commit.py` záró összevetése) ugyanígy, `support_round_product`-tal. A hibás segédkód-tábla a belépőn
  termék-változás (a biztonságos irány). A megosztott blokkok (`validate-round`: a harmadik sor, a PASS-szabály
  kivétele, a `--type` értékei, a fejléc és a Körök sor; `validate-loop`, `validate-steps`), a `07` és a
  `validate-quick-flow` belépője (a két sor és a segédkód-kör menete), a PASS-forrás és a riport-kapu kivétele,
  a riport-sablon bevezetője, mindkét nyelven. A végigfutás hetedik ága (`qf-support`: `support_mode` előkészítés,
  `quick-flow.support` → `validate-quick-flow.support`, a `support_round` ellenőrzés, válaszlapok), a fő keret
  2,30 USD (`config.E2E_BUDGET_USD`), a `framework-development.md` 6.1 / 6.4 / 6.6, az `asdev-common.md` és a
  meta-prompt „Feladatod” sora (Q10, Q11); a `run-framework-test.py` docstringje is („hét ággal” — az „öt ággal”
  elavult volt). Próbák: a 10 új T0-eset és a `fingerprint-chain/support-round` zöld (a forgatókönyv a régi
  scriptekkel — `--old main` — piros: a `fresh` a segédkód-kört nem fogadta el); a `round-log`,
  `failure-counter`, `phase-close`, `pr-round`, `validate-gate-check` mind az 57 esete zöld (E5); a `--type e2e
  --dry-run`: `keret: 2.30 USD a teljes futásra`, ``ág `qf-support` … quick-flow.support →
  validate-quick-flow.support``; nyelvi paritás (default, `--strict`), `docs-tree-check`, `product-text-check`
  zöld. A teljes T0 első futása a `T0/static/script-messages`-en bukott (a `round-log.py --type` súgójában
  ékezetes szó a nyelvi táblán kívül) — ékezet nélkülire javítva; utána 375 zöld, 144 piros, mind a
  referencia-jegyzék várt eltérése (a P7 fogadja el).
- 2026-11-27: **P4** kész — `version-bump.py`: a `cycle_product_change` `no`-jára (a fő ág a `--base`-ből) `NONE`
  ág — `VERSION_NEXT` = `VERSION_FROM`, a `VERSION` és a szinkron-parancs nem fut, a nyom `step: NONE` (`changed:
  []`), a `CHANGED` csak a nyom, a `--dry-run` „nincs léptetés” sort ír, a `--restore` `NONE` nyomnál csak a nyomot
  törli; No-VCS-ben (a `vcs` ágon kívül) mindig léptet; a döntés hibája léptetést ad (a mai viselkedés).
  `cycle-status.py`: a Verzió-sor „nincs léptetés — nincs termék-változás”; a CI `CE4/b` `VERSION_STEP=NONE`-nál egy
  naplósort ír (`cirm_bump_none`, `ui_text`), a `VERSION_PATHS` gyűjtése változatlan. A `09` (a 2. lépés `NONE` ága: a
  nyom commitja `cycle-NN: 09 - verzió <X.Y.Z> (nincs léptetés)`, a deploy és a dev-teszt kimarad, a
  `DEPLOY_LAST_SUCCESS` nem változik, folytatás a 4. lépéssel; az 1. szakasz folytatási bekezdése `step: NONE`
  nyomnál a 4. lépéssel folytat), a `09b` (`NONE` ág: a PR köre segédkód-kör), a `09-merge.md` záró üzenete, a
  `version-major.md` és a sablon `## Verziózás` magyarázata, mindkét nyelven. Próbák: a `version-bump/no-product-change`,
  `cycle-status/no-bump`, `ci-run-review-merge/ce4b-none` (a `ce4b_version_bump` a CI-belépőből kivágva, a
  `push-skip-guard` mintájára) és a többi `version-bump` / `cycle-status` eset zöld; `bash -n` zöld; a nyelvi
  paritás először bukott (a magyar záró üzenet „kimaradt” szava egy státusz-érték, az angolban nincs párja) —
  átfogalmazva zöld; `docs-tree-check`, `product-text-check` zöld; a teljes T0: 378 zöld, 144 piros, mind a
  referencia-jegyzék várt eltérése.
- 2026-11-27: **P5** kész — a 9. szakasz T1-sorai mindkét nyelven: `conventions.md` (új `## Tesztelési segédkód:
  ami nem a termék` szakasz — a zárt irány, a termék-változás döntése a kizárásokkal, a vegyes diff, a telepítés
  felülírása, a `conventions.md` más szakaszának változása, az újramérés, a No-VCS hatástalansága, a sorhibák, a
  kitöltés és a menet közbeni frissítés; a nem-mag szakaszok kivétele; a `Verziózás` `NONE`-ja; a szakasz-szavak),
  `self-healing-loops.md`, `quality-gates.md`, `full-flow.md`, `alespec-sdlc.md`, `concepts.md`,
  `cycle-artifacts.md`, `centralized-ci.md`, `skills-and-agents.md`, `lightweight-flow.md`, `troubleshooting.md`
  (három új tünet-sor), `process-diagram.md` (a `07` új éle, a `09` `NONE` ága, a mermaid-paritás megmaradt); az
  `ale-spec-directory-structure.md` script- és fájl-sorai; a meta-prompt script-táblájának 10 sora (`list29`
  bejegyzés). A „Promptok aktuális állapota” `list29`-bekezdése a P7-be került (a skill szerint az utolsó csomag
  commitjába, a keret tesztje elé — a P6-ot is összefoglalja). Mellékjavítás: a `validate-gate-check.py` egy elavult
  megjegyzése („PASS csak teljes körből”). A munkát egy fork írta a P6-tal párhuzamosan (diszjunkt fájlokon), én
  átnéztem és mértem. Próbák: `docs-tree-check` (az új `DG13`-mal is), `product-text-check --check`, nyelvi paritás
  `--strict` zöld; az E8 söprés `docs/` találatai mind kimondják a kivételt vagy nem erről szólnak; a teljes T0 (a P6
  folyamatban lévő munkafáján futott): 379 zöld, 144 piros, mind a referencia-jegyzék várt eltérése.
- 2026-11-27: **P6** kész — a négy oldaltábla (`README.md`, `README-HU.md`, `docs/{en,hu}/README.md`) a döntés szerinti
  sorrendben, hat csoportsorral (`| **Kezdés** | |` … `| **Üzemeltetés** | |`, angolul *Getting started* …
  *Operations*), a `.alespec-docs/` sor csak az oldalindexben (a Kezdés csoportban); a nyitólapok 327 sorosak.
  `docs-tree-check.py`: `DG13` (az oldalindex linkelt oldalainak sorozata ≡ a saját nyelvű nyitólap oldaltáblájáé —
  az a tábla, amelynek `docs/<lang>/` link-halmaza a mappa oldalai —, és minden nyelv oldalindexe ≡ a referencia-
  nyelvé; a link nélküli sor nem számít), a docstring `DG1`–`DG13`; a `framework-development.md:27`, a meta-prompt
  `docs-tree-check.py` leírása és az `ale-spec-directory-structure.md` (`:148`, a `README.md` és a `docs/` sora —
  „22 pages”, a csoportsorok, `DG1`–`DG13`). Próbák: a `docs-tree-check/index-order` T0-eset zöld (egyező fa →
  nincs `DG13`, a csoportsor és a link nélküli sor nem számít; nyitólap ≢ oldalindex → `DG13`; en ≢ hu → `DG13`;
  az eset az eldobható fán csak a `DG13` sorokat méri, mert a fa `prompts/` nélkül a `DG7`–`DG10`-en bukna); a kézi
  csere a valódi fán (a `README-HU.md` két táblasora felcserélve) → `DG13`, visszaállítva zöld; `docs-tree-check`,
  `product-text-check`, nyelvi paritás (default, `--strict`) zöld; a teljes T0 a P5 sorában (379 zöld, 144 piros —
  csak a referencia-jegyzék; az utána írt sorok nem telepített fájlokban állnak).
- 2026-11-27: **P7** — a referencia-jegyzék elfogadva (`--type auto --level 0 --accept`, `tests/results/20261127T091019Z-dev`:
  144 kombináció, mind változott, kombinációnként 46–47 fájl — a megváltozott scriptek és a `lang-keys.json` (P1–P4,
  P6), a `00`, `03a`, `07`, `09`, `09b`, `validate-quick-flow`, `help` skill, a `quick-flow` (a `conventions-change`
  beemelése), az `alespec-blocks/` és az `as-plan-fixer` / `as-tasks-fixer` (a GC1 felsorolásai, P2–P4), és a
  telepített `.alespec-docs/` oldalai (P5, P6) — a kör szándékolt változása); a telepített quick-flow 441 (hu) / 443
  (en) sor (≤ 445); az E8 söprés: az első minta maradék találatai az `05-analyze`-ról szólnak, a második minta minden
  találata kimondja a segédkód-ciklus kivételét (ugyanabban a szakaszban); a meta-prompt „A promptok aktuális
  állapota” `list29`-bekezdése. A lista P7-je a zárást egy commitba írja („… Végrehajtás kész”); a skill szerint a
  záró commit csak a kör saját fájljait viheti a zöld keret-teszt után, ezért kettéválik: ez a P7 commit, utána a
  keret tesztje, végül a `docs: improve-list29 — Végrehajtás kész` commit.
- 2026-11-27: **a keret tesztje** a kör tervével (`--auto --plan`, `type: auto` → T0 + T1 + T1′), tiszta munkafán, a
  `788a67f`-en. Az első futás (`tests/results/20261127T091202Z-auto`): 839 zöld, 24 piros — mind a
  `T1/selftest/*/copilot` „a `copilot` parancs nem található a PATH-on”: **környezeti** (a `copilot` CLI telepítve van,
  `~/.nvm/versions/node/v26.13.0/bin`, csak a háttér-munkamenet `PATH`-ján nincs — ugyanaz, mint a `list28`-ban).
  Az ismétlés a felhasználói `PATH`-szal (nvm bin elöl), változatlan kódon: **`tests/results/20261127T092043Z-auto` —
  863 zöld, 0 piros, 0 skip, 8,2 perc**. A végigfutás (`e2e`) a terv szerint nem futott; az új `qf-support` ág és a
  2,30 USD-s keret a következő `e2e` futáson fut le.
- 2026-11-27: **Végrehajtás kész** — mind a hét csomag és mind a nyolc elfogadási próba kész; nyitott tétel nincs.
- 2026-11-27: **Master merge kész** — `can-merge` zöld (`20261127T092043Z-auto`, `788a67f`); a `main` (`5e0c200`) nem mozdult az ág óta, a `--no-ff` beolvasztás ütközés nélkül; a beolvasztás a fő munkafában (a `main` ott van kicsekkolva).
- 2026-11-27: **release-döntés** — most nincs kiadás (a Felhasználó döntése); az ajánlat `v4.1.0` volt (a `list28` és a `list29` visszafelé kompatibilis új képesség).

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
| `docs/{hu,en}/conventions.md` | a nem-mag szakaszok hiánya (az „Architektúra” sor, `:16`; az `undecided` szabálya, `:32`) | kimondva: a segédkód-szakasz hiánya nem `undecided`, nem állít meg | `L29-D7` |
| `docs/{hu,en}/conventions.md` | „A `conventions.md` módosítása” (`:34`, a szakasz-szavak) | a `support-code` / `tesztelési-segédkód` szó | `L29-D7` |
| `docs/{hu,en}/conventions.md` | „Verziózás” (`:23`: „normál ciklus → `MINOR`”) | segédkód-ciklusban nincs léptetés | `L29-D6` |
| `docs/{hu,en}/self-healing-loops.md` | „Az 07-validate önjavító hurok (részletes)” (`:103`) és a közös konvenciók (`:263`) | a harmadik kör-típus (segédkód-kör): mikor, mit futtat, PASS-képes, a javító hurok ugyanaz | `L29-D4`, `L29-D5` |
| `docs/{hu,en}/self-healing-loops.md` | „A ciklusvég dev-teszt hurka” (`:247`) | segédkód-ciklusban nincs deploy és dev-teszt | `L29-D6` |
| `docs/{hu,en}/quality-gates.md` | „Validációs riport” (`:60`) | a riport harmadik kör-típusa és a kihagyott lépések sorai | `L29-D4` |
| `docs/{hu,en}/full-flow.md` | „Tesztelési pontok” (`:130`), a magas szintű összefoglalás (`:99`, `:111`) | a `07` belépője és a `09` léptetése segédkód-ciklusban | `L29-D4`, `L29-D6` |
| `docs/{hu,en}/alespec-sdlc.md` | „A ciklus a fejlesztés egysége” (`:29-35`: „minden ciklus pontosan egy verziót termel”, „minden ciklusnak van verziója”) | a segédkód-ciklus kivétele | `L29-D6` |
| `docs/{hu,en}/concepts.md` | a „ciklus” sora (`:20`: „saját ággal, mappával és verzióval”) | „… verzióval (a segédkód-ciklus nem léptet)” | `L29-D6` |
| `docs/{hu,en}/alespec-sdlc.md` | „Melyik számjegy mozog” (`:41`), „Hol van kódreview és hol vannak tesztek” (`:258`) | segédkód-ciklus: nincs léptetés; a validálás csak gyors teszt | `L29-D4`, `L29-D6` |
| `docs/{hu,en}/cycle-artifacts.md` | a fájl-tábla `version-bump.json` sora (`:43`) | `step: NONE` | `L29-D6` |
| `docs/{hu,en}/cycle-artifacts.md` | a `validation-report.md` sora (`:37`: „`PASS` csak teljes körből adható”) | PASS teljes körből vagy segédkód-körből | `L29-D4` |
| `docs/{hu,en}/quality-gates.md` | „Validációs riport” (`:64` hu / `:63` en: „PASS csak ilyen körből adható”) | a segédkód-kör kivétele | `L29-D4` |
| `docs/{hu,en}/centralized-ci.md` | „A PR köre — a validálás” (`:81`), a `CE4/b` sorai (`:186`, `:218`), „Futtatási példák” (`:1060`) | a PR köre segédkód-ciklusban; a `CE4/b` `NONE` ága | `L29-D4`, `L29-D6` |
| `docs/{hu,en}/skills-and-agents.md` | a skill-index `as-project-setup` sora (`:11`, a szakasz-szavak) | a `support-code` / `tesztelési-segédkód` szó | `L29-D7` |
| `docs/{hu,en}/skills-and-agents.md` | a `DG9` említése (`:100`) | **mérve, nem érintett** (a `DG9` nem változik) | — |
| `docs/{hu,en}/skills-and-agents.md` | a skill-index `as-validate`, `as-validate-quick-flow`, `as-merge-deploy-test`, `as-merge` sora (`:11`–`:26`) | a segédkód-kör és a `NONE` léptetés egy-egy félmondata | `L29-D4`, `L29-D6` |
| `docs/{hu,en}/lightweight-flow.md` | „A kötelező validálás, a bemenetek és az írási határ” (`:139`) | a `validate-quick-flow` segédkód-köre | `L29-D4` |
| `docs/{hu,en}/troubleshooting.md` | a tünet-tábla | „a validálás csak gyors tesztet futtatott” / „nem lépett a verzió” → a `--product-change` kimenete és a `## Tesztelési segédkód`; fordítva: „csak segédkód változott, mégis teljes kör futott” → `QUICK-CATEGORY: no` vagy vegyes diff (a `--product-change` fájllistája) | `L29-D3`, `L29-D4` |
| `docs/{hu,en}/README.md` | az oldalindex (`:8`–`:32`) | új sorrend, hat csoportsor | `L29-D10` |
| `README.md`, `README-HU.md` | `## Documentation` / `## Dokumentáció` (`:294`–`:321`) | új sorrend, hat csoportsor (a `.alespec-docs/` sor nélkül) | `L29-D10` |
| `README.md`, `README-HU.md` | a többi szakasz (a verzió-léptetés 1-1 említése, a „teljes kör” 1-1) | **mérve, nem érintett**: a ciklusvég általános leírása; a segédkód-ciklus a részletes oldalakon áll | — |
| `ale-spec-directory-structure.md` | a `version-bump.json` sora (`:435`), a `docs-tree-check.py` sora (`:148`), a `README.md`/`docs/` sorai (`:22`, `:31` — ma „20 pages per branch”, valójában 22) | `step: NONE`; `DG13`; az oldaltábla csoportjai; „22 pages” | `L29-D6`, `L29-D10`, `L29-D11` |
| `ale-spec-directory-structure.md` | a `validation-report.md` sora (`:423`: „full round … or a quick round”); a `doc_parsers.py` (`:150`), a `failure-counter.py` (`:155`), a `framework_files.py` (`:159`) sora | a harmadik kör-típus; az új olvasók (`support_code_globs`, `conventions_changed_outside`), a `support` típus, a `code_excluded` új hívója | `L29-D3`, `L29-D4` |
| `ale-spec-directory-structure.md` | a script-tábla: `run-tests.py` (`:153`), `round-log.py` (`:154`), `pr-round.py` (`:157` — „a green full round”), `conventions-check.py` (`:163`), `validate-gate-check.py` (`:177`), `cycle-status.py` (`:191`), `version-bump.py` (`:193` — a lépés-típusok) | a `--product-change`, a segédkód-kör, a `NONE` | `L29-D3`–`L29-D7` |
| `improvements/framework-development.md` | 1. „Kötelező ellenőrzések”, a `docs-tree-check.py` sora (`:27`) | a `DG13` (a négy oldaltábla sorrendje) | `L29-D11` |
| `improvements/framework-development.md` | 6.1 a rétegek táblája (`:130`: „hat ággal”), 6.4 (`:165`: „a 2–4. és a 6. ág”; `:169`: „legfeljebb 2 USD … legfeljebb 3 USD”), 6.6 az ágak listája (`:187-198`) | „hét ággal”; a 7. ág párhuzamos; 2,30 USD / 3,30 USD; a 7. ág leírása | `Q10`, `Q11` |
| `improvements/framework-development.md` | a többi szakasz | **mérve, nem érintett**: a T1 a termék viselkedése, a kör menetét nem változtatja | — |
| `improvements/improvement-prompts/asdev-common.md` | 6. a lista sablonja, a `6.1 Tesztelés` mintája (`:153`: „legfeljebb 2 USD”) | 2,30 USD (a fejlesztői skillek igazak maradnak — meta-prompt 12. pont) | `Q11` |
| `improvements/meta-improve-prompts.md` | a script-tábla (`:144`–`:208`): `run-tests.py`, `version-bump.py`, `round-log.py`, `validate-gate-check.py`, `pr-round.py`, `conventions-check.py`, `docs-tree-check.py` (`:207`) | az új kapcsoló, a `NONE` ág, a harmadik kör-típus, a `values` szabálya, a `DG13` | `L29-D3`–`L29-D7`, `L29-D11` |
| `improvements/meta-improve-prompts.md` | a `failure-counter.py` (`:164`), a `framework_files.py` (`:177`), a `phase-close.py` (`:178` — `validated()`: „zöld teljes kör”), a `doc_parsers.py` (`:198`) leírása | a `support` kör-típus, a `code_excluded` új hívója, a segédkód-kör mint validált állapot, az új olvasók | `L29-D3`, `L29-D4` |
| `improvements/meta-improve-prompts.md` | „Feladatod” (`:538-539`: „hat ággal, legfeljebb 2 USD”) | „hét ággal, legfeljebb 2,30 USD” | `Q10`, `Q11` |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” (`:414`) | a `list29` bekezdése | mind |
| `docs/{hu,en}/process-diagram.md` | a `07` ábrája (`:131`–`:153`) | egy új él a belépőtől: „nincs termék-változás → segédkód-kör (gyors tesztek) → PASS / javító hurok”; a `09` ága (`:173`): segédkód-ciklusban nincs deploy és dev-teszt | `L29-D4`, `L29-D6` |
| `docs/{hu,en}/` többi oldala (`installation`, `upgrade`, `existing-project`, `quick-start`, `model-selection`, `plugins`, `sonar-plugin`, `platform-integration`, `routes`, `living-docs`) | — | **mérve, nem érintett**: a T1 fogalmai nem, vagy csak általános „teljes kör” említéssel szerepelnek (`installation` 1, `living-docs` 1), amelyet a kör nem változtat; a T3 csak az oldalindexet rendezi | — |
