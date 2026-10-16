# `list23.8` — a PR megnyitása egyetlen CI-futást indítson: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.8.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23.8` (a `main` `4b5f9bb`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítve, a sorszám (`next-number --under 23` → `23.8`), az ág (2026-10-16)
- [x] a lista és a `-tasks.md` a két demó-futásból, a `09a` és a `cycle-status.py` mérésével (2026-10-16)
- [x] a felvételi commit (`docs: improve-list23.8 — felvétel`), benne a Felhasználó `improvements/jegyzet.md`-je

## B. Specifikáció

- [ ] `Q1` — a javítás iránya: a commit a PR-nyitás elé / `[skip ci]` / mindkettő
- [ ] a döntések, a csomagok, a próbák, a tesztelés és a dokumentáció kitöltése
- [ ] a validálás (`/asdev-validate-improvement improve-list23.8`)

## C. Végrehajtás

*(a specifikáció lezárása után)*

## D. Beolvasztás

- [ ] `can-merge`, merge a `main`-be, `chore: improvement-status`
- [ ] release-döntés
- [ ] **a Felhasználó lépése:** a demó workflow-ja (`ALESPEC_REPO_REF: main`, „A PR ciklusa” a kör elé) és a helyi újratelepítés; egy PR-nyitás egyetlen futással
