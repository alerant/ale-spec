# `improve-list36` — `./alespec`: a projekt-beállítás és a plugin-kezelés scriptből: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list36.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list36` (a `main` `d61e1d9`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág, lista, feladatlista, a mért állapot (2026-12-07; forrás: a 17-es ötletelés)

## B. Specifikáció

- [ ] `Q1` — az alapértelmezett ágens választásának helye (követett / fejlesztőnkénti)
- [ ] `Q2` — legyen-e `./alespec plugin update`
- [ ] validálás (`/asdev-validate-improvement improve-list36`)

## C. Végrehajtás

- [ ] `P1` — `./alespec` + `alespec.ps1`, `alespec_cli.py`, az 1. szint parancsai
- [ ] `P2` — `setup.json` a 14 kódra, `plugin_loader.py validate`, `setup_plugin.md` törölve
- [ ] `P3` — a plugin-motor és a nyolc parancs
- [ ] `P4` — az alapértelmezett ágens, `agent_call.py`, M8–M10, az M9 mérése
- [ ] `P5` — `doctor`, `secrets`, `test` (`latest.json` a `run-tests.py`-ban)
- [ ] `P6` — a beállítás motorja (`setup-engine.py`)
- [ ] `P7` — a vékony `/as-project-setup`, a plugin-ág törlése, a 30 hivatkozás
- [ ] `P8` — a tesztek összefésülése, a referencia-manifest
- [ ] `P9` — a dokumentáció maradéka, a régi fogalmak söprése
- [ ] a keret-teszt (`--auto --plan`) zöld, a Naplóba

## D. Beolvasztás

- [ ] merge a `main`-be, `chore: improvement-status`
- [ ] kiadás: MAJOR (`L36-D11`), a Felhasználó döntésével
