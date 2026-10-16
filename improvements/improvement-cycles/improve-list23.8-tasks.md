# `list23.8` — a PR megnyitása egyetlen CI-futást indítson: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.8.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23.8` (a `main` `4b5f9bb`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítve, a sorszám (`next-number --under 23` → `23.8`), az ág (2026-10-16)
- [x] a lista és a `-tasks.md` a két demó-futásból, a `09a` és a `cycle-status.py` mérésével (2026-10-16)
- [x] a felvételi commit (`docs: improve-list23.8 — felvétel`), benne a Felhasználó `improvements/jegyzet.md`-je

## B. Specifikáció

- [x] `Q1` — a javítás iránya → (a): a commit a PR-nyitás elé (2026-10-16)
- [x] a döntések, a csomagok, a próbák, a tesztelés és a dokumentáció kitöltése (2026-10-16)
- [ ] a validálás (`/asdev-validate-improvement improve-list23.8`)

## C. Végrehajtás

- [ ] `P1` — a `09a` sorrendje (a ciklus-státusz commitja a push előtt, egy push, a PR után nincs commit) + `T0/static/pr-open-single-push` — (`E1`)
- [ ] `P3` — a dokumentáció (9. szakasz, mindkét nyelven) és a meta-prompt — (`E2`)
- [ ] `P2` — a referencia-jegyzék elfogadása
- [ ] `P4` — a záró keret-teszt (T0 + T1 + T1′) — (`E4`)

## D. Beolvasztás

- [ ] `can-merge`, merge a `main`-be, `chore: improvement-status`
- [ ] release-döntés
- [ ] **a Felhasználó lépése:** a demó workflow-ja (`ALESPEC_REPO_REF: main`, „A PR ciklusa” a kör elé) és a helyi újratelepítés; egy PR-nyitás egyetlen futással
