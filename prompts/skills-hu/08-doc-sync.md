---
phase: 08
name: as-doc-sync
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md státusz: <status:done>"
  - "specs/cycle-NN-<name>/plan.md státusz: <status:done>"
  - "specs/cycle-NN-<name>/spec.md státusz: <status:done>"
output:
  - "docs-generated/ konzisztens állapota (system-overview.md, architecture.md, CHANGELOG.md, design-drift.md, README.md mappa-index + a mappa többi fájlja)"
  - "docs-generated/test-inventory/ — a projekt teszt-leltára: milyen tesztek léteznek és mit bizonyítanak, kategóriánként egy mappa, tételenként egy fájl (LD1)"
  - "specs/test-conventions.md — a visszatérő teszt-elvárások és a hozzájuk tartozó receptek élő regisztere (TC1)"
  - "Érintett komponens README-k frissítve"
  - "specs/cycle-NN-<name>/doc-sync-plan.md (a végrehajtás és a folytatás horgonya)"
  - "specs/cycle-NN-<name>/doc-sync-questions.md (ha merül fel döntési pont / kapu-bukás)"
prev: as-validate
next: as-merge-deploy-test
subagents:
  - "agents/as-doc-sync-planner.md"
shared:
  - "shared/targeted-reading.md"
  - "shared/drift.md"
  - "shared/subagent-missing.md"
  - "shared/questions.md"
  - "shared/list-format.md"
---
# 08 — Dokumentáció szinkron (doc-sync)
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

<!-- INCLUDE:shared/drift.md#drift-gate -->

---

Spec driven development-ben fejlesztünk szoftvert. A fejlesztés ciklusokra van bontva. Minden ciklus egy önállóan lefejleszthető, önállóan tesztelhető részegysége a teljes implementációnak.

Ez a folyamat **8. fázisa (0–9)**: 0-init · 1-ciklusok · 2-spec · 3-plan · 4-tasks · 5-analyze · 6-implement · 7-validate · **8-doc-sync ←** · 9-merge.

---


<!-- INCLUDE:shared/list-format.md -->

## Mi ez a fázis és mit NEM csinál

A doc-sync **minden generált projekt-dokumentumot** ciklusról ciklusra naprakészen tart egy dedikált **`docs-generated/`** mappában. A fázis garantálja, hogy a mappa **összes** fájlja konzisztens a megvalósult (as-built) rendszerrel — köztük egy koherens, onboarding/stakeholder magasságú működésleírás (`system-overview.md`), egy inkrementálisan növekvő `CHANGELOG.md`, egy `design-drift.md` (a megvalósult rendszer eltérései a tervtől) és az `architecture.md` (a „hogyan épül/fut").

- **Nem** a spec mása (a spec kimerítő, per-feature) és **nem** az `architecture.md` (build/ops belső). A `system-overview.md` a hiányzó köztes szint: „mit csinál ma a rendszer, milyen flow-kkal, milyen állapottal".
- A tartalom **magyar** (mint a skillek); a fájlnevek **angolok** (a kódbázis-konvenció szerint).
- A doc-sync a ciklusvég (09) **előtt** fut, így a doksi-változások a ciklus diffjébe és a commitba kerülnek. **De a kód-review (a 07-ben) és a doc-sync (08) FÜGGETLEN minőségi kapuk:** az as-reviewer kizárólag a **kódra** ad findingot; a generált doksik helyességét a doc-sync **saját objektív kapuja** + emberi kérdései garantálják. Az as-reviewer a generált doksikra **nem** ad `<status:must_fix>`-et.

> **VEZÉRELV — olcsó-LLM-kompatibilis.** Ez a fázis úgy van megírva, hogy egy gyengébb LLM is megbízhatóan végrehajtsa: **„terv előbb, aztán mechanikus végrehajtás"** (a `doc-sync-plan.md` pipálható tervére támaszkodva), **erős gardek a „kezdjük elölről"/„fogalmazzuk át" ellen**, és **minden döntési pont kérdésként** a `doc-sync-questions.md`-be (sosem ad-hoc döntés). A gondolkodás a tervbe sűrűsödik, a végrehajtás mechanikus.

---

## Bemenet

A prompt bemenete a ciklus mappája (pl. `specs/cycle-NN-<cycle-name>`). Innen olvasod a ciklus `spec.md` / `plan.md` / `tasks.md` fájljait és a ciklus diffjét.

A munkafájljaid:
- **Ha van aktív ciklus** (inkrementális futás, és a projekt első doksi-szinkronja — a bootstrap — is, ha egy ciklus végén fut): `specs/cycle-NN-<cycle-name>/doc-sync-plan.md` és `specs/cycle-NN-<cycle-name>/doc-sync-questions.md`.
- **Csak ciklus nélküli bootstrapnél** (a hívás nem kap ciklus-mappát): a gyökér `temp/doc-sync-plan.md` és `temp/doc-sync-questions.md` (lásd a Bootstrap-ág szekciót). A `temp/` nem követett, és a fázis-commit ciklus mellett nem viszi: ciklus mellett az ott hagyott munkafájl megállítja (`phase-commit.py --phase 08`).

---

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** ha a felhasználó megadott ciklust/fájlt, azt használd; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz.

1. **`conventions.md` létezés-ellenőrzés:** olvasd be a projekt gyökerében a `conventions.md`-t (különösen a `## <sec:cv_references>` szekciót — ez a forrás-grounding regisztere, DS19 —, és a `## <sec:cv_review_and_merge>` szekció `PR submission` mezőjét: a fázis záró üzenetének parancsa ebből dől el). Ha nem létezik, STOP — térjenek vissza a `00` fázishoz.

2. **Munkafa-ellenőrzés (csak VCS esetén):** futtasd `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> (A doc-sync a ciklus diffjét nézi a fő branch-hez; tiszta munkafa nélkül a diff félrevezető. No-VCS projektben kimarad.)

3. **Státusz-kapu (a 07-validate PASS ellenőrzése):** a validate fázis (07) PASS esetén mindhárom fájl státuszát `<status:done>`-re állítja. Ellenőrizd:
   - `tasks.md` státusza: `<status:done>`
   - `plan.md` státusza: `<status:done>`
   - `spec.md` státusza: `<status:done>`
   - gyakorló telepítésben a validálás gyakorló elfogadással is lezárulhat (nyitott tételekkel): ilyenkor is `<status:done>` a státusz, a `cycle-status.py` a validálást késznek mutatja, a nyitott tételek ⚠ sorként maradnak — ezt a kapuk egyetlen közös olvasóból (`training_banner.py`) tudják, a rekordot (`training-accept.json`) kézzel ne olvasd és ne írd

   Ha bármelyik nem `<status:done>` (pl. még `<status:ready_for_validate>` vagy visszaállított `<status:draft>`), a validálás még nem futott le sikeresen — térj vissza a `07` fázishoz.

**A generált dokumentáció kapujának hibaleírása mint bemenet.** Ha a PR köre a generált dokumentáció kapujából hibaleírást írt (`test-report/pr-validate/failed-validation-NN.md`, `<status:fv_open>` státusszal, a `<field:f_fv_phase>` mezője `08`), a megnevezett eltérések új tételként a `doc-sync-plan.md`-be kerülnek, és a kapu zöldje a bizonyíték. A leírás státuszát a saját fázis-záró commitodban `<status:fv_incorporated> (08)`-ra írod; a lezárást (`<status:fv_closed>`) a kapu következő zöld futása írja.

---

## Plugin-pontok

A fázis pontjain a projekt plugin-példányai futnak (`.alespec-plugins/`; a pont-futtató a `plugin-run.py`, a ciklus mappájával). Nincs bekötött példány → egy sor, és tovább. A pontok kimenete (`specs/cycle-NN-<cycle-name>/plugins/<pont>/`) a fázis záró commitjával kerül a gitbe. Egy megállás (`exit 2`) után, a teendő elvégzése után a pont újrahívható — újra fut.

- **`before_doc_sync`** — **most**, az előfeltételek után, a munka előtt:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point before_doc_sync --cycle-dir specs/cycle-NN-<cycle-name>
  ```

  Egyszer fut: egy újrabelépés a rögzített eredményt kapja. `exit 2` → megállás, ember dönt: a fázis nem kezd munkába. Ha itt egy `confluence-docbridge` `design-input` példány futott, a riportja `pages/LLD.md` / `pages/HLD.md` fájlja a ciklus tervezési szándéka (a `conventions.md` LLD- / HLD-sora egy Confluence-oldal): az eltérés-vizsgálat (DS20) ezt a szöveget olvassa; a verzióváltásról szóló `⚠` sora azt jelzi, hogy a terv a ciklus közben változott.
- **`doc_sync_scan`** — a DS22 magkapu (Réteg 1) után, ugyanígy (`plugin-run.py --point doc_sync_scan --cycle-dir …`). Minden `FAIL_*` megállás (`exit 2`): a tételek a `doc-sync-questions.md`-be kerülnek új `Knn`-ként, és az ember vezette javítás (DS10) dolgozik rajtuk — a doc-sync nem önjavító hurok; a javítás után a pont újrahívható.
- **`after_doc_sync`** — a zöld kapu után, a záró commit előtt (`plugin-run.py --point after_doc_sync --cycle-dir …`). `exit 2` → nincs commit: ember dönt; a teendő után a pont újrahívható.

A megállás-ágon (a `before_doc_sync` megállása, vagy a fázis megáll, mielőtt a kapu zöld lenne) a fázis lezárása előtt az `after_doc_sync` `--stopped`-dal fut — ott minden `FAIL_*` csak figyelmeztet —, utána a fázis megáll.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

## Skill-szintű fájl-mandátum (DS13 — generikusság)

A skill **csak két fájlt nevez meg kötelezőként**, amelyet a doc-sync akkor is legyárt és karbantart, ha a felhasználó nem hozza létre explicit:
- `docs-generated/architecture.md` — „hogyan épül/fut" (build/ops belső);
- `docs-generated/system-overview.md` — működési áttekintés (onboarding/stakeholder).

**Minden más fájl** a `docs-generated/`-ben a **mappa-bejárással** (DS11) automatikusan gondozott — a skill **nem** hardcode-ol konkrét projekt-fájlt (pl. keycloak-konfiguráció). Ha egy projektben extra generált doksik vannak, azokat a mappa-bejárás találja meg és a `doc-sync-plan.md` veszi fel; a skill nem feltételezi a létüket.

> A `docs-generated/` mappát a doc-sync **hozza létre, ha még nincs** (bootstrap-ág) — így nincs sorrend-probléma azzal, hogy ki hozza létre.

**A `docs-generated/`-en kívül egy további fájl gazdája a doc-sync:** a **`specs/test-conventions.md`** (a `specs/roadmap.md` mellett, **nem** a `docs-generated/`-ben). Ez a mappa-bejárás (DS11) és a DS22 mappa-index halmaz-egyezés **hatókörén kívül** van — saját szabályai vannak, lásd „A `specs/test-conventions.md` karbantartása (TC1–TC11)". **A kiinduló állapotát a `00` adja** (a ciklusok előfeltétele): a kitöltött `## 0. Koordináták` blokk, vagy a „még nincs megadva” nyilatkozat (`**Állapot:** még nincs megadva — <indok>`) — ez utóbbit az első promótált tételnél a vázzal cseréled le.

> **Határvonal a `conventions.md`-hez (TC1/c) — amit a doc-sync NEM ír.** A projekt gyökerében lévő `conventions.md` a `00-project-setup` tulajdona, és **determinisztikus kapuk olvassák**: a `## <sec:cv_test_reporting>` (riport-artefaktumok, `**<field:f_artifact_path_base>:**`, riport-generáló parancsok) a TR3 kapué (a gyors ellenőrzések és a többi plugin-példány beállítása a `.alespec-plugins/`-ben, a pluginoké). Ezekhez a doc-sync **nem nyúl**. A `test-conventions.md`-be a **receptek és koordináták** kerülnek (hogyan indul a stack, milyen hívás, milyen teszt-user) — a **riport-útvonalak nem**. Ha egy ciklus a riport-struktúrát alakítja át, azt a `conventions.md`-ben kell átvezetni, a ciklus saját taskjával (GC1, lásd `03a-write-code-plan`) — a `test-conventions.md` frissítése ezt nem helyettesíti, és a doc-sync sem pótolja. Ha a doc-sync a `conventions.md` hibáját vagy elavult pontját látja, nem javítja; a záró üzenetben: <!-- INCLUDE:lang/conventions-redirect.md#parancs -->

---

## Forrás-grounding — forrás-hierarchia (DS19)

A doc-sync egyértelmű prioritási sorrendet követ; **ütközéskor a feljebb álló nyer**:

1. **Mérvadó (mi VAN — as-built):** `src/` (tényleges kód: route-ok / handlerek / modulok — **ez az elsődleges igazság**), a lezárt ciklus-`spec.md`-k (későbbi nyer), config; **opcionálisan** egy API-leíró (openapi/swagger), **ha** a `conventions.md` `## <sec:cv_references>` szekciója megadja.
2. **Konszolidált összefoglaló:** `specs/roadmap.md`, `docs-generated/architecture.md`.
3. **Szándék / kontextus (mit TERVEZTÜNK):** HLD (`README.md`), LLD (Confluence-oldalnál a `before_doc_sync` `design-input` riportja), külső doksik, POC-leírás — terminológia, struktúra, indoklás, drift-referencia. **NEM** írja felül a kód valóságát; az eltérés a `design-drift.md`-be kerül (DS20).

A 3. szint **projekt-specifikus** elérési útjait a doc-sync a **`conventions.md` `## <sec:cv_references>`** szekciójából olvassa — **nem hardcode-ol** fájlt. Ha a szekció üres vagy hiányzik, a 3. szintet kihagyod (a drift-összevetés ekkor csak a ciklus-spec által explicit megnevezett eltérésekre szorítkozik).

---

## A doc-sync mappa fájljai (referencia)

| Fájl | Mi ez | Fejléc-scope (DS17 — „mit fed le") |
|---|---|---|
| `docs-generated/README.md` | A mappa **indexe/manifesztje** (egysoros leírás fájlonként, DS21) | a `docs-generated/` mappa tényleges fájllistája |
| `docs-generated/system-overview.md` | As-built működési áttekintés (képességek/flow-k, szekvenciák, állapotmodell, [feltételes] endpoint-leltár) | a rendszer összes felhasználói/üzleti flow-ja és állapota |
| `docs-generated/architecture.md` | „Hogyan épül/fut" — komponensek, build, deployment, ops, **technikai szerződések** (config-mezők, log/esemény-séma, hibakód-tábla — szó szerint, DS23) **és környezeti koordináták** (URL/port/teszt-user, DS25) | a rendszer felépítése és üzemeltetése |
| `docs-generated/CHANGELOG.md` | Részletes, inkrementális, ciklusonkénti változásnapló (DS15) | minden lezárt ciklus működés-/doksi-változása |
| `docs-generated/design-drift.md` | A megvalósult rendszer eltérései a HLD/LLD szándéktól (DS20) | a terv ↔ as-built eltérések + „<sec:closed_deviations>" |
| `docs-generated/test-inventory/` | A projekt **teszt-leltára**: kategóriánként egy mappa, benne tételenként egy `TI-<PREFIX>-NNNN.md` fájl (cél, lépések, elvárt eredmény, futtató parancs) és a generált index (LD1–LD8, a kézi tesztek LD11) | a `conventions.md` `### Tesztfájl-helyek` globjaival felderített teljes tesztkészlet + a felhasználó által jóváhagyott visszatérő kézi tesztek |
| _(projekt-specifikus extra doksik)_ | a mappa-bejárás találja meg; a fejléc-scope dönti el az érintettséget | a fájl saját fejléce deklarálja |

---

## Megszakított futás kezelése + idempotencia (DS10 — KÖTELEZŐ)

A doc-sync bármikor megszakadhat. Újraindításkor **NE kezdj tiszta lapról** — a fázis **felismeri, mi van kész**, és onnan folytat. A folytatás horgonyai:

1. **`doc-sync-plan.md` pipált/nyitott tételei** — ez a végrehajtás determinisztikus állapota.
2. **A `doc-sync-questions.md` nyitott `[ ]` kérdései** — ha van, arra vár a fázis.
3. **A generált doksik „<field:f_covered> cycle-NN-ig" markerei** (fejléc-blokk) — ezek mutatják, melyik fájl meddig friss.

**Folytatási sorrend (kötelező):**
1. **Először** a `doc-sync-questions.md` nyitott `[ ]` kérdései (ha van nyitott kérdés → a fázis arra vár, ne lépj tovább).
2. **Utána** a `doc-sync-plan.md` `[ ]` (elvégzetlen) tételei, sorban.

**Pipa-szabály (olcsó-LLM-biztos):** egy terv-tétel pipáját **mindig a fájl tényleges mentése UTÁN** tedd be (sosem előtte). Minden terv-tétel legyen **újrafuttatás-biztos** (reconciliation jellegű, ugyanoda konvergál) — így egy megszakadás legrosszabb esetben egy már kész tételt futtat újra ártalmatlanul, nem hagy ki meg nem írt változást.

**Ha még nincs `doc-sync-plan.md`:** a fázis a tervkészítéssel indul (lásd lent). **Ha van:** a fázis a fenti folytatási sorrend szerint folytat — nem készít új tervet a nulláról, csak ha a meglévő terv hiányos.

---

## Újrafuttatás egy lezárt fázis után

**Felismerés:** a `doc-sync-plan.md` minden tétele pipált, és a ciklus ágán a `08` záró commitja (`cycle-NN: 08-doc-sync`) **után** van nem-`08`-as commit (egy javítás a validálás vagy a ciklusvég hurkából, egy hibaleírás bedolgozása). Ez nem a megszakadt futás (DS10 — ott nyitott tétel van), hanem egy már lezárt `08` újrafuttatása: a két ágat a pipák állapota különbözteti meg.

1. **Először a saját kapuk** — `ds22-gate-check.py`, `tc8-gate-check.py`, `test-inventory-check.py` (a lenti parancsokkal): ezek mondják meg, mi avult el.
2. **Új tételek a terv végére, a régiekhez nem nyúlsz:** a kapuk bukásaiból és a `git diff --name-only <a 08 záró commitja>..HEAD` fájllistájából egy `## Újrafuttatás — <ÉÉÉÉ-HH-NN>` alszakasz a `doc-sync-plan.md` végén, pipálható tételekkel.
3. **Az `as-doc-sync-planner` csak nagyobb változásnál:** ha a változott fájlok száma **10 fölött** van, a tervet a subagent írja (a szokásos módon, a változásra szűkítve); 10-ig magad írod a tételeket.
4. Végrehajtás és kapuk a szokásos úton; **a záró commit üzenete jelzi az újrafuttatást:** `cycle-NN: 08-doc-sync (újrafuttatás)`.

**A regiszter idegen sora.** Ha a `tc8-gate-check.py` olyan sort talál, amelyet nem a `08` írt (a kimenet az író commitot és fázist nevezi), azt **kérdésként** kezeled a `doc-sync-questions.md`-ben — felvétel recepttel · áthelyezés egy meglévő recepthez · kivétel a döntés-naplóba —, nem csendes javításként.

## Feladatod — a fázis menete

A doc-sync **„terv előbb, aztán mechanikus végrehajtás"** mintát követ. A lépések:

1. **Ág-elágazás:** bootstrap vagy inkrementális? (lásd lent)
2. **Tervkészítés:** az `as-doc-sync-planner` subagent megírja a `doc-sync-plan.md`-t (per-fájl pipálható terv) — a `specs/test-conventions.md` és a `docs-generated/test-inventory/` tételeivel együtt.
3. **Mechanikus végrehajtás:** a fő ágens végrehajtja a terv `[ ]` tételeit, fájlonként mentve és pipálva.
4. **Objektív konzisztencia-kapu (DS22):** a magkapu lefuttatása; bukáskor ember-vezérelt javító hurok (a kérdés a `doc-sync-questions.md`-be). Ezt követi a **két saját kapu**: a `test-conventions.md`-é (TC8, `tc8-gate-check.py`) és a teszt-leltáré (LD5, `test-inventory-check.py`). **Mindhárom kötelező**, és mindhárom zöld kell legyen a commit előtt.
5. **Commit + továbblépés a 09-re.**

---

## 1. Ág-elágazás: bootstrap vs inkrementális

**Nézd meg, létezik-e a `docs-generated/system-overview.md`:**

- **NEM létezik → BOOTSTRAP-ág.** A `docs-generated/` mappát még senki nem rakta össze. Ez egyszeri nagy munka, **külön munkaterv és felhasználói megerősítés** tartozik hozzá — lásd a „Bootstrap-ág" szekciót. **Ne kezdj bele megerősítés nélkül.**
- **Létezik → INKREMENTÁLIS ág.** A normál ciklus-futás: csak az **érintett** flow-kat/szekciókat írod át, a többire könnyű check fut. Lásd az „Inkrementális ág" szekciót.

---

## 2. Tervkészítés az `as-doc-sync-planner` subagenttel → `doc-sync-plan.md` (DS14)

A nehéz munkát (forrásgyűjtés, per-fájl diagnózis, drift-megállapítások) egy **read-only diagnoszta subagent** végzi, az `as-analyzer` mintájára. A **fő ágens kérdez** (a `doc-sync-questions.md`-ből) és **hajtja végre** a tervet — a subagent **nem** kérdez közvetlenül és **nem** írja a doksikat.

**A tervkészítés lépései:**
1. Az `as-doc-sync-planner` subagentet a platform **telepített agent-definíciója** adja — ezen a néven hívd, ne keresd fájlként a projektben.
2. Indítsd el, átadva neki: a ciklus mappáját (`spec.md`/`plan.md`/`tasks.md`), a ciklus `git diff`-jét a `master`-höz, a `conventions.md`-t (a `## <sec:cv_references>`-kal), és a `docs-generated/` mappa aktuális tartalmát. Bootstrapnél a választást is (`mód: kódbázis` az (a) úton — ilyenkor a kódbázis gyökerét és a projekt kódmappáit is —, `mód: ciklus` a (b) úton).
3. A subagent visszaadja a **per-fájl pipálható tervet** (a mappa minden fájljára + a szükséges új fájlokra: „mit kell tenni" vagy „nincs teendő" + a drift-megállapítások) **és minden `<status:op_reconciliation>`/`<status:op_new>` tételhez a kész `<field:f_replacement_text>`et** (lecserélendő jelenlegi részlet + megírt új szöveg). **A subagent kérdés-javaslatai a `doc-sync-questions.md`-be kerülnek, nem a tervbe** — a tervben csak pipálható tétel és csereszöveg áll. **A fő ágens a tervet ÉS a csereszövegeket a `doc-sync-plan.md`-be írja** (inkrementálisan: `specs/cycle-NN-<cycle-name>/doc-sync-plan.md`; bootstrapnél: `temp/doc-sync-plan.md`) — így a csereszöveg perzisztens, egy megszakadt futás resume-ja a fájlból folytat (DS10). Mivel a subagent **már beolvasta** a teljes `docs-generated/` tartalmat és megírta a csereszöveget, a fő ágensnek a fájlokat **nem kell újraolvasnia és újrakomponálnia** — csak alkalmaz.

<!-- INCLUDE:shared/subagent-missing.md -->

> **Ha a subagent nem fut le, vagy nem ad tervet:** ne kezdj el „fejből" doksit írni. A teendőt a **hiba típusa** dönti el: **platform-korlátnál** (a szövegben kvóta/keret/limit szerepel — pl. „usage limit", „quota exceeded", vagy egy keret-reset dátum) **ne próbáld újra**, mert a második hívás determinisztikusan ugyanabba fut; **minden más hibánál** (időtúllépés, egyszeri összeomlás) egy újrapróbálás indokolt. Utána **STOP**, jelezd a felhasználónak — platform-korlátnál a hibaüzenetet **szó szerint** bemásolva, a reset-dátummal együtt —, és kérdezd, hogy próbáljam-e újra a subagentet, vagy állítsam-e össze a tervet közvetlenül az `as-doc-sync-planner` szempontjai szerint a fő ágensben.
>
> **Ha a fallback ágra mész, a terv eredetét KÖTELEZŐ jelölni.** A fő ágens más modellen és szűkebb kontextusban dolgozik, mint a subagent, ezért rendszeresen gyengébb terv — a `doc-sync-plan.md` fejlécébe kerüljön egy sor: **Készítette:** fő ágens (fallback) — az `as-doc-sync-planner` nem volt futtatható: <ok>. Így a későbbi olvasó tudja, mennyit ér a terv.

A `doc-sync-plan.md` formátumát lásd a **Sablonok** szekcióban. **A terv pipálása a végrehajtás állapota** — innen folytat egy megszakadt futás (DS10).

---

## 3. Inkrementális ág (DS9, DS11, DS14)

Akkor fut, ha a `system-overview.md` **létezik**. **Bounded scope:** csak az **érintett** flow-kat/szekciókat írod át; a holisztikus átfésülés **bounded** ellenőrzés, **nem** teljes újra-audit.

### 3.1 Az érintettség mechanikus szabálya (DS24e)

Egy `docs-generated/` fájl **érintett**, ha a ciklus diffje olyan komponenst/flow-t/endpointot mozdít, amit a fájl **fejléc-scope-ja** (DS17) lefedettként deklarál; egyébként **érintetlen**. Az `as-doc-sync-planner` **ezt a szabályt alkalmazza, nem érzésre dönt**:
- **érintett fájl →** <status:op_reconciliation> (csak az érintett szekciók átírása, az elavult lecserélve);
- **érintetlen fájl →** könnyű check: a fejléc-scope alapján igazold, hogy tényleg nem érinti a ciklus → a `doc-sync-plan.md` „<status:op_no_action>" tétele rögzíti (a coverage-marker maradhat a régi cycle-NN-en).

### 3.2 A végrehajtás (mechanikus: a subagent csereszövegeinek alkalmazása)

A `doc-sync-plan.md` `[ ]` tételeit hajtod végre, fájlonként — de **nem komponálsz és nem olvasol újra**: az `as-doc-sync-planner` minden `<status:op_reconciliation>`/`<status:op_new>` tételhez **kész `<field:f_replacement_text>`et adott** (lecserélendő jelenlegi részlet + új szöveg). A dolgod ezt **mechanikusan alkalmazni**:
1. Nyisd meg a cél fájlt, és cseréld a `<field:f_replacement_text>` „lecserélendő" részletét az „új szöveg"-re (`<status:op_new>` fájlnál: hozd létre a fájlt a megadott tartalommal).
2. Mentés **után** pipáld a terv-tételt (DS10 pipa-szabály).
3. **Fallback:** ha a megadott „lecserélendő" részlet nem illeszkedik egyértelműen (pl. időközbeni eltérés), akkor — és csak akkor — olvasd be a fájl érintett szekcióját, és a subagent „új szöveg"-e alapján végezd el a cserét kézzel. Ez a kivétel, nem a főszabály.

A tipikus tételek (mind a subagent csereszövegével érkezik):
- **`system-overview.md`** — az érintett flow-k/szekvenciák/állapot frissítése; a ciklus mermaid blokkjai a megfelelő képesség-szekcióba, az **elavultat lecserélve** (DS7); a fejléc `<field:f_covered>`/`<field:f_last_updated>` bumpolása.
- **`architecture.md` reconciliation** (a mai 09-ből áthozva, DS3): a subagent a ciklusban **változott** részekre adott sebészi csereszöveget (lásd „Az `architecture.md` reconciliation" a hatókör-szabályokért).
- **Komponens README-k** — az ebben a ciklusban **érintett** komponensek `README.md`-jének ellenőrzése/frissítése (lásd „Komponens README-k").
- **`CHANGELOG.md`** — új, részletes, inkrementális ciklus-bejegyzés (DS15, lásd a sablont). A `system-overview.md` csak coverage-markert + linket tart rá, nem duplikál.
- **`design-drift.md`** — az adott ciklus által bevezetett **<status:op_new>** eltérések felvétele; a megszűnt eltérés áthelyezése a „<sec:closed_deviations>" szekcióba (**nem törlés**) — lásd „Drift-összevetés".
- **`docs-generated/README.md`** — a mappa-index karbantartása: új generált fájl → bekerül; elavult bejegyzés → ki.
- **`specs/test-conventions.md`** — promóció / `<field:f_last_run>` bump / elavult tétel törlése (TC1–TC11). Ez a fájl a `docs-generated/`-en **kívül** van; ha még nem létezik, a TC6 bootstrap-út fut rá — akkor is, ha a `system-overview.md` már létezik.

### 3.3 Diagram-csere + átkerülés-ellenőrzés (DS7)

A ciklus mermaid blokkjait a megfelelő képesség-szekcióba illeszted, az **elavultat lecserélve**. Bináris/`.drawio` ábra → **link + exportált PNG**. **Kötelező ellenőrzés:** minden forrásbeli ábra átkerült-e — egy sem maradhat le (ez a DS22 magkapu egyik checkje).

### 3.4 Anti-„kezdjük elölről" garde (olcsó-LLM-vezérelv)

**TILOS** a `docs-generated/` érintetlen részeit átfogalmazni, az egész fájlt újraírni, vagy „szebbé tenni" a változatlan tartalmat. A fix-módok (05/07/09) elve itt is él: a doc-sync **<status:op_reconciliation>**, nem újra-komponálás. Csak az **érintett** szekciókat írod át, a `doc-sync-plan.md` tételei szerint.

---

## 4. Bootstrap-ág (DS6, DS8, DS13, DS18) — a mechanika

Akkor fut, ha a `system-overview.md` **nem létezik**. Ez **egyszeri nagy munka** → a start előtt **explicit felhasználói megerősítés kell**. A munkafájlok (`doc-sync-plan.md`, `doc-sync-questions.md`) aktív ciklus mellett — egy projekt első ciklusának végén is — a ciklus mappájába kerülnek; a gyökér `temp/` mappába csak ciklus nélküli hívásnál.

**Elsőként a választás — mit írjon le a bootstrap** (meglévő kódbázisnál ez a döntő kérdés: ott a roadmap gyakran egyetlen ciklust ír le, a rendszer többi része a kódban él). Egy kérdésben, ajánlással:

<!-- INCLUDE:lang/08-doc-sync.md#bootstrap-valasztas -->

- **(a) a teljes rendszer a kódból** — az `as-doc-sync-planner` **kódbázis-módban** fut: a kódbázist is bejárja (a belépési pontok, a komponensek, a konfiguráció, a build- és CI-fájlok), és a rendszer komponenseit sorolja a tervbe; a roadmap és a ciklus-specek kiegészítő forrás. A terv így nagyobb, ezért a jóváhagyása (2.7) képességenként darabolva megy.
- **(b) csak a ciklus** — a mai mechanika (lent): a gerinc a roadmap; a `system-overview.md` egy kimondott sorban jelzi, hogy a rendszer többi része **még nincs leírva**, és melyik az (a kódbázis fő mappái).

**Az ajánlás (a)**, ha a kódbázisban több a kód, mint amit a roadmap ciklusai leírnak (a `src/` — vagy a projekt kódmappái — olyan modult, komponenst tartalmaz, amelyet egyik ciklus sem nevez meg); egyébként (b). A választás a `temp/doc-sync-plan.md` fejlécébe kerül (`Bootstrap: kódból` / `Bootstrap: csak a ciklus`), így egy megszakadt futás is ugyanazzal folytatódik. A választás után jön a munkaterv megerősítése, ahogy eddig.

A bootstrap mechanikája:

- **2.1 — Forrás-prioritás (DS6):** **(a) választásnál** a gerinc a kódbázis (a planner kódbázis-módjának komponens-listája), a roadmap és a ciklus-specek kiegészítik (viselkedés, szándék, ábrák); **(b) választásnál** a gerinc a `specs/roadmap.md` (ciklusonkénti „Viselkedés" + „Teszt kritérium", már konszolidálva) **+** az `architecture.md` §0; a ciklus `spec.md`-ket **főleg a mermaid ábrákért és a részletekért** olvasod. **Forrás vs. áthelyezés:** a forrás-fájlok (roadmap, HLD README, POC-leírás, openapi, SKILL) a bootstrap **forrásai** (olvasandók), **nem** költöznek a `docs-generated/`-be.
- **2.2 — „Későbbi ciklus nyer":** csak az **aktuális állapot** kerül be; ütközésnél a roadmap ciklus-sorrendje szerint a **későbbi ciklus felülír** (pl. `init-hash`, nem `init-cache`). **Megszűnt viselkedés nem kerülhet be.**
- **2.3 — Bounded delegálás:** a forrásgyűjtést **képességenként** az `as-doc-sync-planner` subagentre delegálod; a fő fázis **komponál**; a fő ágens **kérdez** (DS12).
- **2.4 — `architecture.md` §0 migráció (DS8):** a §0 (rendszerkép, komponens-felelősségek, adatfolyam, demó-út) átkerül a `system-overview.md`-be; az `architecture.md` tisztán a „hogyan épül/fut" marad, kereszt-linkkel. Az `architecture.md` (és a projekt-specifikus extra doksik) **áthelyezése** a `docs-generated/`-be a 8. munkaterv projekt-szintű lépése.
- **2.5 — Fejléc-deklaráció (DS17):** minden bootstrap-elt fájl megkapja a fejléc-blokkot.
- **2.6 — Objektív verifikáció (DS22):** a Réteg 1 magkapu + a Réteg 2 feltételes API-leíró kereszt-ellenőrzés (lásd „Objektív konzisztencia-kapu").
- **2.7 — Felhasználói megerősítés + darabolás (DS18):** fájlonként/képességenként review-zva, a `doc-sync-questions.md`-n keresztül.

> **Bootstrap-figyelmeztetés:** a `docs-generated/` mappát és tartalmát **commitálni kell** (ez a leadandó), **nem** kerülhet `.gitignore`-ba.

---

## Az `architecture.md` reconciliation (a 09-ből áthozva, DS3)

A `docs-generated/architecture.md` a rendszer élő, kumulatív „hogyan épül/fut" dokumentációja. **A doc-sync a kizárólagos gazdája** (a korábbi 06 `TLAST` architecture-író task NYUGDÍJAZVA — DS4). A csereszöveget az `as-doc-sync-planner` komponálja a teljes ciklus rálátásával (spec/plan/diff + kód); az alábbi szabályok azok a **kritériumok, amelyekre a planner a sebészi patchet készíti**, a fő ágens pedig alkalmazza.

### Mi kerüljön bele
- **Bevezető** — minden frissítésnél felülírjuk: a rendszer aktuális célja, komponensei, az utolsó ciklus változásai.
- **Komponensek leírása** — feladat, konfiguráció, függőségek, deployment mechanizmus.
- **Architektúra diagramok** — aktuális állapotot tükröző Mermaid diagramok. **Elavult ábra nem maradhat.**
- **Adatfolyamok és hívási szekvenciák** — az összes jelentős flow diagramja.
- **Hivatkozások** — minden formális leíróra (OpenAPI YAML, Redis key map, külső konfig). 
- **Kulcsdöntések és indoklásuk.**

### Frissítési szabályok
- Csak azt írd felül, ami **ebben a ciklusban változott** — a többi érintetlen marad (bounded scope, DS9).
- Új komponens → új fejezet. Módosult komponens → az érintett fejezet frissül. Törölt funkció → a hivatkozások eltávolítandók.

### Konzisztencia-ellenőrzés (minden módosított szekció után)
- Van-e más fejezet/ábra, amely ellentmond az éppen frissítettnek?
- Minden diagram az aktuális állapotot mutatja (komponensnevek, portok, kapcsolatok)?
- Minden hivatkozás érvényes (a fájl létezik, a tartalom egyezik)?
- A bevezető konzisztens a többi fejezettel?

Ha ellentmondást találsz, azonnal javítsd.

### Komponens README-k

> **Tulajdon-határvonal (DS4) — a komponens létezése dönt, nem a fájltípus.** A **meglévő** komponensek README-je a **doc-sync tulajdona**: a 03 nem tervezi be, a 04 nem generál rá taskot, az implementáció nem írja — **te frissíted**. Egy **<status:op_new>** komponens első `README.md`-je viszont a komponens felépítésének része, ezért azt a **03/04/06 hozza létre** (a plan `<sec:planned_changes>`-ban szerepel); neked ott már csak ellenőrizned kell.

Az ebben a ciklusban **érintett** komponensek `README.md`-jét ellenőrizd:
- **Új komponens** (ebben a ciklusban jött létre): a `README.md`-t az implementáció már létrehozta — ellenőrizd, hogy létezik és konzisztens-e. Ha kivételesen hiányzik, pótold.
- **Meglévő komponens:** ha a ciklus a viselkedésén/portján/indításán/kapcsolatain változtatott — **te frissítsd** (ez nem az implementáció elmaradása, hanem a te feladatod).
- A README konzisztens-e az `architecture.md` megfelelő fejezetével?

---

## Drift-összevetés + `design-drift.md` (DS20)

A doc-sync a tiszta as-built leíráson túl **összeveti a megvalósultat a HLD/LLD szándékkal** (a forrás-hierarchia 3. szintje, a `conventions.md` referenciáiból), és a **dokumentált eltéréseket** a `docs-generated/design-drift.md`-be gyűjti. **A `system-overview.md` tiszta as-built marad** — a drift nem keveredik bele.

**Olcsó-LLM-biztos korlát (DS24d):** ciklusonként **csak** az a drift kerül be, amit:
- a ciklus **spec explicit** eltérésként megnevez, **vagy**
- egy konkrét **összevetési checklist** felszínre hoz (a `conventions.md` 3. szintű referenciái vs. as-built).

**Bizonytalan eset → `doc-sync-questions.md`** (Knn), sosem néma tipp. Olcsó LLM **ne** „keressen" nyílt végűen eltérést.

- A megoldott (megszűnt) eltérés **nem törlődik**, hanem a „<sec:closed_deviations>" szekcióba kerül (visszakövethetőség — a „sosem törlünk" elv).
- A drift-tételek a `doc-sync-plan.md` pipált listájába is bekerülnek.
- Példák: „a HLD RFC 8693 token exchange-et ír, a megvalósítás legacy Keycloak `subject_issuer`-rel"; „a HLD `/init-cache`, a rendszer `/init-hash` (cycle-16)".

---

## `docs-generated/README.md` mappa-index karbantartása (DS21)

A mappa **indexe/manifesztje** — röviden leírja, melyik fájl micsoda (egy-egy soros leírás fájlonként). A doc-sync minden futáskor biztosítja:
- **Új generált fájl a mappában → kötelezően bekerül** az indexbe.
- **Elavult bejegyzés → ki** (a mappa tényleges tartalma == a README bejegyzései, halmaz-egyezés).

A mappa **létrehozásakor** (bootstrap) az index is létrejön. Ez a `docs-generated/README.md` **külön** a `prompts/README.md`-től és a gyökér `README.md`-től.

> **A `test-inventory/` is a mappa része**, tehát index-sort kap (LD8/a) — a halmaz-egyezés kapu különben elbukik.

---

## A `specs/test-conventions.md` karbantartása (TC1–TC11)

### TC1 — Mi ez, és mi NEM

A `specs/test-conventions.md` a projekt **visszatérő teszt-elvárásainak és a hozzájuk tartozó receptek** élő regisztere: az a tudás, ami pár ciklus után „alap" — mit kell minden körben letesztelni, milyen sorrendben, milyen paranccsal, milyen környezetben. A doc-sync a **kizárólagos gazdája**, a `specs/roadmap.md` mellett él (**nem** a `docs-generated/`-ben, mert **normatív** input a jövő ciklusainak, nem leíró as-built doksi).

> **🔴 TC1/a — Ez NEM futtatható forrás.** A regiszterből **semmi nem fut le automatikusan**. Az `as-test-runner` subagent ezt a fájlt **nem olvassa** — kizárólag a `plan.md` <sec:testing_strategy> / <sec:regression_impact> szekcióit. Egy recept akkor és csak akkor hajtódik végre, ha a `02`/`03` fázis azt tudatosan **beemelte** az adott ciklus `spec.md`/`plan.md`-jébe (emberi jóváhagyással). A regiszter **memória**, a `plan.md` az **egyetlen futtatási igazság**.

**Mi nem tartozik ide:** a `conventions.md` rögzíti, **hogyan** tesztelünk (eszközök, mappastruktúra, futtatási parancsok, elvek) — azt itt **nem ismételjük**. A `plan.md` rögzíti, mi az **<status:op_new>** az adott ciklusban. Ez a fájl azt rögzíti, **mit és mikor kötelező** tesztelni, komponensenként, as-built.

> **A PR körének környezet-receptje ide tartozik (CS4/TC1/c).** Központosított SDD-ben a PR körének validálása a CI teszt-node-ján, **konténerizáltan** fut: a `compose`-os, mockokkal ellátott teszt-környezet felhúzása, a teszt-userek és a teszt-adat **recept**, tehát ha egy ciklusban visszatérővé vált, promótáld ide. A **kapcsolók** (van-e PR, kihagyható-e a kör) viszont a `conventions.md` `## <sec:cv_review_and_merge>` szekciójáé — a gép azt olvassa. (A merge utáni dev deploy és dev-teszt a projekt CI/CD-jéé, a kereten kívül.)

### TC2 — Szerkezet: koordináta-blokk + pontosan három szekció

A fájl **`## <sec:coordinates>`** blokkal kezdődik (TC13 — kötelező), utána **három számozott** szekció következik, se több, se kevesebb. A 2. és 3. szekció tételei az 1. szekcióra hivatkoznak (nem duplikálják a koordinátákat), az 1. szekció receptjei pedig a 0. blokk adataira.

0. **Koordináták** — környezetek, URL-ek/portok, health endpointok, teszt-userek, kliensek, scope-ok, paraméterek, env-fájl pointerek. **Egy helyen, kereshetően.**
1. **Recept-regiszter** — komponensenként/lépésenként: repo-útvonal, image-név, registry-cél, namespace/pod, **indítás**, példa REST/`curl` hívások, build/deploy parancsok. A konkrét URL-eket, usereket és paramétereket **a 0. blokkból veszi** (ott az igazság, itt a hivatkozás).
2. **Minden körben szükséges lokális (mock alapú) tesztek** — az 1. szekció receptjeire hivatkozva.
3. **Minden körben szükséges integrációs / E2E tesztek** — az 1. szekció receptjeire hivatkozva.

A sablont lásd a **Sablonok** szekcióban.

> **⚠ „Ne írj elbeszélő szöveget" — mit jelent és mit NEM (TC2/a).** A tiltás a **narratív magyarázatra** vonatkozik: bevezetők, indoklások, „ebben a ciklusban azért döntöttünk így…", tanulságok, összefoglalók. Ezek nem valók ide — a fogyasztó a `02`/`03` fázis, nem az olvasgató ember.
>
> **NEM vonatkozik a tesztesetek részletezésére.** A 2./3. szekció **táblázata index**, nem maga a teszteset: egy egysoros cella soha nem elég ahhoz, hogy a tesztet valaki reprodukálja. Ezért **minden promótált tételhez kötelező egy strukturált részletező blokk** a táblázat alatt (`### L01 — …` / `### I01 — …`), **<field:f_goal> / <field:f_prerequisite> / <field:f_steps> / <field:f_expected_result>** mezőkkel (TC10/b). Ez nem szabad szöveg, hanem **struktúra** — a reprodukálhatóság minimuma.
>
> Rossz értelmezés (ez a hiba fordult elő élesben): a szabályt úgy venni, hogy *„csak táblázat lehet a fájlban"*, és a tesztek leírását egysoros cellákra zsugorítani. Az így keletkező regiszterből a következő ciklus nem tudja lefuttatni a tesztet.

### TC3 — Promóció: mi kerül be (bizonyíték-alapú)

**Ne ítéld meg „érzésre", hogy egy teszt „alapvető-e".** Egy tétel akkor promótálódik a 2./3. szekcióba, ha az alábbiak **valamelyike** teljesül:

1. **Empirikus jel (elsődleges):** a teszt/recept egy **korábbi** ciklusban keletkezett, és **ebben** a ciklusban is szerepelt a `plan.md` `<sec:regression_impact>` táblájában vagy tényleges futtatásra került — azaz a gyakorlatban bizonyította a ciklus-független relevanciáját.
1.b **A ciklus `plan.md` `<sec:environment_coords>` szekciója (KO1) — a 0. blokk elsődleges promóciós forrása.** A 03 fázis ide gyűjti a ciklusban tényleg használt konkrét értékeket: komponens base URL-ek, portok, health endpointok, indító/leállító parancsok, példa REST hívások (token-beszerzéssel), teszt- és API-userek jelszavakkal, paraméterek, hálózati előfeltételek. **Menj végig rajta tételesen**, és ami ciklus-független, azt promótáld: a konkrét értékek a **0. blokkba**, a lépéssorok/parancsok az **1. szekcióba**. Credential esetén a TC5 titok-szabály él (dev-hatókörű érték igen, klaszter/registry/VPN/IAM/éles credential csak pointerként). Ha egy 0. blokkos érték a plan KO1 szekciójában **másra** változott, a **plan nyer** — frissítsd a regisztert.

1.a **Áthozatal-jel (erős empirikus jel, TP3/a):** a ciklus `plan.md`-je egy receptet/előfeltételt **egy korábbi ciklus `plan.md`-jéből** emelt át (a plan-ben `_(forrás: cycle-NN plan.md)_` provenance jelöli, jellemzően token-beszerzés, stack-indítás, egyedi komponens build/deploy, seed). Ez **bizonyíték a ciklus-független relevanciára**: ha a 03 fázisnak vissza kellett nyúlnia egy régi planhez, akkor a tétel hiányzik a regiszterből. **Ezeket sorold fel elsőként a promóciós ajánlatban (TC12)** — a fájl 0. blokkjába a koordinátáival, az 1. szekcióba a receptjével együtt.

2. **Emberi döntés (mindig kötelező):** a felhasználó a `doc-sync-questions.md`-ben megerősítette, hogy a tétel legyen tartós elvárás. **Ezt minden ciklusban tételesen fel kell kínálnod** — lásd **TC12 (promóciós ajánlat)**: az empirikus jel a *javaslatodat* adja, a döntést a felhasználó hozza.

**A promóció HÁROM dolgot jelent, nem egyet (TC3/a).** Egy tétel akkor van promótálva, ha mindhárom megvan — a táblázatsor önmagában **nem** promóció:

1. **Táblázatsor** a 2./3. szekcióban (ID, önhordó egysoros viselkedés, recept-hivatkozás, `<field:f_last_run>`) — ez az **index**;
2. **Részletező blokk** a táblázat alatt (`### <ID> — <cím>`, <field:f_goal> / <field:f_prerequisite> / <field:f_steps> / <field:f_expected_result>) — ez a **teszteset** (TC10/b);
3. **Recept** az 1. szekcióban (`<field:f_startup>`, `<field:f_example_call>`, parancsok — TC11), amire a tétel hivatkozik, plus a hozzá tartozó koordináták a 0. blokkban (TC13).

**Recept (1. szekció) csak akkor kerül be, ha ebben a ciklusban tényleg lefutott és zöld volt** (a `test-report/` a bizonyíték). **Kitalált, nem verifikált parancsot TILOS beírni** — ha egy koordináta hiányzik vagy bizonytalan, az `doc-sync-questions.md` kérdés, nem néma tipp.

Ami egyik feltételt sem teljesíti, **nem kerül be** — az egyetlen ciklusra szóló teszt marad a ciklus `plan.md`-jében.

### TC4 — A fájl élő snapshot, nem napló (karbantartás + törlés)

- Minden tétel mellett kötelező az **`<field:f_last_run>: cycle-NN`** marker. Ez azt mutatja, mikor futott a tétel utoljára zölden.
- A fájl **mindig az aktuális állapotot** tükrözi. Ha egy komponens megszűnt, átalakult, vagy a tétel a fejlesztés miatt már nem értelmezhető, a tétel **törlődik** — nem archiválódik, nem kap „elavult" megjegyzést. **A fájl nem hízhat monoton.**
- **Az információ nem vész el:** a törlés ténye és oka a `CHANGELOG.md` ciklus-bejegyzésébe kerül (DS15). Ezért itt **nem** érvényes a „sosem törlünk" elv, ami a `design-drift.md`-re és a kérdés-listákra igen.
- **A törlés látható:** minden törlendő tétel **külön terv-tételként** megjelenik a `doc-sync-plan.md`-ben, így a felhasználó látja és pipálja, mielőtt megtörténik. Csendben nem törölhetsz.
- **Staleness-jelzés:** ha egy tétel `<field:f_last_run>` markere **3 vagy több ciklussal** régebbi az aktuálisnál, vedd fel `doc-sync-questions.md` kérdésként: *„A(z) `<tétel>` utoljára a cycle-NN-ben futott. Még érvényes elvárás, vagy törlendő?"* Környezeti koordinátát (URL, pod, namespace) **nem tudsz automatikusan verifikálni** — ezért a staleness-marker az egyetlen védőháló ellene.

### TC5 — Titok-osztályozás (KÖTELEZŐ, hatókör-alapú)

Ez a fájl **verziókezelt és merge-elt** — ami bekerül, az a git history-ban marad. A döntés **nem** szubjektív veszélybecslés, hanem egyetlen mechanikus kérdés: **„személyt hitelesít, vagy osztott platformhoz ad hozzáférést?"**

| **Bekerülhet** (hatóköre az eldobható dev-példány, nem személyhez tartozik) | **NEM kerülhet be — csak pointer** (személyt hitelesít vagy osztott platformhoz ad hozzáférést) |
|---|---|
| seedelt dev teszt-userek + jelszavaik, dev IdP (pl. Keycloak) realm-admin, lokális DB-user, mock-service API-kulcs, dev client-secret | klaszter/OpenShift login, registry (pl. Nexus) push-credential, VPN, cloud IAM, git/CI token, **bármi, ami más környezetben (test/prod) is működik** |

- A bal oszlop tételei jellemzően **már ma is a repóban vannak** (seed/realm-import fájlok, Clean Slate szabály) — összegyűjtésük nem új expozíció.
- **Pointer formája:** *„a credential a `<hely>`-ből szerezhető meg"* — soha nem az érték.
- **Bizonytalan eset → kérdés** a `doc-sync-questions.md`-be, és amíg nincs válasz, **pointert írsz, nem értéket**. A default a kihagyás.

### TC6 — Bootstrap: ha a fájl nem létezik (akár a 30. ciklusban)

Az alespec bekerülhet egy **már futó projektbe**, ahol ez a fájl soha nem létezett. **Ne üres lappal kezdj, és ne az embert kérdezd ki a nulláról** — először állíts össze egy **javaslatot** abból, ami már megvan (ezt az `as-doc-sync-planner` végzi):

- a lezárt ciklusok `spec.md` / `plan.md` fájljainak `<sec:test_specification>`, `<sec:testing_strategy>`, `<sec:e2e_infrastructure>` és `<sec:regression_impact>` szekciói — itt vannak a visszatérő tételek;
- a lezárt ciklusok `plan-questions.md` fájljai — **itt vannak a környezeti koordináták**, amik eddig ciklusonként elszivárogtak;
- a meglévő `test/` mappa és E2E compose fájl, valamint a `conventions.md` `## <sec:cv_references>` szekciója.

Ezután a **javaslatról** folytatsz párbeszédet a `doc-sync-questions.md`-n keresztül: *„Ezeket találtam visszatérő elvárásként; melyik érvényes még, mi maradt ki, és mi a helyes URL / pod / paraméter ma?"* — javítani sokkal könnyebb, mint diktálni.

> A `test-conventions.md` bootstrapja **független** a `docs-generated/` bootstrap-ágától: akkor is le kell futnia, ha a `system-overview.md` már létezik (inkrementális ág). A fájl **hiánya nem hiba** korai ciklusokban — ha nincs mit promótálni (nincs TC3 szerinti tétel), a fájl **ne jöjjön létre**; ekkor a `doc-sync-plan.md` „<status:op_no_action>" tétele rögzíti az indokot. Üres vázat **ne** hozz létre — egy üres fájlt a következő fázis hajlamos találgatással kitölteni.

### TC7 — Kérdés-hatókör: bootstrap vs steady state

**Minden ciklusban kérdezni kell**, hogy mi kerüljön be — de a kérdés terjedelme eltér:

- **Első futás (bootstrap):** széles interjú a TC6 szerinti javaslat alapján. Egyszeri, megéri.
- **Minden további ciklus (steady state):** **ne** nyisd újra a teljes beszélgetést. Egy **rövid, célzott megerősítés** a doc-sync javaslatáról: *„Ezt promótálnám, ezt törölném, ezeket bumpolom — jó?"* A felhasználó pipál vagy javít. A javaslat maga a `doc-sync-plan.md` tételeiben áll, a kérdés a `doc-sync-questions.md`-ben.

**Mindkét esetben kötelező a TC12 promóciós ajánlat** — a ciklus tesztjeinek tételes felkínálása döntésre. **Ha a ciklusnak van `manual-test-plan.md`-je, az LD11 kérdés is kötelező** — ugyanabban a körben: melyik `TG-NN` csoport legyen visszatérő kézi teszt (`TI-M-…`) a leltárban. A bootstrapnál ez a széles interjú része; steady state-ben ez a „rövid, célzott megerősítés" konkrét formája.

### TC13 — Koordináta-blokk a fájl elején (KÖTELEZŐ)

**A fájl első blokkja a `## <sec:coordinates>`** — itt gyűlik össze minden környezet-, hozzáférés- és paraméter-adat, **egy helyen, kereshetően**. Aki tesztelni akar, ne recepteken lapozgasson végig azért, hogy megtalálja, melyik porton fut a mock, vagy mi a teszt-user jelszava.

**Kötelező tartalom — három tábla:**

| Tábla | Mit gyűjt |
|---|---|
| **Környezetek és végpontok** | környezet (lokális / remote / …), komponens, URL + port, health endpoint — **a `port-forward`/SSH-alagút mögötti, lokálisnak látszó cím külön, `remote` környezetű sor** (az `RL1` kapu ebből olvassa a felmentett címeket) |
| **Teszt-userek, kliensek, titkok** | környezet, név/azonosító (user, `client-id`, service account), titok **vagy pointer**, scope/szerep |
| **Paraméterek és env-fájlok** | paraméter- és környezeti változó nevek, érték vagy pointer, hol használjuk |

**Szabályok:**

1. **Ez az igazságforrás.** Ha egy URL, user vagy paraméter itt szerepel, a receptek (1. szekció) **hivatkoznak rá**, nem másolják. Ha két helyen más érték áll, az hiba — a 0. blokk nyer, a receptet javítsd.
2. **TC5 titok-szabály itt is él.** Dev-hatókörű teszt-jelszó beírható; **osztott platform credential (klaszter, registry, VPN, IAM, éles token) SOHA** — helyette pointer: `pointer: .env.dev → TMP_S2S_SECRET` vagy `pointer: jelszókezelő / Vault`. A TC8 titok-checkje ezt a blokkot is nézi.
3. **Csak verifikált érték (TC3).** Ami ebben a ciklusban nem futott le és nem is erősítette meg a felhasználó, az nem kerül be. Bizonytalan koordináta → `doc-sync-questions.md` kérdés.
4. **Környezetenként külön sor.** A „localhost:8080 vagy a remote host" típusú összemosás használhatatlan — a `Környezet` oszlop kötelező.
5. **Elavulás.** Ha egy koordináta a ciklusban bizonyítottan megváltozott (más port, más host, más user), **itt kell frissíteni** — és a rá hivatkozó receptek automatikusan helyesek maradnak. Ez a blokk fő haszna.

A TC8 kapu ellenőrzi, hogy a blokk **létezik, a fájl elején áll, és van benne kitöltött adatsor** — üres vagy placeholderes tábla bukik.

### TC12 — Promóciós ajánlat: a ciklus tesztjeit tételesen felkínálod (KÖTELEZŐ)

**A promóció soha nem néma döntés.** Minden doc-sync futásban **fel kell sorolnod a ciklus tesztjeit**, és **meg kell kérdezned a felhasználót, melyiket emeled be projekt szintre** a `test-conventions.md`-be. Sem a beemelés, sem a kihagyás nem történhet kérdés nélkül — a TC3 bizonyíték-szabály azt mondja meg, **mit javasolsz**, de a döntés a felhasználóé.

**1. A jelöltlista összeállítása.** Gyűjtsd össze a ciklus tesztjeit három forrásból:
- `plan.md` → `<sec:testing_strategy>` és `<sec:regression_impact>`;
- `tasks.md` → a `[RED]` / `[CHECK]` / `TREG` taskok;
- `test-report/` → **mi futott le ténylegesen**: a `validate/validation-report.md` körönkénti lépés-táblája, a `validate/round-NN/` mappák teszt-eszköz riportjai, és az implementáció alatti ellenőrzésekhez az `implement/check-log.md` — ezek a bizonyítékok.

**Csak az kerülhet a listára, ami ebben a ciklusban tényleg lefutott és zöld volt** (TC3). Ami nem futott, azt ne kínáld fel — jelezd külön sorban, hogy miért maradt ki.

**2. Minden jelölthez készítsd elő a döntéshez szükséges információt** — a felhasználónak ne kelljen visszakeresnie semmit:
- **önhordó, viselkedés-szintű leírás** (TC10 szerint megfogalmazva — ez lesz a tétel szövege, ha bekerül);
- **melyik szekcióba menne**: 2. (lokális/mock) vagy 3. (integrációs/E2E);
- **milyen recept kell hozzá**: meglévő `R-ID`, vagy **új recept** (és akkor mi hiányzik belőle — indítás, példa hívás);
- **javaslat + egysoros indok**: `promótálandó` (miért ciklus-független) vagy `marad ciklus-lokális` (miért egyszeri).

**3. A kérdés — EGY körben, a `doc-sync-questions.md`-be.** Ne tegyél fel tesztenként külön kérdést: egy `Knn` tétel, benne a teljes táblázat, és egy egyszerű válaszformátum:

```md
<!-- INCLUDE:lang/08-doc-sync.md#TC12-promocio-kerdes -->
```

**4. Várd meg a választ.** Ez **blokkoló kérdés**: promóció nem történik válasz nélkül, és a fázis sem zárható le nyitott `[ ]` kérdéssel. Ha a felhasználó egy tételre nemet mond, **ne vitatkozz** — rögzítsd.

**5. A válasz átvezetése:**
- **Igen** → a tétel bekerül a 2./3. szekcióba (TC10 szerinti önhordó szöveggel), és ha új recept kell, azt is felveszed (TC11: indítás + példa hívás + takarítás, csak verifikált parancsokkal).
- **Nem** → a tétel a **döntés-naplóba** kerül a fájl végén, hogy a következő ciklus ne kérdezzen rá újra:

```md
<!-- INCLUDE:lang/08-doc-sync.md#TC12-dontes-naplo-sablon -->
```

Ez az appendix **nem** számozott szekció (a TC2 szerkezet érintetlen marad): sima felsorolás a `## 3.` szekció után. **Ha egy tétel itt szerepel, a következő ciklusban ne kínáld fel újra** — kivéve, ha a viselkedése lényegesen megváltozott; akkor új jelöltként, az új leírással jöhet.

**Steady state rövidítés (TC7):** a 2–5. lépés minden ciklusban lefut, de ha a ciklusnak 1–2 tesztje van, a táblázat is 1–2 soros — a kérdés így is kötelező, csak rövid.

### TC10 — Önhordó tételek: a regiszter nem hivatkozik a ciklus-dokumentumokra

**A `test-conventions.md` egyedül is értelmes kell legyen.** Az olvasója (a `02`/`03` fázis egy friss kontextusban, vagy egy új kolléga) **nem fogja megnyitni** a régi `spec.md`-ket — azok a ciklussal együtt lezárultak, a számozásuk pedig ciklusonként újraindul.

**🔴 TILOS a „Mit ellenőriz" mezőben** (és a recept-nevekben):
- **spec-szekció sorszám átemelése:** *„1.2. FlowX Backend Mock negatív és pozitív tesztek"*, *„2.3. Teljes Dev integrációs teszt"* — a `1.2.` egy másik dokumentum belső számozása, itt semmit nem jelent;
- **ciklusra hivatkozás azonosítóként:** *„Cycle 19 init-hash E2E integrációs tesztek"*, *„Level 2 E2E lokális Keycloak tesztek"* — melyik viselkedésről van szó? A ciklus-szám a `<field:f_last_run>` / `Bizonyíték` oszlopba való, nem a leírásba;
- **fájlnév mint leírás:** *„acme-gateway-client unit teszt"* — mit ellenőriz az a teszt?
- **hivatkozás korábbi spec/plan dokumentumra** („a spec.md 3. pontja szerint").

**Helyette: viselkedés-szintű, önhordó megfogalmazás** — milyen bemenetre mi a helyes kimenet. Például:

| Rossz (hivatkozó) | Jó (önhordó) |
|---|---|
| `1.2. FlowX Backend Mock negatív és pozitív tesztek` | `A mock /start-process 201-et ad érvényes processName-re, és 400-at hiányzó body-ra` |
| `Cycle 19 init-hash E2E integrációs tesztek` | `A TMP init-hash végpont ugyanazt a hash-t adja vissza ugyanarra a payloadra, és 409-et ismételt initre` |
| `Acme web gateway client unit teszt` | `Az átjáró-kliens 3× újrapróbál 503-ra, és a 4. hibánál felfelé dobja a hibát` |
| `2.1. Dev Keycloak SPI működés-ellenőrzés` | `A dev Keycloak SPI a /health/ready-n 200-at és `spi-ok` státuszt ad` |

#### TC10/b — A teszt részletes leírását át kell hozni (nem csak a címét)

**A promótált teszt szöveges specifikációja nem veszhet el.** A ciklus `spec.md`-je / `plan.md`-je tartalmazza a teszteset célját, lépéseit és elvárt eredményét — **ezt a tartalmat hozd át** a regiszterbe, a táblázat alatti részletező blokkba. A táblázat egysoros cellája csak mutató; a következő ciklus a blokkból fogja tudni **lefuttatni** a tesztet.

**Kötelező formátum — tételenként egy blokk a szekció táblázata alatt:**

```md
<!-- INCLUDE:lang/08-doc-sync.md#TC10-tetel-blokk-sablon -->
```

**Hűen, de önhordóra normalizálva — NE vakon másolj.** A `spec.md`/`plan.md` szövege gyakran olyan elemeket is tartalmaz, amelyek itt értelmetlenek vagy tiltottak. Az áthozatalkor **kötelező** ezeket kigyomlálni:

| Amit a forrásszöveg tartalmazhat | Mit csinálsz vele |
|---|---|
| spec-szekció sorszám (`1.2.`), ciklus-hivatkozás (`a cycle-19-es teszt`) | **törlöd** — TC10 tiltja |
| „lásd fent", „a fenti pont szerint", spec-belső kereszthivatkozás | **feloldod**: beírod, mire hivatkozik |
| konkrét titok (osztott platform credential) | **pointerre cseréled** — TC5 |
| ciklus-specifikus egyszeri lépés (migráció, egyszeri adatfeltöltés) | **elhagyod** — nem visszatérő elvárás |
| nem verifikált / feltételezett lépés | **nem hozod át**, kérdés a `doc-sync-questions.md`-be — TC3 |

A **tartalom** (cél, lépések sorrendje, elvárt értékek) viszont **maradéktalanul** átjön: ha a specben három lépés és két elvárt hibakód szerepelt, itt is három lépés és két hibakód lesz. Rövidíteni „a lényegre" **nem szabad** — pont az a lényeg, ami a reprodukáláshoz kell.

**Átírás visszamenőleg:** ha a fájlban már van hivatkozó tétel vagy részletező blokk nélküli sor, **a következő doc-sync futásban írd át** önhordóra. Ha a viselkedés a tétel szövegéből és a tesztfájlból sem derül ki egyértelműen, az **kérdés a `doc-sync-questions.md`-be** (ne találgass) — a tétel addig marad, de megjelölve.

### TC11 — Futtatható koordináták: indítás + példa hívás kötelező

**A recept attól recept, hogy egy idegen le tudja futtatni** — nem attól, hogy megnevezi a tesztfájlt. Egy `npm test` sor önmagában nem recept: nem mondja meg, mi kell hozzá, hogyan hívom a végpontot, és honnan tudom, hogy jó.

**Minden `R-ID` recept kötelező elemei:**

1. **`<field:f_startup>`** — hogyan húzom fel azt a környezetet, amit ez a recept igényel: konkrét parancs (`docker compose -f … up -d`, `podman run …`, `npm run dev`, `oc port-forward …`), plusz **hogyan ellenőrzöm, hogy feláll** (health endpoint + várt válasz). Ha a recept nem igényel környezetet (tiszta unit teszt), írd ki explicit: `N/A — nem igényel futó környezetet`. Üresen hagyni nem opció.
2. **`<field:f_example_call>`** — ha a recept HTTP/gRPC/CLI végpontot érint: **legalább egy tényleges hívás**, teljes URL-lel, headerekkel, payloaddal és a **várt válasszal**. `curl`, vagy `.http` (VS Code REST Client / IntelliJ) blokk — az utóbbi akkor jobb, ha a projektben már vannak `.http` fájlok (akkor **hivatkozz a fájlra is**: `test/http/token-exchange.http`). Ha a hívás tokent igényel, **a token megszerzésének hívása is kerüljön ide** (az „Authorization: Bearer …" önmagában nem futtatható).
3. **`Leállítás / takarítás`** — mit kell leállítani/törölni a futtatás után (különösen `<status:scope_shared_remote>` hatókörnél, TC5/TC3).

**Az előfeltételek nem lóghatnak a levegőben.** A 2./3. szekció `<field:f_prerequisite>` oszlopában a *„lokális keycloak fut"*, *„mock stack fut"*, *„VPN kapcsolat aktív"* típusú szöveg **önmagában értéktelen** — meg kell mondani, **hogyan** teljesítem. Ezért az előfeltétel vagy **`R-ID`-re hivatkozik** (amelynek van `<field:f_startup>` blokkja), vagy a hivatkozott recept `<field:f_startup>` blokkja tartalmazza. Ha egy előfeltételhez nincs recept (pl. a lokális Keycloak indítása sehol nincs leírva), **vegyél fel rá új receptet** — ez tipikusan a leghasznosabb tétel az egész regiszterben.

> **A TC3 verifikáció itt is él:** csak olyan indító parancsot és példa hívást írj be, ami **ebben a ciklusban tényleg lefutott** (a `test-report/` a bizonyíték), vagy amit a felhasználó a `doc-sync-questions.md`-ben megerősített. Kitalált `curl` rosszabb, mint a hiányzó — a következő ciklus rá fog építeni.

### TC9 — Kötelező teszt-riport tétel (TR3) — a felhasználóval egyeztetve

**Minden ciklusban kötelező riport-artefaktum kerül a `specs/cycle-NN-<name>/test-report/` mappába** — a teszt-eszköz saját, megnyitható riportja (Allure/Playwright HTML, pytest-html, JUnit XML, coverage). A riportok **körönkénti almappákban** élnek (TR5): `test-report/validate/round-NN/`, illetve a 09 re-validate köreinél `test-report/review/round-NN/`; a naplók a körök mellett állnak (`validate/validation-report.md`, `implement/check-log.md`). A **parancs és az artefaktum-név egyetlen igazságforrása a `conventions.md` `## <sec:cv_test_reporting>` táblája** (a 00 fázis tölti ki a felhasználóval); a `07-validate` ezt determinisztikus kapuval (`report-gate-check.py`) kéri számon. A regiszterben ezt **nem duplikáljuk** (TC1) — itt csak az elvárás és a forrás-hivatkozás áll, a 2. és 3. szekció **<field:f_required_report>** sorában.

**A doc-sync kötelező teendői minden futásban:**

1. **Olvasd be** a `conventions.md` `## <sec:cv_test_reporting>` szekcióját és a ciklus `test-report/` mappájának tényleges tartalmát — a kör-almappákkal együtt (a **legutolsó** `validate/round-NN/` ill. `review/round-NN/` mutatja, mi futott a záró körben).
2. **Vesd össze a kettőt.** Ha a ciklusban olyan teszt-kategória vagy eszköz futott, amely **nincs benne a táblában** (pl. most került be az Allure, vagy egy új E2E réteg), az **hiányos projekt-konvenció**.
3. **Ilyenkor KÖTELEZŐ kérdés a felhasználónak** — vedd fel a `doc-sync-questions.md`-be, és **várd meg a választ** (ez nem néma javítás):
   > *„A ciklusban a(z) `<eszköz>` futott, de a `conventions.md` `## <sec:cv_test_reporting>` táblájában nincs hozzá riport-sor. Milyen riportot generáljon, milyen paranccsal, és milyen néven kerüljön a ciklus `test-report/` mappájába? (Ha nem kell riport ehhez a kategóriához, azt is rögzítem.)"*
4. **A válasz átvezetése — szűk, engedélyhez kötött kivétel:** a `conventions.md` egyébként a 00 fázis tulajdona, de a felhasználó **explicit válasza után** a doc-sync frissítheti **kizárólag a `## <sec:cv_test_reporting>` táblát** (új sor / módosított artefaktum-név). Más szekcióhoz ne nyúlj, és válasz nélkül ne írj bele.
5. **A regiszter oldalán** a 2./3. szekció `**<field:f_required_report>:**` sora tükrözze a tábla aktuális állapotát (artefaktum-név + `forrás: conventions.md → ## <sec:cv_test_reporting>`). A TC8 kapu 5. checkje ezt ellenőrzi.
6. **Ha a záró kör mappájában nincs meg a deklarált artefaktum** (pl. egy régebbi ciklusból, vagy mert a riportok még a `test-report/` gyökerében vannak a körönkénti bontás bevezetése előttről), az **nem a doc-sync javítandó hibája** — jelezd az összefoglalóban, hogy a `07-validate` TR3 kapuja azt a ciklust nem fogta meg (régi ciklus a kapu bevezetése előttről), és lépj tovább.

> **A TC6 bootstrap-szabály él:** ha nincs mit promótálni, a `test-conventions.md` **ne jöjjön létre** pusztán a riport-sor kedvéért. A riport-elvárás ilyenkor a `conventions.md`-ben él, ami mindig létezik.

### TC8 — A fájl saját kapuja (`tc8-gate-check.py` — szkriptelt)

A DS22 magkapu a `docs-generated/`-re fut, ez a fájl azon **kívül** van, ezért **saját kapuja** van. A kapu **teljesen szkriptelt** — nincs benne LLM-ítélet, ezért **ne grepelj kézzel**, futtasd a scriptet (a telepítő ugyanabba a platform-scripts mappába másolja, mint a `ds22-gate-check.py`-t):

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/tc8-gate-check.py specs/test-conventions.md \
  --project-root . \
  --marker cycle-NN
```

- **`--marker`**: az aktuális ciklus — ehhez képest számol staleness-t az `<field:f_last_run>` markereken. Elhagyható; akkor csak a marker **létét** ellenőrzi, az elavulást nem.
- **`--stale-after N`**: ennyi vagy több ciklus eltérésnél elavult a tétel (default: **3**, a TC4 szabály szerint).

**A kilenc check:**

| # | Mit ellenőriz | Blokkol? |
|---|---|---|
| 1 | **Útvonal-létezés (TC8/1)** — a fájlban megnevezett repo-belső útvonalak (tesztfájl, script, compose fájl, komponens-mappa) léteznek-e | **FAIL**, ha a szülő-mappa létezik, de a cél nem (biztos jel: elavult tétel). Ha az útvonal repo-belsőként nem oldható fel (külső hivatkozás, image-ref, endpoint), csak **WARN** |
| 2 | **Lógó hivatkozás (TC8/2)** — a 2./3. szekció minden tétele létező 1. szekciós receptre (`R-ID`) hivatkozik-e, és van-e egyáltalán hivatkozása | **FAIL**. A nem hivatkozott recept **WARN** |
| 3 | **Titok-check (TC8/3)** — bekerült-e TC5 szerint tiltott credential | **FAIL** biztos mintánál (PAT/kulcs-prefix, privát kulcs blokk, `oc login --password`, `docker login -p`); platform-szó + credential-szó egy sorban csak **WARN** |
| 4 | **`<field:f_last_run>` marker (TC4)** — minden recept és 2./3. szekciós tétel kap-e markert, és melyik avult el | Hiányzó marker: **FAIL**. Elavult (`--stale-after`): **WARN** → kérdés a `doc-sync-questions.md`-be |
| 5 | **Kötelező riport-sor (TC9/TR3)** — a 2. és 3. szekció elején ott van-e a `**<field:f_required_report>:**` sor | **FAIL**, ha hiányzik valamelyik szekcióból. **WARN**, ha a sor tartalmaz generáló parancsot (az a `conventions.md` dolga — duplikáció) |
| 6 | **Futtatható koordináták (TC11)** — minden receptnek van-e `<field:f_startup>` mezője; a végpontot érintőknek `<field:f_example_call>` blokkja; a 3. szekció környezeti előfeltételei hivatkoznak-e receptre | **FAIL** mindháromra — recept indítás/példa hívás nélkül nem futtatható, lógó előfeltétel mellett nem reprodukálható a teszt |
| 7a | **Tétel-részletezés (TC10/b)** — minden 2./3. szekciós táblázat-tételhez tartozik-e `### <ID>` részletező blokk, benne `<field:f_goal>` / `<sec:steps>` / `<field:f_expected_result>` | **FAIL** — a táblázatsor index, nem teszteset; blokk nélkül a tétel nem reprodukálható. Táblázatsor nélküli árva blokk: **WARN** |
| 7 | **Önhordó tételek (TC10)** — a 2./3. szekció „Mit ellenőriz" cellája nem kezdődhet spec-szekció sorszámmal (`1.2.`) és nem hivatkozhat ciklusra (`Cycle 19 …`) | **FAIL** — a más dokumentumra mutató leírás önmagában értelmezhetetlen |

**Kilépő kód:** `0` = minden kemény check PASS (WARN megengedett), `1` = legalább egy FAIL, `2` = használati hiba. **Ha a fájl nem létezik, a script `0`-val, „kihagyva" jelzéssel tér vissza** — TC6 szerint a hiánya korai ciklusban nem hiba.

**A WARN-okat nem hagyhatod figyelmen kívül**, csak nem blokkolnak: mindegyikre vagy javítás, vagy `doc-sync-questions.md` kérdés a válasz. Bukáskor (`1`) ugyanaz az **ember-vezérelt** javító hurok fut, mint a DS22-nél: a konkrét eltérés `Knn`-ként a `doc-sync-questions.md`-be, javítás, majd a kapu újrafut, amíg zöld nem lesz.

---

## A `docs-generated/test-inventory/` karbantartása (LD1–LD8, LD11)

### LD1 — Mi ez, és mi NEM

A `docs-generated/test-inventory/` a projekt **teszt-leltára**: arra a kérdésre válaszol, hogy **milyen tesztek léteznek a projektben, és mit bizonyítanak**. A doc-sync a **kizárólagos gazdája** (mint a `docs-generated/` többi fájljának); a `03b-write-test-plan`, az `as-manual-test-plan`, a `02-write-spec` és az `as-quick-flow` **csak olvassa** — előbb a kategória indexét, és csak a releváns tétel-fájlokat nyitja meg.

> **🔴 LD1/a — Ez sem futtatható forrás, és nem recept-regiszter.** Az `as-test-runner` és a `run-tests.py` a leltárt **nem olvassa**; a futtatás igazsága a `plan.md` gépi táblája (ciklus-szinten) és a `conventions.md` `## <sec:cv_test_execution>` szekciója (projekt-szinten). A leltár az **emberi és ágens-olvasható igazság** arról, hogy mi van letesztelve: **a teszteset leírása, nem a futás eredménye** (az eredmény a `test-report/`-ban és — ha be van kötve — a Testmóban él).

**A határvonal a `specs/test-conventions.md`-hez — mező-szintű tulajdon:** a leltár a **<field:f_goal> / <field:f_steps> / <field:f_expected_result>** igazsága **minden** tesztre; a `test-conventions.md` a **recept** (`<field:f_startup>`, `<field:f_example_call>`, `<field:f_prerequisite>`, `<field:f_cleanup>`, credential-pointer) igazsága a **promótált, visszatérő** elvárásokra. **Azonos mezőt a kettő nem hordoz**; ütközésnél mezőnként az adott fájl nyer. A kapcsolatot a kétirányú `R-NN` ↔ `TI-…` hivatkozás adja (LD6).

**Következmény, amit KI KELL MONDANOD:** egy **cikluson kívül** (`/as-run-tests`) írt teszt csak a **következő** doc-sync futásban jelenik meg a leltárban — addig a leltár arra a tesztre elavult.

**A quick-flow tesztjei soha nem kerülnek a leltárba (D9).** Egy quick-flow (és hibajavító quick-flow) ciklus saját tesztjeit a szűk doc-syncje a ciklus mappájának `quick-flow-tests.md` fájljába gyűjti (`test-inventory-check.py --record-quick-flow`): az új tesztfájlt egészében, egy leltározott fájl új tesztmetódusait név szerint. A leltár-kapu ezeket nem követeli (LD5/1, LD5/9), és **te sem veszed fel őket** — vázat sem írsz hozzájuk, egy érintett tételük lépései közé sem kerülnek. A Testmo-ban a `cycles/<ciklus>/automated` mappa esetei.

**Szerkezet (LD1):**

```text
docs-generated/test-inventory/
  unit/                        ← kategóriánként egy mappa, a `conventions.md` kategória-nevével
    unit-inventory.md          ← a kategória GENERÁLT indexe (azonosító, cím, cél, tesztfájl, állapot)
    TI-U-0001.md               ← tételenként egy fájl: `# TI-U-0001 — <cím>` + az LD2 adatlap
    TI-U-0002.md
  integration/
    integration-inventory.md
    TI-I-0001.md
  manual/                      ← a kézi (minta nélküli) kategória — LD11
    manual-inventory.md
    TI-M-0001.md
```

- **Az azonosító `TI-<PREFIX>-NNNN`.** A `PREFIX` a kategória rövid neve: a `conventions.md` `### Tesztfájl-helyek` táblájának `Prefix` oszlopa (például `unit` → `U`, `integration` → `I`, `e2e-dev` → `E2E-DEV`). **A prefix megállapodás a felhasználóval** — a `00` beállításkor vagy itt, ha új kategória jelenik meg, javasolsz egyet, és a felhasználó jóváhagyja. Csupa nagybetű, számjegy és kötőjel; nagybetűvel kezdődik; **két kategória prefixe nem ütközhet** (kis- és nagybetűtől függetlenül) — a kapu méri.
- **A sorszám kategóriánként fut, `0001`-től**, négy számjegyen, hézag nélkül.
- **Az indexet a kapu írja** (`--write-index`) a tétel-fájlokból — kézzel nem szerkeszted; ha egy tétel változik, a saját fájlja változik, és az index újragenerálódik.
- **A minta nélküli kategória kézi** (`manual`, a táblában `Glob: —`): a felderítés nem keres hozzá fájlt; a tételeit az LD11 szerint veszed fel.

### LD2 — A tétel adatlapja (KÖTELEZŐ formátum)

**Minden tétel-fájl ezt hordozza** — a `test-inventory-check.py` 3. checkje tételesen méri:

```md
<!-- INCLUDE:lang/08-doc-sync.md#LD2-tl-adatlap-vaz -->
```

- **`<field:f_environment>`:** pontosan `local` vagy `remote`. Ez **nyelvfüggetlen literál** (EV8): a `test-runs/<kategória>/<időbélyeg>/<env>/<TI-…>/` útvonal-szegmensre joinol, tehát a projekt-nyelvi alak két néven hasítaná szét az eredmény-fát.
- **`<field:f_steps>`:** a lépések **konkrét parancsot/hívást és konkrét elvárt értéket** tartalmaznak (az `as-manual-test-plan` `TG-NN` csoportjainak sűrűségével) — **nem** viselkedés-szintű összefoglaló. Egy „a teszt ellenőrzi a bejelentkezést" sor nem reprodukálható, tehát értéktelen.
- **Lépésenként az elvárás és a tesztek.** Minden lépés alatt, mélyebbre húzva, két sor áll: `- **<field:f_expected_result>:**` (ennek a lépésnek az eldönthető elvárása) és `- **<field:f_step_tests>:**` (a lépést ellenőrző teszt(ek) pontos neve, ahogy a tesztfájlban és az eredmény-riportban áll: a metódus neve, backtickben, vesszővel). A tétel-szintű `<field:f_expected_result>` mező ilyenkor elhagyható, vagy csak azt mondja, ami minden lépésre igaz. **A lépéseket a tesztfájlból vezeted le:** a futtató parancs által kijelölt **minden** tesztmetódus valamelyik lépés `<field:f_step_tests>` sorában áll; ha egy teszt olyat ellenőriz, amit egyik lépés sem ír le (például a „default deny" nyitott fele), új lépés kell neki. Így a Testmo-esetben minden lépésnek saját elvárása van, és egy piros tesztből látszik, melyik lépés bukott el. A kapu 9. ellenőrzése méri (LD5/9); a hiányzó tesztet és az elírt nevet is megfogja.
- **`<field:f_run_command>`:** a **szelektoros** futtatás egy sorban (csak ezt az egy tesztet futtatja). Ez a mező joinol a felderítéshez: a kapu 1. checkje ebből olvassa ki, melyik tesztfájlról van szó; a validálás DoD-kapuja és a Testmo ebből a szelektorból tudja a teszt nevét. **A kézi tételnek nincs** (LD11).
- **`<field:f_recipe>`:** `R-NN` hivatkozás a `test-conventions.md`-be, vagy `—`. Üresen hagyni nem opció (a kapu a mező **hiányát** fogja meg, a `—` legitim érték). A kézi tételnek nem kötelező.
- **`<field:f_last_run>`:** dátum + `local`/`remote` — **nem eredmény**, hanem annak jele, mikor bizonyult utoljára igaznak a leírt parancs. Ez a konkrét parancs és literál host vállalt kockázatának mitigációja (LD7).
- **`<field:f_source_cycle>`:** melyik ciklus hozta létre a tesztet. `<status:retired>` tételnél ez az **egyetlen** kötelező mező a jelölés mellett.

**Kalibrációs minta** (a padló önmagában nem termel részletet — a mintát a **sűrűségéért** másold, ne a témájáért):

```md
<!-- INCLUDE:lang/08-doc-sync.md#LD2-tl-adatlap-pelda -->
```

### LD3 — Azonosító-életút

- A `TI-<PREFIX>-NNNN` **projekt-szintű**, és **soha nem hasznosítod újra**; a fájl neve maga az azonosító (`TI-U-0007.md`).
- A **meglévő tételt nem írod át** más számra: a join (a `test-runs/<TI-…>/` eredmény-mappa, a `TG-NN` csoport-fejléc, az `R-NN` visszahivatkozás, a terv `TI-…` hivatkozásai, a Testmo-eset) **szó szerinti egyezésre** épül — ugyanaz a szabály, mint a `TS-NN` és az `AF-NN` azonosítóknál.
- Tesztfájl **átnevezése, mozgatása vagy átírása NEM** változtatja meg az azonosítót; ilyenkor a `<field:f_run_command>`-ot javítod.
- **Kategóriát váltani nem lehet** (a prefix a kategóriáé): a régi tétel `<status:retired>`, az új kategóriában új szám, és a régi tétel megnevezi az utódját.
- **Kivezetett teszt tétele `<status:retired>` jelölést kap, és a fájlja MARAD** (audit-nyom) — a jelölés mellé az indoklás és a kivezető ciklus:

```md
<!-- INCLUDE:lang/08-doc-sync.md#LD3-retired-jeloles -->
```

**Ezért nem hézagos a sorszámozás:** a kapu 2. checkje hézagot talál, ha egy tétel-fájlt `<status:retired>` jelölés helyett **kitöröltél**.

### LD4 — A karbantartás menete (minden doc-sync futásban)

1. **Sorold fel a ciklus tesztjeit** két forrásból: a `test-report/` **tényleges** tartalmából (mi futott le — ez a bizonyíték) és a `plan.md` `<sec:plan_test_scenarios>` `TS-NN` blokkjaiból (mi készült el). Egyszerűsített flow-nál a `spec.md` teszt-stratégiája és a `tasks.md` teszt-lépései adják ugyanezt. A kézi tesztterv `TG-NN` csoportjai az LD11 szerint.
2. **Vezesd át a leltárba** — háromféle művelet, tételenként: **új tétel** (a kategória következő szabad számával, új fájlban), **meglévő frissítése** (jellemzően a `<field:f_last_run>` bumpolása és a lépések pontosítása, a tétel saját fájljában), vagy **`<status:retired>` jelölés**. **Egy újrahasznált teszt soha nem kap új tételt:** amire a `plan.md` `TI-…`-vel hivatkozik (a `<sec:regression_impact>` `TI` oszlopa, a `<sec:spec_coverage>`, a `(bővítés: TI-…)` fájl-fejléc — 03b, TR1–TR4), az a **meglévő** tétel frissítése: a futás, a bővítésnél az új lépések; egy bővített fájl új esete a fájl meglévő tételébe kerül, vagy — ha a futtató parancsa külön szelektorral fut — új tételként, a fájl meglévő tételei mellé. Egy `TS-NN` / `TC-NN`, amely egy meglévő tétellel azonos tesztet ír le, az a meglévő `TI-…` — ne vedd fel még egyszer.
3. **A nem verifikált adatot NE írd be.** Ha egy tétel célja, lépése vagy elvárt eredménye a tesztfájlból és a bizonyítékból sem derül ki egyértelműen, az **kérdés a `doc-sync-questions.md`-be** (a TC3 verifikációs szabály mintájára) — **találgatni tilos**:

```md
<!-- INCLUDE:lang/08-doc-sync.md#LD4-leltar-kerdes -->
```

4. **Bumpold a `<field:f_last_run>`-t** azokon a tételeken, amelyek ebben a ciklusban **tényleg** futottak (a `test-report/` a bizonyíték) — máson ne.
   **A régi alakú tételt átírod**, amikor hozzányúlsz (új lépés, `<field:f_last_run>`-bump, frissítés): egyetlen `<field:f_expected_result>` mező helyett lépésenkénti elvárás és `<field:f_step_tests>` sor (LD2). Amihez a ciklus nem nyúl, az maradhat; a kapu WARN-nal jelzi.
5. **A leltár a `doc-sync-plan.md` KÜLÖN, pipálható sorait kapja** (per-fájl terv, DS-minta): tételenként egy sor (új / frissített tétel-fájl), és minden `<status:retired>` jelölés is külön tervsor, hogy a felhasználó lássa és pipálja, mielőtt megtörténik.
6. **Az index:** a tétel-fájlok után a kapu `--write-index` kapcsolóval fut (LD5) — az index kézzel nem készül.

### LD5 — A leltár saját kapuja (`test-inventory-check.py` — szkriptelt)

A DS22 magkapu a `docs-generated/` mappa **halmaz-** és **marker**-egyezését méri, a leltár **teljességét** viszont nem tudja — ahhoz a repó tesztfájljait kell felderíteni. Ezért a leltárnak **saját kapuja** van, és az **teljesen szkriptelt**: nincs benne LLM-ítélet, ezért **ne grepelj kézzel**, futtasd a scriptet.

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/test-inventory-check.py --write-index \
  --project-root . \
  --conventions conventions.md \
  --test-conventions specs/test-conventions.md
```

**A check-ek:**

| # | Mit ellenőriz | Blokkol? |
|---|---|---|
| 0 | **Kategória-prefixek (LD1)** — minden kategóriának van prefixe a `conventions.md` táblájában, helyes alakú, és két kategóriáé nem ütközik | **FAIL** → prefix-javaslat a felhasználónak (`Knn`) |
| 1 | **Felderítés ↔ leltár halmaz-egyezés (LD5/1)** — a `conventions.md` `### Tesztfájl-helyek` globjaival felderített MINDEN tesztfájlhoz tartozik legalább egy tétel, és minden élő, nem kézi tétel `<field:f_run_command>`-ja **létező** fájlra mutat | **FAIL** mindkét irányban, a hiányzó elem tételes felsorolásával (a hiányzó fájlhoz bemásolható váz, a kategória következő számával) |
| 2 | **Azonosító és számozás (LD5/2)** — a fájl neve az azonosító, a prefix a mappa kategóriájáé, a sorszám kategóriánként hézagmentes és egyedi; a leltár gyökerében nincs fájl | **FAIL** — a hézag azt jelenti, hogy egy tétel-fájl `<status:retired>` jelölés helyett kitörlődött |
| 3 | **Kötelező mezők (LD5/3)** — az LD2 adatlap elemei minden tételen (a kézin futtató parancs és recept nélkül) | **FAIL** |
| 4 | **Kategória-érvényesség (LD5/4)** — a tétel mappája a `conventions.md` szótárából és táblájából van | **FAIL** |
| 5 | **`<field:f_environment>`-érték (LD5/5)** — pontosan `local` vagy `remote` (EV8 literál) | **FAIL** |
| 6 | **Kétirányú `R-NN` join (LD5/6)** — lásd LD6 | **FAIL** — az egyoldalú hivatkozás is bukás |
| 7 | **Elavult cél-host (LD5/7)** — lásd LD7 | **WARN** (`exit 0`) → kérdés a `doc-sync-questions.md`-be |
| 8 | **Az index (LD1)** — minden kategória `<kategória>-inventory.md` fájlja egyezik a tétel-fájlokból generálttal | **FAIL** → a kapu `--write-index`-szel |
| 9 | **A lépések és a tesztek (LD5/9)** — a lépésenkénti alakú tételnél a futtató parancs által kijelölt minden tesztmetódus valamelyik lépés `<field:f_step_tests>` sorában áll, és a sor csak létező tesztet nevez (több, szelektor nélküli tétel egy fájlon együtt fedi le a fájlt) | **FAIL** a kimaradó és az ismeretlen tesztre; a régi alakú (egyetlen `<field:f_expected_result>` mezős) tétel **WARN** |

**Kilépő kód:** `0` = minden kemény check PASS (WARN megengedett), `1` = legalább egy FAIL, `2` = használati hiba. **Ha a `docs-generated/` mappa nem létezik**, a script `0`-val, „kihagyva" jelzéssel tér vissza (a bootstrap még nem futott le); **ha a mappa létezik, de a leltár nem**, az **FAIL** — a leltár a mappa kötelező része (LD8).

**A régi, egyfájlos leltár** (`docs-generated/test-description.md`): a kapu megáll. Visszafelé kompatibilitás nincs — az átalakítás: a kategóriák prefixe a `conventions.md` táblájába (a felhasználóval megállapodva), majd `test-inventory-check.py --migrate`. Ez kategória-mappákra bontja a tételeket az új azonosítókkal, átírja a `specs/test-conventions.md` hivatkozásait, megírja az indexeket, és törli a régi fájlt; a régi → új azonosító párokat kiírja (egy nyitott ciklus `plan.md`-jének vagy `manual-test-plan.md`-jének régi hivatkozásait ezek szerint javítod).

> **`TI-EXEMPT` felmentő lista NINCS.** A hatókör szűkítése **kizárólag** a `conventions.md` `### Tesztfájl-helyek` glob-deklarációjában történik — ez az egyetlen szabályozott kiskapu. Ha egy tesztfájl-halmaz szándékosan kimarad a leltárból, a glob-ot kell szűkíteni, a felhasználóval egyeztetve.

**Bukáskor (`1`)** ugyanaz az **ember-vezérelt** javító hurok fut, mint a DS22-nél: a konkrét eltérés `Knn`-ként a `doc-sync-questions.md`-be, javítás, majd a kapu újrafut, amíg zöld nem lesz.

### LD6 — Kétirányú join a `test-conventions.md`-vel (a mező-szintű tulajdon mitigációja)

Ha egy tételhez tartozik recept, akkor **mindkét irányban** látszania kell:

- a tétel a `**<field:f_recipe>:**` mezőben az `R-NN`-re mutat, **és**
- a `test-conventions.md` `### R-NN` adatlapja a `**<field:f_inventory_items>:**` mezőben visszamutat a `TI-…`-re.

A kapu 6. checkje **mindkét irányt** méri (a `TS5` kétirányú `DoD-NN` ↔ `TS-NN` lefedettség mintájára). **Egyoldalú hivatkozás → bukás** — mert egy néma átfedés pontosan az a hibaosztály, ami miatt az `RP1` a három helyen élő útvonal-szabályt megszüntette.

**Mit jelent ez a TC10/b részletező blokkra:** a `test-conventions.md` TC10/b blokkjába **NE írd be újra** a lépéseket, ha a tesztnek van leltár-tétele — hivatkozz a `TI-…`-re. A leltár pedig **NE ismételje meg** az `<field:f_startup>`, `<field:f_example_call>`, `<field:f_prerequisite>` és `<field:f_cleanup>` mezőket. A két artefaktum ugyanazt a tesztet **említheti**, de **egyetlen mezőt sem duplikál**.

### LD7 — Frissesség (a vállalt kockázat mitigációja)

A döntés (konkrét parancs és literál host a leltárban) egy vállalt kockázattal jár: egy port- vagy host-váltás **csendben** hagy elavultat. Két mitigáció él:

1. A `**<field:f_last_run>:**` **kötelező** minden élő tételen (dátum + `local`/`remote`).
2. A kapu 7. checkje összevetést végez: a tételek parancsaiban szereplő **cél-hostok** a `conventions.md`-ben deklarált környezetek részhalmazát adják-e. Ha egy tétel olyan hostra hív, amit a projekt már nem deklarál, a kapu **WARN**-t ad a tétel azonosítójával — és **te kérdést teszel** a `doc-sync-questions.md`-be (a WARN-t nem hagyhatod figyelmen kívül: vagy javítás, vagy kérdés).

### LD8 — Bootstrap és mappa-index

**(a) Mappa-index (DS21).** A `docs-generated/README.md` egy index-sort kap a `test-inventory/` mappára — a DS21 **halmaz-egyezés** kapu különben elbukik (a `ds22-gate-check.py` a mappa **tényleges** `.md` fájljait és almappáit veti össze a README bejegyzéseivel). A tétel-fájlok és a kategória-indexek nem kapnak külön README-sort: a kategória indexe sorolja őket.

**(b) A bootstrap FÜGGETLEN a `system-overview.md` ágától** (a `test-conventions.md` mintájára): a leltárnak akkor is le kell futnia, ha a `docs-generated/` most születik, **és** akkor is, ha a mappa már létezik, de a leltár még nem. **Bootstrapkor a felderítés adja a vázakat** (a `conventions.md` globjaival, kategóriánként `0001`-től), a **leírásokat viszont a felhasználóval kell kitölteni** — a tesztfájl neve nem mondja meg, mit bizonyít a teszt, és **találgatni tilos** (TC3). Ha egy kategóriának nincs még prefixe, ugyanebben a kérdésben javasolsz egyet. A vázakat, a prefixeket és a hiányzó adatokat egy `Knn` kérdésben, **egy körben** kínáld fel.

> **A TC6 „ne hozz létre üres vázat" szabály itt NEM érvényes.** A `test-conventions.md` promóció-alapú, ezért a hiánya korai ciklusban jogos; a leltár viszont a **felderítésből** teljes, tehát ha van egyetlen deklarált tesztfájl is, a leltárnak léteznie kell. Ha a projektnek egyáltalán nincs tesztfájlja, a `conventions.md` `### Tesztfájl-helyek` táblája üres — ilyenkor a kapu sem keres semmit.

### LD11 — A kézi tesztek: válogatás a felhasználóval

A kézi teszt (`manual` kategória, `TI-M-…`) **nem** a felderítésből kerül a leltárba — nincs fájlja —, és **nem is minden**: a kézi tesztterv (`manual-test-plan.md`) `TG-NN` csoportjai egy ciklus ellenőrzései, a legtöbbet egyszer hajtják végre. A leltárba csak a **visszatérő** kézi teszt kerül (például egy kiadás előtti ellenőrzés), és erről a felhasználó dönt:

1. Ha a ciklusnak van `manual-test-plan.md`-je, a csoportjait felsorolod egy `Knn` kérdésben — csoportonként a javaslatoddal (*visszatérő* / *egyszeri*) és egy mondat indokkal (a `test-conventions.md` TC12 promóciós kérdésének mintájára):

```md
<!-- INCLUDE:lang/08-doc-sync.md#LD11-kezi-promocio -->
```

2. A jóváhagyott csoportból `TI-M-NNNN` tétel lesz a `manual/` mappában: a csoport lépései (a hívással és az elvárt értékkel lépésenként), a cél, az elvárt eredmény, a környezet, az `<field:f_last_run>` (a kézi végrehajtás dátuma, ha volt), a forrás-ciklus és a `**<field:f_source_group>:** TG-NN` (a csoport, amelyből lett — a Testmo-plugin ebből jelöli a ciklus kézi esetét átemeltnek, így a teszt egy élő esettel él). **Futtató parancs és recept nincs.**
3. **Egy csoport, amely egy meglévő `TI-M-…` tételre hivatkozik** (a csoport fejlécében — `as-manual-test-plan`, MG12), az a meglévő tétel frissítése, nem új tétel.
4. Ha a `conventions.md` táblájában még nincs kézi kategória, a felvételével együtt (`| manual | — | M |`, a prefix a felhasználóval megállapodva) kérdezed — a `conventions.md` módosítása itt kivételesen a doc-sync dolga, a felhasználó jóváhagyásával.


---

## Objektív konzisztencia-kapu (DS22) + kapu-bukás kezelése (DS10)

A végrehajtás után **kötelező** lefuttatni a kétrétegű, projektfüggetlen kaput. A magkapu **objektív/determinisztikus** (grep, halmaz-összevetés, leltár-párosítás, marker-olvasás) — nincs benne „ítéld meg, jó-e a szöveg", ezért a Réteg 1-et **szkript végzi, nem te grepelsz kézzel**.

### Réteg 1 — mindig futó, generikus magkapu (`ds22-gate-check.py`)

Futtasd a `ds22-gate-check.py`-t a `docs-generated/` mappára. A telepítő a platform-specifikus scripts-mappába másolja (a cycle-status mintájára): Antigravity-nél `.agents/scripts/`, Claude Code-nál `.claude/scripts/`, Cursornál `.cursor/scripts/`, Copilotnál `.github/scripts/`, Codexnél `.codex/scripts/`.

```bash
python3 <platform-scripts-mappa>/ds22-gate-check.py docs-generated/ \
  --rename <régi-név>=<új-név> \
  --marker cycle-NN \
  --changed-file <a ténylegesen módosított fájl neve, ismételhető> \
  --spec-file specs/cycle-NN-<cycle-name>/spec.md \
  --plan-file specs/cycle-NN-<cycle-name>/plan.md
```

- **`--rename`**: a régi→új névpárok a ciklus **DEKLARÁLT** átnevezéseiből jönnek (roadmap/`spec.md`; pl. a cycle-16 neve literálisan `rename-init-cache-to-init-hash` → `init-cache=init-hash`) — **NEM diff-találgatásból** (DS24b). Ha egy átnevezés nincs deklarálva, **nincs auto-következtetés** — nem adsz meg `--rename`-t rá. A szkript automatikusan kihagyja a történeti szekciókat (`CHANGELOG.md` teljes egészében, `design-drift.md` „Lezárt eltérések" szekciója).
- **`--marker` / `--changed-file`**: a `doc-sync-plan.md` alapján ténylegesen módosított fájlokat add meg — a szkript ellenőrzi, hogy a fejléc-blokkjuk az aktuális `cycle-NN`-t mutatja-e (DS17). Az érintetlen fájlokat **ne** add meg (azok maradhatnak korábbi markerrel, ha a plan „nincs teendő" tétele ezt igazolja).
- A szkript emellett **informatív** (nem blokkoló) összegzést ad a `docs-generated/`-ben talált mermaid-blokkok számáról — ez segít neked eldönteni a 2. pontot (lásd lent), de a tényleges pairing-döntést te hozod.

A szkript a 4 originális checkből 3-at teljesen lefed (kemény PASS/FAIL):
1. Rename-maradvány (a fenti `--rename` alapján).
3. Mappa-index halmaz-egyezés (DS21) — a `docs-generated/` tényleges fájllistája **==** a `README.md` bejegyzései.
4. Coverage-marker bump (DS17) — a fenti `--changed-file` alapján.

**5/6. Technikai szerződés- és környezet-mentesség (DS23/DS25).** Ugyanaz a hibaminta, mint a KX3 a spec→plan átadásnál, csak spec/plan → `docs-generated` irányban: az `as-doc-sync-planner` „sebészi patch" elve (ne írj újra, csak a változó szekciót) tömörítésbe fordul, ha semmi nem kényszeríti ki a szó szerinti átvételt — egy kidolgozott config-tábla, log/esemény-JSON-séma vagy hibakód-tábla a specben simán **néma veszteség** lesz, mert a bootstrap/reconciliation csak egy összefoglaló mondatot ír helyette. Ugyanígy vész el a plan `Környezeti koordináták` (KO1) táblája — URL-ek, portok, teszt-userek —, aminek pedig kijelölt otthona kellene legyen valahol a `docs-generated/`-ben, különben a doksi önmagában nem elég a rendszer lokális futtatásához/eléréséhez. A `--spec-file`/`--plan-file` mellett a szkript:
- **DS23** — a spec.md kidolgozott technikai szerződés-blokkjait (YAML/JSON config, log/esemény-séma, hibakód-tábla) horgonyokra bontja (ugyanaz a technika, mint a `V1` az `analyze-gate-check.py`-ban), és megnézi, landoltak-e **valahol** a `docs-generated/`-ben — nem kell egyetlen fájlba, mert a helyes cél (`architecture.md` vagy egy komponens-specifikus doksi, pl. `redis-usage.md`) döntés kérdése, azt te hozod meg a tervben.
- **DS25** — a plan `Környezeti koordináták` táblájának minden nem-titok értékét (URL, port, elérési út, dev teszt-user — TC5 szerint ezek **megengedettek**) megkeresi a `docs-generated/`-ben; jelszó/secret/token jellegű sorokat a szkript **kihagyja** (azoknak pointerre kell hivatkozniuk, nem nyers értékre).

**Bukásnál a teendő ugyanaz, mint minden Réteg 1 checknél:** a hiányzó szerződés/koordináta a `doc-sync-plan.md` egy tervsorává válik (jellemzően az `architecture.md`-be, ha technikai szerződésről van szó), a fő ágens beilleszti, majd a kapu újrafut.

A **2. pontot** (minden forrásbeli ábra átkerült-e — DS7) a szkript csak informatív blokk-számlálással segíti; a tényleges leltár → cél-párosítást (van-e minden forrás-ábrának párja a kimenetben, bináris/`.drawio` → link + PNG) **neked kell eldöntened** — ez a Réteg 1 egyetlen olyan pontja, ami valódi (bár egyszerű) egyeztetési ítéletet igényel, nem tiszta halmaz-művelet. (A számozás szándékosan követi a fenti eredeti 1–4-es listát, a 2. pont kimarad a szkriptből.)

A szkript kilépő kódja (`0` = mindhárom kemény check PASS, `1` = legalább egy FAIL) + a 2. pont saját ellenőrzésed alapján dől el, hogy a kapu összességében PASS-e.

**A `doc_sync_scan` pont** a magkapu zöldje után fut (lásd *Plugin-pontok*); a `FAIL_*`-ja a lenti ember vezette javításhoz kerül.

### Réteg 2 — feltételes, deklaráció-vezérelt kereszt-ellenőrzés

**HA** a `conventions.md` `## <sec:cv_references>` szekciója megad egy API-leírót (openapi/swagger/stb.), **AKKOR** a doc-sync összeveti vele a generált interfész/endpoint-leltárt. **Ha nincs deklarálva → ezt a check-et KIHAGYOD, nem blokkol.** (Ezért a `system-overview.md` „endpoint-leltár" szekciója is feltételes.)

### Kapu-bukás → ember-vezérelt javító hurok (DS10)

A kapu **nem** önjavító subagent-hurok (mint a 05/07/09), és **nem is** hurok nélküli. Ha a magkapu **bukik**:
1. A konkrét eltérés a **`doc-sync-questions.md`-be** kerül új `Knn`-ként (determinisztikus eltérés, nem „talán jobb így").
2. A **fő ágens kérdez** / a user dönt vagy javít.
3. Az **érintett `doc-sync-plan.md` terv-tételek + a kapu újrafutnak** → ismétlés, amíg a kapu **zöld** nem lesz (vagy a user explicit leállítja).
4. **Hurok-korlát:** a kapu-javítás emberi döntésre vár (nincs runaway-kockázat); per-eltérés a `doc-sync-questions.md` naplózza, hányadszor kerül vissza ugyanaz.

> **A doc-sync NEM negyedik önjavító hurok.** Külön kategória: **objektív kapu (DS22) + ember-vezérelt javítás (DS10)**, nem LC1–LC4-stílusú subagent-önjavító hurok. A három önjavító hurok (analyze/validate/review) marad **három**.

---

## Kérdés-kezelés (DS10/DS12) — `doc-sync-questions.md`

**Minden döntési pontot és kapu-bukást** azonnal ide kell felvenni új `Knn`-ként, **mielőtt** a felhasználónak feltennéd. A **fő ágens kérdez** egyenként (a subagent nem kérdez közvetlenül).

**Alapszabály: a listából soha nem törlünk. Lezárt kérdést csak `[x]`-szel jelölünk** — a szöveg és a döntés megmarad.

**Iterációs szabályok:**
1. Ha van `[ ]` kérdés, tegyél fel **egyet**, várj a válaszra. Ne zúdítsd rá egyszerre az összeset. **A válaszod végén kötelezően helyezz el egy közvetlen, kattintható linket a `doc-sync-questions.md`-re.**
2. Megválaszolt kérdés → `[x]` + egysoros összefoglaló (`→ ...`), a döntés átvezetve az érintett doksiba és a `doc-sync-plan.md`-be.
3. Új kérdés a lista végére, a következő `Knn` számmal.
4. **Nyitott `[ ]` kérdésnél a fázis MEGÁLL** — ne lépj tovább a válasz nélkül.

**Struktúra** (ha még nem létezik, hozd létre, ezzel a címsorral, alatta a lenti kérdés-listával):
```md
<!-- INCLUDE:lang/08-doc-sync.md#doc-sync-questions-cim -->
```

<!-- INCLUDE:shared/questions.md#questions-form -->

---

## Fejléc-blokk minden generált doksin (DS17)

A generált doksik **nem** kapnak `<status:draft>→<status:done>` életciklust. Helyette minden generált doksi egy rövid **fejléc-blokkot** kap a fájl elején:

```md
> **<field:f_covered>:** cycle-NN-ig · **<field:f_last_updated>:** cycle-NN (YYYY-MM-DD) · **<field:f_generator_scope>:** <mi alapján tartandó konzisztensen — mit fed le ez a fájl>
```

- A `<field:f_generator_scope>` mező egyúttal az érintettség-szabály (DS24e) bemenete: ebből tudja a planner, hogy egy ciklus érinti-e a fájlt.
- A „konzisztens-e" garanciát a **fázis-kapu** (DS22) adja minden ciklusban, nem egy státuszmező.
- A coverage-markert **csak a ténylegesen módosított** fájlokon bumpolod (DS22 Réteg 1 / 4. check).

---

## Sablonok (DS24a) — kitöltendő váz + kész mini-példa

Az alábbi literál sablonokat **kitöltöd**, nem nulláról komponálod. A **bootstrap és az inkrementális ág ugyanezeket** használja.

### `doc-sync-plan.md` tétel

Minden tétel egy sor + (a `<status:op_reconciliation>`/`<status:op_new>` tételeknél) a subagent kész **csereszöveg-blokkja** ugyanoda beírva. **A csereszöveget is a fájlba írod** (nem csak a memóriádban tartod) — így egy megszakadt futás resume-ja (DS10) a fájlból újra tudja alkalmazni, a plannert nem kell újrafuttatni.

**Váz:**
```md
<!-- INCLUDE:lang/08-doc-sync.md#DS10-doc-sync-plan-vaz -->
```
**Kész példa:**
```md
- [ ] docs-generated/system-overview.md — reconciliation — az „Init-hash flow" szekvencia frissítése az /init-hash endpointra; régi /init-cache ábra lecserélve (scope: token-init flow)
- [ ] docs-generated/CHANGELOG.md — új — cycle-16 bejegyzés: /init-cache → /init-hash átnevezés (scope: token-init flow)
- [ ] docs-generated/architecture.md — nincs teendő — a build/deploy nem változott a cycle-16-ban (scope: build/ops)
```

### Fejléc-blokk (DS17)

**Váz:** lásd fent. **Kész példa:**
```md
<!-- INCLUDE:lang/08-doc-sync.md#DS17-fejlec-blokk -->
```

### `CHANGELOG.md` bejegyzés (DS15)

**Váz:**
```md
<!-- INCLUDE:lang/08-doc-sync.md#DS15-changelog-vaz -->
```
**Kész példa:**
```md
## cycle-16 — init-cache átnevezése init-hash-re (2026-06-04)

**Mi változott a működésben:** a token-init endpoint `/init-cache` → `/init-hash`; a kérés/válasz formátum változatlan.
**Mi változott a doksikban:** system-overview.md (token-init flow szekvencia + állapotmodell), design-drift.md (a HLD `/init-cache` ↔ as-built `/init-hash` eltérés „Lezárt eltérések"-be).
**Átnevezések:** `init-cache` → `init-hash` (endpoint + minden alakváltozat).
```

### `system-overview.md` váz

```md
<!-- INCLUDE:lang/08-doc-sync.md#DS-system-overview-vaz -->
```

### `design-drift.md` tétel (DS20)

**Váz:**
```md
<!-- INCLUDE:lang/08-doc-sync.md#DS20-design-drift-vaz -->
```
**Kész példa:**
```md
## Aktív eltérések
- **token-exchange-mód** — Terv: a HLD RFC 8693 token exchange-et ír. As-built: legacy Keycloak `subject_issuer`. Indok: a legacy IdP nem támogatja az RFC 8693-at (POC-korlát).

## Lezárt eltérések
- **init-endpoint-név** — Terv: HLD `/init-cache`. As-built: `/init-hash` (cycle-16). Lezárva: a HLD frissítendő; a rendszer az `/init-hash`-t használja.
```

### `specs/test-conventions.md` (TC2)

**Váz** — egy kötelező **`## <sec:coordinates>`** blokk a fájl elején (TC13), utána pontosan három **számozott** szekció (a 2./3. az 1.-re hivatkozik), végül egy opcionális, **nem számozott** `## <sec:not_promoted>` appendix (TC12):
````md
<!-- INCLUDE:lang/08-doc-sync.md#TC2-test-conventions-vaz -->
````

> **Minden táblázatsorhoz tartozik egy `### <ID>` részletező blokk** (TC10/b) — a táblázat az index, a blokk a teszteset. A TC8 kapu ellenőrzi, hogy egyik tételnek sincs hiányzó blokkja, és hogy a blokkban ott a <field:f_goal> / <field:f_steps> / <field:f_expected_result>.

> A **<field:f_required_report>** sor mindkét szekcióban kötelező (a TC8 kapu ellenőrzi). **Csak az artefaktum nevét és a forrás-hivatkozást tartalmazza — a generáló parancsot NEM** (az a `conventions.md` dolga, TC1: nem duplikálunk). Ha a projekt tudatosan nem generál riportot, a sor értéke `nincs — a conventions.md szerint a riport-generálás nem kötelező`.

**Kész mini-példa (1. szekció egy tétele):**
````md
### R03 — Keycloak dev image build + deploy
- **Hol van:** `infra/keycloak/` · image: `nexus.example.local/dev/keycloak:latest` · namespace: `dev-auth`, pod: `keycloak-0`
- **Elérés:** `https://keycloak-dev.example.local` · health: `/health/ready`
- **Teszt-userek / paraméterek:** `test-user` / `Test123!` (scope: `profile openid`), realm-admin: `admin` / `admin` (dev realm), client-id: `demo-app`
- **Parancsok:**
  ```bash
  podman build -t nexus.example.local/dev/keycloak:latest infra/keycloak/
  podman push nexus.example.local/dev/keycloak:latest
  oc -n dev-auth rollout restart statefulset/keycloak && oc -n dev-auth rollout status statefulset/keycloak
  ```
- **Példa hívás:**
  ```bash
  curl -s -X POST "https://keycloak-dev.example.local/realms/demo/protocol/openid-connect/token" \
    -d "grant_type=password&client_id=demo-app&username=test-user&password=Test123!"
  ```
- **Előfeltétel / sorrend:** `oc login` megtörtént (a credential nem itt van — TC5 pointer: a csapat vault-jában); a restart után a health `ready`-t ad, csak utána futhat bármely I-tétel
- **Hatókör:** `osztott-remote` — a dev klasztert más is használja
- **Leltár-tételek:** TI-E2E-0014, TI-E2E-0018
- **Utolsó futás:** cycle-29
````

### `docs-generated/test-inventory/` (LD1)

**Szerkezet** — kategóriánként egy mappa; benne tételenként egy `TI-<PREFIX>-NNNN.md` fájl az `LD2` adatlapjával, és a kategória **generált** indexe (`<kategória>-inventory.md` — a `test-inventory-check.py --write-index` írja, kézzel nem). A szerkezet ábrája az `LD1`-ben, a tétel-adatlap váza és a kalibrációs minta az `LD2`-ben, a `<status:retired>` jelölés alakja az `LD3`-ban, a kézi tétel az `LD11`-ben.

### `docs-generated/README.md` index-sor (DS21)

**Váz:**
```md
<!-- INCLUDE:lang/08-doc-sync.md#DS21-readme-index-vaz -->
```
**Kész példa:**
```md
- `system-overview.md` — As-built működési áttekintés (képességek, flow-k, állapot). A doc-sync (08) tartja karban minden ciklusban.
- `architecture.md` — „Hogyan épül/fut": komponensek, build, deployment. A doc-sync (08) gazdája.
- `CHANGELOG.md` — Részletes, inkrementális ciklus-változásnapló. A doc-sync (08) bővíti.
- `design-drift.md` — A megvalósult rendszer eltérései a HLD/LLD tervtől. A doc-sync (08) karbantartja.
```

---

## Commit + továbblépés a 09-re (1.13)

<!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

A kapu zöldre futása után — **és csak akkor, ha a TC12 promóciós ajánlatra — és `manual-test-plan.md` mellett a kézi tesztek LD11 kérdésére — megjött a válasz** (nyitott `[ ]` promóciós kérdéssel a fázis nem zárható le):

0. **Az `after_doc_sync` pont** (lásd *Plugin-pontok*; `exit 2`-nél nincs commit, ember dönt).
1. **Commit** — a záró üzenet `phase-commit.py --phase 08` hívása végzi, a *Fázis-záró commit* szerint: előtte a verzió-bélyeg (`alespec-version.py --stamp … --phase 08-doc-sync`), utána a `docs-generated/`, a módosított README-k, a `specs/test-conventions.md` (ha létezik) és a ciklus mappájának fájljai, `cycle-NN: 08-doc-sync` üzenettel; újrafuttatásnál `--rerun` (az üzenet: `cycle-NN: 08-doc-sync (újrafuttatás)`). Az áthelyezett vagy bootstrap-fájlt, amelyet a script nem lát, `--add <fájl>`-lal add meg. `exit 1` → commit nélkül állt meg: a kimenet teendőjét hajtsd végre (egy idegen, nem követett `specs/` útnál törlés; `--keep <út>` csak a felhasználó jóváhagyásával), és hívd újra.

2. **Jelezd a felhasználónak a következő lépést:**
<!-- INCLUDE:lang/08-doc-sync.md#zaro-uzenet -->
   > **Helyezd el a `docs-generated/system-overview.md` (és a `doc-sync-plan.md`) közvetlen, kattintható linkjét** — a fázis saját mondatában, a `phase-commit.py` kimenete **előtt**: a script kimenete a válasz vége, utána semmi.
> **Fázishatár — kemény megállás (PE1).** A fázis a záró üzenettel (commit-azonosító + `/clear` + a következő fázis parancsa) **véget ér**. Ugyanabban a körben a következő fázisból **semmit nem kezdesz el** — a következő fázis artefaktumát létre sem hozod. Ez akkor is érvényes, ha egy **kontextus-összefoglaló / checkpoint** teendő-listája, a saját korábbi terved vagy a felhasználó egy korábbi körben adott „menjünk végig a folyamaton" mondata továbbmenetelre biztat: a skill fázishatára minden ilyen felett áll. Csak a felhasználó **erre a körre szóló, explicit** kérése írja felül. Ha mégis belekezdtél, **töröld a keletkezett fájlt**, állítsd vissza a tiszta munkafát, és jelezd.