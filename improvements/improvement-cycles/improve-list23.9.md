# `list23.9` — a kódreview és a ciklusvég „kódváltozása”: a keret fájljai és a javító hurok nyoma nem az

> **Állapot:** `Specifikáció alatt` (2026-10-19) — bővítve az issue #11-gyel; minden kérdés lezárva — validálásra kész
> **Branch:** `improve-list23.9`
> **Forrás:** https://github.com/berkiadamalerant/ale-spec/issues/11
>
> A kör célja a Felhasználó szavaival (2026-10-19): *„javítsuk ki úgy, hogy a keretrendszer fájlok változását a CI hagyja figyelmen kívül”* — a CI (és a helyi validálás) kódreview-ja a keret fájljainak változását ne vegye terven kívüli változásnak: a reviewer diffjéből kimarad a `conventions.md`, a `.ci/`, a `.alespec-*/` és a telepített keretfájlok (az `alespec-install.json` `files` listája). A Felhasználó döntése (2026-10-19): **(a)** — a telepített keretfájlok **és** a `conventions.md` is kimarad; a `conventions.md`-t a reviewer teljes fájlként, külön megkapja. Javító kör a `list23.8` után. Kiváltó eset: az `alespec-demo` PR #3, CI-futás `39166345043` — a review `MF-01`-et adott a `conventions.md:93` sorára (`Skip PR validation if unchanged: no`, a ciklus `08-doc-sync` commitjában), a javító ágens a write-scope kapun megállt, `exit 2`. Kiinduló `main`: `ebd5299`. **Bővítés** (a Felhasználó, 2026-10-19: *„új téma az improvement ciklusba”*): az issue #11 (`[FLOWX-JAVA]`, `alespec-issue`, `phase:as-merge-deploy-test`, `platform:antigravity`) — a `07` javító hurka után a zöld záró kör a hurok commitolatlan javításain fut (`dirty: true`), és a PR nélküli ciklusvég (`pr-round.py fresh`) ezt nem fogadja el, újravalidálást kér; ugyanaz a `pr-round.py` és ugyanaz a kérdés (mi számít a zöld kör óta változásnak), mint a `D5`-é.

## 1. A kör hatóköre

**Benne van:**

1. A validálási kör kódreview-jának diffje (a `validate-steps.md` 2. lépése, „RV-SC”) a keret fájljai nélkül: a projekt minden `alespec-install.json`-jának `files` listája, a `conventions.md`, és a `.alespec-*/` mappák a `.alespec-hooks/` kivételével (`Q1` = (a)) — egy scriptből, nem a modell összeállításából (`L23.9-D1`, `D2`).
2. Az `as-reviewer` bemenet-leírása és a review-szempontlista „Scope fegyelem” pontja kimondja: a keret fájljai nem a ciklus változásai (`L23.9-D3`).
3. Ugyanez a teszt-átnéző (`as-test-reviewer`) diffjére, amely „ugyanazzal a szűréssel” készül (`07-validate.md:315`) — automatikusan.
4. A `pr-round.py` kódváltozás-mérése (`skip`, `fresh`) ugyanezzel a kizárási listával (`Q2` = (a), `L23.9-D5`).
5. **Az issue #11:** a javító hurok után zöldülő kör bizonyítéka a ciklusvégen (`pr-round.py fresh`) és a PR-kör kihagyásánál (`pr-round.py skip`) érvényes, ha a kör pontosan azt a kódot validálta, ami a ciklus ágán commitolva áll (`Q3`).
6. Token nélküli T0-esetek; a dokumentáció és a meta-prompt.

**Nincs benne:**

- a demó PR #3 újrafuttatása — a beolvasztás után a Felhasználó lépése (`-tasks.md` D.);
- a validálás írási határa (`write-scope-check.py` `VALIDATE_DENY`): a javító továbbra sem írhatja a `conventions.md`-t — ez helyes, a kiváltó esetben is az volt;
- a `05-analyze` rebase-fájllistája (`05-analyze.md:132`, `':(exclude)specs/*'`) — mérve: a `conventions.md` változása ott szándékosan számít (GC1, a konvenció-elemzés bemenete).

## 2. A mért állapot (2026-10-19, `main` `ebd5299`)

**A reviewer diffje:** `prompts/shared-{hu,en}/validate-steps.md:120-124` — az orchestrátor maga futtatja, és szövegként adja át:

```
git diff <target>...HEAD -- . ':(exclude)specs/**' ':(exclude)*.lock' ':(exclude)package-lock.json'
```

kiegészítve „a `conventions.md`-ben generáltként megnevezett könyvtárakkal”. A keret fájljai benne maradnak. A blokkot a `07-validate` és a `validate-quick-flow` emeli be — helyben, a PR körében (`09b`) és a CI-ben (`ci-run-skill.sh as-validate`) ugyanaz a szöveg fut. Az `as-reviewer` frontmatterje (`prompts/agents-{hu,en}/as-reviewer.md:7`) a bemenetet így írja le: „forráskódra szűkítve (RV-SC): a `specs/**`, a generált könyvtárak és a lockfile-ok nincsenek benne”; a `:31-34` szerint a diffet a hívótól kapja. A teszt-átnéző diffje „ugyanazzal a szűréssel” (`prompts/skills-hu/07-validate.md:315`). A quick-flow saját (opcionális) reviewer-hívása nem ad diff-szabályt (mérve, `quick-flow.md:250-262`) — a quick-flow záró validálása a közös blokkot használja.

**A „terven kívüli” ítélet forrása:** `prompts/shared-hu/review-checklist.md:10` — „**Scope fegyelem:** A kód nem tartalmaz-e a `plan.md`-ben nem szereplő, tervezetlen funkciókat (scope creep).”; a `:24` szerint a scope creep `Must fix`.

**A kiváltó eset** (`alespec-demo` PR #3, futás `39166345043`, a CI `improve-list23.8 @ 4522464`-ről telepített): a `failed-validation-01.md` szerint `MF-01` (`conventions.md:93`): a `Skip PR validation if unchanged` `yes` → `no` a `7954fd4` (`cycle-02: 08-doc-sync`) commitban, „a `plan.md` tervben nem szereplő módosítás (scope creep)”; az `as-review-fixer` visszaírta volna, a `write-scope-check.py` `OUTSIDE`-ot adott, `VERDICT: NOT-FIXABLE`, `exit 2`. Ugyanabban a diffben a `.ci/` két scriptje is változhatott volna (egy újratelepítés commitja) — a review azt is a ciklusnak tulajdonítaná.

**A keret fájljainak listája a célprojektben:** platformonként egy `alespec-install.json` (`.claude/`, `.cursor/`, `.codex/`, `.agents/`, `.github/`), `"schema": 2`, a `files` mező `{út: sha256}` szótár. Egy demó-másolaton (`antigravity`, centralizált) mérve: 127 út — `.agents/` 95, `.alespec-docs/` 23, `.ci/` 3, és a hat `.alespec-*` mappa (`env`, `hooks`, `issues`, `requests`, `secrets`, `tls`) egy-egy README-je. A `conventions.md` nincs benne (a projekté, a `00` írja). A `.alespec-*` mappák többi tartalma a projekté vagy a keret scriptjei írják: `.alespec-env/` (`deploy.env`, `sonar.env`, `secret-exceptions.txt` — követett), `.alespec-hooks/sandbox.sh` (a telepítő csak a vázát adja, ha nincs; **a projekt tölti ki** — egy telepítést érintő ciklus ezt építi), `.alespec-issues/` (elemzések), a gitignore-olt `.alespec-secrets/`, `.alespec-tls/`, `.alespec-requests/`, `.alespec-docs/` (`install-helper.py:2379-2382`). A telepítő a `.gitignore`-ba is ír sorokat (`setup_secrets`).

**A CI-belépő kötelező scriptjei:** `prompts/ci/ci-run-review-merge.sh:552-556` (`CE2`) — a lista a `pr-round.py`-t és a `doc_parsers.py`-t tartalmazza; egy új, a `pr-round.py` által importált modul nélkül a CI a `CE2`-ben megáll. A `pr-round.py` importjai: `lang_keys`, `round_report` (`:93-94`). A `pr-round` T0-esetei: `tests/lib/t0scripts.py:3555-3561` (`fresh-*`), a `skip` esete `:1041`.

**A kódváltozás másik mérője:** `prompts/scripts/pr-round.py:213-217` `_code_diff` — `git diff --quiet <since> HEAD -- . ':(exclude)specs/' ':(exclude)docs-generated/'`; a `skip` (a PR-kör kihagyása, `:249`) és a `fresh` (a PR nélküli ciklusvég) használja. Egy újratelepítés `.ci/` commitja vagy egy `conventions.md`-sor ma „kódváltozás” — a kihagyás elmarad, a `fresh` újravalidálást kér.

**Az issue #11 a mai `main`-en** (a jelentés `main @ 8c4cc61`, `v3.0.0-2` verzióval készült; a `pr-round.py` és a `validate-loop.md` azóta nem változott, a `run-tests.py` igen, de a `code_state` nem — mérve, `git diff 8c4cc61 main`): a `run-tests.py` `code_state` (`:687-705`) a kör indításakor a `HEAD`-et és a `dirty`-t írja a `results.json`-ba; a `dirty` **minden követett fájlt** néz (`git status --porcelain --untracked-files=no`), a `specs/`-t is. A javító hurok alatt nincs köztes commit (VD8, `prompts/shared-hu/validate-loop.md:217-224`, `07-validate.md:388`): a javítások, a `tasks.md` `[validate-loop]` markere (`validate-loop.md:151`) és a `spec.md` DoD-pipái (`07-validate.md:246`) commitolatlanok — tehát **minden javítás utáni kör `dirty: true`**, a commitja a hurok előtti `HEAD`; a lezáró `07-validate` commit (a `phase-commit.py`) viszi a javításokat. A `pr-round.py` `_round_clean` (`:204-210`) a `dirty`-t feltétel nélkül elutasítja (`prr_run_dirty`) — a `fresh` (`:334-409`) és a `skip` (`:220-256`) is. A `fresh` ráadásul a kör commitja és a `08` commit közötti fájlokat is méri (`_outside_doc_sync`, `:318-331`): a hurok javításai (forrásfájlok) a `07` commitjában ott vannak, tehát a `dirty` elfogadása **önmagában nem elég** — a `prr_fresh_before_doc_sync` ág megállna. A következmény: egy javító hurok után a `09` mindig `/as-validate`-re küld (egy teljes újravalidálás a már zöld kódon); a második validálás tiszta munkafán indul, így átmegy, ha nem kell újabb javítás. A jelentés „feloldhatatlan” szava ennyiben túlzó, a hiba valós: a keret egy szabálykövető útja mindig egy fölösleges teljes kört kér. A PR-kör kihagyása (`skip`) ugyanígy soha nem él egy javító hurok után.

**Script-szabály:** a meta-prompt alapelve („ami gépiesen eldönthető, azt script döntse el”) és a `file-writes.md` (összetett parancs csak egyszerű tagokból, parancs-behelyettesítés nélkül — az engedélylistás CI-ágensen). Egy kizárási lista, amely JSON-fájlokból jön, a modellnek nem írható le egy kimásolható `git diff` sorban. A T0 kötelező script-esetei: `tests/lib/t0scripts.py:3673` `REQUIRED_SCRIPT_CASES`.

## 3. Döntések

- **`L23.9-D1` — a kimaradó fájlok** (a Felhasználó döntése, 2026-10-19, (a)): a projekt **minden** `alespec-install.json`-jának `files` listája (minden platformé, nem csak a futóé), a `conventions.md`, és minden `.alespec-*/` mappa **a `.alespec-hooks/` kivételével** (`Q1` = (a): a hook a projekt kódja — a telepítő csak a vázát adja, egy telepítést érintő ciklus ezt építi; a hook README-je a telepítési listán van, az kimarad). A `conventions.md`-t a reviewer továbbra is teljes fájlként kapja (a konvenció-megszegés ítéletéhez). **Indok:** ezeket a keret telepítője vagy a `00` írja; egy ciklus diffjében a változásuk nem a ciklus munkája, és a validálás javítója a `conventions.md`-t nem is írhatja — a `Must fix` ott mindig `NOT-FIXABLE` megállás.
- **`L23.9-D2` — egy script adja a diffet:** a kizárási lista egy importálható közös modulban: új `prompts/scripts/framework_files.py` — `exclude_pathspecs(root)`: a `D1` fájljai `git` pathspec-alakban (`:(exclude)<út>`), a projekt minden `alespec-install.json`-jából (a platform-mappák: az `install-helper.py` platform-táblája szerint), a `conventions.md`-vel és a `.alespec-*/` mappákkal (`.alespec-hooks/` nélkül); olvashatatlan nyilvántartás → figyelmeztetés, a többi fájl ettől még kimarad. Erre épül az új `prompts/scripts/review-diff.py` — `--target <ág> --out <fájl> [--exclude <minta>]…`: `git diff <target>...HEAD` a mai kizárásokkal (`specs/**`, `*.lock`, `package-lock.json`), a `--exclude` mintáival (a `conventions.md` generált könyvtárai — a modell adja, mint ma) és a `D1` fájljaival; a diffet a `--out` fájlba írja (a kör mappájába: `round-NN/review.diff`), a kimenet egy összesítő sor (a fájlok száma, a kimaradt keretfájlok száma, `ui` kulcsokból); `exit 0` / `2` (nincs git, ismeretlen `--target`). A `validate-steps.md` 2. lépése a scriptet hívja, és a fájl útját adja át az `as-reviewer`-nek (a diff így a fő kontextusba sem kerül — az alapelv szerint); a teszt-átnéző ugyanebből a fájlból kapja a tesztfájlok részét. **Indok:** a kizárási lista fájlokból jön; a modell nem tudja megbízhatóan összeállítani, és a CI engedélylistáján egy script-hívás fut, egy hosszú `git diff` pathspec-sor nem biztos.
- **`L23.9-D3` — a reviewer szövege:** az `as-reviewer` (hu + en) `inputs` sora és a `:31-34` bemenet-leírása: a diff a hívótól jön, fájlként; a keret fájljai nincsenek benne; a `review-checklist.md` „Scope fegyelem” pontja egy mondattal: a keret telepített fájljai és a `conventions.md` nem a ciklus kódja — a változásuk nem scope creep (a konvenció-megszegést a teljes `conventions.md`-ből méri).
- **`L23.9-D5` — a kódváltozás mérése is így** (`Q2` = (a), a Felhasználó, 2026-10-19): a `pr-round.py` `_code_diff`-je (`skip`, `fresh`) a mai kizárásai (`specs/`, `docs-generated/`) mellé a `framework_files.exclude_pathspecs()` listáját is átadja — egy újratelepítés vagy egy `conventions.md`-sor nem bontja meg a kihagyást, és nem kér újravalidálást. A `ci-run-review-merge.sh` `CE2` kötelező listájába a `framework_files.py` és a `review-diff.py`. **Ára (kimondva):** egy `conventions.md`-változás (például egy teszt-parancs átírása) a zöld kör után sem kér új validálást — a mérés a ciklus kódjára szól. Új T0: `T0/scripts/pr-round/skip-framework-files` — a zöld kör után csak egy keretfájl és a `conventions.md` változik → a `skip` `exit 0`; egy forrásfájl változása → `exit 1`.
- **`L23.9-D6` — a kör kódjának ujjlenyomata** (issue #11, `Q3` = (a), a Felhasználó, 2026-10-19): a `run-tests.py` a kör indításakor a `results.json`-ba a `commit` és a `dirty` mellé egy `code_fingerprint` mezőt ír: a követett fájlok (`git ls-files`) munkafa szerinti tartalmának azonosítója (útvonal + blob-azonosító, a módosított fájlnál `git hash-object`), rendezve, `sha256`-tal összegezve — a `specs/`, a `docs-generated/` és a `framework_files` listája nélkül (a `D1`–`D2` közös modulja számolja; a `--append` menet ugyanazt az értéket kapja, eltérésnél `exit 2`, mint ma a `commit`/`dirty`-nél). A `pr-round.py` a `fresh`-ben és a `skip`-ben: ha a körnek van ujjlenyomata, a `_round_clean` `dirty`-feltétele és a kör óta mért kódváltozás (`_code_diff`, a `fresh` `08`-ablaka, `_outside_doc_sync`) helyett **az ujjlenyomatot veti össze** a `HEAD` (teljes flow-ban a `08-doc-sync` commit) ugyanígy számolt ujjlenyomatával (`git ls-tree -r`): egyezés → a kör ezt a kódot validálta; eltérés → `validate` (a mai `prr_fresh_code_changed` / `prr_run_code_changed` helyett egy új sor, amely megnevezi az eltérő fájlokat); a fő ág csúcsainak behozása (a kör commitja tartalmazza őket) változatlanul feltétel. Ujjlenyomat nélküli (régi) `results.json`-nál a mai szabály marad (`dirty` → `validate`). A teljes flow-ban a `08` commit után is egyeznie kell a `HEAD`-del (a `08` csak a ciklus mappáját, a `docs-generated/`-et és a README-ket írhatja — ezek az ujjlenyomaton kívül esnek, vagy a `_outside_doc_sync` mai szabálya méri őket). **Indok:** a bizonyíték az, hogy a validált kód és a beolvasztandó kód tartalma azonos — nem a commit-történet alakja; így a VD8 marad, és egy kézi szerkesztés a kör vége után sem csúszik át.
- **`L23.9-D4` — token nélküli őr:** új `T0/scripts/review-diff/framework-files` (`tests/lib/t0scripts.py`): eldobható git-tárolóban egy ciklus-ág, amely egy forrásfájlt, a `conventions.md`-t, egy `alespec-install.json`-ban felsorolt keretfájlt (`.ci/x.sh`, `.claude/skills/…`), egy `.alespec-env/` fájlt és a `.alespec-hooks/sandbox.sh`-t változtat; a `--out` fájlban csak a forrásfájl és a `sandbox.sh` áll; a `review-diff` a `REQUIRED_SCRIPT_CASES`-be.

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| `Q1` | A `.alespec-*/` mappák közül mi maradjon ki a review diffjéből? A README-ket a telepítési lista már fedi. (a) minden `.alespec-*/` mappa, a `.alespec-hooks/` kivételével — a `sandbox.sh`-t a projekt írja, egy telepítést érintő ciklus ezt építi, tehát review-tárgy; (b) minden `.alespec-*/` mappa, a hookkal együtt; (c) csak a telepítési lista (a README-k), a mappák többi tartalma marad a diffben. | lezárva (2026-10-19) | (a) — a Felhasználó: „(a)” | `L23.9-D1`, `D4`, 1. szakasz |
| `Q2` | A `pr-round.py` kódváltozás-mérése (`skip`: a PR-kör kihagyása; `fresh`: a PR nélküli ciklusvég) is hagyja-e figyelmen kívül ugyanezeket a fájlokat? (a) igen — egy újratelepítés vagy egy `conventions.md`-sor ne bontsa meg a kihagyást és ne kérjen újravalidálást; (b) nem — a kör csak a review-ra szól. | lezárva (2026-10-19) | (a) — a Felhasználó: „(a)” | `L23.9-D5`, 1. szakasz, `P2`, `E1b` |
| `Q3` | (issue #11) Hogyan bizonyítsa a ciklusvég, hogy a javító hurok után zöldült kör ugyanazt a kódot validálta, ami a ciklus ágán commitolva áll? (a) **kód-ujjlenyomat:** a `run-tests.py` a kör indításakor a `results.json`-ba a követett fájlok tartalmának ujjlenyomatát is írja (a munkafa szerinti blob-azonosítók, a `specs/`, a `docs-generated/` és a keret fájljai nélkül — a `framework_files` listája); a `fresh` / `skip` a `HEAD` (teljes flow-ban a `08` commit) ugyanígy számolt ujjlenyomatával veti össze — egyezés = a kör ezt a kódot validálta, a `dirty` és a kör commitja óta történt commitok nem számítanak; régi, ujjlenyomat nélküli `results.json`-nál a mai szabály (`dirty` → STOP); (b) **a jelentés javaslata:** `dirty: true` mellett elfogadja, ha a kör után van `cycle-NN: 07-validate` commit, és az óta nincs kódváltozás — egyszerűbb, de nem bizonyítja, hogy a kör és a commit között a kód nem változott (a kör vége és a commit között egy kézi szerkesztés átcsúszna); (c) a `07` a zöld kör után commitol, és egy tiszta megerősítő kört futtat — a VD8 feladása, és egy kör plusz idő. | lezárva (2026-10-19) | (a) — a Felhasználó: „(a)” | `L23.9-D6`, `P2b`, `E1c` |
| `Q4` | (a plugin-vázlat, `improvements/brainstorm/08-validate-plugin-rendszer.md`, `tmp/plugin-example/`) A `review-diff.py` a leendő `agent/code-review` plugin `prepare` hookjának alakját kövesse-e (`round-NN/review-input/diff.patch` + `files.txt`; a keret rögzített kizárása és a projekt „generált könyvtárai” két külön rétegben)? (a) igen — a plugin-kör áthelyezi, nem újraírja; (b) nem, a plugin-kör dönt majd róla. | lezárva (2026-10-19) | (b) — a Felhasználó: „most nem foglalkozunk pluginekkel” | `L23.9-D2` (a kimenet `round-NN/review.diff`, változatlan) |

## 5. Végrehajtási csomagok

- **`P1` — a script és a szöveg** (`D1`–`D4`): `prompts/scripts/framework_files.py` (új), `prompts/scripts/review-diff.py` (új), `prompts/lang/status-keys.json` (`rdf_*` `ui` kulcsok, hu + en), `prompts/shared-{hu,en}/validate-steps.md` (a 2. lépés), `prompts/agents-{hu,en}/as-reviewer.md` (`inputs`, bemenet), `prompts/shared-{hu,en}/review-checklist.md` („Scope fegyelem”), `prompts/skills-{hu,en}/07-validate.md` (`:315`, ha a fájlra kell mutatni); `tests/lib/t0scripts.py` — `review-diff/framework-files`, `REQUIRED_SCRIPT_CASES`.
- **`P2` — a kódváltozás mérése** (`D5`): `prompts/scripts/pr-round.py` (`_code_diff`), `prompts/ci/ci-run-review-merge.sh` (`CE2` lista); `tests/lib/t0scripts.py` — `pr-round/skip-framework-files`.
- **`P2b` — az issue #11** (`D6`): `prompts/scripts/framework_files.py` (az ujjlenyomat függvénye), `prompts/scripts/run-tests.py` (`code_state` + `code_fingerprint`, az `--append` összevetése), `prompts/scripts/pr-round.py` (`_round_clean`, `fresh_decision`, `cmd_skip`), `prompts/lang/status-keys.json`; `tests/lib/t0scripts.py` — `pr-round/fresh-after-fix-loop` (zöld kör `dirty: true` + a javítás a `07` commitban → `exit 0`; a `07` commit után egy kézi kódváltozás → `exit 1`), és a `skip` párja.
- **`P3` — a dokumentáció** (9. szakasz, mindkét nyelven) és a meta-prompt.
- **`P4` — a referencia-jegyzék** (`--type smoke --level 0 --accept`) — a `P3` után (a `.alespec-docs/` is települ).
- **`P5` — a próbák:** a záró keret-teszt (6.1); a demó PR #3 újrafuttatása a Felhasználóé.

## 6. Elfogadási próbák

- **`E1`** — `T0/scripts/review-diff/framework-files` zöld; a `T0/completeness` a `review-diff`-et kötelező esetként ismeri.
- **`E1b`** — `T0/scripts/pr-round/skip-framework-files` zöld, a régi `pr-round/*` esetek is; `grep -n "framework_files.py" prompts/ci/ci-run-review-merge.sh` a `CE2` listában.
- **`E1c`** (issue #11) — `T0/scripts/pr-round/fresh-after-fix-loop` és a `skip` párja zöld; a jelentés két elfogadási feltétele: a javító hurok utáni, `dirty: true` kör a `07` + `08` commit után átmegy a `fresh`-en; a `07` commit után még commitolatlan (vagy utána commitolt) kódváltozással `exit 1`.
- **`E2`** — `grep -n "review-diff.py" prompts/shared-{hu,en}/validate-steps.md` fájlonként a 2. lépésben; a régi `git diff <target>...HEAD -- . ':(exclude)specs/**'` sor nincs meg; `lang-parity-check.py` default és `--strict`, `product-text-check.py --check` zöld.
- **`E3`** — a doksi söprése (9. szakasz); `docs-tree-check.py`, `improvement-status.py --check` zöld.
- **`E4`** — a demó PR #3 (a Felhasználó lépése, a beolvasztás és a CI `main`-re telepítése után): a review nem ad leletet a `conventions.md`-re.
- **`E5`** — a záró keret-teszt zöld (6.1).

### 6.1 Tesztelés

A kör két új scriptet (`review-diff.py`, `framework_files.py`), a `pr-round.py`-t, a CI-belépő `CE2` listáját, a validálás közös blokkját (a `07` és a `validate-quick-flow` emeli be), egy ágens- és egy szempontlista-szöveget, a nyelvi táblát, a tesztkészlet T0-modulját és a dokumentációt érinti. A javasolt terv **token nélküli**: T0 + T1 + T1′ (`--type full --level 0 --level 1 --level 1p`), a Felhasználó állandó szabálya szerint (T2/T3 csak kifejezett kérésre). A scriptek viselkedését a `T0/scripts/review-diff/framework-files` és a `T0/scripts/pr-round/skip-framework-files` méri, a `CE2` listát a T1 CI-esetei; a reviewer ítéletét (LLM) a demó PR-köre (`E4`). A számolt `--auto` hatókör (`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list23.9.md`, 2026-10-19): a **teljes mátrix** (a `status-keys.json` és a minden validáló skillbe beemelt `validate-steps.md` miatt) — **1215 eset, ~38 perc**, tokenekkel; ennél a terv szűkebb — a token nélküli részhalmaz fut, a Napló a számolt és a futott hatókört is rögzíti, a `can-merge` `--auto` feltételét a Felhasználó oldja fel.

```framework-test
type: auto
paths:
  - prompts/scripts/review-diff.py
  - prompts/lang/status-keys.json
  - prompts/shared-hu/validate-steps.md
  - prompts/shared-en/validate-steps.md
  - prompts/agents-hu/as-reviewer.md
  - prompts/agents-en/as-reviewer.md
  - prompts/shared-hu/review-checklist.md
  - prompts/shared-en/review-checklist.md
  - prompts/skills-hu/07-validate.md
  - prompts/skills-en/07-validate.md
  - prompts/scripts/pr-round.py
  - prompts/scripts/framework_files.py
  - prompts/scripts/run-tests.py
  - docs/hu/conventions.md
  - docs/en/conventions.md
  - docs/hu/cycle-artifacts.md
  - docs/en/cycle-artifacts.md
  - docs/hu/centralized-ci.md
  - docs/en/centralized-ci.md
  - prompts/ci/ci-run-review-merge.sh
  - tests/lib/t0scripts.py
  - tests/golden/manifest.txt
  - docs/hu/skills-and-agents.md
  - docs/en/skills-and-agents.md
  - docs/hu/self-healing-loops.md
  - docs/en/self-healing-loops.md
  - docs/hu/troubleshooting.md
  - docs/en/troubleshooting.md
  - ale-spec-directory-structure.md
  - improvements/meta-improve-prompts.md
extra: []
skip_exemptions: []
refresh_states: []
```

## 7. Napló

- 2026-10-19 — felvétel a Felhasználó kérésével, a `list23.8` beolvasztása után (`main` `ebd5299`); a reviewer diffje, a „Scope fegyelem” pont, a kiváltó eset, a telepítési lista és a `pr-round.py` kódváltozás-mérése mérve (2. szakasz). A Felhasználó (a) döntése (`D1`) a felvétel előtt született.
- 2026-10-19 — `Q1` lezárva: (a) — minden `.alespec-*/` mappa kimarad, a `.alespec-hooks/` kivételével (`D1`, `D4`).
- 2026-10-19 — `Q2` lezárva: (a) — a `pr-round.py` kódváltozás-mérése ugyanazzal a kizárási listával (`D5`); a lista egy közös modulban (`framework_files.py`, a `D2` pontosítva), a `CE2` kötelező listája bővül (mérve, `ci-run-review-merge.sh:552-556`). Nyitott kérdés nincs.
- 2026-10-19 — bővítés (a Felhasználó kérése): az issue #11 — a mai `main`-en újramérve (2. szakasz: a `code_state` minden követett fájlt néz, a VD8 miatt minden javítás utáni kör `dirty`, a `fresh` és a `skip` ezt elutasítja, és a `fresh` a kör commitja óta a javításokat is látja); a fejlécbe a `Forrás:` sor; új `Q3` (a bizonyíték módja), `P2b`, `E1c`, a 9. szakasz új sorai. A plugin-vázlattal való átfedés (a Felhasználó jelzése) → `Q4`.
- 2026-10-19 — `Q3` lezárva: (a) — a kör kódjának ujjlenyomata (`D6`); a `fresh` és a `skip` a validált és a commitolt kód tartalmát veti össze, a régi `results.json`-ra a mai szabály.
- 2026-10-19 — `Q4` lezárva: (b) — a plugin-illesztés nem e kör témája; a `review-diff.py` a `D2` szerinti saját alakot kapja. Nyitott kérdés nincs.

## 8. Végrehajtási utasítás

1. A sorrend: `P1` → `P2` → `P3` → `P4` → `P5`; csomagonként egy commit (`feat|fix|docs: improve-list23.9 Pk — <félmondat>`), a `-tasks.md` pipájával és egy Napló-sorral.
2. Minden commit előtt a kötelező ellenőrzések (`improvements/framework-development.md` 1.); a script-csomagnál a T0 (`--type smoke --level 0`; a `P4` előtt a referencia-jegyzék eltérése várt); a `/tmp/alespec-ft-*` munkamappák minden futás után törölve.
3. A script minden kiírt szövege `ui` kulcs, mindkét nyelven.
4. Tokent használó próba nem fut; a demó PR-köre a Felhasználóé.

## 9. Dokumentáció

Mérés (2026-10-19): `grep -rn "RV-SC\|forráskódra szűk\|exclude)specs\|scope creep\|terven kívüli\|Scope fegyelem"` és `grep -rln "as-reviewer"` a `docs/hu`, `docs/en` fán, a nyitólapokon, az `ale-spec-directory-structure.md`-ben, a `framework-development.md`-ben és a meta-promptban.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/skills-and-agents.md` · `docs/en/skills-and-agents.md` | az agent-index `as-reviewer` sora (`:48`) | „Git diff code review” → a ciklus diffje a keret fájljai (a telepített keretfájlok, a `conventions.md`) nélkül, a `review-diff.py`-ból | `D1`, `D2` |
| `docs/hu/self-healing-loops.md` · `docs/en/self-healing-loops.md` | a 07 szakasza (`:147`, `:167` — az `as-reviewer` a ciklus diffjére) | egy mondat: a diff a keret fájljai nélkül, scriptből | `D2` |
| `docs/hu/troubleshooting.md` · `docs/en/troubleshooting.md` | a CI-sorok mellé | új sor: „A review terven kívüli változásnak vette a `conventions.md` / egy keretfájl változását (`Must fix`, a javító megállt)” → régi keret; újratelepítés, a PR köre újraindítható | `D1` |
| `docs/hu/conventions.md` · `docs/en/conventions.md` | a PR nélküli ciklusvég mérése (`:97`, „tiszta munkafán futott … a `specs/` és a `docs-generated/` nem számít”) | a `Q3` szerinti bizonyíték (a kör kódja = a commitolt kód), a keret fájljai nem számítanak | `D5`, `Q3` |
| `docs/hu/centralized-ci.md` · `docs/en/centralized-ci.md` | a validálás kihagyása (`:357`, a három feltétel) | ugyanez a `skip`-re | `D5`, `Q3` |
| `docs/hu/cycle-artifacts.md` · `docs/en/cycle-artifacts.md` | a `results.json` sora (`:39`) | az új ujjlenyomat-mező (`D6`) | `Q3` |
| `docs/hu/troubleshooting.md` · `docs/en/troubleshooting.md` | a `09` megállásának sora (`:25`, „nincs érvényes zöld validálás”) | az ok listája: a javító hurok után régi keretben mindig megállt — újratelepítés | `Q3` |
| `ale-spec-directory-structure.md` | a scriptek táblája; a `pr-round.py` sora (`:153`), a `run-tests.py` sora | új `review-diff.py` és `framework_files.py` sor; a `pr-round.py` kódváltozás-mérése a keret fájljai nélkül, a `Q3` szerinti bizonyítékkal; a `run-tests.py` az ujjlenyomattal | `D2`, `D5`, `Q3` |
| `docs/{hu,en}/quality-gates.md`, `conventions.md` `:91` (a `05` rebase-fájllistája, nem érintett), `full-flow.md` (`:131` — a `fresh` egy félmondatban, a feltételeit nem sorolja), `routes.md`, `model-selection.md`, `installation.md`, `upgrade.md`, `platform-integration.md`, `alespec-sdlc.md`, `process-diagram.md`, `full-flow.md`, `lightweight-flow.md`, `README.md` (a `docs/` fában) · `README.md` · `README-HU.md` | — | **nem érintett** (mérve: az `as-reviewer`-t a nevén említik, a diff szűkítését nem írják le) | — |
| `improvements/framework-development.md` | — | **nem érintett** (mérve) | — |
| `improvements/meta-improve-prompts.md` | a scriptek táblája (új sor), a `validate-steps.md` és a `review-checklist.md` sora a közös blokkok táblájában, a `pr-round.py` és a `ci-run-review-merge.sh` sora (`D5`), „A promptok aktuális állapota” | `list23.9`-bejegyzés | mind |
