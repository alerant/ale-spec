# `list33` — Gyakorló mód: `install.sh --training-mode`, percek alatt lefutó analyze és validate

> **Állapot:** `Master merge kész` (2026-11-29) — beolvasztva a `main`-be, új GitHub-release nélkül
> **Branch:** `improve-list33`
>
> **A cél** (a Felhasználó, 2026-11-29): *„az új körben be fogunk vezetni az alespec install.sh-ba egy új
> kapcsolót: --training-mode, és ha ez meg van adva, akkor a validate és analyze fázisokat egy olyan alternatív
> tartalommal kell telepítse, ami lehetővé teszi, hogy pár perc alatt lefussanak.”* A háttér: egy oktatási
> helyszínen a keretet úgy használják, hogy a ciklus végén PR-t adnak fel, de a PR-t a szerveren a saját CI
> dolgozza fel szabályok szerint, nem az ale-spec. Ugyanaznap: *„ezt a dokumentációban is át kell majd írni, és a
> quickstartba is be kell rakni ezeket a kapcsolókat példákkal.”* És: *„fontos, hogy --training-mode-ban minden
> ciklus artifact elejére oda kerüljön egy figyelmeztetés, hogy training módban vagyunk, productionben tilos
> használni. Legyen ! jeles warning és legyen piros, ha lehet.”*
> Kiinduló `main`: `10245f3` (a `list32` beolvasztva).

## 1. A kör hatóköre

**Benne van:**

- egy új telepítő-kapcsoló: `--training-mode` (`install.sh`) / `-TrainingMode` (`install.ps1`), érték nélkül;
- a három validáló/elemző skill gyakorló változata mindkét prompt-nyelven: `05-analyze`, `07-validate`,
  `validate-quick-flow` (`Q2`, `Q3`) — ugyanazzal a skill-névvel és paranccsal, a következő fázisok kapuinak
  bemenetét változatlanul előállítva (`L33-D2`);
- a gyakorló mód látható nyoma: a telepítő összegzése, az `alespec-install.json`, az `/as-version`, a riportok
  (`L33-D4`);
- **piros ❗ figyelmeztetés minden ciklus-artefaktum elején** (és a `specs/roadmap.md`, a `conventions.md` elején),
  hogy gyakorló módban vagyunk, és éles használatra tilos — a `phase-commit.py` teszi be (`L33-D10`, `Q6`);
- az újratelepítés viselkedése (`Q4`) és a `centralized` móddal való tiltás (`Q5`);
- a tesztek (T0, T1, T1′) és a dokumentáció, köztük a quick-start új példái: a gyakorló mód és a PR-es lezárás
  izolált módban (`L33-D9`).

**Nincs benne:**

- a többi fázis (`02`–`04`, `06`, `08`, `09*`) gyorsítása; a tervező fázisok fixer-ágensei a gyakorló `05`-ből
  változatlanul hívódnak (`L33-D2`);
- a `centralized` mód (CI-ágens) gyakorló változata (`Q5`);
- interaktív menüpont a telepítőben: a mód csak kapcsolóval kapcsolható be (`Q4`);
- a percben megadott időcél gépi mérése: a T0/T1 tokenmentes, a végigfutás nem része a tervnek (6.1).

## 2. A mért állapot (2026-11-29, `main` `10245f3`)

**A telepítő.**

- `install.sh` 1379 sor, `install.ps1` 1443 sor, `prompts/scripts/install-helper.py` 3327 sor. A kapcsolók
  feldolgozása `install.sh:1217–1282` (`--platform` … `--help`); a PowerShell-paraméterek `install.ps1:15`-től
  (`param(`), a feldolgozás az `Initialize-FromParams`-ban (`install.ps1:1308`). Gyakorló vagy oktatási módra utaló kapcsoló, szó vagy változó nincs
  (`grep -i 'training\|oktat\|tréning'` az `install.sh`-ban, az `install-helper.py`-ban és a `docs/hu`-ban: nincs
  találat).
- A skill-forrás a prompt-nyelv szerinti mappa: `install-helper.py:245–247` (`skills_src_dir` →
  `prompts/skills-<nyelv>`); a platformonkénti feldolgozók innen olvasnak (`install-helper.py:1379`, `1501`,
  `1588`, `1618`, `1762`). Közös fájl-választó pont nincs: a skill-fájlokat öt külön ciklus olvassa
  (`:1408`, `:1549`, `:1608`, `:1647`, `:1797`), mindegyik `skills_src.glob("*.md")`-vel, alkönyvtár nélkül.
- A `phase-close-links.json` doc-link tábláját az `install-helper.py:940–944` a `prompts/skills-*/*.md`
  `<doc:…>` tokenjeiből építi, szintén nem rekurzívan.
- Az `alespec-install.json` mezői: `install-helper.py:2464–2496` (`write_install_info`); a feltételes kulcsok
  mintája a `copilot_settings` és a `git_provider` (csak értékkel kerülnek be, `:2483–2489`).
- A `git_provider` a korábbi telepítésből öröklődik (`install.sh:466–553`); az `--sdd-mode` és a nyelvek nem.
- `--sdd-mode centralized` mellett a `.ci/` mappa a PR körében a `07-validate`-et futtatja a CI-ágenssel
  (`docs/hu/centralized-ci.md:903`: `ci-run-skill.sh as-validate … --folder pr-validate`).

**A három skill és ami bennük időt visz.**

- `prompts/skills-hu/05-analyze.md` 714 sor (`-en` 716). Iterációnként a gépi kapu (`analyze-gate-check.py
  --emit-slices`) után **négy párhuzamos elemzés**: `as-analyzer` háromszor (`s1-dup-underspec`, `s2-coverage`,
  `s3-conventions`) és `as-analyzer-exec` (`05-analyze.md:533–559`); utána a felhasználó döntése, fixer-ágensek
  (`as-spec-fixer`, `as-plan-fixer`, `as-tasks-fixer`), downstream re-deriválás és újraelemzés, legfeljebb
  `max X = 3` iterációig (`:475–592`).
- `prompts/skills-hu/07-validate.md` 410 sor (`-en` 412). Öt forrás: DoD (`dod-check.py`), a terv tesztjei
  (`run-tests.py` az `as-test-runner`-rel), `tasks.md`, `as-reviewer`, `as-test-reviewer` (`07-validate.md:171–181`);
  bukásnál önjavító hurok legfeljebb három javítási kísérletig, közös számlálón (`:183`). A kör-gépezet a közös
  blokkokból jön: `shared/validate-round.md`, `shared/validate-steps.md`.
- `prompts/skills-hu/validate-quick-flow.md` 307 sor: ugyanez a gépezet négy forrással (`as-reviewer`, nincs
  `as-test-reviewer`), ugyanazzal a hurokkal (`validate-quick-flow.md` „Feladatod”).
- A végigfutás mért ára Haikuval (`framework-development.md:176`): a `07-validate` 0,52 USD, a `05-analyze` 0,28,
  a `validate-quick-flow` 0,24 — a lánc három legdrágább lépése.

**Amit a következő fázisok kapui a három skilltől várnak (a gyakorló változatnak is elő kell állítania).**

- `06-implement` előfeltétele: `tasks.md` = `ready_for_implement`, és az `analyze-report.md`
  `<field:f_analyzed_state>` mezőjének fő-ági SHA-ja egyezik a mostanival (`06-implement.md` előfeltétel 1. és 3.).
- `cycle-status.py:333`, `:603` és `phase-close.py:377` az `analyze/analyze-report.md` útvonalat olvassa;
  `phase-commit.py:159` és `:161` a `05` és a `07` fázis-záró commitját.
- `08-doc-sync` előfeltétele: a `spec.md`, a `plan.md` és a `tasks.md` státusza `done` (`08-doc-sync.md`
  előfeltétel 3.).
- `09-merge-deploy-test` / `09a-create-pr`: a validált kód ujjlenyomata (`run-tests.py` → `pr-round.py fresh`);
  a `09a` a PR leírását a validálás utolsó körének `code-review.md`-jéből veszi
  (`09a-create-pr.md:151–152`: `--body-file …/test-report/validate/round-NN/code-review.md`).
- `cycle-status.py:605` a `test-report/validate/validation-report.md`-t olvassa.

**A PR-es lezárás izolált módban (a Felhasználó helyzete).** A `PR submission` mezőt a `/as-project-setup` T03-as
kérdése írja a `conventions.md` `## Review and merge` szakaszába, az `SDD mode`-tól függetlenül
(`00-project-setup.md:106`; a kérdés: `prompts/lang/hu/00-project-setup.md:405`); `yes` mellett a ciklusvég
`/as-create-pr` (a fejlesztő gépéről `gh pr create` / `glab mr create`) → `/as-merge`. Ezt az utat a végigfutás 2.
ága izolált telepítésen ma is futtatja (`framework-development.md` 6.6, 2.). A `centralized` mód ehhez nem kell.

**A ciklus fájljainak commitja és fejléce (a figyelmeztetéshez).**

- A `phase-commit.py`-t 18 skill hívja (`02`, `03a`, `03b`, `04`, `05`, `06`, `07`, `08`, `01`, `quick-flow`,
  `validate-quick-flow`, `small-change`, `report-bug`, `external-review-create`, `external-review-process`,
  `add-cycle-before-current`, `manual-test-plan`, `synchronize-cycle` — `grep -l phase-commit.py
  prompts/skills-hu/*.md`); a fázistábla mondja meg, mit stage-el (`phase-commit.py:70–100`: a ciklus mappája,
  `05`/`07`-nél a mappa, `01`-nél a `specs/roadmap.md` is). A `09-merge-deploy-test`, a `09a-create-pr`, a
  `09b-merge` és a `00-project-setup` nem hívja.
- A fájl fejlécét olvassa: `main-ahead-check.py:488` (`doc_status`, csak az első **25 sort** nézi — egy 4 soros
  blokk ezt az ablakot tolja), `cycle-status.py:145` (`get_status_from_file`) és `validate-gate-check.py:111`
  (`get_status`) — ez a kettő a teljes fájlban az első `Státusz:` sort keresi, a blokkban nincs ilyen sor. A
  `round-log.py:643–646` (kör-blokk első sora) és a `doc_parsers.py:1193` / `:1950` (szakasz-törzs, mező) blokk-
  vagy szakasz-szintű, a fájl elejét nem nézi. A `doc_parsers.py`-ban nincs fájlfejléc-olvasó.
- A `phase-commit.py`-t nem hívó, de hatókörbeli fájlt commitoló skillek: `00-project-setup` (`git add
  conventions.md …`, `00-project-setup.md:306`), `09-merge-deploy-test` (`test-report/dev-test/*.md`,
  `specs/roadmap.md`, `cycle-status.md`), `09a-create-pr` (`cycle-status.md`), `09b-merge` (`specs/roadmap.md`,
  `cycle-status.md`). A `conventions.md` egyik `phase-commit.py`-fázissorban sincs.
- A `phase-commit.py` lépései: a 2. a `write-scope-check.py` (a `specs/roadmap.md`-ben csak a saját ciklus szűk
  változását engedi), a 4. a `cycle-status.py --write` (újraírja a `cycle-status.md`-t), az 5. a stage.
- Színezés: a Markdownnak nincs színe; a GitHub és a GitLab a `> [!CAUTION]` riasztás-blokkot pirosan jeleníti
  meg, a VS Code Markdown-előnézete is ismeri; sima szövegben a blokk egy `>` idézet marad.

**A tesztek.**

- T1: `tests/bats/install.bats`, 100 `# @case` sor; a Pester-pár `tests/pester/`; a `T0/completeness` halmazként
  méri, hogy minden kapcsolónak és hibaüzenetnek van T1/T1′-esete (`framework-development.md:220`).
- T0: a mátrix `tests/lib/matrix.py` (6 × 2 × 2 × 6 = 144), a referencia-jegyzék `tests/golden/manifest.txt`. A
  jegyzék a 144 normál telepítés **minden** fájljának hash-e, a telepített scripteké is (`phase-commit.py`,
  `doc_parsers.py`, `alespec-version.py`, `lang-keys.json`, `phase-close-links.json`) — egy script-változás a
  normál telepítésben is mozdítja.
- A T0 kész adata: `tests/t0-data/after-03b-hu` (a `03b` utáni állapot, `tasks.md`, `analyze-report.md`,
  `validation-report.md` nélkül); a kész ciklust a `tests/lib/t0scripts.py` esetei építik (`round-log`,
  `validate-gate-check`, `dod-check`).
- A `prompts/scripts/lang-parity-check.py` a skill-mappákat `glob("*.md")`-vel járja (`:169` a fájlkészlet
  összevetése, `:310`, `:321`, `:369`, `:412`, `:622`) — egy alkönyvtár ma kimaradna a paritás-ellenőrzésből. A
  `product-text-check.py:199`, `:208` `rglob`-ot használ, a `training/`-t ma is méri.

## 3. Döntések

- **`L33-D1` — a kapcsoló.** `install.sh --training-mode` és `install.ps1 -TrainingMode`, érték nélkül, minden
  platformon és nyelvpáron. Interaktív menüpontja nincs (`Q4`); a súgóban (`--help` / `-Help`) egy sor. A telepítő
  összegzése egy sorban kiírja: `Training mode: ON — 05-analyze, 07-validate and validate-quick-flow are the short
  training versions (no fix loop). Do not use for real projects.` (angol, a telepítő felülete angol — T1 őr).
- **`L33-D2` — a gyakorló változat tartalma (`Q2`: „A” út).** Mindhárom skill ugyanazzal a névvel és paranccsal
  települ (`/as-analyze`, `/as-validate`, `/as-validate-quick-flow`), a leírásuk (`descriptions.json`) nem változik.
  Mindegyik előállítja, amit a következő fázis kapuja kér (2. szakasz), és a fázis-záró commitot
  (`phase-commit.py`) ugyanúgy írja.
  - **`05-analyze` (gyakorló):** a gépi kapu (`analyze-gate-check.py --emit-slices --iteration 1`) + **két
    párhuzamos** elemzés a négy helyett (`Q7`): az `as-analyzer` **hatókör nélkül** (az 1–5. kategória, a prompt
    mai „nincs hatókör” viselkedése) és az `as-analyzer-exec` (a 6. kategória, a leltárral); ágens-fájl nem
    változik (a `called_by` sem: a gyakorló fájl neve azonos); egy iteráció; a felhasználó döntése a `suggested` / `nice_to_have` tételekről (mint ma); ha van javítandó tétel,
    **egy** fixer-hívás célfázisonként (a meglévő `as-*-fixer` ágensekkel, downstream re-deriválás nélkül, a
    `write-scope-check.py` és a gépi kapu egyszeri utófuttatásával), **újraelemzés nélkül**. Ha a gépi kapu a
    javítás után is `must_fix`-et ad, `FAIL` a mai FAIL-ág szerint. Az `analyze-report.md` a mai helyén, a mai
    szerkezettel (`f_analyzed_state`, `Checks run`), a riport-kapu (`--report-only`) zöld.
  - **`07-validate` (gyakorló, `Q8`):** egy teljes kör, javító hurok nélkül. Marad: `run-tests.py` egyszer, a
    terv gépi táblájának **minden** `validate`-fázisú kategóriájával (a nehéz tesztek is; a validált kód
    ujjlenyomatával) + `dod-check.py` + `validate-gate-check.py` + a `validate_scan` pont + **egy** `as-reviewer`
    (a `code-review.md`-t a kör mappájába írja — a `09a` PR-leírása ebből jön) + a teszt-riport kapu (TR3,
    `report-gate-check.py`) + a `test-substance-check.py`. Kimarad: az `as-test-reviewer`, a javító hurok, a
    próba-telepítés (3/b) és a dev deploy (3/c) — a riport lépés-táblájában „kihagyva (gyakorló mód)” sorral. Zöld tesztek és `must_fix` nélküli review →
    `PASS`, a három dokumentum `done`; bukott teszt vagy nyitott `must_fix` → a mai hibaleírás-ág (a
    `failed-validation-NN.md` a fogadó fázissal), javítási kísérlet nélkül. A `validation-report.md` egy körrel, a
    `round-log.py` mai alakjában.
  - **`validate-quick-flow` (gyakorló, `Q3`):** ugyanez a quick-flow bemeneteivel (`spec-plan.md` validálási
    kategóriái), egy `as-reviewer`, hurok nélkül.
  - A hívó paraméterek (`kör-mappa: pr-validate | dev-test`, `javíthat:`) a gyakorló `07`-ben is érvényesek. A
    `dev-test` kör-mappában a gyakorló `07` egy kört fut: a `DT-NN` tételek nem zárulnak le, a kör FAIL, javítás
    nélkül hibaleírás a `test-report/dev-test/` mappába; a `09` kézi visszaútja (hibaleírás → fogadó fázis) jön.
    A `09` szövege változatlan; az `installation.md` gyakorló alszakasza ezt egy mondatban kimondja.
  - **A plugin-pontok maradnak.** Mindhárom gyakorló skill a mai pontjait hívja (`before_analyze`,
    `analyze_scan`, `after_analyze`; a validálás pontjai, köztük a `validate_scan` és az `after_validate`), a
    `plugin-run.py`-jal, változatlan kilépő-kód kezeléssel — a pontkatalógus (`docs/{hu,en}/plugins.md`
    `point-reference`, `DG14`) így igaz marad, és egy projekt pluginjai (pl. a `testmo` az `after_validate`-en)
    gyakorló módban is futnak. Egyetlen eltérés: a `FAIL_FIXABLE` tételeit nem javító hurok veszi át — az
    `analyze_scan`-é a gyakorló `05` egyetlen javító lépésébe kerül, a `validate_scan`-é a `07` hibaleírás-ágába.
- **`L33-D3` — a forrás helye és a telepítés.** A gyakorló változatok a `prompts/skills-{hu,en}/training/`
  alatt, a cserélt skill fájlnevével (`05-analyze.md`, `07-validate.md`, `validate-quick-flow.md`). Az
  `install-helper.py` egy `--training-mode` argumentumot kap; bekapcsolva a fő mappa azonos nevű fájlja helyett a
  `training/` alattit dolgozza fel (ugyanazzal a frontmatter-, `INCLUDE`- és token-lánccal). Ehhez új függvény
  készül (pl. `skill_files(src_dir)`): a `skills_src_dir` `*.md` fájljai, gyakorló módban a `training/` azonos
  nevű fájljával cserélve (hiányzó gyakorló fájl → `training version missing: <fájl>` hiba); az öt feldolgozó-
  ciklus (2. szakasz) ezt hívja a `skills_src.glob("*.md")` helyett. A gyakorló szöveg a közös blokkokat (`shared/…`) `INCLUDE`-dal
  használja, ahol a mai viselkedés marad (a fázis-záró commit, a riport mezői, a kérdés-formátum) — másolat nincs.
  A `lang-parity-check.py` a `training/` alkönyvtárat is méri (mindkét nyelven azonos fájlkészlet és szerkezet); a
  `product-text-check.py` a `training/`-t ma is méri. A doc-link tábla (`install-helper.py:940`) a `training/`-t
  is olvassa (a normál telepítés `phase-close-links.json`-ja csak akkor változik, ha a gyakorló szöveg új
  link-tokent hoz).
- **`L33-D4` — a látható nyom.** Az `alespec-install.json` `"training_mode": true` kulcsot kap (csak bekapcsolva,
  a `git_provider` mintájára); az `/as-version` (`alespec-version.py`) egysoros kimenete ilyenkor `(training mode)`
  jelölést kap; a riportok és minden ciklus-artefaktum elején a piros figyelmeztetés áll (`L33-D10` — ez váltja ki a
  felvételkor tervezett külön riport-sort).
- **`L33-D5` — újratelepítés (`Q4`).** A mód nem öröklődik: kapcsoló nélküli újratelepítés a teljes változatot
  írja vissza (a három skill-fájl a fájllistában változottként jelenik meg, a `--force` szabályai szerint), és ha a
  korábbi nyilvántartásban `training_mode: true` állt, a telepítő egy sorban kiírja: `Training mode: OFF — the
  full 05-analyze, 07-validate and validate-quick-flow are installed again.`
- **`L33-D6` — csak izolált módban (`Q5`).** `--training-mode` + `--sdd-mode centralized` → hiba a meglévő
  kapcsoló-hibák alakjában és kilépő kódjával: `--training-mode only works with --sdd-mode isolated.`; az
  `install.ps1`-ben ugyanez `-TrainingMode`/`-SddMode` nevekkel. Az ellenőrzés az `ask_sdd_mode` (`install.sh:587`)
  **után** fut, így a menüben választott `centralized` is ugyanezzel a hibával áll meg; a `--training-mode` a többi
  kapcsolóhoz hasonlóan `NON_INTERACTIVE=1`-et állít. A PR-es lezárás izolált módban (`PR submission:
  yes`) a gyakorló módban is megy (2. szakasz) — a dokumentáció példával mutatja.
- **`L33-D7` — a tesztek.** T1: `--training-mode` jó esete (a három skill a gyakorló változat, a nyilvántartás
  kulcsa, az összegzés sora), a `centralized` hiba-esete, az újratelepítés visszaállása (`OFF` sor); mindhárom
  Pester-párral, azonos azonosítóval; és egy eset: `--training-mode` + interaktív `centralized` választás → hiba
  (Pester-párral). T0: egy `T0/training-mode/<platform>` eset platformonként (`hu-hu` és
  `en-en`): a gyakorló telepítés a normálhoz képest **pontosan** a három skill-fájlban és a nyilvántartásban tér el,
  a cserélt skill neve és frontmatterje azonos, kibontatlan marker/token nincs, a gyakorló jelölő sor benne van. A
  144-es mátrix nem változik. A normál telepítés **skill- és agent-fájljai** nem változnak; a
  `tests/golden/manifest.txt` csak a módosított scriptek (`phase-commit.py`, `alespec-version.py`,
  `main-ahead-check.py`), az új `training_banner.py` és a `lang-keys.json` soraiban mozdul — frissítése `--type auto
  --level 0 --accept`-tel, a Napló megnevezi a változást.
- **`L33-D8` — a gyakorló skillek tartalmi próbája token nélkül.** A T0 a gyakorló szövegben méri: a `05`-ben
  pontosan egy `as-analyzer` (hatókör nélkül) és egy `as-analyzer-exec` indítás, a `07`-ben és a
  `validate-quick-flow`-ban egy `as-reviewer`, nincs `as-test-reviewer`, nincs `max X` / hurok-szakasz, a `07`
  megtartott lépései (`run-tests.py`, `report-gate-check.py`, `test-substance-check.py`, `validate_scan`) megvannak,
  a kihagyottak (3/b, 3/c) „kihagyva” sorral szerepelnek, a fázis-záró
  commit lépése és a `f_analyzed_state` mező megvan. A végigfutás (`e2e`) nem része a tervnek (6.1).
- **`L33-D9` — a dokumentáció (a Felhasználó kérése).** Az `installation.md` flag-táblája és egy új alszakasz;
  a **quick-start** „Telepítés” szakasza két új példát kap: a gyakorló telepítést (`--training-mode`) és a PR-es
  lezárást izolált módban (`--sdd-mode isolated --git-provider github|gitlab`, majd a `/as-project-setup`
  `PR submission: yes` válasza, a ciklusvégen `/as-create-pr` → `/as-merge`); a többi oldal a 9. szakasz szerint.
- **`L33-D10` — a figyelmeztetés minden ciklus-artefaktum elején (`Q6`, a Felhasználó kérése).** Gyakorló
  telepítésben minden érintett Markdown-fájl első sora előtt ez a blokk áll, a projekt nyelvén (`status-keys.json`
  / `lang-keys.json` kulcs mindkét nyelven; angolul ugyanez):

  ```markdown
  > [!CAUTION]
  > ❗ **GYAKORLÓ MÓD — ÉLES (PRODUCTION) HASZNÁLATRA TILOS.** Ez a fájl egy `--training-mode`-dal telepített
  > keretben készült: az elemzés és a validálás rövidített, javító hurok és teljes review nélkül fut.
  ```

  - **Hatókör:** a `specs/cycle-*/**/*.md` (a hibajavító és a quick-flow ciklusok mappái is), a `specs/roadmap.md`
    és a `conventions.md`. Nem kap jelzést: a `docs-generated/` (a termék dokumentációja), a
    `specs/test-conventions.md`, a projekt kódja és README-je, a nem Markdown fájlok (`*.json`, logok).
  - **Ki írja:** a `phase-commit.py`, gépiesen — nem a skillek szövege —, a 4. lépés (`cycle-status.py --write`)
    **után**, az 5. (stage) előtt, így a `write-scope-check` és a `list-format-check` a blokk nélküli változást
    méri. Gyakorló módban (a saját
    platform-mappája `alespec-install.json`-jában `"training_mode": true`) a commitba kerülő hatókörbeli fájlokba
    beteszi a blokkot, ha még nincs benne (idempotens: a blokkot a pontos jelölő-sora azonosítja; egy kitörölt
    blokk a következő commitnál visszakerül). A közös logika egy kis modulban él (`training_banner.py`). A
    `phase-commit.py` mellett ezt hívja (a `git add` előtt, a hatókörbeli fájlokra) a `00-project-setup` (a
    `conventions.md` commitja előtt), a `09-merge-deploy-test`, a `09a-create-pr` és a `09b-merge` (2. szakasz).
  - **Az olvasók tűrik:** a blokkot átugró közös függvény a `training_banner.py`-ban él (a jelölő mintájával); a
    `main-ahead-check.py` `doc_status` a 25 soros ablakot a blokk után számolja; a két teljes-fájl olvasó
    (`cycle-status.py:145`, `validate-gate-check.py:111`) nem igényel változást (a `T0` méri). Megállás, ha egy
    kapu ítélete a blokktól változna, és az olvasó nem igazítható ezen a függvényen át.
  - **Nem gyakorló telepítésben** a script nem ír semmit; egy gyakorlóból teljesre váltott projektben a korábbi
    blokkok maradnak (a fájl gyakorló módban készült — ez így igaz); a telepítő `OFF` sora ezt egy félmondatban
    kimondja.
  - A `L33-D4` riport-sora ezzel kiváltódik: a `analyze-report.md` és a `validation-report.md` is ugyanezt a
    blokkot kapja, külön sor nincs.

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| `Q1` | A kör sorszáma | lezárva (2026-11-29) | `33` — új fő kör | fejléc, ág |
| `Q2` | Mit csináljon a gyakorló `05` és `07`? (A: gépi kapuk + egy ágens, hurok nélkül · B: csak gépi kapuk · C: minden ágens egyszer, hurok nélkül) | lezárva (2026-11-29) | **A** | `L33-D2` |
| `Q3` | A `validate-quick-flow` is kapjon gyakorló változatot? | lezárva (2026-11-29) | **igen** (az ajánlás „csak 05 és 07” volt) | `L33-D2`, `L33-D3` |
| `Q4` | Kapcsoló nélküli újratelepítéskor a mód visszaálljon vagy öröklődjön? | lezárva (2026-11-29) | **visszaáll**, egy kiírt sorral; interaktív menüpont nincs | `L33-D1`, `L33-D5` |
| `Q5` | `--training-mode` megadható-e `--sdd-mode centralized` mellett? | lezárva (2026-11-29) | **nem**, csak izolált módban — a Felhasználó helyzete (PR feladás, a PR-t a szerver CI-a dolgozza fel, nem az ale-spec) izolált módban, `PR submission: yes`-szel lefedett | `L33-D6`, `L33-D9` |
| `Q6` | Mely fájlok elejére kerüljön a piros ❗ figyelmeztetés? (a ciklus mappája · + `roadmap.md`, `conventions.md` · + `docs-generated/`, `test-conventions.md`) | lezárva (2026-11-29) | **a ciklus minden `.md`-je + `specs/roadmap.md` + `conventions.md`**; a `docs-generated/` nem | `L33-D10` |
| `Q7` | A gyakorló `05` ágenshívása (a validálás lelete: az `as-analyzer` a 6. kategóriát nem vizsgálhatja) — (a) egy hívás hatókör nélkül · (b) új hatókör az ágensben · (c) `as-analyzer` hatókör nélkül + `as-analyzer-exec` párhuzamosan | lezárva (2026-11-29) | **(c)** — ágens-változás nélkül, teljes lefedés, az idő nem nő | `L33-D2`, `L33-D8`, `P2` |
| `Q8` | A gyakorló `07` mely lépései maradnak (a validálás lelete) — (a) minden `validate`-teszt + TR3 + `test-substance-check`, deploy nélkül · (b) csak gyors tesztek · (c) minden lépés, hurok nélkül | lezárva (2026-11-29) | **(a)** | `L33-D2`, `L33-D8`, `P3` |

## 5. Végrehajtási csomagok

- **`P1` — a telepítő** (`L33-D1`, `L33-D3`, `L33-D4` első fele, `L33-D5`, `L33-D6`): `install.sh` és
  `install.ps1` kapcsoló, súgó, hiba, összegzés-sor, az `OFF` sor; `install-helper.py --training-mode` (a forrás-
  csere a `skill_files` függvényben, az öt ciklus erre áll át; a doc-link tábla a `training/`-t is olvassa; a
  nyilvántartás kulcsa); `alespec-version.py` jelölése; a `lang-parity-check.py` a
  `training/` alkönyvtárra. Az átmeneti állapotban a `training/` mappa még üres lehet: a kapcsoló ilyenkor hibával
  áll meg (`training version missing: <fájl>`), nem telepít csendben normált.
- **`P2` — a gyakorló `05-analyze`** (`L33-D2`, `Q7`: két párhuzamos elemzés), `hu` és `en`.
- **`P3` — a gyakorló `07-validate`** (`L33-D2`, `Q8`: a megtartott és a kihagyott lépések), `hu` és `en`.
- **`P4` — a gyakorló `validate-quick-flow`** (`L33-D2`), `hu` és `en`.
- **`P5` — a figyelmeztetés** (`L33-D10`, `L33-D4` második fele): a közös modul (`training_banner.py`, az
  átugró függvénnyel), a `phase-commit.py` hívása (4. lépés után), a `main-ahead-check.py` `doc_status` ablaka, a
  további hívók mindkét nyelven (`00-project-setup`, `09-merge-deploy-test`, `09a-create-pr`, `09b-merge`), a két
  nyelvi kulcs; T0-esetek a
  script mellett (`T0/scripts/phase-commit/training-banner-*`: beírás, idempotencia, visszaírás törlés után, nem
  gyakorló telepítésben érintetlen, a hatókörön kívüli fájl érintetlen) és egy összevetés az `E10` szerint.
- **`P6` — a tesztek** (`L33-D7`, `L33-D8`): bats + Pester esetek, a `T0/training-mode/*` és a tartalmi próba.
- **`P7` — a dokumentáció** (`L33-D9`, 9. szakasz), mindkét nyelven; a meta-prompt és a
  `framework-development.md`.
- **`P8` — záró söprés és a kör tesztje:** a kötelező ellenőrzések (`lang-parity-check` default + `--strict`,
  `docs-tree-check`, `product-text-check --check`, a quick-flow mérete ≤ 445 sor), `run-framework-test.py --auto
  --plan`, Napló.

## 6. Elfogadási próbák

- **`E1`** — `./install.sh --platform claude --prompt-lang hu --project-lang hu --path <scratch> --force
  --training-mode`: a `.claude/skills/as-05-analyze/SKILL.md`, `as-07-validate/SKILL.md`, `as-validate-quick-flow/SKILL.md`
  a gyakorló változat (a jelölő sor benne); a többi fájl bájtra azonos a kapcsoló nélküli telepítésével; az
  `alespec-install.json`-ban `"training_mode": true`; az összegzésben a `Training mode: ON` sor. Ugyanez
  `install.ps1 -TrainingMode`-dal (a T1′ bájt-egyezése).
- **`E2`** — ugyanabba a mappába kapcsoló nélkül újra (`--force`): a három fájl a teljes változat, a kulcs nincs a
  nyilvántartásban, a kimenetben a `Training mode: OFF` sor.
- **`E3`** — `--training-mode --sdd-mode centralized --ci-agent claude-code --git-provider github`: hibaüzenet, nem
  nulla kilépés, a célmappába nem ír.
- **`E4`** — `alespec-version.py` a gyakorló telepítésen `(training mode)` jelölést ad.
- **`E5`** — a T0 `T0/training-mode/*` esetei zöldek minden platformon; a `tests/golden/manifest.txt` eltérése csak a
  `L33-D7`-ben felsorolt script- és `lang-keys.json` sorokban van, skill- és agent-sorban nincs.
- **`E6`** — a gyakorló szövegek tartalmi próbája (`L33-D8`) zöld mindkét nyelven; a `lang-parity-check.py`
  (default + `--strict`) a `training/` mappát is méri, és zöld.
- **`E7`** — a dokumentáció: a quick-start két új példája (gyakorló mód, PR-es lezárás izolált módban), az
  `installation.md` sora; `docs-tree-check.py` zöld (a `DG10` a `--training-mode` kapcsolót a scriptben találja).
- **`E8`** — `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list33.md`
  zöld.
- **`E9`** — egy gyakorló telepítésű scratch-projektben a `00` és egy `phase-commit.py`-os commit után a ciklus minden
  `.md`-je, a `specs/roadmap.md` és a `conventions.md` a `> [!CAUTION]` / ❗ blokkal kezdődik, pontosan egyszer; a
  `docs-generated/` és a nem Markdown fájlok érintetlenek; nem gyakorló telepítésben egyetlen fájl sem kap blokkot.
- **`E10`** — a `tests/t0-data/after-03b-hu` és a `tests/lib/t0scripts.py` kész ciklust építő esetei (a
  `round-log`, `validate-gate-check`, `dod-check` esetek adatai) a blokkal és nélküle: az `analyze-gate-check`,
  `validate-gate-check`, `dod-check`, `round-log`, `cycle-status`, `phase-close`, `main-ahead-check`,
  `write-scope-check`, `report-gate-check`, `failed-validation`, `pr-round` ítélete azonos.

### 6.1 Tesztelés

A kör telepítő-kapcsolót, telepítő-ágat és három skill-változatot hoz: ezeket a tokenmentes rétegek mérik — a T1/T1′
a kapcsolót, a hibát és az újratelepítést, a T0 a telepített fát és a gyakorló szövegek szerkezetét (`L33-D7`,
`L33-D8`). A végigfutás (`e2e`) a teljes változatot futtatja, a gyakorló változatot nem — azt csak egy saját ág
mérné, ami tokenbe kerül, és a Felhasználó nem kérte; az időcélt („pár perc”) ezért a kör nem méri gépileg. Skip-
felmentés nincs.

`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list33.md`
(2026-11-29, a felvételkor; az új T0/T1/T1′ esetek ebben még nincsenek benne — a végrehajtás után az esetszám nő, a becslés néhány tíz másodperccel):

```text
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list33.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 936; becsült idő: 13.0 perc
```

```framework-test
type: auto
skip_exemptions: []
```

## 7. Napló

- 2026-11-29 — **Master merge kész:** az `improve-list33` ág `--no-ff` merge-dzsel a `main`-be (ütközés nélkül); a
  Felhasználó döntése: új GitHub-release nem kell (a kör a következő kiadással megy ki).
- 2026-11-29 — **Végrehajtás kész.** A keret tesztje a kör tervével (`type: auto`), tiszta munkafán:
  `tests/results/20261129T171641Z-auto` — rétegek T0, T1, T1′; 965 zöld, 0 piros, 0 skip, 15,4 perc. Végigfutás nem volt
  (a terv `auto`). A két döntés a végrehajtás közben (a Felhasználóval): a gyakorló `05` rövid záró ellenőrzése, és a
  `00`/`09`/`09a`/`09b` skill-sorainak elfogadása a jegyzékben.
- 2026-11-29 — `P8` (záró söprés): `lang-parity-check` default + `--strict` zöld (137 pár), `docs-tree-check` zöld,
  `product-text-check --check` zöld (437 fájl), a telepített `as-quick-flow` 440 (`hu`) / 442 (`en`) sor (≤ 445; a
  quick-flow nem változott), `improvement-status --check` zöld; a meta-prompt „A promptok aktuális állapota” szakasza a kör
  összefoglalójával. Ezután a keret tesztje a kör tervével, tiszta munkafán.
- 2026-11-29 — `P7` kész, a 9. szakasz minden sora mindkét nyelven: `installation.md` (flag-sor, új „Gyakorló mód
  (`--training-mode`)” alszakasz a táblával, a figyelmeztetés képével, a nyommal, a centralized-tiltással, az
  újratelepítéssel; a `training_mode` kulcs), `quick-start.md` (két új példa a „Telepítés” alatt: gyakorló telepítés és PR-es
  lezárás izolált módban; mondat-utalás az elemzésnél, a validálásnál és a beolvasztásnál), `upgrade.md` (tábla-sor + a
  hibaüzenet sora), `self-healing-loops.md`, `centralized-ci.md`, `full-flow.md`, `lightweight-flow.md`,
  `skills-and-agents.md` (a három skill sora), `troubleshooting.md`, `alespec-sdlc.md`, `conventions.md`, `plugins.md`
  (a pont-tábla után, a `point-reference` érintetlen), `quality-gates.md`, `cycle-artifacts.md`, `concepts.md`, a két
  nyitólap, `ale-spec-directory-structure.md` (`training/`, `training_banner.py` sor, a három script, a kulcs),
  `framework-development.md` 6.7, meta-prompt (a `training/` fa, a scriptek, a 14. ellenőrzési pont). A quick-start a
  `/as-project-setup` valódi kérdését idézi („Van-e PR feladás?”). Próbák: `docs-tree-check` zöld (a horgonyok
  `#gyakorló-mód---training-mode` / `#training-mode---training-mode`), `product-text-check`, paritás `--strict` zöld; a
  jegyzék a telepített `.alespec-docs/` 15 oldalának sorában mozdult (`--accept`, `tests/results/20261129T171300Z-dev`).
- 2026-11-29 — **a Felhasználó döntése a megállásra:** a `00`, `09`, `09a`, `09b` skill `training_banner.py` hívása marad, a
  jegyzék e négy skill sorában is mozdul (a `L33-D10` kifejezetten előírja; a 8. 4. pont a cserélt skillek véletlen
  változását célozta). `P6` kész: bats + Pester `T1-113`–`T1-116` (a gyakorló telepítés, a centralized-hiba, az `OFF`
  visszaállás, a menü nélküli izolált út), `matrix.Combo.training` + `matrix.training_combos()`, a `T1p/equal` a
  gyakorló telepítés `.ps1`/`.sh` fáját is összeveti (E1), `T0/training-mode/<platform>` (`tests/lib/t0.py`): a normál és
  a gyakorló telepítés eltérése pontosan a három skill és a `training_mode` kulcs, azonos frontmatter, és a gyakorló
  szöveg szerkezeti próbája (`L33-D8`; a teljes szövegre futtatva bukik — a próba nem üres). A `max X` próbája a hurok
  nyomára szűkült (a beemelt riport-sablon és a fázis-záró blokk a szót amúgy is tartalmazza). Jegyzék: `--type auto
  --level 0 --accept` — eltérés csak `alespec-version.py`, `lang-keys.json`, `main-ahead-check.py`, `phase-commit.py`,
  `training_banner.py` (új) és a `00`/`09`/`09a`/`09b` skill sorában; agent-sor nincs (E5). Futások: T1 259 zöld
  (`tests/results/20261129T170400Z-dev`), T1′ 118 zöld (`20261129T170549Z-dev`), `T0/training-mode/*` 6/6 zöld.
- 2026-11-29 — `P5` kész: `prompts/scripts/training_banner.py` (beírás, `strip_banner`, hatókör: `specs/cycle-*/**/*.md`,
  `specs/roadmap.md`, `conventions.md`; git-ignorált fájl kimarad; a szöveg a `tb_banner` kulcsból mindkét nyelven);
  `phase-commit.py` 4/b lépés (a `cycle-status --write` után, a stage előtt; No-VCS ágon is); `main-ahead-check.py`
  `doc_status` a blokk után számol; a `00`, `09` (4 commit), `09a`, `09b` `git add` előtt `training_banner.py` hívás
  mindkét nyelven. T0: `T0/scripts/phase-commit/training-banner-{write,idempotent,off}`, `training-banner/scope`, és
  `training-banner/gates-<script>` a `L33-D10`/`E10` 11 scriptjére — a meglévő 120 kapu-eset úgy fut, hogy a tesztek
  saját commitjai a blokkal kerülnek be (git nélküli próbaprojektben a hívás előtt): mind zöld, egy ítélet sem változott
  (`E10`). Kézi `E9` scratch-projekten: a `02` commitja a blokkal, idempotens, törlés után vissza; a `roadmap.md` és a
  `docs-generated/` érintetlen. Teljes T0 (`tests/results/20261129T164449Z-dev`): 438 zöld, 144 piros — mind a 144
  telepítési eset ugyanazon a 9 fájlon tér el a jegyzéktől: `alespec-version.py`, `lang-keys.json`,
  `main-ahead-check.py`, `phase-commit.py`, `training_banner.py` (várt, `L33-D7`) **és a `00`, `09`, `09a`, `09b`
  skill** (a `L33-D10` hívás-sora). **Megállás (8. 4. pont):** a normál telepítés négy skill-fájlja változna — a
  `L33-D10` előírja a hívást, a `L33-D7` / `E5` / 8. 4. szerint skill-sor nem mozdulhat; a kérdés a Felhasználónál.
- 2026-11-29 — `P4` kész: `prompts/skills-{hu,en}/training/validate-quick-flow.md` — ugyanaz a minta a quick-flow
  bemeneteivel (a `spec-plan.md` validálási kategóriái a projekt-táblából), egy `as-reviewer`, egy kör, a 3/b–3/c
  `--skip-category` sorral, bukásnál hibaleírás a quick-flow-nak (`phase-commit.py --phase validate-quick-flow --result
  stop`). Próbák: paritás `--strict` zöld (137 pár), `product-text-check` zöld, renderelés négy nyelvpáron hiba nélkül
  (1016–1018 sor). Kézi elfogadási próba scratch-projekten (`claude`, `hu-hu`): a gyakorló telepítés a normálhoz képest
  pontosan a három skillben és az `alespec-install.json`-ban tér el (E1), a jelölő sor mindháromban, `"training_mode":
  true`, az `ON` sor és az `/as-version` `(training mode)` jelölése megvan (E4); kapcsoló nélküli újratelepítés után a fa
  a normállal azonos, az `OFF` sor kiíródik (E2).
- 2026-11-29 — `P3` kész: `prompts/skills-{hu,en}/training/07-validate.md` — egy teljes kör (`round-log.py open --type
  teljes`), a gyors tesztek, a `validate_scan` + egy `as-reviewer`, a terv minden `validate`-kategóriája, a `08` kapuinak
  jelzése, DoD- / tasks- / TR3-kapu + `test-substance-check`; kihagyva a 3/b és a 3/c (`round-log.py step
  --skip-category "sandbox|…" --skip-category "dev-deploy|…"`, mert a RUN1 a telepítést érintő ciklusnál a két kategóriát
  várja, és csak a `--skip-category` sort fogadja el felmentésként) és az `as-test-reviewer` (a záró kapu a
  `--require-test-review` nélkül fut — a `phase-commit.py` záró kapuja amúgy sem kéri). Bukás → a mai megállás-ág javítás
  nélkül (`failure-counter.py` `FAIL` + `STOP`, `round-log.py close --final`, hibaleírás, `after_validate --stopped`,
  `phase-commit.py --result stop`); a `dev-test` kör-mappa a `DT-NN` tételekkel `FAIL`. A közös blokkok (`validate-round`,
  `validate-steps`) `INCLUDE`-dal, a `validate-loop` hurok-része nincs benne; egy eltérés-tábla mondja ki, hogy a beemelt
  szöveg hurok-említései nem érvényesek. Próbák: paritás default + `--strict` zöld (136 pár; egy `bash` blokkban a
  `--round-type` és a `--details` értéke helyőrzőre cserélve, mert parancsot nem fordítunk), `product-text-check` zöld,
  a renderelés mind a négy nyelvpáron feloldatlan token nélkül (1204–1206 sor).
- 2026-11-29 — **a Felhasználó döntése a megállásra:** a gyakorló `05` a javító lépés után egy **rövid záró ellenőrzést**
  futtat (2. iteráció: a mechanikus kapu a teljes ciklusra, a két elemzés csak a javított részekre, `--since HEAD` —
  ugyanaz a minta, mint a teljes `05` záró ellenőrzése); tiszta → `PASS`, új `Must fix` → `FAIL`, újabb javítás nélkül.
  Script nem változik. `P2` kész: `prompts/skills-{hu,en}/training/05-analyze.md` — két párhuzamos elemzés (`as-analyzer`
  hatókör nélkül, a kategóriából jövő `AF`/`AC`/`AN` prefixszel, mert a riport kapuja ezeket ismeri; `as-analyzer-exec`),
  egy döntés-kérdés, célfázisonként egy fixer, `write-scope-check`, a kapu egyszer, záró ellenőrzés; a plugin-pontok,
  a riport és a fázis-záró commit a mai alakban. Jelölő sor: `<!-- alespec:training-version -->`. Próbák:
  `lang-parity-check` default + `--strict` zöld (135 pár), `product-text-check` zöld, a telepítő láncán (frontmatter,
  INCLUDE, tokenek) mind a négy nyelvpáron feloldatlan token nélkül renderel (667–669 sor).
- 2026-11-29 — **megállás a `P2` előtt, döntés kell.** A mérés szerint a `L33-D2` gyakorló `05`-je („egy fixer-hívás,
  újraelemzés nélkül”, utána `PASS`) a mai riport-kapun nem megy át: az `analyze-gate-check.py --report-only` RC9-szabálya
  (`analyze-gate-check.py:4494–4498`) `PASS`-t csak akkor enged, ha a lezáró iterációban nincs `Must fix` vagy kért tétel —
  egy javított, de újra nem elemzett iteráció így nem zárható `PASS`-szal, a `06` pedig `PASS`-t kér (`06-implement.md:7`).
  A kérdés a Felhasználónál.
- 2026-11-29 — `P1` kész: `install.sh --training-mode` / `install.ps1 -TrainingMode` (súgó, példa, `NON_INTERACTIVE=1`,
  az `ON` sor az összegzésben, a centralized-hiba az `ask_sdd_mode` után, kilépő kód 2); `install-helper.py`:
  `--training-mode`, `skill_files()` (az öt ciklus erre állt át), hiányzó gyakorló fájl → `training version missing`,
  a doc-link tábla a `training/`-t is olvassa, `"training_mode": true` csak bekapcsolva, az `OFF` sor a helperből (a régi
  nyilvántartás kulcsa alapján); `alespec-version.py` ` (training mode)`; `lang-parity-check.py` a `skills-*/training`
  fát is párosítja. **Eltérés a listától:** a `L33-D7` „`--training-mode` + interaktív `centralized` választás” esete
  nem állhat elő — a `--training-mode` `NON_INTERACTIVE=1`-et állít (`L33-D6`), így az SDD-menü nem jelenik meg, az
  üzemmód `isolated`; az ellenőrzés az `ask_sdd_mode` után ettől még ott van. A T1 eset ezért: `--training-mode`
  `--sdd-mode` nélkül → nincs menü, izolált (`P6`). Próbák: kézi telepítés (normál zöld; gyakorló → `training version
  missing`, mert a `training/` még üres; centralized → hiba, `exit 2`, a célmappa üres), `lang-parity-check` default +
  `--strict` zöld, T1 (`--type auto --level 1`): 255 zöld (`tests/results/20261129T161138Z-dev`). A T0 a `P5` után fut (a jegyzéket a `P5` script-változásai is mozdítják).
- 2026-11-29 — validálás (`improve-list33-validation.md`): 17 lelet, 15 javítva a listában és a feladatlistában,
  2 kérdésből döntés: `Q7` (a gyakorló `05`: `as-analyzer` hatókör nélkül + `as-analyzer-exec` párhuzamosan) és
  `Q8` (a gyakorló `07`: minden `validate`-teszt + TR3 + `test-substance-check`, deploy nélkül). Fontosabb
  javítások: a referencia-jegyzék a script-sorokban változhat (`L33-D7`), a fejléc-olvasók és a további hívók
  mérve (`L33-D10`), a blokk a `cycle-status --write` után kerül be, a forráscsere új függvénnyel (`L33-D3`).
- 2026-11-29 — a felvétel után, a Felhasználó kérésére: piros ❗ figyelmeztetés a ciklus-artefaktumok elején
  (`Q6`, `L33-D10`, `P5`, `E9`, `E10`); a csomagok számozása eltolódott (tesztek `P6`, doksi `P7`, söprés `P8`).
- 2026-11-29 — felvétel a `main` `10245f3`-ról; `Q1`–`Q5` lezárva a Felhasználóval. `Q5`-nél a Felhasználó
  pontosította a helyzetét (PR feladás kell, de a PR-t a szerver CI-a szabály alapon dolgozza fel, nem az
  ale-spec); a mérés szerint ez izolált módban, `PR submission: yes`-szel lefedett, ezért a `centralized` tiltása
  nem akadály. A Felhasználó kérte, hogy a dokumentáció és a quick-start példákkal mutassa ezeket a kapcsolókat.

## 8. Végrehajtási utasítás

1. Csak validálás után (`/asdev-validate-improvement improve-list33`), a Felhasználó jelére; a kapu:
   `improvement-gate.py can-implement`.
2. Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8`; csomagonként egy commit
   (`feat|docs: improve-list33 Pk — …`), a `-tasks.md` pipájával és az első commitban az `Állapot:` sor
   `Végrehajtás alatt`-ra (a tábla újragenerálva).
3. Minden csomag után a tokenmentes szintek az érintett rétegre (`--type auto --level 0` / `1` / `1p`); minden
   prompt-változás mindkét nyelven, a `lang-parity-check.py` zöldjével.
4. **Megállás:** ha a normál telepítés egy skill- vagy agent-fájlja változna (a `tests/golden/manifest.txt` ilyen
   sora, `L33-D7`); ha egy
   kapu igazítása a teljes változat viselkedését is módosítaná (`L33-D10`); ha a gyakorló `05`/`07` a
   következő fázis kapujának bemenetét nem tudja a mai alakban előállítani (`L33-D2`) — ilyenkor kérdés a
   Felhasználónak; ha a figyelmeztető blokk egy kapu ítéletét változtatná, és az olvasó nem igazítható egy helyen
   (`L33-D10`).
5. A kör végén `run-framework-test.py --auto --plan …`; az azonosító a Naplóba; piros futással nincs zárás.

## 9. Dokumentáció

Mérve (2026-11-29): `grep -n -E -- '--sdd-mode|--git-provider|install\.sh|PR submission|as-create-pr'` a
`docs/{hu,en}`, a nyitólapok, az `ale-spec-directory-structure.md`, a `framework-development.md` és a meta-prompt
fölött; `grep -i 'training'` — a fogalomra ma nincs találat. Minden sor mindkét nyelven (`docs/hu` ↔ `docs/en`).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/quick-start.md` | „Telepítés” (`:9–17`) | két új példa: (1) gyakorló telepítés `--training-mode`-dal, mit cserél, mire nem való; (2) PR-es lezárás izolált módban: `--sdd-mode isolated --git-provider github` (vagy `gitlab`), a `/as-project-setup` T03-ra `igen` → `PR submission: yes`, a ciklusvég `/as-create-pr` → `/as-merge`, a PR-t a projekt saját CI-a dolgozza fel | `L33-D9`, `L33-D6` |
| `docs/{hu,en}/quick-start.md` | „Validálás” (`:137`), „Beolvasztás” (`:170`) | egy mondat-utalás: gyakorló módban a `07` egy kör, hurok nélkül; a PR-es út a „Telepítés” példájára mutat | `L33-D2`, `L33-D9` |
| `docs/{hu,en}/installation.md` | flag-tábla (`:45–60`) | új sor: `--training-mode` / `-TrainingMode`, érték nélkül, csak `isolated` mellett | `L33-D1`, `L33-D6` |
| `docs/{hu,en}/quick-start.md` | a gyakorló telepítés példája | a figyelmeztető blokk képe, és hogy mire való | `L33-D10` |
| `docs/{hu,en}/installation.md` | új alszakasz „Gyakorló mód” a „A ciklusvég üzemmódja és a CI-ágens” (`:66`) után | mit cserél (három skill), mit hagy ki (a négyes elemzés, az `as-test-reviewer`, a hurkok), a nyom (`training_mode`, `/as-version`, a piros figyelmeztetés a fájlok elején — hatókör, ki írja), újratelepítés, centralized-tiltás, példa | `L33-D1`–`D6`, `L33-D10` |
| `docs/{hu,en}/installation.md` | „A telepített verzió: `alespec-install.json`” (`:81`) | a `training_mode` kulcs | `L33-D4` |
| `docs/{hu,en}/upgrade.md` | „Mit szeretnél?” tábla (`:7`), „Hibaelhárítás” (`:34`) | sor: gyakorló módból teljesre (újratelepítés kapcsoló nélkül, `OFF` sor); a hibaüzenet sora (`--training-mode only works with --sdd-mode isolated.`) | `L33-D5`, `L33-D6` |
| `docs/{hu,en}/self-healing-loops.md` | bevezető (`:1–4`) | egy bekezdés: gyakorló módban a két hurok nem fut (link az `installation.md` alszakaszára) | `L33-D2` |
| `docs/{hu,en}/centralized-ci.md` | „Mi a központosított SDD” (`:18`) | egy mondat: a gyakorló mód itt nem választható | `L33-D6` |
| `docs/{hu,en}/full-flow.md` | a példa-folyam `05` (`:311`) és `07` (`:323`) lépése, a ciklusvég (`:332`) | egy-egy mondat-utalás a gyakorló módra | `L33-D2` |
| `docs/{hu,en}/lightweight-flow.md` | „Kötelező validálás” (`:132`) és „A kötelező validálás, a bemenetek és az írási határ” (`:139`) | egy mondat-utalás | `L33-D2` (`Q3`) |
| `docs/{hu,en}/skills-and-agents.md` | `as-analyze` (`:17`), `as-validate` (`:19`), `as-validate-quick-flow` (`:20`) sorai | „gyakorló módban rövidített változat” megjegyzés | `L33-D2` |
| `docs/{hu,en}/troubleshooting.md` | „Tünet, ok, teendő” | a centralized-hiba sora | `L33-D6` |
| `README.md`, `README-HU.md` | „Telepítés” (`:45–64`) | egy mondat a gyakorló módról a flag-példa mellett, link az `installation.md`-re | `L33-D1` |
| `ale-spec-directory-structure.md` | a `prompts/skills-*` leírása (`:38`) | a `training/` alkönyvtár | `L33-D3` |
| `ale-spec-directory-structure.md` | script-tábla (`:152` `doc_parsers.py`, `:162` `phase-commit.py`, `:196` `alespec-version.py`, új sor), az `alespec-install.json` leírása (`:269`) | a `training_banner.py` sora; a `phase-commit.py` blokk-írása; az `(training mode)` jelölés; a `training_mode` kulcs | `L33-D4`, `L33-D10` |
| `docs/{hu,en}/alespec-sdlc.md` | `:16` (a dev-teszt javító hurka), `:272–279` (a teljes kör, `as-test-reviewer`, a PR köre) | egy mondat: gyakorló módban a validálás egy kör, `as-test-reviewer`, hurok és deploy nélkül; link az `installation.md` alszakaszára | `L33-D2` |
| `docs/{hu,en}/conventions.md` | bevezető, `:27` (`Review and merge` / `PR submission`), `:89–91` („mind a négy elemzés”) | félmondat a gyakorló módról (két elemzés); gyakorló telepítésben a fájl a figyelmeztető blokkal kezdődik | `L33-D2`, `L33-D10` |
| `docs/{hu,en}/quick-start.md` | „Feladatlista és ellenőrzés” (`:100–109`) | egy mondat: gyakorló módban két elemzés, egy javító lépés, újraelemzés nélkül | `L33-D2` |
| `improvements/framework-development.md` | 6.1 / 6.7 | a `T0/training-mode/*` esetek; az új kapcsoló T1/T1′-esetei a meglévő szabály szerint | `L33-D7` |
| `improvements/meta-improve-prompts.md` | „A prompt fájlok” (`:58`), „Determinisztikus kapu- és segéd-scriptek” (`:144`), „A promptok aktuális állapota” (`:416`) | a `training/` változatok sora; a `training_banner.py` és a `phase-commit.py` új lépése; a kör összefoglalója; az ellenőrzési listába: egy `05`/`07`/`validate-quick-flow`-változásnál a gyakorló változat igaz-e még | `L33-D2`, `L33-D3` |
| `docs/{hu,en}/plugins.md` | a fázisonkénti pont-tábla (`:48`), az `analyze_scan` sora (`:81`), a kilépő kódok táblája (`:149`) | egy mondat: gyakorló módban a pontok ugyanúgy futnak, a `FAIL_FIXABLE` tételeit nem hurok, hanem az egyetlen javító lépés / a hibaleírás veszi át | `L33-D2` |
| `docs/{hu,en}/quality-gates.md` | `FAIL_FIXABLE` (`:17`), „Leállási korlát” (`:76`) | egy mondat-utalás: gyakorló módban nincs javítási kísérlet | `L33-D2` |
| `docs/{hu,en}/cycle-artifacts.md` | `analyze/analyze-report.md`, `analyze/iter-NN/` (`:26–28`) | gyakorló módban egy iteráció, egy `iter-01`; a szeletek közül egy összevont elemzés bemenete | `L33-D2` |
| `docs/{hu,en}/cycle-artifacts.md` | bevezető | gyakorló módban minden ciklus-fájl, a `roadmap.md` és a `conventions.md` a piros figyelmeztető blokkal kezdődik (a blokk mintája) | `L33-D10` |
| `docs/{hu,en}/concepts.md` | „önjavító hurok” szójegyzék-sor (`:26`) | félmondat: gyakorló módban nem fut | `L33-D2` |
| `docs/{hu,en}/model-selection.md` | `:17–26` | nem érintett (mérve: ugyanazok az ágensek, ugyanazzal a modellel; csak a hívásuk száma kevesebb) | — |
| `docs/{hu,en}/process-diagram.md` | a `05` / `07` hurok-ága (`:61`, `:118–143`) | nem érintett (mérve: az ábra a teljes folyamatot mutatja; a gyakorló módot az `installation.md` írja le — az ábrába külön ág nem kerül) | — |
| `docs/{hu,en}/routes.md`, `existing-project.md`, `living-docs.md`, `platform-integration.md`, `docs/{hu,en}/README.md` | — | nem érintett (mérve) | — |
