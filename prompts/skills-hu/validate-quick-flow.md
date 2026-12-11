---
name: as-validate-quick-flow
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN_quick-flow_<name>/spec-plan.md státusz: <status:ready_for_tasks>"
  - "specs/cycle-NN_quick-flow_<name>/tasks.md státusz: <status:ready_for_validate>"
output:
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/validation-report.md — teljes validálási riport (körönként egy fejezet: lépés-tábla, Megállapítások), append-only; a PR körében a hívó által megadott pr-validate/ alatt"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/round-NN/code-review.md — a kör review-ja (Must fix / Suggested / Nice to have), körönként külön fájl"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/round-NN/validate-task.md — a javítás munkalistája (csak bukott kör után)"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/failure-counter.json — a bukás-számláló (gépi fájl, a failure-counter.py írja)"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/failed-validation-NN.md — hibaleírás, ha a validálás emberre vár"
  - "PASS esetén: tasks.md státusz: <status:done>"
prev: as-quick-flow
subagents:
  - "agents/as-reviewer.md"
  - "agents/as-implement-fixer.md"
  - "agents/as-review-fixer.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/validate-gate-check.py — a belépő (státuszok, a validálás kategóriái) és a kör kapui (tasks, review, kör-blokk, RUN1)"
  - "scripts/round-log.py — a `## <sec:round> N` blokk nyitása/zárása + a round-NN mappa"
  - "scripts/run-tests.py — tesztfuttatás a conventions.md projekt-szintű táblájából (--table-source conventions --only …)"
  - "scripts/plugin-run.py — a validálás három pontjának (before_validate, validate_scan, after_validate) plugin-példányai"
  - "scripts/contract-guard.py — szerződés-integritás kapu"
  - "scripts/failure-counter.py — futás-napló és a leállás: legfeljebb három javítási kísérlet"
  - "scripts/write-scope-check.py — a javítás írás-hatóköre (validálási mód: pillanatkép + összevetés)"
  - "scripts/failed-validation.py — a hibaleírás sorszáma és lezárása"
  - "scripts/test-inventory-check.py — a szűk doc-sync: a ciklus saját tesztjei (--record-quick-flow) és a leltár-kapu"
  - "scripts/ds22-gate-check.py — a szűk doc-sync magkapuja"
  - "scripts/tc8-gate-check.py — a test-conventions.md kapuja (csak a QD6 igenje után)"
shared:
  - "shared/review-checklist.md"
  - "shared/validate-round.md"
  - "shared/validate-steps.md"
  - "shared/validate-loop.md"
  - "shared/subagent-missing.md"
  - "shared/file-writes.md"
  - "shared/list-format.md"
  - "shared/quick-doc-sync.md"
---
# Quick-flow validálás és kódreview
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/file-writes.md -->

---

Ez az egyszerűsített (quick-flow) ciklusok validálása: a `07` (`/as-validate`) testvére, **ugyanazokból a közös részekből** — ugyanaz a kör (gyors tesztek → statikus réteg: a `validate_scan` pluginjai és kódreview → nehéz tesztek), ugyanaz a kör-típus szabály (PASS csak teljes körből — vagy termék-változás nélküli ciklusban a segédkód-körből, amely csak a gyors teszteket futtatja), ugyanaz az önjavító hurok, a leállás és a megállás. Kötelező záró lépése a quick-flow 3. fázisának, és ugyanígy fut a PR körében is; a kettő között csak a kör mappája más. **Miben tér el a `07`-től:**

| | `/as-validate` (`07`) | `/as-validate-quick-flow` |
|---|---|---|
| a terv | `plan.md` | `spec-plan.md` (a spec és a terv egy dokumentum) |
| tesztek | a plan gépi futtatási táblája (`validate` sorok) | a `conventions.md` projekt-szintű táblája, a `spec-plan.md` validálási kategóriáira szűrve |
| lefutott-e minden előírt teszt | `RUN1` a plan sorain | `RUN1` a felsorolt kategóriákon |
| DoD-kapu, tesztátnézés (`as-test-reviewer`), teszt-riport kapu | igen | nincs — a `spec-plan.md`-ben nincs `DoD-NN`, `TS-NN` és tesztfájl-adatlap, amihez mérnének |
| a PASS státusz-írása | `spec.md` / `plan.md` / `tasks.md` → `<status:done>` | `tasks.md` → `<status:done>` |
| a hibaleírás fogadója | a teljes flow: `06` (kód) · `08` (generált dokumentáció) · `drift-NN` (spec / `DoD` szintű döntés) | a quick-flow (`/as-quick-flow input: @…/failed-validation-NN.md`) |

---


<!-- INCLUDE:shared/list-format.md -->

## Bemenet

A prompt bemenete a quick-flow ciklus mappája (`specs/cycle-NN_quick-flow_<cycle-name>`; a jelölés előtt indultaké `specs/cycle-NN-<cycle-name>`). A validációhoz a `spec-plan.md` és a `tasks.md` kell ebből a mappából, és a projekt gyökerében a `conventions.md`.

A hívó két paramétert adhat meg a bemenetben (lásd „A hívó skill paraméterei"): `kör-mappa: pr-validate` (a PR köre) vagy `kör-mappa: dev-test` (a PR nélküli ciklusvég javító hurka, a dev-teszt bukása után) — a kör mappája; megadás nélkül **mindig** `validate`, így egy kézi `/as-validate-quick-flow` hívás soha nem kerül a PR körének mappájába — és `javíthat: nem` — megadás nélkül a hurok javíthat. Más paraméter nincs: a validálás ugyanaz a fejlesztő gépén és a PR körében.

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** ha a felhasználó megadott ciklust/fájlt — vagy gépi futtatásban az adapter adta át (`input: @specs/…`) —, azt használd, és ne kérdezz vissza megerősítésért; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz. Ha a mappában van `plan.md`, a ciklus a teljes flow-é: STOP, a helyes parancs `/as-validate`.

0.a **Újravalidálás egy hibaleírás bedolgozása után.** Ha a bemenet egy hibaleírást nevez (`input: …/test-report/<dev-test|validate>/failed-validation-NN.md` — a 3. fázis záró üzenete így adja, ha egy hibaleírás bedolgozásával zárult), ez a validálás a hiba bedolgozása után fut. **Gépiesen ellenőrizd**, hogy a leírás bedolgozott állapotú-e:

   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py list specs/cycle-NN-<cycle-name> --folder <dev-test|validate> --status incorporated
   ```

   - a megnevezett leírás a listában van → rendben;
   - nincs a listában (`<status:fv_open>` vagy `<status:fv_closed>`) → **STOP**, és kérdezd meg: a bedolgozás nem fejeződött be (a fogadó fázis nem írta a `<status:fv_incorporated>` státuszt), vagy a leírás már lezárult.
   - **Ha a parancs nem nevez hibaleírást**, futtasd ugyanezt a `dev-test` és a `validate` mappára is: ha egy `<status:fv_incorporated>` leírást talál, ugyanígy járj el, és egy mondatban jelezd, hogy a parancs nem nevezte meg.
   - **A nyom:** az első kör megnyitásakor a `round-log.py open` kapja meg a `--revalidation <mappa>/failed-validation-NN.md` (és ha volt, a `--revalidation-drift drift-NN`) kapcsolót — a riport fejléce és az első kör döntésének első mondata így rögzíti, miért fut újra a validálás. A leírást ez a validálás nem zárja le: a `dev-test/` leírását a ciklusvég zárja a zöld dev-teszttel , a `validate/` leírását a következő zöld kör.

1. **`conventions.md` létezés-ellenőrzés:** olvasd be a projekt gyökerében a `conventions.md`-t. Ha nem létezik, STOP — térjenek vissza a `00` fázishoz.

2. **Munkafa-ellenőrzés (csak VCS esetén):** futtasd `git status --short`. (No-VCS projektben kimarad.)
   - **Előbb nézd meg a `tasks.md` státuszát.** Ha `[validate-loop]` markert visel, egy korábbi hurok szakadt meg: a ciklus mappájában lévő commitálatlan változások (a `tasks.md` markere, `test-report/` a körök munkalistáival) **a hurok saját, még nem commitolt állapota** (a hurok alatt nincs köztes commit). Ilyenkor **ne ajánld fel commitra** és ne kérdezz — jelezd egy sorban, hogy megszakadt hurkot folytatsz, és menj a „Megszakított futás kezelése" 4. pontjára.
   - Egyébként: <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> **A PR körében (`round-folder: pr-validate`) a merge-ág verzió-léptetése várhatóan commitálatlan** (`VERSION`, a projekt szinkron-parancsának fájljai, `version-bump.json`): ne listázd és ne kérdezz — folytasd; nem interaktív futásban (a CI-ben) itt soha nem kérdezel: minden más commitálatlan változtatást a riportban rögzíts, és a futás folytatódik.

3. **Előfeltétel-kapu — szkripttel, ne fájlbeolvasással.** A két státusz, a `[validate-loop]` marker és a validálás kategóriái egyetlen hívásból kiderülnek (a szkript a `plan.md` hiányából és a `spec-plan.md` jelenlétéből ismeri fel a quick-flow ciklust):

   ```bash
   python3 <platform-scripts-mappa>/validate-gate-check.py \
     specs/cycle-NN_quick-flow_<cycle-name> --stage start --folder <val-folder>
   ```

   - **`exit 0`** → mehet a validálás. A `·` sorok közül a **validálási kategóriák** sora a tesztek `--only` értékei (lásd „A tesztek ebben a skillben").
   - **`exit 1`** → a kiírt ✗ pontok szerint:
     - **a `tasks.md` státusza nem `<status:ready_for_validate>`** (a PR körében, `round-folder: pr-validate` esetén a `[validate-loop]` marker nélküli `<status:done>` is **elfogadható**: a helyi validálás már zöld volt; a `validate` mappánál a validált ciklus `<status:done>`-ja akkor, ha a fő ág behozása után nincs zöld teljes kör, vagy azóta kód változott — a `pr-round.py fresh` döntése, a szinkron hiányánál a szinkron parancsával) → a 3. fázis még nem zárult le: jelezd, és térj vissza a `/as-quick-flow` 3. fázisához;
     - **a `spec-plan.md` státusza nem `<status:ready_for_tasks>` vagy `<status:done>`** → a spec-terv nincs jóváhagyva, vagy újranyitották: vissza a `/as-quick-flow` 1. fázisához;
     - **a `spec-plan.md`-ben nincs `**<field:f_validation_categories>:**` mező** → a validálás nem tudja, mit futtasson; ez a `spec-plan.md` hiánya: a `/as-quick-flow` 1. fázisában pótolandó. Magad ne találd ki a kategóriákat.
     - **egy `${…}` változó sehol nincs beállítva** (a `conventions.md` táblájának egy felsorolt kategóriája hivatkozik rá, de se a környezetben, se a `.alespec-secrets/` mappában nincs) → **a kör előtt állj meg**, és nevezd meg a felhasználónak a változót: a `.alespec-secrets/<fájl>`-ba (`NÉV=érték`) vagy env varként kell beállítania. Ez környezeti hiány, nem a kategória bukása — kört nem nyitsz, javítót nem indítasz.
   - **A `PRODUCT-CHANGE` és a `QUICK-CATEGORY` sor — a kör fajtája.** A belépő kiírja, van-e a ciklusban termék-változás (`PRODUCT-CHANGE: yes|no — <ok>`; a `conventions.md` `## <sec:cv_support_code>` táblája szerint), és `no`-nál, hogy van-e futtatható gyors kategória (`QUICK-CATEGORY: yes|no — <ok>`). **`no` + `yes` → segédkód-kör:** a fázis minden köre `round-log.py open --type support`, és csak a gyors tesztek futnak (a `<field:f_validation_categories>` gyors kategóriái); a statikus réteg, a kódreview, a nehéz tesztek, a próba-telepítés, a dev deploy, a tasks- és a riport-kapu kimarad — a lépés-táblában `<status:skipped> — nincs termék-változás` sorral; zöld → PASS (`failure-counter.py … --result PASS --round-type support`), piros → a szokásos javító hurok, utána újra segédkód-kör. **`no` + `no`** → a teljes kör fut, és a lépés-tábla első sora kimondja: a ciklus segédkód-ciklus lenne, de nincs futtatható gyors kategória. **`yes`** → a teljes kör. A döntés a belépő soráé — nem a `run-tests.py` kilépő kódjáé, és nem a saját ítéleted.

3.b **Érinti-e a ciklus a telepítést, és kipróbálja-e a validálás — gépi döntés.** A `spec-plan.md`-ben nincs `<field:f_deploy_affected>` mező: a tényt a ciklus diffje (a fő branch óta) és a `spec-plan.md` fájl-hivatkozásai adják, a `conventions.md` `## <sec:cv_deploy_conditions>` táblájának `files` sorai szerint (a `config` feltételeket itt nem méri — a quick-flow-ban nincs konfiguráció-életút tábla):

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --deploy-affected specs/cycle-NN_quick-flow_<cycle-name>
   ```

   A kimenet két sor: a tény (`DEPLOY-AFFECTED: yes|no — <ok>`) és a döntés (`DEPLOY-TRIAL: yes|no — <ok>`; a `spec-plan.md` **<field:f_deploy_trial>** mezője, amelyet a quick-flow a Felhasználó válasza alapján írt — **hiányzó mező = `igen`**). A kilépő kód a döntésé. `exit 0` → a teljes kör a nehéz tesztek után próba-telepít (a lenti 3/b lépés; próba-cél nélkül a `package-smoke` véd, és a review nézi, hogy a smoke konfigurációja a telepítéshez hasonló-e — a quick-flow-ban nincs konfiguráció-életút tábla, amellyel a kapu összevethetné); Ha a projekt a validálásban dev deployt is kér, a teljes kör a próba-telepítés után a közös dev-környezetre is telepít (a lenti 3/c lépés, a projekt-tábla `<status:phase_dev_test>` soraival); `exit 1` → a lépések kimaradnak (a nem érintett ciklusnál; vagy a terv `nem` döntésénél — ilyenkor a `package-smoke` sor sem indul, a felmentő sora a 3. lépés leírása szerint), a riport egy sorban kimondja. A kör eredménye a riport első kör-blokkjában.

3.c **HTTPS mindenhol — figyelmeztetés.** Ha a `conventions.md` `<field:f_https_everywhere>: igen`, a `spec-plan.md` `http://` címeit egy hívás sorolja (a teljes flow `HT1` szabályával, a `spec-plan.md` `<sec:plan_http_exceptions>` listájával): `python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN_quick-flow_<cycle-name> --http-only`. A kimenet **figyelmeztetés**, nem állítja meg a kört: a riport első kör-blokkjába egy sorban írd, a review pedig a mock / segédszerver sima HTTP-s indítását `Must fix`-ként nézi.

3.d **A dev deploy megerősítése — egyszer, a futás elején.** `python3 <platform-scripts-mappa>/run-tests.py --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-mappa>/round-01 --dev-deploy --dry-run` — `DEV-DEPLOY: <ui:mk_dd_yes>` (és a `<val-mappa>` nem `dev-test`) → kérd a megerősítést egyszer, most, és várj explicit válaszra:
   <!-- INCLUDE:lang/07-validate.md#dev-deploy-megerosites -->
   A megerősítés a futás végéig szól (a hurok köreiben a lépés kérdés nélkül újra telepít); **nem** → a validálás nem indul, a pótlás útja `/as-project-setup deploy`. `DEV-DEPLOY: <ui:mk_dd_skip> — <ok>` → nem kérdezel. A `dev-test` kör-mappában nem kérdezel: a ciklusvég megerősítése a hurok köreire is szól.

4. **Futtathatósági kapu (PH2) — a projekt-szintű tábla minden sora, a kör ELŐTT:**

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --table-source conventions --lint \
     --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-mappa>/round-01
   ```

   - **`exit 0`** → mehet a validálás;
   - **`exit 1`** → a kiírt cellában nem parancs áll (magyarázat, zárójeles megjegyzés): ez **mechanikus** hiba — javítsd a cellát a `conventions.md` táblájában (csak a parancs marad), a sor többi oszlopához nem nyúlsz, és futtasd újra.
   - **`✗ PS1`** → `ready` deploy mellett a projekt-táblában nincs `package-smoke` sor, és kivétel sincs (a telepítést érintő ciklus `nem` döntésénél nem jelez — ezért kapja a hívás a kör mappáját): a validálás nem indul — a sort vagy a kivételt az `/as-project-setup` deploy-szakasza pótolja.

<!-- INCLUDE:shared/python-cmd.md -->

---

## Ismételt hibák korai ellenőrzése

**Mielőtt bármit futtatnál:** ha létezik `specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-mappa>/failure-counter.json`, kérdezd le a számláló állapotát a szkript **read-only** módjával — **ne olvasd/parse-old kézzel**:

```bash
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN_quick-flow_<cycle-name> --folder <val-mappa> --status
```

Ha a javítási kísérletek száma már `3/3`, vagy egy item már kétszer bukott, ez **figyelmeztető jelzés, nem megállási pont**: írd a válaszodba egy sorban, hogy *„Figyelem: a(z) [Failed Item] már [N] alkalommal elbukott — ha most is hibázik, a hurok megáll, és hibaleírást írok."*, majd **folytasd** a validálást (ez NEM kérdés, NE várj választ). A tényleges megállásról a naplózó futtatás **kilépő kódja** dönt.

---

## Feladatod

Ellenőrizd, hogy a ciklus implementációja teljes, helyes **és review-n átment**. A validálás **négy** forrás alapján történik:

1. **`spec-plan.md` — a cél, a technikai vázlat és a tesztstratégia**: a megvalósítás azt csinálja-e, amit a spec-terv leír?
2. **`spec-plan.md` — `<field:f_validation_categories>`**: minden felsorolt teszt-kategória lefut-e és átmegy-e?
3. **`tasks.md`**: minden task `[x]` státuszban van-e?
4. **`as-reviewer` subagent — kódreview**: maradt-e nyitott `<status:must_fix>` tétel a ciklus diffjében?

**Szereped PASS-ig determinisztikus ellenőrző, FAIL esetén orchestrátor.** Ha a validálás FAIL-t talál, **nem** adod vissza egyszerűen a vezérlést a felhasználónak, hanem **levezényelsz egy önjavító hurkot** (javító ágens → írás-hatókör és szerződés-integritás kapu → újra-validálás), amíg PASS nem lesz — **legfeljebb három javítási kísérletig, egy közös számlálón**; egy nem javítható esetben azonnal megállsz, és **hibaleírást** írsz a quick-flow-nak. A javítást nem te végzed: a tétel `javító:` mezője szerint — teszt- és plugin-tételre az `as-implement-fixer`, review-tételre az `as-review-fixer` subagent, a kör mappájában lévő munkalistából.

> **Miért kötelező itt is:** a quick-flow három fázisa a teszteket lépésenként futtatja, de review, statikus ellenőrzés és gépi bizonyíték nélkül. Ez a skill adja hozzá ugyanazt a minőségi kaput, amit a teljes flow a `07`-ben — a quick-flow mérete ettől nem nő, mert a validálás külön skillben él, és csak a futtatásakor töltődik be.

---

## A hívó skill paraméterei

Az alábbi szakaszok egy része (a kör kezelése, a validálási lépések, az önjavító hurok) több validáló skillben közös szöveg: ahol a kör mappájára, a terv fájljára, a tesztek forrására, a hibaleírás fogadó fázisaira vagy a PASS státusz-írására hivatkozik, ennek a táblának az értéke érvényes. **A közös szöveg a teljes flow neveivel beszél** — ebben a skillben a lenti helyettesítések érvényesek (ugyanaz a kontraktus-minta, mint a quick-flow ágenseinél, QF18).

| Paraméter | Értéke ebben a skillben |
|---|---|
| a kör mappája (`<val-mappa>`) — a hívótól | `validate` (alapérték: `test-report/validate/`); `pr-validate` **csak**, ha a hívó a bemenetben kifejezetten megadja (`kör-mappa: pr-validate` — a PR köre); `dev-test` **csak** a PR nélküli ciklusvég hívására (`kör-mappa: dev-test` — a dev-teszt bukása után): ilyenkor **az első kör a dev-teszt bukásának bizonyítékából indul** — a `test-report/dev-test/` `results.json`-jának bukott tételei, a health-check vagy a deploy hibája a `diagnostics.log`-gal — `DT-NN` azonosítóval, `<status:must_fix>` tételként a kör megállapításai közé kerül (a kör a saját lépései után is FAIL, amíg egy `DT-NN` nyitott); a javítás után a teljes megerősítő kör zöldje zárja őket, a valódi igazolás a teljes kör dev deployja (3/c: a léptetett verzióval a dev-környezetre telepít és dev-tesztel, `ready` deploy mellett mindig; minden telepítése új kísérlet-blokkot nyit a `dev-test-report.md`-ben, az eredményt a mappa gyökerébe is írja — a zöld hurok után a ciklusvég nem telepít újra); a hurok hibaleírásának *Mi bukott* szakasza a dev-teszt riportjának (`test-report/dev-test/dev-test-report.md`) legutolsó kísérlet-blokkjára hivatkozik, a darabszámot nem ismétli meg; a PASS státusz-írása elmarad (a ciklus már `<status:done>`) |
| javíthat-e — a hívótól | igen (alapérték); `javíthat: nem` mellett a kör a diagnózisig fut, bukásnál javítás nélkül hibaleírással áll meg |
| a terv fájlja (`<terv-fájl>`) | `spec-plan.md` — ahol a közös szöveg a `spec.md`-t, a <sec:definition_of_done>-t vagy a plan <sec:testing_strategy> szekcióját említi, itt a `spec-plan.md` célja, technikai vázlata és tesztstratégiája áll; `DoD-NN` azonosító nincs, a DoD-tábla és a `--dod` sor elmarad |
| a tesztek forrása | a `conventions.md` `## <sec:cv_test_execution>` táblája, a `spec-plan.md` `<field:f_validation_categories>` mezőjének kategóriáira szűrve — a parancs alakja „A tesztek ebben a skillben" szerint; az `as-test-runner` fallback **nincs** (a futtató `exit 2`-je itt a 2. nem javítható eset) |
| a kör-lefedettség (RUN1) | a `<field:f_validation_categories>` minden kategóriája szerepel a teljes kör `results.json`-jában — a `validate-gate-check.py` méri; a plan adatlapjaira épülő skip- és REST-napló kapuk (SK1, RL1, RL2) kimaradnak |
| a hibaleírás fogadó fázisai | a quick-flow: kód-hiba (`06`), amely három javítással sem lett zöld → `tasks.md` (a javítás új taskként); környezet → nincs fázis, ember dönt. A `<field:f_fv_phase>` értéke `quick-flow: tasks.md`, a belépő parancs `/as-quick-flow input: @specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-mappa>/failed-validation-NN.md`. A validálás maga nem állít státuszt |
| a tartalmi változás útja (`drift`) | **nincs drift:** a validálás a `spec-plan.md`-t közvetlenül javítja (a mechanikusat és a tartalmit is) — a változás a gitben és a kör „<sec:round_fix>” alfejezetében látszik. A tesztek és az elvárások csendes gyengítését (egy validálási kategória kivétele, egy teszt kihagyása) a `contract-guard.py` itt is jelzi: ha a gyengítés szándékos, a felhasználó egy mondata elég hozzá, és a riportba kerül |
| a PASS státusz-írása | `tasks.md` → `<status:done>` (lásd „Státusz kezelés → PASS"); a `spec-plan.md` státusza nem változik |
| a próba-telepítés és a dev deploy verziója (`<próba-verzió>`) | üres — a script a ciklus-címkét adja; a ciklusvég javító hurkában (`kör-mappa: dev-test`) `--version <a léptetett verzió>`; hogy a ciklus érinti-e a telepítést, a script a ciklus diffjéből dönti el (a `conventions.md` `## <sec:cv_deploy_conditions>` táblájának `files` sorai — a `spec-plan.md`-ben nincs ilyen mező); a dev deploy `<status:phase_dev_test>` sorai a projekt-táblából jönnek |
| DoD-kapu (`dod-check.py`), `as-test-reviewer`, teszt-riport kapu | nincs — a „DoD/tasks/riport-kapu" lépésből itt csak a tasks és a kör kapui maradnak (4. lépés), a tesztek átnézése kimarad |
| a validálás parancsa | `/as-validate-quick-flow` — ahol a közös szöveg a `/as-validate`-et vagy a `07-validate`-et említi |
| a fázis-záró commit | a `conventions.md` git-szekciójának üzenet-formátumával (lásd „Fázis-záró commit") — nem `cycle-NN: <fázis-tag>` alakban |

<!-- INCLUDE:shared/validate-round.md#round-interrupted -->

---

## Kontextus betöltési szabályok

> **🔴 Alapelv: ha van rá szkript, ne olvass fájlt.** A státuszok, a nyitott taskok, a kör-blokkok, a plugin-pontok ítélete, a védett útvonalak diffje és a teszt-darabszámok mind szkriptből jönnek. A nyers teszt-log, a pluginok riportjai és a `git diff` **soha ne kerüljön a fő kontextusba**, hacsak egy kapu kifejezetten oda nem irányít.

- Olvasd be a `spec-plan.md`-t — rövid, és itt ez a spec és a terv egyben: a cél, a technikai vázlat, a tesztstratégia és a <sec:test_categories> szekció kell belőle.
- Olvasd be a `tasks.md`-t.
- **A kör review-ját (`test-report/<val-mappa>/round-NN/code-review.md`) csak akkor olvasd be, ha ebben a körben már lefutott** — és akkor is csak a tételek azonosítóját és első mondatát, a kör táblájához és a munkalistához. A teljes tétel-szöveg az `as-review-fixer` bemenete, nem a tiéd.
- Ne olvasd be az egész forráskódot — csak azt, ami egy konkrét ellenőrzéshez szükséges.

---

<!-- INCLUDE:shared/subagent-missing.md -->

## A tesztek ebben a skillben — a projekt-szintű tábla, a felsorolt kategóriákra

A közös lépések (1/a gyors tesztek, 3. nehéz tesztek) a `<terv-fájl>` gépi táblájából futtatnak. Ebben a skillben a tábla a `conventions.md` projekt-szintű táblája, ezért a parancs alakja más — **a többi szabály** (a kilépő kódok, a környezet a lépés-táblában, `EV6`/`EV7`, a bizonyíték szó szerint) **ugyanaz**.

1. **A felosztás a kör elején — a futtató saját `--dry-run`-jával.** Add meg a belépő kapu által kiírt **összes** validálási kategóriát `--only`-val:

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --table-source conventions \
     --only <kategória-1> --only <kategória-2> \
     --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-mappa>/round-NN --dry-run
   ```

   A kimenet soronként `<kategória> [<típus>] @ <környezet>: <parancs>` — a `gyors` típusúak az 1. lépés, a `nehez` típusúak a 3. lépés kategóriái.
2. **Az 1. és a 3. lépés parancsa** ugyanez `--dry-run` nélkül, a lépés kategóriáival (`--only` minden gyors, illetve minden nehéz kategóriára; a `--only` mellett a `--type` nem szűr, ezért a felosztást te adod). A nehéz menet a gyors menet `results.json`-jához fűz (`--append`), hogy a kör egy bizonyíték legyen. Gyors körben csak a gyors kategóriák és a visszaigazolandó bukott kategória futnak — ugyanaz a szabály, mint a közös kör-típus táblában.
3. **Kilépő kódok, ahol ez a skill eltér:** `exit 2` → a kategória nincs a `conventions.md` táblájában (elgépelés a `spec-plan.md`-ben), vagy a tábla hiányzik: **a hurok megáll** (a 2. nem javítható eset) — elgépelésnél a hibaleírás a `spec-plan.md`-t nevezi meg, hiányzó táblánál a projekt-konfigurációt (ember dönt, a `00` szerint). `exit 3` / `exit 4` → a projekt-szintű tábla hibás: szintén megállás, a hibaleírás a `conventions.md` tábláját nevezi meg. **A `conventions.md`-hez nem nyúlsz.**
4. **Ha a mező értéke `nincs`:** a tesztlépések kimaradnak (a lépés-táblában `<status:skipped> — a spec-plan.md nem ír elő tesztet`), a statikus réteg és a review ugyanúgy fut, és a kör-lefedettség kapuja kimarad.
5. **A skip itt is ugyanaz (QT5):** a futtató kategóriánként kiírja a `skipped` darabszámot. Ha egy kategóriában van kihagyott teszt, vidd be a kör lépés-táblájába, és a záró üzenetben mondd ki, melyik teszt és mi maradt így bizonyítatlanul — egy skippelt teszt nem bizonyíték.

**Az `as-reviewer` hívása (kontraktus-helyettesítés).** A közös 2/b lépés bemenetén túl a hívásban mondd ki explicit: *„quick-flow ciklus: a `plan.md` és a `spec.md` helyett a `spec-plan.md` (technikai vázlat + tesztstratégia) a terv és a spec; `DoD-NN` nincs."* A kimenet ugyanaz a kör-mappa (`round-NN/code-review.md`), és minden más szabály is (`MF-NN` azonosítók, inkrementális írás, gyors körben az előző kör nyitott tételei).

**A javító ágensek hívása.** Az `as-implement-fixer` és az `as-review-fixer` ugyanazt a munkalistát kapja, mint a `07`-ben; a hívásban mondd ki: *„a ciklus szerződése a `spec-plan.md` és a `tasks.md` — egyikhez sem nyúlsz."*

---

<!-- INCLUDE:shared/validate-round.md#round-types-open -->

<!-- INCLUDE:shared/validate-steps.md -->

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

### 4. A tasks és a kör kapui (DoD-kapu nélkül)

Nyitott taskok, nyitott `<status:must_fix>` a kör „<sec:round_findings>” táblájában, a kör-blokk ↔ `round-NN/` mappa egyezése, és a kör-lefedettség (RUN1: a `<field:f_validation_categories>` minden kategóriája a teljes kör `results.json`-jában) — egyetlen hívással:

```bash
python3 <platform-scripts-mappa>/validate-gate-check.py \
  specs/cycle-NN_quick-flow_<cycle-name> --folder <val-mappa> --stage close --conventions conventions.md [--require-review]
```

- **`exit 0`** → minden vizsgált kapu rendben;
- **`exit 1`** → a kiírt ✗ pontokat rendezd (nyitott task a `tasks.md`-ben → a kör bukott eleme, a munkalistára kerül; hiányzó kategória a `results.json`-ban → futtasd le, vagy indokkal rögzítsd a lépés-táblában kihagyottként; hiányzó kör-blokk → `round-log.py`);
- **`exit 2`** → nem létező ciklusmappa (elgépelt útvonal).

A `--require-review` a **PASS előtti** futtatáshoz kell: ott az utolsó lezárt körnek teljes körnek kell lennie, a review-jának léteznie kell, és nyitott `<status:must_fix>` nem maradhat. Korábbi körökben hagyd el.

> **Ami szándékosan nincs itt:** a DoD-kapu (`dod-check.py`), a teszt-tartalom kapu (`test-substance-check.py`), a teszt-riport kapu (`report-gate-check.py`) és a tesztek átnézése (`as-test-reviewer`) a plan `DoD-NN`, `TS-NN` és tesztfájl-adatlap szerkezetére épülnek, ami a `spec-plan.md`-ben nincs. A vacuous teszt ellen itt a review véd (a szempontlista „Teszt lefedettség" pontja) — ha ez rendszeresen kevés, az a teljes flow jele.

<!-- INCLUDE:shared/validate-loop.md#loop-logging-limits -->

<!-- INCLUDE:shared/validate-round.md#round-close-report -->

---

<!-- INCLUDE:shared/validate-loop.md#loop-core -->

### Fázis-záró commit

<!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

> **A validálás nem attól kész, hogy a státusz átáll, hanem attól, hogy a státuszváltás COMMITOLVA van.** A hurok alatt nincs köztes commit; a lezáró commit a hurok végén **egyszer** történik, **minden lezáró ágon** (PASS és megállás) — commit nélkül nem adod vissza a vezérlést.

1. **No-VCS kapu:** ha a `conventions.md` `## <sec:cv_git_conventions>` szekciója szerint nincs verziókezelő, a 3. lépés commit nélkül fut — a script csak a záró farkat adja.
2. **A státusz és a marker rendezése** az adott lezáró ág szerint: PASS-nál a `tasks.md` → `<status:done>` (marker nélkül) + a hibaleírások lezárása; megállásnál a hibaleírás + a marker le (a státusz `<status:ready_for_validate>` marad).
3. **A commit — egy hívás:** a záró üzenet `phase-commit.py --phase validate-quick-flow --message "<a conventions.md szerinti üzenet — a quick-flow validálása>"` hívása végzi, a `conventions.md` git-szekciójának commit-formátumával (mint a quick-flow fázis-zárásainál), nem `cycle-NN: <fázis-tag>`: a záró kapu (`validate-gate-check.py … --stage close`; piros kapuval nincs commit; nem alapértelmezett kör-mappánál `--folder <val-mappa>`), titok-védelem, a verzió-bélyeg, a ciklus mappája és a hurok javításai által **módosított** követett fájlok (`git add -u`), a commit, az önellenőrzés (a commit sora, a mappa tiszta), végül a záró farok. A javítás által **létrehozott** új fájlt `--add <fájl>`-lal add meg (a körök munkalistái megnevezik): a javítások nélküli commitban a validált és a commitolt kód eltérne. `exit 1` → commit nélkül állt meg, a kimenet a javaslattal és a paranccsal; javítsd, és hívd újra (legfeljebb 2 próbálkozás). Két okát a felhasználó dönti el, nem a kör bukása: ha a validált kód eltér attól, amit a commit vinne, a validált kódban lévő, nem követett, a commit által nem vitt fájlnál fájlonként megkérdezed, a kód része-e (`--add <fájl>`) vagy egy tesztfutás terméke (`.gitignore`-sor és `--add .gitignore`, újravalidálás nélkül), a zöld kör óta változott fájlnál új kör kell; ha a `specs/` alatt a ciklus mappáján kívüli, nem követett út áll, törlés (és a teszt javítása) vagy — a felhasználó jóváhagyásával — `--keep <út>`.

A commit előtt **nem** kérsz megerősítést. **Fázishatár:** a commit azonosítójának kiírásával a validálás véget ér — a következő lépést (a ciklusvéget) ugyanabban a körben nem kezded el.

> **Megállási szabály — a commit ELŐTT, kötelező:** a `validation-report.md`-ben minden naplózott körnek saját fejezete van. Ellenőrizd determinisztikusan:
> ```bash
> python3 <platform-scripts-mappa>/validate-gate-check.py \
>   specs/cycle-NN_quick-flow_<cycle-name> --folder <val-mappa> --stage close --conventions conventions.md \
>   --require-review
> ```
> Ha a szkript `exit 1`-et ad (nincs `## <sec:round> N` blokk, kevesebb lezárt kör-blokk van, mint ahány kört a bukás-számláló naplózott, hiányzik egy `round-NN/` mappa, vagy maradt nyitott tétel), **STOP** — pótold a hiányzó blokko(ka)t a rendelkezésre álló bizonyítékokból, és csak utána commitolj. *(A megállás ágán a `--require-review` elhagyható — ott a kör nem zöld.)*

### „Hol járunk" a megállási üzenetekben

A user-felé tett megállási üzeneteknél jelezd, hol tart a hurok: a megrekedt elemet és a megállás okát, a bukás-számláló állapotára hivatkozva (`failure-counter.py … --status`):

```
<!-- INCLUDE:lang/07-validate.md#LC2-megallas-prefix -->
```

A válaszod végén kötelezően helyezz el egy közvetlen, kattintható linket a `validation-report.md`-re.

---

## Státusz kezelés

> **A PASS automatikus, mert determinisztikus ellenőrzéseken alapul (tesztek + a `validate_scan` pluginjai + review). Felhasználói megerősítés NEM szükséges — ne kérj megerősítést a `<status:done>` státuszra váltás előtt.**

### PASS

A felsorolt kategóriák minden tesztje átment (bizonyítékkal, a kör `results.json`-jában), minden task `[x]`, a `validate_scan` minden pluginja `PASS` vagy `SKIPPED` (a `SKIPPED` okát a riport kimondja; a Felhasználó döntésével — `on_fatal: ask` után — kihagyott példányt egy `⚠` sor), az `after_validate` pont nem állt meg, **a kódreview lefutott, és a kör „<sec:round_findings>” táblájában nincs nyitott `<status:must_fix>`**, és a két kapu tiszta volt minden javítás után.

> **🔴 A PASS forrása kizárólag teljes kör lehet.** Ha az utolsó kör **gyors** volt, **nincs PASS**: indíts egy teljes megerősítő kört, és annak az eredményéből dönts. Ellenőrzés: a lezárandó `## <sec:round> N` blokk fejlécében `— <status:round_type_full>` áll, és a lépés-táblában szerepel a nehéz teszt (vagy a kihagyás indoka), a statikus ellenőrzések **és a lefutott kódreview**. **Kivétel a segédkód-kör** (a belépő `PRODUCT-CHANGE: no` + `QUICK-CATEGORY: yes` sora után): a zöld segédkód-kör PASS — a fejlécben `— <status:round_type_support>`, a lépés-táblában a gyors tesztek és a kihagyott lépések sorai; a záró kapu újramér, és ha közben termék-változás jött, a segédkód-kör nem érvényes.

Teendők:
1. **Zárd le a kör `## <sec:round> N` blokkját** a `validation-report.md`-ben az **5. lépés** szerint, a `--final "PASS"` kapcsolóval, majd naplózz: `failure-counter.py ... --result PASS --round-type teljes --timestamp "..."` (`--failed-item` nélkül). Ez zárja le a validálást a számlálóban.
2. **Zárd le a hibaleírásokat:** ha a `test-report/<val-mappa>/` alatt van nem lezárt `failed-validation-NN.md`, ez a zöld teljes kör a bizonyíték, hogy a leírt hibák megszűntek:
   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN_quick-flow_<cycle-name> \
     --folder <val-mappa> --round N --timestamp "2026-08-10 11:40"
   ```
   Csak ennek a mappának a leírásait zárja; egy másik ellenőrzés (a PR köre, a dev-teszt) leírását annak a következő zöld futása zárja.
3. **Vedd le a `[validate-loop]` markert** (ha a hurok futott): a `tasks.md` státusza `<status:done>`-re vált — marker nélkül. A `spec-plan.md` státuszához nem nyúlsz. A körök munkalistái a kör-mappákban maradnak.
3.b **Az `after_validate` pont** (lásd „A validálás vége — az `after_validate` pont”): `plugin-run.py --point after_validate --round-dir <a zöld teljes kör mappája>` — `exit 0` → tovább; `exit 2` → **nincs PASS**: a megállás ága (VD5), a pont már lefutott.
3.c **A szűk doc-sync — csak a `validate` kör-mappában** (a `pr-validate` és a `dev-test` kihagyja): a ciklus dokumentációja a commit előtt, a lenti QD1–QD8 szerint. Megállása (QD1, egy piros kapu, az `after_doc_sync` `exit 2`-je) → a PASS áll, de **commit nincs**: mondd ki a Felhasználónak, mi hiányzik, és a teendő után ez a lépés újrafut.

<!-- INCLUDE:shared/quick-doc-sync.md -->
4. **Egyetlen lezáró commit**, a *Fázis-záró commit* szekció eljárása szerint — **kötelező**.
<!-- INCLUDE:lang/validate-quick-flow.md#zaro-uzenet -->
   > **Helyezd el a `validation-report.md` közvetlen, kattintható linkjét** — a fázis saját mondatában, a `phase-commit.py` kimenete **előtt**: a script kimenete a válasz vége, utána semmi.

<!-- INCLUDE:shared/validate-loop.md#loop-fail-escalation -->
