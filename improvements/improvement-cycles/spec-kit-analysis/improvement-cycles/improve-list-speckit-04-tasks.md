# `list-speckit-04` — Kis feladatok, hibák, ötletek; belépés és dokumentáció: feladatlista és állapot

> Az `improvements/improvement-cycles/spec-kit-analysis/improvement-cycles/improve-list-speckit-04.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `speckit-adoption` (a `main` `027bae3`-ról; a kör az `5cdae41`-en indul). A végrehajtás csak validálás után, a Felhasználó jelére indul. A menetet a `../prompt.md` vezeti.

## A. Felvétel

- [x] vázlat a spec-kit elemzés roadmapjából (2026-10-11)
- [x] `P0`: a kapuk ismerik a spec-kit köröket (`d8f7a3b`)
- [x] `Vázlat` → `Specifikáció alatt`; felvételi commit (2026-10-12)

## B. Specifikáció

- [x] a 2. szakasz újramérése a `speckit-adoption` `5cdae41`-en; új leletek: a quick-flow-ban 4–6 sor hely van (439/441, korlát 445); a `report-bug` commitja a `phase-commit.py`-on fut, de a `secrets-check.py` a `bugfix-XX/`-ben nem keres titkot; ~240 belső azonosító a doksiban, egységes definíció nélkül
- [x] `Q1` → külön kis skill: `/as-small-change` (`D1`, `D12`)
- [x] `Q2` → a `gyors` tesztek és az `implement` statikus sorai, scriptből; kódreview nincs (`D1`)
- [x] `Q3` → 3 fájl / 30 sor, scriptből mérve, a `conventions.md`-ben felülírható (`D1`)
- [x] `Q4` → saját rövid ág; PR nélkül fast-forward, PR-rel a PR-nyitás parancsa (`D1`)
- [x] `Q5` → a belső azonosítók ki a doksiból; a script-kimenetben látottak a `troubleshooting.md`-be (`D10`)
- [x] `Q6` → a javítás eredménye a generált összefoglalóban: `igazolva` / `nem igazolt` (`D5`)
- [x] `Q7` → a `08` bootstrapja választással: a teljes rendszer a kódból, vagy csak a ciklus (`D9`)
- [x] `Q8` → teljes példaciklus nincs ebben a körben (`D8`)
- [x] `FT-01`–`FT-12` egy jóváhagyásban (`D1`–`D11`)
- [x] a Dokumentáció szakasz grep-méréssel (9.)
- [x] a 6.1 Tesztelés: a `framework-test` blokk; a `--auto --dry-run` hatóköre (teljes mátrix, 1040 eset, ~35 perc)
- [ ] validálás (`improvement-validator`, `-validation.md`)

## C. Végrehajtás

- [ ] `P1` — `secrets-check.py --paths`; a `phase-commit.py` átadja a `bugfix-XX/`-et; a `.alespec-issues/` megállít; T0 (`D3`)
- [ ] `P2` — `shared/untrusted-input.md`, beemelve a `report-bug`, a `brainstorm` és a `report-alespec-issue` skillbe (`D2`)
- [ ] `P3` — `report-bug`: `as-researcher`, ítélet, súlyosság, gyanús kódút, `Reprodukáló teszt`, „nem hiba” lezárás (`D4`, `D5`)
- [ ] `P4` — `cycle-status.py`: hibajegyenként `igazolva` / `nem igazolt`; T0 (`D5`)
- [ ] `P5` — `brainstorm`: „nem csináljuk”, `Ellenérvek`, `Miből látszik a siker`, `rejected`; az `01` átviszi a sikermérőt (`D6`)
- [ ] `P6` — `/as-small-change`: skill, `small-change-check.py`, `phase-commit.py` / `phase-close.py` / `cycle-open.py` / `main-ahead-check.py`, a `conventions.md` mezője, leírások; T0, T2 (`D1`)
- [ ] `P7` — `08`: a bootstrap-választás; az `as-doc-sync-planner` kódbázis-módja (`D9`)
- [ ] `P8` — README: belépő tábla, előfeltételek, hét parancs; a parancstábla a `skills-and-agents.md`-be (`D7`)
- [ ] `P9` — `existing-project.md`, `concepts.md` (`D9`, `D10`)
- [ ] `P10` — a doksi szerkezete: számozás, linkek, azonosítók, `troubleshooting.md`, `DG11`, `DG12` (`D10`)
- [ ] `P11` — a kör T3-esetei és válaszlapjai (`D11`)
- [ ] `P12` — quick start végigvitt példával (`D8`)
- [ ] `P13` — a meta-prompt, a záró söprés
- [ ] `E1` apró út: egy hívás, egy jóváhagyás, ellenőrzés, commit, beolvasztás
- [ ] `E2` a méret-őr és a bukott teszt megállít; futó ciklus ágán nem indul
- [ ] `E3` bemásolt utasítás idézve, token kitakarva, a titok-literál megállít
- [ ] `E4` „elvárt viselkedés” ítélet, felfüggesztés nélkül
- [ ] `E5` `igazolva` csak zöld reprodukáló teszttel
- [ ] `E6` brainstorm `rejected`, a két új szakasz
- [ ] `E7` a `08` bootstrap-választása, a kódból kért terv
- [ ] `E8` README belépő tábla, előfeltételek, ≤ 400 sor; a quick start lépései
- [ ] `E9` `docs-tree-check.py` zöld a `DG11`-gyel és a `DG12`-vel
- [ ] `E10` a quick-flow ≤ 445 sor
- [ ] `E11` záró söprés, a kötelező ellenőrzések zöldek
- [ ] a kör keret-tesztje (`--auto --plan`) — a munka végén, egyben

## D. Beolvasztás

- [ ] a `speckit-adoption` ág a `main`-be a négy kör után, a Felhasználó döntésére; `chore: improvement-status`; kiadás-döntés
