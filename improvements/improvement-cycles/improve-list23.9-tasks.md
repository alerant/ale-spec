# `list23.9` — a kódreview és a ciklusvég „kódváltozása”: a keret fájljai és a javító hurok nyoma nem az: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.9.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23.9` (a `main` `ebd5299`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítve, a sorszám (`next-number --under 23` → `23.9`), az ág (2026-10-19)
- [x] a lista és a `-tasks.md` a kiváltó esetből, a reviewer diffjének, a szempontlistának, a telepítési listának és a `pr-round.py`-nak a mérésével (2026-10-19)
- [x] a felvételi commit (`docs: improve-list23.9 — felvétel`)

## B. Specifikáció

- [x] a kimaradó fájlok köre → (a): a telepített keretfájlok és a `conventions.md` (a Felhasználó, 2026-10-19) — `D1`
- [x] `Q1` — a `.alespec-*/` mappák köre → (a): mind kimarad, a `.alespec-hooks/` kivételével (2026-10-19)
- [x] `Q2` — a `pr-round.py` kódváltozás-mérése → (a): ugyanazzal a kizárási listával (2026-10-19)
- [x] bővítés: az issue #11 (`Q3`, `P2b`, `E1c`), a fejléc `Forrás:` sora (2026-10-19)
- [x] az issue #11 `in-progress` címkéje és „felvéve” kommentje (2026-10-19)
- [x] `Q3` — a javító hurok utáni kör bizonyítéka → (a): a kód ujjlenyomata (2026-10-19)
- [x] `Q4` — a `review-diff.py` a plugin `prepare` alakjában → (b): nem, a pluginok most nem téma (2026-10-19)
- [x] `Q5` — a záró teszt hatóköre → (a): a token nélküli T0 + T1 + T1′ (a Felhasználó állandó szabálya) (2026-10-19)
- [x] `Q6` — a telepítő közös fájljai → (c): a diffben maradnak, a keret sorai bennük nem scope creep (2026-10-19)
- [x] `Q7` — a review a munkafát nézi → (a): merge-bázis a munkafával, `--since` a gyors körre (2026-10-19)
- [x] `Q8` — a `review.diff` helye → (b): a kör mappájában, önrejtő `review-input/`, nem commitolódik (2026-10-19)
- [x] `Q9` — az új fájl az ujjlenyomatban → (a): a követett és a nem gitignore-olt új fájlok (2026-10-19)
- [x] `Q10` — a `08` README-jei → (a): az ujjlenyomatból kimaradnak, a `_outside_doc_sync` marad (2026-10-19)
- [x] a validálás (`/asdev-validate-improvement improve-list23.9`): 20 lelet, 14 javítva, 6 → `Q5`–`Q10`; a 2. kör a Felhasználó kérésére elmaradt (2026-10-19)

## C. Végrehajtás

- [x] `P1` — `review-diff.py`, a `validate-steps.md` 2. lépése, az `as-reviewer` és a „Scope fegyelem” + T0 `review-diff/framework-files` — (`E1`, `E2`)
- [x] `P2` — a `pr-round.py` kódváltozás-mérése a keret fájljai nélkül, a `CE2` lista + T0 `pr-round/skip-framework-files` — (`E1b`)
- [x] `P2b` — az issue #11: a javító hurok utáni zöld kör a `fresh`-en és a `skip`-en (a `D6` ujjlenyomata) + T0 `pr-round/fresh-after-fix-loop`, `pr-round/skip-after-fix-loop`, `run-tests/code-fingerprint` — (`E1c`)
- [x] `P3` — a dokumentáció (9. szakasz, mindkét nyelven) és a meta-prompt — (`E3`)
- [x] `P4` — a referencia-jegyzék elfogadása
- [x] `P5` — a záró keret-teszt (T0 + T1 + T1′) — (`E5`)

## D. Beolvasztás

- [x] `can-merge`, merge a `main`-be, `chore: improvement-status`; az issue #11 lezárása (`completed`, komment a merge-SHA-val) — a `can-merge` `--auto` feltételét a Felhasználó oldotta fel (2026-10-19)
- [ ] release-döntés
- [ ] **a Felhasználó lépése:** a demó PR #3 köre újraindítva (a CI a keret `main`-jéről telepít) — a review nem ad leletet a `conventions.md`-re — (`E4`)
