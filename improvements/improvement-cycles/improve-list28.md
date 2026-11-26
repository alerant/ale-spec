# `list28` — Fekete doboz pluginok a validate három pontján, külön plugin-telepítővel; a Sonar az első gyári plugin (alapból `local`, `remote`-ra állítható)

> **Állapot:** `Specifikáció alatt` (2026-11-26) — minden kérdés lezárva; validálásra vár
> **Branch:** `improve-list28`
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
> fekete doboz dolgot, és visszatér”*; a 9 pontos összefoglaló (3. Döntések, `L28-D1`–`D14`).
> Kiinduló `main`: `748461e`.

## 1. A kör hatóköre

**Benne van:**

- a plugin-modell újraírása: fekete doboz, egy belépési pont, egyezményes bemenet (`input.json`) és válasz
  (`result.json`), három típus (`command`, `mcp`, `agent`) — `L28-D1`–`D6`;
- a pont-modell: minden fázisra `before_<fázis>` / `after_<fázis>`, a validate-ben ezen felül `validate_scan`;
  **megvalósítva csak a három validate-pont** — `L28-D2`;
- a bekötés és a beállítás a plugin saját config-fájljában (`.alespec-plugins/<név>/…`); a `conventions.md`-ből
  minden plugin-tartalom kikerül (a statikus tábla plugin- és `validate`-sorai, a `## Kódelemzés`, a Sonar-szakasz)
  — `L28-D7`, `D8`;
- telepítés: új `install-plugin.sh` / `install-plugin.ps1`; „telepítve” = az ágens plugin-mappájában van; az
  `install.sh` alapból a `sonar-local`-t telepíti — `L28-D9`;
- 5–6 gyári plugin a repóban, alapból csak a `sonar-local` települ — `L28-D10`;
- új skill: `/as-create-plugin` (saját plugin) — `L28-D11`;
- kompatibilitás: verziózott szerződés, nyilvános segédmodul (`alespec_plugin.py`), belső import tilos, önteszt
  telepítéskor és keret-frissítéskor — `L28-D12`;
- a Sonar két külön gyári plugin lesz: `sonar-local` (a keret konténere, alapból telepítve) és `sonar-remote`
  (egy meglévő szerver: útvonal-előtag, token); a váltás a plugin cseréje — `L28-D13`;
- a plugin-fa kirajzolása — `L28-D14`;
- a dokumentáció: a `sonar-plugin.md` megszűnik, a `plugins.md` alfejezete lesz; „gyári `command` plugin” szóhasználat;
  a „hook” szó marad, definiálva — 9.

**Nincs benne:**

- a többi fázis `before_` / `after_` pontja (köztük az `after_implement`; az `implement` fázisú statikus sorok
  átmenetileg a `conventions.md` táblájában maradnak — `L28-D8`);
- plugin-katalógus, keresés, külön repóból / git-címről telepítés (`--from <git-cím>`);
- a `local` Sonar viselkedésének változása a modellre átíráson túl;
- a `sonar-remote` két gyengesége: a ciklus-projekt törlése a szerveren, a PR-elemzés Community szerveren (`Q5`;
  `improve-list28-for-nextcycle.md`).

### 1.1 Következő körökre

Külön fájlban: `improvements/improvement-cycles/improve-list28-for-nextcycle.md` (benne a brainstorm-munkafájl
hivatkozása). A kérdések lezárásakor ide kerül, ami kimarad.

## 2. A mért állapot (2026-11-25, `main` `748461e`)

### 2.1 A plugin-modell ma (`list27`)

- A séma négy fajtát ismer, egy működik: `KINDS = ("command", "agent", "skill", "tool")`, `SUPPORTED = ("command",)`
  (`prompts/scripts/plugin_loader.py:54–55`); a hookok: `HOOKS = ("check", "setup", "command", "verdict", "teardown",
  "forget-cycle")` (`:56`); a fázisok: `PHASES = ("implement", "validate")` (`:57`); a kódok: `OK, CONFIG, ENV, SKIP =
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
- A keret belső moduljait importálja: `lang_keys` (`fld`, `sec`, `ui`, `doc`; 127 hívás a hookokban), `secrets_env`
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
- Az `as-quick-flow` telepítve legfeljebb 445 sor (`framework-development.md` 1.).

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

- A legtöbb találat (hu, sorok): `sonar-plugin.md` 115, `plugins.md` 71, `centralized-ci.md` 57, `quality-gates.md` 28,
  `ale-spec-directory-structure.md` 26, `self-healing-loops.md` 15, `README-HU.md` 11, `conventions.md` 9,
  `skills-and-agents.md` 7, `full-flow.md` 7, `installation.md` 6, `upgrade.md` 5, `troubleshooting.md` 5,
  `process-diagram.md` 5, `README.md` (docs) 3, `cycle-artifacts.md` 2, `alespec-sdlc.md` 2, `model-selection.md` 1,
  `existing-project.md` 1 — az `en` fa ugyanígy.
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

- **Méret.** A kör a plugin-szerződést, a validate fázist, a `00`-t, a telepítőt, egy új skillt, 5–6 plugint és
  ~20 doksi-oldalt érint mindkét nyelven. → `Q9`: egy kör marad (a Felhasználó, 2026-11-26).
- **`mcp` / `agent` típus futtatása.** A script nem hívhatja; a fázis promptjának kell a modellel meghívatnia, és a
  választ a script ellenőrzi — egy új, prompt és script közti átadás (`7/r`: a hívó szó szerint ad át).
- **A régi projektek.** A `conventions.md` plugin-tartalma megszűnik; átvezetés nincs (`Q6`) — a régi projektet újra
  kell beállítani.
- **A `validate_scan` hurok-garanciái** (stabil `id`, ismétlés-számláló, `7/l`–`7/n`) nem gyengülhetnek.

## 3. Döntések

**`L28-D1` — A plugin fekete doboz, egy belépési ponttal.** A plugin egy futtatható egység, amely egy bemenetet kap,
lefut, és egy választ ír; a keret a belsejébe nem lát. A mai hat hook és a keret által futtatott parancs megszűnik
(`plugin_loader.py:56`, `static-checks.py:485–530`). *Forrás: a Felhasználó, 2026-11-25 („mindig egy belépési pont
van, egy fekete doboz a plugin”).*

**A takarítás ugyanazon a belépési ponton megy** (`Q2`). Az `input.json` egy `action` mezőt kap: `run` (a bekötött
ponton futás) vagy `teardown` (takarítás). A plugin a configjában mondja meg, hol kér takarítást:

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
  példányban áll. Mindig ott van, az `install-plugin` írja (példánynév nélkül is: `"plugin": "sonar-local"`); egy
  példány (`--as lint`) configjában `"plugin": "command"`. Ha a kód a futó platformon hiányzik, a plugin `FAIL_FATAL`
  („a kód hiányzik: `install-plugin command --as lint`”). A config és a kód kapcsolata így nem a mappanév egyezése.
- **`teardown: after_validate`** — a validálás végén, **egyszer**, a keret `action: "teardown"`, `point.anchor:
  "after"` bemenettel hívja a plugint. **A validálás minden kimenetén fut** — a `PASS`-on és minden megálláson is
  (a mai `--teardown` helye, `prompts/shared-hu/validate-steps.md:93`) —, az `after_validate` `run` pluginjai után;
  a `run` pluginok a megállás ágán nem futnak, a `teardown` igen.
- **A Sonar itt mindent lebont, amit a validáláshoz létrehozott:** leállítja a saját `local` konténerét, és törli a
  ciklus `<kulcs>-cycle-NN` projektjét. **Külön `cycle_close` nincs** — a mai `--forget-cycle` (a ciklus lezárásakor
  és átszámozásakor, `prompts/scripts/roadmap-close.py:27–35`, `cycle-renumber.py:399`) és a Sonar `forget-cycle`
  hookja megszűnik. **Következmény:** ha a validálás ugyanabban a ciklusban újra fut (például a PR köre a fejlesztő
  gépén), a Sonar az alap-scant újra lefuttatja (néhány perc).
- **Egy takarítás soha nem állít meg semmit.** A válasza ugyanaz a szerkezet (`L28-D5`); a `FAIL_FIXABLE` /
  `FAIL_FATAL` egy figyelmeztető sor a riportban és a kimenetben, az `instructions`-szel együtt.
- **A takarítás csak azt bontja le, amit a plugin maga hozott létre** (a mai szabály: a keret a címke nélküli
  Sonar-konténerhez nem nyúl).
- A `teardown` értéke ebben a körben: `after_validate`; a többi fázis `after_<fázis>` pontja a pontokkal együtt jön
  (`improve-list28-for-nextcycle.md`).

*Forrás: a Felhasználó, 2026-11-26 („legyen az a), de jobban fejtsük ki … valahogy így kéne a plugin config-ban:
teardown = after_validate”; „de kell külön cycle_close is?”; „az after_validate csak egyszer fut le”).*

**`L28-D2` — Pontok.** A modell minden fázisra két pontot ismer: `before_<fázis>` (a fázis elején) és
`after_<fázis>` (a záró commit előtt); a validate-ben ezen felül `validate_scan` (a mai statikus réteg helye, a gyors
és a nehéz tesztek között, a javító hurkon belül). **Ebben a körben csak a `before_validate`, a `validate_scan` és az
`after_validate` készül el.** Egy ponton tetszőleges számú plugin fut, sorrendben: **a `priority` szám** a plugin configjában (a kisebb előbb,
alapértéke `10`), egyenlő számnál a plugin nevének ábécésorrendje (`Q3`). **A takarításnak is van saját
prioritása** (`teardown: [{ point, priority }]`), ugyanezzel a szabállyal; a pont takarításai a `run` pluginjai
után futnak.
*Forrás: a Felhasználó, 2026-11-25.*

**`L28-D3` — Típusok: `command`, `mcp`, `agent`; a típus azt jelenti, ki futtatja.** `command`: a keret scriptje
indítja, a belépési pont **kötelezően Python-fájl**, ugyanazzal a Pythonnal (`plugin_loader.py:276` mintájára);
a rendszerfüggő viselkedés (`podman`/`docker`, útvonalak) a pluginé. `mcp`: egy MCP-szerver eszköze; `agent`: egy
alágens a plugin feladat-leírásával — mindkettőt a modell hívja a munkamenetből (2.4: a script nem éri el), a választ
a script ellenőrzi. A régi `skill` és `tool` fajta megszűnik; a mappa-szintű fajta (`plugins/<fajta>/<név>/`) helyett
a típus a `plugin.json` mezője. *Forrás: a Felhasználó, 2026-11-25 („ok”, „legyen kötelezően python”).*

**`L28-D4` — A bemenet: `input.json`, a keret írja.** Egy szerződés minden típusnak:

```json
{
  "contract": 1,
  "plugin": { "name": "<név>", "type": "command | mcp | agent", "version": "<verzió>" },
  "point":  { "phase": "validate", "anchor": "before | validate_scan | after" },
  "action": "run | teardown",
  "lang":   "hu | en",
  "project_root": "<abszolút út>",
  "out_dir":      "<abszolút út>",
  "cycle": {
    "id": "cycle-NN", "dir": "specs/cycle-NN-<név>",
    "base_commit": "<a ciklus kiinduló commitja>", "head_commit": "<a mostani commit>",
    "round": { "number": 2, "dir": "<a kör mappája>" }
  }
}
```

A `cycle.round` csak a `validate_scan`-ben áll. Átadás: `command` → az `AS_INPUT` környezeti változó az útját adja;
`mcp` → a hívás argumentuma; `agent` → a feladat szövegében. Rögzített nevek, nem mezők: a válasz
`<out_dir>/result.json`, a config `.alespec-plugins/<név>/config.json` (`Q8`). **Kimaradt, mérlegelve:** a plugin
config-tartalma (a plugin maga olvassa), a futás helye (`local`/`ci` — a plugin a környezetéből tudja), a rendszer
(a Python-plugin maga megállapítja), a változott fájlok (a `base_commit`/`head_commit`-ből számolható), az előző kör
válasza (a körök közti követés a kereté). *Forrás: a Felhasználó, 2026-11-25 (pontonként).*

**`L28-D5` — A válasz: `<out_dir>/result.json`, a plugin írja — egy szerkezet minden pluginra.**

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

**`L28-D6` — A következményt a pont adja, nem a plugin.**

| pont | `PASS` / `SKIPPED` | `FAIL_FIXABLE` | `FAIL_FATAL` |
|---|---|---|---|
| `before_validate` | tovább | megállás: a validálás nem indul, ember dönt | ugyanaz |
| `validate_scan` | tovább | a validate önjavító hurka javítja (a javítót a pont választja; a mai hurok-garanciák — stabil `id`, ismétlés-számláló — változatlanok) | a validálás megáll, ember dönt |
| `after_validate` | lezárás | megállás: a validálás nem zárul `PASS`-szal, ember dönt | ugyanaz |

A DoD: „a `validate_scan` minden pluginja `PASS` vagy `SKIPPED`” (a mai „a kódelemző is átment” helyett).
*Forrás: a Felhasználó, 2026-11-25 („a) ” — önjavítás csak a `validate_scan`-ben).*

**`L28-D7` — A bekötés és a beállítás a plugin saját config-fájljában.** Helye `.alespec-plugins/<név>/` (projekt-
tulajdon, követett, a platformok közt közös; a telepítő soha nem írja felül, az eltávolítás meghagyja —
`PROJECT_KEPT`). Benne: a bekötés (pont[ok], sorrend) és a plugin saját beállítása. A titok továbbra is a
`.alespec-secrets/`-ben, a segédmodul adja. A fájl: `config.json` (`Q8`) — a standard könyvtár olvassa, a bemenettel és a válasszal egy formátum; megjegyzés
nem írható bele, a beállítást az `/as-project-setup <plugin>` írja. *Forrás: a Felhasználó, 2026-11-25 (5., 6. pont);
2026-11-26 (`Q8`: „lehet a)”).*

**`L28-D8` — A `conventions.md`-ben a pluginokról semmi.** Megszűnik: a statikus tábla `plugin:` sorai és minden
`validate` fázisú sora (egy egyszerű parancs — lint, `npm audit` — egy gyári `command` plugin egy példánya lesz,
`Q7`), a `## Kódelemzés` szakasz (`cv_code_analysis`, `f_code_analyzer`, `conventions-check.py:99–142`) és a plugin
saját szakasza (`texts.conventions_section`; a Sonaré). **Átmenet:** a tábla `implement` fázisú sorai maradnak, és a
`06` / `small-change` / `quick-flow` / javító ugyanúgy futtatja őket, amíg az `after_implement` el nem készül.
**Régi projektek átvezetése nincs** (`Q6`, a Felhasználó: „nem érdekesek a régi projektek”): sem a telepítő, sem a
`frissítés` nem vezeti át a régi plugin-sorokat, a `## Kódelemzés`-t, a Sonar-szakaszt, a `SONAR_MODE`-ot és a régi
alakú saját pluginokat; a mai `frissítés` Sonar- és kódelemző-tételei (a 3-as és a 6-os formátum,
`conventions-check.py:228–240`, `prompts/skills-hu/00-project-setup.md:184, 190`) megszűnnek. A kiadás MAJOR. *Forrás: a Felhasználó, 2026-11-25 (6. pont, „legyen az a)”).*

**`L28-D9` — Telepítés: `install-plugin.sh` / `install-plugin.ps1`; „telepítve” = az ágens plugin-mappájában van.**
- `install-plugin <név>` (gyári, az ale-spec repó `prompts/plugins/<név>/`-éből), `--from <mappa>` (saját),
  `--uninstall <név>`; kód a platform plugin-mappájába (`<platform-scripts-mappa>/plugins/<név>/`), és ha még nincs,
  alap config a `.alespec-plugins/<név>/`-be; ellenőrzés és önteszt (`L28-D12`) — bukásnál nem telepít.
- A telepítő (`install.sh`/`.ps1`) **nem** másol minden gyári plugint (ma: `copy_plugins`, `install-helper.py:291–310`);
  alapból a `sonar-local`-t telepíti (`install-plugin sonar-local`).
- Az `alespec-install.json` nyilvántartja a telepített pluginokat (név, forrás: gyári vagy `--from` út, verzió); az
  újratelepítés ezeket frissíti, nem törli; a `--from` forrásúakat a forrásból.
- **Az `/as-project-setup` a telepített pluginokkal két dolgot tud:** be- és kikapcsolja őket (`enabled: true |
  false` a configban), és beállítja őket (a `setup_plugin.md` kérdéseivel, `/as-project-setup <plugin>`). **Új
  plugint nem telepít, és nem távolít el.** Új plugin kétféleképpen kerül a projektbe: gyáriból az
  `install-plugin`-nel, vagy újonnan létrehozva az `/as-create-plugin`-nel (amely a végén szintén az
  `install-plugin --from`-ot hívja, `L28-D11`). A kikapcsolt plugin egyik pontján sem fut (a takarítása sem); a
  plugin-fában „kikapcsolva” jelöléssel látszik.
*Forrás: a Felhasználó, 2026-11-25 („Jó így?” → „igen, szuper”, a négy feltétellel); 2026-11-26 („a project-setup
parancs enable és disable-re tudja állítani a telepített plugint és tudja konfigurálni, de telepíteni nem tud újat.
Telepíteni az alespec install-pluginnel lehet. Vagy létre lehet hozni újat”).*

**`L28-D10` — Gyári pluginok: négy, a repóban; alapból csak a `sonar-local` települ** (`validate_scan`) (`Q7`).

| plugin | mit csinál | `FAIL_FIXABLE`, ha |
|---|---|---|
| `sonar-local` | kódelemzés a keret konténerében (`L28-D13`) | a Quality Gate bukik / blokkoló találat |
| `sonar-remote` | kódelemzés egy meglévő szerveren (`L28-D13`) | ugyanaz |
| `command` | **általános:** egy parancssor a configjából (lint, típus-ellenőrzés, a projekt saját scriptje); kilépő kód 0 → `PASS`, más → `FAIL_FIXABLE` egy tétellel, a kimenet a riportban | a parancs nem 0-val tér vissza |
| `semgrep` | kódszintű biztonsági elemzés konténerből, alapból az `owasp-top-ten` szabálykészlettel; a SARIF-kimenetből tételek | a küszöb fölötti találat (a küszöb a configban) |

- **Több példány:** egy gyári plugin egy projektben többször is telepíthető, példánynévvel: `install-plugin command
  --as lint`. A példány configja `.alespec-plugins/<példány>/`, benne `"plugin": "command"` (`L28-D1`, `Q11`), a plugin-fában `lint (command)`, az `input.json`
  `plugin.name` mezője a példány neve. A mai egyszerű `validate` sorok (`lint`, `npm audit`) helye a `command` egy-egy
  példánya.
- A mai beépített ítéletek (`builtin:exit-code`, `builtin:sarif`, `plugin_loader.py:22, 196, 402–465`) megszűnnek: a
  feladatukat a `command`, illetve a SARIF-ot adó plugin (`semgrep`) a saját kódjával végzi.
- A következő körre (`improve-list28-for-nextcycle.md`): `gitleaks`, `trivy-fs`, OWASP ZAP (DAST, futó példány ellen). A lista:
`Q7`. Forrás-hely: `prompts/plugins/<név>/` (a fajta-szint megszűnik, `L28-D3`). *Forrás: a Felhasználó, 2026-11-25.*

**`L28-D11` — Új skill: `/as-create-plugin`.** Saját („nem gyári”) plugin: a forrást a `.alespec-plugins/<név>/src/`-be
írja mintából (`plugin.json`, `run.py`, `setup_plugin.md`), a felhasználóval kitöltve, lefuttatja az öntesztet, és
`install-plugin --from .alespec-plugins/<név>/src`-vel telepíti. Mindkét nyelven, `descriptions.json`,
`argument-hints.json`, `skills-and-agents.md`. *Forrás: a Felhasználó, 2026-11-25.*

**`L28-D12` — Kompatibilitás.** (1) Verziózott szerződés (`contract: 1`) és JSON-séma az `input.json`-hoz és a
`result.json`-hoz, a keret szállítja. (2) A plugin a keretből **csak** a nyilvános `alespec_plugin.py`-t importálhatja
(a bemenet beolvasása, a válasz írása, a config és a titok olvasása, a nyelv); az `install-plugin` elutasítja a belső
importot, a sorral. (3) Önteszt: telepítéskor és keret-frissítéskor a plugin egy minta `input.json`-nal lefut, a
válasz a sémához mérve; a régebbi szerződésre készült plugint a telepítés kimondja, nem tűri csendben. (4) A gyári
pluginok is így készülnek. *Forrás: a Felhasználó, 2026-11-25 („ok” — kötelező).*

**`L28-D13` — A Sonar két külön gyári plugin: `sonar-local` és `sonar-remote`.** Nem egy plugin két móddal: a mód
megszűnik (a `conventions.md` `Sonar mode in cycle` / `Sonar mode in CI` mezője, a `.alespec-env/sonar.env`
`SONAR_MODE`-ja és a `none` érték is).

- **`sonar-local`** — a keret saját konténere (`ale-spec.managed=local` címke, `127.0.0.1:<port>`, token nélkül, az
  alap-scannel, `-Dsonar.scm.disabled=true`, rögzített `sonar.projectVersion`); `run: validate_scan`,
  `teardown: after_validate` (a konténer leállítása és a ciklus kulcsának törlése, `L28-D1`). **Ezt telepíti alapból
  a telepítő** (`install-plugin sonar-local`: szabad port 9100–9399, konténer- és kötetnév a configba).
- **`sonar-remote`** — egy meglévő szerver (céges SonarQube, SonarCloud, a k8s-szerver): a cím (séma, host, port,
  útvonal-előtag — a k8s-hez `/sonar`), a projekt-kulcs, a szervezet, a token a `.alespec-secrets/`-ből;
  `run: validate_scan`; nem indít és nem bont le semmit.
- **A váltás `local` → `remote` a plugin cseréje:** `install-plugin --uninstall sonar-local`, `install-plugin
  sonar-remote`, majd `/as-project-setup sonar-remote` (a `setup_plugin.md` kérdései: cím, kulcs, token helye). Az
  `/as-project-setup` plugint nem ad hozzá és nem cserél (`L28-D9`).
- **A hibák a plugin belügyei:** nincs `podman`/`docker` → a `sonar-local` `FAIL_FATAL`, az `instructions` megmondja
  a teendőt (telepítés, vagy a `sonar-remote`); a szerver nem érhető el / `401` → a `sonar-remote` `FAIL_FATAL`.
- Mindkettő egy `run.py`, saját `lang/`, a beállítás a saját configjában, a titok a segédmodulon át; a keret belső
  moduljai (`lang_keys`, `secrets_env`, `plugin_loader`, `doc_parsers`) nélkül. A közös rész (a scanner parancsának
  kitöltése, a Quality Gate és a találatok lekérdezése, a riport) mindkettőben önállóan áll — egymást nem
  importálhatják (`L28-D12`).
- **A gép és a központi CI** (`Q10`): mindkét plugin telepítve lehet, és **mindegyik maga dönti el, hol fut** — a
  configjában `"skip_in_ci": true` (`sonar-local`) / `"only_in_ci": true` (`sonar-remote`); a plugin a futtató
  környezetből (`CI=true`) tudja, hol van, és ha nem neki szól, `SKIPPED`-et ad, az okkal. A keret nem tud róla (az
  `input.json`-ban nincs futás-hely, `L28-D4`). A mai céges eset (a gépen `local`, a CI-ben `remote` PR-elemzéssel,
  `docs/hu/centralized-ci.md:12, 158`) így megmarad; a `sonar-remote` a CI-ben a PR-elemzés kapcsolóit és a CI
  változóit (`SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION`, `SONAR_TOKEN`) maga kezeli.
- **A `sonar-remote` alap-scant futtat** (`Q5`): a ciklus első elemzése előtt a `cycle.base_commit`-ból, egy önálló
  helyi klónban, ugyanúgy, mint a `sonar-local` — így az első kör új-kód feltételei sem üresek (2.3). A ciklus-projekt
  törlése a szerveren és a Community szerver PR-elemzése a következő körre marad (`improve-list28-for-nextcycle.md`).

*Forrás: a Felhasználó, 2026-11-26 („A local sonar egy külön plugin fajta, a remote sonar meg egy másik … ha nincs
podman, az fatal hiba a local pluginben, ha meg nem éri el a remote sonart, az meg fatal a remote pluginben. De ez a
plugin belügye amúgy”).*

**`L28-D14` — A plugin-fa.** Egy parancs (az `/as-project-setup` és a betöltő `list`-je) kirajzolja: fázis → pont →
pluginok sorrendben, típussal; a kikapcsolt plugin „kikapcsolva” jelöléssel:

```
VALIDATE
  before:        —
  validate_scan: 1. sonar-local (command)
  after:         —
```

*Forrás: a Felhasználó, 2026-11-25 (7. pont).*

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| `Q1` | A tétel mezői: kötelező `id`, `title`, `fixable`; választható `location`; kikerül a `severity` és az `evidence`; a `report` választható? (javaslat, a brainstorm végén megerősítés nélkül) | lezárva (2026-11-26) | a tétel `{id, text}`; a javíthatóság a válasz `status`-áé; a plugin saját riportjai a `reports`-ban → `L28-D5`, E1, E3 |
| `Q2` | Egy belépési pont vs. takarítás: a `local` Sonar konténerének leállítása (a validálás végén) és a ciklus kulcsának törlése (a lezáráskor) — külön belépési pont (`teardown`, `forget-cycle`), vagy ugyanaz a `run` egy `point.anchor` értékkel (`validate.end`, `cycle.close`)? | lezárva (2026-11-26) | (a), ugyanaz a belépési pont, `action: teardown`; a configban `teardown: [after_validate]`; külön `cycle_close` nincs → `L28-D1`, `D4`, E2b |
| `Q3` | A sorrend egy ponton: `priority` szám a plugin configjában (kisebb előbb), egyezésnél névsor? | lezárva (2026-11-26) | (a); a takarításnak is saját prioritása → `L28-D1`, `D2` |
| `Q4` | A `local` Sonar konténer-futtató (`podman`/`docker`) nélkül: mit tegyen az `install-plugin sonar` (és a validálás)? | lezárva (2026-11-26) | a plugin belügye: a `sonar-local` `FAIL_FATAL`-t ad, `instructions`-szel; a Sonar két külön plugin (`sonar-local`, `sonar-remote`) → `L28-D13` |
| `Q5` | A `remote` Sonar gyengeségei (2.3) — ebben a körben-e: az első kör új-kód alapja, a ciklus-projekt törlése, a CI PR-elemzés Community szerveren? | lezárva (2026-11-26) | (b) csak az alap-scan; a másik kettő a következő körre → `L28-D13`, E6, `improve-list28-for-nextcycle.md` |
| `Q6` | A régi projektek átvezetése (a `conventions.md` plugin-tartalma → plugin-configok, a régi `.alespec-plugins/<fajta>/<név>/` saját pluginok): a pontos út a `frissítés`-ben | lezárva (2026-11-26) | nincs átvezetés — „nem érdekesek a régi projektek”; a mai `frissítés` Sonar-tételei megszűnnek → `L28-D8` |
| `Q7` | A gyári pluginok listája (5–6): `sonar-local`, `sonar-remote` + javaslat: `semgrep`, `gitleaks`, függőség-szkenner (`osv-scanner` / `trivy fs`), általános `command` (egy parancssor kilépő kóddal), `sarif`-olvasó | lezárva (2026-11-26) | (b) négy: `sonar-local`, `sonar-remote`, `command` (több példány, `--as`), `semgrep` (`owasp-top-ten`); `gitleaks`, `trivy-fs`, OWASP ZAP a következő körre → `L28-D10` |
| `Q8` | A config-fájl formátuma: a keret csak standard könyvtárat használ, Python 3.9-től (2.4) — YAML-hoz külső csomag kellene; `config.json`? | lezárva (2026-11-26) | (a) `config.json` → `L28-D7` |
| `Q10` | (a `Q4`-ből) A gép és a központi CI: más Sonar a gépen és a CI-ben — mindkét plugin, és mindegyik maga dönti el, hol fut; vagy egy projektben egy Sonar; vagy a CI kimarad a körből? | lezárva (2026-11-26) | (a), a plugin belügye (`skip_in_ci` / `only_in_ci`) → `L28-D13` |
| `Q11` | (a Felhasználó kérdéséből) A config honnan tudja, melyik kódot futtatja — a kód a platform plugin-mappájában, a config a `.alespec-plugins/`-ben; a név, az út, vagy semmi (a mappanév egyezése)? | lezárva (2026-11-26) | (a) a kód neve: `"plugin": "<név>"` → `L28-D1`, `D10` |
| `Q9` | Egy kör vagy kettő: (A) a modell + validate-pontok + telepítő + Sonar; (B) `/as-create-plugin` + a többi gyári plugin? | lezárva (2026-11-26) | (a) egy kör, P1–P11; ágensfuttatásos teszt nincs → 6.1 |

## 5. Végrehajtási csomagok

A csomagok a kérdések lezárásakor pontosodnak; a sorrend a függőségeket követi.

| csomag | mit | döntések |
|---|---|---|
| **P1** | a szerződés: `input.json` / `result.json` JSON-séma, `contract: 1`; a nyilvános `alespec_plugin.py`; az új `plugin.json` (név, típus, verzió, leírás, belépési pont, `setup_plugin.md`, alapértelmezett pont); a betöltő újraírása (a telepített pluginok a platform plugin-mappájából, a config a `.alespec-plugins/<név>/config.json`-ból, a kód a config `plugin` mezője szerint, a belső-import tilalom, az önteszt); a `product-text-check.py` `RETIRED` a régi fogalmakra | D1, D3–D5, D7, D12 |
| **P2** | a pont-futtató: a három validate-pont (a `static-checks.py` plugin-ága helyett), `command` futtatás időkorláttal; `mcp`/`agent`: a futtató előkészíti a bemenetet és kiírja a modellnek szóló hívást, utána a választ ellenőrzi; a pont-következmények (`L28-D6`); `--check`; a takarítás (`Q2`) | D2, D3, D6 |
| **P3** | a validate bekötése: `07-validate`, `validate-quick-flow`, `validate-steps`, `validate-loop`, `round-log`, a DoD, a javító útválasztása, a CI (`ci-run-review-merge.sh:625, 857–868`), az `as-test-runner`; hu + en | D2, D6 |
| **P4** | a `conventions.md`: a plugin-tartalom megszűnik (`conventions-check.py`, `doc_parsers.py`, a `00` sablonja és kérdései, `lang/*/00-project-setup.md`), az `implement` sorok átmenete; a `frissítés` Sonar- és kódelemző-tételei megszűnnek (átvezetés nincs, `Q6`) | D8 |
| **P5** | a telepítő: `install-plugin.sh` / `.ps1` (`<név>`, `--from`, `--uninstall`), az `alespec-install.json` plugin-nyilvántartása, az `install.sh`/`.ps1` alapból `sonar`, a `copy_plugins` megszűnése; T1/T1′ esetek | D9, D10, D12 |
| **P6** | a Sonar két pluginja: `sonar-local` (alapból telepítve) és `sonar-remote` (`run.py`, `lang/`, config, `setup_plugin.md`; `Q5`); a mai `prompts/plugins/command/sonar/` megszűnik | D13 |
| **P7** | a `command` (több példány: `install-plugin --as`) és a `semgrep` (`owasp-top-ten`, SARIF → tételek) gyári plugin; a `builtin:exit-code` / `builtin:sarif` megszűnése | D10 |
| **P8** | `/as-create-plugin` (hu + en, minta, `descriptions.json`, `argument-hints.json`) | D11 |
| **P9** | az `/as-project-setup`: a plugin-fa, a telepített plugin be- és kikapcsolása (`enabled`) és beállítása (`setup_plugin.md`), sorrend (`Q3`); telepítés és eltávolítás nincs; hu + en | D9, D14 |
| **P10** | a tesztek: a T0 plugin-esetek újraírva (2.6), új esetek (szerződés, séma, belső import, önteszt, a pont-következmények, `install-plugin`); a végigfutás próba-pluginja az új modellen; a referencia-jegyzék | mind |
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
  az öntesztje nem illeszkedik a sémához; az újratelepítés a telepített pluginokat megtartja és frissíti (T0, T1, T1′).
- **E5b** — Egy `command` két példánya (`lint`, `typecheck`) külön configgal, külön sorban fut; a `semgrep` egy beültetett
  `owasp-top-ten` találatra `FAIL_FIXABLE` (T0; a konténer nélküli gépen a `semgrep` `FAIL_FATAL` `instructions`-szel).
- **E5c** — Egy kikapcsolt (`enabled: false`) plugin egyik pontján sem fut, a takarítása sem; a plugin-fában
  „kikapcsolva”; az `/as-project-setup` plugint nem telepít (T0 / a skill szövege).
- **E5d** — A config `plugin` mezője köti a kódhoz: a `lint` példány (`"plugin": "command"`) a `command` kódját
  futtatja; egy hiányzó kódra (másik platformon nem telepített) `FAIL_FATAL`, az `install-plugin` parancsával (T0).
- **E5** — Friss telepítés után a plugin-fa: `validate_scan: 1. sonar-local (command)`; a `conventions.md`-ben nincs
  plugin-tartalom (T0).
- **E6** — A `sonar-local` és a `sonar-remote` (útvonal-előtaggal) célja és kulcsa a saját configjából (a mai
  `static-checks/sonar-*` esetek az új utakon); konténer-futtató nélkül a `sonar-local`, elérhetetlen szerverrel a
  `sonar-remote` `FAIL_FATAL` `instructions`-szel; a `sonar-remote` a ciklus első elemzése előtt alap-scant futtat (T0).
- **E7** — A régi fogalmak söprése: `Kódelemző`, `plugin: `, `Sonar mode in`, `beépített kódelemző`, `sonar-plugin.md`,
  a régi hook-nevek a `docs/`-ban és a promptokban csak kimondott helyen (grep) (P11).
- **E8** — `lang-parity-check.py` (+ `--strict`), `docs-tree-check.py`, `product-text-check.py --check` zöld; a
  telepített `as-quick-flow` ≤ 445 sor mindkét nyelven.

### 6.1 Tesztelés

A kör a tokenmentes rétegekkel zár (`type: auto`): a változás a scriptekben, a telepítőkben és a promptokban él, ezt a
T0 (a scriptek ágai, a telepítési mátrix) és a T1/T1′ (az új `install-plugin` kapcsolói mindkét telepítőn) méri. A
végigfutás (`e2e`) próba-pluginos lépése az új modellre átíródik (P10), de **a kör ágensfuttatásos tesztet nem
futtat** (a Felhasználó, 2026-11-26, `Q9`: „nem kell agentic tesztet futtatni”) — sem a végigfutást (`e2e`, T2), sem
a T3-at; az `mcp` / `agent` típusú plugin hívását a promptok szövege és a T0 esetei (a pont-futtató a hívandó lista
kiírásáig) fedik. Felmentett `skip` nincs.

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list28.md` kimenete:

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list28.md (type: auto)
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

- 2026-11-26 — `Q9` lezárva: (a) — egy kör, P1–P11; ágensfuttatásos teszt (`e2e`, T2/T3) nincs, a kör a
  tokenmentes rétegekkel zár (6.1). Minden kérdés lezárva; a következő: validálás.
- 2026-11-26 — `Q11` (új, a Felhasználó kérdéséből) lezárva: (a) — a config a futtatott kód nevét tartalmazza
  (`"plugin": "<név>"`), nem az útját; a keret a futó platform plugin-mappájában keresi (`L28-D1`, `D10`, E5d).
- 2026-11-26 — `Q8` lezárva: (a) — a config `.alespec-plugins/<név>/config.json` (`L28-D7`, `D4`).
- 2026-11-26 — pontosítás (a Felhasználó): az `/as-project-setup` a telepített plugint be- és kikapcsolja és
  beállítja, de nem telepít; telepítés az `install-plugin`-nel, vagy új létrehozása az `/as-create-plugin`-nel
  (`L28-D9`, `D1`, `D14`, E5c).
- 2026-11-26 — `Q7` lezárva: (b) — négy gyári plugin: `sonar-local`, `sonar-remote`, `command` (több példány,
  `--as`), `semgrep` (`owasp-top-ten`); a Felhasználó kérdésére („owasp top 10 scanner?”): az OWASP Top 10 lista, nem
  eszköz — kódszinten a `semgrep`, a függőségeknél a `trivy-fs`, futó példányon az OWASP ZAP; a két utóbbi és a
  `gitleaks` a következő körre (`L28-D10`).
- 2026-11-26 — `Q6` lezárva: nincs átvezetés („nem érdekesek a régi projektek”); a `frissítés` Sonar-tételei
  megszűnnek; MAJOR (`L28-D8`).
- 2026-11-26 — `Q5` lezárva: (b) — a `sonar-remote` alap-scant futtat; a ciklus-projekt törlése és a Community
  szerver PR-elemzése a következő körre (`L28-D13`, `improve-list28-for-nextcycle.md`).
- 2026-11-26 — `Q10` (új, a `Q4`-ből) lezárva: (a) — a gépen és a CI-ben más Sonar: mindkét plugin, mindegyik maga
  dönti el, hol fut (`skip_in_ci` / `only_in_ci`, `CI=true`) (`L28-D13`).
- 2026-11-26 — `Q4` lezárva, és a Sonar két külön plugin lesz (a Felhasználó): `sonar-local` (alapból telepítve) és
  `sonar-remote`; a mód megszűnik; a váltás a plugin cseréje (`install-plugin`), utána `/as-project-setup
  sonar-remote`; a konténer-futtató hiánya és az elérhetetlen szerver a plugin `FAIL_FATAL`-ja (`L28-D13`).
- 2026-11-26 — `Q3` lezárva: (a) `priority` (alap `10`, kisebb előbb), egyezésnél névsor; „lehet prioritása a
  teardown-nak is” → `teardown: [{ point, priority }]` (`L28-D1`, `D2`).
- 2026-11-26 — `Q2` lezárva: (a) — a takarítás ugyanazon a belépési ponton (`action: teardown`), a plugin
  configjában `teardown: [after_validate]`; minden kimeneten fut, egyszer, soha nem állít meg; külön `cycle_close`
  nincs — a Sonar az `after_validate`-en a ciklus kulcsát is törli, újrafutáskor új alap-scan (`L28-D1`, `D4`, E2b).
- 2026-11-26 — új mező a válaszban: `instructions` (a Felhasználó javaslata) a három szabállyal; a `fix_guide`
  megszűnik („fix_guide nem kell”) — `L28-D5`, E3b.
- 2026-11-26 — `Q1` lezárva: egy válasz-szerkezet minden pluginra — `status`, `message`, `items[{id, text}]`,
  `reports[]`; a `severity`, a `location` és a tétel-szintű `fixable` kikerül (a Felhasználó: plugin-specifikus,
  ill. „az egész válasznak van egy státusz”); a plugin saját riportot készíthet (`L28-D5`). Átnézve egy
  képzeletbeli Sonar-, egy adatbázis-indító (`before_validate`) és egy értesítő (`after_validate`) válaszon.
- 2026-11-25 — a Felhasználó kérdésére („hova írod le azokat, amiket a következő körökbe fogunk rakni?”) és
  kérésére: külön fájl, `improve-list28-for-nextcycle.md` (a brainstorm hivatkozásával); az 1.1 erre mutat.
- 2026-11-25 — felvétel: a brainstorm 12 (`improvements/brainstorm/12-sonar-remote-k8s-szerver.md`) döntései és
  tényei a `main` `748461e`-n újramérve (a munkafájl: `improvements/brainstorm/12-sonar-remote-k8s-szerver.md`, gitignore-olt); a k8s-szerver mérése a brainstorm napjáról (2.3). Nyitott: `Q1`–`Q9`.

## 8. Végrehajtási utasítás

1. A végrehajtás csak `Végrehajtásra kész` állapotban, validálás után és a Felhasználó jelére indul
   (`improvement-gate.py can-implement`).
2. Sorrend: P1 → P2 → P3 → P4 → P5 → P6 → P9 → P7 → P8 → P10 (a csomagok saját tesztjei a csomaggal együtt) → P11.
3. Csomagonként egy commit (`feat|fix|docs: improve-list28 Pk — …`), a `-tasks.md` pipája; minden commit előtt a
   `framework-development.md` 1. kötelező ellenőrzései; csomagonként a T0 érintett esetei.
4. A kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list28.md`;
   az azonosító a Naplóba; piros futással a kör nem zárható le.
5. Megállás: ha egy mérés ellentmond egy döntésnek; ha egy pont-következmény a mai hurok-garanciák (stabil `id`,
   ismétlés-számláló) gyengítését kérné; ha a quick-flow 445 sor fölé menne.

## 9. Dokumentáció

Mérve: grep a `plugin`, `Kódelemző|Code analyzer`, `plugin: `, `sonar-plugin.md`, `result.json`, `teardown|forget-cycle`,
`Sonar mode in` fogalmakra (2.7); minden sor mindkét nyelven (`docs/hu` + `docs/en`).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `plugins.md` | egész | újraírva: a fekete doboz, a pontok, a típusok, az `input.json`, a `result.json`, a pont-következmények, a config, a telepítés (`install-plugin`), a saját plugin (`/as-create-plugin`), a kompatibilitás, a plugin-fa; a „hook” szó első előfordulásnál definiálva, elválasztva a `.alespec-hooks/`-tól; **új alfejezet: a `sonar-local` és a `sonar-remote` gyári plugin** (a `sonar-plugin.md` tartalma, a két pluginra bontva, az új configgal) | D1–D14 |
| `sonar-plugin.md` | egész | **megszűnik**; a 10 hivatkozás a `plugins.md` Sonar-horgonyára | D13 |
| `README.md`, `README-HU.md` | a scriptek / pluginok bekezdése (`:166–168`) | a gyári pluginok, alapból a `sonar-local`; az `install-plugin`; a link | D9, D10 |
| `docs/{hu,en}/README.md` | oldalindex | a `sonar-plugin.md` kikerül | D13 |
| `quality-gates.md` | `## Kódelemzés`, `### A Sonar mint beépített plugin` | a `validate_scan` pont és a DoD; a Sonar-szakasz a `plugins.md`-re mutat | D6, D13 |
| `conventions.md` | a statikus tábla, `## Kódelemzés`, `## Statikus ellenőrzések: a konfiguráció kötése` (`:310`) | a plugin-tartalom megszűnik; a tábla csak `implement` sorokkal (átmenet) | D8 |
| `centralized-ci.md` | `:12`, a Sonar a központi CI-ben (`:717–732`), az előellenőrzés | a CI-beli Sonar a plugin configjából; a `--check` az új pontokra | D13, D2 |
| `self-healing-loops.md` | a statikus réteg, a tételek | `validate_scan`, `FAIL_FIXABLE`, a tétel `{id, text}`, a plugin riportjai a javítónak | D5, D6 |
| `installation.md` | `:89`, `:120` (a pluginok) | a telepítő csak a `sonar-local`-t; `install-plugin.sh`/`.ps1`; a nyilvántartás | D9 |
| `upgrade.md` | `:22` és az új formátum | kimondva: a régi plugin-beállítás nem vezetődik át, a projektet újra kell beállítani | D8 |
| `troubleshooting.md` | a plugin-tünetek (`:19`) | az új hibák (belső import, önteszt, érvénytelen válasz, sorrend) | D5, D12 |
| `skills-and-agents.md` | skill-index | `/as-create-plugin`; az `as-test-runner` sora | D11 |
| `full-flow.md`, `process-diagram.md`, `alespec-sdlc.md`, `cycle-artifacts.md` | a validate lépései, a kör mappája | a három pont; `plugins/<név>/result.json` | D2, D5 |
| `existing-project.md`, `model-selection.md` | egy-egy említés | ellenőrizve, szükség szerint igazítva | — |
| `ale-spec-directory-structure.md` | a `plugins/`, `.alespec-plugins/`, a `conventions.md` szakaszai | az új helyek és a config | D7–D10 |
| `improvements/framework-development.md` | 6.6 (a végigfutás próba-pluginja), 6.7 | ha a próba-plugin útja változik, átírva | P10 |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota”, a `7/d` (a kapu-konfiguráció a `conventions.md`-ből) | a kör összefoglalója; a `7/d` a plugin configra is | mind |
| a többi `docs/` oldal | — | mérve: nincs találat a fenti fogalmakra | — |
