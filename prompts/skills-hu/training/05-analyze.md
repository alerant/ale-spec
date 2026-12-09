---
phase: 05
name: as-analyze
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md státusz: <status:ready_for_implement>"
output:
  - "specs/cycle-NN-<name>/analyze/analyze-report.md (PASS / FAIL)"
  - "specs/cycle-NN-<name>/analyze/iter-NN/analyze-task.md (a javító lépés munkalistája)"
prev: as-write-tasks
next: as-implement
subagents:
  - "agents/as-analyzer.md"
  - "agents/as-analyzer-exec.md"
  - "agents/as-spec-fixer.md"
  - "agents/as-plan-fixer.md"
  - "agents/as-tasks-fixer.md"
shared:
  - "shared/targeted-reading.md"
  - "shared/phase-commit.md"
  - "shared/subagent-missing.md"
  - "shared/list-format.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/analyze-gate-check.py"
  - "scripts/write-scope-check.py"
---
# 05 — Analyze (gyakorló változat: két elemzés, egy javító lépés)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/training-decisions.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

---

> **Gyakorló változat.** Ez a keret gyakorló telepítése (`--training-mode`): az elemzés percek alatt lefut, ezért rövidebb, mint az éles változat — **két** párhuzamos elemzés a négy helyett, **egy** javító lépés célfázisonként, és ha javítás volt, egy rövid záró ellenőrzés a javított részekre. Éles projektben nem használható: a ciklus fájljainak elején ezt piros figyelmeztetés jelzi.

Spec driven development-ben fejlesztünk szoftvert. A fejlesztés ciklusokra van bontva. Minden ciklus egy önállóan lefejleszthető, önállóan tesztelhető részegysége a teljes implementációnak.

Ez a folyamat **5. fázisa (0–9)**: 0-init · 1-ciklusok · 2-spec · 3-plan · 4-tasks · **5-analyze ←** · 6-implement · 7-validate · 8-doc-sync · 9-merge.

---


<!-- INCLUDE:shared/list-format.md -->

## Cheat sheet

| Szekció | Egy mondatban |
|---|---|
| Előfeltétel | `tasks.md` = `<status:ready_for_implement>`, `conventions.md` létezik, tiszta munkafa. |
| Friss alap (BR1) | Ha a fő branch előrement a ciklus ága óta, a fázis **behozza** az analyze ELŐTT. Az eredményt a riport fejlécének `<field:f_analyzed_state>` sora rögzíti. |
| Szereped | **Orchestrátor (read-only):** tervezési dokumentumot nem szerkesztesz — vezényelsz, riportot írsz, kérdezel, státuszt fordítasz. |
| Két elemzés | Az 1. iteráció diagnózisa **két elemzést** futtat egyszerre: az `as-analyzer` subagentet **hatókör nélkül** (az 1–5. kategória) és az `as-analyzer-exec` subagentet (6. kategória, végrehajthatóság) — mellettük a mechanikus kapu. |
| Három súlyosság | `<status:must_fix>` (zárt kritériumlista, `MK1`–`MK6`, bizonyítékkal — kérdés nélkül javítandó) · `<status:suggested>` · `<status:nice_to_have>`. |
| A javítandók kiválasztása | Az 1. iteráció után a `<status:suggested>` és a `<status:nice_to_have>` tételekről **te döntesz**, a saját ajánlásod szerint — kérdés nélkül; a riport és a záró üzenet felsorolja a döntéseidet. |
| Egy javító lépés | Ha az iteráció task-listája nem üres: **célfázisonként egy** fixer-hívás (02 → 03 → 04 sorrendben), downstream re-deriválás nélkül, utána az írási határ és a mechanikus kapu egyszer. |
| Záró ellenőrzés | Javítás után a 2. iteráció: a mechanikus kapu a teljes ciklusra, a két elemzés csak a javított részekre (`--since HEAD`). Tiszta → `PASS`; új `<status:must_fix>` → `FAIL`, újabb javítás nélkül. |
| PASS / FAIL | `PASS`: nincs javítandó, vagy a záró ellenőrzés tiszta. `FAIL`: a javítás után is maradt `<status:must_fix>`. |
| Fázis-záró commit | **Kötelező, mindkét ágon** — a *Fázis-záró commit* szekció eljárása szerint (PC1). |

---

## Szereped: orchestrátor (read-only invariáns)

1. **Te magad nem szerkesztesz tervezési dokumentumot** (`spec.md`, `plan.md`, `tasks.md`). A tartalmi javítást a fixer-subagentek (= a 02/03/04 fázisok Fix-módja) végzik. Amit te írsz: az `analyze-report.md` és az iteráció task-listája (`analyze/iter-NN/analyze-task.md`); a tervezési dokumentumokon csak a **státusz-mezőt** fordítod (az `[analyze-loop]` marker fel- és levétele).
2. **A diagnózis az elemzéseké** (`as-analyzer`, `as-analyzer-exec`) és a mechanikus kapué. Te az összefésült megállapításokat írod a riportba, eldöntöd, mit javítunk, és levezényled az egyetlen javító lépést.

---

## Az analízis mappája (AD1)

Az analízis **minden** fájlja a ciklus `analyze/` almappájába kerül:

```
specs/cycle-NN-<cycle-name>/
├── spec.md · plan.md · tasks.md · *-questions.md      ← a tervezési dokumentumok (a fixerek írják)
└── analyze/
    ├── analyze-report.md    ← a diagnózis és az audit-nyom (te írod)
    ├── iter-01/
    │   ├── analyze-task.md  ← a javító lépés munkalistája (te írod)
    │   └── gate-findings.md ← a kapu-napló (a kapu írja)
    ├── iter-02/             ← csak a záró ellenőrzésnél
    └── slices/              ← a kapu `--emit-slices` kimenete; `.gitignore`-ral rejti magát
```

> **Régi ciklusok:** ha a `analyze-report.md` a ciklus **gyökerében** áll egy korábbi futásból, **mozgasd át** (`git mv`) az `analyze/` mappába a fázis elején, és a riportban jegyezd meg egy sorban.

---

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** ha a felhasználó megadott ciklust/fájlt, azt használd; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz.

1. **`conventions.md` létezés-ellenőrzés:** olvasd be a projekt gyökerében a `conventions.md`-t. Ha nem létezik, **STOP** — jelezd a felhasználónak, hogy térjenek vissza a `00` projekt-beállítás fázishoz (`/as-project-setup`), és ne folytasd.

2. **Tasks státusz:** olvasd be a `specs/cycle-NN-<cycle-name>/tasks.md` státuszát. **Ha nem `<status:ready_for_implement>`, STOP** — térjenek vissza a `04` tasks fázishoz. (Kivétel: `<status:ready_for_implement> [analyze-loop]` — egy korábbi futás szakadt meg, lásd „Folytatás megszakított futás után".)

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
- **`analyze_scan`** — mindkét iteráció 0. lépésében, az iteráció mappájával:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point analyze_scan \
    --round-dir specs/cycle-NN-<cycle-name>/analyze/iter-NN
  ```

  `exit 1` → a kiírt `fixable-item: "<példány>: <id>"` tételek `<status:must_fix>` tételek: az 1. iterációban a riport táblájába és a javító lépés munkalistájára kerülnek (az azonosítójuk `<példány>: <id>`), a célfázist a tétel szövege dönti el (a spec, a terv vagy a tasks hibája → `as-spec-fixer` / `as-plan-fixer` / `as-tasks-fixer`); ha egy tétel egyikhez sem sorolható, megállás (ember dönt). A záró ellenőrzésben `FAIL`-t adnak. `exit 2` → megállás, ember dönt.
- **`after_analyze`** — a lezárás előtt, a riport kapuja után: a PASS ágon a záró commit előtt (`plugin-run.py --point after_analyze --cycle-dir …`); a FAIL ágon `--stopped`-dal (ott minden `FAIL_*` csak figyelmeztet). `exit 2` a PASS ágon → nincs záró commit: ember dönt; a teendő után a pont újrahívható.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

## Folytatás megszakított futás után

```
1. Visel valamelyik tervezési dokumentum `[analyze-loop]` markert?
   → Igen → a javító lépés szakadt meg. Olvasd be az analyze/iter-01/analyze-task.md-t:
     a nyitott [ ] és a `javítás alatt` tételekkel indítsd újra ugyanazt a fixert
     (a már megtett javítást a fixer javítottként jelenti); nyitott *-questions.md
     kérdést előbb te válaszolsz meg. Utána folytasd a „Gyakorló menet" 4. pontjától.
2. Nincs marker, de létezik analyze-report.md.
   → PASS vagy FAIL: futtasd: analyze-gate-check.py specs/cycle-NN-<cycle-name> --rerun-check
     exit 1 (a dokumentumok változtak a `cycle-NN: 05-analyze` commit óta): új futás,
     `--archive-run`, friss riport. exit 0 vagy 2: PASS → tovább a 06-ra; FAIL → jelezd
     a megrekedt állapotot, új futást csak megerősítéssel indíts.
   → IN_PROGRESS: a riport élő — a fejléc `<field:f_current_step>` sorából folytasd;
     a már kitöltött döntés-oszlopot ne kérdezd újra.
3. Nincs analyze-report.md és nincs marker → kezdd az elemzést a „Feladatod" szerint.
```

---

## Feladatod

Ellenőrizd, hogy a ciklus tervezési dokumentumai (`spec.md`, `plan.md`, `tasks.md`) **konzisztensek egymással és a `conventions.md`-vel**, és ha nem, vezényeld le **egy** javító lépést. **Ne implementálj semmit.**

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
- A fixer-subagenteket a telepített definíciójuk nevén indítod (`as-spec-fixer`, `as-plan-fixer`, `as-tasks-fixer`).
- **A `*-input-from-prev.md` fájlok (IP1) is bemenetek:** a nyitott `[ ]` tétel lefedettségi hiány. A `validate-input-from-prev.md`-t az 05 nem vizsgálja.

---

## Súlyossági besorolás — három szint

- **<status:must_fix>** — kötelező: **kérdés nélkül** javítandó. Ide tartozik a mechanikus kapu minden blokkoló tétele (`G-NN`), és az az elemzés-tétel, amely megfelel a lenti zárt kritériumlista egyik pontjának, és a bizonyítékát is hozza.
- **<status:suggested>** — javasolt javítás, amely blokkolhat: gyakorló módban te döntesz róla.
- **<status:nice_to_have>** — nem blokkoló finomítás: gyakorló módban te döntesz róla.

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
python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --emit-slices --iteration <N>
```

_(A projekt gyökeréből futtatva a `--repo-root .` és a `--conventions conventions.md` alapérték jó. Az `--iteration <N>` az iteráció sorszáma: a kapu a tételeit az `analyze/iter-NN/gate-findings.md` kapu-naplóba is kiírja. A javítás utáni egyszeri futáson az `--iteration` **nem** kell; a záró ellenőrzésben a hívás kiegészül a `--since HEAD` kapcsolóval.)_

**A kimenet blokkjai:**
- **`## <status:must_fix>`** — a kapu blokkoló tételei (`G-NN`): az iteráció táblájába **szó szerint**, `kötelező` döntés-cellával.
- **`## <status:nice_to_have>`** — a kapu nem blokkoló javaslatai: `<status:nice_to_have>` súlyossággal.
- **`## <sec:coverage_matrix>`** — a riport „<sec:an_plan_coverage>" szakaszának generált tartalma; az `as-analyzer` bemenete is.
- **`## <sec:inventory>`** — **az `as-analyzer-exec` BEMENETE**, szó szerint add át.
- **`## <ui:mk_slices>` (SH1)** — a szeletek útvonala (`analyze/slices/s1-dup-underspec.md`, `s2-coverage.md`, `s3-conventions.md`); az `as-analyzer` bemenete — **az útvonalat add meg, ne a tartalmat.**

**Kilépő kód:** `0` vagy `1` → indítsd a két elemzést; `2` → használati hiba, STOP.

---

## FAIL — kategória → célfázis leképezés

| Kategória | Célfázis (fixer) |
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

Súlyos konvenció-ütközés (`00`) → nem javítasz: a riport `FAIL`, és a felhasználó dönt a `conventions.md`-ről.

---

## Élő riport (AR1)

Az `analyze-report.md` az **első összefésült diagnózis után azonnal** elkészül — az első fixer indítása előtt —, `IN_PROGRESS` státusszal, és minden lépésnél frissül. Minden iteráció a saját alfejezetébe ír (`### <sec:an_iteration> N` a `## <sec:loop_log>` alatt): `#### <sec:an_checks_run>` (a hét ellenőrzés, alatta az `##### <sec:an_exec_checks>` nyolc sora) · `#### <sec:an_findings>` · `#### <sec:an_details>` · `#### <sec:an_fix>`. **A lezárt iteráció alfejezete nem íródik át.** A sablon összefoglaló-mintája négy elemzést említ — gyakorló módban az összefoglaló a **két** elemzést nevezi meg.

**A tétel szövege — laikus olvasónak is érthető:** teljes mondatok, minden azonosító az első említéskor a jelentésével, szabálykód a szövegben nem áll. A részletes blokk mezői: **`<field:f_evidence>`** (a `<status:must_fix>`-nél) vagy **`<field:f_contradiction>`** — mindkét oldal `fájl:sor`-ral; **`<field:f_why_blocks>`** / **`<field:f_why_may_block>`** — a következmény a `06` vagy a `07` szemszögéből; **`<field:f_how_correct>`** — a célállapot (ha valódi döntés kell, a döntendő kérdés); **`<field:f_target_phase>`** — `02-spec` / `03-plan` / `04-tasks`.

**Szó szerinti átvétel.** A tétel szövegét az elemzés írja; te **szó szerint** veszed át. Két azonos találatnál az egyiket tartod meg, a másik azonosítóját a megtartott sor `Azonosító` cellájába írod.

---

## A javítandók kiválasztása — a modell dönt

Az 1. iteráció után — a riport frissítése és a riport kapuja után — **kérdés nélkül** te döntöd el, mely `<status:suggested>` / `<status:nice_to_have>` tételeket javítjuk: a saját ajánlásod a döntés (`JAVÍTSUK` → `[x]`, `MARADHAT` → `[ ]`). A döntés a tábla utolsó oszlopába kerül (`[x]` / `[ ]`), és a riport `#### <sec:an_fix>` blokkja egy-egy sorban az indokát is megnevezi. A task-listára a `kötelező` és az `[x]` sorok kerülnek.

**Nincs mit eldönteni,** ha csak `<status:must_fix>` tétel van, vagy egy sincs. **A záró ellenőrzés (2. iteráció) nem dönt újra:** az új `<status:suggested>` / `<status:nice_to_have>` tételei `[ ]` cellával kerülnek a táblába — a gyakorló mód egy javító lépést enged —, és a záró üzenet egy mondatban megnevezi őket.

```
[A MODELL DÖNTÉSE · gyakorló mód]
Az elemzés <n> javasolt tételt talált (a <k> Must fix tételt kérdés nélkül javítom). A döntésem:

1. AF-02 · Suggested · 03-plan · <egy mondat: mi mond ellent minek>
   Döntés: JAVÍTSUK — <fél mondat: mi romlana el az implementációban>
2. AN-05 · Nice to have · 03-plan · <egy mondat>
   Döntés: MARADHAT — <fél mondat>
```

Ez a lista a futás közbeni üzenetedben áll (megállás nélkül folytatod a javító lépéssel), és a záró üzenet döntés-táblájába is bekerül, az `analyze-report.md` közvetlen, kattintható linkjével.

### Az iteráció task-listája: `analyze/iter-NN/analyze-task.md`

Pontosan az iteráció `kötelező` és `[x]` sorai (RC1); a `<field:f_what_to_do>` mező a riport `<field:f_how_correct>` mezőjét veszi át, szó szerint. Az egyetlen írója te vagy. Állapotai: `nyitott` · `javítás alatt` · `kérdés (<FÁZIS>/K<nn>)` · `kész` (`[x]`). A lezárt iteráció listája nem íródik át.

---

## A gyakorló menet

0. **Diagnózis — 1. iteráció.** Mechanikus kapu `--emit-slices --iteration 1`-gyel (0. lépés), mellette az `analyze_scan` pont, majd **a két elemzés egyetlen üzenetben** (lásd „A két elemzés"). Összefésülés, az iteráció alfejezete; ha a riport még nem létezik, **most hozd létre** `IN_PROGRESS` státusszal.
1. **A riport kapuja + a javítandók kiválasztása.** Futtasd: `analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only`. A visszasorolandó tételt (RC6) tedd `<status:suggested>`-be, a többi jelzett hibát javítsd a riportban, és futtasd újra, amíg tiszta (a hibát a kapu kimenete szerint javítod, a scriptek forrását nem olvasod). Utána döntsd el a javítandókat (*A javítandók kiválasztása*), írd a döntést a táblába, és írd meg az iteráció task-listáját. **Üres task-lista** → ugrás a „Státusz kezelés → PASS"-ra.
2. **A javító lépés — célfázisonként egy fixer.** A task-lista tételeinek célfázisai (a fenti leképezés szerint) adják, mely fixerek futnak: `as-spec-fixer` (02), `as-plan-fixer` (03), `as-tasks-fixer` (04) — **mindegyik legfeljebb egyszer**, a legkorábbi célfázissal kezdve, egymás után. Minden fixer előtt: az érintett dokumentum státusza `<fázis nem-kész státusza> [analyze-loop]`; a riport `<field:f_current_step>` sora és a task-listán a tételek `javítás alatt`. A fixer bemenete **szó szerint, saját kiegészítés nélkül:** a rá szűrt tételek az azonosítókkal + a riport részletes blokkja + a célfázis dokumentumai; egy mondat, hogy a `fájl:sor` hivatkozások elavulhatnak. **Downstream re-deriválás nincs:** a fixer `downstream-hatás: van` jelzését az iteráció `#### <sec:an_fix>` blokkjába jegyzed, a záró ellenőrzés méri.
3. **Írási határ — minden fixer után (WB1):**

   ```bash
   python3 <platform-scripts-mappa>/write-scope-check.py specs/cycle-NN-<cycle-name> --phase 05-analyze
   ```

   `exit 0` → tovább; `exit 1` → **STOP**, a listázott fájlokról egyenként kérdezz:

     <!-- INCLUDE:lang/write-boundary.md#WB3-fajl-kerdes -->

   A felhasználó saját módosítása marad (`--keep <fájl>`); a fixeré visszaáll a script `Alap:` sorában álló commit állapotára. `exit 2` → írd ki a hibát, és kérdezz.
4. **Kérdés és teljesség.** Ha a fixer nyitott kérdést jelentett (`Knn` a `*-questions.md`-ben): **te válaszolod meg** a saját ajánlásod szerint — a kérdés `[x]`, a válasz után `<status:training_model_decision>` —, és indítsd újra **ugyanazt** a fixert — ez ugyanannak a javító lépésnek a része. Minden átadott azonosítónak meg kell jelennie javítottként, kérdésként vagy „nem tudtam kezelni" indoklással; a némán hiányzót kérdezd vissza a fixertől. A tételek a task-listán `[x]` + `kész`; a „nem tudtam kezelni" tétel nyitva marad → `FAIL`.
5. **A mechanikus kapu egyszer — a javítás után.** `analyze-gate-check.py specs/cycle-NN-<cycle-name> --emit-slices` (`--iteration` nélkül). Van `<status:must_fix>` → **`FAIL`**, további fixer-hívás nélkül (a tételeket az iteráció `#### <sec:an_fix>` blokkjába írod). Nincs → írd meg az iteráció `#### <sec:an_fix>` blokkját (`Eredmény: záró ellenőrzés → <sec:an_iteration> 2`).
6. **Záró ellenőrzés — 2. iteráció.** A mechanikus kapu `--emit-slices --since HEAD --iteration 2` (a teljes ciklusra mér, a szeletek a javított sorokra szűkülnek — a futás alatt nincs commit, a `HEAD` óta változott sorok épp a javítások), mellette az `analyze_scan` pont, majd a két elemzés **egyetlen üzenetben**: az `as-analyzer` a szűkített szeletekkel, az `as-analyzer-exec` a leltárral és a `git diff -- specs/cycle-NN-<cycle-name>/` kimenetével mint hatókörrel (csak a változott részek). Mindkettő megkapja az 1. iteráció tábláját: a javított tételt igazolja, és egy újra megtalált tételnél ugyanazt az azonosítót használja. Az iteráció alfejezete teljes (`Checks run` hét sora). Új vagy visszatérő `<status:must_fix>` → **`FAIL`**; különben **`PASS`**.

### A két elemzés — párhuzamos indítás és összefésülés

**Egyetlen üzenetben indítsd őket**, hogy párhuzamosan fussanak:

| Elemzés | Definíció | Kategóriák | Bemenete | Prefix |
|---|---|---|---|---|
| hatókör nélkül | `as-analyzer` | **1–5.** | a három szelet útvonala (`analyze/slices/s1-dup-underspec.md`, `s2-coverage.md`, `s3-conventions.md`) + a kapu **generált lefedettségi blokkja** + az átadó fájlok + `cycle-design-input.md` | kategóriánként: 1. és 3. → `AF-NN`, 2. és 5. → `AC-NN`, 4. → `AN-NN` |
| végrehajthatóság | `as-analyzer-exec` | **6.** | `plan.md` + `tasks.md` + a kapu **`## <sec:inventory>`** blokkja | `AX-NN` |

- Az `as-analyzer` indító üzenete kimondja: **hatókör nincs megadva** — mind az öt kategóriát vizsgálja —, és az **azonosító-prefix a kategóriából** jön a fenti tábla szerint (a riport kapuja ezeket a prefixeket ismeri).
- Ha a BR1 behozott valamit, **mindkét** elemzés megkapja a rebase-fájllistát, fókuszként (a hatókör nem szűkül).
- **Összefésülés:** a két elemzés és a kapu tételei **egy táblába** (`#### <sec:an_findings>`), mindegyik a saját azonosítójával — egy sem tűnhet el (RC4). Duplikátumnál a specifikusabbat tartod meg (jellemzően az `AX-NN`-t). A `Checks run` hét sora (a hat kategória + a mechanikus kapu) és az `##### <sec:an_exec_checks>` nyolc sora kitöltve; hibánál a cella a megállapítás azonosítójára mutat.
- Ha az egyik elemzés hibára fut, a `Checks run` sorában `✗` áll, és csak azt indítod újra. Diagnózis nélküli kategóriával `PASS` nem adható.

---

## Fázis-fejléces kérdésformátum

```
[<FÁZIS> · gyakorló mód · <FÁZIS>/<Knn>]
<kérdés szövege>
```

- **Fázis:** `SPEC` / `PLAN` / `TASKS`; a **fájlokban** a kérdés sima `Knn` marad.

Gyakorló módban a fixer kérdéseit nem teszed fel: ezzel a fejléccel azonosítod őket a döntés-táblában, mellettük a válaszod, és egy közvetlen, kattintható link az érintett `*-questions.md`-re.

---

## analyze-report.md struktúra

Hozd létre / frissítsd a `specs/cycle-NN-<cycle-name>/analyze/analyze-report.md` fájlt (relatív útvonal-formátum, `file://` tilos). Az `<field:f_iterations>` sor gyakorló módban `1 / 1` (nem volt javítás) vagy `2 / 2` (javítás és záró ellenőrzés):

```md
<!-- INCLUDE:lang/05-analyze.md#analyze-report-struktura -->
```

---

## analyze-task.md struktúra

```md
<!-- INCLUDE:lang/05-analyze.md#analyze-task-struktura -->
```

---

## Minőségellenőrzés — a jelentés lezárása előtt

A lezárás előtti ellenőrzést a riport kapuja gépiesen végzi (`analyze-gate-check.py --report-only`, RC1–RC10) — mindkét záró ágon kötelező. `PASS` mellett a lezáró iteráció `Checks run` táblájának mind a hét sora `✓` (RC9), és a lezáró iterációban nincs javítandó tétel. A fejléc öt sora kitöltve (RC8), köztük az `<field:f_analyzed_state>`.

---

## Státusz kezelés

### PASS

Az 1. iteráció task-listája üres, vagy a záró ellenőrzés nem hozott `<status:must_fix>`-et.

Teendők **sorban**:
1. A riport: státusz `PASS`, `<field:f_current_step>` = `lezárva`, az `<field:f_iterations>` sor kitöltve, a lezáró iteráció alfejezete (`Eredmény: PASS`), és az „<sec:an_plan_coverage>" szakasz a lezáró iteráció kapu-kimenetéből.
1.a **A riport kapuja:**
   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only
   ```
   Ha `<status:must_fix>`-et ad, pótold a riportot, és futtasd újra, amíg tiszta.
2. **Vedd le az `[analyze-loop]` markert** minden érintett dokumentumról; a fixerek a fázis valódi záró-státuszát adták (`<status:ready_for_plan>` / `<status:ready_for_tasks>` / `<status:ready_for_implement>`) — ellenőrizd.
3. **Előbb az `after_analyze` pont** (`exit 2`-nél nincs commit, ember dönt). **Egyetlen lezáró commit — kötelező**: a lenti záró üzenet `phase-commit.py --phase 05` hívása végzi.
4. A záró üzenet a döntés-táblával kezdődik: a javítandók kiválasztása és a fixer-kérdésekre adott válaszaid (a kérdés · a döntés · egy szó indok); ha a záró ellenőrzés `[ ]` tételt hozott, egy mondatban mondd meg, hányat.
5. A záró üzenet:
<!-- INCLUDE:lang/05-analyze.md#zaro-uzenet -->
   > **Helyezd el az `analyze-report.md` közvetlen, kattintható linkjét** — a fázis saját mondatában, a `phase-commit.py` kimenete **előtt**.

### FAIL

A javító lépés után is maradt `<status:must_fix>` (a mechanikus kapuban vagy a záró ellenőrzésben), egy tétel „nem tudtam kezelni" maradt, vagy súlyos konvenció-ütközés `00`-ra mutat.

Teendők **sorban**:
1. A riport: státusz `FAIL`, `<field:f_current_step>` = `lezárva`, az `<field:f_iterations>` sor kitöltve, az utolsó iteráció `#### <sec:an_fix>` blokkjában a megmaradt tételek.
1.a **A riport kapuja:**
   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only
   ```
2. **Hagyd rajta az `[analyze-loop]` markert** az érintett dokumentumokon.
3. **Előbb az `after_analyze` pont `--stopped`-dal. Egyetlen lezáró commit — kötelező**, a záró farok nélkül:
   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase 05 --cycle specs/cycle-NN-<cycle-name> --no-close
   ```
4. Összefoglalás + kérdés: melyik tétel maradt és miért, és hogyan folytassák (kézi javítás az adott fázisban, a teljes `/as-analyze` egy éles telepítésben, a `conventions.md` felülvizsgálata).
   > **A válasz végén helyezd el az `analyze-report.md` közvetlen, kattintható linkjét.**

<!-- INCLUDE:shared/phase-commit.md -->

A fenti blokkban a `<FÁZIS-TAG>` értéke ebben a fázisban: **`05-analyze`**. A commit a fázis lezárásakor, egyszer történik, mindkét ágon; a futás alatt nincs köztes commit.

> **Megállási szabály (PC1):** ha az `analyze-report.md` státusza `PASS` vagy `FAIL`, de a fázis-záró commit hiányzik (`git log -1 --oneline` nem a `cycle-NN: 05-analyze` commitot mutatja), **STOP** — először commitolj.

---

## Kérdezési szabályok

- Gyakorló módban a javítandókat és a fixer kérdéseit **te döntöd el** — ezekről nem kérdezel.
- **Kérdés marad:** az írási határ (WB1/WB3 — a felhasználó saját módosítását védi), egy elemzés ismételt kiesése, a súlyos konvenció-ütközés és a `FAIL` utáni folytatás; egyszerre **egy** kérdés.
- Minden kérdés végén közvetlen, kattintható markdown link az érintett fájlra.
