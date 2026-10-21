# `list24.1` — A ciklusvég megállási oka (az ujjlenyomat nélküli kör) és a dev-teszt riportja

> **Állapot:** `Master merge kész` (2026-10-21) — beolvasztva a `main`-be; release nélkül
> **Branch:** `improve-list24.1`
>
> **A cél** (a Felhasználó, 2026-10-20): *„a pr-round.py fresh/skip megállási üzenete ismerje fel az
> ujjlenyomat nélküli (régebbi keret-verzióval készült) kört, és mondja ki, hogy az újratelepítés után
> egyszer újra kell validálni.”* Forrás: a `flowx-token-exchange-java` projekt
> `cycle-10-dev-e2e-rest-tests` ciklusa — a list24 újratelepítése (`main` `b10e609`) után is „a helyi
> kör nem tiszta munkafán futott (dirty: true, ef9ae2731591)” üzenettel állt meg, mert a `round-01`…`05`
> `results.json`-ja `code_fingerprint` nélkül készült (a gitignore-olt `test-runs/` miatt a régi
> `framework_files.py` nem számolt ujjlenyomatot — a list24 javította). Az újratelepítés a scriptet
> javította, a már elkészült köröket nem.
>
> **A második téma** (a Felhasználó, 2026-10-20): *„A dev teszt fázishoz miért nincs ugyan úgy egy
> dev-test-report.md fájl, mint ami van a többi validáláshoz? miért csak egy
> […]/test-report/dev-test/failed-validation-01.md fájl van?”* Forrás: ugyanannak a ciklusnak a
> `test-report/dev-test/` mappája (a 09 a `main` `b10e609` telepítésével futott, környezeti hibával
> állt meg).
>
> Kiinduló pont: `main` `b10e609`.

## 1. A kör hatóköre

**Benne van — A. téma (a megállási ok):**

- a `pr-round.py` megállási oka, ha a zöld kör `results.json`-ja **ujjlenyomat nélküli** — a `fresh`
  (PR nélküli ciklusvég, `09`) és a `skip` (a PR-kör kihagyása, `09b`, CI) mindkét ága: a `dirty: true`
  kör és a kör óta változott kód;
- a megállás mellé egy sor arról, hogy a mostani telepítés számol-e ujjlenyomatot (és így a következő
  validálás után a ciklusvég átmegy-e);
- a `07` belépője (`validate-gate-check.py --stage start`) figyelmeztet (nem állít meg), ha a ciklus
  legutóbbi zöld köre ujjlenyomat nélküli (Q1);
- T0-esetek, a nyelvi tábla (hu, en), a dokumentáció (9. szakasz).

**Benne van — B. téma (a dev-teszt riportja):**

- a `test-report/dev-test/deploy-log.md` helyett **`dev-test-report.md`** (Q2: b) — a dev-teszt
  fázisának egyetlen, ember által olvasható riportja;
- benne új **Dev-teszt** szakasz (a futott kategóriák, a darabszámok, a bukott tételek, a kilépő kód)
  — gépileg, a `results.json`-ból — és a **Riport-kapu** sora;
- a deploy minden kísérlete (az első és a javító hurok utáni) saját blokk, a korábbi nem íródik felül;
  a hurok és a hibaleírás felé mutató sor;
- **a dev-teszt kihagyása a Felhasználó döntésére, csak környezeti hiba után** (Q5, Q6): a 09
  újrafuttatásakor, ha a `dev-test/` legutóbbi nyitott hibaleírása környezeti; kötelező okkal, gépi
  sorral a riportban, a beolvasztás kimondott „dev-teszt nélkül” megerősítésével (`L24.1-D10`);
- a két script, amely a fájlt név szerint olvassa/írja (`report-gate-check.py`, `run-tests.py
  --deploy-skip`), a 09 (hu, en), a sablon, a nyelvi tábla, T0-esetek, a dokumentáció.

**Nincs benne:**

- a döntés maga — mikor érvényes egy kör — **nem változik**: ujjlenyomat nélkül a ciklusvég továbbra is
  a régi szabállyal mér, és megáll; csak az ok és a teendő szövege pontosabb;
- a régi körök utólagos „érvényesítése” (egy ujjlenyomat utólag nem állítható elő a kör kódjáról);
- a `07` belépőjének megállítása — a belépő csak figyelmeztet (Q1, `L24.1-D4`);
- a régi ciklusok `deploy-log.md`-jének átnevezése vagy átírása (a lezárt ciklus bizonyítéka múlt;
  a nyitott ciklus régi fájlja is marad, a következő 09-futás az új fájlt írja — `L24.1-D9`);
- a dev-teszt menete (deploy, health-check, a hurok, a hibaleírás), a riport-kapu szabálya és a
  `validation-report.md` (a hurok riportja) — nem változik, **kivéve** a `L24.1-D10` új, szűk ágát (a
  kihagyás környezeti hiba után);
- a dev-teszt kihagyása kódhiba, kimerült hurok vagy első futás nélküli esetben, illetve hibaleírás
  nélkül (Q6: csak környezeti hiba után).

## 2. A mért állapot (2026-10-20, `main` `b10e609`)

### 2.1 A. téma — a megállási ok

**A megállás két útja** (`prompts/scripts/pr-round.py`):

- `_round_clean()` (`:235–242`): `data.get("dirty") and not _round_fingerprint(data)` →
  `prr_run_dirty` — „RUN: a helyi kör nem tiszta munkafán futott (dirty: true, {v1})”; a `skip`
  (`cmd_skip`, `:276–278`) és a `fresh` (`fresh_decision`, `:439–441`) is ezt hívja;
- a kör óta változott kód, ujjlenyomat nélkül: `fresh` → `prr_fresh_code_changed` (`:465–468`), `skip`
  → `prr_run_code_changed` (`:296–300`) — quick-flow ciklusban (nincs `08`) ez a javító hurok utáni, a
  `07` commitjával behozott javításokra is így áll meg, ha a kör tiszta munkafán futott;
- a kör után van doc-sync commit (teljes flow, 07 → 08 → 09): a `fresh` a `_outside_doc_sync(…,
  code_ok=bool(fingerprint))` (`:366–384`, hívás `:450–455`) szerint ujjlenyomat nélkül a kör és a `08`
  közötti minden kódfájlt hibának vesz → `prr_fresh_before_doc_sync` (a fájllistával; T0:
  `fresh-code-after` 2. esete, `t0scripts.py:1061–1065`) — a teljes flow-ban ez a leggyakoribb út;
- ujjlenyomatos körnél (`_round_fingerprint` nem `None`) a döntést az ujjlenyomat hozza (`:459–464`,
  `:288–295`) — ez a list23.9 (#11) szabálya, nem változik.

A `fresh` a megállást `prr_fresh_validate`-tel adja: „STOP: a fő ág be van hozva, de utána nincs
érvényes zöld validálás: {reason}” + a teendő-lista (`/as-validate` → `/as-doc-sync` →
`/as-merge-deploy-test`).

**A reprodukció** (a projektben, a `main` `b10e609`-ből telepítve, csak olvasva): `pr-round.py fresh
specs/cycle-10-dev-e2e-rest-tests` → „STOP: … a helyi kör nem tiszta munkafán futott (dirty: true,
ef9ae2731591)”; a `round-05/results.json` `dirty: true`, `code_fingerprint: null`; a projekt munkafáján
a telepített `framework_files.worktree_fingerprint()` **most már** számol (`383bb8ec530b…`). A teendő
helyes, de az ok félrevezető: a Felhasználó az újratelepítés után a hiba javulását várta. A mérés után
a projekt a Kör 6-tal (ujjlenyomatos, `383bb8ec530b…`) újra validált, és a ciklus beolvadt (`558f22f`,
squash) — a csak `round-01`…`05`-öt tartalmazó állapot egyik commitban sincs meg (2026-10-21, a
validálás mérése).

**A doksi már tudja a teendőt:** `docs/hu/troubleshooting.md:26` (és az `en` párja): „Régi keretnél a
javító hurok utáni megállásra: telepítsd újra a keretet — a következő validálás már ujjlenyomatot ír.”
— az üzenet ezt nem mondja ki, így a Felhasználó nem tudja, hogy ez az ő esete.

**A T0:** `T0/scripts/pr-round/fresh-after-fix-loop` (`tests/lib/t0scripts.py:1207–1236`) utolsó esete
az ujjlenyomat nélküli, `dirty: true` kör — ma a `dirty: true` szöveget várja; a `skip-after-fix-loop`
a `skip` ágat méri.

**A `07` belépője** (`validate-gate-check.py --stage start`, `:151`, `:483`, `:524`, `:590`, `:665`)
a kör-mappák állapotát nézi; nem-megállító sora a `Report.info` (`:126`). Az ujjlenyomatról közvetlenül
nem mond semmit; a Kész ciklus újra-validálásánál (`--folder validate`) viszont a `check_revalidate`
(`:197–216`) a `fresh` okát `info`-ként kiírja (`:208`) — a D1 után ez már az új ok lesz. A ciklusvég
csak a `validate` mappát olvassa (`pr-round.py:198`, `_green_round`).

**A `run-tests.py`** a list24 óta figyelmeztet, ha egy git-tárolóban nem számolható ujjlenyomat
(`rt_no_fingerprint`) — ez a következő körökre szól, a már elkészült körre nem.

### 2.2 B. téma — a dev-teszt riportja

**Mappánként az ember által olvasható riport:**

| mappa | riport | ki írja |
|---|---|---|
| `implement/` | `check-log.md` | 06 (`check-log-append.py`) |
| `validate/`, `pr-validate/` | `validation-report.md` | a validáló skill (`round-log.py`, `round_report.py:40`) |
| `dev-test/` | csak a `deploy-log.md` | a 09, sablonból, kézzel |
| `dev-test/` (ha a javító hurok fut) | `validation-report.md` is | a validáló skill, `kör-mappa: dev-test` |

**A `deploy-log.md` sablonjában nincs dev-teszt szakasz.** `prompts/lang/hu/09-merge.md`
`ANCHOR:deploy-naplo-sablon` (és az `en` párja): **Mit / Hova / Parancs / Mikor / Kilépő kód**, **Fő
ág-ellenőrzés**, **Health-check**, **Visszaállítás (csak bukásnál)**. A 09 3/d lépése
(`prompts/skills-hu/09-merge-deploy-test.md` „3/d. Dev-teszt”): `exit 0` → „a dev-teszt zöld, a
`results.json` és a riport-artefaktumok a `test-report/dev-test/` mappában” — markdownba nem kerül
semmi; a 3/e (riport-kapu) eredménye sem. Zöld dev-tesztnél tehát egy ember által olvasható fájl sem
mondja ki, mit futtatott a dev-teszt és mi lett az eredménye; bukásnál csak a hibaleírás prózája.

**A projektben** (`cycle-10-dev-e2e-rest-tests/test-report/dev-test/`, csak olvasva):
`deploy.log`, `deploy-log.md` (24 sor: a deploy, a fő ág-ellenőrzés `OK:` sora, a health-check zöld, a
visszaállítás — **a dev-teszt eredménye nincs benne**), `diagnostics.log`, `e2e/pytest-junit-remote.xml`,
`results.json` (`rest-e2e-remote`: 4 passed / 1 failed, `status: FAIL`), `rollback.log`,
`failed-validation-01.md`. A hiba környezeti (a FlowX Keycloak nem érhető el) → a 09 „3.” pontja
szerint hurok nincs → `validation-report.md` sincs. A „4 passed / 1 failed” csak a `results.json`-ban, a
JUnit XML-ben és a hibaleírás „Mi bukott” prózájában áll.

**A mérés óta (2026-10-21, a validálás mérése):** a ciklus beolvadt (`558f22f`, squash). A
`dev-test/` mai tartalma: `deploy.log`, `deploy-log.md` (**30 sor**), `diagnostics.log`,
`e2e/pytest-junit-remote.xml`, `failed-validation-01.md` (`Lezárva`), `results.json`; `rollback.log`
nincs. A második, 00:14-es 09-futás **felülírta** a `deploy-log.md`-t, és az ágens kézzel írt bele egy
`## Dev-teszt` szakaszt: „A távoli E2E teszt futtatása a felhasználó kifejezett utasítására mellőzve”
— miközben a `results.json` az első kísérlet `FAIL`-ját (4 passed / 1 failed) őrzi. A riport és a
bizonyíték ellentmond egymásnak: ez a `L24.1-D6` (gépi szakasz) és a `L24.1-D7` (felülírás nélkül)
közvetlen bizonyítéka.

**Több kísérlet:** a zöld hurok után a 09 visszamegy a 3/a lépéshez (újra deploy és dev-teszt, „5.”
pont) — hogy a `deploy-log.md` ilyenkor bővül vagy felülíródik, a 09 nem mondja ki; a „bukás” 1. pontja
csak annyit: „ne töröld, ne írd felül”.

**A dev-teszt kihagyása ma** (a projekt második 09-futása, a validálás 11. lelete): a 09 3/a lépése három választást
ad (`09-merge-deploy-test.md:166`): telepítés · nem · a deploy kimarad, a dev-teszt a futó példányon
fut (`--deploy-skip`) — a dev-teszt kihagyására nincs választás; a 09 `:49` szerint „PR nélkül a ciklus
a dev-teszttel zárul”, a `docs/{hu,en}/full-flow.md:131` szerint „csak zölden jön a merge”. A környezeti
hibát a hibaleírás `Javasolt fázis` mezője rögzíti („nincs — környezeti hiba”, a 09 Megállás 2.
pontja); a `failed-validation.py` (`next`, `list`, `close`, `check`; `_field_value` `:179`) a mezőt
olvasni tudja, de a környezeti hibát külön nem kérdezi le. A merge-megerősítés kötelező (RD8, a 09
„4. Megerősítés (kötelező)”).

**A fájlnevet név szerint kezelő scriptek** (`grep -rn 'deploy-log'`):

- `prompts/scripts/report-gate-check.py:507–523` — `check_deploy_skip()`: a `dev-test` mappa
  `deploy-log.md`-jében a `<!-- deploy-skip -->` jelölőt és a kihagyás okát keresi;
- `prompts/scripts/run-tests.py:915–944` — `deploy_skip_main()` (`--deploy-skip`): a kihagyás sorát a
  `deploy-log.md`-be írja (ha nincs, `ds_skip_title` fejléccel létrehozza);
- `prompts/lang/status-keys.json` — `rg_deploy_skipped` (`:1221`, `:4043`), `rt_h152` (`:2094`,
  `:4916`), `rg_c122` (`:2378`, `:5200`) a fájlnévvel;
- más script (a `phase-close.py`, a `cycle-status.py`, a `failed-validation.py`) a fájlt nem olvassa.

**A promptok:** `prompts/skills-{hu,en}/09-merge-deploy-test.md` `:12`, `:173`, `:190`, `:259`;
`prompts/lang/{hu,en}/09-merge.md` `:112` (a záró üzenet linkje) és a sablon horgonya (a címe `:59`
„# Deploy napló — …”). A fogalom prózában is áll („a deploy napló(ja)”, en: „deploy log”): a 09 (hu,
en) `:197` (3/c), `:219`, `:223` (3/d), `:265` (a bukás 2. pontja); `status-keys.json` `ds_skip_title`
(`:692` „Deploy napló — a deploy kimaradt”, `:3514`) — a `--deploy-skip` ezzel a címmel hozza létre a
fájlt; `report-gate-check.py:21` (docstring, a referencia-jegyzékben `baseline-*.txt:976`);
`docs/hu/quality-gates.md:88` „deploy-napló”, `docs/en/quality-gates.md:87` „deploy log”.

**A T0:** a `deploy-log.md`-t, a `--deploy-skip`-et és a `check_deploy_skip`-et egy T0-eset sem méri
(`grep -rn 'deploy-log\|deploy-skip' tests/lib tests/t0-data tests/golden` → nincs találat); a
referencia-jegyzék (`tests/script-calls/baseline-*.txt:1253`) a `run-tests.py` súgójában idézi a nevet.

## 3. Döntések

### A. téma — a megállási ok

- **`L24.1-D1` — Az ujjlenyomat nélküli kör saját okot kap.** Ha a zöld kör `results.json`-jában
  nincs `code_fingerprint`, a megállás oka ezt mondja ki, a régi szöveg helyett:
  - `dirty: true` mellett: a kör ujjlenyomat nélkül készült (régebbi keret-verzióval, vagy az
    ujjlenyomat nem volt számolható), és nem tiszta munkafán futott — ujjlenyomat nélkül nem
    dönthető el, hogy a validált kód a mostani-e (a javító hurok commitolatlan javításai sem
    igazolhatók); **egyszer újra kell validálni**;
  - a kör óta változott kód mellett: ugyanez az ok, kiegészítve, hogy a változás lehet a javító
    hurok javítása is, de ujjlenyomat nélkül ez nem igazolható;
  - a kör után doc-sync commit is van (teljes flow, `prr_fresh_before_doc_sync`, Q3): az üzenet és a
    fájllista marad, mellé ugyanaz az ok-mondat (a fájlok a javító hurok javításai is lehetnek, de
    ujjlenyomat nélkül nem igazolhatók; egyszer újra kell validálni) és a D2 sora.

  A `dirty` és a kódváltozás oka két új kulcs, amelyet a `fresh` és a `skip` közösen használ (a `skip`
  `RUN:` előtaggal, mint ma). A doc-sync útján (csak `fresh`) a `prr_fresh_before_doc_sync` szövege és
  fájllistája nem változik; utána egy harmadik új kulcs adja az ok-mondatot, majd a D2 sora. A
  teendő-lista nem változik.
- **`L24.1-D2` — A mostani telepítés állapota egy sorban.** A megállás alatt egy sor: ha a mostani
  `framework_files.worktree_fingerprint()` a munkafán számol, „a mostani keret számol ujjlenyomatot: a
  következő validálás után a ciklusvég ezen nem áll meg”; ha nem, „a mostani keret sem számol
  ujjlenyomatot — jelentsd: `/as-report-alespec-issue`” (a list24 `rt_no_fingerprint` párja).
- **`L24.1-D4` — A `07` belépője figyelmeztet (Q1).** A `validate-gate-check.py --stage start` **csak
  `--folder validate` mellett** (a ciklusvég csak ezt a mappát olvassa) a legutóbbi lezárt zöld teljes
  kör `results.json`-ját nézi: ha nincs benne `code_fingerprint`, egy `info` sort ad (nem állít meg) — a
  kör ujjlenyomat nélkül készült, a ciklusvég nem fogadja el; ez a validálás új, ujjlenyomatos kört ír
  (a D2 sora szerint: ha a mostani keret számol). Ujjlenyomatos vagy hiányzó kör mellett, és más
  `--folder` értéknél nincs sor. Ha a `check_revalidate` (Kész ciklus újra-validálása) már kiírta az
  ujjlenyomat nélküli okot, a D4 sora nem ismétlődik — a kimenetben pontosan egy ilyen sor áll.
- **`L24.1-D3` — A döntés nem változik.** Csak a megállás szövege; az exit-kódok, a `kind`
  (`validate`) és a teendő-lista ugyanaz. Ujjlenyomatos körnél semmi nem változik.

### B. téma — a dev-teszt riportja

- **`L24.1-D5` — `deploy-log.md` → `dev-test-report.md` (Q2: b).** A `test-report/dev-test/` mappa
  ember által olvasható riportja a `dev-test-report.md`; a `deploy-log.md` név megszűnik a promptokból,
  a sablonból, a scriptekből, a nyelvi táblából és a dokumentációból. A cím: „Dev-teszt riport —
  cycle-NN-<név>” (en: „Dev test report — …”). A mappa többi fájlja (`deploy.log`, `diagnostics.log`,
  `rollback.log`, `results.json`, a riportok, `failed-validation-NN.md`, hurok esetén
  `validation-report.md`, `failure-counter.json`, `round-NN/`) nem változik.
- **`L24.1-D6` — A Dev-teszt szakasz gépi.** A 09 3/d lépésének `run-tests.py … --phase dev-test`
  futása a végén a `<round-dir>/dev-test-report.md` aktuális kísérletébe írja a **Dev-teszt** szakaszt a
  saját `results.json`-jából: kategóriánként a környezet, a darabszám (`X passed / Y failed / Z
  skipped`), a státusz, a bukott tételek (a `failed_items`), a kilépő kód és a `results.json` linkje;
  a `kimaradas`/`NOT_RUN` tétel okkal. Az ágens ezt nem írja kézzel, és nem javítja. A „nincs mit
  futtatni” és a `Dev-teszt: nincs — <indok>` esetben a szakaszt is a `run-tests.py` írja: egy sor, a
  plan `Dev-teszt: nincs — <indok>` mezőjének okával (ha van), a health-check a bizonyíték, a fejléc
  `kihagyva`. `exit 2/3/4` esetén a szakasz a kilépő kódot és a script hiba-sorát tartalmazza, darabszám
  nélkül (a 3/d helyben javítása utáni újrafutás ugyanabba a blokkba írja a szakaszt, felülírva a hiba-
  sort — a deploy nem ismétlődött, tehát nem új kísérlet). A **Riport-kapu** sorát a 09 a 3/e után írja: a
  `report-gate-check.py` összegző sora szó szerint.
- **`L24.1-D7` — Kísérletenként egy blokk, felülírás nélkül.** A riport egy fejlécből (a jelenlegi
  eredmény: `PASS` / `FAIL` / `kihagyva`, a kísérletek száma, az utolsó frissítés) és kísérletenként egy
  `## Kísérlet N — <időpont> — <eredmény>` blokkból áll: Mit/Hova/Parancs/Mikor/Kilépő kód (vagy a
  deploy kihagyásának sora), Fő ág-ellenőrzés, Health-check, Dev-teszt, Riport-kapu, Visszaállítás
  (csak bukásnál). Az új kísérlet (a zöld hurok utáni újra-deploy, vagy a 09 újrafuttatása egy
  hibaleírás után) új blokkot nyit; a korábbi blokk nem változik. A blokk nyitását, a sorszámot és a
  fejléc frissítését script végzi: `run-tests.py --conventions conventions.md --dev-test-attempt <dev-test
  mappa>`. A 09 a 3/b elején hívja, a deploy (vagy a `--deploy-skip`) előtt; ez nyitja a `## Kísérlet N`
  blokkot és frissíti a fejlécet. A `--deploy-skip`, a `--phase dev-test` és a `--deploy-failure` mindig
  a legutolsó blokkba ír; ha nincs blokk, `exit 2`, a kapcsoló nevével. Az ágens a sablon szerint tölti
  ki a deploy-részt (Mit/Hova…, Fő ág-ellenőrzés, Health-check). A **Visszaállítás** sorát a
  `--deploy-failure` írja (a parancs, a kilépő kód, link a `rollback.log`-ra és a `diagnostics.log`-ra),
  és a fejlécet `FAIL`-ra állítja — akkor is, ha a deploy vagy a health-check bukott, és a dev-teszt nem
  futott (Q4); az ágens a kimenetét nem másolja át (a 09 `:265` „írd a deploy naplójába” mondata
  kikerül). A fejléc `kihagyva` értéke: a dev-teszt nem futott — nincs mit futtatni / `Dev-teszt:
  nincs` (`kihagyva`), vagy a Felhasználó környezeti hiba után kihagyta (`kihagyva — <ok>`, a D10).
- **`L24.1-D8` — Mutató a hurok és a hibaleírás felé.** Bukott kísérlet blokkjának utolsó sora
  megmondja, mi következett: javító hurok → link a mappa `validation-report.md`-jére (a hurok körei);
  megállás → link a `failed-validation-NN.md`-re. A hibaleírás „Mi bukott” szakasza a riport kísérlet-
  blokkjára hivatkozik (a darabszámot nem kell prózában megismételni) — ez a 09 által írt hibaleírásra
  és a validáló skill `dev-test` mappás hibaleírására (`skills-{hu,en}/07-validate.md`) egyaránt
  vonatkozik. A 09 záró üzenetének linkje
  (`09-merge.md:112`) a `dev-test-report.md`-re mutat.
- **`L24.1-D9` — Nincs visszafelé kompatibilitás.** A `report-gate-check.py` és a `run-tests.py` csak
  a `dev-test-report.md`-t olvassa/írja; a `deploy-log.md`-t nem keresi. A régi ciklusok `deploy-log.md`-je
  marad, ahogy van; egy nyitott ciklus (mint a `cycle-10-dev-e2e-rest-tests`) régi `deploy-log.md`-je a
  korábbi kísérlet bizonyítéka marad, a következő 09-futás a `dev-test-report.md`-t kezdi `Kísérlet 1`-gyel.
  A riport-kapu a `test-report/dev-test/` mappában a `deploy-log.md` jelenlétére nem bukik.

- **`L24.1-D10` — A dev-teszt kihagyása környezeti hiba után (Q5: b, Q6: a).** A 09 3/a lépése egy
  **negyedik választást** kínál — „a dev-teszt kimarad, a ciklus dev-teszt nélkül olvad be” —, **csak
  ha** a `dev-test/` mappa legutóbbi hibaleírása nyitott, és a `Javasolt fázis` mezője környezeti hibát
  mond. A feltételt script méri: `failed-validation.py env-open <ciklus> --folder dev-test` (`exit 0` +
  a hibaleírás útvonala és a `Kiváltó ok` sora: kínálható; `exit 1`: nem — az ágens a választást nem
  kínálja, és nem is fogadja el). Az `env-open` a mappa **legmagasabb sorszámú** hibaleírását nézi:
  a státusza nem `Lezárva`, és a `Javasolt fázis` mezőjében környezeti hiba áll — **a `phase-close.py`
  `stop_next` döntési sorrendje szerint** (`:276–292`: előbb a `06`, a `08`, a quick-flow, a drift és a
  `drift` szó, csak utánuk a `környezeti` / `environment`); a felismerés egy közös függvény a
  `doc_parsers.py`-ban, amelyet a `phase-close.py` és a `failed-validation.py` is hív (nem másolat). A
  `nincs — drift-korlát`, a sablon ki nem töltött értéke („nincs — környezeti hiba vagy a drift-korlát,
  ember dönt”, `lang/hu/07-validate.md:186`) és a többi `nincs` nem környezeti. A választás:
  - **kötelező okkal** és kifejezett megerősítéssel; a riportba gépi sor kerül: `run-tests.py
    --conventions conventions.md --dev-test-attempt <dev-test mappa> --user-skip "<ok>"` — új kísérlet-
    blokk, benne a kihagyás sora (az ok, a hibaleírás linkje, a dátum) és egy `<!-- user-skip -->`
    jelölő (a `<!-- deploy-skip -->` mintájára), a fejléc `kihagyva — <ok>`;
    a `--user-skip` maga is ellenőrzi az `env-open` feltételt (`exit 2`, ha nem teljesül);
  - a deploy, a health-check és a dev-teszt nem fut; a `DEPLOY_LAST_SUCCESS` **nem** íródik;
  - a hibaleírás lezárul: `failed-validation.py close … --folder dev-test --user-skip "<ok>"` — a
    lezáró sor: „a dev-teszt a Felhasználó döntésére kimaradt — <ok> — <időpont>” (a `close` ma rögzített
    sort ír, `failed-validation.py:146–152`);
  - a beolvasztás a kötelező megerősítéssel jön; a kérdés kimondja, hogy a ciklus **dev-teszt nélkül**
    olvad be, és idézi az okot és a hibaleírás `Kiváltó ok` sorát; a commit-üzenet és a záró üzenet is
    kimondja. **A kihagyás ágán a 3/a közös jóváhagyása nem megerősítés** (a 09 `:171` és a 4. lépés
    „Megerősítés (kötelező)” rövidítése itt nem érvényes) — a 4. lépés kérdése mindig elhangzik;
  - a riport-kapu (`report-gate-check.py --report-subdir test-report/dev-test`) a legutolsó blokk
    `<!-- user-skip -->` jelölőjére épít (nem a fejléc szövegére): a dev-teszt artefaktumait nem kéri,
    az okot és a hibaleírás linkjét igen (a `check_deploy_skip` csak a `deploy.log`-ot engedi el, a
    dev-teszt bizonyítékát kéri — ez az ág ettől eltér); a „nincs mit futtatni” `kihagyva` blokkra a mai
    szabály marad;
  - **a sorrend**, egy commitban: (1) `--dev-test-attempt … --user-skip` → (2) `close … --user-skip` →
    (3) a riport-kapu → (4) commit a ciklus ágára: `cycle-NN: 09 - dev-teszt kihagyva (<ok>)` → (5) a 4.
    lépés. **Folytatás megszakadás után:** a szabály a 09 „Folytatásnál az 1. és a 2. lépés kimarad”
    bekezdésében (`:127`) áll, **a 3. lépés előtt** (így a `--deploy-state` és a 3/a előfeltétel-
    ellenőrzése nem fut, és a Q7 STOP-ja nem akadályozza): ha a `version-bump.json` áll, és a
    `dev-test-report.md` legutolsó blokkja `<!-- user-skip -->` jelölős, a 09 **a hiányzó lépésektől**
    folytatja — a (2) `close --user-skip` (újrafuttatva biztonságos: a lezárt leírást kihagyja, `exit 0`,
    `failed-validation.py:143–146`), a (3) riport-kapu, a (4) commit, ha még nincs meg —, majd az (5)
    4. lépés (az `env-open` ekkor már `exit 1` lehet, de a kihagyás megtörtént);
  - a 09 megálló üzenete környezeti hibánál (`lang/{hu,en}/09-merge.md` `dev-teszt-bukas-uzenet`: a
    `:95` idézett szövegének környezeti változata **és** a tartalék farok `:111`) kimondja: ha a környezet nem javítható időben, a `/as-merge-deploy-test`
    újrafuttatásakor a dev-teszt okkal kihagyható, és a ciklus dev-teszt nélkül olvad be (a `pc_env`
    kulcs közös a `07`-tel, ezért a mondat a 09 sablonjába kerül);
  - kódhiba, kimerült hurok, nem javítható eset vagy hibaleírás nélkül a választás nem létezik — ott a
    mai út marad;
  - **az előfeltétel-ellenőrzés bukásakor sincs kihagyás** (Q7): a 3/a előfeltétel-ellenőrzése
    (`09-merge-deploy-test.md:164`) a megerősítés előtt fut, és eltérésnél a mai STOP marad — előbb a
    hozzáférést kell rendbe tenni; a negyedik választás csak sikeres előfeltétel után hangzik el.

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| Q1 | Jelezze-e már a `07` belépője (`validate-gate-check.py --stage start`), hogy a ciklus korábbi zöld köre ujjlenyomat nélküli? | lezárva (2026-10-20) | **(b) igen, figyelmeztessen**, ne állítson meg; az ajánlás (a: csak a ciklusvég) elutasítva | `L24.1-D4`, `P1`, `E7` |
| Q3 | A D1 kiterjedjen-e a doc-sync utáni megállásra (`prr_fresh_before_doc_sync`, `pr-round.py:450–455`) — a validálás 3. lelete? | lezárva (2026-10-21) | **(a) igen** — ugyanaz az ok-mondat és a D2 sora, a fájllista marad; az ajánlással egyezően | `L24.1-D1`, `P1`, `E2` |
| Q4 | Deploy- vagy health-check-bukásnál ki írja a kísérlet-blokk Visszaállítás sorát és a `FAIL` fejlécet — a validálás 10. lelete? | lezárva (2026-10-21) | **(a) a `run-tests.py --deploy-failure`**; az ajánlással egyezően | `L24.1-D7`, `P2`, `E9` |
| Q5 | A Felhasználó által elrendelt dev-teszt-kihagyás: (a) kimarad a körből; (b) szabályos út ebben a körben — a validálás 11. lelete | lezárva (2026-10-21) | **(b)** — az ajánlás (a) elutasítva; a 09 menete egy szűk ágon változik | `L24.1-D10`, `1.`, `8.` 4. |
| Q6 | Mikor szabad kihagyni: (a) csak környezeti hiba után (a `dev-test/` nyitott, környezeti hibaleírása mellett, gépi feltétellel); (b) bármikor, a 3/a negyedik választásaként? | lezárva (2026-10-21) | **(a)**, az ajánlással egyezően; a Felhasználó kérése: a dokumentáció is frissüljön | `L24.1-D10`, `P3`, `P4`, `E14`–`E17`, 9. |
| Q7 | Az előfeltétel-ellenőrzés bukásakor (a 3/a a megerősítés előtt megáll) felkínálható-e a kihagyás — a 2. validálási kör 5. lelete? | lezárva (2026-10-21) | **(b) nem**, csak sikeres előfeltétel után; az ajánlással egyezően | `L24.1-D10`, `E17` |
| Q2 | Milyen alakot kapjon a dev-teszt riportja: (a) a `deploy-log.md` bővül, a neve marad; (b) átnevezés `dev-test-report.md`-re, az új szakasszal; (c) új `dev-test-report.md` a `deploy-log.md` mellett? | lezárva (2026-10-20) | **(b)** — az ajánlással egyezően | `L24.1-D5`–`D9`, `P2`, `E8`–`E12` |

## 5. Végrehajtási csomagok

- **`P1` — A megállási ok és a `07` belépője** (`L24.1-D1`–`D4`). `pr-round.py`: az ujjlenyomat nélküli kör két útjának
  saját kulcsai (`_round_clean` és a `fresh`/`skip` kódváltozás-ága) és a doc-sync út ok-mondatának
  harmadik kulcsa (Q3), a D2 sora; `status-keys.json`
  (hu, en). T0: a `fresh-after-fix-loop` és a `skip-after-fix-loop` (`t0scripts.py:1249–1254`)
  ujjlenyomat nélküli esete az új okot várja (és a régi szöveg nem áll benne); a `_fr_repo`-ra
  (`t0scripts.py:983–1011`) épülő esetek ujjlenyomat nélküliek — elvárásuk az új okhoz igazodik, a
  fájlnév- és parancs-elvárások maradnak; új eset a doc-sync utáni útra (a `fresh-code-after` 2. esete,
  `t0scripts.py:1061–1065`, az új ok-mondatot és a D2 sorát várja, a fájllista marad; Q3), a kód-változásos útra és a D2 két ágára (számol /
  nem számol — a „nem számol” ág: a munkafában egy commit nélküli, beágyazott git-tároló (`git init`
  egy almappában), a `worktree_fingerprint()` ilyenkor `(None, None)` — scratchpadben mérve).
  `validate-gate-check.py --stage start`: a D4 `info` sora; T0-eset (ujjlenyomat nélküli zöld kör →
  a sor, `exit 0`; ujjlenyomatos kör → nincs sor; `--folder dev-test` → nincs sor; Kész `tasks.md` →
  pontosan egy sor).
- **`P2` — A dev-teszt riportja** (`L24.1-D5`–`D9`). A sablon (`lang/{hu,en}/09-merge.md`
  `deploy-naplo-sablon` → a riport fejléce és a kísérlet-blokk), a 09 (hu, en: `:12`, `:173`, `:190`,
  `:259`, a 3/d és 3/e lépés, a „bukás” és az „5.” pont, a záró üzenet linkje); `run-tests.py`: a
  kísérlet-blokk nyitása és a fejléc (D7), a `--deploy-failure` Visszaállítás sora és `FAIL` fejléce (Q4), a Dev-teszt szakasz a `--phase dev-test` futás végén (D6), a
  `--deploy-skip` az új fájlba; `report-gate-check.py` `check_deploy_skip()` az új névvel;
  `status-keys.json` (hu, en) a fájlnévvel és az új szakasz-címkékkel; a „deploy napló” fogalom a
  prózából is (a 09 `:197`, `:219`, `:223`, `:265`; `ds_skip_title` → a D5 címe; `report-gate-check.py:21`;
  a sablon címe); a hibaleírás „Mi bukott” hivatkozása a 09-ben és a `skills-{hu,en}/07-validate.md`
  `dev-test` mappás utasításában (D8). T0: zöld és bukott dev-teszt
  (a Dev-teszt szakasz a `results.json`-ból), második kísérlet (új blokk, az első változatlan), a deploy
  kihagyása (a kapu az új fájlból olvas), egy `deploy-log.md` jelenléte nem bukat.
- **`P3` — A dev-teszt kihagyása környezeti hiba után** (`L24.1-D10`). `failed-validation.py env-open`;
  `run-tests.py --user-skip` (a `--dev-test-attempt` mellett); `report-gate-check.py` a `<!-- user-skip -->`
  jelölős blokkra; `doc_parsers.py`: a környezeti hiba közös felismerése (a `phase-close.py` is ezt hívja); a 09 (hu, en): a 3/a negyedik választása a feltétellel, a 4. lépés megerősítő kérdése és a
  commit-üzenet, a záró üzenet, a `:49` „a ciklus a dev-teszttel zárul” mondat kiegészítése, a `:104` és
  `:315` (a környezeti hiba után a kihagyás is lehetséges út, a hibaleírást ekkor a kihagyás zárja), a
  `:321` (a 4. lépés belépője: „… vagy a Felhasználó környezeti hiba után kihagyta”), a `:171` és a 4.
  lépés közös jóváhagyásának kivétele, a sorrend és a folytatás szabálya;
  `failed-validation.py close --user-skip`; a megálló üzenet mondata; a sablon
  (`lang/{hu,en}/09-merge.md`: a megerősítés választásai, a merge-kérdés „dev-teszt nélkül” sora);
  `status-keys.json` (hu, en). T0: `env-open` (környezeti nyitott → 0, angol `none — environment error`
  → 0; kódhibás / lezárt / nincs / `nincs — drift-korlát` / a sablon ki nem töltött értéke / a
  környezeti után egy újabb kódhibás → 1),
  `close --user-skip` (a lezáró sor),
  `--user-skip` (feltétel mellett blokk és fejléc; nélküle `exit 2`, üres ok `exit 2`), a riport-kapu a
  `<!-- user-skip -->` jelölős blokknál; a `phase-close.py` meglévő esetei a közös függvénnyel is zöldek.
- **`P4` — Dokumentáció** (9. szakasz) és a meta-prompt összefoglalója (mindkét téma, a kihagyással).
- **`P5` — Záró futás.** `python3 tests/run-framework-test.py --auto --plan
  improvements/improvement-cycles/improve-list24.1.md`.

## 6. Elfogadási próbák

### A. téma

- **`E1`** — ujjlenyomat nélküli, `dirty: true` zöld kör: a `fresh` `exit 1`, a kimenetben az új ok
  (a kör ujjlenyomat nélkül készült, egyszer újra kell validálni) és a teendő-lista; a régi „nem tiszta
  munkafán futott” mondat egyedül nem áll; ugyanez a `skip`-re (`RUN:`).
- **`E2`** — ujjlenyomat nélküli, tiszta kör, utána kódváltozás: a `fresh` és a `skip` az új okot adja;
  ha a kör után doc-sync commit van, a `fresh` `prr_fresh_before_doc_sync` kimenetében a fájllista mellett
  az új ok-mondat és a D2 sora áll (Q3).
- **`E3`** — ujjlenyomatos körnél (a `fresh-after-fix-loop` és a `skip-after-fix-loop` első,
  ujjlenyomatos esetei) a kimenet változatlan; a `_fr_repo`-ra épülő, ujjlenyomat nélküli esetek
  elvárása az új okhoz igazodik, a fájlnév- és parancs-elvárások maradnak.
- **`E4`** — a D2 sora: számoló munkafán „számol”, nem számolón a jelentés parancsa.
- **`E7`** — a `07` belépője: ujjlenyomat nélküli legutóbbi zöld kör mellett a `--stage start` kimenetében
  a D4 sora, és nem állít meg (`exit 0`, ha más nem bukik); ujjlenyomatos körnél és `--folder dev-test`
  mellett nincs sor; Kész `tasks.md` és ujjlenyomat nélküli kör mellett pontosan egy ilyen sor áll.
- **`E5`** — a projekt esetének mása a scratchpadben: a `flowx-token-exchange-java` `558f22f` fájából a
  `cycle-10-dev-e2e-rest-tests` mappa, a `round-06` és a riport 6. fejezete nélkül, egy friss
  git-tárolóban (a forrásprojekt csak olvasva); ezen a `pr-round.py fresh` az új okot és a „számol”
  sort adja, a `validate-gate-check.py --stage start` a D4 sorát.

### B. téma

- **`E8`** — zöld dev-teszt (T0, scratchpad-ciklus): a `run-tests.py … --phase dev-test` után a
  `dev-test/dev-test-report.md` `Kísérlet 1` blokkjában a Dev-teszt szakasz a `results.json`
  kategóriáival és darabszámaival; a fejléc `PASS`.
- **`E9`** — bukott dev-teszt (a projekt esetének mása: egy távoli kategória 4 passed / 1 failed): a
  szakaszban a bukott tétel; a fejléc `FAIL`; a `--deploy-failure` után a Visszaállítás sora (a parancs,
  a kilépő kód, a `rollback.log` linkje). Health-check-bukásnál (a dev-teszt nem fut) a `--deploy-failure`
  után is `FAIL` a fejléc, és ott a Visszaállítás sora (Q4).
- **`E10`** — második kísérlet: új `Kísérlet 2` blokk, a `Kísérlet 1` bájtra változatlan; a fejléc a
  kísérletek számát 2-re írja.
- **`E11`** — a deploy kihagyása: a `--deploy-skip` sora a `dev-test-report.md` kísérlet-blokkjába kerül;
  a `report-gate-check.py --report-subdir test-report/dev-test` a kihagyást felismeri
  (`rg_deploy_skipped`); egy mellette álló régi `deploy-log.md` nem bukat, és nem olvasódik.
- **`E12`** — a régi név és fogalom eltűnt: `grep -rniE 'deploy-log|deploy napló|deploy naplój|deploy-napló|deploy log\b'
  prompts docs README.md README-HU.md ale-spec-directory-structure.md` → nincs találat.
- **`E13`** — a mutatók (D8): a `lang/{hu,en}/09-merge.md` záró üzenete a `dev-test-report.md`-re
  linkel; a sablon kísérlet-blokkjának utolsó sora a `validation-report.md`, illetve a
  `failed-validation-NN.md` felé mutat; a 09 és a `07-validate.md` hibaleírás-utasítása a riport
  kísérlet-blokkjára hivatkoztat (`grep`, mindkét nyelven).

- **`E14`** — `failed-validation.py env-open`: nyitott, `Javasolt fázis: nincs — környezeti hiba`
  hibaleírás mellett `exit 0` és az útvonal, az angol `none — environment error` mellett is; kódhibás
  (`06`), lezárt, hiányzó, `nincs — drift-korlát`, a sablon ki nem töltött értéke („nincs — környezeti
  hiba vagy a drift-korlát, ember dönt”), vagy a környezeti után egy újabb kódhibás hibaleírásnál
  `exit 1`.
- **`E15`** — `run-tests.py --dev-test-attempt … --user-skip "<ok>"`: a feltétel mellett új kísérlet-
  blokk a kihagyás sorával, a fejléc `kihagyva — <ok>`, a `DEPLOY_LAST_SUCCESS` változatlan; a feltétel
  nélkül vagy üres okkal `exit 2`, és a riport nem változik; a `close --user-skip` után a hibaleírás
  lezáró sorában a kihagyás és az ok áll.
- **`E16`** — a riport-kapu a `<!-- user-skip -->` jelölős legutolsó blokknál a dev-teszt artefaktumait
  nem kéri, és ezt okkal kiírja; a „nincs mit futtatni” `kihagyva` blokknál a mai szabályt adja.
- **`E17`** — a 09 (hu, en) a negyedik választást csak az `env-open` `exit 0`-ja mellett kínálja; a
  merge-megerősítés kérdése és a commit-üzenet „dev-teszt nélkül”-t mond; a kihagyás ágán a közös
  jóváhagyás rövidítése nem érvényes; a folytatás szabálya (`<!-- user-skip -->` + `version-bump.json`
  → a hiányzó lépések, majd a 4. lépés) a `:127` bekezdésében, a 3. lépés előtt áll; a megálló üzenet
  kihagyás-mondata a `:95` környezeti változatában és a `:111` farokban is megvan; az előfeltétel-bukás STOP-ja nem kínál
  kihagyást (Q7) (`grep`, mindkét nyelven).

### Mindkét téma

- **`E6`** — a kötelező ellenőrzések zöldek: `lang-parity-check.py` (+ `--strict`), `docs-tree-check.py`,
  `product-text-check.py --check`, `improvement-status.py --check`.

### 6.1 Tesztelés

A kör két script üzenetét (A. téma) és a dev-teszt riportjának alakját (B. téma: egy fájlnév, egy
gépileg írt szakasz, a kísérlet-blokkok) változtatja; a döntések (mikor érvényes egy kör, mikor bukik a
dev-teszt) nem változnak. Egy új, szűk ága is van a 09-nek (`L24.1-D10`: a dev-teszt kihagyása
környezeti hiba után); ennek feltételét (`env-open`), írását (`--user-skip`, `close --user-skip`) és
kapuját a T0 méri — az ág a végigfutásban nem érhető el (deploy-célt és környezeti hibát kíván). A tokenmentes rétegek (T0 + T1 + T1′) bizonyítják: a T0 `pr-round/*` esetei
mérik a megállás két útját és a D2 sorát, az új `run-tests`/`report-gate-check` esetek a riport
blokkjait és a kihagyást, a referencia-jegyzék a scriptek, a 09 és a `lang-keys.json` szándékolt
változását; az `env-open`, a `--user-skip` és a kapu `kihagyva` ága gépi feltétel, a T0 közvetlenül
méri. A végigfutás nem kell: a 09 dev-tesztje deploy-célt kér, amelyet a claude-os végigfutás nem
telepít, a riport írását a T0 a scriptek szintjén méri. Skip-felmentés nincs.

```framework-test
type: auto
skip_exemptions: []
```

`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list24.1.md`
(2026-10-20):

```text
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list24.1.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 608; becsült idő: 4.6 perc
```

## 7. Napló

- 2026-10-20 — felvétel a `main` `b10e609`-ről; a mérések (2. szakasz) és a reprodukció a projekten
  (csak olvasva); Q1 nyitva.
- 2026-10-20 — Q1 lezárva: (b) — a `07` belépője figyelmeztet, nem állít meg (`L24.1-D4`, `P1`, `E7`, a 9.
  szakasz egy sora); a dry-run ideje kiigazítva (4,6 perc).
- 2026-10-20 — második téma: a dev-teszt riportja (a Felhasználó kérdése a `cycle-10-dev-e2e-rest-tests`
  `dev-test/` mappájáról); mérés (2.2): a `deploy-log.md` sablonjában nincs dev-teszt szakasz, a
  `validation-report.md` csak hurok esetén készül. Q2 lezárva: (b) — `dev-test-report.md`
  (`L24.1-D5`–`D9`, `P2`, `E8`–`E12`); a dokumentáció `P3`, a záró futás `P4` lett.
- 2026-10-21 — validálás (`improvement-validator`, `improve-list24.1-validation.md`): 16 lelet. 13
  javítható átvezetve (a projekt mai állapota: a ciklus beolvadt, a második 09-futás felülírta a
  `deploy-log.md`-t; az `E5` scratchpad-másra; sorszámok; a D4 csak `--folder validate`, ismétlés
  nélkül; az `E3` és a `P1` T0-terve; a D7 kapcsolója `--dev-test-attempt`; a D6 `exit 2/3/4` és
  „nincs mit futtatni” esetei; a „deploy napló” fogalom a prózában; a 9. szakasz hiányai; `E13`). 3
  kérdésből döntés: Q3 (a) a D1 a doc-sync utáni útra is; Q4 (a) a `--deploy-failure` írja a
  Visszaállítás sorát és a `FAIL` fejlécet; Q5 (b) a dev-teszt kihagyása szabályos út — Q6 (a) csak
  környezeti hiba után (`L24.1-D10`, új `P3`, `E14`–`E17`); a dokumentáció `P4`, a záró futás `P5`.
- 2026-10-21 — 2. validálási kör: 14 lelet, 13 javítva (a D10 felismerése, jelölője, sorrendje,
  folytatása, `close --user-skip`, a közös jóváhagyás kivétele, a megálló üzenet; a D1 három kulcsa; a
  D7 `kihagyva` két jelentése; a 6.1; a 9. szakasz mérése és sorai), 1 kérdésből döntés: Q7 (b) —
  előfeltétel-bukásnál nincs kihagyás.
- 2026-10-21 — 3. (utolsó) validálási kör: 6 lelet, mind javítva (a folytatás szabálya a `:127`
  bekezdésébe, a hiányzó lépésektől; az `env-open` a `stop_next` sorrendjével, közös függvény a
  `doc_parsers.py`-ban, a sablon ki nem töltött értéke nem környezeti; a megálló üzenet a `:95`-ben is;
  a `P3` kapuja a jelölőre; a `P1` harmadik kulcsa); döntést kérő lelet nem maradt. A kör
  `Végrehajtásra kész`.
- 2026-10-21 — `P1` kész: a `pr-round.py` ujjlenyomat nélküli körre három új okot ad (`prr_run_no_fp_dirty`,
  `prr_run_no_fp_code_changed` — a `fresh` és a `skip` közös —, a doc-sync úton a `prr_fresh_no_fp_doc_sync`
  ok-mondat a változatlan fájllista alatt), mellé a D2 sora (`fingerprint_now_line`: `prr_fp_now_ok` /
  `prr_fp_now_missing`); a régi `prr_run_dirty`, `prr_run_code_changed`, `prr_fresh_code_changed` kulcs
  hívó nélkül maradt, törölve. A `fresh` döntése `no_fingerprint` jelzőt kap, a `reason` az ok-mondatot is
  hordozza. A `validate-gate-check.py --stage start --folder validate` új `info` sora
  (`vg_round_no_fingerprint`, `check_fingerprint`; a `check_revalidate` után, ismétlés nélkül). T0: a
  `fresh-code-after` két esete, a `fresh-after-fix-loop` és a `skip-after-fix-loop` ujjlenyomat nélküli esete
  az új okot várja (és a régi szöveget nem); új `pr-round/no-fingerprint-reason` (a `skip` kódváltozásos
  útja, a D2 „nem számol” ága egy commit nélküli, beágyazott git-tárolóval — mérve: a
  `worktree_fingerprint()` ilyenkor `None`) és `validate-gate-check/no-fingerprint` (`E7`). `E5`: a projekt
  `558f22f` fájából a ciklus mappája `round-06` és a riport 6. fejezete nélkül, friss tárolóban (a fő ág
  ott `master` — a `conventions.md` szerint): a `fresh` `exit 1` az új okkal és a „számol” sorral, a `07`
  belépője `exit 0`, pontosan egy ujjlenyomat-sorral (a Kész ciklus `check_revalidate` sora, a D4 sora
  ezért nem ismétlődik). Ellenőrzések: paritás (default, `--strict`), doksi-fa, termék szövege zöld; T0
  zöld; a referencia-jegyzék elfogadva (`--accept`: a 144 telepítésben a `pr-round.py`, a
  `validate-gate-check.py` és a `lang-keys.json` szándékolt változása).
- 2026-10-21 — `P2` kész: a dev-teszt riportja `dev-test-report.md`. A `doc_parsers.py` közös olvasója
  (`DEV_TEST_REPORT`, `DEPLOY_SKIP_MARK`, `USER_SKIP_MARK`, `dev_test_report_path`, `dev_test_attempts`,
  `last_dev_test_attempt`); a `run-tests.py` új `--dev-test-attempt <mappa>` kapcsolója nyitja a
  `## Kísérlet N — <időpont> — folyamatban` blokkot és írja a fejlécet (Eredmény, Kísérletek, Utolsó
  frissítés); a `--phase dev-test` a futás végén a legutolsó blokkba írja a gépi **Dev-teszt** szakaszt
  (`<!-- dev-test:begin -->`…`end` között — a 3/d helyben javítása utáni újrafutás ezt cseréli), `exit
  2/3/4`-nél a kilépő kóddal és a script első hibasorával (a hibakimenet másolatából), „nincs mit
  futtatni”-nál a terv okával és `kihagyva` fejléccel; a `--deploy-skip` és a `--deploy-failure` a
  legutolsó blokkba ír (a Visszaállítás sora, `FAIL` fejléc — Q4), blokk nélkül mind a három `exit 2` a
  kapcsoló nevével (`dtr_no_block`; a `--dry-run` nem kéri). A `report-gate-check.py` `check_deploy_skip`
  a legutolsó blokk jelölőjét nézi, a régi `deploy-log.md`-t nem olvassa. A 09 (hu, en), a sablon
  (`#dev-teszt-riport-sablon`, a régi `#deploy-naplo-sablon` helyett), a záró üzenet linkje, a „Mi
  következett” mutató (D8) és a hibaleírás *Mi bukott* hivatkozása; a `07-validate` **és** a
  `validate-quick-flow` `dev-test` sora (a másik út validálója ugyanazt a mappát kezeli — 7/o). **A lista
  egy rése, a végrehajtás pótolta:** a quick-flow `Dev-teszt kategóriák: nincs — <indok>` esetén a 09 eddig
  nem hívta a `run-tests.py`-t, így a D6 „a szakaszt a `run-tests.py` írja” nem teljesülhetett — a 09 most
  `--only` nélkül hívja, és a futtató a mező okával „nincs mit futtatni”-t ír (a projekt-tábla állandó
  `dev-test` készlete ilyenkor nem fut; T0 méri). A `ds_skip_title` kulcs hívó nélkül maradt (a
  `--deploy-skip` már nem hoz létre fájlt), törölve; a `rt_h152`, `rg_deploy_skipped`, `rg_c122` az új
  névvel. Az angol szakaszcím `Dev-test` (a nyelvi paritás a `f_dev_test` mező értékét várja), a
  `dtr_updated` angolul `Last updated` (a `f_last_updated` értéke). T0: `run-tests/dev-test-attempts`
  (`E8`–`E10`, a health-check-bukás is), `run-tests/dev-test-exit-codes` (a D6 `exit 3` és újrafutás, a
  „nincs mit futtatni”), `run-tests/dev-test-skip-gate` (`E11`); a meglévő dev-teszt és riport-kapu esetek
  zöldek. `E12` a `prompts/` fán: nincs találat (a doksi a `P4`-ben). `E13` grep-pel. Ellenőrzések: paritás
  (default, `--strict`), doksi-fa, termék szövege zöld; T0 zöld; a referencia-jegyzék elfogadva (a három
  script, a `lang-keys.json` és a 09 / `07-validate` / `validate-quick-flow` szándékolt változása). A
  `tests/script-calls/baseline-*.txt` (a `script_calls.py` kézi eszköze, a tesztkészlet nem futtatja) a
  `list23.3` óta 210 sorral elavult — ebben a körben nem írtam újra.
- 2026-10-21 — `P3` kész: a dev-teszt kihagyása környezeti hiba után. Közös felismerés:
  `doc_parsers.fv_phase_kind` (`06` → `08` → quick-flow → `drift` → `drift-limit` → `env` → `other`, a
  `phase-close.py` `stop_next` mai sorrendje); a `phase-close.py` ezt hívja (a viselkedése nem változott —
  új T0: `phase-close/stop-kinds`, hat besorolás, a sablon ki nem töltött értéke nem környezeti). A
  `failed-validation.py` új `env-open` alparancsa (a legmagasabb sorszámú leírás nyitott és környezeti →
  `exit 0`, a `path:` és a `Kiváltó ok:` sorral; különben `exit 1` az okkal) és a `close --user-skip "<ok>"`
  (a lezáró sor: „a dev-teszt a Felhasználó döntésére kimaradt — <ok> — <időpont>”; üres ok `exit 2`). A
  `run-tests.py --dev-test-attempt … --user-skip "<ok>"` maga is méri az `env-open` feltételt (`exit 2`,
  a riport nem változik), a blokk a kihagyás sorával és a `<!-- user-skip -->` jelölővel, a fejléc
  `kihagyva — <ok>`; a `--user-skip` a `--dev-test-attempt` nélkül `exit 2`. A `report-gate-check.py`
  `check_user_skip` a legutolsó blokk jelölőjére épít (a TR3-tábla előtt): az okot és a létező hibaleírás
  linkjét kéri, az artefaktumokat nem; jelölő nélküli blokknál a mai út. A 09 (hu, en): a `:49` kivétele,
  a `:104` és a kézi út bekezdése, a `:127` folytatási szabálya a 3. lépés előtt, a 3/a előfeltétel-bukása
  (Q7), a negyedik választás az `env-open` feltétellel, a közös jóváhagyás kivétele, új *A dev-teszt
  kihagyása környezeti hiba után* szakasz a (1)–(5) sorrenddel, a 4. lépés belépője és megerősítése, a
  beolvasztó commit harmadik bekezdése; a `lang/{hu,en}/09-merge.md`: a negyedik választás, a „dev-teszt
  nélkül” merge-kérdés, a záró üzenet, a megálló üzenet környezeti változata és a tartalék farok. (A
  magyar merge-kérdésben „kihagytuk”, nem „kimaradt” — a nyelvi paritás a `drift_reason_missed` státusz
  szavát látta volna benne.) T0: `failed-validation/env-open` (`E14`, nyolc eset), `failed-validation/
  close-user-skip`, `run-tests/dev-test-user-skip` (`E15`, `E16`), `phase-close/stop-kinds`. `E17` a 09
  szövegén grep-pel (hu, en). Ellenőrzések: paritás (default, `--strict`), doksi-fa, termék szövege zöld;
  T0 zöld (167 + 144); a referencia-jegyzék elfogadva (a négy script, a `lang-keys.json` és a 09 szándékolt
  változása).
- 2026-10-21 — `P4` kész: a 9. szakasz minden sora átvezetve, mindkét nyelven — `troubleshooting.md` (a
  `:26` tünete és teendője az ujjlenyomat nélküli körrel, az újravalidálással, a `07` belépőjének sorával;
  új sor a környezeti hiba utáni kihagyásra), `conventions.md` (`:97` az ok-mondat és a riport neve, `:124`
  a kihagyás sora és a feltételes negyedik választás), `cycle-artifacts.md` (`:34` a `dev-test-report.md`
  tartalma, a kihagyás, a `validation-report.md` szerepe), `quality-gates.md`, `alespec-sdlc.md` (a riport
  és a kihagyás mondata), `full-flow.md` (`:131` a kivétel, a folyamatábra negyedik választása),
  `skills-and-agents.md` (`:22`), `self-healing-loops.md` (`:243`), `process-diagram.md` (egy új él és
  csomópont: a kihagyás → „dev-teszt nélkül”), `ale-spec-directory-structure.md` (`:51`, `:149`, `:152`,
  `:174`, `:176`, a fa, `:397`). **A mérés a listán túl** egy oldalt talált: a `lightweight-flow.md`
  (hu `:157`, en `:156`) „a sor a deploy naplójába kerül” — átírva a riport nevére. A meta-prompt: a
  `list24.1` összefoglaló bekezdése, és a `pr-round.py`, `validate-gate-check.py`, `run-tests.py`,
  `report-gate-check.py`, `failed-validation.py`, `phase-close.py`, `doc_parsers.py` sora. `E12`:
  `grep -rniE 'deploy-log|deploy napló|deploy naplój|deploy-napló|deploy log\b' prompts docs README.md
  README-HU.md ale-spec-directory-structure.md` → nincs találat. `E6`: paritás (default, `--strict`),
  doksi-fa, termék szövege zöld; T0 zöld; a referencia-jegyzék elfogadva (a `.alespec-docs/` tíz oldala).
- 2026-10-21 — `P5` kész: a keret tesztje a kör tervével (`type: auto`), tiszta munkafán, a `df593dd`
  commiton — `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list24.1.md`
  → **zöld**, `tests/results/20261021T155811Z-auto/`: T0 + T1 + T1′, 617 pass · 0 fail · 0 skip, 7,6 perc.
- 2026-10-21 — a kör `Végrehajtás kész`.
- 2026-10-21 — a kör `Master merge kész`: beolvasztva a `main`-be (`--no-ff`); a Felhasználó döntése: most nincs release.

## 8. Végrehajtási utasítás

1. Csak validálás (`/asdev-validate-improvement improve-list24.1`) és a Felhasználó jele után.
2. Sorrend: `P1` → `P2` → `P3` → `P4` → `P5`; csomagonként egy commit (`fix|feat|docs: improve-list24.1 Pk — …`), a
   `-tasks.md` pipája és a Napló sora ugyanabban.
3. Csomagonként a tokenmentes szintek zöldek (`--type auto --level 0|1|1p`); a referencia-jegyzék
   szándékolt változása `--type auto --level 0 --accept`, a Naplóban megindokolva.
4. **Megállás:** ha egy próba szerint a döntés (L24.1-D3) mégis változna; ha a dev-teszt menete
   (deploy, health-check, hurok, hibaleírás) vagy a riport-kapu szabálya a `L24.1-D10` szűk ágán túl
   változna (pl. a kihagyás környezeti hiba nélkül is elérhetővé válna); vagy egy `L24.1-D*`-on kívüli
   döntés kell.
5. A zárás: `Végrehajtás kész`, az állapot-tábla újragenerálva.

## 9. Dokumentáció

Mérés: `grep -rnE 'pr-round.py fresh|nem tiszta munkafán|clean worktree|ujjlenyomat|fingerprint'` (A. téma)
és `grep -rniE 'deploy-log|deploy napló|deploy-napló|deploy log'` (B. téma; a validálás kiegészítette) a `docs/hu`, `docs/en` fán, a nyitólapokon, az
`ale-spec-directory-structure.md`-ben, a `framework-development.md`-ben és a meta-promptban (2026-10-20);
a D10 fogalmaira `grep -rniE 'három választ|three choices|csak zölden|only a green|dev-teszttel zárul|closes with the dev test|környezeti hib|environment error'`
ugyanott (2026-10-21, a validálás 2. köre).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/troubleshooting.md`, `docs/en/troubleshooting.md` | `:26` — „Az `/as-merge-deploy-test` a deploy előtt megáll” sor | a tünet oszlopba az új ok szövege („a kör ujjlenyomat nélkül készült”); a teendőben: az újratelepítés után egyszer újra kell validálni, a régi körök nem érvényesíthetők utólag | `L24.1-D1`, `D2` |
| `docs/hu/conventions.md`, `docs/en/conventions.md` | `:97` — a PR nélküli ciklusvég mérése | egy mondat: ujjlenyomat nélküli körnél a megállás ezt nevezi meg, és a mostani telepítés állapotát; a „deploy-log.md-be” → `dev-test-report.md` | `L24.1-D1`, `D2`, `D5` |
| `docs/hu/conventions.md`, `docs/en/conventions.md` | `:124` — „Ha a ciklus maga telepített” | a kihagyás sora a `dev-test-report.md` kísérlet-blokkjába kerül | `L24.1-D5`, `D7` |
| `ale-spec-directory-structure.md` | `:174` — a `validate-gate-check.py` sora | a start-szakasz `info` sora ujjlenyomat nélküli legutóbbi zöld körnél (`--folder validate`) | `L24.1-D4` |
| `docs/hu/troubleshooting.md`, `docs/en/troubleshooting.md` | `:26` — a teendő | egy félmondat: az `/as-validate` belépője is jelzi az ujjlenyomat nélküli kört | `L24.1-D4` |
| `docs/hu/quality-gates.md:88`, `docs/en/quality-gates.md:87` | a mappafa `dev-test/` sora | „deploy-napló” / „deploy log” → „dev-teszt riport (`dev-test-report.md`)” / „dev test report” | `L24.1-D5` |
| `ale-spec-directory-structure.md:153` (`pr-round.py`), `docs/{hu,en}/cycle-artifacts.md:39` (`code_fingerprint`) | — | **nem érintett, mérve**: a döntés nem változik, az okok szövegét nem idézik | — |
| `docs/*/self-healing-loops.md` (A. téma: a `07` belépője) | — | **nem érintett, mérve**: a `07` belépő-kapuját nem tárgyalja | — |
| `docs/hu/cycle-artifacts.md`, `docs/en/cycle-artifacts.md` | `:34` — a `test-report/dev-test/` sor | a `deploy-log.md` → `dev-test-report.md`, a tartalma (fejléc, kísérlet-blokkok, a gépi Dev-teszt szakasz, a riport-kapu sora, a mutató a hurok `validation-report.md`-jére és a hibaleírásra); egy mondat: a `validation-report.md` itt csak a hurok riportja | `L24.1-D5`–`D8` |
| `docs/hu/alespec-sdlc.md` `:265`, `docs/en/alespec-sdlc.md` `:271` | a PR nélküli ág bekezdése | a fő ág-ellenőrzés sora és a dev-teszt eredménye a `dev-test-report.md`-be kerül | `L24.1-D5`, `D6` |
| `docs/hu/full-flow.md`, `docs/en/full-flow.md` | `:288` — a folyamatábra kihagyás-sora | „a nyom a deploy-log.md-ben” → `dev-test-report.md` | `L24.1-D5` |
| `ale-spec-directory-structure.md` | `:149` (`run-tests.py`), `:176` (`report-gate-check.py`), `:374` (a fa), `:397` (a `test-report/dev-test/` sor) | az új név; a `run-tests.py` sorába a riport írása (D6, D7) és a `--user-skip` (a `--dev-test-attempt` mellett); a `report-gate-check.py` sorába a kihagyás blokkja (`<!-- user-skip -->`: az artefaktumok nem kellenek) | `L24.1-D5`–`D7`, `D10` |
| `docs/hu/full-flow.md`, `docs/en/full-flow.md` | `:131` — „csak zölden jön a merge”; `:286` — a megerősítés három választása (folyamatábra) | a kivétel: környezeti hiba után a Felhasználó kihagyhatja a dev-tesztet (okkal, „dev-teszt nélkül” merge-megerősítéssel); a folyamatábrán a negyedik, feltételes választás | `L24.1-D10` |
| `docs/hu/alespec-sdlc.md` `:265`, `docs/en/alespec-sdlc.md` `:271` | a PR nélküli ág bekezdése, a környezeti hiba mondata | egy mondat: környezeti hiba után a 09 újrafuttatásakor a dev-teszt kihagyható, a feltételt a `failed-validation.py env-open` méri | `L24.1-D10` |
| `docs/hu/conventions.md`, `docs/en/conventions.md` | `:124` — a megerősítés választásai | a negyedik, feltételes választás | `L24.1-D10` |
| `docs/hu/skills-and-agents.md`, `docs/en/skills-and-agents.md` | `:22` — az `/as-merge-deploy-test` sora | „három választást” mellé a feltételes negyedik; a „kézi visszaút” mondat kiegészítése a kihagyással | `L24.1-D10` |
| `docs/hu/cycle-artifacts.md`, `docs/en/cycle-artifacts.md` | `:34` — a `test-report/dev-test/` sor | a `kihagyva — <ok>` fejléc és a kihagyás kísérlet-blokkja; a hibaleírás lezárása a kihagyással | `L24.1-D10` |
| `docs/hu/self-healing-loops.md`, `docs/en/self-healing-loops.md` | `:243` — `failed-validation-NN.md` (a megállás nyoma) | egy mondat: a `dev-test/` környezeti hibaleírása mellett a 09 a kihagyást is felkínálja | `L24.1-D10` |
| `docs/hu/process-diagram.md`, `docs/en/process-diagram.md` | `:169` — a 09 környezeti hibájának éle | egy él: a kihagyás (okkal) → merge-megerősítés „dev-teszt nélkül” | `L24.1-D10` |
| `docs/hu/troubleshooting.md`, `docs/en/troubleshooting.md` | új sor | „a dev-teszt környezeti hiba miatt bukott, a környezet nem javítható időben” → a 09 újrafuttatása, a kihagyás választása okkal; a kód hibájánál nincs ilyen út | `L24.1-D10` |
| `ale-spec-directory-structure.md` | `:51` (a `09-merge-deploy-test.md` sora), `:152` (a `failed-validation.py` sora) | a feltételes negyedik választás; az `env-open` alparancs és a `close --user-skip` | `L24.1-D10` |
| `docs/hu/centralized-ci.md`, `docs/en/centralized-ci.md` | `:22` — az izolált út | **nem érintett, mérve**: a PR nélküli ágat csak megnevezi, a kivételt a `full-flow.md` írja le | — |
| `docs/hu/centralized-ci.md`, `docs/en/centralized-ci.md` | `:357` — a PR-kör kihagyása | **nem érintett, mérve**: a kihagyás szabálya nem változik, az ok szövegét nem idézi; a `deploy-log`-ot nem említi | — |
| `docs/*/skills-and-agents.md` (A. téma), `troubleshooting.md` (a `deploy-log`, `L24.1-D5`–`D9`), `quality-gates.md` (A. téma) | — | **nem érintett, mérve**: a `pr-round.py fresh`-t említik, az okok szövegét nem; a `deploy-log`-ot és a „deploy napló” fogalmat nem említik | — |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” | egy `list24.1` összefoglaló bekezdés (mindkét téma); a `:116` sor (a 09 prompt-fájlja) nem érintett | — |
| `improvements/framework-development.md`, `README.md`, `README-HU.md` | — | **nem érintett, mérve** (a `deploy-log`-ra nincs találat) | — |
