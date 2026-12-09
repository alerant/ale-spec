# `improve-list37` — a telepítő ismeri a gépen lévő telepítéseket: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list37.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list37` (a `main` `0c974e2`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág, lista, feladatlista, a mért állapot (2026-12-09)

## B. Specifikáció

- [x] `Q1` — régi telepítés: pipálhatatlan sor
- [x] `Q2` — a lista az utolsó útvonalból indul, gyűlik
- [x] `Q3` — a klón `history` fájlja, csak útvonalak
- [x] `Q4` — ütközés: kihagyja, összesít
- [x] `Q5` — újabb verzió: jelölve, nincs kipipálva
- [x] `Q6` — a 3-as pontban egy ágens
- [x] `Q7` — közös Python segéd
- [x] `Q8` — szkriptből `--update-all`
- [x] `Q9` — Esc / `b` vissza, `q` kilép
- [x] `Q10` — a `--path`-szal indított is a listára kerül
- [x] `Q11` — korábbi telepítés = élő projekt a listán
- [ ] validálás (`/asdev-validate-improvement improve-list37`)

## C. Végrehajtás

- [ ] `P1` — `install-helper.py`: a lista, a felderítés, az alparancsok
- [ ] `P2` — `install.sh`: a nyitó kérdés, a 2-es fa, a 3-as választás, `--update-all`
- [ ] `P3` — `install.ps1` ugyanígy
- [ ] `P4` — tesztek (T0, bats, Pester), `ALESPEC_NO_HISTORY`
- [ ] `P5` — dokumentáció
- [ ] a keret-teszt (`--auto --plan`) zöld, a Naplóba

## D. Beolvasztás

- [ ] merge a `main`-be, `chore: improvement-status`
- [ ] kiadás: a Felhasználó döntésével
