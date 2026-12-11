---
name: as-external-review-create
description: "(descriptions.json)"
output:
  - "<a ciklus ága>--review-<02|03b> — a review-ág, rajta a dokumentum (a ciklus ágáról a review idejére lekerül: cycle-NN: <02|03b>-review-start)"
  - "a ciklus ágára nyitott PR (GitLabon MR)"
  - "specs/cycle-NN-<name>/<spec|plan>-pr-result-<N>.md — az eredményfájl fejléce (Várakozik)"
  - "spec.md / plan.md státusz: <status:under_review>"
next: as-external-review-process
scripts:
  - "scripts/main-ahead-check.py — a belépő"
  - "scripts/external-review-check.py — can-create: a feltételek és a célfázis; start: a levétel, a review-ág és a dokumentum commitja"
  - "scripts/phase-commit.py — az eredményfájl fejlécének commitja (--phase external-review)"
---
# External review create — PR / MR a spec-re vagy a teljes tervre
<!-- INCLUDE:lang/output-language.md#output-language -->

Ez **nem fázis**, hanem segédparancs: a **kész, de még nem készre állított** spec-re (`02`), vagy a **teljes tervre** (a kód-terv és a teszt-terv együtt, a `03b` végén, amikor a terv egyébként `<status:ready_for_tasks>` lenne) külső review-t kér — egy review-ágról PR-t (GitLabon MR-t) nyit a ciklus ágára. **Innentől a ciklus zárva**, amíg a kör nem zárul: más parancs nem fut benne, csak a review feldolgozása (`/as-external-review-process`) viszi tovább — a kolléga a szolgáltatónál kommentel és jóváhagy, te a felhasználóval végigmész a megjegyzéseken, a javítások ugyanabba a PR-be kerülnek, és a jóváhagyás után a process olvasztja be a PR-t és zárja a fázist. Minden más helyzetben a kérést **elutasítod**, okkal — a feltételeket a script méri, nem te. Ha a felhasználó nem kér review-t, a fázis a szokásos úton zár; ez a skill opt-in.

> **Kontextus-ellenőrzés: itt NINCS.** A skillt jellemzően a fázis végén, ugyanabban a munkamenetben hívják.

---

## Kemény szerződés — mit tehetsz

| Művelet | Szabad? |
|---|---|
| A dokumentum levétele a ciklus ágáról, a review-ág (`<a ciklus ága>--review-<02 \| 03b>`), a dokumentum **<field:f_status>** sora → `<status:under_review>` és a commitjaik — csak az `external-review-check.py start` hívással | ✅ igen — a dokumentumban ez az egyetlen változás |
| Az eredményfájl fejlécének commitja — csak a `phase-commit.py --phase external-review` hívással | ✅ igen |
| A review-ág pusholása (a ciklus ágát a `start` pusholja, csak fast-forwarddal) | ✅ igen |
| A PR / MR megnyitása a ciklus ágára | ✅ igen — külön megerősítés nélkül: a skill hívása a döntés |
| A dokumentum tartalmának átírása, a fázis lezárása | ⛔ **TILOS** |
| A PR beolvasztása vagy jóváhagyása, `--force` push | ⛔ **TILOS** — a jóváhagyás a kollégáé, a beolvasztás a processé |
| A végén bármely fázisba lépés | ⛔ **TILOS** — átadsz |

<!-- INCLUDE:shared/path-format.md -->

---

## 1. A belépő és a feltételek

<!-- INCLUDE:shared/python-cmd.md -->

A ciklus az aktuális ágból adódik; ha nem egyértelmű, kérdezz. Előbb a belépő:

```bash
python3 <platform-scripts-mappa>/main-ahead-check.py --skill as-external-review-create --cycle specs/<a ciklus mappája>
```

`exit 1` → **STOP**: a kimenetét szó szerint írd ki, a benne álló paranccsal. `exit 2` → **STOP**: a kiírt ok.

Utána a feltételek — **egyetlen hívás**, a célfázist is ez adja (a skillnek nincs fázis-argumentuma: a dokumentumok állapotából derül ki, hol tart a ciklus):

```bash
python3 <platform-scripts-mappa>/external-review-check.py can-create --cycle specs/<a ciklus mappája> --json
```

- `exit 1` → **elutasítás**: az `error` szövegét szó szerint add tovább, és állj meg. Az ok lehet: quick-flow ciklus (a teljes folyamatra váltást ajánlja), nem GitHub / GitLab szolgáltató (Azure DevOps, Bitbucket, Lokális: ott a külső review nem támogatott), verziókezelő nélküli projekt, még nincs piszkozat, a dokumentum már készre állítva, a terv még nem teljes (a terv csak egészben, a teszt-terv után mehet review-ra), nyitott kérdés vagy feltevés, bukó zárókapu, már élő review, az előző review eredményfájljában nyitott tétel, a `HEAD` nem a ciklus ága, commit nélküli változás a ciklus mappáján és a roadmapon kívül, nincs `origin`, a távoli ciklus-ág előrébb jár. A javítás nem a te dolgod — **kivéve a commit nélküli változást:** ott a hibaszöveg után ajánld fel, hogy commitolod őket az aktuális ágon (ez az ajánlás; a tárgy `cycle-NN: munka a külső review előtt`), vagy félreteszed (`git stash`); a felhasználó igenjére tedd meg, és futtasd újra a `can-create`-et.
- `exit 2` → **STOP**: a mérés nem futott le (a kiírt ok).
- `exit 0` → a JSON mezői: `phase` (a célfázis: `02` · `03b`), `subject` (`spec` | `plan`), `doc`, `cycle_branch`, `review_branch`, `previous` (az előző, lezárt review eredményfájlja és állapota, vagy `null`), `remote_has_cycle_branch`, `under_review` (a státusz értéke), `resume`. **`resume: true`**: egy korábbi kérés félbemaradt (a dokumentum már lekerült a ciklus ágáról, eredményfájl még nincs) — mondd ki egy mondatban, és menj tovább a 2. szakasszal: a `start` onnan folytatja, ahol megállt, második review-ágat nem nyit.

## 2. A review-ág — egyetlen hívás

```bash
python3 <platform-scripts-mappa>/external-review-check.py start --cycle specs/<a ciklus mappája> --json
```

A script ebben a sorrendben dolgozik, és a már kész lépést kihagyja: (1) a ciklus ágán **leveszi a dokumentumot** (`cycle-NN: <phase>-review-start` — a dokumentum a munkafában marad, a ciklus mappájának többi függő változása ezzel a committal megy); (2) a ciklus ágát pusholja (csak fast-forward); (3) innen nyitja a review-ágat, és visszarakja rá a dokumentumot; (4) a **<field:f_status>** sort `<status:under_review>`-ra állítja, és commitol (`cycle-NN: <phase>-review`). A sorrend a lényeg: a PR a közös őstől mér, és mivel ott a dokumentum már nincs meg, **a PR a teljes dokumentumot mutatja, új fájlként** — nem csak a legutóbbi változást. A review idejére a ciklus ágán nincs `<spec.md | plan.md>`: ez szándékos, a beolvasztás hozza vissza.

- `exit 1` → **STOP**: az `error` szövegét szó szerint add tovább (például a push elbukott, vagy a `HEAD` nem a ciklus ága). A hívás megismételhető — onnan folytatja, ahol megállt.
- `exit 2` → **STOP**: a kiírt ok.
- `exit 0` → a JSON: `phase`, `subject`, `doc`, `cycle_branch`, `review_branch`, `previous`, `resumed` (`true`: egy félbemaradt kérés folytatódott), `result_file`, `under_review`. A `HEAD` most a review-ág. Kézzel nem commitolsz, és a dokumentum tartalmához nem nyúlsz.

## 3. Push és a PR

1. **A review-ág:** `git push -u origin <review_branch>` (a ciklus ága már a távolin van: a `start` pusholta).
2. **Van-e már PR?** Egy félbemaradt kérésnél (`resumed: true`) a PR már megnyílhatott: **GitHub:** `gh pr list --head <review_branch> --state open --json number,url`; **GitLab:** `glab mr list --source-branch <review_branch>`. Ha van, a száma és az URL-je az övé — újat nem nyitsz, a 4. szakasz jön.
3. **A PR / MR** a ciklus ágára — a cím és a leírás a sablonból, kitöltve (a leírás egy ideiglenes fájlba a ciklus mappáján kívül — például a rendszer ideiglenes mappájába —, mert nem kerül a commitba):

   <!-- INCLUDE:lang/external-review-create.md#pr-cim -->

   ```md
   <!-- INCLUDE:lang/external-review-create.md#pr-leiras -->
   ```

   - **GitHub:** `gh pr create --base <cycle_branch> --head <review_branch> --title "<cím>" --body-file <a leírás-fájl>`
   - **GitLab:** `glab mr create --source-branch <review_branch> --target-branch <cycle_branch> --title "<cím>" --description "$(cat <a leírás-fájl>)" --yes` (`--yes` nélkül a `glab` interaktívan kérdezne)

   A kimenet a PR / MR URL-je; a szám (`<N>`) az URL vége. Ha a hívás elbukik (nincs bejelentkezés, nincs jogosultság), **állj meg**: add tovább a kimenetet — a review-ág és a commitok maradnak, a hívás megismételhető.

## 4. Az eredményfájl

A PR száma csak most ismert — a fájl most születik, ideiglenes név nélkül, **a ciklus mappájában**: `specs/<a ciklus mappája>/<subject>-pr-result-<N>.md`, ebből a sablonból (a **<field:f_er_previous>** mezőben a `previous`, ha van):

```md
<!-- INCLUDE:lang/external-review.md#kivonat-fejlec -->
```

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase external-review --review-of <phase> --pr <N> --cycle specs/<a ciklus mappája>
git push origin <review_branch>
```

A tárgy `cycle-NN: <phase>-review (PR #<N>)`.

## 5. Záró üzenet

<!-- INCLUDE:lang/external-review-create.md#zaro-uzenet -->

**No-VCS projektben, Azure DevOps, Bitbucket vagy Lokális szolgáltatóval és quick-flow ciklusban** a skill nem fut: a `can-create` elutasít, és a fázis a szokásos úton zár.
