---
phase: 05
name: as-analyze
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md státusz: <status:ready_for_implement>"
output:
  - "specs/cycle-NN-<name>/analyze/analyze-report.md (PASS / FAIL)"
  - "specs/cycle-NN-<name>/analyze/iter-NN/analyze-task.md (iterációnként: a kötelező javítások és amit a felhasználó kért)"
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
# 05 — Analyze (kereszt-fázisos konzisztencia ellenőrzés + önjavító hurok)
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

---

Spec driven development-ben fejlesztünk szoftvert. A fejlesztés ciklusokra van bontva. Minden ciklus egy önállóan lefejleszthető, önállóan tesztelhető részegysége a teljes implementációnak.

Ez a folyamat **5. fázisa (0–9)**: 0-init · 1-ciklusok · 2-spec · 3-plan · 4-tasks · **5-analyze ←** · 6-implement · 7-validate · 8-doc-sync · 9-merge.

---


<!-- INCLUDE:shared/list-format.md -->

## Cheat sheet

| Szekció | Egy mondatban |
|---|---|
| Előfeltétel | `tasks.md` = `<status:ready_for_implement>`, `conventions.md` létezik, tiszta munkafa. |
| Friss alap (BR1) | Ha a fő branch előrement a ciklus ága óta, a fázis **behozza** (rebase / merge a push-állapot szerint) az analyze ELŐTT — különben elavult fán elemezne. Ha nem ment előre, az előzményhez nem nyúl. Az eredményt a riport fejlécének `<field:f_analyzed_state>` sora rögzíti. |
| Szereped | **Orchestrátor (read-only):** te magad tervezési dokumentumot nem szerkesztesz — vezényelsz, riportot írsz, kérdezel, státuszt fordítasz. |
| Iteráció | Egy iteráció = **egy diagnózis + a felhasználó döntése + a javítás**. Minden újraelemzés új iterációt nyit; a `max X = 3` ezeket számolja. |
| Mechanikus kapu | Minden diagnózis előtt `analyze-gate-check.py --emit-slices --iteration N`: a kapu tételei `G-NN` azonosítóval jönnek (a blokkolók `<status:must_fix>`, a többi `<status:nice_to_have>`), a `## <sec:inventory>` blokkja az `as-analyzer-exec` bemenete (AG3), a `--emit-slices` kimetszi a három szemantikai elemzés szeletét (SH1). |
| Négy elemzés | Minden iteráció **négy elemzést** futtat egyszerre: háromszor az `as-analyzer` subagentet (`s1-dup-underspec` = duplikáció és alulspecifikáció, `s2-coverage` = ambiguitás és lefedettség, `s3-conventions` = konvenció-ütközés), plusz az `as-analyzer-exec` subagentet (végrehajthatóság) — te a négy listát és a kapuét fésülöd össze. |
| Három súlyosság | `<status:must_fix>` (zárt kritériumlista, `MK1`–`MK6`, bizonyítékkal — a hurok kérdés nélkül javítja) · `<status:suggested>` (javasolt, blokkolhat) · `<status:nice_to_have>` (nem blokkoló finomítás). A címkék nem fordítódnak. |
| A felhasználó döntése | Minden diagnózis után a felhasználó **csak a `<status:suggested>` és a `<status:nice_to_have>` tételekről** dönt, egy üzenetben, a te ajánlásoddal. A döntés a riport táblájának utolsó oszlopába kerül, és utána nem változik. |
| Élő riport (AR1) | Az `analyze-report.md` **az első diagnózis után azonnal** elkészül `IN_PROGRESS` státusszal; minden iteráció a `## <sec:loop_log>` alatt saját alfejezetet kap (`Checks run` · megállapítás-tábla · részletek · javítás). A lezárt iteráció nem íródik át. A riport kapuja (`analyze-gate-check.py --report-only`) minden iteráció táblája után és a lezáráskor fut. |
| Az iteráció task-listája | `analyze/iter-NN/analyze-task.md`: pontosan az iteráció `kötelező` és `[x]` sorai. A fixerek **kizárólag** ebből kapnak munkát; egy iteráción belül a hurok nem kérdez — végigmegy a listán. |
| Analízis-mappa (AD1) | Az analízis **minden** fájlja a `specs/cycle-NN-<cycle-name>/analyze/` almappában él: `analyze-report.md`, `iter-NN/` (task-lista + kapu-napló), `slices/`. |
| Fixer-subagentek | A javítást a `agents/{spec,plan,tasks}-fixer.md` wrapperek végzik (= 02/03/04 fázis Fix-módja); ők írják a tervezési dokumentumokat, és visszatérés előtt **maguk futtatják a mechanikus kaput** (GS1). Ha minden javítandó tétel lokális, a fixerek **egyetlen üzenetben, párhuzamosan** indulnak (LF1). |
| FAIL | **Önjavító hurok:** legkorábbi érintett célfázis → fixer-subagent → downstream re-deriválás (`02→03→04`) → újraelemzés (új iteráció), amíg PASS — legfeljebb `max X = 3` iteráció. |
| Két javítás után is visszajövő hiba | Ha egy tételt a fixer két egymást követő iterációban javította, és az elemzés mindkétszer újra megtalálta, a tábla cellája „döntésed kell": a hurok megáll, és a felhasználót kérdezed. |
| Kérdés-megállás | Ha a fixer nyitott kérdést jelentett: az orchestrátor (te) kérdezed a felhasználót `FÁZIS/Knn` fejléccel, beírod a választ, újraindítod a fixert — a hurok **folytatódik** (nem hiba). |
| PASS | A lezáró iteráció nem hozott javítandót, és minden iteráció task-listáján minden tétel kész. Tovább a 06-implement fázisra. Commit: a hurok végén egyetlen `cycle-NN: 05-analyze`. |
| Fázis-záró commit | **Kötelező, minden lezáró ágon** (PASS és FAIL egyaránt) — a *Fázis-záró commit* szekció eljárása szerint (PC1). Commit nélkül a fázis nincs lezárva. |

---

## Szereped: orchestrátor (read-only invariáns)

A `05-analyze` egy **vezénylő** fázis. Két dolgot tarts észben végig:

1. **Te magad nem szerkesztesz tervezési dokumentumot** (`spec.md`, `plan.md`, `tasks.md`). Minden tartalmi javítást a fixer-subagentek (= a 02/03/04 fázisok Fix-módja) végeznek. Amit te írsz: az `analyze-report.md` és az iterációk task-listái (`analyze/iter-NN/analyze-task.md`); az egyetlen közvetlen módosításod a tervezési dokumentumokon a **státusz-mező fordítása** (a `[analyze-loop]` marker fel- és levétele, lásd lent).
2. **A read-only diagnózis az elemzéseké** (`as-analyzer` × 3 hatókör + `as-analyzer-exec`) és a mechanikus kapué. Te az összefésült megállapításokat írod a riportba, a felhasználótól megkérdezed, amit kell, és FAIL esetén levezényled a javító hurkot.

Így a fázis felelőssége tiszta: **diagnózis (elemzések + kapu) → vezénylés (te) → javítás (fixerek)**, mindegyik a maga helyén.

---

## Az analízis mappája (AD1)

Az analízis során keletkező **minden** fájl a ciklus `analyze/` almappájába kerül — a ciklus gyökere a tervezési dokumentumoké (`spec.md`, `plan.md`, `tasks.md`, `*-questions.md`), nem az analízis melléktermékeié:

```
specs/cycle-NN-<cycle-name>/
├── spec.md · plan.md · tasks.md · *-questions.md      ← a tervezési dokumentumok (a fixerek írják)
└── analyze/
    ├── analyze-report.md    ← a diagnózis és az audit-nyom, iterációnként (te írod)
    ├── iter-01/
    │   ├── analyze-task.md  ← az iteráció task-listája, a fixerek munkalistája (te írod)
    │   └── gate-findings.md ← a kapu-napló: a kapu tételei és a terv akkor létező teszt-azonosítói (a kapu írja)
    ├── iter-02/ …
    └── slices/              ← a kapu `--emit-slices` kimenete; `.gitignore`-ral rejti magát
```

Ha egy analízis-segédfájlra szükséged van (jegyzet, köztes lista), az is **ide** kerül — a ciklus gyökerébe analízis-fájl nem kerülhet. A fázis-záró `git add specs/cycle-NN-<cycle-name>/` az egész almappát stage-eli; a `slices/` kimarad, mert elrejti magát.

> **Régi ciklusok:** ha a `analyze-report.md` a ciklus **gyökerében** áll egy korábbi futásból, **mozgasd át** (`git mv`) az `analyze/` mappába a fázis elején, és a riportban jegyezd meg egy sorban. Két helyen élő riport a folytatás-logikát (és a `06` kapuját) is megzavarná.

---

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** ha a felhasználó megadott ciklust/fájlt, azt használd; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz.

1. **`conventions.md` létezés-ellenőrzés:** olvasd be a projekt gyökerében a `conventions.md`-t. Ha nem létezik, **STOP** — jelezd a felhasználónak, hogy térjenek vissza a `00` projekt-beállítás fázishoz (`/as-project-setup`), és ne folytasd.

2. **Tasks státusz:** olvasd be a `specs/cycle-NN-<cycle-name>/tasks.md` státuszát. **Ha nem `<status:ready_for_implement>`, STOP** — a task lista még nem zárult le. Jelezd, és térjenek vissza a `04` tasks fázishoz. (Kivétel: ha a státusz `<status:ready_for_implement> [analyze-loop]` markert visel, egy korábbi analyze-hurok szakadt meg — lásd „Folytatás megszakított futás után".)

3. **Munkafa-ellenőrzés (csak VCS esetén):** futtasd: `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> (No-VCS projektben kimarad.)

4. **🔴 Friss alap (BR1 — csak VCS esetén, feltételes):** az analyze értéke abból jön, hogy a tervet a **tényleges** kódbázishoz méri (horgonyok `path:sor`, futtatott artefaktumok létezése, plan↔kód konzisztencia). Ha a fő branch időközben előrement (másik ciklus merge-elődött, hotfix érkezett), akkor egy elavult fán elemeznél — a zöld eredmény hamis. Ellenőrizd:

   ```bash
   git fetch origin
   git log --oneline HEAD..origin/main
   ```

   _Remote nélküli (csak lokális) repóban az `origin/main` helyett a lokális `main`-nel dolgozz, `git fetch` nélkül. A `main` helyére a `conventions.md` `## <sec:cv_git_conventions>` **<field:f_main_branch>** mezője kerül._

   _A parancsban **szándékosan nincs `$( )` behelyettesítés**: a `HEAD..origin/main` ugyanazt a commit-halmazt adja, mint a `merge-base`-es alak, viszont több CLI (pl. Antigravity/Gemini) a parancs-behelyettesítést biztonsági okból nem engedi allowlistelni — az ilyen sor minden futásnál engedélyt kérne._

   - **Üres lista** → nincs teendő, folytasd. (A párhuzamos tervezési ablakban ez a normál eset: amíg a másik ciklus nincs merge-elve, a fő branch nem mozdul.)
   - **Nem üres** → hozd be a fő branch-et a ciklus ágába **az analyze ELŐTT**:
     - a branch **nincs pusholva / nincs rá PR** (`git rev-parse --verify origin/feature/cycle-NN-<cycle-name>` hibát ad) → `git rebase origin/main`,
     - a branch **pusholva van vagy PR nyitva** → `git merge origin/main` (a rebase force-push-t igényelne).

     A behozás **előtt** jegyezd fel a ciklus ágának csúcsát (`PRE=$(git rev-parse HEAD)`). Egy sorban jelezd, mit hoztál be (`git log --oneline` a behozott commitokról) — **külön engedélyt ne kérj**, a ciklus saját ágán dolgozol, ez nem destruktív. **A roadmap ütközése nem kérdés:** ha az ütköző fájlok között ott a `specs/roadmap.md`, előbb futtasd: `python3 <platform-scripts-mappa>/roadmap-merge.py --file specs/roadmap.md` — a script a git három változatából (közös ős, a ciklus ága, a fő branch) ciklus-szakaszonként fésül össze, és `git add`-olja az eredményt (rebase közben is; ott minden megálló commitnál újra, utána `git rebase --continue`). `exit 0` → a roadmap feloldva; `exit 1` → ugyanazt a szakaszt mindkét oldal érdemben átírta: STOP, a script megnevezi a szakaszt. A többi ütköző fájlra a szabály változatlan. **Más konfliktus esetén STOP**: listázd az ütköző fájlokat, és kérj döntést; a generált doksit (`docs-generated/`) és a `specs/test-conventions.md`-t **ne** kézzel oldd fel — az a `08` dolga.

   - **A behozás után állítsd elő a REBASE-FÁJLLISTÁT (BR1/a):**
     ```bash
     git diff --name-only "$PRE" HEAD -- . ':(exclude)specs/*'
     ```
     Ez a másik ciklusból/hotfixből érkezett **forrás-, teszt- és konfigfájlok** listája. Ha nem üres, **mind a négy elemzés bemenetébe** be kell kerülnie (lásd *„A négy elemzés"* → **Rebase-fájllista**). Ha üres (csak más ciklusok `specs/` mappái jöttek be), nincs teendő.
     _Fájllistát adj át, **ne a teljes diffet** — a subagent a szükséges részleteket maga olvassa be (AG3)._

   - **Az eredményt a riport fejléce rögzíti:** az `<field:f_analyzed_state>` sor a fő branch SHA-ja (`git rev-parse origin/main`), a ciklus ágának neve és csúcsa (`git rev-parse HEAD`), és hogy kellett-e behozni a friss fő branch-et. A `06` és a ciklusvég merge-ága ezt veti össze a saját futásakori állapottal. Az első SHA a **fő branch** csúcsa, nem a ciklus ágáé — a riport kapuja (`RC8`) ellenőrzi, hogy a fő branch történetének része. (No-VCS projektben a sor értéke `—`.)

   > **Ne rebase-elj feltétel nélkül.** Ha a fenti lista üres, a branch előzményéhez **nem nyúlsz** — az analyze önjavító hurokban többször is lefuthat, és a fölösleges előzmény-átírás pusholt ágon force-push-t provokálna.

   **Miért itt:** ez a fázis az **alap-konzisztencia kapuja**. A `06` párhuzamos-ciklus kapuja (PW2) ezért nem külön rebase-lépést ír elő, hanem azt, hogy a `06` előtt legyen **friss `05` `PASS`** — a behozást maga az `05` végzi el.

---

## Plugin-pontok

A fázis pontjain a projekt plugin-példányai futnak (`.alespec-plugins/`; a pont-futtató a `plugin-run.py`, a ciklus mappájával). Nincs bekötött példány → egy sor, és tovább. A pontok kimenete (`specs/cycle-NN-<cycle-name>/plugins/<pont>/`) a fázis záró commitjával kerül a gitbe. Egy megállás (`exit 2`) után, a teendő elvégzése után a pont újrahívható — újra fut.

- **`before_analyze`** — **most**, az előfeltételek után, a munka előtt:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point before_analyze --cycle-dir specs/cycle-NN-<cycle-name>
  ```

  Egyszer fut: egy újrabelépés a rögzített eredményt kapja. `exit 2` → megállás, ember dönt: a fázis nem kezd munkába.
- **`analyze_scan`** — a hurok minden iterációjának 0. lépésében (a diagnózissal, a mechanikus kapu mellett), az iteráció mappájával:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point analyze_scan \
    --round-dir specs/cycle-NN-<cycle-name>/analyze/iter-NN
  ```

  `exit 1` → a kiírt `fixable-item: "<példány>: <id>"` tételek `<status:must_fix>` tételek: a riport táblájába és az iteráció task-listájára kerülnek (az azonosítójuk `<példány>: <id>`), a célfázist a tétel szövege dönti el (a spec, a terv vagy a tasks hibája → `as-spec-fixer` / `as-plan-fixer` / `as-tasks-fixer`), a hurok korlátjával (`max X`); ha egy tétel egyikhez sem sorolható, megállás (ember dönt). `exit 2` → megállás, ember dönt (a FAIL ág).
- **`after_analyze`** — a lezárás előtt, a riport kapuja után: a PASS ágon a záró commit előtt (`plugin-run.py --point after_analyze --cycle-dir …`); a FAIL ágon `--stopped`-dal (ott minden `FAIL_*` csak figyelmeztet). `exit 2` a PASS ágon → nincs záró commit: ember dönt; a teendő után a pont újrahívható.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

## Folytatás megszakított futás után

**A folytatás első diagnózisa ellenőrző lista NÉLKÜL indul** — nem tudhatod, hol szakadt meg a javítás, így nincs értelmes „előző iteráció". A diagnózis — mint mindig — teljes, és a mechanikus kapu (0. lépés) is fut.

Az analyze **diagnózisa** read-only, de a hurok már módosíthatta a tervezési dokumentumokat. A folytatást a `[analyze-loop]` státusz-marker, a `*-questions.md` nyitott kérdései, a legutolsó `analyze/iter-NN/analyze-task.md` nyitott tételei és az `analyze-report.md` iterációs alfejezetei együtt teszik rekonstruálhatóvá. **Az iteráció task-listája a legerősebb horgony:** ami rajta van, az kötelező vagy a felhasználó már kérte — folytasd kérdés nélkül; amit a riport táblája `[ ]`-nek mutat, azt a felhasználó nem kérte, ne nyisd vissza. Döntési fa — **ebben a sorrendben**:

```
1. Visel valamelyik tervezési dokumentum (spec.md / plan.md / tasks.md)
   `[analyze-loop]` státusz-markert?
   → Igen → a hurok megszakadt. NE kezdj új analízist elölről.
     a/0) Olvasd be a legutolsó analyze/iter-NN/analyze-task.md-t: a nyitott [ ]
        tételek a jóváhagyott, még el nem végzett munka. Ezekkel folytasd, ÚJ
        döntés-kérdés nélkül.
     a) Olvasd be az analyze-report.md legutolsó `### <sec:an_iteration> N`
        alfejezetét: hol állt meg (a fejléc `<field:f_current_step>` sora is
        megmondja).
     a/1) Ha a task-listán `javítás alatt` tétel áll, a fixer futása megszakadt
        (vagy a felhasználó leállította): a dokumentum részben szerkesztett
        lehet. Indítsd újra ugyanazt a fixert ugyanezekkel a tételekkel — a már
        megtett javítást a fixer megtalálja, és javítottként jelenti; a
        dokumentumot nem kell visszaállítani.
     b) Olvasd be az érintett *-questions.md-t: van-e nyitott [ ] kérdés?
        → Ha igen: a hurok kérdés-megállásnál állt. Tedd fel a kérdést a
          felhasználónak (fázis-fejléccel), vezesd át, majd folytasd a hurkot
          ugyanabban az iterációban.
        → Ha nincs nyitott kérdés: a fixer befejezte a javítást, de a
          re-deriválás vagy az újraelemzés maradt el. Folytasd a downstream
          re-deriválással, majd indítsd a következő iterációt.

2. Nincs [analyze-loop] marker, de létezik analyze-report.md.
   → Ha státusza PASS vagy FAIL: előbb nézd meg, változtak-e a dokumentumok
     a lezárás óta:
       analyze-gate-check.py specs/cycle-NN-<cycle-name> --rerun-check
     exit 1 (a spec/plan/tasks a `cycle-NN: 05-analyze` commit óta változott):
       ÚJ FUTÁS, megerősítés nélkül. `--archive-run` (a meglévő analyze/
       tartalom az analyze/archive/run-NN/-be kerül, git mv), friss riport,
       a fejlécben az előző futás mappájával. A diagnózis kapu-futása
       `--emit-slices --since auto`: a mechanikus kapu a TELJES ciklusra fut,
       az analyzer-körök csak a változott szakaszok szeletét kapják; a
       változás nélküli kört nem indítod, és ha a változás egy dokumentum
       nagyobb részét érinti, a script maga ad teljes szeleteket.
     exit 0 vagy 2: a lenti két ág érvényes.
   → Ha státusza PASS: az analízis lezárult, tovább a 06-ra.
   → Ha státusza FAIL és nincs marker sehol: a hurok lezárult max X feladással
     (lásd a riport utolsó iterációját). Jelezd a felhasználónak a megrekedt
     állapotot — ne indíts automatikusan új hurkot megerősítés nélkül.
   → Ha státusza IN_PROGRESS: a riport ÉLŐ (AR1), nem hibás — a benne lévő
     tételek valósak, csak a hurok nem futott végig. NE dobd el és ne írd felül:
     a fejléc `<field:f_current_step>` sorából és a legutolsó iteráció
     alfejezetéből olvasd ki, hol állt meg, és onnan folytasd. Ha az iteráció
     táblájának utolsó oszlopa ki van töltve, a felhasználó már döntött: ne
     kérdezd meg újra.
   → Ha a riport félbeszakadtnak tűnik (a legutolsó iteráció `Checks run`
     táblája hiányos), a státusza NEM IN_PROGRESS, és nincs marker: töröld a
     részleges riportot, és kezdd elölről az analízist.

3. Nincs analyze-report.md és nincs marker.
   → Kezdd az analízist az "Feladatod" szerint.
```

---

## Feladatod

Ellenőrizd, hogy a ciklus tervezési dokumentumai (`spec.md`, `plan.md`, `tasks.md`) **konzisztensek egymással és a `conventions.md`-vel**, mielőtt az implementáció megkezdődne — és ha nem, **vezényeld le a javításukat** egy önjavító hurokban, amíg konzisztenssé válnak.

**Ne implementálj semmit.** Ez a sanity check (és szükség esetén javító hurok) az implementáció előtt.

A diagnózis **5 kategóriában** keres problémát (a három szemantikai `as-analyzer`-elemzés végzi, hatókör szerint elosztva — lásd „A négy elemzés"), a hatodik kategória a végrehajthatóság (`as-analyzer-exec`):

1. **Duplikációk** — ugyanaz a döntés a plan-en belül többször; a `tasks.md` újra leírja a plan teszteset-lépéseit; redundáns task. **A spec kidolgozott artefaktumának szó szerinti átvétele a plan-be NEM duplikáció** (KX3) — az a kötelező önhordóság.
2. **Ambiguitás** — vágy fogalmak, hiányzó mérőszámok, nem mérhető elfogadási feltétel.
3. **Alulspecifikáció** — hiányzó elfogadási feltétel, meghatározatlan komponens, taskhoz nem rendelhető plan-szekció, egy hibakezelő DoD-pont, amely nem mondja ki a másodlagos művelet (takarítás, feloldás) hibájának végeredményét.
4. **Konvenció-ütközések** — a `conventions.md`-vel szembeni eltérés (tech stack, naming, teszt eszköz, merge stratégia, struktúra).
5. **Lefedettségi hiányok** — követelmény ↔ task egymáshoz rendelés: van-e spec-követelmény, amelyhez nem tartozik task, vagy task, amely nem vezethető vissza a planre.

---

## Kontextus betöltési szabályok

- A kereszt-vizsgálat sok fájl együttes olvasását igényli — **kötelező mind a négy elemzés indítása, egyetlen üzenetben, párhuzamosan** (E/SH1): háromszor az `as-analyzer` subagent (hatókörönként `s1-dup-underspec` = 1+3., `s2-coverage` = 2+5., `s3-conventions` = 4. kategória) és egyszer az `as-analyzer-exec` subagent (6. kategória). Mindegyik **kizárólag a strukturált megállapítás-listát adja vissza** (a nyers fájltartalom nem terheli a fő kontextust).
- A rendszerpromptjukat a platform **telepített agent-definíciója** adja (`as-analyzer`, `as-analyzer-exec`) — ezeket a neveken hívd, ne keresd őket fájlként a projektben. A három szemantikai elemzés **ugyanazt az `as-analyzer` definíciót** használja; a különbség a hatókör, amit az indító üzenetben adsz meg.

<!-- INCLUDE:shared/subagent-missing.md -->

- **Add át a kapu kimenetének megfelelő részét minden elemzésnek, szó szerint:**
  - `as-analyzer-exec` → a **`## <sec:inventory>`** (`<status:mk_artifact>` / `<status:mk_anchor>` / `<status:mk_tone_suspect>` / `<status:mk_test_promise>` / `<status:mk_destructive>`, AG3): ez váltja ki a repó- és dokumentum-felderítést, ami a 6. kategória fő költsége volt;
  - `s2-coverage` → a **`## <sec:coverage_matrix>`** (AG4): a `DoD-NN → [P-…] → task` lánc készen, hogy ne vezesse le újra;
  - **mindhárom szemantikai elemzés** → a **saját szeletének útvonala** (`analyze/slices/<hatókör>.md`, SH1) **és a hatóköre neve**. Az útvonalat add meg, **ne a szelet tartalmát**: a szeletelés egész célja az, hogy a négyes szövege ne a fő kontextuson keresztül érkezzen a subagenthez.
- A négy elemzés kimenetét te fésülöd össze (lásd „A négy elemzés"), és ez alapján írod meg az iteráció alfejezetét.

  > **🔴 Ha valamelyik elemzés nem fut le, vagy nem ad megállapítás-listát:** **ne végezd el csendben magad a kereszt-vizsgálatot** — a fázis egész értéke az, hogy a diagnózis **független** a vezénylőtől. A teendőt a **hiba típusa** dönti el — ne mérlegelj, nézd meg a hibaüzenet szövegét:
  > - **Platform-korlát** (a szövegben kvóta/keret/limit szerepel — pl. „usage limit", „quota exceeded", „reached its usage limit", vagy egy keret-reset dátum): **NE próbáld újra.** A második hívás determinisztikusan ugyanabba fut. Ugorj azonnal a STOP + humán ágra, és a kérdésbe **másold be a hibaüzenetet szó szerint** (a reset-dátummal együtt) — a döntés (admin-engedély, várakozás a resetig, másik modell-pool) a felhasználóé.
  > - **Minden más hiba** (időtúllépés, egyszeri összeomlás, üres válasz): próbáld újra **egyszer**. Ha csak az **egyik** elemzés bukott, kizárólag **azt** indítsd újra — a másik három megállapítás-listáját ne dobd el.
  >
  > Ha így sem futtatható: **STOP + humán** — kérdezd meg, hogy próbáljam-e újra, vagy végezzem el a hiányzó kategóriákat közvetlenül az `as-analyzer` / `as-analyzer-exec` szempontjai szerint a fő ágensben. A hiányzó elemzés **hatókörét nevezd meg** a kérdésben (melyik kategóriák maradtak diagnózis nélkül).
  >
  > **Ha a fallback ágra mész, a diagnózis eredetét KÖTELEZŐ jelölni.** A fő ágens más modellen és szűkebb kontextusban dolgozik, mint a subagent, ráadásul ő maga a vezénylő — tehát a diagnózis **elveszti a függetlenségét**, és rendszeresen gyengébb lelet. Az `analyze-report.md` fejlécébe kerüljön egy sor: **Diagnózis:** fő ágens (fallback) — a(z) <subagent> nem volt futtatható: <ok>. Egy így született PASS **nem teljes értékű** — írd oda, hogy a subagent-diagnózis pótlása ajánlott.
- A javító fixer-subagenteket szintén a platform subagentjeiként, a telepített definíciójuk nevén indítod (`as-spec-fixer`, `as-plan-fixer`, `as-tasks-fixer`), a saját wrapper-promptjukkal — lásd „Az önjavító hurok".
- **A `*-input-from-prev.md` fájlok (IP1) is bemenetek:** a subagent beolvassa a ciklus mappájában lévő `spec-`/`plan-`/`tasks-input-from-prev.md` fájlokat (amelyik létezik), és **nyitott `[ ]` tételt lefedettségi hiányként** jelez. Indoklás: egy nyitott tétel azt jelenti, hogy egy korábbi fázis átadott egy információt, amit a fogyasztó fázis se be nem épített, se el nem vetett — ez ugyanolyan rés, mint egy task nélküli követelmény.

  > **A `validate-input-from-prev.md`-t az 05 NEM vizsgálja:** annak a fogyasztója a 07, ami az analyze után fut — ott jogosan nyitott még.
  >
  > **A hurok fix-módjai (a fixer-subagentek) ezeket a fájlokat továbbra sem olvassák és nem írják** (IP1/6). Ez a check tehát **diagnózis**: a megállapítás a `spec.md`/`plan.md`/`tasks.md` hiányosságát nevezi meg (mi maradt ki), nem az átadó fájl kipipálását kéri. A pipálás a normál (nem fix-módú) fázis-futás dolga.

---

## Súlyossági besorolás — három szint

Minden megállapítás a három szint egyikét kapja. A címkék angolul állnak, mindkét nyelven:

- **<status:must_fix>** — kötelező: a hurok **kérdés nélkül** javítja. Ide tartozik a mechanikus kapu minden blokkoló tétele (`G-NN`), és az az elemzés-tétel, amely megfelel a lenti zárt kritériumlista egyik pontjának, és a bizonyítékát is hozza.
- **<status:suggested>** — javasolt javítás, amely blokkolhat: a felhasználó dönt róla.
- **<status:nice_to_have>** — nem blokkoló finomítás (a kapu nem blokkoló javaslatai is ide tartoznak, `G-NN` azonosítóval): a felhasználó dönt róla.

**A `<status:must_fix>` zárt kritériumlistához kötött.** Egy elemzés-tétel csak akkor `<status:must_fix>`, ha megnevezi a kritériumot, és a `<field:f_evidence>` mezőben hozza az előírt `fájl:sor` konkrétumot; különben — és kétség esetén — `<status:suggested>`. A próbakérdés: *a `06` e nélkül mást vagy semmit nem implementálna, illetve a `07` nem tudná bizonyítani, hogy kész?*

| Kód | Kritérium | A `<field:f_evidence>` kötelező tartalma |
|---|---|---|
| `MK1` | lefedettségi rés — egy `DoD-NN` / követelmény nem jut el `[P-…]`-ig vagy taskig | a `DoD-NN` helye + a hiányzó láncszem |
| `MK2` | ellentmondó konkrétum — két dokumentum ugyanarra eltérő konkrét értéket mond | mindkét oldal `fájl:sor` + a két szó szerinti érték |
| `MK3` | végrehajthatatlan task — nem létező parancs / fájl / előfeltétel létrehozó task nélkül, vagy a sorrend miatt nem futhat | a task + a hiányzó elem + hogy nincs létrehozója |
| `MK4` | bizonyíthatatlan kész — egy `DoD-NN`-hez nincs a `07`-ben lefutó teszt, vagy az elfogadási feltétel nem eldönthető | a `DoD-NN` + a hiányzó / nem eldönthető elem |
| `MK5` | kötelező szabály megsértése — ütközés a `conventions.md` / `test-conventions.md` egy kötelező szabályával | a szabály `fájl:sor`-a szó szerint + a sértő hely |
| `MK6` | veszélyes művelet védelem nélkül — osztott környezetet érintő destruktív lépés jóváhagyás / visszaállítás nélkül, titok parancssorban | a lépés + a hiányzó védelem |

**Nem `<status:must_fix>`:** átfogalmazás; eltérő értéket nem hordozó duplikáció; levezethető hiányzó részlet; stílus, hang, útvonal-formátum.

**A kapu visszasorol.** A riport kapuja (`--report-only`, RC6) jelzi azt a `<status:must_fix>` elemzés-tételt, amelyből hiányzik az `MK` kód vagy a bizonyíték (`MK2` / `MK5`: két `fájl:sor`, a többinél legalább egy): ezt **`<status:suggested>`-be sorolod vissza**, és a felhasználó dönt róla. A kapu saját blokkoló tételei (`G-NN`) kód nélkül is `<status:must_fix>`-ek — gépi ellenőrzés eredményei.

**A kategória marad.** Minden tétel viseli a kategóriáját (duplikáció · alulspecifikáció · ambiguitás · lefedettség · konvenció-ütközés · végrehajthatóság; a kapu tételeinél „mechanikus kapu" + a kapu szabálya); az `MK` kód csak a `<status:must_fix>`-en áll, a kritérium nevével („végrehajthatatlan task (`MK3`)"). A táblában külön `Kategória` és `Súlyosság` oszlop van.

**PASS feltétele:** a lezáró iteráció nem hozott új `<status:must_fix>`-et, és minden iterációban minden `<status:must_fix>` és minden kért `<status:suggested>` / `<status:nice_to_have>` elkészült. A nem kért tétel nem blokkol.

---

## 0. lépés — mechanikus kapu (`analyze-gate-check.py`) — MINDEN diagnózis előtt

A gépiesen eldönthető ellenőrzéseket **nem az `as-analyzer` subagent végzi**, hanem egy szkript — determinisztikusan, olcsón, hamis riasztás nélkül:

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --emit-slices --iteration <N>
```

_(A projekt gyökeréből futtatva a `--repo-root .` és a `--conventions conventions.md` alapérték jó. Ha a `conventions.md` máshol van, add meg: `--conventions <útvonal>` — enélkül a `G1` kapu-konfiguráció check kimarad. Az `--iteration <N>` a most induló iteráció sorszáma: a kapu a tételeit és a terv akkor létező teszt-azonosítóit az `analyze/iter-NN/gate-findings.md` kapu-naplóba is kiírja — a riport kapuja ebből ellenőrzi, hogy egyetlen kapu-tétel sem tűnt el, és hogy a „hogyan lenne helyes" mező nem a javításkor született azonosítóra hivatkozik. A javítás utáni visszacsatoló futásokon (4.b) az `--iteration` **nem** kell: a napló a diagnózis pillanatáé. Lezárt futás utáni új futásban (a „Folytatás” 2. ága) a hívás kiegészül a `--since auto` kapcsolóval: a kapu ettől még a teljes ciklust méri, csak a szeletek szűkülnek a változásra.)_

**Mit fed le:** plan-ID formátum/egyediség (P1), task→plan hivatkozás megléte (P2), nem létező ID-ra hivatkozás (P3), ID task nélkül, ill. a `Plan-lefedettség` sora nem létező taskra mutat (P4), sorszámos hivatkozás (P5), marker minden taskon (T1), `[OPS]` repo-fájlon (T2), státusz-frissítő task (T3), `⟂` szimmetria (T4), kitöltetlen placeholder a `[CHECK]`/`[OPS]` parancsban (T5), `DoD-NN` hiány/duplikáció (D1), `DoD-NNb` alakú utólagos azonosító (D2), kötelező táblák megléte (S1/S2), a **scope-kapu** (`SC2`: a `<sec:reverse_coverage>` minden sora spec-forrást nevez meg — `DoD-NN`-t, `spec.md`-helyet vagy `<status:support_marker> — <indok>` jelölést; `SC3`: a `<sec:planned_changes>` minden `[P-…]` szekciója szerepel a táblában) — **és a 6. kategória gépies rétege (AG3):** futtatott artefaktum létezése / létrehozó task (A1 = 6.a), plan-`path:sor` horgony feloldása (A2 = 6.g fájl-szintje), horgony-sorszám érvényessége (A2b, javaslat), a dokumentum hangja kemény padlója (A3 = 6.h `🔴`/„Tilos", javaslat) — **továbbá:** a spec kidolgozott artefaktumainak átvétele (`V1`) és a teszt-szekciók terjedelme (`V2`, KX3), a **teszt-cél környezet** egyezése (`EV1`–`EV5`: van-e deklarált cél-környezet, megmondja-e minden futtatási kategória, hol fut, a parancsban van-e a cél-host, van-e elérhetőségi probe, és nem mutat-e nem-lokális kategória localhostra), a plan **teszt-forgatókönyveinek** végrehajthatósága (`TS1`–`TS6`: van-e `TS-NN` blokk, teljes-e, konkrét-e lépésenként a hívás és az elvárt eredmény, placeholder-mentes-e, kétirányú-e a `DoD-NN` lefedettség, hézagmentes-e a sorszámozás), a spec-tesztesetek **konvertálása** forgatókönyvvé (`TS7`: a `Spec-lefedettség` tábla minden sora megnevez egy `TS-NN`-t vagy az indoklást), a **teszt-artefaktum adatlapja** (`TA1`: mit ellenőriz a fájl, futtató parancs, fixture/tesztadat, teszt-függvény → `TC-ID`/`TS-NN`, és a teszteset-tábla `Mit ellenőriz` oszlopa — TD7), a tervezett módosítás **célja** (`WY1`: minden `[P-…]` bejegyzés megmondja, mit akarunk elérni és miért), a REST-forgatókönyvek **`.http` alakja** (`TS8`: ahol `curl` van, ott ```http blokk is — és fordítva), valamint a **futtatási fázis** (`PH1`: a gépi tábla `<field:f_phase>` oszlopa érvényes értékű, és marad kategória a 07-re), a **teszt-azonosítók** (`TI1`: `TC-NN` szigorú, hézagmentes számsor; `TI2`: a task `— test [TC-01]` hivatkozása létező plan-tesztre mutat; `TX1`: egy futtató `[CHECK]` egy tesztet futtat), a **teszt-lefedettség** (`TT1`: minden `TS-NN`, `TC-NN` és minden futtatási kategória kap gazdát a tasks.md `<sec:test_coverage>` táblájában), a `[CHECK]`-ek **kimenet-ütközése** (`T6`: két task `>`-tal ugyanabba a logfájlba ír) és a **kapu-bélyeg** (`GA1`, javaslat: lezárt plan fejlécében ott a kapu-futás eredménye), az útvonal-formátum (`R1`, RP1), a `<field:f_version_step>` gépi mező (`VS1`: csak `major`, vagy a sor elmarad) és a horgony-formátum (`A2c`, javaslat), valamint a **kapu-konfiguráció együtt mozgása** (`G1`, GC1: a ciklus a riport-struktúrát érinti, de a `conventions.md` `## <sec:cv_test_reporting>` táblája nem mozdul → a 07 TR3 kapuja a régi helyen keresne).

**A kimenet blokkjai:**
- **`## <status:must_fix>`** — soronként `G-NN [kód] (<ui:mk_target_phase>: NN) üzenet`. Mindegyik `<status:must_fix>`, a szkript célfázisával — vedd fel őket az iteráció táblájába **szó szerint**, a `G-NN` azonosítóval, `kötelező` döntés-cellával. Ezeket ne kérdőjelezd meg és ne értékeld újra: gépi ellenőrzés eredményei.
- **`## <status:nice_to_have>`** — a kapu nem blokkoló javaslatai, ugyanilyen sorokkal: az iteráció táblájába `<status:nice_to_have>` súlyossággal kerülnek, és a felhasználó dönt róluk.
- **`## <sec:coverage_matrix>`** — a riport „<sec:an_plan_coverage>" szakaszának generált tartalma: a `DoD`-kulcsú tábla és alatta a „<sec:an_supporting>" altábla (a `<status:support_marker>` jelölésű és a DoD-hoz nem kötött `[P-…]` szekciók, a taskjaikkal). Az `s2-coverage` elemzés bemenete is (AG4).
- **`## <sec:inventory>`** — **nem megállapítás, hanem az `as-analyzer-exec` BEMENETE.** A horgonyzott sorok szövegét, a futtatott artefaktumok állapotát és az ítéletet igénylő hang-találatokat tartalmazza. **Add át szó szerint az `as-analyzer-exec` subagentnek** — ettől nem kell a repóban `Grep`/`Glob` köröket futtatnia (ez a 6. kategória fő költsége volt).
- **`## <ui:mk_slices>` (SH1)** — **nem megállapítás, hanem a három szemantikai elemzés BEMENETE.** A `--emit-slices` a ciklus mappájába írja a szeleteket (`analyze/slices/s1-dup-underspec.md`, `analyze/slices/s2-coverage.md`, `analyze/slices/s3-conventions.md`); mindegyik a tervezési dokumentumok szó szerinti kimetszése, épp az adott elemzés kategóriáihoz. Az elemzésnek **az útvonalat add meg, ne a tartalmat.** A mappa `.gitignore`-ral rejti magát, tehát a fázis-záró commit nem stage-eli, és a munkafa-ellenőrzést sem zavarja.

**Kilépő kód:**
- **`0`** → nincs blokkoló mechanikus megállapítás (`<status:nice_to_have>`, leltár és szelet lehet a kimenetben); indítsd a négy elemzést, mindegyiket a rá tartozó blokkal.
- **`1`** → van `<status:must_fix>`; ugyanígy indítsd a négy elemzést, és az összes megállapítást együtt kezeld az iterációban.
- **`2`** → használati hiba (hiányzó ciklusmappa vagy dokumentum) → STOP, jelezd a felhasználónak.

**A kapu minden iterációban fut** (a javítás után is) — így a mechanikus regresszió nem tud átcsúszni.

> **Az `as-analyzer` ezekre már nem kap külön feladatot.** Ha mégis ilyen megállapítást ad vissza, az duplikátum: a szkript kimenete az irányadó.

---

## FAIL — kategória → célfázis leképezés

Egy olcsóbb LLM-nek konkrét célt kell adni, nem „vissza a megfelelő fázisba". A javítandó tétel kategóriája határozza meg a javító célfázist (= melyik fixer-subagentet indítod):

| Kategória | Célfázis (fixer) | Indok |
|---|---|---|
| Duplikáció | 03 (tervezési szintű), 04 (task-szintű) | a redundancia forrásához |
| Ambiguitás | 03 (technikai döntés), 02 (viselkedési — ritka) | ahol a fogalmat tisztázni kell |
| Alulspecifikáció | 03 (meghatározatlan komponens), 02 (hiányzó elfogadási feltétel) | a hiányzó döntés szintjére |
| Konvenció-ütközés | 03 (enyhe), 00 (súlyos — `conventions.md` felülvizsgálat; a felhasználónak: <!-- INCLUDE:lang/conventions-redirect.md#parancs -->) | összhangban az SK4 logikájával |
| Konvenció-ütközés, ahol a ciklus **szándékosan** változtat konvenciót (GC1) | **03** — a plan tervezze meg a `conventions.md` frissítését (+ **04** a taskra) | a döntés már megvan; ez végrehajtás, nem konvenció-felülvizsgálat, tehát nem megy vissza a `00`-ra |
| Lefedettségi hiány | 04 (követelmény ↔ task újrarendelés) | a task lista a hiányos |
| Lefedettségi hiány — nyitott `*-input-from-prev.md` tétel (IP1) | a **fogyasztó** fázis (02 / 03 / 04 a fájl szerint) | ott maradt ki az átadott infó beépítése |
| Plan-hivatkozás hibája (PID1): hiányzó / nem létező `[P-…]` / sorszámos hivatkozás / `[P-…]`-hoz nincs task | **04** | a `tasks.md` hivatkozásai romlottak el |
| Végrehajtható plan-szekciónak nincs `[P-…]` azonosítója (PID1) | **03** | az ID kiadása a plan dolga |
| Kitöltetlen placeholder egy `[CHECK]`/`[OPS]` parancsban (`T5`) | **04** | a `06` szó szerint adja ki a parancsot: találgatnia kellene |
| Scope-túlnyúlás (SC1 — `SC2`/`SC3`): plan-képességnek nincs spec-forrása, vagy egy tervezett szekció kimaradt a `<sec:reverse_coverage>` táblából | **02** (ha kell a képesség → DoD-pont), **03** (ha nem kell → kivétel + `<sec:out_of_scope>`; ha támogató szekció → `<status:support_marker> — <indok>`) | elfogadási feltétel nélkül nem fejleszthető |
| <sec:config_lifecycle> (KF1) hiányos vagy hiányzik | **03** | a paraméter propagációja terv-kérdés |
| a `Dev deploy` cella telepítéskor beadott forrást nevez hivatkozás nélkül (`C7`), vagy a hivatkozás nem adja át az értéket (6.i) | **03** | a deploy-idejű konfiguráció és a telepítés kapcsolata terv-kérdés |
| Spec-teszteset nem képződött le plan-tesztesetre (TP1) / hiányzó környezet-felkészítés (TP3) | **03** | az `as-test-runner` csak a plant olvassa |
| Kötelező tábla hiánya (`<sec:spec_coverage>`, `<sec:reverse_coverage>` → 03; `<sec:plan_coverage>` → 04) | a tábla gazdája | a kimaradt tábla = kihagyott kapu |
| Hiányzó/duplikált `DoD-NN` azonosító | **02** | a 07 per-item számlálója erre épül |
| Kidolgozott spec-artefaktum csonkítva / összevonva a plan-ben (KX3 — `V1`/`V2` vagy szemantikai) | **03** | az `as-test-runner` a spec-et nem olvassa: ami itt kimarad, nem fut le |
| Teszt-forgatókönyv hiányzik vagy nem végrehajtható (`TS1`–`TS6`) | **03** | a `plan.md` önhordó: az `as-test-runner` és a kézi tesztterv is csak ebből dolgozik |
| Spec-teszteset nincs `TS-NN`-né konvertálva (`TS7`) vagy hiányzik a teszt-artefaktum adatlapja (`TA1`) | **03** | a terv alapján a tesztet nem lehet megírni és lefuttatni |
| A tervezett módosítás célja hiányzik (`WY1`) | **03** | cél nélkül nem eldönthető, mikor kész a változtatás, és hogy egy eltérő megoldás jó-e |
| `TS-NN` / futtatási kategória gazdátlan a tasks.md-ben (`TT1`) | **04** | a lefedettségi lánc eddig kihagyta a teszteket: a plan forgatókönyveihez nem tartozott task |
| Két `[CHECK]` ugyanabba a fájlba ír (`T6`) | **04** | a második futás felülírja az első bizonyítékát |
| Teszt-hivatkozás hiánya vagy összevont futtatás (`TI2`, `TX1`) | **04** | a pipa nem azonosítóhoz kötött állítás: nem derül ki, melyik plan-teszteset futott le |
| Nem `TC-NN` alakú, hézagos, vagy a teszt-táblákon kívül álló teszt-azonosító (`TI1`) | **03** | a `tasks.md` és a 07 naplója erre hivatkozik — átszámozás némán elrontja a láncot |
| A teszt nem a ciklus cél-környezetén fut (`EV1`–`EV5`) | **03** | egy lokális célra futó teszt zöld lesz akkor is, ha a telepített komponens el sem indult |
| Útvonal-formátum (RP1 — `R1`) | a dokumentum gazdája: **02 / 03 / 04** | a repón belüli fájl abszolút/gép-specifikus útvonala más gépen és CI-ben értelmetlen |
| Kapu-konfiguráció nem mozog a struktúrával (GC1 — `G1`) | **03** (+ **04** a taskra) | a `conventions.md`-t olvasó kapu (TR3, a statikus ellenőrzések) a régi értékkel futna → a 07 bukik |

**Legkorábbi érintett fázis nyer:** ha több kategória is FAIL és különböző célfázisokra mutat, a hurok a **legkorábbi érintett fázisra** ugrik (02 < 03 < 04), majd onnan deriválja le újra a downstream fázisokat — különben a későbbi fázisok hibás alapra épülnének. (Súlyos konvenció-ütközés `00`-ra mutat: ez emberi döntést igényel a `conventions.md` szintjén — ilyenkor a hurok megáll és kérdez, nem javít automatikusan.)

---

## Élő riport (AR1) — a riport a diagnózis után azonnal elkészül

A fázis legdrágább mellékhatása az volt, hogy a felhasználó a hurok teljes futása alatt **nem látta, mi a baj**: a lemezen csak az `analyze/slices/` bemeneti szeletek jelentek meg, a `analyze-report.md` pedig csak a hurok **végén** született meg. Egy megszakadt vagy elhúzódó hurok így semmit nem hagyott maga után, amit el lehet olvasni.

**A szabály:** az `analyze-report.md` az **első összefésült diagnózis után azonnal** elkészül — még az **első fixer indítása előtt** —, `IN_PROGRESS` státusszal, és a hurok minden lépésénél frissül. Ez a te dolgod (orchestrátor), és nem sérti a read-only invariánst: a riport nem tervezési dokumentum.

**Minden iteráció a saját alfejezetébe ír** (`### <sec:an_iteration> N` a `## <sec:loop_log>` alatt): `#### <sec:an_checks_run>` (a hét ellenőrzés, alatta az `##### <sec:an_exec_checks>` nyolc sora) · `#### <sec:an_findings>` (a tábla) · `#### <sec:an_details>` (tételenként a részletes blokk) · `#### <sec:an_fix>`. A riport tetején nincs összefésült tétel-lista; **a lezárt iteráció alfejezete nem íródik át**.

**Mikor írod / frissíted:**

| Pont | Mit írsz a riportba |
|---|---|
| Az iteráció diagnózisának összefésülése után | Az iteráció alfejezete: `Checks run` + `Executability checks`, a megállapítás-tábla (a `<status:must_fix>` sorok `kötelező` cellával, a többi üresen, a döntésig), a részletes blokkok. Az első iterációnál a teljes fájl `IN_PROGRESS` státusszal — akkor is, ha a diagnózis nem talált semmit. **Utána futtasd a riport kapuját** (`--report-only`): a visszasorolandó `<status:must_fix>` tételeket (RC6) még a felhasználó kérdezése előtt `<status:suggested>`-be teszed. |
| A felhasználó döntése után | A tábla utolsó oszlopa (`[x]` / `[ ]`), és az iteráció task-listája (`analyze/iter-NN/analyze-task.md`). |
| Fixer indítása előtt (hurok 2–3. pont) | A fejléc `<field:f_current_step>` sora: melyik fixer melyik azonosítókon fut; a task-listán az érintett tételek `javítás alatt`. Ez a „Fixer-subagent indítása” első lépése — a fixer csak utána indul. |
| Kérdés-megállásnál (hurok 4. pont) | A task-listán a tétel `kérdés (<FÁZIS>/K<nn>)`, és az `<field:f_current_step>` jelzi, hogy a hurok a felhasználóra vár. |
| A javítás után | Az iteráció `#### <sec:an_fix>` blokkja (célfázis, javító ágens, újragenerált fázisok, mi keletkezett, eredmény), a task-listán a tételek `[x]` + `kész`. |
| A hurok lezárásakor | `IN_PROGRESS` → `PASS` vagy `FAIL`, `<field:f_current_step>` = `lezárva`, az `<field:f_iterations>` sor kitöltve, „<sec:an_plan_coverage>" a lezáró iteráció kapu-kimenetéből. |

**A tétel szövege — laikus olvasónak is érthető.** A riportot **ember olvassa**, aki a ciklust nem ismeri, és a dokumentumokat nem nyitja meg; ő is értse meg, mi a baj, mi lenne a következménye, és mi lenne a jó. Ezért: teljes mondatok; minden azonosító az első említéskor a jelentésével („a `TS-02` forgatókönyv (token nélküli asset-letöltés)"); szabálykód a szövegben nem áll. A részletes blokk mezői:

- **`<field:f_evidence>`** (a `<status:must_fix>`-nél) vagy **`<field:f_contradiction>`** (a többinél) — *mi mond ellent minek.* Nevezd meg **mindkét oldalt**, mindkettőt a saját `fájl:sor` hivatkozásával: mit állít az egyik dokumentum, és mit a másik. Egyoldalú hiánynál (nincs task egy `DoD-NN`-hez, nincs elfogadási feltétel egy komponenshez) az egyik oldal a **hiány**: mondd meg, mi hiányzik, és melyik dokumentum melyik pontja várná el. A `<status:must_fix>`-nél ez a kritérium által előírt bizonyíték.
- **`<field:f_why_blocks>`** / **`<field:f_why_may_block>`** — a konkrét következmény a `06` vagy a `07` szemszögéből: mi romlana el az implementációban, vagy mit nem tudna a validálás bizonyítani.
- **`<field:f_how_correct>`** — *a célállapot*, a javítás **előtti** nézőpontból: mit kell mondania a dokumentumnak, hogy a négyes konzisztens legyen. Nem a javításkor születő azonosító (a kapu ezt méri, RC7).
- **`<field:f_target_phase>`** — `02-spec` / `03-plan` / `04-tasks`.

> **A `<field:f_how_correct>` nem a te tervezési döntésed.** Ha a célállapot **egyértelműen levezethető** a másik három dokumentumból (az egyik oldal nyilvánvalóan a lemaradt), írd le állításként — ezt fogja a fixer végrehajtani. Ha viszont **valódi döntés** kell hozzá (melyik oldal a helyes, melyik technológiai út, mekkora a teszt-hatóköre), akkor a mezőbe a **döntendő kérdés** kerül, és a kérdést a felhasználónak teszed fel — nem te döntöd el, és nem a fixer.

**Szó szerinti átvétel.** A tétel szövegét az elemzés írja; te **szó szerint** veszed át, összefésüléskor sem tömörítesz. Két azonos találatnál az egyiket tartod meg, a másik azonosítóját a megtartott sor `Azonosító` cellájába írod. A tétel azonosítója (`G-NN` / `AF-NN` / `AC-NN` / `AN-NN` / `AX-NN`) a kaputól vagy az elemzéstől származik — ugyanaz, amit a fixernek átadsz, és amire a „két javítás után is visszajövő hiba" szabálya számol.

> **A diagnózis szövege a diagnózis pillanatában rögzül.** A javítás eredménye az iteráció `#### <sec:an_fix>` blokkjába és a task-listára kerül, a tétel mezőit nem írod át. Egy korábbi iterációból visszatérő tétel az új iterációban **ugyanazzal az azonosítóval**, „visszatérő, Iteráció N-ből" jelöléssel jelenik meg.

---

## A felhasználó döntése: mit javítsunk

A diagnózis olcsó, a javítás drága. Egy `<status:suggested>` vagy `<status:nice_to_have>` tétel a dokumentumot javítaná — de hogy **megéri-e** érte fixert, downstream re-deriválást és újraelemzést futtatni, az **a felhasználó döntése**, nem a fázisé. A `<status:must_fix>` más: az implementáció e nélkül hibás alapra épülne, ezért a hurok **kérdés nélkül** javítja.

**A szabály:** minden diagnózis után — az elsőt is beleértve —, a riport frissítése és a riport kapuja után a hurok **megáll**, és egyetlen kérdésben a felhasználó választja ki, mely **új** `<status:suggested>` / `<status:nice_to_have>` tételek javítását kéri. A döntés a tábla utolsó oszlopába kerül (`[x]` / `[ ]`), és utána nem változik. Az iteráció task-listájára a `kötelező` és az `[x]` sorok kerülnek; fixert **kizárólag** ezekre indítasz.

**Egy iteráción belül a hurok nem kérdez** (a kérdés-megállás és a „döntésed kell" kivételével, lásd ott): végigmegy a task-listán. Amit a következő iteráció **újként** talál, az a **következő** döntésnél kerül a felhasználó elé.

### Mikor marad el a kérdés

- **Csak `<status:must_fix>` tétel van** (nincs új `<status:suggested>` / `<status:nice_to_have>`) → **nincs kérdés**: a `<status:must_fix>` tételek a task-listára kerülnek, és a javítás azonnal indul (ha nincs ilyen sem, az iteráció lezáró iteráció). Egyetlen kivétel: a két javítás után is visszajövő tétel — annak cellája „döntésed kell", és arról kérdezel (lásd lent).
- **Egy korábbi iterációban már eldöntött tétel** → **soha nem kérdezed meg újra.** Ha az elemzés újra megtalál egy tételt, amelyet a felhasználó korábban nem kért (`[ ]`), a táblában ugyanazzal az azonosítóval, `[ ]` cellával szerepel — a döntést nem nyitod újra.
- **Folytatáskor** (megszakadt futás): az iteráció task-listája a horgony — a rajta lévő tételek már jóvá vannak hagyva, folytasd őket kérdés nélkül.

### Hogyan kérdezd

Egyetlen üzenet, számozott lista — tételenként egy sor és egy ajánlás, semmi több:

```
[A FELHASZNÁLÓ DÖNTÉSE · Iteráció <n>/<max X>]
Az elemzés <n> új javasolt tételt talált (a <k> Must fix tételt kérdés nélkül javítom). Melyiket javítsuk?

1. AF-02 · Suggested · 03-plan · <egy mondat: mi mond ellent minek>
   Ajánlás: JAVÍTSUK — <fél mondat: mi romlana el az implementációban>
2. AN-05 · Nice to have · 03-plan · <egy mondat>
   Ajánlás: MARADHAT — <fél mondat: miért nem téríti el az implementációt>
...

Válasz: `mind` · a javítandók sorszáma/azonosítója (pl. `1,3`) · `egyik sem`
(A nem kért tételek a riport táblájában `[ ]` cellával maradnak, és nem kérdezlek róluk újra.)
```

A válaszod végén add meg az `analyze-report.md` közvetlen, kattintható linkjét — a részletes indoklás ott olvasható, a kérdésben nem kell megismételni. Ez az **egyetlen** pont, ahol egyszerre több döntést kérsz egy üzenetben: a döntés természete a lista, nem az egyesével kérdezés.

**Az ajánlás a te ítéleted, és egyetlen kérdésre válaszol: eltérítené-e ez a tétel az implementációt?**
- **JAVÍTSUK** — a fejlesztő (vagy a `06` ágens) e nélkül valószínűleg rossz dolgot implementálna, vagy a `07` nehezen bizonyítaná a kész állapotot, de a tétel nem érte el a `<status:must_fix>` kritériumait (vagy a kapu visszasorolta).
- **MARADHAT** — a tétel a dokumentumot javítaná, nem az implementációt: átfogalmazás, duplikátum-összevonás, a dokumentum hangja (6.h), útvonal-formátum (`R1`), olyan ambiguitás, aminek a gyakorlati olvasata egyértelmű.

Ajánlást adsz, nem döntést: ha a felhasználó egy `JAVÍTSUK`-ot sem kér, azt **vita nélkül** vedd tudomásul és rögzítsd.

### A válasz feldolgozása

- **A kért tételek** `[x]`-et kapnak a táblában, és a `kötelező` sorokkal együtt felkerülnek az iteráció task-listájára (`analyze/iter-NN/analyze-task.md`). A **legkorábbi célfázist** mindig a task-lista **nyitott** tételeiből határozod meg.
- **A nem kért tételek** `[ ]`-t kapnak, és a riportban maradnak (audit-nyom). A későbbi iterációk ezeket nem kérdezik újra.
- **`egyik sem`, és nincs `<status:must_fix>`** → nem indul javítás: ez az iteráció a lezáró iteráció, a riport `PASS`-szal zárul, a `[analyze-loop]` marker fel sem kerül, a fázis-záró commit viszont **ugyanúgy kötelező**. Egy mondatban jelezd, hogy az implementáció ismert, tudatosan elfogadott javaslatok mellett indul, és hogy a tételek a riportból bármikor visszavehetők.

### Két javítás után is visszajövő hiba — „döntésed kell"

Ha a fixer egy tételt **két egymást követő iterációban** megpróbált kijavítani, de az elemzés **mindkétszer újra megtalálta**, a harmadik találatnál a tábla cellája **„döntésed kell"** (a `<status:must_fix>`-nél is), a sor szövegében „két javítás után is visszajött". Két sikertelen javítás után a legvalószínűbb magyarázat nem az, hogy a fixer ügyetlen, hanem hogy a tétel **valódi döntést igényel** (technológiai alap, konfigurációs út, teszt-hatókör), amit a fixer definíció szerint nem hozhat meg. Ilyenkor:

1. a `<field:f_how_correct>` mezőbe a **döntendő kérdés** kerül;
2. a hurok **megáll**, és a felhasználót a fázis-fejléces formátummal kérdezed;
3. ha a válasz javítást kér, a tétel a task-listára kerül a válasszal, és a javítás azzal indul; ha nem, a tétel nem kerül fel.

A riport kapuja (RC10) gépiesen méri: ha egy azonosító két egymást követő iteráció task-listáján is szerepelt, és a harmadik táblában is megjelenik, a cellája csak „döntésed kell" lehet.

### Az iteráció task-listája: `analyze/iter-NN/analyze-task.md`

- **Helye:** `specs/cycle-NN-<cycle-name>/analyze/iter-NN/analyze-task.md` (AD1), a riport `### <sec:an_iteration> N` számozásával. **Szerkezetét lásd az „analyze-task.md struktúra" szekcióban.**
- **Tartalma:** pontosan az iteráció `kötelező` és `[x]` sorai — sem több, sem kevesebb (a riport kapuja méri, RC1); a „döntésed kell" sor akkor, ha a felhasználó válasza javítást kér.
- **A `<field:f_what_to_do>` mező a riport `<field:f_how_correct>` mezőjét veszi át, szó szerint** — annál konkrétabb nem lehet. Ami a riportban nem áll (cím, URL-séma, útvonal, oszlopnév, parancs), azt itt sem egészíted ki: a célállapot konkrét alakját a fixer a dokumentumból és a kapu sémájából írja meg.
- **Az egyetlen írója te vagy** (orchestrátor). A fixerek **olvashatják**, de nem írják — párhuzamos fix-batch (LF1) mellett két fixer ugyanazt a fájlt írná. A bemenetüket továbbra is te adod át (a rájuk szűrt tétel-lista), a pipálás a te dolgod.
- **Állapotai:** `nyitott` · `javítás alatt` · `kérdés (<FÁZIS>/K<nn>)` · `kész` (`[x]`). Az iteráció akkor zárul, amikor minden tétele kész — csak utána indul az újraelemzés (RC3).
- **A lezárt iteráció listája nem íródik át.** Ami egy későbbi iterációban újra előkerül, az az új iteráció táblájába és task-listájára kerül, ugyanazzal az azonosítóval.

---

## Az önjavító hurok (orchestrátor-hurok)

FAIL esetén **nem** adod vissza egyszerűen a vezérlést a felhasználónak. Helyette levezényelsz egy iteratív javító hurkot, amíg PASS nem lesz, vagy amíg el nem éred a `max X` korlátot.

### A hurok egy iterációja

0. **Diagnózis.** Mechanikus kapu `--emit-slices --iteration <N>`-nel (0. lépés), mellette az `analyze_scan` pont az iteráció mappájával (lásd *Plugin-pontok*; a javítható tételei a task-lista tételei), majd a négy elemzés egyetlen üzenetben (lásd „A négy elemzés"). Az eredményt összefésülöd, és megírod az iteráció alfejezetét (lásd „Élő riport (AR1)"). Ha a riport még nem létezik, **most hozd létre** `IN_PROGRESS` státusszal — az első fixer indítása ELŐTT. Riport nélkül ne indíts fixert: a felhasználónak nem lenne mit elolvasnia arról, min dolgozik a hurok.
0.a **A riport kapuja + a felhasználó döntése.** Futtasd: `analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only`. A visszasorolandó `<status:must_fix>` tételt (RC6) tedd `<status:suggested>`-be, a többi jelzett hibát javítsd a riportban, és futtasd újra, amíg tiszta. A kapu `[RC11]` figyelmeztetése (feltételezésnek tűnő `<status:must_fix>`, repó-bizonyíték nélkül) nem hiba: a tétel `<status:must_fix>` marad, de a felhasználónak a döntésnél a jelzéssel együtt mutatod. A hibát a kapu kimenete szerint javítod — a kimenet megnevezi a hibás helyet és a hiányzó elemet —, a keret scriptjeinek forrását nem olvasod: a visszafejtés drágább és pontatlanabb, mint egy újabb futtatás. Utána kérdezd meg a felhasználót az új `<status:suggested>` / `<status:nice_to_have>` tételekről (lásd „A felhasználó döntése"), írd a döntést a táblába, és írd meg az iteráció task-listáját. **Ha a task-lista üres** (nincs `<status:must_fix>`, és a felhasználó semmit nem kért) → ez a lezáró iteráció: ugrás a „Státusz kezelés → PASS"-ra.
1. **Célfázis meghatározása.** Az iteráció task-listájának **nyitott** tételeinek kategóriáiból (a fenti leképezés szerint) határozd meg a **legkorábbi érintett célfázist** (02/03/04). Ez a fixer belépési pontja. A hurok minden további pontja **kizárólag a task-lista nyitott tételeivel** dolgozik.
1.a **Lokális fix-batch — PÁRHUZAMOS indítás (LF1).** Mielőtt a szekvenciális útra lépnél, osztályozd a task-lista nyitott tételeit:
   - **lokális** tétel = a javítása a saját dokumentumán belül elvégezhető, és **definíció szerint nincs downstream hatása**: megfogalmazás-pontosítás, ambiguitás feloldása mérőszámmal, duplikátum-összevonás, a dokumentum hangja (6.h), útvonal-formátum (`R1`), elgépelés, hiányzó vagy elromlott `[P-…]` hivatkozás pótlása (`P2`/`P3`/`P5`);
   - **strukturális** tétel = minden más: lefedettségi rés, hiányzó task vagy plan-szekció, hiányzó elfogadási feltétel, konvenció-ütközés, KX3-csonkítás, végrehajthatósági hiba.

   **Ha a listán KIZÁRÓLAG lokális tétel van:** indítsd az érintett fixereket **egyetlen üzenetben, párhuzamosan** — dokumentumonként egyet, mindegyiknek a rá szűrt listával. Az 5. pont downstream re-deriválása ilyenkor **kimarad** (minden fixer `downstream-hatás: nincs`-et ad). Ha valamelyik fixer mégis `van`-t jelent, kezeld a szokásos módon, és az iteráció `#### <sec:an_fix>` blokkjába írd be, melyik tételt minősítetted félre.
   **Ha van a listán akár egy strukturális tétel is:** a 2. ponttól a szokásos szekvenciális út következik (legkorábbi célfázis → downstream). Az érintett dokumentum **lokális tételei ilyenkor ráülnek** ugyanarra a fixer-hívásra — külön fixer-hívást nem érdemelnek.

   > **Egy dokumentumra SOHA ne indíts két fixert párhuzamosan** — ugyanazt a fájlt írnák. A párhuzamosság dokumentumok között van, nem tételek között.
   >
   > **Miért nyer.** A gyakori eset sok apró megállapítás. Szekvenciálisan ez `02 → 03 → 04`: három fixer-hívás, plusz a köztük lévő downstream re-deriválás. Így egyetlen párhuzamos batch, aminek az eltelt ideje a leglassabb fixeré.
2. **Státusz-marker felvétele.** A célfázistól lefelé minden érintett dokumentum státuszát fordítsd a fázis-megfelelő nem-kész állapotra `[analyze-loop]` markerrel (pl. `<status:draft> [analyze-loop]`). A marker jelzi: fix-mód aktív → a fixerek automatikusan léptetik a státuszt (lásd a `[analyze-loop]` marker szabályát), és megszakítás után jelzi, hogy a doksit a hurok nyitotta vissza.
3. **Fixer-subagent indítása** a célfázishoz tartozó wrapperrel (lásd „Fixer-subagent indítása").
3.a **Írási határ — minden fixer visszatérése után (WB1).** A fixer csak a ciklus mappáján belül írhat (a `02` fix-módja a roadmapban a saját `TMP-NN` sorát is). Minden fixer-hívás után — a párhuzamos batch-ben mindegyik után, a kérdés-megállás utáni újraindításnál és a downstream fixereknél is —, **a 4.a előtt** futtasd:

   ```bash
   python3 <platform-scripts-mappa>/write-scope-check.py specs/cycle-NN-<cycle-name> --phase 05-analyze
   ```

   - **`exit 0`** → tovább a 4. pontra.
   - **`exit 1`** → **STOP.** A ciklus mappáján kívül változott valami — a fixer írta, vagy a felhasználó saját munkája áll a munkafában. Magadtól semmit nem állítasz vissza: a listázott fájlokról egyenként kérdezz, a fázis-fejléces formátumban, ezzel a kérdéssel:

     <!-- INCLUDE:lang/write-boundary.md#WB3-fajl-kerdes -->

     A felhasználó saját módosítása marad: a további futásokban add meg `--keep <fájl>`-lal, és jegyezd fel az iteráció `#### <sec:an_fix>` blokkjába. A fixeré visszaáll a script `Alap:` sorában álló commit állapotára (`git checkout <alap> -- <fájl>`; ha ott még nem létezett, töröld), és ha a változásnak a tervben a helye, indítsd újra ugyanazt a fixert azzal az utasítással, hogy a saját dokumentumába írja (ez nem új iteráció). Utána futtasd újra a scriptet.
   - **`exit 2`** (használati hiba) → írd ki a hibát, és kérdezd meg a felhasználót, hogyan folytassátok.
4. **Kérdés-megállás kezelése.** Ha a fixer az összefoglalójában nyitott kérdéseket jelentett (új `Knn` bejegyzések a `*-questions.md`-ben): tedd fel őket a felhasználónak **egyesével**, fázis-fejléccel (lásd „Fázis-fejléces kérdésformátum"), vezesd át a választ a `*-questions.md`-be (`[x]` + döntés), majd **indítsd újra ugyanazt a fixert** a most már megválaszolt kérdéssel. Ez nem számít új iterációnak.
4.a **„Változott-e egyáltalán?" őrszem — N.** A fixer visszatérése után futtasd: `git diff --stat -- specs/cycle-NN-<cycle-name>/`.
   - **Ha a diff üres**, és a fixer **nem** vett fel új `Knn` kérdést sem, akkor a dokumentumok változatlanok — a következő diagnózis **bizonyosan ugyanazokat a tételeket** adná. Ilyenkor **ne indíts újraelemzést**: állj meg, és kérdezd meg a felhasználót, hogyan folytassa (kézi javítás / a tétel elhagyása / a `conventions.md` felülvizsgálata) — a fázis-fejléces kérdésformátummal. Jegyezd fel az iteráció `#### <sec:an_fix>` blokkjába: `a fixer nem hajtott végre változtatást`.
   - **Ha a diff nem üres** (vagy van új kérdés) → tovább a 4.b pontra.


4.b **Mechanikus visszacsatolás a fixer után — G (a fixer önellenőrzése után, GS1).** A fixer a visszatérése ELŐTT maga lefuttatja a kaput, és a `kapu:` mezőben jelenti az eredményt. Ez a pont ezért **védőháló, nem alaplépés:** ha a `kapu:` mező `tiszta`, futtasd le a kaput egyszer (0. lépés, `--emit-slices`-szal, mert a szeleteknek amúgy is frissülni kell, de **`--iteration` nélkül**), és ha valóban nincs mechanikus `<status:must_fix>`, **menj tovább az 5. pontra egyetlen további fixer-hívás nélkül**. A lenti visszaküldő ág csak akkor él, ha a fixer önellenőrzése nem konvergált (`kapu: maradt — …`), vagy a kapu mégis talál valamit.
   - **Csak mechanikus `<status:must_fix>` van** (tehát kizárólag a kapu kimenete) → **küldd vissza ugyanannak a fixernek** a kapu tételeit, szó szerint. Ez **nem új iteráció**, és **nem indít elemzést**: a hurokszámláló nem nő.
   - **Nincs mechanikus `<status:must_fix>`** → tovább az 5. pontra.
   - **Korlát:** ugyanezt a visszacsatolást **legfeljebb kétszer** futtasd egy iterációban. Ha a fixer harmadszorra is mechanikusan hibás dokumentumot ad vissza, lépj tovább az 5. ponttól, és az iteráció `#### <sec:an_fix>` blokkjában jegyezd fel: `fixer mechanikus regressziója nem konvergált` — a következő iteráció diagnózisa úgyis megtalálja.


5. **Downstream re-deriválás — FELTÉTELESEN.** A felfelé javítás után a célfázis alatti fázisokat kell összehangolni (`02 → 03 → 04`) — **de csak akkor, ha a javításnak van downstream hatása.**
   - A fixer visszatérési összefoglalója kötelezően tartalmaz egy **`downstream-hatás:`** mezőt (lásd „Fixer-subagent indítása"): `nincs`, vagy `van — <mi változott, ami a következő fázist érinti>`.
   - **`nincs`** (tipikusan: megfogalmazás-pontosítás, duplikátum-összevonás, a dokumentum hangja javítása, elgépelés) → **a downstream fixereket NE indítsd el.** Egy felesleges plan- vagy as-tasks-fixer futás teljes dokumentum-beolvasással jár, és új hibát is bevihet.
   - **`van`** → indítsd a downstream fixert, és **add át neki a `downstream-hatás` szövegét** — ez a reconciliation hatóköre. Ez **célzott reconciliation, nem teljes újraírás**: a lezárt `*-questions.md` döntéseket megőrzi.
   - Ha a fixer nem adta meg a mezőt, **kérdezd vissza tőle** egy mondatban — ne tippelj, és ne futtasd el „biztos, ami biztos" alapon a teljes láncot.
   - **Minden downstream fixer után is fut a 4.b mechanikus visszacsatolás** — a `tasks.md` hivatkozási rendjét jellemzően épp a reconciliation rontja el.
6. **Az iteráció lezárása és az újraelemzés — új iteráció (SH1).** Amikor a task-lista minden tétele kész (`[x]`), írd meg az iteráció `#### <sec:an_fix>` blokkját (`Eredmény: FAIL → <sec:an_iteration> N+1`), és nyiss **új iterációt** a 0. ponttól (a hurokszámláló +1). Az új diagnózis négy elemzése **egyszer** fut, a saját hatókörében teljes módban, és két extra bemenetet kap:
   - **az előző iteráció táblája** (az azonosítók a döntésekkel) — az elemzés jelentésének **első blokkja** tételenként igazolja, hogy a javított tétel megoldódott-e (az előző iteráció azonosítói az új iteráció szövegében szerepelhetnek, az új táblában nem kell soruk), és egy újra megtalált tételnél **ugyanazt az azonosítót** használja;
   - **a tervezési dokumentumok változása**: `git diff -- specs/cycle-NN-<cycle-name>/` (a hurok alatt nincs commit, tehát a diff a hurok teljes változását mutatja) — ez **navigáció**: a megváltozott szakaszokat nézze meg először, mert ott a legvalószínűbb az új rés. A vizsgálat hatóköre viszont a **teljes dokumentum** marad.

   > **A `PASS` kizárólag teljes diagnózisból adható** — vagyis mind a négy elemzés lefutott és értelmezhető megállapítás-listát adott (a `Checks run` hét sora `✓`); a `git diff` a fókuszt adja, nem a hatókört.

### A négy elemzés (E/SH1) — párhuzamos indítás és összefésülés

Minden iteráció diagnózisát **négy párhuzamos elemzés** végzi, egymástól független hatókörrel. **Egyetlen üzenetben indítsd őket, hogy párhuzamosan futhassanak** — a fázis eltelt ideje így a leglassabb elemzésé, nem a négy összege. Az első három **ugyanazt az `as-analyzer` definíciót** hívja, más hatókörrel; a hatókör nevét és a szelet útvonalát az indító üzenetben adod meg.

| Elemzés (hatókör) | Definíció | Kategóriák | Bemenete | Prefix |
|---|---|---|---|---|
| `s1-dup-underspec` | `as-analyzer` | **1. duplikáció + 3. alulspecifikáció** (a KX3-csonkítás is) | `analyze/slices/s1-dup-underspec.md` | `AF-NN` |
| `s2-coverage` | `as-analyzer` | **2. ambiguitás + 5. lefedettség tartalmi ítélete** | `analyze/slices/s2-coverage.md` + a kapu **generált lefedettségi blokkja** + az átadó fájlok + `cycle-design-input.md` | `AC-NN` |
| `s3-conventions` | `as-analyzer` | **4. konvenció-ütközés** | `analyze/slices/s3-conventions.md` | `AN-NN` |
| `as-analyzer-exec` | `as-analyzer-exec` | **6. kategória** (a terv szövegében ígért teszt, fájlhatár, destruktív művelet, hivatkozott szimbólum, a dokumentum hangja) | `plan.md` + `tasks.md` + a kapu **`## <sec:inventory>`** blokkja | `AX-NN` |

_Mind a négy elemzés bemenete kiegészül a **rebase-fájllistával**, ha a BR1 behozta a fő branch-et (lásd lent)._

> **Ha a szeletek nem készültek el** (a kapu `--emit-slices` nélkül futott, vagy a szelet-fájl üres), az nem megállás: a szemantikai elemzések a tervezési dokumentumokból dolgoznak, ahogy a szeletelés előtt tették. Az elemzések számát és hatókörét ez **nem** változtatja meg.

**Rebase-fájllista (BR1/a) — csak ha a BR1 behozott valamit.** Ilyenkor a **forrásfa** változott, nem a tervezési dokumentumok: az elemzés a saját `git diff`-navigációjából erről semmit nem lát. Ezért add át **mind a négy** elemzésnek a fájllistát, ezzel a felszólítással:

> *„Az alábbi fájlok a fő branch behozásával (rebase/merge) érkeztek a ciklus ágába, egy másik ciklus vagy hotfix eredményeként: `<fájllista>`. Nézd meg célzottan, hogy a `plan.md` és a `tasks.md` rájuk mutató hivatkozásai, horgonyai, szignatúra- és interfész-feltevései **állnak-e még** (átnevezett vagy áthelyezett szimbólum, megváltozott paraméterlista, eltűnt export, módosult konfigkulcs). A vizsgálat hatóköre ettől NEM szűkül — ez fókusz, nem hatókör."*

A fájllista **fókusz, nem szűkítés** (ugyanaz az elv, mint a dokumentum-diffnél): a `PASS` továbbra is kizárólag teljes diagnózisból adható. A behozott változásokból eredő elcsúszás a szokásos úton megy tovább — megállapítás → legkorábbi célfázis → fixer —, **külön „rebase-javító" lépés nincs**: az önjavító hurok maga a javítás.

**Az összefésülés a te dolgod:**
1. A négy elemzés tételeit és a kapu tételeit **egy táblába** írod (`#### <sec:an_findings>`), mindet a saját azonosítójával, kategóriájával és súlyosságával. **Minden kapott azonosító bekerül** — egy tétel sem tűnhet el nyom nélkül (a kapu méri, RC4).
2. **Duplikátum-szűrés:** ha ugyanarra a `fájl:sor`-ra több elemzés is adott megállapítást, a **specifikusabbat** tartsd meg (jellemzően az `as-analyzer-exec` végrehajthatósági tételét), és a másik azonosítóját a megtartott sor `Azonosító` cellájába írd. Az azonosítót **ne írd át**.
3. **Korábban nem kért tétel:** ha az elemzés újra megtalál egy tételt, amelyet a felhasználó egy korábbi iterációban nem kért (`[ ]`), ugyanazzal az azonosítóval, `[ ]` cellával veszed fel — a döntést nem kérdezed újra.
4. **A `Checks run` tábla** hét sora (a hat kategória + a mechanikus kapu) mondja meg, mi futott le, és mennyi megállapítást hozott — a darabszám egyezik a tábla azonos kategóriájú soraival (RC4). Az `##### <sec:an_exec_checks>` nyolc sora: az `as-analyzer-exec` jelentéséből (a terv szövegében ígért tesztek, kinek a fájljait írja elő a terv, a megosztott környezetet módosító lépések, a fájl- és sorhivatkozások szimbólum-ítélete, az ágensnek szóló szöveg) és a kapu kimenetéből (futtatott scriptek és fájlok, státusz-frissítő task, a taskok jelölése, a horgonyok fájl-szintje). Hibánál a cella a megállapítás azonosítójára mutat („Hiba — lásd `AX-01`."). Szabad szöveges blokk és szabálykód egyik táblában sem áll.
5. **Ha az egyik elemzés hibára fut vagy nem ad értelmezhető listát**, a `Checks run` sorában `✗` áll, és indítsd újra azt az egyet (ez nem új iteráció). A hiányzó elemzés kategóriái **nem esnek ki** — diagnózis nélküli kategóriával PASS nem adható.

### Fixer-subagent indítása

- **Első lépés — a fixer indítása ELŐTT: a riport fejléce és a task-lista.** Írd a riport fejlécének `<field:f_current_step>` sorába, melyik fixer melyik azonosítókon fut, és állítsd az iteráció task-listáján az érintett tételeket `javítás alatt`-ra (a lista fejlécének számlálójával együtt). Csak utána indítsd a fixert. Ha a fixer futása megszakad, vagy a felhasználó leállítja, ez a két nyom mutatja meg, min dolgozott — nélkülük egy újrainduló futás nyitottnak látná a már részben javított tételt.
- A fixer-subagent **rendszerpromptja** a célfázis fixer-wrapperének telepített definíciója (a nevén hívod, nem fájlként): `as-spec-fixer` (02), `as-plan-fixer` (03), `as-tasks-fixer` (04). A wrapper **tartalmazza** a fázis Fix-mód szekcióját és a fázis minőségi kapuját (közös forrásból, build-time beemelve) — nincs duplikált javító logika, és a fázis saját kapui automatikusan érvényesülnek.
- **A fixer nem olvas fázis-skillt.** A wrapperben minden szabály benne van; ha egy fixer mégis a skill beolvasását jelenti be, az hiba (a teljes fázis újrafuttatására csábít egy célzott javítás helyett).
- **Bemenet** a subagentnek — **szó szerint, saját kiegészítés nélkül:** az iteráció task-listájának (`analyze/iter-NN/analyze-task.md`) célfázisra szűrt **nyitott** tételei **az azonosítókkal együtt** (azonosító + kategória + súlyosság + a riport részletes blokkja: a probléma `fájl:sor`-ral, a `<field:f_why_blocks>` és a `<field:f_how_correct>` mező) + a célfázis dokumentumai. A tételek és a részletes blokk szövegét átmásolod; saját „hogyan javítsd” utasítást és saját konkrétumot (cím, URL-séma, útvonal, oszlopnév, parancs) nem teszel hozzá. **Miért:** a hívó által kitalált konkrétum ellentmondhat annak, amit a dokumentum máshol rögzít, és a fixer ilyenkor az ellentmondás feloldásába kezd a javítás helyett. Az üzenet egy mondatban kimondja, hogy a `fájl:sor` hivatkozások a diagnózis állapotát tükrözik, és a szerkesztés közben elavulhatnak. A `<field:f_how_correct>` a javítás **célállapota** — ha kérdést tartalmaz, előbb a felhasználó válaszol, és a válasz megy a fixernek. Az azonosítókat **ne hagyd el és ne írd át** — a „két javítás után is visszajövő hiba" szabálya szó szerinti azonosító-egyezésre épül.
- **Kimenet** a subagenttől: (a) az elvégzett (mechanikus) javítások összefoglalója, (b) a **`downstream-hatás:`** mező (`nincs` / `van — <mi érinti a következő fázist>`), (c) a `*-questions.md`-be felvett **<status:op_new>** kérdések azonosítói — azoké a pontoké, amelyekhez valódi döntés kell —, és (d) a **`kapu:`** mező (GS1): a saját záró kapu-futásának eredménye, (e) a **`csere:`** mező (FD7): a lecserélt konkrét értékek `régi => új` párjai a javítás utáni találatszámmal, vagy `nincs`. A subagent **nem kérdez közvetlenül a felhasználótól** (nincs interaktív csatornája); csak gyűjt és visszaad. A kérdezés a te dolgod.
- **Teljességi ellenőrzés a visszatéréskor.** Vesd össze az átadott listát a fixer összefoglalójával: **minden** átadott azonosítónak meg kell jelennie vagy javítottként, vagy `Knn` kérdésként, vagy explicit „nem tudtam kezelni" indoklással. **Ha egy azonosító némán hiányzik**, ne indíts újraelemzést rá: kérdezd vissza a fixertől egy mondatban, mi lett vele. Egy némán kihagyott tétel különben úgy néz ki, mintha a fixer megpróbálta és nem sikerült volna — és a „két javítás után" szabály hamis képet adna. A „nem tudtam kezelni" tételt kérdéssé alakítod (a fázis-fejléces formátummal), mert az iteráció csak akkor zárul, ha a task-lista minden tétele kész. Ide tartozik a fixer **elakadás-jelentése** is (vészfék: ismétlődő szerkesztési hiba, a keret fájljainak megnyitása, a kapun át nem jutó saját tétel, a hívásszám-határ): a felsorolt részleges szerkesztések a dokumentumban maradnak, a tétel kérdés lesz. Ha a fixer azt jelenti, hogy az átadott leírás egy konkrétuma eltért a dokumentumtól, és ő a dokumentum szerint írt, az eltérést az iteráció `#### <sec:an_fix>` blokkjába jegyzed.
- **Ellenőrző keresés a `csere:` párokra (FD7) — a tétel lezárása előtt.** A fixer összefoglalójának minden `<régi> => <új>` párjára futtass egy keresést a régi értékre a három tervezési dokumentumban: `git grep -nF -- '<régi>' specs/cycle-NN-<cycle-name>/spec.md specs/cycle-NN-<cycle-name>/plan.md specs/cycle-NN-<cycle-name>/tasks.md`. Ha van találat, amelyet a fixer nem indokolt meghagyottként, a tétel **nem zárul**: a találatokat a következő fixer-hívás bemenetébe adod, a tétel azonosítójával. A fixer találatszámát nem veszed át ellenőrzés nélkül.

### `max X` iteráció-korlát + leállás

- **Alapérték: `max X = 3`.**
- **`X` egysége: az iteráció** — egy diagnózis + a felhasználó döntése + a javítás. Minden újraelemzés új iterációt nyit. A követő-kérdések miatti fixer-újraindítások és az egyes downstream fixer-hívások **nem** növelik `X`-et.
- **Két, egymástól független kilépési feltétel:**
  1. **Nyitott kérdés** → a hurok megáll, kérdez; a user válaszol; a hurok **folytatódik** (ez nem hiba, és nem fogyaszt iterációt).
  2. **`max X` elérve konvergencia nélkül** → a hurok feladja (lásd „Státusz kezelés → FAIL").
- **A korlát tiszta záró ellenőrzéssel `PASS` lehet.** Ha a `max X` elérésekor **nincs nyitott `<status:must_fix>`**, és csak a felhasználó által kért `<status:suggested>` javítás maradt újraelemzés nélkül, a feladás előtt egy záró ellenőrzést futtatsz: a mechanikus kaput a teljes ciklusra, és az elemzéseket a hurok javításaira szűkítve (`analyze-gate-check.py specs/cycle-NN-<cycle-name> --emit-slices --since HEAD` — a hurok alatt nincs köztes commit, így a `HEAD` óta változott sorok épp a javítások). Tiszta → `PASS`, a riport utolsó iterációja „záró ellenőrzés” jelöléssel; új `<status:must_fix>` → `FAIL` marad. A záró ellenőrzés nem nyit új iterációt, és nem javít.

### `[analyze-loop]` státusz-marker

- **Formátum:** `[analyze-loop]` suffix a státusz-érték végén, pl. `<status:draft> [analyze-loop]`, `<status:open_questions> [analyze-loop]`.
- **Jelentése:** a dokumentumot az analyze-hurok nyitotta vissza, fix-mód aktív. Amíg a marker jelen van, a fixerek a státuszt **automatikusan** léptetik (megerősítés nélkül) — eltérően a 02/03/04 normál „megerősítés a státuszváltás előtt" szabályától. A felhasználó csak a **döntésnél**, a **kérdéseknél** és a **végső PASS-nál** lép be.
- **Levétele:** PASS-kor (→ normál flow, a fixer a fázis valódi záró-státuszát adja) vagy `max X` feladáskor a vég-állapot szerint (lásd FAIL). A marker megléte egyúttal a megszakítás-utáni folytatás horgonya is.

### Commit-stratégia a hurokban

- **`analyze-loop`-ban nincs iterációnkénti commit** — zaj-mentes marad a történet.
- **Egyetlen commit a hurok lezárásakor** (PASS vagy `max X` feladás): `cycle-NN: 05-analyze`. Ez a commit **kötelező, mindkét ágon** — az eljárást (stage → commit → determinisztikus ellenőrzés → visszajelzés) lásd a *Fázis-záró commit* szekcióban (PC1).
- **Megszakítás-biztos:** a köztes commit hiányát a `[analyze-loop]` státusz-marker + a `*-questions.md` + az iterációk task-listái + a <sec:loop_log> pótolja — ezekből a folytatás rekonstruálható (lásd „Folytatás megszakított futás után").

---

## Fázis-fejléces kérdésformátum

Amikor a hurok közben kérdést teszel fel a felhasználónak, mindig jelezd, **hol jár** a hurok. A kérdés sablonja:

```
[<FÁZIS> · Iteráció <n>/<max X> · <FÁZIS>/<Knn>]
<kérdés szövege>
```

- **Fázis:** `SPEC` / `PLAN` / `TASKS` (a célfázis, ahonnan a kérdés származik).
- **`Iteráció n/max X`:** hányadik iterációnál tart a hurok.
- **`FÁZIS/Knn`:** a kérdés azonosítója fázis-prefixszel a párbeszédben (`SPEC/K07`, `PLAN/K03`, `TASKS/K02`). A **fájlokban** a kérdés sima `Knn` marad — a fájl helye (`spec-questions.md` / `plan-questions.md` / `tasks-questions.md`) kódolja a fázist.

Szabályok: **egyszerre egy kérdés**, várd meg a választ, és a válaszod végén helyezz el egy közvetlen, kattintható linket az érintett `*-questions.md`-re.

Példa:

> **[PLAN · Iteráció 2/3 · PLAN/K05]**
> A `callAcmeVerify` timeout esetén retry-zzon, vagy azonnal 504-et adjon vissza? A spec nem rendelkezik róla.
> [plan-questions.md](file:///.../specs/cycle-NN-name/plan-questions.md)

---

## analyze-report.md struktúra

Hozd létre / frissítsd a `specs/cycle-NN-<cycle-name>/analyze/analyze-report.md` fájlt (relatív útvonal-formátum a dokumentum tartalmában, `file://` tilos). **A létrehozás időpontja az első diagnózis utáni pont, nem a fázis vége** — lásd az *Élő riport (AR1)* szekciót:

```md
<!-- INCLUDE:lang/05-analyze.md#analyze-report-struktura -->
```

---

## analyze-task.md struktúra

Hozd létre a `specs/cycle-NN-<cycle-name>/analyze/iter-NN/analyze-task.md` fájlt (AD1) **az iteráció döntése után**, és frissítsd a hurok lépéseinél. Ez a fixerek munkalistája; a „miért" a riportban van, ide a **teendő** kerül:

```md
<!-- INCLUDE:lang/05-analyze.md#analyze-task-struktura -->
```

---

## Minőségellenőrzés — a jelentés lezárása előtt

A lezárás előtti ellenőrzés nagy részét a riport kapuja gépiesen végzi (`analyze-gate-check.py --report-only`, RC1–RC10) — a „Státusz kezelés" mindkét záró ágán kötelező futtatni. Amit ő mér:

- **Minden iteráció `Checks run` táblája** megvan, a hét sorral (a hat kategória + a mechanikus kapu), és alatta az `Executability checks` nyolc sora (RC5) — ez váltja ki a régi „visszaadta-e a végrehajthatósági leltárt" kérdést: egy üres tábla nem bizonyítja, hogy az elemzés lefutott, a hét kitöltött sor igen. `PASS` mellett a lezáró iteráció mind a hét sora `✓` (RC9).
- **A tábla teljes** (RC4): minden azonosító, amely az iterációban szerepel, a kapu-napló minden tétele, és a `Checks run` darabszámai egyeznek a tábla soraival; minden elemzés-tételnek van részletes blokkja.
- **A task-lista = a tábla `kötelező` + `[x]` sorai** (RC1), és a lezárt iteráció listáján minden tétel kész (RC3).
- **`<status:must_fix>` csak kritérium-kóddal és bizonyítékkal** (RC6); **a szöveg-padló** (RC7): a probléma legalább egy `fájl:sor`-t nevez meg, a mezőkben nincs szabálykód, a `<field:f_how_correct>` nem hivatkozik a diagnózis után született `TS-NN` / `TC-NN` azonosítóra; **a részletes blokk mezői** megvannak (RC2).
- **A fejléc öt sora kitöltve** (RC8) — köztük az `<field:f_analyzed_state>`: a fő branch SHA-ja, a ciklus ága és csúcsa, és hogy kellett-e behozni a friss fő branch-et. Ezt a `06` és a ciklusvég merge-ága **összeveti a saját futásakori állapottal**: ha időközben előrement a fő branch, az `analyze-report.md` `PASS`-a elavult alapon készült. (No-VCS projektben a sor értéke `—`.)
- **A döntés szabályai** (RC10): a súlyosság és a döntés-cella összeillik, egy korábban nem kért tétel nem kapott utólag `[x]`-et, és a két javítás után is visszajövő tétel cellája „döntésed kell".

Ami a te ítéleted marad:

1. **Duplikáció** — átnézve spec/plan/tasks redundanciára?
2. **Ambiguitás** — minden elfogadási feltétel mérhető/eldönthető?
3. **Alulspecifikáció** — minden komponens és feltétel meghatározott?
4. **Konvenció-ütközés** — minden tervezési döntés egyezik a `conventions.md`-vel?
5. **Lefedettség** — a kapu generált lefedettségi blokkja bekerült a riportba („<sec:an_plan_coverage>"), és az `s2-coverage` elemzés tartalmi ítélete (`Érintett DoD-sorok` + `DoD-NN`-en túli követelmények) át van vezetve rajta?
6. **Végrehajthatóság és fájlhatár** — a **mechanikus kapu** lefutott minden iterációban `--emit-slices --iteration N`-nel, és a kapu blokkjait át is adtad az elemzéseknek (AG3/AG4/SH1)?

Ha bármelyik kategória nem futott le, ne zárd le a jelentést.

> **A lezárt riport nem összefoglaló.** A tapasztalat az, hogy épp az a modell, amelyiknek érdeke a tömör lezárás, nem fogja megbízhatóan magán számon kérni ezt a listát — a riport kapuja ezt teszi gépiessé: az iterációk táblái, részletes blokkjai és task-listái a lezáráskor is megmaradnak.

---

## Státusz kezelés

### PASS (a hurok konvergált, vagy első nekifutásra tiszta)

A lezáró iteráció nem hozott javítandót: nincs benne `<status:must_fix>`, és a felhasználó semmit nem kért belőle.

Teendők **sorban**:
1. A riport már létezik (AR1) — **ne írd újra nulláról**: állítsd a státuszát `IN_PROGRESS`-ről `PASS`-ra, az `<field:f_current_step>` sort `lezárva`-ra, töltsd ki az `<field:f_iterations>` sort, írd meg a lezáró iteráció alfejezetét (`Eredmény: PASS`) és az „<sec:an_plan_coverage>" szakaszt a lezáró iteráció kapu-kimenetéből. Minden iteráció task-listáján minden tétel kész.
1.a **A riport kapuja — mechanikus, nem önellenőrzés.** Futtasd:
   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only
   ```
   **Ha `<status:must_fix>`-et ad, ne folytasd a 2. ponttal** — pótold a hiányzó sorokat, blokkokat, mezőket a riportban, és futtasd újra, amíg tiszta. Ez nem új iteráció (nem fogyaszt `X`-et): a riport a te írásod, nem a fixereké.
2. **Vedd le a `[analyze-loop]` markert** minden érintett dokumentumról — a fixerek a fázis valódi záró-státuszát adták (`<status:ready_for_plan>` / `<status:ready_for_tasks>` / `<status:ready_for_implement>`); ellenőrizd, hogy ez áll-e mindegyiken.
3. **Előbb az `after_analyze` pont** (lásd *Plugin-pontok*; `exit 2`-nél nincs commit, ember dönt). **Egyetlen lezáró commit** (a hurok alatt nem volt köztes commit) — **kötelező**: a lenti 5. pont záró üzenetének `phase-commit.py --phase 05` hívása végzi, a *Fázis-záró commit* szekció szerint (a mappa, `cycle-NN: 05-analyze`).
4. **Ha a felhasználó javaslatokat nem kért:** egy mondatban mondd meg, hányat, és hogy a riport tábláiban `[ ]` cellával visszakereshetők — a `PASS` tudatosan elfogadott javaslatok mellett született.
5. Jelezd a felhasználónak a következő lépést és a fázis indító parancsát:
<!-- INCLUDE:lang/05-analyze.md#zaro-uzenet -->
   > **Helyezd el az `analyze-report.md` közvetlen, kattintható linkjét** — a fázis saját mondatában, a `phase-commit.py` kimenete **előtt**: a script kimenete a válasz vége, utána semmi. A link mellett, szintén a script kimenete előtt, egy sor: ha a felhasználó úgy látja, hogy itt a keret akadt el (nem a projekt dokumentumai), a `/as-report-alespec-issue` elemzést ír róla a keret fejlesztőinek — ugyanígy, ha egy fixer a vészfékével állt meg.

### FAIL (`max X` elérve PASS nélkül)

A hurok `max X = 3` iteráció után sem konvergált.

Teendők **sorban**:
1. A riport már létezik (AR1) — **ne írd újra nulláról**: állítsd a státuszát `IN_PROGRESS`-ről `FAIL`-re, az `<field:f_current_step>` sort `lezárva`-ra, az `<field:f_iterations>` sorba `<max X> / <max X>`, és az utolsó iteráció `#### <sec:an_fix>` blokkjába a megrekedt állapotot (mely tétel maradt, melyik fázisnál). Az utolsó iteráció task-listáján a megrekedt tételek **nyitva maradnak**: ez a folytatás munkalistája.
1.a **A riport kapuja — mechanikus, nem önellenőrzés.** Futtasd ugyanazt a parancsot, mint a PASS ágon:
   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --report-only
   ```
   `FAIL` mellett az utolsó iteráció nyitott tételei szándékosan nyitottak maradnak (RC3 csak a lezárt iterációt nézi) — de a tábla teljessége, a részletes blokkok és a szöveg-padló itt is számít: a `FAIL` riport is ember által olvasható, javítható diagnózis kell hogy maradjon a folytatáshoz.
2. **Hagyd rajta a `[analyze-loop]` markert** az érintett dokumentumokon — így a felhasználó (vagy egy következő session) látja, hogy a hurok nyitotta vissza őket, és hol akadt el.
3. **Előbb az `after_analyze` pont `--stopped`-dal** (lásd *Plugin-pontok*; a `FAIL_*` itt csak figyelmeztet). **Egyetlen lezáró commit** — **kötelező** (a FAIL ág sem kivétel), a *Fázis-záró commit* szekció szerint; itt a záró farok nélkül, mert a fázis kérdéssel zárul, nem a következő fázisra küld:
   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase 05 --cycle specs/cycle-NN-<cycle-name> --no-close
   ```
4. Összefoglalás + kérdés a felhasználónak: foglald össze, melyik tétel nem oldódott meg és miért (pl. ismétlődő ambiguitás, amit a fixer nem tud eldönteni), és kérdezd meg, hogyan folytassák (kézi javítás az adott fázisban / döntés egy nyitott kérdésre / a `conventions.md` felülvizsgálata súlyos konvenció-ütközésnél).
   > **A válasz végén helyezd el az `analyze-report.md` közvetlen, kattintható linkjét.**

<!-- INCLUDE:shared/phase-commit.md -->

A fenti blokkban a `<FÁZIS-TAG>` értéke ebben a fázisban: **`05-analyze`**. A commit a **hurok lezárásakor, egyszer** történik — de **minden lezáró ágon** (PASS és `max X` FAIL egyaránt). A hurok alatt nincs köztes commit; a köztes állapotot a `[analyze-loop]` marker, a `*-questions.md` fájlok, az iterációk task-listái és a Hurok-napló őrzi.

> **Megállási szabály (PC1):** ha az `analyze-report.md` státusza `PASS` vagy `FAIL`, de a fázis-záró commit hiányzik (VCS-es projekt, `git log -1 --oneline` nem a `cycle-NN: 05-analyze` commitot mutatja; a `renumber` commit nem zárja a fázist), **STOP** — először commitolj, csak utána zárd le a fázist és add meg a következő lépést.

---

## Kérdezési szabályok

- Csak **egy** kérdést tegyél fel egyszerre, várd meg a választ. **Egyetlen kivétel a felhasználó döntése** (mit javítsunk): ott egy üzenetben, számozott listaként kéred be a döntést az iteráció összes új `<status:suggested>` / `<status:nice_to_have>` tételére — a lista maga a kérdés.
- A hurok közbeni kérdéseknél használd a **fázis-fejléces kérdésformátumot** (`[FÁZIS · Iteráció n/max X · FÁZIS/Knn]`).
- Minden alkalommal, amikor kérdést teszel fel vagy jóváhagyást kérsz, a válaszod végén kötelezően helyezz el egy közvetlen, kattintható markdown linket az érintett fájlra.
