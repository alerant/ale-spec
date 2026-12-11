---
name: as-external-review-create
description: "(descriptions.json)"
output:
  - "<a ciklus ága>--review-<fázis> — a review-ág, a fázis piszkozatának commitjával"
  - "a ciklus ágára nyitott PR (GitLabon MR)"
  - "specs/cycle-NN-<name>/external-review/pr-<N>-<spec|plan>.md — a kivonat-fájl fejléce (Várakozik)"
next: as-external-review-process
scripts:
  - "scripts/main-ahead-check.py — a belépő"
  - "scripts/external-review-check.py — can-create: a feltételek és a célfázis"
  - "scripts/phase-commit.py — a piszkozat és a fejléc commitja (--phase external-review)"
---
# External review create — PR / MR a spec vagy a terv piszkozatára
<!-- INCLUDE:lang/output-language.md#output-language -->

Ez **nem fázis**, hanem segédparancs: a teljes folyamat `02`, `03a` vagy `03b` fázisának **kész, de még nem készre állított** piszkozatára külső review-t kér — egy review-ágról PR-t (GitLabon MR-t) nyit a ciklus ágára. **Amíg a PR-t valaki más el nem fogadta, a fázis nem zár** (a záró commitot a `phase-commit.py` megtagadja). Minden más helyzetben a kérést **elutasítod**, okkal — a feltételeket a script méri, nem te. Ha a felhasználó nem kér review-t, a fázis a mai úton zár; ez a skill opt-in.

> **Kontextus-ellenőrzés: itt NINCS.** A skillt jellemzően a fázis végén, ugyanabban a munkamenetben hívják.

---

## Kemény szerződés — mit tehetsz

| Művelet | Szabad? |
|---|---|
| Átváltás a review-ágra (`<a ciklus ága>--review-<fázis>`), vagy annak létrehozása a ciklus ágáról | ✅ igen |
| A fázis piszkozatának és a kivonat-fájl fejlécének commitja — csak a `phase-commit.py --phase external-review` hívással | ✅ igen |
| A ciklus ágának push-a (csak fast-forward), a review-ág push-a | ✅ igen |
| A PR / MR megnyitása a ciklus ágára | ✅ igen — külön megerősítés nélkül: a skill hívása a döntés |
| A dokumentum (`spec.md`, `plan.md`) tartalmának vagy **státuszának** átírása, a fázis lezárása | ⛔ **TILOS** |
| A PR beolvasztása, jóváhagyása, `--force` push | ⛔ **TILOS** — az elfogadás a reviewer dolga |
| Belépés bármelyik fázisba a végén | ⛔ **TILOS** — átadod a szót |

<!-- INCLUDE:shared/path-format.md -->

---

## 1. A belépő és a feltételek

<!-- INCLUDE:shared/python-cmd.md -->

A ciklus a mostani ágból adódik (a ciklus ága vagy a review-ága); ha nem egyértelmű, kérdezd meg. Elsőként a belépő:

```bash
python3 <platform-scripts-mappa>/main-ahead-check.py --skill as-external-review-create --cycle specs/<a ciklus mappája>
```

`exit 1` → **STOP**: a kimenetét szó szerint írd ki, a benne álló paranccsal. `exit 2` → **STOP**: a kiírt ok.

Utána a feltételek — **egyetlen hívás**, a célfázist is ez adja (a skillnek nincs fázis-argumentuma: a dokumentumok állapotából derül ki, hol tart a ciklus):

```bash
python3 <platform-scripts-mappa>/external-review-check.py can-create --cycle specs/<a ciklus mappája> --json
```

- `exit 1` → **elutasítás**: az `error` szövegét szó szerint add tovább, és állj meg. Az ok lehet: quick-flow ciklus (a teljes folyamatra váltást ajánlja), nem GitHub / GitLab szolgáltató, verziókezelő nélküli projekt, nincs még piszkozat, a dokumentum már készre állítva, nyitott kérdés vagy feltevés, bukó zárókapu, már nyitott review, nyitott tétel az előző review kivonatában, a `HEAD` nem a ciklus ága, commit nélküli változás a ciklus mappáján és a roadmapon kívül, nincs `origin`, a távoli ciklus-ág előrébb jár. A javítás nem a te dolgod — **kivéve a commit nélküli változást:** ott a hibaszöveg után ajánld fel, hogy commitolod őket az aktuális ágon (ez az ajánlás; a tárgy `cycle-NN: munka a külső review előtt`), vagy félreteszed (`git stash`); a felhasználó igenjére tedd meg, és futtasd újra a `can-create`-et.
- `exit 2` → **STOP**: a mérés nem futott le (a kiírt ok).
- `exit 0` → a JSON mezői: `phase` (a célfázis: `02` · `03a` · `03b`), `subject` (`spec` | `plan`), `cycle_branch`, `review_branch`, `on_review_branch`, `previous` (az előző, lezárt review kivonat-fájlja és állapota, vagy `null`), `remote_has_cycle_branch`.

## 2. A review-ág és a piszkozat commitja

1. **Az ág:**
   - `on_review_branch: true` → maradsz (egy elutasított review után itt dolgoztad át a piszkozatot);
   - különben, ha a helyi review-ágon van a ciklus ágán nem álló commit (`git log --oneline <cycle_branch>..<review_branch>` nem üres) → `git switch <review_branch>`; ha a git a munkafa miatt megtagadja, **állj meg**, és kérdezd meg a felhasználót;
   - különben `git switch -C <review_branch>` — az ág a ciklus ágáról indul, a munkafa piszkozata vele megy.
2. **A piszkozat commitja:**

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase external-review --review-of <phase> --cycle specs/<a ciklus mappája>
   ```

   A tárgy `cycle-NN: <phase>-review`. Ha a script azt mondja, nincs mit commitolni (a piszkozat már commitolva van), menj tovább; más `exit 1`-nél a kimenet teendőjét hajtsd végre (például egy, a ciklus mappáján kívüli fájl), és hívd újra.

## 3. Push és a PR

1. **A ciklus ága** a távolira: `git push origin <cycle_branch>` — csak fast-forward, `--force` soha (a `03a` / `03b` review-jánál így a `02` záró commitja is fent van, és a PR alapja a távolin létezik).
2. **A review-ág:** `git push -u origin <review_branch>`.
3. **A PR / MR** a ciklus ágára — a cím és a leírás a sablonból, kitöltve (a leírás egy ideiglenes fájlba, a ciklus mappáján kívül — például a rendszer ideiglenes mappájába —, mert a commitba nem kerül):

   <!-- INCLUDE:lang/external-review-create.md#pr-cim -->

   ```md
   <!-- INCLUDE:lang/external-review-create.md#pr-leiras -->
   ```

   - **GitHub:** `gh pr create --base <cycle_branch> --head <review_branch> --title "<cím>" --body-file <a leírás fájlja>`
   - **GitLab:** `glab mr create --source-branch <review_branch> --target-branch <cycle_branch> --title "<cím>" --description "$(cat <a leírás fájlja>)" --yes` (a `--yes` nélkül a `glab` interaktívan kérdezne)

   A kimenet a PR / MR URL-je; a szám (`<N>`) az URL vége. Ha a hívás bukik (nincs bejelentkezés, nincs jog), **állj meg**: a kimenetet add tovább — a review-ág és a commitok maradnak, a hívás megismételhető.

## 4. A kivonat-fájl

A PR száma csak most ismert — a fájl most születik, ideiglenes név nélkül: `specs/<a ciklus mappája>/external-review/pr-<N>-<subject>.md`, ebből a sablonból (a **<field:f_er_previous>** mezőben a `previous`, ha van) — lehet, hogy az `external-review/` mappa még nem létezik: előbb hozd létre (`mkdir -p`):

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

**No-VCS projektben, Bitbucket- vagy Lokális szolgáltatóval és quick-flow ciklusban** a skill nem fut: a `can-create` elutasít, és a fázis a mai úton zár.
