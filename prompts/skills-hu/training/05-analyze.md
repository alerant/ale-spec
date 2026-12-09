---
phase: 05
name: as-analyze
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md státusz: <status:ready_for_implement>"
output:
  - "specs/cycle-NN-<name>/analyze/analyze-report.md (PASS / <status:pass_training> / FAIL)"
  - "specs/cycle-NN-<name>/implement-input-from-prev.md (a nyitva maradt <status:must_fix> tételek a 06-nak — csak gyakorló elfogadásnál)"
prev: as-write-tasks
next: as-implement
subagents:
  - "agents/as-analyzer.md"
  - "agents/as-analyzer-exec.md"
shared:
  - "shared/targeted-reading.md"
  - "shared/phase-commit.md"
  - "shared/subagent-missing.md"
  - "shared/list-format.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/analyze-gate-check.py"
---
# 05 — Analyze (gyakorló változat: egy kör, javítás nélkül)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/training-decisions.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

---

> **Gyakorló változat.** Ez a keret gyakorló telepítése (`--training-mode`): az elemzés percek alatt lefut, ezért rövidebb, mint az éles változat — **két** párhuzamos elemzés a négy helyett, és **egyetlen kör**: a riport minden megállapítást felsorol, de a fázis nem javít. Ha `<status:must_fix>` marad, a ciklus gyakorló elfogadással megy tovább, a nyitott tételeket a `06` kapja meg. Éles projektben nem használható: a ciklus fájljainak elején ezt piros figyelmeztetés jelzi.

Spec driven development-ben fejlesztünk szoftvert. A fejlesztés ciklusokra van bontva. Minden ciklus egy önállóan lefejleszthető, önállóan tesztelhető részegysége a teljes implementációnak.

Ez a folyamat **5. fázisa (0–9)**: 0-init · 1-ciklusok · 2-spec · 3-plan · 4-tasks · **5-analyze ←** · 6-implement · 7-validate · 8-doc-sync · 9-merge.

---


<!-- INCLUDE:shared/list-format.md -->

## Cheat sheet

| Szekció | Egy mondatban |
|---|---|
| Előfeltétel | `tasks.md` = `<status:ready_for_implement>`, `conventions.md` létezik, tiszta munkafa. |
| Friss alap (BR1) | Ha a fő branch előrement a ciklus ága óta, a fázis **behozza** az analyze ELŐTT. Az eredményt a riport fejlécének `<field:f_analyzed_state>` sora rögzíti. |
| Szereped | **Orchestrátor (read-only):** tervezési dokumentumot nem szerkesztesz — vezényelsz és riportot írsz. |
| Két elemzés | **Két elemzés** egyszerre: az `as-analyzer` subagent **hatókör nélkül** (az 1–5. kategória) és az `as-analyzer-exec` subagent (6. kategória, végrehajthatóság) — mellettük a mechanikus kapu. |
| Három súlyosság | `<status:must_fix>` (zárt kritériumlista, `MK1`–`MK6`, bizonyítékkal) · `<status:suggested>` · `<status:nice_to_have>`. |
| Egy kör | A diagnózis, a riport és a riport kapuja — **nincs** javító lépés, fixer-hívás, záró ellenőrzés és kérdés. |
| Zárás | Nincs `<status:must_fix>` → `PASS`. Maradt → **`<status:pass_training>`**: a nyitott tételek az `implement-input-from-prev.md`-be kerülnek, a `06`-nak. |
| Fázis-záró commit | **Kötelező** — a *Fázis-záró commit* szekció eljárása szerint (PC1). |

---

## Szereped: orchestrátor (read-only invariáns)

1. **Tervezési dokumentumot nem szerkesztesz** (`spec.md`, `plan.md`, `tasks.md`), és a gyakorló változatban javító ágenst sem indítasz. Amit te írsz: az `analyze-report.md`, és gyakorló elfogadásnál az `implement-input-from-prev.md`.
2. **A diagnózis az elemzéseké** (`as-analyzer`, `as-analyzer-exec`) és a mechanikus kapué. Te az összefésült megállapításokat írod a riportba.

---

## Az analízis mappája (AD1)

Az analízis **minden** fájlja a ciklus `analyze/` almappájába kerül:

```
specs/cycle-NN-<cycle-name>/
├── spec.md · plan.md · tasks.md                       ← a tervezési dokumentumok (nem változnak)
├── implement-input-from-prev.md                       ← csak gyakorló elfogadásnál (te írod)
└── analyze/
    ├── analyze-report.md    ← a diagnózis (te írod)
    ├── gate-stamp.json      ← a tervezési fázisok kapujának lenyomata (a kapu írja)
    ├── iter-01/
    │   └── gate-findings.md ← a kapu-napló (a kapu írja)
    └── slices/              ← a kapu `--emit-slices` kimenete; `.gitignore`-ral rejti magát
```

> **Régi ciklusok:** ha a `analyze-report.md` a ciklus **gyökerében** áll egy korábbi futásból, **mozgasd át** (`git mv`) az `analyze/` mappába a fázis elején, és a riportban jegyezd meg egy sorban.

---

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** ha a felhasználó megadott ciklust/fájlt, azt használd; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz.

1. **`conventions.md` létezés-ellenőrzés:** olvasd be a projekt gyökerében a `conventions.md`-t. Ha nem létezik, **STOP** — jelezd a felhasználónak, hogy térjenek vissza a `00` projekt-beállítás fázishoz (`/as-project-setup`), és ne folytasd.

2. **Tasks státusz:** olvasd be a `specs/cycle-NN-<cycle-name>/tasks.md` státuszát. **Ha nem `<status:ready_for_implement>`, STOP** — térjenek vissza a `04` tasks fázishoz.

3. **Munkafa-ellenőrzés (csak VCS esetén):** futtasd: `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> (No-VCS projektben kimarad.)

4. **🔴 Friss alap (BR1 — csak VCS esetén, feltételes):** ellenőrizd, hogy a fő branch előrement-e:

   ```bash
   git fetch origin
   git log --oneline HEAD..origin/main
   ```

   _Remote nélküli repóban a lokális `main`-nel dolgozz, `git fetch` nélkül. A `main` helyére a `conventions.md` `## <sec:cv_git_conventions>` **<field:f_main_branch>** mezője kerül._

   - **Üres lista** → nincs teendő.
   - **Nem üres** → a behozás **előtt** jegyezd fel a ciklus ágának csúcsát (`PRE=$(git rev-parse HEAD)`), majd hozd be a fő branch-et: a nem pusholt ágon `git rebase origin/main`, a pusholt ágon `git merge origin/main`. Külön engedélyt ne kérj. Ha a `specs/roadmap.md` ütközik: `python3 <platform-scripts-mappa>/roadmap-merge.py --file specs/roadmap.md` (`exit 1` → STOP, a script megnevezi a szakaszt). **Más konfliktus esetén STOP**: listázd az ütköző fájlokat, és kérj döntést.
   - **A behozás után a REBASE-FÁJLLISTA (BR1/a):** `git diff --name-only "$PRE" HEAD -- . ':(exclude)specs/*'` — ha nem üres, **mindkét elemzés** bemenetébe bekerül, fókuszként.
   - **Az eredményt a riport fejléce rögzíti:** az `<field:f_analyzed_state>` sor a fő branch SHA-ja (`git rev-parse origin/main`), a ciklus ágának neve és csúcsa, és hogy kellett-e behozni. A `06` ezt veti össze a saját futásakori állapottal. (No-VCS projektben a sor értéke `—`.)

---

## Plugin-pontok

A fázis pontjain a projekt plugin-példányai futnak (`.alespec-plugins/`; a pont-futtató a `plugin-run.py`, a ciklus mappájával). Nincs bekötött példány → egy sor, és tovább. A pontok kimenete (`specs/cycle-NN-<cycle-name>/plugins/<pont>/`) a fázis záró commitjával kerül a gitbe. Egy megállás (`exit 2`) után, a teendő elvégzése után a pont újrahívható — újra fut.

- **`before_analyze`** — **most**, az előfeltételek után, a munka előtt:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point before_analyze --cycle-dir specs/cycle-NN-<cycle-name>
  ```

  Egyszer fut: egy újrabelépés a rögzített eredményt kapja. `exit 2` → megállás, ember dönt: a fázis nem kezd munkába.
- **`analyze_scan`** — a diagnózis 0. lépésében, az iteráció mappájával:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point analyze_scan \
    --round-dir specs/cycle-NN-<cycle-name>/analyze/iter-01
  ```

  `exit 1` → a kiírt `fixable-item: "<példány>: <id>"` tételek `<status:must_fix>` tételek: a riport táblájába kerülnek (az azonosítójuk `<példány>: <id>`), a célfázist a tétel szövege dönti el (a spec, a terv vagy a tasks hibája → `02-spec` / `03-plan` / `04-tasks`). `exit 2` → megállás, ember dönt.
- **`after_analyze`** — a lezárás előtt, a riport kapuja után, a záró commit előtt (`plugin-run.py --point after_analyze --cycle-dir …`) — `PASS`-nál és `<status:pass_training>`-nél is, `--stopped` nélkül; csak a `FAIL` ágon `--stopped`-dal (ott minden `FAIL_*` csak figyelmeztet). `exit 2` a nem `FAIL` ágon → nincs záró commit: ember dönt; a teendő után a pont újrahívható.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

## Folytatás megszakított futás után

```
1. Létezik analyze-report.md.
   → PASS, <status:pass_training> vagy FAIL: futtasd: analyze-gate-check.py specs/cycle-NN-<cycle-name> --rerun-check
     exit 1 (a dokumentumok változtak a `cycle-NN: 05-analyze` commit óta): új futás,
     `--archive-run`, friss riport. exit 0 vagy 2: PASS / <status:pass_training> → tovább a 06-ra;
     FAIL → jelezd a megrekedt állapotot, új futást csak megerősítéssel indíts.
   → IN_PROGRESS: a riport élő — a fejléc `<field:f_current_step>` sorából folytasd.
2. Nincs analyze-report.md → kezdd az elemzést a „Feladatod" szerint.
```

---

## Feladatod

Ellenőrizd, hogy a ciklus tervezési dokumentumai (`spec.md`, `plan.md`, `tasks.md`) **konzisztensek egymással és a `conventions.md`-vel**, és írd riportba, ami nem az. **Ne javíts és ne implementálj semmit.**

A diagnózis **5 kategóriában** keres problémát (az `as-analyzer` végzi, hatókör nélkül), a hatodik kategória a végrehajthatóság (`as-analyzer-exec`):

1. **Duplikációk** — ugyanaz a döntés többször; a `tasks.md` újra leírja a plan teszteset-lépéseit. **A spec kidolgozott artefaktumának szó szerinti átvétele a plan-be NEM duplikáció** (KX3).
2. **Ambiguitás** — vágy fogalmak, hiányzó mérőszámok, nem mérhető elfogadási feltétel.
3. **Alulspecifikáció** — hiányzó elfogadási feltétel, meghatározatlan komponens, taskhoz nem rendelhető plan-szekció.
4. **Konvenció-ütközések** — a `conventions.md`-vel szembeni eltérés.
5. **Lefedettségi hiányok** — követelmény ↔ task egymáshoz rendelés.

---

## Kontextus betöltési szabályok

- **Két elemzés, egyetlen üzenetben, párhuzamosan** (lásd „A két elemzés"). Mindkettő **kizárólag a strukturált megállapítás-listát adja vissza**.
- A rendszerpromptjukat a platform **telepített agent-definíciója** adja (`as-analyzer`, `as-analyzer-exec`) — a neveken hívd, ne keresd őket fájlként.

<!-- INCLUDE:shared/subagent-missing.md -->

- **Ha valamelyik elemzés nem fut le:** platform-korlátnál (kvóta, keret, limit) **ne próbáld újra** — STOP, a hibaüzenet szó szerint a kérdésbe; más hibánál **egyszer** újra, csak azt az egyet. Ha így sem fut, kérdezd meg a felhasználót, és a hiányzó kategóriákat nevezd meg. A fő ágensben végzett pótló diagnózist a riport fejlécében jelöld: **Diagnózis:** fő ágens (fallback) — <ok>.
- **A `*-input-from-prev.md` fájlok (IP1) is bemenetek:** a nyitott `[ ]` tétel lefedettségi hiány. A `validate-input-from-prev.md`-t és az `implement-input-from-prev.md`-t az 05 nem vizsgálja.

---

## Súlyossági besorolás — három szint

- **<status:must_fix>** — kötelező: rendes módban megállítja a ciklust; gyakorló módban nyitva marad, és a `06`-hoz kerül. Ide tartozik a mechanikus kapu minden blokkoló tétele (`G-NN`), és az az elemzés-tétel, amely megfelel a lenti zárt kritériumlista egyik pontjának, és a bizonyítékát is hozza.
- **<status:suggested>** — javasolt javítás, amely blokkolhat: gyakorló módban a riportban marad.
- **<status:nice_to_have>** — nem blokkoló finomítás: gyakorló módban a riportban marad.

**A `<status:must_fix>` zárt kritériumlistához kötött.** Egy elemzés-tétel csak akkor `<status:must_fix>`, ha megnevezi a kritériumot, és a `<field:f_evidence>` mezőben hozza az előírt `fájl:sor` konkrétumot; különben `<status:suggested>`.

| Kód | Kritérium | A `<field:f_evidence>` kötelező tartalma |
|---|---|---|
| `MK1` | lefedettségi rés — egy `DoD-NN` / követelmény nem jut el `[P-…]`-ig vagy taskig | a `DoD-NN` helye + a hiányzó láncszem |
| `MK2` | ellentmondó konkrétum — két dokumentum ugyanarra eltérő konkrét értéket mond | mindkét oldal `fájl:sor` + a két szó szerinti érték |
| `MK3` | végrehajthatatlan task | a task + a hiányzó elem + hogy nincs létrehozója |
| `MK4` | bizonyíthatatlan kész — egy `DoD-NN`-hez nincs a `07`-ben lefutó teszt | a `DoD-NN` + a hiányzó / nem eldönthető elem |
| `MK5` | kötelező szabály megsértése (`conventions.md` / `test-conventions.md`) | a szabály `fájl:sor`-a szó szerint + a sértő hely |
| `MK6` | veszélyes művelet védelem nélkül | a lépés + a hiányzó védelem |

**A kapu visszasorol.** A riport kapuja (`--report-only`, RC6) jelzi azt a `<status:must_fix>` elemzés-tételt, amelyből hiányzik az `MK` kód vagy a bizonyíték: ezt **`<status:suggested>`-be sorolod vissza**. A kapu saját tételei (`G-NN`) kód nélkül is `<status:must_fix>`-ek.

**A kategória marad.** Minden tétel viseli a kategóriáját; a táblában külön `Kategória` és `Súlyosság` oszlop van.

---

## 0. lépés — mechanikus kapu (`analyze-gate-check.py`)

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --emit-slices --iteration 1
```

_(A projekt gyökeréből futtatva a `--repo-root .` és a `--conventions conventions.md` alapérték jó. Az `--iteration 1` a kapu tételeit az `analyze/iter-01/gate-findings.md` kapu-naplóba is kiírja.)_

**A kimenet blokkjai:**
- **`## <status:must_fix>`** — a kapu blokkoló tételei (`G-NN`): a riport táblájába **szó szerint**, `kötelező` döntés-cellával.
- **`## <status:nice_to_have>`** — a kapu nem blokkoló javaslatai: `<status:nice_to_have>` súlyossággal.
- **`## <sec:coverage_matrix>`** — a riport „<sec:an_plan_coverage>" szakaszának generált tartalma; az `as-analyzer` bemenete is.
- **`## <sec:inventory>`** — **az `as-analyzer-exec` BEMENETE**, szó szerint add át.
- **`## <ui:mk_slices>` (SH1)** — a szeletek útvonala (`analyze/slices/s1-dup-underspec.md`, `s2-coverage.md`, `s3-conventions.md`); az `as-analyzer` bemenete — **az útvonalat add meg, ne a tartalmat.**

**Kilépő kód:** `0` vagy `1` → indítsd a két elemzést; `2` → használati hiba, STOP.

**A teljes gyakorló profil.** Ez a futás nem használ lenyomatot, és a teljes gyakorló profillal mér: amit a tervezési fázisok kapuja `<status:suggested>`-re fokozott le, az itt `<status:must_fix>`-ként jön vissza.

---

## Kategória → célfázis

A tétel `<field:f_target_phase>` mezője — a gyakorló változat nem javít, de a riport és a `06` ebből tudja, hová tartozna a javítás:

| Kategória | Célfázis |
|---|---|
| Duplikáció | 03 (tervezési szintű), 04 (task-szintű) |
| Ambiguitás | 03 (technikai döntés), 02 (viselkedési) |
| Alulspecifikáció | 03 (meghatározatlan komponens), 02 (hiányzó elfogadási feltétel) |
| Konvenció-ütközés | 03 (enyhe), 00 (súlyos — a felhasználónak: <!-- INCLUDE:lang/conventions-redirect.md#parancs -->) |
| Lefedettségi hiány | 04; nyitott `*-input-from-prev.md` tételnél a fogyasztó fázis (02 / 03 / 04) |
| Plan-hivatkozás hibája, `T5` placeholder, `TT1`, `T6`, `TI2`, `TX1` | **04** |
| Hiányzó `[P-…]` azonosító, `TS1`–`TS8`, `TA1`, `TI1`, `WY1`, `EV1`–`EV5`, `V1`/`V2`, `G1`, `C7` | **03** |
| Scope-túlnyúlás (`SC2`/`SC3`) | **02** (kell a képesség) vagy **03** (nem kell) |
| Hiányzó/duplikált `DoD-NN` | **02** |
| Útvonal-formátum (`R1`) | a dokumentum gazdája: **02 / 03 / 04** |

---

## Élő riport (AR1)

Az `analyze-report.md` az **első összefésült diagnózis után azonnal** elkészül, `IN_PROGRESS` státusszal. Az egyetlen kör a `### <sec:an_iteration> 1` alfejezetbe ír (a `## <sec:loop_log>` alatt): `#### <sec:an_checks_run>` (a hét ellenőrzés, alatta az `##### <sec:an_exec_checks>` nyolc sora) · `#### <sec:an_findings>` · `#### <sec:an_details>`. A `#### <sec:an_fix>` blokk és a 2. iteráció elmarad. A sablon összefoglaló-mintája négy elemzést és több iterációt említ — gyakorló módban az összefoglaló a **két** elemzést és az egy kört nevezi meg, és kimondja, hány `<status:must_fix>` maradt nyitva.

**A tétel szövege — laikus olvasónak is érthető:** teljes mondatok, minden azonosító az első említéskor a jelentésével, szabálykód a szövegben nem áll. A részletes blokk mezői: **`<field:f_evidence>`** (a `<status:must_fix>`-nél) vagy **`<field:f_contradiction>`** — mindkét oldal `fájl:sor`-ral; **`<field:f_why_blocks>`** / **`<field:f_why_may_block>`** — a következmény a `06` vagy a `07` szemszögéből; **`<field:f_how_correct>`** — a javítási javaslat; **`<field:f_target_phase>`** — `02-spec` / `03-plan` / `04-tasks`.

**Szó szerinti átvétel.** A tétel szövegét az elemzés írja; te **szó szerint** veszed át. Két azonos találatnál az egyiket tartod meg, a másik azonosítóját a megtartott sor `Azonosító` cellájába írod.

**A döntés-oszlop:** a `<status:must_fix>` sor `kötelező`, minden más `[ ]` — gyakorló módban nincs javítás, tehát kiválasztás sincs.

---

## A gyakorló menet — egy kör

0. **Diagnózis.** Mechanikus kapu `--emit-slices --iteration 1`-gyel (0. lépés), mellette az `analyze_scan` pont, majd **a két elemzés egyetlen üzenetben** (lásd „A két elemzés"). Összefésülés, a `### <sec:an_iteration> 1` alfejezet; a riport `IN_PROGRESS` státusszal elkészül.
1. **A riport kapuja.** Futtatd: `analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only`. A visszasorolandó tételt (RC6) tedd `<status:suggested>`-be, a többi jelzett hibát javítsd a riportban, és futtasd újra, amíg tiszta (a hibát a kapu kimenete szerint javítod, a scriptek forrását nem olvasod).
2. **Zárás.** Nincs `<status:must_fix>` → „Státusz kezelés → PASS". Maradt → „Státusz kezelés → <status:pass_training>". A tervezési dokumentumokhoz nem nyúlsz, fixert nem indítasz, a `<status:suggested>` / `<status:nice_to_have>` tételek a riportban maradnak.

### A két elemzés — párhuzamos indítás és összefésülés

**Egyetlen üzenetben indítsd őket**, hogy párhuzamosan fussanak:

| Elemzés | Definíció | Kategóriák | Bemenete | Prefix |
|---|---|---|---|---|
| hatókör nélkül | `as-analyzer` | **1–5.** | a három szelet útvonala (`analyze/slices/s1-dup-underspec.md`, `s2-coverage.md`, `s3-conventions.md`) + a kapu **generált lefedettségi blokkja** + az átadó fájlok + `cycle-design-input.md` | kategóriánként: 1. és 3. → `AF-NN`, 2. és 5. → `AC-NN`, 4. → `AN-NN` |
| végrehajthatóság | `as-analyzer-exec` | **6.** | `plan.md` + `tasks.md` + a kapu **`## <sec:inventory>`** blokkja | `AX-NN` |

- Az `as-analyzer` indító üzenete kimondja: **hatókör nincs megadva** — mind az öt kategóriát vizsgálja —, és az **azonosító-prefix a kategóriából** jön a fenti tábla szerint (a riport kapuja ezeket a prefixeket ismeri).
- Ha a BR1 behozott valamit, **mindkét** elemzés megkapja a rebase-fájllistát, fókuszként (a hatókör nem szűkül).
- **Összefésülés:** a két elemzés és a kapu tételei **egy táblába** (`#### <sec:an_findings>`), mindegyik a saját azonosítójával — egy sem tűnhet el (RC4). Duplikátumnál a specifikusabbat tartod meg (jellemzően az `AX-NN`-t). A `Checks run` hét sora (a hat kategória + a mechanikus kapu) és az `##### <sec:an_exec_checks>` nyolc sora kitöltve; hibánál a cella a megállapítás azonosítójára mutat.
- Ha az egyik elemzés hibára fut, a `Checks run` sorában `✗` áll, és csak azt indítod újra. Diagnózis nélküli kategóriával sem `PASS`, sem `<status:pass_training>` nem adható.

---

## analyze-report.md struktúra

Hozd létre / frissítsd a `specs/cycle-NN-<cycle-name>/analyze/analyze-report.md` fájlt (relatív útvonal-formátum, `file://` tilos). A `<field:f_status>` sor gyakorló módban `PASS`, `<status:pass_training>` vagy `FAIL`; az `<field:f_iterations>` sor `1 / 1`:

```md
<!-- INCLUDE:lang/05-analyze.md#analyze-report-struktura -->
```

---

## Az `implement-input-from-prev.md` — a nyitva maradt tételek a `06`-nak

Csak **gyakorló elfogadásnál** jön létre (IP1, *A fázisok közötti átadás*): a ciklus mappájában, minden nyitva maradt `<status:must_fix>` tétel egy nyitott (`[ ]`) sor, a riport azonosítójával, a javítási javaslattal és a célfázissal. A riport kapuja ellenőrzi, hogy mind benne van.

```md
# Cycle NN: <cím> — implement bemenet korábbi fázisból

- [ ] I01 — `AX-01` · <a tétel röviden> · **javítási javaslat:** <a riport `<field:f_how_correct>` mezője, szó szerint> · **célfázis:** 04-tasks _(forrás: 05-analyze)_
```

---

## Minőségellenőrzés — a jelentés lezárása előtt

A lezárás előtti ellenőrzést a riport kapuja gépiesen végzi (`analyze-gate-check.py --report-only`, RC1–RC10) — minden záró ágon kötelező. `PASS` és `<status:pass_training>` mellett a `Checks run` táblájának mind a hét sora `✓` (RC9). A fejléc öt sora kitöltve (RC8), köztük az `<field:f_analyzed_state>`.

---

## Státusz kezelés

### PASS

A kör nem hozott `<status:must_fix>`-et.

Teendők **sorban**:
1. A riport: státusz `PASS`, `<field:f_current_step>` = `lezárva`, `<field:f_iterations>` = `1 / 1`, az alfejezet végén `Eredmény: PASS`, és az „<sec:an_plan_coverage>" szakasz a kapu-kimenetből.
1.a **A riport kapuja:**
   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only
   ```
   Ha `<status:must_fix>`-et ad, pótold a riportot, és futtasd újra, amíg tiszta.
2. **Előbb az `after_analyze` pont** (`exit 2`-nél nincs commit, ember dönt). **Egyetlen lezáró commit — kötelező**: a lenti záró üzenet `phase-commit.py --phase 05` hívása végzi.
3. A záró üzenet egy mondatban megnevezi, hány `<status:suggested>` / `<status:nice_to_have>` tétel maradt a riportban.
4. A záró üzenet:
<!-- INCLUDE:lang/05-analyze.md#zaro-uzenet -->
   > **Helyezd el az `analyze-report.md` közvetlen, kattintható linkjét** — a fázis saját mondatában, a `phase-commit.py` kimenete **előtt**.

### <status:pass_training>

A kör `<status:must_fix>`-et hozott: a ciklus gyakorló elfogadással megy tovább.

Teendők **sorban**:
1. **Az `implement-input-from-prev.md`** a ciklus mappájában, minden nyitva maradt `<status:must_fix>` tétellel (lásd fent).
2. A riport: státusz `<status:pass_training>`, `<field:f_current_step>` = `lezárva`, `<field:f_iterations>` = `1 / 1`, az alfejezet végén `Eredmény: <status:pass_training>`, az „<sec:an_plan_coverage>" szakasz a kapu-kimenetből; az összefoglaló kimondja, hány `<status:must_fix>` maradt nyitva, és hogy ezek rendes módban megállítanák a ciklust.
2.a **A riport kapuja:**
   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only
   ```
   Ha `<status:must_fix>`-et ad, pótold a riportot vagy az átadó fájlt, és futtasd újra, amíg tiszta.
3. **Előbb az `after_analyze` pont** — `--stopped` nélkül (`exit 2`-nél nincs commit, ember dönt). **Egyetlen lezáró commit — kötelező**: a lenti záró üzenet `phase-commit.py --phase 05` hívása végzi.
4. A záró üzenet a fázis saját mondata helyett: *„Az elemzés <n> Must fix tételt hagyott nyitva — rendes módban ezek megállítanák a ciklust; gyakorló módban a ciklus továbbmegy, a tételeket az implementálás megkapja (`implement-input-from-prev.md`)."* — utána a `phase-commit.py` kimenete, szó szerint (a farok a `06`-ot adja):
   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase 05 --cycle specs/cycle-NN-<cycle-name>
   ```
   > **Helyezd el az `analyze-report.md` és az `implement-input-from-prev.md` közvetlen, kattintható linkjét** — a fázis saját mondatában, a `phase-commit.py` kimenete **előtt**.

### FAIL

Csak akkor, ha a diagnózis nem teljes: egy elemzés az újraindítás után sem futott le, és a felhasználó a megállást választotta.

Teendők **sorban**:
1. A riport: státusz `FAIL`, `<field:f_current_step>` = `lezárva`, a `Checks run` táblában a le nem futott sor `✗`.
1.a **A riport kapuja:**
   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only
   ```
2. **Előbb az `after_analyze` pont `--stopped`-dal. Egyetlen lezáró commit — kötelező**, a záró farok nélkül:
   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase 05 --cycle specs/cycle-NN-<cycle-name> --no-close
   ```
3. Összefoglalás: melyik elemzés maradt ki és miért; a folytatás egy új `/as-analyze` futás.
   > **A válasz végén helyezd el az `analyze-report.md` közvetlen, kattintható linkjét.**

<!-- INCLUDE:shared/phase-commit.md -->

A fenti blokkban a `<FÁZIS-TAG>` értéke ebben a fázisban: **`05-analyze`**. A commit a fázis lezárásakor, egyszer történik; a futás alatt nincs köztes commit.

> **Megállási szabály (PC1):** ha az `analyze-report.md` státusza `PASS`, `<status:pass_training>` vagy `FAIL`, de a fázis-záró commit hiányzik (`git log -1 --oneline` nem a `cycle-NN: 05-analyze` commitot mutatja), **STOP** — először commitolj.

---

## Kérdezési szabályok

- Gyakorló módban a fázis **nem kérdez** a megállapításokról: nincs javítás, tehát nincs mit eldönteni.
- **Kérdés marad:** egy elemzés ismételt kiesése; egyszerre **egy** kérdés.
- Minden kérdés végén közvetlen, kattintható markdown link az érintett fájlra.
