# A részletes folyamatábra

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

Az alábbi részletes ábra bemutatja az egyes fázisok közötti pontos átmeneteket, a bemeneti/kimeneti fájlokat, a felhasználói interakciós pontokat (User Input), valamint a hibák esetén fellépő visszacsatolási loopokat.

```mermaid
flowchart TD
    %% Styling definitions
    classDef setup fill:#e0f2fe,stroke:#2563eb,stroke-width:2px,color:#1e293b;
    classDef design fill:#e0f2fe,stroke:#0d9488,stroke-width:2px,color:#1e293b;
    classDef dev fill:#e0f2fe,stroke:#16a34a,stroke-width:2px,color:#1e293b;
    classDef decision fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#1e293b;
    classDef doc fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef userInput fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12;
    classDef out fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b,stroke-dasharray: 5 3;

    subgraph Setup ["<b>⚙️ PROJEKT SETUP (EGYSZER)</b>"]
        P00["00 — Projekt-beállítás (as-project-setup)"]:::setup
        P00_Loop{"Vannak még kérdések?"}:::decision
        DocConv["conventions.md"]:::doc
        In00(["User Input: Projekt célok & válaszok"]):::userInput

        P01["01 — Ciklusok kezelése"]:::setup
        P01_Loop{"Vannak még nyitott kérdések?"}:::decision
        DocRoadmap["specs/roadmap.md (Státusz: Kész)"]:::doc
        In01(["User Input: HLD/LLD vagy leírás, Jira-kulcs, megadott oldalak"]):::userInput
    end

    subgraph Design ["<b>📐 TERVEZÉSI FÁZIS (CIKLUSONKÉNT)</b>"]
        P02["02 — Spec írás"]:::design
        P02_Loop{"Vannak még kérdések? (spec-questions.md)"}:::decision
        DocSpec["specs/cycle-NN-*/spec.md (Státusz: Tervezésre kész)"]:::doc
        In02(["User Input: Ciklus választás & spec válaszok"]):::userInput

        P03a["03a — Kód-terv írás"]:::design
        P03b["03b — Teszt-terv írás"]:::design
        P03_Loop{"Vannak még kérdések? (plan-questions.md)"}:::decision
        DocPlan["specs/cycle-NN-*/plan.md (Státusz: Task írásra kész)"]:::doc
        In03(["User Input: Tervezési válaszok"]):::userInput
        ExtRev(["Külső review — PR / MR a spec-re vagy a teljes tervre (opcionális)<br/>/as-external-review-create → a ciklus zárva<br/>/as-external-review-process: interjú, bedolgozás a review-ágon"]):::userInput

        P04["04 — Tasks írás"]:::design
        DocTasks["specs/cycle-NN-*/tasks.md (Státusz: Implementálásra kész)"]:::doc

        P05["05 — Analyze"]:::design
        P05_Check{"Konzisztens? (analyze-report.md)"}:::decision
        DocAnalyze["specs/cycle-NN-*/analyze/analyze-report.md (PASS/FAIL)"]:::doc
    end

    subgraph Development ["<b>💻 IMPLEMENTÁCIÓ & ELLENŐRZÉS (ITERATÍV)</b>"]
        P06["06 — Implementálás"]:::dev
        P06_Loop["Kód fejlesztése + tasks.md haladás rögzítése"]:::dev
        DocTasksReady["specs/cycle-NN-*/tasks.md (Státusz: Validálásra kész)"]:::doc
        In06(["User Input: Ciklus implementációs indítása"]):::userInput

        P07["07 — Validálás és kódreview"]:::dev
        P07_Run{"Tesztek & a validate_scan pont<br/>(tesztek: as-test-runner subagent,<br/>plugin-példányok: plugin-run.py)"}:::decision
        P07_Review{"Zöld tesztek → kódreview<br/>(as-reviewer subagent, RV1)"}:::decision
        DocReport["specs/cycle-NN-*/test-report/validate/<br/>validation-report.md<br/>+ round-NN/ (code-review.md, test-review.md, riportok,<br/>plugins/&lt;pont&gt;/&lt;példány&gt;/result.json)"]:::doc
        P07_Check{"Sikeres? (PASS)<br/>zöld tesztek + tiszta review<br/>+ tiszta tesztátnézés (as-test-reviewer)"}:::decision

        P08["08 — Doc-sync"]:::dev
        P08_Plan["as-doc-sync-planner subagent<br/>→ doc-sync-plan.md (per-fájl terv<br/>+ kész csereszöveg-patch)"]:::doc
        DocGen["docs-generated/ (system-overview, architecture, CHANGELOG, design-drift, README)"]:::doc
        P08_Gate{"Objektív konzisztencia-kapu zöld?<br/>(DS22 — ds22-gate-check.py<br/>+ TC8 — tc8-gate-check.py)"}:::decision

        P09["09 — Merge"]:::dev
        P09_DocCheck{"Változott kód a 08 óta?"}:::decision

        Merge["Merge (lokális beolvasztás a Merge típusa szerint, vagy PR — a conventions.md Merge stratégiája szerint)"]:::setup
        In08(["User Input: Merge megerősítés"]):::userInput
    end

    %% Connections
    Start([Kezdés]) --> P00

    %% User Inputs
    In00 --> P00
    In01 --> P01
    In02 --> P02
    In03 --> P03a
    In03 --> P03b
    In06 --> P06
    In08 --> Merge

    P00 --> P00_Loop
    P00_Loop -- "Igen" --> P00
    P00_Loop -- "Nem (Lezárva)" --> DocConv
    DocConv --> P01

    P01 --> P01_Loop
    P01_Loop -- "Igen" --> P01
    P01_Loop -- "Nem (Kész)" --> DocRoadmap

    DocRoadmap --> P02
    P02 --> P02_Loop
    P02_Loop -- "Igen" --> P02
    P02_Loop -- "Nem" --> DocSpec

    DocSpec --> P03a
    P03a -- "kód-fél kész (Teszt-tervezésre kész)" --> P03b
    P03b --> P03_Loop
    P03_Loop -- "Igen" --> P03b
    P03_Loop -- "Nem" --> DocPlan
    P02_Loop -. "külső review (opcionális)" .-> ExtRev
    P03_Loop -. "külső review a teljes tervre (opcionális)" .-> ExtRev
    ExtRev -. "jóváhagyva → a process beolvaszt és zár" .-> DocSpec
    ExtRev -. "jóváhagyva → a process beolvaszt és zár" .-> DocPlan

    DocPlan --> P04
    P04 --> DocTasks

    DocTasks --> P05
    P05 --> DocAnalyze
    DocAnalyze --> P05_Check

    %% Analyze önjavító hurok (05)
    P05_Check -- "FAIL" --> P05_Fixer["fixer-subagent<br/>(02/03/04 fix-mód, [analyze-loop])"]:::design
    P05_Fixer -- "fixer nyitott kérdést gyűjt<br/>(*-questions.md)" --> P05_Q(["User Input: FÁZIS/Knn válasz<br/>(orchestrátor kérdezi)"]):::userInput
    P05_Q --> P05_Fixer
    P05_Fixer -- "downstream re-deriválás<br/>02→03→04 (reconciliation)" --> P05
    P05_Check -- "max X=3 elérve PASS nélkül" --> P05_Stop["Hurok feladva → analyze-report FAIL<br/>(marker marad) + humán döntés"]:::doc
    P05_Check -- "PASS (marker le, 1 commit)" --> P06

    P06 --> P06_Loop
    P06_Loop --> DocTasksReady

    DocTasksReady --> P07
    P07 --> P07_Run
    P07 -- "PRODUCT-CHANGE: no + QUICK-CATEGORY: yes<br/>(csak tesztelési segédkód változott)" --> P07_Support["segédkód-kör: csak a gyors tesztek<br/>(statikus réteg, kódreview, nehéz tesztek, DoD nélkül)<br/>zöld → PASS · piros → a javító hurok, utána újra segédkód-kör"]:::dev
    P07_Support --> DocReport
    P07_Run -- "zöld (teljes kör 1-3. lépés)" --> P07_Review
    P07_Run -. "bukott teszt / plugin-tétel / DoD<br/>(a review nem is fut)" .-> DocReport
    P07_Review --> DocReport
    P07_Review -- "teljes kör, a ciklus a telepítést érinti, és a terv döntése igen" --> P07_Sandbox["próba-telepítés: .alespec-hooks/sandbox.sh<br/>down → up → smoke → (bukáskor diag) → down<br/>egy próba-célba — a dev-környezet futó példányához nem nyúl"]:::dev
    P07_Sandbox --> P07_DevDeploy["dev deploy, ha a projekt kéri: run-tests.py --dev-deploy<br/>deploy → health-check → dev-teszt a közös dev-környezeten<br/>(egyszeri megerősítés a futás elején; visszaállítás csak megálláskor)"]:::dev
    P07_DevDeploy --> DocReport
    P07_DevDeploy -. "exit 4: környezeti hiba → megállás + visszaállítás" .-> P07_Stop
    P07_Sandbox -. "exit 4: környezeti hiba → megállás<br/>(nem számlálódik, javító ágens nincs)" .-> P07_Stop
    DocReport --> P07_Check

    %% Validate önjavító hurok (07) — tesztek ÉS review egy hurokban
    P07_Check -- "FAIL: teszt / plugin-tétel / DoD / próba-telepítés / dev deploy<br/>(a tétel javító: mezője — a plugin-tétel<br/>a PR körén kívül mindig ide)" --> P07_Fixer["as-implement-fixer subagent<br/>(06 fix-mód, [validate-loop])<br/>munkalista: round-NN/validate-task.md"]:::dev
    P07_Check -- "FAIL: Must Fix finding (MF-NN)<br/>(javító: as-review-fixer)" --> P07_RFixer["as-review-fixer subagent<br/>(06 fix-mód, [validate-loop])<br/>munkalista: round-NN/validate-task.md"]:::dev
    P07_Fixer -- "javítás kész → könnyű kör,<br/>majd teljes megerősítő kör" --> P07
    P07_RFixer -- "javítás kész → könnyű kör,<br/>majd teljes megerősítő kör + re-review" --> P07
    P07_Fixer -. "eszkaláció / kérdés → az orchestrátorhoz" .-> P07_Classify
    P07_RFixer -. "eszkaláció / kérdés → az orchestrátorhoz" .-> P07_Classify
    P07_Check -- "a terv / spec MECHANIKUS hibája<br/>(egy parancs-cella, elírás, igazolt e2e-előfeltétel — VD3b)" --> P07_Mech["helyben javítja a validálás<br/>(a contract-guard.py dönti el, mechanikus-e)"]:::dev
    P07_Mech -- "ugyanaz a kör újra" --> P07
    P07_Check -- "nyitott Must fix — a megállás ELŐTT" --> P07_Classify{"VD3b-besorolás: tartalmi?<br/>([spec-ütközés: DoD-NN] jelölés · csak teszt/DoD-<br/>módosítással lenne zöld · le nem fedett DoD)"}:::decision
    P07_Classify -- "nem — és három kísérlet után sem zöld /<br/>nem javítható eset / drift-korlát" --> P07_Stop["Hurok megáll → STOP + failed-validation-NN.md<br/>(kódszintű döntés → 06; spec-szintű → drift;<br/>drift-korlát → a felhasználó dönt a spec-kérdésről)"]:::doc
    P07_Classify -- "igen — TARTALMI hiba (a három kísérlet után is):<br/>a helyes javítás ütközik egy DoD-NN-nel,<br/>csak teszt/DoD-módosítással lenne zöld,<br/>vagy a terv nem fed le egy DoD-ot" --> P07_Esc["Drift: spec-/plan-drift-NN.md<br/>(jóváhagyásra vár) → beépítés a helyére<br/>→ as-implement-fixer a drift taskjaira<br/>(a PR körében csak javaslat — nem EXHAUSTED)"]:::doc
    P07_Esc -. "a felhasználó jóváhagyása után:<br/>teljes kör, a számláló újraindul" .-> P07
    P07_Stop -. "kódszintű döntés: a 06 folytatja" .-> P06

    %% Validation Pass
    P07_Check -- "PASS (Igen)" --> DocStatusKesz["spec.md, plan.md, tasks.md státusza: Kész"]:::doc
    DocStatusKesz --> P08

    %% Doc-sync (08): terv → mechanikus végrehajtás → objektív kapu (NEM önjavító subagent-hurok)
    P08 --> P08_Plan
    P08_Plan --> DocGen
    DocGen --> P08_Gate
    P08_Gate -. "kapu-bukás / döntési pont → doc-sync-questions.md<br/>(ember-vezérelt javítás, DS10)" .-> P08DS_Q(["User Input: doc-sync kérdés / javítás"]):::userInput
    P08DS_Q --> P08_Plan
    P08_Gate -- "kapu zöld → docs-generated/ konzisztens" --> P09

    %% Merge (09) — a dev-teszt bukása javító hurkot indít (a validáló skill a dev-test/ mappába); a 09 maga subagentet nem indít
    P09 --> P09_DocCheck
    P09_DocCheck -. "Igen → merge előtt újra-doc-sync (DS23.2)" .-> P08
    P09_DocCheck -- "Nem → a conventions.md `## Review and merge` szerint" --> Merge["09 — Merge and deploy test (PR nélkül)<br/>a fő ág ellenőrzése (mozdult → szinkron + 07) + léptetés → megerősítés (telepítés · nem · a deploy kimarad)<br/>→ deploy + dev-teszt (ha a deploy ready és a ciklusvégi dev-teszt igen)<br/>→ roadmap-lezárás a ciklus ágán → merge (RD8) — merge előtti tesztkör nincs"]
    P09_DocCheck -- "PR submission: yes" --> MergePR["09a create-pr → 09b merge<br/>main behozása + léptetés → as-validate a pr-validate/ mappába<br/>(a próba-telepítés ugyanazzal a projekt-hookkal, a CI-ben is)<br/>→ a szolgáltató dönt a beolvaszthatóságról → merge<br/>(központi úton a CI a zöld pipáig, a merge az emberé)"]
    Merge -. "dev-teszt bukik → diagnosztika (diagnostics.log), visszaállítás nélkül" .-> P09_Loop["önjavító hurok, beavatkozás nélkül: as-validate a dev-test/ mappába<br/>(teljes kör a validate_scan pont pluginjaival, kódreview-val, próba-telepítéssel és<br/>dev deployjal a léptetett verzióval; közös számláló)"]:::dev
    P09_Loop -- "zöld → riport-kapu, újabb deploy és kérdés nélkül" --> Merge
    P09_Loop -. "kimerült / nem javítható → visszaállítás, léptetés vissza,<br/>failed-validation-NN.md (dev-test/)" .-> P07_Stop
    Merge -. "környezeti hiba (előfeltétel, elérhetetlen cél) → nincs hurok,<br/>léptetés vissza, failed-validation-NN.md (dev-test/)" .-> P07_Stop
    Merge -. "környezeti hiba után, a 09 újrafuttatásakor (okkal)" .-> P09_Skip["a dev-teszt kihagyása<br/>→ merge-megerősítés „dev-teszt nélkül”"]
    P09_Skip --> End
    MergePR -. "megáll / emberre vár → failed-validation-NN.md (pr-validate/)" .-> P07_Stop
    Merge --> End([Ciklus befejezve])
    Merge -. "segédkód-ciklus (VERSION_STEP=NONE): nincs léptetés,<br/>deploy és dev-teszt — a nyom commitja után a merge" .-> End
    MergePR --> End
    End -. "a merge után (csak a PR-es ág)" .-> DevTest["Dev deploy + dev-teszt<br/>projekt CI/CD — a kereten kívül"]:::out
```

**A plugin-pontok.** Az ábra a validálás `validate_scan` pontját mutatja; ezen kívül minden fázisnak van egy `before_` és egy `after_` pontja, és több fázisnak egy belső pontja is (például a `spec_review`, az `analyze_scan`, az `implement_check`, a `doc_sync_scan`, a 09-ben a `before_deploy` és az `after_deploy`), ahol a projekt plugin-példányai futnak. A `01`, a `02`, a `03a` / `03b` és a `06` vázlata (a roadmap-blokk, a spec, a terv, illetve az első task) előtt egy forrás-pont is fut (`cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `implement_sources`), amelynek riportja a fázis kötelező forrása. Hogy melyik pont a fázis melyik lépésénél fut, és mi a bukás következménye: [A plugin-pontok fázisonként](full-flow.md#a-plugin-pontok-fázisonként) és [Pluginok — a pontok referenciája](plugins.md#point-reference).
