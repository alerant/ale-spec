## A gyakorló validálás — egy script, legfeljebb két kör, egy javítás

A gyakorló validálás **megmutat mindent**, ami az élesben is fut — a teszteket, a `validate_scan` pont pluginjait (például a Sonart), a kódreview-t, az önjavítást a két kapuval, az artefaktumokat és az `after_validate` pontot (például a Testmót) —, de **körülbelül tíz perc alatt** végez: legfeljebb **két kör** és **egy javítás**, és a 2. kör után a ciklus **akkor is továbbmegy**, ha maradt nyitott tétel (*gyakorló elfogadás*). A valódi minőséget ez nem garantálja — gyakorló módban nem is ez a cél.

**Egy kör gépi része a `training-round.py` egyetlen hívása** (csak gyakorló telepítésben fut; éles telepítésben megtagadja). A `round-log.py open/close`, a `run-tests.py`, a `plugin-run.py --point validate_scan`, a `review-diff.py`, a `dod-check.py`, a `test-substance-check.py`, a `report-gate-check.py`, a `failure-counter.py`, a `write-scope-check.py`, a `contract-guard.py` és a `training-accept.py` hívását **nem** te végzed egyenként — a script teszi, a helyes sorrendben, és minden lépést beír a riport lépés-táblájába. A te dolgod: a review-ágens, a javító-ágensek, a státuszok és a commit.

### 1. Az 1. kör — teljes

```bash
python3 <platform-scripts-mappa>/training-round.py run specs/cycle-NN-<cycle-name> --type full \
  [--folder <val-mappa>] [--revalidation <val-mappa>/failed-validation-NN.md] [--exclude <generált könyvtár> …]
```

A quick-flow-ban még: `--category <validálási kategória> …` (a belépő kapu kategóriái). A flow-t a script a ciklusból tudja (`spec-plan.md` és nincs `plan.md` → quick-flow) — `--flow` nem kell; ha mégis megadod, és ellentmond a ciklusnak, `exit 2`-vel megáll, a helyes hívással. A script: megnyitja a kört; az 1. körben futtatja a `before_validate` pontot, és pótolja az elmaradt plugin-pontot (egy utólag bekötött példánynál, például a Testmo teszteseteit); futtatja a gyors teszteket és a `validate_scan` pontot; fájlba írja a review diffjét; a **nehéz teszteket mindig** futtatja (akkor is, ha egy gyors teszt vagy egy plugin bukott — így minden bizonyíték egyszer elkészül); beírja a kihagyott sorokat (próba-telepítés, dev deploy, tesztátnézés — gyakorló mód); a teljes úton futtatja a DoD-, a teszt-tartalmi és a riport-kaput (a `conventions.md` riportjaival együtt).

- **`exit 0`** → a review (2. lépés);
- **`exit 2`** → megállás: a kiírt ok (érvénytelen plugin-példány, hiányzó `## <sec:cv_test_reporting>` szakasz) — a lenti „Megállás” ág. **Kivétel — `fatal-ask: "<példány>"` sor a kimenetben** (egy `on_fatal: ask` példány `FAIL_FATAL`-ja a `validate_scan`-en): kérdezd meg a Felhasználót a plugin-pontok közös leírása szerint (újrapróbálás · folytatás nélküle `--accept-skip <példány> --reason "<ok>"` · megállás), az újrapróbálást ajánlva; az újrapróbálás vagy a folytatás után ugyanaz a parancs `--after-scan`-nel, és a záró üzenet `⚠` sorban mondja ki a kihagyott ellenőrzést;
- **`exit 3`** → egy `mcp` / `agent` plugin-példány a modellt hívja: a plugin-pontok közös leírása szerint, utána ugyanaz a parancs `--after-scan`-nel;
- **`exit 4`** → környezeti hiba (a tesztek nem indultak): a „Megállás” ág, a kiírt kimenettel.

### 2. A review — egy hívás

Az `as-reviewer`-t **egyszer** indítod: a diff-fájl útjával és az összegző sorral (a kimenet `Következik:` sora), a `conventions.md`-vel, a `<plan-fájl>`-lal és a `spec.md`-vel, és a kör review-jának útjával (`round-NN/code-review.md`). **A 2. körben** csak akkor, ha review-tétel volt a javított tételek közt — akkor az 1. kör review-jával, a nyitott tételekre és a javítás diffjére.

### 3. A kör lezárása

```bash
python3 <platform-scripts-mappa>/training-round.py close specs/cycle-NN-<cycle-name> [--folder <val-mappa>]
```

A script a kör gépi adataiból és a review-ból összeállítja a kör megállapításait (`round-NN/close.json`): a bukott tesztek, a plugin-tételek (`<példány>: <id>`), a bizonyítatlan `DoD-NN` pontok és a review `<status:must_fix>` tételei nyitottak; a `<status:suggested>` / `<status:nice_to_have>` tételek `<status:finding_wontfix> — gyakorló mód`; lezárja a kört, és naplózza (`--max-fixes 1`).

- **`exit 0`** → zöld kör: a lenti „PASS” teendői.
- **`exit 1`** → javítás jön (4. lépés): a munkalista kész (`round-NN/validate-task.md`), a kimenet megnevezi, melyik javító melyik tételt kapja, és a 2. kör parancsát.
- **`exit 3`** → nincs több javítás (2. kör, vagy nincs javítható tétel — a bizonyítatlan `DoD-NN` kóddal nem javítható): **gyakorló elfogadás** (5. lépés).

`javíthat: nem` mellett `--no-fix`: ilyenkor az `exit 3` a „Megállás” ág, nem elfogadás.

### 4. A javítás — egyszer, az 1. kör után

1. `python3 <platform-scripts-mappa>/training-round.py fix-begin specs/cycle-NN-<cycle-name>` (a pillanatkép).
2. **A javítók — egy-egy hívás:** az `as-implement-fixer`, ha van tétele, utána az `as-review-fixer`, ha van tétele — **a `close` által kiírt utasítással, szó szerint** (a munkalista útja és a kör mappája). Saját kiegészítést, korlátozást („ne nyúlj a konfigurációhoz”, „csak tesztet írj”) nem írsz hozzá: a tétel teendőjét a munkalista mondja. Visszakérdezés, második próbálkozás, kézi javítás nincs.
3. `python3 <platform-scripts-mappa>/training-round.py fix-end specs/cycle-NN-<cycle-name> --fixer <a futott javító> [--fixer …] --fixed "<a javító egy JAVÍTVA: sora, szó szerint>" [--fixed …]` — `JAVÍTVA:` soronként egy `--fixed` (az `ESZKALÁCIÓ:` / `KÉRDÉS:` tétel nem kap: nyitva marad). A script ebből készíti a javítás rekordját (`round-NN/fix-items.json`; a rövidített azonosítót a kör megállapításához igazítja, a hiányzó fájl-listát az írás-hatókör kapujából veszi), futtatja az önjavítás két kapuját (írás-hatókör, szerződés-integritás), és rögzíti a javítást.
Ha egyetlen javító sem adott `JAVÍTVA:` sort (mind `ESZKALÁCIÓ:` / `KÉRDÉS:`), a `fix-end`-et `--fixed` nélkül hívod: `exit 3` → nincs 2. kör, a gyakorló elfogadás jön (5. lépés).
4. `exit 1` → a kiírt fájlokat visszaállítod (`git checkout -- <fájl>`, az új fájl törlődik); a tétel nyitva marad. `exit 2` → a kiírt hiba (a javítás rekordja): javítsd a hívást, és futtasd újra.
5. **A 2. kör — gyors:** a `close` által kiírt parancs (`training-round.py run … --type quick [--only <példány>]`): a gyors tesztek, csak a bukott plugin-példány, és újra a nehéz tesztek (így az utolsó kör eredménye teljes — a DoD-kapu és az `after_validate` feltöltés, például a Testmo, erre néz). Utána a 2. lépés (csak ha review-tételt javítottak) és a 3. lépés.

### 5. Gyakorló elfogadás

```bash
python3 <platform-scripts-mappa>/training-round.py accept specs/cycle-NN-<cycle-name> [--folder <val-mappa>]
```

Megírja a `training-accept.json`-t a nyitott tételekkel (a záró kapu ebből tudja, hogy a maradék ✗ sorai figyelmeztetések), és a riport végállapotát. Utána a „PASS” teendői; a záró üzenet „A záró üzenet” szerint (lent).

### A záró üzenet — kötött, rövid

**A záró commit** a `close` (zöld kör) vagy az `accept` által kiírt parancs — a javítás új fájljait is hozzáadja (`--add`), így a javításból semmi nem marad ki a commitból. Az `after_validate` pont, a státuszok és ez a commit után a záró üzenet pontosan ez, ebben a sorrendben — **saját összefoglaló nélkül**, a körök felsorolása nélkül (a riport tartalmazza):

1. csak gyakorló elfogadás után: `⚠ Gyakorló elfogadás: <N> tétel nyitva maradt (<azonosítók>) — éles telepítésben a validálás itt megállna.`
2. egy mondat a `validation-report.md` kattintható linkjével (PASS / gyakorló elfogadás, a körök száma);
3. a `phase-commit.py` kimenete **szó szerint, a `Commit:` sorától a végéig** — a commit, a következő lépés leírásának linkje, a `/clear` kérés és a következő lépés parancsa. Utána semmi.

### A sebesség szabályai

- A riportokat, a nyers teszt-logot és a diffet **nem olvasod** — a script kimenete elég.
- **Nincs kézi tesztfuttatás, build vagy ellenőrzés** a scripten túl (kézi `clean verify`, formázó sincs): amit a script nem futtatott, az ebben a körben nem bizonyíték.
- Egy kör = egy `run` és egy `close`; körönként egy review; egy javítás, javítónként egy hívással.
- A `validation-report.md` kör-blokkjait nem írod kézzel: a lépéseket, a megállapításokat és a döntést a script írja.
- Az `after_validate` pont (például a Testmo) a validálás végén **egyszer** fut.
