# `list23.2` — A régi telepítés üzenete megnevezi a projektet; a tesztek nem írnak a valódi repóba; a privát kulcs commitja és a platform elutasítása; a bejelentett issue mezői; a hibabejelentés irányítása; a teszt-oldali HTTP-kivételek: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.2.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23.2` (a `main` `481b282`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a kör felvéve (2026-10-14) a Felhasználó telepítési hibajelentéséből; a sorszám `23.2` a Felhasználó döntése
- [x] mérve: a telepítő egy másik projektre futott (2.1); a `history`-t a tesztek felülírják (2.2); beragadt teszt-worktree-k (2.3)
- [x] bővítve a #6-os issue-val (2026-10-14); a jelentés a mai `main`-nel összevetve: mind nyitott, plusz a PC3 rése (2.5)
- [x] bővítve a harmadik témával: a bejelentett issue mezői (2026-10-14); mérve: a keret címkéi a repóban nincsenek, mind eldobva (2.6)
- [x] bővítve a negyedik témával: a hibabejelentés irányítása (2026-10-14); mérve a kiinduló állapotokon, a script-oldal rendben, négy hiány (2.7)
- [x] bővítve a #7-es issue-val (2026-10-14); a jelentés a mai `main`-nel összevetve: a `HT1` áll, az `EV5` kapu-hiba reprodukálva, a nyitott kérdés szándékos (2.8)
- [x] a #7 „folyamatban” jelölése (`in-progress` címke, „felvéve” komment; 2026-10-14)
- [x] a #6 „folyamatban” jelölése (`in-progress` címke, „felvéve” komment; 2026-10-14)

## B. Specifikáció

- [x] Q1 — a `history` csak interaktív célmappánál (`L23.2-D2`)
- [x] Q2 — a T0 régi állapota `git archive`-ból (`L23.2-D4`)
- [x] Q3 — előbb a `list23.1` beolvasztása, az ág a frissített `main`-ről
- [x] Q4 — a #6 mind a három része (`L23.2-D6`–`L23.2-D9`)
- [x] Q5 — `reported` + a hiányzó címkék létrehozása (`L23.2-D10`, `L23.2-D11`, `L23.2-D14`)
- [x] Q6 — Assignees (és Milestone) szándékosan üres (`L23.2-D12`)
- [x] Q7 — a Project: a GitHub „Auto-add” (`L23.2-D13`)
- [x] Q9 — a teszt-oldali `HTTP-kivételek`: saját teszt-lista (`L23.2-D21`)
- [x] Q8 — a report-bug irányítása: mind a négy javítás, a menet változatlan (`L23.2-D16`–`L23.2-D20`)
- [x] Q10 — (validálás) több nyitott ciklus: fázis nélküli lista (`L23.2-D18`)
- [x] Q11 — (validálás) a záró teszt token nélkül, kifejezett jóváhagyással (`L23.2-D5`)
- [x] validálás (`/asdev-validate-improvement improve-list23.2`) — 1 kör, 22 lelet: 20 javítva, 2 kérdésből döntés (Q10, Q11); a 2. kör a Felhasználó kérésére elmaradt

## C. Végrehajtás

- [x] P1 — a projekt sora és az abszolút mappák a helper kimenetében; a `T1-094` állításai (E1, E2)
- [x] P2 — a `history` csak interaktív célmappánál; `T1-096` bats + Pester (E3, E4)
- [x] P3 — a `golden_diff` `git archive`-ból (E5, E6)
- [x] P4 — a #6: a kivétel-ág (eredet), a platform elutasítása (PC2), a PC3 titok-védelme, a T0-eset (E9–E12)
- [x] P5 — a bejelentett issue: `reported`, a hiányzó címkék létrehozása, a `gh`-csonk és a T0-eset (E13, E14)
- [x] P6 — a fejlesztői skillek: `reported` → `in-progress` (E15)
- [x] P7 — a hibabejelentés irányítása: két szempont, quick-flow / teljes ajánlás, `cycle-open.py --list-open` + T0, kisebb hibák (E16, E17)
- [x] P8 — a #7: a teszt-oldali `HTTP-kivételek` + a `HT1` irányítása, korai mérés, `EV5` `[local]`, `TI1` szűkítés, T0-esetek (E18, E19)
- [x] P9 — a dokumentáció (hu + en), az „Auto-add” beállításának leírása, a meta-prompt összefoglalója (E7, E8)
- [x] P10 — a záró teszt token nélkül, a Napló

## D. Beolvasztás

- [x] merge a `main`-be (a `can-merge` `--auto` feltételét a Felhasználó oldja fel, 6.1)
- [x] a #6 és a #7 lezárása (`completed`, komment a merge-SHA-val, az `in-progress` címke le; a #7-en a nyitott kérdés válasza, `L23.2-D26`)
- [ ] a Felhasználó beállítja a Project „Auto-add to project” munkafolyamatát (`is:issue label:reported`) — kézi lépés a GitHub felületén
- [x] `chore: improvement-status`
- [x] release-döntés — `v2.2.0` (2026-10-14), GitHub-release kint
