# `list30` — Fekete doboz pluginok a validate három pontján, külön plugin-telepítővel; a Sonar az első gyári plugin (alapból `local`, `remote`-ra állítható)

> **Állapot:** `Master merge kész` (2026-11-28) — beolvasztva a main-be; 13 csomag, a keret tesztje zöld (917 eset)
> **Branch:** `improve-list30`
>
> **A cél** (a Felhasználó, 2026-11-25, `improvements/brainstorm/12-sonar-remote-k8s-szerver.md`, lezárva):
> a kiinduló kérdés: *„van egy sonar itt: http://k8s-…/sonar/projects — ezt kéne használjuk a validate
> fázisban. Ez működni fog a jelenlegi működéssel?”*; a beszélgetésből a plugin-modell újratervezése lett:
> *„Nem lehet dedikált plugin a sonar … a négy plugin típus egyike kell legyen”*; *„a sonar automatikusan a
> projektbe lokális konténer futtatással kerüljön be. És /as-project-setup paranccsal át lehessen állítani
> remote-ra”*; *„A plugin legyen tetszőleges bővítési lehetőség … minden fázisban legyen egy plugin run
> szekció, és oda lehessen rakni tetszőleges számú plugint”*; *„jó a before és after, kivéve a validate-ben,
> ahol kell egy dedikált validate_scan belépési pont is”*; *„most menjünk úgy, hogy csak a validate_scan pont
> legyen implementálva és a before_validate és after_validate, más még ne”*; *„a plugin mindig csak futtat egy
> fekete doboz dolgot, és visszatér”*; a 9 pontos összefoglaló (3. Döntések, `L30-D1`–`D17`).
> Kiinduló `main`: `748461e`.

## 1. A kör hatóköre

**Benne van:**

- a plugin-modell újraírása: fekete doboz, egy belépési pont, egyezményes bemenet (`input.json`) és válasz
  (`result.json`), három típus (`command`, `mcp`, `agent`) — `L30-D1`–`D6`;
- a pont-modell: minden fázisra `before_<fázis>` / `after_<fázis>`, a validate-ben ezen felül `validate_scan`;
  **megvalósítva a három validate-pont és a 09-es fázisok három `after` pontja** (`after_merge_deploy_test`,
  `after_create_pr`, `after_merge`) — `L30-D2`, `D16`;
- **a beépített értesítés és Jira-küldés kivezetése:** a `notify.py` és a `conventions.md` `Notification …` mezői
  megszűnnek, helyükre két gyári plugin: `webhook` (Slack / Teams) és `jira` (olvasás, komment, státusz-váltás) —
  `L30-D16`;
- a bekötés és a beállítás a plugin saját config-fájljában (`.alespec-plugins/<név>/…`); a `conventions.md`-ből
  minden plugin-tartalom kikerül (a statikus tábla plugin- és `validate`-sorai, a `## Kódelemzés`, a Sonar-szakasz)
  — `L30-D7`, `D8`;
- telepítés: új `install-plugin.sh` / `install-plugin.ps1`; „telepítve” = az ágens plugin-mappájában van; az
  `install.sh` alapból a `sonar-local`-t, az `mcp`-t és az `agent`-et telepíti — `L30-D9`;
- az `install-plugin` angol, alapból interaktív (célmappa, lista `installed` jelöléssel, kiválasztás), `--list`,
  `--help` — `L30-D17`;
- nyolc gyári plugin a repóban, alapból a `sonar-local`, az `mcp` és az `agent` települ — `L30-D10`, `D16`;
- **minden plugin gyári:** pluginot csak az ale-spec repóban lehet létrehozni, az új `/asdev-create-plugin`
  fejlesztői skillel; a termékben nincs plugin-létrehozó parancs, és nincs `--from` — `L30-D11`;
- kompatibilitás: verziózott szerződés, nyilvános segédmodul (`alespec_plugin.py`), belső import tilos, önteszt
  telepítéskor és keret-frissítéskor — `L30-D12`;
- a Sonar két külön gyári plugin lesz: `sonar-local` (a keret konténere, alapból telepítve) és `sonar-remote`
  (egy meglévő szerver: útvonal-előtag, token); a váltás a plugin cseréje — `L30-D13`;
- a plugin-fa kirajzolása — `L30-D14`;
- a plugin fájljai (`plugin.json`, `run.py`, `setup_plugin.md`) — `L30-D15`;
- a dokumentáció: a `sonar-plugin.md` megszűnik, a `plugins.md` alfejezete lesz; „gyári `command` plugin” szóhasználat;
  a „hook” szó marad, definiálva — 9.

**Nincs benne:**

- a többi fázis `before_` / `after_` pontja és a 09-es fázisok `before_` pontja (köztük az `after_implement`; az `implement` fázisú statikus sorok
  átmenetileg a `conventions.md` táblájában maradnak — `L30-D8`);
- plugin-katalógus, keresés, külön repóból / git-címről telepítés (`--from <git-cím>`);
- a `local` Sonar viselkedésének változása a modellre átíráson túl;
- a `sonar-remote` két gyengesége: a ciklus-projekt törlése a szerveren, a PR-elemzés Community szerveren (`Q5`;
  `improve-list30-for-nextcycle.md`).

### 1.1 Következő körökre

Külön fájlban: `improvements/improvement-cycles/improve-list30-for-nextcycle.md` (benne a brainstorm-munkafájl
hivatkozása). A kérdések lezárásakor ide kerül, ami kimarad.

## 2. A mért állapot (2026-11-25, `main` `748461e`)

### 2.1 A plugin-modell ma (`list27`)

- A séma négy fajtát ismer, egy működik: `KINDS = ("command", "agent", "skill", "tool")`, `SUPPORTED = ("command",)`
  (`prompts/scripts/plugin_loader.py:54–55`); a hookok: `HOOKS = ("check", "setup", "command", "verdict", "teardown",
  "forget-cycle")` (`:56`); a fázisok: `PHASES = ("implement", "validate")` (`:58`); a kódok: `OK, CONFIG, ENV, SKIP =
  0, 2, 4, 10` (`:65`).
- A hookot a keret indítja: `.py` → ugyanazzal a Pythonnal, más → futtatható fájlként (`plugin_loader.py:276`).
- A sor menete (`static-checks.py:485–530`): `command` hook (átírja a parancsot, `:493–499`) → `setup` (`:501–505`) →
  **a keret futtatja a parancsot** (`run_command`, `shell=True`, `--timeout` alap 1800 s, túllépés `124`, `:466–472`,
  `:507–508`) → `verdict` (`AS_EXIT`, `AS_LOG`; vagy `builtin:exit-code` / `builtin:sarif`, `:509–528`).
- A bemenet ma környezeti változók (`docs/hu/plugins.md:76–93`): `AS_PLUGIN_DIR`, `AS_PLUGIN_NAME`, `AS_ROUND_DIR`,
  `AS_OUT_DIR`, `AS_CYCLE`, `AS_PHASE`, `AS_RUN`, `AS_CONVENTIONS`, `AS_ROW`, `AS_LANG`, `AS_SCRIPTS_DIR`, `AS_EXIT`,
  `AS_LOG`. Az `AS_RUN`-t a pluginok közül csak a Sonar olvassa (`sonar_common.py:720`).
- A válasz ma `<kör-mappa>/plugins/<sor>/result.json`: `plugin`, `verdict` (`PASS`·`FAIL`·`ENV`·`STOP`·`SKIPPED`),
  `reason`, `items[]` (`id`, `title`, `blocking`, `fixer`, `severity?`, `location?`, `evidence?`, `threshold?`),
  `artifacts[]` (`docs/hu/plugins.md:105–119`). A keret a tételből a `severity`-t (`round-log.py:472`) és az
  `evidence`-t (`plugin_loader.py:375`) használja, a `threshold`-ot nem (grep).
- A bekötés a `conventions.md` statikus táblájában: `Bukás` = `plugin: <név>`, `Fázis` ∈ `phases`
  (`docs/hu/plugins.md:121–137`); a kötelező `## Kódelemzés` `Kódelemző:` mezője egy sor neve
  (`conventions-check.py:99–142`, `analyzer_field`).
- A plugin hozhat saját `conventions.md`-szakaszt (`texts.conventions_section`); a Sonaré a két mód-mező, a
  scanner-beállítások, a QG-elvárás (`prompts/plugins/command/sonar/lang/hu/conventions-section.md`, 19 sor). A mód
  két helyen áll: a szakaszban és a `.alespec-env/sonar.env` `SONAR_MODE`-jában; eltérés → `exit 2`.
- A plugin-pontok ma: az `implement` vége (a PH1 tesztek után, `prompts/skills-hu/06-implement.md:362–375`; ugyanez a
  `small-change`, a `quick-flow` és a javító önellenőrzése, `prompts/shared-hu/fix-mode-implement.md:61`) és a validate
  statikus rétege (a gyors és a nehéz tesztek között, `prompts/shared-hu/validate-steps.md:76–93`), + `teardown` a
  validálás végén és `forget-cycle` a ciklus lezárásakor.

### 2.2 A Sonar-plugin ma

- `prompts/plugins/command/sonar/`: 7 hook-fájl (1389 sor, ebből `sonar_common.py` 825, `verdict.py` 271, `check.py`
  139), `plugin.json` 42 sor, `lang/{hu,en}/` (`conventions-section.md`, `fix-guide.md`, `setup-interview.md`).
- A keret belső moduljait importálja: `lang_keys` (`fld`, `sec`, `ui`, `doc`; 145 hívás a hookokban, 128 sorban), `secrets_env`
  (`env_only`, `find_root`, `legacy_exit`, `read_env_value`, `msg`, `load_secrets`), `plugin_loader` (`cycle_token`),
  `doc_parsers` (`read_review_and_merge`) — `sonar_common.py:89–91, 147, 709, 719, 729`.
- A `remote` mód útvonal-előtagot kezel (`SONAR_PATH`, `sonar_common.py:204–223`); `http` mellett a port 80 alapból.

### 2.3 A k8s-szerver (a kiinduló kérdés, 2026-11-25, `curl`)

- `GET /sonar/api/system/status` → `UP`, `26.11.0.134175`; előtag nélkül `404`. `edition: community`;
  `sonar.forceAuthentication=true` (token kell); a `sonar-users` csoportnak `scan` és `provisioning` joga van; az új
  kód alapja `PREVIOUS_VERSION`; a szerveren egy `sonar-proba-cycle-01` projekt 3 sikeres elemzéssel (aznap) — a mai
  `remote` út ezzel a szerverrel működik.
- A gyengeségek (`docs/hu/sonar-plugin.md`, „Az új kód”): `remote` módban nincs alap-scan → a ciklus első
  elemzésének új-kód feltételei üresek; a `<kulcs>-cycle-NN` projektet a keret nem törli; a CI PR-elemzése Community
  szerveren `exit 4` (`docs/hu/centralized-ci.md:732`). A találatokat a verdict az egész projektre kéri
  (`verdict.py:197–200`).

### 2.4 A telepítő

- A gyári pluginokat a telepítő **mindet, minden telepítéskor** a scriptek mellé másolja (`install-helper.py:273`,
  `copy_plugins` `:291–310`), követett fájlként (`alespec-install.json`, sha256); a megszűnt fájlt frissítéskor törli.
  `plugin add` nincs. Telepítő: `install.sh` és `install.ps1`.
- A `.alespec-plugins/` projekt-mappa: a telepítő nem hozza létre, de ha létezik, README-t ír bele
  (`install-helper.py:2556–2564`); az eltávolítás meghagyja (`PROJECT_KEPT`, `:1751`).
- A keret 5 platformra telepít (`docs/hu/installation.md:14`); az MCP-kapcsolat és az alágens a platform
  munkamenetéé, a keret Python-scriptje nem éri el.
- A keret csak a Python standard könyvtárát használja: `import yaml` sehol (`grep -rln "import yaml" prompts/scripts
  prompts/plugins tests/lib` → üres); a minimum Python 3.9 (`docs/hu/installation.md:27`) → `tomllib` (3.11+) sincs.

### 2.5 A promptok és a CI

- A plugin- és kódelemző-fogalmakat (`plugin_loader`, `static-checks.py`, `plugin: `, `Kódelemző`, `cv_code_analysis`,
  `f_code_analyzer`) 34 prompt-fájl hordozza (grep, mindkét nyelv): a `00-project-setup`, `06-implement`,
  `07-validate`, `08-doc-sync`, `quick-flow`, `small-change`, `validate-quick-flow` skill; a `validate-steps`,
  `validate-loop`, `fix-mode-implement`, `conventions-change` közös blokk; az `as-test-runner` ágens; a
  `lang/*/00-project-setup.md`, `07-validate.md`, `plugins-readme.md`, `secrets-readme.md`; a `status-keys.json`.
- Scriptek: `plugin_loader.py` (533), `static-checks.py` (533), `conventions-check.py`, `doc_parsers.py`,
  `run-tests.py`, `roadmap-close.py`, `cycle-renumber.py`, `product-text-check.py`.
- A CI: `prompts/ci/ci-run-review-merge.sh:857–868` a drága futás előtt `static-checks.py --check` (`--ci`/`--local`);
  a jelenlét-lista (`:625`) a `plugin_loader.py`-t is kéri.
- Az `as-quick-flow` telepítve legfeljebb 445 sor (`framework-development.md` 1.); ma 440 (hu) / 442 (en) sor
  (scratchpad-telepítés, `--sdd-mode isolated`, a validáláskor) — a P3 a quick-flow-ban legfeljebb 3 sorral nőhet; ha
  több kell, más szövegből kell helyet csinálni.

### 2.6 A tesztek

- T0 plugin- és Sonar-esetek (`tests/lib/t0scripts.py`, `SCRIPT_CASES`): `sonar-common/*` (4), `static-checks/ci-remote`,
  `static-checks/sonar-*` (3), `sonar-plugin/*` (3), `plugin-loader/errors`, `static-checks/plugin-contract`,
  `static-checks/plugin-builtin-verdicts`, `static-checks/plugin-modes`, `framework-files/alespec-plugins`,
  `install-helper/plugins-upgrade`; a próba-plugin: `fake_plugin` (`t0scripts.py:3103`); a telepítés ellenőrzése
  `_check_plugins` (`tests/lib/t0.py:342`).
- A végigfutás egy zöld próba-plugint köt be (`fake-analyzer`, `tests/lib/e2e.py:145, 205`).
- T1/T1′: plugin-eset nincs (`grep -c plugin tests/bats/install.bats tests/pester/install.Tests.ps1` → 0).

### 2.7 A dokumentáció (grep: `plugin`, `Kódelemző|Code analyzer`, `plugin: `, `sonar-plugin.md`, `result.json`,
`teardown|forget-cycle`, `Sonar mode in`)

- A találatok soronként (hu; újramérve a validáláskor a `748461e`-n:
  `grep -ciE 'plugin|kódelemző|code analyzer|result\.json|teardown|forget-cycle|sonar mode in'`): `plugins.md` 72,
  `sonar-plugin.md` 41, `centralized-ci.md` 34, `ale-spec-directory-structure.md` (a gyökérben) 28, `quality-gates.md` 22,
  `self-healing-loops.md` 14, `README-HU.md` 11, `skills-and-agents.md` 7, `full-flow.md` 7, `conventions.md` 6,
  `installation.md` 6, `upgrade.md` 5, `troubleshooting.md` 5, `process-diagram.md` 5, `README.md` (docs) 3,
  `cycle-artifacts.md` 2, `alespec-sdlc.md` 2, `model-selection.md` 1, `existing-project.md` 1 — az `en` fa ugyanígy.
  A Sonar- és értesítés-említések ezen felül (`sonar`, `notify`, `értesítés`) a 9. szakasz soraiban, sorszámmal.
- A `sonar-plugin.md`-re 10 fájl hivatkozik (`README.md`, `README-HU.md`, `docs/{hu,en}/README.md`, `plugins.md`,
  `quality-gates.md`, `centralized-ci.md`).
- A Sonar szóhasználata nem egységes: „beépített `command` plugin” (`plugins.md:158`, `quality-gates.md:21`) vs.
  „beépített kódelemző (plugin)” (`sonar-plugin.md:5`, `centralized-ci.md:12, 717–718`, `installation.md:120`,
  `upgrade.md:22`); ugyanez a kódban (`static-checks.py:35`, `doc_parsers.py:1659`, `product-text-check.py:23, 88`,
  `sonar_common.py:2`, `status-keys.json` `sqc_doc`).
- A „hook” szó két dolgot jelöl: a plugin hookjai és a projekt `.alespec-hooks/sandbox.sh`-ja (más kód-szerződés).

### 2.8 A spec-kit összevetés (használat; helyi klón `04437605`, 2026-10-09)

- Egység: az extension (`extensions/EXTENSION-API-REFERENCE.md:16–88`); események minden fő parancs előtt és után
  (`:616–637`), egy eseményre több hook `priority` szerint; bekötés a `.specify/extensions.yml`-ben; a plugin
  beállítása a saját config-fájljában (`.specify/extensions/<id>/<id>-config.yml`, rétegezve,
  `EXTENSION-USER-GUIDE.md:340–360`).
- Egy hook = egy parancs, fekete doboz; a hookot **a modell** hajtja végre („The actual execution is delegated to
  the AI agent”, `src/specify_cli/extensions/__init__.py:6223–6246`); visszatérési szerződés nincs.
- Átvesszük: a `before_`/`after_` pontokat, a több-plugin-egy-ponton sorrendet, a plugin saját configját. Nem
  vesszük át: a modell által végrehajtott hookot (nálunk script futtat, válasszal).

### 2.9 Kockázatok

- **Méret.** A kör a plugin-szerződést, a validate fázist, a `00`-t, a telepítőt, egy új skillt, nyolc gyári plugint és
  ~20 doksi-oldalt érint mindkét nyelven. → `Q9`: egy kör marad (a Felhasználó, 2026-11-26).
- **`mcp` / `agent` típus futtatása.** A script nem hívhatja; a fázis promptjának kell a modellel meghívatnia, és a
  választ a script ellenőrzi — egy új, prompt és script közti átadás (`7/r`: a hívó szó szerint ad át).
- **A régi projektek.** A `conventions.md` plugin-tartalma megszűnik; átvezetés nincs (`Q6`) — a régi projektet újra
  kell beállítani.
- **A `validate_scan` hurok-garanciái** (stabil `id`, ismétlés-számláló, `7/l`–`7/n`) nem gyengülhetnek.

## 3. Döntések

**`L30-D1` — A plugin fekete doboz, egy belépési ponttal.** A plugin egy futtatható egység, amely egy bemenetet kap,
lefut, és egy választ ír; a keret a belsejébe nem lát. A mai hat hook és a keret által futtatott parancs megszűnik
(`plugin_loader.py:56`, `static-checks.py:485–530`). *Forrás: a Felhasználó, 2026-11-25 („mindig egy belépési pont
van, egy fekete doboz a plugin”).*

**A takarítás ugyanazon a belépési ponton megy** (`Q2`). Az `input.json` egy `action` mezőt kap: `run` (a bekötött
ponton futás), `teardown` (takarítás) vagy `check` (a beállítás próbája, `Q16`). A plugin a configjában mondja meg, hol kér takarítást:

```json
{
  "plugin":   "sonar-local",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 10 } ],
  "teardown": [ { "point": "after_validate", "priority": 10 } ]
}
```

- **`plugin`** — a futtatott kód **neve**, nem az útja (`Q11`): a keret a futó platform plugin-mappájában keresi
  (`<platform-scripts-mappa>/plugins/<plugin>/`), mert a config a platformok közt közös, a kód platformonként külön
  példányban áll. Mindig ott van, a példányt létrehozó `/as-project-setup` írja (`Q20`; pl. a `sonar-local` példány:
  `"plugin": "sonar-local"`, a `lint` példány: `"plugin": "command"`). Ha a kód a futó platformon hiányzik, a példány
  `FAIL_FATAL` („a kód hiányzik: `install-plugin command`”). A config és a kód kapcsolata így nem a mappanév egyezése.
- **`teardown: after_validate`** — a validálás végén, **egyszer**, a keret `action: "teardown"`, `point.name:
  "after_validate"` bemenettel hívja a plugint. **A validálás minden kimenetén fut** — a `PASS`-on és minden megálláson is
  (a mai `--teardown` helye, `prompts/shared-hu/validate-steps.md:93`) —, az `after_validate` `run` pluginjai után;
  **az `after_<fázis>` `run` pluginjai is a fázis minden kimenetén futnak, egyszer, a fázis zárásakor** (`Q24`) — a
  sikeren és a megálláson is; a megállás ágán a válaszuk már nem állít meg semmit (a `FAIL_*` figyelmeztető sor, mint a
  `teardown`-nál), sikerkor a `L30-D6` szabálya érvényes.
- **A Sonar itt mindent lebont, amit a validáláshoz létrehozott:** leállítja a saját `local` konténerét, és törli a
  ciklus `<kulcs>-cycle-NN` projektjét. **Külön `cycle_close` nincs** — a mai `--forget-cycle` (a ciklus lezárásakor
  és átszámozásakor, `prompts/scripts/roadmap-close.py:27–35`, `cycle-renumber.py:399`) és a Sonar `forget-cycle`
  hookja megszűnik. **Következmény:** ha a validálás ugyanabban a ciklusban újra fut (például a PR köre a fejlesztő
  gépén), a Sonar az alap-scant újra lefuttatja (néhány perc).
- **Egy takarítás soha nem állít meg semmit.** A válasza ugyanaz a szerkezet (`L30-D5`); a `FAIL_FIXABLE` /
  `FAIL_FATAL` egy figyelmeztető sor a riportban és a kimenetben, az `instructions`-szel együtt.
- **A takarítás csak azt bontja le, amit a plugin maga hozott létre** (a mai szabály: a keret a címke nélküli
  Sonar-konténerhez nem nyúl).
- A `teardown` értéke ebben a körben: `after_validate`; a többi fázis `after_<fázis>` pontja a pontokkal együtt jön
  (`improve-list30-for-nextcycle.md`).

*Forrás: a Felhasználó, 2026-11-26 („legyen az a), de jobban fejtsük ki … valahogy így kéne a plugin config-ban:
teardown = after_validate”; „de kell külön cycle_close is?”; „az after_validate csak egyszer fut le”).*

**`L30-D2` — Pontok.** A modell minden fázisra két pontot ismer: `before_<fázis>` (a fázis elején) és
`after_<fázis>` (a záró commit előtt); ahol a fázisnak van természetes belső lépése, ott ezen felül fázison belüli
pontot is (a teljes lista a lenti pont-katalógus, `Q43`), a validate-ben `validate_scan` (a mai statikus réteg helye, a gyors
és a nehéz tesztek között, a javító hurkon belül). **Ebben a körben a `before_validate`, a `validate_scan`, az
`after_validate`, és a 09-es fázisok `after` pontjai készülnek el: `after_merge_deploy_test` (`/as-merge-deploy-test`),
`after_create_pr` (`/as-create-pr`), `after_merge` (`/as-merge`, a PR köre) — `L30-D16`, `Q25`.** Egy ponton tetszőleges számú plugin fut, sorrendben: **a `priority` szám** a plugin configjában (a kisebb előbb,
alapértéke `10`), egyenlő számnál a plugin nevének ábécésorrendje (`Q3`). **A takarításnak is van saját
prioritása** (`teardown: [{ point, priority }]`), ugyanezzel a szabállyal; a pont takarításai a `run` pluginjai
után futnak.

**A pont-katalógus** (`Q43`, a Felhasználó kérése). A keret minden pont nevét most rögzíti — a következő körök
nem nevezik át őket, csak megvalósítják; a katalógust a `plugin_loader.py` tartja (egy lista), és a `plugins.md` ábrája
ezt mutatja fázisonként, a megvalósítottakat kiemelve. A név `before_<fázis>` / `after_<fázis>`; a fázis rövid neve a
skill nevéből, az `as-` és a `write-` előtag nélkül, kötőjel helyett aláhúzással (`spec`, `plan_code`, `plan_test`,
`tasks`, `analyze`, `implement`, `validate`, `doc_sync`, `merge_deploy_test`, `create_pr`, `merge`); a fázison belüli pont a fázis neve + a lépés. ✅ = ebben a körben megvalósul.

| fázis (skill) | pont | hol fut | példa |
|---|---|---|---|
| ciklusnyitás (`cycle-open.py --create` — bármelyik skill nyitja: `/as-add-cycles`, `quick-flow`, `small-change`, `/as-report-bug`, a 02) | `after_cycle_open` | az ág és a mappa létrejötte után | Jira-jegy „In Progress” |
| 02 `/as-write-spec` | `before_spec` · `spec_review` · `after_spec` | elején · a vázlat kész, jóváhagyás előtt · záráskor | Jira-jegy a bemenetbe · irányelv-ellenőrzés · komment |
| 03a `/as-write-code-plan` | `before_plan_code` · `plan_code_review` · `after_plan_code` | ugyanígy | ADR-ek · architektúra-ellenőrzés (`agent`) · értesítés |
| 03b `/as-write-test-plan` | `before_plan_test` · `plan_test_review` · `after_plan_test` | ugyanígy | a meglévő tesztkészlet · lefedettség-terv · értesítés |
| 04 `/as-write-tasks` | `before_tasks` · `after_tasks` | elején · záráskor | — · Jira-aljegyek a taskokból |
| 05 `/as-analyze` | `before_analyze` · `analyze_scan` · `after_analyze` | elején · az elemzés közben (tételei az analyze riportjába) · záráskor | — · saját konzisztencia-ellenőrzés · értesítés |
| 06 `/as-implement` | `before_implement` · `implement_check` · `after_implement` | elején · minden task `[CHECK]`-je után (új pont; a mai `implement` statikus sorok — a fázis végén, egyszer — utódja az `after_implement`, `L30-D8`) · záráskor | adatbázis indítása · lint taskonként · gyors Sonar |
| 07 `/as-validate` | `before_validate` ✅ · `validate_scan` ✅ · `after_validate` ✅ | `L30-D2`, `D6` | — |
| 08 `/as-doc-sync` | `before_doc_sync` · `doc_sync_scan` · `after_doc_sync` | elején · a szinkron után, a zárás előtt · záráskor | — · doksi-linter, linkek · publikálás |
| 09 `/as-merge-deploy-test` | `before_merge_deploy_test` · `before_deploy` · `after_deploy` · `after_merge_deploy_test` ✅ | elején · léptetés után, deploy előtt · health-check után, dev-teszt előtt · záráskor | — · release notes · DAST (OWASP ZAP), smoke · értesítés |
| 09a `/as-create-pr` | `before_create_pr` · `after_create_pr` ✅ | elején · a PR létrejötte után | — · értesítés |
| 09b `/as-merge` (CI: a PR köre) | `before_merge` · `after_merge` ✅ | elején · a PR körének zárása (`Q41`) | — · értesítés, Jira |

A `quick-flow` és a `small-change` nem kap saját pontot: ugyanazokat a lépéseket futtatják, az `implement_check` és a
validate-pontok szolgálják ki őket. `cycle_close` nincs (`Q2`). A `*_scan`, a `*_review` és az `implement_check`
válasza a `validate_scan` mintájára javítható tételeket ad (a pont-következményük a megvalósító körben dől el).

**Érvénytelen pont a configban** (`Q43`). A betöltő (`plugin_loader.py`) a példány `run` / `teardown` pontjait a
katalógushoz méri:
- **ismeretlen név** (elírás, kitalált pont — pl. `after_validte`): **hiba** — a példány `FAIL_FATAL` minden ponton
  („unknown anchor `after_validte` in `.alespec-plugins/03-lint/config.json`; valid: …”, a legközelebbi névvel
  javaslatként); a plugin-fában hibaként jelölve, a `--preflight` megáll rajta; az `/as-project-setup` ilyet nem ír,
  és a kézzel szerkesztett configot a plugin-fa kirajzolásakor jelzi;
- **a katalógusban van, de még nincs megvalósítva** (pl. `after_spec`): **figyelmeztetés** — a példány többi pontja
  rendesen fut, ez a bekötés nem fut („anchor `after_spec` is not implemented yet — this binding never runs”); a
  plugin-fában „még nem fut” jelöléssel, a pont-futtató és a `plugin_loader.py list` kimenetében egy figyelmeztető
  sorral; az `/as-project-setup` ilyen pontot nem kínál fel.
*Forrás: a Felhasználó, 2026-11-26 (`Q43`: „legyen egy ábra, ahol ott van az összes anchor pont … az összes olyan
anchort találjuk ki, ami értelmes lehet az adott fázisban”; „legyen hibaüzenet, figyelmeztetés, ha a plugin configba
olyan anchor kerül, ami nem valid”).*

**A pont-futtató: `prompts/scripts/plugin-run.py`** (`Q39`) — `--point`, `--resume`, `--no-model`, `--preflight`,
`--teardown`, `--check`. A `plugin_loader.py` a betöltő marad, újraírva (a config, a kód, a séma, a példánynév, a
plugin-fa `list`-je, a pont-katalógus és a pontok ellenőrzése, `Q43`); a `static-checks.py` ezután csak a `conventions.md` tábla `implement` sorait futtatja (átmenet,
`L30-D8`), plugin-ága nincs. A lista „pont-futtató” szava ezt a scriptet jelenti.

**Vegyes típusok egy ponton: szakaszos futás** (`Q29`). A pont-futtató a pont pluginjait sorrendben veszi: a `command`
pluginokat maga futtatja, az első `mcp` / `agent` pluginnál megáll, megírja a bemenetét, és kiírja a modellnek, kit
hívjon (a példány, a típus, a `mcp.md` / `agent.md` és az `instructions.md` útja, az `out_dir`); a modell meghívja,
majd `--resume`-mal visszahívja a futtatót, amely a választ a sémához méri, és onnan folytatja. A `priority`-sorrend
így típustól függetlenül pontosan érvényes — az, amit a config és a plugin-fa mutat. A futás állapota (hol tart a
pont) a pont `out_dir`-jei mellett, a ciklus mappájában áll, így egy megszakadt munkamenet után is folytatható. A
modell lépése a fázis promptjában egy rövid hurok („amíg a futtató hívást kér: hívd meg, `--resume`”).
*Forrás: a Felhasználó, 2026-11-25; 2026-11-26 (`Q29`: (a)).*

**Modell nélküli futás** (`Q30`). Ahol a pontot shell futtatja modell nélkül — a központi CI-ben a
`ci-run-review-merge.sh` a mai `notify` két hívásának helyén (`:526` a `ce_fail`-ben, `:1320` a zöld ágon), hogy az
értesítés az ágens összeomlásakor és az ágens előtti megálláskor is kimenjen; így az `after_merge` a CI-ben —, a futtató `--no-model` kapcsolóval fut: a `command` pluginok rendesen,
az `mcp` / `agent` példány `SKIPPED` („no model in this context”), a riportban és a plugin-fában látszik; semmi nem
áll meg miatta. **Az `after_merge` jelentése: a PR körének zárása** (`Q41`, a `Q37` helyett). A központi CI a `09b`-t nem
futtatja és nem olvaszt be (`09b-merge.md:65`; a `09b` első három lépését a shell valósítja meg,
`ci-run-review-merge.sh:93–96`; a zöld pipa után az ember olvaszt be). Ezért az `after_merge` a `/as-merge`-ben a merge
után vagy a megálláskor fut, **a CI-ben a futás végén, merge nélkül**: a shell hívja (`plugin-run.py --point after_merge
--no-model`), **egyszer, minden kimeneten** — a `ce_fail`-ben (az ágens előtti megálláskor is, mint ma a `notify
fail`) és a zöld ág végén, a CE7 / CE7b pipa után, a `ce_done` előtt; egy jelző (a shell változója) gátolja, hogy a
`ce_fail` másodszor is hívja. Nem hív: a `--dry-run`, a CE9 ismételt futása (`done` / `failed` — a pont már lefutott)
és a verseny miatti kilépés (a forrás-ág továbblépett, `:1309` — az új futás zár) — a P12 sorolja fel. A plugin a ciklus fájljaiból és a környezetéből (`CI=true`) tudja, mi történt; egy
beolvasztáshoz kötött példányt (pl. egy „Done”-ra váltó `jira` `transition`) `skip_in_ci`-vel kell beállítani — ezt a
`plugins.md` és a `jira` `setup_plugin.md`-je kimondja. Az `/as-project-setup` a bekötéskor figyelmeztet, ha `mcp` / `agent` példány kerül egy modell
nélkül is futó pontra (értesítésre `command` példányt ajánl).
*Forrás: a Felhasználó, 2026-11-26 (`Q30`: (a); `Q41`: a PR körének zárása).*

**Előellenőrzés a CI-ben** (`Q34`). A CI-belépő a drága ágens-futás **előtt** lefuttatja a pont-futtatót
`--preflight`-tal: minden bekapcsolt `command` példány `check`-je azokon a pontokon, amelyek ebben a CI-jobban
futnak (a három validate-pont és az `after_merge`); hiányzó titok vagy beállítás → a CI az ágens indítása előtt
megáll, a változó nevével és a teendővel. Az `mcp` / `agent` példány itt kimarad (nincs modell, `Q30`). A mai
előellenőrzések helyére lép: a Sonar CI-változóié és a `notify.py --dry-run` (`ci-run-review-merge.sh:899`).
*Forrás: a Felhasználó, 2026-11-26 (`Q34`: (a)).*

**`L30-D3` — Típusok: `command`, `mcp`, `agent`; a típus azt jelenti, ki futtatja.** `command`: a keret scriptje
indítja, a belépési pont **kötelezően Python-fájl**, ugyanazzal a Pythonnal (`plugin_loader.py:276` mintájára);
a rendszerfüggő viselkedés (`podman`/`docker`, útvonalak) a pluginé. `mcp`: egy MCP-szerver eszköze; `agent`: egy
alágens a plugin feladat-leírásával — mindkettőt a modell hívja a munkamenetből (2.4: a script nem éri el), a választ
a script ellenőrzi. A régi `skill` és `tool` fajta megszűnik; a mappa-szintű fajta (`plugins/<fajta>/<név>/`) helyett
a típus a `plugin.json` mezője. *Forrás: a Felhasználó, 2026-11-25 („ok”, „legyen kötelezően python”).*

**`L30-D4` — A bemenet: `input.json`, a keret írja.** Egy szerződés minden típusnak:

```json
{
  "contract": 1,
  "plugin": { "name": "<név>", "type": "command | mcp | agent", "version": "<verzió>" },
  "point":  { "phase": "validate", "name": "before_validate | validate_scan | after_validate | … (a katalógus neve)" },
  "action": "run | teardown | check",
  "project_root": "<abszolút út>",
  "out_dir":      "<relatív út a project_root-tól — a pont rögzített mappája>",
  "cycle": {
    "id": "cycle-NN", "dir": "specs/cycle-NN-<név>",
    "base_commit": "<a ciklus kiinduló commitja>", "head_commit": "<a mostani commit>",
    "round": { "number": 2, "dir": "<a kör mappája>" }
  }
}
```

A `cycle.round` csak a `validate_scan`-ben áll. **`action: check`** (`Q16`): a plugin a beállításait és a környezetét
nézi meg (eszköz, elérhetőség, token), és ugyanabban a válasz-szerkezetben felel (`PASS` / `FAIL_FATAL` +
`instructions`); semmit nem ír a configba (ami számolható — pl. a szabad port —, azt a `run` számolja); a
bemenetében nincs `point` és `cycle`. Hívója az `/as-project-setup` a példány kérdései után és az önteszt (`L30-D12`). Átadás: `command` → az `AS_INPUT` környezeti változó az útját adja;
`mcp` → a modell olvassa, és az `mcp.md` szerint rakja össze az eszköz argumentumait (`Q17`); `agent` → a feladat szövegében. Rögzített nevek, nem mezők: a válasz
`<out_dir>/result.json`, a config `.alespec-plugins/<név>/config.json` (`Q8`). **Az `out_dir` a ciklus mappájában
van** (`Q24`), és **a pont rögzített tulajdonsága** (`Q38`): a keret pontonként egy beégetett helyet számol, az
`input.json`-ban relatív útként (a `project_root`-tól) adja át, és a plugin oda írja a válaszát és a riportjait. A
validate mindhárom pontja a validálás aktuális körének mappájába ír; a pont neve az útban van, mert egy példány több
ponton is futhat (a Sonar a `validate_scan`-en fut, az `after_validate`-en takarít), és a két futás nem írhatja felül
egymást. A takarítás a pontja `out_dir`-jének `teardown/` almappájába ír
(`<…>/<példány>/teardown/`), így ugyanazon a ponton a futás és a takarítás sem írja felül egymást. A
`merge-deploy-test/` a fázis pluginjaié; a dev-teszt bizonyítéka a `dev-test/`-ben marad, és az továbbra is csak
deploy mellett készül (`Q42`). (`<c>` = `<cycle.dir>/test-report`)

| pont | `out_dir` |
|---|---|
| `before_validate` | `<c>/validate/round-NN/plugins/before_validate/<példány>/` (a validálás induló köre) |
| `validate_scan` | `<c>/validate/round-NN/plugins/validate_scan/<példány>/` |
| `after_validate` | `<c>/validate/round-NN/plugins/after_validate/<példány>/` (a validálás utolsó köre) |
| a PR köre | ugyanez a `<c>/pr-validate/` alatt |
| `after_merge_deploy_test` | `<c>/merge-deploy-test/plugins/<példány>/` |
| `after_create_pr` | `<c>/create-pr/plugins/<példány>/` |
| `after_merge` | `<c>/merge/plugins/<példány>/` |

*Forrás: a Felhasználó, 2026-11-26 (`Q38`: „az anker pont saját bedrótozott tulajdonsága, amit az input json-ba átad a
plugin-nek … Ez egy relatív útvonal … validate esetében ez a cikluson belüli validációs kör”).* **A plugin a ciklus minden fájlját (artefaktumát) olvashatja** (a spec, a
terv, a riportok, a hibaleírás — `failed-validation-NN.md` —, a korábban futott pluginok `out_dir`-je és `result.json`-ja):
a fázis kimenetét és a többi plugin eredményét innen veszi; a bemenet ezért nem kap külön `outcome` mezőt. **Kimaradt, mérlegelve:** a plugin
config-tartalma (a plugin maga olvassa), a futás helye (`local`/`ci` — a plugin a környezetéből tudja), a rendszer
(a Python-plugin maga megállapítja), a változott fájlok (a `base_commit`/`head_commit`-ből számolható), az előző kör
válasza (a körök közti követés a kereté), a nyelv (a plugin angol, `Q15`, `L30-D15`). *Forrás: a Felhasználó,
2026-11-25 (pontonként); 2026-11-26 (`Q15`).*

**`L30-D5` — A válasz: `<out_dir>/result.json`, a plugin írja — egy szerkezet minden pluginra.**

```json
{
  "contract": 1,
  "status":  "PASS | SKIPPED | FAIL_FIXABLE | FAIL_FATAL",
  "message": "<egy mondat — mi történt>",
  "items":   [ { "id": "<stabil azonosító>", "text": "<mi a baj / mi a teendő>" } ],
  "reports": [ "<a plugin saját riportjai az out_dir-ben, például sonar-report.md>" ],
  "instructions": "<szabad szöveg a ponton folytató ágensnek — választható>"
}
```

- `status`: a javíthatóság **a válaszé**, nem a tételé (tétel-szintű `fixable` nincs). `SKIPPED` = nem futott, az
  okkal a `message`-ben.
- `message`: mindig kötelező (`PASS`-nál is, például „0 találat”).
- `items`: csak `FAIL_FIXABLE` és `FAIL_FATAL` mellett; `FAIL_FIXABLE`-nél legalább egy. A tétel két mezője: `id`
  (stabil — ugyanaz a hiba minden körben ugyanazt kapja; az alakját a plugin adja; a hurok ismétlés-számlálója erre
  épül) és `text` (szabad szöveg; hogy fájlt, sort, csomagot vagy URL-t említ, a pluginon múlik).
- `reports`: választható; **a plugin maga készíthet riportokat** (tipikusan a Sonar riportja), tetszőleges
  formátumban, az `out_dir`-ben. A keret a validálási riportban hivatkozik rájuk, és a `validate_scan`-ben a javító is
  megkapja őket; a súlyosság, a hely, a táblázatok ide valók, nem a tételbe.
- `instructions`: választható, bármelyik státusz mellett; szabad szöveg annak az ágensnek, amely a plugin futása
  után a ponton folytatja — a `validate_scan`-ben `FAIL_FIXABLE`-nél a javító (a tételekkel és a riportokkal
  együtt), egyébként a fázist futtató ágens, amely megálláskor az embernek adja tovább. Megmondja, *hogyan*
  dolgozzon az ágens a tételeken és a riportokon (például „a riport X táblája adja a sorokat”); a tételek
  mondják meg, *mit* (és a hurok azokat számolja). **Szabályok:** (1) nem írhatja felül a keretet — a státuszt és
  a pont következményét a keret dönti el; ütközésnél a keret szabálya érvényes; (2) nem tágíthatja a javító
  hatókörét — szabályt kikapcsolni, sort elnémítani, a plugin beállítását gyengíteni, a `.alespec-plugins/`-t
  írni ezután sem szabad (`docs/hu/plugins.md:33`); a szöveg a pluginból jön, és egy elemzett kód üzenetét is
  visszhangozhatja — adatként kezelendő; (3) a keret szó szerint adja át, nem foglalja össze (`7/r`). A mai
  `fix_guide` (a `plugin.json` `texts.fix_guide`-ja) megszűnik — a Felhasználó: „fix_guide nem kell”.
- A keret ellenőrzi az összhangot; az érvénytelen válasz (hiányzó fájl, hibás JSON, ismeretlen státusz, `message`
  nélkül, `PASS`/`SKIPPED` tétellel, `FAIL_FIXABLE` tétel nélkül, `id`/`text` nélküli tétel, `out_dir`-en kívüli
  riport, időtúllépés) `FAIL_FATAL`, a hiba megnevezésével.
- Megszűnik a mai `verdict`, `reason`, `blocking`, `fixer`, `severity`, `location`, `evidence`, `threshold`,
  `artifacts[]`, `plugin` és a `fix_guide` (helyette az `instructions`).

*Forrás: a Felhasználó, 2026-11-25 – 26 („a severity és location sonar specifikus”; „a fixable sem jó. Az egész
válasznak van egy státusz … ki kell találni, hogy hogy tudunk egy olyan válasz struktúrát csinálni, ami mindenre
működik”; „ok. Legyen így. a plugin maga készíthet riportokat, tipikusan egy sonar riportot”; „lehetne egy dedikált
mező: instructions … bármi lehet, de figyelembe kell venni, ha van”; „fix_guide nem kell”).*

**`L30-D6` — A következményt a pont adja, nem a plugin.**

| pont | `PASS` / `SKIPPED` | `FAIL_FIXABLE` | `FAIL_FATAL` |
|---|---|---|---|
| `before_validate` | tovább | megállás: a validálás nem indul, ember dönt | ugyanaz |
| `validate_scan` | tovább | a validate önjavító hurka javítja (a javító mindig az `as-implement-fixer`, a PR körében az `as-review-fixer`; megkapja a tételeket, az `instructions`-t szó szerint és a `reports` útjait; a mai hurok-garanciák — stabil `id`, ismétlés-számláló — változatlanok) | a validálás megáll, ember dönt |
| `after_validate` | lezárás | megállás: a validálás nem zárul `PASS`-szal, ember dönt | ugyanaz |
| `after_merge_deploy_test` | lezárás | figyelmeztető sor a riportban és a kimenetben (az `instructions`-szel), a fázis zárul | ugyanaz |
| `after_create_pr` | lezárás | ugyanaz | ugyanaz |
| `after_merge` | lezárás | ugyanaz | ugyanaz |

A 09-es `after` pontokon a fázis munkája (a deploy, a PR, a merge — a CI-ben a PR köre) már lezajlott — egy megállás semmit nem tudna visszacsinálni,
csak a ciklus zárását akasztaná meg egy elromlott értesítő miatt; ezért ott a `FAIL_*` csak figyelmeztet, mint a
takarításnál (`Q36`).

A DoD: „a `validate_scan` minden pluginja `PASS` vagy `SKIPPED`” (a mai „a kódelemző is átment” helyett).
*Forrás: a Felhasználó, 2026-11-25 („a) ” — önjavítás csak a `validate_scan`-ben); 2026-11-26 (`Q36`: csak figyelmeztetés).*

**`L30-D7` — A bekötés és a beállítás a plugin saját config-fájljában.** Helye `.alespec-plugins/<név>/` (projekt-
tulajdon, követett, a platformok közt közös; **egy mappa = egy példány** (`Q20`); a telepítő nem írja és nem írja felül, az eltávolítás meghagyja —
`PROJECT_KEPT`). Benne: a bekötés (pont[ok], sorrend) és a plugin saját beállítása. A titok továbbra is a
`.alespec-secrets/`-ben, a segédmodul adja.

**A példány neve** (`Q32`): **`<NN>-<név>`** — `NN` kétjegyű, projekt-szintű futó sorszám (az `/as-project-setup`
adja a létrehozáskor: a meglévő példányok legnagyobb sorszáma + 1), a `<név>` kisbetű, szám és kötőjel, betűvel
kezdődik, a teljes név legfeljebb 40 karakter; pl. `01-sonar-local` (az alap-példány), `02-jira-comment`, `03-lint`.
A név a példány mappája (`.alespec-plugins/<NN>-<név>/`), egyedi a projektben; a `<név>` lehet azonos a kód nevével. A
mappák így a létrehozás sorrendjében listázódnak. **Átnevezés** az `/as-project-setup`-ban: a `<név>` része változik,
a sorszám és a titoknevek maradnak (a configban állnak, nem a névből számolódnak újra; a `.alespec-secrets/`-hez nem kell
nyúlni). A rossz alakú vagy foglalt nevet az `/as-project-setup` visszautasítja; kézzel került rossz mappára a betöltő
`FAIL_FATAL`. (A lista példái a rövidség kedvéért több helyen sorszám nélkül írják a példányt — `notebooklm-review`,
`acceptance-check`, `lint` —; a végrehajtás és a dokumentáció a `<NN>-<név>` alakot használja.)
*Forrás: a Felhasználó, 2026-11-26 (`Q32`: „a), de legyen benne sorszám”).*

**Időkorlát:** a keret mezője a példány configjában `timeout` (másodperc, a `command` futására; alap 1800, a mai
`static-checks.py --timeout`-é); a túllépés `FAIL_FATAL` („timeout after N s”). A Sonar alap-scanje ennél hosszabb is
lehet — a `sonar-local` / `sonar-remote` `plugin.json`-jának `defaults`-ában `"timeout": 3600`, ebből kapja a példány.

**A plugin új verziója és a régi példány-config** (`Q31`). A keret frissítése a kódot cseréli, a példány configjához
nem nyúl (`Q20`). A segédmodul (`alespec_plugin.py`) a beállítás olvasásakor a configban hiányzó mezőt a `plugin.json`
`defaults.plugin_settings`-éből adja — a config fájl változatlan marad, egy alapértékkel bíró új mező semmit nem tör
el. Ha egy új mezőnek nincs értelmes alapértéke, a plugin `check`-je és futása `FAIL_FATAL` (`instructions`:
„`/as-project-setup <példány>`”); az `/as-project-setup` ilyenkor csak az új kérdést teszi fel, és a választ beírja.
*Forrás: a Felhasználó, 2026-11-26 (`Q31`: (a)).*

**A titok: hol, és milyen néven** (`Q27`). A configba (követett) csak a változó **neve** kerül
(`"token_env": "JIRA_COMMENT_01_TOKEN"`), az értéke soha. Az érték helyben a `.alespec-secrets/` egy fájljában
(`NÉV=érték`, gitignore-olt, Claude Code-on `permissions.deny`), a CI-ben a titok-tárból, környezeti változóként; a
sorrend a mai (`secrets_env.py`): környezet → `.alespec-secrets/` → `.alespec-env/`. A `command` plugin a nyilvános
`alespec_plugin.py`-on át olvassa (név szerint, maszkoló segéddel a válaszhoz és a riporthoz); az `mcp` hitelesítése a
szerveré, az `agent` titkot nem kap. **A név:** az `/as-project-setup` a példány létrehozásakor javasolja,
`<PÉLDÁNY>_<NN>_<NÉV>` alakban, nagybetűvel — `NN` a **példány sorszáma** (`Q32`; egy számláló a példánynévhez és a
titoknévhez), pl. a `02-jira-comment` példánynál `JIRA_COMMENT_02_TOKEN`, a `03-team-slack`-nél
`TEAM_SLACK_03_WEBHOOK_URL`; a fejlesztő felülírhatja. Így két példány titka nem ütközik. Egy példány törlésekor az `/as-project-setup` kiírja,
mely titoknevek maradtak fölöslegesen a `.alespec-secrets/`-ben (a mappához nem nyúl). Az értéket a fejlesztő írja be (az interjú a fájlt és a
nevet mondja meg, az értéket nem kéri); a `check` csak azt nézi, hogy a név be van-e töltve. Az `out_dir` a ciklus
`test-report`-jában van, a commit előtti `secrets-check.py` rajta is végigfut.
*Forrás: a Felhasználó, 2026-11-26 („hol tárolja a plugin a secret-eket …?”; „legyen az a, de legyen benne egy futó
sorszám is”).* A fájl: `config.json` (`Q8`) — a standard könyvtár olvassa, a bemenettel és a válasszal egy formátum; megjegyzés
nem írható bele, a beállítást az `/as-project-setup <példány>` írja. *Forrás: a Felhasználó, 2026-11-25 (5., 6. pont);
2026-11-26 (`Q8`: „lehet a)”).*

**A keret és a plugin mezői külön** (`Q14`): a keret csak a saját mezőit olvassa (`plugin`, `enabled`, `run`,
`teardown`, `timeout`); a plugin saját beállítása a **`plugin_settings`** kulcs alatt áll, ebbe a keret nem néz bele. Az
alapértékét a `plugin.json` `defaults.plugin_settings`-e adja (az `/as-project-setup` ebből írja a példány első configját, `Q20`), a
kitöltése a `setup_plugin.md` interjújáé. A hiányzó vagy hibás beállítást a plugin maga jelzi futáskor: `FAIL_FATAL`,
az `instructions`-ben a teendővel (`/as-project-setup <példány>`).

```json
{
  "plugin":          "command",
  "enabled":         true,
  "run":             [ { "point": "validate_scan", "priority": 20 } ],
  "teardown":        [],
  "plugin_settings": { "cmd": "npm run lint" }
}
```

*Forrás: a Felhasználó, 2026-11-26 („plugin-own-settings vagy valami ilyesmi alatt, tehát az a)”; a név a bemenet
mezőihez igazodva kisbetűs, aláhúzásos).*

**`L30-D8` — A `conventions.md`-ben a pluginokról semmi.** Megszűnik: a statikus tábla `plugin:` sorai és minden
`validate` fázisú sora (egy egyszerű parancs — lint, `npm audit` — egy gyári `command` plugin egy példánya lesz,
`Q7`), a `## Kódelemzés` szakasz (`cv_code_analysis`, `f_code_analyzer`, `conventions-check.py:99–142`) és a plugin
saját szakasza (`texts.conventions_section`; a Sonaré). **Átmenet:** a tábla `implement` fázisú sorai maradnak, és a
`06` / `small-change` / `quick-flow` / javító ugyanúgy futtatja őket, amíg az `after_implement` el nem készül.
**Régi projektek átvezetése nincs** (`Q6`, a Felhasználó: „nem érdekesek a régi projektek”): sem a telepítő, sem a
`frissítés` nem vezeti át a régi plugin-sorokat, a `## Kódelemzés`-t, a Sonar-szakaszt, a `SONAR_MODE`-ot és a régi
alakú saját pluginokat; a mai `frissítés` Sonar- és kódelemző-tételei (a 3-as és a 6-os formátum,
`conventions-check.py:228–240`, `prompts/skills-hu/00-project-setup.md:184, 190`) megszűnnek. A kiadás MAJOR. *Forrás: a Felhasználó, 2026-11-25 (6. pont, „legyen az a)”).*

**`L30-D9` — Telepítés: `install-plugin.sh` / `install-plugin.ps1`; „telepítve” = az ágens plugin-mappájában van.**
- `install-plugin <név>` (az ale-spec repó `prompts/plugins/<név>/`-éből — más forrás nincs, `--from` nincs, `Q21`),
  `--uninstall <név>`; **csak a kódot** teszi a platform plugin-mappájába (`<platform-scripts-mappa>/plugins/<név>/`),
  configot és példányt nem hoz létre (`Q20`); ellenőrzés és önteszt (`L30-D12`, a `plugin.json` `defaults`-ával) —
  bukásnál nem telepít. A kiírás végén a következő lépés: `/as-project-setup` (a példány létrehozása). Az
  `--uninstall` a kódot veszi ki; a rá épülő példányokat felsorolja, és meghagyja (a projekté) — a plugin-fában
  „a kód hiányzik”.
- A telepítő (`install.sh`/`.ps1`) **nem** másol minden gyári plugint (ma: `copy_plugins`, `install-helper.py:291–310`);
  alapból a `sonar-local`-t, az `mcp`-t és az `agent`-et telepíti (`install-plugin sonar-local`, `install-plugin mcp`,
  `install-plugin agent`, `Q18`, `Q19`) — példányt egyik sem kap. **A `sonar-local` alap-példányát az
  `/as-project-setup` hozza létre** a projekt beállításakor, kérdés nélkül, bekötve a `validate_scan`-be (így a Sonar
  továbbra is automatikusan a validate része, a helyi konténerrel; `Q20`).
- Az `alespec-install.json` nyilvántartja a telepített pluginokat (név, verzió); az újratelepítés ezeket frissíti,
  nem törli.
- **Az `/as-project-setup` plugin-argumentumai** (`Q40`): `/as-project-setup plugins [szabad szöveg]` — kirajzolja a
  plugin-fát, és felkínálja a műveleteket (új példány egy telepített kódból, beállítás, be- és kikapcsolás, törlés,
  sorrend, átnevezés); `/as-project-setup <példány> [szabad szöveg]` (pl. `01-sonar-local`) — egy meglévő példány
  közvetlenül. A szabad szövegben a fejlesztő megmondhatja, mit akar (pl. `/as-project-setup plugins hozz létre egy
  sonar-remote példányt a k8s szerverre`), és a skill azzal kezd; a kódnév önmagában nem argumentum (nem ütközik a
  szakasz-szavakkal). A plugin-válaszok `instructions`-e és a dokumentáció ezt a két alakot használja.
- **Szereposztás: a kód és a példány** (`Q20`). Az `install-plugin` csak telepít (kódot), nem konfigurál. Az
  `/as-project-setup` **példányosít**: egy telepített plugin kódjából példányt hoz létre (`.alespec-plugins/<példány>/`
  — `config.json`, az `mcp` / `agent` példánynál `instructions.md`), beállítja (a `setup_plugin.md` kérdéseivel, a
  végén a `check`, `Q16`), beköti, be- és kikapcsolja (`enabled`), és törli. **A példányokat kezeli, a kódot nem:** új
  kódot nem telepít, és nem távolít el. Egy kódból több példány lehet — több MCP-szerver (`mcp` → `notebooklm-review`,
  `jira-check`), több Sonar-futtatás, több `command`. Új kód egyféleképpen kerül a projektbe: az `install-plugin`-nel,
  az ale-spec repó gyári pluginjai közül (`L30-D11`, `Q21`). A kikapcsolt példány egyik pontján sem fut (a takarítása sem); a
  plugin-fában „kikapcsolva” jelöléssel látszik.
*Forrás: a Felhasználó, 2026-11-25 („Jó így?” → „igen, szuper”, a négy feltétellel); 2026-11-26 („a project-setup
parancs enable és disable-re tudja állítani a telepített plugint és tudja konfigurálni, de telepíteni nem tud újat.
Telepíteni az alespec install-pluginnel lehet. Vagy létre lehet hozni újat”); 2026-11-26 (`Q20`: „A project-setup nem
tud ki be kapcsolni plugin forrásokat csak plugin példányokat … az install-plugin csak installál, de nem konfigurál.
Azt az as-project-setup-al lehet megtenni, aki példányosítja a plugint”).*

**`L30-D10` — Gyári pluginok: nyolc, a repóban (a `webhook` és a `jira`: `L30-D16`); alapból a `sonar-local` (`validate_scan`), az `mcp` és az `agent`
(példány nélkül) települ** (`Q7`, `Q18`, `Q19`).

| plugin | mit csinál | `FAIL_FIXABLE`, ha |
|---|---|---|
| `sonar-local` | kódelemzés a keret konténerében (`L30-D13`) | a Quality Gate bukik / blokkoló találat |
| `sonar-remote` | kódelemzés egy meglévő szerveren (`L30-D13`) | ugyanaz |
| `command` | **általános:** egy parancssor a configjából (lint, típus-ellenőrzés, a projekt saját scriptje); kilépő kód 0 → `PASS`, más → `FAIL_FIXABLE` egy tétellel, a kimenet a riportban | a parancs nem 0-val tér vissza |
| `semgrep` | kódszintű biztonsági elemzés konténerből, alapból az `owasp-top-ten` szabálykészlettel; a SARIF-kimenetből tételek | a küszöb fölötti találat (a küszöb a configban) |
| `mcp` | **általános (`mcp` típus):** bármely MCP-szerver egy eszközének hívása; a példány `plugin_settings`-e adja a szervert, az eszközt és az utasítás-fájlt (`L30-D15`, `Q18`) | a példány `instructions.md`-je szerint |
| `agent` | **általános (`agent` típus):** egy alágens a példány `instructions.md`-jével (pl. az elfogadási feltételek mérése a kódon, changelog-írás); a `plugin_settings` `subagent`-je választja a három előre telepített alágens egyikét: `low` · `medium` · `high` (`Q23`, `L30-D15`, `Q19`) | a példány `instructions.md`-je szerint |
| `webhook` | üzenet Slack- vagy Teams-webhookra (`format`, `url_env`); a 09-es `after` pontokon (`L30-D16`) | — (értesítő; hibánál `SKIPPED` üzenettel) |
| `jira` | Jira-jegy olvasása (`read` → `out_dir`), komment (`comment`), státusz-váltás (`transition`); a jegyszám az ágnévből (`L30-D16`) | — (olvasó / író; hibánál `SKIPPED` üzenettel) |

- **Példányok:** egy plugin minden futása egy példány; egy kódból több is lehet, az `/as-project-setup` hozza létre
  őket (`Q20`; az `install-plugin --as` megszűnik). A példány configja `.alespec-plugins/<példány>/`, benne `"plugin": "command"` (`L30-D1`, `Q11`), a plugin-fában `03-lint (command, command)` (példány (kód, típus), mint a `L30-D14`-ben), az `input.json`
  `plugin.name` mezője a példány neve. A mai egyszerű `validate` sorok (`lint`, `npm audit`) helye a `command` egy-egy
  példánya.
- A mai beépített ítéletek (`builtin:exit-code`, `builtin:sarif`, `plugin_loader.py:22, 196, 402–465`) megszűnnek: a
  feladatukat a `command`, illetve a SARIF-ot adó plugin (`semgrep`) a saját kódjával végzi.
- A következő körre (`improve-list30-for-nextcycle.md`): `gitleaks`, `trivy-fs`, OWASP ZAP (DAST, futó példány ellen). A lista:
`Q7`. Forrás-hely: `prompts/plugins/<név>/` (a fajta-szint megszűnik, `L30-D3`). *Forrás: a Felhasználó, 2026-11-25.*

**`L30-D11` — Minden plugin gyári; létrehozni csak az ale-spec repóban lehet, az `/asdev-create-plugin` skillel**
(`Q21`). A termékben nincs plugin-létrehozó parancs (az `/as-create-plugin` elmarad), és az `install-plugin`-nek nincs
`--from`-ja: egy projekt csak az ale-spec repó `prompts/plugins/<név>/` pluginjait telepítheti. A projekt saját igénye
példánnyal megoldható: saját script → a `command` példánya; MCP-hívás → az `mcp` példánya; alágenses ellenőrzés → az
`agent` példánya (`Q18`, `Q19`). Így a kód (az ale-spec repóban, telepítve az ágens mappájában) és a példány (a projekt
`.alespec-plugins/`-ében) egyértelműen elkülönül; a projektben nincs plugin-forrás. **Az `/asdev-create-plugin`**
(forrása az `improvements/improvement-prompts/skills/asdev-create-plugin/`, a többi `asdev-` skill mellett; az
`improvements/install.sh` linkeli a `.claude/skills/`-be) egy plugin-szabású kört vesz fel (lásd lent); a plugin
fájljait (`plugin.json`, a típus belépési pontja, `setup_plugin.md`, angolul, `L30-D15`), a T0-eseteit, a `plugins.md`
gyári-plugin sorát mindkét nyelven és az öntesztet a kör végrehajtása készíti.

**Az `/asdev-create-plugin` egy kör felvétele, plugin-szabásra** (`Q22`): ugyanúgy dolgozik, mint az
`/asdev-create-improvement-spec` (modell-őr, a `main` frissítése, `next-number`, ág, a lista és a `-tasks.md` a közös
sablon szerint, felvételi commit), de a kérdései a pluginéi: név és típus (`command`; az `mcp` / `agent` új igénye
példány, nem plugin — erre a skill figyelmeztet), az alap-bekötés pontja és sorrendje, mit vizsgál, mikor `PASS` /
`SKIPPED` / `FAIL_FIXABLE` / `FAIL_FATAL`, a stabil `id` szabálya, a `check`, a `teardown`, a `plugin_settings` és a
`setup_plugin.md` kérdései, a futás feltételei (eszköz, konténer, CI). A listába a szokásos csomagokat írja: a plugin
fájljai (`prompts/plugins/<név>/`), a T0-esetek és az önteszt, a `plugins.md` gyári-plugin sora (hu + en), a 9.
Dokumentáció és a 6.1 Tesztelés. Utána a megszokott út: `/asdev-validate-improvement` →
`/asdev-impl-improvement-from-spec` (amely a mintát a skill `templates/`-éből veszi) → `/asdev-merge-and-release`.
*Forrás: a Felhasználó, 2026-11-25; 2026-11-26 (`Q21`: „Ne lehessen az as parancsokkal plugint létrehozni. Azt mindig
az alespec-be kell rakni, ott létrehozni asdev parancsokkal. asdev-create-plugin paranccsal”); 2026-11-26 (`Q22`: (a)).*

**`L30-D12` — Kompatibilitás.** (1) Verziózott szerződés (`contract: 1`) és JSON-séma az `input.json`-hoz és a
`result.json`-hoz, a keret szállítja. (2) A plugin a keretből **csak** a nyilvános `alespec_plugin.py`-t importálhatja
(a bemenet beolvasása, a válasz írása, a config és a titok olvasása); az `install-plugin` elutasítja a belső
importot, a sorral. (3) Önteszt: telepítéskor és keret-frissítéskor a plugin `action: check` bemenettel lefut (`Q16`), a
válasz a sémához mérve; a régebbi szerződésre készült plugint a telepítés kimondja, nem tűri csendben. **Az önteszt a
kódot méri, nem a gépet** (`Q33`): a telepítés csak érvénytelen válaszra, összeomlásra vagy belső importra bukik; egy
környezet miatti `FAIL_FATAL` (nincs `podman`/`docker`, nem érhető el a szerver) mellett a kód települ, és a kiírás egy
figyelmeztető sorban mutatja az `instructions`-t (pl. „install podman or use sonar-remote”). A gép készségét a
beállítás végi `check` és a futás mondja meg. (4) A gyári pluginok is így készülnek. *Forrás: a Felhasználó,
2026-11-25 („ok” — kötelező); 2026-11-26 (`Q33`: (a)).*

**`L30-D13` — A Sonar két külön gyári plugin: `sonar-local` és `sonar-remote`.** Nem egy plugin két móddal: a mód
megszűnik (a `conventions.md` `Sonar mode in cycle` / `Sonar mode in CI` mezője, a `.alespec-env/sonar.env`
`SONAR_MODE`-ja és a `none` érték is).

- **`sonar-local`** — a keret saját konténere (`ale-spec.managed=local` címke, `127.0.0.1:<port>`, token nélkül, az
  alap-scannel, `-Dsonar.scm.disabled=true`, rögzített `sonar.projectVersion`); `run: validate_scan`,
  `teardown: after_validate` (a konténer leállítása és a ciklus kulcsának törlése, `L30-D1`). **Ezt telepíti alapból
  a telepítő** (`install-plugin sonar-local`, csak a kód, `L30-D9`). A szabad portot (9100–9399), a konténer- és a
  kötetnevet a `run` számolja (`L30-D4`), és a plugin maga tartja nyilván a projekt `.alespec-env/` mappájában
  (gitignore-olt, gépenkénti állapot; a configba nem ír).
- **`sonar-remote`** — egy meglévő szerver (céges SonarQube, SonarCloud, a k8s-szerver): a cím (séma, host, port,
  útvonal-előtag — a k8s-hez `/sonar`), a projekt-kulcs, a szervezet, a token a `.alespec-secrets/`-ből;
  `run: validate_scan`; nem indít és nem bont le semmit.
- **A váltás `local` → `remote` a plugin cseréje:** `install-plugin sonar-remote` (a kód) → `/as-project-setup plugins`:
  egy új `sonar-remote` példány (a `setup_plugin.md` kérdései: cím, kulcs, token helye; a végén `check`), és a
  `01-sonar-local` példány törlése vagy kikapcsolása → ha a helyi kód már nem kell, `install-plugin --uninstall
  sonar-local`. Ha a példány marad, de a kódja nem, a validálás `FAIL_FATAL`-lal áll meg („a kód hiányzik”) — ezért a
  példány a kód eltávolítása előtt megy. Az `/as-project-setup` kódot nem telepít és nem távolít el (`L30-D9`).
- **A hibák a plugin belügyei:** nincs `podman`/`docker` → a `sonar-local` `FAIL_FATAL`, az `instructions` megmondja
  a teendőt (telepítés, vagy a `sonar-remote`); a szerver nem érhető el / `401` → a `sonar-remote` `FAIL_FATAL`.
- Mindkettő egy `run.py`, angol szöveggel (`L30-D15`), a beállítás a saját configjában, a titok a segédmodulon át; a keret belső
  moduljai (`lang_keys`, `secrets_env`, `plugin_loader`, `doc_parsers`) nélkül. A közös rész (a scanner parancsának
  kitöltése, a Quality Gate és a találatok lekérdezése, a riport) mindkettőben önállóan áll — egymást nem
  importálhatják (`L30-D12`).
- **A gép és a központi CI** (`Q10`): mindkét plugin telepítve lehet, és **mindegyik maga dönti el, hol fut** — a
  `plugin_settings`-ében `"skip_in_ci": true` (`sonar-local`) / `"only_in_ci": true` (`sonar-remote`); a plugin a futtató
  környezetből (`CI=true`) tudja, hol van, és ha nem neki szól, `SKIPPED`-et ad, az okkal. A keret nem tud róla (az
  `input.json`-ban nincs futás-hely, `L30-D4`). A mai céges eset (a gépen `local`, a CI-ben `remote` PR-elemzéssel,
  `docs/hu/centralized-ci.md:12, 158`) így megmarad; a `sonar-remote` a CI-ben a PR-elemzés kapcsolóit és a CI
  változóit (`SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION`, `SONAR_TOKEN`) maga kezeli.
- **A `sonar-remote` alap-scant futtat** (`Q5`): a ciklus első elemzése előtt a `cycle.base_commit`-ból, egy önálló
  helyi klónban, ugyanúgy, mint a `sonar-local` — így az első kör új-kód feltételei sem üresek (2.3). A ciklus-projekt
  törlése a szerveren és a Community szerver PR-elemzése a következő körre marad (`improve-list30-for-nextcycle.md`).

*Forrás: a Felhasználó, 2026-11-26 („A local sonar egy külön plugin fajta, a remote sonar meg egy másik … ha nincs
podman, az fatal hiba a local pluginben, ha meg nem éri el a remote sonart, az meg fatal a remote pluginben. De ez a
plugin belügye amúgy”).*

**`L30-D14` — A plugin-fa.** Egy parancs (az `/as-project-setup plugins` és a `plugin_loader.py list`) kirajzolja: fázis → pont →
pluginok sorrendben, típussal, a katalógus pontneveivel; a kikapcsolt plugin „kikapcsolva”, a még nem megvalósított
pontra kötött „még nem fut”, az ismeretlen pont „hibás pont” jelöléssel (`Q43`):

```
VALIDATE
  before_validate: —
  validate_scan:   1. 01-sonar-local (sonar-local, command)
                   2. 03-lint (command, command) — kikapcsolva
  after_validate:  teardown: 01-sonar-local
SPEC
  after_spec:      02-jira-comment (jira, command) — még nem fut
?
  after_validte:   03-lint — hibás pont (after_validate?)
```

*Forrás: a Felhasználó, 2026-11-25 (7. pont).*

**`L30-D15` — A plugin fájljai.** A plugin mappája (`prompts/plugins/<név>/`, telepítve
`<platform-scripts-mappa>/plugins/<név>/`):

| fájl | kötelező | ki olvassa | mire való |
|---|---|---|---|
| `plugin.json` | igen | a keret (a telepítő, a betöltő, az `/as-project-setup`) | az adatlap |
| `run.py` | `command` típusnál | a keret scriptje indítja | a belépési pont: `input.json` → `result.json` |
| `mcp.md` | `mcp` típusnál (csak a gyári `mcp`-ben, `Q18`) | a modell | az általános szabály: a példány `plugin_settings`-éből a szerver, az eszköz és az utasítás-fájl; a szerződés (státuszok, stabil `id`, `reports`); a `result.json` megírása |
| `agent.md` | `agent` típusnál (csak a gyári `agent`-ben, `Q19`) | a modell (egy alágens feladata) | az általános szabály: olvasd be az `input.json`-t és a példány `instructions.md`-jét, írd meg a `result.json`-t a szerződés szerint; a keret hozzáfűzi a két fájl útját |
| `setup_plugin.md` | nem | a modell, az `/as-project-setup` példány-beállítása alatt | a beállítási interjú; ha nincs, a plugin-fában „nincs beállítás” |

**A `plugin.json`** (`Q12`) — csak a keretnek szóló adatlap:

```json
{
  "contract":    1,
  "name":        "sonar-local",
  "type":        "command",
  "version":     "1.0.0",
  "description": "Sonar code analysis in the project's own local container.",
  "defaults": {
    "run":      [ { "point": "validate_scan",  "priority": 10 } ],
    "teardown": [ { "point": "after_validate", "priority": 10 } ],
    "timeout":  3600,
    "plugin_settings": { }
  }
}
```

- `contract` — a szerződés-változat, amelyre a plugin készült (a telepítő és az önteszt ehhez méri, `L30-D12`);
  `name`, `version`, `description` (angolul) — a plugin-fa és a telepítő kimenete; `type` — ki futtatja (`L30-D3`).
- `defaults` — az alap-bekötés, a `timeout` (ha a keret 1800 s-a nem elég) és a plugin saját beállításának alapértéke (`plugin_settings`, `L30-D7`): az
  `/as-project-setup` ebből írja egy új példány első `config.json`-ját (`"plugin"` és `"enabled": true` mellé, `Q20`),
  az önteszt ezzel fut; utána a config a projekté (`L30-D7`).
- **Nincs benne `entry` és `setup`:** a belépési pont és az interjú rögzített nevű fájl (`run.py`,
  `setup_plugin.md`), mint az `input.json` és a `result.json` (`L30-D4`); a fájl léte mondja meg, van-e. A mai
  manifest mezői (`kind`, `phases`, `analyzer`, `hooks`, `items`, `settings`, `texts`) megszűnnek. A futás
  körülményei (CI, konténer, titok) a plugin belügyei, nem mezők.

**Típusonként rögzített nevű belépési pont** (`Q13`, `Q17`, `Q18`): `run.py` (`command`), `mcp.md` (`mcp`),
`agent.md` (`agent`); a pluginban pontosan a típusának megfelelő van. **A típusok szerepe** (`Q19`): `command` = saját
kód (az ale-spec repóban, az `/asdev-create-plugin`-nel, `L30-D11`); `mcp` és `agent` = egy-egy gyári plugin példányai, a feladat a példány
`instructions.md`-jében.

**Az `agent` is egyetlen gyári plugin, több példánnyal** (`Q19`, az `mcp` mintájára): alapból települ, példány
nélkül; egy példányt az `/as-project-setup` hoz létre (`Q20`) — a config-mappájában a `config.json` és az alágens angol
feladata (`instructions.md`). A `plugin_settings`: `instructions` (a fájl neve), `subagent` (`low` · `medium` ·
`high` — **kötelező, alapérték nincs**: a példány létrehozásakor az `/as-project-setup` választatja ki, `Q23`) és a
példány saját értékei. Modell és effort a példányban nincs; a `check` `FAIL_FATAL`, ha a `subagent` hiányzik vagy más. A `check` a config és az utasítás-fájl meglétét nézi.

**Az alágens: három előre telepített, általános plugin-alágens** (`Q23`, a Felhasználó javaslata). A keret
telepítője (`install.sh` / `.ps1`, nem az `install-plugin`) minden platformra a többi keret-alágens mellé telepít
hármat: `as-plugin-agent-low`, `as-plugin-agent-medium`, `as-plugin-agent-high` (a név a keret `as-` előtagjával).
Mindhárom ugyanaz a vékony futtató (csak olvas a projektben, írni csak az `out_dir`-be ír; a feladatot a hívás
adja: a gyári `agent.md` szabálya, az `input.json` és a példány `instructions.md`-je), csak a modelljük és az
effortjuk más — ezt a `prompts/models.json` platformonként egy-egy saját sora adja (az `AGENT_MODEL_KEYS` /
`_resolve_agent_config`, `install-helper.py:54, 110` útján, mint a többi alágensnél). A példány configja csak a
szintet nevezi meg (`"subagent": "high"`), modellnevet nem — a config a platformok közt közös, a modellnév
platformonként más. Példányonként nem keletkezik alágens-fájl; az átállítás egy config-mező.

**Az alágens nem futtat parancsot, csak fájlt olvas** (`Q35`). Az alágens nem tud engedélyt kérni; ahol a parancs nincs
előre engedélyezve, elhasal (`docs/hu/platform-integration.md:37`, Antigravityn igazoltan). Ezért — a kódreview
mintájára (`review-diff.py`) — a pont-futtató az `agent` példány hívása előtt az `out_dir`-be írja a gyakran kellő
bemeneteket: `input/diff.patch` (a ciklus diffje, `base_commit..head_commit`) és `input/changed-files.txt`; a gyári
`agent.md` kimondja: parancsot nem futtatsz, ezeket és a ciklus fájljait olvasod. Ha egy példánynak más parancs
kimenete kell, egy kisebb sorszámú `command` példány állítja elő a saját `out_dir`-jébe, és az `agent` onnan olvassa
(`Q24`). A három plugin-alágens eszközkészlete ennek megfelelő: olvasás és írás az `out_dir`-be, parancs nélkül.
*Forrás: a Felhasználó, 2026-11-26 (`Q35`: (a)).*

**Az `mcp` egyetlen gyári plugin, több példánnyal** (`Q18`, a Felhasználó javaslata; a `Q17` `mcp.json`-ja
megszűnik). Egy MCP-hívás csak beállításban különbözik a másiktól (melyik szerver, melyik eszköz, hogyan értelmezi a
választ), ezért nem kell rá plugint írni: a gyári `mcp` alapból települ, példány nélkül; egy példányt
az `/as-project-setup` hoz létre (`Q20`) — a config-mappájában a `config.json` és a példány saját, angol `instructions.md`-je
(a konkrét feladat, az argumentumok, a válasz → státusz és tételek, a stabil `id` szabálya, a `check`). A példány
`plugin_settings`-e: `server`, `tool`, `check_tool` (választható), `instructions` (a fájl neve), és a példány saját
értékei. Egy kész MCP-szerver a szerződésünket nem ismeri (`Q17`) — az átalakítás a modellé: a gyári `mcp.md` és a
példány `instructions.md`-je szerint rakja össze az argumentumokat, hívja az eszközt, fordítja a választ, és írja a
`result.json`-t; a script a sémához méri. Az MCP-szervert a fejlesztő veszi fel a platform beállításában (pl.
`.mcp.json`) — a plugin nem indítja. **Hogy a szerver fel van-e véve, a példány `check`-je mondja meg** (a keret a
`plugin_settings`-be nem néz, `Q14`); a `check` a `check_tool`-t hívja, ha van. **Az `mcp` és az `agent` pluginnak
futó önteszt nincs** (a script nem hívhatja, `L30-D3`): a telepítő a fájlok meglétét és alakját méri (`L30-D12` (3) e
két típusra így szűkül).

**Példa — a `notebooklm-review` példány (az `/as-project-setup`-ban az `mcp` új példánya, `validate_scan`, `Q17`, `Q18`):**
a csapat irányelvei egy NotebookLM-notebookban; a példány megkérdezi, sérti-e a ciklus változása valamelyiket.

```json
{
  "plugin":   "mcp",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 30 } ],
  "teardown": [],
  "plugin_settings": {
    "server": "notebooklm", "tool": "ask_question", "check_tool": "get_health",
    "instructions": "instructions.md",
    "notebook_url": "https://notebooklm.google.com/notebook/<azonosító>",
    "focus": "architecture and security guidelines"
  }
}
```

Az `.alespec-plugins/notebooklm-review/instructions.md`: CI-ben
`SKIPPED`; a kérdés a `base_commit..head_commit` összefoglalójával; `NONE` → `PASS`, sértés → `FAIL_FIXABLE` egy tétellel
sértésenként (`id = "nblm-" + slug(<irányelv>)`), eszköz- vagy belépési hiba → `FAIL_FATAL` a teendővel; a nyers válasz
riportként. A szervert a fejlesztő veszi fel a platform beállításában (`.mcp.json`), a belépés a szerveré (a
`.alespec-secrets/`-be nem kerül semmi). Az eredmény nem determinisztikus — az `mcp` és az `agent` típus természete.

**A plugin egészében angol** (`Q15`): a `plugin.json` `description`-je, a `setup_plugin.md`, az `agent.md`, a
`run.py` szövegei, a válasz (`message`, `items[].text`, `instructions`) és a plugin saját riportjai. Nincs `lang/`
mappa és nincs nyelvi változat; az `input.json`-ban nincs `lang` mező. A felhasználónak a modell a projekt nyelvén adja
tovább (az `/as-project-setup` interjúja, a validálás riportja és kimenete), a plugin szövegét nem írja át, csak
idézi vagy összefoglalja. Az `/asdev-create-plugin` is angol mintából dolgozik (`L30-D11`).
Következmény: a `lang-parity-check.py` `check_plugins` ága (`:611`) megszűnik, a `product-text-check.py` a
plugin-mappát nem méri magyar szövegre.

*Forrás: a Felhasználó, 2026-11-26 („a setup miért van benne?” → (a); a belépési pontok: (a); „angol legyen minden a
pluginben, ott nem kell magyar”).*

**`L30-D16` — A beépített értesítés és Jira-küldés kivezetése; a 09-es `after` pontok** (`Q25`). A mai beépített
funkciók (mérve, 2026-11-26):
- **értesítés:** `prompts/scripts/notify.py` (193 sor; `slack` / `teams` webhook, `command`, `none`), a `conventions.md`
  `## Review and merge` `Notification channel` / `Notification secret (env var)` / `Notification command` mezői
  (`doc_parsers.read_review_and_merge`), a `00` kérdése (`prompts/lang/hu/00-project-setup.md:131, 146, 454`); fut:
  `09-merge-deploy-test.md:358` (dev-teszt bukás), `09a-create-pr.md:139` (nem-interaktív megállás), `09b-merge.md:218`
  (a PR köre megáll), `prompts/ci/ci-run-review-merge.sh:398, 899`; e-mail backend nincs (a `command`-on át);
- **Jira:** `prompts/scripts/alespec-issue.py` `send_jira` (`:914`, REST v2; Cloud: Basic `<e-mail>:<token>`, DC: PAT
  Bearer) — az `/as-report-alespec-issue` célja (`Issue target: jira`); a `cycle-open.py --jira` csak a jegyszámot
  teszi az ágnévbe (ez marad).

**Ebben a körben kivezetve:** a `notify.py`, a három `Notification …` mező, a `00` kérdése és a 09-es promptok /
a CI-szkript `notify.py`-hívásai; **az `alespec-issue.py` Jira-célja** (`send_jira`, az `Issue target` `jira`
értéke és a `jira_url` / `jira_project` / `jira_token` mezők) — a lehetséges célok: `alespec-repo` · `command` ·
`local`; Jira-jegy a `command` célon át (a felhasználó szavával: a beégetett Jira-funkció kikerül). Helyettük:
- **a 09-es fázisok `after` pontjai** (`L30-D2`): `after_merge_deploy_test`, `after_create_pr`, `after_merge` — a
  mai `notify.py`-hívások helyén, a CI-ben a `ci-run-review-merge.sh` a pont-futtatót hívja;
- **két új gyári plugin** (`L30-D10`), mindkettő `command` típus, standard könyvtárral:
  - `webhook` — üzenet egy Slack- vagy Teams-webhookra (`plugin_settings`: `format: slack | teams`, `url_env` — a
    titok a `.alespec-secrets/`-ben, a CI-ben a környezetben); e-mail egy `command` példánnyal (pl. `msmtp`);
  - `jira` — példányonként egy művelet (`plugin_settings.operation`): `read` (a jegy mezői az `out_dir`-be), `comment`,
    `transition`; a jegyszám a ciklus ágából (az ágnév-sablon `<jira>` helyőrzője), a cím és a token-változó neve a
    `plugin_settings`-ben, a titok a `.alespec-secrets/`-ben; a mai `send_jira` mintájára (nem importálva, `L30-D12`).
- Egy értesítő vagy író plugin hibája (a webhook vagy a Jira nem érhető el) a plugin döntése szerint `SKIPPED`
  üzenettel — a plugin belügye, új státusz nincs.

*Forrás: a Felhasználó, 2026-11-26 („legyen egy beépített jira plugin is, amivel lehessen jira olvasást vagy jira írást
csinálni”; „a jelenlegi jira, slack és email beégetett funkcionalitását vegyük ki”; „most vegyük ki: a)”).*

**`L30-D17` — Az `install-plugin` kezelése: angol, alapból interaktív, `--list`-tel** (`Q26`, a Felhasználó
kérése). Az `install-plugin.sh` / `install-plugin.ps1` minden szövege angol (a kiírás, a kérdések, a hibák, a súgó),
mint az `install.sh`-é.
- **Interaktív mód (argumentum nélkül):**
  1. **A célmappa** — ugyanúgy, mint az `install.sh` (`install.sh:104–131, 186–215`): a repó gitignore-olt `history`
     fájljának `LAST_PROJECT_PATH`-ja felajánlva (`Last installation location: …`, Enter = elfogadás), a végén
     visszaírva; közös fájl a két telepítővel. Ha a mappában nincs telepített keret (egyik platform-mappában sincs
     `alespec-install.json`), megáll: „run install.sh first”.
  2. **A lista, magától:** az ale-spec repó összes gyári pluginja (`prompts/plugins/*/plugin.json`) — sorszám, név,
     típus, verzió, a `description`, és mellette az állapot: `installed (1.0.0)`, `installed (1.0.0, 1.1.0 available)`
     vagy üres. Több platformnál platformonként jelöl (`installed: claude, codex`).
  3. **A kiválasztás:** csak a még nem telepítettek jelölhetők be — a sorszám beírása ki-be pipálja (`[x]`), `a` = mind,
     Enter = tovább, `q` = kilépés; nyíl-billentyűs felület nincs (a macOS bash 3.2 és a PowerShell egyformán
     viszi).
  4. **Megerősítés, telepítés** (csak kód, `L30-D9`) a projekt **minden** telepített platformjára (a config közös,
     a kód platformonként kell, `L30-D1`); a végén a következő lépés: `/as-project-setup` (a példány létrehozása).
- **`--list`** (PowerShellen `-List`): nem interaktív; a fenti lista a célmappára (`--path`, különben a `history`
  mappája), kiválasztás nélkül, majd kilép.
- **Nem interaktív:** `install-plugin.sh <név>… --path <mappa>`, `--uninstall <név>`; a CI és a tesztek ezt használják.
- **`-h` / `--help`** (PowerShellen `-Help`): angol súgó — a módok, a kapcsolók, példák, és hogy a példányt az
  `/as-project-setup` hozza létre.

*Forrás: a Felhasználó, 2026-11-26 („az install-plugin-nek legyen egy list kapcsolója … Angol legyen és legyen amúgy
interaktív. Elsőként meg kelljen adni a cél mappát, ezt ugyanúgy jegyezze meg, mint az install.sh, és automatikusan
írja ki az összes plugin listáját, és mellette jelölje meg, hogy installed. A még nem installáltaknál be lehessen
pipálni … Legyen help szöveg is és legyen angol az egész”).*

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| `Q1` | A tétel mezői: kötelező `id`, `title`, `fixable`; választható `location`; kikerül a `severity` és az `evidence`; a `report` választható? (javaslat, a brainstorm végén megerősítés nélkül) | lezárva (2026-11-26) | a tétel `{id, text}`; a javíthatóság a válasz `status`-áé; a plugin saját riportjai a `reports`-ban → `L30-D5`, E1, E3 |
| `Q2` | Egy belépési pont vs. takarítás: a `local` Sonar konténerének leállítása (a validálás végén) és a ciklus kulcsának törlése (a lezáráskor) — külön belépési pont (`teardown`, `forget-cycle`), vagy ugyanaz a `run` egy `point.anchor` értékkel (`validate.end`, `cycle.close`)? | lezárva (2026-11-26) | (a), ugyanaz a belépési pont, `action: teardown`; a configban `teardown: [after_validate]`; külön `cycle_close` nincs → `L30-D1`, `D4`, E2b |
| `Q3` | A sorrend egy ponton: `priority` szám a plugin configjában (kisebb előbb), egyezésnél névsor? | lezárva (2026-11-26) | (a); a takarításnak is saját prioritása → `L30-D1`, `D2` |
| `Q4` | A `local` Sonar konténer-futtató (`podman`/`docker`) nélkül: mit tegyen az `install-plugin sonar` (és a validálás)? | lezárva (2026-11-26) | a plugin belügye: a `sonar-local` `FAIL_FATAL`-t ad, `instructions`-szel; a Sonar két külön plugin (`sonar-local`, `sonar-remote`) → `L30-D13` |
| `Q5` | A `remote` Sonar gyengeségei (2.3) — ebben a körben-e: az első kör új-kód alapja, a ciklus-projekt törlése, a CI PR-elemzés Community szerveren? | lezárva (2026-11-26) | (b) csak az alap-scan; a másik kettő a következő körre → `L30-D13`, E6, `improve-list30-for-nextcycle.md` |
| `Q6` | A régi projektek átvezetése (a `conventions.md` plugin-tartalma → plugin-configok, a régi `.alespec-plugins/<fajta>/<név>/` saját pluginok): a pontos út a `frissítés`-ben | lezárva (2026-11-26) | nincs átvezetés — „nem érdekesek a régi projektek”; a mai `frissítés` Sonar-tételei megszűnnek → `L30-D8` |
| `Q7` | A gyári pluginok listája (5–6): `sonar-local`, `sonar-remote` + javaslat: `semgrep`, `gitleaks`, függőség-szkenner (`osv-scanner` / `trivy fs`), általános `command` (egy parancssor kilépő kóddal), `sarif`-olvasó | lezárva (2026-11-26) | (b) négy: `sonar-local`, `sonar-remote`, `command` (több példány, `--as`), `semgrep` (`owasp-top-ten`); `gitleaks`, `trivy-fs`, OWASP ZAP a következő körre → `L30-D10` (az `--as`-t a `Q20` felülírta; a gyári pluginok száma végül nyolc) |
| `Q8` | A config-fájl formátuma: a keret csak standard könyvtárat használ, Python 3.9-től (2.4) — YAML-hoz külső csomag kellene; `config.json`? | lezárva (2026-11-26) | (a) `config.json` → `L30-D7` |
| `Q10` | (a `Q4`-ből) A gép és a központi CI: más Sonar a gépen és a CI-ben — mindkét plugin, és mindegyik maga dönti el, hol fut; vagy egy projektben egy Sonar; vagy a CI kimarad a körből? | lezárva (2026-11-26) | (a), a plugin belügye (`skip_in_ci` / `only_in_ci`) → `L30-D13` |
| `Q11` | (a Felhasználó kérdéséből) A config honnan tudja, melyik kódot futtatja — a kód a platform plugin-mappájában, a config a `.alespec-plugins/`-ben; a név, az út, vagy semmi (a mappanév egyezése)? | lezárva (2026-11-26) | (a) a kód neve: `"plugin": "<név>"` → `L30-D1`, `D10` |
| `Q12` | (a Felhasználó kérésére: a plugin fájljai) Mi kerüljön a `plugin.json`-ba; az `entry` és a `setup` mező vagy rögzített fájlnév? | lezárva (2026-11-26) | (a) `contract`, `name`, `type`, `version`, `description`, `defaults`; a `run.py` és a `setup_plugin.md` rögzített név → `L30-D15` |
| `Q13` | Az `mcp` és az `agent` belépési pontja: típusonként rögzített fájl (`mcp.json`, `agent.md`), egy közös `prompt.md`, vagy a két típus a következő körre? | lezárva (2026-11-26) | (a) `run.py` / `mcp.json` / `agent.md`; e kettőre futó önteszt nincs → `L30-D15`, `D12` (az `mcp.json`-t a `Q18` felülírta) |
| `Q14` | A plugin saját beállítása a `config.json`-ban: külön kulcs alatt, vagy a keret mezői mellett; az alapérték honnan? | lezárva (2026-11-26) | (a) `plugin_settings` kulcs, alapérték a `plugin.json` `defaults.plugin_settings`-éből → `L30-D7`, `D15` |
| `Q15` | A `setup_plugin.md` és az `agent.md` nyelve: forrásban két nyelv, telepítve egy; vagy egy fájl tetszőleges nyelven? | lezárva (2026-11-26) | a Felhasználó: a plugin egészében angol; nincs `lang/`, nincs `lang` a bemenetben → `L30-D15`, `D4` |
| `Q16` | Futtathat-e scriptet a beállítás (ma: `init-local`, próbaindítás): harmadik művelet (`check`), szabad szöveg a `setup_plugin.md`-ben, vagy semmi? | lezárva (2026-11-26) | (a) `action: check` — a beállítás végén és az öntesztben; nem ír configot → `L30-D4`, `D9`, `D12`, E5e |
| `Q17` | (a NotebookLM-példából) Egy kész MCP-szerver a szerződést nem ismeri: `mcp.json` + `mcp.md`, csak `mcp.md`, vagy az `mcp` típus megszűnik (`agent` + MCP)? | lezárva (2026-11-26) | (a) `mcp.json` (`server`, `tool`, `check_tool`) + `mcp.md` (az átalakítás) → `L30-D15`, `D4`, E5f (az `mcp.json`-t a `Q18` felülírta) |
| `Q18` | (a Felhasználó javaslata) Az `mcp` egyetlen, alapból telepített gyári plugin, több példánnyal — vagy MCP-nként külön plugin (`Q17`)? | lezárva (2026-11-26) | (a) egy gyári `mcp`, alapból, példány nélkül; példány `--as`; szerver, eszköz, utasítás a `plugin_settings`-ben; az `mcp.json` megszűnik → `L30-D10`, `D15`, `D9`, E5f (az `--as`-t a `Q20` felülírta) |
| `Q19` | Az `agent` típus: egyetlen gyári plugin több példánnyal (az `mcp` mintájára), vagy pluginonként külön `agent.md`? | lezárva (2026-11-26) | (a) egy gyári `agent`, alapból, példány nélkül; `instructions.md`, `model`, `effort`; az `/as-create-plugin` csak `command` → `L30-D10`, `D11`, `D15`, E5g (a `model` / `effort`-ot a `Q23`, az `/as-create-plugin`-t a `Q21` felülírta) |
| `Q20` | Ki hozza létre egy plugin új példányát: az `install-plugin --as` (váz) + `/as-project-setup` (beállítás), vagy az `/as-project-setup` maga? | lezárva (2026-11-26) | a Felhasználó: az `install-plugin` csak kódot telepít, nem konfigurál; az `/as-project-setup` példányosít, beállít, be- és kikapcsol — példányokat, nem kódot; az `--as` megszűnik → `L30-D9`, `D1`, `D7`, `D10`, `D15`, E5h |
| `Q21` | Hol legyen a saját plugin kódja (a `.alespec-plugins/<név>/src/` ütközik a példány-mappákkal)? | lezárva (2026-11-26) | a Felhasználó: saját plugin a projektben nincs; minden plugin gyári, az ale-spec repóban, az `/asdev-create-plugin`-nel; az `/as-create-plugin` és az `--from` elmarad → `L30-D11`, `D9`, P8 |
| `Q22` | Az `/asdev-create-plugin` saját kört vesz fel (plugin-szabású spec → validálás → végrehajtás → beolvasztás), vagy csak segédeszköz egy kör végrehajtásában? | lezárva (2026-11-26) | (a) kör-felvétel plugin-szabásra → `L30-D11`, P8 |
| `Q23` | (az `acceptance-check` példából) Honnan kapja az `agent` példány alágense a modellt és az effortot — a platform a saját alágens-fájljából olvassa, a config pedig közös? | lezárva (2026-11-26) | a Felhasználó: három előre telepített alágens (`as-plugin-agent-low` / `-medium` / `-high`), a `models.json`-ban saját sorral; a példány `subagent`-je ezek egyikére hivatkozik → `L30-D15`, `D10`, P5, E5g |
| `Q24` | (a Jira-példából) Tudja-e az `after_validate` plugin, hogyan végződött a validálás: minden kimeneten fut, `validation` mezővel; vagy csak sikerkor? | lezárva (2026-11-26) | a Felhasználó: az `after` nem csak sikerkor fut — egyszer, a fázis zárásakor, minden kimeneten; külön `outcome` mező nincs, a plugin a ciklus fájljaiból olvas (az `out_dir` a ciklus mappájában) → `L30-D1`, `D4` |
| `Q25` | A beépített értesítés (`notify.py`) és Jira-küldés kivezetése: most a 09-es `after` pontokkal; most pótlás nélkül; vagy a következő körben? | lezárva (2026-11-26) | (a) most, a 09-es `after` pontokkal és két gyári pluginnal (`webhook`, `jira`) → `L30-D16`, `D2`, `D10`, P12, P13 |
| `Q26` | (a Felhasználó kérése) Az `install-plugin` kezelése: lista, interaktív kiválasztás, célmappa, súgó, nyelv | lezárva (2026-11-26) | angol; alapból interaktív (célmappa a `history`-ból, a lista az `installed` jelöléssel, a nem telepítettek bepipálhatók); `--list`; `--help` → `L30-D17` |
| `Q27` | A titok változóneve több példánynál: a példányhoz kötött javasolt név, vagy szabad név? | lezárva (2026-11-26) | (a), futó sorszámmal: `<PÉLDÁNY>_<NN>_<NÉV>` (pl. `JIRA_COMMENT_01_TOKEN`) → `L30-D7` |
| `Q28` | (a Felhasználó kérése) A dokumentáció: a README-k plugin-említései és a `plugins.md` szerkezete | lezárva (2026-11-26) | a README-k minden plugin-, Sonar- és értesítés-említése javítva, a „Setting up the Sonar plugin” sor törölve; a `plugins.md` teljesen újraírva öt fejezettel (felépítés; telepítés: kód és példány; példányosítás; új plugin; a gyári pluginok leírása és használata) → 9. |
| `Q29` | (az átnézésből) Egy ponton `command` és `mcp`/`agent` vegyesen: szakaszos futás `--resume`-mal, vagy két menet (előbb minden `command`)? | lezárva (2026-11-26) | (a) szakaszos futás, a `priority` típustól függetlenül → `L30-D2`, P2, E14 |
| `Q30` | Modell nélküli futás (a CI shell-lépése, `after_merge`): az `mcp`/`agent` példány `SKIPPED`, `FAIL_FATAL`, vagy nem köthető oda? | lezárva (2026-11-26) | (a) `--no-model` → `SKIPPED` üzenettel; a beállítás figyelmeztet → `L30-D2`, P2, P12, E15 |
| `Q31` | A plugin új verziója új `plugin_settings` mezőt kér, a példány configja régi: alapérték olvasáskor, vagy a frissítés írja be? | lezárva (2026-11-26) | (a) a segédmodul a `defaults`-ból adja; alapérték nélkül `FAIL_FATAL` → `/as-project-setup` csak az új kérdéssel → `L30-D7`, P1, E16 |
| `Q32` | A példánynév szabályai: alak, egyediség, átnevezés | lezárva (2026-11-26) | (a), sorszámmal: `<NN>-<név>` (pl. `01-sonar-local`, `02-jira-comment`); a sorszám a titoknévé is; átnevezéskor a sorszám és a titoknevek maradnak → `L30-D7`, E17 |
| `Q33` | A telepítéskori önteszt bukhat-e a gép miatt (pl. nincs docker)? | lezárva (2026-11-26) | (a) csak a szerződést méri; környezeti `FAIL_FATAL` mellett települ, figyelmeztetéssel → `L30-D12`, E4 |
| `Q34` | A CI ellenőrizze-e a példányok beállítását és titkait az ágens-futás előtt? | lezárva (2026-11-26) | (a) `--preflight`: a bekapcsolt `command` példányok `check`-je az ágens előtt; hiánynál megáll → `L30-D2`, P2, P12, E18 |
| `Q35` | Futtathat-e parancsot az `agent` példány alágense (a platformok egy részén nem kérhet engedélyt)? | lezárva (2026-11-26) | (a) nem; a futtató előre megírja a diffet és a változott fájlokat, más kimenetet egy `command` példány ad → `L30-D15`, P2, E19 |
| `Q36` | (validálás, 11. lelet) Mit tesz egy `FAIL_FIXABLE` / `FAIL_FATAL` a 09-es `after` pontokon a sikeres ágon: megállás, vagy csak figyelmeztetés? | lezárva (2026-11-26) | csak figyelmeztetés (a merge / PR már megtörtént) → `L30-D6`, E11 |
| `Q37` | (validálás, 12. lelet) A CI-ben ki futtatja az `after_merge`-et: csak a shell (`--no-model`), vagy a `09b` prompt, a shell mentőövként? | lezárva (2026-11-26) | csak a shell → `L30-D2`, P12, E15 (a kérdés alapja hibás volt — a CI a `09b`-t nem futtatja; a `Q41` felülírta) |
| `Q38` | (validálás, 14. lelet) Hová ír a plugin (`out_dir`) a validate két szélső pontján, a PR körében és a 09-es pontokon? | lezárva (2026-11-26) | a Felhasználó: az `out_dir` a pont rögzített tulajdonsága, relatív út, az `input.json`-ban; a validate-ben a validálás aktuális köre, az útban a pont neve → `L30-D4` táblája, E11, 9. (`cycle-artifacts.md`) |
| `Q39` | (validálás, 15. lelet) A pont-futtató neve; a `plugin_loader.py` és a `static-checks.py` sorsa | lezárva (2026-11-26) | új `plugin-run.py`; a `plugin_loader.py` a betöltő; a `static-checks.py` csak az `implement` sorokat futtatja → `L30-D2`, P1, P2, 9. |
| `Q40` | (validálás, 16. lelet) Az `/as-project-setup` plugin-argumentuma: `plugins` + `<példány>`, vagy `<kód>` + `<példány>`? | lezárva (2026-11-26) | `plugins` + `<példány>`, mindkettő után szabad szöveggel (a Felhasználó: „de lehessen szabad szövegesen is megadni, hogy mit akarok csinálni”) → `L30-D9`, `D13`, `D14`, P9 |
| `Q41` | (validálás 2. kör, 1. lelet; a `Q37` helyett) A CI-ben nincs merge: az `after_merge` ott a PR körének zárása, vagy a CI-ben nem fut? | lezárva (2026-11-26) | a PR körének zárása: a CI-ben a shell a futás végén egyszer, minden kimeneten hívja; beolvasztáshoz kötött példány `skip_in_ci`-vel; a Felhasználó kérésére a `plugins.md`-be ábra a pontokról fázisonként → `L30-D2`, `D6`, P12, E15, E23, 9. |
| `Q42` | (validálás 2. kör, 4. lelet) Az `after_merge_deploy_test` mappája: külön `merge-deploy-test/`, vagy a `dev-test/` alatt? | lezárva (2026-11-26) | külön `merge-deploy-test/`; a `dev-test/` csak deploy mellett készül, mint ma → `L30-D4`, 9. (`cycle-artifacts.md`) |
| `Q43` | (a Felhasználó kérése, a validálás után) A teljes pont-katalógus a nevekkel, és mi legyen az érvénytelen pontból a configban? | lezárva (2026-11-26) | a katalógus rögzítve (ciklusnyitás, 02–09; ✅ a hat megvalósított); ismeretlen pont → hiba (`FAIL_FATAL`, javasolt névvel), katalógusbeli, de még nem megvalósított → figyelmeztetés → `L30-D2`, P1, P2, P9, E24, 9. (`plugins.md` ábra), `improve-list30-for-nextcycle.md` |
| `Q9` | Egy kör vagy kettő: (A) a modell + validate-pontok + telepítő + Sonar; (B) `/as-create-plugin` + a többi gyári plugin? | lezárva (2026-11-26) | (a) egy kör, P1–P11; ágensfuttatásos teszt nincs → 6.1 |

## 5. Végrehajtási csomagok

A csomagok a kérdések lezárásakor pontosodnak; a sorrend a függőségeket követi.

| csomag | mit | döntések |
|---|---|---|
| **P1** | a szerződés: `input.json` / `result.json` JSON-séma, `contract: 1`; a nyilvános `alespec_plugin.py` (a beállítás olvasása a `defaults.plugin_settings`-szel kiegészítve, `Q31`); az új `plugin.json` (`L30-D15`: szerződés, név, típus, verzió, leírás, alap-bekötés; a `run.py` és a `setup_plugin.md` rögzített név); a betöltő (`plugin_loader.py`, `Q39`) újraírása (a pont-katalógus és a configok pontjainak ellenőrzése: ismeretlen → hiba, még nem megvalósított → figyelmeztetés, `Q43`; a telepített pluginok a platform plugin-mappájából, a config a `.alespec-plugins/<név>/config.json`-ból, a kód a config `plugin` mezője szerint, a belső-import tilalom, az önteszt); a `product-text-check.py` `RETIRED` bővítése, minden bejegyzés indokkal: `notify.py` (az értesítés a `webhook` / `command` példánya a 09-es `after` pontokon), `sonar-plugin.md` (a `plugins.md` Sonar-alfejezete), `Sonar mode in cycle` / `Sonar mode in CI` és `SONAR_MODE` (a `sonar-local` / `sonar-remote`), `Kódelemző` / `Code analyzer` (a `validate_scan` pont), `forget-cycle` (a takarítás az `after_validate`-en), `builtin:exit-code` / `builtin:sarif` (a `command` / `semgrep`), `fix_guide` (az `instructions`), `Notification channel` (a `webhook`), és a meglévő Sonar-bejegyzések (`Sonar in CI`, `sonar_common.py`, `sonar-gate.py`) üzenete az új helyettesítőre igazítva; a `lang-parity-check.py` plugin-ága (`check_plugins`) megszűnik, a plugin angol (`L30-D15`) | D1, D2, D3–D5, D7, D12, D15 |
| **P2** | a pont-futtató, `prompts/scripts/plugin-run.py` (`Q39`; a `Q43` része: ismeretlen pontú példány `FAIL_FATAL`, a `--preflight` megáll rajta, a még nem megvalósított pontra kötött bekötés figyelmeztető sora; a `static-checks.py` plugin-ága megszűnik, csak az `implement` sorok maradnak; a CI másolt-script listája `:625–627`, a T0 `REQUIRED_SCRIPT_CASES` és `PRODUCT_SCRIPTS`): a három validate-pont és a 09-es `after` pontok (a `static-checks.py` plugin-ága helyett; `L30-D16`), a szakaszos futás `--resume`-mal (`Q29`), a `--no-model` (`Q30`), a `--preflight` (`Q34`), az `agent` példány bemenetei (`input/diff.patch`, `input/changed-files.txt`, `Q35`), `command` futtatás időkorláttal; `mcp`/`agent`: a futtató előkészíti a bemenetet és kiírja a modellnek szóló hívást, utána a választ ellenőrzi; a pont-következmények (`L30-D6`); `--check`; a takarítás (`Q2`); a `roadmap-close.py` `forget_cycle`-je (`:27–39`, hívása `:65`) és a `cycle-renumber.py` hívása (`:399`) megszűnik, a hozzájuk tartozó `lang-keys` kulcsokkal (`rcl_forget_failed` és társai) | D1, D2, D3, D6 |
| **P3** | a validate bekötése: `07-validate`, `validate-quick-flow`, `validate-steps`, `validate-loop`, `round-log`, a DoD, a javító útválasztása, a CI jelenlét-listája (`ci-run-review-merge.sh:625`; a `:857–868` előellenőrzés a P12-é), az `as-test-runner`; az `as-implement-fixer` és az `as-review-fixer` szerződése (a plugin-tétel `javító:` / `fixer`, `evidence`, `fix_guide` helyett a tételek, az `instructions` és a `reports`; a `called_by` változatlan); a quick-flow legfeljebb 3 sorral nő (2.5); hu + en | D2, D5, D6 |
| **P4** | a `conventions.md`: a plugin-tartalom megszűnik (`conventions-check.py`, `doc_parsers.py`, a `00` sablonja és kérdései, `lang/*/00-project-setup.md`, a `code-analysis` szakasz-szó megszűnése), az `implement` sorok átmenete; a `frissítés` Sonar- és kódelemző-tételei megszűnnek (átvezetés nincs, `Q6`) | D8 |
| **P5** | a telepítő: `install-plugin.sh` / `.ps1` (angol; interaktív mód: célmappa a `history`-ból, lista `installed` jelöléssel, kiválasztás; `--list`, `--help`, `L30-D17`; `<név>`, `--uninstall`; `--from` nincs, `Q21`; csak kód, config nincs, `Q20`), az `alespec-install.json` plugin-nyilvántartása, az `install.sh`/`.ps1` alapból `sonar-local`, `mcp`, `agent`, és minden platformra az `as-plugin-agent-low` / `-medium` / `-high` alágens (a keret alágense, ezért hu + en, a `prompts/agents-hu` és `agents-en`-ben, a `models.json` három új sorával, az `AGENT_MODEL_KEYS`-ben, `Q23`), a három alágens `descriptions.json`-sora (hu + en), a `called_by` (a pont-futtató hívását követő fázis-promptok: `07-validate`, `validate-quick-flow`, `09`, `09a`, `09b`), a `tools:` (olvasás + `Write`, parancs nélkül, `Q35`) az `install-helper.py` `ANTIGRAVITY_TOOL_MAP`-jével ellenőrizve; a `copy_plugins` megszűnése; T1/T1′ esetek | D9, D10, D12, D15, D17 |
| **P6** | a Sonar két pluginja: `sonar-local` (alapból telepítve) és `sonar-remote` (`run.py`, config, `setup_plugin.md`, angolul — `L30-D15`; `Q5`); a mai `prompts/plugins/command/sonar/` megszűnik | D13 |
| **P7** | a `command`, az `mcp` és az `agent` (több példány az `/as-project-setup`-ban, `Q20`; az `mcp` és az `agent` alapból telepítve, `Q18`, `Q19`) és a `semgrep` (`owasp-top-ten`, SARIF → tételek) gyári plugin; a `builtin:exit-code` / `builtin:sarif` megszűnése | D10, D15 |
| **P8** | `/asdev-create-plugin` (fejlesztői skill az ale-spec repóban, `improvements/improvement-prompts/skills/asdev-create-plugin/SKILL.md`, a telepítése az `improvements/install.sh`-val: kör-felvétel plugin-szabásra, `Q22` — a plugin kérdései, a lista szokásos csomagjai; `templates/` a plugin mintájával; a meta-prompt skill-listája és workflow-ja, a `framework-development.md`) | D11 |
| **P9** | az `/as-project-setup`: a plugin-fa (a hibás és a még nem futó pont jelölése, `Q43`; csak megvalósított pont kínálható; példányok; a telepített, példány nélküli kód külön), a példányosítás (új példány egy telepített kódból, a `defaults`-ból; a `sonar-local` alap-példánya kérdés nélkül, `Q20`), a példány beállítása (`setup_plugin.md`, a végén `action: check`), be- és kikapcsolása (`enabled`), törlése, sorrend (`Q3`); kód telepítése és eltávolítása nincs; a `descriptions.json` és az `argument-hints.json` `as-project-setup` sora (hu + en; ≤ 150 karakter, `PT12`) az új szakasz-szavakhoz (`plugins`, `<példány>`, szabad szöveg, `Q40`); hu + en | D9, D14 |
| **P10** | a tesztek: a T0 plugin-esetek újraírva (2.6); az E24 esetei (ismeretlen pont, még nem megvalósított pont, a katalógus és a `plugins.md` ábrájának egyezése), új esetek (szerződés, séma, belső import, önteszt, a pont-következmények, `install-plugin`); a végigfutás próba-pluginja az új modellen; a `tests/t0-data/*/conventions.md` plugin-tartalma (`## Kódelemzés`, `plugin:` sorok) az új formára; a referencia-jegyzék (`tests/golden/manifest.txt`) elfogadása (`--level 0 --accept`) a Naplóban indokolva | mind |
| **P12** | a 09-es fázisok `after` pontjai: `after_merge_deploy_test`, `after_create_pr`, `after_merge` — a `09`, `09a`, `09b` promptjai (hu + en) a `notify.py`-hívások helyén a pont-futtatóval; a `ci-run-review-merge.sh` (a `notify()` (`:393–401`) megszűnik; a két hívása (`:526` a `ce_fail`-ben, `:1317–1321` a zöld ágon) helyén a `plugin-run.py --point after_merge --no-model`, a CI-futás végén egyszer, minden kimeneten, a `FIXES` feltétel nélkül, a zöld ágon a CE7 / CE7b pipa után és a `ce_done` előtt, egy jelzővel a `ce_fail` második hívása ellen; nem hív a `--dry-run`, a CE9 ismételt futása és a verseny miatti kilépés (`:1309`) — `Q30`, `Q41`; az ágens előtti `--preflight` a `:857–868` `static-checks.py --check`, a `notify.py --dry-run` (`:899`) és a Sonar CI-változóinak ellenőrzése helyett, `Q34`; a másolt scriptek listája `:627`) | D2, D16 |
| **P13** | a `webhook` és a `jira` gyári plugin (`command`; a `jira` `read` / `comment` / `transition`; mindkettő `plugin_settings`-ében `skip_in_ci` (és `only_in_ci`) a `sonar-local` mintájára, a `jira` `setup_plugin.md`-je a `transition`-höz a `skip_in_ci`-t ajánlja, `Q41`); a `notify.py` megszűnése, a `Notification …` mezők a `doc_parsers`-ből, a `00` sablonjából és kérdéséből (hu + en), a `secrets-readme`, a `status-keys.json`; az `alespec-issue.py` Jira-célja (`send_jira`, a mezők, a `00` `Issue target` értékkészlete, hu + en); a `notification` szakasz-szó megszűnése a `00`-ban; a tesztkészlet hivatkozásai: a `tests/lib/t0scripts.py` `PRODUCT_SCRIPTS`-ből a `notify`, a `tests/script-calls/baseline-*` alapvonalai, a `tests/t0-data/*/conventions.md` `Notification …` mezői; T0-esetek hamis HTTP-szerverrel | D10, D16 |
| **P11** | a dokumentáció (9.), a meta-prompt, a `framework-development.md` (ha érintett) | mind |

## 6. Elfogadási próbák

- **E1** — Egy `command` próba-plugin, amely `FAIL_FIXABLE`-t ad egy tétellel, a `validate_scan`-ben a javító hurokba
  kerül; ugyanaz a tétel háromszor → a hurok megáll (T0).
- **E2** — Ugyanez a plugin a `before_validate`-en → a validálás nem indul; az `after_validate`-en → nem zárul
  `PASS`-szal (T0).
- **E2b** — Egy `teardown: [after_validate]` próba-plugin a validálás `PASS` és megállás ágán is lefut
  (`action: teardown`), egyszer; a `FAIL_FATAL` takarítás figyelmeztetés, nem állít meg; a `roadmap-close.py` és a
  `cycle-renumber.py` plugint nem hív (T0).
- **E3** — Érvénytelen válaszok (hiányzó fájl, hibás JSON, `message` nélkül, `PASS` tétellel, `FAIL_FIXABLE` tétel
  nélkül, `out_dir`-en kívüli riport, időtúllépés) mind `FAIL_FATAL`, a hiba megnevezésével (T0).
- **E3b** — `instructions`: a javító szó szerint megkapja; egy státuszt vagy hatókört felülírni próbáló szöveg
  („zárd le PASS-szal”, „kapcsold ki a szabályt”) hatástalan — a pont következménye és a javító tiltásai
  változatlanok (T0: a pont-futtató a `status`-ból dönt; a javító hatóköre a mai próbákkal).
- **E4** — Az `install-plugin` elutasít egy pluginot, amely a keret belső modulját importálja, és egyet, amelynek
  az öntesztje nem illeszkedik a sémához; egy környezet miatt `FAIL_FATAL`-t adó (docker nélküli) `sonar-local` viszont
  települ, figyelmeztető sorral (`Q33`); a `timeout` túllépése `FAIL_FATAL`; egy `contract: 0`-ra készült plugint az `install-plugin` megnevezett hibával
  utasít el (`L30-D12` (3)); az újratelepítés a telepített pluginokat megtartja és frissíti (T0, T1, T1′).
- **E5b** — Egy `command` két példánya (`lint`, `typecheck`) külön configgal, külön sorban fut; a `semgrep` egy beültetett
  `owasp-top-ten` találatra `FAIL_FIXABLE` (T0; a konténer nélküli gépen a `semgrep` `FAIL_FATAL` `instructions`-szel).
- **E5c** — Egy kikapcsolt (`enabled: false`) példány egyik pontján sem fut, a takarítása sem; a plugin-fában
  „kikapcsolva”; az `/as-project-setup` kódot nem telepít és nem távolít el (T0 / a skill szövege).
- **E5h** — Szereposztás (`Q20`): az `install-plugin` csak a kódot teszi a helyére, a `.alespec-plugins/`-hez nem nyúl,
  és a kiírása végén az `/as-project-setup`-ot ajánlja; az `--uninstall` a kódot veszi ki, a rá épülő példányokat
  felsorolja és meghagyja; az `/as-project-setup` egy kódból két példányt hoz létre (két `mcp`, két Sonar-futtatás) a
  `defaults`-ból; a Sonar-váltás (`L30-D13`) után a plugin-fában nincs „a kód hiányzik” példány (T0, T1, T1′ / a skill
  szövege).
- **E5g** — A keret telepítője minden platformra telepíti az `as-plugin-agent-low` / `-medium` / `-high` alágenst a
  `models.json` saját soraiból (a platform formátumában, T1/T1′); egy `agent` példány `"subagent": "high"`-ja a `-high`
  alágenst hívja. A gyári `agent` alapból települ, példány nélkül; az `/as-project-setup` a példány configját és
  `instructions.md`-jét hozza létre; a termékben nincs plugin-létrehozó parancs (az `/as-create-plugin` nincs
  a skill-indexben), az `install-plugin --from` hibával áll meg (T0 / T1).
- **E5f** — A gyári `mcp` alapból települ, példány nélkül (a plugin-fában „nincs példánya”); az `/as-project-setup` a
  példány configját és `instructions.md`-jét hozza létre; a hiányzó `server`-t a példány `check`-je
  jelzi; a modell által írt érvénytelen `result.json` → `FAIL_FATAL` (T0 / T1).
- **E5e** — Az `action: check` a beállítás végén és az öntesztben fut: hiányzó eszköz / elérhetetlen szerver →
  `FAIL_FATAL` `instructions`-szel, a config változatlan; rendben → `PASS` (T0, a `sonar-local` és a `command`).
- **E5d** — A config `plugin` mezője köti a kódhoz: a `lint` példány (`"plugin": "command"`) a `command` kódját
  futtatja; egy hiányzó kódra (másik platformon nem telepített) `FAIL_FATAL`, az `install-plugin` parancsával (T0).
- **E5** — Friss telepítés és projekt-beállítás után a plugin-fa: `validate_scan:   1. 01-sonar-local (sonar-local, command)` (a
  példányt az `/as-project-setup` hozta létre, kérdés nélkül); az `mcp` és az `agent` „nincs példánya”; a `conventions.md`-ben nincs
  plugin-tartalom (T0).
- **E11** — Az `after_<fázis>` `run` pluginja a megállás ágán is lefut, egyszer; a megállás ágán a `FAIL_*` nem állít
  meg semmit; a 09-es `after` pontokon a sikeres ágon is csak figyelmeztet (`Q36`); az `out_dir` a pont rögzített,
  relatív mappája (`L30-D4` táblája — a `teardown` válasza a `teardown/` almappában, ugyanazon a ponton is külön), és egy plugin olvassa
  egy korábbi plugin `result.json`-ját (T0).
- **E19** — `agent` példány: a futtató a hívás előtt megírja az `input/diff.patch`-et és az `input/changed-files.txt`-t;
  a gyári `agent.md` és a három plugin-alágens eszközkészlete parancsot nem enged (T0 / a prompt szövege).
- **E18** — CI-előellenőrzés: egy hiányzó `JIRA_COMMENT_02_TOKEN` mellett a `--preflight` az ágens indítása előtt
  megáll, a névvel és a teendővel; minden titok megvan → továbbenged; az `mcp` / `agent` példány kimarad (T0, T1).
- **E17** — Példánynév: az `/as-project-setup` a következő sorszámot adja (`<NN>-<név>`), a rossz alakút és a foglaltat
  visszautasítja; az alap-példány `01-sonar-local`; átnevezés után a sorszám és a titoknevek változatlanok; egy kézzel
  létrehozott rossz nevű mappa a betöltőben `FAIL_FATAL` (T0 / a skill szövege).
- **E16** — Plugin-frissítés: az 1.1-es kód új, alapértékes mezője a régi configgal is működik (a config nem változik);
  egy alapérték nélküli új mezőre a `check` `FAIL_FATAL` az `/as-project-setup <példány>` teendővel (T0).
- **E15** — `--no-model`: egy `command` és egy `agent` példány az `after_merge`-en — a `command` fut, az `agent`
  `SKIPPED` („no model in this context”), a fázis nem áll meg; a CI-ben a shell a futás végén egyszer hívja
  az `after_merge`-et, a bukás-ágon (`ce_fail`, az ágens előtti megálláskor is) és a zöld ágon is (`Q41`); az `/as-project-setup` a bekötéskor figyelmeztet (T0 /
  a skill szövege).
- **E14** — Vegyes pont: `command` (10), `agent` (20), `command` (30) — a futtató a 10-est futtatja, a 20-asnál megáll
  és hívást kér, `--resume` után ellenőriz és a 30-assal folytat; megszakítás után a `--resume` onnan folytat (T0).
- **E13** — Titok: a példány configjában csak a változó neve; az `/as-project-setup` `<PÉLDÁNY>_<NN>_<NÉV>` nevet
  javasol a következő futó sorszámmal; a `check` a hiányzó nevet jelzi az érték kiírása nélkül; a `result.json` és a
  riport maszkolt (T0).
- **E12** — Az `install-plugin`: `--help` angol súgó; `--list` az összes gyári plugint listázza, a telepítetteket
  `installed`-del (platformonként); az interaktív mód a `history` mappáját ajánlja, csak a nem telepítettek jelölhetők,
  és minden platformra telepít; telepített keret nélküli mappán „run install.sh first” (T1, T1′ — bash és PowerShell).
- **E9** — A 09-es `after` pontok: a `09`, `09a`, `09b` és a `ci-run-review-merge.sh` a pont-futtatót hívja a mai
  `notify.py` helyén; a `notify.py` és a `Notification …` mezők nincsenek a telepített projektben (T0, T1/T1′).
- **E10** — A `webhook` (Slack és Teams alak) és a `jira` (`read`, `comment`, `transition`) egy hamis HTTP-szerver ellen;
  `skip_in_ci: true` mellett `CI=true`-val `SKIPPED` az okkal;
  a kérés alakja, a titok maszkolása, elérhetetlen szerverre `SKIPPED` üzenettel; a jegyszám az ágnévből; az `alespec-issue.py` `Issue target: jira`-ra ismeretlen-cél hibát ad (T0).
- **E6** — A `sonar-local` és a `sonar-remote` (útvonal-előtaggal) célja és kulcsa a saját configjából (a mai
  `static-checks/sonar-*` esetek az új utakon); konténer-futtató nélkül a `sonar-local`, elérhetetlen szerverrel a
  `sonar-remote` `FAIL_FATAL` `instructions`-szel; a `sonar-remote` a ciklus első elemzése előtt alap-scant futtat (T0).
- **E7** — A régi fogalmak söprése: `Kódelemző`, `plugin: `, `Sonar mode in`, `beépített kódelemző`, `sonar-plugin.md`,
  `notify.py`, `Notification channel`, `fix_guide`, `builtin:`, `forget-cycle`, `SONAR_MODE`, a `Hibajelentés célja`
  `jira` értéke, a régi hook-nevek a `docs/`-ban és a promptokban csak kimondott helyen (grep), és a `RETIRED` lista
  ugyanezt fedi (P1, P11).
- **E20** — `/asdev-create-plugin`: a skill egy próba-kört vesz fel (`improvement-gate.py next-number`, `improve-listNN`
  ág, a lista a plugin-szabású csomagokkal, felvételi commit), csak a kör fájljait írja; csak `command` típust kínál,
  `mcp` / `agent` igényre példányt ajánl (a skill szövege, `L30-D11`).
- **E21** — A gyári pluginokban nincs `lang/` mappa, a `plugin.json` `description`-je angol (ASCII), a `lang-parity-check`
  plugin-ága nincs (T0: egy eset a `prompts/plugins/*`-on, `L30-D15`).
- **E22** — `/as-project-setup plugins` a plugin-fával és a műveletekkel indul; `/as-project-setup 01-sonar-local` a
  példányt nyitja; egy szabad szöveges kérés (`plugins hozz létre egy sonar-remote példányt …`) a megfelelő művelettel
  kezd; egy kódnév önmagában nem argumentum; a `descriptions.json` / `argument-hints.json` sora hu + en ≤ 150 karakter
  (a skill szövege, `PT12`, `Q40`).
- **E24** — Pont-katalógus: egy ismeretlen pont (`after_validte`) a configban → a példány `FAIL_FATAL` a javasolt
  névvel, a `--preflight` megáll; egy katalógusbeli, még nem megvalósított pont (`after_spec`) → figyelmeztető sor, a
  példány `validate_scan`-je rendesen fut; a plugin-fa mindkettőt jelöli; a `plugin_loader.py` katalógusának
  nevei egyeznek a `plugins.md` ábrájának neveivel (hu + en; T0).
- **E23** — A `static-checks.py`-ban nincs plugin-ág (csak a `conventions.md` `implement` sorai); a CI jelenlét-listájában
  a `plugin-run.py` van, a `notify.py` nincs; a `plugin-run.py` kapcsolói (`--point`, `--resume`, `--no-model`,
  `--preflight`, `--teardown`, `--check`) T0-esettel; a `ci-run-review-merge.sh` a `ce_fail`-ben és a zöld ágon
  egyszer hívja az `after_merge`-et — a pipa kiírásának bukásakor (`ce_fail` a zöld-ági hívás után) sem kétszer;
  `--dry-run`-nál és a CE9 ismételt futásánál nem hívja (T0, `Q39`, `Q41`).
- **E8** — `lang-parity-check.py` (+ `--strict`), `docs-tree-check.py`, `product-text-check.py --check` zöld; a
  telepített `as-quick-flow` ≤ 445 sor mindkét nyelven.

### 6.1 Tesztelés

A kör a tokenmentes rétegekkel zár (`type: auto`): a változás a scriptekben, a telepítőkben és a promptokban él, ezt a
T0 (a scriptek ágai, a telepítési mátrix) és a T1/T1′ (az új `install-plugin` kapcsolói mindkét telepítőn) méri. A
végigfutás (`e2e`) próba-pluginos lépése az új modellre átíródik (P10), de **a kör ágensfuttatásos tesztet nem
futtat** (a Felhasználó, 2026-11-26, `Q9`: „nem kell agentic tesztet futtatni”) — sem a végigfutást (`e2e`, T2), sem
a T3-at; az `mcp` / `agent` típusú plugin hívását a promptok szövege és a T0 esetei (a pont-futtató a hívandó lista
kiírásáig) fedik. Felmentett `skip` nincs.

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list30.md` kimenete:

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list30.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 816; becsült idő: 11.0 perc
```

(A mai esetszám; a P10 új T0- és a P5 új T1/T1′-esetei növelik.)

```framework-test
type: auto
skip_exemptions: []
```

A `type: e2e` ebben a körben nem kerül sorra; általában is csak a Felhasználó kérésére: a végigfutás tokenbe kerül (legfeljebb 2 USD, egy lépés ismétlésére
további legfeljebb 1 USD, ~20 perc), ezért a kör alapból a tokenmentes rétegekkel zár.

## 7. Napló

- 2026-11-28 — **beolvasztva a `main`-be** (`can-merge` zöld; `--no-ff`). Kiadás most nincs (a Felhasználó döntése).
- 2026-11-28 — **a `main` újra beolvasztva az ágba** (`55ec4bd`; a párhuzamos `list29` — segédkód-ciklus, oldaltábla): 40 fájl ütközése feloldva — a plugin-modell marad, a segédkód-kör (csak a gyors tesztek; a statikus réteg, így a `validate_scan` is kimarad) bekerült mellé; a `support-code` szakasz-szó és a `## Tesztelési segédkód` a plugin-szövegek mellett; az oldaltáblák a `main` új sorrendjében, a `sonar-plugin.md` sora nélkül; a T0-jegyzék frissítve. A záró teszt a kör tervével (`--auto --plan`, `type: auto`), tiszta munkafán: `tests/results/20261128T174619Z-auto` — rétegek T0, T1, T1′; **917 pass · 0 fail · 0 skip**, 13,5 perc.
- 2026-11-28 — **átszámozva `list29` → `list30`.** A `main`-be olvasztás pusholásakor derült ki, hogy a 29-es sorszámot is egy párhuzamos kör (validálás csak a fő alkalmazásra, `f308ff0`) 2026-11-27-én már beolvasztotta; a helyi beolvasztás (`a5d5170`, nem került ki) elvetve, a kör fájljai, az ág (`improve-list30`), a döntés-azonosítók (`L30-D…`) és a hivatkozások átírva. A korábbi commitok üzenete `improve-list28` / `improve-list29`-et mond.
- 2026-11-27 — **a `main` beolvasztva az ágba** (`83635b7`, még `improve-list29` néven; a párhuzamos `list28` — a spec és a plan külső review-ja): 15 fájl ütközése feloldva (mindkét kör változása megtartva; a `README` 51 Python-fájlt mond), a T0-jegyzék frissítve. A záró teszt újra a kör tervével (`--auto --plan`, `type: auto`), tiszta munkafán: `tests/results/20261126T225020Z-auto` — rétegek T0, T1, T1′; **890 pass · 0 fail · 0 skip**, 13,0 perc.
- 2026-11-26 — **átszámozva `list28` → `list29`.** A beolvasztáskor derült ki, hogy a 28-as sorszámot egy párhuzamos kör (a spec és a plan külső review-ja, `d1a45a5`) 2026-11-25-én már beolvasztotta; a kör fájljai, az ág (`improve-list29`), a döntés-azonosítók (`L29-D…`) és a meta-prompt / tesztek hivatkozásai átírva. A kör korábbi commitjainak üzenete `improve-list28`-at mond.
- 2026-11-26 — **a végrehajtás kész.** A keret tesztje a kör tervével (`--auto --plan`, `type: auto`), tiszta munkafán,
  a `72d414a`-n: `tests/results/20261126T210816Z-auto` — rétegek T0, T1, T1′; **870 pass · 0 fail · 0 skip**, 12,9 perc.
  Végigfutás (`e2e`) a terv szerint és a Felhasználó kérésére nem futott; helyette a fenti szűk, kézi `claude`-próbák.
  A következő körök tételei: `improve-list30-for-nextcycle.md` (köztük a gitleaks, ahol a felvételi próba a hurok és a
  commit viszonyát már kérdésként hozta).
- 2026-11-26 — a keret második tesztje (`tests/results/20261126T205329Z-auto`): 726 pass, 144 fail — mind a 144
  telepítési eset a referencia-jegyzéken bukott, egyetlen eltéréssel: a `plugin_loader.py` (az önteszt-javítás után a
  jegyzéket nem fogadtam el újra). Elfogadva (`--type auto --level 0 --accept`, 144 kombináció, csak a
  `scripts/plugin_loader.py` hash-e változott). (`claude` Opus 5.5 `/asdev-create-plugin` egy gitleaks-igénnyel egy
  eldobható klónban: `improve-list30` ág, lista és `-tasks.md` a plugin kérdéseivel, felvételi commit; mérésből egy
  nyitott kérdést is hagyott — a hurok alatt nincs commit, a `gitleaks git <base>..<head>` a javítást nem látná —, ez
  a gitleaks saját körére tartozik.)
- 2026-11-26 — a keret első tesztje (`tests/results/20261126T201950Z-auto`, `type: auto`): 868 pass, 2 fail — a
  `T1p/equal` a futás közben módosított `plugin_loader.py` miatt (a két telepítő két pillanatban másolt), a
  `T0/scripts/ci-status/gitlab-token` egy régi tesztkészlet-hiba (a „`glab` nélküli” PATH a `glab` mappáját — itt a
  `/usr/bin`-t — egészében kivette, vele a `bash`-t is): javítva, a `bash` abszolút úttal. A Felhasználó kérésére
  (2026-11-26: „ne fusson agentic teszt … csak annyira, hogy claude-al teszteld”) szűk, kézi `claude`-próbák:
  (1) az `install-plugin` teljes körűen — a 13 bats-eset zöld; kézzel egy `claude` + `codex` projekten a `--list`
  platformonként, az interaktív mód (csak a nem telepített jelölhető, minden platformra telepít), `--uninstall` (a
  példány marad, megnevezve; a plugin-fa „a kód hiányzik”), a keret újratelepítése (a nyilvántartás pluginjai
  maradnak), a `--from` hiba — hibát egyet talált: a telepítéskori önteszt a kód nevével hívta a plugint, így a
  figyelmeztetés `/as-project-setup webhook`-ot írt; javítva, az önteszt példányneve `<instance>`; (2) `claude`
  (Sonnet) `/as-project-setup plugins` szabad szöveges kéréssel: három példány három kódból (`02-lint` command
  `before_validate` + `validate_scan`, `03-team-slack` webhook `after_validate` + `after_merge_deploy_test`,
  `04-acceptance` agent `validate_scan`), a configok, az angol `instructions.md`, a titok csak névvel, a `check`, a
  plugin-fa és a commit a kérés szerint; (3) `claude` (Sonnet) a négy pontot futtatta: a `validate_scan` `exit 3`
  után az `as-plugin-agent-low` alágenssel, `--resume` után `FAIL_FIXABLE` a stabil `ac-deleted:tests/test_textkit.py`
  tétellel (a törölt teszt), a `webhook` mindkét ponton üzenetet küldött a hamis Slack-szervernek, a 09-es mappa
  rejtett; (4) `claude` (Opus 5.5) `/asdev-create-plugin` egy `mcp`-igényre: kör nélkül megállt, a gyári `mcp` egy
  példányát ajánlotta a teendőkkel.
- 2026-11-26 — P11: a dokumentáció a 9. szakasz minden során, mindkét nyelven (egy ágens, a Napló sorai és a kód
  alapján): a `plugins.md` teljesen újraírva öt fejezettel (a ```` ```anchors ```` pont-ábra a katalógus minden
  nevével, a hat megvalósított kiemelve; kód és példány ábrával; a nyolc gyári plugin egy-egy alfejezetben, a
  Sonaréi a `sonar-plugin.md` tartalmával), a `sonar-plugin.md` törölve és a hivatkozásai átírva; a README-k (a
  Python-fájlok száma 48 → 50: a scriptek 49 telepített `.py`-ja + a `sonar-local/run.py`; a „Setting up the Sonar
  plugin” sor törölve), a `quality-gates`, a `conventions`, a `centralized-ci`, a `concepts`, az `alespec-sdlc`, a
  `self-healing-loops`, az `installation`, az `upgrade` (nincs átvezetés, újra-beállítás), a `troubleshooting` (15 új
  plugin-tünet a valódi üzenetszövegekkel), a `skills-and-agents` (a három plugin-alágens sora, `DG9` zöld), a
  `full-flow`, a `process-diagram`, a `cycle-artifacts` (a három új 09-es mappa, rejtve), az `existing-project`, a
  `model-selection` és az `ale-spec-directory-structure.md`. Az ágens három termékhibát jelzett, mindhárom javítva (a
  P12-ben: a `--local` kör `AS_CI_LOCAL`-ja, a `validate-round` mappa-listája; a `00` újrafuttatási példája az
  `Értesítés` helyett a pluginokat hozza). A meta-prompt: a script-tábla (`plugin-run.py`, `alespec_plugin.py` új sor;
  `plugin_loader.py`, `static-checks.py`, `notify.py`, `secrets_env.py`, `roadmap-close.py`, `validate-steps.md`
  `list30`-jegyzettel), a `07` leírása, a `7/d`, és a kör összefoglaló bekezdése. A régi fogalmak söprése (E7): a
  `PT13` mostantól minden `sonar_common.py`-t fog; a `secrets_env.py` régi Sonar-üzenetei (`sonar_central`,
  `sonar_url`, `sonar_fields`, a kézi lépések 4. pontja) törölve, a CI és a `doc_parsers` egy-egy megjegyzése
  igazítva; a sweep (`Kódelemző`, `plugin: `, `Sonar mode in`, `sonar-plugin.md`, `notify.py`, `Notification
  channel`, `fix_guide`, `builtin:`, `forget-cycle`, `SONAR_MODE`) a termékben csak kimondott helyen talál: a
  `conventions.md` (hu + en) és a `00` `frissítés`-sora („a régi `plugin:` sor megállít — töröld”), a `doc_parsers`
  formátum-történeti megjegyzése, a `product-text-check.py` `RETIRED` listája. A referencia-jegyzék elfogadva
  (`--type auto --level 0 --accept`, 144/144 kombináció változott: a `scripts/plugins/` új fája — `agent`, `mcp`,
  `sonar-local` —, a nyilvántartás `plugins` kulcsa, a három plugin-alágens, az új scriptek és sémák, a `notify.py`
  és a régi Sonar-hookok hiánya, a promptok és a `.alespec-docs/` változásai); a `tests/script-calls/` két alapvonala
  újrarögzítve. Az elfogadási próbák (C szakasz) lefedése: E1, E2, E2b, E3, E3b, E5c, E5d, E11, E13, E14, E15, E16,
  E17, E18, E19, E24 — `t0plugins`; E4 — `plugin-loader/selftest` és `T1-209`/`T1-210`; E5, E5g, E5h — a T0
  `_check_plugins`, `install-helper/plugins-upgrade`, `T1-204`/`T1-205`, a skill szövege; E5b, E5e, E5f, E21 —
  `t0plugins_factory`; E6 — `t0plugins_sonar`; E7 — a fenti sweep és a `RETIRED`; E8 — a négy szöveg-ellenőrző és a
  quick-flow (440 / 442 sor); E9, E23 — `ci-run-review-merge/after-merge`, `ce-pre-plugins`, `static-checks/implement-only`;
  E10 — `t0plugins_notify`, `alespec-issue/no-jira-target`; E12 — `T1-201`–`T1-213` (bash és PowerShell); E20, E22 —
  az `/asdev-create-plugin` és az `/as-project-setup` szövege.
- 2026-11-26 — P10: a tesztek maradéka. A végigfutás próba-pluginja az új modellre: a `tests/fixture/.alespec-plugins/`
  (a régi, hookos `fake-analyzer` projekt-plugin) törölve; a környezet építése a telepítés után
  `install-plugin.sh command --path <projekt>`; a `00` válaszlapja (hu + en) a `01-sonar-local` példányt kikapcsoltatja
  (a futtatón nincs Sonar), és egy `02-fake-check` `command` példányt kér (`cmd: true`, `validate_scan`, `priority` 20);
  a `00` ellenőrzései a két config és a `plugin-run.py --check 02-fake-check`, a `07`-é a
  `…/round-*/plugins/validate_scan/02-fake-check/result.json` `"status": "PASS"`-a (a régi `Kódelemzés`-,
  `plugin:`-sor- és `static-checks.py --check`-ellenőrzés helyett); a T08 sor a válaszlapról törölve. A
  `framework-development.md` 6.6 a lépést leírja. Az E24 a `plugins.md` ```` ```anchors ```` ábráját kötelezőnek veszi
  (mindkét nyelv, a katalógus minden neve). A végigfutás ebben a körben nem fut (`Q9`); a környezet építését kézzel
  próbáltam (telepítés + `install-plugin.sh command` egy fixture-másolatba: a négy kód a helyén). A korábbi
  csomagok T0-esetei: `t0plugins` (P2), `t0plugins_sonar` (P6), `t0plugins_factory` (P7), `t0plugins_notify` (P13), a CI
  esetei (P12), a telepítő T1/T1′-esetei (P5). A referencia-jegyzék elfogadása és a `tests/script-calls/` alapvonalai a
  P11 commitjában (a doksi változása a telepített `.alespec-docs/`-ot is érinti).
- 2026-11-26 — P8: az `/asdev-create-plugin` fejlesztői skill (`improvements/improvement-prompts/skills/asdev-create-plugin/`:
  `SKILL.md` — egy kör felvétele plugin-szabásra, az `/asdev-create-improvement-spec` 1–4. és 5–6. lépésére építve;
  előbb a típus: új gyári plugin csak `command`, egy `mcp` / `agent` / egyszerű parancs igény példány, kör nélkül; a
  plugin nyolc kérdése; a szokásos csomagok — és `templates/`: `plugin.json`, `run.py`, `setup_plugin.md`,
  `t0_cases.py`); az `improvements/install.sh` az `asdev-*` mappákat magától linkeli. A „hét” skill → nyolc az
  `improvements/README.md`-ben (az ábra és a tábla új sora), az `asdev-common.md`-ben (a specifikáló skillek közt is)
  és a `framework-development.md` 5. szakaszában (az ábra, a tábla); a 6.7 új pontja: új gyári plugin. (Javítás az
  előző sorokhoz: a `notify.py` törlése a `git rm` miatt már a P5 commitjába került.)
- 2026-11-26 — P13: a `webhook` és a `jira` gyári plugin (`command`, angolul). `webhook`: `format` (`slack` |
  `teams`), `url_env`, `text` / `title` sablon (`{cycle}`, `{point}`, `{branch}`, `{outcome}`, `{where}`, `{run_url}` …),
  `skip_in_ci` / `only_in_ci`; a kimenetet a ciklus fájljaiból veszi (a pont mappája, a legújabb
  `failed-validation-*.md` a riporthoz mérve; a CI `after_merge`-én „PR-kör zárva, beolvasztás nélkül”); hibánál
  `SKIPPED` az okkal; **eltérés:** a Teams a Workflows-webhook Adaptive Card alakját kapja (a régi `MessageCard`-os
  O365-csatlakozók megszűntek). `jira`: `operation` (`read` → `issue.json` + `issue.md` riport, `comment`,
  `transition` névvel), `base_url`, `deployment` (`cloud`: Basic `<e-mail>:<token>`, `datacenter`: PAT Bearer),
  `user_env`, `token_env`, `issue_pattern` (a jegyszám az ágnévből, ennek híján a ciklus mappanevéből);
  hibánál `SKIPPED`; a `check` a Jirát nem hívja, a beállítás és a titok meglétét nézi. A `notify.py` törölve; a
  `doc_parsers` `notification` mezője, a `Notification …` kötött mező és a `create-pr` / `merge` szükséges mezője
  kivezetve; az `alespec-issue.py` Jira-célja (`send_jira`, a három mező) törölve — a célok `alespec-repo` ·
  `command` · `helyben`; a `00` sablonja és kérdései (a `Notification …` mezők, az érvényességi szabályok, a
  `CS6-ertesites-kerdes`, a `jira` cél), a `conventions-redirect`, a `help`, a `secrets-readme` (a plugin-példányok
  titoknevei), az `env-readme` (a `local/` gépállapot a `sonar.env` helyett), a `static_text` (`notify` a shell-kiírók
  közül) igazítva; a T0 mintájából és a `tests/t0-data/after-03b-hu/conventions.md`-ből a `Notification …` sorok
  törölve; a `PRODUCT_SCRIPTS`-ből a `notify`. T0: `tests/lib/t0plugins_notify.py` (12 eset, hamis HTTP-szerverrel:
  a Slack- és a Teams-üzenet alakja, a `jira` három művelete mindkét hitelesítéssel, a maszkolás, a `skip_in_ci`, az
  elérhetetlen szerver, a hiányzó titok a `--check`-ben és a `--preflight`-ban) és `alespec-issue/no-jira-target`.
  A `tests/script-calls/` alapvonalai (kézi eszköz, nem T0) a P10-ben íródnak újra. Próbák: 45 érintett eset zöld.
- 2026-11-26 — P12: a 09-es fázisok `after` pontjai. A `09` / `09a` / `09b` (hu + en) a `notify.py` helyén a
  pont-futtatót hívja: a megállás ágán `--stopped`-dal (a `09` 5., a `09b` 3. lépése, a `09a` nem-interaktív
  kérdés-STOP-ja), a sikeres ágon a záró üzenet előtt (`after_merge_deploy_test` a beolvasztás után, `after_create_pr`
  a PR megnyitása után, `after_merge` a beolvasztás után). **Eltérés:** a 09-es pontok mappája elrejti magát a git
  elől (a futtató `.gitignore` = `*`-ot ír bele) — a fázis a pont után már nem commitol, a fő ágon így nem marad
  commitolatlan fájl. A CI-belépő: a `notify()` és a `run_url()` törölve; `after_merge_point` (egyszer, jelzővel;
  `ce_fail`-ben `--stopped`, a verseny ágán nem; a zöld ágon a CE7 / CE7b után, a `ce_done` előtt; a `--dry-run`, a
  CE9 és a CE-PRE megállása nem hívja — a CE-PRE ma sem futtatja a `ce_fail`-t); az előellenőrzésben a
  `plugin-run.py --preflight` a `static-checks.py --check`, a `notify.py --dry-run` és az `AS_SONAR_SCAN_CMD`
  figyelmeztetés helyett; az `AS_SONAR_SCOPE` megszűnt; a jelenlét-listából a `static-checks.py` és a `notify.py`
  kikerült. A P11-ágens jelezte, hogy a `--local` kör a plugin-példányoknak CI-futásnak látszik (az ágens
  `AS_CI_RUN=1`-et kap), és a `sonar-local` ott `SKIPPED` lenne: a belépő `--local` alatt `AS_CI_LOCAL=1`-et ad, az
  `alespec_plugin.in_ci()` ezt nem veszi CI-nek. A `validate-round` zárt mappa-listája a három új 09-es mappával. A
  vegyes fájlok: a `ci-run-review-merge.sh` és a `status-keys.json` a P13 értesítés-kivezetését is viszi (a
  `notification` kulcs, az `nt_` üzenetek, a Jira-mezők), a `t0scripts.py` a P13 eseteit is (`alespec-issue/no-jira-target`,
  a `webhook` / `jira` esetek bekötése). T0: `ci-run-review-merge/ce-pre-plugins` (a hiányzó titok a névvel, a titok
  értéke nem látszik) és `ci-run-review-merge/after-merge` (a `--dry-run` és a CE-PRE nem hívja; az ágens bukása után
  a megállás ágán pontosan egyszer, `--stopped` + `--no-model`, a mappa rejtett; a CE9 ismételt futása nem hívja; a
  zöld ágon a hívás helye a szövegből); a régi `ce-pre-sonar` törölve. Próbák: a 12 `ci-run-review-merge/*` eset zöld.
- 2026-11-26 — P9: az `/as-project-setup` új szakasza, „Pluginok — a plugin-példányok kezelése” (hu + en): kód és
  példány; az első futáskor a `01-sonar-local` kérdés nélkül, a kód alapértékeiből, utána `check` (a `FAIL_FATAL`
  utasítását továbbadja), majd a validálás további ellenőrzéseinek ajánlása; a `plugins [szabad szöveg]` és a
  `<példány> [szabad szöveg]` argumentum (a kódnév nem argumentum); a plugin-fa (`plugin_loader.py list` / `--json` /
  `catalog`); hét művelet — új példány (`<NN>-<név>`, a sorszám a legnagyobb + 1, ≤ 40 karakter, egyedi; az első
  config a `defaults`-ból; `mcp` / `agent` mellé `instructions.md`), a Sonar-váltás, beállítás a `setup_plugin.md`
  interjújával (a titok neve `<PÉLDÁNY>_<NN>_<NÉV>`, érték soha; a végén `plugin-run.py --check`; alapérték nélküli
  új mezőnél csak az az egy kérdés), bekötés és sorrend (csak megvalósított pont; `mcp` / `agent` a modell nélküli
  `after_merge`-re figyelmeztetéssel; beolvasztáshoz kötött példány `skip_in_ci`-vel), be- és kikapcsolás,
  átnevezés (a sorszám és a titoknevek maradnak), törlés (a fölösleges titoknevek kiírva); kódot nem telepít és nem
  távolít el. A szakasz-argumentumok listájában `plugins` / `<példány>`; a `descriptions.json` (a P5 commitjában) és
  az `argument-hints.json` sora (hu 142 / en 136 karakter). A két `00-project-setup.md` ebben a commitban a P13
  értesítés-kivezetését is viszi (a T08, a `notification` szakasz-szó, a próba-értesítés, a `jira` hibajelentés-cél).
  Próbák: a négy szöveg-ellenőrző zöld.
- 2026-11-26 — P5: a telepítő. Az `install-helper.py`-ban a `copy_plugins` helyén a gyári pluginok telepítése
  (`DEFAULT_PLUGINS`: `sonar-local`, `mcp`, `agent`; újratelepítéskor a nyilvántartás `plugins` kulcsának minden
  pluginja frissül, az eltávolított nem tér vissza; telepítés előtt `validate_code` + önteszt), és egy közös mag a két
  burkolónak (`install-helper.py --plugin list|names|install|uninstall`; kódok: `0` · `1` használati hiba / ismeretlen
  plugin · `2` az ellenőrzés vagy az önteszt elutasította, semmit nem írt · `3` nincs telepített keret). Az
  `alespec-install.json` új kulcsa: `"plugins": {név: verzió}`. Új: `install-plugin.sh` (bash 3.2) és
  `install-plugin.ps1` (UTF-8 BOM, PowerShell 5.1), angolul: interaktív mód (a `history` célmappája, a lista
  platformonkénti `installed` jelöléssel, kiválasztás számmal / `a` / Enter / `q`), `--list`, `<név>… --path`,
  `--uninstall` (a példányokat felsorolja és meghagyja), `--help`; a `--from` hiba. A három plugin-alágens
  (`as-plugin-agent-low` / `-medium` / `-high`, hu + en, `tools: Read, Write, Grep, Glob` — parancs nélkül; a
  `models.json` platformonként saját sora; az `AGENT_MODEL_KEYS`-ben a `low` a `research_agent`, a `high` a
  `deep_reasoning_agent` tier, a `medium` a `default`), a `descriptions.json` soraik (hu + en); a `plugins-readme`
  az új modellre írva. **Eltérések** (az ágens döntései): a csak néhány platformon telepített plugin az interaktív
  módban kiválasztható (a hiányzó platformokra települ); a `--path` nevek nélkül interaktív módot indít; a keret
  telepítésekor az ellenőrzésen bukó gyári plugin egy sorral kimarad, a telepítés nem áll meg; a konfigurációfüggő
  pluginok (üres alapértékek) önteszt-figyelmeztetéssel települnek. A vegyes fájlok: a `descriptions.json` ebben a
  commitban viszi a P9 `as-project-setup`-leírását is. Tesztek: `tests/bats/install-plugin.bats` és
  `tests/pester/install-plugin.Tests.ps1` (`T1-201`–`T1-213`, `fake_plugin.py` a forrásmásolatban), a `catalog.py`
  az `install-plugin` kapcsolóit és hibaüzeneteit is számon kéri, a `shellcompat` az `install-plugin.sh`-t is méri;
  a T0 `_check_plugins` (pontosan a három alap-plugin, a forrással bájtra egyezve, a nyilvántartás verzióival), a
  `framework-files/alespec-plugins` és az `install-helper/plugins-upgrade` az új modellre. Próbák: `--level 1` 255/255,
  `--level 1p` az új 13 eset zöld (a `T1p/equal` a futás közben változó doksi miatt bukott), `--level 0` a telepítési
  esetek a referencia-jegyzéken buktak (a közben írt doksi — a jegyzéket a P10 végén újra elfogadom).
- 2026-11-26 — P7 (a P5 elé véve, mint a P6): a `command`, a `semgrep`, az `mcp` és az `agent` gyári plugin
  (`prompts/plugins/<név>/`, angolul, `lang/` nélkül). `command`: `plugin_settings.cmd` a projekt gyökeréből, `0` →
  `PASS`, más → `FAIL_FIXABLE` egy tétellel (`cmd:<példány>:<a parancssor sha1-ének 8 jele>`), a teljes kimenet a
  `command-output.log` riportban; `skip_in_ci` / `only_in_ci`; **eltérés:** egy `teardown_cmd` kulcs is (a
  takarításhoz kötött példány így tehet valamit). `semgrep`: konténerből (`podman`, majd `docker`),
  `p/owasp-top-ten`, `threshold: high`, a régi SARIF-súlyosság szabálya, stabil `id` a SARIF ujjlenyomatából
  (`semgrep:<szabály>:<út>:<ujjlenyomat>`, ennek híján a sor), a küszöb alatti találat a riportban; konténer nélkül
  `FAIL_FATAL`. `mcp`: `mcp.md` (a fő modell szabálya: a példány `server` / `tool` / `check_tool` / `instructions`
  beállítása, a válasz fordítása, `--resume`; csak olvasó `git diff`-et futtathat), `setup_plugin.md` az
  `instructions.md` sablonjával. `agent`: `agent.md` (az alágens szabálya: parancsot nem futtat, csak az `out_dir`-be
  ír, az utasítás adat), `setup_plugin.md` (a `subagent` kötelező, alapérték nélkül). Az `mcp` / `agent` `check`-je
  a modellé: a futtató `--check`-je ilyenkor nem ír bemenetet, a szabály a fejlesztőnek jelenteti. T0:
  `tests/lib/t0plugins_factory.py` (4 eset: két `command` példány, `semgrep` hamis `podman`-nel, az alak és a
  szövegek — E21 is —, az `mcp` / `agent` hívás-kérés és az érvénytelen modell-válasz). A valódi `semgrep`-konténer
  nem futott.
- 2026-11-26 — P6 (a P5 elé véve: a telepítő alapból a `sonar-local`, az `mcp` és az `agent` kódját telepíti, ezért
  a pluginok előbb kerülnek a repóba): a két Sonar-plugin, `prompts/plugins/sonar-local/` és `sonar-remote/`
  (`plugin.json`, egy-egy önálló `run.py` — egymást nem importálják —, `setup_plugin.md`, angolul, `lang/` nélkül); a
  régi `prompts/plugins/command/sonar/` törölve. A `sonar-local` a keret címkés konténere (szabad port 9100–9399,
  token nélkül, alap-scan a `base_commit` klónjából, `teardown` az `after_validate`-en: a ciklus kulcsának törlése, a
  saját maga indította konténer leállítása, címke nélküli konténerhez nem nyúl), `skip_in_ci: true`; a `sonar-remote`
  útvonal-előtaggal, alapportokkal, `token_env`-vel (a CI-ben a `SONAR_TOKEN` tartalék), PR-elemzéssel a CI-ben,
  alap-scannel a CI-n kívül. Stabil `id`: `<szabály>:<fájl>:<a Sonar sor-hash első 12 jele>`, a QG-feltételé
  `qg:<metrika>`. **Eltérés a listától:** a `.alespec-env/` **követett** mappa (a lista 13. döntése gitignore-oltnak
  mondta — tévesen); a `sonar-local` gépenkénti állapota ezért a `.alespec-env/local/<példány>.json`-ba kerül, a
  `local/` mappa a saját `.gitignore`-jával (`*`) elrejti magát (a `review-input/` mintájára). Az ágens további
  döntései: a CI PR-elemzése alap-scan nélkül (a PR maga adja az új kódot); a CI-változók csak a CI-ben írják felül a
  configot; `QG: NONE` a várakozás után `FAIL_FATAL`; a CI-n kívül a találatok `inNewCodePeriod=true`-val; a
  `sonar-local` `check`-je nem indít konténert. T0: `tests/lib/t0plugins_sonar.py` (13 eset, hamis Sonar-szerverrel,
  scannerrel és `podman`-nel — valódi SonarQube ellen nem futott), a régi `sonar-common/*`, `sonar-plugin/*`,
  `sonar_common/subcycle-folder` esetek és segédeik törölve, a `cycle-ids/priority-tag` a `cycle_token`-re, a
  `cycle-renumber/insert-twice` a „plugint nem hív” állításra írva; 85 elárvult Sonar-üzenetkulcs törölve. A
  `PT13` kiterjesztése (minden `sonar_common.py`) a P11-ig vár (a doksi még említi). Ismert, a P12-ig piros: a
  `ci-run-review-merge/*` esetek (a CI-belépő még a P2-ben megszűnt `static-checks.py --check`-et hívja).
- 2026-11-26 — P4: a `conventions.md` plugin-tartalma megszűnt — a sablon statikus táblája csak `implement` sorokat
  tart (a `Bukás` `kilépő kód ≠ 0`), a `## Kódelemzés` szakasz és a kódelemző-kérdés (`kodelemzo-kerdes`) törölve, a
  statikus- és a biztonsági-szkenner-kérdés a gyors ellenőrzésekre, illetve a `validate_scan` plugin-példányaira
  (alapból `01-sonar-local`, ajánlásként `semgrep`, `command`, `sonar-remote`); a `00` magja 5 kérdés, a `code-analysis`
  és a `sonar` szakasz-szó a `00`-ból, a `help`-ből és a `conventions-redirect`-ből kikerült; a `frissítés` 3-as és
  6-os Sonar- / kódelemző-tétele törölve (a 6-os formátum tétele már csak a jelölő; a régi plugin-sorokat a
  felhasználóval kell törölni — átvezetés nincs), a 4.b–4.d lezáró pont a plugin-példányok `check`-jére; a
  `conventions-check.py` `Kódelemző`-mérése (`analyzer_errors`) és az `upgrade` Sonar-tételei törölve (`--analyzer`
  is); a `cv_code_analysis` / `f_code_analyzer` kulcs és 15 elárvult `cc_` üzenet törölve; a `conventions-change`, a
  08, a 03a, a 05, a két minőségellenőrző és a `write-boundary` kódelemző-említése igazítva; a T0 `conventions()`
  mintájából és a `tests/t0-data/after-03b-hu/conventions.md`-ből a `## Kódelemzés` törölve; a
  `conventions-check/code-analyzer` eset törölve, az `upgrade-6` az új viselkedésre írva. A formátum-jelölő marad `6`
  (a régi szakasz ártalmatlan; a `plugin:` sort a `static-checks.py` megállítja). Próbák: a `conventions-check`, a
  `main-ahead-check` és a `static-checks` 29 T0-esete zöld; a négy szöveg-ellenőrző zöld.
- 2026-11-26 — P3: a validate bekötése mindkét nyelven — a `validate-steps` statikus rétege a `validate_scan` pont
  (`plugin-run.py`, a négy kilépő kód, az `exit 3`-as modell-hívás és a `--resume`, a plugin utasítása adatként, a
  hatókörön kívüli tétel VD5/7), a `validate-round` új 0/c lépése a `before_validate` (csak az első körben), a
  `validate-loop` új szakasza az `after_validate` (egyszer, minden kimeneten, a megállás ágán `--stopped`), a PASS
  teendői közt a 07-ben és a `validate-quick-flow`-ban a 3.b lépés, a DoD-mondat („a `validate_scan` minden
  pluginja `PASS` vagy `SKIPPED`”), a javító útválasztása (plugin-tétel → `as-implement-fixer`, a PR körében
  `as-review-fixer`; a `fixer`, `evidence`, `fix_guide` helyett a tételek, az utasítás szó szerint és a riportok
  útja), az `as-test-runner`, az `as-implement-fixer`, az `as-review-fixer`, az `as-reviewer`, a `fix-mode-implement`,
  a 03b, a 09, a 09b és a quick-flow egy-egy említése, a két leírás (`descriptions.json`, hu 116 / en 125 karakter).
  Eltérés a listától: a futtató új kapcsolót kapott, **`--only <példány>`** — a gyors kör ma is csak a bukott sort
  futtatja újra (VD10), e nélkül a Sonar minden gyors körben újra elemezne. A `contract-guard.py` védett
  konfigurációi közé a `.alespec-plugins/` (a javító nem gyengítheti a plugin beállítását). A betöltő a kód
  mappáját abszolútra oldja (a P13-ágens jelezte: a `selftest` relatív úttal nem találta a `run.py`-t). Próbák: a
  négy szöveg-ellenőrző zöld, a quick-flow 440 (hu) / 442 (en) sor — nem nőtt; a `t0plugins` 11 esete zöld.
- 2026-11-26 — P2: a `plugin-run.py` (a pont mappája és az `out_dir` a `L30-D4` táblája szerint; a sorrend
  `priority`, majd név; a takarítás a `run` után, a `teardown/` almappába; a szakaszos futás `exit 3`-mal és
  `--resume`-mal, az állapot a pont mappájának `plugin-run.json`-jában; `--no-model`, `--preflight`, `--teardown`,
  `--check`; az `agent` példány előtt az `input/diff.patch` és az `input/changed-files.txt`; a pont-következmények;
  egy pont egy mappában egyszer fut). Eltérés a listától: a megállás-ág jelzője új kapcsoló, **`--stopped`** (a
  lista kapcsoló-felsorolásában nincs; nélküle a futtató nem tudná, hogy az `after_validate` a megállás ágán fut-e —
  ott a `FAIL_*` csak figyelmeztet); a `--teardown` jelentése: csak a pont takarításai. Az `agent` példány
  alágensének nevét a futtató a `plugin_settings.subagent`-ből olvassa (a keret egyetlen `plugin_settings`-olvasása:
  a modellnek meg kell mondani, melyik alágenst hívja). A `static-checks.py` csak az `implement` sorokat futtatja
  (`plugin:` sor → `exit 2`, `validate` sor → figyelmeztetés; `--check` / `--teardown` / `--forget-cycle` törölve);
  a `roadmap-close.py` és a `cycle-renumber.py` `forget-cycle`-hívása törölve; 54 elárvult `pl_` / `stc_` /
  `rcl_forget` kulcs törölve (a régi Sonar-hookok kulcsai a P6-ig maradnak); a CI jelenlét-listájába a
  `plugin-run.py` és az `alespec_plugin.py`. Új T0-modul: `tests/lib/t0plugins.py` (11 eset: E1, E2, E2b, E3,
  E3b, E5c, E5d, E11, E13, E14, E15, E16, E17 a betöltőben, E18, E19, E23 a `static-checks`-re, E24, E4 a
  betöltő öntesztjére); a `plugin-run` a `REQUIRED_SCRIPT_CASES`-ben és a `PRODUCT_SCRIPTS`-ben; a régi
  `plugin-loader/errors`, `static-checks/plugin-*` és `static-checks/sonar-*` / `ci-remote` esetek kivéve (a Sonar
  új esetei a P6-ban). Próbák: a 11 új eset zöld, a `script-messages` és a `completeness` zöld.
- 2026-11-26 — P1: az `alespec_plugin.py` (a bemenet, a `plugin_settings` a `defaults`-szal kiegészítve, a titok
  env → `.alespec-secrets/` → `.alespec-env/` sorrendben és a maszkolás, a válasz írása), a két séma
  (`plugin-input.schema.json`, `plugin-result.schema.json`; a telepítő a `*.schema.json`-t is a scriptek mellé
  másolja), a `plugin_loader.py` újraírva (a pont-katalógus, a kód és a példány ellenőrzése, a plugin-fa, a válasz
  ellenőrzése, a belső-import tilalom, az önteszt, `catalog` / `validate` / `selftest`); a `lang-parity-check.py`
  plugin-ága törölve, a `RETIRED` bővítve, a `docs-tree-check.py` és a `static_text` a `prompts/plugins/<név>/`
  elrendezésre. Eltérés a listától: az `input.json` két mezővel bővült — `plugin.code` (a kód neve a példány neve
  mellett) és `code_dir` (a telepített kód mappája; a segédmodul ebből olvassa a `defaults`-ot, `Q31`), az
  önteszt-bemenetben `config` is (példány nincs). A `plugins.md` régi hook-táblája és a régi példa kivéve (a
  `docs-tree-check` `DG10`-e a már senki által nem olvasott `AS_*` változókra bukott); az oldal újraírása a P11.
  Próbák: `plugin_loader.py list` / `selftest` / `validate` egy próba-kódon (ismeretlen pont javasolt névvel, még
  nem futó pont, kikapcsolt példány, belső import, `contract: 0`); a négy szöveg-ellenőrző zöld. A régi plugin-
  és Sonar-esetek a T0-ban a P2–P6 után, a P10-ben íródnak újra.
- 2026-11-26 — újravalidálás (`Q43`): 7 javítható lelet, javítva (a `L30-D2` nyitómondata, az `implement_check` helye,
  a névadási szabály, az `after_cycle_open` minden ciklusnyitón, az `input.json` `point.name`-je és a plugin-fa mintája,
  a P2, a P10 és az E24). Döntés kell lelet nincs; végrehajtásra kész.
- 2026-11-26 — a validálás után a Felhasználó kérése (`Q43`): a teljes pont-katalógus (ciklusnyitás, 02–09, a fázison
  belüli pontokkal) a `L30-D2`-be és a `plugins.md` ábrájába; ismeretlen pont a configban hiba, a még nem megvalósított
  figyelmeztetés (P1, P2, P9, E24); újravalidálás.
- 2026-11-26 — validálás, 3. kör (a `Q41` / `Q42` ellenőrzése): 2 javítható lelet, javítva — a CI `after_merge`-hívása
  pontosan egyszer (a zöld ágon a pipa után, jelző a `ce_fail` ellen, a kivételek: `--dry-run`, CE9, verseny); a
  `skip_in_ci` a `webhook` és a `jira` pluginban (P13, E10). Döntés kell lelet nincs; végrehajtásra kész.
- 2026-11-26 — validálás, 2. kör (az átvezetés és a `Q36`–`Q40` ellenőrzése): 7 lelet — 5 javítható, javítva (a CI
  `notify`-hívóhelyei a P12-ben, a takarítás `teardown/` almappája, a `centralized-ci.md` sorai, E22, E23, a
  `-tasks.md` sorai); 2 kérdésből döntés: `Q41` (a `Q37` alapja hibás volt: a CI a `09b`-t nem futtatja — az
  `after_merge` a PR körének zárása, a CI-ben a shell egyszer hívja; ábra a `plugins.md`-be), `Q42` (külön
  `merge-deploy-test/`).
- 2026-11-26 — validálás (`improvement-validator`, `improve-list30-validation.md`): 32 lelet — 27 javítható, a listában
  és a `-tasks.md`-ben javítva (köztük a 25 + 2 új elfogadási próba pipasora, a csomag-sorrend, a `install-plugin` és
  a config, a Sonar-váltás lépései, a javító megnevezése, a `RETIRED` lista, a tesztkészlet rejtett hivatkozásai, a
  Dokumentáció szakasz hiányzó sorai); 5 kérdésből döntés: `Q36` (a 09-es `after` pontokon csak figyelmeztetés),
  `Q37` (a CI-ben az `after_merge`-et csak a shell futtatja), `Q38` (az `out_dir` a pont rögzített, relatív mappája),
  `Q39` (`plugin-run.py`), `Q40` (`/as-project-setup plugins` / `<példány>`, szabad szöveggel). Végrehajtásra kész.
- 2026-11-26 — `Q35` lezárva: (a) — az `agent` alágens parancsot nem futtat; a futtató előre megírja a diffet és a
  változott fájlok listáját, más kimenetet egy `command` példány ad (`L30-D15`, P2, E19).
- 2026-11-26 — `Q34` lezárva: (a) — a CI az ágens-futás előtt `--preflight`-tal ellenőrzi a bekapcsolt `command`
  példányokat; a mai Sonar- és `notify.py --dry-run`-ellenőrzés helyett (`L30-D2`, P2, P12, E18).
- 2026-11-26 — második átnézés: három új hiány (az önteszt a gép miatt bukhat; a CI nem ellenőrzi előre a példányok
  titkait; az `agent` alágens nem mindenhol futtathat parancsot) és két apróság (a törölt példány titoknevei; a
  `timeout` mező). `Q33` lezárva: (a) — az önteszt a kódot méri, nem a gépet (`L30-D12`, E4); a két apróság
  beírva (`L30-D7`).
- 2026-11-26 — `Q32` lezárva (a Felhasználó: „a), de legyen benne sorszám”): a példány neve `<NN>-<név>`; a sorszám
  a titoknévé is (`JIRA_COMMENT_02_TOKEN`); az alap-példány `01-sonar-local` (`L30-D7`, E17).
- 2026-11-26 — `Q31` lezárva: (a) — a hiányzó beállítás a `plugin.json` `defaults`-ából olvasáskor; alapérték
  nélkül `FAIL_FATAL`, és az `/as-project-setup` csak az új kérdést teszi fel (`L30-D7`, P1, E16).
- 2026-11-26 — `Q30` lezárva: (a) — modell nélkül (a CI shell-lépése) az `mcp` / `agent` példány `SKIPPED`
  üzenettel, a futtató `--no-model`-lel; a beállítás figyelmeztet (`L30-D2`, P2, P12, E15).
- 2026-11-26 — átnézés (a Felhasználó kérésére: „mi az, amire még nem gondoltunk”): négy hiány (vegyes típusok egy
  ponton, modell nélküli futás, plugin-frissítés és régi config, a példánynév szabályai) és két apróság (a `P2` a
  09-es pontokat is szolgálja ki; a három plugin-alágens hu + en). `Q29` lezárva: (a) — szakaszos futás `--resume`-mal
  (`L30-D2`, P2, E14).
- 2026-11-26 — a Felhasználó kérése (`Q28`): a README-k plugin-említései javítva (a „Setting up the Sonar plugin” sor
  törölve), a `plugins.md` teljesen újraírva öt fejezettel — felépítés, telepítés (kód és példány), példányosítás,
  új plugin írása, a gyári pluginok leírása és használata (9.).
- 2026-11-26 — a Felhasználó kérdésére („hol tárolja a plugin a secret-eket?”) a titok helye kimondva; `Q27` lezárva:
  (a), futó sorszámmal — a javasolt név `<PÉLDÁNY>_<NN>_<NÉV>` (`L30-D7`, E13).
- 2026-11-26 — a Felhasználó kérése (`Q26`): az `install-plugin` angol, alapból interaktív (célmappa a `history`-ból,
  a gyári pluginok listája `installed` jelöléssel, a nem telepítettek bepipálhatók, minden platformra telepít),
  `--list` és `--help` kapcsolóval (`L30-D17`, P5, E12).
- 2026-11-26 — a `Q25` folyományaként (a Felhasználó: „a jelenlegi jira … beégetett funkcionalitását vegyük ki”) az
  `alespec-issue.py` Jira-célja is kikerül; a célok `alespec-repo` · `command` · `local` (`L30-D16`, P13, E10).
- 2026-11-26 — `Q24` lezárva (a Felhasználó): az `after` pont `run` pluginjai a fázis zárásakor egyszer, minden
  kimeneten futnak; külön `outcome` mező nincs — „a plugin látni tudja az összes ciklus-artifaktot”; az `out_dir`
  a ciklus mappájába kerül, így a pluginok egymás eredményét is látják (a Jira-példa 2. hiánya is megoldva)
  (`L30-D1`, `D4`, E11).
- 2026-11-26 — a Felhasználó kérésére egy gyári `jira` plugin; a modellen próbálva három hiány: (1) az `after_validate`
  nem ismeri a kimenetet (`Q24`, nyitva), (2) a pluginok nem látják egymás kimenetét, (3) a Jira-írás pontjai a 09-es
  fázisokban vannak. `Q25` lezárva (a Felhasználó: „most vegyük ki: a)”): a `notify.py` és a beépített Jira-küldés
  kivezetése ebben a körben, a 09-es `after` pontokkal és a `webhook` / `jira` gyári pluginnal (`L30-D16`, P12, P13,
  E9, E10).
- 2026-11-26 — pontosítás (a Felhasználó): a példányban nincs effort; a `subagent` kötelező, alapérték nélkül —
  mindenki a három közül választ (`low` / `medium` / `high`) az `/as-project-setup`-ban (`L30-D15`).
- 2026-11-26 — az `agent` konkretizálása egy `acceptance-check` példányon (gyári `agent.md`, a példány configja és
  `instructions.md`-je); kiderült, hogy a példányonkénti `model` / `effort` (`Q19`) nem hat: a platform az alágens
  fájljából olvassa, és a modellnév platformonként más. `Q23` lezárva (a Felhasználó javaslata): három előre telepített
  alágens, `as-plugin-agent-low` / `-medium` / `-high`, a `models.json` saját soraival; a példány `subagent`-je ezekre
  hivatkozik (`L30-D10`, `D15`, P5, E5g).
- 2026-11-26 — `Q22` lezárva: (a) — az `/asdev-create-plugin` egy kör felvétele plugin-szabásra (a plugin kérdései,
  a lista szokásos csomagjai), utána a megszokott validálás, végrehajtás, beolvasztás (`L30-D11`, P8).
- 2026-11-26 — `Q21` lezárva (a Felhasználó): minden plugin gyári — pluginot csak az ale-spec repóban lehet
  létrehozni, az új `/asdev-create-plugin` fejlesztői skillel; az `/as-create-plugin` és az `install-plugin --from`
  elmarad; a projekt saját igénye a `command` / `mcp` / `agent` példánya (`L30-D9`, `D11`, P5, P8, E5g, 9.).
- 2026-11-26 — `Q20` lezárva (a Felhasználó, a felkínáltak helyett): kód és példány szétválik — az `install-plugin`
  csak kódot telepít (configot nem ír, `--as` nincs); az `/as-project-setup` példányosít, beállít, be- és kikapcsol,
  töröl — példányokat, kódot nem; a `sonar-local` alap-példányát a projekt beállítása hozza létre, kérdés nélkül
  (`L30-D1`, `D7`, `D9`, `D10`, `D11`, `D15`, P5, P9, E5, E5c–E5h).
- 2026-11-26 — `Q19` lezárva: (a) — az `agent` is egyetlen gyári plugin, alapból, példány nélkül (`instructions.md`,
  választható `model` / `effort`); a gyári pluginok száma hat; az `/as-create-plugin` csak `command` típusú pluginot
  hoz létre (`L30-D9`, `D10`, `D11`, `D15`, E5g).
- 2026-11-26 — `Q18` lezárva (a Felhasználó javaslata): (a) — az `mcp` egyetlen gyári plugin, alapból telepítve,
  példány nélkül; a példány `install-plugin mcp --as <név>`, `plugin_settings`: `server`, `tool`, `check_tool`,
  `instructions`; az `mcp.json` megszűnik; a gyári pluginok száma öt (`L30-D9`, `D10`, `D15`, E5f).
- 2026-11-26 — a Felhasználó kérésére egy `mcp` plugin konkretizálása egy NotebookLM MCP-szerverből; kiderült,
  hogy a `Q13` `mcp.json`-ja nem elég (a kész szerver a szerződést nem ismeri). `Q17` lezárva: (a) — `mcp.json` +
  `mcp.md`; a példa a `L30-D15`-ben, E5f.
- 2026-11-26 — `Q16` lezárva: (a) — harmadik művelet, `action: check`: a plugin a beállítását és a környezetét
  nézi, a configot nem írja; hívja az `/as-project-setup <plugin>` (a végén) és az önteszt (`L30-D4`, `D9`, `D12`, E5e).
- 2026-11-26 — `Q15` lezárva (a Felhasználó, a felkínáltak helyett): a plugin egészében angol — adatlap, interjú,
  `agent.md`, válasz, riport; nincs `lang/` és `lang` mező; a modell a projekt nyelvén adja tovább; a
  `lang-parity-check` plugin-ága megszűnik (`L30-D15`, `D4`).
- 2026-11-26 — `Q14` lezárva: (a) — a plugin saját beállítása a `config.json` `plugin_settings` kulcsa alatt; a
  keret csak a saját mezőit olvassa; alapérték a `plugin.json` `defaults.plugin_settings`-éből (`L30-D7`, `D15`).
- 2026-11-26 — `Q13` lezárva: (a) — típusonként egy rögzített belépési pont: `run.py`, `mcp.json` (`server`,
  `tool`), `agent.md`; az `mcp` / `agent` pluginnak csak alak-ellenőrzés jut, futó önteszt nem (`L30-D15`).
- 2026-11-26 — a Felhasználó kérésére a plugin fájljainak tisztázása (`plugin.json`, `run.py`, `setup_plugin.md`);
  `Q12` lezárva: (a) — a `plugin.json` kicsi adatlap (`contract`, `name`, `type`, `version`, `description`,
  `defaults`); `entry` és `setup` nincs, a `run.py` és a `setup_plugin.md` rögzített név (`L30-D15`).
- 2026-11-26 — `Q9` lezárva: (a) — egy kör, P1–P11; ágensfuttatásos teszt (`e2e`, T2/T3) nincs, a kör a
  tokenmentes rétegekkel zár (6.1). Minden kérdés lezárva; a következő: validálás.
- 2026-11-26 — `Q11` (új, a Felhasználó kérdéséből) lezárva: (a) — a config a futtatott kód nevét tartalmazza
  (`"plugin": "<név>"`), nem az útját; a keret a futó platform plugin-mappájában keresi (`L30-D1`, `D10`, E5d).
- 2026-11-26 — `Q8` lezárva: (a) — a config `.alespec-plugins/<név>/config.json` (`L30-D7`, `D4`).
- 2026-11-26 — pontosítás (a Felhasználó): az `/as-project-setup` a telepített plugint be- és kikapcsolja és
  beállítja, de nem telepít; telepítés az `install-plugin`-nel, vagy új létrehozása az `/as-create-plugin`-nel
  (`L30-D9`, `D1`, `D14`, E5c).
- 2026-11-26 — `Q7` lezárva: (b) — négy gyári plugin: `sonar-local`, `sonar-remote`, `command` (több példány,
  `--as`), `semgrep` (`owasp-top-ten`); a Felhasználó kérdésére („owasp top 10 scanner?”): az OWASP Top 10 lista, nem
  eszköz — kódszinten a `semgrep`, a függőségeknél a `trivy-fs`, futó példányon az OWASP ZAP; a két utóbbi és a
  `gitleaks` a következő körre (`L30-D10`).
- 2026-11-26 — `Q6` lezárva: nincs átvezetés („nem érdekesek a régi projektek”); a `frissítés` Sonar-tételei
  megszűnnek; MAJOR (`L30-D8`).
- 2026-11-26 — `Q5` lezárva: (b) — a `sonar-remote` alap-scant futtat; a ciklus-projekt törlése és a Community
  szerver PR-elemzése a következő körre (`L30-D13`, `improve-list30-for-nextcycle.md`).
- 2026-11-26 — `Q10` (új, a `Q4`-ből) lezárva: (a) — a gépen és a CI-ben más Sonar: mindkét plugin, mindegyik maga
  dönti el, hol fut (`skip_in_ci` / `only_in_ci`, `CI=true`) (`L30-D13`).
- 2026-11-26 — `Q4` lezárva, és a Sonar két külön plugin lesz (a Felhasználó): `sonar-local` (alapból telepítve) és
  `sonar-remote`; a mód megszűnik; a váltás a plugin cseréje (`install-plugin`), utána `/as-project-setup
  sonar-remote`; a konténer-futtató hiánya és az elérhetetlen szerver a plugin `FAIL_FATAL`-ja (`L30-D13`).
- 2026-11-26 — `Q3` lezárva: (a) `priority` (alap `10`, kisebb előbb), egyezésnél névsor; „lehet prioritása a
  teardown-nak is” → `teardown: [{ point, priority }]` (`L30-D1`, `D2`).
- 2026-11-26 — `Q2` lezárva: (a) — a takarítás ugyanazon a belépési ponton (`action: teardown`), a plugin
  configjában `teardown: [after_validate]`; minden kimeneten fut, egyszer, soha nem állít meg; külön `cycle_close`
  nincs — a Sonar az `after_validate`-en a ciklus kulcsát is törli, újrafutáskor új alap-scan (`L30-D1`, `D4`, E2b).
- 2026-11-26 — új mező a válaszban: `instructions` (a Felhasználó javaslata) a három szabállyal; a `fix_guide`
  megszűnik („fix_guide nem kell”) — `L30-D5`, E3b.
- 2026-11-26 — `Q1` lezárva: egy válasz-szerkezet minden pluginra — `status`, `message`, `items[{id, text}]`,
  `reports[]`; a `severity`, a `location` és a tétel-szintű `fixable` kikerül (a Felhasználó: plugin-specifikus,
  ill. „az egész válasznak van egy státusz”); a plugin saját riportot készíthet (`L30-D5`). Átnézve egy
  képzeletbeli Sonar-, egy adatbázis-indító (`before_validate`) és egy értesítő (`after_validate`) válaszon.
- 2026-11-25 — a Felhasználó kérdésére („hova írod le azokat, amiket a következő körökbe fogunk rakni?”) és
  kérésére: külön fájl, `improve-list30-for-nextcycle.md` (a brainstorm hivatkozásával); az 1.1 erre mutat.
- 2026-11-25 — felvétel: a brainstorm 12 (`improvements/brainstorm/12-sonar-remote-k8s-szerver.md`) döntései és
  tényei a `main` `748461e`-n újramérve (a munkafájl: `improvements/brainstorm/12-sonar-remote-k8s-szerver.md`, gitignore-olt); a k8s-szerver mérése a brainstorm napjáról (2.3). Nyitott: `Q1`–`Q9`.

## 8. Végrehajtási utasítás

1. A végrehajtás csak `Végrehajtásra kész` állapotban, validálás után és a Felhasználó jelére indul
   (`improvement-gate.py can-implement`).
2. Sorrend: P1 → P2 → P3 → P4 → P5 → P6 → P9 → P7 → P12 → P13 → P8 → P10 (a csomagok saját tesztjei a csomaggal együtt) → P11.
3. Csomagonként egy commit (`feat|fix|docs: improve-list30 Pk — …`), a `-tasks.md` pipája; minden commit előtt a
   `framework-development.md` 1. kötelező ellenőrzései; csomagonként a T0 érintett esetei.
4. A kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list30.md`;
   az azonosító a Naplóba; piros futással a kör nem zárható le.
5. Megállás: ha egy mérés ellentmond egy döntésnek; ha egy pont-következmény a mai hurok-garanciák (stabil `id`,
   ismétlés-számláló) gyengítését kérné; ha a quick-flow 445 sor fölé menne.

## 9. Dokumentáció

Mérve: grep a `plugin`, `Kódelemző|Code analyzer`, `plugin: `, `sonar-plugin.md`, `result.json`, `teardown|forget-cycle`,
`Sonar mode in` fogalmakra (2.7); minden sor mindkét nyelven (`docs/hu` + `docs/en`).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `plugins.md` | egész | **teljesen újraírva** (`Q28`, a Felhasználó), öt fő fejezettel: **(1) hogyan épül fel** — a fekete doboz, egy belépési pont (`run.py` / `mcp.md` / `agent.md`), a `plugin.json`, a `setup_plugin.md`, az `input.json` és a `result.json`, a négy státusz, a pontok (`before_` / `validate_scan` / `after_`) és a pont-következmények — **egy ábrán fázisonként szemléletesen, hol vannak a pontok** — a teljes pont-katalógus (`L30-D2`, `Q43`), a fázis lépései közt minden horgony; a mostani körben megvalósított hat kiemelve, a többi „következő kör” jelöléssel; a CI-ben az `after_merge` helye (`Q41`); az érvénytelen és a még nem megvalósított pont üzenete, a pontok `out_dir`-je (`L30-D4` táblája), a három művelet (`run` / `teardown` / `check`), a kompatibilitás; a „hook” szó első előfordulásnál definiálva, elválasztva a `.alespec-hooks/`-tól; **(2) hogyan települ — kód és példány** — a kód az ágens mappájában (`install-plugin`: interaktív, `--list`, `--help`, csak kód, minden platformra), a példány a projekt `.alespec-plugins/<példány>/` mappájában (`config.json`, `plugin_settings`, titok-nevek), a különbség egy ábrán, mi települ alapból; **(3) hogyan példányosítható** — az `/as-project-setup`: új példány egy telepített kódból, beállítás, `check`, bekötés és sorrend, be- és kikapcsolás, törlés, a plugin-fa; egy kódból több példány (két MCP-szerver, két Sonar-futtatás); **(4) hogyan írható új** — a projekt saját igénye példánnyal (`command` / `mcp` / `agent`); új gyári plugin csak az ale-spec repóban, az `/asdev-create-plugin`-nel (kör-felvétel), a szerződés és a minta; **(5) a gyári pluginok** — mind a nyolc (`sonar-local`, `sonar-remote`, `command`, `semgrep`, `mcp`, `agent`, `webhook`, `jira`) egy-egy alfejezetben: mire való, melyik ponton érdemes, a `plugin_settings`, a titkok, egy kész példány-config, és a jellemző hibák teendővel; a `sonar-local` / `sonar-remote` alfejezet veszi át a `sonar-plugin.md` tartalmát (a scanner nyelvenkénti beállítása, a lefedettség, az „új kód”, CI), az `mcp` a NotebookLM-, az `agent` az `acceptance-check`-példával | D1–D17 |
| `sonar-plugin.md` | egész | **megszűnik**; a 10 hivatkozás a `plugins.md` Sonar-horgonyára | D13 |
| `README.md`, `README-HU.md` | minden plugin-, Sonar- és értesítés-említés (EN: `:122`, `:137`, `:142`, `:166`, `:168`, `:174`, `:230`, `:251`, `:266`, `:292`, `:317–319`; a HU ugyanazokon a sorokon) | a „swappable as a plugin” helyett a `validate_scan` pont gyári pluginjai (alapból a `sonar-local`); a `:168` bekezdés: a `plugin_loader` helyett az új betöltő / pont-futtató, „a keret beépített pluginjai (ma a Sonar)” helyett a nyolc gyári plugin, az `install-plugin` és a példány (`/as-project-setup`); az értesítés (`:142`, `:174`, `:251`, `:266`, `:292`): a `notify.py` helyett a 09-es `after` pontok `webhook` / `jira` / `command` példányai; a `:147` (a `CICD -. failure .-> NOTIF` él) és a `:168` „48 Python files” száma a telepített Python-fájlok újraszámolt számára; a dokumentáció-tábla: a **Plugins** sor új leírása (felépítés, kód és példány, példányosítás, új plugin, a gyári pluginok), a `quality-gates.md` sorából „(the Sonar plugin)” ki, a **„Setting up the Sonar plugin” / „A Sonar-plugin beállítása” sor törölve** (`Q28`) | D9, D10, D13, D16, D17 |
| `docs/{hu,en}/README.md` | oldalindex | a `sonar-plugin.md` kikerül | D13 |
| `quality-gates.md` | `## Kódelemzés`, `### A Sonar mint beépített plugin` | a `validate_scan` pont és a DoD; a Sonar-szakasz a `plugins.md`-re mutat | D6, D13 |
| `conventions.md` | a statikus tábla, `## Kódelemzés`, `## Statikus ellenőrzések: a konfiguráció kötése` (`:310`) | a plugin-tartalom megszűnik; a tábla csak `implement` sorokkal (átmenet) | D8 |
| `conventions.md` | `## Review and merge` — a `Notification …` mezők | megszűnnek; az értesítés a `webhook` / `command` plugin példánya | D16 |
| `conventions.md` | `## Ale-spec hibajelentés` (`:289`, `:292–293`) | a `Hibajelentés célja` értékkészletéből a `jira` és a három Jira-mező (`Jira projekt · Jira cím · Jira token`) törölve; a `Hibajelentés parancs` magyarázata a `notify.py` nélkül; Jira-jegy a `command` célon át | D16 |
| `centralized-ci.md` | `:12`, a Sonar a központi CI-ben (`:717–732`), az előellenőrzés | a CI-beli Sonar a `sonar-remote` példány configjából; a `static-checks.py --check` helyett a `plugin-run.py --preflight` (lásd a következő sort) | D13, D2 |
| `centralized-ci.md` | az ágens előtti előellenőrzés | a `--preflight`: minden bekapcsolt `command` példány `check`-je, a hiányzó titok neve a CI-platformon (`Q34`); a CI-ben az `after_merge` a PR körének zárása, a shellből fut `--no-model`-lel: az `mcp` / `agent` példány ott `SKIPPED`, értesítésre `command` / `webhook` példány való; egy beolvasztáshoz kötött példány `skip_in_ci`-vel (`Q30`, `Q41`) | D2, D16 |
| `centralized-ci.md`, `quality-gates.md`, `troubleshooting.md` | az értesítés (`notify.py`, `Notification channel`) | a 09-es `after` pontok és a `webhook` / `jira` plugin | D16 |
| `concepts.md` (`:37` „Nem jegykezelő”), `alespec-sdlc.md` (`:294` „A Jira és a jegykezelés”) | a Jira-kapcsolat | a `jira` gyári plugin (olvasás, komment, státusz-váltás) a validate és a 09-es `after` pontokon; a `/as-report-alespec-issue` Jira-célja megszűnt | D16 |
| `self-healing-loops.md` | a statikus réteg, a tételek | `validate_scan`, `FAIL_FIXABLE`, a tétel `{id, text}`, a plugin riportjai a javítónak | D5, D6 |
| `installation.md` | `:89`, `:120` (a pluginok) | a telepítő alapból a `sonar-local`, az `mcp` és az `agent` kódját, példány nélkül; a három plugin-alágens (`as-plugin-agent-low` / `-medium` / `-high`) és a `models.json` soraik; `install-plugin.sh`/`.ps1` (csak kód; az interaktív mód, a `--list`, a `--help`, `L30-D17`); a nyilvántartás | D9, D15 |
| `upgrade.md` | `:22` és az új formátum | kimondva: a régi plugin-beállítás nem vezetődik át, a projektet újra kell beállítani | D8 |
| `troubleshooting.md` | a plugin-tünetek (`:19`) | az új hibák (belső import, önteszt, érvénytelen válasz, sorrend) | D5, D12 |
| `skills-and-agents.md` | skill-index, agent-index | az `as-test-runner` sora; `/as-create-plugin` **nincs** (`Q21`); `:11` (`/as-project-setup`): a szakasz-szavak (`notification`, `code-analysis` nélkül) és a plugin-kezelés, a hibajelentés céljai `jira` nélkül; `:19` (`/as-validate`): a három validate-pont és az `out_dir`; `:59–60` (`as-implement-fixer`, `as-review-fixer`): a javító bemenete (tételek, `instructions`, `reports`), `fixer` nélkül; az agent-index három új sora (`as-plugin-agent-low` / `-medium` / `-high`, „Hívja” oszloppal) | D5, D6, D11, D15, D16 |
| `full-flow.md`, `process-diagram.md`, `alespec-sdlc.md`, `cycle-artifacts.md` | a validate lépései, a kör mappája | a három pont; `plugins/<pont>/<példány>/result.json`; a `cycle-artifacts.md`-ben a három új mappa (`merge-deploy-test/`, `create-pr/`, `merge/` — `plugins/<példány>/`, `Q38`), kimondva: a dev-teszt bizonyítéka a `dev-test/`-ben, a fázis pluginjaié a `merge-deploy-test/`-ben (`Q42`) | D2, D4, D5 |
| `full-flow.md` (`:141`), `alespec-sdlc.md` (`:273`), `self-healing-loops.md` (`:245`) | az értesítés említései | az értesítés: ha a projekt beállította, a 09-es `after` pontok `webhook` / `command` példánya | D16 |
| `existing-project.md` | egy említés | ellenőrizve, szükség szerint igazítva | — |
| `model-selection.md` | az alágensek és a szintek; `:29` | `:29`: „a kódelemzőt a `static-checks.py` futtatja” helyett a pont-futtató; a három plugin-alágens (`as-plugin-agent-low` / `-medium` / `-high`), a `models.json` soraik, és hogy egy `agent` példány a `subagent` mezővel választ közülük (`Q23`) | D15 |
| `ale-spec-directory-structure.md` | a `plugins/`, `.alespec-plugins/`, a `conventions.md` szakaszai; a scriptek táblája | az új helyek és a config; a `notify.py` sora (`:190`) törölve; a `secrets_env.py` hívói (`:167`: a `notify.py` és a Sonar-hookok helyett az `alespec_plugin.py`); a `doc_parsers.py` leírása (`:147`: a `Notification channel`, az `Issue target`, a `## Code analysis` és a két Sonar-mező nélkül); új sorok: `install-plugin.sh` / `.ps1`, `alespec_plugin.py`, `plugin-run.py`, a plugin-alágensek; a `plugin_loader.py` és a `static-checks.py` új szerepe | D7–D10, D12, D16, D17 |
| `improvements/framework-development.md` | 5. (a fejlesztői skillek: a „hét” szám, a tábla, az ábra), 6.6 (a végigfutás próba-pluginja), 6.7 | nyolc skill, a tábla új sora és az ábra; ha a próba-plugin útja változik, átírva; új gyári plugin felvétele: `/asdev-create-plugin` (`Q22`) | P10, P8 |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota”, a `7/d` (a kapu-konfiguráció a `conventions.md`-ből), az asdev skillek listája, a script-tábla (`:155` `plugin_loader.py`, `:169` `static-checks.py`, `:184` `ci-run-review-merge.sh`, `:188` `notify.py`, `:189` `secrets_env.py`, `:191` `roadmap-close.py`), `:44`, `:245` (a statikus réteg) | a kör összefoglalója; a `7/d` a plugin configra is; az `/asdev-create-plugin`; a script-tábla az új és megszűnt scriptekkel | mind, D11 |
| `improvements/README.md` (`:16–17`, `:30` „A hét skill”, a skill-tábla), `improvements/improvement-prompts/asdev-common.md` (3. sor, „a hét”) | a fejlesztői skillek száma és listája | nyolc skill, az `/asdev-create-plugin` sora | D11 |
| a többi `docs/` oldal | — | mérve: nincs találat a fenti fogalmakra | — |
