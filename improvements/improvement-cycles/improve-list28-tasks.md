# `list28` — Fekete doboz pluginok a validate három pontján, külön plugin-telepítővel; a Sonar az első gyári plugin: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list28.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list28` (a `main` `748461e`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítése, sorszám (`next-number` → 28, fő sorszám), ág `improve-list28`
- [x] a brainstorm (`improvements/brainstorm/12-sonar-remote-k8s-szerver.md`) tényei újramérve a `main` `748461e`-n
- [x] a lista és a `-tasks.md`, a Dokumentáció (9.) és a Tesztelés (6.1) szakasszal
- [x] felvételi commit (`docs: improve-list28 — felvétel`)

## B. Specifikáció

- [ ] `Q1` — a tétel mezői
- [ ] `Q2` — egy belépési pont vs. takarítás (`teardown`, `forget-cycle`)
- [ ] `Q3` — a sorrend egy ponton
- [ ] `Q4` — a `local` Sonar konténer-futtató nélkül
- [ ] `Q5` — a `remote` Sonar gyengeségei ebben a körben-e
- [ ] `Q6` — a régi projektek átvezetése
- [ ] `Q7` — a gyári pluginok listája
- [ ] `Q8` — a config-fájl formátuma
- [ ] `Q9` — egy kör vagy kettő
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
- [ ] a keret-teszt a kör tervével (`--auto --plan`), az azonosító a Naplóba

## D. Beolvasztás

- [ ] `can-merge`, merge a `main`-be
- [ ] `chore: improvement-status`
- [ ] release-döntés
