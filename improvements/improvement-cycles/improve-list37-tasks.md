# `improve-list37` — a telepítő ismeri a gépen lévő telepítéseket; gyakorló módban gyors spec és terv; a deploy nem kötelező, enyhébb TLS: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list37.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list37` (a `main` `0c974e2`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág, lista, feladatlista, a mért állapot (2026-12-09)

## B. Specifikáció

- [x] `Q1` — régi telepítés: pipálhatatlan sor
- [x] `Q2` — a lista az utolsó útvonalból indul, gyűlik
- [x] `Q3` — a klón `history` fájlja, csak útvonalak
- [x] `Q4` — ütközés: kihagyja, összesít
- [x] `Q5` — újabb verzió: jelölve, nincs kipipálva
- [x] `Q6` — a 3-as pontban egy ágens
- [x] `Q7` — közös Python segéd
- [x] `Q8` — szkriptből `--update-all`
- [x] `Q9` — Esc / `b` vissza, `q` kilép
- [x] `Q10` — a `--path`-szal indított is a listára kerül
- [x] `Q11` — korábbi telepítés = élő projekt a listán
- [x] `Q12` — gyakorló módban a modell dönt a kérdésekben
- [x] `Q13` — rövid gyakorló utasítás, a kimaradó szakasz üres táblával és felirattal
- [x] `Q14` — marad négy fázis, megerősítés nélkül
- [x] `Q15` — a forrás-pontok futnak
- [x] `Q16` — csak a gépi kapu (és a review-pont, ha van példány)
- [x] `Q17` — a modell marad
- [x] `Q18` — a quick-flow is
- [x] `Q19` — a gépi kapu gyakorló profilja
- [x] `Q20` — a gyakorló `05` sem kérdez (az írási határ kivételével)
- [x] `Q21` — sehol nem akad el semmi a hiányos dokumentumok miatt
- [x] `Q22` — alapból nincs deploy
- [x] `Q23` — a terv deploy-része csak deployjal, a koordináta-tábla ha kell
- [x] `Q24` — a `09` deployja ciklusonként választható
- [x] `Q25` — „HTTPS mindenhol” alapból `nem`, kérdezve
- [x] `Q26` — a TLS-tábla marad, a tesztek javaslatként
- [x] `Q27` — a meglévő projektek frissítése egyszer rákérdez
- [x] `Q28` — ebbe a körbe
- [ ] validálás (`/asdev-validate-improvement improve-list37`)

## C. Végrehajtás

- [ ] `P1` — `install-helper.py`: a lista, a felderítés, az alparancsok
- [ ] `P2` — `install.sh`: a nyitó kérdés, a 2-es fa, a 3-as választás, `--update-all`
- [ ] `P3` — `install.ps1` ugyanígy
- [ ] `P4` — tesztek (T0, bats, Pester), `ALESPEC_NO_HISTORY`
- [ ] `P5` — dokumentáció (a telepítő)
- [ ] `P6` — a gyakorló profil: a kapu és minden olvasó (előbb a mérés)
- [ ] `P7` — a gyakorló utasítások: `02`, `03a`, `03b`, `04`, `quick-flow` (hu, en)
- [ ] `P8` — tesztek (a kapu profilja, a gyakorló telepítés, T1′)
- [ ] `P9` — dokumentáció (a gyakorló mód)
- [ ] `P10` — a beállítás: deploy és HTTPS alapértékek, a meglévők frissítése
- [ ] `P11` — a terv és a kapu: feltételes deploy-rész és KO1, enyhébb TLS
- [ ] `P12` — a `09` három útja
- [ ] `P13` — tesztek és dokumentáció a deploy / TLS részhez
- [ ] a keret-teszt (`--auto --plan`) zöld, a Naplóba

## D. Beolvasztás

- [ ] merge a `main`-be, `chore: improvement-status`
- [ ] kiadás: a Felhasználó döntésével
