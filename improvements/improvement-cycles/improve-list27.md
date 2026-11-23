# `list27` — A Sonar kiköltözik a magból: a keret első plugin-fajtája (`command`) és az általános kódelemző-pont

> **Állapot:** `Specifikáció alatt` (2026-11-23) — felvétel a brainstorm 16-ból; a kérdések lezárva, validálásra vár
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

1. **A plugin-váz** — a plugin egy mappa (`plugins/<fajta>/<név>/`), benne `plugin.json`, kampó-scriptek
   (`hooks/`), nyelvi szövegek (`lang/<nyelv>/`); a futás egységes eredménye a `result.json`. A négy fajta
   (`command`, `agent`, `skill`, `tool`) a sémában létezik; **ebben a körben csak a `command` működik**, a
   többit a betöltő érthető üzenettel utasítja el.
2. **A betöltő** két helyről olvas: a keret beépített pluginjai (a telepítő hozza) és a projekt saját
   pluginjai (`.alespec/plugins/command/<név>/`, kézzel bemásolva, commitolva). Névütközés = hiba.
3. **A Sonar a keret beépített `command` pluginja** — a `sonar_common.py` és a `sonar-gate.py` logikája a
   plugin kampói mögé kerül, **viselkedés-változás nélkül** (local/remote, ciklus/CI, alap-scan, QG1,
   `stop-local`, a ciklus-kulcsok törlése).
4. **A bekötés** a meglévő statikus táblában: a `Bukás` cella `plugin: <név>`; a `static-checks.py` a plugin
   kampóit hívja; a beépített ítéletek (kilépő kód, `sarif:`) is ugyanazt az eredmény-alakot adják.
5. **A mag Sonar-mentesen** — a `conventions.md` új, kötelező `## Kódelemzés` szakasza egy mezővel:
   `Kódelemző: <a statikus tábla sorának neve> | none — <ki, mikor, miért>`; a `## Sonar minőségellenőrzés`
   szakasz a plugin sablonjából jön, csak ha a Sonar be van kötve; a DoD, a validálási promptok, az ágensek és
   a `00` „a kódelemzőről” beszélnek; a javító ágenst a tétel `fixer` mezője választja.
6. **Átvezetés** — a `00` `frissítés` ága (6-os formátum); a régi `sonar-gate` cella átmenetileg
   figyelmeztetéssel elfogadott.
7. **CI** — a központi CI belépője a plugin ellenőrző kampóján át végzi a mai Sonar-előellenőrzést.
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

- `grep -rlic sonar` a teszt-eredmények, a körök, a brainstorm és a `tmp/` nélkül: **131 fájl, 1416 sor**
  (ugyanannyi, mint 2026-11-20-án). A `docs/`, a nyitólapok, az `ale-spec-directory-structure.md`, az
  `examples/` és a meta-prompt „plugin” szót egyszer sem tartalmaz (a fogalom-oldal nincs); a `prompts/`-ban
  csak a teszt-terv „egyedi komponens (plugin/SPI)” példája (`prompts/skills-hu/03b-write-test-plan.md:409`).
- A `hu` és az `en` fa soronként azonos darabszámú Sonar-említést hordoz (fájlonként mérve).

### 2.2 A scriptek

- **`static-checks.py`** (442 sor): a táblát saját kóddal olvassa (`parse_checks` 157–192, a szakasz a
  `sec("cv_static_checks")` fejléc, `SEP_RE` 98); a Sonar-sort a `"sonar-gate" in failure.lower()` jelöli
  (189). A `sonar_common`-ból 15 nevet importál (91–96). Sonar-ágak: `implement` fázisú sonar-sor → `exit 2`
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
  `cycle-renumber.py:397` (régi kulcsok törlése, 369–401, 418–419), a `tests/lib/t0scripts.py:2722,6822`;
  a CI-belépő CLI-ként hívja.
- **`sonar-gate.py`** (303 sor): kilépő kódok 0 (PASS vagy `VERDICT: SKIPPED`, 184–190), 1 (blokkoló
  finding, 287–297), 3 (`VERDICT: FAIL-THRESHOLD (QG1)`, 298–299), 2 (használati/API hiba); csak a
  `--out` riportot írja (`sonar-report.md`, 117–138); `failed-item` sort **nem** ír — a `Sonar QG: …`
  tétel-név csak a promptban él (`prompts/shared-hu/validate-steps.md:70`).
- **Más scriptek Sonar-része:** `doc_parsers.py` — `SONAR_MODES`/`SONAR_CI_VALUES`/`SONAR_LEGACY_MODES`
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

- Az `install.sh`/`install.ps1` csak az `install-helper.py`-t hívja (`install.sh:741,831`). A
  `copy_helper_scripts` (`install-helper.py:255–277`) a `prompts/scripts/*.py` és `*.sh` fájlokat másolja,
  **nem rekurzívan** — egy almappa ma nem települne. Cél: `SCRIPTS_DIR_BY_PLATFORM` (418–425, pl.
  `.claude/scripts`). Minden fájl a `write_tracked`-on át (1728–1742) kerül az `alespec-install.json`-ba
  (sha256, `schema: 2`); a már nem szállított, nem módosított fájl frissítéskor törlődik (≈1912–1936).
- A `tests/script-calls/baseline-*.txt` (1985 sor) a telepített scriptek `--help`/hibás-argumentum kimenetét
  rögzíti, nem rekurzív globbal (`tests/script_calls.py:62–63`); 59 Sonar-sor fájlonként.
- A `tests/golden/manifest.txt` 72 sora a három Sonar-érintett scripté (3 × 24 izolált kombináció).

### 2.4 A promptok

- **`prompts/shared-hu/validate-steps.md`** (26 Sonar-sor): a 2. lépés címe és indoka (64–66), a gyors kör
  Sonar-szabálya (70), a 2/a lépés (`static-checks.py` + `sonar-gate.py`, 76–114: kilépő kódok, a mód
  mezői, `stop-local` a végén 91, az `as-test-runner`-nek szóló Sonar-utasítás 107, a QG1-ág 112–114), a
  review-kapu (149), az összevonás útválasztása (156), a DoD (236: „minden teszt, a Sonar és a kódreview is
  átment”).
- **`validate-loop.md`** (11): a kör elemei (13, 17), a VD5 nem javítható esetei (70, 75), a szerződés-őr
  (132, 140), a munkalista (150), **az útválasztás** (153, 193–196), a FAIL-ág (232). **`validate-round.md`**
  (5): 36, 40–41, 56, 77. **`fix-mode-implement.md`** (4): 9, 22, 30, 41. Egy-egy említés:
  `write-boundary.md:41`, `quality-check-plan-code.md:53`, `quality-check-tasks.md:75`,
  `conventions-change.md:13`.
- **`prompts/skills-hu/00-project-setup.md`** (17): a mag 5. témája „Sonar” (64), a Sonar-interjú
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
  `cv_static_checks` (101 / 3100), `cv_references` (76 / 3075); szövegkulcsok: `sg_` 24, `sqc_` 57, `stc_`
  42 (ebből 9 nevében is Sonar), további 13 Sonar-kulcs (`ci_pre_no_sonar`, `rcl_sonar_key_kept`,
  `cirm_118/120/124/125`, `cirm_sonar_*`, `cg_pat_nosonar`, `dp_sonar_advice`, `crn_sonar_failed`, …) —
  nyelvenként azonos számban, nem összefüggő blokkban.

### 2.5 A CI

- `prompts/ci/ci-run-review-merge.sh` (1369 sor): a fejléc (34–37, 114–122), a scriptek jelenlét-ellenőrzése
  (622–626, benne `sonar-gate.py`, `sonar_common.py`), a `ce_pre` Sonar-előellenőrzése (**854–911**: nincs
  szakasz → figyelmeztetés; `effective-mode`; `local` → `ensure-local`; `remote` + `--local` → `check`;
  CI `remote` → PR-változók, `reachable`), `AS_SONAR_SCOPE=cycle|ci` (1271–1273).
- `examples/CI-integration/`: a GitHub-minták `SONAR_*` változói (`github-pr-round.example.yml` 10,
  `github-pr-round-antigravity.example.yml` 13 sor), README-k (GitHub 6, GitLab 6, Azure 2, közös 2).

### 2.6 A tesztek

- `tests/lib/t0scripts.py`: Sonar-esetek — `sonar-common/old-field-names`, `effective-mode`,
  `check-ci-field`, `reachable-strict-404`, `subcycle-folder`; `static-checks/ci-remote`,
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
- **Frissítés meglévő projektben** — a régi `conventions.md` a `frissítés` nélkül is fusson (a CI-ben is):
  a `sonar-gate` cella és a hiányzó `## Kódelemzés` átmenetileg elfogadott (`L27-D11`).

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
- A projekt saját pluginjai: `.alespec/plugins/<fajta>/<név>/` (követett, kézzel bemásolva; `plugin add`
  nincs).
- A név a két hely között egyedi: ütközés → `exit 2` a két úttal (felülírás nincs). Név: `[a-z0-9-]`.
- A betöltő egy közös modul (`prompts/scripts/plugin_loader.py`): keresés, `plugin.json` ellenőrzés (`kind`,
  kötelező mezők, `requires_framework` a telepített verzióval), a kampók feloldása; minden fogyasztó
  (`static-checks.py`, `conventions-check.py`, a `00`, a CI-belépő) ezt használja — egy olvasó, nem több
  (a 7/t elve).

**`L27-D3` — A `plugin.json` (a `command` fajtához; JSON, Python 3.9 stdlib).**

| mező | kötelező | jelentés |
|---|---|---|
| `name`, `kind`, `version` | igen | a név = a mappa neve; `kind` = a szülőmappa |
| `requires_framework` | nem | pl. `">=4.0.0"`; nem teljesül → `exit 2` |
| `description` | igen | `{ "hu": …, "en": … }` (legalább egy nyelv) |
| `phases` | nem | a megengedett fázisok (`implement`, `validate`); alap: `["validate"]`; a tábla `Fázis` oszlopa ezek közül választ, más érték → `exit 2` (a mai `stc_sonar_implement` általánosítva) |
| `analyzer` | nem | `true` = kódelemző: a `Kódelemző` mező megnevezheti (`L27-D6`) |
| `hooks` | nem | `check`, `setup`, `command`, `verdict`, `teardown`, `forget-cycle` → script-út a plugin mappájához képest, vagy `builtin:exit-code` / `builtin:sarif` (a `verdict`-nél); hiányzó `verdict` = `builtin:exit-code` |
| `items` | nem | a tételek alapértéke: `fixer` (alap `as-implement-fixer`), `blocking` (alap `true`) |
| `settings` | nem | a beállítások helye: `conventions_section` (a szakasz neve), `env_file` (`.alespec-env/<név>.env`), `secrets` (változónevek), `ci_variables` (nevek) |
| `texts` | nem | `setup_interview`, `conventions_section`, `fix_guide` → `lang/{lang}/…` |

A tmp-vázlatból **kimarad**: `stage`, `order`, `after`, `light_round`, `points`, `run.command_from`, a
`settings` mezőnkénti érték-sémája (az érték-ellenőrzés a plugin `check` kampója), `setup_interview` külön
blokkja, `requirements`.

**`L27-D4` — A kampók és a `result.json` szerződése.**
- **Hívás:** minden kampó külön folyamat (`python3 <script>` a `.py`-ra, egyébként végrehajtható fájl), a
  repó gyökeréből, környezeti változókkal: `AS_PLUGIN_DIR`, `AS_PLUGIN_NAME`, `AS_ROUND_DIR`, `AS_OUT_DIR`
  (`<kör-mappa>/plugins/<név>/`, a betöltő hozza létre), `AS_CYCLE`, `AS_PHASE`, `AS_RUN` (`local` | `ci`),
  `AS_CONVENTIONS`, `AS_ROW` (a tábla sorának neve), `AS_LANG` (a prompt-nyelv), `AS_SCRIPTS_DIR`.
- **Kilépő kódok (minden kampónál):** `0` rendben · `2` konfigurációs hiba (a kör → `exit 2`, STOP + ember)
  · `4` környezeti hiba (→ `exit 4`, a hurok megáll, nem tétel) · `10` nem fut (SKIPPED, pl. a plugin módja
  `none`).
- **`check`** — a beállítás ellenőrzése (a `00` lezáró kapuja, a CI előellenőrzése, a futás eleje);
  `--ci`/`--local` kapcsolóval. **`setup`** — a sor előtt egyszer (konténer, alap-scan). **`command`** —
  stdin-en a tábla `Parancs` cellája, stdout-on a futtatandó parancs (helyőrzők, kiegészítő kapcsolók).
  **`verdict`** — a parancs kilépő kódját (`AS_EXIT`) és naplóját (`AS_LOG`) kapja, a `result.json`-t írja.
  **`teardown`** — a validálás végén, a PASS és a megállás ágán is (`static-checks.py --teardown`).
  **`forget-cycle`** — egy ciklus azonosítójának visszavonásakor (lezárás, átszámozás), legjobb igyekezettel.
- **`result.json`** (`<kör-mappa>/plugins/<név>/result.json`): `plugin`, `verdict` (`PASS` · `FAIL` · `ENV`
  · `STOP` · `SKIPPED`), `reason` (a nem-PASS ítéletnél kötelező, egy mondat), `items[]` — kötelező `id`
  (stabil, körről körre azonos: a számláló erre egyezik), `title`, `blocking`, `fixer` (`as-implement-fixer`
  | `as-review-fixer` | `none`); opcionális `severity`, `location`, `evidence` (a kör mappáján belüli út),
  `threshold` (`true` = küszöb-tétel hely nélkül); `artifacts[]` (riportok). `FAIL` blokkoló tétel nélkül
  érvénytelen (`exit 2`).
- **A beépített ítéletek** is `result.json`-t írnak: `builtin:exit-code` → egy tétel `static: <név>`;
  `builtin:sarif` → tételenként a mai `static: <név>: <szabály> <fájl:sor> (<súlyosság>)` alak.
- **A tétel-nevek változatlanok:** `static: <név>…`, a Sonar-tételek a mai `Sonar QG: <feltétel>` (küszöb)
  és a finding-tételek a mai riport-alak szerint — a leállási számláló szó szerinti egyezése így a
  frissítés előtti körökkel is működik.
- Projekt-plugin **csak** ezt a szerződést használhatja; a beépített plugin importálhatja a keret moduljait
  (`lang_keys`, `secrets_env`, `doc_parsers`), mert vele együtt települ és frissül.

**`L27-D5` — A bekötés: a statikus tábla.**
- A `## Statikus és biztonsági ellenőrzések` tábla oszlopai változatlanok (`Ellenőrzés | Parancs | Bukás |
  Fázis`); a `Bukás` cella új értéke `plugin: <név>`. A sorrend a tábla sorrendje.
- A `static-checks.py` `plugin:` sornál: betölti a plugint (`L27-D2`), a fázist ellenőrzi, `check` →
  `setup` → `command` → a parancs futtatása (`static-<név>.log`) → `verdict`; a `result.json`-t a
  `static-checks.json` sorába is felveszi. A `failure-counter --failed-item` sorokat a `result.json`
  blokkoló tételeiből írja ki.
- A kilépő kódok változatlanok (0/1/2/4); a SKIPPED sor kiírva („<név>: nem fut — <reason>”), nem zöld.
- Új kapcsolók: `--teardown` (minden betöltött plugin `teardown`-ja), `--check [--ci|--local]` (a bekötött
  pluginok `check`-je, futtatás nélkül), `--forget-cycle <azonosító>` (a `forget-cycle` kampók).
- **Átmeneti elfogadás:** a régi `sonar-gate` szót tartalmazó cella = `plugin: sonar`, figyelmeztetéssel és a
  `/as-project-setup frissítés` ajánlásával (mint a háromoszlopos tábla esetén ma).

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
  validálási riport kiírja: „kódelemzés: nincs (kimondva: <indok>)”.
- *Forrás: brainstorm 16 — „kell kódelemző, de kimondva lehet none”, „egy mező, a mód a pluginé”.*

**`L27-D7` — A Sonar-plugin: `prompts/plugins/command/sonar/`.**
- `plugin.json`: `phases: ["validate"]`, `analyzer: true`, `items.fixer: as-implement-fixer`, `settings`:
  `conventions_section: cv_sonar`, `env_file: .alespec-env/sonar.env`, `secrets: [SONAR_TOKEN]`,
  `ci_variables: [SONAR_HOST_URL, SONAR_PROJECT_KEY, SONAR_ORGANIZATION]`.
- `hooks/sonar_common.py` (a mai modul, a plugin-mappába költözve), `hooks/check.py` (a mai `sonar_common.py
  check`/`effective-mode`/`reachable` + a CI-mező szabályai a `doc_parsers.py`-ból), `hooks/setup.py`
  (`ensure-local`, alap-scan), `hooks/command.py` (`run_target` + `scan_command`, a beírt cím tilalma),
  `hooks/verdict.py` (a mai `sonar-gate.py` logikája; a riport `sonar-report.md`/`.html` az `AS_OUT_DIR`-be;
  QG1 → `FAIL` `threshold: true` tételekkel `Sonar QG: <feltétel>`, a blokkoló findingok tételenként),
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

**`L27-D8` — Ami a magban Sonar-nevű marad (kimondott kivétel).** A `contract-guard.py` `NOSONAR` mintája és
a Sonar-konfig fájlnevei (általános elnyomás-felismerés, nem integráció); a `doc_parsers.py` G7 szabálya (egy
ismert hiba — Sonar-parancs a teszt-futtatási táblában — elleni lint); a `secrets_env.py` régi-alak üzenetei
(a `frissítés` használja); a `product-text-check.py` tiltásai (nem települ); az `alespec-issue.py`
domain-listája. A záró söprés (`E6`) ezeket kivétel-listával engedi, mást nem.

**`L27-D9` — A Sonar szövegkulcsai a `status-keys.json`-ban maradnak.** A beépített plugin a keret
`lang_keys` modulját használja (`L27-D4`); a kulcsok kiköltöztetése egy plugin-saját nyelvi fájlba külön
nyelvi infrastruktúrát kérne (telepítés, paritás-ellenőrzés) — ez nem a kör célja. A `cv_sonar` és a
`f_sonar_*` kulcs a plugin sablonjának tokene marad. A **projekt** pluginja a saját szövegét a saját
`lang/`-jában hordozza, tokenek nélkül.

**`L27-D10` — A telepítő.**
- Új lépés az `install-helper.py`-ban: a `prompts/plugins/` fa rekurzív telepítése a
  `<platform-scripts-mappa>/plugins/` alá, minden platformon, `write_tracked`-dal (sha256, frissítéskor a
  megszűnt fájl eltávolítása).
- A nyelv: a `lang/<prompt-nyelv>/` szövegei (`setup-interview.md`, `fix-guide.md`) és a
  `lang/<projekt-nyelv>/conventions-section.md` települ, a meglévő token-cserével
  (`<sec:…>`, `<field:…>`, `<platform-scripts-mappa>`); a többi nyelv nem.
- A kampó-scriptek futtathatók (`executable=True`).
- A CI-belépő (`ci-run-review-merge.sh:622–626`) jelenlét-listájából a `sonar-gate.py` és a
  `sonar_common.py` kikerül, a `plugin_loader.py` bekerül.

**`L27-D11` — Átvezetés: `frissítés`, 6-os formátum.**
- `CONVENTIONS_FORMAT = 6` (`doc_parsers.py:1496`), a sablon `Konvenciók formátuma: 6`.
- A `frissítés` ága: (a) a `sonar-gate` cellából `plugin: sonar`; (b) új `## Kódelemzés` szakasz — `Kódelemző:
  sonar`, ha a `Sonar mode in cycle` nem `none`, különben `Kódelemző: none — <a régi indok>` és a `## Sonar
  minőségellenőrzés` szakasz megtartva (a módját a plugin akkor is olvassa); (c) a jóváhagyás a meglévő
  pending-fájllal.
- Az 5-ös formátumú `conventions.md` a frissítés nélkül is fut: a hiányzó `## Kódelemzés` a validálásban
  figyelmeztetés (a `sonar` sor bekötése alapján `Kódelemző: sonar`-ként értelmezve), a `00` lezáró kapuja és a
  `conventions-check.py` viszont hibát ad, a `/as-project-setup frissítés` ajánlásával.

**`L27-D12` — A `00`.**
- A mag 5. témája „Sonar” → „Kódelemzés” (`skills-hu/00-project-setup.md:64`): a kérdés a felajánlással — a
  keret beépített analyzer-pluginjai (Sonar), a projekt saját pluginjai (`.alespec/plugins/command/`), egy
  SARIF-ot adó eszköz plugin nélkül (a `statikus-ellenorzes-kerdes` mintái), vagy `none — <indok>`.
- Plugin választásakor a `00` a plugin `setup-interview.md`-jét járja végig (a beépítettnél a telepített
  útról), a `## Sonar minőségellenőrzés` szakaszt a plugin `conventions-section.md`-jéből írja, a sort a
  statikus táblába `plugin: sonar` cellával.
- A T05 (`Sonar mode in CI`) a Sonar-plugin interjújába költözik; a T-tábla sora megszűnik vagy
  „a kódelemző CI-módja (ha a plugin kéri)” lesz (a végrehajtás dönti el a tábla szerkezete szerint, a 4.b
  kapuval együtt).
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
- Minden más Sonar-említés (`2.4`) általánosítva („a kódelemző”, „a plugin riportja”), mindkét nyelven.

**`L27-D14` — A CI.** A `ce_pre` Sonar-blokkja (`ci-run-review-merge.sh:854–911`) helyett `static-checks.py
--check --ci` (`--local` alatt `--local`); a viselkedés a Sonar-plugin `check` kampójában ugyanaz (PR-változók,
elérhetőség, `local` → konténer). Az `AS_SONAR_SCOPE` a plugin belső változója marad (a belépő továbbra is
beállítja, `AS_RUN`-nal együtt). A `cv_sonar` szakasz hiánya nem figyelmeztetés többé — a `Kódelemző` dönt.

**`L27-D15` — Tesztek.** T0, tokenmentesen:
- **a betöltő:** ismeretlen fajta, nem támogatott fajta (`agent`), `kind` ≠ mappa, névütközés, hiányzó
  plugin, `requires_framework`, rossz fázis → `exit 2` a várt üzenettel;
- **a szerződés:** egy projekt-plugin (`.alespec/plugins/command/fake-analyzer/`, saját `verdict` kampóval)
  PASS / FAIL tételekkel / `threshold` / ENV (`exit 4`) / SKIPPED (`10`) / érvénytelen `result.json` — a
  csere bizonyítéka; a `builtin:exit-code` és `builtin:sarif` `result.json`-ja (eddig nem volt rájuk eset);
- **a Sonar-plugin:** a mai Sonar-esetek (`2.6`) az új utakon, változatlan elvárással;
- **a mag:** `Kódelemző` — sor, több sor, `none — <indok>`, üres indok, nem létező sor, kilépő-kódos sor →
  `conventions-check.py`; a `sonar-gate` cella átmeneti elfogadása; a `frissítés` 6-os formátuma (5 → 6
  Sonarral és `none`-nal); `--teardown`, `--check`, `--forget-cycle`;
- **a telepítő:** a `plugins/` fa minden platformon és nyelvpáron, a nyelv-szelekció, a futtatható kampók; a
  régi `sonar_common.py`/`sonar-gate.py` frissítéskor eltávolítva; a `tests/golden/manifest.txt` és a
  `tests/script-calls/baseline-*.txt` újra elfogadva (a kampók is bekerülnek a script-hívás mérésbe);
- **a végigfutás** (`Q1`): a `tests/answers/00-project-setup.{hu,en}.md` a `Kódelemző: none — …` válasszal, a
  `tests/lib/e2e.py` `00` és `07` lépésének ellenőrzése a `## Kódelemzés` szakaszra és a statikus lépés
  kimenetére (a `tests/t0-data/after-03b-hu/conventions.md` fixture 6-os formátumra igazítva).

**`L27-D16` — A kiadás (javaslat, a beolvasztáskor dől el).** Új kötelező mező és formátum (6) → **MAJOR**
(`v4.0.0`, a meta-prompt verzió-szabálya). A kiadási jegyzet: `/as-project-setup frissítés` minden projektben;
a saját statikus tábla `sonar-gate` cellája figyelmeztetéssel fut tovább.

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| `Q1` | A kör teszt-típusa: `auto` (T0 + T1 + T1′) vagy `e2e` (+ a végigfutás: a `00` és a `07` promptja érdemben változik)? | lezárva (2026-11-23) | „(b), legyen e2e” → 6.1 (`type: e2e`), `L27-D15`, P4 |
| `Q2` | Az `as-test-runner` régi Sonar-útja (a `sonar-gate.py` `exit 2`-jére az ágens futtatja a Sonart, `validate-steps.md:105`, `as-test-runner.md:78–83`): megszűnik (a plugin `exit 2`-je STOP + ember), vagy marad általánosítva? | lezárva (2026-11-23) | „Megszűnik” → `L27-D13`, P5, 9. (`skills-and-agents.md`) |

## 5. Végrehajtási csomagok

| csomag | mit | döntések |
|---|---|---|
| **P1** | a plugin-váz: `plugin_loader.py`, a `result.json` írása/ellenőrzése, a `static-checks.py` `plugin:` ága, a beépített ítéletek `result.json`-ja, `--teardown`/`--check`/`--forget-cycle`, a `sonar-gate` átmeneti elfogadása; T0: betöltő, szerződés, projekt-plugin, beépített ítéletek | D1–D5 |
| **P2** | a Sonar-plugin: `prompts/plugins/command/sonar/` (kampók, `plugin.json`), a `sonar_common.py`/`sonar-gate.py` megszüntetése, a `doc_parsers.py` Sonar-mezői a plugin `check`-jébe, a `roadmap-close.py`/`cycle-renumber.py` a `--forget-cycle`-on át; T0: a Sonar-esetek az új utakon | D7, D8 |
| **P3** | a telepítő: a `plugins/` fa, nyelv-szelekció, token-csere, futtatható kampók, eltávolítás frissítéskor; a CI-belépő jelenlét-listája; T0 telepítési ellenőrzés, `golden` + `script-calls` újra elfogadva | D10 |
| **P4** | a `00` és a `conventions.md`: `## Kódelemzés` (`cv_code_analysis`, `f_code_analyzer`), a sablon, a Sonar-interjú és a `## Sonar` sablon a plugin `lang/`-jába, a T05, a szakasz-újrafuttatás, a lezáró kapuk, a `frissítés` 6, a `conventions-check.py`; T0: a `Kódelemző` esetei, a `frissítés`; a végigfutás válaszai, ellenőrzései és fixture-je | D6, D9, D11, D12, D15 |
| **P5** | a validálási promptok, az ágensek (az `as-test-runner` Sonar-útja megszűnik), a DoD, a `lang/*/07-validate.md`, `descriptions.json`, a többi skill Sonar-említése (hu + en) | D13 |
| **P6** | a CI: `ce_pre` a `static-checks.py --check`-kel, a minták és README-k | D14 |
| **P7** | dokumentáció (9.), a meta-prompt, `ale-spec-directory-structure.md`, a söprés | 9. |

## 6. Elfogadási próbák

- **E1 — A váz.** A `T0/scripts/plugin-loader/*` és `T0/scripts/static-checks/plugin-*` esetek zöldek; egy
  `.alespec/plugins/command/fake-analyzer/` plugin a statikus táblába kötve `Kódelemző: fake-analyzer`-rel
  egy teljes `static-checks.py` futást ad a Sonar nélkül (PASS, FAIL tételekkel, ENV).
- **E2 — A Sonar változatlan.** A `2.6` minden Sonar-esete az új utakon zöld, a várt kilépő kóddal és
  üzenettel; a `ce-pre-sonar` eset a `static-checks.py --check --ci`-n át zöld.
- **E3 — A telepítés.** Mind a 144 telepítési kombinációban a `<platform-scripts-mappa>/plugins/command/sonar/`
  ott van, a kampók futtathatók, a `lang/` csak a választott nyelvé, kibontatlan token nincs; frissítéskor a
  régi `sonar_common.py`/`sonar-gate.py` eltávolítva.
- **E4 — A mag.** `grep -rn -i sonar` a `prompts/skills-*`, `prompts/shared-*`, `prompts/agents-*`,
  `prompts/lang/{hu,en}/*.md` (a `00-project-setup.md` statikus-ellenőrzés példáin kívül) és a
  `prompts/ci/` fán: csak a `L27-D8` kivételei és a „például a Sonar” jellegű, a beépített pluginra mutató
  említések maradnak — a lista a végrehajtáskor a Naplóba kerül, soronként indokkal.
- **E5 — A `frissítés`.** Egy 5-ös formátumú `conventions.md` (Sonarral, illetve `none`-nal) → a
  `frissítés` után 6-os, `## Kódelemzés` helyes értékkel, `plugin: sonar` cellával; a `conventions-check.py`
  zöld. A frissítés nélküli 5-ös `conventions.md`-vel a `static-checks.py` fut (figyelmeztetéssel).
- **E6 — Kapuk és söprés.** `lang-parity-check.py` (default + `--strict`), `product-text-check.py`,
  `docs-tree-check.py` zöld; a 9. szakasz minden sora átvezetve; a megszűnt fogalmak (`sonar-gate.py`,
  `sonar_common.py stop-local`, „a Sonar és a kódreview is átment”) a `docs/` és a `prompts/` fában nincsenek
  (a `L27-D8` kivételein kívül).
- **E7 — A kör tesztje.** `python3 tests/run-framework-test.py --auto --plan
  improvements/improvement-cycles/improve-list27.md` zöld, a végigfutással (`type: e2e`); a Naplóba az
  azonosító, a költség, az idő és az ismételt lépések.

### 6.1 Tesztelés

A kör script-, telepítő- és prompt-változás: új modul (`plugin_loader.py`), a `static-checks.py` új ága, a
Sonar-logika áthelyezése, a telepítő új lépése, és a `00`/`07` promptjainak érdemi átírása. A tokenmentes
rétegek ezt nagyrészt fedik: a T0 a telepítési mátrixot (a `plugins/` fa minden kombinációban), a scriptek
ágait (a betöltő, a szerződés, a Sonar-esetek, a `frissítés`) és a referencia-jegyzéket; a T1/T1′ a
telepítők ágait (új kapcsoló nincs, de a fa változik). **A terv `e2e`** (`Q1`, a Felhasználó, 2026-11-23: „(b), legyen e2e”): a végigfutás a `00` új
kódelemző-kérdését (a fixture válaszából `Kódelemző: none — <indok>`), a `07` új statikus lépését (egy
`static-checks.py`-hívás, a `--teardown`) és a `result.json` szerinti javító-útválasztást egy valódi ciklusban
méri. Ehhez a `tests/answers/00-project-setup.{hu,en}.md` válasza a `Kódelemző` alakra igazodik (P4), és a
végigfutás ellenőrzései a `## Kódelemzés` szakaszt is nézik.

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list27.md`
kimenete (2026-11-23):

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list27.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 804; becsült idő: 5.0 perc
```

Felmentett `skip` nincs. (A kimenet a `type: auto` tervvel készült; a `Q1` után újramérve: lásd a Naplót.)

```framework-test
type: e2e
skip_exemptions: []
```

A `type: e2e` csak a Felhasználó kérésére: a végigfutás tokenbe kerül (legfeljebb 2 USD, egy lépés
ismétlésére további legfeljebb 1 USD, ~20 perc), ezért a kör alapból a tokenmentes rétegekkel zár.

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

Mérés: `grep -rn -i 'sonar\|statikus ellenőrzés\|static check'` a `docs/hu`, `docs/en` fában, a nyitólapokon,
az `ale-spec-directory-structure.md`-ben, a `framework-development.md`-ben és a meta-promptban (2026-11-23).

| oldal (hu + en) | szakasz | változás | döntés |
|---|---|---|---|
| **új:** `docs/{hu,en}/plugins.md` | — | a plugin-fogalom: a négy fajta (ebben a verzióban a `command`), a helyek, a `plugin.json`, a kampók, a `result.json`, egy projekt-plugin példája; a `docs/README.md` és a `docs-tree-check` listájába | D1–D5 |
| `quality-gates.md` | „Sonar minőségellenőrzés” (5–35), „Validációs riport” (51), „Reviewer agent” (101), „A terv kapui” (190) | „Kódelemzés” szakasz (a `Kódelemző` mező, `none`), a Sonar mint beépített plugin alszakasz; QG1 a plugin útmutatójára | D6, D7, D13 |
| `centralized-ci.md` | „Paraméterek és környezeti változók” (133), „Titkok” (669), „Sonar a központi CI-ben” (715–734), „Futtatási példák” (788), „Hibakezelés”, „Hibakeresés” | a Sonar-változók a Sonar-plugin beállításaiként; az előellenőrzés a `static-checks.py --check --ci`; a többi változatlan | D14 |
| `self-healing-loops.md` | „Az 07-validate önjavító hurok” (103, a `sonar-gate.py` sor és a Mermaid), „ciklusvég” (247), „közös konvenciók” (263) | a kódelemző, a `result.json` `fixer` mezője az útválasztásban | D5, D13 |
| `full-flow.md` | „Magas szintű összefoglalás” (Mermaid), „Tesztelési pontok”, „írási határa”, „Példa prompt-folyam” | „kódelemző” | D13 |
| `conventions.md` | a „Sonar minőségellenőrzés (kötelező szekció)” leírás (18) és a többi említés | a `## Kódelemzés` kötelező, a `## Sonar` csak Sonar-pluginnal; a `plugin:` cella | D5, D6 |
| `process-diagram.md` | Mermaid 57, 59, 127, 137, 168 | „Tesztek & kódelemző”, a javító útválasztása | D13 |
| `skills-and-agents.md` | Skill-index, Agent-index, Frontmatter | az `as-test-runner` leírása Sonar nélkül (csak tesztek), a javítók leírása | D13 |
| `alespec-sdlc.md`, `cycle-artifacts.md` | „Hol van kódreview…” (258); a kör mappája (37), `[validate-loop]` (311) | „kódelemző”; a kör mappájában `plugins/<név>/result.json` | D4, D13 |
| `upgrade.md` | (14) | a 6-os formátum, `/as-project-setup frissítés`, a `sonar-gate` cella átmenete | D11 |
| `troubleshooting.md` | szójegyzék `QG1` (84) | QG1 a Sonar-plugin fogalma; új bejegyzés: „plugin nem támogatott”, névütközés | D1, D2, D7 |
| `installation.md`, `model-selection.md`, `docs/README.md` | 116; 29; 28 | a telepített `plugins/` fa; „kódelemző”; az új oldal a listában | D10 |
| `README.md`, `README-HU.md` | „Full SDLC” (107), „A deterministic machine” (164), „The process” (176), „Where we test” (237), „What this means in practice” (286), „Documentation” (294) | „kódelemző (pl. Sonar, pluginként cserélhető)”; az új oldal | D6 |
| `ale-spec-directory-structure.md` | 1.2, 1.3, 1.6 (scriptek: a megszűnő `sonar_*`), 1.6.a, 2.2, 2.3, §3 | új: `prompts/plugins/`, a telepített `plugins/`, a projekt `.alespec/plugins/`, a kör `plugins/<név>/` | D2, D7, D10 |
| `examples/CI-integration/` | README-k, `github-pr-round*.example.yml`, `gitlab-pr-round.example.yml` | a `SONAR_*` változók megjegyzése: „a Sonar-plugin (ha a kódelemző)” | D14 |
| `improvements/meta-improve-prompts.md` | „A workflow felépítése” (07), „A prompt fájlok”, „Determinisztikus … scriptek” (a `sonar-gate.py`, `sonar_common.py` sorok → plugin), „Közös blokkok”, „Tervezési elvek” (Sonar-példák), „A promptok aktuális állapota” | a plugin-váz leírása, a scriptek listája, a `list27` állapot-bekezdés | mind |
| `improvements/framework-development.md` | — | **nem érintett** (mérve: 0 Sonar-, 0 plugin-említés; a tesztelés módja nem változik) | — |
