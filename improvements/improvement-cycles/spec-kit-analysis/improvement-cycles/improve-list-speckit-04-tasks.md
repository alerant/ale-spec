# `list-speckit-04` — Kis feladatok, hibák, ötletek; belépés és dokumentáció: feladatlista és állapot

> Az `improvements/improvement-cycles/spec-kit-analysis/improvement-cycles/improve-list-speckit-04.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `speckit-adoption` (a `main` `027bae3`-ról; a kör az `5cdae41`-en indul). A végrehajtás csak validálás után, a Felhasználó jelére indul. A menetet a `../prompt.md` vezeti.

## A. Felvétel

- [x] vázlat a spec-kit elemzés roadmapjából (2026-10-11)
- [x] `P0`: a kapuk ismerik a spec-kit köröket (`d8f7a3b`)
- [x] `Vázlat` → `Specifikáció alatt`; felvételi commit (2026-10-12)

## B. Specifikáció

- [x] a 2. szakasz újramérése a `speckit-adoption` `5cdae41`-en; új leletek: a quick-flow-ban 4–6 sor hely van (439/441, korlát 445); a `report-bug` commitja a `phase-commit.py`-on fut, de a `secrets-check.py` a `bugfix-XX/`-ben nem keres titkot; ~260 belső azonosító a doksiban, egységes definíció nélkül
- [x] `Q1` → külön kis skill: `/as-small-change` (`D1`, `D12`)
- [x] `Q2` → a `gyors` tesztek és az `implement` statikus sorai, scriptből; kódreview nincs (`D1`)
- [x] `Q3` → 3 fájl / 30 sor, scriptből mérve, a `conventions.md`-ben felülírható (`D1`)
- [x] `Q4` → saját rövid ág; PR nélkül fast-forward, PR-rel a PR-nyitás parancsa (`D1`)
- [x] `Q5` → a belső azonosítók ki a doksiból; a script-kimenetben látottak a `troubleshooting.md`-be (`D10`)
- [x] `Q6` → a javítás eredménye a generált összefoglalóban: `igazolva` / `nem igazolt` (`D5`)
- [x] `Q7` → a `08` bootstrapja választással: a teljes rendszer a kódból, vagy csak a ciklus (`D9`)
- [x] `Q8` → teljes példaciklus nincs ebben a körben (`D8`)
- [x] `FT-01`–`FT-12` egy jóváhagyásban (`D1`–`D11`)
- [x] a Dokumentáció szakasz grep-méréssel (9.)
- [x] a 6.1 Tesztelés: a `framework-test` blokk; a `--auto --dry-run` hatóköre (teljes mátrix, 1040 eset, ~35 perc)
- [x] validálás, 1. kör (`-validation.md`): 21 lelet — 16 javítható átvezetve, 5 döntés kell → `Q9`–`Q13`; saját grep-kör: további doksi-sorok a 9. szakaszba és a csomag-sorokba
- [x] `Q9` → a `.alespec-issues/` titok-literálja csak az elemzés commitjánál állít meg (`D3`)
- [x] `Q10` → az `igazolva` a JUnit-fájlból (`D5`)
- [x] `Q11` → a telepített sablonok azonosítói rövid szójegyzékben a `troubleshooting.md`-ben (`D10`)
- [x] `Q12` → a nyitólapok címsorai is számozás nélkül (`D10`)
- [x] `Q13` → ~~a quick start a munka végi teljes futás után~~ — a `Q14` felülírta (`D8`)
- [x] validálás, 2. kör (`-validation.md`, „2. kör”): 15 lelet — 13 javítható átvezetve, 2 döntés kell → `Q14`, `Q15`
- [x] `Q14` → a quick start egy célzott, szűkített T3-futásból, a záró teljes futás előtt; egy teljes futás (`D8`; a `Q13` helyett)
- [x] `Q15` → az apró út POC-mankó nagyon apró változásra, figyelmeztetéssel és előzetes elutasítással; verzió csak kérésre (PATCH — a Felhasználó pontosítása); az SDLC-elv kivétele (`D1`, `D6`)
- [x] validálás, 3. (utolsó, szűkített) kör (`-validation.md`, „3. kör”): 12 lelet — 11 javítható átvezetve, 1 döntés kell → `Q16`
- [x] `Q16` → No-VCS projektben az apró út nem indul, a quick-flow-t ajánlja (`D1`)

## C. Végrehajtás

- [x] `P1` — `secrets-check.py --paths`; a `phase-commit.py` átadja a `bugfix-XX/`-et, és kiírja a `stderr`-t; a `report-alespec-issue` a `--paths .alespec-issues`-szel hív (a `.alespec-issues/` csak ott állít meg); T0 mindkét ágra (`D3`, `Q9`) — doksi: `conventions.md` (98., 241.), directory-structure (55., 279.)
- [x] `P2` — `shared/untrusted-input.md`, beemelve a `report-bug`, a `brainstorm` és a `report-alespec-issue` skillbe (`D2`) — doksi: `skills-and-agents.md` (a három sor), `alespec-sdlc.md` (269.), directory-structure (55.)
- [x] `P3` — `report-bug`: `as-researcher` (frontmatter `subagents:`, `subagent-missing`), ítélet, súlyosság, gyanús kódút, `Reprodukáló teszt neve`, „nem hiba” lezárás; a `phase-close.py` `unincorporated_bug`-ja csak a `Rögzítve` hibajegyet számolja; az ágens `called_by`-ja és Mód B hívó-listája; T0 (`D4`, `D5`) — doksi: `skills-and-agents.md` (skill- és agent-index), `cycle-artifacts.md` (40.), `full-flow.md` 4.3, `alespec-sdlc.md` 5.1, 5.2, `model-selection.md`, directory-structure (74., 381.)
- [x] `P4` — `cycle-status.py`: hibajegyenként `igazolva` / `nem igazolt` / `nem hiba`, a JUnit-fájlból; T0 (`D5`, `Q10`) — doksi: `skills-and-agents.md` (31.), `full-flow.md` (284.), directory-structure (378.)
- [x] `P5` — `brainstorm`: „nem csináljuk”, `Ellenérvek`, `Miből látszik a siker`, `rejected`; az `01` átviszi a sikermérőt, `rejected`-nél megáll (`D6`) — doksi: `skills-and-agents.md`, `routes.md` 1.1, `cycle-artifacts.md` (91.), directory-structure (41., 355.)
- [x] `P6` — `/as-small-change`: skill (POC-figyelmeztetés, előzetes elutasítás), `small-change-check.py` (quick-flow / teljes ciklus ajánlás), `phase-commit.py` / `phase-close.py` / `cycle-open.py` / `main-ahead-check.py` / `doc_parsers.py` / `version-bump.py --small-change` (PATCH, kérésre), No-VCS-ben nem indul (`Q16`), a `brainstorm` átadó sora (`:39`, BS17, `:180`), a telepített `conventions.md` verzió-szövege (`lang/*/00-project-setup.md:156`), a `conventions.md` mezője, leírások; T0-esetek; a `small-change` T3-esete válaszlappal (`D1`, `Q15`) — doksi: `routes.md`, `lightweight-flow.md`, `skills-and-agents.md` (index, 36., 38.), `quality-gates.md` (150–169.), `conventions.md` (37., 40., 98., új mező), `platform-integration.md` (39.), `alespec-sdlc.md` (2.1, 2.2 tábla 43–44., 255., 269.), `conventions.md` (22.), `skills-and-agents.md` (24.), `routes.md` 1.1 (25.), README („Teljes ciklus vs. quick flow”, 162.), directory-structure (139., 148., 149., 171., 283., `version-bump.py`, `VERSION` 274.)
- [x] `P7` — `08`: a bootstrap-választás; az `as-doc-sync-planner` kódbázis-módja (`D9`) — doksi: `living-docs.md` (66.), `skills-and-agents.md` (agent-index), directory-structure
- [x] `P8` — README: belépő tábla, előfeltételek, hét parancs; a parancstábla a `skills-and-agents.md`-be (`D7`) — doksi: README (eleje; minden címsor számozás nélkül, `Q12`), `installation.md` (20.), `skills-and-agents.md`, directory-structure (22–23.)
- [x] `P9` — `existing-project.md`, `concepts.md` (`D9`, `D10`) — doksi: `docs/*/README.md` index, README „Dokumentáció”, directory-structure (30.)
- [x] `P10` — a doksi szerkezete: számozás, linkek, azonosítók, `troubleshooting.md` (szójegyzékkel), `DG11`, `DG12` a `docs/`-ra és a nyitólapra (`D10`, `Q11`, `Q12`) — doksi: minden `docs/*` oldal, `docs/*/README.md` index, README (Dokumentáció-tábla), `upgrade.md`, `framework-development.md` (27.), directory-structure (137.)
- [x] `P11` — a kör többi T3-esete és válaszlapja (`report-bug`, `brainstorm`, `08`); utána a célzott, szűkített T3-futás (`dev`, két parancs, `D8`) a quick start forrásának (`D11`, `Q14`)
- [x] `P12` — quick start végigvitt példával, a célzott T3-futás záró üzeneteiből (`D8`, `Q14`) — doksi: `quick-start.md`, `full-flow.md` 4.7, `docs/*/README.md` (14.), README Dokumentáció-tábla (294.)
- [x] `P13` — a meta-prompt, a záró söprés (`E11`, a `P12` után) — doksi: a meta-prompt (workflow, táblák, 7. és 9. pont, ágens-felsorolás, a kör bekezdése); a 9. szakasz minden sora átvezetve
- [x] `P14` — utólagos csomag (a Felhasználó jóváhagyásával, 2026-10-13): a jóvá nem hagyott feltevés gépi kapuja (`FT1`, `analyze-gate-check.py`), T0 `analyze-gate-check/open-assumption`
- [x] `E1` apró út: egy hívás, egy jóváhagyás, ellenőrzés, commit, beolvasztás — T3 `small-change` zöld (hu-hu)
- [x] `E2` előzetes elutasítás, POC-figyelmeztetés; a méret-őr (quick-flow / teljes ciklus) és a bukott teszt megállít; PATCH csak kérésre; No-VCS-ben nem indul; futó ciklus ágán nem indul — T0 (`small-change-check/levels`, `cycle-open/small-change`, `phase-commit/small-change-*`, `version-bump/small-change`) és T3 `small-change.size` zöld
- [ ] `E3` bemásolt utasítás idézve, token kitakarva, a titok-literál megállít — az élő viselkedés (T3) a munka végi közös futásban
- [x] `E4` „elvárt viselkedés” ítélet, felfüggesztés nélkül — T3 `report-bug.not-a-bug` zöld (a `phase-commit` javítása után a munkafa is tiszta)
- [x] `E5` `igazolva` csak zöld reprodukáló teszttel — T0 `cycle-status/bug-results`
- [ ] `E6` brainstorm `rejected`, a két új szakasz — az élő viselkedés (T3) a munka végi közös futásban
- [ ] `E7` a `08` bootstrap-választása, a kódból kért terv — az élő viselkedés (T3) a munka végi közös futásban
- [x] `E8` README belépő tábla, előfeltételek, ≤ 400 sor; a quick start lépései — 314 sor; a quick start lépésenként parancs, fájl, záró üzenet
- [x] `E9` `docs-tree-check.py` zöld a `DG11`-gyel és a `DG12`-vel — `docs-tree-check.py` zöld
- [x] `E10` a quick-flow ≤ 445 sor — 439/441
- [x] `E11` záró söprés, a kötelező ellenőrzések zöldek — a `P13` söprése
- [ ] a kör keret-tesztje (`--auto --plan`) — a munka végén, egyben

## D. Beolvasztás

- [x] a `speckit-adoption` ág a `main`-be a négy kör után, a Felhasználó döntésére; `chore: improvement-status`; kiadás-döntés
- [x] a beolvasztás a `can-merge` megkerülésével, a Felhasználó döntésére (2026-10-13) — lásd a lista Naplóját
- [x] kiadás: `v2.0.0` (MAJOR), 2026-10-13
