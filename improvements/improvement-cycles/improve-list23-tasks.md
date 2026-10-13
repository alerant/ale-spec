# `list23` — Vegyes kör: konvenció-módosítás útja, issue-életút, ügyféladat-szűrés, nyitott issue-k, `asdev-brainstorm`, `as-help`: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23` (a `main` `0e1fad4`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítése, `next-number` → 23, ág (2026-10-13)
- [x] a négy GitHub-issue letöltése és mérése a mai `main`-en (2.4)
- [x] felvételi commit

## B. Specifikáció

- [x] `Q1` → a fázis kérdez; parancs; hosszú kérésnél `.alespec-requests/` kérés-fájl, a mappa README-vel és doksival (`D1`, `D2`)
- [x] `Q2` → `in-progress` címke + komment; zárás a merge-nél, kiadáskor komment (`D3`)
- [x] `Q3` → gépi kapu + küldhető változat + LLM-átnézés (`D4`)
- [x] `Q4` → gitignore-olt munkafájl `improvements/brainstorm/NN-<slug>.md` (`D9`)
- [x] `Q5` → `.alespec-docs/` a projekt nyelvén, célzott olvasás, induló fájl `00-KEZDD-ITT.md` / `00-START-HERE.md` (`D10`)
- [x] `Q6` → álnevesítés a záráskor (`P11`), a revízió-törlés kézi lépése kiírva (`D11`)
- [x] a 6.1 `--auto --dry-run` hatóköre a listába írva (teljes mátrix, 1086 eset, ~36,5 perc)
- [ ] validálás (`/asdev-validate-improvement improve-list23`)

## C. Végrehajtás

- [ ] `P1` — a konvenció-kérés közös szövege és a fázisok parancsa
- [ ] `P2` — a `00` szabad szöveges kérése
- [ ] `P3` — #4: hiányzó szakasz = el nem döntött
- [ ] `P4` — #1: kivétel-lista, csendes untrack megszüntetése
- [ ] `P5` — #2: Playwright-törzs
- [ ] `P6` — #3: `failure-counter.py` útvonal-őr
- [ ] `P7` — ügyféladat-szűrés
- [ ] `P8` — az issue életútja a fejlesztői skillekben
- [ ] `P9` — `asdev-brainstorm`
- [ ] `P10` — `as-help`
- [ ] `P12` — a keret tesztjei a kör tervével

## D. Beolvasztás

- [ ] merge a `main`-be, `chore: improvement-status`
- [ ] `P11` — a négy issue álnevesítése és lezárása (megerősítéssel)
- [ ] release-döntés
