> Generált fájl — a telepítő minden futáskor felülírja; a saját jegyzetet tedd másik fájlba.

# `.alespec-requests/` — a `conventions.md` módosítási kérései

Ez a mappa a projekt-konvenció (`conventions.md`) **módosítási kéréseit** tartja, amíg az `/as-project-setup` fel nem dolgozza őket. A tartalma **nem kerül a repóba**: a `.gitignore` a `.alespec-requests/*` szabállyal kizárja, a `README.md` kivételével.

## Mi kerül ide

- `conventions-NN.md` — egy kérés: melyik szakaszt (szakaszokat) érinti, mit kell rajta változtatni, és miért.
- `conventions-pending.md` — az `/as-project-setup` jóváhagyásra váró javaslata (a tábla, a dátum, a mód, a keret verziója és a `conventions.md` `sha256`-a). Írja a beállítás motorja (`setup-engine.py table`), és a záráskor törli; a fázisok belépője jelzi, amíg itt áll.
- `setup-state.json` — a beállítás motorjának állapota (a megválaszolt kérdések, a szakasz, a mód): egy megszakított beállítás innen folytatódik, nem kérdez újra. A záráskor (`setup-engine.py finish`) törlődik.
- `setup-proposals.json` — a modell javaslatai az ítéletet kívánó kérdésekre (repó-felmérés, architektúra, referenciák, teszt-konvenciók …), kérdésenként `{"value": …, "reason": …}`; a motor a sémához méri, és ajánlásként adja. A záráskor törlődik.

## Ki írja, ki olvassa

- **Írja** egy fázis (például a spec- vagy a terv-írás), amikor a beszélgetésben kiderül, hogy a `conventions.md`-t kellene módosítani, és a változás nem a ciklus része, hanem projekt-konvenció — de a kérés több szakaszt érint, vagy több soros. A fázis maga a `conventions.md`-hez nem nyúl; a kérést ide írja, és egy kimásolható parancsot ad. Szerkesztheted is, mielőtt a parancsot kiadod.
- **Olvassa** az `/as-project-setup kérés: .alespec-requests/conventions-NN.md` (angolul `request: …`): csak az érintett szakaszokat nyitja meg, a kérésből javasolt értéket ír, egy jóváhagyással.
- A feldolgozott kérés fájlját az `/as-project-setup` a végén **törli**.

Egy rövid, egy szakaszt érintő kérés fájl nélkül is mehet: `/as-project-setup <szakasz> <a kérés egy mondatban>`.
