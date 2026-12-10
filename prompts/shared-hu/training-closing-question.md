<!-- Forrás-megjegyzés: a gyakorló tervezési fázisok (`training/02`, `03a`, `03b`) zárásában, az
     `INCLUDE:shared/training-closing-question.md` jelölővel — a fájl csak a gyakorló változatokba kerül. A gyakorló
     tervezési fázis egyetlen kérdése: a zárás a felhasználóé, mint a rendes változatban, és itt kérhető külső review a
     piszkozatra. -->
**A záró kérdés — a gyakorló fázis egyetlen kérdése.** A tartalomról te döntesz (a fenti gyakorló szabály: a modell dönt), de hogy a dokumentum kész-e, azt a felhasználó dönti el, mint a rendes változatban: a kapu és a review-horgony után, **az `after_` horgony előtt** tedd fel a rendes fázis megerősítő kérdését (a fenti mondat) — a döntéseid táblája után, a dokumentum kattintható linkjével. Ugyanebben a kérdésben ajánld fel a **külső review**-t is: a megerősítés helyett a felhasználó PR-t / MR-t kérhet a kész piszkozatra (`/as-external-review-create`). Ajánlott: a megerősítés.

- **Megerősítve** → az alábbi záró lépések, további kérdés nélkül.
- **Külső review** → **nem zársz**: nincs `after_` horgony, nincs státuszváltás, nincs commit — a piszkozat a munkafában marad. A záró üzeneted: a piszkozat kész, külső review-ra megy; a következő lépés: `/clear`, majd `/as-external-review-create`. A PR elfogadása után a fázis a ciklus ágán zár, a *Külső review a piszkozatra* szerint, ugyanezzel a kérdéssel.
- **Módosítási kérés** → dolgozd be (a te döntésed, lezárt kérdéssel), futtasd újra a kaput, és kérdezz újra.
