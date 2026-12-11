# `improve-list40` — Külső review: a PR a teljes dokumentumot mutassa; a gyakorló labor három hibája: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list40.md` tételeinek állapota. `[x]` = kész, `[ ]` = teendő.
> Branch: `improve-list40` (a `main` `fbdb2efa`-ról). A végrehajtás csak a validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítése, a szám (`next-number` → 40), az ág (`improve-list40`)
- [x] a mért állapot (2. szakasz) és a felépítés scratchpad-próbája (2.4)
- [x] a lista és a feladatlista, felvételi commit

## B. Specifikáció

- [x] `Q1` — főszám vagy alszám → `improve-list40`
- [x] `Q2` — a megoldás iránya → review-alap ág (a `Q5` felülírta)
- [x] `Q3` — telepítéskor választható? → nem (`L40-D7`)
- [x] `Q4` — dokumentum-másolat a PR-ágon? → nem; gépi őr (`L40-D5`)
- [x] `Q5` — a Felhasználó folyamata → a levétel a ciklus ágán, a review-ág előtt (`L40-D1`–`L40-D6`)
- [x] `Q6` — az eredményfájl csak a PR-ágon? → nem, a ciklus ágára kerül (`L40-D6`)
- [x] `Q7` — a labor 1. hibájának pontos szövege? → nincs; az ajánlott javítás (`L40-D9`)
- [x] `Q8` — a PR-kezelés pluginná tétele ebbe a körbe? → nem, külön kör brainstormmal
- [x] `Q9` — a `close` őre beolvasztott PR-nél? → a levétel commitjától mér (`L40-D5`)
- [x] `Q10` — a review-pontok kimenete a review-ágon? → mehet, mindkét őrnél (`L40-D5`)
- [x] `Q11` — a generált `cycle-status.md` / `ale-spec.version` a review-ágon? → mehet, mindkét őrnél (`L40-D5`)
- [x] `Q12` — behúzott ciklus ág a `close` őrénél? → csak a saját, nem-merge commitok (`L40-D5`)
- [x] `Q13` — fast-forward / rebase beolvasztás a `close` őrénél? → az első szülő mentén mér (`L40-D5`)
- [x] validálás (`/asdev-validate-improvement improve-list40`) — 1. kör: 13 megállapítás (11 javítva, 2 → `Q9`, `Q10`); 2. kör: 9 (7 javítva, 2 → `Q11`, `Q12`); 3. kör: 4 (3 javítva, 1 → `Q13`)

## C. Végrehajtás

- [ ] `P1` — `phase-commit.py` (`external-review-start`, szűkített stage), `external-review-check.py` (`start`, `lock`, `target_phase`, a `close` őre), `cycle-status.py`, a `gh` / `glab` csonk, T0 esetek, a hozzá tartozó doksi-sorok
- [ ] `P2` — a két skill, az `external-review-input.md` blokk, a PR leírás-sablonja (hu/en), az end-to-end futás 6. ága, a hozzá tartozó doksi-sorok
  - [ ] elfogadási próba: `E1`–`E7`, `E13`, `E15`
- [ ] `P3` — `cycle-renumber.py` (a futó ciklus dokumentumai), az `add-cycle-before-current` 3. lépése, T0 esetek, doksi
  - [ ] elfogadási próba: `E9`
- [ ] `P4` — `training-round.py` (a flow a ciklusból), a gyakorló validálás szövege, T0 esetek, doksi
  - [ ] elfogadási próba: `E10`, `E14`
- [ ] `P5` — `validate-gate-check.py --pr-ready` (a DS23.2 is flow-szerint), a `09a` 1–2. szakasza és 3–5. kapuja, T0 esetek, doksi
  - [ ] elfogadási próba: `E11`, `E12`
- [ ] `P6` — a régi fogalmak söprése (a 9. szakasz mérése újra), statikus kapuk
  - [ ] elfogadási próba: `E8`

- [ ] ciklus-próba a GitHubos teszt-projekten, Copilot + Haiku (a Napló 2026-12-11-i sora): init, 3 lépéses roadmap, 1. ciklus végig, 2. ciklus spec- és plan-PR-rel végig, 3. ciklus indul + bugfix végig, beszúrt ciklus quick-flow-ban végig, a 4. (volt 3.) ciklus befejezése

## D. Beolvasztás

- [ ] beolvasztás a `main`-be (`can-merge`)
- [ ] `chore: improvement-status`
- [ ] kiadási döntés
