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
- [x] `Q5` — a Jira-bemenet alakja (kulcs vagy lista; `jira-issues.md`)
- [x] `Q6` — a léptetés: mely jegyek, mely pontokon (mind a `jira-issues.md`-ből, négy pont)
- [x] `Q7` — a Confluence-cél helye (`conventions.md`)
- [x] `Q8` — mi kerül Confluence-be, milyen oldalfában (fő doksik + leltár-összesítő)
- [x] `Q9` — az élő próba (auto + élő ciklus az `adam-demo`-n)
- [x] `Q12` — a Confluence kiesése: a fázis kérdez (forrás-pontok, review `on_fatal: ask`), CI-ben `skip_in_ci`
- [x] `Q11` — hiányzó státusz: a beállítás kérdezi és ellenőrzi, futás közben kihagyás + `⚠`
- [x] `Q10` — az `01` / `02` indításakor megadott Confluence-oldalak (`cycle-sources.md`)
- [ ] validálás

## C. Végrehajtás

- [ ] `P1` — `improvement-gate.py next-number`: a be nem olvasztott ágak
- [ ] `P2` — a kétnyelvű kapu és állapot-tábla, a terv-olvasó
- [ ] `P3` — az `asdev` skillek, a közös szabály és a validátor angolul
- [ ] `P4` — a meta-prompt szabály-részei, a `framework-development.md`, a README angolul; a magyar archív
- [ ] `P5` — két új forrás-pont (`cycle_open_sources`, `implement_sources`), 38 pont
- [ ] `P6` — a `cycle-sources.md`, az `01` / `02` / `06` promptjai
- [ ] `P7` — a `conventions.md` két új sora, a `00` interjúja, az olvasók
- [ ] `P8` — az `mcp` gyári mintái (tudásbázis- és Confluence-olvasó, review)
- [ ] `P9` — a `jira` plugin bővítése (1.1.0: több jegy, bejárás, `transition_map`)
- [ ] `P10` — az új `confluence` plugin
- [ ] `P11` — a dokumentáció és a kör-összefoglaló
- [ ] `P12` — élő próba az `adam-demo`-n (teszt-jegyek megerősítés után)

## D. Beolvasztás

- [ ] merge a `main`-be, `chore: improvement-status`
- [ ] release-döntés (`v5.0.0`: a `list28`–`list35` együtt)
