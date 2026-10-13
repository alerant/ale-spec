# `list23` — Vegyes kör: konvenció-módosítás útja, issue-életút, ügyféladat-szűrés, nyitott issue-k, `asdev-brainstorm`, `as-help`: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23` (a `main` `0e1fad4`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítése, `next-number` → 23, ág (2026-10-13)
- [x] a négy GitHub-issue letöltése és mérése a mai `main`-en (2.4)
- [x] felvételi commit

## B. Specifikáció

- [ ] `Q1` — a konvenció-kérés: kérdez-e a fázis, kérés-fájl a hosszú kérésnek
- [ ] `Q2` — az issue „folyamatban” jelölése és a lezárás pillanata
- [ ] `Q3` — az ügyféladat-szűrés rétegei
- [ ] `Q4` — az `asdev-brainstorm` munkafájlja
- [ ] `Q5` — az `as-help` doksi-forrása
- [ ] `Q6` — a négy elküldött issue ügyféladatának kitakarása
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
- [ ] `P11` — a négy issue lezárása (megerősítéssel)
- [ ] release-döntés
