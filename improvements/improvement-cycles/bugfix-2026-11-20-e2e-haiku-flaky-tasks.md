# `bugfix e2e-haiku-flaky` — a végigfutás Haikuval ingadozik: feladatlista és állapot

> Az `improvements/improvement-cycles/bugfix-2026-11-20-e2e-haiku-flaky.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `bugfix/e2e-haiku-flaky` (a `main` `7fbec5c`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítése (`7fbec5c`), az ág `bugfix/e2e-haiku-flaky`
- [x] a reprodukció mérése (a Felhasználó döntése: futtatás nélkül — a három piros futás és a `list24.2`, a bukott fázisok bájtra azonosak)
- [x] a lista és a `-tasks.md`, a Dokumentáció (9.) és a Tesztelés (6.1) szakasszal
- [x] felvételi commit (`docs: bugfix-e2e-haiku-flaky — felvétel`)

## B. Specifikáció

- [ ] `Q1` — a javítás iránya (újrapróbálás · effort · válaszlapok · modell)
- [ ] `Q2` — az elfogadás (hány zöld végigfutás; a kör típusa)
- [ ] validálás (`/asdev-validate-improvement bugfix-2026-11-20-e2e-haiku-flaky`)

## C. Végrehajtás

- [ ] P1 — a javítás (`tests/lib/e2e.py` …) + a T0-eset hamis `claude`-dal
- [ ] P2 — a leírás (`framework-development.md` 6., a 9. szakasz)
- [ ] E1 — a hibát reprodukáló próba (mérés)
- [ ] E2 — a választott mód tokenmentesen
- [ ] E3 — a végigfutás a javítás után (`Q2`)
- [ ] E4 — kapuk

## D. Beolvasztás

- [ ] `can-merge` kapu, merge a `main`-be
- [ ] `chore: improvement-status` a `main`-en
- [ ] az `improve-list26` záró tesztje a javítással (`git merge main`, majd `--auto --plan`)
