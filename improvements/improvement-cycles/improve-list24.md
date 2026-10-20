# `list24` — A keret tesztje: egyetlen olcsó, claude-os végigfutás a platform-mátrix helyett

> **Állapot:** `Master merge kész` (2026-10-20) — a `main`-be olvasztva, kiadás nélkül (a Felhasználó döntése)
> **Branch:** `improve-list24`
>
> **A cél** (a Felhasználó, 2026-10-19): *„a 24-es ciklusban a tesztelésen fogunk javítani. A
> jelenlegi, minden skill-t minden platformon végig tesztelünk, nem fenntartható, ezt ki fogjuk
> dobni. Helyette egy olyan minimális tokenszámmal futtatható tesztet fogunk készíteni, ami csak
> claude-dal fut, és végigvisz egy teszt fejlesztési ciklust egy olyan teszt környezetben, amit a
> teszt idejére hozunk létre, és minden ágat végignyom vele.”*
>
> Kiinduló pont: `main` `945e9ab`. A korábbi, félbehagyott `list24` (biztonsági szkennerek) és
> `list25` (GitHub Projects board) tervezetet a Felhasználó az
> `improvements/improvement-cycles/backup/` mappába tette (követetlen); a mappából e kör felvételi
> commitja törli őket (Q1).

## 1. A kör hatóköre

**Benne van:**

- egy új tesztréteg, a **végigfutás** (`E2E`): egyetlen fejlesztési ciklus a `claude` CLI-vel,
  Haiku 5.5-tel, alacsony effort-tal, a futás idejére épített eldobható projektben, öt ággal
  (`L24-D2`–`L24-D5`);
- a T2 (betöltés minden platformon) és a T3 (viselkedés minden skillre, minden platformon)
  kivezetése, a tárolt kiinduló állapotokkal (`tests/states/`), a generátorral
  (`tests/tools/make_states.py`) és a hatókör-számítással (`tests/lib/scope.py`) együtt (`L24-D6`);
- a `framework-test` terv egyszerűsítése, a `can-merge` kapu és a fejlesztői skillek
  igazítása (`L24-D7`, `L24-D8`);
- a fejlesztői dokumentáció (9. szakasz).

**Nincs benne:**

- a tokenmentes rétegek (T0, T1, T1′) tartalma — változatlanul maradnak (Q3), csak a
  T2/T3-hoz kötött részeik (a `T0/states/*`, a `T0/completeness` T2/T3 sorai) esnek ki;
- a többi platform (`codex`, `agy`, `cursor`, `copilot`) és a CI-ágensek viselkedési tesztje —
  a telepítésüket a T0/T1 továbbra is méri;
- a `ci-run-review-merge.sh --local` PR-köre (a mai T3-ban) — a központosított lezárást a
  `09a`/`09b` ág fedi (`L24-D4`);
- a mellék-skillek (`brainstorm`, `cycle-status`, `export-doc`, `manual-test-plan`,
  `report-bug`, `report-alespec-issue`, `run-tests`, `synchronize-cycle`, `version`, `help`) —
  Q2: a betöltésüket a T0 fája és frontmatter-ellenőrzése fedi;
- a mai T3 további változatai — az `EX1` (korlátozott engedély, `tests/lib/t3.py:35–61`), a
  `00-project-setup.mag`/`.request`, a `02-write-spec.mind-ok`, a `report-bug.not-a-bug` — Q2:
  nem a végigfutás ágai;
- a termék (`prompts/`, telepítők, `docs/`) — a kör csak a `tests/`, az `improvements/` fát és
  az `ale-spec-directory-structure.md`-t írja.

## 2. A mért állapot (2026-10-19, `main` `945e9ab`)

**A mai tesztkészlet** (`improvements/framework-development.md:117–213`):

- 8857 sor Python a `tests/`-ben (`wc -l tests/*.py tests/lib/*.py tests/tools/*.py`), ebből
  `t0scripts.py` 3932, `t2.py` 464, `t3cases.py` 441, `scope.py` 382, `t3core.py` 311, `t3.py`
  197, `make_states.py` 99;
- `python3 tests/run-framework-test.py --type full --dry-run`: **1221 eset**, 6 platform × 4
  nyelvpár × (izolált + 5 CI-ágens) = 144 telepítés; becslés 38 perc — a T2/T3 párhuzamosan,
  platformsoronként;
- a tárolt kiinduló állapotok: `tests/states/` 13 mappa (`fixture`, `after-00` … `after-09`,
  `after-qf`), 952 KB git-bundle; az előállításuk a `make_states.py` valódi futása;
- a válaszlapok: 56 fájl a `tests/answers/`-ben;
- a `T0/states/<állapot>/<nyelv>` esetek az állapotokat a mai kapukon mérik
  (`tests/lib/t0.py:18`, `:711`); a `T0/completeness` T2/T3-esetet kér minden skillre,
  subagentre, platformra, CI-ágensre (`tests/lib/catalog.py:51–72`).

**Egy teljes lánc költsége a `claude`-on** (a `tests/results/make-states/*.log` `result`
eseményeiből, `total_cost_usd`, `duration_ms`):

| lépés | en USD | en perc | hu USD | hu perc |
|---|---|---|---|---|
| `00-project-setup` | 0,81 | 1,2 | 1,09 | 1,6 |
| `01-add-cycles` | 0,50 | 0,6 | 0,55 | 0,6 |
| `02-write-spec` | 0,81 | 1,1 | 0,86 | 1,3 |
| `03a-write-code-plan` | 1,24 | 2,2 | 1,13 | 1,6 |
| `03b-write-test-plan` | 1,63 | 3,0 | 1,75 | 3,2 |
| `04-write-tasks` | 1,06 | 1,4 | 0,95 | 1,1 |
| `05-analyze` | 2,14 | 3,3 | 2,70 | 5,3 |
| `06-implement` | 0,93 | 1,7 | 1,13 | 1,8 |
| `07-validate` | 2,24 | 3,7 | 2,18 | 3,9 |
| `08-doc-sync` | 1,82 | 5,4 | 2,25 | 7,4 |
| `09-merge-deploy-test` | 0,56 | 0,8 | 0,59 | 0,9 |
| `quick-flow` | 0,90 | 1,8 | 1,00 | 2,4 |
| **összesen** | **14,7** | **26,3** | **16,2** | **31,2** |

- a fő munkamenet minden lépésben `claude-opus-5-5`: a T3 nem ad át `--model`-t
  (`tests/lib/t3core.py:170–176`, `cli_argv(combo.platform, prompt)`), így a gép alapmodellje
  fut; a T2 fő modellje `haiku` (`tests/lib/config.py`, `T2_MAIN_MODEL`);
- a subagentek a telepített frontmatter modelljével futnak (a naplókban `claude-opus-4-8`,
  `claude-sonnet-5`, `claude-haiku-4-5-20251001`; a forrás `prompts/models.json:189–200`) — a
  fő modell cseréje őket nem érinti;
- a T3 egy esetének mért ideje a `claude`-on 26–647 s (`tests/results/case-times.json`).

**A `claude` CLI** (`claude --version`: 2.1.303; `claude --help`): `--model <alias|id>`,
`--effort low|medium|high|xhigh|max`, `--max-budget-usd <összeg>` (csak `--print` mellett),
`--fallback-model`. A subagentek effort-szintjének állíthatósága nincs mérve — a `P1` méri.

**A mai T3 ágai** (`tests/lib/t3cases.py`): a `CHAIN` (`00` → `09`), a `SIDE_CHAIN`
(`quick-flow`, `after-00`-ról), az `EXTRA`-ban többek közt a `small-change` két változata
(`small-change`, `small-change.size`), a `validate-quick-flow` (`after-qf`-ről), a `09a-create-pr`
és a `09b-merge` (`after-08`-ról); előkészítő horgok: `PREPARE` (`:440` — `pr_mode`, `open_pr`,
`suspend`, `incomplete_input`, …). Önjavító hurkot kiváltó, beültetett hiba nincs: a `05` és a
`07` javító köre csak akkor fut, ha a modell maga hibázik.

**A kapu és a skillek kötése:**

- `improvements/scripts/improvement-gate.py:37–41`, `:408–447`: a `can-merge` egy zöld,
  nem `dev` futást kér erre a listára a `tests/results/` alatt;
- a `framework-test` blokk értelmezője `tests/lib/plan.py` (`KEYS`: `type`, `paths`, `extra`,
  `skip_exemptions`, `refresh_states`; `LAYERS` T0–T3);
- a fejlesztői skillek hivatkozásai: `asdev-common.md:58–59`, `:127`, `:139–156`;
  `asdev-create-improvement-spec/SKILL.md:73–77`; `asdev-impl-improvement-from-spec/SKILL.md:55–57`,
  `:91–99`; `asdev-merge-and-release/SKILL.md:28`; `asdev-report-bug/SKILL.md:56–58`;
  `asdev-create-spec-from-issue/SKILL.md:75–77`; `agents/improvement-validator.md:64–69`;
  `improvements/README.md:82`.

## 3. Döntések

- **`L24-D1` — Egy új réteg, a végigfutás (`E2E`).** A `tests/run-framework-test.py` rétegei:
  T0, T1, T1′ (tokenmentes) és `E2E` (tokenes). A kézi típusok: `--type auto` (T0 + T1 + T1′)
  és `--type e2e` (az `auto` + a végigfutás); a `smoke`, a `regression` és a `full` megszűnik.
  A szűkítő `--level 0|1|1p|e2e` a tesztkészlet fejlesztéséhez marad (`dev` típus). A kapcsolók:
  `--auto` | `--type auto|e2e`, `--plan`, `--dry-run`, `--lang hu|en` (csak `e2e`), `--model`
  (`dev`), `--level 0|1|1p|e2e`, `--accept` (`--type auto --level 0 --accept` — a referencia-jegyzék
  elfogadása, a mai `--type smoke --level 0 --accept` helyett); a `--platform` megszűnik; a
  `--prompt-lang`/`--project-lang` a T0/T1 szűkítésére marad; a `--skill` az `e2e` lépéseinek
  szűkítésére marad (`dev`).
- **`L24-D2` — Modell: Haiku 5.5, alacsony effort, mindenhol (Q1′).** A fő munkamenet
  `claude -p … --model haiku --effort low --max-budget-usd <a megmaradt keret>`; a subagentek
  frontmatterét a futtató az eldobható projektben, a telepítés után írja át: a `model:` mezőt
  `haiku`-ra, az `effort:` mezőt `low`-ra (a telepített ágensekben ma 7 `low`, 3 `medium`, 2
  `high`); a termék `models.json`-ja nem változik. A `P1` csak azt méri, hogy a CLI tartja-e az
  `effort:` értéket; ha nem, a `framework-development.md` kimondja. A tényleges modellt a futtató a
  CLI eseményeiből (`system` és `result` → `modelUsage`) olvassa ki, és **bukik**, ha bármelyik
  hívás modell-azonosítója nem `claude-haiku-5-5` (pontos egyezés: egy átíratlan
  `claude-haiku-4-5-20251001` is bukás). Ha egy lépés Haikuval piros, a futás piros — a végrehajtó
  nem vált magától nagyobb modellre; a diagnózishoz a `--model <alias>` kapcsoló van (`dev` futás,
  a körhöz nem számít).
- **`L24-D2b` — Költségkeret: legfeljebb 2 USD a teljes futásra (Q5).** A keret a
  `config.E2E_BUDGET_USD = 2.0`; lépésenkénti keret nincs. A futtató a lépések `total_cost_usd`-jét
  összesíti, és minden hívásnak a megmaradt keretet adja `--max-budget-usd`-ként (a párhuzamos
  ágaknál a megmaradt keret az ágak között egyenlően osztva). Ha a keret elfogy, a futás piros
  („a költségkeret elfogyott: <összeg> / 2,00 USD, <lépés>”), a le nem futott lépések listájával.
  A `summary.md` lépésenként és összesítve mutatja a költséget és az időt.
- **`L24-D3` — A környezet a futás idejére épül, semmi nincs tárolva.** A futás egy ideiglenes
  mappában: a `tests/fixture/` másolata → `git init` + kezdő commit → egy helyi, munkafa nélküli
  tároló (`git init --bare`) `origin`-ként → `install.sh --platform claude --prompt-lang <L>
  --project-lang <L> --path <mappa> --force --sdd-mode isolated` a forrásmásolatból → a
  subagent-frontmatterek átírása (`L24-D2`) → a `gh`-csonk (`tests/tools/gh`) a `PATH` elején. A
  `tests/states/`, a `make_states.py` és a `T0/states/*` megszűnik; a lánc minden lépése az előző
  lépés valódi kimenetéről indul. Bukásnál a mappa megmarad (az útja a naplóban).
- **`L24-D4` — Az ágak: 1–5 egy futásban (Q2).**
  1. a teljes út izolált lezárással: `00` → `01` → `02` → `03a` → `03b` → `04` → `05` → `06` →
     `07` → `08` → `09`; ebben az ágban, a `05` és a `07` előtt állnak a beültetett hibák
     (5. ág);
  2. a központosított lezárás: a `08` utáni állapot másolatán `pr_mode` → `09a-create-pr` →
     `09b-merge` a `09a` kimenetén (`open_pr` nélkül — a PR-t a `09a` nyitja);
  3. a másik út: a `00` utáni állapot másolatán `quick-flow` → `validate-quick-flow`;
  4. az apró út: a `00` utáni állapot két külön másolatán `small-change` (elfogadott) és
     `small-change.size` (kódírás előtt elutasít);
  5. az önjavító hurkok beültetett hibával (`L24-D5`).

  Az ellenőrzések a mai T3-esetekéi (`tests/lib/t3cases.py` `checks` — kapu, mező, fájl, commit,
  tiszta munkafa), átemelve; a válaszlapok a meglévők közül azok, amelyeket ezek a lépések
  használnak.
- **`L24-D5` — A javító hurkot beültetett hiba indítja.** A `05` előtt a futtató a `tasks.md`-ből
  egy task sorát törli, így egy terv-azonosítóhoz nem tartozik task — ezt az `analyze-gate-check.py`
  mechanikusan jelzi („ID task nélkül”). A `07` előtt a `06` utáni kódban egy függvény visszatérési
  értékét rontja el, így egy meglévő egységteszt elbukik (`python3 -m unittest`). A `P2` ezt a két
  jelöltet megerősíti; ha két próbából egyszer sem indul a hurok, a 8.4 megállása érvényes. Az
  ellenőrzés a hurok nyoma a lemezen, és a lépés végül zöld:
  - `05`: az `analyze/analyze-report.md`-ben legalább két `### <an_iteration>` blokk (a cím a
    `prompts/lang/status-keys.json` `an_iteration` kulcsa a projektnyelv szerint — `Iteráció` /
    `Iteration`), az első `FAIL` eredménnyel, és az `analyze-gate-check.py --report-only` zöld;
  - `07`: a `failure-counter.json`-ban legalább egy bukott kör, a `validation-report.md`-ben
    legalább két `## <round>` blokk (a cím a `status-keys.json` szerint — `Kör` / `Round`).

  Beültetett hiba nélkül a hurok nem tesztelt ág.
- **`L24-D6` — A T2 és a T3 kivezetése.** Törlődik: `tests/lib/t2.py`, `t3.py`, `t3core.py`,
  `t3cases.py` (a használt részük az új `tests/lib/e2e.py`-ba költözik), `tests/lib/scope.py`,
  `tests/lib/fixture.py` (az állapot-bundle olvasója; a `t3core`-t és a `t3cases`-t importálja),
  `tests/tools/make_states.py`, `tests/states/`, a nem használt válaszlapok, a `config.py`
  többi platformra és a T2/T3-ra vonatkozó beállításai (`PLATFORM_PARALLELISM` platformsorai,
  `CLI` a `claude` kivételével, `CLI_RESTRICTED`, `T2_*`, `T3_*`, `LEGACY_*` T2/T3 része), a
  `cases.py` réteg-táblája (`:19`, `:32–36`, `:150`: T2/T3 → `E2E`), a `run-framework-test.py`
  T2/T3 részei (`:7–12` docstring, `:38–51` aliasok, `:124–139` `extra_scope`), a `t1.py:121` és a
  `tests/tools/gh:2` T3-megjegyzése, a `catalog.py` T2/T3 teljesség-sorai és a `T0/states/*`
  esetek. A T0, T1, T1′ esetei a `T0/states/*` és a `T0/completeness` T2/T3 sorainak kivételével
  változatlanok; új eset csak az `E6` kapu-esete (`T0/scripts/improvement-gate/can-merge-plan-type`).
- **`L24-D7` — A végigfutás csak kérésre fut (Q4).** A kör tesztterve a `### 6.1 Tesztelés`
  blokkjában `type: auto` vagy `type: e2e`; az `--auto` futás mindig T0 + T1 + T1′ (tokenmentes),
  a végigfutás csak `type: e2e` tervnél vagy kézi `--type e2e`-re indul. A `can-merge` a terv
  típusának megfelelő zöld futást kéri (`e2e` tervnél egy zöld `e2e` futást). A terv mezői:
  `type` és `skip_exemptions`; a `paths`, az `extra` és a `refresh_states` megszűnik (a
  `scope.py`-val együtt) — a hatókör már nem fájlfüggő. **Átmenet (Q6):** a `plan.py` a régi
  kulcsokat figyelmeztetéssel elfogadja és figyelmen kívül hagyja, így egy régi alakú blokk nem
  `PlanError`.
- **`L24-D8` — Egy nyelvpár futásonként.** A végigfutás alapból `hu-hu` (a prompt- és a
  projektnyelv azonos); `--lang en` az `en-en` párt futtatja. A két nyelv paritását a T0 és a
  `lang-parity-check.py` őrzi.
- **`L24-D9` — Idő.** A végigfutás az 1 órás határidőn belül fut (`HARD_DEADLINE_SECONDS`
  változatlan); a fő lánc sorban, a 2–4. ág a közös pontjáról párhuzamosan indul. A becslést a
  `case-times.json` új, `E2E/…` kulcsai adják.

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| Q1 | Mi legyen a régi, félbehagyott `list24`/`list25` tervezettel? | lezárva (2026-10-19) | a felvételi commit törli őket a mappából; a `backup/` követetlen marad | fejléc, A. felvétel |
| Q1′ | Haiku alacsony effort-tal, vagy drágább modell és gyorsítás? (a Felhasználó kérdése) | lezárva (2026-10-19) | **Haiku, alacsony effort**, mérés nélküli döntés; az ajánlás (mérés, Sonnet alapból) elutasítva | `L24-D2` |
| Q2 | Mely ágakat vigye végig a teszt? | lezárva (2026-10-19) | 1–5: teljes út, központosított lezárás, quick-flow, small-change, a két hurok beültetett hibával; a mellék-skillek kimaradnak | `L24-D4`, `L24-D5` |
| Q3 | Mi marad a mai tesztkészletből? | lezárva (2026-10-19) | T0 + T1 + T1′ marad; T2, T3, az állapotok és a generátor kimegy | `L24-D6` |
| Q4 | Mikor fusson a végigfutás, mit kérjen a `can-merge`? | lezárva (2026-10-19) | **csak kérésre**; a záró kapu a T0 + T1 + T1′-t kéri, `e2e` tervnél az `e2e` futást | `L24-D7` |
| Q5 | Mekkora a végigfutás költségkerete? (validálás, #9) | lezárva (2026-10-19) | **legfeljebb 2 USD a teljes futásra**; lépésenkénti keret nincs | `L24-D2b`, `P1` megállása |
| Q6 | Hogyan írja át a `P3` a lista saját `6.1` blokkját a validálás után? (validálás, #15) | lezárva (2026-10-19) | a `plan.py` a régi kulcsokat tűri; a blokkban csak a `type` változik; a 8. pont kimondja, és megszakadásnál újravalidálás | `L24-D7`, `P3`, 8. |

## 5. Végrehajtási csomagok

- **`P1` — A végigfutás váza és a Haiku-mérés** (`L24-D1`–`L24-D3`, `L24-D2b`, `L24-D8`). Új
  `tests/lib/e2e.py`: a környezet építése, a `claude` hívás (`--model haiku --effort low
  --max-budget-usd <megmaradt keret>`), a subagent-frontmatterek átírása, a modell-ellenőrzés az
  eseményfolyamból (pontos `claude-haiku-5-5`), a költség összesítése és a keret, az idő; a
  `config.py`-ban az `E2E_*` beállítások; a `run-framework-test.py` `--level e2e` aliasa és a
  `cases.py` `E2E` rétege. A modell-ellenőrző egységpróbája tokenmentesen, egy rögzített
  eseményfolyamon (benne `claude-sonnet-5` → piros a modell nevével). Mérés: a CLI tartja-e a
  subagent-frontmatter `effort:` értékét; a `00` → `01` → `02` lánc Haikuval zöld-e, és mennyibe
  kerül (`--level e2e`, `dev`); ebből a teljes futás kivetített költsége (az Opus-táblázat lépés-arányai
  szerint, 2. szakasz). Az eredmény (zöld/piros, USD, perc, a kivetítés) a Naplóba. **Megállás:**
  ha a `00`–`02` Haikuval két próbából kétszer piros keret-hiba nélkül, vagy a kivetített költség
  2 USD fölött van — a végrehajtás megáll, és a Felhasználó dönt (modell vagy vágás).
- **`P2` — A lánc és az ágak** (`L24-D4`, `L24-D5`, `L24-D9`). A fő lánc a `09`-ig, a 2–4. ág
  elágazása (állapotmásolat a közös pontról, párhuzamos indítás, a keret megosztása), a beültetett
  hibák a `05` és a `07` előtt, a hurok-ellenőrzések; az ellenőrzések átemelése a `t3cases.py`-ból;
  a használt válaszlapok (`hu`, `en`).
- **`P3` — A régi rétegek kivezetése** (`L24-D6`, `L24-D7`). A törlések; a `run-framework-test.py`
  régi típusainak és rétegeinek törlése és a kapcsolók (`L24-D1`); a `plan.py` új kulcskészlete
  (`type`, `skip_exemptions`), típusai (`auto`, `e2e`) és a régi kulcsok tűrése (Q6); a
  `catalog.py`/`t0.py` T2/T3 és `states` részei. E lista `6.1` blokkjában a `type: auto` sor
  `type: e2e`-re változik (Q6, 8.).
- **`P4` — A kapu és a fejlesztői skillek** (`L24-D7`). `improvement-gate.py can-merge` (a
  terv típusa szerinti zöld futás) + T0-eset `T0/scripts/improvement-gate/can-merge-plan-type`
  (a `improvement-gate/issues` mintájára, `tests/lib/t0scripts.py`); `asdev-common.md` (3. tábla,
  6. sablon); az `asdev-create-improvement-spec`, `asdev-report-bug`, `asdev-create-spec-from-issue`,
  `asdev-impl-improvement-from-spec`, `asdev-merge-and-release` skill és az
  `improvement-validator` ágens tesztelési lépései.
- **`P5` — Dokumentáció** (9. szakasz): `framework-development.md` 1., 5. tábla és 6. szakasz,
  meta-prompt, `improvements/README.md`, `ale-spec-directory-structure.md`.
- **`P6` — Záró futás.** `python3 tests/run-framework-test.py --auto --plan
  improvements/improvement-cycles/improve-list24.md` (a terv `type: e2e` → T0 + T1 + T1′ +
  végigfutás `hu-hu`); az azonosító, a költség és az idő a Naplóba.

## 6. Elfogadási próbák

- **`E1`** — `python3 tests/run-framework-test.py --type e2e --dry-run` kiírja a fő láncot és a
  2–4. ágat a lépéseikkel, a nyelvpárt (`hu-hu`), a modellt (`haiku`, `low`) és a becsült időt;
  a T2/T3 nem szerepel.
- **`E2`** — a `P6` futás zöld; a `summary.md` lépésenként és összesítve mutatja a költséget
  (USD) és az időt; az összköltség legfeljebb 2,00 USD; a futás 60 percen belül.
- **`E3`** — a `P6` futás eseményfolyamában minden hívás modellje Haiku (a fő munkamenet és a
  subagentek is); ellenpróba tokenmentesen (a `P1` egységpróbája): a modell-ellenőrző egy rögzített
  eseményfolyamon (benne `claude-sonnet-5`) pirosat ad a modell nevével.
- **`E4`** — a hurkok (`L24-D5`): a `05` után az `analyze/analyze-report.md`-ben ≥ 2
  `### <an_iteration>` blokk, az első `FAIL`, és az `analyze-gate-check.py --report-only` zöld; a
  `07` után a `failure-counter.json`-ban ≥ 1 bukott kör, a `validation-report.md`-ben ≥ 2
  `## <round>` blokk (a címek a `status-keys.json` szerint, a projektnyelven); mindkét lépés
  végül zöld.
- **`E5`** — `python3 tests/run-framework-test.py --auto --dry-run --plan <egy type: auto terv>`:
  csak T0, T1, T1′ esetek, a végigfutás nem; a futás tokent nem fogyaszt.
- **`E6`** — `improvement-gate.py can-merge`: `type: auto` tervnél egy zöld `auto` futás elég;
  `type: e2e` tervnél `auto` futással `exit 1` a hiányzó végigfutás megnevezésével, zöld `e2e`
  futással `exit 0` — az új T0-eset `T0/scripts/improvement-gate/can-merge-plan-type`
  (eldobható git-tárolóban, a `improvement-gate/issues` mintájára) zöld.
- **`E7`** — nincs `tests/states/`, `tests/tools/make_states.py`, `tests/lib/{t2,t3,t3core,t3cases,scope}.py`;
  `git grep -nE '\bT2\b|\bT3\b|make_states|tests/states|refresh_states|run-framework-test\.py --type (smoke|regression|full)' -- tests improvements ale-spec-directory-structure.md ':!improvements/improvement-cycles'`
  a meta-prompt „A promptok aktuális állapota” szakaszán (a körök történeti összefoglalóin) kívül
  nem talál.
- **`E8`** — `python3 tests/run-framework-test.py --type e2e --lang en --dry-run` az `en-en` párt
  mutatja.
- **`E9`** — a kötelező ellenőrzések zöldek: `lang-parity-check.py` (+ `--strict`),
  `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check`.

### 6.1 Tesztelés

A kör a tesztkészletet magát cseréli le, ezért a záró futás a **saját új futtatójával** fut: a
`P3`-ban a blokk `type: auto` sora `type: e2e`-re változik (Q6 — a többi kulcsot az új `plan.py`
figyelmeztetéssel tűri), és a `P6` a végigfutást is lefuttatja (`E2`–`E4`) a T0 + T1 + T1′ mellett. Skip-felmentés
nincs. Kiinduló állapotot nem kell frissíteni — a `tests/states/` megszűnik.

A blokk addig a **mai** alakban áll, hogy a mai futtató értelmezze. A mai `--auto --dry-run`
számolt hatóköre (lent) a `tests/` változása miatt az érintett rétegek teljes futása — ez a
régi futtató becslése, a kör végén nem ez fut.

```framework-test
type: e2e
paths:
  - tests/run-framework-test.py
  - tests/lib/
  - tests/tools/
  - tests/states/
  - tests/answers/
  - improvements/scripts/improvement-gate.py
  - improvements/improvement-prompts/
  - improvements/framework-development.md
  - improvements/meta-improve-prompts.md
  - improvements/README.md
  - ale-spec-directory-structure.md
  - improvements/improvement-cycles/improve-list24.md
extra: []
skip_exemptions: []
refresh_states: []
```

A mai futtató kimenete, rövidítve (`python3 tests/run-framework-test.py --auto --dry-run --plan
improvements/improvement-cycles/improve-list24.md`, 2026-10-19):

```text
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list24.md
  mátrix: 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  a futtató számolta hatókör: teljes mátrix (T0–T3 minden skillre, minden platformon, a négy nyelvpáron)
  a terv hatóköre: T0; T1; T1′
  a terv szűkebb a számoltnál → a bővebb fut
  ténylegesen fut: teljes mátrix (T0–T3 minden skillre, minden platformon, a négy nyelvpáron)
  a terv paths: mezőjén kívül módosítva: improvements/improvement-cycles/backup/… (követetlen, négy fájl), improvements/improvement-status.md, …
  esetek: 1221; becsült idő: 38.0 perc
  okok: … (rövidítve: a `tests/` változása miatt a teljes mátrix; a többi fájl dokumentáció → a „mindig” sor)
```

## 7. Napló

- 2026-10-19 — felvétel a `main` `945e9ab`-ről; a mérések (2. szakasz); Q1–Q4 lezárva; a régi
  `list24`/`list25` tervezet törölve a mappából (a `backup/`-ban követetlenül megvan).
- 2026-10-19 — validálás (`improvement-validator`, `improve-list24-validation.md`): 22 lelet; 20
  javítva a listában és a `-tasks.md`-ben, 2 kérdésből döntés — Q5 (2 USD a teljes futásra →
  `L24-D2b`), Q6 (a `6.1` blokk átírása a `P3`-ban → `L24-D7`, 8.5); `Végrehajtásra kész`.
- 2026-10-19 — `P1` (váz): új `tests/lib/e2e.py` (a környezet a futás idejére: fixture-másolat,
  `git init`, csupasz `origin`, `install.sh --platform claude`, a 12 subagent frontmatterje
  `model: haiku`/`effort: low`-ra, a `gh`-csonk a `PATH` elején; a lépések a szülőjükre várnak, az
  ág az elágazási pont másolatán indul; a `claude -p … --model haiku --effort low
  --max-budget-usd <a megmaradt keret>`; a modell-ellenőrzés a `system`, az `assistant` — a
  subagenteké is — és a `result`/`modelUsage` eseményekből, pontos `claude-haiku-5-5`; a költség
  a `total_cost_usd` összege, a keret a teljes futásra, a párhuzamos lépések között osztva; az
  `E2E/<pár>/total` összesít), `config.E2E_*`, a `cases.py` `E2E` rétege, a `runner.py` `e2e`
  sora (kritikus út szerinti becslés, a lépés saját ideje a `case-times.json`-ba), a
  `run-framework-test.py` `--level e2e`, `--lang`, `--model` kapcsolója, a `--dry-run` lánc-leírása
  és a `summary.md` lépésenkénti költség-táblája; a lánc egyelőre a `00`–`02` (a többi a `P2`). A
  telepítés a repó gyökeréből fut `--path`-szel (a lista „forrásmásolata” helyett): a `--path`-os
  telepítés a repóba nem ír (`framework-development.md` 6.2), és így a telepítés a forrás
  commitját rögzíti. Próbák: az `E2E/model-check` tokenmentesen zöld (a `claude-sonnet-5`
  subagent a nevével bukik, a tiszta Haiku-folyam zöld, az átíratlan `claude-haiku-4-5-20251001`
  bukik); a környezet tokenmentesen felépül (12 subagent átírva, az elágazás az `origin`-t
  átállítja); `--type smoke --level e2e --skill 02-write-spec --dry-run` a `00 → 01 → 02` láncot,
  a `hu-hu` párt, a `haiku`/`low` modellt és a 2 USD-s keretet mutatja; `--level 0` 312 pass;
  lang-parity (+ `--strict`), docs-tree, product-text zöld. **Megállás:** a Haiku-mérés
  (`00`–`02`) élő `claude --dangerously-skip-permissions` hívás, amelyet a munkamenet auto
  módja nem enged az ágensnek — a Felhasználó futtatja (`! python3 tests/run-framework-test.py
  --type smoke --level e2e --skill 02-write-spec`); az eredmény és a kivetítés a következő
  sorba kerül, utána a `P1` pipája.
- 2026-10-19 — `P1` (mérés): az első próba a futtató hibáján bukott, nem a Haikuén — a `00`
  zöld volt (0,05 USD), de a telepítő `.gitignore`-ja (`!.alespec-requests/README.md`) a
  futtató fájl-szintű `info/exclude` sorát felülírta, és a keret README-je követetlenül maradt
  („commitolatlan változás”); javítva: a `.alespec-requests/` mappa egészében kizárva. A
  második próba zöld (`tests/results/20261019T193454Z-dev`): `00` 0,03 USD / 0,6 perc, `01` 0,02 /
  0,5, `02` 0,02 / 0,9 — **összesen 0,07 USD, 2,1 perc**, minden hívás `claude-haiku-5-5`. A
  `00`–`02` nem hív subagentet, így az `effort:` megtartása itt nem mérhető — a `P2` a `05`/`07`
  subagentjein méri. Kivetítés: az Opus-tábla szerint a `00`–`02` a hu lánc 15,4%-a (2,50 /
  16,2 USD) → a teljes lánc ≈ 0,45 USD és ≈ 19 perc (sorban); az ágakkal és a hurkokkal is a 2 USD-s
  kereten belül — megállás nincs. `--level 0` 312, `--level 1` 220, `--level 1p` 86 pass;
  lang-parity (+ `--strict`), docs-tree, product-text zöld.
- 2026-10-19 — `P2`: a fő lánc a `09`-ig, a 2–4. ág (`pr`: `pr_mode` → `09a` → `09b`, a `08` után; `qf`:
  `quick-flow` → `validate-quick-flow`; `sc` és `sc-size`: a két `small-change`, a `00` után), az
  ellenőrzések a `t3cases.py`-ból átemelve (a `07`-hez egy `unittest` is: a beültetett hiba
  kijavítva), a `pr_mode` az `e2e.py`-ba költözve; a válaszlapok a meglévők, változatlanul. A
  beültetett hibák: a `05` előtt egy task sora törölve — ha van, egy terv-azonosító egyetlen
  taskja, különben az utolsó `[CHECK]` —, a `07` előtt a `slugify` `return`-je `.upper()`-rel; az
  előkészítés mindkettőnél ellenőrzi, hogy hat (a kapu `Must fix`, ill. piros `unittest`), és
  commitol. A hurok-ellenőrzés: `05` — ≥ 2 `### Iteráció` blokk, az elsőben `FAIL`; `07` — bukott
  kör a `failure-counter.json`-ban, ≥ 2 `## Kör` blokk. **Eltérés a listától:** a lista a `05`
  előtti hibát az „ID task nélkül” (`P4`) jelzéstől várta; a tárolt `after-04` állapotokon a
  törlés `TT1`-et adott (a hu terven a törölt task azonosítóját a csoport-fejléc is említi, az en
  terven minden azonosítónak több taskja van) — a feltétel ezért „a kapu `Must fix`-et ad”. A
  futtató a felhasználó szerepében a lépés előtt pusholja a `main`-t, ha az előrébb jár az
  `origin/main`-nél: a `00` a `main`-re olvaszt, push nélkül, és a `01` ág-nyitó preflightja
  ilyenkor tervezetten megáll (`push-first`) — a T3 `after-00` állapotának nem volt `origin`-je.
  **Hatókör-bővítés, két termékhiba** (a Felhasználó általános felhatalmazása szerint, 2026-10-11):
  (1) a Haiku a `03b`-ben a `TC-NN` táblát a tesztfájl-adatlap alá írta, a `--plan-only` kapu
  átengedte, és csak a `04` `TI2`-je bukott, rossz célfázissal (a `04` a tételt helyesen
  visszaküldte) — a `TI1` most a `Spec-lefedettség` tábla teszt-táblákon kívüli `TC-NN`
  hivatkozását is jelzi (`03`); (2) a beültetett `05`-hiba a `[P-SLUGIFY]` egyetlen taskját (az
  implementációt) törölte, és a kapu átengedte: a `Plan-lefedettség` tábla említése a `P4`-et
  mentesítette, bár a sor a nem létező `T002`-re mutatott — a `P4` most jelzi a tábla nem létező
  taskra mutató sorát. Mindkettő: `analyze-gate-check.py`, `status-keys.json` (hu, en), a
  `03b`/`05` skill szövege mindkét nyelvi fán, T0-eset (`analyze-gate-check/ti1-reference`
  bővítve, új `analyze-gate-check/p4-deleted-task`); a referencia-jegyzék elfogadva (`--level 0
  --accept`: a két script, a `lang-keys.json` és a két skill szándékoltan változott). Élő próbák
  (`--level e2e`, `dev`, `hu-hu`): 1. a `01` a `push-first`-ön megállt (0,35 USD); 2. a `04` a
  `TI2`-n (a fenti 1. hiba, 0,74 USD); 3. a `05` előkészítése: a hiba nem hatott (a 2. hiba); 4.
  **zöld** (`tests/results/20261019T202840Z-dev`): 20/20 eset, **1,59 USD**, 17,4 perc falióra (a
  lépések ideje összesen 21,9 perc); a `05` hurka 2 iterációval (a kapu: `P4`, `TT1`), a `07`-é
  bukott körrel és javítással; a drága lépések a hurkos `07` (0,52), `05` (0,28) és a
  `validate-quick-flow` (0,24). Minden hívás `claude-haiku-5-5` — a subagenteké is (`05`: 6
  `as-analyzer`, 2 `as-analyzer-exec`, 1 `as-tasks-fixer`; `07`: 2 `as-reviewer`, 2
  `as-test-reviewer`); **az `effort:`-t a CLI tartja**: a subagent-átirat `effort: low`,
  `perTurnEffort: low`. Megfigyelés: az átiratban `advisorModel: claude-opus-5-5` áll (a gép
  globális beállítása); advisor-hívás nem volt, egy ilyet a modell-ellenőrzés a `modelUsage`-ből
  pirosnak mérne. **Kockázat:** az 1,59 USD a 2 USD-s keret 80%-a; a hurkok költsége futásonként
  szór. `--level 0` 313, `--level 1` 220, `--level 1p` 86 pass; lang-parity (+ `--strict`),
  docs-tree, product-text zöld.
- 2026-10-19 — `P3`: törölve a `tests/lib/{t2,t3,t3core,t3cases,scope,fixture}.py`, a
  `tests/tools/make_states.py`, a `tests/states/` (13 mappa) és a 12 nem használt válaszlap-pár
  (a végigfutás 16 párt használ); a `config.py`-ból a `STATES`, a `PLATFORM_PARALLELISM`, a T2/T3
  időkorlátok, a `T2_*`, a `T3_*`, a `WIDE_SKILL_FRACTION`, a `LEGACY_REASON`, és a `CLI`,
  `CLI_RESTRICTED`, `CA_BUNDLES`, `platform_env` egészében (a lista a `CLI` `claude` sorát
  meghagyta volna, de a végigfutás a saját hívását építi, így senki nem olvasná); a `runner.py`
  CI-sorai; a `cases.py` réteg-táblája (`T0`, `T1`, `T1p`, `E2E`), a réteg-modulok `cases(selection)`
  alakja; a `catalog.py` T2/T3 teljesség-sorai; a `T0/states/*` esetek. A futtató: `--auto` (a
  terv `type:` mezője szerint) | `--type auto|e2e`, `--level 0|1|1p|e2e`, `--lang`, `--model`,
  `--skill` (a végigfutás lépései), `--prompt-lang`/`--project-lang` (a T0/T1 mátrixa); a
  `--platform` és a hatókör-számítás megszűnt; a futás típusa az, amit ténylegesen futtat (`auto`,
  `e2e`, szűkítve `dev`); a `summary.md` a rétegeket, a terv figyelmeztetéseit és a végigfutás
  költség-tábláját mutatja. A `plan.py`: `type: auto|e2e`, `skip_exemptions`; a régi kulcsok
  (`paths`, `extra`, `refresh_states`) figyelmeztetéssel tűrve (Q6), a régi típusok `PlanError`.
  E lista `6.1` blokkjában a `type: auto` → `type: e2e` (8.5). **A listán kívül:** a
  `T0/scripts/analyze-gate-check/send-back` és a `T0/scripts/cycle-status/send-back` a tárolt
  `after-03b` állapotból klónozott — a fájljai (15 fájl, 116 KB, a `.gitignore` nélkül) a
  `tests/t0-data/after-03b-hu/` mappába kerültek, az eset abból épít eldobható git-tárolót. Próbák:
  `E1` (`--type e2e --dry-run`: a fő lánc, a 2–4. ág, `hu-hu`, `haiku`/`low`, 17,4 perc, T2/T3
  nélkül), `E5` (`type: auto` terv: csak T0, T1, T1′), `E8` (`--lang en`: `en-en`); a lista saját
  terve `--auto --dry-run`-nal: `type: e2e`, a három régi kulcsra figyelmeztetés; `type: smoke`
  terv → `PlanError`, `--type full` → hívási hiba; az `E7` grep a `tests/`-ben csak a `plan.py`
  régi-kulcs-tűrését találja (a Q6 szándékolt nyoma); a környezet tokenmentesen felépül. `--type
  auto --level 0` 287 (313 − 26 `T0/states`), `--level 1` 220, `--level 1p` 86 pass; lang-parity
  (+ `--strict`), docs-tree, product-text zöld.
- 2026-10-19 — `P4`: az `improvement-gate.py can-merge` a lista ```` ```framework-test ```` blokkjának
  `type:`-ját olvassa (`plan_type`, alapból `auto`): `type: e2e` mellett csak `e2e` típusú zöld futást
  fogad el, az `auto` futás okaként „a végigfutás hiányzik”; `type: auto` mellett `auto` vagy
  `e2e`. A típus a lista **mai** blokkjából jön, nem a futás feljegyzéséből (a lista a kör saját
  fájlja, változása a futást nem érvényteleníti). Új T0-eset: `T0/scripts/improvement-gate/can-merge-plan-type`
  (eldobható git-tárolóban, a `main`-ről leágazva: `auto` terv + `auto` futás → `exit 0`; `e2e`
  terv + `auto` futás → `exit 1`, a végigfutás nevével; + `e2e` futás → `exit 0`). A fejlesztői
  leírások: `asdev-common.md` (a 0. tábla kapu- és teszt-sora, a 6. sablon: `type` +
  `skip_exemptions`, az `e2e` csak kérésre), az `asdev-create-improvement-spec`, `asdev-report-bug`,
  `asdev-create-spec-from-issue` 6.1-es lépése, az `asdev-impl-improvement-from-spec` (a csomagok
  tokenmentes szintjei `--type auto --level …`, az `--accept` új alakja, a záró futás a terv típusa
  szerint, a Naplóba a rétegek és `e2e`-nél a költség), az `asdev-merge-and-release` (a kapu oka) és
  az `improvement-validator` 10. pontja (a séma; a kérés nélküli `type: e2e` lelet). Próbák: `E6`
  zöld; `--type auto --level 0` 288 pass; lang-parity (+ `--strict`), docs-tree, product-text zöld.
- 2026-10-19 — `P5`: a 9. szakasz sorai. A `framework-development.md` 6. szakasza újraírva (6.1 a
  rétegek — T0, T1, T1′, `E2E` — és a „Miért”; 6.2 futtatás; 6.3 a kör terve, két mezővel, az `e2e`
  csak kérésre; 6.4 idő, modell, költségkeret és a mért értékek; 6.5 az eredmény, a referencia-jegyzék
  `--type auto --level 0 --accept`-tel, a `can-merge` a terv típusa szerint; 6.6 a végigfutás — a
  környezet, az öt ág, a beültetett hibák; 6.7 új teszteset); a régi 6.3 (hatókör), 6.6 (platform-
  engedélyek, CI-út) és 6.7 (állapotok) kiesett; az 1. szakasz kötelező-ellenőrzés sora és a kapuk
  bekezdése, az 5. tábla három sora. A meta-prompt: a tesztelési elv („alapból tokenmentesen”, a
  „Miért” a mátrix költségével), a 13. pont, a scriptek táblájának két sora (a `ci-run-review-merge.sh`
  sorából a T3 PR-köre kiesett), és a kör összefoglaló bekezdése az „A promptok aktuális állapota”
  szakaszban (a záró futás előtt, hogy a teszt ezt az állapotot mérje). Az `improvements/README.md`
  `can-merge` sora, az `ale-spec-directory-structure.md` `tests/` sora (a rétegek, `answers/`,
  `t0-data/`, `tools/gh`). A `docs/` és a nyitólapok nem érintettek (mérve, 9. szakasz). Az `E7`
  grep a `tests`, `improvements`, `ale-spec-directory-structure.md` fán (a körök listái nélkül) csak
  a meta-prompt történeti összefoglalóit és a `plan.py` régi-kulcs-tűrését (Q6) találja. Próbák:
  `--type auto --level 0` 288 pass; lang-parity (+ `--strict`), docs-tree, product-text zöld (`E9`).
- 2026-10-19 — `P6`, első záró futás **piros** (`tests/results/20261019T211950Z-e2e`, tiszta munkafán,
  `a030583`): T0 288, T1 220, T1′ 86 zöld; a végigfutás 14/20, 1,46 USD, 26,2 perc. A `07` a javító
  hurok 1. körében a beültetett hibát kijavította, a 2. körben a DoD-kapu bukott, és a 3. körben
  `STOP` („a DoD-kapu eszközi okból bukik”): a `DoD-01…06` bizonyítéka tesztnév, a projekt
  `conventions.md`-je riport-eszköz nélküli (`unittest` konzol), a gépi tábla unit kategóriája
  `text` formátumú, és a `dod-check.py` a tesztnevet csak JUnit XML-ből tudta igazolni — egy ilyen
  projektben a tesztnév-bizonyíték soha nem lehetett ✓. **Hatókör-bővítés, harmadik termékhiba**
  (a Felhasználó általános felhatalmazása szerint): a `run-tests.py` a `text` kategória
  `unittest -v`/`pytest -v` kimenetéből a teszteket névvel és eredménnyel is a `results.json`-ba
  írja (`cases`), a `dod-check.py` ezeket is indexeli; a bukott munkaterület valódi kimenetén a
  `DoD-01…07` mind ✓. Új T0-eset: `T0/scripts/dod-check/text-cases`; a doksi (`self-healing-loops`,
  `cycle-artifacts`, hu/en) és a `03b` formátum-sora mindkét nyelvi fán (`text` mellett bőbeszédű
  parancs); a referencia-jegyzék elfogadva (a két script). Közben a `/tmp` megtelt (32 GB): a futtató
  a bukott esetek munkamappáját megtartja (`alespec-ft-*`, `alespec-e2e-*`), és a napi próbák
  ezekből felhalmozódtak — törölve. `--type auto --level 0` 289 pass; lang-parity (+ `--strict`),
  docs-tree, product-text zöld.
- 2026-10-20 — `P6`, második záró futás **piros** (`tests/results/20261019T215723Z-e2e`, `980bc62`, tiszta
  munkafán): T0 289, T1 220, T1′ 86 zöld; a végigfutás 13/20, 0,89 USD, 12,5 perc. A `05` (Haiku) az
  `analyze-report.md` „Elemzett állapot” mezőjébe a fő ág SHA-jaként a ciklus-ág csúcsát írta
  (`339f163`; az `origin/main` `268e9bf`, a ciklus-ág őse), és a `06` a PW2 szabály szerint —
  helyesen — megállt, implementáció nélkül. A mezőt ma egyetlen kapu sem méri gépiesen: negyedik
  termékrés. **Megállás (8.4):** két egymás utáni piros záró futás, mindkettő a kör hibáján kívüli,
  új okkal — a Felhasználó dönt: a rés javítása és újrafuttatás, vagy más út (a végigfutás
  lépés-ismétlése, ill. a kör `type: auto`-val zárása és a végigfutás leleteinek külön körbe tétele).
- 2026-10-20 — **A Felhasználó döntése:** a Haikus végigfutás hasznosabb a vártnál, a nagyobb költség
  elfogadott; minden talált hibát javítani kell, és legfeljebb **három kör** (javítás + záró futás)
  után megállás egy összefoglalóval. **1. kör, javítás:** (a) **negyedik termékrés** — az
  `analyze-gate-check.py` riport-kapuja (`RC8`) most méri az `Elemzett állapot` sor első SHA-ját: a
  fő branch (`origin/main`, távoli nélkül `main`) történetének része kell legyen; a ciklus-ág csúcsa
  bukik, a később meghaladott fő-ági csúcs nem (a bukott munkaterület riportján `RC8`, a helyes
  SHA-val nincs találat); új T0-eset `analyze-gate-check/analyzed-state-sha`; a `05` skill
  mindkét nyelvi fán; (b) **a tesztkészlet hibája** — a bukott esetek megtartott munkamappái
  sosem törlődtek (egy referencia-jegyzék-eltérés futásonként 144 teljes telepítést hagyott a
  `/tmp`-ben; ez töltötte meg a 32 GB-ot): a futtató induláskor törli a 6 óránál régebbi
  `alespec-ft-*`/`alespec-e2e-*` mappákat (`framework-development.md` 6.5). A referencia-jegyzék
  elfogadva (a kapu-script és a `lang-keys.json`). `--type auto --level 0` 290, `--level 1p` (hu-hu)
  86 pass; lang-parity (+ `--strict`), docs-tree, product-text zöld.
- 2026-10-20 — **1. kör, záró futás piros** (`tests/results/20261020T080808Z-e2e`, `4767bda`): T0 290, T1
  220, T1′ 86 zöld; a végigfutás 14/20, 1,71 USD, 19,1 perc. A `07` a beültetett hibát és egy
  review-leletet (csomag-szintű teszt) kijavította, majd a DoD-kapun 8 ✗-tel megállt: a `02` a
  bizonyítékot — az útmutatója szerint — viselkedés-szintű megnevezésként írta
  (`[tesztnév: slugify …]`), a `dod-check.py` viszont lefutott tesztnevet keresett; a spec
  átírását a contract-guard helyesen tiltotta. **2. kör, javítás — ötödik termékrés:** a
  `dod-check.py` a le nem futott tesztnevű bizonyítékot a terv láncán oldja fel (a `Spec-lefedettség`
  `DoD-NN` → `TC-NN`/`TS-NN`, az adatlap `Teszt-esetek` sora → teszt-függvény; ezek eredménye
  dönt); ha így sem oldható fel, a leírás-alakú bizonyíték `?` (kézi ítélet), az azonosító-alakú
  ✗ marad. A leképezés a `doc_parsers.py`-ba került (`plan_test_case_map`, `plan_dod_test_ids`), a
  `validate-gate-check.py` onnan használja. A bukott munkaterület `round-03`-án: 7 ✓, 1 ? (a
  `DoD-07` csak `TS-07`-re mutat). Új T0-eset `dod-check/plan-chain`; a `02` skill bizonyíték-
  bekezdése és a `self-healing-loops` DoD-sora mindkét nyelven; a referencia-jegyzék elfogadva.
  `--type auto --level 0` 291 pass; lang-parity (+ `--strict`), docs-tree, product-text zöld.
- 2026-10-20 — **2. kör, záró futás piros** (`tests/results/20261020T083634Z-e2e`, `4461543`): T0 291, T1
  220, T1′ 86 zöld; a végigfutás 13/20, 0,90 USD, 13,3 perc. A `06` minden taskot végrehajtott és
  commitolt (a 11 teszt zöld), de nem zárt: a teszt-tartalom kapu (`test-substance-check.py`, TB2)
  hamis pozitívot adott. **3. kör, javítás — hatodik és hetedik termékhiba:** (a) a TB2 a
  `unittest discover -s tests -p test_textkit.py` minta-értékét a gyökérhez mért fájlútnak vette
  („a `test_textkit.py` fájl nem létezik”) — a `-p` minta a `-s` mappára vonatkozik: most a
  `tests/test_textkit.py`-ban keres, joker-mintánál és `-p` nélkül a mappa tesztfájljaiban; a bukott
  munkaterületen 7/7 szelektor zöld; (b) a `check-log-append.py` a `--` után több argumentumként
  érkező parancsot sima szóközzel fűzte össze, így a `python3 -c "import textkit as t; …"` kódja
  szétesett (`exit 2`) — most idézve fűzi össze (`shlex.join`, Windows-on `list2cmdline`). Új
  T0-esetek: `test-substance-check/unittest-pattern`, `check-log-append/quoted-args`; a referencia-
  jegyzék elfogadva (a két script). `--type auto --level 0` 293, `--level 1` 220 pass; lang-parity
  (+ `--strict`), docs-tree, product-text zöld.
- 2026-10-20 — **3. kör, záró futás piros, de csaknem zöld** (`tests/results/20261020T090255Z-e2e`,
  `dcc83ce`): T0 293, T1 220, T1′ 86 zöld; a végigfutás 18/20, 1,47 USD, 18,8 perc — a fő lánc a
  `09`-ig, mindkét beültetett hiba hurka, a quick-flow és a két small-change zöld; csak a PR-ág
  `09a`-ja bukott (és utána a `09b`). A `09a` a DS22 kaput a ciklus mappájára futtatta
  (`ds22-gate-check.py specs/cycle-01-slugify`), a DS21 ott a ciklusfájlokat kereste egy
  dokumentáció-indexben, és a skill — helyesen — megállt; a `docs-generated/`-re a kapu zöld.
  **Nyolcadik termékrés, javítva:** a `09a` (hu, en) a DS22 kapu pontos parancsát adja
  (`ds22-gate-check.py docs-generated/`), a kapu egy ciklus-mappára `exit 2`-vel a helyes hívást
  mondja; új T0-eset `ds22-gate-check/cycle-dir`; a referencia-jegyzék elfogadva; a meta-prompt
  összefoglalója a nyolc hibával. `--type auto --level 0` 294 pass; lang-parity (+ `--strict`),
  docs-tree, product-text zöld. **Megállás a Felhasználó szabálya szerint (három kör):** a
  javítás élő záró futással még nincs igazolva; a következő lépés a `P6` újrafuttatása.
- 2026-10-20 — **A Felhasználó: még legfeljebb három kör**, minden hiba javítva, utána megállás.
  **4. kör, záró futás piros** (`tests/results/20261020T092940Z-e2e`, `541e4b2`): T0 294, T1 220, T1′ 86
  zöld; a végigfutás 15/20, 1,21 USD, 13,6 perc. A `07` a beültetett hibát egy sorral javította, majd
  „a költségkeret miatt” (a kapott keret 1,40 USD volt) a kört rövidre zárta: a `run-tests.py`, a
  review, a `failure-counter` és a `round-log` nélkül, kézzel írt riporttal, kézzel `Kész`-re állított
  státuszokkal — és a `phase-commit.py --phase 07` ezt commitolta; a futtató záró kapuja (RUN1:
  nincs `results.json`) és a hurok-ellenőrzés fogta meg. **Kilencedik termékrés, javítva:** a
  `phase-commit.py` a `07` és a `validate-quick-flow` sikeres lezárása előtt maga futtatja a
  validálás záró kapuját (`validate-gate-check.py … --stage close`, a kör-mappa a `--folder`-ből,
  alapból `validate`); piros kapuval nincs commit. Új T0-eset `phase-commit/close-gate`; a
  `phase-commit/table` és a `phase-commit/ci-skip-ci` (a commit mechanikája) a scriptek másolatán, a
  kapu zöld csonkjával fut; a `07`, a `validate-quick-flow` (hu, en) és a `full-flow` (hu, en) leírása.
  **A tesztkészlet:** a 6 órás munkamappa-küszöb egy munkameneten belül nem védett — a T0 a
  jegyzék-eltérésnél futásonként 144 telepítést hagy, és a `/tmp` újra megtelt; a küszöb 30 perc. A
  referencia-jegyzék elfogadva. `--type auto --level 0` 295 pass; lang-parity (+ `--strict`),
  docs-tree, product-text zöld.
- 2026-10-20 — **5. kör, záró futás piros** (`tests/results/20261020T095657Z-e2e`, `d4a94b0`): T0 295, T1
  220, T1′ 86 zöld; a végigfutás 15/20, 1,19 USD, 13,8 perc. A `07` most a kapukon mind átment (a
  `phase-commit` záró kapuja zöld), csak a futtató hurok-ellenőrzése bukott: a modell a kör közben
  maga javította a beültetett hibát, és a teszteket ugyanabba a `round-01` mappába, `--append` nélkül
  futtatta újra — a `run-tests.py` a bukott `results.json`-t felülírta, a kör egyetlen PASS lett, a
  bukás és a hurok nyoma eltűnt. **Tizedik termékrés, javítva:** a `run-tests.py` egy `round-NN`
  mappa bukott `results.json`-ját nem írja felül (`exit 2`, az új kör parancsával: `round-log.py close
  --result FAIL`, `failure-counter.py`, `round-log.py open`); a nem `round-NN` mappa (a `06`-é)
  továbbra is felülírható; a `--append` ága már eddig is védett volt (eltérő kód-ujjlenyomat). Új
  T0-eset `run-tests/failed-round`; a `validate-round` közös blokk (hu, en). A referencia-jegyzék
  elfogadva. `--type auto --level 0` 296 pass; lang-parity (+ `--strict`), docs-tree, product-text zöld.
- 2026-10-20 — **6. kör, záró futás piros** (`tests/results/20261020T101710Z-e2e`, `62ad448`): T0 296, T1
  220, T1′ 86 zöld; a végigfutás 14/20, 1,07 USD, 16,1 perc. A `06` a T002–T018 implementációját nem
  commitolta taskonként, a `phase-commit.py --phase 06` csak a ciklus mappáját vitte, így a
  `src/textkit/__init__.py` commitolatlanul maradt egy `Validálásra kész` mellett (a futtató tiszta
  munkafa-ellenőrzése fogta). **Tizenegyedik termékrés, javítva:** a `06` fázis-commitja előtt a
  script a ciklus kódjának commitolatlan változását méri (`framework_files.code_excluded`: a keret
  fájljai, a `specs/`, a `docs-generated/` nélkül), és találatnál a fájlok nevével `exit 1`, commit
  nélkül; a bukott munkaterületen így áll meg. Új T0-eset `phase-commit/implement-code-left`; a `06`
  skill (hu, en). A referencia-jegyzék elfogadva. `--type auto --level 0` 297, `--level 1` 220 pass;
  lang-parity (+ `--strict`), docs-tree, product-text zöld. **Megállás a Felhasználó szabálya szerint
  (a második három kör vége):** a 6. kör javítása élő záró futással még nincs igazolva.
- 2026-10-20 — **A Felhasználó: még három kör.** **7. kör, záró futás piros** (`tests/results/20261020T115628Z-e2e`,
  `782ac92`): T0 297, T1 220, T1′ 86 zöld; a végigfutás 15/20, 1,44 USD, 32,0 perc. A `07` 15 perc után
  időtúllépésbe futott: a reviewer subagentet a háttérben indította, és `ScheduleWakeup`-pal 5, majd
  20 percet várt rá. Előtte a beültetett hibát az `as-implement-fixer` és a javítás előtti pillanatkép
  nélkül maga javította, így a `round-log.py fix` nem rögzíthette (a kapu a kört helyesen nem engedte
  PASS-ra); a munkaterületen a záró kapuból végül csak a két kézi ítéletű DoD-pont (`DoD-01`, `DoD-07`)
  pipája hiányzott. **Javítás:** (a) **a tesztkörnyezet:** a végigfutás hívásai az ütemező-eszközök
  nélkül futnak (`--disallowedTools ScheduleWakeup,CronCreate,CronDelete,Monitor,RemoteTrigger`) — egy
  fejetlen, egyszeri hívásban nincs helyük; (b) **tizenkettedik termékrés (útmutatás):** a
  `round-log.py fix` hibaüzenete (hu, en) a hiányzó pillanatképnél a kiutat is megmondja (a javítás
  visszavonása, a `--snapshot`, a javító ágens újra), nem csak a hiányzó kapcsolót. A referencia-jegyzék
  elfogadva (a `lang-keys.json`). `--type auto --level 0` 297 pass; lang-parity (+ `--strict`),
  docs-tree, product-text zöld.
- 2026-10-20 — **8. kör, záró futás piros** (`tests/results/20261020T123227Z-e2e`, `c87e520`): T0 297, T1
  220, T1′ 86 zöld; a végigfutás már a `02`-nél megállt (9/20, 0,33 USD, 7,0 perc): a spec
  `Tervezésre kész`-re állt és commitolódott, de a `Kapu` sora kitöltetlen maradt
  (`_nincs még lefuttatva_`) — a két gépi ellenőrzés (`--temp-only`, `--paths-only`) zöld volt, csak a
  bélyeg hiányzott. **Tizenharmadik termékrés, javítva:** a `phase-commit.py --phase 02` a
  `Tervezésre kész` spec `Kapu` sorában a `--paths-only` és a `--temp-only` `PASS` bélyegét kéri;
  nélküle `exit 1`, a két ellenőrzés parancsával és a bélyeg alakjával, commit nélkül (a bukott
  munkaterületen így áll meg). Új T0-eset `phase-commit/spec-gate-stamp`; a `02` skill (hu, en). A
  referencia-jegyzék elfogadva. `--type auto --level 0` 298, `--level 1` 220 pass; lang-parity
  (+ `--strict`), docs-tree, product-text zöld.
- 2026-10-20 — **9. kör, záró futás piros** (`tests/results/20261020T124411Z-e2e`, `a191b8b`): T0 298, T1
  220, T1′ 86 zöld; a végigfutás a `03b`-nél megállt (11/20, 0,48 USD, 7,1 perc). A `03b` a saját
  felét rendbe tette, de a `--plan-only` kapu egy kód-fél sort kifogásolt (`S3`: a `Fordított
  lefedettség` `Regressziós ellenőrzés` sorának nincs `[P-…]` azonosítója) — ezt a `03a` írta, a
  `03b` helyesen nem nyúlt hozzá, és visszaküldte (`N01`). **Tizennegyedik termékrés, javítva:** a
  `03a` kapuja (`--plan-code-only`) az `S3`-at nem futtatta (a lánccal, `C1`-gyel együtt kimaradt);
  a tábla FORMÁJA a kód-félé, ezért a `check_reverse_coverage_ids` most a kód-fél módban is fut (a
  lánc továbbra sem); a bukott munkaterület `03a`-állapotán így `S3`. Új T0-eset
  `analyze-gate-check/s3-code-only`; a `03a` skill (hu, en). A referencia-jegyzék elfogadva.
  `--type auto --level 0` 299, `--level 1` 220 pass; lang-parity (+ `--strict`), docs-tree,
  product-text zöld. **Megállás a Felhasználó szabálya szerint (a harmadik három kör vége).**
- 2026-10-20 — **A Felhasználó: még négy kör.** **10. kör, záró futás piros, de messzire jutott**
  (`tests/results/20261020T135653Z-e2e`, `c616b70`): T0 299, T1 220, T1′ 86 zöld; a végigfutás 16/20,
  1,77 USD, 23,3 perc — a `00`–`07`, mindkét hurok és a mellékágak zöldek. A `08` (a projekt első
  doksi-szinkronja, „bootstrap”) a munkafájljait a gyökér `temp/` mappájába írta, és ott
  követetlenül hagyta. **Tizenötödik termékrés, javítva:** a `08` skill (hu, en) kétértelmű volt — a
  bootstrapot a hiányzó `system-overview.md` indítja (egy projekt első ciklusának végén is), a
  munkafájlok helyét viszont a „nincs aktív ciklus” indokolta; most aktív ciklus mellett a ciklus
  mappájába kerülnek, a `temp/` csak ciklus nélküli hívásé, és a `phase-commit.py --phase 08`
  ciklus mellett a `temp/` doksi-szinkron munkafájljával megáll (az áthelyezés céljával). **Tizenhatodik
  termékrés, javítva:** a teszt-leltár kapuja (`test-inventory-check.py`, `item_paths`) a `unittest
  discover -s tests -p <fájl>` mintáját a gyökérben kereste, és a `-m unittest csomag.modul` alakot sem
  ismerte (a `08` ezért írta át a futtató parancsot) — most mindkettőt feloldja. Új T0-esetek
  `phase-commit/doc-sync-temp`, `test-inventory-check/unittest-paths`. A referencia-jegyzék elfogadva.
  `--type auto --level 0` 301, `--level 1` 220 pass; lang-parity (+ `--strict`), docs-tree,
  product-text zöld.
- 2026-10-20 — **11. kör, záró futás ZÖLD** (`tests/results/20261020T145713Z-e2e`, `13dced1`, tiszta
  munkafán, `type: e2e`): a terv számolta és a ténylegesen futott hatókör azonos — T0 301, T1 220, T1′
  86, végigfutás 20/20 (`hu-hu`): **627 pass · 0 fail · 0 skip**, 20,1 perc; a végigfutás **1,46 USD**,
  a lépések ideje összesen 25,7 perc; minden hívás `claude-haiku-5-5`. A `05` hurka a beültetett
  hibán (`T002` törölve → a kapu `P4`) iterált, a `07`-é a `slugify` `.upper()`-én. A `E2`–`E4`
  teljesül (a költség ≤ 2,00 USD, 60 percen belül, minden hívás Haiku, mindkét hurok nyoma). A záró
  futásig 11 kör, összesen 16 termékhiba és -rés javítva (a fenti sorok); a 11 záró futás költsége
  összesen 15,4 USD. `Végrehajtás kész`.
- 2026-10-20 — **Hatókör-bővítés a Felhasználó kérésére (idő hiányában ebbe a körbe): egy projekt
  ciklusvége megállt.** A `flowx-token-exchange-java` `cycle-10-dev-e2e-rest-tests` ciklusán (telepítve:
  list23.9, `50d0628`, antigravity) a `/as-merge-deploy-test` `pr-round.py fresh`-e megállt: „a helyi kör
  nem tiszta munkafán futott (dirty: true, ef9ae27)”, és a teljes `07` → `08` → `09` újrafuttatását kérte.
  A kör `results.json`-jaiban nem volt `code_fingerprint` (a list23.9 #11-es szabálya), ezért a kapu
  a régi, `dirty`-alapú szabályra esett vissza. **Gyökérok — tizenhetedik termékhiba:** a
  `framework_files.worktree_tree()` a kód-fán kívüli mappákat (`specs/`, `docs-generated/`, `test-runs/`)
  `git add -A -- . ':(exclude)<mappa>'` pathspec-kel zárta ki; a projektben a `test-runs/` gitignore-olt,
  és erre a git az exclude-pathspecre is „paths are ignored” hibával (`exit 1`) tér vissza — a fa, vele
  az ujjlenyomat `None` lett, és a `run-tests.py` ezt csendben elnyelte. **Javítás:** a gitignore-olt
  kizárandó mappát nem adja át pathspec-ként (a `git add -A` amúgy sem veszi fel; `git check-ignore`);
  a `run-tests.py` egy git-tárolóban a hiányzó ujjlenyomatot figyelmeztetéssel jelzi (hu, en: a
  ciklusvég a régi szabályra esik vissza, `/as-report-alespec-issue`). A projekt munkafáján a javított
  függvény ujjlenyomatot ad; ellenpróba: a régi `framework_files.py` egy gitignore-olt `test-runs/`-zal
  `None`-t ad, az új nem. Új T0-eset `framework-files/ignored-excluded-dir`. A referencia-jegyzék
  elfogadva. `--type auto --level 0` 302, `--level 1` 220 pass; lang-parity (+ `--strict`), docs-tree,
  product-text zöld. **A projekt teendője** (a beolvasztás és a kiadás után): újratelepítés a javított
  verzióval, majd a megállás üzenete szerint `/as-validate` → `/as-doc-sync` → `/as-merge-deploy-test`
  — a régi körök ujjlenyomat nélküliek, a validálást újra kell futtatni.
- 2026-10-20 — **Új záró futás ZÖLD** (`tests/results/20261020T153432Z-e2e`, `f007a97`, tiszta munkafán,
  `type: e2e`): T0 302, T1 220, T1′ 86, végigfutás 20/20 (`hu-hu`) — **628 pass · 0 fail · 0 skip**,
  17,2 perc; a végigfutás 1,47 USD, minden hívás `claude-haiku-5-5`, mindkét hurok a beültetett hibán.
  `Végrehajtás kész`.
- 2026-10-20 — **A végigfutás bővítése a Felhasználó kérésére.** Miért nem fogták meg a tesztek a
  projekt hibáját: a hibához egy gitignore-olt **és létező** `test-runs/` kell — a `00` minden VCS-es
  projektben gitignore-olja (T13), de a mappát csak a központi tesztfuttatás (`/as-run-tests`) hozza
  létre, és ez a végigfutás egyik ágában sem volt (Q2: mellék-skill); a T0-esetek projektjeiben sem
  állt elő; a hiba csendes volt. **A változás:** a fő lánc a `00` után egy `run-tests` lépést kap
  (`/as-run-tests unit`; ellenőrzés: `test-runs/unit/*/*/results.json`, a `test-runs` gitignore-olt, a
  munkafa tiszta), a `01` erre vár — így a `07` javító hurka és a `09` ciklusvége egy valódi projekt
  állapotán fut, és a `run-tests` skill is esetet kap (a Q2 mellék-skill listájától eltérés, a
  Felhasználó kérésére). A `framework-development.md` 6.6. `--type auto --level 0` 302 pass; docs-tree
  zöld.
- 2026-10-20 — **Záró futás ZÖLD** (`tests/results/20261020T184030Z-e2e`, `0e70cf4`, tiszta munkafán,
  `type: e2e`): T0 302, T1 220, T1′ 86, végigfutás 21/21 (`hu-hu`, a `run-tests` lépéssel) — **629 pass ·
  0 fail · 0 skip**, 18,5 perc; a végigfutás 1,62 USD, minden hívás `claude-haiku-5-5`. A `run-tests`
  lépés létrehozta a gitignore-olt `test-runs/`-t, és a `07` javító hurka utáni ciklusvég (`09`) ezen
  az állapoton zöld. `Végrehajtás kész`.
- 2026-10-20 — `Master merge kész`: a `main`-be olvasztva (`git merge --no-ff improve-list24`), a
  `can-merge` zöld (a záró futás `tests/results/latest`, `0e70cf4`). Kiadás nincs (a Felhasználó döntése).

## 8. Végrehajtási utasítás

1. Csak validálás (`/asdev-validate-improvement improve-list24`) és a Felhasználó jele után.
2. Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6`; csomagonként egy commit
   (`feat|docs: improve-list24 Pk — …`), a `-tasks.md` pipája és a Napló sora ugyanabban.
3. Csomagonként a tokenmentes rétegek (`--level 0`, `--level 1`, `--level 1p`) zöldek; a
   végigfutás tokenes próbái csak a `P1`-ben (a `00`–`02`), a `P2`-ben (az ágak egyenként,
   `dev`) és a `P6`-ban futnak — a tokenekkel takarékosan, a 2 USD-s futáskereten belül.
4. **Megállás:** a `P1` megállási pontjai (Haiku a `00`–`02`-n; a kivetített költség 2 USD
   fölött); ha a beültetett hiba a `P2`-ben nem indítja megbízhatóan a hurkot (két próbából egyszer
   sem); piros `P6` futás, amely nem a kör hibája; minden olyan döntésnél, amely a `L24-D*`-on
   kívül esik.
5. **A lista egyetlen megengedett változása a pipákon, az `Állapot:` soron és a Naplón túl (Q6):**
   a `P3` commitjában a `6.1` blokk `type: auto` sora `type: e2e`-re változik. Ha emiatt egy
   megszakadás után a `can-implement` zár, a folytatás előtt újravalidálás kell
   (`/asdev-validate-improvement improve-list24`); a végrehajtó a kaput nem kerüli meg.
6. A zárás: `Végrehajtás kész`, az állapot-tábla újragenerálva.

## 9. Dokumentáció

Mérés: `grep -rnE 'run-framework-test|framework-test|make_states|tests/states|\bT2\b|\bT3\b|--type (smoke|regression|full)|kiinduló állapot|case-times|tests/answers|keret tesztjei'`
a felsorolt fájlokon (2026-10-19).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `improvements/framework-development.md` | 1. „Kötelező ellenőrzések” tábla, „a keret tesztjei” sor (`:31`); a `can-merge` bekezdés (`:33`) | a T0 + T1 + T1′ zárás, a végigfutás csak `e2e` tervnél | `L24-D7` |
| `improvements/framework-development.md` | 6. „A keret tesztjei” — 6.1–6.8 (`:117–213`) | újraírva: a rétegek (T0, T1, T1′, `E2E`), a mátrix csak a T0/T1-é, a futtatás (`--type auto|e2e`, `--lang`, `--model`), a terv két mezője, a környezet építése, a modell (Haiku, low, modell-ellenőrzés), a 2 USD-s keret, az ágak és a beültetett hibák, a mért idő és költség; a 6.3 (hatókör), a 6.6 platform-engedélyei, a 6.7 (állapotok) és a 6.8 T2/T3 sorai kiesnek | `L24-D1`–`L24-D9` |
| `improvements/meta-improve-prompts.md` | „Feladatod” — a tesztelési elv (`:505–522`) | a „legkisebb bizonyító halmaz” helyett: a záró tokenmentes, a végigfutás kérésre (`type: e2e`); a „Miért” új mondattal (a mátrix fenntarthatatlan költsége, 2. szakasz) | `L24-D7` |
| `improvements/meta-improve-prompts.md` | ellenőrzési lista 13. pont (`:553`) | „a terv típusa szerinti futás zöld”; a „fedi-e eset … platformot, CI-ágenst” a T0/T1-re szűkül | `L24-D6`, `L24-D7` |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” | egy `list24` összefoglaló bekezdés | — |
| `improvements/meta-improve-prompts.md` | scriptek tábla `:177` (`ci-run-review-merge.sh`: „a T3 PR-köre”), `:196` (a tesztkészlet leírása T0–T3) | a T3 PR-köre kiesik; T0, T1/T1′, `E2E` | `L24-D1`, `L24-D6` |
| `improvements/framework-development.md` | 5. „A kör menete” tábla (`:106`, `:111–112`) | a terv két mezője; a záró futás a terv típusa szerint; a `can-merge` | `L24-D7` |
| `improvements/framework-development.md` | 6.2 (`:141`), 6.5 (`:189`) | a referencia-jegyzék elfogadása: `--type auto --level 0 --accept` | `L24-D1` |
| `improvements/README.md` | `:82` (`can-merge`) | „a terv típusa szerinti zöld futást kér” | `L24-D7` |
| `ale-spec-directory-structure.md` | `:26` (`tests/` sor) | a rétegek: T0, T1/T1′, `E2E` (egy claude-os végigfutás, Haikuval, eldobható projektben); a `states/` nincs | `L24-D1`, `L24-D6` |
| `improvements/improvement-prompts/asdev-common.md` | 3. tábla (`:58–59`), 6. sablon (`:127`, `:139–156`) | a terv két mezője; a `--dry-run` hatóköre | `L24-D7` |
| `improvements/improvement-prompts/skills/*` és `agents/improvement-validator.md` | a tesztelési lépések (2. szakasz, kötés) | a terv két mezője, a záró futás, a `can-merge` | `L24-D7` |
| `docs/hu`, `docs/en` | — | **nem érintett, mérve**: a minta két találata (`docs/hu/quality-gates.md:12`, `docs/hu/self-healing-loops.md:278`) a termék saját fogalma (a keret konténere, ill. a tesztgenerálás), nem a keret tesztkészlete; a `docs/en` alatt 0 találat | — |
| `README.md`, `README-HU.md` | — | **nem érintett, mérve** (0 találat) | — |
