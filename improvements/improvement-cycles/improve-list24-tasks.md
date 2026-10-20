# `list24` — A keret tesztje: egyetlen olcsó, claude-os végigfutás a platform-mátrix helyett: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list24.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list24` (a `main` `945e9ab`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág (`improve-list24`), lista, `-tasks.md`, a régi `list24`/`list25` tervezet törlése a mappából (Q1), felvételi commit

## B. Specifikáció

- [x] `Q1` — a régi `list24`/`list25` tervezet sorsa (2026-10-19)
- [x] `Q1′` — a modell: Haiku 5.5, alacsony effort (2026-10-19)
- [x] `Q2` — az ágak: 1–5, a hurkok beültetett hibával (2026-10-19)
- [x] `Q3` — T0 + T1 + T1′ marad, T2/T3 kimegy (2026-10-19)
- [x] `Q4` — a végigfutás csak kérésre (2026-10-19)
- [x] `Q5` — költségkeret: legfeljebb 2 USD a teljes futásra (2026-10-19, validálás #9)
- [x] `Q6` — a `6.1` blokk átírása a `P3`-ban: a régi kulcsok tűrve, 8.5 (2026-10-19, validálás #15)
- [x] validálás (`improve-list24-validation.md`: 22 lelet, 20 javítva, 2 kérdésből döntés)

## C. Végrehajtás

- [x] P1 — a végigfutás váza, a Haiku-mérés és a költség-kivetítés (`E3`)
- [x] P2 — a lánc és az ágak, beültetett hibák a `05` és a `07` előtt (`E4`)
- [x] P3 — a régi rétegek kivezetése (T2, T3, állapotok, `scope.py`), a terv új alakja (`E1`, `E5`, `E7`, `E8`)
- [x] P4 — a `can-merge` kapu és T0-esete, a fejlesztői skillek (`E6`)
- [x] P5 — dokumentáció (`E9`)
- [x] P6 — záró futás (`--auto --plan`, `type: e2e`) (`E2`, `E3`, `E4`)

## D. Beolvasztás

- [x] merge a `main`-be (2026-10-20)
- [x] `chore: improvement-status`
- [x] release-döntés — nincs kiadás (a Felhasználó döntése, 2026-10-20)
