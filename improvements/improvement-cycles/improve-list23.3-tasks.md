# `list23.3` — Távoli Sonar a PR körében: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.3.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23.3` (a `main` `64bb86f`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a kör felvéve (2026-10-14) a `03-sonar-in-ci-remote` beszélgetésből; a sorszám `23.3` a Felhasználó döntése
- [x] a beszélgetés tényei a mai `main`-en újramérve (2.1–2.6); új lelet: a `sonar-gate.py` nem ismeri a `Sonar in CI` mezőt (2.2), a ciklusonkénti kulcs távoli szerveren (2.5)

## B. Specifikáció

- [ ] Q1 — a `sonar` sor parancsa és a módtól függő cím
- [ ] Q2 — a projekt-kulcs a PR körének távoli elemzésében
- [ ] Q3 — az új érték neve
- [ ] Q4 — hol érvényes: csak a központi CI-ben vagy minden PR-körben
- [ ] Q5 — a szervezet változója
- [ ] Q6 — az Azure DevOps receptje
- [ ] Q7 — az élő próba helye
- [ ] a csomagok és a próbák pontosítása a válaszok után
- [ ] validálás (`/asdev-validate-improvement improve-list23.3`)

## C. Végrehajtás

- [ ] P1 — a mező és a közös szabály (`sonar_common.py`, `ui` kulcsok, T0)
- [ ] P2 — a scanner és a kapu (`static-checks.py`, `sonar-gate.py`, `check_reachable`, T0)
- [ ] P3 — a CI belépője és a minta-pipeline-ok
- [ ] P4 — a projekt-beállítás (`00`, T05)
- [ ] P5 — dokumentáció és meta-prompt
- [ ] P6 — élő próba SonarCloud ellen
- [ ] a záró keret-teszt token nélkül (T0 + T1 + T1′, `L23.3-D9`), zöld

## D. Beolvasztás

- [ ] merge a `main`-be, `chore: improvement-status`
- [ ] release-döntés
