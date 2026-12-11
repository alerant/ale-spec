# Ágens-specifikus integráció

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

A `prompts/skills-hu/` és `prompts/agents-hu/` a **single source of truth**. A különböző ágensek más-más helyen keresik a skilleket / subagenteket:

| Ágens | Skill-hely | Subagent-hely |
|---|---|---|
| Claude Code | `~/.claude/skills/as-{skill_name}/SKILL.md` vagy `.claude/skills/…` | `~/.claude/agents/` vagy `.claude/agents/` |
| Cursor (Agent CLI) | `.cursor/skills/as-{skill_name}/SKILL.md` | `.cursor/agents/{agent_name}.md` |
| Antigravity (`agy` 1.2.11 vagy újabb) | `.agents/skills/as-{skill_name}/SKILL.md` | `.agents/agents/{agent_name}/agent.md` |
| Antigravity — régi, `agy` 1.2.11 előtti (deprecated) | `.agents/skills/as-{skill_name}/SKILL.md` | `.agents/agents/{agent_name}/agent.json` |
| GitHub Copilot | `.github/skills/as-{skill_name}/SKILL.md` | `.github/agents/{agent_name}.agent.md` |
| Codex CLI | `.agents/skills/as-{skill_name}/SKILL.md` (közös az Antigravity-vel) | `.codex/agents/{agent_name}.toml` |

A skillek és a subagentek neve egyaránt `as-` előtagú (`as-write-spec`, `as-reviewer` …), így a projekt saját skilljeivel és ágenseivel nem ütköznek.

**Az igény szerint betöltött blokkok** a platform saját mappájának `alespec-blocks/` almappájába települnek (`.claude/alespec-blocks/`, `.cursor/alespec-blocks/`, `.agents/alespec-blocks/`, `.codex/alespec-blocks/`, `.github/alespec-blocks/`): a spec- és a terv-írás ritkán kellő szabályai (javító mód, hibajavító ciklus, drift, a lezárás előtti minőségellenőrzés), amelyeket a skill csak akkor olvas be, amikor a kiváltó esemény bekövetkezik. A keret fájljai — minden telepítés frissíti őket, ne szerkeszd.

**A hívás mintája (`argument-hint`).** A Claude Code és a GitHub Copilot a parancs beírásakor megmutatja, milyen argumentumot vár a skill (pl. `/as-analyze` → `input: @specs/cycle-NN-<név>`): ez a skill frontmatterének `argument-hint` mezője, a projekt nyelvén. A Cursor Agent skill-betöltője, a Codex CLI és az Antigravity ezt a mezőt nem olvassa, ezért ott a telepítő nem is írja be.

Az integrációk beállításához futtasd a [`install.sh`](../../install.sh) vagy a [`install.ps1`](../../install.ps1) scriptet:
* **Linux/macOS:**
  ```bash
  chmod +x install.sh
  ./install.sh
  ```
* **Windows (PowerShell):**
  ```powershell
  .\install.ps1
  ```

A telepítéshez legalább 3.9-es Python kell (a többi eszközt — a gitet, az ágens és a szolgáltató CLI-jét, a konténer-futtatót, az export eszközeit — a telepítő csak ellenőrzi, és figyelmeztet: [Előfeltételek](installation.md#előfeltételek)); Windowson a telepítő a `py -3`, `python`, `python3` közül az első megfelelőt választja, és ezzel a paranccsal írja be a szkript-hívásokat a telepített skillekbe és ágensekbe (részletek: [Installáció](installation.md)).

## Platform-korlát: parancs-futtatás a subagentekben

**A subagentek nem mindenhol tudnak parancsot futtatni.** Az ok nem a tool-deklaráció (az Antigravity-ágens `tools` listájában a `run_command` ott van az `as-test-runner`, `as-reviewer`, `as-implement-fixer`, `as-review-fixer` és `as-doc-sync-planner` esetén), hanem a **jóváhagyás**: a subagent nem tud engedélykérő promptot mutatni a felhasználónak, ezért minden parancs elhasal, ami nincs auto-engedélyezve. Antigravityn ezt visszaigazolt viselkedésként láttuk.

| Ki futtat parancsot | Hol fut | Érinti-e a korlát |
|---|---|---|
| `run-tests.py`, `round-log.py`, a kapuk, a `git-preflight.py` (a `00`/`01` leágazás előtti ellenőrzése, `git fetch`-csel), a `cycle-open.py` (a ciklusszám és az ágnyitás: `git ls-remote`, `git switch -c`; az ágnyitás előtt az árva ciklusmappa — egy másik ág ciklusának gitignore-olt futási termékei — mérése és törlése: `git status`, `git ls-files -o -i`), a `cycle-renumber.py` (egy ciklus a futó elé: `git switch`, `git mv`, `git commit`, `git branch -m`, munkafás ágnál `git -C`; push nincs — a pusholt ágak parancsait a skill adja, jóváhagyással), a `phase-commit.py` (a fázis zárása: `git add`, `git commit`; az apró útnál a fast-forward beolvasztás is: `git merge --ff-only`, `git branch -d`), a `small-change-check.py` (az apró út méret-őre: `git diff --numstat`, `git ls-files`), az `external-review-check.py` (a spec és a terv külső review-ja: `gh pr view`, `gh api`, `glab api`, `git fetch`; a kör lezárásakor a PR beolvasztása — `gh pr merge` / `glab mr merge` —, `git switch`, `git merge --ff-only`, elutasításnál `git checkout`, mindkettőnél a review-ág törlése: `git branch -D`, `git push --delete`; a fázis záró commitja előtt a `phase-commit.py` is hívja) | a **fő ágens** (a skill maga) | nem — a fő ágensnél a jóváhagyás működik |
| `as-test-runner` subagent | subagent | **igen** — a fallback-ág letiltódhat |
| `as-implement-fixer` / `as-review-fixer` `[CHECK]` futásai | subagent | **igen** — a javítás megvan, az ellenőrzés marad el |
| `as-reviewer` diffje | subagent | **igen** — ezért a diffet egy script írja fájlba (`review-diff.py`, a fő ágens futtatja), és az orchestrátor az útját adja át bemenetként |

**Két megoldás, egymást kiegészítve:**

1. **Architekturális (ez az alapértelmezés).** A 07 minden fontos futtatása a **fő ágensben**, szkriptekkel történik — ezért lett a `plan.md` `### Gépi futtatási tábla` kötelező, és ezért fallback csak az `as-test-runner`. Ahol a subagent mégis blokkolt, ott a **blokkolt futtatás szerződése** lép életbe: az agent `## Futtatás blokkolva` szekcióval tér vissza, és **soha nem talál ki eredményt** — a hívó pedig maga futtatja a szkriptet. Ha a gépi tábla is hiányzik ÉS a subagent is blokkolt, a fázis **STOP + humán**, nem PASS.
2. **Platform-oldali (opcionális).** Ha az ágens-eszköz ismer auto-futtatási allowlistát, vedd fel rá a keretrendszer szkriptjeit és a projekt teszt-parancsait (pl. `python3 .agents/scripts/*`, `npm test`, `npx playwright`, `git diff`; ha a telepítő nem a `python3`-at választotta, a szkripteket a választott paranccsal vedd fel, például `py -3 .claude/scripts/*` — lásd [Installáció](installation.md)) — ezzel a subagentek is futtathatnak, és a fallback-ág is visszaáll. Az ágensből vagy a repó egy fájljából jövő szabad szöveg a keret egyetlen scriptjének sem parancssori argumentuma: a fő ágens fájlba írja, és a fájl útját adja át (például `round-log.py close --findings-file`, `fix --items-file`) — így a parancssor rövid és kiszámítható marad, és egy backtick, `$` vagy idézőjel a szövegben nem törheti el.

> **Miért nem engedjük „nagyvonalúan" tovább a blokkolt subagentet:** egy `as-test-runner`, amelyik nem tud futtatni, de mégis jelent, hamis `43 passed`-et adna — abból a 07 automatikus `Kész` státuszt és commitot csinál. Ezért a blokkolt futtatás szerződése explicit tiltja az eredmény-kitalálást, és inkább megállítja a fázist.

---

<a id="mcp-servers"></a>

## MCP-szerverek a pluginokhoz

Az `mcp` típusú pluginok példányai egy MCP-szerver eszközeit hívják: például a `knowledge-base` példánya a forrás-pontokon a céges tudásbázist és a ciklushoz megadott oldalakat olvassa, a `validate_scan`-en a céges standardok szerint review-z ([Pluginok — `knowledge-base`](plugins.md#knowledge-base)), az általános `mcp` példánya pedig bármely más MCP-feladatot végez ([Pluginok — `mcp`](plugins.md#mcp)). A szervert a keret nem telepíti és nem indítja: a projekt veszi fel a platform saját MCP-beállításában.

* **Claude Code:** a projekt gyökerében a `.mcp.json`-ba (vagy a felhasználói beállításokba) kerül a szerver, például az Atlassian MCP-szerver; utána a munkamenetet újra kell indítani, mert a futó munkamenet az új szervert nem látja.
* **A többi platform:** a platform saját MCP-beállításába, a platform leírása szerint; utána szintén új munkamenet kell.

**Belépés egyszer, a saját fiókkal.** Az Atlassian MCP-szerverhez token nem kell: a fejlesztő egyszer, a saját fiókjával belép rajta (OAuth). A `.alespec-secrets/`-be semmi nem kerül, és a configba sem. Mivel a belépés személyes, a CI-ben nincs meg: az ilyen példány `skip_in_ci: true`-val áll, és CI-futásban `SKIPPED`.

**A fő modell hívja, nem alágens.** A forrás-pontok olvasói és a review a munkamenet modelljével futnak: a pont-futtató megáll („HÍVÁS KELL …”), a fő ágens hívja az MCP-eszközöket, majd a kiírt `--resume` paranccsal folytatja. Ezért nem számít, hogy egy platform alágensei látják-e az MCP-szervereket (az Antigravity ágensei például nem látják — lásd lent); a szervernek a fő munkamenetben kell láthatónak lennie. Hogy látható-e, és megvannak-e a példány eszközei, a példány `check`-je méri: `./alespec plugin update <példány>`.

**A `./alespec` nem interaktív modellhívása.** A `./alespec plugin setup` a projekt alapértelmezett ágensét hívja a háttérben ([Telepítés](installation.md)), a platform `ci_agent` modelljével, a CI-futtató mintája szerint: `claude -p … --permission-mode acceptEdits --allowedTools Read,Write,Edit,Glob,Grep`; `codex exec --sandbox workspace-write --skip-git-repo-check -C <projekt> [-m] [-c model_reasoning_effort="…"]`; `copilot -p … --allow-all-tools`; `cursor-agent -p … --force`; `agy -p … --output-format stream-json`. **A kilépő kód nem verdikt** (a `cursor-agent` hitelesítési hiba után is `exit 0`-val léphet ki): a modell egy fájlba ír (`.alespec-requests/agent-<feladat>.json`), és a motor azt méri a saját sémájához; rossz vagy hiányzó fájl → egy újrapróba, utána a tartalék. A hívás naplója: `.alespec-requests/agent-call.log`. **Az eszközlista** (a `knowledge-base` / `mcp` példány `tools` mezője) csak ott jön a modelltől, ahol a háttérben futó munkamenet látja a projekt MCP-szervereit — mérve 2026-12-07-én, a projekt saját konfigjába tett szerverrel: a **Claude Code** (`.mcp.json`) és az **Antigravity** (`.agents/mcp_config.json`) látja; a **Codex** (`codex exec`) egyetlen szervert sem lát; a **Copilot** csak a felhasználói szintű szervereket, a projekt fájljáét nem; a **Cursor** nem volt mérhető (belépés nélkül). Ahol nem látja, ott az eszközöket kézzel kell megadni.

---

## Antigravity CLI (Google DeepMind)

Ha az **Antigravity** ágenst használod a fejlesztési ciklusok futtatására, a fenti script automatikusan előkészíti a lokális munkakörnyezetet:
1. Létrehozza a `.agents/skills/` könyvtárat, és mindegyik fázishoz bemásolja a `SKILL.md`-t.
2. Létrehozza a `.agents/agents/<név>/agent.md` ágens-definíciókat (YAML frontmatter + a prompt törzse), közvetlenül a `prompts/agents-<nyelv>/<név>.md` forrásból — ugyanabból, amiből a többi platform ágense készül.

**Két telepítő-sor, a CLI verziója szerint.** Az `agy` a projekt `.agents/agents/` alatti ágenseit **Markdown** formátumban (`agent.md`) tölti be; a régi `agent.json`-t mérve **nem** (2026-10-06, `agy` 1.3.0). A changelog szerint a Markdown-formátum az 1.1.6-ban jelent meg, a projekt-ágensek betöltése az 1.2.11-ben javult — egy 1.2.11 körüli verzión nem mértünk, a határ a changelogra támaszkodik. Ezért a telepítő két sort kínál:

| Sor | Platform-kulcs | Ágens-formátum | Mikor |
|---|---|---|---|
| Google Antigravity CLI (agy 1.2.11 or newer) | `antigravity` | `.agents/agents/<név>/agent.md` | az alapértelmezés |
| Google Antigravity CLI — legacy (deprecated) | `antigravity-legacy` | `.agents/agents/<név>/agent.json` | csak egy 1.2.11 előtti CLI-hez |

A régi sor választásakor a telepítő figyelmeztet és megerősítést kér; nem-interaktívan (`--platform antigravity-legacy`) csak `--force` mellett telepít. **Ha az `agent.json`-t egy újabb CLI kapja,** a subagentek nem lesznek hívhatók, és a hívó skill ágense a promptjukat maga írja újra — mérve egy 77 KB-os prompt helyett 8 KB-os kivonatot, a szabályok nagy része nélkül. Ezért a skillek ilyenkor nem rögtönöznek: ha a platform nem ismeri a subagent nevét, a futás megáll, és újratelepítést kér.

**Az `agent.md` frontmattere** (a telepítő írja, kézzel ne szerkeszd):
* `name`, `description` (a projekt nyelvén), `model` — a `models.json` tierje (`pro` / `flash` / `inherit`); `@inherit` esetén a mező elmarad;
* `tools` — a forrás frontmatterének eszközei az Antigravity eszköz-neveire fordítva: `Read` → `view_file`, `list_dir` · `Grep` → `grep_search` · `Glob` → `find_by_name` · `Bash` → `run_command` · `Edit` → `replace_file_content` · `Write` → `write_to_file`. Csak a platform által feloldott név kerülhet ide: egy ismeretlen név mellett az ágens el sem indul (*„unknown component: tool … not found in registry”*), ezért ismeretlen forrás-eszköznél a telepítés hibával megáll;
* `inheritCustomizations: false`, `inheritMcp: false` — az ágens nem lát skill-katalógust és MCP-szervert (a javító ágensek nem olvashatnak fázis-skillt); a pluginok MCP-hívásait ez nem érinti, mert azokat a fő ágens végzi ([MCP-szerverek a pluginokhoz](#mcp-servers));
* `hidden: false` — a `hidden: true` ágens kimarad a hívó ágens subagent-listájából, és a skill orchestrátora így nem látja.

Az effortnak nincs mezője: az ajánlott modell és effort a törzs elején, látható blokkban áll.

> **CI-ágensként: az `agy` CLI (`--ci-agent antigravity`).** A központosított úton a `ci-run-skill.sh` saját `antigravity` ága az `agy -p "<skill-hívás>" --output-format stream-json --model <modell>` hívást futtatja (a modell a `models.json` `antigravity.ci_agent` kulcsából). Mért tulajdonságai (2026-10-06–10, `agy` 1.3.0–1.3.3): kijelző, TTY és standard bemenet nélkül is lefut, a slash-parancs és a skill kibomlik, a subagentek a telepített `agent.md`-ből indulnak; a `stream-json` lépésenként adja az eszköz-hívásokat, a záró `result` esemény a státuszt és a `denied_actions` tömböt. **A kilépő kód nem verdikt:** egy engedély nélküli eszköz-hívás `exit 0` és `"status":"SUCCESS"` mellett elmarad, csak a `denied_actions` jelzi (a CI-ág ilyenkor megáll); `"status":"ERROR"` `exit 0`-val is jött már; a futás közbeni szolgáltatói hiba (`402`, `429`, `503`) `exit 3` és egy `AGY_ERROR` sor a stderr-en (`retryable` mezővel); érvénytelen modell `exit 1`. **Az engedélyek** a futtató felhasználói `settings.json`-jában élnek (a projekt-szintű engedélyt a CLI nem a repóból olvassa): `command(<előtag>)` szavanként illesztett előtag, csillag nélkül — egy script teljes parancs-előtaggal szűkíthető, egy csupasz értelmező (`python3`) tetszőleges kódot engedne; összetett parancsnál (`&&`, `||`, `|`) minden tagnak kell szabály, a `cd` tagot nem illeszti; `write_file(<mappa>)` mappa-előtag; a **fájlba irányítást** (`>`, heredoc) előtagos szabály nem engedi (a `/dev/null`-ba irányítást és a `2>&1`-et igen); a `command(*)` viszont **minden** parancsot enged, a fájlba irányítást és a `$(…)`-t is, és a mellette álló `write_file(<mappa>)` a shell-írást nem korlátozza; a `settings.json` `"toolPermission": "always-proceed"` értéke mindent enged, mint a `--dangerously-skip-permissions` (mérve 2026-10-10, `agy` 1.3.3). A hitelesítés (`GEMINI_API_KEY` + `modelProvider`, vagy tokenfájl), a szabálylista és a hibakeresés: [CICD](centralized-ci.md). Az **IDE-bináris** (`antigravity chat`, 1.107.0) GUI chat-sessiont nyit, CI-ben nem használható — a 2026-09-22-i „nincs headless mód” mérés arra szólt. **A lokális használatot ez nem érinti:** az interaktív Antigravity felületen a keret minden fázisa fut.

### Tervezési és naplózási folyamat (Planning Mode)
Az ágens a saját belső alkalmazásmappájában (`~/.gemini/antigravity-cli/brain/`) naplóz, így ezek a fájlok nem szennyezik a projekt Git repository-ját:
* **Tervezési szakasz:** `implementation_plan.md` tervfájl, jóváhagyásra várva.
* **Végrehajtási szakasz:** `task.md` teendőlista.
* **Validációs szakasz:** `walkthrough.md` összegzés.

### Jogosultságok kezelése (Permissions)
* **Fájlmódosítások:** a Trusted Workspace-en belül engedélyezett.
* **Külső parancsok:** futtatás előtt manuális megerősítést igényelnek (`Ask` mód).
* **Delegálás:** `/permissions` vagy `/config` (Allow), `--dangerously-skip-permissions` (session), vagy `~/.gemini/antigravity-cli/settings.json` (globális).

### Skillek és Ágensek indítása (TUI használat)
Az integrációs script lefutása után az Antigravity felületén kétféleképpen is elindíthatod az egyes fázisok skill-jeit:
* **Slash parancsok:** Minden betöltött skill automatikusan egyedi slash paranccsá válik a promptban. A parancs neve a `SKILL.md` frontmatterében megadott `name` mezőből származik (sorszám nélkül). Például a 05-ös fázis indításához egyszerűen írd be:
  ```
  /as-analyze
  ```
* **Interaktív választómenü:** A `/skill` (vagy `/skills`) parancs beírásával egy vizuális menü ugrik fel a terminálban, ahonnan a nyilakkal (`↑/↓`) kiválaszthatod és az `enter` billentyűvel életre hívhatod a kívánt fázist.
* **Egyedi ágensek listázása:** A `/agens` (vagy `/agent`) paranccsal tekintheted meg a regisztrált, egyedileg konfigurált subagenteket.

## Codex CLI (OpenAI)

Ha a **Codex CLI**-t használod, a telepítő két különböző helyre dolgozik, mert a Codex az agenteket és a skilleket eltérő formátumban/helyen várja:

1. **Subagentek → `.codex/agents/<név>.toml`.** A Codex subagentek **TOML**-fájlok (nem markdown). A telepítő a markdown agent-definíciókat automatikusan TOML-ra fordítja, és kitölti:
   * `name`, `description` (az agent `role`-jából), `developer_instructions` (a teljes agent-prompt);
   * `model` és `model_reasoning_effort` — ezek **natívan hatnak** (a fájlban megadott érték elsőbbséget élvez a spawn-/`[agents]`-default/parent érték felett);
   * `sandbox_mode = "read-only"` a read-only agenteknél (`as-analyzer`, `as-researcher`, `as-doc-sync-planner`).
   * Futás közben a subagentek a `/agent` paranccsal listázhatók, illetve válthatsz közöttük.
2. **Skillek → `.agents/skills/as-<név>/SKILL.md`.** A Codex a **projekt-szintű** skilleket a `.agents/skills/` mappából olvassa (a `.codex/skills` csak legacy, user-szintű hely — projekt-szinten nem található meg). **A Codex a skillt `$`-ral hívja**: `$as-analyze` (a `$as-` beírására a felület felkínálja a skilleket). A `/as-analyze` alakot a Codex ismeretlen parancsnak veszi („Unrecognized command”) — mérve, `codex-cli` 0.147.0, interaktív munkamenetben. Ezért a Codex-telepítésben a skillek és a subagentek szövege, valamint a scriptek által kiírt következő lépés is `$as-…` alakú; a dokumentáció többi része a többi platform `/as-…` alakját mutatja.

> ⚠️ **Codex ↔ Antigravity kölcsönös kizárás.** A `.agents/skills/` mappát **a Codex ÉS az Antigravity is használja**, ezért egy projektbe a kettő közül gyakorlatilag csak az egyik telepíthető. A telepítő ezt figyeli: a platform kiválasztásakor előre figyelmeztet, és ha a másik platform már jelen van (`.codex/agents/` ↔ `.agents/agents/`), a telepítés előtt rákérdez, folytatod-e. Ha folytatod, a felülírt `.agents/skills/` utak kikerülnek a másik platform fájllistájából (`alespec-install.json`): annak eltávolítása nem törli őket, a `/as-version --verify`-ja hiányzónak mutatja őket, és a saját újratelepítése visszahozza a saját változatát.

---

## GitHub Copilot (CLI és VS Code)

Ha a **GitHub Copilotot** használod, a telepítő a skilleket és a subagenteket külön helyre írja:

1. **Skillek → `.github/skills/as-<név>/SKILL.md`.** A Copilot a skill-mappát csak a leírásával (`description`) indexeli, és a skill törzsét akkor tölti be, amikor meghívod. A hívás neve a skill frontmatterének `name` mezője (pl. `/as-write-spec`), a mappanév nem számít. A hívás `/as-…` — a CLI-ben és a VS Code Chatben is.
2. **Subagentek → `.github/agents/<név>.agent.md`.** A skill a subagentet a nevén indítja (pl. `as-researcher`). A frontmatterben csak a Copilot által ismert kulcsok állnak (`name`, `description`, `tools`, `model`, `reasoning-effort`): a keret saját nyilvántartó mezőit (`role`, `called_by`, `inputs`, `outputs`, `shared`) a telepítő kihagyja, mert a CLI az ismeretlen kulcsra minden ágens-indításkor figyelmeztet.

**Modellek.** A Copilot a `SKILL.md` `model` mezőjét **nem** veszi figyelembe: a fázis-skill a munkamenet modelljén fut (`--model`, `/model`). Az `.agent.md` `model` mezője viszont hat — a subagentek a `models.json` `copilot` blokkjában megadott modellen futnak. **A munkamenet modellje és effortja** ezért a tároló `.github/copilot/settings.json`-jából jön (`model`, `effortLevel` — a telepítő írja, ha a projekt nem hordoz mást; a Copilot csak megbízható tárolóban olvassa), az ágens effortja az `.agent.md` `reasoning-effort:` kulcsából. **Fázisváltáskor**, ha a következő fázis más effortot kér (a spec- és a terv-írás `high`, a többi `medium`), a záró üzenet a `/clear` helyett az újraindítás sorát adja: `copilot --model <modell> --reasoning-effort <szint>`, utána a parancsot. Részletek: [Modell- és effort-választás](model-selection.md).

> ⚠️ **A Copilot más platformok skill-mappáit is olvassa** (`.claude/skills/`, `.agents/skills/`). Ha ugyanaz a skill-név a `.github/skills/` alatt is áll, a Copilot-telepítésé nyer. Ha viszont a projektben csak egy másik platform (Claude Code, Codex, Antigravity) van telepítve, a Copilot annak a skilljeit veszi fel — egy másik scripts-mappával és a Copilot-ágensek nélkül. **Copilothoz a Copilot-telepítés kell**; egy másik platform telepítése nem helyettesíti, és a keret ezt nem ellenőrzi.

> ⚠️ **VS Code Copilot Chat:** a skillekhez olyan VS Code kell, amely a `.github/skills/` mappát ismeri (mérve: az 1.138 felkínálja a skilleket, az 1.108 nem, és beállítással sem kapcsolható be). Régebbi VS Code-hoz a keret nem ad tartalék alakot.

---
