# CICD

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

> **⚠ Állapot: a lánc ÉPÜL.** Ez az oldal a **megtervezett** működést írja le, és megjelöli, mi készült el belőle. Ami ma él: a `.ci/` mappa, a telepítő központosított módja, a `ci-run-skill.sh` adapter a ciklus-feloldással, a `ci-run-review-merge.sh` belépő és a `ci-status.sh` pipa — ez utóbbi kettő **helyben, eldobható repóban mérve**, valódi CI-futtatón még nem. Ami **még nem**: a pipeline-minták. A keret elve, hogy kipróbálatlant nem ígérünk, de nem is hallgatunk el — ezért minden szakasz elején ott a jelölés.
>
> | rész | állapot |
> |---|---|
> | `.ci/` fájlosztály · a CI-ágens build-time bedrótozása · telepítő-flagek | ✅ **kész** |
> | `ci-run-skill.sh` adapter (egy skill futtatása + kapuk + ciklus-feloldás a PR diffjéből) | ✅ **kész** |
> | `ci-run-review-merge.sh` (a PR körének belépője) · `ci-status.sh` (a pipa) | ✅ **kész, GitHubra** — helyben mérve (eldobható repó, `gh`-csonk); **valódi CI-futtatón még nem futott** |
> | a Sonar a PR körében: plugin-példányok (`sonar-local` a fejlesztő gépén, `sonar-remote` a központi CI-ben), a `validate_scan` ponton | ✅ **kész** — mindkét plugin maga dönti el, hol fut (`skip_in_ci` / `only_in_ci`); a CI az ágens előtt ellenőrzi a bekapcsolt `command` példányokat (`plugin-run.py --preflight`); a `sonar-remote` a CI-ben a job környezetéből olvas |
> | GitHub Actions és Azure Pipelines minta | 🚧 **under development** |
> | a PR-kezelés Azure DevOps-on (`09a` PR-nyitás, `09b` beolvasztás) | 🚧 **under development** |

---

## Mi a központosított SDD

A keretnek **két üzemmódja** van, és a határvonal egyetlen ponton húzódik: **a PR feladásánál**.

A [gyakorló mód](installation.md#gyakorló-mód---training-mode) (`--training-mode`) központosítottan csak a szabály alapú úton (`--ci-agent none`) választható: ott az ale-spec nem fut a CI-ben; CI-ágenssel a telepítő megáll, a CI mindig a teljes validálást futtatja.

**Izolált úton** minden a fejlesztő gépén fut, a beolvasztásig. **Központosított úton** a fejlesztő a `/as-create-pr` fázissal egyetlen push-sal felküldi az ágat (a generált ciklus-státusz a push előtt commitolva) és megnyitja a PR-t — így a PR megnyitása egy kört indít —, **és ott megáll**. A roadmapban a ciklus már a PR-ben lezárul (`✅`), így a beolvasztás a lezárt roadmapot viszi a fő branch-re. A ciklus a beolvasztással zárul; utána a fejlesztő gépén az `/as-finish-pr` veszi észre: megkérdezi a szolgáltatótól, beolvadt-e a PR, behozza a fő branch-et, és a következő lépést adja (hibajavító ciklus végén a felfüggesztett ciklus folytatását). Innen a fő branch behozása, a validálás (javító hurokkal), a bizonyíték és a zöld pipa **ember nélkül**, a CI/CD-ben fut; a PR-t a zöld pipa után **az ember olvasztja be** a szolgáltatónál — a CI nem olvaszt be. A **PR nélküli** ágon nincs CI-kör: ott a ciklus a teszt-környezetre telepítéssel és a dev-teszttel zárul (`as-merge-deploy-test`) — ez az oldal a PR-es ágat írja le.

Amit a két üzemmód **nem** változtat: a `00`–`08` fázisok, az artefaktumok, a kapu-scriptek és a bizonyíték-logika azonos. A központosított út nem egy másik folyamat, hanem **ugyanannak a folyamatnak egy másik futtatási helye**.

> **Az `SDD mode` mező LEÍRÓ, nem vezérlő.** Az értéke a telepítésből jön: a `/as-project-setup` nem kérdezi, hanem a `.ci/` mappából írja (van → `centralized`, nincs → `isolated`; más üzemmódhoz újratelepítés kell, a másik `--sdd-mode`-dal). A `conventions.md`-ben áll, hogy a fejlesztő tudja, melyik úton dolgozik a projekt — de futásidőben **egyetlen script és egyetlen skill sem ágazik el rajta**. Hogy melyik ciklusvég-skill fut, azt a `PR submission` mező dönti el; hogy van-e `.ci/` a projektben, azt a **telepítés**; hogy fut-e CI-kör, azt az, hogy egy pipeline **meghívja-e** a belépőt. Ez a projekt dolga, nem a kereté.

> **Szabály alapú változat — a keret nem fut a CI-ben.** A telepítő a központosított válasz után megkérdezi, fusson-e az ale-spec a CI-ben (`--ci-agent none` = nem). Ilyenkor a fejlesztő oldala ugyanez (a `/as-create-pr` megnyitja a PR-t, és megáll), de a lenti lánc CI-része **nem fut**: a PR-t a szolgáltató szabályai viszik (kötelező reviewer, a projekt saját pipeline-ja, branch policy), és a beolvasztás után az `/as-finish-pr` zár. A `.ci/`-ben csak egy `README.md` áll (`CI_AGENT="none"`), belépő, CI-ágens és selftest nincs; a fő ág behozása, a verzió-léptetés, a PR körének validálása és a pipa sem — ha kell, a projekt saját pipeline-ja végzi. A részletek: [Telepítés](installation.md#a-ciklusvég-üzemmódja-és-a-ci-ágens).

Az SDD **a PR beolvasztásáig tart**. A merge után a keret nem ír több ciklus-fájlt: a ciklus lezárul, az ága törölhető. A dev-környezetbe telepített, valódi e2e kör a **projekt CI/CD-jének** ettől független eseménye, a kereten kívül — nem érinti a ciklust (lásd lent, [A pipeline-minták](#a-pipeline-minták) alatt a teszt-menedzsmentről szóló részt).

---

## A lánc végig

A `/as-create-pr` GitHubon a `gh` CLI-vel nyitja a PR-t, ezért a fejlesztő gépén `gh` belépés kell: nélküle rögtön az elején, minden más munka előtt megáll, és megadja a parancsot (`gh auth login` egy új terminálban, utána újra a skill). A `GITHUB_TOKEN` környezeti változó felülírja a `gh` belépését — ha egy másik fiókhoz tartozik, vedd ki abból a terminálból. A `/as-create-pr` után a **PR feladása az indító esemény**. Onnantól három szereplő van, és mindegyik mást dönt el.

**A spec / terv külső review-ja nem indít PR-kört.** A tervezés közben kért review PR-je (`/as-external-review-create`, forrás `<a ciklus ága>--review-<fázis>`, cél a ciklus ága) nem a ciklus PR-je: GitHubon a minta `branches:` szűrője el sem indítja, GitLabon a job elindul (a *Pipelines must succeed* a pipeline nélküli MR-t sem engedné beolvasztani), és a futtató az elején zölden kilép.

```mermaid
flowchart TD
    classDef dev   fill:#e0f2fe,stroke:#2563eb,color:#1e293b;
    classDef ci    fill:#f3e8ff,stroke:#8b5cf6,color:#1e293b;
    classDef prov  fill:#dcfce7,stroke:#16a34a,color:#1e293b;
    classDef out   fill:#f1f5f9,stroke:#64748b,color:#1e293b;

    subgraph DEV["<b>🖥️ LOKÁLIS</b>"]
        D1["02–08 fázisok<br/><i>spec · terv · tasks · analyze<br/>implementálás · validálás · doc-sync</i>"]:::dev
        D2["<b>/as-create-pr</b> (09a)<br/>ág felküldése + PR megnyitása"]:::dev
        D3(["itt MEGÁLL<br/><i>a ciklus még nyitott</i>"]):::out
        D1 --> D2 --> D3
    end

    subgraph CI["<b>⚙️ CI/CD</b>"]
        C1["a pipeline KLÓNOZ és TELEPÍT<br/><i>projekt + alespec + install.sh</i>"]:::ci
        C2["<b>.ci/ci-run-review-merge.sh</b><br/>a PR körének egyetlen belépője"]:::ci
        C3["a fő branch behozása → validálás<br/><i>javító hurokkal</i>"]:::ci
        C4["a BIZONYÍTÉK commitolása<br/>és push a PR-ágra"]:::ci
        C5["a PIPA kiírása API-n<br/><b>alespec/review-and-test-runner</b>"]:::ci
        C1 --> C2 --> C3 --> C4 --> C5
    end

    subgraph PROV["<b>🔀 SZOLGÁLTATÓ</b>"]
        P1{"a branch policy dönt:<br/>megvan MINDEN kötelező pipa?"}:::prov
        P2(["az EMBER beolvasztja<br/><i>a PR-en, a zöld pipa után</i>"]):::out
        P3(["VÁR — magától nem megy tovább"]):::out
        P1 -- "igen" --> P2
        P1 -- "nem" --> P3
    end

    D3 -. "a PR feladása<br/>az INDÍTÓ ESEMÉNY" .-> CI
    C5 --> PROV
```

**A három sáv:** **lokális** — a fejlesztő gépe, a `00`–`09a` fázisokkal · **CI/CD** — ember nélkül fut, a PR feladásától · **szolgáltató** — a branch policy, ami a beolvaszthatóságot kimondja, és ahol az ember a zöld pipa után beolvaszt.

**A lényeg három mondatban.** A **validálás** (benne a review) ágens dolga, mert ítélet kell hozzá. A **folytatásról** determinisztikus kapu dönt, nem az ágens. A **beolvaszthatóságról** a szolgáltató policy-je, a **beolvasztásról** az ember dönt — nem a keret.

Ez utóbbi nem stíluskérdés. Ha a `conventions.md` mondaná meg, hogy „nem kell emberi jóváhagyás", a szerver viszont megkövetelné, a lánc **minden ciklusban az utolsó lépésnél bukna** — a legdrágább ponton. Ezért a keret nem dönt a policy helyett: **megkérdezi**.

---

## A PR köre — a validálás

A körben **egyetlen minőségi szerep** fut, egyetlen checkouton (a PR forrás-ágán): a **validálás**. Ugyanaz a skill, mint a fejlesztő gépén (`as-validate`, quick-flow ciklusban `as-validate-quick-flow`), ugyanazokkal a tesztekkel, statikus ellenőrzésekkel és kódreviewval — csak más mappába ír: a `test-report/pr-validate/` alá, körönként `round-NN/` almappákkal. A validálás **javító hurokkal** fut: ha a review vagy egy teszt bukik, a javító ágens kijavítja, és a kör újra lefut. Ember csak akkor kell, ha a hiba három javítási kísérlet után sem szűnik meg, vagy eleve nem javítható.

| lépés | mikor fut | mit néz | ki futtatja |
|---|---|---|---|
| **a fő branch behozása** | a validálás **előtt** | a ciklus ágába behozza a friss fő branch-et, és lépteti a verziót | determinisztikus scriptek |
| **validálás** | a behozás **után** | a fő branch-csel **egyesített** kódot: gyors tesztek, statikus ellenőrzések és kódreview, nehéz tesztek, DoD-kapu, a tesztek átnézése | az **ágens** (`ci-run-skill.sh as-validate`), a kapuk verdiktjével |

A sorrend **fail-fast**: ha a gyors tesztek bukik, a drága lépések el sem indulnak. Ha a helyi validálás zöld teljes köre már ugyanerre a kódra szól, a CI-kör **ki is hagyható** — lásd lent. **Segédkód-ciklusban** (a ciklus csak tesztelési segédkódot változtatott, a `conventions.md` `## Tesztelési segédkód` táblája szerint) a verzió nem lép, és a PR köre ugyanúgy segédkód-kört futtat, mint a fejlesztő gépén: csak a gyors tesztek, statikus réteg, kódreview és nehéz tesztek nélkül ([Konvenciók](conventions.md#tesztelési-segédkód-ami-nem-a-termék)).

**A dev-környezetre a PR köre nem telepít.** Ha a projekt a validálásban dev deployt kér (`conventions.md`: `Dev deploy a validálásban: yes`, `Dev deploy útvonala: all`), az a fejlesztő gépén, a helyi validálásban fut; a PR körének validálása a lépést kimondott kimaradással írja a kör `results.json`-jába, és nem telepít.

**A próba-telepítés a PR körében.** Ha a ciklus a telepítést érinti, a validálás teljes köre — ugyanúgy, mint a fejlesztő gépén, de **a terv kipróbálási döntésétől függetlenül** (a terv `Telepítés kipróbálása a validálásban: nem` döntése csak a fejlesztő gépén futó validálásra szól) — a projekt hookjával (`.alespec-hooks/sandbox.sh`) egy **próba-célba** telepít és smoke-tesztel, `AS_CI_RUN=1` mellett (a hook ebből tudja, hogy CI-ben fut; ha a CI más próba-célt ér el, mint a fejlesztői gép, azt a hook dönti el). A hook `1`-es kódja a kör bukása, és a javító hurokba megy; a `4`-es (a próba-cél nem érhető el) környezeti hiba — a PR köre megáll, emberi döntés; a `3`-as (a váz) kimondott kimaradás, és a helyi, a telepítéshez hasonló próba véd; ismeretlen kód → `exit 2`. A futtatónak el kell érnie a próba-célt, és a hook titkait env varként kell kapnia. **A merge utáni, valódi dev-telepítés továbbra is a projekt CI/CD-jéé.** A kihagyás (`pr-round.py skip`) telepítést érintő ciklusnál csak akkor érvényes, ha a helyi zöld teljes kör próba-telepítése valóban lefutott — a `package-smoke`-kal helyettesített nem elég. A hook szerződése: [conventions.md — a próba-telepítés és a hook](conventions.md#a-próba-telepítés-és-a-alespec-hookssandboxsh).

A végén **egyetlen gépi pipa** kerül a PR-re:

```
alespec/review-and-test-runner    ✓ / ✗
```

**Miért egy és nem kettő.** Mert két pipa körkörösségbe futna: a tesztek pipája kellene a beolvaszthatósághoz, de a tesztek csak akkor indulhatnának, ha a PR már beolvasztható. Egy közös pipa ezt megszünteti — és ez teszi lehetővé, hogy **a pipa a bizonyíték UTÁN kerüljön ki**. Az ára, kimondva: a PR felületén nem látszik külön, melyik fele bukott; a riport, a job-log és a PR-komment viszont megmondja.

> **A CI-kör FORMÁLIS biztonsági kapu, nem az elsődleges minőségi kapu.** A fejlesztő gépén ugyanez a validálás már lefutott, és `PASS` csak zöld teljes körből adható (termék-változás nélküli ciklusban zöld segédkód-körből). Ha a ciklus ága a helyi validálás előtt a friss fő branch-csel szinkronban volt, a CI-kör nem talál újat — rendes körülmények között tehát **nem javít és nem buktat**. Az ellen véd, amikor a fejlesztő a validálást nem futtatta le, a riportot kézzel írta tisztára, vagy a fő branch közben továbbment, és a behozott kód más eredményt ad. Ha mégis javítania kell, az azt jelzi, hogy a helyi validálás hiányos volt. Részletek: [Az önjavító hurkok](self-healing-loops.md).

### A három CI-script

A telepítő három scriptet tesz a projekt `.ci/` mappájába; a pipeline közvetlenül csak kettőt hív.

| script | mit csinál | ki hívja |
|---|---|---|
| `ci-run-review-merge.sh` | a **PR körének belépője**: a PR-től a zöld pipáig, minden ellenőrzéssel, a bizonyítékkal, a pipával és a bukás-ággal | a pipeline, minden PR-eseményre |
| `ci-run-skill.sh` | **egy skill adaptere**: lefuttat egy skillt (a PR körében az `as-validate`-et) a telepítéskor bedrótozott ágenssel, és a verdiktet a determinisztikus kapuktól veszi, nem az ágenstől | a `ci-run-review-merge.sh` (a validálás, a ciklus feloldása); a pipeline csak a `--selftest`-re és a `--resolve-cycle`-ra |
| `ci-status.sh` | a **gépi pipa** (`alespec/review-and-test-runner`) egy commiton, a szolgáltató API-ján át | a `ci-run-review-merge.sh` (idempotencia, zöld pipa, bukás-ág); a pipeline `always()` ága |

A hívási lánc: a pipeline → `ci-run-review-merge.sh` → `ci-run-skill.sh` és `ci-status.sh`; és ha a fő script elszállt, a pipeline `always()` ága → `ci-status.sh failure --only-if-missing`. Mindhárom ugyanazt a környezetet olvassa; a több script által olvasott változó leírása egy helyen, a `ci-run-review-merge.sh` táblájában áll.

### A `ci-run-review-merge.sh` belső működése

A PR körének **egyetlen belépője**. A szerződése egy mondatban: *a PR-ből kiindulva végigviszi a ciklusvéget — a fő branch behozása, validálás javító hurokkal, bizonyíték, pipa, a roadmap lezárása —, és bárhol megállva **nyomot hagy, lefuttatja a kör záró pontját (`after_merge`), és megáll**.* **Nem olvaszt be:** a zöld pipa után a PR-t az ember olvasztja be a szolgáltatónál.

```
.ci/ci-run-review-merge.sh [--cycle <út>] [--dry-run] [--local]

  exit 0 = zöld   (minden gépi kapu zöld, a pipa kint van — beolvasztásra vár)
  exit 1 = bukás  (a validálás bukott: elfogyott a három javítási kísérlet, vagy a
                   forkos PR-en javítás nélkül bukott — bizonyíték a lemezen)
  exit 2 = emberi döntés kell (nem javítható eset: merge-ütközés,
           környezet-hiba, szerződés-gyengítés, drift-javaslat — tartalmi
           változás a spec-ben vagy a tervben —, a drift-korlát, nyitott
           *-questions.md, visszatérő hiba, másik ciklus bukása; a generált
           dokumentáció kapuja; hiányzó előfeltétel)
```

#### Paraméterek és környezeti változók

**Kapcsolók.**

| kapcsoló | mit csinál | alapérték | példa |
|---|---|---|---|
| `--cycle <út>` | a lezárandó ciklus mappája | a PR diffjéből oldódik fel (`ci-run-skill.sh --resolve-cycle`: pontosan egy `specs/cycle-*/` mappa változhat; beolvadt PR-en az ág nevének `cycle-NN` számából) | `--cycle specs/cycle-07-login` |
| `--dry-run` | lefuttatja az előkészítés ellenőrzéseit és minden előfeltételt, kiírja a tervet és a kihagyás mostani feltételét, aztán kilép — ágens, push és pipa nélkül | ki | `--local --dry-run` |
| `--local` | ugyanaz a kör a fejlesztő gépéről, a tokenek helyett a gép saját `gh`- és ágens-bejelentkezésével (lásd a [Titkok](#titkok) alatti *Lokális mód* táblát) — és két plusz őrrel: tiszta munkafa, és az ág nem jár az origin előtt | ki (a CI-futás) | `--local` |
| `-h`, `--help` | kiírja a használatot | — | exit `2` |

**Környezeti változók.** „A futtatótól” = az az érték, amelyet a pipeline a job `env:` blokkjában ad (a minta-pipeline-okban mind benne van); `--local` alatt a legtöbbet a gépből vezeti le.

| változó | mire való | kötelező | alapérték | honnan jön (GitHub · Azure · `--local`) |
|---|---|---|---|---|
| *a PR azonosítása* | | | | |
| `AS_BASE_REF` | a PR cél-ága — a behozott fő ág, a ciklus-feloldás alapja | nem | `origin/HEAD`, majd `main` | `github.base_ref` · `System.PullRequest.TargetBranch` · a PR alapága a `gh pr view`-ból |
| `AS_HEAD_REF` | a PR forrás-ága — a checkout, a bizonyíték push-olása, a pipa; ha `--review-02` / `--review-03a` / `--review-03b` végű, és a cél-ág (`AS_BASE_REF`) pontosan a végződés nélküli ág, a futtató egy sorral és `exit 0`-val kilép (a spec / terv külső review-ja) | leválasztott HEAD mellett | az aktuális ág | `github.head_ref` · `System.PullRequest.SourceBranch` · az aktuális ág |
| `AS_HEAD_SHA` | a forrás-commit az indításkor — ha az ág azóta továbblépett, a futás kimondja, és a frissebb állapotot értékeli | nem | — | `github.event.pull_request.head.sha` · `System.PullRequest.SourceCommitId` · — |
| `AS_PR_ID` | a PR száma — a PR-komment, a `sonar-remote` példány PR-elemzése | **Azure-on**, és ha a CI-ben `sonar-remote` példány fut | GitHubon az ág-párból (`gh pr list`) — a belépő a plugin-példányok előellenőrzése előtt feloldja és exportálja | `github.event.pull_request.number` · `System.PullRequest.PullRequestId` · `gh pr list` |
| `AS_PR_FROM_FORK` | `true` / `false` — forkból nyitott PR: a validálás javítás nélkül fut, push és komment nincs | nem | a futtatóból | a GitHub esemény-fájl · `SYSTEM_PULLREQUEST_ISFORK` · `false` |
| `AS_PROVIDER` | `github` / `gitlab` / `azure` | nem | a telepítéskor bedrótozott `CI_PROVIDER` (`--git-provider`), aztán a futtatóból: `TF_BUILD` → azure, `GITHUB_ACTIONS` → github, `GITLAB_CI` → gitlab, különben `gh` + token → github | a futtató · a futtató · a bedrótozott `CI_PROVIDER`, ennek híján `github`, ha van `gh` |
| *titkok* | | | | |
| `GH_TOKEN` / `GITHUB_TOKEN`, `GITLAB_TOKEN`, `SYSTEM_ACCESSTOKEN`, az ágens kulcsa (`ANTHROPIC_API_KEY` / `CLAUDE_CODE_OAUTH_TOKEN`, `CURSOR_API_KEY`, `GEMINI_API_KEY`), a plugin-példányok configjában megnevezett titkok (például egy `webhook` példány `url_env`-je, egy `sonar-remote` példány `token_env`-je vagy a `SONAR_TOKEN`) | a szolgáltató, az ágens, a plugin-példányok | a szolgáltató és az ágens szerint; a példányoké, ha a példány a CI-ben fut | — | lásd a [Titkok](#titkok) tábláját és a *Lokális mód* tábláját |
| *a `sonar-remote` plugin (csak ha a projekt ilyen példányt köt be)* | | | | |
| `SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` | a `sonar-remote` példány CI-változói: a CI-ben felülírják a példány configjának címét, kulcsát és szervezetét — a plugin maga olvassa őket | ha a CI-ben `sonar-remote` példány fut, és a config nem adja (a szervezet, ha a szerver kéri) | a példány configja | CI-változók (`vars.*`) · pipeline-változók · — |
| *az ágens* | | | | |
| `AS_CI_ALLOWED_COMMANDS` · `AS_CI_ALLOWED_TOOLS` | a projekt saját parancsai az ágens engedélylistáján (`antigravity` `rules` módban · `claude-code`) — a `ci-run-skill.sh` olvassa | nem | — | a job `env:` blokkja |
| *felülbírálások* | | | | |
| `AS_PROJECT_ROOT` | a projekt gyökere | nem | a `.ci/` szülőmappája | — |
| `AS_SCRIPTS_DIR` | a kapu-scriptek mappája | nem | a bedrótozott ágens szerint keresve (`.claude/scripts`, `.agents/scripts`, …) | — |
| `AS_CONVENTIONS` | a `conventions.md` útja | nem | `conventions.md` | — |
| `AS_PYTHON` | a Python-értelmező | nem | `python3` | — |
| `AS_VALIDATE_TIMEOUT` | a teljes validálás időkorlátja másodpercben — a job időkorlátja legyen nagyobb | nem | `10800` (3 óra) | a job `env:` blokkja |
| `AS_CI_GIT_NAME` · `AS_CI_GIT_EMAIL` | a CI commitjainak szerzője (behozás, bizonyíték, roadmap — mind `[skip ci]`-vel) | nem | `alespec CI` · `alespec-ci@users.noreply.github.com` | — |

**GitLab-futtatón** (merge request pipeline) az `AS_HEAD_REF`, az `AS_BASE_REF` és az `AS_PR_ID` üresen a `CI_MERGE_REQUEST_SOURCE_BRANCH_NAME`, a `CI_MERGE_REQUEST_TARGET_BRANCH_NAME` és a `CI_MERGE_REQUEST_IID` értékéből jön; a forkból nyitott MR-t a `CI_MERGE_REQUEST_SOURCE_PROJECT_ID` és a `CI_MERGE_REQUEST_PROJECT_ID` eltérése jelzi, a futás linkje a `CI_PIPELINE_URL`. Az MR azonosítója `AS_PR_ID` nélkül a `glab mr list` (a forrás- és a cél-ág, minden állapot, a nyitott előre). A `--local` mód cél-ága GitLabon az MR-ből jön (`glab mr view <ág> -F json` → `target_branch`), GitHubon a PR-ből (`gh pr view`) — a szolgáltató szerint, nem aszerint, hogy melyik CLI van a gépen.

Egy változót maga a belépő állít, kézzel nem kell: az `AS_ENV_FROM_FILES`-t (mely változónevek jöttek a projekt fájljaiból). A titok-tárat és a `--local` bejelentkezéseit ez a referencia nem másolja át: a tábláik a [Titkok](#titkok) alatt állnak. Ahol ez a referencia és a script fejléc-blokkja eltér, a kód dönt.

**A lépések.** A script naplója és a hibaüzenetei rövid lépés-azonosítókkal hivatkoznak a lépésekre (a CI naplójában látott lépés-azonosítók: [Hibaelhárítás](troubleshooting.md#szójegyzék)); a lenti ábra is ezeket viseli. Mit csinál az egyes lépés:

| lépés | mit csinál |
|---|---|
| munkaterület | a pipeline checkoutjának átvétele (forrás-ág, teljes history) |
| telepítés | **a pipeline végzi**, a script csak ellenőrzi |
| PR-cél szűrő | a spec / terv külső review-jának PR-je (forrás `<a ciklus ága>--review-<fázis>`, cél pontosan a ciklus ága) → egy sor és `exit 0`, a ciklus feloldása, a token és az ágens ellenőrzése előtt — ágens, pipa, komment és értesítés nélkül; a `PR target branch` mezőt nem olvassa |
| előfeltételek | a drága lépés előtt — **elsőként** a `conventions.md` formátum-jelölője (`main-ahead-check.py --format-only`; régi vagy hiányzó jelölő `exit 2`, a teendővel: a fejlesztő gépén `/as-project-setup frissítés`, commit, push a PR ágára), utána az env varok (a **nevük**, sosem az értékük), a push-próba, a statikus ellenőrzések listája · a plugin-példányok előellenőrzése (`plugin-run.py --preflight`: minden bekapcsolt `command` példány `check`-je azokon a pontokon, amelyek a CI-ben futnak — a validálás három pontja, az `implement_check`, a `before_merge` és az `after_merge`; a hiányzó titkot a nevével és a teendővel jelzi; az `mcp` / `agent` példány itt kimarad, modell nélkül nem ellenőrizhető) · a próba-telepítés hookja: kitöltve / váz (a `ready` próba-telepítés mellett álló váz `exit 2`) · a `## Review and merge` még el nem döntött (`undecided`) mezője: a CI nem talál ki helyette értéket (nincs csendes `no`), hanem megáll — a mező nevével, ajánlással és a pótlás parancsával (`/as-project-setup review-and-merge`) |
| idempotencia | ha a zöld pipa már kint van a head SHA-n, a kör kész, beolvasztásra vár (`exit 0`); a CI saját, már bukott commitjára nem indul újra |
| a `before_merge` pont | a PR körének eleje: az idempotencia-ellenőrzés után, a fő branch behozása előtt, egyszer, modell nélkül (`plugin-run.py --point before_merge --no-model`); megállásnál a kör a bukás-ágon zár (az `after_merge` a megállás ágán, piros pipa); `--dry-run` alatt nem fut |
| a fő branch behozása | egyesítés a ciklus ágába (`git merge`, nem rebase: a rebase force pusht kérne), a merge-commit `[skip ci]`-vel; ütközés → `exit 2` |
| verzió-léptetés | a `version-bump.py` fut a validálás **előtt**, hogy a kör azt mérje, ami landol; segédkód-ciklusban nincs léptetés (`VERSION_STEP=NONE`, egy naplósor), a `VERSION_PATHS` csak a nyom |
| validálás | a kihagyás döntése, különben `ci-run-skill.sh as-validate --folder pr-validate` időkorláttal és írás-hatókör kapuval; javítás után a generált dokumentáció kapuja · telepítést érintő ciklusnál a teljes kör próba-telepít a projekt hookjával (`AS_CI_RUN=1`), a terv kipróbálási döntésétől függetlenül |
| bizonyíték | commit + push a forrás-ágra `[skip ci]`-vel; ha a feltolandó fej-commit nem hordozza (egy ágens a keret commit-scriptjét megkerülve commitolt), a push előtt egy üres `[skip ci]` commit kerül rá |
| pipa | zöld pipa a friss head SHA-ra |
| a roadmap lezárása | a roadmap sora `✅`-t kap, frissül a `cycle-status.md`: commit + push a forrás-ágra `[skip ci]`-vel, a zöld pipa az **új** head SHA-ra is kikerül — a lezárás a PR része |
| a kör vége | az `after_merge` pont (a PR körének zárása, lent), majd `exit 0` a zöld pipával — **beolvasztás nincs**: a PR-t az ember olvasztja be a szolgáltatónál, a beolvaszthatóságot a branch policy mondja ki |
| bukás-ág | bármely megállás: a léptetés visszaállítása → bizonyíték → piros pipa → PR-komment a folytatással → az `after_merge` pont → `exit 1` vagy `2` |
| a PR azonosítása | `AS_PR_ID`, különben a forrás- és a cél-ág párja |
| vállalt duplikáció | a lépések sorrendje a `09b-merge` skillben is le van írva (lásd: [Korlátok és mért tények](#korlátok-és-mért-tények)) |
| a CI-belépők helye | a projekt gyökerének `.ci/` mappája |
| titkok | kizárólag env varból (lásd: [Titkok](#titkok)) |

```mermaid
flowchart TD
    classDef step  fill:#e0f2fe,stroke:#2563eb,color:#1e293b;
    classDef agent fill:#f3e8ff,stroke:#8b5cf6,color:#1e293b;
    classDef gate  fill:#fef3c7,stroke:#d97706,color:#1e293b;
    classDef fail  fill:#ffedd5,stroke:#ea580c,color:#7c2d12;
    classDef out   fill:#f1f5f9,stroke:#64748b,color:#1e293b;

    START(["PR feladás vagy új push a PR-ágra"]):::out

    subgraph PREP ["<b>① ELŐKÉSZÍTÉS</b>"]
        CE12["<b>CE1–CE2</b> · a pipeline checkoutjának és a<br/>telepített keretnek az ÁTVÉTELE<br/><i>forrás-ág · teljes history · .ci/ a helyén</i>"]:::step
        CE9{"<b>CE9</b> · van már zöld<br/>pipa erre a commitra?"}:::gate
        CEPRE["<b>CE-PRE</b> · előfeltételek<br/><i>a conventions.md formátuma és kötött mezői · tokenek és kulcsok ·<br/>plugin-példányok · hook · push-próba</i>"]:::gate
        CE12 --> CEPRE --> CE9
    end

    subgraph MRG ["<b>② A FŐ BRANCH BEHOZÁSA</b>"]
        CE4["<b>CE4</b> · egyesítés<br/><i>git merge origin/main · [skip ci]</i>"]:::step
        G4{"merge-ütközés?"}:::gate
        CE4B["<b>CE4/b</b> · verzió-léptetés<br/><i>version-bump.py — VERSION + szinkron-parancs</i>"]:::step
        CE4 --> G4
        G4 -- "nincs" --> CE4B
    end

    subgraph VAL ["<b>③ VALIDÁLÁS</b>"]
        SK{"kihagyható?<br/><i>a helyi zöld teljes kör<br/>ugyanerre a kódra szól</i>"}:::gate
        CE5["<b>CE5</b> · as-validate → pr-validate/<br/><i>javító hurokkal, három javítási kísérlet</i>"]:::agent
        G5{"zöld, és az<br/>írás-hatókör rendben?"}:::gate
        SK -- "nem" --> CE5 --> G5
    end

    subgraph CLS ["<b>④ ZÁRÁS</b>"]
        CE6["<b>CE6</b> · bizonyíték<br/>commit + push a PR-ágra<br/><i>minden CI-commit [skip ci]</i>"]:::step
        CE7["<b>CE7</b> · PIPA kiírása API-n<br/><i>ci-status.sh success</i>"]:::step
        CE7b["<b>CE7/b</b> · roadmap ✅<br/>commit + push + pipa az új SHA-ra"]:::step
        CE6 --> CE7 --> CE7b
    end

    FAIL["<b>CE-FAIL</b><br/>① a léptetés visszaállítása<br/>② bizonyíték commit + push<br/>③ PIROS pipa · PR-komment<br/>④ after_merge pont (plugin-példányok)"]:::fail
    OK(["<b>exit 0</b><br/>a zöld pipa kint · a beolvasztás a PR-en az emberé"]):::out
    E12(["<b>exit 1</b> bukás /<br/><b>exit 2</b> emberi döntés kell"]):::out
    SKIP(["<b>exit 0</b><br/><i>a kör már le van futtatva, a pipa kint van</i>"]):::out

    START --> PREP
    CEPRE -- "hiányzik" --> E2PRE(["<b>exit 2</b><br/>az ágens nem indul"]):::out
    CE9 -- "nem" --> MRG
    CE9 -- "igen (újrafutás)" --> SKIP
    CE4B --> SK
    SK -- "igen: skipped.md" --> CLS
    G4 -- "van" --> FAIL
    CE4B -. "bukott szinkron → visszaállítva" .-> FAIL
    G5 -- "igen" --> CLS
    G5 -- "nem: kimerült / nem javítható" --> FAIL
    CE7b --> OK
    FAIL --> E12
```

**A négy szakasz:** **① előkészítés** — nem csinál semmit, csak ellenőriz · **② a fő branch behozása** — egyesítés, majd a verzió-léptetés (a validálás előtt — így a kör azt méri, ami landol) · **③ validálás** — az egyetlen ágens-lépés, javító hurokkal, vagy a kihagyás · **④ zárás** — bizonyíték, pipa, a roadmap lezárása; a beolvasztás a PR-en az emberé.

**Amit az ábra kimond** — ezek a félreértés-pontok:

- **a validálás az egyetlen ágens-lépés** — minden más determinisztikus; a bukás-ág sem ágenst hív;
- **a bukás-ág mindig hagy nyomot, és lefuttatja az `after_merge` pontot** (rajta például egy értesítő példányt) — nem csak kilép;
- **a pipa a bizonyíték-commit UTÁN kerül ki** — előbb bizonyíték, aztán verdikt;
- **a CI nem olvaszt be** — a kör vége a zöld pipa; a PR-t az ember olvasztja be, a beolvaszthatóságot a szolgáltató mondja meg;
- **a zöld pipa `exit 0`** — minden gépi kapu zöld, nincs hiba, a PR beolvasztásra vár;
- **minden CI-commit `[skip ci]`-t hordoz** (a behozás, a validáló skill fázis-commitja, a bizonyíték, a roadmap lezárása) — a GitHub a PR fej-commitjának üzenetét nézi, így a CI saját push-a nem indít új, jobok nélküli futást; a hurkot továbbra is az idempotencia töri meg. A `[skip ci]` a fej-commiton a repó **minden** workflow-ját kihagyja, a projekt saját CI-jét is;
- **az előkészítés nem csinál, hanem ellenőriz** — a klónozás és a telepítés a pipeline-é.

#### Lépésről lépésre

A fenti áttekintő a négy szakaszt mutatja; az alábbi ábra a script `main()`-jét követi, függvényről függvényre — minden ellenőrzést, minden kilépést és a bukás-ágba vezető minden utat. A szaggatott nyíl a bukás-ágba vezet; az a kilépés, amely nem megy át rajta (előkészítési hiba, hiányzó előfeltétel), közvetlenül van rajzolva.

```mermaid
flowchart TD
    classDef step  fill:#e0f2fe,stroke:#2563eb,color:#1e293b;
    classDef agent fill:#f3e8ff,stroke:#8b5cf6,color:#1e293b;
    classDef gate  fill:#fef3c7,stroke:#d97706,color:#1e293b;
    classDef fail  fill:#ffedd5,stroke:#ea580c,color:#7c2d12;
    classDef out   fill:#f1f5f9,stroke:#64748b,color:#1e293b;

    ARGS["<b>argumentumok</b><br/><i>--cycle · --dry-run · --local · -h → exit 2</i>"]:::step
    SEC["<b>load_secrets</b><br/><i>env var → .alespec-secrets/ → .alespec-env/</i><br/>a régi secrets/ alak → exit 2"]:::step
    CE1["<b>CE1</b> · ce1_workspace<br/><i>git munkafa teljes historyval · AS_HEAD_REF vagy az aktuális ág ·<br/>a távoli forrás-ág checkoutja · az AS_HEAD_SHA összevetve</i>"]:::step
    LG{"--local?"}:::gate
    LGUARD["<b>ce1_local_guard</b><br/><i>nincs commitolatlan követett változás ·<br/>a helyi ág nem jár az origin előtt</i>"]:::gate
    CE2["<b>CE2</b> · ce2_install<br/><i>.ci/ci-run-skill.sh · .ci/ci-status.sh · a scripts-mappa ·<br/>a kapu-scriptek · conventions.md</i>"]:::step
    BASE["<b>a cél-ág</b><br/><i>AS_BASE_REF → --local alatt gh pr view →<br/>origin/HEAD → main</i>"]:::step
    CYC["<b>resolve_cycle</b><br/><i>--cycle, vagy ci-run-skill.sh --resolve-cycle</i>"]:::step
    FORK["<b>detect_fork</b><br/><i>AS_PR_FROM_FORK → SYSTEM_PULLREQUEST_ISFORK →<br/>a GitHub esemény-fájl</i>"]:::step
    subgraph PRE ["<b>CE-PRE</b> · ce_pre — minden próba lefut, a bukott ✗ jelet kap"]
        P1["① a conventions.md formátum-jelölője és kötött mezői<br/><i>main-ahead-check.py --format-only</i>"]:::gate
        P2["② el nem döntött mező (Review and merge)<br/>③ PR submission: yes"]:::gate
        P3["④ a szolgáltató és a tokenje<br/><i>GH_TOKEN · GitLabon GITLAB_TOKEN · Azure-on SYSTEM_ACCESSTOKEN + AS_PR_ID ·<br/>--local alatt gh auth token / glab auth status</i>"]:::gate
        P4["⑤ az ágens kulcsa<br/><i>ANTHROPIC_API_KEY · CURSOR_API_KEY · GEMINI_API_KEY vagy a tokenfájl ·<br/>--local alatt claude auth status / agy models</i>"]:::gate
        P5["⑥ a statikus ellenőrzések listája<br/>⑦ a plugin-példányok előellenőrzése<br/><i>plugin-run.py --preflight — a command példányok check-je</i>"]:::gate
        P6["⑧ a próba-telepítés hookja <i>(run-tests.py --deploy-state)</i><br/>⑨ a push-próba <i>(git push --dry-run; forkon nem)</i>"]:::gate
        P1 --> P2 --> P3 --> P4 --> P5 --> P6
    end
    PREOK{"minden előfeltétel<br/>megvan?"}:::gate
    DRY{"--dry-run?"}:::gate
    PLAN(["a terv és a kihagyás feltétele<br/><b>exit 0</b>"]):::out
    CE9{"<b>CE9</b> · ce9_state<br/><i>ci-status.sh --query a head SHA-n</i>"}:::gate
    CE4["<b>CE4</b> · ce4_merge_base<br/><i>a cél-ág git merge-e [skip ci]-vel · roadmap-ütközés →<br/>roadmap-merge.py · más ütközés → pr-round.py describe</i>"]:::step
    CE4B["<b>CE4/b</b> · ce4b_version_bump<br/><i>version-bump.py</i>"]:::step
    subgraph VAL ["<b>CE5</b> · ce5_validate"]
        SKIP{"skip_decision<br/><i>pr-round.py skip</i>"}:::gate
        SNAP["write-scope-check.py --snapshot"]:::step
        RUN["<b>ci-run-skill.sh as-validate --folder pr-validate</b><br/><i>timeout AS_VALIDATE_TIMEOUT alatt · forkon --no-fix</i>"]:::agent
        VERD{"pr-round.py verdict<br/>zöld?"}:::gate
        SCOPE{"write-scope-check.py --compare<br/>a hatókörön belül?"}:::gate
        DOCS{"ce5_docs_gate<br/><i>javítás után: ds22-gate-check.py</i>"}:::gate
        SKIP -- "nem" --> SNAP --> RUN --> VERD
        VERD -- "igen" --> SCOPE
        SCOPE -- "igen" --> DOCS
    end
    CE6["<b>CE6</b> · secrets-check.py · cycle-status.py --write ·<br/>push_evidence <i>(commit + push a forrás-ágra; a [skip ci] nélküli fejre üres [skip ci] commit)</i>"]:::step
    PUSHED{"felment?"}:::gate
    MOVED{"a forrás-ág közben<br/>továbblépett?"}:::gate
    NOTE["javítás után: pr_comment"]:::step
    CE7["<b>CE7</b> · ci-status.sh success --sha HEAD"]:::step
    CE7B["<b>CE7/b</b> · ce7b_close_roadmap<br/><i>roadmap-close.py · commit + push · ci-status.sh success ·<br/>after_merge: plugin-run.py --no-model</i>"]:::step
    FAIL["<b>CE-FAIL</b> · ce_fail<br/>version-bump.py --restore · a bizonyíték push-olva ·<br/>ci-status.sh failure · pr_comment · after_merge --stopped"]:::fail
    TERM["<b>on_term</b><br/><i>TERM vagy INT a futás közben</i>"]:::fail
    E0(["<b>exit 0</b> · ce_done<br/>a zöld pipa kint · a beolvasztás a PR-en az emberé"]):::out
    E1(["<b>exit 1</b>"]):::out
    E2(["<b>exit 2</b>"]):::out
    EF(["<b>exit 1 vagy 2</b>"]):::out

    ARGS --> SEC --> CE1 --> LG
    LG -- "igen" --> LGUARD --> CE2
    LG -- "nem" --> CE2
    CE2 --> BASE --> CYC --> FORK --> PRE --> PREOK
    CE1 -- "hiba" --> E2
    CE2 -- "hiányzik" --> E2
    CYC -- "nem oldható fel" --> E2
    PREOK -- "nem" --> E2
    PREOK -- "igen" --> DRY
    DRY -- "igen" --> PLAN
    DRY -- "nem" --> CE9
    CE9 -- "success" --> E0
    CE9 -- "failure a CI egy commitján" --> E1
    CE9 -- "none vagy pending" --> CE4 --> CE4B --> SKIP
    SKIP -- "igen: skipped.md" --> CE6
    DOCS -- "zöld vagy nem kell" --> CE6
    CE6 --> PUSHED
    PUSHED -- "igen" --> NOTE --> CE7 --> CE7B --> E0
    PUSHED -- "nem" --> MOVED
    MOVED -- "igen" --> E1
    CE4 -. "ütközés" .-> FAIL
    CE4B -. "bukott szinkron" .-> FAIL
    SKIP -. "nem mérhető" .-> FAIL
    VERD -. "kimerült · nem javítható · időtúllépés" .-> FAIL
    SCOPE -. "a hatókörön kívül" .-> FAIL
    DOCS -. "piros" .-> FAIL
    CE6 -. "követett titok" .-> FAIL
    MOVED -. "nem" .-> FAIL
    CE7 -. "nem íródott ki" .-> FAIL
    TERM -.-> FAIL
    FAIL --> EF
```


**Három részlet, ami a fenti ábrán egy dobozba fér, de külön magyarázatot érdemel:**

**A validálás kihagyható, ha a helyi validálás ugyanerre a kódra szól.** A kihagyást a `conventions.md` `Skip PR validation if unchanged: yes` mezője engedi, a döntést a `pr-round.py skip` hozza. Telepítést érintő ciklusnál csak akkor, ha a helyi kör próba-telepítése valóban lefutott — a terv `nem` kipróbálási döntésénél ezért a PR köre nem hagyható ki, és próbával fut. Három feltétel együtt kell: a `test-report/validate/` utolsó lezárt köre **zöld teljes kör** és tiszta munkafán futott; a kör commitja **tartalmazza a fő branch mostani csúcsát**; és a kör óta **nincs kódváltozás** (a `specs/`, a `docs-generated/` és a keret fájljainak — a telepített keretfájloknak, a `conventions.md`-nek — változása nem számít kódváltozásnak; egy újratelepítés így nem bontja meg a kihagyást). Ha a kör `results.json`-ja a kód ujjlenyomatát is hordozza (a javító hurok után zöldült kör commitolatlan javításokon futott), a tiszta munkafa és a kódváltozás helyett az dönt, hogy a PR fejének kódja egyezik-e a validálttal. Ha az eltérés csak a commitból kimaradt, nem követett fájl (a validált kódban benne volt — tipikusan egy tesztfutás terméke), a kimenet ezt mondja, a teendővel: commit, ha a kód része, vagy egy `.gitignore`-sor és a commitja; javítás nélkül a validálás lefut. Ha mind igaz, a script nem indít ágenst, hanem a `test-report/pr-validate/skipped.md` fájlba írja a bizonyítékot — melyik helyi körre hivatkozik, melyik commiton —, és a merge-kapu ezt a helyi kört olvassa. Bármelyik feltétel bukik (más commit, előrébb járó fő branch, `dirty` futás, bukott kör), a teljes validálás lefut. A `--dry-run` kiírja, mi a kihagyás feltétele *most*.

**A javító hurok a CI-ben.** A validálási lépés ugyanazt a hurkot futtatja, mint a fejlesztő gépén: egy bukott kör után a javító ágens a kör munkalistájából dolgozik, a javítás után egy gyors kör, majd egy teljes megerősítő kör következik. A leállás: **három javítási kísérlet egy közös számlálón**. A számláló azért közös, mert a lépések soros függésben állnak — egy tesztjavítás új review-t indít, egy review-javítás újrafuttatja a teszteket —, ezért külön-külön számolni nem lehetne értelmesen. Ha a három kísérlet elfogy, a script `exit 1`-gyel áll meg. Ha a hiba **nem javítható** (hét zárt eset: merge-ütközés a behozáskor; a futtatási tábla vagy a környezet hibája; a javítás a tesztelt szerződést gyengítené, vagy a megengedett körén kívül írna; a hiba a tervben vagy a spec-ben van; a javító ágens kérdést hagyott; ugyanaz a hiba két javítás után is visszajön; a bukás nem ehhez a ciklushoz tartozik), a hurok el sem kezdi a javítást: `exit 2`, és a hibaleírás megnevezi az esetet. **A besorolás a kimerülés előtt fut:** egy nyitott `Must fix`, amely tartalmi (a review `[spec-ütközés: DoD-NN]` jelölése, a javító eszkalációja), a három kísérlet elfogyása után is a drift útjára megy — a javító eszkalációja és kérdése az orchestrátorhoz jön, és a besorolás dönt. **A terv vagy a spec tartalmi hibája a PR körében:** a CI-ben nincs, aki egy driftet jóváhagyjon, ezért a validálás megírja a drift-javaslatot (`spec-drift-NN.md` / `plan-drift-NN.md`, `jóváhagyásra vár`, `Létrehozta: pr-validate`), beépítés nélkül, és emberi döntésre megáll (`exit 2`, a hibaleírás a javaslatra mutat — a `pr-round.py verdict` ezt akkor sem sorolja `EXHAUSTED`-be, ha a három kísérlet elfogyott); a jóváhagyás után a helyi `/as-validate` viszi végig, és a PR köre újra fut. A mechanikus hibát (egy futtatási cella, egy elírás) a CI-ben is maga javítja.

**A CI-ágens eszköz-engedélylistája.** CI-ben nincs, aki jóváhagyja a shell-parancsokat, és egy nem megbízott checkoutban a projekt `.claude/settings.json`-ja figyelmen kívül marad — ezért az engedélylista **a parancsban** él, amelyet a `ci-run-skill.sh` a `claude-code` ágra épít: fájl-eszközök, `python3 …` (a keret scriptjei és a tesztek), és csak a **helyi** git-műveletek (`status`, `diff`, `log`, `show`, `add`, `commit`, `rev-parse`, `ls-files`). A push és a pipa a pipeline dolga, a merge az emberé — egyik sem az ágensé. A projekt nem `python3`-as teszt-parancsait (pl. `npm test`) az `AS_CI_ALLOWED_TOOLS` env var egészíti ki, vesszővel elválasztva: `Bash(npm test*),Bash(npx playwright*)`. Továbbra is a bezárt, eldobható futtató környezet az ajánlás.

**A kör vége a zöld pipa — beolvasztás nincs.** A roadmap lezárása után a script egy sorral és `exit 0`-val zár: minden gépi kapu zöld, a pipa kint van, a PR-t az ember olvasztja be a szolgáltatónál; egy újrafuttatás erre a pipára építve ugyanígy `exit 0`. A beolvasztás **módját** központi úton a PR-en az ember választja (a szolgáltató beolvasztó gombja); a `conventions.md` `Merge típusa` mezője a PR nélküli ciklusvégé és az `/as-merge`-é (a PR-es, központi CI nélküli út) — a CI előfeltétel-próbája ettől még méri, mert a mező a projekt-konvenció része. Ha a PR a kör alatt kézzel beolvad, a kör zöldje ettől nem változik, és az `antigravity`-minta a ciklust a kör előtt oldja fel (beolvadt PR-en a `--resolve-cycle` az ág nevéből is), így a bizonyíték-artefaktum is felkerül.

**A fő ágens modellje és effortja — minden CI-ágon.** A telepítő a `prompts/models.json` `<platform>.ci_agent` bejegyzéséből (`model` + `effort`) égeti be a `.ci/ci-run-skill.sh`-ba, és az ágens parancsa ezt kapja: `claude-code` → `--model <m> --effort <e>`, `copilot` → `--model <m> --reasoning-effort <e>`, `cursor` → `--model '<m>[effort=<e>]'`, `antigravity` → `--model <m>` (a gondolkodási szint az azonosító része, például `gemini-4-hydrogen-medium`). Az érték a CLI saját azonosítója, nem a subagentek tierje; `@inherit` = nincs kapcsoló, a CLI alapértelmezése fut. Érvénytelen effortnál a telepítés a mező nevével megáll. A futás naplójának „· modell: …” sora (és a `--selftest` is) kiírja, mi fut; változtatás után újratelepítés kell. Az alapértékek és az okuk: [Modell-választás](model-selection.md).

**Az `antigravity` ág engedélyei (az `agy` CLI).** Az `agy`-nek nincs engedély-kapcsolója, és a projekt-szintű engedélyt nem a repóból olvassa — ezért a `ci-run-skill.sh` a futás előtt a futtató **felhasználói** `~/.gemini/antigravity-cli/settings.json`-jába fésüli a keret szabálylistáját (a meglévő kulcsok és szabályok maradnak). A lista (`--ci-agent-permissions rules`, az alap): a keret scriptjei **futáskor felsorolva**, mindegyik két alakban (`command(python3 .agents/scripts/<script>.py)` és ugyanez `python`-nal — csupasz `python3` nincs a listán, mert tetszőleges kódot engedne); a helyi `git`-alparancsok (`status`, `diff`, `log`, `branch`, `show`, `show-ref`, `grep`, `rev-parse`, `ls-files`, `add`, `commit`, és szűk előtaggal `checkout --` és `rm --cached`); a `cd`; az olvasó segédparancsok (`ls`, `cat`, `grep`, `find`, `test`, `echo`, `date`, `head`, `tail`, `wc`, `mkdir`); és `write_file(<a checkout gyökere>)`. A projekt saját parancsait az **`AS_CI_ALLOWED_COMMANDS`** env var adja — a `claude-code` ág `AS_CI_ALLOWED_TOOLS`-ának párja —, vesszővel elválasztott `agy`-szabályokként: `command(python -m pytest),command(npm test)`. Az illesztés szavanként előtag, csillag nélkül; összetett parancsnál (`&&`, `||`, `|`) minden tagnak kell szabály, a fájlba irányítást pedig előtagos szabály nem engedi — ezért írnak a keret ágensei fájl-eszközzel. (A `command(*)` minden parancsot enged, a fájlba irányítást is, a checkouton kívülre is — ez a `skip` mód megfelelője, nem szűkítés.) Egy engedély híján kihagyott lépést az `agy` csendben, `exit 0`-val hagy ki; a CI-ág ezt a záró `result` esemény `denied_actions` tömbjéből látja, és megáll (lásd: [Korlátok és mért tények](#korlátok-és-mért-tények)). **A `skip` mód** (`--ci-agent-permissions skip`) a `--dangerously-skip-permissions`-szel minden eszköz-hívást jóváhagy: csak eldobható, izolált futtatón, szűk secret-körrel — egy PR-tartalomba rejtett utasítás bármit futtathatna. **Az ajánlás (mérve, ugyanott):** egy eldobható futtatón (pl. GitHub által üzemeltetett runner) a `skip` mód — a teljes kör így ment végig; a `rules` (a telepítő alapértéke) szigorú mód, amelyben a modell egy-egy listán kívüli shell-alakja (parancs-behelyettesítés, fájlba irányítás) a kört `exit 2`-vel megállítja — ott érdemes, ahol a futtató nem eldobható, és a megállás elfogadható ár.

**Az írás-hatókör kapu.** A javító ágens tág jogosultsággal fut, ezért a script minden validálás után ellenőrzi, hogy mit írt (`write-scope-check.py`, pillanatkép-összevetés — nem abszolút allowlist, mert a telepítés maga is módosít fájlokat). **Tilos:** a `spec.md`, a `plan.md`, a `tasks.md`, más kör és más ciklus mappája, a `conventions.md`, a `test-conventions.md`, a `.ci/`, a pipeline-fájl és a `VERSION`. Sértésnél a validálás commitjai visszakerülnek, a hibaleírás megnevezi a fájlokat, és a script `exit 2`-vel áll meg. Enélkül a tesztek egy olyan kódon futnának zöldre, ami **sosem jut a mainre** — és ezt senki nem venné észre, mert nincs ember a hurokban. A tesztet a javító ágens **írhat, de gyengíteni nem**: a szerződés-őr (`contract-guard.py`) a gyanús változást megállítja, a tesztek átnézését (`as-test-reviewer`, csak teljes flow-ban) pedig a validálás zöld teljes köre után a skill futtatja.

**Javítás után.** Ha a körben javítás történt, a script a zöld zárásnál is **PR-kommentet** tesz ki a ciklus gazdájának (a PR szerzőjének): hány javítási kísérlet kellett, mit javítottak, módosult-e teszt, és hol a bizonyíték. Javítás nélküli zöld futásról nem megy külön komment. A kommentben szerepel a teendő is: **mielőtt a fejlesztő helyben folytatja, futtasson `git pull`-t**, mert a CI javító commitja a PR ágán van, a helyi ág pedig lemaradt. Ha a javítás a generált dokumentációt is érintette (vagy egy korábbi `ds22` hibaleírás még nyitott), a pipa előtt lefut a `ds22-gate-check.py`; bukásnál a `08` fázisnak szóló hibaleírás készül, és `exit 2`.

**A CI-ben futó pontok.** A fázisok pontjai közül a központi CI-ben ezek futnak: a validálás három pontja (`before_validate`, `validate_scan`, `after_validate`, a PR körének validálásában), az `implement_check` (a javító ágensek önellenőrzésében), a `before_create_pr` és az `after_create_pr` (ha a CI futtatja az `as-create-pr`-t), a `before_merge` (a kör elején, lásd a táblát) és az `after_merge` (a kör zárása, lent). A többi pont a fejlesztő gépén fut ([Pluginok — a pontok referenciája](plugins.md#point-reference)). Hogy egy hiányzó titok ne egy drága ágens-futás közepén derüljön ki, a CI előre ellenőriz: a `ci-run-review-merge.sh` előellenőrzése (`plugin-run.py --preflight`) a validálás pontjainak, az `implement_check`-nek, a `before_merge`-nek és az `after_merge`-nek a példányait nézi, a `ci-run-skill.sh as-create-pr` pedig az ágens indítása előtt a `before_create_pr` és az `after_create_pr` példányait — hiányzó titoknál `exit 2`, ágens nélkül. **Modellel futó példány:** a validálás pontjain az `mcp` és az `agent` példány a CI-ben is fut, de a `plugin_settings` `skip_in_ci: true` beállításával a futtató CI-futásban (`CI=true` vagy `AS_CI_RUN=1`; a `--local` futás nem az) modellhívás nélkül `SKIPPED`-et ír — például egy céges tudásbázis elleni review, amely a fejlesztő személyes MCP-belépésével fut, így csak a helyi validálásban fut ([Pluginok — a pontok a központi CI-ben](plugins.md#ci-after-merge)). **A `jira` váltó példánya** (`transition_map`) a CI-ben a `before_validate` ponton nem vált (`SKIPPED`): a PR köre újra futtatja a validálás pontjait, és a már `In Human Review` státuszban álló jegy nem léphet vissza; az `after_create_pr` vált, ha a CI nyitja a PR-t. Az előellenőrzés a `before_validate`-re kötött példány titkait ettől még nézi, ezért a tokenje központi CI mellett mindig a titok-tárba kell ([Pluginok — `jira`](plugins.md#jira)).

**A kör zárása: az `after_merge` pont.** A PR körének végén — a zöld ágon a pipa és a roadmap lezárása után, és a bukás-ágban is — a shell **egyszer** lefuttatja az `after_merge` pont plugin-példányait (`plugin-run.py --point after_merge --no-model`, a megállás ágán `--stopped`-dal). A központi CI-ben ez a pont **a PR körének zárása, beolvasztás nélkül**: a beolvasztást a zöld pipa után az ember végzi. Modell itt nincs, ezért az `mcp` / `agent` példány `SKIPPED` („no model in this context”); értesítésre egy `webhook` vagy `command` példány való. A pont hibája csak figyelmeztető sor, a kör eredményét nem változtatja meg. Egy beolvasztáshoz kötött példányt (például egy „Done”-ra váltó `jira`) `skip_in_ci`-vel kell beállítani. A pont nem fut a `--dry-run` alatt, az ismételt futásban, amikor a pipa már kint van (a kör már lezárult), és akkor sem, ha a forrás-ág közben továbblépett (az új futás zár). A részletek: [Pluginok — az `after_merge` a CI-ben](plugins.md#ci-after-merge).

**Idempotens és újrafuttatható.** Ha a zöld pipa már kint van az aktuális head SHA-ra, a script átugorja a behozástól a pipáig tartó lépéseket, és `exit 0`-val zár (a PR beolvasztásra vár). Ha a fő branch már be van hozva, a behozás üres menet. Ha viszont a behozás **új commitot hozott**, a validálás **kötelezően újrafut**, hacsak a kihagyás feltételei nem teljesülnek — új egyesített állapot, új bizonyíték. A CI saját, már bukott commitjára a kör nem indul újra (`exit 1`, új push kell): ez töri meg a pipeline-szintű végtelen hurkot.

**Amit NEM csinál:** nem klónoz és nem telepít, nem old fel merge-ütközést, nem dönt a policy helyett, nem nyit PR-t, nem telepít és nem tesztel a merge után, a generált dokumentációt nem javítja (az ember vezérli, a `08` fázissal), **nem olvaszt be** (a zöld pipa után a PR-t az ember olvasztja be), és **forkból nyitott PR-en nem javít és nem push-ol.**

**Forkból nyitott PR.** Ha a PR másik repóból (forkból) jött, a validálás **„javíthat: nem"** beállítással fut: a kör a diagnózisig megy (review és tesztek), bukásnál nem indul javítás, hanem a hibaleírás készül (`exit 1`). Nincs push és nincs PR-komment (beolvasztás egyik PR-en sincs). A fork-állapotot az `AS_PR_FROM_FORK` env var adja, ennek hiányában a futtató környezetéből derül ki (GitHub esemény-fájl, Azure `SYSTEM_PULLREQUEST_ISFORK`).

### A `ci-run-skill.sh` belső működése

**Egy skill adaptere.** A `ci-run-review-merge.sh` hívja a PR körének validálására (`as-validate`) és a ciklus feloldására; a pipeline közvetlenül a `--selftest`-re (a telepítés CI-próbája) és a `--resolve-cycle`-ra (a minta-pipeline bizonyíték-artefaktuma — a PR köre ELŐTT, mert a kör alatt a PR kézzel beolvadhat; beolvadt PR-en a ciklus az ág nevéből jön) hívja. Felépíti a telepítéskor bedrótozott ágens parancsát, ember nélkül lefuttatja a skillt, és a verdiktet **a determinisztikus kapuktól** veszi — az ágens kilépő kódja nem verdikt.

```
.ci/ci-run-skill.sh <skill> [<ciklus-út>] [--folder <mappa>] [--no-fix]
.ci/ci-run-skill.sh --resolve-cycle | --agent | --scripts-dir | --selftest

  exit 0 = zöld   (a skill kapui zöldek)
  exit 1 = bukás  (egy kapu bukott; a validálásnál: elfogytak a javítási kísérletek)
  exit 2 = emberi döntés kell, vagy használati hiba (a skill nyitott kérdése, engedély
           híján kihagyott lépés, fel nem oldható ciklus, hiányzó kapu-script)
```

#### Paraméterek és környezeti változók

**Kapcsolók és módok.**

| kapcsoló | mit csinál | alapérték | példa |
|---|---|---|---|
| `<skill>` | a futtatandó skill: `as-validate` (a ciklus típusa szerint `as-validate` vagy `as-validate-quick-flow`), `as-create-pr`; más skillt (például az `as-merge`-et) nem fogad el — `exit 2` a ciklus feloldása és az ágens előtt: a CI nem olvaszt be | — | `as-validate` |
| `<ciklus-út>` | a ciklus mappája | a PR diffjéből feloldva | `specs/cycle-07-login` |
| `--folder <mappa>` | a validálás kör-mappája (csak az `as-validate`-nél) — a telepített skill prompt-nyelvén `kör-mappa:`-ként kerül a hívásba | `validate` | `--folder pr-validate` |
| `--no-fix` | a validálás nem javíthat (forkból nyitott PR; csak az `as-validate`-nél) — `javíthat: nem`-ként kerül a hívásba | ki | `--no-fix` |
| `--resolve-cycle` | kiírja a PR diffjéből feloldott ciklust: az `origin/<cél>...HEAD` pontosan egy `specs/cycle-*/` mappát érinthet, és az ágnév `cycle-NN`-jének egyeznie kell vele; ha a különbség üres, és a `HEAD` a cél-ág őse (a PR beolvadt), az ág nevének `cycle-NN` számából (a `specs/` alatt pontosan egy ilyen számú mappa), egy tájékoztató sorral a stderr-en; a valódi „nincs ciklus” eset a lehetséges okokat sorolja | — | exit `0` / `2` |
| `--agent` | kiírja a bedrótozott ágens nevét | — | `claude-code` |
| `--scripts-dir` | kiírja a kapu-scriptek mappáját (előbb az ágens saját platformjáét) | — | `.claude/scripts` |
| `--selftest` | a CI-ág próbája: a bedrótozott ágens, a beégetett modellje és effortja, a parancsa és a futtatható állománya, a scripts-mappa és a kapu-scriptek, és ágensenként a kulcs (`cursor`), a verzió, a hitelesítés, az engedély-mód és az írható `~/.gemini` (`antigravity`), a telepített skillek (`copilot`) | — | exit `0` / `2` |
| `-h`, `--help` | kiírja a használatot | — | exit `2` |

**Környezeti változók** (a `ci-run-review-merge.sh`-val közös változó — `AS_PROJECT_ROOT`, `AS_SCRIPTS_DIR`, `AS_CONVENTIONS`, `AS_PYTHON`, `AS_CI_GIT_NAME`, `AS_CI_GIT_EMAIL` — ugyanazt jelenti, mint [annak a táblájában](#paraméterek-és-környezeti-változók)):

| változó | mire való | kötelező | alapérték | honnan jön (GitHub · Azure · `--local`) |
|---|---|---|---|---|
| `AS_BASE_REF` | a PR cél-ága — a ciklus-feloldás alapja | nem | `origin/HEAD` | a job · a job · a `ci-run-review-merge.sh` adja tovább |
| `AS_HEAD_REF` | a forrás-ág — csak keresztellenőrzés: a feloldott ciklus és az ágnév `cycle-NN`-je | nem | az aktuális ág | a job · a job · az aktuális ág |
| `AS_CI_ALLOWED_TOOLS` | a projekt teszt-parancsai a `claude-code` engedélylistáján, vesszővel (`Bash(npm test*)`) | nem | — | a job `env:` blokkja |
| `AS_CI_ALLOWED_COMMANDS` | a projekt parancsai az `antigravity` szabálylistáján `rules` módban, vesszővel elválasztott `agy`-szabályokként (`command(npm test)`) | nem | — | a job `env:` blokkja |
| `ANTHROPIC_API_KEY` / `CLAUDE_CODE_OAUTH_TOKEN` · `CURSOR_API_KEY` · `GEMINI_API_KEY` | az ágens kulcsa — az ágens CLI-je olvassa (a `GEMINI_API_KEY` mellé a futtató `settings.json`-jába `modelProvider: gemini` is kerül) | a bedrótozott ágensnek | `antigravity`: tartalékként a tokenfájl | CI-titkok · titkos változók · a gép bejelentkezése (lásd [Titkok](#titkok)) |
| `AS_PROJECT_ROOT` · `AS_SCRIPTS_DIR` · `AS_CONVENTIONS` · `AS_PYTHON` · `AS_CI_GIT_NAME` · `AS_CI_GIT_EMAIL` | a közös felülbírálások | nem | mint a `ci-run-review-merge.sh` táblájában | — |

Az ágens futására a script maga állítja az `AS_CI_RUN=1`-et (a skill által hívott scriptek ebből tudják, hogy CI-futás: a kérdés = megállás, és a fázis-commit üzenete `[skip ci]`-t kap), `antigravity`-nél az `AGY_CLI_DISABLE_AUTO_UPDATE=true`-t; egyiket sem kell kézzel. Maga az ágens, a modellje és az engedély-módja nem változó: a telepítő drótozza be (`--ci-agent`, `--ci-agent-permissions`); a `conventions.md` `CI agent command` mezője csak a parancs-sablont bírálja felül.

#### Lépésről lépésre

```mermaid
flowchart TD
    classDef step  fill:#e0f2fe,stroke:#2563eb,color:#1e293b;
    classDef agent fill:#f3e8ff,stroke:#8b5cf6,color:#1e293b;
    classDef gate  fill:#fef3c7,stroke:#d97706,color:#1e293b;
    classDef fail  fill:#ffedd5,stroke:#ea580c,color:#7c2d12;
    classDef out   fill:#f1f5f9,stroke:#64748b,color:#1e293b;

    MODE{"<b>main</b> · az első argumentum"}:::gate
    ST["<b>selftest</b><br/><i>ágens · parancs · futtatható állomány · scripts-mappa ·<br/>kapu-scriptek · az ágens saját próbái</i>"]:::step
    RC["<b>resolve_cycle</b><br/><i>AS_BASE_REF → origin/HEAD · git diff BASE...HEAD ·<br/>pontosan egy specs/cycle-*/ · keresztellenőrzés az AS_HEAD_REF-fel ·<br/>üres különbség + beolvadt PR → az ág nevének cycle-NN-je</i>"]:::step
    INFO["<b>--agent · --scripts-dir</b><br/><i>kiírja az értéket</i>"]:::step
    PARSE["<b>a skill argumentumai</b><br/><i>ciklus-út · --folder · --no-fix ·<br/>a skill neve: as-validate · as-validate-quick-flow · as-create-pr</i>"]:::step
    CYC{"megadott ciklus-út?"}:::gate
    CYCR["<b>resolve_cycle</b> a PR diffjéből<br/><i>beolvadt PR-en az ág nevéből</i>"]:::step
    SKILL["<b>a skill</b><br/><i>as-validate → plan.md: as-validate · spec-plan.md: as-validate-quick-flow ·<br/>validate_params: kör-mappa, javíthat: nem</i>"]:::step
    AG["<b>ci_agent · agent_command_for</b><br/><i>a telepítéskor bedrótozott ágens · a CI agent command felülbírálás ·<br/>a modell + effort (models.json ci_agent) · claude-code: az engedélylista + AS_CI_ALLOWED_TOOLS</i>"]:::step
    AGY{"antigravity?"}:::gate
    PREP["<b>agy_prepare</b><br/><i>verzió ≥ 1.2.11 · hitelesítés · rules mód:<br/>a szabálylista + AS_CI_ALLOWED_COMMANDS a settings.json-ba</i>"]:::step
    ID["<b>a git-identitás</b><br/><i>AS_CI_GIT_NAME · AS_CI_GIT_EMAIL, ha a futtatónak nincs</i>"]:::step
    QS["<b>questions_snapshot</b><br/><i>a *-questions.md fájlok a futás előtt</i>"]:::step
    RUN["<b>az ágens futása</b><br/><i>AS_CI_RUN=1 · a kilépő kódja NEM verdikt</i>"]:::agent
    EV{"<b>agy_evaluate</b><br/><i>a záró result esemény:<br/>denied_actions · hiányzó result</i>"}:::gate
    subgraph G ["<b>run_gates</b>"]
        G0{"megvan a scripts-mappa?"}:::gate
        G1{"nyitott vagy új kérdés<br/>a *-questions.md-ben?"}:::gate
        G2{"melyik skill?"}:::gate
        GV["<b>as-validate</b><br/><i>pr-round.py verdict (1 → exit 1, más → exit 2) ·<br/>validate-gate-check.py --folder --require-review</i>"]:::gate
        GP["<b>as-create-pr</b><br/><i>a szolgáltató szerint: gh pr view / glab mr view</i>"]:::gate
        G0 -- "igen" --> G1
        G1 -- "nem" --> G2
        G2 --> GV
        G2 --> GP
    end
    E0(["<b>exit 0</b>"]):::out
    E1(["<b>exit 1</b>"]):::out
    E2(["<b>exit 2</b>"]):::out
    EOUT(["a kiírt érték<br/><b>exit 0</b>, vagy <b>exit 2</b>"]):::out

    MODE -- "--selftest" --> ST --> EOUT
    MODE -- "--resolve-cycle" --> RC --> EOUT
    MODE -- "--agent · --scripts-dir" --> INFO --> EOUT
    MODE -- "-h · semmi" --> E2
    MODE -- "egy skill" --> PARSE --> CYC
    PARSE -- "ismeretlen kapcsoló" --> E2
    PARSE -- "ismeretlen skill (az as-merge is)" --> E2
    CYC -- "igen" --> SKILL
    CYC -- "nem" --> CYCR --> SKILL
    CYCR -- "nulla vagy több ciklus" --> E2
    SKILL -- "nincs terv · --folder validáláson kívül" --> E2
    SKILL --> AG --> AGY
    AG -- "nincs bedrótozva" --> E2
    AGY -- "igen" --> PREP --> ID
    PREP -- "túl régi · nincs hitelesítés" --> E2
    AGY -- "nem" --> ID
    ID --> QS --> RUN --> EV
    EV -- "kihagyott lépések · nincs result" --> E2
    EV -- "kiértékelve" --> G0
    G0 -- "nem" --> E2
    G1 -- "igen" --> E2
    GV -- "zöld" --> E0
    GV -- "bukott" --> E1
    GV -- "emberi döntés" --> E2
    GP -- "van PR / nincs" --> E0
```

Az ábra az `as-create-pr` kapuját egy nyíllal rajzolja: zöld → `exit 0`, bukott kapu → `exit 1`, hiányzó `gh` / `glab` → `exit 2`. Az `as-create-pr` ágense előtt a script a `before_create_pr` és az `after_create_pr` pont `command` példányainak `check`-jét is lefuttatja (`plugin-run.py --preflight --points before_create_pr,after_create_pr`); egy hiányzó titok `exit 2`, az ágens el sem indul. A skill nevét a script a ciklus feloldása és az ágens **előtt** méri: a CI nem futtat beolvasztó skillt, és egy ismeretlen név nem indít fizetős ágenst. Az `antigravity`-n kívüli ágenseknél az ágens-kiértékelés lépése kimarad (a nyíl egyenesen a kapukhoz megy). A PR megléte a szolgáltató CLI-jével dől el — a felismerés ugyanaz, mint a másik két belépőé (`AS_PROVIDER` → a bedrótozott `CI_PROVIDER` → a futtató): GitLabon a `glab mr view`, GitHubon a `gh pr view`; ha a szolgáltató nem deríthető ki, előbb a `gh`, aztán a `glab`.

### A `ci-status.sh` belső működése

**A gépi pipa.** A kör egyetlen pipáját, az `alespec/review-and-test-runner`-t írja ki egy commitra a szolgáltató API-ján át, vagy olvassa vissza. A `ci-run-review-merge.sh` hívja az idempotenciához (`--query`), a zöld pipához és a bukás-ágban; a pipeline `always()` ága hívja, ha a fő script elszállt. Azért önálló script, mert túl kell élnie a fő script halálát.

```
.ci/ci-status.sh <success|failure|pending> [--url <run-url>] [--sha <sha>]
                 [--description <szöveg>] [--only-if-missing]
.ci/ci-status.sh --query [--sha <sha>]

  exit 0 = a státusz kint van (vagy --only-if-missing mellett már kint volt);
           --query: a kiírt állapot (success · failure · pending · none)
  exit 1 = a szolgáltató API-ja hibát adott
  exit 2 = használati vagy konfigurációs hiba (hiányzó token, ismeretlen szolgáltató)
```

#### Paraméterek és környezeti változók

**Kapcsolók.**

| kapcsoló | mit csinál | alapérték | példa |
|---|---|---|---|
| `success` · `failure` · `pending` | a kiírandó állapot | — | `success` |
| `--query` | írás helyett kiírja a commit mostani állapotát | — | `--query --sha <sha>` |
| `--sha <sha>` | a commit | az `AS_HEAD_REF` **távoli** csúcsa (`git ls-remote`), majd a helyi `HEAD` | `--sha "$(git rev-parse HEAD)"` |
| `--url <run-url>` | a státusz linkje | a job futása (GitHub: `GITHUB_SERVER_URL`, `GITHUB_REPOSITORY`, `GITHUB_RUN_ID` · Azure: `SYSTEM_COLLECTIONURI`, `SYSTEM_TEAMPROJECT`, `BUILD_BUILDID`) | — |
| `--description <szöveg>` | a státusz szövege | az állapot szerint, a projekt nyelvén | `--description "a job elszállt"` |
| `--only-if-missing` | nem ír, ha a commiton már kint van egy `success` vagy `failure` — az `always()` ág egy zöld kört nem fest pirosra | ki | `failure --only-if-missing` |
| `-h`, `--help` | kiírja a használatot | — | exit `2` |

**Környezeti változók** (a közös felülbírálások — `AS_PROJECT_ROOT`, `AS_SCRIPTS_DIR`, `AS_PYTHON` — és az `AS_PROVIDER`, `AS_PR_ID`, `AS_HEAD_REF` ugyanazt jelenti, mint a [`ci-run-review-merge.sh` táblájában](#paraméterek-és-környezeti-változók)):

| változó | mire való | kötelező | alapérték | honnan jön (GitHub · Azure · `--local`) |
|---|---|---|---|---|
| `AS_PROVIDER` | `github` / `gitlab` / `azure` | nem | a bedrótozott `CI_PROVIDER`, `TF_BUILD` → azure, `GITHUB_ACTIONS` → github, `GITLAB_CI` → gitlab, különben `gh` + token → github | a futtató · a futtató · a bedrótozott `CI_PROVIDER` vagy `gh` |
| `AS_HEAD_REF` | a forrás-ág — a távoli csúcsa az alapértelmezett commit | nem | nélküle a helyi `HEAD` | a job · a job · a `ci-run-review-merge.sh` állítja |
| `AS_PR_ID` | a PR — az Azure PR Status API ezzel címez | **Azure-on** | — | — · `System.PullRequest.PullRequestId` · — |
| `GH_TOKEN` / `GITHUB_TOKEN` | a Commit Status API (`statuses: write`) | GitHubon | — | `secrets.GITHUB_TOKEN` · — · `gh auth token` |
| `GITLAB_TOKEN` | a GitLab Commit Status API (a `glab api`-n át; projekt-token: `api`, `write_repository`) | GitLabon | — | — · — · a helyi `glab` bejelentkezés (`glab auth status`) |
| `SYSTEM_ACCESSTOKEN` | az Azure PR Status API | Azure-on | — | — · `$(System.AccessToken)` · — |
| `AS_PROJECT_ROOT` · `AS_SCRIPTS_DIR` · `AS_PYTHON` | a közös felülbírálások (a projekt nyelvén írt szövegek a scripts-mappából jönnek) | nem | mint a `ci-run-review-merge.sh` táblájában | — |

GitLabon a pipa a `glab api`-n át megy (`projects/:id/statuses/<sha>`, a `:id` a munkakönyvtár tárolójából): a `failure` ott `failed`, a lekérdezés a `failed`-et és a `canceled`-et `failure`-nek, a `running`-ot `pending`-nek olvassa. A futtató saját változóit is olvassa: `GITHUB_ACTIONS`, `TF_BUILD`, `GITLAB_CI` (a szolgáltató), a futás-link változóit, Azure-on a `SYSTEM_COLLECTIONURI`-t, a `SYSTEM_TEAMPROJECTID`-t és a `BUILD_REPOSITORY_ID`-t. ⚠ **Az Azure-ág valódi Azure DevOps szervezet ellen még nem futott**: a PR Status API hívása megvan, és tartja a szerződést, de 🚧 fejlesztés alatt áll.

#### Lépésről lépésre

```mermaid
flowchart TD
    classDef step  fill:#e0f2fe,stroke:#2563eb,color:#1e293b;
    classDef agent fill:#f3e8ff,stroke:#8b5cf6,color:#1e293b;
    classDef gate  fill:#fef3c7,stroke:#d97706,color:#1e293b;
    classDef fail  fill:#ffedd5,stroke:#ea580c,color:#7c2d12;
    classDef out   fill:#f1f5f9,stroke:#64748b,color:#1e293b;

    ARGS["<b>main</b> · az argumentumok<br/><i>success · failure · pending · --query · --sha ·<br/>--url · --description · --only-if-missing</i>"]:::step
    MODE{"van állapot vagy --query?"}:::gate
    PROV["<b>detect_provider</b><br/><i>AS_PROVIDER → CI_PROVIDER → TF_BUILD → GITHUB_ACTIONS → GITLAB_CI → gh + token</i>"]:::step
    READY{"<b>gh_ready / gl_ready / az_ready</b><br/><i>GitHub: gh + GH_TOKEN · GitLab: glab + GITLAB_TOKEN vagy glab auth status ·<br/>Azure: SYSTEM_ACCESSTOKEN + AS_PR_ID + a futás változói</i>"}:::gate
    SHA["<b>resolve_sha</b><br/><i>--sha → az AS_HEAD_REF távoli csúcsa → HEAD</i>"]:::step
    Q{"--query?"}:::gate
    QRY["<b>gh_query / gl_query / az_query</b><br/><i>kiírja: success · failure · pending · none</i>"]:::step
    OIM{"--only-if-missing, és már kint<br/>van success vagy failure?"}:::gate
    DEF["<b>default_run_url</b> · az alapértelmezett leírás<br/><i>az állapot szerint, a projekt nyelvén</i>"]:::step
    POST["<b>gh_post / gl_post / az_post</b><br/><i>context: alespec/review-and-test-runner</i>"]:::step
    E0(["<b>exit 0</b>"]):::out
    E1(["<b>exit 1</b><br/>API-hiba"]):::out
    E2(["<b>exit 2</b>"]):::out

    ARGS --> MODE
    ARGS -- "-h · ismeretlen argumentum" --> E2
    MODE -- "nem" --> E2
    MODE -- "igen" --> PROV --> READY
    PROV -- "nem deríthető ki" --> E2
    READY -- "nem" --> E2
    READY -- "igen" --> SHA --> Q
    SHA -- "nem oldható fel" --> E2
    Q -- "igen" --> QRY --> E0
    QRY -- "hiba" --> E1
    Q -- "nem" --> OIM
    OIM -- "igen: nem írja felül" --> E0
    OIM -- "nem" --> DEF --> POST --> E0
    POST -- "hiba" --> E1
```

### Ki mit csinál a felálláskor

A leggyakoribb félreértés, hogy a script klónozna és telepítene. **Nem.** A sorrend fordított, és ennek két mért oka van.

```mermaid
sequenceDiagram
    autonumber
    participant PR as PR / esemény
    participant PL as Pipeline<br/>(projekt-tulajdon)
    participant IN as install.sh<br/>(alespec klón)
    participant CI as .ci/ belépő<br/>(keret-tulajdon)
    participant SC as platform scripts<br/>(.claude/scripts, …)

    PR->>PL: push a PR-ágra
    PL->>PL: projekt checkout<br/>(ref = head.ref · fetch-depth 0)
    PL->>IN: alespec klón (main)
    PL->>IN: install.sh --force<br/>--sdd-mode centralized --ci-agent …
    IN->>CI: megírja a .ci/-t<br/>(az ágens BEDRÓTOZVA)
    IN->>SC: kiírja a kapu-scripteket
    PL->>CI: bash .ci/ci-run-review-merge.sh
    Note over CI: MÁR a friss példány fut
    CI->>SC: run-tests · plugin-run (a validate_scan pont példányai) · report-gate
    SC-->>CI: exit 0 / 1 / 2
    CI-->>PL: verdikt
```

**1. Önfelülírás.** Ha a script futtatná a telepítőt, az **felülírná a saját fájlját** — a telepítő helyben írja a cél-fájlt, a bash viszont bájt-eltolás szerint olvas tovább, tehát egy alatta kicserélt fájl után rossz helyre ugorhat.

**2. Verzió-csúszás a vezénylésben.** A CI mindig a **friss** keretet telepíti, a futó script viszont az utolsó telepítéskori, befagyasztott példány lenne. Az új sorrendben a script és a keret **ugyanabból a friss klónból** jön.

**3. A projekt hookja.** A `.ci/` a kereté, a `.alespec-hooks/` a projekté: a telepítő a hookot nem írja felül. A felálláskor a CI-csapat ellenőrzi, hogy a próba-telepítés hookja **a futtatóról is működik** (eléri a próba-célt, megkapja a titkait env varként) — az előfeltétel-ellenőrzés a hook állapotát kiírja, és a váz-hookot próba-cél mód mellett megállítja.

**A tulajdon-határ**, amit az ábra három sávja mutat:

| mi | kié | felülírja a telepítő? |
|---|---|---|
| **pipeline-fájl** (`.github/workflows/`, `azure-pipelines.yml`) | a **projekté** — titkok, runner pool, szervezeti szabályok | **soha** — a telepítő nem is hozza létre, csak mintát ad |
| **`.ci/`** (`ci-run-skill.sh`, `ci-run-review-merge.sh`, `ci-status.sh`) | a **kereté** (a platform fájllistájában, `alespec-install.json`) | **igen**, minden újratelepítéskor — **ne szerkeszd**: egy helyben módosított belépőn a `--force` nélküli telepítés megáll |
| **platform scripts-mappa** (`.claude/scripts/`, …) | a kereté — ezt a **skillek** is használják, a lokális úton is | igen |

A `.ci/` a **projekt gyökerében** él, nem az ágens-mappa alatt, két okból: a pipeline-fájl fix helyen van és nem ismerhet platformfüggő útvonalat; a tartalma pedig **ágens-specifikus**, nem platform-specifikus. A pont-prefix a névből mondja ki, hogy ez nem projekt-forrás, hanem telepített eszköz — a projekt nyugodtan gitignore-olhatja: ignorálva a telepítő létrehozza, commitolva felülírja.

> **A CI-ágens build-time dől el.** A `conventions.md`-ben **nincs** `CI agent` mező — a telepítő `--ci-agent` flagje drótozza be a parancsot a `.ci/` belépőibe. A régi, futásidejű megoldás a markdown-szöveget parszolta: egy átformázott szekció után a mező **némán üresen** jött vissza, és a CI a legdrágább ponton állt meg. Ami build-time eldől, az nem marad mezőként. A `CI agent command` megmarad — a `command` ág sablonjának **felülbírálásaként**.

---

## Amit a szolgáltatónál be kell állítani

Négy dolog, és egyiket sem tudja a keret magáért elvégezni — plusz egy ajánlás a jóváhagyásra.

**1. Branch policy a STÁTUSZNÉVRE, nem a futásra.** Ez a legfontosabb és a legkönnyebben elrontható. A policy azt követelje meg, hogy az `alespec/review-and-test-runner` nevű státusz zöld legyen — **ne azt**, hogy „a workflow lefusson".

| | ma tipikusan | ehhez kell |
|---|---|---|
| **GitHub** | a workflow-job maga a check, a kiváltó commiton | branch protection az **`alespec/review-and-test-runner` context-névre** (Commit Status API) |
| **GitLab** | a pipeline lefutása (*Pipelines must succeed*) | a kör commit-státusza (`alespec/review-and-test-runner`, a `glab api`-n át) a commit pipeline-jához tartozik — a *Pipelines must succeed* ezt is megköveteli |
| **Azure DevOps** | *Build validation* policy | **Status policy** (külső szolgáltatás státusza), `alespec` genre-rel |

Ez pont az a mechanizmus, amire ezeket kitalálták: **a külső rendszer mondja ki a verdiktet, nem a build lefutásának ténye.** A státusznév mindkét platformon azonos lehet, és ez kerül a policy-be.

**Miért nem elég a beépített check.** Mert a kör a saját futása végén **megváltoztatja azt a commitot**, amire a pipát kapná — visszacommitolja a bizonyítékot. GitHubon a beépített tokennel végzett push **nem indít workflow-t** (ez a végtelen hurok elleni védelem), tehát az új head-commitra soha nem érkezne pipa, és a PR beragadna. Azure-on a push **újraindítaná** a validációt, és a kör pörögne. Ezért írja ki a job a pipát **expliciten, API-n, arra a SHA-ra, amit ő hozott létre**.

**2. Gépi identitás, licenc nélkül.** A CI-ben futó ciklusvég ne egy fejlesztő nevében commitoljon és pipáljon — a központosított út auditálhatóságának éppen ez a lényege.

| | GitHub | Azure DevOps |
|---|---|---|
| **megoldás** | **GitHub App** (pl. `alespec`) | **beépített Build Service identitás** (`$(System.AccessToken)`) |
| megjelenés | `alespec[bot]` | `<Projekt> Build Service (<org>)` |
| **ikon** | ✅ az App feltöltött logója | ❌ nincs |
| licenc | nem fogyaszt seatet | nem tag, tehát nem fogyaszt licencet |

A service principal / managed identity utat **szándékosan elvetettük**: az Azure DevOps ezeket hozzáférési szinttel veszi fel a szervezetbe, ugyanúgy, mint a felhasználókat — vagyis Basic szinten **licenc-tétel lehet**. A build service viszont biztosan ingyenes, mert nem tag, hanem a projekt saját szolgáltatás-identitása. Azure-on ehhez a `<Projekt> Build Service` principalnak **Contribute** (a bizonyíték push-olása) és **Contribute to pull requests** (a pipa és a kommentek) jog kell.

**3. Konkurencia: egyszerre EGY kör.** A pipeline konkurencia-csoportja **repó-szintű**, nem PR-szintű. Az indok nem a port-ütközés, hanem a PR körének **értelme**: ha két PR köre párhuzamosan fut, mindkettő olyan fő ágra egyesít, amelyben a másik még nincs benne — **egyik bizonyíték sem arról az állapotról szól, ami a két merge után létrejön**. Sorosítva a második kör behozza az első merge-ét, és az állítás igaz marad. Egy hosszú kör alatt a csapat többi PR-je vár; ezt a keret tudatosan vállalja, mert a hamis bizonyíték drágább a várakozásnál. A futó kört **soha nem szakítjuk meg** (`cancel-in-progress: false`): egy félbeszakított validálás részleges marad.

**4. „Branches up to date".** A kör minden futásban `git fetch`-el, tehát az egyesítés a friss mainnel történik. A szolgáltatói *Require branches to be up to date* policy ezen felül **ajánlott**, mert a PR felületén is láthatóvá teszi az elmaradást.

**GitLab.** Négy beállítás, a minta README-je lépésenként sorolja ([`examples/CI-integration/gitlab/`](../../examples/CI-integration/gitlab/README.md)):

- **projekt-token** (*Settings → Access tokens*): legalább Developer szerep, `api` és `write_repository` hatókör, maszkolt CI-változóként `GITLAB_TOKEN` — a pipa, az MR-komment és a push mind ezzel megy; a job saját, beépített tokenje ezekre nem elég;
- **merge request pipeline**: a job csak merge request eseményre fusson, teljes historyval (`GIT_DEPTH: 0`), a push-célt a `GITLAB_TOKEN`-nel állítva; A spec / terv külső review-MR-jére (a ciklus ágára) is fut — cél-ág szűrést ne írjatok a `rules`-ba: a futtató azonnal zölden kilép, így a *Pipelines must succeed* nem blokkolja.
- **a beolvasztás feltétele**: *Pipelines must succeed*, és ahol a kiadás tudja, kötelező jóváhagyás a *Remove all approvals when commits are added to the source branch* beállítással; a fő ág védett;
- **saját üzemeltetésű GitLab**: a `GITLAB_HOST` a példány címe, saját tanúsítványnál a CA a futtatóképben legyen megbízható (vagy a `glab` `ca_cert` beállítása). A fejlesztő gépén a `--local` kör a `glab auth login --hostname <host>` bejelentkezéssel fut: a token nem kerül változóba, minden hívás a `glab`-on megy.

**Ajánlás: két jóváhagyás, egy Tesztelőtől és egy Fejlesztőtől.** A keret ezt **nem kényszeríti ki** — a beolvaszthatóságot a szolgáltató policy-je mondja ki —, de a branch policy-be érdemes két kötelező jóváhagyást írni: az egyiket a **Tesztelő** adja (a tesztek és a lefedettség szemével), a másikat egy **Fejlesztő** (a kód szemével). A PR szerzője, a ciklus gazdája a GitHubon a saját PR-jét úgysem hagyhatja jóvá; őt a keret csak értesíti. Kapcsold be mellé a *Dismiss stale pull request approvals* (régi jóváhagyások elvetése új commitnál) beállítást is — alapból ki van kapcsolva —, különben a CI javító commitja előtt adott jóváhagyás a javítás után is érvényes marad. Ha a jóváhagyó csoportot `CODEOWNERS`-szel adod meg, tudd, hogy az csak a **fájlokhoz** rendel tulajdonost: a „Tesztelő” és a „Fejlesztő” szerep szerinti kötelező párt a `CODEOWNERS` nem fejezi ki, azt a szolgáltató csapat-szintű policy-jének kell megadnia.

---

**A CI fő ágensének modellje** nem a szolgáltatónál dől el, hanem a telepítéskor: a `prompts/models.json` `<platform>.ci_agent` bejegyzése (modell + effort) a `.ci/ci-run-skill.sh`-ba égetve — a szolgáltatónál csak az ágens kulcsa kell (lent, *Titkok*). Változtatás: a `models.json`, majd a keret újratelepítése a pipeline-ban.

## Titkok

**A titok környezeti változóban él, és a script olvassa ki — soha nem parancssori argumentumként.** Az ágens shell-parancsokat futtat, és a parancs **szövege** bekerül a transzkriptbe, a `check-log.md`-be és a CI-naplóba: egy webhook-URL parancssori argumentumként három helyre szivárogna ki, és onnan nem szedhető vissza. CI-ben ez **súlyosabb**, nem enyhébb: a job-log gyakran a szervezet bármely tagjának olvasható.

**A `conventions.md`-be csak a NÉV kerül, az ÉRTÉK soha.** Lokálisan a titkok a projekt gyökerének **`.alespec-secrets/`** mappájában élnek (`NÉV=érték` sorok, gitignore-olt): a scriptek (a `ci-run-review-merge.sh` és a plugin-példányok a nyilvános `alespec_plugin.py` segédmodulon át) az indulásukkor **szövegként** beolvassák (nem `source`), a már beállított env var **nyer** (CI-ben a titok-tár injektál, fájl nélkül), és csak a nevet írják ki, az értéket soha. Egy plugin-példány configjába (`.alespec-plugins/instance/<példány>/config.json`, követett) is csak a titok **neve** kerül. A **nem titkos** gépi beállítások a **követett** `.alespec-env/` mappában állhatnak — a CI-ben ugyanaz a fájl, mint a fejlesztő gépén; a sorrend: környezeti változó → `.alespec-secrets/` → `.alespec-env/`. **Régi alak** (a keret régi `secrets/` mappája az új nélkül): a CI-belépő `exit 2`-vel megáll, és felsorolja a kézi lépéseket.

| titok | mire kell | ki olvassa | a név |
|---|---|---|---|
| provider token | git push · státusz-kiírás · PR-komment | a CI-belépő | **fix**: GitHub `GH_TOKEN` · GitLab `GITLAB_TOKEN` · Azure `SYSTEM_ACCESSTOKEN` |
| ágens API-kulcs | a validálás (review, javítás) | maga az ágens CLI | **fix**: `ANTHROPIC_API_KEY` · `CURSOR_API_KEY` · `GEMINI_API_KEY` (az `antigravity` ág, lásd lent) · … |
| Sonar-szerver tokenje (ha a projekt `sonar-remote` példányt köt be) | a `validate_scan` pont kódelemzése | a `sonar-remote` plugin | **konfigurálható**: a példány `token_env` beállítása adja a NEVÉT (például `SONAR_REMOTE_TOKEN`); a CI-ben a `SONAR_TOKEN` tartalékként is jó. A cím és a kulcs nem titok, a példány configjában áll — a CI-ben a `SONAR_HOST_URL`, a `SONAR_PROJECT_KEY` és a `SONAR_ORGANIZATION` felülírja (lásd lent: [Sonar a központi CI-ben](#sonar-a-központi-ci-ben)); a `sonar-local` példánynak nincs tokene |
| értesítés (Slack / Teams webhook) | az `after_merge` pont egy `webhook` példánya | a `webhook` plugin | **konfigurálható**: a példány `url_env` beállítása adja a NEVÉT (például `TEAM_SLACK_WEBHOOK_URL`) |
| Atlassian-token és a fiók e-mail-címe (ha a projekt `jira` váltó példányt köt be) | a ciklus jegyeinek léptetése (`after_create_pr`, ha a CI nyitja a PR-t); központi CI mellett **mindig kell**, mert a PR körének előellenőrzése a `before_validate`-re kötött példány `check`-jét is futtatja — bár ott a CI-ben nincs váltás | a `jira` plugin | **konfigurálható**: a példány `token_env` és `user_env` beállítása adja a NEVÉT (például `ATLASSIAN_TOKEN`, `ATLASSIAN_USER`); Cloudnál fiókhoz kötött Atlassian Cloud API-token |

> **Két különböző hitelesítés, könnyű összekeverni:** a **git push** a credential helperen megy, az **API-hívás** (státusz, PR-állapot, merge) a tokenen. Ugyanaz a token szolgálhatja mindkettőt, de a beállításuk **külön lépés**.

**Az `antigravity` ág hitelesítése — két út.** Elsődleges a **`GEMINI_API_KEY`** (CI-secret; helyben a `.alespec-secrets/`-ből is, a `ci-run-review-merge.sh` betölti): a kulcs önmagában nem elég, a CLI mellé `modelProvider: "gemini"` beállítást kér — ezt a `ci-run-skill.sh` írja a futtató `settings.json`-jába. Kulccsal csak Gemini-modellek érhetők el; **ingyenes kulccsal a választható Pro nem fut** (`429`, `limit: 0`), és a napi keret (a korábbi alapmodellnél, a `gemini-3.8-flash-medium`-nál is) (modellenként 20 kérés) egy validálási futáshoz is kevés — fizetős kulcs kell. **Tartalék a tokenfájl** (`~/.gemini/antigravity-cli/antigravity-oauth-token`, a pipeline teszi a helyére; csak olvashatóan csatolva is működik): egy személyes fiók tokenje, ezért csak tartalék. A tokenfájl csak kulcstartó (D-Bus) nélküli gépen keletkezik — egy fejlesztői gépen a CLI a rendszer kulcstartójába jelentkezik be —, ezért a CI-hez szánt fájl egy D-Bus nélküli konténerben, megőrzött `~/.gemini` kötettel végzett bejelentkezésből jön. Ha mindkettő megvan, a kulcs nyer (a selftest kiírja). A futtató `~/.gemini`-je legyen írható: a CLI ott hoz létre projekt-beállítást.

**Előfeltétel-ellenőrzés a drága lépés előtt.** Az ágens-futás **előtt** a script megnézi, hogy minden szükséges változó jelen van-e — nem az érvényességüket, csak a meglétüket —, plusz egy írás nélküli `git push --dry-run` próbával azt, hogy a push-jog tényleg megvan. Hiányzó változó → `exit 2`, beszédes hibával, ami a **változó nevét** írja ki, az értékét soha. A plugin-példányok titkait a `plugin-run.py --preflight` nézi ugyanitt: minden bekapcsolt `command` példány `check`-je, amely a CI-ben futó pontra (a validálás három pontja, `after_merge`) van kötve — egy értesítő `webhook` példány hiányzó titka így az ágens indítása előtt állítja meg a kört, nem a végén marad néma. A `check` akkor is nézi a titkot, ha a példány azon a ponton a CI-ben nem dolgozik: a `jira` váltó példánya a `before_validate`-en nem vált, a tokenje mégis kell. A `jira` `check`-je a CI-ben Jirát nem hív, csak a titkok meglétét nézi. **A néma átlépés a legrosszabb:** a fejlesztő azt hinné, értesülne, ha baj lenne.

**Lokális mód (`--local`) — ugyanaz a kör a fejlesztő gépéről, CI nélkül.** A gépen általában már megvan mindkét bejelentkezés, amit a CI-ben titokként kell átadni. A `--local` ezeket fogadja el:

| amit a CI-ben env var ad | `--local` alatt |
|---|---|
| `GH_TOKEN` | ha nincs beállítva, a `gh auth token` adja (a helyi `gh` bejelentkezés); az `AS_PROVIDER` alapból a bedrótozott `CI_PROVIDER`, ennek híján `github` |
| `GITLAB_TOKEN` | ha nincs beállítva, a helyi `glab` bejelentkezés (`glab auth status`) — a token nem kerül változóba, minden GitLab-hívás a `glab`-on megy. Kijelentkezett `glab` → `exit 2` (`glab auth login`) |
| `ANTHROPIC_API_KEY` / `CLAUDE_CODE_OAUTH_TOKEN` (`claude-code` ágens) | nem kell: a `claude auth status` igazolja a helyi bejelentkezést, és a `claude -p` azzal fut. Kijelentkezett `claude` → `exit 2` (`claude auth login`) |
| `GEMINI_API_KEY` (`antigravity` ágens) | nem kell, ha a tokenfájl a helyén van, vagy ha az `agy` a gépen be van jelentkezve (a kulcstartóba is): a `--local` az `agy models` sikerét elfogadja |
| `AS_HEAD_REF` · `AS_BASE_REF` · `AS_HEAD_SHA` | nem kell: az aktuális ág, az origin alapága (`main`), az ág feje |
| a git push hitelesítése | a gép saját credential helpere vagy SSH-kulcsa |
| a Sonar tokene | a `sonar-local` példánynak nem kell: a keret konténere token nélkül fut. A `--local` kör a fejlesztő gépén fut, ezért a példányok a gépre szóló beállításuk szerint futnak (`skip_in_ci` / `only_in_ci`); egy `sonar-remote` példány tokene `--local` alatt is kötelező, ha a példány a gépen is fut |

**Két védelem, ami csak lokálisan fut**, mert a CI friss checkoutot kap, a fejlesztő gépe nem: a követett fájlokban **nem lehet commitolatlan módosítás**, és a helyi ág **nem járhat az origin előtt** — különben egy félkész helyi változás a bizonyíték-committal a PR-re kerülne, a review pedig mást értékelne, mint ami a PR-en van. Mindkettő `exit 2`, a teendővel.

**A kör egyébként azonos**: a fő branch behozása, validálás, bizonyíték-push és pipa — **beolvasztás nincs**, a PR nyitva marad a GitHubon. Próbához `--local --dry-run`. A `claude-code`-on és az `antigravity`-n kívüli ágensnél (`cursor`, …) a kulcs lokálisan is kötelező marad: a helyi bejelentkezésüket a script nem tudja ellenőrizni, és a `cursor-agent` kulcs nélkül is `exit 0`-val lép ki.

**A validálás ellenőrzéseit a plugin-példányok adják, a környezetet a pipeline.** A kódelemzés és a szkennerek a `validate_scan` pont plugin-példányai (`.alespec-plugins/`), helyben és a CI-ben is ugyanazok — a validálás a pont-futtatón (`plugin-run.py`) át hívja őket; az `implement` fázis gyors ellenőrzései az `implement_check` pont példányai. A pipeline csak a környezetet adja: a futtatóképet (a konténer-futtatót, ha egy példány konténerben elemez), a hálózatot és a titkokat. A pontokról, a példányokról és a gyári pluginokról: [Pluginok](plugins.md#anchors).

**A Sonar két külön plugin, nem két mód.** A `sonar-local` a keret saját konténere (`ale-spec.managed=local` címke, `127.0.0.1`, token nélkül, alap-scannel; a validálás végén a takarítása leállítja) — ez az alap-példány, `01-sonar-local`, alapból `skip_in_ci: true`, mert egy CI-futtatón ritkán van elég memóriájú konténer-futtató. A `sonar-remote` egy meglévő szerver (céges SonarQube, SonarCloud, útvonal-előtag alatti szerver); a CI-ben PR-elemzést végez. A szokásos céges beállítás: a gépen a `sonar-local`, a CI-ben egy `sonar-remote` példány `only_in_ci: true`-val. Mindkét plugin maga dönti el a környezetéből (`CI=true`), hogy neki szól-e a futás; ha nem, `SKIPPED`-et ad, az okkal. A beállításuk: [Pluginok — `sonar-local`](plugins.md#sonar-local) és [`sonar-remote`](plugins.md#sonar-remote).

**A CI-ben futó ágens biztonsága.** Az ágens a PR tartalmát olvassa és shell-parancsokat futtat a titkokkal teli környezetben — ez a kör legnagyobb kockázata.

- **A javító hurok csak saját ágú PR-en indul.** Forkból nyitott PR-en a validálás javítás nélkül fut (lásd fent a *Forkból nyitott PR* bekezdést, [A `ci-run-review-merge.sh` belső működése](#a-ci-run-review-mergesh-belső-működése) alatt): nincs push és nincs komment.
- **A token a legszűkebb jogokkal fut.** GitHubon a példa-pipeline a `contents: write` (a bizonyíték és a javítás push-olása), a `statuses: write` (a pipa) és a `pull-requests: write` (a komment) jogot kéri, mást nem. Azure-on a `Contribute` és a `Contribute to pull requests` (lásd: [Amit a szolgáltatónál be kell állítani](#amit-a-szolgáltatónál-be-kell-állítani)). GitLabon a projekt-token `api` és `write_repository` hatókörrel, Developer szereppel.
- **Ajánlás: bezárt, eldobható futtató környezet.** Konténer vagy egyszer használatos runner, amelynek a hálózata csak a szükséges végpontokra (a szolgáltató, az ágens API-ja, a Sonar, egy értesítő webhook) van nyitva, és amely a munkaterületen kívül semmihez nem fér hozzá. Így egy félresikerült ágens-futás kára a futtatóra korlátozódik.
- **A maradék kockázat kimondva:** az ágens látja a job titkait, és a PR szövege (egy komment, egy fájl tartalma) utasítást csempészhet neki. Az írás-hatókör kapu és a szerződés-őr a **repó** tartalmát védi, a titkokat nem. A hurkot ezért megbízható közreműködőkkel dolgozó repóban ajánljuk.

### Sonar a központi CI-ben

Ez a szakasz a **`sonar-remote` plugin** egy példányáé: akkor érvényes, ha a projekt a PR körében a központi CI-ben Sonar-elemzést kér. Ehhez egy `sonar-remote` példány kell (`./alespec plugin setup sonar-remote`, a kódja: `install-plugin.sh sonar-remote`), jellemzően `only_in_ci: true`-val, mellette a gépen futó `01-sonar-local` a saját `skip_in_ci: true` alapértékével. Sonar-példány nélkül a `SONAR_*` változók nem kellenek. A két Sonar-plugin beállítása a fejlesztő gépén és a CI-ben egy helyen: [Pluginok — a Sonar a CI-ben](plugins.md#sonar-ci).

**A CI-ben a job környezete felülírja a példány configját.** A cím, a projekt-kulcs és a szervezet a példány configjában is állhat (nem titok); a CI-ben a plugin a `SONAR_HOST_URL`, a `SONAR_PROJECT_KEY` és a `SONAR_ORGANIZATION` változót veszi előbbre, a tokent a példány `token_env`-jében megnevezett változóból, ennek híján a `SONAR_TOKEN`-ből olvassa. GitHubon: *Settings → Secrets and variables → Actions* — a **Variables** fülön a `SONAR_HOST_URL` (például `https://sonarcloud.io`), a `SONAR_PROJECT_KEY` és, ha a szerver kéri (SonarCloud), a `SONAR_ORGANIZATION`; a **Secrets** fülön a token. Mind a job `env:` blokkjába kerül (a minta-pipeline-okban már benne van):

```yaml
    env:
      SONAR_HOST_URL: ${{ vars.SONAR_HOST_URL }}
      SONAR_PROJECT_KEY: ${{ vars.SONAR_PROJECT_KEY }}
      SONAR_ORGANIZATION: ${{ vars.SONAR_ORGANIZATION }}
      SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
```

- **A hiányzó változó a drága ágens-futás előtt megállítja a kört:** a belépő előellenőrzése (`plugin-run.py --preflight`, benne a `sonar-remote` példány `check`-je) a nevével és a teendővel nevezi meg (`exit 2`). A hiányzó `SONAR_ORGANIZATION` önmagában nem hiba — a szerver mondja meg, kell-e.
- **Az előellenőrzés a változókon túl** azt is nézi, hogy a szerver válaszol-e és elfogadja-e a tokent; a PR azonosítóját (`AS_PR_ID`) a belépő az előellenőrzés előtt feloldja és exportálja.
- **A `sonar-local` a CI-ben:** alapból `SKIPPED` (`skip_in_ci: true`). Ha a futtatón van podman vagy docker-in-docker és elég memória, a `skip_in_ci: false` mellett ott is fut — ekkor az alap-scan minden futásban lefut, mert a konténer egyetlen futásra indul.
- **Az elemzés PR-elemzés:** a `sonar-remote` a scanner parancsához fűzi a szervezetet és a PR három kapcsolóját (`sonar.pullrequest.key`, `.branch`, `.base`, az `AS_PR_ID`, `AS_HEAD_REF`, `AS_BASE_REF` értékéből), és a PR Quality Gate-jét olvassa; a kulcs itt állandó, ciklus-utótag nélkül, alap-scan nincs. Az „új kód” a PR változása; a fő ág elemzése érintetlen marad. **Community szerveren** a PR-elemzés nem megy: a plugin előbb lekérdezi a szerver kiadását (`/api/navigation/global`), és Community kiadásnál a PR-elemzés helyett a ciklus-projektet elemzi, mint a fejlesztő gépén — a kulcs a példány `project_key`-éből `<project_key>-cycle-NN` (a `SONAR_PROJECT_KEY` itt nem számít), ha a projekt még nincs a szerveren, előbb alap-scan a ciklus alap-commitjáról; a válasz kimondja („Community edition: cycle project analysis instead of pull request analysis”). Fizetős kiadáson a PR-elemzés marad.
- **A projektnek már léteznie kell** az állandó kulccsal: a `404` itt hiba, nem „még nincs projekt” — egy privát projekt jogosulatlan kérésre is `404`-et ad, ezért a kulcsot, a szervezetet és a token jogát is nézd meg.
- **SonarCloud-projekten kapcsold ki az automatikus elemzést** (*Administration → Analysis Method*): a CI-ből futó elemzés mellett nem futhat.
- **Azure Pipelines:** ugyanezek a nevek kellenek pipeline-változóként (`SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION`), a token titkos változóként, a job környezetébe kötve; recept és minta még nincs hozzá (az Azure-út 🚧).

---

## A pipeline-minták

> **A minták fájlok a keret repójában**, az [`examples/CI-integration/`](../../examples/CI-integration/README.md) mappában: [`github-pr-round.example.yml`](../../examples/CI-integration/github/github-pr-round.example.yml) (a PR köre a `claude-code` ágenssel), [`github-pr-round-antigravity.example.yml`](../../examples/CI-integration/github/github-pr-round-antigravity.example.yml) (ugyanez az `antigravity` ágenssel — a teljes kör lefutott vele) és [`github-test-management.example.yml`](../../examples/CI-integration/github/github-test-management.example.yml) (teszt-menedzsment feltöltés a cikluson kívül); a mappa [README-je](../../examples/CI-integration/github/README.md) sorolja a beállítandó titkokat és változókat. Az Azure Pipelines változat 🚧 **under development** (mert a PR-kezelés — a pipa és a komment — valódi Azure szervezet ellen még nem futott) — csak lent, a [Futtatási példák](#futtatási-példák) között. A telepítő pipeline-fájlt **nem ír** a projektbe: a pipeline-fájl a **projekt tulajdona** — a mintát kézzel másold a `.github/workflows/` alá, és a sajátodként szerkeszd. A GitLab-minta: [`gitlab-pr-round.example.yml`](../../examples/CI-integration/gitlab/gitlab-pr-round.example.yml) (merge request pipeline, a `claude-code` ágenssel; a mappa [README-je](../../examples/CI-integration/gitlab/README.md) a változókat és a beolvasztás beállításait sorolja).

A pipeline maga **rövid**, mert az egész vezénylés a `.ci/` belépőben él. Négy lépésre zsugorodik:

```
1. projekt checkout        (ref = head.ref · fetch-depth 0 · persist-credentials)
2. alespec klón          (main — vagy --branch <címke>)
3. install.sh … --force --sdd-mode centralized --ci-agent …
4. bash .ci/ci-run-review-merge.sh
```

**A GitHub-minták `branches:` szűrője:** a PR-kör csak a fő ágra (a `conventions.md` `PR target branch` mezője) nyitott PR-en indul; a spec / terv külső review-jának PR-je a ciklus ágára megy. Egy régi, szűrő nélküli pipeline sem fut le rajta: a futtató az elején felismeri, és zölden kilép.

Plusz egy ötödik, ami **mindig lefut**: egy `always()` ág, ami kiteszi a piros pipát, ha a fő script elszállt (timeout, OOM, runner-vesztés). Enélkül a PR a státusznévre kötött policy miatt **örökre, némán várna**. Ez a kiírás ezért **önálló scriptben** él (`.ci/ci-status.sh`) — ha abban a scriptben lenne, ami épp meghalt, nem lenne mivel kitenni. A `--only-if-missing` kapcsoló gondoskodik róla, hogy ez az ág ne írja felül a már kint lévő zöld pipát.

**A `--force` nem ír felül mindent.** A pipeline újratelepítése a helyben módosított keretfájlokat felülírja, de két esetben megáll, érthető üzenettel: ha a célprojektben egy **régi, fájllista nélküli** telepítés áll (a nyilvántartásban nincs `"schema": 2`, vagy nyilvántartás sincs, de a keret mappáiban legalább öt keretfájl áll), és ha a keret egyik helyén **a projekt saját fájlja** áll (pl. egy saját `.claude/agents/<név>.md`). Mindkettő egyszeri, helyi teendő: a régi telepítés keret-mappáinak törlése és egy helyi újratelepítés commitolva, illetve a saját fájl átnevezése — a részletek a [Frissítés](upgrade.md) hibaelhárításában. **A Copilot munkamenet-modellje** a pipeline `--force`-os újratelepítésénél felülíródik, ha a projekt nem tartotta meg tudatosan; a korábban megtartott (`--on-copilot-settings keep` vagy interaktív „megtartás”) értéket a `--force` sem írja felül, a kimenet figyelmeztet — felülírni `--on-copilot-settings overwrite`-tal lehet.

**A telepítő flagjeit a pipeline hordozza** (`--platform`, `--prompt-lang`, `--project-lang`, `--sdd-mode`, `--ci-agent`, `--git-provider`), négy szolgáltatónál külön. Ez a tulajdon-határ szerint rendben van, és **nem logika-duplikáció, hanem konfiguráció**; a klónozás pedig eleve deklaratív, minden CI natívan fejezi ki, és a `fetch-depth`/`ref`/`persist-credentials` **csak ott** állítható.

**Melyik keretverzió fut a CI-ben.** Ág nélküli klón (`git clone --depth 1 <az-alespec-repó-url>`) a távoli `HEAD`-et, vagyis a keret fő ágát (`main`) hozza. Nincs verzió-rögzítő mező a `conventions.md`-ben. A következmény kimondva: a CI **frissebb keretverzióval** futtathatja a ciklusvéget, mint amivel a fejlesztő a `00`–`08` fázisokat végigvitte. A védelem a keret **visszafelé kompatibilitása**; aki rögzített változatot akar, a klónban nevezi meg: `git clone --depth 1 --branch <címke> <az-alespec-repó-url> …` (a minta-pipeline megjegyzésben mutatja). A ténylegesen telepített verzió a telepített `alespec-install.json`-ban és a ciklus mappájának `ale-spec.version` fájljában látszik.

### Teszt-menedzsment (pl. TestDino) — a pipeline-ban, a cikluson KÍVÜL

```mermaid
flowchart LR
    classDef ci    fill:#f3e8ff,stroke:#8b5cf6,color:#1e293b;
    classDef ext   fill:#f1f5f9,stroke:#64748b,color:#1e293b,stroke-dasharray: 5 3;

    PR["<b>PR review and merge</b><br/><i>az SDD vége — .ci/ci-run-review-merge.sh</i>"]:::ci
    subgraph DT[" "]
        direction TB
        DEV["<b>dev-test</b><br/><i>projekt CI/CD</i>"]:::ext
        TM["<b>test manager</b><br/><i>pl. TestDino — feltöltés</i>"]:::ext
        DEV --> TM
    end
    LIVE["<b>live deploy</b><br/><i>projekt CI/CD</i>"]:::ext

    PR --> DT
    DT --> LIVE
```

*A lila doboz az SDD ciklus része, a szaggatott keretesek a projekt CI/CD-jéé: a teszt-menedzsment a dev-teszt eredményeit kapja, a cikluson kívül.*

A teszteredmények külső teszt-menedzsment rendszerbe küldése (**TestDino**, ReportPortal, Qase, vagy bármi más) a **projekt CI-jének** a dolga, nem az SDD ciklusé. Ez ugyanaz a határhúzás, mint a merge utáni oldalon: **az SDD a PR beolvasztásáig tart**, és ami a trendről, a flaky-tesztekről és a cikluson átnyúló képről szól, azt a git nem tudja megőrizni — tehát nem is ciklus-bizonyíték.

- **A ciklus bizonyítéka a commitolt `test-report/<fázis>/` készlet marad.** Egy feltöltés — sikeres vagy bukott — ezt nem helyettesíti és nem érvényteleníti: egy 502-es SaaS nem tehet pirossá egy zöld kört.
- **A helye a pipeline-ban van**, a `.ci/ci-run-review-merge.sh` hívása **után** (vagy a projekt saját, a merge utáni jobjában), a projekt saját recept szerint. A TestDino a Playwright **reporter-láncában** streamel — a riporter-blokk a projekt `playwright.config.ts`-ébe kerül, a token (`TESTDINO_TOKEN`) a pipeline titok-tárából jön, **soha** nem parancssorból. ⚠ A TestDino riporter-csomagja **Node ≥ 22.12**-t követel: régebbi Node-on be sem töltődik, és az egész teszt-futást megöli.
- **Mérve:** a TestDino-bekötés **éles fiókkal**, végponttól végpontig ki van próbálva (2026-09-22). Egy tanulság, ami minden szolgáltatóra áll: rossz tokennel a futtató `exit 0`-val, **zölden** végez, miközben semmi nem töltődött fel — a feltöltés csak akkor tekinthető megtörténtnek, ha a **futás-URL megjelent**.

- **Példa:** egy GitHub Actions job, ami a beolvasztás után dev környezetre telepít, lefuttatja a dev-tesztet a TestDino riporterrel, és a futás-URL alapján ellenőrzi, hogy a feltöltés tényleg megtörtént: [`examples/CI-integration/github/github-test-management.example.yml`](../../examples/CI-integration/github/github-test-management.example.yml). A telepítő **nem** másolja, és az alespec semmi nem hívja — minta a projekt saját CI-jéhez.



### Futtatási példák

Minden példa **szó szerint kimásolható**; a `<…>` helyőrzőket a projekt tölti ki. A szkriptek naplósorai a projekt nyelvén szólnak (a nyelvi táblából); a lenti kimenet-részletek egy magyar projekt valódi futásából valók. **Valódi futtatással ellenőrizve (2026-10-09):** a `--dry-run` és a `--local --dry-run` (egy központosított módban telepített próbaprojekten, `origin` bare repóval, zöld, hiányzó-tokenes, `conventions.md` nélküli és Sonar-szakasz nélküli esetben, magyar és angol projekt-nyelven), a `ci-run-skill.sh --selftest` és a `--resolve-cycle`. A szolgáltatói API-t érintő hívások (`ci-status.sh`, a teljes kör) éles PR nélkül nem futtathatók — ezeket a szerződésük szerint írtuk le.

**1. Telepítés a CI-ben** — a pipeline klónozza a keretet, és a teljes flag-készlettel telepít (a script maga nem klónoz és nem telepít):

```bash
# ág nélkül: a keret fő ága (main); rögzített változat: --depth 1 --branch <címke>
git clone --depth 1 <az-alespec-repó-url> "$RUNNER_TEMP/ale-spec"
"$RUNNER_TEMP/ale-spec/install.sh" --platform claude --prompt-lang en --project-lang hu \
  --path . --force --sdd-mode centralized --ci-agent claude-code
```

**2. A fő belépő, alapeset** — a kötelező env varok, aztán egyetlen hívás:

```bash
export AS_PROVIDER=github
export AS_BASE_REF=main                         # a PR cél-ága
export AS_HEAD_REF=feature/cycle-05-demo        # a PR forrás-ága
export AS_HEAD_SHA=<a PR forrás-commitja>
export GH_TOKEN=<a szolgáltató tokene>          # push · pipa · PR-komment
export ANTHROPIC_API_KEY=<az ágens kulcsa>      # a CE5 validálás
bash .ci/ci-run-review-merge.sh
```

**3. Explicit ciklussal** — ha a PR diffje nem egyértelmű, vagy kézzel akarod rögzíteni:

```bash
bash .ci/ci-run-review-merge.sh --cycle specs/cycle-05-demo
```

**4. Száraz futás** — minden előfeltételt ellenőriz (a munkaterületet, a telepítést, a ciklus-feloldást, és az előfeltételeket a push-próbával), kiírja a tervet és a kihagyás mostani feltételét, és **nem** futtat ágenst, nem ír, nem push-ol:

```bash
bash .ci/ci-run-review-merge.sh --dry-run
```

```text
── A ciklus
  ✓ a PR diffjéből feloldva: specs/cycle-05-demo
── CE-PRE — előfeltételek (a drága lépés előtt)
  ✓ a conventions.md formátuma: 6
  ✓ GH_TOKEN beállítva
  ✓ push-jog az origin/feature/cycle-05-demo ágra (dry-run)
── DRY-RUN — a terv
  ciklus: specs/cycle-05-demo · forrás-ág: feature/cycle-05-demo · cél-ág: main · szolgáltató: github
  a kihagyás feltétele most: …
  CE9 → CE4 merge origin/main → CE4/b verzió-léptetés → CE5 as-validate (pr-validate/,
      kihagyható, ha a helyi PASS ugyanerre a kódra szól) → CE6 bizonyíték push → CE7 pipa → CE7/b roadmap-lezárás (a beolvasztás a PR-en az emberé)
  ✓ minden előfeltétel megvan — exit 0
```

Hiányzó tokennél ugyanez `exit 2`-vel áll meg, a változó **nevével** és azzal, melyik lépéshez kell — a pipához és a PR-kommenthez (a CI naplójában látott lépés-azonosítók: [Hibaelhárítás](troubleshooting.md#szójegyzék)).

**5. Sonarral (egy `sonar-remote` példány, `only_in_ci: true`)** — a scanner parancsa a példány `scanner_command` beállítása (alapból a hivatalos scanner-konténer, ehhez a futtatón podman vagy docker kell). A CI-ben a szerver adatai a job környezetéből felülírják a példány configját (lásd [Sonar a központi CI-ben](#sonar-a-központi-ci-ben)); a belépő előellenőrzése (`plugin-run.py --preflight`) a változókat és az elérést a drága lépés előtt nézi, a plugin a Quality Gate-et az API-ból kérdezi — a token **kötelező** (különben `exit 2`):

```bash
export SONAR_HOST_URL=<a Sonar szerver címe>
export SONAR_PROJECT_KEY=<a projekt állandó kulcsa>
export SONAR_TOKEN=<a Sonar tokene>
bash .ci/ci-run-review-merge.sh
```

**6. Időkorlátok és a CI-szerző felülbírálása.** Az `AS_VALIDATE_TIMEOUT` becslése: egy teljes validálási kör ideje × 4 (az első kör és a három javítási kísérlet utáni megerősítő körök), plusz tartalék; a pipeline job-időkorlátja ennél nagyobb legyen, hogy a belépő maga állhasson meg, a bizonyítékkal:

```bash
export AS_VALIDATE_TIMEOUT=6300        # a CE5 teljes validálásának időkorlátja, mp (alap: 10800)
export AS_PR_FROM_FORK=false           # forkos PR-en true: javítás nélkül fut
export AS_CI_GIT_NAME='alespec CI'     # a CI commitjainak szerzője
export AS_CI_GIT_EMAIL='ci@example.com'
bash .ci/ci-run-review-merge.sh
```

**7. Azure DevOps változat** — 🚧 **under development**: a PR-kezelés (a PR Status pipa és a komment) valódi Azure szervezet ellen még nem futott:

```bash
export AS_PROVIDER=azure
export AS_PR_ID=<a PR azonosítója>             # Azure-on kötelező (CE-ID)
export SYSTEM_ACCESSTOKEN=<a build tokene>
bash .ci/ci-run-review-merge.sh
```

**7a. GitLab változat** — merge request pipeline-ban az `AS_HEAD_REF`, az `AS_BASE_REF` és az `AS_PR_ID` a futtató változóiból jön; a szolgáltatót a `--git-provider gitlab`-bal telepített `.ci/` maga is tudja:

```bash
export AS_PROVIDER=gitlab                       # elhagyható: a bedrótozott CI_PROVIDER vagy a GITLAB_CI is megmondja
export GITLAB_TOKEN=<projekt-token>             # api + write_repository: push · pipa · MR-komment
export GITLAB_HOST=<https://gitlab.example>     # saját üzemeltetésű GitLabnál
export ANTHROPIC_API_KEY=<az ágens kulcsa>      # a CE5 validálás
bash .ci/ci-run-review-merge.sh
```

**8. A pipa kézzel / az `always()` ág** — ha a fő script elszállt, a piros pipa akkor is kikerül; a `--only-if-missing` a már kint lévő zöldet nem írja felül:

```bash
bash .ci/ci-status.sh failure --only-if-missing --description "a job elszállt"
bash .ci/ci-status.sh --query --sha "$AS_HEAD_SHA"     # success · failure · pending · none
```

**9. Egy skill önállóan** — a CI-adapter (`ci-run-skill.sh`):

```bash
bash .ci/ci-run-skill.sh as-validate specs/cycle-05-demo --folder pr-validate   # egy skill, a kapuk verdiktjével
bash .ci/ci-run-skill.sh --resolve-cycle                 # csak a feloldott ciklus (beolvadt PR-en az ág nevéből)
bash .ci/ci-run-skill.sh --selftest                      # a bedrótozott ágens próbája (a 00 is futtatja)
```

Copilot-ágensnél a `--selftest` azt is ellenőrzi, hogy a `copilot instruction list` nem sorol statikusan betöltött keret-utasításfájlt (a régi telepítési alak), és hogy a `copilot skill list` ismeri az `as-validate` skillt — a CI a skillt név szerint hívja. Bármelyik hiánya `exit 2`; a megoldás az újratelepítés.

**10. GitHub Actions job** — a teljes, magyarázott job a [`github-pr-round.example.yml`](../../examples/CI-integration/github/github-pr-round.example.yml) minta (másold a `.github/workflows/alespec-pr-round.yml` alá); a környezete és a lépései röviden:

```yaml
    timeout-minutes: 120      # egy teljes kör × 4 + tartalék; nagyobb, mint az AS_VALIDATE_TIMEOUT
    env:
      AS_PROVIDER: github
      AS_BASE_REF: ${{ github.base_ref }}
      AS_HEAD_REF: ${{ github.head_ref }}
      AS_HEAD_SHA: ${{ github.event.pull_request.head.sha }}
      AS_PR_ID: ${{ github.event.pull_request.number }}
      AS_VALIDATE_TIMEOUT: '6300'
      GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
      # + a sonar-remote példány négy sora, ha a CI-ben ilyen példány fut (lásd Sonar a központi CI-ben)
    steps:
      - uses: actions/checkout@v4      # ref: head_ref · fetch-depth: 0 · persist-credentials: true
      - run: npm install -g @anthropic-ai/claude-code
      - run: |
          git clone --depth 1 <az-alespec-repó-url> "$RUNNER_TEMP/ale-spec"
          "$RUNNER_TEMP/ale-spec/install.sh" --platform claude --prompt-lang en --project-lang hu \
            --path . --force --sdd-mode centralized --ci-agent claude-code
      - run: bash .ci/ci-run-review-merge.sh
      - if: always()
        run: bash .ci/ci-status.sh failure --only-if-missing --description "a job elszállt"
```

**11. Teljes Azure Pipelines job** (`azure-pipelines.yml`) — 🚧 **under development**, ugyanezzel a szerkezettel:

```yaml
trigger: none
pr:
  branches:
    include: [main]

pool:
  vmImage: ubuntu-latest

variables:
  AS_PROVIDER: azure

steps:
  - checkout: self
    fetchDepth: 0
    persistCredentials: true
  - bash: npm install -g @anthropic-ai/claude-code
    displayName: Az ágens CLI-je
  - bash: |
      # ág nélkül: a keret fő ága (main); rögzített változat: --branch <címke>
      git clone --depth 1 <az-alespec-repó-url> "$(Agent.TempDirectory)/ale-spec"
      "$(Agent.TempDirectory)/ale-spec/install.sh" --platform claude --prompt-lang en --project-lang hu \
        --path . --force --sdd-mode centralized --ci-agent claude-code
    displayName: alespec telepítés
  - bash: bash .ci/ci-run-review-merge.sh
    displayName: A fő branch behozása, validálás
    env:
      AS_BASE_REF: $(System.PullRequest.TargetBranch)
      AS_HEAD_REF: $(System.PullRequest.SourceBranch)
      AS_HEAD_SHA: $(System.PullRequest.SourceCommitId)
      AS_PR_ID: $(System.PullRequest.PullRequestId)
      SYSTEM_ACCESSTOKEN: $(System.AccessToken)
      ANTHROPIC_API_KEY: $(ANTHROPIC_API_KEY)
  - bash: bash .ci/ci-status.sh failure --only-if-missing --description "a job elszállt"
    displayName: Piros pipa, ha a fő lépés elszállt
    condition: always()
    env:
      AS_HEAD_REF: $(System.PullRequest.SourceBranch)
      AS_PR_ID: $(System.PullRequest.PullRequestId)
      SYSTEM_ACCESSTOKEN: $(System.AccessToken)
```

_A `refs/heads/` előtagot a belépő maga levágja; a `refs/pull/N/merge` detached checkoutról a munkaterület-lépés áll át a forrás-ágra._

**12. Lokális futás CI nélkül** — a fejlesztő gépén, a ciklus **felküldött** ágán (tiszta munkafa, minden commit push-olva), a gép meglévő `gh` és `claude` bejelentkezésével. `GH_TOKEN`, `ANTHROPIC_API_KEY` / `CLAUDE_CODE_OAUTH_TOKEN` és git push token nem kell, és a `01-sonar-local` példányhoz sem — az a gépen token nélkül fut (lásd *Lokális mód* a [Titkok](#titkok) szakaszban, és a 13. példát):

```bash
gh auth status && claude auth status --text      # egyszer: mindkettő be van jelentkezve?
bash .ci/ci-run-review-merge.sh --local --dry-run
```

```text
ci-run-review-merge.sh — /…/proj (lokális mód)
── CE1 — munkaterület (a pipeline checkoutjának átvétele)
  ✓ forrás-ág: feature/cycle-01-demo @ c517ced · teljes history
  ✓ lokális mód: tiszta munkafa, a helyi ág az originnel egyezik
── CE-PRE — előfeltételek (a drága lépés előtt)
  ✓ a conventions.md formátuma: 6
  · lokális mód: a GH_TOKEN a helyi `gh` bejelentkezésből (gh auth token)
  ✓ GH_TOKEN beállítva
  ✓ lokális mód: a claude-code a helyi bejelentkezéssel fut (claude auth status)
  …
  ✓ minden előfeltétel megvan — exit 0
```

A **teljes kör** ugyanígy, `--dry-run` nélkül — ⚠ ez **tényleg** validál, push-ol, pipát tesz ki és lezárja a roadmapot — beolvasztani nem fog, a PR-t utána te olvasztod be. Demóhoz eldobható repón vagy ciklus-ágon:

```bash
bash .ci/ci-run-review-merge.sh --local
```

`--local` nélkül a script CI-módban fut, és a `claude-code` ágens kulcsát env varból kéri (`✗ hiányzik az ANTHROPIC_API_KEY (vagy CLAUDE_CODE_OAUTH_TOKEN)`) — a helyi bejelentkezést nem nézi.

**13. Lokális futás helyi Sonarral (podman)** — a Sonar egy plugin-példány a `validate_scan` ponton. **(A) A keret konténere: a `01-sonar-local` példány.** Az `/as-project-setup` a projekt beállításakor kérdés nélkül létrehozza; a szabad portot (9100–9399), a konténer és a kötet nevét az első futás választja, és a példány gépenkénti állapotában tartja (`.alespec-env/local/<példány>.json` — a `local/` mappa elrejti magát a git elől); kézzel nem kell `podman run`. A beállítás próbája és a `--local` előellenőrzése:

```bash
python3 .claude/scripts/plugin-run.py --check 01-sonar-local
bash .ci/ci-run-review-merge.sh --local --dry-run
```

```text
── CE-PRE — előfeltételek (a drága lépés előtt)
  ·   01-sonar-local (sonar-local): PASS — podman is installed; the container is created on the first run; project key `shop`
  · a plugin-példányok előellenőrzése rendben (1 `check`)
  …
  ✓ minden előfeltétel megvan — exit 0
```

A konténer `ale-spec.managed=local` címkét visel, `127.0.0.1`-re kötött, tartós kötettel; a validálás végén a példány takarítása (az `after_validate` ponton) leállítja, ha ő indította, és törli a ciklus Sonar-projektjét. Egy címke nélküli (például régi, kézzel indított `sonarqube`) konténerhez a plugin nem nyúl. A `--local` kör a fejlesztő gépén fut, ezért a plugin-példányok nem veszik CI-futásnak (a belépő `AS_CI_LOCAL=1`-et ad): a `01-sonar-local` a `skip_in_ci: true` alapértékkel is fut, egy `only_in_ci: true` `sonar-remote` pedig `SKIPPED`.

**(B) A felhasználó kezelte, tokenes helyi Sonar: egy `sonar-remote` példány.** Ha a gépeden tartósan futó, saját Sonart használsz (nem a keret indítja és állítja le), az egy `sonar-remote` példány (`./alespec plugin setup sonar-remote`): a configjában a cím (`scheme: http`, `host: 127.0.0.1`, `port: 9000`), a kulcs és a token **neve** (`token_env`, például `SONAR_REMOTE_TOKEN`); az értéket te írod a `.alespec-secrets/` egy fájljába:

```bash
printf 'SONAR_REMOTE_TOKEN=%s\n' "<a tokened>" > .alespec-secrets/local.env
python3 .claude/scripts/plugin-run.py --check 02-sonar-remote
bash .ci/ci-run-review-merge.sh --local --dry-run
```

Ha a szerver nem fut vagy a tokent elutasítja, a `check` `FAIL_FATAL`, a teendővel; a plugin a szervert nem indítja el. **Tudnivalók:** a `sonar-local` az első elemzés előtt alap-scant futtat, így az „új kód” kapuja az első körtől mér; SELinuxos gépen a scanner kötete `":/usr/src:z"`; mindkét plugin megvárja a szerver háttérfeldolgozását, mielőtt a Quality Gate-et lekérdezi. A részletek: [Pluginok — a Sonar](plugins.md#sonar).

**14. A kilépő kódok a pipeline-ban** — `0` minden gépi kapu zöld, a pipa kint van, a PR beolvasztásra vár · `1` bukás (elfogyott a három javítási kísérlet, vagy forkos PR-en javítás nélkül bukott; a bizonyíték fent, a piros pipa kint, az `after_merge` pont lefutott) · `2` emberi döntés kell (ütközés, hiányzó terv, drift-javaslat, nyitott `*-questions.md`, hiányzó előfeltétel): A spec / terv külső review-jának PR-jén a `0` nem a kör zöldje: a futtató a kör előtt lépett ki (a naplóban egy sor mondja).

```bash
set +e
bash .ci/ci-run-review-merge.sh
rc=$?
set -e
case "$rc" in
  0) echo "minden gépi kapu zöld — a PR-t az ember olvasztja be" ;;
  1) echo "bukás — a bizonyíték a PR ágán, a riport a ciklus test-report/ mappájában"; exit 1 ;;
  2) echo "emberi döntés kell — lásd a job-logot és a ciklus *-questions.md fájljait"; exit 1 ;;
  *) echo "váratlan kilépő kód: $rc"; exit 1 ;;
esac
```

**15. A verzió-léptetés a CI-ben** — a verzió-léptetés a fő branch egyesítése **után**, a validálás **előtt** fut: a `version-bump.py` a fő branch `VERSION`-jéből számol, beírja a `VERSION`-t, és lefuttatja a `conventions.md` `## Verziózás` szekciójának verzió-szinkron tábláját (modulonként egy sor, a munkakönyvtárából); a léptetés a bizonyíték-committal kerül a PR ágára, tehát a merge-commit része. Segédkód-ciklusban (nincs termék-változás) nem léptet: a `VERSION` és a szinkron-parancs nem fut, csak a nyom kerül a bizonyíték-commitba. **A pipeline dolga egyetlen dolog:** a szinkron-parancs eszköze legyen ott a runneren — pl. egy Maven-projektnél:

```yaml
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '21'
      # … utána az „A fő branch behozása, validálás, pipa” lépés — a CE4/b ebben fut
```

Bukott szinkronnál a léptetés visszaáll, a validálás és a merge nem fut, és a bukás-ág viszi a bizonyítékot, a piros pipát és az `after_merge` pontot. A **tagelés és a kiadás** a projekt CI/CD-jéé, a merge után, a kereten kívül.

**16. Az `antigravity` CI-ág (az `agy` CLI)** — a teljes GitHub Actions job a [`github-pr-round-antigravity.example.yml`](../../examples/CI-integration/github/github-pr-round-antigravity.example.yml) minta; a lényeg:

```bash
set -o pipefail                                                # a hivatalos telepítő: mindig a legfrissebb agy
if ! curl -fsSL https://antigravity.google/cli/install.sh | bash > "$RUNNER_TEMP/agy-install.log" 2>&1; then
  cat "$RUNNER_TEMP/agy-install.log"; exit 1                    # a kimenete csak bukáskor
fi
"$HOME/.local/bin/agy" --version                               # igazolja a CLI-t
export PATH="$HOME/.local/bin:$PATH"
"$RUNNER_TEMP/ale-spec/install.sh" --platform antigravity --prompt-lang en --project-lang hu \
  --path . --force --sdd-mode centralized --ci-agent antigravity --ci-agent-permissions skip
export GEMINI_API_KEY=<fizetős kulcs>                          # vagy a tokenfájl a helyén (lásd a Titkok szakaszt)
export AS_CI_ALLOWED_COMMANDS='command(python -m pytest)'      # csak rules módban kell: a projekt teszt-parancsa
bash .ci/ci-run-skill.sh --selftest                            # verzió, hitelesítés, modell, engedély-mód
bash .ci/ci-run-review-merge.sh
```

**A telepítő kimenete naplófájlba megy:** a saját sorai `ERROR: logging before google.Init` előtaggal kezdődnek — a Go naplózó könyvtárának INFO-sorai (az előtag utáni `I`), nem hibák, és kapcsolóval nem némíthatók; ezért a napló csak akkor íródik ki, ha a telepítő elbukik, sikerkor pedig az `agy --version` sora igazolja a CLI-t (teljes úttal: a `$GITHUB_PATH`-be írt `PATH` csak a következő lépéstől él). Az önfrissítést a `ci-run-skill.sh` kapcsolja ki (`AGY_CLI_DISABLE_AUTO_UPDATE=true` — csak a pontos `true` hat, az `1` vagy a `yes` mellett a frissítő némán elindul), és minden futás naplója kiírja az `agy` verzióját; 1.2.11 alatt a kör megáll. **A modell** a `models.json` `antigravity.ci_agent` kulcsából jön (alap `gemini-4-hydrogen-medium`, erősebb modell választható; a telepítő beégeti, `@inherit` = nincs `--model`). **A verzió rögzítése:** a hivatalos telepítőnek nincs verzió-paramétere, de a platform manifestje (`https://antigravity-cli-auto-updater-974169037036.us-central1.run.app/manifests/linux_amd64.json`) a verziós csomag `url`-jét és `sha512`-jét adja — ezt a párt feljegyezve egy verzió a manifest nélkül is letölthető és ellenőrizhető (letöltés, `sha512sum`, kicsomagolás, a csomagban lévő `antigravity` bináris `agy` néven a PATH-ra). A tároló nem listázható, ezért egy régi verzió URL-je csak feljegyzésből ismert, és nem tudni, meddig marad elérhető; a rögzített párt kézzel kell léptetni.

---

## Hibakezelés

Bárhol megáll a kör — merge-ütközés a behozáskor, kimerült vagy nem javítható validálás, a próba-telepítés környezeti hibája (a hook `4`-es kódja) —, **ugyanaz történik, ebben a sorrendben**:

0. a verzió-léptetés visszaállítása (a `main` érintetlen marad);
1. a **bizonyíték commitolása és push-olása** a forrás-ágra — a bukott kör riportja a fontosabb, és a ciklus ágába kell kerülnie;
2. **piros pipa** a friss head SHA-ra, és egy **PR-komment** a folytatással;
3. az **`after_merge` pont** plugin-példányai, a megállás ágán (`--stopped`) — ha a projekt beállított rajta egy értesítő `webhook` vagy `command` példányt, ez küldi az üzenetet; egy példány hibája itt csak figyelmeztetés;
4. kilépés `1`-gyel (bukás) vagy `2`-vel (emberi döntés).

**A kérdés = STOP.** Ha a skill kérdezni akarna, a kérdés a ciklusmappa `*-questions.md` fájljába kerül, lefut az `after_merge` pont (rajta egy esetleges értesítő példány), és az adapter `exit 2`-vel tér vissza. Kérdésnek számít a nyitott `- [ ]` tétel, és az a kérdésfájl, amely az ágens futása alatt keletkezett vagy változott; a korábbi, lezárt kérdés (`[x]`) a keret szabálya szerint bent marad a fájlban, és nem állítja meg a futást. A PR nyitva marad, a fejlesztő a saját gépén folytatja. **Kitalált válasz gépi futtatásban észrevétlen marad** — nincs ember a hurokban, aki észrevegye.

**Ha a `conventions.md` hiányzik**, a telepítést ellenőrző lépés nem telepítési hibát jelez: a fájlt a projekt-beállítás (`/as-project-setup`) írja, és a PR forrás-ágán commitolva kell lennie — a telepítő nem hozza létre. Hiányzó `.ci/` fájl vagy script esetén az üzenet a fenti futtatási példák telepítési parancsára mutat. A plugin-példányok előellenőrzése (`plugin-run.py --preflight`) a `.alespec-plugins/` bekapcsolt példányait nézi: ha nincs a CI pontjaira kötött példány, ezt egy sorban kimondja, és nem áll meg; egy hibás példány (ismeretlen pont a configban, hiányzó kód, hiányzó titok) megállítja a kört (`exit 2`, a teendővel — jellemzően `./alespec plugin update <példány>`).

**Merge-ütközésnél a keret nem találgat:** `exit 2` és kérdés. Ez a szabály nem CI-specifikus, csak itt a legfontosabb.

**Az értesítés a központosított út EGYETLEN visszacsatolása**, amikor nincs ember a képernyő előtt — ezért érdemes az `after_merge` pontra egy `webhook` (vagy egy `command`) példányt kötni. Ha az némán bukik, a bukott ciklusról **senki nem tud**. Ezért a hiányzó titok beszédes hiba az előellenőrzésben, nem néma átlépés, és ezért futtatja le az `/as-project-setup` a példány `check`-jét a beállítás végén.

**A javítást a hurok végzi, a megállást hibaleírás kíséri.** A kimerült vagy nem javítható validálás a `test-report/pr-validate/failed-validation-NN.md` hibaleírást írja (mappánként számozva, a következő zöld futás zárja le). Ebben szerepel, **miért állt meg** a kör, és hogyan folytasd: melyik fázisnak szól (`Javasolt fázis`), és a kész parancs — kódhibánál `/as-implement input: @…/failed-validation-NN.md`; a spec / `DoD` szintű kérdés nem parancs, hanem a drift-javaslat (`drift-NN`), amelyről a felhasználó dönt. A validálás nem küld vissza specifikálni vagy tervezni. A PR-kommentben ugyanez áll szó szerint, egy értesítő példány üzenete pedig a leírás útvonalát hordozza. A javító commit a PR ágán van, ezért a fejlesztő **helyben előbb `git pull`-t futtat**, és csak utána folytatja a fázist.

---

## Korlátok és mért tények

**Az Antigravity CI-ága — az `agy` CLI mért viselkedése** (2026-10-06–10, `agy` 1.3.0–1.3.3). Az `agy -p` kijelző, TTY és stdin nélkül fut, a slash-parancs és a skill kibomlik, a subagentek a telepített `agent.md`-ből indulnak. A kilépő kódja itt sem verdikt, és a CI-ág a záró `result` eseményt **a kilépő kódtól függetlenül** értékeli: egy engedély híján kihagyott eszköz-hívás `exit 0` és `"status":"SUCCESS"` mellett csak a `denied_actions` tömbben látszik → **megállás** (`exit 2`), a kapuk nem futnak, mert a kihagyott lépést nem mindig veszik észre; `"status":"ERROR"` — `exit 0`-val is jött már, egyszer kész, zöld munka után egy záró `503`-mal — → **figyelmeztetés**, utána a kapuk döntenek; a futás közbeni szolgáltatói hiba (`402`, `429`, `503`) `exit 3` és egy `AGY_ERROR` sor a stderr-en, `retryable` mezővel → szintén figyelmeztetés; hiányzó `result` → megállás. A fájlba irányítást (`>`, heredoc) előtagos szabály nem engedi, a `/dev/null`-ba irányítást és a `2>&1`-et igen; a `command(*)` és a `"toolPermission": "always-proceed"` mindent enged. **Futásidő:** egy teljes `as-validate` egy kis Python-projekten ~17–28 perc (Pro és Flash modellel; ~0,6–0,9 millió bemeneti token és 5–11 millió gyorsítótár-olvasás). **Egy valódi PR-kör (2026-10-15, `gemini-3.1-pro-high`):** a validálás 50 percig tartott — 97 modell-válasz, ebből 9 lassú (85–313 s) összesen ~34 perc, az eszköz-hívások együtt ~21 s. A futásidőt a modell-körök száma × a válaszidő adja, ezért a CI fő ágensének alapja ma a **`gemini-4-hydrogen-medium`** (a leggyorsabb mért modell, 2026-12-07; a korábbi `gemini-3.8-flash-medium` az `agy` 1.5.22 listájában már nincs); erősebb modell a `models.json`-ban választható (lásd [Modell-választás](model-selection.md)). **GitHub Actions-ben mérve (2026-10-10, egy quick-flow ciklus PR-ján, fizetős kulccsal, `gemini-3.1-pro-high`):** `skip` módban a teljes kör végigment — validálás (az `as-reviewer` subagent az `agent.md`-ből), kapuk, bizonyíték, pipa, roadmap-lezárás és (akkor még) a beolvasztás; `rules` módban a lánc ugyanígy működött, de a modell minden futásban egy-egy listán kívüli shell-alakot használt (parancs-behelyettesítés, fájlba irányítás), és a kör a `denied_actions`-ön megállt — a `rules` mód ma szigorú, „megállhat” mód. A futtatón nincs git-identitás: az ágens commitjainak szerzőjét a `ci-run-skill.sh` adja (`AS_CI_GIT_NAME` / `AS_CI_GIT_EMAIL`, mint a `ci-run-review-merge.sh`-é). Az IDE-bináris (`antigravity chat`) GUI-sessiont nyit, CI-ben nem használható — a korábbi „nincs headless mód” mérés arra szólt. A részletek: [Ágens-specifikus integráció](platform-integration.md).

**A Azure DevOps `under development`.** Ami **kész lesz**: a pipeline-minta, a státusz-kiírás és a beolvaszthatóság-kérdés terve, a gépi identitás receptje. Ami **nem**: a `09a` PR-nyitása és a `09b` beolvasztása — vagyis a lánc az Azure-ágon **a `09a`-nál elakad**. Ezért nem azt írjuk, hogy „CI/CD ready: GitHub és Azure DevOps", pont: az olvasó ebből azt értené, hogy az Azure-os projektje végigfut, és a legrosszabb helyen állna meg — azután, hogy a `00`–`08` fázisokat már végigcsinálta.

**A GitLab-ág — mért tények és nyitott pontok** (2026-11-19, `glab` 1.131.0). A kapcsolók a `glab` súgójából mérve: az `mr create` a `--source-branch` és a `--yes` nélkül megerősítést kérne; az `mr merge` alapból auto-merge-et állít, ha pipeline fut (ezért az izolált út `--auto-merge=false`-szal olvaszt); a `glab auth login` alapból az operációs rendszer kulcstartójába ment, ahonnan a token nem olvasható ki megbízhatóan — ezért a `--local` kör a tokent nem kéri ki, a `glab auth status` sikere elég. Egy valódi, saját üzemeltetésű GitLab 14.3 ellen mérve: az MR-nyitás (`--source-branch … --yes`), a beolvasztás (`--yes --auto-merge=false`), az MR-keresés (`glab mr list … --all -F json`, benne a `source_project_id` és a `target_project_id`), az MR-komment a standard bemenetről és a commit-státusz (`glab api`, `failed`) működik, a kör pipája az MR pipeline-jához kapcsolódik (a `head_pipeline` állapota a piros pipával `failed` lett). **A `detailed_merge_status` csak a GitLab 15.6-tól létezik**: a 14.3 REST-je nem adja, a `glab mr view -F json` üresen adja, és a `merge_status`-t sem hozza — ezért a beolvaszthatóság a REST-ből (`glab api projects/:id/merge_requests/<iid>`) jön, régebbi GitLabon a `merge_status`, a `has_conflicts`, a draft-jelölés, a megbeszélések és a pipeline állapota szerint. Egy valódi merge request pipeline-ban (saját shell runnerrel) a kör végigfutott: a merge request pipeline változói a forrás- és a cél-ágat, valamint az MR számát adják; a `[skip ci]`-s bizonyíték-commit csak `skipped` pipeline-t kap, és a kör commit-státusza ugyanarra a commitra egy külső pipeline-t hoz létre — ez lesz az MR `head_pipeline`-ja, így a *Pipelines must succeed* a kör verdiktjét látja (zöld körnél `success`). A projekt függőségeit a pipeline-nak kell telepítenie: nélkülük a CI-validálás környezeti hibával, emberi döntést kérve megáll.

**Az ágens kilépő kódja NEM verdikt.** Mérve 2026-09-22-én: a `cursor-agent` **hitelesítési hiba után is `exit 0`-val lép ki** („Authentication required…"). Ezért jön a fázis verdiktje a **determinisztikus kapuktól**, nem az ágenstől. Ez teszi az öt CI-ágat vállalhatóvá: egy elavult kapcsoló így **hangos** bukást okoz, nem csendben rossz eredményt.

**A GitHub egy konkurencia-csoportban legfeljebb egy futást tart függőben.** Ha egy harmadik érkezik, a korábban függőben lévőt **eldobja** — három egyidejű PR mellett a középső köre elmaradhat. Nem veszélyes (a kötelező check hiányában a PR blokkolva marad, és a PR felületén látszik a függőben lévő elvárás), de **újrafuttatást igényel**. Azure DevOps-on a pipeline-sor natívan FIFO.

**Verseny a pipa és az új push között.** Ha a fejlesztő a bizonyíték-commit és a pipa-kiírás között push-ol, a pipa a korábbi SHA-ra kerül, a head viszont az új. **Ez helyes** — új kódhoz új review kell —, és magától gyógyul, mert az új push új futást indít. Tudni kell viszont, hogy a PR egy körig „hiányzó pipával" áll.

**A PR köre minden push-ra lefut**, nem csak a végén — konténeres környezet, `compose`, lassú. Ez tudatos: **új kódhoz új bizonyíték kell**. A `Skip PR validation if unchanged` mező ezen segít, de csak akkor, ha a helyi zöld teljes kör ugyanerre a kódra szól és a friss fő branch-et már tartalmazza; egy új push a PR-ágra, vagy a fő branch előrehaladása után a validálás újra lefut.

**Vállalt duplikáció.** A CI-belépő a `09b-merge` skill **lépés-sorrendjét** valósítja meg újra. Az egyes lépések nem duplikálódnak (mindegyik ugyanazt a meglévő scriptet hívja), de a **sorrend és a bukás-kezelés igen**: ha a skill lépései változnak, a scriptet is módosítani kell, és fordítva. Ez tudatos, átmeneti ár; a végleges feloldás a „vékony skill egy vastag orchestrátor scripten" átrendezés lenne.

---

## Hibakeresés

| tünet | valószínű ok | mit nézz |
|---|---|---|
| a PR „Expected — Waiting for status to be reported"-nál áll | a pipa nem került ki: a job elszállt, vagy az `always()` ág hiányzik a pipeline-ból | a job-log vége; van-e `ci-status.sh` hívás az `always()` ágon |
| a review-PR-en a job egy sorral zölden zár, validálás nélkül | ez a spec / terv külső review-jának PR-je (`…--review-<fázis>` → a ciklus ága) — szándékos | ha a ciklus PR-jén történik, a forrás-ág neve `--review-…`-ra végződik: nevezd át az ágat |
| a kör zöld, de a PR nem beolvasztható | a branch policy **más néven** vár pipát, mint amit a job kiír | a policy-ben a státusznév pontosan `alespec/review-and-test-runner`-e |
| `exit 2` rögtön az elején, változónévvel | hiányzó titok vagy hiányzó push-jog | az előfeltétel-ellenőrzés által kiírt **változónév**; a gépi identitás Contribute joga |
| „a CI-ágens NINCS bedrótozva ebbe a scriptbe" | a `.ci/` nem a telepítőtől származik (kézzel másolt vagy régi példány) | futtassátok újra a telepítőt `--sdd-mode centralized --ci-agent <név>`-vel |
| „HIBA: az agy … eszköz-hívást engedély híján kihagyott” (`denied_actions`, `exit 2`) | a futtató szabálylistáján nincs a parancs — jellemzően a projekt teszt- vagy build-parancsa | a felsorolt művelet; a parancs `agy`-szabályként az `AS_CI_ALLOWED_COMMANDS`-be (pl. `command(npm test)`), vagy `--ci-agent-permissions skip` eldobható futtatón |
| „authentication required” (`agy`) | nincs `GEMINI_API_KEY` és tokenfájl sem — vagy a kulcs `modelProvider` nélkül, a `ci-run-skill.sh`-n kívüli hívásban | a selftest hitelesítés-sora; a kulcs a CI-secretek közt (a `modelProvider`-t a `ci-run-skill.sh` írja), vagy a tokenfájl a `~/.gemini/antigravity-cli/` alatt |
| `mkdir …/.gemini/config: permission denied` (`agy`, `exit 1`) | a futtató `~/.gemini`-je nem írható | a futtató felhasználójának home-ja; a selftest `~/.gemini` sora |
| „az agy … túl régi” | 1.2.11 alatti `agy` — a subagentek `agent.md`-alakját nem tölti be | frissítés: `agy update` vagy a hivatalos telepítő |
| `AGY_ERROR` `429` / `RESOURCE_EXHAUSTED` | ingyenes kulcs: a Pro nem fut, a napi keret kevés | fizetős kulcs |
| `CE-PRE`: „hiányzik a GITLAB_TOKEN” | a maszkolt változó nincs beállítva, vagy védett, miközben az MR ága nem az | *Settings → CI/CD → Variables*: `GITLAB_TOKEN`, a védettség az ágakhoz igazítva |
| GitLabon a pipa vagy az MR-komment nem kerül ki (`403`) | a projekt-token hatóköre vagy szerepe kevés | projekt-token `api` + `write_repository` hatókörrel, legalább Developer szereppel |
| GitLabon „a checkout SEKÉLY” | a job alapból sekély checkoutot kap | `variables: GIT_DEPTH: "0"` |
| GitLabon a push-próba bukik | az `origin` a job beépített tokenjével jött, az nem pusholhat | a minta `before_script`-je: az `origin` a job saját klón-címéből, a `GITLAB_TOKEN`-nel |
| GitLabon „unable to expand placeholder in path: none of the git remotes … correspond to the GITLAB_HOST” | az `origin` hostja más alakú, mint a `GITLAB_HOST` (például kézzel hozzáírt `:443`) — a `glab` a projektet nem találja | az `origin` a job saját klón-címéből, csak a hitelesítő rész cserélve (a minta `before_script`-je) |
| a scripts-mappa nem található | a keret nincs telepítve ebbe a checkoutba, vagy szokatlan a layout | a pipeline 3. lépése lefutott-e; felülbírálás: `AS_SCRIPTS_DIR` |
| a `00` STOP-ol: `centralized`, de nincs `.ci/` | a projekt `conventions.md`-je központosított utat mond, a telepítés viszont izolált volt | telepítő újrafuttatása a központosított flagekkel |
| a Sonar „zöld", de gyanúsan | egy viszonyítási pont nélküli első elemzés — az „új kód” kapuja üres (a fejlesztő gépén ezt az alap-scan zárja be) | a CI PR-elemzésénél a szerver „új kód”-beállítása és a fő ág elemzése a szerveren; a gépen, hogy a plugin riportjában szerepel-e az alap-scan |
| a belépő `exit 2`: „a keret régi beállítás-alakja” | a projekt a régi alakot használja: a keret régi `secrets/` mappája `.alespec-secrets/` nélkül — a scriptek a régi helyről nem olvasnak | a hibaüzenet kézi lépései (a mappa átnevezése, a `.gitignore` és a `permissions.deny` sorai), vagy a `/as-project-setup` újrafuttatása |
| `CE-PRE`: „MEGÁLLÁS az ágens indítása előtt: egy plugin-példány nincs beállítva”, fölötte egy példány `FAIL_FATAL`-ja egy hiányzó titok nevével | a `plugin-run.py --preflight`: egy CI-ben futó `command` példány (például egy `sonar-remote` vagy egy `webhook`) titka nincs a job `env:` blokkjába kötve, vagy nincs beállítva a CI-platformon | a kiírt nevű titok a CI-platformon (*Settings → Secrets and variables → Actions*), a jobba kötve (lásd [Sonar a központi CI-ben](#sonar-a-központi-ci-ben)); ha a példány nem a CI-nek szól: `skip_in_ci: true` (`./alespec plugin update <példány>`). A `jira` váltó példányánál a megoldás a token (és Cloudnál az e-mail-cím) a titok-tárban, nem a `skip_in_ci`: az az `after_create_pr` váltását is kikapcsolná |
| `CE-PRE`: egy `sonar-remote` példány `FAIL_FATAL`-ja: a szerver nem érhető el, vagy `401` | a `SONAR_HOST_URL` (vagy a config címe) rossz, a futtató nem éri el a szervert, vagy a token rossz | a cím és a hálózat a futtatóról; a kulcs, a szervezet és a token joga (a `404` itt hiba); Azure-on az `AS_PR_ID` a job környezetében |
| `CE-PRE`: „ismeretlen pont: `<név>` a `.alespec-plugins/instance/<példány>/config.json`-ben” | egy példány configjában elírt vagy nem létező pontnév áll | a javasolt pontnévre javítva (`./alespec plugin update <példány>`), commit és push a PR ágára |
| `CE-PRE`: „a kód hiányzik: `<kód>`” | a példány kódja nincs telepítve a CI-ben használt platformra | `install-plugin.sh <kód> --path <projekt>` a keret repójából, commit és push — vagy a példány törlése, kikapcsolása |
| `exit 2` a `CE-PRE`-ben: „`Próba-telepítés módja: sandbox`, de a hook … váz” | a `Próba-telepítés állapota` `ready`, tehát a projekt próba-célt mond, de a `.alespec-hooks/sandbox.sh` még a telepítő váza | a hook kitöltése (`/as-project-setup deploy`), vagy az állapot visszaállítása `planned`-re (a hook még nincs megépítve) vagy `not-needed — <indok>`-ra |
| `CE-PRE`: „a `conventions.md` régi formátumú … a PR köre nem indul, az ágens nem fut” (`exit 2`) | a `conventions.md` elején a formátum-jelölő hiányzik, vagy régebbi annál, amit a telepített keret vár — jellemzően egy keret-frissítés után a CI-ben, a projekt átvezetése előtt | a fejlesztő gépén, a PR ágán: `/as-project-setup frissítés` (egy jóváhagyással), utána commit és push a PR ágára — a PR köre újraindul |
| `CE-PRE`: a `conventions.md` egy mezője `undecided` (pl. `PR submission`, `Skip PR validation if unchanged`) | a döntés még nyitott, és a CI nem talál ki helyette értéket | a mező eldöntése a kiírt paranccsal (`/as-project-setup review-and-merge`), commit, és a PR köre újra |
| a riportban „a próba-telepítés kimaradt — a hook nincs kitöltve” | a hook váz (`exit 3`), és a mód nem próba-cél | rendben van, ha szándékos (a `package-smoke` véd); különben a hook kitöltése |
| a ciklus-feloldás `exit 2` | a PR diffje nem érint `specs/cycle-*/` útvonalat — nem SDD-ciklus PR-je | kézi hotfix vagy SDD-n kívüli módosítás; a következő ciklus preflightja is figyelmeztet rá |

**Az első kérdés mindig ugyanaz:** *a verdikt melyik kaputól jött?* A job-log a kapu-scriptek kilépő kódját írja ki, és a bizonyíték a ciklus `test-report/` mappájában, a PR-ágra commitolva ott van — sikernél és bukásnál egyaránt. Ha valami „zöld, de nem stimmel", a bizonyítékot nézd, ne a job státuszát.

---

**Kapcsolódó oldalak:** [Teljes alespec flow (00–09)](full-flow.md) · [Minőségi kapuk, döntési napló és review](quality-gates.md) · [Az önjavító hurkok](self-healing-loops.md) · [conventions.md — Projekt konvenciók](conventions.md) · [Installáció](installation.md) · [Ágens-specifikus integráció](platform-integration.md)
