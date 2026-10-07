# `list20.1` — 20.1 improvement: feladatlista és állapot

> A `prompts/improve-list20.1.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> **Helye a sorban:** a `list20` után, a `list21` és a `list22` előtt. Branch: `improve-list20.1` (a `main`-ről).
> **Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` · `product-text-check.py` · a quick-flow sorszáma (≤ 445) · napló-sor a forrás 7.-ében. A végrehajtás csomagonként commitol (a forrás 8./7.).

---

## A. Felvétel

- [x] a kör felvéve, branch létrehozva (2026-10-06)
- [x] a két hibaelemzés (`analizis1.md`, `analizis2.md`) feldolgozva, az állításaik a keret forrásán ellenőrizve (a forrás 2.)
- [x] a Felhasználó drift-modellje felvéve (2. téma)
- [x] a Felhasználó további témái felvéve: Sonar és biztonsági ellenőrzések (9.), fázis-záró commit (10.), a távoli deploy életciklusa (11.)

## B. Mérések

- [x] a `cycle-01` `03b` újrafutása (`6f3693a`) célzott volt-e — igen; a költség az `05` teljes újradiagnózisa (M1) → `D9` szűkítve
- [x] a lint-prototípus újraírása és lefuttatása a korpuszon — 7/7 valódi hiba, 84 tiszta cellán 0 jelzés; új hiba: a pipe (M2, M3)
- [x] a `contract-guard.py`: szerkezeti összevetés a kapuk parsereivel, kivétel a drift által megnevezett tételekre (M4) → `D13`
- [x] Cursor: `claude-opus-5-5-high`; a szinten csak az `analyzer` (M5) → `D12`
- [x] Sonar: az `00` nem kérdez, a helyi szervert semmi nem indítja, a flowx `06`-ban egy projekt-saját riport-generátor miatt futott (9. téma)
- [x] fázis-záró commit: a szabály hét skillben kimondva, a kérdés forrása a fázis eleji munkafa-ellenőrzés és a platform alapszabálya (10. téma)
- [x] deploy: két állapot, a flowx `00` működőnek állított egy még nem létező deployt, projekt-szintű dev-teszt készlet nincs (11. téma)
- [x] platformonként (élő próba): elég-e a skill-szöveg a kérdés nélküli commithoz, vagy kell a projekt-szintű utasításfájl is — `D26` (2026-10-06: Claude Code, Cursor, Antigravity: elég; Copilot: nem mérhető, lásd `P14` nyitott tétele)

## C. Specifikáció

- [x] `Q1`–`Q21` lezárása (a forrás 4.)
- [x] a nyitott részletek: új `drift-check.py` (`Q14`); az `05` újrafutása a változásra szűkítve (`Q13`)
- [x] konzisztencia-ellenőrzés: ellentmondások javítva, a quick-flow és az ágens-szerződések témánként (3.11), az új mezők nyelvi kulcsai, a csomagok sorrendje
- [x] az ágens-javaslatok jóváhagyva (a forrás 3.12): `D5`, `D7`, `D8`, `D10`, `D12`, `D16`, `D27`
- [x] a drift-fájlok formátuma és a `drift-check.py` kilépési kódjai (a forrás 3.13)
- [x] a meta-prompt új elveinek szövege: `7/s`, `7/t`, `7/u` (a forrás 9.)
- [x] a cella-ellenőrzés prototípusa és határeset-táblája a forrásban (A. függelék)
- [x] a végrehajtási utasítás: egy futásban, megállás nélkül, a tesztekkel együtt (a forrás 8.)
- [x] a specifikáció lezárva (2026-10-06)

## D. Végrehajtás (a Felhasználó jelére; egy futásban, megállás nélkül — a forrás 8. szakasza)

> Sorrend: `P1` → `P2` → `P3` → `P7` → `P9` → `P10` → `P4` → `P5` → `P6` → `P8` → `P11` → `P13` → `P14` → `P15` → `P16`, majd a záró összefoglaló. A `nyitott:` tételek ide, a csomag sora alá kerülnek.

- [x] `P1` — közös parser-modul (`split_cells`, `parse_matrix`), a pipe-javítás, `run-tests.py --lint` (`G1`–`G6`, `S1`), `shlex`-darabolás, statikus ellenőrzés minden soron, `${VAR}`-gyűjtés, `--dry-run`, `load_secrets()` (`D1`, `D4`)
- [x] `P2` — `analyze-gate-check.py` `PH2` (`D2`)
- [x] `P3` — a cella-szabály és a lint a skillekben: `03b`, `quality-check-plan-test`, `fix-mode-plan`, `06` PH1, `07` belépő, `00`, quick-flow (`D2`)
- [x] `P4` — drift-modell, gépi rész: új `drift-check.py`, a közös parser-modul második része, `contract-guard.py`, `write-scope-check.py` (`plan`/`spec`/`tasks` + roadmap), `failure-counter.py`, `cycle-status.py`, `failed-validation.py`, nyelvi kulcsok (`D13`, `D16`, `D17`)
- [x] `P5` — drift-modell, szöveges rész: `shared-*/drift.md`, `validate-loop.md`, `06`, `07`, `08`, `09a`, `02`/`03a`/`03b` újrafutás, `input-from-prev.md`, `validation-failure-input.md` kivezetése, `fix-mode-implement.md` + `implement-fixer`, quick-flow (`D13`–`D16`, `D18`)
  - [ ] nyitott: a 26. próba (az `analyzer` bizonyíték nélküli keretrendszer-állítása legfeljebb `Suggested`, „feltételezés” jelöléssel) élőben nem volt kiváltható: két elrendezésben (egy ellentmondó és egy önkonzisztens „a Fastify alapértelmezése” megjegyzéssel a tervben) az `analyzer` egyszer sem tett ilyen állítást. A szabály szövegben él (`agents-*/analyzer.md`), gépi kapu nem méri. Lehetőség: egy célzott fixture (egy terv, amelynek egyetlen kérdése egy keretrendszer-alapértelmezés) a `list22` tesztkészletében
- [x] `P6` — roadmap: `Input from prev cycle`, `Input for future cycles`, az `as-add-cycles` beosztása (`D17`)
- [x] `P7` — környezeti előfeltételek: a `07` belépője, eszköz-verzió, a `00` próbafuttatása (`D4`)
- [x] `P8` — a közös teszt-infrastruktúra a tervben; a `06` hiányánál drift (`D5`)
- [x] `P9` — `FD7` / `csere:`, `MK2` teljes lista, bizonyíték nélküli állítás (`D7`, `D8`)
- [x] `P10` — az `05` újrafutása lezárt futás után, záró ellenőrzés a korlátnál, az `analyzer` diffre szűkített hatóköre (`D9`, `D10`)
- [x] `P11` — Cursor: az `analyzer` mért, rögzített modellje, a telepítő ellenőrzése (`D12`)
- [x] `P13` — Sonar és biztonsági ellenőrzések: az `00` interjúja, a sablon, automatikus helyi indítás, SARIF-ítélet, `Sonar in CI`, a `03b` szabálya, a `Fázis` oszlop és a `06` statikus lépése (`D19`–`D24`)
- [x] `P14` — fázis-záró commit kérdés nélkül: közös mondat minden commitoló skillben, a fázis eleji ellenőrzés szűkítése, a platform utasításfájlja (`D25`–`D27`)
  - [ ] nyitott: a Copilot CLI (`copilot -p`, a VS Code-ba telepített változat) a keret telepítése után el sem indul: „Static system messages and tool definitions exceed the model's usable context budget” — az alapmodellel, a `claude-sonnet-5`-tel és a `gpt-5.6-sol`-lal is (a `claude-opus-5-5` nem elérhető). A telepített `.github/instructions/` 22 fájlja együtt 1,6 MB, és a CLI mindet statikus kontextusként tölti be. Ez nem ennek a körnek a változása, hanem a Copilot-telepítés alakja; a `D26` Copilotra emiatt nem mérhető. Lehetőségek: a Copilot-skillek `applyTo` mezővel vagy a `.github/skills/` alá telepítve; a kérdés egy külön kör tárgya
- [x] `P15` — deploy-életciklus: `Deploy állapota` (`under construction`), a telepítőt építő ciklus, állandó dev-teszt készlet a projekt-táblában (`D28`–`D31`)
- [x] `P16` — dokumentáció HU+EN, meta-prompt: állapot-bekezdés, script-tábla, új elvek
- [x] elfogadási próbák (a forrás 6., 1–29) — csomagonként a hozzá tartozók, a 29. élő próba a flowx klónján (28 zöld; a 26. élőben nem volt kiváltható — `nyitott:` tétel a `P5` alatt)
- [x] telepítési próba: `install.sh` egy scratchpad-projektbe, HU és EN, legalább `claude` és `cursor` platform (2026-10-07: mind a négy kombináció `exit 0`, 22 skill, 12 ágens, az új `drift-check.py` és `doc_parsers.py` a scripts-mappában, feloldatlan INCLUDE és nyelvi token nincs; a telepített `drift-check.py` és `run-tests.py --deploy-state` a célprojektben fut, EN projektben angol mezőnevekkel)
- [x] záró összefoglaló: kész csomagok, próbák eredménye, `nyitott:` tételek (2026-10-07)

## E. Pótlás a végrehajtás után

- [x] `P17` — dokumentációs pótlás HU+EN (a forrás B. függeléke): `process-diagram.md`, `alespec-sdlc.md`, `centralized-ci.md`, `cycle-artifacts.md`, `quality-gates.md`, `lightweight-flow.md`, `installation.md`, a nyitólapok és a `quick-start.md`; ellenőrzés: paritás (default + `--strict`), docs-fa, termék-szöveg
  - [x] nyitott → megoldva (a Felhasználó kérésére, a `P17` kiegészítéseként): `prompts/skills-{hu,en}/09-merge-deploy-test.md` 236. sora: a tábla `exit 2/3/4`-énél „a helyes fázis a `03b`” — a kör modelljében a tábla cellahibája mechanikus javítás, a `Javasolt fázis` értékkészletében nincs `03b`; skill-szöveg, a `P17` (docs) határán kívül → a `list20.2`-be — helyette itt javítva: a cellahiba helyben, mechanikusan (`--lint` + `contract-guard.py`, csak a dev-teszt fut újra), az `exit 4`/`exit 2` javasolt fázis nélkül, a terv tartalmi hiánya `06` (drift); a bukás-szakasz és a folytató üzenet `03b`/`03a` útja is kivezetve
