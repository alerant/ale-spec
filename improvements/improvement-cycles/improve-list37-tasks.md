# `improve-list37` — a telepítő ismeri a gépen lévő telepítéseket; gyakorló módban gyors spec és terv; a deploy nem kötelező, enyhébb TLS; a teszt-terv nem akad el: feladatlista és állapot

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
- [x] `Q24` — a `09` deployja ciklusonként választható (a `Q31` felülírta)
- [x] `Q25` — „HTTPS mindenhol” alapból `nem`, kérdezve
- [x] `Q26` — a TLS-tábla marad, a tesztek javaslatként
- [x] `Q27` — a meglévő projektek frissítése egyszer rákérdez
- [x] `Q28` — ebbe a körbe
- [x] `Q29` — „HTTPS mindenhol” a jóváhagyó táblában marad, `nem` alapértékkel
- [x] `Q30` — a próba-telepítés is `not-needed`
- [x] `Q31` — a dev deploy és a dev-teszt nem téma a ciklusban (csak a „ciklusvégi dev-teszt” mezővel)
- [x] `Q32` — a meglévő projektek formátum-lépéssel
- [x] `Q33` — az `undecided` megszűnik a deploy- és a próba-állapotban
- [x] `Q34` — a frissítés soronként átírható táblát kérdez
- [x] `Q35` — a TLS-sor indokolt „nem tesztelhető” jelölése
- [x] `Q36` — EV10: a címke azt mondja, hol fut a teszt
- [x] `Q37` — a „cikluson kívül” DoD-pont
- [x] `Q38` — a `03b` a kis hiányt helyben javítja
- [x] validálás (`/asdev-validate-improvement improve-list37`)

## C. Végrehajtás

- [x] `P1` — `install-helper.py`: a lista, a felderítés, az alparancsok
- [x] `P2` — `install.sh`: a nyitó kérdés, a 2-es fa, a 3-as választás, `--update-all`
- [x] `P3` — `install.ps1` ugyanígy
- [x] `P4` — tesztek (T0, bats, Pester), `ALESPEC_NO_HISTORY`
- [x] `P5` — dokumentáció (a telepítő)
- [x] `P6` — a gyakorló profil: a kapu és minden olvasó (előbb a mérés)
- [x] `P7` — a gyakorló utasítások: `02`, `03a`, `03b`, `04`, `quick-flow` (hu, en)
- [x] `P8` — tesztek (a kapu profilja, a gyakorló telepítés, T1′)
- [x] `P9` — dokumentáció (a gyakorló mód)
- [x] `P10` — a beállítás: deploy és HTTPS alapértékek, a meglévők frissítése
- [x] `P11` — a terv és a kapu: feltételes deploy-rész és KO1, a PH3 / EV12 a mezőhöz, enyhébb TLS
- [x] `P12` — a `09`: a 3/a–3/e lánc csak a „ciklusvégi dev-teszt: igen” mellett
- [x] `P13` — tesztek és dokumentáció a deploy / TLS részhez
- [x] `P14` — a kapuk: TLS-jelölés, EV10 üzenet, „cikluson kívül” DoD, helyben javított fájlok
- [x] `P15` — a skillek: `02`, `03a`, `03b`, `07`, `09` (hu, en)
- [x] `P16` — tesztek és dokumentáció a teszt-terv elakadásaihoz
- [x] `E1`–`E10` — a telepítő próbái (a `P4` után; `E10` Pester)
- [x] `E11`–`E15`, `E17`, `E18`, `E24` — a gyakorló spec és terv próbái (a `P8` után)
- [x] `E25`, `E26` — a fa billentyűi, `--update-all --path` (a `P4` után)
- [x] `E19`–`E23` — a deploy / TLS próbái (a `P13` után)
- [x] `E27`–`E31` — a teszt-terv elakadásainak próbái (a `P16` után)
- [x] `E16` — felmentve: élő próba a Felhasználóval, gyakorló ciklus `02`–`09` (a `P8` után) — nem futott (a Felhasználó: „ilyen 700 lépéses tesztet ne csinálj”, 2026-12-09); a 38-as körben szűkített változat (`improvements/brainstorm/18-…`)
- [x] élő próba: a fa billentyűi Linuxon és Windowson (a `P3` után)
- [x] a keret-teszt (`--auto --plan`) zöld, a Naplóba — `20261209T132021Z-auto`

## D. Beolvasztás

- [x] merge a `main`-be, `chore: improvement-status`
- [x] kiadás: a Felhasználó döntésével — nincs kiadás (2026-12-09), a `main` push-olva
