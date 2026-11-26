# `list28` — a következő körökre

> Ami az `improvements/improvement-cycles/improve-list28.md` körből kimondottan kimarad, de a modell már számol
> vele. A kérdések lezárásakor ide kerül, ami kimarad; egy új kör felvételekor innen indul.
>
> **Előzmény:** a kör a `improvements/brainstorm/12-sonar-remote-k8s-szerver.md` beszélgetésből lett
> (2026-11-25; a brainstorm mappa gitignore-olt, csak a helyi gépen él) — a mérések, az alternatívák és a
> Felhasználó döntései ott, a kör döntései a listában (`L28-D1`–`D14`).

| tétel | honnan | megjegyzés |
|---|---|---|
| a többi fázis `before_<fázis>` / `after_<fázis>` pontja (`01`–`06`, `08`), és a 09-es fázisok `before_` pontja (az `after_` pontjuk ebben a körben készül, `L28-D16`) | `L28-D2` | a pont-futtató (P2) általános, csak a fázisok bekötése hiányzik |
| az `after_implement` pont, és vele a `conventions.md` `implement` fázisú statikus sorainak kivezetése | `L28-D8` | addig a tábla átmenetileg marad |
| több ale-spec-en kívüli plugin-forrás (külön repó, git-cím) — csak ha a `Q21` szabálya („minden plugin gyári”) változik | `L28-D11` | ebben a körben nincs `--from` |
| plugin-katalógus (keresés, ajánlás) | a lista 2.8 (spec-kit) | csak ha a gyári pluginok száma indokolja |
| a `sonar-remote` takarítása: a ciklus `<kulcs>-cycle-NN` projektjének törlése a szerveren (`teardown: after_validate`), ha a tokennek van joga; különben figyelmeztetés | `Q5` | a k8s-szerveren a `sonar-users`-nek csak létrehozási joga van (`provisioning`) |
| a `sonar-remote` a CI-ben Community szerveren: PR-elemzés helyett ciklus-kulcsos elemzés, kimondva az `instructions`-ben | `Q5` | ma `exit 4` (`docs/hu/centralized-ci.md:732`) |
| `gitleaks` gyári plugin — titok a projekt kódjában és a git-történetben | `Q7` | a keret `secrets-check`-je csak a saját mappáit nézi |
| `trivy-fs` gyári plugin — sebezhető függőségek nyelvtől függetlenül (OWASP Top 10: sebezhető komponensek) | `Q7` | az `npm audit` / OWASP Dependency-Check helyett |
| OWASP ZAP (baseline) gyári plugin — DAST egy futó példány ellen | `Q7` | csak telepítés utáni ponton (a dev-teszt környékén) értelmes |
