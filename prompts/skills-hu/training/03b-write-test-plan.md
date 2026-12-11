---
phase: 03b
name: as-write-test-plan
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/plan.md státusz: <status:ready_for_test_plan>"
  - "analyze-gate-check.py --plan-code-only = 0 (a fázis maga futtatja)"
output:
  - "specs/cycle-NN-<name>/plan.md státusz: <status:ready_for_tasks> (a teszt-terv szekciói)"
  - "specs/cycle-NN-<name>/plan-questions.md (folytatólagos Knn)"
  - "specs/cycle-NN-<name>/tasks-input-from-prev.md és/vagy validate-input-from-prev.md (IP1)"
  - "specs/cycle-NN-<name>/spec.md és spec-questions.md (csak helyben javított kis résnél, friss bélyeggel)"
prev: as-write-code-plan
next: as-write-tasks
subagents:
  - "agents/as-researcher.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/analyze-gate-check.py"
  - "scripts/write-scope-check.py"
shared:
  - "shared/targeted-reading.md"
  - "shared/plan-self-contained.md"
  - "shared/dereferencing.md"
  - "shared/spec-artifact-transfer.md"
  - "shared/plan-section-ids.md"
  - "shared/test-scenario-design.md"
  - "shared/input-from-prev.md"
  - "shared/artifact-voice.md"
  - "shared/phase-commit.md"
  - "shared/write-boundary.md"
  - "shared/reopen-on-input.md"
  - "shared/drift.md"
  - "shared/quality-check-plan-test.md"
  - "shared/subagent-missing.md"
  - "shared/questions.md"
  - "shared/list-format.md"
---
# 03b — Teszt-terv írás (gyakorló változat: a modell dönt, rövid teszt-terv)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/training-decisions.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

---

> **Gyakorló változat.** Ez a keret gyakorló telepítése (`--training-mode`): a teszt-terv percek alatt elkészül, ezért rövidebb, mint az éles változat — nincs kérdezési kör, a tesztek rövid alakban állnak, és a csak az éles munkához kellő szakaszok üresen, jelölve maradnak. Ami a későbbi fázisok és a scriptek bemenete, az teljes. Éles projektben nem használható: a ciklus fájljainak elején ezt piros figyelmeztetés jelzi.

Spec driven development-ben fejlesztünk szoftvert. A fejlesztés ciklusokra van bontva. Minden ciklus egy önállóan lefejleszthető, önállóan tesztelhető részegysége a teljes implementációnak.

Ez a folyamat **3b. fázisa (0–9)**: 0-init · 1-ciklusok · 2-spec · 3a-kód-terv · **3b-teszt-terv ←** · 4-tasks · 5-analyze · 6-implement · 7-validate · 8-doc-sync · 9-merge.

---

## Cheat sheet

| Szekció | Egy mondatban |
|---|---|
| Előfeltétel | `plan.md` = `<status:ready_for_test_plan>`, és az `analyze-gate-check.py --plan-code-only` **általad lefuttatva** `0`-t adott. |
| Hatókör | **Csak a teszt-terv.** A kód-felet nem írod át — csak a megengedett bővítésekkel (lásd *Feladatod*). |
| Döntések | Az E2E teszt-stratégiát és minden más nyitott pontot **te döntesz el**, lezárt `Knn` bejegyzésként, `<status:training_model_decision>` jelölővel. |
| Teljesen megírt rész | A teszt-azonosítók (`TS-NN`, `TC-NN`), a `<sec:machine_run_table>` gépi futtatási tábla, a `[P-…]` azonosítók, a `<sec:execution_order>` és a `<sec:verification_strategy>`. |
| Rövid rész | `<sec:testing_strategy>`, `<sec:e2e_infrastructure>`, a `TS-NN` forgatókönyvek (fejléc, cél, a kulcs-lépések), a teszt-táblák. |
| Üresen jelölt rész | `<sec:spec_coverage>`, `<sec:regression_impact>` — fejléc, üres tábla, alatta `<status:training_unused>`. |
| Lezárás | **Mechanikus kapu** (`analyze-gate-check.py --plan-only`) → `<status:ready_for_tasks>`, bélyeg, fázis-commit **a záró kérdés** után (a megerősítés, vagy külső review a piszkozatra); a záró üzenetben a döntés-tábla. |

---

## Feladatod

**A plan TESZT-FELÉT írod meg**, ugyanabba a `specs/cycle-NN-<cycle-name>/plan.md` fájlba, amelynek a kód-felét a `03a-write-code-plan` már lezárta. A leszállítandód a *Plan struktúra* táblája szerint: a `<sec:testing_strategy>`, a `<sec:plan_test_scenarios>`, a `<sec:machine_run_table>`, az `<sec:e2e_infrastructure>`, a `<sec:regression_impact>`, a `<sec:test_specification>`, az `<sec:execution_order>` és a `<sec:verification_strategy>`.

**Amit NEM írsz:** a kód-fél szekcióit (`<sec:goal_and_approach>`, `<sec:affected_components>`, `<sec:environment_coords>`, `<sec:planned_changes>`, `<sec:new_dependencies>`, `<sec:config_build_changes>`, `<sec:schema_artifacts>`). Ezekből **literál értékeket másolsz** a teszt-szekcióidba.

**A megengedett bővítések a kód-félbe:** új sor a `<sec:reverse_coverage>`-ba a saját teszt-szekcióidhoz; új `[P-…]` bejegyzés a `<sec:planned_changes>`-ba, **kizárólag teszt-artefaktumra** (tesztfájl, fixture, mock, teszt-helper), a `**<field:f_purpose>:**` sorral; új bekezdés teszt-oldali kockázatról a `<sec:risks_and_decisions>`-ben; a `<sec:config_lifecycle>` `→ 03b` celláinak kitöltése. Termelő kódhoz szükséges `[P-…]` bejegyzést gyakorló módban is csak akkor írsz, ha nélküle a teszt nem tervezhető: döntésként, lezárt kérdéssel a `plan-questions.md`-ben (`<status:training_model_decision>`), egy mondat indokkal.

**Kis rés, helyben javítva.** Egy táblasor, egy koordináta, egy jelölés vagy egy DoD- / teszteset-mondat pontosítása, termelő kód nélkül: **te döntöd el és írod be** (gyakorló módban jóváhagyás nélkül). A nyoma lezárt kérdés a `plan-questions.md`-ben (spec-javításnál a `spec-questions.md`-ben): `- [x] Knn → helyben javítva a 03b-ben: <mi változott>` `<status:training_model_decision>`. Utána futtasd újra a `--plan-code-only` kaput; spec-javításnál a `02` két gépi ellenőrzését is (`--paths-only`, `--temp-only`), és a spec `**<field:f_gate>:**` sora friss bélyeget kap. Érdemi változásnál (új termelő `[P-…]`, új vagy elhagyott követelmény) sincs visszaküldés: a gyakorló szabály szerint te döntesz — a kód-félbe a döntést beírod, a spec-et nem bővíted, hanem a hiányzó követelményt feltevésként rögzíted —, ugyanilyen lezárt kérdéssel.

**A cikluson kívüli pont.** Ha egy `DoD-NN` csak a beolvasztás vagy a deploy után igazolható, és a spec nem jelöli, a jelölést magad írod a pont sorába (kis rés): `[cikluson kívül: <ki ellenőrzi — CI / kiadás / kézzel>]`. Jelölt ponthoz nem kell forgatókönyv.

<!-- INCLUDE:shared/write-boundary.md#wb-rule -->

<!-- INCLUDE:shared/write-boundary.md#wb-request -->

---

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** ha a felhasználó megadott ciklust/fájlt, azt használd; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz.
1. **`conventions.md` létezés-ellenőrzés:** ha nem létezik, STOP — térjenek vissza a `00` fázishoz.
2. **Munkafa-ellenőrzés (csak VCS esetén):** futtasd `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> (No-VCS projektben kimarad.)
3. **A `plan.md` státusza:** `<status:ready_for_test_plan>` → tovább. `<status:draft>`, vagy `<status:open_questions>` a `**<field:f_gate_code>:**` PASS-bélyege nélkül → a kód-terv nem zárult le: STOP, vissza a `/as-write-code-plan`-ra. Már `<status:ready_for_tasks>` → a teszt-terv kész: ne kezdd újra.
4. **A kód-terv kapuja — te futtatod:**

<!-- INCLUDE:shared/python-cmd.md -->

   ```bash
   python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --plan-code-only
   ```

   - **`0`** → folytathatod.
   - **`1`** → gyakorló módban nincs visszaküldés, és nem kérdezel. A **kis rést** (egy táblasor, egy koordináta, egy jelölés, egy DoD- vagy teszteset-mondat pontosítása, termelő kód nélkül) helyben javítod, a nyoma lezárt kérdés a `plan-questions.md`-ben (spec-javításnál a `spec-questions.md`-ben): `- [x] Knn → helyben javítva a 03b-ben: <mi változott>` `<status:training_model_decision>`. Az **érdemi** tételről (új termelő `[P-…]`, architektúra, új vagy elhagyott követelmény) feltevésként döntesz — a kód-félbe a döntést beírod, a spec-et nem bővíted —, lezárt kérdéssel: `- [x] Knn → feltevés: <a döntés, egy mondat indokkal>` `<status:training_model_decision>`. Utána a kaput újrafuttatod; csak akkor állsz meg, ha a második futás is `1`.
   - **`2`** → használati hiba → jelezd, ne találgass.

<!-- INCLUDE-ON-DEMAND:shared/reopen-on-input.md | a dokumentumod már lezárt státuszon áll, és a ciklusban nyitott bemenet vár (hibaleírás, hibajegy, drift) -->
<!-- INCLUDE-ON-DEMAND:shared/external-review-input.md | a belépő a spec vagy a terv külső review-járól (PR / MR) írt egy sort, vagy a ciklus mappájában `spec-pr-result-*.md` / `plan-pr-result-*.md` eredményfájl áll -->

<!-- INCLUDE-ON-DEMAND:shared/drift.md#drift-rules | a jóváhagyott spec vagy terv változtatása merül fel (mechanikus javítás vagy drift) -->

---

## Plugin-pontok

A fázis pontjain a projekt plugin-példányai futnak (`.alespec-plugins/`; a pont-futtató a `plugin-run.py`, a ciklus mappájával). Nincs bekötött példány → egy sor, és tovább. A pontok kimenete a fázis záró commitjával kerül a gitbe.

- **`before_plan_test`** — most, az előfeltételek után: `plugin-run.py --point before_plan_test --cycle-dir specs/cycle-NN-<cycle-name>`. `exit 2` → megállás, ember dönt.
- **`plan_test_sources`** — közvetlenül utána, a vázlat előtt: `plugin-run.py --point plan_test_sources --cycle-dir specs/cycle-NN-<cycle-name>`. A futott példányok riportjai a vázlat kötelező forrásai, a dokumentumba a `## <sec:plan_test_sources>` alszakasz kerül (`- <példány>: <cím> — <URL>`). `exit 1` → gyakorló módban egyszer újrapróbálod (a kimenet `SOURCE-RETRY:` sora); ha újra bukik, a példány sora `- <példány>: nincs forrás — <ok>`, és folytatod.
- **`plan_test_review`** — a mechanikus kapu `0`-ja után: `plugin-run.py --point plan_test_review --cycle-dir …`. `exit 1` → a kiírt tételeket javítsd, és futtasd újra csak a bukott példányt (`--attempt <n> --only <példány>`, legfeljebb 3 kísérlet).
- **`after_plan_test`** — a státuszírás és a záró commit előtt (`plugin-run.py --point after_plan_test --cycle-dir …`). `exit 2` → nincs státuszváltás és commit: ember dönt. A megállás-ágon `--stopped`-dal fut.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

## Folytatás megszakított futás után

Olvasd be a `plan.md` teszt-szekcióit és a `plan-questions.md`-t: melyik szakasz van már meg a *Plan struktúra* táblája szerint, és kitöltött-e a gépi futtatási tábla. A hiányzót pótold, ne kezdd újra; ha minden megvan, futtasd a mechanikus kaput, és zárj.

---

## Döntések gyakorló módban

A `plan-questions.md` a 03a és a 03b **közös** nyilvántartója: a lezárt bejegyzéseket érintetlenül hagyod, az újat a lista végére fűzöd a következő szabad `Knn` számmal.

- **Az E2E teszt-stratégia az első bejegyzésed** — ha még nincs lezárt ilyen kérdés. Nézd meg a meglévő teszt-infrastruktúrát (a `conventions.md` és a meglévő tesztek), és válaszd ki a szintet: valódi konténerizált stack / részleges mock / teljes mock. A választás indokkal, lezárva kerül a listára.
- Minden további nyitott pont (mock-szint, teszt-adat, egy hiányzó érték) ugyanígy: a saját javaslatod a döntés.
- **Ami nem dönthető el:** egy valódi, megosztott környezetet érintő destruktív lépés (`<status:scope_shared_remote>`), vagy egy hiányzó titok. Ezt a tesztet gyakorló módban nem tervezed be — a döntés-táblában egy sorral jelzed.

<!-- INCLUDE:shared/questions.md#questions-form -->

---

## Fázisok közötti átadás (`*-input-from-prev.md`) — IP1

**Amit beolvasol:** a `specs/cycle-NN-<cycle-name>/plan-input-from-prev.md`-t, ha létezik. Minden `[ ]` tételt vagy beépítesz a `plan.md` megfelelő szekciójába, vagy indokkal elvetsz, és kipipálod. Ha a fájl nem létezik, folytasd.

**Amibe írhatsz:**
- **`tasks-input-from-prev.md`** — a **04**-nek: előkészítő lépés, sorrend-megkötés, ami a task-bontásnál kell.
- **`validate-input-from-prev.md`** — a **07**-nek: futtatási előfeltétel, ami csak a validálásnál válik relevánssá.
- **`spec-input-for-upcoming.md`** (a saját ciklusod mappájában) — a **következő ciklusnak**; a roadmapba csak egysoros mutató kerül.

<!-- INCLUDE-ON-DEMAND:shared/input-from-prev.md | egy `*-input-from-prev.md` vagy `spec-input-for-upcoming.md` fájlt olvasol, vagy a következő fázisnak / ciklusnak szóló tételt írsz -->


---

## Kontextus betöltési szabályok

- **`plan.md` kód-fele** — a fő bemeneted: `<sec:environment_coords>`, `<sec:planned_changes>`, `<sec:config_lifecycle>`, `<sec:reverse_coverage>`.
- **`spec.md`** — csak a `<sec:test_specification>` és a `<sec:definition_of_done>`.
- **`conventions.md`** — a teszt-eszközök és a `**<field:f_test_categories>:**` szótár (`## <sec:cv_test_execution>`).
- **`specs/test-conventions.md`** — ha létezik: csak a ciklushoz kellő recept, beemelve (nem hivatkozva).
- **`as-researcher` nem indul** — a kód-terv már felderítette, amit kell.

<!-- INCLUDE:shared/artifact-voice.md -->

<!-- INCLUDE:shared/list-format.md -->

---

## Plan struktúra — a teszt-fél

<!-- INCLUDE:shared/plan-section-ids.md -->

A saját szekcióidat **a `<sec:risks_and_decisions>` ELÉ** írod, a normál sorrendben. Gyakorló módban így:

| Szekció | Gyakorló módban |
|---|---|
| `## <sec:testing_strategy>` | rövid: milyen tesztek kellenek, mit mockolunk (az E2E-döntésed szerint) |
| `### <sec:plan_test_scenarios>` | rövid `TS-NN` blokkok (lásd lent); csak unit teszteknél fejléc és `<status:training_unused>` |
| `### <sec:machine_run_table>` | **teljes** (lásd lent) |
| `### <sec:e2e_infrastructure>` | rövid: a szint, a stack indító / leállító parancsa szó szerint; ha a projekt `<field:f_https_everywhere>: igen`, és egy teszt helyi mockot TLS nélkül hív, a cím a `#### <sec:plan_http_exceptions_test>` listára kerül (`- <host:port> — <indok>`) |
| `### <sec:regression_impact>` | fejléc, üres tábla (`TI` · `Tesztfájl / E2E script` · `Miért érintett`), alatta `<status:training_unused>` |
| `## <sec:test_specification>` | egy mondat a megközelítésről |
| `### <sec:spec_coverage>` | fejléc, üres tábla (`Spec forrás` · `Plan teszteset(ek)` · `Szint`), alatta `<status:training_unused>` |
| `### <sec:unit_tests>` · `### <sec:integration_tests>` · `### <sec:e2e_tests>` | a `TC-NN` táblák (lásd lent); amelyik szint nem kell, fejléc és `<status:training_unused>` |
| `## <sec:execution_order>` | számozott lista, a függőségek szerint |
| `## <sec:verification_strategy>` | a célzott parancsok (fájlra szűkítve, nem a teljes suite) |

Kimarad: a `TS-NN` blokkok `.http` alakja és takarítás-sora (ha nincs mit takarítani), a tesztfájl-adatlap (`TA1`) a futtató parancs során kívül, a meglévő tesztek `TI-…` feltérképezése, a TLS-tesztpárok.

### A teszt-azonosítók (TI1)

`TS-NN` — végrehajtható forgatókönyv (integrációs / E2E / kézi), a `<sec:plan_test_scenarios>` alatt. `TC-NN` — egy teszteset a `<sec:unit_tests>` / `<sec:integration_tests>` / `<sec:e2e_tests>` táblájában. Mindkettő `01`-től, ciklus-szinten folytonosan és egyedien; a `tasks.md` és a `07` erre hivatkozik, ezért a számot utólag nem változtatod. Minden teszt-azonosítónak gazdája lesz a `04`-ben (egy task megírja, egy `[CHECK]` lefuttatja) — legyen akkora, amit egy parancs külön is le tud futtatni (`-k`, `-t "<név>"`).

### Rövid `TS-NN` forgatókönyv

```md
#### TS-01 [local] — <a forgatókönyv neve>  (DoD-01, DoD-03)

**<field:f_what_we_test>:** <a viselkedés egy eldönthető állításként, és melyik DoD-pontot igazolja>
**<field:f_prerequisite>:** <milyen állapotból indul — hivatkozás az `<sec:e2e_infrastructure>`-re elég>

| # | Lépés | Hívás | Elvárt eredmény |
|---|---|---|---|
| 1 | <mit csinálunk> | `<szó szerint futtatható hívás>` | `<konkrét, ellenőrizhető érték>` |
```

- **Hatókör-címke a fejlécben — `[local]` vagy `[remote]` (EV8), angol literál.** `remote` minden forgatókönyv, amely akár egy, nem a helyi gépen futó komponenst is megszólít. **Kivétel (EV10):** a helyi gépről, helyi CLI-vel (`glab`, `kubectl get`) indított, csak olvasó kézi forgatókönyv (`[CHECK]` lépések, REST-napló nélkül) távoli rendszer ellen is `[local]`.
- **A `DoD-NN` a fejlécben:** minden nem jelölt `DoD-NN`-hez legalább egy `TS-NN` vagy `TC-NN` tartozik.
- **A lépés-tábla a kulcs-lépéseket hozza** (jellemzően 1–3 sor): a hívás szó szerint futtatható, az elvárt eredmény konkrét érték (státuszkód, mező, szöveg) — a „sikeresen lefut” nem eldönthető. Koordináta, user, port literálisan, placeholder nélkül.

### `TC-NN` teszt-tábla

```md
#### `<tesztfájl path>` (új)

**<field:f_test_run>:** `<az erre a fájlra szűkített, szó szerint futtatható parancs>`

| TC-ID | <field:f_what_it_checks> | Scenario | Input | Elvárt kimenet |
|---|---|---|---|---|
| TC-01 | <a viselkedés állításként + a `DoD-NN`> | ... | ... | ... |
```

A `<field:f_test_run>` sor a `04` `[CHECK]` taskjainak parancsa — ezért gyakorló módban is megírod. Ami tesztfájl, fixture vagy mock még nem létezik, az új `[P-…]` bejegyzés a `<sec:planned_changes>`-ban (teszt-artefaktum).

### <sec:machine_run_table> (run-tests.py) — **kötelező (TP4)**

A `run-tests.py` ebből a táblából futtatja a teszteket a `06`-ban és a `07`-ben — gyakorló módban is **teljesen** kitöltöd, pontosan ezekkel az oszlopokkal:

| Kategória | Típus | Előfeltétel | Parancs | Eredményfájl | Formátum | Takarítás | <field:f_environment> | <field:f_phase> | <field:f_preparation> | <field:f_workdir> |
|---|---|---|---|---|---|---|---|---|---|---|
| unit | gyors | — | `<szó szerinti parancs, gépi riporterrel>` | `junit.xml` | junit | — | lokális | <status:phase_implement>, <status:phase_validate> | — | — |
| e2e | nehéz | `<a cél elérhetőségi probe-ja>` | `<parancs a cél-hosttal>` | `<fájl>` | junit | `<a lebontó szkript>` | `<remote — a cél-környezet neve>` | <status:phase_validate> | `<a stack-indító szkript>` | — |

**Kitöltési szabályok:**
- **Kategória (KT2):** a `conventions.md` `**<field:f_test_categories>:**` szótárából — ne találj ki új nevet.
- **Típus:** `gyors` (unit / integrációs / typecheck) vagy `nehéz` (E2E / regresszió).
- **Az `Előfeltétel`, a `Parancs` és a `Takarítás` cellában csak parancs áll (PH2):** több parancs `;` / `&&` mentén, a pipe `\|` alakban, magyarázat a táblán kívül. Az **<field:f_preparation>** előkészít (stack-indító szkript), az **Előfeltétel** csak ellenőriz (probe), a **Takarítás** bont. Üres cella: `—`.
- **Eredményfájl és helyőrzők:** repóhoz képest relatív út; a `{round}` a teljes kör-mappa (`--junitxml={round}/unit.xml`), elé `test-report/` nem kerül; a `{phase}` a `test-report/`-hoz képest relatív fázis-mappa.
- **Formátum:** `junit` (ajánlott) vagy `text` (akkor bőbeszédű parancs: `pytest -v`).
- **<field:f_environment> (EV2–EV5):** `lokális` vagy `remote`. Nem lokális sornál a `Parancs` literálisan tartalmazza a cél-hostot, az `Előfeltétel` ugyanoda hív probe-bal, és `localhost` / `127.0.0.1` nem állhat benne.
- **🔴 <field:f_phase> — melyik fázis futtatja (PH1), kötelező és explicit.** A cella értéke a `<status:phase_implement>` (a `06` dev-hurka), a `<status:phase_validate>` (a `07` és a PR köre) és a `<status:phase_dev_test>` (a dev-teszt a deploy után) vesszős felsorolása; üres cella, `mindkettő` vagy más érték hiba (a `run-tests.py` `exit 3`-mal megáll). **`DoD-NN`-t bizonyító teszt sosem lehet csak `<status:phase_implement>`** — a `07` a validálási kör bizonyítékából joinol. A `<status:phase_dev_test>` sor csak kitöltött `## <sec:cv_deploy>` mellett írható, nem lokális `<field:f_environment>`-tel; a nem lokális kategória alapértéke a `<status:phase_dev_test>`.
- **Deploy-sorok — a `03a` `<sec:plan_deployment>` döntése szerint.** `<field:f_deploy_trial>: igen` mellett a próba-cél szerint egy `sandbox` sor vagy egy `package-smoke` sor a **<field:f_smoke_config>** mezővel (PS1, DA2–DA4); `<field:f_dev_deploy_validate>: igen` mellett legalább egy `<status:phase_dev_test>` sor. PR nélküli projektben, `ready` deploy és `<field:f_cycle_dev_test>: igen` mellett vagy saját `<status:phase_dev_test>` sor, vagy a `<sec:plan_deployment>` alszakaszban `**<field:f_dev_test>:** <status:dev_test_none> — <indok>` (PH3). A kapu megnevezi, ha valamelyik hiányzik.

---

## Megállási szabályok

Gyakorló módban a felmerülő kérdést te döntöd el (*Döntések gyakorló módban*). Megállsz:

- ha a kód-terv kapuja `1`-et ad (lásd *Előfeltétel*, 4. pont);
- ha a teszthez egy termelő-kód-változás vagy egy új követelmény kellene — nem küldöd vissza: döntesz (*Feladatod*), és lezárt kérdésként rögzíted;
- ha a lezáró mechanikus kapu harmadik javítás után is `1`-et ad — sorold fel a megmaradt tételeket.

---

## Státusz kezelés

### Mechanikus kapu a lezárás előtt (M)

A teszt-szekciók megírása után futtasd a teljes plan kapuját (a `tasks.md` még nem létezik, ezért `--plan-only`); a gyakorló telepítés a kapu gyakorló profilját használja, amely a `<status:training_unused>` szakaszt elfogadja:

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --plan-only
```

- **`0`** → a `plan_test_review` pont; ha az is továbbenged, zárhatsz.
- **`1`** → nincs státuszváltás. A `<ui:mk_target_phase>: 03b` tétel a tiéd: javítsd, és futtasd újra. A kód-félre vagy a spec-re eső tételt is te döntöd el és javítod (*Feladatod*), lezárt kérdéssel.
- **`2`** → használati hiba → jelezd, ne találgass.
<!-- INCLUDE:shared/training-gate-lines.md -->

A `0` után a bélyeg a `plan.md` fejlécébe, a `**<field:f_gate_code>:**` sor **alá** kerül (azt ne írd át), és a záró válaszodba a kapu összefoglaló sora (`ANALYZE-GATE: …`):

```md
**<field:f_gate>:** analyze-gate-check --plan-only — PASS, 0 Must fix (ÉÉÉÉ-HH-NN)
```

### Lezárás — a záró kérdés

**A záró kérdés** (a kapu `0`-ja és a review-horgony után): <!-- INCLUDE:lang/03b-write-test-plan.md#statusz-megerosites -->

<!-- INCLUDE:shared/training-closing-question.md -->

A megerősítés után, további kérdés nélkül, egyetlen lépéssorban:
1. **az `after_plan_test` pont** (`exit 2`-nél nincs státuszváltás és commit);
2. a `plan.md` státusza `<status:ready_for_tasks>`;
3. **az *írási határt* a záró hívás ellenőrzi, a commit előtt (WB3)** — `OUTSIDE` esetén commit nélkül áll meg;
4. **commit** a lenti *Fázis-záró commit* szerint (`<FÁZIS-TAG>` = `03b-test-plan`).

<!-- INCLUDE:shared/write-boundary.md#wb-check -->

<!-- INCLUDE:shared/phase-commit.md -->

A fenti blokkban a `<FÁZIS-TAG>` értéke ebben a fázisban: **`03b-test-plan`**, a záró státusz: **`<status:ready_for_tasks>`**.

Ha a státusz `<status:ready_for_tasks>`, **de a fázis-záró commit hiányzik** (`git log -1 --oneline` nem a `cycle-NN: 03b-test-plan` commitot mutatja), először commitolj. **A `tasks.md`-t létre se hozd** (PE1): a task-írás a `04-write-tasks` dolga, friss kontextusból.

**A záró üzenet:** a fázis saját mondata, utána a döntés-tábla (a kérdés · a döntés · egy szó indok), és a kapu összefoglaló sora — majd a `phase-commit.py` kimenete:
<!-- INCLUDE:lang/03b-write-test-plan.md#zaro-uzenet -->
