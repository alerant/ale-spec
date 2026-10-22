# `improve-list24.2` — a validált kód és a commitolt kód eltérése már a `07`-ben: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list24.2.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list24.2` (a `main` `3723a7e`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítve, az ág létrehozva (`improve-list24.2`)
- [x] a projekt-eset mérve, a mai `main`-en reprodukálva; a mellékhiba mérve (racy index, 7/60)
- [x] a lista és a feladatlista megírva, felvételi commit

## B. Specifikáció

- [x] `Q1` — mi számít validált kódnak nem követett fájl mellett → A (`L24.2-D1`, `L24.2-D2`)
- [ ] validálás (`/asdev-validate-improvement improve-list24.2`)

## C. Végrehajtás

- [ ] `P1` — `framework_files.py`: `.gitignore` nem kód, `tree_fingerprint()`, `copy2`; T0-esetek
- [ ] `P2` — `pr-round.py`, `run-tests.py`, `validate-gate-check.py`, nyelvi kulcsok; T0-esetek
- [ ] `P3` — `phase-commit.py` ujjlenyomat-ellenőrzése a `07` / `validate-quick-flow` záró commitja előtt, `phase-commit.md`; T0-esetek
- [ ] `P4` — promptok: `09-merge-deploy-test.md`, `lang/09-merge.md`, `validate-steps.md`, `validate-quick-flow.md` (hu, en)
- [ ] `P5` — dokumentáció és meta-prompt; kötelező ellenőrzések; keret-teszt a kör tervével

## D. Beolvasztás

- [ ] `can-merge`, merge a `main`-be, `chore: improvement-status`
- [ ] release-döntés
