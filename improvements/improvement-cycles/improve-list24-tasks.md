# `improve-list24` — Biztonsági szkennerek a Sonar mellett: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list24.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list24` (a `main` `0e1fad4`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a tervezet megírása (2026-10-13, az `improve-list23` munkafáján, commit nélkül)
- [ ] saját ág (`improve-list24` a `main`-ről), felvételi commit, állapot-tábla
- [ ] a `--dry-run` hatókör a 6.1-be

## B. Specifikáció

- [ ] `Q1` — az alapból ajánlott függőség-szkenner (`trivy fs` / `osv-scanner`)
- [ ] `Q2` — a `gitleaks` pre-commit hookként is?
- [ ] `Q3` — a ZAP baseline helye (`dast` sor a gépi futtatási táblában / a statikus tábla sora)
- [ ] `Q4` — alapból ajánlott sor kimondott kivétellel, vagy választható
- [ ] `Q5` — a ZAP a PR körében, konténer-futtató nélkül
- [ ] validálás (`/asdev-validate-improvement improve-list24`)

## C. Végrehajtás

- [ ] `P1` — a SARIF-kimenetek mérése, a `static-checks.py` leképezése (ha kell)
- [ ] `P2` — az `00` biztonsági kérdése és a sablon táblája
- [ ] `P3` — a `dast` sor (kategória, `03b` sorszabály, `run-tests.py` minta, `zap-rules.tsv`)
- [ ] `P4` — a quick-flow és a PR köre
- [ ] `P5` — dokumentáció

## D. Beolvasztás

- [ ] merge a `main`-be
- [ ] `chore: improvement-status`
- [ ] release-döntés
