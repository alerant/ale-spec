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
- [x] a 6.1 Tesztelés: a `--auto --dry-run` hatóköre (teljes mátrix, 953 eset, ~37 perc)
- [x] `Q6` → az `as-` átnevezés a forrásban (`D12`)
- [x] `Q7` → a quick-flow egy sorral rövidebb, ≤ 445 marad (`D10`, `P9`, `E13`)
- [x] `Q8` → a gyökérbe írt közös keretfájlok a platform listájában, eltávolításkor egyeztetéssel; a `.gitignore` sorai maradnak (`D2`, `D5`)
- [x] `Q9` → a centralizált CI `--force`-a sem írja felül a projekt fájlját; a doksi a teendőt kimondja (`D6`, `E12`)
- [x] `Q10` → lista nélkül minden létező célfájl ütköző (`D6`)
- [x] validálás (`improvement-validator`, `-validation.md`): 23 lelet, 18 javítva, 5 → `Q6`–`Q10` (első kör)
- [x] `Q11` → a kereté: saját lista, bármely más platform listája, rögzített keret-útvonal; több platform egymás után ütközés nélkül (`D6`, `E14`)
- [x] `Q12` → eltávolításkor a `settings.json` és a `.gitignore` titok-tiltása marad (`D5`)
- [x] második validálási kör: 9 lelet, 7 javítva, 2 → `Q11`, `Q12`
- [x] `Q13` → a hash közös frissítése csak a rögzített keret-útvonalakra; más közös utat a telepítés kivesz a másik platform listájából (`D6`, `D8`, `E14`)
- [x] harmadik (utolsó) validálási kör: 11 lelet, 10 javítva, 1 → `Q13`
- [x] kiegészítés: az `/as-version` skill szövege és leírása a `P7`-be (a Felhasználó kérdésére)
- [x] szűkített újravalidálás: 5 lelet, mind javítva → `Végrehajtásra kész`

## C. Végrehajtás

- [x] `P1` — bash 3.2 (`lower()`, a `read -i` helyett Windows-mintájú előtöltés) és `install.ps1` BOM; a három gépi őr (`D1`)
- [x] `P2` — rendrakás: státuszsor, `as-mine/` és `docs/talks/` → `demo/to-be-reviewed/`, symlink-szöveg és függvénynév, `VERSION` + `export-subst` (`D9`)
- [x] `P3` — a nyilvántartás fájllistája: `write_tracked()`, `schema: 2`, a három fájlfajta, `source_url` (`D2`, `D7`)
- [x] `P4` — `--plan` a helperben; módosítás-felismerés, takarítás, a lista nélküli telepítés megállítása; a kézi takarító listák kivezetése (`D3`, `D4`)
- [x] `P5` — `--uninstall` / `-Uninstall` (`D5`)
- [x] `P6` — névütközés: a keret fájlja a saját / más platform listája vagy rögzített útvonal; a projekt fájlját a `--force` sem írja felül; több platform ütközés nélkül (`D6`)
- [x] `P11` — a subagentek `as-` előtagja: átnevezés, hivatkozások (kézzel ellenőrizve), `models.json`, `AGENT_MODEL_KEYS`, `READONLY_AGENTS`, `_ANTIGRAVITY_LEGACY_NO_GLOB`, `descriptions.json`, `product-text-check.py` PT7 + `RETIRED`, referencia-jegyzék (`D12`)
- [x] `P7` — `/as-version --verify` és `--check`: script, súgó (`status-keys.json`), `version.md` (hu, en), `descriptions.json`, `script-calls` alapsor (`D7`)
- [x] `P9` — `argument-hints.json`, a Claude- és a Copilot-ágon a frontmatterbe, a `lang-parity-check.py` új ellenőrzése; a quick-flow ≤ 445 sor (`D10`)
- [x] `P8` — a Codex hívási alakjának mérése interaktív munkamenetben; ha kell, `$`-csere a Codex-ágon és a parancsot kiíró scriptekben (`D8`)
- [x] `P10` — `upgrade.md`, az `installation.md` ⚠ dobozainak törlése, a doksi a 9. szakasz szerint (`D11`)
- [x] `E1` bash 3.2 konténerben zöld, `.ps1` BOM, a három őr
- [x] `E2` a nyilvántartás fájllistája
- [x] `E3` módosított fájl: megállás / `--force`
- [x] `E4` a megszűnt fájl takarítása
- [x] `E5` `--uninstall`
- [x] `E6` ütköző projektfájl, `--force` sem írja felül
- [x] `E7` `--verify`, `--check`, `source_url` hitelesítő adat nélkül; az `/as-version` skill és leírása mindkét nyelven
- [x] `E8` a Codex hívási alakja mérve
- [x] `E9` státuszsor, `demo/to-be-reviewed/`, symlink, zip-verzió
- [x] `E10` `upgrade.md`, nincs migrációs doboz
- [x] `E11` `as-` előtagú subagentek
- [x] `E12` lista nélküli telepítés megáll
- [x] `E13` `argument-hint` platformonként
- [x] `E14` több platform egy projektben, ütközés nélkül
- [ ] a kör tesztjei: `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/spec-kit-analysis/improvement-cycles/improve-list-speckit-01.md` zöld — **a munka végére halasztva** (T0+T1+T1′ zöld, 459 pass; a teljes futás a `main`-merge előtt, egyszer)
- [ ] `Végrehajtás kész`

## D. Lezárás (a közös ágon)

- [x] `can-merge` (a kör lezárhatósága a `speckit-adoption` ágon; `main`-merge és kiadás nincs)
- [x] `chore: improvement-status` — a tábla frissítve
- [x] a beolvasztás a `can-merge` megkerülésével, a Felhasználó döntésére (2026-10-13) — lásd a lista Naplóját
- [x] kiadás: `v2.0.0` (MAJOR), 2026-10-13
