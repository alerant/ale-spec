Válaszok:
- Nincs nyitott kérdés. A terv az LLD 9. szakaszát követi: `org.example.tariffchange.order` csomag, benne `api` (a három végpont controllere), `domain` (a rendelés, az állapota, az M1-R1 és M1-R2 szabály), `store` (a memóriabeli map és az azonosító-számláló); a `client` ebben a ciklusban üres marad.
- Konfiguráció: az LLD 3. szakaszának környezeti változói már léteznek, de ebben a ciklusban senki nem olvassa őket; az indulási naplósor: `order-service started version=<VERSION> pricing=off`.
- Telepítési változás nincs: telepítést érint — nem (a próbának nincs környezete).
- A tesztek a `unit` és az `integration` kategóriával futnak, helyben.
- Hagyd jóvá a dokumentumot így.
