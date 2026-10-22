# `list24.3` — Dev deploy és dev-teszt a validálásban: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list24.3.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list24.3` (a `main` `3723a7e`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul,
> és csak a `list24.2` beolvasztása után (a lista 8. szakasza, 1. pont).

## A. Felvétel

- [x] ág és worktree (`../ale-spec-improve-list24.3`), a lista és ez a fájl, felvételi commit

## B. Specifikáció

- [x] Q1 — valódi dev deploy a 07-ben (L24.3-D1)
- [x] Q2 — a 09 változatlan (L24.3-D3)
- [x] Q3 — fájl + konfig feltételek, két ponton (L24.3-D6)
- [x] Q4 — egy felismerő (L24.3-D2)
- [x] Q5 — az útvonal a `conventions.md`-ben, mindig a helyi gépen (L24.3-D4)
- [x] Q6 — mező + `dev-test` sorok + `Dev-konfiguráció` (L24.3-D7)
- [x] Q7 — egyszeri megerősítés, visszaállítás kimerüléskor (L24.3-D9)
- [ ] validálás (`/asdev-validate-improvement improve-list24.3`)

## C. Végrehajtás

- [ ] előfeltétel: `list24.2` beolvasztva, az ág a friss `main`-re téve, a hivatkozások újramérve
- [ ] P1 — a `conventions.md` új szekciója, az olvasók, a formátum `5`, a `frissítés` átvezetése
- [ ] P2 — a terv számonkérése (`DA1` a táblából, `DA4`, a terv két új mezője)
- [ ] P3 — a `07` dev-deploy lépése, a belépő diff-újramérése
- [ ] P4 — a másik út (`validate-quick-flow`)
- [ ] P5 — dokumentáció, meta-prompt, referencia-jegyzék, záró keret-teszt

## D. Beolvasztás

- [ ] merge a `main`-be, `chore: improvement-status`
- [ ] release-döntés (a formátum-váltás miatt MAJOR: `v4.0.0`)
