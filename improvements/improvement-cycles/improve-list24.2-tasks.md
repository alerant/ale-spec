# `improve-list24.2` — a validált kód és a commitolt kód eltérése már a `07`-ben: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list24.2.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list24.2` (a `main` `3723a7e`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítve, az ág létrehozva (`improve-list24.2`)
- [x] a projekt-eset mérve, a mai `main`-en reprodukálva; a mellékhiba mérve (racy index, 7/60)
- [x] a lista és a feladatlista megírva, felvételi commit

## B. Specifikáció

- [x] `Q1` — mi számít validált kódnak nem követett fájl mellett → A (`L24.2-D1`, `L24.2-D2`)
- [x] #11, #12 a kör forrása; `Q2` — hol álljon meg az idegen `specs/` út → minden fázis-záró commit (`L24.2-D7`); `L24.2-D8`
- [x] a hiba végleges kizárásának próbája: `L24.2-D9` (lánc-garanciák, 21 forgatókönyv + 300 véletlen sorozat), `Q3` → `type: e2e` (`L24.2-D10`), `L24.2-D11` (a projekt visszajátszása)
- [x] `Q4` — a végigfutás ellenőrzése a `07`-en → (a) szigorú végállapot + a ⚠ sor vagy a megállás
- [x] `Q5` — a `01` A. módja és a `D7` → (b) a `:195` a `:285`-höz igazodik
- [x] `Q6` — a `D7` helye → (b) csak a `phase-commit.py`
- [x] validálás (`/asdev-validate-improvement improve-list24.2`): 1. kör 24 lelet (23 javítva, 1 → `Q4`), 2. kör 13 lelet (12 javítva, 1 → `Q5`), 3. kör 5 lelet (4 javítva, 1 → `Q6`)

## C. Végrehajtás

- [x] `P1` — `framework_files.py`: `.gitignore` nem kód, `tree_fingerprint()`, `copy2`; T0-esetek
- [x] `P2` — `pr-round.py`, `run-tests.py`, `validate-gate-check.py`, nyelvi kulcsok; T0-esetek
- [x] `P3` — `phase-commit.py` ujjlenyomat-ellenőrzése a `07` / `validate-quick-flow` záró commitja előtt, `phase-commit.md`; T0-esetek
- [x] `P3b` — idegen, nem követett `specs/` út: megállás minden fázis-záró commitnál (csak a `phase-commit.py`, `Q6`); T0-esetek
- [x] `P3c` — lánc-tesztek (`fingerprint-chain`): `G1`–`G3`, 21 forgatókönyv, 300 mag; a régi scriptekkel piros
- [x] `P4` — promptok: `09-merge-deploy-test.md`, `lang/09-merge.md`, `09b-merge.md` 2/a, `validate-steps.md`, `validate-quick-flow.md` záró commit-lépése, a fázist záró skillek commit-lépése (`01`, `06`, `08`, `quick-flow`, `synchronize-cycle`, `report-bug`), `01-add-cycles.md:195` és `:192` (`Q5`), `as-test-reviewer` (hu, en)
- [x] `P4b` — végigfutás: teszttermék a `07` előtt, új ellenőrzések a `07`, `08`, `09b` lépésen
- [x] `P5` — dokumentáció és meta-prompt; kötelező ellenőrzések; a projekt visszajátszása (`E13`); keret-teszt a kör tervével (`e2e`)

## Elfogadás

- [x] `E1` — a projekt-eset a `07` záró commitján (`exit 1` → `.gitignore` → `exit 0` → `fresh` zöld)
- [x] `E2` — a `07`-ellenőrzés nélküli régi kör: `kind: untracked`, `/as-validate` nélkül
- [x] `E3` — a `--add <fájl>` út
- [x] `E4` — a zöld kör után módosított követett fájl → új kör
- [x] `E5` — `framework-files/racy-index` (a régi kóddal piros)
- [x] `E6` — régi `results.json`, fa nélkül → a régi képlet megnevezve
- [x] `E7` — a `run-tests.py` két ⚠ sora
- [x] `E14` — a `01` A. módja (`Q5`)
- [x] `E8` — a kötelező ellenőrzések és a keret-teszt a kör tervével (`e2e`)
- [x] `E9` — #12: idegen `specs/` út → `07` és `06` megáll
- [x] `E10` — az `as-test-reviewer` szabálya mindkét nyelven
- [x] `E11` — a lánc: 21 forgatókönyv + 300 mag zöld; a régi scriptekkel `G1`/`G2`-sértéssel piros
- [x] `E12` — a végigfutás (`Q4`), a költség és az idő a Naplóban
- [x] `E13` — a projekt visszajátszása (`084c820`, `9839a00a`)

## D. Beolvasztás

- [x] `can-merge`, merge a `main`-be, `chore: improvement-status`
- [x] a #11 és a #12 lezárása (`improvement-gate.py issues`), megerősítés után (2026-10-26)
- [x] release-döntés (2026-10-26: nincs release)
