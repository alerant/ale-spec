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
- [x] `Q11` — az `/as-project-setup static-checks` argumentum (validálás)
- [x] `Q12` — az `implement_check` `FAIL_FATAL`-ja (validálás)
- [x] `Q13` — a `before_create_pr` / `before_merge` a CI-ben (validálás)
- [x] `Q14` — a deploy-pontok telepítésenként (validálás)
- [x] `Q15` — a `sonar-remote` Community-kulcsa (validálás)
- [x] `Q16` — a `zap` a javított változaton (validálás, 2. kör)
- [x] `Q17` — a tesztkulcsok kivétel-listája: `/as-project-setup secret-exceptions` (validálás, 2. kör)
- [x] `Q18` — a `before_create_pr` előellenőrzése (validálás, 2. kör)
- [x] validálás (`/asdev-validate-improvement improve-list31`): három kör, 38 lelet, 30 javítva, 8 döntés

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

### Elfogadási próbák

- [ ] `E1` — a `catalog`: mind a 33 pont ✓
- [ ] `E2` — T0: pontonként mappa és következmény; a 09-es pontok külön mappája; a stage-szabályok; a `small-change` mappája
- [ ] `E3` — T0: `implement_check` kísérletek, `--only`, a `FAIL_FATAL` figyelmeztetés
- [ ] `E4` — `static-checks` grep: nincs találat
- [ ] `E5` — T0: az átvezetés (6 → 7, `{round}` → `{out_dir}`, üres tábla)
- [ ] `E6` — a quick-flow ≤ 445 sor
- [ ] `E7` — T0: minden pont-hívás a telepített skillben
- [ ] `E8` — T0: `sonar-remote` Community / developer
- [ ] `E9` — a három új plugin
- [ ] `E10` — a CI `--preflight` (T1)
- [ ] `E11` — paritás, doksi-fa, termék-szöveg, állapot-tábla
- [ ] `E12` — a záró teszt zöld
- [ ] `E13` — `DG14`
- [ ] `E14` — T0: a külső review és a review-pontok
- [ ] `E15` — a validálás és a quick-flow / `small-change` pontjai
- [ ] `E16` — a `sonar-remote` takarítási mondata
- [ ] `E17` — T0: a deploy-pontok telepítésenként

## D. Beolvasztás

- [ ] `can-merge`, merge a `main`-be
- [ ] `chore: improvement-status`
- [ ] release-döntés
