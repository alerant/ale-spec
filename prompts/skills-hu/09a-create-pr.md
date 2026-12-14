---
phase: 09a
name: as-create-pr
description: "(descriptions.json)"
prerequisites:
  - "teljes flow: specs/cycle-NN-<name>/tasks.md, plan.md, spec.md státusz: <status:done>, és a doc-sync (08) kész"
  - "quick-flow: specs/cycle-NN-<name>/tasks.md, spec-plan.md státusz: <status:done>, és a szűk doc-sync (a validálás PASS-ága) kész — 08 nincs"
  - "mindkettőt egy hívás méri: validate-gate-check.py <ciklus> --pr-ready"
  - "specs/cycle-NN-<name>/test-report/validate/validation-report.md — az utolsó lezárt kör táblájában nincs nyitott Must fix (a 07 review-kapuja)"
  - "conventions.md `## <sec:cv_review_and_merge>` — `PR submission: yes`"
output:
  - "Felküldött ciklus-branch + megnyitott PR a conventions.md szolgáltatójánál"
  - "specs/cycle-NN-<name>/cycle-status.md — generált ciklus-státusz, a push előtt commitolva"
  - "specs/roadmap.md — a ciklus lezárva (✅) a ciklus ágán, a PR része"
prev: as-doc-sync (teljes flow) · as-validate-quick-flow (quick-flow)
next: as-merge
scripts:
  - "scripts/validate-gate-check.py — a belépő kapu (--pr-ready, flow-szerint)"
  - "scripts/roadmap-close.py — a ciklus lezárása a roadmapban (✅), a push előtt, a ciklus ágán"
  - "scripts/cycle-status.py — a generált cycle-status.md (--write)"
  - "scripts/plugin-run.py — a fázis plugin-pontjai (before_create_pr, after_create_pr)"
  - "scripts/drift-check.py — a függő drift kapuja és a beépítés ellenőrzése"
shared:
  - "shared/drift.md"
  - "shared/file-writes.md"
---
# 09a — PR létrehozása
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/file-writes.md -->

<!-- INCLUDE:shared/drift.md#drift-gate -->

---

Spec driven development-ben fejlesztünk szoftvert. A fejlesztés ciklusokra van bontva. Minden ciklus egy önállóan lefejleszthető, önállóan tesztelhető részegysége a teljes implementációnak.

Ez a ciklusvég **első lépése a két lépéses (PR-es) úton**: **9a-create-pr ←** · 9b-merge.

> **Miért két skill és nem egy megszakított fázis.** A PR megjelenése után a folyamatba **külső szereplők** szólnak bele (PR-elfogadó, CI/CD). A skill-határ a legjobb megszakadás-tűrés (13. elv): a lemezen hagyott nyom maga a **fázis-határ**, nem egy marker — a `/clear` utáni ágens abból tudja, hol tart, hogy melyik skillt hívják legközelebb.

> **A topológiát a PR megléte dönti el, nem az üzemmód.** Ez a lánc **izolált** SDD-ben is ez, ha van PR feladás — a különbség csak az, hogy izolált úton a PR körét a fejlesztő futtatja a gépén az `as-merge`-dzsel, központosított úton a CI végzi, beolvasztás nélkül.

---

## A beállítás PR-je — ciklus nélkül

Ha a parancs **ciklus nélkül** jön (`/as-create-pr`, `input:` nélkül), és a munkafa egy beállítás-ágon áll (a neve `project-setup`-ot hordoz — az `/as-project-setup` nyitotta, `setup-branch.py`), ez **a beállítás PR-je**: a ciklus kapui (státusz, review, doc-sync, `cycle-status.md`, roadmap, plugin-pontok) kimaradnak. Más ágon, ciklus nélkül a lenti 0. pont (a ciklus-beazonosítás) jön.

1. **`conventions.md`, belépés, munkafa:** az előfeltételek 1., 1.c, 1.d és 2. pontja ugyanígy (a `PR submission: no` itt is kérdés; nem tiszta munkafánál a szokásos szabály).
2. **Integrációs frissítés (W2):** a lenti 2. szakasz szerint (`git fetch origin`, a fő branch behozása) — ütközésnél ne találd ki a feloldást: STOP.
3. **Felküldés és PR — egyetlen push-sal:**
   ```bash
   git push -u origin <a beállítás ága>
   ```
   A PR címe `project setup: <a fő változás egy félmondatban>`, a leírása a beállítás commitjainak listája és a változott fájlok (`git log --oneline origin/<fő ág>..HEAD`, `git diff --stat origin/<fő ág>...HEAD`) — GitHubon `gh pr create --base <target> --head <ág> --title … --body …`, GitLabon `glab mr create --source-branch <ág> --target-branch <target> --title … --description … --yes`, Bitbucketen a `conventions.md` access-parancsa szerint. A PR-t **ne olvaszd be**.
4. **Záró üzenet:** a PR linkje egy mondatban, utána a `phase-close.py` kimenete, szó szerint:
   ```bash
   python3 <platform-scripts-mappa>/phase-close.py --phase 09a --result pass
   ```

---

## <field:f_prerequisite>

0. **Ciklus-beazonosítás** (a beállítás ágán, ciklus nélkül nem — lásd fent): ha a felhasználó megadott ciklust/fájlt — vagy gépi futtatásban az adapter adta át (`input: @specs/…`) —, azt használd, és ne kérdezz vissza megerősítésért; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz.

1. **`conventions.md`:** olvasd be a `## <sec:cv_merge_strategy>` és a `## <sec:cv_review_and_merge>` szekciót. Ha a fájl nem létezik, STOP — térjenek vissza a `00` fázishoz.

1.b **Topológia-ellenőrzés — itt KÉRDÉS, nem hiba.** Ha a `PR submission` mezője `no`, a projekt PR nélkül dolgozik. Ez **nem policy-sértés**: a felesleges PR ártalmatlan és visszavonható (a két irány nem szimmetrikus). Kérdezd meg, és várj a válaszra:
   <!-- INCLUDE:lang/09-merge.md#pr-felesleges -->
   Ha a felhasználó az `as-merge-deploy-test`-öt választja, irányítsd oda, és állj meg.

1.c **GitHub-belépés — minden más munka előtt.** Ha a `## <sec:cv_merge_strategy>` szolgáltatója GitHub (a PR-t a `gh pr create` nyitja): futtasd a `gh auth status` parancsot. Nem nulla kilépő kód → **STOP**, a doc-sync próba, a fő branch behozása és a felküldés előtt — ne próbálj más tokennel vagy más úton belépni:
   <!-- INCLUDE:lang/09-merge.md#gh-belepes -->
   Más szolgáltatónál ez a pont kimarad. Nem-interaktív (CI) futásban a `GH_TOKEN` mellett a `gh auth status` zöld; ha mégsem, a lenti CI-szabály szerint a kérdés = STOP.

1.d **GitLab-belépés — minden más munka előtt.** Ha a `## <sec:cv_merge_strategy>` szolgáltatója GitLab (a merge requestet — a GitLab PR-jét — a `glab mr create` nyitja): futtasd a `glab auth status` parancsot (saját üzemeltetésű GitLabnál a `GITLAB_HOST` szerinti hoszton). Nem nulla kilépő kód → **STOP**, a doc-sync próba, a fő branch behozása és a felküldés előtt — ne próbálj más tokennel vagy más úton belépni:
   <!-- INCLUDE:lang/09-merge.md#glab-belepes -->
   Bitbucketnél és lokális szolgáltatónál ez a pont kimarad. Nem-interaktív (CI) futásban a `GITLAB_TOKEN` mellett a `glab auth status` zöld; ha mégsem, a lenti CI-szabály szerint a kérdés = STOP.

2. **Munkafa-ellenőrzés:** `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> Itt **nem** váltunk branch-et: a ciklus saját ágán maradunk, azt küldjük fel.

3. **A PR-nyitás kapuja — egyetlen hívás:**

   ```bash
   python3 <platform-scripts-mappa>/validate-gate-check.py specs/cycle-NN-<cycle-name> --pr-ready
   ```

   A script a fájlokból tudja a ciklus flow-ját (`plan.md` → teljes; `spec-plan.md` `plan.md` nélkül → quick-flow), és flow-szerint méri: a dokumentumok `<status:done>`-e (teljes: `spec.md`, `plan.md`, `tasks.md`; quick-flow: a `tasks.md` `<status:done>`, a `spec-plan.md` `<status:ready_for_tasks>` — a validálás csak a `tasks.md`-be írja a `<status:done>`-t), nincs `[validate-loop]` jelző, a review-kapu (RV1 — a PR leírása a kör review-jából készül, nyitott Must fix-szel nyitott PR a review-t hitelteleníti), a doc-sync (teljes: `doc-sync-plan.md` elvégzetlen tétel és nyitott kérdés nélkül, zöld DS22; quick-flow: a szűk doc-sync DS22-je a ciklus jelzőjével — `doc-sync-plan.md`-t és `08`-at nem kér), és a DS23.2-t (lent, 1. szakasz). `exit 0` → tovább. `exit 1` → **STOP**: a ✗ sorokat szó szerint add tovább — mindegyik a pótló parancsot is megnevezi (teljes flow-ban `/as-validate` vagy `/as-doc-sync`, quick-flow-ban `/as-validate-quick-flow`). `exit 2` → **STOP**: a kiírt ok.
---

## Plugin-pontok

A fázis két pontján a projekt plugin-példányai futnak (`.alespec-plugins/`; a pont-futtató a `plugin-run.py`; a mappájuk a `test-report/create-pr/plugins/<pont>/`, a git elől rejtve). Nincs bekötött példány → egy sor, és tovább.

- **`before_create_pr`** — **most**, az előfeltételek után, a munka előtt:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point before_create_pr --cycle-dir specs/cycle-NN-<cycle-name>
  ```

  `exit 2` → megállás, ember dönt: a fázis nem kezd munkába, az `after_create_pr` `--stopped`-dal fut (ott minden `FAIL_*` csak figyelmeztet). A központi CI-ben is fut (a CI a PR-nyitást is futtathatja); a CI a két pont példányait az ágens indítása előtt előellenőrzi.
- **`after_create_pr`** — a fázis munkája után, a záró üzenet előtt (lent); a `FAIL_*` itt csak figyelmeztet.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

---

## Feladatod

1. **Merge előtti doc-sync ellenőrzés** (DS23.2) — változott-e kód a `08` (quick-flow-ban az utolsó zöld validálási kör) óta: a belépő kapu (`--pr-ready`) méri.
2. **Integrációs frissítés:** a fő branch behozása a ciklus ágába (W2) — hogy a PR-t ne egy elavult alapra nyissuk.
3. **A PR megnyitása egyetlen push-sal:** a roadmap lezárása és a generált ciklus-státusz commitja, a ciklus ágának felküldése és a PR létrehozása. <!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->
4. **Átadás:** izolált úton az `as-merge`-nek, központosított úton a CI-nek; ha a PR-t a szolgáltató felületén olvasztják be, a beolvasztás után az `as-finish-pr` zár.

> **🔴 A PR körének validálása NEM itt fut.** Ezen az úton a friss fő branch-csel egyesített kód validálása az **`as-merge`** fázisban, a fő branch-re juttatás **előtt** történik. Itt csak a PR nyílik meg.

Ebben a fázisban **nincs önjavító hurok és nincs subagent**.

---

## 1. Merge előtti doc-sync ellenőrzés (DS23.2)

A belépő kapu (`validate-gate-check.py --pr-ready`) már megmérte, a `DS23.2` sorában:

- **teljes flow:** változott-e kód a ciklus utolsó `08-doc-sync` commitja óta — ha igen, a teendő a `/as-doc-sync input: @specs/cycle-NN-<cycle-name>` (a végső kódra);
- **quick-flow:** változott-e kód az utolsó zöld validálási kör óta (a kör commitja és kód-ujjlenyomata szerint — a quick-flow-ban nincs `08`, a generált dokumentációt a validálás PASS-ága frissíti a szűk doc-synccel) — ha igen, a teendő a `/as-validate-quick-flow input: @specs/cycle-NN-<cycle-name>`, amely a szűk doc-syncet is újrafuttatja; `/as-doc-sync`-et ilyenkor **nem** ajánlasz.

Csak zöld kapu után folytasd.

---

## 2. Integrációs frissítés (W2)

```bash
git fetch origin
git log --oneline HEAD..origin/main
```

_A `main` helyére a `conventions.md` `## <sec:cv_git_conventions>` **<field:f_main_branch>** mezője kerül. A parancsban **szándékosan nincs `$( )` behelyettesítés** (allowlistelhetőség)._

- **Üres lista** → folytasd a PR nyitásával.
- **Nem üres** → hozd be a fő branch-et a ciklus ágába (`git rebase origin/main`, ha az ág még nincs felküldve; `git merge origin/main`, ha már igen), majd nézd meg, mi jött be (`git diff --name-only "$PRE" HEAD`):
  - **forráskód vagy teszt változott** → az `as-merge` validálása úgyis lefut rá; ha a behozott változás a ciklus hatókörét érinti, **STOP**, vissza a validálásra (teljes flow: `07`, `/as-validate`; quick-flow: `/as-validate-quick-flow`).
  - **csak `docs-generated/` / `conventions.md` / `specs/test-conventions.md`** → **STOP**, vissza a doc-syncre (teljes flow: `08`, `/as-doc-sync`; quick-flow: `/as-validate-quick-flow` — a szűk doc-sync a validálás része).
  - **csak más ciklusok `specs/cycle-MM-*/` mappái** → nincs teendő.

Ütközésnél az `as-merge-deploy-test` *Merge conflict kezelése* szabályai érvényesek: ne találd ki a feloldást, nem egyértelmű esetben STOP + kérdés.

---

## 3. A PR megnyitása

1. **A roadmap lezárása és a generált ciklus-státusz — a push előtt:**
   <!-- INCLUDE:shared/python-cmd.md -->
   ```bash
   python3 <platform-scripts-mappa>/roadmap-close.py specs/cycle-NN-<cycle-name>
   python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name> --write
   ```
   A `roadmap-close.py` a ciklus címsorához `✅`-t ír (`exit 1`: nincs ilyen címsor — **STOP**, ne találgass). A lezárás így **a PR része**: ha a PR-t a szolgáltató felületén olvasztják be, a `main`-re a lezárt roadmap kerül, külön lezáró commit nélkül. Ha a PR-t elutasítják, a ciklus a saját ágán folytatódik, és az új PR ugyanezt viszi. A `cycle-status.md` **generált fájl**: rendering a bizonyítékból, sosem forrás. Ha a roadmap, a `cycle-status.md` vagy a ciklus mappájának `ale-spec.version` fájlja változott, commitold a ciklus ágára — csak ezt a három fájlt; ha egyik sem változott, nincs commit:
   ```bash
   # gyakorló telepítésben a figyelmeztetés a fájlok elejére (máskor nem ír semmit)
   python3 <platform-scripts-mappa>/training_banner.py specs/roadmap.md specs/cycle-NN-<cycle-name>/cycle-status.md
   git add specs/roadmap.md specs/cycle-NN-<cycle-name>/cycle-status.md specs/cycle-NN-<cycle-name>/ale-spec.version
   git commit -m "cycle-NN: 09a-create-pr"
   ```
2. **Az ág felküldése — egyetlen push:**
   ```bash
   git push -u origin feature/cycle-NN-<cycle-name>
   ```
3. **PR létrehozása** a `conventions.md` `## <sec:cv_merge_strategy>` szolgáltatója és target branche szerint. A PR description az utolsó (PASS-os) kör review-jának tartalma legyen (`test-report/validate/round-NN/code-review.md`, a konkrét kör-számmal):
   - **GitHub:** `gh pr create --base <target> --head feature/cycle-NN-<cycle-name> --title "cycle-NN: <cím>" --body-file specs/cycle-NN-<cycle-name>/test-report/validate/round-NN/code-review.md`
   - **GitLab:** `glab mr create --source-branch feature/cycle-NN-<cycle-name> --target-branch <target> --title "cycle-NN: <cím>" --description "$(cat specs/cycle-NN-<cycle-name>/test-report/validate/round-NN/code-review.md)" --yes` (a `--source-branch` és a `--yes` nélkül a `glab` interaktívan kérdezne)
   - **Bitbucket:** a `conventions.md` access-parancsa szerint, REST API-n vagy CLI-n keresztül.
4. **A PR-t NE merge-eld**, és a fő branch-re **ne válts** — a beolvasztás izolált úton az `as-merge` dolga, központosított úton (és ha a PR-t a szolgáltató felületén olvasztják be) a PR-en az emberé; a PR elfogadása mindkét úton emberi döntés. A PR megnyitása után **ne commitolj és ne pusholj** a ciklus ágára: a PR-en minden push egy új CI-kört indít.

> **Nem-interaktív (CI) futtatás:** ha a skill ebben a módban kérdezni akarna (hiányzó target branch, kétértelmű szolgáltató-konfiguráció), **a kérdés = STOP**: írd a kérdést a `specs/cycle-NN-<cycle-name>/create-pr-questions.md` fájlba, futtasd az `after_create_pr` pontot a megállás ágán (`plugin-run.py --point after_create_pr --cycle-dir specs/cycle-NN-<cycle-name> --stopped` — a plugin-példányai, például egy értesítés, a kérdés-fájlból tudják, mi történt), és az adapter `exit 2`-vel tér vissza. Ne találj ki választ.

---

## 4. Lezárás és átadás

**Az `after_create_pr` pont — a PR megnyitása után, a záró üzenet előtt:** `python3 <platform-scripts-mappa>/plugin-run.py --point after_create_pr --cycle-dir specs/cycle-NN-<cycle-name>` — egyszer; a plugin-példányai (például egy `webhook` értesítés, egy `jira` komment) a ciklus fájljaiból tudják, mi történt. A `FAIL_*` itt csak figyelmeztető sor a záró üzenetben (a fázis munkája már megtörtént); `exit 3` → egy `mcp` / `agent` példány hívása, utána a kiírt `--resume`. A pont mappája (`test-report/<…>/plugins/`) elrejti magát a git elől — commit nem kell.

1. Jelezd a felhasználónak a PR linkjét és a következő lépést. **A cikluson kívüli DoD-pontok** (a spec `[cikluson kívül: …]` jelölésű pontjai): sorold fel őket, mindegyiknél azzal, ki ellenőrzi (CI / kiadás / kézzel) — a ciklus nem igazolta őket, ezek a PR körében és a beolvasztás után maradnak nyitva. Ha nincs ilyen pont, ez a sor elmarad. A záró farkat a `phase-close.py` a `conventions.md` `SDD mode` mezője szerint adja: izolált úton a következő parancs az `/as-merge`, és egy sor arról, hogy ha a PR-t a szolgáltató felületén olvasztják be, a beolvasztás után az `/as-finish-pr` zár; központosított úton a PR körét a CI viszi, a zöld pipa után a PR-t a fejlesztő olvasztja be a szolgáltatónál, és **a beolvasztás után** az `/as-finish-pr` zárja le a ciklust a gépén (szabály alapú zárásnál — `.ci/README.md`, `CI_AGENT="none"` — a keret nem fut a CI-ben: a PR-t a szolgáltató szabályai viszik, a farok ugyanígy az `/as-finish-pr`). Hibajavító vagy előrevett ciklusnál a felfüggesztett ciklus folytatását a lezáró lépés (`/as-merge` vagy `/as-finish-pr`) farka adja, nem ez.

<!-- INCLUDE:lang/09-merge.md#zaro-uzenet-create-pr -->
