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

- [x] `P1` — a pont-futtató és a betöltő (a 27 pont, mappák, következmény, `--attempt`, `CI_POINTS`, írási határ)
- [x] `P2` — a közös `plugin-point.md` blokk
- [x] `P3` — a statikus tábla megszűnése, az `implement_check`, az átvezetés (formátum 7)
- [x] `P4` — a 01–05 és a 08 fázis pontjai
- [x] `P5` — a 06 és a 09-esek pontjai
- [x] `P6` — a `sonar-remote` Community-ága a CI-ben
- [x] `P7` — `gitleaks`
- [x] `P8` — `trivy-fs`
- [x] `P9` — `zap`
- [x] `P10` — a dokumentáció
- [x] `P11` — zárás: meta-prompt, könyvtárszerkezet, referencia-jegyzék, záró teszt

### Elfogadási próbák

- [x] `E1` — a `catalog`: mind a 33 pont ✓
- [x] `E2` — T0: pontonként mappa és következmény; a 09-es pontok külön mappája; a stage-szabályok; a `small-change` mappája
- [x] `E3` — T0: `implement_check` kísérletek, `--only`, a `FAIL_FATAL` figyelmeztetés
- [x] `E4` — `static-checks` grep: nincs találat
- [x] `E5` — T0: az átvezetés (6 → 7, `{round}` → `{out_dir}`, üres tábla)
- [x] `E6` — a quick-flow ≤ 445 sor
- [x] `E7` — T0: minden pont-hívás a telepített skillben
- [x] `E8` — T0: `sonar-remote` Community / developer
- [x] `E9` — a három új plugin
- [x] `E10` — a CI `--preflight` (T1)
- [x] `E11` — paritás, doksi-fa, termék-szöveg, állapot-tábla
- [x] `E12` — a záró teszt zöld
- [x] `E13` — `DG14`
- [x] `E14` — T0: a külső review és a review-pontok
- [x] `E15` — a validálás és a quick-flow / `small-change` pontjai
- [x] `E16` — a `sonar-remote` takarítási mondata
- [x] `E17` — T0: a deploy-pontok telepítésenként

## D. Beolvasztás

- [x] `can-merge`, merge a `main`-be
- [x] `chore: improvement-status`
- [x] release-döntés (nincs kiadás — a Felhasználó döntése)
