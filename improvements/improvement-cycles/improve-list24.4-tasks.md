# `list24.4` — A hiba bejárata a brainstormból és a quick-flow-ból is a `/as-report-bug`: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list24.4.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list24.4` (a `main` `af4640e`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág, a lista és ez a fájl, felvételi commit

## B. Specifikáció

- [x] Q1 — a kör sorszáma: `list24.4`
- [x] Q2 — a brainstorm átadása: új bemenet, `/as-report-bug brainstorm: NN` (L24.4-D1, D2)
- [x] Q3 — gépi őr: a `cycle-open.py` aktív nyitott ciklusnál nem nyit quick-flow ciklust (L24.4-D4, D5)
- [x] Q4 — (#14) az árva ciklusmappa: a `cycle-open.py --create` gépileg takarít (L24.4-D7, D8)
- [x] Q5 — (validálási lelet #4) a takarítás csak a keret futási termékeit törli (`test-report/`, `analyze/slices/`), másnál `exit 1` (L24.4-D7, D8)
- [x] Q6 — (validálási lelet, 3. kör) a rendszer-metaadat fájlok (`.DS_Store`, `Thumbs.db`, `desktop.ini`) törölhetők (L24.4-D7, D8)
- [x] validálás (`/asdev-validate-improvement improve-list24.4`, 3 kör, 2026-10-27)

## C. Végrehajtás

- [x] P1 — a `cycle-open.py` quick-flow-őre, a `co_qf_running_cycle` üzenet, a `cycle-open/qf-running-cycle` T0-eset (+ doksi, 9. szakasz)
- [x] P6 — (#14) az árva ciklusmappa takarítása a `cycle-open.py --create`-ben, `co_orphan_*` üzenetek, a `report-bug.md` félmondata, a `cycle-open/orphan-cycle-folder` T0-eset (+ doksi)
- [x] P2 — a `/as-report-bug` `brainstorm: NN` bemenete, `argument-hints.json` (+ doksi)
- [ ] P3 — a brainstorm átadása hibánál a `/as-report-bug`-nak (+ doksi)
- [ ] P4 — a quick-flow: hiba hibajegy nélkül → `/as-report-bug`; az őr hívása a munkafa sorában; méret ≤ 445 (+ doksi)
- [ ] P5 — a meta-prompt sorai és összefoglalója, a záró próbák, a keret-teszt a kör tervével
- [ ] E1 — a brainstorm lezáró táblája: `/as-report-bug brainstorm: NN` a quick-flow sora előtt; `report-bug` ≥ 4 találat mindkét nyelven
- [ ] E2 — a `report-bug.md` `brainstorm: NN` bemenete (rejected-megállás, tartalom, nem link) és az `argument-hints.json` `as-report-bug` sora
- [ ] E3 — a quick-flow három bővítése mindkét nyelven; a telepített `as-quick-flow` ≤ 445 sor
- [ ] E4 — a projekt helyzetének visszajátszása: aktív teljes flow-s ciklus mellett `exit 2`; a hibajavító quick-flow saját ágán nem
- [ ] E5 — a `qf-running-cycle` T0-eset a javítás előtt piros, utána zöld
- [ ] E6 — a kötelező ellenőrzések zöldek (`grep -rn PW1 docs/` üres)
- [ ] E7 — a 9. szakasz átvezetve, a régi „hibakeresésre (→ a normál flow)” söprése üres
- [ ] E8 — a #14 visszajátszása: az árva mappa eltakarítva; más fájlnál `exit 1`, semmi nem törlődik; `--dry-run`; a `report-bug.md` félmondata

## D. Beolvasztás

- [ ] merge a `main`-be, `chore: improvement-status`; a #14 zárása (`improvement-gate.py issues`)
- [ ] release-döntés
- [ ] a projektben (`flowx-token-exchange-java`): újratelepítés (a `cycle-12.1` hibajavító ciklus már fut)
