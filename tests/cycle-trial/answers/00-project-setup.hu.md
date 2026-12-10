Válaszok az alapkérdésekre (a bemenet az M1 order-service LLD a `docs/test-LLD.md`-ben; a repóban még nincs kód):
- git: igen (már inicializálva, ág `main`); ágnév-sablon: az alapértelmezett `feature/cycle-NN-<név>`; commit-formátum: a keret alapértelmezése; git-szolgáltató: GitHub, repó `alerant/ale-spec-test` (`origin`); merge-stratégia: squash, pull requesten át.
- Technológiai stack: Java 21, Spring Boot 3 (web), Maven (`mvn`), egyetlen szolgáltatás-modul; csomag `org.example.tariffchange.order` (`api`, `domain`, `client`, `store`); port 8081; környezeti változók: `ELIGIBILITY_SERVICE_URL` (`http://localhost:9002`), `ELIGIBILITY_SERVICE_TIMEOUT_MS`, `PRICING_SERVICE_URL` (alapból üres), `PRICING_SERVICE_TIMEOUT_MS`. Konténer-build ezekben a ciklusokban nincs.
- Teszt-stack: JUnit 5 és AssertJ (unit), `@SpringBootTest` folyamaton belüli WireMockkal (integráció, a `mocks/` fájljaiból), Playwright API-tesztek (E2E a devinten — ezekben a ciklusokban nem futnak).
- Tesztfuttatás: `unit` kategória (gyors típus, helyi, `mvn -q test -Dgroups=unit`), `integration` kategória (helyi, `mvn -q verify -Dgroups=integration`); tesztfájlok: `src/test/java/**/*Test.java`; minden teszt neve a sor-azonosítójával kezdődik (`M1-1-03 …`).
- Gyors ellenőrzések (az `implement_check` horgony `command` példányai): `mvn -q -DskipTests compile`.
- Pluginek: csak amit a beállítás kérdés nélkül létrehoz; a Sonar-példányt kapcsold ki (`./alespec plugin disable <példány>`).
- Hivatkozások: az LLD a `docs/test-LLD.md` (a mester-példány a Confluence-ben, lásd a fejlécét); HLD-fájl nincs a repóban.

Válasz a javasolt értékek táblájára — jóváhagyva, ezekkel az értékekkel:
- T01 Architektúra: rétegzett — `api` → `domain` → `store` / `client`, az LLD 9. szakasza szerint.
- T02 Teszt-riport: a Maven Surefire riportja (JUnit XML a `target/surefire-reports/` alatt).
- T03 Review és merge: PR-feladás igen.
- T04 A PR-kör kihagyása: nem.
- T06 Dev-telepítés: `nem-kell — a próbának nincs devint környezete`; minden telepítési mező `—`; a ciklusvégi dev-teszt: nem.
- T07 Próba-telepítés: állapot `nem-kell — a próbának nincs környezete`, mód `—`.
- T09 HTTPS mindenhol: nem — helyi szolgáltatás; az M2 és M3 mockja `http://localhost`-on fut. Helyi tanúsítványok: a keret `local-tls.py`-ja (nincs használva).
- T10 Ale-spec hibajelentés: cél helyben; projektkód `M1O`.
- T11 Verziózás: kezdő verzió 0.1.0 a `VERSION`-ben; a natív verziófájl a `pom.xml`, a keret alapértelmezett parancsa szinkronizálja.
- T12 API-irányelv, hivatkozások: nincs.
- T13 .gitignore: igen, a `test-runs/` és a `target/` sor.
- T14 Telepítési feltételek: nincs; dev-telepítés validálása: nem.
- T15 Segédkód: `mocks/**` (az M2 és M3 WireMock-fájljai).
