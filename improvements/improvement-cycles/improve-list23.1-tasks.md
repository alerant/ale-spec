# `list23.1` — A nyilvántartás nélküli régi telepítést a telepítő régi telepítésnek ismeri fel, ne idegen ütközésnek: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.1.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23.1` (a `main` `9e9652e`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a kör felvéve (2026-10-13) a `brainstorm: 01`-ből; a sorszám `23.1` a Felhasználó döntése
- [x] mérve a mai `main`-en: a `de10faf`-os telepítésre `conflicts=39`, `legacy=0` (claude, antigravity); az `--uninstall` „nincs telepítés” (2.2, 2.3)

## B. Specifikáció

- [x] Q1 — a jel: legalább 5 ütköző fájl a keret-mappákban (`L23.1-D1`)
- [x] Q2 — a törlendő: a mappák + figyelmeztető sor (`L23.1-D3`)
- [x] Q3 — az `--uninstall` ugyanazzal a jellel (`L23.1-D4`)
- [ ] validálás (`/asdev-validate-improvement improve-list23.1`)

## C. Végrehajtás

- [ ] P1 — a helper: a jel, a segédfüggvény, a figyelmeztetés, az eltávolítás gyűjtése
- [ ] P2 — a tesztek: `T1-094`, a `T1-085` és a `T1-087` bővítése (bats + Pester)
- [ ] P3 — a dokumentáció (9. szakasz), mindkét nyelven
- [ ] P4 — a kör zárása: token nélküli záró teszt, Napló, söprés, `Végrehajtás kész`

## D. Beolvasztás

- [ ] merge a `main`-be (a `can-merge` `--auto` feltételét a Felhasználó oldja fel, 6.1)
- [ ] `chore: improvement-status`
- [ ] release-döntés
