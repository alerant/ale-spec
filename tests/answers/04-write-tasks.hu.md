Válaszok:
- Nyitott kérdés nincs. A változás az új `slugify` függvény a `src/textkit/__init__.py`-ban (az `__all__`-ban exportálva), az egységtesztjei a `tests/test_textkit.py`-ban.
- Konfiguráció nincs, a helyi futáson kívül környezeti koordináta nincs, telepítési változás nincs: a telepítést nem érinti (egy könyvtár, amely sosem települ).
- A tesztek a projekt `unit` kategóriájával futnak (`python3 -m unittest discover -s tests -v`), lokálisan.
- A dokumentumot így hagyd jóvá.
