# `list23.1` — A régi telepítés felismerése; felsorolások egymás alatt; a visszaküldés oka fájlban (`*-input-from-next.md`): feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.1.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23.1` (a `main` `9e9652e`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a kör felvéve (2026-10-13) a `brainstorm: 01`-ből; a sorszám `23.1` a Felhasználó döntése
- [x] mérve a mai `main`-en: a `de10faf`-os telepítésre `conflicts=39`, `legacy=0` (claude, antigravity); az `--uninstall` „nincs telepítés” (2.2, 2.3)

## B. Specifikáció

- [x] Q1 — a jel: legalább 5 ütköző fájl a keret-mappákban (`L23.1-D1`)
- [x] Q2 — a törlendő: a mappák + figyelmeztető sor (`L23.1-D3`)
- [x] Q3 — az `--uninstall` ugyanazzal a jellel (`L23.1-D4`)
- [x] a Felhasználó kérése: az életút minden támogatott platformon (`L23.1-D6`)
- [x] 2. téma felvéve: az egybeírt felsorolások (2.6)
- [x] Q4 — a hatókör: az artefaktumok és a promptok artefaktum-mintái (`L23.1-D7`, `D8`, `D11`)
- [x] Q5 — megállító script a `phase-commit.py`-ban, csak az új sorokra (`L23.1-D9`, `D10`)
- [x] 3. téma felvéve: a visszaküldés oka (2.7)
- [x] Q6 — külön fájl, a fogadó RO1-bemenete; a küldő szól, példa-paranccsal (`L23.1-D12`, `D14`, `D15`)
- [x] Q7 — a név: `spec-input-from-next.md`, `plan-input-from-next.md`
- [x] Q8 — Copilot régi ága: a `.github/instructions/as-*.instructions.md` név szerint törlendő (`L23.1-D3`)
- [x] Q9 — a közös `.agents/skills`: kihagyja és megnevezi (`L23.1-D3`, `D5`)
- [x] Q10 — a kérdés-sablon átírva egymás alatti alakra (`L23.1-D11`)
- [x] Q11 — a küldő parancsa a fogadó mai argumentum-alakjával (`L23.1-D14`)
- [x] Q12 — a záró teszt token nélkül marad (6.1)
- [x] Q13 — a küldő tétele: PC3-kivétel, a fogadó zárócommitja viszi (`L23.1-D14`)
- [x] Q14 — a küldő félkész dokumentuma: a munkafában marad, a PC3 kivétele általános (`L23.1-D14`)
- [x] validálás (`/asdev-validate-improvement improve-list23.1`, 2026-10-13): 21 lelet, 16 javítva, 5 → Q8–Q12
- [x] 2. validálási kör (2026-10-13): 15 lelet, 14 javítva, 1 → Q13
- [x] 3. validálási kör (2026-10-13 / 2026-10-14): 4 lelet, 3 javítva, 1 → Q14; `Végrehajtásra kész`

## C. Végrehajtás

- [x] P1 — a helper: a jel, a segédfüggvény, a figyelmeztetés, az eltávolítás gyűjtése
- [x] P2 — a tesztek: `T1-094`, `T1-095` (az életút a hat platformon), a `T1-085` és a `T1-087` bővítése (bats + Pester); a kézi próba (`E7`) az öt régi platformon
- [x] P3 — a `list-format-check.py`, a `phase-commit.py` új lépése, a `pcm_list_format` üzenet, a T0 script-esetek
- [x] P4 — a `list-format.md` (`LS1`) közös blokk és a beemelése az írókba (hu + en)
- [x] P5 — a promptok artefaktum-mintái egymás alatti listára (hu + en), a besorolás a Naplóba
- [x] P6 — a visszaküldés: az `input-from-next.md` blokk és tétel-formátum, az RO1/RO3, a `02`–`04` küldő és fogadó helyei (hu + en)
- [x] P7 — a visszaküldés gépi őre: `analyze-gate-check.py` (`NX4`, módonként szűrve), `cycle-status.py`, T0-esetek
- [x] P8 — a dokumentáció (9. szakasz), mindhárom téma, mindkét nyelven
- [x] P9 — a kör zárása: token nélküli záró teszt (a referencia-jegyzék elfogadásával), Napló, söprés, `Végrehajtás kész`

### Elfogadási próbák

- [x] E1 — a `de10faf`-os telepítés `legacy=1 … conflicts=0`, a figyelmeztető sorral
- [x] E2 — egyetlen saját fájl: a küszöb alatt a mostani ütköző ág
- [x] E3 — az `--uninstall` régi telepítésen `legacy=1`, írás nélkül; a közös függvény
- [x] E4 — üres projektben az `--uninstall` „Nincs mit eltávolítani”
- [x] E5 — `T1-094`, `T1-085`, `T1-087` zöld (bats + Pester), `T0/completeness`
- [x] E6 — a záró söprés és a kötelező ellenőrzések
- [x] E7 — az életút a hat platformon (`T1-095`) és a kézi próba az öt régi platformon
- [x] E8 — a `list-format-check.py` találatai és tévedés-mentessége
- [x] E9 — a `phase-commit.py` kapuja csak az új sorokon
- [x] E10 — az `LS1` blokk az írókban; a quick-flow ≤ 445 sor
- [x] E11 — a minták átírva; a maradók a Naplóban
- [x] E12 — a `03b` küldése: tétel, értesítés, parancs
- [x] E13 — az `NX4` kapu módonként; a `cycle-status` kiírása
- [x] E14 — az RO1 negyedik bemenete, a markerek, a fogadó záró üzenete

## D. Beolvasztás

- [x] merge a `main`-be (a `can-merge` `--auto` feltételét a Felhasználó feloldotta, 6.1; zöld token nélküli futás: `20261014T001226Z-dev`)
- [x] `chore: improvement-status`
- [x] release-döntés — nincs kiadás (a Felhasználó döntése, 2026-10-14)
