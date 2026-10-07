<!--
  A `07-validate` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/07-validate.md#<horgony>`.
  A blokkok SZÓ SZERINT kerültek ide — ne fogalmazd át, ne egységesítsd.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:validation-report-sablon -->
# Validálási riport — cycle-NN-<cycle-name>

**Jelenlegi státusz:** folyamatban | PASS | FAIL (megállt)
**Körök száma:** N
**Utolsó frissítés:** YYYY-MM-DD HH:MM

_Teljes kör: minden teszt, a statikus ellenőrzések, teljes kódreview, a Definition of done és a végén a tesztek átnézése — PASS csak ilyen körből adható. Gyors kör: egy javítás után csak a gyors tesztek, a bukott elem és a javítás review-ja fut. Egy validálásban legfeljebb három javítási kísérlet van._

---

## Kör 1 — YYYY-MM-DD HH:MM — teljes kör — FAIL

**Indító:** a 07-validate első futása | a N. javítás után | megerősítő kör | egy megszakadt futás folytatása
**Riport-mappa:** `test-report/validate/round-01/`

### Lépések (végrehajtási sorrendben)

| # | Idő | Lépés | Mit futtatott | Eredmény |
|---|---|---|---|---|
| 1 | 10:32 | Teszt-kategória: `unit` (local · implement, validate) | `run-tests.py … --type gyors` | ✓ minden gyors teszt átment — 43 passed / 0 failed / 0 skipped |
| 2 | 10:33 | statikus ellenőrzések | `static-checks.py --round-dir …/round-01` | ✓ a lint és a függőség-ellenőrzés zöld, a Sonar-elemzés elindult |
| 3 | 10:34 | Sonar minőségi kapu | `sonar-gate.py --out …/round-01/sonar-report.md` | ✓ a kapu átment — blokkoló találat nincs (MINOR: 3) |
| 4 | 10:41 | kódreview | `reviewer` — a teljes diff (`main…cycle-07`) | ✗ 2 Must fix, 1 Suggested — lásd a Megállapításokat |
| 5 | — | nehéz tesztek | — | kihagyva — a statikus réteg bukott |
| 6 | — | Teszt-kategória: `rest-e2e` (remote · validate, dev-test) | — | kihagyva — nincs VPN ebben a körben |
| 7 | 10:42 | teszt-riportok ellenőrzése | `report-gate-check.py … --report-subdir test-report/validate/round-01` | ✓ minden előírt riport elkészült — `unit-report.html` (88 KB) |
| 8 | 10:42 | Definition of done | `dod-check.py … --apply` | ✗ egy pont nem teljesül: DoD-03 |
| 9 | — | a tesztek átnézése | — | kihagyva — a kör nem zöld (csak a zöld teljes kör végén fut) |

_Az eredmény-cella előbb a következtetést mondja ki, utána jön — ha kell — a technikai részlet; egy kilépő kód önmagában nem eredmény. Egy lépés egy sor: ami még fut, „elindult, még fut", és a befejezéskor ez a sor íródik felül._

### Megállapítások

| Azonosító | Súlyosság | Mi a baj | Mi lett vele |
|---|---|---|---|
| MF-01 | Must fix | a `verifyToken()` a lejárt kulcsot érvényesnek fogadja el — `src/auth.ts:42` ([review](round-01/code-review.md)) | javítva ebben a körben — egymás után 1. bukás |
| MF-02 | Must fix | … ([review](round-01/code-review.md)) | javítva ebben a körben — egymás után 1. bukás |
| SG-01 | Suggested | a hibaüzenet két helyen ismétlődik — `src/auth.ts:80` ([review](round-01/code-review.md)) | javítva ebben a körben |
| NH-01 | Nice to have | … ([review](round-01/code-review.md)) | nem javítjuk — a ciklus hatókörén kívül esik |
| DoD-03 | Must fix | a `/verify` végpont válaszából hiányzik a `correlationId` | javítva ebben a körben — egymás után 1. bukás |

_Minden találat ide kerül: a review tételei és a tesztek átnézésének tételei (`TMF-NN` …; rövid mondat és link a kör review-jára, illetve a `test-review.md`-re — a teljes leírás ott áll), a bukott tesztek, a bukott statikus ellenőrzések és a nem teljesült DoD-pontok (teljes leírással). A `Mi lett vele` egyike: javítva ebben a körben · nyitva · nem javítjuk, indokkal; a `Must fix` tételnél azt is mutatja, hányadszor bukik egymás után._

### Definition of done

| ID | Eredmény | Indoklás |
|---|---|---|
| DoD-01 | ✓ | a token-csere 200-at ad a `<scope>` scope-pal |
| DoD-03 | ✗ | a válaszból hiányzik a `correlationId` |

### Teszt-riportok

- A kör mappájába került riportok mérettel (vagy: mi hiányzik). _Gyors körben az ellenőrzés kimarad; a ténylegesen elkészült gyors-teszt riportokat ilyenkor is sorold fel._

### Tasks elvégzettsége

- Minden task `[x]`: ✓ / ✗ (ha ✗: az elvégzetlen taskok felsorolása)

### Javítás

- **A munkalista:** `round-01/validate-task.md` — 1. javítási kísérlet a háromból
- **Javító ágensek:** `implement-fixer` 10:45 — a tételei: DoD-03; `review-fixer` 10:52 — a tételei: MF-01, MF-02, SG-01
- **A javítás:** „a lejárat ellenőrzése a `verifyToken()`-be került; a `correlationId` a válasz fejlécébe kerül"
- **Írás-hatókör és szerződés-integritás:** ✓ a javítás csak a kódhoz és a saját kör-mappájához nyúlt, tesztet nem gyengített
  _(vagy: ✗ — az `auth.spec.ts` egy ellenőrzése lazább lett → visszaállítva, a hurok megállt, hibaleírás: `failed-validation-01.md`)_

### A kör döntése

FAIL → javítás (N/3), utána gyors kör. | PASS → a javítások beváltak, a státuszok `Kész`-re váltanak. | Megállt — elfogyott a három javítási kísérlet, vagy nem javítható eset jött ([melyik]) → emberi döntés kell, hibaleírás: `failed-validation-NN.md`.

---

## Kör 2 — YYYY-MM-DD HH:MM — gyors kör — FAIL

_(ugyanaz a szerkezet; a lépés-táblában a nehéz tesztek és a Sonar sora „kihagyva — gyors kör", a review csak az előző kör nyitott tételeit nézi)_

---

## Kör 3 — YYYY-MM-DD HH:MM — teljes kör — PASS

_(megerősítő kör: minden lépés lefutott)_

---

## Összegzés

- **Végeredmény:** PASS — 3 kör után
- **Körök:** 3 összesen — ebből 2 teljes, 1 gyors
- **Újrafuttatott elemek:** `auth.spec.ts > refresh token rotation` (2 kör), `DoD-03` (2 kör)
- **Megállás / emberi beavatkozás:** nem volt _(vagy: a hibaleírás neve és a megállás oka)_
- **Ideiglenes környezeti módosítás:** [ha volt port-csere: melyik, és visszaállt-e]

<!-- ANCHOR:LC2-megallas-prefix -->
[VALIDATE · <Failed Item> · javítási kísérlet 3/3]      ← elfogyott a három javítási kísérlet
[VALIDATE · <Failed Item> · visszatérő hiba]             ← két javítás után is visszajött
[VALIDATE · <nem javítható eset>]                        ← a hurok javítás nélkül állt meg

<!-- ANCHOR:zaro-uzenet -->
4. Jelezd: *"Validálás sikeres. Folytathatjuk a 8. lépéssel: dokumentáció szinkron (08-doc-sync). Az új fázis megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:*
   > ```
   > /as-doc-sync input: @specs/cycle-NN-<cycle-name>
   > ```
   > <doc-link:`/as-doc-sync`|skills-and-agents#as-doc-sync>"*

<!-- ANCHOR:megallas-folytatas-uzenet -->
> **[VALIDATE · <a megállás oka> · javítási kísérlet N/3]**
> *"A validálás megállt, emberi döntés kell: <a megállás oka egy mondatban — elfogyott a három javítási kísérlet / melyik nem javítható eset / a drift-korlát / a PR körében egy drift-javaslat vár döntésre / a hívó nem engedett javítást>. Amit a hurok próbált: <egy mondat>. A teendőt egy hibaleírás rögzíti: `test-report/<mappa>/failed-validation-NN.md` — a hiba valószínűleg a(z) <javasolt fázis> fázisban van, mert <indok>. A tervezési dokumentumok státuszához nem nyúltam, és tervezési fázisba nem küldelek vissza: a terv és a spec hibája mechanikus javítás vagy drift. Futtass egy `/clear` parancsot, majd folytasd így:*
> ```
> /as-implement input: @specs/cycle-NN-<cycle-name>/test-report/validate/failed-validation-NN.md
> ```
> *<doc-link:megállási út|self-healing-loops#failed-validation>*
> *<egy-két mondat arról, mit kell figyelembe venni>. A folyamat onnan a szokásos úton tér vissza ide (teljes flow: 06 → 07; quick-flow ciklusban: a quick-flow 3. fázisa → `/as-validate-quick-flow`)."*
>
> _A parancs a javasolt fázisé: kód → `/as-implement` · generált dokumentáció → `/as-doc-sync` · quick-flow ciklusban (`tasks.md` vagy a kód) → `/as-quick-flow` · a PR körének drift-javaslata → a felhasználó dönt a `drift-NN`-ről; jóváhagyás után helyben `/as-validate input: @specs/cycle-NN-<cycle-name>` viszi végig · a drift-korlát → a felhasználó dönt (a ciklus nem konvergál) · környezeti hiba → nincs fázis: a hiba elhárítása után `/as-validate input: @specs/cycle-NN-<cycle-name>` (quick-flow ciklusban `/as-validate-quick-flow`)._
> **A válasz végén: kattintható link a hibaleírásra és a `validation-report.md`-re.**

<!-- ANCHOR:validate-task-sablon -->
# Javítási munkalista — cycle-NN-<cycle-name>, N. kör

**Riport:** `../validation-report.md` — N. kör
**Javítási kísérlet:** N/3
**Állapot:** <n> nyitott · <n> kész

_A kör bukott tételei, amelyeket ez a javítás javít: minden `Must fix`, és a javításra kiválasztott `Suggested` / `Nice to have`. A listát az orchestrátor írja; a javító ágens csak a saját tételei pipáját és az `Állapot` sort írja, az ellenőrző futásait pedig ugyanennek a mappának a `check-log.md`-jébe naplózza. A `tasks.md`-be nem kerül javítás. Egy lezárt kör listája nem íródik át._

- [ ] **MF-01** · kódreview · Must fix · javító: `review-fixer`
      **Mi a baj:** <a kör táblájának mondata — a teljes leírás: `code-review.md`, az azonosító alatt>
      **Hol:** `src/auth.ts:42`
      **Bizonyíték:** `code-review.md`
      **Ellenőrzés:** `<a parancs, amely a javítást igazolja — szó szerint>`
- [ ] **DoD-03** · elfogadási feltétel · Must fix · javító: `implement-fixer`
      **Mi a baj:** <a nem teljesült pont teljes leírása>
      **Hol:** <`fájl:sor`, ha ismert>
      **Bizonyíték:** `results.json`, a `dod-check.py` kimenete a kör lépés-táblájában
      **Ellenőrzés:** `<a parancs>`

<!-- ANCHOR:failed-validation-sablon -->
# Sikertelen validálás NN — cycle-NN-<cycle-name>

**Státusz:** Nyitott
**Ellenőrzés:** <a validálás a fejlesztő gépén (`test-report/validate/`) | a PR köre (`test-report/pr-validate/`) | a dev-teszt (`test-report/dev-test/`) | a generált dokumentáció kapuja a PR körében>
**Bizonyíték:** <a kör mappája, pl. `test-report/validate/round-03/`>
**Javasolt fázis:** <`06` | `08` | `drift-NN` — a PR körének drift-javaslata | quick-flow: `tasks.md` | nincs — környezeti hiba vagy a drift-korlát, ember dönt>
**Előzmény:** <`failed-validation-MM.md` — ha ez egy korábbi leírás bedolgozása utáni újabb bukás; egyébként `—`>
**Készült:** <ÉÉÉÉ-HH-NN ÓÓ:PP>

## Mi bukott

<teljes mondatokban, a ciklust nem ismerő olvasónak is érthetően: melyik teszt, ellenőrzés vagy elfogadási feltétel nem teljesült, és mit mutatott — `fájl:sor` hivatkozással, a bizonyíték fájljára mutató relatív linkkel>

## Miért állt meg a javító hurok

<a megállás oka egy-két mondatban: elfogyott a három javítási kísérlet; a PR körében tartalmi változás kellene (drift-javaslat, emberi döntésre); a drift-korlát (egy negyedik drift kellene); környezeti hiba; emberi döntés kell>

## Mit próbált a hurok, és miért nem sikerült

<kísérletenként egy pont: mit változtatott, és mi lett az eredménye — ha nem volt javítási kísérlet, mondd ki, miért>

## Melyik fázisban lehet a hiba, és miért

<a javasolt fázis indoklása: kód → `06` · generált dokumentáció → `08` · tartalmi változás a PR körében → a drift-javaslat · quick-flow ciklusban a `tasks.md` · környezet vagy a drift-korlát → nincs fázis. A terv és a spec hibája nem ide tartozik: az mechanikus javítás vagy drift>

## Hogyan folytasd

<a pontos belépő parancs, például:>
```
/as-implement input: @specs/cycle-NN-<cycle-name>/test-report/validate/failed-validation-NN.md
```
<egy-két mondat arról, mit kell figyelembe venni>

## Bedolgozás és lezárás

<A kódhibát (`06`) és a generált dokumentáció eltérését (`08`) az a fázis dolgozza be, amelyiket a fenti paranccsal futtatod, és a lezárásakor a státuszt `Bedolgozva (<fázis>)`-ra írja; a drift-javaslatról a felhasználó dönt. A leírást annak az ellenőrzésnek a következő zöld futása zárja le (`Lezárva`), amelyik létrehozta. Ha helyette újra bukás jön, ez a leírás `Bedolgozva` marad, és új sorszámú leírás készül, amely erre hivatkozik. A sorszám a mappán belül folyamatos, és nem hasznosul újra.>
