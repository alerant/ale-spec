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
- [x] `Q7` — a gyári pluginok (2026-11-26: (b) `sonar-local`, `sonar-remote`, `command`, `semgrep` — `L28-D10`)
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
- [x] `Q18` — az `mcp` egyetlen gyári plugin (2026-11-26: (a) alapból, példány nélkül, `--as` — `L28-D10`, `D15`)
- [x] `Q19` — az `agent` egyetlen gyári plugin (2026-11-26: (a) — `L28-D10`, `D11`, `D15`)
- [x] `Q20` — kód és példány (2026-11-26: `install-plugin` = kód; `/as-project-setup` = példány — `L28-D9`)
- [x] `Q21` — a plugin létrehozása (2026-11-26: csak az ale-spec repóban, `/asdev-create-plugin` — `L28-D11`)
- [x] `Q22` — az `/asdev-create-plugin` és a körök (2026-11-26: (a) kör-felvétel plugin-szabásra — `L28-D11`)
- [x] `Q23` — az `agent` példány modellje (2026-11-26: három előre telepített alágens, `subagent: low|medium|high` — `L28-D15`)
- [x] `Q24` — az `after` és a kimenet (2026-11-26: a fázis zárásakor, minden kimeneten; a plugin az artifaktokból olvas — `L28-D1`)
- [x] `Q25` — a beépített értesítés és Jira kivezetése (2026-11-26: (a) most, a 09-es `after` pontokkal — `L28-D16`)
- [x] `Q26` — az `install-plugin` kezelése (2026-11-26: angol, interaktív, `--list`, `--help` — `L28-D17`)
- [x] `Q27` — a titok neve (2026-11-26: `<PÉLDÁNY>_<NN>_<NÉV>` — `L28-D7`)
- [x] `Q28` — a dokumentáció: README-k, `plugins.md` (2026-11-26: öt fejezet; a Sonar-sor törölve — 9.)
- [ ] validálás (`/asdev-validate-improvement improve-list28`)

## C. Végrehajtás

- [ ] `P1` — a szerződés, a segédmodul, a `plugin.json`, a betöltő
- [ ] `P2` — a pont-futtató (három validate-pont, `command` / `mcp` / `agent`)
- [ ] `P3` — a validate bekötése (promptok, DoD, CI, `as-test-runner`)
- [ ] `P4` — a `conventions.md` plugin-tartalmának megszűnése, az átvezetés
- [ ] `P5` — a telepítő (`install-plugin.sh` / `.ps1`, nyilvántartás)
- [ ] `P6` — a Sonar átírása
- [ ] `P7` — a többi gyári plugin
- [ ] `P8` — `/asdev-create-plugin` (fejlesztői skill)
- [ ] `P9` — az `/as-project-setup` (plugin-fa, beállítás, sorrend)
- [ ] `P10` — a tesztek
- [ ] `P12` — a 09-es fázisok `after` pontjai (promptok, CI)
- [ ] `P13` — a `webhook` és a `jira` gyári plugin; a `notify.py` megszűnése
- [ ] `P11` — a dokumentáció, a meta-prompt
- [ ] a keret-teszt a kör tervével (`--auto --plan`, tokenmentes: T0, T1, T1′; `e2e` nincs), az azonosító a Naplóba

## D. Beolvasztás

- [ ] `can-merge`, merge a `main`-be
- [ ] `chore: improvement-status`
- [ ] release-döntés
