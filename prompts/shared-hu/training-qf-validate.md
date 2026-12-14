## A gyakorló quick-flow validálás — egy kör, javítás nélkül

A quick-flow ciklus gyakorló validálása **egyetlen kör**: a tesztek, a `validate_scan` pont `command` pluginjai, a diff **saját, rövid átnézése**, aztán PASS vagy gyakorló elfogadás. Nincs review-ágens, nincs javító és nincs 2. kör; az `implement_check` és a `validate_scan` modellt hívó plugin-példánya (`mcp`, `agent`) itt `SKIPPED` (a script intézi). Az eredmény valódi minőséget nem garantál — gyakorló módban nem is ez a cél.

**1. A kör — egy hívás:**

```bash
python3 <platform-scripts-mappa>/training-round.py run <a ciklus mappája> --type full \
  --category <validálási kategória> … [--folder <val-mappa>] [--revalidation <val-mappa>/failed-validation-NN.md]
```

(Támogató-kód körnél `--type support`; `nincs` mezőértéknél `--category` nélkül. A flow-t a script a ciklusból tudja — `--flow` nem kell.) A script megnyitja a kört, lefuttatja a gyors teszteket és a `validate_scan` pontot, fájlba írja a diffet, lefuttatja a nehéz teszteket, és beírja a kihagyott sorokat. `exit 0` → 2. lépés. `fatal-ask: "<példány>"` sor → kérdezd meg a felhasználót (újrapróba · továbblépés nélküle: `--accept-skip <példány> --reason "<miért>"` · megállás), utána ugyanaz a parancs `--after-scan`-nel. `exit 3` → egy példány a modellt hívja: a kimenet szerint, utána ugyanaz a parancs `--after-scan`-nel. `exit 2` / `exit 4` → **megállás**: mondd el a kiírt okot, és hogy a javítása után a `/as-validate-quick-flow input: @<a ciklus mappája>` folytatja a kört.

**2. A saját átnézés — ágens nélkül:** csak a `Következik:` sorban álló diff-fájlt olvasd el, és néhány pontban vesd össze a `spec-plan.md`-vel: azt teszi-e, amit a cél mond; kezelt-e a fő hibaág; lefedi-e teszt a változást; van-e benne titok, beégetett gépnév vagy bennfelejtett hibakereső sor; frissült-e a `README.md`. Írd meg a `<a kör mappája>/code-review.md`-t ebben a formában, `<status:review_finished>` állapottal (ami a működést elrontja, az `<status:must_fix>`, a többi `<status:suggested>` / `<status:nice_to_have>`; az üres szakasz is marad):

```md
<!-- INCLUDE:lang/reviewer.md#RV1-code-review-formatum -->
```

**3. A kör lezárása:**

```bash
python3 <platform-scripts-mappa>/training-round.py close <a ciklus mappája> [--folder <val-mappa>] [--no-fix]
```

`exit 0` → PASS. `exit 3` → nyitott tételek: **gyakorló elfogadás**, javítás nélkül: `python3 <platform-scripts-mappa>/training-round.py accept <a ciklus mappája> [--folder <val-mappa>]` (`may-fix: no` esetén — `--no-fix` — az `exit 3` ehelyett a hívó skill megállása).

**4. A vége:** `plugin-run.py --point after_validate --round-dir <a kör mappája>` (`exit 2` → nincs PASS: megállás, mint az 1. lépésben), a `tasks.md` → `<status:done>` (a `dev-test` kör-mappában nem), aztán a `close` / `accept` által kiírt commit-parancs. A záró üzenet, ebben a sorrendben, saját összefoglaló nélkül: elfogadás után `⚠ Gyakorló elfogadás: <N> tétel nyitva maradt (<azonosítók>) — éles telepítésben a validálás itt megállna.`; egy mondat a `validation-report.md` kattintható linkjével; a `phase-commit.py` kimenete **szó szerint, a `Commit:` sorától a végéig**.

**Gyorsaság:** a riportokat és a nyers tesztnaplót nem olvasod, kézzel nem futtatsz tesztet, buildet vagy ellenőrzést, és a riport kör-blokkját nem írod — a script írja.
