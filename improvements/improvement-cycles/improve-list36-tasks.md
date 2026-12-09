# `improve-list36` — `./alespec`: a projekt-beállítás és a plugin-kezelés scriptből: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list36.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list36` (a `main` `d61e1d9`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág, lista, feladatlista, a mért állapot (2026-12-07; forrás: a 17-es ötletelés)

## B. Specifikáció

- [x] `Q1` — az alapértelmezett ágens választásának helye (fejlesztőnként, nem követett)
- [x] `Q2` — `setup` = új példány, `update` = meglévő paraméterei, nincs `add`
- [x] `Q3` — a build-hiányok ebben a körben; felismerés + `planned` állapot, a fájlokat az első ciklus építi
- [x] `Q4` — a vékony skill célmérete: ≤ 500 sor telepítve (validálás)
- [x] `Q5` — Codex-ág (`codex exec`), a modell a `ci_agent` (validálás)
- [x] `Q6` — a `Munkakönyvtár` oszlop mindkét táblában (validálás)
- [x] `Q7` — a verzió-szinkron kis tábla (validálás)
- [x] validálás (`/asdev-validate-improvement improve-list36`): 1. kör: 23 lelet, 19 javítva, 4 → `Q4`–`Q7`; 2. kör: 10 lelet, javítva

## C. Végrehajtás

- [x] `P1` — `./alespec` + `alespec.ps1`, `alespec_cli.py`, az 1. szint parancsai
- [x] `P2` — `setup.json` a 14 kódra, `plugin_loader.py validate`, `setup_plugin.md` törölve
- [x] `P3` — a plugin-motor és a nyolc parancs
- [x] `P4` — az alapértelmezett ágens, `agent_call.py`, M8–M10, az M9 mérése
- [x] `P5` — `doctor`, `secrets`, `test` (`latest.json` a `run-tests.py`-ban)
- [x] `P6` — a beállítás motorja (`setup-engine.py`)
- [x] `P10` — modul-felismerők, munkakönyvtár, stack-alapértékek, `planned` build-sorok, formátum `9` (a `P6` után)
- [x] `P7` — a vékony `/as-project-setup`, a plugin-ág törlése, a 30 hivatkozás
- [x] `P8` — a tesztek összefésülése, a referencia-manifest
- [x] `P9` — a dokumentáció maradéka, a régi fogalmak söprése
- [x] a keret-teszt (`--auto --plan`) — elmaradt a Felhasználó döntésével (2026-12-09); az utolsó teljes T0 zöld: 714 eset (`20261208T114902Z-dev`)

## C2. Elfogadási próbák

- [x] `E1` — `./alespec help` / `alespec.ps1 help` `exit 0`; Python nélkül `exit 2`
- [x] `E2` — `plugin setup jira --answers` → három példány, azonos titok-nevek
- [x] `E3` — 14 kód `validate` `exit 0`, nincs `setup_plugin.md`; régi kódra a teendő
- [x] `E4` — `enable|disable|rename|delete`; a `delete` megerősítéssel
- [x] `E5` — az alapértelmezett ágens kérdése, `--default-agent`, `agent.local.env` kihagyva
- [x] `E6` — M8 tartaléka ál-ágenssel
- [x] `E7` — `./alespec test unit` → `results.json` + `latest.json`
- [x] `E8` — `doctor` hiányos / ép telepítésen; `secrets` érték nélkül
- [x] `E9` — `setup-engine.py` üres fixture-ön, megszakítás és folytatás
- [x] `E10` — telepített `as-project-setup` ≤ 500 sor; a régi fogalmak grepje
- [x] `E11` — `lang-parity-check.py` (alap, `--strict`) zöld; a keret-teszt (`--auto --plan`) elmaradt a Felhasználó döntésével
- [x] `E12` — almappás Angular + Maven: munkakönyvtárak, a verzió-szinkron két sora
- [x] `E13` — üres repó: `planned` sorok, a `07` / `09` kapuja, `f_builds_build`, `as-quick-flow` ≤ 445 sor
- [x] `E14` — `8` → `9` `upgrade --apply`; `upgrade` nélkül `exit 1`
- [x] `E15` — `plugin update --set` csak a megadott kulcsot írja át
- [x] `E16` — M9 / M10 tartaléka ál-ágenssel; a Codex `codex exec` parancsa
- [x] `E17` — az 1. szintű parancsok és az `agent set` egy-egy hívása
- [x] `E18` — egymodulos fixture stackenként; ismeretlen stack
- [x] `E19` — a `plan.md` `Munkakönyvtár` oszlopa; a régi terv a gyökérből fut

## D. Beolvasztás

- [x] merge a `main`-be, `chore: improvement-status`
- [x] kiadás: nincs — a Felhasználó döntése (2026-12-09)
