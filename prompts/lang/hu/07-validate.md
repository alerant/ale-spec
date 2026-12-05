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
**Újravalidálás:** Újravalidálás a `dev-test/failed-validation-01.md` bedolgozása után (`drift-03`). _(csak egy hibaleírás bedolgozása utáni validálásban — a `round-log.py open --revalidation` írja, a kör döntésének első mondatába is)_

_Teljes kör: minden teszt, a statikus ellenőrzések, teljes kódreview, a Definition of done és a végén a tesztek átnézése — PASS ilyen körből adható. Gyors kör: egy javítás után csak a gyors tesztek, a bukott elem és a javítás review-ja fut. Segédkód-kör: ha a ciklusban nincs termék-változás (csak tesztelési segédkód változott), csak a gyors tesztek futnak — ebből is adható PASS. Egy validálásban legfeljebb három javítási kísérlet van._

---

## Kör 1 — YYYY-MM-DD HH:MM — teljes kör — FAIL

**Indító:** a 07-validate első futása | a N. javítás után | megerősítő kör | egy megszakadt futás folytatása
**Riport-mappa:** `test-report/validate/round-01/`

### Teszt lépések

_Mit mutat ez a táblázat: a kör lépéseit a végrehajtás sorrendjében — mi futott, és egy szóval és egy mondattal az eredménye. A tételek a következő táblázatban állnak._

| # | Idő | Lépés | Mit futtatott | Eredmény |
|---|---|---|---|---|
| 1 | 10:32 | Teszt-kategória: `unit` (local · implement, validate) | `run-tests.py … --type gyors` | ✓ minden gyors teszt átment — 43 passed / 0 failed / 0 skipped |
| 2 | 10:33 | a `validate_scan` pluginjai | `plugin-run.py --point validate_scan --round-dir …/round-01` | ✓ a lint, a függőség-ellenőrzés és a kódelemzés (`01-sonar-local`: a Quality Gate átment, blokkoló találat nincs) zöld |
| 3 | 10:41 | kódreview | `as-reviewer` — a teljes diff (`main…cycle-07`) | ✗ a review blokkoló tételt talált — lásd a Megállapításokat |
| 4 | — | nehéz tesztek | — | kihagyva — a statikus réteg bukott |
| 5 | — | Teszt-kategória: `rest-e2e` (remote · validate, dev-test) | — | kihagyva — nincs VPN ebben a körben |
| 6 | 10:42 | teszt-riportok ellenőrzése | `report-gate-check.py … --report-subdir test-report/validate/round-01` | ✓ minden előírt riport elkészült — `unit-report.html` (88 KB) |
| 7 | 10:42 | Definition of done | `dod-check.py … --apply` | ✗ nem minden pont teljesül — lásd a Megállapításokat |
| 8 | — | a tesztek átnézése | — | kihagyva — a kör nem zöld (csak a zöld teljes kör végén fut) |

_Az eredmény-cella előbb a következtetést mondja ki, utána jön — ha kell — a technikai részlet; egy kilépő kód önmagában nem eredmény. Egy lépés egy sor: ami még fut, „elindult, még fut", és a befejezéskor ez a sor íródik felül._

### Megállapítások

_Mit mutat ez a táblázat: a kör minden találatát és az állapotát a kör lezárásakor — `új`: ez a kör találta; `nyitva`: egy korábbi körből átjött, és most is bukik; `lezárult`: egy korábbi körben javítva, ez a kör igazolta; `nem javítjuk`: tudatos döntés, indokkal._

| Azonosító | Súlyosság | Mi a baj | Állapot |
|---|---|---|---|
| MF-01 | Must fix | a `verifyToken()` a lejárt kulcsot érvényesnek fogadja el — `src/auth.ts:42` ([review](round-01/code-review.md)) | új |
| MF-02 | Must fix | … ([review](round-01/code-review.md)) | új |
| SG-01 | Suggested | a hibaüzenet két helyen ismétlődik — `src/auth.ts:80` ([review](round-01/code-review.md)) | új |
| NH-01 | Nice to have | … ([review](round-01/code-review.md)) — nem javítjuk: a ciklus hatókörén kívül esik | nem javítjuk |
| DoD-03 | Must fix | a `/verify` végpont válaszából hiányzik a `correlationId` | új |

_Minden találat ide kerül: a review tételei és a tesztek átnézésének tételei (`TMF-NN` …; rövid mondat és link a kör review-jára, illetve a `test-review.md`-re — a teljes leírás ott áll), a bukott tesztek, a bukott statikus ellenőrzések és a nem teljesült DoD-pontok (teljes leírással). Az `Állapot` a kör lezárásakor érvényes, és a javítás után nem íródik át; egy későbbi körben ugyanez a tétel `nyitva — egymás után 2. bukás` (ha még bukik) vagy `lezárult — <mi változott>` (ha ez a kör igazolta). A számláló csak a `nyitva` sorokon áll._

### Definition of done

| ID | Eredmény | Indoklás |
|---|---|---|
| DoD-01 | ✓ | a token-csere 200-at ad a `<scope>` scope-pal |
| DoD-03 | ✗ | a válaszból hiányzik a `correlationId` |

### Teszt-riportok

- A kör mappájába került riportok mérettel (vagy: mi hiányzik). _Gyors körben az ellenőrzés kimarad; a ténylegesen elkészült gyors-teszt riportokat ilyenkor is sorold fel._

### Tasks elvégzettsége

- Minden task `[x]`: ✓ / ✗ (ha ✗: az elvégzetlen taskok felsorolása)

### Javított tételek

_Mit mutat ez a táblázat: a kör után futott javítást tételenként — mi változott, és melyik fájlban. A fájllistát a gép a ténylegesen változott fájlokkal veti össze; hogy a javítás sikerült-e, a következő kör `lezárult` állapota mutatja._

| Tétel | Mi változott | Fájlok |
|---|---|---|
| DoD-03 | a `correlationId` a válasz fejlécébe kerül | `src/verify.ts` |
| MF-01 | a lejárat ellenőrzése a `verifyToken()`-be került | `src/auth.ts` |
| MF-02 | … | `src/auth.ts`, `src/auth.test.ts` |
| SG-01 | a hibaüzenet egy helyen áll | `src/auth.ts` |

_A sort a javító ágens tételenkénti jelentéséből a `round-log.py fix` írja; a `Fájlok` oszlopot az írás-hatókör kapu tényleges `changed` halmaza ellen ellenőrzi — a nem tételhez kötött változás egy `egyéb` sor, indokkal._

### A kör döntése

_Mit mutat ez a szakasz: miért indul új kör, miért állt meg vagy zárult a validálás — és ha volt javítás, ki javított, és mit mondtak a javítás utáni kapuk._

FAIL → javítás (N/3), utána gyors kör. Javította: as-implement-fixer, as-review-fixer. A javítás utáni kapuk: írás-hatókör CLEAN, szerződés-integritás CLEAN. | PASS → a javítások beváltak, a státuszok `Kész`-re váltanak. | Megállt — elfogyott a három javítási kísérlet, vagy nem javítható eset jött ([melyik]) → emberi döntés kell, hibaleírás: `failed-validation-NN.md`.

---

## Kör 2 — YYYY-MM-DD HH:MM — gyors kör — FAIL

_(ugyanaz a szerkezet; a lépés-táblában a nehéz tesztek sora „kihagyva — gyors kör", a statikus ellenőrzésekből csak a bukott sor fut, a review csak az előző kör nyitott tételeit nézi)_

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

<!-- ANCHOR:dev-deploy-megerosites -->
> *"A ciklus a telepítést érinti (`<a teljesülő feltétel>`), a terv döntése `igen` (a telepítés kipróbálása a validálásban), és a projekt a validálásban dev deployt kér. **Mit:** a ciklus kódja, `<a ciklus-címke, pl. 1.4.0-cycle-07-a1b2c3d>`. **Hova:** `<cél-környezet>` — a közös dev-környezet, a futó példány felülíródik. **Parancs:** `<a build és deploy parancs szó szerint>`. **A hurok köreiben** egy bukás után a javított kód **újra települ**, külön kérdés nélkül; a `<visszaállító parancs>` csak a hurok megállásakor fut, zöld végén a példány marad. Telepíthetem?"*
>
> *Választás: **telepítés** (a futás végéig érvényes) · **nem** (a validálás nem indul; ha a projekt a validálásban nem kér dev deployt: `Dev deploy a validálásban: no — <indok>`, parancs: `/as-project-setup deploy`)*

<!-- ANCHOR:zaro-uzenet -->
5. Jelezd:
   **A záró üzenet:** a fázis saját mondata, utána a `phase-commit.py` kimenete — ez a hívás **commitol is** (a *Fázis-záró commit* szabályai szerint: írási határ, titok-védelem, `cycle-status.md`, a commit a pontos üzenettel, önellenőrzés), és a kimenete végén a záró farok áll: futtasd, és **szó szerint** add tovább; utána semmi. A farok a commit sorát, a következő lépés leírásának linkjét, a `/clear` felszólítást és a parancsot adja, ebben a sorrendben:

   > *"Validálás sikeres. Folytathatjuk a 8. lépéssel: dokumentáció szinkron (08-doc-sync)."*

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase 07 --cycle specs/cycle-NN-<cycle-name>
   ```

   _Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben:_
   > `Commit: <azonosító> — <üzenet>`
   > <doc-link:`/as-doc-sync`|skills-and-agents#as-doc-sync>
   > *Az új fázis megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:*
   > ```
   > /as-doc-sync input: @specs/cycle-NN-<cycle-name>
   > ```

<!-- ANCHOR:megallas-folytatas-uzenet -->
> **[VALIDATE · <a megállás oka> · javítási kísérlet N/3]**
> *"A validálás megállt, emberi döntés kell: <a megállás oka egy mondatban — elfogyott a három javítási kísérlet / melyik nem javítható eset / a drift-korlát / a PR körében egy drift-javaslat vár döntésre / a hívó nem engedett javítást>. Amit a hurok próbált: <egy mondat>. A teendőt egy hibaleírás rögzíti: `test-report/<mappa>/failed-validation-NN.md` — a hiba valószínűleg a(z) <javasolt fázis> fázisban van, mert <indok>. A tervezési dokumentumok státuszához nem nyúltam, és tervezési fázisba nem küldelek vissza: a terv és a spec hibája mechanikus javítás vagy drift. <egy-két mondat arról, mit kell figyelembe venni>. A folyamat onnan a szokásos úton tér vissza ide (teljes flow: 06 → 07; quick-flow ciklusban: a quick-flow 3. fázisa → `/as-validate-quick-flow`)."*

Utána a `phase-commit.py` kimenete (ez a hívás commitol is, a *Fázis-záró commit* szerint), **szó szerint** — a parancsot a script a hibaleírás `<field:f_fv_phase>` mezőjéből választja (drift-javaslatnál és a drift-korlátnál nincs parancs, hanem a döntés kimondása):

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase 07 --cycle specs/cycle-NN-<cycle-name> --result stop --failure-description specs/cycle-NN-<cycle-name>/test-report/<mappa>/failed-validation-NN.md
```

_Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben:_
> `Commit: <azonosító> — <üzenet>`
> *<doc-link:megállási út|self-healing-loops#failed-validation>*
> *Futtass egy `/clear` parancsot, majd folytasd így:*
> ```
> /as-implement input: @specs/cycle-NN-<cycle-name>/test-report/validate/failed-validation-NN.md
> ```
>
> _A parancs a javasolt fázisé: kód → `/as-implement` · generált dokumentáció → `/as-doc-sync` · quick-flow ciklusban (`tasks.md` vagy a kód) → `/as-quick-flow` · a PR körének drift-javaslata → a felhasználó dönt a `drift-NN`-ről; jóváhagyás után helyben `/as-validate input: @specs/cycle-NN-<cycle-name>` viszi végig · a drift-korlát → **nincs parancs**: a nyitott spec-kérdést (melyik `DoD-NN` / spec-mondat, és mi a két lehetséges döntés) adod a felhasználónak döntésre — nem az `/as-implement`-et · környezeti hiba → nincs fázis: a hiba elhárítása után `/as-validate input: @specs/cycle-NN-<cycle-name>` (quick-flow ciklusban `/as-validate-quick-flow`)._
> **A válasz végén: kattintható link a hibaleírásra és a `validation-report.md`-re.**

<!-- ANCHOR:validate-task-sablon -->
# Javítási munkalista — cycle-NN-<cycle-name>, N. kör

**Riport:** `../validation-report.md` — N. kör
**Javítási kísérlet:** N/3
**Állapot:** <n> nyitott · <n> kész

_A kör bukott tételei, amelyeket ez a javítás javít: minden `Must fix`, és a javításra kiválasztott `Suggested` / `Nice to have`. A listát az orchestrátor írja; a javító ágens csak a saját tételei pipáját és az `Állapot` sort írja, az ellenőrző futásait pedig ugyanennek a mappának a `check-log.md`-jébe naplózza. A `tasks.md`-be nem kerül javítás. Egy lezárt kör listája nem íródik át._

- [ ] **MF-01** · kódreview · Must fix · javító: `as-review-fixer`
      **Mi a baj:** <a kör táblájának mondata — a teljes leírás: `code-review.md`, az azonosító alatt>
      **Hol:** `src/auth.ts:42`
      **Bizonyíték:** `code-review.md`
      **Ellenőrzés:** `<a parancs, amely a javítást igazolja — szó szerint>`
- [ ] **DoD-03** · elfogadási feltétel · Must fix · javító: `as-implement-fixer`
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
**Kiváltó ok:** <`ellenőrzött` — a bizonyíték-mappában egy ellenőrző parancs kimenete vagy egy kódhely igazolja | `feltevés` — még nincs ellenőrizve>
**Ellenőrzés módja:** <`ellenőrzött`-nél: a futtatott ellenőrző parancs naplója a bizonyíték-mappában (pl. `diag/deploy-snapshot.md`, `repro.log`), vagy `fájl:sor`; `feltevés`-nél: mivel ellenőrizhető>
**Előzmény:** <`failed-validation-MM.md` — ha ez egy korábbi leírás bedolgozása utáni újabb bukás; egyébként `—`>
**Az előzmény oka ennél a bukásnál:** <`ugyanaz` | `más ok` | `nem vizsgált` — ha van előzmény; az ok nem öröklődik, ki kell mondani; előzmény nélkül `—`>
**Készült:** <ÉÉÉÉ-HH-NN ÓÓ:PP>

## Mi bukott

<teljes mondatokban, a ciklust nem ismerő olvasónak is érthetően: melyik teszt, ellenőrzés vagy elfogadási feltétel nem teljesült, és mit mutatott — `fájl:sor` hivatkozással, a bizonyíték fájljára mutató relatív linkkel>

## Miért állt meg a javító hurok

<a megállás oka egy-két mondatban: elfogyott a három javítási kísérlet; a PR körében tartalmi változás kellene (drift-javaslat, emberi döntésre); a drift-korlát (egy negyedik drift kellene); környezeti hiba; emberi döntés kell>

## Mit próbált a hurok, és miért nem sikerült

<kísérletenként egy pont: mit változtatott, és mi lett az eredménye — ha nem volt javítási kísérlet, mondd ki, miért>

## Melyik fázisban lehet a hiba, és miért

<a javasolt fázis indoklása: kód → `06` (csak kódszintű döntésnél) · generált dokumentáció → `08` · tartalmi változás a PR körében → a drift-javaslat · quick-flow ciklusban a `tasks.md` · környezet vagy a drift-korlát → nincs fázis (a drift-korlátnál a nyitott spec-kérdés a felhasználó döntése). A terv és a spec hibája nem ide tartozik: az mechanikus javítás vagy drift; egy `[spec-ütközés: …]` jelölésű nyitott tétel mellett a fázis nem lehet `06`. Tervezési fázist (`02`, `03a`, `03b`) a hibaleírás nem címez — egy megjegyzésben sem>

## Hogyan folytasd

<`feltevés` oknál az első lépés: „Előbb az ok ellenőrzése: <a parancs vagy a megnézendő kódhely>” — csak utána a javító parancs. `ellenőrzött` oknál a pontos belépő parancs, például:>
```
/as-implement input: @specs/cycle-NN-<cycle-name>/test-report/validate/failed-validation-NN.md
```
<egy-két mondat arról, mit kell figyelembe venni>

## Bedolgozás és lezárás

<A kódhibát (`06`) és a generált dokumentáció eltérését (`08`) az a fázis dolgozza be, amelyiket a fenti paranccsal futtatod, és a lezárásakor a státuszt `Bedolgozva (<fázis>)`-ra írja; a drift-javaslatról a felhasználó dönt. A leírást annak az ellenőrzésnek a következő zöld futása zárja le (`Lezárva`), amelyik létrehozta. Ha helyette újra bukás jön, ez a leírás `Bedolgozva` marad, és új sorszámú leírás készül, amely erre hivatkozik. A sorszám a mappán belül folyamatos, és nem hasznosul újra.>
