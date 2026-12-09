---
phase: 04
name: as-write-tasks
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/plan.md státusz: <status:ready_for_tasks>"
output:
  - "specs/cycle-NN-<name>/tasks.md státusz: <status:ready_for_implement>"
  - "specs/cycle-NN-<name>/tasks-questions.md (ha merül fel kérdés)"
  - "specs/cycle-NN-<name>/validate-input-from-prev.md (csak ha van átadandó infó, IP1)"
  - "specs/cycle-NN-<name>/plan-input-from-next.md (csak visszaküldéskor, NX3)"
prev: as-write-test-plan
next: as-analyze
subagents: []
scripts:
  - "scripts/phase-commit.py"
  - "scripts/analyze-gate-check.py"
  - "scripts/write-scope-check.py"
shared:
  - "shared/targeted-reading.md"
  - "shared/input-from-prev.md"
  - "shared/artifact-voice.md"
  - "shared/phase-commit.md"
  - "shared/write-boundary.md"
  - "shared/reopen-on-input.md"
  - "shared/quality-check-tasks.md"
  - "shared/questions.md"
  - "shared/fix-mode-tasks.md"
  - "shared/list-format.md"
  - "shared/input-from-next.md"
---
# 04 — Tasks írás (gyakorló változat: a modell dönt, megerősítés nélkül zár)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/training-decisions.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

---

> **Gyakorló változat.** Ez a keret gyakorló telepítése (`--training-mode`): a task-lista percek alatt elkészül, ezért rövidebb, mint az éles változat — nincs kérdés és nincs megerősítés, a minőségellenőrzési lista helyett a gépi kapu mér. A task-lista szerkezete, a terv-hivatkozások és a `<sec:plan_coverage>` tábla teljes: a `05` és a `06` ezekből dolgozik. Éles projektben nem használható: a ciklus fájljainak elején ezt piros figyelmeztetés jelzi.

Spec driven development-ben fejlesztünk szoftvert. A fejlesztés ciklusokra van bontva. Minden ciklus egy önállóan lefejleszthető, önállóan tesztelhető részegysége a teljes implementációnak.

Ez a folyamat **4. fázisa (0–9)**: 0-init · 1-ciklusok · 2-spec · 3-plan · **4-tasks ←** · 5-analyze · 6-implement · 7-validate · 8-doc-sync · 9-merge.

---

## Cheat sheet

| Szekció | Egy mondatban |
|---|---|
| Előfeltétel | `plan.md` = `<status:ready_for_tasks>`, és az `analyze-gate-check.py --plan-only` **általad lefuttatva** `0`-t adott (EG1). |
| Feladat | A `<sec:planned_changes>` pontos lebontása pipálható taskokra — se bővítés, se szűkítés. |
| Minden taskon | Marker (`[RED]` / `[GREEN]` / `[OPS]` / `[CHECK]`), fájl-útvonal, `— plan [P-…]`; teszt-taskon `— test [TC-NN]` / `[TS-NN]`. |
| Teljesen megírt rész | A taskok, a csoport-fejlécek terv-hivatkozása, a `<sec:plan_coverage>` tábla. |
| Üresen jelölt rész | `<sec:test_coverage>` — fejléc, üres tábla, alatta `<status:training_unused>`. |
| Döntések | Task-szintű nyitott pontot te döntesz el (`tasks-questions.md`, lezárva, `<status:training_model_decision>`). |
| Lezárás | **Mechanikus kapu** (`analyze-gate-check.py` teljes mód) → `<status:ready_for_implement>`, fázis-commit, **megerősítés nélkül**; a záró üzenetben a döntés-tábla. |

---

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** ha a felhasználó megadott ciklust/fájlt, azt használd; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz.
1. **`conventions.md` létezés-ellenőrzés:** ha nem létezik, STOP — térjenek vissza a `00` fázishoz. _(A fázis a ciklus feature branch-én fut; No-VCS projektben a commit kimarad.)_
2. **A `plan.md` státusza:** ha nem `<status:ready_for_tasks>`, ne kezdj tasks listát írni — vissza a `03` fázishoz (`<status:ready_for_test_plan>` mellett a `/as-write-test-plan`-ra).
3. **A terv kapuja — te futtatod (EG1), a fázis első szkript-hívásaként:**

<!-- INCLUDE:shared/python-cmd.md -->

    ```bash
    python3 <platform-scripts-mappa>/analyze-gate-check.py --plan-only specs/cycle-NN-<cycle-name>
    ```

    - **`0`** → folytasd.
    - **`1`** → **STOP, ne kezdj tasks listát írni.** Sorold fel a `## <status:must_fix>` tételeket a `<ui:mk_target_phase>` jelöléssel, és irányítsd vissza a felhasználót a `03` fázishoz. A tervet nem te javítod.
    - **`2`** → használati hiba → jelezd, ne találgass.

<!-- INCLUDE-ON-DEMAND:shared/reopen-on-input.md | a dokumentumod már lezárt státuszon áll, és a ciklusban nyitott bemenet vár (hibaleírás, hibajegy, drift, visszaküldött tétel — `*-input-from-next.md`) -->

---

## Plugin-pontok

A fázis pontjain a projekt plugin-példányai futnak (`.alespec-plugins/`; a pont-futtató a `plugin-run.py`, a ciklus mappájával). Nincs bekötött példány → egy sor, és tovább. A pontok kimenete a fázis záró commitjával kerül a gitbe.

- **`before_tasks`** — most, az előfeltételek után: `plugin-run.py --point before_tasks --cycle-dir specs/cycle-NN-<cycle-name>`. `exit 2` → megállás, ember dönt.
- **`after_tasks`** — a státuszírás és a záró commit előtt (`plugin-run.py --point after_tasks --cycle-dir …`). `exit 2` → nincs státuszváltás és commit: ember dönt. A megállás-ágon `--stopped`-dal fut.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

## Folytatás megszakított futás után

Olvasd be a `tasks.md` aktuális állapotát, keresd meg az első hiányos részt (csoport záró `[CHECK]` nélkül, `[RED]` párja nélkül, lefedetlen `[P-…]`), és onnan folytasd — ne kezdd újra. Ha a lista teljesnek tűnik, futtasd a mechanikus kaput, és zárj.

---

## Feladatod

Hozd létre a `specs/cycle-NN-<cycle-name>/tasks.md`-t a *Tasks struktúra* szerint (ha már létezik: egészítsd ki, ne kezdd újra). **Ne implementálj semmit.**

- **Csak a plan `<sec:planned_changes>` és teszt-szekciói szerint:** a lista a plan pontos lebontása — nem bővíti, nem szűkíti a scope-ot.
- **Task-szintű nyitott pont** (bontás, sorrend, részhatókör): te döntesz, és lezárt kérdésként rögzíted a `tasks-questions.md`-ben (`<status:training_model_decision>`).
- **Ha egy taskot nem lehet konkrétan leírni** (nincs érintett fájl, nincs elvégzési kritérium), az terv-hiány: visszaküldés a `03a`-nak vagy a `03b`-nek (`plan-input-from-next.md`, NX3), és megállsz. A `plan.md`-hez nem nyúlsz.

<!-- INCLUDE:shared/write-boundary.md#wb-rule -->

<!-- INCLUDE:shared/write-boundary.md#wb-request -->

---

## Kontextus betöltési szabályok

- Csak a `plan.md`-t olvasd be; a spec és a forrásfájlok a plan fázisban már fel lettek dolgozva.
- Egy forrásfájlt csak akkor nyiss meg, ha egy task útvonalához kell, és a plan nem adja.
- **`tasks-input-from-prev.md`** (ha létezik): minden `[ ]` tételt taskként vagy sorrend-megkötésként beépítesz, vagy indokkal elvetsz, és kipipálod. Ha a `07`-nek van átadnivalód, az a `validate-input-from-prev.md`-be kerül (IP1).

<!-- INCLUDE-ON-DEMAND:shared/input-from-prev.md | egy `*-input-from-prev.md` vagy `spec-input-for-upcoming.md` fájlt olvasol, vagy a következő fázisnak / ciklusnak szóló tételt írsz -->

<!-- INCLUDE-ON-DEMAND:shared/input-from-next.md | egy `*-input-from-next.md` tételt írsz vagy olvasol -->

<!-- INCLUDE:shared/artifact-voice.md -->

<!-- INCLUDE:shared/list-format.md -->

---

## Task formátum

```md
<!-- INCLUDE:lang/04-write-tasks.md#task-formatum -->
```

- **Plan-hivatkozás minden taskon (PID1):** a sor végén `— plan [P-…]`, a stabil azonosítóval (nem sorszámmal). Pontosan egy elsődleges ID; egy másik releváns szekció zárójelben (`(lásd még: [P-CONFIG])`). Csak `[P-…]` azonosítót viselő terv-szekcióra mutathat. Ha több task osztozik egy ID-n, mindegyik zárójeles részhatókört kap (`(config fájlok)` / `(unit teszt)`).
- **Marker minden taskon:** `[RED]` teszt írása (megelőzi a `[GREEN]` párját; browser E2E teszt az implementáció után `[GREEN]`), `[GREEN]` implementáció, `[OPS]` csak repo-fájlt nem módosító lépés (build, deploy, kézi konfiguráció), `[CHECK]` ellenőrzés — minden logikai csoport végén legalább egy.
- **A `[CHECK]` parancsa szó szerint futtatható (T5):** nincs benne `{round}`, `{n}` vagy más kitöltetlen helyőrző. Ha a helyet csak egy későbbi fázis tudja, az nem `[CHECK]`, hanem a plan `<sec:machine_run_table>` sora.
- **Párhuzamosítás (`⟂ Tkkk`):** csak diszjunkt fájlhalmazú taskok között; egy `[CHECK]` soha nem párhuzamos azzal a taskkal, amely a futtatott artefaktumot írja.
- **Számozás:** `Tnnn` a logikai csoportokban, `TLASTn` a dokumentáció-csoportban (csak ha a plan kifejezetten kér egy, a `docs-generated/`-en és a komponens-README-ken kívüli dokumentációt). Státusz-frissítő task nincs.
- **A leírás navigációs pont:** cselekvő igével, egy sorban, a fájl útvonalával; a részlet a planben él, nem másolod át.

---

## Tasks struktúra

```md
<!-- INCLUDE:lang/04-write-tasks.md#tasks-struktura -->
```

- **A csoport-fejléc plan-hivatkozása (B):** minden `## <csoport>` cím végén a csoport által lefedett `[P-…]` azonosítók.
- **🔴 A `<sec:plan_coverage>` tábla (C) — gyakorló módban is teljes:** a lezáráskor végigmész a plan `[P-…]` szekcióin, és mindegyikhez kigyűjtöd a rá hivatkozó taskokat. Minden ID szerepel; task nélküli sor `—` és egy mondatos indok.
- **Teszt-hivatkozás a task sorában (TI2):** minden teszt-író `[RED]` és minden teszt-futtató `[CHECK]` sor végén `— test [TC-NN]` / `— test [TS-NN]`, csak a plan létező azonosítóival. Minden plan-teszt kap gazdát: egy taskot, amely megírja, és egy `[CHECK]`-et, amely lefuttatja.
- **Minden futtatandó teszt külön `[CHECK]` (TX1):** pontosan egy teszt-azonosító soronként, a plan `<field:f_test_run>` parancsára építve, szűrővel (`-k`, `-t "<név>"`) (T6); a kimeneti fájl taskonként egyedi.
- **A `<sec:test_coverage>` tábla (D) gyakorló módban üresen marad:** a fejléce, egy üres tábla (`Plan-teszt (TS-NN / TC-NN / kategória)` · `Létrehozó task` · `Futtató task` · `Megjegyzés`), alatta `<status:training_unused>`.
- **Záró csoportok:** a `<sec:regression_review_group>` gyakorló módban elmarad (a plan `<sec:regression_impact>` táblája üres); a `<sec:documentation_group>` csak akkor kell, ha a plan kifejezetten kér egy dokumentáció-frissítést.

**Egy jó task:** legfeljebb 2 fájlt érint és egyetlen logikai változást fed le; konkrét; egy változtatás csak egy taskban szerepel.

---

## Megállási szabályok

Gyakorló módban a task-szintű kérdést te döntöd el. Megállsz:

- ha a terv kapuja `1`-et ad (lásd *Előfeltétel*, 3. pont);
- ha egy task nem specifikálható, vagy egy `<sec:planned_changes>` bejegyzéshez nem fogalmazható task — visszaküldés a `03a`-nak / `03b`-nek (NX3);
- ha a plan és a meglévő kód ellentmond egymásnak, vagy a taskok között feloldhatatlan körkörös függőség áll.

---

## Státusz kezelés

### Mechanikus kapu a lezárás előtt (M)

Ugyanaz a determinisztikus kapu, ami a `05-analyze` első lépése, a terv és a task-lista egészére; a gyakorló telepítés a kapu gyakorló profilját használja, amely a `<status:training_unused>` szakaszt elfogadja:

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name>
```

- **`0`** → zárhatsz; a `## <status:nice_to_have>` és a `## <sec:inventory>` blokk tájékoztató.
- **`1`** → nincs státuszváltás. A **`<ui:mk_target_phase>: 04`** tételeket most javítsd, és futtasd újra; a `03` / `02` tételeket a *Megállási szabályok* szerint jelezd — a terv vagy a spec hiányát nem te javítod.
- **`2`** → használati hiba → jelezd, ne találgass.

### Lezárás — megerősítés nélkül

A kapu `0`-ja után, kérdés nélkül, egyetlen lépéssorban:
1. **az `after_tasks` pont** (`exit 2`-nél nincs státuszváltás és commit);
2. **az *írási határt* a záró hívás ellenőrzi, a commit előtt (WB3)** — `OUTSIDE` esetén commit nélkül áll meg;
3. a `tasks.md` státusza `<status:ready_for_implement>`;
4. **commit** a lenti *Fázis-záró commit* szerint (`<FÁZIS-TAG>` = `04-tasks`).

<!-- INCLUDE:shared/write-boundary.md#wb-check -->

<!-- INCLUDE:shared/phase-commit.md -->

A fenti blokkban a `<FÁZIS-TAG>` értéke ebben a fázisban: **`04-tasks`**, a záró státusz: **`<status:ready_for_implement>`**.

Ha a státusz `<status:ready_for_implement>`, **de a fázis-záró commit hiányzik** (`git log -1 --oneline` nem a `cycle-NN: 04-tasks` commitot mutatja), először commitolj. Ne kezdj implementálni vagy analízist.

**A záró üzenet:** a fázis saját mondata, utána a döntés-tábla (a kérdés · a döntés · egy szó indok), és a kapu összefoglaló sora — majd a `phase-commit.py` kimenete:
<!-- INCLUDE:lang/04-write-tasks.md#zaro-uzenet -->
> **Helyezd el a `tasks.md` közvetlen, kattintható linkjét** — a fázis saját mondatában, a `phase-commit.py` kimenete **előtt**: a script kimenete a válasz vége, utána semmi.

---

<!-- INCLUDE:shared/questions.md#questions-form -->
