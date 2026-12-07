# `improve-list35` — Atlassian-bekötés és az `asdev` skillek angolul: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list35.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list35` (a `main` `4fd982d`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág, lista, feladatlista, a mért állapot (2026-12-05)

## B. Specifikáció

- [x] `Q0` — egy kör vagy kettő (egy körben mind)
- [x] `Q1` — az angolra váltás terjedelme (egy angol forrás, a munkanyelv a Felhasználóé, a történet magyar archívban)
- [x] `Q2` — `mcp`-példányok / a `jira` bővítése / külön gyári pluginok (újranyitva: Jira REST, Confluence-olvasás MCP, közzététel REST)
- [x] `Q3` — a céges tudásbázis helye a `conventions.md`-ben (új sor a `Project references`-ben)
- [x] `Q4` — új forrás-pontok (`cycle_open_sources`, `implement_sources`; review a `validate_scan`-en)
- [x] `Q5` — a Jira-bemenet alakja (kulcs vagy lista; a `cycle-sources.md`-ben)
- [x] `Q6` — a léptetés: mely jegyek, mely pontokon (a `cycle-sources.md` minden jegye, négy pont)
- [x] `Q7` — a Confluence-cél helye (`conventions.md`)
- [x] `Q8` — mi kerül Confluence-be, milyen oldalfában (fő doksik + leltár-összesítő)
- [x] `Q9` — az élő próba (auto + élő ciklus az `adam-demo`-n)
- [x] `Q12` — a Confluence kiesése: a fázis kérdez (forrás-pontok, review `on_fatal: ask`), CI-ben `skip_in_ci`
- [x] `Q11` — hiányzó státusz: a beállítás kérdezi és ellenőrzi, futás közben kihagyás + `⚠`
- [x] `Q10` — az `01` / `02` indításakor megadott Confluence-oldalak (`cycle-sources.md`)
- [x] `Q13` — a léptetés a központi CI-ben (szabály a `jira` pluginban: a `before_validate`-en nincs váltás)
- [x] `Q14` — a `⚠` sor útja (új, nem kötelező `warnings` mező a plugin-válaszban)
- [x] `Q15` — az angol kör szókészlete (elfogadva, a tábla feliratai angolok)
- [x] `Q16` — a Jira-token központi CI mellett (mindig a titok-tárban; a `check` a CI-ben nem hívja a Jirát)
- [x] `Q17` — az `mcp` hívásai (1.1.0: `tools`, `max_calls`)
- [x] `Q18` — az `mcp` beállításának ellenőrzése (a modell, az `mcp.md` szerint)
- [x] validálás (2026-12-05, három kör: 39 lelet, `Q13`–`Q18`)

## C. Végrehajtás

- [x] `P1` — `improvement-gate.py next-number`: a be nem olvasztott ágak
- [x] `P2` — a kétnyelvű kapu és állapot-tábla, a terv-olvasó
- [x] `P3` — az `asdev` skillek, a közös szabály és a validátor angolul
- [x] `P4` — a meta-prompt szabály-részei, a `framework-development.md`, a README angolul; a magyar archív
- [x] `P5` — két új forrás-pont (`cycle_open_sources`, `implement_sources`), 38 pont
- [x] `P6` — a `cycle-sources.md`, az `01` / `02` / `06` promptjai
- [x] `P7` — a `conventions.md` két új sora, a `00` interjúja, az olvasók
- [x] `P8` — az `mcp` gyári mintái (tudásbázis- és Confluence-olvasó, review)
- [x] `P9` — a `jira` plugin bővítése (1.1.0: több jegy, bejárás, `transition_map`)
- [x] `P10` — az új `confluence` plugin
- [x] `P11` — a dokumentáció és a kör-összefoglaló
- [x] `P12` — élő próba az `adam-demo`-n (teszt-jegyek megerősítés után) — _a Felhasználó végezte, 2026-12-07_
- [x] `P13` — a szabály alapú központosított zárás (`--ci-agent none`)

## C2. Elfogadási próbák

- [x] `E1` — `next-number` a be nem olvasztott ágakkal
- [x] `E2` — a kétnyelvű kapu és állapot-tábla
- [x] `E3` — az `asdev` eszköztár angol
- [x] `E4` — a szabályfájlok angolok, a történet az archívban
- [x] `E5` — 38 pont, a két új forrás-pont, a pontszám-grep
- [x] `E5b` — `on_fatal: ask` és a modellel futó példány `skip_in_ci`-je
- [x] `E6` — a `cycle-sources.md` olvasója, az `01` / `02` / `06` promptja, az `SRC1` új nyomai
- [x] `E7` — a `conventions.md` két új sora és olvasói
- [x] `E8` — az `mcp` gyári mintái
- [x] `E8b` — a `jira` plugin 1.1.0 T0-esetei
- [x] `E9` — a `confluence` plugin T0-esetei
- [x] `E10` — a Dokumentáció szakasz és a söprés
- [x] `E11` — élő próba az `adam-demo`-n — _a Felhasználó végezte, 2026-12-07; a keret tesztje a végső állapotra később fut_
- [x] `E12` — a keret tesztje zöld
- [x] `E13` — `--ci-agent none`: a telepítő, a `.ci/` README-je, a `09a` farka

## D. Beolvasztás

- [x] merge a `main`-be, `chore: improvement-status`
- [x] release-döntés (`v5.0.0`: a `list28`–`list35` együtt) — _kiadva 2026-12-07, angol jegyzettel_
