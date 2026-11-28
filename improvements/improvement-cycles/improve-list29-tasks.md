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
- [x] Q7 — a léptetett fájlok kizárása (validálás, 14. lelet) → `L29-D3`
- [x] Q8 — a `conventions.md` változása (validálás, 15. lelet) → `L29-D3`
- [x] Q9 — segédkód-kör gyors teszt-kategória nélkül (validálás, 16. lelet) → `L29-D4`
- [x] Q10 — végigfutás-lépés a segédkód-körhöz (validálás, 17. lelet) → `P3`
- [x] Q11 — a végigfutás-ág és a költségkeret (validálás 2. kör) → `P3`
- [x] validálás (`/asdev-validate-improvement improve-list29`) — három kör, 43 lelet, `Q7`–`Q11`

## C. Végrehajtás

- [x] P1 — a döntési pont (`run-tests.py --product-change`, `doc_parsers.py`, a `code_excluded`) + T0-esetek
- [x] P2 — a `## Tesztelési segédkód` szakasz, a setup javaslata, a `values` mérése, a `support-code` szó, a `03a` sora + T0-eset
- [x] P3 — a segédkód-kör (`round_report.py`, `round-log.py`, `failure-counter.py`, `validate-gate-check.py`, `pr-round.py`, `phase-close.py`, a megosztott blokkok, `07`, `validate-quick-flow`) + T0-esetek, a `t0chain` esete, az új végigfutás-ág és a 2,30 USD keret
- [x] P4 — a ciklusvég léptetés nélkül (`version-bump.py` `NONE`, `cycle-status.py`, `09`, `09b`, CI `CE4/b`) + T0-esetek
- [x] P5 — a T1 dokumentációja (a 9. szakasz T1-sorai, a meta-prompt)
- [x] P6 — az oldaltábla új sorrendje, a `DG13` + T0-eset, a leírások
- [x] P7 — zárás: a referencia-jegyzék, a quick-flow mérete, a keret-teszt (`--auto --plan`), a söprés, `Végrehajtás kész`
- [x] E1 — a döntési pont (`run-tests --product-change`)
- [x] E2 — a segédkód szakasza (sablon, `values`, a `support-code` szó a `conventions-redirect`-ben és a `help`-ben, a GC1 helyei és a 4. feltétel kivétele)
- [x] E3 — a segédkód-kör (T0: `round-log`, `validate-gate-check`, `pr-round`, `failure-counter`, `phase-close`, `fingerprint-chain`; a `07` és a `validate-quick-flow` szövege)
- [x] E4 — nincs léptetés (`version-bump` `NONE`, `cycle-status`, `09`, `09b`, `CE4/b`)
- [x] E5 — a mai viselkedés megmarad (szakasz nélkül)
- [x] E6 — az oldaltábla sorrendje és a `DG13`
- [x] E7 — a kapuk zöldek
- [x] E8 — a söprés

## D. Beolvasztás

- [x] merge a `main`-be (`can-merge`), `chore: improvement-status`
- [x] release-döntés — most nincs kiadás (a Felhasználó döntése, 2026-11-27)
