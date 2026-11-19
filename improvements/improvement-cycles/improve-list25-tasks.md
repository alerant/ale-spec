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
- [x] `Q2` — (validálás #4) a három betűs választó (2026-11-18: (a), angol betűk — `L25-D9`)
- [x] validálás (`/asdev-validate-improvement improve-list25`; két kör: 15 + 10 lelet, 24 javítva, 1 → `Q2`)

## C. Végrehajtás

- [x] P3 — `install-helper.py`: a konzol-kimenet angolul, `load_status_keys(lang=)`; `alespec-version.py` `format_line`/`head_of(lang=)` + T0-eset `alespec-version/format-line-lang`; a helpert idéző T1/T1′ elvárások; `--level 0 --accept` (`L25-D8`)
- [x] P1 — `install.sh` + `install.bats`: a felület, `[y/N]`, a 3 választó (`L25-D9`), a `@case` sorok, a régi `i` és választó-betű esete
- [x] P2 — `install.ps1` + `install.Tests.ps1`: ugyanez (az ékezet nélküli súgó is), a `'i'` bemenetek `'y'`-ra, a választók öt bemenete, az esetek párja
- [x] P4 — az őr: `helpers.bash` csomagoló (bash-beépítettel, abszolút utakkal) + `teardown()`, a T1-080 archív futása, `Invoke-Install`; a negatív próba a Naplóba
- [x] P5 — dokumentáció (9. szakasz), `framework-development.md`, meta-prompt
- [x] E1 — próba-telepítések (4 nyelvpár, `--uninstall`, `--help`, `-Help`): 0 ékezetes sor, a szólista 0
- [x] E2 — a megmaradt ékezetes / szólistás kódsorok minősítve a Naplóban
- [x] E3 — az igen/nem és a választó kérdések régi alakja 0, a régi válaszok esetei
- [x] E4 — az őr negatív próbája (piros, majd zöld)
- [x] E5 — `T0/completeness` zöld
- [x] E6 — a referencia-jegyzékben csak az `alespec-version.py` 24 sora; az `/as-version` kimenete bájtra azonos
- [x] E7 — a `PLAN …` sor bájtra azonos
- [x] E8 — doksi-söprés és a négy kapu zöld
- [x] E9 — `improvements/install.sh` változatlan
- [x] a kör végi keret-teszt (`--auto --plan`), a futás azonosítója a Naplóba

## D. Beolvasztás

- [x] merge a `main`-be, `chore: improvement-status`
- [x] release-döntés (2026-11-19: most nincs kiadás)
