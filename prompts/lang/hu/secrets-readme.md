> Generált fájl — a telepítő minden futáskor felülírja; a saját jegyzetet tedd másik fájlba.

# `.alespec-secrets/` — a projekt titkai

Ez a mappa a **helyi** futtatáshoz szükséges titkokat tartalmazza (például a Sonar tokenjét, egy értesítő webhook címét). A mappa tartalma **soha nem kerül a repóba**: a `.gitignore` a `.alespec-secrets/*` szabállyal kizárja, a `README.md` kivételével. A próba-telepítés hookja (`.alespec-hooks/sandbox.sh`) innen kapja a telepítés titkait: a keret betölti őket a hook környezetébe.

## A fájlok alakja

- Bármilyen nevű fájl a mappában (ajánlott: `local.env`), soronként egy `NÉV=érték` pár.
- A `#` kezdetű sorok megjegyzések. Idézőjel az érték körül elhagyható.
- A fájlt a keret scriptjei **szövegként** olvassák, nem `source`-olják: parancs-behelyettesítés (`$(…)`) nem hajtódik végre.

## Ki tölti be?

A keret scriptjei (`run-tests.py`, `plugin-run.py` — a plugin-példányok a titkukat a nevük szerint olvassák —, `ci-run-review-merge.sh` …) az indulásukkor betöltik. Két szabály:

1. Ha a változó már be van állítva a környezetben (például CI-ben a titok-tárból), **az nyer** — a fájl nem írja felül. A sorrend: környezeti változó → `.alespec-secrets/` → `.alespec-env/` (a keret követett, nem titkos beállításai).
2. Csak a változó **neve** jelenik meg a kimenetben, az értéke soha.

Hiányzó fájl nem hiba: CI-ben a titkokat a titok-tár injektálja, fájl nélkül.

## Mit nem szabad

- Commitolni vagy megosztani (chat, ticket, képernyőkép).
- Az ágensnek megmutatni vagy beírni a tartalmát. A promptok és a `conventions.md` csak a változók **nevére** hivatkoznak.
- Ide írni valós értéket a README-be: ide csak nevek kerülhetnek.
- Titkot a `.alespec-env/`-be írni: az a mappa követett, a repóba kerül — a scriptek figyelmeztetnek, ha ott `*_TOKEN`, `*_PASSWORD` vagy `*_KEY` nevű sort látnak.

Ha egy titok mégis bekerült egy commitba, cseréld le: a git-előzmény megőrzi.

## Az ágens olvasási tilalma

A telepítő Claude Code-nál a `.claude/settings.json` `permissions.deny` szabályával tiltja a `.alespec-secrets/**` olvasását és írását. Más platformon (Cursor, Copilot, Codex, Antigravity) ezt a platform saját beállításában kell kézzel megtenni: a `.alespec-secrets/` útvonalat az ágens számára olvashatatlanná kell tenni (pl. a platform ignore-listájába felvenni).

## A projekt változói

_A használt változók **nevei**, egy-egy mondatos leírással (érték nélkül):_

| Név | Mire kell |
|-----|-----------|
| `<AZONOSÍTÓ>_<NÉV>` | egy plugin-példány titka — a példány configja (`.alespec-plugins/instance/<NN>-<név>/config.json`) csak a nevét tartja, például `SONAR_REMOTE_TOKEN` (egy `sonar-remote` példány), `JIRA_COMMENT_TOKEN`, `TEAM_SLACK_WEBHOOK_URL`; az azonosítót az `/as-project-setup` kérdezi meg (ajánlással) a példány beállításakor. A központi CI-ben a titok a CI-platform titkai közé kerül |
| `ALESPEC_ISSUE_GITHUB_TOKEN` | a keret-hibajelentések küldése (`alespec-issue.env`; `alespec-repo` célnál): GitHub-token, csak a cél-repóra, `Issues: Read and write` joggal. Ha van, a küldés a GitHub API-n megy, `gh` nélkül |
