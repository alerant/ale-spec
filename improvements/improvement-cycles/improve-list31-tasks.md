# `list31` — A plugin-pontok minden fázisban; a statikus tábla helyén az `implement` pontja; a `sonar-remote` két gyengesége; három új gyári plugin: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list31.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list31` (a `main` `815de85`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítése, sorszám (`next-number` → 31, fő sorszám), ág `improve-list31`
- [x] a lista és a feladatlista, a mért állapot (2.)

## B. Specifikáció

- [x] `Q1` — a `FAIL_FIXABLE` következménye az új pontokon
- [x] `Q2` — az `implement_check` vagy az `after_implement` a tábla helyén
- [x] `Q3` — a régi projektek átvezetése
- [x] `Q4` — a quick-flow és a `small-change` pontjai
- [x] `Q5` — a `before_deploy` / `after_deploy` hatóköre
- [x] `Q6` — a `sonar-remote` takarítása
- [x] `Q7` — a `sonar-remote` a CI-ben Community szerveren
- [x] `Q8` — az új pluginok alapértékei
- [x] `Q9` — a CI-ben futó új pontok
- [x] `Q10` — a kör tesztje
- [x] a döntések, a csomagok, a próbák, a végrehajtási utasítás, a dokumentáció véglegesítése
- [ ] validálás (`/asdev-validate-improvement improve-list31`)

## C. Végrehajtás

- [ ] `P1` — a pont-futtató és a betöltő (a 27 pont, mappák, következmény, `--attempt`, `CI_POINTS`, írási határ)
- [ ] `P2` — a közös `plugin-point.md` blokk
- [ ] `P3` — a statikus tábla megszűnése, az `implement_check`, az átvezetés (formátum 7)
- [ ] `P4` — a 01–05 és a 08 fázis pontjai
- [ ] `P5` — a 06 és a 09-esek pontjai
- [ ] `P6` — a `sonar-remote` Community-ága a CI-ben
- [ ] `P7` — `gitleaks`
- [ ] `P8` — `trivy-fs`
- [ ] `P9` — `zap`
- [ ] `P10` — a dokumentáció
- [ ] `P11` — zárás: meta-prompt, könyvtárszerkezet, referencia-jegyzék, záró teszt

## D. Beolvasztás

- [ ] `can-merge`, merge a `main`-be
- [ ] `chore: improvement-status`
- [ ] release-döntés
