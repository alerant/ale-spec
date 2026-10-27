# `list24.4` — A hiba bejárata a brainstormból és a quick-flow-ból is a `/as-report-bug`: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list24.4.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list24.4` (a `main` `af4640e`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág, a lista és ez a fájl, felvételi commit

## B. Specifikáció

- [x] Q1 — a kör sorszáma: `list24.4`
- [x] Q2 — a brainstorm átadása: új bemenet, `/as-report-bug brainstorm: NN` (L24.4-D1, D2)
- [x] Q3 — gépi őr: a `cycle-open.py` aktív nyitott ciklusnál nem nyit quick-flow ciklust (L24.4-D4, D5)
- [ ] validálás (`/asdev-validate-improvement improve-list24.4`)

## C. Végrehajtás

- [ ] P1 — a `cycle-open.py` quick-flow-őre, a `co_qf_running_cycle` üzenet, a `cycle-open/qf-running-cycle` T0-eset (+ doksi, 9. szakasz)
- [ ] P2 — a `/as-report-bug` `brainstorm: NN` bemenete, `argument-hints.json` (+ doksi)
- [ ] P3 — a brainstorm átadása hibánál a `/as-report-bug`-nak (+ doksi)
- [ ] P4 — a quick-flow: hiba hibajegy nélkül → `/as-report-bug`; az őr hívása a munkafa sorában; méret ≤ 445 (+ doksi)
- [ ] P5 — a meta-prompt összefoglalója, a záró próbák (E1–E7), a keret-teszt a kör tervével

## D. Beolvasztás

- [ ] merge a `main`-be, `chore: improvement-status`
- [ ] release-döntés
- [ ] a projektben (`flowx-token-exchange-java`): újratelepítés, majd `/as-report-bug brainstorm: 08`
