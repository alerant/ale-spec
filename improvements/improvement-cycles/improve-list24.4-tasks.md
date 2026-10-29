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
- [x] Q7 — (második bővítés) a projekten kívüli fájl útvonala abszolút, a kifelé mutató `../` hiba (L24.4-D9–D12)
- [x] (harmadik bővítés) a visszaváltás parancsa a hibajavító ciklus végén (L24.4-D13, D14) — nyitott kérdés nélkül
- [x] Q8 — (negyedik bővítés) a hibajavítás helye ciklusonként egyszer: gépi őr (`was_suspended`) + doksi (L24.4-D15–D17)
- [x] (ötödik bővítés, #15) a szinkron belépője: a formátum- és az értékkapu nem állítja meg (L24.4-D18–D20) — nyitott kérdés nélkül
- [x] (hatodik bővítés) `/as-add-cycle-before-current`: átszámozás, `_priority`, a 24.4-ben (a Felhasználó döntései); hol és hogyan szinkronizálunk: L24.4-D23–D25
- [x] Q9 — (validálási lelet, 4. kör) a futó ciklus az elé szúrásnál: a `06`–`09` sávban álló (L24.4-D21, D22)
- [x] Q10 — (validálási lelet, 4. kör) a script nem pushol, a skill kódblokkja adja; a régi távoli ág kihagyva (L24.4-D23)
- [x] Q11 — (validálási lelet, 4. kör) az újabb beszúrás a roadmapot és a naplót a futó ágról veszi át (L24.4-D23, D24)
- [x] validálás a második–hatodik bővítés után (`/asdev-validate-improvement improve-list24.4`, 4. kör, 2026-10-28)

## C. Végrehajtás

- [x] P1 — a `cycle-open.py` quick-flow-őre, a `co_qf_running_cycle` üzenet, a `cycle-open/qf-running-cycle` T0-eset (+ doksi, 9. szakasz)
- [x] P6 — (#14) az árva ciklusmappa takarítása a `cycle-open.py --create`-ben, `co_orphan_*` üzenetek, a `report-bug.md` félmondata, a `cycle-open/orphan-cycle-folder` T0-eset (+ doksi)
- [x] P2 — a `/as-report-bug` `brainstorm: NN` bemenete, `argument-hints.json` (+ doksi)
- [x] P3 — a brainstorm átadása hibánál a `/as-report-bug`-nak (+ doksi)
- [x] P4 — a quick-flow: hiba hibajegy nélkül → `/as-report-bug`; az őr hívása a munkafa sorában; méret ≤ 445 (+ doksi)
- [x] P7 — (második bővítés) az RP1: a `path-format.md`, az `R1` és az `MG8` (kívül abszolút, a kifelé mutató `../` hiba), a két T0-eset, méret ≤ 445 (+ doksi)
- [x] P8 — (harmadik bővítés) a `phase-close.py` folytatás-farka: a fő ágon állva a váltás sora és a `git switch <ág>` blokk a `/clear` előtt, a `phase-close/bugfix-resume-switch` T0-eset (+ doksi)
- [x] P9 — (negyedik bővítés) a `--list-open` `was_suspended` mezője, a `report-bug.md` szabálya (egyszer már felfüggesztett ciklus → Ág 2 kérdés nélkül), a `cycle-open/list-open-was-suspended` T0-eset (+ doksi)
- [x] P10 — (ötödik bővítés, #15) a `main-ahead-check.py` `FORMAT_EXEMPT` / `VALUES_EXEMPT`: a `synchronize-cycle`; a szinkron skilljének mondata; a `main-ahead-check/old-format-sync` T0-eset (+ doksi)
- [x] P11 — (hatodik bővítés) a scriptek: `_priority`, `cycle-renumber.py`, `--priority --before`, a roadmap eltolása, a commit-keresések, a felfüggesztés általánosítása, a `was_suspended` szűkítése, T0-esetek
- [x] P12 — (hatodik bővítés) az `/as-add-cycle-before-current` skill, a telepítő, a skill-szövegek grep-sorai, a szinkron általánosítása (+ doksi)
- [x] P5 — a meta-prompt sorai és összefoglalója, a záró próbák, a keret-teszt a kör tervével
- [x] E1 — a brainstorm lezáró táblája: `/as-report-bug brainstorm: NN` a quick-flow sora előtt; `report-bug` ≥ 4 találat mindkét nyelven
- [x] E2 — a `report-bug.md` `brainstorm: NN` bemenete (rejected-megállás, tartalom, nem link) és az `argument-hints.json` `as-report-bug` sora
- [x] E3 — a quick-flow három bővítése mindkét nyelven; a telepített `as-quick-flow` ≤ 445 sor
- [x] E4 — a projekt helyzetének visszajátszása: aktív teljes flow-s ciklus mellett `exit 2`; a hibajavító quick-flow saját ágán nem
- [x] E5 — a `qf-running-cycle` T0-eset a javítás előtt piros, utána zöld
- [x] E6 — a kötelező ellenőrzések zöldek (`grep -rn PW1 docs/` üres)
- [x] E7 — a 9. szakasz átvezetve, a régi „hibakeresésre (→ a normál flow)” söprése üres
- [x] E8 — a #14 visszajátszása: az árva mappa eltakarítva; más fájlnál `exit 1`, semmi nem törlődik; `--dry-run`; a `report-bug.md` félmondata
- [x] E9 — a `path-format.md` új sora és pontja mindkét nyelven; a `cycle-42` helyzete a javított kapun; a telepített `as-quick-flow` ≤ 445
- [x] E10 — a két T0-eset a javítás előtt piros, utána zöld; az `ag_c040` / `mtg_c099` söprése
- [x] E11 — a hibajavító ciklus vége a fő ágon: a váltás sora és a `git switch` blokk a `/clear` előtt; a felfüggesztett ágon nem
- [x] E12 — a `was_suspended` T0-esete piros, utána zöld; a `report-bug.md` szabálya mindkét nyelven; a doksi három helyén
- [x] E13 — (#15) régi formátum mellett a szinkron belépője `exit 0`, az `as-analyze` `exit 1`; a T0-eset piros, utána zöld; a szinkron skilljének mondata
- [x] E14 — (hatodik bővítés) a `D28` T0-esetei pirosak, utána zöldek
- [x] E15 — a beszúrás kétszer, a szinkron és a régi számú commitok visszajátszása; a skill telepítve

## D. Beolvasztás

- [x] merge a `main`-be, `chore: improvement-status`; a #14 és a #15 zárása (`improvement-gate.py issues`)
- [x] release-döntés (`v3.2.0`, 2026-10-29)
- [ ] a projektben (`flowx-token-exchange-java`): újratelepítés (a `cycle-12.1` hibajavító ciklus már fut)
