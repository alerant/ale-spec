# `list24.2` — a validált kód és a commitolt kód eltérése már a `07`-ben, és a tesztfutás nem követett termékei

> **Állapot:** `Specifikáció alatt` (2026-10-22) — felvéve
> **Branch:** `improve-list24.2`
> **Forrás:** https://github.com/berkiadamalerant/ale-spec/issues/11, https://github.com/berkiadamalerant/ale-spec/issues/12
>
> A Felhasználó célja (2026-10-22): *„a kör célja javítani: most fordult ez elő 3. szor … Már kétszer javítottuk. Nagyon elegem van.”* — egy projekt ciklusvége (`/as-merge-deploy-test`, `pr-round.py fresh`) harmadszor állt meg azzal, hogy a validált kód ujjlenyomata eltér a `HEAD`-étől. Ezúttal a két eltérő fájl (`config/redis/user-credentails-invalid/password`, `…/username`) egy teszt által a munkafába írt, nem követett fájl volt. Kiindulás: `main` `3723a7e`. A kör a `list23.9` → `list24` → `list24.1` ujjlenyomat-szálának folytatása, ezért alsorszám. A Felhasználó kérésére (2026-10-22) a kör forrása a két nyitott issue is: **#11** (az első megállás, a `list23.9` javította, de nyitva maradt) és **#12** (a tesztfutás idegen `specs/` mappája — ugyanez a projekt, ugyanez a hibaosztály).

## 1. A kör hatóköre

**Benne van:**

- a nem követett, nem gitignore-olt fájlok kezelése a kód ujjlenyomatában: a tesztfutás terméke egy `.gitignore`-sorral, újravalidálás nélkül kerüljön ki (a Felhasználó döntése, `Q1`);
- a validált és a commitolt kód összevetése **a `07` (és a `validate-quick-flow`) záró commitja előtt** — az eltérés ott álljon meg, ne a ciklusvégen;
- a ciklusvég (`fresh`, `skip`) megállása mellékterméknél a valódi teendőt mondja (`.gitignore` vagy commit), ne a végtelen hurkot adó `/as-validate`-et;
- egy nem megállító figyelmeztetés a `run-tests.py`-ban: a kör elején a nem követett kódfájlok, a futás után a tesztfutás által a munkafába írt fájlok;
- egy mellékhiba: az ujjlenyomat ideiglenes indexe elveszti az index módosítási idejét, és ritkán elavult fájltartalom kerül a validált fába (mérve, 2.5);
- **#12:** a `specs/` alatti, az aktuális cikluson kívüli, nem követett fájl vagy mappa **megállítja** a fázis-záró commitot (minden ciklusos fázisban) és a `07` záró kapuját (a Felhasználó döntése, `Q2`); az `as-test-reviewer` szabálya a `specs/`-be író tesztre;
- **#11:** a beolvasztáskor lezárul (a `list23.9` javította, ez a kör a harmadik esetet zárja);
- **a hiba végleges kizárásának próbája** (a Felhasználó kérése, 2026-10-22: *„borzasztóan erősen le kell tesztelni ezt a validációs merge-test-deploy hibát, hogy 100%-ban többet ne jöjjön elő”*): a teljes lánc (`run-tests.py` kör → `07` záró commit → `08` → `09` `fresh` / `skip`) kimondott garanciái a T0-ban forgatókönyvenként és rögzített magú véletlen műveletsorokon, a végigfutás egy új beültetett hibája, és a valódi projekt visszajátszása (`L24.2-D9`–`D11`);
- a T0-esetek, a dokumentáció.

**Nincs benne:**

- a #12 harmadik javaslata gépi kapuként (regex a `test-substance-check.py`-ban a `specs/`-be író tesztre) — a szöveges szabály az `as-test-reviewer`-ben benne van (`L24.2-D8`), a regex hamis riasztásra hajlamos és nyelvenként más;
- a projekt saját teendője (a teszt átírása, hogy ideiglenes mappába írjon) — a záró üzenetben mondjuk meg, nem a keret dolga.

## 2. A mért állapot (2026-10-22, `main` `3723a7e`)

### 2.1 A projekt megállása

A projekt (`flowx-token-exchange-java`, `specs/cycle-11-central-redis-migration`):

- a telepítések vegyesek: `.claude/alespec-install.json` `improve-list24 @ c2b3eeb`, `dirty: true` (2026-10-20); `.agents/` `main @ b10e609` (2026-10-20); `.github/` `main @ 8c4cc61` (2026-10-15). A mai `main` ugyanígy viselkedik (2.3, 2.4 — a hibát a mai `main`-en reprodukáltam), ezért a verzió-eltérés nem magyarázza a hibát;
- `test-report/validate/round-07/results.json`: `commit: fb9bdc1e53dc…`, `dirty: true`, `code_fingerprint: 7759ce9e…`, `code_tree: 9839a00a…`, `started_at` = 2026-10-21 23:36;
- `git ls-tree -r 9839a00a…` tartalmazza a `config/redis/user-credentails-invalid/password` és `…/username` fájlt; a `HEAD` (`084c820`, a `08-doc-sync` után) nem; a munkafában ott vannak, nem követettek, nem gitignore-oltak (`git check-ignore` üres), a módosítási idejük 2026-10-21 23:01 — **a 7. kör előtt**, egy korábbi tesztfutásból;
- a fájlokat a projekt tesztje írja: `test/integration/cycle_28_redis_sentinel_test.py:219` (`cred_dir = Path("config/redis/user-credentails-invalid")`). Minden futás újra létrehozza őket — **a `09` által adott teendő (`/as-validate` → `/as-doc-sync` → `/as-merge-deploy-test`) ezért végtelen hurok**: az újravalidálás ugyanígy beleméri a fájlokat, a `07` commitja ugyanígy nem viszi, a `09` ugyanígy megáll;
- a munkafában egy `specs/cycle-26-flowxai-client-and-dev-backend-e2e/` mappa is áll (szintén tesztfutás terméke, a projekt saját `.alespec-issues/11-…` elemzése szerint); ez a `specs/` alatt van, az ujjlenyomatból kimarad, a megállásban nem játszott szerepet.

### 2.2 A három megállás

| # | mikor | az ok | a javítás |
|---|---|---|---|
| 1 | 2026-10-19, issue #11 | a javító hurok commitolatlan javításai miatt `dirty: true`, a `fresh` ezt nem fogadta el | `list23.9`: a kód ujjlenyomata (`code_fingerprint`) |
| 2 | 2026-10-20/21 | az ujjlenyomat egy gitignore-olt `test-runs/` mellett csendben elmaradt; utána a régi körön az ok nem látszott | `list24` (a `git add` kizáró pathspec-je), `list24.1` (a megállás oka) |
| 3 | 2026-10-22 | a validált fában egy nem követett tesztfutás-termék, amelyet a `07` commitja nem vitt | ez a kör |

Mindhárom ugyanabból a résből jön: **a keret a validált kódot és a commitolt kódot csak a ciklusvégen veti össze**, ahol az eltérés teendője a drága újravalidálás. A korábbi javítások egy-egy esetet kezeltek; ez a kör az összevetést a `07` záró commitja elé hozza (ott a teendő olcsó: egy `--add` vagy egy `.gitignore`-sor), és a mellékterméknek kimondott helyet ad.

### 2.3 Az ujjlenyomat számítása

- `prompts/scripts/framework_files.py:175-209` `worktree_tree()`: a valódi index másolatából (`shutil.copyfile`, `:192`) egy ideiglenes indexbe `git add -A -- . :(exclude)…` (`:201`) — a követett fájlok és **minden nem gitignore-olt új fájl** a munkafa tartalmával; a `code_excluded()` (`:139-143`) a `specs/`, a `docs-generated/`, a `test-runs/`, a `README*` és a keret fájljait hagyja ki. A `.gitignore` fájlok kódnak számítanak.
- `prompts/scripts/run-tests.py:743-753` `code_fingerprint()`, hívva a kör **elején** (`:1404`, `:1789`) — a futás előtt meglévő nem követett fájlok tehát benne vannak, a futás közben keletkezők nem.
- `prompts/scripts/pr-round.py:220-232` `_fingerprint_differs()`: `rev_fingerprint("HEAD")` vs. a tárolt `code_fingerprint`; eltérésnél a `fingerprint_diff(code_tree, "HEAD")` nevezi meg a fájlokat. A `fresh` (`:492-497`) és a `skip` (`:311-317`) ezzel dönt; a megállás szövege `prr_fresh_fingerprint_changed` / `prr_run_fingerprint_changed` (`prompts/lang/status-keys.json:2857-2858`, en `:5717-5718`), a teendő minden esetben az újravalidálás (`fresh_decision` `stale()`, `:454-465`).

### 2.4 A `07` záró commitja

- `prompts/scripts/phase-commit.py:127` — a `07` szabálya `cycle+tracked`: `git add -A -- <ciklus>` és `git add -u` (`:563-575`); a ciklus mappáján kívüli **nem követett** fájlt csak a `--add <fájl>` viszi (`prompts/shared-hu/phase-commit.md:30`).
- `:526-533` — a `07`-nél és a `validate-quick-flow`-nál (`CLOSE_GATE_PHASES`, `:149`) `--result pass` mellett a `validate-gate-check.py --stage close` fut; az ujjlenyomatot **sem ez, sem a `phase-commit.py` nem veti össze** a stage-elt fával.
- **Reprodukálva a mai `main`-en** (scratchpad, `framework_files` modulként): egy commitolt `src/a.py`, a munkafában módosítva és egy nem követett `config/redis/creds-invalid/{password,username}` → `worktree_fingerprint()` → `git add specs/cycle-01` + `git add -u` + commit → `rev_fingerprint("HEAD")` ≠ a validált; `fingerprint_diff` = a két nem követett fájl (és az alábbi 2.5 miatt a `src/a.py`); a munkafában `?? config/`.

### 2.5 Mellékhiba: elavult tartalom a validált fában

A 2.4 próbájában a validált fa a `src/a.py`-t a **régi** tartalommal (`x=1`, blob `bafc5d9`) hordozta, pedig a munkafában már `x=2` állt. Az ok a „racy git” jelenség: a `shutil.copyfile` (`framework_files.py:192`) a valódi index másolatának mai módosítási időt ad, így a git nem látja, hogy egy, az index írásával azonos másodpercben módosított, azonos méretű fájlt újra kell olvasnia. Mérve (scratchpad, 60 próba: commit, majd azonnal azonos méretű módosítás, majd `worktree_fingerprint`): **`copyfile` 7/60 elavult, `shutil.copy2` (a módosítási idő megtartásával) 0/60.** A következmény: a validált ujjlenyomat ritkán egy nem futott kódállapotot ír le — egy hamis eltérés a ciklusvégen, vagy (ha a régi tartalom egyezik a commitolttal) egy hamis egyezés.

### 2.6 A két issue a mai `main`-nel összevetve

- **#11** (2026-10-19, `main @ 8c4cc61`): a javító hurok utáni `dirty: true` kör a `fresh`-en. A mai `main`-en javítva (`list23.9`, `code_fingerprint`; `T0/scripts/pr-round/fresh-after-fix-loop`). Az issue `in-progress` címkével nyitva maradt — a `list23.9` beolvasztásakor nem zárult le. A 2.2 táblájának 1. sora; ez a kör a 3. esettel a hibaosztályt zárja, a beolvasztáskor `completed`.
- **#12** (2026-10-22, `main @ b10e609`, `antigravity`): a tartalma azonos a projekt `.alespec-issues/11-test-execution-pollutes-specs.public.md`-jével (fölötte a fejléc-tábla). Mérve a mai `main`-en: a `phase-commit.py` fázistáblájában (`:118-142`) a második oszlop (írási határ) csak a `02`, `03a`, `03b`, `04` és a quick-flow 1–2. fázisánál `True` — a `06`, `07`, `08`, `validate-quick-flow` záró commitja a ciklus mappáján kívüli **nem követett** utat nem nézi; a `07` szabálya (`cycle+tracked`) nem viszi, és a commit után a munkafában hagyja. A `validate-gate-check.py --stage close` a ciklus mappáját méri. A `run-tests.py` a futás előtti és utáni munkafát nem veti össze. A javaslat 3. pontja (`as-test-reviewer`): a `prompts/agents-hu/as-test-reviewer.md` „Mit mérsz” (`:37`) a munkafába író tesztet nem említi.

### 2.7 A `09` prompt és a doksi

- `prompts/skills-hu/09-merge-deploy-test.md:118-125` és a `lang/09-merge.md#fo-ag-stop` blokk: az `exit 1` teendője mindig a szinkron és/vagy a validálás.
- `prompts/scripts/validate-gate-check.py` `--stage start --folder validate`: a `[validate-loop]` nélküli `Kész` `tasks.md`-t akkor fogadja el, ha a `fresh_decision` `kind`-ja `validate` (`list23.5`).
- A doksi az ujjlenyomatot négy oldalon írja le (9. szakasz).

## 3. Döntések

- **`L24.2-D1` — A validált kód a git által vihető kód; a mai `.gitignore` szerinti, nem commitolt fájl és maga a `.gitignore` nem kód** (a Felhasználó döntése, `Q1`: A). A nem követett, nem gitignore-olt fájl **továbbra is** beleszámít a kör ujjlenyomatába (a tesztek azzal futottak; így az elfelejtett új forrásfájl nem csúszik át). Változik:
  1. a `code_excluded()` a `.gitignore` fájlokat (`(^|/)\.gitignore$`) is kihagyja, mint a `README*`-t;
  2. új közös függvény a `framework_files.py`-ban: `tree_fingerprint(tree, root, revs, base)` — egy fa ujjlenyomata, amelyből a kódkizárás mellett kimarad minden út, amely **nincs a `base` (a `HEAD`) fájában, és a mai ignore-szabályok szerint ignorált** (`git check-ignore --no-index --stdin`, egy hívás);
  3. az összevetés (`pr-round.py` `_fingerprint_differs`, a `run-tests.py --append` eltérés-vizsgálata, és az új `07`-ellenőrzés, `L24.2-D2`): ha a kör `code_tree`-je ebben a tárolóban megvan, a két oldal ujjlenyomata a `tree_fingerprint()`-ből jön (a kör fája és a `HEAD` / a stage-elt fa), a tárolt `code_fingerprint` csak akkor dönt, ha a fa nincs meg (másik gépen készült kör) — ilyenkor a mai szabály marad;
  4. a következmény: egy tesztfutás termékére **egy `.gitignore`-sor és egy commit elég** — a kör érvényes marad, újravalidálás nem kell. A mostani projekt-eset így: `config/redis/user-credentails-invalid/` a `.gitignore`-ba, commit, `/as-merge-deploy-test`.
- **`L24.2-D2` — A `07` és a `validate-quick-flow` záró commitja az ujjlenyomatot a commit előtt méri.** A `phase-commit.py` a `CLOSE_GATE_PHASES`-nél, `--result pass` mellett, a stage után és a commit előtt: a stage-elt fa (`git write-tree`) ujjlenyomatát (`tree_fingerprint`) összeveti a kör-mappa (`validate` / a quick-flow mappája) utolsó zöld teljes körének ujjlenyomatával (a `pr-round.py` kör-olvasóját modulként használja, a `validate-gate-check.py` mintájára). Ujjlenyomat nélküli kör → nincs összevetés (a `list24.1` útja marad). Eltérésnél **`exit 1`, commit nélkül**, a stage visszavonva (`git reset -q`, a munkafa érintetlen), és az eltérő fájlok osztályonként, mindegyik a teendőjével:
  - **a validált kódban benne van, nem követett, és a commit nem viszi** → „ha a kód része: `--add <fájl>`; ha a tesztfutás terméke: egy sor a `.gitignore`-ba, és a `.gitignore` a `--add .gitignore`-ral a commitba — újravalidálás nem kell”;
  - **a zöld kör óta változott, vagy a kör után került be** (követett fájl más tartalommal, vagy a commitban van, a validált fában nincs) → „a zöld kör óta változott: új validálási kör kell”.
  A `prompts/shared-{hu,en}/phase-commit.md` `exit 1` felsorolása kiegészül ezzel az okkal és a fájlonkénti kérdéssel (kód vagy tesztfutás terméke — a felhasználó dönt; a mellékterméknél a teszt átírását is javasolja).
- **`L24.2-D3` — A ciklusvég megállása mellékterméknél nem újravalidálást kér.** A `fresh` és a `skip`: ha az összes eltérő fájl olyan út, amely a kör fájában benne van, a kör commitjának (`commit`) és a `HEAD`-nek a fájában nincs (vagyis a kör idején nem követett fájl volt, és nem került be), új kulcs és új `kind`: `prr_fresh_untracked_left` / `prr_run_untracked_left` — „a validált kódban nem követett fájlok voltak, amelyeket a commit nem vitt: …”, a teendő: ha a kód része, commitold őket változatlan tartalommal; ha a tesztfutás terméke, vedd fel a `.gitignore`-ba és commitold; utána újra `/as-merge-deploy-test` — **`/as-validate` nélkül**. A `fresh_decision` `kind`-ja `untracked`; a `validate-gate-check.py --stage start --folder validate` ezt **nem** veszi a validálás okának (a belépő a `09` teendőjét nevezi meg). A `09` prompt `exit 1` leírása (`09-merge-deploy-test.md` és a `lang/09-merge.md#fo-ag-stop`, mindkét nyelven) egy félmondattal kiegészül. A vegyes eltérés (nem követett és változott kód is) a mai `validate` ág marad, a fájlok osztályával.
- **`L24.2-D4` — Az ideiglenes index a módosítási idővel együtt másolódik.** `framework_files.py:192`: `shutil.copyfile` → `shutil.copy2` (2.5: 7/60 → 0/60). Új T0-eset, amely a hibát determinisztikusan előállítja (a valódi index módosítási idejét a fájléval azonos másodpercre állítja, `os.utime`).
- **`L24.2-D5` — A `run-tests.py` figyelmeztet a nem követett fájlokra (nem megállító).** (a) A kör elején, a `code_fingerprint` mellett: a validált fába került, nem követett kódfájlok (a fa és az index különbsége) egy `⚠` sorban, a teendővel („a záró commit csak `--add`-dal viszi; ha a tesztfutás terméke, `.gitignore`”). (b) A futás után: a futás alatt keletkezett vagy módosult (módosítási idő ≥ `started_at`), nem követett, nem gitignore-olt utak a kör mappáján és a `test-runs/`-on kívül — a `specs/` alatt is — egy `⚠` sorban („a tesztfutás a munkafába írt: …; a teszt javítása vagy `.gitignore`”). A `results.json` nem változik. A `validate-steps.md` (mindkét nyelv) egy mondatban mondja meg, hogy ezt a sort a kör riportjába (`validation-report.md`) a kör soraként átviszed, és a záró commit előtt a `L24.2-D2` szerint döntesz.
- **`L24.2-D6` — A régi ujjlenyomat-formula.** Az `L24.2-D1` 1. pontja (a `.gitignore` kimarad) megváltoztatja a tárolt `code_fingerprint` képletét. Ha a kör `code_tree`-je megvan (a tipikus eset: ugyanazon a gépen), a `tree_fingerprint()` mindkét oldalt a mai képlettel számolja — a régi kör is érvényes. Ha nincs meg, és a `results.json`-ban nincs `fingerprint_version: 2` (új mező, a `run-tests.py` írja), a megállás ezt nevezi meg (`list24.1` tanulsága: a régi szabállyal készült bizonyíték megnevezve), és az újravalidálás a teendő. Visszafelé kompatibilitási ág nincs.

- **`L24.2-D7` — Idegen, nem követett út a `specs/` alatt: megállás minden fázis-záró commitnál** (#12; a Felhasználó döntése, `Q2`). Új közös függvény (`phase-commit.py`, a `validate-gate-check.py` modulként hívja): a `git status --porcelain --untracked-files=all -- specs/` nem követett útjai közül azok, amelyek nem az aktuális ciklus mappáján belül vannak (és nem gitignore-oltak). A `phase-commit.py` minden ciklusos fázisnál (a `NO_CYCLE_PHASES` kivételével) az írási határ után, a titok-védelem előtt: ha van ilyen út → **`exit 1`, commit nélkül**, az utak listájával (mappánként összevonva) és a teendővel: „ha egy tesztfutás terméke: töröld, és javítsd a tesztet, hogy ideiglenes mappába írjon; ha szándékos: `--keep <út>`”. A `--keep` meglévő mechanizmusa itt is érvényes. A `validate-gate-check.py --stage close` ugyanezt a függvényt hívja (`✗` sor), így a `07` záró kapuja is megnevezi. A tervezési fázisokban az írási határ (`write-scope-check.py`) ezt ma is megfogja — ott a két kimenet nem ismétlődik (az új ellenőrzés csak akkor fut, ha a fázis írási határa nem).
- **`L24.2-D8` — Az `as-test-reviewer` szabálya** (#12, 3. javaslat, szöveges szabály): a „Mit mérsz” kiegészül: a teszt nem írhat a munkafába (különösen a `specs/` alá, a forrásfába vagy a konfigurációs mappába) beégetett úttal — a kimenete ideiglenes mappába vagy a futtató által adott kimeneti mappába kerül; a megsértése `Suggested` (a `test-conventions.md` ellenkező kimondásáig). Mindkét nyelven; a `called_by` nem változik.

- **`L24.2-D9` — A lánc garanciái, gépileg mérve (T0, tokenmentes).** A korábbi három javítás egy-egy esetet tesztelt; a negyedik eset is egy olyan kombinációból jött, amelyre nem volt teszt. Ezért a próba nem esetekre, hanem **invariánsokra** épül, amelyeket minden forgatókönyv és minden véletlen sorozat végén mérünk:
  - **`G1` — nincs késői megállás:** ha a `07` záró commitja (`phase-commit.py --phase 07 --result pass`) `exit 0`-val lezárt, és utána a ciklus ágán csak a `08` fájljai, a keret fájljai, a `.gitignore` vagy a `specs/` változott, akkor a `pr-round.py fresh` és `skip` nem állhat meg ujjlenyomat-eltérés miatt (`exit 0`, vagy a fő ág miatti `sync` / `no_base_tip`);
  - **`G2` — nincs hamis zöld:** ha a `fresh` / `skip` `exit 0`, akkor a `HEAD` kódja (a kódfájlok útja és tartalma, a `git ls-tree` szerint) **pontosan** megegyezik azzal, amin a kör tesztjei ténylegesen futottak. A mérce független a `framework_files`-tól: a kör indításakor a munkafáról a git megkerülésével készült pillanatkép (`os.walk` + `sha256`, a gitignore-olt és a kizárt utak nélkül);
  - **`G3` — a teendő elég:** minden megállásnál a kimenet teendőjét gépileg végrehajtva (`--add <fájl>`, `.gitignore`-sor + `--add .gitignore`, törlés, `--keep`) a lánc **újravalidálás nélkül** zöld, ha a kód nem változott; ha változott, a teendő az új kör, és az új kör után zöld.

  **Forgatókönyvek** (`T0/scripts/fingerprint-chain/<eset>`, egy-egy eldobható tárolóban, a valódi scriptekkel — `run-tests.py` egy apró `unittest`-táblával, `phase-commit.py` `07` / `08` / `validate-quick-flow`, `pr-round.py fresh` / `skip`, `validate-gate-check.py`): (1) a hurok commitolatlan javítása; (2) új forrásfájl `--add`-dal; (3) ugyanaz `--add` nélkül → `07` megáll; (4) a kör előtt meglévő, nem követett teszttermék → `07` megáll → `.gitignore` → zöld; (5) a futás közben keletkező teszttermék → nem kerül a kódba, `⚠` sor; (6) teszttermék gitignore-olt mappában; (7) teszttermék a `specs/` alatt → `L24.2-D7` megállás; (8) követett fájl módosítva a zöld kör után → megáll, új kör; (9) követett fájl törölve a zöld kör után; (10) azonos másodpercben azonos méretre módosított fájl (a „racy” eset, `os.utime`-mal kikényszerítve); (11) csak `.gitignore`-változás a `07` és a `09` között; (12) újratelepítés (`alespec-install.json` `files`) a `07` és a `09` között; (13) a `08` `README*`-je és `docs-generated/`-je; (14) szóközös és ékezetes fájlnév; (15) a végrehajthatósági bit változása; (16) CRLF-sorvégű fájl `core.autocrlf` mellett; (17) a fő ág behozása (`/as-synchronize-cycle` útja) utáni újravalidálás; (18) a kör fája nincs meg (másik gépen készült kör) — régi és új képlettel; (19) quick-flow (`validate-quick-flow` záró commitja); (20) PR-út (`skip`); (21) a mostani projekt pontos alakja (`config/redis/<x>-invalid/{password,username}`, 13 és 0 bájt, a kör előtt keletkezve, a `HEAD`-ben egy testvér-mappa követett).

  **Véletlen műveletsorok** (`T0/scripts/fingerprint-chain/random`): rögzített magokkal (1…300), sorozatonként 3–8 lépés a forgatókönyvek műveleteiből (fájl létrehozása / módosítása / törlése, követett vagy nem, a `.gitignore` bővítése, kör indítása, a futás alatti teszttermék, `07` záró commit, a megállás teendőjének végrehajtása, `08` commit, újratelepítés, fő ág-előrelépés + szinkron), minden sorozat végén `G1`–`G3`. Bukáskor a napló a magot és a lépéssort írja, és `--seed <n>`-nel egyenként visszajátszható. Ha a 300 sorozat a T0 párhuzamos futásában 3 percnél tovább tart, a szám a Naplóba írt méréssel csökkenthető, de 100 alá nem.
- **`L24.2-D10` — A végigfutás beültetett teszttermékkel** (a Felhasználó döntése, `Q3`; a terv `type: e2e`). A `07` előtti beültetés (a `07-validate` `INJECT`-je, a `break_return` mellé, ugyanabban a commitban) egy tesztet is felvesz a fixture-be, amely minden futáskor egy nem követett, nem gitignore-olt fájlt ír (`tmp-out/run.log`). Az 1. kör (a `slugify`-hiba miatt piros) létrehozza, így a 2., zöld kör ujjlenyomatában benne van — pontosan a projekt-eset. Új ellenőrzések a `07` lépésén: a `.gitignore` lefedi a `tmp-out/`-ot, `git ls-files tmp-out` üres, tiszta munkafa, és a lépés naplójában a `phase-commit.py` új megállása legalább egyszer (a mechanizmus valóban hatott); a `08` lépésén a meglévő `pr-round.py fresh` kapu `exit 0`; a `09` a beolvasztásig fut. A PR-ág (`09a` → `09b`) a `08` utáni állapot másolatán indul, a `skip` döntése a `09b` naplójában mérve. Új ág és új lépés nincs (a költség a `07` hosszabb menete). Ha a futás a 2 USD-s keretet túllépi, **nem emeljük csendben**: a végrehajtás megáll, és a Felhasználó dönt.
- **`L24.2-D11` — A valódi projekt visszajátszása, a repón kívül.** A végrehajtás végén a kör ágáról telepítve (`install.sh --path <a projekt scratchpad-másolata> --force`, a projekt mindhárom platformjára) a `flowx-token-exchange-java` `cycle-11` mostani állapotán: `pr-round.py fresh` → `kind: untracked`, a két fájllal, `/as-validate` nélkül; a `.gitignore`-sor és egy commit után → `exit 0`. A másolat a scratchpadben, a projekt repója érintetlen, ügyfél-adat a keret repójába nem kerül (`PT11`); a Naplóba csak az eredmény (a kilépő kódok és a `kind`).

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| `Q1` | Mi számítson validált kódnak, ha a munkafában nem követett, nem gitignore-olt fájl van? (A: marad + a mai `.gitignore` szerint számolt összevetés és a `07`-ellenőrzés; B: csak a követett fájlok; C: a tesztfutás termékeinek automatikus kizárása) | lezárva, 2026-10-22 | **A** | `L24.2-D1`, `L24.2-D2` |
| `Q2` | Hol álljon meg a keret, ha a `specs/` alatt az aktuális cikluson kívüli, nem követett út van (#12)? (minden fázis-záró commit / csak a `07` és a `validate-quick-flow` / csak figyelmeztetés) | lezárva, 2026-10-22 | **minden fázis-záró commit**, a `07` záró kapuja ugyanazzal a függvénnyel | `L24.2-D7` |
| `Q3` | A tokenmentes lánc-tesztek mellé fusson-e a kör végén végigfutás (`type: e2e`) is, beültetett teszttermékkel a `07` előtt? | lezárva, 2026-10-22 | **igen** — `type: e2e` | `L24.2-D10`, 6.1 |

## 5. Végrehajtási csomagok

- **`P1` — `framework_files.py`** (`L24.2-D1` 1–2., `L24.2-D4`): `.gitignore` a kódkizárásban; `tree_fingerprint()`; `copy2`; a modul docstringje. T0: `framework-files/gitignore-not-code`, `framework-files/ignored-untracked-dropped` (a `HEAD`-ben nem lévő, most ignorált út kimarad, a `HEAD`-ben lévő ignorált minta alá eső követett fájl nem), `framework-files/racy-index`.
- **`P2` — `pr-round.py`, `run-tests.py`, `validate-gate-check.py`, a nyelvi kulcsok** (`L24.2-D1` 3., `L24.2-D3`, `L24.2-D5`, `L24.2-D6`): az összevetés a `tree_fingerprint()`-ből; az `untracked` `kind` és a két új kulcs (hu, en); a `run-tests.py` két `⚠` sora és a `fingerprint_version`; a `validate-gate-check.py` belépője. T0: `pr-round/fresh-untracked-ignored` (a projekt-eset: nem követett termék a kör fájában → `.gitignore` + commit → `exit 0`), `pr-round/fresh-untracked-left` (`kind: untracked`, a teendőben nincs `/as-validate`), `pr-round/skip-untracked-left`, `pr-round/fresh-old-formula-no-tree`, `run-tests/untracked-warning` (mindkét sor), `validate-gate-check/untracked-not-revalidate`.
- **`P3` — `phase-commit.py` és a `phase-commit.md`** (`L24.2-D2`): az összevetés a stage után, a commit előtt; a két osztály a teendővel (hu, en kulcsok); a stage visszavonása; a `shared-{hu,en}/phase-commit.md` `exit 1` sora. T0: `phase-commit/close-fingerprint-untracked` (`exit 1`, nincs commit, az index a `HEAD`-é, `--add .gitignore` + `.gitignore`-sorral újrahívva `exit 0`), `phase-commit/close-fingerprint-changed`, `phase-commit/close-fingerprint-add` (a `--add <fájl>` útja → `exit 0`).
- **`P3b` — idegen `specs/` út** (`L24.2-D7`): a közös függvény, a `phase-commit.py` lépése, a `validate-gate-check.py --stage close` sora, a kulcsok (hu, en), a `shared-{hu,en}/phase-commit.md` `exit 1` felsorolása. T0: `phase-commit/foreign-specs-untracked` (a `07` és a `06` is `exit 1`, nincs commit; `--keep`-pel `exit 0`; törlés után `exit 0`), `phase-commit/foreign-specs-planning-once` (a `03a`-nál egy megállás, nem kettő), `validate-gate-check/close-foreign-specs`.
- **`P3c` — a lánc-tesztek** (`L24.2-D9`): a független pillanatkép (a `G2` mércéje), a 21 forgatókönyv és a véletlen sorozatok egy közös meghajtóval (`tests/lib/t0chain.py`, a `t0scripts.py` mellett), a `--seed` visszajátszás; a `fingerprint-chain` a `REQUIRED_SCRIPT_CASES`-be. **A csomag kész-feltétele:** mind a 21 forgatókönyv és mind a 300 mag zöld, **és a mai `main` scriptjeivel (`git archive 3723a7e prompts/scripts`) a (3), (4), (10) és (21) forgatókönyv piros** — a próba a hibát valóban megfogja (a Naplóba).
- **`P4b` — a végigfutás** (`L24.2-D10`): a `07-validate` `INJECT`-jének bővítése, az új ellenőrzések a `07`, `08`, `09b` lépésen; a válaszlapok (`tests/answers/07-validate.{hu,en}.md`) egy mondata a fájlonkénti döntéshez (teszttermék → `.gitignore`), ha a lépés kérdez.
- **`P4` — a promptok** (`L24.2-D3`, `L24.2-D5`): `09-merge-deploy-test.md` és a `lang/09-merge.md#fo-ag-stop`; `validate-steps.md` (mindkét nyelv); a `validate-quick-flow.md` (mindkét nyelv) a `validate-steps.md`-t include-olja (`:218`, mérve), a `phase-commit.md`-t nem — a záró commit lépése (`:253`) egy mondatot kap az új `exit 1`-ről, a `phase-commit.md` szövegével azonos teendővel. Az `as-quick-flow` nem változik (a ≤ 445 sor mérve marad). Az `as-test-reviewer` (`agents-{hu,en}`) „Mit mérsz” szakasza (`L24.2-D8`).
- **`P5` — dokumentáció és a meta-prompt** (9. szakasz): mindkét nyelven; a meta-prompt script-táblája (`framework_files.py`, `run-tests.py`, `pr-round.py`, `phase-commit.py`, `validate-gate-check.py`) és a „Végrehajtva” összefoglaló a tanulsággal.

## 6. Elfogadási próbák

- **`E1`** — a projekt-eset a scratchpadben, a kör ágáról telepítve: egy ciklus, a 7. kör előtt egy nem követett `config/x/password`; a `07` záró commitja `exit 1` a fájl nevével és a két teendővel; `.gitignore`-sor + `--add .gitignore` → `exit 0`; a `pr-round.py fresh` `exit 0` **újravalidálás nélkül**.
- **`E2`** — ugyanez a `07`-ellenőrzés nélkül (a régi kör, a mai `09`-cel): a `fresh` `kind: untracked`, a kimenetben nincs `/as-validate`; a `.gitignore`-sor és commit után `exit 0`.
- **`E3`** — a `--add <fájl>` út: a nem követett fájl a kód része, a commit viszi → a `fresh` `exit 0`.
- **`E4`** — a zöld kör után módosított követett fájl: a `07`-ellenőrzés `exit 1`, „új validálási kör kell”.
- **`E5`** — `framework-files/racy-index` zöld; a `copyfile`-lal (a régi kód) piros.
- **`E6`** — a régi `results.json` (nincs `fingerprint_version`, nincs meg a fa) → a megállás a régi képletet nevezi meg.
- **`E7`** — a `run-tests.py` két `⚠` sora (a kör elején a nem követett kódfájl, a futás után a `specs/` alá írt fájl).
- **`E9`** — #12 esete: egy teszt a `specs/cycle-26-x/` alá ír; a `07` záró commitja `exit 1` az út nevével, a commit nem jön létre; törlés után `exit 0`. A `06` záró commitja ugyanígy.
- **`E10`** — az `as-test-reviewer` mindkét nyelvi változatában a szabály; `lang-parity-check.py --strict` zöld.
- **`E11`** — `L24.2-D9`: a 21 forgatókönyv és a 300 mag zöld; a (3), (4), (10), (21) a régi scriptekkel piros.
- **`E12`** — `L24.2-D10`: a végigfutás zöld, a `07` naplójában az új megállás, a `08`-on a `fresh` `exit 0`, a `09` beolvasztott; a költség és az idő a Naplóban.
- **`E13`** — `L24.2-D11`: a projekt visszajátszása (`kind: untracked`, majd `exit 0`).
- **`E8`** — a kötelező ellenőrzések zöldek (`lang-parity-check.py` + `--strict`, `docs-tree-check.py`, `product-text-check.py --check`, az `as-quick-flow` ≤ 445 sor mindkét nyelven, `improvement-status.py --check`), és a keret-teszt a kör tervével zöld.

### 6.1 Tesztelés

A kör scripteket (`framework_files.py`, `pr-round.py`, `run-tests.py`, `phase-commit.py`, `validate-gate-check.py`), nyelvi kulcsokat, két közös blokkot, a `09` promptját és a doksit érinti; új fázis-skill vagy ág nincs. A változás minden ágát a T0 script-esetei mérik (`P1`–`P3b`, tizenöt új eset), a teljes láncot a `fingerprint-chain` forgatókönyvei és véletlen sorozatai (`P3c`, `L24.2-D9`), a telepítést és a nyelvi fák paritását a T0 mátrixa és a referencia-jegyzék (a jegyzék elfogadása — `--accept` — a változott script- és prompt-fájlok miatt várható, a Naplóba indokkal). **A Felhasználó kérésére (`Q3`) a terv `type: e2e`:** a végigfutás a `07` előtt beültetett teszttermékkel (`L24.2-D10`) azt méri, amit a T0 nem tud — hogy egy valódi ágens a `07` új megállásánál a helyes teendőt hajtja végre, és a ciklusvég utána zöld. Felmentett `skip` nincs.

`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list24.2.md`:

```
Keret-teszt — típus: e2e; terv: improvements/improvement-cycles/improve-list24.2.md (type: e2e)
  rétegek: T0; T1; T1′; végigfutás (E2E)
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 638; becsült idő: 18.4 perc
  végigfutás: hu-hu · modell: haiku, effort: low (a subagentek is) · keret: 2.00 USD a teljes futásra
    1. fő lánc: 00-project-setup → run-tests → 01-add-cycles → 02-write-spec → 03a-write-code-plan → 03b-write-test-plan → 04-write-tasks → 05-analyze → 06-implement → 07-validate → 08-doc-sync → 09-merge-deploy-test
    ág `pr` (a `08-doc-sync` után): 09a-create-pr → 09b-merge
    ág `qf` (a `00-project-setup` után): quick-flow → validate-quick-flow
    ág `sc` (a `00-project-setup` után): small-change
    ág `sc-size` (a `00-project-setup` után): small-change.size
```

```framework-test
type: e2e
skip_exemptions: []
```

A `type: e2e` a Felhasználó kérésére (`Q3`, 2026-10-22): a végigfutás legfeljebb 2 USD és ~20 perc; a becslés a lánc-tesztek (`P3c`) nélkül készült — a végrehajtás a T0 új idejét a Naplóba írja.

## 7. Napló

- 2026-10-22 — a Felhasználó kérése: a hiba végleges kizárásának erős próbája. `L24.2-D9` (a lánc `G1`–`G3` garanciái: 21 forgatókönyv + 300 véletlen sorozat, a régi scriptekkel pirosnak kell lennie), `L24.2-D10` (`Q3`: végigfutás beültetett teszttermékkel, `type: e2e`), `L24.2-D11` (a projekt visszajátszása).
- 2026-10-22 — a Felhasználó kérésére a #11 és a #12 a kör forrása (`Forrás:` sor); a két issue a mai `main`-nel összevetve (2.6); `Q2` lezárva: minden fázis-záró commit (`L24.2-D7`); `L24.2-D8` (az `as-test-reviewer` szabálya).
- 2026-10-22 — felvétel. A projekt-eset mérve (2.1), a mai `main`-en reprodukálva (2.4); a mellékhiba mérve (2.5: 7/60 → 0/60). `Q1` lezárva: A.

## 8. Végrehajtási utasítás

1. `can-implement` kapu; a csomagok sorrendje `P1` → `P2` → `P3` → `P3b` → `P3c` → `P4` → `P4b` → `P5` (a `P2`, `P3` a `P1` függvényére épül; a `P3b` a `P3` után, mert ugyanazt a `phase-commit.py`-szakaszt érinti).
2. Csomagonként egy commit (`fix: improve-list24.2 Pk — …`; a `P5` `docs:`), a csomag T0-eseteivel és a tokenmentes szintekkel (`--type auto --level 0`) zölden; a nyelvi kulcsok és a közös blokkok mindkét nyelven ugyanabban a commitban.
3. A `P5` után a kötelező ellenőrzések (E8), a projekt visszajátszása (E13), majd `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list24.2.md`; az eredmény azonosítója a Naplóba; a referencia-jegyzék elfogadása indokkal.
4. **Megállás:** ha a `tree_fingerprint()` ignore-vizsgálata egy követett fájlt is kidobna (a T0 `framework-files/ignored-untracked-dropped` piros, és a javítás a döntést érintené), vagy ha a `phase-commit.py` stage-visszavonása a felhasználó előre stage-elt munkáját is érintené — a Felhasználó dönt.
5. A záró commit: `Végrehajtás kész`, a tábla újragenerálva.

## 9. Dokumentáció

Mérve: `grep -rn 'ujjlenyomat\|fingerprint\|code_fingerprint\|phase-commit\|nem követett\|untracked'` a `docs/hu`, `docs/en`, `README.md`, `README-HU.md`, `ale-spec-directory-structure.md`, `improvements/framework-development.md` és a meta-prompt fölött (2026-10-22).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/conventions.md` | `:97` — a PR nélküli ciklusvég fő ág-ellenőrzése | a validált kód = a git által vihető kód (a mai `.gitignore`, a `.gitignore` nem kód); a `07` záró commitja már összeveti; a nem követett termék teendője `.gitignore` + commit, újravalidálás nélkül | D1, D2, D3 |
| `docs/{hu,en}/cycle-artifacts.md` | `:39` — a `results.json` sora | a `code_fingerprint` leírása (`.gitignore` nélkül), új `fingerprint_version`; az összevetés a kör fájából, a mai ignore-szabályokkal | D1, D6 |
| `docs/{hu,en}/centralized-ci.md` | `:357` — a PR-validálás kihagyása | a `skip` mellékterméknél a `.gitignore`-t mondja | D3 |
| `docs/{hu,en}/troubleshooting.md` | `:26` — „az `/as-merge-deploy-test` a deploy előtt megáll” | új sor (vagy a meglévő bővítése): „nem követett fájlok voltak a validált kódban” → `.gitignore` vagy commit, `/as-validate` nélkül; és a `07` záró commitjának új megállása („a validált kód eltér a commitolttól”) a két teendővel | D2, D3 |
| `docs/{hu,en}/quality-gates.md` | `:168` körül — a fázis-záró `phase-commit.py` ellenőrzései (a lista-forma kapuja mellett) | új bekezdés: a `07` / `validate-quick-flow` záró commitjának ujjlenyomat-ellenőrzése (mikor fut, a két osztály, a teendő); a `specs/` alatti idegen, nem követett út megállása minden fázis-záró commitnál; és a `run-tests.py` két nem megállító figyelmeztetése | D2, D5, D7 |
| `docs/{hu,en}/skills-and-agents.md` | `:49` — az `as-test-reviewer` sora | **nem érintett** (a sor a mércéket sorolja — `test-conventions.md`, spec, plan —, nem az egyes szempontokat; mérve) | — |
| `docs/{hu,en}/self-healing-loops.md` | `:300`, `:310` — a `results.json` említései | **nem érintett** (a kör kódállapotát, az ujjlenyomatot nem írja le; mérve) | — |
| `ale-spec-directory-structure.md` | `:149` `run-tests.py`, `:153` `pr-round.py`, `:155` `framework_files.py`, `:156` `phase-commit.py`, `:174` `validate-gate-check.py` | az új viselkedés soronként | D1–D6 |
| `improvements/meta-improve-prompts.md` | a script-tábla (`:146`, `:150`, `:164`, `:166`, és a `phase-commit.py` sora) + „A promptok aktuális állapota” — `list24.2` VÉGREHAJTVA, a tanulsággal | P5 | mind |
| `docs/{hu,en}/full-flow.md` `:192`, `skills-and-agents.md` `:38` — az írási határ | a tervezési fázisok írási határa | **nem érintett** (a tervezési fázisok `write-scope-check.py`-járól szól, a többi fázisról nem állít semmit; mérve) | — |
| `docs/{hu,en}/platform-integration.md`, `lightweight-flow.md` | a `phase-commit` / `run-tests.py` említései | **nem érintett** (a hívók és a helyek nem változnak, mérve) | — |
| `README.md`, `README-HU.md` | — | **nem érintett** (nincs találat, mérve) | — |
| `improvements/framework-development.md` | — | **nem érintett** (a kör a keret fejlesztési folyamatát nem változtatja; nincs találat, mérve) | — |
