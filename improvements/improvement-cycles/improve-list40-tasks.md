# `improve-list40` — Külső review: a PR a teljes dokumentumot mutassa: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list40.md` tételeinek állapota. `[x]` = kész, `[ ]` = teendő.
> Branch: `improve-list40` (a `main` `fbdb2efa`-ról). A végrehajtás csak a validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítése, a szám (`next-number` → 40), az ág (`improve-list40`)
- [x] a mért állapot (2. szakasz) és a felépítés scratchpad-próbája (2.4)
- [x] a lista és a feladatlista, felvételi commit

## B. Specifikáció

- [x] `Q1` — főszám vagy alszám → `improve-list40`
- [x] `Q2` — a megoldás iránya → review-alap ág (`L40-D1`)
- [ ] validálás (`/asdev-validate-improvement improve-list40`)

## C. Végrehajtás

- [ ] `P1` — `external-review-check.py` (`base`, `close`, `reject`, `lock`) és `phase-commit.py` (`external-review-base`), T0 esetek
- [ ] `P2` — `cycle-open.py`, `ci-run-review-merge.sh` szűrő, T0 esetek
- [ ] `P3` — a két skill és a PR leírás-sablonja (hu/en), az end-to-end futás 6. ága
- [ ] `P4` — a dokumentáció (9. szakasz), mindkét nyelven

## D. Beolvasztás

- [ ] beolvasztás a `main`-be (`can-merge`)
- [ ] `chore: improvement-status`
- [ ] kiadási döntés
