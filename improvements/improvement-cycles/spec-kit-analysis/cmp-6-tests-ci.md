# Tesztelés és CI — spec-kit és ale-spec összevetése

*Terület: a keret saját tesztjei, a CI, a kiadás menete, a gépi ellenőrzések. Mérve 2026-10-11-én: spec-kit `/home/adam/tmp/flowx/spec-kit` (munkafa), ale-spec `improve-list22` ág (`aef83e0` + piszkos munkafa: `tests/lib/t2.py`, `tests/lib/t3.py` még nincs commitolva).*

## 0. A két oldal röviden, számokkal

| | spec-kit | ale-spec |
|---|---|---|
| tesztkód | ~160 ezer sor Python, **6391** `def test_` + 1004 `parametrize` (`tests/**`) | ~5,4 ezer sor: `tests/run-framework-test.py` + `tests/lib/*.py`, 63 bats-eset (`tests/bats/install.bats`), 63 Pester-eset (`tests/pester/install.Tests.ps1`) |
| futtató | `pytest` (`pyproject.toml` `[tool.pytest.ini_options]`, `--strict-markers`) | saját futtató, négy réteg (T0–T3), `--auto`/`--type`, `summary.json` (`improve-list22.md` `L22-D1`–`D4`) |
| hol fut | GitHub Actions minden PR-en és `main`-pushon: `test.yml` (ubuntu/windows/macos × Python 3.13/3.14), `lint.yml`, `security.yml`, `codeql.yml`, `extension-version-guard.yml` | csak helyben (`L22-D2`: „Távoli pipeline nincs”); `.github/` nincs a repóban |
| prompt-viselkedés tesztje | nincs automatikus; kézi próba a PR-hoz (`CONTRIBUTING.md` „Manual testing”, `tests/hooks/TESTING.md`) | T2 (valódi CLI betöltés + subagent-indítás) és T3 (fixture + a keret kapui) — **félkész**: a `P5`/`P6` csomag még nincs kész |
| kiadás | három workflow: `release-trigger.yml` → `release.yml` → `publish-pypi.yml`, leírva: `.github/workflows/RELEASE-PROCESS.md` | kézi, ágensre bízott menet: `improvements/meta-improve-prompts.md:459`, `improvements/framework-development.md` 4. szakasz |

Fontos különbség a terepben: a spec-kit egy nagy Python CLI (`src/specify_cli`), a promptjai viszonylag rövidek; az ale-spec terméke túlnyomórészt prompt, mellette ~28 ezer sor kapu-script (`prompts/scripts/*.py`), amely a felhasználó projektjében fut. A spec-kit tesztjeinek nagy része CLI-logikát tesztel, aminek az ale-spec-ben nincs párja — ezeket nem számolom hiánynak. Amit igen: a kapu-scriptek, a telepítők és a prompt-szövegek gépi őrei.

---

## 1. Mi van jobban megcsinálva a spec-kitben, és hogyan lehetne átvenni?

### 1.1 Szabályonkénti regressziós tesztek a prompt-sablonokra
- **spec-kit:** minden javított prompt-hibához egy pici, issue-számmal jelölt teszt tartozik, amely a sablon egy szakaszában megköveteli (vagy tiltja) a kulcsmondatot: `tests/test_tasks_template_constraints.py` (#4383: a `From Data Model` szakaszban „quote the constraint verbatim”), `tests/test_clarify_stage_gate.py` (#1717: a régi, túl tág halasztó mondat tiltva, az új kötelező, a `## Completion Report` alatt is), `tests/test_constitution_template_sync_report.py` (#4431), `tests/test_command_template_hooks.py` (a „skip hook checking silently” tiltása minden core sablonban), `tests/test_converge_template_scaffold.py`, `tests/test_specify_template_numbering.py` (a fő lépéslista 1..N, ismétlődés és hézag nélkül).
- **ale-spec:** a prompt-fákat három általános kapu őrzi — `prompts/scripts/lang-parity-check.py` (hu/en szerkezet), `prompts/scripts/product-text-check.py` (tiltott minták, `RETIRED`), `prompts/scripts/docs-tree-check.py` —, plusz a T0 hash-jegyzéke (`tests/golden/manifest.txt`). Egy korábbi kör által beírt szabály *megmaradását* semmi nem őrzi: a hash-jegyzék minden változásra jelez, de az `--accept`-et a kört végrehajtó ágens maga futtatja (`L22-D4`), a kör elfogadási próbái pedig egyszeriek (`improve-list22.md` `E17`: „`grep` a meta-promptra…”), nem maradnak meg tesztként.
- **Átvétel:** egy `T0/pins` eset és egy `tests/pins.json` (vagy `.py`) jegyzék: fájl (mindkét nyelvi fán), szakasz-horgony — a forrásban már ott a `<!-- ANCHOR: … -->` (`lang-parity-check.py` `ANCHOR_RE`) —, és egy nyelvfüggetlen kötelező elem: szabály-azonosító (`PH2`, `TR5`, `EX1` — a `RULE_ID_RE` már felismeri őket), script-hívás vagy kapcsoló. A nyelvfüggetlen horgony miatt egy bejegyzés mindkét fát őrzi. Szabály: ha egy kör egy prompt-hibát javít, a tartós elfogadási próbája ide kerül (a `-tasks.md` mintájába egy sor). Opcionálisan a spec-kit számozás-tesztjének általános változata: minden skill fő lépéslistája folytonos.
- **Súly:** közepes–nagy (az ale-spec szabályai sok körön át halmozódnak, a csendes visszaesés a fő kockázat). **Költség:** kicsi az infrastruktúra (≈ fél–egy nap), utána bejegyzésenként percek.

### 1.2 „Pozitív és negatív eset kötelező” — a szabály írásban és a review-ban
- **spec-kit:** `CONTRIBUTING.md` „Testing deterministic behavior”: minden determinisztikus (nem LLM-es) viselkedés-változáshoz pozitív és negatív teszt; hibajavításhoz olyan regressziós teszt, amely `main`-en bukik, a javítással átmegy; a „csak prompt” változáshoz nem kell kitalált teszt. Ugyanezt a review-skill is ellenőrzi: `.github/skills/code-review/SKILL.md` 1–2. pont; a címkék (`author-needs-tests`, `author-needs-proof`) a `CONTRIBUTING.md:127–128`-ban.
- **ale-spec:** a hibajavító út reprodukál a mai `main`-en (`improvements/framework-development.md` 5. szakasz, `asdev-report-bug`), de a reprodukcióból nem kell tartós tesztnek születnie; az `improvement-validator` ellenőrzőlistája a teszttervet nézi (`L22-D21`), nem azt, hogy a hibát egy `main`-en bukó eset bizonyítja.
- **Átvétel:** az `asdev-common.md` hibajavító sablonjának `6.1 Tesztelés` alszakaszába egy kötelező sor: „a hibát bizonyító eset (azonosító), amely a `main`-en bukik”; az `improvement-validator` ellenőrzi; a `can-merge` nem kell, hogy változzon. Script-hibánál ez egy egységteszt (3.3), prompt-hibánál egy `pins` bejegyzés (1.1) vagy egy T3-eset.
- **Súly:** közepes. **Költség:** kicsi (két prompt-fájl szövege).

### 1.3 Olcsó statikus őrök a telepítőkre és a shell-scriptekre
- **spec-kit:** `lint.yml` — `shellcheck --severity=error` minden követett `.sh`-ra; egy külön `grep` a bash 4+ kis-/nagybetű-váltó kifejtésekre (`${x,,}`, `${x^^}`), mert a macOS bash 3.2-n „bad substitution”; `git diff --check` (whitespace); `tests/test_ps1_encoding.py` — minden szállított `.ps1` csak ASCII (PowerShell 5.1, #2680); `pyproject.toml` `[tool.ruff.lint]` `extend-select` a `shell=True` / `os.system` tiltására.
- **ale-spec:** egyik sincs. A gépen `shellcheck` sincs (`improve-list22.md:67`). Hogy ez nem elméleti, azt a 3.1 és 3.2 mutatja: mindkét hibát a spec-kit egy-egy olcsó őre megfogná.
- **Átvétel:** három új T0-eset, tokenköltség nélkül: (a) `T0/static/bash3` — a spec-kit regexe (`lint.yml` „Reject bash 4+ case-modification expansions”) az `install.sh`-ra és a `prompts/ci/*.sh`-ra, plusz `declare -A`, `mapfile`, `readarray`; (b) `T0/static/ps1-encoding` — az `install.ps1` vagy ASCII, vagy UTF-8 BOM-mal kezdődik; (c) `T0/static/shellcheck` — `podman run` rögzített `koalaman/shellcheck` képpel (a `tests/Containerfile` mintájára, digesttel), `--severity=error`. A `shell=True` 10 előfordulása (`prompts/scripts/*.py`) egy listába vehető kivételként, és az új előfordulás bukjon.
- **Súly:** nagy (konkrét, ma élő hibákat fog). **Költség:** kicsi (≈ fél nap a háromra).

### 1.4 A script-kimenetek végrehajtott paritása
- **spec-kit:** a bash / PowerShell / Python ikerscripteket ténylegesen lefuttatja ugyanazon a repón, és a kimenetüket veti össze — JSON-ra egyezés, szövegre normalizált egyezés, a kilépő kód és a stderr is: `tests/parity_helpers.py` (`install_scripts`, `bash_cmd`, `ps_cmd`, `py_cmd`, `clean_env`), `tests/test_setup_tasks_python_parity.py`, `test_setup_plan_python_parity.py`, `test_check_prerequisites_python_parity.py`, `test_create_new_feature_python_parity.py` (57 eset), `test_resolve_template_python_parity.py`, `tests/extensions/git/test_git_extension_python_parity.py`.
- **ale-spec:** a scriptek csak Pythonban vannak, a paritás itt a nyelvpár (hu/en projekt) mentén értelmes. Van rá egy jó kezdemény: `tests/script_calls.py` rögzíti minden telepített script hibás-argumentumos és `--help` kimenetét (`tests/script-calls/baseline-hu-hu.txt`, `baseline-en-hu.txt`), de **nincs bekötve a futtatóba** — csak a `tests/lib/scope.py:363` említi hatókör-útvonalként —, és csak a hibaágat és a súgót hívja, valódi bemeneten futó kaput nem (kivétel a `cycle-status.py`). Az `install.sh` ↔ `install.ps1` fa-egyezés viszont megvan és erős (`tests/lib/t1p.py` `_equal_case`: hash-szintű egyezés kombinációnként).
- **Átvétel:** a `script_calls.py compare` legyen T0- vagy T1-eset mind a négy nyelvpárra; bővüljön a fixture kiinduló állapotain (`tests/states/*/hu.bundle`, `en.bundle`) futó kapu-hívásokkal (`analyze-gate-check.py`, `validate-gate-check.py`, `dod-check.py`): a hu és az en projekt-nyelvű futás kilépő kódja és a hibakódok halmaza (`PH2`, `C7` …) egyezzen, csak a szöveg térhet el. Ez pontosan a spec-kit „ugyanaz a viselkedés, két megvalósítás” elve, a nyelvi tengelyre alkalmazva.
- **Súly:** közepes. **Költség:** kicsi–közepes (a bekötés kicsi; a kapu-hívások állapotonként ≈ fél nap).

### 1.5 A kiadás gépi ellenőrzései
- **spec-kit:** `release-trigger.yml` — a megadott verzió szigorú semver-ellenőrzése (injekció ellen is), a meglévő címke tiltása, külön release-ág és PR, a `CHANGELOG.md` automatikus bővítése a commitokból; `publish-pypi.yml` — a címke és a `pyproject.toml` verziója egyezik, különben megáll; a buildet artefaktumként adja át a publikáló jobnak, amely OIDC-vel, védett `environment: pypi`-ből publikál. Ezeket is teszt őrzi: `tests/test_github_workflows.py` `test_publish_tag_validation_*`.
- **ale-spec:** a menet egy bekezdés a meta-promptban (`meta-improve-prompts.md:459`: annotált címke, `chore: improvement-status — vX.Y.Z`, `gh release create --verify-tag`), a verziószámot az ágens javasolja (MAJOR/MINOR/PATCH szabály), a kiadási jegyzetet az ágens írja. Nincs `CHANGELOG.md` a repóban; nincs kapu, amely a címkézett `main`-commitra zöld tesztfutást követelne.
- **Átvétel:** `improvement-gate.py can-release vX.Y.Z`: semver-alak; a címke még nem létezik; a `main` tiszta és szinkronban az `origin/main`-nel; a javasolt lépés (A/B/C) nem kisebb, mint a beolvasztott körök fejlécéből számolt; van zöld `full` (vagy `regression`) `summary.json` **a `main` csúcsára**. Mellé egy generált `CHANGELOG.md` (az `improvement-status.py` már tudja, melyik kör melyik címkébe került — a release-oszlop), így a jegyzet váza nem az ágens emlékezetéből jön.
- **Súly:** közepes. **Költség:** kicsi–közepes (≈ egy nap).

---

## 2. Milyen funkció van a spec-kitben, ami az ale-spec-ben nincs?

### 2.1 Távoli CI, operációs rendszer- és Python-mátrixszal
- **spec-kit:** `.github/workflows/test.yml` — `ruff` + `pytest` minden PR-en és `main`-pushon, `ubuntu-latest`, `windows-latest`, `macos-latest` × Python 3.13 és 3.14; a Windows-on a bash-tesztek csak Git-for-Windows bash-sel futnak (`tests/conftest.py` `_has_working_bash`).
- **ale-spec:** nincs `.github/`; a döntés tudatos (`L22-D2`, `improve-list22.md` 1. „Nincs benne: GitHub Actions”). A következmény: az `install.sh` sosem fut macOS-en, az `install.ps1` sosem fut Windowson, sem Windows PowerShell 5.1-gyel (a T1′ `pwsh` 7.4, Linux-konténerben: `tests/Containerfile:5`). A 3.1 és a 3.2 hibája pont ezért nem derülhet ki.
- **Átvétel:** egy szűk GitHub Actions workflow csak a determinisztikus rétegekre (T0 + T1 + T1′), titok és LLM nélkül: `ubuntu-latest` (bats), `macos-latest` (bats, a gyári `/bin/bash` 3.2-vel is), `windows-latest` (Pester `shell: powershell` = 5.1 **és** `shell: pwsh`). A T2/T3 marad helyi. Ez a `L22-D2` újranyitása — a Felhasználó döntése.
- **Súly:** nagy. **Költség:** közepes (≈ 1–2 nap; a T1 esetei Windowson útvonal-igazítást kérhetnek).

### 2.2 Ellátási lánc és biztonsági szkennelés
- **spec-kit:** `codeql.yml` (Python és Actions), `security.yml` (`pip-audit` egy commitolt, hash-elt követelmény-pillanatképen, `check_security_requirements.py` őrzi a frissességét; hetente élő feloldással, 4 Python × 2 OS), `.github/dependabot.yml`, minden `uses:` teljes SHA-ra rögzítve, és ezt teszt őrzi (`tests/test_github_workflows.py` `test_github_actions_are_pinned_to_full_commit_shas`).
- **ale-spec:** a scriptek csak a standard könyvtárat használják (`import yaml` sehol a `prompts/scripts/`-ben), így a `pip-audit`-nak nincs tárgya — ez előny. De a ~28 ezer sor kapu-script, amely az ügyfél repójában fut, semmilyen statikus biztonsági elemzést nem kap (10 `shell=True`), a teszt-kép pedig címkére rögzített, nem digestre (`tests/Containerfile:5`: `lts-7.4-ubuntu-22.04`).
- **Átvétel:** a keret saját terméke már tud SARIF-küszöbös `semgrep`-et futtatni (`prompts/scripts/static-checks.py` docstring) — ugyanez a keretre magára egy T0-esetként (`podman` + rögzített `semgrep` kép, `--config p/python`, küszöb `high`); a `Containerfile` `FROM`-ja digestre.
- **Súly:** közepes. **Költség:** kicsi.

### 2.3 Deklarált és tesztelt Python-verzió
- **spec-kit:** `pyproject.toml:6` `requires-python = ">=3.11"`; a tesztek 3.13/3.14-en, az ütemezett audit 3.11–3.14-en fut (megjegyzés: a 3.11/3.12 a tesztmátrixból hiányzik — ez a spec-kit saját hézaga).
- **ale-spec:** a telepített scriptek a felhasználó gépén és CI-futtatóján futnak, de a minimális Python-verzió sehol nincs kimondva (`grep` a `README.md`-re, a `docs/en/*.md`-re és az `install.sh`-ra: üres), és semmi nem méri.
- **Átvétel:** a minimum kimondása a telepítési doksiban és az `install.sh`/`install.ps1` Python-ellenőrzésében (`T1-062` már teszteli a „Python nélkül” ágat); egy T1-eset, amely a telepített scripteket a minimum-verzión `--help`-pel lefuttatja (`podman run python:3.X-slim`), vagy egy statikus `vermin`-próba.
- **Súly:** közepes. **Költség:** kicsi.

### 2.4 LLM-alapú issue- és PR-értékelő workflow-k a repón
- **spec-kit:** `gh-aw`-val fordított ágens-workflow-k: `pr-assess` (a PR leírása ↔ diff), `bug-assess`, `bug-fix`, `bug-test` (a releváns tesztek izolált futtatása egy javításon), `feature-assess` (telepíti a Spec Kitet, és lefuttatja a saját ötlet-értékelő folyamatát az issue-n), `add-community-*` (beküldés-ellenőrzés). A forrás `.md`, a fordított `.lock.yml` — és a kettő egyezését, a jogosultság-őröket és a kimeneti korlátokat ~60 statikus teszt őrzi (`tests/test_github_workflows.py`, `tests/test_bug_fix_workflow.py`).
- **ale-spec:** a megfelelő lépések helyi skillek: `asdev-create-spec-from-issue`, `asdev-report-bug` (`improvements/README.md`), a projektekből érkező hibajelentés `/as-report-alespec-issue`-val. Egy fejlesztős repón ez elég.
- **Átvehető ötlet:** a `feature-assess` / `bug-test` mintája — „telepítsd a keretet, és futtasd le rajta a bejelentett helyzetet” — a T3 infrastruktúrájával (`tests/lib/t3core.py` `materialise`, `tests/tools/gh` csonk) helyben is megoldható: az `asdev-create-spec-from-issue` a reprodukciót T3-esetként írja meg, ami egyben a 1.2 regressziós esete lesz.
- **Súly:** kicsi. **Költség:** nagy, ha CI-ben; kicsi–közepes, ha csak a T3-eset sablonja.

### 2.5 Közösségi és repó-higiénia
- **spec-kit:** `stale.yml`, `CODEOWNERS`, `.github/ISSUE_TEMPLATE/*.yml` (hibajelentés, beküldések), `PULL_REQUEST_TEMPLATE.md` (tesztelési pipák + AI-használat nyilatkozat), `catalog-assign.yml`.
- **ale-spec:** nincs; külső hozzájárulók nélkül nem is kell. Ha a keret kinyílik, a PR-sablon tesztelési része (melyik `run-framework-test.py` futás, azonosítóval) az első értelmes lépés.
- **Súly:** kicsi. **Költség:** kicsi.

### 2.6 Dokumentáció-publikálás és markdown-lint
- **spec-kit:** `docs.yml` (DocFX → GitHub Pages), `lint.yml` markdownlint, és egy őr, hogy a lint-globok mindegyike talál-e fájlt (#4526) — ezt is teszt őrzi (`test_every_markdownlint_glob_matches_a_file`).
- **ale-spec:** a doksi a repóban él, a linkek a kiadás címkéjére mutatnak (`framework-development.md` 4.); formai lint nincs, viszont a `docs-tree-check.py` olyat is mér, amit a spec-kit nem (5.6).
- **Súly:** kicsi. **Költség:** kicsi (markdownlint egy konténerben), de a haszna csekély.

### 2.7 Önteszt-preset és önteszt-bővítmény
- **spec-kit:** `presets/self-test/` — egy preset, amely minden core sablont és a `speckit.specify` parancsot felülírja, a feloldási és „wrap” mechanika tesztjeihez (`tests/test_presets.py`, `tests/specify_cli/presets/*`); `extensions/selftest/` — egy LLM-parancs, amely egy katalógus-bővítmény felfedezését, telepítését és regisztrációját járja végig.
- **ale-spec:** preset- és bővítményrendszer nincs, így nincs mit öntesztelni; a legközelebbi rokon a `ci-run-skill.sh --selftest` (`L22-D18`, `tests/lib/t1.py` `_selftest_case`).
- **Súly:** — (nem alkalmazható).

---

## 3. Mi van az ale-spec-ben rosszul megcsinálva a spec-kithez képest?

### 3.1 Az `install.sh` bash 4-et igényel, a dokumentáció macOS-t ígér
- **Tény:** `install.sh:299`, `:551`, `:630`, `:830` — `case "${confirm,,}"`, `"${answer,,}"`, `"${codex_rm,,}"`. A macOS gyári bash-e 3.2, ott ez „bad substitution”, és a `set -euo pipefail` (`install.sh:2`) miatt a telepítő megáll — pont az interaktív megerősítéseknél (ütközés, Codex↔Antigravity, legacy-sor). A `docs/en/installation.md:16` és a `docs/en/platform-integration.md:17` „Linux/macOS: `./install.sh`”-t ír.
- **spec-kit:** pontosan erre van őre (`lint.yml` „Reject bash 4+ case-modification expansions”; a szöveg is a macOS bash 3.2-t nevezi meg).
- **Javítás:** `tr '[:upper:]' '[:lower:]'` (vagy `case` minta mindkét betűre), plusz az 1.3 (a) őre. A T1 esetei a Linux bash 5-ön ezt nem foghatják meg.
- **Súly:** nagy (élő hiba egy támogatottnak mondott platformon). **Költség:** kicsi (≈ egy óra).

### 3.2 Az `install.ps1` UTF-8 BOM nélkül, nem-ASCII tartalommal — Windows PowerShell 5.1 alatt valószínűleg hibás
- **Tény:** az `install.ps1` 7557 nem-ASCII bájtot tartalmaz, BOM nélkül (mérve: Python, `bytes > 127`, az első 3 bájt nem `EF BB BF`). 24 sorában van `—` vagy `–`, több idézőjeles stringben is (pl. `install.ps1:219`, `:299`, `:340`). A Windows PowerShell 5.1 a BOM nélküli fájlt a rendszer ANSI-kódlapján olvassa; a `—` UTF-8 alakjának (`E2 80 94`) utolsó bájtja cp1252-ben `”`, amelyet a PowerShell idézőjelnek tekint — így a string idő előtt lezárul, és nagy valószínűséggel szintaktikai hiba lesz. A magyar ékezetek ettől függetlenül is zagyván jelennének meg. Az `install.ps1:2` fejléce „Windows PowerShell”-t ír, a doksi `.\install.ps1`-et (`docs/en/installation.md:19–21`), minimális verziót nem mond.
- **Ellenőrzés hiánya:** a T1′ `pwsh` 7.4-en fut Linuxon (`tests/Containerfile:5`), amely alapból UTF-8 — erre a hibaosztályra vak. **Valódi Windowson nem mértem**, ezért „valószínű” és nem „biztos”.
- **spec-kit:** ugyanezt a hibát már elszenvedte (#2680), és teszt őrzi: `tests/test_ps1_encoding.py` (minden szállított `.ps1` csak ASCII).
- **Javítás:** a legolcsóbb a UTF-8 BOM (a 5.1 és a 7.x is helyesen olvassa) — vagy kimondani, hogy `pwsh` 7+ kell, és a script elején `#Requires -Version 7`. Mellé az 1.3 (b) őre, és ha lesz CI, a 2.1 Windows-futása `shell: powershell`-lel.
- **Súly:** nagy. **Költség:** kicsi.

### 3.3 A ~28 ezer sor kapu-scriptnek nincs egységtesztje
- **Tény:** a `prompts/scripts/*.py` összesen 27 916 sor (a legnagyobb: `analyze-gate-check.py` 4500, `install-helper.py` 1964, `run-tests.py` 1789, `validate-gate-check.py` 1440); `def test_`, `unittest` vagy `pytest` alapú teszt egyikhez sincs (a `grep` találatai a termék szövegében említik ezeket a szavakat, nem tesztek). A `list22` ezt kifejezetten kívül hagyta (`improve-list22.md` 1. „Nincs benne: a `prompts/scripts/` kapu-scriptjeinek egységtesztje”). A kapukat így csak a T3 méri, közvetve: drágán, LLM-futáson át, és csak azt az ágat, amelyet a modell épp bejár. Az `improvements/scripts/improvement-gate.py` és `improvement-status.py` sem tesztelt — pedig a `can-merge` a teljes tesztelési folyamat záróköve.
- **spec-kit:** minden determinisztikus script pozitív és negatív esettel tesztelt, a CI-be bekötött segéd-scriptek is (`tests/contract/test_extension_version_guard_script.py`: valódi, eldobható git-repót épít, és a scriptet a workflow módján hívja; `tests/test_community_preset_validation.py` 38 eset).
- **Javítás:** `tests/unit/test_<script>.py`, standard `unittest`-tel (a `pytest`-et a `list22` 3.1 elvetette — maradhat így), apró, kézzel írt bemeneti dokumentumokkal vagy a `tests/states/*` pillanatképeiből. Az ale-spec-nek itt egyedi előnye van: a kapuk szabályai azonosítóval bírnak (`PH2`, `C7`, `DA1`, `TMP1`–`TMP5` …), ezért a T0 teljesség-ellenőrzése (`L22-D5`) kiterjeszthető úgy, hogy **minden, a script docstringjében felsorolt szabály-azonosítónak legyen pozitív és negatív egységesete** — ugyanaz a „felmentő lista nincs” elv, mint a telepítő kapcsolóinál. Sorrend: a `can-merge`/`can-implement` kapu, a `doc_parsers.py` (a közös parser, `meta-improve-prompts.md:176`), majd a legtöbb incidenst hozó kapuk. Az egységtesztek a `--auto` „mindig” sorába kerülnek (másodpercek).
- **Súly:** nagy. **Költség:** nagy összesen; az első lépcső (két `improvements/` kapu + `doc_parsers.py` + a teljesség-szabály) közepes, ≈ 2–3 nap.

### 3.4 A zöld futás bizonyítéka helyi, és a kört végrehajtó ágens állítja elő
- **Tény:** a `can-merge` egy gitignore-olt `tests/results/*/summary.json`-ból olvassa ki, hogy volt-e zöld futás (`L22-D21`, `Q18`, `Q24`: „a `can-merge` azon a gépen és klónban fut, ahol a végrehajtás”). A futást, a referencia-jegyzék `--accept`-jét és a `summary.json`-t ugyanaz az ágens hozza létre, amelyet ellenőrizni kellene; a bizonyíték a commitban nem jelenik meg, csak a Napló egy sora.
- **spec-kit:** a státusz a GitHubtól jön, a hozzájáruló nem írhatja át; a kötelező ellenőrzéseket a repó ágvédelme követeli meg (az `extension-version-guard.yml` megjegyzése mutatja, hogy ezek „required status check”-ként élnek).
- **Javítás olcsón, CI nélkül:** a `can-merge` maga futtassa újra a determinisztikus rétegeket (T0 + T1 + T1′ + a 3.3 egységtesztjei — percek), és csak a drága T2/T3-ra fogadja el a `summary.json`-t; a `summary.json` SHA-256-ja kerüljön a záró commit Napló-sorába. Teljes megoldás: a 2.1 CI-je.
- **Súly:** közepes–nagy. **Költség:** kicsi (az újrafuttatás) — közepes (CI).

### 3.5 A `main` a beolvasztás után nincs újratesztelve, és a kiadás sem követel futást
- **Tény:** a `can-merge` a kör ágának egy commitjára kér zöld futást (`Q24`); ha közben a `main` előrement, a beolvasztott eredményt senki nem teszteli. A kiadás (`meta-improve-prompts.md:459`) a `main` csúcsát címkézi, tesztfeltétel nélkül.
- **spec-kit:** a `test.yml`, a `lint.yml` és a `codeql.yml` a `main`-re pusholt commitokon is fut.
- **Javítás:** az 1.5 `can-release` kapuja (zöld futás a `main` csúcsán); és a `asdev-merge-and-release` futtasson `--auto --base <a merge előtti main>`-t a merge commiton, ha a `main` a kör elágazása óta mozgott.
- **Súly:** közepes. **Költség:** kicsi.

### 3.6 A T0 a frontmattert nem YAML-ként olvassa
- **Tény:** `tests/lib/t0.py:114–137` (`_frontmatter`, `_tools_list`) soronkénti regexszel bontja a frontmattert; egy érvénytelen YAML (rossz idézés, tabulátor, többsoros érték) átmegy a T0-n, és csak a drága T2-ben derülhetne ki — ha a platform egyáltalán hibát jelez, nem csendben dobja el a skillt. A telepítő idéz (`install-helper.py:551` `_yaml_quoted`), de ezt semmi nem ellenőrzi vissza.
- **spec-kit:** `tests/integrations/test_skill_frontmatter_quoting.py` (#3391) a generált `SKILL.md` frontmatterét `yaml.safe_load`-dal tölti be, újsorral és vezérlőkarakterrel is próbálva; az integrációs tesztek (`tests/integrations/test_integration_claude.py`) szintén parse-olnak.
- **Javítás:** a T0 használja a `PyYAML`-t, ha elérhető (a fejlesztői gépen megvan, 6.0.2) — a tesztkészlet nem települ, így a „nincs külső függőség” elv a terméket nem érinti —, különben egy szigorú mini-ellenőrző (egy kulcs egy sor, a kettőspontot tartalmazó érték idézett). Egy negatív eset: egy leírás `: `-tal és újsorral.
- **Súly:** kicsi–közepes. **Költség:** kicsi.

---

## 4. Miben sokkal jobb a spec-kit?

1. **Érettség és lefedettség a determinisztikus kódon.** 6391 tesztfüggvény, alrendszerenként egység-, integrációs és szerződés-tesztek (`tests/contract/*`: a wheel minden bundled presetet, workflow-t és script-változatot tartalmaz — `test_wheel_bundled_presets.py`, `test_wheel_core_pack_scripts.py`; katalógus- és manifest-séma; verzió-szinkron). Az ale-spec determinisztikus kódjának (kapu-scriptek, fejlesztői kapuk) nincs egységtesztje (3.3). **Súly: nagy.**
2. **Valódi platform-mátrix minden PR-en.** Három operációs rendszer, két Python-verzió, Git-for-Windows bash-detektálással (`tests/conftest.py`). Az ale-spec Windows- és macOS-ígérete teszteletlen, és a 3.1–3.2 mutatja, hogy ez már most hibát takar. **Súly: nagy.**
3. **A kód és a CI saját konfigurációja is tesztelt.** A workflow-k statikus tesztjei (`tests/test_github_workflows.py`, `tests/test_security_workflow.py`), a CI-scriptek valódi git-repón (`tests/contract/test_extension_version_guard_script.py`), a lint-globok le nem fedett mintája (#4526). Az ale-spec-ben a fejlesztési folyamat scriptjei (`improvement-gate.py`, `improvement-status.py`) teszt nélküliek. **Súly: közepes.**
4. **A kiadás gépesítése és az ellátási lánc fegyelme.** Verzió-validálás, címke ↔ csomagverzió, OIDC-s publikálás védett környezetből, SHA-rögzített action-ök teszttel, Dependabot, CodeQL, `pip-audit` (1.5, 2.2). Az ale-spec kiadása egy ágensre bízott, kézi menet. **Súly: közepes.**
5. **Írott, review-ban számon kért tesztelési szabály.** `CONTRIBUTING.md` „Testing deterministic behavior” + `.github/skills/code-review/SKILL.md`: minden viselkedésváltozáshoz pozitív és negatív eset, minden hibajavításhoz bukó-majd-átmenő regresszió (1.2). **Súly: közepes.**

---

## 5. Miben jobb az ale-spec? (röviden)

- **A prompt-viselkedés tervezett, automatikus tesztje.** A spec-kit a promptok viselkedését nem teszteli gépileg — kifejezetten kimondja, hogy a csak-prompt változáshoz nem kell teszt, a slash-parancsokat kézzel kell kipróbálni, és az eredményt a PR-ba másolni (`CONTRIBUTING.md` „Manual testing”; a hook-próba is kézi: `tests/hooks/TESTING.md`). Az ale-spec T2-je minden platform valódi CLI-jével betölti a skilleket, és kilét-bizonyító jellel indítja a subagenteket (`tests/lib/t2.py`, `L22-D1`), a T3 pedig a fixture-ön futtatja a skilleket, és a keret saját determinisztikus kapuival értékel (`tests/lib/t3core.py` `run_checks`, `tests/lib/t3cases.py`). *Megkötés: a T2/T3 még nincs commitolva (a `P5`/`P6` folyamatban).*
- **A teljes telepített fa hash-referenciája, 144 kombinációra**, eltérésnél a `<base>` ref telepítéséhez mért tartalmi diffel (`tests/golden/manifest.txt`, `tests/lib/t0.py` `golden_diff`). A spec-kit csak a fájlnevek listáját veti össze (`tests/integrations/test_integration_base_markdown.py` `test_complete_file_inventory_sh/ps`), a tartalmat nem.
- **Gépi hatókör-számítás.** A futtató a diffből és a kör tervéből számolja, mi fusson (`tests/lib/scope.py`, `--auto`, `--dry-run`, a `framework-test` blokk). A spec-kitben ez egy prompt, amelyet a hozzájáruló a saját ágensének ad (`CONTRIBUTING.md` „Determining which tests to run”).
- **Halmaz-szintű teljesség-ellenőrzés felmentő lista nélkül.** Minden skillnek, subagentnek, platformnak, CI-ágensnek, telepítő-kapcsolónak és hibaüzenetnek kell esetének lennie (`L22-D5`, a `# @case` annotációk: `tests/bats/install.bats:1–4`). A spec-kit hasonlót csak részterületeken tesz (`tests/integrations/test_registry.py`, `tests/test_agent_config_consistency.py`).
- **A `skip` sosem csendes.** Felmentés nélküli `skip` piros (`L22-D4`). A spec-kit Windows-on a bash-teszteket csendben átugorja (`requires_bash`, `tests/conftest.py`; a `test.yml` megjegyzése szerint), és a CI zöld marad.
- **Kétnyelvű paritás és dokumentáció-kapu.** `lang-parity-check.py` (a hu/en prompt-fák szerkezete, a nyelvfüggetlen tokenek halmaza, a „kemény padló” jelölések), `docs-tree-check.py` (`DG1`–`DG10`: linkek, horgonyok, a doksi-példák kapcsolóinak létezése a scriptekben). A spec-kitnek három nyelvű README-je van (`README.md`, `README.ja.md`, `README.zh-CN.md`), de paritás-ellenőrzés nincs, és linkellenőrzés sincs (csak markdownlint).
- **Időkorlát és párhuzamosítás tervezési követelményként** (`L22-D14`: legfeljebb 1 óra, becslés indulás előtt), és **kapuval összekötött fejlesztési folyamat** (`improvement-gate.py can-implement/can-merge`) — ami a spec-kitben a GitHub ágvédelmén múlik, és a repóból nem is látszik.
- **Nincs futásidejű függőség** — a `pip-audit`-tal és a Dependabottal védett felület az ale-spec-ben eleve nem létezik.

---

## Javasolt sorrend (haszon / költség)

1. **3.1 + 3.2 javítása és az 1.3 három statikus őre** — kicsi költség, két élő hiba és a hibaosztályuk.
2. **1.1 regressziós horgonyok** és **1.2 a hibajavítás-szabály** — kicsi, a körök tartós hozadékát védi.
3. **3.4 + 3.5**: a `can-merge` újrafuttatja a determinisztikus rétegeket; `can-release` kapu (1.5).
4. **3.3 első lépcső**: a fejlesztői kapuk és a `doc_parsers.py` egységtesztjei, a szabály-azonosító teljesség-szabállyal.
5. **1.4**: a `script_calls.py` bekötése és bővítése a kapu-hívásokkal.
6. **2.1**: szűk CI (T0/T1/T1′) macOS-re és Windowsra — a `L22-D2` újranyitásával, a Felhasználó döntésével.
7. **2.2, 2.3, 3.6** — kicsi, alacsonyabb prioritású.
