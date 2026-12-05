# `list35` — Atlassian-bekötés: céges tudásbázis és projekt-dokumentáció Confluence-ből, a generált dokumentumok Confluence-be, Jira mint a ciklus bemenete és a jegyek léptetése; az `asdev` skillek angolul

> **Állapot:** `Specifikáció alatt` (2026-12-05) — felvéve; a kérdések nyitva
> **Branch:** `improve-list35`
>
> **A cél** (a Felhasználó, 2026-12-05): öt téma egy körben (*„Egy körben mind”*, `Q0`):
>
> 1. *„Az alespec asdev skill-eket angolra kell váltani.”*
> 2. **Tudásbázis** (a projekt központi dokumentációja), Confluence és Jira integráció pluginekkel, *„gondolom
>    Atlassian MCP-vel”*. A céges tudásbázis
>    (`https://alespec-edu.atlassian.net/wiki/spaces/companykno/overview?homepageId=1769649`) *„szükség lehet a spec
>    íráskor, a tervezéskor (milyen standardokat kell követni) és a kód review alatt (szintén comment és kódolási
>    standardek)”*. *„Ennek a létezése a conventions.md-be kell kerüljön, ezt nem adjuk meg a ciklus indulásakor. Ezt a
>    projekt setup során adjuk meg.”* *„Az LLD is jöhet innen vagy bármilyen más projekt szintű dokumentáció. Erre kell új
>    anchor?”*
> 3. **A generált dokumentumok Confluence-be** is kerüljenek, ne csak a `docs-generated/` mappába; a teszt célja:
>    `https://alespec-edu.atlassian.net/wiki/spaces/dtdemo/folder/4325642`. *„Ez is természetesen a conventions.md-be
>    való információ, és a dok generáláskor kell majd MCP-vel ide is berakni. Vagy elég a plugin példányban tárolni
>    ezt? Erre új anchor lehet nem kell.”*
> 4. **Jira mint a ciklus bemenete**: a ciklus indításakor egy Jira-jegy (story vagy epic, *„gondolom jobb ha epic”*;
>    ha nem epic, egy gyűjtő jegy a hivatkozott jegyekkel, vagy egy story-lista); ugyanez a spec írásakor is. *„A
>    write spec és az add-cycle fázisokban is meg lehet adni Confluence oldalakat is, ahonnan”* (a mondat itt
>    megszakad, `Q10`). A teszt-board: `https://alespec-edu.atlassian.net/jira/software/projects/AD/boards/34`;
>    *„Ide majd hozz létre teszt jegyeket az adam-demo-hoz, amikkel tesztelni fogunk.”*
> 5. **A jegyek léptetése a ciklus során**: a ciklusba húzáskor `In Sdd Spec` (a task-lista végéig), az implementálás
>    indulásakor `In Sdd Impl`, a validáláskor `In Sdd Validate` (a PR feladásáig), a PR után `In Human Review`.
>
> *„Ezeket mind az MCP plugin példányosításával kéne megcsinálni, de ha jó ötlet, akkor készíthetünk direkt
> Confluence vagy Jira plugineket is hozzá. Mit gondolsz?”* (`Q2`). A próbaprojekt továbbra is az `adam-demo`
> (`/home/adam/repositories/Alerant/dt-demo/adam-demo`).
>
> Kiindulás: `main` `4fd982d` (a `list34` beolvasztása után; a `list34` záró keret-tesztje a Felhasználó döntésére
> elmaradt — a keret tesztje ennek a körnek a végén fut, és a `list34` változásait is méri).

## 1. A kör hatóköre

**Benne van:**

- az `asdev-*` fejlesztői skillek angolra váltása (a terjedelem: `Q1`);
- a céges tudásbázis helye a `conventions.md`-ben, a `00` beállításában; a beolvasása a spec, a terv, az
  implementálás és a review alatt (a pontok: `Q4`);
- a projekt-szintű dokumentáció (LLD, HLD, irányelvek) Confluence-oldalról (`Q4`, `Q5`);
- a `docs-generated/` dokumentumainak közzététele Confluence-be a doc-sync végén (`Q7`, `Q8`);
- a Jira mint a ciklus bemenete az `01` ciklusnyitásánál és a `02` spec-írásánál (`Q5`, `Q6`);
- a jegyek léptetése a ciklus pontjain (`Q6`);
- a gyári pluginok (új vagy bővített) és a `00` beállító interjúja hozzájuk (`Q2`);
- az `improvement-gate.py next-number` hibája (`L35-D1`);
- az élő próba az `adam-demo`-n, teszt-jegyekkel az `AD` projektben (`Q9`).

**Nincs benne:**

- a keret saját dokumentációjának (`docs/`) Confluence-be másolása — a 3. téma a **célprojekt** generált
  dokumentumairól szól;
- a meta-prompt (`improvements/meta-improve-prompts.md`, 603 sor, ~380 KB) és a `framework-development.md`
  lefordítása (`Q1` dönti el, marad-e kívül);
- más Atlassian-termék (Bitbucket, Jira Service Management).

## 2. A mért állapot (2026-12-05, `main` `4fd982d`)

### 2.1 A kör sorszáma

- `python3 improvements/scripts/improvement-gate.py next-number` a `list34` beolvasztása **előtt** `34`-et adott,
  pedig az `improve-list34` ág (42 commit, `Végrehajtás alatt`) már létezett: a `next_number`
  (`improvements/scripts/improvement-gate.py:108-116`) csak a munkafa `improvement-cycles/` listáiból számol
  (`numbers(root)`), a be nem olvasztott ágakat nem nézi. A beolvasztás után `35` — helyes.

### 2.2 Az `asdev` skillek

- 8 skill (`improvements/improvement-prompts/skills/asdev-*/SKILL.md`, 79–142 sor), a közös szabály
  (`improvements/improvement-prompts/asdev-common.md`, 181 sor) és az `improvement-validator` ágens
  (`improvements/improvement-prompts/agents/improvement-validator.md`, 99 sor): összesen 1113 sor, mind magyar. Az
  `asdev-create-plugin` sablonjai (`templates/`) angolok.
- A telepítés szimbolikus link: `improvements/install.sh:4-5,38-42` → `.claude/skills/<név>/`,
  `.claude/agents/<név>.md`.
- A nyelvi szabály: `asdev-common.md:26-29` — *„A Felhasználóval mindig magyarul beszélsz … A kör fájljaiba is
  magyarul írsz.”*
- A skillek a magyar meta-promptot és a `framework-development.md`-t olvassák be, és a kapu
  (`improvement-gate.py`) magyar fejléc-mezőkből olvas (`Állapot:`, `Branch:`, `## 8.` …), a commit-tárgyak is
  magyarok (`asdev-common.md` 4.) — ezek a skill szövegének angolra váltásával nem változnak, hacsak a `Q1` másképp
  nem dönt.

### 2.3 A plugin-rendszer mai állapota

- **36 pont** (`prompts/scripts/plugin_loader.py:75-93`, `POINTS`). Az `01`-nek csak `after_cycle_open` pontja van
  (a ciklusnyitás **után**); a forrás-pontok (a `list34` `L34-D10`) csak a `02`-ben (`spec_sources`) és a `03a`/`03b`-ben
  (`plan_code_sources`, `plan_test_sources`) vannak. A `06`-nak `before_implement` / `implement_check` /
  `after_implement`, a `07`-nek `before_validate` / `validate_scan` / `after_validate` pontja van — forrás-pont
  egyiknek sincs (`docs/hu/plugins.md:50-51`). A `08`: `before_doc_sync`, `doc_sync_scan`, `after_doc_sync`
  (`prompts/skills-hu/08-doc-sync.md:100` — a zöld kapu után, a záró commit előtt). A `09a`: `before_create_pr`,
  `after_create_pr`.
- **A `jira` gyári plugin** (`prompts/plugins/jira/`, `type: command`, 1.0.0, Jira REST v2): példányonként egy
  művelet — `read` (a mezők `issue.json` / `issue.md`-be), `comment`, `transition` (a váltás **neve** szerint, a
  célstátusz nevére is illesztve). A jegyszám **az ágnévből** jön (`issue_pattern` első találata, különben a
  ciklus-mappa neve, `run.py:5-6`) — **egyetlen jegy**; az epic gyerekeit, a hivatkozott jegyeket nem olvassa, nem
  lépteti. Titok: `token_env` (+ Cloudon `user_env`), a `.alespec-secrets/local.env`-ben. Hiba → `SKIPPED`, fázist nem
  állít meg. Alap-bekötése nincs (`setup_plugin.md` 2.).
- **Az ágnév `<jira>` helyőrzője**: `prompts/scripts/cycle-open.py:120,288-293,594-599` — ha a `conventions.md`
  ágnév-sablonjában `<jira>` áll, a `--jira <kulcs>` kötelező; az `01` megkérdezi
  (`prompts/skills-hu/01-add-cycles.md:188,345`).
- **Az `mcp` gyári plugin** (`prompts/plugins/mcp/`, 1.0.0): a modell **egy** MCP-eszközt hív példányonként
  (`server`, `tool`, `check_tool`, `instructions.md`), a választ `result.json`-ra fordítja (`mcp.md`); a
  `FAIL_FIXABLE` tételei a javító hurokba mennek. Modell nélkül futó ponton (központi CI `after_merge`) `SKIPPED`.
  Csak olvasást és a saját `out_dir`-be írást enged (*„Do not edit any code, configuration …”*) — Confluence-be
  írni az MCP-eszközzel elvben tud, a szabály ezt nem tiltja.

### 2.4 A projekt-dokumentáció helye

- A `conventions.md` `## <sec:cv_references>` szakasza (`prompts/skills-hu/00-project-setup.md:94`): HLD, **LLD
  (kötelező — az `/as-add-cycles` ebből tervez)**, API-leírás, API-irányelv, DB-séma, *„egyéb referenciák
  (… Confluence-, wiki-, SharePoint-oldalak)”*; soronként egy mutató (útvonal **vagy URL**). Céges tudásbázis
  külön sora nincs; hogy egy URL-t (Confluence) ki és mivel olvas be, azt semmi nem mondja ki.
- Az `adam-demo` `conventions.md:23-33`: `LLD: docs/LLD.md`; *„External / business reference documents: KB-1
  enterprise knowledge base (… re-read at the start of every phase …): `undecided`”*. Plugin-példányok:
  `01-sonar-local`, `02-sonar-remote`, `03-testmo-cases`, `04-testmo-results`; `.mcp.json` nincs; ágnév-sablon:
  `feature/cycle-NN-<name>` (`<jira>` nélkül, `conventions.md:83`).

### 2.5 A generált dokumentumok

- A `docs-generated/` gazdája a `08-doc-sync` (`prompts/skills-hu/08-doc-sync.md:10-11,49,109-138`):
  `system-overview.md`, `architecture.md`, `CHANGELOG.md`, `design-drift.md`, `README.md` (index), a
  `test-inventory/` és a mappa többi fájlja. Az `as-export-doc` PDF-et készít belőlük (`export/`); Confluence-be
  semmi nem ír.

### 2.6 Az Atlassian elérése

- Ebben a fejlesztői munkamenetben van egy `claude.ai Atlassian` MCP-kapcsoló (még nincs bejelentkezve). A
  célprojekt munkamenetében az MCP-szervert a platform beállítása adja (`mcp.md`: például `.mcp.json`) — az
  `adam-demo`-ban ma nincs ilyen.
- A REST-es `jira` plugin API-tokent kér (Cloud: e-mail + token); MCP nélkül, a központi CI-ben is fut.

## 3. Döntések

**`L35-D1` — a `next-number` a be nem olvasztott köröket is számolja.** Az `improvement-gate.py next_number` a
munkafa listái mellett a helyi és a távoli ágak nevét (`improve-listNN[.M]`, `feature/improve-listNN`) és az ágak
`improvement-cycles/` listáit is nézi; a legnagyobb + 1-et adja. `--under N` ugyanígy. *Alap:* 2.1.

*A többi döntés a kérdések lezárása után kerül ide.*

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| `Q0` | Az 1. téma (az `asdev` skillek angolra váltása) külön körbe kerüljön-e? | lezárva | „Egy körben mind” (2026-12-05) → 1. |
| `Q1` | Az angolra váltás terjedelme: csak a skillek / a közös szabály / a validátor szövege, vagy a Felhasználóval folytatott beszélgetés és a kör fájljai is angolok? (A meta-prompt és a `framework-development.md` lefordítása?) | nyitva | |
| `Q2` | Melyik eszköz: a meglévő `jira` (REST) bővítése és `mcp`-példányok, vagy külön gyári `confluence` / `jira` pluginok (REST vagy MCP)? | nyitva | |
| `Q3` | A céges tudásbázis helye a `conventions.md`-ben: új sor a `Project references` szakaszban, vagy külön szakasz (és a plugin-példány ezt olvassa)? | nyitva | |
| `Q4` | Új pontok kellenek-e: forrás-pont az `01`-ben (ciklustervezés, LLD, Jira), a `06`-ban (kódolási standardok) és a `07` review-jában? | nyitva | |
| `Q5` | A Jira-bemenet alakja a ciklus indításakor: epic (a gyerekeivel), gyűjtő jegy (a hivatkozásaival), vagy jegy-lista — és hol rögzül a ciklusban? | nyitva | |
| `Q6` | A léptetés: csak a fő jegy (epic), vagy minden behúzott jegy; melyik pont melyik státuszra vált? | nyitva | |
| `Q7` | A Confluence-cél helye: a `conventions.md`-ben vagy csak a plugin-példányban? | nyitva | |
| `Q8` | Mi kerül Confluence-be (a `docs-generated/` minden fájlja, a ciklus spec/terv is?), milyen oldalfában, és frissít vagy új oldalt nyit? | nyitva | |
| `Q9` | Az élő próba: az `AD` projektben teszt-jegyek (kifelé ható lépés), az `adam-demo` Atlassian-beállítása (MCP-szerver, API-token); a kör tesztje `auto` vagy `e2e`? | nyitva | |
| `Q10` | Az `01` / `02` indításakor megadott Confluence-oldalak: a mondat befejezése („ahonnan …”) — ad hoc forrásként a ciklus bemenetébe? | nyitva | |

## 5. Végrehajtási csomagok

| # | mi | döntés |
|---|---|---|
| `P1` | `improvement-gate.py next_number`: az ágak és az ágakon álló listák számolása; T0-eset | `L35-D1` |

*A további csomagok a kérdések lezárása után.*

## 6. Elfogadási próbák

- **`E1`** — egy scratch-repóban egy `improve-list99` ág (listával), a munkafán csak a `list98`: a `next-number`
  `100`-at ad; `--under 99` → `99.1`.

*A további próbák a kérdések lezárása után.*

### 6.1 Tesztelés

A kör alapból a tokenmentes rétegekkel zár (`type: auto`); a `list34` tesztje is ide tolódott (a Felhasználó
döntése, 2026-12-05). Az Atlassian-bekötés élő próbája (`adam-demo`, `AD` board) a `Q9` szerint, külön.

`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list35.md`:

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list35.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 1032; becsült idő: 15.5 perc
```

```framework-test
type: auto
skip_exemptions: []
```

A `type: e2e` csak a Felhasználó kérésére: a végigfutás tokenbe kerül (legfeljebb 2,30 USD, egy lépés ismétlésére
további legfeljebb 1 USD, ~20 perc), ezért a kör alapból a tokenmentes rétegekkel zár.

## 7. Napló

- 2026-12-05 — felvétel. Előtte a Felhasználó kérésére a `list34` lezárva és beolvasztva (`1d7fa41`, záró
  keret-teszt nélkül), a `main` pusholva (`4fd982d`), kiadás nincs (a `v5.0.0` e kör végén). `Q0`: egy kör.

## 8. Végrehajtási utasítás

A csomagok a 5. szakasz sorrendjében, csomagonként egy commit (`feat|fix|docs: improve-list35 Pk — …`). Az élő
próba (`Q9`) kifelé ható lépései (Jira-jegyek, Confluence-oldalak) csak a Felhasználó megerősítése után. A végén a
keret tesztje a 6.1 terve szerint.

## 9. Dokumentáció

Mérve (2026-12-05, `grep -rlic` a `docs/hu`, `docs/en`, `README.md`, `README-HU.md`,
`ale-spec-directory-structure.md`, `improvements/framework-development.md`, `improvements/README.md`, meta-prompt
fában); a soronkénti változás a kérdések lezárása után.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/plugins.md` | a pont-ábra, a pont-referencia, a gyári pluginok | új pontok (ha `Q4`), a `jira` bővítése / új pluginok (`Q2`) | `Q2`, `Q4` |
| `docs/{hu,en}/conventions.md` | a `Project references` | a tudásbázis sora, a Confluence-cél (`Q3`, `Q7`) | `Q3`, `Q7` |
| `docs/{hu,en}/living-docs.md` | a generált dokumentumok | a Confluence-közzététel | `Q8` |
| `docs/{hu,en}/full-flow.md`, `skills-and-agents.md` | `01`, `02`, `06`, `07`, `08`, `09a` | a Jira-bemenet, a léptetés, a források | `Q4`–`Q6` |
| `docs/{hu,en}/concepts.md`, `existing-project.md`, `installation.md`, `troubleshooting.md` | Jira / MCP említések | igazítás a mérés szerint | `Q2` |
| `ale-spec-directory-structure.md` | `prompts/plugins/` | új plugin (ha `Q2`) | `Q2` |
| `improvements/README.md`, `improvements/framework-development.md` | az `asdev` skillek | a nyelv (`Q1`) | `Q1` |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” | a kör összefoglalója | — |
| `README.md`, `README-HU.md` | Jira / MCP említések | mérve: csak ha a `Q2` új plugint hoz | `Q2` |
