# `list23.6` — a `conventions.md` kötött értékű mezői: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.6.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23.6` (a `main` `8c4cc61`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítve, a sorszám (`next-number --under 23` → `23.6`), az ág (2026-10-15)
- [x] a lista és a `-tasks.md` a `brainstorm: 04` munkafájlból, a tények újramérve (2026-10-15)
- [x] a felvételi commit (`docs: improve-list23.6 — felvétel`)

## B. Specifikáció

- [x] `Q1` — a belépő hatóköre → (a): minden fázis megáll (2026-10-15)
- [ ] a validálás (`/asdev-validate-improvement improve-list23.6`)

## C. Végrehajtás

- [ ] `P1` — a közös lista és ellenőrző (`doc_parsers.BOUND_FIELDS`, `bound_field_errors`; a sablon felmérése)
- [ ] `P2` — `conventions-check.py` (`values`, `--json`, `get`) + T0-esetek
- [ ] `P3` — a belépő (`main-ahead-check.py` `values_gate`, `--format-only`) + T0-esetek, a `CE-PRE` esete
- [ ] `P4` — a `00` (új lezáró pont, a `frissítés` tétele) és a sablon (csak az érték)
- [ ] `P5` — a CE8 (`get merge-type`, `ce8_stop`, a `CE2` lista) + a csonk `GH_STUB_MERGE_STATE`-je + a CE8-eset
- [ ] `P6` — a 24 kiinduló állapot gépi átírása, a referencia-jegyzék elfogadása
- [ ] `P7` — a dokumentáció (9. szakasz, mindkét nyelven) és a meta-prompt
- [ ] `P8` — a próbák: `E7` (a demó-bizonyíték, token nélkül), a záró keret-teszt (T0 + T1 + T1′)

## D. Beolvasztás

- [ ] `can-merge` (a `dev` futás feltételét a Felhasználó oldja fel), merge a `main`-be, `chore: improvement-status`
- [ ] release-döntés (a belépő új megállása a régi, farkos mezőértéken → frissítés kell a meglévő projektekben)
- [ ] **a Felhasználó lépése:** a demó (`alespec-demo`, `feature/cycle-01-health`) `conventions.md:82` javítása (`/as-project-setup frissítés` vagy a javasolt `merge commit` + megjegyzés-sor), push, és a PR #1 köre az új keret-`main`-nel — a CE-PRE zöld, a CE8 beolvaszt
