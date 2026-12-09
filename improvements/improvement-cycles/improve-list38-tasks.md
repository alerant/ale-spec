# `improve-list38` — a párhuzamos task-jelölés valóban megjelenik; gyakorló módban az elemzés egy kör után, a megállt validálás kérdéssel továbbenged; a visszaküldési pingpong gépiesen lehetetlen; a list37 maradékai: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list38.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list38` (a `main` `d2e1eb29`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág, lista, feladatlista, a mért állapot (2026-12-09)

## B. Specifikáció

- [ ] `Q1` — a `⟂` szabály szigorúsága
- [ ] `Q2` — gyakorló `05`: a nyitva maradt `Must fix` a `06`-nak
- [ ] `Q3` — a visszaküldési korlát rendes módban
- [ ] `Q4` — a megállt gyakorló validálás lezárásának hatóköre
- [ ] `Q5` — a `03b` belépő kapujának kis rése
- [ ] `Q6` — élő próbák (az `E16` szűkítve, Copilot)
- [ ] `Q7` — a natív Windows-próba
- [ ] validálás (`/asdev-validate-improvement improve-list38`)

## C. Végrehajtás

- [ ] `P5` — a gyakorló elfogadás közös függvénye és a rács-teszt
- [ ] `P1` — a `⟂` szabály és a `T7` jelzés
- [ ] `P2` — gyakorló `05` egy kör, az olvasók
- [ ] `P3` — `input-from-next.py`, `NX6`
- [ ] `P4` — a visszaküldés szabálya; gyakorló módban nincs visszaküldés
- [ ] `P6` — a megállt gyakorló validálás lezárása
- [ ] `P7` — a `03b` belépője
- [ ] `P8` — alap-futás a kör elején
- [ ] `P9` — meta-prompt, záró keret-teszt, élő próbák

## D. Beolvasztás

- [ ] merge a `main`-be, `chore: improvement-status`, kiadási döntés
