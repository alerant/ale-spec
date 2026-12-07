<!--
  A `00-project-setup` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/00-project-setup.md#<horgony>`.
  A blokkok SZÓ SZERINT kerültek ide — ne fogalmazd át, ne egységesítsd.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók. Azért
  HTML-komment és nem `##` címsor a határoló, mert a sablonok maguk is tele
  vannak `##` címsorral (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:conventions-sablon -->

# Projekt konvenciók

**Konvenciók formátuma:** 9

_A fenti sor gépi jelölő: a keret ebből ismeri fel, hogy ez a fájl a mai formátumban áll. Ne írd át kézzel; egy régebbi formátumot a `/as-project-setup frissítés` vezet át. A nem-mag mezők értéke lehet `undecided` (angol literál, fordítás nélkül): még nincs eldöntve — a fázis, amelynek a mező kell, megáll rajta, és a pótlás parancsát adja (`/as-project-setup <szakasz>`)._

## Projekt áttekintés

_A projekt célja egy-két mondatban. Mi a rendszer feladata?_

## Tech stack

- **Nyelv:**
- **Runtime:**
- **Framework:**
- **Csomagkezelő:**
- **Build eszköz:**
- **Konténerizáció:**

## Projekt referenciák

A fejlesztés és a doc-sync (08) során az alábbi globális tervezési, API és külső referencia-dokumentumok az irányadóak. Az ágens köteles ezeket figyelembe venni a ciklusok tervezésekor és a generált dokumentáció drift-összevetésekor:

- **HLD (High Level Design):** _(pl. docs/design/hld.md vagy hagyd üresen)_
- **LLD (Low Level Design):** _(**kötelező** — az `/as-add-cycles` ebből tervezi a ciklusokat, nélküle nem indul; pl. docs/design/lld.md, vagy egy Confluence-oldal URL-je — azt a `confluence-docbridge` `design-input` példánya olvassa élőben)_
- **API Specifikáció / API-leírók:** _(pl. docs/api/openapi.yaml vagy hagyd üresen; ha ki van töltve, a 08-doc-sync DS22 Réteg 2 ellenőrzése összeveti vele a generált interfész/endpoint-leltárt)_
- **API design guideline / API-szabályzat (BD9):** _(pl. docs/api/guidelines.md vagy URL, vagy hagyd üresen — REST konvenciók, verziózás, hibaformátum, elnevezés. A 02–03 fázis ebből dolgozik. **Nagy dokumentum esetén** ne a teljes szöveg kerüljön ide: pointer + az `as-researcher`-rel készített tömör szabály-checklist — BD10.)_
- **Adatbázis Séma:** _(pl. docs/db/schema.sql vagy hagyd üresen)_
- **Külső / üzleti referencia-doksik:** _(pl. docs/poc.md, vendor dokumentáció, üzleti folyamatleírások vagy hagyd üresen)_
- **Céges tudásbázis:** _(a tudásbázis URL-je — Confluence-tér vagy -oldal, wiki, SharePoint-webhely, … —, egy mondattal, mire való — kódolási, komment- és API-standardok, tervezési szabályok; a `knowledge-base` plugin (a forrás-pontok és a standard szerinti review) innen olvas; vagy `nincs — <indok>`)_
- **Generált dokumentumok a Confluence-ben:** _(a projekt Confluence-mappájának (vagy szülőoldalának) URL-je, egy mondattal — a `confluence-docbridge` plugin `doc-sync` példánya e mappa alatt tartja a saját, ciklustól független mappáiban a `docs-generated/` fő dokumentumait (és ha kéred, a leltár-összesítőket); vagy `nincs — <indok>`)_
- **Branching-szabályzat (BD8/BD10, ha nagy dokumentum):** _(pointer + kivonat; a kis branching-szabály inkább szó szerint a `## Git és branching konvenciók`-ba)_

## Projekt struktúra

_A gyökér szintű mappák és szerepük. Például:_

- `src/` — fő alkalmazás forráskód
- `apps/` — önálló alkomponensek
- `test/` — tesztek (lásd részletesen lentebb)
- `docs/` — dokumentáció, OpenAPI leírók
- `specs/` — fejlesztési ciklus specifikációk

## Architektúra

_A projekt előírt architektúrája: a rétegek (komponensek) és a köztük megengedett hívási irány, a feldolgozási modell és a tiltásai. A ciklus terve ehhez méri, hol helyezkedik el a ciklus (`### Architektúra a ciklusban`, és rétegtábla mellett minden tervezett módosítás `Réteg:` mezője), a kapu a `Réteg:` értékét a lenti táblából ellenőrzi, az elemzés és a kódreview pedig a tervet és a kódot ehhez méri. Ha a projekt nem ír elő architektúrát, a szakasz egyetlen sora: `nincs előírás`; ha még nincs eldöntve: `undecided`._

| Réteg | Mit tartalmaz | Kit hívhat |
|---|---|---|
| _(pl. `api`)_ | _(pl. HTTP végpontok, kérés-validálás)_ | _(pl. `service`)_ |

**Feldolgozási modell és tiltások:** _(pl. „nem-blokkoló feldolgozás; blokkoló hívás tilos; a korrelációs azonosító a hívási kontextusban halad” — vagy `nincs előírás`)_

**Tesztelési következmény:** _(ha a modellből következik — pl. „az aszinkron láncot a lépéseit kivárva, időkorláttal kell tesztelni” — vagy `—`)_

## Fejlesztési módszertan

Spec-driven development. A fejlesztés ciklusokra van bontva. A workflow két egyszeri setup lépésből és egy 8 lépéses per-ciklus loop-ból áll:

**Setup (egyszer):**
- `00` — projekt-beállítás
- `01` — ciklusok kezelése (`specs/roadmap.md`)

**Per-ciklus loop:**
- `02` — spec (`specs/cycle-NN-<cycle-name>/spec.md`)
- `03` — plan (`specs/cycle-NN-<cycle-name>/plan.md`)
- `04` — tasks (`specs/cycle-NN-<cycle-name>/tasks.md`)
- `05` — analyze (kereszt-fázisos konzisztencia ellenőrzés)
- `06` — implement (kód + `tasks.md` frissítése)
- `07` — validate (tesztek futtatása és DoD ellenőrzés)
- `08` — doc-sync (`docs-generated/` frissítése és konzisztencia-kapu)
- `09` — review & merge (a `## Review and merge` szekció szerint: `09` egyetlen lépésben — vagy `09a` create-pr → `09b` merge, PR feladása esetén)

Minden ciklus mappája: `specs/cycle-NN-<cycle-name>/`

## Git és branching konvenciók

- **Verziókezelő:** _(git | „NINCS verziókezelő (se GIT, se más), és nem is lesz." — BD11)_ — ha a „NINCS" flag van beírva, a 00/01 és a 02–09 fázisok **minden git-lépést kihagynak** (nincs branch, figyelmeztetés, commit).
- **Fő branch:** `main` — a ciklus-branch-ek leágazási bázisa (BD2). _(Projekt eltérhet, pl. `master`; a branch-logika ezt a mezőt olvassa.)_
- **Cycle branch:** minden fejlesztési ciklus **saját branch-en** él, `main`-ről ágazva (BD1–BD2). A branch a `specs/`, `docs/` és `src/` változásokat egyaránt tartalmazza.
- **Branch nyitás:** a **ciklusok kezelése fázisban (01)** jön létre, a ciklus legelején (nem a 02/06-ban); a 00 projekt-beállítás soha nem a fő ágon fut: egy futó ciklus ágán a ciklus része, különben a saját `feature/project-setup` ágán (foglalt névnél `-2`, `-3` …), és PR-es projektben az `/as-create-pr` nyit rá PR-t (BD12).
- **Branch-elnevezési stratégia (BD8):** `feature/cycle-NN-<name>` _(sablon, helyőrzőkkel: `cycle-NN` — a ciklus azonosítója, `<name>` — a ciklus neve, `<jira>` — a jegyszám, ha a szervezet kéri, pl. `feature/<jira>-cycle-NN-<name>`; a ciklus nyitásakor a keret helyettesíti be, és ha `<jira>` áll benne, elkéri a jegyszámot; az apró út (`/as-small-change`) ágánál a `cycle-NN-<name>` helyére `small-change-<slug>` kerül)_ — a **mappanév** ettől függetlenül mindig prefix nélkül, tisztán `cycle-NN-<name>` (BD3).
- **Merge / visszaintegrálás:** a `## Merge stratégia` szekció szerint (PR vagy közvetlen merge; ha nincs döntés/remote, default a közvetlen merge — BQ7), a 09 sikeres lefutása után; ugyanez a szekció adja a 00 beállító ága visszaintegrálását is (BD7/BD15).
- **Commit granularitás:** taskonként egy commit.
- **Apró út határa:** 3 fájl / 30 sor _(az `/as-small-change` méret-őre: legfeljebb ennyi változott fájl és hozzáadott + törölt sor a fő branch-hez mérve; tesztfájl nem változhat. Nem kötelező mező — hiányában ez az alapérték.)_

## Merge stratégia

_A ciklus lezárásakor (09 fázis) ezt használja az ágens. A 00 fázisban tisztázandó, és az access-t **ki kell próbálni** — a `conventions.md` nem zárható le, amíg a választott szolgáltatóhoz sikeresen hozzá nem férünk (vagy a felhasználó alternatívát/lokális merge-et választ)._

_**Egyetlen igazságforrás a visszaintegrálásra (BD15):** ez a szekció adja meg, hogyan kerül vissza `main`-be **bármely** elkészült branch — a ciklus-branch (09), a 01/00 branch-figyelmeztetés (BD6), és a 00 saját `feature/project-setup` branch-ének visszaintegrálása (BD12) is ebből dolgozik. Ha nincs explicit döntés vagy remote, a **default a közvetlen merge `main`-be** (nem PR — BQ7)._

_**A kötött mezők (`Szolgáltató`, `Merge típusa`):** a mezőben csak a felsorolt értékek egyike áll, a megjegyzés a mező alatti külön sorba kerül — például `- **Merge típusa:** merge commit`, alatta a behúzott `_a ciklus ága a történetben is látsszon_` sor. A fázisok belépője ezt ellenőrzi (`conventions-check.py values`), és a mezőben álló farkon (`merge commit, hogy …`) megáll._

_**A `Szolgáltató` a telepítésből jön** (az installer `--git-provider` kapcsolója, illetve a menüje): a 00 nem kérdezi újra, hanem a telepítés értékét írja ide; más szolgáltatóhoz újratelepítés kell. Ha a telepítés nem döntötte el, a 00 kérdez. A központosított úthoz (`SDD mode: centralized`) csak `GitHub` vagy `GitLab` lehet._

- **Szolgáltató:** GitHub | Bitbucket Cloud | Bitbucket Server | GitLab | Lokális (nincs PR)
- **Repository URL:** _(Bitbucket on-prem esetén az API endpoint is)_
- **Authentication:** CLI (`gh` / `glab` / `bb`) | token (env var név) | SSH
- **PR target branch:** _(alapból `master`)_
- **Merge típusa:** squash | merge commit | rebase
- **Branch védelem:** _(ha van — pl. CI check, review követelmény)_
- **Access teszt parancs:** _(példa — lásd lent)_

_Access validáció szolgáltatónként (a 00 fázis futtatja, sikeres exit/HTTP 200 kell):_
- _GitHub: `gh auth status` + `gh repo view <repo>`_
- _Bitbucket Cloud: `curl -u <user>:<token> https://api.bitbucket.org/2.0/repositories/<ws>/<repo>` → HTTP 200_
- _Bitbucket on-prem: `curl -u <user>:<token> <api-url>/rest/api/1.0/projects/<key>/repos/<repo>` → HTTP 200_
- _GitLab: `glab auth status` + `glab repo view <repo>`_
- _Lokális: nincs validáció_

## Review and merge

_**A ciklus utolsó fázisát ez a szekció vezérli (RM8):** van-e PR, hol fut a review és a merge, kihagyható-e a PR körének validálása, és mit hív a CI. **A szekciónév, a mezőnevek és az értékek angol literálok** — ezeket gép olvassa, ezért nyelvfüggetlenek (ugyanaz a szabály, mint a `[local]`/`[remote]` jelöléseknél és a teszt-kategória-azonosítóknál); a magyarázó szöveg a projekt nyelvén marad. **A kötött mezőkben** (`PR submission`, `SDD mode`, `Skip PR validation if unchanged`) **csak a felsorolt értékek egyike áll** (a nem alkalmazható mezőben `n/a`, az `SDD mode` kivételével), a megjegyzés a mező alatti külön sorba kerül — a fázisok belépője ezt ellenőrzi, és a mezőben álló farkon megáll._

- **PR submission:** yes | no | undecided
- **SDD mode:** isolated | centralized _(a telepítésből, nem kérdés: a projekt gyökerében álló `.ci/` mappa → `centralized`, nélküle `isolated`; más üzemmódhoz újratelepítés kell: `./install.sh … --force --sdd-mode <mód>`)_
- **Skip PR validation if unchanged:** yes | no | undecided
- **CI agent command:** _(opcionális — a bedrótozott CI-ágens parancs-sablonjának FELÜLBÍRÁLÁSA, `{prompt}` helyőrzővel)_

_**Melyik skill fut — a `PR submission` dönti el, nem az `SDD mode`:**_
- _`no` → **egyetlen** skill: `/as-merge-deploy-test` (09)._
- _`yes` → **két** skill: `/as-create-pr` (09a) → `/as-merge` (09b) — a `09b` a PR körében a validálást is lefuttatja (a `test-report/pr-validate/` mappába)._

_**A PR körének validálása.** PR-es úton az `as-merge` (09b) — központosított úton a CI-belépő — a fő branch behozása és a verzió-léptetés után ugyanazt a validáló skillt futtatja a ciklus ágán, mint a fejlesztő a gépén (`/as-validate`, quick-flow ciklusban `/as-validate-quick-flow`), a `test-report/pr-validate/` mappába: ugyanazok a tesztek (a `plan.md` gépi táblájának `validate` sorai, quick-flow ciklusban a `spec-plan.md` validálási kategóriái), ugyanazok a statikus ellenőrzések, ugyanaz a javító hurok. Csak zöld eredmény után jöhet a beolvasztás: izolált úton az `as-merge` olvaszt be (megerősítés után), központosított úton a CI a zöld pipáig visz, és a PR-t az ember olvasztja be a szolgáltatónál. A CI-kör formális kapu: ha a ciklus ága a helyi validálás előtt a friss fő branch-csel szinkronban volt, nem talál újat._

_**Skip PR validation if unchanged.** `yes` esetén a PR köre kihagyja a validálást, ha a helyi validálás zöld teljes köre ugyanerre a kódra szól: a kör commitja már tartalmazza a fő branch mostani csúcsát, és azóta nincs kódváltozás (a `specs/` és a `docs-generated/` mappán kívül). A kihagyás bizonyítéka a `test-report/pr-validate/skipped.md`, és a merge-kapu ilyenkor a helyi kör táblájából olvas. `no` esetén a validálás mindig lefut. Tesztek nélküli PR-kör nincs: vagy a teljes validálás fut, vagy semmi._

_**A ciklust a merge zárja** — PR-es úton a PR körének validálásával együtt. Ami a merge után jön — dev deploy, dev-teszt egy integrált környezetben, kiadás —, az a **projekt CI/CD-jéé**, a kereten kívül: ebben a szekcióban nincs mezője._


_**CI agent — BUILD-TIME dől el, és ezért NINCS mezője.** A központosított úton a CI a `.ci/ci-run-skill.sh <skill> <ciklus-útvonal>` adaptert hívja; hogy mögötte melyik ágens fut, azt a **telepítő drótozza be** (`./install.sh --sdd-mode centralized --ci-agent <claude-code|cursor|copilot|antigravity|command>`), nem egy futásidőben olvasott mező. Ami build-time eldől, az nem marad mezőként (`LG2`/`LG17`): egy átformázott markdown-szekcióból a régi mező-parszolás **némán üres** értéket adott volna vissza — pont a CI legdrágább pontján. **Az ágenst a projekt indításakor ki is próbáljuk** (`.ci/ci-run-skill.sh --selftest`), ugyanúgy, ahogy a merge-szolgáltató access-ét: egy nem-interaktív futtatás, ami először éles PR-en derül ki, hogy nem megy, a legrosszabb helyen bukik el. **Az `antigravity` ág az `agy` CLI-t hívja** (`agy -p`): a selftest a verzióját (legalább 1.2.11), a hitelesítését (`GEMINI_API_KEY` vagy tokenfájl), a modelljét és az engedély-módját (`--ci-agent-permissions rules|skip`) is ellenőrzi; a projekt saját parancsai (teszt, build) `rules` módban az `AS_CI_ALLOWED_COMMANDS` env varban kellenek a CI-n. A `CI agent command` mező **megmarad, felülbírálásként**: egy megváltozott CI-recept ne igényeljen újratelepítést. **Szabály alapú zárás** (`--ci-agent none`): a keret nem fut a CI-ben — a `.ci/`-ben csak egy `README.md` áll (`CI_AGENT="none"`), selftest nincs, a PR-t a szolgáltató szabályai viszik (kötelező reviewer, a projekt saját pipeline-ja), és a beolvasztás után az `/as-finish-pr` zárja a ciklust._

_**Érvényességi szabályok** (a `00` a beíráskor ellenőrzi, mert konfigurációs hibát ott olcsóbb elkapni, mint minden ciklus végén):_
- _`SDD mode: centralized` + `PR submission: no` → **elutasítva** (a központosított út definíció szerint PR-triggerelt);_
- _`SDD mode: centralized`, de a projekt gyökerében **nincs `.ci/` mappa** → **STOP**: a keret nem központosított módban lett telepítve, tehát a CI-nek nincs mit hívnia. Futtassátok újra a telepítőt `--sdd-mode centralized --ci-agent <név>`-vel. Fordítva (`isolated` + létező `.ci/`) csak **figyelmeztetés**: a belépő ott van, de a folyamat nem használja;_
- _**No-VCS projektben az egész szekció `n/a`**: a `08-doc-sync` után az `as-merge-deploy-test` `n/a` ága zárja a ciklust (verzió-léptetés, roadmap `✅`, záró üzenet) — az `as-create-pr` és az `as-merge` nem fut, deploy és beolvasztás nincs._

## Verziózás

| Modul | Munkakönyvtár | Verzió-szinkron parancs |
|---|---|---|
| — | — | — |

_Soronként egy modul: a parancs a munkakönyvtárából fut (üres = a repó gyökere), sorban; egy sor hibája megállítja a léptetést. A cella értéke a parancs, `—` (nincs natív verzió-fájl), `undecided`, vagy `planned — <a tervezett parancs>` (a build még nincs meg — az első ciklus építi; addig a léptetés megáll)._

_**A termék verziója.** A projekt gyökerében álló `VERSION` fájl egyetlen sor semver (`MAJOR.MINOR.PATCH`) — ez az igazság. A keret a ciklusvég merge-ágán lépteti — a PR-es ágon a fő branch behozása után, a PR nélküli ágon a fő ág ellenőrzése után (`version-bump.py`): normál ciklus → `MINOR` +1 (a `PATCH` nullázódik), hibajavító ciklus (`cycle-NN.M_bugfix_…`, futó ciklus nélkül `cycle-NN_bugfix_…`) → `PATCH` +1, a `plan.md` `**Verzió-lépés:** major` mezője → `MAJOR` +1; az apró út (`/as-small-change`) alapból nem léptet, csak kifejezett kérésre `PATCH` +1-et, ugyanabban a commitban; a segédkód-ciklus (a `## Tesztelési segédkód` szerint csak segédkód változott) nem léptet. A lépés **mindig a fő branch `VERSION`-jéből** számol. A keret natív verzió-fájlt (`pom.xml`, `package.json`, `.csproj`) **nem ír** — ha a projektnek van ilyen, a **Verzió-szinkron parancs** hozza szinkronba: szó szerinti parancs, a `{version}` helyőrző az új verzióra cserélődik (az `AS_VERSION` környezeti változó is ezt hordozza); `—` = nincs natív verzió-fájl. A parancsnak ott is futnia kell, ahol a merge-ág fut (központosított úton a CI runnerén is). Bukott szinkronnál a léptetés visszaáll, és a `VP2` meg a merge nem fut._

_A stack-enkénti alapértéket (Maven, Gradle, npm, .NET, Python, Go) a beállítás motorja javasolja, modulonként._

## Deploy a teszt-környezetre

_**A valódi telepítést a PR nélküli ciklusvég (`/as-merge-deploy-test`) használja, és — ha a `## Telepítést érintő változások` szakasz kéri, és a ciklus terve így dönt — a validálás teljes köre is, a fejlesztő gépéről; a `### Próba-telepítés` alszakaszt mindkét ág** (a validálás teljes köre helyben, a PR körében és a ciklusvég javító hurkában). A `Deploy állapota` mező öt értéke (angol literál, fordítás nélkül): `undecided` — még nem tudjuk, lesz-e távoli deploy; `not-needed — <indok>` — ebben a projektben nincs deploy, a `dev-test` fázis a tervben sem engedélyezett; `needed` — **lesz** távoli deploy és dev-teszt, de a módja még nincs kitalálva; `planned` — tudjuk, hogyan, de még nincs megvalósítva (parancs ilyenkor még nincs a szakaszban, csak a cél-környezet és az engedélyezett célok, ha tudhatók, és ha ismert, melyik ciklus építi meg a telepítőt); `ready` — a `Build és deploy parancs`, a `Health-check` és a `Visszaállító parancs` valós (csak így írható), a ciklusvég telepít és dev-tesztet futtat. Az `undecided`, a `needed` és a `planned` mellett a ciklusvég telepítés és dev-teszt nélkül olvaszt be, kimondva, a pótlás parancsával (`/as-project-setup deploy`); a szakaszt az a ciklus tölti ki `ready`-re, amelyik a telepítőt építi, és a spec-írás minden ciklusban figyelmeztet a nem kész állapotra. A mező kötelező: a hiánya hiba, a keret nem következtet. A szakaszt egy helyről olvassa a keret (`run-tests.py --deploy-state`). PR-es úton a ciklusvégen nincs deploy-lépés: ami a merge után jön, az a projekt CI/CD-jéé (a validálás dev deployja a `## Telepítést érintő változások` útvonala szerint fut)._

**Deploy állapota:** `undecided` _(`undecided` · `not-needed — <indok>` · `needed` · `planned` · `ready`)_

### Hova

**Cél-környezet:** — _(klaszter, névtér / hely, elérés)_
**Engedélyezett célok:** — _(csak ezek érinthetők; ide kerül a „semmi más környezetet nem szabad érinteni” korlát)_

### Előfeltételek

**Hozzáférés:** — _(hogyan lépsz be a célra)_
**Előfeltétel-ellenőrzés:** — _(parancs és az elvárt eredménye, pl. a bejelentkezés és a névtér)_
**Szükséges eszközök:** —
**Szükséges titkok:** — _(csak a változók NEVE, az értékük a `.alespec-secrets/` mappában)_
**Hálózat:** — _(VPN, proxy)_

### Előállítás

**Build és deploy parancs:** —
**Csomag-címke:** —
**Csomag tárolója:** — _(honnan tölti le a cél-környezet a csomagot, és a parancs feltölti-e oda)_
**package-smoke:** — _(a tesztelési terv `package-smoke` sora indítja a csomagot a cél-környezet konfigurációjával; kivétel csak kimondva: `none — <ki, mikor, miért>`)_

### Deploy-ellenőrzés

**Health-check:** — _(a parancs és az **elvárt eredmény**)_
**Futó verzió lekérdezése:** — _(és hogy a `VERSION`-nel kell egyeznie)_
**Rollout-időkorlát:** —

### Visszaállítás

**Visszaállító parancs:** —
**Mikor használandó:** — _(pl. bukott health-check vagy bukott dev-teszt után)_
**Hiba-diagnosztika:** — _(parancs(ok), amely a visszaállítás ELŐTT menti a hiba okát — pl. a futó példány logja és a cél-környezet eseményei)_

### Próba-telepítés

**Próba-telepítés állapota:** `undecided` _(`undecided` · `not-needed — <indok>` · `needed` · `planned` · `ready`)_
**Próba-telepítés módja:** — _(`sandbox` · `local-cluster`; csak `planned` és `ready` mellett, a többi állapotnál `—`)_

_**A mezők (mind szó szerinti érték, amit a skill végrehajt).** **Cél-környezet:** a név és az elérés (pl. `dev — https://dev.example.com`). **Build és deploy parancs:** a csomag előállítása és telepítése; a `{version}` helyőrző a léptetett `VERSION`-re cserélődik. **Csomag-címke:** a csomag / image címkéje — a léptetett `VERSION`, pl. `registry.example.com/app:{version}`. **Health-check:** a cél-hostra irányuló parancs, amely akkor ad nulla kilépő kódot, ha a rendszer kész a tesztre. **Rollout-időkorlát:** meddig vár a skill a zöld health-checkre, mielőtt a deployt bukottnak veszi (pl. `5m`). **Visszaállító parancs:** a teszt-környezetet az előző verzióra állítja — **nélküle a deploy nem indul**, mert egy bukott dev-teszt a környezetet hibás verzión hagyná. **Futó verzió lekérdezése:** opcionális; ha van, a skill összeveti a futó verziót a `VERSION`-nel és a címkével. **Csomag tárolója:** ha a `Csomag-címke` tárolót nevez (registry-cím, artefakt-tár), **kötelező** — a cél-környezet onnan tölti le a csomagot, tehát a `Build és deploy parancs`-nak a feltöltést is tartalmaznia kell, vagy a mező kimondja, hogy a feltöltés más úton történik (a `--deploy-state` hiányát hibának veszi). **package-smoke:** `ready` deploy mellett a tesztelési terv `package-smoke` sora (`Fázis: validate`) a megépített csomagot a telepítési sablon szerinti konfigurációval elindítja, és a health-checket várja, még a ciklusvégi deploy előtt; a kategória ezért a `Teszt-kategóriák` szótárába is bekerül. Hiánya csak kimondott kivétellel megengedett: `none — <ki, mikor, miért>` (indok nélkül hiba) — különben a validálás belépője megáll. **Hiba-diagnosztika:** a ciklusvég bukás-ága a visszaállítás **előtt** lefuttatja, a kimenetét a `test-report/dev-test/diagnostics.log`-ba menti; üresen a hibaleírás jelzi, hogy az ok a visszaállítás után nem visszakereshető. **Az utolsó sikeres deploy nyoma nem ide kerül:** a keret a `.alespec-env/deploy.env` `DEPLOY_LAST_SUCCESS` sorába írja (a próba-deploy és minden sikeres ciklusvégi deploy); ez a szakasz ember által szerkesztett szabály, állapotot nem tart. **A többi új mező** (`Engedélyezett célok`, `Hozzáférés`, `Előfeltétel-ellenőrzés`, `Szükséges eszközök`, `Szükséges titkok`, `Hálózat`, `Mikor használandó`, `Hiba-diagnosztika`) **opcionális**; a mezők neve és alakja a csoportosítás mellett is a régi (`**Mező:** érték`), így egy lapos, régi szekció változatlanul működik. Ha az `Előfeltétel-ellenőrzés` ki van töltve, a skill a deploy megerősítése ELŐTT lefuttatja; a `Health-check` elvárt eredményét összeveti a kimenettel._

_**A próba-telepítés** (`### Próba-telepítés`): ha egy ciklus a telepítést érinti (a terve kimondja, vagy a változása a `## Telepítést érintő változások` feltételeire esik), és a terve a kipróbálásról `igen`-nel dönt (`Telepítés kipróbálása a validálásban`; a tervíráskor a Felhasználó dönti el, ciklusonként), a validálás teljes köre a ciklus kódját egy **próba-célba** telepíti, és ott smoke-teszteli — a közös fejlesztői környezet futó példányához nem nyúl. A próba-telepítés **állapota** ugyanaz az öt literál, mint a dev deployé — a kettő eltérhet —, a **módja** külön mező: `sandbox` (a fejlesztői gép eléri a fejlesztői környezet egy homokozóját) vagy `local-cluster` (a fejlesztői gépen futó, egygépes klaszter). Próba-cél csak a `ready` állapot, kitöltött móddal és hookkal; a `not-needed — <indok>` (egyik sem elérhető) mellett a `package-smoke` fut a telepítéshez hasonló konfigurációval; az `undecided`, a `needed` és a `planned` ugyanezen az ágon megy, de a validálás kimondja a kihagyást, és a pótlás parancsát adja. A próba-telepítést a projekt saját hookja végzi: `.alespec-hooks/sandbox.sh up|smoke|diag|down` — a próba-készletet futásidőben a végleges telepítő készletből állítja elő (a nevekben a ciklus neve, egy homokozó-utótag és a verzió), így nincs második készlet. A két állapot-mező mindig kötelező; `ready` dev deploy vagy `ready` próba-telepítés mellett a `## Telepítést érintő változások` táblájában legalább egy `files` sor is; `ready` próba-telepítésnél a hook kitöltött (a `--deploy-state` a váz-hookot hibának veszi)._

_A deploy a beolvasztás ELŐTT fut, a ciklus egyesített és léptetett ágáról, minden alkalommal **kifejezett megerősítés után**. A dev-teszt tesztjeit a `plan.md` gépi táblájának `dev-test` értékű sorai adják (a `Riport-fázisok` mező `dev-test` értéke kéri számon a riportjukat — a `## Teszt-riportolás` táblának csak azokat a sorait, amelyek futtatási kategóriája a dev-tesztben lefutott)._

## Telepítést érintő változások

_**Mikor érinti egy ciklus a telepítést** — a keret egyetlen forrása erre (a terv kapuja, a validálás próba-telepítése és dev deployja is ebből dönt). A tábla a **tényt** dönti el; hogy a fejlesztő gépén futó validálás ki is próbálja-e a telepítést (próba-telepítés, `package-smoke`, dev deploy), azt a ciklus terve dönti el (`Telepítés kipróbálása a validálásban: igen | nem — <indok>`); a PR köre a tényből dönt. Soronként egy feltétel: **`files`** — glob-minta a repó gyökeréhez képest (`deploy/**`, `helm/**`, `Dockerfile*`, `src/main/resources/application*.yml`); a terv tervezett módosításainak fájljaira és a validálás belépőjén a ciklus diffjére (a fő ág óta) illesztve. **`config`** — a terv konfigurációs táblájának sorai: `any` (bármely új vagy módosított paraméter), `env` (a `Honnan jön` cella környezeti változót nevez — az `env` szó vagy egy csupa nagybetűs, `_`-os név), `deploy-source` (a `Dev deploy` cella telepítéskor beadott forrást nevez). A `config` feltételt csak a terv méri; a quick-flow-ban, ahol nincs konfigurációs tábla, csak a `files` sorok döntenek. A tábla üres sora, ismeretlen fajtája vagy `config` értéke hiba (`conventions-check.py values`)._

| Fajta | Minta | Miért |
|---|---|---|
| `config` | `deploy-source` | telepítéskor beadott paraméter (a terv konfigurációs táblájának `Dev deploy` cellája) |

**Dev deploy a validálásban:** `undecided` _(`undecided` · `no — <indok>` · `yes`)_
**Dev deploy útvonala:** — _(`all` · `no-pr`; csak `yes` mellett, különben `—`)_

_**A két mező.** **Dev deploy a validálásban:** ha egy feltétel teljesül, és a ciklus terve a kipróbálásról `igen`-nel dönt, a validálás (`/as-validate`, `/as-validate-quick-flow`) teljes köre a próba-telepítés után a ciklus kódját **a közös dev-környezetre is telepíti** (a `## Deploy a teszt-környezetre` parancsaival, a ciklus-címkével mint verzióval), health-checket és dev-tesztet futtat — `yes`; `no — <indok>`: nem, a dev deploy csak a ciklusvégen fut; `undecided`: még nincs eldöntve — a validálás kimondja a kihagyást, és a pótlás parancsát adja (`/as-project-setup deploy`). A lépés a futás elején egyszer kér megerősítést; bukáskor a javító hurok újra telepíthet, a `Visszaállító parancs` csak a hurok megállásakor fut. A dev deploy csak `Deploy állapota: ready` mellett indul. **Dev deploy útvonala:** melyik ciklusvég-úton fut a validálás dev deployja — `all`: a PR-es és a PR nélküli úton is, `no-pr`: csak PR nélkül (`PR submission: no`). A dev deploy mindig a fejlesztő gépén, a helyi validálásban fut; a PR köre (`pr-validate`) nem telepít a dev-környezetre. A `## Deploy a teszt-környezetre` `ready` állapota vagy `ready` próba-telepítés mellett a táblában legalább egy `files` sor kell._

## Tesztelési segédkód

_**Mi nem a termék** — a projekt tesztelési segédkódja: mock- és stub-szerverek, fixture-generátorok, teszt-appok, a teszteléshez és a mockoláshoz írt segédscriptek. Soronként egy glob-minta a repó gyökeréhez képest (`mocks/**`, `test-apps/**`, `scripts/mock-*.sh`); **ami nincs felsorolva, az termék** — egy elfelejtett sor csak egy felesleges teljes validálási kört okoz, sosem kihagyott validálást. Ha a ciklus változása (a fő ág óta, a `specs/`, a generált dokumentáció, a `README`-k és a keret fájljai nélkül) csak segédkódot érint, a validálás csak a gyors teszteket futtatja (kódelemzés, kódreview, nehéz tesztek és DoD-kapu nélkül), és a ciklusvég nem léptet verziót, nem telepít és nem dev-tesztel. Termék-változás: a vegyes változás, egy `## Telepítést érintő változások` `files` mintájára eső fájl, és a `conventions.md` e szakaszon kívüli változása. Az üres tábla a kimondott „nincs segédkód” — minden változás termék, mint a szakasz hiányakor; verziókezelő nélkül a szakasz hatástalan. A döntést a `run-tests.py --product-change <ciklus>` mutatja meg. Üres `Glob` cella, abszolút út, `..`-t tartalmazó minta és ismétlődő sor hiba (`conventions-check.py values`); a táblát a `/as-project-setup support-code` állítja be, és az a ciklus frissíti, amelyik új mock- vagy teszt-app-mappát hoz._

| Glob | Miért |
|---|---|

## HTTPS és tanúsítványok

**HTTPS mindenhol:** igen _(`igen` · `nem — <indok>` · `undecided`)_
**Helyi tanúsítványok:** `local-tls.py` _(vagy a projekt saját eszköze — `<eszköz> — <indok>`)_

_**Enterprise környezetben a tanúsítvány-kezelés a telepítés egyik leggyakoribb hibája** — ezért itt minden komponens HTTPS-en fut: a fejlesztett alkalmazás, minden mock és minden segédkomponens, helyben és a tesztekben is. A tanúsítvány-kérdések (honnan jön a megbízott CA, be- vagy kikapcsolható-e az ellenőrzés, hostnév-ellenőrzés, kliens-tanúsítvány, lejárat, a telepítéskori forrás) a spec és a terv kérdései; a terv minden HTTPS-kapcsolatot a `TLS-kapcsolatok` táblában sorol, és mindegyikhez pozitív és negatív tesztet tervez. A helyi tanúsítványokat a `local-tls.py` állítja elő a gitignore-olt `.alespec-tls/` mappába (futásonként új CA; `--negative`: lejárt, még nem érvényes, rossz hostnevű, idegen CA által kiadott). Egy komponens, amely nem tud HTTPS-t, a terv `HTTP-kivételek` listájára kerül, indokkal; minden más `http://` cím a tervben és a gépi táblában `Must fix`._

## Ale-spec hibajelentés

**Hibajelentés célja:** `alespec-repo` _(`alespec-repo` · `command` · `helyben` · `undecided`)_
**Projekt-kód:** — _(rövid, egyedi azonosító, pl. `PRJ-42` — minden célnál kötelező; ne ügyfél- vagy alkalmazásnév: a jelentés címében kifelé megy)_
**Ügyfél-kifejezések:** — _(vesszővel: az ügyfél- és alkalmazásnevek, domainek, klaszter- és környezetnevek, amelyek a kifelé menő jelentésben nem állhatnak; ha nincs ilyen: `nincs — <indok>`; a `helyben` célon kívül kötelező)_

_Amikor a keret a projektben elakad (megáll, kimerül a javító hurka, kézi kerülőút kell) vagy rosszul viselkedik, a `/as-report-alespec-issue` elemzést ír a `.alespec-issues/` mappába, és jóváhagyás után ide továbbítja: `alespec-repo` — issue a cél-repóban (a címe a `.alespec-env/alespec-issue.env` `ALESPEC_ISSUE_REPO` sorában, a tokenje a `.alespec-secrets/alespec-issue.env` `ALESPEC_ISSUE_GITHUB_TOKEN` sorában; token nélkül a bejelentkezett `gh` küld; a címben a projekt-kód, címkékkel); `command` — a `Hibajelentés parancs` mező, `{file}` és `{title}` helyőrzővel (például egy Jira-jegy nyitása a csapat saját scriptjével); `helyben` — nincs továbbítás. A küldés előtt a parancs egy küldhető változatot ír (a projekt nevei és útvonalai helyettesítővel), azt géppel (az érzékeny elemek és az `Ügyfél-kifejezések`) és egy friss szemű ágenssel is átnézi, megmutatja a címet, a törzs elejét és a leleteket, és jóváhagyást kér — a jelentés kifelé megy, ügyféladat nem lehet benne._

## Teszt struktúra

```
test/
  unit/          — izolált függvénytesztek, minden dependency mockolva, gyors
  integration/   — komponens szintű tesztek, külső HTTP/service határok mockolva
  e2e/           — teljes rendszer fut, valós vagy realisztikus mock service-ek
  performance/   — terhelési és stressztesztek, külön tooling
  mocks/         — újrahasználható mock szerverek, test double-ok, fixture-ök
  helpers/       — tesztek között megosztott segédfüggvények, report generátorok
```

### Tesztelési elvek

- Új üzleti logikához unit test kötelező.
- Új API végponthoz vagy service integrációhoz integration test kötelező.
- Új teljes folyamathoz (user story szintű) e2e test kötelező.
- Mock szerverek a `test/mocks/` mappába kerülnek, újrafelhasználhatóan.
- Minden tesztkör önállóan futtatható és cleanup után állapotmentes.

## Teszt keretrendszer

_Az alábbiak **ajánlott default-ok** modern, korszerű eszközökkel (lokális fejlesztői használatra). Nem kötelezőek: az agent a 00 fázisban explicit egy körben rákérdez — „A javasolt teszt stack: <default>. Megfelelő, vagy mást szeretnél (pl. Cypress, Jest, Vitest, go test)?" — és a fejlesztő döntését rögzíti. Innentől ez a szekció a single source of truth: a 03/07 fázis erre hivatkozik, nem ismétli meg a tool-nevet._

- **Frontend E2E:** Playwright _(ajánlott — alternatíva: Cypress)_
- **Backend tesztek:** Python — `pytest` + `httpx` _(ajánlott — alternatíva: a projekt nyelvének natív keretrendszere, pl. Jest/Vitest Node, go test Go)_
  - Tesztfájlok helye: `test/` (a projekt test struktúrájának megfelelő almappában) — _embernek szóló tájékoztatás; a **gépi felderítés** kategóriánkénti globjait a `## Teszt-futtatás` szekció `### Tesztfájl-helyek` táblája adja (RP1: itt ne duplikálj értéket)_
  - Python test függőségek: `requirements-test.txt` vagy `pyproject.toml [test]` szekció
- **E2E infrastruktúra:** `docker compose` — konténerizált teljes stack
  - E2E compose fájl: `docker-compose.e2e.yml` a projekt gyökerében
- **Lefedettség:** _az eszköz, és hogyan írja meg a gyors tesztfutás a riportját (például JaCoCo, a `report` cél a `test` fázishoz kötve → `target/site/jacoco/jacoco.xml`) — a kódelemzés közvetlenül a gyors tesztek után olvassa_
- **Mock eszközök:** _projekt-specifikusan töltendő ki — milyen mock framework-öket, szervereket, stub eszközöket használunk_

## Teszt-riportolás

_**Kötelező szekció (TR3).** Minden ciklus `specs/cycle-NN-<name>/test-report/` mappájába be kell kerülnie a projekt teszt-eszközének **saját, megnyitható riportjának** (Allure HTML, Playwright HTML, pytest-html, JUnit XML, coverage-riport stb.) — a chat `/clear` után nincs, a riport az egyetlen utólag ellenőrizhető bizonyíték. Ezt a táblázatot a `07-validate` **determinisztikus kapuval** (`report-gate-check.py`) kéri számon: hiányzó artefaktum → a validálás nem zárható PASS-ra. Az oszlopsorrend kötött. **A második oszlop (`Futtatási kategóriák`) köti a sort a futtatáshoz:** a kapu egy kör mappájában csak azoknak a soroknak az artefaktumát kéri, amelyek kategóriája a körben lefutott (a kör `results.json`-ja szerint) — egy szűk kör (például a dev-teszt egyetlen távoli kategóriával) így nem kér olyan riportot, amelyet nem is állíthatott elő. Másik kör vagy fázis riportját átmásolni nem szabad: a kapu a bájtra azonos HTML-riportot elutasítja (`MÁSOLAT`)._

_**Hova kerülnek (TR5):** a riportok nem közvetlenül a `test-report/` gyökerébe, hanem **körönkénti almappákba** mennek — `test-report/validate/round-01/`, `round-02/`, … a validálási körökhöz (a review a 07 körének 2. lépése, nem kap külön mappát). Így egy önjavító hurok minden körének megmarad a saját bizonyítéka, és a `validation-report.md` lépés-táblájában jelzett bukáshoz megnyitható a hozzá tartozó riport. **A táblázat utolsó oszlopa a KÖR-MAPPÁHOZ képest relatív útvonal** (fájl vagy mappa) — a kör-mappát a hívó fázis adja át az `as-test-runner`-nek és a kapunak (`--report-subdir`)._

**Riport-generálás kötelező:** igen
**Artefaktum-útvonal alapja:** kör-mappa
**Riport-fázisok:** validate

_**Riport-fázisok (TR6).** A mező sorolja fel, MELY fázisok kötelesek riportot adni — mindegyik a körében lefutott kategóriák sorainak artefaktumát (nem a teljes táblát): `validate` (a 07 teljes körei — ez az alapérték; a PR köre, a `test-report/pr-validate/` is ezzel a kötelezettséggel fut) és `implement` (a 06 záró állapota) és `dev-test` (a PR nélküli ciklusvég dev-tesztje a deploy után, `test-report/dev-test/` — csak kitöltött `## Deploy a teszt-környezetre` szekció mellett) — vesszős felsorolásban (`implement, validate`). Ha az `implement` is szerepel, a 06-implement a státuszváltás előtt legenerálja az `implement`-fázisú kategóriáinak riportjait a `test-report/implement/` fázis-mappába, és ugyanaz a `report-gate-check.py` zárja. Ha nem, a 06 csak a `check-log.md`-t írja, és a bizonyítékot a 07 első TELJES köre adja. A mező nélküli, régi projekt viselkedése változatlan (`validate`). **Mikor éri meg az `implement`?** Ha az implementációs futásnak önálló bizonyíték-értéke van (böngészős képernyőképek, REST audit-naplók, hosszú E2E), amit a 07 köre már nem reprodukál ugyanabban az állapotban._

_**A jelölő kötelező (TR5/b).** Az utolsó oszlop jelentése 2026-08-07-én megváltozott (`test-report/` gyökér → **kör-mappa**), a formátuma viszont nem — egy régi tábla ezért csendben félreértelmeződne. A `report-gate-check.py` a jelölő hiányában **nem találgat**: `exit 2` + a pótlandó sor. Elfogadott érték: `kör-mappa` (mai séma) vagy `test-report` (régi, flat séma — ilyenkor a kapu a `test-report/` gyökérhez oldja fel az útvonalakat). Meglévő projekt migrációja: írd be a jelölőt a valós sémával, és ha a ciklus most tér át a mai sémára, a `conventions.md` átírása **a ciklus része** (lásd a 03 „Kapu-konfiguráció együtt mozog" szabályát)._

_**Határvonal a `specs/test-conventions.md`-hez (TC1/c):** ide, a `conventions.md`-be tartoznak a **riport-artefaktumok, az útvonal-alapjuk és a riport-generáló parancsok** — ezt olvassa a TR3 kapu. A `specs/test-conventions.md`-be tartoznak a **teszt-receptek és koordináták** (hogyan indul a stack, milyen hívás, milyen teszt-user), amit a 08-doc-sync tart karban. Riport-layout vagy riport-parancs változik → **`conventions.md`**; „hogyan fut / mi kell hozzá" változik → **`test-conventions.md`**; ha mindkettő → **mindkettő**. A kettő összekeverése a leggyakoribb forrása annak, hogy a 07 kapuja a régi helyen keres._

| Teszt-kategória | Futtatási kategóriák | Eszköz | Riport-generáló parancs | Artefaktum a kör-mappában | Munkakönyvtár |
|---|---|---|---|---|---|
| E2E | ui, rest-e2e | Playwright (+ Allure) | `npx playwright test --reporter=html && npx allure generate ./allure-results --single-file -o ./allure-report` | `allure-report.html` | — |
| Unit / integrációs | unit | _a választott futtató_ | `<riport-generáló parancs>` | `unit-report.html` | — |
| Lefedettség | unit | _pl. c8 / coverage.py_ | `<parancs>` | `coverage/` | — |
| Alkalmazás-oldali audit / REST kérés-válasz | rest-e2e | _a szolgáltatás saját napló-írása_ | _a teszt-futás mellékterméke — a naplózás bekapcsolása a parancs_ | `e2e/rest-logs/` | — |

_Kitöltési szabályok:_
- **Egyfájlos HTML-t preferálj** (`allure generate --single-file`, `--reporter=html` egy fájlba), mert a riport a ciklus git-diffjébe kerül. Ha az eszköz csak mappát tud (pl. teljes Allure static site), az is elfogadható — akkor a mappa neve `/`-re végződjön (`allure-report/`).
- Ha egy kategóriához nincs riport-artefaktum, az utolsó oszlopba `-` kerül (a kapu kihagyja azt a sort).
- **A cellában a `|` jel `\|` alakú** (egy parancsban: `… \|\| cp -r …`) — az escape nélküli `|` cellahatár, és a sort a kapu `exit 2`-vel jelzi. A tábla öt oszlopa és a fejléce kötött: a kapu a fejlécből azonosítja az oszlopokat, és a más alakú (például egy `Fázis` oszloppal bővített) táblát nem olvassa.
- **A `Futtatási kategóriák` oszlop** a `## Teszt-futtatás` szótárának azonosítói közül azok, amelyek **futása előállítja** a sor artefaktumát (vesszővel; `*` = bármely kategória futása kéri): a unit-riporté a `unit`, a lefedettségé a lefedettséget adó kategória, az E2E / Allure-riporté a `ui` és a `rest-e2e*` kategóriák, a REST audit-naplóé a **helyi** `rest-e2e` kategóriák (egy távoli példány ellen futó teszt ilyen naplót nem ír). A cella nem lehet üres — az oszlop nélküli régi táblát a kapu `exit 2`-vel, a `/as-project-setup frissítés` paranccsal állítja meg.
- **🔴 A REST-naplók TESZT-SZERINTI almappákba mennek:** `<artefaktum>/<local|remote>/<teszt-név>/`. A `local`/`remote` szint **nyelvfüggetlen**, és a **teszt saját jelöléséből** következik (nem a hívott címből — egy `oc port-forward` mögötti `127.0.0.1` **remote**, egy compose service-név pedig **local**). A teszt-név a teszt-függvény neve, útvonal-biztosra normalizálva: **minden `[^A-Za-z0-9._-]` karakter `-`-re, a széleken lévő `-` levágva, kisbetűsítés NINCS** (`test_foo[dev01]` → `test_foo-dev01`; a paraméter **nem** lesz külön alkönyvtár). A `07` kapuja (`RL1`/`RL2`) erre a szerkezetre joinol: megnézi, hogy a `remote/` alatti naplók tartalmaznak-e valóban nem-lokális címet, és hogy minden `[remote]`-nak jelölt forgatókönyv termelt-e naplót. Enélkül a napló **egy lapos halom**, amelyből utólag nem állapítható meg, melyik teszt mit hívott — és egy korábbi körből örökölt fájlokkal teli mappa **telinek látszik**. _(A TR3 tábla artefaktum-cellája NEM változik — marad `e2e/rest-logs/`; az új szintek az ALÁ kerülnek, és a `report-gate-check.py` `rglob`-bal járja be a mappát, tehát a beágyazott szerkezetet változtatás nélkül látja.)_
- **Az alkalmazás-oldali bizonyíték is TÁBLASOR, nem szabad szöveg.** Ami a teszt-futás alatt keletkezik és utólag megnyitható — REST kérés/válasz audit-napló, korrelációs-azonosító nyom, alkalmazás-log-kivonat —, azt ugyanúgy vedd fel a táblába, mint a teszt-eszköz riportját. Amit a tábla nem kér, azt a `report-gate-check.py` **nem is keresi**: csendben elmarad, és a hiánya csak hónapokkal később derül ki. A fájlnév- és fejléc-konvenciót a `specs/test-conventions.md` rögzíti (TC1/c), a **kötelezőség** viszont ide tartozik.
- **Ha a projekt egyáltalán nem generál teszt-riportot**, a fenti flaget írd `nem`-re, **indoklással** (pl. „csak manuális smoke-teszt van"). Ez tudatos, rögzített döntés — a kapu ilyenkor kihagyódik. Üresen hagyni vagy kitöltetlen táblázatot hagyni **nem** opció: a kapu ilyenkor használati hibát jelez.

_**Teszt-menedzsment (pl. TestDino) — a kereten KÍVÜL.** A keret teszteredményt külső szolgáltatóhoz nem tölt fel: a ciklus egyetlen bizonyítéka a commitolt `test-report/` készlet. Ha a projekt test managert használ, az a **projekt CI-jében**, a cikluson kívül fut — a riporter-blokk, a token és a feltöltés a projekt dolga, ebben a szekcióban nincs mezője._

## Teszt-futtatás

_**Kötelező szekció (KT1).** Ez a szekció a **cikluson kívüli** teszt-futtatás egyetlen gépi igazságforrása: a `/as-run-tests` segédparancs ebből olvassa ki, mely kategóriát milyen paranccsal futtasson, és a `08-doc-sync` teszt-leltára (`docs-generated/test-inventory/`) ebből deríti fel, milyen tesztfájlok léteznek. A **ciklus**-szintű futtatást továbbra is a `plan.md` gépi futtatási táblája adja (TP4) — a kettő nem helyettesíti egymást: ez a szekció projekt-szintű és ciklus-független, az pedig egy ciklus egy körére szól._

**Teszt-kategóriák:** unit, rest-e2e, ui

_A projekt kategória-szótára, vesszővel felsorolva (ajánlott alap: `unit` · `rest-e2e` · `ui`, opcionálisan `coverage`; `ready` deploy mellett `package-smoke`). A `plan.md` gépi futtatási táblájának `Kategória` értékei ennek a halmaznak a **részhalmazai** kell legyenek — ezt az `05-analyze` mechanikus kapuja ellenőrzi (KT2). A kategória-azonosítók **nyelvfüggetlenek** (útvonalra és kapura joinolnak: `test-runs/<kategória>/…`), ezért ne fordítsd le őket._

### Projekt-szintű futtatási tábla

_Az oszlop-séma **azonos** a `plan.md` gépi futtatási táblájával (TP4/b) — egy parser, egy szabály. A `run-tests.py` FIX oszlop-pozíciókkal olvas, tehát az első oszlop mindig a `Kategória`, és a sorrend nem cserélhető fel. A `Típus` oszlop értékei (`gyors` / `nehez`) a szkript `--type` kapcsolójának nyelvfüggetlen értékei — ezeket nem fordítjuk._

| Kategória | Típus | Előfeltétel | Parancs | Eredményfájl | Formátum | Takarítás | Környezet | Fázis | Előkészítés | Munkakönyvtár |
|---|---|---|---|---|---|---|---|---|---|---|
| unit | gyors | — | `<szó szerinti parancs, gépi riporterrel>` | `junit.xml` | junit | — | lokális | — | — | — |
| rest-e2e | nehéz | `<a cél elérhetőségi probe-ja>` | `<parancs a cél-hosttal>` | `<fájl>` | junit | `<lebontás>` | `<remote — a cél-környezet neve>` | — | — | — |

_Kitöltési szabályok:_
- **A `Munkakönyvtár` oszlop** (az utolsó): a sor parancsai (előkészítés, előfeltétel, parancs, takarítás) ebből a mappából futnak, a repó gyökeréhez képest; üres vagy `—` = a gyökér. Több modulnál (például `frontend/` és `backend/`) modulonként külön sor. Az `Eredményfájl` útja is ehhez képest értendő; a `{round}` ilyenkor abszolút útra oldódik fel.
- **`planned — <a tervezett parancs>`** a `Parancs` cellában: a build (vagy egy darabja, például a riportoló) még nincs meg — **az első ciklus építi**, és a sort a valódi parancsra írja át. A próba nem fut rá; a fázisok belépője nem áll meg rajta, a validálás és a ciklusvég igen (a javító parancs: a ciklus terve, vagy `/as-project-setup test-execution`).
- **A `Fázis` oszlop itt `—`:** ez **kimondott jelölés** („nem fázis-kötött"), nem üres cella és nem hallgatólagos alapértelmezés — a cikluson kívüli futásnak nincs fázisa. A `/as-run-tests` fázis-szűrő nélkül hívja a szkriptet, tehát a szűrő ága le sem fut. **A `plan.md` gépi táblájában viszont az üres cella HIBA** (PH1): ott minden sor explicit, vesszős felsorolást visel (`implement`, `validate`).
- **A `{round}` és a `{phase}` helyőrző itt is működik:** a `/as-run-tests` a `test-runs/…` futás-mappát adja át `--round-dir`-ként, tehát a `{round}` arra oldódik fel — nem ciklus-mappára.
- **EV-szabályok érvényesek:** a `remote` környezetű sor parancsa **literálisan** tartalmazza a cél-hostot (EV3), és van hozzá `Előfeltétel`-probe ugyanarra a célra (EV4); `localhost` / `127.0.0.1` deklarált port-forward nélkül **TILOS** (EV5). A `run-tests.py` ezt futásidőben is méri (`exit 4`).
- **Lefedettség a kódelemzéshez:** ha a `validate_scan` ponton Sonar-példány fut, a `gyors` sor parancsa **maga írja meg a lefedettség-riportot** (Maven: a JaCoCo `report` célja a `test` fázishoz kötve, vagy `… test jacoco:report`; Gradle: `test { finalizedBy jacocoTestReport }`; pytest: `--cov-report=xml`) — az elemzés közvetlenül a gyors tesztek után fut, a kör riport-lépése előtt. Ha a build-fájl még nincs meg, a `## Teszt keretrendszer` szakasz `Lefedettség` sora mondja meg, hogyan építse az első ciklus.

### Tesztfájl-helyek

_A **gépi felderítés** globjai, kategóriánként. Ez a `test-inventory-check.py` (LD5) egyetlen bemenete, és ez az **egyetlen szabályozott hely**, ahol a teszt-leltár hatóköre szűkíthető: ami itt nincs deklarálva, azt a leltár-kapu nem is keresi._

| Kategória | Glob | Prefix |
|---|---|---|
| unit | `test/unit/**/test_*.py` | `U` |
| rest-e2e | `test/e2e/**/*.spec.ts` | `E2E` |
| ui | `test/ui/**/*.spec.ts` | `UI` |
| manual | — | `M` |

_A `## Teszt keretrendszer` szekció szöveges „Tesztfájlok helye" sora **embernek** szól és megmarad — de értéket nem duplikál: a gépiesen olvasott globok **kizárólag itt** élnek (RP1: egy fogalom, egy hely). Ha egy kategóriának nincs tesztfájlja, a `Glob` cellába `—` kerül; a kategória akkor is a szótár része marad._

_**A `Prefix` oszlop** a teszt-leltár azonosítójának kategória-része (`TI-<PREFIX>-0001`, LD1): a kategória rövid neve, **a felhasználóval megállapodva** — csupa nagybetű, számjegy és kötőjel, nagybetűvel kezdődik, és két kategóriáé nem ütközhet (például `unit` → `U`, `integration` → `I`, `e2e-dev` → `E2E-DEV`). A **kézi** kategória (`manual`, `Glob: —`, prefix `M`) a visszatérő kézi teszteké: a felderítés nem keres hozzá fájlt, a tételeit a doc-sync a felhasználó jóváhagyásával veszi fel a kézi tesztterv csoportjaiból (LD11). Minta és tétel nélküli kategóriának (például `coverage`) nem kell prefix._

## Naming konvenciók

- **Fájlok:** `kebab-case`
- **TypeScript osztályok:** `PascalCase`
- **Függvények, változók:** `camelCase`
- **Környezeti változók:** `UPPER_SNAKE_CASE`
- **Unit tesztfájlok (TypeScript):** `<modul>.test.ts`
- **Unit tesztfájlok (Python):** `test_<modul>.py`
- **E2E scriptek:** `cycle-NN-<leírás>.sh`

## Portok és service-ek

_Az alkalmazás komponenseinek portjai. Például:_

| Komponens | Port |
|-----------|------|
|           |      |

## Környezeti változók

_A titkok helye a projekt gyökerének `.alespec-secrets/` mappája (`NÉV=érték` sorok, gitignore-olt; a `.alespec-secrets/README.md` leírja). Ide csak a kötelező változók **nevei** kerülnek, egy-egy mondatos leírással — érték soha._

## Kockázatok és ismert korlátok

_Projekt szintű technikai korlátok, elfogadott POC határok._

<!-- ANCHOR:BD11-vcs-kerdes -->
*„Van a projektben verziókezelő (git)? Ha nincs, tervezel-e bevezetni?"*

<!-- ANCHOR:BD11-nincs-vcs-flag -->
„NINCS verziókezelő (se GIT, se más), és nem is lesz."

<!-- ANCHOR:statikus-ellenorzes-kerdes -->
*„Milyen gyors ellenőrzések fussanak az implementálás végén (lint, típus-ellenőrzés, gyors titok-szkenner — szerver nélkül, másodpercek alatt)? Mindegyikhez a **szó szerinti parancsot** kérem; bukás a nem nulla kilépő kód. Mindegyikből a `command` plugin egy példánya lesz az `implement_check` ponton (`.alespec-plugins/<NN>-<név>/`). Ha egy sincs, mondd ki: akkor nem lesz ilyen példány. (A validálás ellenőrzései — kódelemzés, biztonsági szkenner — a `validate_scan` pont példányai, azokat külön ajánlom.)"*


<!-- ANCHOR:biztonsagi-szkenner-kerdes -->
*„A validálásban (a `validate_scan` ponton) a kódelemzés alapból a keret helyi Sonar-konténere (`01-sonar-local`). Fusson-e mellette további ellenőrzés plugin-példányként? A projekt stackje alapján ezeket ajánlom (mind választható, lehetőleg konténerből): <a stackhez illő lista — SAST: `semgrep` (`owasp-top-ten`) · titok-szkenner: `gitleaks` (a munkafa és a ciklus commitjai) · függőség-szkenner: `trivy-fs` (a lock-fájlok ismert sebezhetőségei) · egy lint vagy függőség-szkenner a validálásban: a `command` gyári plugin egy példánya (`npm audit --audit-level=high`, `trivy fs` …)>. Egy meglévő Sonar-szerverhez: `sonar-remote`."*

<!-- ANCHOR:testmo-kerdes -->
*„Használ a csapat Testmo-t? Ha igen: a `testmo` gyári plugin két példányát ajánlom — `results` az `after_validate`-re (a validálás JUnit-eredményei egy Testmo automation run-ba), `cases` az `after_manual_test_plan`-re és az `after_doc_sync`-re (a projekt teszt-leltára Testmo-tesztesetként, kategóriánként egy mappában, az eredmények hozzájuk kötve; és egy ciklus kézi teszttervének — `/as-manual-test-plan` — csoportjai kézi tesztesetként, a részletes lépéseikkel). Ugyanaz a Testmo-cím, projekt és token mindkettőnél."*

<!-- ANCHOR:teszt-stack-kerdes -->
*„A javasolt teszt stack: <default>. Megfelelő, vagy mást szeretnél?"*

<!-- ANCHOR:TR3-riport-kerdes -->
*„Milyen riportot generál a teszt-eszközötök, és milyen paranccsal? (pl. Allure HTML, Playwright HTML report, pytest-html, JUnit XML, coverage) — ez minden ciklusban bekerül a `specs/cycle-NN-<name>/test-report/` mappába — körönkénti almappákba —, és a validálás determinisztikus kapuval ellenőrzi a meglétét."*

<!-- ANCHOR:KT1-futtatas-kerdes -->
*„Milyen teszt-kategóriákra bomlik a projekt tesztkészlete (pl. `unit`, `rest-e2e`, `ui`, `coverage`), melyik kategóriát milyen **szó szerinti paranccsal** futtatom le a teljes projektre, hol vannak a kategória tesztfájljai (glob), és mi legyen a kategória rövid neve a teszt-leltár azonosítójában (prefix — javaslom: <`unit` → `U`, `integration` → `I`, …>)? Van-e visszatérő kézi teszt (például kiadás előtti ellenőrzés) — ha igen, a `manual` kategória `M` prefixszel? Ezt a cikluson kívüli futtatás (`/as-run-tests`) és a teszt-leltár felderítése használja — a ciklus-szintű futtatást továbbra is a `plan.md` táblája adja."*

<!-- ANCHOR:KT7-gitignore-felajanlas -->
> *„A `test-runs/` mappa most nincs kizárva a verziókezelésből. Ide a `/as-run-tests` cikluson kívüli teszt-futtatásai írnak: gépfüggő, bármikor újragenerálható eredmények, amelyek a keret bizonyíték-logikájában amúgy sem számítanak. Javaslom felvenni a `.gitignore`-ba a `test-runs/` bejegyzést. Felvegyem?"*

<!-- ANCHOR:BD9-api-guideline-kerdes -->
*„Van követendő API design guideline / API-szabályzat (REST konvenciók, verziózás, hibaformátum, elnevezés)? Ha igen, hol a dokumentuma?"*

<!-- ANCHOR:RM8-review-merge-kerdes -->
*„Hogyan zárul a ciklus ebben a projektben? **Van-e PR feladás**, vagy a ciklus ága közvetlenül, a te gépeden kerül vissza a fő branch-re? Ez dönti el, hogy a ciklus végén egyetlen skill fut (`/as-merge-deploy-test`), vagy kettő (`/as-create-pr` → `/as-merge`)."*

<!-- ANCHOR:architektura-kerdes -->
*„Ír-e elő a projekt **architektúrát**? Ha igen: milyen **rétegek** (vagy komponensek) vannak, mit tartalmaz mindegyik, és melyik melyiket **hívhatja** — és van-e előírt **feldolgozási modell** (például nem-blokkoló, eseményvezérelt) a tiltásaival együtt, és ennek van-e **tesztelési következménye**? Ha nincs előírás, mondd ki: akkor a ciklusok terve ezt a mondatot írja, és a ciklus által érintett modulokat sorolja fel.”*

<!-- ANCHOR:PR-validalas-kihagyas-kerdes -->
*„A PR körében a validálás a friss fő branch-csel egyesített kódon újra lefut (ugyanaz, mint a te gépeden). **Kihagyható-e**, ha a helyi validálás zöld teljes köre ugyanerre a kódra szól — a fő branch azóta nem ment előre, és kódváltozás sem történt?"*

<!-- ANCHOR:deploy-kerdes -->
*„Van-e a projektnek **teszt-környezete**, ahová a ciklus a beolvasztás előtt települhet, és ahol a dev-teszt lefuthat? Ha igen, kérem: a környezet nevét és elérését, a build és deploy parancsot **szó szerint** (a `{version}` helyőrzővel), a csomag-címkét, a health-check parancsot, a rollout-időkorlátot és — **kötelezően** — a **visszaállító parancsot**, amely az előző verzióra állítja a környezetet. Ha nincs ilyen, mondd ki (`not-needed`, egy mondatnyi indokkal): akkor a ciklus a verzió-léptetés után beolvad, dev-teszt nélkül. **Ha lesz, de a részletek még nem ismertek** (például a telepítőt egy későbbi ciklus építi meg), az is jó válasz: akkor a szakasz `needed` (a módja még nincs kitalálva) vagy `planned` (tudjuk, hogyan, csak még nincs megvalósítva) állapotot kap, parancs nélkül — elég a cél-környezet, az engedélyezett célok, és ha tudod, melyik ciklus építi meg. Ha még azt sem tudod, lesz-e: `undecided`."*

_A kérdezés **csoportonként, egyszerre egy csoportra** megy a deploy-szekció al-címsorai szerint: (1) **Hova** — a cél-környezet és az engedélyezett célok; (2) **Előfeltételek** — hozzáférés, előfeltétel-ellenőrzés, eszközök, titkok (csak a nevük), hálózat; (3) **Előállítás** — a build és deploy parancs, a címke, és **honnan tölti le a cél-környezet a csomagot**: ha a címke tárolót nevez, a parancs feltölti-e oda (pl. push egy registrybe), vagy más úton kerül oda — a válasz a `Csomag tárolója` mezőbe kerül, és ilyenkor kötelező; (4) **Deploy-ellenőrzés** — a health-check és az elvárt eredménye, a futó verzió lekérdezése, az időkorlát; (5) **Visszaállítás** — a parancs és mikor kell, utána: *„Ha a deploy vagy a dev-teszt bukik, milyen parancs menti el az okot a visszaállítás előtt (a futó példány logja, a cél-környezet eseményei)?”* — a `Hiba-diagnosztika` mező; a parancs a bukás pillanatképét is mentse az `$AS_DIAG_DIR` mappába `deploy-snapshot.md` néven (a telepített példány környezeti változóinak és csatolt konfigurációs / titok-forrásainak **nevei és kulcsai, értékek nélkül**) — a hibaleírás okát ebből lehet ellenőrizni; (6) **package-smoke** — *„A megépített csomag elindítható-e helyben a cél-környezet konfigurációjával (a sablon szerinti változókkal, próbaértékű titkokkal), hogy a hibás konfiguráció ne csak a deployban derüljön ki?”* — igen esetén a `package-smoke` kategória a szótárba kerül, és a ciklusok tesztelési terve felveszi; nem esetén csak kimondott kivétellel (`none — <ki, mikor, miért>`). Az új mezők (az 1. csoport engedélyezett céljain, a `Visszaállító parancson`, a `Build és deploy parancson`, a tárolót nevező címke `Csomag tárolóján` és a `package-smoke`-on kívül mind) kihagyhatók._

_**Próba-deploy — a `ready` állapot előtt.** Amikor a szakasz `ready`-re áll, **ajánld fel** a lánc kipróbálását a fő ág aktuális verziójával: a `Build és deploy parancs`, a `Health-check`, majd a `Visszaállító parancs` — a felhasználó kifejezett jóváhagyásával, mert a cél-környezetet érinti. Siker után a nyom: `python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md --deploy-success <verzió>` (a `.alespec-env/deploy.env`-be; a szakasz commitjával együtt commitold). Ha a felhasználó nem kéri, a szakasz így is `ready` lehet — az első ciklusvégi deploy ilyenkor kimondja, hogy ez a lánc első futása._

<!-- ANCHOR:deploy-sarkalatos -->
*„A telepítés a fejlesztés egyik sarkalatos pontja. Ha most nem tisztázzuk, **hogyan és mikor** tudunk a fejlesztői környezetbe — és egy próba-célba — telepíteni, akkor a telepítés hibája (hiányzó konfiguráció a telepítési sablonban, a klaszterben másképp viselkedő kód, egy nem használt tanúsítvány) csak a ciklus végén vagy a merge után derül ki, és kézzel kell javítani. Ha a validálás egy próba-célba is telepíthet, ugyanez a hiba a javító hurokban derül ki, ahol a keret maga kijavítja. Ezért két dolgot kérdezek külön: a valódi telepítést, és a próba-telepítést. Ha valamelyikre még nincs válasz, az is jó válasz — akkor kimondott, nyitott állapotot kap, és a keret emlékeztet rá.”*

<!-- ANCHOR:proba-telepites-kerdes -->
*„A próba-telepítés: mit ér el a fejlesztői gép (és a PR körének CI-je), ahová a validálás a ciklus kódját telepítheti anélkül, hogy a közös fejlesztői környezet futó példányát cserélné? (a) **homokozó** a fejlesztői környezetben (`sandbox` — egy külön névtér / projekt / erőforráscsoport, ahová a gép telepíthet); (b) **helyi klaszter** a fejlesztői gépen (`local-cluster` — egygépes Kubernetes-szerű klaszter, konténer-futtató); (c) **semmi** (`not-needed`) — akkor a csomag helyi indítása véd, a telepítéshez hasonló konfigurációval; (d) **kell, de még nem tudjuk, hogyan** (`needed`), vagy **még azt sem tudjuk, lesz-e** (`undecided`). Ha az (a) vagy a (b) kitalált, de még nincs kiépítve, az állapot `planned`, a mód mellette. És melyek a telepítő készlet fájljai (sablonok, chartok, manifestek, a csomag építőfájlja)? — a repóból javaslatot teszek.”*

<!-- ANCHOR:sandbox-vazlat -->
_a vázlat a telepítő váza fejlécének szerződését tartja: a `up` a végleges készletből futásidőben állítja elő a próba-készletet — a nevekbe a `$AS_CYCLE` és egy homokozó-utótag kerül, a csomag-címkébe a `$AS_VERSION` —, telepít a próba-célba, és megvárja az indulást (a `Health-check` mintájára); a `smoke` legalább az indulást és a health-checket nézi, az eredményt az `$AS_RESULT_DIR`-be írja (lehetőleg JUnit XML); a `diag` a példány logját, a cél-környezet eseményeit, a generált készletet és egy `deploy-snapshot.md`-t (a környezeti változók és a csatolt konfigurációs / titok-források nevei és kulcsai, értékek nélkül) menti az `$AS_DIAG_DIR`-be; a `down` név szerint bont, idempotensen. A kód: `0` rendben · `1` bukott · `4` környezeti hiba (a próba-cél nem érhető el, hiányzó eszköz vagy hozzáférés). A titkok a `.alespec-secrets/` mappából jönnek, a hookba nem kerül titok. Két kitöltött példát a dokumentáció mutat (dev-homokozó · helyi, egygépes klaszter)._

<!-- ANCHOR:https-kiemelt -->
*„Enterprise környezetben minden komponens HTTPS-en fut, és a tanúsítvány-kezelés a telepítés egyik leggyakoribb hibája: ha a helyi tesztek sima HTTP-n futnak, a kliensek tanúsítvány-konfigurációját semmi nem próbálja ki, és a hiba csak a telepített környezetben, a valódi tanúsítványlánccal derül ki. Ezért a keret alapból **mindenhol HTTPS-t** vár — a fejlesztett alkalmazáson, **minden mockon és segédkomponensen** is —, a helyi tanúsítványokat egy segéd (`local-tls.py`) futásonként generálja, és minden HTTPS-kapcsolathoz pozitív és negatív teszt készül. Marad az alapérték, vagy van indok, amiért ebben a projektben nem így lesz?”*

<!-- ANCHOR:alespec-hibajelentes-kerdes -->
*„Ha az ale-spec keret ebben a projektben elakad vagy rosszul viselkedik, a `/as-report-alespec-issue` elemzést ír róla — hova továbbítsuk a keret fejlesztőinek? Alapból issue egy GitHub-repóban (`alespec-repo`) — melyikben (a címe; üresen a keret saját repója)? A küldéshez egy, csak erre a repóra szóló token kell (`Issues: Read and write`), amit te írsz a `.alespec-secrets/alespec-issue.env` fájlba, vagy a bejelentkezett `gh`; lehet egy saját parancs (`command`), vagy csak helyben (`helyben`). És mi legyen a projekt rövid kódja (pl. `ACME-PAY`) — ebből látszik, honnan jött a jelentés?”*

<!-- ANCHOR:VS1-verzio-kerdes -->
*„Milyen verzión áll most a termék? **Új projektnél `0.0.0`** — még semmi nincs leszállítva, az első ciklus merge-e `0.1.0`-t ad. Ha a keret egy **élő termékre** kerül, a mostani verziót add meg (pl. a `pom.xml`-ből: `2.3.1`) — különben az első merge visszaléptetné a natív verziót. És van-e **natív verzió-fájl** (`pom.xml`, `package.json`, `.csproj`, `gradle.properties`), amit a `VERSION`-nel együtt kell léptetni? Ha igen, milyen paranccsal (a `{version}` helyőrző az új verzió)?"*

<!-- ANCHOR:zaro-uzenet -->
   **A záró üzenet:** a fázis saját mondata, utána a `phase-close.py` kimenete — futtasd, és **szó szerint** add tovább; utána semmi. A script a commit sorát, a következő lépés leírásának linkjét, a `/clear` felszólítást és a parancsot adja, ebben a sorrendben:

   > *"A projekt konvenciók rögzítve, a(z) `<ág>` ágon commitolva."*

   A következő lépést a script az ágból és a `PR submission` mezőből választja: ciklus ágán a ciklus első nyitott fázisa (a változás a ciklus része), a beállítás ágán PR-es projektben az `/as-create-pr` (a beállítás PR-je), különben az `/as-add-cycles`.

   ```bash
   python3 <platform-scripts-mappa>/phase-close.py --phase 00 --result pass
   ```

   _Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben — a beállítás ágán, PR-es projektben a parancs az `/as-create-pr` (a linkje <doc-link:`/as-create-pr`|skills-and-agents#as-create-pr>), különben:_
   > `Commit: <azonosító> — <üzenet>`
   > <doc-link:`/as-add-cycles`|skills-and-agents#as-add-cycles>
   > *A következő fázis indítása előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:*
   > ```
   > /as-add-cycles
   > ```
