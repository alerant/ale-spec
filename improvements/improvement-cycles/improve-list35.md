# `list35` — Atlassian-bekötés: céges tudásbázis és projekt-dokumentáció Confluence-ből, a generált dokumentumok Confluence-be, Jira mint a ciklus bemenete és a jegyek léptetése; az `asdev` skillek angolul

> **Állapot:** `Specifikáció alatt` (2026-12-05) — minden kérdés lezárva, validálásra vár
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
- a meta-prompt történeti részeinek fordítása (magyar archívba kerülnek, `L35-D3`);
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

**`L35-D2` — az eszköz: a Jira REST-tel, a Confluence olvasása MCP-vel, a közzététel REST-tel** (`Q2`, újranyitva
2026-12-05: „Jira REST, Confluence-olvasás MCP”; az első válasz — „MCP + REST közzététel”, a Jira is MCP-vel — a
Felhasználó kérdésére módosult: az első ajánlás a Jirát REST-re tette).
- **A Jira** (a ciklus bemenetének beolvasása, az epic gyerekeinek és a hivatkozott jegyeknek a bejárása, a spec
  forrása, a jegyek léptetése) a meglévő gyári **`jira`** pluginnal (`type: command`, Jira REST, 2.3) megy,
  bővítve: több jegy a `cycle-sources.md`-ből, bejárás, pont → státusz megfeleltetés (`L35-D6`, `L35-D7`). Modell
  nélkül fut: a léptetés megismételhető, nem kerül tokenbe, a T0 álszerverrel végigpróbálja, és a központi CI-ben is
  működik.
- **A Confluence olvasása** (céges tudásbázis, LLD és más projekt-dokumentáció, a megadott oldalak) a gyári **`mcp`**
  plugin példányaival (Atlassian MCP-szerver): a releváns oldalak kiválasztása és összefoglalása modell-feladat; új
  olvasó plugin nincs. Az MCP-hez nem kell token: a fejlesztő a saját fiókjával egyszer bejelentkezik (OAuth).
- **A `docs-generated/` közzététele** új gyári **`confluence`** pluginnal (`type: command`, Confluence REST): a
  fájlt a script olvassa és teszi fel, a modell nem látja — a méret, a szó szerinti hűség és a tokenmentes
  tesztelhetőség miatt.
- **A token:** a két REST-pluginhoz egy Atlassian Cloud API-token (fiókhoz kötött, mindkét termékre érvényes) és a
  fiók e-mail-címe; helyben a `.alespec-secrets/local.env`-ben (a példányonkénti változónévvel, például
  `JIRA_02_TOKEN` / `JIRA_02_USER`, `CONFLUENCE_06_TOKEN` / `CONFLUENCE_06_USER` — a `00` javasolja, az értéket a
  fejlesztő írja be), CI-ben a titok-tárból; a configba csak a változó neve kerül (a `jira` mai szabálya,
  `setup_plugin.md` 4.). *Alap:* 2.3, 2.6, `Q2`.

**`L35-D3` — az `asdev` eszköztár: egy angol forrás, a munkanyelv a Felhasználóé** (`Q1`; a cél a Felhasználó
szavaival: *„az a cél, hogy angol emberekenk is oda lehessen adni és tudjanak vele dolgozni”*, *„ettől még tudni
kell vele magyarul is dolgozni”*; a változat: „Egy angol forrás”).
- **Angolra kerül, egy példányban:** a 8 `asdev` skill, az `asdev-common.md`, az `improvement-validator`, a
  meta-prompt szabály-szakaszai (`A workflow felépítése` ~26 KB, `Tervezési elvek` ~61 KB, `Feladatod` ~16 KB, és a
  `A prompt fájlok` tábla a körönkénti történeti megjegyzések nélkül), a `framework-development.md` (~47 KB), az
  `improvements/README.md`.
- **A történeti részek** (a prompt-tábla körönkénti `listNN:` megjegyzései, `A promptok aktuális állapota` ~102 KB)
  egy magyar archív fájlba kerülnek; a skillek ezt csak keresésre olvassák, egészében nem. Az új kör-összefoglalók
  angolok.
- **A munkanyelv:** a skill a Felhasználó nyelvén beszél, és azon a nyelven írja a kör fájljait (lista,
  `-tasks.md`, `-validation.md`); a nyelvet a kör fejléce rögzíti, a kör végéig az marad.
- **A kapu és az állapot-tábla** (`improvement-gate.py`, `improvement-status.py`) mindkét nyelvű fejléc-mezőt,
  szakaszcímet, státusz-értéket és commit-tárgyat olvassa; az 54 meglévő magyar kör érvényes marad.
  *Alap:* 2.2, a meta-prompt mért felosztása (`awk` a `## ` címekre, 2026-12-05), `Q1`.

**`L35-D4` — a céges tudásbázis: új sor a `Project references`-ben** (`Q3`). A `conventions.md`
`## <sec:cv_references>` szakasza új sort kap (*Company knowledge base* / *Céges tudásbázis*: a mutató — egy
Confluence-tér vagy -oldal URL-je — és egy mondat, mire való: kódolási, komment- és API-standardok, tervezési
szabályok). A `00` a referenciák interjújában rákérdez (`00-project-setup.md:94` mintájára; mondható: `nincs —
<indok>`), a ciklus indításakor nem. Az olvasó `mcp`-példány `instructions.md`-je a címet ebből a sorból veszi,
külön nem tárolja. Az LLD és a többi sor mutatója ma is lehet URL (`doc_parsers.lld_pointer`,
`doc_parsers.py:1740-1749` — a nem üres, nem `undecided` érték elfogadott), az olvasása Confluence-URL-nél az
`mcp`-példányé. *Alap:* 2.4, `Q3`.

**`L35-D5` — két új forrás-pont; a standard szerinti review a meglévő `validate_scan`-en** (`Q4`).
- **`cycle_open_sources`** (`01`): a ciklus ágának és mappájának létrehozása (`cycle-open.py --create`) után, a
  roadmap-blokk megírása **előtt** fut — az A módban a tervezés előtti ágnyitás (`01-add-cycles.md:182`) után, a B
  módban a branch-lépés (`:340`) után; a C módban (egy blokk pótlása) is. A forrás: a Jira-bemenet (`Q5`, a `jira` plugin `read`
  példánya), az LLD és a megadott Confluence-oldalak (`Q10`, `mcp`-példány). A talált anyag a roadmap ciklus-blokkjának *Források* sorába kerül; a
  bukás kezelése a `list34` `L34-D11` szerint (újrapróbálás / folytatás forrás nélkül / megállás `--mark-stopped`).
- **`implement_sources`** (`06`): a `before_implement` (`06-implement.md:97`) után, az első task előtt; a riport a
  kódolás kötelező bemenete (kódolási és komment-standard), az `implement-log` / `tasks.md` megnevezi.
- **A review** a tudásbázis standardjai szerint egy `mcp`-példány a meglévő **`validate_scan`** ponton: a
  ciklus diffjét a standardokhoz méri, az eltérés `FAIL_FIXABLE` tétel stabil `id`-vel (a javító hurokba). Új
  review-pont nincs.
- A pontszám 36 → **38** (`plugin_loader.POINTS`); a quick-flow és a `small-change` nem kap forrás-pontot (a
  `list34` `L34-D13` mintájára). A `docs/{hu,en}/plugins.md` pont-ábrája és pont-referenciája, az
  `asdev-create-plugin` pont-katalógusa és az `mcp` / `agent` `setup_plugin.md` pont-ajánlása az új pontokkal.
  *Alap:* 2.3, `01-add-cycles.md:54-62,182,340`, `Q4`.

**`L35-D6` — a Jira-bemenet: egy kulcs vagy kulcslista; a ciklus jegylistája saját fájlban** (`Q5`).
- Az `01` (A, B, C mód, és az `add-cycle-before-current`) a ciklus nyitásakor megkérdezi a Jira-bemenetet — csak
  ha a projektben van Jira-forrás (a `cycle_open_sources`-re kötött példány, `L35-D5`); a feladat szövegében álló
  kulcsot javasolja. Mondható: egy kulcs, kulcslista, vagy `nincs`.
- Az `01` a megadott kulcso(ka)t a `cycle-sources.md` *Jira-jegyek* táblájába írja (szerep: `fő` / `megadott`),
  utána fut a `cycle_open_sources`; rajta a `jira` plugin `read` példánya (`L35-D2`) **egy kulcsnál** bejárja:
  epicnél a gyerekeit (`parent = <kulcs>` JQL, régebbi Jirán az *Epic Link*), más jegynél a hivatkozott jegyeit
  (issue links); **listánál** a megadott jegyeket olvassa (bejárás nélkül). A kimenet a példány `out_dir`-jében
  (`issues.json`, `issues.md` — a jegyek mezői, a leírásokkal); az `01` ebből egészíti ki a táblát (`gyerek` /
  `hivatkozott` sorok). A `spec_sources`-re kötött `read` példány ugyanezt a táblát olvassa, a story-k leírása a
  spec forrása.
- A ciklus jegylistája (a fájl neve az `L35-D10` szerint `cycle-sources.md`, *Jira-jegyek* tábla): korábban `specs/cycle-NN-<név>/jira-issues.md` (kulcs, típus, cím, szerep: `fő` / `gyerek` /
  `hivatkozott` / `megadott`) — a nyitáskor rögzül, a ciklus fájljaként commitolva; ezt olvassa a `spec_sources`
  (a story-k a spec forrásai) és a léptetés (`Q6`). A fájl alakja gépi (egy tábla), hogy a példányok és egy esetleges
  kapu ugyanazt lássák.
- Az ágnév `<jira>` helyőrzője (`cycle-open.py --jira`, 2.3) az első — fő — kulcsot kapja; a sablon nem változik.
  *Alap:* 2.3, `Q5`.

**`L35-D7` — a léptetés: egy `jira`-példány négy ponton, a ciklus minden jegyén** (`Q6`; a státuszok a Felhasználó
2026-12-05-i leírása szerint).
- A bekötés és az ideális megfeleltetés (a tényleges státuszneveket a beállítás kérdezi és ellenőrzi, `L35-D12`) (a `jira` plugin új `transition_map` beállítása: pont → a váltás
  vagy a célstátusz neve, projektenként átírható; a mai `transition` egy-pontos beállítás marad): `after_cycle_open` → `In Sdd Spec`; `before_implement` → `In Sdd Impl`;
  `before_validate` → `In Sdd Validate`; `after_create_pr` → `In Human Review` (`09a-create-pr.md:104,186`). A jegy a `05` elemzésén és a kézi teszttervön át `In Sdd Spec`-ben marad, a
  validálás ismételt köreiben `In Sdd Validate`-ben.
- **Mely jegyek:** a `cycle-sources.md` *Jira-jegyek* táblájának minden sora (`L35-D6`). A már célstátuszban álló jegyet a plugin nem
  bántja; ha egy jegy workflow-jában nincs meg a váltás (például az epicnél), az a jegy kimarad, és a riport okkal
  nevezi meg.
- **Hiba nem állít meg fázist:** elérhetetlen szervernél, HTTP-hibánál, ismeretlen váltásnál `SKIPPED` az okkal
  (a `jira` plugin mai szabálya, `run.py` fejléce); üres *Jira-jegyek* táblánál (`nincs` Jira-bemenet) `SKIPPED`;
  több jegynél a riport jegyenként sorolja az eredményt.
- **PR nélküli projektben** (közvetlen beolvasztás, `09`) az `In Human Review` sor alapból nincs bekötve; a `00`
  beállító interjúja a `before_merge_deploy_test`-et ajánlja helyette, ha a csapat kéri.
- **A PR körében (központi CI) a léptető példány nem fut** (`skip_in_ci: true`, a beállítás alapértéke ennél a
  példánynál): a CI-ben a validálás pontjai — köztük a `before_validate` — újra lefutnak
  (`docs/hu/centralized-ci.md:382`), és a már `In Human Review`-ban álló jegyet visszaléptetnék `In Sdd Validate`-be.
  A négy léptető pont közül a többi (`after_cycle_open`, `before_implement`, `after_create_pr`) a CI-ben nem fut.
- A jegyek forrása (új `issues_from` beállítás): `cycle-sources` (a tábla) vagy `branch` (a mai viselkedés, alap).
  *Alap:* 2.3, `Q6`.

**`L35-D8` — a Confluence-cél a `conventions.md`-ben** (`Q7`). A `## <sec:cv_references>` szakasz új sort kap
(*Generated docs in Confluence* / *Generált dokumentumok a Confluence-ben*: a cél mappa vagy szülőoldal URL-je és egy
mondat); a `00` rákérdez (mondható: `nincs — <indok>`). A `confluence` plugin (`L35-D2`) a címet ebből a sorból
olvassa (a `doc_parsers` egy új olvasójával, az `lld_pointer` mintájára); a példány `plugin_settings`-ében csak a
technikai beállítások (`base_url`, ha az URL-ből nem következik; `deployment`) és a titkok neve (`token_env`,
`user_env`) áll. Hiányzó vagy `nincs` sornál a plugin `check`-je `FAIL_FATAL` a `/as-project-setup references`
paranccsal. *Alap:* 2.4, 2.5, `Q7`.

**`L35-D9` — a közzététel: a fő dokumentumok és a leltár-összesítő, helyben frissítve** (`Q8`).
- **Mi:** a `docs-generated/` felső szintű fájljai (az `adam-demo`-ban: `system-overview.md`, `architecture.md`,
  `CHANGELOG.md`, `design-drift.md`, `README.md`) oldalanként; a `test-inventory/` kategóriánként **egy** összesítő
  oldal (a kategória tétel-táblája, tételenként egy sor), tételenként nem (a tételek a Testmóban, `list34`). A ciklus
  `specs/` dokumentumai nem.
- **Hol, mikor:** a `confluence` plugin (`type: command`, `L35-D2`) alap-bekötése az `after_doc_sync` (a zöld kapu
  után, a záró commit előtt, `08-doc-sync.md:100`); a cél a `conventions.md` sora (`L35-D8`) — Confluence-mappa
  (`/folder/<id>`, a teszthez `…/spaces/dtdemo/folder/4325642`) vagy szülőoldal.
- **Hogyan:** oldalanként a dokumentum útvonalából képzett, állandó cím (a projekt nevével előtagolva); létező
  oldalnál **helyben frissítés** új verzióval (a Confluence verziótörténete marad), különben létrehozás; változatlan
  tartalomnál nincs új verzió (tartalom-ujjlenyomat az oldal tulajdonságában). A markdown → Confluence storage
  átalakítás a plugin saját, csak szabványos könyvtárat használó kódja (a gyári pluginok mintája: `urllib`,
  `json` — mért, 2026-12-05): címsorok, listák, táblák, kódblokkok (a `mermaid` blokk kód-makróként), linkek,
  kiemelés; a `docs-generated/` belső linkjei a megfelelő oldalra mutatnak.
- **Hiba:** elérhetetlen szerver, HTTP-hiba, hiányzó token futás közben → `SKIPPED` az okkal (a `jira` plugin
  mintájára): egy Confluence-kiesés nem tartja vissza a doc-sync commitját; a pont kimenete és a záró üzenet `⚠`
  sora megnevezi, a pótlás `plugin-run.py --point after_doc_sync --only <példány>`. Hiányzó beállítás (a
  `conventions.md` sora, `token_env`) → `FAIL_FATAL` a `check`-ben; `skip_in_ci` / `only_in_ci` a `jira` mintájára.
  *Alap:* 2.5, `Q8`.

**`L35-D10` — a ciklus forrásfájlja: `cycle-sources.md`; a megadott Confluence-oldalak** (`Q10`; a Felhasználó
félbemaradt mondata — *„A write spec és az add-cycle fázisokban is meg lehet adni Confluence oldalakat is,
ahonnan”* — a megerősített értelmezés szerint).
- Az `L35-D6` jegylistája és a megadott Confluence-oldalak egy fájlban: `specs/cycle-NN-<név>/cycle-sources.md`,
  két gépi táblával — *Jira-jegyek* (kulcs, típus, cím, szerep) és *Confluence-oldalak* (URL, cím, mire való, melyik
  fázis vette fel). A `jira-issues.md` név megszűnik (a döntésekben `cycle-sources.md`).
- Az `/as-add-cycles` (`01`) és a `/as-write-spec` (`02`) az argumentumában vagy az interjújában Confluence-oldal
  URL-eket fogad; az `01` a nyitáskor írja a fájlt, a `02` hozzáír (új sor, a meglévőt nem írja át). A
  `cycle_open_sources` és a `spec_sources` `mcp`-példánya a tudásbázis (`L35-D4`) mellett ezeket az oldalakat is
  beolvassa; a talált anyag a dokumentum Források alszakaszába kerül (a `list34` `SRC1` szerint).
- A léptetés (`L35-D7`) a *Jira-jegyek* táblát olvassa. *Alap:* `L35-D5`, `L35-D6`, `Q10`.

**`L35-D11` — a kör tesztje: `auto` és egy élő ciklus az `adam-demo`-n** (`Q9`).
- A keret tesztje `type: auto` (T0 + T1 + T1′); a T0 új esetei: a `jira` plugin bővítése és a `confluence` plugin álszerverrel (létrehozás,
  helyben frissítés, változatlan tartalom, mappa-cél, hiba → `SKIPPED`, hiányzó beállítás → `FAIL_FATAL`, a
  markdown-átalakítás), a két új forrás-pont (a `list34` `source-point-*` eseteinek mintájára), a
  `cycle-sources.md` olvasója, a kétnyelvű kapu és állapot-tábla, a `next-number`.
- **Élő próba** (`E-live`, a végrehajtás utolsó csomagja): az `adam-demo`-n egy valódi ciklus az `01`-től a
  `09a`-ig. Előkészítés: az `AD` board státuszainak mérése (a négy Sdd-státusz megléte — ha hiányzik, a Felhasználó
  állítja be); teszt-jegyek az `AD` projektben (egy epic egy kis új `adam-demo`-funkcióra 2–3 story-val, és egy
  önálló story a kulcslistás bemenethez) — **kifelé ható lépés, a Felhasználó megerősítése után**; az `adam-demo`
  `.mcp.json`-ja az Atlassian MCP-szerverrel és a bejelentkezés (OAuth — a Felhasználó keze; a Confluence olvasásához); az
  Atlassian API-token és az e-mail a `.alespec-secrets/local.env`-ben a `jira` és a `confluence` példányhoz (a
  Felhasználó írja be); a `conventions.md` két új sora (tudásbázis:
  `…/spaces/companykno/overview?homepageId=1769649`, közzétételi cél: `…/spaces/dtdemo/folder/4325642`) a `00`
  interjújával; a példányok a `00` plugin-bekötésével.
- A `list34` tesztje ide tolódott: a záró `auto` futás a `list34` változásait is méri. *Alap:* `Q9`, 2.6.

**`L35-D12` — a státuszok: a beállításkor kérdezve és ellenőrizve; futás közben kihagyás és `⚠`** (`Q11`; a
Felhasználó: *„a jira plugin setup közben kérdezzen rá, hogy ezek elérhetőek-e vagy másokat akarunk használni … amit
megadtam korábban az csak az ideális állapot … miután a user megadta és a tokent is beállította … ellenőrizni kell
még a plugin setup közben”*).
- **A kérdés** (a `jira` `setup_plugin.md`, a `00` plugin-beállítása): a négy ciklus-szakaszhoz melyik Jira-státusz
  tartozzon. Az ideális alapérték és a tartalék javaslat, ha nincs ilyen státusz:

  | ciklus-szakasz | pont | ideális | tartalék |
  |---|---|---|---|
  | a ciklusba húzástól a task-lista végéig | `after_cycle_open` | `In Sdd Spec` | `In Progress` |
  | az implementálás | `before_implement` | `In Sdd Impl` | `In Progress` |
  | a validálástól a PR feladásáig | `before_validate` | `In Sdd Validate` | `In Progress` |
  | a PR után | `after_create_pr` | `In Human Review` | `In Review`, vagy `nincs` (a sor nincs bekötve) |

  Mondható más státusznév is; a válasz a `transition_map`-be kerül (`L35-D7`), az alapértéket nem írjuk be
  kérdezés nélkül.
- **A sorrend a beállításban:** (1) a szerver, a projekt-kulcs, a titok-nevek (új titok a `local.env`-ben, a
  `check` üres sort készít neki — a `00` mai szabálya, `00-project-setup.md:208`); (2) a négy státusz kérdése;
  (3) a fejlesztő beírja a tokent és az e-mailt; (4) **a `check` hívja a Jirát**: a token érvényes-e, és a projekt
  státuszai jegytípusonként (`GET /rest/api/2/project/<kulcs>/statuses`) tartalmazzák-e a megadott négy nevet.
  Hiánynál a `check` `FAIL_FATAL`, és jegytípusonként megnevezi a hiányzót **és az elérhető státuszokat**; a `00` ebből
  újra kérdez (csak a hibás sort), majd újra ellenőriz. Az a jegytípus (például az Epic), amelynek workflow-jában a
  státusz nincs meg, nem hiba, ha a fejlesztő így fogadja el: a `check` kiírja, a beállítás rögzíti
  (`skip_issue_types`), futáskor ezek a jegyek okkal kimaradnak.
- A `check` eddig nem hívta a Jirát (`run.py` fejléce: *„The check never calls Jira”*); a `transition_map`-es
  példánynál hívja, a többinél (`read`, `comment`) a mai módon nem.
- **Futás közben** (`L35-D7`): egy jegy, amelynek mostani státuszából nincs váltás a célhoz, kimarad, a többi lép, a
  fázis nem áll meg; a fázis záró üzenete egy `⚠` sorban kiírja a kimaradt jegyeket az okkal (a `plugin-point.md:19`
  `⚠`-útján; ha ehhez a plugin-válasz szerződése bővül, a Napló rögzíti). Több lépéses út (köztes státuszokon át)
  nincs: a köztes váltások mellékhatással járhatnak (validátor, kötelező mező, értesítés). *Alap:* 2.3, `Q11`.

**`L35-D13` — a Confluence kiesése a fázisokban: a fázis megkérdez** (`Q12`; a Felhasználó: *„kérdezzen rá”*).
- **A forrás-pontokon** (`cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`,
  `implement_sources`) a `list34` `L34-D11` szabálya érvényes, változatlanul: a fázis megkérdez — újrapróbálás
  (ajánlott, legfeljebb háromszor) / folytatás forrás nélkül (a dokumentum Források alszakasza, az `01`-ben a
  roadmap-blokk kimondja, mi maradt ki) / megállás (`--mark-stopped`).
- **A standard szerinti review-n** (`validate_scan`, `L35-D5`): ma a `FAIL_FATAL` itt megállítja a validálást
  (`docs/hu/plugins.md:169`). Új példány-beállítás: `on_fatal: ask` (alap: `stop`, a mai viselkedés; az `mcp`
  review-mintája `ask`-kal jön). `ask` mellett a validálás a `FAIL_FATAL`-nál ugyanazt a három választást kínálja:
  újrapróbálás (csak a példány, `--only`) / folytatás review nélkül — a példány a körben `SKIPPED (a Felhasználó
  döntése: <ok>)`, a validálási riport és a záró üzenet `⚠` sorral mondja ki, hogy a tudásbázis szerinti review
  elmaradt (a DoD „`PASS` vagy `SKIPPED`” így teljesül, de látszik) / megállás.
- **A PR körében (központi CI)** nincs kit kérdezni, és az Atlassian MCP személyes bejelentkezése sincs meg: a
  review-minta alapból `skip_in_ci: true`, a PR-riport egy sorban kimondja, hogy a tudásbázis szerinti review a
  helyi validálásban futott.
- **A közzététel** (`after_doc_sync`) nem kérdez: `SKIPPED` + `⚠`, pótlás `--only`-val (`L35-D9`) — a doc-sync
  commitja nem vár a Confluence-re.
- **A beállításkor** a `check` `FAIL_FATAL`-ja a teendővel (bejelentkezés, token); a beállítás nem zárul.
  *Alap:* `docs/hu/plugins.md:94,117,169`, `Q12`.

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| `Q0` | Az 1. téma (az `asdev` skillek angolra váltása) külön körbe kerüljön-e? | lezárva | „Egy körben mind” (2026-12-05) → 1. |
| `Q1` | Az angolra váltás terjedelme: csak a skillek / a közös szabály / a validátor szövege, vagy a Felhasználóval folytatott beszélgetés és a kör fájljai is angolok? (A meta-prompt és a `framework-development.md` lefordítása?) | lezárva | a cél: angol fejlesztő is használhassa, magyarul is működjön; „Egy angol forrás” (2026-12-05) → `L35-D3` |
| `Q2` | Melyik eszköz: a meglévő `jira` (REST) bővítése és `mcp`-példányok, vagy külön gyári `confluence` / `jira` pluginok (REST vagy MCP)? | lezárva | 1. „MCP + REST közzététel” (2026-12-05); újranyitva: „Jira REST, Confluence-olvasás MCP” (2026-12-05) — a Jira a bővített `jira` REST-pluginnal, a Confluence olvasása `mcp`-vel, a közzététel új `confluence` REST-pluginnal → `L35-D2` |
| `Q3` | A céges tudásbázis helye a `conventions.md`-ben: új sor a `Project references` szakaszban, vagy külön szakasz (és a plugin-példány ezt olvassa)? | lezárva | „Új sor a Project references-ben” (2026-12-05) → `L35-D4` |
| `Q4` | Új pontok kellenek-e: forrás-pont az `01`-ben (ciklustervezés, LLD, Jira), a `06`-ban (kódolási standardok) és a `07` review-jában? | lezárva | „Két forrás-pont + validate_scan” (2026-12-05): `cycle_open_sources`, `implement_sources`; a review `mcp`-példány a `validate_scan`-en → `L35-D5` |
| `Q5` | A Jira-bemenet alakja a ciklus indításakor: epic (a gyerekeivel), gyűjtő jegy (a hivatkozásaival), vagy jegy-lista — és hol rögzül a ciklusban? | lezárva | „Kulcs vagy lista” (2026-12-05): epicnél a gyerekek, más jegynél a hivatkozottak; `jira-issues.md` → `L35-D6` |
| `Q6` | A léptetés: csak a fő jegy (epic), vagy minden behúzott jegy; melyik pont melyik státuszra vált? | lezárva | „Mind a jira-issues.md-ből” (2026-12-05) → `L35-D7` |
| `Q7` | A Confluence-cél helye: a `conventions.md`-ben vagy csak a plugin-példányban? | lezárva | „conventions.md” (2026-12-05): új sor a `Project references`-ben → `L35-D8` |
| `Q8` | Mi kerül Confluence-be (a `docs-generated/` minden fájlja, a ciklus spec/terv is?), milyen oldalfában, és frissít vagy új oldalt nyit? | lezárva | „Fő doksik + leltár-összesítő” (2026-12-05) → `L35-D9` |
| `Q9` | Az élő próba: az `AD` projektben teszt-jegyek (kifelé ható lépés), az `adam-demo` Atlassian-beállítása (MCP-szerver, API-token); a kör tesztje `auto` vagy `e2e`? | lezárva | „auto + élő ciklus az adam-demo-n” (2026-12-05) → `L35-D11` |
| `Q12` | Mit tegyen a tudásbázis szerinti review, ha a Confluence nem érhető el, és a PR körében (CI)? | lezárva | „kérdezzen rá” (2026-12-05): `on_fatal: ask` — újrapróbálás / folytatás review nélkül `⚠`-tal / megállás; CI-ben `skip_in_ci` (nincs kit kérdezni) → `L35-D13` |
| `Q11` | Mit tegyen a léptetés, ha egy jegyen a definiált státusz nem érhető el; kérdezze-e a beállítás a státuszokat? | lezárva | „Kihagy + jelez + előzetes check” (2026-12-05), kiegészítve: a `jira` beállítása kérdezi a négy státuszt (ideális + `In Progress` tartalék), a token beírása után a `check` a Jirán ellenőrzi → `L35-D12` |
| `Q10` | Az `01` / `02` indításakor megadott Confluence-oldalak: a mondat befejezése („ahonnan …”) — ad hoc forrásként a ciklus bemenetébe? | lezárva | az értelmezés megerősítve; „Igen, cycle-sources.md” (2026-12-05) → `L35-D10` |

## 5. Végrehajtási csomagok

| # | mi | döntés |
|---|---|---|
| `P1` | `improvement-gate.py next_number`: a helyi és távoli ágak nevei és az ágakon álló listák; T0-eset (`tests/lib/t0scripts.py`, a `can-merge` eseteinek mintájára) | `L35-D1` |
| `P2` | a kétnyelvű kapu és állapot-tábla: `improvement-gate.py` (`STATUS_RE` `:76`, a validáló commit tárgya `:173-180`, `SOURCE_RE` `:306`, a végrehajtás-nyom felismerése `:252`), `improvement-status.py` (`STATUSES` `:47`, `STATUS_RE`/`BRANCH_RE` `:52-53`, a tábla feliratai a kör nyelvén maradnak magyarul), `tests/lib/plan.py` (a `### 6.1` cím mindkét nyelven); az angol mezők: `Status:`, `Branch:`, `Source:`, a státuszok angol párja, `docs: improve-listNN — intake` / `— validated, Ready for implementation`; T0-esetek mindkét nyelvű listára | `L35-D3` |
| `P3` | az `asdev` eszköztár angolul: a 8 `SKILL.md`, az `asdev-common.md` (a nyelvi szabály: a Felhasználó nyelve, a kör fájljai azon a nyelven, a fejléc rögzíti), az `improvement-validator.md`, az `asdev-create-plugin` szövege; a telepítés (`install.sh`) változatlan | `L35-D3` |
| `P4` | a szabályfájlok angolul: a meta-prompt szabály-szakaszai (`A workflow felépítése`, `Tervezési elvek`, `Feladatod`, `A prompt fájlok` tábla a történeti megjegyzések nélkül), a `framework-development.md`, az `improvements/README.md`; a történeti részek az új magyar archívba (`improvements/meta-improve-history-hu.md`), a skillek erre csak keresésre utalnak | `L35-D3` |
| `P5` | a két új forrás-pont: `plugin_loader.py` `POINTS` (38), `plugin-run.py` `SOURCE_POINTS`, az `on_fatal: ask` a `validate_scan`-en (`L35-D13`: a három választás, a Felhasználó döntésével `SKIPPED`, a `⚠` sor, a `plugin_loader` config-ellenőrzése), az `SRC1` kiterjesztése (a roadmap-blokk *Források* sora az `01`-ben; az `implement_sources` nyoma a `06`-ban), a lang-kulcsok (`status-keys.json`); T0: a `_catalog` 38 pontja, a `source-point-*` esetek az új pontokra | `L35-D5`, `L35-D13` |
| `P6` | a `cycle-sources.md`: a sablon és a `doc_parsers` olvasója (a két tábla), az `01` (A, B, C mód, `add-cycle-before-current`) és a `02` promptja mindkét nyelven (a Jira-bemenet és a Confluence-oldalak kérdése, a fájl írása, a forrás-pont hívása); a `06` `implement_sources` hívása; T0: az olvasó és a `phase-calls` | `L35-D5`, `L35-D6`, `L35-D10` |
| `P7` | a `conventions.md` két új sora (tudásbázis, közzétételi cél): a sablon, a `00` interjúja (`00-project-setup.md:94`) mindkét nyelven, a `doc_parsers` olvasója (`lld_pointer` mintájára); ha a `conventions-check` formátum-ellenőrzése érinti, a formátum-szám a végrehajtás mérése szerint (a Naplóban) | `L35-D4`, `L35-D8` |
| `P8` | az `mcp` plugin gyári `instructions.md`-mintái (`prompts/plugins/mcp/examples/`): tudásbázis- és Confluence-olvasó (forrás-pontokra: a `conventions.md` sora és a `cycle-sources.md` *Confluence-oldalak* táblája), standard szerinti review (`validate_scan`, stabil `id`, `on_fatal: ask`, `skip_in_ci: true`); a `mcp/setup_plugin.md` pont-ajánlása és a minták választása | `L35-D2`, `L35-D5`, `L35-D10` |
| `P9` | a `jira` plugin bővítése (1.0.0 → 1.1.0): `issues_from` (`branch` / `cycle-sources`), a `read` bejárása (epic gyerekei, hivatkozott jegyek; `issues.json` / `issues.md`), `transition_map` (pont → váltás), több jegy jegyenkénti riporttal, `skip_issue_types`; a `check` a `transition_map`-es példánynál hívja a Jirát (token, a projekt státuszai jegytípusonként, a hiányzók és az elérhetők); a kimaradt jegyek `⚠` sora; a `setup_plugin.md` (a négy státusz kérdése az ideális és a tartalék javaslattal, a sorrend: titok → státuszok → token → `check` → a hibás sor újrakérdezése); T0 a meglévő álszerveres esetek (`tests/lib/t0plugins_notify.py:290-`) mintájára | `L35-D2`, `L35-D6`, `L35-D7`, `L35-D12` |
| `P10` | az új gyári `confluence` plugin (`prompts/plugins/confluence/`: `plugin.json`, `run.py`, `setup_plugin.md`): a cél a `conventions.md`-ből, a fő doksik + a leltár-összesítő, helyben frissítés ujjlenyomattal, a markdown → storage átalakítás, `check`, hiba → `SKIPPED`; T0 álszerverrel (`tests/lib/t0plugins_confluence.py`); a telepítő és a katalógus (`install-plugin.sh`/`.ps1`, ha listáz) | `L35-D2`, `L35-D8`, `L35-D9` |
| `P11` | a dokumentáció maradéka: a 9. szakasz azon sorai, amelyeket a `P1`–`P10` nem vitt (minden csomag a saját sorait a saját commitjában viszi); az `E10` grep-ellenőrzése; a meta-prompt kör-összefoglalója (angolul) | mind |
| `P12` | **élő próba** az `adam-demo`-n (`L35-D11`): a státuszok mérése, a teszt-jegyek (megerősítés után), a beállítás, egy ciklus `01`–`09a`; a talált hibák javítása a hozzájuk tartozó csomag mintájára | `L35-D11` |

## 6. Elfogadási próbák

- **`E1`** — egy scratch-repóban egy `improve-list99` ág (listával), a munkafán csak a `list98`: a `next-number`
  `100`-at ad; `--under 99` → `99.1`.
- **`E2`** — egy angol fejlécű lista (`Status:`, `Branch:`, `Source:`, angol státusz, angol commit-tárgyak) és egy
  magyar lista egyszerre: az `improvement-status.py --check`, a `can-implement`, a `can-merge` és az `issues`
  mindkettőt helyesen olvassa; az 54 meglévő kör táblája változatlan.
- **`E3`** — az `asdev` skillek, az `asdev-common.md` és a validátor angol: `grep -c` magyar ékezetes szavakra a
  szabályszövegben 0 (az idézett mezőnevek és példák kivételével); a közös szabály kimondja a munkanyelv szabályát.
- **`E4`** — a meta-prompt szabály-szakaszai, a `framework-development.md` és az `improvements/README.md` angol; a
  történeti részek az archívban, a meta-prompt mérete a mai ~360 KB töredéke; a skillek hivatkozásai élnek.
- **`E5`** — `plugin_loader.POINTS` 38 pont, a két új forrás-pont a helyén; a T0 `_catalog` és a `source-point-*`
  esetek zöldek; a `docs/{hu,en}/plugins.md` pont-ábrája és referenciája 38 pontot mutat (`grep -rniE "36 (pont|point)"` 0 találat).
- **`E5b`** — `on_fatal: ask` T0-esetek: `FAIL_FATAL` a `validate_scan`-en → a három választás kimenete (újrapróbálás
  `--only`-val, folytatás → `SKIPPED` a döntéssel és `⚠`, megállás); `on_fatal` nélkül a mai megállás; a CI-ben a
  `skip_in_ci` review-példány `SKIPPED`.
- **`E6`** — a `cycle-sources.md` olvasója a két táblát adja; az `01` és a `02` promptja (hu, en) a kérdést, a fájl
  írását és a forrás-pont hívását tartalmazza; a `phase-calls` T0 zöld.
- **`E7`** — a `conventions.md` sablonja és a `00` interjúja (hu, en) a két új sorral; a `doc_parsers` olvasói a
  mutatót vagy `None`-t adnak (`nincs`, `undecided`, `—`).
- **`E8`** — az `mcp` mintái (tudásbázis- és Confluence-olvasó, review) megvannak, a `setup_plugin.md` ajánlja őket.
- **`E8b`** — a `jira` plugin T0-esetei zöldek: `issues_from: cycle-sources` több jeggyel, epic-bejárás és
  link-bejárás álszerverrel, `transition_map` a négy ponton, már célstátuszban álló jegy, az epic hiányzó váltása
  (jegyenként `SKIPPED` okkal), `issues_from: branch` a mai viselkedéssel (visszafelé a meglévő esetek zöldek); a `check` álszerverrel: érvényes
  token és meglévő státuszok → `PASS`, hiányzó státusz → `FAIL_FATAL` a jegytípussal és az elérhető státuszokkal,
  `skip_issue_types` mellett a kihagyott típus nem hiba, 401 → `FAIL_FATAL` a token teendőjével; a `00` prompt (hu,
  en) a négy státusz kérdését és az újrakérdezést tartalmazza.
- **`E9`** — a `confluence` plugin T0-esetei zöldek (létrehozás, frissítés, változatlan tartalom, mappa-cél, hiba →
  `SKIPPED`, hiányzó beállítás → `FAIL_FATAL`, átalakítás: címsor, lista, tábla, kódblokk, `mermaid`, belső link).
- **`E10`** — a 9. szakasz minden sora végrehajtva, mindkét nyelven; a pontszám-grep (`36 pont|all 36|35 pont|all 35`)
  0 találat; a nyelvi paritás (default és `--strict`) és a doksi-fa zöld.
- **`E11`** — élő próba: az `AD` jegyek a ciklus pontjain a négy státuszon mennek végig (a `cycle-sources.md`
  minden jegye; az epic kimaradása, ha a workflow-ja nem tudja, okkal); a spec és a terv Források alszakasza a
  tudásbázisra és a jegyekre hivatkozik; a `validate_scan` review-példánya lefut; a doc-sync után a `dtdemo` mappában
  a fő doksik és a leltár-összesítő oldalai; egy második doc-sync változatlan tartalomnál nem nyit új verziót.
- **`E12`** — a keret tesztje (`--auto --plan`) zöld.

### 6.1 Tesztelés

A kör a tokenmentes rétegekkel zár (`type: auto`, `L35-D11`): a változás scriptekben (kapu, plugin-futtató,
`confluence` plugin, olvasók), promptokban és dokumentációban van — ezeket a T0 (új esetekkel), a T1 és a T1′
méri; a végigfutás (`e2e`) az Atlassian-részt nem próbálná (a fixture nem köt Atlassian-példányt), ezért nem kell.
A `list34` tesztje is ide tolódott (a Felhasználó döntése, 2026-12-05). Az Atlassian-bekötést az élő próba
(`P12`, `E11`) méri az `adam-demo`-n. Felmentett skip nincs.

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
- 2026-12-05 — `Q1` lezárva (a cél pontosítása után, két körben): `L35-D3`.
- 2026-12-05 — a Felhasználó kérésére (*„a dokumentációt is frissíteni kell minden ponton ahol szükséges”*) a 9.
  szakasz újramérve, soronként fájl:sorral (35 sor); közben talált: a két nyitólap Pluginok-sora ma is elavult (35 a
  36 helyett); a léptető példány a PR körében (`before_validate` a CI-ben) visszaléptetne → `L35-D7` `skip_in_ci`.
- 2026-12-05 — `Q12` (új, a Felhasználó kérdésére: mi lesz, ha a Confluence nem érhető el a fázisokban): `L35-D13` —
  a forrás-pontokon a `L34-D11` kérdése, a review-n új `on_fatal: ask`, CI-ben `skip_in_ci`.
- 2026-12-05 — `Q11` (új, a Felhasználó kérdésére: mi lesz, ha a státusz nem érhető el): `L35-D12` — a beállítás
  kérdezi és a Jirán ellenőrzi a négy státuszt, futás közben kihagyás és `⚠`.
- 2026-12-05 — `Q2` újranyitva a Felhasználó kérdésére (*„nem azt beszéltük hogy api-n keresztül megy a jira és mcp-vel a
  confluence?”*): „Jira REST, Confluence-olvasás MCP” → `L35-D2`, `L35-D6`, `L35-D7` átírva; új `P9` (a `jira`
  plugin bővítése), a csomagok `P12`-ig.
- 2026-12-05 — `Q9` lezárva: `L35-D11`. Minden kérdés lezárva; a csomagok, a próbák és a Dokumentáció kitöltve.
- 2026-12-05 — `Q10` lezárva: `L35-D10` (a `jira-issues.md` → `cycle-sources.md`).
- 2026-12-05 — `Q8` lezárva: `L35-D9`.
- 2026-12-05 — `Q7` lezárva: `L35-D8`.
- 2026-12-05 — `Q6` lezárva: `L35-D7`.
- 2026-12-05 — `Q5` lezárva: `L35-D6`.
- 2026-12-05 — `Q4` lezárva: `L35-D5`.
- 2026-12-05 — `Q3` lezárva: `L35-D4`.
- 2026-12-05 — `Q2` lezárva (a REST és az MCP előnyeinek megbeszélése után): `L35-D2`.

## 8. Végrehajtási utasítás

1. A csomagok az 5. szakasz sorrendjében (`P1` → `P12`), csomagonként egy commit
   (`feat|fix|docs: improve-list35 Pk — …`). A `P2` a `P3`/`P4` előtt: az angol lista-fejlécet a kapu már olvassa.
2. A `P3`–`P4` fordítás: a jelentés nem változik, csak a nyelv; ha a fordítás közben egy szabály ellentmondónak
   vagy elavultnak bizonyul, nem írod át — a Naplóba kerül, és egy későbbi körbe.
3. Minden csomag után a csomag által érintett tokenmentes szintek (`--type auto --level 0` …), a nyelvi paritás
   és a doksi-fa.
4. A `P12` élő próba kifelé ható lépései (Jira-jegyek létrehozása, Confluence-oldalak írása, az `adam-demo`
   commitjai, push) **csak a Felhasználó megerősítése után**; a bejelentkezés (OAuth) és a token beírása a
   Felhasználó keze — ott megállsz, és a pontos lépést adod.
5. A végén a keret tesztje a 6.1 terve szerint; zöld futás nélkül nincs `Végrehajtás kész`.

## 9. Dokumentáció

Mérve (2026-12-05, `grep -rEc` a `docs/hu`, `docs/en`, `README.md`, `README-HU.md`,
`ale-spec-directory-structure.md`, `improvements/framework-development.md`, `improvements/README.md`,
`prompts/lang/{hu,en}/plugins-readme.md` fában, a megváltozó fogalmakra: a pontszám (`36 pont|all 36`), a gyári
pluginok felsorolása (`testmo`), `spec_sources|forrás-pont`, `validate_scan`, `after_doc_sync`, `LLD`,
`<jira>|--jira|jira`, `docs-generated`, `local.env`, `cycle-design-input`, `MCP|.mcp.json`, `asdev-|meta-improve|
improvement-gate`). **Minden sor mindkét nyelven** (`docs/hu` és `docs/en`, a két nyitólap, a két `plugins-readme.md`),
ugyanabban a csomag-commitban, amelyik a változást hozza; a sorszámok a `hu` fára szólnak, az `en` párja ugyanott.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/plugins.md` | `:35` a pontok, `:65` *A pont-referencia — mind a 36 pont*, `:399` a `catalog` példa | 38 pont; a két új sor a referenciában (`cycle_open_sources`, `implement_sources`: mikor fut, mappa, következmény, quick-flow: nem, CI: nem); a pont-ábra (`anchor-map`) | `L35-D5` |
| `docs/{hu,en}/plugins.md` | `:117` a forrás-pontok | az `01` és a `06` forrás-pontja; a `cycle-sources.md` mint a forrás bemenete | `L35-D5`, `L35-D10` |
| `docs/{hu,en}/plugins.md` | `:94`, `:169` a `validate_scan` következménye | az `on_fatal: ask` (a három választás, a Felhasználó döntésével `SKIPPED`, a `⚠`); `:175` a DoD mondata ezzel | `L35-D13` |
| `docs/{hu,en}/plugins.md` | `#jira` | 1.1.0: `issues_from`, a `read` bejárása (`issues.json` / `issues.md`), `transition_map`, `skip_issue_types`, a `check` Jira-hívása (státuszok jegytípusonként), a kimaradt jegyek `⚠` sora, a léptető példány `skip_in_ci`-je és oka | `L35-D6`, `L35-D7`, `L35-D12` |
| `docs/{hu,en}/plugins.md` | `#mcp` | a gyári minták (tudásbázis- és Confluence-olvasó, review `on_fatal: ask` + `skip_in_ci`) | `L35-D2`, `L35-D13` |
| `docs/{hu,en}/plugins.md` | új szakasz `#confluence`; a gyári pluginok táblája | a `confluence` plugin (cél a `conventions.md`-ből, mi kerül fel, helyben frissítés, ujjlenyomat, átalakítás, hiba → `SKIPPED` + `--only`, a token) | `L35-D8`, `L35-D9` |
| `docs/{hu,en}/plugins.md` | új recept: *Atlassian-bekötés* | a teljes bekötés lépésenként: `conventions.md` két sora, az Atlassian MCP-szerver és a bejelentkezés, a token a `local.env`-ben, a `jira` `read` (`cycle_open_sources`, `spec_sources`) és léptető példány (a négy státusz kérdése), az `mcp` olvasók (forrás-pontok) és a review (`validate_scan`), a `confluence` (`after_doc_sync`) | `L35-D2`–`L35-D13` |
| `docs/{hu,en}/plugins.md` | a titkok bekezdése (`local.env`) | a két REST-plugin közös Atlassian-tokenje, példányonként saját változónévvel; az MCP-hez nincs token | `L35-D2` |
| `README.md`, `README-HU.md` | `:318` a Pluginok sor: *all 35 anchors* / *mind a 35 pont* (**ma is elavult**: a valódi szám 36) | 38 | `L35-D5` |
| `README.md`, `README-HU.md` | `:174` (hu) az értesítés sora (`webhook`, `jira`, `command`); a gyári pluginok felsorolása (`testmo`-s sor) | egy mondat az Atlassian-bekötésről (céges tudásbázis és projekt-dokumentáció Confluence-ből, Jira mint a ciklus bemenete és a jegyek léptetése, a generált dokumentumok Confluence-be); a `confluence` a felsorolásban | `L35-D2` |
| `README.md`, `README-HU.md` | `:168` *50 Python files are installed* | mérve a végrehajtáskor: ha a telepített Python-fájlok száma változik (az új `confluence/run.py` a plugin-kódokkal települ-e), a szám | `L35-D2` |
| `docs/{hu,en}/README.md` | `:29` a Pluginok sor (*mind a 36 pont*); a gyári pluginok felsorolása | 38; a `confluence` | `L35-D5`, `L35-D2` |
| `docs/{hu,en}/installation.md` | `:155` az `install-plugin` bekezdése (a plugin-kódok listája, a pontszám, `local.env`) | a `confluence` a kódok között; 38 pont; az Atlassian-token helye | `L35-D2`, `L35-D5` |
| `docs/{hu,en}/full-flow.md` | `:175` a pontok (36); az `01`, `02`, `06`, `07`, `08`, `09a` lépései (a `spec_sources` és az `after_doc_sync` sorai) | 38; az `01` Jira-bemenete és a `cycle-sources.md`, a `cycle_open_sources`; a `02` megadott Confluence-oldalai; a `06` `implement_sources`-e; a `07` review-ja és az `on_fatal: ask`; a `08` közzététele; a léptetés a négy ponton | `L35-D5`–`L35-D10`, `L35-D13` |
| `docs/{hu,en}/skills-and-agents.md` | `:12` `as-add-cycles` (bemenet: *HLD/LLD vagy leírás*); `as-write-spec`, `as-implement`, `as-doc-sync` sorai | a bemenetben a Jira-kulcs / kulcslista és a Confluence-oldalak, a kimenetben a `cycle-sources.md`; a forrás-pontok; a közzététel | `L35-D5`, `L35-D6`, `L35-D9`, `L35-D10` |
| `docs/{hu,en}/cycle-artifacts.md` | a ciklus mappájának táblája; a forrás-pontok mappái | a `cycle-sources.md` sora; a `plugins/cycle_open_sources/`, `plugins/implement_sources/` | `L35-D5`, `L35-D10` |
| `docs/{hu,en}/quality-gates.md` | `SRC1` | az `01` roadmap-blokkjának *Források* sora és a `06` forrás-nyoma | `L35-D5` |
| `docs/{hu,en}/self-healing-loops.md` | `:136` a `validate_scan` sora | az `on_fatal: ask`: a hurok nem javít, a Felhasználó dönt (újrapróbálás / folytatás review nélkül / megállás) | `L35-D13` |
| `docs/{hu,en}/troubleshooting.md` | a forrás-pont és a Jira sorai (`:66` ágnév-sablon) | új sorok: a léptetés kimaradt jegyei (`⚠`) és teendője; a `check` státusz-hibája (a hiányzó és az elérhető státuszok); a Confluence kiesése fázisonként (a kérdés, az `on_fatal: ask`); a közzététel pótlása `--only`-val; az MCP-bejelentkezés hiánya | `L35-D7`, `L35-D9`, `L35-D12`, `L35-D13` |
| `docs/{hu,en}/conventions.md` | a `Project references` (`LLD` sorai) | a két új sor (céges tudásbázis, Confluence-közzétételi cél); a mutató lehet Confluence-URL, az olvasása `mcp`-példánnyal. A `:27`, `:39`, `:42` (ágnév, `<jira>`) mérve: nem változik | `L35-D4`, `L35-D8` |
| `docs/{hu,en}/living-docs.md` | a `docs-generated/` és a `Project references` | a Confluence-közzététel (mi, mikor, helyben frissítés, a forrás továbbra is a repó); a két új sor | `L35-D8`, `L35-D9` |
| `docs/{hu,en}/concepts.md` | `:38` *Nem jegykezelő* | marad a mondat lényege (a keret nem jegykezelő), kiegészítve: a ciklus bemenete lehet Jira-jegy / epic, a jegyek a ciklus pontjain léptethetők (`jira` plugin) | `L35-D6`, `L35-D7` |
| `docs/{hu,en}/alespec-sdlc.md` | `:304` *A Jira és a jegykezelés* (három érintkezési pont) | a negyedik és ötödik: a Jira mint a ciklus bemenete (`cycle-sources.md`) és a léptetés a négy ponton; egy bekezdés a Confluence-ről (tudásbázis, közzététel) | `L35-D6`, `L35-D7`, `L35-D9` |
| `docs/{hu,en}/existing-project.md` | `:14` az ágnév `<jira>` helyőrzője | `<jira>` = a fő kulcs; a meglévő projekt `conventions.md`-je a két új sorral (`/as-project-setup references`) | `L35-D4`, `L35-D6`, `L35-D8` |
| `docs/{hu,en}/lightweight-flow.md` | a Jira említése | egy mondat: a gyors út nem kap forrás-pontot és `cycle-sources.md`-t; a léptetés pontjai közül csak az ott is futók (mérve a végrehajtáskor) | `L35-D5`, `L35-D7` |
| `docs/{hu,en}/centralized-ci.md` | `:382` a CI-ben futó pontok; `:688` a titkok táblája | a léptető és a review-példány `skip_in_ci`-je és oka; a táblában a `jira` / `confluence` token sora (csak ha a projekt a CI-ben is futtat ilyen példányt) | `L35-D7`, `L35-D13` |
| `docs/{hu,en}/upgrade.md` | a frissítés lépései | a két új `conventions.md` sor (`/as-project-setup references`); a `jira` 1.1.0 (`install-plugin --force`, a meglévő példány a mai módon fut: `issues_from: branch`); 38 pont | `L35-D4`, `L35-D5`, `L35-D8`, `L35-D9` |
| `docs/{hu,en}/process-diagram.md` | `:27` *User Input: HLD/LLD vagy leírás*; `:188` a plugin-pontok bekezdése | a bemenetben a Jira és a Confluence; a forrás-pontok (az `01`, `02`, `03`, `06` vázlata előtt) egy mondatban | `L35-D5`, `L35-D6` |
| `docs/{hu,en}/platform-integration.md` | `:73` az MCP öröklése | az Atlassian MCP-szerver platformonkénti beállítása (Claude Code: `.mcp.json`; a többi platform a saját MCP-beállításával) és a bejelentkezés; a forrás-pontok és a review modellel futnak | `L35-D2` |
| `docs/{hu,en}/routes.md` | `:40-50` a bemenetek hídja az `01` felé | a Jira-kulcs / kulcslista és a Confluence-oldalak mint az `01` bemenete (`cycle-sources.md`) | `L35-D6`, `L35-D10` |
| `prompts/lang/{hu,en}/plugins-readme.md` | a telepített plugin-leírás (a `validate_scan`, az MCP) | a `confluence`, a `jira` 1.1.0 és az `mcp` minták egy-egy sora; 38 pont, ha említi | `L35-D2`, `L35-D5` |
| `ale-spec-directory-structure.md` | `prompts/plugins/`, a ciklus mappája, `improvements/`, a pontszám | `confluence/`, `mcp/examples/`, a `cycle-sources.md`, a magyar archív (`improvements/meta-improve-history-hu.md`), 38 pont | `L35-D2`, `L35-D3`, `L35-D5`, `L35-D10` |
| `improvements/README.md`, `improvements/framework-development.md` | egész | angolul; a munkanyelv szabálya; a kétnyelvű kapu (a fejléc-mezők és commit-tárgyak két alakja) | `L35-D3` |
| `improvements/meta-improve-prompts.md` | a szabály-szakaszok, a prompt-tábla, „A promptok aktuális állapota” | angolul; a történet az archívba; a kör összefoglalója angolul | `L35-D3` |
| `docs/{hu,en}/quick-start.md`, `model-selection.md` | `:74` a ciklus mappája; `:29` a `validate_scan` ágense | mérve: nem érintett (a `cycle-sources.md` csak Jira-forrásnál keletkezik; az ágens-modell nem változik) | — |
| a többi `docs/{hu,en}` oldal | — | mérve: a fogalmak egyike sem fordul elő bennük — nem érintett | — |

**A végrehajtás ellenőrzése (`E10`):** a csomagok után újra a fenti `grep`, és mindkét nyelven: a `36 pont|all 36|35
pont|all 35` 0 találat; minden fenti sor a változással; a nyelvi paritás (default és `--strict`) és a doksi-fa zöld.
