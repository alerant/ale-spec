# `list28` — a következő körökre

> Ami az `improvements/improvement-cycles/improve-list28.md` körből kimondottan kimarad, de a modell már számol
> vele. A kérdések lezárásakor ide kerül, ami kimarad; egy új kör felvételekor innen indul.
>
> **Előzmény:** a kör a `improvements/brainstorm/12-sonar-remote-k8s-szerver.md` beszélgetésből lett
> (2026-11-25; a brainstorm mappa gitignore-olt, csak a helyi gépen él) — a mérések, az alternatívák és a
> Felhasználó döntései ott, a kör döntései a listában (`L28-D1`–`D17`).

| tétel | honnan | megjegyzés |
|---|---|---|
| a pont-katalógus (`L28-D2`, `Q43`) többi pontja: `after_cycle_open`; a 02–06 és a 08 fázis `before_` / `after_` pontja és a fázison belüliek (`spec_review`, `plan_code_review`, `plan_test_review`, `analyze_scan`, `implement_check`, `doc_sync_scan`); a 09-esek `before_` pontja, a `before_deploy` és az `after_deploy` | `L28-D2` | a nevek rögzítve; a pont-futtató (P2) általános, csak a fázisok bekötése és a pont-következmény hiányzik |
| az `after_implement` pont, és vele a `conventions.md` `implement` fázisú statikus sorainak kivezetése | `L28-D8` | addig a tábla átmenetileg marad |
| több ale-spec-en kívüli plugin-forrás (külön repó, git-cím) — csak ha a `Q21` szabálya („minden plugin gyári”) változik | `L28-D11` | ebben a körben nincs `--from` |
| plugin-katalógus (keresés, ajánlás) | a lista 2.8 (spec-kit) | csak ha a gyári pluginok száma indokolja |
| a `sonar-remote` takarítása: a ciklus `<kulcs>-cycle-NN` projektjének törlése a szerveren (`teardown: after_validate`), ha a tokennek van joga; különben figyelmeztetés | `Q5` | a k8s-szerveren a `sonar-users`-nek csak létrehozási joga van (`provisioning`) |
| a `sonar-remote` a CI-ben Community szerveren: PR-elemzés helyett ciklus-kulcsos elemzés, kimondva az `instructions`-ben | `Q5` | ma `exit 4` (`docs/hu/centralized-ci.md:732`) |
| `gitleaks` gyári plugin — titok a projekt kódjában és a git-történetben | `Q7` | a keret `secrets-check`-je csak a saját mappáit nézi |
| `trivy-fs` gyári plugin — sebezhető függőségek nyelvtől függetlenül (OWASP Top 10: sebezhető komponensek) | `Q7` | az `npm audit` / OWASP Dependency-Check helyett |
| OWASP ZAP (baseline) gyári plugin — DAST egy futó példány ellen | `Q7` | csak telepítés utáni ponton (a dev-teszt környékén) értelmes |
