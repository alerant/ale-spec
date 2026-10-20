# Cycle 01: Szöveg slug-gá alakítása (`slugify`) — Plan

**Státusz:** `Task írásra kész`
**Kód-terv kapu:** analyze-gate-check --plan-code-only — PASS, 0 Must fix (2026-10-12)
**Kapu:** analyze-gate-check --plan-only — PASS, 0 Must fix (2026-10-12)

## Cél és megközelítés

A `textkit` csomag egyetlen modulja (`src/textkit/__init__.py`) egy új, tiszta, a szabványos könyvtáron kívül semmit nem használó `slugify(text: str) -> str` függvényt kap, amelyet a modul `__all__` listája exportál. A megvalósítás a spec három lépését követi, egy-egy kifejezéssel: `str.lower()` (kisbetűsítés), egy előre fordított `re` minta (`[^a-z0-9]+`) cseréje egyetlen `-` karakterre (minden összefüggő, nem `a`–`z` / `0`–`9` sorozat — szóköz, írásjel, kötőjel, aláhúzás, vezérlőkarakter, minden nem ASCII karakter), végül `str.strip("-")` a kezdő és záró kötőjelekre. Az üres eredmény (üres bemenet vagy csak elválasztókból álló bemenet) nem külön ág: a csere és a levágás eredményeként áll elő. A `normalize_space` és a `word_count` nem változik. A transzliteráció, a választható elválasztó, a hosszkorlát és a nem `str` bemenet kezelése a spec szerint a cikluson kívül marad.

### Architektúra a ciklusban

A projekt nem ír elő architektúrát (`conventions.md` `## Architektúra`: `nincs előírás`); a ciklus a következő modulokat érinti: `src/textkit/__init__.py` (a `textkit` csomag egyetlen modulja — új függvény és bővített `__all__`). A hívási lánc egylépéses: a hívó `from textkit import slugify` → `slugify(text)` → `str`; a függvény nem hív más `textkit` függvényt, és állapotot nem tart (a lefordított regex-minta modulszintű konstans). Kivételt `str` bemenetre nem dob, hibaág nincs.

## Érintett komponensek

| Fájl | Változás jellege | Mi változik |
|---|---|---|
| `src/textkit/__init__.py` | meglévő fájl bővítése | `import re`, új modulszintű `_SLUG_SEPARATOR` konstans, új `slugify` függvény, az `__all__` bővítése (`src/textkit/__init__.py:3`) — `[P-SLUGIFY]` |
| `tests/test_textkit.py` | meglévő fájl bővítése | a `slugify` egységtesztjei ebbe a meglévő fájlba kerülnek, nem új tesztfájlba; a teszt-oldali tervet (szekció és forgatókönyvek) a `03b-write-test-plan` készíti |

Dokumentáció-felderítés: a projektben a `README.md` az egyetlen leírás (a könyvtár rövid leírása és a teszt-futtatás parancsa); függvénylistát nem tartalmaz, ezért a ciklus nem módosítja. `docs/` mappa és diagram nincs; a `docs-generated/` a `08-doc-sync` hatásköre.

## Környezeti koordináták

**Cél-környezet:** `local`

A ciklus egy könyvtár-függvény: szolgáltatás, hálózat, port, URL, felhasználó és titok nincs. Az egyetlen futtatási környezet a fejlesztő gépe, a repo gyökeréből.

### Telepítés

**Telepítést érint:** no — egy könyvtár, amely sosem települ (`conventions.md`: `Deploy állapota: not-needed`); csak a `src/textkit/__init__.py` forrása változik, telepítési leíró, konfigurációs kulcs és titok nincs.

### Komponensek és elérhetőségek

| Komponens | Repo útvonal / image | Base URL | Port(ok) | Health endpoint | Indítás (szó szerinti parancs) | Leállítás / takarítás |
|---|---|---|---|---|---|---|
| `textkit` (könyvtár) | `src/textkit/` | — | — | — | — (nincs futó folyamat; import a repo gyökeréből: `PYTHONPATH=src python3 -c 'from textkit import slugify; print(slugify("Hello, World!"))'` → `hello-world`) | — |

### REST hívások — másolható példák

| Hívás | Ige + endpoint | Fejlécek | Kérés-body | Elvárt válasz | Kinyert érték |
|---|---|---|---|---|---|
| — | — | — | — | — | — |

_Nincs REST hívás: a ciklus könyvtár-függvényt ad, hálózati interfész nélkül._

### Teszt- és API-userek

| User / client | Jelszó / credential | Hol érvényes | Szerep / scope / client-id | Mire használjuk |
|---|---|---|---|---|
| — | — | — | — | — |

### Egyéb paraméterek

| Paraméter | Érték | Hol / mikor kell |
|---|---|---|
| Python verzió | `python3`, 3.10+ (`conventions.md` `## Tech stack`) | minden futtatáshoz |
| Munkakönyvtár | a repo gyökere | minden parancs innen fut |
| Egységteszt-futtatás | `python3 -m unittest discover -s tests -v` | a teljes egységteszt-készlet (`unit` kategória, lokális) |

### Hálózati és hozzáférési előfeltételek

Nincsenek — VPN, proxy, registry és klaszter-hozzáférés nem kell.

## Tervezett módosítások

### [P-SLUGIFY] A `slugify` függvény a `textkit` nyilvános API-jában

- **Érintett fájlok:** `src/textkit/__init__.py` (a `__all__` sora: `src/textkit/__init__.py:3`; a függvények: `src/textkit/__init__.py:6-13`)
- **Réteg:** —
- **Cél és indoklás:** a `textkit` használója egy `from textkit import slugify` importtal és egy `slugify(text)` hívással bármely szövegből URL-barát, csak `a`–`z`, `0`–`9` és `-` karakterből álló, kötőjellel nem kezdődő és nem végződő, dupla kötőjelet nem tartalmazó slugot kap (üres vagy csak elválasztókból álló bemenetre `""`-t), kivétel nélkül — mert ma a könyvtárban nincs ilyen függvény, és minden hívónak saját szabályt kell írnia a szöveg URL-részletté alakítására. A meglévő `normalize_space` és `word_count` érintetlen marad. (Definition of done: DoD-01, DoD-02, DoD-03, DoD-04, DoD-05, DoD-06, DoD-07)
- **Változás részletei:**
  1. A modul elejére, a docstring után: `import re`.
  2. Az `__all__` bővítése a meglévő nevek megtartásával, ebben a sorrendben:
     ```python
     __all__ = ["normalize_space", "word_count", "slugify"]
     ```
  3. Új modulszintű, privát konstans (nem exportált): `_SLUG_SEPARATOR = re.compile(r"[^a-z0-9]+")` — a kisbetűsített szöveg minden összefüggő, nem `a`–`z` / `0`–`9` sorozatára illeszkedik (a nem ASCII betűkre is, mert a karakterosztály explicit ASCII-tartomány).
  4. Új nyilvános függvény a `word_count` után, ezzel a szignatúrával és viselkedéssel:
     ```python
     def slugify(text: str) -> str:
         """Turn the text into a lowercase, hyphen-separated, URL-friendly slug."""
         return _SLUG_SEPARATOR.sub("-", text.lower()).strip("-")
     ```
     A lépések sorrendje kötött: ① `text.lower()` → ② `_SLUG_SEPARATOR.sub("-", …)` → ③ `.strip("-")`. A docstring angol, a meglévő kód szokása szerint (`src/textkit/__init__.py:7`, `src/textkit/__init__.py:12`).
  5. Nem változik: `normalize_space` (`src/textkit/__init__.py:6-8`), `word_count` (`src/textkit/__init__.py:11-13`), a modul docstringje.
- **Interfész:** új export `textkit.slugify(text: str) -> str`; a `textkit.__all__` értéke `["normalize_space", "word_count", "slugify"]`. Bemenet–kimenet példák (a spec viselkedésének konkrét értékei):

  | Bemenet | Kimenet |
  |---|---|
  | `"Hello, World!"` | `"hello-world"` |
  | `"  --A  b-- "` | `"a-b"` |
  | `""` | `""` |
  | `"!!!"` | `""` |
  | `"Café au lait"` | `"caf-au-lait"` |

- **Hibaágak:** `str` bemenetre nincs (a `lower`, a `sub` és a `strip` minden `str`-re értelmezett). Nem `str` bemenetre a viselkedés nem része a szerződésnek; a függvény nem ellenőrzi a típust.

### [P-TEST-SLUGIFY] A `slugify` egységtesztjei a `tests/test_textkit.py`-ban

- **Érintett fájlok:** `tests/test_textkit.py` (meglévő tesztfájl bővítése — teszt-artefaktum)
- **Réteg:** —
- **Cél és indoklás:** a `slugify` spec szerinti viselkedését (`TC-01`–`TC-05`), a nyilvános exportját (`TC-06`) és a meglévő API változatlanságát (`TC-07`) automata egységteszt bizonyítsa, a meglévő tesztek mellett, ugyanabban a fájlban — mert a DoD-01–DoD-08 bizonyítéka a teljes egységteszt-készlet zöld futása. (Definition of done: DoD-01, DoD-02, DoD-03, DoD-04, DoD-05, DoD-06, DoD-07, DoD-08)
- **Változás részletei:** az import sor `from textkit import normalize_space, slugify, word_count  # noqa: E402` lesz, mellé `import textkit  # noqa: E402`; új `SlugifyTest` és `PublicApiTest` osztály a `WordCountTest` után; a `NormalizeSpaceTest` és a `WordCountTest` változatlan. A tesztfüggvények és az elvárt értékek: `Teszt specifikáció` → `Unit tesztek`.

## Új függőségek

Nincs új függőség (a `re` a Python szabványos könyvtárának része).

## Konfiguráció és build változások

Nincs konfigurációs változás: új env-változó, konfigurációs fájl, build- vagy konténer-módosítás nincs.

| Paraméter | Honnan jön (alapérték / fájl / env) | Lokális futás | Unit/integrációs teszt | Konténer / compose | Dev deploy | Ha hiányzik | Hatás | Igazoló teszt |
|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | — |

## Schema Artifaktumok

Nincs séma-artefaktum: a ciklus nem vezet be REST endpointot, cache-kulcsot, üzenettípust vagy DB-sémát.

| Artefaktum | Típus | Fájl | Státusz |
|---|---|---|---|
| — | — | — | — |

## Fordított lefedettség

| Terv-képesség / szekció | Spec-forrás (követelmény vagy `DoD-NN`) |
|---|---|
| `[P-SLUGIFY]` a `slugify` függvény és az `__all__` bővítése | DoD-01, DoD-02, DoD-03, DoD-04, DoD-05, DoD-06, DoD-07 |
| `[P-TEST-SLUGIFY]` a `slugify` egységtesztjei a `tests/test_textkit.py`-ban | DoD-01, DoD-02, DoD-03, DoD-04, DoD-05, DoD-06, DoD-07, DoD-08 |
| `[P-TEST-STRATEGY]` tesztszintek, mockolás, futtatás | DoD-08 |
| `[P-TEST-SLUGIFY-SPEC]` a `slugify` egységtesztjeinek specifikációja | DoD-01, DoD-02, DoD-03, DoD-04, DoD-05, DoD-06, DoD-07, DoD-08 |

_A DoD-08 (a teljes egységteszt-készlet zöld futása) bizonyítéka teszt-oldali: a `03b-write-test-plan` fedi le._

## Tesztelési stratégia

### [P-TEST-STRATEGY] Tesztszintek, mockolás, futtatás

A ciklus egyetlen tiszta, állapotmentes könyvtár-függvényt ad (`textkit.slugify`), ezért **minden teszt egységteszt**: a Python 3 szabványos `unittest`-je (`conventions.md` `## Teszt keretrendszer`), a meglévő `tests/test_textkit.py` fájl bővítésével (új tesztfájl nem jön létre). Mock nincs és nem kell: a függvény nem hív hálózatot, fájlrendszert vagy más `textkit` függvényt.

- **Unit:** a spec öt bemenet → kimenet párja (`TC-01`–`TC-05`), a nyilvános API (`TC-06`) és a meglévő API változatlansága (`TC-07`) — mind a `tests/test_textkit.py`-ban, a `SlugifyTest` és a `PublicApiTest` osztályban.
- **Integráció:** nincs — a függvénynek nincs együttműködő modulja.
- **E2E:** nincs külön E2E szint. A könyvtárnak nincs felhasználói folyamata, szolgáltatása vagy interfésze; a végponttól végpontig tartó elfogadás a teljes egységteszt-készlet zöld futása a nyilvános `from textkit import …` importon keresztül (`DoD-08`, `TS-08`). Az E2E teszt-stratégia döntése: **nincs E2E infrastruktúra** (`conventions.md`: `E2E infrastruktúra: nincs`), a felhasználó megadott válasza szerint („a tesztek a projekt `unit` kategóriájával futnak, lokálisan") — rögzítve: [plan-questions.md](./plan-questions.md) K02.
- **Futtatás:** a projekt `unit` kategóriája, lokálisan, a repo gyökeréből: `python3 -m unittest discover -s tests -v`.
- **Hatókör-címke:** minden forgatókönyv `[local]`: a futtatás a fejlesztő gépén, a repo gyökeréből történik, távoli komponens nincs. REST hívás nincs, ezért REST-naplózó közös fixture és címke-regisztráció sem kell (a `unittest` nem ismer markert; a címke nélküli teszt alapértéke `local`).
- **`specs/test-conventions.md`:** még nem létezik — nincs átvehető visszatérő teszt-elvárás vagy recept; a ciklus a meglévő tesztinfrastruktúrából (`tests/test_textkit.py`, `unittest`) dolgozik.
- **`docs-generated/test-description.md`:** nem létezik — a meglévő tesztek leltára a `Regressziós érintettség` táblában, közvetlenül a `tests/test_textkit.py`-ból áll.

### Teszt-forgatókönyvek

**Dimenzió-leltár (TD1).** A hat dimenzióból a ciklusban egy releváns: az **5. bemeneti osztály**. Értékei: (a) vegyes kis- és nagybetű + írásjel/szóköz-sorozat, (b) kezdő/záró elválasztó-sorozat + belső többszörös elválasztó, (c) üres bemenet, (d) csak elválasztókból álló bemenet, (e) nem ASCII betűt tartalmazó bemenet. Ehhez jön két nem-bemeneti ellenőrzés: (f) a nyilvános API (export) és (g) a meglévő API változatlansága, valamint (h) a teljes készlet zöld futása (`DoD-08`). A többi dimenzió nem releváns: 1. példányszám/konkurencia — tiszta függvény, állapot nélkül; 2. kiinduló állapot — nincs tár; 3. életciklus-sáv — nincs; 4. erőforrás-hatókör — nincs; 6. sorrend/időzítés — a hívások egymástól függetlenek.
**Szorzat:** 5 bemeneti osztály + 2 API-ellenőrzés + 1 készlet-futás = **8 forgatókönyv** (`TS-01`–`TS-08`). Összevonás nincs: minden bemeneti osztály más kódút-tulajdonságot bizonyít (csere, levágás, üres eredmény, nem ASCII karakter).

**Megfigyelési négyes (TD2) a ciklusban.** *Közvetlen válasz:* a `slugify` visszatérési értéke (`repr`-rel kiírva, hogy az üres szöveg is látsszon). *Számolt mellékhatás:* nem értelmezhető — a függvény tiszta, kimenő hívást, naplót, rekordot nem hoz létre; számolható érték helyette a kimenet hossza és a kötőjelek száma, ahol ez a bizonyíték része. *Közvetlenül olvasott állapot:* a `textkit.__all__` lista szó szerinti értéke (`TS-06`, `TS-07`) és a kimenet karakterkészlete. *Negatív kontroll:* ami NEM történhet meg — kezdő/záró kötőjel, dupla kötőjel, megmaradt nem ASCII karakter, kivétel, a meglévő függvények megváltozott eredménye.

Minden lépés a repo gyökeréből fut; a `PYTHONPATH=src` a `src/textkit/` csomagot teszi importálhatóvá (ugyanazt teszi a tesztfájl a `sys.path` beszúrásával).

#### TS-01 [local] — Kisbetűsítés és írásjel+szóköz sorozat cseréje  (DoD-01, DoD-02)

**Mit tesztelünk:** a `"Hello, World!"` bemenetből a nagybetűk kisbetűvé válnak, a `", "` (vessző + szóköz) sorozat pontosan egy kötőjellé, a záró `!` pedig nem hagy kötőjelet — az eredmény `"hello-world"`; ez bizonyítja a DoD-01 kisbetűsítését és a DoD-02 sorozat-cseréjét.
**Előfeltétel:** a repo gyökerében állunk, a `[P-SLUGIFY]` implementálva; `python3` 3.10+ elérhető. Más előfeltétel nincs.

| # | Lépés | Hívás | Elvárt eredmény |
|---|---|---|---|
| 1 | közvetlen válasz | `PYTHONPATH=src python3 -c 'from textkit import slugify; print(repr(slugify("Hello, World!")))'` | a kimenet pontosan `'hello-world'` |
| 2 | negatív kontroll: nincs nagybetű, dupla vagy szélső kötőjel | `PYTHONPATH=src python3 -c 'from textkit import slugify; s = slugify("Hello, World!"); print(s == s.lower(), "--" in s, s.startswith("-"), s.endswith("-"))'` | `True False False False` |
| 3 | kimenet-tulajdonság: csak `[a-z0-9-]` | `PYTHONPATH=src python3 -c 'import re; from textkit import slugify; print(bool(re.fullmatch(r"[a-z0-9-]*", slugify("Hello, World!"))))'` | `True` |
| 4 | automata teszt | `python3 -m unittest discover -s tests -p test_textkit.py -k test_lowercases_and_collapses_punctuation -v` | `Ran 1 test`, a záró sor `OK`, az exit kód `0` |

**Takarítás:** nincs — a lépések fájlt és állapotot nem hoznak létre.

#### TS-02 [local] — Kezdő és záró elválasztók levágása, belső sorozat összevonása  (DoD-02, DoD-03)

**Mit tesztelünk:** a `"  --A  b-- "` bemenet elején és végén álló szóköz- és kötőjel-sorozatból nem marad kötőjel, a belső kétszeres szóköz pontosan egy kötőjellé válik, az eredmény `"a-b"`; ez bizonyítja a DoD-02 összevonását és a DoD-03 szélső-kötőjel tilalmát, és a kimenet idempotens.
**Előfeltétel:** a repo gyökerében állunk, a `[P-SLUGIFY]` implementálva.

| # | Lépés | Hívás | Elvárt eredmény |
|---|---|---|---|
| 1 | közvetlen válasz | `PYTHONPATH=src python3 -c 'from textkit import slugify; print(repr(slugify("  --A  b-- ")))'` | a kimenet pontosan `'a-b'` |
| 2 | számolt érték: egyetlen kötőjel | `PYTHONPATH=src python3 -c 'from textkit import slugify; print(slugify("  --A  b-- ").count("-"))'` | `1` |
| 3 | negatív kontroll: nincs szélső kötőjel | `PYTHONPATH=src python3 -c 'from textkit import slugify; s = slugify("  --A  b-- "); print(s.startswith("-"), s.endswith("-"))'` | `False False` |
| 4 | idempotencia | `PYTHONPATH=src python3 -c 'from textkit import slugify; s = slugify("  --A  b-- "); print(slugify(s) == s)'` | `True` |
| 5 | automata teszt | `python3 -m unittest discover -s tests -p test_textkit.py -k test_strips_leading_and_trailing_separators -v` | `Ran 1 test`, a záró sor `OK`, az exit kód `0` |

**Takarítás:** nincs.

#### TS-03 [local] — Üres bemenet  (DoD-04)

**Mit tesztelünk:** üres szövegre a `slugify` kivétel nélkül üres szöveget ad vissza (`""`), nem `None`-t és nem `"-"`-t; ez bizonyítja a DoD-04 első felét.
**Előfeltétel:** a repo gyökerében állunk, a `[P-SLUGIFY]` implementálva.

| # | Lépés | Hívás | Elvárt eredmény |
|---|---|---|---|
| 1 | közvetlen válasz és típus | `PYTHONPATH=src python3 -c 'from textkit import slugify; r = slugify(""); print(repr(r), type(r).__name__)'` | `'' str` |
| 2 | negatív kontroll: nincs kivétel | `PYTHONPATH=src python3 -c 'from textkit import slugify; slugify(""); print("no-exception")'; echo "exit=$?"` | `no-exception`, majd `exit=0` |
| 3 | automata teszt | `python3 -m unittest discover -s tests -p test_textkit.py -k test_empty_input -v` | `Ran 1 test`, a záró sor `OK`, az exit kód `0` |

**Takarítás:** nincs.

#### TS-04 [local] — Csak írásjelekből álló bemenet  (DoD-04)

**Mit tesztelünk:** ha a bemenetben (`"!!!"`) nincs egyetlen `a`–`z` / `0`–`9` karakter sem, az eredmény üres szöveg (`""`), nem `"-"` — a csere egy kötőjelet ad, amit a levágás eltávolít; ez bizonyítja a DoD-04 második felét.
**Előfeltétel:** a repo gyökerében állunk, a `[P-SLUGIFY]` implementálva.

| # | Lépés | Hívás | Elvárt eredmény |
|---|---|---|---|
| 1 | közvetlen válasz | `PYTHONPATH=src python3 -c 'from textkit import slugify; print(repr(slugify("!!!")))'` | `''` |
| 2 | számolt érték: a kimenet hossza | `PYTHONPATH=src python3 -c 'from textkit import slugify; print(len(slugify("!!!")))'` | `0` |
| 3 | negatív kontroll: nem `"-"` és nincs kivétel | `PYTHONPATH=src python3 -c 'from textkit import slugify; print(slugify("!!!") != "-")'; echo "exit=$?"` | `True`, majd `exit=0` |
| 4 | automata teszt | `python3 -m unittest discover -s tests -p test_textkit.py -k test_only_punctuation -v` | `Ran 1 test`, a záró sor `OK`, az exit kód `0` |

**Takarítás:** nincs.

#### TS-05 [local] — Nem ASCII betű elválasztóként  (DoD-05)

**Mit tesztelünk:** a `"Café au lait"` bemenetben az `é` nem marad meg és nem íródik át `e`-re, hanem a szomszédos szóközzel együtt egyetlen kötőjellé válik — az eredmény `"caf-au-lait"`; ez bizonyítja a DoD-05-öt (transzliteráció nincs).
**Előfeltétel:** a repo gyökerében állunk, a `[P-SLUGIFY]` implementálva; a terminál UTF-8 kódolású (a `python3 -c` argumentum az `é` karaktert U+00E9-ként adja át).

| # | Lépés | Hívás | Elvárt eredmény |
|---|---|---|---|
| 1 | közvetlen válasz | `PYTHONPATH=src python3 -c 'from textkit import slugify; print(repr(slugify("Café au lait")))'` | a kimenet pontosan `'caf-au-lait'` |
| 2 | negatív kontroll: nincs átírás, nincs megmaradt nem ASCII karakter | `PYTHONPATH=src python3 -c 'from textkit import slugify; s = slugify("Café au lait"); print("cafe" in s, s.isascii(), "é" in s)'` | `False True False` |
| 3 | számolt érték: két kötőjel (az `é`+szóköz sorozat egy kötőjel) | `PYTHONPATH=src python3 -c 'from textkit import slugify; print(slugify("Café au lait").count("-"))'` | `2` |
| 4 | automata teszt | `python3 -m unittest discover -s tests -p test_textkit.py -k test_non_ascii_letter_is_separator -v` | `Ran 1 test`, a záró sor `OK`, az exit kód `0` |

**Takarítás:** nincs.

#### TS-06 [local] — A `slugify` a nyilvános API része  (DoD-06)

**Mit tesztelünk:** a `from textkit import slugify` import sikerül, a `"slugify"` név szerepel a `textkit.__all__` listában, és a `from textkit import *` csillag-import is elérhetővé teszi; ez bizonyítja a DoD-06-ot.
**Előfeltétel:** a repo gyökerében állunk, a `[P-SLUGIFY]` implementálva.

| # | Lépés | Hívás | Elvárt eredmény |
|---|---|---|---|
| 1 | import | `PYTHONPATH=src python3 -c 'from textkit import slugify; print(callable(slugify))'; echo "exit=$?"` | `True`, majd `exit=0` |
| 2 | közvetlenül olvasott állapot: `__all__` | `PYTHONPATH=src python3 -c 'import textkit; print(textkit.__all__)'` | pontosan `['normalize_space', 'word_count', 'slugify']` |
| 3 | csillag-import | `PYTHONPATH=src python3 -c 'from textkit import *; print(slugify("A B"))'` | `a-b` |
| 4 | automata teszt | `python3 -m unittest discover -s tests -p test_textkit.py -k test_slugify_is_exported -v` | `Ran 1 test`, a záró sor `OK`, az exit kód `0` |

**Takarítás:** nincs.

#### TS-07 [local] — Regresszió: a meglévő függvények változatlanok  (DoD-07)

**Mit tesztelünk:** a ciklus után a `normalize_space` és a `word_count` meglévő egységtesztjei (4 teszt) változatlanul zölden futnak, a két függvény ugyanazt adja, mint a ciklus előtt, és mindkét név szerepel a `textkit.__all__`-ban; ez bizonyítja a DoD-07-et.
**Előfeltétel:** a repo gyökerében állunk, a `[P-SLUGIFY]` implementálva; a `NormalizeSpaceTest` és a `WordCountTest` osztály tartalma nem változott.

| # | Lépés | Hívás | Elvárt eredmény |
|---|---|---|---|
| 1 | meglévő tesztek | `python3 -m unittest discover -s tests -p test_textkit.py -k NormalizeSpaceTest -k WordCountTest -v` | `Ran 4 tests`, a záró sor `OK`, az exit kód `0` |
| 2 | közvetlen válasz: a meglévő függvények | `PYTHONPATH=src python3 -c 'from textkit import normalize_space, word_count; print(repr(normalize_space("  a \t b\n\nc  ")), word_count("one two  three"))'` | `'a b c' 3` |
| 3 | közvetlenül olvasott állapot: a régi nevek az `__all__`-ban | `PYTHONPATH=src python3 -c 'import textkit; print("normalize_space" in textkit.__all__, "word_count" in textkit.__all__)'` | `True True` |
| 4 | automata teszt | `python3 -m unittest discover -s tests -p test_textkit.py -k test_existing_names_still_exported -v` | `Ran 1 test`, a záró sor `OK`, az exit kód `0` |

**Takarítás:** nincs.

#### TS-08 [local] — A teljes egységteszt-készlet zölden fut  (DoD-08)

**Mit tesztelünk:** a projekt teljes egységteszt-készlete — a 4 meglévő és a 7 új teszt, összesen 11 — hiba és kihagyás nélkül zölden fut a `unit` kategória parancsával; ez bizonyítja a DoD-08-at, és ez a ciklus végponttól végpontig tartó elfogadása.
**Előfeltétel:** a repo gyökerében állunk, a `[P-SLUGIFY]` és a `[P-TEST-SLUGIFY]` implementálva.

| # | Lépés | Hívás | Elvárt eredmény |
|---|---|---|---|
| 1 | teljes készlet | `python3 -m unittest discover -s tests -v` | `Ran 11 tests`, a záró sor `OK`, az exit kód `0` |
| 2 | negatív kontroll: nincs hiba, bukás, kihagyás | `python3 -m unittest discover -s tests -v 2>&1 \| grep -cE '\.\.\. (ERROR\|FAIL\|skipped)'` | `0` |

**Takarítás:** nincs.

### Gépi futtatási tábla

| Kategória | Típus | Előfeltétel | Parancs | Eredményfájl | Formátum | Takarítás | Környezet | Fázis | Előkészítés |
|---|---|---|---|---|---|---|---|---|---|
| unit | gyors | — | `python3 -m unittest discover -s tests -v` | — | text | — | local | implement, validate | — |

A kategória a `conventions.md` `**Teszt-kategóriák:** unit` szótárából való, a parancs a projekt-szintű futtatási tábla `unit` sorával azonos. Eredményfájl nincs: a `unittest` nem ír gépi riportot (`conventions.md` `## Teszt-riportolás`: riport-generálás nem kötelező), a bizonyíték a konzol-kimenet (`Ran N tests` / `OK`) és az exit kód — ezért a formátum `text`. Más kategória szándékosan nincs: integrációs, E2E, `package-smoke` és `sandbox` sor nem kell (könyvtár, futó szolgáltatás és telepítés nélkül; `Telepítést érint: no`).

### E2E infrastruktúra

- **Az E2E szint:** nincs — a felhasználó döntése és a `conventions.md` (`E2E infrastruktúra: nincs`) szerint; a ciklus könyvtár-függvényt ad, futó szolgáltatás nélkül. Konténer, compose-fájl, mock-szerver nem kell, ezért a konténerizálási szabály tárgytalan.
- **Futó szolgáltatások:** nincsenek.
- **Mockolás:** nincs.
- **Környezet-felkészítés (TP3):**
  1. **Hitelesítés / token:** nincs — a teszt nem hív hálózatot.
  2. **Stack indítása:** nincs; a futtatás előfeltétele csak a `python3` (3.10+): `python3 --version` → `Python 3.10` vagy újabb.
  3. **Egyedi komponens build/deploy:** nincs — a modul forrásból importálható (a tesztfájl a `src/` mappát a `sys.path` elejére teszi; kézi hívásnál `PYTHONPATH=src`).
  4. **Seed / kiinduló állapot:** nincs.
  5. **Hálózati hozzáférés:** nem kell (VPN, proxy, registry nélkül).
  6. **Sorrend:** a repo gyökerébe lépés → `python3 --version` → `python3 -m unittest discover -s tests -v`.
- **Leállítás / takarítás:** nincs — a futás nem hagy hátra folyamatot; a `__pycache__/` mappák a `.gitignore` hatókörébe tartoznak, törlésük nem szükséges.

### Regressziós érintettség

| Tesztfájl / E2E script | Miért érintett |
|---|---|
| `tests/test_textkit.py` — `NormalizeSpaceTest` (`test_collapses_runs`, `test_empty`) | a fájl bővül: az import sora `from textkit import normalize_space, slugify, word_count`-ra változik, és új `import textkit` sor kerül mellé; a `src/textkit/__init__.py` modul (`import re`, `__all__`) változik — a két teszt tartalma nem változik, zöld futásuk a DoD-07 bizonyítéka (`TS-07`) |
| `tests/test_textkit.py` — `WordCountTest` (`test_counts_words`, `test_empty`) | ugyanaz, mint fent: közös modul és közös tesztfájl; a tartalom nem változik, zöld futásuk a DoD-07 bizonyítéka (`TS-07`) |

## Teszt specifikáció

### [P-TEST-SLUGIFY-SPEC] A `slugify` egységtesztjei

Minden teszt egységteszt (`unittest`), mock nélkül; integrációs és E2E teszt nincs (indoklás: `Tesztelési stratégia`). A tesztek a meglévő `tests/test_textkit.py` fájlba kerülnek, két új osztályban: `SlugifyTest` (bemenet → kimenet) és `PublicApiTest` (export és a meglévő API).

**Teszt-azonosítók (TI1):** forgatókönyvek `TS-01`–`TS-08`, teszt-esetek `TC-01`–`TC-07`, ciklus-szinten folytonosan. A `TC-NN` számozás egyezik a spec `TC-01`–`TC-07` eseteivel. Minden `TC-NN` önállóan futtatható a `-k <tesztfüggvény-név>` szűrővel.

### Spec-lefedettség

| Spec-forrás | Plan teszteset(ek) | Szint |
|---|---|---|
| spec `TC-01` — kisbetűsítés és sorozat-csere (`"Hello, World!"` → `"hello-world"`) | `TS-01`, `TC-01` | unit |
| spec `TC-02` — kezdő és záró elválasztók levágása (`"  --A  b-- "` → `"a-b"`) | `TS-02`, `TC-02` | unit |
| spec `TC-03` — üres bemenet (`""` → `""`) | `TS-03`, `TC-03` | unit |
| spec `TC-04` — csak írásjelek (`"!!!"` → `""`) | `TS-04`, `TC-04` | unit |
| spec `TC-05` — nem ASCII betű elválasztóként (`"Café au lait"` → `"caf-au-lait"`) | `TS-05`, `TC-05` | unit |
| spec `TC-06` — nyilvános API | `TS-06`, `TC-06` | unit |
| spec `TC-07` — regresszió: a meglévő függvények változatlanok | `TS-07`, `TC-07` | unit |
| spec `E2E szint` — a teljes egységteszt-készlet zöld futása | `TS-08` | unit (teljes készlet) |
| DoD-01 | `TS-01`, `TC-01` | unit |
| DoD-02 | `TS-01`, `TS-02`, `TC-01`, `TC-02` | unit |
| DoD-03 | `TS-02`, `TC-02` | unit |
| DoD-04 | `TS-03`, `TS-04`, `TC-03`, `TC-04` | unit |
| DoD-05 | `TS-05`, `TC-05` | unit |
| DoD-06 | `TS-06`, `TC-06` | unit |
| DoD-07 | `TS-07`, `TC-07` | unit |
| DoD-08 | `TS-08` | unit (teljes készlet) |

A spec bemenet → elvárt kimenet táblája szó szerint:

| # | Bemenet | Elvárt kimenet | Mit mutat |
|---|---|---|---|
| 1 | `"Hello, World!"` | `"hello-world"` | kisbetűsítés, írásjel + szóköz sorozata egy kötőjel, záró írásjel levágva |
| 2 | `"  --A  b-- "` | `"a-b"` | kezdő/záró szóköz- és kötőjel-sorozat levágva, belső sorozat egy kötőjel |
| 3 | `""` | `""` | üres bemenet |
| 4 | `"!!!"` | `""` | csak írásjelekből álló bemenet |
| 5 | `"Café au lait"` | `"caf-au-lait"` | a nem ASCII betű elválasztó, és a szomszédos szóközzel egy sorozatot alkot |

### Életciklus

| Szint | Mikor írjuk | Mikor futtatjuk | Mit blokkol |
|---|---|---|---|
| Unit | az implementáció ELŐTT (`[RED]`) | minden commitnál; a 06 dev-hurkában és a 07 validálásában | a RED→GREEN ciklust és a ciklus lezárását |
| Integráció | — (nincs) | — | — |
| E2E | — (nincs; a teljes unit készlet zöld futása helyettesíti, `TS-08`) | a 07 validálásában | a ciklus lezárását |

### Unit tesztek

#### `tests/test_textkit.py` (bővítés)

**Mit ellenőriz:** a `textkit.slugify` a spec szerinti slugot adja minden bemeneti osztályra — kisbetűsít, minden nem `[a-z0-9]` sorozatot pontosan egy kötőjellé cserél, a szélső kötőjeleket levágja, üres/csak-elválasztó bemenetre `""`-t ad, a nem ASCII betűt elválasztóként kezeli —, a függvény a nyilvános API része, és a meglévő `normalize_space` / `word_count` változatlan (DoD-01–DoD-08).
**Futtatás:** Python 3 `unittest` — `python3 -m unittest discover -s tests -p test_textkit.py -v` (egy eset: `python3 -m unittest discover -s tests -p test_textkit.py -k <tesztfüggvény-név> -v`)
**Fixture-ök és tesztadat:** — (a bemenetek a tesztfüggvényekben literálként állnak; fixture-fájl, mock és seed nincs)
**Teszt-esetek:** `SlugifyTest.test_lowercases_and_collapses_punctuation` → `TC-01`, `TS-01` 4. lépés · `SlugifyTest.test_strips_leading_and_trailing_separators` → `TC-02`, `TS-02` 5. lépés · `SlugifyTest.test_empty_input` → `TC-03`, `TS-03` 3. lépés · `SlugifyTest.test_only_punctuation` → `TC-04`, `TS-04` 4. lépés · `SlugifyTest.test_non_ascii_letter_is_separator` → `TC-05`, `TS-05` 4. lépés · `PublicApiTest.test_slugify_is_exported` → `TC-06`, `TS-06` 4. lépés · `PublicApiTest.test_existing_names_still_exported` → `TC-07`, `TS-07` 4. lépés · a meglévő `NormalizeSpaceTest.test_collapses_runs`, `NormalizeSpaceTest.test_empty`, `WordCountTest.test_counts_words`, `WordCountTest.test_empty` → `TC-07`, `TS-07` 1. lépés · a teljes fájl → `TS-08`
**Előfeltétel:** nincs külső előfeltétel; env-változó nem kell (a fájl a `src/` mappát maga teszi a `sys.path`-ra: `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))`).

**A fájl változásai:**
- az import sor: `from textkit import normalize_space, slugify, word_count  # noqa: E402`, és mellé `import textkit  # noqa: E402`;
- a `NormalizeSpaceTest` és a `WordCountTest` változatlan;
- új `SlugifyTest(unittest.TestCase)` és `PublicApiTest(unittest.TestCase)` osztály a `WordCountTest` után, az `if __name__ == "__main__":` blokk előtt.

| TC-ID | Mit ellenőriz | Forgatókönyv | Bemenet | Elvárt kimenet |
|---|---|---|---|---|
| TC-01 | a nagybetűk kisbetűvé válnak, és a `", "` sorozat pontosan egy kötőjel, a záró `!` nem hagy kötőjelet (DoD-01, DoD-02) | `test_lowercases_and_collapses_punctuation` | `slugify("Hello, World!")` | `assertEqual(…, "hello-world")` |
| TC-02 | a kezdő/záró szóköz- és kötőjel-sorozatból nem marad kötőjel, a belső kétszeres szóköz egy kötőjel (DoD-02, DoD-03) | `test_strips_leading_and_trailing_separators` | `slugify("  --A  b-- ")` | `assertEqual(…, "a-b")` |
| TC-03 | üres bemenetre kivétel nélkül üres szöveg az eredmény (DoD-04) | `test_empty_input` | `slugify("")` | `assertEqual(…, "")` |
| TC-04 | csak írásjelekből álló bemenetre az eredmény `""`, nem `"-"` (DoD-04) | `test_only_punctuation` | `slugify("!!!")` | `assertEqual(…, "")` |
| TC-05 | az `é` nem marad meg és nem íródik át, a szomszédos szóközzel egy kötőjel lesz (DoD-05) | `test_non_ascii_letter_is_separator` | `slugify("Café au lait")` | `assertEqual(…, "caf-au-lait")` |
| TC-06 | a `slugify` importálható a csomagból, és a neve a `textkit.__all__`-ban van (DoD-06) | `test_slugify_is_exported` | `textkit.__all__`; `textkit.slugify` | `assertIn("slugify", textkit.__all__)` és `assertIs(textkit.slugify, slugify)` |
| TC-07 | a meglévő nevek a `textkit.__all__`-ban maradnak; a meglévő 4 teszt változatlanul zöld (DoD-07) | `test_existing_names_still_exported` | `textkit.__all__` | `assertIn("normalize_space", textkit.__all__)` és `assertIn("word_count", textkit.__all__)` |

Hibaág nincs: `str` bemenetre a függvény nem dob kivételt (HTTP státusz és errorCode nem értelmezett — könyvtár-függvény). A nem `str` bemenet a spec szerint nem része a szerződésnek, ezért teszt sem készül rá.

### Integrációs tesztek

Nincsenek — a `slugify` nem működik együtt más modullal, adatbázissal vagy szolgáltatással.

### E2E tesztek

Nincsenek — a könyvtárnak nincs felhasználói felülete, futó szolgáltatása és hálózati interfésze; a végponttól végpontig tartó elfogadás a `TS-08` (teljes egységteszt-készlet).

## Végrehajtási sorrend

1. `[RED]` A `tests/test_textkit.py` bővítése (`[P-TEST-SLUGIFY]`): az import sor, a `SlugifyTest` (`TC-01`–`TC-05`) és a `PublicApiTest` (`TC-06`, `TC-07`) — futtatva bukik (`ImportError: cannot import name 'slugify'`), mert a függvény még nincs.
2. `[GREEN]` A `src/textkit/__init__.py` módosítása (`[P-SLUGIFY]`): `import re`, `__all__` bővítés, `_SLUG_SEPARATOR`, `slugify`.
3. `[CHECK]` Az új tesztek egyenként (`TC-01`–`TC-07`, a `-k` szűrővel), majd a `TS-01`–`TS-07` kézi lépései.
4. `[CHECK]` A teljes készlet: `python3 -m unittest discover -s tests -v` → `Ran 11 tests`, `OK` (`TS-08`, DoD-08).

Telepítő lépés nincs (nem-lokális kategória nincs). Körkörös függőség nincs; minden RED lépés megelőzi a GREEN lépést.

## Ellenőrzési stratégia

- `python3 -m unittest discover -s tests -p test_textkit.py -k test_lowercases_and_collapses_punctuation -v` → `TC-01`
- `python3 -m unittest discover -s tests -p test_textkit.py -k test_strips_leading_and_trailing_separators -v` → `TC-02`
- `python3 -m unittest discover -s tests -p test_textkit.py -k test_empty_input -v` → `TC-03`
- `python3 -m unittest discover -s tests -p test_textkit.py -k test_only_punctuation -v` → `TC-04`
- `python3 -m unittest discover -s tests -p test_textkit.py -k test_non_ascii_letter_is_separator -v` → `TC-05`
- `python3 -m unittest discover -s tests -p test_textkit.py -k test_slugify_is_exported -v` → `TC-06`
- `python3 -m unittest discover -s tests -p test_textkit.py -k test_existing_names_still_exported -v` → `TC-07`
- `python3 -m unittest discover -s tests -p test_textkit.py -k NormalizeSpaceTest -k WordCountTest -v` → a meglévő tesztek (`TS-07`)
- `python3 -m unittest discover -s tests -v` → a teljes készlet (`TS-08`, a 07 validálás is ezt futtatja)

TypeScript nincs a ciklusban, typecheck parancs nem kell.

## Kockázatok és döntési pontok

- **`str.lower()` és nem ASCII karakterek:** egyes nem ASCII karakterek kisbetűsítve ASCII betűt adnak (például a Kelvin-jel `K` → `k`, a `İ` → `i` + kombináló pont). A spec a kisbetűsítést a csere elé teszi, ezért a terv ezt a sorrendet követi; a kimenet-tulajdonságok (csak `a`–`z`, `0`–`9`, `-`) így is teljesülnek, mert a csere a kisbetűsítés után fut.
- **Csak nem latin betűkből álló bemenet:** üres slugot ad (például cirill cím) — a spec tudatos döntése (transzliteráció nincs); a hívó kezeli az üres eredményt.
- **Idempotencia:** a kimenet csak `[a-z0-9-]` karakterből áll, kötőjellel nem kezdődik és nem végződik, dupla kötőjelet nem tartalmaz, ezért egy újabb `slugify` hívás nem változtat rajta.
- **Folyamat-döntés (K01):** a ciklus kicsi (egy függvény), de a teljes flow-ban marad — rögzítve a [plan-questions.md](./plan-questions.md) K01 kérdésében.
- **Nem ASCII karakter a kézi lépésekben (teszt-oldali kockázat):** a `TS-05` kézi parancsa az `é`-t `\u00e9` escape-pel adja át, így a terminál kódolásától független; a `tests/test_textkit.py` UTF-8 forrásként a `"Café au lait"` literált közvetlenül tartalmazhatja (a Python 3 forrás alapértelmezett kódolása UTF-8).
- **A verzió léptetése:** nincs `MAJOR` jel (új export, eltávolítás és törő változás nincs) — a normál `MINOR` lépés érvényes.

### Döntések és egyszerűbb alternatívák

| Döntés | Választott megoldás | Elvetett egyszerűbb alternatíva | Miért nem elég |
|---|---|---|---|
| nincs ilyen döntés | — | — | — |
