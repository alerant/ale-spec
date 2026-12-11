Válaszok (1. ciklus, `core`):
- Az elfogadási feltételek az LLD 5. szakaszának 1. ciklusából: AC1 egy érvényes rendelés `201`-et ad `ACCEPTED` állapottal és `ORD-0001`, `ORD-0002`, … azonosítóval; AC2 hiányzó vagy hibás mező → `400` `VALIDATION_FAILED`; AC3 ugyanarra a vonalra a második rendelés → `409` `DUPLICATE_ORDER`; AC4 az azonosító szerinti lekérés visszaadja a rendelést, ismeretlen azonosító → `404`; AC5 a lista csak az adott ügyfél rendeléseit adja, a legújabbal kezdve.
- A nyitott kérdésekre az LLD 6. szakaszának alapértékei: tárolás memóriában, egy mapben; az azonosító `ORD-` + 4 jegyű számláló; az M1 a tarifának csak a formátumát ellenőrzi; az egyidejű azonos kérések, a lapozás és az újrapróbálás nincs kezelve.
- Ideiglenes szerkezet: ebben a ciklusban minden érvényes rendelés ár nélkül `ACCEPTED`, az M2-t nem hívja — rögzítsd ideiglenesként, a 2. ciklus szünteti meg.
- Hagyd jóvá a specifikációt így.
