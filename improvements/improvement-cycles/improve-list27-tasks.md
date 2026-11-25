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
- [x] `Q3` — (validálás, 1. lelet) a formátum-kapu (2026-11-23: (a), megáll a `frissítés`-ig — `L27-D5`, `D11`, `D16`, P4)
- [x] `Q4` — (validálás, 2. lelet) a T05 (2026-11-23: (a), a pluginé — `L27-D12`, P2)
- [x] `Q5` — (validálás, 3. lelet) a `--fail-on` (2026-11-23: (a), megszűnik — `L27-D7`, 9.)
- [x] `Q6` — (validálás, 4. lelet) a projekt-pluginok mappája (2026-11-23: (a), `.alespec-plugins/` — `L27-D2`, P1)
- [x] `Q7` — (validálás, 5. lelet) SKIPPED a plugin módja miatt (2026-11-23: (a), nem bukás — `L27-D5`, `D6`, `D11`)
- [x] `Q8` — (validálás, 6. lelet) a végigfutás hatóköre (2026-11-23: (c), zöld próba-plugin — 6.1, `L27-D15`)
- [x] `Q9` — (validálás, 14. lelet) a `requires_framework` (2026-11-23: (b), kimarad — `L27-D3`)
- [x] `Q10` — (validálás 2. kör, 2. lelet) a `.alespec-plugins/` README-je (2026-11-23: (b), mint a `.alespec-issues/` — `L27-D2`, P3, 9.)
- [x] validálás (`/asdev-validate-improvement improve-list27`; két kör, 39 lelet: 31 javítva, 8 → `Q3`–`Q10`)

## C. Végrehajtás

- [x] P1 — a plugin-váz: `plugin_loader.py`, `result.json`, a `static-checks.py` `plugin:` ága, a beépített ítéletek, `--teardown`/`--check`/`--forget-cycle`, a `sonar-gate` átmenete; T0
- [x] P2 — a Sonar-plugin (`prompts/plugins/command/sonar/`), a `sonar_common.py`/`sonar-gate.py` megszüntetése, `roadmap-close`/`cycle-renumber` a `--forget-cycle`-on át; T0 Sonar-esetek az új utakon
- [x] P3 — a telepítő: a `plugins/` fa, nyelv, token, futtatható hookok, eltávolítás; a CI jelenlét-listája; `golden` + `script-calls`
- [x] P4 — a `00` és a `conventions.md`: `## Kódelemzés`, a Sonar-interjú és -sablon a pluginba, T05, újrafuttatás, lezáró kapuk, `frissítés` 6, `conventions-check.py`; T0
- [x] P5 — a validálási promptok, az ágensek, a DoD, a többi skill (hu + en)
- [x] P6 — a CI: `ce_pre` a `static-checks.py --check`-kel, minták, README-k
- [x] P7 — dokumentáció (9.), meta-prompt, `ale-spec-directory-structure.md`, söprés
- [x] E1 — a váz
- [x] E2 — a Sonar változatlan
- [x] E3 — a telepítés
- [x] E4 — a mag Sonar-mentes
- [x] E5 — a `frissítés`
- [x] E6 — kapuk és söprés
- [x] E7 — a kör tesztje (`--auto --plan`)

## D. Beolvasztás

- [x] `can-merge` kapu, merge a `main`-be
- [x] `chore: improvement-status` a `main`-en
- [x] release-döntés: `v4.0.0` (2026-11-25, a Felhasználó döntése)
