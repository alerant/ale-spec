# `list23.3` — Két Sonar-mező (`Sonar mode in cycle`, `Sonar mode in CI`): feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.3.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23.3` (a `main` `64bb86f`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a kör felvéve (2026-10-14) a `03-sonar-in-ci-remote` beszélgetésből; a sorszám `23.3` a Felhasználó döntése
- [x] a beszélgetés tényei a mai `main`-en újramérve (2.1–2.6); új lelet: a `sonar-gate.py` nem ismeri a `Sonar in CI` mezőt (2.2), a ciklusonkénti kulcs távoli szerveren (2.5)

## B. Specifikáció

- [x] irányváltás (2026-10-14): két szimmetrikus mező, átnevezéssel; a lista átírva, a lábnyom és a kiinduló állapotok mérve (2.5)
- [x] Q1 — helyőrzők a `sonar` sorban: `{sonar_url}`, `{sonar_key}` (`L23.3-D14`)
- [x] Q2 — az „új kód”: PR-elemzés (`L23.3-D16`)
- [x] Q3 — a CI-mező neve: `Sonar mode in CI` (`L23.3-D3`)
- [x] Q4 — a CI-mező csak a központi CI-futásban (`L23.3-D4`)
- [x] Q5 — a szervezet: `SONAR_ORGANIZATION` (`L23.3-D15`)
- [x] Q6 — Azure DevOps: csak egy mondat a dokumentációban (`L23.3-D17`)
- [x] Q7 — az élő próba: `alespec-demo` (`L23.3-D18`)
- [x] Q8 — a CI `remote` ága csak a környezetéből olvas (`L23.3-D19`)
- [x] Q9 — a kiinduló állapotok: gépi átírás (`L23.3-D20`)
- [x] a csomagok és a próbák pontosítva a válaszok után
- [x] validálás — kihagyva a Felhasználó döntésével (2026-10-14), `-validation.md` nincs

## C. Végrehajtás

- [x] P1 — a két mező és a közös szabály (`sonar_common.py`, `doc_parsers.py`, `ui` kulcsok, régi alak, T0)
- [x] P2 — a scanner és a kapu (`static-checks.py`, `sonar-gate.py`, `check_reachable`, `roadmap-close.py`, T0)
- [x] P3 — a CI belépője és a minta-pipeline-ok
- [x] P4 — a projekt-beállítás és a régi alak átvezetése (`00`, T05, `frissítés`, jelölő `3`)
- [x] P5 — a kiinduló állapotok (gépi átírás, 24 bundle) és a referencia-jegyzék — a jegyzék elfogadása nélkül (a Felhasználó döntése)
- [ ] P6 — dokumentáció és meta-prompt — **egy későbbi körbe** (a Felhasználó döntése, 2026-10-14)
- [ ] P7 — élő próba SonarCloud ellen — **nem futott** (a Felhasználó döntése, 2026-10-14)
- [ ] a záró keret-teszt token nélkül (T0 + T1 + T1′, `L23.3-D13`), zöld — **nem futott** (a Felhasználó döntése, 2026-10-14)

## D. Beolvasztás

- [x] merge a `main`-be, `chore: improvement-status`
- [ ] release-döntés
