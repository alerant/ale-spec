# `list28` — Fekete doboz pluginok a validate három pontján, külön plugin-telepítővel; a Sonar az első gyári plugin: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list28.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list28` (a `main` `748461e`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítése, sorszám (`next-number` → 28, fő sorszám), ág `improve-list28`
- [x] a brainstorm (`improvements/brainstorm/12-sonar-remote-k8s-szerver.md`) tényei újramérve a `main` `748461e`-n
- [x] a lista és a `-tasks.md`, a Dokumentáció (9.) és a Tesztelés (6.1) szakasszal
- [x] felvételi commit (`docs: improve-list28 — felvétel`)

## B. Specifikáció

- [x] `Q1` — a válasz szerkezete (2026-11-26: `status`, `message`, `items[{id, text}]`, `reports[]` — `L28-D5`)
- [x] `Q2` — a takarítás (2026-11-26: (a), `action: teardown`, config `teardown: [after_validate]`, nincs `cycle_close` — `L28-D1`)
- [x] `Q3` — a sorrend (2026-11-26: `priority`, alap 10, névsor; a takarításnak is — `L28-D2`)
- [x] `Q4` — konténer-futtató nélkül (2026-11-26: a plugin belügye; a Sonar két plugin: `sonar-local`, `sonar-remote` — `L28-D13`)
- [x] `Q5` — a `remote` gyengeségei (2026-11-26: (b) csak az alap-scan; a többi a következő körre — `L28-D13`)
- [x] `Q6` — a régi projektek (2026-11-26: nincs átvezetés — `L28-D8`)
- [x] `Q7` — a gyári pluginok (2026-11-26: (b) `sonar-local`, `sonar-remote`, `command`, `semgrep` — `L28-D10`; a gyári pluginok száma végül nyolc)
- [x] `Q8` — a config-fájl formátuma (2026-11-26: (a) `config.json` — `L28-D7`)
- [x] `Q9` — egy kör vagy kettő (2026-11-26: (a) egy kör; ágensfuttatásos teszt nincs — 6.1)
- [x] `Q10` — a gép és a központi CI (2026-11-26: (a), a plugin belügye — `L28-D13`)
- [x] `Q11` — a config és a kód kapcsolata (2026-11-26: (a) `"plugin": "<név>"` — `L28-D1`)
- [x] `Q12` — a `plugin.json` tartalma (2026-11-26: (a) kicsi adatlap, rögzített `run.py` / `setup_plugin.md` — `L28-D15`)
- [x] `Q13` — az `mcp` / `agent` belépési pontja (2026-11-26: (a) `mcp.json`, `agent.md` — `L28-D15`)
- [x] `Q14` — a plugin saját beállítása (2026-11-26: (a) `plugin_settings` — `L28-D7`)
- [x] `Q15` — a plugin nyelve (2026-11-26: minden angol, nincs `lang/` — `L28-D15`)
- [x] `Q16` — a beállítás próbája (2026-11-26: (a) `action: check` — `L28-D4`)
- [x] `Q17` — az `mcp` belépési pontja egy kész szerverhez (2026-11-26: (a) `mcp.json` + `mcp.md` — `L28-D15`)
- [x] `Q18` — az `mcp` egyetlen gyári plugin (2026-11-26: (a) alapból, példány nélkül — `L28-D10`, `D15`; az `--as`-t a `Q20` felülírta)
- [x] `Q19` — az `agent` egyetlen gyári plugin (2026-11-26: (a) — `L28-D10`, `D11`, `D15`)
- [x] `Q20` — kód és példány (2026-11-26: `install-plugin` = kód; `/as-project-setup` = példány — `L28-D9`)
- [x] `Q21` — a plugin létrehozása (2026-11-26: csak az ale-spec repóban, `/asdev-create-plugin` — `L28-D11`)
- [x] `Q22` — az `/asdev-create-plugin` és a körök (2026-11-26: (a) kör-felvétel plugin-szabásra — `L28-D11`)
- [x] `Q23` — az `agent` példány modellje (2026-11-26: három előre telepített alágens, `subagent: low|medium|high` — `L28-D15`)
- [x] `Q24` — az `after` és a kimenet (2026-11-26: a fázis zárásakor, minden kimeneten; a plugin a ciklus fájljaiból olvas — `L28-D1`)
- [x] `Q25` — a beépített értesítés és Jira kivezetése (2026-11-26: (a) most, a 09-es `after` pontokkal — `L28-D16`)
- [x] `Q26` — az `install-plugin` kezelése (2026-11-26: angol, interaktív, `--list`, `--help` — `L28-D17`)
- [x] `Q27` — a titok neve (2026-11-26: `<PÉLDÁNY>_<NN>_<NÉV>` — `L28-D7`)
- [x] `Q28` — a dokumentáció: README-k, `plugins.md` (2026-11-26: öt fejezet; a Sonar-sor törölve — 9.)
- [x] `Q29` — vegyes típusok egy ponton (2026-11-26: (a) szakaszos futás, `--resume` — `L28-D2`)
- [x] `Q30` — modell nélküli futás (2026-11-26: (a) `SKIPPED`, `--no-model` — `L28-D2`)
- [x] `Q31` — plugin-frissítés és régi config (2026-11-26: (a) alapérték olvasáskor — `L28-D7`)
- [x] `Q32` — a példánynév (2026-11-26: `<NN>-<név>`, a sorszám a titoknévé is — `L28-D7`)
- [x] `Q33` — az önteszt és a gép (2026-11-26: (a) csak a szerződést méri — `L28-D12`)
- [x] `Q34` — CI-előellenőrzés (2026-11-26: (a) `--preflight` — `L28-D2`)
- [x] `Q35` — az `agent` alágens és a parancsok (2026-11-26: (a) csak olvas; a futtató ír elő — `L28-D15`)
- [x] `Q36` — a 09-es `after` pontok `FAIL_*`-ja (2026-11-26: csak figyelmeztetés — `L28-D6`)
- [x] `Q37` — az `after_merge` a CI-ben (2026-11-26: csak a shell — `L28-D2`; hibás alap, a `Q41` felülírta)
- [x] `Q38` — az `out_dir` (2026-11-26: a pont rögzített, relatív mappája — `L28-D4`)
- [x] `Q39` — a pont-futtató neve (2026-11-26: `plugin-run.py` — `L28-D2`)
- [x] `Q40` — az `/as-project-setup` argumentuma (2026-11-26: `plugins` / `<példány>`, szabad szöveggel — `L28-D9`)
- [x] `Q41` — az `after_merge` jelentése a CI-ben (2026-11-26: a PR körének zárása; ábra a `plugins.md`-be — `L28-D2`)
- [x] `Q42` — az `after_merge_deploy_test` mappája (2026-11-26: külön `merge-deploy-test/` — `L28-D4`)
- [x] `Q43` — a pont-katalógus és az érvénytelen pont (2026-11-26: a teljes katalógus; ismeretlen → hiba, nem megvalósított → figyelmeztetés — `L28-D2`)
- [x] validálás (`/asdev-validate-improvement improve-list28`, 2026-11-26: három kör + újravalidálás a `Q43` után, 48 lelet — 41 javítva, 7 kérdésből döntés)

## C. Végrehajtás

- [x] `P1` — a szerződés, a segédmodul, a `plugin.json`, a betöltő
- [x] `P2` — a pont-futtató, `plugin-run.py` (a három validate-pont és a 09-es `after` pontok; `command` / `mcp` / `agent`)
- [x] `P3` — a validate bekötése (promptok, DoD, CI, `as-test-runner`)
- [x] `P4` — a `conventions.md` plugin-tartalmának megszűnése, az átvezetés
- [x] `P5` — a telepítő (`install-plugin.sh` / `.ps1`, nyilvántartás)
- [x] `P6` — a Sonar átírása
- [x] `P9` — az `/as-project-setup` (plugin-fa, beállítás, sorrend)
- [x] `P7` — a többi gyári plugin
- [x] `P12` — a 09-es fázisok `after` pontjai (promptok, CI)
- [x] `P13` — a `webhook` és a `jira` gyári plugin; a `notify.py` megszűnése
- [x] `P8` — `/asdev-create-plugin` (fejlesztői skill)
- [x] `P10` — a tesztek
- [ ] `P11` — a dokumentáció, a meta-prompt
- [ ] `E1` — a `validate_scan` javító hurka, ismétlés-számláló
- [ ] `E2` — a `before_validate` / `after_validate` megállása
- [ ] `E2b` — a takarítás minden kimeneten, egyszer; nincs `forget-cycle`
- [ ] `E3` — érvénytelen válaszok → `FAIL_FATAL`
- [ ] `E3b` — az `instructions` szó szerint, a keretet nem írja felül
- [ ] `E4` — `install-plugin`: belső import, séma, `contract`, környezeti `FAIL_FATAL`, `timeout`
- [ ] `E5` — a plugin-fa friss telepítés után
- [ ] `E5b` — a `command` két példánya, a `semgrep`
- [ ] `E5c` — kikapcsolt példány
- [ ] `E5d` — a config `plugin` mezője, hiányzó kód
- [ ] `E5e` — `action: check`
- [ ] `E5f` — a gyári `mcp`
- [ ] `E5g` — a gyári `agent`, a három plugin-alágens
- [ ] `E5h` — kód és példány szereposztása, a Sonar-váltás
- [ ] `E6` — `sonar-local` / `sonar-remote`
- [ ] `E7` — a régi fogalmak söprése, `RETIRED`
- [ ] `E8` — szöveg-ellenőrzők, quick-flow ≤ 445 sor
- [ ] `E9` — a 09-es `after` pontok a `notify.py` helyén
- [ ] `E10` — `webhook`, `jira`, hamis HTTP-szerver
- [ ] `E11` — az `after` minden kimeneten, az `out_dir`
- [ ] `E12` — `install-plugin` kezelése (T1, T1′)
- [ ] `E13` — titoknév, maszkolás
- [ ] `E14` — vegyes pont, `--resume`
- [ ] `E15` — `--no-model`
- [ ] `E16` — plugin-frissítés, régi config
- [ ] `E17` — példánynév
- [ ] `E18` — `--preflight`
- [ ] `E19` — az `agent` példány bemenetei
- [ ] `E20` — `/asdev-create-plugin` kör-felvétel
- [ ] `E21` — a gyári pluginok angolok, nincs `lang/`
- [ ] `E22` — az `/as-project-setup` plugin-argumentumai
- [ ] `E24` — a pont-katalógus, ismeretlen és még nem megvalósított pont
- [ ] `E23` — `plugin-run.py`, `static-checks.py` plugin-ág nélkül, a CI `after_merge`-hívásai
- [ ] a keret-teszt a kör tervével (`--auto --plan`, tokenmentes: T0, T1, T1′; `e2e` nincs), az azonosító a Naplóba

## D. Beolvasztás

- [ ] `can-merge`, merge a `main`-be
- [ ] `chore: improvement-status`
- [ ] release-döntés
