# A Sonar-plugin beállítása

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

A Sonar (SonarQube / SonarCloud) a keret beépített kódelemző pluginja. Ez az oldal egy helyen adja, amit a beállításához tudni kell: mikor fut, melyik beállítás hol él (a cím, a projekt-kulcs, a token), mit ad a plugin és mit a projekt a scanner parancsához, hogyan kerül a Sonarba a lefedettség, mihez méri a Sonar az „új kódot”, és mi a teendő, ha megáll. A plugin-modell általában — a `plugin.json`, a hookok, a `result.json` — a [Pluginok](plugins.md) oldalon áll; az ítélet és a javító hurok részletei a [Minőségi kapuk](quality-gates.md#a-sonar-mint-beépített-plugin) oldalon.

## Mikor fut a Sonar

A Sonar akkor fut, ha a projekt kódelemzője a Sonar. Ehhez három dolog kell a `conventions.md`-ben:

```markdown
## Statikus és biztonsági ellenőrzések

| Ellenőrzés | Parancs | Bukás | Fázis |
|---|---|---|---|
| sonar | `<a scanner parancsa, {sonar_url} és {sonar_key} helyőrzővel>` | `plugin: sonar` | validate |

## Kódelemzés

- **Kódelemző:** `sonar`

## Sonar minőségellenőrzés

- **Sonar mode in cycle:** `local`
- **Sonar mode in CI:** `n/a`
- …
```

- a statikus tábla `sonar` sora, `plugin: sonar` ítélettel és `validate` fázissal (a Sonar-plugin más fázist nem enged);
- a `## Kódelemzés` szakasz `Kódelemző` mezője, amely ezt a sort nevezi meg;
- a `## Sonar minőségellenőrzés` szakasz — ez **a Sonar-plugin saját szakasza**: a sablonja a pluginé, csak a Sonar bekötésével áll, és csak a plugin olvassa.

A sor a validálási kör statikus rétegében fut (`/as-validate`, `/as-validate-quick-flow`, a PR köre), a gyors tesztek után és a nehéz tesztek előtt.

## A beállítás menete

A Sonart az `/as-project-setup` köti be: a kódelemző kérdésénél a Sonart választod (vagy később: `/as-project-setup sonar`), és a Sonar-plugin beállító interjúja következik. Az interjú három kérdést tesz fel:

1. **Ki kezeli a Sonar szervert?** Ha nincs központi szerver, és nem kérsz tartós, tokenes helyi Sonart, a válasz `local` — a keret kezeli. Minden más szerver `remote`.
2. **Hol élnek a scanner-beállítások?** `sonar-project.properties`, `pom.xml`, `build.gradle` `sonar { }` blokk, vagy a scanner parancsának kapcsolói.
3. **Van-e speciális beállítás?** Kizárások, **a lefedettségi riport útja**, Quality Gate vagy profil, nyelvi verzió.

Központosított SDD-nél (`SDD mode: centralized`) egy negyedik kérdés is jön: milyen Sonar fusson a PR körében a központi CI-ben.

Az interjú ezeket írja:

| hova | mit |
|---|---|
| a statikus tábla | a `sonar` sort, a projekt stackjéhez igazított scanner-paranccsal |
| `## Kódelemzés` | `Kódelemző: sonar` |
| `## Sonar minőségellenőrzés` | a két mód-mezőt, a scanner-beállítások helyét és a speciális beállításokat |
| `.alespec-env/sonar.env` | a nem titkos adatokat (cím, port, projekt-kulcs, `local` módban a konténer és a kötet neve) |
| `.alespec-secrets/` | semmit — a tokent te írod be (`remote` módban) |

A lezáró kapu (`static-checks.py --check`) a hiányzó adatot a nevével és a helyével jelzi. A javaslatok a repóból jönnek (a build-fájlokból, egy meglévő `sonar-project.properties`-ből); a meglévő scanner-beállítást az interjú megnevezi, nem írja át.

## A három mód

A `Sonar mode in cycle` mező a fejlesztő gépén futó elemzésé (a ciklus, és a gépen futó PR-kör is):

| mód | mit jelent | mi kell hozzá |
|---|---|---|
| `local` | **a keret kezeli a szervert**: projektenként egy saját, `ale-spec.managed=local` címkés konténer (`docker.io/library/sonarqube:community`), tartós nevesített kötettel, csak a `127.0.0.1:<port>` címen, token nélkül. A validálás indítja (ha nincs, létrehozza), a végén leállítja — csak azt, amelyet ő indított. | `podman` vagy `docker`; a `.alespec-env/sonar.env` (`SONAR_PORT`, `SONAR_PROJECT_KEY`) |
| `remote` | **minden szerver, amelyet nem a keret kezel**: céges SonarQube, SonarCloud, vagy a gépeden tartósan futó, saját, tokenes konténer. A keret nem indítja és nem állítja le. | a cím (`SONAR_SCHEME`, `SONAR_HOST`, és ha nem a séma alapértéke, `SONAR_PORT`; útvonal-előtagnál `SONAR_PATH`), a `SONAR_PROJECT_KEY` és a `SONAR_TOKEN` |
| `none — <ki, mikor>` | a Sonar a futásban nem fut (`sonar: nem fut — …`); nem bukás, de nem is zöld Quality Gate. Csak a felhasználó kifejezett utasítására, indoklással. | — |

A `Sonar mode in CI` mező a központi CI-ben futó PR-köré: `remote` · `local` · `none` · `undecided`, és `n/a`, ha a PR köre nem a központi CI-ben fut. A két mező független. **Hogy egy futásban melyik érvényes:** a központi CI-ben a CI-mező, minden más futásban (a CI-belépő `--local` köre is) a ciklus-mező. A CI-mező `undecided` értéke csak a központi CI előellenőrzését állítja meg; a fejlesztő gépén figyelmeztetés.

**Egy címke nélküli helyi Sonar** (például egy régebben kézzel indított `sonarqube` konténer) `local` módban nem használható — a keret az ilyen konténert soha nem indítja, nem állítja le és nem törli. Ha azt akarod használni, vedd fel `remote`-ként, tokennel; ha a keretre bízod, az `local` módban egy külön, saját konténert kap.

## Hol él melyik beállítás

| beállítás | hol | mikor kell | jelentése |
|---|---|---|---|
| `Sonar mode in cycle` | `conventions.md`, `## Sonar minőségellenőrzés` | mindig | `local` · `remote` · `none — <ki, mikor>` |
| `Sonar mode in CI` | ugyanott | központosított SDD-nél | `remote` · `local` · `none` · `undecided`; különben `n/a` |
| `SONAR_MODE` | `.alespec-env/sonar.env` | ha áll | egyeznie kell a `Sonar mode in cycle` értékével — az eltérés `exit 2` |
| `SONAR_SCHEME`, `SONAR_HOST`, `SONAR_PORT` | `.alespec-env/sonar.env` | `remote`: a séma és a host, a port csak akkor, ha nem a séma alapértéke (`https` → 443, `http` → 80); `local`: a port | a cím: `<séma>://<host>:<port>` |
| `SONAR_PATH` | `.alespec-env/sonar.env` | `remote`, ha a szerver útvonal-előtag alatt fut | az előtag, például `/sonar` — a cím ekkor `<séma>://<host>:<port>/sonar`; a perjelek mindegy, hogy állnak; `local` módban nem számít |
| `SONAR_PROJECT_KEY` | `.alespec-env/sonar.env` | `local`, `remote` | az alapkulcs — a gépeden ciklusonként `<kulcs>-cycle-NN` lesz belőle |
| `SONAR_ORGANIZATION` | `.alespec-env/sonar.env` | ha a szerver kéri (SonarCloud) | a plugin `-Dsonar.organization`-ként fűzi a parancshoz |
| `SONAR_CONTAINER`, `SONAR_VOLUME` | `.alespec-env/sonar.env` | `local` | a keret konténerének és kötetének neve (alapból `ale-spec-sonar-<repó>` és `ale-spec-sonar-<repó>-data`) |
| `SONAR_TOKEN` | `.alespec-secrets/` egy fájljában (`SONAR_TOKEN=…`), vagy környezeti változó | csak `remote` | a hitelesítés |
| `SONAR_HOST_URL` | környezeti változó | választható | ha be van állítva, felülírja a `SONAR_SCHEME` / `SONAR_HOST` / `SONAR_PORT` hármasból képzett címet |

**A két mappa:**

- `.alespec-env/` — **követett**, a repóba kerül: a nem titkos adatok. Ha benne titok-nevű változó áll (`*_TOKEN`, `*_PASSWORD`), a betöltő figyelmeztet.
- `.alespec-secrets/` — **gitignore-olt** (Claude Code-on a `permissions.deny` is védi): a titkok. A `README.md` kivételével minden fájlja `NÉV=érték` sorokból áll, például `.alespec-secrets/sonar.env`.

**A betöltési sorrend:** környezeti változó → `.alespec-secrets/` → `.alespec-env/`. Egy `export SONAR_TOKEN=…` tehát minden fájlt felülír. A betöltő a fájlokat szövegként olvassa (nem `source`-olja), a nevet kiírja, az értéket soha.

### A cím és a projekt-kulcs

A scanner parancsába **ne írj címet és kulcsot**: a `{sonar_url}` és a `{sonar_key}` helyőrző áll benne, és a plugin a futás szerint tölti ki.

| futás | cím | kulcs |
|---|---|---|
| a gépeden, `local` | `http://127.0.0.1:<SONAR_PORT>` | `<SONAR_PROJECT_KEY>-cycle-NN` |
| a gépeden, `remote` | a `.alespec-env/sonar.env` címe (a `SONAR_PATH` előtaggal) | `<SONAR_PROJECT_KEY>-cycle-NN` |
| a központi CI-ben, `remote` | a job `SONAR_HOST_URL` változója | a job `SONAR_PROJECT_KEY` változója — **állandó**, utótag nélkül; PR-elemzés |

A beírt cím (például `-Dsonar.host.url=http://127.0.0.1:9100`) a központi CI-ben rossz szerverre elemezne — ott a futás megáll.

### A token

- A scanner a `SONAR_TOKEN` **környezeti változóból** olvassa. Konténerben futó scannernél a változót érték nélkül kell átadni: `-e SONAR_TOKEN`. **A token értéke soha nem kerül a parancsba** (sem `-Dsonar.token=<érték>` alakban).
- A plugin a Quality Gate és a találatok lekérdezéséhez ugyanezt a tokent használja.
- `local` módban nincs token: a keret konténere token nélkül fogad elemzést. Ha a parancs `local` módban mégis tokent kap, a plugin figyelmeztet — egy másik szerverhez való token ott `401`-et adna.

### Jelszó

**Jelszó-beállítás nincs**: a Sonar felé a keret csak tokennel hitelesít. Ha a szerveredhez csak felhasználónév és jelszó van, generálj tokent a Sonar felületén (*My Account → Security*), és azt add meg.

Egy kivétel van, és csak a keret saját konténerén (`local`): a keret a SonarQube gyári `admin:admin` fiókjával

- engedélyezi a token nélküli elemzést (az `Anyone` csoport `scan` és `provisioning` joga), ha még nincs megengedve;
- a ciklus lezárásakor törli a ciklus `<kulcs>-cycle-NN` projektjét.

Ha ezen a konténeren átírod az admin jelszavát, a token nélküli hozzáférés ellenőrzése környezeti hibával (`ENV`) áll meg, a kulcs törlése pedig egy figyelmeztető sor lesz.

### A központi CI (`Sonar mode in CI: remote`)

Ezen az ágon **minden adat a CI job környezetéből jön** — a repó fájljai (`.alespec-env/`, `.alespec-secrets/`) itt nem számítanak, így egy elfelejtett CI-változó nem küldi csendben a fejlesztő gépének címére az elemzést:

| változó | hol (GitHubon) | kötelező |
|---|---|---|
| `SONAR_HOST_URL` | *Settings → Secrets and variables → Actions → Variables* | igen |
| `SONAR_PROJECT_KEY` | ugyanott | igen |
| `SONAR_ORGANIZATION` | ugyanott | ha a szerver kéri (SonarCloud) |
| `SONAR_TOKEN` | *… → Secrets* | igen |

A plugin a PR három kapcsolóját (`sonar.pullrequest.key`, `.branch`, `.base`) az `AS_PR_ID`, `AS_HEAD_REF` és `AS_BASE_REF` értékéből maga fűzi a parancshoz. A projektnek az állandó kulccsal már léteznie kell a szerveren, és a SonarCloud-projekten az automatikus elemzést ki kell kapcsolni. A részletek és a pipeline-minták: [Központosított CI — Sonar a központi CI-ben](centralized-ci.md#sonar-a-központi-ci-ben).

## A scanner parancsa: mit ad a plugin, mit a projekt

A plugin nyelvfüggetlen: a nyelvi beállításokat nem ismeri és nem ellenőrzi.

| ki adja | mit |
|---|---|
| **a plugin** | a cím és a kulcs (a két helyőrző), a szervezet, a központi CI-ben a PR három kapcsolója, `local` módban a `-Dsonar.scm.disabled=true` és a rögzített `sonar.projectVersion`; a Quality Gate kiértékelése |
| **a projekt** | a forrás és a tesztek helye, a fordított osztályok, a lefedettségi riport útja, a kizárások, a nyelvi verzió — a Sonar saját `sonar.*` beállításai |
| **a Sonar szerver** | a Quality Gate (például a lefedettség küszöbe az új kódon) és a Quality Profile (mely szabályok élnek) |

A projekt-oldali beállítás három helyen állhat — a Sonar-szakasz `Scanner-beállítások helye` mezője mondja meg, melyiken: a `sonar` sor parancsában (`-D…` kapcsolók), a `sonar-project.properties`-ben, vagy a build-fájlban. Az `/as-project-setup` a parancsot a repó szerkezetéből javasolja; ez javaslat, nem nyelvenkénti, gépileg ellenőrzött recept — a beállítás után érdemes a sort egyszer kézzel lefuttatni ([lent](#kézi-próba)).

**Python** — scanner-konténerrel, a kapcsolók a parancsban:

```text
podman run --rm --network=host -e SONAR_TOKEN -v "$PWD:/usr/src:z" docker.io/sonarsource/sonar-scanner-cli -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url} -Dsonar.sources=src -Dsonar.tests=tests -Dsonar.python.version=3.12 -Dsonar.python.coverage.reportPaths=coverage.xml
```

**Java, Maven** — a parancs `mvn sonar:sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}` (`remote` módban `-Dsonar.token=$SONAR_TOKEN`-nel: a változó neve, nem az értéke), a beállítások a `pom.xml`-ben:

```xml
<properties>
  <sonar.coverage.jacoco.xmlReportPaths>target/site/jacoco/jacoco.xml</sonar.coverage.jacoco.xmlReportPaths>
  <sonar.exclusions>**/generated/**</sonar.exclusions>
</properties>
```

**Java, Gradle** — a parancs `./gradlew sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}`, a beállítások a `build.gradle`-ben:

```groovy
plugins { id "org.sonarqube" version "<verzió>" }
sonar {
  properties {
    property "sonar.coverage.jacoco.xmlReportPaths", "build/reports/jacoco/test/jacocoTestReport.xml"
  }
}
```

**Java, `sonar-scanner-cli`-vel** — itt a `sonar.java.binaries` (például `target/classes`) kötelező: a Java-elemzés a fordított osztályokat is nézi.

**Node.js / TypeScript** — scanner-konténerrel, a beállítások a `sonar-project.properties`-ben:

```properties
sonar.sources=src
sonar.tests=src
sonar.test.inclusions=**/*.test.ts,**/*.spec.ts
sonar.exclusions=**/node_modules/**,dist/**
sonar.javascript.lcov.reportPaths=coverage/lcov.info
```

SELinuxos gépen a kötet `":/usr/src:z"` legyen.

## A tesztek és a lefedettség

**A Sonar nem futtat teszteket.** Statikus elemző: a kódot olvassa, és a tesztek által *már előállított* riportokat tölti be. Hogy milyen tesztek futnak, azt a keret dönti el, a `conventions.md` tesztfuttatási táblájából.

Egy validálási kör sorrendje:

1. **gyors tesztek** — a teszt-tábla parancsai; ha a parancs lefedettségi riportot is ír, itt keletkezik;
2. **statikus réteg** — a `sonar` sor: a scanner a forrást és a *már kész* riportot olvassa;
3. **nehéz tesztek** — a Sonar után futnak, ezért az ő lefedettségük nem kerül a Sonarba.

Ezért a lefedettség két helyen dől el, és a kettőnek egyeznie kell:

- **a tesztparancs írja** a riportot (a teszt-tábla, nem a Sonar-sor) — például `python3 -m pytest --cov=src --cov-report=xml:coverage.xml`, `mvn test jacoco:report`, `jest --coverage`;
- **a Sonar-beállítás olvassa** — `sonar.python.coverage.reportPaths`, `sonar.coverage.jacoco.xmlReportPaths`, `sonar.javascript.lcov.reportPaths`.

Ha a riport hiányzik vagy rossz úton áll, a Sonar `0%` lefedettséget lát: a Quality Gate lefedettségi feltétele bukik, és a validálás egy `Sonar QG: new_coverage …` tételt kap. A plugin nem nézi, hogy a riport létezik-e és friss-e — egy régi, újra nem írt riport is beolvasódik.

**Konténerben futó scanner és abszolút utak.** A scanner-konténer a projektet `/usr/src`-ként látja. Ha a lefedettségi riport a gép abszolút útjait tartalmazza (a `coverage.py` XML-riportja alapból ilyen), a scanner a fájlokat nem találja, és a lefedettség hiányzik — a scanner naplója erről figyelmeztet. Python-projektben a megoldás a relatív út: a `.coveragerc`-ben `[run]` alatt `relative_files = True`, a `pyproject.toml`-ban `[tool.coverage.run]` alatt `relative_files = true`.

## Az „új kód” és a korábbi futások

A plugin nem emlékszik: minden futásban **a most feltöltött elemzés** Quality Gate-jét és találatait olvassa (megvárja, míg a szerver feldolgozza). Az előzmény a Sonar szerveren él, és ez dönti el, mihez mér a Quality Gate:

- **Ciklusonként külön projekt.** A gépeden a kulcs `<kulcs>-cycle-NN`: egy cikluson belül a körök elemzései egymásra épülnek, a ciklusok között nincs folytonosság.
- **`local` mód — alap-scan.** A ciklus első elemzése előtt a plugin egy alap-scant futtat a ciklus kiinduló pontján (a fő ággal közös commit), egy önálló helyi klónban. Minden `local`-scan `-Dsonar.scm.disabled=true`-val és rögzített `sonar.projectVersion`-nel fut, így az „új kód” pontosan a ciklus változása. A tár tartós, ezért az alap-scan ciklusonként egyszer fut (ha a kulcs már létezik, kimarad). Az alap-scan klónjában nincs lefedettségi riport — ez rendben van, ott csak a kiinduló állapot kell. A ciklus lezárásakor a plugin törli a ciklus kulcsát.
- **`remote` mód — a szerver beállítása dönt.** Alap-scan nincs; az „új kód” definícióját a szerver adja. **A ciklus legelső elemzése egy új projekten, viszonyítási pont nélkül fut: az új kódra vonatkozó feltételek (például a lefedettség) ilyenkor üresek, és a Quality Gate zöld lehet.** A későbbi körök a szerver beállítása szerint mérnek. A ciklus kulcsát a keret `remote` módban nem törli — a próba-projekteket a Sonar felületén kézzel törölheted.
- **A központi CI — PR-elemzés.** Állandó kulccsal; a viszonyítási pont a fő ág elemzése a szerveren, amelyet a projekt saját CI-jének kell előállítania — a keret a fő ágat nem elemzi.

A keret maga nem a lefedettséget, hanem **a bukott tételeket** követi körről körre: minden tétel stabil azonosítót kap (`Sonar: <szabály> <fájl>:<sor> (<SÚLYOSSÁG>)`, `Sonar QG: <feltétel>`), és ha ugyanaz a tétel a javítás után is visszajön, a javító hurok a rögzített korlát után megáll ([Az önjavító hurkok](self-healing-loops.md)).

## Az ítélet

A Sonar-sor ítélete a kör mappájában áll: `round-NN/plugins/sonar/result.json`, mellette a riport, a `sonar-report.md` (a Quality Gate státusza, a bukott feltételek, a nyitott találatok súlyosság szerint).

| ítélet | mikor |
|---|---|
| `PASS` | a Quality Gate `OK` (a `MINOR` / `INFO` találat nem blokkol) |
| `FAIL` | `BLOCKER` / `CRITICAL` / `MAJOR` találat (tételenként egy `Sonar: …` tétel), vagy blokkoló találat nélkül bukott Quality Gate (`Sonar QG: …` küszöb-tétel) — a tételek az `as-implement-fixer`-hez kerülnek |
| `SKIPPED` | a futás mód-mezője `none` — nem bukás |
| `STOP` | konfigurációs hiba: hiányzó cím, kulcs, token, hiányzó vagy ismeretlen mód-mező — `/as-project-setup sonar` |
| `ENV` | környezeti hiba: a szerver nem érhető el, a konténer nem indul, a scanner nem nulla kóddal tér vissza — a javító hurok nem javítja |

A javító a plugin javítási útmutatóját is megkapja: a szabályt kikapcsolni, a sort `NOSONAR`-ral elnémítani vagy a Sonar-konfigurációt gyengíteni nem javítás. A részletek: [Minőségi kapuk — A Sonar mint beépített plugin](quality-gates.md#a-sonar-mint-beépített-plugin).

## Kézi próba

A beállítás után, egy ciklus nélkül is (a példák a Claude Code útjával; más platformon a platform scripts-mappája):

```bash
S=.claude/scripts
python3 $S/plugin_loader.py show sonar                       # a plugin látszik-e
python3 $S/static-checks.py --check                          # a mód és az adatai rendben vannak-e
python3 $S/plugins/command/sonar/hooks/sonar_common.py reachable conventions.md   # a szerver elérhető-e a tokennel
python3 $S/static-checks.py --round-dir test-runs/sonar-proba --cycle cycle-01 --only sonar
cat test-runs/sonar-proba/plugins/sonar/result.json
python3 $S/static-checks.py --teardown                       # local: leállítja a konténert, ha ez a futás indította
python3 $S/static-checks.py --forget-cycle cycle-01          # local: törli a cycle-01 kulcsot
```

A próba a szerveren létrehozza a `<kulcs>-cycle-01` projektet; `remote` módban ezt kézzel töröld, vagy olyan ciklus-nevet adj, amelyet úgyis használni fogsz.

A Sonar-plugin közös modulja (`hooks/sonar_common.py`) kézi parancssort is ad:

| parancs | mire való |
|---|---|
| `sonar_common.py mode conventions.md` | a `Sonar mode in cycle` értéke |
| `sonar_common.py check conventions.md` | a szakasz, a mód és a mód adatai |
| `sonar_common.py effective-mode [--ci] conventions.md` | melyik mező érvényes ebben a futásban |
| `sonar_common.py reachable conventions.md` | a szerver elérhető-e (a tokennel) |
| `sonar_common.py ensure-local conventions.md` · `stop-local conventions.md` | `local`: a keret konténerének indítása, leállítása |
| `sonar_common.py init-local --project-key <kulcs> [--port <port>]` | `local`: szabad port (9100–9399) és a `.alespec-env/sonar.env` |
| `sonar_common.py delete-key --cycle <ciklus>` | `local`: a ciklus kulcsának törlése |

## Ha megáll

| tünet | ok | teendő |
|---|---|---|
| `ENV`: „a `remote` Sonar a helyi gépen fut (…), de nem érhető el” | `remote` módban a cím a saját gépedre mutat, és a Sonar nem fut. A keret nem a sajátját indítaná el, ezért nem nyúl hozzá. | Indítsd el (`podman start <konténer>` vagy `docker start <konténer>`), várd meg az `UP`-ot (`/api/system/status`), és futtasd újra. Ha a keretre bíznád: `/as-project-setup sonar`, `local` mód. |
| `STOP`: hiányzó `SONAR_TOKEN`, `SONAR_HOST`, `SONAR_PORT`, `SONAR_SCHEME` vagy `SONAR_PROJECT_KEY` | `remote` (vagy `local`) módban egy kötelező adat nincs meg; a kimenet a nevét és a helyét adja. | Pótold a megnevezett helyen: a tokent a `.alespec-secrets/`-be, a többit a `.alespec-env/sonar.env`-be. |
| `STOP`: a `SONAR_MODE` eltér a `Sonar mode in cycle` értékétől | A `.alespec-env/sonar.env` és a `conventions.md` mást mond. | Igazítsd egymáshoz — vagy futtasd újra a beállítást: `/as-project-setup sonar`. |
| `ENV`: a keret konténere nem indul — címke nélküli konténer ugyanezen a néven | Egy nem a keret által létrehozott konténer foglalja a nevet; a keret ehhez nem nyúl. | Adj más nevet (`SONAR_CONTAINER` a `.alespec-env/sonar.env`-ben), vagy használd a meglévőt `remote`-ként, tokennel. |
| `ENV`: a keret konténere hitelesítést követel | A `local` konténeren a token nélküli hozzáférés nem kapcsolható be (például átírták az admin jelszavát). | Ha a konténer tartalma nem kell, töröld a kötetével együtt (a keret újra létrehozza), vagy vedd fel `remote`-ként, tokennel. |
| `ENV`: a szerver nem érhető el, vagy `404` jön az API-ra, pedig a böngészőben a Sonar a `…/sonar` címen él | A szerver útvonal-előtag alatt fut, a cím viszont előtag nélkül áll. | Írd a `.alespec-env/sonar.env`-be: `SONAR_PATH=/sonar` (a portba vagy a hostba ne írj előtagot). |
| `ENV`: nincs `podman` / `docker` | `local` módban konténer-futtató kell. | Telepíts egyet, vagy használj `remote` szervert. |
| `FAIL`: `Sonar QG: new_coverage …`, pedig vannak tesztek | A Sonar nem látja a lefedettséget: a tesztparancs nem ír riportot, más úton írja, mint ahol a Sonar keresi, vagy abszolút utakkal. | Lásd fent: [A tesztek és a lefedettség](#a-tesztek-és-a-lefedettség). |
| `remote` módban a ciklus első köre zöld, a második bukik | Az első elemzésnek nem volt viszonyítási pontja, az „új kód” feltételei üresek voltak. | Ez a szerver „new code” beállításából következik ([fent](#az-új-kód-és-a-korábbi-futások)); a második kör már mér. |
| A központi CI-ben `404` a projektre | `remote` CI-módban a projektnek az állandó kulccsal léteznie kell; egy privát projekt jogosulatlan kérésre is `404`-et ad. | Nézd meg a `SONAR_PROJECT_KEY`-t, a `SONAR_ORGANIZATION`-t és a token jogát. |
| `STOP` a régi mezőnevekre (`Sonar mode`, `Sonar in CI`) | A `conventions.md` egy régi formátumból maradt. | `/as-project-setup frissítés`. |

További tünetek: [Hibaelhárítás](troubleshooting.md).

## Lásd még

- [Pluginok](plugins.md) — a plugin-modell: a `plugin.json`, a hookok, a `result.json`, egy saját kódelemző;
- [Minőségi kapuk](quality-gates.md#kódelemzés) — a kódelemzés a validálásban, a Sonar ítéletének részletei;
- [Központosított CI](centralized-ci.md#sonar-a-központi-ci-ben) — a Sonar a PR körében, a CI-változók;
- [conventions.md — Projekt konvenciók](conventions.md) — a statikus tábla és a `## Kódelemzés` szakasz;
- [Az önjavító hurkok](self-healing-loops.md) — hogyan lesz a Sonar-tételből javítási munka.
