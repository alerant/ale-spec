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
- [ ] validálás (`/asdev-validate-improvement improve-list23.1`)

## C. Végrehajtás

- [ ] P1 — a helper: a jel, a segédfüggvény, a figyelmeztetés, az eltávolítás gyűjtése
- [ ] P2 — a tesztek: `T1-094`, `T1-095` (az életút a hat platformon), a `T1-085` és a `T1-087` bővítése (bats + Pester); a kézi próba (`E7`) az öt régi platformon
- [ ] P3 — a `list-format-check.py`, a `phase-commit.py` új lépése, a `pcm_list_format` üzenet, a T0 script-esetek
- [ ] P4 — a `list-format.md` (`LS1`) közös blokk és a beemelése az írókba (hu + en)
- [ ] P5 — a promptok artefaktum-mintái egymás alatti listára (hu + en), a besorolás a Naplóba
- [ ] P6 — a visszaküldés: az `input-from-next.md` blokk és tétel-formátum, az RO1/RO3, a `02`–`04` küldő és fogadó helyei (hu + en)
- [ ] P7 — a visszaküldés gépi őre: `analyze-gate-check.py` (`NX1`), `cycle-status.py`, T0-esetek
- [ ] P8 — a dokumentáció (9. szakasz), mindhárom téma, mindkét nyelven
- [ ] P9 — a kör zárása: token nélküli záró teszt (a referencia-jegyzék elfogadásával), Napló, söprés, `Végrehajtás kész`

## D. Beolvasztás

- [ ] merge a `main`-be (a `can-merge` `--auto` feltételét a Felhasználó oldja fel, 6.1)
- [ ] `chore: improvement-status`
- [ ] release-döntés
