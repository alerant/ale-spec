> Generált fájl — a telepítő minden futáskor felülírja; a saját jegyzetet tedd másik fájlba.

# `.alespec-hooks/` — a projekt hookjai

Ez a mappa a **projekté**: a keret innen hívja a projekt saját, a keret által nem ismert lépéseit. **Követett**: a repóba kerül, a fejlesztő gépe és a CI ugyanazt a fájlt futtatja. A telepítő csak a hiányzó vázat hozza létre, meglévő fájlt **soha nem ír felül és nem töröl** — kivétel ez a `README.md`, amely a kereté.

## `sandbox.sh` — a próba-telepítés

Ha egy ciklus a telepítést érinti, a validálás teljes köre (helyben, a PR körében és a PR nélküli ciklusvég javító hurkában) ezt a hookot hívja, ebben a sorrendben: `down` → `up` → `smoke` → (bukáskor) `diag` → `down`. A hook a ciklus kódját egy **próba-célba** telepíti (egy homokozóba a fejlesztői környezetben, vagy egy helyi, egygépes klaszterbe), a végleges telepítő készletből futásidőben előállítva — a közös fejlesztői környezet futó példányához nem nyúl.

- **Bemenet** (környezeti változók): `AS_CYCLE`, `AS_VERSION`, `AS_DIAG_DIR`, `AS_RESULT_DIR`, `AS_CI_RUN`.
- **Kilépési kód:** `0` rendben · `1` bukott (a javító hurokba megy) · `3` nincs kitöltve (a telepítő váza) · `4` környezeti hiba (megállás, nem javító ágens).
- **A kitöltése:** `/as-project-setup deploy` — a projekt-beállítás a projekt telepítő készletéből vázlatot ír, és próba-futással kipróbálja.

## Mi nem kerülhet ide

Titok (token, jelszó, kulcs) — a titkok helye a `.alespec-secrets/`, a keret onnan tölti be őket a hook környezetébe. A `secrets-check.py` a titoknak látszó literálra figyelmeztet.

A részletes szerződés és két kitöltött példa: a keret dokumentációjának „Projekt konvenciók” oldala, „A próba-telepítés és a `.alespec-hooks/sandbox.sh`” alfejezet.
