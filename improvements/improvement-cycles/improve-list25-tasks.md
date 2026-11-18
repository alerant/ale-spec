# `list25` — A telepítő angolul beszél: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list25.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list25` (a `main` `32b1ac7`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítése, sorszám (`next-number` → 25), ág `improve-list25`
- [x] a brainstorm (`improvements/brainstorm/12-install-angolositas.md`) tényei újramérve a `main` `32b1ac7`-on
- [x] a lista és a `-tasks.md`, a Dokumentáció (9.) és a Tesztelés (6.1) szakasszal
- [x] felvételi commit (`docs: improve-list25 — felvétel`)

## B. Specifikáció

- [x] `Q1` — a három, ma a projekt nyelvét követő kimeneti sor (2026-11-18: (a), mindig angol — `L25-D8`)
- [ ] validálás (`/asdev-validate-improvement improve-list25`)

## C. Végrehajtás

- [ ] P3 — `install-helper.py`: a konzol-kimenet angolul; `alespec-version.py` `format_line(lang=)` + T0-eset (`L25-D8`)
- [ ] P1 — `install.sh` + `install.bats`: a felület, `[y/N]`, a `@case` sorok, a régi `i` esete
- [ ] P2 — `install.ps1` + `install.Tests.ps1`: ugyanez, a `'i'` bemenetek `'y'`-ra, az eset párja
- [ ] P4 — az őr: `helpers.bash` csomagoló + `teardown()`, `Invoke-Install`; a negatív próba a Naplóba
- [ ] P5 — dokumentáció (9. szakasz), `framework-development.md`, meta-prompt
- [ ] a kör végi keret-teszt (`--auto --plan`), a futás azonosítója a Naplóba

## D. Beolvasztás

- [ ] merge a `main`-be, `chore: improvement-status`
- [ ] release-döntés
