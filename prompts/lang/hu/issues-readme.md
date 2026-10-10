> Generált fájl — a telepítő minden futáskor felülírja; a saját jegyzetet tedd másik fájlba.

# `.alespec-issues/` — elemzések a keret elakadásairól

Ez a mappa a **projekté**, és **követett**: a fejlesztő `/as-report-alespec-issue` paranccsal ír ide elemzést, amikor az ale-spec keret a projektben elakadt (megállt, kimerült a javító hurka, kézi kerülőút kellett) vagy rosszul viselkedett. Egy fájl egy elemzés: `NN-<rövid-név>.md`, a sorszám a mappán belül folyamatos, és **sosem hasznosul újra** (a `.sequence` számláló őrzi).

## Kinek szól

A keret fejlesztőinek: az elemzés tényekkel és forrással írja le az elakadást, a technikai okot, azt, hogy a keret miért nem oldotta meg magától, és hogy a keret mely pontján mit kellene változtatni. A projekt-beállítás (`conventions.md`, „Ale-spec hibajelentés”) mondja meg, hova továbbítódik: alapból issue a keret repójában, a projekt-kóddal; a küldés előtt a parancs megmutatja a tartalmat, és jóváhagyást kér.

## Mi nem kerülhet ide

Titok, token, jelszó, a `.alespec-secrets/` tartalma. A küldés előtt a `alespec-issue.py scan` gépiesen keresi a belső gépneveket, IP-címeket, e-mail-címeket és a token-gyanús sorokat.
