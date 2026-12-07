# `list36` — `./alespec`: a projekt-beállítás és a plugin-kezelés scriptből, a modell csak ott, ahol ítélet kell

> **Állapot:** `Specifikáció alatt` (2026-12-07) — felvéve a 17-es ötletelésből; két kérdés nyitva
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
  szövegei két nyelven; `./alespec plugin list|add|setup|check|enable|disable|rename|delete`, interaktívan (TTY) és
  nem-interaktívan (`--answers <fájl>`, `--set kulcs=érték`, `--yes`); ahol ítélet kell (az `mcp` / `agent`
  `instructions.md`-je, az eszközlista, a szabad szöveges kérés), fejetlen modellhívás az alapértelmezett ágensen,
  tartalékkal (sablon / kézi válasz).
- **Az alapértelmezett ágens** (a fejetlen hívásokhoz): az `install.sh` / `install.ps1` kérdése, ha a projektben
  már van más platform; `./alespec agent show|set`.
- **A további parancsok:** `version`, `status`, `gate`, `test`, `export-doc`, `tls` (1. szint, meglévő script
  köré) és `doctor`, `secrets`, `help` (2. szint, új, kicsi).
- **A beállítás motorja:** repó-felismerők, állapotgép (`next` / `answer`, JSON), a `conventions.md` és a többi
  beállítás-fájl renderelése, a próbák, a minőségi ellenőrzés és a commit scriptben; az ítéletes lépéseket (M1–M7)
  a munkamenet modellje végzi, a kimenetét a motor sémához méri; az `/as-project-setup` vékony közvetítő; a
  szakasz-argumentumok és az `update` / `frissítés` ugyanezen a motoron.
- **Az `/as-project-setup` plugin-ága megszűnik:** a plugin-kezelés csak `./alespec plugin …`; a `plugins-only`
  előkérdés a pontos `./alespec plugin add` parancsot adja; minden hivatkozás (scriptek üzenetei, pluginok,
  skillek, dokumentáció) átírva.
- A tesztek (T0/T1/T1′ új esetei), a dokumentáció két nyelven.

**Nincs benne:**

- a `./alespec setup` terminálos felülete (TTY + fejetlen modellhívás) — későbbi kör, ugyanerre a motorra;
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
  29 `INCLUDE` (`wc -l`, `grep -c INCLUDE`).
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
  `trivy-fs`, `zap`), `mcp/mcp.md` (6), `knowledge-base/mcp.md` (5), `agent/agent.md` (2), három `setup_plugin.md`,
  `lang/status-keys.json` (6), `lang/{hu,en}/plugins-readme.md`, `shared-{hu,en}/plugin-point.md`,
  `shared-{hu,en}/validate-steps.md`, `skills-{hu,en}/06-implement.md` (2–2), `agents-{hu,en}/as-reviewer.md`,
  `scripts/install-helper.py` (3), `scripts/doc_parsers.py`, `scripts/product-text-check.py`.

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

### 2.5 A fejetlen ágenshívás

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
`test-runs/latest.json` írása (`:92`): ezt ma a skill írja, a `run-tests.py` nem (`grep latest.json
prompts/scripts/run-tests.py` → csak a docstring `:8`).

### 2.7 A tesztek

- T0: a `plugins-only` esete (`tests/lib/t0scripts.py:414–456`, `E14`) a `/as-project-setup plugins add <code>` /
  `<kód>` szöveget keresi a skillben.
- A végigfutás `00` lépése a válaszlappal hozza létre a `02-fake-check` példányt (`tests/lib/e2e.py:150–152`, `:552`).
- Plugin-esetek: `tests/lib/t0plugins*.py` (10 fájl).

### 2.8 A dokumentáció

A 9. fejezet mérése szerint a plugin-ág (`/as-project-setup plugins`, `<példány>`), a `setup_plugin.md`, a
`plugins-only` és az `install-plugin` 18 `docs/hu` oldalon és párjukon, a két nyitólapon és az
`ale-spec-directory-structure.md`-ben szerepel; a legsűrűbben a `docs/{hu,en}/plugins.md` (több mint 40 sor).

## 3. Döntések

- **`L36-D1` — egy belépési pont: `./alespec`.** A projekt gyökerében `alespec` (bash, futtatható) és `alespec.ps1`;
  a telepítő írja keret-fájlként (a fájl-listába, a `--verify` méri). A burok megkeresi bármely telepített platform
  scripts-mappáját (az `alespec-install.json`-ok alapján; több platformnál az elsőt a rögzített sorrendben), és a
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
  `00-project-setup.md:264`) a motor közös kérdése, nem pluginonként.
- **`L36-D3` — a plugin-parancsok.** `./alespec plugin list` (a fa: fázis → pont → példányok, a telepített kódok és a
  „MORE FACTORY PLUGINS” blokk, `plugin_loader.py list`), `add <kód> [--name <név>]` (új példány telepített kódból,
  `<NN>-<név>` a mai szabállyal, első config a `defaults`-ból, utána `setup` és `check`; nem telepített kódnál az
  `install-plugin` parancsa és megállás), `setup <példány>` (a séma végigkérdezése, a meglévő értékek az
  alapértékek), `check <példány> | --all` (`plugin-run.py --check`), `enable | disable <példány>`,
  `rename <példány> <új-név>`, `delete <példány>` (megerősítéssel; kiírja a gazdátlan titok-neveket). Interaktívan
  TTY-n; nem-interaktívan `--answers <fájl.json>` / `--set kulcs=érték` és `--yes` (ágensnek, CI-nek, sablonból
  telepítéshez). A titok értékét sosem kéri; a `check` írja az üres sort a `local.env`-be (mai viselkedés). Az
  `update` szó sorsa: `Q2`.
- **`L36-D4` — a modell a plugin-motorban: fejetlen hívás, sémához mért fájl, tartalékkal.** Ahol ítélet kell — **M8**
  az `mcp` / `agent` `instructions.md`-je a fejlesztő mondataiból, **M9** a `knowledge-base` / `mcp` eszközlistája,
  **M10** egy szabad szöveges kérés (`./alespec plugin add jira "mozogjanak a jegyek"`) → a séma válaszai —, a motor
  az alapértelmezett ágenst hívja fejetlenül (`L36-D5`; a parancsok a `ci-run-skill.sh:396–417` mintája szerint, egy
  közös Python-modulban: `agent_call.py`). **A kimenet mindig egy fájl**, amit a motor sémához mér (az exit kód nem
  verdikt, 2.5); hibás vagy hiányzó kimenet → egy újrapróba, utána a tartalék: M8 sablonból (a fejlesztő mondatai
  beillesztve), M9 kézi lista, M10 a kérdések egyenként. A modell sosem blokkol, és amit javasolt, azt a motor
  jóváhagyásra visszamutatja. M9-nél a végrehajtás **méri** platformonként, hogy a fejetlen munkamenet látja-e a
  projekt MCP-szervereit; ahol nem, ott csak a kézi lista (a mérés a Naplóba).
- **`L36-D5` — az alapértelmezett ágens.** Az `install.sh` / `install.ps1` — ha a célprojektben már van másik
  telepített platform — megkérdezi, melyik legyen az alapértelmezett, és egy mondatban elmagyarázza, hogy a
  `./alespec` ezt hívja fejetlenül; egy platformnál nincs kérdés (az az alapértelmezett); nem-interaktívan
  `--default-agent <platform>`. `./alespec agent show|set <platform>`; `doctor` méri a CLI meglétét. A választás
  helye: `Q1`.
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
  `answer <id> <érték>` → ellenőrzi és elmenti; az állapot a lemezen (a mai függő tábla,
  `.alespec-requests/conventions-pending.md`, a motor állapotfájlja lesz — a folytatás a `:307–335` szabályai
  szerint). A motor dolga: a repó-felismerők (build-, CI-, csomagkezelő fájlok, deploy-mappák, `.gitignore`; a
  provider az `alespec-version.py --json`-ból, az `SDD mode` a `.ci/`-ből), a mag kérdései és a T-tábla, a fájlok
  renderelése (`conventions.md` a sablonból a projekt nyelvén, `specs/test-conventions.md` váza, `VERSION`,
  `.gitignore`, `secret-exceptions.txt`, az `01-sonar-local` példány a `plugin add` motorjával), a próbák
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
  `./alespec plugin add <kód>` parancsot adja (`:58–62`), az első futás Sonar-, szkenner- és Testmo-kérdése a
  motoré (`plugin add` belül). A 2.3 végén mért 30 hivatkozás átírva a `./alespec plugin setup <példány>` /
  `add` alakra; a `descriptions.json` és az `argument-hints.json` sora (≤ 150 karakter); a `product-text-check.py`
  `RETIRED` listájába: `/as-project-setup plugins`, `setup_plugin.md` (indokkal). Célméret: a telepített
  `as-project-setup` legfeljebb a mai fele (≤ 200 sor) mindkét nyelven — a végrehajtás méri (`wc -l` a build
  kimenetén).
- **`L36-D9` — a tesztek.** T0: a `./alespec` minden alparancsa és a motor ágai a `t0scripts` mintájára (a kilépő kód,
  a javaslat, a parancs); a 14 `setup.json` sémája (`plugin_loader.py validate`) és egy-egy `--answers`
  végigfutás pluginonként; a `T0/completeness` az új scriptekre; a `plugins-only` esete (`E14`) az új parancsra. T1
  / T1′: az `--default-agent` kapcsoló, a több-platformos kérdés, az `alespec` / `alespec.ps1` írása és byte-azonos
  tartalma. A végigfutás `00` válaszlapja (`tests/lib/e2e.py:150–152`, `:552`) az új motorra igazítva (a
  `02-fake-check` példányt `./alespec plugin add command --answers …` hozza létre) — a végigfutás ebben a körben nem
  fut (`L36-D10`). A referencia-manifest (`tests/golden/manifest.txt`) újraelfogadva, az eltérés a Naplóba.
- **`L36-D10` — a kör tesztje: `type: auto`.** A végigfutás csak a Felhasználó kérésére (6.1).
- **`L36-D11` — kiadás: MAJOR.** Visszafelé nem kompatibilis: a `/as-project-setup plugins` és `<példány>`
  argumentum megszűnik, a `setup_plugin.md` helyett `setup.json` (egy saját, nem gyári plugin-kódnál a fejlesztő
  írja át — a kiadási jegyzet lépésekkel), új keret-fájlok a projekt gyökerében. Régi alak nem tűrt: a
  `plugin_loader.py validate` egy `setup_plugin.md`-s, `setup.json` nélküli kódra megmondja a teendőt.

## 4. Kérdések

| # | kérdés | állapot | válasz | hova került |
|---|---|---|---|---|
| `Q1` | Hol él az alapértelmezett ágens választása: követett, közös fájlban (`.alespec-env/agent.env` — az egész csapat ugyanazt hívja), vagy fejlesztőnként, nem követett helyen (egy másik fejlesztőnek más ágense lehet)? Ajánlás: fejlesztőnként. | nyitva | | `L36-D5` |
| `Q2` | Legyen-e `./alespec plugin update`? A „frissítés” két dolgot jelenthet: a példány beállításának módosítását (ez a `setup`), vagy a kód frissítését (ez a keret repójából az `install-plugin`, mert a projektben csak a telepített kód van). Ajánlás: nincs `update`; a `setup` módosít, a kód frissítését a `doctor` és a `help` a pontos `install-plugin` paranccsal mondja meg. | nyitva | | `L36-D3` |

Az ötletelés további nyitott kérdései döntéssé váltak: a git-állapot script marad (`L36-D7`, a Felhasználó K-döntése
szerint); a `./alespec test` ítéletét mértem (2.6 → `L36-D6`); az M9 MCP-láthatóságát a végrehajtás méri, tartalékkal
(`L36-D4`); az `mcp` / `agent` `instructions.md`-je fejetlen modellel, sablon-tartalékkal (`L36-D4`).

## 5. Végrehajtási csomagok

| csomag | mit | döntés |
|---|---|---|
| `P1` | `alespec` + `alespec.ps1` (a telepítő írja, fájl-lista, `--verify`), `alespec_cli.py` váza, a `ui` kulcsok két nyelven; az 1. szint parancsai: `version`, `status`, `gate`, `export-doc`, `tls`, `help`; T0-esetek | `L36-D1`, `L36-D6` |
| `P2` | a `setup.json` séma és a szövegek (`lang/{hu,en}/setup.json`) mind a 14 kódra; `plugin_loader.py validate` a sémára; `setup_plugin.md` törölve; T0: séma-ellenőrzés kódonként | `L36-D2`, `L36-D11` |
| `P3` | a plugin-motor és a parancsok (`list`, `add`, `setup`, `check`, `enable`, `disable`, `rename`, `delete`; TTY, `--answers`, `--set`, `--yes`; a titok-név azonosító kérdése; a `fanout`); T0: pluginonként egy `--answers` végigfutás, a hibaágak | `L36-D3` |
| `P4` | az alapértelmezett ágens: `install.sh` / `install.ps1` kérdése és `--default-agent`, a tárolás (`Q1`), `./alespec agent`; `agent_call.py` (fejetlen hívás, sémához mért kimenet, újrapróba, tartalék); M8–M10; az M9 mérése platformonként (Napló); T1 / T1′, T0 (álhívó CLI-vel) | `L36-D4`, `L36-D5` |
| `P5` | `doctor`, `secrets`, `test` (`run-tests.py` írja a `latest.json`-t; a `run-tests` skill ehhez igazítva); T0 | `L36-D6` |
| `P6` | a beállítás motorja: `setup-engine.py` (felismerők, `next` / `answer`, állapotfájl, renderelés, próbák, minőségi ellenőrzés, commit), a `setup-proposals.json` sémája; a szakaszok és az `update`; T0: az állapotgép ágai, a renderelt `conventions.md` a `conventions-check.py values`-szal | `L36-D7` |
| `P7` | az `/as-project-setup` (hu, en) átírása vékony közvetítővé; a plugin-ág törlése, a `plugins-only` előkérdés; a 30 hivatkozás; `descriptions.json`, `argument-hints.json`, `status-keys.json`; `RETIRED`; a méret mérése | `L36-D8` |
| `P8` | a tesztek összefésülése: `E14`, a végigfutás `00` válaszlapja, `T0/completeness`, a referencia-manifest elfogadása | `L36-D9` |
| `P9` | a dokumentáció két nyelven (9.), ami nem egy fenti csomag commitjába tartozik; a régi fogalmak söprése | 9. |

## 6. Elfogadási próbák

- `E1` — egy friss telepítés gyökerében `./alespec help` és (`pwsh` konténerben) `./alespec.ps1 help` `exit 0`, a
  parancslistát a projekt nyelvén írja; Python nélkül egy sor a teendővel, `exit 2`.
- `E2` — `./alespec plugin add jira --answers <fájl> --yes` a `jira` 0. kérdésének „forrás és léptetés” válaszára
  három példányt hoz létre (`read`, `transition`, Done), azonos titok-nevekkel; a `config.json`-ok a
  `plugin_loader.py show`-n átmennek; a titok értéke sehol.
- `E3` — mind a 14 kódra `plugin_loader.py validate` `exit 0`, és nincs `setup_plugin.md` a `prompts/plugins/` alatt;
  egy `setup_plugin.md`-s, `setup.json` nélküli kódra `exit 2` a teendővel.
- `E4` — `./alespec plugin enable|disable|rename|delete` a fán látszik; a `delete` megerősítés nélkül nem töröl, és
  kiírja a gazdátlan titok-neveket.
- `E5` — az alapértelmezett ágens: egy második platform telepítésekor az `install.sh` kérdez, `--default-agent`-tel
  nem; `./alespec agent show` a választást írja; a tárolás `Q1` szerint (követett / nem követett — `git
  check-ignore` méri).
- `E6` — M8 tartaléka: álhívó CLI-vel (hibás kimenet kétszer) az `mcp` példány `instructions.md`-je a sablonból,
  a fejlesztő mondataival készül, `exit 0`.
- `E7` — `./alespec test unit` a fixture projektben `test-runs/unit/<UTC>/local/results.json` + `test-runs/latest.json`
  (fájl, nem link).
- `E8` — `./alespec doctor` egy hiányos telepítésen (hiányzó `alespec-install.json`, régi formátum-jelölő) a hibát és
  a javító parancsot írja, `exit 1`; épen `exit 0`. `./alespec secrets` egy titok értékét sem írja ki.
- `E9` — `setup-engine.py` egy üres fixture-projekten, `--answers`-szel végigvezetve, olyan `conventions.md`-t
  renderel, amelyre `conventions-check.py values` `exit 0`, és a `run-tests.py --deploy-state --allow-undecided`
  `exit 0`; megszakítva és újraindítva onnan folytat, ahol abbamaradt (nem kérdez újra).
- `E10` — a telepített `as-project-setup` mindkét nyelven ≤ 200 sor, nincs benne `plugins` argumentum; `grep -rn
  'as-project-setup plugins\|setup_plugin' prompts docs README*.md ale-spec-directory-structure.md` → 0 találat (a
  `RETIRED` lista és a kiadási jegyzet kivételével); a `product-text-check.py` zöld.
- `E11` — `lang-parity-check.py` (alap és `--strict`) zöld; a keret-teszt (`--auto --plan`) zöld.

### 6.1 Tesztelés

A kör a tokenmentes rétegekkel zár (`type: auto`, `L36-D10`): a változás scriptekben (`./alespec`, plugin-motor,
beállítás-motor, `agent_call.py`), a telepítőkben, a pluginok sémáiban, egy skillben és a dokumentációban van —
ezeket a T0 (új esetekkel), a T1 és a T1′ méri; a modellhívás ágait álhívó CLI-vel a T0 méri, tokenmentesen. A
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

## 8. Végrehajtási utasítás

- Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8` → `P9` (a `P7` a `P3` és a `P6` motorjára épül).
- Csomagonként egy commit (`feat|fix|docs: improve-list36 Pk — <fél mondat>`); a csomag dokumentációs sorai (9.)
  ugyanabban a commitban, mindkét nyelven.
- Minden szerkezeti promptváltozás mindkét fában (`skills-hu` / `skills-en`, `lang/hu` / `lang/en`);
  `lang-parity-check.py` (alap és `--strict`) minden prompt-commit előtt.
- Megállás: ha egy plugin interjúja nem írható le a sémával (`L36-D2`) — a Felhasználó dönt (séma-bővítés vagy
  modell-lépés); ha az `as-project-setup` nem fér a 200 sorba — a Felhasználó dönt; ha egy teszt termékhibát talál —
  javítás megállás nélkül.
- A kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list36.md`;
  az eredmény a Naplóba.

## 9. Dokumentáció

Mérve (2026-12-07, `grep -rnE` a `docs/hu`, `docs/en`, `README.md`, `README-HU.md`,
`ale-spec-directory-structure.md`, `improvements/framework-development.md`, `improvements/meta-improve-prompts.md`
fában a megváltozó fogalmakra: `as-project-setup plugins`, `project-setup <példány|instance>`, `setup_plugin`,
`plugins-only`, `install-plugin`, `/as-version`, `/as-cycle-status`, `/as-run-tests`, `/as-export-doc`, `/as-help`,
`init-project`). **Minden sor mindkét nyelven** (`docs/hu` és `docs/en`, a két nyitólap), annak a csomagnak a
commitjában, amelyik a változást hozza; a sorszámok a `hu` fára szólnak, az `en` párja ugyanott.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/plugins.md` | `:25` a kód fájljai (`setup_plugin.md`) | `setup.json` + `lang/<L>/setup.json`: mi van benne (kérdés, típus, feltétel, szétágazás) | `L36-D2` (`P2`) |
| `docs/{hu,en}/plugins.md` | `:302–343` *A kód: `install-plugin`*, az ábra `:313–316` | a következő lépés `./alespec plugin add <kód>`; az ábrán a `/as-project-setup plugins` helyett `./alespec plugin` | `L36-D3`, `L36-D8` (`P3`) |
| `docs/{hu,en}/plugins.md` | `:382–405` a skill-argumentumok, a műveletek, az üres projekt | új szakasz: *A `./alespec plugin` parancsok* (mind a nyolc, TTY és `--answers` / `--set` / `--yes`, példák); az üres projekt az új paranccsal | `L36-D3`, `L36-D8` (`P3`) |
| `docs/{hu,en}/plugins.md` | a hibaelhárító táblák javító oszlopa (`:694`, `:827`, `:898–902`, `:968–973`, `:1060`, `:1180`, `:1276`, `:1283`) | `/as-project-setup <példány>` → `./alespec plugin setup <példány>` | `L36-D8` (`P7`) |
| `docs/{hu,en}/plugins.md` | `:486` a kérdések helye; `:565` a Sonar-váltás; `:843`, `:862` az `instructions.md`; `:935`, `:1227`, `:1233`, `:1377–1413` a telepítési receptek | `setup.json`; `./alespec plugin add`; az `instructions.md` fejetlen modellel vagy sablonból (M8), az eszközlista (M9) | `L36-D2`–`D4` (`P3`, `P4`) |
| `docs/{hu,en}/installation.md` | `:155–159` a kód és a példány | a példányt a `./alespec plugin` kezeli; új bekezdés: a `./alespec` (hely, `alespec.ps1`, Python 3.9) és az alapértelmezett ágens kérdése (`--default-agent`) | `L36-D1`, `L36-D5` (`P1`, `P4`) |
| `docs/{hu,en}/skills-and-agents.md` | `:11` az `/as-project-setup` sora; `:44` | a vékony skill (a motor kérdez, a modell javasol); a plugin-ág nélkül; a `./alespec` parancsai egy új táblában a segéd-skillek mellett | `L36-D6`, `L36-D8` (`P7`) |
| `docs/{hu,en}/conventions.md` | `:9`, `:18`, `:24`, `:31` | a plugin-példányok `./alespec plugin`-nal; a `plugins-only` | `L36-D8` (`P7`) |
| `docs/{hu,en}/troubleshooting.md` | `:12` (`plugins-only`), `:21–47` a plugin-sorok | a javító parancs `./alespec plugin …`; új sorok: `./alespec` nem fut (Python, nincs platform-mappa), a `doctor` kimenete, a fejetlen hívás hibája (tartalék) | `L36-D1`, `L36-D4`, `L36-D8` (`P7`, `P9`) |
| `docs/{hu,en}/upgrade.md` | `:19–24` a plugin-frissítések, `:37` *amit újra beállítasz* | a példány-lépés `./alespec plugin add` / `setup`; új sor: egy saját plugin-kód `setup_plugin.md`-je → `setup.json` (lépések) | `L36-D11` (`P9`) |
| `docs/{hu,en}/quality-gates.md` | `:21` az alap-példányok | a motor hozza létre az `01-sonar-local`-t; a további ellenőrzés `./alespec plugin add` | `L36-D7`, `L36-D8` (`P7`) |
| `docs/{hu,en}/centralized-ci.md` | `:729`, `:1033`, `:1103`, `:1156–1159` | `./alespec plugin add` / `setup` | `L36-D8` (`P7`) |
| `docs/{hu,en}/platform-integration.md` | `:66` a fő modell hívása | a fejetlen hívás a `./alespec`-ben: platformonként a parancs, az exit kód nem verdikt, az M9 mért láthatósága | `L36-D4` (`P4`) |
| `docs/{hu,en}/living-docs.md`, `alespec-sdlc.md` | a `/as-run-tests` és a `/as-export-doc` említése | mellette a `./alespec test` / `export-doc` | `L36-D6` (`P5`) |
| `docs/{hu,en}/README.md`, `concepts.md`, `routes.md`, `quick-start.md`, `cycle-artifacts.md` | a `/as-help`, `/as-cycle-status`, `/as-version` említése | mérve: a skillek megmaradnak, a sorok igazak; a `quick-start.md`-be egy sor a `./alespec help`-ről | `L36-D6` (`P9`) |
| `README.md`, `README-HU.md` | `:168` a telepített Python-fájlok száma; az `install-plugin` és a `/as-help` sorai | a szám az új scriptekkel; egy mondat a `./alespec`-ről | `L36-D1` (`P9`) |
| `ale-spec-directory-structure.md` | `:28` `install-plugin`; `:44` a `00-project-setup.md` sora; `:172`; `:228–234`, `:285`, `:314`, `:351` a plugin-fa és a `.alespec-plugins/` | `setup.json`; a vékony skill; a gyökérben az `alespec` / `alespec.ps1`; az új scriptek sorai (`alespec_cli.py`, `agent_call.py`, `setup-engine.py`) a script-táblában; az `init-project` sora változatlan (mérve) | `L36-D1`–`D8` (`P1`–`P7`) |
| `improvements/framework-development.md` | `:197` a végigfutás `00` válaszlapja | a `02-fake-check` az új paranccsal | `L36-D9` (`P8`) |
| `improvements/meta-improve-prompts.md` | a fájl-tábla `00-project-setup.md` sora; a script-tábla; a *How the workflow is built* `00` sora | a vékony skill, a motor, a `./alespec`; új script-sorok | `L36-D1`–`D8` (`P7`) |
| `prompts/lang/{hu,en}/plugins-readme.md` | a példány-kezelés mondata | `./alespec plugin …` | `L36-D8` (`P7`) |

Nem érintett (mérve): `docs/{hu,en}/self-healing-loops.md`, `full-flow.md`, `process-diagram.md`,
`model-selection.md`, `lightweight-flow.md` — egyik keresett fogalom sem szerepel bennük.
