# spec-kit és ale-spec: a scriptréteg összevetése

**Terület:** a spec-kit `scripts/` (bash, PowerShell, Python), `extensions/git`, `extensions/github`, `extensions/agent-context`, a `templates/commands/*.md` frontmatterének `scripts:` blokkjai és a `src/specify_cli/shared_infra.py`, összevetve az ale-spec `prompts/scripts/`, `prompts/shared-hu/` (git-preflight, context-check, phase-commit, python-cmd), `install.sh`, `install.ps1` és `install-helper.py` fájljaival.

**Rövidítések az útvonalakban:**
- `SK/` = `/home/adam/tmp/flowx/spec-kit/`
- `AS/` = `/home/adam/repositories/Alerant/ale-spec/`
- `AS/p/` = `AS/prompts/`

**Súly:** nagy / közepes / kicsi.

**Költség:** S = fél nap alatt; M = 1–3 nap; L = egy teljes kör (improve-list) vagy több.

---

## 0. A két scriptréteg szerepe: egy bekezdésben

**A spec-kit scriptjei** vékony, általános célú segédek. Megkeresik a projekt gyökerét és az aktív feature mappáját. Megnézik, hogy a `plan.md`, a `tasks.md` és a `spec.md` **létezik-e** (a tartalmukat nem vizsgálják). A sablont a felülírási rétegekből oldják fel, és mindezt egysoros JSON-ban adják vissza a promptnak (`{SCRIPT}` → „parse JSON for FEATURE_DIR…”). A git-tel kapcsolatos rész (branch-nyitás, számozás, auto-commit, init) és a GitHub-integráció **opt-in bővítmény**. Mindhárom futtatókörnyezetre (bash, PowerShell, Python) megvan, és paritás-tesztek tartják őket egyformán.

**Az ale-spec scriptjei** ezzel szemben **tartalmi kapuk**: összesen kb. 30 ezer sor Python (`analyze-gate-check.py` 4500 sor, `validate-gate-check.py`, `write-scope-check.py`, `contract-guard.py`, `run-tests.py` …). Ugyanakkor a feature-szintű adminisztráció nagy része (ciklusszám, branch-nyitás, worktree-döntés, maga a fázis-záró commit) **prózában van leírva, és az LLM hajtja végre**. A spec-kitben pont ez a rész scriptben él.

Az összevetés ezért aszimmetrikus. A spec-kit az ale-spec-nél gyengébb területen (tartalmi kapuk) nem versenyez. Abban viszont, amit csinál (a „plumbing”), sokkal érettebb.

---

## 1. Mi van jobban megcsinálva a spec-kitben, és át lehetne venni?

### 1.1 A ciklusszám és a branch-nyitás scriptben, nem az LLM-nél — **nagy**, költség: M

**spec-kit:** `SK/extensions/git/scripts/bash/create-new-feature-branch.sh`
- 133–206: a számozás forrásai:
  - a helyi branchek,
  - a távoli branchek fetch nélkül (`git ls-remote --heads`, 166–179),
  - `git fetch --all --prune`,
  - a `specs/` mappa.

  A következő szám ezek maximuma + 1.
- 151–154: a hibás időbélyeg-alakokat kiszűri.
- 539–564: a 244 bájtos GitHub-korlátra vágja a nevet.
- 566–601: `git checkout -b`; ha a branch már létezik, `--allow-existing-branch` mellett átvált rá.
- 606–632: JSON-kimenet (`BRANCH_NAME`, `FEATURE_NUM`).

Ugyanez megvan Pythonban (`create_new_feature_branch.py:182–281`) és PowerShellben is.

**ale-spec:**
- A számot az LLM számolja ki: `AS/p/skills-hu/01-add-cycles.md:116–125` (BQ2). A próza azt írja elő, hogy `git branch -a --list '*cycle-*'`, majd regex, majd a `roadmap.md` és az `ls specs/` maximuma + 1.
- A branch-nyitást is az LLM végzi: 01-add-cycles.md:318 (`git switch -c feature/cycle-NN-<name>`), :164, :436.
- A `git pull` előtti tisztaság-ellenőrzés szintén próza: `AS/p/shared-hu/git-preflight.md:73–78`.

Grep-pel ellenőriztem: a `prompts/scripts/` alatt egyetlen script sem futtat `git branch -a` vagy `ls-remote` parancsot. Következő sorszámot (`--next`) csak a `drift-check.py` ad, de az a driftekre vonatkozik.

**Miért számít:** ez az ale-spec saját alapelvét sérti („ami gépiesen eldönthető, azt script döntse el, ne LLM”: `AS/improvements/meta-improve-prompts.md`, a scriptek szakaszának eleje). A ciklusszám-ütközés ráadásul párhuzamos ciklusoknál a legdrágább hiba.

**Átvétel:**
1. Új script: `AS/p/scripts/cycle-open.py`. Két üzemmódja legyen:
   - `--next` (csak számol, mellékhatás nélkül: `ls-remote` + helyi branchek + `specs/` + `roadmap.md` címsorai),
   - `--create <név>` (kebab-case-ellenőrzés, a `conventions.md` `f_branch_naming` mezője szerinti prefix, `git switch -c`, a meglévő saját branch felismerése resume-ként, JSON-kimenet).
2. A `01-add-cycles.md` BQ2/BD5 szakaszai a script hívására szűkülnek.
3. A No-VCS ágat a script maga kezeli (`exit 0` + `vcs: none`).

### 1.2 A git-preflight döntési fája JSON-állapotként — **közepes**, költség: M

**spec-kit:** mindegyik script egyetlen JSON-sort ad a promptnak, és a prompt abból ágazik el:
- `SK/scripts/bash/check-prerequisites.sh:194–237`,
- `SK/scripts/python/setup_tasks.py:150–161`,
- a templates frontmatterje, pl. `SK/templates/commands/implement.md:3–6`, 54. sor.

**ale-spec:** a `AS/p/shared-hu/git-preflight.md:34–78` egy négyágú döntési fa, és az LLM három-négy git-parancs (`git worktree list`, `git rev-parse --git-common-dir`, `git branch --show-current`, `git status -sb`, `git log --branches --not --remotes`) kimenetéből vezeti le. A felfüggesztett ciklus (`suspended.md`) ellenőrzése szintén próza: `AS/p/shared-hu/context-check.md:29`.

**Átvétel:** egy `git-preflight.py --json` (vagy a `main-ahead-check.py` kiterjesztése) adja vissza ezeket:
- `{vcs, worktree: main|linked, head: main|own-cycle|foreign-cycle|detached, dirty: [...], unpushed: n, tools_present: bool, suspended: bool}`.

A próza ezután csak a kimenetre ágazik el. Ezzel a PW1/PW3/PW4/BQ3/BQ4 ágak felismerése determinisztikussá válik.

### 1.3 A telepítő manifestje: hash-követés, a testreszabás megőrzése, az elavult fájlok törlése, atomi írás — **nagy**, költség: L

**spec-kit:** `SK/src/specify_cli/shared_infra.py`
- 467–537: a manifestben minden telepített fájl SHA-256-ja szerepel. A frissítés (`refresh_managed`) csak azt írja felül, amelynek a hash-e változatlan. A kézzel módosított fájl `preserved` lesz, és figyelmeztetés jár hozzá.
- 768–822: az előző telepítés által rögzített, de a mostani csomagból hiányzó **elavult scripteket törli**, csak a nem módosítottakat.
- 324–345: atomi írás (`mkstemp` + `os.replace`).
- 185–219, 296–317: nem követi a symlinket, és nem ír a projekt gyökerén kívülre.
- 243–293: folyamatközi zár.
- 20–39: managed `.specify/.gitignore`.

**ale-spec:**
- `AS/p/scripts/install-helper.py:228–247`: `copy_helper_scripts` vakon `shutil.copy`-zik.
- 1000–1031: csak a **megszűnt skilleket** távolítja el, a megszűnt scripteket nem. Az `init-project.sh` például a 242. sorban ki van zárva a másolásból, de egy régebbi telepítés példánya a célprojektben marad.
- 1581–1650: az `alespec-install.json` verziót és commitot rögzít, fájlonkénti hash-t nem.

Grep-pel ellenőriztem: `sha256`, `manifest`, `stale` sem az `install.sh`-ban, sem az `install-helper.py`-ban nem szerepel. A célprojektben kézzel javított kapu-script vagy skill így újratelepítéskor szó nélkül elvész.

**Átvétel:**
- Az `install-helper.py` írjon egy `alespec-manifest.json`-t (relatív útvonal → sha256) a platform-mappába.
- Újratelepítéskor:
  - a változatlan hash-ű fájl felülírható,
  - az eltérő hash-ű fájlnál figyelmeztetés + `--force`,
  - a manifestben szereplő, de a csomagból hiányzó, változatlan fájlt a telepítő törli.

A T0/T1 tesztmátrixba (`AS/tests/lib/t0.py`, `t1.py`) egy „újratelepítés kézzel módosított fájllal” eset kell.

### 1.4 Robusztus Python-hívás Windowson: siker szerint, nem jelenlét szerint — **közepes**, költség: S

**spec-kit:**
- `SK/scripts/bash/common.sh:408–428`: a `_python3_command` sorrendje:
  - `SPECKIT_PYTHON_EXECUTABLE`,
  - `python3`,
  - `python`,
  - `py -3`.

  Mindegyiket **le is futtatja** és megnézi a 3-as főverziót.
- 95–129: indoklással (issue #3304) a „parse success” szerinti választás. A Microsoft Store `python3` stubja átmegy a `command -v`-n, de futáskor `exit 49`-cel elhasal.

**ale-spec:**
- `AS/install.ps1:1230–1241`: `Get-Command "python"`, különben `python3`, vagyis **jelenlét szerint**, futtatás és verzió-ellenőrzés nélkül, és a `py -3` nincs a jelöltek között. A Store stubja pontosan ezen csúszik át.
- A telepített skillek mindenhol `python3 <platform-scripts-mappa>/…`-t írnak, a hibát egy prózai visszaesési szabály kezeli: `AS/p/shared-hu/python-cmd.md` (20 skill emeli be). Windowson emiatt minden kapuhívás először elbukik, és az LLM-nek kell újrapróbálnia.

**Átvétel:**
- Az `install.ps1` (és az `install.sh`) **futtatással** válassza ki a működő parancsot: `python`/`python3`/`py -3` + `sys.version_info >= (3, x)`.
- Az `install-helper.py` ezt egy új helyőrzőn keresztül (`<python-cmd>`) a `substitute_scripts_dir` mintájára (`install-helper.py:366–376`) **beégeti** a skillekbe.

A `python-cmd.md` ezután csak tartalék lenne.

### 1.5 A stdout kódolása Windows-pipe-on — **közepes**, költség: S

**spec-kit:** `SK/scripts/python/setup_tasks.py:62–78` és `SK/extensions/github/scripts/python/resolve_tasks.py:34–50`. Ha a stdout nem tudja kódolni a `✓` jelet, ASCII-ra vált (`[OK]`). JSON-ban `ensure_ascii` a legacy pipe-hoz (resolve_tasks.py:246–248).

**ale-spec:** 9 script hívja a `stream.reconfigure(encoding="utf-8")`-t (pl. `drift-check.py:57`, `contract-guard.py:350–358`). Grep szerint **20 telepített script nem** hívja, köztük:
- `cycle-status.py`: 13 helyen `→`/`✅`/`✓`/`⚠`,
- `main-ahead-check.py`,
- `write-scope-check.py`,
- `worktree-setup.py`,
- `roadmap-merge.py`,
- `version-bump.py`,
- `notify.py`.

Egy agent által pipe-olt Windows-folyamatban a stdout ANSI kódlapú (cp1250/cp1252), és a `→` egyikben sincs benne. Valószínű `UnicodeEncodeError`. Ez Windowson mérendő, nem bizonyított hiba.

**Átvétel:** a reconfigure egy helyre kerüljön, a `lang_keys.py` importjába (38 script importálja), vagy egy `_io.py` segédbe. Plusz egy Pester-eset, amely egy scriptet pipe-on futtat.

### 1.6 Az LLM által generált szabad szöveg fájlon át, nem shell-argumentumként — **közepes**, költség: S–M

**spec-kit:**
- `SK/extensions/git/scripts/bash/auto-commit.sh:25–56`: `--message-file`. Beolvassa, majd azonnal törli, hogy ne kerüljön a commitba.
- `SK/extensions/git/commands/speckit.git.commit.md`, „Execution”: kimondja, hogy az agent által generált, a repó tartalmából származó szöveget **tilos** shell-parancsba interpolálni (`$(...)`, backtick, idézőjel). Fájl-író eszközzel kell fájlba írni, és az útvonalát átadni.

**ale-spec:**
- `AS/p/shared-hu/validate-loop.md:156–164`: a javító ágensek `JAVÍTVA:` sorai **szó szerint** dupla idézőjeles shell-argumentumként mennek a `round-log.py fix --item "…"` hívásba.
- Ugyanígy a `round-log.py close --finding/--note/--decision` (`round-log.py:850–857`).

Ezek a sorok kódrészletet, backticket, `$`-t is tartalmazhatnak. A következmény: elrontott idézés vagy parancs-behelyettesítés, és engedélylistás CI-ágensen elutasított parancs.

**Átvétel:** a `round-log.py`-ba `--items-file <json|tsv>` (és `--findings-file`) kapcsoló, a prózában pedig a spec-kit mondata. Az ale-spec a munkalistát már most is fájl-író eszközzel írja (validate-loop.md:150), tehát a minta ismert.

### 1.7 A fázis-záró commit egy scriptben — **közepes**, költség: M

**spec-kit:**
- `SK/extensions/git/scripts/bash/auto-commit.sh:180–211`: a változás-ellenőrzés, a stage és a commit egy scriptben van.
- A hívás horgonyból jön (`extension.yml:42–130`), tehát nem lehet „elfelejteni”.

**ale-spec:** `AS/p/shared-hu/phase-commit.md:24–48`, 5 lépés az LLM-nek:
1. 2.a: `secrets-check.py`,
2. 2.b: `cycle-status.py --write`,
3. 3: `git add specs/cycle-NN/` + `git commit -m "cycle-NN: <TAG>"`,
4. 4: `git log -1` + `git status --short` ellenőrzés, legfeljebb 2 próbával, és `--amend`, ha az üzenet eltér,
5. 5: `phase-close.py`.

A farok (5.) a `list20.4` óta script. Az 1–4. viszont próza, holott teljesen gépies.

**Átvétel:** egy `phase-commit.py --phase <tag> --cycle <mappa>`, amely sorban:
- `secrets-check`,
- `cycle-status --write`,
- a scope-olt `git add` (csak a ciklus mappája + a fázisnak engedélyezett roadmap-sor),
- a commit a pontos üzenettel,
- az önellenőrzés,
- végül a `phase-close` kimenetének továbbadása.

Ide illik a `write-scope-check.py` előzetes futtatása is (`AS/p/shared-hu/write-boundary.md`). **A spec-kit `git add .`-ját nem szabad átvenni** (lásd 3.x és 5.).

### 1.8 Csak olvasó üzemmód és mellékhatás-tiltás orkesztrátornak — **kicsi**, költség: S

**spec-kit:**
- `SK/scripts/bash/common.sh:163–178`: `--no-persist`, és a `SPECIFY_FEATURE_NO_PERSIST=1` a teljes folyamatfára.
- `check-prerequisites.sh:98–108`: `--paths-only` tisztán olvas.

**ale-spec:** a `main-ahead-check.py` `git fetch`-et futtat (`--fetch-timeout`). A `cycle-status.py --write` a `ale-spec.version`-be is ír (meta-improve-prompts: a `cycle-status.py` sora). A CI-futást az `AS_CI_RUN` env var jelzi, de egységes „ne írj semmit” kapcsoló nincs.

**Átvétel:** egy közös `ALESPEC_READONLY=1` env var, amelyet a kapuk tiszteletben tartanak. Hasznos a T3 viselkedési próbához és a párhuzamos worktree-khez.

---

## 2. Milyen funkció van a spec-kitben, ami az ale-spec-ben nincs?

| # | Funkció | spec-kit | ale-spec (grep-pel ellenőrzött hiány) | Súly | Költség |
|---|---|---|---|---|---|
| 2.1 | **Taskokból GitHub issue-k**, a T-azonosító szerinti duplikáció-szűréssel (nyitott + zárt issue, `\bT\d{3,}\b`, lapozás korai kilépéssel), és csak akkor, ha a remote GitHub | `SK/extensions/github/commands/speckit.github.taskstoissues.md` (Outline 1–6), `scripts/python/resolve_tasks.py` | Nincs. A `gh issue create` csak az `alespec-issue.py:160` alatt fordul elő, a keret saját hibáinak jelentésére. | kicsi–közepes (csapat-láthatóság; az ale-spec `06`-ja amúgy is ágensben futtatja a taskokat) | M (a `gh` + az Azure `az boards` ág; dedup a `tasks.md` T-azonosítóira) |
| 2.2 | **A coding-agent kontextusfájl karbantartása** (`CLAUDE.md`, `AGENTS.md`, `.github/copilot-instructions.md`, `.mdc` + `alwaysApply`): jelölők közötti, felülírható blokk az aktuális planra mutató hivatkozással, ágensenkénti alapértelmezett fájlnévvel | `SK/extensions/agent-context/scripts/python/update_agent_context.py:204–295`, `agent-context-defaults.json`, horgony: `after_specify`/`after_plan` | Nincs. A `CLAUDE.md`/`AGENTS.md` csak a `worktree-setup.py` másolási listájában szerepel (`AS/docs/hu/conventions.md:62–64`: „a telepítő a projekt gyökerébe semmit nem ír”). | kicsi (a spec-kit blokkja is csak egy plan-útvonal; az ale-spec a `/clear` + `input: @` mintával él) | S–M. **Vigyázat:** a branchenként váltakozó blokk párhuzamos ciklusoknál merge-ütközést okoz; ha átvesszük, a ciklusra nem, csak a `conventions.md`-re és a `specs/roadmap.md`-re mutasson. |
| 2.3 | **Felhasználói horgonyok minden parancs előtt és után** (`before_*`/`after_*`, `optional`, `prompt`, `enabled`, `condition`), így a bővítmény (git, agent-context) beköthető | `SK/extensions/git/extension.yml:42–130`, a horgony-protokoll pl. `SK/extensions/github/commands/speckit.github.taskstoissues.md`, „Pre-Execution Checks” | Nincs fázisonkénti felhasználói horgony; a `prompts/hooks/*/sandbox.sh` más célú. | közepes (a projektek saját lépései, pl. lint vagy jegykezelő, most csak a `conventions.md` tábláin keresztül férnek be) | L |
| 2.4 | **Sablon-felülírási rétegek** (`overrides/` → presetek prioritással → bővítmények → core), `prepend`/`append`/`wrap` kompozícióval; a script a feloldott sablon **tartalmát** adja vissza JSON-ban (`TEMPLATE_CONTENT`) | `SK/scripts/bash/common.sh:512–942`, `resolve-template.sh`, `setup-tasks.sh:52–61` | Nincs projekt-szintű felülírás. Az INCLUDE-feloldás build-time történik (`install-helper.py`), a célprojektben módosított skill újratelepítéskor elvész. A testreszabás helye a `conventions.md`. | közepes (az 1.3-mal együtt) | L |
| 2.5 | **Időbélyeges számozás** (`YYYYMMDD-HHMMSS`) a sorszám helyett, ütközésmentes elosztott csapatban | `create-new-feature-branch.sh:514–517`, `git-config.yml: branch_numbering` | Nincs; csak `cycle-NN`. | kicsi | M (a `cycle-NN` alakra sok parser épül, pl. `phase-close.py:52–53`, `cycle-status.py`, `roadmap-merge.py`) |
| 2.6 | **Branch-név sablon tokenekkel** (`{author}/{app}/{number}-{slug}`), érvényesítéssel (`{number}-` az utolsó szegmens elején) | `create-new-feature-branch.sh:329–426` | Részben megvan: a `conventions.md` `f_branch_naming` mezője, de az LLM alkalmazza, érvényesítés nélkül. | kicsi | S (az 1.1 scriptjébe) |
| 2.7 | **Pontos branch-név felülírása** (`GIT_BRANCH_NAME`) és **`--dry-run`** a névképzésre | `create-new-feature-branch.sh:495–499`, 521–525 | Nincs. | kicsi | S (az 1.1-gyel együtt) |
| 2.8 | **A GitHub 244 bájtos branch-név korlátja**, UTF-8-helyes vágással | `SK/scripts/bash/create-new-feature.sh:227–256`, 413–421 | Nincs. A név LLM-javaslat, kebab-case, jellemzően rövid. | kicsi | S |
| 2.9 | **Monorepo/CI projektgyökér felülírása** szigorú ellenőrzéssel (`SPECIFY_INIT_DIR`, csendes visszaesés nélkül) | `SK/scripts/bash/common.sh:27–73` | Nincs. A scriptek a cwd-hez képest relatív `specs/…`-szel dolgoznak (pl. `phase-close.py:51`). | kicsi | S–M |
| 2.10 | **Az aktuális feature mutatója a branch-névtől függetlenül** (`.specify/feature.json`, a `.gitignore` kezeli) | `common.sh:131–238`, `shared_infra.py:20–39` | Nincs. A ciklust az `input: @specs/cycle-…` paraméter és a branch-név adja. | kicsi (az ale-spec mintája explicitebb, ezt nem érdemes átvenni) | – |
| 2.11 | **Repo-inicializálás** első committal, ha nincs git | `SK/extensions/git/scripts/bash/initialize-repo.sh` | A `00` No-VCS ágat kezel, `git init`-et nem ajánl. | kicsi | S |
| 2.12 | **A parancs-szintaxis a platformhoz igazodik** a hiba- és következő-lépés üzenetekben (`/speckit.plan` vs `/speckit-plan` vs `$speckit-…`) | `common.sh:245–375`, `shared_infra.py:348–405` | A `phase-close.py:190–217` mindig `/as-…`-t ír. Az ale-spec doksija szerint a Codex is slash-parancsként adja a skilleket (`AS/docs/hu/platform-integration.md:101`), a spec-kit szerint viszont a Codex skills-módban `$…`. **Platformonként ellenőrizendő.** | kicsi | S |

---

## 3. Mi van az ale-spec-ben rosszul megcsinálva a spec-kithez képest?

| # | Hiba | ale-spec hely | spec-kit ellenpélda | Súly | Költség |
|---|---|---|---|---|---|
| 3.1 | **Saját elvét sérti:** a ciklusszám, a branch-nyitás, a worktree-helyzet felismerése és a fázis-záró commit gépies, de próza írja elő, és az LLM hajtja végre | `01-add-cycles.md:116–125`, `:318`; `git-preflight.md:34–78`; `phase-commit.md:24–44` | `create-new-feature-branch.sh`, `auto-commit.sh` | nagy | M (1.1 + 1.2 + 1.7) |
| 3.2 | **A Python-választás jelenlét szerint történik**, verzió-ellenőrzés és `py -3` nélkül; a Store stubja átmegy rajta; a skillek beégetett `python3`-mal indulnak | `install.ps1:1230–1241`; `python-cmd.md` | `common.sh:95–129`, `408–428` | közepes | S |
| 3.3 | **Hiányos stdout-kódolás:** 20 telepített script nem hívja a reconfigure-t, és többségük nem-cp125x karaktert ír ki | lásd 1.5 | `setup_tasks.py:62–78` | közepes (Windowson mérendő) | S |
| 3.4 | **Shell-argumentumban utazó LLM-szöveg** (a `JAVÍTVA:` sorok, findingek, note-ok) | `validate-loop.md:156–164`, `round-log.py:850–869` | `auto-commit.sh:25–56` + `speckit.git.commit.md` | közepes | S–M |
| 3.5 | **A telepítő vakon felülír, és az elavult scripteket nem takarítja**; a manifestben nincs hash | `install-helper.py:228–247`, `1000–1031` | `shared_infra.py:467–537`, `768–822` | nagy | L |
| 3.6 | **A kapu-scriptekre (kb. 30 ezer sor) gyakorlatilag nincs egységteszt.** A `tests/` alatt a T0–T3 keret-teszt (telepítés, betöltés, viselkedés), és a `script_calls.py` csak `--help`/hibás-argumentum golden kimenetet vet össze. `test_*.py` csak a fixture-projektben van. A T3-ban a scriptek közül főleg az `analyze-gate-check.py` szerepel (7×), kb. 40 scriptből. | `AS/tests/` (find: `test_*.py` csak `tests/fixture/tests/test_textkit.py`), `tests/lib/t3cases.py` | `SK/tests/`: 6391 `def test_`; script-szintű és paritás-tesztek (pl. `tests/extensions/git/test_git_extension.py` 116 teszt, `test_create_new_feature_python_parity.py` 57) | nagy | L (fokozatosan: először a `doc_parsers.py`, a `write-scope-check.py`, a `phase-close.py`, a `round-log.py`) |
| 3.7 | **A script → prompt kimenet nagyrészt szöveg**, „írd ki szó szerint”. JSON-t 7 script tud (`--json`): `alespec-version`, `alespec-issue`, `drift-check`, `local-tls`, `round-log`, `run-tests`, `write-scope-check`. A döntési pontok (`cycle-status`, `main-ahead-check`, `failure-counter` exit kódjai) szövegből ágaznak el. | `prompts/scripts/*.py` | Minden spec-kit script `--json`, egysoros, stabil kulcsokkal | közepes | M (csak a döntési pontokon kell) |
| 3.8 | **Csendes visszaesés hiányzó scriptnél:** „Ha a script hiányzik (régi telepítés), a lépés kimarad” | `phase-commit.md:26`, `:31` | A spec-kit ilyenkor kemény hibát ad (`create-new-feature-branch.sh:260–271`: „refuse rather than silently falling back”) | kicsi–közepes (az 1.3 manifestje feleslegessé tenné a régi telepítés esetét) | S |

---

## 4. Miben sokkal jobb a spec-kit?

1. **A tesztelt plumbing.** Kb. 6400 teszt, köztük bash/PowerShell/Python paritás-tesztek (`SK/tests/parity_helpers.py`, `test_*_python_parity.py`, `tests/extensions/*/…parity…`). A scriptek kommentjei konkrét issue-számokra hivatkoznak (#3025, #3026, #3304, #4128, #3076), vagyis a hibákból regressziós teszt lett. Az ale-spec scriptrétegére ez nem igaz (3.6).
2. **A telepítés és a frissítés biztonsága.** Hash-alapú manifest, testreszabás-megőrzés, elavult fájlok takarítása, atomi írás, symlinkek elutasítása, zár, managed `.gitignore` (`shared_infra.py`). Az ale-spec telepítője ehhez képest egy másoló (3.5).
3. **Platform-edge-case-ek tudatos kezelése:**
   - macOS bash 3.2 (`create-new-feature.sh:307–309`),
   - BSD sed (`--*` vs `\+`, 151–153),
   - `CDPATH` (`common.sh:40–43`),
   - `printf` vs `echo` `-n`/`-e` névnél,
   - a Windows Store stubja (`common.sh:100–106`),
   - cp1252 pipe (`setup_tasks.py:62–78`),
   - UTF-8-helyes bájt-vágás,
   - Unicode feature-név (`create-new-feature.sh:154–214`).

   Az ale-spec Python-only döntése sok ilyet eleve kiküszöböl, a Windows-hívás és a kódolás viszont nála is nyitott (3.2, 3.3).
4. **Modularitás.** A git, a GitHub és az agent-context **opt-in bővítmény**, saját manifesttel, konfiggal, horgonyokkal, letiltható és eltávolítható. Git nélkül csendben, figyelmeztetéssel degradál (`SK/extensions/git/README.md`, „Graceful Degradation”). Az ale-spec-ben minden a magban van, a No-VCS ágat pedig prózai kapuk kezelik szétszórva.
5. **Egységes, gépi szerződés a script és a prompt között** (`scripts:` frontmatter + `{SCRIPT}` + JSON-kulcsok), platformonként feloldva. Az ale-spec-ben a scripthívások a prózában szétszórva, szabad formában élnek.

---

## 5. (Röviden) Miben jobb az ale-spec?

- **A tartalmi kapuk.** A spec-kit scriptjei csak fájl-létezést néznek (`check-prerequisites.sh:139–163`). Az ale-spec-ben `analyze-gate-check.py` (kereszt-fázisos szerkezeti kapu), `write-scope-check.py` (írási határ), `contract-guard.py` (szerződés-integritás), `validate-gate-check.py`, `dod-check.py` és `report-gate-check.py` dolgozik, és az EG1 szerint **a fogadó fázis újrafuttatja** a kaput (`AS/p/skills-hu/04-write-tasks.md:45–57`). Ennek a spec-kitben nincs megfelelője.
- **A commit szűkebb és ellenőrzött.** Az ale-spec csak a ciklus mappáját stage-eli, pontos üzenettel, utólagos `git log`/`git status` ellenőrzéssel, előtte `secrets-check` fut (`phase-commit.md:26–44`). A spec-kit `git add .`-tal mindent commitol (`auto-commit.sh:208`, `auto_commit.py:180`, `initialize-repo.sh:318`), titokvédelem nélkül.
- **Párhuzamos ciklusok.** Worktree-kezelés (`worktree-setup.py`, PW1–PW5), a fő branch előreszaladásának kapuja (`main-ahead-check.py`) és a roadmap háromutas merge-e (`roadmap-merge.py`). A spec-kitben ilyen nincs.
- **Determinisztikus következő lépés** a lemez állapotából (`phase-close.py`). A spec-kit `handoffs` mezője statikus.
- **Egy implementáció (Python), nem három.** Nincs háromszoros karbantartás és paritás-adósság. A spec-kit „bash” változata egyébként is Pythonra támaszkodik az Unicode-hoz, a YAML-hoz és a registryhez (`common.sh:408–510`, `create-new-feature.sh:182–213`, `update-agent-context.sh:31–40`), tehát a hármasság részben csak látszat.
- **A scriptek üzenetei a projekt nyelvén szólnak** (`lang_keys.py`, `ui()` kulcsok, hu/en paritás-kapuval). A spec-kit csak angolul.
- **A branch-nevet a felhasználó hagyja jóvá** (`01-add-cycles.md` BD5). A spec-kit stop-szavas heurisztikája (`create-new-feature-branch.sh:451–493`) gépi, de vak.
