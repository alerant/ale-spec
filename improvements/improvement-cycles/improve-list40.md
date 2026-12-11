# `list40` — Külső review: a PR a teljes dokumentumot mutassa

> **Állapot:** `Specifikáció alatt` (2026-12-11) — felvétel; a megoldás iránya (review-alap ág) eldöntve
> **Branch:** `improve-list40`
>
> A kör célja a Felhasználó szavaival (2026-12-11): *„Az a gond, hogy mikor megnyitja a pr branch-et, és arra feladja a
> PR-t, akkor abba nem kerül bele az egész spec.md, csak azok amik azon a branch-en változtak. Pedig az egésznek csak arra
> akarnánk használni, hogy a spec-et review-zuk.”* Az `as-external-review-create` PR-je (GitLabon MR-je) a review-zott
> dokumentumot — a `spec.md`-t, illetve a teljes `plan.md`-t — **egészben** mutassa, hogy a kolléga bármelyik sorára
> soron belüli megjegyzést írhasson. Kiinduló pont: `main` `fbdb2efa`.

## 1. A kör hatóköre

**Benne van:**

- az `as-external-review-create` ág- és PR-felépítése: a PR alapja egy **review-alap ág**, amelyen a dokumentum nincs
  meg, így a PR diffje a teljes dokumentum, új fájlként (`L40-D1`, `L40-D2`);
- a review-alap ág gépi felépítése script-alparanccsal és saját fázis-commit taggal (`L40-D3`);
- a zárás (`external-review-check.py close`) és az elutasítás (`reject`) a két ággal (`L40-D4`, `L40-D5`);
- a review-alap ág felismerése mindenhol, ahol ma a `--review-<fázis>` végződést nézik: a ciklus-keresés, a zár, a
  centralizált CI review-PR szűrője, az átszámozás, a `finish-pr` (`L40-D6`);
- a tesztek (T0 esetek, a `gh` / `glab` csonk, az end-to-end futás 6. ága) és a dokumentáció (`L40-D7`).

**Nincs benne:**

- a review nélküli normál út (`02`, `03a`, `03b` zárása a ciklus ágán) — nem változik;
- a Felhasználó felvetett másik iránya (a tervezés a `02` elejétől külön ágon): a `Q2` elvetette (3. szakasz,
  `L40-D1` indoklása);
- az Azure DevOps / Bitbucket / Lokális szolgáltató — ma sem támogatott, ez sem változik;
- a review-kör menete (az interjú, a bedolgozás, a jóváhagyás érvényessége, a zár) — csak az ág-szerkezet változik.

## 2. A mért állapot (2026-12-11, `main` `fbdb2efa`)

### 2.1 Hogyan épül ma a PR

- A skill a review-ágat **a ciklus ágáról** nyitja, a munkafa piszkozata vele megy
  (`prompts/skills-hu/external-review-create.md:65`: *„`git switch -c <review_branch>` — az ág a ciklus ágáról indul”*).
- A PR alapja **a ciklus ága** (`external-review-create.md:87`: `gh pr create --base <cycle_branch> --head <review_branch>`;
  GitLabon `--target-branch <cycle_branch>`).
- A git és a szolgáltató a PR-t háromágú diffként mutatja (a két ág közös őse és a fej között): **csak az látszik, ami a
  ciklus ágának csúcsához képest változott.**

### 2.2 Mikor nem a teljes dokumentum a diff — három helyzet

1. **A terv review-ja (`03b`):** a `plan.md` kód-terv része a `03a` záró commitjával (`cycle-NN: 03a-code-plan`,
   `prompts/scripts/phase-commit.py:166`, `prompts/skills-hu/03a-write-code-plan.md:738`) már a ciklus ágán van. A PR így
   csak a teszt-terv részét és a státusz sort mutatja — pedig a skill szerint *„a terv egészben kerül review-ra”*
   (`03a-write-code-plan.md:209`, `03b-write-test-plan.md:238`).
2. **Új review-kör elutasítás után:** a `reject` a piszkozatot és az eredményfájlt a ciklus ágára hozza és commitolja
   (`phase-commit.py:186`, `external-review-reject`; `prompts/skills-hu/external-review-process.md:110`). A következő
   `create` PR-je már csak a különbséget mutatja.
3. **Bármi, ami a piszkozatot korábban a ciklus ágára commitolta** (kézi commit, megszakítás utáni mentés).

Csak az első `02`-es review-nál, a ciklus ágán nem szereplő `spec.md`-vel látszik ma a teljes fájl.

### 2.3 Miért nem elég a review-ágon törölni és visszatenni

A háromágú diff a közös őshöz mér: ha a review-ág a ciklus ágáról indul, egy „törlés + visszarakás” commitpár nettó
változása nulla, a diff ugyanaz marad. **A törlésnek a PR alap-ágán kell lennie**, és a review-ágnak arra kell épülnie.

### 2.4 A kipróbált felépítés (scratchpad, 2026-12-11)

Egy próba-repóban (`cyc` ág, a `specs/c1/plan.md` három sora commitolva, a negyedik sor commitolatlan piszkozat):

1. a review-alap commit **kijelentkezés nélkül**: ideiglenes indexbe a ciklus csúcsának fája, a dokumentum kivéve
   (`GIT_INDEX_FILE=… git read-tree HEAD`, `git rm --cached`, `write-tree`, `commit-tree -p HEAD`), az ág erre áll;
2. `git switch -c cyc--review-03b` (a piszkozat vele megy), majd `git reset --soft cyc--review-03b-base`;
3. a dokumentum stage-elése és commitja.

Eredmény: `git diff cyc--review-03b-base...cyc--review-03b` → `specs/c1/plan.md | 4 ++++` (mind a négy sor, új
fájlként); a review-ág beolvasztása a review-alap ágba, utána `git merge --ff-only` a ciklus ágán → a ciklus ága a
beolvasztás csúcsára áll, a `plan.md` tartalma a piszkozat. Egy szokásos `git switch` a törölt dokumentumú ágra a
commitolatlan piszkozattal hibát adna — ezért kell a fenti sorrend.

### 2.5 Ahol ma a review-ágat a nevéről ismerik fel

| hely | mit néz | a review-alap ággal (`…--review-<fázis>-base`) |
|---|---|---|
| `prompts/scripts/external-review-check.py:98` | `REVIEW_SUFFIX_RE = --review-(02\|03b)$` | nem illeszkedik |
| `external-review-check.py:401`–`405` | a fejből a ciklus ága (`REVIEW_SUFFIX_RE.sub`) | — |
| `external-review-check.py:806`, `:880` | `close` / `reject`: a PR beolvasztó commitja a ciklus ágának őse | a beolvasztás a review-alap ágba kerül → a ciklus ágát előbb fast-forward kell |
| `external-review-check.py:305` | `merge_at_provider`: `gh pr merge N --merge` / `glab mr merge N --yes` | a PR alapja szerint olvaszt — nem változik |
| `prompts/scripts/cycle-open.py:278` | `REVIEW_BRANCH_RE = --review-(02\|03a\|03b)$` — ami illeszkedik, nem nyitott ciklus | **nem illeszkedik → a review-alap ágat nyitott ciklusnak látná** |
| `prompts/ci/ci-run-review-merge.sh:1249`–`1250` | forrás `*--review-02\|03a\|03b`, cél pontosan `${HEAD_REF%--review-*}` | **a cél nem a ciklus ága → a review-PR-t a ciklus PR-jének venné** |
| `prompts/scripts/phase-commit.py:661`–`663` | `external-review` csak `--review-<fázis>` végű ágon; `external-review-reject` nem review-ágon | új fázis-tag kell a review-alap commitnak |
| `prompts/scripts/cycle-renumber.py:240` | `refs/heads/<ág>--review-*` glob | illeszkedik (mérve) — átnevezi a review-alap ágat is |
| `prompts/scripts/finish-pr.py:74`, `:78` | `"--review-" not in …` | illeszkedik (mérve) — kihagyja |

### 2.6 A tesztek, ma

- T0: `external-review-check` esetek a `tests/lib/t0scripts.py`-ban (`:11175`-től, 40 találat az `external-review`-ra),
  a `phase-commit/external-review-github`, a `main-ahead-check/external-review`, a
  `ci-run-review-merge/review-pr-wrong-base` eset (a nevük a `tests/results/` naplóiból);
- a `gh` csonk tudja a `--base`-t és a `baseRefName`-et (`tests/tools/gh:9`, `:220`, `:254`); a `glab` csonk a
  `--target-branch`-et;
- az end-to-end futás 6. ága (`tests/lib/e2e.py:307`–`348`) azt méri, hogy *„a PR alapja a ciklus ága”*
  (`improvements/framework-development.md:258`).

## 3. Döntések

- **`L40-D1` — A PR alapja egy review-alap ág, amelyen a dokumentum nincs meg (`Q2`).** A neve
  `<a ciklus ága>--review-<fázis>-base` (`02` · `03b`). A ciklus ágának csúcsáról indul; ha a tárgy dokumentuma
  (`spec.md` / `plan.md`) a ciklus ágán megvan, egy commit kiveszi belőle; ha nincs meg (az első `02`-es review), az ág
  commit nélkül a ciklus csúcsán áll — a szerkezet mindig ugyanaz. Így a PR diffje mindhárom helyzetben (2.2) a teljes
  dokumentum, új fájlként; a `03b`-nél a teljes `plan.md`, kód-terv és teszt-terv együtt, ahogy a skill ígéri.
  *Miért nem a külön tervezési ág a `02` elejétől:* a review opt-in, és csak a fázis végén dől el — a külön ág árát minden
  ciklus fizetné, és hozzányúlna a `02` / `03a` / `03b` zárásához, a `phase-commit.py`-hoz és minden kapuhoz, amely a
  ciklus ágát várja `HEAD`-nek. *Az ár:* két zaj-commit (kivétel, visszarakás) a ciklus történetében.

- **`L40-D2` — A review-ág a review-alap ágra épül, a piszkozattal.** A review-ág (`<a ciklus ága>--review-<fázis>`, a neve
  nem változik) a review-alap ág csúcsára áll, a munkafa piszkozatával (a 2.4 sorrendje: `switch -c`, `reset --soft`). A
  piszkozat commitja (`cycle-NN: <fázis>-review`) és az eredményfájl commitja (`… (PR #N)`) a mai. A PR / MR: forrás a
  review-ág, **cél a review-alap ág** (`gh pr create --base <review_base>`; `glab mr create --target-branch <review_base>`).
  A PR leírás-sablonja (`prompts/lang/{hu,en}/external-review-create.md#pr-leiras`) egy mondattal mondja ki, hogy az alap
  a review-alap ág, ezért a diff a teljes dokumentum, és a beolvasztás a ciklus ágára kerül.

- **`L40-D3` — A review-alap ágat script építi, nem a skill leírása.** Új alparancs:
  `external-review-check.py base --cycle <mappa> --json` (a `can-create` zöldje után, a ciklus ágán). Kijelentkezés nélkül
  (ideiglenes index, 2.4) építi a review-alap commitot a `phase-commit.py` új `external-review-base` fázisával — tárgy
  `cycle-NN: <fázis>-review-base`, csak a dokumentum kivétele —, létrehozza a review-alap ágat, pusholja, átvált a
  review-ágra (`switch -c` + `reset --soft`), és JSON-ban adja: `review_base`, `review_branch`, `removed` (igaz, ha volt mit
  kivenni). Ha a review-alap ág vagy a review-ág már létezik (helyben vagy a távolin) → `exit 1`, a teendővel. A skill a
  2. szakaszában ezt az egy hívást teszi a mai `git switch -c` helyére (7/y: a sorrend gépi, nem olvasható át).
  A `can-create` JSON-ja `review_base` mezőt kap.

- **`L40-D4` — A zárás: beolvasztás a review-alap ágba, a ciklus ága fast-forward.** A `close` a szolgáltatónál olvaszt
  (`merge_at_provider`, a PR alapja szerint — a review-alap ágba), utána a ciklus ágán `git fetch` és
  `git merge --ff-only origin/<review_base>`, majd push (csak fast-forward). Ha a fast-forward nem megy (a ciklus ága a
  review alatt elmozdult — a zár miatt nem várható), `exit 1` a teendővel, változtatás nélkül. A beolvasztó commit
  ős-ellenőrzése (`:806`) a fast-forward után marad. A review-ág **és** a review-alap ág törlődik (helyben és a távolin,
  `_drop_review_branch` mindkettőre). Squash-beolvasztásnál is működik (a review-alap ág őse a ciklus csúcsa).

- **`L40-D5` — Az elutasítás a review-alap ágat is törli.** A `reject` a mai módon a ciklus ágára hozza a piszkozatot és az
  eredményfájlt (`Elutasítva`), és törli a review-ágat **és** a review-alap ágat. A következő `create` új review-alap ágat
  épít, így a második kör PR-je is a teljes dokumentum (2.2/2.).

- **`L40-D6` — A review-alap ág felismerése mindenhol.** Közös szabály: a `…--review-(02|03a|03b)-base` végű ág review-ág,
  nem ciklus.

  - `cycle-open.py:278` `REVIEW_BRANCH_RE` → a `-base` végződést is (nem nyitott ciklus);
  - `external-review-check.py`: a `REVIEW_SUFFIX_RE` mellé `REVIEW_BASE_RE`; a zár (`lock`) élő review-nak veszi a meglévő
    review-alap ágat is; a `can-create` a meglévő review-alap ágon `exit 1`;
  - `ci-run-review-merge.sh:1249`–`1250`: a review-PR felismerése — forrás `*--review-<fázis>`, cél **pontosan**
    `<a forrás>-base`; a régi alak (cél a ciklus ága) nem review-PR többé (nincs visszafelé kompatibilitás: élő régi review-t
    a felhasználó lezár vagy elutasít);
  - `phase-commit.py`: az `external-review-base` fázis csak a review-alap ágon (`…--review-<fázis>-base`), csak a
    dokumentum kivételével; az `external-review` fázis ága-ellenőrzése nem fogad el `-base` végű ágat;
  - `cycle-renumber.py:240` és `finish-pr.py:74`/`:78`: a glob és a `"--review-"` részszöveg a review-alap ágat is fedi —
    **mérve, nem változik**, de T0 eset méri.

- **`L40-D7` — A tesztek.** T0: a `base` alparancs (dokumentum a ciklus ágán / nincs rajta; létező ág → `exit 1`; a PR
  diffje a teljes dokumentum: `git diff <base>...<review>` a fájlt új fájlnak mutatja), a `close` fast-forwardja (merge és
  squash), a `reject` két ág-törlése, a `lock` a review-alap ággal, a `cycle-open --list-open` nem listázza, a
  `ci-run-review-merge` szűrő új alakja és a régi alak, a `phase-commit` `external-review-base` esetei, az átszámozás
  átnevezi a review-alap ágat is. A `gh` és a `glab` csonk mai tudása elég (`--base` / `--target-branch`). Az end-to-end
  futás 6. ága: a PR alapja a review-alap ág, a diffben a teljes `spec.md`, a zárás után a ciklus ágán `Tervezésre kész` és
  mindkét ág törölve.

## 4. Kérdések

| # | kérdés | állapot | válasz | hova került |
|---|---|---|---|---|
| `Q1` | Főszám (40) vagy a list39 alszáma (39.1)? | lezárva | `improve-list40` | a fejléc, az ág |
| `Q2` | Hogyan legyen a teljes dokumentum a PR-ben: review-alap ág / külön tervezési ág a `02` elejétől / marad a diff, plusz link? | lezárva | review-alap ág | `L40-D1` |

## 5. Végrehajtási csomagok

| csomag | mit | döntés |
|---|---|---|
| `P1` | `external-review-check.py`: a `base` alparancs, a `review_base` a `can-create`-ben, `REVIEW_BASE_RE`, a `lock`, a `close` fast-forwardja és a két ág törlése, a `reject` két ág-törlése; `phase-commit.py`: az `external-review-base` fázis és az ág-ellenőrzések; a script-üzenetek a nyelvi táblában (hu/en); a T0 esetek | `L40-D1`, `L40-D3`, `L40-D4`, `L40-D5`, `L40-D6`, `L40-D7` |
| `P2` | `cycle-open.py` `REVIEW_BRANCH_RE`; `ci-run-review-merge.sh` szűrő; T0 esetek (beleértve az átszámozás és a `finish-pr` mérését) | `L40-D6`, `L40-D7` |
| `P3` | `prompts/skills-{hu,en}/external-review-create.md` (2. és 3. szakasz: a `base` hívás, `--base <review_base>`), `external-review-process.md` (a zárás és az elutasítás szövege), `prompts/lang/{hu,en}/external-review-create.md#pr-leiras`; az end-to-end futás 6. ágának ellenőrzései | `L40-D2`, `L40-D4`, `L40-D5`, `L40-D7` |
| `P4` | a dokumentáció (9. szakasz) mindkét nyelven | mind |

## 6. Elfogadási próbák

- `E1` — Egy T0 próba-repóban, a ciklus ágán commitolt `plan.md`-vel, a `base` után
  `git diff <review_base>...<review_branch> --numstat` a `plan.md` minden sorát hozzáadottnak mutatja, törölt sor nélkül.
- `E2` — Ugyanez commitolatlan, a ciklus ágán nem szereplő `spec.md`-vel: `removed: false`, a review-alap ág a ciklus
  csúcsán, a diff a teljes `spec.md`.
- `E3` — A `close` (a `gh` csonkkal, merge és squash): a ciklus ága a review-alap ág csúcsán, a dokumentum tartalma a
  jóváhagyott, a review-ág és a review-alap ág helyben és a távolin sincs meg.
- `E4` — A `reject` után egyik ág sincs meg; egy új `create` új review-alap ágat épít, és a diff megint a teljes dokumentum.
- `E5` — `cycle-open.py --list-open` a review-alap ágat nem listázza; a `lock` élő review-t lát, ha csak a review-alap ág él.
- `E6` — `ci-run-review-merge.sh`: forrás `…--review-02`, cél `…--review-02-base` → egy sor és `exit 0`; cél a ciklus ága
  → nem review-PR.
- `E7` — `lang-parity-check.py` (alap és `--strict`), `product-text-check.py --check`, `docs-tree-check.py` zöld; a
  telepített `as-quick-flow` ≤ 445 sor (nem érintett, de a mátrix méri).

### 6.1 Tesztelés

A kör termék-scripteket (`external-review-check.py`, `phase-commit.py`, `cycle-open.py`), egy CI-scriptet
(`ci-run-review-merge.sh`), két skillt és egy nyelvi fájlt változtat, valamint a teszteket (`tests/lib/t0scripts.py`,
`tests/lib/e2e.py`). A célzott futás így a változott scriptek saját T0 eseteit és az őket importálókét, a script-üzenetek
tábláját, a CI-script eseteit (`T1/selftest/*` csak a változott sorokban megnevezett CI-ágensekre), a statikus kapukat és a
144-es telepítési mátrixot a referencia-jegyzék ellen választja (`tests/lib/targeted.py`); a referencia-jegyzéket a
prompt-változás miatt el kell fogadni. Felmentett kihagyás nincs. A `--dry-run` kimenete a csomagok után kerül ide.

```framework-test
type: targeted
skip_exemptions: []
```

Hogy kipróbálunk-e fejlesztési ciklust (az end-to-end futás 6. ága, vagy élő ciklus-próba az `asdev-cycle-trial`-lal),
itt nem dől el: a végrehajtó skill a kör végén kérdez rá.

## 7. Napló

- 2026-12-11 — felvétel a `main` `fbdb2efa`-ról; `Q1` (főszám 40), `Q2` (review-alap ág) lezárva; a felépítés
  scratchpad-próbája (2.4) zöld.

## 8. Végrehajtási utasítás

Sorrend: `P1` → `P2` → `P3` → `P4`; csomagonként egy commit (`feat|fix|docs: improve-list40 Pk — …`), utána a csomag
célzott esetei (`python3 tests/run-framework-test.py --type targeted --dry-run`, majd futtatva). A kör végén
`python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list40.md`; piros futással
nincs zárás. Megállás: ha a 2.4 sorrendje egy platformon (Windows, `install.ps1`-es telepítés, a `pwsh` konténerben
mérve) nem működik, vagy ha a GitLab MR-nél a cél-ág beolvasztása után a `merge_sha` nem érhető el — ilyenkor kérdés a
Felhasználónak.

## 9. Dokumentáció

Mérés: `grep -rn -- '--review-\|review-ág\|review branch\|review-branch'` a `docs/hu`, `docs/en`, a `README.md`, a
`README-HU.md`, az `ale-spec-directory-structure.md`, az `improvements/framework-development.md` és a meta-prompt
fájlokban (2026-12-11).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/cycle-artifacts.md` | a külső review táblája: *kérés* (`:145`), *lezárás* (`:149`), *Az elutasítás* (`:153`), *A zár és az őrök* (`:155`), a példa (`:164`, *Review-ág*) | a review-alap ág: mi az, miért (a teljes dokumentum a PR-ben), a zárás fast-forwardja, mindkét ág törlése; a példába a `feature/cycle-03-login--review-02-base` | `L40-D1`, `L40-D2`, `L40-D4`, `L40-D5`, `L40-D6` |
| `docs/{hu,en}/full-flow.md` | *Külső review a spec-re és a tervre* (`:252`), a példa-folyam (`:304`) | a PR alapja a review-alap ág, a diff a teljes dokumentum; a beolvasztás után a ciklus ága követi | `L40-D1`, `L40-D4` |
| `docs/{hu,en}/alespec-sdlc.md` | *Emberi review a tervezésben* (`hu:268`, `en:275`) | „PR a ciklus ágára” → PR a review-alap ágra, a teljes dokumentummal | `L40-D1`, `L40-D2` |
| `docs/{hu,en}/centralized-ci.md` | *A spec / terv külső review-ja nem indít PR-kört* (`:40`), az `AS_HEAD_REF` sora (`:156`), a *PR-cél szűrő* sora (`:185`), a hibaelhárító sor (`hu:1138`, `en:1139`) | a review-PR felismerése: cél `<forrás>-base` | `L40-D6` |
| `docs/{hu,en}/troubleshooting.md` | `:110`, `:111`, `:113` | a CI-sor (`:113`) a review-alap ággal; új sor: a `close` nem tud fast-forwardolni → mit jelent, mit tegyél; a `:110`/`:111` mérve: nem érintett | `L40-D4`, `L40-D6` |
| `docs/{hu,en}/quality-gates.md` | a zár (`hu:220`, `en:219`), *A külső review kapuja* (`hu:240`, `en:239`) | a zár a review-alap ágat is élő review-nak veszi; a kapu `base` alparancsa | `L40-D3`, `L40-D6` |
| `docs/{hu,en}/skills-and-agents.md` | `/as-external-review-create` sora (`:30`), `/as-external-review-process` sora (`:31`) | a kimenet: review-alap ág + review-ág, PR a review-alap ágra | `L40-D2`, `L40-D4` |
| `docs/{hu,en}/process-diagram.md` | `ExtRev` csomópont (`:41`) | mért: nem érintett (ág-szintű részletet nem mutat) | `L40-D1` |
| `docs/{hu,en}/plugins.md` | külső review alatt (`:116`) | mért: nem érintett (a pontok futása nem változik) | `L40-D2` |
| `docs/{hu,en}/conventions.md` | *Branch = ciklus* (`:39`) | mért: nem érintett — a ciklus-ág elnevezése nem változik; a review-ágak a `cycle-artifacts.md`-ben | `L40-D6` |
| `docs/{hu,en}/platform-integration.md` | a scriptek sora (`:41`) | mért: nem érintett (a `cycle-open.py` leírása nem nevez review-ágat) | `L40-D6` |
| `README.md`, `README-HU.md` | — | mért: nem érintett (nincs találat) | `L40-D1` |
| `ale-spec-directory-structure.md` | `external-review-create.md` sora (`:60`), `external-review-process.md` sora (`:61`), `external-review-check.py` sora (`:212`), `phase-commit.py` sora (`:176`), `cycle-open.py` sora (`:214`) | a review-alap ág; a `base` alparancs; az `external-review-base` fázis; a `-base` végű ág nem ciklus | `L40-D2`, `L40-D3`, `L40-D4`, `L40-D6` |
| `improvements/framework-development.md` | 6.6, az end-to-end futás 6. ága (`:258`) | „its base is the cycle's branch” → a review-alap ág, a teljes `spec.md` a diffben, a zárás után mindkét ág törölve | `L40-D7` |
| `improvements/meta-improve-prompts.md` | a skill-lista `as-external-review-create` sora (`:29`), a prompt-tábla sora (`:101`), az `external-review-check.py` sora (`:203`), a `phase-commit.py` sora (`:183`) | a review-alap ág, a `base` alparancs, az `external-review-base` fázis | `L40-D1`, `L40-D3`, `L40-D5` |
