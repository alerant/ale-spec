# `list33` — Gyakorló mód: `install.sh --training-mode`, percek alatt lefutó analyze és validate

> **Állapot:** `Specifikáció alatt` (2026-11-29) — felvéve, a fő döntések a Felhasználóval lezárva
> **Branch:** `improve-list33`
>
> **A cél** (a Felhasználó, 2026-11-29): *„az új körben be fogunk vezetni az alespec install.sh-ba egy új
> kapcsolót: --training-mode, és ha ez meg van adva, akkor a validate és analyze fázisokat egy olyan alternatív
> tartalommal kell telepítse, ami lehetővé teszi, hogy pár perc alatt lefussanak.”* A háttér: egy oktatási
> helyszínen a keretet úgy használják, hogy a ciklus végén PR-t adnak fel, de a PR-t a szerveren a saját CI
> dolgozza fel szabályok szerint, nem az ale-spec. Ugyanaznap: *„ezt a dokumentációban is át kell majd írni, és a
> quickstartba is be kell rakni ezeket a kapcsolókat példákkal.”*
> Kiinduló `main`: `10245f3` (a `list32` beolvasztva).

## 1. A kör hatóköre

**Benne van:**

- egy új telepítő-kapcsoló: `--training-mode` (`install.sh`) / `-TrainingMode` (`install.ps1`), érték nélkül;
- a három validáló/elemző skill gyakorló változata mindkét prompt-nyelven: `05-analyze`, `07-validate`,
  `validate-quick-flow` (`Q2`, `Q3`) — ugyanazzal a skill-névvel és paranccsal, a következő fázisok kapuinak
  bemenetét változatlanul előállítva (`L33-D2`);
- a gyakorló mód látható nyoma: a telepítő összegzése, az `alespec-install.json`, az `/as-version`, a riportok
  (`L33-D4`);
- az újratelepítés viselkedése (`Q4`) és a `centralized` móddal való tiltás (`Q5`);
- a tesztek (T0, T1, T1′) és a dokumentáció, köztük a quick-start új példái: a gyakorló mód és a PR-es lezárás
  izolált módban (`L33-D9`).

**Nincs benne:**

- a többi fázis (`02`–`04`, `06`, `08`, `09*`) gyorsítása; a tervező fázisok fixer-ágensei a gyakorló `05`-ből
  változatlanul hívódnak (`L33-D2`);
- a `centralized` mód (CI-ágens) gyakorló változata (`Q5`);
- interaktív menüpont a telepítőben: a mód csak kapcsolóval kapcsolható be (`Q4`);
- a percben megadott időcél gépi mérése: a T0/T1 tokenmentes, a végigfutás nem része a tervnek (6.1).

## 2. A mért állapot (2026-11-29, `main` `10245f3`)

**A telepítő.**

- `install.sh` 1379 sor, `install.ps1` 1443 sor, `prompts/scripts/install-helper.py` 3327 sor. A kapcsolók
  feldolgozása `install.sh:1217–1282` (`--platform` … `--help`); a PowerShell-paraméterek `install.ps1:49`-től,
  a feldolgozás `install.ps1:1317`-től. Gyakorló vagy oktatási módra utaló kapcsoló, szó vagy változó nincs
  (`grep -i 'training\|oktat\|tréning'` az `install.sh`-ban, az `install-helper.py`-ban és a `docs/hu`-ban: nincs
  találat).
- A skill-forrás a prompt-nyelv szerinti mappa: `install-helper.py:245–247` (`skills_src_dir` →
  `prompts/skills-<nyelv>`); a platformonkénti feldolgozók innen olvasnak (`install-helper.py:1379`, `1501`,
  `1588`, `1618`, `1762`), mindegyik `glob("*.md")`-vel, alkönyvtár nélkül.
- Az `alespec-install.json` mezői: `install-helper.py:2464–2496` (`write_install_info`); a feltételes kulcsok
  mintája a `copilot_settings` és a `git_provider` (csak értékkel kerülnek be, `:2483–2489`).
- A `git_provider` a korábbi telepítésből öröklődik (`install.sh:466–553`); az `--sdd-mode` és a nyelvek nem.
- `--sdd-mode centralized` mellett a `.ci/` mappa a PR körében a `07-validate`-et futtatja a CI-ágenssel
  (`docs/hu/centralized-ci.md:903`: `ci-run-skill.sh as-validate … --folder pr-validate`).

**A három skill és ami bennük időt visz.**

- `prompts/skills-hu/05-analyze.md` 714 sor (`-en` 716). Iterációnként a gépi kapu (`analyze-gate-check.py
  --emit-slices`) után **négy párhuzamos elemzés**: `as-analyzer` háromszor (`s1-dup-underspec`, `s2-coverage`,
  `s3-conventions`) és `as-analyzer-exec` (`05-analyze.md:533–559`); utána a felhasználó döntése, fixer-ágensek
  (`as-spec-fixer`, `as-plan-fixer`, `as-tasks-fixer`), downstream re-deriválás és újraelemzés, legfeljebb
  `max X = 3` iterációig (`:475–592`).
- `prompts/skills-hu/07-validate.md` 410 sor (`-en` 412). Öt forrás: DoD (`dod-check.py`), a terv tesztjei
  (`run-tests.py` az `as-test-runner`-rel), `tasks.md`, `as-reviewer`, `as-test-reviewer` (`07-validate.md:171–181`);
  bukásnál önjavító hurok legfeljebb három javítási kísérletig, közös számlálón (`:183`). A kör-gépezet a közös
  blokkokból jön: `shared/validate-round.md`, `shared/validate-steps.md`.
- `prompts/skills-hu/validate-quick-flow.md` 307 sor: ugyanez a gépezet négy forrással (`as-reviewer`, nincs
  `as-test-reviewer`), ugyanazzal a hurokkal (`validate-quick-flow.md` „Feladatod”).
- A végigfutás mért ára Haikuval (`framework-development.md:176`): a `07-validate` 0,52 USD, a `05-analyze` 0,28,
  a `validate-quick-flow` 0,24 — a lánc három legdrágább lépése.

**Amit a következő fázisok kapui a három skilltől várnak (a gyakorló változatnak is elő kell állítania).**

- `06-implement` előfeltétele: `tasks.md` = `ready_for_implement`, és az `analyze-report.md`
  `<field:f_analyzed_state>` mezőjének fő-ági SHA-ja egyezik a mostanival (`06-implement.md` előfeltétel 1. és 3.).
- `cycle-status.py:333`, `:603` és `phase-close.py:377` az `analyze/analyze-report.md` útvonalat olvassa;
  `phase-commit.py:159` és `:161` a `05` és a `07` fázis-záró commitját.
- `08-doc-sync` előfeltétele: a `spec.md`, a `plan.md` és a `tasks.md` státusza `done` (`08-doc-sync.md`
  előfeltétel 3.).
- `09-merge-deploy-test` / `09a-create-pr`: a validált kód ujjlenyomata (`run-tests.py` → `pr-round.py fresh`);
  a `09a` a PR leírását a validálás utolsó körének `code-review.md`-jéből veszi
  (`09a-create-pr.md:151–152`: `--body-file …/test-report/validate/round-NN/code-review.md`).
- `cycle-status.py:605` a `test-report/validate/validation-report.md`-t olvassa.

**A PR-es lezárás izolált módban (a Felhasználó helyzete).** A `PR submission` mezőt a `/as-project-setup` T03-as
kérdése írja a `conventions.md` `## Review and merge` szakaszába, az `SDD mode`-tól függetlenül
(`00-project-setup.md:106`; a kérdés: `prompts/lang/hu/00-project-setup.md:405`); `yes` mellett a ciklusvég
`/as-create-pr` (a fejlesztő gépéről `gh pr create` / `glab mr create`) → `/as-merge`. Ezt az utat a végigfutás 2.
ága izolált telepítésen ma is futtatja (`framework-development.md` 6.6, 2.). A `centralized` mód ehhez nem kell.

**A tesztek.**

- T1: `tests/bats/install.bats`, 100 `# @case` sor; a Pester-pár `tests/pester/`; a `T0/completeness` halmazként
  méri, hogy minden kapcsolónak és hibaüzenetnek van T1/T1′-esete (`framework-development.md:220`).
- T0: a mátrix `tests/lib/matrix.py` (6 × 2 × 2 × 6 = 144), a referencia-jegyzék `tests/golden/manifest.txt`.
- A `prompts/scripts/lang-parity-check.py` a skill-mappákat `glob("*.md")`-vel járja (`:310`, `:321`, `:369`,
  `:412`, `:622`) — egy alkönyvtár ma kimaradna a paritás-ellenőrzésből. A `product-text-check.py:199` `rglob`-ot
  használ.

## 3. Döntések

- **`L33-D1` — a kapcsoló.** `install.sh --training-mode` és `install.ps1 -TrainingMode`, érték nélkül, minden
  platformon és nyelvpáron. Interaktív menüpontja nincs (`Q4`); a súgóban (`--help` / `-Help`) egy sor. A telepítő
  összegzése egy sorban kiírja: `Training mode: ON — 05-analyze, 07-validate and validate-quick-flow are the short
  training versions (no fix loop). Do not use for real projects.` (angol, a telepítő felülete angol — T1 őr).
- **`L33-D2` — a gyakorló változat tartalma (`Q2`: „A” út).** Mindhárom skill ugyanazzal a névvel és paranccsal
  települ (`/as-analyze`, `/as-validate`, `/as-validate-quick-flow`), a leírásuk (`descriptions.json`) nem változik.
  Mindegyik előállítja, amit a következő fázis kapuja kér (2. szakasz), és a fázis-záró commitot
  (`phase-commit.py`) ugyanúgy írja.
  - **`05-analyze` (gyakorló):** a gépi kapu (`analyze-gate-check.py --emit-slices --iteration 1`) + **egyetlen**
    `as-analyzer` hívás összevont hatókörrel (a négy elemzés helyett, az exec-kategóriát is vizsgálva); egy
    iteráció; a felhasználó döntése a `suggested` / `nice_to_have` tételekről (mint ma); ha van javítandó tétel,
    **egy** fixer-hívás célfázisonként (a meglévő `as-*-fixer` ágensekkel, downstream re-deriválás nélkül, a
    `write-scope-check.py` és a gépi kapu egyszeri utófuttatásával), **újraelemzés nélkül**. Ha a gépi kapu a
    javítás után is `must_fix`-et ad, `FAIL` a mai FAIL-ág szerint. Az `analyze-report.md` a mai helyén, a mai
    szerkezettel (`f_analyzed_state`, `Checks run`), a riport-kapu (`--report-only`) zöld.
  - **`07-validate` (gyakorló):** `run-tests.py` egyszer (a validált kód ujjlenyomatával) + `dod-check.py` +
    `validate-gate-check.py` + **egy** `as-reviewer` (a `code-review.md`-t a kör mappájába írja — a `09a` PR-
    leírása ebből jön); `as-test-reviewer` és javító hurok nincs. Zöld tesztek és `must_fix` nélküli review →
    `PASS`, a három dokumentum `done`; bukott teszt vagy nyitott `must_fix` → a mai hibaleírás-ág (a
    `failed-validation-NN.md` a fogadó fázissal), javítási kísérlet nélkül. A `validation-report.md` egy körrel, a
    `round-log.py` mai alakjában.
  - **`validate-quick-flow` (gyakorló, `Q3`):** ugyanez a quick-flow bemeneteivel (`spec-plan.md` validálási
    kategóriái), egy `as-reviewer`, hurok nélkül.
  - A hívó paraméterek (`kör-mappa: pr-validate | dev-test`, `javíthat:`) a gyakorló `07`-ben is érvényesek; a
    `dev-test` ciklusvég-hurok (`09`) a gyakorló `07`-et hívja, a kísérlet-számláló 1.
  - **A plugin-pontok maradnak.** Mindhárom gyakorló skill a mai pontjait hívja (`before_analyze`,
    `analyze_scan`, `after_analyze`; a validálás pontjai, köztük a `validate_scan` és az `after_validate`), a
    `plugin-run.py`-jal, változatlan kilépő-kód kezeléssel — a pontkatalógus (`docs/{hu,en}/plugins.md`
    `point-reference`, `DG14`) így igaz marad, és egy projekt pluginjai (pl. a `testmo` az `after_validate`-en)
    gyakorló módban is futnak. Egyetlen eltérés: a `FAIL_FIXABLE` tételeit nem javító hurok veszi át — az
    `analyze_scan`-é a gyakorló `05` egyetlen javító lépésébe kerül, a `validate_scan`-é a `07` hibaleírás-ágába.
- **`L33-D3` — a forrás helye és a telepítés.** A gyakorló változatok a `prompts/skills-{hu,en}/training/`
  alatt, a cserélt skill fájlnevével (`05-analyze.md`, `07-validate.md`, `validate-quick-flow.md`). Az
  `install-helper.py` egy `--training-mode` argumentumot kap; bekapcsolva a fő mappa azonos nevű fájlja helyett a
  `training/` alattit dolgozza fel (ugyanazzal a frontmatter-, `INCLUDE`- és token-lánccal — minden platform-
  feldolgozó közös pontján, nem platformonként). A gyakorló szöveg a közös blokkokat (`shared/…`) `INCLUDE`-dal
  használja, ahol a mai viselkedés marad (a fázis-záró commit, a riport mezői, a kérdés-formátum) — másolat nincs.
  A `lang-parity-check.py` a `training/` alkönyvtárat is méri (mindkét nyelven azonos fájlkészlet és szerkezet), a
  `product-text-check.py` lefedését a végrehajtás méri.
- **`L33-D4` — a látható nyom.** Az `alespec-install.json` `"training_mode": true` kulcsot kap (csak bekapcsolva,
  a `git_provider` mintájára); az `/as-version` (`alespec-version.py`) egysoros kimenete ilyenkor `(training mode)`
  jelölést kap; a gyakorló skillek a riportjuk (`analyze-report.md`, `validation-report.md`) fejlécébe egy
  „gyakorló mód — rövidített elemzés/validálás” sort írnak a projekt nyelvén (`status-keys.json` kulcs mindkét
  nyelven). Hogy a riport-kapuk (`analyze-gate-check.py --report-only`, `report-gate-check.py`) a sort tűrik-e, a
  végrehajtás méri, és szükség esetén a kaput igazítja.
- **`L33-D5` — újratelepítés (`Q4`).** A mód nem öröklődik: kapcsoló nélküli újratelepítés a teljes változatot
  írja vissza (a három skill-fájl a fájllistában változottként jelenik meg, a `--force` szabályai szerint), és ha a
  korábbi nyilvántartásban `training_mode: true` állt, a telepítő egy sorban kiírja: `Training mode: OFF — the
  full 05-analyze, 07-validate and validate-quick-flow are installed again.`
- **`L33-D6` — csak izolált módban (`Q5`).** `--training-mode` + `--sdd-mode centralized` → hiba a meglévő
  kapcsoló-hibák alakjában és kilépő kódjával: `--training-mode only works with --sdd-mode isolated.`; az
  `install.ps1`-ben ugyanez `-TrainingMode`/`-SddMode` nevekkel. A PR-es lezárás izolált módban (`PR submission:
  yes`) a gyakorló módban is megy (2. szakasz) — a dokumentáció példával mutatja.
- **`L33-D7` — a tesztek.** T1: `--training-mode` jó esete (a három skill a gyakorló változat, a nyilvántartás
  kulcsa, az összegzés sora), a `centralized` hiba-esete, az újratelepítés visszaállása (`OFF` sor); mindhárom
  Pester-párral, azonos azonosítóval. T0: egy `T0/training-mode/<platform>` eset platformonként (`hu-hu` és
  `en-en`): a gyakorló telepítés a normálhoz képest **pontosan** a három skill-fájlban és a nyilvántartásban tér el,
  a cserélt skill neve és frontmatterje azonos, kibontatlan marker/token nincs, a gyakorló jelölő sor benne van. A
  144-es mátrix és a `tests/golden/manifest.txt` nem változik (a normál telepítés változatlan — ha mégis, a
  végrehajtás megáll).
- **`L33-D8` — a gyakorló skillek tartalmi próbája token nélkül.** A T0 a gyakorló szövegben méri: egyetlen
  `as-analyzer` / `as-reviewer` indítás, nincs `as-test-reviewer`, nincs `max X` / hurok-szakasz, a fázis-záró
  commit lépése és a `f_analyzed_state` mező megvan. A végigfutás (`e2e`) nem része a tervnek (6.1).
- **`L33-D9` — a dokumentáció (a Felhasználó kérése).** Az `installation.md` flag-táblája és egy új alszakasz;
  a **quick-start** „Telepítés” szakasza két új példát kap: a gyakorló telepítést (`--training-mode`) és a PR-es
  lezárást izolált módban (`--sdd-mode isolated --git-provider github|gitlab`, majd a `/as-project-setup`
  `PR submission: yes` válasza, a ciklusvégen `/as-create-pr` → `/as-merge`); a többi oldal a 9. szakasz szerint.

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| `Q1` | A kör sorszáma | lezárva (2026-11-29) | `33` — új fő kör | fejléc, ág |
| `Q2` | Mit csináljon a gyakorló `05` és `07`? (A: gépi kapuk + egy ágens, hurok nélkül · B: csak gépi kapuk · C: minden ágens egyszer, hurok nélkül) | lezárva (2026-11-29) | **A** | `L33-D2` |
| `Q3` | A `validate-quick-flow` is kapjon gyakorló változatot? | lezárva (2026-11-29) | **igen** (az ajánlás „csak 05 és 07” volt) | `L33-D2`, `L33-D3` |
| `Q4` | Kapcsoló nélküli újratelepítéskor a mód visszaálljon vagy öröklődjön? | lezárva (2026-11-29) | **visszaáll**, egy kiírt sorral; interaktív menüpont nincs | `L33-D1`, `L33-D5` |
| `Q5` | `--training-mode` megadható-e `--sdd-mode centralized` mellett? | lezárva (2026-11-29) | **nem**, csak izolált módban — a Felhasználó helyzete (PR feladás, a PR-t a szerver CI-a dolgozza fel, nem az ale-spec) izolált módban, `PR submission: yes`-szel lefedett | `L33-D6`, `L33-D9` |

## 5. Végrehajtási csomagok

- **`P1` — a telepítő** (`L33-D1`, `L33-D3`, `L33-D4` első fele, `L33-D5`, `L33-D6`): `install.sh` és
  `install.ps1` kapcsoló, súgó, hiba, összegzés-sor, az `OFF` sor; `install-helper.py --training-mode` (a forrás-
  csere egy ponton, a nyilvántartás kulcsa); `alespec-version.py` jelölése; a `lang-parity-check.py` a
  `training/` alkönyvtárra. Az átmeneti állapotban a `training/` mappa még üres lehet: a kapcsoló ilyenkor hibával
  áll meg (`training version missing: <fájl>`), nem telepít csendben normált.
- **`P2` — a gyakorló `05-analyze`** (`L33-D2`, `L33-D4` riport-sora), `hu` és `en`.
- **`P3` — a gyakorló `07-validate`** (`L33-D2`, `L33-D4`), `hu` és `en`; a riport-kapuk igazítása, ha a mérés
  kéri.
- **`P4` — a gyakorló `validate-quick-flow`** (`L33-D2`), `hu` és `en`.
- **`P5` — a tesztek** (`L33-D7`, `L33-D8`): bats + Pester esetek, a `T0/training-mode/*` és a tartalmi próba.
- **`P6` — a dokumentáció** (`L33-D9`, 9. szakasz), mindkét nyelven; a meta-prompt és a
  `framework-development.md`.
- **`P7` — záró söprés és a kör tesztje:** a kötelező ellenőrzések (`lang-parity-check` default + `--strict`,
  `docs-tree-check`, `product-text-check --check`, a quick-flow mérete ≤ 445 sor), `run-framework-test.py --auto
  --plan`, Napló.

## 6. Elfogadási próbák

- **`E1`** — `./install.sh --platform claude --prompt-lang hu --project-lang hu --path <scratch> --force
  --training-mode`: a `.claude/skills/as-analyze/SKILL.md`, `as-validate/SKILL.md`, `as-validate-quick-flow/SKILL.md`
  a gyakorló változat (a jelölő sor benne); a többi fájl bájtra azonos a kapcsoló nélküli telepítésével; az
  `alespec-install.json`-ban `"training_mode": true`; az összegzésben a `Training mode: ON` sor. Ugyanez
  `install.ps1 -TrainingMode`-dal (a T1′ bájt-egyezése).
- **`E2`** — ugyanabba a mappába kapcsoló nélkül újra (`--force`): a három fájl a teljes változat, a kulcs nincs a
  nyilvántartásban, a kimenetben a `Training mode: OFF` sor.
- **`E3`** — `--training-mode --sdd-mode centralized --ci-agent claude-code --git-provider github`: hibaüzenet, nem
  nulla kilépés, a célmappába nem ír.
- **`E4`** — `alespec-version.py` a gyakorló telepítésen `(training mode)` jelölést ad.
- **`E5`** — a T0 `T0/training-mode/*` esetei zöldek minden platformon; a `tests/golden/manifest.txt` változatlan.
- **`E6`** — a gyakorló szövegek tartalmi próbája (`L33-D8`) zöld mindkét nyelven; a `lang-parity-check.py`
  (default + `--strict`) a `training/` mappát is méri, és zöld.
- **`E7`** — a dokumentáció: a quick-start két új példája (gyakorló mód, PR-es lezárás izolált módban), az
  `installation.md` sora; `docs-tree-check.py` zöld (a `DG10` a `--training-mode` kapcsolót a scriptben találja).
- **`E8`** — `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list33.md`
  zöld.

### 6.1 Tesztelés

A kör telepítő-kapcsolót, telepítő-ágat és három skill-változatot hoz: ezeket a tokenmentes rétegek mérik — a T1/T1′
a kapcsolót, a hibát és az újratelepítést, a T0 a telepített fát és a gyakorló szövegek szerkezetét (`L33-D7`,
`L33-D8`). A végigfutás (`e2e`) a teljes változatot futtatja, a gyakorló változatot nem — azt csak egy saját ág
mérné, ami tokenbe kerül, és a Felhasználó nem kérte; az időcélt („pár perc”) ezért a kör nem méri gépileg. Skip-
felmentés nincs.

`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list33.md`
(2026-11-29, a felvételkor; az új T0/T1/T1′ esetek ebben még nincsenek benne — a végrehajtás után az esetszám nő, a becslés néhány tíz másodperccel):

```text
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list33.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 936; becsült idő: 13.0 perc
```

```framework-test
type: auto
skip_exemptions: []
```

## 7. Napló

- 2026-11-29 — felvétel a `main` `10245f3`-ról; `Q1`–`Q5` lezárva a Felhasználóval. `Q5`-nél a Felhasználó
  pontosította a helyzetét (PR feladás kell, de a PR-t a szerver CI-a szabály alapon dolgozza fel, nem az
  ale-spec); a mérés szerint ez izolált módban, `PR submission: yes`-szel lefedett, ezért a `centralized` tiltása
  nem akadály. A Felhasználó kérte, hogy a dokumentáció és a quick-start példákkal mutassa ezeket a kapcsolókat.

## 8. Végrehajtási utasítás

1. Csak validálás után (`/asdev-validate-improvement improve-list33`), a Felhasználó jelére; a kapu:
   `improvement-gate.py can-implement`.
2. Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7`; csomagonként egy commit
   (`feat|docs: improve-list33 Pk — …`), a `-tasks.md` pipájával és az első commitban az `Állapot:` sor
   `Végrehajtás alatt`-ra (a tábla újragenerálva).
3. Minden csomag után a tokenmentes szintek az érintett rétegre (`--type auto --level 0` / `1` / `1p`); minden
   prompt-változás mindkét nyelven, a `lang-parity-check.py` zöldjével.
4. **Megállás:** ha a normál telepítés referencia-jegyzéke (`tests/golden/manifest.txt`) változna (`L33-D7`); ha egy
   riport-kapu igazítása a teljes változat viselkedését is módosítaná (`L33-D4`); ha a gyakorló `05`/`07` a
   következő fázis kapujának bemenetét nem tudja a mai alakban előállítani (`L33-D2`) — ilyenkor kérdés a
   Felhasználónak.
5. A kör végén `run-framework-test.py --auto --plan …`; az azonosító a Naplóba; piros futással nincs zárás.

## 9. Dokumentáció

Mérve (2026-11-29): `grep -n -E -- '--sdd-mode|--git-provider|install\.sh|PR submission|as-create-pr'` a
`docs/{hu,en}`, a nyitólapok, az `ale-spec-directory-structure.md`, a `framework-development.md` és a meta-prompt
fölött; `grep -i 'training'` — a fogalomra ma nincs találat. Minden sor mindkét nyelven (`docs/hu` ↔ `docs/en`).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/quick-start.md` | „Telepítés” (`:9–17`) | két új példa: (1) gyakorló telepítés `--training-mode`-dal, mit cserél, mire nem való; (2) PR-es lezárás izolált módban: `--sdd-mode isolated --git-provider github` (vagy `gitlab`), a `/as-project-setup` T03-ra `igen` → `PR submission: yes`, a ciklusvég `/as-create-pr` → `/as-merge`, a PR-t a projekt saját CI-a dolgozza fel | `L33-D9`, `L33-D6` |
| `docs/{hu,en}/quick-start.md` | „Validálás” (`:137`), „Beolvasztás” (`:170`) | egy mondat-utalás: gyakorló módban a `07` egy kör, hurok nélkül; a PR-es út a „Telepítés” példájára mutat | `L33-D2`, `L33-D9` |
| `docs/{hu,en}/installation.md` | flag-tábla (`:45–60`) | új sor: `--training-mode` / `-TrainingMode`, érték nélkül, csak `isolated` mellett | `L33-D1`, `L33-D6` |
| `docs/{hu,en}/installation.md` | új alszakasz „Gyakorló mód” a „A ciklusvég üzemmódja és a CI-ágens” (`:66`) után | mit cserél (három skill), mit hagy ki (a négyes elemzés, a `as-test-reviewer`, a hurkok), a nyom (`training_mode`, `/as-version`), újratelepítés, centralized-tiltás, példa | `L33-D1`–`D6` |
| `docs/{hu,en}/installation.md` | „A telepített verzió: `alespec-install.json`” (`:81`) | a `training_mode` kulcs | `L33-D4` |
| `docs/{hu,en}/upgrade.md` | „Mit szeretnél?” tábla (`:7`), „Hibaelhárítás” (`:34`) | sor: gyakorló módból teljesre (újratelepítés kapcsoló nélkül, `OFF` sor); a hibaüzenet sora (`--training-mode only works with --sdd-mode isolated.`) | `L33-D5`, `L33-D6` |
| `docs/{hu,en}/self-healing-loops.md` | bevezető (`:1–4`) | egy bekezdés: gyakorló módban a két hurok nem fut (link az `installation.md` alszakaszára) | `L33-D2` |
| `docs/{hu,en}/centralized-ci.md` | „Mi a központosított SDD” (`:18`) | egy mondat: a gyakorló mód itt nem választható | `L33-D6` |
| `docs/{hu,en}/full-flow.md` | „5-analyze” / „7-validate” leírás és a ciklusvég (`:132`, `:332`) | egy-egy mondat-utalás a gyakorló módra | `L33-D2` |
| `docs/{hu,en}/lightweight-flow.md` | a `validate-quick-flow` leírása | egy mondat-utalás | `L33-D2` (`Q3`) |
| `docs/{hu,en}/skills-and-agents.md` | `as-analyze`, `as-validate`, `as-validate-quick-flow` sorai | „gyakorló módban rövidített változat” megjegyzés | `L33-D2` |
| `docs/{hu,en}/troubleshooting.md` | „Tünet, ok, teendő” | a centralized-hiba sora | `L33-D6` |
| `README.md`, `README-HU.md` | „Telepítés” (`:45–64`) | egy mondat a gyakorló módról a flag-példa mellett, link az `installation.md`-re | `L33-D1` |
| `ale-spec-directory-structure.md` | a `prompts/skills-*` leírása (`:38`) | a `training/` alkönyvtár | `L33-D3` |
| `improvements/framework-development.md` | 6.1 / 6.7 | a `T0/training-mode/*` esetek; az új kapcsoló T1/T1′-esetei a meglévő szabály szerint | `L33-D7` |
| `improvements/meta-improve-prompts.md` | „A prompt fájlok” (`:58`), „A promptok aktuális állapota” (`:416`) | a `training/` változatok sora; a kör összefoglalója; az ellenőrzési listába: egy `05`/`07`/`validate-quick-flow`-változásnál a gyakorló változat igaz-e még | `L33-D2`, `L33-D3` |
| `docs/{hu,en}/plugins.md` | a fázisonkénti pont-tábla (`:48`), az `analyze_scan` sora (`:81`), a kilépő kódok táblája (`:149`) | egy mondat: gyakorló módban a pontok ugyanúgy futnak, a `FAIL_FIXABLE` tételeit nem hurok, hanem az egyetlen javító lépés / a hibaleírás veszi át | `L33-D2` |
| `docs/{hu,en}/quality-gates.md` | `FAIL_FIXABLE` (`:17`), „Leállási korlát” (`:76`) | egy mondat-utalás: gyakorló módban nincs javítási kísérlet | `L33-D2` |
| `docs/{hu,en}/cycle-artifacts.md` | `analyze/analyze-report.md`, `analyze/iter-NN/` (`:26–28`) | gyakorló módban egy iteráció, egy `iter-01`; a szeletek közül egy összevont elemzés bemenete | `L33-D2` |
| `docs/{hu,en}/concepts.md` | „önjavító hurok” szójegyzék-sor (`:26`) | félmondat: gyakorló módban nem fut | `L33-D2` |
| `docs/{hu,en}/model-selection.md` | `:17–26` | nem érintett (mérve: ugyanazok az ágensek, ugyanazzal a modellel; csak a hívásuk száma kevesebb) | — |
| `docs/{hu,en}/process-diagram.md` | a `05` / `07` hurok-ága (`:61`, `:118–143`) | nem érintett (mérve: az ábra a teljes folyamatot mutatja; a gyakorló módot az `installation.md` írja le — az ábrába külön ág nem kerül) | — |
| `docs/{hu,en}/routes.md`, többi oldal | — | nem érintett (mérve: a kapcsoló, a három skill hurka és az ágens-szám nem szerepel bennük) | — |
