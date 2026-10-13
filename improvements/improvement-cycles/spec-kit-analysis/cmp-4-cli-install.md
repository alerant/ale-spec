# 4. összevetés — CLI és telepítés: spec-kit `specify` vs. ale-spec telepítő

**Forrás-állapot:** spec-kit `04437605` (2026-10-09), `specify-cli 1.1.4.dev0`; ale-spec `improve-list22` ág (munkafa).
**Rövidítések:** SK = `/home/adam/tmp/flowx/spec-kit`, AS = `/home/adam/repositories/Alerant/ale-spec`.
**Súly:** nagy / közepes / kicsi. **Költség:** S (≤ fél nap), M (1–3 nap), L (egy hét vagy több).

## 0. A két oldal röviden

| Szempont | spec-kit | ale-spec |
|---|---|---|
| Terjesztés | pip/uv/pipx csomag (`SK/pyproject.toml`, `specify = specify_cli:main`), a sablonok a wheelbe csomagolva (`force-include`) | git-klón + `AS/install.sh` (1200 sor) / `AS/install.ps1` (1258 sor) → `AS/prompts/scripts/install-helper.py` (1964 sor) |
| Platformok | 43 integrációs mappa, ebből 28 `multi_install_safe` (`SK/src/specify_cli/integrations/*/`) | 5 (+1 deprecated): claude, copilot, cursor, codex, antigravity, antigravity-legacy (`AS/install-helper.py:358`) |
| Mit telepít | parancsot / skillt (`speckit-<név>`), közös `.specify/` infrastruktúrát, opcionálisan natív ágens-hookokat | skillt (`as-<név>`) **és subagentet** platform-natív formában, modell+effort beinjektálva (`models.json`), scripteket a platform-mappába, `.ci/`-t, `.alespec-*` mappákat |
| Telepítési nyilvántartás | fájlonkénti SHA-256 manifest: `.specify/integrations/<key>.manifest.json` (`SK/.../integrations/manifest.py`) + `.specify/integration.json` (séma-verzióval) | `alespec-install.json` platformonként: forrás-verzió, nyelvek, dátum — **fájllista nincs** (`AS/install-helper.py:1631`) |
| Életciklus-parancsok | `init`, `integration install/upgrade/uninstall/switch/use/status/list/info/search`, `self check/upgrade`, `version --json`, `check` | `install.sh` (újrafuttatás = frissítés, `--force`), `/as-version` |

---

## 1. Mi van jobban megcsinálva a spec-kitben, és átvehető (hogyan)?

### 1.1 Fájlonkénti hash-manifest a telepített fájlokról — **nagy**, költség **M**
- **SK:** `integrations/manifest.py` — `IntegrationManifest.record_file()` írás közben rögzíti a SHA-256-ot; `check_modified()` (340. sor) összeveti a lemezzel; `save()` atomikusan ír (`tempfile` + `os.replace`). A manifest `ownership_modes` (`whole`/`partial`/`shared`) és `recovered_files` mezője megkülönbözteti a teljesen saját, a közösen írt (pl. `settings.json`) és a telepítéskor már meglévő fájlt.
- **AS:** `install-helper.py:1631 write_install_info()` csak verzió-metaadatot ír; a telepítő azt sem tudja, mit telepített legutóbb.
- **Átvétel:** a `write_install_info()` kapjon `files: {relpath: sha256}` mezőt. A `process_*` függvények minden kiírása egy közös `write_tracked(path, content)` hívón menjen át (most `open(...,'w')` szórva: `install-helper.py:1041`, `1361`, `1397`, `1556` stb.), amely gyűjti a hasheket. A `.alespec-hooks/sandbox.sh` és a `settings.json` ne kerüljön `whole` tulajdonba (a sandbox a projekté, a settings közös). Ezen az egy lépésen múlik az 1.2, 1.3, 1.4 és 2.1 is.

### 1.2 Módosítás-felismerés frissítéskor — **nagy**, költség **S** (az 1.1 után)
- **SK:** `integrations/command_upgrade.py` — `old_manifest.check_modified()`; ha van helyben módosított fájl, a frissítés `--force` nélkül megáll, és felsorolja őket. A dokumentáció ugyanezt ígéri (`SK/docs/upgrade.md`, „What stays safe?”).
- **AS:** `install.sh:569 has_existing_content` + `ask_conflict` csak azt nézi, **üres-e** a `.claude/agents` / `.claude/skills` mappa. Ha a felhasználó belejavított egy `as-*/SKILL.md`-be vagy egy ágensbe, a `--force` (és interaktívan az „f”) **szó nélkül felülírja**; ha viszont csak a saját, keret-idegen skilljei vannak ott, a nem interaktív futás `--force` nélkül fölöslegesen megáll.
- **Átvétel:** újratelepítéskor a régi manifest hash-ei alapján lista a módosított keret-fájlokról; ha van ilyen: interaktívan kérdés, nem interaktívan `--force` nélkül megállás. A „van-e tartalom a mappában” ütközés-vizsgálat helyett ez legyen a mérce.

### 1.3 Elavult fájlok eltávolítása a manifest különbségéből — **nagy**, költség **S** (az 1.1 után)
- **SK:** `command_upgrade.py` „Phase 2”: `stale_keys = set(old_files) - set(new_files)`, és csak azt törli, aminek a hash-e még egyezik (`manifest.uninstall(..., remove_manifest=False)`).
- **AS:** kézzel vezetett, eseti listák és függvények: `DEPRECATED_SKILL_STEMS` (`install-helper.py:1000`), `remove_copilot_instruction_skills` (`1424`), `_remove_stale_agent_file` (`1240`). Egy **megszűnt subagent** (`process_claude` csak ír, `1361`) vagy egy **megszűnt script** (`copy_helper_scripts`, `228`) örökre bent marad a célprojektben. A `_is_framework_skill` (`1008`) azt nézi, szerepel-e az `alespec` szó a fájl első 2000 karakterében — egy felhasználói skill, amely a keretre hivatkozik, ezen a próbán „keretfájlként” átmegy.
- **Átvétel:** a régi manifestben szereplő, az újban már nem szereplő, változatlan hash-ű fájlok törlése naplósorral; a `DEPRECATED_SKILL_STEMS` és a két eseti függvény ezután kivezethető (az első manifest nélküli frissítéshez egy körig maradjanak).

### 1.4 Integritás-ellenőrző parancs (status/doctor) — **közepes**, költség **S** (az 1.1 után)
- **SK:** `integration_status.py` — 17 féle, kódolt lelet (`managed-files-modified`, `managed-files-missing`, `manifest-unreadable`, `unsafe-multi-install`, `unknown-integration` …), súlyossággal és javaslattal; `integrations/command_status.py` szövegesen és `--json`-nal is kiírja.
- **AS:** `/as-version` (`alespec-version.py`) csak a verzió-sort írja; azt nem tudja megmondani, hogy hiányzik vagy átíródott-e egy skill, ágens vagy script. Pedig a `shared/subagent-missing.md` a hiányzó subagentet „telepítési hibának” nevezi — ezt ma senki nem méri előre.
- **Átvétel:** `alespec-version.py --verify` (exit 0/1): a manifest alapján hiányzó és módosított fájlok listája. Olcsó, és a `cycle-status.py` vagy a fázisok belépője is hívhatja.

### 1.5 Platform-tudás egy helyen, deklaratívan — **közepes**, költség **M**
- **SK:** egy platform = egy osztály néhány attribútummal (`integrations/gemini/__init__.py` 49 sor: `config`, `registrar_config`, `CANONICAL_TO_NATIVE`), a közös viselkedés a bázisosztályokban (`base.py`: `MarkdownIntegration`, `TomlIntegration`, `YamlIntegration`, `SkillsIntegration`). Új platformhoz checklist van (`SK/integrations/CONTRIBUTING.md`), és generátor is (`integrations/command_scaffold.py`).
- **AS:** a platform-tudás **három helyen** él: `install.sh` (`install_claude`/`install_copilot`/… `688`–`870`, menü, kölcsönös kizárás), `install.ps1` (ugyanez PowerShellben, 33 függvény), `install-helper.py` (`process_*`, `SCRIPTS_DIR_BY_PLATFORM`, `if platform == …` lánc `1934`–`1948`). Az öt `install_*` shell-függvény lényegében azonos (mappa, ütközés, helper-hívás).
- **Átvétel:** egy `PLATFORMS` tábla az `install-helper.py`-ban (mappa, skill- és ágens-hely, ágens-formátum, scripts-hely, kizárások), a shell-oldal pedig csak bekérdezi (`install-helper.py --list-platforms`). Az ütközés-vizsgálat és a kölcsönös kizárás is átkerül Pythonba, így bash és PowerShell alatt ugyanaz a kód fut. A teljes osztályhierarchia **túltervezés** volna öt platformra — a tábla elég.

### 1.6 Atomikus írás, legalább a nyilvántartásnál — **kicsi**, költség **S**
- **SK:** `manifest.py save()` → `mkstemp` + `os.replace`; a teljes életciklus naplózott és visszagörgethető (`integrations/_lifecycle.py:_transaction`, projekt-szintű zárral).
- **AS:** a helper menet közben ír; egy kivétel félig telepített állapotot hagy (régi és új fájlok vegyesen), és az `alespec-install.json` az utolsó lépés, vagyis a régi verziót mutatja.
- **Átvétel:** a manifest és az `alespec-install.json` atomikus írása, a manifest a végén. A spec-kit-féle napló + rollback + inter-process zár (`_lifecycle.py`, ~600 sor) **túltervezés**: egy git-alatt álló projektben a `git checkout -- .claude` elég visszaút.

### 1.7 Séma-verzió a nyilvántartásban — **kicsi**, költség **S**
- **SK:** `integration_state.py:12 INTEGRATION_STATE_SCHEMA = 1`, az újabb sémát `schema_too_new` hibával utasítja el (67. sor).
- **AS:** az `alespec-install.json`-ban nincs sémamező; a mezőkészlet körről körre bővült (`base_version`, `commits_since`, `docs_ref`), az olvasó (`alespec-version.py`) hallgatólagos alapértékekre hagyatkozik.
- **Átvétel:** `"schema": 1` mező; az 1.1 fájllistájával együtt `2`.

### 1.8 Claude-skill frontmatter: `argument-hint` — **kicsi**, költség **S**
- **SK:** `integrations/claude/__init__.py` — `ARGUMENT_HINTS` parancsonként, a `post_process_skill_content` beinjektálja (a YAML-folytatósorokra is figyelve); `user-invocable: true` és `disable-model-invocation: false` kifejezetten.
- **AS:** a skillek strukturált argumentumot várnak (`input: @…`, `kör-mappa: …`, lásd `phase-close.py:190`), de `argument-hint` nincs (`grep -rln argument-hint AS/prompts` → üres).
- **Átvétel:** a `descriptions.json` mellé egy rövid tipp skillenként, amelyet a `prepare_skill_content` Claude-on (és ahol a platform ismeri) beír.

---

## 2. Funkció, ami a spec-kitben megvan, az ale-spec-ben nincs

| # | Funkció | spec-kit | ale-spec (grep) | Súly | Érdemes? |
|---|---|---|---|---|---|
| 2.1 | **Eltávolítás** (`uninstall`) — csak a változatlan hash-ű fájlokat törli, a módosítottakat jelenti | `integrations/command_uninstall.py`, `manifest.py:368 uninstall()` | nincs (`grep -i uninstall install.sh install.ps1 install-helper.py` → csak a „trailing slash eltávolítás”) | közepes | **igen**, S az 1.1 után (`install.sh --uninstall --platform X`) |
| 2.2 | Platform **váltása** (`switch`), alapértelmezett platform (`use`) | `integrations/command_switch.py`, `command_use.py` | csak figyelmeztetés a Codex↔Antigravity közös `.agents/skills/` miatt (`install.sh:610`); a régi platform fájljai maradnak | kicsi | csak a 2.1-gyel együtt: `--uninstall` + telepítés |
| 2.3 | „Van újabb?” ellenőrzés és önfrissítés (`self check`, `self upgrade --tag`) | `selfs/command_check.py`, `selfs/command_upgrade.py`, `_version.py:107 _fetch_latest_release_tag` | nincs (`grep ls-remote\|latest alespec-version.py` → üres); frissítés = `git pull` + `./install.sh --force` | kicsi | részben: `alespec-version.py --check` a forrás `git ls-remote --tags` alapján; az önfrissítés felesleges, mert a forrás egy git-klón |
| 2.4 | Gépi olvasású verzió és képességlista (`specify version --json --features`) | `command_version.py`, `_operation_version.py` | `alespec-version.py --json` a nyers fájlt adja, képességlista nincs | kicsi | nem kell |
| 2.5 | **Natív ágens-hookok** telepítése platformonként leképezett eseménynevekkel (SessionStart → Gemini `BeforeAgent`, Cursor `sessionStart`, opencode TS-plugin; időkorlát ms/s átváltással) | `events/__init__.py` (2678 sor), `install_integration_events` (1352), osztályonként `CANONICAL_TO_NATIVE`, `events_config_file` | nincs ágens-hook (`grep SessionStart\|PreToolUse` → üres); a `.alespec-hooks/` a projekt telepítési hookja, más fogalom | közepes | **célzottan igen**: a `.alespec-secrets/` olvasási tiltása ma csak Claude-on gépi (`install-helper.py:1697` `permissions.deny`), a többi platformon README-szöveg (`installation.md:76`). Egy `PreToolUse`-jellegű tiltó hook Cursoron/Copiloton/Codexen ezt pótolhatná — platformonként mérni kell, hogy blokkol-e. A teljes eseményrendszer **túltervezés**. |
| 2.6 | „Hozd a saját ágensed” (`generic`, `--commands-dir`) | `integrations/generic/__init__.py` | nincs | kicsi | nem: az ale-spec subagentekre és modell-injektálásra épül, ezt egy általános célmappa nem adja meg |
| 2.7 | Fej nélküli ágens-futtatás egységes interfésze (`build_exec_args` platformonként, felülírás env-ből: `SPECKIT_INTEGRATION_<KEY>_EXECUTABLE`, `_EXTRA_ARGS`) | `base.py:252`, `:302`, `:324`; pl. `cursor_agent/__init__.py` (`-p --trust --approve-mcps --force`) | részben megvan: `.ci/ci-run-skill.sh` + `--ci-agent`, `--ci-agent-command` sablon (`installation.md:46–48`) | kicsi | a `cursor_agent` fej nélküli kapcsolóinak indoklása (`--approve-mcps` nélkül az MCP-hívás csendben elmarad) hasznos ellenőrzőlista a `.ci/` cursor-ágához |
| 2.8 | Integrációs katalógus, külső adapterek bizalmi modellel (csomag-hash, `--trust-integration`) | `integrations/catalog/`, `installer.py:149 _VerifiedSourceLoader`, `:231 package_hashes`, `SK/integrations/README.md` | nincs | kicsi | **nem**: egy 5 platformos, egy csapat által karbantartott keretnek nincs szüksége bővítmény-piactérre |
| 2.9 | Letöltés-biztonság (méretkorlát, zip-bomba, útvonal-bejárás, Windows-fenntartott nevek, átirányítás-szűrés) | `_download_security.py` (1275 sor) | nincs, és **nem is kell**: az ale-spec telepítő nem tölt le semmit (`grep curl\|wget install.sh` → csak súgószöveg) | — | nem |
| 2.10 | Hitelesítés-szolgáltatók (GitHub, Azure DevOps, Bitbucket; `~/.specify/auth.json`, `token_env`) | `authentication/*.py`, `SK/docs/reference/authentication.md` | csak az `alespec-issue.py` GitHub-tokenje a `.alespec-secrets/`-ből | — | nem: nincs letöltés, amit hitelesíteni kellene |
| 2.11 | MCP-szerver (`specify mcp`, stdio) | `mcp_server/server.py`; a dokumentáció szerint kísérleti, csak a `version` parancsot futtatja (`SK/docs/reference/mcp.md`), a kód mellé az `artifact list/info/lookup` eszközt is regisztrálja (`artifacts/_mcp.py:48–68`) | nincs | — | **nem**: a mai formájában nincs benne olyan tudás, amit egy ale-spec MCP-szerver érdemben adna; a dokumentáció és a kód ráadásul eltér egymástól |
| 2.12 | Artefaktum-leltár (`specify artifact list/info/lookup --json`: melyik réteg — beépített, preset, bővítmény, felülírás — adja a parancsot) | `artifacts/` | nincs | — | nem: az ale-spec-ben nincs preset- és bővítményréteg, amit szét kellene bogozni |
| 2.13 | Offline / air-gapped csomag (wheel + függőségek) | `SK/docs/install/air-gapped.md`, `pyproject.toml` `force-include` | nincs rá szükség: a telepítő eleve hálózat nélkül fut egy repó-másolatból | — | lásd 3.6 (a zip-forrás verziója) |

---

## 3. Mi van az ale-spec-ben rosszul a spec-kithez képest?

### 3.1 A `--force` szó nélkül felülírja a helyben módosított keretfájlokat — **nagy**
`AS/install.sh:581 ask_conflict` → `CONFLICT_ANSWER=0`, majd a helper mindent újraír. Nincs lista arról, mi veszett el. A spec-kit ugyanitt megáll (`command_upgrade.py`, `check_modified`). Javítás: 1.1 + 1.2.

### 3.2 Névütközés: a subagentek és a scriptek névtér nélkül települnek — **közepes/nagy**
A tizenkét ágens neve általános (`reviewer`, `researcher`, `test-runner`, `analyzer` — `AS/prompts/agents-en/`), és `.claude/agents/<név>.md` alá kerül (`install-helper.py:1361`); a projekt saját `reviewer.md`-jét a telepítő **figyelmeztetés nélkül felülírja**. A scriptek a szintén általános `.claude/scripts/` mappába kerülnek (`notify.py`, `run-tests.py`, `secrets-check.py` …, `install-helper.py:228`). A spec-kit mindent `speckit-` előtaggal (`claude/__init__.py` `_render_skill`), a közös scripteket pedig a saját `.specify/` mappájába ír. Javítás: vagy `as-` előtag az ágensneveken (törő változás: a skillek névvel hívják a subagenteket, és a `models.json` kulcsai is érintettek — költség M), vagy legalább ütközés-ellenőrzés: ha a célfájl létezik, de nincs a régi manifestben, akkor kérdés vagy megállás (költség S az 1.1 után). A scripteknek egy `.claude/alespec-scripts/` mappa (S–M, mert a `<platform-scripts-mappa>` feloldás és a `python-cmd.md` is érintett).

### 3.3 Elavult ágensek és scriptek bent maradnak — **közepes**
Lásd 1.3. A skillekre van eseti lista, az ágensekre és a scriptekre nincs; az `_is_framework_skill` (`install-helper.py:1008`) pedig egy szóra keres a fájlban.

### 3.4 A telepítő maga „symlinkről” beszél, pedig másol — **kicsi** (de félrevezető)
`AS/install.sh:6` („…a célprojektbe symlink-ekkel”), `install.sh:151` és `install.ps1:196` (üdvözlő szöveg: „symlink-ek segítségével”), a vezérlő függvény neve `create_symlinks` (`install.sh:879`, hívás `1194`), a `docs/hu/installation.md:139` szerint pedig a platform „a symlinkelt definíciókat” olvassa be; a `95.`, `98.` és `102.` sor szerint a telepítő „linkeli be” az ágenseket. Valójában fájlmásolás és -generálás történik (`shutil.copy`, `open(...,'w')`); a tudásbázis maga írja, hogy a szimlink-alapú út elavult, és soha nem használták (`improvements/meta-improve-prompts.md:129–131`). A spec-kit a szimlinket csak fejlesztői módban használja, és kifejezetten jelöli (`base.py` `dev_no_symlink`). Javítás: szövegcsere öt helyen és függvény-átnevezés (S).

### 3.5 A telepítő logikája két shell-nyelven, kétszer van megírva — **közepes**
`install.sh` (1200 sor) és `install.ps1` (1258 sor) ugyanazt a menüt, ütközés-kezelést, kölcsönös kizárást, `history`-kezelést és flag-feldolgozást valósítja meg; a Python-helper csak a fájlírást végzi. Minden telepítő-változás kétszer kerül be, és két tesztkészletet kíván (`tests/bats/install.bats`, `tests/pester/install.Tests.ps1`). A spec-kit egyetlen Python CLI, és a platformfüggő ág csak a futtatott scriptek változatában van (`--script sh|ps|py`). Javítás: a döntési logika átkerül a helperbe (lásd 1.5), a két shell-script néhány tucat soros indító lesz (M–L; a bats/pester tesztek jó része Python-tesztté válhat).

### 3.6 Zip-ből telepítve a verzió `null` — **kicsi**
`install-helper.py:1599 source_version()` csak gitből tud verziót; git nélküli forrásnál `version: null`, `source: "no-git"`. A spec-kitben a verzió a csomag metaadata (`_version.py:54 _get_installed_version`), forrásból függetlenül. Javítás: a kiadási archívumba `VERSION`/`.alespec-release.json` (pl. `git archive` + `.gitattributes export-subst`, vagy egy kiadási lépés írja); a helper git hiányában ezt olvassa (S). Az AS repóban ma nincs `.gitattributes` és `VERSION` fájl.

### 3.7 Codex: valószínűleg rossz hívási alak a záró üzenetekben — **közepes, mérni kell**
A spec-kit szerint a Codex skill-módban `$<skill>` alakkal hív (`SK/src/specify_cli/_invocation_style.py:12 DOLLAR_SKILLS_AGENTS = {"codex", …}`, `get_invocation_prefix`), a Kimi `/skill:` alakkal. Az ale-spec minden platformra `/as-…`-ot ír (`phase-close.py:190–197`), és a dokumentációja Codexre is ezt állítja (`docs/hu/platform-integration.md:101`: „A skillek slash-parancsként érhetők el (pl. `/as-analyze`)”). Az egyik oldal téved, vagy a Codex mindkét alakot elfogadja; ezt egy Codex-munkamenetben meg kell mérni. Ha a spec-kitnek van igaza, a `phase-close.py` kapjon platformonkénti előtag-táblát (a platformot az `alespec-install.json` megadja) — költség S.

### 3.8 A tudásbázis és a kód eltér a kiadási címke szabályában — **kicsi**
`improvements/meta-improve-prompts.md:24`: „a release-címke csak a `main`/`master` címkézett commitjáról telepítve”. A kód (`install-helper.py:1615–1622`) és a felhasználói dokumentáció (`installation.md:72`) szerint: ha a HEAD pontosan `v*` címkén áll, és a munkafa tiszta — ágat nem néz. A tudásbázis mondata javítandó (S).

---

## 4. Miben sokkal jobb a spec-kit?

1. **Telepítési életciklus.** Telepítés, frissítés, eltávolítás, váltás és állapot-lekérdezés egyetlen nyilvántartásra (hash-manifest) épül, ezért a frissítés tudja, mi az övé, mi módosult és mi avult el (`integrations/manifest.py`, `command_upgrade.py`, `command_uninstall.py`, `integration_status.py`). Az ale-spec-ben ehhez képest a frissítés = „írj felül mindent, és törölj néhány név szerint ismert régi fájlt”. **Ez a legnagyobb különbség.**
2. **Platform-lefedettség és bővíthetőség.** 43 integrációs mappa, egy új platform egy kis osztály (`gemini` 49 sor), registry-tesztekkel (`SK/tests/test_agent_config_consistency.py`, `tests/integrations/` ~50 fájl) és scaffold-generátorral. Az ale-spec 5 platformja három fájlban, két shell-nyelven él. (Igaz, a spec-kit „platformja” jóval kevesebbet telepít: subagentet és modellt nem.)
3. **Terjesztés és verzió.** Rendes Python-csomag szemverrel, `uvx`/`pipx` telepítéssel, `self check`/`self upgrade --tag`-gel, egy dokumentált air-gapped úttal (`SK/docs/upgrade.md`, `docs/install/*`). Az ale-spec a klónozott repóra és a `git describe`-ra épít.
4. **Fájlrendszer-higiénia.** Útvonal-bejárás és szimlink elleni védelem minden manifest-íráson és -törlésen (`manifest.py:38–144`), atomikus mentés, és a módosított fájlt eltávolításkor nem törli. Az ale-spec helpere ilyet nem ellenőriz; egy git-repóban ennek a kockázata kicsi, de egy `settings.json`-összefésülés vagy egy rossz `--path` ellen sem véd.

## 5. Miben jobb az ale-spec (röviden)?

- **Valódi ágens-architektúrát telepít, platform-natív formában:** subagentek Claude/Copilot/Cursor markdownként, Codex TOML-ként (`sandbox_mode = "read-only"`), Antigravity `agent.md`-ként, a modell és az effort a `models.json`-ból ágensenként beinjektálva (`install-helper.py:895 inject_markdown_model`, `948 inject_cursor_agent`, `1099 _build_codex_agent_toml`). A spec-kit csak parancsokat/skilleket ír, modellt telepítéskor nem választ.
- **Telepítés utáni, platform-specifikus ellenőrzések:** a Cursor-modellazonosítók összevetése a `cursor-agent --list-models` listájával (`1494–1534`), a Copilot statikusan betöltött utasításfájljainak ellenőrzése (`1443–1494`), az `agy` verziójának felismerése a menüben (`install.sh:225`). Ilyen gyakorlati, mért hibákra szabott ellenőrzés a spec-kitben nincs.
- **Két független nyelvi tengely** (prompt és projekt), a scriptek konzolüzenetei is a projekt nyelvén (`installation.md:110–136`, `lang-keys.json`); a spec-kit egynyelvű.
- **Hálózat nélküli telepítés:** nincs letöltés, nincs ellátási lánc a telepítés idején, ezért az 1275 soros letöltés-védelemre sincs szükség.
- **Pontosabb eredetkövetés:** `branch`, `commit`, `dirty`, `snapshot`, `commits_since`, és ciklusonként az `ale-spec.version` rögzíti, melyik keret-verzió írta az artefaktumokat (`alespec-version.py --stamp`). A spec-kit manifestje csak a CLI-verziót írja.
- **Titok- és beállítás-kezelés a telepítőben:** `.alespec-secrets/` gitignore-ral és Claude `permissions.deny`-jal, mellette a követett `.alespec-env/`, a projekt-tulajdonú `.alespec-hooks/sandbox.sh`, amelyet a telepítő soha nem ír felül (`install-helper.py:1677–1767`).
- **Egyetlen script-készlet Pythonban** a célprojektben; a spec-kit ma is bash + PowerShell + Python változatot tart karban (`pyproject.toml` `scripts/bash`, `scripts/powershell`, `scripts/python`).

---

## Javasolt sorrend

1. **1.1 + 1.2 + 1.3 + 2.1 egy körben** (hash-manifest az `alespec-install.json`-ban → módosítás-felismerés → elavult fájlok törlése → `--uninstall`): M, ez adja a legtöbbet.
2. **3.4 symlink-szövegek** és **3.8 tudásbázis-mondat**: S, azonnal.
3. **3.7 Codex-hívási alak mérése**, és ha kell, előtag-tábla: S.
4. **3.2 névütközés**: első lépésben ütközés-ellenőrzés a manifesttel (S), az előtagolás (M, törő) külön döntés.
5. **1.4 `--verify`**, **1.7 séma**, **1.8 `argument-hint`**, **3.6 zip-verzió**: S-enként, bármikor.
6. **1.5 + 3.5 platform-tábla és shell-összevonás**: M–L, akkor éri meg, ha új platform jön.
7. **Nem érdemes átvenni:** katalógus és külső adapterek bizalmi modellje (2.8), letöltés-biztonság (2.9), hitelesítés-szolgáltatók (2.10), MCP-szerver (2.11), artefaktum-leltár (2.12), tranzakciós napló és rollback zárral (1.6 teljes formája), teljes eseményrendszer (2.5 teljes formája), `generic` integráció (2.6).
