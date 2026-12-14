# `list40` — Külső review: a PR a teljes dokumentumot mutassa; a gyakorló labor három hibája

> **Állapot:** `Master merge kész` (2026-12-14) — `P1`–`P6` a `main`-ben; kiadás nélkül
> **Branch:** `improve-list40`
>
> A kör célja a Felhasználó szavaival (2026-12-11): *„Az a gond, hogy mikor megnyitja a pr branch-et, és arra feladja a
> PR-t, akkor abba nem kerül bele az egész spec.md, csak azok amik azon a branch-en változtak. Pedig az egésznek csak arra
> akarnánk használni, hogy a spec-et review-zuk.”* Az `as-external-review-create` PR-je (GitLabon MR-je) a review-zott
> dokumentumot — a `spec.md`-t, illetve a teljes `plan.md`-t — **egészben** mutassa, hogy a kolléga bármelyik sorára
> soron belüli megjegyzést írhasson; és review alatt **garantáltan csak a dokumentum** (és a review eredményfájlja)
> változhasson. Kiinduló pont: `main` `fbdb2efa`.
>
> **Bővítés (2026-12-11), a Felhasználó szavaival:** *„a következőeket tapasztaltuk a mai laborban (ale-sec oktatásban)
> 1. meghívtuk az as-create-cycle-before-current parancsot és azt mondta, hogy nem tud új ciklust kezdeni, amíg nincs
> plan; 2. amikor végigment az as-create-cycle-before-current quick flow-t választva, akkor ERROR-ral megállt, hogy nem
> találja a plan.md-t az eredeti ciklusban; 3. az as-create-cycle-before-current hatására nyitott quick flow-ban megállt az
> egyik diáknál a PR feladás, hogy hiányzik a doc generálás, ekkor külön meghívta az as doc generálást és utána már ment
> az as-create-pr — mindenki --training-mode-ot használt”* és *„ebbe a ciklusba kerüljön minden ezzel a három hibával
> kapcsolatban is”*. (A parancs neve a termékben `/as-add-cycle-before-current`.)

## 1. A kör hatóköre

**Benne van:**

- az `as-external-review-create` ág-felépítése: a dokumentumot a **ciklus ágáról levesszük** (commit), a review-ág
  innen indul és visszarakja — így a PR diffje a teljes dokumentum, új fájlként, a PR alapja marad a ciklus ága
  (`L40-D1`, `L40-D2`);
- a felépítés gépi, folytatható script-alparanccsal és saját fázis-commit taggal (`L40-D3`);
- a zár a dokumentum nélküli ciklus ágon is (`L40-D4`);
- a változás-őr: a review-ágon csak a dokumentum, az eredményfájl, a tárgy review-pontjainak kimenete és a két generált
  fájl (`cycle-status.md`, `ale-spec.version`) változhat —
  commitkor és a zárásnál, a levétel commitjától mérve (`L40-D5`);
- a zárás és az elutasítás (`L40-D6`), a nem konfigurálhatóság (`L40-D7`), a tesztek (`L40-D8`) és a dokumentáció;
- **a labor három hibája** (2.7–2.9):
  - **1.** az `/as-add-cycle-before-current` egy `plan.md` nélküli futó ciklus előtt — a kimondott ág és a gépi
    tény a futó ciklus dokumentumairól (`L40-D9`);
  - **2.** a gyakorló quick-flow validálása a `plan.md`-n áll meg — a `training-round.py` maga ismeri fel a quick-flow
    ciklust (`L40-D10`);
  - **3.** a quick-flow ciklus PR-je (`/as-create-pr`) a teljes flow `08`-át kéri — a `09a` flow-szerinti, gépi belépő
    kapuja (`L40-D11`).

**Nincs benne:**

- a review nélküli normál út (`02`, `03a`, `03b` zárása a ciklus ágán) — nem változik;
- külön tervezési ág a `02` elejétől, külön review-alap ág, dokumentum-másolat a PR-ágon, telepítési kapcsoló — a `Q2`–`Q5`
  elvetette (`L40-D1`, `L40-D7`);
- a centralizált CI review-PR szűrője, a `cycle-open.py`, a `finish-pr.py`, a `cycle-renumber.py` — a PR alapja és a
  review-ág neve nem változik, ezért nem érintettek (2.5, mérve);
- a review-kör menete (az interjú, a bedolgozás a tárgy fázisával, a jóváhagyás érvényessége) — nem változik;
- az Azure DevOps / Bitbucket / Lokális szolgáltató — ma sem támogatott;
- az 1. hiba pontos szövege és az ágens — nem ismert (`Q7`); a kör azt javítja, ami méréssel előállítható.
- a PR-kezelés (a spec / terv külső review-ja, esetleg a ciklus PR-útja) pluginná tétele, saját skillekkel és parancs-szintű
  pontokkal — külön kör, `/asdev-brainstorm`-mal indítva (`Q8`); a `L40-D1`–`L40-D8` mechanizmusa egy későbbi körben
  átköltöztethető.

## 2. A mért állapot (2026-12-11, `main` `fbdb2efa`)

### 2.1 Hogyan épül ma a PR

- A skill a review-ágat **a ciklus ágáról** nyitja, a munkafa piszkozata vele megy
  (`prompts/skills-hu/external-review-create.md:65`: *„`git switch -c <review_branch>` — az ág a ciklus ágáról indul”*).
- A PR alapja **a ciklus ága** (`external-review-create.md:87`: `gh pr create --base <cycle_branch> --head <review_branch>`;
  GitLabon `--target-branch <cycle_branch>`).
- A szolgáltató a PR-t háromágú diffként mutatja (a két ág közös őse és a fej között): **csak az látszik, ami a
  ciklus ágának csúcsához képest változott.**
- A piszkozat commitja (`--phase external-review`) a `cycle` szabállyal a ciklus teljes mappáját és a változott
  roadmapot stage-eli (`prompts/scripts/phase-commit.py:184`, `:205` `ROADMAP_WRITERS`; `02-write-spec.md:457`: *„a külső
  review piszkozat-commitjában is”*) — ma tehát a PR-ben más ciklus-fájl is megjelenhet.

### 2.2 Mikor nem a teljes dokumentum a diff — három helyzet

1. **A terv review-ja (`03b`):** a `plan.md` kód-terv része a `03a` záró commitjával (`cycle-NN: 03a-code-plan`,
   `phase-commit.py:165`, `prompts/skills-hu/03a-write-code-plan.md:738`) már a ciklus ágán van. A PR így csak a
   teszt-terv részét és a státusz sort mutatja — pedig *„a terv egészben kerül review-ra”*
   (`03a-write-code-plan.md:209`, `03b-write-test-plan.md:238`).
2. **Új review-kör elutasítás után:** a `reject` a piszkozatot és az eredményfájlt a ciklus ágára commitolja
   (`phase-commit.py:186`, `external-review-reject`; `prompts/skills-hu/external-review-process.md:110`). A következő
   `create` PR-je már csak a különbséget mutatja.
3. **Bármi, ami a piszkozatot korábban a ciklus ágára commitolta** (kézi commit, megszakítás utáni mentés).

Csak az első `02`-es review-nál, a ciklus ágán nem szereplő `spec.md`-vel látszik ma a teljes fájl.

### 2.3 Miért a ciklus ágán kell levenni

A háromágú diff a közös őshöz mér. Ha a review-ág a levétel **előtt** indul, a közös ős még tartalmazza a dokumentumot,
és a diff megint csak a változás. A levételnek a review-ág elágazása **előtt**, a ciklus ágán kell lennie.

### 2.4 A kipróbált sorrend (scratchpad, 2026-12-11)

Próba-repó, `cyc` ág, `specs/c1/spec.md` három sora commitolva, a negyedik sor commitolatlan piszkozat:

- **rossz sorrend** (előbb `git branch rv1`, utána a levétel a `cyc`-en): a `rv1`-en a dokumentum változatlanul megvan,
  `git diff cyc...rv1` üres;
- **jó sorrend**: a `cyc`-en `git rm --cached specs/c1/spec.md` (a munkafában marad) + commit; `git switch -c rv2` (a
  fájl nem követett, a váltás akadálytalan); `git add` + commit → `git diff --numstat cyc...rv2` = `4 0 specs/c1/spec.md`
  (a teljes fájl, új fájlként); `git merge rv2` a `cyc`-be → a `spec.md` mind a négy sorral visszakerül.

Ideiglenes index és `reset --soft` nem kell; commitolatlan piszkozattal is működik.

### 2.5 Ki olvassa a dokumentumot vagy a review-ágat

| hely | mit néz | a levétellel |
|---|---|---|
| `prompts/scripts/external-review-check.py:510` `target_phase` | a `spec.md` / `plan.md` státusza dönti el a célfázist | a ciklus ágán review alatt nincs dokumentum → *„nincs piszkozat”*; a `create` a levétel előtt fut, a review alatt a zár véd (`L40-D4`) |
| `external-review-check.py:599` `lock` | `live_review` (az eredményfájl a munkafában vagy a review-ágakon, `:390`) **vagy** a dokumentum `under_review` státusza (`:610`) | a ciklus ágán a státusz-jelzés eltűnik; a levétel és az eredményfájl commitja között (megszakadt `create`) **semmi nem jelez** → a zárnak a meglévő review-ágat is látnia kell (`L40-D4`) |
| `prompts/scripts/main-ahead-check.py:48`–`52` (dokumentált) | *„élő review (eredményfájl, review-ág vagy `PR feldolgozás alatt` státusz)”* | a dokumentáció a review-ágat már jelzésnek mondja, a kód (`lock`) nem nézi — `L40-D4` ezt pótolja |
| `main-ahead-check.py:169` `LOCK_EXEMPT` | a `cycle-status`, a `help`, a `brainstorm` … zár nélkül fut | a `cycle-status` review alatt a ciklus ágán hiányzó dokumentumot lát — a kiírásnak ezt review-ként kell mondania (`L40-D4`) |
| `external-review-check.py:805`–`807`, `:880` | `close` / `reject`: a beolvasztó commit a ciklus ágának őse | változatlan — a PR alapja a ciklus ága |
| `prompts/ci/ci-run-review-merge.sh:1249`–`1250` | review-PR: forrás `*--review-<fázis>`, cél a ciklus ága | változatlan — **mérve: nem érintett** |
| `prompts/scripts/cycle-open.py:278`, `finish-pr.py:74`/`:78`, `cycle-renumber.py:240` | a `--review-<fázis>` végű ág nem ciklus / átnevezendő | nincs új ág — **mérve: nem érintett** |
| `phase-commit.py:661`–`663` | `external-review` csak review-ágon; `external-review-reject` nem review-ágon | új fázis a levétel commitjának (`L40-D3`); az `external-review` stage-szabálya szűkül (`L40-D5`) |

### 2.6 A tesztek, ma

- T0: `external-review-check` esetek a `tests/lib/t0scripts.py`-ban (`:11175`-től), a
  `phase-commit/external-review-github`, a `main-ahead-check/external-review`, a
  `ci-run-review-merge/review-pr-wrong-base` eset;
- a `gh` és a `glab` csonk (`tests/tools/gh`, `tests/tools/glab`); a `gh` tudja a `--base`-t és a `baseRefName`-et (`tests/tools/gh:9`, `:220`, `:254`); PR-fájllistát (`--json
  files`) nem ad — ezért a változás-őr a gitből mér (`L40-D5`); a csonkok a beolvasztáskor az ágat nem törlik
  (`tests/tools/gh:281`–`309`; a `glab` a `--remove-source-branch`-et elfogadja, `:61`) — a törölt review-ág esetéhez
  mindkettő bővül (`gh`: `--delete-branch`, `refs/pull/<N>/head`; `glab`: `--remove-source-branch`,
  `merge-requests/<N>/head`; `L40-D8`);
- az end-to-end futás 6. ága (`tests/lib/e2e.py:307`–`348`; `improvements/framework-development.md:258`).

### 2.7 A labor 1. hibája — „nem tud új ciklust kezdeni, amíg nincs plan”

Próba a scratchpadben (2026-12-11): gyakorló telepítés (`install.sh --platform claude --prompt-lang hu --project-lang en
--sdd-mode isolated --training-mode`), a felvett ciklus-próba állapotból (`cycle-trial.py seed`) egy `cycle-01-core`
ciklus a saját ágán, `docs-generated/system-overview.md`-vel (hogy a quick-flow választható legyen). Két helyzet:
(a) a futó ciklus a `02` végén (`spec.md` kész, nincs `plan.md`); (b) a `02` közepén (`spec.md` `Draft`, commitolatlan).

| lépés | (a) | (b) |
|---|---|---|
| `main-ahead-check.py --skill as-add-cycle-before-current` | `exit 0` | — |
| `cycle-renumber.py --check-running` | `exit 0`, *„the new cycle can go before it”* | `exit 0` + ⚠ commitolatlan munka |
| `cycle-renumber.py --insert hotfix --flow quick-flow --dry-run` | `exit 0` (rendszeráttekintés nélkül `exit 1`, a teljes flow ajánlásával — szándékos) | `exit 0` |
| `phase-commit.py --phase report-bug-presuspend` | — | `exit 0` |
| `cycle-renumber.py --insert hotfix --flow quick-flow --json` | `exit 0`, az ágak átszámozva, az új ág nyitva | `exit 0` |
| `phase-commit.py --phase add-cycle-before-current` | `exit 0`, a záró üzenet a `/as-quick-flow`-t adja | — |

**Egyik script sem kér `plan.md`-t, és egyik sem áll meg rajta** — a hiba scripttel nem állt elő. A skill szövegében
viszont a 3. lépés (`prompts/skills-hu/add-cycle-before-current.md:90`) feltétel nélkül kéri: *„Vesd össze a feladatot a
futó ciklus `spec.md` / `plan.md` fájljával”* — azt nem mondja, mi a teendő, ha a futó ciklusnak (a `01`–`03a` sávban)
még nincs `plan.md`-je; a `cycle-renumber.py` kimenete a futó ciklus dokumentumairól nem ad gépi tényt. A pontos
üzenet és az ágens nem ismert (`Q7`).

### 2.8 A labor 2. hibája — ERROR: nincs `plan.md`

- A gyakorló quick-flow validálása a `training-round.py run`-t hívja; hogy quick-flow ciklust validál, **csak a
  `--flow quick-flow` kapcsolóból** tudja: `quick_flow = a.flow == "quick-flow"` (`prompts/scripts/training-round.py:221`),
  az alapérték `full` (`:711`). A kapcsolót csak a skill szövege kéri (`prompts/skills-hu/training/validate-quick-flow.md:166`:
  *„add át … `--flow quick-flow --category …` alakban”*); a közös blokk példája `--type full`-lal, `--flow` nélkül áll
  (`prompts/shared-hu/training-validate-loop.md:10`), a quick-flow tudnivaló egy későbbi mondatban (`:14`).
- `--flow` nélkül a teljes út kapui futnak (`training-round.py:339`–`376`): a `dod-check.py`, majd a
  `test-substance-check.py`, amely `plan.md` nélkül így áll meg: *„ERROR: no plan.md under {cycle} (and no --files
  either)”* (`prompts/scripts/test-substance-check.py:405`, `tsc_no_plan`) — ez egyezik a laborban látott hibával.
- A minta megvan: a `plugin-run.py` a gyakorló quick-flow-t maga ismeri fel (`plugin-run.py:166`–`178`: gyakorló
  telepítés, `spec-plan.md` van, `plan.md` nincs).
- A `training-accept.py` nem kap `--flow`-t (mérve).

### 2.9 A labor 3. hibája — a quick-flow PR-je a `08`-at kéri

- PR-es projektben a `validate-quick-flow` záró üzenete a `/as-create-pr`-t adja
  (`prompts/lang/hu/validate-quick-flow.md:24`, `:28`).
- A `09a` előfeltételei és kapui csak a teljes flow-t ismerik: a frontmatter `tasks.md` / `plan.md` / `spec.md`
  `Kész`-t kér (`prompts/skills-hu/09a-create-pr.md:5`–`8`), `prev: as-doc-sync` (`:15`); a 3. kapu ugyanezt
  (`:85`), az 5. kapu a `doc-sync-plan.md`-t, a `doc-sync-questions.md`-t és a DS22 kaput, *„ha nem, vissza a `08`-ra”*
  (`:89`). A `quick` szó a fájlban nem fordul elő (mérve).
- A quick-flow-ban nincs `08`: a generált dokumentációt a validálás PASS-ága frissíti a szűk doc-synccel
  (`prompts/shared-hu/quick-doc-sync.md`, QD1–QD8; `validate-quick-flow.md:309`), a DS22 kaput a ciklus jelzőjével
  (`quick-doc-sync.md:23`, `ds22-gate-check.py docs-generated/ --marker <cycle-NN>`).
- A `09a` kapui szövegben élnek: belépő kapu-scriptje nincs (a frontmatter scriptjei: `roadmap-close.py`,
  `cycle-status.py`, `plugin-run.py`, `drift-check.py`; a `main-ahead-check.py` nem ismeri az `as-create-pr`-t — mérve).
  A review-kapu (`validate-gate-check.py --review-only`, `:1727`) flow-független. A diák így csak egy felesleges
  `/as-doc-sync`-kel jutott tovább.
- A `09a` **1. szakasza** (*Merge előtti doc-sync ellenőrzés (DS23.2)*, `09a-create-pr.md:123`–`132`, hu/en) feltétel
  nélkül a `cycle_ids.py --commit … 08-doc-sync` commitjától mér, és kódváltozásnál a `/as-doc-sync`-et indítja újra.
  Quick-flow ciklusban nincs `08-doc-sync` commit (a `cycle_ids.py` ekkor üres kimenettel `exit 1`, `cycle_ids.py:32`),
  így a lépés hibára fut vagy a `/as-doc-sync`-hez vezet — ez a diák tünete. A 2. szakasz (W2, `:136`–) visszaküldése
  is csak a `07`-et / `08`-at ismeri. A minta megvan: a `pr-round.py` flow-szerint mér (`:506` `quick = not plan.md`,
  `:523`–`524`: quick-flow-ban `/as-validate-quick-flow`, doc-sync nélkül), és a `09b-merge.md:56` is *„csak a teljes
  flow-ban”* kéri a doc-syncet. A quick-flow validálás záró commitjának tárgya a `conventions.md` formátumát követi
  (`phase-commit.py:176`, `--message`), ezért `cycle_ids.py`-jal nem kereshető.
- Nem gyakorló-specifikus: a rendes quick-flow PR-je ugyanígy jár.

## 3. Döntések

- **`L40-D1` — A dokumentum a ciklus ágáról kikerül, a review-ág visszarakja (`Q2`, `Q5`).** Az
  `as-external-review-create` egy commitban **leveszi a ciklus ágáról** a tárgy dokumentumát (`spec.md` a `02`-nél,
  `plan.md` a `03b`-nél; `git rm --cached` — a munkafában marad), utána innen nyitja a review-ágat
  (`<a ciklus ága>--review-<fázis>`, a neve nem változik), és azon visszarakja, `under_review` státusszal. A PR / MR alapja
  marad **a ciklus ága**; a diffje mindhárom helyzetben (2.2) a teljes dokumentum, új fájlként — a `03b`-nél a teljes
  `plan.md`, kód-terv és teszt-terv együtt. A beolvasztás a dokumentumot visszahozza a ciklus ágára.
  *Miért ez:* a Felhasználó sorrendje (`Q5`) kiváltja a korábban eldöntött review-alap ágat (`Q2`): nincs harmadik ág,
  nincs ideiglenes index, és a centralizált CI szűrője, a `cycle-open.py` és a `close` ős-ellenőrzése érintetlen (2.5).
  *Az ár:* review alatt a ciklus ágán nincs meg a dokumentum (a ciklus úgyis zárva, `L40-D4`), és két commit a ciklus
  történetében (levétel, visszarakás). *Elvetve:* külön tervezési ág a `02` elejétől (minden ciklus fizetné, a normál
  utat változtatná), dokumentum-másolat a PR-ágon (`Q4`: a review közbeni javítás és a kapuk a másolatot olvasnák —
  11 script nevezi meg a `spec.md`-t, 15 a `plan.md`-t).

- **`L40-D2` — A `create` sorrendje.** 1. a feltételek (`can-create`, a mai: lezárt kérdések, zöld zárókapu, a dokumentum
  még nincs készre állítva, nincs élő review, a ciklus mappáján és a roadmapon kívül nincs commitolatlan változás — ott a
  mai ajánlat: commit vagy `git stash`); 2. a **levétel commitja a ciklus ágán**: a ciklus mappájának és a roadmapnak
  minden egyéb függő változása is ide kerül, a dokumentum kivéve; 3. a ciklus ágának pusholása (csak fast-forward);
  4. a review-ág nyitása innen; 5. a dokumentum státusza `under_review`, a visszarakás commitja; 6. push, a PR; 7. az
  eredményfájl és a commitja. Így a review-ág első saját commitja óta a PR-ben csak a dokumentum és az eredményfájl van.
  A PR leírás-sablonja (`prompts/lang/{hu,en}/external-review-create.md#pr-leiras`) egy mondattal mondja ki, hogy a
  dokumentum teljes egészében új fájlként látszik, mert review alatt a ciklus ágán nincs meg.

- **`L40-D3` — A 2–5. lépést script végzi, folytathatóan.** Új alparancs: `external-review-check.py start --cycle <mappa>
  --json` (a `can-create` zöldje után, a ciklus ágán). A `phase-commit.py` új `external-review-start` fázisával commitol
  (tárgy `cycle-NN: <fázis>-review-start`; csak a ciklus ágán, `--review-of` kötelező; stage: a ciklus mappája és a
  roadmap, a dokumentum `git rm --cached`), pushol, átvált a review-ágra, beírja az `under_review` státuszt, és a
  visszarakást a `--phase external-review` commitjával teszi. JSON: `review_branch`, `cycle_branch`, `doc`. **Folytatható:**
  ha a dokumentumot érintő utolsó commit a ciklus ágán már a levétel commitja, vagy a review-ág már áll, onnan folytatja (megszakadt `create`); a
  skill ugyanezt a parancsot hívja újra. A skill 2. szakasza ezt az egy hívást teszi a mai `git switch -c` és a kézi
  státuszírás helyére (7/y: a sorrend gépi — a 2.4 rossz sorrendje nem fordulhat elő).

- **`L40-D4` — A zár a dokumentum nélküli ciklus ágon is.** A `lock` (és vele a `main-ahead-check.py` zár-lépése) élő
  review-nak veszi a meglévő review-ágat (`<a ciklus ága>--review-<02|03b>`, helyben vagy a távolin) akkor is, ha
  eredményfájlt nem talál; ekkor a szöveg a félbemaradt `create`-et mondja, a teendővel (`/as-external-review-create`
  újrahívása — `L40-D3` folytatja). A `target_phase` a ciklus ágán hiányzó dokumentumnál, ha a dokumentumot érintő utolsó commit a ciklus ágán
  (`git log -1 -- <doc>`) egy `external-review-start` commit (nem a csúcs: egy zár alól kivett parancs, például az
  `/as-add-cycles` commitja utána is jöhet), nem *„nincs piszkozat”*-ot mond, hanem az élő review-t. A `cycle-status` a hiányzó
  dokumentumot *„külső review alatt, a review-ágon”*-ként írja ki. Így a review alatt a `02` nem kezdhet új spec-be a
  ciklus ágán.

- **`L40-D5` — A változás-őr: review alatt csak a dokumentum és a hozzá tartozó, gépi úton írt fájlok változhatnak.** Két gépi őr:
  - **commitkor** — a `phase-commit.py --phase external-review` (a visszarakás és a bedolgozás minden javító commitja a
    review-ágon) csak a tárgy dokumentumát, a fázis eredményfájlját (`<spec|plan>-pr-result-<N>.md`) és a tárgy
    review-pontjainak mappáját stage-eli (`<ciklus>/plugins/spec_review/` a `02`-nél, `plugins/plan_code_review/` és
    `plugins/plan_test_review/` a `03b`-nél — a review-pontok minden minőségellenőrzésnél a review-ágon is futnak és ide
    írnak, `docs/hu/full-flow.md:190`, `plugin-run.py:36`, `:357`; `Q10`), valamint a script saját generált fájljait
    (`<ciklus>/cycle-status.md`, `<ciklus>/ale-spec.version` — minden ciklusmappás commitba bekerülnek,
    `phase-commit.py:462`–`469`, `:814`–`816`; `Q11`); ha a ciklus mappájában vagy a roadmapon más változás is van, `exit 1` a fájlok listájával: *review alatt csak a dokumentum
    változhat; a többi az elfogadás után, a fázis zárásával megy* (a roadmap-tételek a ciklus ágán, a fázis záró
    commitjával — a `02`-nél a `TMP-NN` sor roadmap-tétele, `02-write-spec.md:457`). A `ROADMAP_WRITERS`-ből az
    `external-review` kikerül;
  - **a zárásnál** — a `close` a `git fetch` után **a levétel commitjától** méri a review-ág **saját, nem-merge
    commitjait**, az első szülő mentén: `git log --first-parent --no-merges --format= --name-only <a review-ág feje>
    ^<levétel commitja>` (nyitott PR-nél még `^origin/<a ciklus ága>`) — merge commit, squash, fast-forward és rebase
    beolvasztás után is ugyanazt méri (a `<merge_sha>^1` fast-forwardnál maga a review-ág feje volna, és elrejtené az
    idegen fájlt — `Q13`); a review-ág ciklus ágra rebase-elése téves riasztást ad (ritka, a hibaüzenet megnevezi); így a
    review-ágba behúzott ciklus ág (például a GitHub *„Update branch”* gombja egy zár alól kivett parancs commitja után)
    nem okoz hamis riasztást (`Q12`); a levétel commitja: a dokumentumot érintő utolsó `external-review-start` commit a
    ciklus ágán; a review-ág feje `origin/<review-ág>`, vagy ha a szolgáltató már törölte, a PR fej-commitja
    (`head_sha`, `external-review-check.py:193`, `:284`) — ha ez helyben nincs meg: `git fetch origin pull/<N>/head`
    (GitLabon `merge-requests/<N>/head`); ha így sem, `exit 2` a teendővel — az őr mérés nélkül nem enged át. Így nyitott és a szolgáltatónál **már beolvasztott** PR-re (merge commit, squash) is
    ugyanazt méri — a ciklus ágához mért háromágú diff merge commit-os beolvasztás után üres volna, és csendben átengedné
    az idegen fájlt (`external-review-check.py:793`: a `close` beolvasztott PR-t is lezár; `Q9`). Ha a dokumentumon, az
    eredményfájlon, a review-pontok mappáján és a két generált fájlon kívül más is van benne (például a szolgáltató webes felületén szerkesztett
    fájl), `exit 1` a listával: nyitott PR-nél beolvasztás nélkül, beolvasztottnál lezárás nélkül, a teendővel (a fájl
    visszaállítása a ciklus ágán, utána a `close` újra). A mérés a gitből történik, nem a szolgáltató API-jából —
    GitHubon és GitLabon ugyanaz.

- **`L40-D6` — A zárás és az elutasítás.** A `close` a mai: érvényes jóváhagyás (a szerzőn kívül, a review-ág utolsó
  commitja után), minden tétel bedolgozva vagy elvetve, nincs feldolgozatlan megjegyzés → az `L40-D5` őre → beolvasztás a
  szolgáltatónál (a ciklus ágába), átállás a ciklus ágára, a review-ág törlése; a fázis a ciklus ágán zár. Az
  eredményfájl a beolvasztással a ciklus ágára kerül és ott marad (`Q6`: a fázis záró commitja előtti `can-close` és a
  következő kör `previous` mezője ebből dolgozik). A `reject` a mai: a piszkozat és az eredményfájl a ciklus ágára
  (`Elutasítva`), a dokumentum `Piszkozat` — tehát a dokumentum a ciklus ágán újra megvan; a következő `create` újra
  leveszi, így a második kör PR-je is a teljes dokumentum.

- **`L40-D7` — Nem konfigurálható (`Q3`).** Egy megoldás, telepítési kapcsoló nélkül: a levétel a review nélküli
  ciklusoknak semmibe sem kerül, egy kapcsoló két megoldás karbantartását és a gyakorló móddal szorzódó változatokat
  jelentené. Ha később egy projektnél kell, a `--training-mode` mintája (a manifest kulcsa, a scriptek olvasása) megvan.

- **`L40-D8` — A tesztek.** T0: a `start` alparancs (a dokumentum commitolva a ciklus ágán / commitolatlan; a PR-diff
  `git diff --numstat <ciklus>...<review>` a dokumentum minden sorát hozzáadottnak mutatja, törölt sor nélkül; a 2.4 rossz
  sorrendje nem áll elő; megszakadt `create` folytatása), a `phase-commit` `external-review-start` esetei (csak a ciklus
  ágán; a dokumentum kikerül, a többi függő változás vele megy) és az `external-review` szűkített stage-e (más változás →
  `exit 1`), a `lock` csak review-ággal (eredményfájl nélkül), a `target_phase` a levétel után, a `close` őre (idegen
  fájl a review-ágon → `exit 1`, beolvasztás nélkül; ugyanez a szolgáltatónál már beolvasztott PR-rel → `exit 1`,
  lezárás nélkül; a szolgáltatónál törölt review-ággal, csak a távolin élő fej-committal is mér; ha a fej-commit `pull/<N>/head`-ből sem
  érhető el → `exit 2`, lezárás nélkül; a review-ágba behúzott
  ciklus ág nem riaszt; fast-forward és rebase beolvasztás után az idegen fájl → `exit 1`; egy bekötött review-pont kimenete és a két generált fájl a review-ágon → átmegy, commitkor és
  zárásnál is — a visszarakás commitja valódi `cycle-status.py --write`-tal), a `reject` utáni második `create` teljes
  diffje. A `gh` csonk egy ponton bővül: a beolvasztás törölheti az ágat (`--delete-branch`), és a PR feje
  `refs/pull/<N>/head`-ként elérhető; a `glab` csonk ugyanígy (`--remove-source-branch`, `merge-requests/<N>/head`). Az end-to-end futás 6. ága: a ciklus ágán a review alatt nincs `spec.md`, a PR diffjében a teljes `spec.md`,
  a zárás után a ciklus ágán `Tervezésre kész` és a review-ág törölve.

- **`L40-D9` — Az előrevett ciklus `plan.md` nélküli futó ciklus előtt (`Q7`).** Két rész:
  - **a gépi tény:** a `cycle-renumber.py` (`--check-running`, `--dry-run`, `--json`) kiírja a futó ciklus
    dokumentumait és státuszát (`spec.md` / `spec-plan.md` / `plan.md` / `tasks.md`: státusz, vagy *„még nincs —
    nem akadály”*), `--json`-ban `running.docs`; a beékelés feltételei között a futó ciklus fázisa nem szerepel —
    ezt a kimenet egy sorban ki is mondja (*„a futó ciklus bármely fázisban állhat (`01`–`08`); a hiányzó terv nem
    akadály”*);
  - **a skill:** a 3. lépés összevető mondata ezt a listát használja: csak a meglévő dokumentumokkal vet össze, és
    kimondja: *„ha a futó ciklusnak még nincs `plan.md`-je, a `spec.md`-vel (vagy a `cycle-design-input.md`-vel) vesd
    össze; ez soha nem ok a megállásra — megállást csak a script kimenete ad”* (hu/en).
  T0: a beékelés `02` végén és `02` közepén álló futó ciklus elé, teljes és quick-flow-val, a 2.7 lépéssorán végig
  `exit 0`, és a kimenetben a *„még nincs — nem akadály”* sor.

- **`L40-D10` — A `training-round.py` maga ismeri fel a quick-flow ciklust.** A flow a ciklusból jön, a `plugin-run.py`
  mintájára: `spec-plan.md` van, `plan.md` nincs → quick-flow. A `--flow` kapcsoló marad, de ha ellentmond a ciklusnak
  (például `--flow full` egy `spec-plan.md`-s, `plan.md` nélküli ciklusra), `exit 2` egy sorral: a ciklus flow-ja és a
  helyes hívás; elhagyva a ciklusé érvényes. A közös blokk példája (`training-validate-loop.md:10`) és a gyakorló
  `validate-quick-flow` mondata (`:166`) ehhez igazodik (a `--category` továbbra is kell). A többi gyakorló script
  (`training-accept.py`, `input-from-next.py`) `plan.md`-t nem olvas (mérve) — nem változik. T0 eset méri: a
  `training-round.py run` egy quick-flow ciklusra `--flow` nélkül nem hívja a
  `dod-check.py`-t és a `test-substance-check.py`-t, és nem ír `plan.md`-ről hibát.

- **`L40-D11` — A `09a` flow-szerinti, gépi belépő kapuja.** Új mód: `validate-gate-check.py <ciklus> --pr-ready`
  (egyetlen hívás a `09a` elején; a 3–5. kapu helyére). A ciklus flow-ját a fájlokból méri (`plan.md` → teljes,
  `spec-plan.md` `plan.md` nélkül → quick-flow), és flow-nként ellenőrzi:
  - **teljes flow** (a mai, szövegből gépbe): `spec.md`, `plan.md`, `tasks.md` `Kész`, nincs `[validate-loop]` jelző,
    a review-kapu (`--review-only` ellenőrzése), a doc-sync (`doc-sync-plan.md` létezik, nincs `[ ]` tétele, nincs nyitott
    `doc-sync-questions.md` kérdés, a DS22 kapu zöld) — bukásnál a teendő a `/as-doc-sync`, illetve a `/as-validate`;
  - **quick-flow:** `spec-plan.md` és `tasks.md` `Kész`, nincs `[validate-loop]` jelző, a review-kapu, és a szűk
    doc-sync megtörtént: a DS22 kapu a ciklus jelzőjével zöld (`ds22-gate-check.py docs-generated/ --marker
    <cycle-NN>`) — **`doc-sync-plan.md`-t és `08`-at nem kér**; bukásnál a teendő a `/as-validate-quick-flow`;
  - gyakorló telepítésben a gyakorló elfogadás (`training-accept.json`) érvényes zárásnak számít, ahogy a
    `validate-gate-check.py` ma is olvassa (`:1721`).
  - **a DS23.2 mérés is flow-szerint:** teljes flow-ban a ciklus utolsó `08-doc-sync` commitja óta (a mai), változásnál
    `/as-doc-sync`; quick-flow-ban az utolsó zöld validálási kör óta — a kör commitja és kód-ujjlenyomata szerint, ahogy a
    `pr-round.py fresh` méri (`_green_round` `:546`, `compare_round` `:257`, `:557`–`590`; a fő-ág-csúcs ellenőrzése
    nélkül, azt a `09a` 2. szakasza végzi), változásnál `/as-validate-quick-flow` (az újrafuttatja a szűk doc-syncet) —
    `/as-doc-sync`-et nem ad (a `pr-round.py:506`–`524` mintájára).
  `exit 1` → a hiányzó feltétel és a parancs, amely pótolja. A `09a` frontmatterje (`prerequisites`, `prev`), az áttekintő lista 1. pontja (`:112`, *„változott-e kód a
  `08` óta”*), az 1.
  szakasza (DS23.2: a `--pr-ready` kimenetét használja), a 2. szakasz visszaküldése (quick-flow-ban a
  `/as-validate-quick-flow`, nem a `07` / `08`) és a 3–5. kapu szövege flow-szerint (hu/en); a `09a` gyakorló változata nincs (mérve: `prompts/skills-hu/training/` nem
  tartalmazza). T0: a `--pr-ready` mindkét flow-ra (zöld; hiányzó doc-sync a teljesen; quick-flow `doc-sync-plan.md`
  nélkül zöld; quick-flow bukott DS22-vel `exit 1` a `/as-validate-quick-flow`-val; quick-flow `08-doc-sync` commit nélkül, a
  validálás óta változatlan kóddal zöld, `/as-doc-sync` nélkül; a validálás után egy kódot és `tasks.md`-t
  együtt vivő commit → `exit 1`, `/as-validate-quick-flow`; gyakorló elfogadással zöld).

## 4. Kérdések

| # | kérdés | állapot | válasz | hova került |
|---|---|---|---|---|
| `Q1` | Főszám (40) vagy a list39 alszáma (39.1)? | lezárva | `improve-list40` | a fejléc, az ág |
| `Q2` | Hogyan legyen a teljes dokumentum a PR-ben: review-alap ág / külön tervezési ág a `02` elejétől / marad a diff, plusz link? | lezárva | review-alap ág — a `Q5` felülírta | `L40-D1` |
| `Q3` | Legyen-e a megoldás telepítéskor választható (csak újratelepítéssel változtatható)? | lezárva | nem — egy megoldás | `L40-D7` |
| `Q4` | Dokumentum-másolat (`spec-pr-review.md`) a PR-ágon, hogy csak egy fájl változzon? | lezárva | nem; a „csak a dokumentum változhat” garancia gépi őrrel jön | `L40-D1`, `L40-D5` |
| `Q5` | A Felhasználó folyamata: commit, levétel a ciklus ágáról, review-ág, process, elfogadás után vissza a ciklus ágára — így legyen? | lezárva | igen, a levétel a review-ág nyitása **előtt** (2.4) | `L40-D1`–`L40-D6` |
| `Q6` | Az interjú (eredmény) fájl csak a PR-ágon éljen? | lezárva | nem — a beolvasztással a ciklus ágára kerül, mint ma (a zárás és a következő kör olvassa) | `L40-D6` |
| `Q7` | Megvan-e a labor 1. (és 2.) hibájának pontos szövege, az ágens és a futó ciklus fázisa? | lezárva | nincs több információ — az 1. hibára a skill kimondott ága és a script gépi ténye (az ajánlás); a 2. hiba a 2.8 mérése szerint | `L40-D9`, `L40-D10` |
| `Q8` | A PR-kezelés pluginná tétele (a plugin saját skillekkel, a spec végére köthető parancs-szintű kapu- és indító-pontokkal) ebbe a körbe kerüljön? | lezárva | nem — külön kör, brainstormmal: a zár, az ág-nyilvántartás, a zárókapu általános maghorgai és a plugin-skill szerződése (telepítés öt platformra, eltávolítás, T0 mátrix) egy architekturális kör; a `list40` a mai magban javít | 1. szakasz, *Nincs benne* |
| `Q9` | (validálás, 5.) A `close` őre a szolgáltatónál már beolvasztott PR-nél: a ciklus ágához mért diff merge commit után üres — mit tegyen? | lezárva | a levétel commitjától méri a review-ág fejét — nyitott és beolvasztott PR-re ugyanúgy; idegen fájlnál `exit 1`, lezárás nélkül, a teendővel | `L40-D5`, `L40-D8`, `E5` |
| `Q10` | (validálás, 6.) A review-pont pluginok a review-ágon a ciklus mappájába írnak — a commitkori őr ezt is tiltsa? | lezárva | nem — a tárgy review-pontjainak mappája (`plugins/spec_review/`, `plan_code_review/`, `plan_test_review/`) is mehet, mindkét őrnél | `L40-D5`, `L40-D8`, `E15` |
| `Q11` | (validálás, 2. kör 1.) A `phase-commit.py` minden ciklus-commitban írja a `cycle-status.md`-t és az `ale-spec.version`-t — az őrök ezt is tiltsák? | lezárva | nem — mindkét őr engedi a két generált fájlt | `L40-D5`, `L40-D8`, `E15` |
| `Q12` | (validálás, 2. kör 4.) A review-ágba behúzott ciklus ág hamis riasztást ad a `close` őrénél — mit mérjen? | lezárva | csak a review-ág saját, nem-merge commitjait | `L40-D5`, `L40-D8`, `E5` |
| `Q13` | (validálás, 3. kör 1.) A `close` őre fast-forward / rebase beolvasztás után: a `<merge_sha>^1` ilyenkor a review-ág feje, és elrejti az idegen fájlt — hogyan mérjen? | lezárva | az első szülő mentén (`--first-parent`, nyitott PR-nél `^origin/<ciklus>`); a rebase-elt review-ág téves riasztása vállalt | `L40-D5`, `L40-D8`, `E5` |

## 5. Végrehajtási csomagok

| csomag | mit | döntés |
|---|---|---|
| `P1` | `phase-commit.py`: az `external-review-start` fázis, az `external-review` szűkített stage-e, a `ROADMAP_WRITERS`; `external-review-check.py`: a `start` alparancs, a `lock` és a `target_phase` a review-ággal, a `close` változás-őre; a `cycle-status.py` kiírása; a `tests/tools/gh` és `tests/tools/glab` csonk (törölt ág, `pull/<N>/head` / `merge-requests/<N>/head`); a script-üzenetek a nyelvi táblában (hu/en); a T0 esetek; a 9. szakasz `L40-D3`–`L40-D6` sorai (a script- és a zár-leírások) | `L40-D1`, `L40-D3`, `L40-D4`, `L40-D5`, `L40-D6`, `L40-D8` |
| `P2` | `prompts/skills-{hu,en}/external-review-create.md` (2. szakasz: a `start` hívás; 3. a PR), `external-review-process.md` (a zárás őre, az eredményfájl helye), `prompts/shared-{hu,en}/external-review-input.md` (review alatt csak a dokumentum), `prompts/lang/{hu,en}/external-review-create.md#pr-leiras`; a `02`/`03b` skill mondata a piszkozat-commit roadmapjáról (`02-write-spec.md:457`); az end-to-end futás 6. ágának ellenőrzései; az `L40-D7` mérése (nincs új telepítési kapcsoló, `E13`); a 9. szakasz többi `L40-D1`–`L40-D8` sora | `L40-D2`, `L40-D5`, `L40-D6`, `L40-D7`, `L40-D8` |
| `P3` | `cycle-renumber.py`: a futó ciklus dokumentumai (`running.docs`, a „nem akadály” sor); `prompts/skills-{hu,en}/add-cycle-before-current.md` 3. lépése; a script-üzenetek (hu/en); a T0 esetek; a 9. szakasz `L40-D9` sorai | `L40-D9` |
| `P4` | `training-round.py`: a flow a ciklusból, az ellentmondó `--flow` → `exit 2`; `prompts/shared-{hu,en}/training-validate-loop.md` példája, `prompts/skills-{hu,en}/training/validate-quick-flow.md`; a T0 esetek; a 9. szakasz `L40-D10` sorai | `L40-D10` |
| `P5` | `validate-gate-check.py --pr-ready` (teljes és quick-flow, gyakorló elfogadás); `prompts/skills-{hu,en}/09a-create-pr.md` frontmatter, áttekintő lista (`:112`), 1–2. szakasz és 3–5. kapu; a script-üzenetek (hu/en); a T0 esetek; a 9. szakasz `L40-D11` sorai | `L40-D11` |
| `P6` | a régi fogalmak söprése (a 9. szakasz mérése újra, a csomagok után) és az `E8` statikus kapui — a dokumentáció maga a `P1`–`P5` commitjában változik | mind |

## 6. Elfogadási próbák

- `E1` — T0 próba-repó, a ciklus ágán commitolt `plan.md`-vel: a `start` után a ciklus ágának csúcsa
  `cycle-NN: 03b-review-start`, a `plan.md` nincs benne; `git diff --numstat <ciklus>...<review>` a `plan.md` minden sorát
  hozzáadottnak mutatja, törölt sor nélkül.
- `E2` — Ugyanez commitolatlan, a ciklus ágán nem szereplő `spec.md`-vel: a diff a teljes `spec.md`.
- `E3` — A levétel után, eredményfájl nélkül, a ciklus ágán: a `lock` `exit 1` (élő review, a `create` újrahívásával);
  a `create` újrahívása onnan folytatja, és nem nyit második review-ágat; a ciklus ágán a `target_phase` élő review-t
  mond (nem *„nincs piszkozat”*) akkor is, ha a levétel után egy `/as-add-cycles` commit jött; a `cycle-status` a
  hiányzó dokumentumot *„külső review alatt, a review-ágon”*-ként írja ki.
- `E4` — A review-ágon egy roadmap-változással a `phase-commit.py --phase external-review` `exit 1`, a fájl nevével.
- `E5` — A review-ágon egy idegen fájlt tartalmazó commit után a `close` `exit 1`, a PR nincs beolvasztva; ugyanez a
  szolgáltatónál már beolvasztott PR-rel (merge commit és squash, a szolgáltatónál törölt review-ággal is) → `exit 1`,
  lezárás nélkül, a teendővel; ha a fej-commit `pull/<N>/head`-ből sem érhető el → `exit 2`, lezárás nélkül; a
  review-ágba behúzott ciklus ág (egy roadmap-változással) mellett, idegen fájl nélkül → `exit 0`; fast-forward (a `glab`
  `--rebase`) beolvasztás után idegen fájllal → `exit 1`; a review-ágba behúzott ciklus ág, idegen fájl nélkül
  → `exit 0`.
- `E6` — A `close` (a `gh` csonkkal): a ciklus ágán a dokumentum a jóváhagyott tartalommal, az eredményfájl megvan, a
  review-ág helyben és a távolin sincs meg.
- `E7` — A `reject` után egy új `create` PR-diffje megint a teljes dokumentum.
- `E8` — `lang-parity-check.py` (alap és `--strict`), `product-text-check.py --check`, `docs-tree-check.py` zöld.
- `E9` — Gyakorló telepítésben a 2.7 lépéssora (a futó ciklus a `02` végén és a `02` közepén, quick-flow-val és teljes
  flow-val) végig `exit 0`; a `--dry-run` kimenetében a futó ciklus `plan.md`-je *„még nincs — nem akadály”*.
- `E10` — Egy quick-flow ciklusra a `training-round.py run` `--flow` nélkül a quick-flow kört futtatja (nincs
  `dod-check.py`, nincs `test-substance-check.py`, nincs `plan.md`-hiba); `--flow full`-lal `exit 2`, a helyes hívással.
- `E11` — `validate-gate-check.py --pr-ready` egy kész quick-flow ciklusra (`spec-plan.md` / `tasks.md` `Kész`, zöld
  review, zöld DS22 a ciklus jelzőjével, `doc-sync-plan.md` nélkül) `exit 0`; ugyanez bukott DS22-vel `exit 1`, a
  `/as-validate-quick-flow`-val; egy teljes ciklusra `doc-sync-plan.md` nélkül `exit 1`, a `/as-doc-sync`-kel; egy quick-flow ciklus `08-doc-sync` commit
  nélkül, a validálás óta változatlan kóddal `exit 0`, és a kimenet nem ad `/as-doc-sync`-et.
- `E12` — A `09a` skill szövegében a 3–5. kapu helyén egy `--pr-ready` hívás áll, az áttekintő lista 1. pontja és az 1. szakasz (DS23.2) ennek kimenetét
  használja, a 2. szakasz visszaküldése quick-flow-ban a `/as-validate-quick-flow`, a frontmatter előfeltételei
  flow-szerintiek (hu/en).
- `E13` — A `prompts/lang/{hu,en}/external-review-create.md#pr-leiras` kimondja, hogy a dokumentum új fájlként, egészben
  látszik; az `install.sh` / `install.ps1` súgójában és a manifestben nincs új kapcsoló (`L40-D2`, `L40-D7`).
- `E14` — A `training-validate-loop.md` (hu/en) példája és a gyakorló `validate-quick-flow` mondata nem ír elő `--flow`-t
  a flow kitalálásához (`L40-D10`).
- `E15` — Egy bekötött `spec_review` ponttal a review-ágon a bedolgozás javító commitja (a `plugins/spec_review/`
  kimenettel és a valódi `cycle-status.py --write` által írt `cycle-status.md`-vel) `exit 0`, és a `close` őre sem jelzi
  idegennek (`L40-D5`, `Q10`, `Q11`).

### 6.1 Tesztelés

A kör termék-scripteket (`external-review-check.py`, `phase-commit.py`, `cycle-status.py`, `cycle-renumber.py`,
`training-round.py`, `validate-gate-check.py`), skilleket (a külső review kettő, `add-cycle-before-current`, `09a`, a
gyakorló `validate-quick-flow`), közös blokkokat (`external-review-input.md`, `training-validate-loop.md`) és nyelvi
fájlokat változtat, valamint a teszteket (`tests/lib/t0scripts.py`, `tests/lib/e2e.py`). A gyakorló változat a
`T0/training-mode/claude` esetet is kiválasztja (`tests/lib/targeted.py:267`–`268`). A célzott futás így a
változott scriptek saját T0 eseteit és az őket importálókét, a script-üzenetek tábláját, a statikus kapukat és a 144-es
telepítési mátrixot a referencia-jegyzék ellen választja (`tests/lib/targeted.py`); a referencia-jegyzéket a
prompt-változás miatt el kell fogadni. A `gh` / `glab` csonk változása a `T0/scripts/gh-stub/*`, `T0/scripts/glab-stub/*` és
`T0/e2e-retry/*` eseteket is kiválasztja (`targeted.py:331`–`332`). CI-script és telepítő nem változik. Felmentett kihagyás nincs. A `--dry-run`
kimenete a csomagok után kerül ide.

```framework-test
type: targeted
skip_exemptions: []
```

Hogy kipróbálunk-e fejlesztési ciklust (az end-to-end futás 6. ága, vagy élő ciklus-próba az `asdev-cycle-trial`-lal),
itt nem dől el: a végrehajtó skill a kör végén kérdez rá.

## 7. Napló

- 2026-12-11 — felvétel a `main` `fbdb2efa`-ról; `Q1` (főszám 40), `Q2` (review-alap ág) lezárva; a review-alap ág
  scratchpad-próbája zöld.
- 2026-12-11 — specifikáció: `Q3` (nem konfigurálható), `Q4` (nincs másolat, gépi őr), `Q5` (a Felhasználó folyamata: a
  levétel a ciklus ágán), `Q6` (az eredményfájl a ciklus ágára kerül) lezárva; a review-alap ág helyett a levétel a ciklus
  ágáról — a sorrend scratchpad-próbája (2.4) zöld, a rossz sorrend üres diffet ad; `L40-D1`–`L40-D8` újraírva.
- 2026-12-11 — bővítés a gyakorló labor három hibájával (a Felhasználó kérésére ebbe a körbe): gyakorló scratch-telepítésen
  az 1. hiba nem állt elő (2.7); a 2. hiba oka a `training-round.py` `--flow` alapértéke (2.8); a 3. hiba oka a `09a`
  csak teljes flow-s kapuja (2.9). `Q7` lezárva (nincs több információ); `L40-D9`–`L40-D11`, `P3`–`P5` új, a
  dokumentáció `P6`.
- 2026-12-11 — `Q8`: a PR-kezelés pluginná tétele külön kör (`/asdev-brainstorm`), nem ez.
- 2026-12-11 — validálás (`improve-list40-validation.md`): 13 megállapítás — 11 javítva a listában és a feladatlistában
  (sorszámok, a `09a` DS23.2 szakasza az `L40-D11`-be, hiányzó doksi-sorok, a dokumentáció a csomagok commitjába,
  hiányzó próbák `E13`–`E15`, a *„kivétel”* helyett *„levétel”*, a `target_phase` a dokumentum utolsó commitjához kötve),
  2 kérdés lett: `Q9` (a `close` őre a levételtől mér, beolvasztott PR-nél is), `Q10` (a review-pontok kimenete mehet).
- 2026-12-11 — validálás, 2. kör: 9 megállapítás — 7 javítva (a quick-flow DS23.2 a zöld kör ujjlenyomatától, a törölt
  review-ág feje `pull/<N>/head`-ből, a csonk bővül, `L40-D7` a `P2`-ben, a `09a:112`, `process-diagram.md`,
  `plugins.md` sorai, nyelv, sorszám), 2 kérdés lett: `Q11` (a generált fájlok mehetnek), `Q12` (csak a saját commitok).
- 2026-12-11 — validálás, 3. kör: 4 megállapítás — 3 javítva (az `exit 2` próbája, az összefoglaló mondatok a bővített
  engedélylistával, a `gh` / `glab` csonk végigvezetve), 1 kérdés lett: `Q13` (az első szülő mentén mér). A Felhasználó
  döntésére negyedik kör nélkül.
- 2026-12-11 — `P1` kész: `phase-commit.py` (`external-review-start` fázis a levétellel — a commit üres is lehet, ha a
  dokumentum sosem volt commitolva; az `external-review` szűkített stage-e; a levett dokumentum lista-formátum-ellenőrzése
  csak a levétel előtti változathoz képest hozzáadott sorokat méri — enélkül a visszarakott, nem követett `plan.md` minden
  régi sora hibának számított), `external-review-check.py` (`start`, a félbemaradt kérés a `lock`-ban, a `can-create`-ben és
  a `target_phase`-ben; a levétel commitját a tárgy-sor alapján keresi, így a sosem commitolt dokumentumnál is megvan; a
  `close` őre), `cycle-status.py` kiírása, a `gh` / `glab` csonk (`pull/<N>/head`, `merge-requests/<N>/head`, törölt ág).
  **Eltérés a listától:** a `close` őre a nettó tartalmat nézi — egy fájl csak akkor idegen, ha a tartalma eltér a levétel
  commitjáétól (nyitott PR-nél a review-ág fején, beolvasztottnál a ciklus ágán); enélkül az előírt teendő (visszaállítás,
  commit, push, újra) nem oldaná fel az őrt, mert a régi commit a listában maradna. Levétel nélküli, beolvasztott PR →
  `exit 2`. Új T0: `external-review-check/start-{github,gitlab}` (`E1`–`E3`), `close-guard-{github,gitlab}` (`E5`, `E6`,
  `E15` zárás), `phase-commit/external-review-only-doc` (`E4`, `E15` commit), `E7` a `rejected-*` esetekben; a
  `phase-commit/roadmap-with-planning` az új szabályra írva (a review commitja nem viszi a roadmapot). Hatókör-bővítés a
  Felhasználó jóváhagyásával: a /tmp inode-jai elfogytak — a `plugin-run.py` `check`-je és a `gh` / `glab` csonk
  beolvasztó klónja nem takarított, mindkettő javítva. Célzott futás `tests/results/20261211T204256Z-targeted`: 534 zöld,
  145 bukás — 144 a szándékos manifest-eltérés (3 script, 4 doksi-oldal; elfogadva: `--type auto --level 0 --accept`,
  `tests/results/20261211T205624Z-dev`, 144/144), 1 a `roadmap-with-planning` (átírva, zöld). Statikus kapuk zöldek.
- 2026-12-11 — `P2` kész: az `/as-external-review-create` 2. szakasza egyetlen `start --json` hívás (a félbemaradt kérés
  `resume: true`-ja, a PR-nyitás előtt a meglévő PR keresése), a ciklus ágát a `start` pusholja; az
  `/as-external-review-process` zárása kimondja az őrt és az eredményfájl helyét, az elutasítás az újra-levételt; a közös
  `external-review-input.md` blokk (review alatt csak a dokumentum), a PR leírás-sablonja és a záró üzenet (a dokumentum új
  fájlként, egészben — `E13`; az install-scriptek és a manifest kulcsai nem változtak), a `02` roadmap-mondata (hu/en); az
  e2e 6. ága a levétel, a teljes PR-diff és a távoli review-ág törlésének ellenőrzésével. A 9. szakasz `P2`-sorai (a
  `cycle-artifacts`, `full-flow`, `skills-and-agents`, `plugins`, `framework-development` 6.6 — ennek elavult vége, a
  `02-write-spec.review-close` és a squash, a mai lépéssorra igazítva —, a könyvtár-leírás és a meta-prompt skill-sorai).
  Célzott futás `tests/results/20261211T210653Z-targeted`: 679/679 zöld; a manifest elfogadva
  (`tests/results/20261211T210322Z-dev`, 144/144 — a skill-szövegek). Az e2e-ágat nem futtattam (a kör végi ciklus-próba
  méri élőben).
- 2026-12-11 — `P3` kész: a `cycle-renumber.py` (`--check-running`, `--dry-run`, `--json`) kiírja a futó ciklus
  dokumentumait a státuszukkal (`running.docs`; teljes flow-ban `spec.md` / `plan.md` / `tasks.md`, quick-flow-ban
  `spec-plan.md` / `tasks.md`; a hiányzó *„még nincs — nem akadály”*) és a *„bármely fázisban állhat”* sort; a munkafából
  olvas, ha a futó ág van kivéve, különben a futó ágról. Az `/as-add-cycle-before-current` 3. lépése csak a meglévő
  dokumentumokkal vet össze, és kimondja: a hiányzó terv soha nem ok a megállásra (hu/en). Új T0:
  `cycle-renumber/before-planning` (`E9`: a 2.7 lépéssora gyakorló scriptekkel, a futó ciklus a `02` végén és közepén,
  teljes és quick-flow-val, végig `exit 0`); a hat `cycle-renumber` eset és a `plugin-run/teardown-once` zöld; a manifest
  elfogadva (`tests/results/20261211T213318Z-dev`, 144/144). A termékszöveg-kapu egy döntés-azonosítót fogott a
  kódkommentben — kivéve. Doksi: `skills-and-agents`, `alespec-sdlc`, `full-flow`, `troubleshooting` (új sor), a
  könyvtár-leírás és a meta-prompt sorai.
- 2026-12-11 — `P4` kész: a `training-round.py run` a flow-t a ciklusból veszi (`spec-plan.md` és nincs `plan.md` →
  quick-flow); a `--flow` alapértéke nincs, ellentmondó értéknél `exit 2` a ciklus flow-jával és a helyes hívással (a kör
  meg sem nyílik). A közös blokk példája, a gyakorló `validate-quick-flow` mondata és — a listán túl, ugyanazért — a
  `training-qf-validate.md` hívása `--flow` nélkül (hu/en; `E14`). Új T0: `training-round/flow-from-cycle` (`E10`); a négy
  meglévő `training-round` eset és a gyakorló telepítés esetei (`T0/training-mode/*`) zöldek — utóbbiak szerkezeti próbája a
  `--flow quick-flow`-t követelte, most a hiányát méri. Manifest elfogadva (`tests/results/20261211T213933Z-dev`,
  144/144). Doksi: `troubleshooting` (új sor), a könyvtár-leírás két sora; a meta-promptban nincs `training-round.py`-sor
  (mérve).
- 2026-12-11 — `P5` kész: új `validate-gate-check.py <ciklus> --pr-ready` — a `09a` belépő kapuja egy hívásban,
  flow-szerint (a flow a fájlokból): a dokumentumok `Kész`-e, nincs `[validate-loop]`, a review-kapu (a gyakorló elfogadás
  érvényes zárás), a doc-sync (teljes: `doc-sync-plan.md` nyitott tétel és kérdés nélkül, DS22; quick-flow: a szűk
  doc-sync DS22-je `--marker cycle-NN`-nel, a fő ághoz mért merge-base óta változott `docs-generated/` lapokkal — az index
  `README.md` kimarad, annak nincs jelzője), DS23.2 (teljes: a `08-doc-sync` commit óta; quick-flow: a zöld kör óta, a
  `pr-round.py` mérésével); `exit 1` soronként a pótló paranccsal (quick-flow-ban mindig `/as-validate-quick-flow`). A
  `09a` (hu/en) 3–5. kapuja egy `--pr-ready` hívás, az 1. szakasz DS23.2-je a kapu sorát olvassa, a 2. szakasz
  flow-szerint küld vissza (`E12`: grep-mérve, a `08`-ra küldés quick-flow-ban nincs). Új T0:
  `validate-gate-check/pr-ready` (`E11`: kész quick-flow `exit 0` és `/as-doc-sync` nélkül; kód és `tasks.md` a zöld kör
  után `exit 1` → `/as-validate-quick-flow`; bukott DS22 `exit 1` → `/as-validate-quick-flow`; teljes flow
  `doc-sync-plan.md` nélkül `exit 1` → `/as-doc-sync`). Az első futás a fixture két hibáját fogta (a README a DS21
  formátum nélkül; az index jelző-ellenőrzése) — az utóbbi a kapu hibája volt, javítva; a bukott DS22 kivonata a FAIL-
  sorokat mutatja. A `validate-gate-check` és `pr-round` 37 esete, a `pr-open-single-push` és a gyakorló kapuk esetei
  zöldek; manifest elfogadva (`tests/results/20261211T214645Z-dev`, 144/144). A doksi-kapu (`DG12`) szabály-azonosítót
  fogott a doksiban — névvel írva. Doksi: `quality-gates` (új bekezdés), `lightweight-flow`, `skills-and-agents`,
  `troubleshooting` (új sor), a könyvtár-leírás és a meta-prompt két-két sora.
- 2026-12-11 — `P6` kész: a 9. szakasz mérése újra (a levétel, a `start`, a zár, a `--pr-ready`, a futó ciklus
  dokumentumai és a gyakorló flow minden érintett sora a `P1`–`P5` commitjában; a *„mért: nem érintett”* sorok
  változatlanul igazak). Régi fogalmak söprése: a gyakorló szövegekben nincs `--flow quick-flow` (a `cycle-open.py`
  `--flow`-ja más script, helyes), a `09a`-ban nincs quick-flow `08`-ra küldés, a review-ról nincs *„csak a diff”*.
  `E8`: `lang-parity-check.py` (alap és `--strict`), `docs-tree-check.py`, `product-text-check.py --check` zöld. A kör
  összefoglalója a `meta-improve-history-hu.md`-ben.
- 2026-12-12 — a kör keretteszte zöld (`tests/results/20261211T215748Z-targeted`, 690/690). A ciklus-próba
  (Copilot + `claude-haiku-5.5`, `alerant/ale-spec-test`; a döntés a kör elején már megvolt, ezért kérdés nélkül) a
  bugfix ciklus PR-jénél valódi hibát fogott a `P5`-ben: a `--pr-ready` quick-flow-ban a `spec-plan.md`-től is `Kész`-t
  várt, de a quick-flow validálása csak a `tasks.md`-be írja a `Kész`-t, a jóváhagyott `spec-plan.md` `Task írásra
  kész` marad (a validálás belépője is ezt a kettőt fogadja el). A T0-eset fixture-je ugyanezt a hibás feltevést tette,
  ezért nem fogta meg. Javítás (`fix` commit, a `P5` mintájára): a `spec-plan.md`-re a `Task írásra kész` vagy a `Kész`
  elfogadott; a fixture a valós állapotot írja, és új al-eset méri, hogy a piszkozat `spec-plan.md` `exit 1`; a `09a`
  (hu/en), a `quality-gates` (hu/en) és a könyvtár-leírás mondata igazítva. A `validate-gate-check`, `pr-round` és
  `pr-open-single-push` 37 esete zöld; manifest elfogadva (`tests/results/20261212T014713Z-dev`, 144/144). A
  javított keretet a próba-projektbe újratelepítettem, és a próba onnan ment tovább.
- 2026-12-12 — a ciklus-próba kész (a protokoll: `improve-list40-notes.md`): a hét lépés végig, 65 sor, 262 perc
  ágensidő, 4 ciklus + 1 bugfix, 7 PR beolvasztva. Öt megállásból egy a kör hibája volt (a fenti `P5`-javítás); a
  többi a termék helyes megállása (be nem olvasztott beállítás, jóváhagyás nélküli review-zárás, a Haiku formázási
  hibája utáni felfüggesztés, kétszer a felfüggesztett ciklus szinkronizálása) — a forgatókönyv pótolta a hiányzó
  felhasználói lépéseket. Élőben mérve: a levétel és a teljes dokumentum a PR-ben (spec +269/−0, terv +1330/−0), a
  beékelés terv nélküli futó ciklus elé, a `--pr-ready` mindkét flow-ban. A repó alaphelyzetben, a klón törölve.
- 2026-12-12 — a javítás utáni keretteszt zöld: `tests/results/20261212T015142Z-targeted` (690/690, T0 — a kör
  diffjének célzott esetei). **Végrehajtás kész.**
- 2026-12-14 — a merge-kapu blokkolt: a záró commit a próba protokollját (`improve-list40-notes.md`) is beírta, ezért
  a korábbi zöld futás nem fedte az ág állapotát. Az újrafutásban egy eset piros lett (az induló commiton is, tehát
  örökölt): a `T0/scripts/alespec-cli/plugin-detect-fallback` 120 mp-en túlfutott, mert a kitalált
  `sonar.corp.example` hostot próbálta, és a DNS-feloldás ezen a gépen 30–50 mp-ig lóg. Javítás (`fix` commit): az
  eset `ALESPEC_NO_URL_PROBE=1`-gyel fut, mint a szomszédai. A keretteszt zöld:
  `tests/results/20261214T114827Z-targeted` (690/690, T0 — célzott).
- 2026-12-14 — beolvasztva a `main`-be (`--no-ff`); a felhasználó kérésére kiadás nincs.

## 8. Végrehajtási utasítás

Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6`; a 9. szakasz sorai a döntés oszlopa szerinti csomag commitjába
kerülnek (`L40-D1`–`L40-D8` → `P1`/`P2`, `L40-D9` → `P3`, `L40-D10` → `P4`, `L40-D11` → `P5`); csomagonként egy commit (`feat|fix|docs: improve-list40 Pk — …`), utána a csomag célzott
esetei (`python3 tests/run-framework-test.py --type targeted --dry-run`, majd futtatva). A kör végén
`python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list40.md`; piros futással
nincs zárás. Megállás: ha a `git rm --cached` + review-ág sorrend egy platformon (Windows, a `pwsh` konténerben mérve)
nem működik, vagy ha a GitLab MR beolvasztása után a `merge_sha` nem a ciklus ágának őse — ilyenkor kérdés a
Felhasználónak.

## 9. Dokumentáció

Mérés: `grep -rn -- '--review-\|review-ág\|review branch\|review-branch'` a `docs/hu`, `docs/en`, a `README.md`, a
`README-HU.md`, az `ale-spec-directory-structure.md`, az `improvements/framework-development.md` és a meta-prompt
fájlokban (2026-12-11).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/cycle-artifacts.md` | a külső review táblája: *kérés* (`:145`), *bedolgozás* (`:148`), *lezárás* (`:149`), *Az elutasítás* (`:153`), *A zár és az őrök* (`:155`) | a dokumentum levétele a ciklus ágáról (miért: a teljes dokumentum a PR-ben); review alatt csak a dokumentum (és az eredményfájl, a review-pont kimenete, a generált `cycle-status.md` / `ale-spec.version`) változhat (a két őr); a zár a review-ággal; az elutasítás után a következő kör újra leveszi | `L40-D1`, `L40-D2`, `L40-D4`, `L40-D5`, `L40-D6` |
| `docs/{hu,en}/full-flow.md` | *Külső review a spec-re és a tervre* (`:252`), a példa-folyam (`:304`) | a PR a teljes dokumentumot mutatja; review alatt a ciklus ágán nincs dokumentum; csak a dokumentum (és a hozzá tartozó, gépi úton írt fájlok) változhat | `L40-D1`, `L40-D5` |
| `docs/{hu,en}/quality-gates.md` | a zár (`hu:220`, `en:219`), *A külső review kapuja* (`hu:240`, `en:239`) | a zár a review-ággal (eredményfájl nélkül is); a `start` alparancs; a `close` változás-őre | `L40-D3`, `L40-D4`, `L40-D5` |
| `docs/{hu,en}/troubleshooting.md` | a külső review sorai (`:110`–`:113`) | új sorok: *„a ciklus ágán review alatt nincs `spec.md`”* (szándékos, a review-ágon van), *„review alatt csak a dokumentum változhat”* (a hozzá tartozó, gépi úton írt fájlokkal — az eredményfájl, a review-pont kimenete, a `cycle-status.md`, az `ale-spec.version`; a `phase-commit` / a `close` elutasítása — mit tegyél, a beolvasztott PR-nél is), *„félbemaradt `create`”* (újrahívás); a `:112` (*„Minden parancs megáll …”*) utolsó mondata: a zár eredményfájl nélkül, a review-ággal is áll — a félbemaradt `create` teendője; a `:110`, `:111`, `:113` mérve: nem érintett | `L40-D4`, `L40-D5`, `L40-D3` |
| `docs/{hu,en}/skills-and-agents.md` | `/as-external-review-create` sora (`:30`), `/as-external-review-process` sora (`:31`) | a create: a levétel a ciklus ágáról, a PR a teljes dokumentummal; a process: a zárás őre | `L40-D2`, `L40-D6` |
| `docs/{hu,en}/alespec-sdlc.md` | *Emberi review a tervezésben* (`hu:268`, `en:275`) | mért: nem érintett — „PR a ciklus ágára” igaz marad | `L40-D1` |
| `docs/{hu,en}/centralized-ci.md` | `:40`, `:156`, `:185`, `hu:1138`/`en:1139` | mért: nem érintett — a review-PR forrása és célja nem változik | `L40-D1` |
| `docs/{hu,en}/process-diagram.md` | `ExtRev` csomópont (`:41`) | mért: nem érintett (ág-szintű részletet nem mutat) | `L40-D1` |
| `docs/{hu,en}/plugins.md` | külső review alatt (`:116`) | egy félmondat: a review-ágon a review-pont kimenete a bedolgozás commitjával a PR-be kerül | `L40-D5` |
| `docs/{hu,en}/process-diagram.md` | a DS23.2 csomópont (`:69`, `:172`–`174`) | mért: nem érintett — a diagram a teljes flow-t mutatja, quick-flow nincs benne | `L40-D11` |
| `docs/{hu,en}/conventions.md`, `platform-integration.md` | *Branch = ciklus* (`:39`); a scriptek sora (`:41`) | mért: nem érintett — a ciklus- és a review-ág neve nem változik | `L40-D1` |
| `docs/{hu,en}/skills-and-agents.md` | `/as-add-cycle-before-current` sora (`:32`) | a futó ciklus bármely fázisban állhat, a hiányzó terv nem akadály | `L40-D9` |
| `docs/{hu,en}/alespec-sdlc.md` | *Egy ciklus elé szúrása* (`hu:237`, `en:245`) | ugyanez egy mondatban; a `--dry-run` a futó ciklus dokumentumait is kiírja | `L40-D9` |
| `docs/{hu,en}/full-flow.md` | az előrevett ciklus bekezdése (`:218`) | a futó ciklus bármely fázisban állhat | `L40-D9` |
| `docs/{hu,en}/routes.md` | a sürgős feladat sora (`:22`) | mért: nem érintett (az útvonal nem változik) | `L40-D9` |
| `docs/{hu,en}/troubleshooting.md` | a ciklusszám-sor (`:65`) környéke | új sor: *„az `/as-add-cycle-before-current` azt mondja, terv nélkül nem nyithat”* — nem így van, a script kimenete dönt; új sor: *„gyakorló quick-flow validálás: ERROR: no plan.md”* (régebbi telepítés; frissítés); új sor: *„a quick-flow PR-je a doc-syncet kéri”* (régebbi telepítés; az `--pr-ready` mit mér) | `L40-D9`, `L40-D10`, `L40-D11` |
| `docs/{hu,en}/installation.md` | *Gyakorló mód (`--training-mode`)* (`:93`) | mért: nem érintett — a gyakorló validálás hívása belső részlet; a kör-futtató leírása az `ale-spec-directory-structure.md`-ben | `L40-D10` |
| `docs/{hu,en}/lightweight-flow.md` | *A validálás kötelező* (`hu:153`, `en:152`) | egy mondat: PR-es projektben a validálás után a `/as-create-pr` jön, `08` nélkül — a PR kapuja a szűk doc-sync nyomát nézi | `L40-D11` |
| `docs/{hu,en}/skills-and-agents.md` | `/as-create-pr` sora (`:23`) | bemenet flow-szerint (quick-flow-ban `spec-plan.md`, `08` nélkül); a belépő kapu `--pr-ready` | `L40-D11` |
| `docs/{hu,en}/full-flow.md` | ⑪ `09` sora (`:342`) | mért: nem érintett (a teljes flow PR-útja nem változik) | `L40-D11` |
| `docs/{hu,en}/quality-gates.md` | új bekezdés: *A PR-nyitás kapuja* (`validate-gate-check.py --pr-ready`), a `hu:224` / `en:223` bekezdés (az el nem döntött mező) után; a zár-tábla `/as-create-pr` sora (`hu:215`, `en:214`) mérve | az új `--pr-ready` mód: mit mér flow-nként (a DS23.2 is), mit ad bukáskor | `L40-D11` |
| `docs/{hu,en}/conventions.md` | a fázis-commitok bekezdése (`:101`, a külső review mondatai) | az `external-review-start` fázis (`cycle-NN: 02-review-start` — a levétel commitja a ciklus ágán); a review-ág commitja csak a dokumentumot, az eredményfájlt, a tárgy review-pontjainak kimenetét és a két generált fájlt viszi | `L40-D3`, `L40-D5` |
| `docs/{hu,en}/skills-and-agents.md` | a zár leírása (`:60`) | a zár a review-ággal is (eredményfájl nélkül, félbemaradt `create`) — mérés után változás vagy *„mért: nem érintett”* | `L40-D4` |
| a `grep` többi találata: `docs/{hu,en}/cycle-artifacts.md` `:29`, `:147`, `:151`, `:164`; `full-flow.md` `:190`, `:267`; `skills-and-agents.md` `:13`–`:15`, `:79`; `alespec-sdlc.md` `hu:196` / `en:203`; `ale-spec-directory-structure.md` `:214`, `:232`; `improvements/meta-improve-prompts.md` `:117`–`:119`, `:128`, `:200` | — | mért: nem érintett — a review-ág neve, a PR alapja és a bedolgozás menete nem változik | `L40-D1` |
| `README.md`, `README-HU.md` | — | mért: nem érintett (nincs találat) | `L40-D7` |
| `ale-spec-directory-structure.md` | `external-review-create.md` (`:60`), `external-review-process.md` (`:61`), `external-review-input.md` (`:114`), `phase-commit.py` (`:176`), `external-review-check.py` (`:212`) | a levétel a ciklus ágáról; a `start` alparancs; az `external-review-start` fázis és a szűkített stage; a zár és a `close` őre | `L40-D2`, `L40-D3`, `L40-D4`, `L40-D5` |
| `ale-spec-directory-structure.md` | `main-ahead-check.py` (`:178`), `cycle-status.py` (`:218`) | a zár a review-ággal, a félbemaradt `create`; a review alatti kiírás (*„külső review alatt, a review-ágon”*) | `L40-D4` |
| `ale-spec-directory-structure.md` | `add-cycle-before-current.md` (`:62`), `cycle-renumber.py` (`:217`) | a futó ciklus dokumentumai a kimenetben, a hiányzó terv nem akadály | `L40-D9` |
| `ale-spec-directory-structure.md` | `training-validate-loop.md` (`:130`), `training-round.py` (`:175`) | a flow a ciklusból; az ellentmondó `--flow` | `L40-D10` |
| `ale-spec-directory-structure.md` | `09a-create-pr.md` (`:55`), `validate-gate-check.py` (`:204`) | a `--pr-ready` belépő, a quick-flow ág; a hívók közé a `09a` | `L40-D11` |
| `improvements/framework-development.md` | 6.6, az end-to-end futás 6. ága (`:258`) | a ciklus ágán review alatt nincs `spec.md`, a PR diffjében a teljes `spec.md`, a zárás után a review-ág törölve | `L40-D8` |
| `improvements/meta-improve-prompts.md` | a skill-lista `as-external-review-create` sora (`:29`), a prompt-tábla sora (`:101`), a `phase-commit.py` sora (`:183`), az `external-review-check.py` sora (`:203`), az `external-review-input.md` sora (`:249`) | a levétel, a `start`, az `external-review-start` fázis, a változás-őr | `L40-D1`, `L40-D3`, `L40-D5` |
| `improvements/meta-improve-prompts.md` | a skill-lista `as-external-review-process` sora (`:30`), a prompt-tábla sora (`:102`) | a `close` őre (a levételtől mérve, beolvasztott PR-nél is) | `L40-D5`, `L40-D6` |
| `improvements/meta-improve-prompts.md` | `main-ahead-check.py` (`:175`), `cycle-status.py` (`:195`) | a zár a review-ággal; a review alatti kiírás | `L40-D4` |
| `improvements/meta-improve-prompts.md` | `as-add-cycle-before-current` (`:33`), a prompt-tábla sora (`:103`), a `cycle-renumber.py` sora (`:180`) | a futó ciklus dokumentumai, nem akadály | `L40-D9` |
| `improvements/meta-improve-prompts.md` | — (a `training-round.py`-nak nincs sora — mérve) | mért: nem érintett | `L40-D10` |
| `improvements/meta-improve-prompts.md` | a `09a` prompt-sora (`:126`), a `validate-gate-check.py` sora (`:166`) | a `--pr-ready` mód (a DS23.2 is flow-szerint), a quick-flow PR | `L40-D11` |
