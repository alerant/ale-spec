Válaszok:
- Nincs nyitott kérdés. A tesztsorok: M1-1-01 … M1-1-06 (az LLD 5. szakasza, 1. ciklus): M1-1-01 érvényes rendelés → `201`, `ACCEPTED`, `ORD-0001`; M1-1-02 hiányzó mező → `400` `VALIDATION_FAILED`; M1-1-03 második rendelés ugyanarra a vonalra → `409` `DUPLICATE_ORDER`; M1-1-04 lekérés azonosító szerint → `200`; M1-1-05 ismeretlen azonosító → `404`; M1-1-06 a lista → csak az adott ügyfél rendelései, a legújabbal kezdve.
- Szintek az LLD 7. szakasza szerint: unit (JUnit 5, AssertJ) a bemeneti és a duplikált-rendelés szabályra; integráció (`@SpringBootTest`, folyamaton belüli WireMock) az API-ra. Az E2E szint (Playwright a devinten) nincs tervezve: a próbának nincs környezete.
- Minden teszt neve a sor-azonosítójával kezdődik.
- Hagyd jóvá a dokumentumot így.
