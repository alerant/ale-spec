# `list24` — A keret tesztje: egyetlen olcsó, claude-os végigfutás a platform-mátrix helyett: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list24.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list24` (a `main` `945e9ab`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág (`improve-list24`), lista, `-tasks.md`, a régi `list24`/`list25` tervezet törlése a mappából (Q1), felvételi commit

## B. Specifikáció

- [x] Q1 — a régi `list24`/`list25` tervezet sorsa (2026-10-19)
- [x] Q1′ — a modell: Haiku 5.5, alacsony effort (2026-10-19)
- [x] Q2 — az ágak: 1–5, a hurkok ültetett hibával (2026-10-19)
- [x] Q3 — T0 + T1 + T1′ marad, T2/T3 kimegy (2026-10-19)
- [x] Q4 — a végigfutás csak kérésre (2026-10-19)
- [ ] validálás (`/asdev-validate-improvement improve-list24`)

## C. Végrehajtás

- [ ] P1 — a végigfutás váza és a Haiku-mérés
- [ ] P2 — a lánc és az ágak (ültetett hibák a `05` és a `07` előtt)
- [ ] P3 — a régi rétegek kivezetése (T2, T3, állapotok, `scope.py`), a terv új alakja
- [ ] P4 — a `can-merge` kapu és a fejlesztői skillek
- [ ] P5 — dokumentáció
- [ ] P6 — záró futás (`--auto --plan`, `type: e2e`)

## D. Beolvasztás

- [ ] merge a `main`-be
- [ ] `chore: improvement-status`
- [ ] release-döntés
