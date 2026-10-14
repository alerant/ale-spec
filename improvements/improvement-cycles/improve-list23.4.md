# `list23.4` — A `list23.3` lezárása: dokumentáció, mechanikus próbák, a CI-belépő formátum-kapuja, az `agy` telepítőjének zaja és a dev-teszt riport-kapuja

> **Állapot:** `Specifikáció alatt` (2026-10-14) — a kérdések lezárva, validálásra vár
> **Branch:** `improve-list23.4`
> **Forrás:** https://github.com/berkiadamalerant/ale-spec/issues/8
>
> **A cél** (a Felhasználó, 2026-10-14): a `list23.3` elmaradt részei és egy CI-napló zaja. A Felhasználó szavaival: *„majd később egy 23.3-ban javítod a dokumentációt”* · *„kezd el írni a 23.4-et, ezt tedd bele* [az `agy` telepítőjének `ERROR: logging before google.Init` sorai] *és a 23.3 elmaradt tesztelés is legyen benne, de tokent használó tesztelés nem lehet. És a 23.4 végén is csak mechanikus tesztelés lehet.”* A sorszám (`23.4`) a Felhasználó döntése (a `next-number --under 23` is ezt adja). Kiinduló `main`: `dd39e51`.
>
> **Bővítés** (a Felhasználó, 2026-10-14): *„az első rész már megvan. most ezt az issu-t is dolgozd bele: https://github.com/berkiadamalerant/ale-spec/issues/8”* — a `FLOWX-JAVA` projekt jelentése (`improve-list23 @ 6566622`, `v2.0.0+20`, `as-09-merge-deploy-test` 3/e): a dev-teszt riport-kapuja a teljes riport-készletet kéri, a dev-teszt csak a kijelölt kategóriákat futtatja, és a hiányt régi riportok kimásolása fedte el. A mért állapot a 2.5-ben.

## 1. A kör hatóköre

**Benne van:**

1. **A `list23.3` dokumentációja** (a `list23.3` P6-ja, a 9. szakasza szerint): a `docs/{hu,en}` négy oldala és az `ale-spec-directory-structure.md` a két Sonar-mezőre; a meta-prompt sorai és a `list23.3` összefoglaló bekezdése.
2. **A `list23.3` elmaradt mechanikus próbái:** a T0 referencia-jegyzékének elfogadása (`--level 0 --accept`), a kiinduló állapotok újramérése a mai kapukon, a quick-flow mérete, és a token nélküli T0 + T1 + T1′.
3. **Az `agy` telepítőjének zaja** a minta-pipeline-ban és a `centralized-ci.md` receptjében: a telepítő kimenete fájlba, bukáskor kiírva.
4. **A CI-belépő formátum-kapuja** (Q1): a `CE-PRE` a `conventions.md` formátum-jelölőjét is nézze, a drága ágens-futás előtt.
5. **A dev-teszt riport-kapuja** (issue #8, Q2): a riport-tábla sorai a futtatási kategóriákhoz kötve, a kapu csak a körben lefutott kategóriák artefaktumát kéri; a kimásolt riportot elutasítja; a bukás szövege nem kér másolást; a `09` kimenete megnevezi, melyik ágon ment át az integrációs frissítés; a jelölő `4`, a `frissítés` átvezeti.
6. **A PR nyitása előtt a `gh` belépés próbája** (a Felhasználó, 2026-10-14): az `as-create-pr` az előfeltételei között megnézi, be van-e lépve a fejlesztő a `gh`-val; ha nincs, megáll, és a teendőt írja ki.
7. **Az `SDD mode` egy helyen dől el** (a Felhasználó, 2026-10-14): a telepítő választása (`.ci/` mappa) adja az értéket, a `00` nem kérdezi újra.
8. **A három CI-script leírása** (a Felhasználó, 2026-10-14) a `docs/{hu,en}/centralized-ci.md`-ben: a `ci-run-review-merge.sh`, a `ci-run-skill.sh` és a `ci-status.sh` kapcsolói és környezeti változói egy helyen, jelentéssel, alapértékkel, forrással, és mindegyiknek egy részletes folyamatábra a belső működéséről.

**Nincs benne:**

- **tokent használó próba** (T2, T3, az élő PR-kör SonarCloud ellen — a `list23.3` P7-je): a Felhasználó döntése; az élő próba egy későbbi körbe vagy a Felhasználó kezébe kerül;
- **az `alespec-demo` átvezetése** (`/as-project-setup frissítés`, a workflow `agy`-lépése): az a demo repója, a Felhasználó végzi — a lista csak a teendőt rögzíti (2.4);
- a jegyzet többi tétele (a telepítő CI/CD-kezelése, a bug-report issue-ból): külön kör; a PR-nyitás tokenjéből csak a `gh` belépés próbája (1.6) — PR-t nyitó script, a git hitelesítésének átvétele, az `Authentication` mező szétválasztása nincs benne (a Felhasználó: *„ne bonyolítsuk jobban”*);
- az issue #8 javaslatai közül: a `Fázisok` oszlop (helyette kategória-oszlop, Q2); a quick-flow `spec-plan.md`-jének külön ellentmondás-ellenőrzése (a kategória-kötéssel nincs mit ellenőrizni, 2.5); a „központi pipeline PR nélkül” út (a keret ma elutasítja ezt a kombinációt, 2.5); a `09` egyesített állapotú újratesztelése (a mai szabály már előírja, 2.5) — ezekből csak a bizonyíték-sor kerül be.

## 2. A mért állapot (2026-10-14, `main` `dd39e51`)

### 2.1 A `list23.3` dokumentációja

- A régi mezőnevek (`git grep -P 'Sonar mode(?! in)|Sonar in CI'`): `docs/{hu,en}/centralized-ci.md` 8–8 találat (a kész-tábla Sonar-sora `:12`, a CI-változók táblája `:320`, `:338`, „A Sonar üzemmódja kimondott mező” `:346`, a 12–13. recept `:604`, `:632`, a hibatábla `:765`); `docs/{hu,en}/conventions.md` 2–2 (`:18`, `:31`); `docs/{hu,en}/quality-gates.md` 5–5 (`:7`, `:9`, `:19`, `:20`, `:29`); `ale-spec-directory-structure.md` 2 (`:167`, `:168`). A `README.md`, a `README-HU.md` és az `improvements/framework-development.md` 0 találat.
- A `docs/{hu,en}/upgrade.md` „Mit szeretnél?” táblájának `frissítés` sora (`:14`) a főverzió-váltást általában írja; a `3`-as jelölő (a két Sonar-mező) nem szerepel.
- A meta-prompt: a scriptek táblájában a `sonar-gate.py` (`:151`), a `static-checks.py` (`:161`), a `ci/ci-run-review-merge.sh` (`:174`), a `secrets_env.py` (`:179`), a `sonar_common.py` (`:181`) sora, a prompt-táblában a `00-project-setup` sora (`:106`); „A promptok aktuális állapota” utolsó bejegyzése a `list23.2` (`:451`) — a `list23.3`-é hiányzik.

### 2.2 A `list23.3` mechanikus próbái

- A `list23.3` Naplója szerint (2026-10-14) a P4 után a T0 Sonar-esetei, a T1 és a T1′ zöld volt; piros a T0 referencia-jegyzéke (144 `T0/install/*` eset — a változott scriptek, szándékos) és a két `T0/states/after-00` állapot (a P5 átírta, újramérés nélkül). A záró teszt nem futott, a jegyzék nincs elfogadva: a mai `main`-en a `T0/install/*` piros.
- A bukott T0-esetek megtartják a munkamappájukat (`/tmp/alespec-ft-*`): a 144 jegyzék-eltérésnél futásonként ~5 GB; a `list23.3` alatt a lemezkvóta egyszer betelt.

### 2.3 Az `agy` telepítőjének zaja

- A minta (`prompts/ci/pipelines/github-pr-round-antigravity.example.yml:111–114`) és a recept (`docs/{hu,en}/centralized-ci.md:695`) a telepítőt közvetlenül futtatja: `curl -fsSL https://antigravity.google/cli/install.sh | bash`.
- Mérve (a demo `38607666106` futásának naplója, 2026-10-14): a telepítő 8 sort ír `ERROR: logging before google.Init: I1014 …` alakban — mind INFO-sor (`I`), a tartalmuk sikert jelent (PATH beállítva). Az előtagot a Go `glog` könyvtára írja, ha a program a beállítása előtt naplóz; kapcsolóval nem némítható. Az `agy -p` futás közben ilyen sor nem volt (a napló többi része `stream-json`).

### 2.4 A demo futása: a formátum-kapu késve szól

- A demo (`alespec-demo`, `38607666106`, a keret a mai `main`-ről): a `CE-PRE` minden sora zöld, a Sonaré is (`✓ Sonar (CI remote): elérhető` — a `list23.3` új útja élesben átment). Utána a `CE5` elindította a fizetős ágenst (Gemini, ~5 perc), és az első lépésében a `main-ahead-check.py` megállt: *„a `conventions.md` régi formátumú … (`2`, a mai: `3`)”* → `VERDICT: INCOMPLETE`, `exit 2`, piros pipa, PR-komment.
- A `CE-PRE` a formátum-jelölőt nem nézi (`grep -n 'format\|main-ahead-check' prompts/ci/ci-run-review-merge.sh` — 0 találat); a jelölőt csak a fázis belépője (`main-ahead-check.py` `format_gate`, `:283`) méri, az ágens első lépésében.
- A demo `conventions.md`-je a mezőneveket kézzel már az új alakra írta, a jelölő `2` maradt — a Felhasználó teendője a demóban: `/as-project-setup frissítés` (a `list23.3` `D18`-a), és a workflow `agy`-lépése a 2.3 szerint.

### 2.5 A dev-teszt riport-kapuja (issue #8)

A jelentés a `6566622`-ről (`improve-list23`) szól; azóta a `report-gate-check.py` nem változott, a `09` skillt csak a `8760f44` (`LS1` közös blokk, formai) érintette (`git log 6566622..main`). **A hiba a mai `main`-en is fennáll:**

- **A kapu fázistól független táblát kér.** A `report-gate-check.py` a `## Teszt-riportolás` tábla minden sorát számon kéri (`main()`, a `rows` ciklusa), ha a mappa fázisa a `Riport-fázisok` mezőben áll (`phase_of`, `:209`; `rg_not_report_phase`); a `parse_rows` (`:161`) a kategória (szabad szöveg), az eszköz, a parancs és az artefaktum oszlopát olvassa, a futtatási kategóriákhoz nincs köze. A `00` sablonjának sorai (`prompts/lang/hu/00-project-setup.md:278–283`): `E2E`, `Unit / integrációs`, `Lefedettség`, `Alkalmazás-oldali audit / REST kérés-válasz` — szabad szöveg, nem a `Teszt-futtatás` szótárának azonosítói (`unit`, `rest-e2e`, `ui`, …, `:302`).
- **A dev-teszt kevesebbet futtat.** A `09` 3/d (`prompts/skills-hu/09-merge-deploy-test.md:228–248`) teljes flow-ban a plan `dev-test` sorait és a projekt-tábla állandó `dev-test` készletét, quick-flow-ban a `spec-plan.md` `Dev-teszt kategóriák` mezőjének kategóriáit futtatja (`--only`). Egy távoli, szűk kategória unit-, coverage- és REST audit-riportot nem állít elő — a teljes flow-ban sem, ezért a hiba nem csak a quick-flow-é. A `03b` (`prompts/skills-hu/03b-write-test-plan.md:386`) és a `00` (`prompts/lang/hu/00-project-setup.md:213`, `:272`) is azt írja, hogy a `dev-test` sorok „riport-készletét a `Riport-fázisok` mező `dev-test` értéke kéri számon” — a teljes készletet.
- **A futás rögzíti, mi futott.** A `run-tests.py` a kör mappájába írt `results.json`-ban kategóriánként rögzíti a futást (`results[]`: `kategoria`, `status` — `PASS` · `FAIL` · `ENV` · `NOT_RUN`; `:1775`). A kapu ezt ma csak a frissesség-padlóhoz (`started_at`, TR7) olvassa.
- **A bukás szövege másolást kér.** `rg_failed_todo` (`prompts/lang/status-keys.json:1221`, `:3915`): *„…és másold az artefaktumot ebbe a kör-mappába”*. A frissesség-padló a fájl `mtime`-ját nézi (`check_artifact`, `:288`), így a kimásolt régi riport frissnek látszik — a jelentés cycle-A esete (a `dev-test/unit/index.html` bájtra azonos a `validate/round-02`-ével).
- **Ha egy sor sem kötelező**, a kapu `exit 2`-vel (`rg_all_empty`, használati hiba) áll meg — egy csak távoli kategóriát futtató dev-teszt után ez is hamis bukás lenne.
- **A kapunak nincs T0-esete** (`grep -n 'report-gate' tests/lib/*.py` — 0 találat).
- **A formátum-jelölő:** `doc_parsers.CONVENTIONS_FORMAT = 3` (`prompts/scripts/doc_parsers.py:1291`), a `main-ahead-check.py` formátum-kapuja innen olvas (`:287`), a `00` sablonja `3`-at ír (`prompts/lang/hu/00-project-setup.md:17`), a T0 is (`tests/lib/t0scripts.py:28`, `:1078`). A 12 kiinduló állapot (24 bundle, `tests/states/after-00` … `after-09`, `after-qf`) `conventions.md`-je `3`-as jelölőjű, a `list23.3` `L23.3-D20` gépi átírása óta.
- **A `09` integrációs frissítése** (2. lépés, `:129–153`): ha a fő ág forráskódot vagy tesztet hozott, a skill visszaküld a `07`-re (teljes validálás az egyesített állapoton); ha nem mozdult, a `07` köre érvényes. Az issue (c) javaslatának tartalma tehát megvan; ami hiányzik: a `09` kimenete és a `deploy-log.md` nem mondja meg, melyik ág futott. A „központi CI/CD, PR nélkül” utat az issue nyitott kérdésként veti fel; a keret ezt a kombinációt elutasítja (`SDD mode: centralized` + `PR submission: no`, `prompts/lang/hu/00-project-setup.md:147`) — nincs mit eldönteni.
- **Az issue `05` / `as-validate-quick-flow` sora** (a `Dev-teszt kategóriák` és a `Riport-fázisok` ellentmondásának jelzése): a kategória-kötéssel (Q2) az ellentmondás megszűnik, külön ellenőrzés nem kell.

### 2.6 A PR nyitása és a `gh` belépés

- Az `as-create-pr` (`prompts/skills-hu/09a-create-pr.md:116`) a PR-t `gh pr create`-tel nyitja (GitHub), a felküldés (`:111–114`) a git saját hitelesítésével megy. Az előfeltételei (`:44–62`: a ciklus, a `conventions.md`, a topológia, a munkafa, a státusz-, a review- és a doc-sync kapu) a `gh` belépést nem nézik: egy belépés nélküli gépen a skill a doc-sync próbát, a fő ág behozását és a felküldést elvégzi, és csak a 3.2 lépésben bukik el.
- A `conventions.md` merge-szakaszának GitHub-próbája (`gh auth status` + `gh repo view`, `prompts/lang/hu/00-project-setup.md:113`) csak a `00`-ban fut.
- Mérve (2026-10-14, a Felhasználó gépe): a `gh` a `GITHUB_TOKEN` környezeti változó tokenjét használta (egy másik fiók, a demo repóját nem látja); a `gh auth login` ezt a változót nem írja felül (*„The value of the GITHUB_TOKEN environment variable is being used for authentication…”*). A Felhasználó a változót kivette, és `gh auth login`-nal belépett — a PR nyitása ezzel megy, külön token nélkül.

### 2.7 Az `SDD mode` két helyen dől el

- **A telepítő** megkérdezi (`install.sh:447–475`, „2/c. lépés: Hogyan zárul egy ciklus?”; flaggel `--sdd-mode`): `centralized` válasznál létrehozza a `.ci/` mappát a bedrótozott CI-ágenssel (`prompts/scripts/install-helper.py:313–323`), `isolated` válasznál nem. A választás mezőként sehova nem kerül (`install.sh:59–65`: ami telepítéskor dől el, az nem futásidejű mező); a projektben a `.ci/` megléte őrzi.
- **A `00`** a T03-ban **újra megkérdezi** (`prompts/lang/hu/00-project-setup.md:433`, `#RM8-review-merge-kerdes`, (b) rész; `prompts/skills-hu/00-project-setup.md:88`, `:107`), és a válasz a `conventions.md` `SDD mode` mezőjébe kerül (`isolated | centralized | undecided`, `prompts/lang/hu/00-project-setup.md:125`). A kettőt csak a lezáráskor veti össze (`prompts/skills-hu/00-project-setup.md:234–237`): `centralized` mező `.ci/` nélkül → STOP, újratelepítés; `isolated` mező `.ci/`-vel → csak figyelmeztetés.
- **A mező hatása:** a ciklusvég skilljét nem ez, hanem a `PR submission` dönti el (`:128–130`); a doksi ki is mondja: *„Az `SDD mode` mező LEÍRÓ, nem vezérlő”* (`docs/hu/centralized-ci.md:26`). Olvassa: a `sonar_common.py` (`centralized` mellett kötelező a `Sonar mode in CI`), a `00` T05-kérdése és a CI-ágens próbája (`--selftest`), a `worktree-setup.py` (`:75`), az `undecided` mezők listája (`prompts/scripts/doc_parsers.py:1226`).
- **A következmény:** ugyanaz a döntés kétszer, két helyen; a kettő eltérhet, és az eltérés csak a `00` végén derül ki (izolált irányban csak figyelmeztetés).

### 2.8 A `ci-run-review-merge.sh` paramétereinek leírása

- **A script** (`prompts/ci/ci-run-review-merge.sh`): kapcsolók `--cycle <út>` (alapból a PR diffjéből oldódik fel, a `ci-run-skill.sh --resolve-cycle`-lal, `:576–580`), `--dry-run`, `--local`, `-h|--help` (`:1222–1227`; a `usage`, `:159–170`). A fejléc „KÖRNYEZETI VÁLTOZÓK” blokkja (`:89–110`) és a kód ezeket olvassa: `AS_BASE_REF`, `AS_HEAD_REF`, `AS_HEAD_SHA`, `AS_PR_ID` (Azure-on kötelező), `AS_PR_FROM_FORK`, `AS_PROVIDER` (alapból a futtató környezetéből: `GITHUB_ACTIONS`, `GITHUB_EVENT_PATH`, `SYSTEM_PULLREQUEST_ISFORK` …), `AS_PROJECT_ROOT`, `AS_SCRIPTS_DIR`, `AS_CONVENTIONS` (alap `conventions.md`), `AS_PYTHON` (alap `python3`), `AS_VALIDATE_TIMEOUT` (alap 10800), `AS_MERGE_WAIT` (alap 60), `AS_CI_GIT_NAME` / `AS_CI_GIT_EMAIL` (alap `alespec CI` / `alespec-ci@users.noreply.github.com`, `:130–135`), `AS_SONAR_SCAN_CMD`, `AS_SONAR_SCOPE` (a belépő állítja), `AS_ENV_FROM_FILES` (belső); titkok: `GH_TOKEN` / `GITHUB_TOKEN`, `SYSTEM_ACCESSTOKEN`, az ágens kulcsa (`ANTHROPIC_API_KEY`, `CLAUDE_CODE_OAUTH_TOKEN`, `GEMINI_API_KEY` …), a `Notification secret (env var)` által megnevezett változó, `SONAR_TOKEN`; a Sonar CI-adatai `SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION`. A `ci-run-skill.sh` (amit a belépő hív) az `AS_CI_ALLOWED_COMMANDS`-t olvassa.
- **A doksi** (`docs/en/centralized-ci.md`, a hu ugyanígy): a hívás sora és a kilépő kódok (`:107–117`), a lépések táblája (`:119–`), a titkok táblája (`:316–321`), a `--local` táblája (`:331–339`), a futtatási példák (`:410–`). **Egy helyen, teljes referenciaként nincs meg:** a kapcsolók jelentése csak a `usage` szövegében áll; a változók szétszórva, a legtöbb csak egy példában. Mérve (`grep -c`, en / hu azonos): `AS_CONVENTIONS`, `AS_PYTHON`, `AS_PROJECT_ROOT`, `AS_SONAR_SCOPE`, `SONAR_ORGANIZATION` — 0 találat; `AS_SCRIPTS_DIR`, `AS_MERGE_WAIT`, `AS_SONAR_SCAN_CMD` — 1; az alapértékek és az automatikus felismerés forrásai (GitHub / Azure) sehol nincsenek összegyűjtve.
- **Az ábra:** a szakaszban egy áttekintő `flowchart` áll (`docs/en/centralized-ci.md:140–197`, a hu ugyanígy): négy szakasz (① előkészítés: `CE1–CE2`, `CE9` · ② a fő ág behozása · ③ validálás · ④ lezárás) és a `CE-FAIL`. **Nincs rajta:** a `CE-PRE` (az előfeltételek — a leggyakoribb megállás, és a `P3` bővíti), a `--dry-run` kilépése a `CE-PRE` után, a `--local` ága (a bejelentkezések átvétele, a két helyi őr), a ciklus és a cél-ág feloldása (`resolve_cycle`, `BASE`), a forkos PR (`detect_fork`, javítás nélkül), a validálás belseje (a kihagyás döntése, `ci-run-skill.sh as-validate` időkorláttal, az írás-hatókör kapu, a `ds22` kapu, a próba-telepítés hookjának kódjai), a CE6 titok-próbája (`secrets-check.py`) és a „közben továbblépett forrás-ág” kilépése, a megszakítás (`on_term`). A főfolyamat sorrendje a kódban: `main()` (`prompts/ci/ci-run-review-merge.sh:1220–`): `load_secrets` → `ce1_workspace` → `ce2_install` → a cél-ág → `resolve_cycle` → `detect_fork` → `ce_pre` → (`--dry-run`: terv, `exit 0`) → `CE9` → `ce4_merge_base` → `ce4b_version_bump` → `ce5_validate` → CE6 → CE7 → CE7/b → CE8.
- **A két másik CI-script** (a `prompts/ci/` mappa harmadik és negyedik fájlja; a `pipelines/` minták nem scriptek):
  - **`ci-run-skill.sh`** (941 sor) — a központosított SDD adaptere: `<skill-név> [<ciklus-útvonal>] [--folder <mappa>] [--no-fix]`, `--resolve-cycle`, `--agent`, `--scripts-dir`, `--selftest`, `-h` (`:2–10`, `main()` `:837–`). A főfolyamat: a mód-kapcsolók korai kilépése → a ciklus (megadva, vagy a PR diffjéből) → a skill feloldása (`as-validate` → a ciklus típusa szerint `as-validate` / `as-validate-quick-flow`; a `--folder` / `--no-fix` csak a validálásnak) → a bedrótozott ágens és a parancsa (`agent_command_for`, a `CI agent command` felülbírálással) → az `antigravity` előkészítése (`agy_prepare`) → a git-identitás → a kérdés-fájlok pillanatképe → az ágens futása (`AS_CI_RUN=1`; a kilépő kód „nem verdikt”) → a kapuk (`run_gates`: `report-gate-check.py`, `validate-gate-check.py`) → `exit 0` / `1` / `2`. Változók: `AS_BASE_REF`, `AS_HEAD_REF`, `AS_PROJECT_ROOT`, `AS_SCRIPTS_DIR`, `AS_CONVENTIONS`, `AS_PYTHON`, `AS_CI_GIT_NAME`, `AS_CI_GIT_EMAIL`, `AS_CI_ALLOWED_COMMANDS`, `AS_CI_ALLOWED_TOOLS`, az ágens kulcsai (`ANTHROPIC_API_KEY`, `CURSOR_API_KEY`, `GEMINI_API_KEY` …). A doksiban: egy példa-blokk (`docs/en/centralized-ci.md:497–501`), az eszköz-engedélyek és az `agy` bekezdései (`:216–218`, `:325`); a `--agent`, a `--scripts-dir` és a `--no-fix` 0 találat.
  - **`ci-status.sh`** (323 sor) — a gépi pipa: `<success|failure|pending> [--url] [--sha] [--description] [--only-if-missing]`, `--query [--sha]`, `-h` (`:2–6`, `main()` `:256–`). A főfolyamat: az argumentumok → a szolgáltató (`AS_PROVIDER`, különben `TF_BUILD` → azure, `GITHUB_ACTIONS` → github, végül `gh` + token) → a hozzáférés próbája (`gh_ready` / `az_ready`) → a cél-SHA (`--sha`, különben `AS_HEAD_SHA`, …) → `--query`: kiírja az állapotot · `--only-if-missing`: ha már van `success` / `failure`, nem ír → az alapértelmezett futás-URL és leírás → a státusz írása (`gh_post` / `az_post`; a kontextus `alespec/review-and-test-runner`). Változók: `AS_PROVIDER`, `AS_PR_ID` (Azure), `AS_HEAD_REF`, `AS_PROJECT_ROOT`, `AS_SCRIPTS_DIR`, `AS_PYTHON`, `GH_TOKEN` / `GITHUB_TOKEN`, `SYSTEM_ACCESSTOKEN`. Az Azure-ág a fejléc szerint még nem futott valódi szervezet ellen (`:44–46`). A doksiban: példák (`:493–494`, `:555`, `:593`), a CE7 csomópontja és a hibatábla egy sora (`:753`).
- A `docs-tree-check.py` `DG10`-e csak az egyik irányt őrzi (minden a doksiban említett kapcsoló és `AS_*` változó létezik a scriptekben), a teljességet nem.

## 3. Döntések

- **`L23.4-D1` — a `list23.3` dokumentációja a `list23.3` 9. szakasza szerint**, mindkét nyelven, újramérve (2.1): a két mező, a CI-mező három értéke, hogy a CI paraméterei a CI-platformon élnek (GitHub-recept: `vars.*` + `secrets.SONAR_TOKEN`), a futás effektív módja (a `--local` kör a ciklus-mezőt követi), a helyőrzős `sonar` sor, a PR-elemzés, a SonarCloud automatikus elemzésének kikapcsolása egy mondatban, az Azure egy mondata (`L23.3-D17`); az `upgrade.md` `frissítés` sora a `3`-as és a `4`-es jelölővel (a `4`: a riport-tábla futtatási kategóriái, `D8`); a doksi minden jelölő-példája `4`. A felhasználói doksiban szabály-azonosító nem áll (`DG12`). (A Felhasználó, 2026-10-14.)
- **`L23.4-D2` — a meta-prompt** a scriptek és a `00` sorában `list23.3` bejegyzést kap, „A promptok aktuális állapota” a `list23.3` és a `list23.4` bekezdését.
- **`L23.4-D3` — a `list23.3` elmaradt próbái mechanikusak, token nélkül** (a Felhasználó, 2026-10-14): a T0 referencia-jegyzéke `--level 0 --accept`-tel, a Naplóban megindokolva (a `list23.3` P1–P5 és e kör scriptjei); a `T0/states/*` újramérve; a quick-flow mérete mindkét nyelven (≤ 445); a záró teszt T0 + T1 + T1′. T2, T3 és élő PR-kör nincs.
- **`L23.4-D4` — az `agy` telepítője csendben fut, bukáskor beszél:** a minta lépése és a recept a telepítő kimenetét a `$RUNNER_TEMP/agy-install.log`-ba írja (`set -o pipefail`), bukáskor kiírja és `exit 1`; siker után egy `agy --version` sor igazolja a CLI-t. A recept (`centralized-ci.md`) ugyanígy, mindkét nyelven. A futás közbeni `agy` kimenet nem változik (2.3: ott nincs ilyen sor).
- **`L23.4-D5` — a `CE-PRE` a formátum-jelölőt is nézi** (lezárta: Q1): a többi előfeltétel mellett a `main-ahead-check.py` formátum-kapuját hívja (`--skill as-validate`, a `conventions.md`-re); régi vagy hiányzó jelölőnél `✗` sor a kapu szövegével (benne a `/as-project-setup frissítés` parancs), `bad=1` → `exit 2`, az ágens nem indul. A szöveg a meglévő `mac_old_format` kulcsból jön (nincs új szöveg a táblában, ha a kimenet egy az egyben átvehető); a `--local` kör ugyanígy. T0-eset: a `2`-es jelölőjű projekten a `ci-run-review-merge.sh --dry-run` (és `--local --dry-run`) a `CE-PRE`-ben áll meg a `frissítés` paranccsal. (A Felhasználó, 2026-10-14.)
- **`L23.4-D6` — a záró teszt token nélküli** (T0 + T1 + T1′); a `can-merge` `--auto` feltételét a Felhasználó oldja fel, mint a `list23.2`-ben (a Felhasználó állandó döntése, 2026-10-13; e körre kimondva 2026-10-14).
- **`L23.4-D7` — a riport-tábla sorai futtatási kategóriákhoz kötve** (lezárta: Q2; az issue #8 1. és 3. pontja): a `## Teszt-riportolás` tábla új oszlopot kap az első után — `Futtatási kategóriák` / `Run categories` (a `Teszt-futtatás` szótárának azonosítói, vesszővel; `*` = bármely kategória futása kéri). Az oszlopsorrend: `Teszt-kategória | Futtatási kategóriák | Eszköz | Riport-generáló parancs | Artefaktum a kör-mappában`. A kapu a kör mappájának `results.json`-jából veszi a lefutott kategóriákat (`status` ≠ `NOT_RUN`), és csak azoknak a soroknak az artefaktumát kéri, amelyek kategóriája ezek közé esik; a kihagyott sor egy tájékoztató sorban, okkal. Ha egyik sor sem kötelező, a kapu `exit 0`-val zár, okkal (nem `exit 2`). `results.json` nélkül (a futás bizonyítéka hiányzik) `exit 1`, a hiány okával. A szabály ugyanaz minden fázis-mappára (`implement`, `validate`, `pr-validate`, `dev-test`); a `Riport-fázisok` mező marad (melyik fázis köteles riportot adni). A `00`, a `03b` és a `09` szövege a „teljes készlet” helyett ezt írja.
- **`L23.4-D8` — a jelölő `4`, a régi tábla nem tűrt** (a „nincs visszafelé kompatibilitás” szabály): `CONVENTIONS_FORMAT = 4`; az új oszlop nélküli tábla a kapuban `exit 2` a `/as-project-setup frissítés` paranccsal. A `00` sablonja a `4`-es jelölővel és a kitöltött oszloppal; a `frissítés` ág egy új tétele egy táblában javasolja a soronkénti kategóriákat (az eszközből és az artefaktumból: unit-riport → `unit`; lefedettség → a lefedettséget adó kategória; E2E / Allure → a `ui` és a `rest-e2e*` kategóriák; REST audit-napló → a **helyi** `rest-e2e` kategóriák — távoli példány ellen nem keletkezik), egy jóváhagyással. A `CE-PRE` formátum-kapuja (`D5`) és a fázisok belépője ugyanebből a konstansból olvas — külön teendő nincs.
- **`L23.4-D9` — a kimásolt riport nem bizonyíték** (az issue 2. pontja, a gépi változat): a kapu egy mappa-artefaktumot elutasít (`MÁSOLAT`), ha **minden** fájlja bájtra azonos egy **másik fázis-mappa** (a ciklus `implement/`, `validate/round-*`, `pr-validate/round-*`, `dev-test/` mappái közül nem a vizsgált) ugyanazon artefaktumának fájljaival; egyfájlos artefaktumnál a fájl azonosságát nézi. A vizsgált mappa saját körei (`dev-test/round-NN/`) nem számítanak másolatnak (a jelentés cycle-B esete: a javító hurok saját köre). A részleges egyezés (például az Allure közös `app.js`-e) nem bukás.
- **`L23.4-D10` — a bukás szövege nem kér másolást:** az `rg_failed_todo` (hu + en) azt mondja, hogy a sor parancsát kell lefuttatni úgy, hogy a kimenete a kör mappájába kerüljön, és hogy másik kör riportját nem szabad átmásolni — a kapu elutasítja. Új kulcs a `MÁSOLAT` sorhoz és a `D7` két tájékoztató sorához (hu + en).
- **`L23.4-D11` — a `09` kimondja az integrációs frissítés eredményét** (az issue (c) pontjából a hiányzó rész): a 2. lépés ága (`nem mozdult` · `csak más ciklusok` · `visszaküldve a 07-re / 08-ra`, a behozott commit-tartománnyal) egy sorban a `deploy-log.md`-be és a záró üzenetbe kerül. A szabály maga nem változik.
- **`L23.4-D12` — a kiinduló állapotok gépi átírással** (a `L23.3-D20` mintájára, token nélkül): a 24 bundle `conventions.md`-jében a jelölő `4`, a riport-táblában az új oszlop a `D8` leképezésével; a futás és a parancs a Naplóba. Új T0-esetek (`report-gate-check/…`): csak távoli kategóriát futtató dev-teszt → zöld; egy hiányzó lefutott kategória → `exit 1`; kimásolt riport → `MÁSOLAT`; `results.json` nélkül → `exit 1`; régi tábla → `exit 2` a `frissítés` paranccsal; és a `main-ahead-check/old-format-3`.
- **`L23.4-D13` — az `as-create-pr` előfeltétele a `gh` belépés** (a Felhasználó, 2026-10-14: *„ellenőrizze, hogy be van e lépve a user gh-val, és ha nincs, akkor mondja azt hogy előbb be kell lépni, és írja ki hogy gh auth login parancsot futtassa egy új terminálba, majd ha belépett, akkor futtassa újra a create pr-t. ne bonyolítsuk jobban.”*): GitHub szolgáltatónál az előfeltételek új pontja (a `conventions.md` beolvasása után, minden más munka előtt) a `gh auth status`; nem nulla kilépő kódnál **STOP**, és a skill kiírja: előbb be kell lépni — `gh auth login` egy új terminálban —, majd belépés után a `/as-create-pr` újrafuttatása. A szöveg a `lang/09-merge.md` új horgonyában (hu + en). Más szolgáltató, a `09b`, a CI és a `00` nem változik. Nem-interaktív (CI) futásban a `GH_TOKEN` mellett a `gh auth status` zöld; ha mégsem, a meglévő CI-szabály szerint a kérdés = STOP.
- **`L23.4-D14` — az `SDD mode` a `.ci/` mappából** (a Felhasználó, 2026-10-14: *„jó amit javasolsz”*): a `00` a T03-ban nem kérdezi az üzemmódot; a projekt gyökerében álló `.ci/` mappából veszi (van → `centralized`, nincs → `isolated`), egy mondatban közli (honnan jött, és hogy más üzemmódhoz újratelepítés kell: `./install.sh … --force --sdd-mode <mód>`), és csak a `PR submission`-t kérdezi. A `#RM8-review-merge-kerdes` szövegéből a (b) rész kimarad. A mező megmarad (a Sonar-szabály, a T05 és a többi olvasó ugyanúgy olvassa); az `undecided` értéket a `00` nem írja, és a `doc_parsers.py` `UNDECIDED_FIELDS` listájából az `SDD mode` kikerül. A `frissítés` ág egy tétellel a meglévő értéket a `.ci/` szerint javasolja (eltérésnél és `undecided`-nél is), egy jóváhagyással. A lezárás két kereszt-ellenőrzése (`:234–237`) marad őrnek, ha valaki kézzel átírja a mezőt.
- **`L23.4-D15` — a három CI-script referenciája és folyamatábrája** (a Felhasználó, 2026-10-14; a `ci-status.sh` és a `ci-run-skill.sh` kiterjesztése: *„a többi ci script-nek is legyen ugyan ilyen leírása”*): a `docs/{hu,en}/centralized-ci.md` „How `ci-run-review-merge.sh` works inside” szakaszában, a hívás sora után egy új alszakasz: **„Parameters and environment variables”** / **„Paraméterek és környezeti változók”**. (1) A kapcsolók táblája (`--cycle`, `--dry-run`, `--local`, `-h`): mit csinál, alapérték (a `--cycle` nélkül a PR diffjéből), példa. (2) A változók táblája csoportonként — *a PR azonosítása* (`AS_BASE_REF`, `AS_HEAD_REF`, `AS_HEAD_SHA`, `AS_PR_ID`, `AS_PR_FROM_FORK`, `AS_PROVIDER`), *titkok* (a meglévő titok-táblára hivatkozva), *Sonar* (`SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION`, `SONAR_TOKEN`, `AS_SONAR_SCAN_CMD`), *az ágens* (`AS_CI_ALLOWED_COMMANDS`, a kulcsok), *felülbírálások* (`AS_PROJECT_ROOT`, `AS_SCRIPTS_DIR`, `AS_CONVENTIONS`, `AS_PYTHON`, `AS_VALIDATE_TIMEOUT`, `AS_MERGE_WAIT`, `AS_CI_GIT_NAME`, `AS_CI_GIT_EMAIL`) —, oszlopai: a változó, mire való, kötelező-e, alapérték, honnan jön alapból (GitHub / Azure / `--local`); a belső változó (`AS_SONAR_SCOPE`, `AS_ENV_FROM_FILES`) egy mondatban: a belépő állítja, kézzel nem kell. A meglévő szétszórt táblák maradnak, a referencia rájuk hivatkozik (nem másolja át a titkok és a `--local` tábláját). A script fejléc-blokkja (`:89–110`) a referencia alapja; ahol a kettő eltér, a kód dönt. Az értékek a végrehajtás végi állapotot írják (a `P2`–`P6` után). **Külön, részletes folyamatábra** (a Felhasználó, 2026-10-14: *„legyen egy külön folyamat ábra, hogy belül mit csinál”*): ugyanebben a szakaszban, az áttekintő ábra után egy második `mermaid` `flowchart` — **„Step by step”** / **„Lépésről lépésre”** —, a `main()` sorrendjében: a belépés (a kapcsolók, `load_secrets`, a `--local` ága), `CE1`–`CE2`, a cél-ág és a ciklus feloldása, a fork felismerése, a `CE-PRE` ellenőrzései egyenként (a változók neve, a formátum-jelölő — `D5` —, push-próba, értesítés-próba, a statikus lista, a Sonar a futás effektív módja szerint, a próba-telepítés hookja, az `undecided` mező), a `--dry-run` kilépése, `CE9`, `CE4` / `CE4/b`, a `CE5` belseje (kihagyás · `ci-run-skill.sh as-validate` időkorláttal, forkon javítás nélkül · írás-hatókör kapu · javítás után `ds22` · a hook kódjai `1`/`3`/`4`), `CE6` (titok-próba, push, a továbblépett forrás-ág), `CE7`, `CE7/b`, `CE8`, és minden megállás a `CE-FAIL`-be, a kilépő kóddal. A csomópontokon a lépés-kód és a hívott script neve; a színek a meglévő ábráé (`step` · `agent` · `gate` · `fail` · `out`). Az áttekintő ábra `① előkészítés` dobozába a `CE-PRE` is bekerül (ma hiányzik). Mindkét nyelven; a csomópontok szövege a nyelvé, a lépés-kódok és a scriptnevek azonosak. **Ugyanígy a másik kettő:** a `ci-run-review-merge.sh` szakasza után két új, azonos felépítésű szakasz — „How `ci-run-skill.sh` works inside” / „A `ci-run-skill.sh` belső működése” és „How `ci-status.sh` works inside” / „A `ci-status.sh` belső működése” —, mindegyikben: egy mondat a szerepéről (ki hívja, mikor), a hívás alakjai és a kilépő kódok, a „Parameters and environment variables” táblái (a kapcsolók és a módok; a változók a fenti csoportokban és oszlopokkal, a közös változóknál a `ci-run-review-merge.sh` táblájára hivatkozva), és egy részletes folyamatábra a `main()` sorrendjében (2.8). A `ci-status.sh` táblája kimondja, hogy az Azure-ág még nem futott valódi szervezet ellen. A három szakasz egy rövid bevezetővel kezdődik: melyik script mit csinál, és melyik hívja a másikat (a pipeline → `ci-run-review-merge.sh` → `ci-run-skill.sh` és `ci-status.sh`; a pipeline `always()` ága → `ci-status.sh`).

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| Q1 | A `CE-PRE` nézze-e a `conventions.md` formátum-jelölőjét (a `main-ahead-check.py` formátum-kapujával, `--skill as-validate`), hogy a régi formátum a drága ágens-futás **előtt** álljon meg (2.4)? (a) igen, a `CE-PRE`-ben, egy T0-esettel; (b) nem, maradjon a fázis belépőjében | lezárva | (a) igen (a Felhasználó, 2026-10-14) → `L23.4-D5`, `P3`, `E4` |
| Q2 | Hogyan tudja meg a riport-kapu, mely artefaktumokat kérheti egy kör mappájában (issue #8)? (a) a riport-tábla sorai futtatási kategóriákhoz kötve, a kapu a `results.json` szerint csak a lefutott kategóriákét kéri; (b) `Fázisok` oszlop (`validate` / `dev-test`), ahogy az issue javasolja; (c) külön körbe | lezárva | (a) kategória-oszlop (a Felhasználó, 2026-10-14) → `L23.4-D7`–`D9`, `P4`, `E7`–`E9` |

## 5. Végrehajtási csomagok

- **P1 — dokumentáció** (`D1`, `D2`): a 9. szakasz minden sora, mindkét nyelven; a meta-prompt sorai és a `list23.3` bekezdése.
- **P2 — az `agy` telepítője** (`D4`): `prompts/ci/pipelines/github-pr-round-antigravity.example.yml`, `docs/{hu,en}/centralized-ci.md` (16. recept).
- **P3 — a CI-belépő formátum-kapuja** (`D5`): `prompts/ci/ci-run-review-merge.sh` `CE-PRE`, a `ui` kulcsok (hu + en), T0-eset (a `ci-run-review-merge/ce-pre-sonar` mintájára).
- **P4 — a riport-kapu a futtatási kategóriákhoz kötve** (`D7`–`D12`): `prompts/scripts/report-gate-check.py` (az új oszlop, a `results.json` kategóriái, a `MÁSOLAT`-próba, az `exit 0` / `exit 1` új esetei, a régi tábla `exit 2`-je, a docstring); `prompts/scripts/doc_parsers.py` (`CONVENTIONS_FORMAT = 4`); `prompts/lang/status-keys.json` (`rg_failed_todo` és az új kulcsok, hu + en); a `00` sablonja és a skillje (hu + en: a jelölő `4`, az oszlop, a TR6 bekezdése, a `frissítés` új tétele, a deploy-szakasz `:213` mondata); a `03b` (hu + en, `:386`); a `09` (hu + en: 3/d–3/e, a 2. lépés bizonyíték-sora); a `07` és a `validate-round` közös blokk, ahol a „teljes készlet” áll (grep a végrehajtáskor); a T0 új esetei (`tests/lib/t0scripts.py`, a két `MARKER` `4`-re), a `t3cases.py` jelölő-ellenőrzései; a 24 bundle gépi átírása (`D12`); a doksi (9. szakasz, `D7`–`D11` sorai).
- **P5 — a `gh` belépés próbája a PR előtt** (`D13`): `prompts/skills-{hu,en}/09a-create-pr.md` (az előfeltételek új pontja), `prompts/lang/{hu,en}/09-merge.md` (a megállás szövege, új horgony); a doksi (9. szakasz, `D13` sorai).
- **P6 — az `SDD mode` a `.ci/` mappából** (`D14`): `prompts/skills-{hu,en}/00-project-setup.md` (a T03 sora és bekezdése, a `frissítés` új tétele), `prompts/lang/{hu,en}/00-project-setup.md` (a `#RM8-review-merge-kerdes` szövege, a mező sablon-sora), `prompts/scripts/doc_parsers.py` (`UNDECIDED_FIELDS`); a T3 válaszlapja (`tests/answers/00-project-setup.{hu,en}.md`: a T03 `SDD mode` válasza kikerül — a T3 ebben a körben nem fut, a lap a következő teljes futásra igazodik); a doksi (9. szakasz, `D14` sorai).
- **P7 — a három CI-script referenciája és részletes folyamatábrája** (`D15`): `docs/{hu,en}/centralized-ci.md` — a `ci-run-review-merge.sh` szakaszában az új alszakasz, a második ábra, az áttekintő ábrába a `CE-PRE`; két új szakasz a `ci-run-skill.sh`-nak és a `ci-status.sh`-nak; mindkét nyelven. A `P2`–`P6` után, hogy a végleges kapcsolókat és változókat írja.
- **P8 — a mechanikus próbák** (`D3`): a referencia-jegyzék elfogadása, a `T0/states/*` újramérése, a quick-flow mérete; a Naplóba a számok; a meta-prompt `list23.4` bekezdése.

## 6. Elfogadási próbák

- **E1** — a régi mezőnevek söprése (`git grep -P 'Sonar mode(?! in)|Sonar in CI'`) a `docs/`-ban, a nyitólapokon és az `ale-spec-directory-structure.md`-ben üres, kivéve a régi alakot kimondottan leíró mondatot (az `upgrade.md` / a hibatábla, ha ilyen marad, a Naplóban megnevezve).
- **E2** — `docs-tree-check.py`, `product-text-check.py --check`, `lang-parity-check.py` (alap + `--strict`), `improvement-status.py --check` zöld.
- **E3** — a minta-pipeline YAML-ként érvényes; a telepítő lépése `set -o pipefail`-lel, naplófájlba, bukáskor kiírva.
- **E4** — a régi (`2`-es és `3`-as) jelölőjű `conventions.md`-vel a `ci-run-review-merge.sh --dry-run` a `CE-PRE`-ben áll meg, a `/as-project-setup frissítés` paranccsal, `exit 2` — az ágens nem indul.
- **E5** — `--level 0 --accept` után a T0 zöld (a `T0/states/*` is); a telepített `as-quick-flow` ≤ 445 sor mindkét nyelven.
- **E6** — a záró teszt (T0 + T1 + T1′) zöld.
- **E7** — a hiba reprodukálása (a jelentés cycle-C esete, T0-ban): a `Riport-fázisok: validate, dev-test` projekt `dev-test/` mappájában csak egy távoli kategória futott (`results.json`), unit- és coverage-artefaktum nincs → a kapu `exit 0`, a kihagyott sorok okkal; ugyanez a mai `main`-en `exit 1` (a próba a régi viselkedést is rögzíti a Naplóban).
- **E8** — a `validate/round-02` unit-riportjának másolata a `dev-test/` mappában → `MÁSOLAT`, `exit 1`; a `dev-test/round-03/` saját köréből a mappa tetejére került azonos fájl nem bukás.
- **E9** — a régi (oszlop nélküli, `3`-as jelölőjű) `conventions.md`-vel a kapu és a fázis-belépő `exit 2`-vel áll meg, a `/as-project-setup frissítés` paranccsal; a `CE-PRE` ugyanígy (`E4` a `3`-as jelölőre).
- **E10** — `git grep -n 'másold az artefaktumot\|copy the artifact'` a `prompts/`-ban üres; a `09` (hu + en) 2. lépése a bizonyíték-sort írja elő.
- **E11** — a telepített `as-create-pr` (hu + en, mind az öt platform) előfeltételei között a `gh auth status` próba áll, a `gh auth login` paranccsal és az újrafuttatás teendőjével; a doc-sync próba, a behozás és a felküldés utána jön.
- **E12** — a telepített `00` (hu + en) T03-a az `SDD mode`-ot nem kérdezi, a `.ci/` mappából írja; a `#RM8-review-merge-kerdes` (b) része nincs; `doc_parsers.UNDECIDED_FIELDS` az `SDD mode`-ot nem sorolja; `git grep -n 'izolált SDD), vagy a PR triggereli'` a `prompts/`-ban üres.
- **E13** — a referencia teljes, mindhárom scriptre: a script által olvasott minden `AS_*`, `SONAR_*`, titok- és ágenskulcs-változó (`grep -oE '\$\{?(AS_[A-Z_]+|SONAR_[A-Z_]+|GH_TOKEN|GITHUB_TOKEN|SYSTEM_ACCESSTOKEN|[A-Z]+_API_KEY|CLAUDE_CODE_OAUTH_TOKEN)' prompts/ci/*.sh`) és minden kapcsoló szerepel a saját szakaszában, mindkét nyelven (egyszeri grep-összevetés, a Naplóba); a részletes ábrák a saját `main()`-jük minden lépését egy csomópontként mutatják (a `ci-run-review-merge.sh`-nál `ce1_workspace` … `ce8_merge`, `ce_pre`, `ce_fail`), és mindkét nyelven ugyanannyi csomópontja van (a lépés-kódok listája egyezik); az ábrák a `mermaid` renderelőben hibátlanok (`npx -y @mermaid-js/mermaid-cli` vagy a GitHub-előnézet); `docs-tree-check.py` zöld.

### 6.1 Tesztelés

**Csak mechanikus, token nélküli próba** (`L23.4-D3`, `L23.4-D6`, a Felhasználó döntése): `python3 tests/run-framework-test.py --type full --level 0 --level 1 --level 1p --plan improvements/improvement-cycles/improve-list23.4.md` (T0 + T1 + T1′, ~10 perc, LLM-hívás nélkül). A T2 és a T3 nem fut — a `--auto --dry-run` számolt hatóköre (2026-10-14, a felvételi tervvel 1164 eset, ~38 perc; az issue #8 bővítése után 1164 eset, ~54 perc a 12 frissítendő állapottal) a teljes mátrix, T2/T3-mal („26 skill érintett (≥ 33%) → teljes mátrix”, a `status-keys.json` miatt) —, de a kör a token nélküli részhalmazt futtatja; ez `dev` futás, a `can-merge` feltételét a Felhasználó oldja fel. **A kiinduló állapotok mind frissítendők** (2.5, `D12`): a jelölő `4` és a riport-tábla új oszlopa a 24 bundle `conventions.md`-jében, gépi átírással, token nélkül; utána a `T0/states/*` a mai kapukon méri őket. A riport-kapu új T0-esetei (`D12`) a `P4`-ben készülnek, és a záró teszt T0-szintje futtatja őket. Felmentett `skip` nincs. A bukott esetek munkamappáit (`/tmp/alespec-ft-*`) a futás után törölni kell (2.2).

```framework-test
type: auto
paths:
  - prompts/ci/ci-run-review-merge.sh
  - prompts/ci/pipelines/github-pr-round-antigravity.example.yml
  - prompts/lang/status-keys.json
  - tests/lib/t0scripts.py
  - tests/golden/manifest.txt
  - docs/hu/centralized-ci.md
  - docs/en/centralized-ci.md
  - docs/hu/conventions.md
  - docs/en/conventions.md
  - docs/hu/quality-gates.md
  - docs/en/quality-gates.md
  - docs/hu/upgrade.md
  - docs/en/upgrade.md
  - ale-spec-directory-structure.md
  - improvements/meta-improve-prompts.md
  - prompts/scripts/report-gate-check.py
  - prompts/scripts/doc_parsers.py
  - prompts/lang/hu/00-project-setup.md
  - prompts/lang/en/00-project-setup.md
  - prompts/skills-hu/00-project-setup.md
  - prompts/skills-en/00-project-setup.md
  - prompts/skills-hu/03b-write-test-plan.md
  - prompts/skills-en/03b-write-test-plan.md
  - prompts/skills-hu/09-merge-deploy-test.md
  - prompts/skills-en/09-merge-deploy-test.md
  - prompts/skills-hu/09a-create-pr.md
  - prompts/skills-en/09a-create-pr.md
  - prompts/lang/hu/09-merge.md
  - prompts/lang/en/09-merge.md
  - tests/answers
  - tests/lib/t3cases.py
  - tests/states
  - docs/hu/cycle-artifacts.md
  - docs/en/cycle-artifacts.md
  - docs/hu/self-healing-loops.md
  - docs/en/self-healing-loops.md
  - docs/hu/troubleshooting.md
  - docs/en/troubleshooting.md
extra: []
skip_exemptions: []
refresh_states:
  - after-00
  - after-01
  - after-02
  - after-03a
  - after-03b
  - after-04
  - after-05
  - after-06
  - after-07
  - after-08
  - after-09
  - after-qf
```

## 7. Napló

- 2026-10-14 — a kör felvéve a Felhasználó kérésére, a `list23.3` beolvasztása után (`dd39e51`); a sorszám `23.4` a Felhasználó döntése. Mérve: a régi mezőnevek lábnyoma a doksiban (2.1), az `agy` telepítőjének sorai a demo naplójában (2.3), és egy új lelet: a demo PR-köre a `CE-PRE` után, a fizetős ágens első lépésében állt meg a régi formátum-jelölőn (2.4) → Q1.
- 2026-10-14 — Q1 lezárva: (a) a `CE-PRE` nézi a formátum-jelölőt → `D5`, `P3`.
- 2026-10-14 — **bővítés az issue #8-cal** (a Felhasználó kérésére): mérve a mai `main`-en (2.5) — a hiba fennáll (a kapu fázistól és futástól független táblát kér; a bukás szövege másolást kér; a másolatot a frissesség-padló nem fogja meg; nincs T0-eset). Q2 lezárva: (a) kategória-oszlop → `D7`–`D12`, `P4` (új), a régi `P4` → `P5`. A jelentés javaslataiból kimarad: a `Fázisok` oszlop, a `spec-plan` külön ellentmondás-ellenőrzése, a „központi pipeline PR nélkül” út, a `09` újratesztelési szabálya (1., „Nincs benne”).
- 2026-10-14 — **bővítés: a `gh` belépés próbája a PR előtt** (a Felhasználó kérésére, a PR-nyitás tokenjéről szóló beszélgetés után): mérve (2.6); a Felhasználó döntése a legegyszerűbb út (`D13`, `P5`); a régi `P5` → `P6`.
- 2026-10-14 — **bővítés: az `SDD mode` egy helyen** (a Felhasználó kérésére; először új körnek ajánlottam, a Felhasználó a `list23.4`-be kérte: *„23.4, folytasd”*): mérve (2.7) → `D14`, `P6`; a mechanikus próbák csomagja `P7`.
- 2026-10-14 — **bővítés: a `ci-run-review-merge.sh` paraméter-referenciája** (a Felhasználó kérésére): mérve (2.8) → `D15`, `P7`; a mechanikus próbák csomagja `P8`.
- 2026-10-14 — **`D15` bővítése: külön, részletes folyamatábra** (a Felhasználó kérésére): mérve, mi hiányzik az áttekintő ábráról (2.8) → a második ábra és a `CE-PRE` az elsőben; `E13` kiegészítve.
- 2026-10-14 — **`D15` kiterjesztése a másik két CI-scriptre** (a Felhasználó kérésére): mérve (2.8: a `ci-run-skill.sh` és a `ci-status.sh` kapcsolói, változói, főfolyamata és doksi-lábnyoma) → két új szakasz a `centralized-ci.md`-ben, közös bevezetővel; `P7`, `E13` kiegészítve.

## 8. Végrehajtási utasítás

A csomagok sorrendje `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8`; csomagonként egy commit (`feat|docs: improve-list23.4 Pk — …`). Minden commit előtt a kötelező ellenőrzések (`framework-development.md` 1.). Tokent használó próba nem fut. A `P4` a bundle-ök gépi átírását a kódváltozás után, ugyanabban a csomagban végzi (a `T0/states/*` különben a `4`-es jelölőn bukik). A referencia-jegyzék elfogadása a `P8`-ban, minden kódváltozás után. A kör végén a token nélküli záró teszt (6.1); piros futással a kör nem zárható le. A bukott T0-esetek munkamappáit minden futás után törölni kell.

## 9. Dokumentáció

Mérve (2026-10-14): `git grep -nP 'Sonar mode(?! in)|Sonar in CI'`, `grep -n 'install.sh | bash'` és `git grep -nE 'Riport-fázisok|report-gate-check|Teszt-riportolás|Konvenciók formátuma|formátum-jelölő'` a `docs/hu`, `docs/en` fában, a nyitólapokon, az `ale-spec-directory-structure.md`-ben, a `framework-development.md`-ben és a meta-promptban.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/centralized-ci.md` | a kész-tábla Sonar-sora (`:12`); a CI-változók táblája (`:320`, `:338`); „A Sonar üzemmódja kimondott mező” (`:346`); a 12–13. recept (`:604`, `:632`); a hibatábla (`:765`) | a két mező; a CI-mező három értéke; új alszakasz: a GitHub-recept (`vars.*` + `secrets.SONAR_TOKEN`, a négy név, a hiányzó változó üzenete), a SonarCloud automatikus elemzésének kikapcsolása, az Azure egy mondata; a hibatáblába a régi mezőnév és a régi formátum sora | `D1` |
| `docs/{hu,en}/centralized-ci.md` | 16. recept, az `agy` telepítése (`:695`) | a telepítő naplófájlba, bukáskor kiírva | `D4` |
| `docs/{hu,en}/centralized-ci.md` | a `CE-PRE` leírása | a formátum-jelölő próbája, a drága lépés előtt | `D5` |
| `docs/{hu,en}/conventions.md` | a Sonar-szekció leírása (`:18`); az `undecided` bekezdés (`:31`) | a két mezőnév, hogy a CI paraméterei nem a repóban élnek; a jelölő `3` | `D1` |
| `docs/{hu,en}/quality-gates.md` | `:7`, `:9`, `:19`, `:20`, „A PR köre `local` Sonar mellett” (`:29`) | a két mező; a futás effektív módja; a `sonar-gate.py` a CI-mező szerint, PR Quality Gate | `D1` |
| `docs/{hu,en}/upgrade.md` | „Mit szeretnél?”, a `frissítés` sor (`:14`) | a `3`-as jelölő: a két Sonar-mező átvezetése | `D1` |
| `ale-spec-directory-structure.md` | a `sonar_common.py` (`:167`), `roadmap-close.py` (`:168`) sora; a `static-checks.py`, `sonar-gate.py` sora, a `.alespec-env/` sora | a mezőnevek; az effektív mód; a CI `remote` ága csak a környezetből | `D1` |
| `docs/{hu,en}/conventions.md` | a formátum-jelölő (`:9`, ma `2`-t ír); a Teszt-riportolás leírása (`:20`) | a jelölő `4`; a riport-tábla futtatási kategóriái, a kapu csak a lefutott kategóriák artefaktumát kéri | `D1`, `D7`, `D8` |
| `docs/{hu,en}/quality-gates.md` | a riport-kapu bekezdése (`:74`, `:93`); a belépő formátum-próbája (`:176`, ma `2`-t ír) | a kategória-kötés, a `MÁSOLAT`-próba, a jelölő `4` | `D1`, `D7`–`D9` |
| `docs/{hu,en}/cycle-artifacts.md` | a `test-report/implement/` (`:29`) és a `validate/round-NN/` (`:37`) sora, a `dev-test/` sora | a kör mappája a lefutott kategóriák riportjait tartalmazza; a `dev-test/` sorába a kategória-kötés | `D7` |
| `docs/{hu,en}/self-healing-loops.md` | a frissesség sora (`:140`); a „friss artefaktum” sora (`:300`) | a `MÁSOLAT`-próba egy sorban | `D9` |
| `docs/{hu,en}/troubleshooting.md` | a régi formátum sora (`:11`); a `TR1`–`TR7` szójegyzék-sora (`:53`) | új hibasor: „a riport-kapu `MÁSOLAT`-ot jelez”, „a dev-teszt riport-kapuja hiányzó unit-riportot kér” (régi tábla → `frissítés`) | `D8`–`D10` |
| `docs/{hu,en}/upgrade.md` | „Mit szeretnél?”, a `frissítés` sor (`:14`); a régi formátum sora (`:37`) | a `4`-es jelölő: a riport-tábla oszlopa | `D1`, `D8` |
| `docs/{hu,en}/living-docs.md`, `skills-and-agents.md` | `:137`; `:32` | nem érintett (a `test-runs/` tűzfala, az `as-run-tests` sora — a fogalom nem változik), mérve | — |
| `ale-spec-directory-structure.md` | a `report-gate-check.py` sora (`:172`) | a kategória-kötés, a `MÁSOLAT`-próba | `D7`, `D9` |
| `docs/{hu,en}/centralized-ci.md` | az izolált / központosított út bevezetője (`:22`), a `/as-create-pr` lépése (`:34`) | egy mondat: a PR nyitása `gh` belépést kér, hiánya a skill elején megállít (`gh auth login`); a `GITHUB_TOKEN` változó a `gh` loginját felülírja | `D13` |
| `docs/{hu,en}/troubleshooting.md` | a hibatábla | új sor: „az `as-create-pr` megáll: nincs `gh` belépés” → `gh auth login` új terminálban, a `GITHUB_TOKEN` kivétele, ha egy másik fiók tokenje | `D13` |
| `docs/{hu,en}/centralized-ci.md` | „How `ci-run-review-merge.sh` works inside” / „A `ci-run-review-merge.sh` belső működése” (a hívás sora után, `:107`) | új alszakasz: „Parameters and environment variables” — a kapcsolók és a változók referenciája, hivatkozással a titkok és a `--local` táblájára; új, részletes folyamatábra („Step by step” / „Lépésről lépésre”) az áttekintő után; az áttekintő ábrába a `CE-PRE` (`:140–197`) | `D15` |
| `docs/{hu,en}/centralized-ci.md` | új szakaszok a `ci-run-review-merge.sh` után (a „Who does what during setup” / „Ki mit csinál a felálláskor” elé, `:230`) | „How `ci-run-skill.sh` works inside” és „How `ci-status.sh` works inside” (a hu címek a fenti mintán): szerep, hívás, kilépő kódok, paraméter- és változó-tábla, részletes folyamatábra; közös bevezető a három script viszonyáról | `D15` |
| `docs/{hu,en}/installation.md` | a `--sdd-mode` bekezdése (`:66`) | egy mondat: a választás a `conventions.md` `SDD mode` mezőjét is adja (a `/as-project-setup` a `.ci/` mappából írja), más üzemmód újratelepítéssel | `D14` |
| `docs/{hu,en}/centralized-ci.md` | „Az `SDD mode` mező LEÍRÓ, nem vezérlő” (`:26`) | a mező értéke a telepítésből jön, a `/as-project-setup` nem kérdezi | `D14` |
| `docs/{hu,en}/conventions.md` | a Review and merge sora (`:26`); az `undecided` bekezdés (`:31`) | az `SDD mode` a `.ci/` mappából; nem lehet `undecided` | `D14` |
| `README.md`, `README-HU.md` | — | nem érintett (0 találat), mérve | — |
| `improvements/framework-development.md` | — | nem érintett (0 találat mindhárom keresésre), mérve | — |
| `improvements/meta-improve-prompts.md` | a `report-gate-check.py` sora (`:149`), a `doc_parsers.py` sora (`:184`); a `00-project-setup` (`:106`), `sonar-gate.py` (`:151`), `static-checks.py` (`:161`), `ci/ci-run-review-merge.sh` (`:174`), `secrets_env.py` (`:179`), `sonar_common.py` (`:181`) sora; „A promptok aktuális állapota” | `list23.3` bejegyzések; a `report-gate-check.py` és a `doc_parsers.py` sorába `list23.4` (a kategória-kötés, a `MÁSOLAT`-próba, a jelölő `4`); a `list23.3` és a `list23.4` összefoglaló bekezdése | `D2`, `D7`–`D9` |
