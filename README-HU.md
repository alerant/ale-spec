```text
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║    █████╗ ██╗     ███████╗███████╗██████╗ ███████╗ ██████╗   ║
    ║   ██╔══██╗██║     ██╔════╝██╔════╝██╔══██╗██╔════╝██╔════╝   ║
    ║   ███████║██║     █████╗  ███████╗██████╔╝█████╗  ██║        ║
    ║   ██╔══██║██║     ██╔══╝  ╚════██║██╔═══╝ ██╔══╝  ██║        ║
    ║   ██║  ██║███████╗███████╗███████║██║     ███████╗╚██████╗   ║
    ║   ╚═╝  ╚═╝╚══════╝╚══════╝╚══════╝╚═╝     ╚══════╝ ╚═════╝   ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
```

**ENG version → [README.md](README.md)**

# Ale-spec

**Ale-spec** egy **spec-driven development (SDD)** keretrendszer AI-ágensekkel való szoftverfejlesztéshez. A munkát önállóan tesztelhető **ciklusokra** bontja, és minden ciklust ugyanazon a fegyelmezett úton vezet végig — a követelmény rögzítésétől (`spec`) a technikai terven (`plan`) és a feladatlistán (`tasks`) át az implementációig, a validálásig és a merge-ig.

**A specifikáció a forrás, nem a melléktermék.** Nem a kód mellé íródik utólag egy dokumentum, hanem fordítva: az üzleti viselkedés leírása az, amiből a terv, a feladatlista, a teszt és végül a kód levezetődik — és amihez minden lépés visszamérhető. A folyamat két építőelemből áll: **skillek** (fázis-receptek, amelyeket a fő ágens futtat) és **ágensek** (dedikált, `Task tool` subagentként hívott specialisták).

**Egy ciklus a végén production-ready egységet hagy maga után** — nem prototípust. Megírt és lefuttatott teszteket, statikus elemzést, kódreview-t, naprakész rendszerdokumentációt és a fő ágba visszaintegrált kódot, mindezt commitolt bizonyítékkal. A folyamat nem attól ér véget, hogy az ágens késznek mondja magát, hanem attól, hogy a **determinisztikus kapuk** zöldek.

> **Státusz: stabil, `v1.0.0` óta; címkézett kiadásról telepíts.**

## Mit akarsz csinálni?

| Ha ezt akarod… | Ezzel indulj | Leírás |
|---|---|---|
| új funkciót, nagyobb fejlesztést, több komponenst | `/as-add-cycles` — teljes ciklus (új projektnél előbb `/as-project-setup`) | [Teljes folyamat](docs/hu/full-flow.md) |
| egy kis, körülhatárolt feladatot (konfiguráció, egyszerű script, kisebb javítás (egy hibánál előbb `/as-report-bug`)) | `/as-quick-flow input: <a feladat egy mondatban>` | [Egyszerűsített flow](docs/hu/lightweight-flow.md) |
| egy nagyon apró, viselkedést nem érintő változást (POC, gyors beavatkozás — éles kódhoz a quick-flow) | `/as-small-change <a változás egy mondatban>` | [Az apró út](docs/hu/routes.md) |
| még nem tudod, mit és hogyan | `/as-brainstorm <a téma>` | [Ötletelés](docs/hu/routes.md) |
| egy hibát bejelenteni | `/as-report-bug <a hiba leírása>` | [A hibajavítás útja](docs/hu/full-flow.md#bugfix-route) |
| egy sürgős feladatot a futó ciklus elé | `/as-add-cycle-before-current <a feladat leírása>` | [Egy ciklus elé szúrása](docs/hu/full-flow.md#priority-cycle) |
| egy meglévő kódbázisba bevezetni a keretet | `/as-project-setup`, majd egy kicsi, határolt első ciklus | [Meglévő kódbázis](docs/hu/existing-project.md) |

## Előfeltételek

- **Python 3.9 vagy újabb** (Windowson a `py -3`, a `python` vagy a `python3` is megfelel — a telepítő lefuttatja őket, és az első megfelelőt választja);
- **git 2.23 vagy újabb** (verziókezelés nélküli projekt is lehet, de akkor nincs ág és commit);
- **bash 3.2+** (Linux, macOS) vagy **PowerShell 5.1+** (Windows) a telepítőhöz;
- a választott platform **hitelesített CLI-je vagy IDE-je**: Claude Code (`claude`), Codex CLI (`codex`), Google Antigravity CLI (`agy`, 1.2.11 vagy újabb), Cursor Agent CLI (`cursor-agent`) vagy GitHub Copilot (`copilot`);
- a git-szolgáltató CLI-je a pull request és a hibajegy lépéseihez: `gh` (GitHub) vagy `glab` (GitLab);
- **podman** vagy **docker** a konténeres pluginokhoz (pl. a helyi Sonar);
- csak a PDF-exporthoz (`/as-export-doc`): `pandoc`, `xelatex` és `mermaid-filter`.

A telepítő ellenőrzi őket: Python 3.9 nélkül megáll; a többi közül a hiányzó vagy túl régi eszköz figyelmeztetés (a talált verzióval, a minimummal, hogy mire kell, és hogyan telepíthető), a telepítés folytatódik.

## Telepítés

```bash
git clone <a-alespec-repó-url-je>
cd alespec
./install.sh          # Windowson: .\install.ps1
```

A telepítő interaktívan bekéri a célprojekt mappáját (ha a gépen már volt telepítés, előbb megkérdezi: új projekt, a meglévők tömeges frissítése vagy egy projekt új beállításokkal), a platformot és a **két nyelvet** (prompt-nyelv és projekt-nyelv), majd a választott platform konfigurációs mappájába linkeli a skilleket és az ágenseket. Flagekkel automatizálható is: `./install.sh --platform claude --prompt-lang en --project-lang hu --path ~/projekt`. Oktatáshoz, gyakorláshoz a `--training-mode` kapcsoló a tervezés, az elemzés és a validálás percek alatt lefutó, rövid változatát telepíti, amelyben a modell kérdezés helyett dönt (éles projektre nem való): [Gyakorló mód](docs/hu/installation.md#gyakorló-mód---training-mode).

**Támogatott platformok:** Google Antigravity CLI · Claude Code · Cursor (Agent CLI) · GitHub Copilot (CLI & IDE) · Codex CLI.

**A két nyelvi tengely** — egymástól függetlenül állítható, és nem kell egyezniük:

| Beállítás | Mit határoz meg | Alapértelmezés |
|---|---|---|
| **Prompt nyelve** | Milyen nyelven vannak az instrukciók, amiket az **ágens olvas**. A te dokumentumaidat nem érinti. | **English** |
| **Projekt nyelve** | Milyen nyelven **ír az ágens**: `spec.md`, `plan.md`, riportok, `docs-generated/` — és amit neked válaszol. | **Magyar** |

> A teljes telepítési leírás — a lépések, az öt platform mappaszerkezete, a nem interaktív mód flag-táblája, a nyelvi átszivárgás elleni védelem: **[Installáció](docs/hu/installation.md)**; a frissítés, az eltávolítás és a hibaelhárítás: **[Frissítés](docs/hu/upgrade.md)**. Egy végigvitt példa: **[Gyorsindítás](docs/hu/quick-start.md)**.

## A hét leggyakoribb parancs

A telepítés után a platform chat felületén a `/` karakter leütésével érheted el a skilleket.

| parancs | mit csinál |
|---|---|
| `/as-project-setup` | Projekt-beállítás, egyszer az elején (bármikor újrafuttatható): rövid interjú, ajánlásokkal → `conventions.md`. |
| `/as-add-cycles` | Új fejlesztési ciklus felvétele az ütemtervbe (`roadmap.md`) — a teljes ciklus belépője; egy tervezett tétel indítása, és egy el nem készült ciklus elvetése is (`elvetés: NN`). |
| `/as-write-spec` | A ciklus specifikációja (`spec.md`); utána a záró üzenetek vezetnek fázisról fázisra. |
| `/as-quick-flow` | Az egyszerűsített flow kis feladatokhoz (spec-terv → feladatlista → implementáció → validálás). |
| `/as-small-change` | Az apró út: nagyon apró, viselkedést nem érintő változás, cikluson kívül, egy jóváhagyással. |
| `/as-report-bug` | Egy soron kívül érkező hiba rögzítése, ítélete és irányítása. |
| `/as-add-cycle-before-current` | Egy sürgős, nem hiba jellegű ciklus a futó elé — a futó és a mögötte állók eggyel hátrébb tolódnak. |
| `/as-cycle-status` | Hol tartanak a ciklusok. |

Kérdésed van a keret működéséről? `/as-help <kérdés>` — a projektbe telepített dokumentációból válaszol (`.alespec-docs/`, az induló fájl a `00-KEZDD-ITT.md`), a pontos következő paranccsal.

A teljes parancslista — minden skill a bemenetével és a kimenetével: **[Skillek és ágensek](docs/hu/skills-and-agents.md)**.

## Amiben más

A legtöbb SDD sablon egyetlen, merev „spec → terv → kód" fonalat ad. Az Ale-spec nyolc ponton megy tovább — és a különbség nem a fázisokban van, hanem abban, **mi történik, amikor a valóság eltér a tervtől**.

### Multi-ágens architektúra — aki diagnosztizál, az nem javít

Nem egyetlen ágens dolgozik, hanem egy **specializált csapat**: *diagnoszták* (csak olvasnak — kódreview, konzisztencia-elemzés, kódbázis-feltárás, doksi-tervezés), *végrehajtók* (tesztek és statikus elemzés futtatása, tényszerű összegzéssel) és *javítók* (a **konkrét, listázott** hibák célzott javítása, nem szabad felfedezés).

A lényeg a szereposztásban van: **aki diagnosztizál, az nem javít, és aki javít, az nem dönti el, hogy kész van-e.** A PASS/FAIL verdikt determinisztikus scriptektől jön, nem a modelltől. Így az „ez szerintem jó lesz" nem tud átcsúszni a fázishatáron.

### Kétnyelvű — két független tengely

A *prompt nyelve* (milyen nyelven kapja az utasítást az ágens) és a *projekt nyelve* (milyen nyelven készülnek a leadandó dokumentumok) **szabadon kombinálható**, mind a négy párosítás érvényes. Magyar csapatnál a leggyakoribb az **angol prompt + magyar dokumentáció**: az angol prompt tokenben olcsóbb, és a gyengébb modellek pontosabban követik, a leadandó anyag viszont magyar marad.

Mindkét beállítás telepítéskor dől el, és **bedrótozódik** a telepített promptokba — a projektbe semmilyen nyelvi mező nem kerül. Részletek: [Installáció](docs/hu/installation.md).

### Olcsó, gyengébb modellekre optimalizálva

Feladatarányos modellválasztás **két tengelyen**: melyik modell, és mennyi gondolkodási erőforrás (effort). A legdrágább szintet **egyetlen** pont kapja — a konzisztencia-elemzés diagnózisa —, a pontos hibalistát javító fixerek és a mechanikus futtatók alacsony efforton dolgoznak, mert nekik nem kell felfedezniük a problémát.

A gyenge modelleket determinisztikus védőhálók tartják a sínen: szűkített belépők, kötelező ellenőrzőlisták, „egyszerre egy kérdés". A kontextus-takarékosság ugyanennek a másik fele: a feltárást és a teszt-futtatást olcsó, párhuzamos segéd-ágensek végzik, és csak összegzést adnak vissza — a nyers teszt-log és a `git diff` nem kerül a modell kontextusába; a ritkán kellő szabályok (javító mód, drift, a lezárás előtti ellenőrzés) csak akkor töltődnek be, amikor kellenek. **Ami gépiesen eldönthető, azt script dönti el.** A teljes leosztás: [Modell- és effort-választás](docs/hu/model-selection.md).

### Teljes SDLC — két üzemmód, egyetlen határvonallal

*Izolált SDD*: minden a fejlesztő gépén fut, a review-t és a visszaintegrálást is beleértve. *Központosított SDD*: a PR feladása indítja a CI/CD-t, és a **validálás (önjavító hurokkal) távoli gépen, gépi futtatásban zajlik, a zöld pipáig — a PR beolvasztása az emberé**. A határvonal **egyetlen ponton** van: a PR feladásánál — előtte minden lépés azonos.

```mermaid
flowchart LR
    classDef loc fill:#e0f2fe,stroke:#16a34a,stroke-width:2px,color:#1e293b;
    classDef ci fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef ext fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12;
    classDef out fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b,stroke-dasharray: 5 3;

    subgraph CICD["⚙️ CI/CD — ember nélkül"]
        direction TB
        C1["<b>9b</b> Validálás<br/>(önjavító hurokkal,<br/>próba-telepítéssel)"]:::ci
        C2["<b>9b</b> Merge"]:::ci
        SONC["Kódelemzés egy szerveren<br/>(sonar-remote plugin)"]:::ext
        C1 --> C2
        C2 -.-> SONC
    end

    DEV["<b>Dev deploy + dev-teszt a merge után</b><br/><i>projekt CI/CD — a kereten kívül</i>"]:::out
    TMS["Teszt-menedzsment<br/>rendszer"]:::out
    DEV -.-> TMS

    subgraph LOCAL["💻 A fejlesztő gépén"]
        direction TB
        L2["<b>2–5</b> Specifikáció → terv → feladatok<br/>→ konzisztencia-elemzés"]:::loc
        L3["<b>6–7</b> Implementáció · tesztek · kódreview<br/>· próba-telepítés"]:::loc
        L4["<b>8</b> Dokumentáció-szinkron"]:::loc
        L5["<b>9a</b> PR nyitás"]:::loc
        SONL["Helyi kódelemzés<br/>(sonar-local plugin)"]:::ext
        L2 --> L3 --> L4 --> L5
        L3 -.-> SONL
    end

    NOTIF["Slack / Teams értesítés<br/>(webhook plugin)"]:::ext

    LOCAL == "PR" ==> CICD
    CICD == "a merge után" ==> DEV
    CICD -. "hiba → javító kör" .-> LOCAL
    CICD -. "after_merge pont" .-> NOTIF
```

> **A CI-ág ágensei:** a központosított út CI-ágán mind az öt ág futtatható — `claude-code`, `cursor`, `copilot`, `antigravity` (az `agy` CLI, szabálylistás engedélyekkel) és a szabad `command`. A verdikt mindegyiknél a determinisztikus kapuké, nem az ágens kilépő kódjáé. Részletek: [CICD](docs/hu/centralized-ci.md) · [Ágens-specifikus integráció](docs/hu/platform-integration.md).

### Test-first — a tesztterv a kód előtt

A tervezési fázis két lépésre bomlik: előbb a kód-terv, **majd ugyanannak a tervnek a teszt-fele** — konkrét elvárt eredménnyel és gépi futtatási táblával, **még az implementáció előtt**.

Három következménye van. Az elfogadási kritérium és a teszt **összekötve él**, gépi kapuval, mindkét irányban. **A kód a szerződéshez igazodik, nem fordítva**: a javító hurok nem lazíthatja meg a tesztet, hogy zöld legyen — ezt determinisztikus ellenőrzés védi, és ha valami csak a szerződés módosításával lenne megoldható, a folyamat **felfelé eszkalál**, ember elé. És a **látszat-zöld ki van zárva**: a „nulla lefutott teszt" FAIL, a *skipped* nem bizonyíték, az üres teszt-törzset külön ellenőrzés keresi.

### Folyamatos dokumentáció- és teszt-karbantartás

Nem záró feladat, hanem **külön fázis minden ciklusban**: élő, „as-built" rendszerdokumentáció objektív konzisztencia-kapuval, élő teszt-regiszter (hogyan indul a stack, milyen hívás, milyen teszt-felhasználó) és teljes teszt-leltár, amit gépi kapu vet össze a repóban ténylegesen meglévő tesztfájlokkal.

A dokumentáció külön nyilvántartja a megvalósult rendszer **eltéréseit a tervezési szándéktól** (design-drift), tehát nem avul el csendben. **Egy év múlva is meg lehet mondani, mit csinál a rendszer, és mi bizonyítja, hogy működik.** Részletek: [docs-generated/ — élő dokumentáció](docs/hu/living-docs.md).

### Determinisztikus gépezet — a verdikt scriptektől jön

A keret a promptok mellé **scripteket** telepít, és a fázishatárokon ezek mondják ki a PASS/FAIL-t: minőségi kapuk (kereszt-fázisos konzisztencia, elfogadási kritérium ↔ bizonyíték, riport-artefaktumok, doksi-konzisztencia, teszt-leltár), futtatás és kiértékelés (tesztek a terv gépi táblájából, a `validate_scan` pont pluginjainak ítélete (alapból a `sonar-local`), kör-napló és bukás-számlálók), védelmek (a tesztelt szerződés módosításának kiszűrése, tartalom nélküli tesztek) és segédeszközök (ciklus-státusz, cikluson kívüli futtatás, PDF-export, worktree).

A célprojektbe **62 Python-fájl települ** (45 önálló script — köztük a fázist egy hívásban lezáró `phase-commit.py`, a záró üzenet farkát író `phase-close.py`, a spec / terv külső review-ját mérő `external-review-check.py` és egy pont plugin-példányait futtató `plugin-run.py` —, 16 közös modul, köztük a pluginokat betöltő `plugin_loader`, az `alespec_plugin`, az egyetlen modul, amelyet egy plugin importálhat, és az `alespec_cli` a parancs-moduljaival — a projekt parancssora, a `./alespec` (`help`, `plugin`, `setup-engine`, `doctor`, `secrets`, `test`, `agent`), amelyet a projekt gyökerébe írt `alespec` / `alespec.ps1` burok indít —, valamint a `sonar-local` plugin `run.py`-ja), mellettük két telepítéskor generált adatfájl (`lang-keys.json`, `phase-close-links.json`), a plugin-szerződés két sémája és az alapból telepített pluginok kódja (`plugins/`: `sonar-local`, `mcp`, `agent`); a tizennégy gyári plugin többi tagja (köztük a `jira`, a `confluence-docbridge` és a `knowledge-base`) az `install-plugin`-nel települ, és a projekt a `./alespec plugin setup <kód>` paranccsal beállított példányokon át használja őket ([Pluginok](docs/hu/plugins.md)); a repó további scriptjei karbantartó eszközök, amelyek nem kerülnek ki. Ezek együtt adják azt, hogy a folyamat nem a modell önértékelésén áll.

### Illeszkedés a csapat eszközeihez

Interaktív telepítő **öt platformra**, projekt-szintű testreszabással: a keret a projekt konvencióihoz igazodik, nem fordítva. A záró fázisok CI/CD-be illeszthetők egységes, platformfüggetlen belépőn, **a verdiktet a determinisztikus kapuktól** véve.

Értesítés **Slacken, Teamsen, Jirában vagy saját parancson** — plugin-példányokként a záró fázisok `after` pontjain (`webhook`, `jira`, `command`), ha a projekt beállítja őket; a titok környezeti változóban vagy a `.alespec-secrets/`-ben, soha nem commitolt fájlban vagy parancssori paraméterként. Az **Atlassian-bekötéssel** a keret a céges tudásbázist és a projekt dokumentumait Confluence-ből olvassa, a ciklus bemenete egy Jira-jegy vagy epic lehet, amelynek jegyeit a ciklus pontjain lépteti, a generált dokumentumokat pedig Confluence-be teszi közzé ([Recept: Atlassian-bekötés](docs/hu/plugins.md#atlassian-setup)). A **teszt-menedzsment rendszer** (pl. TestDino) nem része a keretnek: a projekt CI-jében, a cikluson kívül fut, mert a külső szolgáltatás soha nem válhat a ciklus futásának előfeltételévé — a hivatalos bizonyíték továbbra is a verziókezelőbe commitolt riport.

## A folyamat

```mermaid
flowchart TD
    classDef setup fill:#e0f2fe,stroke:#2563eb,stroke-width:2px,color:#1e293b;
    classDef design fill:#e0f2fe,stroke:#0d9488,stroke-width:2px,color:#1e293b;
    classDef dev fill:#e0f2fe,stroke:#16a34a,stroke-width:2px,color:#1e293b;
    classDef review fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef doc fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef start fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b;
    classDef out fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b,stroke-dasharray: 5 3;

    Start(["Projekt indítása / új ciklus"]):::start
    P0["<b>0. Projekt setup</b><br/>konvenciók, tech stack, minőségi kapuk"]:::setup
    P1["<b>1. Ciklusok</b><br/>roadmap, ciklusvágás, függőségek"]:::setup
    P2["<b>2. Specifikáció</b><br/>üzleti viselkedés, elfogadási kritériumok"]:::design
    P3["<b>3. Terv — két lépés</b><br/>3a kód-terv &nbsp;+&nbsp; 3b teszt-terv"]:::design
    P4["<b>4. Feladatlista</b><br/>mérhető, lebontott taskok"]:::design
    P5["<b>5. Konzisztencia-elemzés</b><br/>spec ↔ terv ↔ feladatok"]:::design
    P6["<b>6. Implementáció</b><br/>kód + haladás vezetése"]:::dev
    P7["<b>7. Validálás és kódreview</b><br/>tesztek · statikus elemzés · review<br/>· próba-telepítés"]:::dev
    P8["<b>8. Dokumentáció-szinkron</b><br/>as-built rendszerleírás, changelog"]:::doc

    P9["<b>9. Merge, deploy, dev-teszt</b><br/><i>izolált SDD</i> — a fejlesztő gépén,<br/>a dev-teszt bukásánál önjavító hurokkal"]:::review
    P9a["<b>9a. PR nyitás</b><br/><i>központosított SDD</i>"]:::review
    P9b["<b>9b. Merge — a PR köre</b><br/>validálás önjavító hurokkal, gépi futtatás a CI/CD-n"]:::review
    End(["Ciklus lezárva"]):::start
    DEV["<b>Dev deploy + dev-teszt</b><br/><i>a PR-es ágon a merge után:<br/>projekt CI/CD — a kereten kívül</i>"]:::out

    Start --> P0 --> P1 --> P2 --> P3 --> P4 --> P5
    P5 -. "eltérés → önjavító hurok" .-> P2
    P5 --> P6 --> P7
    P7 -. "hiba vagy review-finding → önjavító hurok" .-> P6
    P7 --> P8
    P8 -- "izolált SDD (nincs PR)" --> P9
    P8 -- "központosított SDD (PR kötelező)" --> P9a
    P9 --> End
    P9a --> P9b --> End
    End -. "a merge után (PR-es ág)" .-> DEV

    P9  -. "a hurok megáll → hibaleírás → javító kör" .-> P6
    P9b -. "a hurok megáll → hibaleírás → javító kör" .-> P6
```

| fázis | mi történik | mi marad utána |
|---|---|---|
| **0. Projekt setup** *(egyszer fut)* | A fejlesztővel közösen rögzítjük a projekt konvencióit: tech stack, tesztstruktúra, riport-elvárások, git- és merge-stratégia, minőségi küszöbök. | `conventions.md` |
| **1. Ciklusok** | A követelményt önállóan leszállítható ciklusokra bontjuk, függőségekkel és elfogadási kritériumokkal. | `roadmap.md` |
| **2. Specifikáció** | **Csak az üzleti viselkedés** — mit csináljon a rendszer, és mikor mondjuk késznek. Implementációt nem tervez. | `spec.md` |
| **3a. Kód-terv** | A technikai megvalósítás terve: érintett komponensek, tervezett módosítások, konfiguráció, adatséma. | `plan.md` kód-fele |
| **3b. Teszt-terv** | Ugyanannak a tervnek a teszt-fele: tesztforgatókönyvek, gépi futtatási tábla, környezet-felkészítés, specifikáció-lefedettség. | `plan.md` teszt-fele |
| **4. Feladatlista** | A terv lebontása mérhető feladatokra. Újat nem tesz hozzá. | `tasks.md` |
| **5. Konzisztencia-elemzés** | Kereszt-ellenőrzés: a specifikáció, a terv és a feladatok **ugyanarról szólnak-e**. Eltérésnél önjavító hurok indul. | elemzési riport + javítási lista |
| **6. Implementáció** | A kód megírása a terv és a feladatlista alapján, a haladás vezetésével. | kód + kipipált feladatlista |
| **7. Validálás és kódreview** | Gyors tesztek → statikus elemzés (a `validate_scan` pont pluginjai — alapból a Sonar helyi konténerben, `sonar-local` — + AI kódreview) → nehéz tesztek és regresszió (telepíthető projektnél a `package-smoke` is: elindul-e a megépített csomag a telepítési konfigurációval) → ha a ciklus a telepítést érinti, és a terv így dönt, próba-telepítés (a projekt hookja egy próba-célba telepít, smoke-tesztel és lebont), és ha a projekt kéri, dev deploy és dev-teszt a közös dev-környezeten → elfogadási kritériumok ellenőrzése. Hibánál önjavító hurok, rögzített leállási korlátokkal. A jóváhagyott spec vagy terv hibája nem visz vissza tervezési fázisba: a mechanikus hibát a validálás helyben javítja, a tartalmi hiányból jóváhagyott drift lesz. | validációs riport + kódreview |
| **8. Dokumentáció-szinkron** | Az élő rendszerdokumentáció naprakészen tartása a ténylegesen megvalósult kódhoz: működésleírás, architektúra, changelog, komponens-leírások. | `docs-generated/` |
| **9. Merge** | A visszaintegrálás. Izolált módban a fejlesztő gépén, egy lépésben (verzió-léptetés → deploy és dev-teszt, ha a deploy `ready` és a `Ciklusvégi dev-teszt` `igen` — alapból `nem`, ilyenkor ezek a cikluson kívül futnak —, bukásnál beavatkozás nélküli önjavító hurokkal, a kódelemzővel és kódreview-val → merge); központosított módban PR-nyitás (9a) → a PR köre (9b: validálás önjavító hurokkal → zöld pipa), a CI/CD-ben; a PR-t az ember olvasztja be. | beolvasztott ág / PR + lezárt roadmap |
| *A merge után — a kereten kívül* | A PR-es ágon a valódi dev deploy és a dev-teszt integrált környezetben (PR nélkül ez a 9. lépés része, ha a projekt kéri), teszt-menedzsment, tagelés és kiadás: ezeket a **projekt CI/CD-je** végzi, az alespec nem ad hozzájuk skillt vagy scriptet ([Az Ale-spec SDLC](docs/hu/alespec-sdlc.md)). | — |

A fázisok részletes leírása: [Teljes alespec flow](docs/hu/full-flow.md) · [Az önjavító hurkok](docs/hu/self-healing-loops.md) · [A részletes folyamatábra](docs/hu/process-diagram.md).

## Hol tesztelünk

A folyamat **két ponton** ellenőriz, és a kettő **mást bizonyít** — ezért nem helyettesíti egyik a másikat. Egy harmadik ellenőrzés, a dev-teszt, PR nélkül a ciklusvég része (ha a projekt `Ciklusvégi dev-teszt: igen`), egyébként és a PR-es ágon **a kereten kívül**, a projekt CI/CD-jében él.

```mermaid
flowchart LR
    classDef dev fill:#e0f2fe,stroke:#16a34a,stroke-width:2px,color:#1e293b;
    classDef review fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef fb fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12;
    classDef out fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b,stroke-dasharray: 5 3;

    V1["<b>1. Validálás</b><br/>a fejlesztő gépén<br/>unit + lokális komponens tesztek<br/><i>bizonyítja: az készült el,<br/>ami a specifikációban volt</i>"]:::dev
    V2["<b>2. Merge utáni teszt</b><br/>lokálisan VAGY a CI/CD-ben<br/>unit + statikus elemzés +<br/>konténerizált komponens tesztek<br/><i>bizonyítja: a master ággal<br/>egyesítve is helyes</i>"]:::dev
    V3["<b>Dev-teszt</b> — PR nélkül a merge előtt (9),<br/>PR-rel a merge után, a projekt CI/CD-jében<br/><i>bizonyítja: integrált környezetben<br/>is működik</i>"]:::out
    FB(["<b>Visszacsatornázás</b><br/>riport a ciklus mappájába és ágába ·<br/>értesítés (webhook plugin) ·<br/>opcionálisan automatikus javító kör"]):::fb

    IMP["<b>Implementáció + validálás</b><br/>javító kör"]:::dev

    V1 --> V2 -. "merge" .-> V3
    V1 -. "hiba" .-> FB
    V2 -. "hiba" .-> FB
    FB -. "vissza a javításra" .-> IMP
    IMP -. "újra" .-> V1
```

**A validálás** a fejlesztő gépén fut, a saját ágon: unit és lokális komponens tesztek, statikus elemzés és kódreview; ha a ciklus a telepítést érinti, és a terve a kipróbálásról `igen`-nel dönt (a tervíráskor a Felhasználó dönti el), a teljes kör próba-telepítéssel zárul — a projekt hookja (`.alespec-hooks/sandbox.sh`) egy próba-célba (homokozóba vagy helyi klaszterbe) telepíti a ciklus példányát, smoke-teszteli és lebontja, a közös dev-környezethez nem nyúl; ha a projekt kéri, utána a közös dev-környezetre is telepít, és ott dev-tesztet futtat (a fejlesztő gépéről, a PR-es úton is). Azt bizonyítja, hogy **az készült el, ami a specifikációban volt** — az elfogadási kritériumokhoz mérve, nem általánosságban.

**A PR köre** a fő ágra juttatás **előtti** kapu a PR-es úton: behozzuk a fő ágat a ciklus ágába, és ugyanazt a validálást futtatjuk a *közös* állapoton, a próba-telepítést ugyanazzal a hookkal, a terv döntésétől függetlenül (kihagyható, ha a helyi zöld kör ugyanerre a kódra szól — telepítést érintő ciklusnál csak, ha a helyi próba-telepítés lefutott). Azt bizonyítja, hogy a munka **a fő ággal egyesítve is helyes** — ez az a hibaosztály, amit az izolált ágon futó zöld teszt sosem lát. A PR nélküli úton a helyi validálás a minőségi kapu, ezért merge előtti tesztkör nincs.

Mindkét kör eredménye riportként a ciklus mappájába kerül, és bukásnál hibaleírás készül — értesítés is, ha a projekt az `after` pontokra `webhook` vagy `command` példányt állított be. **A dev-teszt** — valódi, végponttól végpontig futó tesztek egy integrált környezetben, telepítés után, csak a telepített példány ellen (lokális teszt nem futhat benne) — azt bizonyítja, hogy a rendszer **a valódi függőségeivel együtt is működik**; PR nélkül, `Ciklusvégi dev-teszt: igen` mellett az `/as-merge-deploy-test` futtatja a merge előtt — előbb ellenőrzi, hogy a validálás a mai fő ágon futott (ha a fő ág mozdult, a szinkronra és az újravalidálásra küld) —, és bukásnál önjáró hurokkal javít, beavatkozás nélkül (a validálás köre újra a kódelemzővel és kódreview-val fut, a léptetett verzióval próba-telepít, a dev-környezetre telepít és dev-tesztel; a zöld hurok után nincs újabb kérdés — [a ciklusvég dev-teszt hurka](docs/hu/self-healing-loops.md#dev-test-loop)); PR-rel (és alapból PR nélkül is) **a cikluson kívül, a projekt CI/CD-jében vagy kézzel** fut ([Az Ale-spec SDLC](docs/hu/alespec-sdlc.md)).

## Teljes ciklus vs. quick flow

A feladat súlya dönti el, melyik út illik hozzá. A **teljes flow** (00–09) a nagyobb, összetettebb fejlesztéseké, külön `spec.md` → `plan.md` → `tasks.md` dokumentumokkal és minőségi kapukkal; az **egyszerűsített flow** a 3-4 lépésben megoldható feladatoké, egyetlen `spec-plan.md` → `tasks.md` → implementáció recepttel.

| Jellemző | Egyszerűsített flow | Teljes alespec flow |
|---|---|---|
| Tipikus feladat | konfiguráció, egyszerű script, kisebb javítás (egy hibánál előbb `/as-report-bug`) | új funkció, több komponens, összetett logika |
| Méret | 3-4 lépésben megoldható | önálló, vertikálisan vágható ciklus(ok) |
| Dokumentumok | `spec-plan.md` + `tasks.md` (mindkettő státusz-mezővel) | `spec.md` + `plan.md` + `tasks.md` |
| Minőségi kapuk | inline + opcionális ágensek | `analyze` / `validate` / `doc-sync` / `review` hurkok |
| Belépő | `/as-quick-flow` | `/as-project-setup` / `/as-add-cycles` |

A két út **menet közben átjárható**: ha az egyszerűsített flow közben kiderül, hogy a feladat túlnő rajta, a skill megállítja a munkát és átirányít a teljes folyamatra — és fordítva is. Mindkettő előtt ott a közös előszoba, a `/as-brainstorm`, amikor még nem a méret a kérdés, hanem az, hogy **mit és hogyan** akarunk egyáltalán.

**Az apró út** (`/as-small-change`) nem harmadik minőségi út, hanem mankó POC-hoz és gyors beavatkozáshoz: tényleg csak nagyon apró, viselkedést nem érintő változásra (pl. egy config map). Cikluson kívül megy — spec, terv és kódreview nélkül, egy bekezdés tervvel, scriptből mért méret-őrrel (alapból 3 fájl / 30 sor, tesztfájl nélkül), a gyors tesztekkel és statikus ellenőrzésekkel, egy jóváhagyással, saját rövid ágon; ami nem apró, azt kódírás előtt elutasítja, és a quick-flow-t vagy a teljes ciklust ajánlja. Éles kódhoz a quick-flow vagy a teljes ciklus való.

Részletek: [Teljes ciklus vs. quick flow](docs/hu/routes.md) · [Egyszerűsített flow](docs/hu/lightweight-flow.md).

## Mit jelent ez a gyakorlatban

- **Kiszámítható minőség.** Minden fázis lezárása gépi kapuhoz kötött; az AI nem tudja magát késznek nyilvánítani.
- **Auditálható nyom.** A követelménytől a tesztbizonyítékig minden lépés commitolt dokumentumban él — utólag megválaszolható, miért született egy döntés, és mi bizonyítja, hogy működik.
- **Megszakítható munka.** Az állapot a lemezen van, nem egy beszélgetés memóriájában: egy `/clear`, egy összeomlás vagy egy napokkal későbbi visszatérés után a folyamat onnan folytatódik, ahol abbamaradt.
- **Kontrollált költség.** A drága modellt csak ott használjuk, ahol tényleg kell — a munka nagyobbik fele olcsó modellen, alacsony efforton fut.
- **Illeszkedik a meglévő folyamatokhoz.** PR-alapú review, védett fő ág, CI/CD, kódelemző (alapból a Sonar — helyben vagy a saját szervereden — vagy egy másik gyári plugin), integrált tesztkörnyezet, Slack/Teams értesítés és Jira (pluginként), teszt-menedzsment — a keret **ezekbe illeszkedik be, nem helyettük jön**.

## Dokumentáció

A részletes leírás témánként egy-egy oldalon él a [`docs/hu/`](docs/hu/README.md) fában (angolul: [`docs/en/`](docs/en/README.md), ugyanazokkal a fájlnevekkel).

| oldal | mire válaszol |
|---|---|
| **Kezdés** | |
| [Quick start](docs/hu/quick-start.md) | Egy teljes ciklus végigvitele egy kis példán: lépésenként a parancs, a keletkező fájl és a záró üzenet — plusz egy apró változás és egy hibabejelentés. |
| [Installáció](docs/hu/installation.md) | A teljes telepítés: a lépések, az öt támogatott platform, a két nyelvi tengely, és hogy mi kerül a projektbe. |
| [Meglévő kódbázis](docs/hu/existing-project.md) | Az ale-spec bevezetése egy működő kódbázisba: a beállítás a kódból, a határolt első ciklus, a dokumentáció első felvétele, és mit ne tegyél elsőre. |
| **Megértés** | |
| [Fogalmak](docs/hu/concepts.md) | Miért spec-vezérelt fejlesztés, a fontos szavak egy táblában, és mit nem állít a keret. |
| [Az Ale-spec SDLC](docs/hu/alespec-sdlc.md) | A fejlesztés teljes menete: ciklus és verzió, roll-forward és in-app verziózás, a hibajavítás útja, és hol ér véget a keret. |
| [Teljes ciklus vs. quick flow](docs/hu/routes.md) | Melyik út illik a feladathoz — a döntési tábla, az apró út, és a `/as-brainstorm` előszoba mindkettő előtt. |
| **A folyamat** | |
| [Teljes alespec flow (00–09)](docs/hu/full-flow.md) | A sokfázisú út: a magas szintű ábra, a tesztelési pontok, és egy példa prompt-folyam egy cikluson át. |
| [Egyszerűsített (lightweight) flow](docs/hu/lightweight-flow.md) | A háromfázisú út: folyamatábra, kör-megszakítók, opcionális ágensek, indító prompt. |
| [Az önjavító hurkok](docs/hu/self-healing-loops.md) | Az `05-analyze` és a `07-validate` hurok részletesen, plusz a közös konvencióik. |
| [Egy ciklus artifact fájljai](docs/hu/cycle-artifacts.md) | Mit hagy maga után egy ciklus, a fázisok közötti átadás, a `plan.md` táblái, a kérdéskezelés és a `Kész` státusz-lifecycle. |
| [Minőségi kapuk, döntési napló és review](docs/hu/quality-gates.md) | A kódelemzés (a `validate_scan` pont pluginjai), a döntési napló, a validációs riport és az as-reviewer ágens. |
| [docs-generated/ — élő dokumentáció](docs/hu/living-docs.md) | Az élő rendszerdokumentáció, a teszt-konvenciók, a PDF-export és a cikluson kívüli teszt-futtatás. |
| **Beállítás és integráció** | |
| [conventions.md — Projekt konvenciók](docs/hu/conventions.md) | A projekt konvenciós fájlja, a branching stratégia, a worktree-k és a fázis-záró commit. |
| [Modellek és effort-szintek automatikus választása](docs/hu/model-selection.md) | Melyik lépés melyik modellen, mekkora efforton fut, és hogy ezt a `models.json` hogyan vezérli. |
| [Pluginok](docs/hu/plugins.md) | Hogyan épül fel egy plugin (a pontok és mind a 39 pont referenciája, a bemenet és a válasz), a kód és a példány, a példányosítás az `/as-project-setup`-pal, az új plugin — és a tizennégy gyári plugin (köztük a Sonar, a `gitleaks`, a `trivy-fs`, a `zap`, a `testmo`, a `confluence-docbridge` és a `knowledge-base`). |
| [CICD](docs/hu/centralized-ci.md) | A PR feladása utáni gépi kör: a lánc, a `.ci/` belépők, a szolgáltatói beállítások, a titkok és a hibakeresés. |
| [Ágens-specifikus integráció](docs/hu/platform-integration.md) | A platform-korlátok: parancs-futtatás a subagentekben, Antigravity CLI, Codex CLI. |
| **Referencia** | |
| [Skillek, agentek és a frontmatter séma](docs/hu/skills-and-agents.md) | A skill-index, az agent-index, és a frontmatter, amit minden prompt-fájl hordoz. |
| [A részletes folyamatábra](docs/hu/process-diagram.md) | A 00–09 fázisok teljes folyamatábrája egy képben. |
| **Üzemeltetés** | |
| [Frissítés, eltávolítás, hibaelhárítás](docs/hu/upgrade.md) | Mit csinál az újratelepítés a módosított és az ütköző fájlokkal, hogyan távolítasz el vagy váltasz platformot, és mi a teendő, ha a telepítő megáll. |
| [Hibaelhárítás](docs/hu/troubleshooting.md) | Ha egy fázis vagy egy script megáll: tünet → ok → teendő, és a script-kimenetekben látott azonosítók szójegyzéke. |
