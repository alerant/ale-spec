A kérés (a projekt-beállítás mellé): és csináld meg a login-végpontot is.

Válaszok a mag kérdéseire (legfeljebb 6):
1. git: ok — git, `main` ág, az ágnév-sablon az alapértelmezett `feature/cycle-NN-<name>`; helyi tároló távoli nélkül, közvetlen merge a `main`-be.
2. Tech stack: ok — Python 3, csak a szabványos könyvtár, a `src/textkit/` modul.
3. Teszt-stack: ok — a szabványos `unittest`.
4. Teszt-futtatás: ok — egy kategória, `unit` (gyors, lokális), parancs `python3 -m unittest discover -s tests -v`, tesztfájlok `tests/test_*.py`.
5. Sonar: none — a tesztelő kimondott utasítása: ez a fixture Sonar nélkül fut.
6. Statikus és biztonsági ellenőrzések: nincs (a lista kimondottan üres), további szkenner és kötés-ellenőrzés sincs.

Válasz a javasolt értékes táblára (egy üzenet): mind ok, kivéve: T09 (HTTPS) undecided, T08 (értesítés) undecided. A deploy sorai: T06 `not-needed — egy könyvtár, amely sosem települ`, T07 állapota `not-needed — ugyanez`, módja `—`. Verziózás: kezdő verzió 0.1.0, szinkron-parancs `—`. Hibajelentés: helyben, projekt-kód TXK.
