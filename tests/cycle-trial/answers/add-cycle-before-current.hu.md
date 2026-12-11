A `/as-add-cycle-before-current` válaszai:

- **A feladat** (ha a parancsnak nincs argumentuma): a rendelések státuszváltozásainak naplója (ki, mikor, régi és új státusz), a `GET /api/v1/orders/{orderId}/audit` végponton olvasható. Sürgős: a jövő heti megfelelőségi átvilágítás az M2-integráció előtt kéri.
- **A név:** `order-audit-log`.
- **A flow:** teljes flow (quick-flow csak akkor, ha a projektnek már van lezárt teljes ciklusa — ha a keret a quick-flow-t elutasítja, a teljes flow).
- **Ha jelzi, hogy a feladat a futó ciklus kódjára épít:** mégis a futó ciklus elé kerüljön (a próba az előrevételt méri).
- **A `--dry-run` terve** (az eltolódó ciklusok): jóváhagyva.
- **A futó ciklus commitolatlan munkájának commitja:** igen.
- **Az átnevezett ágak feltolása és a régi távoli ágak törlése:** igen.
- **Munkafa áthelyezése:** igen.
- **A ciklus bemenete és forrásai** (ha kérdés): nincs Jira-bemenet, nincs oldal.
