# `list16` — teljes feladatlista és állapot

> A `prompts/improve-list16.md` **minden** döntésének, követelményének és érintett fájljának
> végrehajtási állapota, a repó **2026-09-30-i mérése** alapján (`grep` a teljes fán, a
> `list13`/`list16` fájlokon kívül).
> `[x]` = kész (dokumentumban vagy implementációban), `[ ]` = hátra van.
> Minden tétel mellett a forrás-azonosító (`L16-Dn`, `Mn`, `Qn`, szakaszszám).
> **Ez a lista nem helyettesíti** a forrásdokumentum `6.` szakaszát (a végrehajtási csomagokat és
> a sorrendet); a `6.` kitöltésekor ebből érdemes dolgozni.

---

## A. Tervezés (dokumentum-szint)

### A.1 Ami a forrásdokumentumban már kész

- [x] `0.1` — a kör hatóköre tisztázva (a **használó projekt** SDLC-je, nem a keret saját verziózása)
- [x] `2.` — mérés: `M1`–`M8` (`fájl:sor` hivatkozásokkal)
- [x] `M4` — a ripple mérése (~70 fájl)
- [x] `3.a` — `L16-D1`, `L16-D2`, `L16-D3` (a hatókör határa)
- [x] `3.b` — `L16-D4`, `L16-D5`, `L16-D6`, `L16-D7` (verziózás)
- [x] `3.c` — `L16-D8`, `L16-D9` + kidolgozott példa, `L16-D10`, `L16-D11`, `L16-D12` (törő változás, hibajavítás)
- [x] `3.d` — `L16-D13`–`L16-D18` (a kör végrehajtásáról)
- [x] `4.` — elvetett alternatívák, audit-nyom (11 tétel)
- [x] `5.1` — az `as-report-bug` specifikációja
- [x] `5.2` — az `as-synchronize-cycle` specifikációja (Ág A, Ág B, státusz-artefaktum, „amit NEM csinál")
- [x] `8.` — a `list15` ütközésének leírása és az ajánlás
- [x] `9.` — a keret saját verziózása függelékbe téve (nem ennek a körnek a tárgya)
- [x] `Q1` lezárva → `L16-D15`
- [x] `Q2` lezárva → `L16-D16`
- [x] `Q3` tárgytalan → `L16-D17`
- [x] `Q10` lezárva → `L16-D17`

### A.2 Nyitott kérdések (`7.`) — a kör akkor indulhat, ha kiürül

- [x] `Q4` → `L16-D19`: `commit` + `dirty` a `results.json`-ben, kapu nélkül; `--append` eltérő commitnál `exit 2`
- [x] `Q5` → `L16-D20`: nincs legacy-kezelés (a keret experimental); az **ismeretlen** `Fázis` érték a `run-tests.py`-ban FAIL, nem csendes visszaesés
- [x] `Q6` → `L16-D21`: az `as-dev-test` ág egyszerűen törlődik
- [x] `Q7` → `L16-D22`: STOP, a léptetés visszaáll; a cél mindig a `main` `VERSION`-je + 1
- [x] `Q8` → `L16-D23`: a keret jel láttán javasol, a user jóváhagy; `Verzió-lépés: major` mező a `plan.md`-ben (quick-flow: `spec-plan.md`)

### A.3 A forrásdokumentum rendbetétele

- [x] `6.` szakasz kitöltése: végrehajtási csomagok és sorrend (`P0`–`P9`, 2026-09-30)
- [x] A `Q4`–`Q8` lezárása: `L16-D19`–`L16-D23` beírva a `3.d`-be, a `7.` tábla kihúzva — **kész**, lásd a napló 2026-09-30-as sorát
- [x] Névegységesítés (`P0`, 2026-09-30): a `0.` (a `21.` sor) és a `10.` napló még `as-synchronize-from-main`-t ír; a lezárt név `as-synchronize-cycle` (`L16-D12`)
- [x] A `10.` napló sorrendje (`P0`) (a 2026-09-28-as sor a 2026-09-27-es sorok közé ékelődött)
- [x] A fejléc állapota: **BESZÉLGETÉS ALATT** → **FUT** (`P0`, 2026-09-30)
- [x] A fejléc állapota: **FUT** → **VÉGREHAJTVA** (`P9`)

---

## B. Az új SDLC-oldal (`L16-D18`)

- [x] `docs/hu/alespec-sdlc.md` megírva
- [x] `docs/en/alespec-sdlc.md` megírva (azonos fájlnév, `L14-D6`, `DG1`)
- [x] Első tétel a tartalomjegyzékben: `README.md`
- [x] Első tétel a tartalomjegyzékben: `README-HU.md`
- [x] Első tétel a tartalomjegyzékben: `docs/en/README.md`
- [x] Első tétel a tartalomjegyzékben: `docs/hu/README.md`
- [x] `docs-tree-check.py` zöld volt a megírás után (36 oldal, 18 fájlpár)
- [x] Tartalom 1 — egy ciklus egy verziót termel; a hibajavító `PATCH`-et (`2.1`–`2.2`)
- [x] Tartalom 2 — cikluson kívül nincs kódmódosítás, minden éles verzióhoz tartozik ciklus
- [x] Tartalom 3 — párhuzamosság pontosan (`01`–`05` párhuzamos, `06`–`09` nem) (`4.`)
- [x] Tartalom 4 — a bugfix két esete (`5.1`–`5.3`)
- [x] Tartalom 5 — hol van kódreview és hol vannak tesztek (`VP1`, `VP2`, `09b`) (`7.`)
- [x] Tartalom 6 — a kereten kívüli szakasz (dev deploy, dev-teszt, test manager, tag, kiadás, prod) (`8.`)
- [x] Tartalom 7 — a verziózás levezetése a kidolgozott példával (`2.3`)
- [x] Tartalom 8 — mindig roll-forward, nincsenek párhuzamos verziók (`3.`)
- [x] Tartalom 9 — in-app verziózás / expand–contract, kivezetés a roadmapba (`3.1`, `3.3`)
- [x] Tartalom 10 — a feature flag szerepe (`3.2`)
- [x] Az oldalt a végrehajtás után **újraolvasni**: minden állítása igaz-e a kész keretre (skill-nevek, mezőnevek, a `VERSION` léptetésének helye) — `P9`: igazítva a `4.` (a `suspended.md` jelölő), `5.2` (`bugfix-XX/bug-report.md`, a `02`/`03a` olvassa), `5.3` (jelölő, roadmap, quick-flow név, a visszatérést a ciklusvég záró üzenete mondja ki), `6. A)` (a szinkron az `05`-re adja át a szót, nem maga futtatja), `6. B)`; a `2.2` a `P5`-ben, a `3.3` a `P6`-ban
- [x] 🔴 **A STÁTUSZ-SÁV törlése** az oldal tetejéről — `docs/hu/alespec-sdlc.md` (**a kör UTOLSÓ tétele**)
- [x] 🔴 **A STÁTUSZ-SÁV törlése** — `docs/en/alespec-sdlc.md`

---

## C. A dev-teszt kivezetése (`L16-D2`, `L16-D3`, `M1`, `M2`, `M5`)

### C.1 Skillek törlése és a `09` család

- [x] `prompts/skills-hu/09d-dev-test.md` — **törlés**
- [x] `prompts/skills-en/09d-dev-test.md` — **törlés**
- [x] `prompts/lang/hu/descriptions.json` — az `as-dev-test` kulcs törlése
- [x] `prompts/lang/en/descriptions.json` — az `as-dev-test` kulcs törlése
- [x] `prompts/skills-hu/09-review-and-merge.md` — öt skill → **négy** (`L13-D26`), „három bizonyítási pont" → kettő
- [x] `prompts/skills-en/09-review-and-merge.md` — ugyanez
- [x] `prompts/skills-hu/09a-create-pr.md` — a `(9d-dev-test)` a lépéslistából (`:28`)
- [x] `prompts/skills-en/09a-create-pr.md` — ugyanez
- [x] `prompts/skills-hu/09b-review.md` — a `(9d-dev-test)` a lépéslistából (`:29`)
- [x] `prompts/skills-en/09b-review.md` — ugyanez
- [x] `prompts/skills-hu/09c-merge.md` — a ciklus a **`VP2` + merge**-nél zárul (`L13-D8` felülírva); a `09d`-re mutató továbblépés törlése
- [x] `prompts/skills-en/09c-merge.md` — ugyanez
- [x] `prompts/lang/hu/09-merge.md` — `dev-test` ág és `⏳ verifikációra vár` kivezetése
- [x] `prompts/lang/en/09-merge.md` — ugyanez

### C.2 A többi skill és megosztott szöveg

- [x] `prompts/skills-hu/00-init-project.md` · `prompts/skills-en/00-init-project.md` — `Dev deployment command`, `dev-test` riport-fázis
- [x] `prompts/lang/hu/00-init-project.md` · `prompts/lang/en/00-init-project.md` — a `Dev deployment command` mező és a hozzá tartozó kérdés törlése, `Riport-fázisok` érték-készlete
- [x] `prompts/lang/hu/01-add-cycles.md` · `prompts/lang/en/01-add-cycles.md` — a `⏳ verifikációra vár` roadmap-állapot kivezetése (`:33`)
- [x] `prompts/skills-hu/03b-write-test-plan.md` · `prompts/skills-en/03b-write-test-plan.md` — `Fázis` oszlop: négy → **három** érték (`PH1`, `L13-D3`)
- [x] `prompts/skills-hu/06-implement.md` · `prompts/skills-en/06-implement.md` — a `:74` (c) pont `dev-test`-es post-merge ága **törlődik**, a `VP2`-es ág **marad** (`M4` külön tétel)
- [x] `prompts/skills-hu/07-validate.md` · `prompts/skills-en/07-validate.md` — `dev-test/` a zárt listából (a lezárt `list15` nyitott `J`-je — a `list16` végzi) — a `dev-test/` nem volt benne; a `J` ellenőrzése: a `post-merge/` és a `ci-code-review.md` hiányzott a zárt listából (a `report-gate-check.py` és a `09b` szerint létezhet) → felvéve
- [x] `prompts/skills-hu/08-doc-sync.md` · `prompts/skills-en/08-doc-sync.md` — a merge utáni körök környezet-receptje (`:297`) csak a `VP2`-re
- [x] `prompts/skills-hu/cycle-status.md` · `prompts/skills-en/cycle-status.md` — `VP3` sor
- [x] `prompts/shared-hu/fix-mode-implement.md` · `prompts/shared-en/fix-mode-implement.md` — `dev-test` hivatkozás
- [x] `prompts/shared-hu/conventions-change.md` · `prompts/shared-en/conventions-change.md` — `09a`–`09d` → `09a`–`09c` (`:16`)
- [x] `prompts/agents-hu/implement-fixer.md` · `prompts/agents-en/implement-fixer.md` — `dev-test` javító-szekció
- [x] `prompts/agents-{hu,en}/gemini-agent/implement-fixer/agent.json` — gemini-tükör újragenerálása (`sync-gemini-agents.py`)
- [x] `prompts/meta-improve-prompts.md` — `dev-test`, `09d`, `VP3`, „három bizonyítási pont"
- [x] A `tasks.md` `## Post-merge javítások` szekciója (`L13-D8` gépezete): `VP2`-re marad, a `dev-test`-es ága meghal (`06:74` (c), `09d:135`)

### C.3 Scriptek (`M5` — a scriptek MARADNAK, csak az águk esik ki)

- [x] `prompts/scripts/cycle-status.py` — `VP3` fázis-sor (`487–489`)
- [x] `prompts/scripts/cycle-status.py` — `ph_dev_test` UI-kulcs (`574`)
- [x] `prompts/scripts/cycle-status.py` — `dev-test` a két ciklusban (`612`, `616`) — a `P1`-ben a futás-URL joinnal együtt kiment
- [x] `prompts/scripts/cycle-status.py` — `⏳ verifikációra vár` állapot felismerése
- [x] `prompts/lang/status-keys.json` — `ph_dev_test` és a verifikációra-vár kulcs törlése
- [x] `prompts/ci/ci-run-skill.sh` — a `09d` `case` ág (ma `:318–326`) — egyszerű törlés (`L16-D21`)
- [x] `prompts/ci/ci-run-skill.sh` — egy szó a használati sorból (ma `:101`)
- [x] `prompts/ci/ci-run-review-merge.sh` — a fejléc-komment `ci-run-dev-test.sh` / `VP3` / `as-dev-test` utalásai (`:16–17`, `:37`)
- [x] `prompts/scripts/notify.py` — egy szó a `--phase` súgójában (`114`)
- [x] `prompts/scripts/report-gate-check.py` — `dev-test` fázis-érték (9 találat) — egyszerű kivezetés, a `dev-test/` nem engedélyezett gyökér-mappa (`L16-D20`)
- [x] `prompts/scripts/analyze-gate-check.py` — `dev-test` (3 találat)
- [x] `prompts/scripts/run-tests.py` — `dev-test` fázis és docstring (7 találat)
- [x] `prompts/scripts/run-tests.py` — 🔴 az **ismeretlen** `Fázis` érték FAIL (beszédes hiba), nem csendes `implement`+`validate` visszaesés (`:206`, `L16-D20`); az üres cella / `mindkettő` legacy-olvasása marad (`L13-D18`) — `exit 3` (a „tábla cella-hibás” ág: ne futtass, ne ess vissza a `test-runner`-re, a `03`-ra eszkalálj), próbával mérve
- [x] `prompts/scripts/analyze-gate-check.py` — ugyanez összhangban (a `_phase_set` ismeretlen ága)
- [x] `prompts/scripts/test-manager.py` — `PHASES` tuple (`58`) *(tárgytalan, ha a script törlődik — `D.1`)* — tárgytalan, a script törölve (`P1`)
- [x] `ci-run-skill.sh --selftest` zöld a módosítás után — telepített példányon (`claude`, `hu` + `en`, `--sdd-mode centralized --ci-agent command`), exit 0

### C.4 Dokumentáció („három bizonyítási pont" → két alespec-pont + egy kereten kívüli doboz, `L16-D3`, `L16-D32`)

> **`L16-D32`:** a dev deploy / dev-teszt **nem tűnik el** a doksikból és az ábrákról — a merge **után**, a határvonalon túl marad, „projekt CI/CD — a kereten kívül” felirattal, külső stílussal (`centralized-ci.md` `6.1` `:::ext`). Kikerül: az `/as-dev-test` skill-sor, a `Dev deployment command` mező-leírása, a `VP3` név.

- [x] `README.md` · `README-HU.md`
- [x] `docs/hu/full-flow.md` · `docs/en/full-flow.md` (a `9d` doboz és a `VP3` pont → kereten kívüli doboz; a „ciklus akkor kész…” mondat → `VP2` + merge)
- [x] `docs/hu/process-diagram.md` · `docs/en/process-diagram.md` (ábra: a `09d` doboz → kereten kívüli „dev deploy + dev-teszt — projekt CI/CD” doboz a merge után)
- [x] `docs/hu/quick-start.md` · `docs/en/quick-start.md`
- [x] `docs/hu/skills-and-agents.md` · `docs/en/skills-and-agents.md` (a `09` család négy skill)
- [x] `docs/hu/cycle-artifacts.md` · `docs/en/cycle-artifacts.md` (`dev-test/` mappa ki)
- [x] `docs/hu/conventions.md` · `docs/en/conventions.md` (`Dev deployment command`, `Riport-fázisok`)
- [x] `docs/hu/installation.md` · `docs/en/installation.md`
- [x] `docs/hu/centralized-ci.md` · `docs/en/centralized-ci.md` — a `dev-test`-re mutató mondatok és ábra-dobozok
- [x] `ale-spec-directory-structure.md` (8 találat)

---

## D. A test manager kivezetése (`L16-D17`)

### D.1 Kész és hátralévő

> **`L16-D32`:** a doksikban és az ábrákon a test manager **megmarad** kereten kívüli, projekt CI/CD lépésként; csak a mező- és a script-leírás megy ki.

- [x] `docs/hu/centralized-ci.md` · `docs/en/centralized-ci.md` — `6.1` említés-szintű szakasz (TestDino a pipeline-ban, cikluson kívül; Node ≥ 22.12; `exit 0`-hamis-zöld)
- [x] `prompts/ci/ci-run-review-merge.sh` — a `test-manager.py` **hiánya** nem hiba (`[ -f … ]` őr, `:658`)
- [x] `fixtures/testdino-smoke/` — nincs a repóban (`Q10`)
- [x] `prompts/scripts/test-manager.py` — **törlés** (68 találat)
- [x] `prompts/ci/ci-run-review-merge.sh` — a `test-manager.py` hívások eltávolítása (`:658–`, `:712`), a `3.1` env-tábla „test manager token" sora
- [x] `prompts/lang/hu/00-init-project.md` · `prompts/lang/en/00-init-project.md` — a **hat** test-manager mező + a `TM3` kérdés (17 + 17)
- [x] `prompts/skills-hu/00-init-project.md` · `prompts/skills-en/00-init-project.md` (3 + 3)
- [x] `prompts/skills-hu/06-implement.md` · `prompts/skills-en/06-implement.md` (4 + 4)
- [x] `prompts/skills-hu/07-validate.md` · `prompts/skills-en/07-validate.md`
- [x] `prompts/skills-hu/09-review-and-merge.md` · `prompts/skills-en/09-review-and-merge.md` (6 + 6)
- [x] `prompts/skills-hu/09c-merge.md` · `prompts/skills-en/09c-merge.md` (3 + 3)
- [x] `prompts/skills-hu/run-tests.md` · `prompts/skills-en/run-tests.md`
- [x] `prompts/skills-hu/cycle-status.md` · `prompts/skills-en/cycle-status.md`
- [x] `prompts/lang/hu/09-merge.md` · `prompts/lang/en/09-merge.md`
- [x] `prompts/scripts/cycle-status.py` — `test_manager_run_url` join (6 találat)
- [x] `prompts/scripts/notify.py` — test-manager hivatkozás (2)
- [x] `prompts/scripts/run-tests.py` — test-manager hivatkozás — mérve (`P1`): nem volt benne találat
- [x] `prompts/lang/status-keys.json` — test-manager kulcsok
- [x] `prompts/meta-improve-prompts.md`
- [x] `docs/hu/conventions.md` · `docs/en/conventions.md` — a hat mező leírása ki; helyette egy mondat: a teszt-menedzsment a projekt CI-jében él → `centralized-ci.md` `6.1`
- [x] `docs/hu/skills-and-agents.md` · `docs/en/skills-and-agents.md` — a feltöltést állító mondatok → kereten kívüli említés — a `/as-dev-test` sorából kivéve; a sor a `P3`-ban kiment
- [x] `README.md` · `README-HU.md` — ugyanez; az ábrákon a test manager külső doboz marad
- [x] `ale-spec-directory-structure.md` — a `test-manager.py` sora
- [x] Példafájl a GitHub-flow anyaghoz: a teszt-menedzsment integráció a projekt CI-jében, **az alespec cikluson kívül** — `prompts/ci/pipelines/github-test-management.example.yml` (nem települ), a `centralized-ci.md` `6.1` linkeli
- [x] `docs/{hu,en}/centralized-ci.md` `6.1` — az átmeneti-állapot sáv törlése a kör lezárásakor (`P9`; a `P1` a mostani állapotra igazította) — törölve (`P9`)
- [x] Ellenőrzés: `grep -rniE "test.manager|testdino|TEST_MANAGER"` a **`prompts/`** alatt már csak a múltat rögzítő `improve-list*` fájlokban ad találatot; a **doksikban** minden találat kereten kívüli említés (`L16-D32`) — egyik sem állít alespec-képességet — *(`P9`; a `P1` után mérve: a `prompts/` alatt ezen kívül csak a `09d` (a `P2` törli), a meta-prompt `09d`-sora (`P2`), a `lang/*/00` kereten-kívüli megjegyzése és a példafájl)* — `P9`, mérve: a `prompts/` alatt az `improve-list*` fájlokon kívül csak kereten-kívüli említés maradt (a `lang/*/00` megjegyzése, a `prompts/ci/pipelines/github-test-management.example.yml` példafájl, a meta-prompt `list16` kör-bekezdése); a doksikban minden találat kereten kívüli (`L16-D32`)

---

## E. A termék verziózása (`L16-D4`–`L16-D7`, `L16-D11`)

- [x] `VERSION` fájl a telepített projekt gyökerében, egy sor semver (`L16-D6`) — a `00-init-project` hozza létre, mindkét nyelvi skillben; a kezdőértéket **megkérdezi**, alapérték `0.0.0`, meglévő terméknél a mostani verzió, semver-ellenőrzéssel (`L16-D24`)
- [x] 🆕 `prompts/scripts/version-bump.py <ciklus-mappa> [--dry-run]` (`L16-D25`): `main` `VERSION` → lépés-típus (`major` mező / `bugfix-for` név / `MINOR`) → írás → `Version sync command` → bukásnál visszaállítás; exit `0`/`1`/`2`; a telepítő másolja; a meta-prompt script-táblája és az `ale-spec-directory-structure.md` felveszi — + `--restore` és `version-bump.json` nyom a ciklus mappájában (a visszaállításhoz és a No-VCS őrhöz); a telepítő globbal másolja
- [x] A `09`, a `09c` és a `ci-run-review-merge.sh` a léptetést **egy `version-bump.py` hívással** végzi (nem prózában)
- [x] `conventions.md` sablon: új, **opcionális** `Version sync command` mező (`—` = nincs natív fájl) — `lang/{hu,en}/00-init-project.md` — új `## Verziózás` szekció (`<sec:cv_versioning>`), a mező `<field:f_version_sync_command>` (`Verzió-szinkron parancs` / `Version sync command`), `{version}` helyőrző + `AS_VERSION` env
- [x] A `00` kérdése a `Version sync command`-ra, platform-példákkal (Maven, npm, .NET, Gradle)
- [x] `status-keys.json` — a `Version sync command` kulcs
- [x] `09` (PR nélkül): a `main` behozása után, a `VP2` **előtt** `VERSION` léptetés + szinkron-parancs (`L16-D7`) — `skills-{hu,en}/09-review-and-merge.md`, `lang/{hu,en}/09-merge.md`
- [x] `09c` (PR-rel): ugyanez — `skills-{hu,en}/09c-merge.md`
- [x] `ci-run-review-merge.sh`: a `CE4` (egyesítés) után, a `CE5` előtt ugyanez (a `09c` lépés-sorrendjének duplikációja, `CE11`)
- [x] A léptetés a merge-commit része (`PE1`)
- [x] `MINOR` +1, a `PATCH` nullázódik — normál ciklus (`L16-D5`)
- [x] `PATCH` +1 — hibajavító ciklus, a `cycle-NN_bugfix-for-MM_<slug>` név felismerése (`L16-D11`)
- [x] `L16-D28`: quick-flow hibajavító ciklus neve `cycle-NN_quick-flow_bugfix-for-MM_<slug>` — a `quick-flow.md` névképzése (QF22) és az `as-report-bug` ismeri; a `version-bump.py` a `bugfix-for-\d+`-et bárhol keresi — *(`P5`: a `version-bump.py` oldala kész és mérve — `bugfix-for-\d+` a név bármely részén; a névképzés a `quick-flow`-ban és az `as-report-bug`-ban a `P7`-ben)* — *(`P7`: a quick-flow `QF22` sora és az `as-report-bug` 2. ága ismeri)*
- [x] A lépés **mindig a `main` aktuális `VERSION`-jéből** indul (a kidolgozott példa 1. pontja)
- [x] `MAJOR` váltás (`L16-D23`): `plan.md` fejléc-mező `Verzió-lépés: major` (új `<field:…>` kulcs a `status-keys.json`-ba) — a `03a` írja; a `02` a `plan-input-from-prev.md`-n (IP1) adja át, ha a user ott mondja ki; a merge-lépés olvassa → `MAJOR` +1, `MINOR`/`PATCH` nullázódik
- [x] `L16-D23`: a `02` és a `03a` **kötelezően rákérdez** a négy jel bármelyikénél (szerződés-elem kivezetése · kompatibilitási verzió kivezető ciklusa · szerződés-változás régi verzió nélkül · destruktív séma-migráció), javaslattal és indokkal — új közös blokk: `shared-{hu,en}/version-major.md`
- [x] `L16-D23` / `7/o`: a quick-flow `spec-plan.md`-je ugyanezt a mezőt kapja; a merge-lépés `plan.md` hiányában a `spec-plan.md`-t olvassa — **méret-korlát: ≤ 445 sor a telepített `as-quick-flow` mindkét nyelven (7/q)**
- [x] `L16-D23`: `docs/{hu,en}/alespec-sdlc.md` `2.2` — a `MAJOR` sora (ma: „ember, üzleti döntés”) → „a keret javasolja, a user jóváhagyja”, a jelek táblájával
- [x] Bukó szinkron-parancs (`L16-D22`): STOP a kimenettel, a `VERSION` és a szinkron által módosított fájlok visszaállítása; `VP2` és merge nem fut; CI-ben a `CE-FAIL` ág
- [x] `L16-D22`: a promptban kimondva, hogy a cél a **`main`** `VERSION`-jéből számolódik, nem a munkafáéból (újrafuttatáskor nem léptet kétszer)
- [x] No-VCS (`L16-D27`): a `09` `n/a` ága és a quick-flow No-VCS zárása a roadmap-lezárás előtt futtatja a `version-bump.py`-t; a helyi `VERSION`-ből lép, a ciklus mappájába írt nyom véd a kettős léptetés ellen; a script `--no-vcs` ága (vagy a `conventions.md` flagjéből felderítve)
- [x] `cycle-status.py` (`L16-D26`): új „Verzió” fejléc-sor — futó ciklusnál várható (`version-bump.py --dry-run`), lezárt ciklusnál a záró commit `VERSION`-je; No-VCS / nincs `VERSION` → a sor elmarad; új UI-kulcs a `status-keys.json`-ba; `skills-{hu,en}/cycle-status.md` leírása
- [x] Docs: `docs/{hu,en}/conventions.md` (új mező), `cycle-artifacts.md` (`VERSION`), `full-flow.md` (a `09`/`09c` lépése), `ale-spec-directory-structure.md`

---

## F. Törő változás és ideiglenes szerkezetek (`L16-D8`, `L16-D9`)

- [x] Az elv leírva az `alespec-sdlc.md`-ben (roll-forward, in-app verziózás, feature flag, kivezetés)
- [x] `02-write-spec` (hu/en): ha a ciklus törő interfész-változást hoz, a spec rögzítse a **kompatibilitási verziót** (a régi szolgáltatás megmarad)
- [x] `02-write-spec` (hu/en): ha a ciklus bugfixet is szállít egy még nem élesíthető funkció mellett, a spec rögzítse a **feature flag** döntését
- [x] `02-write-spec` (hu/en): a **kivezetési kritérium** rögzítése (pl. „a v30 forgalma 30 napig nulla")
- [x] `L16-D29`: spec új szekció `Ideiglenes szerkezetek` (`TMP-NN` · típus · mit · kivezetési kritérium · határidő — flagnél kötelező; üresen `nincs`) — `02` + `quality-check-spec` + `lang/*/02` sablon + `status-keys.json` — a „nincs” jelölő értéke `nincs ideiglenes szerkezet` / `no temporary structure` (a puszta `nincs` a paritás-kapuban minden `nincs` szóval ütközött)
- [x] `L16-D29`: roadmap új tábla `## Kivezetési tételek` (`TMP-NN` · létrehozta · mit · kritérium · határidő · kivezető ciklus) — `lang/{hu,en}/01-add-cycles.md` `roadmap-struktura` + `status-keys.json`
- [x] `L16-D29`: a `02` a spec lezárásakor ugyanabban a commitban felveszi a sort a roadmap-táblába
- [x] `L16-D29`: a `01` a kivezető ciklus nélküli sorokat ciklusként ajánlja; beütemezéskor kitölti a cellát; lezáráskor `✅`
- [x] `03b-write-test-plan` / DoD: **minden élő in-app verzióra kötelező teszt** (`7/l`)
- [x] `L16-D30`: `analyze-gate-check.py` új check — a szekció létezik (üresen `nincs`), `TMP-NN` ↔ roadmap-sor kétirányú join, flagnél dátum, hézagmentes számozás; a `02` lezáró kapuja és az `05` futtatja — `TMP1`–`TMP5`, új `--temp-only` mód a `02`-nek (a `--paths-only`-t a quick-flow is használja, oda nem tartozik), a teljes módban is fut; próbával mérve hu és telepített en kulcsokkal
- [x] `L16-D30`: a „bevezetett, de nem deklarált” eset — `quality-check-spec` pont + az `analyzer` szemantikai köre (`agents-{hu,en}/analyzer.md` + gemini tükör) — + a spec új szekciója bekerült az `s1` analyzer-szeletbe
- [x] `quality-check-spec.md:41–42` kivezetési szabálya összhangban az új tétellel
- [x] Docs: `docs/{hu,en}/full-flow.md`, `conventions.md` vagy `quality-gates.md` — a kötelező specpont leírása — `alespec-sdlc.md` `3.3` („Hogyan”), `cycle-artifacts.md` (`spec.md` sor)

---

## G. Új képességek (`L16-D10`, `L16-D11`, `L16-D12`, `L16-D16`)

### G.1 `as-report-bug` (`5.1`)

- [x] `prompts/skills-hu/report-bug.md` · `prompts/skills-en/report-bug.md` — **nem fázis** (az `as-brainstorm` mintájára): státuszt nem vált, kódot nem ír
- [x] Bemenet: szabad szöveg, Jira-jegy, log, képernyőkép, **`found-in`** kiadás (nem `from`)
- [x] Gyűjtés: várt vs. tapasztalt viselkedés, reprodukálhatóság, repró-lépések, érintett kiadás, hibaanyag-fájlok, **reprodukáló teszt** (→ a javítás `[RED]`-je, `RED1`)
- [x] Hiányzó adatokra rákérdez, **egyesével** (3. elv)
- [x] Irányítás: a futó ciklus fázisa alapján **ajánl** (`02`–`04` → a futó ciklus része; `05`–`09` → külön hibajavító ciklus), a felhasználó bármelyiket választhatja
- [x] Ág 1: `specs/cycle-NN-<name>/bugfix-XX/` almappa (az `analyze/` mintája, `AD1`), **státusz-mezővel** (`Rögzítve` → `Bedolgozva (cycle-NN, <fázis>)`)
- [x] Ág 2: git-felfüggesztés — commit a futó ágra (`PE1`) → új ág a `main`-ről: `feature/cycle-NN_bugfix-for-MM_<slug>` (`BQ2` friss szám) → átváltás → a ciklusvég után visszaváltás, és közli, hogy az `as-synchronize-cycle` következik — a mappában `bugfix-01/` (a `Felfüggesztett ciklus` mezővel), roadmap-bejegyzés a `01`/quick-flow sablonjával; a visszaváltást a `09`/`09c` záró lépése mondja ki
- [x] `lang/{hu,en}/descriptions.json` — `as-report-bug` leírás

### G.2 `as-synchronize-cycle` (`5.2`)

- [x] `prompts/skills-hu/synchronize-cycle.md` · `prompts/skills-en/synchronize-cycle.md` — egy belépő, két ág
- [x] Ág A: a friss `main` behozása a `BR1` szerint (rebase, ha nincs pusholva; **merge**, ha PR van nyitva) → `05-analyze` → **megáll**: `PASS` → folytatás; `FAIL` → `03`/`04` (szükség esetén `02`) — az `05`-öt nem maga futtatja (`PE1`, 5.2 „Amit NEM csinál”), hanem kötelező következő lépésként átadja; kimaradását a `09` `f_validated_base` kereszt-ellenőrzése jelzi
- [x] Ág A: a referenciapont a **`main`**, nem a bugfix-ág: `git diff $(git merge-base HEAD main) main --name-only`
- [x] Ág B: a be nem dolgozott `bugfix-XX/` mappák beolvasása → meddig jutott a ciklus → fázisonként átadja a szót → státusz `Bedolgozva`
- [x] Nem ír felül jóváhagyott artefaktumot (`L16-D12`/1); **nem futtat fázist** maga (`L16-D12`/2, `PE1`)
- [x] `lang/{hu,en}/descriptions.json` — `as-synchronize-cycle` leírás

### G.3 Beépítés a meglévő láncba

- [x] `03a-write-code-plan` (hu/en): a `bugfix-XX/` mappák **bemenetként** olvasása (több is lehet) — közös blokk: `shared-{hu,en}/bugfix-input.md` (a `02` és a `03a` beemeli)
- [x] `02-write-spec` (hu/en): a `bugfix-XX/` mappák figyelembevétele (ha a ciklus még a `02`-ben van)
- [x] `prompts/shared-hu/parallel-cycles.md` · `prompts/shared-en/parallel-cycles.md` — a `PW1` pontosítása: **a sávot az aktív munka foglalja**; a felfüggesztés feltételei (`PE1` commit + kötelező `as-synchronize-cycle` visszatéréskor) (`L16-D16`)
- [x] `06-implement` (hu/en) belépő kapuja: hivatkozás a pontosított `PW1`/`PW2`-re
- [x] A hibajavító ciklus neve **nulla script-módosítással** megy (`QF22`-minta) — ellenőrizni a `cycle-status.py:70/:199/:210` és a `tc8-gate-check.py:63/:433` regexeivel egy `cycle-34_bugfix-for-32_login-500` mappán (`M8`) — mérve (`P7`): `cycle-status.py` sorrend és számkinyerés, `tc8-gate-check.py` `cycle-(\d+)`, a `version-bump.py` PATCH-e a quick-flow + bugfix néven is
- [x] ⚠ A roadmap-lezárás felismerése (`cycle-status.py:207`, `cycle[-\s]*0*{num}\b` a **címsorokon**): egy hibajavító ciklus címsora ne írja ki az érintett ciklust `cycle-NN` alakban (pl. `## Cycle 34 — cycle-32 javítása ✅` a 32-est is lezártnak mutatná) — a `01`/`as-report-bug` címsor-sablonja `bugfix for 32` alakot használjon, vagy a regex szigorodjon; próbával ellenőrizni — a címsor-szabály (`(bugfix for MM)`, soha `cycle-MM`) az `as-report-bug`-ban és a `01`-ben; próbával mérve: a `## Cycle 34 — … (bugfix for 32) ✅` a 34-est lezárja, a 32-est nem; a regex nem változott
- [x] `L16-D31`: az `as-report-bug` felfüggesztéskor commitolt jelölőt tesz a futó ciklus mappájába; az `as-synchronize-cycle` commitolva törli
- [x] `L16-D31`: `shared-{hu,en}/context-check.md` — ha a jelölő áll → STOP, `/as-synchronize-cycle` — kivétel: az `as-synchronize-cycle` és az `as-cycle-status`
- [x] `L16-D31`: `cycle-status.py` — „felfüggesztve” állapot + a `bugfix-XX/` almappák státusza (új UI-kulcsok a `status-keys.json`-ba)

### G.4 Telepítés, tükrök, doksi

- [x] `install.sh` · `install.ps1` · `prompts/scripts/install-helper.py` — az új skillek települnek (ellenőrizni, hogy glob vagy explicit lista) — glob (`skills_src.glob("*.md")`, a scriptekre is); `claude` hu + en telepítve, a két új skill megvan
- [x] `sync-gemini-agents.py --check` zöld
- [x] `docs/hu/skills-and-agents.md` · `docs/en/skills-and-agents.md` — az új skillek
- [x] `docs/hu/full-flow.md` · `docs/en/full-flow.md` — a hibajavítás útja
- [x] `README.md` · `README-HU.md` — skill-lista
- [x] `docs/{hu,en}/cycle-artifacts.md` — a `bugfix-XX/` almappa
- [x] `ale-spec-directory-structure.md` — az új skillek és a `bugfix-XX/`

---

## H. Koordináció, bizonyíték, lezárás (`L16-D13`, `L16-D14`, `8.`, `Q4`)

- [x] `prompts/meta-improve-prompts.md` — a `list15` állapot-bekezdése: „TERVE KÉSZ, a kör FUT” → **LEZÁRVA** (a nyitott csomagjai nem futnak le; a `list16` felülírhatja)
- [x] `prompts/improve-list13.md` fejléce: egysoros felülírás-jelölő a `list16`-ra (a múlt többi része érintetlen)
- [x] ~~`prompts/improve-list15.md` fejléce: egysoros felülírás-jelölő~~ — **elmarad** (2026-09-30): a `list15` lezárt múlt, a fájljához nem nyúlunk (`L16-D13` mód., `8.`)
- [x] ~~A `list15` `09d`-re vonatkozó ágait ne dolgozd ki~~ — tárgytalan: a `list15` lezárult, a `09d`-ágai nem íródtak meg (`8.`)
- [x] A `list15` két nyitott tétele a `list16` nevén: `K` (a `09c` a merge-nél zárul) és `J` (`dev-test/` a `07` zárt listájából) — a `P2`-ben (`6.2`) — kész a `P2`-ben (`09c`: a ciklus a `VP2` + merge-nél zárul; `07`: a zárt lista + a `run-tests.py` docstring)
- [x] `prompts/improve-list14.md` — csak a múltat rögzíti, **nem írjuk át** (a `VP3` találatok maradnak) — mérve: a fájl a körben érintetlen (`git diff` üres)
- [x] `L16-D19`: `commit` (HEAD SHA) + `dirty` mező a `run-tests.py` `results.json`-jében (ma: `started_at · cycle · table_source · results · suggestions`); No-VCS → `null`; az `--append` mód eltérő `commit`/`dirty` esetén `exit 2` — `dirty` csak követett fájlokra (`--untracked-files=no`, a Felhasználó döntése a `P4`-ben, az `L16-D19`-be beírva); próbával mérve (azonos állapot → átmegy, módosított követett fájl → `exit 2`, No-VCS → `null`)
- [x] `L16-D19`: a `run-tests.py` docstring és a `docs/{hu,en}/cycle-artifacts.md` (a `results.json` mezői) — + a meta-prompt script-sora
- [x] `L16-D14` — törő változás: `docs/{hu,en}/installation.md` frissítési útmutató (újratelepítés + a `conventions.md` kézi igazítása: `Dev deployment command` és a hat test-manager mező törlése, `Version sync command` felvétele, `VERSION` létrehozása) — `P9`: rövid, experimental-szintű útmutató mindkét nyelven (a három `conventions.md`-igazítás + a futó ciklusok két artefaktum-hatása)
- [x] ~~`Q5` szerint a legacy `dev-test` adat kezelése a kapukban~~ — tárgytalan, `L16-D20` (nincs legacy-kezelés)
- [x] 🧹 `prompts/scripts/tmp/` (`P0`: `git rm -r`, 3 fájl — a törlés stage-elve, nem commitolva) — egy korábbi session scratchpadje **commitolva van** a repóban (`claude-1000/…/proberepo/…/results.json`) — törlendő, és a `dev-test` grep-találatai közé is bekerül
- [x] Kötelező kapuk: `lang-parity-check.py` (default + `--strict`)
- [x] Kötelező kapuk: `docs-tree-check.py`
- [x] Kötelező kapuk: `sync-gemini-agents.py --check`
- [x] Kötelező kapuk: telepítés-próba öt platformra, mindkét nyelven — `claude` · `codex` · `antigravity` · `cursor` · `copilot` × `hu` · `en`: mind exit 0, feloldatlan jelölő 0, az új skillek megvannak, `as-dev-test`/`test-manager.py` nincs; `as-quick-flow` 443 / 445 sor
- [x] Záró grep: `dev-test|09d|VP3|Dev deployment` a **`prompts/`** alatt csak a múltat rögzítő `improve-list*` fájlokban marad; a **doksikban** a `dev-test` csak kereten kívüli említésként / külső ábra-dobozként (`L16-D32`), `09d` / `VP3` / `/as-dev-test` / `Dev deployment command` sehol — `P9`, mérve: a `prompts/` alatt az `improve-list*`-en kívül csak a kereten kívüli példafájl (`dev-test` job-név) és a meta-prompt kör-történeti bekezdései; a doksikban a `dev-teszt` mindenhol kereten kívüli említés, a `Dev deployment` név csak az `installation.md` frissítési útmutatójában áll (törlendő mezőként, az `L16-D14` kéri); `09d` / `VP3` / `/as-dev-test` a doksikban sehol
- [x] Az `alespec-sdlc.md` STÁTUSZ-SÁVJÁNAK törlése (lásd `B`) — **utolsó lépés**
- [x] A forrásdokumentum állapota: **VÉGREHAJTVA**, napló-sor dátummal

---

## I. CI/CD dokumentáció — konkrét futtatási példák (a Felhasználó kérése, 2026-09-30)

> **A hiány:** a `docs/{hu,en}/centralized-ci.md` ma csak a `ci-run-review-merge.sh` szignatúráját
> (`3.1`) és a pipeline négy lépésének *vázlatát* (`6.`) mutatja, futtatható parancs nincs benne.
> A `6.` a mintákat még `🚧 under development`-ként jelöli.
> **Előzmény:** a pipeline-minták a lezárt `list15` `C` csomagjához tartoztak, ami nem készült el. A példák
> íródjanak **a `list16` utáni állapotra**, tehát `test-manager.py` és `as-dev-test` nélkül.

Minden példa külön kódblokkban (` ``` `), mindkét nyelven, azonos sorrendben:

- [x] **Telepítés a CI-ben:** `install.sh … --path . --force --sdd-mode centralized --ci-agent <név>` teljes flag-készlettel (`--platform`, `--prompt-lang`, `--project-lang`)
- [x] **A fő belépő, alapeset:** a kötelező `AS_*` env varok (`AS_BASE_REF`, `AS_HEAD_REF`, `AS_HEAD_SHA`, `GH_TOKEN`, az ágens kulcsa) exportálása + `bash .ci/ci-run-review-merge.sh`
- [x] **Explicit ciklussal:** `bash .ci/ci-run-review-merge.sh --cycle specs/cycle-NN-<név>`
- [x] **Száraz futás:** `--dry-run`, és mit ír ki
- [x] **Sonarral:** `AS_SONAR_SCAN_CMD` + `SONAR_TOKEN` beállítása
- [x] **Időkorlátok felülbírálása:** `AS_REVIEW_TIMEOUT`, `AS_MERGE_WAIT`; CI-szerző: `AS_CI_GIT_NAME` / `AS_CI_GIT_EMAIL`
- [x] **Azure DevOps változat:** `AS_PROVIDER=azure`, `AS_PR_ID`, `SYSTEM_ACCESSTOKEN` (az `under development` jelöléssel)
- [x] **Pipa kézzel / `always()` ág:** `.ci/ci-status.sh failure --only-if-missing`, `.ci/ci-status.sh --query --sha <sha>`
- [x] **Egy skill futtatása önállóan:** `bash .ci/ci-run-skill.sh as-review [<ciklus-út>]`, `--resolve-cycle`, `--selftest`
- [x] **Teljes GitHub Actions job** (`.github/workflows/…yml`): checkout (`fetch-depth: 0`, `ref: head.ref`), alespec klón, telepítés, fő belépő, `if: always()` pipa-lépés, konkurencia-kulcs
- [x] **Teljes Azure Pipelines job** (`azure-pipelines.yml`) ugyanezzel a szerkezettel
- [x] **Lokális próba CI nélkül:** hogyan futtatható a belépő a fejlesztő gépén hibakereséshez (env varok kézzel, `--dry-run`)
- [x] **Kilépő kódok kezelése a pipeline-ban:** `0` / `1` / `2` értelmezése egy rövid shell-példán
- [x] **A verzió-léptetés a CI-ben** (`E` után): hol lép a `VERSION`, és mit kell a pipeline-nak tennie a `Version sync command`-hoz (eszköz a runneren)
- [x] A példák **valódi futtatással ellenőrizve** (legalább a `--dry-run` és a `--selftest` ág), nem csak szemre — központosított próbaprojekten (`claude`, `--ci-agent command`, bare `origin`): `--dry-run` zöld + hiányzó tokennel `exit 2`, `--cycle`, `--selftest` (`exit 0`), `--resolve-cycle`; a YAML-blokkok betöltve, a bash-blokkok `bash -n`-nel; a szolgáltatói API-hívások éles PR nélkül nem futtathatók. Közben talált és javított hiba: a `ci-run-skill.sh` a `CI agent command: —` („nincs felülbírálás”) értéket parancsnak vette
- [x] A `6.` szakasz `🚧` jelölésének frissítése, ha a minták elkészültek — a GitHub Actions minta kész, az Azure 🚧 marad (a `CE8` ott nem készült el)

---

## J. Tudatosan NEM csináljuk — nehogy valaki megcsinálja

> Itt az `[x]` azt jelenti, hogy a **döntés** lezárt, nem azt, hogy valami elkészült.

- [x] `as-release` segédparancs, kiadási jegyzet generálása (`L16-D1`)
- [x] Kiadhatósági kapu-script, `devtest/cycle-NN` git tag (`4.`)
- [x] A `09d` átalakítása cikluson kívüli segédparanccsá (`L16-D2`)
- [x] A verzió **számítása** hatásdeklarációkból (`L16-D4`) — mechanikus léptetés helyette
- [x] A keret nem ír natív verzió-fájlba (`pom.xml`, `package.json`, `.csproj`) — csak a `Version sync command` (`L16-D6`)
- [x] Karbantartó ág / `hotfix/0.30.1` a tagről (`L16-D8`)
- [x] Tizedes ciklusszám (`cycle-32.1`) (`L16-D11`, `M8`)
- [x] Fájl-metszet kapu az `as-synchronize-cycle`-ben (`L16-D15`) — visszatérhető, ha egy éles szinkron megmutatja, hogy az `05` túl drága
- [x] Autonóm, végigfutó szinkron-skill; a spec→plan→task újraírása szinkronkor (`L16-D12`)
- [x] `PW1` alóli kivétel párhuzamos quick-flow bugfixre (`L16-D16`) — nem véglegesen elvetve
- [x] A `list13` / `list15` múltjának átírása (`L16-D13`) — a `list13` csak a fejléc-jelölőt kapja, a `list15` azt sem (2026-09-30)
- [x] A keret **saját** verziózása (`VERSION`, `CHANGELOG.md`, `alespec-manifest.json` a keretnek) — `9.` függelék, **külön kör**
