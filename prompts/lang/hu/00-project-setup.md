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

**Konvenciók formátuma:** 5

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
- **LLD (Low Level Design):** _(pl. docs/design/lld.md vagy hagyd üresen)_
- **API Specifikáció / API-leírók:** _(pl. docs/api/openapi.yaml vagy hagyd üresen; ha ki van töltve, a 08-doc-sync DS22 Réteg 2 ellenőrzése összeveti vele a generált interfész/endpoint-leltárt)_
- **API design guideline / API-szabályzat (BD9):** _(pl. docs/api/guidelines.md vagy URL, vagy hagyd üresen — REST konvenciók, verziózás, hibaformátum, elnevezés. A 02–03 fázis ebből dolgozik. **Nagy dokumentum esetén** ne a teljes szöveg kerüljön ide: pointer + az `as-researcher`-rel készített tömör szabály-checklist — BD10.)_
- **Adatbázis Séma:** _(pl. docs/db/schema.sql vagy hagyd üresen)_
- **Külső / üzleti referencia-doksik:** _(pl. docs/poc.md, vendor dokumentáció, üzleti folyamatleírások vagy hagyd üresen)_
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
- **Branch nyitás:** a **ciklusok kezelése fázisban (01)** jön létre, a ciklus legelején (nem a 02/06-ban); a 00 projekt-beállítás maga a `feature/project-setup` branch-en fut (BD12).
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

_**A ciklus utolsó fázisát ez a szekció vezérli (RM8):** van-e PR, hol fut a review és a merge, kihagyható-e a PR körének validálása, hogyan értesül a fejlesztő, és mit hív a CI. **A szekciónév, a mezőnevek és az értékek angol literálok** — ezeket gép olvassa, ezért nyelvfüggetlenek (ugyanaz a szabály, mint a `[local]`/`[remote]` jelöléseknél és a teszt-kategória-azonosítóknál); a magyarázó szöveg a projekt nyelvén marad. **A kötött mezőkben** (`PR submission`, `SDD mode`, `Skip PR validation if unchanged`, `Notification channel`) **csak a felsorolt értékek egyike áll** (a nem alkalmazható mezőben `n/a`, az `SDD mode` kivételével), a megjegyzés a mező alatti külön sorba kerül — a fázisok belépője ezt ellenőrzi, és a mezőben álló farkon megáll._

- **PR submission:** yes | no | undecided
- **SDD mode:** isolated | centralized _(a telepítésből, nem kérdés: a projekt gyökerében álló `.ci/` mappa → `centralized`, nélküle `isolated`; más üzemmódhoz újratelepítés kell: `./install.sh … --force --sdd-mode <mód>`)_
- **Skip PR validation if unchanged:** yes | no | undecided
- **Notification channel:** slack | teams | command | none | undecided
- **Notification secret (env var):** AS_NOTIFY_WEBHOOK
- **Notification command:** _(csak ha a csatorna `command`)_
- **CI agent command:** _(opcionális — a bedrótozott CI-ágens parancs-sablonjának FELÜLBÍRÁLÁSA, `{prompt}` helyőrzővel)_

_**Melyik skill fut — a `PR submission` dönti el, nem az `SDD mode`:**_
- _`no` → **egyetlen** skill: `/as-merge-deploy-test` (09)._
- _`yes` → **két** skill: `/as-create-pr` (09a) → `/as-merge` (09b) — a `09b` a PR körében a validálást is lefuttatja (a `test-report/pr-validate/` mappába)._

_**A PR körének validálása.** PR-es úton az `as-merge` (09b) — központosított úton a CI-belépő — a fő branch behozása és a verzió-léptetés után ugyanazt a validáló skillt futtatja a ciklus ágán, mint a fejlesztő a gépén (`/as-validate`, quick-flow ciklusban `/as-validate-quick-flow`), a `test-report/pr-validate/` mappába: ugyanazok a tesztek (a `plan.md` gépi táblájának `validate` sorai, quick-flow ciklusban a `spec-plan.md` validálási kategóriái), ugyanazok a statikus ellenőrzések, ugyanaz a javító hurok. Csak zöld eredmény után jöhet a beolvasztás: izolált úton az `as-merge` olvaszt be (megerősítés után), központosított úton a CI a zöld pipáig visz, és a PR-t az ember olvasztja be a szolgáltatónál. A CI-kör formális kapu: ha a ciklus ága a helyi validálás előtt a friss fő branch-csel szinkronban volt, nem talál újat._

_**Skip PR validation if unchanged.** `yes` esetén a PR köre kihagyja a validálást, ha a helyi validálás zöld teljes köre ugyanerre a kódra szól: a kör commitja már tartalmazza a fő branch mostani csúcsát, és azóta nincs kódváltozás (a `specs/` és a `docs-generated/` mappán kívül). A kihagyás bizonyítéka a `test-report/pr-validate/skipped.md`, és a merge-kapu ilyenkor a helyi kör táblájából olvas. `no` esetén a validálás mindig lefut. Tesztek nélküli PR-kör nincs: vagy a teljes validálás fut, vagy semmi._

_**A ciklust a merge zárja** — PR-es úton a PR körének validálásával együtt. Ami a merge után jön — dev deploy, dev-teszt egy integrált környezetben, kiadás —, az a **projekt CI/CD-jéé**, a kereten kívül: ebben a szekcióban nincs mezője._

_**Notification.** A titok **kizárólag környezeti változóban** él, a szekcióba csak a változó NEVE kerül (ugyanaz a szabály, mint a `## Merge stratégia` `Authentication: token (env var név)` mezőjénél) — egy webhook-URL parancssori argumentumként a transzkriptbe, a `check-log.md`-be és a CI-naplóba is beszivárogna. A `none` **legitim, kimondott válasz** (egyszemélyes PoC), de nem az, ami hallgatásból következik. Az e-mail külön backendet nem kap: a `command` érték lefedi (`msmtp`, `sendmail`, céges script), ahogy a Jirát vagy a PagerDutyt is._

_**CI agent — BUILD-TIME dől el, és ezért NINCS mezője.** A központosított úton a CI a `.ci/ci-run-skill.sh <skill> <ciklus-útvonal>` adaptert hívja; hogy mögötte melyik ágens fut, azt a **telepítő drótozza be** (`./install.sh --sdd-mode centralized --ci-agent <claude-code|cursor|copilot|antigravity|command>`), nem egy futásidőben olvasott mező. Ami build-time eldől, az nem marad mezőként (`LG2`/`LG17`): egy átformázott markdown-szekcióból a régi mező-parszolás **némán üres** értéket adott volna vissza — pont a CI legdrágább pontján. **Az ágenst a projekt indításakor ki is próbáljuk** (`.ci/ci-run-skill.sh --selftest`), ugyanúgy, ahogy a merge-szolgáltató access-ét: egy nem-interaktív futtatás, ami először éles PR-en derül ki, hogy nem megy, a legrosszabb helyen bukik el. **Az `antigravity` ág az `agy` CLI-t hívja** (`agy -p`): a selftest a verzióját (legalább 1.2.11), a hitelesítését (`GEMINI_API_KEY` vagy tokenfájl), a modelljét és az engedély-módját (`--ci-agent-permissions rules|skip`) is ellenőrzi; a projekt saját parancsai (teszt, build) `rules` módban az `AS_CI_ALLOWED_COMMANDS` env varban kellenek a CI-n. A `CI agent command` mező **megmarad, felülbírálásként**: egy megváltozott CI-recept ne igényeljen újratelepítést._

_**Érvényességi szabályok** (a `00` a beíráskor ellenőrzi, mert konfigurációs hibát ott olcsóbb elkapni, mint minden ciklus végén):_
- _`SDD mode: centralized` + `PR submission: no` → **elutasítva** (a központosított út definíció szerint PR-triggerelt);_
- _`Notification channel` ≠ `none` esetén a `Notification secret (env var)` **kötelező**;_
- _`Notification channel: command` esetén a `Notification command` **kötelező**;_
- _`SDD mode: centralized`, de a projekt gyökerében **nincs `.ci/` mappa** → **STOP**: a keret nem központosított módban lett telepítve, tehát a CI-nek nincs mit hívnia. Futtassátok újra a telepítőt `--sdd-mode centralized --ci-agent <név>`-vel. Fordítva (`isolated` + létező `.ci/`) csak **figyelmeztetés**: a belépő ott van, de a folyamat nem használja;_
- _**No-VCS projektben az egész szekció `n/a`**: a `08-doc-sync` után az `as-merge-deploy-test` `n/a` ága zárja a ciklust (verzió-léptetés, roadmap `✅`, záró üzenet) — az `as-create-pr` és az `as-merge` nem fut, deploy és beolvasztás nincs._

## Verziózás

**Verzió-szinkron parancs:** — _(a parancs, `—`, vagy `undecided`)_

_**A termék verziója.** A projekt gyökerében álló `VERSION` fájl egyetlen sor semver (`MAJOR.MINOR.PATCH`) — ez az igazság. A keret a ciklusvég merge-ágán lépteti — a PR-es ágon a fő branch behozása után, a PR nélküli ágon a fő ág ellenőrzése után (`version-bump.py`): normál ciklus → `MINOR` +1 (a `PATCH` nullázódik), hibajavító ciklus (`cycle-NN.M_bugfix_…`, futó ciklus nélkül `cycle-NN_bugfix_…`) → `PATCH` +1, a `plan.md` `**Verzió-lépés:** major` mezője → `MAJOR` +1; az apró út (`/as-small-change`) alapból nem léptet, csak kifejezett kérésre `PATCH` +1-et, ugyanabban a commitban. A lépés **mindig a fő branch `VERSION`-jéből** számol. A keret natív verzió-fájlt (`pom.xml`, `package.json`, `.csproj`) **nem ír** — ha a projektnek van ilyen, a **Verzió-szinkron parancs** hozza szinkronba: szó szerinti parancs, a `{version}` helyőrző az új verzióra cserélődik (az `AS_VERSION` környezeti változó is ezt hordozza); `—` = nincs natív verzió-fájl. A parancsnak ott is futnia kell, ahol a merge-ág fut (központosított úton a CI runnerén is). Bukott szinkronnál a léptetés visszaáll, és a `VP2` meg a merge nem fut._

_Példák (GNU `sed`):_
- _Maven: `mvn -q versions:set -DnewVersion={version} -DgenerateBackupPoms=false`_
- _npm: `npm version {version} --no-git-tag-version --allow-same-version`_
- _.NET: `sed -i 's#<Version>.*</Version>#<Version>{version}</Version>#' src/App/App.csproj`_
- _Gradle: `sed -i 's/^version=.*/version={version}/' gradle.properties`_

## Deploy a teszt-környezetre

_**A valódi telepítést a PR nélküli ciklusvég (`/as-merge-deploy-test`) használja, és — ha a `## Telepítést érintő változások` szakasz kéri — a validálás teljes köre is, a fejlesztő gépéről; a `### Próba-telepítés` alszakaszt mindkét ág** (a validálás teljes köre helyben, a PR körében és a ciklusvég javító hurkában). A `Deploy állapota` mező öt értéke (angol literál, fordítás nélkül): `undecided` — még nem tudjuk, lesz-e távoli deploy; `not-needed — <indok>` — ebben a projektben nincs deploy, a `dev-test` fázis a tervben sem engedélyezett; `needed` — **lesz** távoli deploy és dev-teszt, de a módja még nincs kitalálva; `planned` — tudjuk, hogyan, de még nincs megvalósítva (parancs ilyenkor még nincs a szakaszban, csak a cél-környezet és az engedélyezett célok, ha tudhatók, és ha ismert, melyik ciklus építi meg a telepítőt); `ready` — a `Build és deploy parancs`, a `Health-check` és a `Visszaállító parancs` valós (csak így írható), a ciklusvég telepít és dev-tesztet futtat. Az `undecided`, a `needed` és a `planned` mellett a ciklusvég telepítés és dev-teszt nélkül olvaszt be, kimondva, a pótlás parancsával (`/as-project-setup deploy`); a szakaszt az a ciklus tölti ki `ready`-re, amelyik a telepítőt építi, és a spec-írás minden ciklusban figyelmeztet a nem kész állapotra. A mező kötelező: a hiánya hiba, a keret nem következtet. A szakaszt egy helyről olvassa a keret (`run-tests.py --deploy-state`). PR-es úton a ciklusvégen nincs deploy-lépés: ami a merge után jön, az a projekt CI/CD-jéé (a validálás dev deployja a `## Telepítést érintő változások` útvonala szerint fut)._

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

_**A próba-telepítés** (`### Próba-telepítés`): ha egy ciklus a telepítést érinti (a terve kimondja, vagy a változása a `## Telepítést érintő változások` feltételeire esik), a validálás teljes köre a ciklus kódját egy **próba-célba** telepíti, és ott smoke-teszteli — a közös fejlesztői környezet futó példányához nem nyúl. A próba-telepítés **állapota** ugyanaz az öt literál, mint a dev deployé — a kettő eltérhet —, a **módja** külön mező: `sandbox` (a fejlesztői gép eléri a fejlesztői környezet egy homokozóját) vagy `local-cluster` (a fejlesztői gépen futó, egygépes klaszter). Próba-cél csak a `ready` állapot, kitöltött móddal és hookkal; a `not-needed — <indok>` (egyik sem elérhető) mellett a `package-smoke` fut a telepítéshez hasonló konfigurációval; az `undecided`, a `needed` és a `planned` ugyanezen az ágon megy, de a validálás kimondja a kihagyást, és a pótlás parancsát adja. A próba-telepítést a projekt saját hookja végzi: `.alespec-hooks/sandbox.sh up|smoke|diag|down` — a próba-készletet futásidőben a végleges telepítő készletből állítja elő (a nevekben a ciklus neve, egy homokozó-utótag és a verzió), így nincs második készlet. A két állapot-mező mindig kötelező; `ready` dev deploy vagy `ready` próba-telepítés mellett a `## Telepítést érintő változások` táblájában legalább egy `files` sor is; `ready` próba-telepítésnél a hook kitöltött (a `--deploy-state` a váz-hookot hibának veszi)._

_A deploy a beolvasztás ELŐTT fut, a ciklus egyesített és léptetett ágáról, minden alkalommal **kifejezett megerősítés után**. A dev-teszt tesztjeit a `plan.md` gépi táblájának `dev-test` értékű sorai adják (a `Riport-fázisok` mező `dev-test` értéke kéri számon a riportjukat — a `## Teszt-riportolás` táblának csak azokat a sorait, amelyek futtatási kategóriája a dev-tesztben lefutott)._

## Telepítést érintő változások

_**Mikor érinti egy ciklus a telepítést** — a keret egyetlen forrása erre (a terv kapuja, a validálás próba-telepítése és dev deployja is ebből dönt). Soronként egy feltétel: **`files`** — glob-minta a repó gyökeréhez képest (`deploy/**`, `helm/**`, `Dockerfile*`, `src/main/resources/application*.yml`); a terv tervezett módosításainak fájljaira és a validálás belépőjén a ciklus diffjére (a fő ág óta) illesztve. **`config`** — a terv konfigurációs táblájának sorai: `any` (bármely új vagy módosított paraméter), `env` (a `Honnan jön` cella környezeti változót nevez — az `env` szó vagy egy csupa nagybetűs, `_`-os név), `deploy-source` (a `Dev deploy` cella telepítéskor beadott forrást nevez). A `config` feltételt csak a terv méri; a quick-flow-ban, ahol nincs konfigurációs tábla, csak a `files` sorok döntenek. A tábla üres sora, ismeretlen fajtája vagy `config` értéke hiba (`conventions-check.py values`)._

| Fajta | Minta | Miért |
|---|---|---|
| `config` | `deploy-source` | telepítéskor beadott paraméter (a terv konfigurációs táblájának `Dev deploy` cellája) |

**Dev deploy a validálásban:** `undecided` _(`undecided` · `no — <indok>` · `yes`)_
**Dev deploy útvonala:** — _(`all` · `no-pr`; csak `yes` mellett, különben `—`)_

_**A két mező.** **Dev deploy a validálásban:** ha egy feltétel teljesül, a validálás (`/as-validate`, `/as-validate-quick-flow`) teljes köre a próba-telepítés után a ciklus kódját **a közös dev-környezetre is telepíti** (a `## Deploy a teszt-környezetre` parancsaival, a ciklus-címkével mint verzióval), health-checket és dev-tesztet futtat — `yes`; `no — <indok>`: nem, a dev deploy csak a ciklusvégen fut; `undecided`: még nincs eldöntve — a validálás kimondja a kihagyást, és a pótlás parancsát adja (`/as-project-setup deploy`). A lépés a futás elején egyszer kér megerősítést; bukáskor a javító hurok újra telepíthet, a `Visszaállító parancs` csak a hurok megállásakor fut. A dev deploy csak `Deploy állapota: ready` mellett indul. **Dev deploy útvonala:** melyik ciklusvég-úton fut a validálás dev deployja — `all`: a PR-es és a PR nélküli úton is, `no-pr`: csak PR nélkül (`PR submission: no`). A dev deploy mindig a fejlesztő gépén, a helyi validálásban fut; a PR köre (`pr-validate`) nem telepít a dev-környezetre. A `## Deploy a teszt-környezetre` `ready` állapota vagy `ready` próba-telepítés mellett a táblában legalább egy `files` sor kell._

## HTTPS és tanúsítványok

**HTTPS mindenhol:** igen _(`igen` · `nem — <indok>` · `undecided`)_
**Helyi tanúsítványok:** `local-tls.py` _(vagy a projekt saját eszköze — `<eszköz> — <indok>`)_

_**Enterprise környezetben a tanúsítvány-kezelés a telepítés egyik leggyakoribb hibája** — ezért itt minden komponens HTTPS-en fut: a fejlesztett alkalmazás, minden mock és minden segédkomponens, helyben és a tesztekben is. A tanúsítvány-kérdések (honnan jön a megbízott CA, be- vagy kikapcsolható-e az ellenőrzés, hostnév-ellenőrzés, kliens-tanúsítvány, lejárat, a telepítéskori forrás) a spec és a terv kérdései; a terv minden HTTPS-kapcsolatot a `TLS-kapcsolatok` táblában sorol, és mindegyikhez pozitív és negatív tesztet tervez. A helyi tanúsítványokat a `local-tls.py` állítja elő a gitignore-olt `.alespec-tls/` mappába (futásonként új CA; `--negative`: lejárt, még nem érvényes, rossz hostnevű, idegen CA által kiadott). Egy komponens, amely nem tud HTTPS-t, a terv `HTTP-kivételek` listájára kerül, indokkal; minden más `http://` cím a tervben és a gépi táblában `Must fix`._

## Ale-spec hibajelentés

**Hibajelentés célja:** `alespec-repo` _(`alespec-repo` · `jira` · `command` · `helyben` · `undecided`)_
**Projekt-kód:** — _(rövid, egyedi azonosító, pl. `PRJ-42` — minden célnál kötelező; ne ügyfél- vagy alkalmazásnév: a jelentés címében kifelé megy)_
**Ügyfél-kifejezések:** — _(vesszővel: az ügyfél- és alkalmazásnevek, domainek, klaszter- és környezetnevek, amelyek a kifelé menő jelentésben nem állhatnak; ha nincs ilyen: `nincs — <indok>`; a `helyben` célon kívül kötelező)_

_Amikor a keret a projektben elakad (megáll, kimerül a javító hurka, kézi kerülőút kell) vagy rosszul viselkedik, a `/as-report-alespec-issue` elemzést ír a `.alespec-issues/` mappába, és jóváhagyás után ide továbbítja: `alespec-repo` — issue a cél-repóban (a címe a `.alespec-env/alespec-issue.env` `ALESPEC_ISSUE_REPO` sorában, a tokenje a `.alespec-secrets/alespec-issue.env` `ALESPEC_ISSUE_GITHUB_TOKEN` sorában; token nélkül a bejelentkezett `gh` küld; a címben a projekt-kód, címkékkel); `jira` — a `Jira projekt`, a `Jira cím` és a `Jira token (env var)` mező kell (a token a `.alespec-secrets/`-ben); `command` — a `Hibajelentés parancs` mező, `{file}` és `{title}` helyőrzővel; `helyben` — nincs továbbítás. A küldés előtt a parancs egy küldhető változatot ír (a projekt nevei és útvonalai helyettesítővel), azt géppel (az érzékeny elemek és az `Ügyfél-kifejezések`) és egy friss szemű ágenssel is átnézi, megmutatja a címet, a törzs elejét és a leleteket, és jóváhagyást kér — a jelentés kifelé megy, ügyféladat nem lehet benne._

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

| Teszt-kategória | Futtatási kategóriák | Eszköz | Riport-generáló parancs | Artefaktum a kör-mappában |
|---|---|---|---|---|
| E2E | ui, rest-e2e | Playwright (+ Allure) | `npx playwright test --reporter=html && npx allure generate ./allure-results --single-file -o ./allure-report` | `allure-report.html` |
| Unit / integrációs | unit | _a választott futtató_ | `<riport-generáló parancs>` | `unit-report.html` |
| Lefedettség | unit | _pl. c8 / coverage.py_ | `<parancs>` | `coverage/` |
| Alkalmazás-oldali audit / REST kérés-válasz | rest-e2e | _a szolgáltatás saját napló-írása_ | _a teszt-futás mellékterméke — a naplózás bekapcsolása a parancs_ | `e2e/rest-logs/` |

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

_**Kötelező szekció (KT1).** Ez a szekció a **cikluson kívüli** teszt-futtatás egyetlen gépi igazságforrása: a `/as-run-tests` segédparancs ebből olvassa ki, mely kategóriát milyen paranccsal futtasson, és a `08-doc-sync` teszt-leltára (`docs-generated/test-description.md`) ebből deríti fel, milyen tesztfájlok léteznek. A **ciklus**-szintű futtatást továbbra is a `plan.md` gépi futtatási táblája adja (TP4) — a kettő nem helyettesíti egymást: ez a szekció projekt-szintű és ciklus-független, az pedig egy ciklus egy körére szól._

**Teszt-kategóriák:** unit, rest-e2e, ui

_A projekt kategória-szótára, vesszővel felsorolva (ajánlott alap: `unit` · `rest-e2e` · `ui`, opcionálisan `coverage`; `ready` deploy mellett `package-smoke`). A `plan.md` gépi futtatási táblájának `Kategória` értékei ennek a halmaznak a **részhalmazai** kell legyenek — ezt az `05-analyze` mechanikus kapuja ellenőrzi (KT2). A kategória-azonosítók **nyelvfüggetlenek** (útvonalra és kapura joinolnak: `test-runs/<kategória>/…`), ezért ne fordítsd le őket._

### Projekt-szintű futtatási tábla

_Az oszlop-séma **azonos** a `plan.md` gépi futtatási táblájával (TP4/b) — egy parser, egy szabály. A `run-tests.py` FIX oszlop-pozíciókkal olvas, tehát az első oszlop mindig a `Kategória`, és a sorrend nem cserélhető fel. A `Típus` oszlop értékei (`gyors` / `nehez`) a szkript `--type` kapcsolójának nyelvfüggetlen értékei — ezeket nem fordítjuk._

| Kategória | Típus | Előfeltétel | Parancs | Eredményfájl | Formátum | Takarítás | Környezet | Fázis | Előkészítés |
|---|---|---|---|---|---|---|---|---|---|
| unit | gyors | — | `<szó szerinti parancs, gépi riporterrel>` | `junit.xml` | junit | — | lokális | — | — |
| rest-e2e | nehéz | `<a cél elérhetőségi probe-ja>` | `<parancs a cél-hosttal>` | `<fájl>` | junit | `<lebontás>` | `<remote — a cél-környezet neve>` | — |

_Kitöltési szabályok:_
- **A `Fázis` oszlop itt `—`:** ez **kimondott jelölés** („nem fázis-kötött"), nem üres cella és nem hallgatólagos alapértelmezés — a cikluson kívüli futásnak nincs fázisa. A `/as-run-tests` fázis-szűrő nélkül hívja a szkriptet, tehát a szűrő ága le sem fut. **A `plan.md` gépi táblájában viszont az üres cella HIBA** (PH1): ott minden sor explicit, vesszős felsorolást visel (`implement`, `validate`).
- **A `{round}` és a `{phase}` helyőrző itt is működik:** a `/as-run-tests` a `test-runs/…` futás-mappát adja át `--round-dir`-ként, tehát a `{round}` arra oldódik fel — nem ciklus-mappára.
- **EV-szabályok érvényesek:** a `remote` környezetű sor parancsa **literálisan** tartalmazza a cél-hostot (EV3), és van hozzá `Előfeltétel`-probe ugyanarra a célra (EV4); `localhost` / `127.0.0.1` deklarált port-forward nélkül **TILOS** (EV5). A `run-tests.py` ezt futásidőben is méri (`exit 4`).

### Tesztfájl-helyek

_A **gépi felderítés** globjai, kategóriánként. Ez a `test-inventory-check.py` (LD5) egyetlen bemenete, és ez az **egyetlen szabályozott hely**, ahol a teszt-leltár hatóköre szűkíthető: ami itt nincs deklarálva, azt a leltár-kapu nem is keresi._

| Kategória | Glob |
|---|---|
| unit | `test/unit/**/test_*.py` |
| rest-e2e | `test/e2e/**/*.spec.ts` |
| ui | `test/ui/**/*.spec.ts` |

_A `## Teszt keretrendszer` szekció szöveges „Tesztfájlok helye" sora **embernek** szól és megmarad — de értéket nem duplikál: a gépiesen olvasott globok **kizárólag itt** élnek (RP1: egy fogalom, egy hely). Ha egy kategóriának nincs tesztfájlja, a `Glob` cellába `—` kerül; a kategória akkor is a szótár része marad._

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

## Sonar minőségellenőrzés

_(A szekció nem hagyható ki: az `00` Sonar-interjúja tölti ki, és a lezáró kapuja (`sonar_common.py check`) nézi. **Két mező, két hely:** a `Sonar mode in cycle` a fejlesztő gépén futó elemzésé (a ciklus és a gépen futó PR-kör), a `Sonar mode in CI` a központi CI-ben futó PR-köré. A szekció a **döntéseket** tartja (a mód és az indoka, a küszöbök, a scanner-beállítások helye); az **adatokat** (cím, port, séma, projekt-kulcs, a helyi konténer és kötet neve) a követett `.alespec-env/sonar.env` — a scriptek onnan olvassák, nem ebből a szövegből —, a tokent a gitignore-olt `.alespec-secrets/`. Sonar nélkül a projekt csak a felhasználó kifejezett utasítására fut: `none — <ki és mikor mondta ki>`.)_

- **Sonar mode in cycle:** `local` _(a fejlesztő gépén; a három érték egyike, kötelező: `local` = **a keret kezeli** a szervert — projektenként egy saját, `ale-spec.managed=local` címkés konténer, tartós nevesített kötettel, csak a helyi csatolón (`127.0.0.1:<port>`), token nélkül; a validálás `sonar` lépése előtt a keret elindítja (ha nincs, létrehozza), a validálás végén leállítja · `remote` = minden szerver, amelyet **nem a keret kezel** — a központi szerver, és a fejlesztő gépén tartósan futó, előre beállított, tokenes konténer is; kötelező adatai a `.alespec-env/`-ben (`SONAR_HOST`, `SONAR_PORT`, `SONAR_SCHEME`) és a token a `.alespec-secrets/`-ben · `none — <a felhasználó utasítása, dátum>` = a Sonar-réteg kimarad — csak kifejezett utasításra, és ez látszik a riportban)_
- **Az adatok helye:** `.alespec-env/sonar.env` (`SONAR_MODE`, `SONAR_HOST`, `SONAR_PORT`, `SONAR_SCHEME`, `SONAR_PROJECT_KEY`, `local` módban `SONAR_CONTAINER`, `SONAR_VOLUME`) — a `local` módé az `sonar_common.py init-local --project-key <kulcs>` írja (szabad portot választ a 9100–9399 tartományból). A sorrend: környezeti változó → `.alespec-secrets/` → `.alespec-env/`.
- **Projekt-kulcs és cím:** a `sonar` sor parancsában a `{sonar_key}` és a `{sonar_url}` helyőrző áll — a `static-checks.py` a futás módja szerint tölti ki, és a `sonar-gate.py` ugyanabból a szabályból képzi a címet és a kulcsot. A fejlesztő gépén (mindkét ciklus-módban) a kulcs ciklusonként külön: `<projekt-kulcs>-cycle-NN`, a cím `local` módban `http://127.0.0.1:<SONAR_PORT>`, `remote` módban a `.alespec-env/` címe; a `Sonar mode in CI: remote` futás a CI környezetének címével és **állandó** kulcsával (`SONAR_PROJECT_KEY`, utótag nélkül) **PR-elemzést** végez. A ciklus lezárása a keret konténerén (`local`) törli a ciklus kulcsát.
- **Az „új kód” mérése `local` módban:** a ciklus első elemzése előtt egy alap-scan fut a ciklus kiinduló állapotán (a fő ággal közös pont, önálló helyi klónban), és minden scan `-Dsonar.scm.disabled=true`-val és rögzített `sonar.projectVersion`-nel fut — mindhármat a `static-checks.py` adja a `sonar` sorhoz, a projekt parancsába nem kell beírni. Így az „új kód” pontosan a ciklus változása; a tár tartós, ezért az alap-scan ciklusonként egyszer fut.
- **Scanner futtatás:** a parancs a `## Statikus és biztonsági ellenőrzések` lista `sonar` sorába kerül, szó szerint — például:
  - TypeScript/JavaScript: `podman run --rm --network=host -v ".:/usr/src" -e SONAR_TOKEN docker.io/sonarsource/sonar-scanner-cli -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}` _(SELinuxos gépen a kötet `":/usr/src:z"` legyen; a `local` konténer token nélkül fut, a `remote` szerver a `SONAR_TOKEN` változót olvassa — a token értéke sosem kerül a parancsba)_
  - Java (Maven): `mvn sonar:sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}` _(`remote` módban a token: `-Dsonar.token=$SONAR_TOKEN`)_
  - _a cím és a kulcs mindig helyőrző — a beírt cím (`-Dsonar.host.url=http://127.0.0.1:…`) a központi CI-ben a rossz szerverre elemezne, ezért ott a futás megáll; a szervezetet (`-Dsonar.organization`) és a PR-elemzés kapcsolóit a `static-checks.py` maga fűzi hozzá_
  - _(további nyelvek: scanner parancsot a projekt struktúrájához igazítva tölts ki)_
- **Sonar mode in CI:** `n/a` _(a központi CI-ben futó PR-kör; csak `SDD mode: centralized` mellett, ott kötelező: `remote` = egy távoli szerver (SonarCloud vagy céges SonarQube) — **minden adata a CI-platformon él, nem a repóban**: a `SONAR_HOST_URL`, a `SONAR_PROJECT_KEY` és (ha a szerver kéri) a `SONAR_ORGANIZATION` változó, a `SONAR_TOKEN` titok; a `.alespec-env/` itt nem számít, a kulcs állandó, az elemzés PR-elemzés · `local` = a CI a keret konténerét indítja a futtatón (podman vagy docker-in-docker és hálózat kell; a friss konténeren az alap-scan minden futásban lefut) · `none` = a PR körében a Sonar kimarad · `undecided`; minden más esetben `n/a`. A két mező független: `Sonar mode in cycle: local` mellett is lehet `remote`)_
- **Scanner-beállítások helye:** _(hol élnek a projekt-specifikus scanner-beállítások — `build.gradle` `sonar { }`, `sonar-project.properties`, `pom.xml`, vagy a scanner-parancs kapcsolói —, a fájl megnevezésével)_
- **Speciális beállítások:** _(kizárások, **a lefedettségi riport útvonala** — nélküle az alap Quality Gate `new_coverage` feltétele `0.0`-t lát, és egy valós ciklusban bukik —, Quality Gate / profil, nyelvi beállítások — mindegyik a forrásfájl megnevezésével; vagy `nincs`)_
- **Token:** csak `remote` módban; a változó neve `SONAR_TOKEN` _(a tokent SOHA ne írd ide és a `.alespec-env/`-be se — a fejlesztő gépén az értéke a `.alespec-secrets/` mappába vagy a környezetbe kerül, a központi CI-ben a CI-platform titkai közé)_
- **Quality Gate elvárás:** PASSED — a `07-validate` fázisban blokkol, amíg nem teljesül. A kaput a `sonar-gate.py` értékeli az API-ból (QG státusz + bukott feltételek + BLOCKER/CRITICAL/MAJOR findingek), nem a riport LLM-es elolvasásával
- **Sonar riport helye:** a validálási kör mappája — `specs/cycle-NN-<cycle-name>/test-report/validate/round-NN/sonar-report.md` (+ `.html`); automatikusan generálódik a validálás során, körönként külön (TR5). **A Sonar-riportot csak a `sonar-gate.py` állítja elő** (`--out`): saját Sonar-riport generátor nem kerül a riport-táblába, és a gépi tesztfuttatási táblába sem kerül Sonar-parancs

## Statikus és biztonsági ellenőrzések

_A validálás statikus lépése ebből a listából futtat — a fejlesztő gépén és a PR körében is ugyanebből; a pipeline csak a környezetet adja (futtatókép, hálózat, titkok env varban), a parancsot nem. Soronként egy ellenőrzés, a parancs **szó szerint**. A `Bukás` oszlop: `kilépő kód ≠ 0`, vagy a Sonar-elemzés sorában a `sonar-gate.py` küszöbei — ez a sor csak elindítja az elemzést, az ítéletet a `sonar-gate.py` adja. A parancsban a `{round}` helyőrző a validálási kör mappája (oda írhat riportot). A `Bukás` harmadik alakja a SARIF-küszöb: `sarif: <fájl> ≥ <súlyosság>` (`low` · `medium` · `high` · `critical`) — a küszöb feletti találat tételenként a kör bukott eleme, az alatti csak a riportba kerül. A `Fázis` oszlop (`implement`, `validate`, vesszős felsorolás) mondja meg, ki futtatja: az `implement` sort a `06` a fázis végén (csak gyors, szerver nélküli ellenőrzés: lint, típus-ellenőrzés, gyors titok-szkenner), a `validate` sort a validálás; a `sonar` sor és a nehéz szkennerek csak `validate`. Ha a projektnek nincs ilyen ellenőrzése, a tábla maradjon üresen — ez kimondott válasz._

| Ellenőrzés | Parancs | Bukás | Fázis |
|---|---|---|---|
| sonar | `<a Sonar-scanner parancsa, a fenti Sonar-szekció szerint>` | `sonar-gate.py` küszöbei | validate |
| lint | `<a lint parancsa>` | kilépő kód ≠ 0 | implement, validate |
| függőségek | `<a függőség-szkenner parancsa, pl. npm audit --audit-level=high>` | kilépő kód ≠ 0 | validate |
| semgrep | `<pl. podman run --rm -v "$PWD:/src" docker.io/semgrep/semgrep semgrep scan --config auto --sarif -o /src/{round}/semgrep.sarif>` | `sarif: {round}/semgrep.sarif ≥ high` | validate |

## Kockázatok és ismert korlátok

_Projekt szintű technikai korlátok, elfogadott POC határok._

<!-- ANCHOR:BD11-vcs-kerdes -->
*„Van a projektben verziókezelő (git)? Ha nincs, tervezel-e bevezetni?"*

<!-- ANCHOR:BD11-nincs-vcs-flag -->
„NINCS verziókezelő (se GIT, se más), és nem is lesz."

<!-- ANCHOR:statikus-ellenorzes-kerdes -->
*„Milyen statikus és biztonsági ellenőrzések fussanak minden validálásban (a fejlesztő gépén és a PR körében is ugyanezek)? Például a Sonar-elemzés, lint, típus-ellenőrzés, függőség- és titok-szkenner — mindegyikhez a **szó szerinti parancsot** kérem, és hogy mi számít bukásnak. Ha egy sincs, mondd ki: akkor a lista üresen marad."*

<!-- ANCHOR:sonar-interju -->
*„A Sonarról egyenként kérdezek: (1) **Ki kezeli a Sonar szervert?** Ha van **központi szerver**, vagy a gépeden tartósan fut egy saját, tokenes Sonar, az `remote`: kérem a címét (host, port, `http` / `https`) és a token env-változójának nevét — a token értékét a `.alespec-secrets/`-be teszed, nem nekem mondod. Ha nincs ilyen, **a keret kezeli** (`local`): a projektnek saját, címkés konténere lesz, tartós tárral, csak a gépedről elérhetően, token nélkül — a validálás indítja és állítja le. Ha kifejezetten egy tartós, tokenes helyi Sonart kérsz, amelyet nem a keret indít, azt most létrehozom, és `remote`-ként vesszük fel. (2) Hol élnek a **scanner-beállítások** (`build.gradle` `sonar { }`, `sonar-project.properties`, `pom.xml`, vagy a scanner-parancs kapcsolói)? (3) Van-e **speciális beállítás** — kizárás, a lefedettségi riport útvonala (enélkül az új kód lefedettségi feltétele bukik), Quality Gate / profil, nyelvi beállítás?"*

_`local` módban a válasz után: `python3 <platform-scripts-mappa>/plugins/command/sonar/hooks/sonar_common.py init-local --project-key <kulcs>` (szabad port, a `.alespec-env/sonar.env`), majd `python3 <platform-scripts-mappa>/plugins/command/sonar/hooks/sonar_common.py ensure-local conventions.md` próbaként (a végén `stop-local`). Ha a gépen már áll egy **címke nélküli** Sonar-konténer (például egy régi, kézzel indított `sonarqube`), azt a keret soha nem indítja, nem állítja le és nem törli — legfeljebb felajánlod, hogy `remote`-ként, tokennel használjuk. Ha a projekt **címkés** konténere hitelesítést követel, `local` módban nem használható: kérdezd meg, törölheted-e (a kötettel együtt), vagy legyen `remote`. Ha a választott port foglalt, a `init-local` másikat választ. **A régi alak** (`Sonar mode: central`, a Sonar címe a `conventions.md`-ben, a régi `secrets/` mappa) átvezetése ugyanitt: `central` → `remote`, az adatok a `.alespec-env/sonar.env`-be, a titokfájlok a `.alespec-secrets/`-be — a titkok tartalmát nem olvasod._

<!-- ANCHOR:biztonsagi-szkenner-kerdes -->
*„A Sonar mellett fusson-e további biztonsági ellenőrzés? A projekt stackje alapján ezeket ajánlom (mind választható, a parancs lehetőleg konténerből, hogy ne kelljen telepíteni): <a stackhez illő lista — függőség-sebezhetőség: `npm audit` / OWASP Dependency-Check / `trivy fs` · SAST: `semgrep` · titok-szkenner: `gitleaks` · konténer-image: `trivy image`>. Amelyiket kéred, ahhoz a bukási küszöböt is megkérdezem (SARIF-nál a súlyosság: `high`, `critical` …)."*

<!-- ANCHOR:sonar-ci-kerdes -->
*„A PR köre a központi CI-ben fut. Milyen Sonar fusson ott? (a) **`remote`** — egy távoli szerver (SonarCloud vagy céges SonarQube): a címét, a projekt-kulcsát és a tokenjét **a CI-platformon** állítod be, nem a repóban; a CI a PR-t elemzi, a fő ág elemzése érintetlen. (b) **`local`** — a CI a keret Sonar-konténerét indítja a futtatón (podman vagy docker-in-docker és hálózat kell; a friss konténeren az alap-scan minden futásban lefut). (c) **`none`** — a PR körében a Sonar kimarad. Az ajánlásom: <ha van távoli szerver — a ciklus-mező `remote`-ja, vagy egy SonarCloud-projekt —, `remote`; ha nincs, és a ciklus-mező `local`, `local`; különben `none`>."*

<!-- ANCHOR:sonar-ci-remote-teendo -->
_`remote` válasznál a teendő a CI-platformon (a tokent nem kéred el, nem írod és nem olvasod). GitHubon: *Settings → Secrets and variables → Actions* — a **Variables** fülön a `SONAR_HOST_URL` (például `https://sonarcloud.io`), a `SONAR_PROJECT_KEY` és, ha a szerver kéri (SonarCloud), a `SONAR_ORGANIZATION`; a **Secrets** fülön a `SONAR_TOKEN`. A workflow job `env:` blokkjába ezt a négy sort kell tenni (a minta-pipeline már tartalmazza):_

```yaml
      SONAR_HOST_URL: ${{ vars.SONAR_HOST_URL }}
      SONAR_PROJECT_KEY: ${{ vars.SONAR_PROJECT_KEY }}
      SONAR_ORGANIZATION: ${{ vars.SONAR_ORGANIZATION }}
      SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
```

_A SonarCloud-projekten az automatikus elemzést ki kell kapcsolni (a CI-ből futó elemzés mellett nem mehet). A hiányzó változót a CI-belépő a drága ágens-futás előtt a nevével és a helyével jelzi._

<!-- ANCHOR:teszt-stack-kerdes -->
*„A javasolt teszt stack: <default>. Megfelelő, vagy mást szeretnél?"*

<!-- ANCHOR:TR3-riport-kerdes -->
*„Milyen riportot generál a teszt-eszközötök, és milyen paranccsal? (pl. Allure HTML, Playwright HTML report, pytest-html, JUnit XML, coverage) — ez minden ciklusban bekerül a `specs/cycle-NN-<name>/test-report/` mappába — körönkénti almappákba —, és a validálás determinisztikus kapuval ellenőrzi a meglétét."*

<!-- ANCHOR:KT1-futtatas-kerdes -->
*„Milyen teszt-kategóriákra bomlik a projekt tesztkészlete (pl. `unit`, `rest-e2e`, `ui`, `coverage`), melyik kategóriát milyen **szó szerinti paranccsal** futtatom le a teljes projektre, és hol vannak a kategória tesztfájljai (glob)? Ezt a cikluson kívüli futtatás (`/as-run-tests`) és a teszt-leltár felderítése használja — a ciklus-szintű futtatást továbbra is a `plan.md` táblája adja."*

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
*„Ha az ale-spec keret ebben a projektben elakad vagy rosszul viselkedik, a `/as-report-alespec-issue` elemzést ír róla — hova továbbítsuk a keret fejlesztőinek? Alapból issue egy GitHub-repóban (`alespec-repo`) — melyikben (a címe; üresen a keret saját repója)? A küldéshez egy, csak erre a repóra szóló token kell (`Issues: Read and write`), amit te írsz a `.alespec-secrets/alespec-issue.env` fájlba, vagy a bejelentkezett `gh`; lehet Jira (`jira`), egy saját parancs (`command`), vagy csak helyben (`helyben`). És mi legyen a projekt rövid kódja (pl. `ACME-PAY`) — ebből látszik, honnan jött a jelentés?”*

<!-- ANCHOR:VS1-verzio-kerdes -->
*„Milyen verzión áll most a termék? **Új projektnél `0.0.0`** — még semmi nincs leszállítva, az első ciklus merge-e `0.1.0`-t ad. Ha a keret egy **élő termékre** kerül, a mostani verziót add meg (pl. a `pom.xml`-ből: `2.3.1`) — különben az első merge visszaléptetné a natív verziót. És van-e **natív verzió-fájl** (`pom.xml`, `package.json`, `.csproj`, `gradle.properties`), amit a `VERSION`-nel együtt kell léptetni? Ha igen, milyen paranccsal (a `{version}` helyőrző az új verzió)?"*

<!-- ANCHOR:CS6-ertesites-kerdes -->
*„Ha a PR köre megáll, vagy javítás után zöldre zár, **hogyan értesüljön róla a fejlesztő**? (`slack` / `teams` / szabad `command` / `none`.) A titok soha nem kerül a `conventions.md`-be — csak a környezeti változó NEVE. A `none` legitim válasz egyszemélyes projektben, de **kimondott** válasz legyen, ne hallgatás."*

<!-- ANCHOR:zaro-uzenet -->
   **A záró üzenet:** a fázis saját mondata, utána a `phase-close.py` kimenete — futtasd, és **szó szerint** add tovább; utána semmi. A script a commit sorát, a következő lépés leírásának linkjét, a `/clear` felszólítást és a parancsot adja, ebben a sorrendben:

   > *"A projekt konvenciók rögzítve. Megkezdhető a ciklusok kezelése."*

   ```bash
   python3 <platform-scripts-mappa>/phase-close.py --phase 00 --result pass
   ```

   _Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben:_
   > `Commit: <azonosító> — <üzenet>`
   > <doc-link:`/as-add-cycles`|skills-and-agents#as-add-cycles>
   > *A következő fázis indítása előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:*
   > ```
   > /as-add-cycles
   > ```
