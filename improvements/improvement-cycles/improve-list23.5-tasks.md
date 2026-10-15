# `list23.5` — Az `as-merge-deploy-test` felülvizsgálata: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.5.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23.5` (a `main` `c8f0eb3`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a kör felvéve (2026-10-14) a Felhasználó kérésére; a sorszám `23.5` a Felhasználó döntése
- [x] mérve: a `09` lépései és kapui, összevetve a `09b`-vel és a CI-belépővel (2.2–2.3)

## B. Specifikáció

- [x] Q1 — a hatókör: a Felhasználó háromlépéses modellje (`L23.5-D1`)
- [x] bővítés: az issue #9, mérve a mai `main`-en (`L23.5-D2`)
- [x] Q2 — a dev-teszt „csak e2e” szabálya: a `dev-test` sor környezete nem lokális (`L23.5-D3`)
- [x] Q3 — a szinkron utáni validálás bizonyítéka: `pr-round.py fresh` (`L23.5-D4`)
- [x] Q4 — a `09b`-hez igazítás: titok-próba és roadmap-lezárás a beolvasztás előtt (`L23.5-D5`)
- [x] Q5 — a `fresh` kódváltozása a `08` commitjától (`L23.5-D4`, a validálás lelete)
- [x] Q6 — a `fresh` mindkét csúcshoz mér, a szinkron a helyi fő ágat is behozza (`L23.5-D4`, `D6`)
- [x] Q7 — a lokális `dev-test` kategória saját jelölő-sorral, a 3/d STOP-pal (`L23.5-D3`)
- [x] Q8 — az `after-08` gépi igazítása, token nélkül (`L23.5-D7`)
- [x] bővítés: a `.alespec-docs/` a `.gitignore`-ba; Q12 — a meglévő projektekkel nem foglalkozunk (`L23.5-D8`)
- [x] Q9 — a `fresh` ellenőrzése a `08` lépésén, az `after-07` is igazodik (`L23.5-D7`)
- [x] Q10 — a `fresh` a kör és a `08` commit közti diffet is méri (`L23.5-D4`)
- [x] Q11 — a szinkron a validált ciklust az `/as-validate`-re adja át (`L23.5-D6`)
- [x] Q13 — a validált ciklus a `07` belépőjén: a `Kész` a `fresh` validálás-okával (`L23.5-D4`)
- [x] Q14 — a `.alespec-docs/` a `worktree-setup.py`-ba, az `/as-help` hiány esetén az újratelepítés (`L23.5-D8`)
- [x] validálás (négy kör, `-validation.md`)

## C. Végrehajtás

- [x] P1 — a fő ág ellenőrzése: `pr-round.py fresh`, a `09` 1. lépése, a szinkron a helyi fő ágat is behozza (E1, E1b, E1c, E1d, E1e, E2)
- [x] P2 — a dev-teszt csak e2e: a `dev-test` sor környezete nem lokális (E3)
- [x] P3 — a `09b`-hez igazítás: titok-próba, roadmap-lezárás a beolvasztás előtt (E4)
- [x] P4 — a riport-tábla fejléce (az issue #9 maradéka) (E5)
- [x] P5 — a meta-prompt és a dokumentáció maradéka (E6)
- [x] P6 — a `.alespec-docs/` a `.gitignore`-ba (E8)
- [x] P7 — a mechanikus próbák (E6, E7)
- [x] a záró keret-teszt token nélkül (T0 + T1 + T1′), zöld (E7)

## D. Beolvasztás

- [x] merge a `main`-be, `chore: improvement-status`
- [x] az issue #9 zárása (`completed`, a merge-SHA-val; az `in-progress` le)
- [x] release-döntés — `v3.0.0` (a Felhasználó, 2026-10-15; a `list23.3`–`23.5`, MAJOR); a `main` és a címke push-olva, a release kint, a #8 és a #9 kapott `Kiadva: v3.0.0` kommentet
