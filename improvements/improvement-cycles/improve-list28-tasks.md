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
- [ ] validálás (`/asdev-validate-improvement improve-list28`)

## C. Végrehajtás

- [ ] `P1` — a szerződés, a segédmodul, a `plugin.json`, a betöltő
- [ ] `P2` — a pont-futtató (három validate-pont, `command` / `mcp` / `agent`)
- [ ] `P3` — a validate bekötése (promptok, DoD, CI, `as-test-runner`)
- [ ] `P4` — a `conventions.md` plugin-tartalmának megszűnése, az átvezetés
- [ ] `P5` — a telepítő (`install-plugin.sh` / `.ps1`, nyilvántartás)
- [ ] `P6` — a Sonar átírása
- [ ] `P7` — a többi gyári plugin
- [ ] `P8` — `/as-create-plugin`
- [ ] `P9` — az `/as-project-setup` (plugin-fa, beállítás, sorrend)
- [ ] `P10` — a tesztek
- [ ] `P11` — a dokumentáció, a meta-prompt
- [ ] a keret-teszt a kör tervével (`--auto --plan`, tokenmentes: T0, T1, T1′; `e2e` nincs), az azonosító a Naplóba

## D. Beolvasztás

- [ ] `can-merge`, merge a `main`-be
- [ ] `chore: improvement-status`
- [ ] release-döntés
