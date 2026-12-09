# `list37` — a telepítő ismeri a gépen lévő telepítéseket; gyakorló módban gyors spec és terv; a deploy nem kötelező, enyhébb TLS

> **Állapot:** `Specifikáció alatt` (2026-12-09) — három rész (a telepítő listája; gyakorló módban gyors spec és terv; a deploy és a TLS enyhítése), a kérdések lezárva, a validálásra vár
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

## 1. A kör hatóköre

**Benne:**
- a `history` fájl új formája: a gépen telepített projektek útvonalainak listája, az utolsó jelölve (`L37-D1`);
- induláskor a lista felderítése: projektenként az ágensek, a verziójuk és a telepítési beállításaik a projekt saját
  `alespec-install.json`-jaiból, a törölt projektek kiírása és levétele (`L37-D2`, `L37-D3`);
- a nyitó kérdés (1 / 2 / 3), ha a lista nem üres (`L37-D4`);
- a 2-es pont: a pipálós fa, a tömeges újratelepítés a projektek saját beállításaival (`L37-D5`–`L37-D8`);
- a 3-as pont: egy ágens választása, a beállításai alapértékként; vagy előtöltés nélküli útvonal (`L37-D9`);
- a nem interaktív `--update-all` (`L37-D10`);
- az `install.ps1` ugyanígy, egy közös Python segéddel (`L37-D11`);
- tesztek (T0, bats, Pester), dokumentáció mindkét nyelven;
- **gyakorló módban a spec és a terv** (`02`, `03a`, `03b`, `04`, és a `/as-quick-flow` spec- és terv-része): a modell
  dönt a kérdésekben, rövid gyakorló utasítás, a kimaradó szakasz üres táblával és felirattal, megerősítés nélküli
  zárás, a gépi kapu gyakorló profilja (`L37-D13`–`L37-D20`).

**Nincs benne:**
- a pluginok külön frissítése (`install-plugin.sh`): a keret újratelepítése ma is újratelepíti a regisztrált
  pluginokat (`docs/hu/upgrade.md` táblája) — ez marad;
- a gép átfésülése korábbi telepítések után (`Q2`: a lista az utolsó útvonalból indul és gyűlik);
- kiadás-kezelés (melyik verzióra frissít): a telepítő klónjának mostani állapota a forrás, mint ma;
- gyakorló módban a forrás-pontok és a modell nem változik (`Q15`, `Q17`); a négy fázis nem fut össze (`Q14`);
- a deploy és a TLS részben: a deploy-lánc maga (3/b–3/e lépések, a deploy-szakasz mezői) és a TLS-tábla oszlopai
  nem változnak — csak az alapértékek, a kötelezőség és a súlyosság.

**Benne még (harmadik rész):** a deploy alapból kimarad, a terv deploy-részei és a koordináta-tábla csak ha kell, a
`09` deployja ciklusonként választható, a „HTTPS mindenhol” alapból `nem` és kérdezve, a TLS-tesztek javaslatként, a
meglévő projektek frissítése egyszer rákérdez (`L37-D23`–`L37-D29`).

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
- Az `--uninstall` (`install.sh:996–1010`, `install.ps1:1111–1140`) a `history`-hoz nem nyúl.

### 2.3 A projekt telepítési naplója: `<platform-mappa>/alespec-install.json`

- Írja: `prompts/scripts/install-helper.py:2655–2690` `write_install_info`; `INSTALL_SCHEMA = 2` (`:2015`).
  Mezők: `version`, `base_version`, `commits_since`, `platform`, `prompt_lang`, `project_lang`, `git_provider`
  (csak ha eldőlt), `docs_base_url`, `copilot_settings` (csak Copilotnál), `training_mode` (**csak ha `true`**:
  `:2673`, `:2683`), `ci_agent` (modell + effort), `plugins`, `files` (a kiírt keretfájlok hash-sel).
- A platform → mappa: `install.sh:296–298` (`claude` → `.claude`, `cursor` → `.cursor`, `codex` → `.codex`,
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
  `:3350`). A Windows PowerShell 5.1 az üres argumentumot eldobja — ezért az egybeírt `--marked=<lista>` alak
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
  (`02-write-spec.md:406–421`): a kérdés-kör, a feltevések (`1/b`), a megerősítés (`5.`) a státuszváltás előtt.
  Példa a gyakorló kivételre: `shared-hu/training-setup.md` (a `00` gyakorló blokkja: a modell válaszol, a záró
  üzenet felsorolja a döntéseit).
- **A felderítés:** `03a-write-code-plan.md:287–289` — a tervezés előtt az `as-researcher` subagent a projekt teljes
  dokumentációját felkutatja.
- **A fázison belüli ellenőrzések:** `03a` *Validációs ciklusok* (`:601–612`), `03b` két validációs lista
  (`:686–725`; TC1/a önhordóság, regressziós hatás, negatív esetek, smoke), a minőségellenőrzés (`quality-check-*`)
  és a review-pontok (`spec_review`, `plan_code_review`, `plan_test_review`).
- **A gépi kapu** (`prompts/scripts/analyze-gate-check.py`, 5169 sor): a `03a` lezárása `--plan-code-only`
  (`03a:693–`), a `03b` `--plan-only` (`03b:778–`), a `04` teljes módban (`04:320–`), a `02` `--paths-only`,
  `--temp-only` (bélyeg nélkül a `phase-commit.py --phase 02` megáll: `02:421`). Kötelező táblák:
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

A skillek közül a `06-implement`, a `07-validate` (gyakorló is), a `09-merge-deploy-test` és az `as-test-runner`
subagent a `plan.md` szakaszait (környezeti koordináták, e2e-infrastruktúra, gépi tábla, deploy) olvassa — a pontos
lista a `P6` mérése. A plugin-bemenet (`cycle.scenarios`: `doc_parsers.ts_scenarios`) a `testmo` `cases` módjának
forrása.

### 2.10 A deploy és a TLS ma (2026-12-09)

- **A deploy-állapot alapértéke** (`prompts/scripts/setup-engine.py:669–671`): `not-needed`, ha van PR-feladás,
  egyébként `undecided`; az értékek `undecided` · `not-needed` · `needed` · `planned` · `ready` (`:712`), nyitott:
  `undecided`, `needed`, `planned` (`:714`). A `dev_deploy_validate` alapértéke `undecided` (`:708–709`). A projektben
  talált deploy-fájlok (`DEPLOY_GLOBS`, `:285`) a `deploy_conditions` ajánlásába kerülnek.
- **A ciklusonkénti kérdés:** `02-write-spec.md:410` (1/c) — nyitott deploy-állapotnál az első kérdezési körbe
  felvesz egy kérdést (*„A deploy még nincs kész … Foglalkozzon-e vele ez a ciklus?”*).
- **A `09`:** a deploy-állapot dönt (`09-merge-deploy-test.md:171–176`): `ready` → a 3/a–3/e (megerősítés, deploy,
  health-check, dev-teszt, riport-kapu) mindig fut; nyitott állapotnál kimarad, a záró üzenet javasolja megépíteni;
  `not-needed` → kimarad. A `run-tests.py` `dev_deploy_decision` (`:1847–1880`) a validálás dev-deployját a
  `dev_deploy_validate` és az útvonal szerint hagyja ki.
- **A terv deploy-részei:** a `03a` *Telepítés* alszakasza (`03a-write-code-plan.md:340–`) — a „Telepítést érint” mező
  kötelező, ha a projekt kezeli a telepítést, a „Telepítés kipróbálása” mező megírása előtt a fázis kérdez; a kapu
  `DA1`–`DA4` (`analyze-gate-check.py:1488–1700`). A **koordináta-tábla** (`environment_coords`, KO1) minden tervben
  kötelező (`REQUIRED_PLAN_TABLES`, `REQUIRED_PLAN_CODE_TABLES`: `:325–339`); olvassa még a `ds22-gate-check.py` (2.9).
- **A TLS:** a „HTTPS mindenhol” rögzített alapérték, kérdés nélkül `igen` (`setup-engine.py:595` `FIXED_DEFAULTS`,
  `:686`). A kapu (`analyze-gate-check.py:1819–1900`): **HT1** — `igen` mellett a terv minden `http://` címe `Must fix`,
  ha nincs a két kivétel-listán; **HT2** — a TLS-kapcsolatok táblája `igen` mellett mindig kötelező (`nem` mellett, ha a
  tervben `https://` cím áll), minden `https://` cél egy sorban, **nincs üres cella**; **HT3** — soronként pozitív és
  negatív `TS-NN`.
- **A dokumentáció** (`grep -rln "HTTPS mindenhol\|HTTPS everywhere"`): `lightweight-flow`, `full-flow`,
  `cycle-artifacts`, `skills-and-agents`, `conventions`, `quality-gates` (hu, en); `grep -rln undecided`: `existing-project`,
  `full-flow`, `upgrade`, `conventions`, `alespec-sdlc`, `skills-and-agents`, `self-healing-loops`, `troubleshooting`,
  `quality-gates`, `centralized-ci` (hu, en).

## 3. Döntések

- **`L37-D1` — a lista: csak útvonalak, a klón `history` fájljában** (`Q3`). A gitignore-olt `history` új formája:
  soronként egy projekt teljes útvonala, az utolsó jelölve (pl. `PROJECT=<útvonal>` és `LAST=<útvonal>`); a régi
  `LAST_PROJECT_PATH=` sor az első olvasáskor a lista első eleme lesz, utána az új forma íródik. Ágenst, verziót,
  beállítást a lista **nem** tárol.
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
  `[x] <teljes útvonal>`, alatta ágensenként `[x] <platform>: <verzió> (<beállítások>)`. A projekt pipája az összes
  ágensét viszi, az ágensé csak a sajátját, az `all` mindent. Vezérlés: ↑/↓ a sorokon (a kijelölt sor kiemelve),
  szóköz: pipa, Enter: indítás, Esc vagy `b`: vissza az 1/2/3 kérdésre, `q`: kilépés; alul súgósor (`Q9`).
- **`L37-D6` — a 2-es pont újratelepítése.** Minden kipipált ágensre a telepítés a projekt saját beállításaival
  (platform, nyelvek, SDD-mód, CI-ágens, git-szolgáltató, gyakorló mód — **megtartva, ahol úgy volt**), nem
  módosítható; a `--training-mode` kapcsoló a 2-es pontra nem hat. A pluginok a mai módon (a regisztráltak
  újratelepülnek).
- **`L37-D7` — régi típusú telepítés** (`Q1`). Amelyik napló régi típusú (2.3), annak a sora pipálhatatlan, mellette:
  *„régi telepítés, a beállításai nem ismertek — telepítsd újra egyszer a 3-as ponttal”*.
- **`L37-D8` — ütközés és visszalépés** (`Q4`, `Q5`). Ütköző keretfájlnál azt az ágenst kihagyja, a többit
  befejezi, a végén összesít (*„N frissítve, M kihagyva: ütközés — futtasd a 3-as ponttal”*). Ha a projekt verziója
  újabb a forrásénál: a sor jelölve (*„újabb, mint a forrás: X > Y”*), alapból nincs kipipálva.
- **`L37-D9` — a 3-as pont** (`Q6`). Ugyanaz a fa, pipák nélkül: egy **ágens** választható, és egy utolsó sor:
  *„nem látom a listán, megadom a projekt útvonalát”*. Ágensre: interaktív telepítés, minden kérdés alapértéke az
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
  méri, hogy a valódi `history` nem változik.

- **`L37-D13` — gyakorló módban a modell dönt a kérdésekben** (`Q12`). A `02`, `03a`, `03b`, `04` és a quick-flow
  gyakorló változatában nincs kérdezési kör és nincs feltevés-jóváhagyás: a modell a javaslatát döntésként írja be
  (a `*-questions.md`-ben `[x]`, `→ a modell döntése (gyakorló mód)` jelöléssel), és a fázis záró üzenete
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

- **`L37-D23` — alapból nincs deploy** (`Q22`). A projekt-beállítás deploy-állapotának alapértéke `not-needed`
  (indokkal: *„a ciklus helyben validál, nincs távoli deploy”*), a `dev_deploy_validate`-é `no`; ha a projektben
  deploy-fájl van (`DEPLOY_GLOBS`), az ajánlás szövege megnevezi, de az alap marad. Bekapcsolni a beállításban vagy
  később a `/as-project-setup deploy`-jal lehet. Ennek nyomán: a `02` 1/c kérdése csak nyitott állapotnál (`needed`,
  `planned`) jön — `undecided` új beállításban nem keletkezik; a `09` `not-needed`-nél nem javasol semmit.
- **`L37-D24` — a terv deploy-része csak deployjal, a koordináta-tábla csak ha kell** (`Q23`). Deploy nélkül (`not-needed`)
  a *Telepítés* alszakasz (Telepítést érint, kipróbálás, `DA1`–`DA4`) nem íródik és nem mérődik. A koordináta-tábla
  (KO1) csak akkor kötelező, ha a ciklus futtat valamit címmel (integrációs / e2e teszt, szolgáltatás — a gépi tábla
  vagy a tervezett tesztek alapján, a kapu méri); egyébként egy sor: *„nincs futó környezet ebben a ciklusban”*
  (nyelvi kulcs), amit a kapu és a 2.9 olvasói elfogadnak.
- **`L37-D25` — a `09` deployja ciklusonként választható** (`Q24`). `ready` deploy mellett a 3/a megerősítés három utat
  kínál: *deploy + dev-teszt* · *merge deploy nélkül* (indokkal; a záró üzenet kimondja a maradék kockázatot) ·
  *megállás*. Az ajánlás a terv „Telepítést érint” mezőjéből: `igen` → deploy, `nem` → deploy nélkül is mehet. A
  döntés a riportba és a ciklus naplójába kerül.
- **`L37-D26` — „HTTPS mindenhol”: alapból `nem`, kérdezve** (`Q25`). Kikerül a `FIXED_DEFAULTS`-ból; a beállítás
  megkérdezi, `nem` ajánlással (*„helyi fejlesztésnél a http elfogadott”*). `nem` mellett a HT1 nem fut.
- **`L37-D27` — a TLS-tábla marad, a tesztek javaslatként** (`Q26`). A TLS-kapcsolatok táblája ott kötelező, ahol ma
  (`igen`, vagy a tervben `https://` cím), de a nem releváns cella lehet üres / `—`; a HT3 (soronként pozitív és
  negatív teszt) `Must fix` helyett `Suggested`.
- **`L37-D28` — a meglévő projektek** (`Q27`). A `/as-project-setup update` és a `./alespec setup` a meglévő
  `conventions.md`-ben az `undecided` deploy-állapotot `not-needed` ajánlással, a „HTTPS mindenhol”-t `nem` ajánlással
  egyszer elé teszi; csendben semmi nem változik. A formátum-verzió csak akkor lép, ha a mérés szerint mező változik.
- **`L37-D29` — egy körben a többivel** (`Q28`). A gyakorló kapu-profil (`P6`) és ez a rész ugyanazokat a szabályokat
  (KO1, `DA*`, `HT*`) érinti: a `P6` mérése már az új kötelezőséget veszi alapul, ezért a harmadik rész csomagjai
  (`P10`–`P13`) a `P6` **előtt** futnak.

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
| `Q24` | a `09` deployja `ready` mellett | ciklusonként választható | `L37-D25` |
| `Q25` | „HTTPS mindenhol” alapértéke | `nem`, kérdezve | `L37-D26` |
| `Q26` | a TLS-szigor | a tábla marad, a tesztek javaslatként | `L37-D27` |
| `Q27` | a meglévő projektek | a frissítés egyszer rákérdez | `L37-D28` |
| `Q28` | melyik körbe | ebbe (37) | `L37-D29` |

## 5. Végrehajtási csomagok

| # | mit | döntés |
|---|---|---|
| `P1` | `install-helper.py`: a `history` új formája (olvasás a régiből, írás, utolsó jelölése, levétel), `ALESPEC_NO_HISTORY`; a felderítés (projekt → ágensek, verzió, beállítások, régi típus, törölt, újabb verzió); alparancsok a shelleknek (a fa rajzolása a kurzorral és a pipákkal, az ágens beállításai telepítési kapcsolókként) | `L37-D1`–`D3`, `D7`, `D8`, `D11`, `D12` |
| `P2` | `install.sh`: a nyitó kérdés, a 2-es fa (billentyűk), a tömeges futás összesítéssel, a 3-as választás és az alapértékek, `--update-all`, a `history` írása minden telepítésnél és az `--uninstall`-nál | `L37-D4`–`D6`, `D8`–`D10`, `D12` |
| `P3` | `install.ps1` ugyanígy (`-UpdateAll`) | `L37-D11` |
| `P4` | tesztek: T0 (a segéd alparancsai, a `history` átalakítása, a felderítés fixture-projekteken, a valódi `history` érintetlen), bats és Pester (a menü, `--update-all`); a tesztfuttatók `ALESPEC_NO_HISTORY=1` | `L37-D12` |
| `P5` | dokumentáció (9. szakasz, a telepítő sorai), `ale-spec-directory-structure.md`, `framework-development.md:156` | — |
| `P6` | a gyakorló profil: előbb a mérés — az `analyze-gate-check.py` szabályonként és a 2.9 minden olvasója (scriptek, `06`–`09` skillek, `as-test-runner`, plugin-bemenet) szakaszonként: marad / gyakorló alapérték (a Naplóba); utána a jelölés felismerése a `doc_parsers`-ben, a kapu profilja, az olvasók gyakorló ága a kiírt sorral; a jelölés kulcsa a nyelvi fájlokban | `L37-D15`, `L37-D18`, `L37-D22` |
| `P7` | a gyakorló utasítások: `training/02-write-spec.md`, `03a-write-code-plan.md`, `03b-write-test-plan.md`, `04-write-tasks.md`, `quick-flow.md` — hu és en; a `TRAINING_SKILLS` bővítése; a gyakorló kérdés-szabály (a `training-setup.md` mintájára, közös blokkban); a gyakorló `05-analyze` és — ha a `P6` mérése szerint kell — a gyakorló `07-validate` / `validate-quick-flow` igazítása | `L37-D13`, `D14`, `D16`, `D17`, `D20`, `D21`, `D22` |
| `P8` | tesztek: T0 a kapu gyakorló profiljára (jelölt üres tábla gyakorló telepítésben PASS, rendesben FAIL; a megtartott szabályok gyakorló módban is buknak); egy gyakorló mintaciklus (`tests/t0-data/`), amelyen a 2.9 minden scriptje végigmegy elakadás nélkül; a `training-mode/<platform>` esetek a gyakorló fájlokkal, a T1′ gyakorló fa; a nyelvi paritás | `L37-D13`–`D22` |
| `P9` | dokumentáció a gyakorló módról (9. szakasz, a gyakorló sorai) | — |
| `P10` | a beállítás: `setup-engine.py` (deploy `not-needed`, `dev_deploy_validate` `no`, a `https` kérdés `nem` ajánlással, ki a `FIXED_DEFAULTS`-ból), a frissítés egyszeri kérdései a meglévő `conventions.md`-re; a `00` skill (hu, en) | `L37-D23`, `D26`, `D28` |
| `P11` | a terv és a kapu: `03a` / `03b` (hu, en; a gyakorló változatok a `P7`-ben), `analyze-gate-check.py` — a *Telepítés* rész és `DA*` csak deployjal, a KO1 feltételes, a „nincs futó környezet” sor; a HT2 üres cellája, a HT3 `Suggested`; a 2.9 olvasói (`ds22-gate-check.py`, `doc_parsers`) a feltételes koordináta-táblára; a `02` 1/c | `L37-D24`, `D27` |
| `P12` | a `09` (hu, en): a 3/a három útja, az ajánlás a tervből, a döntés nyoma; a `run-tests.py` / `round_report` ahol a döntést olvassa | `L37-D25` |
| `P13` | tesztek és dokumentáció a harmadik részhez (9. szakasz, a deploy / TLS sorai); a T0 meglévő `HT*`, `DA*`, KO1, setup-esetei az új alapokra | `L37-D23`–`D28` |

## 6. Elfogadási próbák

- `E1` — régi `history` (`LAST_PROJECT_PATH=`) → az első futás után új formában, ugyanazzal az útvonallal, utolsóként jelölve.
- `E2` — két fixture-projekt (egyikben két platform, egyik gyakorló, egyik centralizált + `none`) és egy törölt útvonal →
  a fa sorai a verzióval és a beállításokkal; a törölt egyszer `deleted`, a következő futáson már nincs.
- `E3` — fájllista nélküli napló → a sor pipálhatatlan, a szöveggel; `--update-all` a végén felsorolja.
- `E4` — `--update-all` → minden élő ágens a saját beállításaival újratelepül (a napló beállításai változatlanok,
  a gyakorló mód megmarad); a `--training-mode` kapcsoló nem változtat rajta.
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
- `E19` — üres repón a beállítás: deploy `not-needed`, `dev_deploy_validate` `no`, a „HTTPS mindenhol” kérdezve, `nem` ajánlással; `undecided` nem keletkezik.
- `E20` — `not-needed` projekt: a terv *Telepítés* része nélkül és a „nincs futó környezet” sorral a `03a` / `03b` / `04` kapuja `exit 0`; ugyanez integrációs teszttel, koordináta-tábla nélkül `exit 1`.
- `E21` — „HTTPS mindenhol: nem” mellett `http://` cím nem `Must fix`; a TLS-tábla üres cellája elfogadott; egy TLS-sor teszt nélkül `Suggested`, nem `Must fix`.
- `E22` — `ready` deploy mellett a `09` 3/a három utat kínál, a „deploy nélkül” út merge-ig megy, a maradék kockázat a záró üzenetben.
- `E23` — meglévő `conventions.md` (`undecided`, `HTTPS mindenhol: igen`) → a frissítés a két ajánlást elé teszi; válasz nélkül nem változik semmi.

### 6.1 Tesztelés

Token nélküli záró teszt: a kör a telepítőt és a segédet érinti (shell + Python), modellhívás nincs benne, ezért
`type: auto` (T0 + T1 + T1′). Felmentett kihagyás nincs.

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

## 8. Végrehajtási utasítás

- Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` (a telepítő), majd `P10` → `P11` → `P12` → `P13` (a deploy és a TLS),
  végül `P6` → `P7` → `P8` → `P9` (a gyakorló spec és terv — a `P6` mérése már az új kötelezőséget veszi alapul);
  csomagonként egy commit (`feat|fix|docs: improve-list37 Pk — …`). A két rész független; a `P6` mérése előbb is jöhet.
- A `P6` első lépése a szabályonkénti mérés; ha egy szabályról nem dönthető el, épít-e rá későbbi fázis, a
  Felhasználó dönt (megállás).
- A `P2` és a `P3` a `P1` alparancsaira épül; a `P4` T0-esetei a `P1` commitjával együtt is jöhetnek.
- Élő próba (a Felhasználó gépén, interaktív terminál) a `P3` után: a fa billentyűi Linuxon és Windowson.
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
| `improvements/framework-development.md` | `:156` (*The tests do not write into the real repo*) | a `--path` már ír; a tesztek `ALESPEC_NO_HISTORY=1`-gyel | `L37-D12` |
| `README.md`, `README-HU.md` | — | nem érintett (mérve: a telepítés parancsa nem változik) | — |
| `improvements/meta-improve-prompts.md` | — | nem érintett (mérve: a `history`-t nem írja le) | — |
| `docs/{hu,en}/centralized-ci.md`, `plugins.md` | — | nem érintett (mérve: a „history” / „legutóbbi” találatok a git-előzményre és a plugin-példányra vonatkoznak) | — |
| `docs/hu/installation.md`, `docs/en/installation.md` | `:61` (a `--training-mode` sora), *Gyakorló mód* (`:86–`) | a gyakorló változatok listája a `02`–`04`-gyel és a quick-flow-val; a modell dönt, a jelölt üres táblák, megerősítés nélküli zárás | `L37-D13`–`D17`, `D20` |
| `docs/hu/quick-start.md`, `docs/en/quick-start.md` | *Gyakorló telepítés* (`:19–34`) | a felsorolás a spec / terv gyorsításával | `L37-D14` |
| `docs/hu/lightweight-flow.md`, `docs/en/lightweight-flow.md` | `:142` (gyakorló telepítés) | a quick-flow spec- és terv-része gyakorló módban | `L37-D20` |
| `docs/hu/quality-gates.md`, `docs/en/quality-gates.md` | a gépi kapu leírása | a gyakorló profil (a jelölt üres tábla, a megtartott szabályok) | `L37-D18` |
| `docs/hu/alespec-sdlc.md`, `docs/en/alespec-sdlc.md` | `:19` (gyakorló telepítés) | egy mondat a spec / terv fázisokról | `L37-D13` |
| `docs/{hu,en}/cycle-artifacts.md` | a spec / plan szakaszai | a „Gyakorló módban nincs használva” jelölés, és hogy a későbbi lépések mit tesznek helyette | `L37-D15`, `L37-D22` |
| `docs/hu/installation.md`, `docs/en/installation.md` | *Gyakorló mód* | a gyakorló `05` sem kérdez (az írási határ kivételével) | `L37-D21` |
| `docs/{hu,en}/concepts.md`, `conventions.md`, `troubleshooting.md`, `upgrade.md`, `centralized-ci.md` | — | a gyakorló mód említése nem a spec / terv fázisról szól — nem érintett (mérve; a deploy / TLS sorai lent) | — |
| `docs/{hu,en}/conventions.md` | a deploy-szakasz, a „HTTPS mindenhol” mező | az új alapértékek (`not-needed`, `nem`), a kérdezés | `L37-D23`, `D26` |
| `docs/{hu,en}/quality-gates.md` | a HT1–HT3, DA1–DA4, KO1 leírása | a feltételes kötelezőség, a HT3 `Suggested`, az üres TLS-cella | `L37-D24`, `D27` |
| `docs/{hu,en}/full-flow.md`, `alespec-sdlc.md`, `skills-and-agents.md` | a `09` leírása, a deploy említései | a `09` három útja, a deploy alapból kimarad | `L37-D23`, `D25` |
| `docs/{hu,en}/cycle-artifacts.md`, `lightweight-flow.md` | a terv *Telepítés* és TLS-része, a „HTTPS mindenhol” | csak deployjal; a „nincs futó környezet” sor; a TLS-tesztek javaslatként | `L37-D24`, `D27` |
| `docs/{hu,en}/existing-project.md`, `upgrade.md`, `troubleshooting.md`, `self-healing-loops.md`, `centralized-ci.md` | az `undecided` deploy említései | az új alap; a meglévő projekt frissítésének egyszeri kérdése (`upgrade.md` új sor) | `L37-D23`, `D28` |
