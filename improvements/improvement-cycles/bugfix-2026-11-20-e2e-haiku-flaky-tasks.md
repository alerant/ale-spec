# `bugfix e2e-haiku-flaky` — a végigfutás Haikuval ingadozik: feladatlista és állapot

> Az `improvements/improvement-cycles/bugfix-2026-11-20-e2e-haiku-flaky.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `bugfix/e2e-haiku-flaky` (a `main` `7fbec5c`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítése (`7fbec5c`), az ág `bugfix/e2e-haiku-flaky`
- [x] a reprodukció mérése (a Felhasználó döntése: futtatás nélkül — a három piros futás és a `list24.2`, a bukott fázisok bájtra azonosak)
- [x] a lista és a `-tasks.md`, a Dokumentáció (9.) és a Tesztelés (6.1) szakasszal
- [x] felvételi commit (`docs: bugfix-e2e-haiku-flaky — felvétel`)

## B. Specifikáció

- [x] `Q1` — a javítás iránya (2026-11-20: (a), lépés-szintű ismétlés, külön +1 USD-s ismétlési kerettel — `BF-D1`–`BF-D3`)
- [x] `Q2` — az elfogadás (2026-11-20: (a), két egymás utáni zöld végigfutás, `type: e2e` — E3, 6.1)
- [x] `Q3` — (validálás, 2. kör, 10. lelet) az ismétlés tartós nyoma (2026-11-20: (ii), általános Napló-szabály — `BF-D2`, P2, 9.)
- [x] validálás (`/asdev-validate-improvement bugfix-2026-11-20-e2e-haiku-flaky`; három kör, 37 lelet: 34 javítva, 3 → `Q1`–`Q3`)

## C. Végrehajtás

- [x] P1 — a javítás (`tests/lib/e2e.py` …) + a T0-eset hamis `claude`-dal
- [x] P2 — a leírás (`framework-development.md` 6., a 9. szakasz)
- [x] E1 — a hibát reprodukáló próba (mérés)
- [x] E2 — a választott mód tokenmentesen
- [x] E3 — a végigfutás a javítás után (`Q2`)
- [x] E4 — kapuk

## D. Beolvasztás

- [x] `can-merge` kapu, merge a `main`-be
- [x] `chore: improvement-status` a `main`-en
- [x] kiadási döntés (2026-11-20: most nincs kiadás — a `v3.2.0` óta kiadatlan: `list25`, ez a javítás)
