# Egyszerűsített (lightweight) flow

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

A [teljes flow](full-flow.md) 00–09 ábrái a **teljes alespec flow-t** írják le. Ez az oldal a **másik utat**, az egyszerűsített, háromfázisú flow-t részletezi — kis, jól körülhatárolt feladatokhoz (konfiguráció, egyszerűbb script, kisebb javítás egy hibajegyből vagy egy validálás hibaleírásából — egy új hibánál előbb `/as-report-bug`), amelyek 3-4 lépésben megoldhatók. Kanonikus hívó parancsa a `/as-quick-flow`; a flow-választásról lásd: [Teljes ciklus vs. quick flow](routes.md).

A teljes flow-val szemben itt **nincs** külön `plan.md` (a technikai vázlat a `spec-plan.md`-be kerül), **nincs** `analyze` fázis és teljes `doc-sync`, és a három fázisban **nincs** automatizált önjavító hurok — a minőségi kapuk inline futnak, a kézi dokumentáció (például a `README.md`) frissítése a 3. fázis része, a generált dokumentációé (`docs-generated/`) a validálás PASS-ága utáni **szűk doc-sync** (lásd lent). A három fázis után viszont **kötelező a validálás**: az `/as-validate-quick-flow` önjavító hurokkal ellenőriz (lásd lent: [A kötelező validálás, a bemenetek és az írási határ](#a-kötelező-validálás-a-bemenetek-és-az-írási-határ)). Az út ciklusmappája a nevében hordozza a jelölést — `specs/cycle-NN_quick-flow_<cycle-name>/` —, így ránézésre látszik, mely ciklusok készültek az egyszerűsített úton. A háromfázisú út: `spec-plan.md` → `tasks.md` → implementáció, minden fázis végén **kötelező konzisztencia-ellenőrzéssel** és a **determinisztikus útvonal-kapuval** (`analyze-gate-check.py --paths-only` — ez a flow egyetlen kötelező kapu-scriptje), a fázisváltások előtt pedig **⛔ explicit felhasználói jóváhagyással**. A jóváhagyás nem a beszélgetésben marad: mindkét artefaktum **`Státusz` mezőt** kap (`Piszkozat` → `Task írásra kész`, illetve `Piszkozat` → `Implementálásra kész` → `Validálásra kész` → `Kész`), és a státuszírás + commit egyetlen, megszakíthatatlan lépéspár — ettől éli túl a ciklus a `/clear`-t és a megszakadást. A git-konvenciót (fő branch, branch-elnevezés, No-VCS, commit-formátum) a `conventions.md` `Git és branching konvenciók` szekciója adja, nem a skill drótozza be.

**Ha a feladat még ennél is kisebb:** egy nagyon apró, viselkedést nem érintő változásra (POC, gyors beavatkozás, pl. egy config map) ott az apró út, a `/as-small-change` — ciklus, spec-terv és validálás nélkül, egy jóváhagyással, a gyors tesztekkel és statikus ellenőrzésekkel. Mankó, nem minőségi út: éles kódhoz ez a quick-flow marad. Az apró út a méret-őre túllépésénél vagy egy viselkedés-változásnál éppen ide küld (`/as-quick-flow input: <a leírás>`). Lásd: [Teljes ciklus vs. quick flow](routes.md).

**Hogyan indul egy ciklus?** A Felhasználó átad egy feladatot, az ágens egy hívással megnézi a munkafát (`git-preflight.py --json`: piszkos fa, friss fő ág, idegen ciklus ága), egy másikkal a futó ciklusokat (`cycle-open.py --next --flow quick-flow --json`): futó, aktív ciklus mellett a quick-flow nem nyit új ciklust, mert egyszerre egy ciklus implementál, a quick-flow pedig egy menetben — a script megáll, és két utat ad: ha a feladat egy hiba, a `/as-report-bug`, ha új feladat, a futó ciklus zárása után a quick-flow (a saját quick-flow ciklus folytatása, a hibajavító quick-flow is, nem akad meg). Utána egy rövid **interjúval (grill)** tisztázza a célt — addig kérdez, amíg minden információ megvan a `spec-plan.md`-hez: körönként legfeljebb öt kérdést, mindegyiket opciókkal és javaslattal (`ok` = a javaslat, `mind ok` = mind), az apróságokat pedig javasolt alapértékkel a `spec-plan.md` `Feltevések (jóváhagyandó)` része alá írja, és egy kérdésben, tételesen kéri a jóváhagyásukat (a jóvá nem hagyott feltevés nyitott kérdés marad). A **flow-méret döntés ennek az interjúnak az alapján** születik: az ágens folyamatosan mérlegeli, hogy a feladat tényleg belefér-e az egyszerűsített flow-ba (3-4 lépés, egyetlen komponens, nincs összetett előzetes tervezés). Ha a feladat túlnő ezen (nagyobb kódírás, több komponens, integráció, összetett tervezés), az ágens **megáll még a `spec-plan.md` előtt**, és a teljes alespec folyamatot javasolja (`01-add-cycles`). Csak ha a feladat valóban kicsi, javasol nevet, kér jóváhagyást, és a ciklusszámot, a mappát és az ágat a `cycle-open.py` adja (`--next`, majd `--create <név> --flow quick-flow`; az ágnév a `conventions.md` sablonja szerint, `<jira>` helyőrzőnél a jegyszámot is elkéri). A ciklus roadmap-sora a még el nem kezdett, tervezett tételek elé kerül, és a tervezett tételek számai eggyel hátrébb tolódnak — ezt is a `cycle-open.py` végzi, a záró üzenet pedig kimondja. A három commit (az 1. és a 2. fázis zárása, a megvalósítás záró commitja) egy-egy `phase-commit.py` hívás, a `conventions.md` commit-formátumával (`--message`). **Visszatérés egy meglévő ciklusba** (megszakadás vagy `/clear` után, „mehetünk tovább”): a munkafa-hívás csak az új ciklusnál fut; visszatéréskor a fázis belépője egy `RESUME:` sorban kiírja, hol tart a ciklus (a `spec-plan.md` és a `tasks.md` státuszából), és az ágens ebből folytat, nem a kérés szövegéből — egy már lezárt fázist (például a jóváhagyott taskokat) nem tesz újra jóváhagyásra, hanem kérdez. Amíg a 3. fázis nem indult, a belépő a ciklus mappáján kívüli módosított vagy új fájlon megáll, és fájlonként megkérdezi: a te munkád (commitold a cikluson kívül, vagy tedd félre), a fájlod, amely maradjon (`--keep <fájl>`), vagy az ágensé (visszaállítás) — tervezés közben kód nem csúszhat be észrevétlenül.

## Folyamatábra

```mermaid
flowchart TD
    classDef start fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#1e293b;
    classDef design fill:#e0f2fe,stroke:#0d9488,stroke-width:2px,color:#1e293b;
    classDef dev fill:#e0f2fe,stroke:#16a34a,stroke-width:2px,color:#1e293b;
    classDef decision fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#1e293b;
    classDef doc fill:#f3e8ff,stroke:#8b5cf6,stroke-width:2px,color:#1e293b;
    classDef userInput fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12;

    Start(["Felhasználó átad egy feladatot"]):::userInput
    Git["① Git ág előkészítése<br/>(feature ág, tiszta munkafa)"]:::design
    Interview["② Cél megadása + interjú (grill)<br/>≤ 5 kérdés javaslattal körönként ·<br/>feltevések egy jóváhagyásban"]:::design
    SizeCheck{"A feladat tényleg kicsi?<br/>(3-4 lépés · egy komponens ·<br/>nincs összetett tervezés)"}:::decision
    Redirect(["Túlnő rajta → átirányítás<br/>a teljes flow-ra (01-add-cycles)"]):::userInput
    NameApprove["③ Ciklusszám + névjavaslat<br/>→ ⛔ felhasználói jóváhagyás"]:::design
    Dir["④ Ciklusmappa létrehozása<br/>(specs/cycle-NN_quick-flow_...)"]:::design

    P1["<b>1. fázis — Specifikáció (spec-plan.md)</b><br/>cél, paraméterek, technikai vázlat (plan-helyettesítő),<br/>tesztstratégia CÉL-KÖRNYEZETTEL, README-terv"]:::design
    C1["Konzisztencia-ellenőrzés + útvonal-kapu<br/>(utak, nevek, portok egyeznek)"]:::doc
    Stop1{"⛔ Felhasználói<br/>jóváhagyás?"}:::userInput

    P2["<b>2. fázis — Feladatlista (tasks.md)</b><br/>pipálható lépések [local]/[remote] címkével,<br/>teszt a dokumentáció elé, logikus teszt-sorrend"]:::design
    C2["Konzisztencia-ellenőrzés + útvonal-kapu<br/>(tasks.md ↔ spec-plan.md)"]:::doc
    Stop2{"⛔ Felhasználói<br/>jóváhagyás?"}:::userInput

    P3["<b>3. fázis — Megvalósítás</b><br/>kód a tasks.md szerint EGY futásban,<br/>valós idejű pipálás, leftover-sweep"]:::dev
    Test{"Tesztek zöldek?"}:::decision
    Stuck{"Beragadás?<br/>(2-3 kör azonos hiba)"}:::decision
    Ask(["Állj meg → célzott,<br/>előremozdító kérdés a Felhasználónak"]):::userInput
    Close(["Lezárás: tasks.md → Validálásra kész, dokumentáció frissítve,<br/>záró commit + roadmap-jelzés"]):::start
    Val["<b>/as-validate-quick-flow</b> — kötelező, javító hurokkal<br/>(PASS → tasks.md = Kész)"]:::dev
    Done(["Kész"]):::start

    Start --> Git --> Interview --> SizeCheck
    SizeCheck -- "Nem (túlnő rajta)" --> Redirect
    SizeCheck -- "Igen" --> NameApprove --> Dir --> P1
    P1 --> C1 --> Stop1
    Stop1 -- "Nem → várakozás" --> Stop1
    Stop1 -- "Igen → státusz: Task írásra kész + commit" --> P2
    P2 --> C2 --> Stop2
    Stop2 -- "Nem → várakozás" --> Stop2
    Stop2 -- "Igen → státusz: Implementálásra kész + commit" --> P3
    P3 --> Test
    Test -- "Nem (bukik) → javít, majd újra<br/>UGYANAZ a lépés, szelektorral" --> Stuck
    Stuck -- "Nem" --> P3
    Stuck -- "Igen" --> Ask
    Ask --> P3
    Test -- "Igen" --> Close --> Val
    Val -- "PASS" --> Done
    Val -. "megáll → failed-validation-NN.md<br/>(nyitott bemenet a /as-quick-flow-nak)" .-> P1
    P3 -. "spec-hiba → vissza az 1. fázisba<br/>+ újra-jóváhagyás" .-> P1
```

## A három fázis röviden

| Fázis | Kimenet | Fő szabály | Kapu a fázis végén |
|---|---|---|---|
| **1. Specifikáció** | `spec-plan.md` (`Piszkozat`) | Cél + paraméterek + **technikai vázlat** (a `plan.md`-t helyettesítő állványzat: érintett fájlok — rétegzett projektben az érintett réteggel, a `conventions.md` `## Architektúra` szakasza szerint —, kulcs-elemek, végrehajtási sorrend, fő hibaág — ha egy sikeres lépés után takarítás / feloldás hibázhat, annak végeredménye is) + tesztstratégia + README-terv. A tesztstratégia hat kötelező eleme: **`Cél-környezet` mező**, nem lokális célnál **literál cél-host + elérhetőségi probe + `localhost`-tilalom**, **`[local]`/`[remote]` címke**, **„mit ellenőriz és miért" állítás** (kalibrációs mintával), **vacuous-teszt tilalom**, **`skipped` nem bizonyíték**. Ha a ciklusmappa `spec-input-from-prev.md`-jében vagy az előző ciklus `spec-input-for-upcoming.md`-jében nyitott tétel áll, **tételenként rákérdez**: ebben a ciklusban megvalósítja (a `spec-plan.md`-be, a forrásban `→ beépítve`), vagy a saját `spec-input-for-upcoming.md`-jébe másolja tovább (`→ továbbadva`, új roadmap-mutatóval) — kivéve azt a tételt, amelynek mutatója egy már felvett ciklus bejegyzésében áll nyitva: az azé a ciklusé, nyitva marad; a saját, a következő ciklusnak szóló részletes tételeit is oda írja. Projektfájlt itt **nem** módosít; a `conventions.md` projekt-konvenciót érintő változására a kimásolható `/as-project-setup <szakasz> <a kérés egy mondatban>` parancsot adja (a ciklus részeként a vázlat rögzíti, a 3. fázis hajtja végre). | Konzisztencia-ellenőrzés + **útvonal-kapu** → **⛔ explicit jóváhagyás** → státusz `Task írásra kész` + commit |
| **2. Feladatlista** | `tasks.md` (`Piszkozat`) | A technikai vázlatra épülő, pipálható lépések; belépéskor **státusz-kapu** a `spec-plan.md`-n. A tesztelés a dokumentáció-frissítés **elé** kerül, logikus **teszt-sorrenddel** (erőforrást előbb létrehozni, csak utána ellenőrizni); minden teszt-lépés viseli a `[local]`/`[remote]` címkét, az állítást, a probe-ot és a **szelektoros** parancsot. A regressziós összefutás külön, **utolsó** lépés. | Konzisztencia-ellenőrzés (a `spec-plan.md`-vel is) + **útvonal-kapu** → **⛔ explicit jóváhagyás** → státusz `Implementálásra kész` + commit |
| **3. Megvalósítás** | kód + frissített dokumentáció | Kizárólag a `tasks.md` szerint, **egy futásban** (a task kipipálása nem fázis-vég), valós idejű pipálással. Csere/átnevezés után **leftover-sweep** (`grep` a régi alakra). **Egy futtatás = egy azonosítható teszt:** bukó teszt → javít + **ugyanaz a lépés** szelektorral újra; a gyűjtő futás nem helyettesíti a lépésenkéntit. | Tesztek zöldek (a skippeltek kimondva) + a gyors ellenőrzések (az `implement_check` pont `command` példányai; a bukást maga javítja, legfeljebb 3 kísérlet) + dokumentáció kész + `docs-generated/` drift-jelzés + egyeztetve → `tasks.md` = `Validálásra kész` + **záró commit a `conventions.md` szerint** — a `Kész`-et a kötelező validálás PASS-a írja; a záró üzenet farka (commit → link → `/clear` → `/as-validate-quick-flow`) a `phase-close.py`-ból, és a validálás záró üzenete is csak a `PR submission` szerinti parancsot adja |

## Két beépített kör-megszakító

- **Beragadás-felismerés (3. fázis):** ha ugyanaz a hiba 2-3 javítási kör után is bukik, vagy körben jár a megoldás, az ágens **megáll**, összefoglalja mit próbált + a pontos hibaüzenetet + a hipotéziseit, és **célzott, döntésre/adatra lebontott kérdést** tesz fel — nem próbálkozik tovább vakon.
- **Fázis-visszalépés spec-hibára:** ha implementáció közben derül ki, hogy a `spec-plan.md` hiányos vagy téves, **tilos csendben eltérni** tőle — vissza az 1. fázisba, `spec-plan.md` (és ha kell, `tasks.md`) frissítés, majd **újra-jóváhagyás**, és csak utána tovább.

## Az ágensek (read-only diagnoszták; az `as-researcher` és az `as-analyzer` opcionális)

Az egyszerűsített flow szándékosan **kevés** specialistát használ. Az `as-researcher` és az `as-analyzer` **opcionális** — kis feladatnál a fő ágens subagent nélkül is elvégzi a munkát, gyengébb/olcsóbb modellel bátran kihagyható. Az `as-reviewer` a kötelező validálásban fut (`/as-validate-quick-flow`).

| Ágens | Fázis | Mit ad | Mikor érdemes |
|---|---|---|---|
| [`as-researcher`](../../prompts/agents-hu/as-researcher.md) | 1. (spec-plan.md) | Érintett forrásfájlok (`path:sor–sor`) + frissítendő dokumentumok listája | Meglévő kódbázis módosításakor, ha nem nyilvánvaló az érintett fájlkör |
| [`as-analyzer`](../../prompts/agents-hu/as-analyzer.md) | 2. (tasks.md) | `spec-plan.md` ↔ `tasks.md` konzisztencia-diagnózis (lefedettségi rés, alulspecifikáció); a tételek `Must fix` / `Suggested` / `Nice to have` súlyosságúak | Több követelményes, könnyen kicsúszó task-listánál |
| [`as-reviewer`](../../prompts/agents-hu/as-reviewer.md) | validálás (`/as-validate-quick-flow`) | A kör diffjének code review-ja → `Must fix` / `Suggested` / `Nice to have` (`MF-NN` / `SG-NN` / `NH-NN`) | Kötelező: a validálás minden körében fut |

> **Kontraktus-helyettesítések (a skill adja meg őket, az agent-promptok törzse változatlan):** az `as-analyzer` **hatókör-paramétert nem** kap (mind az öt kategóriát viszi) és szelet-fájl nélkül fut, a bemenete a `spec-plan.md` + `tasks.md` **pár** — a `plan.md`-re hivatkozó bemeneti pontja üres. Az `as-reviewer` a kötelező `plan.md` helyett a `spec-plan.md` **technikai vázlatát** kapja, és a `specs/cycle-NN_quick-flow_<cycle-name>/test-report/validate/round-NN/code-review.md`-be ír (a validálás köre mappájába; a PR körében `pr-validate/`); az `MF-NN` / `SG-NN` / `NH-NN` azonosítók és az inkrementális írás megmarad. Az önjavító hurkot a validáló skill vezérli, nem az ágens.

> **Amit ez a flow NEM használ:** az `as-spec-fixer`, `as-plan-fixer`, `as-tasks-fixer` wrappereket, az `as-test-reviewer`-t és az `as-doc-sync-planner`-t — ezek az analyze hurok, a teljes flow DoD-kapus validálása és a `docs-generated/` szinkronjának belépői. Az `as-implement-fixer` és az `as-review-fixer` viszont a validálás javító hurkában dolgozik. Az 1–3. fázisban nincs automatizált hurok (a hibákat a fő ágens inline javítja), és nincs külön generált doc-réteg (a dokumentáció a 3. fázis része). Ha ezek valóban indokolttá válnának, az annak a jele, hogy **a teljes alespec flow-ra kell váltani**.

## Indító prompt (copy-paste)

```
/as-quick-flow input: <a feladat rövid leírása>
```

Brainstormból átvéve (az `NN` a `.as-brainstorm/` munkafájl sorszáma):

```
/as-quick-flow brainstorm: NN
```

Ha a munkafájl egy meglévő viselkedés hibáját írja le, a quick-flow megáll, és a `/as-report-bug brainstorm: NN`-t ajánlja: a hiba a hibajavító úton indul, a hibajegyből.

## Példa prompt

Egy kis feladat végigvitele. Itt **egyetlen indító prompt** van; utána a flow **társalgásos** — a fázisváltásokat a te rövid, természetes nyelvű jóváhagyásaid vezérlik a ⛔ kapuknál (nincsenek külön fázis-promptok, mint a teljes flow-ban). Az alábbi blokkban az idézőjeles sorok a te válaszaid:

```
# ①  Indítás — a feladat átadása
/as-quick-flow input: Adj a acme-login apphoz egy `/health` végpontot, ami 200 OK-t ad "status: ok" JSON-nal.

# ②  Interjú + méret + név  (az ágens vezeti; te válaszolsz)
   → git ág előkészítése + grill-interjú (legfeljebb öt kérdés javaslattal, a feltevések egy tételes jóváhagyásban; te: "mind ok") → mivel a feladat kicsi, javasol: cycle-03_quick-flow_add-health-check
   te: "ok, mehet ezzel a névvel"

# ③  ⛔ 1. fázis — spec-plan.md jóváhagyása
   → spec-plan.md + konzisztencia-ellenőrzés + útvonal-kapu után megáll
   te: "jóváhagyom a spec-et, jöhet a tasks.md"

# ④  ⛔ 2. fázis — tasks.md jóváhagyása
   → tasks.md után megáll (státusz: Implementálásra kész + commit)
   te: "rendben, kezdheted az implementációt"
   → (gyakorló telepítésben az egész ciklus egy menet: az 1. és a 2. fázis nem áll meg jóváhagyásra — a modell dönt, egy commit a két dokumentumnak —, utána a 3. fázis és a validálás ugyanabban a munkamenetben jön, `/clear` nélkül; a záró üzenet a döntések táblájával egyszer, a végén jön)

# ⑤  3. fázis — megvalósítás
   → implementál a tasks.md szerint EGY futásban, szelektoros tesztek, dokumentáció → tasks.md = Validálásra kész + záró commit

# ⑥  Kötelező validálás
/as-validate-quick-flow input: @specs/cycle-03_quick-flow_add-health-check
   → tesztek + statikus ellenőrzés + kódreview, javító hurokkal → PASS → tasks.md = Kész
   → (gyakorló telepítésben: a `/as-quick-flow` futásán belül, egy kör javítás nélkül — csak a `command` pluginok, az `as-reviewer` helyett az ágens saját, rövid átnézése —, a nyitott tételek gyakorló elfogadással mennek; külön hívva ugyanígy — nem javítható megállásnál egy kérdés: lezárás gyakorló elfogadással)
```

> Ha az interjú (②) alatt kiderül, hogy a feladat mégis nagyobb, az ágens itt megáll, és a teljes flow-t (`01-add-cycles`) javasolja — lásd a [folyamatábra](#folyamatábra) „túlnő rajta" ágát. A flow-váltás döntése a tiéd.

## A kötelező validálás, a bemenetek és az írási határ

**Gyakorló telepítésben** (`--training-mode`) a quick flow **egy menet**: az 1. és a 2. fázisban a modell kérdezés helyett dönt, a két dokumentum egy committal zár, a 3. fázis és a kötelező validálás ugyanabban a munkamenetben jön; a validálás **egy kör, javítás nélkül** — a tesztek, az `implement_check` és a `validate_scan` pontnak csak a `command` pluginjai (az `mcp` / `agent` példány `SKIPPED`), az `as-reviewer` helyett az ágens saját, rövid átnézése —, és a nyitott tételekkel továbbmegy (gyakorló elfogadás). A hibajavító quick flow ugyanígy fut — lásd [Gyakorló mód](installation.md#gyakorló-mód---training-mode).

**HTTPS a quick-flow-ban.** Az 1. fázis a HTTPS-kapcsolatnál megnevezi a megbízott CA forrását, és egy negatív tesztet tervez (ismeretlen CA → a kapcsolat elutasítva). A validálás belépője `HTTPS mindenhol: igen` mellett a `spec-plan.md` `http://` címeire **figyelmeztet** (`analyze-gate-check.py --http-only`, a `HTTP-kivételek` listával) — kapu nincs, a `TLS-kapcsolatok` tábla és a hozzá tartozó kapu-ellenőrzések a teljes flow-é; a review a sima HTTP-s mockot itt is `Must fix`-ként nézi, és a `local-tls.py` itt is használható.

**A telepítést érintő quick-flow ciklus.** Hogy a ciklus a telepítést érinti-e, a `spec-plan.md` nem mondja ki — gépi tény: a `run-tests.py --deploy-affected <ciklus>` dönti el (az 1. fázis zárásakor és a `/as-validate-quick-flow` belépőjén), a ciklus diffjéből (a fő branch óta) és a `spec-plan.md` fájl-hivatkozásaiból, a `conventions.md` `## Telepítést érintő változások` táblájának `files` sorai szerint (a `config` feltételek itt nem számítanak: a quick-flow-ban nincs konfiguráció-életút tábla). **Ha érinti, a quick-flow az 1. fázis zárásakor megkérdezi, kipróbálja-e a validálás a telepítést** (mi változik, mi futna, az `igen` ajánlásával), és a választ a `spec-plan.md`-be írja: `Telepítés kipróbálása a validálásban: igen | nem — <indok>`; **a hiányzó mező `igen`-nek számít**. `igen`-nél a teljes kör a nehéz tesztek után **próba-telepít** a projekt hookjával — ugyanaz a lépés, mint a teljes flow-ban —, és ha a projekt kéri (`Dev deploy a validálásban: yes`), utána a **közös dev-környezetre is telepít**, és a projekt-tábla `dev-test` soraival dev-tesztet futtat (a futás elején egy megerősítéssel; [mikor telepít a validálás](conventions.md#telepítést-érintő-változások-mikor-telepít-a-validálás)); próba-cél nélkül a `package-smoke` véd, és a smoke konfigurációjának a telepítéshez hasonló voltát a review nézi (a quick-flow-ban nincs konfiguráció-életút tábla, amellyel a kapu összevethetné). `nem`-nél a próba-telepítés, a `package-smoke` sor és a dev deploy a fejlesztő gépén kimarad, a lépés-tábla a terv döntésével mondja ki; a PR köre a CI-ben akkor is próba-telepít. A PR nélküli ciklusvég javító hurka (`kör-mappa: dev-test`) és a PR köre itt is ugyanígy fut.

**Még meg nem épített build.** Ha a `conventions.md` egy sora `planned — <parancs>` (a build vagy egy darabja még nincs meg), a `/as-quick-flow` belépője nem indul: előbb egy teljes ciklus építse meg a buildet (`/as-add-cycles`, a terv fejlécében `A ciklus a buildet építi: igen`).

**Segédkód-ciklus a quick-flow-ban.** Ha a ciklus csak tesztelési segédkódot változtatott (a `conventions.md` `## Tesztelési segédkód` táblája szerint), a `/as-validate-quick-flow` belépője `PRODUCT-CHANGE: no` sort ír, és ha a `Validálási kategóriák` közt van `gyors` típusú (`QUICK-CATEGORY: yes`), a validálás segédkód-körrel zár: csak a gyors kategóriák futnak, a zöld kör PASS; `Validálási kategóriák: nincs` vagy gyors kategória nélkül a teljes kör fut. A ciklusvég ilyenkor nem léptet verziót ([Konvenciók](conventions.md#tesztelési-segédkód-ami-nem-a-termék)).

**A validálás kötelező.** A 3. fázis záró commitja után a `tasks.md` státusza `Validálásra kész`, és a ciklust a **`/as-validate-quick-flow`** validálja — ugyanazzal a körrel és javító hurokkal, mint a teljes flow `/as-validate`-je (legfeljebb három javítási kísérlet, `as-implement-fixer` / `as-review-fixer`), de DoD-kapu és tesztátnézés nélkül. A zöld teljes kör (PASS) írja a `tasks.md`-be a `Kész` státuszt. A PR körében is ez a skill fut (`pr-validate/`). PR-es projektben a validálás után a `/as-create-pr` jön, `08` nélkül: a PR-nyitás kapuja (`validate-gate-check.py --pr-ready`) a quick-flow-ban a szűk doc-sync nyomát nézi (a generált dokumentáció kapuját a ciklus jelzőjével), és azt, hogy a zöld validálási kör óta nem változott-e kód — `doc-sync-plan.md`-t nem kér. Ha a hurok megáll, `failed-validation-NN.md` hibaleírás készül, amely nyitott bemenetként jön vissza a `/as-quick-flow`-hoz.

| | `/as-validate` (teljes flow) | `/as-validate-quick-flow` |
|---|---|---|
| Terv | `spec.md`, `plan.md`, `tasks.md` | `spec-plan.md`, `tasks.md` |
| Tesztek | a `plan.md` gépi futtatási táblájából | a `conventions.md` projekt-szintű táblájából, a `spec-plan.md` `Validálási kategóriák` mezőjére szűrve |
| A tábla lintje a kör előtt | `run-tests.py <plan.md> --lint` — `ready` deploy mellett `package-smoke` sor vagy kimondott kivétel nélkül a belépő megáll (a telepítést érintő ciklus `nem` döntésénél nem) | `run-tests.py --table-source conventions --lint` — a hibás cellát a validálás a `conventions.md`-ben javítja (csak a parancs marad); a `package-smoke` sor a projekt-szintű táblából öröklődik, a hiánya ugyanúgy megállít — a telepítést érintő ciklus `nem` döntésénél nem |
| Statikus ellenőrzések és kódreview | igen | igen |
| DoD-kapu · `as-test-reviewer` | igen | nem |
| Javító hurok | legfeljebb három javítási kísérlet | ugyanaz |
| PASS után | a `spec.md`, a `plan.md` és a `tasks.md` `Kész` | a `tasks.md` `Kész` |
| A terv hibája | mechanikus javítás vagy drift (jóváhagyással) | **nincs drift:** a `spec-plan.md`-t a validálás közvetlenül javítja; a tesztek csendes gyengítését (egy kategória kivétele, egy teszt kihagyása) a `contract-guard.py` jelzi, szándékos gyengítéshez a felhasználó egy mondata kell |
| Megálláskor | `failed-validation-NN.md` | ugyanaz |

**Az érintett leltár-tesztek és a ciklus saját tesztjei.** A `spec-plan.md` végén egy kötelező `## Érintett leltár-tesztek` szakasz is áll: a ciklus a projekt teszt-leltárából (`docs-generated/test-inventory/`) kijelöli az érintett **meglévő** teszteket (`| TI | Tesztfájl | Miért érintett |`), vagy `nincs` + indok. Minden kijelölt tétel kategóriája a `Validálási kategóriák` között kell legyen — így a validálás futtatja, és az eredménye a Testmo leltár-esetéhez kötődik; a validálás belépő kapuja méri (a szakasz megléte, a `TI-…` létezése, élő állapota, kategóriája). A quick-flow a leltárba **semmit nem visz** — se új tételt, se módosítást, a hibajavító quick-flow sem; reprodukáló teszt itt nem kötelező. A ciklus új tesztjei a **saját tesztjei** maradnak: a szűk doc-sync a ciklus mappájának `quick-flow-tests.md`-jébe gyűjti őket a ciklus diffjéből, a leltár-kapu (és egy későbbi teljes ciklus `08`-a) nem követeli és nem veszi fel őket, a Testmo-ban pedig a `cycles/<ciklus-mappa>/automated` mappa esetei lesznek (lásd: [Testmo](plugins.md#testmo)).

**A szűk doc-sync.** A generált dokumentációt (`docs-generated/`) a quick-flow sem halasztja: a `/as-validate-quick-flow` PASS-ága — csak a `validate` kör-mappában — a lezáró commit előtt frissíti. A teljes `08-doc-sync` gyors változata: tervező subagent, `doc-sync-plan.md` és bootstrap nélkül, a `08` gépies érintettségi szabályával (csak a diff által érintett fájlok érintett szekciói, a fejléc coverage-markere a ciklus azonosítójára), a `design-drift.md`, a mappa-index, a ciklus saját tesztjeinek listája, **egyetlen** kérdés a `test-conventions.md`-ről (a tételes promóciós kérdéssor helyett), a kapuk (`ds22-gate-check.py`, `test-inventory-check.py`) és az `after_doc_sync` pont (például a Confluence-közlés).

**Az első ciklus mindig teljes.** A projekt első ciklusa nem lehet quick-flow, és hibajavító ciklus sem: a generált dokumentációt és a teszt-leltárt az első teljes ciklus `08`-a készíti el, a quick-flow csak frissíti. A `cycle-open.py` ezt kikényszeríti: amíg nincs `docs-generated/system-overview.md`, a quick-flow és a `--bugfix` nyitás megáll (`exit 2`), és a `/as-add-cycles`-t javasolja.

**A két kategória-mező.** A `spec-plan.md` végén egy sor két mezővel: **`Validálási kategóriák`** (ezeket futtatja a validálás) és **`Dev-teszt kategóriák`** (csak ha a `conventions.md` deploy-szekciót ír elő; különben a mező elmarad; csak nem lokális — a telepített példány ellen futó — kategóriát nevezhet meg: a lokálisat a ciklusvég a futás előtt megállítja). A *hogyan fut* a `conventions.md` táblájában marad, itt csak kiválasztasz; üresen nem hagyható — ha nincs mit futtatni, `nincs` és egy fél mondat indok áll benne. **PR nélkül** a quick-flow ciklus is a `/as-merge-deploy-test`-tel zárul: `ready` deploy és `Ciklusvégi dev-teszt: igen` mellett deploy a teszt-környezetre és dev-teszt a második mezőből (`nem` mellett a helyi validálás után beolvaszt), `nincs` esetén a health-check a bizonyíték. Bukáskor itt is előbb a `Hiba-diagnosztika` fut (`diagnostics.log`), utána a visszaállítás, és a deploy-lánc első futását a skill külön jelzi. Ha a `Dev-teszt kategóriák` mező a ciklusvégen pótlódik (régi ciklus), a `spec-plan.md` drift nélkül változik, de a `contract-guard.py` kiírja a változást, és a sor a dev-teszt riportjába (`dev-test-report.md`) kerül.

**A plugin-pontok a könnyített utakon.** A quick-flow a fázisok pontjai közül csak az `implement_check` pontot futtatja (a 3. fázisban, a gyors ellenőrzéseket), a validálásban pedig a validálás pontjait (`before_validate`, `validate_scan`, `after_validate`), a PASS után pedig a szűk doc-sync `after_doc_sync` pontját; a többi pont — a tervezési fázisoké, a teljes doc-sync többi pontja, a ciklusvégé — csak a teljes úton fut. Az apró út (`/as-small-change`) is csak az `implement_check` pontot futtatja, szigorúan: ott egy el sem indult ellenőrzés (`FAIL_FATAL`) is megállít, mert validálás nem jön utána. Forrás-pontot (`cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `implement_sources`) egyik könnyített út sem futtat, és `cycle-sources.md`-t sem ír; egy `on_fatal: ask` példány a `validate_scan`-en viszont a quick-flow validálásában is kérdez (újrapróbálás · folytatás nélküle · megállás), ahogy a teljes úton. A `jira` léptető példány négy pontja közül a quick-flow-n csak a `before_validate` fut, és `cycle-sources.md` híján `SKIPPED` (a jegyek nem lépnek); az apró úton egyik sem fut ([Pluginok — `jira`](plugins.md#jira)). A pontok: [Pluginok — a pontok referenciája](plugins.md#point-reference).

**Bemenetek.** A `/as-quick-flow` nyitott bemenetet is fogad: `input: @…/failed-validation-NN.md`, vagy a ciklusban álló `Rögzítve` hibajegy (`bugfix-XX/`) / `Nyitott` hibaleírás. A lezárt ciklusban is bemenet: a hiba helye szerinti dokumentum nyílik újra (`Piszkozat`; kód-hibánál a javítás új taskként), és a szokásos jóváhagyás után a bemenet státusza `Bedolgozva` lesz. Az újranyitott ciklusnál a belépő `RESUME:` sora is ezt mutatja (lezárt ciklus nyitott bemenettel → az 1. fázis).

**Írási határ.** Az 1. és a 2. fázis a **ciklus mappáján kívül semmit nem ír** (a roadmapba csak a ciklus saját bejegyzését), akkor sem, ha a felhasználó egy fájl módosítását kéri: a kérés a `spec-plan.md`-be kerül, és a megvalósítás dolga. Kivétel: más ciklus `spec-input-for-upcoming.md`-jében egy meglévő tétel lezárása (az 1. fázis rákérdezése után). A határt a fázis-záró hívás (`phase-commit.py`) a commit előtt ellenőrzi: a határon kívüli fájlnál commit nélkül megáll, és fájlonként kérdez (`--keep` vagy visszaállítás). **A fázishatárt gép is őrzi:** az 1. fázis commitja (`phase-commit.py --phase quick-flow-1`) megáll, ha a ciklus mappájában a `spec-plan.md` első jóváhagyása előtt `tasks.md` keletkezett (a 2. és a 3. fázisból való visszalépés átmegy).
