# `list27` — A Sonar kiköltözik a magból: a keret első plugin-fajtája (`command`) és az általános kódelemző-pont

> **Állapot:** `Master merge kész` (2026-11-25) — a Sonar a keret első pluginja (`command`), a mag Sonar-mentes; a kör tesztje zöld (`e2e`, 837 pass)
> **Branch:** `improve-list27`
>
> **A cél** (a Felhasználó, 2026-11-20 – 2026-11-23, `improvements/brainstorm/16-plugin-egyszerusites.md`,
> lezárva): *„A plugin kérdést szeretném átrágni … Sonar is hard-coded in validate today and moves into a
> command plugin”*; *„én igazából a tmp alatt lévő plugin rendszert szeretném megvalósítani, csak
> egyszerűbben”*; *„a sonar is legyen cserélhető bármi más statikus kódelemző eszközzel. A pluginnek nálam ez
> a lényege.”*; *„kell kódelemző, de kimondva lehet none … kódelemzés mode és lehessen pluginből bármilyen
> eszköz kb vagy none is”*; *„(a), egy mező, a mód a pluginé”*; *„maradjon a négy fajta, a tudásgráf legyen
> tool. Viszont most az első fejlesztési körben csak a Sonarra szeretnék lőni, ezt kellene megoldani, hogy ne
> legyen bedrótozva”*; *„(a), a saját plugin betölthető, plugin add nélkül”*.
> Kiinduló állapot: `main` `104a0e4`.

## 1. A kör hatóköre

**Benne van:**

1. **A plugin-váz** — a plugin egy mappa (`plugins/<fajta>/<név>/`), benne `plugin.json`, hook-scriptek
   (`hooks/`), nyelvi szövegek (`lang/<nyelv>/`); a futás egységes eredménye a `result.json`. A négy fajta
   (`command`, `agent`, `skill`, `tool`) a sémában létezik; **ebben a körben csak a `command` működik**, a
   többit a betöltő érthető üzenettel utasítja el.
2. **A betöltő** két helyről olvas: a keret beépített pluginjai (a telepítő hozza) és a projekt saját
   pluginjai (`.alespec-plugins/command/<név>/`, kézzel bemásolva, commitolva). Névütközés = hiba.
3. **A Sonar a keret beépített `command` pluginja** — a `sonar_common.py` és a `sonar-gate.py` logikája a
   plugin hookjai mögé kerül, **viselkedés-változás nélkül** (local/remote, ciklus/CI, alap-scan, QG1,
   `stop-local`, a ciklus-kulcsok törlése).
4. **A bekötés** a meglévő statikus táblában: a `Bukás` cella `plugin: <név>`; a `static-checks.py` a plugin
   hookjait hívja; a beépített ítéletek (kilépő kód, `sarif:`) is ugyanazt az eredmény-alakot adják.
5. **A mag Sonar-mentesen** — a `conventions.md` új, kötelező `## Kódelemzés` szakasza egy mezővel:
   `Kódelemző: <a statikus tábla sorának neve> | none — <ki, mikor, miért>`; a `## Sonar minőségellenőrzés`
   szakasz a plugin sablonjából jön, csak ha a Sonar be van kötve; a DoD, a validálási promptok, az ágensek és
   a `00` „a kódelemzőről” beszélnek; a javító ágenst a tétel `fixer` mezője választja.
6. **Átvezetés** — a `00` `frissítés` ága (6-os formátum); a régi `sonar-gate` cella a `static-checks.py`
   közvetlen hívásában figyelmeztetéssel elfogadott; a fázisok és a CI a formátum-kapun a `frissítés`-ig
   megállnak (`Q3`).
7. **CI** — a központi CI belépője a plugin ellenőrző hookján át végzi a mai Sonar-előellenőrzést.
8. **Tesztek** (T0) és **dokumentáció** mindkét nyelven, új oldal a pluginokról.

**Nincs benne** (a brainstorm döntései szerint):

- az `agent` fajta (a kódreview a magban marad), a `skill` és a `tool` fajta (a vállalati tudásgráf `tool`
  lesz, `transport: git | mcp` — következő kör);
- a `plugin add <git-URL>@<verzió>` (következő kör, a tudásgráffal);
- a tmp-vázlat `## Validálási lánc` 7-oszlopos táblája, `stage`/`order`/`after`/`light_round`, plugin-pontok
  más fázisokban, `plugins.json` nyilvántartás, `enable`/`disable`/`remove`;
- a Sonar-szövegkulcsok kiköltöztetése a `status-keys.json`-ból (`L27-D9`).

## 2. A mért állapot (2026-11-23, `main` `104a0e4`)

A brainstorm (16) tényei újramérve. A `tmp/plugin-example/` vázlat **gitignore-olt** (`.gitignore:13`
`/tmp/`) — a kör nem hivatkozhat rá forrásként; a vázból, ami kell, ebben a listában áll (`L27-D2`–`D5`).

### 2.1 A Sonar szórása

- `grep -rlic sonar` a `main` `104a0e4`-en, a teszt-eredmények, a körök, a brainstorm és a `tmp/` nélkül: **131 fájl, 1416 sor**
  (ugyanannyi, mint 2026-11-20-án). A `docs/`, a nyitólapok, az `ale-spec-directory-structure.md`, az
  `examples/` és a meta-prompt „plugin” szót egyszer sem tartalmaz (a fogalom-oldal nincs); a `prompts/`-ban
  csak a teszt-terv „egyedi komponens (plugin/SPI)” példája (`prompts/skills-{hu,en}/03b-write-test-plan.md:258,409`, `prompts/lang/hu/quality-check-plan.md:110`, `lang/en/…:115`).
- A `hu` és az `en` fa soronként azonos darabszámú Sonar-említést hordoz (fájlonként mérve).

### 2.2 A scriptek

- **`static-checks.py`** (442 sor): a táblát saját kóddal olvassa (`parse_checks` 157–192, a szakasz a
  `sec("cv_static_checks")` fejléc, `SEP_RE` 98); a Sonar-sort a `"sonar-gate" in failure.lower()` jelöli
  (189). A `sonar_common`-ból 16 nevet importál (93–96; a 91–92. sor a `lang_keys`/`secrets_env`). Sonar-ágak: `implement` fázisú sonar-sor → `exit 2`
  (254–259); az effektív mód és a hiányzó szakasz (279–287); a CI `remote` hiányzó változói és a beírt cím
  (288–301, `stc_hardcoded_target`); `none` → a sor kimarad (302–308); `local` → konténer indítás, bukás
  `exit 4` (309–315); helyi `remote` elérhetetlen → `exit 4` (316–325); a helyőrzők kitöltése (330–347,
  `run_target`, `scan_command`); alap-scan (349–370). A `sarif:` ítélet 378–409; kilépő kód ítélet 415–417.
  Tétel-sorok: `failure-counter --failed-item: "static: <név>"` (427), SARIF-nál `"static: <név>: <szabály>
  <fájl:sor> (<súlyosság>)"` (393, 429). A kör mappájába: `static-<slug>.log` soronként és
  `static-checks.json` (422–423). Kilépő kódok: 0/1/2/4 (75–80).
- **`sonar_common.py`** (803 sor): CLI-alparancsok `mode`, `reachable`, `check`, `effective-mode`,
  `ensure-local`, `stop-local`, `init-local`, `delete-key` (706–799); importálja a `static-checks.py:93`, a
  `sonar-gate.py:53,105`, a `roadmap-close.py:32` (a lezárt ciklus kulcsának törlése, 27–36, 62), a
  `cycle-renumber.py:397` (régi kulcsok törlése, 369–401, 418–419), a `tests/lib/t0scripts.py:2722,3849–3850,6822`;
  a CI-belépő CLI-ként hívja.
- **`sonar-gate.py`** (303 sor): kilépő kódok 0 (PASS vagy `VERDICT: SKIPPED`, 184–190), 1 (blokkoló
  finding, 287–297), 3 (`VERDICT: FAIL-THRESHOLD (QG1)`, 298–299), 2 (használati/API hiba); csak a
  `--out` riportot írja (`sonar-report.md`, 117–138); `failed-item` sort **nem** ír — a `Sonar QG: …`
  tétel-név csak a promptban él (`prompts/shared-hu/validate-steps.md:70`).
- **Más scriptek Sonar-része:** `doc_parsers.py` — `SKILL_REQUIRED_FIELDS` (1443–1458), `SONAR_MODES`/`SONAR_CI_VALUES`/`SONAR_LEGACY_MODES`
  (1658–1661), `BOUND_FIELDS` `sonar-mode`/`sonar-ci-mode` (1697–1699), `UNDECIDED_FIELDS` a `Sonar mode in
  CI`-re (1430), a G7 szabály (Sonar-parancs a teszt-futtatási táblában, 1241–1273, 1309),
  `CONVENTIONS_FORMAT = 5` (1496); `secrets_env.py` — a régi Sonar-alak üzenetei (62–105), a
  `SONAR_PROJECT_KEY` kivétel (51); `contract-guard.py` — a `NOSONAR` minta és a Sonar-konfig fájlnevei (85,
  94–96); `conventions-check.py:32` (a kötött mezők listája); `product-text-check.py:105–110` (nem települ);
  `run-tests.py`, `secrets-check.py`, `alespec-issue.py`, `install-helper.py` — csak megjegyzés vagy lista.
- **A javító-útválasztás és a számláló:** a `failure-counter.py` a tételeket átlátszatlan szövegként, szó
  szerinti egyezéssel számolja (153–207); a `round-log.py` és a `validate-gate-check.py` csak a review-
  azonosítókat ismeri (`(MF|SG|NH)-\d+`, `round_report.py:30–31`). Az útválasztás a promptban él:
  `prompts/shared-hu/validate-loop.md:153` (csak review-tétel → `as-review-fixer`, egyébként
  `as-implement-fixer`) és 193–196 (a táblázat); a munkalista sablonjában már van tételenkénti `javító:`
  mező (`prompts/lang/hu/07-validate.md:174,179`).

### 2.3 A telepítő

- Az `install.sh`/`install.ps1` csak az `install-helper.py`-t hívja (`install.sh:470` `--print-git-provider`, 741, 831). A
  `copy_helper_scripts` (`install-helper.py:255–277`) a `prompts/scripts/*.py` és `*.sh` fájlokat másolja,
  **nem rekurzívan** — egy almappa ma nem települne. Cél: `SCRIPTS_DIR_BY_PLATFORM` (418–425, pl.
  `.claude/scripts`). Minden fájl a `write_tracked`-on át (1728–1742) kerül az `alespec-install.json`-ba
  (sha256, `schema: 2`); a már nem szállított, nem módosított fájl frissítéskor törlődik (≈1912–1936).
- A `tests/script-calls/baseline-*.txt` (1985 sor) a telepített scriptek `--help`/hibás-argumentum kimenetét
  rögzíti, nem rekurzív globbal (`tests/script_calls.py:62–63`); 59 Sonar-sor fájlonként.
- A `tests/golden/manifest.txt` 72 sora a három Sonar-érintett scripté (3 × 24 izolált kombináció).

### 2.4 A promptok

- **`prompts/shared-hu/validate-steps.md`** (26 Sonar-sor): a fejléc-megjegyzés (2), az 1. lépés (9), a
  `sonar-report.*` a kör mappájában (47), a futtatónak adott Sonar-parancsok (49), a 2. lépés címe és indoka (64–66), a gyors kör
  Sonar-szabálya (70), a 2/a lépés (`static-checks.py` + `sonar-gate.py`, 76–114: kilépő kódok, a mód
  mezői, `stop-local` a végén 91, az `as-test-runner`-nek szóló Sonar-utasítás 107, a QG1-ág 112–114), a
  review-kapu (149), az összevonás útválasztása (156), a DoD (236: „minden teszt, a Sonar és a kódreview is
  átment”).
- **`validate-loop.md`** (11): a kör elemei (13, 17), a VD5 nem javítható esetei (70, 75), a VD3 („a KÓDOT igazítja a teszthez / Sonarhoz …”, 88), a szerződés-őr (132, 140), a VD10 gyors köre (175), a munkalista (150), **az útválasztás** (153, 193–196), a FAIL-ág (232). **`validate-round.md`**
  (5): 36, 40–41, 56, 77. **`fix-mode-implement.md`** (4): 9, 22, 30, 41. Egy-egy említés:
  `write-boundary.md:41`, `quality-check-plan-code.md:53`, `quality-check-tasks.md:75`,
  `conventions-change.md:13`.
- **`prompts/skills-hu/00-project-setup.md`** (17): az újrafuttatás példája (22), a repó-felderítés
  `sonar-project.properties`-e (47), a T08 Sonar-token hasonlata (114), a mag 5. témája „Sonar” (64), a Sonar-interjú
  (`INCLUDE #sonar-interju`, 75), a statikus tábla Sonar-sora (76), a T05 (`Sonar mode in CI`, 90, 110), a
  próbák és a „`Sonar mode in cycle` a mag része” (132), a szakasz-újrafuttatás listája (170, `sonar`,
  `static-checks`, 172 a magyar alias), a `frissítés` formátumai (174–192: **a mai formátum 5**; a 3-as a
  két Sonar-mezőé), a régi alak (196), a lezáró kapuk (232, 238–240: `sonar_common.py check`).
- **`prompts/lang/hu/00-project-setup.md`** (31): a `conventions-sablon` (13–401, `Konvenciók formátuma:
  5` a 17. sorban), benne **`## Sonar minőségellenőrzés` 368–386** és **`## Statikus és biztonsági
  ellenőrzések` 388–397** (a sonar sor `sonar-gate.py` küszöbei cellával, 394); horgonyok
  `statikus-ellenorzes-kerdes` (409–410), **`sonar-interju` (412–415)**, `biztonsagi-szkenner-kerdes`
  (417–418), **`sonar-ci-kerdes` (420–421)**, **`sonar-ci-remote-teendo` (423–433)**.
- **Más skillek:** `07-validate.md` (7: 29, 181, 183, 211, 387, 391, 393 — a DoD és a lépés-tábla),
  `validate-quick-flow.md` (7: 25, 47, 154, 185, 283, 287, 289), `06-implement.md` (364, 373),
  `03a-write-code-plan.md` (68, 206), `03b-write-test-plan.md` (220, 359), `05-analyze.md:345`,
  `08-doc-sync.md:99`, `09-merge-deploy-test.md:319`, `09b-merge.md:126`, `quick-flow.md:228`,
  `help.md:41`, `add-cycle-before-current.md:89` (a régi Sonar-kulcsok törlése).
- **`prompts/lang/hu/`:** `07-validate.md` (35–36, 98), `secrets-readme.md` (5, 15, 41), `env-readme.md`
  (9, 18), `descriptions.json` (10, 40, 56, 68), `conventions-redirect.md:14`, `quality-check-plan.md:34`,
  `manual-test-plan.md:80`.
- **Ágensek:** `as-test-runner.md` (18 — a 3. szakasz `<sec:cv_sonar>`: a régi, ágens-futtatta Sonar-út, a
  `sonar-gate.py` `exit 2`-jének tartaléka, 78–83, 122–126, 138–141), `as-implement-fixer.md` (8, 26, 31),
  `as-review-fixer.md:32`, `as-reviewer.md:24`.
- **`prompts/lang/status-keys.json`:** a szakasz `cv_sonar` (hu 100 / en 3099), a mezők `f_sonar_mode`,
  `f_sonar_in_ci`, `f_sonar_scanner_settings`, `f_sonar_special` (hu 273–284 / en 3272–3283);
  `cv_static_checks` (101 / 3100), `cv_references` (76 / 3075); szövegkulcsok: `sg_` 24, `sqc_` 57, `stc_` 42 (ebből 3 nevében, 9 nevében vagy szövegében Sonar), további 13 Sonar-kulcs (`ci_pre_no_sonar`, `rcl_sonar_key_kept`,
  `cirm_118/120/124/125`, `cirm_sonar_*`, `cg_pat_nosonar`, `dp_sonar_advice`, `crn_sonar_failed`, …) —
  a `hu`-ban 13, az `en`-ben 14 (az `rcl_doc` angol szövege is említi, `status-keys.json:5259`); nem összefüggő blokkban.

### 2.5 A CI

- `prompts/ci/ci-run-review-merge.sh` (1369 sor): a fejléc (34–37, 114–122), a scriptek jelenlét-ellenőrzése
  (622–626, benne `sonar-gate.py`, `sonar_common.py`), a `ce_pre` Sonar-előellenőrzése (**854–911**: nincs
  szakasz → figyelmeztetés; `effective-mode`; `local` → `ensure-local`; `remote` + `--local` → `check`;
  CI `remote` → PR-változók, `reachable`), `AS_SONAR_SCOPE=cycle|ci` (1271–1273).
- `examples/CI-integration/`: a GitHub-minták `SONAR_*` változói (`github-pr-round.example.yml` 10,
  `github-pr-round-antigravity.example.yml` 13 sor), README-k (GitHub 6, GitLab 6, Azure 2, közös 2).

### 2.6 A tesztek

- `tests/lib/t0scripts.py`: Sonar-esetek — `sonar-common/old-field-names`, `effective-mode`,
  `check-ci-field`, `reachable-strict-404`; `sonar_common/subcycle-folder` (7878); `static-checks/ci-remote`,
  `static-checks/sonar-targets`; `sonar-gate/ci-modes` (`_SonarStub` 2746–2792);
  `ci-run-review-merge/ce-pre-sonar` (3082–3108); érintőlegesen `cycle-ids/priority-tag`,
  `cycle-renumber/insert-twice`, `phase-commit/secret-exception`. **A `static-checks.py` nem-Sonar ágaira
  (kilépő kód, SARIF) nincs T0-eset.**
- `tests/t0-data/after-03b-hu/conventions.md:238–255` — `Sonar mode in cycle: none — …`, üres statikus tábla;
  `tests/answers/00-project-setup.hu.md:6,13` — a végigfutás 00-válasza Sonar nélkül.

### 2.7 A dokumentáció

A 9. szakasz méri oldalanként. Röviden: `docs/{hu,en}/centralized-ci.md` (47, „Sonar a központi CI-ben”
715–734), `quality-gates.md` (20, „## Sonar minőségellenőrzés” 5–35), `self-healing-loops.md` (10),
`full-flow.md` (9), `conventions.md` (7), `process-diagram.md` (5), `skills-and-agents.md` (5),
`alespec-sdlc.md`, `cycle-artifacts.md` (2–2), `model-selection.md`, `installation.md`, `troubleshooting.md`,
`upgrade.md`, `docs/README.md` (1–1); `README.md`/`README-HU.md` (9–9); `ale-spec-directory-structure.md`
(18); a meta-prompt (25); `improvements/framework-development.md` (0).

### 2.8 Kockázatok

- **Viselkedés-regresszió a Sonarban** — a mai ágak (local/remote/CI, alap-scan, QG1, PR-elemzés) sok
  T0-esettel védettek; a kiköltöztetés után ugyanezeknek az eseteknek zöldnek kell maradniuk (`E2`).
- **A számláló szó szerinti egyezése** — ha a tétel-nevek megváltoznak, a leállási számláló a régi körökkel
  nem egyezik; a nevek ezért változatlanok (`L27-D4`).
- **Frissítés meglévő projektben** — a formátum-kapu (`main-ahead-check.py`: `FORMAT_EXEMPT` 137, `format_gate`
  407–420; a CI `ce_pre` `--format-only` próbája, `check_format_only` 371–389, `ci-run-review-merge.sh:716`)
  minden fázis belépőjén megáll, ha a `conventions.md` jelölője kisebb a `CONVENTIONS_FORMAT`-nál (kivétel a
  `project-setup` és a `synchronize-cycle`; a `cycle-status` csak figyelmeztet, 154) — a 3-as, 4-es, 5-ös
  formátum is így vezetődött át. A 6-os formátum után tehát minden projektben a `frissítés` az első lépés
  (`Q3`, `L27-D11`).

## 3. Döntések

**`L27-D1` — A plugin-modell: négy fajta, ebben a körben egy működik.** A fajták: `command` (külső eszköz egy
ponton, életciklussal), `agent` (subagent egy ponton), `skill` (csomagolt tudás és eljárás, képesség), `tool`
(külső rendszer elérése, MCP/REST/git, képesség). A fajtát a **szülőmappa** adja (`plugins/<fajta>/<név>/`),
a `plugin.json` `kind` mezőjének egyeznie kell vele (eltérés → `exit 2`). Ebben a körben csak a `command`
töltődik be; `agent`/`skill`/`tool` → `exit 2` „ebben a keret-verzióban még nem támogatott: <fajta>”.
*Forrás: brainstorm 16, 2026-11-23 („maradjon a négy fajta”).*

**`L27-D2` — Helyek és betöltés.**
- A keret beépített pluginjai a forrásban `prompts/plugins/<fajta>/<név>/`, a célprojektben
  `<platform-scripts-mappa>/plugins/<fajta>/<név>/` (a telepítő hozza, `L27-D10`).
- A betöltő a beépített pluginokat a `plugin_loader.py` mappájához képest a `plugins/` alatt keresi
  (telepítve), ennek hiányában a `../plugins/` alatt (a forrásfa — a T0 innen futtat,
  `tests/lib/t0scripts.py:24`).
- A projekt saját pluginjai: `.alespec-plugins/<fajta>/<név>/` (követett, kézzel bemásolva; `plugin add`
  nincs).
- **A mappa neve `.alespec-plugins/`** (`Q6`), a keret többi mappája szerint (`.alespec-env/`, `.alespec-hooks/`
  …). A `framework_files.py` `PROJECT_OWNED` listájába kerül (54–56, mint a `.alespec-hooks`): a projekt kódja —
  review-zott, a ciklus kódjába és az ujjlenyomatba számít; a `write-scope-check.py` `VALIDATE_DENY`-ba is
  (egy javító ne írhassa át az ítélet-hookot). T0-esettel mindkettő. A szabályt kimondó szövegek is: „a `.alespec-*` mappák a `.alespec-hooks/` és a
  `.alespec-plugins/` kivételével (a projekt kódja)” — a docstringek (`framework_files.py:17`, `review-diff.py:6`,
  `pr-round.py:24`), a promptok (`shared-{hu,en}/validate-steps.md:126`, `review-checklist.md:10`,
  `fix-mode-implement.md:23`), a telepítő `PROJECT_KEPT` listája (`install-helper.py:1716`, az eltávolítás ezeket
  hagyja meg) és a doksi (9.).
- **A `.alespec-plugins/` README-je** (`Q10`), mint a `.alespec-issues/`-é: ha a mappa létezik, a telepítő
  generált README-t ír bele (a mappa-táblába — `install-helper.py:2525–2543` — és a `FIXED_FRAMEWORK_PATHS`-ba,
  1710–1713, kerül; új `prompts/lang/{hu,en}/plugins-readme.md`: mi a mappa, a `plugin.json` minimuma, hol a
  leírás); a mappát nem hozza létre. T0-eset: létező mappa → README, hiányzó → nincs mappa.
- A név a két hely között egyedi: ütközés → `exit 2` a két úttal (felülírás nincs). Név: `[a-z0-9-]`.
- A betöltő egy közös modul (`prompts/scripts/plugin_loader.py`): keresés, `plugin.json` ellenőrzés (`kind`,
  kötelező mezők), a hookok feloldása; minden fogyasztó
  (`static-checks.py`, `conventions-check.py`, a `00`, a CI-belépő) ezt használja — egy olvasó, nem több
  (a 7/t elve).

**`L27-D3` — A `plugin.json` (a `command` fajtához; JSON, Python 3.9 stdlib).**

| mező | kötelező | jelentés |
|---|---|---|
| `name`, `kind`, `version` | igen | a név = a mappa neve; `kind` = a szülőmappa |
| `description` | igen | `{ "hu": …, "en": … }` (legalább egy nyelv) |
| `phases` | nem | a megengedett fázisok (`implement`, `validate`); alap: `["validate"]`; a tábla `Fázis` oszlopa ezek közül választ, más érték → `exit 2` (a mai `stc_sonar_implement` általánosítva) |
| `analyzer` | nem | `true` = kódelemző: a `Kódelemző` mező megnevezheti (`L27-D6`) |
| `hooks` | nem | `check`, `setup`, `command`, `verdict`, `teardown`, `forget-cycle` → script-út a plugin mappájához képest, vagy `builtin:exit-code` / `builtin:sarif` (a `verdict`-nél); hiányzó `verdict` = `builtin:exit-code` |
| `items` | nem | a tételek alapértéke: `fixer` (alap `as-implement-fixer`), `blocking` (alap `true`) |
| `settings` | nem | a beállítások helye: `conventions_section` (a szakasz neve), `env_file` (`.alespec-env/<név>.env`), `secrets` (változónevek), `ci_variables` (nevek) |
| `texts` | nem | `setup_interview`, `conventions_section`, `fix_guide` → `lang/{lang}/…` |

A tmp-vázlatból **kimarad**: `requires_framework` (`Q9`: a `plugin add`-dal tér vissza, amikor idegen plugin
érkezik; ma minden plugin a kerettel települ vagy a projekté), `stage`, `order`, `after`, `light_round`, `points`, `run.command_from`, a
`settings` mezőnkénti érték-sémája (az érték-ellenőrzés a plugin `check` hookja), `setup_interview` külön
blokkja, `requirements`.

**`L27-D4` — A hookok és a `result.json` szerződése.**
- **Hívás:** minden hook külön folyamat (`python3 <script>` a `.py`-ra, egyébként végrehajtható fájl), a
  repó gyökeréből, környezeti változókkal: `AS_PLUGIN_DIR`, `AS_PLUGIN_NAME`, `AS_ROUND_DIR`, `AS_OUT_DIR`
  (`<kör-mappa>/plugins/<név>/`, a betöltő hozza létre), `AS_CYCLE`, `AS_PHASE`, `AS_RUN` (`local` | `ci` — a betöltő számolja a mai szabállyal: `ci`, ha `--ci`, `AS_CI_RUN=1` vagy
  `AS_SONAR_SCOPE=ci`; `local`, ha `AS_SONAR_SCOPE=cycle` — a CI `--local` köre — vagy egyik sincs),
  `AS_CONVENTIONS`, `AS_ROW` (a tábla sorának neve), `AS_LANG` (a projekt nyelve — a felhasználónak szóló üzenetek nyelve), `AS_SCRIPTS_DIR`.
- **Kilépő kódok (minden hooknál):** `0` rendben · `2` konfigurációs hiba (a kör → `exit 2`, STOP + ember)
  · `4` környezeti hiba (→ `exit 4`, a hurok megáll, nem tétel) · `10` nem fut (SKIPPED, pl. a plugin módja
  `none`).
- **`check`** — a beállítás ellenőrzése (a `00` lezáró kapuja, a CI előellenőrzése, a futás eleje);
  `--ci`/`--local` kapcsolóval. **`command`** — stdin-en a tábla `Parancs` cellája, stdout-on a futtatandó
  parancs (helyőrzők, kiegészítő kapcsolók). **`setup`** — a sor előtt egyszer; stdin-en a `command` hook
  kimenetét (a végleges parancsot) kapja (alap-scan).
  **`verdict`** — a parancs kilépő kódját (`AS_EXIT`) és naplóját (`AS_LOG`) kapja, a `result.json`-t írja.
  **`teardown`** — a validálás végén, a PASS és a megállás ágán is (`static-checks.py --teardown`).
  **`forget-cycle`** — egy ciklus azonosítójának visszavonásakor (lezárás, átszámozás), hibatűrően: a hibája nem akasztja meg a lezárást (mint ma a `rcl_sonar_key_kept`).
- **`result.json`** (`<kör-mappa>/plugins/<név>/result.json`): `plugin`, `verdict` (`PASS` · `FAIL` · `ENV`
  · `STOP` · `SKIPPED`), `reason` (a nem-PASS ítéletnél kötelező, egy mondat), `items[]` — kötelező `id`
  (stabil, körről körre azonos: a számláló erre egyezik), `title`, `blocking`, `fixer` (`as-implement-fixer`
  | `as-review-fixer` | `none`); opcionális `severity`, `location`, `evidence` (a kör mappáján belüli út),
  `threshold` (`true` = küszöb-tétel hely nélkül); `artifacts[]` (riportok). `FAIL` blokkoló tétel nélkül
  érvénytelen (`exit 2`).
- **A beépített ítéletek** is `result.json`-t írnak: `builtin:exit-code` → egy tétel `static: <név>`;
  `builtin:sarif` → tételenként a mai `static: <név>: <szabály> <fájl:sor> (<súlyosság>)` alak.
- **A tétel-nevek változatlanok:** `static: <név>…`, a Sonar küszöb-tétele a mai `Sonar QG: <feltétel>`;
  a Sonar finding-tételnek ma nincs gépi neve (a `sonar-gate.py` csak riport-sort ír, 273–277), az új `id`
  `Sonar: <szabály> <fájl>:<sor> (<SEVERITY>)` (`L27-D7`) — a leállási számláló szó szerinti egyezése így a
  frissítés előtti körökkel is működik.
- Projekt-plugin **csak** ezt a szerződést használhatja; a beépített plugin importálhatja a keret moduljait
  (`lang_keys`, `secrets_env`, `doc_parsers`), mert vele együtt települ és frissül.

**`L27-D5` — A bekötés: a statikus tábla.**
- A `## Statikus és biztonsági ellenőrzések` tábla oszlopai változatlanok (`Ellenőrzés | Parancs | Bukás |
  Fázis`); a `Bukás` cella új értéke `plugin: <név>`. A sorrend a tábla sorrendje.
- A `static-checks.py` `plugin:` sornál: betölti a plugint (`L27-D2`), a fázist ellenőrzi, `check` →
  `command` → `setup` → a parancs futtatása (`static-<név>.log`) → `verdict`; a `result.json`-t a
  `static-checks.json` sorába is felveszi. A `failure-counter --failed-item` sorokat a `result.json`
  blokkoló tételeiből írja ki.
- A kilépő kódok változatlanok (0/1/2/4); a SKIPPED sor kiírva („<név>: nem fut — <reason>”). A SKIPPED nem
  bukás és nem tétel (`Q7`, a mai `VERDICT: SKIPPED` viselkedése): a riport kimondja, hogy az elemzés nem
  futott, a DoD ettől teljesülhet.
- Új kapcsolók: `--teardown` (minden betöltött plugin `teardown`-ja), `--check [--ci|--local]` (a bekötött
  pluginok `check`-je, futtatás nélkül), `--forget-cycle <azonosító>` (a `forget-cycle` hookok). A
  `--round-dir` (ma `required=True`, `static-checks.py:213`) csak a futtató módban kötelező; `--check` és
  `--forget-cycle` mellett az `AS_ROUND_DIR` és az `AS_OUT_DIR` üres, a hook nem ír `result.json`-t; a
  `--teardown` a `--round-dir`-t választhatóan kapja.
- **Átmeneti elfogadás (biztonsági háló):** a régi `sonar-gate` szót tartalmazó cella = `plugin: sonar`,
  figyelmeztetéssel és a `/as-project-setup frissítés` ajánlásával (mint a háromoszlopos tábla esetén ma) — csak
  a `static-checks.py` közvetlen hívására; a fázisok és a CI a formátum-kapun már előbb megállnak (`Q3`).

**`L27-D6` — A mag mezője: `## Kódelemzés`.**
- Új kötelező szakasz (status-keys: `cv_code_analysis` „Kódelemzés” / „Code analysis”), egy mező
  (`f_code_analyzer` „Kódelemző” / „Code analyzer”): a statikus tábla egy vagy több (vesszővel) sorának
  neve, **vagy** `none — <ki, mikor, miért>`. `undecided` nem lehet (a mag része).
- A `conventions-check.py` ellenőrzi: a megnevezett sor létezik, `Fázis`-a tartalmazza a `validate`-et, és
  ítélete `plugin: <név>` analyzer-pluginnal (`"analyzer": true`) vagy `sarif: …`; a `kilépő kód ≠ 0` sor
  nem kódelemző; `none` mellett az indok nem üres.
- A futási mód (local/remote, ciklus/CI) a plugin beállítása (a Sonarnál a `## Sonar minőségellenőrzés`
  két mezője változatlanul).
- A DoD szövege: „minden teszt, **a kódelemző** (ha nem `none`) és a kódreview is átment”; `none` esetén a
  validálási riport kiírja: „kódelemzés: nincs (kimondva: <indok>)”. Ha a bekötött kódelemző ebben a futásban
  `SKIPPED`, mert a plugin módja `none` (pl. csak a CI-ben futó Sonar a fejlesztő gépén), az nem bukás: a
  riport kiírja („kódelemzés: nem futott — <mező>: none”), a DoD teljesülhet (`Q7`).
- *Forrás: brainstorm 16 — „kell kódelemző, de kimondva lehet none”, „egy mező, a mód a pluginé”.*

**`L27-D7` — A Sonar-plugin: `prompts/plugins/command/sonar/`.**
- `plugin.json`: `phases: ["validate"]`, `analyzer: true`, `items.fixer: as-implement-fixer`, `settings`:
  `conventions_section: cv_sonar`, `env_file: .alespec-env/sonar.env`, `secrets: [SONAR_TOKEN]`,
  `ci_variables: [SONAR_HOST_URL, SONAR_PROJECT_KEY, SONAR_ORGANIZATION]`.
- `hooks/sonar_common.py` (a mai modul, a plugin-mappába költözve), `hooks/check.py` (a mai `sonar_common.py
  check`/`effective-mode`/`reachable` + a CI-mező szabályai a `doc_parsers.py`-ból; `local` módban az `ensure-local` is, mint ma a `ce_pre`-ben és
  a `00` indítás-próbájában; a hiányzó PR-azonosító `exit 2` a `cirm_sonar_no_pr` szövegével),
  `hooks/setup.py` (csak az alap-scan; a konténert a `check` már elindította), `hooks/command.py` (`run_target` + `scan_command`, a beírt cím tilalma),
  `hooks/verdict.py` (a mai `sonar-gate.py` logikája; a riport `sonar-report.md`/`.html` az `AS_OUT_DIR`-be;
  QG1 → `FAIL` `threshold: true` tételekkel `Sonar QG: <feltétel>`, a blokkoló findingok tételenként;
  a megfeleltetés a mai `sonar-gate.py` kódjaira: QG OK → `PASS`; blokkoló finding (`1`) → `FAIL`; QG1
  (`3`) → `FAIL` `threshold: true` tételekkel; `VERDICT: SKIPPED` → `10`; konfigurációs hiba (hiányzó mező,
  cím, kulcs, token, ciklus, PR-azonosító) → `2`; API-hiba vagy elérhetetlen szerver (`sg_api_code`,
  `sg_api_unreachable`) → `4` (ENV); a finding-tétel `id`-je `Sonar: <szabály> <fájl>:<sor> (<SEVERITY>)`
  — a SARIF-tétel mintájára, üzenet nélkül, a számláló erre egyezik),
  `hooks/teardown.py` (`stop-local`), `hooks/forget-cycle.py` (`delete-key`). A kézi CLI (`mode`,
  `init-local`, …) a `hooks/sonar_common.py`-ban marad, a `00` a plugin útján hívja.
- `lang/{hu,en}/`: `setup-interview.md` (a mai `#sonar-interju`, `#sonar-ci-kerdes`,
  `#sonar-ci-remote-teendo`), `conventions-section.md` (a mai `## Sonar minőségellenőrzés` sablon 368–386),
  `fix-guide.md` (a QG1-döntés — kód-oldalon javítható küszöb → konkrét munkatétel, hatókörön kívüli →
  VD5 7. eset —, a súlyossági szűrés, a `sonar-report.md` mint bizonyíték).
- A `prompts/scripts/sonar_common.py` és `sonar-gate.py` megszűnik (a telepítő frissítéskor eltávolítja,
  `2.3`); a `roadmap-close.py` és a `cycle-renumber.py` a `static-checks.py --forget-cycle`-t hívja, nem a
  Sonar-modult; az `add-cycle-before-current` szövege „a bekötött pluginok ciklus-adatai”.
- **Viselkedés-változás nincs:** a mai T0 Sonar-esetek az új utakon zöldek (`E2`).
  Egy kimondott kivétel (`Q5`): a `sonar-gate.py --fail-on` kézi kapcsolója (`sonar-gate.py:171–172` a kapcsoló, 283–292 az ága,
  `docs/{hu,en}/quality-gates.md:24`) megszűnik — a validálás ma sem adta át (`validate-steps.md:96–97`).

**`L27-D8` — Ami a magban Sonar-nevű marad (kimondott kivétel).** A `contract-guard.py` `NOSONAR` mintája és
a Sonar-konfig fájlnevei (általános elnyomás-felismerés, nem integráció); a `doc_parsers.py` G7 szabálya (egy
ismert hiba — Sonar-parancs a teszt-futtatási táblában — elleni lint); a `secrets_env.py` régi-alak üzenetei
(a `frissítés` használja); a `product-text-check.py` tiltásai (nem települ); az `alespec-issue.py`
domain-listája. A záró söprés (`E6`) ezeket kivétel-listával engedi, mást nem.

**`L27-D9` — A Sonar szövegkulcsai a `status-keys.json`-ban maradnak.** A beépített plugin a keret
`lang_keys` modulját használja (`L27-D4`); a kulcsok kiköltöztetése egy plugin-saját nyelvi fájlba külön
nyelvi infrastruktúrát kérne (telepítés, paritás-ellenőrzés) — ez nem a kör célja. A `cv_sonar` és a
`f_sonar_*` kulcs a plugin sablonjának tokene marad. A `--fail-on` két kulcsa (`sg_h162`, `sg_verdict_severity`) törlődik (`Q5`). A **projekt** pluginja a saját szövegét a saját
`lang/`-jában hordozza, tokenek nélkül.

**`L27-D10` — A telepítő.**
- Új lépés az `install-helper.py`-ban: a `prompts/plugins/` fa rekurzív telepítése a
  `<platform-scripts-mappa>/plugins/` alá, minden platformon, `write_tracked`-dal (sha256, frissítéskor a
  megszűnt fájl eltávolítása).
- A nyelv a keret szabálya szerint (`install-helper.py:158–164`: ami a projektbe kerül vagy a felhasználóhoz
  szól, projekt-nyelvű): a `lang/<projekt-nyelv>/setup-interview.md` és `conventions-section.md`, valamint a
  `lang/<prompt-nyelv>/fix-guide.md` (a javító ágens utasítása) települ, a meglévő token-cserével
  (`<sec:…>`, `<field:…>`, `<platform-scripts-mappa>`); a többi nyelv nem.
- A hook-scriptek futtathatók (`executable=True`).
- A CI-belépő (`ci-run-review-merge.sh:622–626`) jelenlét-listájából a `sonar-gate.py` és a
  `sonar_common.py` kikerül, a `plugin_loader.py` bekerül.

**`L27-D11` — Átvezetés: `frissítés`, 6-os formátum.**
- `CONVENTIONS_FORMAT = 6` (`doc_parsers.py:1496`), a sablon `Konvenciók formátuma: 6`.
- A `frissítés` ága: (a) a `sonar-gate` cellából `plugin: sonar`; (b) új `## Kódelemzés` szakasz — `Kódelemző:` + a `sonar-gate` vagy `plugin: sonar` cellájú sor
  neve (a sablon szerint `sonar`), ha a `Sonar mode in cycle` és a `Sonar mode in CI` közül bármelyik nem `none`/`n/a` (az `undecided` is
  ide tartozik) (`Q7` — így a csak a
  CI-ben futó Sonar is számon kért marad), különben `Kódelemző: none — <a régi indok>` és a `## Sonar
  minőségellenőrzés` szakasz megtartva (a módját a plugin akkor is olvassa); (c) a jóváhagyás a meglévő
  pending-fájllal.
- **A formátum-kapu marad** (`Q3`): az 5-ös (vagy régebbi) `conventions.md` mellett minden fázis belépője és
  a CI `ce_pre` `--format-only` próbája megáll (`main-ahead-check.py`, a mai mechanizmus, változatlanul — csak a
  `CONVENTIONS_FORMAT` nő), a `/as-project-setup frissítés` ajánlásával; a `00` és a `synchronize-cycle`
  kivétel marad. A `static-checks.py` közvetlen hívása 5-ös fájllal a `sonar-gate` cellát `L27-D5` szerint
  átmenetileg elfogadja; a hiányzó `## Kódelemzés`-t ott sem pótolja (a `conventions-check.py` hibát ad).

**`L27-D12` — A `00`.**
- A mag 5. témája „Sonar” → „Kódelemzés” (`skills-hu/00-project-setup.md:64`): a kérdés a felajánlással — a
  keret beépített analyzer-pluginjai (Sonar), a projekt saját pluginjai (`.alespec-plugins/command/`), egy
  SARIF-ot adó eszköz plugin nélkül (a `statikus-ellenorzes-kerdes` mintái), vagy `none — <indok>`.
- Plugin választásakor a `00` a plugin `setup-interview.md`-jét járja végig (a beépítettnél a telepített
  útról; a projekt-pluginnál a projekt nyelvének `lang/` mappájából, ha nincs, a plugin egyetlen nyelvéből,
  figyelmeztetéssel), a sort a statikus táblába `plugin: <név>` cellával írja; ha a plugin `settings.conventions_section`-t és
  `texts.conventions_section`-t ad, a szakaszt abból (a Sonarnál a `## Sonar minőségellenőrzés`), különben
  szakasz nélkül.
- **A T05 a pluginé** (`Q4`): a T-tábla sora („Sonar a központi CI-ben”, `skills-hu/00-project-setup.md:90,110`)
  megszűnik, a kérdés a Sonar-plugin `setup-interview.md`-jébe költözik (csak Sonar és `SDD mode: centralized`
  mellett). A `doc_parsers.py` `UNDECIDED_FIELDS["review_and_merge"]` `("cv_sonar", "Sonar mode in CI")`
  bejegyzése (1425–1430) kikerül; az `undecided` értéket a Sonar-plugin `check` hookja jelzi — `--ci` alatt
  `exit 2` (a CI `ce_pre` megáll), helyben csak figyelmeztetés. **Szándékolt viselkedés-változás:** a hét helyi
  skill (`SKILL_REQUIRED_FIELDS`, 1443–1458: `write-code-plan`, `quick-flow`, `small-change`, `doc-sync`,
  `merge-deploy-test`, `create-pr`, `merge`) ezen a mezőn nem áll meg többé. A T05 sora kimarad, a többi sorszám (T06–T12) nem változik.
- A szakasz-újrafuttatás: új `code-analysis` (magyar alias `kódelemzés`); a `sonar` megmarad (a bekötött
  plugin szakaszának újrafuttatása).
- A lezáró kapuk: a 4.b `sonar_common.py check` → `conventions-check.py` (a `Kódelemző` mező, `L27-D6`) +
  `static-checks.py --check` (a bekötött pluginok `check`-je). A „`Sonar mode in cycle` a mag része” mondat
  helyett: „a `Kódelemző` a mag része”.

**`L27-D13` — A validálási promptok és az ágensek.**
- `validate-steps.md` 2/a: egy hívás (`static-checks.py`), a kilépő kódok a mai jelentéssel; a `sonar-gate.py`
  külön hívása, a Sonar-mezők és a QG1 részletei kikerülnek (a plugin `fix-guide.md`-jébe); általános
  szabály marad: „küszöb-tétel (`threshold: true`) → a plugin javítási útmutatója szerint konkrét
  munkatétel vagy VD5 7. eset; üres munkalistával javító nem indul”.
- A `stop-local` helyett `static-checks.py --teardown` (minden kör végén, PASS és megállás ágán is).
- **Az útválasztás** (`validate-loop.md:153,193–196`, `fix-mode-implement.md:9`, `validate-steps.md:156`,
  `validate-quick-flow.md:154`): a munkalista tétele `javító:` mezőjét a `result.json` `fixer`-éből kapja
  (a review-tételeké `as-review-fixer`, mint ma); az ágens indítása e mező szerint; a „csak review-tétel /
  mindkettő” sorrend-szabály marad.
- Az ágensek: `as-implement-fixer` a bizonyítékot a tétel `evidence`-éből kapja (nem név szerint
  `sonar-report.md`), a plugin `fix-guide.md`-jét a hívó adja át; `as-reviewer`, `as-review-fixer` szövege
  „a kódelemző”.
- **Az `as-test-runner` régi Sonar-útja megszűnik** (`Q2`): a plugin `exit 2`-je STOP + ember a
  `/as-project-setup` javaslatával, mint minden más konfigurációs hiba (`validate-steps.md:105` tartalék-ága
  kikerül); az `as-test-runner.md` 3. szakasza (`<sec:cv_sonar>`, 78–83), a Sonar-szabályok (122–126), a
  jelentés Sonar-blokkja (138–141), a bemenetek és a frontmatter Sonar-sorai (9, 13, 25, 32, 34, 47)
  kikerülnek; a „Sonar: kihagyva” utasítás a hívásokból (`validate-steps.md:107`) is. Az ágens csak teszteket
  futtat. A `descriptions.json` (`as-test-runner`: „Tesztek/Sonar/E2E”) ennek megfelelően.
- A DoD és a lépés-tábla (`07-validate.md:387–393`, `validate-quick-flow.md:283–289`,
  `validate-steps.md:236`, `lang/*/manual-test-plan.md:80`): „a kódelemző (vagy `none`)”.
- Minden más Sonar-említés — a `grep -ni sonar` mérése szerint, nem csak a `2.4` felsorolt sorai —
  általánosítva („a kódelemző”, „a plugin riportja”), mindkét nyelven.

**`L27-D14` — A CI.** A `ce_pre` Sonar-blokkja (`ci-run-review-merge.sh:854–911`) helyett `static-checks.py
--check --ci` (`--local` alatt `--local`); a viselkedés a Sonar-plugin `check` hookjában ugyanaz (PR-változók,
elérhetőség, `local` → konténer). A belépő a `static-checks.py --check --ci` előtt, mint ma, exportálja az
`AS_HEAD_REF`/`AS_BASE_REF`/`AS_PR_ID`-t (`resolve_pr`, `ci-run-review-merge.sh:894–906`). Az
`AS_SONAR_SCOPE` a plugin belső változója marad (a belépő továbbra is beállítja; az `AS_RUN`-t a betöltő ebből számolja; a
fejléc `SONAR_*` sorai a Sonar-plugin változóiként maradnak). A `cv_sonar` szakasz hiánya nem figyelmeztetés többé — a `Kódelemző` dönt.

**`L27-D15` — Tesztek.** T0, tokenmentesen:
- **a betöltő:** ismeretlen fajta, nem támogatott fajta (`agent`), `kind` ≠ mappa, névütközés, hiányzó
  plugin, rossz fázis → `exit 2` a várt üzenettel;
- **a szerződés:** egy projekt-plugin (`.alespec-plugins/command/fake-analyzer/`, saját `verdict` hookkal)
  PASS / FAIL tételekkel / `threshold` / ENV (`exit 4`) / SKIPPED (`10`) / érvénytelen `result.json` — a
  csere bizonyítéka; a `builtin:exit-code` és `builtin:sarif` `result.json`-ja (eddig nem volt rájuk eset);
- **a Sonar-plugin:** a mai Sonar-esetek (`2.6`) az új utakon, változatlan elvárással; kimondott kivétel
  (`Q4`): `Sonar mode in CI: undecided` → a `main-ahead-check.py` a hét skillt nem állítja meg;
  `static-checks.py --check --ci` → `exit 2`; helyben `--check` → figyelmeztetés, `exit 0`;
- **a mag:** `Kódelemző` — sor, több sor, `none — <indok>`, üres indok, nem létező sor, kilépő-kódos sor →
  `conventions-check.py`; a `sonar-gate` cella átmeneti elfogadása; a `frissítés` 6-os formátuma (5 → 6 három
  esettel: Sonar a ciklusban; csak a CI-ben — `cycle: none`, `CI: remote` vagy `undecided` → `Kódelemző:
  <sor>`; mindkettő `none` → `Kódelemző: none — <indok>`); `--teardown`, `--check`, `--forget-cycle`;
- **a telepítő:** a `plugins/` fa minden platformon és nyelvpáron, a nyelv-szelekció, a futtatható hookok; a
  régi `sonar_common.py`/`sonar-gate.py` frissítéskor eltávolítva; a `tests/golden/manifest.txt` és a
  `tests/script-calls/baseline-*.txt` újra elfogadva (a hookok is bekerülnek a script-hívás mérésbe);
- **a végigfutás** (`Q1`, `Q8`): a próba-plugin a `tests/fixture/.alespec-plugins/command/fake-analyzer/` alatt
  (a kezdő commit része, a `00` előtt látható — a `tests/lib/e2e.py` 443–451 a fixture másolatából épít):
  `plugin.json` `kind: command`, `analyzer: true`, `phases: ["validate"]`, `verdict` hook → mindig `PASS`;
  a válaszlapok (hu + en): a 6. sor → „Kódelemző: fake-analyzer (a projekt saját pluginja)”, a 7. sor →
  „Statikus ellenőrzések: egy sor, `fake-analyzer`, Parancs `true`, Bukás `plugin: fake-analyzer`, Fázis
  `validate`”, a 13. sorból a T05 kikerül (`Q4`); a `tests/answers/00-project-setup.{hu,en}.md` a
  `Kódelemző: fake-analyzer` válasszal; a `00` és a `07` lépés ellenőrzése a `## Kódelemzés` szakaszra, a statikus
  tábla `plugin: fake-analyzer` sorára és a kör `plugins/fake-analyzer/result.json`-jára (`PASS`); a `tests/t0-data/after-03b-hu/conventions.md` fixture 6-os formátumra igazítva; a `tests/lib/t0scripts.py`
  `MARKER` (30) és `ISSUE_CONV` (4658) jelölője → 6.

**`L27-D16` — A kiadás (javaslat, a beolvasztáskor dől el).** Új kötelező mező és formátum (6) → **MAJOR**
(`v4.0.0`, a meta-prompt verzió-szabálya). A kiadási jegyzet: `/as-project-setup frissítés` minden projektben — a
frissítés nélkül a fázisok és a CI a formátum-kapun megállnak (`Q3`).

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| `Q1` | A kör teszt-típusa: `auto` (T0 + T1 + T1′) vagy `e2e` (+ a végigfutás: a `00` és a `07` promptja érdemben változik)? | lezárva (2026-11-23) | „(b), legyen e2e” → 6.1 (`type: e2e`), `L27-D15`, P4 |
| `Q2` | Az `as-test-runner` régi Sonar-útja (a `sonar-gate.py` `exit 2`-jére az ágens futtatja a Sonart, `validate-steps.md:105`, `as-test-runner.md:78–83`): megszűnik (a plugin `exit 2`-je STOP + ember), vagy marad általánosítva? | lezárva (2026-11-23) | „Megszűnik” → `L27-D13`, P5, 9. (`skills-and-agents.md`) |
| `Q3` | (validálás, 1. lelet) A 6-os formátum és a mai formátum-kapu (`main-ahead-check.py`): megáll minden 5-ös projekt a `frissítés`-ig, vagy a küszöb 5 marad? | lezárva (2026-11-23) | „(a) Megáll, frissítés kell” → `L27-D5`, `D11`, `D16`, 2.8, E5, P4 |
| `Q4` | (validálás, 2. lelet) A T05 (`Sonar mode in CI`) és az `UNDECIDED_FIELDS` sorsa | lezárva (2026-11-23) | „(a) A pluginé lesz” — a hét helyi skill nem áll meg rajta → `L27-D12`, P2 |
| `Q5` | (validálás, 3. lelet) A `sonar-gate.py --fail-on` kézi kapcsolója | lezárva (2026-11-23) | „(a) Kimondva megszűnik” → `L27-D7`, 9. (`quality-gates.md:24`) |
| `Q6` | (validálás, 4. lelet) A projekt-pluginok mappája: `.alespec-plugins/` vagy `.alespec/plugins/` | lezárva (2026-11-23) | „(a) `.alespec-plugins/`” — `PROJECT_OWNED` + `VALIDATE_DENY` → `L27-D2`, P1, mindenhol |
| `Q7` | (validálás, 5. lelet) Bekötött kódelemző, de a futásban a plugin módja `none` | lezárva (2026-11-23) | „(a) SKIPPED nem bukás” — a `frissítés` bármelyik Sonar-mezőt nézi → `L27-D5`, `D6`, `D11` |
| `Q8` | (validálás, 6. lelet) Mit mér a végigfutás | lezárva (2026-11-23) | „(c) Zöld próba-plugin” (`fake-analyzer`), az útválasztást a T0 méri → 6.1, `L27-D15` |
| `Q9` | (validálás, 14. lelet) A `requires_framework` összevetése | lezárva (2026-11-23) | „(b) Kimarad, a `plugin add`-dal jön” → `L27-D3` (a `D2` és a `D15` belőle kivéve) |
| `Q10` | (validálás 2. kör, 2. lelet) A `.alespec-plugins/` README-je és létrehozása | lezárva (2026-11-23) | „(b) Mint a `.alespec-issues/`” — README, ha a mappa létezik → `L27-D2`, P3, 9. (`installation.md`) |

## 5. Végrehajtási csomagok

| csomag | mit | döntések |
|---|---|---|
| **P1** | a plugin-váz: `plugin_loader.py`, a `result.json` írása/ellenőrzése, a `static-checks.py` `plugin:` ága, a beépített ítéletek `result.json`-ja, `--teardown`/`--check`/`--forget-cycle`, a `sonar-gate` átmeneti elfogadása; a repó kapui a `prompts/plugins/` fára (`product-text-check.py` `TREES`, 151–153; `lang-parity-check.py`: a `prompts/plugins/*/*/lang/{hu,en}` fájlhalmaz- és fejléc-paritása; `docs-tree-check.py` DG10: a `…/scripts/plugins/<fajta>/<név>/hooks/<x>.py` alak a forrásra); a `.alespec-plugins/` a `framework_files.py` `PROJECT_OWNED`-jába (`Q6`; a docstringek `framework_files.py:17`, `review-diff.py:6`, `pr-round.py:24`, és az `install-helper.py:1716` `PROJECT_KEPT`) és a `write-scope-check.py` `VALIDATE_DENY`-jába (119–122 — egy javító ne írhassa át az ítélet-hookot); T0: betöltő, szerződés, projekt-plugin, beépített ítéletek, a `VALIDATE_DENY` sértése | D1–D5, D15 (betöltő, szerződés) |
| **P2** | a Sonar-plugin: `prompts/plugins/command/sonar/` (hookok, `plugin.json`), a `sonar_common.py`/`sonar-gate.py` megszüntetése, a `doc_parsers.py` Sonar-mezői (`SONAR_*`, `BOUND_FIELDS`, az `UNDECIDED_FIELDS` Sonar-bejegyzése — `Q4`) a plugin `check`-jébe, a `roadmap-close.py`/`cycle-renumber.py` a `--forget-cycle`-on át; T0: a Sonar-esetek az új utakon | D7, D8, D15 (Sonar) |
| **P3** | a telepítő: a `plugins/` fa, nyelv-szelekció, token-csere, futtatható hookok, eltávolítás frissítéskor; a CI-belépő jelenlét-listája; T0 telepítési ellenőrzés, `golden` + `script-calls` újra elfogadva ; a `.alespec-plugins/` README-je, ha a mappa létezik (`Q10`, új `lang/{hu,en}/plugins-readme.md`) | D2, D10, D15 (telepítő) |
| **P4** | a `00` és a `conventions.md`: `## Kódelemzés` (`cv_code_analysis`, `f_code_analyzer`), a sablon, a Sonar-interjú és a `## Sonar` sablon a plugin `lang/`-jába, a T05, a szakasz-újrafuttatás, a lezáró kapuk, a `frissítés` 6 (`CONVENTIONS_FORMAT = 6`; a T0 jelölői `t0scripts.py:30` `MARKER`, `:4658` `ISSUE_CONV` → 6; a `main-ahead-check.py` formátum-kapuja változatlanul ehhez mér — T0: 5-ös fájl → megállás, 6-os → tovább), a `conventions-check.py`; T0: a `Kódelemző` esetei, a `frissítés`; a végigfutás válaszai, ellenőrzései és fixture-je | D6, D9, D11, D12, D15 |
| **P5** | a validálási promptok, az ágensek (az `as-test-runner` Sonar-útja megszűnik), a DoD, a `lang/*/07-validate.md`, `descriptions.json`, a többi skill Sonar-említése (hu + en); a `.alespec-hooks/` kivételt kimondó sorok a `.alespec-plugins/`-zal (`validate-steps.md:126`, `review-checklist.md:10`, `fix-mode-implement.md:23`, hu + en) | D13 |
| **P6** | a CI: `ce_pre` a `static-checks.py --check`-kel, a minták és README-k | D14 |
| **P7** | dokumentáció (9.), a meta-prompt, `ale-spec-directory-structure.md`, a söprés ; a `product-text-check.py` `RETIRED` listája: `sonar-gate\.py` (a Sonar ítéletét a Sonar-plugin `verdict` hookja adja a `static-checks.py` futásában), a `scripts/sonar_common.py` / `<platform-scripts-mappa>/sonar_common.py` alak (a `plugins/…/hooks/` út nélkül), az `as-test-runner` „Sonar: kihagyva” utasítása | 9., D13 |

`L27-D16` (a kiadás) — a beolvasztáskor (`-tasks.md` D).

## 6. Elfogadási próbák

- **E1 — A váz.** A `T0/scripts/plugin-loader/*` és `T0/scripts/static-checks/plugin-*` esetek zöldek; egy
  `.alespec-plugins/command/fake-analyzer/` plugin a statikus táblába kötve `Kódelemző: fake-analyzer`-rel
  egy teljes `static-checks.py` futást ad a Sonar nélkül (PASS, FAIL tételekkel, ENV, SKIPPED — `exit 0`, a
  riport-sor „nem fut — <reason>”, tétel nélkül). A `.alespec-plugins/` esetei is zöldek: a `review-diff.py` a ciklus kódjának veszi
  (`PROJECT_OWNED`), a javító változtatása benne a `write-scope-check.py`-ban sértés (`VALIDATE_DENY`).
- **E2 — A Sonar változatlan.** A `2.6` minden Sonar-esete az új utakon zöld, a várt kilépő kóddal és
  üzenettel (a `sonar-gate/ci-modes` elvárásai a `L27-D7` megfeleltetése szerint — a régi és az új kód a
  Naplóban táblázatban; kimondott kivétel a `Q4` viselkedés-változása, `L27-D15`); a `ce-pre-sonar` eset a `static-checks.py --check --ci`-n át zöld.
- **E3 — A telepítés.** Mind a 144 telepítési kombinációban a `<platform-scripts-mappa>/plugins/command/sonar/`
  ott van, a hookok futtathatók, a `lang/` csak a választott nyelvé, kibontatlan token nincs; frissítéskor a
  régi `sonar_common.py`/`sonar-gate.py` eltávolítva.
- **E4 — A mag.** `grep -rn -i sonar` a `prompts/skills-*`, `prompts/shared-*`, `prompts/agents-*`,
  `prompts/lang/{hu,en}/*.md` (a `00-project-setup.md` statikus-ellenőrzés példáin kívül) és a
  `prompts/ci/` fán: csak a `L27-D8` kivételei, a „például a Sonar” jellegű, a beépített pluginra mutató
  említések, valamint a `ci-run-review-merge.sh` `AS_SONAR_SCOPE`-beállítása a fejléc-leírásával és a fejléc
  `SONAR_*` sorai (a Sonar-plugin változói, `L27-D14`) maradnak — a lista a végrehajtáskor a Naplóba kerül, soronként indokkal.
- **E5 — A `frissítés`.** Egy 5-ös formátumú `conventions.md` (Sonar a ciklusban; csak a CI-ben — `cycle: none`, `CI: remote`
  vagy `undecided`; mindkettő `none`) → a
  `frissítés` után 6-os, `## Kódelemzés` helyes értékkel, `plugin: sonar` cellával; a `conventions-check.py`
  zöld. A frissítés nélküli 5-ös `conventions.md`-vel a fázis belépője és a CI `--format-only` próbája
  megáll (`main-ahead-check.py`, a `frissítés` ajánlásával); a `static-checks.py` közvetlen hívása a `sonar-gate`
  cellát figyelmeztetéssel elfogadja. A `L27-D15`
  „a mag” `Kódelemző`-esetei (sor, több sor, `none — <indok>`, üres indok, nem létező sor, kilépő-kódos sor)
  a `conventions-check.py`-on zöldek.
- **E6 — Kapuk és söprés.** `lang-parity-check.py` (default + `--strict`), `product-text-check.py`,
  `docs-tree-check.py` zöld, és mindhárom a `prompts/plugins/` fát is méri; a `RETIRED` új sorai (P7) a
  söprést gépivé teszik; a 9. szakasz minden sora átvezetve; a megszűnt fogalmak (`sonar-gate.py`,
  `sonar_common.py stop-local`, `--fail-on`, „a Sonar és a kódreview is átment”) a `docs/` és a `prompts/` fában nincsenek
  (a `L27-D8` kivételein kívül).
- **E7 — A kör tesztje.** `python3 tests/run-framework-test.py --auto --plan
  improvements/improvement-cycles/improve-list27.md` zöld, a végigfutással (`type: e2e`); a Naplóba az
  azonosító, a költség, az idő és az ismételt lépések.

### 6.1 Tesztelés

A kör script-, telepítő- és prompt-változás: új modul (`plugin_loader.py`), a `static-checks.py` új ága, a
Sonar-logika áthelyezése, a telepítő új lépése, és a `00`/`07` promptjainak érdemi átírása. A tokenmentes
rétegek ezt nagyrészt fedik: a T0 a telepítési mátrixot (a `plugins/` fa minden kombinációban), a scriptek
ágait (a betöltő, a szerződés, a Sonar-esetek, a `frissítés`) és a referencia-jegyzéket; a T1/T1′ a
telepítők ágait (új kapcsoló nincs, de a fa változik). **A terv `e2e`** (`Q1`, a Felhasználó, 2026-11-23: „(b), legyen e2e”): a végigfutás projektje egy
zöld próba-plugint kap (`.alespec-plugins/command/fake-analyzer/`, mindig `PASS`; `Q8`), a `00` válasza
`Kódelemző: fake-analyzer`. Így a végigfutás a `00` új kódelemző-kérdését (egy projekt-plugin bekötésével), a
`## Kódelemzés` szakaszt és a `07` új statikus lépését (egy `static-checks.py`-hívás valódi `result.json`-nal,
a `--teardown`) egy valódi ciklusban, modellel méri — második beültetett hiba nélkül. **A `result.json` szerinti
javító-útválasztást a T0 méri** (`L27-D15` szerződés-esetei), a végigfutás nem (a `07` beültetett hibája
egységteszt-bukás, ma is az `as-implement-fixer`-é).

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list27.md`
kimenete (2026-11-23, a `Q1` után):

```
Keret-teszt — típus: e2e; terv: improvements/improvement-cycles/improve-list27.md (type: e2e)
  rétegek: T0; T1; T1′; végigfutás (E2E)
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 825; becsült idő: 17.8 perc
  végigfutás: hu-hu · modell: haiku, effort: low (a subagentek is) · keret: 2.00 USD a teljes futásra + 1.00 USD a lépés-ismétlésekre
    1. fő lánc: 00-project-setup → run-tests → 01-add-cycles → 02-write-spec → 03a-write-code-plan → 03b-write-test-plan → 04-write-tasks → 05-analyze → 06-implement → 07-validate → 08-doc-sync → 09-merge-deploy-test
    ág `pr` (a `08-doc-sync` után): 09a-create-pr → 09b-merge
    ág `qf` (a `00-project-setup` után): quick-flow → validate-quick-flow
    ág `sc` (a `00-project-setup` után): small-change
    ág `sc-size` (a `00-project-setup` után): small-change.size
```

Felmentett `skip` nincs.

```framework-test
type: e2e
skip_exemptions: []
```

A `type: e2e` a Felhasználó kérésére (`Q1`): a végigfutás legfeljebb 2 USD, egy lépés ismétlésére további
legfeljebb 1 USD, ~20 perc.

## 7. Napló

- 2026-11-23 — felvétel a `improvements/brainstorm/16-plugin-egyszerusites.md`-ből (lezárva); a tények
  újramérve a `main` `104a0e4`-en (két mérő ágens: scriptek/CI/telepítő/tesztek; promptok/dokumentáció);
  sorszám `next-number` → 27, a Felhasználó: fő sorszám. A `tmp/plugin-example/` gitignore-olt — a váz
  döntései a listába kerültek (`L27-D1`–`D5`). Nyitott: `Q1`, `Q2`.
- 2026-11-23 — `Q1` lezárva: „(b), legyen e2e” → 6.1 `type: e2e`, `L27-D15` (a végigfutás válaszai és
  ellenőrzései), P4, E7. A `--auto --dry-run` újra: rétegek T0, T1, T1′, végigfutás (E2E, `hu-hu`, Haiku,
  2 + 1 USD); 825 eset, becsült idő 17,8 perc; a fő lánc `00` → … → `09-merge-deploy-test`, ágak `pr`, `qf`,
  `sc`, `sc-size` — a `07-validate` és a `validate-quick-flow` is benne.
- 2026-11-23 — `Q2` lezárva: „Megszűnik” — az `as-test-runner` régi Sonar-útja kikerül, a plugin `exit 2`-je
  STOP + ember → `L27-D13`, P5, 9. Nyitott kérdés nincs; a specifikáció validálásra kész.
- 2026-11-23 — validálás, 1. kör (`improve-list27-validation.md`): 26 lelet — 19 javítható (átvezetve: a
  hookok sorrendje, a `verdict` kód-megfeleltetése és a finding-`id`, a `--round-dir`, a forrásfa-keresés, a
  nyelv-szelekció, a repó-kapuk a `prompts/plugins/`-ra, `VALIDATE_DENY`, `RETIRED`, `E4`/`D14`, a doksi-sorok, a
  mért számok, a 6.1 kimenete, a csomag-besorolás, „kampó” → „hook”), 7 döntés → `Q3`–`Q9`, lezárva. A döntések
  érdemben változtattak (T05, mappa, végigfutás) → 2. validálási kör.
- 2026-11-23 — validálás, 2. kör: 13 lelet — 12 javítható (átvezetve: a `.alespec-hooks/` kivételt kimondó
  szövegek a `.alespec-plugins/`-zal, a formátum-jelölő 6 a doksiban és a T0-ban, a `Q4` doksi- és teszt-sorai,
  a T-tábla számozása, a végigfutás próba-pluginjának helye és válaszlapjai, a `D12` általános plugin-bekötése,
  a `Q7` próbái, az `E1` `.alespec-plugins/`-esetei, a `--fail-on` söprése és kulcsai, az `AS_RUN` forrása,
  három sorszám, a 6.1 szó szerinti kimenete, apró maradványok), 1 döntés → `Q10`, lezárva. A `Q10` egy szűk,
  telepítő-oldali kiegészítés, más döntést nem érint — 3. kör nem kell.
- 2026-11-23 — végrehajtás, a P1 előtt: a mai Sonar-esetek (`sonar-common/*`, `static-checks/ci-remote`,
  `static-checks/sonar-targets`, `sonar-gate/ci-modes`, `ci-run-review-merge/ce-pre-sonar`, `cycle-ids/priority-tag`,
  `cycle-renumber/insert-twice`, `phase-commit/secret-exception`, `roadmap-close/subcycle-*`,
  `sonar_common/subcycle-folder`) lefuttatva, mind a 14 zöld; a kimenetük (minden script-hívás kódja és szövege)
  rögzítve a végrehajtó gép scratchpadjében — ehhez mér az `E2`.
- 2026-11-23 — **P1 kész** (a plugin-váz): új `prompts/scripts/plugin_loader.py` (a két hely, a `plugin.json`
  ellenőrzése, a hookok futtatása az `AS_*` környezettel, a `result.json` írása és ellenőrzése, a beépített ítéletek
  — a SARIF-olvasás a `static-checks.py`-ból ide költözött —, `cycle_token`, `run_kind`; CLI: `list`, `show`,
  `text`); a `static-checks.py` `plugin: <név>` ága (`check` → `command` → `setup` → parancs → `verdict`), minden
  sor `result.json`-t ír (a beépített ítéletek is), a számláló-sorok a blokkoló tételek `id`-jéből; `--check
  [--ci|--local]`, `--teardown`, `--forget-cycle`, `--local`, a `--round-dir` csak a futtató módban kötelező;
  `.alespec-plugins/` a `PROJECT_OWNED`-ban, a `VALIDATE_DENY`-ban és a `PROJECT_KEPT`-ben, a docstringek
  (`framework_files.py`, `review-diff.py`, `pr-round.py`); a repó kapui a `prompts/plugins/` fára
  (`product-text-check.py` `TREES`, `lang-parity-check.py` új 11.14-e, `docs-tree-check.py` DG10 a
  `…/scripts/plugins/<fajta>/<név>/hooks/<x>.py` alakra); 55 új `ui` kulcs mindkét nyelven. **A végrehajtás
  pontosításai:** (1) a `sonar-gate` cella átmeneti elfogadása a P2-be került — a P1-ben a Sonar-plugin még nem
  létezik, ezért a régi Sonar-út a P1-ben érintetlen (a Sonar-esetek így zöldek maradtak); (2) a kör mappájában a
  plugin mappája a **sor** nevéből képződik (`plugins/<sor>/result.json`; a próba-pluginnál és a Sonarnál a sor neve
  = a plugin neve), mert egy plugin több sorba is köthető; (3) a plugin `builtin:sarif` ítéletéhez a `plugin.json`
  egy `sarif` mezőt kap (`file`, `threshold`) — a `D3` táblája ezt nem mondta, a beépített ítélet enélkül nem tudná,
  melyik fájlt olvassa; (4) a pluginok `check` hookja minden sor futtatása előtt fut, és a `2` / `4` kódja semmit
  nem futtat (a mai Sonar-előellenőrzés viselkedése); (5) a dokumentáció-sorok (9.) a P7-ben — a csomag-tábla a
  dokumentációt a P7-re osztja; a csomagok a kapuk által megkövetelt doksi-javítást viszik. T0: új
  `plugin-loader/errors` (ismeretlen és nem támogatott fajta, `kind`/`name` ≠ mappa, ütközés két fajta-mappa között
  — a beépítettel való ütközés a P2-ben, amikor a `sonar` megvan —, hiányzó plugin és hook, rossz fázis, `builtin:`
  rossz helyen, `sarif` mező nélkül), `static-checks/plugin-contract` (PASS, FAIL, review-javító, küszöb, ENV,
  SKIPPED a `check`-ből és a `verdict`-ből, érvénytelen és hiányzó `result.json`, a hook környezete, a `command`
  hook), `static-checks/plugin-builtin-verdicts`, `static-checks/plugin-modes`, `framework-files/alespec-plugins`
  (`review-diff.py` + `VALIDATE_DENY`). A próbák: `lang-parity-check.py` default és `--strict` zöld,
  `product-text-check.py` 368 fájl 0 találat, `docs-tree-check.py` zöld; a referencia-jegyzék `--accept`-tel
  elfogadva (144 kombináció változott: mindegyikben az új `plugin_loader.py`); a teljes T0 (`--type auto --level 0`)
  469 pass, 0 fail.
- 2026-11-23 — **P2 kész** (a Sonar-plugin): `prompts/plugins/command/sonar/` — `plugin.json` (`phases:
  ["validate"]`, `analyzer: true`, `items.fixer: as-implement-fixer`, `settings`), `hooks/sonar_common.py` (a régi
  modul `git mv`-vel, a két értékkészlet a `doc_parsers.py`-ból ide; `hook_context`; a kézi CLI marad), `check.py`,
  `command.py`, `setup.py`, `verdict.py` (a régi `sonar-gate.py` `git mv`-vel, a `--fail-on` nélkül — `Q5`),
  `teardown.py`, `forget-cycle.py`; a `prompts/scripts/sonar_common.py` és `sonar-gate.py` megszűnt; a
  `static-checks.py` régi Sonar-ága megszűnt, a `sonar-gate` cella figyelmeztetéssel `plugin: sonar` (a P1-ből ide
  került átmenet); a `doc_parsers.py`-ból a `SONAR_*`, a két `BOUND_FIELDS`-sor és az `UNDECIDED_FIELDS` Sonar-sora
  kikerült (`Q4`: a CI-mező `undecided`-je `--ci` alatt `exit 2`, helyben figyelmeztetés, a hibaszöveg a
  `/as-project-setup sonar`-t adja); a `roadmap-close.py` és a `cycle-renumber.py` a `static-checks.py
  --forget-cycle`-t hívja (`roadmap-close.forget_cycle`; a `--teardown` / `--forget-cycle` tábla nélkül csendben
  `0`). **Előrehozva, mert a régi scriptek itt szűnnek meg** (a T0 a telepített promptok script-hivatkozásait méri,
  a CI a jelenlétüket): a `validate-steps.md` 2/a lépése (hu + en: egy `static-checks.py`-hívás, a `result.json`
  tételei, a küszöb-tétel általános szabálya, a `--teardown`; a `as-test-runner`-nek szóló Sonar-utasítás kikerült
  — `Q2`), a `00` 4.b lezáró kapuja (`static-checks.py --check`) és a `lang/*/00-project-setup.md` két
  `sonar_common.py`-hívásának útja (a plugin útja), a CI `ce_pre`-je (`static-checks.py --check --ci|--local`, a PR
  adatai előtte exportálva — `L27-D14`) és a CI jelenlét-listája (`plugin_loader.py` a két régi helyett —
  `L27-D10`), a `docs/{hu,en}/centralized-ci.md` egy `sonar_common.py`-példája (a DG10 kérte). Az `E2`
  megfeleltetése (a régi `sonar-gate.py` → a `verdict` hook; a régi `static-checks.py` Sonar-sora → a plugin sora):

  | régi | új |
  |---|---|
  | `sonar-gate.py` `0` (QG OK) | `verdict` `0`, `result.json` `PASS` |
  | `sonar-gate.py` `1` (blokkoló találat) | `FAIL`, tételenként `Sonar: <szabály> <fájl>:<sor> (<SEVERITY>)`; a bukott feltétel nem blokkoló küszöb-tétel mellette |
  | `sonar-gate.py` `3` (QG1) | `FAIL`, `Sonar QG: <feltétel>` tétel, `threshold: true`, blokkoló |
  | `sonar-gate.py` `0` + `VERDICT: SKIPPED` | `10` (SKIPPED); a `static-checks.py` sora „sonar: nem fut — <mező>: none”, a régi „sonar: kihagyva (<mező>: none)” helyett |
  | `sonar-gate.py` `2` (hiányzó adat, cím, kulcs, token, ciklus, PR) | `2` |
  | `sonar-gate.py` `2` (API-hiba, elérhetetlen API) | `4` (ENV) |
  | `static-checks.py` Sonar-sor: elindult (`0`) | a sor ítélete a Quality Gate-é (a scanner + a kapu egy hívásban) |
  | `static-checks.py` Sonar-sor: a scanner nem nulla (`4`) | `verdict` `4`, a sor ENV, `exit 4` |

  A szöveg-változások mind a helyváltozás következményei (a SKIPPED sor alakja a `D5` általános sora; a
  `Q4` hibaszövege a `/as-project-setup sonar`-t adja). T0: a Sonar-esetek az új utakon (`sonar-common/*` a
  plugin CLI-jén; `static-checks/ci-remote` és `sonar-targets` a teljes plugin-úton, ál-Sonarral — a régi út a
  scannert indította csak, az új a kaput is futtatja; `sonar-plugin/verdict-ci-modes` a régi `sonar-gate/ci-modes`
  helyén; új `sonar-plugin/verdicts` — blokkoló találat, QG1, API-hiba, a scanner bukása — és
  `sonar-plugin/q4-undecided`; `plugin-loader/errors` + ütközés a beépített `sonar`-ral; a `sonar_common/subcycle-
  folder`, a `cycle-ids/priority-tag` és a `cycle-renumber/insert-twice` a plugin útján — az utóbbi projektje a
  `plugin: sonar` sort is kapta, mert a kulcstörlés a bekötött pluginokon át fut). Hiba a próbában: a `forget-cycle`
  hook a kapott tokent újra tokenizálta (a `-priority` elveszett) — javítva. A `static_text` (a script-üzenetek
  kapuja) a plugin hookjait is méri. A próbák: `lang-parity-check.py` default és `--strict`, `product-text-check.py`
  (374 fájl, 0), `docs-tree-check.py` zöld; a referencia-jegyzék `--accept` (a két régi script kiesett); a teljes
  T0 464 pass, **7 fail — mind a CI-belépő telepített projekten** (`ce-pre-sonar`, `no-merge`, `gitlab-*`,
  `local-provider`, `github-compare`): a telepítésben még nincs `plugins/` fa, a `sonar` plugin nem tölthető be —
  ezt a P3 telepítője hozza, a 8.2 szerint a közbülső megállópont a P3 vége.
- 2026-11-23 — **P3 kész** (a telepítő): az `install-helper.py` új `copy_plugins` lépése (a `copy_helper_scripts`-ből,
  minden platformon) a `prompts/plugins/` fát rekurzívan a `<platform-scripts-mappa>/plugins/` alá írja
  `write_tracked`-dal (sha256 a nyilvántartásban; a már nem szállított fájl frissítéskor törlődik), a hookok
  futtathatók; a `lang/<nyelv>/` alól a projekt nyelve, a `fix-guide.md`-ből a prompt nyelve települ, a
  token-cserével (`<sec:…>`, `<field:…>`, `<doc:…>`, `<platform-scripts-mappa>`, a Python-hívás előtagja); a
  `plugin_loader.text_path` a prompt nyelvén települő szöveget (`fix_guide`) tartalék-figyelmeztetés nélkül
  találja meg. A `.alespec-plugins/` README-je (`Q10`): új `prompts/lang/{hu,en}/plugins-readme.md`, az
  `ALESPEC_READMES` és a `FIXED_FRAMEWORK_PATHS` sora — csak a meglévő mappába, a mappát nem hozza létre. A CI
  jelenlét-listája a P2-ben került át. T0: a telepítés-ellenőrzés (`check_install`, mind a 144 kombináció) a
  `plugins/` fát is méri (minden forrás-plugin ott van, a hookok futtathatók, a `lang/` csak a választott nyelvé,
  kibontatlan token nélkül); új `install-helper/plugins-upgrade` (a plugin a scriptek mellett; a régi telepítés
  nyilvántartott `sonar_common.py` / `sonar-gate.py`-ja frissítéskor eltávolítva; a `.alespec-plugins/` README-je
  csak a meglévő mappában, nyilvántartva). A script-hívás mérés (`tests/script_calls.py`) a hookokat is hívja; a két
  alapvonal (`baseline-hu-hu.txt`, `baseline-en-hu.txt`) újra felvéve — a mérés nem része a T0-nak, és a régi
  alapvonal a korábbi körök változásait (pl. a `conventions-check.py`, a `cycle-open.py` mai kapcsolói) sem
  tartalmazta. A próbák: `lang-parity-check.py` default és `--strict`, `product-text-check.py`,
  `docs-tree-check.py` zöld; a referencia-jegyzék `--accept` (144: a `plugins/` fa); a teljes tokenmentes készlet
  (`--type auto`, `tests/results/20261123T112040Z-auto`): 788 pass, 24 fail — mind a `T1/selftest/*/copilot`, mert a
  munkamenet `PATH`-jában nem volt az nvm `bin` mappája (a `copilot` CLI a gépen megvan); a T1 ugyanazzal a
  `PATH`-tal az nvm `bin`-nel újrafuttatva 239 pass, 0 fail (`20261123T112831Z-dev`). **A közbülső megállópont (8.2)
  zöld:** a P2 7 CI-belépő esete (`ce-pre-sonar`, `no-merge`, `gitlab-*`, `local-provider`, `github-compare`) a
  telepített `plugins/` fával zöld; a Sonar-esetek az új utakon (`E2`), a telepítés minden kombinációban (`E3`).
- 2026-11-23 — **P4 kész** (a `00` és a `conventions.md`): új szakasz és mező a nyelvi táblában (`cv_code_analysis`
  „Kódelemzés” / „Code analysis”, `f_code_analyzer` „Kódelemző” / „Code analyzer”); `CONVENTIONS_FORMAT = 6`; a
  `conventions-check.py values` a `Kódelemző` mezőt is méri (a sor léte, a `validate` fázis, `plugin: <név>`
  kódelemző pluginnal vagy `sarif: …`; a kilépő kódos sor, a nem-kódelemző plugin, az üres `none`-indok, az
  `undecided` és a hiányzó szakasz hiba, a `/as-project-setup code-analysis` paranccsal); **új alparancs: `conventions-check.py
  upgrade [--json] [--apply] [--analyzer]`** — a `6`-os formátum tételei (a `sonar-gate` cella → `plugin: sonar`; az új
  szakasz a `L27-D11` szabályával — a Sonar sora, ha bármelyik Sonar-mező nem `none` / `n/a`, az `undecided` is,
  különben `none — <a régi indok>`; a jelölő `6`, csak `5`-ös fájlon). *A lista ezt a scriptet nem nevezte meg — a
  `frissítés` 6-os tételeit (`E5`, `L27-D15` „a frissítés 6-os formátuma … három esettel”) tokenmentesen csak egy
  script mérheti, a `00` a tételeit ebből teszi a táblába (a „többi literál” tétel mintájára).* A Sonar-plugin két
  nyelvi fájlja (hu + en): `lang/<L>/setup-interview.md` (a régi `#sonar-interju`, `#sonar-ci-kerdes`,
  `#sonar-ci-remote-teendo` és a `00` Sonar-szabályai — `Q4`: a CI-kérdés a pluginé, csak `SDD mode: centralized`
  mellett) és `lang/<L>/conventions-section.md` (a régi `## Sonar minőségellenőrzés` sablon, a plugin útjaival);
  a `plugin.json` `texts` mezője. A `00` sablonja (`lang/{hu,en}/00-project-setup.md`): jelölő `6`, a Sonar-szakasz és
  a három Sonar-horgony kikerült, a statikus tábla példasora `plugin: <név>`, új `## Kódelemzés` szakasz, új
  `#kodelemzo-kerdes` horgony; a `00` skill (hu + en): a mag 5. témája „kódelemzés” (a felajánlás a
  `plugin_loader.py list`-ből, a plugin interjúja a `plugin_loader.py text <név> setup_interview`-ból, a
  szakasz-sablon a `conventions_section`-ből, SARIF-eszköz plugin nélkül, `none — <indok>`), a T05 sora és bekezdése
  kikerült (a T06–T14 sorszáma marad), a szakasz-szavak (`code-analysis` / `kódelemzés`, `review-and-merge` = T03–T04),
  a `frissítés` 6-os tétele, a próbák és a lezárás (4.d — a `Kódelemző`; a mag listája). A végigfutás:
  `tests/fixture/.alespec-plugins/command/fake-analyzer/` (mindig `PASS`), a `00` válaszlapjai (hu + en: a
  kódelemző, a statikus sor, a T05 kikerült), a `00` ellenőrzése (jelölő `6`, a `## Kódelemzés`, a mező, a statikus
  sor, `static-checks.py --check`) és a `07`-é (a kör `plugins/fake-analyzer/result.json`-ja `PASS`; a `cmd`
  ellenőrzés a `{cycle}`-t is kitölti); a `tests/t0-data/after-03b-hu/conventions.md` a `conventions-check.py upgrade
  --apply`-jal `6`-os (`Kódelemző: none — …`). T0: a `MARKER` és az `ISSUE_CONV` jelölője `6`, a minta-`conventions.md`
  `## Kódelemzés` szakaszt kapott; új `conventions-check/code-analyzer` (a `L27-D15` „a mag” esetei) és
  `conventions-check/upgrade-6` (a három eset + az `undecided`, utána a `values` zöld és a második futás üres; az
  5-ös fájl a belépőn megáll, a 6-os nem); a `main-ahead-check/format-only` az 5-öt is régi jelölőnek veszi. A próbák:
  `lang-parity-check.py` default és `--strict` (a pluginokban 2 fájlpár), `product-text-check.py` (380 fájl, 0),
  `docs-tree-check.py` zöld; a referencia-jegyzék `--accept` (144: a `00` szövege és a plugin nyelvi fájljai); a
  teljes T0 474 pass, 0 fail. A végigfutás a kör zárásakor (`E7`).
- 2026-11-23 — **P5 kész** (a validálási promptok, az ágensek, a DoD, a többi skill — hu + en): a `validate-steps.md`
  (a 2/a a P2-ben; most a gyors kör plugin-szabálya — `--only <sor>` —, az összevonás a tétel javítójával, a review-kapu
  és a DoD: „minden teszt, a kódelemző (ha nem `none`) és a kódreview”, a riport „kódelemzés: nincs (kimondva: …)” /
  „nem futott — …” sora; a `.alespec-plugins/` kivétel), a `validate-loop.md` (a kör elemei, a VD5 2. és 7. esete, a
  VD3, a szerződés-őr, a munkalista, **az útválasztás a tétel `javító:` mezőjéből** — a plugin tételéé a
  `result.json` `fixer`-e, a `none` nem javítható —, a VD10, a javítók táblája a tétel `evidence`-ével és a plugin
  javítási útmutatójával: `plugin_loader.py text <plugin> fix_guide`), a `validate-round.md`, a `fix-mode-implement.md`
  (+ `.alespec-plugins/**` a hook mellett), a `review-checklist.md`, a `write-boundary.md`,
  `quality-check-plan-code.md`, `quality-check-tasks.md`, `conventions-change.md` (a kapu-tábla sora); a skillek:
  `07-validate` és `validate-quick-flow` (a frontmatter `sonar-gate.py` sora kikerült, az útválasztás, a PASS
  feltétele), `06`, `03a`, `03b`, `05`, `08`, `09`, `09b`, `quick-flow` (a telepített méret 440 / 442 sor),
  `help`, `add-cycle-before-current`; az ágensek: az `as-test-runner` Sonar-útja megszűnt (`Q2`: a frontmatter, a
  bemenet, a TR4-tábla, a 3. pont — „a statikus ellenőrzéseket és a kódelemzőt nem te futtatod” —, a „SOHA” lista
  és a jelentés Sonar-blokkja), az `as-implement-fixer` (a bizonyíték a tétel `evidence`-éből, az útmutatót a hívó
  adja), az `as-review-fixer`, az `as-reviewer`; `lang/*`: a `07-validate.md` lépés-táblájának mintája (a régi
  `sonar-gate.py` sor kikerült, a sorszámok igazítva), a `secrets-readme.md`, az `env-readme.md`, a
  `descriptions.json` négy leírása (≤ 150 karakter), a `conventions-redirect.md` (`code-analysis`), a
  `quality-check-plan.md`, a `manual-test-plan.md`; új `prompts/plugins/command/sonar/lang/{hu,en}/fix-guide.md` (a
  találat-tétel, a küszöb-tétel két útja, a súlyossági szűrés, a riport mint bizonyíték), a `plugin.json`
  `texts.fix_guide`. A megmaradt Sonar-említések a `L27-D8` kivételei vagy „például a Sonar” jellegűek (a záró söprés
  a P7-ben, soronként). A próbák: `lang-parity-check.py` default és `--strict` (a pluginokban 3 fájlpár),
  `product-text-check.py` (380, 0), `docs-tree-check.py` zöld; a quick-flow 440 / 442 sor; a referencia-jegyzék
  `--accept` (144); a teljes T0 474 pass, 0 fail.
- 2026-11-23 — **P6 kész** (a CI): a `ce_pre` a P2-ben állt át (`static-checks.py --check --ci|--local`, a PR adatai
  előtte exportálva); most a `ci-run-review-merge.sh` fejléce és megjegyzései (a `CE-PRE` leírása a bekötött
  pluginokkal; a `SONAR_*` sorok a Sonar-plugin változóiként, „ha a kódelemző a Sonar”; az `AS_SONAR_SCOPE` a pluginok
  `AS_RUN`-jának forrása) — a viselkedés nem változott; a minták (`github-pr-round*.example.yml`,
  `gitlab-pr-round.example.yml`: a `SONAR_*` sorok megjegyzése „a Sonar-plugin változói — csak ha a kódelemző a
  Sonar”, a futtatókép „a kódelemző scannere”), a README-k (`github/`, `gitlab/`, a közös: a tábla feltétele és a
  titkok mondata, hu + en; az `azure-devops/` README nem említ Sonart, mérve). A próbák: a CI-belépő T0-esetei
  (`ci-run-review-merge/*`, `ci-run-skill/*`, `ci-status/*`) zöldek; `product-text-check.py` (382, 0),
  `docs-tree-check.py` (a DG10 a minták hívásait is méri) zöld; a referencia-jegyzék `--accept` (a centralizált
  kombinációk `.ci/` fájlja); a teljes T0 474 pass, 0 fail.
- 2026-11-23 — **P7 kész** (dokumentáció, meta-prompt, `ale-spec-directory-structure.md`, söprés): a 9. szakasz minden sora
  átvezetve, mindkét nyelven — új `docs/{hu,en}/plugins.md` (a fajták, a két hely, a `plugin.json` mezői, a hookok, a
  környezet és a kilépő kódok, a `result.json`, a bekötés, a beépített Sonar-plugin röviden, egy teljes projekt-plugin
  példa — `ruff` —, amelynek `result.json`-ja a `plugin_loader.read_result`-on, `plugin.json`-ja a `plugin_loader.py
  show`-n átment), az oldalindex és a nyitólapok „Documentation” tartalomjegyzéke (a nyitólapok 320 sorosak; a
  telepített Python-fájlok elavult számát — már a kör előtt elavult — a mai készletre javították: 40 script + 8 modul),
  `quality-gates.md` (új „Kódelemzés” szakasz, „A Sonar mint beépített plugin” alszakasz a megfeleltetéssel, a
  `--fail-on` mondata kikerült, a 6-os jelölő), `centralized-ci.md` (a Sonar-változók a Sonar-plugin változóiként, a
  Mermaid-csomópont és az előellenőrzés `static-checks.py --check --ci`, a futtatási példák jelölője `6`, a kimeneti
  részletek egy valódi `--check` futásból), `self-healing-loops.md`, `full-flow.md`, `conventions.md`,
  `process-diagram.md`, `skills-and-agents.md`, `alespec-sdlc.md`, `cycle-artifacts.md`, `upgrade.md` (a 6-os formátum,
  a `frissítés` minden projektben, a `conventions-check.py upgrade`), `troubleshooting.md` (a `QG1` a Sonar-plugin
  fogalma; új sorok: nem támogatott fajta, névütközés, érvénytelen `result.json`; a `.alespec-plugins/` kivétel),
  `installation.md`, `existing-project.md`, `model-selection.md`; az `examples/` a P6-ban. A doksi-oldalakat három
  párhuzamos ágens írta a kör listája és egy tény-összefoglaló alapján, diszjunkt fájlokon; a munkájukat a kapukkal és
  greppel ellenőriztem. `ale-spec-directory-structure.md`: az `00`, `07`, az ágensek sorai, a `doc_parsers.py`
  (`CONVENTIONS_FORMAT = 6`), a `framework_files.py` és a `write-scope-check.py` (`.alespec-plugins/`), a
  `static-checks.py` sora újraírva, új `plugin_loader.py` sor, a `sonar_common.py` és a `sonar-gate.py` sora kikerült,
  a `roadmap-close.py` / `cycle-renumber.py` (`--forget-cycle`), új `### 1.6.b prompts/plugins/` alszakasz, a 2.1 (a
  telepített `plugins/` fa), a 2.2 (a `.alespec-plugins/` a fában és a táblában), a kör mappája
  (`plugins/<sor>/result.json`), a §3 (`.alespec-plugins/**` követett). A meta-prompt: a 07 leírása, a `00`-sor, az
  ágensek, a `prompts/` fa, a script-tábla (új `plugin_loader.py` sor, a két Sonar-sor kikerült, `list27`-jegyzetek a
  `static-checks.py`, `write-scope-check.py`, `conventions-check.py`, `cycle-renumber.py`, `framework_files.py`, a CI-belépő,
  a `roadmap-close.py`, a `doc_parsers.py`, a `secrets_env.py` sorában), a repó-karbantartó eszközök, a
  `validate-steps.md` sora, a 7/d és a 10. elv; a „A promptok aktuális állapota” záró bekezdése. **A söprés gépi:** a
  `product-text-check.py` új `PT13` szabálya a teljes termék-szövegen (a `sonar-gate.py`, a scriptek közvetlen
  `sonar_common.py`-ja, az `as-test-runner` „Sonar: kihagyva” utasítása, a `--fail-on`, a régi DoD-mondat), a
  `RETIRED`-ben ugyanezek a leírásokra — *a lista csak a `RETIRED`-et nevezte meg, az viszont csak a
  `descriptions.json`-t nézi; a söprés így lett gépi (`E6`)*; a kapu megtalálta és javítva: a `status-keys.json` három
  szövege (`dp_c054`, `sqc_c175`, az angol `sqc_doc`) és a `run-tests.py` egy megjegyzése; a kör 13 árvává vált `ui`
  kulcsa törölve (`ci_pre_no_sonar`, `cirm_120`, `cirm_125`, `crn_sonar_failed`, `sg_h159`–`161`, `sg_h_desc`,
  `sg_skipped_report`, `stc_c191`, `stc_skipped`, `stc_sonar_implement`, `stc_sonar_implement_tail`). A `sonar-gate` szó a
  termékben már csak az átmenet szabályaként áll (a régi cella `plugin: sonar`-nak számít — `static-checks.py`,
  `conventions-check.py upgrade`, a `stc_legacy_sonar_cell` szöveg, a doksi átmenet-mondatai). **Az `E4` söprése**
  (`grep -rn -i sonar` a `prompts/skills-*`, `shared-*`, `agents-*`, `lang/{hu,en}/*.md` és a `prompts/ci/` fán; minden
  sor hu + en párral): `03b` — a G7 lint (`L27-D8`); `06-implement` — „például `implement` fázisú `sonar` sor”;
  `add-cycle-before-current`, `08-doc-sync`, `conventions-change`, `validate-steps` (4: a `local` konténer, a
  küszöb-tétel, a `--teardown`, a beépített plugin) — „például a Sonar” jellegű utalás a beépített pluginra; `help`,
  `conventions-redirect` — a `sonar` szakasz-szó (a bekötött Sonar-plugin szakasza); `validate-loop` (3) — a `NOSONAR`
  minta (`L27-D8`), „például Sonar-szabály”, „például a Sonar” konfigja; `00-project-setup` skill (10) — a
  repó-felderítés `sonar-project.properties`-e, a Sonar-plugin szakasza, a 3-as és a 6-os formátum `frissítés`-tétele, a
  régi alak (`Sonar mode: central`), a 4.b; `lang/*/00-project-setup.md` (4) — a kódelemző-példák; `env-readme` (2) — a
  Sonar-plugin `sonar.env`-je és a `SONAR_PROJECT_KEY` kivétel (`L27-D8`, `secrets_env.py`); `secrets-readme` (2) — a
  token mint példa és a `SONAR_TOKEN` sora; `lang/*/07-validate.md` (1) — a minta-sor `sonar` kódelemzője;
  `ci-run-review-merge.sh` (17) — az `AS_SONAR_SCOPE` beállítása és fejléc-leírása, a fejléc `SONAR_*` sorai (a
  Sonar-plugin változói, `L27-D14`), a régi `AS_SONAR_SCAN_CMD` figyelmeztetése, megjegyzések a Sonar-pluginról. A
  próbák: `docs-tree-check.py` (46 oldal, 23 fájlpár) zöld, `product-text-check.py` (384 fájl, 0), `lang-parity-check.py`
  default és `--strict` zöld; a referencia-jegyzék `--accept` (144: a telepített `.alespec-docs/`); a teljes T0 474 pass,
  0 fail.
- 2026-11-23 — **A kör tesztje (`E7`) zöld:** `python3 tests/run-framework-test.py --auto --plan
  improvements/improvement-cycles/improve-list27.md`, tiszta munkafán (`aafbceb`) — `tests/results/20261123T120954Z-e2e`,
  típus `e2e`, rétegek T0 (474) + T1 (239) + T1′ (101) + végigfutás (21 eset, `hu-hu`, minden hívás
  `claude-haiku-5-5`): **835 pass, 0 fail, 0 skip**, 16,9 perc falióra. A végigfutás költsége **1,73 USD** (a 2,00 USD-s
  keretből; az ismétlési keretből 0,00), a lépések ideje összesen 20,3 perc; **ismételt lépés nincs**. A drága lépések: a
  `07-validate` 0,47 USD (a beültetett hiba javító hurka, a `fake-analyzer` próba-plugin a statikus lépésben — a kör
  `plugins/fake-analyzer/result.json`-ja `PASS`), a `05-analyze` 0,34, a `validate-quick-flow` 0,22, a `03b` 0,14, a `00`
  0,12 (a `## Kódelemzés`, a `Kódelemző: fake-analyzer` és a statikus sor `plugin: fake-analyzer`, a `static-checks.py
  --check` zöld). A futtatáshoz a munkamenet `PATH`-jába az nvm `bin` mappája került (a `copilot` CLI a T1 selftestjeihez).
- 2026-11-23 — **Végrehajtás kész.** P1–P7 és `E1`–`E7` pipálva; a beolvasztás és a kiadás-döntés (javaslat:
  `v4.0.0`, `L27-D16`) a `/asdev-merge-and-release`-é.
- 2026-11-25 — **Pótlás a Felhasználó kérésére, a beolvasztás előtt** (*„a sonar beállítási doksit ebben a körben
  kellene még hozzátenni. Arról is legyen egy md a docs alatt”*): a Sonar-plugin próbája egy meglévő projekten azt
  mutatta, hogy a beállítás tudnivalói (a módok, a cím, a kulcs és a token helye, a jelszó kérdése, a scanner
  nyelvenkénti beállítása, a lefedettség útja, az „új kód” és a `remote` mód első elemzésének üres kapuja) három
  oldalon szétszórva állnak. Új oldal: `docs/{hu,en}/sonar-plugin.md` („A Sonar-plugin beállítása”), az oldalindexben
  (`docs/{hu,en}/README.md`, `README.md`, `README-HU.md`), és link rá a `plugins.md` Sonar-szakaszából, a
  `quality-gates.md` „A Sonar mint beépített plugin” szakaszából és a `centralized-ci.md` „Sonar a központi CI-ben”
  szakaszából. Viselkedés nem változott. Próbák: `docs-tree-check.py` zöld (48 oldal), `lang-parity-check.py` default
  és `--strict` zöld, `product-text-check.py --check` zöld; T0: a 144 telepítési eset a telepített `.alespec-docs/`
  öt fájlja miatt tért el a referencia-jegyzéktől — szándékolt, `--level 0 --accept`, utána 474 pass. A kör tesztje
  ezért újra fut (`e2e`).
- 2026-11-25 — **A kör tesztje piros, a tesztkörnyezet hiánya miatt:** `tests/results/20261125T082856Z-e2e` — T0 474,
  T1 239, T1′ 101 zöld, a végigfutás a `00-project-setup`-on megállt (két kísérlet, 0,17 USD): „commitolatlan változás
  maradt: ?? .alespec-plugins/README.md”. A telepítő a fixture `.alespec-plugins/` mappájába a generált README-t írja
  (szándékolt, `Q10`); a végigfutás a keret generált fájljait a `tests/lib/e2e.py` `FRAMEWORK_DIRS` listájával zárja
  ki az ellenőrzésből, és ebből ez az egy hiányzott (P3 óta). A 11-23-i zöld futásban az ágens a fájlt a saját
  commitjába vette — ezért nem látszott. Javítás: a `.alespec-plugins/README.md` a listába, a `.alespec-issues/README.md`
  mellé. A termék nem változott; a kör tesztje újra fut.
- 2026-11-25 — **A kör tesztje (`E7`) újra zöld:** `python3 tests/run-framework-test.py --auto --plan
  improvements/improvement-cycles/improve-list27.md`, tiszta munkafán (`4252920`) — `tests/results/20261125T083731Z-e2e`,
  típus `e2e`, rétegek T0 (474) + T1 (239) + T1′ (101) + végigfutás (21 eset, `hu-hu`, `claude-haiku-5-5`): **835 pass,
  0 fail, 0 skip**, 15,5 perc falióra. A végigfutás költsége **1,64 USD** (a 2,00 USD-s keretből; az ismétlési keretből
  0,00), a lépések ideje összesen 18,6 perc; **ismételt lépés nincs**. A drága lépések: a `07-validate` 0,43, a
  `05-analyze` 0,38, a `validate-quick-flow` 0,20, a `03b` 0,13 USD.
- 2026-11-25 — **Végrehajtás kész (újra).** A Sonar-oldal pótlása és a végigfutás javítása után; a beolvasztás és a
  kiadás-döntés (javaslat: `v4.0.0`) a `/asdev-merge-and-release`-é.
- 2026-11-25 — **Javítás a Felhasználó próbája alapján, a beolvasztás előtt** (*„ezek a kérdések, nincs sonar
  plugin”*; *„most, a merge előtt javítsd”*): egy új projekt `/as-project-setup`-jában a kódelemző-kérdés opciói
  „Sonar local módban” · „Sonar remote” · SARIF voltak — az ágens a plugin beállító interjújának első kérdését (a mód)
  a kódelemző-kérdésbe vonta, és a „plugin” szó sehol nem látszott; a sablon ezt nem tiltotta kifejezetten. Javítás
  mindkét nyelven: a `lang/{hu,en}/00-project-setup.md` `kodelemzo-kerdes` horgonya soronként a telepített
  kódelemző pluginokat kínálja a nevükkel és leírásukkal (`sonar` — a keret beépített pluginja; a projekt pluginjai
  „a projekt saját pluginja” jelöléssel), a plugin beállító kérdései a választás után, külön jönnek; a
  `skills-{hu,en}/00-project-setup.md` kódelemzés-sora kimondja: „a kérdés a plugint választatja, nem a
  beállítását” (a plugin interjújának kérdései nem kerülnek az opciók közé; a beállítást is megadó választ
  elfogadja, csak a hiányzót kérdezi). Próbák: `lang-parity-check.py` default és `--strict`, `product-text-check.py
  --check`, `docs-tree-check.py` zöld; T0: a 144 telepítési eset a telepített `as-00-project-setup/SKILL.md` miatt
  tért el a referencia-jegyzéktől — szándékolt, `--level 0 --accept`, utána 474 pass. A kör tesztje újra fut.
- 2026-11-25 — **A kör tesztje: egy piros, majd zöld futás.** `tests/results/20261125T092821Z-e2e` (`e85c151`) piros:
  T0 474, T1 239, T1′ 101 zöld, a `00` zöld, a `05-analyze` két kísérletben is bukott (1,32 USD): „az első
  `### Iteráció` blokkban nincs `FAIL`” — az elemző a beültetett hibát az 1. iterációban megtalálta (két `Must fix`),
  a hurok javította, a 3. iteráció `PASS`; csak az 1. iteráció „Eredmény:” sora maradt ki (a haiku formai ingadozása,
  a `05` promptjai nem változtak, a korábbi két futásban zöld). Újrafuttatva, tiszta munkafán (`e85c151`):
  `tests/results/20261125T094434Z-e2e` — T0 (474) + T1 (239) + T1′ (101) + végigfutás (21 eset, `hu-hu`,
  `claude-haiku-5-5`): **835 pass, 0 fail, 0 skip**, 20,3 perc falióra; a végigfutás **1,81 USD** (a 2,00 USD-s
  keretből; ismétlés 0,00), a lépések ideje 23,5 perc, **ismételt lépés nincs**; a drága lépések: `07-validate` 0,51,
  `05-analyze` 0,37, `validate-quick-flow` 0,26, `03b` 0,15, `00` 0,12 USD.
- 2026-11-25 — **Végrehajtás kész (újra).** A beolvasztás és a kiadás-döntés (javaslat: `v4.0.0`) a
  `/asdev-merge-and-release`-é.
- 2026-11-25 — **Pótlás a Felhasználó próbája alapján, a beolvasztás előtt** (*„csak sonar path legyen meg”*): egy
  új projekt beállítása egy útvonal-előtag alatt futó SonarQube-bal (`http://<szerver>/sonar`) azt mutatta, hogy a
  beállító interjú csak a `SONAR_SCHEME` / `SONAR_HOST` / `SONAR_PORT` hármast ismeri — az ágens kerülőt választott
  (`SONAR_PORT=80/sonar`). A `SONAR_HOST_URL` (a fájlban is) ma is megadja a teljes címet, de minden módban felülír —
  egy `local` CI-módnál a keret konténere helyett a távoli szerverre küldene —, ezért nem ez a megoldás. Új,
  választható adat: **`SONAR_PATH`** a `.alespec-env/sonar.env`-ben (például `/sonar`, a perjelek normalizálva);
  csak `remote` módban számít: a cím `<séma>://<host>:<port><útvonal>` — a `{sonar_url}` és a Web API is ez alatt
  megy; a keret konténere (`local`) előtag nélkül fut. Változott: `sonar_common.py` `settings()`; a plugin
  `setup-interview.md` (a címnél az előtagot is kérdezi, a `SONAR_PATH`-ba írja, a portba és a hostba nem) és
  `conventions-section.md` (hu + en); a `docs/{hu,en}/sonar-plugin.md` (a beállítás-tábla, a cím-tábla, a
  hibaelhárítás). T0: új eset `static-checks/sonar-path-prefix` (az ál-Sonar `/sonar` előtag alatt fogad: a parancs
  címe és minden API-kérés az előtag alatt, `/sonar` és `sonar/` alakkal is; `local` módban az előtag nem számít);
  a referencia-jegyzék (a telepített `sonar_common.py`, a két nyelvi szöveg, a `.alespec-docs/sonar-plugin.md`)
  szándékoltan változott — `--level 0 --accept`, utána 475 pass. Kapuk: `lang-parity-check.py` default és
  `--strict`, `product-text-check.py --check`, `docs-tree-check.py` zöld. A kör tesztje újra fut.
- 2026-11-25 — **A kör tesztje (`E7`) zöld:** tiszta munkafán (`44e9e18`) — `tests/results/20261125T103915Z-e2e`,
  típus `e2e`, rétegek T0 (475) + T1 (239) + T1′ (101) + végigfutás (21 eset, `hu-hu`, `claude-haiku-5-5`): **836 pass,
  0 fail, 0 skip**, 19,4 perc falióra; a végigfutás **1,75 USD** (a 2,00 USD-s keretből; ismétlés 0,00), a lépések
  ideje 23,6 perc, **ismételt lépés nincs**; a drága lépések: `07-validate` 0,45, `05-analyze` 0,42,
  `validate-quick-flow` 0,27, `03b` 0,15 USD.
- 2026-11-25 — **Végrehajtás kész (újra).** A beolvasztás és a kiadás-döntés (javaslat: `v4.0.0`) a
  `/asdev-merge-and-release`-é.
- 2026-11-25 — **Pótlás a Felhasználó kérésére, a beolvasztás előtt** (*„ha nincs sonar port akkor mi van?”* —
  *„igen, legyen benne a merge előtt”*): `remote` módban a `SONAR_PORT` kötelező volt; hiányában a `--check` helyesen
  `SONAR_PORT`-ot nevezett meg, a sor kitöltése viszont mindig `SONAR_HOST`-ot (a `run_target` a `remote` ágon a
  hostot írta, bármelyik adat hiányzott). Javítás a `sonar_common.py`-ban: `remote` módban a hiányzó `SONAR_PORT` a
  sémából jön (`https` → 443, `http` → 80; `DEFAULT_PORTS`), így egy `https://<szerver>/sonar` alakú szerverhez a
  séma, a host és a `SONAR_PATH` elég; a hiányzó adat neve pontos (séma nélkül a `SONAR_SCHEME`, host nélkül a
  `SONAR_HOST` — a `--check` és a sor kitöltése ugyanazt mondja); `local` módban a port továbbra is kötelező. A
  plugin `setup-interview.md` és `conventions-section.md` (hu + en), a `docs/{hu,en}/sonar-plugin.md`,
  `quality-gates.md`, `centralized-ci.md` és `conventions.md` a port alapértékét kimondja. T0: új eset
  `static-checks/sonar-default-port` (443 előtaggal, 80, explicit 8443, a hiányzó séma, a hiányzó host, `local`
  port nélkül); a referencia-jegyzék szándékoltan változott — `--level 0 --accept`, utána 476 pass. Kapuk:
  `lang-parity-check.py` default és `--strict`, `product-text-check.py --check`, `docs-tree-check.py` zöld. A kör
  tesztje újra fut.
- 2026-11-25 — **A kör tesztje (`E7`) zöld:** tiszta munkafán (`881704e`) — `tests/results/20261125T112215Z-e2e`,
  típus `e2e`, rétegek T0 (476) + T1 (239) + T1′ (101) + végigfutás (21 eset, `hu-hu`, `claude-haiku-5-5`): **837 pass,
  0 fail, 0 skip**, 17,6 perc falióra; a végigfutás **1,88 USD** (a 2,00 USD-s keretből; ismétlés 0,00), a lépések
  ideje 20,9 perc, **ismételt lépés nincs**; a drága lépések: `07-validate` 0,56, `05-analyze` 0,35,
  `validate-quick-flow` 0,21, `03b` 0,15 USD.
- 2026-11-25 — **Végrehajtás kész (újra).** A beolvasztás és a kiadás-döntés (javaslat: `v4.0.0`) a
  `/asdev-merge-and-release`-é.
- 2026-11-25 — **Master merge kész.** `can-merge` zöld (`881704e`); `git merge --no-ff improve-list27` a `main`-be,
  ütközés nélkül. A `main` a kör indulása óta egy, a körtől független commitot kapott (`f16702f`, az `install.ps1`
  Python-próbája a Windows PowerShell 5.1-hez) — a kör az `install.ps1`-hez nem nyúlt.

## 8. Végrehajtási utasítás

1. Csak `Végrehajtásra kész` állapotból, validálás után, a Felhasználó jelére.
2. Sorrend: **P1 → P2 → P3** (a váz, a Sonar-plugin, a telepítő — ezek után a Sonar viselkedése a mai: az `E2`
   és az `E3` itt zöld, ez a közbülső megállópont), majd **P4 → P5 → P6 → P7**.
3. Csomagonként egy commit (`feat|fix|docs: improve-list27 Pk — <félmondat>`), a csomag doksi-sorai (9.)
   ugyanabban a commitban, mindkét nyelven; a `lang-parity-check.py` minden csomag után.
4. A P1 előtt a T0-ban rögzíteni a mai Sonar-esetek kimenetét (a P2 után ezekhez mér az `E2`).
5. Megállás: ha egy Sonar-eset a P2 után más kilépő kódot vagy üzenetet ad, és ez nem a helyváltozás
   következménye — STOP, kérdés a Felhasználónak (a cél a viselkedés-változás nélküli áthelyezés).
6. A záró commit előtt: `E1`–`E7`, `improvement-status.py --check`.

## 9. Dokumentáció

Mérés: `grep -rn -i 'sonar\|statikus ellenőrzés\|static check'`, a formátum-jelölőre
`grep -rn 'formátuma:\*\* 5\|format:\*\* 5\|formátuma: 5\|CONVENTIONS_FORMAT'`, a mappa-kivételre
`grep -rn 'alespec-hooks'` a `docs/hu`, `docs/en` fában, a nyitólapokon,
az `ale-spec-directory-structure.md`-ben, a `framework-development.md`-ben és a meta-promptban (2026-11-23).

| oldal (hu + en) | szakasz | változás | döntés |
|---|---|---|---|
| **új:** `docs/{hu,en}/plugins.md` | — | a plugin-fogalom: a négy fajta (ebben a verzióban a `command`), a helyek, a `plugin.json`, a hookok, a `result.json`, egy projekt-plugin példája; a `docs/{hu,en}/README.md` oldalindexébe és a nyitólapok „Documentation” tartalomjegyzékébe (DG4) | D1–D5 |
| `quality-gates.md` | „Sonar minőségellenőrzés” (5–35), „Validációs riport” (51), „Reviewer agent” (101; „A diff, amit kap” 105, en 104: a `.alespec-plugins/` kivétel), „undecided” (29: a CI-kérdést a Sonar-plugin interjúja teszi fel, `D12`), „A terv kapui” (190; 196: `Konvenciók formátuma: 6`) | „Kódelemzés” szakasz (a `Kódelemző` mező, `none`), a Sonar mint beépített plugin alszakasz; QG1 a plugin útmutatójára; a `--fail-on` mondata (24) kikerül (`Q5`) | D6, D7, D13 |
| `centralized-ci.md` | a bevezető állapot-tábla (12), „Paraméterek és környezeti változók” (133), „Lépésről lépésre” (265; Mermaid 277, 291: `sonar_common.py effective-mode · ensure-local · check · reachable`), „Ki mit csinál a felálláskor” (579; 600: `run-tests · sonar-gate · report-gate`), „Titkok” (669), „Sonar a központi CI-ben” (715–734), „Futtatási példák” (788; 996–1027, a `.claude/scripts/sonar_common.py init-local` hívás 999), „Hibakezelés”, „Hibakeresés”; a futtatási példák `formátuma: 5` sora (829, 980; en 830, 981) → 6 | a Sonar-változók a Sonar-plugin beállításaiként; az előellenőrzés és a Mermaid-csomópontok a `static-checks.py --check --ci`-re; a futtatási példák `sonar_common.py` hívása a plugin útjára | D14 |
| `self-healing-loops.md` | „Az 07-validate önjavító hurok” (103, a `sonar-gate.py` sor és a Mermaid), „ciklusvég” (247), „közös konvenciók” (263) | a kódelemző, a `result.json` `fixer` mezője az útválasztásban | D5, D13 |
| `full-flow.md` | „Magas szintű összefoglalás” (Mermaid), „Tesztelési pontok”, „írási határa”, „Példa prompt-folyam” | „kódelemző” | D13 |
| `conventions.md` | a formátum-jelölő (9 → 6), a „Sonar minőségellenőrzés (kötelező szekció)” leírás (18), az `undecided` mezők (31: a `Sonar mode in CI` kikerül a mag-mezők közül; „a projekt magja — a `Kódelemző` és a statikus ellenőrzések listája”), a szakasz-szavak listája (33) és a többi említés | a `## Kódelemzés` kötelező, a `## Sonar` csak Sonar-pluginnal; a `plugin:` cella; a `/as-project-setup` szakasz-szavai: + `code-analysis` (`kódelemzés`) | D5, D6, D11, D12 |
| `process-diagram.md` | Mermaid 57, 59, 127, 137, 168 | „Tesztek & kódelemző”, a javító útválasztása | D13 |
| `skills-and-agents.md` | Skill-index (a `/as-project-setup` sora, 11), Agent-index, Frontmatter | a szakasz-szavak: + `code-analysis` (`kódelemzés`); az `as-test-runner` leírása Sonar nélkül (csak tesztek), a javítók leírása | D12, D13 |
| `alespec-sdlc.md`, `cycle-artifacts.md` | „Hol van kódreview…” (258); a kör mappája (37), `[validate-loop]` (311) | „kódelemző”; a kör mappájában `plugins/<név>/result.json` | D4, D13 |
| `upgrade.md` | (14) | a 6-os formátum, `/as-project-setup frissítés`, a `sonar-gate` cella átmenete | D11 |
| `troubleshooting.md` | szójegyzék `QG1` (84); 16 (a `.alespec-*` kivételek) | QG1 a Sonar-plugin fogalma; új bejegyzés: „plugin nem támogatott”, névütközés; a 16. sor: + `.alespec-plugins/` | D1, D2, D7 |
| `installation.md`, `docs/README.md` | 116; 124 (a `.alespec-*` README-k, `Q10`); 28 | a telepített `plugins/` fa; a 124. sor felsorolásában a `.alespec-plugins/` („ha már létezik”, mint a `.alespec-issues/`); az új oldal az oldalindexben | D10 |
| `model-selection.md` | 29 („tesztek/Sonar/E2E”) | az `as-test-runner` csak teszteket futtat | D13 |
| `existing-project.md` | a rövid beállítás leírása (9) | a repó-javaslatok között a kódelemző is | D12 |
| `lightweight-flow.md`, `concepts.md`, `quick-start.md` | 9, 74, 134, 152; 12; 141 | **nem érintett** (mérve: a statikus ellenőrzés általános említése, Sonar és kapcsoló nélkül) | — |
| `README.md`, `README-HU.md` | „Full SDLC” (107), „A deterministic machine” (164), „The process” (176), „Where we test” (237), „What this means in practice” (286), „Documentation” (294) | „kódelemző (pl. Sonar, pluginként cserélhető)”; az új oldal | D6 |
| `ale-spec-directory-structure.md` | 1.2, 1.3 (77: az `as-reviewer` `.alespec-*` kivétele + `.alespec-plugins/`), 1.6 (147: `CONVENTIONS_FORMAT = 6` — `6`: a `## Kódelemzés` és a `plugin:` cella; 156 `framework_files.py`, 164 `write-scope-check.py`: + `.alespec-plugins/`), 1.6 (scriptek: a megszűnő `sonar_*`), 1.6.a, 2.2, 2.3, §3 | új: `prompts/plugins/`, a telepített `plugins/`, a projekt `.alespec-plugins/`, a kör `plugins/<név>/` | D2, D7, D10 |
| `examples/CI-integration/` | README-k, `github-pr-round*.example.yml`, `gitlab-pr-round.example.yml` | a `SONAR_*` változók megjegyzése: „a Sonar-plugin (ha a kódelemző)” | D14 |
| `improvements/meta-improve-prompts.md` | „A workflow felépítése” (07), „A prompt fájlok”, „Determinisztikus … scriptek” (a `sonar-gate.py`, `sonar_common.py` sorok → plugin; a `write-scope-check.py` (155) és a `framework_files.py` (171) sora + `.alespec-plugins/`; a `doc_parsers.py` sora (192): `CONVENTIONS_FORMAT = 6`, az `UNDECIDED_FIELDS` Sonar-bejegyzése nélkül), „Közös blokkok”, „Tervezési elvek” (Sonar-példák), „A promptok aktuális állapota” | a plugin-váz leírása, a scriptek listája, a `list27` állapot-bekezdés | mind |
| `improvements/framework-development.md` | — | **nem érintett** (mérve: 0 Sonar-, 0 plugin-említés; a tesztelés módja nem változik) | — |
