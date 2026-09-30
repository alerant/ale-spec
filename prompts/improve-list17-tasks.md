# `list17` — feladatlista és állapot

> A `prompts/improve-list17.md` minden döntésének és érintett fájljának végrehajtási állapota.
> `[x]` = kész, `[ ]` = hátra van. Minden tétel mellett a forrás (`L17-Dn`, `Qn`, szakaszszám).
> A csomagolást és a sorrendet a forrásdokumentum **6.** szakasza rögzíti; a betűjelek itt a
> csomagokat követik (`P0`–`P9`).
> **Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` ·
> ágens-változásnál `sync-gemini-agents.py` · quick-flow-változásnál a telepített méret ≤ 445 sor
> mindkét nyelven · napló-sor a forrás 10.-ében · **STOP**. Commit csak kérésre.
> **A végrehajtás csak a Felhasználó kifejezett jelére indul** (`L17-D13`).

---

## A. Tervezés (a forrásdokumentum)

- [x] Hatókör (0.1), fogalmak (0.2), mért állapot (2.1–2.14)
- [x] Döntések témánként (3.1–3.8), témánkénti dokumentációs táblák
- [x] Elvetett alternatívák (4.), a `10.2` vázlata (5.), a riport-vázlat (8.), a meta-szabály (9.)
- [x] Végrehajtási csomagok és sorrend (6.)
- [ ] `P0` — `Q1` lezárva (csupasz azonosítók besorolása)
- [ ] `P0` — `Q2` lezárva (`CE0`–`CE15`: áthozás vagy megszüntetés)
- [ ] `P0` — `Q3` lezárva (visszaesés elleni kapu)
- [ ] `P0` — `Q4` lezárva (a Fordított lefedettség harmadik oszlopa)
- [ ] `P0` — `Q17` lezárva (quick-flow és deploy)
- [ ] `P0` — a lista végső átnézése; a Felhasználó jele a végrehajtásra; a fejléc → VÉGREHAJTÁS

## B. Már elkészült (a specifikáció előtt — `L17-D13` eltérés, a Felhasználó jóváhagyta)

- [x] 2. téma — `ci-run-review-merge.sh --local` (`L17-D3`–`D7`)
- [x] 2. téma — `docs/{hu,en}/centralized-ci.md` (3.1, 5. *Lokális mód*, 12. példa)
- [x] 2. téma — `ale-spec-directory-structure.md` (a script sora)
- [x] 2. téma — próbaprojekt: négy eset + `--local` nélküli viselkedés
- [x] 1. téma — `docs/{hu,en}/installation.md:7` a `list16` hivatkozás nélkül

## P1. Munkarend (`L17-D13`–`D15`, 9.)

- [ ] A szabály a `meta-improve-prompts.md` `## Feladatod` szekciójának elejére (a 9. szöveg)

## P2. Az analyze-riport és a `Must fix` (3.5, `L17-D67`)

### P2.1 Ágensek

- [ ] `agents-{hu,en}/analyzer.md` — három súlyosság (`L17-D22`); `MK1`–`MK6` + bizonyíték (`D25`); kategória marad (`D29`); a szöveg mércéje (`D30`); iteráció / elemzés szóhasználat (`D38`)
- [ ] `agents-{hu,en}/analyzer-exec.md` — ugyanez; a végrehajthatósági ellenőrzések a `Checks run` / `Executability checks` sorainak nyelvén (`D34`, `D37`)
- [ ] `agents-{hu,en}/{spec,plan,tasks}-fixer.md` — bemenet: `analyze/iter-NN/analyze-task.md` (`D27`)
- [ ] gemini-agent JSON-ok (`sync-gemini-agents.py`)

### P2.2 A `05` skill és a sablon

- [ ] `skills-{hu,en}/05-analyze.md` — a felhasználó döntése csak `Suggested` / `Nice to have`-re (`D23`); `PASS` (`D24`); iteráció = diagnózis + döntés + javítás (`D28`); a „két javítás után is visszajövő hiba" (`D47`); a riport az iterációk alatt (`D16`); szó szerinti átvétel (`D32`); a diagnózis-szöveg nem íródik át (`D31`)
- [ ] `lang/{hu,en}/05-analyze.md` riport-sablon — a 8. vázlat: fejléc (`D44`), összefoglaló sora (`D40`), `Checks run` + `Executability checks` (`D33`, `D34`, `D37`), a megállapítás-tábla „A felhasználó kérte a javítást" oszloppal (`D26`, `D17`, `D18`), részletek pipa nélkül (`D19`), `Javítás` blokk, „A jóváhagyott terv lefedettsége" (`D36`), jelmagyarázat
- [ ] `lang/{hu,en}/05-analyze.md` — az `analyze-task.md` sablon iterációnkénti alakja (`D27`); az `## Elvetett tételek` megszűnik (`D20`)
- [ ] a sablonból kikerül a `slices/` magyarázata (`D40`) és minden szabálykód a címekből
- [ ] `shared-{hu,en}/fix-mode-*.md` — a bemenet és a címkék
- [ ] `lang/*/descriptions.json` — a `05` leírása, ha a címkéket említi

### P2.3 A kapu (`analyze-gate-check.py`)

- [ ] RC-átírás: iterációnként task-lista = `kötelező` + `[x]` sorok; lezáráskor mind `kész`; minden azonosító a táblában (`D21`)
- [ ] `Must fix` visszasorolása, ha hiányzik az `MK` kód vagy a bizonyíték (`D25`)
- [ ] szöveg-padló: `fájl:sor`, szabálykód-tilalom, utólagos azonosító tilalma (`D43`)
- [ ] a `Checks run` hét sorának ellenőrzése (`D33`)
- [ ] egyetlen generált lefedettségi blokk, a támogató szekciókkal (`D36`)
- [ ] a nem blokkoló javaslatok `Nice to have`-ként, `G-NN` azonosítóval (`D42`)
- [ ] **scope-kapu:** FAIL, ha egy sor spec-forrás nélküli, vagy egy `[P-…]` szekció hiányzik a Fordított lefedettség táblából; a támogató-kivétel alakja (`L17-D67`)
- [ ] a fejléc új mezőneve (`Elemzett állapot`) a parszolóban (`D44`)

### P2.4 Olvasók és a másik út

- [ ] `cycle-status.py` (`:312`, `:548`) — az új fájl-útvonalak és a fejléc
- [ ] `skills-{hu,en}/06-implement.md`, `manual-test-plan.md` — `Elemzett állapot` (`D44`)
- [ ] a merge-ág (`09` / új név, `09c`) — `Elemzett állapot` keresztellenőrzés
- [ ] `skills-{hu,en}/03a-write-code-plan.md` + `shared-*/quality-check-plan-code.md` — a scope-kapu új szabálya (`D67`)
- [ ] `skills-{hu,en}/quick-flow.md` — csak a három címke (`D45`); méret ≤ 445 sor

## P3. A validálási és a review-riport (3.7)

- [ ] `lang/{hu,en}/07-validate.md` sablon — kódok nélkül (`D49`); „Javítás" alfejezet; „Megállapítások" tábla (`D50`); egy lépés = egy sor (`D51`); „teljes kör" / „gyors kör" + magyarázat, „megszakadt" (`D53`); következtetés előbb (`D54`); a `### Bukott elemek` és a `### Kódreview` megszűnik
- [ ] `round-log.py` — egy lépés egy sor (`D51`); a `HISTORY_HEADER` kivezetése (`D52`); a felmentés a lépés-sorban (`D53`)
- [ ] `failure-counter.py` — külön gépi fájl a `test-report/validate/` alatt (`D52`); a `05` használata is
- [ ] `validate-gate-check.py` — a felmentés-sor új helye (`D53`); a review útvonala (`D55`)
- [ ] `skills-{hu,en}/07-validate.md` — körönkénti review (`D55`), a zárt fájl-lista (`:211`, `:217`, `:228`), a megszakadás-felismerés (`:127-128`)
- [ ] `agents-{hu,en}/reviewer.md` — három címke (`D46`); pipa és állapot nélkül (`D56`); a fejléc és az összefoglaló (`D57`); a kör mappája
- [ ] `agents-*/review-fixer` — bemenet a kör review-jából
- [ ] `skills-{hu,en}/09b-review.md` — `test-report/pr-review/code-review.md` (`D58`)
- [ ] `skills-{hu,en}/09c-merge.md` — a merge-kapu forrása (`D59`)
- [ ] `ci-run-review-merge.sh:568` — az engedélyezett útvonal (`D58`)
- [ ] gemini-agent JSON-ok (`sync-gemini-agents.py`)

## P4. `as-merge-deploy-test` (3.8)

- [ ] `skills-{hu,en}/09-review-and-merge.md` → `as-merge-deploy-test` (fájl, frontmatter, név); az új lépés a merge előtti kör és a beolvasztás között (`L17-D60`, `D61`)
- [ ] a deploy lépés: megerősítés (`D68`), deploy, health-check, dev-teszt (`--phase dev-test`), bukás-ág (`D72`), a szekció hiányában kihagyás (`D64`)
- [ ] `lang/{hu,en}/00-init-project.md` + `skills-*/00` — a deploy-szekció a `conventions.md` sablonban és a kérdések (`D69`); `Riport-fázisok: dev-test` (`D70`)
- [ ] `run-tests.py` — `dev-test` érték, csak deploy-szekció mellett, különben `exit 3` (`D70`)
- [ ] `analyze-gate-check.py` (`PH1`) és `report-gate-check.py` — a `dev-test` érték és a `test-report/dev-test/` (`D70`, `D71`)
- [ ] `skills-{hu,en}/03b-write-test-plan.md` + `quality-check-plan-test.md` — mikor `dev-test` (`D70`)
- [ ] `version-bump.py` — a visszaállítás a dev-teszt bukásakor is (`D72`)
- [ ] telepítő: `install-helper.py`, `install.sh`, `install.ps1`, `lang/*/descriptions.json` — az új skill-név
- [ ] minden hivatkozás a régi névre (`as-review-and-merge`) a promptokban

## P5. A `plan.md` táblái a doksiban (3.3)

- [ ] `docs/{hu,en}/cycle-artifacts.md` — új `10.2` az 5. vázlat szerint (`L17-D8`, `D66`, `D11`, `D12`)
- [ ] `docs/{hu,en}/cycle-artifacts.md:13` — a cella rövidül, link a `10.2`-re (`D9`)
- [ ] kereszt-linkek: `full-flow.md` 4.2, `self-healing-loops.md` 4.6, `living-docs.md` 11.3 (`D10`)
- [ ] oldalindex és nyitólapok: `docs/*/README.md`, `README.md`, `README-HU.md` (`D10`)
- [ ] a `self-healing-loops.md` kapu-táblájában az `L17-D67` sora

## P6. Doksi az 5., 7., 8. témához

### P6.1 Analyze (3.5 dokumentációs tábla)

- [ ] `self-healing-loops.md` 4.4 — a négy elemzés magyarázata + tábla, `slices/` mondat (`D39`); az ábra
- [ ] `self-healing-loops.md` `:172` — kódok nélkül, a 4.4-re mutat
- [ ] `self-healing-loops.md` 4.6 — három súlyosság, `MK`, a visszajövő hiba
- [ ] `cycle-artifacts.md` — `analyze-report.md`, `analyze/iter-NN/analyze-task.md`, `slices/`
- [ ] `full-flow.md`, `skills-and-agents.md`, `process-diagram.md` — „a felhasználó döntése", címkék
- [ ] `quality-gates.md`, `lightweight-flow.md`, `conventions.md`, `centralized-ci.md` — a három címke

### P6.2 Validálás és review (3.7 dokumentációs tábla)

- [ ] `quality-gates.md` 16. és 17.
- [ ] `self-healing-loops.md` 4.5
- [ ] `cycle-artifacts.md` — `round-NN/code-review.md`, `pr-review/code-review.md`, a bukás-számláló fájlja
- [ ] `alespec-sdlc.md`, `skills-and-agents.md`, `process-diagram.md`, `lightweight-flow.md`

### P6.3 `as-merge-deploy-test` (3.8 dokumentációs tábla)

- [ ] `alespec-sdlc.md` — a PR megléte szerinti két ciklushatár (`D63`)
- [ ] `full-flow.md` 4.2 + ábra — PR nélkül a dev-teszt a kereten belül
- [ ] `centralized-ci.md` — egy mondat a különbségről
- [ ] `conventions.md` — a deploy-szekció, `Riport-fázisok: dev-test`
- [ ] `cycle-artifacts.md` — `test-report/dev-test/`
- [ ] az átnevezés: `README.md`, `README-HU.md`, `quick-start.md`, `installation.md`, `skills-and-agents.md`, `process-diagram.md`, `routes.md`

### P6.4 Mappaleírás

- [ ] `ale-spec-directory-structure.md` — `analyze/`, `test-report/` szerkezete, az új skill-név

## P7. List-hivatkozások felszámolása (3.1)

- [ ] 2.1 — a hét kimondott hivatkozás (a `centralized-ci.md` 6.2 címe, `07-validate.md:724/726`, `ci-run-review-merge.sh:2`, `github-test-management.example.yml:14`, `cycle-status.py:243`, `install.sh:59`)
- [ ] `ale-spec-directory-structure.md:162-163` — a két sor törlése (`L17-D2`)
- [ ] 2.2 — `L<kör>-D<nn>`: skillek (hu, en), scriptek, `prompts/ci`, `docs`, `ale-spec-directory-structure.md`, `lang`, közös blokkok, ágensek, telepítők
- [ ] 2.2 — `7/<betű>`: `self-healing-loops.md`, `run-tests.py`, `analyze-gate-check.py`, `03b`/`06`/`07`
- [ ] 2.3 — a `Q1` / `Q2` döntése szerint
- [ ] a `P2`–`P6` új szövegében sincs lista-hivatkozás

## P8. „Próza" és tükörfordítás (3.6)

- [ ] `próz*` / `prose` — minden előfordulás a csere-szótár szerint (`L17-D35`), a sablon-mezők parszolóival
- [ ] a tükörfordítás-jelöltek (`L17-D48`) a teljes magyar szövegben
- [ ] a felhasználónak szóló artefaktumok mezőnevei átnézve (analyze, validálás, review, `cycle-status`, `manual-test-plan`)

## P9. Lezárás

- [ ] a visszaesés elleni kapu, ha a `Q3` igen (új repó-karbantartó script)
- [ ] teljes kapu-futás: `lang-parity-check.py` (+ `--strict`), `docs-tree-check.py`, `sync-gemini-agents.py`, quick-flow méret
- [ ] próbaprojekt: egy analyze-riport (legalább két iteráció), egy validálási riport körönkénti review-val, egy `--phase dev-test` futás deploy-szekcióval és anélkül (`exit 3`)
- [ ] a forrás fejléce → VÉGREHAJTVA, napló-sor

## J. Tudatosan NEM csináljuk

- A futó ciklusok régi szerkezetű analyze-riportjának elfogadása (a Felhasználó döntése).
- Deploy-lépés a PR-es ágon (`09c`) (`L17-D73`).
- A `post-merge/` mappa átnevezése (`L17-D58`).
- Minimális szószám a tételek szövegén (`L17-D43`).
- A `improve-list*.md` lezárt fájljainak átírása (a múltat rögzítik).
