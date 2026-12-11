# Teljes alespec flow (00–09)

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

Ez a fejezet a **teljes, sokfázisú** fejlesztési utat írja le a folyamatábráival — a projekt-setuptól (00–01) a per-ciklus loopon át (02–09) a merge-ig, az önjavító hurkokkal együtt. A **másik utat**, az egyszerűsített háromfázisú flow-t az [Egyszerűsített (lightweight) flow](lightweight-flow.md) oldal részletezi.

## Magas szintű összefoglalás

Ez a diagram összefoglalja a 00–09 fázisok egymás utáni folyamatát, a kezdőpontokat, az interjú loopokat és a hibajavítási visszacsatolásokat.

```mermaid
flowchart TD
    %% Styling definitions
    classDef setup fill:#e0f2fe,stroke:#2563eb,stroke-width:2px,color:#1e293b;
    classDef design fill:#e0f2fe,stroke:#0d9488,stroke-width:2px,color:#1e293b;
    classDef dev fill:#e0f2fe,stroke:#16a34a,stroke-width:2px,color:#1e293b;
    classDef review fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef doc fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef start fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b;
    classDef userInput fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12;
    classDef out fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b,stroke-dasharray: 5 3;

    %% Kezdőpontok
    Start1(["Kezdés üres projektben"]):::start
    Start2(["Új ciklus hozzáadása"]):::start
    BS(["<b>/as-brainstorm</b> (opcionális)<br/>feltáró ötletelés a spec előtt<br/>.as-brainstorm/brainstorm-NN.md"]):::userInput

    %% Fázisok dobozai
    0["<b>0. Project Setup</b><br/>(create conventions.md)"]:::setup
    1["<b>1. Init Cycles</b><br/>(create roadmap.md, cycle dir)"]:::setup
    2["<b>2. Create Spec</b><br/>(create spec.md)"]:::design
    3["<b>3. Create Plan</b><br/>(two steps: 03a code plan + 03b test plan → plan.md)"]:::design
    4["<b>4. Create Tasks</b><br/>(create tasks.md from plan.md)"]:::design
    5["<b>5. Analyze</b><br/>(cross-phase consistency check)"]:::design
    6["<b>6. Implement</b><br/>(create code from plan.md and tasks.md)"]:::dev
    7["<b>7. Validate</b><br/>(regression, plugins and E2E check)"]:::dev
    8["<b>8. Doc-sync</b><br/>(docs-generated/ konzisztencia + objektív kapu)"]:::doc
    9["<b>9. Merge and Deploy Test</b><br/>(no PR — deploy + dev-test, then merge)"]:::review
    9a["<b>9a. Create PR</b><br/>(PR submission: yes)"]:::review
    9b["<b>9b. Merge</b><br/>(validation in pr-validate/, then merge)"]:::review
    DEV["<b>Dev deploy + dev-test</b><br/>(PR path: projekt CI/CD — a kereten kívül)"]:::out
    End([Ciklus befejezve]):::start

    %% Tisztázó interjú csomópontok
    Int0(["Legfeljebb 6 mag-kérdés<br/>+ a javasolt értékes tábla egy jóváhagyása"]):::userInput
    Int1(["Felhasználói interjúk"]):::userInput
    Int2(["Felhasználói interjúk"]):::userInput
    Int3(["Felhasználói interjú"]):::userInput
    RV(["Külső review — PR / MR a spec-re vagy a teljes tervre (opcionális)"]):::review

    %% Kezdő kapcsolatok
    Start1 --> 0
    Start2 --> 1

    %% Opcionális előszoba: a brainstorm nem fázis — a munkafájlból desztillált
    %% cycle-design-input.md-n keresztül ad bemenetet a 00/01 fázisnak (BS18).
    BS -. "még nincs conventions.md" .-> 0
    BS -. "brainstorm: NN → cycle-design-input.md" .-> 1

    %% Fázisok közötti átmenetek és visszacsatolások
    0 --> 1
    0 <--> Int0

    1 --> 2
    1 <--> Int1

    2 --> 3
    2 <--> Int2

    3 --> 4
    3 <--> Int3
    2 -.-> RV
    3 -.-> RV

    4 --> 5

    %% Analyze önjavító hurok (05):
    %% FAIL esetén az orchestrátor a legkorábbi érintett fázis (02/03/04) fix-módját
    %% indítja (fixer-subagentek), majd a meglévő 2→3→4→5 forward úton re-deriválás
    %% (02→03→04) → újra-analyze, max X=3-ig.
    5 -. "FAIL → as-spec-fixer (02 fix-mód)" .-> 2
    5 -. "FAIL → as-plan-fixer (03 fix-mód)" .-> 3
    5 -. "FAIL → as-tasks-fixer (04 fix-mód)" .-> 4
    5 <--> Int5(["Felhasználói interjú<br/>(fixer nyitott kérdése → válasz → folytatás)"]):::userInput
    5 -- "max X elérve PASS nélkül → megáll + kérdez" --> StopAnalyze(["Hurok feladva — humán döntés"]):::userInput
    5 -- "PASS" --> 6

    6 --> 7

    %% Validate önjavító hurok (07) — tesztek ÉS kódreview egy hurokban (RV1):
    %% FAIL esetén az orchestrátor (07) az as-implement-fixer vagy az as-review-fixer
    %% subagentet (06 fix-mód) indítja → újra-validálás, amíg PASS — legfeljebb három
    %% javítási kísérlettel; a jóváhagyott spec/terv hibája mechanikus javítás vagy drift (VD3b).
    7 -. "FAIL (teszt/plugin-tétel/DoD vagy Must Fix)<br/>→ as-implement-fixer / as-review-fixer → re-validate" .-> 6
    %% A megállás ELŐTT besorolás (VD3b): tartalmi-e egy nyitott Must fix — a review
    %% [spec-ütközés: DoD-NN] jelölése, a javító eszkalációja is ide jön. Tartalmi → drift
    %% (a három kísérlet elfogyása sem zárja ki); csak ha egyik sem, akkor megállás.
    7 <--> Int7(["Felhasználói interjú<br/>(drift jóváhagyása · megálláskor hibaleírás)"]):::userInput
    7 -- "tartalmi hiány a spec-ben / tervben, vagy a helyes javítás<br/>ütközik egy DoD-NN-nel ([spec-ütközés]) → drift-NN" --> StopValidateEsc(["Drift jóváhagyása (felhasználó)<br/>→ beépítés → as-implement-fixer → új teljes kör"]):::userInput
    7 -- "nincs tartalmi tétel, és a korlát betelt PASS nélkül → megáll<br/>(drift-korlátnál: a spec-kérdés a felhasználó döntése)" --> StopValidate(["Hurok megáll — humán döntés"]):::userInput
    7 -- "PASS" --> 8

    %% Doc-sync (08): terv (as-doc-sync-planner) → mechanikus végrehajtás → objektív kapu (DS22).
    %% NEM önjavító subagent-hurok; kapu-bukásnál ember-vezérelt javítás (doc-sync-questions.md).
    8 <--> Int8d(["Felhasználói interjú<br/>(kapu-bukás / döntési pont → doc-sync-questions.md)"]):::userInput
    %% A ciklusvég KÉT ÁGA — a `conventions.md` `## Review and merge` szekciója
    %% dönti el, melyik fut (a PR MEGLÉTE, nem az üzemmód).
    8 -- "isolated SDD (no PR)" --> 9
    8 -- "centralized SDD (PR required)" --> 9a

    %% PR nélküli ág (09): a fő ág ellenőrzése (pr-round.py fresh) és a verzió-léptetés
    %% után — ha a deploy állapota ready és a ciklusvégi dev-teszt igen — deploy és dev-teszt, aztán
    %% KÉZI megerősítésű merge (RD8). Merge előtti tesztkör nincs: a helyi 07 a minőségi kapu.
    %% Ha a fő ág mozdult, vagy a 08 óta változott kód: szinkron, újravalidálás, doc-sync.
    9 -. "a fő ág mozdult / kód változott a 08 óta<br/>→ szinkron + 07 + 08" .-> 7
    9 -- "deploy + dev-teszt zöld → merge (manual confirmation)" --> End
    9 -. "dev-teszt bukik → diagnosztika → önjavító hurok (a köreiben dev deploy) → zöld: merge" .-> 9
    9 -. "a hurok megáll → visszaállítás → failed-validation-NN.md (dev-test/)" .-> FV

    %% PR-es ág: a PR triggereli a CI/CD-t. A 9b ugyanazt a validálást futtatja a
    %% pr-validate/ mappába, mint a helyi 07 (javító hurokkal), és csak zölden olvaszt be.
    9a --> 9b
    9b -. "kódváltozás → újra 08-doc-sync" .-> 8
    9b -. "megáll / emberre vár → failed-validation-NN.md (pr-validate/)" .-> FV
    9b --> End
    End -. "a merge után (csak a PR-es ág)" .-> DEV
    FV(["failed-validation-NN.md<br/>06 (kód) · spec-szintű döntés → drift<br/>a javasolt fázis újraindul"]):::userInput
```

## Tesztelési pontok — hol tesztelünk, és mit bizonyít

Az `as` SDD-ben a tesztelés a **fejlesztő gépén** kezdődik, és onnan két úton megy tovább — attól függően, hogy a `conventions.md` `## Review and merge` szekciója szerint van-e PR (`PR submission`). A pontok nem redundanciák: mindegyik **mást** bizonyít, és egyik sem váltja ki a másikat. A tesztek a `plan.md` gépi futtatási táblájából futnak; a tábla és a két lefedettségi tábla felépítését az [Egy ciklus artifact fájljai](cycle-artifacts.md#a-planmd-táblái) oldal „A `plan.md` táblái” szakasza írja le.

1. **`validate` (07) — a minőségi kapu**, a fejlesztő **lokális gépén**, a ciklus ágán. A validálás eleje (a `before_validate` pont) → gyors tesztek → statikus réteg (a `validate_scan` pont plugin-példányai — alapból a Sonar, `01-sonar-local`; mellette például egy lint vagy egy biztonsági szkenner, [Pluginok](plugins.md) —, és a kódreview) → nehéz tesztek → DoD-kapu → a végén, minden kimeneten egyszer az `after_validate` pont és a takarítások. A zöld teljes kör végén az **`as-test-reviewer`** ágens összeveti a teszteket a `test-conventions.md`-vel, a speccel és a tervvel. A bukás önjavító hurkot indít (legfeljebb három javítási kísérlet). Ha a `conventions.md` `Deploy állapota` `ready`, a gépi táblában **`package-smoke`** sor is kell (a telepítést érintő ciklus `nem` kipróbálási döntésénél a fejlesztő gépén nem fut): a megépített csomagot a telepítési sablon konfigurációjával indítja el, megvárja a health-checket, majd leállítja — vagy a deploy-szekcióban kimondott kivétel (`**package-smoke:** none — <ki, mikor, miért>`); egyik nélkül a validálás belépője megáll. **Ha a ciklus a telepítést érinti, és a terve a kipróbálásról `igen`-nel dönt**, a teljes kör a nehéz tesztek után **próba-telepítést** is futtat: a projekt hookja (`.alespec-hooks/sandbox.sh`) a ciklus kódját egy próba-célba (`sandbox` vagy `local-cluster` mód) telepíti és smoke-teszteli — a közös fejlesztői környezethez nem nyúl —, és a bukása a javító hurokba megy. Próba-cél csak akkor van, ha a `Próba-telepítés állapota` `ready`; minden más állapotnál a `package-smoke` véd a telepítéshez hasonló konfigurációval, és `needed` / `planned` mellett a validálás kimondja a kihagyást, a pótlás parancsával (`/as-project-setup deploy`) ([a próba-telepítés és a hook](conventions.md#a-próba-telepítés-és-a-alespec-hookssandboxsh)). **Ha a projekt kéri** (a `conventions.md` `## Telepítést érintő változások` szakaszában `Dev deploy a validálásban: yes`, a `Dev deploy útvonala` illik a projekt útjára, és a `Deploy állapota` `ready`), a telepítést érintő ciklus teljes köre a próba-telepítés után a ciklus kódját a **közös dev-környezetre is telepíti** (a ciklus-címkével), megvárja a health-checket, és lefuttatja a `dev-test` sorokat: a telepítés hibája így már a validálás javító hurkában derül ki. A futás elején egy megerősítés kell, a hurok köreiben a lépés kérdés nélkül újra telepít; a visszaállító parancs csak a hurok megállásakor fut ([mikor telepít a validálás](conventions.md#telepítést-érintő-változások-mikor-telepít-a-validálás)).
2. **PR nélküli ág: deploy + dev-teszt (`as-merge-deploy-test`, 09).** A skill a fő ágat nem hozza be, hanem megméri (`pr-round.py fresh`): ha nem mozdult — a validálás utolsó zöld teljes köre a mai fő ág csúcsán áll, és azóta nem változott kód —, újratesztelés nélkül megy tovább; ha mozdult, megáll, és a teendőt adja: `/as-synchronize`, `/as-validate`, `/as-doc-sync`, utána újra a `09`. Az ellenőrzés és a verzió-léptetés után — ha a `conventions.md` `Deploy állapota` `ready`, és a `Ciklusvégi dev-teszt` `igen` — a skill megerősítés után telepít a teszt-környezetre, megvárja a health-checket, és lefuttatja a dev-tesztet (`test-report/dev-test/`, a riportja a `dev-test-report.md`); csak zölden jön a merge — egyetlen kivétellel: környezeti hiba után a felhasználó okkal kihagyhatja a dev-tesztet, és a ciklus a „dev-teszt nélkül” merge-megerősítés után olvad be. **Merge előtti tesztkör nincs:** a helyi `07` a minőségi kapu, és a PR nélküli ág egy fejlesztős, párhuzamos merge nélküli projektre való. A deploy a merge **előtt** fut, ezért a dev-teszt bukása még a merge előtt megáll, és a `main` érintetlen marad. Bukáskor a `Hiba-diagnosztika` parancsa menti az okot (`dev-test/diagnostics.log`), és **a javító hurok emberi beavatkozás nélkül indul** — a PR körének mintájára a validáló skill fut a `test-report/dev-test/` mappába (az első kör a dev-teszt bukásából, javító ágensekkel, közös számlálóval; a teljes kör a tesztek, a `validate_scan` pont pluginjai és a kódreview után próba-telepít, majd a léptetett verzióval a dev-környezetre telepít, health-checket és dev-tesztet futtat); a zöld hurok után nincs újabb kérdés és újabb deploy: a riport-kapu és a beolvasztás jön. A visszaállító parancs csak a hurok megállásakor fut ([a ciklusvég dev-teszt hurka](self-healing-loops.md#dev-test-loop)). Kézi visszaút (hibaleírás → `06` → `07` → `08` → `09`) csak a hurok kimerülése, nem javítható eset vagy környezeti hiba után jön. Ha a deploy-lánc még sosem futott sikeresen (a `.alespec-env/deploy.env` `DEPLOY_LAST_SUCCESS` sora üres), a megerősítő kérdés kimondja, hogy ez a lánc **első futása**, és a bukás a deploy-lánc hibája (környezeti hiba), nem a cikluské.
3. **PR-es ág: a PR köre (`as-merge`, 09b).** A fő branch behozása és a verzió-léptetés után **ugyanaz a validáló skill fut** (`/as-validate`, quick-flow ciklusban `/as-validate-quick-flow`), mint a fejlesztő gépén — ugyanazokkal a tesztekkel, ellenőrzésekkel, az `as-test-reviewer`-rel és a javító hurokkal —, csak a kör mappája más: `test-report/pr-validate/`. Ha a helyi zöld teljes kör ugyanerre a kódra szól, a kör kihagyható (`skipped.md`). A beolvaszthatóságot a **szolgáltató** mondja ki (GitLabon a PR merge request, és a `detailed_merge_status` mondja meg, beolvasztható-e — régebbi GitLabon, 15.6 előtt, a `merge_status`, az ütközés, a draft-jelölés, a megbeszélések és a pipeline állapota; a jóváhagyást és a kötelező pipeline-t a branch policy adja); izolált úton az `/as-merge` a megerősítés után beolvaszt, központosított úton viszont a CI csak a zöld pipáig megy, és a PR-t az ember olvasztja be. Ha a PR-t a szolgáltató felületén olvasztják be, a beolvasztás után az `/as-finish-pr` (09c) zárja le a ciklust a fejlesztő gépén: megkérdezi a szolgáltatótól, beolvadt-e a PR, behozza a fő branch-et, és a következő lépést adja — a roadmap `✅`-je a PR-rel jött (az `/as-create-pr` írja). A dev-teszt és a kiadás a **projekt CI/CD-jéé**, a kereten kívül.

**A segédkód-ciklus.** Ha a ciklus csak tesztelési segédkódot változtatott (a `conventions.md` `## Tesztelési segédkód` táblája szerint — mock, stub, teszt-app, segédscript), a ciklusban nincs termék-változás: a `07` belépője ezt kiírja (`PRODUCT-CHANGE: no`), és a validálás segédkód-körrel, csak a gyors tesztekkel zár (statikus réteg, kódreview, nehéz tesztek, DoD-kapu nélkül); a ciklusvég (`09`, `09b`, a CI) nem léptet verziót (`VERSION_STEP=NONE`), a PR nélküli ág nem telepít és nem dev-tesztel, a PR köre is segédkód-kört futtat. A részletek: [Konvenciók](conventions.md#tesztelési-segédkód-ami-nem-a-termék).

**A tanúsítvány a helyi tesztekben.** Ha a projekt `HTTPS mindenhol: igen`, a helyi tesztekben is HTTPS fut — a mockokon és a segédkomponenseken is —, futásonként generált helyi tanúsítványokkal (`local-tls.py`), és a terv minden HTTPS-kapcsolatához egy pozitív (a megbízott CA-val zöld) és egy negatív (ismeretlen CA, lejárt, rossz hostnév → elutasítás) teszt ajánlott (a kapu javasolja, nem kötelező). Így a tanúsítvány-kezelés hibája a `07` hurkában derül ki, nem a telepített környezetben. Ha egy helyi mock mégis TLS nélkül fut, a címe a teszt-terv saját kivétel-listájára kerül (`HTTP-kivételek (teszt)`), indokkal.

**Ajánlás a PR-es ághoz:** a branch policy két kötelező jóváhagyást kérjen, egyet a **Tesztelőtől** és egyet a **Fejlesztőtől**, és a PR új commitjára a korábbi jóváhagyások évüljenek el. A keret ezt nem kényszeríti ki — a beolvaszthatóságot a szolgáltató policy-je dönti el.

**Melyik ágat válasszam?** A PR nélküli ág **POC-ra, kísérleti, egyfejlesztős** projektre való: egy fejlesztő dolgozik, nincs párhuzamos merge, ami a ciklus ágát közben elbitangolná, és a helyi `07` a minőségi kapu — ezért a merge előtt nincs külön tesztkör, a deploy pedig a merge előtt fut. **Komolyabb fejlesztésre a PR-es ág ajánlott:** ott egy második szem (a Tesztelő és a Fejlesztő jóváhagyása) és egy gépi, újrafuttatható kör is védi a `main`-t.

**És minden bukást vissza kell csatornázni** — ez az ábra utolsó eleme, nem lábjegyzet: a riport a **ciklus útvonalára** kerül (`test-report/<mappa>/`, commitolva), ha a projekt beállította, a 09-es fázisok `after` pontjain egy `webhook` vagy `command` példány **értesít**, és ha a kör emberre vár, **`failed-validation-NN.md`** hibaleírás készül: a javasolt fázissal, és a folytató paranccsal. A PR-es ágon a hurok a CI-ben javít, és ember csak akkor kell, ha a hiba három javítási kísérlet után sem szűnik meg, vagy eleve nem javítható.

```mermaid
flowchart LR
    classDef dev fill:#e0f2fe,stroke:#16a34a,stroke-width:2px,color:#1e293b;
    classDef review fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef fb fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12;
    classDef out fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b,stroke-dasharray: 5 3;

    VP1["<b>1. validate (07)</b><br/>local dev machine<br/>tests + package-smoke + code analyzer + code review + test review<br/><i>proves: the implementation matches the spec</i>"]:::dev
    NOPR["<b>2. no PR: deploy + dev-test</b><br/>as-merge-deploy-test, before the merge<br/><i>proves: it works in the test environment</i>"]:::review
    PRV["<b>3. PR: the PR round</b><br/>as-validate into pr-validate/, with the fix loop<br/><i>proves: it still works merged with the main branch</i>"]:::review
    MERGE(["merge"]):::dev
    DEV["<b>dev deploy + dev-test</b><br/>project CI/CD — outside the framework"]:::out
    FB(["<b>back-channel</b><br/>report into the cycle folder · notification (after anchors) · failed-validation-NN.md"]):::fb

    VP1 -- "no PR" --> NOPR --> MERGE
    VP1 -- "PR" --> PRV --> MERGE -. "PR path only" .-> DEV
    VP1 -. "FAIL" .-> FB
    NOPR -. "FAIL" .-> FB
    PRV -. "FAIL" .-> FB
```

> **A ciklus zárása.** PR nélkül a ciklus a **dev-teszttel és a beolvasztással** zárul (ha a `Deploy állapota` nem `ready`, vagy a `Ciklusvégi dev-teszt` `nem` — ez az alapérték —, a helyi validálás és a verzió-léptetés után csak a beolvasztással: a dev deploy és a dev-teszt ilyenkor a cikluson kívül, a CI-ban vagy kézzel történik; `needed` / `planned` mellett ezt kimondja, és a `/as-project-setup deploy` parancsot ajánlja), PR-es ágon a **PR beolvasztásával**. PR nélkül a merge-nél, PR-es ágon a **merge-kapu zöld eredménye után, a beolvasztás előtt** (a ciklus ágán, így a lezárás a PR része és a `main`-en is ott van) a roadmap `✅` jelölést kap, és a generált `cycle-status.md` is ezt mutatja. A zöld dev-teszt után a skill a `.alespec-env/deploy.env` `DEPLOY_LAST_SUCCESS` sorába írja az utolsó sikeres deploy nyomát (dátum és verzió), és a dev-teszt bizonyítékaival együtt commitolja. A PR nélküli út telepítésének paraméterei egy helyen élnek: [conventions.md: Deploy a teszt-környezetre](conventions.md#deploy-a-teszt-környezetre-a-telepítés-egy-helyen). A PR-es ágon ami utána jön — dev deploy, dev-teszt, kiadás —, az a kereten kívül van ([Az Ale-spec SDLC](alespec-sdlc.md), [Központosított SDD](centralized-ci.md)).

> *A korábbi, teljes részletes folyamatábra saját oldalon él tovább: [A részletes folyamatábra](process-diagram.md).*

## A plugin-pontok fázisonként

A fázisok meghatározott lépései **pontok**: a projekt plugin-példányai (`.alespec-plugins/instance/<NN>-<név>/config.json`) ezekre köthetők, és a pont-futtató (`plugin-run.py`) futtatja őket. A katalógus mind a 40 pontja fut. Minden fázisnak van egy `before_` pontja (a fázis elején) és egy `after_` pontja (a zárás előtt), és ahol a fázisnak természetes belső lépése van, ott egy fázison belüli pontja is. Pontonként a hívás helye, a mappa és a következmény: [Pluginok — a pontok referenciája](plugins.md#point-reference).

- **01 — ciklusok kezelése:** `cycle_open_sources` a ciklus ágának és mappájának létrejötte után, a roadmap-blokk megírása előtt — előtte, ha a pontra példány van kötve, a fázis elkéri a Jira-bemenetet (csak `jira` példánynál: egy kulcs, kulcslista vagy `nincs`; `<jira>`-s ágnév-sablonnál a fő kulcs az ágnévbe is kerül, egy kérdéssel) és a megadott oldalakat (Confluence, wiki, SharePoint, …), és megírja a `cycle-sources.md`-t, amelyet a pont példányai olvasnak, a `jira` példány eredménye után pedig a `gyerek` / `hivatkozott` sorokkal kiegészít; a forrás-pont: a példányai riportja a ciklus-blokk forrása, a blokk a `**Források — a ciklus bemenete:**` mezősorban rögzíti, és ha a forrás bukik, a fázis megkérdez (újrapróbálás, folytatás forrás nélkül vagy megállás); `after_cycle_open` — a ciklus mappájának létrejötte után, a fázis-záró commit előtt; ha megáll, commit sem készül. Ha a projektben `jira` váltó példány (`transition_map`) van kötve, itt viszi a ciklus jegyeit az első státuszba (például `In Sdd Spec`) ([Pluginok — `jira`](plugins.md#jira)).
- **02 — spec:** `before_spec` a fázis elején egyszer; `spec_sources` utána, a vázlat előtt — a forrás-pont: a példányai riportja (például egy Confluence-tér üzleti követelményei) a vázlat kötelező forrása — a spec forrásaként megadott oldalakat a fázis a pont előtt a `cycle-sources.md` *Megadott oldalak* táblájába írja (`02` fázissal), a példányok azt is olvassák —, a spec egy Források alszakaszban rögzíti, és ha a forrás bukik, a fázis megkérdez (újrapróbálás, folytatás forrás nélkül vagy megállás); `spec_review` a minőségellenőrzés része (minden ellenőrzés új futás; a javítható tételt a fázis javítja, és csak a bukott példányt futtatja újra, legfeljebb 3 kísérlettel); `after_spec` a felhasználó megerősítése után, a státusz írása és a záró commit előtt.
- **03a — kód-terv és 03b — teszt-terv:** `before_plan_code` / `before_plan_test` az elején; utána a forrás-pont, `plan_code_sources` (tervezési szabályok) / `plan_test_sources` (tesztírási szabályok), mint a `02`-ben — a terv két felében egy-egy Források alszakasszal; `plan_code_review` / `plan_test_review` a mechanikus kapu zöld eredménye után, úgy, mint a `spec_review`; `after_plan_code` / `after_plan_test` a zárás előtt.
- **04 — tasks:** `before_tasks` és `after_tasks`.
- **05 — analyze:** `before_analyze`; `analyze_scan` az önjavító hurok minden iterációjának elején, a mechanikus kapu mellett — a javítható tételei az iteráció munkalistájába kerülnek; `after_analyze` sikernél a commit előtt, bukásnál a megállás-ágon.
- **06 — implementálás:** `before_implement` (egy bekötött `jira` váltó példány itt viszi a ciklus jegyeit a megvalósítás státuszába, például `In Sdd Impl`); `implement_sources` utána, az első task előtt — a forrás-pont: a példányai riportja (kódolási és kommentezési szabályok) a kódolás kötelező forrása, a nyoma a `test-report/implement/check-log.md` `## Források — kódolási szabályok` alszakasza, bukáskor a fázis ugyanúgy kérdez; `implement_check` a fázis tesztjei után, a teszt-tartalom kapuja előtt — a gyors ellenőrzések (lint, típusellenőrzés, gyors titokkereső) `command` példányokként; javítható tételnél a fázis javít, és a bukott példányt futtatja újra (legfeljebb 3 kísérlet); ha egy ellenőrzés el sem indult (`FAIL_FATAL`), az csak figyelmeztetés: a fázis lezárható, és a validálás nem pótolja; `after_implement`.
- **07 — validálás:** `before_validate`, `validate_scan` és `after_validate`, a [validálás hurkában](self-healing-loops.md). Egy bekötött `jira` váltó példány a `before_validate`-en viszi a ciklus jegyeit a validálás státuszába (például `In Sdd Validate`); a CI-ben itt nem vált. Egy `on_fatal: ask` példány `FAIL_FATAL`-ja a `validate_scan`-en nem állítja meg a validálást: a fázis megkérdez — újrapróbálás (csak az a példány), folytatás nélküle (`--accept-skip`; a riport és a záró üzenet egy `⚠` sorban kimondja, hogy az ellenőrzés kimaradt) vagy megállás ([A pont következménye](plugins.md#consequences)).
- **08 — doc-sync:** `before_doc_sync` — itt olvassa újra egy `confluence-docbridge` `design-input` példány az LLD-t az eltérés-vizsgálathoz; `doc_sync_scan` a doksi-konzisztencia kapuja után — minden bukása megállás, a javítást ember vezeti (nem önjavító hurok); `after_doc_sync` — itt teszi közzé egy [`confluence-docbridge`](plugins.md#confluence-docbridge) `doc-sync` példány a generált dokumentumokat Confluence-ben; a sikertelen közzététel egy `⚠` sor, nem megállás.
- **09 — merge, deploy, dev-teszt:** `before_merge_deploy_test`; `before_deploy` a deploy parancsa előtt, `after_deploy` a zöld health-check után, a dev-teszt előtt (például a `zap` biztonsági szkennere) — mindkettő telepítésenként fut, és a zöld javító hurok után az `after_deploy` a javított példány ellen még egyszer; kihagyott telepítésnél és a validálás próba- és dev-telepítéseinél nem fut; `after_merge_deploy_test` csak figyelmeztet.
- **09a — PR nyitása:** `before_create_pr`, és az `after_create_pr`, amely csak figyelmeztet; egy bekötött `jira` váltó példány itt viszi a ciklus jegyeit a review státuszába (például `In Human Review`) — megállás-ágon (`--stopped`, nem nyílt PR) nem. **09b — merge:** `before_merge`, és az `after_merge`, amely csak figyelmeztet.

**A következmény.** A `before_` és az `after_` pontokon, valamint a `doc_sync_scan`, a `before_deploy` és az `after_deploy` ponton minden bukás megállás, és ember dönt (kivétel a 09-es fázisok fent jelölt `after_` pontjai). Ha egy fázis megáll, az `after_` pontja a megállás-ágon fut, és ott a bukás csak figyelmeztet. A megállt pont a teendő elvégzése után, a fázis újrahívásakor újra fut. A quick-flow és az apró út csak az `implement_check` pontot futtatja ([Könnyített folyamat](lightweight-flow.md)).

**Külső review alatt** (PR / MR a spec-re vagy a teljes tervre): a `before_` pont egyszer fut, az újrabelépés a rögzített eredményét kapja; a review-pont (`spec_review`, `plan_code_review`, `plan_test_review`) minden minőségellenőrzésnél, a review-ágon is fut, mindig új futásként; az elfogadott review után a review-pont javítható tétele megállás — a dokumentum már nem változhat, a teendő egy új review-kör (`/as-external-review-create`); az `after_` pont (`after_spec`, `after_plan_test`) csak a valódi záráskor fut, amelyet a jóváhagyás után az `/as-external-review-process` végez a ciklus ágán — a review-ág javító commitja előtt nem.

## A hibajavítás útja — egy soron kívül érkező hiba
<a id="bugfix-route"></a>

Egy hiba bármikor jöhet — egy futó ciklus közepén is. A belépő a **`/as-report-bug`**: összegyűjti a hibaanyagot (várt és tapasztalt viselkedés, repró, érintett kiadás, **reprodukáló teszt** — a teljes flow-s javításhoz kötelező, a hibajavító quick-flow-ban nem), egy kutató subagenttel **ítéletet** mond (valódi hiba, elvárt viselkedés vagy duplikátum, súlyossággal és gyanús kódúttal), és valódi hibánál **ajánl**; a döntés a felhasználóé. A belépő egy brainstormból is indulhat (`/as-report-bug brainstorm: NN`): a hibajegy a munkafájlból töltődik — a feltárt tényekből, a gyanús kódútból és a repró tervéből —, és csak a hiányzót kérdezi. A nyitott ciklusokat minden ágon megkeresi, a mostani ágtól függetlenül (`cycle-open.py --list-open`): egy aktív ciklusnál átvált az ágára, többnél megkérdezi, melyik a futó; a felfüggesztett ciklus a számozásban futónak számít. „Nem hiba” ítéletnél nincs felfüggesztés: a hibajegy `Lezárva — nem hiba` státusszal kerül a futó ciklus mappájába, és a fázisok nem olvassák be.

**A projekt hibája vagy a keret elakadása?** A `/as-report-bug` a **projekt** hibájáé. Ha a **keret** akadt el vagy viselkedett rosszul — megállt hibaleírással, kimerült a javító hurka, kézi kerülőút kellett, vagy egy review-ban derült ki, hogy rosszul irányított —, a **`/as-report-alespec-issue`** a keret fejlesztőinek ír elemzést (`.alespec-issues/`, jóváhagyás után issue a keret repójában). A megálló záró üzenetek egy sorban emlékeztetnek rá.

| Hol tart a futó ciklus | Ajánlás | Mi történik |
|---|---|---|
| nyitva, a spec még nem indult (a `01` után) | a futó ciklus része | mint a tervezésben: a `02` a hibajegyet bemenetként olvassa |
| a tervezésben (`02`–`04`) | a futó ciklus része | `bugfix-XX/bug-report.md` a ciklus mappájában — a `02`/`03a` bemenetként olvassa és bedolgozza |
| a tervezésen túl (`05`–`09`) | külön hibajavító ciklus | a futó ciklus **felfüggesztődik** (minden commitolva + `suspended.md` jelölő), és a fő branch-ről indul a futó ciklus **elé** szúrt `cycle-NN.M_bugfix_<slug>` ciklus (a futó 13 előtt `12.1`; quick-flow-val `cycle-NN.M_bugfix_quick-flow_<slug>`) — a tervezett tételek nem tolódnak |
| a futó ciklus maga is hibajavító ciklus | a futó hibajavító ciklus része | `bugfix-XX/bug-report.md` a mappájában — kérdés nélkül: futó hibajavító ciklust másik nem előzhet meg |
| csak felfüggesztett ciklus áll (más ágon is) | külön hibajavító ciklus | a felfüggesztett ciklus **elé** (`NN.M`), kérdés és újabb felfüggesztés nélkül |
| egy ciklus, amelyet egyszer már egy hibajavító ciklus miatt felfüggesztettünk (a szinkron után is) | külön hibajavító ciklus | a ciklus **elé** (`NN.M`), kérdés nélkül — a hibajavítás helye ciklusonként egyszer dől el |
| egy nyitott ciklus sincs, egyik ágon sem | külön hibajavító ciklus | fő sorszámmal (`cycle-NN_bugfix_<slug>`), kérdés és felfüggesztés nélkül; a tervezett tételek mögé tolódnak |

**A hibajavítás helye ciklusonként egyszer dől el, az első hibánál:** ha a hiba a ciklusba került, a későbbi hibák is mehetnek oda (a fázis szerinti kérdéssel); ha külön hibajavító ciklust kapott, a ciklus mappájába később sem kerül hiba — a szinkron után sem: minden újabb hiba elé szúrt, alsorszámos hibajavító ciklust kap.

**Két szempont dönti el az ajánlást:** a fázis (a tábla), és hogy **a hiba a futó ciklusé-e** (az érintett ciklus a futó, vagy a gyanús kódút a futó ciklus tervezett változásai közé esik). Egy korábbi, kiadott ciklus hibájánál az ajánlás a tervezés alatt is a külön hibajavító ciklus: a futó ciklusban a javítás a funkcióval együtt, `PATCH`-lépés nélkül menne ki. A külön ciklusnál a flow-ra is ajánlás jön: `quick-flow`, ha a javítás kicsi, egy komponensre szorítkozik, és nem kér architektúrális döntést; teljes flow, ha több komponenst érint, vagy a spec szerinti viselkedést változtatja.

A hibajavító ciklus a szokásos úton fut végig, és a merge-kor **`PATCH`**-et léptet. A záró üzenete (`09`, `09b`, `09c`; verziókezelő nélkül a `09` `n/a` ága) **figyelmeztet a felfüggesztett ciklusra**: megnevezi az ágát és a fázist, ahol megállt, a roadmap következő ciklusa helyett a szinkron parancsát és a szinkron utáni várható lépést adja, és felajánlja, hogy visszavált az ágára (a fő ágon állva a váltás parancsát — `git switch <ág>` — a `/clear` előtt adja; ha az ág egy másik munkafában áll, a `cd` sorát). Utána a felfüggesztett ágra visszatérve az első lépés a **`/as-synchronize`**: előbb gépileg ellenőrzi, hogy a hibajavító ciklus a fő branch-en már lezárt-e (a roadmap címsorán `✅` — ha nem, megáll, mert a ciklus a javítás nélkül folytatódna), utána behozza a friss fő branch-et, törli a jelölőt, és az `05`-re adja a szót — a legtöbb javítás után `PASS`, és a ciklus ott folytatódik, ahol állt. A felfüggesztett ciklus nem foglalja az implementációs sávot (egyszerre csak egy ciklus implementálhat, de a sávot csak az aktív munka foglalja), de amíg a jelölője áll, minden fázis-skill megáll. Részletesen: az [Ale-spec SDLC](alespec-sdlc.md) oldal [A hibajavítás](alespec-sdlc.md#a-hibajavítás) és [Szinkronizálás](alespec-sdlc.md#szinkronizálás--as-synchronize) szakasza.

## Egy ciklus elé szúrása — egy sürgős, nem hiba jellegű feladat
<a id="priority-cycle"></a>

Ha egy **nem hiba jellegű**, sürgős feladat nem várhat a futó ciklus végéig, a belépő a **`/as-add-cycle-before-current`** (hibánál a `/as-report-bug`). Az új ciklus **a futó ciklus elé** kerül, és a futó ciklus **számát veszi át**: `cycle-13_priority_<név>` (quick-flow-val `cycle-13_priority_quick-flow_<név>`), a roadmapban `## Cycle 13 — <cím> (priority)`. A futó ciklus és minden mögötte álló, nem lezárt ciklus — a párhuzamos tervezési ablak ágai és a roadmap tervezett tételei is — **eggyel hátrébb tolódik** (a 13-asból 14-es lesz, a 14-esből 15-ös), a futó **felfüggesztődik**. A futó ciklus az, amelyik a `06`–`09` sávban áll (a commitjaiból mérve); ha a sáv üres, a mostani ág ciklusa. A futó ciklus **bármely fázisban állhat** (`01`–`08`): ha még nincs `plan.md`-je (a `02` végén vagy közepén), az nem akadály — a script kiírja a futó ciklus meglévő dokumentumait a státuszukkal, és a hiányzót *„még nincs — nem akadály”*-ként.

**Miért átszámozás, nem alsorszám:** a hibajavító ciklus a futó elé alsorszámmal kerül (`12.1`), és a tervezett tételek nem tolódnak — de egy `12.1` elé már nincs szabad szám, és több sürgős ciklus nem sorolható be egymás elé. Az átszámozás bármennyit enged: egy előrevett ciklus futása közben a parancs újra hívható — akkor ő a futó, és ő tolódik hátrébb (az új előrevett ciklus 13, a korábbi 14 lesz, az eredeti 15).

**Melyik ágon mi történik.** Az átszámozást egy script végzi (`cycle-renumber.py`), egy hívással: minden eltolódó ciklust **a saját ágán** számoz át — a mappa és az ág új nevet kap, a roadmap címsorai és a rájuk mutató hivatkozások eltolódnak, a futó ciklus mappájába a felfüggesztés jelölője kerül, és egy `cycle-<új>: renumber (…)` commit rögzíti. Az átszámozás nyoma egy közös, csak hozzáfűzött napló: `specs/renumber-log.md` — minden érintett ágon ugyanaz. Az új ciklus ága a fő ágról nyílik, de a roadmapot és a naplót a futó ciklus ágáról veszi át. A script nem pushol: a már feltolt ágakhoz a parancsokat adja (az új ág feltolása, a régi törlése), és a skill egy jóváhagyással futtatja őket. A mappa dokumentumainak címsora is az új számot kapja (`# Cycle 14: <név>`); a roadmap idézőjeles szövege (például egy LLD-fejezet címe, `"Cycle 1 — Core"`) és az egyjegyű számozás (`cycle-1`) nem a roadmap ciklusára mutat, ezért marad.

**Mikor áll meg változás nélkül.** A futó ciklus munkája előbb commitolva (a felfüggesztés előtti commit a kódot is viszi; új fájl a `--add` kapcsolóval). Megáll, ha egy eltolódó ciklusnak **nyitott külső review-ja** van (`Várakozik` / `Változtatást kér` eredményfájl): az ág átnevezése a PR célágát törölné — előbb a review-t kell végigvinni vagy lezárni. Quick-flow-val megáll, ha a projektnek még nincs lezárt teljes ciklusa (`docs-generated/system-overview.md`): az első ciklus csak teljes lehet. Mindkét őr az átszámozás **előtt** áll meg, így a futó ciklus nem marad félbe felfüggesztve.

**A futó ciklus kódja.** Az előrevett ciklus a fő ágról indul: nem látja, amit a futó ciklus már elkészített, de még nem olvasztott be. Ezért a parancs megkérdezi, épít-e a feladat erre a kódra; ha igen, azt ajánlja, hogy a feladat a futó ciklus **után** jöjjön, tervezett ciklusként — a döntés a felhasználóé. Ha mégis előre kéri, a függés a ciklus `cycle-design-input.md`-jébe kerül (melyik rész, és hogy a ciklusnak magának kell megírnia), a felfüggesztett ciklus pedig a visszatérésekor egyezteti (`/as-synchronize`).

**A szinkron és a régi számú commitok.** Átszámozás után a ciklus korábbi commitjai a régi számot viselik (`cycle-13: 05-analyze`), és ugyanazt a számot az elé szúrt ciklus új commitjai is. A keret a ciklus commitjait ezért a mappája szerint keresi, a napló alapján: a régi számú commitot megtalálja, az elé szúrt ciklusét nem keveri bele. A roadmap összefésülése (`roadmap-merge.py`) a három változatot előbb a napló rajtuk még nem szereplő sorai szerint tolja el — utána a szám szerinti párosítás helyes.

**A visszatérés** ugyanaz, mint a hibajavító ciklus után: az előrevett ciklus a szokásos úton fut végig (a merge-kor `MINOR`, nem `PATCH`), a ciklusvég záró üzenete a felfüggesztett ciklusra figyelmeztet, és az első lépés a felfüggesztett ágon a **`/as-synchronize`**. A különbség a hibajavító úthoz képest: ott alsorszám (`12.1`) és `PATCH`, a tervezett tételek nem tolódnak; itt átszámozás és `MINOR`, a futó ciklus és a mögötte állók hátrébb kerülnek. Egy csak előrevett ciklus miatt felfüggesztett ciklusnál a hibajavítás helyéről még nem dőlt el semmi: az első hibánál a kérdés megmarad.

## A tervezési fázisok írási határa

A `02`, a `03a`, a `03b` és a `04` — az `05` javító ágensei és a quick-flow 1–2. fázisa is — **a ciklus mappáján kívül semmit nem ír**: forrást, konfigurációt, template-et, scriptet, a `conventions.md`-t, a `docs-generated/`-et, más ciklus mappáját sem, **akkor sem, ha a felhasználó kifejezetten kéri.** Az egyetlen kivétel a `02`-é: a spec ideiglenes szerkezeteinek kivezetési sora a roadmapba. Bármely fázis fűzhet hozzá a roadmap bemeneti szakaszaihoz, és **más ciklus `spec-input-for-upcoming.md`-jében egy meglévő tételt lezárhat** (`[x] … → átvéve / beépítve / továbbadva / elvetve: …`, a szöveg változatlan) — mást ott sem.

Ha a felhasználó tervezés közben egy fájl módosítását kéri („írjuk át a template-et is"), az **specifikációs kérés**: a saját dokumentumba kerül a konkrét tartalommal (mit, melyik fájlban, mire), és az ágens kimondja, hogy a tervbe írta, a `06` hajtja végre. A `02` viselkedésként vagy elfogadási feltételként a `spec.md`-be írja, a `03a` `[P-…]` bejegyzésként a tervezett módosítások közé, a `03b` teszt-artefaktumnál (tesztfájl, fixture, mock) szintén `[P-…]` bejegyzésként, a `04` taskként.

**Ha a kérés a `conventions.md`-t érinti** (egy kapu-beállítás, egy teszt-parancs), a fázis egy kérdéssel eldönteti az útját, ajánlással: **a ciklus része** (a ciklus kódjával együtt mozog — új riport-sor, új teszt-kategória): a terv rögzíti, a `06` hajtja végre, a kapu ugyanabban a ciklusban újra fut; **projekt-konvenció**: a fázis a fájlhoz nem nyúl, a tervbe sem írja, hanem egy kimásolható parancsot ad — `/as-project-setup <szakasz> <a kérés egy mondatban>` (például `/as-project-setup test-report a lefedettségi riport kerüljön a riport-táblába`; egy plugin-példány beállítása: `./alespec plugin update 01-sonar-local`); a hosszabb, több szakaszt érintő kérést a `.alespec-requests/conventions-NN.md` fájlba írja, és a parancs `/as-project-setup kérés: .alespec-requests/conventions-NN.md`. Ugyanezt a parancsot adja minden fázis és segédparancs, amely a `conventions.md`-t nem írhatja (a validálás, a doc-sync, az apró út, a brainstorm, a keret-hibajelentés) — lásd [conventions.md](conventions.md). **Egy kivétel, kérdés nélkül:** ha a `03b` elején a tervezett kategóriák száraz kapu-futása szerint egy kategória hiányzik a `conventions.md` szótárából, a `03b` maga írja meg a `.alespec-requests/conventions-NN.md` kérést (a szótár bővítése, a futtatási sorok — a kapu kiírja a javaslatot), és kiírja a pontos parancsot.

A határt gép őrzi: a fázist lezáró `phase-commit.py` hívás a commit előtt lefuttatja a `write-scope-check.py`-t, amely listázza a ciklus mappáján kívüli változásokat (a commitolatlan munkafát és a ciklus ágának saját commitjait az előző fázis-záró commit óta). Találatnál a hívás commit nélkül megáll, és a fázis fájlonként megkérdezi, mi legyen vele (a felhasználó saját fájlja marad, és az újrahívás `--keep`-pel kihagyja; az ágensé visszaáll) — automatikus visszaállítás nincs. Utána a hívás a ciklus mappájának új soraiban az egy sorba írt felsorolást keresi (`list-format-check.py`): találatnál commit nélkül megáll a sorokkal, a fázis egymás alatti listává bontja őket, és újrahív ([Minőségi kapuk](quality-gates.md#felsorolások-egymás-alatt-list-format-checkpy)). A validálás sikeres lezárása (`07`, a quick-flow validálása) előtt a hívás a validálás záró kapuját is lefuttatja (`validate-gate-check.py … --stage close`): piros kapuval nincs commit, így egy kézzel lezárt, a lépéseit kihagyó validálás nem kerülhet be. A stage után a validált kódot a commitolandóval is összeveti: eltérésnél commit nélkül megáll, fájlonként a teendővel (egy tesztfutás nem követett terméke → `.gitignore`-sor; egy kimaradt új forrásfájl → `--add`; változott kód → új kör). Minden fázis-záró commit megáll a `specs/` alatti idegen, nem követett úton ([Minőségi kapuk](quality-gates.md#a-validált-kód-és-a-commitolt-kód-phase-commitpy-run-testspy)).

**Ki mit kérdez a tervben.** A `03a` a kódról kérdez, és teszt ügyben **nem kérdez és nem ír**; a teszttel kapcsolatos minden egyeztetés a `03b`-é, az **E2E teszt-stratégia** a `03b` első, kötelező kérdése.

**Az architektúra a tervben.** A „döntésre hivatkozz — a végrehajtást írd ki” szabály az architektúrára is áll: hogy a projekt rétegzett, és milyen feldolgozási modellt követ, az döntés (a `conventions.md` `## Architektúra` szakasza); hogy ebben a ciklusban melyik változás melyik rétegbe kerül, és a hívás milyen úton megy át rajtuk, az végrehajtás — a `03a` ezért minden tervbe megírja a `### Architektúra a ciklusban` alszakaszt, rétegtábla mellett minden `[P-…]` bejegyzésbe a `Réteg:` mezőt. „Nincs előírt architektúra” csak a szakasz kimondott `nincs előírás` sorával állhat; a hiányzó szakaszon a fázis belépője megáll, és a `/as-project-setup architecture` parancsot adja.

**A telepítést érintő ciklus.** Ha a ciklus a futtató környezet manifestjét vagy konfigurációját érinti — minden, ami nem sima csomag-csere: konfigurációs kulcs a telepítési készletben, új titok, új környezeti változó, tanúsítvány, domain —, a `03a` ezt a terv `Telepítés` alszakaszában kimondja (`Telepítést érint: igen — <mi változik>`), és **megkérdezi, kipróbálja-e a validálás a telepítést** — a választ a mellette álló `Telepítés kipróbálása a validálásban: igen | nem — <indok>` mező rögzíti (a kérdés mindig az `igen`-t ajánlja). `igen`-nél a telepítés kipróbálása **a ciklus saját, tesztelt feladata** lesz: a validálás teljes köre próba-telepítést futtat (próba-cél nélkül a telepítéshez hasonló `package-smoke`-ot; ha a projekt kéri, dev deployt is), nem a ciklusvég dev-tesztje fedezi fel. `nem`-nél a fejlesztő gépén a próba-telepítés, a `package-smoke` sor és a dev deploy kimarad (a lépés-tábla a terv döntésével mondja ki), az indok mellett egy mondat a maradék kockázatról: PR nélkül a telepítési készlet hibája legkorábban a ciklusvég deployjában derül ki; PR-es úton a PR köre a CI-ben akkor is próba-telepít. A régebbi, a döntés-mező nélküli terv a validálás belépőjén megáll: a mezőt egy drift pótolja, a Felhasználó válasza alapján. A kapu a `conventions.md` `## Telepítést érintő változások` szekciójának feltételeiből ismeri fel (egy `files` mintára eső `[P-…]` fájl; a `Konfiguráció-életút` tábla egy `config` feltételt kiváltó sora): jel mellett a hiányzó mező vagy a `nem` megállítja a tervezést.

**A buildet építő ciklus.** Ha a `conventions.md`-ben `planned — <parancs>` sor áll (a beállítás felismerte a stacket, de a build vagy egy darabja — például a JUnit-riportoló — még nincs meg; `conventions-check.py planned` sorolja fel), az `01` a következő ciklus `cycle-design-input.md`-jébe kötelező tételként írja. A `03a` a terv fejlécében kimondja (`A ciklus a buildet építi: igen`), és a build-fájlokra meg a `conventions.md` tervezett soraira `[P-…]` szekciót ad; a `03b` gépi táblája a valódi parancsot írja (a munkakönyvtárral). A `06` a sort a valódi parancsra írja át, a próba a `07` validálásában fut. Amíg `planned` sor nyitva van, a `07` és a `09` megáll rajta a javító paranccsal. A build-szekció (`[P-BUILD]`) alatt a `03a` egy **build-fogyasztói leltárt** ír: soronként egy parancs, amelyet a tervezett buildnek futtatnia kell — a `planned` sorok, a ciklus végéig futó horgonyra (`implement_check`, `validate_scan`) kötött plugin-példányok parancsai és a tesztkeret —, mellette a függőség vagy build-plugin, amely futtathatóvá teszi, vagy `nem ebben a ciklusban — <ok>`. A terv kapuja méri, hogy a leltár megvan, és hogy a parancsok Maven-, Gradle- és npm-pluginjai a build-szekcióban vagy az új függőségek között állnak; ha nem, a `03a` maga javítja (gyakorló módban is).

**A telepítés a tervben.** Ha a `Konfiguráció-életút` tábla egy sorának `Dev deploy` cellája telepítéskor beadott forrást nevez meg (környezeti változó, titok, ConfigMap/Secret, sablon-paraméter, Helm-érték, mount), a cellában ott kell lennie a telepítési sablont módosító `[P-…]` hivatkozásnak vagy a meglévő sablon fájljának (`fájl` vagy `fájl:sor`) — különben a beállítás csak lokálisan létezne. A formát az `05` gépi kapuja (`Must fix`) őrzi, a tartalmat az `as-analyzer-exec`: tényleg a sablont módosítja-e a `[P-…]`, és titok esetén szerepel-e a neve a deploy-szekció `Szükséges titkok` mezőjében.

**Külső review a spec-re és a tervre (opcionális).** A kész, de még nem készre állított spec-re (`02`), vagy a teljes tervre (a kód-terv és a teszt-terv együtt, a `03b` végén; a kód-terv egymagában nem megy review-ra) a felhasználó a ciklus ágáról PR-t (GitLabon MR-t) kérhet (`/as-external-review-create`, csak GitHubon és GitLabon): a dokumentum előbb lekerül a ciklus ágáról, utána egy review-ágra (`<a ciklus ága>--review-<02 | 03b>`) kerül — így a PR a teljes dokumentumot mutatja, új fájlként, és a review idejére a ciklus ágán nincs `spec.md` / `plan.md` —, a dokumentum státusza `PR feldolgozás alatt`, a PR a ciklus ágára nyílik, és a ciklus mappájába az eredményfájl (`<spec|plan>-pr-result-<N>.md`) kerül. Innentől a ciklus zárva: minden más parancs belépője megáll, és a PR mellett az `/as-external-review-process pr: <N>` parancsot adja (kivétel a tárgy saját fázisa a bedolgozáshoz, a cikluson kívüli parancsok és a ciklus elvetése). A review-ág nem ciklus-ág: a nyitott ciklusok listája kihagyja. Az `/as-external-review-process`-t a PR szerzője futtatja: a kolléga megjegyzésein egyenként végigkérdez, és a módosítandókat tételként (`Rnn`) írja az eredményfájlba; a tárgy fázisa a tételeket a review-ágon dolgozza be, a javítást ugyanerre a PR-re commitolja és pusholja (`phase-commit.py --phase external-review`, a fázis írási határával), és nem zár. Review alatt csak a dokumentum (és a hozzá tartozó, gépi úton írt fájlok: az eredményfájl, a review-pontok kimenete, a `cycle-status.md`, az `ale-spec.version`) változhat: a commit és a zárás is megáll, ha más változott. Ha egy kolléga a review-ág utolsó commitja után jóváhagyta a PR-t, és minden tétel be van dolgozva, a process beolvasztja a PR-t, átvált a ciklus ágára, törli a review-ágat (helyben és a távolin), és a szokásos módon lezárja a fázist. A beolvasztás nélkül lezárt PR elutasítás: a piszkozat `Piszkozat` státusszal visszakerül a ciklus ágára, és ott dolgozható be. **Gyakorló telepítésben** (`--training-mode`) ugyanígy: a `02`, a `03a` és a `03b` a tartalomról nem kérdez, de a `02` és a `03b` záró kérdésénél külső review is kérhető, és onnan az út ugyanez. A részletek: [A ciklus fájljai](cycle-artifacts.md).

## Hibaleírás, újranyitás és az előrébb járó fő branch

**A hibaleírás oka: ellenőrzött vagy feltevés.** A hibaleírás nem örökli az előzménye okát, és a fejléce kimondja, hogy az ok ellenőrzött (a bizonyíték-mappában egy ellenőrzés kimenete vagy egy `fájl:sor` igazolja) vagy feltevés (akkor az első teendő az ellenőrzése) — a `failed-validation.py check` kapu ezt a commit előtt méri.
<a id="main-ahead"></a>

**Ha a fő branch előrébb jár.** Minden fázis-skill elején a `main-ahead-check.py` megnézi, nem ment-e előre a fő branch a ciklus ága alatt. Ha igen, a fázis **megáll**, kiírja a tényt és a legújabb commitokat, és felajánlja a kimásolható `/as-synchronize` parancsot. A `00`/`01`, a cikluson kívüli segédparancsok és a CI-futás nem áll meg ezen; a ciklusvég sem itt, hanem a saját lépésében: a PR-es ág (`09b`) maga hozza be a fő branch-et, a PR nélküli (`09`) a saját ellenőrzésével (`pr-round.py fresh`) megáll, és a szinkron meg az újravalidálás parancsát adja. Ugyanez a hívás ezt megelőzően a `conventions.md` formátumát, a felfüggesztett ciklust és a skillnek szükséges, még el nem döntött mezőket is nézi — ezek CI-ben is megállítanak ([Minőségkapuk](quality-gates.md)). A szinkronizálás három ága (a visszatérés után, a bugfix a futó ciklusban, és „csak előrébb jár a fő branch") a ciklus helyzete szerint ad át: elemzés után az `05`-nek, tervezés közben a soron következő fázisnak, quick-flow ciklusban a quick-flow-nak ([Az Ale-spec SDLC: Szinkronizálás](alespec-sdlc.md#szinkronizálás--as-synchronize)).

**Az újranyitás útja.** Ha egy kész fázisnak új bemenet érkezik — egy `Rögzítve` hibajegy (`bugfix-XX/`) vagy egy `Nyitott` **`failed-validation-NN.md`** hibaleírás —, a fázis **újranyitja a saját dokumentumát** (`Piszkozat`; a `03b` `Teszt-tervezésre kész`-re, a `06` `Implementálásra kész`-re nyit), bedolgozza a bemenetet, a bemenet státuszát `Bedolgozva`-ra írja, majd a lánc a következő fázisokon végigmegy. Ha a bemenet korábbi fázisnak szól, a fázis megáll, és oda irányít.

**A `failed-validation-NN.md`.** Ha egy ellenőrzés emberre vár — a validálás megállt (három javítási kísérlet után, vagy mert a hiba nem javítható), a dev-teszt javító hurka megállt (kimerült, nem javítható, vagy környezeti hiba), vagy a PR köre megállt —, hibaleírás készül abban a mappában, ahol a kör futott (`validate/`, `pr-validate/`, `dev-test/` — itt a `diagnostics.log`-ra hivatkozik, és a deploy-lánc első futásánál környezeti hibát ír le, fázis nélkül): mi bukott, miért állt meg a hurok, mit próbált, melyik fázisban lehet a hiba, és a **folytató parancs** (`input: @…/failed-validation-NN.md` — a záró üzenetben a `phase-close.py` választja ki a `Javasolt fázis` mezőből: kód → `/as-implement`, generált dokumentáció → `/as-doc-sync`; drift-javaslatnál és a drift-korlátnál nincs parancs, a döntés a felhasználóé). Életútja `Nyitott` → `Bedolgozva` → `Lezárva`: a bedolgozó fázis `Bedolgozva`-ra írja, az ellenőrzés következő zöld futása zárja. A sorszám mappánként folyamatos, és nem hasznosul újra. **A validálás tervezési dokumentum státuszát nem változtatja** — a leírás a bemenet, a fogadó fázis dönt a saját dokumentumáról. Helyben a konzol, a PR-en a PR-komment írja ki a teljes folytató promptot. **A hibaleírás a valódi megállást írja le** (külső ok, a hurok nem konvergál, a drift-korlát, a PR körében a jóváhagyás hiánya): a terv és a spec hibája nem hibaleírás, hanem mechanikus javítás vagy drift (4.6) — a hibaleírás fogadó fázisa a `06` (csak **kódszintű** döntésnél) vagy a `08` (generált dokumentáció); a spec / `DoD` szintű döntés `drift-NN`. **A megállás előtt besorolás fut:** ha egy nyitott `Must fix` tartalmi — köztük, ha a helyes javítás egy jóváhagyott `DoD-NN` szövegével ütközik (a review `[spec-ütközés: DoD-NN]` jelölése) —, a validálás driftet nyit, és nem áll meg; a három javítási kísérlet elfogyása ezt nem zárja ki. Egy jelölt tétel mellett a hibaleírás nem javasolhatja a `06`-ot (a `validate-gate-check.py` bukik). **Semmilyen validálási kimenet nem küld vissza specifikálni vagy tervezni** — sem a hibaleírás, sem a záró üzenet, sem egy ágens jelentése.

## A jóváhagyott spec és terv változása: mechanikus javítás vagy drift

A spec és a terv komoly jóváhagyáson megy át, ezért a jóváhagyás után **egyetlen fázis sem küldi vissza a felhasználót** a spec- vagy a tervezési fázisba. **A jóváhagyás** a felhasználó kifejezett megerősítése — és ha külső review-t kért, az elfogadott review is: a PR-t a szerzőn kívül valaki a review-ág utolsó commitja után jóváhagyta, és az `/as-external-review-process` beolvasztotta a ciklus ágára (a szerző saját, jóváhagyás nélküli beolvasztása csak a felhasználó kifejezett, ki-és-miért felülbírálásával fogadható el). A fázist ekkor a process zárja a ciklus ágán; a jóváhagyás utáni változás egy új review-kör (a záró commit ezt méri). Két út van:

- **Mechanikus hiba** — ami nem változtat azon, mit kell a ciklusnak teljesítenie, mit tesztelünk és mi az elvárt eredmény: egy elírás, egy kereszthivatkozás, a gépi futtatási tábla egy parancs-cellája, két dokumentum eltérése a jóváhagyott érték javára, és egy futás közben igazolt futtatási előfeltétel (környezeti változó, indító flag, port) pótlása a terv `E2E infrastruktúra` / `Környezeti koordináták` szakaszában, ha a viselkedést nem változtatja. Ezt bármelyik fázis kérdés nélkül, helyben javítja (az `05`, a `06`, a `07` és a javító köre is), a `tasks.md`-t pedig bármikor. Hogy a javítás tényleg mechanikus volt-e, azt gép dönti el: a `contract-guard.py` a régi és az új dokumentum **szerkezetét** veti össze (a `DoD`-sorok, a `TS-NN` blokkok elvárt eredménye, a futtatási tábla tartalmi oszlopai és a parancs szelektora), ugyanazokkal a parserekkel, amelyekkel a kapuk olvasnak.
- **Tartalmi változás** — valami nem valósítható meg úgy, ahogy kitaláltuk; valami kimaradt; új igény jött. Ez **drift**: sorszámozott (`drift-NN`, ciklusszintű), ok-kategóriás (`nem megvalósítható` · `kimaradt` · `új igény`), a felhasználó által sorban (spec → plan → tasks) jóváhagyott módosítás. A drift-fájlok (`spec-drift-NN.md`, `plan-drift-NN.md`, a `tasks.md` `## drift-NN` szekciója) a jóváhagyásig élnek külön; utána a változás a dokumentum helyére épül `(drift-NN)` jelöléssel, a dokumentum végén `Módosítások` naplóval — így minden script a friss állapotot olvassa. A `DoD`-gyengítést a drift-fájl kiemelt sorban mondja ki.

Driftet a `06` (a terv a valóság miatt nem valósítható meg úgy), a `07` (a validálás tartalmi hiányt talál, vagy a helyes javítás ütközik egy `DoD-NN` szövegével — a review `[spec-ütközés: DoD-NN]` jelölése —, vagy a javító ágens eszkalál: a javító eszkalációja és kérdése mindig az orchestrátorhoz megy, és a besorolás dönt; a drift taskjait az `as-implement-fixer` végzi, utána új teljes kör jön, a számláló újraindul; a drift a három javítási kísérlet elfogyása után is nyitható) és a felhasználó kérése hoz létre (a `02`/`03` újrafuttatása egy jóváhagyott dokumentumon, az `05` lezárása után). A PR körében nincs, aki jóváhagyjon: ott a validálás drift-javaslatot ír, és emberi döntésre megáll (a `pr-round.py` ezt nem kimerülésnek, hanem emberi döntésnek sorolja be, akkor sem, ha a három kísérlet elfogyott). Függő drift mellett a `06`, a `07`, a `08` és a ciklusvég nem indul (`drift-check.py`); a validálásban ciklusonként legfeljebb három drift születhet. A quick-flow-ban nincs drift: a validálás a `spec-plan.md`-t közvetlenül javítja, a tesztek csendes gyengítését a `contract-guard.py` ott is jelzi. **A következő ciklusnak szóló információ** nem drift: azonnal a roadmap célciklusának `Input from prev cycle` alszakaszába kerül, hozzáfűzéssel (ha a célciklus még nincs a roadmapban, az `Input for future cycles` szakaszba, és az `as-add-cycles` osztja be). Ha a tétel a **következő** ciklusnak szól, és egy mondatnál több konkrét adatot hordoz (mezőlista, hibaesetek, példa kérés / válasz), a részlet a saját ciklus `spec-input-for-upcoming.md`-jébe kerül, a roadmapba csak egysoros mutató: az `as-add-cycles` a következő ciklus felvételekor átveszi (az előző ciklus fájljából, és biztonsági hálóként minden más ciklusmappából) az új ciklus `spec-input-from-prev.md`-jébe; ha a következő ciklus már fel volt véve, annak `02`-je a mutatót követve a forrásfájlból dolgozik.

**Visszaküldés a tervezési szakaszban.** Ha egy későbbi tervezési fázis (`03a`, `03b`, `04`) egy korábbi fázis lezárt dokumentumában olyan hiányt talál, amely nélkül nem tud tovább dolgozni, és amelyet nem ő pótol (a spec-ből hiányzik egy teszteset, a kód-tervből egy koordináta, a tervből egy task alapja), az okot az `input-from-next.py` egy átadó fájlba írja — `spec-input-from-next.md` a spec fázisnak, `plan-input-from-next.md` a kód- vagy a teszt-tervnek —, minden hiányt egy kötegben (páronként legfeljebb két köteg; a korlát fölött a fázis feltevéssel dönt, vagy egy kérdést tesz fel ajánlással; az ellentmondó mondatot és a végrehajtási részletet eleve feltevésként dönti el), megmondja, hova írta, a célfázis parancsát adja, és megáll; a saját félkész dokumentuma a munkafában marad. A célfázis a nyitott tételt nyitott bemenetnek látja: újranyitja a dokumentumát, bedolgozza a hiányt, lezárja a tételt, és a záró üzenete a küldő parancsát adja. Amíg a tétel nyitott, a terv kapuja megáll rajta. A kis rést — egy táblasor, egy koordináta, egy jelölés, egy DoD- vagy teszteset-mondat pontosítása, termelő kód nélkül — a `03b` nem küldi vissza, akkor sem, ha a belépő kapuja (a kód-terv kapuja) találja: megmutatja a változást (mostani → új, egy mondat indokkal), egy jóváhagyásra maga írja be, és lezárt kérdésként nyomot hagy; visszaküldés és megállás csak érdemi változásnál jár (új termelő `[P-…]`, architektúra, új vagy elhagyott követelmény), vagy ha a felhasználó így választja. Ez csak az elemzés (`05`) lezárásáig él — utána a jóváhagyott dokumentum változása drift ([Ciklus-artefaktumok](cycle-artifacts.md)). Gyakorló telepítésben nincs visszaküldés: a fázis maga dönt, és a döntés lezárt kérdés a saját `*-questions.md`-jében.

## Példa prompt-folyam (egy ciklus végigvezetése)

Ez a részletes változat, minden fázis interakciójával; egy rövidebb, valódi futásból vett végigvitel (a parancs, a keletkező fájl és a záró üzenet lépésenként): [Quick start](quick-start.md).

Egy konkrét ciklus, `cycle-02-oidc-login` végigvitele a promptok sorrendjében. A `00`/`01` **egyszeri** setup, a `02`–`09` **ciklusonként** ismétlődik. Minden fázist a saját indító promptjával, **új chat sessionban** indíts; a `<cycle-name>` és egyéb helyőrzőket cseréld ki. Az alábbi blokkban a `→` sorok a fázisban zajló interakciót (interjú, jóváhagyás, hurok) jelölik.

```
# ①  00 — Projekt-beállítás  (először üres projektnél; bármikor újrafuttatható)
Futtasd a parancsot: `/as-project-setup`  (argumentum nélkül — a projekt-beállítás csak konvenciót rögzít; a funkció leírása az `01`-be való)
   → javaslatok a repóból → 5 mag-kérdés ajánlással (git, tech stack, teszt-stack, teszt-futtatás, statikus és biztonsági ellenőrzések) → a 01-sonar-local plugin-példány, kérdés nélkül
   → a többi mező egy javasolt értékes táblában (T01–T13), egy jóváhagyással (`mind ok`, vagy soronként; bármelyik sor lehet `undecided`)
   → próbák a kitöltött sorokra → conventions.md; a záró üzenet felsorolja az `undecided` sorokat a pótló paranccsal (`/as-project-setup <szakasz>`)

# ②  01 — Ciklusok kezelése
Futtasd a parancsot: `/as-add-cycles input: Új ciklus — OIDC login a mobil-bank frontendhez`
   → névjavaslat: cycle-02-oidc-login (a számot a cycle-open.py --next adja) → "ok" → specs/roadmap.md (Kész) + ciklusmappa + a ciklus ága (cycle-open.py --create)
   → ha a roadmapban tervezett, még el nem kezdett tétel áll: egy kérdés — új ciklus (a tervezettek mögé tolódnak), vagy egy tervezett tétel indítása (cycle-open.py --create <név> --planned NN)
   → ha a cycle_open_sources pontra példány van kötve: a Jira-bemenet (kulcs, kulcslista vagy `nincs`) és a megadott oldalak → cycle-sources.md → a pont riportjai a ciklus-blokk forrásai

# ③  02 — Spec írás
Futtasd a parancsot: `/as-write-spec input: @specs/roadmap.md`
   → legfeljebb öt kérdés javaslattal + a feltevések egy tételes jóváhagyásban (`mind ok`) → válaszok → "a spec kész, mehet" → spec.md (Tervezésre kész)
   → a fázis saját mondata a spec.md linkjével, utána a záró üzenet (a phase-close.py kimenete, ez a válasz vége): a commit sora → a következő lépés leírása:
     A(z) `/as-write-code-plan` leírása: https://github.com/alerant/ale-spec/blob/<címke>/docs/hu/skills-and-agents.md#as-write-code-plan
     → /clear, majd /as-write-code-plan …

#     (opcionális) külső review a spec-re, a megerősítés helyett:
#     /as-external-review-create → a spec le a ciklus ágáról, PR a ciklus ágára (a teljes spec), a ciklus zárva; megjegyzések után /as-external-review-process pr: <N> (interjú)
#     → /as-write-spec (a tételek a review-ágon, push ugyanarra a PR-re) → jóváhagyás után /as-external-review-process pr: <N>: beolvasztás, a spec zár a ciklus ágán

# ④  03a — Kód-terv írás
Futtasd a parancsot: `/as-write-code-plan input: @specs/cycle-02-oidc-login/spec.md`
   → kérdések a kódról, javaslattal, egy körben (teszt ügyben nem kérdez); az apró technikai alapértékek egy jóváhagyó kérdésben → válaszok → "jóváhagyom" → plan.md (Teszt-tervezésre kész)

# ⑤  /clear, majd 03b — Teszt-terv írás (ugyanabba a plan.md-be)
Futtasd a parancsot: `/as-write-test-plan input: @specs/cycle-02-oidc-login/plan.md`
   → a fázis MAGA futtatja a kód-terv kapuját → egy kérdezési kör javaslatokkal, az első kérdés kötelezően az E2E teszt-stratégia → TS-NN forgatókönyvek (kis rés a kód-félben vagy a spec-ben: mostani → új, egy jóváhagyással helyben javítva) → "jóváhagyom" → plan.md (Task írásra kész)

# ⑥  04 — Tasks írás
Futtasd a parancsot: `/as-write-tasks input: @specs/cycle-02-oidc-login/plan.md`
   → "mehet" → tasks.md (Implementálásra kész)
   → (gyakorló telepítésben a 02–04 nem kérdez: a modell dönt; a 02, 03a, 03b a kapu után egyetlen kérdéssel zár — megerősítés, a 02-nél és a 03b-nél külső review is —, a 04 megerősítés nélkül; a záró üzenet a döntések táblájával)

# ⑦  05 — Analyze
Futtasd a parancsot: `/as-analyze input: @specs/cycle-02-oidc-login`
   → kereszt-fázisos ellenőrzés; ha csak `Must fix` van, a javítás azonnal indul; a `Suggested` / `Nice to have` tételekből TE választod ki, mit javítson → önjavító hurok → analyze-report.md (PASS)
   → (gyakorló telepítésben: két elemzés, egyetlen kör, javítás nélkül; maradt Must fix → PASS (gyakorló elfogadás), a nyitott tételek a 06-nak: implement-input-from-prev.md)

# ⑧  06 — Implementálás
Futtasd a parancsot: `/as-implement input: @specs/cycle-02-oidc-login/tasks.md`
   → kód + tasks.md haladás → a fázis tesztjei + implement_check pont (gyors ellenőrzések, plugin-példányok) → tasks.md (Validálásra kész)

# (bármikor az 05 után, nem számozott lépés) — kézi tesztterv
# Futtasd a parancsot: `/as-manual-test-plan input: @specs/cycle-02-oidc-login`
#    → manual-test-plan.md (Tervezett vagy As-built módban) — nem fázis, nem változtat státuszt

# ⑨  07 — Validálás
Futtasd a parancsot: `/as-validate input: @specs/cycle-02-oidc-login`
   → belépő lint (`ready` deploy mellett package-smoke sor vagy kivétel) → before_validate → gyors tesztek → validate_scan pont (plugin-példányok, plugin-run.py) + kódreview (as-reviewer subagent) → nehéz tesztek + DoD → a tesztek átnézése (as-test-reviewer);
     FAIL esetén önjavító hurok → PASS → spec/plan/tasks státusz: Kész
   → (gyakorló telepítésben: legfeljebb két kör egy javítással, tesztátnézés, próba-telepítés és dev deploy nélkül; utána gyakorló elfogadás — nem javítható megállásnál egy kérdés: lezárás gyakorló elfogadással)

# ⑩  08 — Doc-sync
Futtasd a parancsot: `/as-doc-sync input: @specs/cycle-02-oidc-login`
   → docs-generated/ frissítése + objektív kapu → konzisztens dokumentáció

# ⑪  09 — Merge and deploy test  (PR nélküli út; PR esetén izolált úton: /as-create-pr → /as-merge, központosított úton: /as-create-pr → a CI)
#     (a PR-es lezárás izolált módban, a projekt saját CI-ával: lásd a gyors kezdés „Telepítés” példáját — gyakorló módban is így)
Futtasd a parancsot: `/as-merge-deploy-test input: @specs/cycle-02-oidc-login`
   → kapuk (státusz + tiszta review + doc-sync) → a fő ág ellenőrzése (mozdult: megállás a szinkron és a validálás parancsával) + verzió-léptetés
   → before_deploy pont → deploy a teszt-környezetre (ha a `Deploy állapota` `ready` és a `Ciklusvégi dev-teszt` `igen`; a lánc első futását külön jelzi) → health-check → after_deploy pont → dev-teszt
     a megerősítés három választása: telepítés · nem · a deploy kimarad, a dev-teszt a futó példányon fut
       (a futó verzió kiírva; ha a terv „A ciklus maga telepít: igen”, a kihagyás az ajánlott —
        a nyom a dev-test-report.md-ben, a DEPLOY_LAST_SUCCESS nem íródik)
     + csak környezeti hiba után (failed-validation.py env-open): a dev-teszt kimarad, okkal —
       a riportban gépi sor, a hibaleírás lezárul, a merge-megerősítés „dev-teszt nélkül”
     bukáskor: Hiba-diagnosztika → dev-test/diagnostics.log (visszaállítás nélkül) → JAVÍTÓ HUROK, beavatkozás nélkül
       (/as-validate kör-mappa: dev-test: javítás → tesztek → validate_scan + kódreview → próba-telepítés →
        dev deploy a léptetett verzióval + health-check + dev-teszt, kérdés nélkül) → zölden: riport-kapu + DEPLOY_LAST_SUCCESS;
       kimerülésnél / környezeti hibánál: visszaállítás + léptetés vissza + failed-validation-NN.md
   → merge (kézi megerősítéssel) → roadmap-lezárás + cycle-status.md (az „Eredmény” része: mi készült el, mi bizonyítja, hibajegyenként igazolt-e a javítás, mi maradt nyitva, a merge eredménye)
```

A következő ciklus (`cycle-03-...`) ismét a `02`-vel indul — a `00`/`01` nem ismétlődik.
