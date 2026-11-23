# A Sonar-plugin javítási útmutatója

_A javító ágens (`as-implement-fixer`) kapja a hívótól, ha a munkalistáján a Sonar-plugin tétele áll. A tételek a kör `plugins/sonar/result.json`-jából jönnek; a bizonyíték a kör mappájában álló `plugins/sonar/sonar-report.md` (a Quality Gate státusza, a bukott feltételek, a nyitott találatok súlyosság szerint)._

## A tételek

- **Találat-tétel** — `Sonar: <szabály> <fájl>:<sor> (<SEVERITY>)`: egy `BLOCKER`, `CRITICAL` vagy `MAJOR` súlyosságú nyitott találat. A szűrés már megtörtént: a `MINOR` és az `INFO` találat nem tétel, csak a riportban áll — rá nem írsz javítást. A javítás a kódban történik, a szabály szerint; a szabályt kikapcsolni, a sort `NOSONAR`-ral elnémítani vagy a Sonar-konfigurációt átírni szerződés-gyengítés — a szerződés-integritás kapu visszaállítja, és a hurok megáll.
- **Küszöb-tétel** — `Sonar QG: <feltétel>`, `threshold: true`: a Quality Gate egy feltétele bukott (például `new_coverage` a küszöb alatt), blokkoló találat nélkül. Nem kód-találat, ezért a javítás útja külön döntés (lent).

## A küszöb-tétel útja

- **Kód-oldalon javítható** (tipikusan: hiányzó teszt-lefedettség az új kódon, egy duplikáció a ciklus saját kódjában) → a munkalista konkrét tételt hordoz (például *„Fedd le tesztekkel a `<fájl>` új ágait — a lefedettségi feltétel a küszöb alatt van”*); ezt javítod, a meglévő tesztek gyengítése nélkül.
- **A ciklus hatókörén kívül** (örökölt duplikáció, projekt-szintű küszöb, a ciklus előtti kód lefedettsége) → nem kód-bug: nem javítod, hanem jelzed a hívónak (eszkaláció); a hurok megáll (VD5, a 7. nem javítható eset), és a hibaleírás a bukott feltételt és a két javaslatot adja (a küszöb felülvizsgálata a Sonar-szakaszban, vagy egy külön ciklus).
- **Üres munkalistával javító nem indul** — ha a tételből nem dönthető el, melyik út az övé, kérdezz vissza a hívónak, ne találgass.
