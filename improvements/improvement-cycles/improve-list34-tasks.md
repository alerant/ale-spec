# `improve-list34` — A telepítés kipróbálása a validálásban: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list34.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list34` (a `main` `90ed050`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág, lista, feladatlista, a mért állapot (2026-11-29, a `brainstorm: 14` alapján)

## B. Specifikáció

- [x] `Q1` — a projekt-szintű PS1 a telepítést nem érintő ciklusban (a: marad)
- [x] `Q2` — a `03a` / `quick-flow` kérdésének ajánlása (a: mindig `igen`)
- [x] `Q3` — a `09` ciklusvégi deploy kötelező marad-e (a: marad)
- [ ] validálás (`/asdev-validate-improvement improve-list34`)

## C. Végrehajtás

- [ ] `P1` — a scriptek (`doc_parsers`, `run-tests.py`, `validate-gate-check.py`) és a lang-kulcsok
- [ ] `P2` — `analyze-gate-check.py` (`DA1`–`DA4`)
- [ ] `P3` — T0-esetek
- [ ] `P4` — a promptok (`hu`, `en`), a quick-flow mérete
- [ ] `P5` — a dokumentáció, a meta-prompt
- [ ] `P6` — záró söprés, a kör tesztje

## D. Beolvasztás

- [ ] merge a `main`-be, `chore: improvement-status`
- [ ] release-döntés (MAJOR: új kötelező tervmező)
