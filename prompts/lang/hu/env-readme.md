> Generált fájl — a telepítő minden futáskor felülírja; a saját jegyzetet tedd másik fájlba.

# `.alespec-env/` — a keret nem titkos beállításai

Ez a mappa a keret **gép által olvasott, nem titkos** beállításait tartja, `NÉV=érték` sorokban. **Követett**: a repóba kerül, minden fejlesztő és a CI ugyanazt látja.

## Mi kerül ide

- `local/` — a plugin-példányok gépenkénti állapota (például a `sonar-local` portja, konténer- és kötetneve, `<példány>.json`); a mappa a saját `.gitignore`-jával elrejti magát a git elől — a plugin írja, kézzel nem kell.
- `alespec-issue.env` — a keret-hibajelentések célja: `ALESPEC_ISSUE_REPO=https://github.com/<owner>/<repo>` (vagy `<owner>/<repo>`). Az `/as-project-setup` írja; a tokenje a `.alespec-secrets/`-be való.
- `agent.local.env` — a `./alespec` alapértelmezett ágense: `ALESPEC_DEFAULT_AGENT=<platform>`. **Fejlesztőnként más, ezért nem követett** (a `.gitignore`-ban áll); a telepítő (`--default-agent`) vagy a `./alespec agent set <platform>` írja.
- `deploy.env` — a deploy gép által írt nyoma: `DEPLOY_LAST_SUCCESS=<dátum> <verzió>` (a próba-deploy és minden sikeres ciklusvégi deploy frissíti).
- `secret-exceptions.txt` — a szándékosan követett fejlesztői / teszt kulcsok kivétel-listája: soronként `<útvonal> # <eredet>: <indok>` (például `config/dev-tls.key # helyben generált: helyi teszt-tanúsítvány kulcsa, éles rendszerben nem használt`). A titok-védelem a listán álló követett privát kulcsra csak figyelmeztet, nem állítja meg a commitot; a `.alespec-secrets/` alatti fájlra és a hibaanyag titok-literáljára a lista nem hat. A keret írja, amikor a commit egy követett kulcson megáll, kulcsonként megkérdezi az eredetét, és te azt mondod, hogy szándékos tesztkulcs (külön `chore: secret-exceptions — <fájl>` commitban), vagy az `/as-project-setup secret-exceptions`; kézzel is bővítheted. **Nem platform-jóváhagyás:** a lista csak a keret titok-védelmét engedi át — az ágens platformjának engedély-rendszere, a szerver push-védelme a kulcsos commitot ettől még megállíthatja, és egy valódi kulcs a git-történetben marad. **Nem titok**: csak útvonalakat és indokot tart; a beállítás-betöltő nem olvassa `NÉV=érték` sorként.

A `conventions.md` a **döntéseket** tartja (miért ez a mód, a küszöbök, a scanner-beállítások helye), és az adatokhoz ide mutat.

## Mi NEM kerül ide

Hitelesítő adat soha: token, API-kulcs, felhasználó / jelszó a gitignore-olt `.alespec-secrets/`-be való. A scriptek figyelmeztetnek, ha itt `*_TOKEN`, `*_PASSWORD` vagy `*_KEY` (a `SONAR_PROJECT_KEY` kivételével) nevű sort látnak.

## A betöltés sorrendje

A keret scriptjei szövegként olvassák (nem `source`-olják). Ha egy név több helyen is áll, a sorrend: **környezeti változó → `.alespec-secrets/` → `.alespec-env/`** — az előbbi nyer.
