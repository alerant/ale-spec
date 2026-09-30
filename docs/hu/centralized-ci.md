# CICD

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

> **⚠ Állapot: a lánc ÉPÜL.** Ez az oldal a **megtervezett** működést írja le, és megjelöli, mi készült el belőle. Ami ma él: a `.ci/` mappa, a telepítő központosított módja, a `ci-run-skill.sh` adapter a ciklus-feloldással, a `ci-run-review-merge.sh` belépő és a `ci-status.sh` pipa — ez utóbbi kettő **helyben, eldobható repóban mérve**, valódi CI-futtatón még nem. Ami **még nem**: a pipeline-minták. A keret elve, hogy kipróbálatlant nem ígérünk, de nem is hallgatunk el — ezért minden szakasz elején ott a jelölés.
>
> | rész | állapot |
> |---|---|
> | `.ci/` fájlosztály · a CI-ágens build-time bedrótozása · telepítő-flagek | ✅ **kész** |
> | `ci-run-skill.sh` adapter (egy skill futtatása + kapuk + ciklus-feloldás a PR diffjéből) | ✅ **kész** |
> | `ci-run-review-merge.sh` (a PR körének belépője) · `ci-status.sh` (a pipa) | ✅ **kész, GitHubra** — helyben mérve (eldobható repó, `gh`-csonk); **valódi CI-futtatón még nem futott** |
> | a `Sonar mode` mező (`central` · `container` · `none`) | 🚧 **under development** — ma a Sonar-szekció **megléte** kapcsolja be a réteget |
> | GitHub Actions és Azure Pipelines minta | 🚧 **under development** |
> | a PR-kezelés Azure DevOps-on (`09a` PR-nyitás, `09c` beolvasztás) | 🚧 **under development** |

---

## 1. Mi a központosított SDD

A keretnek **két üzemmódja** van, és a határvonal egyetlen ponton húzódik: **a PR feladásánál**.

**Izolált úton** minden a fejlesztő gépén fut, a beolvasztásig. **Központosított úton** a fejlesztő a `/as-create-pr` fázissal felküldi az ágat és megnyitja a PR-t — **és ott megáll**. A ciklus még nyitott: a `VP2` + merge zárja. Innen a kódreview, a merge utáni tesztek és a beolvasztás **ember nélkül**, a CI/CD-ben fut.

Amit a két üzemmód **nem** változtat: a `00`–`08` fázisok, az artefaktumok, a kapu-scriptek és a bizonyíték-logika azonos. A központosított út nem egy másik folyamat, hanem **ugyanannak a folyamatnak egy másik futtatási helye**.

> **Az `SDD mode` mező LEÍRÓ, nem vezérlő.** A `conventions.md`-ben áll, hogy a fejlesztő tudja, melyik úton dolgozik a projekt — de futásidőben **egyetlen script és egyetlen skill sem ágazik el rajta**. Hogy melyik ciklusvég-skill fut, azt a `PR submission` mező dönti el; hogy van-e `.ci/` a projektben, azt a **telepítés**; hogy fut-e CI-kör, azt az, hogy egy pipeline **meghívja-e** a belépőt. Ez a projekt dolga, nem a kereté.

Az SDD **a PR beolvasztásáig tart**. A merge után a keret nem ír több ciklus-fájlt: a ciklus lezárul, az ága törölhető. A dev-környezetbe telepített, valódi e2e kör a **projekt CI/CD-jének** ettől független eseménye, a kereten kívül — nem érinti a ciklust (lásd `6.1`).

---

## 2. A lánc végig

A `/as-create-pr` után a **PR feladása az indító esemény**. Onnantól három szereplő van, és mindegyik mást dönt el.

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
        C3["kódreview → egyesítés → merge utáni tesztek"]:::ci
        C4["a BIZONYÍTÉK commitolása<br/>és push a PR-ágra"]:::ci
        C5["a PIPA kiírása API-n<br/><b>alespec/review-and-test-runner</b>"]:::ci
        C1 --> C2 --> C3 --> C4 --> C5
    end

    subgraph PROV["<b>🔀 SZOLGÁLTATÓ</b>"]
        P1{"a branch policy dönt:<br/>megvan MINDEN kötelező pipa?"}:::prov
        P2(["beolvasztás"]):::out
        P3(["VÁR — magától nem megy tovább"]):::out
        P1 -- "igen" --> P2
        P1 -- "nem" --> P3
    end

    D3 -. "a PR feladása<br/>az INDÍTÓ ESEMÉNY" .-> CI
    C5 --> PROV
```

**A három sáv:** **lokális** — a fejlesztő gépe, a `00`–`09a` fázisokkal · **CI/CD** — ember nélkül fut, a PR feladásától · **szolgáltató** — a branch policy, ami a beolvaszthatóságot kimondja.

**A lényeg három mondatban.** A **review** ágens dolga, mert ítélet kell hozzá. A **folytatásról** determinisztikus kapu dönt, nem az ágens. A **beolvaszthatóságról** a szolgáltató policy-je, nem a keret.

Ez utóbbi nem stíluskérdés. Ha a `conventions.md` mondaná meg, hogy „nem kell emberi jóváhagyás", a szerver viszont megkövetelné, a lánc **minden ciklusban az utolsó lépésnél bukna** — a legdrágább ponton. Ezért a keret nem dönt a policy helyett: **megkérdezi**.

---

## 3. A két szerep — kódreview és merge utáni tesztek

A körben két minőségi szerep fut, **ugyanabban a futásban**, egyetlen checkouton (a PR forrás-ágán):

| szerep | mikor fut | mit néz | ki futtatja |
|---|---|---|---|
| **kódreview** (`CE3`) | az egyesítés **előtt** | az ág saját változásait a base-hez képest | az **ágens** (`ci-run-skill.sh as-review`) |
| **merge utáni tesztek** (`CE5`) | az egyesítés **után** | a fő branch-csel **egyesített** kódot | determinisztikus scriptek |

A sorrend **fail-fast**: ha a review bukik, a tesztkör **el sem indul**. Nincs értelme konténer-időt égetni egy olyan változatra, amit úgyis át kell dolgozni.

A végén **egyetlen gépi pipa** kerül a PR-re:

```
alespec/review-and-test-runner    ✓ / ✗
```

**Miért egy és nem kettő.** Mert két pipa körkörösségbe futna: a tesztek pipája kellene a beolvaszthatósághoz, de a tesztek csak akkor indulhatnának, ha a PR már beolvasztható. Egy közös pipa ezt megszünteti — és ez teszi lehetővé, hogy **a pipa a bizonyíték UTÁN kerüljön ki**. Az ára, kimondva: a PR felületén nem látszik külön, melyik fele bukott; a riport, a job-log és az értesítés viszont megmondja.

> **A CI-review szerepe FORMÁLIS biztonsági kapu, nem az elsődleges minőségi kapu.** A lokális, önjavító review **már létezik**: a `07-validate` hurka ugyanazzal a `reviewer` ágenssel, ugyanazzal a szempontlistával fut, és `PASS` csak **tiszta review-val** adható. A CI-beli második futás az ellen véd, amikor a fejlesztő a `07`-et nem futtatta le, vagy a jelentést kézzel írta tisztára — egy determinisztikus kapu ezt nem fogná meg, mert **szerkezetet mér, nem igazságot**. Rendes körülmények között tehát **nem buktat**; a valódi buktatás helye a merge utáni tesztkör. Részletek: [Az önjavító hurkok](self-healing-loops.md).

### 3.1 A `ci-run-review-merge.sh` belső működése

A PR körének **egyetlen belépője**. A szerződése egy mondatban: *a PR-ből kiindulva végigviszi a ciklusvéget — review, egyesítés, merge utáni tesztek, bizonyíték, pipa, beolvasztás —, és bárhol hibázva **értesít, nyomot hagy, és megáll**.*

```
.ci/ci-run-review-merge.sh [--cycle <út>] [--dry-run] [--local]

  exit 0 = zöld   (beolvasztva, VAGY minden gépi kapu zöld és emberi jóváhagyásra vár)
  exit 1 = bukás  (review-finding, bukott teszt, bukott kapu — bizonyíték a lemezen)
  exit 2 = emberi döntés kell (ütközés, terv-hiány, nyitott *-questions.md)
```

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
        CE12 --> CE9
    end

    subgraph REV ["<b>② REVIEW</b>"]
        CE3["<b>CE3</b> · KÓDREVIEW<br/><i>ci-run-skill.sh as-review</i>"]:::agent
        G3{"tiszta a review ÉS<br/>az írás-hatókör?<br/><i>Must Fix · CE3-SCOPE</i>"}:::gate
        CE3 --> G3
    end

    subgraph TST ["<b>③ TESZTEK</b>"]
        CE4["<b>CE4</b> · egyesítés<br/><i>git merge origin/main</i>"]:::step
        G4{"merge-ütközés?"}:::gate
        CE4B["<b>CE4/b</b> · verzió-léptetés<br/><i>version-bump.py — VERSION + szinkron-parancs</i>"]:::step
        CE5["<b>CE5</b> · TESZTEK<br/><i>gyors → Sonar → nehéz → riport-kapu</i>"]:::step
        G5{"zöld?"}:::gate
        CE4 --> G4
        G4 -- "nincs" --> CE4B --> CE5 --> G5
    end

    subgraph CLS ["<b>④ ZÁRÁS</b>"]
        CE6["<b>CE6</b> · bizonyíték<br/>commit + push a PR-ágra"]:::step
        CE7["<b>CE7</b> · PIPA kiírása API-n<br/><i>ci-status.sh success</i>"]:::step
        CE8{"<b>CE8</b> · beolvasztható MOST?<br/><i>a szolgáltató dönt</i>"}:::gate
        CE6 --> CE7 --> CE8
    end

    FAIL["<b>CE-FAIL</b><br/>① bizonyíték commit + push<br/>② PIROS pipa<br/>③ notify.py (Slack / Teams)"]:::fail
    OK(["<b>exit 0</b><br/>beolvasztva"]):::out
    WAIT(["<b>exit 0</b><br/>jóváhagyásra vár"]):::out
    E12(["<b>exit 1</b> bukás /<br/><b>exit 2</b> emberi döntés kell"]):::out
    SKIP(["ugrás a <b>CE8</b>-ra<br/><i>a kör már le van futtatva</i>"]):::out

    START --> PREP
    CE9 -- "nem" --> REV
    CE9 -- "igen (újrafutás)" --> SKIP
    G3 -- "igen" --> TST
    G3 -- "nem" --> FAIL
    G4 -- "van" --> FAIL
    CE4B -. "bukott szinkron → visszaállítva" .-> FAIL
    G5 -- "igen" --> CLS
    G5 -- "nem" --> FAIL
    CE8 -- "igen" --> OK
    CE8 -- "nem" --> WAIT
    FAIL --> E12
```

**A négy szakasz:** **① előkészítés** — nem csinál semmit, csak ellenőriz · **② review** — az egyetlen ágens-lépés · **③ tesztek** — egyesítés a fő branch-csel, a verzió-léptetés (`CE4/b`, a `VP2` előtt — így a kör azt méri, ami landol), majd a merge utáni kör · **④ zárás** — bizonyíték, pipa, beolvasztás.

**Amit az ábra kimond** — ezek a félreértés-pontok:

- **a `CE3` az egyetlen ágens-lépés** — minden más determinisztikus;
- **a `CE-FAIL` mindig hagy nyomot ÉS értesít** — nem csak kilép;
- **a `CE7` a `CE6` UTÁN van** — előbb bizonyíték, aztán verdikt;
- **a `CE8` nem dönt, hanem kérdez** — a beolvaszthatóságot a szolgáltató mondja meg;
- **a „jóváhagyásra vár" is `exit 0`** — minden gépi kapu zöld, nincs hiba;
- **a `CE1`/`CE2` nem csinál, hanem ellenőriz** — a klónozás és a telepítés a pipeline-é.

**Két részlet, ami a fenti ábrán egy dobozba fér, de külön magyarázatot érdemel:**

**A `CE5` három menet, nem egy** (*olcsó → statikus → drága*): `run-tests.py --type gyors` → `sonar-gate.py` → `run-tests.py --type nehez` → `report-gate-check.py`. A Sonar azért előzi meg a nehéz teszteket, mert stack nélkül fut, a findingjai javítása viszont **kódot változtat** — fordított sorrendben minden statikus finding ára egy eldobott, konténeres kör.

**A `CE3-SCOPE` írás-hatókör kapu** azt zárja ki, hogy a tág jogosultsággal futó ágens mellékesen módosítson egy forrásfájlt. Enélkül a tesztek egy olyan kódon futnának zöldre, ami **sosem jut a mainre** — és ezt senki nem venné észre, mert nincs ember a hurokban. A mechanizmus **pillanatkép-összevetés**, nem abszolút allowlist (a telepítés maga is módosít fájlokat); a `CE3` lépésre megengedett halmaz a review jelentése, a generált ciklus-státusz és a kérdés-fájl. Bármi más → `exit 2`, a fájllistával.

**Idempotens és újrafuttatható.** Ha a zöld pipa már kint van az aktuális head SHA-ra, a script átugorja a `CE3`–`CE7`-et és egyenesen a `CE8`-ra megy. Ha a fő branch már be van hozva, a `CE4` üres menet. Ha viszont a `CE4` **új commitot hozott**, a `CE5` **kötelezően újrafut** — új egyesített állapot, új bizonyíték.

**Amit NEM csinál:** nem javít (nincs benne önjavító hurok), nem old fel merge-ütközést, nem dönt a policy helyett, nem nyit PR-t, és nem futtat dev-tesztet.

### 3.2 Ki mit csinál a felálláskor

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
    PL->>IN: alespec klón (master)
    PL->>IN: install.sh --force<br/>--sdd-mode centralized --ci-agent …
    IN->>CI: megírja a .ci/-t<br/>(az ágens BEDRÓTOZVA)
    IN->>SC: kiírja a kapu-scripteket
    PL->>CI: bash .ci/ci-run-review-merge.sh
    Note over CI: MÁR a friss példány fut
    CI->>SC: run-tests · sonar-gate · report-gate
    SC-->>CI: exit 0 / 1 / 2
    CI-->>PL: verdikt
```

**1. Önfelülírás.** Ha a script futtatná a telepítőt, az **felülírná a saját fájlját** — a telepítő helyben írja a cél-fájlt, a bash viszont bájt-eltolás szerint olvas tovább, tehát egy alatta kicserélt fájl után rossz helyre ugorhat.

**2. Verzió-csúszás a vezénylésben.** A CI mindig a **friss** keretet telepíti, a futó script viszont az utolsó telepítéskori, befagyasztott példány lenne. Az új sorrendben a script és a keret **ugyanabból a friss klónból** jön.

**A tulajdon-határ**, amit az ábra három sávja mutat:

| mi | kié | felülírja a telepítő? |
|---|---|---|
| **pipeline-fájl** (`.github/workflows/`, `azure-pipelines.yml`) | a **projekté** — titkok, runner pool, szervezeti szabályok | **soha** — a telepítő nem is hozza létre, csak mintát ad |
| **`.ci/`** (`ci-run-skill.sh`, `ci-run-review-merge.sh`, `ci-status.sh`) | a **kereté** | **igen**, minden újratelepítéskor — **ne szerkeszd** |
| **platform scripts-mappa** (`.claude/scripts/`, …) | a kereté — ezt a **skillek** is használják, a lokális úton is | igen |

A `.ci/` a **projekt gyökerében** él, nem az ágens-mappa alatt, két okból: a pipeline-fájl fix helyen van és nem ismerhet platformfüggő útvonalat; a tartalma pedig **ágens-specifikus**, nem platform-specifikus. A pont-prefix a névből mondja ki, hogy ez nem projekt-forrás, hanem telepített eszköz — a projekt nyugodtan gitignore-olhatja: ignorálva a telepítő létrehozza, commitolva felülírja.

> **A CI-ágens build-time dől el.** A `conventions.md`-ben **nincs** `CI agent` mező — a telepítő `--ci-agent` flagje drótozza be a parancsot a `.ci/` belépőibe. A régi, futásidejű megoldás a markdown-prózát parszolta: egy átformázott szekció után a mező **némán üresen** jött vissza, és a CI a legdrágább ponton állt meg. Ami build-time eldől, az nem marad mezőként. A `CI agent command` megmarad — a `command` ág sablonjának **felülbírálásaként**.

---

## 4. Amit a szolgáltatónál be kell állítani

Négy dolog, és egyiket sem tudja a keret magáért elvégezni.

**1. Branch policy a STÁTUSZNÉVRE, nem a futásra.** Ez a legfontosabb és a legkönnyebben elrontható. A policy azt követelje meg, hogy az `alespec/review-and-test-runner` nevű státusz zöld legyen — **ne azt**, hogy „a workflow lefusson".

| | ma tipikusan | ehhez kell |
|---|---|---|
| **GitHub** | a workflow-job maga a check, a kiváltó commiton | branch protection az **`alespec/review-and-test-runner` context-névre** (Commit Status API) |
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

**3. Konkurencia: egyszerre EGY kör.** A pipeline konkurencia-csoportja **repó-szintű**, nem PR-szintű. Az indok nem a port-ütközés, hanem a merge utáni kör **értelme**: ha két PR köre párhuzamosan fut, mindkettő olyan masterre egyesít, amelyben a másik még nincs benne — **egyik bizonyíték sem arról az állapotról szól, ami a két merge után létrejön**. Sorosítva a második kör behozza az első merge-ét, és az állítás igaz marad. Egy 90 perces kör alatt a csapat többi PR-je vár; ezt a keret tudatosan vállalja, mert a hamis bizonyíték drágább a várakozásnál. A futó kört **soha nem szakítjuk meg** (`cancel-in-progress: false`): egy félbeszakított review részleges marad.

**4. „Branches up to date".** A kör minden futásban `git fetch`-el, tehát az egyesítés a friss mainnel történik. A szolgáltatói *Require branches to be up to date* policy ezen felül **ajánlott**, mert a PR felületén is láthatóvá teszi az elmaradást.

---

## 5. Titkok

**A titok környezeti változóban él, és a script olvassa ki — soha nem parancssori argumentumként.** Az ágens shell-parancsokat futtat, és a parancs **szövege** bekerül a transzkriptbe, a `check-log.md`-be és a CI-naplóba: egy webhook-URL parancssori argumentumként három helyre szivárogna ki, és onnan nem szedhető vissza. CI-ben ez **súlyosabb**, nem enyhébb: a job-log gyakran a szervezet bármely tagjának olvasható.

**A `conventions.md`-be csak a NÉV kerül, az ÉRTÉK soha.**

| titok | mire kell | ki olvassa | a név |
|---|---|---|---|
| provider token | git push · státusz-kiírás · beolvaszthatóság + merge | a CI-belépő | **fix**: GitHub `GH_TOKEN` · Azure `SYSTEM_ACCESSTOKEN` |
| ágens API-kulcs | a kódreview | maga az ágens CLI | **fix**: `ANTHROPIC_API_KEY` · `CURSOR_API_KEY` · … |
| Sonar | a statikus réteg | `sonar-gate.py` | **fix**: `SONAR_HOST_URL` · `SONAR_PROJECT_KEY` · `SONAR_TOKEN` |
| értesítés (Slack / Teams webhook) | a bukás-ág | `notify.py` | **konfigurálható**: a `Notification secret (env var)` mező adja a NEVÉT |

> **Két különböző hitelesítés, könnyű összekeverni:** a **git push** a credential helperen megy, az **API-hívás** (státusz, PR-állapot, merge) a tokenen. Ugyanaz a token szolgálhatja mindkettőt, de a beállításuk **külön lépés**.

**Előfeltétel-ellenőrzés a drága lépés előtt.** Az ágens-futás **előtt** a script megnézi, hogy minden szükséges változó jelen van-e — nem az érvényességüket, csak a meglétüket —, plusz egy írás nélküli `git push --dry-run` próbával azt, hogy a push-jog tényleg megvan. Hiányzó változó → `exit 2`, beszédes hibával, ami a **változó nevét** írja ki, az értékét soha. Ha épp az **értesítés** titka hiányzik, nincs mivel szólni — ilyenkor a hangos job-log a becsületes válasz. **A néma átlépés a legrosszabb:** a fejlesztő azt hinné, értesülne, ha baj lenne.

**Lokális mód (`--local`) — ugyanaz a kör a fejlesztő gépéről, CI nélkül.** A gépen általában már megvan mindkét bejelentkezés, amit a CI-ben titokként kell átadni. A `--local` ezeket fogadja el:

| amit a CI-ben env var ad | `--local` alatt |
|---|---|
| `GH_TOKEN` | ha nincs beállítva, a `gh auth token` adja (a helyi `gh` bejelentkezés); az `AS_PROVIDER` alapból `github` |
| `ANTHROPIC_API_KEY` / `CLAUDE_CODE_OAUTH_TOKEN` (`claude-code` ágens) | nem kell: a `claude auth status` igazolja a helyi bejelentkezést, és a `claude -p` azzal fut. Kijelentkezett `claude` → `exit 2` (`claude auth login`) |
| `AS_HEAD_REF` · `AS_BASE_REF` · `AS_HEAD_SHA` | nem kell: az aktuális ág, az origin alapága (`main`), az ág feje |
| a git push hitelesítése | a gép saját credential helpere vagy SSH-kulcsa |

**Két védelem, ami csak lokálisan fut**, mert a CI friss checkoutot kap, a fejlesztő gépe nem: a követett fájlokban **nem lehet commitolatlan módosítás**, és a helyi ág **nem járhat az origin előtt** — különben egy félkész helyi változás a bizonyíték-committal a PR-re kerülne, a review pedig mást értékelne, mint ami a PR-en van. Mindkettő `exit 2`, a teendővel.

**A kör egyébként azonos**: review, egyesítés, tesztek, bizonyíték-push, pipa és **beolvasztás** — egy nyitott PR-rel a GitHubon. Próbához `--local --dry-run`. A `claude-code`-on kívüli ágensnél (`cursor`, …) a kulcs lokálisan is kötelező marad: a helyi bejelentkezésüket a script nem tudja ellenőrizni, és a `cursor-agent` kulcs nélkül is `exit 0`-val lép ki.

**Az elemzést a pipeline adja, a kaput a script méri.** A `sonar-gate.py` a Quality Gate-et az API-ból kérdezi — az elemzést nem futtatja. A merge utáni körben viszont az **egyesített** állapotot kell elemezni, ezért a scanner a belépőn **belül**, a `CE4` után fut: a parancsát a pipeline adja át az `AS_SONAR_SCAN_CMD` változóban (a scanner-kép és a hálózat a futtató dolga). Ha a `conventions.md`-ben van Sonar-szekció, a változó **kötelező** — hiányában a kör el sem indul (`exit 2`).

**A Sonar üzemmódja kimondott mező, nincs implicit fallback** *(🚧 a mező még nincs bekötve)*. A `## Sonar` szekció `Sonar mode` mezője három értéket vesz fel: `central` (a szervezet központi Sonarja — a három env var kötelező), `container` (efemer szerver — **under development**), `none` (a réteg kimarad, és ez látszik a riportban). Azért nincs „ha nincs env var, indíts konténert" ág, mert egy friss SonarQube-nak **nincs előzménye**, a Quality Gate viszont nagyrészt az **új kódról** szól: előzmény nélküli példányon az „új kód" az **egész** kódbázis. Ugyanaz a script, ugyanazok a küszöbök, **más jelentés** — a keret legrosszabb hibamódja: nem hangosan törött, hanem csendben mást mér.

---

## 6. A pipeline-minták

> **A minták a `6.2` szakaszban állnak**, szó szerint kimásolható kódblokkokban (a GitHub Actions job kész; az Azure Pipelines változat 🚧 **under development**, mert a `CE8` beolvasztás ott nem készült el). A telepítő pipeline-fájlt **nem ír** a projektbe: a pipeline-fájl a **projekt tulajdona**, kézzel kell kimásolni.

A pipeline maga **rövid**, mert az egész vezénylés a `.ci/` belépőben él. Négy lépésre zsugorodik:

```
1. projekt checkout        (ref = head.ref · fetch-depth 0 · persist-credentials)
2. alespec klón          (master)
3. install.sh … --force --sdd-mode centralized --ci-agent …
4. bash .ci/ci-run-review-merge.sh
```

Plusz egy ötödik, ami **mindig lefut**: egy `always()` ág, ami kiteszi a piros pipát, ha a fő script elszállt (timeout, OOM, runner-vesztés). Enélkül a PR a státusznévre kötött policy miatt **örökre, némán várna**. Ez a kiírás ezért **önálló scriptben** él (`.ci/ci-status.sh`) — ha abban a scriptben lenne, ami épp meghalt, nem lenne mivel kitenni. A `--only-if-missing` kapcsoló gondoskodik róla, hogy ez az ág ne írja felül a már kint lévő zöld pipát.

**A telepítő flagjeit a pipeline hordozza** (`--platform`, `--prompt-lang`, `--project-lang`, `--sdd-mode`, `--ci-agent`), négy szolgáltatónál külön. Ez a tulajdon-határ szerint rendben van, és **nem logika-duplikáció, hanem konfiguráció**; a klónozás pedig eleve deklaratív, minden CI natívan fejezi ki, és a `fetch-depth`/`ref`/`persist-credentials` **csak ott** állítható.

**A CI mindig az alespec `master` ágát telepíti.** Nincs verzió-rögzítő mező a `conventions.md`-ben. A következmény kimondva: a CI **frissebb keretverzióval** futtathatja a ciklusvéget, mint amivel a fejlesztő a `00`–`08` fázisokat végigvitte. A védelem a keret **visszafelé kompatibilitása**, nem egy pinning-mező.

### 6.1 Teszt-menedzsment (pl. TestDino) — a pipeline-ban, a cikluson KÍVÜL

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

A teszteredmények külső teszt-menedzsment rendszerbe küldése (**TestDino**, ReportPortal, Qase, vagy bármi más) a **projekt CI-jének** a dolga, nem az SDD ciklusé. Ez ugyanaz a határhúzás, mint a merge utáni oldalon: **az SDD a PR beolvasztásáig tart** (`L16-D17`), és ami a trendről, a flaky-tesztekről és a cikluson átnyúló képről szól, azt a git nem tudja megőrizni — tehát nem is ciklus-bizonyíték.

- **A ciklus bizonyítéka a commitolt `test-report/<fázis>/` készlet marad.** Egy feltöltés — sikeres vagy bukott — ezt nem helyettesíti és nem érvényteleníti: egy 502-es SaaS nem tehet pirossá egy zöld kört.
- **A helye a pipeline-ban van**, a `.ci/ci-run-review-merge.sh` hívása **után** (vagy a projekt saját, a merge utáni jobjában), a projekt saját recept szerint. A TestDino a Playwright **reporter-láncában** streamel — a riporter-blokk a projekt `playwright.config.ts`-ébe kerül, a token (`TESTDINO_TOKEN`) a pipeline titok-tárából jön, **soha** nem parancssorból. ⚠ A TestDino riporter-csomagja **Node ≥ 22.12**-t követel: régebbi Node-on be sem töltődik, és az egész teszt-futást megöli.
- **Mérve:** a TestDino-bekötés **éles fiókkal**, végponttól végpontig ki van próbálva (2026-09-22). Egy tanulság, ami minden szolgáltatóra áll: rossz tokennel a futtató `exit 0`-val, **zölden** végez, miközben semmi nem töltődött fel — a feltöltés csak akkor tekinthető megtörténtnek, ha a **futás-URL megjelent**.

- **Példa:** egy GitHub Actions job, ami a beolvasztás után dev környezetre telepít, lefuttatja a dev-tesztet a TestDino riporterrel, és a futás-URL alapján ellenőrzi, hogy a feltöltés tényleg megtörtént: [`prompts/ci/pipelines/github-test-management.example.yml`](../../prompts/ci/pipelines/github-test-management.example.yml). A telepítő **nem** másolja, és az alespec semmi nem hívja — minta a projekt saját CI-jéhez.



### 6.2 Futtatási példák — a `list16` utáni állapotra

Minden példa **szó szerint kimásolható**; a `<…>` helyőrzőket a projekt tölti ki. A szkriptek naplósorai magyarul szólnak (a kimenet-részletek a valódi futásból valók). **Valódi futtatással ellenőrizve (2026-09-30):** a `--dry-run` (egy központosított módban telepített próbaprojekten, `origin` bare repóval, zöld és hiányzó-tokenes esetben), a `ci-run-skill.sh --selftest` és a `--resolve-cycle`. A szolgáltatói API-t érintő hívások (`ci-status.sh`, a teljes kör) éles PR nélkül nem futtathatók — ezeket a szerződésük szerint írtuk le.

**1. Telepítés a CI-ben** — a pipeline klónozza a keretet, és a teljes flag-készlettel telepít (a script maga nem klónoz és nem telepít, `L15-D16`):

```bash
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
export GH_TOKEN=<a szolgáltató tokene>          # push · pipa · merge
export ANTHROPIC_API_KEY=<az ágens kulcsa>      # a CE3 kódreview
bash .ci/ci-run-review-merge.sh
```

**3. Explicit ciklussal** — ha a PR diffje nem egyértelmű, vagy kézzel akarod rögzíteni:

```bash
bash .ci/ci-run-review-merge.sh --cycle specs/cycle-05-demo
```

**4. Száraz futás** — minden előfeltételt ellenőriz (`CE1`, `CE2`, a ciklus-feloldás, `CE-PRE` a push-próbával), kiírja a tervet, és **nem** futtat ágenst, nem ír, nem push-ol:

```bash
bash .ci/ci-run-review-merge.sh --dry-run
```

```text
── A ciklus
  ✓ a PR diffjéből feloldva (L15-D1): specs/cycle-05-demo
── CE-PRE — előfeltételek (a drága lépés előtt)
  ✓ Failure handling: notify
  ✓ GH_TOKEN beállítva
  ✓ push-jog az origin/feature/cycle-05-demo ágra (dry-run)
── DRY-RUN — a terv
  CE9 → CE3 as-review → CE4 merge origin/main → CE4/b verzió-léptetés → CE5 gyors → Sonar → nehéz → riport-kapu
      → CE6 bizonyíték push → CE7 pipa → CE8 merge
  ✓ minden előfeltétel megvan — exit 0
```

Hiányzó tokennél ugyanez `exit 2`-vel áll meg, a változó **nevével**: `✗ hiányzik a GH_TOKEN (vagy GITHUB_TOKEN) — CE7 pipa · CE8 merge`.

**5. Sonarral** — ha a `conventions.md`-ben van Sonar-szekció, mindkét változó **kötelező** (különben `exit 2`); az elemzést a pipeline parancsa futtatja, a belépő a `CE4` után hívja, az egyesített állapotra:

```bash
export AS_SONAR_SCAN_CMD='sonar-scanner -Dsonar.qualitygate.wait=false'
export SONAR_TOKEN=<a Sonar tokene>
bash .ci/ci-run-review-merge.sh
```

**6. Időkorlátok és a CI-szerző felülbírálása:**

```bash
export AS_REVIEW_TIMEOUT=3600          # a CE3 kódreview időkorlátja, mp (alap: 2700)
export AS_MERGE_WAIT=120               # a CE8 türelmi ideje, mp (alap: 60)
export AS_CI_GIT_NAME='alespec CI'     # a CI commitjainak szerzője
export AS_CI_GIT_EMAIL='ci@example.com'
bash .ci/ci-run-review-merge.sh
```

**7. Azure DevOps változat** — 🚧 **under development** (`L15-D11`): a `CE8` beolvasztás itt nem készült el, a kör zöldje után `exit 2`:

```bash
export AS_PROVIDER=azure
export AS_PR_ID=<a PR azonosítója>             # Azure-on kötelező (CE-ID)
export SYSTEM_ACCESSTOKEN=<a build tokene>
bash .ci/ci-run-review-merge.sh
```

**8. A pipa kézzel / az `always()` ág** — ha a fő script elszállt, a piros pipa akkor is kikerül; a `--only-if-missing` a már kint lévő zöldet nem írja felül:

```bash
bash .ci/ci-status.sh failure --only-if-missing --description "a job elszállt"
bash .ci/ci-status.sh --query --sha "$AS_HEAD_SHA"     # success · failure · pending · none
```

**9. Egy skill önállóan** — a CI-adapter (`ci-run-skill.sh`):

```bash
bash .ci/ci-run-skill.sh as-review specs/cycle-05-demo   # egy skill, a kapuk verdiktjével
bash .ci/ci-run-skill.sh --resolve-cycle                 # csak a PR diffjéből feloldott ciklus
bash .ci/ci-run-skill.sh --selftest                      # a bedrótozott ágens próbája (a 00 is futtatja)
```

**10. Teljes GitHub Actions job** (`.github/workflows/alespec.yml`):

```yaml
name: alespec review and merge

on:
  pull_request:
    types: [opened, synchronize, reopened, ready_for_review]

permissions:
  contents: write        # CE6 — a bizonyíték push-olása a PR ágára
  statuses: write        # CE7 — a gépi pipa (Commit Status API)
  pull-requests: write   # CE8 — gh pr merge

concurrency:
  group: alespec-${{ github.event.pull_request.number }}
  cancel-in-progress: false

jobs:
  review-and-merge:
    if: github.event.pull_request.draft == false
    runs-on: ubuntu-latest
    timeout-minutes: 90
    env:
      AS_PROVIDER: github
      AS_BASE_REF: ${{ github.base_ref }}
      AS_HEAD_REF: ${{ github.head_ref }}
      AS_HEAD_SHA: ${{ github.event.pull_request.head.sha }}
      GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.head_ref }}
          fetch-depth: 0
          persist-credentials: true
      - name: Az ágens CLI-je
        run: npm install -g @anthropic-ai/claude-code
      - name: alespec telepítés
        run: |
          git clone --depth 1 <az-alespec-repó-url> "$RUNNER_TEMP/ale-spec"
          "$RUNNER_TEMP/ale-spec/install.sh" --platform claude --prompt-lang en --project-lang hu \
            --path . --force --sdd-mode centralized --ci-agent claude-code
      - name: Review, merge utáni tesztek, beolvasztás
        run: bash .ci/ci-run-review-merge.sh
      - name: Piros pipa, ha a fő lépés elszállt
        if: always()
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
      git clone --depth 1 <az-alespec-repó-url> "$(Agent.TempDirectory)/ale-spec"
      "$(Agent.TempDirectory)/ale-spec/install.sh" --platform claude --prompt-lang en --project-lang hu \
        --path . --force --sdd-mode centralized --ci-agent claude-code
    displayName: alespec telepítés
  - bash: bash .ci/ci-run-review-merge.sh
    displayName: Review, merge utáni tesztek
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

_A `refs/heads/` előtagot a belépő maga levágja; a `refs/pull/N/merge` detached checkoutról a `CE1` áll át a forrás-ágra._

**12. Lokális futás CI nélkül** — a fejlesztő gépén, a ciklus **felküldött** ágán (tiszta munkafa, minden commit push-olva), a gép meglévő `gh` és `claude` bejelentkezésével. Env var és token nem kell (lásd *Lokális mód* az 5. szakaszban):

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
  · lokális mód: a GH_TOKEN a helyi `gh` bejelentkezésből (gh auth token)
  ✓ GH_TOKEN beállítva
  ✓ lokális mód: a claude-code a helyi bejelentkezéssel fut (claude auth status)
  …
  ✓ minden előfeltétel megvan — exit 0
```

A **teljes kör** ugyanígy, `--dry-run` nélkül — ⚠ ez **tényleg** reviewt futtat, push-ol, pipát tesz ki és **beolvasztja a PR-t**. Demóhoz eldobható repón vagy ciklus-ágon:

```bash
bash .ci/ci-run-review-merge.sh --local
```

`--local` nélkül a script CI-módban fut, és a `claude-code` ágens kulcsát env varból kéri (`✗ hiányzik az ANTHROPIC_API_KEY (vagy CLAUDE_CODE_OAUTH_TOKEN)`) — a helyi bejelentkezést nem nézi.

**13. A kilépő kódok a pipeline-ban** — `0` beolvasztva vagy jóváhagyásra vár · `1` bukás (a bizonyíték fent, a piros pipa kint, az értesítés elment) · `2` emberi döntés kell (ütközés, hiányzó terv, nyitott `*-questions.md`, hiányzó előfeltétel):

```bash
set +e
bash .ci/ci-run-review-merge.sh
rc=$?
set -e
case "$rc" in
  0) echo "beolvasztva, vagy minden gépi kapu zöld és emberi jóváhagyásra vár" ;;
  1) echo "bukás — a bizonyíték a PR ágán, a riport a ciklus test-report/ mappájában"; exit 1 ;;
  2) echo "emberi döntés kell — lásd a job-logot és a ciklus *-questions.md fájljait"; exit 1 ;;
  *) echo "váratlan kilépő kód: $rc"; exit 1 ;;
esac
```

**14. A verzió-léptetés a CI-ben** (`L16-D7`, `L16-D25`) — a `CE4/b` lépés a `CE4` egyesítés **után**, a `CE5` tesztek **előtt** fut: a `version-bump.py` a fő branch `VERSION`-jéből számol, beírja a `VERSION`-t, és lefuttatja a `conventions.md` `## Verziózás` szekciójának `Verzió-szinkron parancs`-át; a léptetés a `CE6` bizonyíték-commitjával kerül a PR ágára, tehát a merge-commit része. **A pipeline dolga egyetlen dolog:** a szinkron-parancs eszköze legyen ott a runneren — pl. egy Maven-projektnél:

```yaml
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '21'
      # … utána a „Review, merge utáni tesztek, beolvasztás” lépés — a CE4/b ebben fut
```

Bukott szinkronnál a léptetés visszaáll, a `VP2` és a merge nem fut, és a `CE-FAIL` ág viszi a bizonyítékot, a piros pipát és az értesítést (`L16-D22`). A **tagelés és a kiadás** a projekt CI/CD-jéé, a merge után, a kereten kívül (`L16-D1`).

---

## 7. Hibakezelés

Bárhol bukik a review, az egyesítés vagy a tesztkör, **ugyanaz történik, ebben a sorrendben**:

1. a **bizonyíték commitolása és push-olása** a forrás-ágra — a bukott kör riportja a fontosabb, és a ciklus ágába kell kerülnie;
2. **piros pipa** a friss head SHA-ra;
3. **értesítés** a `notify.py`-val (Slack / Teams / saját parancs, a `conventions.md` szerint);
4. kilépés `1`-gyel (bukás) vagy `2`-vel (emberi döntés).

**A kérdés = STOP.** Ha a skill kérdezni akarna, a kérdés a ciklusmappa `*-questions.md` fájljába kerül, megy az értesítés, és az adapter `exit 2`-vel tér vissza. A PR nyitva marad, a fejlesztő a saját gépén folytatja. **Kitalált válasz gépi futtatásban észrevétlen marad** — nincs ember a hurokban, aki észrevegye.

**Merge-ütközésnél a keret nem találgat:** `exit 2` és kérdés. Ez a szabály nem CI-specifikus, csak itt a legfontosabb.

**Az értesítés a központosított út EGYETLEN visszacsatolása**, amikor nincs ember a képernyő előtt. Ha az némán bukik, a bukott ciklusról **senki nem tud**. Ezért a hiányzó env var beszédes hiba, nem néma átlépés, és ezért próbálja ki a `00-init-project` a csatornát a projekt indításakor.

**Az `auto-fix-loop` még nincs kész.** A `Failure handling` mező felajánlja az értéket, de a mechanizmusa nem létezik — ezért a választása **hangos hiba**: a `00` STOP-ol, a scriptek pedig védekezően `exit 2`-vel állnak meg, ha egy kézzel szerkesztett `conventions.md`-ben mégis ezt találják. Ami jönni fog: CI-oldali javító hurok a `07` változatlan leállási korlátaival. Ami ma van: a `notify` ág, ahol a javítást **ember** indítja.

---

## 8. Korlátok és mért tények

**Az Antigravity nem lehet CI-ágens.** A CLI-nek (1.107.0) nincs headless módja. A telepítő ezért **vissza is utasítja** az `--ci-agent antigravity` értéket, beszédes hibával. A lokális, interaktív használatot ez nem érinti. A mért részletek: [Ágens-specifikus integráció](platform-integration.md).

**A Azure DevOps `under development`.** Ami **kész lesz**: a pipeline-minta, a státusz-kiírás és a beolvaszthatóság-kérdés terve, a gépi identitás receptje. Ami **nem**: a `09a` PR-nyitása és a `09c` beolvasztása — vagyis a lánc az Azure-ágon **a `09a`-nál elakad**. Ezért nem azt írjuk, hogy „CI/CD ready: GitHub és Azure DevOps", pont: az olvasó ebből azt értené, hogy az Azure-os projektje végigfut, és a legrosszabb helyen állna meg — azután, hogy a `00`–`08` fázisokat már végigcsinálta.

**Az ágens kilépő kódja NEM verdikt.** Mérve 2026-09-22-én: a `cursor-agent` **hitelesítési hiba után is `exit 0`-val lép ki** („Authentication required…"). Ezért jön a fázis verdiktje a **determinisztikus kapuktól**, nem az ágenstől. Ez teszi a négy platformot vállalhatóvá: egy elavult kapcsoló így **hangos** bukást okoz, nem csendben rossz eredményt.

**A GitHub egy konkurencia-csoportban legfeljebb egy futást tart függőben.** Ha egy harmadik érkezik, a korábban függőben lévőt **eldobja** — három egyidejű PR mellett a középső köre elmaradhat. Nem veszélyes (a kötelező check hiányában a PR blokkolva marad, és a PR felületén látszik a függőben lévő elvárás), de **újrafuttatást igényel**. Azure DevOps-on a pipeline-sor natívan FIFO.

**Verseny a pipa és az új push között.** Ha a fejlesztő a bizonyíték-commit és a pipa-kiírás között push-ol, a pipa a korábbi SHA-ra kerül, a head viszont az új. **Ez helyes** — új kódhoz új review kell —, és magától gyógyul, mert az új push új futást indít. Tudni kell viszont, hogy a PR egy körig „hiányzó pipával" áll.

**A merge utáni kör minden push-ra lefut**, nem csak a végén — konténeres környezet, `compose`, lassú. Ez tudatos: **új kódhoz új bizonyíték kell**. A `Skip post-merge tests if master unchanged` mező ezen csak részben segít, mert itt a **branch** változik, nem a main.

**Vállalt duplikáció.** A CI-belépő a `09c-merge` skill **lépés-sorrendjét** valósítja meg újra. Az egyes lépések nem duplikálódnak (mindegyik ugyanazt a meglévő scriptet hívja), de a **sorrend és a bukás-kezelés igen**: ha a skill prózája változik, a scriptet is módosítani kell, és fordítva. Ez tudatos, átmeneti ár; a végleges feloldás a „vékony skill egy vastag orchestrátor scripten" átrendezés lenne.

---

## 9. Hibakeresés

| tünet | valószínű ok | mit nézz |
|---|---|---|
| a PR „Expected — Waiting for status to be reported"-nál áll | a pipa nem került ki: a job elszállt, vagy az `always()` ág hiányzik a pipeline-ból | a job-log vége; van-e `ci-status.sh` hívás az `always()` ágon |
| a kör zöld, de a PR nem beolvasztható | a branch policy **más néven** vár pipát, mint amit a job kiír | a policy-ben a státusznév pontosan `alespec/review-and-test-runner`-e |
| `exit 2` rögtön az elején, változónévvel | hiányzó titok vagy hiányzó push-jog | az előfeltétel-ellenőrzés által kiírt **változónév**; a gépi identitás Contribute joga |
| „a CI-ágens NINCS bedrótozva ebbe a scriptbe" | a `.ci/` nem a telepítőtől származik (kézzel másolt vagy régi példány) | futtassátok újra a telepítőt `--sdd-mode centralized --ci-agent <név>`-vel |
| a scripts-mappa nem található | a keret nincs telepítve ebbe a checkoutba, vagy szokatlan a layout | a pipeline 3. lépése lefutott-e; felülbírálás: `AS_SCRIPTS_DIR` |
| a `00` STOP-ol: `centralized`, de nincs `.ci/` | a projekt `conventions.md`-je központosított utat mond, a telepítés viszont izolált volt | telepítő újrafuttatása a központosított flagekkel |
| a Sonar „zöld", de gyanúsan | efemer Sonar-példány előzmény nélkül — az „új kód" az egész kódbázis | a `Sonar mode` mező értéke `central`-e |
| a ciklus-feloldás `exit 2` | a PR diffje nem érint `specs/cycle-*/` útvonalat — nem SDD-ciklus PR-je | kézi hotfix vagy SDD-n kívüli módosítás; a következő ciklus preflightja is figyelmeztet rá |

**Az első kérdés mindig ugyanaz:** *a verdikt melyik kaputól jött?* A job-log a kapu-scriptek kilépő kódját írja ki, és a bizonyíték a ciklus `test-report/` mappájában, a PR-ágra commitolva ott van — sikernél és bukásnál egyaránt. Ha valami „zöld, de nem stimmel", a bizonyítékot nézd, ne a job státuszát.

---

**Kapcsolódó oldalak:** [Teljes alespec flow (00–09)](full-flow.md) · [Minőségi kapuk, döntési napló és review](quality-gates.md) · [Az önjavító hurkok](self-healing-loops.md) · [conventions.md — Projekt konvenciók](conventions.md) · [Installáció](installation.md) · [Ágens-specifikus integráció](platform-integration.md)
