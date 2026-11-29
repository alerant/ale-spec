# `improve-list33` — Gyakorló mód: `install.sh --training-mode`: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list33.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list33` (a `main` `10245f3`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág, lista, feladatlista, a mért állapot (2026-11-29)

## B. Specifikáció

- [x] `Q1` — a kör sorszáma (`33`)
- [x] `Q2` — a gyakorló változat tartalma (A: gépi kapuk + egy ágens, hurok nélkül)
- [x] `Q3` — a `validate-quick-flow` is (igen)
- [x] `Q4` — újratelepítéskor visszaáll (igen, egy kiírt sorral)
- [x] `Q5` — csak izolált módban (igen; a PR-es lezárás izolált módban lefedett)
- [ ] validálás (`/asdev-validate-improvement improve-list33`)

## C. Végrehajtás

- [ ] `P1` — a telepítő (`install.sh`, `install.ps1`, `install-helper.py`, `alespec-version.py`, `lang-parity-check.py`)
- [ ] `P2` — a gyakorló `05-analyze` (`hu`, `en`)
- [ ] `P3` — a gyakorló `07-validate` (`hu`, `en`)
- [ ] `P4` — a gyakorló `validate-quick-flow` (`hu`, `en`)
- [ ] `P5` — a tesztek (bats + Pester, `T0/training-mode/*`, a tartalmi próba)
- [ ] `P6` — a dokumentáció (quick-start példák, `installation.md`, a 9. szakasz többi sora; meta-prompt, `framework-development.md`)
- [ ] `P7` — záró söprés, `run-framework-test.py --auto --plan`, Napló

## D. Beolvasztás

- [ ] merge a `main`-be (`/asdev-merge-and-release`), `chore: improvement-status`
- [ ] release-döntés
