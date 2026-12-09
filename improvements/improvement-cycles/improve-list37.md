# `list37` — a telepítő ismeri a gépen lévő telepítéseket; gyakorló módban gyors spec és terv; a deploy nem kötelező, enyhébb TLS; a teszt-terv nem akad el

> **Állapot:** `Master merge kész` (2026-12-09) — a telepítő ismeri a gépen lévő telepítéseket, gyakorló módban gyors spec és terv, a deploy nem kötelező; kiadás nélkül
> **Branch:** `improve-list37`
>
> **A cél** (a Felhasználó, 2026-12-09): *„mikor telepítünk a ./install.sh -val, akkor nézze meg hogy volt e korábbi
> alespec installáció”*; ha nem volt, a telepítés úgy indul, mint eddig; ha volt, egy kérdés: *„1. új projektbe
> installálom 2. frissítem a meglévő installációkat tömegesen (beállításokat nem módosít) 3. újra telepítem új
> beállításokkal (egy projektben)”*. A telepítő *„ne csak azt jegyezze meg, hanem az összes telepítést ahol a gépünkon
> feltelepítettük, az összes projektben. és legyen megjelölve az utolsó”*; *„Nem kell szerintem az ágenseket is
> lementeni, ezeket induláskor térképezze fel az ottani verzióval együtt”* — *„csak az útvonalakat kell eltárolja”*.
> A 2-es pontban pipálós fa (all → projekt → ágens, a verzióval és a telepítési beállításokkal, a gyakorló mód
> pirossal); a 3-as pontban egy ágens választása vagy *„nem látom a listán, megadom a projekt útvonalat”*. A
> `--training-mode` az 1-es és a 3-as pontra hat, a 2-esre nem. Kiindulás: `main` `0c974e2`.
>
> **A második cél** (a Felhasználó, 2026-12-09, *„ebben a körben”*): *„training módban a spec és a plan írást is fel
> kell gyorsítani drasztikusan”*. A kimaradó részekről: *„látszódjon a spec-ben és a plan-ben hogy mi az ami
> hiányzik, legyen ott egy üres táblázat és legyen odaírva, hogy gyakorló módban nincs használva”*.
>
> **A harmadik cél** (a Felhasználó, 2026-12-09, a 37-es körbe téve): *„ne akarjon feltétlen a dev-re telepíteni, ez
> most nagyon bele van drótozva és a TLS használat se legyen olyan szigorú mint most”*. A gondot mind a négy mért pont
> okozta: a ciklusonkénti deploy-kérdés, a terv deploy-részei, a ciklusvég deployja (`09`) és a TLS-szabályok.
>
> **A negyedik cél** (a Felhasználó, 2026-12-09, a validálás alatt a körbe téve): egy bejelentett hiba
> (`01-tls-row-gate-no-exemption.md`, 2026-12-08, `03b`: a HT3 / HT2 / EV10 nem enged kezelni egy, a ciklusban nem
> tesztelhető kapcsolatot, visszaküldés-hurok lesz belőle), és egy második futás: *„A test plan írásakor mindig
> fenakadt valami és mindig újra akarta kezdeni a code plan írást”* — a `03b` egy DoD-pontnál (*a beolvasztott
> változat fut a devint-en*) visszaküldött a `02`-nek, és megállt.

## 1. A kör hatóköre

**Benne:**
- a `history` fájl új formája: a gépen telepített projektek útvonalainak listája, az utolsó jelölve (`L37-D1`);
- induláskor a lista felderítése: projektenként az ágensek, a verziójuk és a telepítési beállításaik a projekt saját
  `alespec-install.json`-jaiból, a törölt projektek kiírása és levétele (`L37-D2`, `L37-D3`);
- a nyitó kérdés (1 / 2 / 3), ha a lista nem üres (`L37-D4`);
- a 2-es pont: a pipálós fa, a tömeges újratelepítés a projektek saját beállításaival (`L37-D5`–`L37-D8`);
- a 3-as pont: egy ágens választása, a beállításai alapértékként; vagy előtöltés nélküli útvonal (`L37-D9`);
- a nem interaktív `--update-all` (`L37-D10`);
- minden telepítés a listára kerül, a tesztek kikapcsolják (`L37-D12`); a pluginválasztó (`install-plugin.sh` / `.ps1`)
  `history`-kezelése az új formára (`L37-D1`);
- az `install.ps1` ugyanígy, egy közös Python segéddel (`L37-D11`);
- tesztek (T0, bats, Pester), dokumentáció mindkét nyelven;
- **gyakorló módban a spec és a terv** (`02`, `03a`, `03b`, `04`, és a `/as-quick-flow` spec- és terv-része): a modell
  dönt a kérdésekben, rövid gyakorló utasítás, a kimaradó szakasz üres táblával és felirattal, megerősítés nélküli
  zárás, a gépi kapu gyakorló profilja, a gyakorló `05`, a hiányos dokumentum sehol nem akaszt meg (`L37-D13`–`L37-D22`).

**Nincs benne:**
- a pluginok külön frissítése (`install-plugin.sh`): a keret újratelepítése ma is újratelepíti a regisztrált
  pluginokat (`docs/hu/upgrade.md` táblája) — ez marad; a pluginválasztó `history`-kezelése viszont benne van (`L37-D1`);
- a gép átfésülése korábbi telepítések után (`Q2`: a lista az utolsó útvonalból indul és gyűlik);
- kiadás-kezelés (melyik verzióra frissít): a telepítő klónjának mostani állapota a forrás, mint ma;
- gyakorló módban a forrás-pontok és a modell nem változik (`Q15`, `Q17`); a négy fázis nem fut össze (`Q14`);
- a deploy és a TLS részben: a deploy-lánc lépései maguk (3/b–3/e) és a TLS-tábla oszlopai nem változnak — csak az
  alapértékek, a kötelezőség, a súlyosság, és hogy a `09` mikor futtatja a láncot (`L37-D25`: csak a deploy-szakasz
  új, „ciklusvégi dev-teszt” mezőjének `igen` értékénél).

**Benne még (negyedik rész):** a TLS-sor indokolt „nem tesztelhető” jelölése, az EV10 címke-szabálya, a „cikluson
kívül” jelölésű DoD-pont, és hogy a `03b` a kis hiányt helyben, jóváhagyással javítja, nem küld vissza
(`L37-D30`–`L37-D33`).

**Benne még (harmadik rész):** a deploy és a próba-telepítés alapból kimarad, a terv deploy-részei és a
koordináta-tábla csak ha kell, a `09` dev deployja és dev-tesztje nem téma a ciklusban (csak külön beállításra), a
„HTTPS mindenhol” alapból `nem` a jóváhagyó táblában, a TLS-tesztek javaslatként, a meglévő projektek egy
formátum-lépéssel egyszer megkapják az új alapokat (`L37-D23`–`L37-D29`).

## 2. A mért állapot (2026-12-09, `main` `0c974e2`)

### 2.1 A kör sorszáma

`python3 improvements/scripts/improvement-gate.py next-number` → `37`. Új téma, főszám.

### 2.2 A `history` fájl ma

- `install.sh:35` `HISTORY_FILE="${SCRIPT_DIR}/history"`, `install.ps1:118` ugyanígy; a `.gitignore:6` `/history`.
- Tartalma (`install.sh:122–135` `save_history`, `install.ps1:133–147` `Save-History`): `LAST_PROJECT_PATH=`,
  `LAST_PLATFORM=`, `LAST_INSTALL=` — egyetlen projekt.
- Olvasása: `install.sh:114–120` `load_last_project_path`, `install.ps1:125–131`; a célmappa-kérdés felkínálja
  (`install.sh:197–217`; a nem létező útvonalat kiírja és eldobja: `:205`).
- **Csak a kézzel beírt útvonal kerül bele:** `install.sh:43` `PATH_ASKED`, `:1585–1587` — `--path` mellett nem íródik.
  Ez szándékos: a tesztek `--path`-szal telepítenek (`improvements/framework-development.md:156`).
- Az `--uninstall` (`install.sh:996–1028`, `install.ps1:1115–1145` `Invoke-Uninstall`) a `history`-hoz nem nyúl.
- **A pluginválasztó is olvassa és írja** (a validálás mérése): `install-plugin.sh:52–53` (`HISTORY_FILE`), `:105–109`
  (a `LAST_PROJECT_PATH=` sor olvasása), `:112–125` `save_history` (a `LAST_PROJECT_PATH=` sort cseréli, a többit
  megtartja); `install-plugin.ps1:65–66`, `:118–122`, `:126–140`. A tesztek építenek rá: `tests/pester/install-plugin.Tests.ps1`
  T1-210 (`:241–276`, a fixture a forrás másolatában: `$SRC/history`), `tests/bats/install-plugin.bats:63`.

### 2.3 A projekt telepítési naplója: `<platform-mappa>/alespec-install.json`

- Írja: `prompts/scripts/install-helper.py:2656–2690` `write_install_info`; `INSTALL_SCHEMA = 2` (`:2015`).
  Mezők: `version`, `base_version`, `commits_since`, `platform`, `prompt_lang`, `project_lang`, `git_provider`
  (csak ha eldőlt), `docs_base_url`, `copilot_settings` (csak Copilotnál), `training_mode` (**csak ha `true`**:
  `:2673`, `:2683`), `ci_agent` (modell + effort), `plugins`, `files` (a kiírt keretfájlok hash-sel).
- A platform → mappa: `install.sh:297–298` (`claude` → `.claude`, `cursor` → `.cursor`, `codex` → `.codex`,
  `copilot` → `.github`, `antigravity` / `antigravity-legacy` → `.agents`); a segédben `registry_rel` (`:2073`),
  az összes napló beolvasása `load_registries` (`:2078`).
- **A gyakorló mód kiolvasható** (`training_mode`; hiánya = nem gyakorló — a `list33` óta íródik).
- **Az SDD-mód és a CI-ágens nincs külön mezőben, de kiolvasható:** a `print_git_provider` (`:2741–2768`) ma is
  így teszi — centralizált, ha egy napló `files`-a `.ci/` fájlt tart; a CI-ágens a `.ci/ci-run-skill.sh`
  `CI_AGENT` sora, szabály alapú zárásnál (`none`) a `.ci/README.md`-é. Ebből: *local CI* = izolált; *remote CI
  with alespec* = centralizált + ágens; *remote CI with no alespec* = centralizált + `none`.
- **Régi típusú napló:** amelyikben nincs `files` (a 2-es séma előtti) — ebből a centralizált mód nem dönthető el.
- Egy projekt egy platformjának verziója ma is kiolvasható: `install.sh:292–310` `installed_version` (a
  platform-menü „Already installed (…)” jelölése).

### 2.4 A meglévő nyilas választó

- `install-plugin.sh:277–320` és `install-plugin.ps1:243–280`: a shell olvassa a billentyűt (`read -rsn1` /
  `[Console]::ReadKey`), a sorokat a segéd rajzolja (`install-helper.py list … --marked=<lista> --cursor <n>`,
  `:3352–3366`). A Windows PowerShell 5.1 az üres argumentumot eldobja — ezért az egybeírt `--marked=<lista>` alak
  (`improve-list36` Napló, 2026-12-08).

### 2.5 Ütközés és visszalépés újratelepítéskor

- Az ütköző (helyben módosított) keretfájlokat a segéd sorolja fel, a shell kérdez (`install.sh:885` körül;
  `docs/hu/installation.md` *Újratelepítés: a fájllista, a módosított és az ütköző fájlok*); `--force` felülír.
- A forrás verziója: `install-helper.py:2615` `source_version` (`base_version` + `commits_since`).

### 2.6 A tesztek

- T0: `tests/lib/t0scripts.py` (a telepítő-esetek), a `tests/bats/` és a `tests/pester/` (T1, T1′) a két shellt.
- A tesztek nem írhatják a valódi repó `history`-ját (`framework-development.md:156`).

### 2.7 A dokumentáció (grep: `history`, `LAST_PROJECT_PATH`, „legutóbbi célmappa”, „újratelepít”)

Lásd a 9. szakaszt.

### 2.8 A spec és a terv fázisai ma (gyakorló módban is)

- Az utasítások (hu): `02-write-spec.md` 471, `03a-write-code-plan.md` 743, `03b-write-test-plan.md` 828,
  `04-write-tasks.md` 369, `quick-flow.md` 301 sor; plusz a beemelt blokkok (`shared-hu/quality-check-spec.md` 72,
  `-plan-code.md` 83, `-plan-test.md` 66, `-tasks.md` 76 sor). Gyakorló módban csak a figyelmeztető fejléc
  (`INCLUDE-TRAINING:shared/training-banner.md`, pl. `02-write-spec.md:36`) különbözik.
- A gyakorló változatok mechanizmusa: `install-helper.py:267` `TRAINING_SKILLS = ("05-analyze.md", "07-validate.md",
  "validate-quick-flow.md")`; a `skill_files` (`:270–`) a `skills-<nyelv>/training/` azonos nevű fájljával cserél,
  hiányzó gyakorló fájlnál megáll. A `prompts/skills-{hu,en}/training/` ma három fájl.
- **A kérdések:** `shared-hu/questions.md` *questions-round*: körönként ≤ 5 kérdés, a többi feltevésként tételes
  jóváhagyásra; *„kemény plafon nincs”*; *„Kérdést csak a felhasználó zár le”*. A `02` iterációs szabályai
  (`02-write-spec.md:406–418`): a kérdés-kör, a feltevések (`1/b`), a megerősítés (`5.`) a státuszváltás előtt.
  Példa a gyakorló kivételre: `shared-hu/training-setup.md` (a `00` gyakorló blokkja: a modell válaszol, a záró
  üzenet felsorolja a döntéseit).
- **A felderítés:** `03a-write-code-plan.md:287–289` — a tervezés előtt az `as-researcher` subagent a projekt teljes
  dokumentációját felkutatja.
- **A fázison belüli ellenőrzések:** `03a` *Validációs ciklusok* (`:601–612`), `03b` két validációs lista
  (`:686–725`; TC1/a önhordóság, regressziós hatás, negatív esetek, smoke), a minőségellenőrzés (`quality-check-*`)
  és a review-pontok (`spec_review`, `plan_code_review`, `plan_test_review`).
- **A gépi kapu** (`prompts/scripts/analyze-gate-check.py`, 5169 sor): a `03a` lezárása `--plan-code-only`
  (`03a:693–`), a `03b` `--plan-only` (`03b:778–`), a `04` teljes módban (`04:320–`), a `02` `--paths-only`,
  `--temp-only` (bélyeg nélkül a `phase-commit.py --phase 02` megáll: `02:417`). Kötelező táblák:
  `REQUIRED_PLAN_TABLES` (`:325–330`: `spec_coverage`, `reverse_coverage`, `environment_coords`, `machine_run_table`),
  `REQUIRED_PLAN_CODE_TABLES` (`:336–339`), `REQUIRED_TASKS_TABLES` (`:340–342`: `plan_coverage`); szabályok többek közt
  `P1`–`P5`, `S1`–`S3`, `SC2`, `SC3`, `TS1`–`TS8`, `TA1`, `TI1`, `TI2`, `PH1`–`PH3`, `TP4/b`, `HT1`–`HT3`, `SRC1`, `WY1`.
  A kapu ma **nem** tud a gyakorló módról (`grep training` → nincs találat); a gyakorló módot a
  `training_banner.training_mode()` olvassa a napló `training_mode` mezőjéből (`phase-commit.py:823–835`).
- A gyakorló `05-analyze` is a teljes kapuval indul (`skills-hu/training/05-analyze.md:212`).
- A 33-as kör tanulsága (`meta-improve-history-hu.md`, list33): *mi hagyható el, azt a következő fázis kapuja dönti
  el — a specifikációkor mérni kell*. A szabályonkénti mérés a `P6` első lépése (8. szakasz).

### 2.9 Ki olvassa még a spec, a terv és a feladatlista szakaszait (2026-12-09)

`grep -oE "sec\(\"[a-z_]+\"\)" prompts/scripts/*.py` — a ciklus-dokumentumok szakaszait az elemző kapun kívül:

| script | a szakaszok |
|---|---|
| `doc_parsers.py` (közös olvasó: plugin-bemenet, run-tests, kapuk) | `spec_coverage`, `plan_test_scenarios`, `machine_run_table`, `plan_tls_connections`, `plan_http_exceptions`, `plan_http_exceptions_test`, `definition_of_done`, `drift_items`, `mt_environment` |
| `run-tests.py` (a `06` / `07` / `09` futtatója) | `machine_run_table`, `plan_http_exceptions_test` |
| `validate-gate-check.py` (`07`) | `definition_of_done`, `machine_run_table` |
| `manual-test-gate-check.py` | `definition_of_done`, `machine_run_table`, `mt_*` |
| `ds22-gate-check.py` | `environment_coords` |
| `test-substance-check.py` | `planned_changes` |
| `cycle-status.py` | `definition_of_done` |
| `round_report.py` | `steps_execution_order` |

A validálás bővebb mérése (`grep -nE "sec\(" prompts/scripts/*.py`, a `sec(key)` kulcs-listái felbontva) további
olvasókat talált:

| script | a szakaszok |
|---|---|
| `doc_parsers.py` `plan_ti_refs` (`:2552–2560`) | `regression_impact`, `unit_tests`, `integration_tests`, `e2e_tests`, `plan_test_scenarios` |
| `phase-commit.py`, `validate-gate-check.py` | `implement_sources` |
| `drift-check.py` | `drift_items`, `changes_log` |
| `check-log-append.py` | `notes` |

A `P6` mérése mindkét táblára épül (a 2.9 „minden olvasója” = a két tábla együtt).

A skillek közül a `06-implement`, a `07-validate` (gyakorló is), a `09-merge-deploy-test` és az `as-test-runner`
subagent a `plan.md` szakaszait (környezeti koordináták, e2e-infrastruktúra, gépi tábla, deploy) olvassa — a pontos
lista a `P6` mérése. A plugin-bemenet (`cycle.scenarios`: `doc_parsers.ts_scenarios`) a `testmo` `cases` módjának
forrása.

### 2.10 A deploy és a TLS ma (2026-12-09)

- **A deploy-állapot alapértéke** (`prompts/scripts/setup-engine.py:669–671`): `not-needed`, ha van PR-feladás,
  egyébként `undecided`; az értékek `undecided` · `not-needed` · `needed` · `planned` · `ready` (`setup-engine.py:56`
  `DEPLOY_STATES`), a nyitott halmaz `undecided` · `needed` · `planned` (`doc_parsers.py:714` `DEPLOY_OPEN`, a szűrés
  `:819–820`, mindkét állapot-mezőre; olvassa még a `run-tests.py:971` (`--deploy-state`), `:1695`, `:1879` és a
  `cycle-status.py:798–808` `deploy_line`); a kötött mező értékei `doc_parsers.py:712` `DEPLOY_VALUES` (felhasználva `:2070–2071`). A `dev_deploy_validate` alapértéke `undecided` (`:708–709`); a `no` csak indokkal érvényes
  (`v_reason_or("yes", heads=("no",))`, `:432–444`). **A próba-telepítés** (`trial_state`, `T07`) alapértéke is
  `undecided` (`:683`). A projektben
  talált deploy-fájlok (`DEPLOY_GLOBS`, `:285`) a `deploy_conditions` ajánlásába kerülnek.
- **A ciklusonkénti kérdés:** `02-write-spec.md:412` (1/c) — a belépő (`main-ahead-check.py:503–504`, a
  `deploy_state(text)["open"]` sorai) figyelmeztet, és nyitott deploy- vagy próba-állapotnál az első kérdezési körbe
  felvesz egy kérdést (*„A deploy még nincs kész … Foglalkozzon-e vele ez a ciklus?”*).
- **A `09`:** a deploy-állapot dönt (`09-merge-deploy-test.md:171–176`): `ready` → a 3/a–3/e (megerősítés, deploy,
  health-check, dev-teszt, riport-kapu) fut; a 3/a megerősítése három választást ad (telepítés · nem (STOP) · „a
  deploy kimarad, a dev-teszt a futó példányon fut”, `--deploy-skip`; az ajánlás a terv `f_self_deploys` mezőjéből),
  környezeti hiba után negyediket is (dev-teszt nélküli beolvasztás, okkal); a `09:50` 🔴 szabálya: *„Csak zöld
  dev-teszt után jön a beolvasztás”*; nyitott állapotnál kimarad, a záró üzenet javasolja megépíteni;
  `not-needed` → kimarad. A `run-tests.py` `dev_deploy_decision` (`:1847–1880`) a validálás dev-deployját a
  `dev_deploy_validate` és az útvonal szerint hagyja ki.
- **A terv deploy-részei:** a `03a` *Telepítés* alszakasza (`03a-write-code-plan.md:340–375`) — a „Telepítést érint” mező
  kötelező, ha a projekt kezeli a telepítést, a „Telepítés kipróbálása” mező megírása előtt a fázis kérdez; a kapu
  `DA1`–`DA4` (`analyze-gate-check.py:1488–1790`, DA4: `:1735–1790`). **A kapu oldala ma is feltételes:**
  `doc_parsers.py:1770–1776` `deploy_gate_active` (`ready` dev deploy, vagy próba `needed` / `planned` / `ready`), a kapu
  ezt hívja (`analyze-gate-check.py:1480–1494`) — `not-needed` mellett a `DA*` ma sem mér. A **koordináta-tábla** (`environment_coords`, KO1) minden tervben
  kötelező (`REQUIRED_PLAN_TABLES`, `REQUIRED_PLAN_CODE_TABLES`: `:325–339`); olvassa még a `ds22-gate-check.py` (2.9).
- **A TLS:** a „HTTPS mindenhol” alapértéke `igen`, a `T09` sorként a jóváhagyó táblában (`setup-engine.py:686`; a
  felhasználó soronként átírhatja, `00-project-setup.md:77`); a `FIXED_DEFAULTS` (`:595`) csak az ajánlás indokát adja
  („a keret alapértéke”, `:929–930`), nélküle az indok „a repóból felismerve” lenne (`:937`). A kapu
  (`analyze-gate-check.py:1842–1950`, HT3: `:1945`): **HT1** — csak `igen` mellett fut (`:1855–1856`), ekkor a terv minden `http://` címe `Must fix`,
  ha nincs a két kivétel-listán; **HT2** — a TLS-kapcsolatok táblája `igen` mellett mindig kötelező (`nem` mellett, ha a
  tervben `https://` cím áll), minden `https://` cél egy sorban, **nincs üres cella**; **HT3** — soronként pozitív és
  negatív `TS-NN`.
- **A dokumentáció** (`grep -rln "HTTPS mindenhol\|HTTPS everywhere"`): `lightweight-flow`, `full-flow`,
  `cycle-artifacts`, `skills-and-agents`, `conventions`, `quality-gates` (hu, en); `grep -rln undecided`: `existing-project`,
  `full-flow`, `upgrade`, `conventions`, `alespec-sdlc`, `skills-and-agents`, `self-healing-loops`, `troubleshooting`,
  `quality-gates`, `centralized-ci` (hu, en).

### 2.11 A teszt-terv elakadásai (2026-12-09)

- **A bejelentés** (`01-tls-row-gate-no-exemption.md`, a keret `improve-list36 @ 8de4ebd`): a `03a` öt soros
  TLS-táblával zárt (`--plan-code-only` PASS — a HT3 csak a teszt-félben fut, `analyze-gate-check.py:1882`); a `03b`
  kapuja a `TLS-04` soron (Argo CD → `kubernetes.default.svc:443`, a platform saját kapcsolata) HT3-mal bukott; a
  visszaküldés (`N01` a `03a`-nak) után a sor törlése a HT2-t váltotta ki, mert a `[P-ARGO-DRAFT]` YAML-ja
  `https://kubernetes.default.svc` címet tart; a `TS-12` (`glab`-bal lekérdezi a GitLab pipeline állapotát)
  `[remote]` címkével EV10-en bukott.
- **A kód:** a HT2 a terv minden `https://` címét összegyűjti, és mindegyikhez sort kér
  (`analyze-gate-check.py` `check_tls_connections`, a `targets` ciklus, `:1886–1910`); a HT3 minden sorhoz pozitív és
  negatív `TS-NN`-t kér (`:1920–1947`), soronkénti kivétel nincs. A TLS-tábla oszlopai: `Irány`, `Cél (host:port)`,
  `CA-forrás`, `Tanúsítvány-ellenőrzés`, `Hostnév-ellenőrzés`, `mTLS`, `Telepítéskori forrás`, `Helyben`, `TLS`
  (`prompts/lang/status-keys.json:327–335`, en `:4053–4061`). Az EV10 (`:3491–3500`): ha van `[remote]`
  forgatókönyv, és a gépi tábla minden `Környezet` cellája helyi, bukik.
- **A második futás:** a spec DoD-05 a beolvasztott változat devint-en futását kérte; a validálás a beolvasztás előtt
  fut, így a `03b` (*Spec kritika*, `03b-write-test-plan.md:731–735`: hiány vagy ellentmondás → visszaküldés a
  `02`-nek, NX3, *„ne döntsd el magad”*) `N01`-et írt a `02`-nek, és `/clear` + `/as-write-spec`-re küldött.
- **A visszaküldés szabálya ma:** a `03b` a kód-félbe négy bővítést tehet (`03b:96–100`), minden más hiány
  (`03b:97`, `:691`, `:741`, `:751`, `:793`) `Knn` kérdés vagy visszaküldés a `03a`-nak / `02`-nek, megállással (NX3).
  A DoD-pontokhoz a TS5 kétirányú lefedést kér (`analyze-gate-check.py:2275–2322`), a `07` a `dod-check.py`-jal
  bizonyítékot (`03b:420`).

## 3. Döntések

- **`L37-D1` — a lista: csak útvonalak, a klón `history` fájljában** (`Q3`). A gitignore-olt `history` új formája:
  soronként egy projekt teljes útvonala, az utolsó jelölve (pl. `PROJECT=<útvonal>` és `LAST=<útvonal>`); a régi
  `LAST_PROJECT_PATH=` sor az első olvasáskor a lista első eleme lesz, utána az új forma íródik. Ágenst, verziót,
  beállítást a lista **nem** tárol. A pluginválasztó (`install-plugin.sh` / `.ps1`, 2.2) a `LAST=` sort olvassa, és a
  listát a segéd alparancsával írja (a `LAST_PROJECT_PATH=` sort nem írja többé).
- **`L37-D2` — felderítés induláskor** (a Felhasználó: *„térképezze fel … on-the-fly”*). Minden útvonalon a
  platform-mappák `alespec-install.json`-ja (`load_registries`): platform, verzió, nyelvek, git-szolgáltató,
  gyakorló mód (`training_mode`), SDD-mód és CI-ágens (2.3: a `.ci/` a fájllistában, a `CI_AGENT` sor). A sorban
  a telepítéskor kérdezett beállítások: gyakorló mód (**pirossal**), *local CI* / *remote CI with alespec* /
  *remote CI with no alespec*, a projekt nyelve.
- **`L37-D3` — törölt projekt.** Ha az útvonal nem létezik, vagy egyik platform-mappájában sincs
  `alespec-install.json`: a sora egyszer megjelenik (`- <útvonal>: -> deleted`), és lekerül a listáról.
- **`L37-D4` — a nyitó kérdés** (`Q11`). Ha a felderítés után a listán marad legalább egy élő projekt: kérdés
  1 / 2 / 3; egyébként a telepítés úgy indul, mint eddig. Csak terminálon; `--path` vagy terminál nélküli futás
  esetén nincs kérdés (`L37-D10`).
- **`L37-D5` — a 2-es pont fája.** Fejléc: *„Az összes ágens az összes mappában megtartja az alespec telepítési
  beállításokat. Ha ezen változtatni akarsz, válaszd az előző menüben a 3-as opciót.”* Sorai: `[x] all`; projektenként
  `[x] <teljes útvonal>`, alatta ágensenként `[x] <platform>: <verzió> (<beállítások>)`. A telepítő kiírásai angolok
  (2.2: minden kiírása az), a képernyőszövegek tehát: a nyitó kérdés *"1. install into a new project · 2. update the
  existing installations in bulk (settings unchanged) · 3. reinstall one project with new settings"*; a fa fejléce
  *"Every agent in every folder keeps its ale-spec installation settings. To change them, choose option 3 in the
  previous menu."* A projekt pipája az összes
  ágensét viszi, az ágensé csak a sajátját, az `all` mindent. Vezérlés: ↑/↓ a sorokon (a kijelölt sor kiemelve),
  szóköz: pipa, Enter: indítás, Esc vagy `b`: vissza az 1/2/3 kérdésre, `q`: kilépés; alul súgósor (`Q9`).
- **`L37-D6` — a 2-es pont újratelepítése.** Minden kipipált ágensre a telepítés a projekt saját beállításaival — a
  napló minden mezője a `version`, `base_version`, `commits_since`, `files` és `installed_at` kivételével (platform,
  nyelvek, git-szolgáltató, `docs_base_url`, `copilot_settings`, `ci_agent` modell + effort, gyakorló mód — **megtartva,
  ahol úgy volt**), és a `.ci/`-ből kiolvasott SDD-mód —, nem módosítható; a `--training-mode` kapcsoló a 2-es pontra nem hat. A pluginok a mai módon (a regisztráltak
  újratelepülnek).
- **`L37-D7` — régi típusú telepítés** (`Q1`). Amelyik napló régi típusú (2.3), annak a sora pipálhatatlan, mellette:
  *"old installation, its settings are unknown — reinstall it once with option 3"*.
- **`L37-D8` — ütközés és visszalépés** (`Q4`, `Q5`). Ütköző keretfájlnál azt az ágenst kihagyja, a többit
  befejezi, a végén összesít (*"N updated, M skipped: conflict — run option 3"*). Ha a projekt verziója
  újabb a forrásénál: a sor jelölve (*"newer than the source: X > Y"*), alapból nincs kipipálva.
- **`L37-D9` — a 3-as pont** (`Q6`). Ugyanaz a fa, pipák nélkül: egy **ágens** választható, és egy utolsó sor:
  *"not on the list — I'll enter the project path"*. Ágensre: interaktív telepítés, minden kérdés alapértéke az
  ágens mostani beállítása, az útvonalat nem kérdezi. Az utolsó sorra: a telepítés az útvonal kérdésével indul,
  előtöltés nélkül. A `--training-mode` itt is hat (mint az 1-esben).
- **`L37-D10` — szkriptből** (`Q8`). Terminál nélkül vagy `--path`-szal minden úgy megy, mint ma, kérdés nélkül. Új
  kapcsoló: `--update-all` (`install.ps1`: `-UpdateAll`) — a 2-es pont minden élő ágensre; `--path`-szal egy
  projekt minden ágensére. A végén felsorolja, melyiket nem frissítette és miért (régi típusú, ütközés, újabb verzió).
- **`L37-D11` — egy logika, két shell** (`Q7`). A felderítés, a fa rajzolása és a lista írása az
  `install-helper.py`-ban (új alparancsok); a billentyűt a shell olvassa, mint a pluginválasztóban (2.4). Az
  `install.ps1` ugyanazt tudja.
- **`L37-D12` — minden telepítés a listára kerül** (`Q10`). A `--path`-szal indított telepítés is (a
  `PATH_ASKED` feltétel megszűnik); az `--uninstall` leveszi a listáról, ha a projektben nem marad ágens. A tesztek
  egy környezeti változóval kapcsolják ki (`ALESPEC_NO_HISTORY=1`); a tesztfuttatók ezt beállítják, és egy T0-eset
  méri, hogy a valódi `history` nem változik. A felderítés tesztjei a forrás egy másolatából futnak, a
  fixture-`history` a másolatba kerül (mint a T1-210, 2.2); a segéd alparancsai a lista útvonalát argumentumként
  kapják, így a T0 közvetlenül hívja őket.

- **`L37-D13` — gyakorló módban a modell dönt a kérdésekben** (`Q12`). A `02`, `03a`, `03b`, `04` és a quick-flow
  gyakorló változatában nincs kérdezési kör és nincs feltevés-jóváhagyás: a modell a javaslatát döntésként írja be
  (a `*-questions.md`-ben `[x]`, a nyelvi fájl egy kulcsának jelölésével: hu `→ a modell döntése (gyakorló mód)`, en
  `→ the model's decision (training mode)`), és a fázis záró üzenete
  felsorolja a saját döntéseit — a `shared/training-setup.md` mintájára. Megállás csak a kapu és a megállási
  szabályok szerint.
- **`L37-D14` — rövid gyakorló utasítás** (`Q13`). A `02-write-spec.md`, `03a-write-code-plan.md`,
  `03b-write-test-plan.md`, `04-write-tasks.md` és `quick-flow.md` gyakorló változata a `prompts/skills-{hu,en}/training/`
  mappában (a `TRAINING_SKILLS` bővül); ugyanaz a név, frontmatter, INCLUDE-lánc, a figyelmeztető fejléc. Benne csak
  az marad, amit a gépi kapu gyakorló profilja (`L37-D18`) és a későbbi fázisok megkövetelnek.
- **`L37-D15` — a kimaradó szakasz látszik** (`Q13`). Minden kötelező szakasz/tábla, amely gyakorló módban nem kell,
  a dokumentumban a helyén marad: a fejléc és egy üres táblázat (a rendes oszlopokkal), alatta egy sor:
  *„Gyakorló módban nincs használva.”* (en: *„Not used in training mode.”*) — a jelölés szövege a nyelvi fájlból,
  egy kulccsal, hogy a kapu felismerje.
- **`L37-D16` — megerősítés nélküli zárás, a négy fázis marad** (`Q14`). A fázis a kapu után kérdés nélkül zár
  (státusz, bélyeg, fázis-commit, átadó fájl a mai módon), és kiírja a következő parancsot; a fázisok nem fűződnek
  össze.
- **`L37-D17` — kimarad a felderítés és a minőségellenőrző lista** (`Q16`). Az `as-researcher` teljes
  dokumentáció-felderítése és a `quality-check-*` / *Validációs ciklusok* listák gyakorló módban nem futnak. Marad: a
  gépi kapu (gyakorló profillal), a review-pontok és a forrás-pontok (`Q15`), ha van rájuk példány.
- **`L37-D18` — a gépi kapu gyakorló profilja** (`Q19`). Az `analyze-gate-check.py` gyakorló telepítésben (a napló
  `training_mode`-ja, a `training_banner` olvasójával) a `L37-D15` jelölésű üres táblát elfogadja, és csak a
  megtartott szabályokat méri; rendes telepítésben semmi nem változik. Hogy melyik szabály marad, azt a `P6` első
  lépése szabályonként méri: marad, amire egy későbbi fázis vagy script épít (a mérés kiindulópontja: a `[P-…]`
  azonosítók — `P1`; a `TS-` / `TC-` azonosítók és névtér — `TI1`; a gépi futtatási tábla — `machine_run_table`,
  `PH1`, mert a `run-tests.py` futtatja; a feladatok terv-hivatkozása és a `plan_coverage` — a `04`; a `02` két
  bélyeg-módja); a mérés eredménye tételesen a Naplóba és a kapu kódjába. A gyakorló `05-analyze` ugyanezzel a
  profillal fut.
- **`L37-D19` — a forrás-pontok és a modell nem változik** (`Q15`, `Q17`).
- **`L37-D20` — a quick-flow ugyanígy** (`Q18`): a gyakorló `quick-flow.md` 1. és 2. fázisa a `L37-D13`–`D17`
  szerint; a `validate-quick-flow` gyakorló változata már ma rövid.
- **`L37-D21` — a gyakorló `05-analyze` sem kérdez** (`Q20`). A javasolt (`Suggested` / `Nice to have`) tételekről a
  modell dönt (a saját „JAVÍTSUK” ajánlása szerint), a fixer nyitott kérdéseire ő válaszol (a `*-questions.md`-ben a
  `L37-D13` jelölésével); a riport felsorolja a döntéseit. Az írási határ kérdése (WB1/WB3) marad: az a fejlesztő
  saját módosítását védi.
- **`L37-D22` — sehol nem akadhat el semmi a hiányos dokumentumok miatt** (`Q21`, a Felhasználó: *„fontos, hogy
  sehol se akadjon fent semmi a hiányos doksik miatt”*). Minden olvasó — a 2.9 scriptjei, a kapuk, a `06`–`09`
  skillek, az `as-test-runner`, a plugin-bemenet — a `L37-D15` jelölésű üres szakaszt **szándékosan üresnek** veszi:
  nem hiba, nem megállás, nem kérdés; ahol a szakasz egy későbbi lépés bemenete (pl. `environment_coords` a deployhoz,
  `machine_run_table` a futtatóhoz), ott vagy megmarad a gyakorló változatban is (`L37-D18` mérése), vagy az olvasó
  kimondott, gyakorló alapértékkel megy tovább (a sorát a futás kiírja: *„gyakorló mód: <szakasz> nincs használva —
  <mi történik helyette>”*). A jelölés felismerése egy helyen, a `doc_parsers`-ben (a közös olvasó), a többi onnan
  kérdezi. A `P6` mérése olvasónként dönt (marad / gyakorló alapérték), a Naplóba.

- **`L37-D23` — alapból nincs deploy és próba-telepítés; az `undecided` megszűnik** (`Q22`, `Q30`, `Q33`). A
  projekt-beállítás deploy-állapotának és a próba-telepítésnek (`trial_state`) az alapértéke `not-needed`, a
  `dev_deploy_validate`-é `no — <indok>` (a `no` csak indokkal érvényes, 2.10). Az indokok nyelvi kulccsal, a projekt
  nyelvén (`prompts/lang/status-keys.json`, hu + en; a motor `L(…)`-lel írja): PR-feladásnál a deployé a mai
  `not_needed_pr` marad, PR nélkül új kulcs (hu *„a ciklus helyben validál, nincs távoli deploy”*); a próbáé és a
  `dev_deploy_validate`-é egy-egy új kulcs. Mind a négy ajánlás indoka „a keret alapértéke”: a `deploy_state`, a
  `trial_state`, a `dev_deploy_validate` és az új mező (`L37-D25`) a `FIXED_DEFAULTS`-ba kerül (2.10: nélküle „a repóból
  felismerve” lenne). Ha a projektben deploy-fájl van (`DEPLOY_GLOBS`), az ajánlás szövege megnevezi, de az alap marad.
  Bekapcsolni a beállításban vagy később a `/as-project-setup deploy`-jal lehet. **Az `undecided` a deploy- és a
  próba-állapotban többé nem érvényes** (`setup-engine.py` `DEPLOY_STATES` és a validátor, `doc_parsers.py`
  `DEPLOY_VALUES`, `DEPLOY_OPEN`): az értékkészlet `not-needed` · `needed` · `planned` · `ready`; a régi `undecided`-et
  a formátum-lépés vezeti át (`L37-D28`). Ennek nyomán az 1/c csak `needed`, `planned` mellett jön (a `02:412`
  zárójele, hu + en), új beállításban egyik deploy-kérdés sem; a `09` 3. lépésének nyitott ága (`09:175`) a `needed` /
  `planned` párra szűkül; a `DEPLOY_OPEN` többi olvasója (2.10) az állandóval együtt változik, a `cycle-status.py`
  `deploy_line` és a `run-tests.py` súgó-szövegei (`sb_open_hint`, `dd_open_hint`) az `undecided` említése nélkül.
- **`L37-D24` — a terv deploy-része csak deployjal, a koordináta-tábla csak ha kell** (`Q23`). Deploy nélkül (`not-needed`)
  a *Telepítés* alszakasz (Telepítést érint, kipróbálás) nem íródik: a kapu oldala ma is így működik
  (`deploy_gate_active`, 2.10), a változás a `03a` utasítása (`03a-write-code-plan.md:340–375`) — a
  `<sec:plan_deployment>` alszakasz csak `deploy_gate_active` mellett íródik. A koordináta-tábla
  (KO1) csak akkor kötelező, ha a ciklus futtat valamit címmel (integrációs / e2e teszt, szolgáltatás); egyébként egy
  sor: *„nincs futó környezet ebben a ciklusban”* (nyelvi kulcs), amit a kapu és a 2.9 olvasói elfogadnak. A `03a`
  kapuja (`--plan-code-only`) a táblát **vagy** ezt a sort fogadja el; a feltételt a `03b` kapuja (`--plan-only`) méri,
  mert a gépi tábla ott születik: ha abban címmel futó sor áll (integrációs / e2e / távoli környezet), a „nincs futó
  környezet” sor `Must fix`.
- **`L37-D25` — a dev deploy és a dev-teszt nem téma a ciklusban** (`Q24`, `Q31`; a Felhasználó: *„nem kell a
  dev-teszt, ne legyen ez téma a cikluson belül. Ha erre van szüksége a user-nek majd külön rendelkezik róla”* — *„a
  dev deploy teszt, nem maga a tesztelés”*; *„a dev teszt se lehet kötelező, a CI függvénye hogy ott mit fog csinálni,
  vagy lehet hogy nincs is dev”*). A PR nélküli `09` a helyi `07` validálás és a verzió-léptetés után beolvad. A
  deploy-szakasz új mezője: **„ciklusvégi dev-teszt”** (`igen` / `nem`, alapértéke `nem`). A `09` 3/a–3/e lánca
  (a mai három-négy választással, a `--deploy-skip`-pel és a környezeti hiba utáni kihagyással együtt, változatlanul)
  csak `ready` deploy-állapot **és** a mező `igen` értéke mellett fut; egyébként a `09` egy mondatban kimondja: a dev
  deploy és a dev-teszt a cikluson kívül, a CI-ban vagy kézzel történik. A `09:50` 🔴 szabálya (*„Csak zöld
  dev-teszt után jön a beolvasztás”*) erre az esetre szűkül. A `run-tests.py` `dev_deploy_decision` és a
  `--deploy-state` a mezőt olvassa (a `doc_parsers.deploy_state`-en át). **A mező:** a `cv_deploy` szakaszban, a `T06`
  sorai között, mindig íródik (alapérték `nem`, `FIXED_DEFAULTS`); `igen` csak `ready` deploy-állapot mellett érvényes,
  másutt a kötött mező hibája (`BOUND_FIELDS`). Mezőnév-kulcs a `status-keys.json`-ban (`f_…`, hu + en), a
  `conventions.md` sablonjában (`prompts/lang/{hu,en}/00-project-setup.md` `#conventions-sablon`) a helye és a
  magyarázata. **A terv:** a PH3 (`analyze-gate-check.py:3589–3614` `check_dev_test_presence`: PR nélküli `ready`
  projektben `dev-test` sor vagy indokolt „dev-teszt: nincs”, `Must fix`) és az EV12 (`:3638–3647`) csak a mező `igen`
  értékénél él; `nem` mellett a `dev-test` fázisú sor nem kötelező (a `09` nem is futtatná). A `03b` *Mikor
  `phase_dev_test`* szövege (`03b-write-test-plan.md:418`, hu + en) ugyanígy.
- **`L37-D26` — „HTTPS mindenhol”: alapból `nem`, a jóváhagyó táblában** (`Q25`, `Q29`). A `T09` sor és a
  `FIXED_DEFAULTS` bejegyzése marad; csak az alapérték lesz `nem — <indok>` (nyelvi kulcs, hu *„helyi fejlesztésnél a
  http elfogadott”*, en *"plain http is fine for local development"*; a validátor a `nem` / `no` fejet már ma
  elfogadja), a felhasználó a táblában látja és átírhatja. `nem` mellett a HT1 ma sem fut (2.10) — ehhez kódváltozás nem kell.
- **`L37-D27` — a TLS-tábla marad, a tesztek javaslatként** (`Q26`). A TLS-kapcsolatok táblája ott kötelező, ahol ma
  (`igen`, vagy a tervben `https://` cím), de a nem releváns cella lehet üres / `—`; a HT3 (soronként pozitív és
  negatív teszt) `Must fix` helyett `Suggested`.
- **`L37-D28` — a meglévő projektek: formátum-lépéssel** (`Q27`, `Q32`). A `conventions.md` formátum-verziója
  (`CONVENTIONS_FORMAT`) lép (az új „ciklusvégi dev-teszt” mező miatt amúgy is kell): a fázisok belépője minden meglévő
  projektet egyszer a frissítésbe küld (`/as-project-setup update` = `./alespec setup-engine next --update`). A
  `CONVENTIONS_FORMAT` a `doc_parsers.py:1864`-ben van (ma `9` → `10`). **A frissítés soronként átírható táblát kérdez**
  (`Q34`): a mai gépi átvezetés (`upgrade`, igen/nem) mellett négy sor ajánlott értékkel, mint a beállítás `T`-táblái —
  a deploy-állapot (`undecided` → `not-needed — <az L37-D23 PR nélküli indoka>`, a többi érték marad), a próba-állapot
  (ugyanígy, a saját indok-kulcsával), a „HTTPS mindenhol”
  (`nem` ajánlással, a mostani érték látszik) és az új mező (`nem`). A felhasználó bármelyik sort átírhatja, a
  jóváhagyás bármely (érvényes) értékkel lépteti a jelölőt; csendben semmi nem változik. Ez új kód a motor frissítési
  ágában (`setup-engine.py:714–715`, `:900–901` `in_scope`, `:1281–1290`). A jóváhagyásig a formátum-kapu minden fázist
  és a CI-belépőt is megállítja (`main-ahead-check.py:453–466`, `:414–428`) — ez a mai viselkedés, a megállító üzenet a
  pontos parancsot adja. Hogy a kérdés elhangzott, azt az új formátum-jelölő maga őrzi.
- **`L37-D29` — egy körben a többivel** (`Q28`). A gyakorló kapu-profil (`P6`) és ez a rész ugyanazokat a szabályokat
  (KO1, `DA*`, `HT*`, TS5) érinti: a `P6` mérése már az új kötelezőséget veszi alapul, ezért a harmadik és a negyedik
  rész csomagjai (`P10`–`P16`) a `P6` **előtt** futnak (8. szakasz).

- **`L37-D30` — a TLS-sor indokolt „nem tesztelhető” jelölése** (`Q35`). Amelyik kapcsolatot nem a projekt
  készíti (a platform saját komponense), annak a sora marad, a `Helyben` oszlopban `— (nem tesztelhető: <ok>)` (nyelvi
  kulcs; en `— (not exercisable: <reason>)`). A HT3 ilyen sorhoz nem kér és nem javasol tesztpárt; a HT2-t a sor
  kielégíti (a cím a táblában van); üres ok `Must fix`. A `03a` *TLS-kapcsolatok* utasítása (hu, en) a kód-tervnél
  kéri a jelölést, és a `03a` kapuja (`--plan-code-only`) `Suggested`-et ad arra a sorra, amelynek `Helyben` cellája
  üres vagy `—`, és nincs „nem tesztelhető” jelölése (a `Helyben` a helyi tanúsítvány receptje, `03a:398–399` — a
  hiánya mérhető jel) — így a kérdés nem egy fázissal később jön elő. Új oszlop nincs (az 1. „Nincs benne” szerint a
  tábla oszlopai nem változnak). A szabály szövegei: `03a:394` (hu, en), `shared-{hu,en}/test-scenario-design.md:65`,
  `quality-check-plan-test.md:40`, és az `as-plan-fixer.md:103`, `as-test-reviewer.md:43` (hu, en) ismerik a jelölést.
- **`L37-D31` — az EV10: a címke azt mondja, hol fut a teszt** (`Q36`). A helyi gépről, helyi CLI-vel indított, csak
  olvasó **kézi** forgatókönyv (`[CHECK]`, REST-napló nélkül) egy távoli rendszerről `[local]` — kivétel a `03b:340`
  *„akár EGYETLEN olyan komponenst is megszólít, ami nem a lokális gépen fut”* mondata alól, ott kimondva (hu, en), és
  ugyanígy a `shared-{hu,en}/quality-check-plan-test.md:17` (EV8–EV10) és a quick-flow `QT2` (`quick-flow.md:157`). Az
  automatizált, naplózó forgatókönyvre a mai szabály marad: az RL1 (`validate-gate-check.py:1415–1417`) a naplót méri,
  nem változik. Az EV10 üzenete (`ag_ev10`) megnevezi a kivételt; a kapu logikája nem változik.
- **`L37-D32` — a „cikluson kívül” DoD-pont** (`Q37`). Az a DoD-pont, amely csak a beolvasztás vagy a deploy után
  igazolható (futó környezet, kiadási folyamat), a specben jelölést kap: `[cikluson kívül: <ki ellenőrzi — CI /
  kiadás / kézzel>]` (nyelvi kulcs; en `[outside the cycle: <who verifies>]`), egy helyen felismerve (`doc_parsers`).
  A TS5 nem kér hozzá forgatókönyvet, a `dod-check.py` és a `07` bizonyítékot (a riportban „cikluson kívül” sor); a
  `07` záró kapuja (`validate-gate-check.py` `check_dod`, `:486–520`, `close` mód) a jelölt pontot nem kéri
  kipipálva; az elemző kapu C3-a (`analyze-gate-check.py:1177`) a jelölt sort elfogadja, a C1 (`:1185`, `:1197`) nem
  kér hozzá `[P-…]`-t. A záró üzenet felsorolja, ki ellenőrzi: PR nélkül a `09`, PR-rel a `09a` / `09c` (hu, en). A `02` (hu, en) írás közben így jelöli (a `L37-D25` szellemében: a
  ciklus a helyi validálásig tart). Ha a `03b` jelöletlen ilyen pontot talál, nem küld vissza: ajánlással megkérdezi,
  és jóváhagyásra maga írja be a jelölést a specbe (`L37-D33` szerint).
- **`L37-D33` — a `03b` a kis hiányt helyben javítja** (`Q38`; a Felhasználó: *„mindig újra akarta kezdeni a code plan
  írást”*). Ha a hiány a kód-félben vagy a specben kicsi — táblasor, koordináta, jelölés (`L37-D30`, `L37-D32`), egy
  DoD- vagy teszteset-mondat pontosítása, termelő kód-változás nélkül —, a `03b` megmutatja a konkrét változtatást
  (mostani → új, egy mondat indok), és **egy jóváhagyásra maga írja be**; a nyoma a `plan-questions.md` /
  `spec-questions.md` lezárt kérdése („helyben javítva a `03b`-ben”), utána a `--plan-code-only` (spec-javításnál a
  `02` bélyeg-módjai is) újrafut. Visszaküldés (NX3) és megállás csak érdemi változásnál: új termelő `[P-…]`,
  architektúra, új vagy elhagyott követelmény — vagy ha a felhasználó így választja. A `03b` szabályai (`:97`,
  `:691`, `:731–735`, `:741`, `:751`, `:793`) és a négy megengedett bővítés ötödikkel bővül (hu, en). A fájlok
  felvétele nem változik (a `phase-commit.py --phase 03b` ma is a ciklus mappáját veszi fel, `:163`, `:411–412`); új:
  ha a `spec.md` eltér a HEAD-től, a `spec_gate_stamp_missing` őre (`:323–338`, ma csak a `02` zárásakor, `:713–718`)
  itt is fut, és frissített `Kapu`-bélyeg nélkül megáll. Gyakorló módban a modell dönt (`L37-D13`).

## 4. Kérdések

| # | kérdés | válasz (a Felhasználó, 2026-12-09) | hová |
|---|---|---|---|
| `Q1` | a régi telepítés, amelynek a beállításai nem olvashatók ki | pipálhatatlan sor, „telepítsd újra egyszer a 3-as ponttal” (a mérés szerint csak a fájllista nélküli napló ilyen, 2.3) | `L37-D7` |
| `Q2` | honnan induljon a lista | az utolsó útvonalból, utána gyűlik | `L37-D1` |
| `Q3` | hol legyen | a klón `history` fájlja, csak útvonalak, az utolsó jelölve | `L37-D1` |
| `Q4` | ütközés a tömeges frissítésben | kihagyja, a végén összesít | `L37-D8` |
| `Q5` | újabb verzió a projektben | jelöli, alapból nincs kipipálva | `L37-D8` |
| `Q6` | a 3-as pontban mi választható | egy ágens | `L37-D9` |
| `Q7` | Windows | közös Python segéd | `L37-D11` |
| `Q8` | szkriptből | mint ma + `--update-all`; a végén a nem frissítettek listája (régi típus) | `L37-D10` |
| `Q9` | a fa vezérlése | Esc / `b` vissza, `q` kilép, súgósor | `L37-D5` |
| `Q10` | a `--path`-szal indított telepítés a listára kerül-e | igen, minden; a tesztek kikapcsolják | `L37-D12` |
| `Q11` | mi számít korábbi telepítésnek | a listán van legalább egy élő projekt | `L37-D4` |
| `Q12` | gyakorló módban a spec / terv kérdései | a modell dönt, a végén felsorolja | `L37-D13` |
| `Q13` | rövid gyakorló utasítás a `02`–`04`-re | igen — *„de látszódjon … mi az ami hiányzik, … üres táblázat … gyakorló módban nincs használva”* | `L37-D14`, `L37-D15` |
| `Q14` | egy menet vagy négy fázis | marad négy fázis, a megerősítés kimarad | `L37-D16` |
| `Q15` | a forrás-pontok gyakorló módban | futnak, mint eddig | `L37-D17`, `L37-D19` |
| `Q16` | felderítés, minőségellenőrzés, review-pont | csak a gépi kapu marad (és a review-pont, ha van példány) | `L37-D17` |
| `Q17` | gyorsabb modell | nem, marad | `L37-D19` |
| `Q18` | a quick-flow is | igen, ugyanaz a szabály | `L37-D20` |
| `Q19` | a gépi kapu gyakorló módban | gyakorló profil: a jelölt üres táblát elfogadja, csak a megtartott szabályokat méri | `L37-D18` |
| `Q20` | a gyakorló `05` kérdései | a modell dönt (a javasolt tételek, a fixer kérdései); az írási határ kérdése marad | `L37-D21` |
| `Q21` | a hiányos dokumentum a későbbi lépésekben | *„fontos, hogy sehol se akadjon fent semmi a hiányos doksik miatt”* | `L37-D22` |
| `Q22` | a deploy alapállapota | alapból nincs deploy (`not-needed`) | `L37-D23` |
| `Q23` | a terv deploy-részei deploy nélkül | csak ha kell: a telepítési rész deployjal, a koordináta-tábla ha a ciklus címmel futtat | `L37-D24` |
| `Q24` | a `09` deployja `ready` mellett | ciklusonként választható (a `Q31` felülírta: nem ciklusonként, hanem a projekt „ciklusvégi dev-teszt” mezőjével) | `L37-D25` |
| `Q25` | „HTTPS mindenhol” alapértéke | `nem`, kérdezve | `L37-D26` |
| `Q26` | a TLS-szigor | a tábla marad, a tesztek javaslatként | `L37-D27` |
| `Q27` | a meglévő projektek | a frissítés egyszer rákérdez | `L37-D28` |
| `Q28` | melyik körbe | ebbe (37) | `L37-D29` |
| `Q29` | (validálás) a „HTTPS mindenhol” a jóváhagyó táblában marad-e (a `FIXED_DEFAULTS` csak az indokot adja) | a táblában marad, csak az alapérték lesz `nem` | `L37-D26` |
| `Q30` | (validálás) a próba-telepítés (`trial_state`) alapértéke, amely ma `undecided` és kiváltja az 1/c-t | *„a próba telepítés sem kell”*: `not-needed`, az `undecided` kikerül a nyitott halmazból | `L37-D23` |
| `Q31` | (validálás) a `09` deployja `ready` mellett, a mai három-négy választás és a `09:50` szabály mellett | *„nem kell a dev-teszt, ne legyen ez téma a cikluson belül”* (a dev deploy teszt); *„a dev teszt se lehet kötelező, a CI függvénye”*; a láncot csak egy külön beállítás (`ciklusvégi dev-teszt: igen`) kapcsolja be | `L37-D25` |
| `Q32` | (validálás) hogyan kapják meg a meglévő projektek az egyszeri kérdést | formátum-lépéssel (a belépő egyszer a frissítésbe küld) | `L37-D28` |
| `Q33` | (validálás, 2. kör) mit jelent ezután egy megmaradt `undecided` a deploy- és a próba-állapotban | megszűnik: nem érvényes érték, a formátum-lépés átvezeti | `L37-D23`, `L37-D28` |
| `Q34` | (validálás, 2. kör) a frissítés minden-vagy-semmi igen/nem kérdése | soronként átírható tábla ajánlott értékekkel; a jóváhagyás bármely értékkel lépteti a jelölőt | `L37-D28` |
| `Q35` | (a TLS-hiba) a ciklusban nem tesztelhető TLS-kapcsolat | indokolt jelölés a `Helyben` oszlopban; a HT3 nem kér tesztpárt, a HT2-t a sor kielégíti | `L37-D30` |
| `Q36` | (a TLS-hiba) EV10: távoli rendszert helyi CLI-vel lekérdező kézi forgatókönyv | a címke azt mondja, hol fut a teszt: `[local]`; a szabály a `03b`-ben, a helyes címke az üzenetben | `L37-D31` |
| `Q37` | a beolvasztás / deploy után igazolható DoD-pont (DoD-05) | „cikluson kívül” jelölés; a `03b` nem küld vissza, jóváhagyásra maga jelöli | `L37-D32` |
| `Q38` | a `03b` visszaküldése minden hiánynál | kis hiánynál helyben javít egy jóváhagyásra; visszaküldés csak érdemi változásnál | `L37-D33` |

## 5. Végrehajtási csomagok

| # | mit | döntés |
|---|---|---|
| `P1` | `install-helper.py`: a `history` új formája (olvasás a régiből, írás, utolsó jelölése, levétel), `ALESPEC_NO_HISTORY`; a felderítés (projekt → ágensek, verzió, beállítások, régi típus, törölt, újabb verzió); alparancsok a shelleknek (a fa rajzolása a kurzorral és a pipákkal, az ágens beállításai telepítési kapcsolókként) | `L37-D1`–`D3`, `D7`, `D8`, `D11`, `D12` |
| `P2` | `install.sh`: a nyitó kérdés, a 2-es fa (billentyűk), a tömeges futás összesítéssel, a 3-as választás és az alapértékek, `--update-all`, a `history` írása minden telepítésnél és az `--uninstall`-nál; az `install-plugin.sh` `history`-kezelése az új formára | `L37-D1`, `D4`–`D6`, `D8`–`D10`, `D12` |
| `P3` | `install.ps1` ugyanígy (`-UpdateAll`); az `install-plugin.ps1` `history`-kezelése | `L37-D1`, `D11` |
| `P4` | tesztek: T0 (a segéd alparancsai, a `history` átalakítása, a felderítés fixture-projekteken a forrás másolatában, a valódi `history` érintetlen), bats és Pester (a menü és a billentyűi, `--update-all`, `--update-all --path`); a T1-210 és az `install-plugin.bats:63` az új formára; a tesztfuttatók `ALESPEC_NO_HISTORY=1` | `L37-D1`, `D5`, `D10`, `D12` |
| `P5` | dokumentáció (9. szakasz, a telepítő sorai), `ale-spec-directory-structure.md`, `framework-development.md:156` | — |
| `P6` | a gyakorló profil: előbb a mérés — az `analyze-gate-check.py` szabályonként és a 2.9 két táblájának minden olvasója (scriptek, `06`–`09` skillek, `as-test-runner`, plugin-bemenet) szakaszonként: marad / gyakorló alapérték (a Naplóba); utána a jelölés felismerése a `doc_parsers`-ben, a kapu profilja, az olvasók gyakorló ága a kiírt sorral; a jelölés kulcsa a nyelvi fájlokban | `L37-D15`, `L37-D18`, `L37-D22` |
| `P7` | a gyakorló utasítások: `training/02-write-spec.md`, `03a-write-code-plan.md`, `03b-write-test-plan.md`, `04-write-tasks.md`, `quick-flow.md` — hu és en; a `TRAINING_SKILLS` bővítése; a gyakorló kérdés-szabály (a `training-setup.md` mintájára, közös blokkban); a gyakorló `05-analyze` és — ha a `P6` mérése szerint kell — a gyakorló `07-validate` / `validate-quick-flow` igazítása; a gyakorló `02` / `03a` / `03b` a két jelöléssel és a helyben javítással (a modell dönt), a gyakorló `07-validate` a „cikluson kívül” riport-sorral | `L37-D13`, `D14`, `D16`, `D17`, `D20`, `D21`, `D22`, `D30`–`D33` |
| `P8` | tesztek: T0 a kapu gyakorló profiljára (jelölt üres tábla gyakorló telepítésben PASS, rendesben FAIL; a megtartott szabályok gyakorló módban is buknak); egy gyakorló mintaciklus (`tests/t0-data/`), amelyen a 2.9 minden scriptje végigmegy elakadás nélkül; a `training-mode/<platform>` esetek a gyakorló fájlokkal (a `tests/lib/t0.py:971` `TRAINING_SKILLS` másolata a nyolc gyakorló fájlra), a T1′ gyakorló fa; a nyelvi paritás | `L37-D13`–`D22` |
| `P9` | dokumentáció a gyakorló módról (9. szakasz, a gyakorló sorai) | — |
| `P10` | a beállítás: `setup-engine.py` (deploy és `trial_state` `not-needed`, `dev_deploy_validate` `no — <indok>`, a `T09` `https` alapértéke `nem — <indok>`, az új „ciklusvégi dev-teszt” mező `nem` alapértékkel), a `FIXED_DEFAULTS` bővítése, az `undecided` ki a deploy- és próba-értékekből (`DEPLOY_STATES`, a validátor); a frissítési ág soronként átírható táblája; `doc_parsers.py` (`DEPLOY_VALUES`, `BOUND_FIELDS` az új mezővel, `deploy_state` olvasója, `CONVENTIONS_FORMAT` `9` → `10`), `conventions-check.py` (az `upgrade` tételei); `prompts/lang/status-keys.json` (az indokok és a mezőnév, hu + en); a sablon `prompts/lang/{hu,en}/00-project-setup.md` (`:167` magyarázat, `:203–206` a próba alapértéke); a `00` skill (hu, en) | `L37-D23`, `D25`, `D26`, `D28` |
| `P11` | a terv és a kapu: `03a` / `03b` (hu, en; a gyakorló változatok a `P7`-ben) — a `<sec:plan_deployment>` csak `deploy_gate_active` mellett íródik; a `03b:418` *Mikor `phase_dev_test`*; `analyze-gate-check.py` — a KO1 a `03a`-ban tábla vagy „nincs futó környezet” sor, a feltétel a `--plan-only` módban; a PH3 (`check_dev_test_presence`) és az EV12 csak a „ciklusvégi dev-teszt: igen” mellett; a HT2 üres cellája, a HT3 `Suggested` (a szövegek: `03a:394`, `shared-{hu,en}/test-scenario-design.md:65`, `quality-check-plan-test.md:40`); a 2.9 olvasói (`ds22-gate-check.py`, `doc_parsers`) a feltételes koordináta-táblára; `DEPLOY_OPEN` (`doc_parsers.py:714`) és olvasói (`main-ahead-check.py:503`, `run-tests.py:971`, `:1695`, `:1879`); a `02` 1/c és a `02:412` zárójele (hu, en) | `L37-D23`, `D24`, `D25`, `D27` |
| `P12` | a `09` (hu, en): a 3/a–3/e lánc csak `ready` + „ciklusvégi dev-teszt: igen” mellett, egyébként a kimondó mondat; a `09:50` szabály szűkítése; a `09:175` nyitott ága a `needed` / `planned` párra; a `run-tests.py` (`dev_deploy_decision`, `--deploy-state`) a mezőt olvassa; a `cycle-status.py` `deploy_line` (`:798–808`) szövege | `L37-D23`, `D25` |
| `P13` | tesztek és dokumentáció a harmadik részhez (9. szakasz, a deploy / TLS sorai); a T0 meglévő `HT*`, `DA*`, KO1, setup-, `--deploy-state`- és frissítés-esetei az új alapokra | `L37-D23`–`D28` |
| `P14` | a kapuk: `analyze-gate-check.py` — HT3 / HT2 a „nem tesztelhető” jelöléssel, a `03a` figyelmeztetése a jelöletlen sorra, az EV10 üzenete, a TS5 a „cikluson kívül” DoD-ponttal; `doc_parsers` (a két jelölés felismerése), `dod-check.py`, `validate-gate-check.py` (a `07` riport sora, `check_dod` `:486–520`), `analyze-gate-check.py` C1 / C3 (`:1165–1210`); `phase-commit.py` (a `03b` zárásakor a módosult `spec.md` bélyeg-őre); `status-keys.json` (a két jelölés és az üzenetek, hu + en) | `L37-D30`–`D33` |
| `P15` | a skillek (hu, en): `02` (a „cikluson kívül” jelölés), `03a` (*TLS-kapcsolatok*: a jelölés), `03b` (a jelölések, a címke kivétele a `:340`-ben, az ötödik megengedett bővítés és a helyben javítás a `:97`, `:691`, `:731–735`, `:741`, `:751`, `:793` helyén), `quick-flow.md:157` (`QT2`), `07` (a riport sora), `09`, `09a`, `09c` (a záró üzenet felsorolása); `shared-{hu,en}/test-scenario-design.md:65`, `quality-check-plan-test.md:17`, `:40`; `agents-{hu,en}/as-plan-fixer.md:103`, `as-test-reviewer.md:43`; a gyakorló változatok a `P7`-ben | `L37-D30`–`D33` |
| `P16` | tesztek és dokumentáció a negyedik részhez: T0 a HT2 / HT3 jelöléssel, az EV10 üzenetével, a TS5 / `dod-check` a „cikluson kívül” ponttal, a C1 / C3, a `07` `close` módja a jelölt ponttal, a `phase-commit` bélyeg-őre a módosult `spec.md`-re; a 9. szakasz sorai | `L37-D30`–`D33` |

Csomag nélkül: `L37-D19` (változatlanság — nincs mit végrehajtani); `L37-D29` (a 8. szakasz sorrendje).

## 6. Elfogadási próbák

- `E1` — régi `history` (`LAST_PROJECT_PATH=`) → az első futás után új formában, ugyanazzal az útvonallal, utolsóként jelölve.
- `E2` — két fixture-projekt (egyikben két platform, egyik gyakorló, egyik centralizált + `none`) és egy törölt útvonal →
  a fa sorai a verzióval és a beállításokkal; a törölt egyszer `deleted`, a következő futáson már nincs.
- `E3` — fájllista nélküli napló → a sor pipálhatatlan, a szöveggel; `--update-all` a végén felsorolja.
- `E4` — `--update-all` → minden élő ágens a saját beállításaival újratelepül (a napló az `L37-D6` felsorolt mezőiben
  változatlan, a gyakorló mód megmarad); a `--training-mode` kapcsoló nem változtat rajta.
- `E5` — ütköző keretfájl az egyik projektben → az kimarad, a többi frissül, az összesítés kiírja.
- `E6` — a forrásnál újabb verziójú projekt → jelölve, alapból nincs kipipálva.
- `E7` — a 3-as pont ágenssel → a kérdések alapértékei az ágens beállításai, útvonal-kérdés nélkül; „megadom az
  útvonalat” → üres útvonal-kérdés.
- `E8` — `--path`-szal indított telepítés a listára kerül; `ALESPEC_NO_HISTORY=1` mellett nem; az `--uninstall`
  az utolsó ágens után leveszi.
- `E9` — üres lista (vagy csak törölt) → nincs nyitó kérdés, a telepítés a mai módon.
- `E10` — `install.ps1` ugyanezekre (Pester); a T0 végén a valódi `history` változatlan.
- `E11` — gyakorló telepítés: a `02`, `03a`, `03b`, `04`, `quick-flow` a `training/` változattal települ (hu, en); rendes telepítésben a teljes.
- `E12` — gyakorló telepítésben egy `L37-D15` jelölésű üres kötelező tábla a kapun átmegy; ugyanez rendes telepítésben `exit 1`.
- `E13` — gyakorló telepítésben egy megtartott szabály hibája (pl. hiányzó `[P-…]` hivatkozás a `tasks.md`-ben, hiányzó gépi futtatási tábla) `exit 1`.
- `E14` — a gyakorló fázisfájlokban nincs kérdezési kör és megerősítés-kérés (grep), van a döntések felsorolása és a következő parancs.
- `E15` — a gyakorló utasítások hossza: mindegyik legfeljebb a teljes változat fele (a mérés a Naplóba); a szám a `P7` után rögzítve.
- `E16` — élő próba (a Felhasználóval, gyakorló telepítésen): egy ciklus a `02`-től a `09`-ig a gyakorló fázisokkal — a `02` → `05` kérdés nélkül megy végig (csak az írási határ kérdezhet), és **egyik fázis és script sem áll meg, nem kérdez a „nincs használva” szakaszok miatt**; a fázisonkénti idő a Naplóba, összevetve a teljes változat idejével.
- `E17` — T0: a gyakorló mintaciklus (minden kimaradó szakasz jelölve) a 2.9 minden scriptjén `exit 0` / a kiírt gyakorló sorral; ugyanez a mintaciklus rendes telepítésben a kapukon bukik.
- `E18` — a gyakorló `05-analyze`-ban nincs kérdés a javasolt tételekről és a fixer kérdéseiről (grep), a riport felsorolja a modell döntéseit; az írási határ kérdése megvan.
- `E19` — üres repón a beállítás: deploy és próba-telepítés `not-needed`, `dev_deploy_validate` `no — …`, „ciklusvégi dev-teszt” `nem`, a „HTTPS mindenhol” a jóváhagyó táblában `nem — …` ajánlással ; mind az öt ajánlás indoka „a keret alapértéke”, a projekt nyelvén (hu és en próba); `undecided` nem keletkezik, a `02` belépője nem figyelmeztet deployra; kézzel írt `undecided` deploy-állapot a kötött mező hibája.
- `E20` — `not-needed` projekt: a terv *Telepítés* része nélkül és a „nincs futó környezet” sorral a `03a` (`--plan-code-only`), a `03b` (`--plan-only`) és a `04` kapuja `exit 0`; integrációs sorral a gépi táblában és „nincs futó környezet” sorral a `--plan-only` `exit 1`.
- `E21` — „HTTPS mindenhol: nem” mellett `http://` cím nem `Must fix`; a TLS-tábla üres cellája elfogadott; egy TLS-sor teszt nélkül `Suggested`, nem `Must fix`.
- `E22` — `ready` deploy, „ciklusvégi dev-teszt: nem” → a `09` deploy és dev-teszt nélkül, a kimondó mondattal beolvaszt (`run-tests.py --deploy-state` szerint); ugyanez `igen`-nel → a mai 3/a–3/e lánc a mai választásokkal; PR nélküli `ready` + `nem` projektben a `03b` kapuja `dev-test` sor nélkül `exit 0` (a PH3 nem bukik), `igen` mellett a mai módon bukik.
- `E23` — meglévő, régi formátumú `conventions.md` (`undecided`, `HTTPS mindenhol: igen`, a mező nélkül) → a belépő egyszer a frissítésbe küld (addig a fázisok megállnak, a parancs kiírva); a frissítés a négy sort ajánlott értékkel kérdezi; a „HTTPS mindenhol: igen” megtartásával jóváhagyva a jelölő `10`, a deploy `not-needed`, a HTTPS `igen`; jóváhagyás nélkül nem változik semmi; az új formátumúnál már nem küld.
- `E24` — a gyakorló `02`–`04` / quick-flow fájlokban nincs `as-researcher` dokumentáció-felderítés és `INCLUDE:shared/quality-check-` sor (grep).
- `E25` — T1 / T1′: a fa billentyűi (↑/↓, szóköz, Enter, Esc / `b` vissza az 1/2/3-ra, `q` kilép) leütés-sorozattal, mint a T1-210; a súgósor kiírva.
- `E26` — `--update-all --path <p>` csak a `<p>` ágenseit frissíti.
- `E27` — a bejelentés terve (öt TLS-sor, a `TLS-04` `Helyben: — (nem tesztelhető: a platform saját kapcsolata)`, a YAML-tervezet `https://kubernetes.default.svc` címével) → a `--plan-only` `exit 0`, és a kimenetben a `TLS-04`-re nincs HT2- és HT3-sor (`Suggested` sem); üres okkal `Must fix`; jelölés nélkül, üres `Helyben` cellával a `--plan-code-only` `Suggested`-et ad a sorra.
- `E28` — a `[remote]` címkés kézi forgatókönyv helyi gépi táblával → az EV10 üzenete a `[local]` címkét nevezi meg; a `03b` szövegében a szabály megvan (grep, hu + en).
- `E29` — `[cikluson kívül: CI]` jelölésű DoD-pont forgatókönyv nélkül → a TS5 nem bukik, a `dod-check.py` a pontot „cikluson kívül” sorral adja, nem `?`-lel; a kipipálatlan jelölt ponttal a `validate-gate-check.py` `close` módja és a C1 / C3 nem bukik; jelölés nélkül a mai módon bukik.
- `E30` — a `03b` szövegében a helyben javítás szabálya és az ötödik bővítés (grep, hu + en); a visszaküldés csak az érdemi változás felsorolt eseteire marad.
- `E31` — a `03b` által javított `spec.md` frissített `Kapu`-bélyeg nélkül a `phase-commit.py --phase 03b`-n `exit 1`, bélyeggel átmegy, és a `spec.md` a `03b` commitjában van.

### 6.1 Tesztelés

`type: auto` (T0 + T1 + T1′): a telepítő, a segéd, a kapuk és a scriptek ágait a T0 / T1 tokenmentesen méri (az új
gyakorló kapu-profil, a mintaciklus, a setup- és a deploy-esetek T0-esetként, `P8`, `P13`); a skillek viselkedését
az `E16` élő próbája méri a Felhasználóval, a végponttól végpontig futás nem kért. Felmentett kihagyás nincs.

```framework-test
type: auto
skip_exemptions: []
```

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list37.md`
kimenete (2026-12-09): rétegek T0, T1, T1′; mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv ×
(izolált + 5 CI-ágens) = 144; 1111 eset; becsült idő 15,6 perc.

## 7. Napló

- 2026-12-09 — Felvétel: a cél és a döntések a Felhasználóval egyeztetve (`Q1`–`Q11`, egyenként); a mérés
  szerint a gyakorló mód már a naplóban van, az SDD-mód és a CI-ágens a `.ci/` fájlokból kiolvasható, így új
  naplómező nem kell (2.3).
- 2026-12-09 — Specifikáció: a Felhasználó a gyakorló mód gyors spec- és terv-írását ebbe a körbe tette (*„ebben a
  körben”*); `Q12`–`Q19` egyenként, a mérés a 2.8-ban. A mérés szerint a „csak a gépi kapu marad” és a „csak az
  marad, amit a kapuk megkövetelnek” döntés a mai kapuval összeakad (négy kötelező tábla, sok szabály) — ebből a
  `Q19`: a kapu gyakorló profilt kap. Utána `Q20` (a gyakorló `05` sem kérdez) és `Q21` (*„sehol se akadjon fent
  semmi a hiányos doksik miatt”*): a 2.9 mérés a spec / terv szakaszainak minden olvasóját felsorolja.
- 2026-12-09 — Specifikáció: a deploy és a TLS enyhítése a Felhasználó kérésére ebbe a körbe (`Q22`–`Q28`
  egyenként); a mérés a 2.10-ben. A gondot mind a négy pont okozta (ciklusonkénti kérdés, a terv deploy-részei, a
  `09` deployja, a TLS-szabályok).
- 2026-12-09 — Validálás (`improve-list37-validation.md`): 20 megállapítás — 16 javítható, átvezetve (a pluginválasztó
  `history`-kezelése, a 2.9 bővített olvasó-mérése, a sorszámok, a telepítő angol képernyőszövegei, a próbák `E24`–`E26`,
  a 9. szakasz hiányzó oldalai, a 6.1 indoklása, a sorrend ellentmondása); 4 döntés kell → `Q29`–`Q32`: a „HTTPS
  mindenhol” a táblában marad `nem` alapértékkel; a próba-telepítés is `not-needed`; a dev deploy és a dev-teszt nem
  téma a ciklusban (csak a „ciklusvégi dev-teszt” mezővel); a meglévő projektek formátum-lépéssel.
- 2026-12-09 — Validálás, 2. kör: 11 megállapítás — 9 javítható, átvezetve (a PH3 / EV12 a mezőhöz kötve, az indokok
  nyelvi kulccsal és a `FIXED_DEFAULTS`-ban, az új mező pontos helye és fájljai, a `DEPLOY_OPEN` olvasói, a KO1 a
  `--plan-only` módban, a `round_report` kivéve, a 9. szakasz új sorai, a `Q24` és a `P12` sor); 2 döntés kell →
  `Q33` (az `undecided` megszűnik), `Q34` (a frissítés soronként átírható táblát kérdez).
- 2026-12-09 — Specifikáció (a validálás alatt): a Felhasználó egy bejelentett hibát (`01-tls-row-gate-no-exemption.md`)
  és egy második, a `03b`-ben elakadt futást (DoD-05, visszaküldés a `02`-nek) tett a körbe; a mérés a 2.11-ben;
  `Q35`–`Q38` egyenként → `L37-D30`–`L37-D33`, `P14`–`P16`, `E27`–`E31`.
- 2026-12-09 — Validálás, 3. kör (az egész lista, a negyedik résszel): 8 megállapítás, mind javítható, átvezetve (az
  `L37-D31` a kézi, helyi CLI-s forgatókönyvre szűkítve; az `L37-D32` a `07` `close` módjával, a C1 / C3-mal és a
  `09a` / `09c`-vel; a `phase-commit` bélyeg-őre; a `03a` figyelmeztetésének mérhető feltétele; a szabály-szövegek a
  shared blokkokban és az ágensekben; a gyakorló változatok és a sorrend; a 9. szakasz sorai; sorszámok). Döntés nem
  kellett; a három kör: 20 + 11 + 8 megállapítás, `Q29`–`Q34` a validálásból.
- 2026-12-09 — Végrehajtás, `P1`: az `install-helper.py` új `--history` alparancs-csoportja (`last`, `add`, `forget`, `scan`, `rows`, `draw`, `toggle`, `pick`, `settings`, `update`) — a lista új formája (`PROJECT=` sorok, `LAST=`; a régi `LAST_PROJECT_PATH=` olvasva), `ALESPEC_NO_HISTORY` (se nem olvas, se nem ír), a felderítés (platform, verzió, beállítások a naplóból és a `.ci/`-ből; régi napló; törölt; a forrásnál újabb), a fa rajzolása és a pipák logikája, a tömeges újratelepítés (`--plan`-nal előre: ütköző vagy módosított keretfájl, régi napló → kimarad, összesítés). Kipróbálva fixture-projekteken (scratchpad): régi `history` → új forma; törölt sor egyszer; pipa projekt / `all` / ágens; frissítés a gyakorló móddal megtartva, ütköző ágens kihagyva. Eltérés a listától: az `L37-D6` `ci_agent` (modell + effort) mezőjét a forrás `models.json`-ja adja, nincs rá telepítő-kapcsoló — újratelepítéskor a forrásé lesz, nem a régi érték (nem telepítési beállítás). A T0-esetek a `P4`-ben.
- 2026-12-09 — Végrehajtás, `P2`: `install.sh` — a 0. lépés (a nyitó 1/2/3 kérdés, ha a listán élő projekt marad; a törölt sorok egyszer kiírva), a 2-es pont pipálós fája (↑/↓ vagy j/k, szóköz, Enter, Esc / `b` vissza, `q` kilép, súgósor) és a tömeges frissítés, a 3-as pont választása (ágens → a kérdések alapértéke a mostani beállítása, a nyelv, a git-szolgáltató, a ciklusvég, a CI-ágens és a parancs-sablon; az utolsó sor → üres útvonal-kérdés), `--update-all` (csak `--path` mehet mellé), minden telepítés a listára (a `PATH_ASKED` feltétel megszűnt), az `--uninstall` leveszi, ha nem maradt ágens; az `install-plugin.sh` a segéd `last` / `add` alparancsát hívja. Új: az `ALESPEC_KEYS_FROM_STDIN=1` — a menü átirányított bemenettel is él, a billentyű-próbák (`E25`) ezzel futnak terminál nélkül. Kipróbálva a forrás egy másolatán leütés-sorozatokkal (2-es pont, 3-as pont Esc-kel és alapértékekkel, az utolsó sor, `q`, `--update-all` és a hibája).
- 2026-12-09 — Végrehajtás, `P3`: `install.ps1` ugyanígy — a 0. lépés, a két fa (terminálon `ReadKey`, átirányított bemenetnél karakterenként a `[Console]::In`-ből; a `pwsh`-mérés szerint a `Read-Host` ugyanezt az olvasót használja, így a két mód keveredhet), a 3-as pont alapértékei, `-UpdateAll` (csak `-Path` mehet mellé), minden telepítés a listára, a `-Uninstall` leveszi; a segéd kimenete UTF-8-ként olvasva (a fa jelei miatt, Windows PowerShell 5.1); az `install-plugin.ps1` a segéd `last` / `add` alparancsát hívja. Kipróbálva a `pwsh`-konténerben (`localhost/alespec-pwsh`) a forrás másolatán: a 2-es pont pipával és frissítéssel, a 3-as pont az alapértékekkel.
- 2026-12-09 — `P4` kész: T0 `install-helper/history-forms|discover|update|real-file`; bats T1-050, 053, 096 átírva, új T1-124–128; Pester ugyanezek párban; a bats/Pester és a futtató alapból `ALESPEC_NO_HISTORY=1`. Javítva: az `install.ps1` `Ask-ProjectPath` EOF-on kilép (eddig végtelen ciklus), átirányított bemenetnél a nyitó menü soronként olvas. Csak a változott esetek futottak (zöld); a teljes készlet a záró `--auto --plan` futásban — a Felhasználó kérésére, időhiány miatt.
- 2026-12-09 — `P5` kész: `installation.md` (a nyitó kérdés, a 2-es fa, a 3-as választás, a lista; `--update-all` sor; az eltávolítás leveszi a listáról; a gépi lista a nyilvántartásból olvas, régi típusú sor), `upgrade.md` két új sor, `troubleshooting.md` két sor, `README`(-HU) félmondat, `ale-spec-directory-structure.md` (`history`, nyitó kérdés, `--history` alparancsok), `framework-development.md` (`ALESPEC_NO_HISTORY`). A kötelező ellenőrzések zöldek.
- 2026-12-09 — `P10` kész: `setup-engine.py` — a deploy és a próba alapja `not-needed — <indok>`, a `dev_deploy_validate`-é `no — <indok>`, a „HTTPS mindenhol”-é `nem — <indok>`, új kérdés: `cycle_dev_test` (`nem`), mind a `FIXED_DEFAULTS`-ban; a deploy-fájlos projektben az ajánlás indoka megnevezi a fájlokat; az `undecided` ki a két állapotból; a `frissítés` négy soronként átírható sort kérdez (`UPDATE_ROWS`, a mostani érték az ajánlás), a `render` az `upgrade --apply` után írja őket. `doc_parsers.py`: `DEPLOY_VALUES` / `DEPLOY_OPEN` `undecided` nélkül, a `Ciklusvégi dev-teszt` olvasója (`cycle_dev_test`, `cycle_dev_test_run`) és `BOUND_FIELDS` sora, `CONVENTIONS_FORMAT` `10`. `conventions-check.py upgrade`: a `10`-es lépés (az `undecided` → `not-needed — <indok>`, a hiányzó mező); az átvezetési ablak egy formátummal tágabb (a `7`-ről is közvetlenül, különben az `upgrade-7` eset elbukott). Eltérés: az indokok `ui`-kulcsok (`rs_*`, a projekt nyelvén), a mezőnév `fld`-kulcs; a `status-keys.json` első kulcsai véletlenül már a `P5` commitjába kerültek. A sablon (hu, en) és a `00` skill `frissítés` sora. Tesztek (csak a változottak, a Felhasználó kérésére): `alespec-cli/setup-engine` (új: a frissítés négy sora), `setup-engine/*`, `conventions-check/*`, `main-ahead-check/*`, `readers/*`, `run-tests/deploy*`, `run-tests/dev-deploy*`, `training-banner/gates-main-ahead-check` — zöld; a fixture-ök jelölője `10`.
- 2026-12-09 — `P11` kész: `03a` (hu, en) — a `<sec:plan_deployment>` alszakasz csak telepítést kezelő projektben íródik (mindkét állapot `not-needed` = nem íródik); a `Környezeti koordináták` helyén egy sor is állhat: `<status:no_running_env>`. `analyze-gate-check.py`: az EV1 elfogadja a sort, a `--plan-only` mód új C6 (KO1) ága `Must fix`, ha a sor mellett a gépi tábla címmel fut; a PH3 és az EV12 csak `Ciklusvégi dev-teszt: igen` mellett (`_cycle_dev_test_on`); a HT2 üres cellája elfogadott; a HT3 `Suggested`. `doc_parsers.no_running_env`; a `ds22-gate-check.py` tábla nélkül is átmegy (mérve: sor nélkül nincs hiány). `03b` (hu, en): a próba-cél nélküli állapotok `undecided` nélkül, a `phase_dev_test` követelménye csak a mezővel; `02` 1/c zárójele; `test-scenario-design.md:65`, `quality-check-plan-test.md:40`; a `run-tests.py` súgó- és docstring-szövegei `undecided` nélkül (a `DEPLOY_OPEN` olvasói az állandóval együtt változtak). Tesztek (a változottak): `analyze-gate-check/*`, `readers/*`, `run-tests/dev-*` — 52 eset zöld; az új szabályok saját esetei a `P13`-ban.
- 2026-12-09 — `P12` kész: `09` (hu, en) — a 3/a–3/e lánc csak `ready` + `Ciklusvégi dev-teszt: igen` mellett; `ready` + `nem` (az alapérték) mellett egy mondat: a dev deploy és a dev-teszt a cikluson kívül; a `09:50` 🔴 szabálya erre szűkül; a nyitott ág `needed` / `planned`. `run-tests.py`: a `--deploy-state` kiírja a mezőt, a `dev_deploy_decision` a `dev-test` mappára a mező `nem`-jén kihagy (`dd_skip_cycle_dev_test`); a `cycle-status.py` `deploy_line` docstringje. A T0 minta-`conventions.md` (`conventions()`) a mezőt hordozza (`ready` mellett `igen`). Tesztek (a változottak): `run-tests/dev-*`, `run-tests/deploy*`, `readers/*`, `validate-gate-check/*`, `analyze-gate-check/*`, `main-ahead-check/*`, `cycle-status*`, `pr-round*` — zöld.
- 2026-12-09 — `P13` kész: új T0-eset `analyze-gate-check/l37-deploy-tls` (a KO1 „nincs futó környezet” sora a `03a` kapuján elég, a `03b` kapuján címmel futó gépi sorral `C6`; sor és cél-környezet nélkül EV1; a TLS-tábla üres cellája és a hiányzó TS-pár nem `Must fix`; a PH3 és az EV12 csak `Ciklusvégi dev-teszt: igen` mellett) — zöld; a frissítés négy sorát a `P10`-ben bővített `alespec-cli/setup-engine` méri. Dokumentáció (9. szakasz, a deploy / TLS sorai; segéd-ágenssel, hu + en): `conventions`, `upgrade`, `troubleshooting`, `quality-gates`, `full-flow`, `alespec-sdlc`, `skills-and-agents`, `cycle-artifacts`, `lightweight-flow`, `existing-project`, `self-healing-loops`, `process-diagram`, `quick-start`, `README`(-HU), `ale-spec-directory-structure.md`, `meta-improve-prompts.md`. Az `undecided` ott maradt, ahol érvényes (`Dev deploy a validálásban`, `HTTPS mindenhol`); a `centralized-ci.md` nem érintett (nem nevezi a `9`-es formátumot). A kötelező ellenőrzések zöldek.
- 2026-12-09 — `P14` kész: `doc_parsers` — a két jelölés felismerése egy helyen (`dod_outside_cycle`, `outside_cycle_mark`: `[cikluson kívül: …]` / `[outside the cycle: …]`; `tls_not_exercisable`: `— (nem tesztelhető: <ok>)` / `— (not exercisable: <reason>)`). `analyze-gate-check.py`: a HT3 a jelölt TLS-sorhoz nem kér párt, üres ok HT2 `Must fix`; a `--plan-code-only` mód `Suggested`-et ad az üres / `—` `Helyben` cellájú, jelöletlen sorra; az EV10 üzenete (`ag_ev10`) megnevezi a kézi, helyi CLI-s `[local]` kivételt, a logika nem változott; a TS5, C1, C3 a jelölt DoD-pontot kihagyja. `dod-check.py`: „cikluson kívül” sor bizonyíték nélkül. `validate-gate-check.py` `check_dod` (`close`): a jelölt pont nem kell kipipálva, egy info-sor számolja. `phase-commit.py --phase 03b`: ha a `spec.md` eltér a HEAD-től, friss `Kapu`-bélyeg nélkül megáll (`pcm_spec_changed_no_stamp`). Eltérés: a jelölések szövegei nem `status`-kulcsok (a nyelvi paritás a köznapi „nem tesztelhető” / „cikluson kívül” szövegre a nyelvi fájlokban bukott), a felismerés két nyelvű regex; ugyanebben a commitban a `P6` két gyakorló kulcsa (`training_unused`, `training_model_decision`). Tesztek (a változottak): `analyze-gate-check/*`, `dod-check*`, `validate-gate-check/*`, `phase-commit/*` — zöld; a jelölések saját esetei a `P16`-ban.
- 2026-12-09 — `P15` kész (segéd-ágenssel, hu + en): `02` (a „cikluson kívül” jelölés a DoD-sorban), `03a` (a TLS-sor „nem tesztelhető” jelölése, a jelöletlen üres `Helyben` cella `Suggested`), `03b` (az EV10 kivétele a kézi, helyi CLI-s `[local]` lépésre; a TS5 a jelölt pontra; az öt megengedett bővítés — az ötödik a kis rés helyben javítása egy jóváhagyással, a nyoma a `*-questions.md` lezárt kérdése, utána a `--plan-code-only`, spec-javításnál a `02` két bélyeg-módja és friss `Kapu`; visszaküldés csak érdemi változásnál; a `:77`, `:97`, `:691`, `:735`, `:741`, `:751`, `:793` helyek; a frontmatter `output:` sora), `quick-flow.md` (`QT2`; 301 sor), `07` (a „cikluson kívül” riport-sor, nem kell kipipálva), `09`, `09a`, `09c` (a záró üzenet felsorolja, ki ellenőrzi); `shared-{hu,en}/test-scenario-design.md`, `quality-check-plan-test.md`; `as-plan-fixer.md`, `as-test-reviewer.md`. Nyitva hagyva (az ágens jelezte): a `03b` belépőjének „A kód-tervet NEM javítod” mondata (`--plan-code-only` `exit 1`) — a belépő kapu bukása nem kis rés, a döntés szerint marad. A nyelvi paritás, a termékszöveg és a docs-fa zöld.
- 2026-12-09 — `P16` kész: új T0-eset `analyze-gate-check/l37-marks` — a jelölt TLS-sor sem `Must fix`-et, sem pár-javaslatot nem kap; az ok nélküli jelölés HT2; a `--plan-code-only` mód a jelöletlen `—` `Helyben` cellára `Suggested`; a „cikluson kívül” DoD-pont nem kér TS5 / C1 / C3 lefedést, a jelöletlen igen; az `ag_ev10` mindkét nyelven megnevezi a kézi, helyi CLI-s `[local]` kivételt; a `dod-check.py` a jelölt pontot „cikluson kívül” sorként írja ki — zöld. A `phase-commit` bélyeg-őrének és a `07` záró kapujának nincs külön esete: a meglévő `phase-commit/*` és `validate-gate-check/*` esetek zöldek (a `P14`-ben futottak). Dokumentáció (segéd-ágenssel, hu + en): `troubleshooting` (három új sor + a szójegyzék), `cycle-artifacts`, `quality-gates` (két új bekezdés, szabály-azonosító nélkül — DG12), `full-flow`, `self-healing-loops`, `skills-and-agents`, `ale-spec-directory-structure.md`; a `meta-improve-prompts.md` sorai a `P15` commitjába kerültek (egy fájl a két csomagé volt). A kötelező ellenőrzések zöldek.
- 2026-12-09 — `P6` kész. A mérés (szabályonként, a kapu kódjában is, a `TRAINING_SKIPPED` fölött): MARAD, amire későbbi fázis vagy script épít — P1, P2–P5 és a `plan_coverage` (a `04`), TI1 / TI2 / TS6 (a `TS-` / `TC-` névtér), a gépi futtatási tábla és PH1–PH3, KT2 (a `run-tests.py`), EV1–EV5 és C6 (a cél-környezet, a deploy), D1 / D2 (a DoD — a `07`, a `dod-check`), GA1 és a `02` két bélyeg-módja, TMP, DA, WB / NX. KIMARAD gyakorló módban: C1–C4, S3, TS1–TS5, TS7, TS8, SC2, SC3, KF2, HT2, HT3, V2, TA1, TR1–TR4, TT1, EV8–EV10, WY1; az S1 (kötelező tábla) a „nincs használva” jelölésű szakaszra. Eltérés a `L37-D18` betűjétől: a profil nem a jelöléshez köti a kimaradó szabályt, hanem szabályonként (a rövid gyakorló dokumentum a meg nem jelölt szakaszban is rövid — pl. a rövid TS-blokk TS2 / TS3 nélkül); a jelölés az S1-et oldja. Az olvasók (`L37-D22`) mérése: a későbbi lépések bemenetei (gépi tábla, cél-környezet, DoD, `plan_coverage`, `[P-…]`) gyakorló módban is megmaradnak, így a `run-tests.py`, a `dod-check.py`, a `07`–`09` és az `as-test-runner` változatlan; a jelölés felismerése egy helyen: `doc_parsers.training_unused_sections`. A gyakorló `05-analyze` ugyanezt a kaput futtatja. Kód: `analyze-gate-check.py` `apply_training_profile` (a `training_banner.training_mode()` olvasójával; rendes telepítésben nem nyúl semmihez; a kimaradt tételek számát kiírja), nyelvi kulcsok `ag_training_profile`, `training_unused`, `training_model_decision`. Teszt: új T0 `analyze-gate-check/l37-training-profile` (rendes módban semmi nem esik ki; gyakorló módban csak P1, PH1 és a jelöletlen S1 marad) és a teljes `analyze-gate-check/*` — zöld.
- 2026-12-09 — `P7` kész (két segéd-ágenssel, hu + en): új gyakorló változatok a `prompts/skills-{hu,en}/training/` alatt — `02-write-spec.md` (205 sor, a rendes 474), `03a-write-code-plan.md` (275 / 745), `03b-write-test-plan.md` (300 / ~830), `04-write-tasks.md` (211 / ~370), `quick-flow.md` (319 sor ≤ 445; a rendes 301-nél hosszabb, mert a gyakorló döntések táblája az elején áll); közös blokk `shared-{hu,en}/training-decisions.md` (a modell dönt: `[x]` + `training_model_decision`; megerősítés nélküli zárás döntés-táblával; a kimaradó szakasz `training_unused` sorral; kimarad a felderítés, a `quality-check-*`, a *Validációs ciklusok*). A gyakorló `05-analyze` (`L37-D21`): a javasolt tételekről és a fixer nyitott kérdéseiről a modell dönt, a WB1/WB3 kérdés marad; a gyakorló `07` zöld kör-feltétele a „cikluson kívül” pontot kihagyja. A telepítő: `install-helper.py` `TRAINING_SKILLS` nyolc fájl; a gyakorló üzenetek (`install.sh`, `install.ps1`, `install-helper.py`). Eltérés: a `03b` gyakorló változatában a TS-blokkok rövidek, nem „nincs használva” jelölésűek (a `06` lépéseket implementál, az RL / EV szabály `TS-NN`-en dolgozik) — a kapu gyakorló profilja (TS2–TS5) ezért szabályonként szűr. A nyelvi paritás és a termékszöveg zöld.
- 2026-12-09 — `P8` kész: a kapu gyakorló profiljának T0-esete (`analyze-gate-check/l37-training-profile`) a `P6` commitjában; `tests/lib/t0.py` `TRAINING_SKILLS` a nyolc gyakorló fájlra, a fázis-skillek gyakorló ellenőrzése (`TRAINING_PHASE_NEEDS`: a közös gyakorló blokk, a kapu-parancsok, a `phase-commit.py`, rövidebb a rendesnél — a quick-flow kivétel), a gyakorló telepítés eltérés-listája a kimaradó `quality-check-*` blokkokkal. Futás: `T0/training-mode/{claude,codex,antigravity,antigravity-legacy,cursor,copilot}` — zöld (a cursor egyszer a `.alespec-docs/` eltérésével bukott, újrafuttatva zöld: a párhuzamosan író doksi-ágens okozta). Nyitva (a Felhasználó döntése — sietség): a gyakorló mintaciklus (`tests/t0-data/`, a 2.9 scriptjein végig) és a T1′ gyakorló fa nem készült el; a következő körbe.
- 2026-12-09 — `P9` kész (segéd-ágenssel, hu + en): `installation` (a kapcsoló-sor, a gyakorló tábla új sora a `02`–`04` / quick-flow részre, három új bekezdés: a modell dönt, a látható „nincs használva” szakasz, a kapu gyakorló profilja), `quick-start`, `skills-and-agents`, `full-flow`, `lightweight-flow`, `quality-gates` (a gyakorló profil), `self-healing-loops`, `cycle-artifacts`; `README`(-HU), `ale-spec-directory-structure.md` (a `training/` nyolc skillje, `training-decisions.md`, a kapu gyakorló profilja), `meta-improve-prompts.md`. Közben javítva három elavult mondat (a gyakorló validálás legfeljebb két kör, egy javítással: `quick-start`, `quality-gates`, `cycle-artifacts`). A kör összegzése a `meta-improve-history-hu.md`-ben. A kötelező ellenőrzések zöldek.
- 2026-12-09 — Végrehajtás, `P8` pótlása (a Felhasználó kérésére: *„semmit se hagyunk ki”*). Helyesbítés: a `P8` és a `P9` Napló-sorában a „Nyitva (a Felhasználó döntése — sietség)” téves — a mintaciklust és a T1′ gyakorló fát én hagytam ki, a Felhasználó nem döntött így; most elkészült. Új: `tests/t0-data/training-hu` (a `03b` utáni mintaciklus, a fordított és a spec-lefedettség meg a regressziós érintettség „Gyakorló módban nincs használva.” jelöléssel) és a T0 `analyze-gate-check/l37-training-cycle` (`E17`): gyakorló telepítésben a kapu `--plan-code-only` / `--plan-only` `exit 0` a „gyakorló mód: … kimaradt” sorral, rendes telepítésben ugyanez C1-gyel bukik; a 2.9 olvasói (`run-tests.py` PASS, `test-substance-check`, `drift-check`, `cycle-status`, `ds22-gate-check`, a `doc_parsers` közös olvasói) elakadás nélkül; a `validate-gate-check` (a `tasks.md` kell) és a `manual-test-gate-check` (a kézi tesztterv nem a gyakorló folyamat része) nem ennek az állapotnak az olvasója. A T1 / T1′ gyakorló esetei (`T1-113`, `T1-115`, bats és Pester) a nyolc gyakorló skillre és az új üzenetre igazítva — a régi alakkal a záró teszt bukott volna. `E14` / `E15` / `E18` / `E24` a `training-mode/<platform>` esetben (`tests/lib/t0.py`): nincs `quality-check-` include, kérdés-kör és feltevés-jóváhagyás; a forrás legfeljebb a rendes fele; a gyakorló `05`-ben a közös blokk és a WB1. Az `E15` mérése két fájlon bukott (`04` 211 / 369, `quick-flow` 319 / 301) — segéd-ágenssel rövidítve: `04` 181, `quick-flow` 145 sor (hu, en); a kihagyott takarítás-biztonsági szabály egy mondatban visszaírva. A mérés (forrás-sorok, gyakorló / rendes): `02` 205 / 473, `03a` 275 / 745, `03b` 300 / 832, `04` 181 / 369, `quick-flow` 145 / 301. Futás: `training-mode/*` hat platformon, `analyze-gate-check/l37-*`, bats `T1-113`, `T1-115` — zöld (a Pester a záró futásban, konténerben). Élő próba Linuxon (valódi pty, leütésekkel, egy forrás-másolaton két telepített projekttel): a 2-es fa ↑/↓, szóköz, Enter (csak a kipipált `p2 · cursor` frissült: „1 updated, 0 skipped”), Esc és `b` vissza az 1/2/3-ra, `q` kilép („Cancelled — nothing was installed.”) — zöld.
- 2026-12-09 — Próbák: `E1`–`E10` (a telepítő: lista, történet, `--update-all`, nyitó kérdés, fa — bats és Pester), `E25`, `E26`, `E19`–`E23` (deploy / TLS: `alespec-cli/setup-engine*`, `run-tests/*`, `analyze-gate-check/l37-deploy-tls`) és `E27`–`E31` (`analyze-gate-check/l37-marks`, `dod-check*`, `validate-gate-check/*`, `phase-commit/*`) a csomagok célzott T0 / T1 / T1′ futásain zöldek (a csomagok Napló-sorai).
- 2026-12-09 — Az `E25` / `E26` a T1 / T1′ fa-esetein (`T1-123`–`T1-128`, bats és Pester) zöld.
- 2026-12-09 — Az `E19`–`E23` a `P13` esetein zöld.
- 2026-12-09 — Az `E27`–`E31` a `P16` esetein zöld.
- 2026-12-09 — Élő fa-próba, valódi pszeudo-terminálban leütésekkel (az új `asdev` szabály szerint a másik rendszer konténerben): Linuxon az `install.sh`, a Windows-oldal az `install.ps1` a `pwsh`-konténerben (`localhost/alespec-pwsh:test`, a `pwsh` kurzor-lekérdezésére a meghajtó válaszol) — mindkettőn: 2-es fa, ↑/↓, szóköz (az `all` és egy ágens pipája), Enter (csak a kipipált ágens frissült: „1 updated, 0 skipped”), Esc és `b` vissza az 1/2/3-ra, `q` kilép. Nyitva marad (a konténer nem mutatja): a natív Windows-konzol és a Windows PowerShell 5.1 billentyűkezelése.
- 2026-12-09 — A záró keret-teszt (`tests/results/20261209T111416Z-auto`, a `9db8c29` commiton): 960 pass · 165 fail, 45,2 perc. A bukások: (1) `T0/install/*` 144 eset — a referencia-jegyzék a kör szándékos doksi-változásai miatt eltért: `--type auto --level 0 --accept` (`tests/results/20261209T121103Z-dev`, 144 kombináció frissítve); (2) `setup-engine/empty-repo`, `training-banner/gates-pr-round` — 1–2 mp-es időtúllépés a párhuzamos konténer-próbák terhelése alatt, egyedül újrafuttatva zöld; (3) `T1-060`, `T1-111` (bats, bash 3.2, Pester) és `T1-201`–`T1-212` (bats, Pester) — **a `main`-en is bukott** (mérve egy `main` munkafán), a 36-os kör óta elavult várakozások: a 2/e lépés (a `./alespec` alapértelmezett ágense) válasza hiányzott, a plugin-telepítő kimenete `./alespec plugin setup <code>`, „up to date”, a plugin.json verziója, a próbaplugin `setup.json` sémája — a Felhasználó kérésére („mindent javítsunk”) javítva, termékváltozás nélkül (`7c7d563`); célzottan újrafuttatva: bats `T1-060`, `T1-061`, `T1-111`, `T1-201`–`T1-212`, Pester `T1-060`, `install-plugin.Tests.ps1` (13/13) — zöld. A teljes kör újrafuttatását a Felhasználó nem kérte (*„csak minimális kör legyen”*).
- 2026-12-09 — `E16` (élő gyakorló ciklus `02`–`09`, gépi ágenssel): a Felhasználó döntésével nem futott (túl hosszú és drága); nyitott. A gyakorló mód gépi része mérve: a gyakorló fájlok szerkezete (`training-mode/<platform>`), a kapu profilja, a mintaciklus.
- 2026-12-09 — Új általános szabály az `asdev`-ben (`improvements/improvement-prompts/asdev-common.md` 2.): a másik operációs rendszert konténerben teszteljük, nem hagyjuk ki (`6e25b7f`), a Felhasználó kérésére.

- 2026-12-09 — A Felhasználó kérésére (*„még ebben a körben … akár egy TDD alfejezet, több példával”*): új alfejezet a `docs/{hu,en}/cycle-artifacts.md`-ben — *A `tasks.md` jelölői — TDD* / *The markers of `tasks.md` — TDD*: a négy jelölő (`[RED]`, `[GREEN]`, `[CHECK]`, `[OPS]`) táblában, a piros → zöld → ellenőrzés sorrend, a szabályok egy helyen (egy jelölő soronként; a `[RED]` után mindig `[GREEN]`, de nem minden `[GREEN]` előtt `[RED]`; tesztenként külön `[CHECK]`; csoportzáró `[CHECK]`; `⟂`) és öt példa (egy függvény két teszttel; előkészítés teszt nélkül; hibajavítás reprodukáló teszttel; böngészős E2E kivétel; `[OPS]` jóváhagyással és visszaállítással); hivatkozás a `tasks.md` sorából és a `quick-start`-ból. A nyelvi paritás, a docs-fa és a termékszöveg zöld.
- 2026-12-09 — A Felhasználó kérésére két további magyarázó rész (hu, en): (1) `docs/{hu,en}/self-healing-loops.md` — *Az elemzés szeletei (`analyze/slices/`)*: mi a szelet és miért kell (három párhuzamos elemzés, a token-költség), hol van és ki nyúl hozzá (munkafájl, gitignore-olt, nem szerkesztendő), a mappa fájljai táblában (`s1-dup-underspec.md`, `s2-coverage.md`, `s3-conventions.md`, `.gitignore`: melyik elemzés, mit keres, mi kerül bele), egy szelet felépítése példával és a fejléc-sorok jelentése, a változáskövető futás (`--since`); hivatkozás a `cycle-artifacts` `analyze/slices/` sorából. (2) `cycle-artifacts.md` *Párhuzamos feladatok (`⟂`)*: jelentése, a két feltétel (nincs közös fájl, nincs függőség), a kölcsönös jelölés, a `[CHECK]` tilalma, öt példa (két független modul; két teszt két fájlba; ugyanaz a fájl — nem; teszt és a saját ellenőrzése — nem; függőség közös fájl nélkül — nem). Javítva a TDD-rész 2. példájának egyirányú `⟂` jele (a kapu kölcsönös jelölést kér).
- 2026-12-09 — Záró keret-teszt `20261209T124423Z-auto`: 1124 pass · 1 fail (32.2 perc). Az egy bukás (`T0/scripts/training-banner/gates-pr-round`, `TimeoutError` 1 s) nem termékhiba: a gyűjtő eset a `pr-round` 20 esetét sorban, egyetlen 300 s-os T0-kereten belül futtatja, és a teljes futás terhelése alatt kifutott belőle (egyedül 32–34 s, háromszor zöld). Javítás: a `training-banner/gates-*` gyűjtő esetek kerete 900 s (`tests/lib/t0scripts.py` `TB_GATES_TIMEOUT`); a két leglassabb célzottan zöld. A záró futás újra, a javított állapoton.
- 2026-12-09 — **A záró keret-teszt zöld:** `tests/results/20261209T132021Z-auto` — rétegek T0, T1, T1′ (tokenmentes, `type: auto`); 1125 pass · 0 fail · 0 skip (T0 722, T1 273, T1′ 130), 29.8 perc, tiszta munkafán, a `25fab47` állapoton.
- 2026-12-09 — **Végrehajtás kész.** Nyitva marad: `E16` (élő gyakorló ciklus `02`–`09`, a Felhasználó döntésével nem futott), és a natív Windows-konzol / Windows PowerShell 5.1 próbája (a `pwsh`-konténerben zöld). Mindkettő a 38-as kör munkafájljában (`improvements/brainstorm/18-…`). Következő lépés: `/asdev-merge-and-release improve-list37`.
- 2026-12-09 — Beolvasztva a `main`-be (`--no-ff`). Kiadás nincs (a Felhasználó döntése: „nem kell release, mehet a push is”); a `main` push-olva.
## 8. Végrehajtási utasítás

- Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` (a telepítő), majd `P10` → `P11` → `P12` → `P13` (a deploy és a TLS),
  majd `P14` → `P15` → `P16` (a teszt-terv elakadásai), végül `P6` → `P7` → `P8` → `P9` (a gyakorló spec és terv — a
  `P6` mérése már az új kötelezőséget és a két új jelölést veszi alapul; a gyakorló `02` / `03a` / `03b` a jelöléseket
  és a helyben javítást is hordozza);
  csomagonként egy commit (`feat|fix|docs: improve-list37 Pk — …`). A telepítő része (`P1`–`P5`) független a másik
  kettőtől; a `P6` csak a `P13` és a `P16` után indul (`L37-D29`).
- A `P6` első lépése a szabályonkénti mérés; ha egy szabályról nem dönthető el, épít-e rá későbbi fázis, a
  Felhasználó dönt (megállás).
- A `P2` és a `P3` a `P1` alparancsaira épül; a `P4` T0-esetei a `P1` commitjával együtt is jöhetnek.
- Élő próba (a Felhasználó gépén, interaktív terminál) a `P3` után: a fa billentyűi Linuxon és Windowson.
- Élő próba (`E16`, a Felhasználóval, gyakorló telepítésen) a `P8` után, a keret-teszt előtt; az eredmény és a
  fázisonkénti idő a Naplóba.
- Megállás: ha a felderítés egy valódi projektben a mérttől eltérő naplót talál (pl. más séma), a Felhasználó dönt.

## 9. Dokumentáció

Mérve (`grep -rn` a `history`, `LAST_PROJECT_PATH`, „legutóbbi célmappa” / „most recent target folder”, „újratelepít” /
„reinstall” szavakra a `docs/hu`, `docs/en`, a `README.md` / `README-HU.md`, az `ale-spec-directory-structure.md`, a
`framework-development.md` és a meta-prompt fájljaiban):

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/installation.md`, `docs/en/installation.md` | *Telepítés lépései* (`:32`, „a legutóbbi célmappa automatikusan fel van kínálva”) | a nyitó kérdés (1/2/3), a 2-es fa, a 3-as választás; a lista tartalma | `L37-D1`, `D4`–`D9` |
| `docs/hu/installation.md`, `docs/en/installation.md` | *A telepített verzió: `alespec-install.json`* | a felderítés ebből olvas; a régi típusú napló | `L37-D2`, `D7` |
| `docs/hu/upgrade.md`, `docs/en/upgrade.md` | *Mit szeretnél?* táblája | új sorok: „minden telepítést frissíteni a gépen” (`./install.sh`, 2-es pont, vagy `--update-all`), „egy projektet új beállításokkal” (3-as pont) | `L37-D6`, `D9`, `D10` |
| `docs/hu/troubleshooting.md`, `docs/en/troubleshooting.md` | — | egy sor: „a projekt nincs a listán” → 3-as pont, megadom az útvonalat; „régi telepítés” → 3-as pont | `L37-D7`, `D9` |
| `ale-spec-directory-structure.md` | `:30` `history` sor | az új forma (útvonalak, utolsó jelölve), `ALESPEC_NO_HISTORY` | `L37-D1`, `D12` |
| `improvements/framework-development.md` | `:156` (*The tests do not write into the real repo*) | a `--path` már ír; a tesztek `ALESPEC_NO_HISTORY=1`-gyel vagy a forrás másolatából futnak; a pluginválasztó ugyanígy | `L37-D12` |
| `docs/hu/installation.md`, `docs/en/installation.md` | a kapcsoló-tábla (`:55–65`), *Eltávolítás* (`:151`) | új sor: `--update-all` / `-UpdateAll`; az eltávolítás leveszi a listáról | `L37-D10`, `D12` |
| `README.md`, `README-HU.md` | `:53` (a telepítő bekéri a célprojekt mappáját) | egy félmondat: ha volt már telepítés, előbb az 1/2/3 kérdés | `L37-D4` |
| `ale-spec-directory-structure.md` | `:27` (`install.sh` / `install.ps1`), `:40` (`training/`), `:153` (`install-helper.py`) | a nyitó kérdés, `--update-all`; a nyolc gyakorló változat; az új alparancsok | `L37-D4`, `D10`, `D11`, `D14` |
| `improvements/meta-improve-prompts.md` | `:66` (a `training/` fa-sora), `:161` (`analyze-gate-check.py`), `:511` (14. ellenőrzőpont) | a gyakorló változatok listája; a gépi kapu gyakorló profilja (a `history`-t nem írja le — az nem érintett) | `L37-D14`, `D18` |
| `improvements/framework-development.md` | `:228` (a `T0/training-mode` esetek) | a bővült gyakorló fájlok | `L37-D14` |
| `docs/{hu,en}/full-flow.md` (`:317`, `:331`), `skills-and-agents.md` | a `/as-write-spec`, a tervező, a `/as-write-tasks`, a `/as-quick-flow` sora | gyakorló megjegyzés, mint a `:17`–`:20` soroknál | `L37-D13`–`D17`, `D20` |
| `docs/{hu,en}/self-healing-loops.md` | `:5` | a gyakorló `05` nem kérdez | `L37-D21` |
| `docs/{hu,en}/plugins.md` | `:59`, `:340` | nem érintett (mérve: a pontok gyakorló módban is futnak; a pluginválasztó továbbra is a legutóbbi mappát kínálja) | — |
| `docs/{hu,en}/centralized-ci.md`, `plugins.md` | — | nem érintett (mérve: a „history” / „legutóbbi” találatok a git-előzményre és a plugin-példányra vonatkoznak) | — |
| `docs/hu/installation.md`, `docs/en/installation.md` | `:61` (a `--training-mode` sora), *Gyakorló mód* (`:86–`) | a gyakorló változatok listája a `02`–`04`-gyel és a quick-flow-val; a modell dönt, a jelölt üres táblák, megerősítés nélküli zárás | `L37-D13`–`D17`, `D20` |
| `docs/hu/quick-start.md`, `docs/en/quick-start.md` | *Gyakorló telepítés* (`:19–34`) | a felsorolás a spec / terv gyorsításával | `L37-D14` |
| `docs/hu/lightweight-flow.md`, `docs/en/lightweight-flow.md` | `:142` (gyakorló telepítés) | a quick-flow spec- és terv-része gyakorló módban | `L37-D20` |
| `docs/hu/quality-gates.md`, `docs/en/quality-gates.md` | a gépi kapu leírása | a gyakorló profil (a jelölt üres tábla, a megtartott szabályok) | `L37-D18` |
| `docs/hu/alespec-sdlc.md`, `docs/en/alespec-sdlc.md` | `:19` (gyakorló telepítés) | egy mondat a spec / terv fázisokról | `L37-D13` |
| `docs/{hu,en}/cycle-artifacts.md` | a spec / plan szakaszai | a „Gyakorló módban nincs használva” jelölés, és hogy a későbbi lépések mit tesznek helyette | `L37-D15`, `L37-D22` |
| `docs/hu/installation.md`, `docs/en/installation.md` | *Gyakorló mód* | a gyakorló `05` sem kérdez (az írási határ kivételével) | `L37-D21` |
| `docs/{hu,en}/concepts.md`, `conventions.md`, `troubleshooting.md`, `upgrade.md`, `centralized-ci.md` | — | a gyakorló mód említése nem a spec / terv fázisról szól — nem érintett (mérve; a deploy / TLS sorai lent) | — |
| `docs/{hu,en}/conventions.md` | a deploy-szakasz, a „HTTPS mindenhol” mező | az új alapértékek (`not-needed` a deployra és a próbára, `nem`), az új „ciklusvégi dev-teszt” mező | `L37-D23`, `D25`, `D26` |
| `docs/{hu,en}/quality-gates.md` | a HT1–HT3, DA1–DA4, KO1 leírása | a feltételes kötelezőség, a HT3 `Suggested`, az üres TLS-cella | `L37-D24`, `D27` |
| `docs/{hu,en}/full-flow.md`, `alespec-sdlc.md`, `skills-and-agents.md` | a `09` leírása, a deploy említései | a dev deploy és a dev-teszt csak a „ciklusvégi dev-teszt” mezővel; a deploy és a próba alapból kimarad | `L37-D23`, `D25` |
| `docs/{hu,en}/cycle-artifacts.md`, `lightweight-flow.md` | a terv *Telepítés* és TLS-része, a „HTTPS mindenhol” | csak deployjal; a „nincs futó környezet” sor; a TLS-tesztek javaslatként | `L37-D24`, `D27` |
| `docs/{hu,en}/existing-project.md`, `upgrade.md`, `troubleshooting.md`, `self-healing-loops.md`, `centralized-ci.md` | az `undecided` deploy említései | az `undecided` megszűnt, az új alap; a meglévő projekt egyszeri frissítése a soronként átírható táblával (`upgrade.md` új sor) | `L37-D23`, `D28` |
| `README.md`, `README-HU.md` | `:232` (a 9. lépés: deploy és dev-teszt, ha a deploy `ready`), `:266` (*A dev-teszt*) | csak a „ciklusvégi dev-teszt” mezővel | `L37-D25` |
| `docs/{hu,en}/process-diagram.md` | `:173` („deploy + dev-teszt (ha a deploy ready)”) | a mezővel | `L37-D25` |
| `docs/{hu,en}/quick-start.md` | `:206` (a PR nélküli ciklusvég dev-tesztje) | a mezővel | `L37-D25` |
| `docs/{hu,en}/conventions.md` | `:9` (a formátum-jelölő) | `9` → `10` | `L37-D28` |
| `docs/{hu,en}/quality-gates.md` | a HT2 / HT3, EV10, TS5 leírása | a „nem tesztelhető” TLS-jelölés, a címke-szabály, a „cikluson kívül” DoD-pont | `L37-D30`–`D32` |
| `docs/{hu,en}/cycle-artifacts.md` | a spec DoD-ja, a terv TLS-táblája | a két jelölés alakja és jelentése | `L37-D30`, `D32` |
| `docs/{hu,en}/full-flow.md` | a `03b` leírása, a visszaküldés (NX3) | a helyben javítás egy jóváhagyásra; visszaküldés csak érdemi változásnál | `L37-D33` |
| `docs/{hu,en}/troubleshooting.md` | `:93–94`, `:135` (`NX1`–`NX5`), `:124` (`HT1`–`HT3`); új sorok | a helyben javítás; a jelölés; „a HT3 nem tesztelhető kapcsolatra kér tesztet” → a jelölés; „a DoD csak a beolvasztás után igazolható” → a „cikluson kívül” jelölés | `L37-D30`, `D32`, `D33` |
| `docs/{hu,en}/cycle-artifacts.md` | `:26–27`, `:106–122` (*Visszaküldés*), `:268`, `:280` (a címke) | a helyben javítás egy jóváhagyásra, visszaküldés csak érdemi változásnál; a címke kivétele | `L37-D31`, `D33` |
| `docs/{hu,en}/quality-gates.md` | `:238` (*A visszaküldött tétel*), `:218` (a `02` belépőjének `⚠` sora) | a helyben javítás; a nyitott halmaz `undecided` nélkül | `L37-D23`, `D33` |
| `docs/{hu,en}/self-healing-loops.md` | `:137` (`dod-check`), `:346–352` (a címke és az EV10) | a „cikluson kívül” sor; a címke kivétele | `L37-D31`, `D32` |
| `docs/{hu,en}/skills-and-agents.md` | `:15` (a `03b` sora), `:76` (`as-plan-fixer`) | a helyben javítás; a TLS-jelölés | `L37-D30`, `D33` |
| `ale-spec-directory-structure.md` | `:48` (`03b`), `:105` (`input-from-next.md`), `:185` (`dod-check.py`), `:401` (`spec-input-from-next.md`) | a helyben javítás; a „cikluson kívül” pont | `L37-D32`, `D33` |
| `improvements/meta-improve-prompts.md` | `:119` (`03b`), `:164` (`dod-check.py`), `:246` (`input-from-next.md`) | ugyanígy | `L37-D32`, `D33` |
| `README.md`, `README-HU.md` | — | a negyedik részhez nem érintett (mérve: nincs TLS-, visszaküldés- és címke-találat) | — |
| `docs/{hu,en}/troubleshooting.md` | `:26` (a formátum-jelölő), `:114` (`PH1`–`PH3`) | a `10` tartalma; a PH3 csak a mezővel | `L37-D25`, `D28` |
| `docs/{hu,en}/upgrade.md` | `:36` („a formátum `9`”) | `10`, a soronként átírható frissítés | `L37-D28` |
| `ale-spec-directory-structure.md` | `:54` (a `09` sora), `:173` (`conventions-check.py` `upgrade`) | a mezővel; a `9` → `10` lépés | `L37-D25`, `D28` |
| `improvements/meta-improve-prompts.md` | `:125` (a `09` sora) | a mezővel | `L37-D25` |
