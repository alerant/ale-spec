# `list31` — A plugin-pontok minden fázisban; a statikus tábla helyén az `implement` pontja; a `sonar-remote` két gyengesége; három új gyári plugin: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list31.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list31` (a `main` `815de85`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítése, sorszám (`next-number` → 31, fő sorszám), ág `improve-list31`
- [x] a lista és a feladatlista, a mért állapot (2.)

## B. Specifikáció

- [ ] `Q1` — a `FAIL_FIXABLE` következménye az új pontokon
- [ ] `Q2` — az `implement_check` vagy az `after_implement` a tábla helyén
- [ ] `Q3` — a régi projektek átvezetése
- [ ] `Q4` — a quick-flow és a `small-change` pontjai
- [ ] `Q5` — a `before_deploy` / `after_deploy` hatóköre
- [ ] `Q6` — a `sonar-remote` takarítása
- [ ] `Q7` — a `sonar-remote` a CI-ben Community szerveren
- [ ] `Q8` — az új pluginok alapértékei
- [ ] `Q9` — a CI-ben futó új pontok
- [ ] `Q10` — a kör tesztje
- [ ] a döntések, a csomagok, a próbák, a végrehajtási utasítás, a dokumentáció véglegesítése
- [ ] validálás (`/asdev-validate-improvement improve-list31`)

## C. Végrehajtás

*(a csomagok után)*

## D. Beolvasztás

- [ ] `can-merge`, merge a `main`-be
- [ ] `chore: improvement-status`
- [ ] release-döntés
