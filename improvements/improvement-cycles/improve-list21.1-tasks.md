# `list21.1` — A keret fejlesztésének saját skilljei és az `improvements/` mappa: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list21.1.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> **Helye a sorban:** a `list21` után, a `list22` előtt. Branch: `improve-list21.1` (a `main` `bdc5b8d`-ről).
> **A végrehajtás csak a Felhasználó kifejezett jelére indul.** A specifikálás alatt csak a lista és ez a fájl íródik.

---

## A. Felvétel

- [x] a kör felvéve (2026-10-10); a cél a Felhasználótól: hat fejlesztői skill, saját telepítő, `improvements/` mappa
- [x] mérve: a 42 kör-fájl, a lezárt listák 4 relatív linkje, a meta-prompt 16 útvonala (2.1)
- [x] mérve: az `improvement-status.py` útvonalai és a „kezdet” oszlop áthelyezés utáni hibája (2.2)
- [x] mérve: a kapuk és a termék telepítője (2.3); névütközés az `as-report-bug`-gal, modell (2.4)
- [x] mérve: a dokumentáció érintettsége (9.)

## B. Specifikáció

- [x] `Q1` — a skillek előtagja
- [x] `Q2` — mi kerül még az `improvements/` alá
- [x] `Q3` — az `improvement-status.py` helye
- [x] `Q4` — a sorszám mélysége
- [x] `Q5` — a hibajavító kör neve és helye a táblában
- [x] `Q6` — a `validate` viselkedése hibánál
- [x] `Q7` — független ellenőrző ágens és kapu-script
- [x] `Q8` — a `create` commitja
- [x] `Q9` — másolás vagy szimbolikus link
- [x] a csomagok (5.) és a próbák (6.) véglegesítése a válaszok szerint; új döntés: `D16`, `D17`
- [x] a 9. Dokumentáció szakasz véglegesítése a `Q2`/`Q3` szerint
- [x] első validálás: független ellenőrző ágens (az `asdev-validate-improvement` még nem létezik), 20 javítható lelet átvezetve
- [x] `Q10` — a futó `list22` régi útvonalai → `D18`
- [x] `Q11` — újraindulás megszakadt végrehajtás után → `D9`
- [x] `Q12` — mit ír felül a telepítő → `D13`
- [x] `Q13` — mit írhatnak a specifikáló skillek → `D10`
- [x] `Q14` — Opus 5.5 hármas védelemmel → `D7`
- [x] `Q15` — issue-hozzáférés és címkék → `D12`; a token joga megadva (2026-10-10); lejárat → `D19`
- [x] a Felhasználó jóváhagyása → `Végrehajtásra kész`, commit (2026-10-10)

## C. Végrehajtás

- [x] `P1` — a mappa és az áthelyezés, a `list22` útvonalai (`T1`–`T3`)
- [x] `P2` — a kapu-script (`improvement-gate.py`)
- [x] `P3` — az ellenőrző ágens (`improvement-validator`)
- [x] `P4` — a hat `asdev-` skill
- [x] `P5` — telepítő, `.gitignore`, README
- [x] `P6` — meta-prompt és `framework-development.md`
- [x] `P7` — dokumentáció
- [ ] `P8` — elfogadási próbák (`T4`–`T11`), napló a 7. szakaszban

## D. Beolvasztás

- [ ] a kör ága a `main`-be, a fejléc `Master merge kész`, a tábla újragenerálva
- [ ] `chore: improvement-status` commit a `main`-en
- [ ] release-döntés a Felhasználóval (verzió-ajánlás az előző címke óta beolvasztott körök alapján)
