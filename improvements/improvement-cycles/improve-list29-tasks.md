# `improve-list29` — Validálás csak a fő alkalmazásra; a dokumentáció oldaltáblájának sorrendje: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list29.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list29` (a `main` `5e0c200`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a 19-es brainstorm beolvasása, a tények újramérése a `main` `5e0c200`-on
- [x] az ág (`improve-list29`), a lista és a feladatlista; felvételi commit (`docs: improve-list29 — felvétel`)

## B. Specifikáció

- [x] Q1 — a fő app hatókörének alakja → `L29-D1`
- [x] Q2 — a validálás segédkód-változásnál → `L29-D4`
- [x] Q3 — a ciklusvég és a kitöltés alapértelmezései → `L29-D3`, `L29-D6`
- [x] Q4 — a lista iránya → `L29-D1`, `L29-D7`, `L29-D8`
- [x] Q5 — a már követett `.alespec-docs/` → nincs a körben
- [x] Q6 — az oldaltábla sorrendje és alakja → `L29-D10`, `L29-D11`
- [ ] validálás (`/asdev-validate-improvement improve-list29`)

## C. Végrehajtás

- [ ] P1 — a döntési pont (`run-tests.py --product-change`, `doc_parsers.py`) + T0-esetek
- [ ] P2 — a `## Tesztelési segédkód` szakasz, a setup javaslata, a `values` mérése, a `support-code` szó, a `03a` sora + T0-eset
- [ ] P3 — a segédkód-kör (`round-log.py`, `validate-gate-check.py`, `pr-round.py`, `07`, `validate-quick-flow`) + T0-esetek
- [ ] P4 — a ciklusvég léptetés nélkül (`version-bump.py` `NONE`, `cycle-status.py`, `09`, `09b`, CI `CE4/b`) + T0-esetek
- [ ] P5 — a T1 dokumentációja (a 9. szakasz T1-sorai, a meta-prompt)
- [ ] P6 — az oldaltábla új sorrendje, a `DG13` + T0-eset, a leírások
- [ ] P7 — zárás: a referencia-jegyzék, a quick-flow mérete, a keret-teszt (`--auto --plan`), a söprés, `Végrehajtás kész`

## D. Beolvasztás

- [ ] merge a `main`-be (`can-merge`), `chore: improvement-status`
- [ ] release-döntés
