# `list-speckit-03` — Rövid projekt-beállítás egy jóváhagyással, és a gépies git-lépések scriptbe: feladatlista és állapot

> Az `improvements/improvement-cycles/spec-kit-analysis/improvement-cycles/improve-list-speckit-03.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `speckit-adoption` (a `main` `027bae3`-ról; a kör az `f2d2e56`-on indul). A végrehajtás csak validálás után, a Felhasználó jelére indul. A menetet a `../prompt.md` vezeti.

## A. Felvétel

- [x] vázlat a spec-kit elemzés roadmapjából (2026-10-11)
- [x] `P0`: a kapuk ismerik a spec-kit köröket (`d8f7a3b`)
- [x] `Vázlat` → `Specifikáció alatt`; felvételi commit (2026-10-12)

## B. Specifikáció

- [x] a 2. szakasz újramérése a `speckit-adoption` `f2d2e56`-on; új leletek: a `01`/`02` csak a git-szakaszt olvassa, a munkamód-mezőt senki, nincs formátum-jelölő, 13 skill kézi lezáró commitja, Python-minimum 3.9, cp1252-hibák
- [x] `Q1` → a mag: git (merge-stratégiával, access-próbával), stack, teszt-stack, teszt-futtatás, Sonar, szkennerek; a CI/CD-átállás külön téma (`D1`)
- [x] `Q2` → B-minta a `00`-ban; „még nincs eldöntve” bármelyik nem-mag sorra; a fázis megáll és a `00`-ra irányít (`D1`, `D2`)
- [x] `Q3` → nem visszafelé kompatibilis; a projekt fájljait a felhasználóval javíttatjuk (`D3`, `D9`)
- [x] `Q4` → formátum-jelölő, felismerés a belépőben, `/as-project-setup frissítés` (`D3`)
- [x] `Q5` → `phase-commit.py` minden ciklusmappát lezáró commitra, indokolt kivételekkel (`D8`)
- [x] `Q6` → egy hívás a `phase-close` kimenetével; `OUTSIDE` → `exit 1`, `--keep` (`D8`)
- [x] `Q7` → `git-preflight.py --json` + a `main-ahead-check.py` bővítése (`D7`)
- [x] `Q8` → token nélküli T0-csoport, egy új T3-eset a munka végén (`D13`)
- [x] `FT-01`–`FT-09` egy jóváhagyásban (`D4`–`D6`, `D9`–`D12`)
- [x] a Dokumentáció szakasz grep-méréssel (9.)
- [x] a 6.1 Tesztelés: a `framework-test` blokk; a `--auto --dry-run` hatóköre (teljes mátrix, 998 eset, ~34,1 perc)
- [ ] validálás (`improvement-validator`, `-validation.md`) → `Végrehajtásra kész`

## C. Végrehajtás

- [ ] `P1` — „még nincs eldöntve” érték, formátum-jelölő, közös olvasó, script-olvasók megállása, `f_default_flow` törlése (`D2`, `D3`, `D5`)
- [ ] `P2` — a `00` B-mintával: mag, javasolt-értékes tábla, próbák, minőségellenőrzés, sablon (`D1`, `D3`, `D5`)
- [ ] `P3` — `/as-project-setup frissítés`, hatókör-őr (`D3`, `D4`)
- [ ] `P4` — a fázis belépője: `main-ahead-check.py` bővítése, `context-check` egy hívás, a próza-olvasók megállása (`D2`, `D3`, `D7`)
- [ ] `P5` — `git-preflight.py --json`, a `git-preflight.md` szűkítése (`D7`)
- [ ] `P6` — `cycle-open.py`, a `01`, a `report-bug` és a `02` tartalékának szűkítése (`D6`)
- [ ] `P7` — `phase-commit.py`, minden lezáró commit egy hívásra (`D8`, `D10`)
- [ ] `P8` — `round-log.py --items-file / --findings-file`, `file-writes` szabály (`D9`)
- [ ] `P9` — Python-választás, `<python-cmd>`, közös UTF-8 (`D11`)
- [ ] `P10` — quick-flow (7/o), méret ≤ 445 (`D12`)
- [ ] `P11` — `T0/scripts/*`, T1/T1′ Python-esetek, a T3 új `00`-esete és válaszlapjai; az állapotok újragenerálása a munka végi közös futás előtt (`D13`)
- [ ] `P12` — dokumentáció a 9. szakasz szerint, meta-prompt

## D. Beolvasztás

- [ ] a kör lezárása a közös ágon (`can-merge` a lezárhatóságra), a `main`-be olvasztás a munka végén, a Felhasználó döntésére
- [ ] `chore: improvement-status` a `main`-en
- [ ] kiadás-döntés (MAJOR: a `conventions.md` formátuma nem visszafelé kompatibilis)
