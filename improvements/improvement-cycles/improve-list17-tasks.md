# `list17` — feladatlista és állapot

> A `prompts/improve-list17.md` minden döntésének és érintett fájljának végrehajtási állapota.
> `[x]` = kész, `[ ]` = hátra van. Minden tétel mellett a forrás (`L17-Dn`, `Qn`, szakaszszám).
> A csomagolást és a sorrendet a forrásdokumentum **6.** szakasza rögzíti; a betűjelek itt a
> csomagokat követik (`P0`–`P15`, `P10a`/`P10b`). **A végrehajtási sorrend a forrás 6.0-jában áll** — ez a fájl fizikai sorrendje nem az.
> **Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` ·
> ágens-változásnál `sync-gemini-agents.py` · quick-flow-változásnál a telepített méret ≤ 445 sor
> mindkét nyelven · napló-sor a forrás 10.-ében · **STOP**. Commit csak kérésre.
> **A végrehajtás csak a Felhasználó kifejezett jelére indul** (`L17-D13`).

---

## A. Tervezés (a forrásdokumentum)

- [x] Hatókör (0.1), fogalmak (0.2), mért állapot (2.1–2.18)
- [x] Döntések témánként (3.1–3.16), témánkénti dokumentációs táblák
- [x] Elvetett alternatívák (4.), a `10.2` vázlata (5.), a riport-vázlat (8.), a meta-szabály (9.)
- [x] Végrehajtási csomagok és sorrend (6.)
- [x] `P0` — `Q1` → `L17-D114` (szabály: definíció a termékben, vagy ki)
- [x] `P0` — `Q2` → `L17-D115` (a `CE` kódok az új lépés-sorhoz, definíció a termékben)
- [x] `P0` — `Q3` → `L17-D116` (kapu + meta-prompt szabály)
- [x] `P0` — `Q4` → `L17-D117` (mérve: a kapu csak az első két cellát olvassa)
- [x] `P0` — `Q17` → `L17-D118`
- [x] `P0` — `Q18` lezárva → `L17-D78`
- [x] `P0` — `Q19` lezárva → `L17-D79`
- [x] `P0` — `Q28` lezárva → `L17-D80` (felülírva: `L17-D93`)
- [x] `P0` — `Q20` lezárva → `L17-D81`
- [x] `P0` — `Q21` lezárva → `L17-D84`
- [x] `P0` — `Q30` előzménye: egy skill, két hely → `L17-D91`–`D95` (a `D80` felülírva: `D93`)
- [x] `P0` — `Q22`, `Q24` → a `L17-D91` következménye
- [x] `P0` — `Q26` (b) → `L17-D96`; a `09b` sorsa → `L17-D97`
- [x] `P0` — `Q30` → `L17-D100`
- [x] `P0` — `Q31` → `L17-D102`
- [x] `P0` — `Q32` → `L17-D103` (csak ajánlás)
- [x] `P0` — `Q33` → `L17-D104`
- [x] `P0` — `Q34` → `L17-D105`
- [x] `P0` — `Q27` → `L17-D108`; `Q36` elvetve → `L17-D106`
- [x] `P0` — `Q26` (a) → `L17-D109`
- [x] `P0` — `Q35` → `L17-D110`
- [x] `P0` — `Q23` → `L17-D111`
- [x] `P0` — `Q25` → `L17-D112` — **a 9. téma minden kérdése lezárva**
- [x] `P0` — a lista végső átnézése, az ágens önálló döntéseinek (`L17-D114`–`D121`, `D126`–`D130`, `D131`–`D136`, `D138`, `D142`–`D143`, `D145`–`D150`) jóváhagyása — **a `D132` külön**, mert felülírja a Felhasználó által elfogadott `D110` (b)-t; a Felhasználó jele a végrehajtásra; a fejléc → VÉGREHAJTÁS

## B. Már elkészült (a specifikáció előtt — `L17-D13` eltérés, a Felhasználó jóváhagyta)

- [x] 2. téma — `ci-run-review-merge.sh --local` (`L17-D3`–`D7`)
- [x] 2. téma — `docs/{hu,en}/centralized-ci.md` (3.1, 5. *Lokális mód*, 12. példa)
- [x] 2. téma — `ale-spec-directory-structure.md` (a script sora)
- [x] 2. téma — próbaprojekt: négy eset + `--local` nélküli viselkedés
- [x] 1. téma — `docs/{hu,en}/installation.md:7` a `list16` hivatkozás nélkül

## P1. Munkarend (`L17-D13`–`D15`, 9.)

- [x] A szabály a `meta-improve-prompts.md` `## Feladatod` szekciójának elejére (a 9. szöveg)

## P2. Az analyze-riport és a `Must fix` (3.5, `L17-D67`)

### P2.1 Ágensek

- [x] `agents-{hu,en}/analyzer.md` — három súlyosság (`L17-D22`); `MK1`–`MK6` + bizonyíték (`D25`); kategória marad (`D29`); a szöveg mércéje (`D30`); iteráció / elemzés szóhasználat (`D38`)
- [x] `agents-{hu,en}/analyzer-exec.md` — ugyanez; a végrehajthatósági ellenőrzések a `Checks run` / `Executability checks` sorainak nyelvén (`D34`, `D37`)
- [x] `agents-{hu,en}/{spec,plan,tasks}-fixer.md` — bemenet: `analyze/iter-NN/analyze-task.md` (`D27`)
- [x] gemini-agent JSON-ok (`sync-gemini-agents.py`)

### P2.2 A `05` skill és a sablon

- [x] `skills-{hu,en}/05-analyze.md` — a felhasználó döntése csak `Suggested` / `Nice to have`-re (`D23`); `PASS` (`D24`); iteráció = diagnózis + döntés + javítás (`D28`); a „két javítás után is visszajövő hiba" (`D47`); a riport az iterációk alatt (`D16`); szó szerinti átvétel (`D32`); a diagnózis-szöveg nem íródik át (`D31`)
- [x] `lang/{hu,en}/05-analyze.md` riport-sablon — a 8. vázlat: fejléc (`D44`), összefoglaló sora (`D40`), `Checks run` + `Executability checks` (`D33`, `D34`, `D37`), a megállapítás-tábla „A felhasználó kérte a javítást" oszloppal (`D26`, `D17`, `D18`), részletek pipa nélkül (`D19`), `Javítás` blokk, „A jóváhagyott terv lefedettsége" (`D36`), jelmagyarázat
- [x] `lang/{hu,en}/05-analyze.md` — az `analyze-task.md` sablon iterációnkénti alakja (`D27`); az `## Elvetett tételek` megszűnik (`D20`)
- [x] a sablonból kikerül a `slices/` magyarázata (`D40`) és minden szabálykód a címekből
- [x] `shared-{hu,en}/fix-mode-*.md` — a bemenet és a címkék
- [x] `lang/*/descriptions.json` — a `05` leírása, ha a címkéket említi _(a `05` leírása nem említi; az `analyzer` / `analyzer-exec` leírása igazítva: „három párhuzamos elemzés”, „a terv szövegében ígért teszt”)_

### P2.0 Pótolt tételek (önhordósági átnézés)

- [x] `lang/status-keys.json` — a `f_validated_base` kulcs átnevezése (`Elemzett állapot`, `L17-D44`); minden olvasója: `05`, `06`, `09`/`09c`, `manual-test-plan`, `synchronize-cycle`, `analyze-gate-check.py`, `cycle-status.py`
- [x] a `Nice to have` teljes blokkot kap (azonosító + a mezők), mint a `Suggested` (`L17-D41`) — `lang/*/05-analyze.md` sablon, `analyzer*.md`
- [x] a „támogató" jelölés alakja a Fordított lefedettségben: `támogató — <DoD-NN vagy indok>` (`L17-D136`) — `03a` sablon, `analyze-gate-check.py`, a riport „Támogató plan-szekciók" blokkja

### P2.3 A kapu (`analyze-gate-check.py`)

- [x] RC-átírás: iterációnként task-lista = `kötelező` + `[x]` sorok; lezáráskor mind `kész`; minden azonosító a táblában (`D21`)
- [x] `Must fix` visszasorolása, ha hiányzik az `MK` kód vagy a bizonyíték (`D25`)
- [x] szöveg-padló: `fájl:sor`, szabálykód-tilalom, utólagos azonosító tilalma (`D43`)
- [x] a `Checks run` hét sorának ellenőrzése (`D33`)
- [x] egyetlen generált lefedettségi blokk, a támogató szekciókkal (`D36`)
- [x] a nem blokkoló javaslatok `Nice to have`-ként, `G-NN` azonosítóval (`D42`)
- [x] **scope-kapu:** FAIL, ha egy sor spec-forrás nélküli, vagy egy `[P-…]` szekció hiányzik a Fordított lefedettség táblából; a támogató-kivétel alakja (`L17-D67`)
- [x] a fejléc új mezőneve (`Elemzett állapot`) a parszolóban (`D44`)

### P2.4 Olvasók és a másik út

- [x] `cycle-status.py` (`:312`, `:548`) — az új fájl-útvonalak és a fejléc _(a riport útvonala nem változott, a `iter-NN/` fájlokat nem olvassa; a fejléc státusz-sorának olvasója kétnyelvű lett — angol riportnál eddig a szövegtörzs „PASS”-ára esett vissza)_
- [x] `skills-{hu,en}/06-implement.md`, `manual-test-plan.md` — `Elemzett állapot` (`D44`) _(a `manual-test-plan` csak a `Státusz` mezőt olvassa — nem kellett hozzányúlni)_
- [x] a merge-ág (`09` / új név, `09c`) — `Elemzett állapot` keresztellenőrzés _(a `09`-ben a token; a `09c` 1. lépése új keresztellenőrző mondatot kapott: eltérésnél a `VP2` nem hagyható ki)_
- [x] `skills-{hu,en}/03a-write-code-plan.md` + `shared-*/quality-check-plan-code.md` — a scope-kapu új szabálya (`D67`)
- [x] `skills-{hu,en}/quick-flow.md` — csak a három címke (`D45`); méret ≤ 445 sor

## P3. A validálási és a review-riport (3.7)

- [x] `lang/{hu,en}/07-validate.md` sablon — kódok nélkül (`D49`); „Javítás" alfejezet; „Megállapítások" tábla (`D50`); egy lépés = egy sor (`D51`); „teljes kör" / „gyors kör" + magyarázat, „megszakadt" (`D53`); következtetés előbb (`D54`); a `### Bukott elemek` és a `### Kódreview` megszűnik — _a sablon a `validation-report-sablon` horgonyban; a „Teszt-riportok” és „Tasks elvégzettsége” alfejezet kód nélkül megmaradt; a riport elejének magyarázó mondatát a `round-log.py` írja (új `ui` kulcs)_
- [x] `round-log.py` — egy lépés egy sor (`D51`); a `HISTORY_HEADER` kivezetése (`D52`); a felmentés a lépés-sorban (`D53`) — _`step --start` + felülíró befejező sor; `--skip-category`; `close --finding` (a „Megállapítások” tábla, `Must fix` sorban a számlálóból a „hányadszor bukik”, PASS/FAIL ↔ tábla ellentmondásnál `exit 1`); új `fix` alparancs (a „Javítás” alfejezet és a sorsok); `--result INTERRUPTED`; a régi riport gépi napló-szakaszát a helyén hagyja_
- [x] `failure-counter.py` — külön gépi fájl, `test-report/<mappa>/failure-counter.json` (`D52`, `L17-D148`); a korlátok paraméterként; az `05` saját használata változatlan — _a ciklus mappája → `test-report/<--folder>/failure-counter.json` (alap `validate`); minden más útvonal a régi markdown-napló (az `05` változatlan); a korlátok eddig is paraméterek voltak, az alapértékek (3/5/5) maradnak — a három kísérletes korlát a `P10b`-é (`L17-D93`)_
- [x] `validate-gate-check.py` — a felmentés-sor új helye (`D53`); a review útvonala (`D55`) — _RUN1: a lépés-tábla indokolt „kihagyva” kategória-sora (a régi `RUN-EXEMPT:` is); RV1: az utolsó lezárt kör táblája + a kör review-ja (`--require-review` / `--review-only`), a `ci-code-review.md` új alakja; VD9-guard: a lezárt körök ↔ a számláló futásai. A riport helyét és a kör-mappák olvasását az új `round_report.py` modul adja (a `contract-guard.py` és a `cycle-status.py` is ezt használja)_
- [x] `skills-{hu,en}/07-validate.md` — körönkénti review (`D55`), a zárt fájl-lista (`:211`, `:217`, `:228`), a megszakadás-felismerés (`:127-128`) — _a szöveg nagyobb része a `shared-*/validate-{round,steps,loop}.md`-ben; a „teljes kör” / „gyors kör” és a „megszakadt” söprés ott és a `test-runner`-ben is_
- [x] `agents-{hu,en}/reviewer.md` — három címke (`D46`); pipa és állapot nélkül (`D56`); a fejléc és az összefoglaló (`D57`); a kör mappája
- [x] `agents-*/review-fixer` — bemenet a kör review-jából — _+ `fix-mode-implement`, `implement-fixer` frontmatter, `06-implement` (a review-ág bemenete)_
- [-] *(tárgytalan)* ~~`skills-{hu,en}/09b-review.md` — `pr-review/code-review.md` (`D58`)~~ — a `09b` megszűnik (`L17-D97`), a PR-review a `pr-validate/round-NN/`-ban (`L17-D92`)
- [-] *(áthelyezve a `P10b`-be, `L17-D150` (c))* a `09c` merge-kapujának forrása
- [-] *(tárgytalan)* ~~`ci-run-review-merge.sh:568` — az engedélyezett útvonal (`D58`)~~ — a `CE3-SCOPE` helyett az írás-hatókör kapu (`P10b`, `L17-D84`)
- [x] gemini-agent JSON-ok (`sync-gemini-agents.py`)
- [x] review-azonosítók: `MF-NN` / `SG-NN` / `NH-NN` (`L17-D135`) — `reviewer`, `review-fixer`, a sablon
- [x] `contract-guard.py` 4. ellenőrzése: a kör review-jának `MF-NN`-jei ↔ a kör „Megállapítások" táblája, pipa helyett (`L17-D135`) — _a tábla-összevetés + a review-fájlból törölt `MF-NN` sor a diffben (az átírt, újra megjelenő sor nem számít); eltűnt tétel → `SUSPECT`_

## P4. `as-merge-deploy-test` (3.8)

- [x] **(`L17-D153`)** `install-helper.py` — a megszűnt skillek kimondott listája (`as-review`/`09b-review`, a régi `09c-merge`, `as-review-and-merge`); frissítéskor törlés a platform-mappából, naplósorral, csak a keret saját mappáira; próba mind az öt platformon — _`DEPRECATED_SKILL_STEMS` (`09b-review`, `09c-merge`, `09-review-and-merge`), csak a keret saját (`alespec` jelölésű) mappái; naplósor; mérve mind az öt platformon (a Copilot `as-<név>.instructions.md` fájlja is), a felhasználó saját `as-mine` mappája érintetlen_

- [x] `skills-{hu,en}/09-review-and-merge.md` → `as-merge-deploy-test` (fájl, frontmatter, név); a lépések: a `main` behozása + léptetés → deploy + dev-teszt → beolvasztás; **a merge előtti tesztkör kimarad** (`L17-D60`, `D61`, `D109`) — _`skills-{hu,en}/09-merge-deploy-test.md` (`as-merge-deploy-test`): doc-sync-ellenőrzés → a `main` behozása + `version-bump.py` (a deploy ELŐTT, commitolva) → deploy + dev-teszt → megerősített beolvasztás → roadmap; merge előtti tesztkör nincs; a behozott kód- vagy teszt-változás → STOP, vissza a `07`-re; a `lang/*/09-merge.md` új horgonyai: `pr-kotelezo`, `pr-felesleges` (az `L13-D1` név ki), `deploy-megerosites`, `deploy-naplo-sablon`, `dev-teszt-bukas-uzenet`_
- [x] a deploy lépés: megerősítés (`D68`), deploy, health-check, dev-teszt (`--phase dev-test`), bukás-ág (`D72`), a szekció hiányában kihagyás (`D64`) — _3/a megerősítés, 3/b deploy (`deploy.log` + `deploy-log.md`), 3/c health-check a rollout-időkorlátig + futó verzió, 3/d dev-teszt (teljes flow: `--phase dev-test`; quick-flow: `--table-source conventions --only …`), 3/e riport-kapu; deploy-szekció híján a lépés kimarad (`D64`)_
- [x] `lang/{hu,en}/00-init-project.md` + `skills-*/00` — a deploy-szekció a `conventions.md` sablonban és a kérdések (`D69`); `Riport-fázisok: dev-test` (`D70`) — _új `## Deploy a teszt-környezetre` szekció (hét mező, a visszaállító parancs kötelező) + `deploy-kerdes` horgony + a `00` kérdése (DP1) és a 9.b ellenőrzés; a `Riport-fázisok` leírása a `dev-test`-tel_
- [x] `run-tests.py` — `dev-test` érték, csak deploy-szekció mellett, különben `exit 3` (`D70`) — _a `dev-test` érték deploy-szekció nélkül `exit 3` (mérve: `—` parancsnál `exit 3`, kitöltöttnél lefut, `results.json` a `test-report/dev-test/`-ben)_
- [x] `analyze-gate-check.py` (`PH1`) és `report-gate-check.py` — a `dev-test` érték és a `test-report/dev-test/` (`D70`, `D71`) — _`PH1` (`--plan-only`: deploy nélkül FAIL) és a `report-gate-check.py` (`dev-test/` mappa, `Riport-fázisok`)_
- [x] a dev-teszt bizonyítéka a ciklus mappájában: `test-report/dev-test/` — `results.json`, tesztriportok, a deploy naplója (mit, hova, melyik címkével, a health-check eredménye) (`L17-D62`, `D71`) — _`deploy.log`, `deploy-log.md` (a sablon a `deploy-naplo-sablon` horgonyban), `results.json`, riportok; bukáskor `failed-validation-NN.md`_
- [x] `skills-{hu,en}/03b-write-test-plan.md` + `quality-check-plan-test.md` — mikor `dev-test` (`D70`) — _a `03b` és a `quality-check-plan-test` + `lang/*/quality-check-plan.md` PH1-pontja: három érték, a `dev-test` csak deploy-szekció mellett_
- [x] `version-bump.py` — a visszaállítás a dev-teszt bukásakor is (`D72`) — _a `--restore` a commitolt léptetést is visszaállítja (a nyom a léptetés előtti `HEAD`-et rögzíti); a skill a bukás 3. lépésében hívja_
- [x] telepítő: `install-helper.py`, `install.sh`, `install.ps1`, `lang/*/descriptions.json` — az új skill-név — _a telepítő glob-bal viszi; `descriptions.json` (hu + en): `as-merge-deploy-test`; mérve mind az öt platformon_
- [x] minden hivatkozás a régi névre (`as-review-and-merge`) a promptokban — _a promptokban (skillek, `lang`, scriptek, `ci-run-skill.sh`) kész; maradt: `docs/`, `README*`, `ale-spec-directory-structure.md` (`P6`), meta-prompt (`P9`)_

## P10a + P10b. A PR körének önjavító hurka (3.9) — a `P10a` (közös blokkok) a `P1` után, minden más előtt; a `P10b` a `P3` és a `P4` után, a `P6` előtt (`L17-D121`)

**`P10a` — Közös blokkok — ELŐSZÖR, tiszta áthelyezéssel (`L17-D98`, `D121`)**
- [x] a telepített `07` legenerálása a kiemelés ELŐTT (mindkét nyelven), összevetési alapnak
- [x] `shared-{hu,en}/validate-round.md` — a kör mappája, típusai, megnyitása, lezárása, a megszakadt futás, a riport
- [x] `shared-{hu,en}/validate-steps.md` — gyors tesztek → Sonar + review → nehéz tesztek, a találatok összevonása
- [x] `shared-{hu,en}/validate-loop.md` — a hurok (`L17-D93`, `D81`, `D84`, `D95`), a teszt-csalás elleni védelem, a javító ágensek, az eszkaláció, a commitok
- [x] a `07` paramétertáblája (a terv fájlja · a tesztek forrása · az eszkaláció célja · a PASS státusz-írása · DoD-kapu és `test-reviewer`: igen); a flow-semleges átfogalmazás a blokkokban
- [x] a telepített `07` ELŐTTE–UTÁNA különbsége csak a szándékolt változásokat mutatja
- [x] a meta-prompt „Közös blokkok" táblája: a három új blokk (a meta-prompt nem termék, de a karbantartó onnan tájékozódik)

**`P10b` — `as-validate-quick-flow` (`L17-D96`, `D97`)**
- [x] **(áthozva, `L17-D150` (b))** `quick-flow.md` — a kétsoros bemeneti szabály: `Rögzítve` hibajegy vagy `Nyitott` hibaleírás → bemenet (`L17-D119`, `D127`) — _`P10b`/B: a Belépő szakasz „Hívás-alakok” sorába olvasztva (0 új sor): a lezárt ciklusban is bemenet, a hiba helye szerint a `spec-plan.md` vagy a `tasks.md` nyílik újra (`Piszkozat`; kód-hibánál a javítás új taskként), a bemenet státusza a fázis-záró commitban_
- [x] **(áthozva, `L17-D150` (c))** `skills-{hu,en}/09c-merge.md` — a merge-kapu forrása: a `pr-validate/` utolsó körének táblája, kihagyáskor a `validate/` utolsó köréé a `skipped.md`-n át (`D59`, `L17-D92`, `D147`) — _`validate-gate-check.py --review-only --folder pr-validate`: a `pr-validate/` utolsó lezárt köre; ha csak `skipped.md` áll, a `validate/` utolsó köre (mérve); a `09b-merge` 3. lépése és a `ci-run-skill.sh as-merge` kapuja_
- [x] a riport és a számláló mappánként: `test-report/<mappa>/validation-report.md`, `test-report/<mappa>/failure-counter.json`; a helyi riport a `validate/` alá — **`grep`-söprés a `validation-report.md` minden előfordulására** (a mért lista a `L17-D148`-ban: skillek, ágensek + gemini JSON, `fix-mode-implement`, scriptek, `install-helper.py`, `lang`, doksi); a `failure-counter.py` korlátai paraméterként, az `05` használata változatlan (`L17-D148`) — _`P10b`/A: a riport `test-report/<mappa>/validation-report.md`, a számláló mellette; olvasók: `07` + a három blokk, `08`, `09`, `09a`–`09c`, `implement-fixer`, `review-fixer`, `reviewer`, `test-runner` (+ gemini JSON), `fix-mode-implement`, `06`, `cycle-status.py`, `round-log.py` (a `--round-base` a riport mappájából), `validate-gate-check.py` (`--folder`), `report-gate-check.py` (`pr-validate/` a layout-listában, a `validate` riport-fázissal), `round_report.py` (a régi hely csak a `validate`-nél), `install-helper.py`, `descriptions.json`; a `manual-test-plan` nem olvassa (mérve); a doksi a `P6`-é. `failure-counter.py`: JSON-módban `--max-fixes` / `--max-recur` paraméter, a markdown-mód változatlan_
- [x] a PR-kör kihagyásának feltétele: `git merge-base --is-ancestor origin/<fő branch> <commit>` + `git diff --quiet <commit> HEAD -- . ':(exclude)specs/' ':(exclude)docs-generated/'` (`L17-D147`) — _új `pr-round.py skip` (a `validate/` utolsó lezárt köre zöld teljes kör, `dirty: false`, a két git-feltétel; `--write` → `pr-validate/skipped.md`); mérve kilenc esettel (csak `specs/` / `docs-generated/` változás → kihagyás; kódváltozás, előrement `main`, behozott `main`, `dirty`, bukott kör → fut; rossz ref → `exit 2`)_
- [x] a quick-flow telepített mérete ≤ 445 mindkét nyelven a `P10b` után; a `QT4` marad, a `D124` és a bemeneti szabály meglévő sorokba olvad (`L17-D149`) — _mérve: 443 → 441 (hu), 445 → 443 (en); a `D124` a `P12`-é_
- [x] az `as-validate-quick-flow` PASS-a írja a `tasks.md` → `Kész` státuszt; a `quick-flow.md` mai `Kész`-átmenete erre igazodik, és a `manual-test-plan` quick-flow belépője (`MT1`: `Implementálásra kész` / `Kész`) ellenőrizve — _a 3. fázis a `tasks.md`-t `Validálásra kész`-re zárja (a frontmatter, a gyors lépéssor, a mermaid-ábra, a befejezési feltétel 4. pontja); az `MT1` quick-flow ága három értéket fogad el (`Implementálásra kész` · `Validálásra kész` · `Kész`), a `lang/*/manual-test-plan.md#quick-flow-kapu-stop` is_
- [x] új skill (hu + en): előfeltétel (`spec-plan.md` / `tasks.md` státusza), paramétertábla (a `spec-plan.md`, a `conventions.md` táblája a kategóriákkal, eszkaláció a `spec-plan.md`-re, PASS: `tasks.md` → `Kész`; DoD-kapu és `test-reviewer`: nem), a három közös blokk — _`skills-{hu,en}/validate-quick-flow.md` (`as-validate-quick-flow`), `lang/*/validate-quick-flow.md#zaro-uzenet`, `descriptions.json`; a paramétertábla a közös szöveg teljes flow-s neveit is leképezi (terv, fogadó fázisok, parancs, commit-formátum); saját fázis-záró commit a `conventions.md` formátumával; telepített méret 1109 (hu) / 1111 (en) sor, mind az öt platformon települ_
- [x] a `reviewer` hívása a `QF18` szerződéssel; a „lefutott-e minden felsorolt kategória" ellenőrzés (a `RUN1` párja) — _`validate-gate-check.py` quick-flow ága: belépő a `spec-plan.md` státuszával és a kategóriák kiírásával, DoD-kapu nélkül, `RUN1` a `Validálási kategóriák` mezőn (a régi `Post-merge test categories` is), hiányzó mező = bukás, `nincs` = kimondott üres; a `reviewer` / `implement-fixer` / `review-fixer` `called_by`-ja + gemini JSON_
- [x] `skills-{hu,en}/quick-flow.md` — a 3. fázis végén kötelező mutató az `/as-validate-quick-flow`-ra, a mai opcionális `reviewer`-lépés (`:233`, `:261`) **helyett**; a „nincs validate / önjavító hurok" mondatok; a `failed-validation` kétsoros szabálya (nem a blokk); a `QF23` mező két kategória-mezővé (`L17-D118`); a telepített méret ≤ 445 sor mindkét nyelven — a keret a `L17-D149` táblája szerint, a `QT4` marad (`L17-D119`, `D149`) — _a `:233` bekezdés helyén a kötelező mutató, a `:261` ágens-sor és a frontmatter `reviewer` sora kikerült; a „nincs validate / hurok” mondatok (`:79`, `:103`, `:108`, `:263`, a 4. szekció bevezetője); a `QF23` egy sorban két mező (`<field:f_validation_categories>` · `<field:f_dev_test_categories>`, szekció: `<sec:test_categories>`, a `merge_tests` kulcs helyett); az olvasó `ci-run-review-merge.sh` (CE5) az új mezőt olvassa, a régit is_
- [x] `cycle-status.py` — a quick-flow ág ismeri a validálás köreit — _új 4. fázis-sor a riportból (a validálás előtti, `Kész` ciklusnál `N/A`, ami nem hátralévő munka), a feladatlista a jóváhagyáskor, a megvalósítás a `Validálásra kész`-nél kész; fejléc-sor: „Validálási körök: N (T teljes, G gyors) — utolsó: …”_
- [x] a `09b` (`as-review`) megszüntetése: skill-fájlok (hu + en), `ci-run-skill.sh` skill-lista, `validate-gate-check.py --require-ci-review`, `reviewer` `called_by`, `09a`/`09c`/`00`/`08`/`quick-flow` hivatkozásai, telepítő, `descriptions.json` — _a két skill-fájl törölve; `ci-run-skill.sh` (skill-lista, kapu), `validate-gate-check.py` (a `--require-ci-review` és a `ci-code-review.md` ága ki), `reviewer` `called_by` + output + törzs (+ gemini JSON), `09a` (`next: as-merge`, két lépéses út), `00` (skill + `lang`), `quick-flow` (azonos sorszám), `lang/*/09-merge.md` (`zaro-uzenet-review` ki), `descriptions.json`; a telepítő glob-bal viszi (mérve öt platformon)_
- [x] a `tasks.md` `validation_fixes` / `review_fixes` / `post_merge_fixes` szekciói és a `status-keys.json` kulcsaik megszűnnek (`L17-D105`) — `skills-*/06-implement.md`, `shared-*/fix-mode-implement.md`, `09c`, `09`, `lang/*/04-write-tasks.md` sablon, `cycle-status.py` — _a három kulcs kivezetve; a `validate-gate-check.py` a régi ciklusok szekcióit literál névvel (hu + en) ismeri fel; a `06`, a `fix-mode-implement`, a két javító ágens és a három blokk a kör munkalistájára (`round-NN/validate-task.md`) mutat; a `09`, `09b`, `09c` emberi javító ága a hibaleírásra (minimális átírás — az ágakat a `P4` / B / C rész írja újra); a `lang/*/04-write-tasks.md` sablonban nem volt ilyen szekció (mérve)_
- [x] `failed-validation-NN.md` (`L17-D106`, `D134`) — **a sablon és a státusz-kulcsok a `P13`-ban készülnek** (`L17-D150` (a)); itt: írja mindkét validáló skill (`shared/validate-loop.md`), helyben és a CI-ben; a zöld validálás `Lezárva`-ra írja, ha a leírt hibák megszűntek — _a `P13` után a `validate-loop.md` a VD5 eszkalációnál már beemeli a sablont (`2/b` lépés, *A validálási hibaleírás*); a többi eset, a mappák és a `Lezárva` maradt_ — _`P10b`/A: a `validate-loop.md` minden megállásnál írja (a hét eset, a kimerülés, a hívó tiltása), mappánként számozva — új `failed-validation.py` (`next` / `list` / `close`); a PASS után a `close` írja a `Lezárva`-t (új mező: `f_fv_closed_by`); a quick-flow testvér a blokkot a B részben emeli be, a CI-oldal a C-é_
- [x] új közös blokk `shared-{hu,en}/validation-failure-input.md` (a `bugfix-input.md` mintájára), beemelve: `02`, `03a`, `03b`, `04`, `06`, `08` (a quick-flow **nem** emeli be, kétsoros szabályt kap, `L17-D119`); a fogadó fázis újranyitja a saját dokumentumát, és a belépő kapuja a `Nyitott` leírást újranyitási okként fogadja el (`L17-D107`) — _VF1–VF3 (mikor a fázisé, mit visz át fázisonként, a `Bedolgozva` nyoma); a MIKOR-t a `P13` `reopen-on-input.md`-je adja (RO1–RO4), duplikáció nélkül; beemelve a `bugfix-input` után (`02`, `03a`), a `reopen-on-input` után (`03b`, `04`, `06`), a `08` előfeltételei végén (új `shared:` kulcs); a `lang/*/07-validate.md#megallas-folytatas-uzenet` a quick-flow parancsát is ismeri_
- [x] `skills-{hu,en}/07-validate.md` — a „felfelé menekülő ág": a státusz-visszafordítás (2. lépés) megszűnik, a leírás készül, a záró üzenet a leírásra mutató belépő parancs (`L17-D106`, `D107`); `lang/*/07-validate.md` `VD5-eszkalacio-uzenet` — _a státusz-visszafordítás kikerült (a blokkban, a plan-hiány és a tábla-hibák ágán is); a `VD5-eszkalacio-uzenet` helyett `#megallas-folytatas-uzenet`_
- [x] `cycle-status.py` — a `Nyitott` / `Bedolgozva` leírások a fejlécben — _„Validálási hibaleírások:” sor mindkét flow-ban, minden mappából (`validate/`, `pr-validate/`, `dev-test/`), a javasolt fázissal; a `Lezárva` nem jelenik meg_
- [x] emberre váró validálás: helyben a konzol, PR-en a PR-komment írja ki a teljes folytató promptot (fázis, parancs `input: @…/failed-validation-NN.md`, mit kell figyelembe venni) — `lang/{hu,en}/07-validate.md` horgony, `ci-run-review-merge.sh`, `notify.py` (`L17-D113`) — _helyben kész (`#megallas-folytatas-uzenet`, a `validate-loop.md` VD5 6. lépése); a PR-komment és a `notify.py` a C részé_ — _PR-en: `pr-round.py comment` (a hibaleírás „Hogyan folytasd” része szó szerint, a projekt nyelvén, `ui` kulcsokból), `gh pr comment`; az értesítés a leírás útvonalával és a kommentre utalással (`notify.py` változatlan felülettel)_
- [x] a `Failure handling` mező kivezetése (`L17-D108`): `lang/{hu,en}/00-init-project.md:122`, `:138`, és a `:336`-ból **csak** a `notify` / `auto-fix-loop` mondat (az értesítési csatorna kérdése marad), `skills-*/00`, `ci-run-review-merge.sh:415-417`, `notify.py` hivatkozásai; az értesítés minden bukáskor a leírás linkjével — _a sablon sora és magyarázata ki, a `CS6` kérdésből csak a `notify`/`auto-fix-loop` mondat; `skills-*/00`; a script ága megszűnt (egy régi érték csak figyelmeztet); a `09` egy említése is_
- [x] `ci-run-skill.sh` — a ciklus típusa szerint `as-validate` vagy `as-validate-quick-flow` (`L17-D97`) — _mérve: `plan.md` → `as-validate`, `spec-plan.md` → `as-validate-quick-flow`_
- [x] a meta-prompt skill-száma és a „MÁSIK ÚT" leírása (nem termék, de tájékoztat) — _`P10b`/B: a „MÁSIK ÚT” leírása, a fájl-tábla új sora, a közös blokkok táblája (`validation-failure-input.md`, a `validate-*` beemelői) kész; a skill-szám a `09b` megszűnésével (C rész) változik_ — _C rész: 13 skill, a `09b-merge` sora, a script-tábla (`pr-round.py` új sor; `ci-run-skill.sh`, `ci-run-review-merge.sh`, `failed-validation.py`, `notify.py`, `version-bump.py`), a `review-checklist` beemelői, a javító ágensek bemenete_

**Script (`ci-run-review-merge.sh`, `ci-run-skill.sh`)**
- [x] a `CE3`–`CE5` helyett: `CE4` (merge) + `CE4/b` → `ci-run-skill.sh as-validate` a `pr-validate/` mappával → `CE6`–`CE8` vagy a bukás-ág (`L17-D91`, `D77`); a fejléc `CE10` sora; az `auto-fix-loop` `exit 2`-je (`:415-417`) megszűnik (`L17-D74`) — _új keret: `CE1`/`CE2`/`CE-PRE`/`CE9` → `CE4` (merge) + `CE4/b` → `CE5` (kihagyás vagy `ci-run-skill.sh as-validate --folder pr-validate`, javítás után `ds22`) → `CE6`/`CE7`/`CE8` vagy `CE-FAIL`; a fejlécben lépés-kód tábla; az `auto-fix-loop` ága és a „nem javít” sor ki_
- [x] a nem javítható hibák hét esete `exit 2`-vel, a három javítási kísérlet kimerülése `exit 1`-gyel, az értesítésben az eset neve (`L17-D76`, `D81`) — _`pr-round.py verdict`: a számlálóból (megállás a kimerülés előtt → `exit 2`, kimerülés → `exit 1`, forkos PR javítás nélkül → `exit 1`), az ok a hibaleírás „Miért állt meg” sorából a CE-FAIL-ben, a kommentben és az értesítésben; a CI által észlelt esetek (merge-ütközés, írás-hatókör) saját hibaleírással, `exit 2`_
- [x] a verdikt a kapukból: a `pr-validate/round-NN/` review-ja, `results.json`, `RUN1`, a DoD-kapu, az írás-hatókör kapu (`L17-D91`, `D94`, `D84`) — _`ci-run-skill.sh` as-validate kapuja: `pr-round.py verdict` + `validate-gate-check.py --folder pr-validate --require-review` (teljes flow-ban `--require-test-review`): a kör táblája, `RUN1`, DoD; utána a CI saját írás-hatókör kapuja_
- [x] a `CE3-SCOPE` helyett az írás-hatókör kapu (`L17-D84`); a `CE9` változatlan; körönkénti commit + push `[skip ci]`-vel; `AS_VALIDATE_TIMEOUT` az `AS_REVIEW_TIMEOUT` helyett (`L17-D111`) — _kész: az írás-hatókör kapu (`write-scope-check.py --snapshot`/`--compare --round-dir … --keep` a CI saját írásaira; sértésnél a validálás commitjai visszavéve, hibaleírás, `exit 2`), a `CE9` változatlan, `AS_VALIDATE_TIMEOUT`; **nyitva: a körönkénti push** — a validáló skill egyetlen lezáró commitot ír (VD8), a script a futás végén és megszakításkor (`TERM`/`INT`, időkorlát) push-ol → `Q38`_
- [x] javítás után PR-komment + értesítés a gazdának, zöld zárásnál is (`L17-D89`) — `notify.py` — _a kísérletek száma, a javított tételek, a `--since` óta módosított tesztfájlok, a mostani körök mappái; az értesítés a szerzőt megnevezi; javítás nélküli zöld futásról nincs (mérve)_
- [x] `ci-run-skill.sh` — az `as-validate` belépő (a kör mappája paraméter), a kapuja; a `--require-ci-review` kivezetése — _`--folder`, `--no-fix` a prompt-nyelven (`kör-mappa:` / `round-folder:`; a telepítő új `__BS_PROMPT_LANG__` helyőrzőt cserél); `--selftest` zöld_

**Az `as-validate` (`07`) — egy skill, két hely**
- [x] a kör mappája a hívótól; megadás nélkül mindig `test-report/validate/`, a `pr-validate/` csak kifejezett megadásra — mindkét validáló skillben (`L17-D92`, `D101`); más PR-specifikus ág a skillben nincs (`L17-D91`) — _a `07` paramétertáblájában két hívói paraméter (`kör-mappa: pr-validate` · `javíthat: nem`), a blokkokban `<val-mappa>` helyőrző; a quick-flow testvér a B-é_
- [x] a leállás: három javítási kísérlet, közös számláló, a gyors kör + teljes megerősítő kör marad; a 3 / 5 / 5 korlát megszűnik (`L17-D93`) — `failure-counter.py`, `round-log.py` — _`failure-counter.py` JSON-mód: a javítási kísérletek a zöld teljes kör / a `STOP` óta (a zöld gyors kör nem nulláz), `exit 3` kimerülés, `exit 4` két javítás után visszatérő item; `round-log.py close` kiírja a `--round-type`-ot, új `final` alparancs_
- [x] a nem javítható esetek (`L17-D81`) a `07` megállásai között — _zárt lista a `validate-loop.md`-ben; helyben megállás + hibaleírás; a PR-kör kilépő kódjai a C-é_
- [x] a javítás munkalistája a kör mappájában, a `tasks.md` `## Validációs javítások` / `## Review javítások` helyett (`L17-D95`) — _`round-NN/validate-task.md` (a minta `analyze-task.md`, új horgony `#validate-task-sablon`); a javító ágens csak a pipát és az állapot-sort írja, az ellenőrzéseit a kör `check-log.md`-jébe naplózza; a `tasks.md` csak a `[validate-loop]` markert kapja (`Validálásra kész [validate-loop]`), megálláskor le is kerül_
- [x] az írás-hatókör kapu helyben is: `spec.md`, `plan.md`, `tasks.md`, más kör és más ciklus mappája, `conventions.md`, `test-conventions.md`, `.ci/`, pipeline, `VERSION` tilos; sértésnél visszaállítás + `exit 2` / STOP (`L17-D84`, `D95`) — a `P15` `write-scope-check.py`-jával (`L17-D142`) — _`--snapshot` a javítás előtt, `--compare --round-dir` utána; új `--round-dir`: a ciklus mappájában csak a saját kör-mappa írható; a pipeline-fájlok a tiltott halmazban_
- [x] a tesztek: írhat, gyengíteni nem — `contract-guard.py` `SUSPECT` → STOP, `REVIEW` → az orchestrátor + a `test-reviewer` (`L17-D83`) — _a mechanika: `contract-guard.py` `SUSPECT` → visszaállítás + megállás (3. eset), `REVIEW` → az orchestrátor + a `test-reviewer`; a `test-review.md` `TMF-NN` tételei is a 4. ellenőrzés alá kerültek; a szabály teljes szövege a `P12`-é_
- [x] a `test-reviewer` a zöld teljes kör végén; `Must fix` → javítás → gyors kör → teljes kör → újra; a riport `round-NN/test-review.md` (`L17-D86`, `D102`) — _a `07` új `4/C` lépése; `validate-gate-check.py --require-test-review`; `round-log.py` a `TMF-NN` tételt a `test-review.md`-re linkeli_
- [x] a statikus lépés a `conventions.md` „Statikus és biztonsági ellenőrzések" listájából futtat, helyben és a CI-ben (`L17-D104`) — `shared/validate-steps.md` — _új `static-checks.py` (a lista futtatása szó szerint, `exit 1` bukott ellenőrzés · `exit 4` el sem induló elemzés · `exit 2` hiányzó szekció vagy sablon-helyőrző); a `validate-steps.md` 2/a_
- [x] `lang/{hu,en}/00-init-project.md` + `skills-*/00` — a lista a `conventions.md` sablonban és az interjúban (`L17-D104`) — _új `## Statikus és biztonsági ellenőrzések` szekció (`cv_static_checks`), a Sonar scanner-parancsa ebbe a listába mutat; új kérdés-horgony `#statikus-ellenorzes-kerdes`, a minőségi lista 4.a pontja_
- [x] `ci-run-review-merge.sh` — az `AS_SONAR_SCAN_CMD` kivezetése (vagy jelölt felülbírálás); a `CE-PRE` ellenőrzése a listára; `prompts/ci/pipelines/*` (`L17-D104`) — _megszűnt (egy beállított érték csak figyelmeztet): a Sonar-elemzés a statikus ellenőrzések listájából fut, a scanner a pipeline képéből is hívható onnan, felülbírálás nem kellett; a `CE-PRE` a lista szekcióját és Sonar mellett a `SONAR_TOKEN`-t nézi; új `prompts/ci/pipelines/github-pr-round.example.yml`_

**Ágensek, blokkok, olvasók**
- [x] új ágens `agents-{hu,en}/test-reviewer.md` + gemini JSON: `test-conventions.md` / spec / plan összevetés (`L17-D86`, `D102`: a `reviewer` teszt-pontjai és a `test-substance-check.py` maradnak; három címke) — _+ `lang/*/test-reviewer.md#test-review-formatum`, gemini JSON (a `reviewer` eszközeivel), `descriptions.json`, `models.json` (`effort: medium`, mint a `reviewer`); a telepítő glob-bal viszi — mérve mind az öt platformon_
- [x] `agents-{hu,en}/review-fixer.md`, `implement-fixer.md` + `shared-*/fix-mode-implement.md` — a bemenet a kör munkalistája (`L17-D95`); `called_by`; gemini JSON-ok — _a `called_by` a `07`; a quick-flow testvér hívóként a B részben kerül be_
- [x] `skills-{hu,en}/09c-merge.md` → **`09b-merge.md`** (`L17-D133`) — a négy lépés (`L17-D100`), a `CE11` egyezés a scripttel; a „változatlan korlátai" mondat (`L17-D76`); a `09a` `next:` mezője — _átnevezve és négy lépésre írva (a fő branch + léptetés · validálás a `pr-validate/`-be, kihagyással és a `ds22` kapuval · beolvaszthatóság: merge-kapu + a szolgáltató · beolvasztás, megálláskor visszaállítás + értesítés + a leírás folytatása), a `CE11` mondat a script lépés-kódjaival; a „változatlan korlátai” mondat a régi bukás-ággal együtt kikerült_
- [x] `lang/{hu,en}/09-merge.md` — a ciklusvég-család közös üzenetei (a `ci-code-review.md`, a `post-merge` kör, a `notify` ág említései: `:50`, `:52`, `:58`) a 9. téma szerint — _`L13-D1-pr-kotelezo` két parancs, `zaro-uzenet-create-pr` → `/as-merge`, `zaro-uzenet-review` ki, `zaro-uzenet-merge` a `pr-validate/`-re_
- [x] `lang/{hu,en}/00-init-project.md` + `skills-*/00` — a `Post-merge tests` mező megszűnik; a `Skip post-merge tests if master unchanged` helyett `Skip PR validation if unchanged: yes | no` (`L17-D132`) — _a sablon: `Skip PR validation if unchanged`, új magyarázat a PR körének validálásáról; a kérdés-horgony `PR-validalas-kihagyas-kerdes`; a `Riport-fázisok` `post-merge` nélkül; a script a régi mezőnevet figyelmeztetéssel még olvassa_
- [x] `ci-run-review-merge.sh` — a kihagyás a `L17-D147` feltételével (a helyi PASS commitja tartalmazza a fő branch-et + azóta nincs kódváltozás) → az `as-validate` nem fut, `pr-validate/skipped.md` a bizonyítékkal; különben a teljes `as-validate` (`L17-D132`, `D147`) — _`skip_decision` → `pr-round.py skip --write`; mérve `--local`-ban (kihagyás → `skipped.md` push, pipa, merge)_
- [x] az írás-hatókör kapu a `P15` `write-scope-check.py`-jával, a validálás engedélyezett halmazával (`L17-D84`, `D142`) — _a validálás megengedett halmaza a `--round-dir`-rel_
- [x] a skill „javíthat-e" paramétere: forkos PR-en „nem" → diagnózis, bukásnál `failed-validation` javítás nélkül (`L17-D131`) — `shared/validate-loop.md`, `ci-run-skill.sh` — _a `validate-loop.md` és a `07` paramétertáblája; a `ci-run-skill.sh` oldala a C-é_
- [x] a `post-merge` `Fázis`-érték kivezetése (`L17-D110`): `run-tests.py` (régi sor → WARN + kihagyás), `analyze-gate-check.py` (`PH1`), `report-gate-check.py`, `03b` + `quality-check-plan-test.md`, `Riport-fázisok`, `status-keys.json`; a CI a kihagyást a helyi PASS `commit` mezőjéhez köti — _`run-tests.py` (WARN, az érték kiesik, a csak így jelölt sor kimarad; a `--phase post-merge` megszűnt), `analyze-gate-check.py` PH1 (`--plan-only`: FAIL, olvasáskor javaslat), `report-gate-check.py` (a `Riport-fázisok` régi értéke kiesik; a `post-merge/` mappa legacy), `03b` + `quality-check-plan-test` + `lang/*/quality-check-plan.md`, `cycle-status.py` (a VP2-sor helyén a PR köre, új `ph_pr_validate`, a `ph_post_merge` ki); a `phase_post_merge` kulcs marad (a `PH1` üzenete és a `09` még használja — a `P4`-é)_
- [x] `report-gate-check.py`, `validate-gate-check.py`, `cycle-status.py`, `round-log.py` — a `pr-validate/round-NN/` útvonal (`L17-D92`) — _lásd a mappánkénti riport tételét_
- [x] `ds22-gate-check.py` a PR-kör végén, ha volt javítás, **vagy** ha `Nyitott` `ds22`-leírás áll (`L17-D134`); bukásnál `exit 2` + `failed-validation-NN.md` a `08`-ra (`L17-D112`); a `validation-failure-input.md` blokk a `08`-ba is — _`P10b`/B: a blokk a `08`-ban kész; a kapu a PR-körben a C-é_ — _javítás után vagy nyitott `ds22`-leírásnál (`pr-round.py open-ds22`), csak teljes flow-ban és `docs-generated/` mellett; bukás → `pr-round.py describe --kind ds22` (`Javasolt fázis: 08`) + `exit 2`; zöldnél `failed-validation.py close --ds22` — a validálás saját lezárása ezt a leírást kihagyja (mérve)_
- [x] `prompts/ci/pipelines/*` — a job-időkorlát a teljes tesztkészletre és három javítási kísérletre (`L17-D111`, `D94`); a becslési szabály a `centralized-ci.md`-ben — _az új példában `timeout-minutes` a szabállyal (egy teljes kör × 4 + tartalék, nagyobb az `AS_VALIDATE_TIMEOUT`-nál), a script fejlécében ugyanez; a `centralized-ci.md` a `P6`-é_
- [x] telepítő, `lang/*/descriptions.json`, `install-helper.py` — a `09b` (`as-review`) megszűnése, a `09c` → `09b` átszámozás (`L17-D133`), az új `as-validate-quick-flow` — _`P10b`/B: az új skill kész (`descriptions.json` mindkét nyelven; a telepítő glob-bal viszi, lista nincs — mérve mind az öt platformon); a `09b`/`09c` a C részé_ — _C rész: `as-review` ki, az `as-merge` leírása a `09b`-é; a telepítő a `.ci/`-be a prompt-nyelvet is beírja_
- [x] **söprés (`L17-D150` (d)): `09c` → `09b` minden hivatkozásban** (skillek, közös blokkok, `lang`, scriptek, telepítő, doksi) — _skillek, közös blokkok, `lang`, scriptek, `ale-spec-directory-structure.md`, meta-prompt; maradt: `docs/`, `README*`, `demo/` (a `P6`-é)_
- [x] próba: eldobható projekt — egy javítható review-hiba, egy javítható teszthiba, egy három kísérlet után is bukó hiba, egy nem javítható (merge-ütközés), egy írás-hatókör sértés; ugyanez helyben a `07`-tel — _a CI-oldal mérve `--local`-ban hamis `gh`/`claude`-dal és egy kapu-csonkkal (a skill kimenetét egy szkript játssza): kihagyás, javítás után zöld (komment, `FIX_PATHS` a commitban), nem javítható megállás, kimerülés, merge-ütközés, írás-hatókör sértés, `ds22` bukás és lezárás, forkos PR; **nyitva:** a valódi ágenssel futó kör és ugyanez helyben a `07`-tel (élő futás kell — a `P9`-é)_ — _élő próba 2026-10-04, a valódi `claude -p`-vel és a kiszállított szűk engedélylistával (`ci-run-skill.sh`), hamis `gh`-val és helyi bare `origin`-nel: zöld kör, kihagyás (`skipped.md`), javítható teszthiba (FAIL → gyors → teljes PASS), javítható review-hiba (2 `Must fix`), nem javítható eset (a teszt csak a teszt módosításával lenne zöld → megállás, `failed-validation-01.md`, piros pipa, komment az okkal), merge-ütközés (`exit 2`), forkos PR (nincs javítás, nincs push, `exit 1`), és ugyanez helyben (`as-validate`); az írás-hatókör kapu kapu-szinten (a valódi ágens szándékosan nem írt tiltott fájlt). Nem érte el az ágens: a három kísérlet kimerülése (`exit 1`) — ezt a hamis ágenses mérés fedi_

## P11. A maradék kérdések döntései (3.10)

- [x] `P7` eleje: egyszeri leltár-script a scratchpadben a csupasz azonosítókról (van-e definíciójuk a termékben), a határesetek a végrehajtó ember elé (`L17-D114`) — _a leltár a scratchpadben: a csupasz `D<n>` (a döntés-hivatkozások kivéve, ahol a kód saját ellenőrző-azonosító: `D1`/`D2` az `analyze-gate-check.py`-ban), `CE<n>` (a táblája a script fejlécében és a `centralized-ci.md`-ben él), `G1`, `Q01`–`Q03`, `P0`–`P9` (fázis- és csomag-nevek a doksiban) maradt; a definíció nélküli döntés-hivatkozások kikerültek, a tartalom megmaradt_
- [x] a `ci-run-review-merge.sh` lépés-kódjainak táblája a script fejlécében és a `centralized-ci.md`-ben; a megszűnt `CE` kódok kivezetése a termékből (`L17-D115`) — _a script fejlécében kész (a `CE3`, `CE10`, `CE0`/`CE15` a termékből kikerült; a `CE5` és a `CE11` új tartalommal); a `centralized-ci.md` táblája a `P6`-é_
- [x] új repó-karbantartó kapu (pl. `product-text-check.py`): `list<NN>`, `improve-list`, `meta-improve-prompts`, `L<NN>-D<nn>`, `7/<betű>`, `próz` / `prose` a termékben → FAIL; kivétel-lista indokkal; a meta-prompt „Bármit is módosítasz" listájába új pont (`L17-D116`) — _`prompts/scripts/product-text-check.py` (PT1–PT5), a telepítő nem másolja; a meta-prompt „Bármit is módosítasz” 7. pontja_
- [x] `cycle-artifacts.md` 10.2.1 — az opcionális harmadik oszlop; a `03a` sablonja változatlan (`L17-D117`) — _a `10.2.1`-ben_
- [x] `ci-run-review-merge.sh` — forkból nyitott PR-en a javító hurok nem indul (csak review + tesztek); `prompts/ci/pipelines/*` — a token legszűkebb jogai (`L17-D122`) — _`AS_PR_FROM_FORK` / az Azure `SYSTEM_PULLREQUEST_ISFORK` / a GitHub esemény-fájl → `--no-fix`, nincs push, komment és beolvasztás; a példa-pipeline `permissions:` blokkja (`contents` · `statuses` · `pull-requests: write`, a komment és a merge miatt); a doksi ajánlásai a `P6`-é_
- [x] `as-merge-deploy-test` — quick-flow ciklusnál a dev-teszt kategóriái a `spec-plan.md` második kategória-mezőjéből (`L17-D118`) — _a skill 3/d lépése a `<field:f_dev_test_categories>` mezőből dolgozik; a mező hiánya STOP + kérdés, a `nincs` érték a health-check bizonyítékára vált_
- [x] *(a `P10b` után — a `failed-validation` sablonjára épül)* `as-merge-deploy-test` — a dev-teszt bukása `test-report/dev-test/failed-validation-NN.md`-t ír, a konzol a folytató promptot (`L17-D120`) — _a skill „A dev-teszt bukása” szakasza: bizonyíték marad, visszaállítás, léptetés vissza, `failed-validation.py next --folder dev-test`, commit, `notify.py`, a folytató prompt (`dev-teszt-bukas-uzenet`)_

## P12. A jegyzet pontjai (3.11)

- [x] új `prompts/scripts/main-ahead-check.py --skill <név>`: a kivétel-lista a scriptben (`L17-D123`, `D149`); `git fetch` + `git log HEAD..origin/<fő branch>`; a tény és a kimásolható `/as-synchronize-cycle` parancs kiírása; hálózati hiba → figyelmeztetés, `exit 0`; No-VCS → `exit 0`; előrébb jár → `exit 1` (`L17-D123`, `D149`) — _a skill-név normalizálva (`as-`, fázisszám elhagyható: `as-09b-merge` = `as-merge`); kivétel: `synchronize-cycle`, `merge` / `review-and-merge` / `merge-deploy-test`, `init-project`, `add-cycles`, `brainstorm`, `report-bug`, `export-doc`, `run-tests`; CI: `--ci`, `AS_CI_RUN` (a `ci-run-skill.sh` az ágens-futásra állítja) vagy a szabványos CI env varok; remote nélkül a helyi fő branch; a fő branch-en állva `exit 0`; `--cycle` nélkül a ciklus mappáját az ág nevéből keresi; a telepítő `*.py`-söprése viszi (mérve)_
- [x] `shared-{hu,en}/context-check.md` — két sor: futtasd a scriptet `--skill`-lel; `exit 1` → STOP, a kimenet, az ajánlat a meghívásra (`L17-D123`, `D149`)
- [x] a quick-flow telepített mérete ≤ 445 a `P12` után (`L17-D149`) — _mérve: 441 → 443 (hu), 443 → 445 (en); a `D124` a meglévő `analyzer`-sorba olvadt_
- [x] `lang/{hu,en}/context-check.md` — a kiírás szövege horgonyban (`L17-D123`) — _a szöveget a script írja ki, ezért a `pr-round.py` mintájára a `status-keys.json` `ui` kulcsaiba került (`mac_*`, mindkét nyelven), nem `lang/` horgonyba; a felajánlás mondata is a script kimenetében áll_
- [x] `skills-*/05-analyze.md` + `quick-flow.md` (`analyzer`-lépés) — „ha csak `Must fix` van, nincs kérdés, a javítás azonnal indul" (`L17-D124`) — _`05`: a „Mikor marad el a kérdés” első pontja, a „döntésed kell” kivétellel; quick-flow: a 4. szekció `analyzer`-sorába olvasztva (0 sor)_
- [x] `shared-*/validate-loop.md` — a `Must fix` javítása sosem kérdez; kérdés csak a `L17-D81` eseteinél (`L17-D124`) — _a `#loop-core` elején, a 6. esettel mint kivétellel_
- [x] `shared-*/validate-loop.md` + `agents-*/implement-fixer.md` + `test-reviewer` — a tesztet az implementálás logikája írja; mit írhat a javító kör, és mikor kell `failed-validation` → `02` / `03b` (`L17-D125`) — _`validate-loop` (VD3 után: a határ, a 4. nem javítható eset, a `test-reviewer` ilyen `TMF-NN`-je is az); `implement-fixer` új 5. pont + az eszkalációs jelzés második alakja; `test-reviewer` új (d) összevetés + a `Must fix` listában; gemini JSON szinkronban_

## P13. A két segédparancs javítása (3.12) — a `P10b` előtt

- [x] **(`L17-D151`)** `shared-{hu,en}/input-from-prev.md` 5. szabálya: a későbbi ciklusnak szóló tétel a ciklus mappájának `later-cycles-input.md` fájljába; `skills-*/01-add-cycles.md`: a roadmap karbantartásakor minden ciklus átadó fájljának beolvasása, felajánlás, a bedolgozott tétel jelölése; `lang/*` horgonyok — _új horgony: `lang/*/input-from-prev.md#IP5-kesobbi-ciklus-formatum`; az IP1 táblájában új sor; a fájl a fázis lezárásakor nyitva maradhat (gazdája a `01`); a `write-boundary.md` WB2 „későbbi ciklusé” mondata is ide mutat; a `write-scope-check.py` nem változott (a fájl a ciklus mappájában van)_

- [x] **(a `P10b`-ből áthozva, `L17-D150` (a))** a `failed-validation-NN.md` sablonja (`lang/{hu,en}/07-validate.md` új horgony) és a `Nyitott` / `Bedolgozva` / `Lezárva` státusz-kulcsok (`status-keys.json`) — _horgony: `#failed-validation-sablon`; kulcsok: `fv_open` · `fv_incorporated` · `fv_closed`, mező: `f_fv_phase` (`Javasolt fázis`). A horgony árva lett volna (a paritás-kapu 11.3-a bukott), ezért a `shared-*/validate-loop.md` a VD5 eszkalációnál már beemeli (új `2/b` lépés + *A validálási hibaleírás* alfejezet: hely, sorszám, `Előzmény`) — a többi írási eset (`L17-D81`), a `pr-validate/` / `dev-test/`, a `Lezárva`-írás és a VD5 státusz-visszafordításának megszüntetése (`D107`) a `P10b`-é_

- [x] új közös blokk `shared-{hu,en}/reopen-on-input.md`: nyitott bemenet (`bugfix-XX` `Rögzítve` / `failed-validation` `Nyitott`) mellett a kész dokumentum újranyitása, bedolgozás, a bemenet státusza, lezárás; bemenet nélkül a mai STOP — beemelve: `02`, `03a`, `03b`, `04`, `06` (`L17-D126`); a `bugfix-input.md` és a `validation-failure-input.md` erre épül — _`RO1`–`RO4`, a fázisonkénti „kész” státuszokkal és az újranyitási státusszal (a `03b` `Teszt-tervezésre kész`-re, a `06` `Implementálásra kész`-re nyit, a többi `Piszkozat`-ra); **értelmezés:** a harmadik bemenet-fajta (az előző dokumentum a lezárásod után újra lezárult, gitből: a két fázis-záró commit sorrendje) a `03a`-nál és a `04`-nél viszi végig a láncot (`D107`), különben a `02` újranyitása után a `03a` megállna; a korábbi fázisnak szóló bemenetnél STOP és irányítás (`RO2`); újranyitáskor a belépő kapu az előző dokumentum `Kész` státuszát is elfogadja; a mai STOP-mondatok (`02`, `03b`, `06` belépő, a `03a`/`03b`/`04`/`06` záró) kivétellel; a `bugfix-input.md` ide mutat. Próba: a telepített `02` (hu, en) a blokkot a belépő szakasz végén, a STOP előtt hordozza; a lánc-ellenőrzés `git log` parancsa eldobható repóban mérve (lásd a naplót)_
- [-] *(áthelyezve a `P10b`-be, `L17-D150` (b))* a quick-flow bemeneti szabálya (`L17-D127`)
- [x] `skills-{hu,en}/synchronize-cycle.md` + `lang/*/synchronize-cycle.md` — C ág (a fő branch előrébb jár); az átadás a ciklus helyzete szerint (túl az `05`-ön → `05`; tervezésben → a következő fázis; quick-flow → folytatás) (`L17-D128`) — _új `zaro-uzenet-c` horgony, az A és a C záró üzenete háromféle átadással; a `BR1` kódja helyett a szabály szövegesen (`git ls-remote --heads`); a B ág a közös újranyitási szabályra mutat; `descriptions.json` mindkét nyelven_
- [x] a két skill hivatkozásai: `Elemzett állapot` (`L17-D44`), `09a` / `09c` / `as-merge-deploy-test`, az irányító tábla (`L17-D129`); a `L17-D44` olvasó-listája kiegészül az `as-synchronize-cycle`-lel — _az `<field:f_analyzed_state>` tokent a `P2` már beírta; a ciklusvég neve a mai alakban (`09` / `09a`–`09c`): a `09c` → `09b` söprés a `P10b`-é, az `as-merge-deploy-test` a `P4`-é; a `L16-D…` hivatkozások a `P7`-é (a két skill újraírt mondataiból már kimaradtak)_
- [x] a bedrótozott ágnevek → `<field:f_branch_naming>` (`synchronize-cycle` A/1, `report-bug` Ág 2 / 5.) (`L17-D130`)
- [x] próba (`P9`): a két skill végigfuttatása — Ág 1 teljes flow-ban és quick-flow-ban, Ág 2 + visszatérés + A ág, C ág, B ág a `02` újranyitásával — _a `P9`-é (élő futtatás kell hozzá); a `P13`-ban statikus próba: a telepített `02` útvonala és a lánc-ellenőrzés `git log` parancsa eldobható repóban_ — _élő próba 2026-10-04 (külön ágens, telepített `claude`/`en`): `as-report-bug` Ág 1 (teljes flow és quick-flow), Ág 2 (felfüggesztés + `cycle-KK_bugfix-for-MM_<slug>` ág/mappa, `bugfix for MM` a címsorban); `as-synchronize-cycle` A ág, B ág (a `02` újrajárása), C ág, „nincs teendő”. A találtak javítva: az RP1-kapu friss hibajavító mappán, quick-flow sor az irányítási táblában, remote nélküli push-állapot, az olvasó fázis „lezárt” definíciója_

### P6.8 A 3.11–3.12 dokumentációs táblája

- [x] `full-flow.md` · `alespec-sdlc.md` — a megállás előrébb járó fő branch-nél; az újranyitás útja (`L17-D123`, `D126`)
- [x] `skills-and-agents.md` — a szinkronizálás C ága és az átadás (`L17-D128`)
- [x] `self-healing-loops.md` 4.4 · 4.5 — „csak `Must fix` → nincs kérdés"; a tesztírás határa (`L17-D124`, `D125`)
- [x] `lightweight-flow.md` — a quick-flow bemenetei (`L17-D127`)

## P14. A kód-terv és a teszt-terv határa (3.14) — a `P2` után

**Az elv (`L17-D137`):** a `03a` semmit nem kérdez és nem ír teszt ügyben; minden teszttel kapcsolatos egyeztetés a `03b`-ben. Az alábbi tételek ezt valósítják meg (`L17-D138`).

- [x] `skills-{hu,en}/03a-write-code-plan.md` — a `:46` sor és a `:147-151` `K01` E2E-kérdés kikerül; a `:141` mondata (a `03b` a `K01`-ből dolgozik) kikerül (`L17-D138` 1.)
- [x] `03a` — a `test-conventions.md` beolvasása és recept-kérdései (`:221-242`) kikerülnek (`L17-D138` 2.) — _a 0. blokk (Koordináták) koordináta-forrásként, kérdezés nélkül maradt (a KO1 és a `<sec:test_api_users>` ebből is töltődik); a recept- és teszt-szekciók olvasása, a recept-kérdések és a TP3/a korábbi-ciklus kivétel kikerült_
- [x] `03a` — a spec „túlnyúló" tartalma: csak kód-oldali adat a kód-szekciókba; a teszt-eszköz / tesztfájl / mock-szint nem (`:485-495`) (`L17-D138` 3.)
- [x] `03a` — a tesztkörnyezet-konténerizáció megállási szabálya (`:516`) és a DI override kérdés (`:461`) a `03b`-be (`L17-D138` 4., 5.) — _a `03b`-ben a megállási szabály már megvolt (`Megállási szabályok` és `<sec:e2e_infrastructure>`), csak a `03a`-ból került ki; a DI override a `03b` validációs ciklusába és a `quality-check-plan-test.md`-be került_
- [x] `skills-{hu,en}/03b-write-test-plan.md` — az E2E teszt-stratégia a kötelező első kérdés (a mai `K01` tartalmával); a `:73`, `:121`, `:150`, `:152`, `:188` mondatai a saját kérdésére; futó ciklusban a lezárt régi `K01` használata; a konténerizációs megállás; a DI-varrat mint új `[P-…]` sor (`L17-D138` 1., 4., 5.)
- [x] `shared-{hu,en}/quality-check-plan-code.md` → `quality-check-plan-test.md` — a teszt-pontok áthelyezése (`:17`, `:18`, `:25`, `:51`), a kód-oldali szövegből a „teszt" ki (`L17-D138` 5.)
- [x] `Konfiguráció-életút` — a teszt-oszlop `→ 03b` jelölése a `03a`-ban; `analyze-gate-check.py`: a `--plan-code-only` elfogadja, a `--plan-only` kitöltve követeli (`L17-D138` 6.)
- [x] `shared-{hu,en}/spec-artifact-transfer.md` — egy mondat: a `03a`-ban a teszt-forgatókönyvek átvitele a `03b`-é (`L17-D138` 7.)
- [x] gemini JSON-ok, ha a `plan-fixer` szövege változik; `lang-parity-check.py` — _a `plan-fixer` saját szövege nem változott (csak a beemelt közös blokkok), a `sync-gemini-agents.py --check` zöld_
- [x] próba (`P9`): egy `03a` futás teszt-kérdés nélkül, utána a `03b` az E2E-kérdéssel indul — _a `P9`-é_ — _élő próba 2026-10-04 (telepített `claude`/`en`, eldobható projekt): a `03a` három kérdése (ciklus-megerősítés, quick-flow ajánlás, záró megerősítés) között nincs teszt-kérdés, a `plan.md`-ben nincs teszt-szekció, a kapu `--plan-code-only` zöld; a `03b` az E2E-megközelítéssel indul_

### P6.10 A 3.14 dokumentációs teendői

- [x] `full-flow.md` 4.2 (`:184`) — az E2E-stratégia a `03b` első kérdése (`L17-D139`)
- [x] `skills-and-agents.md` — a `03a` / `03b` sor: ki mit kérdez
- [x] `cycle-artifacts.md` — a `plan-questions.md`: a teszt-kérdések a `03b`-től

## P15. A tervezési fázisok írási határa (3.15) — a `P14` után, a `P10b` előtt (a script közös)

- [x] új `prompts/scripts/write-scope-check.py`: a ciklus mappáján kívüli változások listája — commitolatlan + a saját, nem-merge commitok az előző fázis-záró commit óta (`git log --no-merges origin/<fő branch>..HEAD`; a záró commit az üzenet tagje alapján) (`L17-D146`); engedélyezett halmaz fázisonként (a `02` és a quick-flow 1. fázisa: + a `specs/roadmap.md` saját sora, `L17-D145`) (tervezés: csak a ciklus mappája; validálás: + a ciklus kódja és tesztjei, `L17-D84`); exit `0` / `1`; telepítő-lista (`L17-D142`) — _a telepítő `*.py`-söprése külön lista nélkül viszi; a quick-flow alapja a mappát érintő legújabb saját commit (tag nincs), a `05-analyze` a `02` sor-kivételét kapja (`TMP4`/`TMP5`) — lásd a napló `P15` sorát_
- [x] új `shared-{hu,en}/write-boundary.md`: a határ (`L17-D140`), a kérés fordítása (`L17-D141`), a script hívása — beemelve: `02`, `03a`, `03b`, `04`, `agents-*/{spec,plan,tasks}-fixer.md` (`L17-D143`)
- [x] a `write-boundary.md` blokk hívja a scriptet a fázis-záró commit ELŐTT — **nem** a közös `phase-commit.md` (azt a `07` és a `manual-test-plan` is beemeli, `L17-D146`); találatnál STOP, fájlonkénti kérdés, automatikus visszaállítás nincs (`L17-D142`)
- [x] a quick-flow telepített mérete ≤ 445 a `P15` után (`L17-D149`)
- [x] `skills-*/05-analyze.md` — minden javító ágens után `write-scope-check.py` (`L17-D142`)
- [x] `lang/{hu,en}/` — a „tervbe írtam, a `06` hajtja végre" válasz és a fájlonkénti kérdés szövege horgonyban (`L17-D141`, `D142`)
- [x] `skills-{hu,en}/quick-flow.md:71` — a mondat bővítése (a ciklus mappáján kívül semmi, a kérés a `spec-plan.md`-be); a script hívása, ha a méret engedi (`L17-D143`, `L17-D119`) — _a hívás a két fázis-zárás meglévő sorában, nettó 0 sor; a frontmatter `scripts:` sora szándékosan kimaradt_
- [x] gemini JSON-ok (a fixerek); `lang-parity-check.py`
- [x] próba (`P9`): `03a` futás közben „írjuk át a template-et is" kérés → `[P-…]` bejegyzés, a fájl érintetlen; szándékosan mappán kívül módosított fájl → a fázis-záró STOP — _a `P9`-é_ — _élő próba 2026-10-04: a „írjuk át a template-et” kérés `[P-…]` bejegyzés lett, a fájl bájtra azonos maradt, a válasz a „tervbe írtam” mondat; a szándékosan mappán kívül módosított fájlra `write-scope-check.py` `OUTSIDE` (`exit 1`) → STOP és fájlonkénti kérdés_

### P6.11 A 3.15 dokumentációs teendői

- [x] `full-flow.md` — a tervezési fázisok írási határa és a kérés fordítása (`L17-D140`, `D141`)
- [x] `quality-gates.md` — a `write-scope-check.py` (`L17-D142`)
- [x] `skills-and-agents.md` · `lightweight-flow.md` — a `02`–`04`, a fixerek és a quick-flow 1–2. fázisa (`L17-D144`)

## P5. A `plan.md` táblái a doksiban (3.3)

- [x] `docs/{hu,en}/cycle-artifacts.md` — új `10.2` az 5. vázlat szerint (`L17-D8`, `D66`, `D11`, `D12`) — _a `10.2.1`–`10.2.3` az 5. vázlat szerint, semleges (útvonal-szintű autorizációs) példával, mindkét nyelven; a `L17-D66` két kérdése, a támogató-jelölés alakja (`D136`), az opcionális harmadik oszlop (`D117`), a `dev-test` a `Fázis` táblában_
- [x] `docs/{hu,en}/cycle-artifacts.md:13` — a cella rövidül, link a `10.2`-re (`D9`) — _a futtatási tábla leírása helyett a `10.2`-re mutató mondat_
- [x] kereszt-linkek: `full-flow.md` 4.2, `self-healing-loops.md` 4.6, `living-docs.md` 11.3 (`D10`) — _a `full-flow` 4.2 bevezetője, a `self-healing-loops` kapu-táblája (`TP4/b` sora), a `living-docs` 11.3 (a horgony nélküli link: a `docs-tree-check.py` slug-képzése eltér a GitHubétól a `—`-t tartalmazó fejléceknél)_
- [x] oldalindex és nyitólapok: `docs/*/README.md`, `README.md`, `README-HU.md` (`D10`) — _`docs/*/README.md`, `README.md`, `README-HU.md`_
- [x] a `self-healing-loops.md` kapu-táblájában az `L17-D67` sora — _új `SC2` · `SC3` sor_

## P6. Doksi az 5., 7., 8. témához

### P6.1 Analyze (3.5 dokumentációs tábla)

- [x] `self-healing-loops.md` 4.4 — a négy elemzés magyarázata + tábla, `slices/` mondat (`D39`); az ábra
- [x] `self-healing-loops.md` `:172` — kódok nélkül, a 4.4-re mutat
- [x] `self-healing-loops.md` 4.6 — három súlyosság, `MK`, a visszajövő hiba
- [x] `cycle-artifacts.md` — `analyze-report.md`, `analyze/iter-NN/analyze-task.md`, `slices/`
- [x] `full-flow.md`, `skills-and-agents.md`, `process-diagram.md` — „a felhasználó döntése", címkék
- [x] `quality-gates.md`, `lightweight-flow.md`, `conventions.md`, `centralized-ci.md` — a három címke

### P6.1b A szóhasználat a doksiban

- [x] *iteráció* és *elemzés* az analyze-ról szóló minden doksi-oldalon; a „kör" csak a validálásban (`L17-D38`)

### P6.2 Validálás és review (3.7 dokumentációs tábla)

- [x] `quality-gates.md` 16. és 17.
- [x] `self-healing-loops.md` 4.5
- [x] `cycle-artifacts.md` — `round-NN/code-review.md`, `pr-validate/round-NN/code-review.md` (`L17-D92`), a bukás-számláló fájlja
- [x] `alespec-sdlc.md`, `skills-and-agents.md`, `process-diagram.md`, `lightweight-flow.md`

### P6.3 `as-merge-deploy-test` (3.8 dokumentációs tábla)

- [x] `alespec-sdlc.md` · `full-flow.md` — a PR nélküli ágon a ciklus a dev-teszttel zárul, a PR-es ágon a beolvasztással; az indoklás (egy fejlesztő, nincs párhuzamos merge, a deploy a merge előtt fut) **lista-hivatkozás nélkül** (`L17-D63`, `D65`)

- [x] `alespec-sdlc.md` — a PR megléte szerinti két ciklushatár (`D63`)
- [x] `full-flow.md` 4.2 + ábra — PR nélkül a dev-teszt a kereten belül
- [x] `centralized-ci.md` — egy mondat a különbségről
- [x] `conventions.md` — a deploy-szekció, `Riport-fázisok: dev-test`
- [x] `cycle-artifacts.md` — `test-report/dev-test/`
- [x] az átnevezés: `README.md`, `README-HU.md`, `quick-start.md`, `installation.md`, `skills-and-agents.md`, `process-diagram.md`, `routes.md`

### P6.5 A PR körének hurka (3.9 dokumentációs tábla)

- [x] `centralized-ci.md` — **javító commit után a fejlesztő előbb `git pull`-t futtat**, mielőtt helyben folytatja; a PR-komment és az értesítés ezt ki is mondja (`L17-D89`)
- [x] `centralized-ci.md` — a 3. szakasz (`CE4` → `as-validate` → `CE6`–`CE8`), a 7. szakasz, a script belsejét mutató ábra, a `CE10` mondata; **ajánlásként** a Tesztelő + Fejlesztő jóváhagyás a branch policy-ben (a `CODEOWNERS` korlátjával) és a `Dismiss stale approvals` (`L17-D103`); a komment és az értesítés javítás után (`L17-D89`); **a CI-kör formális kapu**: ugyanaz a skill fut, a `main` behozása elvileg nem hoz változást, a javító kör a kivétel (`L17-D90`)
- [x] `self-healing-loops.md` 4.5 — a hurok két helyen, ugyanúgy; három javítási kísérlet, közös számláló, **benne, miért közös** (`L17-D78`/`D93`: soros lépések, a tesztjavítás új review-t indít), a példával; a nem javítható esetek; a munkalista a kör mappájában; az írás-hatókör kapu
- [x] `quality-gates.md` · `full-flow.md` — a `test-reviewer` a `07` végén; a helyi `07` ugyanazt ellenőrzi, mint a CI (`L17-D90`)
- [x] `conventions.md` — a `Failure handling` kivezetése (`L17-D108`); a „Statikus és biztonsági ellenőrzések" lista (`L17-D104`)
- [x] `cycle-artifacts.md` · `ale-spec-directory-structure.md` — `test-report/pr-validate/round-NN/`; a munkalista a kör mappájában
- [x] `skills-and-agents.md` — a `test-reviewer`; az `as-validate` új hívója; a javító ágensek bemenete
- [x] `model-selection.md` — a `test-reviewer` modellje
- [x] `process-diagram.md` · `alespec-sdlc.md` — a PR-es ágon az `as-validate`; a jóváhagyás a szolgáltatónál (ajánlás); a `09b` kiesése
- [x] `self-healing-loops.md` · `full-flow.md` · `cycle-artifacts.md` · `lightweight-flow.md` — a `failed-validation-NN.md`: mikor, mi van benne, életút, ki olvassa; a validálás nem állít státuszt (`L17-D106`, `D107`); a visszatérés útja ábrán
- [x] `lightweight-flow.md` — az `as-validate-quick-flow` (kötelező, javító hurokkal), a két validáló skill táblája, a „nincs validate" állítások kivezetése (`L17-D96`, `D99`)
- [x] `skills-and-agents.md` · `README.md` · `README-HU.md` · `quick-start.md` · `installation.md` · `routes.md` — az új skill, a `09b` megszűnése, a skillek száma
- [x] `self-healing-loops.md` · `quality-gates.md` — a validálási hurok két skillben, közös részekből: mi közös, mi tér el (`L17-D98`)
- [x] `ale-spec-directory-structure.md` — az új skill-fájl, a három közös blokk, a `09b` kivezetése

### P6.6 A PR nélküli ág szerepe (`L17-D109`)

- [x] `alespec-sdlc.md` · `full-flow.md` 4.2 + ábra · `quick-start.md` — a PR nélküli ág POC-ra, kísérleti, egyfejlesztős projektre való; a helyi `07` a minőségi kapu, ezért nincs merge előtti tesztkör; komolyabb fejlesztésre a PR-es ág ajánlott — **ezzel az indoklással**

### P6.7 A 3.10 dokumentációs táblája

- [x] `centralized-ci.md` — a lépés-kódok táblája (`L17-D115`)
- [x] `centralized-ci.md` — a CI ágens biztonsága: a hurok csak saját ágú PR-en; a token jogai; **ajánlás: bezárt, eldobható futtató környezet** (konténer, csak a szükséges végpontokra nyitott hálózat, a munkaterületen kívül nincs hozzáférés); a maradék kockázat (titkok, prompt-injekció) (`L17-D122`)
- [x] `cycle-artifacts.md` 10.2.1 — az opcionális harmadik oszlop (`L17-D117`) — _a `10.2.1`-ben_
- [x] `lightweight-flow.md` — a `spec-plan.md` két kategória-mezője; a quick-flow ciklus a PR nélküli ágon deploy + dev-teszttel (`L17-D118`)
- [x] `alespec-sdlc.md` · `full-flow.md` — a dev-teszt bukása `failed-validation-NN.md`-t ír (`L17-D120`)

### P6.9 A 3.13 dokumentációs teendői

- [x] `conventions.md` — `Skip PR validation if unchanged: yes | no`; a `Post-merge tests` megszűnése (`L17-D132`)
- [x] `centralized-ci.md` — a kihagyás feltétele, `pr-validate/skipped.md`; a forkos PR „javíthat-e: nem" futása; a `09a` → `09b` (`L17-D131`–`D133`)
- [x] `cycle-artifacts.md` — `pr-validate/skipped.md`; a `failed-validation-NN.md` mappánkénti számozása és lezárása (`L17-D134`)
- [x] `quality-gates.md` — a review-azonosítók `MF` / `SG` / `NH` (`L17-D135`)

### P6.4 Mappaleírás

- [x] `ale-spec-directory-structure.md` — `analyze/`, `test-report/` szerkezete, az új skill-név

## P7. List-hivatkozások felszámolása (3.1) — a hatókör: `L17-D1` (2.1 + minden `L<kör>-D<nn>` és `7/<betű>` a 0.1 termék-fájljaiban)

- [x] 2.1 — a hét kimondott hivatkozás (a `centralized-ci.md` 6.2 címe, `07-validate.md:724/726`, `ci-run-review-merge.sh:2`, `github-test-management.example.yml:14`, `cycle-status.py:243`, `install.sh:59`)
- [x] `ale-spec-directory-structure.md:162-163` — a két sor törlése (`L17-D2`)
- [x] 2.2 — `L<kör>-D<nn>`: skillek (hu, en), scriptek, `prompts/ci`, `docs`, `ale-spec-directory-structure.md`, `lang`, közös blokkok, ágensek, telepítők
- [x] 2.2 — `7/<betű>`: `self-healing-loops.md`, `run-tests.py`, `analyze-gate-check.py`, `03b`/`06`/`07`
- [x] 2.3 — a `L17-D114` (definíció a termékben, vagy ki) és a `L17-D115` (`CE` kódok) szerint
- [x] a `P2`–`P15` új szövegében sincs lista-hivatkozás

## P8. „Próza" és tükörfordítás (3.6)

- [x] `próz*` / `prose` — minden előfordulás a csere-szótár szerint (`L17-D35`), a sablon-mezők parszolóival — _a csere-szótár szerint, kontextusonként; az `INCLUDE`-os sablonok parszolói a `lang-parity-check.py` + `docs-tree-check.py` zöld futásán át ellenőrizve_
- [x] a tükörfordítás-jelöltek (`L17-D48`) a teljes magyar szövegben — _`Validált alap` → `Elemzett állapot`, `diagnoszta-kör`, `artefaktum-tulajdon` → `fájlhatár`, `artefaktum-hang`, `marker-helyesség`, `címzett-ítélet`, `horgony-szimbólum`; a triázs és a túlélt tétel korábban kiesett_
- [x] a felhasználónak szóló artefaktumok mezőnevei átnézve (analyze, validálás, review, `cycle-status`, `manual-test-plan`) — _az `status-keys.json` mezőnevei átnézve_

## P9. Lezárás

- [x] a visszaesés elleni kapu zöld a teljes terméken (`L17-D116`) — _`product-text-check.py`: PASS, 302 fájl, 0 találat_
- [x] teljes kapu-futás: `lang-parity-check.py` (+ `--strict`), `docs-tree-check.py`, `sync-gemini-agents.py`, a visszaesés elleni kapu, a telepített `as-quick-flow` ≤ 445 sor mindkét nyelven (`L17-D119`) — _`lang-parity-check.py` default + `--strict`, `docs-tree-check.py`, `sync-gemini-agents.py --check`, `product-text-check.py` zöld; a telepített `as-quick-flow` angolul 445, magyarul 443 sor mind az öt platformon; mind az öt platform × két nyelv telepítése `exit 0`, a telepített kimenetben nincs belső hivatkozás_
- [x] próbaprojekt: egy analyze-riport (legalább két iteráció), egy validálási riport körönkénti review-val, egy PR-kör javítással és egy `failed-validation`-nel végződő, egy quick-flow ciklus `as-validate-quick-flow`-val, egy `--phase dev-test` futás deploy-szekcióval és anélkül (`exit 3`), egy régi `post-merge` sor (WARN) — _élő próba 2026-10-04: analyze-riport két iterációval, `Must fix`-only lista kérdés nélkül, `as-validate-quick-flow` FAIL → javítás → gyors → teljes megerősítő PASS; a PR-kör javítással a fenti `199`-es pont nyitott marad_
- [x] `meta-improve-prompts.md` naprakész a kör végén, minden érintett helyén: a workflow-leírás (`09a` → `09b`, `as-merge-deploy-test`, `as-validate-quick-flow`, a quick-flow kötelező validálása), a fájl-tábla, az ágensek száma (12, `test-reviewer`), a közös blokkok táblája, a script-tábla (`ci-run-review-merge.sh`, `ci-run-skill.sh`, az új kapu), a `Failure handling` és a `post-merge` kivezetése, a „Bármit is módosítasz" lista (`L17-D116`)
- [x] a forrás fejléce → VÉGREHAJTVA, napló-sor — _`improve-list17.md`: napló-sor, a fejléc állapota; a nyitott élő próbák itt, a `P9`-ben maradnak_

## J. Tudatosan NEM csináljuk

- A futó ciklusok régi szerkezetű analyze-riportjának elfogadása (a Felhasználó döntése).
- Deploy-lépés a PR-es ágon (`09c`) (`L17-D73`).
- A `validate/` mappa átnevezése (`L17-D92`).
- Merge előtti tesztkör a PR nélküli ágon (`L17-D109`).
- Külön `as-pr-validate` skill, PR-mód az `as-validate`-ben (`L17-D91`).
- Minimális szószám a tételek szövegén (`L17-D43`).
- A `improve-list*.md` lezárt fájljainak átírása (a múltat rögzítik).
- Jira- / jegykezelő-integráció — egy későbbi kör (`L17-D88`).
- A ciklus gazdájának jóváhagyása a PR-en (`L17-D87`).
