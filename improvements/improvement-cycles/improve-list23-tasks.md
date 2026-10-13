# `list23` — Vegyes kör: konvenció-módosítás útja, issue-életút, ügyféladat-szűrés, nyitott issue-k, `asdev-brainstorm`, `as-help`, Copilot-költség: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23` (a `main` `0e1fad4`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítése, `next-number` → 23, ág (2026-10-13)
- [x] a négy GitHub-issue letöltése és mérése a mai `main`-en (2.4)
- [x] felvételi commit
- [x] a #5 issue letöltése és mérése a mai `main`-en (2.4), felvéve a Felhasználó kérésére (2026-10-13)

## B. Specifikáció

- [x] `Q1` → a fázis kérdez; parancs; hosszú kérésnél `.alespec-requests/` kérés-fájl, a mappa README-vel és doksival (`D1`, `D2`)
- [x] `Q2` → `in-progress` címke + komment; zárás a merge-nél, kiadáskor komment (`D3`)
- [x] `Q3` → gépi kapu + küldhető változat + LLM-átnézés (`D4`)
- [x] `Q4` → gitignore-olt munkafájl `improvements/brainstorm/NN-<slug>.md` (`D9`)
- [x] `Q5` → `.alespec-docs/` a projekt nyelvén, célzott olvasás, induló fájl `00-KEZDD-ITT.md` / `00-START-HERE.md` (`D10`)
- [x] `Q6` → álnevesítés a záráskor (`P11`), a revízió-törlés kézi lépése kiírva (`D11`)
- [x] a 6.1 `--auto --dry-run` hatóköre a listába írva (teljes mátrix, 1086 eset, ~36,5 perc)
- [x] `Q7` → a projekt-kód nem ügyféladat, marad; a `00` interjúja kimondja (`D4`, `D11`)
- [x] `Q8` → a régi issue-k átnézése általános subagenttel, a Mód C forrással; `scan --terms` (`D11`, `P11`)
- [x] `Q9` → ügyfél-azonosító nevek: a lista és a termék is kitalált nevekre (új `D12`, `P13`)
- [x] `Q10` → a `Forrás:` sor olvasója `improvement-gate.py issues <lista>` (`D3`, `P8`)
- [x] `Q11` → az ügyféladat-szűrés T3-a `command` céllal (`P7`)
- [x] `Q12` → a telepített doksi főoldal-linkje az induló fájlra (`D10`, `P10`)
- [x] `Q13` → a négy régi issue álnevesítése egyszeri teendő (`D11`, `P11`)
- [x] `Q14` → az általános „mobilbank” példák is semlegesre, tiltás nélkül (`D12`, `P13`)
- [x] `Q15` → Copilot fő modell: `claude-haiku-5.5`, kontextus 100K alá, összevető mérés (`D13`, `D14`)
- [x] `Q16` → `02`, `03a`, `03b` high, a többi medium (`D13`)
- [x] `Q17` → `as-analyzer` Copilot alatt `Claude Sonnet 5.5` high (`D13`)
- [x] `Q18` → kontextus: igény szerinti blokkok + célzott olvasás + rövid leírások / tömör kapu-kimenet; a skill-szöveg rövidítése nem (`D14`, `P15`)
- [x] `Q19` → küszöb nélkül, az `E17` mér; modellváltás csak Copilot alatt (`D14`, `E17`, `E18`)
- [x] `Q20` → eltérő meglévő modellnél figyelmeztetés + megtartás-kérdés; `--uninstall` csak a keret értékét (`D13`, `P14`, `E16`)
- [x] `Q21` → a megtartott Copilot-modell tartós (`project`): a `--force` nem írja felül, csak `--on-copilot-settings overwrite` (`D13`, `P14`, `E16`)
- [x] `Q22` → a kérdés nélküli (nem interaktív) megtartás jelöletlen; `project` csak interaktív megtartásból vagy `--on-copilot-settings keep`-ből (`D13`, `E16`)
- [x] `Q23` → a visszatérési kapu megáll (`exit 1`, a fájlok listájával és az utakkal — a `Q24` óta hárommal) a ciklusmappán kívüli változásra az 1–2. fázisban (`D15`)
- [x] `Q24` → a belépő `--keep <fájl>` kapcsolója, a megállás harmadik útja, nem tartós (`D15`)
- [x] `Q25` → a kivétel-lista `.alespec-env/secret-exceptions.txt`; a keret írja a megállásnál, a Felhasználó igenje után, külön commitban; README-leírás (`D5`)
- [x] `Q26` → a PE1-őr csak az első jóváhagyásnál áll meg; a 2. fázisból visszalépés átmegy (`D15`)
- [x] validálás (`/asdev-validate-improvement improve-list23`) — 6 kör, a 4–6. körben 19 lelet: 17 javítva, 2 kérdés → `Q21`, `Q22` (2026-10-13)
- [x] újravalidálás a #5 felvétele után (`/asdev-validate-improvement improve-list23`) — 7–9. kör, 26 lelet: 23 javítva, kérdésből `Q24`, `Q26` (2026-10-13)

## C. Végrehajtás

- [x] `P1` — a konvenció-kérés közös szövege és a fázisok parancsa
- [x] `P2` — a `00` szabad szöveges kérése
- [x] `P3` — #4: hiányzó szakasz = el nem döntött
- [x] `P4` — #1: kivétel-lista, csendes untrack megszüntetése
- [x] `P5` — #2: Playwright-törzs
- [x] `P6` — #3: `failure-counter.py` útvonal-őr
- [x] `P7` — ügyféladat-szűrés
- [x] `P8` — az issue életútja a fejlesztői skillekben
- [x] `P9` — `asdev-brainstorm`
- [x] `P10` — `as-help`
- [x] `P12` — a keret tesztjei a kör tervével (token nélkül: T0 + T1 + T1′, a Felhasználó döntése)
- [x] `P13` — ügyfél-azonosító példa-nevek a termékben semleges nevekre
- [x] `P14` — Copilot-költség: modellek, `reasoning-effort`, `settings.json`, fázisonkénti effort, összevető mérés
- [x] `P15` — kontextus 100K alá: igény szerinti blokkok, célzott olvasás, rövid leírások, tömör kapu-kimenet
- [x] `P16` — #5: a quick-flow visszatérési kapuja és a PE1 gépi őre

### Elfogadási próbák (6.)

- [x] `E1` — felmentve: token nélküli zárás (a Felhasználó döntése, 2026-10-13), nem futott
- [x] `E2` — felmentve: token nélküli zárás (a Felhasználó döntése, 2026-10-13), nem futott
- [x] `E3`
- [x] `E4`
- [x] `E5`
- [x] `E6`
- [x] `E7`
- [x] `E8` — felmentve: token nélküli zárás (a Felhasználó döntése, 2026-10-13), nem futott
- [x] `E9` — felmentve: token nélküli zárás (a Felhasználó döntése, 2026-10-13), nem futott
- [x] `E11`
- [x] `E12` — felmentve: token nélküli zárás (a Felhasználó döntése, 2026-10-13), nem futott
- [x] `E14` — felmentve: token nélküli zárás (a Felhasználó döntése, 2026-10-13), nem futott
- [x] `E15`
- [x] `E16`
- [x] `E17` — felmentve: token nélküli zárás (a Felhasználó döntése, 2026-10-13), nem futott
- [x] `E18`
- [x] `E19`

## D. Beolvasztás

- [x] merge a `main`-be, `chore: improvement-status`
- [ ] `P11` — az öt issue álnevesítése és lezárása (megerősítéssel)
- [ ] `E10` — az öt issue zárása a valódi merge-en
- [ ] `E13` — az öt issue álnevesítve és lezárva
- [ ] release-döntés
