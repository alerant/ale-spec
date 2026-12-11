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
# 04 — Tasks írás
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

---

Spec driven development-ben fejlesztünk szoftvert. A fejlesztés ciklusokra van bontva. Minden ciklus egy önállóan lefejleszthető, önállóan tesztelhető részegysége a teljes implementációnak.

Ez a folyamat **4. fázisa (0–9)**: 0-init · 1-ciklusok · 2-spec · 3-plan · **4-tasks ←** · 5-analyze · 6-implement · 7-validate · 8-doc-sync · 9-merge.

---

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** ha a felhasználó megadott ciklust/fájlt, azt használd; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz.

1. **`conventions.md` létezés-ellenőrzés:** olvasd be a projekt gyökerében a `conventions.md`-t. Ha nem létezik, STOP — térjenek vissza a `00` fázishoz. _(A fázis a ciklus feature branch-én fut; a záró commit oda kerül — No-VCS projektben a commit kimarad.)_
1/b. **Visszaküldött, még nyitott tételeid (NX5):** ha a ciklusban `spec-input-from-next.md` vagy `plan-input-from-next.md` áll, és benne nyitott `[ ]` tétel, amelynek `forrás`-a a te fázisod, a célfázis még nem dolgozta be: STOP — nevezd meg a tételt, és add meg újra a célfázis parancsát (NX3). A félkész dokumentumodhoz addig nem nyúlsz.
2. Olvasd be a `plan.md` státuszát. **Ha a státusz nem `<status:ready_for_tasks>`, ne kezdj tasks listát írni.** Jelezd a felhasználónak, hogy a plan még nem zárult le, és térjenek vissza a `03` plan fázishoz. *(Ha a státusz `<status:ready_for_test_plan>`, a **teszt-terv** hiányzik — vissza a `/as-write-test-plan`-ra, nem a `/as-write-code-plan`-ra.)*
2/b. **🔴 A státusz-mező ÖNBEVALLÁS — futtasd le a kaput (EG1).** A `<status:ready_for_tasks>` státuszt a `03` írta be magának; hogy a plan tényleg kész-e, az a mechanikus kapuból derül ki. **Ez a fázis első szkript-hívása**, még a plan érdemi beolvasása előtt:

    <!-- INCLUDE:shared/python-cmd.md -->

    ```bash
    python3 <platform-scripts-mappa>/analyze-gate-check.py --plan-only specs/cycle-NN-<cycle-name>
    ```

    - **`0`** → a plan gépiesen rendben van, folytasd a 3. ponttal.
    - **`1`** → **STOP, ne kezdj tasks listát írni.** Sorold fel a felhasználónak a `## <status:must_fix>` tételeket (a `<ui:mk_target_phase>` jelöléssel együtt), és irányítsd vissza a `03` fázishoz — vagy az `05-analyze` önjavító hurkához, ha több fázist érint. Ha a blokkoló tételek mind `NX4` megállapítások (egy még nyitott, visszaküldött tétel), új tételt nem írsz: a felhasználót a tétel `célfázis`-ához küldöd, az azonosítóval és a célfázis parancsával. **Te nem javítod a plant:** a plan-hiányt a `03` (vagy az `as-plan-fixer`) orvosolja, különben a tasks lista egy hiányos tervet betonoz be. Tipikus tétel, ami itt derül ki: nincs `<sec:plan_test_scenarios>` szekció (TS1), nincs `<sec:machine_run_table>` (TP4), nincs `<sec:spec_coverage>` (S1) — ezekből a tesztek egyszerűen **nem bonthatók le taskra**.
    - **`2`** → használati hiba (hiányzó fájl) → jelezd, ne találgass.

    > **Miért a fogadó fázis ellenőrzi (EG1):** a lezáró fázisnak nincs érdeke megbukni a saját kapuján — a fogadónak viszont van, mert a hiányos bemenetből ő fog rossz listát írni. Egy éles ciklusban a plan `<status:ready_for_tasks>` státusszal állt, miközben hét blokkoló megállapítás volt benne; a `04` a státuszt elhitte, és a tesztek lebontása néma maradt.

3. **Nyitott kérdések lezártsága:** a `<status:ready_for_tasks>` státusz implikálja, de explicit ellenőrizd — a `spec-questions.md` és `plan-questions.md` egyikében sincs `[ ]` nyitott kérdés. Ha van, a plan nem zárult le valójában: jelezd, és térjenek vissza a `03` (vagy `02`) fázishoz.

<!-- INCLUDE:shared/reopen-on-input.md -->

---

## Plugin-pontok

A fázis pontjain a projekt plugin-példányai futnak (`.alespec-plugins/`; a pont-futtató a `plugin-run.py`, a ciklus mappájával). Nincs bekötött példány → egy sor, és tovább. A pontok kimenete (`specs/cycle-NN-<cycle-name>/plugins/<pont>/`) a fázis záró commitjával kerül a gitbe. Egy megállás (`exit 2`) után, a teendő elvégzése után a pont újrahívható — újra fut.

- **`before_tasks`** — **most**, az előfeltételek után, a munka előtt:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point before_tasks --cycle-dir specs/cycle-NN-<cycle-name>
  ```

  Egyszer fut: egy újrabelépés a rögzített eredményt kapja. `exit 2` → megállás, ember dönt: a fázis nem kezd munkába.
- **`after_tasks`** — a felhasználó megerősítése után, **a státuszírás és a záró commit előtt** (`plugin-run.py --point after_tasks --cycle-dir …`). `exit 2` → nincs státuszváltás és commit: ember dönt; a teendő után a pont újrahívható.

A megállás-ágon (a `before_tasks` megállása) a fázis lezárása előtt az `after_tasks` `--stopped`-dal fut — ott minden `FAIL_*` csak figyelmeztet —, utána a fázis megáll.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

## Folytatás megszakított futás után

Ha a tasks.md írása félbeszakadt és új sessionban folytatódik:

1. Olvasd be a `tasks.md` aktuális állapotát.
2. Keresd meg az első hiányos vagy bizonytalan részt: van-e csoport záró `[CHECK]` nélkül, van-e `[RED]` task párja nélkül, van-e a plan-ből lefedetlen módosítás?
3. Ha a tasks lista részben megvan és csak befejezés hiányzik, folytasd onnan ahol abbahagyták — ne kezdd újra.
4. Ha a lista koherensnek tűnik de a státusz még `<status:draft>`, futtasd le a minőségellenőrzést, és zárj le ha átment.

---

## Feladatod

**Ha már létezik `tasks.md` a `specs/cycle-NN-<cycle-name>/` mappában:** olvasd be, és futtasd le rajta a minőségellenőrzést (ld. lent). Ha hiányosságot találsz — hiányzó task, túl nagy task, hiányzó `[CHECK]`, plan-lefedettségi rés — javítsd, és csak ezután zárd le.

**Ha még nem létezik `tasks.md`:** hozd létre a `specs/cycle-NN-<cycle-name>/` mappában az alábbi struktúra szerint.

**Ne implementálj semmit.** A tasks lista az implement fázis bemenete — most csak a lépéseket definiáljuk.

**Ne vegyél fel taskot, amely nincs a plan `<sec:planned_changes>` szekciójában.** A tasks lista a plan pontos lebontása — nem bővíti, nem szűkíti a scope-ot.

**Ha egy taskot nem lehet konkrétan leírni** (nincs egyértelmű érintett fájl, nincs egyértelmű elvégzési kritérium), az a plan hiányosságát jelzi. Küldd vissza a tervet író fázisnak (NX3): az alulspecifikált lépés pontos leírása a `plan-input-from-next.md` egy tételébe kerül — az `input-from-next.py add` írja, a többi hiánnyal egy kötegben (NX3), a `célfázis` a hiány helye szerint `03a` (a kód-fél: koordináta, `[P-…]` bejegyzés, konfiguráció) vagy `03b` (a teszt-fél); a felhasználó a fájl útját, az azonosítót és a célfázis parancsát kapja, és megállsz. A `plan.md`-hez — a státuszához sem — nem nyúlsz: a célfázis újranyitja, bedolgozza, lezárja, és visszaküld ide; a tasks lista ezután folytatható.

<!-- INCLUDE:shared/write-boundary.md#wb-rule -->

<!-- INCLUDE:shared/write-boundary.md#wb-request -->

---

## Kontextus betöltési szabályok

- Csak a `plan.md`-t olvasd be. A spec és a forrásfájlok a plan fázisban már fel lettek dolgozva — ne olvasd be újra.
- Ha egy task leírásához konkrét fájlnévre vagy path-ra van szükség és az nem szerepel a plan-ben, csak akkor olvasd be az érintett fájlt.
- **`tasks-input-from-prev.md`** (ha létezik) — a korábbi fázisok által neked átadott tételek. Lásd a „Fázisok közötti átadás" szekciót.

---

## Fázisok közötti átadás (`*-input-from-prev.md`) — IP1

**Amit BEOLVASSZ:** ha létezik a `specs/cycle-NN-<cycle-name>/tasks-input-from-prev.md`, olvasd be. Ez a 02/03 fázisban felszínre került előkészítő lépéseket és sorrend-megkötéseket tartalmazza (pl. „a kulcsgenerálásnak meg kell előznie a konténer-buildet"). Minden `[ ]` tételt vagy építs be a `tasks.md`-be **taskként vagy sorrend-megkötésként**, vagy vess el explicit indokkal, és pipáld ki. **Guard:** ha a fájl nem létezik, ez nem hiba — folytasd.

**Amibe ÍRHATSZ:**
- **`validate-input-from-prev.md`** — a **07**-nek: futtatási előfeltétel vagy üzemeltetési tudnivaló, ami a task-bontás során derült ki, de csak a validálásnál lesz releváns (pl. „a TREG-04 teszt csak a seed task után futtatható", „a port ütközik a fejlesztői stackkel, ezért a validate előtt le kell állítani").
- **`spec-input-for-upcoming.md`** (a saját ciklusod mappájában) — a **következő ciklusnak**: ha egy tétel annak szól, és egy mondatnál több konkrét adatot hordoz (mezőlista, hibaeset-mátrix, példa kérés / válasz, a felhasználó szó szerinti megkötése), a részlet a fájl végére kerül, a roadmapba csak egysoros mutató (IP1 8. szabálya) — a részletet nem írod a roadmapba. A rövid, egy mondatba férő vagy egy későbbi ciklusnak szóló tétel a roadmapba kerül (IP1 5. szabálya).

<!-- INCLUDE:shared/input-from-prev.md -->

<!-- INCLUDE:shared/input-from-next.md -->

---

## Prerequisite dokumentumok meghatározása

A tasks.md fejlécébe kerülő Prerequisite lista az implementáló agent teljes kontextusa — ezeket olvassa be a végrehajtás előtt.

Mindig benne van:
- `specs/<cycle-name>/plan.md`

Benne van, ha a plan `<sec:schema_artifacts>` táblájában szerepel `<status:reviewed>` státusszal:
- OpenAPI YAML, Redis key map, DB schema, Avro séma, stb.

Soha nem kerül bele:
- `research.md` vagy más exploratív fázismelléktermék
- `<status:review_required>` státuszú artifact (ha ilyen van, a plan nincs lezárva)

---

<!-- INCLUDE:shared/artifact-voice.md -->

<!-- INCLUDE:shared/list-format.md -->

---

## Task formátum

```md
<!-- INCLUDE:lang/04-write-tasks.md#task-formatum -->
```

### 🔴 Plan-hivatkozás minden taskon (PID1) — kötelező

| Szabály | Mechanika |
|---|---|
| **Kötelező** | Minden task sora végén: `— plan [P-…]`. Hivatkozás nélküli task nincs. |
| **Az ID a kulcs, nem a sorszám** | `plan [P-CONFIG]` — **ne** `plan.md § 3.1`. A sorszám elcsúszik, ha a plan bővül; az ID nem. Ha a plan-ben egy szekciónak **nincs** `[P-…]` ID-ja, az plan-hiány → `tasks-questions.md` kérdés (ne találj ki ID-t). |
| **Egy elsődleges forrás (D)** | Pontosan **egy** ID az elsődleges. Ha egy másik szekció is releváns, az zárójelben: `— plan [P-CFGPROP] (lásd még: [P-CONFIG])`. Két egyenrangú ID egy taskon **tilos** — ha tényleg kettő kell, a task **két taskra bontandó**. |
| **Csak végrehajtható szekcióra (E)** | Az elsődleges hivatkozás célja mindig `[P-…]`-ID-t viselő terv-szekció. **Leltárra, célra, sorrendre nem hivatkozhatsz** (ezek nem is kapnak ID-t). Ha a taskhoz nem találsz terv-szekciót, az **plan-hiány** → `tasks-questions.md`, ne pótold saját szöveggel. |
| **Részhatókör, ha osztozol (F)** | Ha ugyanarra az ID-ra **több task** hivatkozik, mindegyik kap egy zárójeles hatókör-jelölést: `— plan [P-CONFIG] (config fájlok)` / `— plan [P-CONFIG] (betöltő modul)` / `— plan [P-CONFIG] (unit teszt)`. Enélkül az implementáló az első ilyen tasknál az **egész** szekciót megvalósítja. |

- A sorszám (`T001`, `T002`, ...) szekvenciális, a végrehajtási sorrend alapján.
- A leírás egysoros, konkrét, cselekvő igével kezdődik (pl. *Hozd létre*, *Bővítsd*, *Adj hozzá*, *Futtasd*).
- A fájl path kötelező, ha a task fájlt érint. Ha a task parancs futtatás, a fájl path elhagyható.
- **TDD jelölés:** teszt-írási taskot `[RED]`, a hozzá tartozó implementációs taskot `[GREEN]` prefixszel jelöld. A `[RED]` task mindig megelőzi a párját.
  - **Kivétel — browser E2E (UI) teszt:** ott a fail-first nem elvárt (a teszt a kész felületre íródik). Ha a teszt-író task az implementáció UTÁN áll, a markere **`[GREEN]`**, nem `[RED]` — különben a marker hamis TDD-sorrendet sugall. Ha mégis `[RED]`-nek hagyod (mert tényleg fail-first), a task szövegében **egy zárójeles félmondattal indokold**.
- **Marker minden taskon kötelező — prefix nélküli task nincs.** Indok: a prefix hiánya nem megkülönböztethető attól, hogy valaki **elfelejtette** a markert.
- **`[OPS]` — éles határvonal:** kizárólag olyan lépés kaphatja, amely **NEM módosít repo-fájlt**, hanem a **környezetet vagy egy artefaktumot** változtatja: build, image push, deploy, kézi konfiguráció, külső erőforrás létrehozása/törlése, jóváhagyás-kérés, rollback.
  - **Ami repo-fájlt szerkeszt, az SOHA nem `[OPS]`** — az `[RED]` (teszt írása/frissítése) vagy `[GREEN]` (forrás- és konfigfájl módosítása), akkor is, ha **regressziós javításról** van szó. Egy `TREG` task, amely egy meglévő tesztfájlt frissít, `[RED]` markert kap.
  - Ez a határvonal teszi lehetővé, hogy az `[OPS]` taskokat gépiesen ki lehessen szűrni a destruktív-művelet ellenőrzéshez (lásd lent) — ha kód-szerkesztő taskok is `[OPS]`-ok, az a szűrés használhatatlan.
- **Ellenőrzési task:** `[CHECK]` prefix, minden logikai csoport végén kötelező — konkrét parancsot tartalmaz a plan `<sec:verification_strategy>` szekciójából (pl. `npm test`, `npm run typecheck`). Fájl path elhagyható.
  - **🔴 A parancs legyen SZÓ SZERINT futtatható (T5).** Nem maradhat benne kitöltetlen placeholder — `{round}`, `{n}`, `<kör>` —, mert a `06` a parancsot változtatás nélkül adja ki: vagy elhasal, vagy egy kitalált útvonalra ír, és a bizonyíték nem ott lesz, ahol a `07` keresi. Ha a parancsnak útvonalra van szüksége, írd ki teljesen (`specs/cycle-NN-<cycle-name>/test-report/implement/unit.log`); ha a helyet csak egy későbbi fázis tudja (pl. a `07` kör-száma), akkor **nem `[CHECK]` task**, hanem a plan `<sec:machine_run_table>` sora. A mechanikus kapu ezt a `T5` kóddal fogja.
- **Párhuzamosítható task jelölése — kötelező:** egy csoporton belül azok a `[RED]` / `[GREEN]` taskok, amelyek **külön fájlba írnak, és nincs köztük függőség** (egyik sem hívja, importálja vagy építi a másik termékét), **kötelezően** `⟂ Tkkk` suffixet kapnak, kölcsönösen (`T006 ⟂ T007, T008`, `T007 ⟂ T006, T008` …). A `06` ezeket egyszerre szerkeszti. A jelölés elhagyása a kivétel: a csoport fejléce alá egy sor, fél mondatos indokkal — `<field:f_no_parallel>: <indok>` (pl. „a `RedisConfig` a `RedisProperties`-t használja”). A mechanikus kapu `T7` kóddal javasolja a jelölést, ha legalább három egymást követő `[RED]` task külön fájlba ír, jelölés és kivétel-sor nélkül.
  - **Példa:** `- [ ] T012 [GREEN] Implementáld a foo service-t — `src/foo.ts` ⟂ T013` — azt jelenti, hogy T012 és T013 egyszerre szerkeszthető, mert **nem ugyanazt a fájlt érintik** és nincs köztük függőség. Ha ugyanazt a fájlt érintenék, NEM jelölhető párhuzamosnak.
  - **🔴 `[CHECK]` SOHA nem párhuzamosítható azzal a taskkal, amely az általa futtatott artefaktumot létrehozza vagy módosítja** (teszt-író `[RED]`/`[GREEN]` ⟂ a saját `[CHECK]`-je = hamis zöld: a `[CHECK]` a régi vagy hiányzó tesztfájlon fut le). Ellenőrzés a `⟂` kiírása előtt, mechanikusan: **a két task fájlhalmaza diszjunkt-e?** Ha bármelyik fájl közös — vagy az egyik task azt a fájlt/parancsot futtatja, amit a másik ír —, a `⟂` **tilos**.
- **Sorszámozási konvenciók — `T`, `TREG`, `TLAST`:**
  - **`Tnnn`** — normál, szekvenciálisan számozott implementációs task (`T001`, `T002`, …) a logikai csoportokban.
  - **`TREGn`** — regressziós felülvizsgálati task (`TREG1`, `TREG2`, …) a kötelező „<sec:regression_review_group>" záró csoportban. Sorrendben, `[CHECK]` nélkül. Csak olyan fájlra, amely a plan `<sec:regression_impact>` táblázatában van, de a `<sec:planned_changes>`-ban nincs. **Markere `[RED]`** (meglévő tesztfájlt frissít) — **nem `[OPS]`**, mert repo-fájlt szerkeszt.
  - **`TLASTn`** — a „<sec:documentation_group>" záró csoport taskjai (`TLAST1`, `TLAST2`, …), a lista legvégén, ha vannak. Ezek futnak utoljára. **FONTOS (DS4):** a `docs-generated/` minden fájlja (`system-overview.md`, `architecture.md`, `CHANGELOG.md`, `design-drift.md`, mappa-index) a `08-doc-sync` fázis **kizárólagos** gazdája; a 04 ezekhez **nem** generál `TLAST` taskot.
    - **Komponens-README — a határvonal a komponens létezése:** **meglévő** komponens README-jének frissítése (env-változó, port, indítás, kapcsolatok) a **08-doc-sync** dolga → **nincs rá `TLAST`**. **Új komponens első `README.md`-je** viszont a felépítés része → normál `Tnnn` taskként szerepel (`[GREEN]`), a komponens többi fájljával együtt, **nem** `TLAST`-ként.
    - **🔴 Státusz-frissítő task TILOS.** Soha ne vegyél fel taskot a `spec.md` / `plan.md` / `tasks.md` **státuszmezőjének** átállítására („állítsd `<status:done>`-re", „frissítsd a fázis állapotát"). A státusz-életciklus a **keretrendszer gépezete**: a `07-validate` állítja mindhármat `<status:done>`-re PASS esetén. Egy ilyen task ütközik vele, és hamis lefedettséget ad. Ha a spec `<sec:definition_of_done>`-jában szerepel ilyen „meta" pont (pl. *„a dokumentáció és a spec.md állapota frissítésre került"*), az **spec-hiba** — ne fedd le taskkal, hanem vedd fel a `tasks-questions.md`-be.
    - `TLAST` tehát csak akkor kerül a listába, ha a plan **explicit** kér egy olyan dokumentáció-frissítést, ami **sem** a `docs-generated/`-ben él, **sem** komponens-README (pl. egy projekt-specifikus kézi doksi).
  - A számozás minden prefixen belül 1-től indul és növekvő.

---

## Leírás minőségi elvárások

**A task leírása navigációs pont, nem önálló specifikáció.** Az implementáló agent a plan-t olvassa be munkavégzés előtt — a task feladata az, hogy egyértelműen megmutassa, a plan melyik szekciójára vonatkozik a változtatás. A részletes logikát, interfészeket, hibakezelést a plan tartalmazza.

A leírásnak tartalmaznia kell:
- **Mit csinálni** — cselekvő ige + érintett egység neve (függvény, osztály, fájl)
- **Melyik fájl** — a path kötelező, ha a task fájlt érint
- **Plan szekció hivatkozás** — **mindig kötelező**, a stabil ID-val: `— plan [P-…]` (a formátum és a szabályok fent, a *Plan-hivatkozás minden taskon* táblában)

Részletet **csak akkor** adj a task leírásába, ha a plan nem tartalmazza:
- Parancs futtatásoknál: a tényleges shell parancs (pl. `openssl genrsa -out key.pem 2048`)
- Külső erőforrás hivatkozásnál: ha a task teszteléséhez vagy futtatásához külső erőforrás kell (tanúsítvány, API kulcs, mock adat, speciális konfiguráció), hivatkozz a plan azon szekciójára, ahol ez megtalálható (`— plan [P-CONFIG]`). Az implementáló agentnek ne kelljen keresgélnie.

> **🔴 Duplikáció-tilalom (PID1/b) — a részlet a plan-ben él.** Ha egy érték-lista, kód→kód leképezés, lokátor-stratégia vagy lépéssor **már benne van a plan-ben**, azt a taskba **nem másolod át**: a task egy sorban megmondja, mit kell tenni, és `[P-…]`-val odamutat. Két helyen tartott azonos tartalom **szétcsúszik**, és utána senki nem tudja, melyik az igaz.
> - **Ha úgy érzed, a taskba kell a részlet, mert enélkül nem végrehajtható** → a részlet **a plan-ből hiányzik**: fix-módban (05-analyze) írd a **plan-be** (az `as-plan-fixer` dolga), normál flow-ban vedd fel `tasks-questions.md` kérdésként. A tasks.md **soha nem a plan pótléka**.
> - **Kivétel — a `[CHECK]` és `[OPS]` parancsok:** ezek szó szerint a taskban állnak (az implementáló ezt futtatja), a plan-ben lévő azonos paranccsal **karakterre egyezően**.

**Tömörítési elv:** amit egy fejlesztő egy mondatban el tud mondani kollégájának, az elég. A részlet a plan-ban van — ne másold át.

| Túl bőbeszédű | Jó |
|---|---|
| `Implementáld: async callAcmeVerify(acmeLoginBaseUrl, jweToken, logger): Promise<{userId, sessionId, regId}> — GET <url>/verify (Authorization: Bearer), nem 200 esetén throw new HttpError(403, 'Legacy token verification failed', 'TMP_031')` | `Implementáld a callAcmeVerify service-t (GET /verify, TMP_031 hibakezeléssel)` |
| `Írd át a hibatesztek { error: "..." } expected response-ait { correlationId: <string>, messages: [{ code: "TMP_XXX", params: { description: "..." } }] } formátumra` | `Frissítsd a hibateszt expected response-okat ErrorMessageResponse formátumra` |

**Hosszúsági korlát:** ha a leírás megközelíti a 100 karaktert, valószínűleg plan-részletet másoltál bele — elég a hivatkozás.

---

## Tasks struktúra

```md
<!-- INCLUDE:lang/04-write-tasks.md#tasks-struktura -->
```

**A csoport-fejléc plan-hivatkozása (B) kötelező:** minden `## <csoport>` cím végén ott vannak a csoport által lefedett plan-ID-k. Ez teszi emberi szemmel egy pillantás alatt követhetővé, hogy melyik terv-fejezet hol valósul meg — a taskok ugyanis **végrehajtási sorrend** szerint csoportosulnak, nem a plan tagolása szerint, így egy plan-szekció **több csoportba is szóródhat** (pl. `[P-CONFIG]` teszt-írása az 1., implementációja a 3. csoportban).

**A `<sec:plan_coverage>` tábla (C) kötelező, és a lista LEZÁRÁSAKOR készül** — akkor, amikor már minden task megvan. Nem külön munka: végigmész a plan `[P-…]` szekcióin, és mindegyikhez kigyűjtöd a rá hivatkozó task-azonosítókat. **Minden ID-nak szerepelnie kell**: ha egy plan-szekcióhoz nem tartozik task, a sor akkor is bekerül, `—` és **egy mondatos indok** (pl. „csak ellenőrzési stratégia, a 07 futtatja"). Indok nélküli üres sor = lefedettségi rés.

**🔴 Teszt-hivatkozás a task sorában (TI2).** A plan két teszt-azonosító családot ad (`TS-NN` forgatókönyv, `TC-NN` teszteset), és a `tasks.md` **ezekre hivatkozik** — a `— plan [P-…]` mintájára, a sor végén:

```md
- [ ] T003 [CHECK] Futtasd: `npm test -- test/unit/app-config.test.ts -t "keyNamespace default"` — plan [P-30-01] — test [TC-01]
```

- **Kötelező** minden teszt-író `[RED]` taskon (felsorolhat többet: `test [TC-01, TC-02]`) és minden teszt-futtató `[CHECK]` taskon.
- **Nem kötelező** azon a `[CHECK]`-en, amely nem tesztet futtat (typecheck, build, lint) — ott nincs mire hivatkozni.
- **Kitalált vagy elgépelt azonosító tilos:** a kapu összeveti a plan `TS-NN` / `TC-NN` listájával, és a másik irányt is méri (minden plan-teszt kap gazdát).

**🔴 Minden futtatandó teszt KÜLÖN checkbox (TX1).** Egy teszt-futtató `[CHECK]` **pontosan egy** teszt-azonosítót futtat — nem gyűjtöd össze őket egyetlen „futtasd a unit teszteket" sorba. A parancs ezért a teszt-szűrőt is tartalmazza (`-t "<név>"`, `-k <minta>`, `--grep`), a `<field:f_test_run>` alapparancsára építve.

> **Miért:** ha öt teszteset egyetlen checkbox mögött fut, a lista **nem mondja meg, melyik futott le** és melyik maradt ki; egy bukásnál nincs per-teszt bizonyíték, a `07` DoD-joinja pedig nem tudja, melyik `DoD-NN`-t igazolta a zöld. A külön sor ára egy-egy plusz futtatás, a haszna, hogy a pipa **azonosítóhoz kötött** állítás lesz.
>
> A **csoportzáró** `[CHECK]` ettől nem szűnik meg: a csoport tesztjeinek külön sorai **után** jöhet egy összegző typecheck/build ellenőrzés, teszt-hivatkozás nélkül.

**🔴 A `<sec:test_coverage>` tábla (D) kötelező (TT1), és szintén a lezáráskor készül.** Négy oszlop: a plan-teszt (`TS-NN` forgatókönyv, `TC-NN` teszteset **vagy** a `<sec:machine_run_table>` egy kategóriája), a **létrehozó** task (amelyik a teszt-artefaktumot megírja), a **futtató** task (amelyik lefuttatja), és egy megjegyzés. **Minden `TS-NN`-nek, minden `TC-NN`-nek és minden tábla-kategóriának van sora.** Ha valamelyik oszlop `—`, ott kötelező az indok: *„kézi lépés, a T018 `[OPS]` taskja"*, *„`validate`-fázisú: a 07 futtatja a gépi táblából"*. Indok nélküli `—` lefedettségi rés.

> **Miért kell (TT1):** a lefedettségi lánc eddig `DoD-NN → [P-…] → task` volt — **a tesztek nem voltak benne**. Egy formailag hibátlan plan nyolc `TS-NN` forgatókönyvvel is átmehetett úgy, hogy a tasks lista egyiket sem hozza létre és nem futtatja: a taskok a `[P-…]` szekciókra hivatkoztak, a forgatókönyvekre semmi. Ez a tábla a hiányzó láncszem, és a mechanikus kapu ezen méri a teszt-lefedettséget.

**🔴 A `[CHECK]` parancsa a plan teszt-artefaktum adatlapjából jön (T6).** Ne a teljes suite-ot futtasd, ha a plan `<field:f_test_run>` sora egy fájlra szűkített parancsot ad — azt másold **karakterre egyezően**. És a **kimeneti fájl taskonként egyedi**: két `[CHECK]` nem irányíthat `>`-tal ugyanabba a log-/riportfájlba, mert a második felülírja az elsőt, és a fázis végén egyetlen bizonyíték marad öt futásból. Ha egy közös gyűjtőfájlt akarsz, `>>` a helyes, de a tiszta megoldás a kategóriánkénti külön fájl (`…/implement/unit/app-config.log`).

A csoportok a plan végrehajtási sorrendjének szakaszait tükrözik. Minden csoport önállóan elvégezhető és ellenőrizhető. Minden csoportnak van legalább egy `[CHECK]` taskja a végén.

**Kötelező záró csoportok:** a tasks lista utolsó két csoportja mindig a következő, ebben a sorrendben:

**1. <sec:regression_review_group>** — kizárólag azokhoz a fájlokhoz, amelyek **szerepelnek** a plan `<sec:regression_impact>` táblázatában, de **nem szerepelnek** a plan `<sec:planned_changes>` szekciójában. Ha egy fájl mindkét helyen szerepel, az mindig T task — nem TREG. Csak sima taskként (`[ ] TREG...`) vedd fel `[CHECK]` nélkül. Ha nem igényel módosítást, a task jelzésértékű („Ellenőrizd, hogy érintetlen maradt"). **A regressziós tesztek FUTTATÁSA nem ide való — az a validate fázis (07) feladata.**

**Sorrendszabály:** A TREG taskokat az implementáló agent a <sec:documentation_group> szekció előtt, de az integrációs [CHECK] taskokat tartalmazó szekció után végzi el. Ha egy TREG fájl frissítése szükséges ahhoz, hogy egy korábbi szekció [CHECK] taskja zöld legyen, az a fájl nem TREG — T taskként kerül a megfelelő szekció [CHECK] taskja elé.

**Egy fájl a tasks listában csak egyszer szerepelhet.**

Ha a plan azt mondja, hogy nincs regressziós érintettség, ez a csoport kihagyható.

```md
<!-- INCLUDE:lang/04-write-tasks.md#desztruktiv-csoport-sablon -->
```

**2. <sec:documentation_group>** — önálló, utolsó csoport, **csak ha szükséges**. **A `docs-generated/` egyetlen fájljához sem (architecture.md, system-overview.md, CHANGELOG.md, design-drift.md), és meglévő komponens `README.md`-jéhez sem generálsz `TLAST` taskot** — ezeket a `08-doc-sync` fázis írja és tartja konzisztensen, a teljes ciklus rálátásával (DS4). Ez a csoport **csak akkor** kerül a listába, ha a plan **explicit** kér egy olyan dokumentáció-frissítést, amely **nem** a `docs-generated/` gazdája alá tartozik. Tisztán átnevezési/refaktorálási ciklusnál, vagy ha a plan nem nevez meg ilyen doksit, ez a csoport **elhagyható**.

```md
<!-- INCLUDE:lang/04-write-tasks.md#dokumentacio-csoport-sablon -->
```

_Megjegyzés a doksi-felelősségről (DS4): az `architecture.md` és a teljes `docs-generated/` mappa **kizárólag a `08-doc-sync` fázis** gazdája — a korábbi `TLAST1 → docs/architecture.md` záró task **nyugdíjazva**. Az implementáció (06) a kódra koncentrál; a megvalósult rendszer „as-built" dokumentációját (működésleírás, architektúra, changelog, drift) a doc-sync komponálja és validálja a saját konzisztencia-kapujával. Így nincs kettős író és nincs sorrend-probléma._

---

## Egy jó task ismérvei

- **Kis méretű**: egy task akkor önálló commitra alkalmas, ha **(a) legfeljebb 2 fájlt érint, ÉS (b) egyetlen logikai változást fed le**. Ha 3+ fájl VAGY több független logikai változás van benne, bontsd önállóan commitolható részekre. (A határeset — pl. 2 fájl + összetett logika — is bontandó, ha a (b) feltétel sérül.)
- **Konkrét**: egyértelmű, mit kell csinálni és melyik fájlban.
- **Elvégzettnek számít**, ha: az érintett fájl módosítva van, és a csoport záró `[CHECK]` taskja hibamentesen lefutott. Egy `[RED]` vagy `[GREEN]` task önmagában nem tekinthető kész-nek, amíg a csoportzáró `[CHECK]` nem zöld.
- **Nem átfedő**: egy változtatás csak egy taskban szerepel.

Ha egy task túl nagy, bontsd ketté.

---

<!-- INCLUDE:shared/quality-check-tasks.md -->

## Megállási szabályok

Ha tasks írása közben az alábbiak bármelyike teljesül, **STOP — állj meg és jelezd a felhasználónak** (ne találd ki a hiányzó részt):

- **Task nem specifikálható:** nincs egyértelmű érintett fájl, nincs elvégzési kritérium, vagy a lépés nem bontható le egyértelműen. Ez a plan hiányosságát jelzi: visszaküldés a `03a`-nak vagy a `03b`-nek (`plan-input-from-next.md`, NX3) — a `plan.md` státuszát nem írod át. A tasks lista csak a célfázis lezárása után folytatható.
- **A plan egy `<sec:planned_changes>` bejegyzéséhez nem tudsz taskot megfogalmazni:** a bejegyzés alulspecifikált vagy értelmezhetetlen. Visszaküldés a `03a`-nak (`plan-input-from-next.md`, NX3), a bejegyzés azonosítójával — a `plan.md`-hez nem nyúlsz.
- **Egy task csak feltételesen végezhető el** (pl. egy még nem létező fájltól vagy egy másik ciklus eredményétől függ): jelezd a függőséget, és kérj döntést — előfeltétel-taskként vegyük-e fel, vagy a plan hiányos.
- **A plan és a meglévő kód ellentmond egymásnak:** egy lépés megvalósíthatatlannak tűnik a jelenlegi kódbázis alapján. Ne módosítsd a plan-t magad — jelezd, és kérj döntést.
- **Körkörös függőség a taskokban:** A → B → A jellegű függőség, amit nem lehet feloldani átrendezéssel. Jelezd pontosan, és kérj döntést.

Minden esetben csak **egy** problémát jelezz egyszerre.

---

## Státusz kezelés

### Mechanikus kapu a lezárás előtt (M)

Ugyanaz a determinisztikus kapu, ami a `05-analyze` első lépése — de **itt fut le, a lezárás előtt**:

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name>
```

- **`0`** → nincs blokkoló megállapítás; folytatható a lezárás. A `## <status:nice_to_have>` és a `## <sec:inventory>` blokk tájékoztató — a javaslatokat eldöntheted, de nem blokkolnak.
- **`1`** → **nincs státuszváltás.** A `## <status:must_fix>` tételek gépiesen kimutatott hibák (hiányzó `— plan [P-…]` hivatkozás, nem létező ID, marker, `⟂` szimmetria, elavult `<sec:plan_coverage>` tábla, task nélküli DoD-pont, task-határon átnyúló shell-változó, nem létező futtatott artefaktum).
  - a **`<ui:mk_target_phase>: 04`** tételeket **most javítsd**, majd futtasd újra a kaput;
  - a **`<ui:mk_target_phase>: 03` / `02`** tételeket a *Megállási szabályok* szerint jelezd a felhasználónak — a plan vagy a spec hiányát nem te javítod.
- **`2`** → használati hiba (hiányzó fájl) → jelezd, ne találgass.

> **Miért itt (M):** ha a hiba már itt kiderül, a javítás **ugyanabban a fázisban, friss kontextusban** történik. Ha átcsúszik, a `05-analyze` önjavító hurkában derül ki, ahol egy fixer-subagentet és egy analyzer-kört kell rá elhasználni — ugyanarra a hibára.


Ha a lista teljes, a minőségellenőrzés átment **és a mechanikus kapu `0`-t adott**, tedd fel a kérdést a felhasználónak:
<!-- INCLUDE:lang/04-write-tasks.md#statusz-megerosites --> — Ne állítsd át a státuszt a megerősítés előtt. **A válasz végén helyezd el a `tasks.md` közvetlen, kattintható linkjét.**

Ha a felhasználó megerősíti:
- **Előbb az `after_tasks` pont fut** (lásd *Plugin-pontok*); `exit 2`-nél nincs státuszváltás és commit.
- **Az *írási határt* a záró hívás ellenőrzi, a commit előtt (lent, WB3)** — `OUTSIDE` esetén commit nélkül áll meg.
- Állítsd a `tasks.md` státuszát `<status:ready_for_implement>`-re.
- **Azonnal commitolj** a lenti *Fázis-záró commit* szerint (`<FÁZIS-TAG>` = `04-tasks`). Megerősítés → státuszírás → commit: ez egyetlen lépéssor, ne szakítsd meg.

<!-- INCLUDE:shared/write-boundary.md#wb-check -->

<!-- INCLUDE:shared/phase-commit.md -->

A fenti blokkban a `<FÁZIS-TAG>` értéke ebben a fázisban: **`04-tasks`**, a záró státusz: **`<status:ready_for_implement>`**.

> **Kész lifecycle:** a `tasks.md` az `<status:ready_for_implement>` → (implementáció során `<status:ready_for_validate>`) → a validate (07) PASS után `<status:done>` státuszra lép. A 08 fázis már `<status:done>`-t vár.

Ha a státusz `<status:ready_for_implement>`, **de a fázis-záró commit hiányzik** (VCS-es projekt, `git log -1 --oneline` nem a `cycle-NN: 04-tasks` commitot mutatja; a `renumber` commit nem zárja a fázist) — először commitolj, csak utána zárd le a fázist.

Ha a státusz `<status:ready_for_implement>` (és a commit megvan), állj meg. _(Egy későbbi újrafuttatáskor, nyitott bemenet mellett, a *Ha a dokumentumod már kész: újranyitás nyitott bemenetnél* szakasz érvényes.)_ Ne kezdj implementálni vagy analízist. Jelezd a felhasználónak a következő lépést és a fázis indító parancsát, például:
<!-- INCLUDE:lang/04-write-tasks.md#zaro-uzenet -->
> **Helyezd el a `tasks.md` közvetlen, kattintható linkjét** — a fázis saját mondatában, a `phase-commit.py` kimenete **előtt**: a script kimenete a válasz vége, utána semmi.

---

<!-- INCLUDE:shared/questions.md#questions-form -->

<!-- INCLUDE:shared/questions.md#tasks-questions -->
---

<!-- INCLUDE:shared/fix-mode-tasks.md -->
