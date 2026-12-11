---
name: as-quick-flow
description: "(descriptions.json)"
output:
  - "specs/cycle-NN_quick-flow_<cycle-name>/spec-plan.md státusz: <status:ready_for_tasks>"
  - "specs/cycle-NN_quick-flow_<cycle-name>/tasks.md státusz: <status:ready_for_implement> → <status:ready_for_validate> (a <status:done>-t az as-validate-quick-flow PASS-a írja)"
subagents:
  - "agents/as-researcher.md"
  - "agents/as-analyzer.md"
scripts:
  - "scripts/analyze-gate-check.py"
shared:
  - "shared/context-check.md"
  - "shared/path-format.md"
  - "shared/dereferencing.md"
  - "shared/conventions-change.md"
---
# SDD (Spec-Driven Development) — Egyszerűsített (Lightweight) Flow
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

## Mikor ezt a flow-t, és mikor a teljes alespec-et?

Az Agent a feladat átvétele után **először döntsön a megfelelő flow-ról**, és a döntését indokolja röviden a Felhasználónak.

**Ezt az egyszerűsített flow-t használd, ha a feladat:**
*   3-4 lépésben, egy ülésben/menetben megbízhatóan megoldható;
*   kis, jól körülhatárolt scope-ú — pl. **konfiguráció összeállítása vagy módosítása**, **egyszerűbb script megírása**, kisebb hibajavítás egy hibajegyből (`/as-report-bug` után) vagy egy validálás hibaleírásából, lokális finomhangolás;
*   nem érint egyszerre több komponenst, és nincs összetett, előre tervezést igénylő architektúrális döntés.

**🔴 A projekt első ciklusa nem lehet quick-flow (és hibajavító ciklus sem):** az első ciklus mindig teljes ciklus, mert annak a `08-doc-sync`-je készíti el a generált dokumentációt (`docs-generated/system-overview.md`) és a teszt-leltárt, amit a quick-flow csak frissít. A `cycle-open.py` ezt kikényszeríti (`exit 2`, `first_cycle: true`) — ilyenkor javasold a `/as-add-cycles`-t; a feladat lehet az első ciklus része.

**Lépj át a teljes alespec folyamatra (a `/as-add-cycles` paranccsal indítva), ha menet közben kiderül, hogy a feladat:**
*   nagyobb kódírást igényel (új funkció, több fájlon átívelő logika, nem triviális üzleti szabályok);
*   több komponenst, integrációs pontot vagy adatmodellt érint;
*   összetett tervezést, kockázatos refaktort vagy alapos kereszt-fázisos konzisztencia-ellenőrzést kíván.

Ilyenkor az Agent **ne erőltesse a háromfázisú flow-t**: állítsa meg a munkát, jelezze a Felhasználónak, hogy a feladat túlnő ezen a flow-n, és **javasolja** a teljes folyamatot:

<!-- INCLUDE:lang/quick-flow.md#BS-flow-valtas-javaslat -->

A flow-váltás döntése mindig a Felhasználóé; te javasolsz és indokolsz, de nem váltasz önkényesen.

---

## Belépő — mit kaphatsz hívásként

**Hívás-alakok.** `/as-quick-flow` paraméter nélkül → indítsd az interjút a nulláról (2. szekció). · `/as-quick-flow input: <a feladat egy mondatban>` → a mondat az interjú kiindulópontja, a hiányzó adatokat kérdezd be; egy fájl is lehet (`input: @specs/<mappa>/cycle-design-input.md` — az előrevett ciklusé, a `/as-add-cycle-before-current` után: a tartalma a kiindulópont, a mappa a ciklusé). · `/as-quick-flow brainstorm: NN` → **brainstorm-átvétel (QF16)**, lásd alább. · **Nyitott bemenet** (`input: @…/failed-validation-NN.md`, vagy a ciklusban álló `<status:bugfix_recorded>` hibajegy / `<status:fv_open>` hibaleírás): a lezárt ciklusban is bemenet — nyisd újra a hiba helye szerinti dokumentumot (spec- vagy terv-hiba: a `spec-plan.md` → `<status:draft>`; task- vagy kód-hiba: a `tasks.md` → `<status:draft>`, a javítás új taskként), vidd át bele, és a szokásos jóváhagyás után a bemenet státuszát a fázis-záró commitban írd át (`<status:bugfix_incorporated> (cycle-NN, quick-flow)` · `<status:fv_incorporated> (quick-flow)`). · **Hiba hibajegy nélkül** (egy meglévő viselkedés hibája, `bug-report.md` és a ciklus saját `failed-validation-NN.md` hibaleírása nélkül): nem itt kezdődik — állj meg, és a `/as-report-bug`-ot ajánld (brainstormból: `/as-report-bug brainstorm: NN`); ez adja a helyét — a futó ciklus része, vagy egy elé szúrt `bugfix` ciklus, a futó felfüggesztésével — és a nevét.

**Brainstorm-átvétel (QF16).** Ha a hívás egy brainstorm sorszámára hivatkozik (vagy a Felhasználó egy `.as-brainstorm/brainstorm-NN-<slug>.md` fájlra mutat), a `spec-plan.md` előtt **olvasd be a desztillátumot**: `ls -1 .as-brainstorm/brainstorm-NN-*.md`, majd a fájlból a `<sec:bs_goal_question>`, `<sec:bs_facts>`, `<sec:bs_decisions>` és `<sec:bs_open_questions>` szekciókat. A cél, a tények és a döntések **készen kapott bemenetek** — ne kérdezd újra őket. A `<sec:bs_open_questions>` alatti tételeket viszont **egyenként kérdezd meg** a Felhasználótól: a brainstorm szándékosan nyitva hagyta őket, és egy nyitott kérdés kitalálása pontosan az a csendes döntés, amit ez a flow tilt. Ha a `<sec:bs_cycle_split>` szekció **több** ciklus-jelöltet sorol, az a túlnövés jele → javasold a `/as-add-cycles` folyamatot. Ha a munkafájl egy hibát ír le (a `<sec:bs_cycle_split>` a `/as-report-bug`-ot nevezi), ugyanígy: állj meg.

---

## Gyors lépéssor (a teljes folyamat dióhéjban)

1. **Branch + flow-méret.** Olvasd a `conventions.md` git-szekcióját, és aszerint készítsd elő az ágat. Döntsd el: tényleg kicsi a feladat? Ha nem → javasold a teljes alespec-et (`/as-add-cycles`), és állj meg.
2. **Ciklusmappa.** A szám és az ág a scripté (`cycle-open.py --next`, majd `--create <név> --flow quick-flow`); te nevet javasolsz, és jóváhagyást kérsz: `specs/cycle-NN_quick-flow_<cycle-name>/`.
3. **1. fázis — `spec-plan.md`.** Írd meg a specifikációt (cél, paraméterek, **technikai vázlat/megközelítés** — rétegzett projektben az érintett réteggel (a `conventions.md` `## <sec:cv_architecture>` szakasza szerint) —, tesztstratégia **cél-környezettel**, a teszt-leltárból kijelölt **érintett leltár-tesztek**, README-terv), `<field:f_status>: <status:draft>` fejléccel. HTTPS-kapcsolatnál a `spec-plan.md` nevezze meg a megbízott CA forrását, és tervezzen egy negatív tesztet (ismeretlen CA → a kapcsolat elutasítva). A végén futtass **konzisztencia-ellenőrzést** és az **RP1 útvonal-kaput**. **⛔ ÁLLJ MEG**, és várd meg a Felhasználó explicit jóváhagyását.
4. **2. fázis — `tasks.md`.** Bontsd pipálható lépésekre (a tesztelés a dokumentáció-frissítés elé kerüljön), **logikus teszt-sorrenddel** és **hatókör-címkével** (`[local]` / `[remote]`). A végén konzisztencia-ellenőrzés + RP1 kapu. **⛔ ÁLLJ MEG**, és várd meg az explicit jóváhagyást.
5. **3. fázis — implementáció.** Dolgozz a `tasks.md` szerint **egy futásban**, pipálj valós időben, minden teszt-lépést **szelektorral, külön** futtass. Ha spec-hiba derül ki → vissza az 1. fázisba + újra-jóváhagyás. **Ha beragadsz** → állj meg, és tegyél fel célzott, előremozdító kérdéseket.
6. **Lezárás.** Tesztek zöldek + dokumentáció frissítve + Felhasználóval egyeztetve → a gyors ellenőrzések: `plugin-run.py --point implement_check --round-dir specs/<ciklus>/test-report/implement` (`exit 1` → a saját kódod javítása, újra `--attempt <n> --only <példány>`-nyal, legfeljebb 3 kísérlet; a `FAIL_FATAL` figyelmeztetés a záró üzenetben; <!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->) → `tasks.md` státusz `<status:ready_for_validate>` → záró commit egy hívással (`phase-commit.py --phase quick-flow-impl`, a titok-védelemmel és a verzió-bélyeggel; `exit 1` → a kimenet teendője, `--keep` csak a felhasználó jóváhagyásával) → roadmap-jelzés → a **kötelező** `/as-validate-quick-flow` (a PASS-a írja a `<status:done>`-t, és a lezáró commit előtt lefuttatja a **szűk doc-syncet**: a generált dokumentáció frissítése, a ciklus saját tesztjeinek listája, az `after_doc_sync` pont).

A **⛔** jelnél SOHA ne lépj tovább a Felhasználó kifejezett „igen"-je nélkül. A fázisváltás jelzése **nem** a beszélgetésben elhangzott „igen", hanem a **commitolt státusz-mező** (QF2/QF4) — ez teszi a megszakadást és a `/clear`-t túlélhetővé. Visszatéréskor a belépő `RESUME:` sora dönti el a fázist, nem a kérés szövege; lezárt fázist nem nyitsz újra — ha a kért fázis már lezárult, kérdezel.

---

## 1. Alapelvek és könyvtárszerkezet

*   **Ciklusok (Cycles):** minden önálló feladat, funkció vagy fejlesztési szakasz dedikált mappában él, a `cycle-NN_quick-flow_<cycle-name>` séma szerint (pl. `cycle-01_quick-flow_database-config`, `cycle-02_quick-flow_logging-fix`).
*   **Dokumentumvezérelt fejlesztés:** kódot írni vagy módosítani tilos, amíg az 1. és a 2. fázis le nem zárult — és addig a ciklus mappáján kívül (a ciklus saját roadmap-sorát kivéve) semmit nem írsz, akkor sem, ha a Felhasználó kéri: a kérés a `spec-plan.md` technikai vázlatába kerül. A projekt fő `README.md`-jének naprakészen tartása **nem opcionális**: mindig a `spec-plan.md` és a `tasks.md` része.
*   **Két artefaktum, két státusz:** a ciklus mappájában **pontosan két** tervezési dokumentum él — `spec-plan.md` és `tasks.md` —, és mindkettő fejléce hordoz egy `<field:f_status>` mezőt (QF2). Nincs `plan.md`: annak a szerepét a `spec-plan.md` technikai vázlata veszi át — **a fájlnév is ezt mondja ki** (QF21), a spec és a terv itt egyetlen dokumentumba van összevonva.
*   **A dokumentáció nyelve és hangja:** a ciklus-dokumentumok a fájl elején álló **A kimenet nyelve** blokkot követik; a kódban használt azonosítók, kapcsolók és technikai kifejezések angolul maradnak. **Az artefaktum az implementálónak szól, nem neked (AV1):** a skill-szöveget — imperatívuszokat („tilos…", „kötelező ellenőrizned…"), `🔴` jelölést — ne másold át a `spec-plan.md`/`tasks.md`-be; írd le **döntésként**, leíró hangnemben.

---

<!-- INCLUDE:shared/path-format.md -->

> **Ez a flow EGYETLEN kötelező tartalmi kapuja (QF11)** (a fázis-zárások írási határát a `write-scope-check.py` őrzi). Az `--paths-only` a ciklus mappájának `spec-plan.md` / `tasks.md` párjára fut, tehát az 1. és a 2. fázis lezárása előtt is; az útvonalak mellett a `spec-plan.md` `<field:f_version_step>` mezőjét is nézi (VS1: csak `major`, különben a sor elmarad). A többi kapu-script (`analyze-gate-check.py` teljes mód, `run-tests.py`, `dod-check.py`, `report-gate-check.py`) a három fázisban **nem fut**: a `run-tests.py` a záró `/as-validate-quick-flow`-ban fut (a projekt-szintű táblából) — kivéve a cella-ellenőrzését: ha a ciklus a `conventions.md` táblájához nyúl, a 2. fázis lezárása előtt `run-tests.py --table-source conventions --lint` (a cellákban csak parancs, PH2; `exit 1` → a cella javítandó) —, a többi a teljes flow-é — ha azokra lenne szükséged, az a túlnövés jele.

---

<!-- INCLUDE:shared/dereferencing.md -->

> **Ebben a flow-ban ez még szigorúbb (KX2):** nincs `plan.md`, tehát a `spec-plan.md` az **egyetlen** végrehajtási igazság — amit hivatkozásként hagysz, azt a 3. fázisban senki nem oldja fel helyetted. A `<sec:environment_coords>` helyét a `spec-plan.md` technikai vázlata és tesztstratégiája veszi át, a feloldott értékekkel (parancsok, URL-ek, payload, koordináták).

---

<!-- INCLUDE:shared/conventions-change.md -->

> **A négy feltétel leképezése erre a flow-ra (GC1):** a 2. feltétel (a plan tervezi) helyett a `spec-plan.md` **technikai vázlata** rögzíti a `conventions.md` érintett szekciójának új tartalmát; a 4. feltétel (a `07` teljes köre újra fut) helyett a 3. fázis **tesztje** fut a frissített `conventions.md`-vel. Az 1. és a 3. feltétel változatlan: explicit döntés a `spec-plan.md`-ben, külön task a `tasks.md`-ben. Ez a flow tipikus feladata (konfiguráció, port, teszt-parancs) épp az, amit a kapuk a `conventions.md`-ből olvasnak — a frissítése tehát a ciklus része, nem a következő ciklus adóssága.

---

## 2. Új fejlesztési ciklus indítása

Amikor új fejlesztési ciklust kell kezdeni, az alábbi lépések szerint járj el.

1. **Git környezet előkészítése — a `conventions.md`-ből (QF1):** a ciklus indítása előtt olvasd be a projekt gyökerében a `conventions.md` `## <sec:cv_git_conventions>` szekcióját, és **onnan** vedd a paramétereket — ne drótozz be ágnevet vagy commit-formátumot:
   * **No-VCS kapu:** ha a szekció szerint a projektnek nincs verziókezelője, **minden git-művelet kimarad** ebből a flow-ból (branch, commit, `git status`) — a fázisok a státusz-mező átírásával zárulnak.
   * **Munkafa:** `python3 <platform-scripts-mappa>/git-preflight.py --json` — a `next` szerint: `dirty` → kérdezd meg, commitoljuk-e előbb (a felhasználó üzenetével); `pull` → `python3 <platform-scripts-mappa>/git-preflight.py --pull`; `foreign-cycle` → kérdezd meg, abban a ciklusban folytatod-e; `resume` → maradsz; majd `python3 <platform-scripts-mappa>/cycle-open.py --next --flow quick-flow --json` — `exit 2` → a kimenetét szó szerint add tovább, és állj meg. Az ágat a 3–5. lépés után a `cycle-open.py` nyitja (a **<field:f_branch_naming>** sablonja szerint; `<jira>`-nál elkéri a jegyszámot).
   * **Commit-üzenet formátum:** a `conventions.md` git-szekciója dönt. Ha a projekt Jira-prefixes konvenciót ír elő, a commit azzal kezdődik (pl. `OCTDCBS-18553: <üzenet>`) — de ez a konvenció **egyik esete**, nem a flow saját szabálya. A nagy flow `cycle-NN: <fázis-tag>` alakját itt **nem** használjuk: arra a teljes flow fázisai keresnek vissza.
2. **Cél megadása és interjú (grill = addig kérdezel, amíg minden tiszta):** A Felhasználó leírja, miről szól a ciklus (milyen funkciót, javítást vagy módosítást kell megvalósítani). Kérdezz addig, amíg minden szükséges információ a kezedben van a specifikáció megírásához — körönként legfeljebb 5 teljes kérdő mondattal, hatás szerinti sorrendben (hatókör, biztonság, viselkedés, technikai részlet), mindegyik mellett opciókkal és javaslattal (`ok` = a javaslat, `mind ok` = mind). Az apróságokra javasolt alapértéket írsz a `spec-plan.md` `## <sec:spec_assumptions>` része alá (`- [ ] FT-NN — <érték> — <indok>`), és egy kérdésben, tételesen kéred a jóváhagyásukat: a jóvá nem hagyott feltevés nyitott kérdés, a hallgatás nem jóváhagyás. A válasz miatt elavult mondatot cseréld ki, ne írj mellé. Brainstorm-átvételnél a belépő szekció szerint járj el (QF16).
   * **Flow-méret ellenőrzés (kötelező):** Az interjú alatt végig mérlegeld, hogy a feladat tényleg illik-e az egyszerűsített flow-ra (lásd a „Mikor ezt a flow-t…" szekciót). Ha túlnő rajta (nagyobb kódírás, több komponens, összetett tervezés), **állj meg és javasold a teljes alespec folyamatot** (`/as-add-cycles`), mielőtt belekezdenél a `spec-plan.md`-be.
3. **Ciklusszám (BQ2):** `python3 <platform-scripts-mappa>/cycle-open.py --next --json` — az elkezdett ciklusok (a helyi és a távoli ágak, a `specs/`, a roadmap lezárt címsorai) legnagyobb száma + 1; a tervezett roadmap-tételek mögé tolódnak (a `--create` írja).
4. **Névjavaslat:** A leírás és az interjú alapján javasolj nevet az új ciklusnak (kisbetűs, kötőjeles, pl. `add-health-check` vagy `fix-tls-handshake`), és vele a teljes mappanevet (pl. `cycle-03_quick-flow_add-health-check`). **A mappanév mindig a `cycle-NN_quick-flow_<cycle-name>` sémát kövesse (QF22):** a `quick-flow` tag alulvonások közé kerül, a ciklusszám és a név elválasztója marad a kötőjel — így a mappanévből (és a belőle képzett ágnévből) ránézésre látszik, hogy a ciklus az egyszerűsített úton készült, `plan.md`, analyze és doc-sync fázis nélkül. Az átnevezés előtt indult quick-flow ciklusok mappaneve marad, ami volt. **Hibajavító ciklusnál** (a bemenet egy `bugfix-01/bug-report.md`) a név `cycle-NN.M_bugfix_quick-flow_<cycle-name>` (futó ciklus nélkül `cycle-NN_bugfix_quick-flow_…`) — előbb a bugfix-tag, utána a flow-tag —, és a mappát, az ágat meg a roadmap-sort már az `as-report-bug` létrehozta: a 3–7. lépés kimarad, a `spec-plan.md` a hibajegyből indul (a reprodukáló teszt a javítás `[RED]`-je).
5. **Jóváhagyás és ág:** A Felhasználó jóváhagyja vagy módosítja a nevet; utána `python3 <platform-scripts-mappa>/cycle-open.py --create <név> --flow quick-flow --json` megnyitja az ágat és a mappát (No-VCS-ben csak a mappát; `exit 2` → a kimenet javaslatát és parancsát add tovább).
6. **Inicializálás:** A mappában (pl. `specs/cycle-03_quick-flow_add-health-check/`) kezdd el a `spec-plan.md`-t (1. fázis). A `spec-plan.md` megírásához kötelezően használd fel az interjú során gyűjtött teljes kontextust.
7. **Roadmap-bejegyzés (QF6):** ha a `specs/roadmap.md` **létezik**, vedd fel a ciklust egy sorral, a `--create` kimenetének `roadmap_insert_before` címsora elé (nélküle a végére), és ha tételek tolódtak (`renumbered`), a záró üzenet egy sorban kimondja:

   <!-- INCLUDE:lang/quick-flow.md#BS-roadmap-sor -->

   **Ha a `specs/roadmap.md` nem létezik, ne hozd létre** — a roadmap gazdája a `01-add-cycles`. Ilyenkor a záró üzenetben egy sorban mondd ki, hogy a ciklus nincs regisztrálva a roadmapben.

---

## 3. A Háromfázisú SDD Munkafolyamat

A fejlesztési ciklus szigorúan három egymást követő fázisra tagozódik. A fázisok között nincs átjárás előreugrással, és a fázishatárt a **commitolt státusz-mező** jelzi.

```mermaid
graph TD
    A[1. Fázis: spec-plan.md / Piszkozat] -->|Jóváhagyás → Task írásra kész + commit| B[2. Fázis: tasks.md / Piszkozat]
    B -->|Jóváhagyás → Implementálásra kész + commit| C[3. Fázis: Megvalósítás / implement]
    C -->|Tesztek zöldek + dokumentáció| D[tasks.md: Validálásra kész + záró commit + roadmap/drift → /as-validate-quick-flow → Kész]
    C -->|Sikertelen teszt: szelektoros újrafuttatás| C
    C -.->|Spec hiányos/téves: visszalépés + újra-jóváhagyás| A
```

### 1. Fázis: Specifikáció (`spec-plan.md`)
Ebben a fázisban tisztázzuk a követelményeket és rögzítjük a pontos technikai tervet.
*   **Lépés:** Hozz létre egy `spec-plan.md` fájlt az aktuális `cycle-NN_quick-flow_<cycle-name>` mappában, a fejlécében a státusz-mezővel (QF2):

    ```md
    # Cycle NN: <cím>

    **<field:f_status>:** `<status:draft>`
    **<field:f_version_step>:** _<csak a felhasználó által jóváhagyott `MAJOR`-nál: `major` (jel: szerződés-elem kivezetése, kompatibilitási verzió kivezetése, szerződés-változás régi verzió nélkül, destruktív séma-migráció — rákérdezel); különben a sor elmarad>_
    ```

    A `<status:draft>` a fázis végén, a **felhasználói jóváhagyás pillanatában** vált `<status:ready_for_tasks>`-ra — a státuszírás és a commit egyetlen, megszakíthatatlan lépéspár (lásd „Fázis-zárás").
*   **Ágens-támogatás (opcionális) — `as-researcher`:** Ha a feladat meglévő kódbázist érint, és nem nyilvánvaló, mely fájlokat kell módosítani vagy mely dokumentumokat kell frissíteni, indítsd el az `as-researcher` subagentet (read-only). Tömör listát ad vissza az érintett forrásfájlokról (`path:sor–sor`) és a frissítendő dokumentumokról — a fő ágens kontextusablakát kímélve. Tiszta zöldmezős scriptnél vagy egyszerű konfigurációnál ez kihagyható.
*   **Bemenet egy korábbi ciklusból (`spec-input-for-upcoming.md`):** ha a ciklusmappád `spec-input-from-prev.md`-jében (ha az `01` vette fel a ciklust) vagy az előző ciklus `spec-input-for-upcoming.md`-jében nyitott tétel áll, tételenként, egyesével kérdezz rá (**kivétel:** az a tétel, amelynek roadmap-mutatója egy **már felvett** ciklus `### <sec:roadmap_input_from_prev>` alszakaszában áll nyitva, azé a ciklusé — nem kérdezel rá, nem adod tovább, nyitva hagyod): **ebben a ciklusban valósítjuk meg?** Igen → a tétel a `spec-plan.md`-be épül, a forrásban `[x] … → beépítve: cycle-NN_quick-flow_<cycle-name>/spec-plan.md`; nem → a saját mappád `spec-input-for-upcoming.md`-jének végére másolod (a forrás megnevezésével), a forrásban `[x] … → továbbadva: …`, a régi roadmap-mutatót ugyanígy zárod, és újat fűzöl a saját fájlodra. A saját, a következő ciklusnak szóló részletes tételeidet is ide írod (a fájl végére, csak ha még nincs benne; a roadmapba egysoros mutató, a teljes flow szabálya szerint) — más ciklus mappájában csak a tétel lezárása megengedett.
*   **Tartalom:** 
    *   Részletes célkitűzés és működési logika.
    *   Változók, konfigurációs paraméterek, elnevezési sémák.
    *   **Megközelítés / technikai vázlat (a `plan.md`-t helyettesítő állványzat — kötelező):** Mielőtt a `tasks.md`-re lépnél, a `spec-plan.md`-ben rögzítsd a megvalósítás technikai HOGYAN-ját — ez adja a gyengébb/olcsóbb modellnek azt az állványzatot, amit a teljes flow-ban a külön `plan.md` biztosítana. Tartsd tömören (jellemzően 3-6 pont), és maradj szigorúan a spec scope-ján belül (ne tervezz olyat, ami a célból nem következik):
        *   **Érintett fájlok:** mely fájlok jönnek létre vagy módosulnak (relatív `path`), egy-egy szóban a szerepük.
        *   **Minden előfordulás számbavétele (csere/átnevezés esetén — kötelező):** ha a feladat egy visszatérő elem (változó, függvény, parancs, érték, minta) előállítását vagy alakját cseréli/nevezi át, előbb **keresd meg az ÖSSZES előfordulását** a kódban (pl. `grep -rn '<minta>'`), és sorold fel mindet a vázlatban. A módosítás scope-ja a teljes előfordulás-halmaz, **nem csak az a hely, amire a feladat ránézésre koncentrál** — egy gyengébb modell hajlamos csak a fókuszált helyet átírni, a többit némán meghagyni.
        *   **Kulcs-elemek:** a fontosabb függvények / interfészek / parancsok aláírása és paraméterei, konfigurációs kulcsok, adat- vagy névsémák — annyi részlettel, hogy az implementáció ne igényeljen újratervezést.
        *   **<sec:execution_order>:** a megvalósítás lépéseinek logikai sorrendje (mi mitől függ); erre ül majd rá a `tasks.md` bontása.
        *   **Fő hibakezelési / határeset-döntés:** a legfontosabb hibaág vagy él-eset és a rá adott válasz (pl. hiányzó konfig, sikertelen kapcsolat, üres bemenet); ha egy sikeres lépés után takarítás / feloldás hibázhat, a végeredmény is (megmarad-e a siker).
        *   Pszeudokód vagy rövid kódrészletek ott, ahol egy konkrét rész tisztázását ez indokolja.
        *   **Tripwire:** ha ez a vázlat önmagában külön, alapos tervezési review-kört kívánna (sok komponens, kockázatos refaktor, nem-triviális architektúra), az annak a jele, hogy a feladat túlnőtt ezen a flow-n → állj meg, és javasold a teljes alespec folyamatot (lásd a „Mikor ezt a flow-t…" szekciót).
    *   **🔴 Teszt-kategóriák — kötelező szekció a `spec-plan.md` végén (QF23):** `## <sec:test_categories>` + egy sor: `**<field:f_validation_categories>:** <kategóriák a `conventions.md` `## <sec:cv_test_execution>` szótárából> · **<field:f_dev_test_categories>:** <…>`. Az elsőt a záró `/as-validate-quick-flow` futtatja a projekt-szintű táblából (`run-tests.py --table-source conventions --only …`); a második (a dev-teszt kategóriái) csak akkor kell, ha a `conventions.md` deploy-szekciót ír elő, különben a mező elmarad. A *hogyan fut* a táblában marad, itt csak **kiválasztasz**. **Üresen nem hagyható**: ha tényleg nincs mit futtatni, írd ki, hogy `nincs` + fél mondat indok (a hallgatás megkülönböztethetetlenné tenné a „nincs mit tesztelni" és az „elfelejtette" esetet). A hiányát a validálás belépő kapuja megfogja.
    *   **🔴 Érintett leltár-tesztek — kötelező szekció a `spec-plan.md` végén (QF25):** ha létezik a teszt-leltár (`docs-generated/test-inventory/`), olvasd be kategóriánként az indexet (`<kategória>/<kategória>-inventory.md`), és jelöld ki a ciklus által érintett **meglévő** teszteket: `## <sec:qf_inventory_tests>` + egy tábla — `| TI | Tesztfájl | Miért érintett |`, soronként egy élő `TI-…` tétel (a ciklus azt a viselkedést változtatja, amit a teszt bizonyít, vagy a teszt a regresszió őre). **Minden kijelölt tétel kategóriája szerepeljen a `<field:f_validation_categories>` között** — a validálás így futtatja, és az eredménye a Testmo leltár-esetéhez kötődik. Ha nincs érintett leltár-teszt: `nincs` + fél mondat indok (üresen nem hagyható). A leltárba **nem írsz**: a ciklus új tesztjei (amelyek nincsenek a leltárban) a ciklus saját tesztjei maradnak — a lezáráskor a szűk doc-sync listázza őket, a Testmo-ban a `cycles/<ciklus>/automated` mappa esetei lesznek. Reprodukáló teszt itt (a hibajavító quick-flow-ban sem) nem kötelező. A belépő kapu (`validate-gate-check.py`) méri: a szekció megléte, a `TI-…` létezése, élő állapota és a kategóriája.
    *   **Kötelező Tesztelési Stratégia:** Részletes terv arra vonatkozóan, hogyan teszteljük az aktuálisan bevezetendő funkciókat. Ha a tesztelési mód nem egyértelmű, az Agent köteles kérdezni a felhasználótól és egyeztetni a tesztelési megközelítést. A stratégia **szabad szövegként** áll (ez a flow olcsó marad, nincs gépi futtatási tábla) — de az alábbi hat pont **nem hagyható el**.
        *   **🔴 <field:f_target_env> — kötelező mező (QT1 · EV1).** A tesztstratégia **első sora** mondja ki, MELY környezetre szól a ciklus: `**<field:f_target_env>:** lokális` / `remote` / `lokális + remote`. Egy zöld teszt önmagában nem bizonyítja, HOL volt zöld — pontosan ez a flow (konfiguráció, üzemeltetés, script) van ennek a legjobban kitéve.
        *   **🔴 Nem lokális cél esetén három megkötés (QT1 · EV3/EV5):** (a) a **cél-host literálisan szerepeljen a parancsban** — egy npm-script neve vagy egy configfájlba rejtett cím **nem elég**, mert a naplóból nem derül ki, hova ment a hívás; (b) a teszt-lépés előtt álljon egy **elérhetőségi probe ugyanarra a hostra** (pl. `curl -sf https://<host>/health`), hogy egy hálózati hiba ne teszthibaként jelenjen meg; (c) `localhost` és `127.0.0.1` alak a parancsban **nem használható** — kivéve, ha a lokálisnak látszó cím egy **deklarált port-forward** mögött van, és ezt a `spec-plan.md` kimondja (mi forwardol, melyik klaszter-erőforrásra).
        *   **🔴 Hatókör-címke minden teszt-lépésen (QT2) — `[local]` vagy `[remote]`.** Ez **nyelvfüggetlen literál**, mint a teljes flow-ban (EV8): joinolható marad, és a mappanevek a keretben mindig angolul állnak. `remote` minden olyan lépés, amely akár EGYETLEN olyan komponenst is megszólít, ami nem a lokális gépen fut — a saját gépen futó konténer még `local`, egy `oc port-forward` mögötti `127.0.0.1:8080` viszont `remote`. Kivétel: a helyi gépről, helyi CLI-vel (`glab`, `kubectl get`) indított, csak olvasó kézi lépés (`[CHECK]`, REST-napló nélkül) távoli rendszer ellen is `local` — a címke azt mondja, hol fut a teszt. Címke nélküli lépés alapértéke `local`. Kapu ezt itt nem méri; az érték az, hogy a **szándék kimondva** legyen, és a remote-teszt hiánya **hiányként** kiolvasható legyen. Ha a címkét a teszt-keretrendszernek ismernie kell (pytest marker, közös REST-naplózó fixture), és a repóban még nincs, a létrehozása a technikai vázlat egy pontja — nem modul-lokális másolat.
        *   **🔴 Minden teszt-lépés kimondja, mit ellenőriz és miért (QT3 · TD7).** Egy **állítás**-mondat, a `spec-plan.md` cél- vagy DoD-pontjára hivatkozva — nem a lépés címének megismétlése („a health check tesztelése"). Enélkül bukásnál nem eldönthető, hogy a kód rossz-e vagy a teszt, és a legkönnyebb zöldítő út lesz a nyerő. Ha nem tudod egy mondatban megmondani, mit ellenőriz a lépés, a lépés **nincs megtervezve**. Kalibrációs minta:

            ```md
            #### T-02 [remote] — A megújított tanúsítvány kiszolgálása
            **<field:f_what_it_checks>:** a route a megújítás után az ÚJ tanúsítványt szolgálja ki (a `notAfter` a mai dátumnál későbbi), tehát a `deploy.sh` tényleg kicserélte a secretet — nem csak létrehozott egy másodikat (Cél 2. pont).
            **Előfeltétel (probe):** `curl -sf -o /dev/null https://api.apps.ocp-test.example.com/health`
            **Parancs:** `echo | openssl s_client -connect api.apps.ocp-test.example.com:443 | openssl x509 -noout -enddate`
            **Elvárt:** `notAfter=` a mai dátum + 90 nap, ±1 nap.
            ```

            _A mintát a **sűrűségéért** másold, ne a témájáért (TD5): egy állítás, egy probe, egy futtatható parancs, egy eldönthető elvárt eredmény._
        *   **🔴 Vacuous teszt nem teszt (QT4 · TB1).** `assert True`, üres tesztfüggvény-törzs, `assert x == x`, vagy csak a fájl/erőforrás **létezését** ellenőrző váz: ezek a hibás implementáción is zöldek. Minden teszt-lépésnek legyen olyan állítása, ami a hibás implementáción **elbukna**. _(A teljes flow `test-substance-check.py` kapuja itt nem fut — a mérce ugyanaz, csak a betartatás a tiéd.)_
        *   **🔴 A `skipped` nem bizonyíték (QT5 · SK1).** Egy `pytest.skip` / `test.skip` / feltételes korai kilépés úton záruló teszt **semmit nem igazol**. Ha egy tervezett teszt skippel, a ciklus lezárása **előtt** mondd ki a Felhasználónak: melyik teszt, miért skippelt, és mi maradt így bizonyítatlanul. Skippelt teszt **nem számolható zöldnek**.
        *   **Visszatérő teszt-elvárások (TC1) — csak olvasás:** ha létezik `specs/test-conventions.md` (a teljes flow `08-doc-sync` fázisa tartja karban), olvasd be, és a ciklushoz szükséges tételeket **önhordóan emeld be ide** — a hozzájuk tartozó recept-adatokkal együtt (URL-ek, portok, namespace/pod, teszt-userek és jelszavaik, paraméterek, példa `curl` hívások, build/deploy parancsok, előfeltételek és sorrend). Puszta hivatkozás nem elég, placeholder nem használható: ebben a flow-ban a `spec-plan.md` az egyetlen végrehajtási igazság. Jelöld a provenance-t (`_(forrás: test-conventions.md R03)_`).
        *   **A fájlt a három fázisban NEM írod.** A `test-conventions.md`-be a validálás PASS-ága utáni szűk doc-sync egyetlen kérdése (QD6) után kerülhet tétel. Ha elavult vagy hiányos adatot találsz benne, **kérdezz rá a Felhasználónál**, a helyes adatot a `spec-plan.md`-be írd, és jelezd, hogy a regiszter frissítése a teljes flow doc-sync fázisában (vagy kézzel) elvégzendő. Ha a fájl nem létezik, ne hozd létre.
        *   **`<status:scope_shared_remote>` hatókörű recept** (a regiszter így jelöli, pl. megosztott dev klaszter pod-restart, image-push): a beemelés előtt **kötelezően egyeztesd a Felhasználóval** — lásd a lenti „Valós (nem-mock) tesztkörnyezet" pontot.
    *   **Valós (nem-mock) tesztkörnyezet — egyeztetés és takarítási terv (kötelező):** Ha a teszt **nem mock/izolált környezetben** fut, hanem **valódi, megosztott vagy külső rendszeren** hoz létre erőforrást (pl. OpenShift/Kubernetes namespace, pod, deployment, route, secret; adatbázis-rekord; cloud-erőforrás; külső szerverkomponens), akkor: Ha a tesztelés tisztán mock/lokális (nem nyúl valós, megosztott rendszerhez), ez a pont kihagyható.
        *   **Az erőforrás-létrehozás körülményeit előzetesen egyeztetni kell a Felhasználóval:** hol (melyik cluster/namespace/környezet), milyen néven, milyen jogosultsággal jönnek létre az erőforrások, és van-e ütközés- vagy mellékhatás-kockázat meglévő elemekkel.
        *   **A teszt utáni takarítást (cleanup) külön meg kell beszélni a Felhasználóval**, és a `spec-plan.md`-nek a végén **tételesen tartalmaznia kell, pontosan mit fog letörölni és mit fog meghagyni** a tesztfutás után. Csak az aktuális tesztfutás által létrehozott elemek törölhetők; meglévő vagy megosztott erőforrást tilos érinteni (lásd „Takarítási biztonság" a Best Practice szekcióban).
    *   A `README.md` frissítésének terve.
*   **Konzisztencia-ellenőrzés (kötelező, a fázis végén):** Mielőtt a `spec-plan.md`-t a Felhasználó elé adnád jóváhagyásra, **nézd át az egész dokumentumot, és ellenőrizd a visszatérő értékek konzisztenciáját**: elérési utak/útvonalak, szerver-/hostnevek, felhasználónevek, port-számok, adatbázis-/erőforrásnevek, környezeti változók, fájlnevek stb. — ugyanaz az érték szerepeljen mindenhol, ahol ugyanarra a dologra hivatkozol. Ha valahol **gyanúsan eltér** egy érték (pl. két helyen más-más usernév vagy hostnév, elgépelésnek tűnő különbség), **ne javítsd csendben**: hívd fel rá a Felhasználó figyelmét, jelezd hol és mire tér el, és kérdezz rá a helyes értékre.
*   **RP1 útvonal-kapu (kötelező, a konzisztencia-ellenőrzés után):** futtasd a `--paths-only` hívást a ciklus mappájára (lásd az „Útvonal-formátum" blokkot). Nem `0` kilépő kód → javítsd a talált útvonalakat (vagy a `VS1` mezőt), és futtasd újra; a fázis kapu-`PASS` nélkül nem záródik.
*   **A telepítés kipróbálása (a `--paths-only` után):** `python3 <platform-scripts-mappa>/run-tests.py --deploy-affected <a ciklus mappája>` — a `DEPLOY-AFFECTED:` sort olvasd, ne a kilépő kódot. `yes` → kérdezd meg a Felhasználót, kontextussal (mi változik a telepítésben, a validálás próba-telepítést / `package-smoke`-ot és — ha a projekt kéri — dev deployt futtatna; PR-es úton a PR köre a CI-ben akkor is próba-telepít), **az `igen` ajánlásával**, és a választ a `spec-plan.md`-be írd: `**<field:f_deploy_trial>:** igen | nem — <indok; `nem`-nél a maradék kockázat>`. `no` → nincs mező (a hiányzó mező = `igen`).
*   **Szabály (Kritikus):**
    *   Ebben a fázisban semmilyen projektfájlt (kód, meglévő dokumentáció) ne módosíts.
    *   **⛔ ÁLLJ MEG a fázis végén.** A 2. fázist (a `tasks.md`-t) **csak akkor kezdd el, ha a Felhasználó kifejezetten (explicit módon) jóváhagyta** a `spec-plan.md`-t. Jóváhagyás nélkül ne lépj tovább.
    *   **Fázis-zárás (státusz + commit, egyetlen lépéspár):** a jóváhagyás elhangzása után azonnal, még a 2. fázis megkezdése előtt (a) írd át a `spec-plan.md` `<field:f_status>` mezőjét `<status:ready_for_tasks>`-ra, majd (b) egy hívás: `python3 <platform-scripts-mappa>/phase-commit.py --phase quick-flow-1 --cycle specs/cycle-NN_quick-flow_<cycle-name> --message "<a conventions.md szerinti üzenet>"` — az írási határ, a commit és az önellenőrzés a scripté; `exit 1` (`OUTSIDE`) → a listázott fájlokról egyenként kérdezd meg a Felhasználót (az övé → `--keep <fájl>`; a tiéd → visszaállítás az `Alap:` sorra), és hívd újra. A kettő között ne kérdezz, ne várj. A válaszodban írd ki a commit azonosítóját; külön engedélyt ne kérj rá. No-VCS ágon a commit kimarad, a státuszírás nem. <!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->
    *   **Fázishatár (PE1):** a fázis a commit azonosítójának kiírásával **véget ér**. Ugyanabban a körben a `tasks.md`-t **létre sem hozod** — sem „csak előkészítésként". Ha mégis megtetted, töröld a keletkezett fájlt, és jelezd a Felhasználónak — a `quick-flow-1` hívás ezen `exit 1`-gyel meg is áll: törlés után hívd újra.

### 2. Fázis: Feladatlista (`tasks.md`)
A jóváhagyott specifikáció alapján elkészítjük a lépésről lépésre követhető feladatlistát.
*   **Belépő fázis-kapu (QF4):** olvasd be a `spec-plan.md` fejlécének `<field:f_status>` mezőjét (egy még az átnevezés előtt indult ciklusban a fájl neve `spec.md` — akkor azt olvasd, és menet közben ne nevezd át). Ha az értéke **nem** `<status:ready_for_tasks>`, **STOP** — a spec nincs jóváhagyva (vagy a jóváhagyás nem lett commitolva). Ne a beszélgetés emlékére hagyatkozz: `/clear` vagy megszakadás után a státusz-mező az egyetlen, ami túléli.
*   **Lépés:** Hozz létre egy `tasks.md` fájlt az aktuális `cycle-NN_quick-flow_<cycle-name>` mappában, `**<field:f_status>:** <status:draft>` fejléccel.
*   **Tartalom:**
    *   **A „Megközelítés / technikai vázlat" a kiindulópont:** a task-bontás a `spec-plan.md`-ben rögzített technikai vázlatra (érintett fájlok, kulcs-elemek, végrehajtási sorrend) épüljön — a lépések sorrendje kövesse a vázlat végrehajtási sorrendjét. Ha bontás közben a vázlat hiányosnak vagy tévesnek bizonyul, az **spec-hiány**: lépj vissza az 1. fázisba és egészítsd ki (újra-jóváhagyással), ne a `tasks.md`-ben pótold csendben.
    *   Pipálható feladatlista (Markdown checkboxok: `- [ ]`).
    *   **A Tesztelés helye a sorrendben:** A tesztelési lépéseket (a specifikált tesztelési stratégia alapján) explicit fel kell venni a `tasks.md` listájába, mégpedig a dokumentáció frissítése (pl. `README.md` szerkesztés) **elé**.
    *   **A teszt-lépések alakja (QT1–QT3, QT6):** minden teszt-lépés fejléce viseli a `[local]` / `[remote]` címkét, alatta ott az **állítás** (mit ellenőriz és miért, melyik cél-/DoD-pontra), a **probe** (nem lokális célnál), a **szelektoros parancs** és az **elvárt eredmény** — ugyanabban a négyesben, amit a `spec-plan.md` kalibrációs mintája mutat. Placeholder-host és configfájlba rejtett cím itt sem használható.
    *   **A tesztek logikus sorrendje (kötelező):** A `tasks.md` megírása után **ellenőrizd a tesztelési lépések logikai sorrendjét**, hogy minden lépés előfeltétele korábban már teljesüljön. Egy erőforrás (pl. fájl, adatbázis-rekord, deployment, szolgáltatás, hálózati kapcsolat) **meglétét vagy állapotát csak azután ellenőrizd, hogy egy korábbi lépés azt már létrehozta / beállította**; takarítás (cleanup) utáni „már nem létezik" jellegű ellenőrzés pedig a törlés után álljon. Ha a sorrend nem állja meg a helyét (utólag hivatkozol valamire, ami még nem jött létre), rendezd át a lépéseket, mielőtt a Felhasználó elé adnád.
    *   **A regressziós összefutás külön, UTOLSÓ lépés (QT6):** a teljes teszt-készlet egyszeri lefuttatása a lista **végén** áll, önálló lépésként — nem helyettesíti a lépésenkénti, szelektoros futtatást.
    *   Lépésekre bontott feladatok a fájlok létrehozására, szerkesztésére, a tesztelés lefolytatására, valamint a dokumentációk frissítésére.
*   **Ágens-támogatás (opcionális) — `as-analyzer`:** Ha a `spec-plan.md` és a `tasks.md` viszonya bonyolultabb (több követelmény, könnyen kicsúszó lefedettség), egy könnyű konzisztencia-ellenőrzéshez indítható az `as-analyzer` subagent (read-only). A helyettesítéseket a 4. szekció adja meg tételesen. Kis, egyértelmű task-listánál fölösleges — ne erőltesd.
*   **Konzisztencia-ellenőrzés (kötelező, a fázis végén):** A `tasks.md` elkészülte után **ellenőrizd a visszatérő értékek konzisztenciáját a `tasks.md`-n belül ÉS a `spec-plan.md`-vel összevetve**: elérési utak/útvonalak, szerver-/hostnevek, felhasználónevek, port-számok, adatbázis-/erőforrásnevek, környezeti változók, fájlnevek, parancsok stb. Ugyanaz az érték szerepeljen mindenhol, és egyezzen a `spec-plan.md`-ben rögzítettel. Ha valahol **gyanúsan eltér** egy érték (a két dokumentum között vagy a `tasks.md`-n belül), **ne javítsd csendben**: hívd fel rá a Felhasználó figyelmét, jelezd hol és mire tér el, és kérdezz rá a helyes értékre.
*   **RP1 útvonal-kapu (kötelező):** futtasd újra a `--paths-only` hívást — most már a `spec-plan.md` + `tasks.md` párra fut.
*   **Szabály (Kritikus):**
    *   A `tasks.md`-t ne kezdd el a `spec-plan.md` jóváhagyása (és a státusz commitolása) előtt.
    *   A 3. fázisra (implementáció) csak akkor lépj, ha a `spec-plan.md` és a `tasks.md` **teljesen koherens**, és nincs nyitott kérdés közted és a Felhasználó között.
    *   **⛔ ÁLLJ MEG a fázis végén.** Az implementációt (3. fázis) **csak a `tasks.md` explicit felhasználói jóváhagyása után** kezdd el. Jóváhagyás nélkül ne lépj tovább.
    *   **Fázis-zárás (státusz + commit, egyetlen lépéspár):** a jóváhagyás után azonnal (a) írd át a `tasks.md` státuszát `<status:ready_for_implement>`-re, majd (b) `phase-commit.py --phase quick-flow-2 --cycle specs/cycle-NN_quick-flow_<cycle-name> --message "<a conventions.md szerinti üzenet>"` — ugyanúgy, mint az 1. fázisnál. Külön engedélyt ne kérj rá. No-VCS ágon a commit kimarad.
    *   **Fázishatár (PE1):** a commit után ugyanabban a körben **nem kezded el** az implementációt — sem kódot nem írsz, sem előkészítést nem végzel.

### 3. Fázis: Megvalósítás (Implementáció)
Ebben a fázisban történik a tényleges kódolás a feladatlista alapján.
*   **Belépő fázis-kapu (QF4):** olvasd be a `tasks.md` `<field:f_status>` mezőjét. Ha az értéke **nem** `<status:ready_for_implement>`, **STOP** — a feladatlista nincs jóváhagyva.
*   **A `tasks.md` az egyetlen forrás:** kizárólag a `tasks.md` szerint dolgozz. Ne térj el tőle, és ne hagyj ki lépést.
*   **Valós idejű pipálás:** ahogy egy feladatsorral végeztél, **azonnal pipáld ki (`- [x]`)** a `tasks.md`-ben, még a következő feladat előtt.
*   **Visszamenőleges pipálás:** ha egy korábbi lépés pipálása megszakadt vagy kimaradt, pótold azonnal.
*   **Egy futásban, megszakítás nélkül (IM1):** a task lista feldolgozása **egy** futás. Egy task kipipálása **nem** fázis-vég — lásd a „Megállási szabályok" szekciót.
*   **Teljes körű csere ellenőrzése (leftover-sweep) — kötelező csere/átnevezés után:** ha egy visszatérő elemet cseréltél vagy neveztél át, a végén **keress rá újra a RÉGI alakra** (pl. `grep -rn '<régi minta>'`), és győződj meg róla, hogy nem maradt elárvult előfordulás. Erre **ne a tesztekre hagyatkozz**: egy nem-fedett kódág (pl. ritkán futó elágazás) zölden átengedi a kihagyott helyet — a grep-alapú ellenőrzés determinisztikus és független a tesztlefedettségtől.
*   **🔴 Egy futtatás = egy azonosítható teszt (QT6 · CK1/TX1):** minden teszt-lépés **azonosíthatóan, szelektorral** fut (pl. `pytest tests/test_cert.py::test_renewed_cert_served`, `npm test -- -t "<teszt neve>"`), **egy lépés = egy futás**. Ne futtass gyűjtő köröket a lépések helyett: egy összevont futásból sem a lefutás ténye, sem a bukás helye nem azonosítható vissza, és a hiányzó teszt is zöldnek látszik.
*   **Sikertelen teszt kezelése (QT6):** ha egy teszt elbukik, lépj vissza az implementációs lépésekhez, javíts, majd **futtasd újra ugyanazt a lépést a saját szelektorával** — így a bukás és a javulás is visszakereshető marad. A **regressziós összefutás** a lista utolsó lépéseként fut le, egyszer, a lépésenkénti futtatások **után** (nem helyettük).
*   **Skippelt teszt (QT5 · SK1):** ha egy tervezett teszt `skipped` állapotban zárult, azt **ne** számold zöldnek: a lezárás előtt mondd ki a Felhasználónak, melyik teszt, miért, és mi maradt bizonyítatlanul.
*   **Beragadás / végtelen kör felismerése (kör-megszakító):** ha azon kapod magad, hogy **ugyanaz a teszt vagy hiba 2-3 javítási kör után is változatlanul bukik**, vagy **ugyanazt a lépést / parancsot / javítást ismételgeted érdemi előrelépés nélkül** (ugyanaz a hibaüzenet, körkörös ok-okozat), akkor **ismerd fel, hogy beragadtál, és NE próbálkozz tovább vakon**. Ehelyett:
    1. **Állj meg** (ne égess több kört ugyanazon).
    2. Foglald össze röviden a Felhasználónak: **mit próbáltál** (a próbálkozások és kimenetük), **mi a pontos hibaüzenet**, és **mik a hipotéziseid** az okról.
    3. **Tegyél fel célzott, előremozdító pontosító kérdéseket** — olyanokat, amelyek konkrét válasza ténylegesen kiszabadítja a futtatást (pl. hiányzó jogosultság/credential, helyes endpoint vagy erőforrásnév, környezeti előfeltétel, elvárt viselkedés egy határesetben). Kerüld az általános „mit tegyek?" kérdést; kérj **döntésre vagy adatra** lebontott információt.
    4. **⛔ Várd meg a Felhasználó válaszát**, és csak az új információ birtokában folytasd. Ha a beragadás oka a spec hiányossága, lépj a „Fázis-visszalépés (spec-hiba esetén)" szerint vissza az 1. fázisba.
*   **Fázis-visszalépés (spec-hiba esetén):** ha menet közben kiderül, hogy a `spec-plan.md` hiányos vagy téves, **tilos csendben eltérned** tőle. Ehelyett:
    1. Állj meg.
    2. Lépj vissza az 1. fázisba, és frissítsd a `spec-plan.md`-t (és ha kell, a `tasks.md`-t) — a `spec-plan.md` státusza ilyenkor visszaáll `<status:draft>`-ra.
    3. **⛔ Kérd be újra a Felhasználó explicit jóváhagyását**, és csak utána folytasd a kódolást (a státusz újra `<status:ready_for_tasks>`).
    *   Előreugrani továbbra sem szabad; visszalépni a spec pontosításáért viszont kötelező, ha a terv és a valóság elválik.
*   **🔴 Kötelező validálás — `/as-validate-quick-flow`:** a záró commit után a ciklust egy külön skill validálja, ugyanazzal a körrel és javító hurokkal, mint a teljes flow `07`-e (review a `spec-plan.md`-hez mérve, a `validate_scan` pluginjai, a `<field:f_validation_categories>` tesztjei, legfeljebb három javítási kísérlet), DoD-kapu és tesztátnézés nélkül; a `tasks.md` `<status:done>` státuszát a PASS-a írja, megálláskor hibaleírást hagy, amely nyitott bemenetként jön vissza ide. A záró commit és a záró üzeneted egy hívás: `phase-commit.py --phase quick-flow-impl --cycle <a ciklus mappája> --message "<a conventions.md szerinti üzenet>"` (az új fájlokat `--add <fájl>`-lal) — a kimenetét szó szerint add tovább (ha nem futtatható: a commit, <doc-link:`/as-validate-quick-flow`|skills-and-agents#as-validate-quick-flow>, `/clear`, majd `/as-validate-quick-flow input: @<a ciklus mappája>`).
*   **A dokumentáció — a szűk doc-sync (QD1–QD8):** a generált dokumentációt (`docs-generated/`) **nem** halasztod a következő teljes ciklusra, és a három fázisban sem írod: a `/as-validate-quick-flow` PASS-ága frissíti a lezáró commit előtt (az érintett fájlok gépies szabállyal, `design-drift.md`, mappa-index, a ciklus saját tesztjeinek listája, egy kérdés a `test-conventions.md`-ről, a kapuk és az `after_doc_sync` pont). A teszt-leltárba a quick-flow **semmit nem visz**. A 3. fázisban csak a kézi dokumentációt (pl. `README.md`) frissíted.
*   **Befejezési feltétel / Ciklus Lezárása:** Az implementáció és a teljes ciklus **kizárólag akkor tekinthető késznek és lezártnak**, ha:
    1. A meghatározott tesztek hiba nélkül lefutottak — lépésenként, szelektorral, plusz a záró regressziós futás; a skippelt tesztek kimondva.
    2. A kapcsolódó kézi dokumentáció (pl. `README.md`) frissítésre került; a generált dokumentációt a validálás PASS-ága frissíti (szűk doc-sync).
    3. Az elért eredményeket a Felhasználóval ellenőriztük és egyeztettük.
    4. **A `tasks.md` státusza `<status:ready_for_validate>`, a ciklust lezáró commit elkészült, és utána az `/as-validate-quick-flow` PASS-ra zárt** (ez írja a `<status:done>`-t) — a commit üzenete a `conventions.md` git-konvenciója szerint. Ha a `specs/roadmap.md` létezik, a ciklus sora is lezárt állapotot kap (QF6); ha nem létezik, ezt egy sorban jelezd.
    5. **⛔ A merge-ág is lefutott (QF24).** Ennek a flow-nak a hatóköre a saját dokumentumai frissítéséig tart — **utána KÖTELEZŐ** a `conventions.md` `## <sec:cv_review_and_merge>` szekciója szerinti ág: `PR submission: no` → `/as-merge-deploy-test`, `yes` → `/as-create-pr` → `/as-merge`. Belépő kapuként ott a `tasks.md` státusza áll a hiányzó `plan.md` helyett (a `QF8` kétbelépős mintája). No-VCS projektben az egész ág kimarad — a verziót ilyenkor a 4. pont roadmap-lezárása **előtt** a `version-bump.py specs/<ciklus-mappa> --no-vcs` lépteti.

---

## 4. Felhasznált specialista ágensek

Az egyszerűsített flow **két** specialista ágenst ismer, mindkettőt **opcionálisan** (az `as-reviewer` és a javító ágensek a záró validálásé) — kis feladatnál a fő ágens subagent nélkül is elvégzi a munkát, és **gyengébb/olcsóbb modellel bátran hagyd ki mindkettőt** (magának a vezénylésnek is van hibakockázata). A tábla harmadik oszlopa a **kontraktus-helyettesítés (QF18)**: az agent-promptok törzse a teljes flow-hoz készült és változatlan, ezért a hívásodban **mondd ki explicit**, mi kerül a hiányzó bemenetek helyére és hova íródik a kimenet — különben az ágens nem létező fájlokat keres. **Ha a platform nem ismeri az ágens nevét**, a promptját ne írd meg, ne foglald össze és ne definiáld magad, átvételt se ajánlj: állj meg, és mondd: <!-- INCLUDE:lang/subagent-missing.md#hianyzo-subagent -->

| Ágens (fázis) | Mikor érdemes | Mit mondj a hiányzó bemenet helyett (QF18) |
|---|---|---|
| `as-researcher` (1. fázis, read-only) | meglévő kódbázis módosításakor, ha nem nyilvánvaló az érintett fájlkör; érintett forrásfájlokat (`path:sor–sor`) és frissítendő dokumentumokat ad | semmit — Mód B (ad-hoc kutatási kérdés), **változatlan használat** |
| `as-analyzer` (2. fázis, read-only) | több követelményes, könnyen kicsúszó task-listánál; `spec-plan.md` ↔ `tasks.md` konzisztencia-diagnózist ad (lefedettségi rés, kétértelműség, alulspecifikáció) | hatókör-paramétert **nem** adsz (a prompt dokumentált degradációs ága mind az öt kategóriát viszi), szelet-fájl nincs; a bemenet a `spec-plan.md` + `tasks.md` **pár** — a `plan.md`-re hivatkozó bemeneti pontja **üres**, a helyét a `spec-plan.md` technikai vázlata veszi át, és lefedettségi blokk sincs; a tételek három szintje közül a `<status:must_fix>`-et kérdés nélkül javítod (ha csak ilyen van, nincs kérdés: a javítás azonnal indul), a `<status:suggested>` és a `<status:nice_to_have>` tételről a felhasználót kérdezed |

**Amit ez a flow NEM használ:** a `spec`/`plan`/`as-tasks-fixer`-t és az `as-doc-sync-planner`-t — ezek a teljes flow elemző hurkának (05) és a `docs-generated/` szinkronjának (08) belépői; a három fázisban nincs automatizált hurok (inline javítasz; a validálás hurkát, benne az `as-implement-fixer`-t és az `as-review-fixer`-t, a záró `/as-validate-quick-flow` vezényli), és a generált dokumentációt nem a planner, hanem a validálás PASS-ágának szűk doc-syncje frissíti, gépies érintettségi szabállyal (QD1–QD8). Az `as-plan-fixer` ráadásul `plan.md`-t feltételez, ami itt nem létezik. Ha ezek valóban indokolttá válnának, az a **teljes alespec folyamatra váltás** jele (lásd a „Mikor ezt a flow-t…" szekciót).

---

## 5. Megállási szabályok — és a kimondott ellenpár (IM1)

**Ez a flow az alábbi esetekben áll meg, és CSAK ezekben:**

| Eset | Hol | Mit tegyél |
|---|---|---|
| ⛔ Fázis-kapu | az 1. és a 2. fázis végén | várd meg a Felhasználó explicit jóváhagyását; utána státusz + commit |
| Belépő státusz-kapu (QF4) | a 2. és a 3. fázis elején | ha a bejövő státusz nem a várt, STOP és jelezd |
| Túlnövés (tripwire) | bárhol | javasold a teljes alespec folyamatot, és állj meg |
| Beragadás (kör-megszakító) | 3. fázis | célzott, előremozdító kérdések, majd várd meg a választ |
| Spec-hiba | 3. fázis | vissza az 1. fázisba, `spec-plan.md` javítása, újra-jóváhagyás |
| Gyanús érték-eltérés | konzisztencia-ellenőrzés | kérdezd meg a helyes értéket, ne javítsd csendben |
| Valós, megosztott erőforrás létrehozása / takarítása | tesztstratégia | előzetes egyeztetés a Felhasználóval |
| RP1 kapu-bukás | fázis-zárás előtt | javítsd az útvonalakat és futtasd újra |
| Skippelt vagy bizonyítatlan teszt | lezárás előtt | mondd ki, ne számold zöldnek |

**A kimondott ellenpár (IM1) — ezeken KÍVÜL nincs megállás.** A 3. fázis a task listát **egy futásban** dolgozza fel:

*   Egy task kipipálása **nem** fázis-vég, és nem ok arra, hogy visszaadd a vezérlést.
*   **Taskonkénti felhasználói riport, per-task „elkészültem, folytathatom?" kérdés és per-task összefoglaló nem kerülhet a hurokba.**
*   Ha a következő task végrehajtható, **hajtsd végre** — engedélyt csak a fenti táblázat eseteire kérsz.
*   A 3. fázis a `tasks.md` **utolsó pipájáig** fut; a köztes állapotot nem jelented, a záró üzenet foglalja össze a kört.
*   Ez a szabály **gyenge/olcsó modellen a leggyakoribb hibamód** ellen véd: a taskonkénti visszakérdezés a flow-t egy ülésből tízzé darabolja, és minden darab újra elveszíti a kontextust.

---

## 6. Segédparancsok, amelyek ezt a flow-t is ismerik

`/as-cycle-status` — a `spec-plan.md` + `tasks.md` státusz-mezőiből mondja meg, hol tart a ciklus. · `/as-manual-test-plan` — **ebből a flow-ból is fut (QF8):** `plan.md` híján a `tasks.md` státuszát nézi, és a `spec-plan.md` technikai vázlatából + tesztstratégiájából szereli össze a kézi tesztervet. · `/as-run-tests` — cikluson kívüli teszt-futtatás kategóriánként (KT4) a `conventions.md` `## <sec:cv_test_execution>` táblájából, a `test-runs/` fába; `plan.md` nem kell hozzá, hasznos a záró regressziós futáshoz, de az eredménye **nem** ciklus-bizonyíték. · `/as-export-doc` — a ciklus dokumentumainak exportja, flow-független. · `/as-brainstorm` — a ciklus **előtti** ötletelés; a desztillátumát a belépő szekció szerint veszed át (QF16).

---

## 7. Best Practice & Tapasztalatok (Lessons Learned)

1.  **Szintaxis-ellenőrzés:** Bármilyen scriptmódosítás után mindig fusson le a szintaktikai teszt (pl. `bash -n script.sh`), mielőtt a logikai tesztek elkezdődnek.
2.  **Kezelt hibák:** Ha külső erőforráshoz (pl. adatbázis) kapcsolódik a kód, a kapcsolódási hibák mindig legyenek egyedileg lekezelve, és a hibaüzenet mutasson a konfigurációs állományra.
3.  **Környezeti izoláció:** A dinamikus port-forwarding vagy egyéb alacsony szintű hálózati beállítások paramétereit mindig a konfigurációs fájlokból (pl. `include/config.sh`) olvassa a kód, soha ne legyenek beégetve. _(A dokumentációban az útvonalak relatívak — lásd az „Útvonal-formátum" blokkot; a termék scriptek belső működésében a `cd` viszont megengedett.)_
4.  **Takarítási biztonság:** A tesztelés során (különösen a tesztek végén végzett takarítás/cleanup folyamatban) szigorúan tilos olyan állományok, könyvtárak vagy külső szerverkomponensek törlése, amelyeket nem maga az aktuális tesztfutás hozott létre. Mindig ügyelni kell arra, hogy a takarítási logika pontosan célzott legyen, és ne érintsen létező projektelemeket vagy megosztott erőforrásokat.
5.  **Infrastruktúra-specifikus defaultok ellenőrzése:** Ha egy script vagy konfiguráció dinamikusan (pl. környezet- vagy névtér-változók összefűzésével) generál hálózati elérési utakat, hostneveket vagy URL-eket, a specifikáció során kötelező ellenőrizni, hogy a generált alapértelmezett értékek működőképesek-e a célkörnyezet tényleges routing- és DNS-struktúrájában. Sose feltételezzük, hogy a legegyszerűbb névadási kombináció automatikusan helyes; ha a hálózati infrastruktúra megköveteli, a generálási logikának támogatnia kell a név-specifikus eltéréseket (pl. prefixelés, központi gyűjtődomainek használata).
