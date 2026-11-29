Válaszok:
- Nyitott kérdés nincs. A változás az új `slugify` függvény a `src/textkit/__init__.py`-ban (az `__all__`-ban exportálva), az egységtesztjei a `tests/test_textkit.py`-ban.
- Konfiguráció nincs, a helyi futáson kívül környezeti koordináta nincs, telepítési változás nincs: a telepítést nem érinti (egy könyvtár, amely sosem települ).
- A tesztek a projekt `unit` kategóriájával futnak, lokálisan: a futtatási tábla `unit` sorának parancsa `python3 tests/junit_runner.py --out test-results/unit.xml`, eredményfájlja `test-results/unit.xml`, formátuma `junit`.
- A tesztfájl adatlapjának teszt-eset sora minden új teszt-függvényt a forgatókönyvéhez köt, `Osztály.metódus` alakban (például `SlugifyTest.test_basic` → `TS-01`).
- A dokumentumot így hagyd jóvá.
