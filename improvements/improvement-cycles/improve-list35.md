# `list35` — Atlassian-bekötés: céges tudásbázis és projekt-dokumentáció Confluence-ből, a generált dokumentumok Confluence-be, Jira mint a ciklus bemenete és a jegyek léptetése; az `asdev` skillek angolul

> **Állapot:** `Master merge kész` (2026-12-07) — a Felhasználó döntésével a végső állapot keret-tesztje nélkül; a teszt később pótlandó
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

- 8 skill (`improvements/improvement-prompts/skills/asdev-*/SKILL.md`, 78–142 sor), a közös szabály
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

- **36 pont** (`prompts/scripts/plugin_loader.py:75-92`, `POINTS`). Az `01`-nek csak `after_cycle_open` pontja van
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
- **Az ágnév `<jira>` helyőrzője**: `prompts/scripts/cycle-open.py:120`, a ciklusnyitás ága `:1005-1007` (`branch_name` `:288-293`; a
  `small-change` ága `:594-599`) — ha a `conventions.md` ágnév-sablonjában `<jira>` áll, a `--jira <kulcs>` kötelező; az `01` megkérdezi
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
  olvasó plugin nincs. Ehhez az `mcp` 1.0.0 → **1.1.0** (`Q17`): ma a modell egy eszközt hív, egyszer
  (`prompts/plugins/mcp/mcp.md:12`, `:39`), az olvasónak és a review-nak viszont keresés és oldalanként egy lekérés
  kell. A példány több eszközt sorolhat fel (`tools: [...]`; a mai `tool` marad az egyeszközös rövid alak), és a
  modell legfeljebb `max_calls` hívást tesz (alapértéke 10; az újrapróbálás is hívásnak számít; ha `tool` és `tools`
  is áll, a `tools` érvényes; a nyers válaszok `mcp-reply-<n>.md`). A határ elérése nem hiba: a modell az addigi
  válaszokból dolgozik, és egy `warnings` sor kimondja (`Q14`). A meglévő példányok változatlanul futnak. Az MCP-hez nem kell token: a fejlesztő a saját fiókjával egyszer bejelentkezik (OAuth).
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
  `-tasks.md`, `-validation.md`); a nyelvet a kör első fejlécsorának mezőneve rögzíti (`Állapot:` → magyar,
  `Status:` → angol; új fejlécsor nincs), a kör végéig az marad.
- **A kapu és az állapot-tábla** (`improvement-gate.py`, `improvement-status.py`) mindkét nyelvű fejléc-mezőt,
  szakaszcímet, státusz-értéket és commit-tárgyat olvassa; a meglévő magyar körök (53 + 1 hibajavítás) érvényesek maradnak.
  **Az angol szókészlet** (`Q15`): fejléc `Status:`, `Branch:`, `Source:`; státuszok `In specification` →
  `Ready for implementation` → `In implementation` → `Implementation done` → `Merged to main` (a magyar öt
  sorrendben); szakaszok `Questions` (a nyitott kérdés szava `open`), `Log`, `Execution` (a `-tasks.md`-ben),
  `Specification` (a `-tasks.md` B szakasza); commitok `docs: improve-listNN — intake` / `docs: bugfix-<slug> —
  intake`, `docs: improve-listNN — validated, Ready for implementation` / `docs: bugfix-<slug> — validated, Ready for
  implementation` (a végrehajtás `feat|fix|docs: improve-listNN Pk — …` alakja közös); a tesztterv alszakasza
  `### 6.1 Testing`; a spec-kit körök `Vázlat` státusza → `Draft`. **Az állapot-tábla**
  (`improvement-status.md`) feliratai angolok, a régi magyar körök státusza az angol párjával jelenik meg.
  *Alap:* 2.2, a meta-prompt mért felosztása (`awk` a `## ` címekre, 2026-12-05), `Q1`.

**`L35-D4` — a céges tudásbázis: új sor a `Project references`-ben** (`Q3`). A `conventions.md`
`## <sec:cv_references>` szakasza új sort kap (*Company knowledge base* / *Céges tudásbázis*: a mutató — egy
Confluence-tér vagy -oldal URL-je — és egy mondat, mire való: kódolási, komment- és API-standardok, tervezési
szabályok). A `00` a referenciák interjújában rákérdez (`00-project-setup.md:94` mintájára; mondható: `nincs —
<indok>`), a ciklus indításakor nem. Az olvasó `mcp`-példány `instructions.md`-je a címet ebből a sorból veszi,
külön nem tárolja. Az LLD és a többi sor mutatója ma is lehet URL (`doc_parsers.lld_pointer`,
`doc_parsers.py:1741-1750` — a nem üres, nem `undecided` érték elfogadott), az olvasása Confluence-URL-nél az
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
  epicnél a gyerekeit (`parent = <kulcs>` JQL — Cloudon a `GET /rest/api/2/search/jql` végponton, mert a régi
  `/rest/api/{2,3}/search` keresést az Atlassian kivezette; `deployment: datacenter`-en a `/rest/api/2/search`-ön;
  régebbi Jirán az *Epic Link*), más jegynél a hivatkozott jegyeit
  (issue links); **listánál** a megadott jegyeket olvassa (bejárás nélkül). A kimenet a példány `out_dir`-jében
  (`issues.json`, `issues.md` — a jegyek mezői, a leírásokkal); az `01` ebből egészíti ki a táblát (`gyerek` /
  `hivatkozott` sorok). A `spec_sources`-re kötött `read` példány ugyanezt a táblát olvassa, a story-k leírása a
  spec forrása.
- A ciklus jegylistája: a `cycle-sources.md` *Jira-jegyek* táblája (`L35-D10`; kulcs, típus, cím, szerep: `fő` /
  `gyerek` / `hivatkozott` / `megadott`) — a nyitáskor rögzül, a ciklus fájljaként commitolva; ezt olvassa a `spec_sources`
  (a story-k a spec forrásai) és a léptetés (`Q6`). A fájl alakja gépi (egy tábla), hogy a példányok és egy esetleges
  kapu ugyanazt lássák.
- Az ágnév `<jira>` helyőrzője (`cycle-open.py --jira`, 2.3) az első — fő — kulcsot kapja; a sablon nem változik.
  *Alap:* 2.3, `Q5`.

**`L35-D7` — a léptetés: egy `jira`-példány négy ponton, a ciklus minden jegyén** (`Q6`; a státuszok a Felhasználó
2026-12-05-i leírása szerint).
- A bekötés (a `jira` plugin új `transition_map` beállítása: pont → a váltás vagy a célstátusz neve, projektenként
  átírható; a mai `transition` egy-pontos beállítás marad) és az ideális megfeleltetés; a tényleges státuszneveket a
  beállítás kérdezi és ellenőrzi (`L35-D12`): `after_cycle_open` → `In Sdd Spec`; `before_implement` → `In Sdd Impl`;
  `before_validate` → `In Sdd Validate`; `after_create_pr` → `In Human Review` (`09a-create-pr.md:104,186`). A jegy a `05` elemzésén és a kézi teszttervén át `In Sdd Spec`-ben marad, a
  validálás ismételt köreiben `In Sdd Validate`-ben.
- **Mely jegyek:** a `cycle-sources.md` *Jira-jegyek* táblájának minden sora (`L35-D6`). A már célstátuszban álló jegyet a plugin nem
  bántja; ha egy jegy workflow-jában nincs meg a váltás (például az epicnél), az a jegy kimarad, és a riport okkal
  nevezi meg.
- **Hiba nem állít meg fázist:** elérhetetlen szervernél, HTTP-hibánál, ismeretlen váltásnál `SKIPPED` az okkal
  (a `jira` plugin mai szabálya, `run.py` fejléce); hiányzó `cycle-sources.md` vagy üres *Jira-jegyek* tábla (`nincs` Jira-bemenet, quick-flow) →
  `SKIPPED` az okkal; több jegynél a riport jegyenként sorolja az eredményt.
- **A megállás-ágon nincs váltás:** `stopped` futásnál (`point.stopped`, például az `after_create_pr` `--stopped`-dal,
  `09a-create-pr.md:103`, amikor PR nem nyílt) a léptető példány nem vált: `SKIPPED` az okkal (`stopped run — no
  transition`), a `testmo` mintájára (`prompts/plugins/testmo/run.py:1035-1036`).
- **A könnyített utakon:** a quick-flow a négy léptető pont közül csak a `before_validate`-et futtatja
  (`docs/hu/lightweight-flow.md:166`); `cycle-sources.md` ott nincs, így a példány `SKIPPED` (lásd fent). Az apró út
  (`small-change`) egyiket sem futtatja.
- **PR nélküli projektben** (közvetlen beolvasztás, `09`) az `In Human Review` sor alapból nincs bekötve; a `00`
  beállító interjúja a `before_merge_deploy_test`-et ajánlja helyette, ha a csapat kéri.
- **A PR körében (központi CI) a plugin szabálya dönt** (`Q13`): egy léptető példány, `skip_in_ci` nélkül. A CI-ben
  a validálás pontjai — köztük a `before_validate` — újra lefutnak (`docs/hu/centralized-ci.md:382`), és a már
  `In Human Review`-ban álló jegyet visszaléptetnék `In Sdd Validate`-be: ezért a `jira` plugin a CI-ben
  (`alespec_plugin.in_ci()`) a `before_validate`-en nem vált (`SKIPPED`, ok: `CI run — no transition on
  before_validate`). Az `after_create_pr` a CI-ben is fut, ha a CI nyitja a PR-t (`centralized-ci.md:382`,
  `09a-create-pr.md:180`): ott a plugin vált (`In Human Review`). Az `after_cycle_open` és a `before_implement` a
  CI-ben nem fut. **Központi CI mellett az Atlassian-token a CI titok-tárába mindig kell** (`Q16`): a PR minden
  körében a `plugin-run.py --preflight` (`:789-820`) a `CI_POINTS`-ra (`:125-126`, köztük a `before_validate`)
  kötött `command` példányok `check`-jét futtatja, és a `check` nem tudja, melyik pont miatt fut; a `jira` `check`-je
  hiányzó titoknál `FAIL_FATAL` (`run.py:174-182`). A `check` a CI-ben (`in_ci()`) csak a titok meglétét nézi, a
  Jirát nem hívja (`L35-D12`; a titkok táblája: `centralized-ci.md:684`).
- **A vegyes eredmény:** ha legalább egy jegy lépett vagy már célstátuszban áll, a példány `PASS`, a kimaradt
  jegyek okkal a `warnings`-ban (`Q14`); ha egy sem, `SKIPPED` az okkal.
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
  oldal — a meglévő `test-inventory/<kategória>/<kategória>-inventory.md` (az `adam-demo`-ban `unit-inventory.md`,
  `integration-inventory.md`) —, tételenként (`TI-*.md`) nem (a tételek a Testmóban, `list34`). A ciklus
  `specs/` dokumentumai nem.
- **Hol, mikor:** a `confluence` plugin (`type: command`, `L35-D2`) alap-bekötése az `after_doc_sync` (a zöld kapu
  után, a záró commit előtt, `08-doc-sync.md:100`); a cél a `conventions.md` sora (`L35-D8`) — Confluence-mappa
  (`/folder/<id>`, a teszthez `…/spaces/dtdemo/folder/4325642`) vagy szülőoldal.
- **Hogyan:** Confluence REST v2 (`/wiki/api/v2/pages`; a cél mappánál vagy oldalnál `parentId`, a mappa a
  `/wiki/api/v2/folders` alatt; a létező oldal keresése cím és tér szerint; az ujjlenyomat a `/pages/{id}/properties`
  alatt). Oldalanként a dokumentum útvonalából képzett, állandó cím (a projekt nevével előtagolva); létező
  oldalnál **helyben frissítés** új verzióval (a Confluence verziótörténete marad), különben létrehozás; változatlan
  tartalomnál nincs új verzió (tartalom-ujjlenyomat az oldal tulajdonságában). A markdown → Confluence storage
  átalakítás a plugin saját, csak szabványos könyvtárat használó kódja (a gyári pluginok mintája: `urllib`,
  `json` — mért, 2026-12-05): címsorok, listák, táblák, kódblokkok (a `mermaid` blokk kód-makróként), linkek,
  kiemelés; a `docs-generated/` belső linkjei a megfelelő oldalra mutatnak; a fel nem kerülő fájlra (például egy
  `TI-*.md` tételre) mutató link sima szöveg marad a fájl repóbeli útvonalával, nem törött Confluence-link.
- **Hiba:** elérhetetlen szerver, HTTP-hiba, hiányzó token futás közben → `SKIPPED` az okkal (a `jira` plugin
  mintájára): egy Confluence-kiesés nem tartja vissza a doc-sync commitját; a pont kimenete és a záró üzenet `⚠`
  sora megnevezi (a plugin-válasz `warnings` mezőjén át, `L35-D12`, `Q14`), a pótlás `plugin-run.py --point after_doc_sync --only <példány>`. Hiányzó beállítás (a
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
- **Élő próba** (`E11`, a `P12` csomag): az `adam-demo`-n egy valódi ciklus az `01`-től a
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
  (3) a fejlesztő beírja a tokent és az e-mailt; (4) **a `check` hívja a Jirát** (csak a CI-n kívül, `Q16`; a CI-ben csak a titok meglétét nézi): a token érvényes-e, és a projekt
  státuszai jegytípusonként (`GET /rest/api/2/project/<kulcs>/statuses`) tartalmazzák-e a megadott négy nevet.
  Hiánynál a `check` `FAIL_FATAL`, és jegytípusonként megnevezi a hiányzót **és az elérhető státuszokat**; a `00` ebből
  újra kérdez (csak a hibás sort), majd újra ellenőriz. Az a jegytípus (például az Epic), amelynek workflow-jában a
  státusz nincs meg, nem hiba, ha a fejlesztő így fogadja el: a `check` kiírja, a beállítás rögzíti
  (`skip_issue_types`), futáskor ezek a jegyek okkal kimaradnak.
- A `check` eddig nem hívta a Jirát (`run.py` fejléce: *„The check never calls Jira”*); a `transition_map`-es
  példánynál a CI-n kívül hívja (`Q16`), a többinél (`read`, `comment`) a mai módon nem.
- **Futás közben** (`L35-D7`): egy jegy, amelynek mostani státuszából nincs váltás a célhoz, kimarad, a többi lép, a
  fázis nem áll meg; a fázis záró üzenete egy `⚠` sorban kiírja a kimaradt jegyeket az okkal (`Q14`: a
  plugin-válasz új, nem kötelező `warnings` mezőjén át — lásd lent).
- **A figyelmeztetés útja** (`Q14`): a plugin-válasz (`prompts/scripts/plugin-result.schema.json`) új, nem kötelező
  `warnings` mezőt kap (szövegek listája; a `contract` marad `1`, a régi válasz érvényes). A `plugin-run.py` minden
  státusznál (`PASS`, `SKIPPED`, `FAIL_*`) kiírja `⚠ <példány>: <szöveg>` alakban, a `plugin-run-summary.json`-ba is
  felveszi; a `prompts/shared-{hu,en}/plugin-point.md:19` a `⚠` sorok között ezeket is a záró üzenetbe viteti. A
  `jira` (kimaradt jegyek) és a `confluence` (kiesés, kimaradt oldal) ezen jelez; a `L35-D13` `⚠` sora (review
  nélküli folytatás) a futtató saját sora. Több lépéses út (köztes státuszokon át)
  nincs: a köztes váltások mellékhatással járhatnak (validátor, kötelező mező, értesítés). *Alap:* 2.3, `Q11`.

**`L35-D13` — a Confluence kiesése a fázisokban: a fázis megkérdez** (`Q12`; a Felhasználó: *„kérdezzen rá”*).
- **A forrás-pontokon** (`cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`,
  `implement_sources`) a `list34` `L34-D11` szabálya érvényes, változatlanul: a fázis megkérdez — újrapróbálás
  (ajánlott, legfeljebb háromszor) / folytatás forrás nélkül (a dokumentum Források alszakasza, az `01`-ben a
  roadmap-blokk kimondja, mi maradt ki) / megállás (`--mark-stopped`).
- **A standard szerinti review-n** (`validate_scan`, `L35-D5`): ma a `FAIL_FATAL` itt megállítja a validálást
  (`docs/hu/plugins.md:169`). Új keret-mező: `on_fatal` (a `FRAMEWORK_FIELDS` része, `plugin_loader.py:70`; értéke
  `stop` | `ask`, alap: `stop`, a mai viselkedés; csak a `validate_scan`-en hat, más ponton a `plugin_loader`
  figyelmeztet; az `mcp` review-mintája `ask`-kal jön). `ask` mellett a validálás a `FAIL_FATAL`-nál ugyanazt a három választást kínálja:
  újrapróbálás (csak a példány, `--only`) / folytatás review nélkül — egy új futtató-kapcsoló rögzíti
  (`plugin-run.py --point validate_scan --round-dir … --accept-skip <példány> --reason "<ok>"`): a
  `plugin-run-summary.json`-ba a példány `SKIPPED` lesz `user_decision` mezővel, a validálási riport és a záró üzenet `⚠` sorral mondja ki, hogy a tudásbázis szerinti review
  elmaradt (a DoD „`PASS` vagy `SKIPPED`” így teljesül, de látszik) / megállás.
- **A PR körében (központi CI)** nincs kit kérdezni, és az Atlassian MCP személyes bejelentkezése sincs meg: a
  review-minta alapból `skip_in_ci: true`. Az `mcp`-nek ma nincs ilyen beállítása, és a modell bemenete nem kap
  CI-jelzőt (`alespec_plugin.in_ci()` csak a command-pluginoké): ezért a `plugin-run.py` a modellel futó (`mcp`,
  `agent`) példányt `plugin_settings.skip_in_ci: true` és `alespec_plugin.in_ci()` mellett modellhívás nélkül
  `SKIPPED`-nek írja (a `--no-model` ágának mintájára); az `mcp` és az `agent` `plugin.json` alapértékei közé
  `skip_in_ci: false` kerül; a PR-riport egy sorban kimondja, hogy a tudásbázis szerinti review a
  helyi validálásban futott.
- **A közzététel** (`after_doc_sync`) nem kérdez: `SKIPPED` + `⚠`, pótlás `--only`-val (`L35-D9`) — a doc-sync
  commitja nem vár a Confluence-re.
- **A beállításkor** a `check` `FAIL_FATAL`-ja a teendővel (bejelentkezés, token); a beállítás nem zárul.
  *Alap:* `docs/hu/plugins.md:94,117,169`, `Q12`.

**`L35-D14` — a központosított zárás szabály alapú változata: `--ci-agent none`** (`Q19`; a Felhasználó, 2026-12-06:
*„mikor rákérdez, hogy central vagy local CI, és a central-t választjuk, akkor kéne még egy kérdés, hogy ale-spec lesz
e használva a ci-ben vagy szabály alapú lesz. Ha lesz, csak akkor kell ez a választó képernyő”* — a CI-ágens menüje;
*„most készüljön, ebben a körben”*).
- **A telepítő** (`install.sh`, `install.ps1`) a `Centralized` válasz után új kérdést tesz fel: *Will ale-spec run on
  CI?* — `1) Yes, ale-spec` (utána a CI-ágens mai menüje) · `2) No, rule-based`. A 2. válasz értéke a meglévő
  kapcsoló új értéke: `--ci-agent none` (`-CiAgent none`). A `none` mellett a `--ci-agent-command` és a
  `--ci-agent-permissions` hiba (`exit 2`).
- **Mit jelent:** a fejlesztő oldala változatlan (a `/as-create-pr` megnyitja a PR-t és megáll); a CI-n a keret
  **nem fut** — a PR-t a szolgáltató szabályai viszik (kötelező reviewer, a projekt saját pipeline-ja, branch
  policy), a beolvasztás után az `/as-finish-pr` zár. A fő ág behozása, a verzió-léptetés, a PR körének validálása
  és a pipa itt nem fut (a szolgáltatónál beolvasztott izolált PR mintájára; ha kell, a projekt pipeline-jáé).
- **Hol rögzül** (a Felhasználó választása: *„--ci-agent none”*): a `.ci/`-be csak egy `README.md` kerül, a
  `CI_AGENT="none"` és a `CI_PROVIDER` sorral, belépő nélkül. Így a `/as-project-setup` mai felismerése marad (a
  `.ci/` léte → `SDD mode: centralized`), a belépő hiánya mondja, hogy CI-ágens és selftest nincs; az öröklés
  (`install-helper.py --print-git-provider`) a README sorait olvassa, ha nincs `ci-run-skill.sh`. A
  `SUPPORTED_CI_AGENTS` (és vele a teszt-mátrix) nem bővül: a `none` külön állandó (`CI_AGENT_NONE`).
- **Az ágens-fájlok** a `.gitignore`-ban maradnak, mint izolált úton (a CI nem futtatja a keretet a repóból).
- **A `09a` farka** (`phase-close.py`): szabály alapú zárásnál a CI mondata helyett a szabályoké
  (`pc_09a_rules`), a parancs ugyanaz (`/as-finish-pr`).
  *Alap:* `install.sh:683-772`, `install-helper.py:522` (`copy_ci_scripts`), `:2640` (`print_git_provider`),
  `prompts/skills-hu/09c-finish-pr.md:30` (*„ahogy a projekt akarja (ágenssel vagy anélkül)”*),
  `prompts/skills-hu/09a-create-pr.md:188`.

**`L35-D15` — üres projektben előbb a pluginok: `Setup state: plugins-only`** (`Q20`; a Felhasználó, 2026-12-07:
*„ha még semmi sincs, és kiadom az as-project-setup -ot akkor kérdezze meg, hogy akarok e dokuemntum kezelő plugineket
haználni, mert akkor azoknak a beállításával kezdejme, és utána futtassam újra ezt”*; *„de ne korlátozzuk ezekre a
pluginekre. bármilyen plugint lehessen üres projektben példányosítani”*; *„Lehet mindig angul a convensin.md-ben ez a
státusz”*; *„most csináld meg, és a dokumentációt is firssísd majd”*).
- **Az első kérdés üres projektben** (nincs `conventions.md`, a parancs nem visz szakasz-szót): akar-e a Felhasználó
  előbb dokumentum-kezelő pluginokat beállítani (`confluence-docbridge`, `knowledge-base`, `jira`) — ajánlott, ha az
  LLD nem a repóban van. Igen → előbb a pluginok, a végén az újraindítás (MCP-szerver felvétele után kell) és a
  `/as-project-setup` újrafuttatása; nem → a mai út.
- **Bármely plugin példányosítható üres projektben** (`/as-project-setup plugins` / `<példány>` `conventions.md`
  nélkül is fut). Minden plugin csak a saját sorait írja (a `setup_plugin.md`-je szerint); ha nincs `conventions.md`,
  a beállítás a félkész alakját hozza létre: a formátum-jelölő, a `**Setup state:** plugins-only` sor egy
  magyarázó mondattal (**mindig angolul**), és a pluginok sorai — más szakasz és `undecided` nem.
- **Egy kapu:** a `main-ahead-check.py` új 0. lépése minden fázist `exit 1`-gyel megállít a `/as-project-setup`
  paranccsal (CI-ben és a fő ágon is); a formátumot és a kötött mezőket ilyenkor nem kéri számon. Kivétel az
  `as-project-setup` és az `as-help`, az `as-cycle-status` csak figyelmeztet, a CI `--format-only`-ja is megáll.
- **A második futás** a `plugins-only` állapotból folytat: a pluginok sorait nem kérdezi újra; egy **új,
  ciklus nélküli forrás-ponton** (`project_setup_sources`, a katalógus első pontja, 39 pont; mappa:
  `specs/project-setup/plugins/project_setup_sources/attempt-NN/<példány>/`, a bemenetben nincs `cycle`) elolvastatja a
  bekötött forrásokat (a `confluence-docbridge` `design-input` szerepe ide is köt), és a javaslatait ezekből teszi; a
  minőségellenőrzés után törli a mezőt. A régi szabály („a `conventions.md` megléte a kész jel, külön státuszmező
  nincs”) így változik: a kész jel a léte a mező nélkül.
- **Commit:** az első futás a `feature/project-setup` ágra (visszaintegrálás nélkül, a fő ágra csak a kész fájl
  kerül); a második futás commitjába a `specs/project-setup/` nyoma is (a `pages/` oldalszövege soha).
  *Alap:* `prompts/skills-hu/00-project-setup.md:280` (a régi kész-jel szabály), `prompts/scripts/main-ahead-check.py`
  (a belépő), `prompts/plugins/confluence-docbridge/setup_plugin.md:13` (a `design-input` csak ciklus-ponton futott),
  improvements/brainstorm/16 (a tervezés).

**`L35-D16` — a titoknevek azonosítóját a beállítás mindig megkérdezi** (`Q21`; a Felhasználó, 2026-12-07:
*„nem kerülhetne bele egy emberi értemezésre használható szó is, pl lld vagy amit a user megad”*; *„kérdezze meg a
user-töl mindig a plugin telepítés közbne, hogy a secret-be vagy paraméter nevében milyen unifier -t használjon, hogy
a példán telepítésektől meg tudja különböztetni. Ez minden plugin-re legyen így.”*).
- A titok- és paraméternevek (`plugin_settings` minden `*_env` kulcsa) alakja `<AZONOSÍTÓ>_<NÉV>`, sorszám nélkül; az
  azonosítót a `00` minden pluginnál megkérdezi, ajánlással: a fiókot már használó példány azonosítója (a nevek
  közösek), különben a fiókot vagy a szolgáltatást megnevező szó (`ATLASSIAN`, `SONAR_REMOTE`); bármilyen szó jó.
  Foglalt név másik fiókkal → új azonosító. A plugin `setup_plugin.md`-je csak a végződést adja; a `confluence-docbridge`
  (`CONFLUENCE_<NN>_*`) és a `testmo` (`TESTMO_<NN>_TOKEN`) kivétele megszűnik.
  *Alap:* az élő próba (`adam-demo`): a hat Atlassian-példány közös neve `CONFLUENCE_01_*` lett — a `01` semmit nem
  mond, a `CONFLUENCE` a Jira-példányokra félrevezető.

**`L35-D17` — az LLD (és a HLD) több Confluence-oldalon: felsorolás a sor alatt** (`Q22`; a Felhasználó, 2026-12-07:
*„módosítjuk úgy az LLD részt, hogy URL listát tudjon kezelni, több confluenc oldalt meg lehessen adni, felsorolásban”*).
- A `conventions.md` LLD- és HLD-sora alatt felsorolás állhat, elemenként egy URL (a sor maga üres); a mutató-olvasó
  (`alespec_plugin.reference_pointers`, `ctx.references`) a sor saját mutatóját és a mélyebbre húzott elemeket adja,
  sorrendben. A `confluence-docbridge` `design-input` szerepe minden oldalt olvas (`LLD 1`, `LLD 2` …; `pages/LLD-1.md` …;
  a nyomban oldalanként egy sor, a verzióváltás oldalanként), a `check` mindet eléri; a ciklusok kapuja (`lld_pointer`)
  a felsorolásos sort is mutatónak veszi.
  *Alap:* `prompts/scripts/alespec_plugin.py` `reference_pointer` (csak a sor első szava), a `confluence-docbridge`
  `design_pages` (soronként egy oldal).

**`L35-D18` — gyakorló mód szabály alapú központosított ciklusvéggel is** (`Q23`; a Felhasználó, 2026-12-07:
*„--traingin-mode telepítéskor nem kérdezte meg, hogogyy centralizált e a folyamat … ez trainging módban is kell, nem?”*,
majd *„mehet a javítás”*). Felülírja az `L33-D6`-ot (csak izolált).
- `--training-mode` mellett is jön a ciklusvég-menü és központosítottnál a „Will ale-spec run on CI?” kérdés; az első
  (CI-ágens) válasz szürke, választva figyelmeztet, csak a szabály alapú (`--ci-agent none`) választható.
- Kapcsolókkal: `--training-mode --sdd-mode centralized --ci-agent none` telepít; CI-ágenssel `exit 2` írás nélkül
  (`--training-mode with --sdd-mode centralized only works with --ci-agent none (ale-spec does not run on CI).`) —
  különben a CI a rövid, nyitott tételeket elfogadó validálással engedne be PR-t.
  *Alap:* `install.sh` `check_training_mode` és a menü kihagyása, `install.ps1` `Test-TrainingMode`,
  `install-helper.py` a CI-jelzők ellenőrzése; a `P13` szabály alapú útja azóta pontosan a `Q5` helyzetét írja le.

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
| `Q13` | (validálás, 2026-12-05) A léptetés a központi CI-ben: a `before_validate` a CI-ben visszaléptetné a jegyet, az `after_create_pr` viszont ott viszi `In Human Review`-ba, ha a CI nyitja a PR-t — két példány, kimaradás vállalása, pontonkénti CI-kihagyás vagy szabály a pluginban? | lezárva | „Szabály a pluginban” (2026-12-05): egy példány, a `jira` a CI-ben a `before_validate`-en nem vált, az `after_create_pr`-en igen → `L35-D7`, `P9`, `E8b` |
| `Q14` | (validálás, 2026-12-05) A `⚠` sor útja: a futtató ma csak `FAIL_*`-ra ír `⚠`-t, a válaszban nincs figyelmeztetés-mező — új `warnings` mező, vagy csak a promptok írják ki? | lezárva | „Új `warnings` mező” (2026-12-05): nem kötelező, a `contract` marad 1, a futtató minden státusznál kiírja → `L35-D12`, `L35-D9`, `P5`, `P9`, `P10`, `E5b` |
| `Q15` | (validálás, 2026-12-05) Az angol kör szókészlete: mi rögzíti a kör nyelvét, a státuszok, a szakaszcímek és a commit-tárgyak angol alakja, a tábla feliratainak nyelve? | lezárva | „Elfogadom” (2026-12-05): az első fejlécsor mezőneve (`Állapot:` / `Status:`), `In specification` … `Merged to main`, `Questions` / `open`, `Log`, `Execution`, `Specification`, `— intake` / `— validated, Ready for implementation`; a tábla feliratai angolok → `L35-D3`, `P2`, `E2` |
| `Q16` | (validálás, 2. kör, 2026-12-05) A CI előellenőrzése (`--preflight`) a léptető `jira` példány `check`-jét is futtatja, és hiányzó tokennél megáll; a `check` a Jirát is hívná — token mindig a CI-ben, a futtató adja át a pontokat, vagy két példány? | lezárva | „Token mindig a CI-ben” (2026-12-05): központi CI mellett a token a titok-tárban, a `check` a CI-ben csak a titok meglétét nézi → `L35-D7`, `L35-D12`, `P9`, `E8b`, `plugins.md` / `centralized-ci.md` sorai |
| `Q17` | (validálás, 2. kör, 2026-12-05) Az `mcp` egy eszközt hív, egyszer, az olvasónak és a review-nak több hívás kell — `mcp` 1.1.0, az `agent` MCP-vel, vagy egy hívás marad? | lezárva | „mcp 1.1.0, több hívás” (2026-12-05): `tools: [...]`, `max_calls` (alap 10), a régi példány változatlan → `L35-D2`, `P8`, `E8`, `plugins.md` sorai |
| `Q18` | (validálás, 3. kör, 2026-12-05) Ki ellenőrzi az `mcp` 1.1.0 `tools` / `max_calls` beállítását: a modell (`mcp.md`) vagy a futtató (`plugin-run.py`)? | lezárva | „A modell ellenőriz” (2026-12-05): az `mcp.md` 4. lépése és a `check`; a futtató nem vizsgálja; a T0 a szöveget és a hívás kérését méri → `P8`, `E8` |
| `Q10` | Az `01` / `02` indításakor megadott Confluence-oldalak: a mondat befejezése („ahonnan …”) — ad hoc forrásként a ciklus bemenetébe? | lezárva | az értelmezés megerősítve; „Igen, cycle-sources.md” (2026-12-05) → `L35-D10` |
| `Q20` | (végrehajtás közben, 2026-12-07) Új projektnél mi a jó sorrend: előbb a projekt-beállítás vagy a dokumentum-pluginok (az LLD a Confluence-ben)? Hogyan tudja a beállítás, hogy az LLD-t onnan kell olvasni? | lezárva | „ha még semmi sincs … kérdezze meg, hogy akarok e dokuemntum kezelő plugineket haználni”, „bármilyen plugint lehessen üres projektben példányosítani”, „mindig angul … ez a státusz”, „most csináld meg” (2026-12-07) → `L35-D15`, `P14`, `E14` |
| `Q21` | (végrehajtás közben, 2026-12-07) A titok-sor neve (`CONFLUENCE_01_TOKEN`) miért sorszámos, kerülhet-e bele emberi szó? | lezárva | „kérdezze meg a user-töl mindig … milyen unifier -t használjon … Ez minden plugin-re legyen így” (2026-12-07) → `L35-D16`, `P15`, `E15` |
| `Q22` | (végrehajtás közben, 2026-12-07) Hány URL-t kezel a `confluence-docbridge` az LLD-hez? | lezárva | „URL listát tudjon kezelni … felsorolásban” (2026-12-07) → `L35-D17`, `P16`, `E16` |
| `Q23` | (végrehajtás közben, 2026-12-07) Gyakorló módban miért nem kérdez a telepítő a ciklusvégről (központosított, CI)? | lezárva | „ez trainging módban is kell”, „mehet a javítás” (2026-12-07) → `L35-D18`, `P17`, `E17` |
| `Q19` | (végrehajtás közben, 2026-12-06) A központosított zárásnál új kérdés: fut-e az ale-spec a CI-ben, vagy szabály alapú — mit jelent a szabály alapú, hol rögzül, mikor készül? | lezárva | „Így” (a CI-n nem fut a keret, a PR-t a platform szabályai viszik), „--ci-agent none”, „list35 új csomagja” — „most készüljön, ebben a körben” (2026-12-06) → `L35-D14`, `P13`, `E13` |

## 5. Végrehajtási csomagok

| # | mi | döntés |
|---|---|---|
| `P1` | `improvement-gate.py next_number`: a helyi és távoli ágak nevei és az ágakon álló listák; T0-eset (`tests/lib/t0scripts.py`, a `can-merge` eseteinek mintájára) | `L35-D1` |
| `P2` | a kétnyelvű kapu és állapot-tábla: `improvement-gate.py` (`STATUS_RE` `:76`, a validáló commit tárgya `:173-180`, `SOURCE_RE` `:306`, a végrehajtás-nyom felismerése `:252`, a Napló címe `:257`, a nyitott kérdés felismerése `:293-300` — a `-tasks.md` B szakasza, a lista Kérdések szakasza és a `nyitva` szó —, a `-tasks.md` Végrehajtás szakasza `:396`), `improvement-status.py` (`STATUSES` `:47` a magyar–angol párokkal, `STATUS_RE`/`BRANCH_RE` `:52-53`, a tábla feliratai angolok, a magyar státusz az angol párjával), a `Vázlat` → `Draft` pár; a tesztterv-blokk nyelvfüggetlen (`tests/lib/plan.py:28` csak a ```` ```framework-test ```` blokkot keresi), ott nincs kódváltozás; az angol szókészlet a `L35-D3` szerint (`Q15`: `Status:`, `Branch:`, `Source:`, az öt angol státusz, `Questions` / `open`, `Log`, `Execution`, `Specification`, `— intake` / `— validated, Ready for implementation`); T0-esetek mindkét nyelvű listára | `L35-D3` |
| `P3` | az `asdev` eszköztár angolul: a 8 `SKILL.md`, az `asdev-common.md` (a nyelvi szabály: a Felhasználó nyelve, a kör fájljai azon a nyelven, az első fejlécsor mezőneve rögzíti; az angol szókészlet, `Q15`), az `improvement-validator.md`, az `asdev-create-plugin` szövege; a telepítés (`install.sh`) változatlan | `L35-D3` |
| `P4` | a szabályfájlok angolul: a meta-prompt szabály-szakaszai (`A workflow felépítése`, `Tervezési elvek`, `Feladatod`, `A prompt fájlok` tábla a történeti megjegyzések nélkül), a `framework-development.md`, az `improvements/README.md`; a történeti részek az új magyar archívba (`improvements/meta-improve-history-hu.md`), a skillek erre csak keresésre utalnak | `L35-D3` |
| `P5` | a két új forrás-pont: `plugin_loader.py` `POINTS` (38), `plugin-run.py` `SOURCE_POINTS`, az `on_fatal: ask` a `validate_scan`-en (`L35-D13`: a három választás, a Felhasználó döntésével `SKIPPED`, a `⚠` sor, a `plugin_loader` config-ellenőrzése), az `SRC1` kiterjesztése: a `cycle_open_sources` nyomát (a roadmap ciklus-blokkjának *Források* sora) az `analyze-gate-check.py` méri a `SOURCE_POINT_SECTIONS` (`:1541`) bővítésével a `specs/roadmap.md` blokkján, az `implement_sources` nyomát a `07` kapuja (`validate-gate-check.py`) az `implement-log`-ban; az `on_fatal` keret-mező (`plugin_loader.py` `FRAMEWORK_FIELDS` `:70`) és a `plugin-run.py --accept-skip <példány> --reason` kapcsoló; a modellel futó (`mcp`, `agent`) példány `skip_in_ci`-je a `plugin-run.py`-ban, az `mcp` / `agent` `plugin.json` alapértéke (`skip_in_ci: false`); a `prompts/shared-{hu,en}/plugin-point.md` (`:20` a javítható pontok és az `on_fatal: ask` három választása, `:26` a forrás-pontok köre az `01` és a `06` pontjával); a `prompts/skills-{hu,en}/00-project-setup.md:199` (36 → 38); az `on_fatal: ask` választása a `07-validate`, a `validate-quick-flow` és a `training/{07-validate,validate-quick-flow}` promptban (hu, en), a `training-round.py` `plugin_items` (`:153-166`) ma is csak a `FAIL_FIXABLE`-t veszi bukottnak — mérve, nem változik, a `user_decision`-ös `SKIPPED` esetét a T0 rögzíti; a plugin-válasz új, nem kötelező `warnings` mezője (`plugin-result.schema.json`, a `plugin-run.py` kiírása minden státusznál és a `plugin-run-summary.json`, a `plugin-point.md:19`, az `alespec_plugin.py` `result()` / `finish(…, warnings=())` (`:213`, `:226`, maszkolva), a `plugin_loader.check_result` (`:442-483`: nem üres szövegek listája, különben érvénytelen válasz), az `mcp.md` és az `agent.md` válasz-szerződése; `Q14`); az `agent/setup_plugin.md` (`skip_in_ci`); az `agent` 1.0.0 → 1.1.0 (`plugin.json`; az `install-plugin` a verzióból jelzi a frissítést, `install-helper.py:2981`); a lang-kulcsok (`status-keys.json`); T0: a `_catalog` 38 pontja, a `source-point-*` esetek az új pontokra, az `SRC1` két új nyoma, a `warnings` kiírása `PASS` és `SKIPPED` mellett, a `warnings` nélküli régi válasz érvényes | `L35-D5`, `L35-D13` |
| `P6` | a `cycle-sources.md`: a sablon és a `doc_parsers` olvasója (a két tábla), az `01` (A, B, C mód, `add-cycle-before-current`) és a `02` promptja mindkét nyelven (a Jira-bemenet és a Confluence-oldalak kérdése, a fájl írása, a forrás-pont hívása); a `06` `implement_sources` hívása; T0: az olvasó és a `phase-calls` | `L35-D5`, `L35-D6`, `L35-D10` |
| `P7` | a `conventions.md` két új sora (tudásbázis, közzétételi cél): a sablon, a `00` interjúja (`00-project-setup.md:94`) mindkét nyelven, a `doc_parsers` olvasója (`lld_pointer` mintájára); ha a `conventions-check` formátum-ellenőrzése érinti, a formátum-szám a végrehajtás mérése szerint (a Naplóban) | `L35-D4`, `L35-D8` |
| `P8` | az `mcp` plugin 1.1.0 (`Q17`): `tools: [...]` és `max_calls` (`plugin.json` alapértéke 10, a `description` ASCII-ül az új alakkal); az `mcp.md` minden egy-eszközös helye: `:12`, `:27`, `:32-33` (üres `server`, vagy sem `tool`, sem `tools` → `FAIL_FATAL`), `:39-40` (legfeljebb `max_calls` hívás, az újrapróbálás is hívásnak számít, a nyers válaszok `mcp-reply-<n>.md`, a határ elérése `warnings` sor), `:61`, `:72`, `:77-78`, `:91-97` (a `check`: a `tools` minden eleme látható); a `setup_plugin.md` `:5`, `:20-21`, `:48`, `:66`, `:76-77`; a beállítást a modell ellenőrzi az `mcp.md` 4. lépése és a `check` szerint (`Q18`; a futtató nem vizsgálja, `plugin_loader.py:19`); T0: a `_shape` esetben az `mcp.md` a `tools`-t és a `max_calls`-t is említi, a futtatón a régi `tool`-os és az új `tools`-os példány egyaránt hívást kér (`exit 3`); és a gyári `instructions.md`-minták (`prompts/plugins/mcp/examples/`): tudásbázis- és Confluence-olvasó (forrás-pontokra: a `conventions.md` sora és a `cycle-sources.md` *Confluence-oldalak* táblája), standard szerinti review (`validate_scan`, stabil `id`, `on_fatal: ask`, `skip_in_ci: true`); a `mcp/setup_plugin.md` pont-ajánlása és a minták választása | `L35-D2`, `L35-D5`, `L35-D10` |
| `P9` | a `jira` plugin bővítése (1.0.0 → 1.1.0): `issues_from` (`branch` / `cycle-sources`), a `read` bejárása (epic gyerekei a Cloudon `/rest/api/2/search/jql`, `datacenter`-en `/rest/api/2/search`; hivatkozott jegyek; `issues.json` / `issues.md`), `transition_map` (pont → váltás), új `project_key` beállítás (a `transition_map`-es példánynál kötelező; a `check` ezzel kérdezi a státuszokat, a `setup_plugin.md` kérdezi), több jegy jegyenkénti riporttal (vegyes eredmény: `PASS` + a kimaradtak a `warnings`-ban; egy sem: `SKIPPED`), `skip_issue_types`, a megállás-ágon (`point.stopped`) nincs váltás, hiányzó `cycle-sources.md` → `SKIPPED`, a CI-ben a `before_validate`-en nincs váltás (az `after_create_pr`-en van); a `check` a CI-ben csak a titok meglétét nézi (`Q16`), a CI-n kívül a `transition_map`-es példánynál hívja a Jirát (token, a projekt státuszai jegytípusonként, a hiányzók és az elérhetők); a kimaradt jegyek `⚠` sora; a `setup_plugin.md` 4. szakasza (`:48-49`: központi CI mellett a léptető példány tokenje mindig a CI titok-tárába kell, `Q16`); a `run.py` fejléce (`:44-46`, *„The check never calls Jira”*) a `check` új viselkedésével; a `plugin.json` `description`-je (ASCII, a több jegy és a léptetés); a `setup_plugin.md` (a négy státusz kérdése az ideális és a tartalék javaslattal, a sorrend: titok → státuszok → token → `check` → a hibás sor újrakérdezése); T0 a meglévő álszerveres esetek (`tests/lib/t0plugins_notify.py:290-`) mintájára | `L35-D2`, `L35-D6`, `L35-D7`, `L35-D12` |
| `P10` | az új gyári `confluence` plugin (`prompts/plugins/confluence/`: `plugin.json`, `run.py`, `setup_plugin.md`): Confluence REST v2 (`/wiki/api/v2/pages`, `parentId`, a mappa-cél, az ujjlenyomat oldal-tulajdonságban), a cél a `conventions.md`-ből, a fő doksik + a kategóriánkénti `<kategória>-inventory.md`, helyben frissítés ujjlenyomattal, a markdown → storage átalakítás (a fel nem kerülő fájlra mutató link sima szöveg), `check`, hiba → `SKIPPED`, a kiesés és a kimaradt oldal a `warnings` mezőben (`Q14`); T0 álszerverrel (`tests/lib/t0plugins_confluence.py`); a telepítő és a katalógus (`install-plugin.sh`/`.ps1`, ha listáz) | `L35-D2`, `L35-D8`, `L35-D9` |
| `P11` | a dokumentáció maradéka: a 9. szakasz azon sorai, amelyeket a `P1`–`P10` nem vitt (minden csomag a saját sorait a saját commitjában viszi); az `E10` grep-ellenőrzése; a meta-prompt kör-összefoglalója (angolul) | mind |
| `P12` | **élő próba** az `adam-demo`-n (`L35-D11`): a státuszok mérése, a teszt-jegyek (megerősítés után), a beállítás, egy ciklus `01`–`09a`; a talált hibák javítása a hozzájuk tartozó csomag mintájára | `L35-D11` |
| `P13` | a szabály alapú központosított zárás: `install.sh` / `install.ps1` (a *Will ale-spec run on CI?* kérdés, `--ci-agent none` / `-CiAgent none`, a két tiltott kombináció, az összefoglaló, a súgó); `install-helper.py` (`CI_AGENT_NONE`, a csak README-s `.ci/`, az öröklés a README-ből, a `.gitignore` izolált szabálya); `phase-close.py` (`ci_rules_based`, `pc_09a_rules`, hu, en); a `00` (`skills-{hu,en}`, `lang/{hu,en}`) és a `09a` (hu, en) szövege; T0: `install/ci-agent-none`, a `phase-close/09a-sdd-mode` szabály alapú ága; T1 / T1′: `T1-120` (hiba), `T1-121` (interaktív) | `L35-D14` |
| `P14` | üres projektben előbb a pluginok: `doc_parsers.setup_state` (`SETUP_STATE_FIELD`, `SETUP_PLUGINS_ONLY`); `main-ahead-check.py` 0. lépése (`setup_state_gate`, a `--format-only` is) és két új üzenet (`mac_setup_plugins_only`, `_ci`; hu, en); `plugin_loader.POINTS` + `project_setup_sources` (39); `plugin-run.py` (`SETUP_POINTS`, a ciklus nélküli mappa, a bemenet `cycle` nélkül, a `SOURCE-RETRY` parancsa `--cycle-dir` nélkül); `confluence-docbridge` `design-input` az új ponton; a `00` (`skills-{hu,en}`: „Üres projekt”, a folytatás 0.b, a kész-jel szabálya, a minőségellenőrzés 0. pontja, a commit) és a `context-check` (`shared-{hu,en}`); T0: `main-ahead-check/plugins-only`, `plugin-run/source-point-project-setup`, a `catalog` 39, a `phase-calls` a `00`-ban, a docbridge `design-input` a ciklus nélküli ponton | `L35-D15` |
| `P15` | a titoknevek azonosítója: a `00` skillje (hu, en) — az azonosító-kérdés minden pluginnál, ajánlással, sorszám nélkül; a `jira`, `confluence-docbridge`, `testmo`, `sonar-remote`, `webhook`, `command` `setup_plugin.md`-je csak a végződést adja; a `asdev-create-plugin` skillje és mintája; a `secrets-readme.md` (hu, en); a `docs/{hu,en}` példanevei (`plugins.md`, `centralized-ci.md`, `installation.md`, `troubleshooting.md`) és a `run.py`-k példái; T0-eset (`plugin-run/secret-identifier`) | `L35-D16` |
| `P16` | az LLD / HLD felsorolása: `alespec_plugin.reference_pointers` és `ctx.references`, `doc_parsers.lld_pointer` rajta át; a `confluence-docbridge` `design_pages` (oldalanként, számozott címke), a `pages/` fájlnevei, a nyom és a verzióváltás; a `setup_plugin.md` 3. kérdése; a `00` és az `01` skillje (hu, en); `docs/{hu,en}/plugins.md`; T0-eset (`confluence-docbridge/design-input-list`) | `L35-D17` |
| `P17` | gyakorló mód szabály alapú központosítottal: `install.sh` (`check_training_mode`, a menü nem marad ki, a CI-kérdés első válasza szürke), `install.ps1` (ugyanígy), `install-helper.py` (a CI-jelzők ellenőrzése); a súgók; T1-114, T1-117 (bats, Pester) és az új T1-122; `docs/{hu,en}/installation.md`, `upgrade.md`, `troubleshooting.md`, `centralized-ci.md`, `quick-start.md` | `L35-D18` |

## 6. Elfogadási próbák

- **`E1`** — egy scratch-repóban egy `improve-list99` ág (listával), a munkafán csak a `list98`: a `next-number`
  `100`-at ad; `--under 99` → `99.1`.
- **`E2`** — egy angol fejlécű lista (`Status:`, `Branch:`, `Source:`, angol státusz, angol commit-tárgyak) és egy
  magyar lista egyszerre: az `improvement-status.py --check`, a `can-implement`, a `can-merge` és az `issues`
  mindkettőt helyesen olvassa; egy angol listán egy nyitott kérdés (`-tasks.md` B szakasz `[ ]` `Q…` sor, vagy
  `open` a Questions szakaszban) mellett a `can-implement` zár; a meglévő körök (53 + 1 hibajavítás) táblája
  a tartalmában változatlan, a feliratok és a státuszok angolok (a magyar státusz az angol párjával).
- **`E3`** — az `asdev` skillek, az `asdev-common.md` és a validátor angol: a 8 `SKILL.md`, az `asdev-common.md` és
  a validátor kódblokkon és `` ` ``-idézeten kívüli szövegében `grep -cP "[áéíóöőúüű]"` 0; a közös szabály kimondja a
  munkanyelv szabályát.
- **`E4`** — a meta-prompt szabály-szakaszai, a `framework-development.md` és az `improvements/README.md` angol; a
  meta-promptban nincs „A promptok aktuális állapota” szakasz, és a prompt-táblában `grep -cE "\blist[0-9.]+:"` 0; a
  történet az `improvements/meta-improve-history-hu.md`-ben; a skillekben nincs halott szakasz-hivatkozás.
- **`E5`** — `plugin_loader.POINTS` 38 pont, a két új forrás-pont a helyén; a T0 `_catalog` és a `source-point-*`
  esetek zöldek; a `docs/{hu,en}/plugins.md` pont-ábrája és referenciája 38 pontot mutat; `grep -rniE "36 (pont|anchor|point)|all 36|mind a 36"`
  a `docs`, `README*.md`, `prompts`, `tests/lib`, `improvements/improvement-prompts` fán 0 találat.
- **`E5b`** — `on_fatal: ask` T0-esetek: `FAIL_FATAL` a `validate_scan`-en → a három választás kimenete (újrapróbálás
  `--only`-val, folytatás → `--accept-skip` után a summary-ban `SKIPPED` `user_decision` mezővel és `⚠`, megállás); egy érvénytelen `warnings`
  (nem lista) → érvénytelen válasz, `FAIL_FATAL`;
  `on_fatal` nélkül a mai megállás; `on_fatal` más ponton → a `plugin_loader` figyelmeztet; a CI-ben a
  `skip_in_ci: true` `mcp` review-példány modellhívás nélkül `SKIPPED` (a futtatón mérve); a `training-round.py` a
  `user_decision`-ös `SKIPPED` példányt zöldnek veszi; egy `warnings`-os `PASS` és `SKIPPED` válasznál a futtató
  kimenetében `⚠ <példány>: <szöveg>` sor áll, a `warnings` nélküli válasz a mai módon fut.
- **`E6`** — a `cycle-sources.md` olvasója a két táblát adja; az `01` és a `02` promptja (hu, en) a kérdést, a fájl
  írását és a forrás-pont hívását tartalmazza, a `06` az `implement_sources` hívását; a `phase-calls` T0 zöld; az
  `SRC1` két új nyoma T0-esettel: futott `cycle_open_sources` mellett a roadmap-blokk *Források* sora nélkül
  `Must fix` (`analyze-gate-check.py`), futott `implement_sources` mellett az `implement-log` nyoma nélkül a `07`
  kapuja jelez.
- **`E7`** — a `conventions.md` sablonja és a `00` interjúja (hu, en) a két új sorral; a `doc_parsers` olvasói a
  mutatót vagy `None`-t adnak (`nincs`, `undecided`, `—`).
- **`E8`** — az `mcp` 1.1.0: a T0 `_shape` esete az `mcp.md`-ben a `tools`-t és a `max_calls`-t (a modell
  ellenőrzési szabályával, `Q18`) is megtalálja; a futtatón a régi `tool`-os és az új `tools`-os példány egyaránt
  hívást kér (`exit 3`), az `mcp.md` a felső határig több hívást enged; a minták (tudásbázis- és Confluence-olvasó,
  review) megvannak, a `setup_plugin.md` ajánlja őket.
- **`E8b`** — a `jira` plugin T0-esetei zöldek: `issues_from: cycle-sources` több jeggyel, epic-bejárás és
  link-bejárás álszerverrel (a Cloud `/search/jql` és a `datacenter` `/search` végponttal), `transition_map` a négy
  ponton, `after_create_pr` `--stopped`-dal → `SKIPPED`, nincs POST; hiányzó `cycle-sources.md` → `SKIPPED`; CI-jelzővel a
  `before_validate` → `SKIPPED`, nincs POST, az `after_create_pr` → váltás; CI-jelzővel a `check` titokkal `PASS`
  Jira-hívás nélkül, titok nélkül `FAIL_FATAL`; egy kimaradó jeggyel `PASS`, a `warnings` megnevezi a jegyet és az
  okot; már célstátuszban álló jegy → nincs POST, sikernek
  számít, nem kerül a `warnings`-ba; az epic hiányzó váltása → a jegy a `warnings`-ban, okkal; ha egy jegy sem lépett,
  és egy sincs célstátuszban → a példány `SKIPPED` az okkal; `issues_from: branch` a mai viselkedéssel (visszafelé a meglévő esetek zöldek); a `check` álszerverrel: érvényes
  token és meglévő státuszok → `PASS`, hiányzó státusz → `FAIL_FATAL` a jegytípussal és az elérhető státuszokkal,
  `skip_issue_types` mellett a kihagyott típus nem hiba, 401 → `FAIL_FATAL` a token teendőjével; a `00` prompt (hu,
  en) a négy státusz kérdését és az újrakérdezést tartalmazza.
- **`E9`** — a `confluence` plugin T0-esetei zöldek, az álszerver a Confluence REST v2 felületét modellezi
  (létrehozás, frissítés, változatlan tartalom, mappa-cél `parentId`-vel, hiba → `SKIPPED`, hiányzó beállítás →
  `FAIL_FATAL`, átalakítás: címsor, lista, tábla, kódblokk, `mermaid`, belső link, link egy fel nem tett fájlra →
  sima szöveg; HTTP-hibánál `SKIPPED` és egy `warnings` sor, a futtató kimenetében `⚠ <példány>: …`).
- **`E10`** — a 9. szakasz minden sora végrehajtva, mindkét nyelven; a `docs`, `README*.md`, `prompts`, `tests/lib`,
  `improvements/improvement-prompts` fán a pontszám-grep (`36 (pont|anchor|point)|all 36|mind a 36|35 pont|all 35|mind
  a 35`) és a pluginszám-grep (`tizenkét|tizenkettő|twelve|12 gyári|12 factory`) 0 találat; a nyelvi paritás (default és `--strict`) és a doksi-fa zöld.
- **`E11`** — élő próba: az `AD` jegyek a ciklus pontjain a négy státuszon mennek végig (a `cycle-sources.md`
  minden jegye; az epic kimaradása, ha a workflow-ja nem tudja, okkal); a spec és a terv Források alszakasza a
  tudásbázisra és a jegyekre hivatkozik; a `validate_scan` review-példánya lefut; a doc-sync után a `dtdemo` mappában
  a fő doksik és a leltár-összesítő oldalai; egy második doc-sync változatlan tartalomnál nem nyit új verziót.
- **`E12`** — a keret tesztje (`--auto --plan`) zöld.
- **`E13`** — `--ci-agent none`: a `.ci/`-ben csak a `README.md` (`CI_AGENT="none"`, `CI_PROVIDER`), az ágens-fájlok a `.gitignore`-ban, a `--print-git-provider` a README-ből örököl, az ágenses újratelepítés hozza, a `none` elviszi a belépőket; a `none` + `--ci-agent-command` / `--ci-agent-permissions` `exit 2`; az interaktív út (`Centralized` → `2`) a README-t írja; a `09a` farka szabály alapú `.ci/` mellett a `pc_09a_rules` mondatát adja, belépő mellett a CI-ét (T0 `install/ci-agent-none`, `phase-close/09a-sdd-mode`; T1 `T1-120`, `T1-121`).
- **`E14`** — üres projekt, előbb a pluginok: a félkész `conventions.md` (`Setup state: plugins-only`) mellett az
  `as-add-cycles`, `as-write-spec`, `as-report-bug`, `as-synchronize` belépője `exit 1` a `/as-project-setup`
  paranccsal (formátum- és kötött-mező hiba nélkül), az `as-project-setup` és az `as-help` átmegy, az
  `as-cycle-status` figyelmeztet, a `--format-only` `exit 1`; a mező nélkül a mai út. A `project_setup_sources`
  `--cycle-dir` nélkül fut, a mappája `specs/project-setup/plugins/…/attempt-NN/`, a bemenetben nincs `cycle`, a bukás
  `exit 1` a három választással; a `catalog` 39 pontot mutat; a `00` skillje (hu, en) hívja a pontot; a `design-input`
  ciklus nélkül olvassa az LLD-t (`pages/LLD.md`, `design-input.md`); a `plugins.md`, a `conventions.md`, a
  `quick-start.md`, a `troubleshooting.md`, a `skills-and-agents.md` (hu, en) leírja.
- **`E15`** — a titoknevek azonosítója: a `00` (hu, en) kimondja az azonosító-kérdést; egyik plugin `setup_plugin.md`-je
  sem javasol sorszámos nevet, és amelyik titkot kér (`token_env`, `user_env`, `url_env`), a közös kérdésre utal
  (`plugin-run/secret-identifier`); élőben: az `adam-demo` Atlassian-példányai közös `ATLASSIAN_*` neveket kapnak.
- **`E16`** — az LLD felsorolása: két oldal a sor alatt → mindkettő olvasva (`LLD 1`, `LLD 2`, `pages/LLD-1.md`,
  `pages/LLD-2.md`, a nyomban két sor), a `check` mindkettőt eléri, a második oldal verzióváltása csak rá jelez, a
  `lld_pointer` a felsorolásos sort is mutatónak veszi (`confluence-docbridge/design-input-list`).
- **`E17`** — gyakorló mód: interaktívan jön a ciklusvég-menü (T1-117), központosítottnál a CI-ágens nem választható,
  a szabály alapú települ (`.ci/README.md` `CI_AGENT="none"`, `training_mode: true` — T1-122); CI-ágenssel `exit 2` írás
  nélkül az új üzenettel (T1-114).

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

- 2026-12-07 — `Master merge kész`: az `improve-list35` beolvasztva a `main`-be (`--no-ff`), ütközés nélkül. A `can-merge` kapu a hiányzó friss keret-teszt miatt ZÁR-t adott; a Felhasználó döntésével (*„menjen most ahogy van”*) a beolvasztás nélküle történt. Lezárandó issue nincs.
- 2026-12-07 — `Végrehajtás kész`, a Felhasználó döntésével (*„arra most nincs időnk, menjen most ahogy van, majd később tesztelünk, most át kell adni”*): a `P12` és az `E11` élő próbáját a Felhasználó végezte az `adam-demo`-n (projekt-beállítás, `confluence-docbridge`, `jira`, `sonar-remote`, `testmo`), ezért pipálva. **A keret tesztje a végső állapotra nem futott:** az utolsó zöld `E12` a `322e482`-n volt (`tests/results/20261207T010212Z-auto`), azóta 11 commit jött (`install-plugin` két oszlopa és logója, a keret–plugin eltérés jelzése, `P16` lista-alak, `P17` gyakorló központosított zárás, a gyakorló plugin-kezelés egyezése, az új repó címe); a T0 golden manifestje a mai változásokra még nincs elfogadva. Pótlandó: `python3 tests/run-framework-test.py --type auto --level 0 --accept`, majd `--auto --plan improve-list35`. A `can-merge` kapu emiatt ZÁR-t adna; a beolvasztás a Felhasználó kifejezett döntésével, a kapu nélkül történik.
- 2026-12-07 — a Felhasználó kérésére (*„álljunk át az új repóra”*): az ale-spec új otthona a `github.com/alerant/ale-spec` (teljes másolat: mind a 46 ág, a 11 címke és release, az issue-k azonos sorszámmal, a 3 lezárt PR `imported-pr` címkés issue-ként). Az `origin` átállítva, a helyi ágak az új repó ágait követik. Az élő hivatkozások cseréje: az `install.sh` / `install.ps1` / `install-helper.py` `--docs-base-url` alapértéke `https://github.com/alerant` (ebből számolja az `alespec-issue.py` a hibabejelentés célrepóját is), a `docs/{hu,en}/{installation,full-flow}.md`, az `asdev-create-improvement-spec` és `asdev-merge-and-release` `-R` célja, a `meta-improve-prompts.md` és a `framework-development.md`. A lezárt körök fájljai a régi címmel maradnak (múlt).
- 2026-12-07 — a Felhasználó kérésére (*„a --training-mode-ban nem ugyanúgy működik a plugin-kezelés … legyen teljesen ekvivalens a normál móddal”*): a gyakorló és a normál telepítés skilljeit összevetettem. A `00`–`01` plugin-logikája (az első kérdés, a plugin-lépések) azonos; az eltérést a `training-banner` beillesztése okozta: a `prompts/shared-{en,hu}/training-{banner,fixer,reviewer}.md` forrás-jegyzetében egy idézett `<!-- INCLUDE-TRAINING:… -->` lezárta a megjegyzést, és a maradéka („in a normal installation the marker disappears … -->”) minden gyakorló skill elejére szövegként került — javítva, a jegyzetben nincs belső `-->`. Az EN gyakorló `05`/`07`/`validate-quick-flow` `INCLUDE-ON-DEMAND:shared/plugin-point.md` feltétele magyar volt — angolra fordítva. A gyakorló `05` plugin-horgonyai felzárkóztak a teljes változathoz (a ciklus mappája, a kimenet helye, újrahívás megállás után, egyszer fut / újrabelépés, a tételek a riport táblájába és a javító fixerhez, `--stopped` alatt a `FAIL_*` csak figyelmeztet), az EN gyakorló szövegek a „point” helyett a teljes változat „anchor” szavát használják. Kézi próba: friss normál és gyakorló telepítés (copilot, en) — a skillek eltérése csak a figyelmeztető blokk, a `<!-- alespec:training-version -->` jelölő és a gyakorló validálás két iterációja. T0-t nem futtattam (a Felhasználó teszteli).
- 2026-12-07 — `P17` (`L35-D18`, `Q23`; felülírja az `L33-D6`-ot): gyakorló módban is jön a ciklusvég-menü; központosítottan csak a szabály alapú út (`--ci-agent none`) választható, CI-ágenssel `exit 2`. Kézi próba: interaktívan a CI-ágens választása figyelmeztet, a szabály alapú települ; `--ci-agent claude-code`-dal `exit 2`, üres mappa. A T1 / T1′ a Felhasználónál.
- 2026-12-07 — élő próba (`adam-demo`, Copilot): a `design-input` `check`-je „the plugin wrote no answer” — a keret 09:46-kor az `ef17be1`-ből települt, a `confluence-docbridge` 10:40-kor a `P16` utáni kódból, amely a régi keretben még nem létező `ctx.references`-t hívja. A plugin jó; a hiba az, hogy az `install-plugin` nem jelezte a keret és a forrás eltérését → most `⚠` sorral jelzi (a projekt nyilvántartásának `commit`-ja, git nélküli forrásnál a `version` a forráshoz mérve) és megadja az `./install.sh --path <projekt> --force` parancsot; `docs/{hu,en}/plugins.md`. Kézi próba ideiglenes projekten.
- 2026-12-07 — a Felhasználó kérésére (*„két [ ] oszlop legyen … install (zöld) … update (sárga) … Amiből nincs újabb, ott nincs update”*): az `install-plugin` interaktív listája két jelölő-oszlopot kap — Install (zöld) a még nem telepítettnek, Update (sárga) a régebbinek vagy az azonos verziószám mellett változott kódúnak; a naprakésznek nincs jelölője (`… is up to date — nothing to install or update.`), így a korábbi „bármelyik újratelepíthető” megszűnt. A záró sor `installed` / `updated from <régi>` / `updated (new code under the same version)`. T1-210 (bats, Pester) és `docs/{hu,en}/plugins.md` ehhez igazítva; kézi próba ideiglenes projekten.
- 2026-12-07 — a Felhasználó kérésére (*„az install-plugin elején is legyen ott az Ale-spec logo mint az install.sh -ban”*): az `install-plugin.sh` / `.ps1` minden módja (a súgó kivételével) az `install.sh` logójával indul („Plugin installer” alcímmel); a nyilas kijelölő képén is fent marad, ha a terminál elég magas.
- 2026-12-07 — a Felhasználó kérésére (*„az interkatív módban is lehessen újra telepíteni. Ha már valami teleptve van vegye észte hogy régebbi verzió és lehessen újra telepíteni”*): az `install-plugin` interaktív módja (bash, PowerShell) minden plugint jelölhetővé tesz, a telepítettet újratelepíti; az állapot `up to date`, `<új> available` vagy `changed in the source` (azonos verziószám, eltérő kód — a nyilvántartás fájl-lenyomatai a forráshoz mérve); az `a` a telepítendőket és a frissítendőket jelöli; a záró sor `installed` / `reinstalled` / `updated from <régi>`. T1-210 (bats, Pester) az új viselkedésre; `docs/{hu,en}/plugins.md`. Ugyanitt javítva a tegnapi szöveg: az üres projekt első kérdésének 2. lépése nem ír elő újraindítást a plugin-kód után (az `install-plugin` maga írja: nem kell), csak a `knowledge-base` MCP-szerverének felvétele után (`copilot mcp add …`, újraindítás, OAuth-bejelentkezés). Kézi próba ideiglenes projekten: a változott kód `changed in the source`, az `a` újratelepíti; a T0 / T1 a Felhasználónál.
- 2026-12-07 — `P16` (`L35-D17`, `Q22`) a Felhasználó kérésére: az LLD és a HLD több Confluence-oldalon, felsorolásban a sor alatt (elemenként egy URL); a mutató-olvasó, a `lld_pointer`, a `confluence-docbridge` `design-input` szerepe, a beállítás kérdése, a `00` / `01` skillje és a dokumentáció; T0-eset (`confluence-docbridge/design-input-list`). A T0-t a Felhasználó futtatja (*„elég a tesztből, majd én tesztelem”*): az új eset és a referencia-jegyzék elfogadása (`--accept`) nála van.
- 2026-12-07 — `P14` élő próba, a Felhasználó kérésére (*„mondja meg azt is, hogy mit kell tenni”*): az üres projekt első kérdése alatt a `00` (hu, en) kimásolhatóan megadja a lépéseket — (1) a keret repójában `./install-plugin.sh <a hiányzó dokumentum-kódok> --path <projekt>`, (2) az ágens újraindítása, csak az (1) után, (3) a projektben példányonként `/as-project-setup plugins add <kód>` (`confluence-docbridge`, `knowledge-base`, `jira`); ha minden kód telepítve van, ugyanabban a futásban folytat; a kérdés két megnevezett választása: (A) igen — előbb a dokumentum-pluginok, (B) nem — plugin telepítése nélkül folytatom a projekt beállítását. `docs/{hu,en}/plugins.md` (`#empty-project`); T0-őr a `main-ahead-check/plugins-only` esetben.
- 2026-12-07 — `P15` (`L35-D16`, `Q21`) a Felhasználó kérésére, az élő próba közben: a titok- és paraméternevek azonosítóját az `/as-project-setup` minden pluginnál megkérdezi (`<AZONOSÍTÓ>_<NÉV>`, sorszám nélkül, ajánlással; a fiókot már használó példány azonosítója közös nevet ad); a `confluence-docbridge` és a `testmo` kivétele megszűnt, a dokumentáció példanevei sorszám nélküliek; T0-őr (`plugin-run/secret-identifier`).
- 2026-12-07 — E12 zöld tiszta fán a `322e482` után: `tests/results/20261207T010212Z-auto` (T0 + T1 + T1′, 1065 zöld, 0 piros, 16,0 perc). Az előző futás egyetlen pirosa (`T1p/equal`, `20261207T003117Z-auto`) a futás közbeni skill-szerkesztés miatt volt. **Az élő próba megállt:** a titok-értékek (Atlassian-, Testmo-, Sonar-token) az `adam-demo` nullázásakor elvesztek; a Kukában maradt régi `local.env`-ből a visszatöltésüket az automatikus jogosultság-ellenőrzés megtagadta — a Felhasználó keze kell.
- 2026-12-07 — `P14` élő próba (Copilot CLI, a nullázott `adam-demo`: helyi és GitLab-történet újra, MR !7 lezárva, a régi Confluence-oldalak és Testmo-esetek törölve, új Jira-jegyek AD-7…AD-15), két talált hiba javítva a `00`-ban: (1) a Copilot a félkész `conventions.md`-ből kihagyta a formátum-jelölőt (a minta `<the number of the template>` helyőrzője homályos volt) → a minta a mai számot írja (`today 8` / `ma 8`), a jelölő kötelező; T0-őr: a `main-ahead-check/plugins-only` a skill számát a `doc_parsers.CONVENTIONS_FORMAT`-hoz méri; (2) az első futás a titok-értékek nélkül zárt (a `check`-ek bukva) → a második futás elsőként minden példány `check`-jét futtatja, és a bukót javíttatja. Mérve élőben: az üres projektben az első kérdés megjött; a 6 példány (docbridge `design-input` + `doc-sync`, `knowledge-base`, `jira` read + move + Done) és a félkész fájl (`Setup state: plugins-only`) elkészült; a kapu az `as-add-cycles`-t megállítja. `--type auto --level 0` 674 zöld (`tests/results/20261207T005234Z-dev`), jegyzék `--accept` (`tests/results/20261207T005142Z-dev`).
- 2026-12-07 — `P14` (`L35-D15`, `Q20`) a Felhasználó kérésére, végrehajtás közben: üres projektben előbb a pluginok — a félkész `conventions.md` (`Setup state: plugins-only`, mindig angolul) és a kapuja (`main-ahead-check.py` 0. lépése), bármely plugin példányosítható `conventions.md` nélkül, az új ciklus nélküli forrás-pont (`project_setup_sources`, 39 pont), a `confluence-docbridge` `design-input` ezen is, a `00` két futása (hu, en) és a dokumentáció (hu, en); T0 `main-ahead-check/plugins-only`, `plugin-run/source-point-project-setup`, a docbridge ciklus nélküli olvasása zöld; `--type auto --level 0` 674 zöld (`tests/results/20261207T002227Z-dev`), a 144 telepítési eltérés szándékos, referencia-jegyzék `--accept` (`tests/results/20261207T002131Z-dev`). Közben talált hiba javítva: a `P13` négy termékfájlban körazonosítót (`L35-D14`) hagyott a megjegyzésekben (`product-text-check.py` PT3) — törölve.
- 2026-12-06 — `P13` (`L35-D14`, `Q19`) a Felhasználó kérésére, végrehajtás közben: a központosított zárás új kérdése (*Will ale-spec run on CI?*), a szabály alapú változat `--ci-agent none`-nal (a `.ci/`-ben csak README, belépő nélkül), a `09a` farka, a `00` és a `09a` szövege, a `installation.md` és a `centralized-ci.md` (hu, en); T0 `install/ci-agent-none` és a `phase-close/09a-sdd-mode` új ága zöld, bats `T1-120`, `T1-121` zöld; a meglévő interaktív esetek (`T1-057`, `T1-058`, `T1-111`, bats és pester) bemenete az új kérdés válaszával; referencia-jegyzék `--accept` (`tests/results/20261206T161245Z-dev`); a keret tesztje: `tests/results/20261206T161345Z-auto` (T0 + T1 + T1′, 1063 zöld, 0 piros, 16,2 perc).
- 2026-12-06 — E12 újrafuttatva tiszta munkafán a `8a5ba7f` (confluence-docbridge 3.0.0) után: `tests/results/20261206T151649Z-auto` (T0 + T1 + T1′, 1057 zöld, 0 piros, 16,3 perc); az E11 és a cycle-02 továbbra is az MR !7 merge-ére vár
- 2026-12-06 — `P12` a Felhasználó kérésére: a `confluence-docsync` → **`confluence-docbridge` 3.0.0**, két szereppel, szerepenként egy példány, közös fiókkal és tokennel (`role`: `design-input` · `doc-sync`); a **`design-input`** a `conventions.md` LLD- / HLD-sorában álló Confluence-oldalt a négy tervező forrás-ponton és a `before_doc_sync`-en élőben olvassa (REST v2 storage → saját markdown-átalakítás a futás git elől rejtett `pages/` mappájába, sosem commitolva; a commitolt nyom a `design-input.md` a verzióval; verzióváltás a ciklus közben `⚠`); rossz pontra kötött példány `FAIL_FATAL`; a `doc-sync` a korábbi működés; az interjú első kérdése: tervezési bemenet / dokumentum-szinkron / mindkettő (két példány); a `01` és a `08` a `design-input` riportjából olvassa az URL-es LLD-t; az `alespec_plugin` `reference()` az `lld` / `hld` sort is ismeri; dokumentáció (hu, en) mindenütt; T0: két új eset (`confluence-docbridge/design-input`, `…/design-input-errors`; négy mutációval ellenőrizve), a teljes T0 csak a szándékolt jegyzék-eltérést mutatta, `--accept` (`tests/results/20261206T151506Z-dev`); élő próba az `adam-demo`-n a Felhasználó LLD-oldalával (`5046273`): mindkét `check` `PASS`, a `design-input` az oldal 1. verzióját olvasta, a teljes oldal hibátlanul alakult markdownná, a git a `pages/`-t nem látja; a `doc-sync` 5 oldalt változatlannak talált
- 2026-12-06 — `P12` élő próba közben talált hiba javítva: a `/as-cycle-status` a gyakorló módban elfogadott validálást („PASS (training acceptance)”, nyitott DoD-tételekkel) FOLYAMATBAN-nak mutatta, miközben a ciklus a szabály szerint már továbbment (doc-sync, merge KÉSZ) — a `cycle-status.py` most a `training-accept.json` élő rekordját (`training-accept.py active`, csak gyakorló telepítésben, csak az utolsó lezárt körre) figyelembe veszi a teljes flow-ban, a quick-flow-ban és a PR-körben; a Felhasználó a régi `adam-demo.old` másolatban (tanuló módú ciklus) futtatta, ott derült ki; T0 `training-round/flow` kiegészítve (gyakorló scriptekkel KÉSZ, élessel FOLYAMATBAN; mutációval ellenőrizve), `cycle-artifacts.md` (hu, en) egy mondattal; referencia-jegyzék `--accept` (`tests/results/20261206T134628Z-dev`), a teljes T0 előtte csak a két szándékolt fájl-eltérést mutatta
- 2026-12-06 — E12 újrafuttatva tiszta munkafán a `ce2b578` után: `tests/results/20261206T113554Z-auto` (T0 + T1 + T1′, 1055 zöld, 0 piros, 17,1 perc); élő ellenőrzés: Testmo (`adam-demo` alatt 8+8 leltár-eset, mind a 16 kötve, 9 kézi eset a ciklus mappájában, 7 automatizált futás két forrással), Sonar (kapu OK, 0 nyitott hiba, lefedettség 89,7%), Jira (AD-1…AD-4 In Review, AD-5/AD-6 To Do — a cycle-02-é), Confluence (egyetlen `adam-demo — docs-alespec-autogenerated` mappa 5 oldallal, a második futás 5 változatlan); az E11 (Done a `12-jira-done`-nal) és a cycle-02 az MR !7 merge-ére vár
- 2026-12-06 — `upgrade.md` (hu, en): a `jira` sora 1.1.2-re (a Done-példány a merge után), új sor a `confluence-docsync`-ra (új gyári plugin) és a `testmo` 1.4.3-ra (változatlan eset, beágyazott osztály, közös Testmo-projekt); referencia-jegyzék `--accept` (`tests/results/20261206T113422Z-dev`).
- 2026-12-06 — `P12` élő próba (a Testmo kiürítése után minden újra feltöltve, az `adam-demo` alá), két talált hiba javítva: (1) **`testmo` 1.4.3:** a leltár-kötés a beágyazott (`@Nested`) osztály tesztjét nem a külső osztály fájljához sorolta (`classname` `…TimeServiceIT$NoTimeServer`, a `file_matches` a `$`-t nem kezelte osztályhatárként) — élőben a 8 integration-tétel egyike sem kötődött, figyelmeztetés nélkül; most a `$` is határ. T0: `testmo/inventory-link-kinds` egy `HealthIT$NoServer#quiet` tétellel (mutációval: a javítás nélkül bukik). Élőben utána: `16 linked to the last validation round`. (2) **`jira` 1.1.2:** a Done-ra semmi nem léptette a jegyeket — az `adam-demo` `04-jira-move` négy sora a PR-ig visz, a Done-hoz külön példány kell (`transition: Done`, `after_merge`, `skip_in_ci: true`; a térkép sora nem lehet, mert a `skip_in_ci` az egész példányé, a léptető pedig a központi CI-ben is fut), de az interjú nem ajánlotta; most a „jegyek is lépjenek” válasz a Done-példányt is felkínálja (`setup_plugin.md`, a `00-project-setup` hu/en, a `plugins.md` hu/en, a recept 5. lépése); az `adam-demo`-ban `12-jira-done` (check PASS). Mért eredmények: **Testmo** — `adam-demo / Test-inventory / {integration, unit}` 8+8 eset, `adam-demo / cycles / cycle-01-health-endpoint / manual` 9 kézi eset (`/as-manual-test-plan` a Copilottal, As-built, `TG-01`–`TG-09`, kapu 0, `after_manual_test_plan` PASS, `adam-demo` `7a74349`), 7 automation run (`adam-demo-unit`, `adam-demo-integration`); a round-06 két futása 16-16 tesztet visz — a `run-tests.py` almappa-javítása (`5ec81f2`) előtti kör adata, az új körök már kategóriánként válnak. **Confluence** — az 5 oldal a `adam-demo — docs-alespec-autogenerated` mappában (a felületen is, a move hívás után), a második futás `5 unchanged`. **Sonar** (a céges szerver API-ja) — Quality Gate OK, 0 nyitott találat, 0 bug / vulnerability / code smell / hotspot, lefedettség 89,7 %, 144 sor; egyezik a round-06 `validate_scan` eredményével. **Jira** — AD-1…AD-4 `In Review` (a `04-jira-move` négy horgonya PASS: In Progress ×3, In Review), AD-5, AD-6 `To Do` (cycle-02). `--type auto --level 0` 525 zöld + 144 telepítési eltérés (`tests/results/20261206T112250Z-dev`), `--accept`.
- 2026-12-06 — `P12` élő próba közben talált hiba javítva: a `confluence-docsync` a máshol álló oldalt a v2 `PUT` `parentId`-jával költöztette — az API (v1, v2, CQL) szerint az `adam-demo — design-drift` a `docs-alespec-autogenerated` mappában állt, a felület (a mappa listája és az oldalsáv) viszont nem mutatta: az oldalfa a v2 szülő-átírást nem mindig követi. Élőben kimérve: a felület költöztető hívása (`PUT /wiki/rest/api/content/<id>/move/append/<mappa>`) a fát is frissíti — utána mind az 5 oldal látszott. **2.0.1:** a költöztetés ezzel a hívással megy, a tartalom-frissítés `parentId` nélkül, a változatlan tartalmú oldal új verzió nélkül költözik (`unchanged (moved into the folder)`). T0: a hamis szerver a v2 `parentId`-t nem követi, csak a move hívást; a `confluence-docsync/publish` a move hívást, a változatlan oldal verzióját és a `parentId` nélküli `PUT`-ot méri (mutációval: a régi út `a README szülője old-cycle-folder`). **`testmo` 1.4.2:** az interjú új 2b. kérdése — használja-e más alkalmazás is a Testmo-projektet; igen → a `folder_root` és a `source_prefix` mindkét példányban a projekt neve (a források és a repository-mappák projektszintűek, a forrás mappába nem tehető), nem → mindkettő üres; `plugins.md` (hu, en). `--type auto --level 0` 525 zöld + 144 telepítési eltérés a szándékolt változásból (`tests/results/20261206T110623Z-dev`), `--accept` (`tests/results/20261206T111544Z-dev`).
- 2026-12-06 — `E12` újrafuttatva a `confluence-docsync` / `jira` csomag-commit (`dee4af8`) után, tiszta fán: `tests/results/20261206T095519Z-auto` (T0 + T1 + T1′, 1055 zöld, 0 piros, 15,8 perc). Az `E11` továbbra is az MR !7 beolvasztására vár (Done, cycle-02).
- 2026-12-06 — `P12` élő próba után, a Felhasználó döntései szerint: a `confluence` plugin **`confluence-docsync` 2.0.0** lett (a név azt mondja, amit csinál; régi név nincs). (1) **Két kapcsolható rész:** `sync_docs` (alapból be — a `docs-generated/` legfelső szintű fájljai) és `sync_test_inventory` (alapból ki — a leltár a Testmóba megy); mindkettő ki → `FAIL_FATAL`. (2) **Saját, ciklusfüggetlen mappák:** a `conventions.md` *Generated docs in Confluence* sora a projekt Confluence-mappája; alatta a plugin a `<title_prefix> — docs-alespec-autogenerated` és a `<title_prefix> — testinventory-alespec-autogenerated` mappát a közvetlen gyerekek közt keresi (`direct-children`, lapozva), a hiányzót létrehozza (`POST /folders`). Élőben kimérve: a Confluence a mappacímeket is téren belül egyedinek tartja (`A folder exists with the same title in this space`) → az előtag kötelező része a mappanévnek (a Felhasználó döntése: előtaggal, alapértéke a projekt neve, az interjú rákérdez); a tér más részén álló azonos című mappa `SKIPPED` a teendővel. (3) **CI-ben soha:** a `skip_in_ci` / `only_in_ci` kikerült; CI-futtatón a futás `SKIPPED`, a `check` `PASS` hívás és titok nélkül. (4) **Az interjú:** mit szinkronizáljon → a részek pontja (`after_doc_sync`, megmutatva — a leltárt is egyedül a `08` írja) → a projekt mappája (a `conventions.md` sorába; a skill kimondja, hogy ez az interjú a sort is írja) → szerver és titok-nevek (a `jira` nevei újra használhatók; a token azért kell, mert script nem használhatja az ágens MCP-belépését) → `title_prefix`. A **`jira` 1.1.1** interjújának új 0. kérdése: a Jira csak forrás (egy `read` példány), vagy a jegyek is lépjenek (ajánlott Jira-táblánál: a `read` mellé egy `transition` példány, ugyanazokkal a nevekkel) — a `00-project-setup` (hu, en) és a `plugins.md` is. Dokumentáció mindkét nyelven: `plugins.md` (a szakasz újraírva, a katalógus, a recept 5. és 7. lépése, a token-bekezdés), `living-docs`, `alespec-sdlc`, `conventions`, `skills-and-agents`, `full-flow`, `troubleshooting`, `installation`, `upgrade`, a README-k, a `plugins-readme` és a `conventions.md` sablonsora, a könyvtár-leírás. T0: `confluence-docsync/publish` (mappa-létrehozás, lapozott gyereklista, második futás a meglévő mappát találja, változatlan → nincs írás, frissítés, költöztetés a plugin mappájába), `/parts` (leltár a saját mappájába, csak leltár, mindkettő ki, nem bool, foglalt mappanév), `/errors` (CI és `AS_CI_RUN` → `SKIPPED` hívás nélkül, publish again), `/check` (CI titok nélkül `PASS`, részenként a mappa állapota); `--type auto --level 0` 525 zöld + 144 telepítési eltérés a szándékolt doksi- és plugin-változásból (`tests/results/20261206T094432Z-dev`), referencia-jegyzék `--accept` (`tests/results/20261206T095324Z-dev`). Élőben (`adam-demo`): a régi kód `--uninstall`, az új telepítve, a példány `06-confluence-docsync`, a sor a 4522002 mappára; `--only` pótlás → `PASS — published 5 of 5 … folder created: adam-demo — docs-alespec-autogenerated`, az 5 oldal átköltözött; a két elavult leltár-oldal és a két üres régi mappa (`Untitled folder…`, `adam-demo run 2…`) a Felhasználó engedélyével lomtárba került; `adam-demo` `c7d075b`, az MR !7 ágán.
- 2026-12-06 — `E12` zöld: `tests/results/20261206T050655Z-auto` (T0 + T1 + T1′, 1054 zöld, 0 piros, 15,4 perc). **Megállás az `E11`-nél (a Felhasználó keze kell):** az élő próbán (az `adam-demo` visszaállítva, `/as-project-setup`, cycle-01 `01`–`09a`, MR !7) mérve: a jegyek To Do → In Progress → In Review (AD-1…AD-4; az epic is), a spec és a terv Források alszakasza a tudásbázisra és a jegyekre hivatkozik, a `validate_scan` review-példánya lefutott, a Sonar-kapu zöld, a doc-sync után a `dtdemo/folder/4620313` alatt a 7 oldal (a régi célból áthelyezve), a második doc-sync „7 unchanged”, a Testmo `cases` és `results` élesben (16 TI-eset, 7 futás, összekötve). Nem mérve: a negyedik állapot (Done az `after_merge`-en) és a második ciklus (AD-5, AD-6) — mindkettő az MR !7 beolvasztására vár (az `01` friss `main`-ről nyit ágat), a beolvasztást az automatikus engedélyező elutasította, és nem kerülöm meg; a deploy (AWS EKS, Argo CD) a `main` pipeline-jára vár, és az `adam-demo`-nak nincs `.gitlab-ci.yml`-je, a CI-titkokat nem másolom projektek között. Folytatás: a Felhasználó beolvasztja az MR !7-et (`/as-finish-pr`), utána ugyanez a parancs folytatja (Done, cycle-02, zárás).
- 2026-12-06 — `E12` első futása (`tests/results/20261206T044148Z-auto`): 1048 zöld, 6 piros — a T1 és a T1′ `install-plugin` esetei (`T1-202`–`T1-204`, bats és Pester): a `--list` `installed (1.0.0)`-t várt, de az `agent` és az `mcp` 1.1.0, a `sonar-local` 1.0.10 (a `list34` emelte, a T1 azóta nem futott — a `list34` tesztje ide tolódott), és a `.alespec-plugins/` hiányát várták, holott a telepítő ebben a körben már a README-vel létrehozza → a tesztek a verziót a forrás `plugin.json`-jából veszik (a „available” próba `9.9.9`-re emel), a mappában csak a `README.md`-t várják; T1 + T1′: 386 zöld.
- 2026-12-06 — `P12` élő próba, a második doc-sync változatlan tartalommal (`E11` utolsó feltétele): a `confluence` „0 created, 0 updated, 7 unchanged” — új verzió nincs; a `testmo` `cases` viszont mind a 16 `TI-…` esetet újra PATCH-elte („16 updated”), minden futás új esetverziót nyitott → a `testmo` (1.4.1) összeveti a meglévő esetet (név, címkék, a küldött mezők) és változatlannál nem küld PATCH-et (`unchanged`, a leltárban és a kézi esetekben is); az első élő próba így is „16 updated”-et adott: a Testmo a HTML-entitásokat feloldva tárolja (`&#x27;` → `'`) → az összevetés mindkét oldalt feloldja, élőben most „0 updated, 16 unchanged”; a T0 csonk-szervere is feloldva tárol (a tételekben idézőjel), a hiba visszaromlását a `testmo/cases` és a `testmo/manual-cases` elkapja (a feloldás nélküli változattal mindkettő piros). Közben: az `install-plugin` frissítése a példánnyal bíró kódra (`testmo`, két példány) is kiírta az önteszt figyelmeztetését — a `install.sh` útján ez már javítva volt, az `install-plugin` útján nem → `install-helper.py` `plugin_install`: példánnyal bíró kódra nincs önteszt-figyelmeztetés; `installation.md` (hu, en), `plugins.md` (hu, en); T0 `install-helper/plugins-upgrade`: a példány nélküli testmo figyelmeztet, a példánnyal bíró nem.
- 2026-12-06 — `P12` élő próba, a `testmo` `results` módja élesben (`dt-demo.testmo.net`, 1-es projekt, `adam-demo` mappa; a cycle-01 hat köre, 7 futás, a TI-esetekhez kötve): a round-06 mindkét futása 16 tesztet mutatott, és minden `TI-U` két automata teszthez kötődött — a `run-tests.py` a glob-cellájú eredményfájlokat laposan a kör gyökerébe másolta, és mindkét kategória `eredmeny`-ébe ugyanazt a mintát írta (`round-06/*.xml`), így a fogyasztó (a `testmo`, a `cycle-status`) a másik kategória fájljait is olvasta → a glob találatai kategóriánként saját almappába kerülnek (`<kör>/<kategória>/`), az `eredmeny` ott a minta; a `cycle-status` a minta saját mappájában keres; `cycle-artifacts.md` (hu, en) frissítve; T0 `run-tests/junit-glob`: két azonos mintájú kategória, mindkettő csak a saját fájljait látja. Egy utólag bekötött `results` példány a már lefutott kör-szintű `after_validate`-et nem pótolja (tervezett: a következő validálás tölt fel) — a próbához az állapotot ideiglenesen félretettem, utána visszaállítottam.
- 2026-12-06 — `P12` nulláról indított élő próba, a Confluence-áthelyezés élő ellenőrzése közben: (1) a `plugin-run.py --only <példány>` a lezárt (`done`) ciklus-szintű ponton (pl. `after_doc_sync`) a nem `PASS` példányt sem futtatta újra, pedig a `confluence` dokumentációja a „publish again” utat éppen így írja → a `catch_up` a lezárt ponton is átengedi a nem `PASS` eredményű példányt (az eredményét törli, és csak az új lépést fűzi a sorhoz), a `PASS` példányt továbbra is elutasítja; T0 próba: minden POST bukása után `SKIPPED`, majd `--only 06-confluence` → „published 3 of 3 document(s): 3 created”, a második `--only` a `PASS` példányra elutasítva. Élőben a 7 oldal a cél (`4620313`) alá került (`parent = 4620313` CQL: 7 találat). (2) a `testmo` telepítésekor az önteszt figyelmeztetése a `cases` módot az `after_plan_test`-hez is kötötte, és az `00-project-setup` (hu, en) is az `after_plan_test`-re hozta létre a `cases` példányt — az improve-list34 óta a mód az `after_manual_test_plan` és az `after_doc_sync` horgonyon fut (`setup_plugin.md`) → a skill mindkét nyelven, a `run.py` üzenete és a `training-round.py` leírása javítva.
- 2026-12-06 — `P12` nulláról indított élő próba, `08`: a `confluence` az új célmappa (`dtdemo/folder/4620313`) helyett a régi futás azonos című oldalait frissítette a régi mappában („0 created, 7 updated”) — a cím a térben egyedi, a plugin a találatot helyben frissítette, a szülőjét nem nézte; a dokumentáció pedig azt ígéri, hogy a cél áthelyezésekor elég a `conventions.md` sorát átírni → a frissítés a máshol álló oldalt a cél alá költözteti (`parentId`, változatlan tartalomnál is), a riport `updated (moved under the target)`, egy `⚠` sor megnevezi a költöztetett oldalakat; T0-eset a hamis Confluence-szerveren. A ciklus 1 lefutott `01`–`09a`-ig (MR !7, a jegyek `In Review`-ban). T0: 552 pass + a `plugins.md` szándékolt jegyzék-változása `--accept`-tel.
- 2026-12-06 — `P12` nulláról indított élő próba, `07`: a stop-számláló a `MF-01`-et 3/3-nak számolta, mert a reviewer a korábbi körök utáni teljes körben is `MF-01`-től számozott (a stabil azonosító szabálya csak a gyors kört említette), így a számláló különböző hibákat vont össze → az `as-reviewer` szabálya: teljes körben is elolvassa a korábbi körök `code-review.md`-jét, a még meglévő probléma megtartja az azonosítóját, az új a legnagyobb után kap számot. A `07` ezután zöld (6. kör, a drift-02 egy valódi tervhiányt pótolt: a stub HTTPS-kapcsolatának negatív tesztje). T0: 524 pass + az `as-reviewer` szándékolt jegyzék-változása `--accept`-tel.
- 2026-12-06 — `P12` nulláról indított élő próba (a Felhasználó kérése: az `adam-demo` visszaállítva, `/as-project-setup`, két ciklus) közben talált négy keret-hiba javítva: (1) a `knowledge-base` a `cycle_open_sources`-on 5 MCP-hívás után egyetlen nyers választ sem mentett, és a futtató elfogadta → `plugin-run.py`: egy `mcp` típusú `PASS` / `FAIL_FIXABLE` válasz `mcp-reply-*` nélkül érvénytelen (`plr_mcp_no_reply`, `FAIL_FATAL` az újrapróbálás lehetőségével); (2) a `03a` modellje egyszeri (`-p`) futásban a saját javaslataival zárta le az öt kérdést („this run cannot wait for answers”) → a közös kérdezési kör szabálya kimondja: kérdést csak a felhasználó zár le, nem-interaktívnak látszó munkamenetben sem; (3) az újratelepítés a beállított példányú kódokra (`command`, `confluence`, `jira`, `sonar-remote`) is „ezen a gépen nem futna” önteszt-figyelmeztetést írt, és a zárósor „példány nélkülinek” mondta őket → a példánnyal bíró kód öntesztje csendes, a zárósor csak a valóban példány nélkülieket sorolja; a `.alespec-plugins/` README-je csak a második telepítéskor jelent meg követetlen fájlként → a telepítő a mappát mindig létrehozza a README-vel; (4) a `06` lezárt a `check-log.md` `Források — kódolási szabályok` alszakasza nélkül, és csak a `07` belépője (SRC1) fogta meg → a `06` lezárása ugyanazt méri (`pcm_src1_open`). Új T0-esetek: `factory-plugins/mcp-agent-call` (nyers válasz nélkül `FAIL_FATAL`, vele `PASS`), `phase-commit/src1-open`, az `install-helper/plugins-upgrade` példányos újratelepítése. T0: 668/668 zöld (`tests/results/20261206T030247Z-dev`), a szándékolt jegyzék-változás `--accept`-tel.
- 2026-12-06 — `P12` élő próba: a `knowledge-base` valódi mérése (Copilot CLI, `adam-demo`, OAuth-belépés az Atlassian MCP-szerverre). Két talált hiba javítva: (1) a régi `https://mcp.atlassian.com/v1/mcp` címen a jóváhagyás „Something went wrong” hibával elakadt; a `/v2/mcp` cím működik, de ott az eszközök neve más (`searchConfluence`, `getConfluenceContent`), a `plugins.md` kész configjai viszont a v1-es neveket (`searchConfluenceUsingCql`, `getConfluencePage`) adták → a recept 3. lépése a v2 címet és a jóváhagyó oldal teendőjét (a site választása, Read + Search elég) írja, a configok és a 6. lépés a v2 neveket, a hibatábla a régi neveket mint okot; (2) a modell a hosszú választ (24 KB keresés) rövidítve mentette, amit a szabály nem engedett → a `mcp.md` 5. lépése megengedi, jelölt kihagyással. Mérés egy ideiglenes `specs/cycle-99-probe` mappán (utána törölve): `spec_sources` → `PASS` (a megadott oldal + 5 tudásbázis-oldal, 7/10 hívás; a `kb-sources.md` az oldalak saját szavaival, valódi eltérésekkel: HSTS, biztonsági kapu), `validate_scan --only 08-knowledge-base` → `FAIL_FIXABLE` 5 tétellel (Javadoc, OpenAPI, Spring Security, névkonvenció), stabil `kb-<szabály>-<fájl>` azonosítókkal; a standard és a ciklus döntése közti ütközés (actuator külön porton) helyesen `warnings` sor. Mellékesen: a keret-teszt a piszkos fájlok listájában az első fájl első betűjét levágta (`ocs/en/plugins.md`; a `git_out` `strip()`-je) → javítva. T0: 523 pass + a `plugins.md` szándékolt jegyzék-változása `--accept`-tel (`tests/results/20261206T010358Z-dev`).
- 2026-12-06 — `P12` élő próba közben talált keret-hiba javítva (`phase-commit.py`): a `08` záró commitja kipipálatlan `doc-sync-plan.md` tétellel is lezárt (a Copilot megírta a nyolc dokumentumot, de a 16 tételt nem pipálta ki), és a hibát csak a `09a` belépő kapuja fogta meg — most a `08` lezárása ugyanazt a feltételt méri (kipipálatlan tétel a tervben, nyitott `Q` a `doc-sync-questions.md`-ben → `exit 1` a fájllal és a darabszámmal; új `ui` kulcs `pcm_doc_sync_open`, hu, en). T0: új `phase-commit/doc-sync-open`; `--type auto --level 0` 523 zöld (`tests/results/20261206T003036Z-dev`, a 144 telepítési eltérés a `phase-commit.py` és a `status-keys.json` szándékolt változása), referencia-jegyzék `--accept` (`tests/results/20261206T003947Z-dev`). Az élő próba végigment: `05` két javítókörrel PASS (`27e76c7`), `06` (22 task, unit 3, integráció 5, E2E 9/9; `0b20ae9`), `07` gyakorló elfogadással (DoD-07/09/10 nyitva; `6205cec`), `08` (`759068a`, a javítás után újra `8883645`; a Confluence `dtdemo` mappájában 7 oldal létrejött, a markdown helyesen alakult át; egy második publikálás változatlan tartalomnál „0 created, 0 updated, 7 unchanged”), `09a` (a Felhasználó jóváhagyásával push és MR: `gitlab.com/alespec-edu/adam-demo/-/merge_requests/5`, `c7c0205`). Az `AD` jegyek: `after_cycle_open` → csak az epic `In Progress` (a javítás előtt), `before_implement` → mind a négy `In Progress` (a javított bejárással), `before_validate` → `In Sdd Validation`, `after_create_pr` → `In Review`; az `AD-5` (nem része a ciklusnak) `To Do`. A CI-oldali PR-kör nem futott: az `adam-demo`-ban nincs `.gitlab-ci.yml` (a pipeline a GitLab Duo kódreview-ja volt).
- 2026-12-06 — `P12` élő próba közben talált keret-hiba javítva (`doc_parsers`): a `03b` kapuja (`PH2`/`PR1`) angol telepítésben a terv által létrehozott E2E szkripteket (`test/e2e/e2e-up.sh`, `e2e-down.sh`) hiányzónak jelezte, mert a felmentés a lefordított üzenetet a magyar „nem létezik” szöveggel hasonlította össze — a `_script_problems` most nyelvfüggetlen fajtát is ad (`missing` · `not_executable`), a `hianyzik` ebből számol. A hibát a Copilot maga diagnosztizálta (Q12), és nem javította ki a keretet. T0: új `doc-parsers/pr1-missing-any-lang` (magyar és angol `lang-keys.json` mellett is `missing` / `not_executable`); `--type auto --level 0` 522 zöld (`tests/results/20261205T234745Z-dev`, a 144 telepítési eltérés a `doc_parsers.py` szándékolt változása), referencia-jegyzék `--accept` (`tests/results/20261205T235737Z-dev`). Az élő próba állása: `02` (`10a1bed`) → `03a` Q01–Q06 és visszaküldés a `02`-be (`N01`, időszerver-beállítás nélküli TC-02/03, `e025782`) → `03a` (`5715a78`) → `03b` Q07–Q11, visszaküldés a `03a`-ba (JaCoCo, `a138299`) → `03b` (`ce8fdec`) → `04` (`7e92215`; a modell a gépi `gyors`/`nehez` értékeket tévesen nyelvi hibának nézte) → `05` fut; a `knowledge-base` minden forrás-ponton `FAIL_FATAL` → „folytatás nélküle”.
- 2026-12-06 — `P12` élő próba (Copilot CLI, `adam-demo`), két talált hiba javítva a `jira` pluginban: (1) a `cycle_open_sources` olvasása a jegyek leírását a REST v2 Jira wiki-jelölésében írta az `issues.md`-be (`{{GET /health}}`) → `wiki_to_md` (`{{x}}`, `{code}`/`{noformat}`, `hN.`, `*bold*`, `#` és `*` listák, `[szöveg|url]`, `||fejléc||`); (2) az `after_cycle_open` csak az `AD-1` epicet léptette, mert a Copilot az `01`-ben nem egészítette ki a `cycle-sources.md` tábláját a gyerek-jegyekkel (a skill ezt a modellre bízza) → a léptetés egy sornál ugyanúgy bejárja a szomszédokat, mint az olvasás (`neighbours`, `transition_keys`), így a lépés nem függ a modelltől. T0: `jira/read-cycle-sources` a wiki→markdown ellenőrzéssel, `jira/transition-map` egy-soros bejárással; `--type auto --level 0` 521 zöld (`tests/results/20261205T231100Z-dev`, a 144 telepítési eltérés a `plugins.md` szándékolt változása), referencia-jegyzék `--accept` (`tests/results/20261205T232022Z-dev`). Az élő próba eddig: `/as-project-setup update` (a `conventions.md` 7→8: az új körben bejött sorok miatt a kapu megállította az `01`-et — várt viselkedés), az `01` a régi `cycle-01` ág-mentések miatt a 2-es számot adta (minden `cycle-01` nevű helyi ág ciklusnak számít — helyes; a mentések tagekbe kerültek), a `05-jira-read` PASS (`AD-1` és 3 gyereke), a `08-knowledge-base` `FAIL_FATAL` (a Copilot CLI-ben az `atlassian` MCP bejelentkezése a Felhasználó keze) → `on_fatal: ask` → „folytatás nélküle” → a roadmap *Sources* sorában „no source” — a Copilot a forrás-pont „folytatás nélküle” ágát csak a `plugin-point.md` átolvasásával találta meg (előbb `--accept-skip`-pel próbálkozott).
- 2026-12-05 — `P11c` kész (a Felhasználó döntése a `P12` közben: „ez a knowledge-base confluence-specifikus?” → „most csináljuk”): a `knowledge-base` szabálya rendszerfüggetlen — a tudásbázis bármely URL a példány MCP-szerverén (Confluence, Notion, SharePoint, wiki), az oldalt a szerver lekérő eszköze kapja (URL, vagy az eszköz által kért azonosító; Confluence-nél a `/pages/` utáni szám), a keresés a szerver kereső eszközével, a CQL csak a Confluence példája; „ne feltételezz olyan eszközt vagy lekérdező nyelvet, amit a szerver nem ad”. A `cycle-sources.md` második táblája `Confluence-oldalak` / `Confluence pages` → **`Megadott oldalak` / `Given pages`**, az olvasó kulcsa `confluence` → `pages` (`alespec_plugin.CS_PAGE_TITLES`, `doc_parsers`); visszafelé kompatibilitás nincs (meglévő `cycle-sources.md` még nem állt egyetlen projektben sem). Átírva: a sablon (`lang/{hu,en}/01-add-cycles.md`), az `01` és a `02` kérdése (Confluence, wiki, SharePoint …), az `add-cycle-before-current`, a `00` sablonsora és interjúja, a `knowledge-base` `plugin.json`/`setup_plugin.md` (Notion szerver-név, Copilot CLI MCP-konfig), a `mcp/setup_plugin.md`, a `phase-commit` megjegyzése, a doksi (hu, en: `plugins`, `cycle-artifacts`, `full-flow`, `skills-and-agents`, `routes`, `process-diagram`, `platform-integration`, `troubleshooting`, `conventions`, `living-docs`), a szerkezeti leírás, az `asdev-create-plugin` és a kör összefoglalója. Ellenőrzések zöldek; T0: a `cycle-sources` olvasó és a `factory-plugins/shape-and-text` az új címekkel és a szabály új kulcsszövegeivel (521 eset zöld, `tests/results/20261205T224032Z-dev`; a 144 telepítési eset csak a doksi és a promptok szándékolt változása miatt tért el), referencia-jegyzék `--accept` (`tests/results/20261205T224937Z-dev`).
- 2026-12-05 — `P12` élő próba közben talált hiba javítva: a `jira` és a `confluence` `check`-je egy rossz belépésnél (a `_USER` sorban nem e-mail állt) „project AD not found (HTTP 404)” / „folder … is not found”-ot írt, mert az Atlassian a hibás Basic belépést névtelen hívóként kezeli. Most 404-nél a plugin megkérdezi, ki van belépve (Jira `/rest/api/2/myself`, Confluence `/wiki/rest/api/user/current`); ha senki, `FAIL_FATAL` „does not accept the e-mail and token” a `local.env` két sorának pontos teendőjével (e-mail + ugyanannak a fióknak nem-scoped API tokenje). T0: `jira/check-statuses` és `confluence/check` a két 404-ággal bővült; `--type auto --level 0` zöld (665, `tests/results/20261205T180837Z-dev`), a referencia-jegyzék nem változott. Az `adam-demo`-n újratelepítve, a check már a belépési teendőt mondja. A státuszok: az AD projektben `To Do`, `In Progress`, `In Review`, `In Sdd Validation`, `Done` (a táblán az oszlop „In Human Review”-ra nevezve, a státusz nem) — a `transition_map` sorai a Felhasználó döntésére várnak.
- 2026-12-05 — **Megállás a `P12` előtt** (élő próba, a Felhasználó döntése és keze kell): az `adam-demo` a `cycle-01` `08`-as fázisa után áll (`feature/cycle-01-health-endpoint`, 31 commit a `main` előtt, nincs beolvasztva), a keret `copilot` platformra, gyakorló módban, az `improve-list34`-ből telepítve. Kérdés: melyik ciklus legyen az élő próba (a `cycle-01` lezárása `09a`-val, majd a `cycle-02` a Jira-bemenettel — a beolvasztás kifelé ható), és a Claude Code platform telepítése mellé, hogy az Atlassian MCP-t ez a munkamenet hívja; a teszt-jegyek létrehozása megerősítést, az OAuth-bejelentkezés és a token a Felhasználó kezét kívánja. A kör összefoglalója a `knowledge-base`-zel frissítve.
- 2026-12-05 — `P11b` kész (a Felhasználó döntése a `P11` után, lásd lent): új gyári **`knowledge-base`** plugin 1.0.0 (`type: mcp`; `plugin.json`, `mcp.md`, `setup_plugin.md`), tizennégy gyári plugin. A feladat a plugin saját szabályában, pontonként: az öt forrás-ponton a céges tudásbázis (a `conventions.md` sora) és a ciklus megadott Confluence-oldalai (`cycle-sources.md`; a `cycle_open_sources`-en a `01`-es sorok, a `spec_sources`-en mind) → `kb-sources.md`; a `validate_scan`-en a diff a standardokhoz (`standard_pages`, vagy keresés a tudásbázisban), `FAIL_FIXABLE` stabil `kb-` id-vel. Az alap-bekötés (`defaults.run`) az öt forrás-pont és a `validate_scan` — a plugin „tudja, hova kell bekötni”, az `on_fatal: ask`-ot a beállítás ajánlja (a `plugin.json` alapértékei keret-mezőt nem visznek); `skip_in_ci: true` alapból; `instructions.md` csak a projekt fókuszához, a futtató nélküle is hív. Az `mcp` három mintája (`prompts/plugins/mcp/examples/`) törölve, a `mcp/setup_plugin.md` a `knowledge-base`-re mutat; a `00` (sablon és interjú, hu, en), a `doc_parsers` docstringje, az `asdev-create-plugin`, a `plugins-readme` és a szerkezeti leírás a `knowledge-base`-t nevezi meg; a doksi (`#knowledge-base` szakasz, az Atlassian-recept és a Confluence-forrás mintája átírva, `upgrade` sor, tizennégy). Telepítés: `install-plugin` (nem az alaptelepítés része). T0: a `factory-plugins/shape-and-text` a `knowledge-base`-t is validálja (alap-bekötés, `skip_in_ci`, a szabály kulcsszövegei pontonként), a mintamappa hiányát és az `mcp` átirányítását méri; a `mcp-agent-call` egy `knowledge-base` példánnyal `instructions.md` nélkül is `exit 3`, a CI-ben `SKIPPED`; a plugin-esetek (82) zöldek; referencia-jegyzék `--accept` (`tests/results/20261205T174207Z-dev`). Az `E8` mintákra vonatkozó része ezzel a `knowledge-base` pluginra szállt át.
- 2026-12-05 — `P11` kész: a 9. szakasz maradék sorai — a `plugins.md` *Atlassian-bekötés* receptje (8 lépés: telepítés, a `conventions.md` két sora, az MCP-szerver és a bejelentkezés, a közös token, a `jira` olvasó és léptető példánya, az `mcp` olvasók és a review, a `confluence`, egy ciklus a bekötés után), rá mutató sorok a Confluence-forrás mintájából és a `#mcp` / `#jira` / `#confluence` szakaszból, a titkok szakaszában az Atlassian-token; a README-k Atlassian-mondata; a `troubleshooting` forrás-pont sora kiegészítve és egy új sor az MCP-bejelentkezés hiányáról; a `lightweight-flow` a léptető példány könnyített útjairól; az `ale-spec-directory-structure.md` megnevezi a magyar archívot. A 9. szakasz minden sora átnézve, mindkét nyelven megvan. Az `E10` két grep-je a teljes fán 0 találat — a pluginszám-grep három találata egy T0-tesztadat ciklusneve volt (`"Tizenkettő"`, nem pluginszám): átnevezve (`"Lezárt"`), a `cycle-open/*` esetek (33) zöldek. Az összefoglaló angolul a `meta-improve-history-hu.md` *Round summaries* szakaszában. A lista 9. szakasza a `06` nyomát `implement-log`-nak hívja; a valóságban a `check-log.md` `## Források — kódolási szabályok` alszakasza (a `P5` sora szerint). Referencia-jegyzék `--accept` (`tests/results/` legutóbbi `-dev` futás).
- 2026-12-05 — **Döntés a végrehajtás közben** (a Felhasználó, a `P11` után: *„a knowladge-base mcp lehet hogy egy külön plugin kéne legyen hogy automatikusan tudja magáról hogy hova kell bekötni”*; a javaslatra: *„most csináljuk, mehet”*): az `L35-D2` „új olvasó plugin nincs” pontja újranyitva — új gyári **`knowledge-base`** plugin (`type: mcp`) a saját szabályával, alap-bekötéssel a forrás-pontokra, a tudásbázis-olvasó, a ciklus Confluence-oldalainak olvasója és a standard szerinti review egy kódban; csomagja `P11b`, a `P12` előtt, hogy az élő próba a végleges alakot mérje.
- 2026-12-05 — `P10` kész: az új gyári `confluence` plugin 1.0.0 (`command`; `plugin.json`, `run.py`, `setup_plugin.md`): Confluence Cloud REST v2 (`/wiki/api/v2`: a tér azonosítója a cél mappából / oldalból, a létező oldal cím és tér szerint, helyben frissítés `PUT` új verzióval, különben `POST` a cél alá `parentId`-vel, az `alespec-fingerprint` oldal-tulajdonság ujjlenyomattal — változatlan tartalomnál nincs új verzió), a cél a `conventions.md` sorából, a felső szintű `docs-generated/*.md` és a kategóriánkénti `<kategória>-inventory.md` (a `TI-*.md` nem), az állandó cím `<title_prefix> — <útvonal .md nélkül>`, a saját markdown → storage átalakítás (címsor, beágyazott lista, tábla, kódmakró — a `mermaid` címmel —, idézet, belső link oldal-linkként, a fel nem tett fájlra mutató link sima szöveg az útvonallal), hiba → `SKIPPED` + `warnings` a pótló `--only` paranccsal, egy oldal hibája `warnings` sor, megállás-ágon nincs közzététel, a `check` a CI-n kívül a célt olvassa (401 / 404); alap-bekötés `after_doc_sync`. Kiderült: a lista REST v2-t ír elő, a Confluence Data Centernek nincs v2 felülete — a `deployment` csak `cloud` lehet (más értékre `FAIL_FATAL` az okkal); a cél-sor olvasója a `command`-szabály miatt az `alespec_plugin`-be került (`reference_pointer()`, `ctx.reference()`), a `doc_parsers.knowledge_base_pointer` / `confluence_publish_target` erre hív a szakasz törzsével; a telepítő és a `--list` a `prompts/plugins/*`-ból dolgozik, beégetett lista nincs. T0: új `tests/lib/t0plugins_confluence.py` (állapotot tartó hamis REST v2; `confluence/publish`, `errors`, `check`) zöld; a plugin-, tréning-, `phase-calls`, `jira`, `confluence`, `doc-parsers`, `install` esetek (82) zöldek; a referencia-jegyzék `--accept`-tel frissítve (`tests/results/20261205T171416Z-dev`); a pluginszám-grep (`tizenkét|…|12 factory`) a `docs`-ban és a README-kben 0.
- 2026-12-05 — `P9` kész: a `jira` 1.1.0 — `issues_from` (`branch` alap / `cycle-sources`), a `read` bejárása (egy kulcsnál az epic gyerekei: Cloud `/rest/api/2/search/jql`, `datacenter` `/rest/api/2/search`, ott az *Epic Link* tartalékkal; más jegynél a hivatkozottak; listánál pontosan a megadottak; `issues.json` / `issues.md` a szerepekkel), `transition_map` + `project_key` + `skip_issue_types` (a már célstátuszban álló jegy siker POST nélkül, a váltás nélküli jegy `warnings` sor, legalább egy → `PASS`, egy sem → `SKIPPED`, riport `transitions.md`), a megállás-ágon és a CI-ben a `before_validate`-en nincs váltás, a `check` a CI-n kívül a `transition_map`-es példánynál a projekt státuszait kérdezi (a hiány jegytípusonként, az elérhetőkkel az utasításban, mert a `--check` a tételeket nem írja ki; 401 → a token teendője); a `setup_plugin.md` a négy státusz táblájával és a sorrenddel, a `00` (hu, en) a kérdéssel és az újrakérdezéssel. Kiderült: a `command` plugin a keretből csak az `alespec_plugin`-t importálhatja (a betöltő elutasítja a `doc_parsers`-t) — a `cycle-sources.md` olvasója ezért az `alespec_plugin`-be költözött (`cycle_sources()`, `ctx.cycle_sources()`, csak standard könyvtár), a `doc_parsers.cycle_sources` erre hív, így egy olvasó maradt; a futtató egy pontot mappánként egyszer futtat (a `--stopped` próbája külön projektben). T0: új `tests/lib/t0plugins_jira.py` (állapotot tartó hamis Jira; `jira/read-cycle-sources`, `transition-map`, `transition-ci`, `check-statuses`, `setup-text`), a meglévő `jira/*` esetek változatlanul zöldek, a `notify-plugins/validate-selftest` a verziót a `plugin.json`-ból veszi; a plugin-, tréning-, `phase-calls`, `jira`, `doc-parsers` esetek (74) zöldek; a referencia-jegyzék `--accept`-tel frissítve (`tests/results/20261205T170303Z-dev`). A doksi a tokenváltozók nevét a `<PÉLDÁNY>_<NN>_<NÉV>` szabály szerint írja (`JIRA_MOVE_05_TOKEN`), nem a lista példája szerint (`JIRA_05_TOKEN`).
- 2026-12-05 — `P8` kész: az `mcp` 1.1.0 — `tools: [...]` (a `tool` az egyeszközös rövid alak, mindkettőnél a `tools` érvényes), `max_calls` (alap 10, az újrapróbálás is hívás, a nyers válaszok `mcp-reply-<n>.md`, a határ `warnings` sor), a beállítást a modell ellenőrzi az `mcp.md` 4. lépése és a `check` szerint (`Q18`); a `plugin.json` 1.1.0, ASCII `description`; a három gyári minta (`prompts/plugins/mcp/examples/`: `knowledge-base-reader.md`, `confluence-reader.md`, `standard-review.md` — `on_fatal: ask`, `skip_in_ci: true`), a `setup_plugin.md` ezekkel indul, a pont-ajánlása az öt forrás-ponttal. T0: a `factory-plugins/shape-and-text` a `tools`-t, a `max_calls`-t, a modell ellenőrzési szabályát, az 1.1.0-t és a mintákat méri; a `mcp-agent-call` egy `tools`-os példánnyal is `exit 3`; a plugin-, tréning- és `phase-calls` esetek (59) zöldek; a referencia-jegyzék `--level 0 --accept`-tel frissítve (144 kombináció — az `mcp` fájljai és a minták települnek: a telepítő a plugin-mappát rekurzívan másolja), `tests/results/20261205T164643Z-dev`. Kiderült: a 1.0.0 nyers válasza `mcp-reply.md` volt — az `mcp.md` kimondja, hogy egy régi feladatfájl ilyen neve az új számozást jelenti; a `platform-integration.md` `:73` az Antigravity alszakaszában áll, ezért az Atlassian MCP beállítása új szakaszba került (`#mcp-servers`), a `:73` rá mutat; a Confluence-forrás receptje a gyári mintával egy példányt ajánl több ponton. Az *Atlassian-bekötés* recept és rá a mutató a `P10`/`P11`-é.
- 2026-12-05 — `P7` kész: a `conventions.md` két új sora (`## Projekt referenciák`: *Céges tudásbázis* / *Company knowledge base*, *Generált dokumentumok a Confluence-ben* / *Generated docs in Confluence*) a sablonban (`lang/{hu,en}/00-project-setup.md`) és a `00` referencia-interjújában (hu, en); a `doc_parsers` két olvasója (`knowledge_base_pointer`, `confluence_publish_target`, az `lld_pointer` mintájára; a mutató az érték első szava, `nincs` / `undecided` / `—` / helyőrző → None). **Mérve:** a `conventions-check` formátum-ellenőrzését nem érinti — a két sor választható (csak a forrás-pontok, a review és a `confluence` plugin kéri), a `CONVENTIONS_FORMAT` marad. Próbák: T0 `doc-parsers/reference-pointers` zöld (az olvasó a szakaszcímet a telepített nyelven keresi — a forrásfa magyar —, az angol címkéket ezért a magyar cím alatt méri), a `main-ahead`, `conventions-check` és `project-setup` esetek zöldek; a nyelvi paritás, a doksi-fa, a termék szövege, az állapot-tábla zöld; a 9. szakasz P7-sorai (`conventions.md`, `existing-project.md`, `upgrade.md`; a `living-docs.md` sora a közzététellel együtt a P10-ben).
- 2026-12-05 — `P6` kész: a `cycle-sources.md` sablonja (`lang/{hu,en}/01-add-cycles.md#cycle-sources-sablon`, a *Jira-jegyek* és a *Confluence-oldalak* tábla) és olvasója (`doc_parsers.cycle_sources`: mindkét nyelvű fejléc, a szerep nyelvfüggetlen kulccsal — `main` / `child` / `linked` / `given`); az `01` új szakasza (*A ciklus bemenete és forrásai*, hu, en): ha a `cycle_open_sources`-re példány van kötve (`plugin_loader.py list --json`), a Jira-bemenet kérdése (csak `jira` példánynál; a `<jira>` ágnév-sablonnál ugyanaz a kérdés adja a `--jira`-t), a Confluence-oldalak, a fájl, a pont hívása, a `gyerek` / `hivatkozott` sorok az `issues.json`-ból, a roadmap-blokk Források mezője — az A, a B és a C módból hivatkozva, az `add-cycle-before-current` 6. lépésében is (csak teljes flow-nál); a `02` a megadott Confluence-oldalakat a `spec_sources` előtt a táblába fűzi; a `06` `implement_sources` hívása. **Pótlás a listához:** a `phase-commit.py` `01` / `01-repair` szabálya ma nem vitte volna a `cycle-sources.md`-t — bővítve (csak ha a fájl áll). Próbák: T0 `doc-parsers/cycle-sources` zöld, a `plugin-run/phase-calls` most zöld (a P5 óta várt), a `catalog-and-tree` és a `phase-commit` esetek zöldek (37/37); a nyelvi paritás, a doksi-fa, a termék szövege, az állapot-tábla zöld; a 9. szakasz P6-sorai (`plugins.md` forrás-pontok, `skills-and-agents`, `cycle-artifacts`, `full-flow`, `routes`, `process-diagram`, `existing-project`, `lightweight-flow`) mindkét nyelven, a könyvtár-leírás és a meta-prompt sorai.
- 2026-12-05 — `P5` kész: 38 pont (`cycle_open_sources` az `after_cycle_open` előtt, `implement_sources` a `before_implement` után; mindkettő a `SOURCE_POINTS`-ban); az `on_fatal` keret-mező (`stop` | `ask`, csak a `validate_scan`-en, máshol figyelmeztetés), `ask` mellett a `FAIL_FATAL` `exit 2` `fatal-ask:` sorokkal, az újrapróbálás `--only`-val a többi eredményt megtartja, a `--accept-skip <példány> --reason` `SKIPPED` + `user_decision` + `⚠`; a válasz nem kötelező `warnings` mezője (séma, `check_result`, `alespec_plugin` maszkolva, a futtató `⚠ <példány>: <szöveg>` sora minden státusznál, a summary-ban); a modellel futó példány `skip_in_ci`-je a CI-ben modellhívás nélkül `SKIPPED`; az `mcp` / `agent` `skip_in_ci: false` alapértéke, az `agent` 1.1.0; az `SRC1` a roadmap-blokk `**Források — a ciklus bemenete:**` mezőjén (`analyze-gate-check`, `--temp-only` és teljes) és a `07` kapujában. **Eltérés a listától:** `implement-log` nevű napló nincs — a `06` naplója a `test-report/implement/check-log.md`, az `implement_sources` nyoma ennek `## Források — kódolási szabályok` alszakasza (`validate-gate-check.py` `check_implement_sources`); az `upgrade.md` sorában `install-plugin --force` helyett `./install-plugin.sh agent --path <projekt>` (a kapcsoló nem létezik, mérve); a `training-validate-loop` a `fatal-ask:` után `--after-scan`-nel folytat. Próbák: 7 új T0-eset zöld (`source-point-new-anchors`, `warnings`, `on-fatal-ask`, `skip-in-ci-model`, `training-round/user-decision-skip`, `src1-roadmap`, `src1-implement-sources`), a plugin-, kapu- és gyakorló-T0 104 esetéből 103 zöld; a `plugin-run/phase-calls` a P6-ig piros (az `01` és a `06` hívását a lista a P6-ba teszi); a nyelvi paritás (default, `--strict`), a doksi-fa, a termék szövege, az állapot-tábla zöld; a pontszám-grep 0.
- 2026-12-05 — `P4` kész: a meta-prompt szabály-szakaszai (`How the workflow is built`, `The prompt files` a scripts- és a közös-blokk táblával, `Design principles that apply in every prompt`, `Your task`), a `framework-development.md` és az `improvements/README.md` angolul (a fordítás nyolc párhuzamos részben, közös szójegyzékkel); a prompt-, a scripts- és a közös-blokk tábla körönkénti megjegyzései nélkül (`grep -cE "\blist[0-9.]+:"` 0), a mai viselkedés tényei megtartva. A történet az új `improvements/meta-improve-history-hu.md`-ben: az angol „Round summaries” szakasz (innentől az új kör-összefoglalók helye), „A promptok aktuális állapota” változatlanul, és a régi „A prompt fájlok” szakasz a megjegyzésekkel. A régi állapot-szakasz két szabályként élő bekezdése (a fájlok helye, a két olvasnivaló) a meta-promptban maradt, új `Before you change anything` szakaszként. Az `ale-spec-directory-structure.md` `improvements/` sora (angol eszköztár, nyolc skill, kétnyelvű kapu, az archív). Az `E4` zöld: nincs állapot-szakasz, a táblákban 0 körjelölő, a skillek szakasz-hivatkozásai élnek (a „bug reports” bekezdés neve a meta-promptban „defect report from a project” — a két skill hozzáigazítva). A fordításkor talált, nem javított ellentmondás (8.2): a scripts-tábla `ci-run-review-merge.sh` sora egyszerre mondja, hogy „`CE8` a szolgáltató dönt” és hogy „nincs `CE8`”, és hogy a `CE11` a `09b` négy, illetve első három lépését kettőzi — a magyar forrásban is így áll; egy későbbi kör dolga.
- 2026-12-05 — `P3` kész: a 8 `asdev` skill, az `asdev-common.md`, az `improvement-validator` és az `asdev-create-plugin` sablonjának maradék magyar szövege (`templates/t0_cases.py`) angolul; az `asdev-common.md` 2. pontja a munkanyelv szabálya (a Felhasználó nyelve; a kör fájljai a kör nyelvén, amelyet az első fejlécsor mezőneve rögzít), a 4. pontja a két szókészlet táblája (`Q15`); a validátor a kör nyelvén ír (`fixable` / `javítható`). Az `E3` mérése (kódblokkon és `` ` ``-idézeten kívül `[áéíóöőúüű]`) 0 találat. A `L35-D5` szerint az `asdev-create-plugin` pont-ajánlása már az új forrás-pontokkal és az `mcp` mintáival (a `P5`/`P8` hozza őket). Kiderült: a skillek a meta-prompt új, angol szakaszcímeire hivatkoznak (`Your task`, `Design principles`, „GitHub release”) — a `P4` ezeket a neveket adja; a kör-összefoglaló helye ezután a magyar archív angol „Round summaries” szakasza (a meta-promptban az `E4` szerint nincs történeti szakasz).
- 2026-12-05 — `P2` kész: a kapu (`improvement-gate.py`) és az állapot-tábla (`improvement-status.py`) mindkét nyelvű fejléc-mezőt (`Állapot:`/`Status:`, `Forrás:`/`Source:`), státuszt (`STATUS_PAIRS`, `Vázlat`/`Draft`), szakaszcímet (`Napló`/`Log`, `Kérdések`/`Questions`, `Specifikáció`/`Specification`, `Végrehajtás`/`Execution`) és validáló commit-tárgyat (`— validálva`/`— validated`) olvas; a tábla feliratai angolok, a magyar státusz az angol párjával (a 59 sor tartalma a leképezés után azonos, mérve). Kiderült: a nyitott kérdés szava csak a kör nyelvén kereshető — a `list35` `Q15` sora idézi az `` `open` `` szót —, ezért magyar listán a „nyitva”, angolon a `| open |` cella vagy a sor végi `open` számít (`lang_of`). A T0 `improvement-gate/bilingual` zöld; a `tests/lib/plan.py` mérve nem változik.
- 2026-12-05 — `P1` kész: a `next-number` a helyi és távoli ágak nevét és az ágakon álló listákat is számolja (`numbers`); a T0 `improvement-gate/next-number-branches` zöld (ágon álló `list99` → `100`, `--under 99` → `99.1`, távoli `feature/improve-list120` → `121`); a valódi repón ma `36` (a `list35` ága).
- 2026-12-05 — validálás, 3. (utolsó) kör: 7 lelet — 6 javítható, átvezetve (az `mcp.md` / `setup_plugin.md` minden
  egy-eszközös helye, a doksi `mcp`-sorai, a `Q16` kimaradt helyei, az `E8b` vegyes eredménye, az `agent` 1.1.0, egy
  hivatkozás); 1 döntés: `Q18` (a modell ellenőrzi az `mcp` beállítását). Negyedik kör nincs (a Felhasználó döntése).
  Összesen 39 lelet (23 + 9 + 7), ebből 33 javítva, 6 kérdésből döntés (`Q13`–`Q18`). → `Végrehajtásra kész`.
- 2026-12-05 — validálás, 1. kör (`improve-list35-validation.md`): 23 lelet — 20 javítható, átvezetve (köztük: a
  `-tasks.md` C2 szakasza a próbákkal; a léptetés megállás-ága és a quick-flow; az `on_fatal` helye és a
  `--accept-skip`; a modellel futó példány `skip_in_ci`-je; az `SRC1` mérő scriptjei; a kimaradt fájlok; a Jira
  `/search/jql` és a Confluence REST v2; a `project_key`; a pluginszám a doksiban; az `E3`/`E4`/`E5`/`E10` mércéje);
  3 döntés: `Q13` (a léptetés CI-szabálya a pluginban), `Q14` (új `warnings` mező), `Q15` (az angol szókészlet).
- 2026-12-05 — validálás, 2. kör: 9 lelet — 7 javítható, átvezetve (a `warnings` kimaradt fájljai és próbái, a
  léptetés vegyes eredménye, a `testmo`-hivatkozás, a `training-round.py` mérésként, a `plan.py` és a `6.1 Testing` /
  `Draft`, hiányzó doksi-sorok, a `-tasks.md` régi fájlneve); 2 döntés: `Q16` (a token központi CI mellett mindig a
  titok-tárban, a `check` a CI-ben nem hívja a Jirát), `Q17` (`mcp` 1.1.0, több hívás `max_calls`-ig).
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

1. A csomagok az 5. szakasz sorrendjében (`P1` → `P17`), csomagonként egy commit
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
| `docs/{hu,en}/plugins.md` | `:179` *A bemenet és a válasz* (a mezők `:212-222`) | az új, nem kötelező `warnings` mező: mikor, hogyan jelenik meg (`⚠` sor a záró üzenetben) | `L35-D12` |
| `docs/{hu,en}/plugins.md` | `:5` *mind a tizenkettő* / *all twelve*; a `:348` config-mezők bekezdése | tizenhárom; a keret mezői közé az `on_fatal` (`stop` / `ask`, csak a `validate_scan`-en) | `L35-D2`, `L35-D13` |
| `docs/{hu,en}/plugins.md` | `:117` a forrás-pontok | az `01` és a `06` forrás-pontja; a `cycle-sources.md` mint a forrás bemenete | `L35-D5`, `L35-D10` |
| `docs/{hu,en}/plugins.md` | `:94`, `:169` a `validate_scan` következménye | az `on_fatal: ask` (a három választás, a Felhasználó döntésével `SKIPPED`, a `⚠`); `:175` a DoD mondata ezzel | `L35-D13` |
| `docs/{hu,en}/plugins.md` | `#jira` | 1.1.0: `issues_from`, a `read` bejárása (`issues.json` / `issues.md`), `transition_map`, `project_key`, `skip_issue_types`, a `check` Jira-hívása (státuszok jegytípusonként), a kimaradt jegyek `⚠` sora, a CI-szabály (a `before_validate`-en nincs váltás, az `after_create_pr`-en van) és oka | `L35-D6`, `L35-D7`, `L35-D12` |
| `docs/{hu,en}/plugins.md` | `:871` *Minta: Confluence-forrás a spec- és a terv-íráshoz* | az `mcp` 1.1.0-ra és az új gyári mintákra igazítva (`tools`, `max_calls`, a cím a `conventions.md`-ből, a `cycle-sources.md`), az *Atlassian-bekötés* receptre mutatva | `L35-D2`, `L35-D10` |
| `docs/{hu,en}/plugins.md` | `:128` *A pontok a központi CI-ben*, `:137` az előellenőrzés | a modellel futó példány `skip_in_ci`-je (modellhívás nélkül `SKIPPED`); a `jira` léptető példány CI-szabálya; az előellenőrzés miatt a token központi CI mellett mindig kell, a `check` a CI-ben nem hívja a Jirát | `L35-D7`, `L35-D13` |
| `docs/{hu,en}/plugins.md` | `:892` `#agent` | a `skip_in_ci` beállítás; 1.1.0 | `L35-D13` |
| `docs/{hu,en}/plugins.md` | `:16` a típusok táblája, `:432` a választó, `:452` a gyári pluginok táblája | az `mcp` egy vagy több eszközt hív, legfeljebb `max_calls`-szor | `L35-D2` |
| `docs/{hu,en}/plugins.md` | `#mcp` | 1.1.0: `tools`, `max_calls`; a gyári minták (tudásbázis- és Confluence-olvasó, review `on_fatal: ask` + `skip_in_ci`) | `L35-D2`, `L35-D13` |
| `docs/{hu,en}/plugins.md` | új szakasz `#confluence`; a gyári pluginok táblája | a `confluence` plugin (cél a `conventions.md`-ből, mi kerül fel, helyben frissítés, ujjlenyomat, átalakítás, hiba → `SKIPPED` + `--only`, a token) | `L35-D8`, `L35-D9` |
| `docs/{hu,en}/plugins.md` | új recept: *Atlassian-bekötés* | a teljes bekötés lépésenként: `conventions.md` két sora, az Atlassian MCP-szerver és a bejelentkezés, a token a `local.env`-ben, a `jira` `read` (`cycle_open_sources`, `spec_sources`) és léptető példány (a négy státusz kérdése), az `mcp` olvasók (forrás-pontok) és a review (`validate_scan`), a `confluence` (`after_doc_sync`) | `L35-D2`–`L35-D13` |
| `docs/{hu,en}/plugins.md` | a titkok bekezdése (`local.env`) | a két REST-plugin közös Atlassian-tokenje, példányonként saját változónévvel; az MCP-hez nincs token | `L35-D2` |
| `README.md`, `README-HU.md` | `:318` a Pluginok sor: *all 35 anchors* / *mind a 35 pont* (**ma is elavult**: a valódi szám 36); *the twelve factory plugins* / *a tizenkét gyári plugin* | 38; tizenhárom | `L35-D5`, `L35-D2` |
| `README.md`, `README-HU.md` | `:174` (hu) az értesítés sora (`webhook`, `jira`, `command`); a gyári pluginok felsorolása (`testmo`-s sor) | egy mondat az Atlassian-bekötésről (céges tudásbázis és projekt-dokumentáció Confluence-ből, Jira mint a ciklus bemenete és a jegyek léptetése, a generált dokumentumok Confluence-be); a `confluence` a felsorolásban | `L35-D2` |
| `README.md`, `README-HU.md` | `:168` *50 Python files are installed*; *the other factory plugins of the twelve* / *a tizenkét gyári plugin többi tagja* | mérve (2026-12-05): a Python-fájlok száma nem változik (az alaptelepítés plugin-kódja a `sonar-local`, az `mcp` és az `agent`; a `confluence` és a `jira` az `install-plugin`-nel települ; új önálló script nincs); tizenkét → tizenhárom | `L35-D2` |
| `docs/{hu,en}/README.md` | `:29` a Pluginok sor (*mind a 36 pont*, *a tizenkét gyári plugin*); a gyári pluginok felsorolása | 38; tizenhárom; a `confluence` | `L35-D5`, `L35-D2` |
| `docs/{hu,en}/installation.md` | `:155` az `install-plugin` bekezdése (*A 12 gyári plugin: …*, a pontszám, `local.env`) | 13 gyári plugin, a `confluence` a felsorolásban; 38 pont; az Atlassian-token helye | `L35-D2`, `L35-D5` |
| `docs/{hu,en}/full-flow.md` | `:175` a pontok (36); az `01`, `02`, `06`, `07`, `08`, `09a` lépései (a `spec_sources` és az `after_doc_sync` sorai) | 38; az `01` Jira-bemenete és a `cycle-sources.md`, a `cycle_open_sources`; a `02` megadott Confluence-oldalai; a `06` `implement_sources`-e; a `07` review-ja és az `on_fatal: ask`; a `08` közzététele; a léptetés a négy ponton | `L35-D5`–`L35-D10`, `L35-D13` |
| `docs/{hu,en}/skills-and-agents.md` | `:12` `as-add-cycles` (bemenet: *HLD/LLD vagy leírás*); `as-write-spec`, `as-implement`, `as-doc-sync` sorai | a bemenetben a Jira-kulcs / kulcslista és a Confluence-oldalak, a kimenetben a `cycle-sources.md`; a forrás-pontok; a közzététel | `L35-D5`, `L35-D6`, `L35-D9`, `L35-D10` |
| `docs/{hu,en}/cycle-artifacts.md` | a ciklus mappájának táblája; a forrás-pontok mappái | a `cycle-sources.md` sora; a `plugins/cycle_open_sources/`, `plugins/implement_sources/` | `L35-D5`, `L35-D10` |
| `docs/{hu,en}/quality-gates.md` | `:236` *A forrás-pontok a dokumentumban (`analyze-gate-check.py`)* | az `01` roadmap-blokkjának *Források* sora (`analyze-gate-check.py`) és a `06` forrás-nyoma az `implement-log`-ban (`validate-gate-check.py`) | `L35-D5` |
| `docs/{hu,en}/self-healing-loops.md` | `:136` a `validate_scan` sora | az `on_fatal: ask`: a hurok nem javít, a Felhasználó dönt (újrapróbálás / folytatás review nélkül / megállás) | `L35-D13` |
| `docs/{hu,en}/troubleshooting.md` | a forrás-pont és a Jira sorai (`:66` ágnév-sablon); `:36` az előellenőrzés sora (tipikus ok: a léptető `jira` példány tokenje); `:109` a szójegyzék `SRC1` sora | a `:109` sorban a kapuk köre (a roadmap-blokk, a `06`); új sorok: a léptetés kimaradt jegyei (`⚠`) és teendője; a `check` státusz-hibája (a hiányzó és az elérhető státuszok); a Confluence kiesése fázisonként (a kérdés, az `on_fatal: ask`); a közzététel pótlása `--only`-val; az MCP-bejelentkezés hiánya | `L35-D7`, `L35-D9`, `L35-D12`, `L35-D13` |
| `docs/{hu,en}/conventions.md` | a `Project references` (`LLD` sorai) | a két új sor (céges tudásbázis, Confluence-közzétételi cél); a mutató lehet Confluence-URL, az olvasása `mcp`-példánnyal. A `:27`, `:39`, `:42` (ágnév, `<jira>`) mérve: nem változik | `L35-D4`, `L35-D8` |
| `docs/{hu,en}/living-docs.md` | a `docs-generated/` és a `Project references` | a Confluence-közzététel (mi, mikor, helyben frissítés, a forrás továbbra is a repó); a két új sor | `L35-D8`, `L35-D9` |
| `docs/{hu,en}/concepts.md` | `:38` *Nem jegykezelő* | marad a mondat lényege (a keret nem jegykezelő), kiegészítve: a ciklus bemenete lehet Jira-jegy / epic, a jegyek a ciklus pontjain léptethetők (`jira` plugin) | `L35-D6`, `L35-D7` |
| `docs/{hu,en}/alespec-sdlc.md` | `:304` *A Jira és a jegykezelés* (három érintkezési pont) | a negyedik és ötödik: a Jira mint a ciklus bemenete (`cycle-sources.md`) és a léptetés a négy ponton; egy bekezdés a Confluence-ről (tudásbázis, közzététel) | `L35-D6`, `L35-D7`, `L35-D9` |
| `docs/{hu,en}/existing-project.md` | `:14` az ágnév `<jira>` helyőrzője | `<jira>` = a fő kulcs; a meglévő projekt `conventions.md`-je a két új sorral (`/as-project-setup references`) | `L35-D4`, `L35-D6`, `L35-D8` |
| `docs/{hu,en}/lightweight-flow.md` | `:166` *A plugin-pontok a könnyített utakon* | egy mondat: a gyors út nem kap forrás-pontot és `cycle-sources.md`-t; a négy léptető pont közül csak a `before_validate` fut rajta, és a `cycle-sources.md` hiányában `SKIPPED`; az apró úton egyik sem; a `validate_scan` `on_fatal: ask`-ja a gyors út validálásában is kérdez | `L35-D5`, `L35-D7`, `L35-D13` |
| `docs/{hu,en}/centralized-ci.md` | `:382` a CI-ben futó pontok; `:684` a titkok táblája; `:695` az előellenőrzés bekezdése; `:1153` a `CE-PRE` sor (a léptető `jira` példánynál a teendő nem `skip_in_ci`, hanem a token a titok-tárba, `Q16`) | a léptető példány CI-szabálya (a `before_validate`-en nincs váltás, a CI-ben nyitott PR-nél az `after_create_pr` léptet) és a review-példány `skip_in_ci`-je, okkal; a táblában az Atlassian-token sora (a `jira` léptető példányhoz; központi CI mellett mindig kell, mert az előellenőrzés a `before_validate` példányát is nézi) | `L35-D7`, `L35-D13` |
| `docs/{hu,en}/centralized-ci.md`, `docs/{hu,en}/installation.md` | a két üzemmód leírása (`:20-30`); a ciklusvég üzemmódja és a CI-ágens (`:55`, `:68-80`) | a szabály alapú változat bekezdése; a `--ci-agent` sorában a `none` | `L35-D14` |
| `docs/{hu,en}/upgrade.md` | a frissítés lépései | a két új `conventions.md` sor (`/as-project-setup references`); a `jira` 1.1.0, az `mcp` 1.1.0 és az `agent` 1.1.0 (`install-plugin --force`, a meglévő példány a mai módon fut: `issues_from: branch`, egy `tool`); központi CI mellett az Atlassian-token a titok-tárba; 38 pont | `L35-D4`, `L35-D5`, `L35-D8`, `L35-D9` |
| `docs/{hu,en}/process-diagram.md` | `:27` *User Input: HLD/LLD vagy leírás*; `:188` a plugin-pontok bekezdése | a bemenetben a Jira és a Confluence; a forrás-pontok (az `01`, `02`, `03`, `06` vázlata előtt) egy mondatban | `L35-D5`, `L35-D6` |
| `docs/{hu,en}/platform-integration.md` | `:73` az MCP öröklése | az Atlassian MCP-szerver platformonkénti beállítása (Claude Code: `.mcp.json`; a többi platform a saját MCP-beállításával) és a bejelentkezés; a forrás-pontok és a review modellel futnak | `L35-D2` |
| `docs/{hu,en}/routes.md` | `:40-50` a bemenetek hídja az `01` felé | a Jira-kulcs / kulcslista és a Confluence-oldalak mint az `01` bemenete (`cycle-sources.md`) | `L35-D6`, `L35-D10` |
| `prompts/lang/{hu,en}/plugins-readme.md` | a telepített plugin-leírás (a `validate_scan`, az MCP); `:25` a config mezői | a `confluence`, a `jira` 1.1.0 és az `mcp` minták egy-egy sora; 38 pont, ha említi; `:25` egy félmondat az `on_fatal`-ról | `L35-D2`, `L35-D5`, `L35-D13` |
| `ale-spec-directory-structure.md` | `prompts/plugins/`, a ciklus mappája, `improvements/`, a pontszám | `confluence/`, `mcp/examples/`, az `mcp/` leírása (`:245`: egy vagy több eszköz), a `cycle-sources.md`, a magyar archív (`improvements/meta-improve-history-hu.md`), 38 pont | `L35-D2`, `L35-D3`, `L35-D5`, `L35-D10` |
| `improvements/README.md`, `improvements/framework-development.md` | egész | angolul; a munkanyelv szabálya; a kétnyelvű kapu (a fejléc-mezők és commit-tárgyak két alakja) | `L35-D3` |
| `improvements/meta-improve-prompts.md` | a szabály-szakaszok, a prompt-tábla, „A promptok aktuális állapota” | angolul; a történet az archívba; a kör összefoglalója angolul | `L35-D3` |
| `docs/{hu,en}/plugins.md`, `conventions.md`, `quick-start.md`, `troubleshooting.md`, `skills-and-agents.md`, `upgrade.md`, `installation.md`, `full-flow.md`, `README.md`; a gyökér `README.md`, `README-HU.md`, `ale-spec-directory-structure.md` | a pontszám (38); a `00` leírása; a belépő vizsgálatai; a `design-input` pontjai | 39 pont, a `project_setup_sources` sora a pont-ábrán, a pont-referenciában, a következmény- és a mappa-táblában; az „Üres projektben előbb a pluginok” bekezdés és a recept megjegyzése; a `Setup state: plugins-only` a `conventions.md`-ben; a gyors kezdés első kérdése; új hibaelhárítási sor; a belépő 0. lépése | `L35-D15` |
| `docs/{hu,en}/quick-start.md`, `model-selection.md` | `:74` a ciklus mappája; `:29` a `validate_scan` ágense | mérve: nem érintett (a `cycle-sources.md` csak Jira-forrásnál keletkezik; az ágens-modell nem változik) | — |
| `docs/{hu,en}/plugins.md`, `centralized-ci.md`, `installation.md`, `troubleshooting.md`; `prompts/lang/{hu,en}/secrets-readme.md` | „A titkok” (a név), a pluginok titok-sorai és példanevei, a recept 4. lépése | `<AZONOSÍTÓ>_<NÉV>`, az azonosító-kérdés, sorszám nélküli példanevek (`ATLASSIAN_TOKEN`, `SONAR_REMOTE_TOKEN`) | `L35-D16` |
| a többi `docs/{hu,en}` oldal | — | mérve: a fogalmak egyike sem fordul elő bennük — nem érintett | — |

**A végrehajtás ellenőrzése (`E10`):** a csomagok után újra a fenti `grep`, és mindkét nyelven, a `docs`, `README*.md`,
`prompts`, `tests/lib`, `improvements/improvement-prompts` fán: a pontszám-grep (`36 (pont|anchor|point)|all 36|mind a
36|35 pont|all 35|mind a 35`) és a pluginszám-grep (`tizenkét|tizenkettő|twelve|12 gyári|12 factory`) 0 találat; minden fenti sor a változással; a nyelvi paritás (default és `--strict`) és a doksi-fa zöld.
