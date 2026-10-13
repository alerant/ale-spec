# `list25` — Feladatkövetés: a ciklus ticketjei egy GitHub Projects boardon, a keret léptetésével

> **Állapot:** `Specifikáció alatt` (2026-10-13) — tervezet, hét nyitott kérdéssel
> **Branch:** `improve-list25`
>
> **A cél** (a Felhasználó, 2026-10-13): *„vegyünk fel még egy github project integrációt is. Azt szeretném, hogy a convension.md-be kerüljön egy Ticketing szekció is (adhatsz neki jobb nevet is) és a project setup tudja ezt beállítani: pl a ciklushoz mindig nyitni egy vagy több ticket-et, amiknek az állapota szépen vándorol a boardon. Pl spec, plan, impl és ezek legyenek összekötve egymással és az állapotát a keretrendszer automatikusan változtassa. De máshogy is lehet, rádbízom.”* A jegyzet rokon tétele: *„jira jegyek kezelése, jira integráció”* (`improvements/jegyzet.md`).
>
> Kiinduló pont: `main` `0e1fad4`. A tervezet a Felhasználó kérésére (2026-10-13) átmenetileg az `improve-list23` munkafáján készült, commit nélkül, a szintén commitolatlan `list24` mellett; ezért a sorszám kézzel `25` (az `improvement-gate.py next-number` ma `24`-et ad). Saját ágat később kap.
>
> | téma | állapot | döntések | kérdés |
> |---|---|---|---|
> | 1. a `conventions.md` új szekciója: `## Work tracking` | javaslat | `L25-D1` | — |
> | 2. a ticketek szerkezete: ciklus-ticket és fázis-al-ticketek | javaslat | `L25-D2` | `Q1` nyitva |
> | 3. a board oszlopai és a fázisok leképezése | javaslat | `L25-D3` | `Q2` nyitva |
> | 4. a léptetés gépi, a fázis-záró scriptből; a hiba nem állítja meg a ciklust | javaslat | `L25-D4`, `L25-D5` | `Q3` nyitva |
> | 5. a ticketek azonosítója a ciklus mappájában; az állapot a lemezből újraszámolható | javaslat | `L25-D6` | — |
> | 6. az `00` beállítja (meglévő vagy új project, mezők, hozzáférés-próba) | javaslat | `L25-D7` | `Q4` nyitva |
> | 7. a PR és a merge: a PR lezárja a ciklus-ticketet | javaslat | `L25-D8` | — |
> | 8. a többi út (quick-flow, apró út, hibajavító ciklus) és a roadmap | javaslat | `L25-D9` | `Q5`, `Q6` nyitva |
> | 9. a szolgáltatók: GitHub Projects most, a Jira és az Azure Boards később | javaslat | `L25-D10` | `Q7` nyitva |

## 1. A kör hatóköre

**Benne van.**

- A `conventions.md` új szekciója (`## Work tracking`) a sablonban (`prompts/lang/{hu,en}/00-project-setup.md`), és az `00` interjúja, amely kitölti és kipróbálja.
- Egy új, LLM nélküli script (munkacím: `work-tracking.py`): a ticketek létrehozása, a board-állapot léptetése, a lezárás és az újraszinkronizálás a lemez állapotából.
- A bekötés a meglévő gépi pontokba: a ciklus nyitása (`cycle-open.py`), a fázis-zárás (`phase-commit.py`), a megállás (`phase-commit.py --result stop`), a PR (`09a`), a lezárás (`roadmap-close.py`).
- A GitHub Projects (v2) mint első szolgáltató; a `none` és a `command` (szabad parancs, a `notify.py` mintájára) mint kimondott alternatíva.
- A két nyelv (`hu`, `en`) és a dokumentáció.

**Nincs benne:**

- a Jira és az Azure Boards szolgáltató (`L25-D10`, `Q7`) — a szekció és a script úgy készül, hogy egy következő körben beköthetők legyenek;
- a `tasks.md` taskjainak egyenkénti ticketje (`Q1` (c) ága — ha a Felhasználó mégis kéri, ide kerül);
- a GitHub Projects saját automatizmusainak (beépített workflow-k) beállítása az API-n át — a keret maga lépteti az állapotot (`L25-D4`);
- a keret saját fejlesztési köreinek (`asdev-*`) issue-életútja: az a `list23` 2. témája.

## 2. A mért állapot (2026-10-13, `main` `0e1fad4`)

### 2.1 Ami ma van ticketből és külső rendszerből

- **Jegyszám az ágnévben:** a `conventions.md` ágnév-sablonja ismeri a `<jira>` helyőrzőt (`prompts/lang/hu/00-project-setup.md:94`, `feature/<jira>-cycle-NN-<name>`); a `cycle-open.py` `--jira <kulcs>` kapcsolóval tölti ki (`prompts/scripts/cycle-open.py:13–15`, `:36`, `:172–177`). Ticketet nem hoz létre és nem léptet.
- **Külső rendszerbe küldés ma kettő van:**
  - a keret saját hibajelentése (`## Ale-spec hibajelentés`, `00-project-setup.md:222`; `prompts/scripts/alespec-issue.py`): cél `alespec-repo` (GitHub issue, token: `ALESPEC_ISSUE_GITHUB_TOKEN`, `:47`, `:73`) · `jira` (REST v2, `send_jira`, `:753–795`; Cloudon `<e-mail>:<token>` Basic, szerveren Bearer) · `command` · `helyben`;
  - az értesítés (`## Review and merge`, `00-project-setup.md:127–129`; `prompts/scripts/notify.py`): `slack` · `teams` · `command` · `none`. A titok csak env varban, a szekcióba a változó neve kerül; hiányzó változó → beszédes `exit 2` (`notify.py` docstring).
- **A gépileg olvasott szekciók angol literálok** (`## Review and merge`, `00-project-setup.md:122`): a szekciónév, a mezőnevek és az értékek nyelvfüggetlenek.
- **A git-szolgáltató** a `## Merge stratégia` szekcióban (`00-project-setup.md:105`): `GitHub | Bitbucket Cloud | Bitbucket Server | GitLab | Lokális`; hozzáférés-próba GitHubon `gh auth status` + `gh repo view` (`:114`).

### 2.2 A gépi bekötési pontok

- **`phase-commit.py`** (408 sor) minden fázist egy hívásban zár: írási határ → titok-védelem → `cycle-status.md` → commit → önellenőrzés → a záró üzenet farka (`phase-close.py`). A fázistábla (`PHASES`, `:97–119`): `01`, `02`, `03a`, `03b`, `04`, `05`, `06`, `07`, `08`, `manual-test-plan`, `quick-flow-1/2/impl`, `validate-quick-flow`, `synchronize-cycle`, `report-bug-*`, `small-change`. Megállásnál `--result stop --failure-description <út>`.
- **`cycle-open.py`** (335 sor): a ciklusszám és az ág megnyitása, a quick-flow, a hibajavító ciklus és az apró út névalakjával (`:13–30`).
- **`roadmap-close.py`** (65 sor): a `09b` (illetve a ciklusvég) a merge-kapu zöldje után a roadmap címsora mögé `✅`-t tesz; idempotens, és `local` Sonar mellett a ciklus kulcsát is törli — ugyanilyen best-effort mellékág lehet a ticket lezárása.
- **`cycle-status.py`** (1295 sor) a ciklus állapotát a lemezről számolja (a dokumentumok státuszai, `:11–19`) — ebből a board-állapot bármikor újraszámolható.

### 2.3 A GitHub oldal

- A GitHubon az issue `open` vagy `closed`; a „hol tart” a Projects (v2) **Status** mezője (egy legördülő mező), amely a board oszlopait adja. A sub-issue szülő–gyerek kapcsolat; a PR törzsében a `Closes #N` a merge-kor lezárja az issue-t.
- **A helyi `gh`** 2.87.3; a `gh project` parancsai: `create`, `field-create`, `field-list`, `item-add`, `item-edit`, `link`, `list`, `view` (mérve: `gh project --help`). A sub-issue-hoz nincs `gh` alparancs — GraphQL (`addSubIssue`) vagy REST kell; **a végrehajtásban mérendő**.
- **A token joga — mérendő:** a Projects (v2) írásához a classic tokennél `project` scope, a fine-grained tokennél szervezeti `Projects: read and write` kell; a felhasználói (nem szervezeti) project fine-grained tokennel való írhatósága a végrehajtásban mérendő (`E2`). A `gh auth` alapból nem kér `project` scope-ot (`gh auth refresh -s project`).
- A GitHubra ebben a mérésben nem ment kérés.

### 2.4 Kapcsolat más körökkel

- **`list23`** `L23-D1`: a konvenció-módosítás útja — a `## Work tracking` szekció utólagos felvétele egy meglévő projektben ezen az úton megy. A `list23` az `00` argumentumait is méri (`issue-report`, `notification` …): az új szekcióhoz új argumentum kell (`work-tracking`).
- **`list24`**: független; a közös fájl az `00-project-setup.md` (más szekció).

## 3. Döntések

- **`L25-D1` — a szekció neve és alakja: `## Work tracking`, angol literálokkal.** A „Ticketing” helyett a „Work tracking” azt nevezi meg, amit a szekció tesz (a munka követése egy boardon), és nem köt egy eszközfajtához. A szekciónév, a mezőnevek és az értékek angol literálok, mint a `## Review and merge`-ben, mert gép olvassa. Mezők:
  - `Provider:` `github-projects` · `command` · `none` · `undecided`
  - `Project:` a project URL-je (`https://github.com/orgs/<org>/projects/<n>` vagy `…/users/<user>/projects/<n>`)
  - `Issue repository:` `<owner>/<repo>` (alapból a `## Merge stratégia` repója)
  - `Token (env var):` a változó neve (alap: `ALESPEC_TRACKING_TOKEN`; az értéke a `.alespec-secrets/`-be kerül, vagy a `gh` bejelentkezése, ha `gh`)
  - `Status field:` a mező neve (alap: `Status`), és alatta a fázis → oszlop leképezés (`L25-D3`)
  - `Granularity:` `cycle` · `cycle+phases` (`L25-D2`, `Q1`)
  - `On failure:` `warn` · `stop` (`L25-D5`, `Q3`)
  - `Command:` csak `command` szolgáltatónál: szabad parancs `{event}`, `{cycle}`, `{phase}`, `{status}` helyőrzőkkel — ezzel köthető be ma egy Jira- vagy Azure-script.
- **`L25-D2` — a ticketek szerkezete: egy ciklus-ticket, alatta fázis-al-ticketek.** A ciklus nyitásakor egy szülő issue (`cycle-NN — <név>`, a roadmap-bejegyzés szövegével), alatta sub-issue-ként `Spec`, `Plan`, `Implement`, `Validate` (és PR-es úton `Review & merge`). A szülő a boardon a ciklus **aktuális fázisa** szerinti oszlopban áll; az al-ticket akkor záródik, amikor a fázisa lezárul. Így a board egy pillantásra mutatja, hol tart a ciklus, a szülőn pedig a sub-issue-k haladásjelzője látszik. *(A `Q1` dönti el, ez legyen-e az alap, vagy csak a ciklus-ticket.)*
- **`L25-D3` — az oszlopok és a leképezés.** Alap oszlopok: `Backlog` · `Spec` · `Plan` · `Implement` · `Validate` · `Docs` · `Review` · `Done`, és egy `Blocked` állapot. A fázis-zárás a következő fázis oszlopába viszi a szülőt (`02` zár → `Plan`; `03a`/`03b`/`04`/`05` → `Plan` marad, a `05` zárása → `Implement`; `06` → `Validate`; `07` PASS → `Docs`; `08` → `Review`, PR nélkül → `Done` a ciklusvég után). A leképezés a szekcióban áll, a projekt átírhatja (más oszlopnevek, összevonás). *(A `Q2` dönti el a finomságot.)*
- **`L25-D4` — a léptetés gépi, egy helyről.** A `work-tracking.py` LLM nélkül fut; a skillek nem hívják közvetlenül, hanem a meglévő scriptek: a `cycle-open.py` (létrehozás), a `phase-commit.py` a commit után (léptetés; megállásnál `Blocked` és egy komment a hibaleírás útjával), a `roadmap-close.py` (lezárás). Így egy skill sem felejtheti el, és a PR körében (CI) is ugyanez fut.
- **`L25-D5` — a board hibája nem állítja meg a ciklust (alapból).** Hálózati vagy jogosultsági hibánál egy figyelmeztető sor a záró üzenetben, és a hiányzó lépés a következő hívásnál pótlódik (`L25-D6`). `On failure: stop` mellett a fázis megáll (szigorú szervezeti folyamathoz). Hiányzó token-változó viszont mindig beszédes hiba, mint a `notify.py`-nál: a néma követés rosszabb, mint a semmi. *(`Q3`)*
- **`L25-D6` — a ticketek azonosítója a ciklus mappájában, az állapot a lemezből számolódik.** A ciklus mappájába egy gépi fájl kerül (munkacím: `specs/cycle-NN-<név>/work-tracking.json` — a szülő és az al-ticketek száma és node-azonosítója), commitolva. A cél-állapotot a script mindig a lemezből számolja (a `cycle-status.py` logikájával), nem az eseményből — ezért idempotens: egy kimaradt lépés, egy kézi átrendezés vagy egy CI-hiba után `work-tracking.py sync <ciklus>` visszaállítja a boardot.
- **`L25-D7` — az `00` beállítja és kipróbálja.** Új interjú-ág (argumentum: `work-tracking`): (1) kell-e board; (2) meglévő project URL-je, vagy a keret hozzon létre egyet (`gh project create`, a `Status` mező opcióival, `gh project link` a repóhoz); (3) a token (a változó neve; a jog kipróbálása egy próba-tétellel, amit utána töröl); (4) a szemcsézettség és a leképezés. A szekció nem zárható le sikertelen hozzáférés-próbával — a `## Merge stratégia` szabályának mintájára. *(`Q4`: a keret hozhat-e létre projectet.)*
- **`L25-D8` — a PR és a merge.** A `09a` a PR törzsébe `Closes #<szülő>` sort ír, és a PR-t a projecthez adja; a szülő a `Review` oszlopba lép. A merge-kor a GitHub lezárja a szülőt, a `roadmap-close.py` mellékága a `Done`-ra állítja (idempotens, ha a GitHub már megtette). PR nélküli úton a ciklusvég zárja.
- **`L25-D9` — a többi út.** **Quick-flow:** egy ciklus-ticket al-ticketek nélkül, az oszlopai `Spec` → `Implement` → `Validate` → `Done`. **Apró út** (`as-small-change`): nincs ticket (mankó, nem minőségi út). **Hibajavító ciklus** (`--bugfix-for MM`): saját ciklus-ticket, a hibás ciklus ticketjére hivatkozva. **Drift és hibaleírás:** komment a szülőn (a fájl útjával), nem külön ticket. *(`Q5`.)* **A roadmap:** a `01` tervezett ciklusai — a `Q6` dönti el — `Backlog`-ba kerülnek-e már a tervezéskor.
- **`L25-D10` — a szolgáltatók sorrendje.** Most a `github-projects` és a `command`. A Jira (a `alespec-issue.py` `send_jira` kódja újrahasznosítható: REST, Basic/Bearer) és az Azure Boards egy következő körben, ugyanazzal a szekcióval és ugyanazokkal az eseményekkel. *(`Q7`.)*

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| `Q1` | A ticketek szemcsézettsége: (a) csak ciklus-ticket · (b) ciklus-ticket + fázis-al-ticketek · (c) + taskonként egy ticket? | nyitva | — | `L25-D2` |
| `Q2` | Az oszlopok: a javasolt nyolc + `Blocked`, vagy kevesebb (pl. `Todo` · `In progress` · `Review` · `Done`, és a fázis egy külön mezőben)? | nyitva | — | `L25-D3` |
| `Q3` | A board hibája: alapból figyelmeztetés (`warn`), vagy megállás (`stop`)? | nyitva | — | `L25-D5` |
| `Q4` | Az `00` hozhat-e létre új GitHub projectet, vagy csak meglévőt köthet be? | nyitva | — | `L25-D7` |
| `Q5` | A quick-flow, az apró út és a hibajavító ciklus kezelése a `L25-D9` szerint jó-e? | nyitva | — | `L25-D9` |
| `Q6` | A `01` roadmapjának tervezett ciklusai már tervezéskor ticketet kapjanak (`Backlog`), vagy csak a ciklus nyitásakor? | nyitva | — | `L25-D9` |
| `Q7` | Elég most a GitHub Projects (+ `command`), vagy a Jira is ebbe a körbe kerüljön? | nyitva | — | `L25-D10` |

**A kérdések háttere és az ajánlás** (a Felhasználónak egyenként tesszük fel):

- **`Q1`.** (a) a legegyszerűbb, egy kártya ciklusonként, amely oszlopról oszlopra halad; (b) a te példád: a spec, a plan és az impl külön, összekötött ticket — a szülő mutatja a helyet, a gyerekek a haladást; (c) a `tasks.md` minden taskja ticket — részletes, de egy ciklus 20–40 kártyát nyitna, és a taskok a `04`/`05`/drift alatt változnak, a szinkron törékeny. **Ajánlás: (b)**, a projekt `cycle`-ra kapcsolhatja.
- **`Q2`.** A fázis-oszlopok egy pillantásra mutatják, melyik ciklus hol tart; a négy általános oszlop megszokottabb a csapatoknak, és a fázis egy külön `Phase` mezőben szűrhető. **Ajánlás: a fázis-oszlopok**, mert a cél az volt, hogy *„szépen vándoroljon a boardon”*; a leképezés a szekcióban átírható.
- **`Q3`.** A ciklus munkája a kódban és a repóban van; a board a láthatóságot szolgálja — egy GitHub-kiesés miatt egy validálás megállása drága. **Ajánlás: `warn`**, a `sync` bármikor helyrehozza.
- **`Q4`.** A létrehozás kényelmes (a mezők és az opciók rögtön jók), de szervezeti szintű jogot kér, és egy kifelé ható lépés. **Ajánlás: mindkettő**, a létrehozás külön megerősítéssel.
- **`Q5`.** Lásd `L25-D9`. **Ajánlás: így.**
- **`Q6`.** A `Backlog` a roadmap láthatóságát adja a boardon, de a `01` újraírásakor (törölt, átnevezett ciklus) a ticketeket is követni kell. **Ajánlás: igen, `Backlog`-ba**, a `01` újrafuttatása a nem nyitott ciklusok ticketjeit szinkronizálja (`sync --roadmap`).
- **`Q7`.** A Jira-igény a jegyzetben külön tétel, és a `alespec-issue.py` már tud Jirába írni; a státusz-léptetés viszont Jirában a workflow tranzícióin megy (projektenként más), ez külön mérést kér. **Ajánlás: most GitHub + `command`, a Jira a következő kör.**

## 5. Végrehajtási csomagok

| csomag | döntés | fájlok | tartalom |
|---|---|---|---|
| `P1` | — | scratchpad | mérés: egy próba-projecten (a Felhasználó jóváhagyásával, kifelé ható lépés) a `gh project` parancsai, a sub-issue GraphQL-hívása, a tokenek joga (classic `project`, fine-grained, felhasználói vs. szervezeti project); a mért alak a listába |
| `P2` | `L25-D4`, `L25-D5`, `L25-D6` | `prompts/scripts/work-tracking.py` (új), `prompts/scripts/lang_keys.py` / a nyelvi táblák | a script: `open`, `advance`, `block`, `close`, `sync [--roadmap]`, `--dry-run`; a cél-állapot a lemezből; a token env varból, maszkolva |
| `P3` | `L25-D4`, `L25-D8`, `L25-D9` | `prompts/scripts/cycle-open.py`, `phase-commit.py`, `roadmap-close.py`, a `09a` skill (`prompts/skills-{hu,en}/09a-create-pr.md`) | a bekötés; `none`/hiányzó szekció mellett semmi nem változik |
| `P4` | `L25-D1`, `L25-D7` | `prompts/lang/{hu,en}/00-project-setup.md`, `prompts/skills-{hu,en}/00-project-setup.md` | a szekció sablonja, az interjú, a hozzáférés-próba, az érvényességi szabályok |
| `P5` | — | `install-helper.py` (ha az új script telepítési listát kér), `tests/` | a telepítés és a T0/T1 esetek |
| `P6` | — | a 9. szakasz fájljai | dokumentáció |

## 6. Elfogadási próbák

- **`E1`** — `Provider: none` és hiányzó szekció mellett egy teljes ciklus változatlanul fut, és a `work-tracking.py` egyszer sem hív hálózatot.
- **`E2`** — egy próba-projecten (`github-projects`) a ciklus nyitása létrehozza a szülőt és az al-ticketeket a boardon, `Backlog`/`Spec` állapotban; a `work-tracking.json` commitolva.
- **`E3`** — a `02` … `08` fázis-zárása a szülőt a `L25-D3` szerinti oszlopba lépteti, a lezárt fázis al-ticketje zárul.
- **`E4`** — a `07` megállása `Blocked`-ra állít, a szülőn komment a hibaleírás útjával; a következő zöld kör visszaléptet.
- **`E5`** — a PR törzsében `Closes #<szülő>`; a merge után a szülő `Done` és lezárt.
- **`E6`** — hálózati hiba (`--dry-run` nélkül, elérhetetlen API) `warn` mellett figyelmeztetés, a fázis lezárul; utána a `sync` helyreállítja a boardot. `stop` mellett a fázis megáll.
- **`E7`** — hiányzó token-változó beszédes hibát ad a változó nevével, a token értéke egyetlen kimenetben és naplóban sem jelenik meg.
- **`E8`** — a keret tesztjei (6.1) zöldek.

### 6.1 Tesztelés

Új script és bekötés a fázis-záró scriptekbe: a T0 (a `work-tracking.py` egységesetei, `--dry-run` alatt rögzített API-hívásokkal) és a T1 (telepítés) a záró teszt; a T2/T3 csak kérésre. Az `E2`–`E6` élő próbája a `P1` próba-projectjén fut. A `--dry-run` hatókört a lista ágra kerülése után kell lefuttatni és ide írni.

```framework-test
type: auto
paths:
  - prompts/scripts/work-tracking.py
  - prompts/scripts/cycle-open.py
  - prompts/scripts/phase-commit.py
  - prompts/scripts/roadmap-close.py
  - prompts/lang/hu/00-project-setup.md
  - prompts/lang/en/00-project-setup.md
  - prompts/skills-hu/00-project-setup.md
  - prompts/skills-en/00-project-setup.md
  - prompts/skills-hu/09a-create-pr.md
  - prompts/skills-en/09a-create-pr.md
extra: []
skip_exemptions: []
refresh_states: []
```

## 7. Napló

- 2026-10-13 — a tervezet felvétele a Felhasználó kérésére, az `improve-list23` munkafáján, commit nélkül; a mérés a `main` `0e1fad4` tartalmán. A GitHubra kérés nem ment. Hét nyitott kérdés.

## 8. Végrehajtási utasítás

1. A lista saját ágra kerül (`improve-list25` a `main`-ről — ha a `list24` addig felvételt kap, a sorszám marad), felvételi commit, a `--dry-run` hatókör a 6.1-be.
2. A kérdések lezárása (`Q1`–`Q7`), validálás (`/asdev-validate-improvement improve-list25`).
3. Sorrend: `P1` (a mérés dönti el a `P2` API-alakját; kifelé ható lépés, külön megerősítéssel) → `P2` → `P3` → `P4` → `P5` → `P6`. Csomagonként egy commit, a doksi a csomagja commitjában.
4. Megállás: ha a `P1` szerint a sub-issue vagy a Status-mező írása a választott tokennel nem megy — a döntés visszamegy a Felhasználóhoz.

## 9. Dokumentáció

Mérve: `grep -rn -i "jira\|ticket\|notify\|Review and merge\|cycle-open\|phase-commit" docs README.md README-HU.md ale-spec-directory-structure.md improvements/framework-development.md` — a végrehajtás előtt újramérendő; a tervezet a várható oldalakat sorolja.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/conventions.md` · `docs/en/conventions.md` | a szekciók felsorolása | a `## Work tracking` szekció és mezői | `L25-D1` |
| új oldal: `docs/hu/work-tracking.md` · `docs/en/work-tracking.md` | — | a board, a ticketek, a leképezés, a `sync`, a token joga | `L25-D2`–`D9` |
| `docs/hu/centralized-ci.md` · `docs/en/centralized-ci.md` | a CI titkai | a tracking token a CI-ben | `L25-D4` |
| `docs/{hu,en}/full-flow.md`, `lightweight-flow.md` | a fázisok leírása | egy mondat: a fázis-zárás a boardot is lépteti | `L25-D4`, `L25-D9` |
| `ale-spec-directory-structure.md` | a scriptek táblája; a ciklus mappája | `work-tracking.py`; `work-tracking.json` | `L25-D4`, `L25-D6` |
| `improvements/meta-improve-prompts.md` | a scriptek táblája; „A promptok aktuális állapota” | az új script; a kör bejegyzése a lezáráskor | — |
| `README.md` · `README-HU.md` | a képességek felsorolása | egy sor, ha a nyitólap felsorolja az integrációkat — újramérendő | — |
| `improvements/framework-development.md` | — | nem érintett | — |
