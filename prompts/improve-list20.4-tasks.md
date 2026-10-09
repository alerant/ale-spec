# `list20.4` — A validálási riport olvashatósága és a hurok megállása: feladatlista és állapot

> A `prompts/improve-list20.4.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> **Helye a sorban:** a `list20.3` után, a `list21` és a `list22` előtt. Branch: `improve-list20.4` (a `main`-ről).
> **A végrehajtás csak a Felhasználó kifejezett jelére indul.** A specifikálás alatt csak a lista és ez a fájl íródik.

---

## A. Felvétel

- [x] a kör felvéve a flowx `tmp/analizis5.md`-jéből (2026-10-08)
- [x] mérve: a körblokk írója és olvasói, a gépek függése a 4. cellától (2.1)
- [x] mérve: a kód-fixer önellenőrzése és az „örökölt” bukás (2.2), a hibaág-szempont (2.3)
- [x] mérve: a megállás, a drift és az eszkaláció ellentmondó útjai (2.4)
- [x] mérve: az apró leletek, a flowx telepített verziójával összevetve (2.5)
- [x] felvéve a 6. és a 7. téma a flowx `tmp/analizis6.md`-jéből; mérve: a záró üzenet linkje (2.6) (2026-10-08)
- [x] felvéve a 8.–10. téma a flowx `tmp/analizis7.md`-jéből; mérve: a záró üzenet elágazása (2.8), a deploy-lánc (2.9), a konfiguráció és a diagnosztika (2.10) (2026-10-08)
- [x] felvéve a 11. téma (a doksi részletes frissítése; 9. szakasz) és a 12. téma (az újravalidálás a dev-teszt bukása után; 2.11) (2026-10-08)

## B. Specifikáció

- [x] `Q1` — a `Javított tételek` forrása → (a): a fixer tételenként strukturált jelentést ad, gépi ellenőrzéssel (2026-10-08)
- [x] `Q2` — a kapuk ítélete a riportban → (b): `round-log.py fix --verdict`, zárt értékkészlet (2026-10-08)
- [x] `Q3` — a fixer önellenőrzésének mélysége → (a): gyors ellenőrzések + kérdéssor a saját diffre (2026-10-08)
- [x] `Q4` — a másodlagos-hiba szempont hatóköre → (c): `02` + `analyzer` + `test-reviewer` + quick-flow félmondat (2026-10-08)
- [x] `Q5` — a spec-ütközés gépi őre → (b): jelölt Must fix + `Javasolt fázis: 06` → a kapu bukik (2026-10-08)
- [x] `Q6` — a megszakadt hurok és a függő döntés → (b): nincs új belépő-ág, a spec-ütközés a megállás előtt driftbe megy (2026-10-08)
- [x] `Q7` — a test-review időzítésének kapuja → (b): bukás gyors és bukott körben (2026-10-08)
- [x] a javaslatként felvett 13 döntés (`D1`, `D2`, `D6`, `D7`, `D9`, `D11`–`D14`, `D16`–`D19`) elfogadva (2026-10-08)
- [x] `Q8` — kell-e script a záró üzenethez → (b): `phase-close.py`, a link-tábla a telepítőből (2026-10-08)
- [x] a 7. téma mérése: a keret helyi Sonar-útja, próba eldobható konténerrel (2.7) (2026-10-08)
- [x] a 7. téma: a Felhasználó elképzelése rögzítve (`D23`–`D30`, 2026-10-08)
- [x] `Q9` — a `local` konténer élettartama → tartós tár, a keret igény szerint indítja és leállítja, ciklusonkénti kulcs és alap-scan (`D26`, 2026-10-08)
- [x] `Q10` — a `.alespec-env/` tartalma → (a): a keret gépi, nem titkos beállításai, a hitelesítő adat a `.alespec-secrets/`-be (`D24`, 2026-10-08)
- [x] `Q11` — közös vagy projektenkénti `local` konténer → (a): projektenként, címkével (`D28`, 2026-10-08)
- [x] `Q12` — a meglévő telepítések átállása → (b): nincs automatikus átállás, érthető hiba a kézi lépésekkel (`D31`, 2026-10-08)
- [x] a javaslatként álló `D20`, `D21`, `D32` elfogadva (2026-10-08)
- [x] a Sonar második próbája (a `D26` modellje, 2.7) és a quick-flow méret-terve (`D33`) (2026-10-08)
- [x] a telepített `as-quick-flow` mérete a kör elején: HU 443 / EN 445 (2026-10-08)
- [x] a csomagok és az elfogadási próbák véglegesítése (5., 6.), a végrehajtási utasítás (8.) (2026-10-08)
- [x] `Q13`–`Q16` lezárva, a `D35`, `D39` elfogadva (8.–10. téma) (2026-10-08)
- [x] a csomagok (`P9`), a próbák (16.–19.) és a végrehajtási utasítás kiegészítve a 8.–10. témával (2026-10-08)
- [x] a doksi-terv oldalanként (9. szakasz, `D40`) és a meta-prompt szabálya (`D41`, `P10`) (2026-10-08)
- [x] a `D42`, `D43` elfogadva (2026-10-08)
- [x] konzisztencia-ellenőrzés: a `D26` / `P8` alap-scanje klónra javítva, a hatókör 11.–12. pontja, a `D19` a 14. próbába, új 24. próba a szöveg-szabályokra (2026-10-08)
- [x] a fejléc `Végrehajtásra kész`, az állapot-tábla újragenerálva (2026-10-08)

## C. Végrehajtás (a Felhasználó jelére)

- [x] a fejléc `Végrehajtás alatt` (az első csomag commitjában)
- [x] `P7` — az átnevezések (`.alespec-secrets/`, `as-project-setup`) — 12. próba zöld (4 platform × HU/EN, a régi `as-00-init-project` eltűnik), a 13. próba titok-része zöld (2026-10-08)
- [x] `P5` — apró leletek — az 5., 6., 22. próba és a 14. próba `D19`-része zöld, HU és EN (26/26) (2026-10-08)
- [x] `P1` — a körblokk — az 1.–4. próba és a 23. próba `round-log` / `failed-validation` része zöld, HU és EN (48/48) (2026-10-08)
- [x] `P4` — a megállás és a drift — a 7., 8. próba és a 24. próba `D13`-része zöld, HU és EN (12/12) (2026-10-08)
- [x] `P2` — a kód-fixer — a 10. élő próba zöld a harmadik futásra (két próba-lelet javítva), headless `claude` CLI-vel (2026-10-08)
- [x] `P3` — a hibaág — a 24. próba `D7`/`D8`-része zöld (10/10), a quick-flow 443 / 445; a 9. élő próba fut, az eredménye a `P6` naplósorában (2026-10-08)
- [x] `P6` — a záró üzenet — a 11., 16. próba és a 23. próba `06`-része zöld a telepített HU és EN példányon (50/50); a 24. próba `D21`-része zöld; a 9. élő próba zöld (2026-10-08)
- [x] `P8` — a Sonar modellje
- [x] `P9` — a deploy-lánc és a cél-környezet konfigurációja
- [x] `P10` — a meta-prompt doksi-szabálya
- [x] a doksi minden „kötelező” sora (9.1–9.3) a csomagjával; a söprés (21. próba)
- [x] az elfogadási próbák (6.)

## D. Beolvasztás

- [x] `main`-be olvasztás, az állapot-tábla újragenerálva (`chore: improvement-status`)
