# `improve-list32` — A `testmo` gyári plugin: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list32.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list32` (a `main` `b02fac0`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág, lista, feladatlista, a mért állapot (2026-11-29)

## B. Specifikáció

- [x] `Q1` — REST vagy CLI
- [x] `Q2` — a bemenet és a `results.json` kiegészítése
- [x] `Q3` — a terv adatai a pluginnak
- [x] `Q4` — a megszűnt `TS-NN`
- [x] `Q5` — az `/as-project-setup` ajánlása
- [x] `Q6` — az élő próba módja
- [x] `Q7` — a `cases` mód a 03b megállás-ágán (validálás)
- [x] `Q8` — az összekötés tartaléka (validálás)
- [x] `Q9` — JUnit az élő próbában (validálás)
- [x] `Q10` — a Testmo-kérdés helye az `/as-project-setup`-ban (validálás, 2. kör)
- [x] a csomagok, a próbák, a végrehajtási utasítás, a 6.1 véglegesítve
- [x] validálás (`/asdev-validate-improvement improve-list32`) — két kör: 26 lelet, 22 javítva, 4 kérdésből döntés

## C. Végrehajtás

- [x] `P1` — a keret kiegészítései
- [x] `P2` — a plugin
- [x] `P3` — a T0-esetek
- [x] `P4` — a pont-ábra táblázattá
- [x] `P5` — a dokumentáció
- [x] `P6` — az élő próba
- [x] `P7` — zárás

### Elfogadási próbák

- [x] `E1` — validate / selftest, install-plugin lista
- [x] `E2` — T0: a bemenet új mezői, `formatum`
- [x] `E3` — T0: `results`, `rest` út
- [x] `E4` — T0: `results`, `cli` út
- [x] `E5` — T0: összekötés (vagy tartalék)
- [x] `E6` — T0: `cases`
- [x] `E7` — T0: `check`, a token maszkolása
- [x] `E8` — a pont-ábra táblázat
- [x] `E9` — az első beállítás Testmo-kérdése, nyelvi és termék-szöveg ellenőrzés
- [x] `E10` — az élő próba, a Felhasználó Testmo-ellenőrzésével
- [x] `E11` — a keret tesztje zöld (`--auto --plan`)
- [x] `E12` — T0: `--testmo-live` token nélkül, az élő ág válaszlapjai

## D. Beolvasztás

- [x] merge a `main`-be, `chore: improvement-status`, release-döntés (nincs új release)
