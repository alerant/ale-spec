---
phase: 07
name: as-validate
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md státusz: <status:ready_for_validate>"
output:
  - "specs/cycle-NN-<name>/test-report/validate/validation-report.md — a validálási riport (legfeljebb három kör: lépés-tábla, Megállapítások, DoD); a PR körében a hívó által megadott pr-validate/ alatt"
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
shared:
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
# 07 — Validálás és kódreview (gyakorló változat: legfeljebb három kör, rövid javító hurokkal)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

<!-- INCLUDE:shared/file-writes.md -->

<!-- INCLUDE:shared/drift.md#drift-gate -->

---

> **Gyakorló változat.** Ez a keret gyakorló telepítése (`--training-mode`): a validálás percek alatt lefut, és közben mindent megmutat — tesztek, Sonar és a többi plugin, kódreview, önjavítás, artefaktumok, Testmo —, de **legfeljebb három kört** fut, és a harmadik után nyitott tétellel is továbbmegy (gyakorló elfogadás). Éles projektben nem használható: a ciklus fájljainak elején ezt piros figyelmeztetés jelzi.

Spec driven development-ben fejlesztünk szoftvert. A fejlesztés ciklusokra van bontva. Minden ciklus egy önállóan lefejleszthető, önállóan tesztelhető részegysége a teljes implementációnak.

Ez a folyamat **7. fázisa (0–9)**: 0-init · 1-ciklusok · 2-spec · 3-plan · 4-tasks · 5-analyze · 6-implement · **7-validate (tesztek + review) ←** · 8-doc-sync · 9-merge.

---


<!-- INCLUDE:shared/list-format.md -->

## Gyakorló mód — az eltérések a teljes validálástól

| Mi | Gyakorló módban |
|---|---|
| A körök száma | **legfeljebb három**: az 1. teljes, a 2. és a 3. egy-egy javítás utáni gyors kör; megerősítő teljes kör nincs (lásd „A gyakorló javító hurok”) |
| A kör lépései | 1. gyors tesztek → 2. a `validate_scan` pont + **egy** `as-reviewer` → 3. nehéz tesztek (a terv gépi táblájának **minden** `<status:phase_validate>` kategóriája) → 3/d. a `08` kapuinak jelzése → 4. DoD-, tasks- és riport-kapu (TR3) + `test-substance-check.py` |
| Kihagyva | **3/b. próba-telepítés** és **3/c. dev deploy** — a lépés-táblában `kihagyva — gyakorló mód` sorral (lásd lent); **a tesztek átnézése** (`as-test-reviewer`) nem fut |
| Bukás | **rövid javító hurok**: legfeljebb két javítás, csak a `<status:must_fix>` tételekre, a két kapuval (VD3a); a 3. kör után a nyitott tételek **gyakorló elfogadással** maradnak, és a ciklus továbbmegy; megállás csak nem javítható okból (környezet, konfiguráció) |
| A beemelt közös szöveg | ahol megerősítő kört, három javítási kísérletet, `<status:suggested>`-javítást vagy driftet említ, az gyakorló módban **nem** érvényes — ez a tábla és „A gyakorló javító hurok” az erősebb |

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
   - **A nyom:** a kör megnyitásakor a `round-log.py open` kapja meg a `--revalidation <mappa>/failed-validation-NN.md` kapcsolót.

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
   - **A `PRODUCT-CHANGE` és a `QUICK-CATEGORY` sor:** `no` + `yes` → **segédkód-kör** (`round-log.py open --type support`, csak a gyors tesztek; zöld → PASS, piros → a megállás ága); minden más esetben a teljes kör.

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

Ellenőrizd, hogy a ciklus implementációja teljes, helyes **és review-n átment** — **legfeljebb három körben**. A validálás **négy** forrás alapján történik:

1. **`spec.md` — <sec:definition_of_done>**: minden pont teljesül-e?
2. **`plan.md` — <sec:testing_strategy>**: minden előírt teszt lefut-e és átmegy-e?
3. **`tasks.md`**: minden task `[x]` státuszban van-e?
4. **`as-reviewer` subagent — kódreview (RV1)**: maradt-e nyitott `<status:must_fix>` tétel a ciklus diffjében?

**Szereped PASS-ig determinisztikus ellenőrző, FAIL esetén orchestrátor** — a gyakorló hurok szerint: zöld kör → `PASS`; bukott kör → javító ágens(ek), a két kapu, új gyors kör; a 3. kör után gyakorló elfogadás. A javítást nem te végzed, hanem az `as-implement-fixer` és az `as-review-fixer`. Lásd „A gyakorló javító hurok”.

## A hívó skill paraméterei

Az alábbi közös szakaszok a kör mappájára, a terv fájljára, a tesztek forrására és a PASS státusz-írására hivatkoznak — ennek a táblának az értéke érvényes.

| Paraméter | Értéke ebben a skillben |
|---|---|
| a kör mappája (`<val-mappa>`) — a hívótól | `validate` (alapérték); `pr-validate` **csak**, ha a hívó kifejezetten megadja; `dev-test` **csak** a PR nélküli ciklusvég hívására: ilyenkor a kör a dev-teszt bukásának bizonyítékából indul (`test-report/dev-test/` `results.json`-jának bukott tételei, `DT-NN` azonosítóval, `<status:must_fix>` tételként) — a gyakorló hurok ezeket is javítja; a PASS státusz-írása elmarad (a ciklus már `<status:done>`) |
| javíthat-e | **igen** (alapérték) — a gyakorló hurok szerint, legfeljebb két javítás; `javíthat: nem` mellett nincs javítás |
| a terv fájlja (`<terv-fájl>`) | `plan.md` |
| a tesztek forrása | a `plan.md` gépi futtatási táblája (`run-tests.py`) |
| a hibaleírás fogadó fázisai | `06` (kód) · `08` (generált dokumentáció) · `nincs — ember dönt` (spec / `DoD` szintű döntés, környezeti hiba) |
| a PASS státusz-írása | `spec.md` / `plan.md` / `tasks.md` → `<status:done>` |
| DoD-kapu (`dod-check.py`) és `as-test-reviewer` | DoD-kapu: igen · `as-test-reviewer`: **nem** (gyakorló mód) |
| a próba-telepítés és a dev deploy | **nem fut** (gyakorló mód) |

<!-- INCLUDE:shared/validate-round.md#round-interrupted -->

---

## Kontextus betöltési szabályok

> **🔴 Alapelv (VD11/b): ha van rá szkript, ne olvass fájlt.** A nyers teszt-log, a pluginok riportjai és a `git diff` **soha ne kerüljön a fő kontextusba**.

- Olvasd be a `spec.md` <sec:definition_of_done> szekciót.
- **A `plan.md`-t NE olvasd be a fő kontextusba (VD11)** — célzott `grep` igen.
- Olvasd be a `tasks.md`-t.
- **A kör review-ját (`round-01/code-review.md`) csak akkor olvasd be, ha lefutott** — és akkor is csak a tételek azonosítóját és első mondatát.
- **Olvasd be a `validate-input-from-prev.md`-t, ha létezik**, és a releváns tételeket add át az `as-test-runner`-nek; minden `[ ]` tételt zárj le (`→ figyelembe vettem: …` / `→ elvetve: …`).

<!-- INCLUDE:shared/subagent-missing.md -->

<!-- INCLUDE:shared/input-from-prev.md -->

---

<!-- INCLUDE:shared/validate-round.md#round-types-open -->

<!-- INCLUDE:shared/validate-steps.md -->

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

### 3/b és 3/c gyakorló módban — kihagyva

A próba-telepítés és a dev deploy gyakorló módban **nem fut** (a `run-tests.py --sandbox` és `--dev-deploy` hívás elmarad, a fenti 3/b és 3/c leírása ebben a skillben nem érvényes). A kör lépés-táblájába mindkettő a kihagyás okával kerül, a kategória-felmentés alakjában, hogy a kör-lefedettség kapuja (RUN1) is lássa:

```bash
python3 <platform-scripts-mappa>/round-log.py step \
  specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/validation-report.md \
  --skip-category "sandbox|kihagyva — gyakorló mód" \
  --skip-category "dev-deploy|kihagyva — gyakorló mód"
```

A `package-smoke` sor gyakorló módban is fut — a telepítést érintő ciklus `nem` döntésénél (a terv **<field:f_deploy_trial>** mezője) ugyanúgy kimarad, mint a teljes változatban (a 3. lépés leírása szerint), és a felmentő sora ugyanaz: `--skip-category "package-smoke|a terv döntése: <field:f_deploy_trial>: nem — <indok>"`.

### 4. DoD, tasks és riport-kapu ellenőrzések

#### A. <sec:definition_of_done> ellenőrzése — **előbb szkripttel** (`dod-check.py`)

```bash
python3 <platform-scripts-mappa>/dod-check.py \
  specs/cycle-NN-<cycle-name> \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN --apply
```

- **`exit 0`** → minden DoD-pont bizonyítottan ✓ (a `--apply` ki is pipálta őket);
- **`exit 1`** → van ✗ — a kiírt `DoD-NN` azonosítók a kör bukott tételei;
- **`exit 3`** → van `?` — **csak ezekhez** kell a saját ítéleted (✓/✗ egy mondatos indoklással);
- **`exit 2`** → a DoD-pontoknak nincs `DoD-NN` azonosítójuk → pótold őket a `spec.md`-ben (sorfolytonosan), és futtasd újra.

**A pontokra mindig a `DoD-NN` azonosítójukkal hivatkozz** (DI1).

#### A/2 + B. A többi kapu egyetlen hívásban (`validate-gate-check.py`)

```bash
python3 <platform-scripts-mappa>/validate-gate-check.py \
  specs/cycle-NN-<cycle-name> --folder <val-mappa> --stage close --conventions conventions.md [--require-review]
```

- **`exit 0`** → minden vizsgált kapu rendben;
- **`exit 1`** → a kiírt ✗ pontok a kör bukott tételei (nyitott task, nyitott DoD-pipa, `CK1`, `RED1`, `RUN1`, `SK1`, `RL1`, `RL2`); egy nyitott `input-from-prev` tételt zárj le indoklással; hiányzó kör-blokk → `round-log.py`.
- **`exit 2`** → nem létező ciklusmappa.

A `--require-review` a **PASS előtti** futtatáshoz kell: a review-nak léteznie kell, és nyitott `<status:must_fix>` nem maradhat. A `--require-test-review` gyakorló módban **nem** kell.

> **🔴 Bizonyítékot nem írsz át (VD3).** Egy bukott kapu javítása soha nem a napló, a teszt, a `DoD` vagy egy finding átírása — a bukott tételt a javító ágens javítja a kódban, vagy a gyakorló elfogadás viszi tovább nyitottként.

**Teszt-tartalom kapu (TB1):**

```bash
python3 <platform-scripts-mappa>/test-substance-check.py specs/cycle-NN-<cycle-name>
```

`exit 1` → a kör **FAIL** (teszt-hiba) — a tétel a javító hurokba kerül (`as-implement-fixer`).

#### B/2. Kötelező teszt-riportok kapuja (TR3)

```bash
python3 <platform-scripts-mappa>/report-gate-check.py \
  conventions.md specs/cycle-NN-<cycle-name> \
  --report-subdir test-report/<val-mappa>/round-NN
```

- **`exit 0`** → a kapu ✓; írd be a kör riportjába.
- **`exit 1`** → hiányzó vagy üres artefaktum: hívd újra **egyszer** az `as-test-runner`-t a hiányzó riport előállítására (a kör mappájába), és futtasd újra a kaput; másodszori bukás → a kör `FAIL`, a tétel a javító hurokba kerül.
- **`exit 2`** → a `conventions.md` `## <sec:cv_test_reporting>` szekciója hiányzik vagy kitöltetlen: **STOP + humán**, hibaleírással; a `<szakasz>` helyén `test-report`-tal: <!-- INCLUDE:lang/conventions-redirect.md#parancs -->

#### C. A tesztek átnézése — gyakorló módban nem fut

Az `as-test-reviewer` gyakorló módban kimarad; a lépés-táblába egy sor: `kihagyva — gyakorló mód`. A tesztek tartalmát a kódreview két teszt-pontja és a `test-substance-check.py` méri.

### Naplózás — a futás-napló (`failure-counter.py`)

Minden kör végén **egyetlen** `failure-counter.py` hívás naplózza az eredményt — a bejegyzést és a számlálót ne kézzel írd. A `--timestamp` értéke konkrét string (`YYYY-MM-DD HH:MM`, egy külön `date '+%Y-%m-%d %H:%M'` hívásból; parancs-behelyettesítés nélkül). Gyakorló módban **mindig** `--max-fixes 2`.

```bash
# bukott kör:
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN-<cycle-name> --folder <val-mappa> \
  --result FAIL --round-type <teljes|gyors> --max-fixes 2 --timestamp "2026-08-06 14:32" \
  --failed-item "<pontos tesztnév/azonosító>" [--failed-item "<másik>" ...] \
  --details "<rövid ok>"
# zöld kör, vagy a gyakorló elfogadás:
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN-<cycle-name> --folder <val-mappa> \
  --result PASS --round-type <teljes|gyors> --max-fixes 2 --timestamp "2026-08-06 14:40"
# megállás nem javítható okból:
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN-<cycle-name> --folder <val-mappa> \
  --result STOP --timestamp "2026-08-06 14:40" --details "<a megállás oka>"
```

A FAIL-bejegyzés `--failed-item` értékei pontosan azok, amelyeket a `round-log.py close` kiírt. A FAIL kilépő kódja dönt: `exit 0` → javítás; `exit 3` / `exit 4` → gyakorló elfogadás; `exit 1` → hiba a hívásban: javítsd a hívást, kézzel naplózni tilos. Környezeti hibánál (`run-tests.py` `exit 4`) `--result ENV` nyom, és a megállás.

<!-- INCLUDE:shared/validate-round.md#round-close-report -->

---

<!-- INCLUDE:shared/training-validate-loop.md -->

---

## Megállás — csak nem javítható okból, hibaleírással

Környezeti hiba, hiányzó konfiguráció vagy `javíthat: nem` melletti bukás esetén a validálás megáll. **A validálás nem állít státuszt a tervezési dokumentumokon.**

**A fogadó fázis** (a hibaleírás `<field:f_fv_phase>` mezője, indoklással): a kód hibás → `06`; a generált dokumentáció → `08`; spec / `DoD` szintű döntés, környezeti hiba, egy másik ciklus regressziója → `nincs — ember dönt`.

**Teendő, sorban:**
1. **A riport végállapota:** `round-log.py close` a kör eredményével (FAIL) és a `--final "FAIL (megállt)"` kapcsolóval (ha a kör már le van zárva: `round-log.py final … --final "FAIL (megállt)"`).
2. **A naplózás:** a `failure-counter.py` `STOP` hívása (lásd fent; környezeti hibánál előtte `--result ENV`).
3. **A hibaleírás:** a következő szabad sorszám:

   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py next specs/cycle-NN-<cycle-name> --folder <val-mappa>
   ```

   A kimenet `path:` sora a fájl útvonala. A szöveg a ciklust nem ismerő olvasónak szól: teljes mondatok, `fájl:sor`, a bizonyíték fájljára mutató relatív link, szabálykód nélkül; a *Miért állt meg* szakasz kimondja a nem javítható okot. Utána a kapu: `python3 <platform-scripts-mappa>/failed-validation.py check <a leírás útvonala>`. A sablon:

   ```md
   <!-- INCLUDE:lang/07-validate.md#failed-validation-sablon -->
   ```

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

Egy zöld kör (teljes, gyors vagy segédkód-kör) — minden teszt átment (bizonyítékkal — TR1/TR2), a DoD minden pontja teljesül, minden task `[x]`, a `validate_scan` minden pluginja `PASS` vagy `SKIPPED`, a teszt-riport kapu (TR3) `exit 0`, a `test-substance-check.py` `exit 0`, és **a kódreview lefutott, nyitott `<status:must_fix>` nélkül (RV1)** —, **vagy a gyakorló elfogadás** a körkorlát után (lásd „A gyakorló javító hurok”: a `training-accept.py` rekordja nélkül a záró kapu nem enged át).

Teendők:
1. **Zárd le a kör `## <sec:round> N` blokkját** az 5. lépés szerint, frissítsd a fejlécet és az `## <sec:closing_summary>` szekciót, majd naplózz: `failure-counter.py ... --result PASS --round-type <teljes|gyors> --max-fixes 2` (segédkód-körben `--round-type support`). Gyors körből vagy nyitott tétellel: előtte a `training-accept.py` (lásd „A validálás vége”).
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
