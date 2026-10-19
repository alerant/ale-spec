# `list24` — A keret tesztje: egyetlen olcsó, claude-os végigfutás a platform-mátrix helyett

> **Állapot:** `Specifikáció alatt` (2026-10-19) — a négy kérdés lezárva, validálásra vár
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
- a termék (`prompts/`, telepítők, `docs/`) — a kör csak a `tests/` és az `improvements/`
  fát írja.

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
| **összesen** | **16,6** | **26,2** | **16,2** | **31,1** |

- a fő munkamenet minden lépésben `claude-opus-5-5`: a T3 nem ad át `--model`-t
  (`tests/lib/t3core.py:170–176`, `cli_argv(combo.platform, prompt)`), így a gép alapmodellje
  fut; a T2 fő modellje `haiku` (`tests/lib/config.py`, `T2_MAIN_MODEL`);
- a subagentek a telepített frontmatter modelljével futnak (a naplókban `claude-opus-4-8`,
  `claude-sonnet-5`, `claude-haiku-4-5-20251001`; a forrás `prompts/models.json:186–198`) — a
  fő modell cseréje őket nem érinti;
- a T3 egy esetének mért ideje a `claude`-on 46–647 s (`tests/results/case-times.json`).

**A `claude` CLI** (`claude --version`: 2.1.303; `claude --help`): `--model <alias|id>`,
`--effort low|medium|high|xhigh|max`, `--max-budget-usd <összeg>` (csak `--print` mellett),
`--fallback-model`. A subagentek effort-szintjének állíthatósága nincs mérve — a `P1` méri.

**A mai T3 ágai** (`tests/lib/t3cases.py`): a `CHAIN` (`00` → `09`), a `SIDE_CHAIN`
(`quick-flow`, `after-00`-ról), az `EXTRA`-ban többek közt a `small-change` két változata
(`small-change`, `small-change.size`), a `validate-quick-flow` (`after-qf`-ről), a `09a-create-pr`
és a `09b-merge` (`after-08`-ról); előkészítő horgok: `PREPARE` (`:440` — `pr_mode`, `open_pr`,
`suspend`, `incomplete_input`, …). Önjavító hurkot kiváltó, ültetett hiba nincs: a `05` és a
`07` javító köre csak akkor fut, ha a modell maga hibázik.

**A kapu és a skillek kötése:**

- `improvements/scripts/improvement-gate.py:37–41`, `:408–447`: a `can-merge` egy zöld,
  nem `dev` futást kér erre a listára a `tests/results/` alatt;
- a `framework-test` blokk értelmezője `tests/lib/plan.py` (`KEYS`: `type`, `paths`, `extra`,
  `skip_exemptions`, `refresh_states`; `LAYERS` T0–T3);
- a fejlesztői skillek hivatkozásai: `asdev-common.md:59`, `:127`, `:139–156`;
  `asdev-create-improvement-spec/SKILL.md:73–77`; `asdev-impl-improvement-from-spec/SKILL.md:55–56`,
  `:91–95`; `asdev-merge-and-release/SKILL.md:28`; `asdev-report-bug/SKILL.md:56–57`;
  `asdev-create-spec-from-issue/SKILL.md:75–76`; `agents/improvement-validator.md:64–69`;
  `improvements/README.md:82`.

## 3. Döntések

- **`L24-D1` — Egy új réteg, a végigfutás (`E2E`).** A `tests/run-framework-test.py` rétegei:
  T0, T1, T1′ (tokenmentes) és `E2E` (tokenes). A kézi típusok: `--type auto` (T0 + T1 + T1′)
  és `--type e2e` (az `auto` + a végigfutás); a `smoke`, a `regression` és a `full` megszűnik.
  A szűkítő `--level 0|1|1p|e2e` a tesztkészlet fejlesztéséhez marad (`dev` típus).
- **`L24-D2` — Modell: Haiku 5.5, alacsony effort, mindenhol (Q1).** A fő munkamenet
  `claude -p … --model haiku --effort low --max-budget-usd <keret>` (a keret lépésenként a
  `config.E2E_BUDGET_USD`-ben); a subagentek modelljét a futtató az eldobható projektben, a
  telepítés után írja át a `.claude/agents/*.md` frontmatterében `haiku`-ra (a termék
  `models.json`-ja nem változik). A subagent effort-szintjét a `P1` méri; ha nem állítható, a
  `framework-development.md` kimondja. A tényleges modellt a futtató a CLI eseményeiből (`system`
  és `result` → `modelUsage`) olvassa ki, és **bukik**, ha bármelyik hívás nem Haikuval futott. A
  futás a lépésenkénti és az összesített költséget (`total_cost_usd`) és időt a `summary.md`-be
  írja. Ha egy lépés Haikuval piros, a futás piros — a végrehajtó nem vált magától nagyobb
  modellre; a diagnózishoz a `--model <alias>` kapcsoló van (`dev` futás, a körhöz nem számít).
- **`L24-D3` — A környezet a futás idejére épül, semmi nincs tárolva.** A futás egy ideiglenes
  mappában: a `tests/fixture/` másolata → `git init` + kezdő commit → csupasz helyi távoli
  (`origin`) → `install.sh --platform claude --prompt-lang <L> --project-lang <L> --path <mappa>
  --force --sdd-mode isolated` a forrásmásolatból → a subagent-modellek átírása → a `gh`-csonk
  (`tests/tools/gh`) a `PATH` elején. A `tests/states/`, a `make_states.py` és a `T0/states/*`
  megszűnik; a lánc minden lépése az előző lépés valódi kimenetéről indul. Bukásnál a mappa
  megmarad (az útja a naplóban).
- **`L24-D4` — Az ágak: 1–5 egy futásban (Q2).**
  1. a teljes út izolált lezárással: `00` → `01` → `02` → `03a` → `03b` → `04` → `05` → `06` →
     `07` → `08` → `09`;
  2. a központosított lezárás: a `08` utáni állapot másolatán `09a-create-pr` → `09b-merge`
     (a mai `pr_mode` / `open_pr` előkészítéssel);
  3. a másik út: a `00` utáni állapot másolatán `quick-flow` → `validate-quick-flow`;
  4. az apró út: a `00` utáni állapot másolatán `small-change` (elfogadott) és
     `small-change.size` (kódírás előtt elutasít);
  5. az önjavító hurkok ültetett hibával (`L24-D5`).

  Az ellenőrzések a mai T3-esetekéi (`tests/lib/t3cases.py` `checks` — kapu, mező, fájl, commit,
  tiszta munkafa), átemelve; a válaszlapok a meglévők közül azok, amelyeket ezek a lépések
  használnak.
- **`L24-D5` — A javító hurkot ültetett hiba indítja.** A futtató a `05` előtt determinisztikus
  hibát tesz a `tasks.md`-be (egy követelmény nyomát kiveszi — a pontos hiba a `P2` mérése: az
  a legkisebb, amelyet az `analyze-gate-check.py` biztosan jelez), a `07` előtt pedig a kódba
  (egy ellenőrző által biztosan jelzett hibát — pl. egy elbukó egységteszt vagy egy lint-hiba;
  a `P2` méri, melyik indítja megbízhatóan a javító kört). Az ellenőrzés: a hurok nyoma a lemezen
  — a `failure-counter.json` legalább egy javítási kísérlettel, a `validation-report.md`-ben
  legalább két `## Round` blokk —, és a lépés végül zöld. Ültetett hiba nélkül a hurok nem
  tesztelt ág.
- **`L24-D6` — A T2 és a T3 kivezetése.** Törlődik: `tests/lib/t2.py`, `t3.py`, `t3core.py`,
  `t3cases.py` (a használt részük az új `tests/lib/e2e.py`-ba költözik), `tests/lib/scope.py`,
  `tests/tools/make_states.py`, `tests/states/`, a nem használt válaszlapok, a `config.py`
  többi platformra és a T2/T3-ra vonatkozó beállításai (`PLATFORM_PARALLELISM` platformsorai,
  `CLI` a `claude` kivételével, `CLI_RESTRICTED`, `T2_*`, `T3_*`, `LEGACY_*` T2/T3 része), a
  `catalog.py` T2/T3 teljesség-sorai és a `T0/states/*` esetek. A T0, T1, T1′ esetei
  változatlanok.
- **`L24-D7` — A végigfutás csak kérésre fut (Q4).** A kör tesztterve a `### 6.1 Tesztelés`
  blokkjában `type: auto` vagy `type: e2e`; az `--auto` futás mindig T0 + T1 + T1′ (tokenmentes),
  a végigfutás csak `type: e2e` tervnél vagy kézi `--type e2e`-re indul. A `can-merge` a terv
  típusának megfelelő zöld futást kéri (`e2e` tervnél egy zöld `e2e` futást). A terv mezői:
  `type` és `skip_exemptions`; a `paths`, az `extra` és a `refresh_states` megszűnik (a
  `scope.py`-val együtt) — a hatókör már nem fájlfüggő.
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
| Q2 | Mely ágakat vigye végig a teszt? | lezárva (2026-10-19) | 1–5: teljes út, központosított lezárás, quick-flow, small-change, a két hurok ültetett hibával; a mellék-skillek kimaradnak | `L24-D4`, `L24-D5` |
| Q3 | Mi marad a mai tesztkészletből? | lezárva (2026-10-19) | T0 + T1 + T1′ marad; T2, T3, az állapotok és a generátor kimegy | `L24-D6` |
| Q4 | Mikor fusson a végigfutás, mit kérjen a `can-merge`? | lezárva (2026-10-19) | **csak kérésre**; a záró kapu a T0 + T1 + T1′-t kéri, `e2e` tervnél az `e2e` futást | `L24-D7` |

## 5. Végrehajtási csomagok

- **`P1` — A végigfutás váza és a Haiku-mérés** (`L24-D1`–`L24-D3`, `L24-D8`). Új
  `tests/lib/e2e.py`: a környezet építése, a `claude` hívás (`--model haiku --effort low
  --max-budget-usd`), a subagent-modellek átírása, a modell-ellenőrzés az eseményfolyamból, a
  költség és az idő gyűjtése; a `config.py`-ban az `E2E_*` beállítások. Mérés: a subagent
  effort-szintje állítható-e; a `00` → `01` → `02` lánc Haikuval zöld-e (`--level e2e`,
  `dev`). Az eredmény (zöld/piros, USD, perc) a Naplóba. **Megállás:** ha a `00`–`02` Haikuval
  két próbából kétszer piros keret-hiba nélkül, a végrehajtás megáll, és a Felhasználó dönt a
  modellről.
- **`P2` — A lánc és az ágak** (`L24-D4`, `L24-D5`, `L24-D9`). A fő lánc a `09`-ig, a 2–4. ág
  elágazása (állapotmásolat a közös pontról, párhuzamos indítás), az ültetett hibák a `05` és a
  `07` előtt, a hurok-ellenőrzések; az ellenőrzések átemelése a `t3cases.py`-ból; a használt
  válaszlapok (`hu`, `en`).
- **`P3` — A régi rétegek kivezetése** (`L24-D6`, `L24-D7`). A törlések; a `run-framework-test.py`
  típusai és rétegei; a `plan.py` új kulcskészlete (`type`, `skip_exemptions`) és típusai
  (`auto`, `e2e`); a `catalog.py`/`t0.py` T2/T3 és `states` részei; a `.gitignore`
  `tests/results/make-states` sora, ha van. E lista `6.1` blokkja az új alakra (`type: e2e`).
- **`P4` — A kapu és a fejlesztői skillek** (`L24-D7`). `improvement-gate.py can-merge` (a
  terv típusa szerinti zöld futás); `asdev-common.md` (3. tábla, 6. sablon); az
  `asdev-create-improvement-spec`, `asdev-report-bug`, `asdev-create-spec-from-issue`,
  `asdev-impl-improvement-from-spec`, `asdev-merge-and-release` skill és az
  `improvement-validator` ágens tesztelési lépései.
- **`P5` — Dokumentáció** (9. szakasz): `framework-development.md` 1. tábla és 6. szakasz,
  meta-prompt, `improvements/README.md`, `ale-spec-directory-structure.md`.
- **`P6` — Záró futás.** `python3 tests/run-framework-test.py --auto --plan
  improvements/improvement-cycles/improve-list24.md` (a terv `type: e2e` → T0 + T1 + T1′ +
  végigfutás `hu-hu`); az azonosító, a költség és az idő a Naplóba.

## 6. Elfogadási próbák

- **`E1`** — `python3 tests/run-framework-test.py --type e2e --dry-run` kiírja a fő láncot és a
  2–4. ágat a lépéseikkel, a nyelvpárt (`hu-hu`), a modellt (`haiku`, `low`) és a becsült időt;
  a T2/T3 nem szerepel.
- **`E2`** — a `P6` futás zöld; a `summary.md` lépésenként és összesítve mutatja a költséget
  (USD) és az időt; a futás 60 percen belül.
- **`E3`** — a `P6` futás eseményfolyamában minden hívás modellje Haiku (a fő munkamenet és a
  subagentek is); ellenpróba (`dev`, `P1`): egy átíratlanul hagyott subagent-modellel a futás
  piros, a nem Haiku modell megnevezésével.
- **`E4`** — a hurkok: a `05` és a `07` esetében a lemezen a javítás nyoma (`failure-counter.json`
  ≥ 1 kísérlet, `validation-report.md` ≥ 2 `## Round`), és mindkét lépés végül zöld.
- **`E5`** — `python3 tests/run-framework-test.py --auto --dry-run --plan <egy type: auto terv>`:
  csak T0, T1, T1′ esetek, a végigfutás nem; a futás tokent nem fogyaszt.
- **`E6`** — `improvement-gate.py can-merge`: `type: auto` tervnél egy zöld `auto` futás elég;
  `type: e2e` tervnél `auto` futással `exit 1` a hiányzó végigfutás megnevezésével, zöld `e2e`
  futással `exit 0` (eldobható git-tárolóban, a meglévő `T0/scripts` mintájára, ha az
  `improvement-gate.py` esete ott él; különben kézi próba a Naplóba).
- **`E7`** — nincs `tests/states/`, `tests/tools/make_states.py`, `tests/lib/{t2,t3,t3core,t3cases,scope}.py`;
  `grep -rnE '\bT2\b|\bT3\b|make_states|tests/states|refresh_states|--type (smoke|regression|full)'`
  a `tests/`, `improvements/` (a kör-listák és a `backup/` nélkül) és az
  `ale-spec-directory-structure.md` fájlokon nem talál élő hivatkozást.
- **`E8`** — `python3 tests/run-framework-test.py --type e2e --lang en --dry-run` az `en-en` párt
  mutatja.
- **`E9`** — a kötelező ellenőrzések zöldek: `lang-parity-check.py` (+ `--strict`),
  `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check`.

### 6.1 Tesztelés

A kör a tesztkészletet magát cseréli le, ezért a záró futás a **saját új futtatójával** fut: a
`P3` ezt a blokkot az új alakra írja át (`type: e2e`, a `paths`, `extra`, `refresh_states`
nélkül), és a `P6` a végigfutást is lefuttatja (`E2`–`E4`) a T0 + T1 + T1′ mellett. Skip-felmentés
nincs. Kiinduló állapotot nem kell frissíteni — a `tests/states/` megszűnik.

A blokk addig a **mai** alakban áll, hogy a mai futtató értelmezze. A mai `--auto --dry-run`
számolt hatóköre (lent) a `tests/` változása miatt az érintett rétegek teljes futása — ez a
régi futtató becslése, a kör végén nem ez fut.

```framework-test
type: auto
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
extra: []
skip_exemptions: []
refresh_states: []
```

A mai futtató kimenete (`python3 tests/run-framework-test.py --auto --dry-run --plan
improvements/improvement-cycles/improve-list24.md`, 2026-10-19):

```text
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list24.md
  mátrix: 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  a futtató számolta hatókör: teljes mátrix (T0–T3 minden skillre, minden platformon, a négy nyelvpáron)
  a terv hatóköre: T0; T1; T1′
  a terv szűkebb a számoltnál → a bővebb fut
  ténylegesen fut: teljes mátrix (T0–T3 minden skillre, minden platformon, a négy nyelvpáron)
  esetek: 1221; becsült idő: 38.0 perc
  okok: (a `tests/` változása miatt a teljes mátrix; a többi fájl dokumentáció → a „mindig” sor)
```

## 7. Napló

- 2026-10-19 — felvétel a `main` `945e9ab`-ről; a mérések (2. szakasz); Q1–Q4 lezárva; a régi
  `list24`/`list25` tervezet törölve a mappából (a `backup/`-ban követetlenül megvan).

## 8. Végrehajtási utasítás

1. Csak validálás (`/asdev-validate-improvement improve-list24`) és a Felhasználó jele után.
2. Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6`; csomagonként egy commit
   (`feat|docs: improve-list24 Pk — …`), a `-tasks.md` pipája és a Napló sora ugyanabban.
3. Csomagonként a tokenmentes rétegek (`--level 0`, `--level 1`, `--level 1p`) zöldek; a
   végigfutás tokenes próbái csak a `P1`-ben (a `00`–`02`), a `P2`-ben (az ágak egyenként,
   `dev`) és a `P6`-ban futnak — a tokenekkel takarékosan.
4. **Megállás:** a `P1` megállási pontja (Haiku a `00`–`02`-n); ha az ültetett hiba a `P2`-ben
   nem indítja megbízhatóan a hurkot (két próbából egyszer sem); piros `P6` futás, amely nem a
   kör hibája; minden olyan döntésnél, amely a `L24-D*`-on kívül esik.
5. A zárás: `Végrehajtás kész`, az állapot-tábla újragenerálva.

## 9. Dokumentáció

Mérés: `grep -rnE 'run-framework-test|framework-test|make_states|tests/states|\bT2\b|\bT3\b|--type (smoke|regression|full)|kiinduló állapot|case-times|tests/answers|keret tesztjei'`
a felsorolt fájlokon (2026-10-19).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `improvements/framework-development.md` | 1. „Kötelező ellenőrzések” tábla, „a keret tesztjei” sor (`:31`); a `can-merge` bekezdés (`:33`) | a T0 + T1 + T1′ zárás, a végigfutás csak `e2e` tervnél | `L24-D7` |
| `improvements/framework-development.md` | 6. „A keret tesztjei” — 6.1–6.8 (`:117–213`) | újraírva: a rétegek (T0, T1, T1′, `E2E`), a mátrix csak a T0/T1-é, a futtatás (`--type auto|e2e`, `--lang`, `--model`), a terv két mezője, a környezet építése, a modell (Haiku, low, budget, modell-ellenőrzés), az ágak és az ültetett hibák, a mért idő és költség; a 6.3 (hatókör), a 6.6 platform-engedélyei, a 6.7 (állapotok) és a 6.8 T2/T3 sorai kiesnek | `L24-D1`–`L24-D9` |
| `improvements/meta-improve-prompts.md` | „Feladatod” — a tesztelési elv (`:507–519`) | a „legkisebb bizonyító halmaz” helyett: a záró tokenmentes, a végigfutás kérésre (`type: e2e`); a „Miért” új mondattal (a mátrix fenntarthatatlan költsége, 2. szakasz) | `L24-D7` |
| `improvements/meta-improve-prompts.md` | ellenőrzési lista 13. pont (`:553`) | „a terv típusa szerinti futás zöld”; a „fedi-e eset … platformot, CI-ágenst” a T0/T1-re szűkül | `L24-D6`, `L24-D7` |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” | egy `list24` összefoglaló bekezdés | — |
| `improvements/README.md` | `:82` (`can-merge`) | „a terv típusa szerinti zöld futást kér” | `L24-D7` |
| `ale-spec-directory-structure.md` | `:26` (`tests/` sor) | a rétegek: T0, T1/T1′, `E2E` (egy claude-os végigfutás, Haikuval, eldobható projektben); a `states/` nincs | `L24-D1`, `L24-D6` |
| `improvements/improvement-prompts/asdev-common.md` | 3. tábla (`:59`), 6. sablon (`:127`, `:139–156`) | a terv két mezője; a `--dry-run` hatóköre | `L24-D7` |
| `improvements/improvement-prompts/skills/*` és `agents/improvement-validator.md` | a tesztelési lépések (2. szakasz, kötés) | a terv két mezője, a záró futás, a `can-merge` | `L24-D7` |
| `docs/hu`, `docs/en` | — | **nem érintett, mérve**: a találatok (`quick-start.md:5`, `:127`, `:130`; `quality-gates.md:12`; `self-healing-loops.md:278`; `model-selection.md:29`) a termék saját fogalmai (a projekt `tests/` mappája, egy kiinduló állapot más értelemben), nem a keret tesztkészlete | — |
| `README.md`, `README-HU.md` | — | **nem érintett, mérve** (0 találat) | — |
