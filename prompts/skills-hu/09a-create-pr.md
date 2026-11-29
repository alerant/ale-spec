---
phase: 09a
name: as-create-pr
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md státusz: <status:done>"
  - "specs/cycle-NN-<name>/plan.md státusz: <status:done>"
  - "specs/cycle-NN-<name>/spec.md státusz: <status:done>"
  - "specs/cycle-NN-<name>/test-report/validate/validation-report.md — az utolsó lezárt kör táblájában nincs nyitott Must fix (a 07 review-kapuja)"
  - "conventions.md `## <sec:cv_review_and_merge>` — `PR submission: yes`"
output:
  - "Felküldött ciklus-branch + megnyitott PR a conventions.md szolgáltatójánál"
  - "specs/cycle-NN-<name>/cycle-status.md — generált ciklus-státusz, a push előtt commitolva"
prev: as-doc-sync
next: as-merge
scripts:
  - "scripts/cycle-status.py — a generált cycle-status.md (--write)"
  - "scripts/plugin-run.py — a fázis plugin-pontjai (before_create_pr, after_create_pr)"
  - "scripts/drift-check.py — a függő drift kapuja és a beépítés ellenőrzése"
shared:
  - "shared/drift.md"
  - "shared/file-writes.md"
---
# 09a — PR létrehozása
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/file-writes.md -->

<!-- INCLUDE:shared/drift.md#drift-gate -->

---

Spec driven development-ben fejlesztünk szoftvert. A fejlesztés ciklusokra van bontva. Minden ciklus egy önállóan lefejleszthető, önállóan tesztelhető részegysége a teljes implementációnak.

Ez a ciklusvég **első lépése a két lépéses (PR-es) úton**: **9a-create-pr ←** · 9b-merge.

> **Miért két skill és nem egy megszakított fázis.** A PR megjelenése után a folyamatba **külső szereplők** szólnak bele (PR-elfogadó, CI/CD). A skill-határ a legjobb megszakadás-tűrés (13. elv): a lemezen hagyott nyom maga a **fázis-határ**, nem egy marker — a `/clear` utáni ágens abból tudja, hol tart, hogy melyik skillt hívják legközelebb.

> **A topológiát a PR megléte dönti el, nem az üzemmód.** Ez a lánc **izolált** SDD-ben is ez, ha van PR feladás — a különbség csak az, hogy izolált úton a PR körét a fejlesztő futtatja a gépén az `as-merge`-dzsel, központosított úton a CI végzi, beolvasztás nélkül.

---

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** ha a felhasználó megadott ciklust/fájlt — vagy gépi futtatásban az adapter adta át (`input: @specs/…`) —, azt használd, és ne kérdezz vissza megerősítésért; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz.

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

3. **Státusz-kapu:** `tasks.md` / `plan.md` / `spec.md` státusza `<status:done>`, és a `tasks.md`-n **nincs `[validate-loop]` marker**. Ha bármelyik nem teljesül, térj vissza a `07` fázishoz.

4. **Review-kapu (RV1):** a `validate-gate-check.py specs/cycle-NN-<cycle-name> --review-only` `exit 0`-t ad: a validálási riport utolsó lezárt köre teljes kör, a review-ja megvan (`test-report/validate/round-NN/code-review.md`), és a kör „<sec:round_findings>” táblájában nincs nyitott `<status:must_fix>`. Ha nem így van, **STOP**, vissza a `07`-re — a PR leírása a kör review-jából készül, egy nyitott Must fix-szel nyitott PR a review-t hitelteleníti.

5. **Doc-sync kapu:** a `doc-sync-plan.md` létezik, nincs benne elvégzetlen `[ ]` tétel, nincs nyitott `doc-sync-questions.md` kérdés, a DS22 kapu zöld (`python3 <platform-scripts-mappa>/ds22-gate-check.py docs-generated/` — a generált dokumentáció mappájára, nem a ciklus mappájára). Ha nem, vissza a `08`-ra.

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

1. **Merge előtti doc-sync ellenőrzés** (DS23.2) — változott-e kód a `08` óta.
2. **Integrációs frissítés:** a fő branch behozása a ciklus ágába (W2) — hogy a PR-t ne egy elavult alapra nyissuk.
3. **A PR megnyitása egyetlen push-sal:** a generált ciklus-státusz commitja, a ciklus ágának felküldése és a PR létrehozása. <!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->
4. **Átadás:** izolált úton az `as-merge`-nek, központosított úton a CI-nek.

> **🔴 A PR körének validálása NEM itt fut.** Ezen az úton a friss fő branch-csel egyesített kód validálása az **`as-merge`** fázisban, a fő branch-re juttatás **előtt** történik. Itt csak a PR nyílik meg.

Ebben a fázisban **nincs önjavító hurok és nincs subagent**.

---

## 1. Merge előtti doc-sync ellenőrzés (DS23.2)

1. **Változott-e kód a `08-doc-sync` lezáró commitja óta?**
   ```bash
   BASE=$(python3 <platform-scripts-mappa>/cycle_ids.py --commit specs/cycle-NN-<cycle-name> 08-doc-sync)
   git diff --name-only "$BASE" HEAD
   ```
   - Ha **nem** (üres lista, vagy csak `specs/` alatti útvonalak), nincs teendő.
   - Ha **igen**, indítsd újra a `08-doc-sync`-et a végső kódra: `/as-doc-sync input: @specs/cycle-NN-<cycle-name>`
2. Csak zöld DS22 kapu után folytasd.

---

## 2. Integrációs frissítés (W2)

```bash
git fetch origin
git log --oneline HEAD..origin/main
```

_A `main` helyére a `conventions.md` `## <sec:cv_git_conventions>` **<field:f_main_branch>** mezője kerül. A parancsban **szándékosan nincs `$( )` behelyettesítés** (allowlistelhetőség)._

- **Üres lista** → folytasd a PR nyitásával.
- **Nem üres** → hozd be a fő branch-et a ciklus ágába (`git rebase origin/main`, ha az ág még nincs felküldve; `git merge origin/main`, ha már igen), majd nézd meg, mi jött be (`git diff --name-only "$PRE" HEAD`):
  - **forráskód vagy teszt változott** → az `as-merge` validálása úgyis lefut rá; ha a behozott változás a ciklus hatókörét érinti, **STOP**, vissza a `07`-re.
  - **csak `docs-generated/` / `conventions.md` / `specs/test-conventions.md`** → **STOP**, vissza a `08`-ra.
  - **csak más ciklusok `specs/cycle-MM-*/` mappái** → nincs teendő.

Ütközésnél az `as-merge-deploy-test` *Merge conflict kezelése* szabályai érvényesek: ne találd ki a feloldást, nem egyértelmű esetben STOP + kérdés.

---

## 3. A PR megnyitása

1. **Generált ciklus-státusz — a push előtt:**
   <!-- INCLUDE:shared/python-cmd.md -->
   ```bash
   python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name> --write
   ```
   A `cycle-status.md` **generált fájl**: rendering a bizonyítékból, sosem forrás. Ha a `cycle-status.md` vagy a ciklus mappájának `ale-spec.version` fájlja változott, commitold a ciklus ágára — csak ezt a két fájlt; ha egyik sem változott, nincs commit:
   ```bash
   # gyakorló telepítésben a figyelmeztetés a fájlok elejére (máskor nem ír semmit)
   python3 <platform-scripts-mappa>/training_banner.py specs/cycle-NN-<cycle-name>/cycle-status.md
   git add specs/cycle-NN-<cycle-name>/cycle-status.md specs/cycle-NN-<cycle-name>/ale-spec.version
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
4. **A PR-t NE merge-eld**, és a fő branch-re **ne válts** — a beolvasztás izolált úton az `as-merge` dolga, központosított úton a PR-en az emberé; a PR elfogadása mindkét úton emberi döntés. A PR megnyitása után **ne commitolj és ne pusholj** a ciklus ágára: a PR-en minden push egy új CI-kört indít.

> **Nem-interaktív (CI) futtatás:** ha a skill ebben a módban kérdezni akarna (hiányzó target branch, kétértelmű szolgáltató-konfiguráció), **a kérdés = STOP**: írd a kérdést a `specs/cycle-NN-<cycle-name>/create-pr-questions.md` fájlba, futtasd az `after_create_pr` pontot a megállás ágán (`plugin-run.py --point after_create_pr --cycle-dir specs/cycle-NN-<cycle-name> --stopped` — a plugin-példányai, például egy értesítés, a kérdés-fájlból tudják, mi történt), és az adapter `exit 2`-vel tér vissza. Ne találj ki választ.

---

## 4. Lezárás és átadás

**Az `after_create_pr` pont — a PR megnyitása után, a záró üzenet előtt:** `python3 <platform-scripts-mappa>/plugin-run.py --point after_create_pr --cycle-dir specs/cycle-NN-<cycle-name>` — egyszer; a plugin-példányai (például egy `webhook` értesítés, egy `jira` komment) a ciklus fájljaiból tudják, mi történt. A `FAIL_*` itt csak figyelmeztető sor a záró üzenetben (a fázis munkája már megtörtént); `exit 3` → egy `mcp` / `agent` példány hívása, utána a kiírt `--resume`. A pont mappája (`test-report/<…>/plugins/`) elrejti magát a git elől — commit nem kell.

1. A roadmap-hez **még NE nyúlj**: a roadmap-lezárást (`✅`) a `09b` végzi: a merge-kapu zöld eredménye után, a beolvasztás előtt, a ciklus ágán.
2. Jelezd a felhasználónak a PR linkjét és a következő lépést. A záró farkat a `phase-close.py` a `conventions.md` `SDD mode` mezője szerint adja: izolált úton a következő parancs az `/as-merge`, központosított úton nincs helyi parancs és `/clear` sem — a PR körét a CI viszi, a zöld pipa után a PR-t a fejlesztő olvasztja be. **Hibajavító vagy előrevett ciklusnál, központosított úton** (a név `bugfix` vagy `priority` tagje), ha egy felfüggesztett ciklus vár rá, a farok annak a folytatását is adja: a felfüggesztett ciklusra való visszatérést a `phase-close.py` farka adja (a figyelmeztetés, az ág, a fázis, ahol megállt, a fő ágon állva a váltás parancsa, a szinkron parancsa és a várható folytatás) — ne írd át, és ne tegyél mellé saját `git switch` sort. Ha a farok utolsó sora a visszaváltás kérdése, várd meg a választ: igenre, ha a munkafa tiszta (`git status --porcelain` üres), futtasd a `git switch <ág>`-at, és mondd ki, hogy most `/clear`, majd a farok parancsa következik; ha a munkafa nem tiszta, ne válts — mondd meg, mely fájlok nem tiszták. Nemre nem váltasz. Ha a farokban `cd` sor áll (az ág egy másik munkafában van), kérdés nincs: a felhasználó ott, új munkamenetben folytat. CI-futásban a farokban nincs kérdés, és nem váltasz ágat.

<!-- INCLUDE:lang/09-merge.md#zaro-uzenet-create-pr -->
