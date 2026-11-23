# `list27` — A Sonar kiköltözik a magból: a keret első plugin-fajtája (`command`) és az általános kódelemző-pont: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list27.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list27` (a `main` `104a0e4`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítése, sorszám (`next-number` → 27, fő sorszám), ág `improve-list27`
- [x] a brainstorm (`improvements/brainstorm/16-plugin-egyszerusites.md`) tényei újramérve a `main` `104a0e4`-en
- [x] a lista és a `-tasks.md`, a Dokumentáció (9.) és a Tesztelés (6.1) szakasszal
- [x] felvételi commit (`docs: improve-list27 — felvétel`)

## B. Specifikáció

- [x] `Q1` — a kör teszt-típusa (2026-11-23: (b), `type: e2e` — 6.1, `L27-D15`, P4, E7)
- [x] `Q2` — az `as-test-runner` régi Sonar-útja (2026-11-23: megszűnik — `L27-D13`, P5, 9.)
- [ ] validálás (`/asdev-validate-improvement improve-list27`)

## C. Végrehajtás

- [ ] P1 — a plugin-váz: `plugin_loader.py`, `result.json`, a `static-checks.py` `plugin:` ága, a beépített ítéletek, `--teardown`/`--check`/`--forget-cycle`, a `sonar-gate` átmenete; T0
- [ ] P2 — a Sonar-plugin (`prompts/plugins/command/sonar/`), a `sonar_common.py`/`sonar-gate.py` megszüntetése, `roadmap-close`/`cycle-renumber` a `--forget-cycle`-on át; T0 Sonar-esetek az új utakon
- [ ] P3 — a telepítő: a `plugins/` fa, nyelv, token, futtatható kampók, eltávolítás; a CI jelenlét-listája; `golden` + `script-calls`
- [ ] P4 — a `00` és a `conventions.md`: `## Kódelemzés`, a Sonar-interjú és -sablon a pluginba, T05, újrafuttatás, lezáró kapuk, `frissítés` 6, `conventions-check.py`; T0
- [ ] P5 — a validálási promptok, az ágensek, a DoD, a többi skill (hu + en)
- [ ] P6 — a CI: `ce_pre` a `static-checks.py --check`-kel, minták, README-k
- [ ] P7 — dokumentáció (9.), meta-prompt, `ale-spec-directory-structure.md`, söprés
- [ ] E1 — a váz
- [ ] E2 — a Sonar változatlan
- [ ] E3 — a telepítés
- [ ] E4 — a mag Sonar-mentes
- [ ] E5 — a `frissítés`
- [ ] E6 — kapuk és söprés
- [ ] E7 — a kör tesztje (`--auto --plan`)

## D. Beolvasztás

- [ ] `can-merge` kapu, merge a `main`-be
- [ ] `chore: improvement-status` a `main`-en
- [ ] release-döntés (javaslat: `v4.0.0`, `L27-D16`)
