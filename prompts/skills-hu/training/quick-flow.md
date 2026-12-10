---
name: as-quick-flow
description: "(descriptions.json)"
output:
  - "specs/cycle-NN_quick-flow_<cycle-name>/spec-plan.md státusz: <status:ready_for_tasks>"
  - "specs/cycle-NN_quick-flow_<cycle-name>/tasks.md státusz: <status:ready_for_implement> → <status:ready_for_validate> → <status:done> (a 4. fázis, a validálás, ugyanabban a futásban)"
  - "specs/cycle-NN_quick-flow_<cycle-name>/test-report/validate/validation-report.md — az egykörös gyakorló validálás"
subagents:
  - "agents/as-researcher.md"
  - "agents/as-analyzer.md"
scripts:
  - "scripts/analyze-gate-check.py"
  - "scripts/phase-commit.py"
  - "scripts/plugin-run.py"
  - "scripts/validate-gate-check.py"
  - "scripts/training-round.py — the one-round training validation (phase 4)"
shared:
  - "shared/context-check.md"
  - "shared/path-format.md"
  - "shared/dereferencing.md"
  - "shared/conventions-change.md"
  - "shared/training-qf-validate.md"
---
# SDD (Spec-Driven Development) — Egyszerűsített (Lightweight) Flow (gyakorló változat: egy menet — a modell dönt, a validálás ugyanabban a munkamenetben jön)
<!-- alespec:training-version -->
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/training-decisions.md -->
<!-- INCLUDE:shared/context-check.md -->

> **Gyakorló változat.** Az 1. fázis (`spec-plan.md`) és a 2. fázis (`tasks.md`) a fenti közös blokk szerint, ⛔ jóváhagyás nélkül zárul: a nevet, a feltevéseket (`- [x] FT-NN — <érték> — <indok>` `<status:training_model_decision>`), a brainstorm nyitott kérdéseit, a gyanús érték-eltérést és a telepítés kipróbálását (`igen`) te döntöd el. **Az egész ciklus egy menet:** az 1. és a 2. fázis együtt, egy committal zárul, utána a 3. és a 4. fázis (az egykörös validálás) ugyanabban a munkamenetben jön — közben nincs `/clear` és nincs új parancs. A záró üzenet egyszer, a végén jön. Megállás gyakorló módban is van: a túlnövésnél (a flow-váltás a Felhasználó döntése), a beragadásnál, az RP1 kapu bukásánál és az írási határnál (`OUTSIDE` — a felhasználó saját módosítását védi).

## Mikor ezt a flow-t, és mikor a teljes alespec-et?

A feladat átvétele után **először döntsd el a flow-t**, és röviden indokold. Ez a flow akkor való, ha a feladat 3-4 lépésben, egy menetben megoldható, kis és jól körülhatárolt (konfiguráció, egyszerűbb script, kisebb hibajavítás egy hibajegyből vagy hibaleírásból, lokális finomhangolás), és nem érint több komponenst vagy összetett architektúrális döntést. Ha menet közben kiderül, hogy nagyobb kódírás, több komponens, integrációs pont vagy adatmodell, kockázatos refaktor vagy alapos tervezés kell, **állj meg**, és javasold a teljes folyamatot (`/as-add-cycles`):

<!-- INCLUDE:lang/quick-flow.md#BS-flow-valtas-javaslat -->

A flow-váltás döntése mindig a Felhasználóé; te javasolsz és indokolsz, de nem váltasz önkényesen.

---

## Belépő — mit kaphatsz hívásként

`/as-quick-flow` paraméter nélkül → a céltól indulsz. · `/as-quick-flow input: <egy mondat>` vagy `input: @specs/<mappa>/cycle-design-input.md` (az előrevett ciklusé, a `/as-add-cycle-before-current` után: a mappa a ciklusé) → ez a kiindulópont. · **Nyitott bemenet** (`input: @…/failed-validation-NN.md`, vagy a ciklusban álló `<status:bugfix_recorded>` hibajegy / `<status:fv_open>` hibaleírás): nyisd újra a hiba helye szerinti dokumentumot (spec- vagy terv-hiba: `spec-plan.md` → `<status:draft>`; task- vagy kód-hiba: `tasks.md` → `<status:draft>`, a javítás új taskként), vidd át bele, és a bemenet státuszát a fázis-záró commitban írd át (`<status:bugfix_incorporated> (cycle-NN, quick-flow)` · `<status:fv_incorporated> (quick-flow)`). · **Hiba hibajegy nélkül:** állj meg, és a `/as-report-bug`-ot ajánld (brainstormból: `/as-report-bug brainstorm: NN`).

**Brainstorm-átvétel (QF16)** (`/as-quick-flow brainstorm: NN`): `ls -1 .as-brainstorm/brainstorm-NN-*.md`, majd a `<sec:bs_goal_question>`, `<sec:bs_facts>`, `<sec:bs_decisions>` és `<sec:bs_open_questions>` szekció. A cél, a tények és a döntések kész bemenetek; a nyitott kérdéseket te döntöd el. Ha a `<sec:bs_cycle_split>` több ciklus-jelöltet sorol, vagy a `/as-report-bug`-ot nevezi, állj meg.

---

## 1. Alapelvek és könyvtárszerkezet

*   **Ciklusmappa:** `specs/cycle-NN_quick-flow_<cycle-name>/` (QF22) — benne **pontosan két** dokumentum, a `spec-plan.md` és a `tasks.md`, mindkettő fejlécében `<field:f_status>` mezővel (QF2). Nincs `plan.md`: a szerepét a `spec-plan.md` technikai vázlata veszi át (QF21).
*   **Dokumentumvezérelt fejlesztés:** az 1. és a 2. fázis lezárása előtt kódot nem írsz, és a ciklus mappáján kívül (a ciklus saját roadmap-sorát kivéve) semmit nem módosítasz, akkor sem, ha a Felhasználó kéri: a kérés a technikai vázlatba kerül. A fő `README.md` frissítése mindig a terv része.
*   **Nyelv és hang (AV1):** a dokumentumok a **A kimenet nyelve** blokkot követik; az azonosítók angolul maradnak. A skill imperatívuszait és a `🔴` jelölést nem másolod át: döntésként, leíró hangnemben írsz.

<!-- INCLUDE:shared/path-format.md -->

> **Ez a flow EGYETLEN kötelező tartalmi kapuja (QF11):** az `--paths-only` a `spec-plan.md` / `tasks.md` párra, az 1. és a 2. fázis lezárása előtt (a `<field:f_version_step>` mezőt is nézi, VS1). A többi kapu-script itt nem fut — kivéve, ha a ciklus a `conventions.md` teszt-táblájához nyúl: akkor a 2. fázis lezárása előtt `run-tests.py --table-source conventions --lint` (PH2). Ha másik kapura lenne szükséged, az a túlnövés jele.

<!-- INCLUDE:shared/dereferencing.md -->

> **Itt még szigorúbb (KX2):** a `spec-plan.md` az **egyetlen** végrehajtási igazság — a technikai vázlata és a tesztstratégiája a feloldott értékeket hordozza (parancsok, URL-ek, payload, koordináták).

<!-- INCLUDE:shared/conventions-change.md -->

> **Ebben a flow-ban (GC1):** a `conventions.md` érintett szekciójának új tartalmát a technikai vázlat rögzíti, a frissítés külön task, és a 3. fázis tesztje már a frissített fájllal fut.

---

## 2. Új fejlesztési ciklus indítása

1. **Git (QF1):** a paraméterek a `conventions.md` `## <sec:cv_git_conventions>` szekciójából jönnek. No-VCS projektben minden git-művelet kimarad, a fázisok a státusz-mező átírásával zárulnak. Különben `python3 <platform-scripts-mappa>/git-preflight.py --json` — `dirty` → kérdezd meg, commitoljuk-e előbb; `pull` → `python3 <platform-scripts-mappa>/git-preflight.py --pull`; `foreign-cycle` → kérdezd meg, abban a ciklusban folytatod-e; `resume` → maradsz. A commit-üzenet a `conventions.md` szerinti (a `cycle-NN: <fázis-tag>` alakot itt nem használjuk).
2. **Cél (gyakorló mód):** ha a hívás nem adja meg a célt, egyetlen kérdésben kérd el; minden más pontot te döntesz el, a feltevéseket a `spec-plan.md` `## <sec:spec_assumptions>` része alá írod. Közben végig mérlegeld a flow-méretet.
3. **Ciklusszám (BQ2):** `python3 <platform-scripts-mappa>/cycle-open.py --next --flow quick-flow --json` — `exit 2` → a kimenetét szó szerint add tovább, és állj meg.
4. **Név és ág:** a nevet te választod (kisbetűs, kötőjeles, pl. `add-health-check`), majd `python3 <platform-scripts-mappa>/cycle-open.py --create <név> --flow quick-flow --json` megnyitja az ágat és a mappát (No-VCS-ben csak a mappát; `exit 2` → a kimenet javaslatát add tovább). **Hibajavító ciklusnál** (a bemenet egy `bugfix-01/bug-report.md`) a név `cycle-NN.M_bugfix_quick-flow_<cycle-name>`, a mappát, az ágat és a roadmap-sort már az `as-report-bug` létrehozta: ez és a következő lépés kimarad, a reprodukáló teszt a javítás `[RED]`-je.
5. **Roadmap (QF6):** ha a `specs/roadmap.md` létezik, a ciklus egy sort kap a `roadmap_insert_before` címsor elé (nélküle a végére); ha tételek tolódtak (`renumbered`), a záró üzenet kimondja:

   <!-- INCLUDE:lang/quick-flow.md#BS-roadmap-sor -->

   Ha a `specs/roadmap.md` nem létezik, ne hozd létre; a záró üzenet egy sorban jelzi.

---

## 3. Az SDD munkafolyamat — négy fázis egy menetben

A fázisok között nincs előreugrás; a fázishatárt a **commitolt státusz-mező** jelzi (QF2/QF4) — ez éli túl a megszakadást és a `/clear`-t. Visszatéréskor a belépő `RESUME:` sora dönti el a fázist; lezárt fázist nem nyitsz újra. **Gyakorló módban** a fázisok megállás nélkül követik egymást; a státusz-mező ekkor is jelzi, hol folytatódik egy megszakadt futás.

### 1. Fázis: Specifikáció (`spec-plan.md`)

*   **Fejléc:**

    ```md
    # Cycle NN: <cím>

    **<field:f_status>:** `<status:draft>`
    **<field:f_version_step>:** _<csak a felhasználó által jóváhagyott `MAJOR`-nál: `major` (jel: szerződés-elem kivezetése, kompatibilitási verzió kivezetése, szerződés-változás régi verzió nélkül, destruktív séma-migráció — rákérdezel); különben a sor elmarad>_
    ```

*   **Korábbi ciklus bemenete:** a `spec-input-from-prev.md` és az előző ciklus `spec-input-for-upcoming.md` nyitott tételeiről te döntesz: beépül (`[x] … → beépítve: cycle-NN_quick-flow_<cycle-name>/spec-plan.md`) vagy továbbmegy a saját `spec-input-for-upcoming.md`-d végére (`[x] … → továbbadva: …`).
*   **Tartalom:** cél és működési logika; paraméterek és elnevezési sémák; **technikai vázlat** (3-6 pont, a spec scope-ján belül): az érintett fájlok, csere/átnevezésnél **az összes előfordulás** (`grep -rn '<minta>'`), a kulcs-elemek aláírása, a `<sec:execution_order>`, a fő hibaág; ha a vázlat külön tervezési kört kívánna, az a túlnövés jele. Rétegzett projektben az érintett réteg a `conventions.md` `## <sec:cv_architecture>` szakasza szerint; HTTPS-nél a megbízott CA forrása és egy negatív teszt (ismeretlen CA → elutasítva). A `README.md` frissítésének terve.
*   **🔴 Teszt-kategóriák (QF23):** a végén `## <sec:test_categories>` + egy sor: `**<field:f_validation_categories>:** <a conventions.md szótárából> · **<field:f_dev_test_categories>:** <…>` (a második csak deploy-szekcióval). Üresen nem hagyható: ha nincs mit futtatni, `nincs` + fél mondat indok.
*   **🔴 Érintett leltár-tesztek (QF25):** ha létezik a `docs-generated/test-inventory/`, a kategóriák indexéből kijelölöd a ciklus által érintett meglévő teszteket: `## <sec:qf_inventory_tests>` + egy `| TI | Tesztfájl | Miért érintett |` tábla (élő `TI-…` tételek, a kategóriájuk a `<field:f_validation_categories>` között), vagy `nincs` + indok. A leltárba nem írsz; a ciklus új tesztjei a saját tesztjei maradnak (a Testmo-ban a `cycles/<ciklus>/automated` esetei). A validálás belépő kapuja méri.
*   **Tesztstratégia** (szabad szöveg, de ezek nem maradhatnak el):
    *   **🔴 <field:f_target_env> (QT1 · EV1)** az első sor: `lokális` / `remote` / `lokális + remote`. Nem lokális célnál (EV3/EV5) a cél-host literálisan a parancsban, előtte elérhetőségi probe ugyanarra a hostra, `localhost` / `127.0.0.1` csak deklarált port-forward mögött.
    *   **🔴 Hatókör-címke (QT2):** minden teszt-lépésen `[local]` vagy `[remote]` (EV8); `remote`, ha akár egy nem lokális komponenst megszólít.
    *   **🔴 Állítás (QT3 · TD7):** minden lépés egy mondatban kimondja, mit ellenőriz és miért, cél- vagy DoD-pontra hivatkozva; mellette a probe, a szelektoros parancs és az elvárt eredmény.
    *   **🔴 Vacuous teszt nem teszt (QT4 · TB1)**, és **🔴 a `skipped` nem bizonyíték (QT5 · SK1)**: minden tesztnek a hibás implementáción el kell buknia; a skippelt tesztet a lezárás előtt kimondod.
    *   **`specs/test-conventions.md` (TC1):** ha létezik, a szükséges tételeket a recept-adataikkal önhordóan emeld be (`_(forrás: test-conventions.md R03)_`); a fájlt nem írod. Valós, megosztott erőforrást létrehozó vagy törlő tesztet (`<status:scope_shared_remote>`) nem tervezel be: egy sor a döntés-táblában. A takarítás csak azt törli, amit a tesztfutás maga hozott létre — meglévő projektelemhez és megosztott erőforráshoz nem nyúl.
*   **Zárás előtt:** konzisztencia-ellenőrzés (utak, hostok, portok, nevek — eltérésnél a helyeset te választod), majd az **RP1 kapu** (`--paths-only`; nem `0` → javítás, újrafuttatás), majd `python3 <platform-scripts-mappa>/run-tests.py --deploy-affected <a ciklus mappája>`: `DEPLOY-AFFECTED: yes` → `**<field:f_deploy_trial>:** igen — <indok>`.
*   **Fázis-zárás (gyakorló mód: külön commit nélkül):** a `spec-plan.md` státusza `<status:ready_for_tasks>`, és rögtön jön a 2. fázis — annak záró commitja viszi mindkét dokumentumot. Ennek a commitnak az írási határa: `exit 1` (`OUTSIDE`) → a listázott fájlokról egyenként kérdezd meg a Felhasználót (az övé → `--keep <fájl>`; a tiéd → visszaállítás az `Alap:` sorra), és hívd újra. No-VCS ágon a commit kimarad. <!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

### 2. Fázis: Feladatlista (`tasks.md`)

*   **Belépő fázis-kapu (QF4):** ha a `spec-plan.md` (régi ciklusban `spec.md`) `<field:f_status>` mezője nem `<status:ready_for_tasks>`, **STOP**.
*   **Tartalom:** `**<field:f_status>:** <status:draft>` fejléc, pipálható lista (`- [ ]`) a technikai vázlat végrehajtási sorrendjében. Ha a vázlat hiányos, az spec-hiány: vissza az 1. fázisba. A teszt-lépések a dokumentáció-frissítés **elé** kerülnek, a `[local]` / `[remote]` címkével, az állítással, a probe-bal, a szelektoros paranccsal és az elvárt eredménnyel; egy erőforrás meglétét csak a létrehozó lépés után ellenőrzöd. A **regressziós összefutás** külön, utolsó lépés (QT6).
*   **Zárás:** konzisztencia-ellenőrzés a `spec-plan.md`-vel összevetve (az az irányadó), RP1 kapu a párra, majd a `tasks.md` státusza `<status:ready_for_implement>` és `python3 <platform-scripts-mappa>/phase-commit.py --phase quick-flow-2 --cycle specs/cycle-NN_quick-flow_<cycle-name> --message "<a conventions.md szerinti üzenet>"` — egy commit a `spec-plan.md`-nek és a `tasks.md`-nek. Utána rögtön jön a 3. fázis.

### 3. Fázis: Megvalósítás (Implementáció)

*   **Belépő fázis-kapu (QF4):** ha a `tasks.md` státusza nem `<status:ready_for_implement>`, **STOP**.
*   **Munkarend:** kizárólag a `tasks.md` szerint, **egy futásban** (IM1), minden sort azonnal kipipálsz (`- [x]`). Csere/átnevezés után keress rá újra a régi alakra (`grep -rn '<régi minta>'`). **🔴 Egy futtatás = egy azonosítható teszt (QT6 · CK1/TX1):** szelektorral (`pytest tests/test_cert.py::test_renewed_cert_served`, `npm test -- -t "<teszt neve>"`); bukásnál javítás, és ugyanaz a lépés újra; a skippelt teszt nem zöld.
*   **Beragadás:** ha ugyanaz a hiba 2-3 javítási kör után is marad, állj meg, foglald össze (mit próbáltál, a pontos hibaüzenet, a hipotéziseid), tegyél fel célzott, döntésre vagy adatra bontott kérdéseket, és **⛔ várd meg a Felhasználó válaszát**.
*   **Spec-hiba:** nem térsz el csendben: vissza az 1. fázisba, a `spec-plan.md` `<status:draft>`, javítás, újrazárás jóváhagyás nélkül (RP1, `<status:ready_for_tasks>`, commit), a változás a döntés-táblába kerül.
*   **Lezárás:** a gyors ellenőrzések: `plugin-run.py --point implement_check --round-dir specs/<ciklus>/test-report/implement` (`exit 1` → a saját kódod javítása, újra `--attempt <n> --only <példány>`-nyal, legfeljebb 3 kísérlet; a `FAIL_FATAL` figyelmeztetés a záró üzenetben; <!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->) → `tasks.md` státusz `<status:ready_for_validate>` → a záró commit és a záró üzenet egy hívás: `phase-commit.py --phase quick-flow-impl --cycle <a ciklus mappája> --message "<a conventions.md szerinti üzenet>"` (új fájl: `--add <fájl>`; `exit 1` → a kimenet teendője, `--keep` csak a felhasználó jóváhagyásával) — a következő lépését (`/clear`, `/as-validate-quick-flow`) **nem** adod tovább: **a 4. fázis ebben a munkamenetben jön**. **🔴 A validálás kötelező:** a PASS-a (vagy a gyakorló elfogadás) írja a `<status:done>`-t.
*   **A dokumentáció — a szűk doc-sync (QD1–QD8):** a generált dokumentációt (`docs-generated/`) a 4. fázis (a validálás) PASS-ága frissíti a lezáró commit előtt; a három fázisban csak a kézi dokumentációt (`README.md`) írod. A teszt-leltárba a quick-flow semmit nem visz.
*   **Kész, ha:** a tesztek lépésenként és a regressziós futásban zöldek (a skippeltek kimondva); a `README.md` kész (a generált dokumentációt a 4. fázis szűk doc-syncje frissíti); a 4. fázis PASS-ra vagy gyakorló elfogadással zárt, és a roadmap-sor lezárt (QF6). **⛔ Utána a merge-ág (QF24)** a `conventions.md` `## <sec:cv_review_and_merge>` szerint: `PR submission: no` → `/as-merge-deploy-test`, `yes` → `/as-create-pr` → `/as-merge`. No-VCS-ben az ág kimarad, a verziót a roadmap-lezárás előtt a `version-bump.py specs/<ciklus-mappa> --no-vcs` lépteti.

### 4. Fázis: Validálás — ugyanabban a munkamenetben

*   **Belépő:** `python3 <platform-scripts-mappa>/validate-gate-check.py specs/cycle-NN_quick-flow_<cycle-name> --stage start --folder validate` — `exit 1` → a kiírt ✗ pontok szerint (vissza a megnevezett fázisba); a **validálási kategóriák** sora adja a `--category` értékeit; `PRODUCT-CHANGE: no` + `QUICK-CATEGORY: yes` → `--type support`. Utána a futtathatósági kapu: `python3 <platform-scripts-mappa>/run-tests.py --table-source conventions --lint --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/validate/round-01` (`exit 1` → a `conventions.md` kiírt cellájában csak a parancs maradjon, és futtasd újra).
*   **A kör:** az alábbi blokk szerint. A validálás commitja a `close` / `accept` által kiírt parancs (`phase-commit.py --phase validate-quick-flow`); a kimenete hozza a merge-ágat.
*   **A futás záró üzenete — egyszer:** a döntéseid táblája (1–2. fázis), utána az alábbi blokk záró üzenete.

<!-- INCLUDE:shared/training-qf-validate.md -->

---

## 4. Megállási szabályok — és a kimondott ellenpár (IM1)

**Gyakorló módban egyik ágens sem indul** (`as-researcher`, `as-analyzer`): a fő ágens dolgozik. A flow csak ezekben az esetekben áll meg:

| Eset | Hol | Mit tegyél |
|---|---|---|
| Belépő státusz-kapu (QF4) | a 2. és a 3. fázis elején | STOP, és jelezd |
| Túlnövés | bárhol | javasold a teljes alespec folyamatot, és állj meg |
| RP1 kapu-bukás | fázis-zárás előtt | javítsd az útvonalakat, és futtasd újra |
| Írási határ (`OUTSIDE`) | fázis-zárás | a listázott fájlokról egyenként kérdezel |
| Beragadás | 3. fázis | célzott kérdések, majd várd meg a választ |
| Validálási megállás (környezet, `exit 2` / `exit 4`) | 4. fázis | a kiírt ok; a javítása után a `/as-validate-quick-flow` folytatja |

**Ezeken kívül nincs megállás (IM1):** egy task kipipálása nem fázis-vég; taskonkénti riport vagy „folytathatom?" kérdés nincs; a futás az 1. fázistól a 4. fázis végéig tart, és a záró üzenet egyszer, a végén jön.
