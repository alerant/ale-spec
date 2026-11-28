# `list32` — A `testmo` gyári plugin: a validálás eredményei és a teszt-forgatókönyvek a Testmo-ban

> **Állapot:** `Specifikáció alatt` (2026-11-29) — felvéve; a kérdések nyitva
> **Branch:** `improve-list32`
>
> **A cél** (a Felhasználó, 2026-11-28): *„új gyári command plugin, amely a validálás teszt-riportjait (JUnit XML)
> a Testmo-ba tölti fel automation run-ként”* — a projekt teszt-eredményei a ciklus végén ne csak a ciklus
> `test-report/` mappájában legyenek, hanem a csapat Testmo-példányában is, futásonként visszakereshetően (melyik
> ciklus, melyik kör, melyik commit, melyik ág); és *„a 03b `TS-NN` forgatókönyvei Testmo-tesztesetként”*, az
> automatizált eredmények hozzájuk kötve. 2026-11-29: *„A Testmo be kell kerüljön a gyári pluginek közé. És úgy
> teszteld, hogy futtatsz tényleges validate kört, hogy feltöltsön eredményeket, amiket én utólag majd le tudok
> ellenőrizni.”* A forrás a `improve-list31-for-nextcycle.md` `testmo` sora és a 2026-11-28/29-i beszélgetés (a
> felvétel előtti döntések: `L32-D2`–`L32-D7`, `L32-D10`).
> Kiinduló `main`: `b02fac0` (a `list31` beolvasztva: mind a 32 pont fut, az `after_plan_test` is).

## 1. A kör hatóköre

**Benne van:**

- a `testmo` gyári `command` plugin (`prompts/plugins/testmo/`: `plugin.json`, `run.py`, `setup_plugin.md`) két
  üzemmóddal, példányonként egy (`mode`):
  - `results` — a validálás utolsó körének JUnit-eredményei egy Testmo automation run-ba, az `after_validate`-en;
  - `cases` — a `plan.md` `TS-NN` forgatókönyvei Testmo-tesztesetként (idempotens frissítés), az `after_plan_test`-en;
    és a `results` futás eredményeinek összekötése ezekkel az esetekkel;
- a keret apró, a pluginhoz szükséges kiegészítései (a bemenet és a `results.json` — `Q2`, `Q3`);
- a `docs/{hu,en}/plugins.md` pont-ábrájának táblázattá alakítása (`L32-D10`);
- az `/as-project-setup plugins` ajánlása (`Q5`);
- a T0-esetek, az élő próba a labor-példányon (`Q6`), a dokumentáció (9.).

**Nincs benne:**

- a korábbi (bukott) körök utólagos feltöltése (`rounds: all`) és kézi újrafeltöltés — egy későbbi beállítás;
- az `after_merge_deploy_test` (a dev-teszt eredménye) bekötése — ma is köthető egy példánnyal, de alap-bekötést
  nem kap, és a próba sem méri;
- a plugin-szerződés verziója (`contract: 1`) — a bemenet csak új, opcionális mezőket kap (`Q2`);
- a Testmo kézi tesztfuttatásai (test run) — csak automation run és teszteset.

## 2. A mért állapot (2026-11-29, `main` `b02fac0`)

### 2.1 A pont és a bemenet

- Az `after_validate` a validálás zárásakor fut, egyszer, **minden kimeneten**; a megállás-ágon `--stopped`-dal
  (`docs/hu/plugins.md:87`). A `--stopped` alatt minden `FAIL_*` csak figyelmeztet; a valódi záráson a `FAIL_*`
  megállás: a validálás nem zárul PASS-szal (`plugins.md:151`). Az `out_dir`:
  `<c>/test-report/validate/round-NN/plugins/after_validate/<példány>/` (az utolsó kör), a PR körében a
  `pr-validate/` alatt (`plugins.md:217`). A CI-ben is fut (`plugins.md:114`).
- Az `after_plan_test` a 03b megerősítése után, a státuszírás és a záró commit előtt fut; a `FAIL_*` a 03b
  zárását állítja meg (`plugins.md:76`); `out_dir`: `<c>/plugins/after_plan_test/<példány>/`.
- **A bemenet nem mondja meg a kört és a kimenetet:** a `cycle.round` csak a `validate_scan`-en kerül az
  `input.json`-ba (`prompts/scripts/plugin-run.py:144–147`; a séma: `plugin-input.schema.json`, „only at
  validate_scan”), és a `--stopped` jelzés sem (a futtató csak a saját állapotában tartja, `plugin-run.py:356`).
  Az `after_validate` plugin a kör mappáját ma csak az `out_dir`-ből vezethetné le, a kimenetet sehonnan.
- A `cycle` mezői: `id`, `dir`, `base_commit`, `head_commit` (`plugin-input.schema.json`); az ág és a PR-szám nincs
  benne — a CI-ben az `AS_PR_ID`, `AS_HEAD_REF`, `AS_BASE_REF` környezeti változók adják (a `sonar-remote` így
  olvassa, `prompts/plugins/sonar-remote/run.py:30–33`), helyben a `git`.
- A plugin a keretből csak az `alespec_plugin`-t importálhatja (`alespec_plugin.py:4–6`); a titok a `secret()`-en
  át jön (környezet → `.alespec-secrets/` → `.alespec-env/`), és a `finish()` csak az üzenetben, a tételekben, az
  utasításban és a `reports`-ban felsorolt fájlokban maszkol (`alespec_plugin.py:228–240`) — egy más naplóba írt
  token nem maszkolódik.

### 2.2 A kör eredményei

- A TR3 riport-tábla (`prompts/lang/hu/00-project-setup.md:295–300`) oszlopai: kategória, futtatási kategóriák,
  eszköz, riport-parancs, artefaktum — **formátum oszlopa nincs**, és főleg HTML-artefaktumokat sorol. A `junit`
  formátum a futtatási táblák `Formátum` oszlopában áll (a projekt-szintű tábla `00-project-setup.md:327`, a
  ciklusban a `plan.md` gépi táblája).
- A kör `results.json`-ja kategóriánként rögzíti a lefutott sort (`run-tests.py:2586–2591`): `kategoria`, `tipus`,
  `fazis`, `forras`, `parancs`, `kornyezet`, `passed` / `failed` / `skipped`, `failed_items`, `eredmeny` (a kör
  mappájába másolt eredményfájl **abszolút** útja, `:2647–2653`), `status`; mellette a `commit` és a `dirty`
  (`run-tests.py:100–113`). **A formátum nincs benne** — a szkript csak belül dönt rajta (`:2654`
  `row["formatum"].startswith("junit")`).

### 2.3 A terv adatai (`plan.md`)

- A `TS-NN` blokk alakja (`prompts/skills-en/03b-write-test-plan.md:322–331`): `#### TS-01 [remote] — <név>
  (DoD-02, DoD-05)`, utána a „mit tesztelünk” és az „előfeltétel” sor (a mezőnevek nyelvfüggők), a négyoszlopos
  lépés-tábla (`#`, lépés, hívás, elvárt eredmény), a takarítás sora és REST-nél egy ```` ```http ```` blokk.
  Parse-olója: `doc_parsers.parse_ts_blocks` (`prompts/scripts/doc_parsers.py:260`).
- **A JUnit-teszt ↔ `TS-NN` pár ma is gépileg olvasható:** a terv teszt-adatlapjainak „Teszt-esetek” sora
  (`f_test_cases`) teszt-függvény → `TC-` / `TS-` azonosító párokat ad; olvasója a
  `doc_parsers.plan_test_case_map` (`doc_parsers.py:372`), és erre épül a `07` kapujának címke ↔ bizonyíték
  összevetése (`validate-gate-check.py:1382–1400`). A plugin ezt a modult nem importálhatja (2.1).

### 2.4 A Testmo (a labor-példány, `https://dt-demo.testmo.net`, 2026-11-29, csak olvasó vagy semmit nem létrehozó hívások)

- **A REST API a teljes automation run életutat tudja, JSON-nal:** `POST /api/v1/projects/{id}/automation/runs`
  (üres törzzsel `422`: „name”, „source” kötelező), `POST automation/runs/{id}/threads`,
  `POST automation/runs/threads/{id}/append`, `POST automation/runs/{id}/complete` (nem létező azonosítóval mind
  `404` a megnevezett erőforrással — az útvonal él). **JUnit-et az API nem fogad:** a JUnit → JSON átalakítást a
  CLI végzi (`@testmo/testmo-cli` 1.5.0, `dist/parsers/junit.js`, 544 sor; a csomag licence „All rights reserved”).
  A CLI által küldött teszt-tétel: `key` (a `<classname>.<name>` sha256-ja), `name`, `status` (`passed`,
  `failure`, `error`, `skipped`), `elapsed`, `folder` (a `classname`), `file`, `line`, `fields`, `artifacts`;
  kötegenként legfeljebb 250 teszt (`dist/config.js`). A run létrehozásakor: `name`, `source`, `tags`,
  `milestone` / `milestone_id`, `config`, `fields`, `links`, `artifacts`.
- **A CLI konténerben:** `podman run --rm node:22-alpine npx -y @testmo/testmo-cli --version` → `1.5.0`, a
  letöltéssel együtt 13,4 s (az image letöltése nélkül); a `--milestone` csak meglévő mérföldkövet keres név
  szerint, és a `--tags` a Testmo mérföldkő-szabályaival is köthet futást mérföldkőhöz (a CLI súgója).
- **A meglévő futások alakja** (`demo-app-2`, id 2, 3 futás): név `MR !3 8984c357`, forrás `unit-integration`,
  egy thread, `fields` / `links` / `tags` üres — a csapat eddig a CLI egyetlen `submit`-jével töltött fel.
- **A tesztesetek:** a `dt-demo` (id 1) sablonjai: `Case (steps)` id 2 (mezők: Priority, Description, Steps —
  `type: 10`), `Case (text)` id 3 (alap), `Case (BDD)` id 4; mappa és mérföldkő még nincs; egyik projektben sincs
  teszteset. `POST projects/1/cases` egy hibás tétellel `422`: „Field 'custom_steps' is not defined for
  template_id 3” — a lépésekhez a `template_id: 2` kell —, és **„Automation linking is disabled for this
  project.”** — az automatizált eredmények esetekhez kötése a projekt beállításaiban ki van kapcsolva.
- A token a `secrets/testmo-api-key` `TESTMO_TOKEN=` sorában (600-as jog); minden hívás `curl -K`-val ment, a
  token nem került parancssorba vagy kimenetbe.

### 2.5 A pont-ábra a dokumentációban

- A `docs/{hu,en}/plugins.md` „A pontok” szakaszában egy ```` ```anchors ```` kódblokk mutatja fázisonként a
  pontok helyét a lépések között (`docs/hu/plugins.md:38–55`). Renderelője nincs (nyers, széles kódblokk), a
  `[…]` jelölés (a fázis saját lépése) nincs megmagyarázva, és a „központi CI” sora fázisnak látszik. A T0 méri:
  van-e ```` ```anchors ```` blokk mindkét nyelven, és benne mind a 32 pont neve (`tests/lib/t0plugins.py:336–345`).

### 2.6 A gyári pluginok száma és helyei

- 11 gyári plugin; a szám és a lista: `README.md:318`, `README-HU.md:318`, `docs/{hu,en}/README.md:29`,
  `docs/{hu,en}/installation.md:122`, `docs/{hu,en}/plugins.md:417–433` (a gyári pluginok táblája),
  `ale-spec-directory-structure.md:225–235`. Az `install-plugin` a `prompts/plugins/` mappából listáz.
- Az `/as-project-setup plugins` interjúja a `validate_scan` mellé ajánl pluginokat
  (`00-project-setup.md:392`); eredmény-feltöltőt nem.

## 3. Döntések

| # | Döntés | Alap |
|---|---|---|
| `L32-D1` | A plugin neve `testmo`, típusa `command`; angol leírása: *„Test results of the validation as a Testmo automation run, and the test plan's scenarios as Testmo test cases linked to those results.”* | a Felhasználó parancsa (`/asdev-create-plugin testmo`), a skill 2. lépése |
| `L32-D2` | **Hibakezelés két szinten.** Beállítási hiba (hiányzó `instance`, `project_id`, a token neve vagy értéke, ismeretlen `mode`) → `FAIL_FATAL`, az `instructions` a teendővel. Futás közbeni hiba (`401`, `403`, elérhetetlen példány, `5xx`, időtúllépés) → alapból `PASS` figyelmeztetéssel (az üzenetben és a riportban); `fail_on_upload_error: true` → `FAIL_FATAL`. Mindkét módra (`results`, `cases`) ugyanígy — az `after_plan_test`-en a `FAIL_*` a 03b zárását állítaná meg (2.1). `FAIL_FIXABLE` nincs: egyik ponton sincs javító hurok, ami a tételt feldolgozná. | 2026-11-28 beszélgetés, 1. kérdés (2.1) |
| `L32-D3` | **`results`: csak `after_validate`, az utolsó kör, minden kimeneten, a CI-ben is.** A futás neve `cycle-NN · round-NN`, a PR körében `· pr`, a megállás-ágon `· STOPPED`. `skip_in_ci` / `only_in_ci` megmarad. A `validate_scan` nem: ott a `FAIL` a javító hurkot hajtaná, és a riportok még nincsenek kész. | 2026-11-28, 2. kérdés |
| `L32-D4` | **A feltöltendő fájlok forrása a kör `results.json`-ja** — a lefutott kategóriák `junit` formátumú eredményfájljai; a kategória a Testmo-forrás (`source`, `source_prefix`-szel), a `commit` és a `dirty` a futás mezői közé. Nem a TR3 tábla (nincs formátum oszlopa). | 2026-11-29, 1/4 (2.2) |
| `L32-D5` | **Hiányzó junit fájl → figyelmeztetés**, a többi feltöltődik; ha egyetlen junit fájl sincs → `SKIPPED`. A riport meglétét a `report-gate-check.py` már számon kéri. | 2026-11-29, 2/4 |
| `L32-D6` | **Címkék, a mérföldkő opcionális.** A futás címkéi: `alespec`, `cycle-NN`, az ág (normalizálva). `milestone: ""` (alap) — nincs mérföldkő; egy név → a futás ahhoz a meglévő mérföldkőhöz kerül (nem jön létre; hiányzó mérföldkő → figyelmeztetés). A futás mezői (`fields`): ciklus, kör, commit, ág, `dirty`, kimenet; linkek (`links`): a PR és a CI-futás, ha van. | 2026-11-29, 3/4 (2.4: a CLI is csak meglévőt keres) |
| `L32-D7` | **Egy körben a két mód.** A `cases` mód a `results` mellett ebben a körben készül, egy második példányként (`mode: cases`, `after_plan_test`): ugyanaz a beállítás, token és HTTP-kliens, és az összekötés csak együtt próbálható ki. | 2026-11-29 (a Felhasználó rám bízta) |
| `L32-D8` | **A tesztesetek helye és azonosítása.** A ciklusnak egy mappa (`folder`) a Testmo-projektben, a ciklus mappájának nevével (`cycle-03-checkout`); az eset neve `TS-NN — <név>`, címkéi `alespec`, `cycle-NN`, `TS-NN`; sablon `Case (steps)` (a `template` beállítás neve szerint, a `GET projects/{id}/templates` adja az azonosítót); a lépés-tábla soronként egy lépés (lépés + hívás → lépés, elvárt eredmény → elvárt), a „mit tesztelünk” és az „előfeltétel” a leírásba. Az idempotencia kulcsa a mappa + a `TS-NN` címke: a meglévő eset frissül (`PATCH`), új eset csak hiányzó `TS-NN`-hez. Kötegenként legfeljebb 100 eset. | a Felhasználó indító promptja (2026-11-28), a TS-blokk alakja (2.3); a `TS-NN` ciklusonként újraindul, ezért kell a ciklus a kulcsba |
| `L32-D9` | **Gyári plugin, a teljes gyári helyekkel:** `install-plugin` listája, a `docs/{hu,en}/plugins.md` gyári-plugin táblája és alfejezete, a nyitólapok és a telepítési oldal száma (11 → 12), az `ale-spec-directory-structure.md`. | 2026-11-29, a Felhasználó (2.6) |
| `L32-D10` | **A pont-ábra táblázat lesz.** A ```` ```anchors ```` blokk helyén mindkét nyelven egy táblázat (fázis, parancs, a pontok és a lépések sorrendje), jelmagyarázattal (félkövér = pont, dőlt = a fázis saját lépése), egy `<a id="anchor-map">` horgony alatt; a központi CI PR-köre egy megjegyzés a tábla alatt. A T0 ugyanazt méri: a horgony utáni táblában mind a 32 pont neve. | 2026-11-29, a Felhasználó: „ok” (2.5) |

## 4. Kérdések

| # | Kérdés | Állapot | Válasz és hová került |
|---|---|---|---|
| `Q1` | **Hogyan beszéljen a plugin a Testmo-val:** közvetlen REST-hívás Pythonból (a JUnit → JSON átalakítás a pluginban, `xml.etree`), vagy a hivatalos CLI egy node-konténerben (`npx @testmo/testmo-cli@<verzió>`)? A `cases` módhoz a CLI nem ad parancsot, ott mindenképp REST kell (2.4). | nyitva | |
| `Q2` | **A bemenet kiegészítése:** a keret adja-e az `after_validate` (és a többi validate-pont) bemenetében a kört (`cycle.round`) és a megállás-ágat (`point.stopped: true`), és a `results.json` kategória-tételében a formátumot (`formatum`)? Ma egyik sincs (2.1, 2.2). | nyitva | |
| `Q3` | **A terv adatai a pluginnak:** a keret adja-e a bemenetben a `TS-NN` blokkokat (`cycle.scenarios`, a `parse_ts_blocks` eredménye) és a teszt-függvény → `TS-NN` párokat (`cycle.test_cases`, a `plan_test_case_map` eredménye), vagy a plugin maga parse-olja a `plan.md`-t? (2.3) | nyitva | |
| `Q4` | **A megszűnt `TS-NN` esete:** ha egy korábban feltöltött `TS-NN` a terv új változatában már nincs (a tervet javították), mi legyen a Testmo-esettel — marad, címkét kap (`alespec-retired`), vagy törlődik? | nyitva | |
| `Q5` | **Az `/as-project-setup plugins` ajánlja-e a Testmót** (`00-project-setup.md:392`): „ha a csapat Testmo-t használ: `testmo` `results` az `after_validate`-re, `cases` az `after_plan_test`-re”? | nyitva | |
| `Q6` | **Az élő próba módja:** a Felhasználó valódi validálási kört kért, amelynek eredményeit utólag Testmo-ban ellenőrzi; a `cases` mód miatt a teljes út kell (a 03b-től). Kézzel vezetett futás egy scratch-projektben, vagy a végigfutás egy, csak tokennel induló ága? | nyitva | |

## 5. Végrehajtási csomagok

_A kérdések lezárása után véglegesítve; a váz a szokásos plugin-csomagok szerint._

| # | Csomag | Döntés |
|---|---|---|
| `P1` | A keret kiegészítései (a `Q2`, `Q3` válasza szerint): `plugin-run.py`, `plugin-input.schema.json`, `run-tests.py`, a T0-esetük | `Q2`, `Q3` |
| `P2` | A plugin: `prompts/plugins/testmo/plugin.json`, `run.py`, `setup_plugin.md` — angolul, `lang/` nélkül, a `templates/` mintájából; a `results` és a `cases` mód, a `check` | `L32-D1`–`L32-D8` |
| `P3` | A T0-esetek: `tests/lib/t0plugins_testmo.py` (csonk Testmo-szerver), a `tests/lib/t0scripts.py` `CASES`-ébe kötve; `plugin_loader.py validate` és `selftest` | `L32-D2`–`L32-D8` |
| `P4` | A pont-ábra táblázattá, a T0 átírása | `L32-D10` |
| `P5` | A dokumentáció (9.) és a gyári helyek | `L32-D9` |
| `P6` | Az élő próba (a `Q6` szerint), a futások URL-jei a Naplóba | `Q6` |
| `P7` | Zárás: a meta-prompt, a keret tesztje | — |

## 6. Elfogadási próbák

_A kérdések lezárása után véglegesítve._

| # | Próba |
|---|---|
| `E1` | `plugin_loader.py validate` és `selftest` zöld a `testmo` kódra; `install-plugin.sh --list` mutatja |
| `E2` | T0, `results`: siker → `PASS` a futás URL-jével; `401` → `PASS` figyelmeztetéssel, `fail_on_upload_error: true`-val `FAIL_FATAL`; nincs junit → `SKIPPED`; hiányzó beállítás → `FAIL_FATAL`; a token nincs a naplóban, a `result.json`-ban és a riportban |
| `E3` | T0, `cases`: új `TS-NN` → létrehozás; meglévő → frissítés, nem duplikál; a megszűnt `TS-NN` a `Q4` szerint |
| `E4` | A pont-ábra táblázat mindkét nyelven, a T0 zöld rajta |
| `E5` | Az élő próba: a `dt-demo` (id 1) projektben a zöld ciklus futása és esetei, és egy bukott, `· STOPPED` futás; a futások URL-jei a Naplóban; a Felhasználó ellenőrizte |
| `E6` | A keret tesztje zöld (`tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list32.md`) |

### 6.1 Tesztelés

_A `Q6` lezárása után kitöltve (a `--auto --dry-run` kimenetével)._

```framework-test
type: auto
skip_exemptions: []
```

## 7. Napló

- 2026-11-29 — felvétel a `main` `b02fac0`-ról; a felvétel előtti döntések (`L32-D2`–`L32-D7`, `L32-D10`) a
  2026-11-28/29-i beszélgetésből; mérés a labor-példányon (2.4), csak olvasó és semmit nem létrehozó hívásokkal.

## 8. Végrehajtási utasítás

_A kérdések lezárása után._

## 9. Dokumentáció

_Mérve 2026-11-29 (`grep` a `gyári plugin`, `factory plugin`, `tizenegy`, `eleven`, `11`, `anchors`, `after_validate`,
`after_plan_test` fogalmakra); a kérdések lezárása után kiegészítve._

| Oldal | Szakasz | Változás | Döntés |
|---|---|---|---|
| `docs/{hu,en}/plugins.md` | „A pontok” (`:38–55`) | a ```` ```anchors ```` blokk helyén a táblázat, jelmagyarázattal | `L32-D10` |
| `docs/{hu,en}/plugins.md` | a gyári pluginok táblája (`:417–433`) és egy új alfejezet `testmo` | mire való, a két mód, a pontok, a `plugin_settings`, a token helye (`.alespec-secrets/`), egy példány-config, a jellemző hibák | `L32-D1`–`L32-D9` |
| `docs/{hu,en}/plugins.md` | a bemenet leírása | a `Q2` / `Q3` szerinti új mezők | `Q2`, `Q3` |
| `README.md`, `README-HU.md` | a dokumentáció-tábla (`:318`) | „tizenegy” → „tizenkét” gyári plugin | `L32-D9` |
| `docs/{hu,en}/README.md` | `:29` | ugyanaz | `L32-D9` |
| `docs/{hu,en}/installation.md` | `:122` | a 11 → 12 és a lista (`testmo`) | `L32-D9` |
| `ale-spec-directory-structure.md` | a `prompts/plugins/` tábla (`:225–235`) | új sor: `testmo/` | `L32-D9` |
| `prompts/lang/{hu,en}/00-project-setup.md` | a plugin-ajánlás (`:392`) | a `Q5` szerint | `Q5` |
| `improvements/meta-improve-prompts.md` | a körök összefoglalója | a `list32` | — |
| `improvements/framework-development.md` | — | nem érintett, mérve (nincs plugin-lista benne) | — |
