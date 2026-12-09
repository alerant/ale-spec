# `list36` — `./alespec`: a projekt-beállítás és a plugin-kezelés scriptből, a modell csak ott, ahol ítélet kell

> **Állapot:** `Master merge kész` (2026-12-09) — a `./alespec` parancssor és a plugin-kezelés a `main`-ben; kiadás nélkül
> **Branch:** `improve-list36`
>
> **A cél** (a Felhasználó, 2026-12-07, a 17-es ötletelés): a `/as-project-setup` ma modell-vezérelt skill;
> *„hogy determinisztikus legyen olcsó eszközökön is, kevesebb hiba, gyorsabb futás”*. A döntések az
> ötletelésből: *„lehet modell használat de minimális”*; *„egy script”* — a belépési pont a `./alespec`
> (+ `alespec.ps1`); *„hívjon modellt, amennyit csak kell, … olyan modellt, ami van telepítve ágensként”*, de
> *„ne legyen a script csillaghajó”*; *„az as-project-setup-ból kikerül a plugin kezelés”*; a javasolt
> felosztás (egy motor, a skill vékony közvetítő): *„ok, legyen amit javasolsz”*; a további parancsok: *„az 1. és a
> 2. is tetszik, mind kettő jöhet”*; a kör-vágás: *„egy kör az egész”*.
>
> Kiindulás: `main` `d61e1d9`. A forrás: `improvements/brainstorm/17-projekt-setup-scriptbol.md` (gitignored
> munkafájl; a tényeit a felvételkor a mai `main`-en újramértem — 2.).

## 1. A kör hatóköre

**Benne:**

- **A `./alespec` belépési pont** a projekt gyökerében (`alespec` bash: Linux, macOS, Git Bash; `alespec.ps1`:
  Windows), vékony burok; a logika egy Python-modulban a platform-scripts mappában (`alespec_cli.py`), a meglévő
  scripteket hívja, nem duplikálja.
- **A plugin-motor:** a 14 gyári plugin `setup_plugin.md` interjúja helyett gépi kérdés-séma (`setup.json`) és a
  szövegei két nyelven; `./alespec plugin list|setup|update|check|enable|disable|rename|delete`, interaktívan (TTY) és
  nem-interaktívan (`--answers <fájl>`, `--set kulcs=érték`, `--yes`); ahol ítélet kell (az `mcp` / `agent`
  `instructions.md`-je, az eszközlista, a szabad szöveges kérés), nem interaktív (háttérben futó) modellhívás az
  alapértelmezett ágensen,
  tartalékkal (sablon / kézi válasz).
- **Az alapértelmezett ágens** (a nem interaktív hívásokhoz): az `install.sh` / `install.ps1` kérdése, ha a projektben
  már van más platform; `./alespec agent show|set`.
- **A további parancsok:** `version`, `status`, `gate`, `test`, `export-doc`, `tls` (1. szint, meglévő script
  köré) és `doctor`, `secrets`, `help` (2. szint, új, kicsi).
- **A beállítás motorja:** repó-felismerők, állapotgép (`next` / `answer`, JSON), a `conventions.md` és a többi
  beállítás-fájl renderelése, a próbák, a minőségi ellenőrzés és a commit scriptben; az ítéletes lépéseket (M1–M7)
  a munkamenet modellje végzi, a kimenetét a motor sémához méri; az `/as-project-setup` vékony közvetítő; a
  szakasz-argumentumok és az `update` / `frissítés` ugyanezen a motoron.
- **Az `/as-project-setup` plugin-ága megszűnik:** a plugin-kezelés csak `./alespec plugin …`; a `plugins-only`
  előkérdés a pontos `./alespec plugin setup <kód>` parancsot adja; minden hivatkozás (scriptek üzenetei, pluginok,
  skillek, dokumentáció) átírva.
- **A beállítás nem akad el a hiányzó vagy almappás buildön** (`Q3`): a felismerők a modulokat (gyökér,
  `backend/`, `frontend/`, több build-fájl) és soronként a munkakönyvtárat is megtalálják, a stack-enkénti
  alapértékek a közös, Java-ízű minták helyére lépnek; ami még nincs megépítve (üres repó, hiányzó riportoló),
  az kimondott *„az első ciklus építi”* állapotot kap, a próbája nem fut, és a ciklus átveszi.
- A tesztek (T0/T1/T1′ új esetei), a dokumentáció két nyelven.

**Nincs benne:**

- a `./alespec setup` terminálos felülete (TTY + nem interaktív modellhívás) — későbbi kör, ugyanerre a motorra;
- fázist léptető vagy elemző parancs a `./alespec`-ben (spec, plan, implement, validate, merge, hibajelentés);
- a keret frissítése a projektből (a forrás a keret repója: `install.sh --force`; a `doctor` csak kiírja a
  parancsot);
- a kód telepítése a projektből: az `install-plugin.sh` / `.ps1` marad a keret repójában.

## 2. A mért állapot (2026-12-07, `main` `d61e1d9`)

### 2.1 A kör sorszáma

`improvement-gate.py next-number` → `36`. Új témájú főkör (a 17-es ötletelés is `list36`-ot javasolt); a `list35`
`plugins-only` folyamatát (`c40246f`) viszi tovább, de nem finomítja azt a kört.

### 2.2 A projekt-beállítás skillje

- `prompts/skills-hu/00-project-setup.md` 405 sor, `prompts/skills-en/00-project-setup.md` 406 sor, mindkettőben
  29 `INCLUDE` (`wc -l`, `grep -c INCLUDE`); telepítve (`install.sh --platform claude`, az `INCLUDE`-ok kibontva)
  az `as-00-project-setup/SKILL.md` 1012 sor (hu) és 1015 sor (en).
- A fejezetek (en): *Git preparation* `:27`, *An empty project — the document plugins first* `:52–103`, *Your task*
  `:108`, *The core* `:123`, *The prerequisite of the cycles* `:145`, *The table of proposed values* `:155`, *Probes
  after the approval* `:204`, *Plugins* `:242–271`, *Re-running* `:273`, *update* `:281`, *The proposal waiting for
  approval — on disk* `:307`, *Continuing after an interrupted run* `:311`, *Closing* `:337`, *Quality check* `:341`,
  *Commit* `:383`.
- **Modell-ítéletet kérő lépések:** a javaslat a repóból (`:114`); a mag kérdései ajánlással (`:123–135`); a ciklusok
  három kötelező bemenete — architektúra a kódból, dokumentumok, teszt-konvenciók (`:145–153`, a „még nem adom meg
  — <ok>” válasz elfogadott: `:147–149`); a T-tábla soronkénti indoklással (`:155–200`, `undecided` mondható);
  a nagy szabálydokumentum kivonata `as-researcher`-rel (`:200`); a `plugins-only` második futásának javaslata az LLD
  szövegéből (`:98–102`); a `sandbox.sh` vázlata a projekt fájljaiból.
- **Már ma is gépies:** `git-preflight.py`, `setup-branch.py`, `install_files.py`, `alespec-version.py --json` (a
  provider), `plugin_loader.py list|catalog`, `plugin-run.py --check`, `conventions-check.py`,
  `run-tests.py --deploy-state`, `main-ahead-check.py`.
- **A plugin-ág a skillben:** *Plugins* `:242–271` (kód és példány `:244`; az első futás `01-sonar-local`-ja,
  a szkenner- és a Testmo-kérdés, a kötés-ellenőrzés `:246`; az argumentumok `:248`; az új példány `:262`; a
  beállítás, a titok-nevek azonosítója, a `check`, a `jira` első kérdése `:264`; a kötés `:265`); a `plugins-only`
  előkérdés lépései a `/as-project-setup plugins add <code>` parancsot adják (`:58–62`, `:67`).
- A skill leírása és argumentum-mintája a plugin-ágat ígéri: `prompts/lang/{hu,en}/descriptions.json:2`
  (*„a plugin-példányok (plugins)”*), `prompts/lang/{hu,en}/argument-hints.json:2` (*„plugins vagy egy példány”*).

### 2.3 A plugin-beállítás

- 14 gyári plugin-kód (`prompts/plugins/`: `agent`, `command`, `confluence-docbridge`, `gitleaks`, `jira`,
  `knowledge-base`, `mcp`, `semgrep`, `sonar-local`, `sonar-remote`, `testmo`, `trivy-fs`, `webhook`, `zap`),
  mindegyikben `setup_plugin.md` — összesen 1038 sor (a legnagyobb `jira` 154, `confluence-docbridge` 119, `testmo`
  112, `mcp` 97), csak angolul; a modell olvassa, és a projekt nyelvén kérdez (`00-project-setup.md:264`). A betöltő
  csak a fájl nevét ismeri: `prompts/scripts/plugin_loader.py:60` (`SETUP_FILE = "setup_plugin.md"`).
- A `plugin.json` csak a `defaults`-ot adja (`run`, `teardown`, `timeout`, `plugin_settings` alapértékek) —
  típust, kérdést, érvényességi szabályt nem (pl. `prompts/plugins/jira/plugin.json`).
- Az interjúk elágaznak: a `jira` 0. kérdése szerint 1–3 példány (`prompts/plugins/jira/setup_plugin.md:13–40`), a
  `confluence-docbridge` szerepenként 1 vagy 2. A kérdések szinte mind zártak (URL, kulcs, titok **neve**,
  felsorolás, igen/nem, horgonylista alapértékkel); ítélet csak az `mcp` / `agent` `instructions.md`-jénél (a
  fejlesztő 1–2 mondatából), és a `knowledge-base` / `mcp` eszközlistájánál (a munkamenetben látható MCP-szerverből).
- A meglévő motor-darabok: `plugin_loader.py` (740 sor; `list`, `show`, `catalog`, `validate`, `selftest` —
  `:676–712`), `plugin-run.py` (985 sor; `--check <példány>`, `--point`, `--only` … — `:927–945`), `alespec_plugin.py`
  (421 sor).
- **A plugin-ágra mutató hivatkozások a skillen kívül** (`grep -rnI 'as-project-setup plugins|project-setup
  <instance>|as-project-setup <példány>' prompts`, a `00-project-setup.md` nélkül): 30 fájl — a pluginok `run.py`
  üzenetei (`command` 2, `confluence-docbridge`, `gitleaks`, `jira`, `semgrep`, `sonar-local`, `testmo` 2,
  `trivy-fs`, `zap`), `mcp/mcp.md` (6), `knowledge-base/mcp.md` (5), `agent/agent.md` (2), négy `setup_plugin.md`
  (`confluence-docbridge`, `jira`, `testmo`, `webhook`),
  `lang/status-keys.json` (6), `lang/{hu,en}/plugins-readme.md`, `shared-{hu,en}/plugin-point.md`,
  `shared-{hu,en}/validate-steps.md`, `skills-{hu,en}/06-implement.md` (2–2), `agents-{hu,en}/as-reviewer.md`,
  `scripts/install-helper.py` (3), `scripts/doc_parsers.py`, `scripts/product-text-check.py`. A `prompts/` fán kívül,
  a keret repójának gyökerében még hat: `install-plugin.sh:8`, `:61`, `:100` és `install-plugin.ps1:5`, `:74`, `:113`
  (*„Next step after an install: /as-project-setup plugins”*).

### 2.4 A telepítés és a scriptek helye

- A keret scriptjei platformonként külön mappába települnek: `prompts/scripts/install-helper.py:618–625`
  (`.claude/scripts`, `.agents/scripts`, `.codex/scripts`, `.github/scripts`, `.cursor/scripts`); több platformnál
  több másolat.
- Az `init-project` név foglalt: `prompts/scripts/init-project.sh` elavult, a telepítő kihagyja
  (`install-helper.py:310`).
- Az `install.sh` egy futásban **egy** platformot telepít (`ask_agent_platform` `install.sh:318–400`,
  `install_platforms` `:1121`); a már telepített platformot az `alespec-install.json` alapján jelöli
  (`installed_mark`, `:291–311`). Alapértelmezett ágens fogalom nincs.
- `prompts/models.json`: `ci_agent` kulcs az `antigravity`, `copilot`, `claude`, `cursor` alatt van, a `codex`
  alatt nincs.
- A projekt saját, platformok közt közös mappái: `.alespec-plugins/` (követett), `.alespec-env/` (**követett** —
  `ale-spec-directory-structure.md:187`, a `secrets-check.py` sora), `.alespec-secrets/` (nem követett),
  `.alespec-hooks/`.
- A keret minimuma Python 3.9 (`install.sh:1490–1499`).

### 2.5 A nem interaktív ágenshívás

- A minta megvan: `prompts/ci/ci-run-skill.sh` (1042 sor) — a platformok parancsai `:65–74`, az összerakás
  `:396–417` (`claude -p … --permission-mode acceptEdits --allowedTools …`, `cursor-agent -p … --force`,
  `copilot -p … --allow-all-tools`, `agy -p … --output-format stream-json`); a Codexre nincs ág.
- Az exit kód nem verdikt: a `cursor-agent` hitelesítési hiba után is `exit 0`, az `agy` engedély nélküli eszköznél
  csendben kihagy (`ci-run-skill.sh:68–83`).

### 2.6 A segéd-skillek, amelyek ma egy scriptet futtatnak

`prompts/skills-en/`: `version.md` 34 sor (`alespec-version.py`), `help.md` 52, `cycle-status.md` 71
(`cycle-status.py`), `export-doc.md` 99 (`export-doc.py`), `run-tests.md` 145. A `run-tests` ítélete: a kategória
és a környezet kérdése (`:52`), az időbélyeg és a mappa (`:66`), a `run-tests.py --table-source conventions` hívás
(`:74`), **a leltár-illesztés** — egy futott teszt `TI-…` tételhez rendelése (`:90`, modell) —, és a
`test-runs/latest.json` írása (`:92`): ezt ma a skill írja, a `run-tests.py` nem (`grep -c latest.json
prompts/scripts/run-tests.py` → 0).

### 2.7 A tesztek

- T0: a `plugins-only` esete (`tests/lib/t0scripts.py:414–456`, `_mac_plugins_only`, a T0 neve
  `main-ahead-check/plugins-only`) a `/as-project-setup plugins add <code>` /
  `<kód>` szöveget keresi a skillben.
- A végigfutás `00` lépése a válaszlappal hozza létre a `02-fake-check` példányt (`tests/lib/e2e.py:150–152`, `:552`).
- Plugin-esetek: `tests/lib/t0plugins*.py` (10 fájl).

### 2.8 A dokumentáció

A 9. fejezet mérése szerint a plugin-ág (`/as-project-setup plugins`, `<példány>`), a `setup_plugin.md`, a
`plugins-only` és az `install-plugin` 9 `docs/hu` oldalon (a `/as-project-setup 01-sonar-local` alakkal együtt 10) és
párjukon, a két nyitólapon és az
`ale-spec-directory-structure.md`-ben szerepel; a legsűrűbben a `docs/{hu,en}/plugins.md` (több mint 40 sor).

### 2.9 A beállítás és a hiányzó / almappás build (`Q3`)

A Felhasználó tapasztalata: az `/as-project-setup` több projektben *„mindig hiányolta a pom.xml-t vagy más alap
fájlokat, valami sablonokra panaszkodott; angular projektben mást hiányolt”*. Az akkori futások naplója nincs meg
(nincs róluk `.alespec-issues` jelentés, a kör-történetben sincs nyom); a mért okok:

- A javaslat a gyökér build-fájljaiból jön (`prompts/skills-en/00-project-setup.md:114`), a záró ellenőrzés valódi
  parancsot kér a teszt-futtatási és a riport-táblában, helyőrző nem maradhat (`:348–349`); **üres repóra (még
  nincs build) nincs külön ág** (`grep -niE 'no build|empty (repo|project)|monorepo|working dir|cwd'` → csak a
  `plugins-only` szakaszok).
- A próbák a projekt gyökerében futnak: a verzió-szinkron parancsa egyszer lefut (`:379`; a sablon mintái `mvn -q
  versions:set …`, `npm version …` — `prompts/lang/en/00-project-setup.md:160–163`), a `command` példány a gyökérből
  indul (`prompts/plugins/command/setup_plugin.md:16`). **Almappás (több modulos) projektre nincs szabály**: a
  `backend/pom.xml` / `frontend/package.json` mellett a gyökérben futó próba a fájlt hiányolja.
- A `conventions.md` sablonja Java- és Python-ízű: 24 konkrét eszköznév mintaként (JUnit 7, Playwright 5, pytest 4,
  Gradle 4, npm 3, Maven 2, Jest 2, mvn 1 — `grep -oiE` a `prompts/lang/en/00-project-setup.md`-n), a gépi riport
  mintasora `junit.xml` (`:330`). Angularnál a Karma alapból nem ír JUnit-riportot, az újabb Angular nem generál
  `karma.conf.js`-t (következtetés, nem mért) — a modell egy nem létező konfigurációs fájlt hiányolhat.
- A „még nincs megépítve” állapotnak van mintája: a deploy `undecided` · `needed` · `planned` · `ready`
  (`docs/hu/conventions.md:136`), és a deployert építő ciklus a terv fejlécében kimondja (`**<field:f_builds_deploy>:** igen` — *„A ciklus a telepítőt
  építi”* / *„The cycle builds the deployer”*, `status-keys.json:296` / `:3561`;
  `prompts/skills-en/03a-write-code-plan.md:388`). A nem-mag mezők `undecided`-térképe:
  `prompts/scripts/doc_parsers.py:1686` (`UNDECIDED_FIELDS`); build-függő mezőre ilyen állapot nincs.
- A régi formátumot a fázisok belépője ma `exit 1`-gyel állítja meg (a figyelmeztető skilleknél `0`):
  `main-ahead-check.py:466` (`return 0 if warn_only else 1`).
- A telepített `as-quick-flow` 441 sor (hu) és 443 sor (en); a korlát 445 (4, illetve 2 sor tartalék).
- A verzió-szinkron egyetlen mező (`<field:f_version_sync_command>`, `00-project-setup.md:379`), a `version-bump.py`
  a gyökérből futtatja (`:279`, `cwd` nélkül; a mezőt a `:130–137` olvassa), munkakönyvtár-kapcsolója nincs. A `conventions.md` projekt-szintű futtatási
  táblájának oszlop-sémája a KT1 szerint **azonos** a `plan.md` gépi futtatási táblájáéval, és mindkettőt a
  `run-tests.py` olvassa (`skills-hu/00-project-setup.md:140`, `docs/hu/cycle-artifacts.md:289`); a parser a régi,
  rövidebb táblát ma is futtatja (`run-tests.py:25`; az opcionális `Előkészítés` oszlopot a tábla végén, a fejlécből
  ismeri fel: `doc_parsers.py:74`, `:179–183`).

## 3. Döntések

- **`L36-D1` — egy belépési pont: `./alespec`.** A projekt gyökerében `alespec` (bash, futtatható) és `alespec.ps1`;
  a telepítő írja keret-fájlként (a fájl-listába, a `--verify` méri). Mindkettő a `FIXED_FRAMEWORK_PATHS`-ba kerül (`install-helper.py:1948`,
  megosztott keretfájl: minden platform nyilvántartja, egy második platform telepítése nem lát ütközést, és csak az
  utolsó platform eltávolítása törli). A burok megkeresi bármely telepített platform scripts-mappáját (a mappa
  `alespec-install.json`-jának `platform` mezője alapján; több platformnál az elsőt a rögzített sorrendben: az
  `install-helper.py` `SCRIPTS_DIR_BY_PLATFORM` sorrendje — `claude`, `antigravity` / `antigravity-legacy`, `codex`,
  `copilot`, `cursor`), és a
  `alespec_cli.py`-t futtatja Python 3.9+-szal; Python nélkül egy sorban megmondja a teendőt. Alparancsok:
  `plugin`, `agent`, `setup-engine` (a skill hívja), `version`, `status`, `gate`, `test`, `export-doc`, `tls`,
  `doctor`, `secrets`, `help`. Minden kiírás a `status-keys.json` `ui` részéből, a projekt nyelvén (a script-üzenet
  szabálya). *(Ötletelés: H1, „egy script”.)*
- **`L36-D2` — a plugin-beállítás kérdés-sémája: `setup.json`.** Kódonként a `setup_plugin.md` helyére egy
  nyelvfüggetlen séma lép (kérdések: `id`, `type` — `string`, `url`, `enum`, `bool`, `int`, `list`, `secret-name`,
  `points` —, alapérték, érvényességi szabály, feltétel `when`, a cél-kulcs a `plugin_settings`-ben, a példányok
  szétágazása `fanout` — pl. a `jira` 0. kérdése 1–3 példányt ad, a `confluence-docbridge` szerepenként egyet), és a
  szövegei a plugin `lang/{hu,en}/setup.json` fájljában. A `plugin_loader.py validate` a sémát is méri; a
  `setup_plugin.md` megszűnik (`SETUP_FILE` helyett `setup.json`). A titok-nevek azonosítójának kérdése (ma
  `00-project-setup.md:264`) a motor közös kérdése, nem pluginonként. A `plugin.json` szerződés-változata marad `1`
  (`plugin_loader.py:57`): a `setup.json` a beállítás ideje, nem a futás szerződése. A plugin-mappa szabálya („angol,
  nyelvi mappa nélkül”, `ale-spec-directory-structure.md:234`) egy kivételt kap: a `lang/{hu,en}/setup.json`.
- **`L36-D3` — a plugin-parancsok.** `./alespec plugin list` (a fa: fázis → pont → példányok, a telepített kódok és a
  „MORE FACTORY PLUGINS” blokk, `plugin_loader.py list`); **`setup <kód> [--name <név>]` — új példány** telepített
  kódból (`<NN>-<név>` a mai szabállyal, első config a `defaults`-ból, a séma végigkérdezése, a kötés, végül `check`;
  nem telepített kódnál az `install-plugin` parancsa és megállás); **`update <példány>` — egy meglévő példány
  paramétereinek átírása** (a séma újra, a meglévő értékek az alapértékek; `--set` mellett csak a megadott kulcsok;
  végül `check`); `check <példány> | --all` (`plugin-run.py --check`), `enable | disable <példány>`,
  `rename <példány> <új-név>`, `delete <példány>` (megerősítéssel; kiírja a gazdátlan titok-neveket). Interaktívan
  TTY-n; nem-interaktívan `--answers <fájl.json>` / `--set kulcs=érték` és `--yes` (ágensnek, CI-nek, sablonból
  telepítéshez). A titok értékét sosem kéri; a `check` írja az üres sort a `local.env`-be (mai viselkedés). **A kód
  frissítése nem `./alespec`-parancs** (`Q2`): az a keret repójából az `install-plugin.sh <kód> --path <projekt>`, mert
  a projektben csak a telepített kód van; a `doctor` és a `help` a pontos parancsot kiírja. Nincs `add` szó: a
  példány létrehozása a `setup`.
- **`L36-D4` — a modell a plugin-motorban: nem interaktív hívás, sémához mért fájl, tartalékkal.** Ahol ítélet kell — **M8**
  az `mcp` / `agent` `instructions.md`-je a fejlesztő mondataiból, **M9** a `knowledge-base` / `mcp` eszközlistája,
  **M10** egy szabad szöveges kérés (`./alespec plugin setup jira "mozogjanak a jegyek"`) → a séma válaszai —, a motor
  az alapértelmezett ágenst hívja nem interaktívan (`L36-D5`; a parancsok a `ci-run-skill.sh:396–417` mintája szerint, egy
  közös Python-modulban: `agent_call.py`). **A Codex is hívható** (`Q5`): az `agent_call.py` ötödik ága a `codex exec`,
  a kapcsolóit a végrehajtás méri (Napló), és új T0-esetet kap. **A hívott modell minden platformon a platform
  `prompts/models.json` `ci_agent` értéke**; a `codex` alá új `ci_agent` kerül. A `models.json` nem települ
  a projektbe (a telepítő a keret repójából olvassa, `install-helper.py:3535`), ezért a telepítő a platform `ci_agent`
  értékét (`model`, `effort`) a platform `alespec-install.json`-jába írja (`ci_agent` kulcs), a mai
  érvényesség-ellenőrzéssel (`CI_AGENT_SECTION`, `:477`, a `codex` szakasszal bővítve); az `agent_call.py` az
  alapértelmezett ágens nyilvántartásából olvassa. **A kimenet mindig egy fájl**, amit a motor sémához mér (az exit kód nem
  verdikt, 2.5); hibás vagy hiányzó kimenet → egy újrapróba, utána a tartalék: M8 sablonból (a fejlesztő mondatai
  beillesztve), M9 kézi lista, M10 a kérdések egyenként. A modell sosem blokkol, és amit javasolt, azt a motor
  jóváhagyásra visszamutatja. M9-nél a végrehajtás **méri** platformonként, hogy a háttérben futó munkamenet látja-e a
  projekt MCP-szervereit; ahol nem, ott csak a kézi lista (a mérés a Naplóba).
- **`L36-D5` — az alapértelmezett ágens.** Az `install.sh` / `install.ps1` — ha a célprojektben már van másik
  telepített platform — megkérdezi, melyik legyen az alapértelmezett, és egy mondatban elmagyarázza, hogy a
  `./alespec` ezt hívja nem interaktívan; egy platformnál nincs kérdés (az az alapértelmezett); nem-interaktívan
  `--default-agent <platform>`. `./alespec agent show|set <platform>`; `doctor` méri a CLI meglétét. **A választás
  fejlesztőnként, nem követett helyen él** (`Q1`): `.alespec-env/agent.local.env` (`ALESPEC_DEFAULT_AGENT=<platform>`),
  amelyet a telepítő a `.gitignore`-ba vesz (a `.alespec-env/` többi része követett marad); hiányában a telepített
  platformok közül az első a rögzített sorrendben, és a `./alespec` egy sorban megmondja, hogyan állítható.
- **`L36-D6` — a további parancsok.** 1. szint, meglévő script köré: `version` (`alespec-version.py`), `status
  [ciklus]` (`cycle-status.py`), `gate [--skill <fázis>]` (`main-ahead-check.py` — „miért nem indul a fázis?”),
  `export-doc` (`export-doc.py`), `tls` (`local-tls.py`), `test [kategória] [környezet]`. A `test` a `/as-run-tests`
  gépies részét végzi (időbélyeg, mappa, `run-tests.py --table-source conventions`, a `test-runs/latest.json`
  írása — ez a `run-tests.py`-ba kerül, a skill is onnan kapja); **a leltár-illesztés** (`run-tests.md:90`) modell-
  ítélet, ezért a `/as-run-tests` skill megmarad, és a `./alespec test` záró sora megmondja, ha van leltár. 2. szint,
  új: `doctor` (Python-verzió, a platform-mappák és az `alespec-install.json`-ok, a pluginok kódja és példányai, a
  `conventions.md` formátum-jelölője, az alapértelmezett ágens CLI-je, git-remote; csak kiír, a javító parancsot is),
  `secrets` (a szükséges titok-**nevek** — a configok `*_env` mezői, `ci` — és hogy be vannak-e állítva,
  `secrets_env.py`, **érték nélkül**), `help` (a parancsok és a fázis-skillek egy listában). A segéd-skillek
  (`/as-version`, `/as-cycle-status`, `/as-export-doc`, `/as-help`) megmaradnak; leírásukban a `./alespec`
  megfelelő parancsa is áll.
- **`L36-D7` — a beállítás motorja; a skill közvetít.** Egy állapotgép-script (`setup-engine.py`, a `./alespec
  setup-engine` alparancs is): `next` → a következő kérdés JSON-ban (kontextus, lehetőségek, ajánlás és az oka),
  `answer <id> <érték>` → ellenőrzi és elmenti; az állapot a lemezen: a mai függő tábla,
  `.alespec-requests/conventions-pending.md` útja és a `main-ahead-check.py` által olvasott sora (`pending_line`,
  `:461`) változatlan, a motor írja; a motor saját állapota mellette, a `.alespec-requests/setup-state.json`-ban, a
  javaslat-fájl a `.alespec-requests/setup-proposals.json`-ban (mindkettő a `conventions-pending.md`-vel együtt törlődik
  a zárásnál); a folytatás a `:307–335` szabályai szerint. A motor dolga: a repó-felismerők (build-, CI-, csomagkezelő fájlok, deploy-mappák, `.gitignore`; a
  provider az `alespec-version.py --json`-ból, az `SDD mode` a `.ci/`-ből), a mag kérdései és a T-tábla, a fájlok
  renderelése (`conventions.md` a sablonból a projekt nyelvén, `specs/test-conventions.md` váza, `VERSION`,
  `.gitignore`, `secret-exceptions.txt`, az `01-sonar-local` példány a `plugin setup` motorjával), a próbák
  (hozzáférés, riport-parancs, `plugin check`, `.ci/ci-run-skill.sh --selftest`, a `VERSION` sync), a minőségi
  ellenőrzés (`:341–381`, mind gépies: `conventions-check.py values`, `plugin_loader.py list`, `run-tests.py
  --deploy-state --allow-undecided`, a mezők ellentmondásai), a commit és a záró üzenet a nyitott sorokkal. **Az
  ítéletes lépések (M1–M7)** — repó-felmérés, architektúra, LLD/HLD, teszt-konvenciók, nagy szabálydokumentum,
  `sandbox.sh`, szabad szöveges válasz értelmezése — a **munkamenet modelljéé**: a skill egy javaslat-fájlt ír
  (`setup-proposals.json`), a motor sémához méri, és alapértékként ajánlja. A git-állapot marad script
  (`setup-branch.py`, `git-preflight.py`, a `d61e1d9` szerint). A szakasz-argumentumok és az `update` /
  `frissítés` ugyanezen a motoron (`setup-engine.py next --section <szó>`, `--update`).
- **`L36-D8` — a skill vékony; a plugin-ág megszűnik.** Az `/as-project-setup` (hu, en) a motort hívja: a kérdést
  a felhasználó nyelvén teszi fel, a választ visszaadja, az M1–M7-et elvégzi; saját szabálya a kérdések
  sorrendjére, a fájlok alakjára nincs. A *Plugins* fejezet (`:242–271`) és a `plugins` / `<példány>` argumentum
  megszűnik; helyén egy mondat a `./alespec plugin …` parancsokkal. A `plugins-only` előkérdés A választása a
  `./alespec plugin setup <kód>` parancsot adja (`:58–62`), az első futás Sonar-, szkenner- és Testmo-kérdése a
  motoré (`plugin setup` belül). A 2.3 végén mért 30 hivatkozás átírva: egy meglévő példány javítása
  `./alespec plugin update <példány>`, új példány `./alespec plugin setup <kód>`; a két `install-plugin` script
  (`.sh`, `.ps1`) üzenete: a következő lépés `./alespec plugin setup <kód>`; a `descriptions.json` és az `argument-hints.json` sora (≤ 150 karakter); a `product-text-check.py`
  `RETIRED` listájába: `/as-project-setup plugins`, `setup_plugin.md` (indokkal). Célméret (`Q4`): a telepített
  `as-project-setup` legfeljebb a mai fele, ≤ 500 sor mindkét nyelven (ma 1012 / 1015, 2.2) — a végrehajtás méri
  (`wc -l` a build kimenetén).
- **`L36-D9` — a tesztek.** T0: a `./alespec` minden alparancsa és a motor ágai a `t0scripts` mintájára (a kilépő kód,
  a javaslat, a parancs); a 14 `setup.json` sémája (`plugin_loader.py validate`) és egy-egy `--answers`
  végigfutás pluginonként; a `T0/completeness` az új scriptekre; a T0 `plugins-only` esete (`t0scripts.py` `_mac_plugins_only`) az új parancsra. A `setup_plugin.md`-re épülő négy T0-eset a `setup.json`-ra írva át, ugyanabban a
  commitban, mint a törlés: a sorszámos név és a közös titok-kérdés a sémában (`t0plugins.py:1386`), kódonként
  `setup.json` + `lang/{hu,en}/setup.json` (`t0plugins_factory.py:207`), az `mcp` sémája ajánlja a `knowledge-base`-t
  (`:224`), a `jira` séma négy státusz-kérdése (`t0plugins_jira.py:346`). T1 / T1′: az `--default-agent` kapcsoló, a
  több-platformos kérdés, az `alespec` / `alespec.ps1` írása és byte-azonos tartalma; második platform telepítése
  ütközés nélkül, egy platform eltávolítása után a két fájl marad. A végigfutás `00` válaszlapja (`tests/lib/e2e.py:150–152`, `:552`) az új motorra igazítva (a
  `02-fake-check` példányt `./alespec plugin setup command --answers …` hozza létre) — a végigfutás ebben a körben nem
  fut (`L36-D10`). A referencia-manifest (`tests/golden/manifest.txt`) újraelfogadva, az eltérés a Naplóba.
- **`L36-D10` — a kör tesztje: `type: auto`.** A végigfutás csak a Felhasználó kérésére (6.1).
- **`L36-D11` — kiadás: MAJOR.** Visszafelé nem kompatibilis: a `/as-project-setup plugins` és `<példány>`
  argumentum megszűnik, a `setup_plugin.md` helyett `setup.json`, új keret-fájlok a projekt gyökerében, a
  `conventions.md` formátuma `9` (`L36-D12`). Régi alak nem tűrt: egy régi (`setup_plugin.md`-s, `setup.json`
  nélküli) telepített kódra a `plugin_loader.py validate` a teendőt mondja: `install-plugin.sh <kód> --path <projekt>`
  a keret repójából (saját plugin-kód nincs: minden plugin gyári, `ale-spec-directory-structure.md:234`).

- **`L36-D12` — felismerők a modulokra; soronként munkakönyvtár; stack-enkénti alapértékek.** A motor felismerői
  (`L36-D7`) a gyökér mellett a modulokat is megtalálják (egy szint mélyen a build-fájlok: `pom.xml`,
  `build.gradle*`, `package.json` + `angular.json`, `pyproject.toml`, `go.mod`, `*.csproj` …; a `node_modules/`,
  `target/`, `build/`, `dist/` kihagyva), és modulonként javasolnak. A `conventions.md` parancs-sorai (teszt-futtatás,
  riport, verzió-szinkron, a `command` példányok) kapnak egy munkakönyvtárat: a teszt-futtatási és a riport-tábla
  egy `Munkakönyvtár` / `Working directory` oszlopot (üres = a gyökér); **a `plan.md` gépi futtatási táblája is**
  (`Q6`: a KT1 egyezése marad). Az oszlop mindkét táblában a végén áll (az `Előkészítés` után), és a parser a
  fejlécéből ismeri fel (a `PREP_HEADER_WORDS` mintájára, `doc_parsers.py:74`, `:179–183`); ha hiányzik vagy üres, a
  gyökér; a régi `plan.md` változatlanul fut; a
  verzió-szinkron mezője **kis táblává válik** (`Q7`: modul · munkakönyvtár · parancs; a `version-bump.py` soronként
  futtat, egy sor hibája megállítja); a `command` plugin egy `cwd` beállítást kap; a `run-tests.py`, a
  `plugin-run.py` és a `version-bump.py` onnan futtat. Ez szerkezeti változás: a
  formátum-jelölő `8` → `9`, a `frissítés` / `update` ága és a `conventions-check.py upgrade` vezeti át (az új
  oszlop üresen; a verzió-szinkron mezőjéből egy sor a mai paranccsal, üres munkakönyvtárral), régi alakot a kapu a
  mai `format_gate` szerint `exit 1`-gyel (a figyelmeztető skilleknél `0`) és a teendővel állít meg (7/d, 2.9). A sablon közös, Java-ízű mintái
  helyére stack-enkénti alapértékek kerülnek a felismerőbe (Maven, Gradle, Angular — Karma JUnit-riportolóval vagy
  Jesttel —, Node, Python, .NET, Go): a parancs, a riport és a verzió-szinkron; a sablonban csak semleges helyőrző
  marad. Egy ismeretlen stacknél a motor kérdez, ajánlás nélkül.
- **`L36-D13` — „az első ciklus építi”: kimondott állapot a még meg nem épített buildre.** A beállítás **nem ír
  termékfájlt** (`pom.xml`, `package.json`, `karma.conf.js`, riportoló — a hatókör-őr, `skills-{hu,en}/00-project-setup.md:230`).
  Ha a build hiányzik (üres repó) vagy egy darabja hiányzik (pl. az Angular JUnit-riportolója), a build-függő sor
  (teszt-futtatás soronként, riport, verzió-szinkron, a gyors ellenőrzések `command` példánya) új állapotot kap:
  `planned — <a tervezett parancs>` (*„az első ciklus építi”*), a deploy `planned` mintájára. Ilyen sorra a próba
  nem fut, a záró üzenet felsorolja. A ciklus oldala: amíg egy ilyen sor nyitva van, az `01` a következő ciklus
  bemenetébe (`cycle-design-input.md`) kötelező tételként írja, a `03a` / `03b` tervében a tétel egy `[P-…]` /
  teszt-sor (az `f_builds_deploy` mintájára egy új `f_builds_build` mező a `status-keys.json`-ban — *„A ciklus a buildet építi”* /
  *„The cycle builds the build system”* —, a terv fejlécében `**<field:f_builds_build>:** igen`,
  `03a-write-code-plan.md:388` mintájára), és a ciklus a
  `conventions.md` sorát a valódi parancsra írja át (a `conventions-change` szabálya szerint), utána a próba a `07`
  validálásában fut. A fázisok belépője (`main-ahead-check.py`) egy `planned` sort nem állít meg, csak a `07` és a
  `09`, ha a ciklus nem építette meg (a javító parancs: `/as-project-setup <szakasz>` vagy a ciklus terve). A
  quick-flow (7/o): egy `planned` sor mellett a `quick-flow` belépője megmondja, hogy előbb egy teljes ciklus építse
  meg a buildet — szabály, kapu nélkül, egy mondat (7/q): a belépő meglévő `plugins-only` / formátum-mondatához fűzve, új sor
  nélkül; ha nem fér (ma 441 / 443 sor a 445-ös korlátból, 2.9), egy meglévő mondat rövidül — a végrehajtás a build
  kimenetén méri.

## 4. Kérdések

| # | kérdés | állapot | válasz | hova került |
|---|---|---|---|---|
| `Q1` | Hol él az alapértelmezett ágens választása: követett, közös fájlban (`.alespec-env/agent.env` — az egész csapat ugyanazt hívja), vagy fejlesztőnként, nem követett helyen (egy másik fejlesztőnek más ágense lehet)? Ajánlás: fejlesztőnként. | lezárva | fejlesztőnként, nem követett helyen (a Felhasználó, 2026-12-07) | `L36-D5` |
| `Q3` | A beállítás *„mindig hiányolta a pom.xml-t vagy más alap fájlokat”*, Angularnál mást (2.9): ugyanebben a körben javítjuk-e, és ki hozza létre a hiányzó fájlokat — a projekt-beállítás vagy az első ciklus? Ajánlás: ebben a körben; a fájlokat az első ciklus építi, a beállítás felismer, javasol, és kimondott állapotot ír. | lezárva | *„ugyan ebben a körben kell javítani”*; az ajánlott felosztás elfogadva: *„ok, így jó lesz”* (a Felhasználó, 2026-12-07) | `L36-D12`, `L36-D13` |
| `Q4` | (validálás, 6. lelet) Mekkora legyen a vékony skill? A „mai fele (≤ 200 sor)” nem fér össze: telepítve ma 1012 / 1015 sor. Ajánlás: ≤ 500 sor telepítve. | lezárva | ≤ 500 sor, telepítve (a Felhasználó, 2026-12-07) | `L36-D8`, `E10`, 8. |
| `Q5` | (validálás, 8. lelet) Codex mint alapértelmezett ágens: a `ci-run-skill.sh`-ban nincs Codex-ág, a `models.json`-ban nincs Codex `ci_agent`; melyik modellt hívja a motor? Ajánlás: Codex-ág (`codex exec`) + a `ci_agent`. | lezárva | Codex-ág a `codex exec`-kel, a modell minden platformon a `ci_agent` (a Felhasználó, 2026-12-07) | `L36-D4`, `P4` |
| `Q6` | (validálás, 12. lelet) A `Munkakönyvtár` oszlop csak a `conventions.md` táblájába, vagy a `plan.md` gépi táblájába is (KT1: azonos oszlop-séma)? Ajánlás: mindkettőbe. | lezárva | mindkét táblába (a Felhasználó, 2026-12-07) | `L36-D12`, `P10` |
| `Q7` | (validálás, 13. lelet) A verzió-szinkron egy mező: hogyan fér el két modul két munkakönyvtárral? Ajánlás: kis tábla (modul · munkakönyvtár · parancs). | lezárva | kis tábla (a Felhasználó, 2026-12-07) | `L36-D12`, `E12`, `P10` |
| `Q2` | Legyen-e `./alespec plugin update`? A „frissítés” két dolgot jelenthet: a példány beállításának módosítását, vagy a kód frissítését (a keret repójából az `install-plugin`). | lezárva | *„a setup új példányt hoz létre, az update pedig meglévőnek írja át a paramétereit”* (a Felhasználó, 2026-12-07): `setup <kód>` = új példány, `update <példány>` = a meglévő paraméterei; nincs `add`; a kód frissítése az `install-plugin` | `L36-D3` |

Az ötletelés további nyitott kérdései döntéssé váltak: a git-állapot script marad (`L36-D7`, a Felhasználó K-döntése
szerint); a `./alespec test` ítéletét mértem (2.6 → `L36-D6`); az M9 MCP-láthatóságát a végrehajtás méri, tartalékkal
(`L36-D4`); az `mcp` / `agent` `instructions.md`-je nem interaktív modellhívással, sablon-tartalékkal (`L36-D4`).

## 5. Végrehajtási csomagok

| csomag | mit | döntés |
|---|---|---|
| `P1` | `alespec` + `alespec.ps1` (a telepítő írja, `FIXED_FRAMEWORK_PATHS`, fájl-lista, `--verify`), `alespec_cli.py` váza, a `ui` kulcsok két nyelven; az 1. szint parancsai: `version`, `status`, `gate`, `export-doc`, `tls`, `help`; T0-esetek | `L36-D1`, `L36-D6` |
| `P2` | a `setup.json` séma és a szövegek (`lang/{hu,en}/setup.json`) mind a 14 kódra; `plugin_loader.py validate` a sémára; `setup_plugin.md` törölve; a rá épülő négy T0-eset átírva (`L36-D9`); az `asdev-create-plugin` fejlesztői skill (`SKILL.md:40`, `:73`, `:79`): a plugin fájljai `setup.json` + `lang/{hu,en}/setup.json`, a példány `./alespec plugin setup <kód>`; T0: séma-ellenőrzés kódonként | `L36-D2`, `L36-D11` |
| `P3` | a plugin-motor és a parancsok (`list`, `setup`, `update`, `check`, `enable`, `disable`, `rename`, `delete`; TTY, `--answers`, `--set`, `--yes`; a titok-név azonosító kérdése; a `fanout`); T0: pluginonként egy `--answers` végigfutás, a hibaágak | `L36-D3` |
| `P4` | az alapértelmezett ágens: `install.sh` / `install.ps1` kérdése és `--default-agent`, a `.alespec-env/agent.local.env` és a `.gitignore`-sora, `./alespec agent`; `agent_call.py` (nem interaktív hívás öt platform-ággal — a Codexé a `codex exec` —, a modell a `models.json` `ci_agent`-je, a Codexnek új `ci_agent`, a telepítő az `alespec-install.json`-ba írja — T0: minden platform nyilvántartásában ott van; sémához mért kimenet, újrapróba, tartalék); M8–M10; az M9 és a `codex exec` kapcsolóinak mérése (Napló); T1 / T1′, T0 (ál-ágenssel) | `L36-D4`, `L36-D5` |
| `P5` | `doctor`, `secrets`, `test` (`run-tests.py` írja a `latest.json`-t; a `run-tests` skill ehhez igazítva); T0 | `L36-D6` |
| `P6` | a beállítás motorja: `setup-engine.py` (felismerők, `next` / `answer`, állapotfájl — `setup-state.json`, `setup-proposals.json` —, renderelés, próbák, minőségi ellenőrzés, commit), a `setup-proposals.json` sémája; a szakaszok és az `update`; T0: az állapotgép ágai, a renderelt `conventions.md` a `conventions-check.py values`-szal | `L36-D7` |
| `P10` | a modul-felismerők és a stack-enkénti alapértékek; a `Munkakönyvtár` oszlop mindkét táblában: `doc_parsers.py` (olvasás), `run-tests.py` (futtatás, `--lint`), `analyze-gate-check.py` (`RUN_TABLE_COLUMNS`, TP4/b), `contract-guard.py`, `shared-{hu,en}/quality-check-plan-test.md` (TP4/b), a `03b:377` és a `lang/{hu,en}/00-project-setup.md:328` fejléce; a verzió-szinkron táblája (a `09` / `09b` hivatkozása hu, en — `09-merge-deploy-test.md:159`, `09b-merge.md:110` —, a `00` T11-sora `:190` és a minőségi ellenőrzés 11. pontja `:379`), a `cwd` (`run-tests.py`, `plugin-run.py`, `version-bump.py`, `command` plugin); az `f_builds_build` mező; a formátum-jelölő `9`, `conventions-check.py upgrade`; a `planned` állapot a build-függő sorokra (`doc_parsers.py`, `main-ahead-check.py`, a `07` / `09` kapuja); a ciklus átvétele (`01`, `03a`, `03b`, `quick-flow` egy mondata, a `conventions.md` sablonja két nyelven); T0 | `L36-D12`, `L36-D13` |
| `P7` | az `/as-project-setup` (hu, en) átírása vékony közvetítővé; a plugin-ág törlése, a `plugins-only` előkérdés; a 30 hivatkozás és a két `install-plugin` script üzenete; `descriptions.json`, `argument-hints.json`, `status-keys.json`; `RETIRED`; a méret mérése | `L36-D8` |
| `P8` | a tesztek összefésülése: a T0 `plugins-only` esete (`_mac_plugins_only`), a végigfutás `00` válaszlapja, `T0/completeness`, a referencia-manifest elfogadása | `L36-D9` |
| `P9` | a dokumentáció két nyelven (9.), ami nem egy fenti csomag commitjába tartozik; a régi fogalmak söprése | 9. |

## 6. Elfogadási próbák

- `E1` — egy friss telepítés gyökerében `./alespec help` és (`pwsh` konténerben) `./alespec.ps1 help` `exit 0`, a
  parancslistát a projekt nyelvén írja; Python nélkül egy sor a teendővel, `exit 2`.
- `E2` — `./alespec plugin setup jira --answers <fájl> --yes` a `jira` 0. kérdésének „forrás és léptetés” válaszára
  három példányt hoz létre (`read`, `transition`, Done), azonos titok-nevekkel; a `config.json`-ok a
  `plugin_loader.py show`-n átmennek; a titok értéke sehol.
- `E3` — mind a 14 kódra `plugin_loader.py validate` `exit 0`, és nincs `setup_plugin.md` a `prompts/plugins/` alatt;
  egy `setup_plugin.md`-s, `setup.json` nélküli kódra `exit 2` a teendővel.
- `E4` — `./alespec plugin enable|disable|rename|delete` a fán látszik; a `delete` megerősítés nélkül nem töröl, és
  kiírja a gazdátlan titok-neveket.
- `E5` — az alapértelmezett ágens: egy második platform telepítésekor az `install.sh` kérdez, `--default-agent`-tel
  nem; `./alespec agent show` a választást írja; a választás a `.alespec-env/agent.local.env`-ben, amelyet a `git check-ignore`
  kihagyottnak mér.
- `E6` — M8 tartaléka: ál-ágenssel (a valódi CLI helyett egy tesztcsonk, amely előre megadott kimenetet ad; hibás
  kimenet kétszer) az `mcp` példány `instructions.md`-je a sablonból,
  a fejlesztő mondataival készül, `exit 0`.
- `E7` — `./alespec test unit` a fixture projektben `test-runs/unit/<UTC>/local/results.json` + `test-runs/latest.json`
  (fájl, nem link).
- `E8` — `./alespec doctor` egy hiányos telepítésen (hiányzó `alespec-install.json`, régi formátum-jelölő) a hibát és
  a javító parancsot írja, `exit 1`; épen `exit 0`. `./alespec secrets` egy titok értékét sem írja ki.
- `E9` — `setup-engine.py` egy üres fixture-projekten, `--answers`-szel végigvezetve, olyan `conventions.md`-t
  renderel, amelyre `conventions-check.py values` `exit 0`, és a `run-tests.py --deploy-state --allow-undecided`
  `exit 0`; megszakítva és újraindítva onnan folytat, ahol abbamaradt (nem kérdez újra).
- `E10` — a telepített `as-project-setup` mindkét nyelven ≤ 500 sor, nincs benne `plugins` argumentum; `grep -rn
  'as-project-setup plugins\|setup_plugin' prompts docs README*.md ale-spec-directory-structure.md install-plugin.sh
  install-plugin.ps1` → 0 találat, kivéve: a `product-text-check.py` `RETIRED` sora, a `plugin_loader.py` régi alakot
  jelző ága és `ui` kulcsa (`status-keys.json`), a `docs/{hu,en}/upgrade.md` átvezető sora és a kiadási jegyzet; a
  `product-text-check.py` zöld.
- `E12` — almappás Angular + Maven fixture (`frontend/angular.json` + `package.json`, `backend/pom.xml`, a gyökérben
  egyik sincs): a motor modulonként javasol, a sorok munkakönyvtára `frontend` / `backend`, a próbák onnan futnak; a
  verzió-szinkron táblája két sort kap (`frontend`, `backend`), a próbája nem hiányol gyökér-fájlt; az Angular teszt-sora JUnit-riportot ad (vagy `planned` a
  riportoló hiányával, a tervezett paranccsal).
- `E13` — üres repó (csak `README.md`): a beállítás `exit 0`-val végigér, a build-függő sorok `planned — …`, próba nem
  fut rájuk, a záró üzenet felsorolja; `main-ahead-check.py --skill as-add-cycles` `exit 0`, az `01` a
  `cycle-design-input.md`-be a tételt írja; egy `planned` sorral a `07` és a `09` kapuja megáll a javító paranccsal; a `03a` terv-fejében az
  `f_builds_build` mező áll; a telepített `as-quick-flow` ≤ 445 sor mindkét nyelven.
- `E14` — egy `8`-as formátumú `conventions.md`-t a `conventions-check.py upgrade --apply` `9`-esre visz (üres
  munkakönyvtár-oszlop); a verzió-szinkron mezőjéből egysoros tábla lesz; `upgrade` nélkül a fázisok belépője `exit 1` (a figyelmeztető
  skilleknél `0`) a paranccsal.
- `E15` — `./alespec plugin update 02-x --set k=v --yes` csak a `k` kulcsot írja át, a többi érték marad, a végén
  `check` fut.
- `E16` — M9 és M10 ál-ágenssel: hibás kimenet kétszer → kézi lista, illetve a kérdések egyenként, `exit 0`; Codex
  alapértelmezett ágensnél az `agent_call.py` a `codex exec` parancsot rakja össze a `ci_agent` modellel.
- `E17` — a `version`, `status`, `gate`, `export-doc`, `tls` és az `agent set` egy-egy hívása `exit 0`, a projekt
  nyelvén ír.
- `E18` — egy-egy egymodulos fixture stackenként (Maven, Gradle, Node, Python, .NET, Go): a felismerő parancs-, riport-
  és szinkron-javaslata; ismeretlen stacknél ajánlás nélküli kérdés.
- `E19` — egy `plan.md` gépi táblája `Munkakönyvtár` = `backend` sorral: a `run-tests.py` onnan futtat, a
  `run-tests.py --lint` és az `analyze-gate-check.py` TP4/b szabálya zöld; egy régi, oszlop nélküli `plan.md` a
  gyökérből változatlanul fut.
- `E11` — `lang-parity-check.py` (alap és `--strict`) zöld; a keret-teszt (`--auto --plan`) zöld.

### 6.1 Tesztelés

A kör a tokenmentes rétegekkel zár (`type: auto`, `L36-D10`): a változás scriptekben (`./alespec`, plugin-motor,
beállítás-motor, `agent_call.py`), a telepítőkben, a pluginok sémáiban, egy skillben és a dokumentációban van —
ezeket a T0 (új esetekkel), a T1 és a T1′ méri; a modellhívás ágait ál-ágenssel (tesztcsonk a CLI helyett) a T0 méri, tokenmentesen. A
végigfutás `00` lépése változik (`L36-D9`): a válaszlap az új motorra igazodik, de ebben a körben nem fut — ha a
Felhasználó kéri, `type: e2e`-re váltunk. Felmentett skip nincs.

`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list36.md`:

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list36.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 1071; becsült idő: 13.6 perc
```

```framework-test
type: auto
skip_exemptions: []
```

A `type: e2e` csak a Felhasználó kérésére: a végigfutás tokenbe kerül (legfeljebb 2,30 USD, egy lépés ismétlésére
további legfeljebb 1 USD, ~20 perc), ezért a kör alapból a tokenmentes rétegekkel zár.

## 7. Napló

- 2026-12-07 — felvétel a 17-es ötletelésből; a tényeket a `main` `d61e1d9`-en újramértem (2.); `Q1`, `Q2` nyitva.
- 2026-12-07 — `Q1` lezárva: az alapértelmezett ágens fejlesztőnként, nem követett helyen (`L36-D5`).
- 2026-12-07 — `Q3` lezárva: a build-hiányok ebben a körben; a beállítás felismer és `planned` állapotot ír, a
  fájlokat az első ciklus építi (`L36-D12`, `L36-D13`, `P10`, `E12`–`E14`; mérés: 2.9).
- 2026-12-07 — `Q2` lezárva: `plugin setup <kód>` új példány, `plugin update <példány>` a meglévő paramétereinek
  átírása, nincs `add` (`L36-D3`; az ötletelés `add` / `setup` szavai ennek megfelelően átírva).
- 2026-12-07 — validálás (`improve-list36-validation.md`): 23 lelet — 19 javítható, javítva (mérések, hiányzó
  hivatkozások és doksi-sorok, `E15`–`E18`, a `-tasks.md` `C2` szakasza); 4 döntés kell → `Q4` (≤ 500 sor telepítve),
  `Q5` (Codex-ág + `ci_agent`), `Q6` (`Munkakönyvtár` mindkét táblában), `Q7` (a verzió-szinkron kis tábla).
- 2026-12-07 — validálás, 2. kör: 10 lelet, mind javítható, javítva (sorszámok, a `ci_agent` a nyilvántartásba, a
  `Munkakönyvtár` oszlop helye és ellenőrzői, `E19`, hiányzó doksi-sorok); döntés nem kellett.
- 2026-12-07 — `P1` kész: `prompts/cli/alespec` + `alespec.ps1` (a telepítő a gyökérbe írja, `FIXED_FRAMEWORK_PATHS`,
  `write_cli_entry`), `alespec_cli.py` (`help`, `version`, `status`, `gate`, `export-doc`, `tls`; a többi parancs a saját
  moduljából regisztrál), 12 `ui` kulcs két nyelven; a négy segéd-skill leírásában a `./alespec` parancsa; doksi:
  `installation.md` (hu, en), `ale-spec-directory-structure.md`, a meta-prompt script-táblája. A súgó a skill
  `name:` mezőjét írja, nem a mappa nevét (`as-00-project-setup` → `/as-project-setup`, a próba hozta). T0: új
  `tests/lib/t0cli.py` (`alespec-cli/help`, `wrapper-branches`, `level1`, `shared-file`) zöld; a nyelvi paritás (alap,
  `--strict`), a doksi-fa, a termékszöveg, a `script-messages` és a `T0/completeness` zöld. A referencia-manifest a
  `P8`-ban fogadjuk el (addig a telepítési esetek az új gyökér-fájlok miatt eltérnek).
- 2026-12-07 — `P2` kész: a 14 gyári kódnak `setup.json` (típusos kérdések, `when`, `sets`, `shared`, `fanout` — a
  `jira` `follow` / `source` / `custom`, a `confluence-docbridge` és a `testmo` `both` ága; a `conventions:<sor>`,
  `file:instructions` és `@run` / `@on_fatal` célkulcsok; az `mcp` / `agent` / `knowledge-base` `instructions_template`-je)
  és `lang/{hu,en}/setup.json`; a 14 `setup_plugin.md` törölve. `plugin_loader.py`: `validate_setup` (a séma és a két
  szöveg), a nyelvi mappa kivétele (`_check_lang_dir`), a régi alak `pl_setup_old` teendővel; a `validate` parancs és
  a telepítő (`check_plugin`) méri a sémát, a futás nem (a próba hozta: a tesztek séma nélküli kódjai futnak, és a
  séma a beállítás ideje — `L36-D2`). Egy alapérték nélküli kulcs csak kötelező kérdés lehet (az `agent` `subagent`-je:
  a T0 tiltja az alapértékét). Az `asdev-create-plugin` skill és a `templates/` (`setup.json`, `lang/{hu,en}/`). Doksi:
  `plugins.md` (hu, en: a fájl-tábla, a nyelvi kivétel, a szerződés), `installation.md`, `ale-spec-directory-structure.md`,
  a meta-prompt. T0: új `plugin-loader/setup-schema`; átírva `plugin-run/secret-identifier`,
  `factory-plugins/shape-and-text`, `jira/setup-text`, `plugin-loader/selftest`, `sonar-plugins/selftest`; az
  `install*`, `plugin-*`, `factory-plugins/*`, `jira/*` esetek (52) zöldek; a paritás, a doksi-fa, a termékszöveg zöld.
- 2026-12-07 — `P3` kész: `alespec_plugin_cli.py` (az `alespec_cli` tölti be) — `list`, `setup <kód> [--name]`,
  `update <példány>`, `check <példány>|--all`, `enable`, `disable`, `rename`, `delete`; TTY-n kérdez (Enter = az
  alapérték, a haladó kérdések csak kérésre), nem interaktívan `--answers` / `--set` / `--yes`, `--no-check`; a
  `fanout`, a `when` / `sets` / `shared` / `from_map` / `detect`, a titok-azonosító a motor közös kérdése, a
  `conventions:` sorok (a félkész `plugins-only` alak, ha nincs `conventions.md`), az `instructions.md` a sablonból.
  Kilépő kód: `0` kész · `1` a `check` teendőt ír · `2` hibás hívás, semmi nem íródott. Próba közben talált hibák,
  javítva: a `default_config()` sekély másolata miatt a beágyazott `transition_map` közös volt a fanout-példányok
  és a kód alapértékei közt (mély másolat); a `--set cmd=true` logikai értéket adott (a `--set` mostantól szöveg, a
  típust a kérdés adja); a stdout pufferelése miatt a `check` kimenete a fejléc elé került (`run_script` ürít). A
  lista „másik fiókú példány → másik azonosító” mondata nem mérhető (a fiókot a motor nem ismeri; a `jira` és a
  `confluence-docbridge` szándékosan közös nevet használ): a motor kiírja, melyik meglévő példány használja ugyanazt
  a nevet, a doksi ezt mondja. Előrehozva a `P7`-ből: az `install-plugin.sh` / `.ps1` és az `install-helper.py`
  öt „következő lépés” üzenete (`./alespec plugin setup <kód>`) — a doksi ebben a commitban már ezt írja. A
  `lang-parity-check.py` script-üzenet előtagjai közé a `plc_` és a `cli_` (a 11.5 a rövid `plc_no` → „nem”
  értékre tévesen jelzett). Doksi: `plugins.md` (hu, en) — új *A `./alespec plugin` parancsok* szakasz, az ábra,
  az install-szakasz, a titkok, a kérdések helye, a Sonar-váltás, az `instructions.md`, a `jira` / `knowledge-base`
  / `confluence-docbridge` / `testmo` / `zap` szakaszok és a recept; a két script-tábla. T0: `alespec-cli/plugin-setup-all`
  (mind a 14 kód `--answers`-szel, E2), `plugin-manage` (E4 és a hibaágak), `plugin-update-set` (E15); a TTY-ág
  egy ál-terminálban kézzel kipróbálva. A 92 érintett T0-eset, a paritás (alap és `--strict`), a doksi-fa, a
  termékszöveg, a teljesség zöld.

- 2026-12-07 — `P4` kész: az alapértelmezett ágens — `install.sh` / `install.ps1` `--default-agent` / `-DefaultAgent`
  és a kérdés (csak ha a projektben már van másik platform), a `.alespec-env/agent.local.env` és a `.gitignore`-sora,
  `./alespec agent show|set`; `agent_call.py` öt platform-ággal (`claude -p`, `codex exec`, `copilot -p`,
  `cursor-agent -p`, `agy -p`), a kimenet egy fájl, egy újrapróba, utána a tartalék; M8 (`instructions.md`), M9
  (eszközlista), M10 (`setup <kód> "<kérés>"`), `--no-model` / `ALESPEC_NO_MODEL`. A `models.json` `codex.ci_agent`
  (`gpt-5.6-luna`, `medium`); a telepítő minden platform nyilvántartásába a `ci_agent` kulcsot írja. Eltérés a
  listától: a `CI_AGENT_SECTION` nem bővült a `codex`-szel (annak a CI-ághoz rendelt szakaszok a táblái, Codex
  CI-ág nincs); a `codex` értékét az új `PLATFORM_CI_SECTION` táblán át ugyanaz az ellenőrzés méri. **Mérések:**
  a `codex exec` kapcsolói (`codex-cli` 0.147.0, `--help`): `--sandbox workspace-write`, `--skip-git-repo-check`,
  `-C`, `-m`, `-c model_reasoning_effort=…` (értékek: `none`…`xhigh`). Az M9 — a háttér-munkamenet látja-e a
  projekt MCP-szerverét (saját stdio-szerver a projekt konfigjaiban): claude igen (10 s), antigravity igen (21 s),
  codex egyet sem (12 s), copilot csak a felhasználói szervereket, a projekt fájljáét nem (17 s), cursor nem
  mérhető (nincs belépve) — ezért az M9 csak claude-dal és antigravityvel hív, máshol rögtön a kézi lista (a
  `SEES_PROJECT_MCP` tábla, a kiírás megnevezi az okot). Egy `codex exec` effort-próba (`bogus` értékkel) a
  kapcsolók mérésekor egy apró, valódi modellhívást indított — nem ismétlődik. **Talált termékhiba, javítva:** az
  `antigravity.ci_agent` modellje (`gemini-3.8-flash-medium`) az `agy` 1.5.22 listájában már nincs, az `agy`
  hibával állt meg. Mérve (300 szavas válasz, közepes szint): hydrogen 23 s, neon 42 s, carbon 48 s → az új alap a
  `gemini-4-hydrogen-medium`; a `models.json`, a telepítő hibaüzenetének példája, a `model-selection.md` és a
  `centralized-ci.md` (hu, en) igazítva. Doksi: `model-selection.md` (codex sor, a `ci_agent` a `./alespec`
  modellje), `platform-integration.md` (a hívás, az exit kód, az MCP-mérés), `installation.md` (a kapcsoló-sor,
  az alapértelmezett ágens bekezdése, az `agent.local.env` nem követett), `plugins.md` (a modell a beállításban,
  `setup <kód> "<kérés>"`), `env-readme.md`, a két script-tábla, az `alespec-install.json` leírása. Tesztek: T0
  `alespec-cli/ci-agent-registry`, `agent-default` (E5, E17), `agent-model-calls` (E6, E16, a codex argv, az M9
  kihagyása Codexnél), `agent-m9-tty`; bats `T1-123` zöld; a Pester `T1-123` megírva, de PowerShell nincs a gépen,
  nem futott. A teljes T0 (`20261207T223303Z-dev`): 543 zöld, 146 piros — 144 telepítési
  eset csak a referencia-manifest miatt (a `P8` fogadja el, lásd `P1`); a `T0/completeness` hiányát (a
  `--default-agent` érték nélküli hibája) a bats `T1-123` pótolta; a `notify-plugins/validate-selftest` a `P2` óta
  elavult állítást tett (`lang/` mappa nincs) — mostantól csak a `setup.json` állhat ott; mindkettő újrafuttatva, zöld.
- 2026-12-07 — `P5` kész: `alespec_doctor.py` (az `alespec_cli` tölti be) — `./alespec doctor` (Python, a platformok
  nyilvántartása és keretfájljai az `alespec-version.py --verify`-jal, a nyilvántartás nélküli scripts-mappa hiba,
  a plugin-kódok és -példányok, a `conventions.md` formátum-jelölője, az alapértelmezett ágens CLI-je, a git-remote
  hitelesítő adat nélkül; minden hiba alatt a javító parancs; `exit 1` hibánál), `./alespec secrets` (a példányok
  `*_env` nevei, honnan jön az értékük — környezet, fájl, üres hely, sehol —, kell-e a CI-ben; érték soha; `exit 1`,
  ha egy nincs beállítva), `./alespec test <kategória> [local|remote]` (az UTC mappa és a `run-tests.py
  --table-source conventions --only`; kategória nélkül a deklarált kategóriák, `exit 2`; leltár esetén a záró sor a
  `/as-run-tests`-et ajánlja). A `test-runs/latest.json`-t mostantól a `run-tests.py` írja minden `test-runs/` alatti
  futás végén (`update_latest`: csak a lefutott kategóriák kulcsa változik); a `/as-run-tests` 7. lépése ezt olvassa.
  A segéd-skill leírásában a `./alespec test` is (`descriptions.json`, hu, en). Doksi: `installation.md` (a három
  parancs), `living-docs.md`, `alespec-sdlc.md`, `skills-and-agents.md` (hu, en), a két script-tábla, a `run-tests.py`
  sora. Eltérés: a `living-docs.md` fejlécét nem bővítettem a `./alespec test`-tel, mert a `cycle-artifacts.md` a
  horgonyára hivatkozik (a doksi-fa ellenőrzés jelezte); a parancs a szakasz szövegébe került. T0: `alespec-cli/doctor-secrets`
  (E8), `alespec-cli/test-latest` (E7) zöld; az érintett 53 eset, a paritás (alap, `--strict`), a doksi-fa, a
  termékszöveg zöld. A teljes T0 (`20261207T225226Z-dev`): 547 zöld, 144 piros — mind a 144 a
  telepítési eset referencia-jegyzéke (a `P1` óta várt eltérés, a `P8` fogadja el).
- 2026-12-08 — `P6` kész: `setup-engine.py` (állapotgép a lemezen) és a `./alespec setup-engine` (`setup_engine_cli.py`).
  `next [--section] [--update] [--json]` a kérdést kontextussal, lehetőségekkel, ajánlással és az okával adja (repóból
  felismerve · a modell javaslata · a keret alapértéke); `answer <id> <érték>` (`ok` = az ajánlás; `answer table ok` = a
  javasolt értékes tábla egy jóváhagyással; `answer --answers <lap>` sorban az első hiányzóig, ott `exit 1`); a mag és az
  előfeltétel nem lehet `undecided` (`exit 2`). Állapot: `setup-state.json`; a modell javaslatai (M1–M7):
  `setup-proposals.json` (`{"<id>": {"value", "reason"}}`, a sémán kívüli bejegyzés figyelmeztetéssel kimarad); a `table`
  a `conventions-pending.md`-t írja (a `**Dátum:**` sorral). `render`: a `conventions.md` a `conventions-template.md`-ből,
  amelyet a telepítő a projekt nyelvén a scriptek mellé ír (`write_conventions_template`) — eltérés a 3. fejezet
  `alespec-blocks/` gondolatától: a `lang-keys.json` mintája egyszerűbb, és a skill-hívások előtagját a motor teszi rá —;
  szakasz-módban a meglévő fájl; a `specs/test-conventions.md`, a `VERSION`, a `.gitignore`, a `secret-exceptions.txt`, az
  `alespec-issue.env`, a `sonar-local` és a `command` példányok a `plugin setup`-pal; `--update`: `conventions-check.py
  upgrade --apply`. `check`: `conventions-check.py values`, `run-tests.py --deploy-state --allow-undecided` és `--lint`,
  `plugin_loader.py list`, az `/as-add-cycles` belépője, a próbák (a provider CLI hozzáférése, `plugin check --all`, a
  `.ci` önellenőrzése — figyelmeztetésként), a mezők ellentmondásai. `finish`: a `setup-branch.py`-on át (a fő ágon soha
  nem commitol — az első próbán a commit még a `main`-re ment, ezért került be), `cycle-01: 00-project-setup`, a nyitott
  sorok a parancsukkal, az állapotfájlok törölve. A provider a nyilvántartás `git_provider` mezőjéből jön (ugyanaz, amit az
  `alespec-version.py --json` ad). Doksi: a két script-tábla, a `.alespec-requests/` és a `lang-keys.json` mondata, a
  `requests-readme.md` (hu, en). T0: `alespec-cli/setup-engine` (E9: a félbehagyott, majd a teljes válaszlap — nem kérdez
  újra —, `values` és `--deploy-state` `exit 0`, `check` zöld, `finish` a `feature/project-setup` ágon, a javaslat-fájl
  sémája, a szakasz-mód, a `frissítés` 7 → 8) zöld; a `se_` előtag a paritás-ellenőrző script-üzenetei közé. A teljes T0
  (`20261207T231101Z-dev`): 547 zöld, 145 piros — 144 a telepítési manifest (a `P8` fogadja el), egy a
  `static/script-messages` (két argparse-súgó a nyelvi táblán kívül) — javítva, újrafuttatva, zöld.
- 2026-12-08 — `P10` kész: a modul-felismerők, a munkakönyvtár, a stack-alapértékek, a `planned` build-sorok és a `9`-es
  formátum. A motor (`setup-engine.py`) a modulokat a build-fájlokból ismeri fel (a gyökérben, vagy egy szint mélyen),
  stackenként (Maven, Gradle, Angular, Node, Python, .NET, Go, Rust) javasol parancsot, eredményfájlt, teszt-globot és
  verzió-szinkront, modulonként egy futtatási sorral (`unit-<mappa>`) és egy új `run_workdir.<kategória>` kérdéssel; a
  hiányzó build vagy riportoló (például a `karma-junit-reporter`) mellett a sor `planned — <parancs>`, a `finish`
  felsorolja; a verzió-szinkron próbája (a `00` régi 11. pontja) soronként a modul mappájából fut — a `00` T11-sora és a
  11. pont szövege a `P7` vékony skilljébe megy (a lista a `00:190` / `:379` átírását a `P10`-be tette; a motor már
  végzi). A `Munkakönyvtár` oszlop a futtatási és a riport-tábla végén, a `plan.md` gépi táblájában is (Q6):
  `doc_parsers.py` (`row_workdir`, `planned_command`, `WD1`), `run-tests.py` (soronkénti `cwd`, abszolút `{round}`; a
  `planned` sor `exit 2` a javító paranccsal), `report-gate-check.py` (6 oszlop; a lefutott kategória `planned` sora
  `exit 1`), `version-bump.py` (a verzió-szinkron kis táblája, soronként a munkakönyvtárból; `planned` → `exit 1`),
  `analyze-gate-check.py` (a TP4/b séma-szövege), `contract-guard.py` (a jóváhagyott terv sorának munkakönyvtár-váltása
  szerződés-változás; az oszlop `—`-vel hozzáadása nem), a `command` plugin `cwd` beállítása (1.2.0). A `plugin-run.py`
  nem változott: a `cwd`-t a pluginra hagyja (a `command` plugin `run.py`-ja kezeli). A `main-ahead-check.py` sem változott: a `planned` soron a belépő szándékosan
  nem áll meg (L36-D13), a `07` / `09` kapuja a `run-tests.py` / `version-bump.py` / `report-gate-check.py`-ban van. Az
  `f_builds_build` mező (`03a`, `03b`), az `01` tétele (`conventions-check.py planned`), a quick-flow belépőjének mondata
  (`context-check.md`). A formátum `9`: `conventions-check.py upgrade` 8 → 9 (az üres oszlop, a mezőből egysoros tábla).
  Közben talált hiba (a `P6`-ból): a `se_c_version_sync` szövegében álló `{version}` a `next` kérdésnél `KeyError`-t
  dobott — `{{version}}`-re javítva. A termékkódból a kör-azonosítók (`L36-D12`/`D13`) kikerültek (`product-text-check`).
  Doksi: `conventions.md` (a jelölő `9`, a verzió-tábla, a `Munkakönyvtár` és a `planned` bekezdése), `cycle-artifacts.md`,
  `living-docs.md`, `skills-and-agents.md` (az „utolsó” szó nélkül), `alespec-sdlc.md`, `full-flow.md` (a buildet építő
  ciklus), `lightweight-flow.md`, `troubleshooting.md` (három sor és a `WD1` a szójegyzékbe), `upgrade.md`, `plugins.md`
  (`cwd`), `centralized-ci.md` (a verzió-szinkron táblája — a lista nem sorolta, de a régi mezőt írta), a
  könyvtárszerkezet és a `meta-improve-prompts.md` `03b`-sora, hu és en. T0 (új modul: `tests/lib/t0workdir.py`):
  `setup-engine/two-modules` (E12), `setup-engine/empty-repo` (E13, a telepített `as-quick-flow` ≤ 445 sor mindkét
  nyelven), `setup-engine/stacks` (E18), `conventions-check/upgrade-9` (E14), `run-tests/workdir` (E19),
  `run-tests/planned-gates`, `version-bump/workdir-rows`, `plugin-run/command-cwd`, `contract-guard/workdir` — zöldek; a meglévő esetek mintái és
  a `tests/t0-data/after-03b-hu` mintaadat a `9`-es formátumra. A teljes T0 első futása (`20261207T233733Z-dev`) a saját
  `run-tests/workdir` esetemen bukott (az előre megírt `r.xml` régebbi volt a futás kezdeténél — tesztelési hiba, a
  fixture most a futás közben írja; az analyze-kapu `spec.md` nélkül nem is futott — pótolva); a második
  (`20261207T234844Z-dev`): 557 zöld, 144 piros — mind a telepítési manifest (a `P8` fogadja el).
- 2026-12-08 — `P7` kész: a vékony `/as-project-setup`. A skill (hu, en) a beállítás motorja és a felhasználó közti közvetítő: a motor kérdez (`next --json` / `answer` / `table` / `render` / `check` / `finish`), a modell az ítéletes lépéseket a `.alespec-requests/setup-proposals.json`-ba írja (M1–M7); a `plugins` / `<példány>` / kód ág és a `git-preflight` include kikerült; a `00` régi T11 / 11. pontja a motorban fut (a `P10` óta). Telepítve 309 (hu) / 311 (en) sor (E10, ≤ 500); a quick-flow 443 sor. A `lang/{hu,en}/00-project-setup.md` holt kérdés-horgonyai törölve (465 → 409 sor); a `conventions-sablon` horgonyt marker helyett a telepítő és a motor olvassa — a `lang-parity-check.py` `installer_read` halmazába került; a `sections:plan_deployment` a 11.5 literál-próbájának kivétele lett (a hu `Telepítés kipróbálása…` mezőnév téves riasztás, eddig egy most törölt en mondat takarta). A hivatkozások `./alespec plugin …`-ra: a `shared` include-ok, a `06`, az `as-reviewer`, a `plugins-readme`, minden gyári plugin `run.py` javító szövege, az `mcp.md` / `agent.md`, a `status-keys.json` (a lista ~30 helyet sorolt; a grep a `status-keys.json`-ban további hatot talált: `cc_up_plugin_row`, `pl_instance_name`, `pl_tree_more`, hu és en — javítva). `descriptions.json` / `argument-hints.json` a `plugins` argumentum nélkül (146 / 141 karakter); `RETIRED`: `/as-project-setup plugins` és `setup_plugin.md`, indokkal. Doksi: `skills-and-agents` (a `00` sora újraírva, új tábla: *A projekt parancssora: `./alespec`*), `conventions` (a futás leírása, a szakasz-szavak a motor szerint — a `notification`, `code-analysis`, `sonar`, `plugins` szó megszűnt, a lista nem sorolta), `troubleshooting`, `quality-gates`, `centralized-ci`, `plugins` (a javító oszlopok, a MORE FACTORY blokk), `installation`, `full-flow`, `upgrade` (a `knowledge-base` / `jira` / `sonar-remote` sorok — a lista a `P9`-be tette, itt javítva), a könyvtárszerkezet `00` sora és a `meta-improve-prompts.md` két `00` sora, hu és en. Az E10 grepje tiszta (csak a `RETIRED`, a `plugin_loader` régi-kód hibája és a `pl_setup_old` marad). T0: a régi skill-szövegre vagy a régi javító parancsra épülő hat eset az új helyre igazítva (`main-ahead-check/plugins-only` — a félkész fájl jelölőjét ma a CLI írja, a skill-minta próbája okafogyott —, `plugin-run/secret-identifier`, `doc-parsers/reference-pointers`, `jira/setup-text`, `factory-plugins/command-two-instances`, `webhook/check-secret`, `jira/preflight-secret`). A teljes T0 (`20261208T000858Z-dev`): 551 zöld, 150 piros — 144 a referencia-manifest (`P8`), a többi hat a fenti, javítás után zöld; a teljesség üres.
- 2026-12-08 — `P8` kész: a tesztek összefésülése. A T0 `plugins-only` esete (`_mac_plugins_only`) már a `P7` commitjában az új parancsra állt (különben a `P7` piros lett volna; a lista a `P8`-ba tette). A végigfutás `00` válaszlapja (`tests/answers/00-project-setup{,-testmo}.{hu,en}.md`) a vékony skillhez: a záró commit előtt az ágens szó szerint futtatja a `./alespec plugin disable 01-sonar-local` és a `./alespec plugin setup command --name fake-check --set cmd=true --set @run=validate_scan --set where=everywhere --yes` parancsot (egy telepítésen kipróbálva: `02-fake-check`, `validate_scan` 20, `check` PASS); az `e2e.py` megjegyzése és a `framework-development.md` 6.6 leírása ehhez igazítva (a végigfutás ebben a körben nem fut, `L36-D10`). A `T0/completeness` üres. Az E1–E9 és az E15–E17 esetei a `P3`–`P6` commitjaiban készültek (`alespec-cli/*`, `setup-engine/*`, `plugin-setup-all`, `plugin-manage`, `plugin-update-set`, `agent-*`, `doctor-secrets`, `test-latest`, a `factory-plugins` régi-kód esete), a `P7` teljes T0-jában zöldek — most kipipálva. A referencia-manifest elfogadva (`20261208T002132Z-dev`, `--accept`): 144 kombináció, mind változott — a gyökér `alespec` / `alespec.ps1`, az új scriptek (`alespec_cli.py`, `alespec_plugin_cli.py`, `agent_call.py`, `alespec_doctor.py`, `setup-engine.py`, `setup_engine_cli.py`), a 14 kód `setup.json`-ja a `setup_plugin.md` helyett, a vékony `00` skill, az átírt include-ok és a telepített doksi. Mivel a manifest a `.alespec-docs/`-ot is hordozza, a `P9` doksi-változásai után újra el kell fogadni (a `P9` commitjában).
- 2026-12-08 — `P9` kész: a dokumentáció maradéka és a söprés. `troubleshooting.md` négy új sora (a `./alespec` Python nélkül, platform-mappa nélkül, a `doctor` hibái, a nem interaktív modellhívás tartaléka — a szövegek a burok és a `status-keys` üzeneteiből); `upgrade.md` négy új sora (a példányok `./alespec plugin`-nal, a régi `setup_plugin.md`-s kód frissítése, a `doctor`, az `agent`) és egy bekezdés a főverzió-váltásról (a `19–24`. és a `37`. sor már a `P7`-ben); `quick-start.md` a `./alespec help` mondata, és a beállítás leírása a motorra (a „legfeljebb hat fő kérdés” már nem igaz); `README.md` / `README-HU.md`: a telepített Python-fájlok száma mérve 62 (45 önálló script, 16 modul, a `sonar-local` `run.py`-ja — a régi szöveg 50-et írt, a korábbi körök óta is elavult volt), a `./alespec` mondata, a példányok `./alespec plugin setup`-pal. A `README`, `concepts`, `routes`, `cycle-artifacts` `/as-help` / `/as-cycle-status` / `/as-version` sorai mérve igazak (a skillek megmaradtak), nem változtak. A söprés (`setup_plugin`, `as-project-setup plugins`, `<példány>` argumentum, `static-checks.py`, a „legfeljebb 5 / hat mag-kérdés”) a `docs`, a README-k, a könyvtárszerkezet és a `prompts` alatt: csak az `upgrade.md` átvezető sorai és a `plugins.md` régi-kód mondata maradt. Mivel a telepített doksi a referencia-manifestben van, a manifest újra elfogadva (`20261208T002558Z-dev`, 144 zöld). A kör angol összefoglalója a `meta-improve-history-hu.md` *Round summaries* szakaszában. Ellenőrzések: `lang-parity-check` (alap, `--strict`), `docs-tree-check`, `product-text-check --check` zöld.
- 2026-12-08 — A keret-teszt (`--auto --plan`) a Felhasználó kérésére kétszer is leállítva (`20261208T002819Z-auto`, `20261208T003318Z-auto`, összesítő nélkül); helyette csak a kör új és módosított T0-esetei futottak a `41c3fbd`-n: 33 eset, mind zöld (`alespec-cli/*` 14, `setup-engine/*` 3, `conventions-check/upgrade-9`, `run-tests/workdir`, `run-tests/planned-gates`, `version-bump/workdir-rows`, `plugin-run/command-cwd`, `contract-guard/workdir`, `main-ahead-check/plugins-only`, `plugin-run/secret-identifier`, `doc-parsers/reference-pointers`, `factory-plugins/*` 4, `webhook/check-secret`, `jira/preflight-secret`, `jira/setup-text`); a telepítési referencia-lista 144 zöld (`20261208T002558Z-dev`). A kör állapota `Végrehajtás alatt` marad: a `Végrehajtás kész` és a `can-merge` zöld `--auto --plan` futást kér.
- 2026-12-08 — Élő próba az `adam-demo`-n (a Felhasználó kérésére; `live-l36` ág, mentés: `live-l36-before`). `install.sh --platform copilot --prompt-lang en --project-lang en --sdd-mode centralized --ci-agent none --force`: a gyökérbe került az `alespec` / `alespec.ps1`, a régi `setup_plugin.md`-k kikerültek a kilenc telepített kódból, a `.gitignore` az `agent.local.env` sorát kapta; a `./alespec help`, `doctor` (egy várt hiba: a `conventions.md` 8-as), `secrets` (a négy név beállítva, érték nélkül), `plugin list` és `plugin check --all` (11 REST-es példány élesben PASS) rendben. (Egy első, `--sdd-mode` nélküli `--force` a doksi szerinti `isolated` alapértékkel a `.ci/`-t törölte — a parancsom hibája, nem a terméké; a helyes kapcsolókkal újratelepítve.) A `./alespec plugin setup` élesben, a meglévő példányokkal egyező válaszlapokkal: `sonar-remote` (1), `testmo` `both` (2), `jira` `follow` (3), `confluence-docbridge` `both` (2), `knowledge-base` (1) — mind `✓`, a `check` élesben PASS (a `knowledge-base` MCP-`check`-jét a modell végzi az ágensben), a közös titok-név jelzése megjelent. **Talált hiba (javítva):** a `plugin setup` a `conventions.md` referencia-sorát (LLD / HLD / Generated docs) akkor is újraírta, ha az URL ugyanaz volt — a sor magyarázó farka elveszett, és a fájl végi üres sor is; a `write_conventions` most csak a változott értékű sort írja (a mutatók listáját a `reference_pointers`-szel veti össze), és a fájl végét megtartja. Új T0: `alespec-cli/plugin-conventions-keep`. Élő újrapróba (visszaállítás, újratelepítés): a `conventions.md` változatlan, a két példány PASS. A kilenc próbapéldány a `./alespec plugin delete --yes`-szel törölve, az `adam-demo` a 12 eredeti példánnyal. Ellenőrzések: `lang-parity --strict`, `product-text-check`, a teljesség, az `alespec-cli/*` és `factory-plugins/*` 19 esete zöld; a manifest újra elfogadva (`20261208T004344Z-dev`).
- 2026-12-08 — Élő próba Copilottal az `adam-demo`-n (a Felhasználó kérésére), 1. szög: a meglévő, 8-as `conventions.md` frissítése (`/as-00-project-setup update`, Copilot CLI 1.0.121). Az átalakítás helyes (a két tábla `Munkakönyvtár` oszlopa, a verzió-szinkron táblája, a jelölő 9). **Talált hiba (javítva):** frissítéskor és szakasz-módban a motor válaszai között nincs `vcs` (nem kérdés), ezért a `setup-engine finish` csendben kihagyta a commitot („commit nem készült”), és mégis törölte az állapotot — az ágváltás után nem volt mit befejezni, a Copilot kézzel commitolt. A `finish` most a tárolóból dönt, ha a `vcs` nincs a válaszok között; a frissítés üzenete `chore: project setup — update`. A T0 `alespec-cli/setup-engine` esete a szakasz-mód és a frissítés `finish`-ét is méri (a javítás nélkül piros). A manifest újra elfogadva (`20261208T071713Z-dev`, 144 zöld).
- 2026-12-08 — Élő Copilot-próba, 2. szög: üres projekt a `main`-ről (csak a `docs/time-service-openapi.yaml`; nincs `pom.xml`, `VERSION`, `conventions.md`), a telepítés commitolatlan fájljaival. A `/as-00-project-setup` első kérdése (a dokumentum-pluginok előbb) jó; az A ágon a `./alespec plugin setup confluence-docbridge` / `knowledge-base` / `jira` élesben PASS, a `plugins-only` `conventions.md` létrejött, a `plugin list` a horgonyok szerint helyes. **Talált hibák (javítva):** (1) a motor egyesével adta a kérdéseket (32 kérdés, 32 üzenet), a skill ötös kört ír elő — új `next --round [N]`: a következő legfeljebb öt kérdés, a későbbieket az ajánlott válaszokból számolva (a tárolt alakban: a lista-válasz előbb karakterenként bomlott, `run_command.u` lett — ez is javítva); a skill 3. lépése (hu, en) erre, a `skills-and-agents` sora egy mondattal; (2) üres repóban a nyelv válaszát csak pontos szóra ismerte fel — a „Java 21” vagy a kérdés kérte „Java (SQL)” alak mellett nem lett `planned` build-sor és verzió-szinkron; most az első szóból is, és a futtatókörnyezet / csomagkezelő / build / teszt-keret ajánlása a nyelv stackjéből jön („a nyelv válaszából — build-fájl még nincs, az első ciklus építi” indokkal); (3) a skill M1 lépése (hu, en): üres repóban a nyelv / framework / konténerizálás javaslata a dokumentációból (LLD) — a Copilot előtte „a keret alapértéke” mellett kérdezett; (4) a név közepén `openapi` szót hordozó leíró (`time-service-openapi.yaml`) nem lett API-referencia; (5) a `knowledge-base` példány mellett a tudásbázis sorára `—` volt az ajánlás (a példány forrás nélkül maradt volna) — most nincs ajánlás, a motor a gyökéroldalt kéri; (6) a `plugins-only` fájl plugin-írta LLD / HLD / tudásbázis / Confluence sorát a motor nem ajánlotta (a `—` válasz a renderben felülírta volna) — most a meglévő sor az ajánlás; (7) a keret állandó alapértékei (`0.1.0` verzió, `squash`, `local` …) „a repóból felismerve” indokkal jelentek meg (ez okozta a verzió körüli zavart) — most „a keret alapértéke”; (8) a skill 5. lépése: a fő ágról a `finish` maga hozza létre a beállítás ágát (a Copilot ágváltást kért). T0: `alespec-cli/setup-engine` (kör, indokok), `setup-engine/empty-repo` (nyelv-alak, stack-ajánlás, OpenAPI, kör-lista, tudásbázis), új `setup-engine/plugins-only-refs` — zöldek; `lang-parity` (alap, `--strict`), `docs-tree`, `product-text-check`, a teljesség zöld; a manifest újra elfogadva (`20261208T073854Z-dev`, 144 zöld).
- 2026-12-08 — Élő Copilot-próba, 2. szög, a beállítás vége: a tábla jóváhagyása után a `render` / `check` / `finish` a fő ágról magától nyitotta a `feature/project-setup-2` ágat, a telepítés commitolatlan fájljait külön commitba tette (`chore: ale-spec install files`), a `conventions.md` (formátum 9, `planned` teszt-, riport- és verzió-szinkron sorok), a `VERSION` (`0.1.0`), a `specs/test-conventions.md` és a `07-sonar-local` példány a `cycle-01: 00-project-setup` commitba került; a `doctor` hibátlan; nem akadt el sem a `pom.xml` hiánya, sem a commitolatlan fájlok miatt. **Talált hibák (javítva):** (1) a jóváhagyó tábla a szerkezetes válaszokat nyers JSON-ként mutatta (`{"required": true, …}`, `[]`) — új `shown()`: a válasz-alak (a riport-sorok `a | b | …`, a verzió-szinkron, a deploy-feltételek, `none`), a mentés üzenetében is; (2) a `check` egy ✓ sor részleteként a `run-tests.py` stderr-jének titok-betöltés jelzését (`.alespec-secrets/: <nevek>`) mutatta, a Copilot ebből „üres titkokat” jelentett (a titkok be voltak állítva) — a `_last` ezt a sort kihagyja; (3) a Copilot kihagyta a validálás ellenőrzéseinek és a Testmónak a kérdését (a skillben a számozott folyamaton kívül állt) — az 5. lépés (hu, en) a `finish` előtt kéri. T0: `alespec-cli/setup-engine` (a tábla nem nyers JSON), `setup-engine/empty-repo` (a titok-jelzés; a javítás nélkül piros) — zöldek; a manifest újra elfogadva (`20261208T074747Z-dev`).
- 2026-12-08 — Élő Copilot-próba, 2. szög tisztán, elölről (a `main`-ről, `git clean`, a `local.env` érintetlen; `install.sh`, `install-plugin.sh`, öt kód `./alespec plugin setup`-pal, mind PASS): a beállítás ötös körökben végigment, az LLD / HLD / API / Confluence ajánlása helyes, a `planned` sorok megmaradtak, az ellenőrzések kérdése a `finish` előtt jött (a `sonar-remote` és a két `testmo` példány a commitba került); a beállítás MR-je (`!8`) a `/as-create-pr`-rel nyílt, a „humán” merge után a `/as-finish-pr` a `main`-re állt; a `/as-add-cycles` létrehozta a roadmapet (két ciklus) és a `cycle-01-health-endpoint` ágat, a `cycle-design-input.md` a buildet építő kötelező tétellel. **Talált hibák (javítva; a javítás egy részét a Felhasználó commitolta közben: `8de4ebd`):** (1) a Copilot az elfogadott `planned — mvn -q test` ajánlást az előtag nélkül adta vissza — a `pom.xml` nélküli projektben a sor valódi parancs lett volna, és a `check` elbukik; a motor (`keep_planned`) a tervezett alakot tartja, üres repóban a build-eszköz (`mvn`, `gradle`, `npm` …) minden parancsát tervezettként tárolja (az ajánlás nélküli `integration` kategória `mvn -q verify`-ja is), a skill 3. lépése: az elfogadott ajánlás `ok`-ként megy vissza; (2) az `install-plugin.sh` öntesztje a több szerepű kódnál (`confluence-docbridge`, `jira`) „a kód rendben, de ezen a gépen nem futna” figyelmeztetést adott — a beállítás hiánya nem gép-hiba: új `pl_selftest_config` üzenet; (3) a `01` lezárása (`phase-commit --phase 01` / `01-repair`) nem mérte az SRC1-et a roadmap-blokkon: a Copilot kihagyta a Források-mezőt, és ez csak a `02` kapujában derült ki, ahol a skill a roadmaphez nem nyúlhat (a `01` C módjával javítva) — a lezárás most megáll (`pcm_src1_roadmap`). T0: `setup-engine/empty-repo` (a tervezett alak, a build-eszköz), `factory-plugins/shape-and-text` (az önteszt), új `phase-commit/src1-roadmap` — zöldek; a 37 `phase-commit` eset zöld; `lang-parity --strict`, `product-text-check`, a teljesség zöld; a manifest újra elfogadva (`20261208T081201Z-dev`).
- 2026-12-08 — Kézi próba (a Felhasználó, `onsite/adam-demo`): a `./alespec plugin setup jira` Jira-címének a Felhasználó a backlog címét adta (`…/jira/software/projects/SCRUM/boards/1/backlog`); a plugin ehhez fűzte volna a `/rest/api/…` utat, és a `check` csak általános „Check base_url” hibát adott volna. **Javítva:** a `setup.json` kérdésmezője `normalize: jira-root` (a `plugin_loader` sémája ismeri, csak `url` típuson), a CLI `jira_root()`-ja bármelyik Jira-oldal címéből a gyökeret vágja le (Cloudon a host; Data Centeren a felület első ismert útja előtti rész, a kontextus-úttal), és kiírja (`plc_url_root`); a kérdés súgója és a `plugins.md` (hu, en) ezt mondja; a `jira` 1.1.3. T0: új `alespec-cli/plugin-jira-root`; a `jira/*` és az `alespec-cli/*` esetek zöldek; `lang-parity --strict`, `docs-tree`, `product-text-check` zöld; a manifest újra elfogadva.
- 2026-12-08 — Kézi kérés (a Felhasználó): a cím-bevitel és a titkok kezelése legyen egyforma minden pluginon, és a `./alespec` legyen könnyebben bejárható (először Tab-kiegészítés készült — a Felhasználó visszavonatta, helyette menüt kért). **Cím:** a `normalize` szabály általános lett (`plugin_loader.SETUP_NORMALIZERS`): `jira-root` (a gyökér mellett a `project_key`-t is javasolja a `/projects/<KULCS>` / `/browse/<KULCS>-n` útból), `site-root` (`testmo.instance`: séma + host, a `project_id` a `/projects/view/<n>` / `/repositories/<n>` útból), `url-host` (`sonar-remote.host`: a beillesztett címből a host, és kitölti a már megkérdezett `scheme`-et, a `port`-ot, a `path_prefix`-et, a `project_key`-t az `id=` paraméterből), `confluence-page` (a `confluence-docbridge` LLD / HLD / publish címei: a szerkesztő útja és a paraméterek nélkül; a rövid `/wiki/x/…` link hibás válasz a teendővel); a kiolvasott többi válasz a későbbi kérdés javaslata, a már megválaszolté (és `update --set`-nél a nem kérdezetté) a példányba kerül, a válaszfájl kulcsa erősebb. **Titok:** a `setup` / `update` vége terminálon a még üres titkokat rejtett bevitellel (`getpass`) kéri, a `.alespec-secrets/` fájljába írja (a meglévő üres sor helyére, különben a `local.env` végére, `0600`; git-követett vagy nem ignorált fájlba nem ír), kiírni sosem írja ki; nem interaktívan nem kérdez. Új parancs: `./alespec secrets set [példány]` — csak a még üreseket kéri, utána az érintett példányok `check`-je. A `00` skill a titoknál ezt ajánlja. **Kapcsolatpróba:** a `jira` `check`-je a CI-n kívül minden példányon hív (`/myself`, majd a `project_key` projektje; 401/403/404 → `FAIL_FATAL` a token teendőjével); az előellenőrzés (`plugin-run.py --preflight`, `AS_PLUGIN_PREFLIGHT=1`) nem hív. A `testmo`, a `sonar-remote` és a `confluence-docbridge` `check`-je már eddig is hívta a szervert; a `webhook` nem (egy próba üzenetet küldene). **Menü:** új `alespec_menu.py` — a `./alespec` paraméter nélkül, terminálban nyilas menüt nyit (csak angolul, a Felhasználó döntése; pár szavas leírás minden sorban, a kiválasztott sor kiemelve, a súgósor a nyilakkal; ←/Esc vissza, `q` kilép): parancsok → alparancsok → telepített kódok / példányok → a parancs fut, előtte a teljes parancssor; Windowson `msvcrt`, máshol `termios`; ágensnek és CI-nek nem jelenik meg (a súgó marad). Mérve: az adam-demóban pty-n a menüből `plugin › setup` a kódokkal, `plugin › check` a példányokkal és `--all`-lal, a `version` lefutott; friss próbaprojekten pty-n a `plugin setup testmo` a `…/projects/view/7` címből `https://acme.testmo.net` + `project_id=7`, a token rejtetten mentve (a kiírásban nincs), a `check` a szervert hívta; a sonar és a jira címe válaszfájlból is helyes. Verziók: `jira` 1.2.0, `testmo` 1.4.4, `sonar-remote` 1.2.9, `confluence-docbridge` 3.0.1. Tesztek: új `alespec-cli/plugin-url-normalize`, `plugin-secret-prompt` (pty), `menu` (pty), `jira/check-connection`; a `jira/preflight-secret` az előellenőrzés kapcsolat nélküliségét méri; az `install-helper/plugins-upgrade` elvárása a korábbi `pl_selftest_config` döntéshez igazítva (példány nélkül nincs önteszt-figyelmeztetés, csak a `plugin setup` teendője). A menü Windowson nincs kipróbálva (ezen a gépen nincs Windows); Git Bash (mintty) alatt a natív Python nem lát terminált — ott a súgó jön, a PowerShell / Windows Terminal a menü helye. A referencia-jegyzék újra elfogadva (szkript-, dokumentum- és plugin-változás).
- 2026-12-08 — Kézi kérés (a Felhasználó), négy pont. **(1) `install-plugin.ps1` interaktív módja Windowson:** a Windows PowerShell 5.1 a natív programnak az üres argumentumot eldobja — a nyilas választó minden rajzoláskor `--marked ""`-et adott (amíg semmi nincs kipipálva), ebből `--marked --cursor 1` lett, és a segéd a pluginlista helyett a használati hibát írta ki (a számos mód ugyanígy). **Javítva:** a `.ps1` az egybeírt `--marked=<lista>` alakot adja, a segéd ezt és az érték nélküli `--marked`-et is elfogadja; a futás idejére a konzol kimenete UTF-8, utána vissza. Windowson nincs kipróbálva (ezen a gépen nincs); az `install.ps1` hívásai nem érintettek. **(2) Gyakorló módban a beállítás csak a legszükségesebbet kérdezi:** a motor (`TRAINING_ASK`) gyakorló telepítésben minden ajánlását maga fogadja el (`auto: training`), és csak az `overview`, `language`, `framework` kérdést (`"ask": true`) és az ajánlás nélkülieket (`"invent": true`) adja — mérve üres repón 9 kérdés, ebből 3 kérdezett; a csak gyakorló telepítésbe kerülő `shared/training-setup.md` blokk: a kitalálandókra a modell válaszol, LLD híján `docs/lld.md`-t ír, a táblát maga hagyja jóvá, a záró üzenet felsorolja a saját döntéseit; a szakasz-mód és a frissítés a rendes úton. **(3) A `00` skill a `./alespec`-kel, nem interaktívan állít be pluginokat:** új `./alespec plugin schema <kód> --json`; a skill *A parancssor* bekezdése: séma → egy üzenetben a kérdések → `.alespec-requests/plugin-<kód>.json` → `plugin setup <kód> --answers … --yes` (a kilépő kódokkal), `update --set`, `check`, `delete --yes` csak megerősítés után; interaktív `./alespec` parancsot nem futtat, a titok értékét a felhasználó adja meg (`./alespec secrets set`). **(4) A már meglévőt nem kéri újra:** a titkoknál a beállítottra csak rákérdez (`már be van állítva … ezt használod? [I/n]`; `n` → az új, a sor cseréje; a környezeti változó marad) — a `setup`, az `update` és a `secrets set` is; a többi kérdés ajánlása egy ugyanabból a kódból meglévő példány értéke, a példány nevével (`FOUND`; a `schema`-ban `from_instance`). Tesztek: új `install-helper/plugin-list-marked-forms`, `alespec-cli/setup-engine-training`, `alespec-cli/plugin-schema`; a `plugin-secret-prompt` a megtartást, a cserét és a meglévő példány ajánlását is méri.
- 2026-12-08 — Kézi próba az onsite próbaprojekten (a Felhasználó), és a nyomában kért változások. **A titok bevitele látható:** a rejtett bevitelnél (`getpass`) semmi sem látszott, a felhasználó azt hitte, nem tud írni vagy beilleszteni — a döntése: sima `input`, csillag és rejtés nélkül; a parancs az értéket utána sem írja ki, csak a `.alespec-secrets/` fájljába kerül (a teszt: a kimenetben legfeljebb a beírás visszhangja). **Oldal-cím a régi példányból:** a 10–12-es jira-példány `FAIL_FATAL — Jira answered non-JSON`-t adott — a meglévő érték ajánlása egy régi példány még le nem vágott backlog-címét hozta, és az Enterrel elfogadott ajánlás a levágáson nem ment át. Javítva: az ajánlott meglévő érték is a kérdés `normalize` szabályán megy át; a jira plugin a HTML-választ a gyökér megnevezésével jelzi (`base_url is a page address … set it to <gyökér>`). **A meglévő példányok értéke:** új példánynál előbb az azonos szerepű (sorszám nélkül azonos nevű) példányé, a legutóbbié, és a `sets`-es kérdésé (hol fut) is. **Már van példány:** a név nélküli `setup` terminálon előbb rákérdez — egy meglévő módosítása (`update`), új példány, vagy kilépés. **Csoportok:** egy beállítás több példánya (a szétágazás) csoport a `.alespec-plugins/groups.json`-ban (`{"groups": [{"id", "code", "choice", "instances"}]}`, a `plugin_loader` `read_groups` / `write_groups` / `group_problems`); a setup az elején kiírja, melyik választás hány példányt hoz, melyik pontokra; az `update` / `delete` / `check` / `enable` / `disable` `--group`-pal az egész csoporton fut (az update a közös kérdéseket egyszer, a példányonkéntit csak ott, ahol érvényes); terminálon egy csoporttag update-je és delete-je rákérdez (`--no-group`: kérdés nélkül csak ez); a `rename` / `delete` karbantartja a fájlt, a `list` és a `doctor` mutatja; a menüben a csoport egy sor a darabszámmal, kiválasztva „all N together” vagy egy tag. **Címlista és címpróba (a séma tulajdonsága, nem a pluginé):** egy `"type": "list", "item": "url"` kérdést terminálon soronként, sorszámmal kér (üres sor: kész; az első sorban a mostanit hagyja; egy sorba szóközzel / vesszővel is több), és minden címet — a `url` kérdését is — a beíráskor kipróbál (`probe_url`, hitelesítés nélkül: elérhető ✓, bejelentkezést kér ⚠, nem érhető el ✗ → csak kérésre marad); a séma `"probe": false`-szal kikapcsolja, a loader ellenőrzi; a teszt helyi HTTP-szerverrel méri. **A kódlista a pluginokból:** a menü a telepített kódokat minden futáskor újraolvassa (egy újonnan telepített a következő futáskor ott van), a név mellett zárójelben a típus (`jira (command)` — a példány- és a csoport-sorban is); a rövid leírás a plugin saját tulajdonsága: új, nem kötelező `summary` a `plugin.json`-ban (ASCII, ≤ 48 karakter, a loader ellenőrzi; híján a `description` első tagmondata) — a menüből a 14 beégetett `code_*` szöveg kikerült, a 14 gyári plugin `plugin.json`-ja megkapta (a még nem léptetett kilenc patch-verziót lépett: agent 1.1.1, gitleaks 1.0.1, knowledge-base 1.0.1, mcp 1.1.1, semgrep 1.0.1, sonar-local 1.0.11, trivy-fs 1.0.1, webhook 1.0.1, zap 1.0.1). **A `normalize` és a `detect` a plugin tulajdonsága:** a keretből kikerültek a szolgáltatásra szabott szabályok (`jira-root`, `site-root`, `url-host`, `confluence-page`, a Sonar-felismerés): a plugin a `setup.json`-jában deklarálja őket (`rewrite`, `require` + a saját `invalid_url` szövege, `keep` — `origin` / `url` / `hostname` —, `path_until`, `path_unless_host`, `extract`; a `detect` beépített tény — `project_name`, `dev_url` — vagy a plugin fájl + minta / érték szabályai), a keret csak értelmezi; a loader validálja (a régi név, a típushoz nem illő `keep`, a nem létező `extract`-cél, a szöveg nélküli `require`, a projekten kívüli fájl `exit 2`); a jira, a testmo, a sonar-remote, a sonar-local és a confluence-docbridge sémája átírva, a confluence hibaszövege a saját nyelvi fájljába költözött; a `plugin schema` a szabályt a belső kiegészítés nélkül adja. **A menü művelet után:** Enter visszavisz a menü azon szintjére, ahol a parancsot választottad (a `plugin` alparancs-szintjére, a főmenüben a parancs sorára), `q` kilép. **A check sora:** zöld ✓ (PASS), piros ✗ (FAIL), sárga – (SKIPPED) — színesen csak terminálon, `NO_COLOR` nélkül. **Angol forrás:** a pluginkezelés fájljainak (`alespec_plugin_cli.py`, `plugin_loader.py`, `plugin-run.py`, `alespec_menu.py`, a plugin `run.py`-ok maradéka) megjegyzései és docstringjei angolra fordítva (a felhasználónak szóló szövegek a nyelvi fájlból maradnak); adat maradt magyarul: az igen/nem válaszok listája és a magyar `conventions.md`-sorcímek mintái. Az onsite próbaprojekten a hat oldal-címes példány `base_url`-je és a `BA` projektkulcs (`AD`) javítva — a 12 jira-példány `check`-je élesen PASS —, majd a Felhasználó kérésére mind a 12 törölve a nulláról induló próbához. **A fejlesztői skill:** az `asdev-create-plugin` (`SKILL.md` 3.7 és 4.) leírja a `summary`-t, a címlistát, a címpróbát, a deklaratív `normalize` / `detect` szabályokat (az `invalid_url` szöveggel), az alapértékek sorrendjét és a szétágazás csoportját; a `templates/` `plugin.json`-ja `summary`-t, a `setup.json`-ja egy `detect`-es, egy `normalize`-os `url` és egy címlista kérdést kapott, a két nyelvi minta a szövegeiket és az `invalid_url`-t — kitöltve a `plugin_loader.py validate` elfogadja. A menü saját szövegei `_t()`-n mennek (nem `ui()`), így a statikus szöveg-ellenőrzés nem keresi őket a nyelvi fájlban. Tesztek: új `alespec-cli/plugin-reuse-previous`, `alespec-cli/plugin-groups`; a `plugin-url-normalize` (a régi oldal-cím ajánlása, a jira jelzése), a `plugin-secret-prompt` (a látható bevitel, a meglévő melletti setup) és a `menu` (a csoport sora) bővítve; a plugin-tesztcsoportok (105 eset) zöldek.
- 2026-12-09 — **Zárás a Felhasználó döntésével:** *„a mostani kört zárjuk, mehet vissza a main-re. nem kell tovább tesztelni és release sem kell”*. A keret-teszt (`--auto --plan`) elmarad; az utolsó teljes T0 zöld (714 eset, `20261208T114902Z-dev`, a `ff7cbb3` állapotán), a nyelvi paritás (alap, `--strict`), a termékszöveg, a doksi-fa és a státusz-tábla zöld. Kiadás nincs. A telepítő tömeges frissítése (a gépen lévő telepítések listája) új körbe kerül (`improve-list37`).
- 2026-12-09 — Beolvasztva a `main`-be (`--no-ff`); a `can-merge` kapu a keret-teszt hiánya miatt zárt volna — a Felhasználó döntése szerint teszt nélkül; kiadás nincs.

## 8. Végrehajtási utasítás

- Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P10` → `P7` → `P8` → `P9` (a `P10` a `P6` felismerőire, a `P7`
  a `P3`, a `P6` és a `P10` motorjára épül).
- Csomagonként egy commit (`feat|fix|docs: improve-list36 Pk — <fél mondat>`); a csomag dokumentációs sorai (9.)
  ugyanabban a commitban, mindkét nyelven.
- Minden szerkezeti promptváltozás mindkét fában (`skills-hu` / `skills-en`, `lang/hu` / `lang/en`);
  `lang-parity-check.py` (alap és `--strict`) minden prompt-commit előtt.
- Megállás: ha egy plugin interjúja nem írható le a sémával (`L36-D2`) — a Felhasználó dönt (séma-bővítés vagy
  modell-lépés); ha a telepített `as-project-setup` nem fér az 500 sorba — a Felhasználó dönt; ha egy teszt termékhibát talál —
  javítás megállás nélkül.
- A kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list36.md`;
  az eredmény a Naplóba.

## 9. Dokumentáció

Mérve (2026-12-07, `grep -rnE` a `docs/hu`, `docs/en`, `README.md`, `README-HU.md`,
`ale-spec-directory-structure.md`, `improvements/framework-development.md`, `improvements/meta-improve-prompts.md`
fában a megváltozó fogalmakra: `as-project-setup plugins`, `project-setup <példány|instance>`, `setup_plugin`,
`plugins-only`, `install-plugin`, `as-project-setup [0-9]{2}-`, `/as-version`, `/as-cycle-status`, `/as-run-tests`, `/as-export-doc`, `/as-help`,
`init-project`). **Minden sor mindkét nyelven** (`docs/hu` és `docs/en`, a két nyitólap), annak a csomagnak a
commitjában, amelyik a változást hozza; a sorszámok a `hu` fára szólnak, az `en` párja ugyanott.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/plugins.md` | `:25` a kód fájljai (`setup_plugin.md`) | `setup.json` + `lang/<L>/setup.json`: mi van benne (kérdés, típus, feltétel, szétágazás) | `L36-D2` (`P2`) |
| `docs/{hu,en}/plugins.md` | `:302–343` *A kód: `install-plugin`*, az ábra `:313–316` | a következő lépés `./alespec plugin setup <kód>`; az ábrán a `/as-project-setup plugins` helyett `./alespec plugin` | `L36-D3`, `L36-D8` (`P3`) |
| `docs/{hu,en}/plugins.md` | `:382–405` a skill-argumentumok, a műveletek, az üres projekt | új szakasz: *A `./alespec plugin` parancsok* (mind a nyolc, TTY és `--answers` / `--set` / `--yes`, példák); az üres projekt az új paranccsal | `L36-D3`, `L36-D8` (`P3`) |
| `docs/{hu,en}/plugins.md` | a hibaelhárító táblák javító oszlopa (`:694`, `:827`, `:898–902`, `:968–973`, `:1060`, `:1180`, `:1276`, `:1283`) | `/as-project-setup <példány>` → `./alespec plugin update <példány>` | `L36-D8` (`P7`) |
| `docs/{hu,en}/plugins.md` | `:486` a kérdések helye; `:565` a Sonar-váltás; `:843`, `:862` az `instructions.md`; `:935`, `:1227`, `:1233`, `:1377–1413` a telepítési receptek | `setup.json`; `./alespec plugin setup <kód>` / `update <példány>`; az `instructions.md` a fejlesztő mondataiból modellhívással vagy sablonból; az eszközlista modellel vagy kézzel | `L36-D2`–`D4` (`P3`, `P4`) |
| `docs/{hu,en}/installation.md` | `:155–159` a kód és a példány | a példányt a `./alespec plugin` kezeli; új bekezdés: a `./alespec` (hely, `alespec.ps1`, Python 3.9) és az alapértelmezett ágens kérdése (`--default-agent`) | `L36-D1`, `L36-D5` (`P1`, `P4`) |
| `docs/{hu,en}/skills-and-agents.md` | `:11` az `/as-project-setup` sora; `:44` | a vékony skill (a motor kérdez, a modell javasol); a plugin-ág nélkül; a `./alespec` parancsai egy új táblában a segéd-skillek mellett | `L36-D6`, `L36-D8` (`P7`) |
| `docs/{hu,en}/conventions.md` | `:9`, `:18`, `:24`, `:31` | a plugin-példányok `./alespec plugin`-nal; a `plugins-only` | `L36-D8` (`P7`) |
| `docs/{hu,en}/troubleshooting.md` | `:12` (`plugins-only`), `:21–47` a plugin-sorok | a javító parancs `./alespec plugin …`; új sorok: `./alespec` nem fut (Python, nincs platform-mappa), a `doctor` kimenete, a nem interaktív modellhívás hibája (tartalék) | `L36-D1`, `L36-D4`, `L36-D8` (`P7`, `P9`) |
| `docs/{hu,en}/upgrade.md` | `:19–24` a plugin-frissítések, `:37` *amit újra beállítasz* | a példány-lépés `./alespec plugin setup <kód>` / `update <példány>`; a telepített plugin-kódok frissítése az `install-plugin`-nal (vagy `install.sh --force`); egy régi `setup_plugin.md`-s kód → a `validate` teendője | `L36-D11` (`P9`) |
| `docs/{hu,en}/quality-gates.md` | `:21` az alap-példányok | a motor hozza létre az `01-sonar-local`-t; a további ellenőrzés `./alespec plugin setup <kód>` | `L36-D7`, `L36-D8` (`P7`) |
| `docs/{hu,en}/centralized-ci.md` | `:729`, `:1033`, `:1103`, `:1156–1159` | `./alespec plugin setup <kód>` / `update <példány>` | `L36-D8` (`P7`) |
| `docs/{hu,en}/platform-integration.md` | `:66` a fő modell hívása | a nem interaktív modellhívás a `./alespec`-ben: platformonként a parancs (a Codexé is), az exit kód nem verdikt; platformonként mérve: a háttérben futó munkamenet látja-e a projekt MCP-szervereit | `L36-D4` (`P4`) |
| `docs/{hu,en}/living-docs.md`, `alespec-sdlc.md` | a `/as-run-tests` és a `/as-export-doc` említése | mellette a `./alespec test` / `export-doc` | `L36-D6` (`P5`) |
| `docs/{hu,en}/README.md`, `concepts.md`, `routes.md`, `quick-start.md`, `cycle-artifacts.md` | a `/as-help`, `/as-cycle-status`, `/as-version` említése | mérve: a skillek megmaradnak, a sorok igazak; a `quick-start.md`-be egy sor a `./alespec help`-ről | `L36-D6` (`P9`) |
| `docs/{hu,en}/conventions.md` | `:9` a formátum-jelölő (a kód ma `8` — `doc_parsers.py:1824` —, az oldal még `7`-et ír); `:136` a deploy állapotai; a teszt-futtatás és a riport szakasza | `9`-es formátum, a `Munkakönyvtár` oszlop; a build-függő sorok `planned — <parancs>` állapota, ki tölti ki | `L36-D12`, `L36-D13` (`P10`) |
| `docs/{hu,en}/full-flow.md`, `alespec-sdlc.md` | a deployert építő ciklus mintája | a buildet építő első ciklus (az `f_builds_build` mező), az `01` tétele | `L36-D13` (`P10`) |
| `docs/{hu,en}/lightweight-flow.md` | a belépő | egy `planned` build-sor mellett előbb teljes ciklus | `L36-D13` (`P10`) |
| `docs/{hu,en}/troubleshooting.md` | új sorok | a fázis megáll egy `planned` build-soron; a régi (`8`-as) formátum → `conventions-check.py upgrade` | `L36-D12`, `L36-D13` (`P10`) |
| `docs/{hu,en}/upgrade.md` | a formátum-váltások | `8` → `9`: az `upgrade` lépései | `L36-D12` (`P10`) |
| `README.md`, `README-HU.md` | `:168` a telepített Python-fájlok száma; az `install-plugin` és a `/as-help` sorai | a szám az új scriptekkel; egy mondat a `./alespec`-ről | `L36-D1` (`P9`) |
| `ale-spec-directory-structure.md` | `:28` `install-plugin`; `:44` a `00-project-setup.md` sora; `:172`; `:228–234`, `:285`, `:314`, `:351` a plugin-fa és a `.alespec-plugins/` | `setup.json`; a vékony skill; a gyökérben az `alespec` / `alespec.ps1`; az új scriptek sorai (`alespec_cli.py`, `agent_call.py`, `setup-engine.py`) a script-táblában; az `init-project` sora változatlan (mérve) | `L36-D1`–`D8` (`P1`–`P7`) |
| `improvements/framework-development.md` | `:197` a végigfutás `00` válaszlapja | a `02-fake-check` az új paranccsal | `L36-D9` (`P8`) |
| `improvements/meta-improve-prompts.md` | a fájl-tábla `00-project-setup.md` sora; a script-tábla; a *How the workflow is built* `00` sora | a vékony skill, a motor, a `./alespec`; új script-sorok | `L36-D1`–`D8` (`P7`) |
| `prompts/lang/{hu,en}/plugins-readme.md` | a példány-kezelés mondata | `./alespec plugin …` | `L36-D8` (`P7`) |
| `docs/{hu,en}/plugins.md` | `:294`, `:657`, `:660`, `:663`, `:1177` (javító oszlop: `/as-project-setup <példány>` / `01-sonar-local`); `:449` a `MORE FACTORY PLUGINS` blokk | `./alespec plugin update <példány>` / `setup <kód>` | `L36-D8` (`P7`) |
| `docs/{hu,en}/plugins.md` | `:463` (a plugin „mind angolul”) | egyetlen kivétel: a `lang/{hu,en}/setup.json`; a `command` plugin `cwd` beállítása | `L36-D2`, `L36-D12` (`P2`, `P10`) |
| `docs/{hu,en}/full-flow.md` | `:234` (`/as-project-setup 01-sonar-local`) | `./alespec plugin update 01-sonar-local` | `L36-D8` (`P7`) |
| `docs/{hu,en}/quality-gates.md` | `:17` (`/as-project-setup <példány>`) | `./alespec plugin update <példány>` | `L36-D8` (`P7`) |
| `docs/{hu,en}/installation.md` | `:48–62` a kapcsoló-tábla; `:151` (a `.alespec-env/` követett) | új sor: `--default-agent` / `-DefaultAgent`; egy mondat: az `agent.local.env` nem követett | `L36-D5` (`P4`) |
| `docs/{hu,en}/skills-and-agents.md` | `:36` (a `/as-run-tests` kimenete) | a `latest.json`-t a `run-tests.py` írja | `L36-D6` (`P5`) |
| `docs/{hu,en}/cycle-artifacts.md` | `:289` a gépi futtatási tábla és a rokon tábla | a `Munkakönyvtár` oszlop mindkét táblában (üres = a gyökér) | `L36-D12` (`P10`) |
| `docs/{hu,en}/living-docs.md` | a cikluson kívüli teszt-futtatás táblája | a `Munkakönyvtár` oszlop | `L36-D12` (`P10`) |
| `docs/{hu,en}/conventions.md` | a verziózás szakasza (a szinkron-parancs) | a verzió-szinkron táblája (modul · munkakönyvtár · parancs) | `L36-D12` (`P10`) |
| `docs/{hu,en}/conventions.md`, `installation.md`, `quality-gates.md`, `troubleshooting.md`, `upgrade.md` | a `conventions-pending.md` említései | mérve: igazak maradnak (az út és a kapu sora nem változik) | `L36-D7` (`P6`) |
| `ale-spec-directory-structure.md` | `:234` (a plugin angol, nyelvi mappa nélkül) | a `lang/{hu,en}/setup.json` kivétel | `L36-D2` (`P2`) |
| `ale-spec-directory-structure.md` | `:349` `.alespec-env/`; `:354` `.alespec-requests/`; `:160`, `:360` a `latest.json` | az `agent.local.env` nem követett; a `setup-state.json` és a `setup-proposals.json`; a `latest.json`-t a `run-tests.py` írja | `L36-D5`–`D7` (`P4`–`P6`) |
| `prompts/lang/{hu,en}/env-readme.md` | a telepített `.alespec-env/README.md` | az `agent.local.env` (nem követett, fejlesztőnként) | `L36-D5` (`P4`) |
| `prompts/lang/{hu,en}/requests-readme.md` | a `.alespec-requests/` fájljai | a `setup-state.json` és a `setup-proposals.json` | `L36-D7` (`P6`) |
| `improvements/meta-improve-prompts.md` | `:26`, `:110` (`as-run-tests`: a `latest.json` írója); `:161` (a `plugin_loader.py` sora: `setup_plugin.md`) | a `run-tests.py` írja; `setup.json` | `L36-D2`, `L36-D6` (`P2`, `P5`) |
| `docs/{hu,en}/cycle-artifacts.md` | `:246` az `Előkészítés` oszlop bekezdése | új bekezdés a `Munkakönyvtár` oszlopról (a tábla végén, üres = a gyökér, mindkét táblában) | `L36-D12` (`P10`) |
| `docs/{hu,en}/conventions.md` | `:335` a projekt-tábla `Előkészítés` oszlopa | ugyanez a projekt-táblára | `L36-D12` (`P10`) |
| `docs/{hu,en}/conventions.md` | `:33` a szakasz-szavak (`plugins`) | egy további szó: `secret-exceptions`; a plugin-példányok a `./alespec plugin …` parancsokkal | `L36-D8` (`P7`) |
| `docs/{hu,en}/skills-and-agents.md` | `:15` (*„a gépi tábla utolsó oszlopa, az `Előkészítés`”*) | „az `Előkészítés` oszlop” (az „utolsó” szó nélkül) | `L36-D12` (`P10`) |
| `docs/{hu,en}/model-selection.md` | `:67`, `:71–78` a `ci_agent` táblája | egy `codex` sor (`codex.ci_agent`, a `codex exec` kapcsolói); egy mondat: a `ci_agent` a `./alespec` nem interaktív hívásának modellje is | `L36-D4` (`P4`) |
| `docs/{hu,en}/alespec-sdlc.md` | `:72` a verzió-szinkron | a verzió-szinkron táblája (modul · munkakönyvtár · parancs) | `L36-D12` (`P10`) |
| `ale-spec-directory-structure.md` | `:48` a `03b` sora; `:157` a `doc_parsers.py` sora; `:207`, `:347` a verzió-szinkron; `:258` a `ci_agent` platformjai; az `alespec-install.json` leírása | a `Munkakönyvtár` oszlop; a verzió-szinkron táblája; a `codex` és a `ci_agent` új szerepe; a `ci_agent` kulcs a nyilvántartásban | `L36-D4`, `L36-D12` (`P4`, `P10`) |
| `improvements/meta-improve-prompts.md` | `:119` a `03b` sora | a `Munkakönyvtár` oszlop | `L36-D12` (`P10`) |
| `improvements/improvement-prompts/skills/asdev-create-plugin/SKILL.md` | `:40`, `:73`, `:79` | a plugin fájljai `setup.json` + `lang/{hu,en}/setup.json`; a példány `./alespec plugin setup <kód>` | `L36-D2`, `L36-D8` (`P2`) |

Nem érintett (mérve): `docs/{hu,en}/self-healing-loops.md`, `process-diagram.md` — a
plugin-ág fogalmai nem szerepelnek bennük; a `self-healing-loops.md` a deploy `planned` állapotát említi, a
build-sorét nem kell (a hurok nem változik). A `full-flow.md`, `alespec-sdlc.md` és `lightweight-flow.md` a `Q3`
miatt érintett (fent).
