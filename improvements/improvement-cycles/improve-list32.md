# `list32` — A `testmo` gyári plugin: a validálás eredményei és a teszt-forgatókönyvek a Testmo-ban

> **Állapot:** `Master merge kész` (2026-11-29) — beolvasztva a `main`-be, új GitHub-release nélkül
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
  olvassa, `prompts/plugins/sonar-remote/run.py:70–71` — `PR_VARS`; a docstringben `:27`), helyben a `git`.
- A plugin a keretből csak az `alespec_plugin`-t importálhatja (`alespec_plugin.py:4–6`); a titok a `secret()`-en
  át jön (környezet → `.alespec-secrets/` → `.alespec-env/`); a maszkolás két helyen történik: a `result()` az
  üzenetben, a tételekben és az utasításban, a `finish()` a `reports`-ban felsorolt fájlokban
  (`alespec_plugin.py:213–238`) — egy más naplóba írt token nem maszkolódik.

### 2.2 A kör eredményei

- A TR3 riport-tábla (`prompts/lang/hu/00-project-setup.md:295–300`) oszlopai: kategória, futtatási kategóriák,
  eszköz, riport-parancs, artefaktum — **formátum oszlopa nincs**, és főleg HTML-artefaktumokat sorol. A `junit`
  formátum a futtatási táblák `Formátum` oszlopában áll (a projekt-szintű tábla `00-project-setup.md:327`, a
  ciklusban a `plan.md` gépi táblája).
- A kör `results.json`-ja kategóriánként rögzíti a lefutott sort (`run-tests.py:2586–2591`): `kategoria`, `tipus`,
  `fazis`, `forras`, `parancs`, `kornyezet`, `passed` / `failed` / `skipped`, `failed_items`, `eredmeny` (a kör
  mappájába másolt eredményfájl útja, **jellemzően a repó gyökeréhez relatív** —
  `specs/<ciklus>/test-report/validate/round-NN/<fájl>` —, `:2653`, a `round_dir` alakja `:581`; abszolút csak
  abszolút `--plan` mellett vagy sikertelen másoláskor), `status`; mellette a `commit` és a `dirty`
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
  pontok helyét a lépések között (`docs/hu/plugins.md:37–55`). Renderelője nincs (nyers, széles kódblokk), a
  `[…]` jelölés (a fázis saját lépése) nincs megmagyarázva, és a „központi CI” sora fázisnak látszik. A T0 méri:
  van-e ```` ```anchors ```` blokk mindkét nyelven, és benne mind a 32 pont neve (`tests/lib/t0plugins.py:336–345`).

### 2.6 A gyári pluginok száma és helyei

- 11 gyári plugin; a szám és a lista: `README.md:318`, `README-HU.md:318`, `docs/{hu,en}/README.md:29`,
  `docs/{hu,en}/installation.md:122`, `docs/{hu,en}/plugins.md:417–433` (a gyári pluginok táblája),
  `ale-spec-directory-structure.md:228–238`. Az `install-plugin` a `prompts/plugins/` mappából listáz.
- Az első beállítás (`/as-project-setup`, új projekt) a `validate_scan` mellé ajánl pluginokat — a szöveg a
  `prompts/lang/{hu,en}/00-project-setup.md:384` bekezdése, amelyet a `prompts/skills-{hu,en}/00-project-setup.md`
  „Pluginok” szakasza (`:169`) az első futásnál beemel. A `plugins` ág műveleteiben (`:183–195`) nincs ajánlás.
  A bekezdés a `validate_scan` melletti ellenőrzésekről szól; eredmény-feltöltőt nem ajánl.
- A gyári pluginok száma még a régi „nyolc” négy helyen: `README.md:168`, `README-HU.md:168` (a telepítés
  bekezdése), `docs/{hu,en}/plugins.md:5` (a bevezető).

## 3. Döntések

| # | Döntés | Alap |
|---|---|---|
| `L32-D1` | A plugin neve `testmo`, típusa `command`; angol leírása: *„Test results of the validation as a Testmo automation run, and the test plan's scenarios as Testmo test cases linked to those results.”* | a Felhasználó parancsa (`/asdev-create-plugin testmo`), a skill 2. lépése |
| `L32-D2` | **Hibakezelés két szinten.** Beállítási hiba (hiányzó `instance`, `project_id`, a token neve vagy értéke, ismeretlen `mode`) → `FAIL_FATAL`, az `instructions` a teendővel. Futás közbeni hiba (`401`, `403`, elérhetetlen példány, `5xx`, időtúllépés) → alapból `PASS` figyelmeztetéssel (az üzenetben és a riportban); `fail_on_upload_error: true` → `FAIL_FATAL`. Mindkét módra (`results`, `cases`) ugyanígy. **A `cases` mód a megállás-ágon** (`point.stopped: true`, a 03b `before_plan_test` vagy `plan_test_review` megállása után — a terv nincs jóváhagyva) **`SKIPPED`** („a terv nincs lezárva, nincs szinkron”): a Testmo-ba csak jóváhagyott terv kerül (`Q7`). Az `after_plan_test`-en a `FAIL_*` a 03b zárását állítaná meg (2.1). `FAIL_FIXABLE` nincs: egyik ponton sincs javító hurok, ami a tételt feldolgozná. | 2026-11-28 beszélgetés, 1. kérdés (2.1) |
| `L32-D3` | **`results`: csak `after_validate`, az utolsó kör, minden kimeneten, a CI-ben is.** A futás neve `cycle-NN · round-NN`, a PR körében `· pr`, a megállás-ágon `· STOPPED`. `skip_in_ci` / `only_in_ci` megmarad. A `validate_scan` nem: ott a `FAIL` a javító hurkot hajtaná, és a riportok még nincsenek kész. | 2026-11-28, 2. kérdés |
| `L32-D4` | **A feltöltendő fájlok forrása a kör `results.json`-ja** — a lefutott kategóriák `junit` formátumú eredményfájljai; a kategória a Testmo-forrás (`source`, `source_prefix`-szel), a `commit` és a `dirty` a futás mezői közé. A relatív `eredmeny` a `project_root`-hoz oldódik, az abszolút változatlan marad (2.2). Nem a TR3 tábla (nincs formátum oszlopa). | 2026-11-29, 1/4 (2.2) |
| `L32-D5` | **Hiányzó junit fájl → figyelmeztetés**, a többi feltöltődik; ha egyetlen junit fájl sincs → `SKIPPED`. A riport meglétét a `report-gate-check.py` már számon kéri. | 2026-11-29, 2/4 |
| `L32-D6` | **Címkék, a mérföldkő opcionális.** A futás címkéi: `alespec`, `cycle-NN`, az ág (normalizálva). `milestone: ""` (alap) — nincs mérföldkő; egy név → a futás ahhoz a meglévő mérföldkőhöz kerül (nem jön létre; hiányzó mérföldkő → figyelmeztetés). A futás mezői (`fields`): ciklus, kör, commit, ág, `dirty`, kimenet; linkek (`links`): a PR és a CI-futás, ha van. | 2026-11-29, 3/4 (2.4: a CLI is csak meglévőt keres) |
| `L32-D7` | **Egy körben a két mód.** A `cases` mód a `results` mellett ebben a körben készül, egy második példányként (`mode: cases`, `after_plan_test`): ugyanaz a beállítás, token és HTTP-kliens, és az összekötés csak együtt próbálható ki. | 2026-11-29 (a Felhasználó rám bízta) |
| `L32-D8` | **A tesztesetek helye és azonosítása.** A ciklusnak egy mappa (`folder`) a Testmo-projektben, a ciklus mappájának nevével (`cycle-03-checkout`); az eset neve `TS-NN — <név>`, címkéi `alespec`, `cycle-NN`, `TS-NN`; sablon `Case (steps)` (a `template` beállítás neve szerint, a `GET projects/{id}/templates` adja az azonosítót); a lépés-tábla soronként egy lépés (lépés + hívás → lépés, elvárt eredmény → elvárt), a „mit tesztelünk” és az „előfeltétel” a leírásba. Az idempotencia kulcsa a mappa + a `TS-NN` címke: a meglévő eset frissül (`PATCH`), új eset csak hiányzó `TS-NN`-hez. Kötegenként legfeljebb 100 eset — a `P2` mérése pontosítja. | a Felhasználó indító promptja (2026-11-28), a TS-blokk alakja (2.3); a `TS-NN` ciklusonként újraindul, ezért kell a ciklus a kulcsba |
| `L32-D9` | **Gyári plugin, a teljes gyári helyekkel:** `install-plugin` listája, a `docs/{hu,en}/plugins.md` gyári-plugin táblája és alfejezete, a nyitólapok és a telepítési oldal száma (11 → 12), az `ale-spec-directory-structure.md`. | 2026-11-29, a Felhasználó (2.6) |
| `L32-D10` | **A pont-ábra táblázat lesz.** A ```` ```anchors ```` blokk helyén mindkét nyelven egy táblázat (fázis, parancs, a pontok és a lépések sorrendje), jelmagyarázattal (félkövér = pont, dőlt = a fázis saját lépése), egy `<a id="anchor-map">` horgony alatt; a központi CI PR-köre egy megjegyzés a tábla alatt. A T0 ugyanazt méri: a horgony utáni táblában mind a 32 pont neve. | 2026-11-29, a Felhasználó: „ok” (2.5) |
| `L32-D11` | **Két feltöltési út, beállítással: `uploader: rest` (alap) \| `cli`.** `rest`: a plugin maga alakítja a JUnit-et a Testmo teszt-tételévé (`xml.etree`; `key` = a `<classname>.<name>` sha256-ja, `status` `passed` / `failure` / `error` / `skipped`, `elapsed`, `folder` = `classname`, `file`, `line`; a hiba szövege mezőként), és `urllib`-bal hív: run létrehozása → kategóriánként egy thread → hozzáfűzés kötegenként legfeljebb 250 teszttel → a run lezárása. `cli`: a hivatalos CLI egy konténerben, rögzített verzióval (`cli_version`, alap `1.5.0`; `runtime: auto` = podman, aztán docker, vagy `local` = a gépen lévő `npx`), `automation:run:create` → kategóriánként `automation:run:submit-thread --results <fájl>` → `automation:run:complete`; a mezők és linkek a plugin által írt `--resources` JSON-ban; a token csak `-e TESTMO_TOKEN`-nel megy be, a kör mappája csak olvasható kötettel; a CLI kimenete az `out_dir` naplójába, maszkolva. A `cases` mód és az összekötés mindkét úton REST. A két út ugyanazt a futás-alakot adja (név, forrás, címkék, mezők, threadek), ezt a T0 méri. | `Q1` (2.4) |
| `L32-D12` | **A keret adja a kört és a kimenetet** (új, opcionális bemeneti mezők, `contract: 1` marad): `cycle.round` (`number`, `dir`) mind a három validate-ponton (`plugin-run.py:144–147` ma csak a `validate_scan`-en); `point.stopped: true` a megállás-ágon (`--stopped`); a `results.json` kategória-tételében `formatum` (a futtatási tábla `Formátum` cellája). A séma (`plugin-input.schema.json`) és a `docs/{hu,en}/plugins.md` bemenet-leírása ezzel bővül. | `Q2` (2.1, 2.2) |
| `L32-D13` | **A keret adja a terv adatait:** ha a ciklus mappájában van `plan.md`, a `plugin-run.py` a bemenetbe teszi a `cycle.scenarios`-t (egy új `doc_parsers` függvény adja, amely a `parse_ts_blocks` blokkjaiból — ma `{id, num, scope, cim, lines}`, mérve (`doc_parsers.py:260`) — a meglévő `_first_table` / `ts_step_rows`-ra (`:290`, `:314`) építve bontja ki: azonosító, hatókör, név, a DoD-ok (a `cim`-ből), a „mit tesztelünk”, az előfeltétel és a takarítás sora (`fld()` szerint, nyelvfüggetlen kulcsokkal), a lépések (lépés / hívás / elvárt)) és a `cycle.test_cases`-t (a `doc_parsers.plan_test_case_map` eredménye: teszt-függvény → `TC-` / `TS-` azonosítók). A `parse_ts_blocks` és a kapuk változatlanok. | `Q3` (2.3) |
| `L32-D14` | **A megszűnt `TS-NN`:** az eset marad, `alespec-retired` címkét kap, és a riport felsorolja; ha a `TS-NN` később visszajön, a címke lekerül. Törlés nincs. A szinkron a 03b zárásakor fut; egy későbbi tervjavítás (05 javító hurka, drift) után a példány egy további pontra is köthető (például `after_analyze`) — ezt a dokumentáció mondja, alap-bekötés nincs. | `Q4` |
| `L32-D15` | **Az `/as-project-setup` első beállítása egy kérdéssel ajánlja:** „Használ a csapat Testmo-t? Ha igen: `testmo` két példánnyal — `results` az `after_validate`-re, `cases` az `after_plan_test`-re.” Nem esetén nincs több szó róla. A kérdés **saját horgony alatt** áll (`prompts/lang/{hu,en}/00-project-setup.md`, a `:384` `validate_scan`-ajánlás mellett, mert más pontokra köt), és a `prompts/skills-{hu,en}/00-project-setup.md` első futásának bekezdése (`:169`) emeli be. A `plugins` ág nem ajánlja: meglévő projektben a Testmóról a dokumentáció szól (`Q10`). | `Q5`, `Q10` |
| `L32-D16` | **Az élő próba a végigfutás külön ága** (`tests/lib/e2e.py`), amely csak külön kapcsolóval és a `TESTMO_TOKEN` jelenlétében indul — a normál `auto` / `e2e` futás nem éri el a Testmót. A fő lánc `07`-ig; **a JUnit-eredményhez az élő ág saját válaszlapokat kap** (`00`, `03b`, mindkét nyelven: a teszt-riportolás egy függőség nélküli JUnit-író futtatóval — `tests/junit_runner.py` a `unittest` köré, amelyet az élő ág környezet-építése ír a próba-projektbe, nem a `tests/fixture/`-be —, a futtatási tábla `Formátum` cellája `junit`); a normál végigfutás válaszlapjai és a `tests/fixture/` nem változnak (`Q9`). **Az élő ág saját munkaterületen fut, saját lépés-listával a `00`-tól a `07`-ig** — a mai `build_env` (`e2e.py:523–540`) csak a `main` munkaterületet építi, és egy ág csak sikeres lépés után ágazik le (`:1046–1049`), a saját `00`-nak nincs leágazási pontja. A `00` után egy előkészítés: `install-plugin.sh testmo`, két példány (`05-testmo-cases` az `after_plan_test`-en, `06-testmo-results` az `after_validate`-en, `instance: https://dt-demo.testmo.net`, `project_id: 1`, `token_env: TESTMO_TOKEN`, `extra_tags: ["e2e-<UTC>"]`, `folder_root: "e2e-<UTC>"`), a két `config.json` a próba-projekt `main`-jén commitolva és pusholva (mint a 7. ág előkészítése — különben a következő fázis tiszta-munkafa ellenőrzése megáll), a token a próba-projekt `.alespec-secrets/` fájljába (a futtató környezetéből, kimenet nélkül). A `07` (a beültetett hibával) után egy `plugin-run.py --point after_validate --round-dir <round-01> --stopped` hívás a bukott első körre. Az ellenőrzés a Testmo API-n: a zöld futás és a `· STOPPED` futás megvan a várt névvel, címkékkel és forrással; az esetek száma a terv `TS-NN` blokkjainak száma; az eredmények esetekhez kötve. A futás minden Testmo-objektuma egy futás-azonosító címkét kap (`e2e-<UTC>`, az `extra_tags`-ből), az esetek egy `e2e-<UTC>` szülő mappába kerülnek (`folder_root`), így az ismételt futás nem a korábbi eseteket frissíti, és a Felhasználó szűrhet. | `Q6`, `Q9` |
| `L32-D17` | **Az összekötést a `results` mód végzi, a feltöltés után** — a teszteseteket a 03b zárásakor tölti fel a `cases` mód, akkor még nincs automatizált eredmény, amihez kötni lehetne. A `results` a `cycle.test_cases` párjai szerint keresi a ciklus mappájában a `TS-NN` címkés esetet, és beállítja az összekötést. **Párosítás:** a JUnit-tétel `name`-je a `[` / `(` előtti részig egyezik a függvény nevével, vagy a `<classname>.<name>` erre a névre végződik; több találatnál mindegyik összekötődik, a találat nélküli pár figyelmeztetés. Ha a projektben az összekötés ki van kapcsolva (2.4: `422` „Automation linking is disabled”) vagy nincs `TS-NN` eset → figyelmeztetés, a feltöltés `PASS`. Az összekötés pontos API-alakját a `P2` első lépése méri a labor-példányon (a Felhasználó előbb bekapcsolja a `dt-demo` projektben). **Tartalék, ha nincs összekötő REST-végpont:** a `results` a párosított `TS-NN`-t a teszt-tétel egy mezőjébe (`fields`, `TS-NN`) írja, az összekötés kimarad, és az `E5` / `E10` erre szűkül — a végrehajtás nem áll meg (`Q8`). | a 2.4 mérés; a sorrend a két pontból következik; `Q8` |
| `L32-D18` | **A `plugin_settings`** (`defaults.plugin_settings`): `mode` (`""` — kötelező: `results` \| `cases`), `instance` (`""`, a példány címe), `project_id` (`""`), `token_env` (`""`; az interjú `TESTMO_<NN>_TOKEN`-t javasol; a második példánynál a `setup_plugin.md` kimondja, hogy az első példány token-nevét javasolja — a közös `<PÉLDÁNY>_<NN>_<NÉV>` szabálytól, `prompts/skills-hu/00-project-setup.md:187`, eltérve —; a CI-ben a CI-titok ugyanezen a néven, tartalékként a `TESTMO_TOKEN`), `uploader` (`rest`), `cli_version` (`1.5.0`), `runtime` (`auto`), `image` (`docker.io/library/node:22-alpine`), `source_prefix` (`""`), `run_name` (`{cycle} · {round}{suffix}`), `milestone` (`""`), `extra_tags` (`[]`, a futáshoz és az esetekhez adott további címkék), `folder_root` (`""`, egy szülő mappa neve a ciklus mappája fölött), `template` (`Case (steps)`), `only_in_ci` / `skip_in_ci` (`false`), `fail_on_upload_error` (`false`), `http_timeout` (`30`). Alap-bekötés nincs (két mód, két pont — mint a `jira`); az interjú köti be (`results` → `after_validate` 50, `cases` → `after_plan_test` 50). `timeout`: 600. **A `check`:** a beállítások, a token nevének betöltöttsége, és egy csak olvasó hívás (`GET projects/{id}`; `cases`-nél a sablon a `GET projects/{id}/templates`-ből; `cli`-nél a konténer-futtató megléte) — a token értéke soha nincs a kimenetben. **Stabil `id`** nem kell: `FAIL_FIXABLE` nincs (`L32-D2`). | a skill 3. lépésének 3–8. kérdése, a mért mintákkal (`sonar-remote`, `jira`, `semgrep`) |

## 4. Kérdések

| # | Kérdés | Állapot | Válasz és hová került |
|---|---|---|---|
| `Q1` | **Hogyan beszéljen a plugin a Testmo-val:** közvetlen REST-hívás Pythonból (a JUnit → JSON átalakítás a pluginban, `xml.etree`), vagy a hivatalos CLI egy node-konténerben (`npx @testmo/testmo-cli@<verzió>`)? A `cases` módhoz a CLI nem ad parancsot, ott mindenképp REST kell (2.4). | lezárva (2026-11-29) | **mindkettő, beállítással** (az ajánlás a REST volt) → `L32-D11` |
| `Q2` | **A bemenet kiegészítése:** a keret adja-e az `after_validate` (és a többi validate-pont) bemenetében a kört (`cycle.round`) és a megállás-ágat (`point.stopped: true`), és a `results.json` kategória-tételében a formátumot (`formatum`)? Ma egyik sincs (2.1, 2.2). | lezárva (2026-11-29) | mindhármat a keret adja → `L32-D12` |
| `Q3` | **A terv adatai a pluginnak:** a keret adja-e a bemenetben a `TS-NN` blokkokat (`cycle.scenarios`, a `parse_ts_blocks` eredménye) és a teszt-függvény → `TS-NN` párokat (`cycle.test_cases`, a `plan_test_case_map` eredménye), vagy a plugin maga parse-olja a `plan.md`-t? (2.3) | lezárva (2026-11-29) | a keret adja a bemenetben → `L32-D13` |
| `Q4` | **A megszűnt `TS-NN` esete:** ha egy korábban feltöltött `TS-NN` a terv új változatában már nincs (a tervet javították), mi legyen a Testmo-esettel — marad, címkét kap (`alespec-retired`), vagy törlődik? | lezárva (2026-11-29) | címkét kap → `L32-D14` |
| `Q5` | **Az `/as-project-setup plugins` ajánlja-e a Testmót** (`00-project-setup.md:384`): „ha a csapat Testmo-t használ: `testmo` `results` az `after_validate`-re, `cases` az `after_plan_test`-re”? | lezárva (2026-11-29) | egy kérdés az interjúban → `L32-D15` |
| `Q6` | **Az élő próba módja:** a Felhasználó valódi validálási kört kért, amelynek eredményeit utólag Testmo-ban ellenőrzi; a `cases` mód miatt a teljes út kell (a 03b-től). Kézzel vezetett futás egy scratch-projektben, vagy a végigfutás egy, csak tokennel induló ága? | lezárva (2026-11-29) | a végigfutás külön ága → `L32-D16` |
| `Q7` | **A `cases` mód a 03b megállás-ágán** (validálás, 8. lelet): az `after_plan_test` a `--stopped` ágon is fut, jóvá nem hagyott tervvel — `SKIPPED`, vagy feltöltés `alespec-draft` címkével? | lezárva (2026-11-29) | **`SKIPPED`** (az ajánlás) → `L32-D2`, `E6` |
| `Q8` | **Az összekötés API-alakja ma ismeretlen** (validálás, 9. lelet): mérés még a validálás előtt, vagy előre leírt tartalék (a `TS-NN` a teszt-tétel mezőjébe, összekötés nélkül), ha nincs összekötő végpont? | lezárva (2026-11-29) | **előre leírt tartalék** (az ajánlás); a `P2` továbbra is mér → `L32-D17`, `E5`, `E10`, 8.4 |
| `Q9` | **Az élő próba fixture-je nem ír JUnit-et** (validálás, 12. lelet): csak az élő ág kap saját válaszlapokat és JUnit-író futtatót, vagy a teljes fixture JUnit-et ír? | lezárva (2026-11-29) | **csak az élő ág** (az ajánlás) → `L32-D16`, `P6`, `E12` |
| `Q10` | **Hol kérdezzen rá az `/as-project-setup` a Testmóra** (validálás, 2. kör 1. lelet): az ajánló bekezdést csak az első beállítás emeli be, a `plugins` ágban nincs ajánlás — csak az első beállításba kerüljön (saját horgonnyal), vagy a `plugins` ág „Új példány” lépése is ajánlja? | lezárva (2026-11-29) | **csak az első beállítás**, saját horgony alatt (az ajánlás a `plugins` ág is volt) → `L32-D15`, `E9`, 9. |

## 5. Végrehajtási csomagok

| # | Csomag | Döntés |
|---|---|---|
| `P1` | **A keret kiegészítései.** `plugin-run.py`: `cycle.round` mind a három validate-ponton, `point.stopped` a `--stopped` hívásban, `cycle.scenarios` és `cycle.test_cases`, ha van `plan.md`; `doc_parsers.py`: egy új függvény a `TS-NN` blokk mezőire és lépéseire (a meglévő `parse_ts_blocks` és a kapuk változatlanok); `plugin-input.schema.json`: az új mezők, opcionálisan; `run-tests.py`: `formatum` a kategória-tételben. T0: a bemenet új mezői (validate-pontok, `--stopped`, `plan.md`-vel és nélküle, mindkét nyelvű terven), a `results.json` `formatum`-a. Ugyanebben a commitban a 9. szakasz `P1` sorai (a bemenet leírása, `cycle-artifacts`, `directory-structure`). | `L32-D12`, `L32-D13` |
| `P2` | **A plugin.** Első lépés: mérés a labor-példányon, a Felhasználó jele után (a `dt-demo` projektben az összekötés bekapcsolva): egy próba-eset a `Case (steps)` sablonnal (`custom_steps` alakja), `GET` / `POST projects/{id}/folders`, az eset `tags` mezője (írás és levétel), a `PATCH` alakja, a `GET projects/{id}/cases` szűrői és lapozása, a kötegkorlát, egy próba-futás, és az összekötés API-alakja (ha nincs ilyen végpont: a `L32-D17` tartaléka) — az eredmény a Naplóba, a döntések pontosítása a listába. Utána `prompts/plugins/testmo/plugin.json`, `run.py`, `setup_plugin.md` — angolul, `lang/` nélkül, a `templates/` mintájából: a `results` mód mindkét úton (`rest`, `cli`), az összekötés, a `cases` mód, a `check`; a futtató-választás a `semgrep` mintájára; ugyanebben a commitban a 9. szakasz `P2` sorai (a `testmo` alfejezet és a gyári-plugin tábla); minden HTTP-hívás `Authorization: Bearer` fejléccel, a token soha nem kerül parancssorba, naplóba, riportba. | `L32-D1`–`L32-D8`, `L32-D11`, `L32-D14`, `L32-D17`, `L32-D18` |
| `P3` | **A T0-esetek:** `tests/lib/t0plugins_testmo.py` (a minta `templates/t0_cases.py`), a `tests/lib/t0scripts.py` `CASES`-ébe kötve; csonk Testmo-szerver (helyi HTTP, a hívások naplójával) és hamis konténer-futtató / hamis CLI; `plugin_loader.py validate` és `selftest`. | `L32-D2`–`L32-D8`, `L32-D11`, `L32-D14`, `L32-D17` |
| `P4` | **A pont-ábra táblázattá** mindkét nyelven, a T0 (`tests/lib/t0plugins.py:336–345`) a horgony utáni táblát méri (a 9. szakasz `P4` sora). | `L32-D10` |
| `P5` | **Az ajánlás és a dokumentáció:** az `/as-project-setup` interjújának kérdése mindkét nyelven; a 9. szakasz `P5` sorai; a gyári helyek (11 → 12, és a régi „nyolc” négy helye). | `L32-D9`, `L32-D15` |
| `P6` | **Az élő próba ága** a `tests/lib/e2e.py`-ban, a kapcsolója a `tests/run-framework-test.py`-ban (`--testmo-live`; a token nélkül megnevezett hibával áll meg); az élő ág saját munkaterülete és lépés-listája (`00`–`07`), saját válaszlapjai (`00`, `03b`, mindkét nyelven) és a környezet-építés által a próba-projektbe írt JUnit-író futtató (`Q9`); a 9. szakasz `P6` sorai ugyanebben a commitban; a futtatás a Felhasználó jele után; a Testmo-futások és az esetek URL-jei, a futás-azonosító címke, az idő és a költség a Naplóba. | `L32-D16` |
| `P7` | **Zárás:** a meta-prompt (a körök összefoglalója, a plugin-lista, a scriptek leírása), az `ale-spec-directory-structure.md` végső ellenőrzése (a sorait a `P1`, `P5`, `P6` frissíti), a keret tesztje (`--auto`), a Napló. | — |

## 6. Elfogadási próbák

| # | Próba |
|---|---|
| `E1` | `plugin_loader.py validate` és `selftest` zöld a `testmo` kódra (a gép hiánya — nincs konténer-futtató `cli`-nél — figyelmeztetés, nem bukás); `install-plugin.sh --list` és `install-plugin.ps1 -List` mutatja. |
| `E2` | T0, a bemenet: `after_validate`-en `cycle.round` a kör számával és útjával; `--stopped` alatt `point.stopped: true`; `plan.md`-vel `cycle.scenarios` (a lépésekkel) és `cycle.test_cases`, nélküle egyik sincs; a `results.json` tételében `formatum`. A meglévő T0-esetek változatlanul zöldek. |
| `E3` | T0, `results`, `rest` úton, csonk szerverrel: két `junit` kategória → egy run, két thread, a várt névvel (`cycle-01 · round-02`), címkékkel, forrással, mezőkkel, `PASS` a futás URL-jével; `--stopped` → a név `· STOPPED`; nem `junit` kategória kimarad; hiányzó junit fájl → `PASS` figyelmeztetéssel; egy junit sincs → `SKIPPED`; `only_in_ci` helyben → `SKIPPED`; `401` / elérhetetlen szerver → `PASS` figyelmeztetéssel, `fail_on_upload_error: true`-val `FAIL_FATAL`; hiányzó `instance` / `project_id` / token → `FAIL_FATAL` az `instructions`-szel; 600 teszt → három köteg; `milestone` meglévő névvel → `milestone_id` a kérésben, hiányzóval → figyelmeztetés; `AS_PR_ID` mellett `links` és `· pr` a névben; `extra_tags` a futás címkéi közt; az `eredmeny` relatív és abszolút alakja is olvasva. |
| `E4` | T0, `results`, `cli` úton, hamis futtatóval és hamis CLI-vel: ugyanaz a futás-alak (a hamis CLI a kapott kapcsolókat és a `--resources` JSON-t naplózza); a token csak `-e TESTMO_TOKEN`-nel, a kötet csak olvasható; nincs futtató → `FAIL_FATAL` az `instructions`-szel. |
| `E5` | T0, összekötés: a `cycle.test_cases` párjai szerint a `TS-NN` esetek összekötve — egy paraméterezett (`test_x[a]`) és egy osztályon belüli teszttel is; találat nélküli pár → figyelmeztetés; nincs `TS-NN` eset → figyelmeztetés; „Automation linking is disabled” → `PASS` figyelmeztetéssel. Ha a `P2` mérése szerint nincs összekötő végpont: a tartalék (a `TS-NN` a teszt-tétel mezőjében) mérve (`L32-D17`). |
| `E6` | T0, `cases`: új `TS-NN` → létrehozás a ciklus mappájában, a lépésekkel; ismételt futás → frissítés, nincs duplikátum; egy megszűnt `TS-NN` → `alespec-retired` címke; visszajövő → a címke lekerül; 150 eset → két köteg (vagy a `P2` mérte korlát szerint); `point.stopped: true` → `SKIPPED`, nincs Testmo-hívás; `401` → `PASS` figyelmeztetéssel, `fail_on_upload_error: true` → `FAIL_FATAL`; ismeretlen `template` → `FAIL_FATAL` az `instructions`-szel; `folder_root` mellett a ciklus mappája a szülő alatt. |
| `E7` | T0, `check`: a beállítások és egy olvasó hívás; a token értéke egyik esetben sincs a kimenetben, a naplóban, a `result.json`-ban és a riportban (a csonk szerver a tokent bele is küldi egy hibaüzenetbe — maszkolva kell megjelennie). |
| `E8` | A pont-ábra táblázat mindkét nyelven, jelmagyarázattal; a T0 zöld rajta, és egy hiányzó pontnévre piros. |
| `E9` | Az `/as-project-setup` első beállítása mindkét nyelven tartalmazza a Testmo-kérdést (saját horgony, az első futás bekezdése beemeli); `lang-parity-check.py` (alap és `--strict`) és `product-text-check.py` zöld. |
| `E10` | Az élő próba (`--testmo-live`) zöld: a `dt-demo` (id 1) projektben a zöld ciklus futása, az esetei és az összekötések, és a `· STOPPED` futás a bukott körről; a URL-ek a Naplóban; **a Felhasználó Testmo-ban ellenőrizte** (8.2 c). Ha a `P2` szerint nincs összekötő végpont, az összekötés helyett a `TS-NN` mező (`L32-D17`). |
| `E11` | A keret tesztje zöld (`tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list32.md`). |
| `E12` | T0, a futtató: `--testmo-live` a `TESTMO_TOKEN` nélkül a megnevezett hibával áll meg, a Testmót nem hívja; az élő ág válaszlapjai mindkét nyelven megvannak, és a normál végigfutás válaszlapjai és a `tests/fixture/` változatlanok. |

### 6.1 Tesztelés

**`type: auto`** — a kör a tokenmentes rétegekkel zár (T0 + T1 + T1′): a plugin, a bemenet új mezői és a pont-ábra
mind T0-ban mérhetők csonk szerverrel, a telepítők (`install-plugin`) ágait a T1/T1′ fedi. Felmentett `skip` nincs.

**Az élő próba nem `type: e2e`:** a Felhasználó kérte (2026-11-29), de a Testmo-tokent és a labor-példányt
igényli, ezért a saját kapcsolójával (`--testmo-live`, `L32-D16`) egyszer fut a végrehajtás végén, és az eredménye a
Naplóba kerül (`E10`); a `can-merge` a `type: auto` szerinti zöld futást kéri. Becsült költsége a végigfutás fő
láncának `07`-ig tartó része (Haiku, a teljes végigfutás mért ára 1,59 USD), plusz a Testmo-hívások.

`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list32.md`
(2026-11-29):

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list32.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 928; becsült idő: 10.7 perc
```

```framework-test
type: auto
skip_exemptions: []
```

## 7. Napló

- 2026-11-29 — felvétel a `main` `b02fac0`-ról; a felvétel előtti döntések (`L32-D2`–`L32-D7`, `L32-D10`) a
  2026-11-28/29-i beszélgetésből; mérés a labor-példányon (2.4), csak olvasó és semmit nem létrehozó hívásokkal.
- 2026-11-29 — specifikáció: `Q1`–`Q6` lezárva (`L32-D11`–`L32-D16`), `L32-D17`, `L32-D18` a mérésekből; a
  csomagok, a próbák, a 6.1 (a `--auto --dry-run` kimenetével), a végrehajtási utasítás. **Előfeltétel a
  végrehajtáshoz:** a Felhasználó bekapcsolja a `dt-demo` projektben az „Automation linking”-et.
- 2026-11-29 — validálás (`improvement-validator`, `improve-list32-validation.md`): 18 lelet — 15 javítva
  (sorszámok, a relatív `eredmeny`, az `L32-D13` és a `P1` egyeztetése, a mérési lista bővítése, az élő ág
  előkészítése: `extra_tags`, `folder_root`, a configok commitja; a doksi-helyek és a `Csomag` oszlop, hiányzó
  próbák és az `E12`, a 8.2 c megállás, az `E1`–`E12` sorai a feladatlistában), 3 kérdésből döntés: `Q7`
  (`cases` a megállás-ágon `SKIPPED`), `Q8` (az összekötés tartaléka), `Q9` (JUnit csak az élő ágon).
- 2026-11-29 — validálás, 2. kör: 8 lelet — 7 javítva (`L32-D13` sorszámai, az élő ág saját munkaterülete és
  lépés-listája, a JUnit-író futtató a környezet-építésből, a söprés halott kifejezése, `directory-structure :155`,
  a `P7` végső ellenőrzése, az `E10`–`E12` sorrendje), 1 kérdésből döntés: `Q10` (a Testmo-kérdés csak az első
  beállításban, saját horgonnyal).
- 2026-11-29 — végrehajtás, `P1`: a `plugin-run.py` a `cycle.round`-ot mind a három validate-ponton adja, a
  `--stopped` alatt `point.stopped: true`-t, `plan.md`-vel a `cycle.scenarios`-t (új `doc_parsers.ts_scenarios`, a
  `parse_ts_blocks` blokkjaira építve; a kapuk és a `parse_ts_blocks` változatlan) és a `cycle.test_cases`-t; a
  `run-tests.py` kategória-tétele `formatum`-ot kap; a séma és a 9. szakasz `P1` sorai átvezetve. Próbák: új T0-eset
  `T0/scripts/plugin-run/input-fields` (a három validate-pont, `--stopped`, `plan.md`-vel és nélküle, angol terv a
  `ts_scenarios`-on), a `run-tests/code-fingerprint` a `formatum`-ot is méri; a plugin-run esetek mind zöldek;
  a teljes T0 (`20261129T061024Z-dev`): 416 zöld, a 144 telepítési eset csak a referencia-jegyzéken piros — a
  `doc_parsers.py`, a `plugin-input.schema.json`, a `plugin-run.py`, a `run-tests.py`, a `cycle-artifacts.md` és a
  `plugins.md` szándékolt változása —, ezért `--accept` (`20261129T061800Z-dev`, 144 zöld).
- 2026-11-29 — megállás a `P2` mérése előtt (8.2 a): a `dt-demo` projektben az „Automation linking” bekapcsolása
  a Felhasználóé, és a mérés ír a projektbe; a jele után a `/asdev-impl-improvement-from-spec improve-list32` folytatja.
- 2026-11-29 — a Felhasználó jele (az „Automation linking” bekapcsolva); a `P2` mérése a `dt-demo` (id 1) projektben
  (a token a `secrets/testmo-api-key`-ből, egy Python-segéddel, kimenet nélkül). **Mért:** mappa `POST projects/1/folders`
  `{folders:[{name, parent_id}]}`; eset `POST projects/1/cases` `{cases:[{name, folder_id, template_id: 2, tags,
  custom_description, custom_steps:[{text1, text3}]}]}` (`text1` a lépés, `text3` az elvárt) — **a címkéket a Testmo
  kisbetűsíti** (`TS-01` → `ts-01`), a plugin kisbetűvel ír és hasonlít; `GET projects/1/cases` szűrői `folder_id`,
  `tags`, `expands=tags,automation_links` (a címkék ekkor azonosítók, a nevük az `expands`-ben), a lap mérete
  legfeljebb 100 (15/25/50/100); `PATCH projects/1/cases` `{ids:[…], …}` minden azonosítóra ugyanazt írja, a megadott
  `tags` és `automation_links` **teljes csere** (az elhagyott megmarad) — a plugin esetenként patchel, és az
  összekötéseket összefésüli; kötegkorlát a `POST`-nál és a `PATCH`-nél is 100 (a `L32-D8` becslése helyes).
  **Az összekötés van:** `GET automation/runs/{id}/tests` adja az automatizált tesztek `automation_case_id`-ját,
  `PATCH projects/1/cases` `{ids:[<eset>], automation_links:[<automation_case_id>…]}` köti (a futás tesztjén utána
  `repository_case_ids`) — a `L32-D17` tartaléka nem kell. **Eltérés a `L32-D4`-től:** a forrás neve csak `[a-z0-9-]`
  lehet (`422` „The source format is invalid”), és egy futásnak egy forrása van — a forrás a `source_prefix` és a
  `junit` kategóriák rendezett, kötőjellel fűzött, normalizált neve; a kategória a thread `Category` mezőjébe kerül (a
  threadnek neve nem adható). A CLI 1.5.0 forrásából: az `elapsed` mikroszekundum, a hiba szövege `console` (4)
  típusú, kiemelt mező, az `automation:run:create` a futás azonosítóját a kimenetre írja. A mérés próba-objektumai a
  projektben maradtak, ellenőrzésre: az `alespec-probe` mappa (id 3, alatta `cycle-01-probe`, id 4) egy esettel
  (id 1), és két futás (id 4, 5) `alespec-probe` címkével.
- 2026-11-29 — végrehajtás, `P2`: `prompts/plugins/testmo/` (`plugin.json`, `run.py`, `setup_plugin.md`) — a
  `results` mód mindkét úton (`rest`: saját JUnit-átalakítás és kötegenként 250 teszt; `cli`: a hivatalos CLI
  konténerben vagy `npx`-szel, a token csak `-e TESTMO_TOKEN`-nel), az összekötés a mért API-val, a `cases` mód
  (mappa a `folder_root` alatt, létrehozás 100-as kötegekben, frissítés, `alespec-retired` fel és le), a `check`
  (olvasó hívás, `cases`-nél a sablon, `cli`-nél a futtató); a `run_name` a `{cycle_dir}` és a `{branch}`
  helyőrzőt is ismeri, a futás mezői közt az `Anchor` is áll. A 9. szakasz `P2` sorai: a `testmo` alfejezet és a
  gyári-plugin tábla sora mindkét nyelven. Próbák: `plugin_loader.py validate` zöld, a `selftest` a hiányzó `mode`-ot
  figyelmeztetésként jelzi; `install-plugin.sh --list` mutatja (a `pwsh` ezen a gépen nincs, a `.ps1` ágat a T1
  fedi); a nyelvi paritás (alap és `--strict`), a doksi-fa és a termék szövege zöld; a teljes T0
  (`20261129T083253Z-dev`): 416 zöld, a 144 telepítési eset csak a `.alespec-docs/plugins.md` szándékolt változásán
  piros → `--accept` (`20261129T084138Z-dev`, 144 zöld).
- 2026-11-29 — végrehajtás, `P3`: `tests/lib/t0plugins_testmo.py` (a `t0scripts.py` `CASES`-ébe kötve) — csonk
  Testmo-szerver a `P2` mért API-alakjával (kisbetűs címkék, `expands`, lapozás, kötegkorlát 100, a `PATCH` teljes
  cseréje, `automation_links`, a forrás-formátum `422`-je; a kérések naplója a token értéke nélkül), hamis `podman`
  a `cli` úthoz. Hat eset: `testmo/shape` (`E1`), `results-rest` (`E3`: két junit kategória egy futásban, név,
  forrás, címkék, mezők, threadek, a teszt-tétel alakja, `--stopped` + PR + milestone, hiányzó junit és milestone,
  600 teszt = 250/250/100, `SKIPPED` ágak, `401`, `fail_on_upload_error`, elérhetetlen szerver, hiányzó
  beállítások, a relatív és az abszolút `eredmeny`), `results-cli` (`E4`: a futás-alak egyezik a `rest` úttal, `-e
  TESTMO_TOKEN`, `:ro` kötet, futtató nélkül `FAIL_FATAL`), `linking` (`E5`: két paraméterezett és egy osztályon
  belüli teszt, találat nélküli pár, eset nélkül, ismételt futás összefésül, kikapcsolt összekötés), `cases` (`E6`:
  létrehozás a lépésekkel, ismételt futás, `alespec-retired` fel és le, 150 eset = 100 + 50, `--stopped` hívás
  nélkül, `401`, ismeretlen sablon, `folder_root`, lapozás 2-es lapokkal), `check-mask` (`E7`: token nélkül, csak
  olvasó hívás, sablon, futtató, a hibaüzenetbe visszaküldött token maszkolva a kimenetben, a `result.json`-ban és
  a riportban). Kiderült: a pont egy körön belül nem fut újra (a `plugin-run.json` állapota), ezért az esetek
  hívásonként törlik — a termék helyes. Mind a hat zöld; a többi plugin-eset (`plugin-run/`, `sonar`, `gitleaks`,
  `trivy-fs`, `zap`, `factory`, `notify`) változatlanul zöld. Az `install-plugin.ps1 -List` a T1′-ben fut.
- 2026-11-29 — végrehajtás, `P4`: a `docs/{hu,en}/plugins.md` ```` ```anchors ```` blokkja helyén egy táblázat (fázis,
  parancs, a pontok és a lépések sorrendje) a `<a id="anchor-map">` horgony alatt, jelmagyarázattal (félkövér kód =
  pont, dőlt = a fázis saját lépése); a központi CI PR-köre egy mondat a tábla alatt. A T0
  (`plugin-run/catalog-and-tree`) a horgony utáni táblában keresi mind a 32 pontnevet félkövér kódként (új
  `_anchor_map_missing`), és ugyanott egy kivett pontnévvel is lefuttatja a mérést — annak pirosnak kell lennie (`E8`).
  Próbák: a doksi-fa, a nyelvi paritás (alap és `--strict`) és a termék szövege zöld; a teljes T0
  (`20261129T085032Z-dev`): 422 zöld (a 6 új `testmo` esettel), a 144 telepítési eset csak a
  `.alespec-docs/plugins.md` szándékolt változásán piros → `--accept` (`20261129T085811Z-dev`, 144 zöld).
- 2026-11-29 — végrehajtás, `P5`: a `prompts/lang/{hu,en}/00-project-setup.md` új horgonya, `testmo-kerdes` (a
  `biztonsagi-szkenner-kerdes` után), és a `prompts/skills-{hu,en}/00-project-setup.md` első futásának bekezdése
  beemeli (igen → két példány, a nem telepített kódhoz a telepítő parancsa; nem → nincs több szó róla); a `plugins`
  ág nem ajánlja (`Q10`). A 9. szakasz `P5` sorai: a `plugins.md` bevezetője („mind a tizenkettő” / „all twelve”) és
  az első beállítás bekezdése (a Testmo-kérdés, a meglévő projektben az „Új példány” lépés), a `README`-k (`:168`
  „tizenkét” / „twelve”, `:318`), a `docs/{hu,en}/README.md`, az `installation.md` (12, a lista a `testmo`-val), az
  `ale-spec-directory-structure.md` (`:42` és a `testmo/` sor). Próbák: egy próba-telepítés mindkét nyelven — a
  telepített `as-00-project-setup` skill a kérdést beemelve tartalmazza (`E9`); a nyelvi paritás (alap és
  `--strict`), a doksi-fa és a termék szövege zöld; a régi számok söprése (`tizenegy gyári`, `eleven factory`, `nyolc
  gyári`, `mind a nyolc`, `of the eight`, `all eight`) üres; a teljes T0 (`20261129T090125Z-dev`): 422 zöld, a 144
  telepítési eset csak a szándékosan változott fájlokon (`as-00-project-setup`, `.alespec-docs/README.md`,
  `installation.md`, `plugins.md`) piros → `--accept`.
- 2026-11-29 — végrehajtás, `P6` (a kód): `tests/lib/e2e.py` „az élő Testmo-ág” — a fő lánc `00`–`07` lépéseinek
  másolata a `testmo` munkaterületen (`live_steps`, az ellenőrzéseikkel; a `00` ellenőrzése a `junit`-ot, a `03b`-é
  a `05-testmo-cases` `PASS`-át is nézi), a `build_env` paraméterezve (munkaterület, a fixture melletti
  `tests/junit_runner.py`, a `command` és a `testmo` kódja), az előkészítés `testmo_mode` (a két példány
  `e2e-<UTC>` címkével és szülő mappával, commit és push a `main`-en, a token a `.alespec-secrets/`-be, mindkét
  `check`), a `07-validate.testmo` a fő lánc beültetett hibájával és hurok-ellenőrzésével, a `testmo-verify` eset
  (`--stopped` feltöltés a `round-01`-re, majd a Testmo API: a két futás, az esetek száma, az összekötés); a
  `step_env` a `TESTMO_TOKEN`-t kiveszi a lépések környezetéből. `tests/run-framework-test.py --testmo-live` (token
  nélkül `exit 2` a Testmo hívása előtt; a futás típusa `testmo-live`, lezárásra nem érvényes). Válaszlapok:
  `00-project-setup-testmo`, `03b-write-test-plan-testmo` (hu, en). A 9. szakasz `P6` sorai: `framework-development.md`
  6.2, 6.4, 6.6, `ale-spec-directory-structure.md` (`tests/`). Próbák: a JUnit-futtató a fixture-ön (zöld: `rc 0`,
  bukó teszttel `rc 1` és `AssertionError` üzenet; a `run-tests.py` `parse_junit`-ja és a plugin `junit_tests`-e
  olvassa); új T0-eset `T0/testmo-live` (`E12`); a `T0/e2e-retry/*` zöld; a nyelvi paritás, a doksi-fa és a termék
  szövege zöld; a teljes T0 (`20261129T091646Z-dev`): 567 zöld.
- 2026-11-29 — megállás a `P6` élő futása előtt (8.2 b): tokent használ, pénzbe kerül (Haiku, a `00`–`07` lánc) és a
  `dt-demo` projektbe ír; a Felhasználó jele után a `/asdev-impl-improvement-from-spec improve-list32` folytatja.
- 2026-11-29 — a Felhasználó jele („indítsd”); az élő futás, 1. kísérlet (`20261129T092725Z-testmo-live`, 0,24 USD,
  2 perc): a `00-project-setup.testmo` kétszer piros — **a végigfutás `00`-ellenőrzése a `conventions.md` régi, `6`-os
  formátumát várta** (a keret ma `7`-et ír, `doc_parsers.CONVENTIONS_FORMAT`); egy korábbi kör maradéka, a normál
  végigfutást is megállította volna. Javítva: az ellenőrzés a keret saját értékét olvassa (`e2e.CONVENTIONS_FORMAT`).
  Testmo-hívás nem történt. Ugyanitt kiderült: a `secrets/testmo-api-key` nem csak `NÉV=érték` sorokat tart, ezért a
  javasolt `. secrets/testmo-api-key` a többi sort parancsként futtatta (ártalmatlanul, „command not found”) — a
  futtató üzenete és a `framework-development.md` 6.2 a `TESTMO_TOKEN=` sort `sed`-del olvassa ki.
- 2026-11-29 — az élő futás, 2. kísérlet (`20261129T093014Z-testmo-live`, **1,58 USD**, 15,1 perc, ismétlés nélkül):
  a `00`–`07` mind zöld (a `07` három körrel: a beültetett hiba miatt bukott első kör, PASS a harmadikon); a
  `testmo-verify` egy ellenőrzésen piros — **az esetek száma 7, a terv `TS-NN` blokkjaié 8**: a `05-analyze` javító
  hurka a 03b zárása után egy `TS-08`-at adott a tervhez, a `cases` mód pedig a 03b zárásakor futott (a `L32-D14`
  szerinti viselkedés: a későbbi tervjavításhoz egy további pont kell). A mérce hibás volt: javítva a 03b záró
  commitjának tervére (a mostani terv `TS-NN`-száma a részletekben, `ts_blocks_now`); a csak olvasó ellenőrzés a kész
  munkaterületen újra lefutva zöld. **A Testmo-ban** (címke és szülő mappa: `e2e-20261129t093018z`): a zöld futás
  `cycle-01 · round-03` — https://dt-demo.testmo.net/automation/runs/view/6 —, a bukott első kör
  `cycle-01 · round-01 · STOPPED` — https://dt-demo.testmo.net/automation/runs/view/7 — (mindkettő forrás `unit`, 12
  teszt, címkék `alespec`, `cycle-01`, `feature-cycle-01-slugify`, `e2e-20261129t093018z`); 7 eset a
  `e2e-20261129t093018z / cycle-01-slugify` mappában (`TS-01`–`TS-07`, a lépésekkel); a zöld futás 7 eredménye
  tesztesethez kötve (`TS-01`–`TS-07`), a `TS-08` tesztje figyelmeztetéssel („no case in the cycle's Testmo folder”). A
  token értéke egyik naplóban sincs (csak a neve, a `run-tests.py` titok-név listájában); a próba-projekt (a token
  fájljával) törölve. A `T0/testmo-live` és a `T0/e2e-retry/*` a javítások után zöld.
- 2026-11-29 — megállás a `P6` élő futása után (8.2 c): a Felhasználó a Testmo-ban ellenőrzi a fenti futásokat és
  eseteket; a jele után a `/asdev-impl-improvement-from-spec improve-list32` a `P7`-tel folytatja.
- 2026-11-29 — a `P6` lezárva (`E10`): a Felhasználó a Testmo-ban ellenőrizte a két futást és az eseteket. Az első
  kérdése (a futás 12 tesztje mi volt) a futás naplójából: a mintaprojekt 4 régi tesztje (`NormalizeSpaceTest`,
  `WordCountTest`) és a ciklus 8 `SlugifyTest`-je. A második (a forgatókönyvek nem látszanak a teszteknél): az
  összekötés a Testmo-ban az **eset** felől látszik — az eset paneljén az „Automation links” (`unit` · a teszt neve) és
  a „Results” fül Automation része (a két futás `Passed` eredménye), a futás nézete csak a teszteket mutatja. Két csak
  olvasó lekérdezés igazolta (a futás tesztjeinél `repository_case_ids`: 7 teszt egy-egy esettel, a `TS-08` és a 4
  régi teszt eset nélkül), a felületet a Felhasználó böngészőjében néztem meg (`TS-04`). Írás a Testmo-ba nem történt.
- 2026-11-29 — végrehajtás, `P7`: a `meta-improve-prompts.md` „A promptok aktuális állapota” szakaszába a kör
  összefoglalója és tanulsága; a script-táblában a `run-tests.py` (`formatum`), a `plugin-run.py` (`cycle.round` mind a
  három validate-ponton, `point.stopped`, `cycle.scenarios`, `cycle.test_cases`) és a `doc_parsers.py` (`ts_scenarios`)
  sora egy-egy `list32` bejegyzést kapott (a meta-promptban külön plugin-lista nincs, a gyári pluginokat az
  összefoglaló sorolja). Az `ale-spec-directory-structure.md` sorai (`tests/`, `00`, `doc_parsers.py`, `plugin-run.py`,
  `run-tests.py`, `testmo/`) a `P1`, `P5`, `P6` szerint megvannak. A 8.6 söprése: a kör fogalmai a lezárt listákon és a
  validálási jelentésen kívül nem fordulnak elő; két „of the eight” találat más témáé (`self-healing-loops.md`: a nyolc
  `[CHECK]` task, `as-analyzer-exec.md`: a tábla nyolc sora), marad. A nyelvi paritás (default és `--strict`), a
  doksi-fa és a termék szövege zöld; a T0 (`20261129T110852Z-dev`): 567 zöld, a jegyzék változatlan.
- 2026-11-29 — **a keret tesztje zöld** (`E11`): `python3 tests/run-framework-test.py --auto --plan
  improvements/improvement-cycles/improve-list32.md`, tiszta munkafán — `tests/results/20261129T111804Z-auto`, a rétegek
  T0 + T1 + T1′ (token nélkül), 936 eset, 936 zöld, 15,9 perc. Az élő Testmo-végigfutás (`P6`, 1,58 USD) nem része.
- 2026-11-29 — **Végrehajtás kész:** mind a hét csomag és mind a 12 elfogadási próba kész; nyitott tétel nincs. A
  `dt-demo` projektben a `P2` mérésének próba-objektumai (`alespec-probe` mappa, 1-es eset, 4-es és 5-ös futás) és az
  élő futás objektumai (`e2e-20261129t093018z` mappa, 6-os és 7-es futás) megmaradtak; törlésük a Felhasználó dolga.
- 2026-11-29 — **Master merge kész:** az `improve-list32` ág `--no-ff` merge-dzsel a `main`-be (ütközés nélkül); a
  Felhasználó döntése: új GitHub-release nem kell (a kör a következő kiadással megy ki). A `Forrás:` sor nincs, issue-t
  nem kell zárni.

## 8. Végrehajtási utasítás

1. **Sorrend:** `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7`; csomagonként egy commit
   (`feat|docs: improve-list32 Pk — <félmondat>`), a `-tasks.md` pipájával és a Napló sorával együtt. Az első
   commit a státuszt `Végrehajtás alatt`-ra váltja (a tábla újragenerálva).
2. **Megállás a Felhasználó jeléért** két helyen: (a) a `P2` mérése előtt — a `dt-demo` projektben az
   „Automation linking” bekapcsolása az ő dolga, és a mérés ír a projektbe; (b) a `P6` élő futása előtt — tokent
   használ és pénzbe kerül; (c) a `P6` élő futása után — a Napló URL-jeivel megállás, amíg a Felhasználó
   Testmo-ban nem ellenőrizte; a `P7` csak utána. Más Testmo-hívás a végrehajtás alatt nincs (a T0 csonk szerverrel fut).
3. **A token:** csak a `secrets/testmo-api-key`-ből, környezeti változón vagy `curl -K`-n át; parancssorba,
   naplóba, commitba soha. A próba-projekt `.alespec-secrets/` fájlja a futás ideiglenes mappájában él.
4. **Ha a `P2` mérése eltér a 2.4-től** (a `custom_steps` mezői, a mappa, a címkék, a `PATCH`, a kötegkorlát,
   az összekötés alakja): a mért alak kerül a pluginba, az eltérés a Naplóba és a listába (`L32-D8`, `L32-D17`
   pontosítása); ha nincs összekötő végpont, a `L32-D17` tartaléka lép életbe, megállás nélkül (`Q8`); ha más
   döntést nem lehet megtartani, megállás és kérdés.
5. **A keret-tesztek:** csomagonként a csomag T0-esetei; a végén `tests/run-framework-test.py --auto --plan
   improvements/improvement-cycles/improve-list32.md` zöld, az azonosítója a Naplóba; piros futással nincs zárás.
6. **Zárás:** a 9. szakasz minden sora átvezetve mindkét nyelven (mindegyik a `Csomag` oszlopa szerinti
   commitban), a régi fogalmak söprése zöld: `tizenegy gyári`, `eleven factory`, `nyolc gyári`, `mind a nyolc`,
   `of the eight`, `all eight`, ```` ```anchors ````, `csak a \`validate_scan\`-ben áll`, `only at validate_scan`,
   `is set only at \`validate_scan\``; a státusz `Végrehajtás kész`, a tábla újragenerálva.

## 9. Dokumentáció

_Mérve 2026-11-29 (`grep` a `gyári plugin`, `factory plugin`, `tizenegy`, `eleven`, `11`, `anchors`, `after_validate`,
`after_plan_test`, `cycle.round`, `results.json` fogalmakra); a validálás után kiegészítve (`nyolc`, `eight`,
`only at validate_scan`, `cycle-artifacts`, `directory-structure`). A `Csomag` oszlop mondja, melyik commit frissíti._

| Oldal | Szakasz | Változás | Döntés | Csomag |
|---|---|---|---|---|
| `docs/{hu,en}/plugins.md` | a bevezető (`:5`) | „mind a nyolc” / „all eight” → „mind a tizenkettő” / „all twelve” | `L32-D9` | `P5` |
| `docs/{hu,en}/plugins.md` | „A pontok” (`:37–55`) | a ```` ```anchors ```` blokk helyén a táblázat, jelmagyarázattal | `L32-D10` | `P4` |
| `docs/{hu,en}/plugins.md` | a bemenet leírása (a `:165–179` JSON-minta és a `:181` bekezdés) | `cycle.round` minden validate-ponton (a „csak a `validate_scan`-ben áll” mondat helyett), `point.stopped`, `cycle.scenarios`, `cycle.test_cases` | `L32-D12`, `L32-D13` | `P1` |
| `docs/{hu,en}/plugins.md` | az első beállítás ajánlásai (`:362`) | a Testmo-kérdés a `semgrep` / `command` / `sonar-remote` mellé | `L32-D15` | `P5` |
| `docs/{hu,en}/plugins.md` | a gyári pluginok táblája (`:417–433`) és egy új alfejezet `testmo` | mire való, a két mód és a pontjuk, a két feltöltési út, az összekötés és a bekapcsolása a Testmo-projektben (és a tartalék), a `plugin_settings`, a token helye (`.alespec-secrets/`, CI-titok), két példány-config, a megállás-ág (`cases` → `SKIPPED`), a jellemző hibák (lejárt token, kikapcsolt összekötés, hiányzó sablon), a további bekötés (`after_analyze`) | `L32-D1`–`L32-D9`, `L32-D11`, `L32-D14`, `L32-D17`, `L32-D18` | `P2` |
| `docs/{hu,en}/cycle-artifacts.md` | a `round-NN/` sor (`:42`, a `results.json` leírása) | `formatum` a kategória-tételben | `L32-D12` | `P1` |
| `prompts/scripts/plugin-input.schema.json` | a `cycle.round` leírása (`:44`, „only at validate_scan”) | minden validate-ponton; az új mezők | `L32-D12`, `L32-D13` | `P1` |
| `improvements/framework-development.md` | 6.2 (a futtatási parancsok), 6.4 (költség), 6.6 A végigfutás | az élő Testmo-ág, a kapcsolója (`--testmo-live`), a saját válaszlapjai, a költsége; hogy nem része az `auto` / `e2e` típusnak | `L32-D16` | `P6` |
| `README.md`, `README-HU.md` | a telepítés bekezdése (`:168`) | „the other factory plugins of the eight” / „a nyolc gyári plugin” → „twelve” / „tizenkét” | `L32-D9` | `P5` |
| `README.md`, `README-HU.md` | a dokumentáció-tábla (`:318`) | „tizenegy” → „tizenkét” gyári plugin | `L32-D9` | `P5` |
| `docs/{hu,en}/README.md` | `:29` | ugyanaz | `L32-D9` | `P5` |
| `docs/{hu,en}/installation.md` | `:122` | a 11 → 12 és a lista (`testmo`) | `L32-D9` | `P5` |
| `ale-spec-directory-structure.md` | a `prompts/plugins/` tábla (`:228–238`) | új sor: `testmo/` | `L32-D9` | `P5` |
| `ale-spec-directory-structure.md` | `:152` (`doc_parsers.py`), `:167` (`plugin-run.py`) | az új `TS-NN`-függvény; a bemenet új mezői | `L32-D12`, `L32-D13` | `P1` |
| `ale-spec-directory-structure.md` | `:26` (a `tests/` sor) | a végigfutás élő Testmo-ága, a `--testmo-live` kapcsoló, a JUnit-író futtató | `L32-D16` | `P6` |
| `ale-spec-directory-structure.md` | `:42` (a `00` leírása, a további ellenőrzések ajánlása) | a Testmo-ajánlás | `L32-D15` | `P5` |
| `prompts/lang/{hu,en}/00-project-setup.md` | az első beállítás plugin-ajánlása (`:384`) mellett | a Testmo-kérdés, saját horgony alatt | `L32-D15` | `P5` |
| `prompts/skills-{hu,en}/00-project-setup.md` | „Pluginok”, az első futás bekezdése (`:169`) | a Testmo-kérdés horgonyának beemelése | `L32-D15` | `P5` |
| `ale-spec-directory-structure.md` | `:155` (`run-tests.py`) | `formatum` a `results.json` kategória-tételében | `L32-D12` | `P1` |
| `improvements/meta-improve-prompts.md` | a körök összefoglalója, a scriptek leírása (`plugin-run.py`, `doc_parsers.py`, `run-tests.py`) | a `list32`, a bemenet új mezői, a `formatum` | — | `P7` |
