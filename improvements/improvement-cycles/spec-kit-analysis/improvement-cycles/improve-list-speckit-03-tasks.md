# `list-speckit-03` — Rövid projekt-beállítás egy jóváhagyással, és a gépies git-lépések scriptbe: feladatlista és állapot

> Az `improvements/improvement-cycles/spec-kit-analysis/improvement-cycles/improve-list-speckit-03.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `speckit-adoption` (a `main` `027bae3`-ról; a kör az `f2d2e56`-on indul). A végrehajtás csak validálás után, a Felhasználó jelére indul. A menetet a `../prompt.md` vezeti.

## A. Felvétel

- [x] vázlat a spec-kit elemzés roadmapjából (2026-10-11)
- [x] `P0`: a kapuk ismerik a spec-kit köröket (`d8f7a3b`)
- [x] `Vázlat` → `Specifikáció alatt`; felvételi commit (2026-10-12)

## B. Specifikáció

- [x] a 2. szakasz újramérése a `speckit-adoption` `f2d2e56`-on; új leletek: a `01`/`02` csak a git-szakaszt olvassa, a flow-mezőt senki, nincs formátum-jelölő, a kézi lezáró commitok, Python-minimum 3.9, cp1252-hibák
- [x] `Q1` → a mag: git (merge-stratégiával, access-próbával), stack, teszt-stack, teszt-futtatás, Sonar, szkennerek; a CI/CD-átállás külön téma (`D1`)
- [x] `Q2` → B-minta a `00`-ban; „még nincs eldöntve” bármelyik nem-mag sorra; a fázis megáll és a `00`-ra irányít (`D1`, `D2`)
- [x] `Q3` → nem visszafelé kompatibilis; a projekt fájljait a felhasználóval javíttatjuk (`D3`, `D9`)
- [x] `Q4` → formátum-jelölő, felismerés a belépőben, `/as-project-setup frissítés` (`D3`)
- [x] `Q5` → `phase-commit.py` minden ciklusmappát lezáró commitra, indokolt kivételekkel (`D8`)
- [x] `Q6` → egy hívás a `phase-close` kimenetével; `OUTSIDE` → `exit 1`, `--keep` (`D8`)
- [x] `Q7` → `git-preflight.py --json` + a `main-ahead-check.py` bővítése (`D7`)
- [x] `Q8` → token nélküli T0-csoport, egy új T3-eset a munka végén (`D13`)
- [x] `FT-01`–`FT-09` egy jóváhagyásban (`D4`–`D6`, `D9`–`D12`)
- [x] a Dokumentáció szakasz grep-méréssel (9.)
- [x] a 6.1 Tesztelés: a `framework-test` blokk; a `--auto --dry-run` hatóköre (teljes mátrix, 998 eset, ~50 perc)
- [x] validálás, 1. kör (`-validation.md`, részletes): 24 lelet — 19 javítható átvezetve, 5 döntés kell → `Q9`–`Q13`
- [x] `Q9` → `undecided` és a deploy öt állapota angol literálként, két mezőn; a `02` figyelmeztet és kérdez; vezérelv: ajánlás és parancs minden üzenetben (`D2`)
- [x] `Q10` → a `phase-commit.py` fázistáblája dönti el a commit tartalmát (`D8`)
- [x] `Q11` → a quick-flow megvalósítás-záró commitja is a scripten (`D8`, `D12`)
- [x] `Q12` → sablon-alakú ágnév, `--jira`; a régit a `frissítés` fordítja (`D3`, `D6`)
- [x] `Q13` → a telepítő írja be a Python-parancsot a telepített fába (`D11`)
- [x] validálás, 2. kör (`-validation.md`, „2. kör”): 17 lelet — 15 javítható átvezetve, 2 döntés kell → `Q14`, `Q15`
- [x] `Q14` → a próba-telepítés két mezője: állapot (öt literál) és mód (`sandbox` / `local-cluster`) (`D2`)
- [x] `Q15` → a kiinduló állapotok újragenerálása a `P2` után, és a záró futás előtt még egyszer, ha kell (`D13`)
- [x] validálás, 3. kör (szűkített): 10 lelet, mind javítható, átvezetve
- [x] validáló commit → `Végrehajtásra kész` (`2b0b1c6`)
- [x] a doksi ütemezése csomagonként, `E15` → szűkített újravalidálás: 10 lelet, mind javítható, átvezetve
- [x] új validáló commit → `Végrehajtásra kész`

## C. Végrehajtás

- [x] `P1` — az `undecided` és a deploy öt literálja (a próba-telepítés két mezőjével), formátum-jelölő, közös olvasók, script-olvasók megállása, a `lang-parity-check.py` táblái, `f_default_flow` törlése (`D2`, `D3`, `D5`)
- [x] `P2` — a `00` rövid beállítása: mag, javasolt-értékes tábla, próbák, minőségellenőrzés, sablon (`D1`, `D2`, `D3`, `D5`, `D6`); utána a kiinduló állapotok újragenerálása (`Q15`)
- [x] `P3` — `/as-project-setup frissítés`, hatókör-őr (`D3`, `D4`)
- [x] `P4` — a fázis belépője: `main-ahead-check.py` (jelölő → felfüggesztés → szükséges mezők), `context-check` egy hívás, a `02` deploy-figyelmeztetése, a deploy-literálok szöveges olvasói (`D2`, `D3`, `D7`)
- [x] `P5` — `git-preflight.py --json`, a `git-preflight.md` szűkítése (`D7`)
- [x] `P6` — `cycle-open.py`, a `01`, a `report-bug` és a `02` tartalékának szűkítése (`D6`)
- [x] `P7` — `phase-commit.py`, minden lezáró commit egy hívásra (`D8`, `D10`)
- [x] `P8` — `round-log.py --items-file / --findings-file`, `file-writes` szabály (`D9`)
- [x] `P9` — Python-választás, a telepítő írja be a Python-előtagot, közös UTF-8 (`D11`)
- [x] `P10` — quick-flow (7/o), méret ≤ 445 (`D12`)
- [x] `P11` — `T0/scripts/*`, T1/T1′ Python-esetek, a T3 új `00`-esete és válaszlapjai, a `script-calls` újrarögzítése; az állapotok újragenerálása a `P2` után (és szükség szerint a végén) (`D13`)
- [x] `P12` — a meta-prompt kör-bekezdése és a záró doksi-söprés (`E15`); a 9. szakasz minden más sora (a meta-prompt táblasorai is) a saját csomagja commitjában

### Elfogadási próbák

- [ ] `E1` — az új T3-eset (`00-project-setup.mag`) zöld, ≤ 8 válasz, két `undecided` sor — a munka végi közös futásban
- [x] `E2` — az `undecided` olvasói `exit 2` javaslattal és paranccsal; a deploy nem kész állapotainál kimondott kihagyás (T0)
- [x] `E3` — régi formátum → `exit 1` a fő ágon, `as-merge`-dzsel, CI-ben (T0); a `frissítés` kézi próbája
- [x] `E4` — `cycle-open.py` (T0)
- [x] `E5` — grep: `git switch -c` és kézi lezáró commit nem marad (a kivételekkel)
- [x] `E6` — `git-preflight.py` négy ága; felfüggesztés `as-merge-deploy-test`-tel és No-VCS-ben (T0)
- [x] `E7` — `round-log.py --items-file` (T0)
- [x] `E8` — `phase-commit.py` fázistábla, `OUTSIDE`, `--keep`, hiányzó script (T0)
- [x] `E9` — Python-választás (T1/T1′), a telepített előtag és a cp1252 (T0)
- [x] `E10` — quick-flow ≤ 445 sor
- [x] `E11` — grep: a flow-mező és a régi deploy-értékek nem maradnak
- [x] `E12` — paritás, termék-szöveg, doksi-fa, improvement-status, T0 zöld
- [x] `E13` — (a grep-rész; az `E1` esetének része a munka végi közös futásban) — hatókör-őr (grep + az `E1` esetén nincs új forrásfájl)
- [x] `E14` — a `02` deploy-figyelmeztetése és az üzenetek javaslata (grep + T0)
- [x] `E15` — záró doksi-söprés: a megszűnt fogalmak nulla találat; minden 9. szakasz-sor a csomagjában

## D. Beolvasztás

- [x] a kör lezárása a közös ágon (`can-merge` a lezárhatóságra), a `main`-be olvasztás a munka végén, a Felhasználó döntésére
- [x] `chore: improvement-status` a `main`-en
- [x] kiadás-döntés (MAJOR: a `conventions.md` formátuma nem visszafelé kompatibilis)
- [x] a beolvasztás a `can-merge` megkerülésével, a Felhasználó döntésére (2026-10-13) — lásd a lista Naplóját
- [x] kiadás: `v2.0.0` (MAJOR), 2026-10-13
