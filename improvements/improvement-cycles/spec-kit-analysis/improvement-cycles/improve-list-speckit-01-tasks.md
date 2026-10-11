# `list-speckit-01` — A telepítő: élő hibák, rendrakás, védett frissítés és eltávolítás: feladatlista és állapot

> Az `improvements/improvement-cycles/spec-kit-analysis/improvement-cycles/improve-list-speckit-01.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `speckit-adoption` (a `main` `027bae3`-ról; a kör a `d8f7a3b`-n indul). A végrehajtás csak validálás után, a Felhasználó jelére indul. A menetet a `../prompt.md` vezeti.

## A. Felvétel

- [x] vázlat a spec-kit elemzés roadmapjából (2026-10-11)
- [x] `P0`: a kapuk ismerik a spec-kit köröket (`d8f7a3b`)
- [x] `Vázlat` → `Specifikáció alatt`; felvételi commit (2026-10-12)

## B. Specifikáció

- [x] a 2. szakasz újramérése a `speckit-adoption` `d8f7a3b`-n; új lelet: `install.sh:184` `read -i` (bash 4), konténerben mérve
- [x] `Q1` → nincs valódi gép: bash 3.2 a `bash:3.2` konténerben, PS 5.1 gépi őrrel és szimulációval (`D1`, `E1`)
- [x] `Q2` → a subagentek `as-` előtagot kapnak ebben a körben (`D12`, `P11`, `E11`)
- [x] `Q3` → van hitelesített Codex CLI; a mérés a `P8`-ban, interaktív munkamenetben (`D8`)
- [x] `Q4` → a `demo/` marad; az `as-mine/` és a `docs/talks/` a `demo/to-be-reviewed/` alá (`D9`)
- [x] `Q5` → a telepítő sem foglalkozik a régi telepítésekkel; lista nélkül megáll, a kézi takarító listák kivezetve (`D3`, `D4`, `D12`, `E12`)
- [x] `D1`–`D10` egyenként elfogadva; a `D10` platform-méréssel (Claude + Copilot); `D11` módosítással (a doksi nem visszafelé kompatibilis)
- [x] a Dokumentáció szakasz grep-méréssel (9.)
- [x] a 6.1 Tesztelés: a `--auto --dry-run` hatóköre (teljes mátrix, 953 eset, ~54 perc)
- [ ] validálás (`improvement-validator`, `-validation.md`), a leletek lezárása → `Végrehajtásra kész`

## C. Végrehajtás

- [ ] `P1` — bash 3.2 (`lower()`, a `read -i` helyett Windows-mintájú előtöltés) és `install.ps1` BOM; a három gépi őr (`D1`)
- [ ] `P2` — rendrakás: státuszsor, `as-mine/` és `docs/talks/` → `demo/to-be-reviewed/`, symlink-szöveg és függvénynév, `VERSION` + `export-subst` (`D9`)
- [ ] `P3` — a nyilvántartás fájllistája: `write_tracked()`, `schema: 2`, a három fájlfajta, `source_url` (`D2`, `D7`)
- [ ] `P4` — `--plan` a helperben; módosítás-felismerés, takarítás, a lista nélküli telepítés megállítása; a kézi takarító listák kivezetése (`D3`, `D4`)
- [ ] `P5` — `--uninstall` / `-Uninstall` (`D5`)
- [ ] `P6` — névütközés, `--force` sem írja felül a projekt fájlját (`D6`)
- [ ] `P11` — a subagentek `as-` előtagja: átnevezés, hivatkozások (kézzel ellenőrizve), `models.json`, `AGENT_MODEL_KEYS`, `descriptions.json`, referencia-jegyzék (`D12`)
- [ ] `P7` — `/as-version --verify` és `--check` (`D7`)
- [ ] `P9` — `argument-hints.json`, a Claude- és a Copilot-ágon a frontmatterbe (`D10`)
- [ ] `P8` — a Codex hívási alakjának mérése interaktív munkamenetben; ha kell, `$`-csere a Codex-ágon és a `phase-close.py`-ban (`D8`)
- [ ] `P10` — `upgrade.md`, az `installation.md` ⚠ dobozainak törlése, a doksi a 9. szakasz szerint (`D11`)
- [ ] a kör tesztjei: `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/spec-kit-analysis/improvement-cycles/improve-list-speckit-01.md` zöld
- [ ] `Végrehajtás kész`

## D. Lezárás (a közös ágon)

- [ ] `can-merge` (a kör lezárhatósága a `speckit-adoption` ágon; `main`-merge és kiadás nincs)
- [ ] `chore: improvement-status` — a tábla frissítve
