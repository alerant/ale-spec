---
name: as-validate-quick-flow
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN_quick-flow_<name>/spec-plan.md státusz: <status:ready_for_tasks>"
  - "specs/cycle-NN_quick-flow_<name>/tasks.md státusz: <status:ready_for_validate>"
output:
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/validation-report.md — a validálási riport (legfeljebb három kör: lépés-tábla, Megállapítások); a PR körében a hívó által megadott pr-validate/ alatt"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/round-NN/code-review.md — a kör review-ja (Must fix / Suggested / Nice to have)"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/failure-counter.json — a futás-napló (gépi fájl, a failure-counter.py írja)"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/failed-validation-NN.md — hibaleírás, ha a validálás nem javítható okból megállt"
  - "specs/cycle-NN_quick-flow_<name>/test-report/validate/training-accept.json — a gyakorló elfogadás, ha a körkorlát után nyitott tétel maradt"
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
  - "scripts/failure-counter.py — futás-napló"
  - "scripts/failed-validation.py — a hibaleírás sorszáma és lezárása"
  - "scripts/write-scope-check.py — az írás-hatókör kapu a javítás körül (VD3a)"
  - "scripts/contract-guard.py — a szerződés-integritás kapu a javítás után (VD3a)"
  - "scripts/training-accept.py — a gyakorló elfogadás a körkorlát után"
shared:
  - "shared/review-checklist.md"
  - "shared/validate-round.md"
  - "shared/validate-steps.md"
  - "shared/subagent-missing.md"
  - "shared/file-writes.md"
  - "shared/list-format.md"
  - "shared/training-validate-loop.md"
---
# Quick-flow validálás és kódreview (gyakorló változat: legfeljebb három kör, rövid javító hurokkal)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/file-writes.md -->

---

> **Gyakorló változat.** Ez a keret gyakorló telepítése (`--training-mode`): a validálás percek alatt lefut, és közben mindent megmutat — tesztek, Sonar és a többi plugin, kódreview, önjavítás, artefaktumok, Testmo —, de **legfeljebb három kört** fut, és a harmadik után nyitott tétellel is továbbmegy (gyakorló elfogadás). Éles projektben nem használható: a ciklus fájljainak elején ezt piros figyelmeztetés jelzi.

Ez az egyszerűsített (quick-flow) ciklusok validálása: a `07` (`/as-validate`) testvére, ugyanazokból a közös részekből. **Miben tér el a `07`-től:** a terv a `spec-plan.md`; a tesztek a `conventions.md` projekt-szintű táblájából jönnek, a `spec-plan.md` validálási kategóriáira szűrve; DoD-kapu, tesztátnézés és teszt-riport kapu nincs; a PASS a `tasks.md`-t írja `<status:done>`-ra; a hibaleírás fogadója a quick-flow.

---


<!-- INCLUDE:shared/list-format.md -->

## Gyakorló mód — az eltérések a teljes validálástól

| Mi | Gyakorló módban |
|---|---|
| A körök száma | **legfeljebb három**: az 1. teljes, a 2. és a 3. egy-egy javítás utáni gyors kör; megerősítő teljes kör nincs (lásd „A gyakorló javító hurok”) |
| A kör lépései | 1. gyors tesztek → 2. a `validate_scan` pont + **egy** `as-reviewer` → 3. nehéz tesztek (a `<field:f_validation_categories>` minden kategóriája) → 4. a tasks és a kör kapui |
| Kihagyva | **3/b. próba-telepítés** és **3/c. dev deploy** — a lépés-táblában `kihagyva — gyakorló mód` sorral (lásd lent) |
| Bukás | **rövid javító hurok**: legfeljebb két javítás, csak a `<status:must_fix>` tételekre, a két kapuval (VD3a); a 3. kör után a nyitott tételek **gyakorló elfogadással** maradnak, és a ciklus továbbmegy; megállás csak nem javítható okból (környezet, konfiguráció) |
| A beemelt közös szöveg | ahol megerősítő kört, három javítási kísérletet vagy `<status:suggested>`-javítást említ, az gyakorló módban **nem** érvényes — ez a tábla és „A gyakorló javító hurok” az erősebb |

## Bemenet

A prompt bemenete a quick-flow ciklus mappája (`specs/cycle-NN_quick-flow_<cycle-name>`; a jelölés előtt indultaké `specs/cycle-NN-<cycle-name>`). A validációhoz a `spec-plan.md` és a `tasks.md` kell ebből a mappából, és a projekt gyökerében a `conventions.md`.

A hívó két paramétert adhat meg: `kör-mappa: pr-validate` (a PR köre) vagy `kör-mappa: dev-test` (a PR nélküli ciklusvég, a dev-teszt bukása után) — megadás nélkül **mindig** `validate`; és `javíthat: nem` — ekkor nincs javító hurok: a bukott 1. kör után a megállás ága jön.

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** ha a felhasználó megadott ciklust/fájlt — vagy gépi futtatásban az adapter adta át (`input: @specs/…`) —, azt használd, és ne kérdezz vissza megerősítésért; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz. Ha a mappában van `plan.md`, a ciklus a teljes flow-é: STOP, a helyes parancs `/as-validate`.

0.a **Újravalidálás egy hibaleírás bedolgozása után.** Ha a bemenet egy hibaleírást nevez, **gépiesen ellenőrizd**, hogy bedolgozott állapotú-e:

   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py list specs/cycle-NN-<cycle-name> --folder <dev-test|validate> --status incorporated
   ```

   - a megnevezett leírás a listában van → rendben; nincs → **STOP**, és kérdezd meg, mi a helyzet.
   - **A nyom:** a kör megnyitásakor a `round-log.py open` kapja meg a `--revalidation <mappa>/failed-validation-NN.md` kapcsolót.

1. **`conventions.md` létezés-ellenőrzés:** olvasd be a projekt gyökerében a `conventions.md`-t. Ha nem létezik, STOP — térjenek vissza a `00` fázishoz.

2. **Munkafa-ellenőrzés (csak VCS esetén):** futtasd `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> **A PR körében (`round-folder: pr-validate`) a merge-ág verzió-léptetése várhatóan commitálatlan**: ne listázd és ne kérdezz.

3. **Előfeltétel-kapu — szkripttel:**

   ```bash
   python3 <platform-scripts-mappa>/validate-gate-check.py \
     specs/cycle-NN_quick-flow_<cycle-name> --stage start --folder <val-folder>
   ```

   - **`exit 0`** → mehet a validálás. A `·` sorok közül a **validálási kategóriák** sora a tesztek `--only` értékei.
   - **`exit 1`** → a kiírt ✗ pontok szerint: a `tasks.md` nem `<status:ready_for_validate>` → vissza a `/as-quick-flow` 3. fázisához; a `spec-plan.md` nem `<status:ready_for_tasks>` / `<status:done>` → vissza az 1. fázishoz; nincs `**<field:f_validation_categories>:**` mező → a `/as-quick-flow` 1. fázisában pótolandó; egy `${…}` változó sehol nincs beállítva → **a kör előtt állj meg**, és nevezd meg a változót.
   - **A `PRODUCT-CHANGE` és a `QUICK-CATEGORY` sor:** `no` + `yes` → **segédkód-kör** (`round-log.py open --type support`, csak a gyors tesztek; zöld → PASS, piros → a megállás ága); minden más esetben a teljes kör.

3.c **HTTPS mindenhol — figyelmeztetés.** Ha a `conventions.md` `<field:f_https_everywhere>: igen`: `python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN_quick-flow_<cycle-name> --http-only` — a kimenet figyelmeztetés: a riport első kör-blokkjába egy sorban.

4. **Futtathatósági kapu (PH2) — a kör ELŐTT:**

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --table-source conventions --lint \
     --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-mappa>/round-01
   ```

   `exit 1` → a kiírt cellában nem parancs áll: javítsd a cellát a `conventions.md` táblájában (csak a parancs marad), és futtasd újra. `✗ PS1` → a validálás nem indul — a sort vagy a kivételt az `/as-project-setup` deploy-szakasza pótolja.

<!-- INCLUDE:shared/python-cmd.md -->

---

## Feladatod

Ellenőrizd, hogy a ciklus implementációja teljes, helyes **és review-n átment** — **legfeljebb három körben**. A validálás **négy** forrás alapján történik:

1. **`spec-plan.md` — a cél, a technikai vázlat és a tesztstratégia**: a megvalósítás azt csinálja-e, amit a spec-terv leír?
2. **`spec-plan.md` — `<field:f_validation_categories>`**: minden felsorolt teszt-kategória lefut-e és átmegy-e?
3. **`tasks.md`**: minden task `[x]` státuszban van-e?
4. **`as-reviewer` subagent — kódreview**: maradt-e nyitott `<status:must_fix>` tétel a ciklus diffjében?

**Szereped PASS-ig determinisztikus ellenőrző, FAIL esetén orchestrátor** — a gyakorló hurok szerint: zöld kör → `PASS`; bukott kör → javító ágens(ek), a két kapu, új gyors kör; a 3. kör után gyakorló elfogadás. A javítást nem te végzed, hanem az `as-implement-fixer` és az `as-review-fixer`. Lásd „A gyakorló javító hurok”.

---

## A hívó skill paraméterei

A közös szöveg a teljes flow neveivel beszél — ebben a skillben a lenti helyettesítések érvényesek.

| Paraméter | Értéke ebben a skillben |
|---|---|
| a kör mappája (`<val-mappa>`) — a hívótól | `validate` (alapérték); `pr-validate` **csak**, ha a hívó kifejezetten megadja; `dev-test` **csak** a PR nélküli ciklusvég hívására: a kör a dev-teszt bukásának bizonyítékából indul (`DT-NN` azonosítóval, `<status:must_fix>` tételként) — a gyakorló hurok ezeket is javítja; a PASS státusz-írása elmarad |
| javíthat-e | **igen** (alapérték) — a gyakorló hurok szerint, legfeljebb két javítás; `javíthat: nem` mellett nincs javítás |
| a terv fájlja (`<terv-fájl>`) | `spec-plan.md` — ahol a közös szöveg a `spec.md`-t, a <sec:definition_of_done>-t vagy a plan <sec:testing_strategy> szekcióját említi, itt a `spec-plan.md` célja, technikai vázlata és tesztstratégiája áll; `DoD-NN` azonosító nincs |
| a tesztek forrása | a `conventions.md` `## <sec:cv_test_execution>` táblája, a `<field:f_validation_categories>` kategóriáira szűrve — „A tesztek ebben a skillben" szerint; az `as-test-runner` fallback **nincs** |
| a kör-lefedettség (RUN1) | a `<field:f_validation_categories>` minden kategóriája szerepel a kör `results.json`-jában |
| a hibaleírás fogadója | a quick-flow: `<field:f_fv_phase>` = `quick-flow: tasks.md`, a belépő parancs `/as-quick-flow input: @specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-mappa>/failed-validation-NN.md`; környezet → nincs fázis, ember dönt |
| a PASS státusz-írása | `tasks.md` → `<status:done>`; a `spec-plan.md` státusza nem változik |
| a próba-telepítés és a dev deploy | **nem fut** (gyakorló mód) |
| DoD-kapu, `as-test-reviewer`, teszt-riport kapu | nincs |
| a validálás parancsa | `/as-validate-quick-flow` — ahol a közös szöveg a `/as-validate`-et vagy a `07-validate`-et említi |
| a fázis-záró commit | a `conventions.md` git-szekciójának üzenet-formátumával (lásd „Fázis-záró commit") |

<!-- INCLUDE:shared/validate-round.md#round-interrupted -->

---

## Kontextus betöltési szabályok

> **🔴 Alapelv: ha van rá szkript, ne olvass fájlt.** A nyers teszt-log, a pluginok riportjai és a `git diff` **soha ne kerüljön a fő kontextusba**.

- Olvasd be a `spec-plan.md`-t — itt ez a spec és a terv egyben.
- Olvasd be a `tasks.md`-t.
- **A kör review-ját (`round-01/code-review.md`) csak akkor olvasd be, ha lefutott** — és akkor is csak a tételek azonosítóját és első mondatát.

---

<!-- INCLUDE:shared/subagent-missing.md -->

## A tesztek ebben a skillben — a projekt-szintű tábla, a felsorolt kategóriákra

1. **A felosztás a kör elején — a futtató saját `--dry-run`-jával.** Add meg a belépő kapu által kiírt **összes** validálási kategóriát `--only`-val:

   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --table-source conventions \
     --only <kategória-1> --only <kategória-2> \
     --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-mappa>/round-NN --dry-run
   ```

   A kimenet soronként `<kategória> [<típus>] @ <környezet>: <parancs>` — a `gyors` típusúak az 1. lépés, a `nehez` típusúak a 3. lépés kategóriái.
2. **Az 1. és a 3. lépés parancsa** ugyanez `--dry-run` nélkül, a lépés kategóriáival; a nehéz menet a gyors menet `results.json`-jához fűz (`--append`).
3. **Kilépő kódok:** `exit 2` → a kategória nincs a `conventions.md` táblájában, vagy a tábla hiányzik: a kör `FAIL` (megállás), a hibaleírás a `spec-plan.md`-t, illetve a projekt-konfigurációt nevezi meg. `exit 3` / `exit 4` → a projekt-szintű tábla hibás vagy a környezet nem elérhető: megállás. **A `conventions.md`-hez nem nyúlsz.**
4. **Ha a mező értéke `nincs`:** a tesztlépések kimaradnak (`<status:skipped> — a spec-plan.md nem ír elő tesztet`), a statikus réteg és a review ugyanúgy fut.
5. **A skip itt is ugyanaz:** egy kategóriában kihagyott tesztet vidd be a kör lépés-táblájába, és a záró üzenetben mondd ki.

**Az `as-reviewer` hívása (kontraktus-helyettesítés).** A közös 2/b lépés bemenetén túl a hívásban mondd ki: *„quick-flow ciklus: a `plan.md` és a `spec.md` helyett a `spec-plan.md` (technikai vázlat + tesztstratégia) a terv és a spec; `DoD-NN` nincs."*

---

<!-- INCLUDE:shared/validate-round.md#round-types-open -->

<!-- INCLUDE:shared/validate-steps.md -->

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

### 3/b és 3/c gyakorló módban — kihagyva

A próba-telepítés és a dev deploy gyakorló módban **nem fut** (a fenti 3/b és 3/c leírása ebben a skillben nem érvényes). A kör lépés-táblájába mindkettő a kihagyás okával kerül, a kategória-felmentés alakjában:

```bash
python3 <platform-scripts-mappa>/round-log.py step \
  specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-mappa>/validation-report.md \
  --skip-category "sandbox|kihagyva — gyakorló mód" \
  --skip-category "dev-deploy|kihagyva — gyakorló mód"
```

A `package-smoke` sor gyakorló módban is fut — a telepítést érintő ciklus `nem` döntésénél (a terv **<field:f_deploy_trial>** mezője) ugyanúgy kimarad, mint a teljes változatban (a 3. lépés leírása szerint), és a felmentő sora ugyanaz: `--skip-category "package-smoke|a terv döntése: <field:f_deploy_trial>: nem — <indok>"`.

### 4. A tasks és a kör kapui (DoD-kapu nélkül)

```bash
python3 <platform-scripts-mappa>/validate-gate-check.py \
  specs/cycle-NN_quick-flow_<cycle-name> --folder <val-mappa> --stage close --conventions conventions.md [--require-review]
```

- **`exit 0`** → minden vizsgált kapu rendben;
- **`exit 1`** → a kiírt ✗ pontok a kör bukott tételei (nyitott task, hiányzó kategória a `results.json`-ban, hiányzó kör-blokk → `round-log.py`);
- **`exit 2`** → nem létező ciklusmappa.

A `--require-review` a **PASS előtti** futtatáshoz kell: a review-nak léteznie kell, és nyitott `<status:must_fix>` nem maradhat.

### Naplózás — a futás-napló (`failure-counter.py`)

Minden kör végén **egyetlen** `failure-counter.py` hívás naplózza az eredményt — a bejegyzést ne kézzel írd. A `--timestamp` értéke konkrét string (`YYYY-MM-DD HH:MM`, egy külön `date '+%Y-%m-%d %H:%M'` hívásból). Gyakorló módban **mindig** `--max-fixes 2`.

```bash
# bukott kör:
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN_quick-flow_<cycle-name> --folder <val-mappa> \
  --result FAIL --round-type <teljes|gyors> --max-fixes 2 --timestamp "2026-08-06 14:32" \
  --failed-item "<pontos tesztnév/azonosító>" [--failed-item "<másik>" ...] \
  --details "<rövid ok>"
# zöld kör, vagy a gyakorló elfogadás:
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN_quick-flow_<cycle-name> --folder <val-mappa> \
  --result PASS --round-type <teljes|gyors> --max-fixes 2 --timestamp "2026-08-06 14:40"
# megállás nem javítható okból:
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN_quick-flow_<cycle-name> --folder <val-mappa> \
  --result STOP --timestamp "2026-08-06 14:40" --details "<a megállás oka>"
```

A FAIL kilépő kódja dönt: `exit 0` → javítás; `exit 3` / `exit 4` → gyakorló elfogadás; `exit 1` → hiba a hívásban: javítsd a hívást, kézzel naplózni tilos.

<!-- INCLUDE:shared/validate-round.md#round-close-report -->

---

<!-- INCLUDE:shared/training-validate-loop.md -->

---

## Megállás — csak nem javítható okból, hibaleírással

Környezeti hiba, hiányzó konfiguráció vagy `javíthat: nem` melletti bukás esetén a validálás megáll. **A validálás nem állít státuszt a `spec-plan.md`-n és a `tasks.md`-n.**

**Teendő, sorban:**
1. **A riport végállapota:** `round-log.py close` a kör eredményével (FAIL) és a `--final "FAIL (megállt)"` kapcsolóval.
2. **A naplózás:** a `failure-counter.py` `STOP` hívása.
3. **A hibaleírás:** a következő szabad sorszám: `python3 <platform-scripts-mappa>/failed-validation.py next specs/cycle-NN_quick-flow_<cycle-name> --folder <val-mappa>`. A `<field:f_fv_phase>` `quick-flow: tasks.md` (kód-hiba), vagy `nincs — ember dönt` (környezet); a *Miért állt meg* szakasz kimondja a nem javítható okot. Utána: `python3 <platform-scripts-mappa>/failed-validation.py check <a leírás útvonala>`. A sablon:

   ```md
   <!-- INCLUDE:lang/07-validate.md#failed-validation-sablon -->
   ```

4. **Az `after_validate` pont a megállás ágán:** `plugin-run.py --point after_validate --stopped --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-mappa>/round-NN`.
5. **Egyetlen lezáró commit — kötelező** (lásd „Fázis-záró commit"), a hibaleírással:

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase validate-quick-flow --cycle specs/cycle-NN_quick-flow_<cycle-name> --message "<a conventions.md szerinti üzenet>" --result stop --failure-description specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-mappa>/failed-validation-NN.md
   ```

6. **A megállás jelzése:** `[VALIDATE · <a megállás oka> · gyakorló mód]` fejléccel: mi történt, a hibaleírás útvonala, és a folytatás: `/as-quick-flow input: @specs/cycle-NN_quick-flow_<cycle-name>/test-report/<val-mappa>/failed-validation-NN.md` (környezeti hibánál a hiba elhárítása után újra `/as-validate-quick-flow`). A válasz végén kattintható link a hibaleírásra és a `validation-report.md`-re.

---

### Fázis-záró commit

<!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

> **A validálás nem attól kész, hogy a státusz átáll, hanem attól, hogy a státuszváltás COMMITOLVA van.** A lezáró commit egyszer történik, **mindkét ágon** (PASS és megállás).

1. **No-VCS kapu:** ha a `conventions.md` szerint nincs verziókezelő, a 3. lépés commit nélkül fut.
2. **A státusz:** PASS-nál a `tasks.md` → `<status:done>` + a hibaleírások lezárása; megállásnál a hibaleírás (a státusz `<status:ready_for_validate>` marad).
3. **A commit — egy hívás:** `phase-commit.py --phase validate-quick-flow --message "<a conventions.md szerinti üzenet — a quick-flow validálása>"` (megállásnál a fenti `--result stop` alakban), a `conventions.md` git-szekciójának commit-formátumával. A script előbb a záró kaput futtatja; `exit 1` → commit nélkül állt meg, a kimenet a javaslattal: javítsd, és hívd újra (legfeljebb 2 próbálkozás).

A commit előtt **nem** kérsz megerősítést. **Fázishatár:** a commit azonosítójának kiírásával a validálás véget ér.

> **Megállási szabály — a commit ELŐTT, kötelező:**
> ```bash
> python3 <platform-scripts-mappa>/validate-gate-check.py \
>   specs/cycle-NN_quick-flow_<cycle-name> --folder <val-mappa> --stage close --conventions conventions.md \
>   --require-review
> ```
> `exit 1` → **STOP**, pótold a hiányzó kör-blokkot, és csak utána commitolj. *(A megállás ágán a `--require-review` elhagyható.)*

---

## Státusz kezelés

> **A PASS automatikus, mert determinisztikus ellenőrzéseken alapul.** Felhasználói megerősítés NEM szükséges.

### PASS

Egy zöld kör (teljes, gyors vagy segédkód-kör) — a felsorolt kategóriák minden tesztje átment (bizonyítékkal, a kör `results.json`-jában), minden task `[x]`, a `validate_scan` minden pluginja `PASS` vagy `SKIPPED`, és **a kódreview lefutott, nyitott `<status:must_fix>` nélkül** —, **vagy a gyakorló elfogadás** a körkorlát után (lásd „A gyakorló javító hurok”).

Teendők:
1. **Zárd le a kör `## <sec:round> N` blokkját** az 5. lépés szerint, a `--final "PASS"` kapcsolóval, majd naplózz: `failure-counter.py ... --result PASS --round-type <teljes|gyors> --max-fixes 2`. Gyors körből vagy nyitott tétellel: előtte a `training-accept.py` (lásd „A validálás vége”).
2. **Zárd le a hibaleírásokat** (ha van nem lezárt `failed-validation-NN.md`):
   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN_quick-flow_<cycle-name> \
     --folder <val-mappa> --round N --timestamp "2026-08-10 11:40"
   ```
3. **A státusz:** a `tasks.md` → `<status:done>`; a `spec-plan.md`-hez nem nyúlsz.
3.b **Az `after_validate` pont:** `plugin-run.py --point after_validate --round-dir <a kör mappája>` — `exit 2` → **nincs PASS**: a megállás ága.
4. **Egyetlen lezáró commit — kötelező**, a *Fázis-záró commit* szerint.
<!-- INCLUDE:lang/validate-quick-flow.md#zaro-uzenet -->
   > **Helyezd el a `validation-report.md` közvetlen, kattintható linkjét** — a fázis saját mondatában, a `phase-commit.py` kimenete **előtt**.
