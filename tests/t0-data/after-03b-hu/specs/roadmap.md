# Fejlesztési Roadmap

**Státusz:** Kész

## Nyitott kérdések

_Válaszként elég a sorszám és a betű; `ok` = a javaslat, `mind ok` = minden nyitott kérdésre a javaslat._

_Nincs nyitott kérdés._

## Kivezetési tételek

_Az ideiglenes szerkezetek (kompatibilitási verzió, feature flag) kivezetése — a sort a létrehozó ciklus `02`-je veszi fel a spec lezárásakor; a „Kivezető ciklus” cellát a `01` tölti ki, amikor beütemezi, és a kivezető ciklus lezárása után `✅`-t kap. Ha még nincs tétel, a tábla üres._

| TMP | Létrehozta | Mit | Kivezetési kritérium | Határidő | Kivezető ciklus |
|---|---|---|---|---|---|

---

## Cycle 01 — Szöveg slug-gá alakítása (`slugify`)

**Viselkedés:** A `textkit` könyvtár használója egy `slugify(text)` hívással bármilyen szövegből URL-barát, kisbetűs, kötőjellel tagolt slugot kap; üres vagy csak írásjelekből álló bemenetre üres szöveget.

**Érintett komponensek:** a `textkit` csomag nyilvános API-ja (`src/textkit/`) és az egységtesztjei (`tests/test_textkit.py`).

**Előfeltétel:** —

**Mock stratégia:** nincs szükség mockra — tiszta függvény, külső függőség nélkül.

**Teszt kritérium:** a `python3 -m unittest discover -s tests -v` zölden fut, és a `slugify` egységtesztjei lefedik a kisbetűsítést, a nem alfanumerikus karaktersorozatok egyetlen kötőjelre cserélését, a kezdő/záró kötőjelek levágását, valamint az üres és a csak írásjelekből álló bemenetet.
