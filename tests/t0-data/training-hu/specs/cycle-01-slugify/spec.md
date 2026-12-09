# Cycle 01: Szöveg slug-gá alakítása (`slugify`)

**Státusz:** `Tervezésre kész`
**Referencia-implementáció:** —
**Kapu:** `analyze-gate-check --paths-only, --temp-only — PASS (2026-10-12)`

## Célkitűzés

A `textkit` könyvtár kapjon egy `slugify(text)` nyilvános függvényt, amely tetszőleges szövegből URL-barát, kisbetűs, kötőjellel tagolt slugot állít elő. A könyvtár használójának így nem kell saját szabályt írnia a szövegek URL-részletté alakítására.

## Architektúra / folyamat leírás

A ciklus egyetlen, külső függőség nélküli tiszta függvényt ad a `textkit` csomag meglévő nyilvános API-jához. Az átalakítás lépései, sorrendben:

```mermaid
graph LR
    A["bemenet<br/>(text)"] -->|① kisbetűsítés| B["kisbetűs szöveg"]
    B -->|② minden nem [a-z0-9]<br/>karaktersorozat → egy '-'| C["kötőjellel tagolt szöveg"]
    C -->|③ kezdő és záró<br/>kötőjelek levágása| D["slug<br/>(visszatérési érték)"]
```

## Komponensek és viselkedés

### `textkit.slugify(text)`

- **Bemenet:** egy szöveg (`str`), tetszőleges hosszú, üres is lehet.
- **Kimenet:** egy szöveg (`str`), a slug.
- **Elérhetőség:** a `textkit` csomag nyilvános API-jának része: `from textkit import slugify` működik, és a `slugify` név szerepel a csomag `__all__` listájában a meglévő `normalize_space` és `word_count` mellett.

**Viselkedés (a lépések sorrendje kötött):**

1. **Kisbetűsítés:** a bemenet minden betűje kisbetűvé alakul.
2. **Csere:** az ASCII kisbetűkön (`a`–`z`) és a számjegyeken (`0`–`9`) kívüli karakterek **minden összefüggő sorozata** — szóköz, írásjel, kötőjel, aláhúzás, tabulátor, sortörés és minden nem ASCII karakter, az ékezetes betűket is beleértve — **egyetlen** kötőjelre (`-`) cserélődik. Egy nem ASCII betű (például `é`) ennek a függvénynek nem betű, ezért elválasztóként viselkedik.
3. **Levágás:** az eredmény elejéről és végéről a kötőjelek lekerülnek.
4. **Üres eredmény:** üres bemenetre, illetve olyan bemenetre, amelyben nincs egyetlen `a`–`z` / `0`–`9` karakter sem (például csak írásjelek vagy csak szóközök), az eredmény az üres szöveg (`""`). Ez a 2–3. lépés következménye, nem külön ág.

**A kimenet tulajdonságai** (minden bemenetre):

- csak `a`–`z`, `0`–`9` és `-` karaktert tartalmaz;
- nem kezdődik és nem végződik kötőjellel;
- két kötőjel nem áll közvetlenül egymás mellett;
- egy már slug alakú szövegre a függvény ugyanazt a szöveget adja vissza (idempotens: `slugify(slugify(x)) == slugify(x)`).

**Hibakezelés:** `str` bemenetre a függvény nem dob kivételt — minden szöveghez tartozik eredmény (legrosszabb esetben `""`). Nem `str` bemenet viselkedése nem része a szerződésnek (lásd `Out of scope`).

**Meglévő viselkedés:** a `normalize_space` és a `word_count` viselkedése nem változik.

## Out of scope

- Ékezetes és egyéb nem ASCII betűk átírása ASCII-ra (transzliteráció, pl. `é` → `e`) — ezek a ciklusban elválasztóként viselkednek.
- Választható elválasztó karakter, maximális hossz, csonkolás, stop-szavak kiszűrése.
- Nem `str` típusú bemenet (pl. `None`, szám, `bytes`) kezelése, a hozzá tartozó hibaüzenet.
- A meglévő `normalize_space` és `word_count` függvények módosítása.
- Parancssori felület vagy bármilyen további nyilvános függvény.

## Hivatkozott fájlok

- [README.md](../../README.md) — a projekt rövid leírása.
- [roadmap.md](../roadmap.md) — a ciklus roadmap-bejegyzése (`Cycle 01`).

## Teszt specifikáció

A tesztek egységteszt szintűek: tiszta függvényről van szó, külső függőség és mock nélkül. A bemenet → elvárt kimenet párok:

| # | Bemenet | Elvárt kimenet | Mit mutat |
|---|---|---|---|
| 1 | `"Hello, World!"` | `"hello-world"` | kisbetűsítés, írásjel + szóköz sorozata egy kötőjel, záró írásjel levágva |
| 2 | `"  --A  b-- "` | `"a-b"` | kezdő/záró szóköz- és kötőjel-sorozat levágva, belső sorozat egy kötőjel |
| 3 | `""` | `""` | üres bemenet |
| 4 | `"!!!"` | `""` | csak írásjelekből álló bemenet |
| 5 | `"Café au lait"` | `"caf-au-lait"` | a nem ASCII betű elválasztó, és a szomszédos szóközzel egy sorozatot alkot |

**TC-01 — kisbetűsítés és sorozat-csere.** Bizonyítja, hogy a nagybetűk kisbetűvé válnak, és egy írásjelből és szóközből álló sorozat pontosan egy kötőjellé alakul (`DoD-01`, `DoD-02`).
- `slugify("Hello, World!")` → `"hello-world"` (1. sor).

**TC-02 — kezdő és záró elválasztók levágása, belső sorozat összevonása.** Bizonyítja, hogy a bemenet elején és végén álló szóköz- és kötőjel-sorozatból nem marad kötőjel, a belső kétszeres szóközből pedig egyetlen kötőjel lesz (`DoD-02`, `DoD-03`).
- `slugify("  --A  b-- ")` → `"a-b"` (2. sor).

**TC-03 — üres bemenet.** Bizonyítja, hogy üres szövegre a függvény kivétel nélkül üres szöveget ad (`DoD-04`).
- `slugify("")` → `""` (3. sor).

**TC-04 — csak írásjelekből álló bemenet.** Bizonyítja, hogy ha a bemenetben nincs `a`–`z` / `0`–`9` karakter, az eredmény üres szöveg, nem `"-"` (`DoD-04`).
- `slugify("!!!")` → `""` (4. sor).

**TC-05 — nem ASCII betű elválasztóként.** Bizonyítja, hogy egy ékezetes betű nem marad meg és nem íródik át, hanem a szomszédos szóközzel együtt egyetlen kötőjellé válik (`DoD-05`).
- `slugify("Café au lait")` → `"caf-au-lait"` (5. sor).

**TC-06 — nyilvános API.** Bizonyítja, hogy a függvény a csomag nyilvános API-jának része (`DoD-06`).
- `from textkit import slugify` sikeres, és `"slugify"` szerepel a `textkit.__all__` listában.

**TC-07 — regresszió: a meglévő függvények változatlanok.** Bizonyítja, hogy a ciklus nem rontotta el a meglévő nyilvános API-t (`DoD-07`).
- A `normalize_space` és a `word_count` meglévő egységtesztjei változatlanul zölden futnak, és a `textkit.__all__` továbbra is tartalmazza a `normalize_space` és a `word_count` nevet.

**E2E szint:** a ciklus könyvtár-függvényt ad, felhasználói folyamat, szolgáltatás vagy interfész nélkül; a végponttól végpontig tartó elfogadás itt a teljes egységteszt-készlet zöld futása a nyilvános importon keresztül (`DoD-08`).

_`specs/test-conventions.md` még nem létezik — nincs átvehető visszatérő teszt-elvárás, és nincs érvénytelenített baseline-tétel._

## Feltevések (jóváhagyandó)

Nincs feltevés — a viselkedést a roadmap-bejegyzés és a felhasználó által megadott példák teljesen meghatározzák.

## Kockázatok

- **Nem ASCII szövegek:** a transzliteráció hiánya miatt egy csak nem latin betűkből álló cím (pl. cirill vagy görög) üres slugot ad. Ez a ciklus tudatos döntése (lásd `Out of scope`); a hívónak kell kezelnie az üres eredményt.

## Ideiglenes szerkezetek

nincs ideiglenes szerkezet

## Definition of done

- [ ] **DoD-01** — `slugify("Hello, World!")` értéke `"hello-world"`: a nagybetűk kisbetűvé válnak.
      · _evidence:_ `TC-01 — kisbetűsítés és sorozat-csere`
- [ ] **DoD-02** — Az `a`–`z` / `0`–`9` tartományon kívüli karakterek minden összefüggő sorozata pontosan egy kötőjellé válik: `slugify("Hello, World!")` → `"hello-world"`, `slugify("  --A  b-- ")` → `"a-b"`.
      · _evidence:_ `TC-01 — kisbetűsítés és sorozat-csere; TC-02 — kezdő és záró elválasztók levágása`
- [ ] **DoD-03** — Az eredmény nem kezdődik és nem végződik kötőjellel: `slugify("  --A  b-- ")` → `"a-b"`.
      · _evidence:_ `TC-02 — kezdő és záró elválasztók levágása, belső sorozat összevonása`
- [ ] **DoD-04** — Üres és csak írásjelekből álló bemenetre az eredmény kivétel nélkül `""`: `slugify("")` → `""`, `slugify("!!!")` → `""`.
      · _evidence:_ `TC-03 — üres bemenet; TC-04 — csak írásjelekből álló bemenet`
- [ ] **DoD-05** — Egy nem ASCII betű elválasztóként viselkedik (nem marad meg és nem íródik át): `slugify("Café au lait")` → `"caf-au-lait"`.
      · _evidence:_ `TC-05 — nem ASCII betű elválasztóként`
- [ ] **DoD-06** — A `slugify` a `textkit` nyilvános API-jának része: `from textkit import slugify` működik, és a `"slugify"` név szerepel a `textkit.__all__` listában.
      · _evidence:_ `TC-06 — nyilvános API`
- [ ] **DoD-07** — A `normalize_space` és a `word_count` viselkedése változatlan: meglévő egységtesztjeik zölden futnak, és mindkét név szerepel a `textkit.__all__` listában.
      · _evidence:_ `TC-07 — regresszió: a meglévő függvények változatlanok`
- [ ] **DoD-08** — A projekt teljes egységteszt-készlete (a meglévő és az új `slugify`-tesztek együtt) hiba nélkül, zölden fut.
      · _evidence:_ `cmd: python3 -m unittest discover -s tests -v`
