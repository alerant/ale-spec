---
phase: 07
name: as-validate
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md státusz: <status:ready_for_validate>"
output:
  - "specs/cycle-NN-<name>/test-report/validate/validation-report.md — a validálási riport (legfeljebb két kör: lépés-tábla, Megállapítások, DoD); a PR körében a hívó által megadott pr-validate/ alatt"
  - "specs/cycle-NN-<name>/test-report/validate/round-NN/code-review.md — a kör review-ja (Must fix / Suggested / Nice to have)"
  - "specs/cycle-NN-<name>/test-report/validate/training-accept.json — a gyakorló elfogadás, ha a körkorlát után nyitott tétel maradt"
  - "specs/cycle-NN-<name>/test-report/validate/failure-counter.json — a futás-napló (gépi fájl, a failure-counter.py írja)"
  - "specs/cycle-NN-<name>/test-report/validate/failed-validation-NN.md — hibaleírás, ha a validálás nem javítható okból megállt"
  - "specs/cycle-NN-<name>/test-report/validate/round-NN/ — a conventions.md `## <sec:cv_test_reporting>` táblája szerint kötelező riport-artefaktumok (TR3 kapu)"
  - "PASS (vagy gyakorló elfogadás) esetén: spec.md / plan.md / tasks.md státusz: <status:done>"
prev: as-implement
next: as-doc-sync
subagents:
  - "agents/as-test-runner.md"
  - "agents/as-reviewer.md"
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
  - "scripts/report-gate-check.py — TR3 riport-kapu"
  - "scripts/failure-counter.py — futás-napló"
  - "scripts/failed-validation.py — a hibaleírás sorszáma és lezárása"
  - "scripts/drift-check.py — a függő drift kapuja"
  - "scripts/write-scope-check.py — az írás-hatókör kapu a javítás körül (VD3a)"
  - "scripts/contract-guard.py — a szerződés-integritás kapu a javítás után (VD3a)"
  - "scripts/training-accept.py — a gyakorló elfogadás a körkorlát után"
  - "scripts/training-round.py — a gyakorló validálás kör-futtatója (run · close · fix-begin · fix-end · accept)"
shared:
  - "shared/training-stop-accept.md"
  - "shared/targeted-reading.md"
  - "shared/review-checklist.md"
  - "shared/input-from-prev.md"
  - "shared/phase-commit.md"
  - "shared/validate-round.md"
  - "shared/validate-steps.md"
  - "shared/subagent-missing.md"
  - "shared/drift.md"
  - "shared/file-writes.md"
  - "shared/list-format.md"
  - "shared/training-validate-loop.md"
---
# 07 — Validálás és kódreview (gyakorló változat: legfeljebb két kör, egy javítással)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

<!-- INCLUDE:shared/file-writes.md -->

<!-- INCLUDE:shared/drift.md#drift-gate -->

---

> **Gyakorló változat.** Ez a keret gyakorló telepítése (`--training-mode`): a validálás percek alatt lefut, és közben mindent megmutat — tesztek, Sonar és a többi plugin, kódreview, önjavítás, artefaktumok, Testmo —, de **legfeljebb két kört** fut, és a második után nyitott tétellel is továbbmegy (gyakorló elfogadás). Éles projektben nem használható: a ciklus fájljainak elején ezt piros figyelmeztetés jelzi.

Spec driven development-ben fejlesztünk szoftvert. A fejlesztés ciklusokra van bontva. Minden ciklus egy önállóan lefejleszthető, önállóan tesztelhető részegysége a teljes implementációnak.

Ez a folyamat **7. fázisa (0–9)**: 0-init · 1-ciklusok · 2-spec · 3-plan · 4-tasks · 5-analyze · 6-implement · **7-validate (tesztek + review) ←** · 8-doc-sync · 9-merge.

---


<!-- INCLUDE:shared/list-format.md -->

## Gyakorló mód — az eltérések a teljes validálástól

| Mi | Gyakorló módban |
|---|---|
| A körök száma | **legfeljebb kettő**: az 1. teljes, a 2. az egyetlen javítás utáni gyors kör; megerősítő teljes kör nincs (lásd „A gyakorló validálás”) |
| A kör lépései | a `training-round.py run` **egyetlen hívása**: gyors tesztek → a `validate_scan` pont → a review diffje → nehéz tesztek (**minden körben**, bukott gyors lépés után is) → DoD-, teszt-tartalmi és riport-kapu (TR3); utána **egy** `as-reviewer`, és a `training-round.py close` |
| Kihagyva | **3/b. próba-telepítés** és **3/c. dev deploy** — a lépés-táblában `kihagyva — gyakorló mód` sorral (a script írja); **a tesztek átnézése** (`as-test-reviewer`) nem fut |
| Bukás | **egy javítás**: csak a `<status:must_fix>` tételekre, könnyű javítóval és a két kapuval (VD3a); a 2. kör után a nyitott tételek **gyakorló elfogadással** maradnak, és a ciklus továbbmegy; megállás csak nem javítható okból (környezet, konfiguráció) |
| A beemelt közös szöveg | ahol megerősítő kört, három javítási kísérletet, `<status:suggested>`-javítást, driftet vagy olyan script-hívást említ, amelyet a `training-round.py` végez, az gyakorló módban **nem** érvényes — ez a tábla és „A gyakorló validálás” az erősebb |

## Bemenet

A prompt bemenete a ciklus mappája (pl. `specs/cycle-NN-<cycle-name>`).

A hívó két paramétert adhat meg: `kör-mappa: pr-validate` (a PR köre) vagy `kör-mappa: dev-test` (a PR nélküli ciklusvég, a dev-teszt bukása után) — megadás nélkül **mindig** `validate`; és `javíthat: nem` — ekkor nincs javító hurok: a bukott 1. kör után a megállás ága jön.

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** ha a felhasználó megadott ciklust/fájlt — vagy gépi futtatásban az adapter adta át (`input: @specs/…`) —, azt használd, és ne kérdezz vissza megerősítésért; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz.

0.a **Újravalidálás egy hibaleírás bedolgozása után.** Ha a bemenet egy hibaleírást nevez (`input: …/test-report/<dev-test|validate>/failed-validation-NN.md`), **gépiesen ellenőrizd**, hogy bedolgozott állapotú-e:

   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py list specs/cycle-NN-<cycle-name> --folder <dev-test|validate> --status incorporated
   ```

   - a megnevezett leírás a listában van → rendben;
   - nincs a listában → **STOP**, és kérdezd meg: a bedolgozás nem fejeződött be, vagy a leírás már lezárult.
   - **A nyom:** az első `training-round.py run` kapja meg a `--revalidation <mappa>/failed-validation-NN.md` kapcsolót.

1. **`conventions.md` létezés-ellenőrzés:** olvasd be a projekt gyökerében a `conventions.md`-t. Ha nem létezik, STOP — térjenek vissza a `00` fázishoz.

2. **Munkafa-ellenőrzés (csak VCS esetén):** futtasd `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> **A PR körében (`round-folder: pr-validate`) a merge-ág verzió-léptetése várhatóan commitálatlan** (`VERSION`, a projekt szinkron-parancsának fájljai, `version-bump.json`): ne listázd és ne kérdezz.

3. **Előfeltétel-kapu — szkripttel:**

   ```bash
   python3 <platform-scripts-mappa>/validate-gate-check.py \
     specs/cycle-NN-<cycle-name> --stage start --folder <val-mappa>
   ```

   - **`exit 0`** → mehet a validálás.
   - **`exit 1`** → a kiírt ✗ pontok szerint: a `tasks.md` nem `<status:ready_for_validate>` → vissza a `06`-ra; a `plan.md` / `spec.md` státusza nem elfogadható → jelezd; egy `${…}` változó sehol nincs beállítva → **a kör előtt állj meg**, és nevezd meg a változót (`.alespec-secrets/<fájl>` vagy env var); a ciklus diffje a telepítést érinti, de a terv nem mondja ki → kört nem nyitsz, a felhasználó dönt (gyakorló módban drift nem indul).
   - A `·` sorok INFO-k.
   - **A `PRODUCT-CHANGE` és a `QUICK-CATEGORY` sor:** `no` + `yes` → **segédkód-kör** (`training-round.py run --type support`, csak a gyors tesztek, utána `training-round.py close`; zöld → PASS, piros → a megállás ága); minden más esetben a teljes kör.

4. **Szelektor-kapu (TB2) — a kör ELEJÉN:**

   ```bash
   python3 <platform-scripts-mappa>/test-substance-check.py \
     specs/cycle-NN-<cycle-name> --selectors-only
   ```

   `exit 1` → javítsd a `tasks.md` parancsát a tényleges teszt-névre (mechanikus javítás), **vagy** — ha a teszt nem készült el — vissza a `06`-ra.

5. **Futtathatósági kapu (PH2) — a kör ELŐTT:**

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py \
     specs/cycle-NN-<cycle-name>/plan.md --lint
   ```

   `exit 1` → a kiírt cellában nem parancs áll: javítsd a cellát (csak a parancs marad), és futtasd újra. `✗ PS1` → a kör nem indul: hibaleírás `06`-tal.

---

## Feladatod

Ellenőrizd, hogy a ciklus implementációja teljes, helyes **és review-n átment** — **legfeljebb két körben**. A validálás **négy** forrás alapján történik:

1. **`spec.md` — <sec:definition_of_done>**: minden pont teljesül-e?
2. **`plan.md` — <sec:testing_strategy>**: minden előírt teszt lefut-e és átmegy-e?
3. **`tasks.md`**: minden task `[x]` státuszban van-e?
4. **`as-reviewer` subagent — kódreview (RV1)**: maradt-e nyitott `<status:must_fix>` tétel a ciklus diffjében?

**Szereped PASS-ig determinisztikus ellenőrző, FAIL esetén orchestrátor** — a gyakorló hurok szerint: zöld kör → `PASS`; bukott kör → javító ágens(ek), a két kapu, új gyors kör; a 2. kör után gyakorló elfogadás. A javítást nem te végzed, hanem az `as-implement-fixer` és az `as-review-fixer`. Lásd „A gyakorló validálás”.

## A hívó skill paraméterei

Az alábbi közös szakaszok a kör mappájára, a terv fájljára, a tesztek forrására és a PASS státusz-írására hivatkoznak — ennek a táblának az értéke érvényes.

| Paraméter | Értéke ebben a skillben |
|---|---|
| a kör mappája (`<val-mappa>`) — a hívótól | `validate` (alapérték); `pr-validate` **csak**, ha a hívó kifejezetten megadja; `dev-test` **csak** a PR nélküli ciklusvég hívására: ilyenkor a kör a dev-teszt bukásának bizonyítékából indul (`test-report/dev-test/` `results.json`-jának bukott tételei, `DT-NN` azonosítóval, `<status:must_fix>` tételként) — a gyakorló hurok ezeket is javítja; a PASS státusz-írása elmarad (a ciklus már `<status:done>`) |
| javíthat-e | **igen** (alapérték) — a gyakorló validálás szerint, egy javítás; `javíthat: nem` mellett nincs javítás |
| a terv fájlja (`<terv-fájl>`) | `plan.md` |
| a tesztek forrása | a `plan.md` gépi futtatási táblája (`run-tests.py`) |
| a hibaleírás fogadó fázisai | `06` (kód) · `08` (generált dokumentáció) · `nincs — ember dönt` (spec / `DoD` szintű döntés, környezeti hiba) |
| a PASS státusz-írása | `spec.md` / `plan.md` / `tasks.md` → `<status:done>` |
| DoD-kapu (`dod-check.py`) és `as-test-reviewer` | DoD-kapu: igen · `as-test-reviewer`: **nem** (gyakorló mód) |
| a próba-telepítés és a dev deploy | **nem fut** (gyakorló mód) |

## Megszakadt futás

Ha a riport utolsó köre még `folyamatban` áll (a futás megszakadt): zárd le `round-log.py close <riport> --result INTERRUPTED --timestamp "<ÉÉÉÉ-HH-NN ÓÓ:PP>"`-vel, és a következő kört a `training-round.py run` indítja (`--type full`, ha még nem volt javítás, különben `--type quick`).

---

## Kontextus betöltési szabályok

> **🔴 Alapelv (VD11/b): ha van rá szkript, ne olvass fájlt.** A nyers teszt-log, a pluginok riportjai és a `git diff` **soha ne kerüljön a fő kontextusba**.

- Olvasd be a `spec.md` <sec:definition_of_done> szekciót.
- **A `plan.md`-t NE olvasd be a fő kontextusba (VD11)** — célzott `grep` igen.
- Olvasd be a `tasks.md`-t.
- **A kör review-ját (`round-01/code-review.md`) csak akkor olvasd be, ha lefutott** — és akkor is csak a tételek azonosítóját és első mondatát.
- **Olvasd be a `validate-input-from-prev.md`-t, ha létezik**, és a releváns tételeket vedd figyelembe a review hívásában; minden `[ ]` tételt zárj le (`→ figyelembe vettem: …` / `→ elvetve: …`).

<!-- INCLUDE:shared/subagent-missing.md -->

<!-- INCLUDE:shared/input-from-prev.md -->

---

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

<!-- INCLUDE:shared/training-validate-loop.md -->

---

## Megállás — csak nem javítható okból, hibaleírással

Környezeti hiba, hiányzó konfiguráció vagy `javíthat: nem` melletti bukás esetén a validálás megáll. **A validálás nem állít státuszt a tervezési dokumentumokon.**

**A fogadó fázis** (a hibaleírás `<field:f_fv_phase>` mezője, indoklással): a kód hibás → `06`; a generált dokumentáció → `08`; spec / `DoD` szintű döntés, környezeti hiba, egy másik ciklus regressziója → `nincs — ember dönt`.

**Teendő, sorban:**
1. **A riport végállapota:** `round-log.py close` a kör eredményével (FAIL) és a `--final "FAIL (megállt)"` kapcsolóval (ha a kör már le van zárva: `round-log.py final … --final "FAIL (megállt)"`).
2. **A naplózás:** `failure-counter.py specs/<ciklus> --folder <val-mappa> --result STOP --timestamp "<ÉÉÉÉ-HH-NN ÓÓ:PP>" --details "<a megállás oka>"` (környezeti hibánál előtte egy `--result ENV` hívás).
3. **A hibaleírás:** a következő szabad sorszám:

   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py next specs/cycle-NN-<cycle-name> --folder <val-mappa>
   ```

   A kimenet `path:` sora a fájl útvonala. A szöveg a ciklust nem ismerő olvasónak szól: teljes mondatok, `fájl:sor`, a bizonyíték fájljára mutató relatív link, szabálykód nélkül; a *Miért állt meg* szakasz kimondja a nem javítható okot. Utána a kapu: `python3 <platform-scripts-mappa>/failed-validation.py check <a leírás útvonala>`. A sablon:

   ```md
   <!-- INCLUDE:lang/07-validate.md#failed-validation-sablon -->
   ```

**A lezárás kérdése — a 3. lépés után:**

<!-- INCLUDE:shared/training-stop-accept.md -->

**Igen esetén a 4–6. lépés így megy:** a 4. lépés változatlan; előtte a státuszok: a `spec.md`, a `plan.md` és a `tasks.md` → `<status:done>` (a `dev-test` kör-mappában elmarad); az 5. lépés commitja a PASS útja — `phase-commit.py --phase 07` (nem alapértelmezett kör-mappánál `--folder <val-mappa>`), `--result stop` nélkül: a záró kapu a rekorddal átenged; a 6. lépés helyett a PASS záró üzenete, egy mondattal a megállásról és a hibaleírás linkjével.

4. **Az `after_validate` pont a megállás ágán:** `plugin-run.py --point after_validate --stopped --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN` — egyszer, a lezáró commit előtt.
5. **Egyetlen lezáró commit — kötelező**, a hibaleírással és a kör bizonyítékaival, a lenti üzenet `phase-commit.py --result stop` hívásával.
6. **A megállás jelzése a felhasználónak**, ezzel a fejléccel: `[VALIDATE · <a megállás oka> · gyakorló mód]`, a lenti üzenet szerint:
<!-- INCLUDE:lang/07-validate.md#megallas-folytatas-uzenet -->

---

<!-- INCLUDE:shared/phase-commit.md -->

A fenti blokkban a `<FÁZIS-TAG>` értéke ebben a fázisban: **`07-validate`**. A 2. lépés (státuszírás) PASS-nál a `spec.md`/`plan.md`/`tasks.md` → `<status:done>` és a hibaleírások lezárása; megállásnál a hibaleírás — a tervezési dokumentumok státusza nem változik. A commit előtt **nem** kérsz megerősítést.

> **Megállási szabály (PC1):** ha a kör lezárult, de a fázis-záró commit hiányzik (`git log -1 --oneline` nem a `cycle-NN: 07-validate` commitot mutatja), **STOP** — először commitolj.
>
> **Megállási szabály (VD9-guard) — a commit ELŐTT, kötelező:**
> ```bash
> python3 <platform-scripts-mappa>/validate-gate-check.py \
>   specs/cycle-NN-<cycle-name> --folder <val-mappa> --stage close --conventions conventions.md \
>   --require-review
> ```
> `exit 1` → **STOP**, pótold a hiányzó kör-blokkot a bizonyítékokból, és csak utána commitolj. *(A megállás ágán a `--require-review` elhagyható.)*

---

## Státusz kezelés

> **A PASS automatikus, mert determinisztikus ellenőrzéseken alapul.** Felhasználói megerősítés NEM szükséges.

### PASS

Egy zöld kör (teljes, gyors vagy segédkód-kör) — minden teszt átment (bizonyítékkal — TR1/TR2), a DoD minden pontja teljesül (kivéve a `[cikluson kívül: <ki ellenőrzi>]` jelölésű pontokat: azokhoz a `dod-check.py` nem kér bizonyítékot), minden task `[x]`, a `validate_scan` minden pluginja `PASS` vagy `SKIPPED` (az `on_fatal: ask` utáni, a Felhasználó döntésével kihagyott példány `⚠` sorral), a teszt-riport kapu (TR3) `exit 0`, a `test-substance-check.py` `exit 0`, és **a kódreview lefutott, nyitott `<status:must_fix>` nélkül (RV1)** —, **vagy a gyakorló elfogadás** a körkorlát után (`training-round.py accept`: a rekordja nélkül a záró kapu nem enged át).

Teendők:
1. **A kör lezárva:** a `training-round.py close` zárja (zöld kör — a riport, a futás-napló és gyors kör után a gyakorló rekord kész), vagy a `training-round.py accept` (a gyakorló elfogadás).
2. **Zárd le a hibaleírásokat** (ha a `test-report/<val-mappa>/` alatt van nem lezárt `failed-validation-NN.md`):
   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN-<cycle-name> \
     --folder <val-mappa> --round N --timestamp "2026-08-10 11:40"
   ```
3. **A státuszok:** a `spec.md`, a `plan.md` és a `tasks.md` → `<status:done>` (a `dev-test` kör-mappában elmarad).
3.b **Az `after_validate` pont:** `plugin-run.py --point after_validate --round-dir <a kör mappája>` — `exit 0` → tovább; `exit 2` → **nincs PASS**: a megállás ága.
4. **Egyetlen lezáró commit — kötelező**: a záró üzenet `phase-commit.py --phase 07` hívása végzi (nem alapértelmezett kör-mappánál `--folder <val-mappa>`). A script előbb a záró kaput futtatja.
<!-- INCLUDE:lang/07-validate.md#zaro-uzenet -->
   > **Helyezd el a `validation-report.md` közvetlen, kattintható linkjét** — a fázis saját mondatában, a `phase-commit.py` kimenete **előtt**.
