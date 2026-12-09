---
phase: 07
name: as-validate
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md státusz: <status:ready_for_validate>"
output:
  - "specs/cycle-NN-<name>/test-report/validate/validation-report.md — teljes validálási riport (körönként egy fejezet: lépés-tábla, Megállapítások, DoD), append-only; a PR körében a hívó által megadott pr-validate/ alatt"
  - "specs/cycle-NN-<name>/test-report/validate/round-NN/code-review.md — a kör review-ja (Must fix / Suggested / Nice to have), körönként külön fájl"
  - "specs/cycle-NN-<name>/test-report/validate/round-NN/test-review.md — a tesztek átnézése a zöld teljes kör végén (as-test-reviewer)"
  - "specs/cycle-NN-<name>/test-report/validate/round-NN/validate-task.md — a javítás munkalistája (csak bukott kör után)"
  - "specs/cycle-NN-<name>/test-report/validate/failure-counter.json — a bukás-számláló (gépi fájl, a failure-counter.py írja)"
  - "specs/cycle-NN-<name>/test-report/validate/failed-validation-NN.md — hibaleírás, ha a validálás emberre vár"
  - "specs/cycle-NN-<name>/test-report/validate/round-NN/ — körönként külön mappában a conventions.md `## <sec:cv_test_reporting>` táblája szerint kötelező riport-artefaktumok (TR3 kapu)"
  - "PASS esetén: spec.md / plan.md / tasks.md státusz: <status:done>"
prev: as-implement
next: as-doc-sync
subagents:
  - "agents/as-test-runner.md"
  - "agents/as-reviewer.md"
  - "agents/as-test-reviewer.md"
  - "agents/as-implement-fixer.md"
  - "agents/as-review-fixer.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/round-log.py — a `## <sec:round> N` blokk nyitása/zárása + a round-NN mappa (VD9, TR5)"
  - "scripts/run-tests.py — tesztfuttatás a plan gépi táblájából, gépi darabszámokkal (TR1/TR2)"
  - "scripts/plugin-run.py — a validálás három pontjának (before_validate, validate_scan, after_validate) plugin-példányai"
  - "scripts/dod-check.py — DoD ↔ bizonyíték join (DI1)"
  - "scripts/test-substance-check.py — vacuous teszt-törzs (TB1) és szelektor-létezés (TB2)"
  - "scripts/validate-gate-check.py — státusz/task/DoD/IP1/review/kör-blokk/CK1/RUN1/SK1/RL1/RL2 gyűjtőkapu"
  - "scripts/contract-guard.py — VD3a szerződés-integritás kapu"
  - "scripts/report-gate-check.py — TR3 riport-kapu"
  - "scripts/failure-counter.py — futás-napló és a leállás: legfeljebb három javítási kísérlet (VD4)"
  - "scripts/write-scope-check.py — a javítás írás-hatóköre (validálási mód: pillanatkép + összevetés)"
  - "scripts/failed-validation.py — a hibaleírás sorszáma és lezárása"
  - "scripts/drift-check.py — a függő drift kapuja és a beépítés ellenőrzése"
shared:
  - "shared/targeted-reading.md"
  - "shared/review-checklist.md"
  - "shared/input-from-prev.md"
  - "shared/phase-commit.md"
  - "shared/validate-round.md"
  - "shared/validate-steps.md"
  - "shared/validate-loop.md"
  - "shared/subagent-missing.md"
  - "shared/drift.md"
  - "shared/file-writes.md"
  - "shared/list-format.md"
---
# 07 — Validálás és kódreview
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

<!-- INCLUDE:shared/file-writes.md -->

<!-- INCLUDE:shared/drift.md#drift-gate -->

---

Spec driven development-ben fejlesztünk szoftvert. A fejlesztés ciklusokra van bontva. Minden ciklus egy önállóan lefejleszthető, önállóan tesztelhető részegysége a teljes implementációnak.

Ez a folyamat **7. fázisa (0–9)**: 0-init · 1-ciklusok · 2-spec · 3-plan · 4-tasks · 5-analyze · 6-implement · **7-validate (tesztek + review) ←** · 8-doc-sync · 9-merge.

---


<!-- INCLUDE:shared/list-format.md -->

## Bemenet

A prompt bemenete a ciklus mappája (pl. `specs/cycle-NN-<cycle-name>`). A validációhoz szükséges fájlokat (`spec.md`, `plan.md`, `tasks.md`) ebben a mappában találod.

A hívó két paramétert adhat meg a bemenetben (lásd „A hívó skill paraméterei"): `kör-mappa: pr-validate` (a PR köre) vagy `kör-mappa: dev-test` (a PR nélküli ciklusvég javító hurka, a dev-teszt bukása után) — a kör mappája; megadás nélkül **mindig** `validate`, így egy kézi `/as-validate` hívás soha nem kerül a PR körének mappájába — és `javíthat: nem` — megadás nélkül a hurok javíthat. Más paraméter nincs: a validálás ugyanaz a fejlesztő gépén és a PR körében.

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** ha a felhasználó megadott ciklust/fájlt — vagy gépi futtatásban az adapter adta át (`input: @specs/…`) —, azt használd, és ne kérdezz vissza megerősítésért; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz.

0.a **Újravalidálás egy hibaleírás bedolgozása után.** Ha a bemenet egy hibaleírást nevez (`input: …/test-report/<dev-test|validate>/failed-validation-NN.md` — a `06` záró üzenete így adja, ha egy hibaleírás bedolgozásával zárult), ez a validálás a hiba bedolgozása után fut. **Gépiesen ellenőrizd**, hogy a leírás bedolgozott állapotú-e:

   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py list specs/cycle-NN-<cycle-name> --folder <dev-test|validate> --status incorporated
   ```

   - a megnevezett leírás a listában van → rendben; ha a leírás driftet nevez, a beépítését a fenti drift-kapu (`drift-check.py`) már ellenőrizte;
   - nincs a listában (`<status:fv_open>` vagy `<status:fv_closed>`) → **STOP**, és kérdezd meg: a bedolgozás nem fejeződött be (a fogadó fázis nem írta a `<status:fv_incorporated>` státuszt), vagy a leírás már lezárult.
   - **Ha a parancs nem nevez hibaleírást**, futtasd ugyanezt a `dev-test` és a `validate` mappára is: ha egy `<status:fv_incorporated>` leírást talál, ugyanígy járj el, és egy mondatban jelezd, hogy a parancs nem nevezte meg.
   - **A nyom:** az első kör megnyitásakor a `round-log.py open` kapja meg a `--revalidation <mappa>/failed-validation-NN.md` (és ha volt, a `--revalidation-drift drift-NN`) kapcsolót — a riport fejléce és az első kör döntésének első mondata így rögzíti, miért fut újra a validálás. A leírást ez a validálás nem zárja le: a `dev-test/` leírását a ciklusvég zárja a zöld dev-teszttel (a PASS után a `08`, majd a `09` jön), a `validate/` leírását a következő zöld kör.

1. **`conventions.md` létezés-ellenőrzés:** olvasd be a projekt gyökerében a `conventions.md`-t. Ha nem létezik, STOP — térjenek vissza a `00` fázishoz.

2. **Munkafa-ellenőrzés (csak VCS esetén):** futtasd `git status --short`. (No-VCS projektben kimarad.)
   - **Előbb nézd meg a `tasks.md` státuszát.** Ha `[validate-loop]` markert visel, egy korábbi hurok szakadt meg: a ciklus mappájában lévő commitálatlan változások (`spec.md` DoD-pipák, a `tasks.md` markere, `test-report/` a körök munkalistáival) **a hurok saját, még nem commitolt állapota** (VD8 — a hurok alatt nincs köztes commit). Ilyenkor **ne ajánld fel commitra** és ne kérdezz — jelezd egy sorban, hogy megszakadt hurkot folytatsz, és menj a „Megszakított futás kezelése" 4. pontjára.
   - Egyébként: <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> **A PR körében (`round-folder: pr-validate`) a merge-ág verzió-léptetése várhatóan commitálatlan** (`VERSION`, a projekt szinkron-parancsának fájljai, `version-bump.json`): ne listázd és ne kérdezz — folytasd; nem interaktív futásban (a CI-ben) itt soha nem kérdezel: minden más commitálatlan változtatást a riportban rögzíts, és a futás folytatódik.

3. **Előfeltétel-kapu — szkripttel, ne fájlbeolvasással.** A három státusz, a `[validate-loop]` marker és a nyitott `validate-input-from-prev.md` tételek egyetlen hívásból kiderülnek:

   ```bash
   python3 <platform-scripts-mappa>/validate-gate-check.py \
     specs/cycle-NN-<cycle-name> --stage start --folder <val-folder>
   ```

   - **`exit 0`** → mehet a validálás.
   - **`exit 1`** → a kiírt ✗ pontok szerint:
     - **`tasks.md` státusza nem `<status:ready_for_validate>`** (a PR körében, `round-folder: pr-validate` esetén a `[validate-loop]` marker nélküli `<status:done>` is **elfogadható**: a helyi validálás már zöld volt, a PR köre az egyesített kódot validálja újra; a `validate` mappánál a validált ciklus `<status:done>`-ja akkor elfogadott, ha a fő ág behozása után nincs zöld teljes kör, vagy azóta kód változott — a kapu ezt a `pr-round.py fresh` döntésével méri, és a szinkron hiányánál a szinkron parancsát írja ki) → az implementáció még nem zárult le: jelezd, és térj vissza a `06` fázishoz;
     - **`plan.md` / `spec.md` státusza nem elfogadható** (elfogadható: `plan.md` → `<status:ready_for_tasks>` vagy `<status:done>`; `spec.md` → `<status:ready_for_plan>` vagy `<status:done>`) → ha valamelyik `<status:draft>`-ra van visszaállítva, jelezd a felhasználónak: valamelyik korábbi fázisban döntés született, amely szinkront igényel.
     - **egy `${…}` változó sehol nincs beállítva** (a gépi tábla egy validálási sora hivatkozik rá, de se a környezetben, se a `.alespec-secrets/` mappában nincs) → **a kör előtt állj meg**, és nevezd meg a felhasználónak a változót: a `.alespec-secrets/<fájl>`-ba (`NÉV=érték`) vagy env varként kell beállítania. Ez környezeti hiány, nem a kategória bukása — kört nem nyitsz, javítót nem indítasz.
     - **a ciklus diffje a telepítést érinti, de a terv nem mondja ki** (egy változott fájl a `conventions.md` `## <sec:cv_deploy_conditions>` táblájának egy `files` mintájára esik, a terv **<field:f_deploy_affected>** mezője nem `igen`) → a terv tartalmilag hiányos: kört nem nyitsz, a drift útja jön (lásd „Drift a validálásban” — a kimenet a pontos parancsokat adja); a drift a terv telepítési alszakaszát írja, és ha a projekt kéri, a dev deploy két mezőjét.
     - **a ciklus a telepítést érinti, de a terv nem dönt a kipróbálásról** (a terv **<field:f_deploy_affected>** mezője `igen`, a **<field:f_deploy_trial>** mező hiányzik — egy régebbi terv) → kört nem nyitsz, a drift útja jön: a drift megkérdezi a Felhasználót (a `03a` kérdésével: mi változik, mi futna, az `igen` ajánlásával), és a döntést a terv telepítési alszakaszába írja; csendes alapérték nincs. A `dev-test` és a `pr-validate` mappában ez a pont nem él (ott a terv már átment, illetve a tény dönt).
   - A `<status:done>` mindkettőnél **normális**, ha a `08-doc-sync` (vagy a ciklusvégi merge-ág előtti doc-sync újrafuttatás) után tértünk vissza ide.
   - A szkript `·` sorai INFO-k (megszakadt hurok markere, nyitott `input-from-prev` tételek) — ezeket dolgozd fel, de nem állítanak meg.
   - **A `PRODUCT-CHANGE` és a `QUICK-CATEGORY` sor — a kör fajtája.** A belépő kiírja, van-e a ciklusban termék-változás (`PRODUCT-CHANGE: yes|no — <ok>`; a `conventions.md` `## <sec:cv_support_code>` táblája szerint), és `no`-nál, hogy van-e futtatható gyors kategória (`QUICK-CATEGORY: yes|no — <ok>`). **`no` + `yes` → segédkód-kör:** a fázis minden köre `round-log.py open --type support`, és csak a gyors tesztek futnak (az 1. lépés, `--type gyors`); a statikus réteg, a kódreview, a nehéz tesztek, a próba-telepítés, a dev deploy (a 6. pont megerősítése is), a DoD-, a tasks- és a riport-kapu és a tesztek átnézése kimarad — a lépés-táblában `<status:skipped> — nincs termék-változás` sorral; zöld → PASS (`failure-counter.py … --result PASS --round-type support`), piros → a szokásos javító hurok, utána újra segédkód-kör. **`no` + `no`** → a teljes kör fut, és a lépés-tábla első sora kimondja: a ciklus segédkód-ciklus lenne, de nincs futtatható gyors kategória. **`yes`** → a teljes kör. A döntés a belépő soráé — nem a `run-tests.py` kilépő kódjáé, és nem a saját ítéleted.

4. **Szelektor-kapu (TB2) — a kör ELEJÉN.** Egy elorphanodott `[CHECK]` szelektor (a `06` átnevezett egy teszt-függvényt, a task parancsa a régi nevet őrzi) a kör **elején** derüljön ki, ne a végén:

   ```bash
   python3 <platform-scripts-mappa>/test-substance-check.py \
     specs/cycle-NN-<cycle-name> --selectors-only
   ```

   - **`exit 0`** → mehet tovább;
   - **`exit 1`** → a `tasks.md` és a kód **szétcsúszott**: a felsorolt `[CHECK]` parancsok futtatáskor hibával állnának le, tartalmi ítélet nélkül. Javítsd a `tasks.md` parancsát a tényleges teszt-névre (ez nem tartalmi változtatás, nem sérti a `VD3`-at), **vagy** — ha a teszt egyáltalán nem készült el — vissza a `06`-ra: a `[RED]`/`[GREEN]` task nincs elvégezve.

   A `--selectors-only` szándékosan **csak** a `TB2`-t futtatja: a `TB1` vacuous-vizsgálat a lezárásnál értelmes (A/2 + B blokk), amikor a tesztek már készek.

5. **Futtathatósági kapu (PH2) — a gépi tábla minden sora, a kör ELŐTT.** A futtató egy cellát shell-parancsként ad ki; egy magyarázattal kiegészített cella a kategória bukását adná, holott a teszt zöld lenne:

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py \
     specs/cycle-NN-<cycle-name>/plan.md --lint
   ```

   - **`exit 0`** → mehet tovább;
   - **`exit 1`** → a kiírt sor és oszlop cellájában nem parancs áll: ez **mechanikus** hiba — javítsd a cellát (csak a parancs marad; a magyarázat a táblán kívülre), a sor többi oszlopához nem nyúlsz, és futtasd újra. A `G3`–`G5` sorok (`·`) javaslatok, nem állítanak meg.
   - **`✗ PS1`** → a deploy-szakasz `ready`, de a táblában nincs `package-smoke` sor, és a `conventions.md` kivételt sem mond ki: ez **nem** cella-hiba, hanem a tesztelési terv tartalmi hiánya — a kör nem indul; a hibaleírás (`failed-validation.py next`) `06`-ot javasol (a `06` a saját szabálya szerint driftet nyit a sor felvételére), vagy a felhasználó a deploy-szakaszban kimondja a kivételt (`package-smoke: none — <ki, mikor, miért>`). A telepítést érintő ciklus `nem` kipróbálási döntésénél (**<field:f_deploy_trial>**: `nem`) a `PS1` erre a ciklusra nem jelez.

6. **A dev deploy megerősítése — egyszer, a futás elején.** Ha a ciklus a telepítést érinti, és a projekt a validálásban dev deployt kér, a teljes kör 3/c lépése a közös dev-környezetre telepít. Hogy fog-e, a script mondja meg, deploy nélkül:

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py \
     specs/cycle-NN-<cycle-name>/plan.md \
     --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-01 \
     --dev-deploy --dry-run
   ```

   - **`DEV-DEPLOY: <ui:mk_dd_yes>`** (és a `<val-mappa>` nem `dev-test`) → kérd a megerősítést **egyszer**, most, és **várj explicit válaszra** — a deploy egy közös környezetet ír felül:
     <!-- INCLUDE:lang/07-validate.md#dev-deploy-megerosites -->
     A megerősítés a futás végéig szól: a hurok köreiben a 3/c lépés kérdés nélkül újra telepít. **Nem** → a validálás nem indul: mondd ki, és add a pótlás útját (`/as-project-setup deploy`).
   - **`DEV-DEPLOY: <ui:mk_dd_skip> — <ok>`** → nem kérdezel; a 3/c lépés a kör lépés-táblájába a kimaradás okát írja.
   - A `dev-test` kör-mappában (a ciklusvég javító hurka) nem kérdezel: a ciklusvég megerősítése a hurok köreire is szól.

---

## Ismételt hibák korai ellenőrzése

**Mielőtt bármit futtatnál:** ha létezik `specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/failure-counter.json`, kérdezd le a számláló állapotát a szkript **read-only** módjával — **ne olvasd/parse-old kézzel** (a lezárt validálások bejegyzéseiből téves riasztás születik):

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN-<cycle-name> --folder <val-mappa> --status
```

A `--status` az **utolsó** futás bejegyzését, és az aktuális validálás javítási kísérleteinek számát írja ki (`N/3`) — mindig az aktuális állapotot: egy zöld teljes kör vagy egy megállás lezárja a validálást, utána a számláló nulláról indul. Ha a javítási kísérletek száma már `3/3`, vagy egy item már kétszer bukott, ez **figyelmeztető jelzés, nem megállási pont**: írd a válaszodba egy sorban, hogy *„Figyelem: a(z) [Failed Item] már [N] alkalommal elbukott — ha most is hibázik, a hurok megáll, és hibaleírást írok."*, majd **folytasd** a validálást (ez NEM kérdés, NE várj választ). A tényleges megállásról mindig a naplózó futtatás **kilépő kódja** dönt (lásd „Naplózás és a leállás"), nem ez az előzetes ránézés.

---

## Feladatod

Ellenőrizd, hogy a ciklus implementációja teljes, helyes **és review-n átment**. A validálás **öt** forrás alapján történik:

1. **`spec.md` — <sec:definition_of_done>**: minden pont teljesül-e?
2. **`plan.md` — <sec:testing_strategy>**: minden előírt teszt lefut-e és átmegy-e?
3. **`tasks.md`**: minden task `[x]` státuszban van-e?
4. **`as-reviewer` subagent — kódreview (RV1)**: maradt-e nyitott `<status:must_fix>` tétel a ciklus diffjében?
5. **`as-test-reviewer` subagent — a tesztek átnézése**: a zöld teljes kör végén a tesztek megfelelnek-e a `test-conventions.md`-nek, a spec-nek és a plannek?

**Szereped PASS-ig determinisztikus ellenőrző, FAIL esetén orchestrátor.** Ha a validálás FAIL-t talál — akár teszt/plugin-tétel/DoD, akár review- vagy teszt-átnézési tétel —, **nem** adod vissza egyszerűen a vezérlést a felhasználónak („futtasd újra a 06-ot"), hanem **levezényelsz egy önjavító hurkot** (javító ágens → írás-hatókör és szerződés-integritás kapu → újra-validálás), amíg PASS nem lesz — **legfeljebb három javítási kísérletig, egy közös számlálón**; egy nem javítható esetben azonnal megállsz, és **hibaleírást** írsz a fogadó fázisnak. A javítást nem te végzed: a tétel `javító:` mezője szerint — teszt-, DoD- és plugin-tételre az `as-implement-fixer` (a PR körében a plugin-tételre is az `as-review-fixer`), review- és teszt-átnézési tételre az `as-review-fixer` subagent (mindkettő = a 06 Fix-módja), a kör mappájában lévő munkalistából. Lásd „Az önjavító hurok (orchestrátor-hurok)".

> **Miért egy fázis (RV1)?** A review-javítás **elronthat egy tesztet**, ezért a fix után úgyis újra kell tesztelni — ez korábban a `09` saját „re-validate" ága volt, a 07 teljes gépezetének megismétlésével. Egy hurokban a review egyszerűen a **teljes kör 2. lépése** (a statikus réteg fele, a `validate_scan` pont pluginjai mellett): csak akkor fut, ha a gyors tesztek zöldek, és a findingjei ugyanabba a naplóba, ugyanazokkal a leállási korlátokkal kerülnek. A `09` így már csak a merge.

---

> **Költség-elv (VD10/VD11/VD12):** a fázis a **bizonyítékról**, az **elfogadási feltételekről** és a **kódminőségről** szól. Nem dokumentáció (az a `08`), nem merge (az a `09`), és nem futtat mindent minden körben (lásd „Kör-típusok" — a review is csak teljes körben, zöld tesztek után). Ha valami nem a PASS/FAIL döntéshez kell, az nem ebbe a fázisba tartozik.

## A hívó skill paraméterei

Az alábbi szakaszok egy része (a kör kezelése, a validálási lépések, az önjavító hurok) több validáló skillben közös szöveg: ahol a kör mappájára, a terv fájljára, a tesztek forrására, a hibaleírás fogadó fázisaira vagy a PASS státusz-írására hivatkozik, ennek a táblának az értéke érvényes.

| Paraméter | Értéke ebben a skillben |
|---|---|
| a kör mappája (`<val-mappa>`) — a hívótól | `validate` (alapérték: `test-report/validate/`); `pr-validate` **csak**, ha a hívó a bemenetben kifejezetten megadja (`kör-mappa: pr-validate` — a PR köre); `dev-test` **csak** a PR nélküli ciklusvég hívására (`kör-mappa: dev-test` — a dev-teszt bukása után): ilyenkor **az első kör a dev-teszt bukásának bizonyítékából indul** — a `test-report/dev-test/` `results.json`-jának bukott tételei, a health-check vagy a deploy hibája a `diagnostics.log`-gal — `DT-NN` azonosítóval, `<status:must_fix>` tételként a kör megállapításai közé kerül (a kör a saját lépései után is FAIL, amíg egy `DT-NN` nyitott); a javítás után a teljes megerősítő kör zöldje zárja őket, a valódi igazolás a teljes kör dev deployja (3/c: a léptetett verzióval a dev-környezetre telepít és dev-tesztel, `ready` deploy mellett mindig; minden telepítése új kísérlet-blokkot nyit a `dev-test-report.md`-ben, az eredményt a mappa gyökerébe is írja — a zöld hurok után a ciklusvég nem telepít újra); a hurok hibaleírásának *Mi bukott* szakasza a dev-teszt riportjának (`test-report/dev-test/dev-test-report.md`) legutolsó kísérlet-blokkjára hivatkozik, a darabszámot nem ismétli meg; a PASS státusz-írása elmarad (a ciklus már `<status:done>`) |
| javíthat-e — a hívótól | igen (alapérték); `javíthat: nem` mellett a kör a diagnózisig fut, bukásnál javítás nélkül hibaleírással áll meg |
| a terv fájlja (`<terv-fájl>`) | `plan.md` |
| a tesztek forrása | a `plan.md` gépi futtatási táblája (`run-tests.py`) |
| a hibaleírás fogadó fázisai | `06` (kód: a javítás nem konvergált, vagy **kódszintű** döntés kell) · `08` (generált dokumentáció) · `drift-NN` (spec / `DoD` szintű döntés — helyben is a drift útja); a terv és a spec hibája mechanikus javítás vagy drift (VD3b), tervezési fázisba a validálás nem küld vissza; a validálás maga nem állít státuszt |
| a tartalmi változás útja (`drift`) | drift, a drift-szabályok szerint — lásd „Drift a validálásban” |
| a PASS státusz-írása | `spec.md` / `plan.md` / `tasks.md` → `<status:done>` (lásd „Státusz kezelés → PASS") |
| DoD-kapu (`dod-check.py`) és `as-test-reviewer` | igen |
| a próba-telepítés és a dev deploy verziója (`<próba-verzió>`) | üres — a script a ciklus-címkét adja (`<VERSION>-cycle-NN-<rövid commit>`); a ciklusvég javító hurkában (`kör-mappa: dev-test`) `--version <a léptetett verzió>` |

<!-- INCLUDE:shared/validate-round.md#round-interrupted -->

---

## Kontextus betöltési szabályok

> **🔴 Alapelv (VD11/b): ha van rá szkript, ne olvass fájlt.** A fázis determinisztikus kérdéseire (státuszok, nyitott taskok/DoD-pipák, kör-blokkok, riport-artefaktumok, a plugin-pontok ítélete, védett útvonalak diffje, teszt-darabszámok) **mind van szkript** — azok kimenete a bemeneted, nem a fájlok tartalma. A nyers teszt-log, a pluginok riportjai és a `git diff` **soha ne kerüljön a fő kontextusba**, hacsak egy kapu kifejezetten oda nem irányít.

- Olvasd be a `spec.md` <sec:definition_of_done> szekciót.
- **A `plan.md`-t NE olvasd be a fő kontextusba (VD11).** A ciklus-specifikus futtatási igazságforrás az `as-test-runner` subagent bemenete — ő olvassa a plan `<sec:testing_strategy>` / `<sec:regression_impact>` / `<sec:e2e_infrastructure>` szekcióit, nem te. A fő ágensnek a **runner jelentése** az input. Két kivétel, mindkettő **célzott** (`Grep`, nem teljes beolvasás):
  - plan-hiány (TR4) ellenőrzése: `grep -n "<a runner által hiányolt kulcsszó>" specs/cycle-NN-<cycle-name>/plan.md` — csak a találat környezetét nézed meg;
  - a `<sec:regression_impact>` tábla kiolvasása a záró körhöz, ha a runner nem adta vissza.
  _Miért: a `plan.md` több száz sor, és a fő kontextusban minden további körben újraküldődik — ez a fázis egyik legnagyobb, teljesen fölösleges tokenköltsége._
- Olvasd be a `tasks.md`-t.
- **A kör review-ját (`test-report/<val-mappa>/round-NN/code-review.md`) és a tesztek átnézését (`round-NN/test-review.md`) csak akkor olvasd be, ha ebben a körben már lefutottak** — és akkor is csak a tételek azonosítóját és első mondatát, a kör táblájához (`round-log.py close --finding`) és a munkalistához. A teljes tétel-szöveg az `as-review-fixer` bemenete, nem a tiéd.
- **Olvasd be a `validate-input-from-prev.md`-t, ha létezik** — lásd a „Fázisok közötti átadás" szekciót.
- Ne olvasd be az egész forráskódot — csak azt, ami egy konkrét ellenőrzéshez szükséges.

---

<!-- INCLUDE:shared/subagent-missing.md -->

## Fázisok közötti átadás (`*-input-from-prev.md`) — IP1

**Amit BEOLVASSZ:** ha létezik a `specs/cycle-NN-<cycle-name>/validate-input-from-prev.md`, olvasd be a validálás **megkezdése előtt**. A 03/04 fázisban derült ki futtatási előfeltételeket és üzemeltetési tudnivalókat tartalmazza (pl. „a stack indítása előtt VPN kell", „ez a teszt csak a seed lépés után futtatható", „a port ütközik a fejlesztői stackkel"). Ezek jellemzően **megelőzik** a teszthibát, ha figyelembe veszed őket — ezért az `as-test-runner` indítása **előtt** dolgozd fel, és a releváns tételeket **add át a subagent bemenetében**.

Minden `[ ]` tételt zárj le: vagy figyelembe vetted a validálás során (`→ figyelembe vettem: <hogyan>`), vagy explicit indokkal elvetett (`→ elvetve: <miért>`). **Guard:** ha a fájl nem létezik, ez nem hiba — folytasd.

**Amibe ÍRHATSZ:** semmibe — a 07 a lánc **vége**. Ha a validálás során olyan tartós tudnivaló derül ki, ami a **következő ciklusokban** is kell, az nem ide tartozik: a `specs/test-conventions.md`-be való, aminek a `08-doc-sync` a gazdája (TC3 — a promóciót ott javasold, ne írd magad). Ami viszont a **következő ciklus** spec-jének szóló részletes tétel (a validálásban derült ki egy mezőlista, egy hibaeset-mátrix, a felhasználó szó szerinti megkötése), az a saját ciklusod `spec-input-for-upcoming.md`-jének végére kerül, a roadmapba egysoros mutatóval (IP1 8. szabálya); a rövid, egy mondatba férő vagy egy későbbi ciklusnak szóló tétel a roadmapba (IP1 5. szabálya). A javító ágensek ezt a fájlt nem írják.

<!-- INCLUDE:shared/input-from-prev.md -->

---

<!-- INCLUDE:shared/validate-round.md#round-types-open -->

<!-- INCLUDE:shared/validate-steps.md -->

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

### 4. DoD, tasks és riport-kapu ellenőrzések

#### A. <sec:definition_of_done> ellenőrzése — **előbb szkripttel** (`dod-check.py`)

Ha a `spec.md` DoD-pontjai megnevezik a **bizonyítékukat** (`· _bizonyíték:_ \`<tesztnév>\`` / `\`cmd: <parancs>\`` / `\`manual: <mit>\``), a kiértékelés **join** a kör futási eredményeivel — nem ítélet:

```bash
python3 <platform-scripts-mappa>/dod-check.py \
  specs/cycle-NN-<cycle-name> \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN --apply
```

- **`exit 0`** → minden DoD-pont bizonyítottan ✓ (a szkript a `--apply`-jal ki is pipálta őket a `spec.md`-ben);
- **`exit 1`** → van ✗ — a kiírt `DoD-NN` azonosítók mennek szó szerint a `failure-counter.py --failed-item` értékeibe;
- **`exit 3`** → van `?` (bizonyíték nélküli vagy `manual:` pont) — **csak ezekhez** kell a saját ítéleted: adj rájuk ✓/✗-ot egy mondatos indoklással. A bizonyíték hiánya egyben **spec-minőségi jelzés** a 02/05 felé — jegyezd fel a kör riportjába, de ne minősítsd emiatt FAIL-nek a kört;
- **`exit 2`** → a DoD-pontoknak nincs `DoD-NN` azonosítójuk → pótold őket a `spec.md`-ben (lásd lent), és futtasd újra. **Akkor is `exit 2` jön, ha a `--round-dir` a `test-runs/` fa alá mutat:** az a `/as-run-tests` cikluson kívüli, kényelmi futtatásának helye, és az ott keletkező eredmény **NEM ciklus-bizonyíték** — nincs `DoD-NN`/`TS-NN` join, nincs kör-szám, tehát a TR7 frissesség és a RUN1 kör-lefedettség sem értelmezhető rá. Ciklus-bizonyítékot **ennek a körnek** kell termelnie a ciklus `test-report/<fázis>/round-NN/` mappájába. Ugyanez a tilalom él a `report-gate-check.py --report-subdir` értékére.

**A pontokra mindig a `DoD-NN` azonosítójukkal hivatkozz** (DI1) — a riportban, a naplóban és a munkalistán egyaránt.

**A cikluson kívüli pont** (a spec pontjának sorában `[cikluson kívül: <ki ellenőrzi>]`) csak a beolvasztás vagy a deploy után igazolható: a `dod-check.py` nem kér hozzá bizonyítékot, a riportba „cikluson kívül” sort ír (benne, ki ellenőrzi), és a záró kapu nem várja kipipálva. Ne adj rá ítéletet és ne pipáld ki — a kör riportjában ez a sor áll; az ellenőrzőt a `09` (PR nélkül), illetve a `09a` / `09c` záró üzenete sorolja fel.

> **⚠ A `--apply` nélkül futtatva** neked kell minden teljesített (`✓`) pontot `[x]`-szel jelölnöd a `spec.md` megfelelő sorában — ne várd meg a teljes validálás végét. (Ez a `spec.md`-t commitálatlanul módosítja; a hurok alatt ez így helyes — a commit a hurok végén, egyszer történik, VD8.)

> **🔴 Item-név DoD-bukásnál:** a `failure-counter.py` `--failed-item` értéke **pontosan a `DoD-NN` azonosító** legyen (pl. `--failed-item "DoD-03"`), soha ne a pont parafrazeált szövege. A számláló szó szerinti név-egyezésre épül: körönként másképp megfogalmazott szöveg mellett a leállási korlát csendben soha nem lép életbe. **Ha a `spec.md` DoD-pontjainak nincs `DoD-NN` azonosítójuk** (régebbi ciklus), **először pótold őket a `spec.md`-ben** (sorfolytonosan, a meglévő sorrendben), és csak utána naplózz — a pótlás nem tartalmi változtatás, nem sérti a VD3-at.

#### A/2 + B. A többi kapu egyetlen hívásban (`validate-gate-check.py`)

Nyitott taskok, nyitott DoD-pipák, `validate-input-from-prev.md` lezáratlan tételei (IP1), nyitott `<status:must_fix>` a kör „<sec:round_findings>” táblájában (RV1), a kör-blokk ↔ `round-NN/` mappa egyezése (VD9-guard, TR5), a `[CHECK]` parancsok szó szerinti, taskonkénti futása (CK1), és a `[RED]` taskok bukás-bizonyítéka a `check-log.md`-ben (RED1), a kör-lefedettség (RUN1), a skip-bizonyíték (SK1), a REST-napló hatóköre (RL1) és a hatókör-címke ↔ bizonyíték join (RL2) — mind regex-kérdés, egyetlen hívással:

```bash
python3 <platform-scripts-mappa>/validate-gate-check.py \
  specs/cycle-NN-<cycle-name> --folder <val-mappa> --stage close --conventions conventions.md [--require-review]
```

- **`exit 0`** → minden vizsgált kapu rendben;
- **`exit 1`** → a kiírt ✗ pontokat rendezd (nyitott task a `tasks.md`-ben → a kör bukott eleme, a munkalistára kerül; nyitott `[ ]` tétel az `input-from-prev`-ben → zárd le indoklással; hiányzó kör-blokk → `round-log.py`);
- **`exit 2`** → nem létező ciklusmappa (elgépelt útvonal).

> **🔴 `RL1` — a `remote/` mappa TARTALMA a bizonyíték, nem az útvonala.** A REST-naplók teszt-szerinti almappákba mennek (`<kör-mappa>/<kategória>/rest-logs/<local|remote>/<teszt-név>/`), és a mappát a teszt SAJÁT jelölése választja ki, nem a hívott cím — az útvonal tehát önmagában nem bizonyít semmit. A kapu azt nézi, hogy a `remote/` alatti naplókban tényleg van-e nem-lokális cím: egy üresen maradt vagy csak `127.0.0.1`-et tartalmazó `remote/` mappa **bukás**, mert a „remote" futás lokális futás volt. Kivétel a **deklarált** port-forward: ha a cím a `Környezetek és végpontok` tábla egy `remote` környezetű sorában áll (`| remote | keycloak (port-forward → …) | \`http://127.0.0.1:8080\` | … |`), a kapu felmenti. Fordítva is mér: egy `local/` mappa, amelynek MINDEN logolt címe távoli, szintén bukás. **A javítás soha nem a napló átírása vagy a mappa átnevezése (VD3)** — vagy a teszt tényleg nem szólította meg a telepített komponenst (akkor az a hiba), vagy a port-forward nincs deklarálva (akkor pótold a táblában).
>
> **🔴 `RL2` — a címke SZÁNDÉK, a napló BIZONYÍTÉK.** Minden `[remote]`-nak jelölt `TS-NN` forgatókönyv teszt-függvényéhez kell `rest-logs/remote/<teszt-név>/` napló ebben a körben. Ha nincs, a teszt vagy nem futott le, vagy nem indított forgalmat — egyik sem bizonyítja, hogy a TELEPÍTETT komponens működik. Felmentés: `SCOPE-EXEMPT: <teszt> — <indok>` sor a `check-log.md` `## <sec:notes>` szekciójában (pl. „nincs VPN ebben a körben") — **indoklás nélkül nem**.
>
> **Régi ciklus nem bukhat:** ha a kör-mappában nincs `local/`/`remote/` alszint, a konvenció nincs használatban — a két check `·` sorral kimarad, nem bukat.

A `--require-review` a **PASS előtti** futtatáshoz kell: ott az utolsó lezárt körnek teljes körnek kell lennie, a review-jának (`<val-mappa>/round-NN/code-review.md`) léteznie kell, és nyitott `<status:must_fix>` nem maradhat; a `--require-test-review` ugyanígy a tesztek átnézését (`round-NN/test-review.md`) kéri számon. Korábbi körökben (amikor a review el sem indult, vagy a kör FAIL) hagyd el — ilyenkor a nyitott `<status:must_fix>` csak tájékoztató sor.

**Teszt-tartalom kapu (TB1) — önálló parancs, ugyanebben a szakaszban:**

```bash
python3 <platform-scripts-mappa>/test-substance-check.py specs/cycle-NN-<cycle-name>
```

- **`exit 0`** → a plan `TA1` adatlapjaiban felsorolt tesztfájlokban nincs üres váz;
- **`exit 1`** → a kör **FAIL**, és a bukás típusa **teszt-hiba** → a tétel a munkalistára kerül, az `as-implement-fixer` javítja. **A `VD3` garde ide is szól:** a vacuous teszt javítása a teszt **megírása** — nem a check kikapcsolása, nem a fájl kivétele a plan adatlapjaiból, és nem az asszertáció „odaírása" úgy, hogy triviálisan igaz legyen.

> **🔴 A `CK1` bukása nem a napló hibája (VD3).** Ha a kapu azt írja, hogy egy naplósor `Task` cellája intervallumot hordoz, vagy hogy a naplózott parancs nem tartalmazza a task teszt-szűrőjét, **a napló utólagos átírása nem javítás** — a `[CHECK]`-eket **újra kell futtatni egyenként**, szó szerint, ahogy a `tasks.md` írja, és az új futásokat naplózni. Egy összevont futás azt is elrejti, hogy a `tasks.md` szelektora már nem létező teszt-függvényre hivatkozik. Ha a keret tényleg nem tud eset-szintűre szűrni, az a `check-log.md` `## <sec:notes>` szekciójában egy `CK-DEVIATION: <task> — <indok>` sor — **indoklás nélkül nem**.

> **🔴 Egy zöld `[RED]` nem javítható a napló átírásával (RED1/VD3).** Ha a kapu azt írja, hogy egy `[RED]` taskhoz nincs bukott (`✗`) futás, a hiányzó bizonyítékot **nem** utólag beírt naplósor pótolja: a tesztet kell megírni úgy, hogy implementáció nélkül **tényleg bukjon** (egy `assert True` váz fizikailag nem tud vörös lenni — ezért ez a legerősebb, ítélet-mentes jel). A `[RED]` task ilyenkor **nincs elvégezve** → a kör bukott eleme: a munkalistára kerül (a teszt megírása), az `as-implement-fixer` javítja. Kivétel csak a `RED-EXEMPT: <task> — <indok>` sor (meglévő tesztet frissítő, joggal zöld regressziós task) — ez a `VD3` anti-teszt-csalás garde alá tartozik.

> **Ami marad neked (IP1):** ha egy `input-from-prev` tétel a validálás során **hibát okozott** (pl. hiányzó előfeltétel miatt bukott el egy teszt), az FAIL — a szokásos hurok szerint javítandó, nem elvetéssel elintézendő. A szkript csak azt látja, hogy nyitva van-e; azt, hogy *figyelembe vetted* vagy *elvetetted*, te írod bele.

#### B/2. Kötelező teszt-riportok kapuja (TR3 — determinisztikus)

A `conventions.md` `## <sec:cv_test_reporting>` táblájában deklarált riport-artefaktumoknak ott kell lenniük **az aktuális kör mappájában**. Ezt **ne szemre nézd meg** — futtasd a kaput, a kör-mappát átadva:

```bash
python3 <platform-scripts-mappa>/report-gate-check.py \
  conventions.md specs/cycle-NN-<cycle-name> \
  --report-subdir test-report/<val-mappa>/round-NN
```

> **🔴 A kapu csak teljes körben fut (TR5/VD10).** Gyors körben szándékosan nem fut minden tesztkategória, így a teljes riport-tábla **nem is teljesíthető** — a kapu ilyenkor **kimarad**, és a `## <sec:round> N` lépés-táblájában „kihagyva — gyors kör" sorként jelenik meg. Ez nem lazítás: a PASS eleve csak teljes körből adható (VD10/1), és ott a kapu `exit 0`-ja **kötelező** feltétel. Segédkód-körben sem fut (nincs termék-változás, csak a gyors tesztek): „<status:skipped> — nincs termék-változás”.
>
> _(Korábban a kapu minden körben futott, de fix fájlnevekre — ilyenkor a gyors kör az ELŐZŐ kör bennmaradt artefaktumát találta meg, és hamis zöldet adott. A körönkénti mappa ezt megszünteti, ezért kell a körtípus szerinti szabály.)_

- **`exit 0`** → a kapu ✓ (vagy a projekt explicit nem generál riportot, vagy a vizsgált fázis nem riport-fázis — TR6). Az eredményt írd be a kör riportjába.
- **A kapu a `test-report/` layoutját is méri (TR5/c):** idegen mappa a `test-report/` alatt `exit 1` — ez nem hiányzó riport, hanem elrontott útvonal-bázis. A kapu megnevezi a mappát és az okot; töröld, és a hibás lépést futtasd újra a helyes bázissal (0/a). Fixert erre sem indítasz.
- **`exit 1`** → hiányzó vagy üres artefaktum. **A kör nem zárható PASS-ra**, de ez **nem kód-bug**, ezért **nem indítasz fixert**: a riport előállítása az `as-test-runner` dolga.
  1. Hívd újra az `as-test-runner`-t **kifejezetten a hiányzó riport(ok) előállítására**, a táblában megadott paranccsal, és kérd, hogy az artefaktumot **az aktuális kör mappájába** tegye (a konkrét útvonalat add át).
  2. Futtasd újra a kaput. Ha másodszorra is bukik → **a hurok megáll** (VD5, a 2. nem javítható eset): a hibaleírás és a konzol-üzenet: *„A(z) [artefaktum] riport két próbálkozásra sem jött létre a `<parancs>` paranccsal."*, a szkript kimenetével együtt.
- **`exit 2`** → a `conventions.md` `## <sec:cv_test_reporting>` szekciója hiányzik vagy kitöltetlen (placeholder maradt). Ez **projekt-konfigurációs hiány**, nem teszt-hiba: **STOP + humán** (a megállás ága, VD5, hibaleírással), és kérd a szekció pótlását a `00-project-setup` szerinti tartalommal (kategória / eszköz / parancs / artefaktum, vagy explicit `**<field:f_report_required>:** nem` + indoklás). Magad ne találd ki a parancsot, és **ne írd át a `conventions.md`-t** — az a 00 fázis és a felhasználó közös döntése; a hibaleírásban és a felhasználónak a `<szakasz>` helyén `test-report`-tal: <!-- INCLUDE:lang/conventions-redirect.md#parancs -->

> A kapu **minden teljes körben** fut, nem csak az utolsóban — és mivel minden kör a saját mappájába dolgozik, a bukott körök riportja is megmarad: utólag megnyitható, mi bukott el konkrétan a 2. körben. A gyors körök artefaktumai (a gyors tesztek riportja) ugyanígy megmaradnak a saját mappájukban, csak a kapu nem kéri őket számon.

> **Ami szándékosan NINCS itt (VD12):** a **komponens-README-k** és a generált dokumentáció szinkronja a `08-doc-sync` dolga (annak explicit outputja, saját DS22 kapuval). A **kódkommentek / JSDoc** elavulás-vizsgálata viszont **ide tartozik**: azt a 2. lépés `as-reviewer` ágense végzi, aki amúgy is végigolvassa a diffet. **Te magad (az orchestrátor) továbbra sem olvasod végig a módosított fájlokat** — a diff-olvasás a subagent dolga, te a jelentését értékeled.

#### C. A tesztek átnézése — `as-test-reviewer` subagent (csak a zöld teljes kör végén)

> **Mikor fut:** **csak teljes körben, és csak akkor, ha a kör minden más lépése zöld** (gyors tesztek, statikus réteg, nehéz tesztek, a DoD-, a tasks- és a riport-kapu). Gyors körben nem fut, mert ott a tesztek még változhatnak; egy bukott teljes körben sem, mert a javítás úgyis új megerősítő kört hoz. Így minden javítás után, amely tesztet érintett, a következő zöld teljes kör végén újra lefut.

1. **Indítsd az `as-test-reviewer` subagentet**, átadva neki: a kör diff-fájljának útját (`…/round-NN/review-input/review.diff` — a 2. lépés `review-diff.py`-ja írta, a keret fájljai nélkül) azzal, hogy csak a tesztfájlok részét nézze, a `specs/test-conventions.md`-t, a `spec.md`-t, a `plan.md`-t, a kör `results.json`-ját, és **a kimenet útvonalát:** `specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/test-review.md`. Ha a hurokban tesztváltozás volt (a szerződés-integritás kapu `REVIEW` ítélete), add át a kör „<sec:round_fix>” soraiból azt is, mit és miért változtatott a javítás.
2. **A határ a meglévő ellenőrzésekkel:** az `as-reviewer` két teszt-pontja (lefedik-e a tesztek az új logikát, nincs-e üres teszt-törzs) és a `test-substance-check.py` a helyén marad — az `as-test-reviewer` azt nézi, ami máshol nincs: a tesztek összevetését a `test-conventions.md`-vel, a spec-kel és a plannel.
3. **Értékeld a jelentést:** a fejléc `<field:f_review_state>`-je `<status:review_running>` → befejezetlen, a kör nem zárható le vele (mint a review-nál). A `## <status:must_fix>` szakasz tételei (`TMF-NN`) **a kört FAIL-re fordítják**: a kör táblájába kerülnek (`round-log.py close --finding`), `--failed-item`-ként a számlálóba, és a munkalistán az `as-review-fixer` javítja őket — ez egy javítási kísérlet a közös számlálón. A `<status:suggested>` / `<status:nice_to_have>` tétel (`TSG-NN` / `TNH-NN`) nem blokkol, a sorsáról a review tételeihez hasonlóan te döntesz.
4. **Ha a subagent nem futtatható:** ugyanaz a szabály, mint az `as-reviewer`-nél (platform-korlát → megállás; egyszeri hiba → egy újrapróba). Fallback a fő ágensben csak a felhasználó kérésére, a jelentés fejlécében jelölve.

<!-- INCLUDE:shared/validate-loop.md#loop-logging-limits -->

<!-- INCLUDE:shared/validate-round.md#round-close-report -->

---

<!-- INCLUDE:shared/validate-loop.md#loop-core -->

<!-- INCLUDE:shared/phase-commit.md -->

A fenti blokkban a `<FÁZIS-TAG>` értéke ebben a fázisban: **`07-validate`**. A 2. lépés (státuszírás) itt az adott lezáró ág szabálya szerinti státusz/marker-rendezést jelenti (PASS-nál `spec.md`/`plan.md`/`tasks.md` → `<status:done>` + marker le + a hibaleírások lezárása; megállásnál a hibaleírás + marker le — a tervezési dokumentumok státusza nem változik). A commit előtt **nem** kérsz megerősítést.

> **Megállási szabály (PC1):** ha a hurok lezárult (bármely ágon), de a fázis-záró commit hiányzik (VCS-es projekt, `git log -1 --oneline` nem a `cycle-NN: 07-validate` commitot mutatja; a `renumber` commit nem zárja a fázist), **STOP** — először commitolj, csak utána zárd le a fázist és add meg a következő lépést / a megállási üzenetet.
>
> **Megállási szabály (VD9-guard) — a commit ELŐTT, kötelező:** a `validation-report.md`-ben minden naplózott körnek saját fejezete van. Ellenőrizd determinisztikusan:
> ```bash
> python3 <platform-scripts-mappa>/validate-gate-check.py \
>   specs/cycle-NN-<cycle-name> --folder <val-mappa> --stage close --conventions conventions.md \
>   --require-review --require-test-review
> ```
> Ha a szkript `exit 1`-et ad (nincs `## <sec:round> N` blokk, kevesebb lezárt kör-blokk van, mint ahány kört a bukás-számláló naplózott, hiányzik egy `round-NN/` mappa, hiányzik a tesztek átnézése, vagy maradt nyitott tétel), **STOP** — a fázis kötelező outputja hiányzik vagy hiányos. Pótold a hiányzó blokko(ka)t a rendelkezésre álló bizonyítékokból (a kör-mappák artefaktumai + a számláló futásai), és csak utána commitolj. Ez PASS és megállás ágon egyaránt érvényes. *(A megállás ágán a `--require-review` és a `--require-test-review` elhagyható — ott a kör nem zöld.)*

### „Hol járunk" a megállási üzenetekben (LC2)

A user-felé tett megállási üzeneteknél (a megállás — VD5 —, és a konfigurációs STOP + humán esetek; ez a hurok **egyetlen** user-érintkezése, lásd VD7) jelezd, hol tart a hurok: a megrekedt elemet és a megállás okát, a bukás-számláló állapotára hivatkozva (`failure-counter.py … --status`):

```
<!-- INCLUDE:lang/07-validate.md#LC2-megallas-prefix -->
```

A válaszod végén kötelezően helyezz el egy közvetlen, kattintható linket a `validation-report.md`-re.

## Drift a validálásban

A validálás a terv és a spec **tartalmi** hibáját drift útján viszi végig (az önjavító hurok VD3b pontja) — a mechanikus hibát kérdés nélkül javítod. A drift menete a validálásban:

1. **A korlát:** `python3 <platform-scripts-mappa>/failure-counter.py specs/cycle-NN-<cycle-name> --folder <val-mappa> --can-open-drift` — `exit 3` → egy negyedik drift kellene, a ciklus nem konvergál: megállás (VD5), a hibaleírás okával.
2. **A drift megírása:** a következő szabad sorszámmal (`drift-check.py … --next`) a láncot nyitó fájl, `<field:f_drift_created_by>`: `07-validate` (a PR körében `pr-validate`), az indoklásban a kör bizonyítékával; a kör „<sec:round_fix>” alfejezetébe egy sor. **A PR körében itt vége:** a megállás ága jön (VD5), emberi döntésre.
3. **Megállás a jóváhagyásig:** a felhasználó elé teszed a driftet (mi változik, miért, van-e `DoD`-gyengítés), és megvárod a döntését. A `[validate-loop]` marker marad. Elvetésnél a drift `<status:drift_rejected>` lesz, és a hurok a megmaradt tételekkel megy tovább, vagy — ha a hiba csak a drifttel oldható meg — megáll (VD5).
4. **A beépítés sorban:** spec → plan → tasks; minden rész a felhasználó jóváhagyása után, és minden beépítés után `drift-check.py specs/cycle-NN-<cycle-name> --stage after-apply`.
5. **A drift taskjai:** a `tasks.md` `## drift-NN` szekcióját az `as-implement-fixer` végzi — a bemenete a drift-szekció taskjai (lásd a 06 Fix-módját); a `06`-ra nem mész vissza.
6. **A számláló újraindul:** `failure-counter.py specs/cycle-NN-<cycle-name> --folder <val-mappa> --result DRIFT --drift drift-NN --timestamp "<ÉÉÉÉ-HH-NN ÓÓ:PP>"`, és **teljes kör** jön, a sikeres validálásig.

Megszakadás után az indulási drift-kapu a te driftedet sorolja (`exit 1`): ez nem megállás — `<status:drift_pending>` állapotban a jóváhagyásra kérdezel rá, `<status:drift_approved>` állapotban kérdés nélkül befejezed a beépítést.

<!-- INCLUDE:shared/drift.md#drift-rules -->

---

## Státusz kezelés

> **A PASS automatikus, mert determinisztikus ellenőrzéseken alapul (tesztek + a `validate_scan` pluginjai + DoD). Felhasználói megerősítés NEM szükséges — ne kérj megerősítést a `<status:done>` státuszra váltás előtt. Az eredmény utólag is ellenőrizhető a `validation-report.md`-ben (VD9: körönként egy fejezet, a lépés-táblával és a „<sec:round_findings>” táblával).**

### PASS

Minden teszt átment (bizonyítékkal — TR1/TR2), a DoD minden pontja teljesül (a cikluson kívüli pontokon kívül), minden task `[x]`, a `validate_scan` minden pluginja `PASS` vagy `SKIPPED` (a `SKIPPED` okát és a bekötött példány hiányát a riport kimondja; a Felhasználó döntésével — `on_fatal: ask` után — kihagyott példányt egy `⚠` sor), az `after_validate` pont nem állt meg, **a teszt-riport kapu (TR3) `exit 0`**, **a kódreview és a tesztek átnézése lefutott, és a kör „<sec:round_findings>” táblájában nincs nyitott `<status:must_fix>` (RV1)**, és a két kapu (VD3a) tiszta volt minden javítás után.

> **🔴 A PASS forrása kizárólag teljes kör lehet (VD10/1).** Ha az utolsó kör **gyors** volt (csak gyors tesztek futottak), a fenti feltételek egy része nem is mérhető — ilyenkor **nincs PASS**: indíts egy teljes megerősítő kört, és annak az eredményéből dönts. Ellenőrzés: a lezárandó `## <sec:round> N` blokk fejlécében `— <status:round_type_full>` áll, és a lépés-táblában szerepel a nehéz teszt, a `validate_scan` pont **és a lefutott kódreview**. **Kivétel a segédkód-kör** (a belépő `PRODUCT-CHANGE: no` + `QUICK-CATEGORY: yes` sora után): a zöld segédkód-kör PASS — a fejlécben `— <status:round_type_support>`, a lépés-táblában a gyors tesztek és a kihagyott lépések sorai; a záró kapu újramér, és ha közben termék-változás jött, a segédkód-kör nem érvényes.

Teendők:
1. **Zárd le a kör `## <sec:round> N` blokkját** a `validation-report.md`-ben az **5. lépés** szerint (ha a blokk nem létezik — mert a 0/b kimaradt —, **most pótold**, a kör bizonyítékaiból), és frissítsd a fejlécet + az `## <sec:closing_summary>` szekciót (VD9), majd naplózz: `failure-counter.py ... --result PASS --round-type teljes --timestamp "..."` (segédkód-körben `--round-type support`) (`--failed-item` nélkül). Ez zárja le a validálást a számlálóban.
2. **Zárd le a hibaleírásokat:** ha a `test-report/<val-mappa>/` alatt van nem lezárt `failed-validation-NN.md`, ez a zöld teljes kör a bizonyíték, hogy a leírt hibák megszűntek — a lezárást a szkript írja:
   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN-<cycle-name> \
     --folder <val-mappa> --round N --timestamp "2026-08-10 11:40"
   ```
   Csak ennek a mappának a leírásait zárja; egy másik ellenőrzés (a PR köre, a dev-teszt) leírását annak a következő zöld futása zárja.
3. **Vedd le a `[validate-loop]` markert** (ha a hurok futott): a `tasks.md` státusza `<status:done>`-re vált — marker nélkül. Frissítsd a `plan.md` és `spec.md` státuszát is `<status:done>`-re. A körök munkalistái a kör-mappákban maradnak (nyoma marad, mi javult a hurokban).
3.b **Az `after_validate` pont** (lásd „A validálás vége — az `after_validate` pont”): `plugin-run.py --point after_validate --round-dir <a zöld teljes kör mappája>` — `exit 0` → tovább; `exit 2` → **nincs PASS**: a megállás ága (VD5), a pont már lefutott.
4. **Egyetlen lezáró commit** (a hurok alatt nem volt köztes commit — VD8), a *Fázis-záró commit* szekció eljárása szerint — **kötelező**: a záró üzenet `phase-commit.py --phase 07` hívása végzi (nem alapértelmezett kör-mappánál `--folder <val-mappa>`). A script **először a záró kaput futtatja** (`validate-gate-check.py … --stage close`): piros kapuval nem commitol — a kört a lépései szerint kell lefuttatni, nem kézzel lezárni. Utána a ciklus mappáját és a hurok javításai által **módosított** követett fájlokat viszi (`git add -u`); a javítás által **létrehozott** új fájlt (teszt, segéd) név szerint add meg: `--add <fájl>` (a körök munkalistái megnevezik). A javítások nélküli commitban a validált és a commitolt kód eltérne.
<!-- INCLUDE:lang/07-validate.md#zaro-uzenet -->
   > **Helyezd el a `validation-report.md` közvetlen, kattintható linkjét** — a fázis saját mondatában, a `phase-commit.py` kimenete **előtt**: a script kimenete a válasz vége, utána semmi.

<!-- INCLUDE:shared/validate-loop.md#loop-fail-escalation -->