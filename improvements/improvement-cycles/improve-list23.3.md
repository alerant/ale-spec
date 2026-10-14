# `list23.3` — Két Sonar-mező: `Sonar mode in cycle` (a fejlesztő gépe) és `Sonar mode in CI` (a PR köre) — a CI-hez a repóban csak a döntés

> **Állapot:** `Végrehajtás alatt` (2026-10-14) — validálás nélkül, a Felhasználó döntésével
> **Branch:** `improve-list23.3`
>
> **A cél** (a Felhasználó, 2026-10-14, a `03-sonar-in-ci-remote` beszélgetésből): a keret **külön mondja ki**, milyen Sonar fut a ciklusban (a fejlesztő gépén) és milyen a távoli CI-ben (a PR körében). A Felhasználó szavaival: *„két féle sonar beállítás kéne legyen: Sonar mode in cylcle: none, local, remote: remote = távoli sonar van, local = konténerben indul · Sonar mode in remote CI: none, local, remote. Részletes beállítások csak az 1.-höz tartoznak helyi env fájlokban és secret-ekben, a távolihoz nincs, az csak jelzi a skill-nek, hogy kell sonart futtatni.”* A CI paraméterei (cím, projekt-kulcs, szervezet, token) **a CI-platformon élnek** — *„inkább a github-on kéne beállítani közvetlenül”*. A tipikus céges eset: `Sonar mode in cycle: local` (gyors, token nélküli konténer) + `Sonar mode in CI: remote` (SonarCloud vagy céges SonarQube). A sorszám (`23.3`) a Felhasználó döntése. Kiinduló `main`: `64bb86f`.

## 1. A kör hatóköre

**Benne van:**

1. **Átnevezés:** a mai `Sonar mode` → **`Sonar mode in cycle`** (`none` · `local` · `remote`; az értékei és az adatai változatlanok: `.alespec-env/sonar.env`, `.alespec-secrets/`).
2. **Új mező:** **`Sonar mode in CI`** (`none` · `local` · `remote` · `undecided`) a mai `Sonar in CI` (`container` · `none`) helyén. A repóban nincs adata; `remote` mellett minden paraméter a CI környezetéből jön.
3. **Egy közös szabály** arra, melyik mező érvényes egy futásban (a futás effektív Sonar-módja); a `static-checks.py`, a `sonar-gate.py`, a `CE-PRE` és a `roadmap-close.py` egyformán ezt használja.
4. **A CI előzetes ellenőrzése** (`ci-run-review-merge.sh` `CE-PRE`) a CI-mező szerint; a hiányzó CI-változó a nevével és a GitHub-helyével áll meg, a drága ágens-futás előtt.
5. **A távoli CI-elemzés:** konténer, alap-scan és `local`-kapcsoló nélkül, állandó projekt-kulccsal, a szervezettel (Q5), a parancs a módtól függő címmel (Q1).
6. **A régi alak átvezetése:** a formátum-jelölő `3`, a `/as-project-setup frissítés` vezeti át a két mezőt; a régi mezőnevek nem olvasódnak (nincs visszafelé kompatibilitás). A meglévő projekteket (`alespec-demo`, `ale-spec-test`) a Felhasználóval vezetjük át.
7. **A projekt-beállítás** (`00`, T05) a CI-mezőt a három értékkel kérdezi; `remote` mellett kiírja a CI-platform teendőit, a tokent nem kéri el.
8. **Két rés:** a `check_reachable` 404-e és a scanner címe (2.6).
9. **A minta-pipeline-ok** `env:` blokkja (`vars.*`, `secrets.SONAR_TOKEN`).
10. **A tesztkészlet:** T0-esetek a scriptek új ágaira; a kiinduló állapotok frissítése (Q9); a T3 válaszlap és ellenőrzései.
11. **Élő próba** egy valódi PR-körrel SonarCloud ellen, az `alespec-demo`-ban (`L23.3-D18`).
12. A dokumentáció (9. szakasz) és a meta-prompt összefoglalója.

**Nincs benne:**

- saját SonarCloud-mód vagy -ág a keretben: a SonarCloud a `remote` út egy esete;
- a SonarCloud **automatikus elemzésének** kezelése a keretből — a dokumentáció egy mondatban mondja ki, hogy a CI-ből futó elemzés mellett ki kell kapcsolni (2.7);
- visszafelé kompatibilitás a régi mezőnevekkel (a Felhasználó állandó döntése: a régi projektfájlt a felhasználóval javíttatjuk, nem tűrjük);
- az Azure DevOps receptje és mintája — a dokumentáció egy mondata kivételével (`L23.3-D17`);
- a `local` és a `remote` mód viselkedése a fejlesztő gépén — változatlan, csak a mező neve más.

## 2. A mért állapot (2026-10-14, `main` `64bb86f`)

### 2.1 A mai modell: egy projekt, egy mód

- A `Sonar mode` értéke `local` · `remote` · `none` (`prompts/scripts/sonar_common.py:130–166`, `read_mode`). A `.alespec-env/sonar.env` `SONAR_MODE`-ja vagy egy azonos nevű környezeti változó **nem térhet el** a `conventions.md`-től: eltérésnél hiba (`sonar_common.py:157–159`).
- A `Sonar in CI` mező csak `local` mód mellett él: `read_ci_mode` a `container` · `none` · `undecided` értéket fogadja el, minden más `None`, mintha a mező hiányozna (`sonar_common.py:204–213`); a CLI `ci-mode` ága `None`-nál `exit 2` (`:577–590`).
- A mező a `doc_parsers.py` el-nem-döntött mezői között a `review_and_merge` szakaszhoz tartozik (`prompts/scripts/doc_parsers.py:1226–1228`, az `SDD mode` mellett); a `CE-PRE` ebből jelzi az `undecided`-et (`prompts/ci/ci-run-review-merge.sh:630–643`).
- A sablon: `Sonar mode` (`prompts/lang/hu/00-project-setup.md:354`), `Sonar in CI: n/a`, „csak `PR submission: yes` és `local` mód mellett” (`:362`); a beállító kérdése a `#sonar-ci-kerdes` horgony (`:401–402`), a skill T05 sora (`prompts/skills-hu/00-project-setup.md:109`); angolul ugyanott.
- A mezőnevek a kulcs-táblából jönnek: `f_sonar_mode` = „Sonar mode”, `f_sonar_in_ci` = „Sonar in CI” (`prompts/lang/status-keys.json:270`, `:279` HU; `:2958`, `:2967` EN).

### 2.2 Az `SDD mode` és a PR körének helye

- Az `SDD mode` (`prompts/lang/hu/00-project-setup.md:125`): `isolated` (a PR körét a fejlesztő futtatja a gépén, `/as-merge`, `test-report/pr-validate/`) · `centralized` (a CI futtatja a `.ci/ci-run-review-merge.sh`-n át; `--sdd-mode centralized --ci-agent <név>` telepítés kell; `PR submission: no` mellett elutasítva, `:147`) · `undecided`. Melyik skill fut, azt a `PR submission` dönti el, nem az `SDD mode` (`:132`).
- A Sonar-scriptek az `SDD mode`-ot **nem olvassák**: a `static-checks.py` a PR körét a `--ci` kapcsolóból vagy a `pr-validate/` alatti `--round-dir`-ből ismeri fel (`prompts/scripts/static-checks.py:273`). → Ma a `Sonar in CI` `isolated` módban is hat: a fejlesztő gépén futó `/as-merge` is a CI-mező szerint dönt.
- A CI-futás jele: a `ci-run-skill.sh` `AS_CI_RUN=1`-et állít az ágens-hívásra (`prompts/ci/ci-run-skill.sh:915`, `:927`); a `main-ahead-check.py` a CI-t ebből és a futtatók saját változóiból ismeri fel (`prompts/scripts/main-ahead-check.py:112`, `CI_ENV`).

### 2.3 A PR körének Sonar-ágai ma

- **`CE-PRE`** (`prompts/ci/ci-run-review-merge.sh:743–790`): `none` → kimarad; `local` + `--local` → `container`; `local` + `ci-mode` hiba → `✗` és a teendő (`:761–766`); `local` + `container` → `sonar_common.py ensure-local` (`:769–776`); `local` + `none` → kimarad; `remote` → `sonar_common.py check` (`:780–788`).
- **`static-checks.py`** (`:265–310`): `local` + PR-kör → `read_ci_mode`: hiány → `exit 2`, `none` → a `sonar` sorok kimaradnak (`:275–288`); `local` → `ensure_local_server` (`:291–296`); a `sonar` sorhoz `local` módban `local_scan_command` (`-Dsonar.scm.disabled=true`, `-Dsonar.projectVersion=<ciklus>`) és a ciklus első elemzése előtt alap-scan (`:316–335`, `sonar_common.py:512–520`).
- **`sonar-gate.py`** a `Sonar in CI` mezőt **nem olvassa**: a módot a `read_mode`-ból veszi, és `local` módban a `settings` `127.0.0.1:<port>` címét kérdezi (`prompts/scripts/sonar-gate.py:163–200`). → A PR körében `local` + `none` mellett a `static-checks.py` kihagyja az elemzést, a `sonar-gate.py` viszont a helyi címet keresné (következtetés, élő futásban nem mérve; a `validate-steps.md` 2/a. pontja: „ha a lista tartalmaz Sonar-elemzést, utána a kaput a `sonar-gate.py` értékeli”, `prompts/shared-hu/validate-steps.md:92`).
- **`roadmap-close.py`** `local` módban a lezárt ciklus kulcsát törli (`prompts/scripts/roadmap-close.py:6`) — a CI-ben futva is a projekt módját nézi.
- A minta-pipeline `env:` blokkjában csak a `SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}` áll (`prompts/ci/pipelines/github-pr-round.example.yml:80`, `github-pr-round-antigravity.example.yml:90`).

### 2.4 Ami már ma is segít — és a demo projekt

- A beállítások betöltési sorrendje **környezeti változó → `.alespec-secrets/` → `.alespec-env/`**, a környezeti változó nyer (`prompts/scripts/secrets_env.py:214–243`). A CI paraméterei így fájl nélkül, a workflow `env:` blokkjából is eljutnak a scriptekhez.
- A `SONAR_HOST_URL` környezeti változó felülírja a host/port/séma hármast — **minden módban**, a `local`-ban is (`sonar_common.py:179`); a `sonar-gate.py` a `--url` / `--token` alapértékét is a környezetből veszi (`sonar-gate.py:147–149`).
- A `static-checks.py` a `load_secrets()` után futtatja a parancsokat, így a scanner örökli a környezetet.
- A demo workflow-ja (`alespec-demo/.github/workflows/alespec-pr-round.yml`, a demo `main`-jén commitolva: `e2194f4`, „alespec PR round (antigravity)”, aktív, futás még nincs — mérve API-val, 2026-10-14) a job `env:`-jébe köti (`:45–48`): `SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` (`vars.*`), `SONAR_TOKEN` (`secrets.*`); a GitHubon mind be van állítva — **mérve** (2026-10-14, `gh variable list` / `gh secret list -R berkiadamalerant/alespec-demo`, a `secrets/gh-api-key` `ale-spec-demo` tokenjével, lejár 2026-11-13): Actions-változók `SONAR_HOST_URL` = `https://sonarcloud.io`, `SONAR_ORGANIZATION` = `berkiadamalerant`, `SONAR_PROJECT_KEY` = `berkiadamalerant_alespec-demo`; titkok (csak a név): `SONAR_TOKEN`, `GEMINI_API_KEY`, `ALESPEC_REPO_TOKEN`.
- A demo `conventions.md`-je (a Felhasználó kérésére, a `03` napló szerint) már az új alakban áll: `Sonar mode in cycle: none`, `Sonar mode in CI: remote`, a statikus táblában `sonar` sor nélkül. A telepített (`10c9f26`) scriptek erre `exit 2`-vel állnak meg (`sonar_common.py mode` → a `Sonar mode` mező hiányzik; `ci-mode` → nincs `Sonar in CI` mező) — a PR köre a `CE-PRE`-ben megállna, amíg a kör nem landol.
- SonarCloud (a `02` beszélgetés mérése): a `https://sonarcloud.io` a keret két próba-végpontjára válaszol (`/api/system/status` → `UP`; `/api/qualitygates/project_status` → 200), a `check_reachable` tokennel `(True, …)`.

### 2.5 Az átnevezés lábnyoma

- **A „Sonar mode” / „Sonar in CI” szöveg** (`git grep -l`): `prompts/` 16 fájl (`ci-run-review-merge.sh`, `lang/{hu,en}/00-project-setup.md`, `lang/{hu,en}/secrets-readme.md`, `status-keys.json`, `product-text-check.py`, `roadmap-close.py`, `secrets_env.py`, `sonar_common.py`, `sonar-gate.py`, `static-checks.py`, `shared-{hu,en}/validate-steps.md`, `skills-{hu,en}/00-project-setup.md`); `docs/` 6 fájl (`centralized-ci.md` 8, `conventions.md` 2, `quality-gates.md` 5 találat nyelvenként); `ale-spec-directory-structure.md` 2; `tests/` 4 követett fájl (`tests/answers/00-project-setup.{hu,en}.md`, `tests/script-calls/baseline-{en,hu}-hu.txt`).
- **A kiinduló állapotok:** a 12 lépés-állapot (`tests/states/after-00` … `after-09`, `after-qf`; nyelvenként egy bundle, 24 bundle) `conventions.md`-jében `- **Sonar mode:** none — …` és `- **Sonar in CI:** n/a` áll, `Konvenciók formátuma: 2` jelölővel (mérve: az `after-00`, `after-07`, `after-qf` hu bundle-je, `conventions.md:3`, `:232`, `:235`); a `fixture` állapotban nincs `conventions.md` (mérve), az nem érintett. A lánc a `claude` CLI-vel fut (`tests/tools/make_states.py:3–7`); a legutóbbi teljes újragenerálás (`ed1dc00`, `list-speckit-03`) naplói nyelvenként ~12 lépést, együtt kb. fél órát mutatnak (`tests/results/make-states/`, 17:31–18:03). Az `after-00` lépés T3-ellenőrzése a `sonar_common.py check conventions.md` kaput futtatja (`tests/lib/t3cases.py:152`, `:166`), és a `T0/states/<állapot>/<nyelv>` ugyanezeket az ellenőrzéseket futtatja a mai kapukon (`tests/lib/t0.py:619`). → Az átnevezés után a régi állapotok a kapukon buknak; frissíteni kell őket (Q9).
- **A formátum-jelölő** ma csak a meglétet nézi: `has_format_marker` (`prompts/scripts/doc_parsers.py:1287–1294`); a jelölő nélküli fájlt a fázis belépője állítja meg, az `/as-project-setup frissítés` vezeti át (`prompts/skills-hu/00-project-setup.md:180–189`, `docs/hu/upgrade.md:14`). A régi alak egy korábbi esete (`Sonar mode: central`) a `read_mode` → `secrets_env.legacy_exit` úton, `exit 2`-vel áll meg (`sonar_common.py:117–127`, `:150–152`), és a `product-text-check.py` `RETIRED` listáján van (`product-text-check.py:105–106`).

### 2.6 Rések

- **A scanner parancsa egy, és a címe bele van írva:** a „Statikus és biztonsági ellenőrzések” `sonar` sora helyben és a PR körében ugyanaz. A sablon `local` példája a címet beírja: `… -Dsonar.host.url=http://127.0.0.1:<SONAR_PORT>` (`prompts/lang/hu/00-project-setup.md:359–360`), a `remote`-é a tokent is (`-Dsonar.token=$SONAR_TOKEN`). → Egy `local` ciklus-módú projekt `sonar` sora a CI-ben is a `127.0.0.1`-re elemezne; egy `none` ciklus-módú projektnek (a demo) pedig ma nincs `sonar` sora, amelyet a CI futtathatna (Q1).
- **A ciklusonkénti projekt-kulcs:** mindkét módban `<projekt-kulcs>-cycle-NN` (`sonar_common.py:84`, `project_key_for`; a sablon `:356`); a `sonar-gate.py` mindig ezt kérdezi (`sonar-gate.py:189–193`), a `static-checks.py` csak `local` módban nézi a parancs `-Dsonar.projectKey`-ét (`:316–322`). SonarCloudon ez ciklusonként új projektet jelentene a meglévő `berkiadamalerant_alespec-demo` helyett (következtetés; tudásból, nem mérve: a SonarCloud scanner nem hoz létre projektet).
- **A szervezet:** a `SONAR_ORGANIZATION`-t a keret nem olvassa; a scanner (következtetés) sem — a `SONAR_SCANNER_OPTS="-Dsonar.organization=…"` (nem mérve) eljuttatja (Q5).
- **`check_reachable` 404-e:** a `/api/qualitygates/project_status` 404-ét „a projekt még nincs” üzenettel sikernek veszi (`sonar_common.py:320–323`). Egy privát SonarCloud-projekt jogosulatlan kérésre is 404-et ad, így egy elgépelt kulcs vagy rossz szervezet is zöld próbát adhat (a `02` mérése: token nélkül is átment; mérve 2026-10-14: `curl https://sonarcloud.io/api/components/show?component=berkiadamalerant_alespec-demo` token nélkül → `Project doesn't exist`, a projekt pedig létezik — a demo repó privát, `private: true`).
- **A `SONAR_HOST_URL` `local` módban is felülír** (`sonar_common.py:179`): ha a fejlesztő környezetében ez áll, a `local` ciklus-mód is oda mutat (a dokumentáció nem említi).

### 2.7 Egyéb

- A SonarCloud automatikus elemzése és a CI-ből futó scanner egyszerre nem mehet (tudásból, nem ellenőrizve); a `alespec-demo` projekten ki van kapcsolva (`02`, napló).
- A `list24` (biztonsági szkennerek a Sonar mellett, `Specifikáció alatt`) ugyanahhoz a statikus ellenőrzési táblához nyúl, a `sonar` sorhoz nem; a két kör sorrendje nem kötött, de a később beolvasztott a másik mezőneveit veszi át.

## 3. Döntések

- **`L23.3-D1` — a CI paraméterei nem kerülnek projektfájlba.** A távoli CI-szerver címe, kulcsa, szervezete és tokenje a CI-platform változóiban és titkaiban él; a `conventions.md`-be csak a `Sonar mode in CI` értéke kerül, a `.alespec-env/`-be semmi. A scriptek a meglévő betöltési sorrenddel olvasnak (2.4). (A Felhasználó, 2026-10-14.)
- **`L23.3-D2` — a `Sonar mode` neve `Sonar mode in cycle`.** Az értékei (`none` · `local` · `remote`), az adatai (`.alespec-env/sonar.env`, `.alespec-secrets/`) és a viselkedése változatlan; a `f_sonar_mode` kulcs értéke változik mindkét nyelven (a mezőnév angol literál, mint ma). A `.alespec-env/sonar.env` `SONAR_MODE`-ja ezt a mezőt tükrözi, az egyezés-ellenőrzés (`sonar_common.py:157–159`) csak ezzel vet össze. (A Felhasználó, 2026-10-14.)
- **`L23.3-D3` — új mező: `Sonar mode in CI`** (`none` · `local` · `remote` · `undecided`) a `Sonar in CI` helyén, a Sonar-szakaszban. `local` = a mai `container` (a CI a keret konténerét indítja a futtatón, futásonkénti alap-scannel); `remote` = a CI környezetéből (`SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_TOKEN`, a szervezet — Q5); `none` = a PR körében a Sonar kimarad. Kötelező, ha `SDD mode: centralized`; egyébként `n/a`. A hiánya vagy az `undecided` a PR körében emberi döntés (`exit 2`), mint ma. A mező független a ciklus-mezőtől: `Sonar mode in cycle: none` mellett is lehet `remote` (a demo így áll, 2.4). A név (lezárta: Q3) `Sonar mode in CI`: a „remote” csak érték, a mező a központi CI-é (`D4`). (A Felhasználó, 2026-10-14.)
- **`L23.3-D4` — a CI-mező csak a központi CI-futásban érvényes** (lezárta: Q4). A futás effektív Sonar-módja egy `sonar_common.py`-függvényben: ha a futás a központi CI-ben megy (`AS_CI_RUN=1`, a `--ci` kapcsoló, vagy a `CE-PRE`, amely maga a CI belépője), a `Sonar mode in CI` dönt; minden más futásban — a fejlesztő gépén futó `/as-merge` (`SDD mode: isolated`) PR-köre is — a `Sonar mode in cycle`. A mai `pr-validate/` mappanév-felismerés (`static-checks.py:273`) megszűnik. A `ci-run-review-merge.sh --local` a fejlesztő gépén fut: a ciklus-mezőt követi (a mai `--local` → `container` megfelelője).
- **`L23.3-D5` — egy szabály, négy hívó:** a `static-checks.py`, a `sonar-gate.py` (ma nem ismeri a CI-mezőt, 2.3), a `CE-PRE` és a `roadmap-close.py` (a kulcstörlés csak a keret konténerén, `local` effektív módban) ugyanazt a függvényt hívja; a CLI-ben egy alparancs adja ki a `CE-PRE`-nek (a mai `ci-mode` helyett).
- **`L23.3-D6` — a `CE-PRE` a CI-mező szerint:** `none` → kimarad; `local` → `ensure-local` (a mai `container` ága); `remote` → a távoli próba a CI környezetéből; a hiányzó változó (`SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_TOKEN`, a szervezet) a **nevével** és a helyével (GitHub: *Settings → Secrets and variables → Actions*, változó `vars.*`, titok `secrets.*`) áll meg, `exit 2`-vel, az ágens-futás előtt. A szöveg a nyelvi táblából (`ui` kulcs), mindkét nyelven.
- **`L23.3-D7` — a távoli CI-elemzés:** `remote` effektív módban a `static-checks.py` nem hívja az `ensure_local_server`-t, a `base_scan`-t és a `local_scan_command`-ot; a projekt-kulcs **állandó** (a `SONAR_PROJECT_KEY`, ciklus-utótag nélkül) a scannernél és a `sonar-gate.py`-nál is; az „új kód” a `D16` szerint (PR-elemzés); a cím és a kulcs a `D14`, a szervezet a `D15` szerint jut a scannerhez.
- **`L23.3-D8` — a `check_reachable` a távoli CI-ágon:** az állandó kulcsú projektnek már léteznie kell, ezért a 404 itt **hiba** (mérve, 2.6: a demo privát projektje névtelenül `Project doesn't exist`); az üzenet megnevezi a kulcsot, és kimondja, hogy egy privát projekt jogosulatlan kérésre is 404-et ad (a szervezetet és a token jogát is ellenőrizni kell). A ciklus-mező `remote` ágán (ciklusonkénti kulcs) a 404 marad „még nincs projekt”.
- **`L23.3-D9` — a régi alak: formátum-jelölő `3`.** A `has_format_marker` a jelölő **értékét** is nézi; a `2`-es (vagy jelölő nélküli) `conventions.md`-t a fázis belépője állítja meg (a `main-ahead-check.py` 1. lépése, a mai úton), a `/as-project-setup frissítés` vezeti át, egy táblában, egy jóváhagyással: `Sonar mode` → `Sonar mode in cycle` (az érték változatlan); `Sonar in CI: container` → `Sonar mode in CI: local`, `none` → `none`, `undecided` → `undecided`, `n/a` → `centralized` mellett `undecided` javaslat, különben `n/a`; a jelölő `3`. A `read_mode` a régi mezőnevet `exit 2`-vel, a `frissítés` paranccsal állítja meg (a `central` útján); a `product-text-check.py` `RETIRED` listájára kerül a `Sonar in CI` és a `container` érték. Nincs visszafelé kompatibilitás. (A migrációs őr: ha egy kapu által olvasott struktúra jelentése változik, a jelölő mondja meg, melyik alak áll a fájlban.)
- **`L23.3-D10` — a projekt-beállítás** (T05) a CI-mezőt kérdezi `SDD mode: centralized` mellett, a három értékkel, ajánlással (a ciklus-mező szerint); `remote` válasznál kiírja a teendőt: mely változókat és titkot kell a CI-platformon beállítani, a nevükkel, egy kimásolható `env:` blokkal; a token értékét nem kéri el. A `#sonar-ci-kerdes` horgony és a sablon `:362` sora újraírva.
- **`L23.3-D11` — a termék verziója MAJOR** (a kiadáskor): a `conventions.md` két mezőneve és a jelölő változik, a meglévő projekteknek `/as-project-setup frissítés` kell.
- **`L23.3-D12` — új T0-esetek** (`tests/lib/t0scripts.py`, token és hálózat nélkül): az effektív mód a kombinációkra (ciklus-mező × CI-mező × CI-futás); a `static-checks.py` a CI `remote` ágon nem indít konténert, nem futtat alap-scant, állandó kulcsot használ, és a hiányzó változót nevezi meg; a `sonar-gate.py` a CI `none` ágon `SKIPPED`; a régi mezőnév és a `2`-es jelölő `exit 2` a `frissítés` paranccsal; a `REQUIRED_SCRIPT_CASES` bővül, ha egy gépies lépés új ágat kap.
- **`L23.3-D13` — a záró teszt token nélküli** (T0 + T1 + T1′, 6.1); a T2/T3 nem fut, a `can-merge` `--auto` feltételét a Felhasználó oldja fel. (A Felhasználó állandó döntése a záró tesztekről, 2026-10-13.) A kiinduló állapotok gépi átírással frissülnek (`D20`).
- **`L23.3-D14` — a `sonar` sor két helyőrzővel** (lezárta: Q1): a parancs `-Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}` alakú (a token `$SONAR_TOKEN` hivatkozás marad, az értéke nem kerül a parancsba). A `static-checks.py` a futás effektív módja szerint tölti ki, a `{cycle}` mintájára: `local` → `http://127.0.0.1:<SONAR_PORT>` és `<SONAR_PROJECT_KEY>-cycle-NN`; a ciklus-mező `remote` → a `.alespec-env/` címe és `<SONAR_PROJECT_KEY>-cycle-NN`; a CI-mező `remote` → a környezet `SONAR_HOST_URL`-je és `SONAR_PROJECT_KEY`-e, utótag nélkül. Kitöltetlen helyőrző (hiányzó adat) → `exit 2` a változó nevével, a parancs nem fut. A `sonar` sor akkor is a táblában áll, ha a ciklus-mező `none` (a demo esete, 2.6): a sort csak az a futás hagyja ki, amelyben az effektív mód `none`. A sablon példái (`00-project-setup.md:359–360`) és a `frissítés` ág a helyőrzős alakra írják át a sort; a beírt cím és kulcs régi alaknak számít (a `frissítés` javasolja a cserét). A `sonar-gate.py` ugyanebből a szabályból képzi a címet és a kulcsot.
- **`L23.3-D15` — a szervezet: `SONAR_ORGANIZATION`** (lezárta: Q5): ha a változó a futás környezetében (vagy a ciklus-mező `remote` ágán a `.alespec-env/sonar.env`-ben) be van állítva, a `static-checks.py` a `sonar` sor parancsához fűzi a `-Dsonar.organization=<érték>` kapcsolót (ha a parancs még nem tartalmazza — a `local_scan_command` mintájára), és a `sonar-gate.py` is átadja (`organization`) az API-hívásoknak, ahol a szerver kéri. Üres változónál nincs kapcsoló (a helyi konténer és a céges SonarQube nem kéri). A `CE-PRE` a hiányát nem veszi hibának — a szerver mondja meg (a `check` próbája).
- **`L23.3-D16` — a távoli CI-elemzés PR-elemzés** (lezárta: Q2): a CI-mező `remote` ágán a `static-checks.py` a `sonar` sor parancsához fűzi a `-Dsonar.pullrequest.key=<AS_PR_ID> -Dsonar.pullrequest.branch=<AS_HEAD_REF> -Dsonar.pullrequest.base=<AS_BASE_REF>` kapcsolókat (ha a parancs még nem tartalmazza őket; a CI-belépő ezeket már ismeri, `prompts/ci/ci-run-review-merge.sh:86–87`), és a `sonar-gate.py` a PR Quality Gate-jét és találatait kérdezi (`pullRequest=<AS_PR_ID>`). Így az „új kód” a PR változása, a fő ág elemzése érintetlen. Hiányzó `AS_PR_ID` (a PR nem azonosítható) → `exit 2` a változó nevével. Ha a szerver a PR-elemzést elutasítja (pl. a csomagja nem engedi — privát projekten nem mérve), a scanner bukása `exit 4` (el sem induló elemzés, környezeti hiba), a napló a szerver üzenetével; a dokumentáció kimondja a feltételt. Az élő próba (`P7`) méri.
- **`L23.3-D17` — Azure DevOps: csak egy mondat** (lezárta: Q6): a `centralized-ci.md` GitHub-receptje alatt egy mondat mondja ki, hogy Azure Pipelines-on ugyanezek a nevek kellenek pipeline-változóként (`SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION`), a token titkos változóként, a job környezetébe kötve; recept, minta és élő próba nincs — az Azure-út maga 🚧 (a PR-kezelés és a beolvasztás sem kész). A scriptek platformfüggetlenek: csak a környezetet olvassák.
- **`L23.3-D18` — az élő próba az `alespec-demo`-ban** (lezárta: Q7): a workflow (`e2194f4`), a négy Sonar-változó és a token, a SonarCloud-projekt (automatikus elemzés kikapcsolva) és az új alakú `conventions.md` kész (2.4). A próba előtt, a Felhasználóval: `/as-project-setup frissítés` (a jelölő `3`, a `sonar` sor a `{sonar_url}` / `{sonar_key}` helyőrzőkkel), a workflow fejléc-kommentjének javítása (a régi `Sonar in CI: remote` név, `:12`); utána egy kis PR. A demo workflow-ja a keretet az `ale-spec` fő ágáról klónozza (`:77`), a kör viszont a beolvasztás előtt zárul: a próba idejére a klón a kör ágára mutat (`git clone --depth 1 --branch improve-list23.3 …`, a demóban, a Felhasználóval), a beolvasztás után vissza a fő ágra. A próba a CI-ágens fizetős kulcsán fut (`GEMINI_API_KEY`); a Felhasználó jelére indul. Mérendő: a SonarCloud a PR-hez rendeli az elemzést (privát projekten a PR-elemzés engedett-e), a `sonar-gate.py` a PR Quality Gate-jét olvassa, a fő ág elemzése nem változik, a `CE-PRE` Sonar-sora zöld.
- **`L23.3-D19` — a CI `remote` ága csak a környezetéből olvas** (lezárta: Q8): a `SONAR_HOST_URL`, a `SONAR_PROJECT_KEY`, a `SONAR_TOKEN` és a `SONAR_ORGANIZATION` a CI-mező `remote` ágán kizárólag a futás környezetéből jön; a `.alespec-secrets/` és a követett `.alespec-env/sonar.env` (a ciklus-mező adatai) itt nem számít — a mai betöltési sorrend (`secrets_env.py:214–243`) ezen az ágon nem esik vissza a fájlokra. Ok: ciklus `local` mellett a `sonar.env` `SONAR_HOST=127.0.0.1`-et hordoz, és egy elfelejtett CI-változó csendben oda irányítaná az elemzést; ugyanannál a távoli szervernél is a CI-platformon kell beállítani (`D1`). A hiányzó változó a `CE-PRE`-ben a nevével áll meg (`D6`), a `static-checks.py` és a `sonar-gate.py` ugyanígy (`exit 2`). T0-eset: ciklus `local` + CI `remote`, `SONAR_HOST_URL` nélkül → `exit 2` a névvel, nem `127.0.0.1`.
- **`L23.3-D20` — a kiinduló állapotok gépi átírással frissülnek** (lezárta: Q9): a 12 lépés-állapot 24 bundle-jének `conventions.md`-jében egy egyszeri script ugyanazt végzi el, amit a `/as-project-setup frissítés` (`D9`): `Sonar mode` → `Sonar mode in cycle` (az érték változatlan, `none — …`), `Sonar in CI: n/a` → `Sonar mode in CI: n/a` (a fixture `SDD mode`-ja nem `centralized`), a jelölő `3`; bundle-enként egy commit a fő ágon (`chore: conventions.md — Sonar-mezők, formátum 3`), a `<nyelv>.json` `head`-je és `branches`-e frissítve. A script a scratchpadben fut, a repóba csak az eredmény kerül; a menete és a parancsa a Naplóba. Token nélkül; a `T0/states/*` a mai kapukon méri. A `00` új kérdését (T05) token nélkül nem méri semmi — a `00` T3-esete a következő teljes futásban (a lista nem kéri). A `make_states.py` nem változik: a következő valódi újragenerálás már az új alakot írja.

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| Q1 | Hogyan kapja a `sonar` sor parancsa a futás effektív módjától függő címet (és a szervezetet)? (a) helyőrző a parancsban (`{sonar_url}`), amelyet a `static-checks.py` tölt ki; (b) külön CI-parancs a táblában; (c) a parancs a `$SONAR_HOST_URL` változót használja, a keret mindkét módban beállítja | lezárva | (a), két helyőrzővel: `{sonar_url}` és `{sonar_key}` (a Felhasználó, 2026-10-14: `ok`) → `L23.3-D14` |
| Q2 | Hogyan méri a távoli CI-elemzés az „új kódot” állandó kulcs mellett? (a) PR-elemzés (`sonar.pullrequest.key/branch/base` a CI változóiból), a `sonar-gate.py` a PR Quality Gate-jét kérdezi; (b) ág-elemzés (`sonar.branch.name`); (c) semmi külön: a fő projekt elemzése, a projekt „új kód” beállítása szerint | lezárva | (a) PR-elemzés (a Felhasználó, 2026-10-14: `ok`) → `L23.3-D16` |
| Q3 | A CI-mező végleges neve: `Sonar mode in remote CI` (a javaslat szava) vagy rövidebb (`Sonar mode in CI`)? | lezárva | `Sonar mode in CI` — a név nem ütközik az értékeivel (`remote`, `local`), és párban áll a `Sonar mode in cycle`-lel (a Felhasználó, 2026-10-14: `ok`) → `L23.3-D3` |
| Q4 | Hol érvényes a CI-mező: csak a központi CI-ben, vagy a fejlesztő gépén futó PR-körben is? | lezárva | csak a központi CI-futásban; a fejlesztő gépén (`SDD mode: isolated` `/as-merge`, `--local`) a ciklus-mező (a Felhasználó két mezős javaslata: a CI-mező a „remote CI”-é (a javaslat szava); az `SDD mode` jelzi a PR körének helyét) → `L23.3-D4` |
| Q5 | A szervezet: saját változó (`SONAR_ORGANIZATION`), amelyet a keret a scannerhez és a `sonar-gate.py`-hoz juttat, vagy a scanner saját `SONAR_SCANNER_OPTS`-a? | lezárva | `SONAR_ORGANIZATION` (a demo már így állítja be, 2.4; a Felhasználó, 2026-10-14: `ok`) → `L23.3-D15` |
| Q6 | Az Azure DevOps pipeline-változóinak receptje része-e a körnek? | lezárva | nem: az Azure-út ma 🚧 (`docs/hu/centralized-ci.md:13–14`, `:481`), minta-pipeline sincs; a dokumentáció egy mondatban kimondja a változóneveket (a Felhasználó, 2026-10-14: `ok`) → `L23.3-D17` |
| Q7 | Az élő próba helye: `alespec-demo` (Antigravity, a workflow és a SonarCloud-projekt kész, a GitHub-változók beállítva, a `conventions.md` már az új alakban) vagy `ale-spec-test`? | lezárva | `alespec-demo` (a Felhasználó, 2026-10-14: `(a)`) → `L23.3-D18`, `P7` |
| Q8 | `Sonar mode in cycle: remote` + `Sonar mode in CI: remote` (ugyanaz a szerver): a CI ilyenkor is csak a környezetéből olvas, vagy a követett `.alespec-env/sonar.env` is elég? | lezárva | (a) csak a környezetből (a Felhasználó, 2026-10-14) → `L23.3-D19` |
| Q9 | A 12 kiinduló állapot (24 bundle) frissítése: (a) a keret valódi futásával (`make_states.py`, LLM-hívás, token-költség); (b) gépi átírással (a `conventions.md` két mezője és a jelölő, egy commit minden bundle-ben); (c) csak az `after-00` valódi futással, a többi gépi átírással | lezárva | (b) gépi átírás, token nélkül (a Felhasználó, 2026-10-14: `ok`) → `L23.3-D20`, `P5` |

## 5. Végrehajtási csomagok

- **P1 — a két mező és a közös szabály** (`D2`–`D5`, `D9`): `status-keys.json` (a két mezőnév, az új `ui` kulcsok, hu + en); `sonar_common.py` (`read_mode` a ciklus-mezőből, az új CI-mező olvasója, az effektív mód, a régi alak `exit 2`-je, a CLI); `doc_parsers.py` (az `UNDECIDED_FIELDS` sora, a jelölő értéke); `secrets_env.py` (a régi-alak szövegei); `product-text-check.py` (`RETIRED`); T0-esetek.
- **P2 — a scanner és a kapu** (`D7`, `D8`, `D14`–`D16`): `static-checks.py`, `sonar-gate.py`, `check_reachable`, `roadmap-close.py`; T0-esetek.
- **P3 — a CI belépője és a minta-pipeline-ok** (`D6`): `ci-run-review-merge.sh` `CE-PRE` (és a fejléc lépés-táblája), `prompts/ci/pipelines/github-pr-round*.example.yml`; a T1 CI-esetei, ha elérik a `CE-PRE` Sonar-ágát (különben T0).
- **P4 — a projekt-beállítás és a régi alak** (`D9`, `D10`): `prompts/lang/{hu,en}/00-project-setup.md` (a sablon két sora, a jelölő `3`, `#sonar-ci-kerdes`), `prompts/skills-{hu,en}/00-project-setup.md` (T05, a `frissítés` ág átvezetése); `prompts/lang/{hu,en}/secrets-readme.md`; `prompts/shared-{hu,en}/validate-steps.md` (a mezőnév); a T3 válaszlap (`tests/answers/00-project-setup.{hu,en}.md`) és a `tests/lib/t3cases.py` jelölő-ellenőrzése (`… f_conventions_format … 2` → `3`).
- **P5 — a kiinduló állapotok** (`D20`: gépi átírás, 24 bundle) és a referencia-jegyzék (`--type smoke --level 0 --accept`, ha a telepített fa változik); a `tests/script-calls/baseline-*.txt`.
- **P6 — dokumentáció** (9. szakasz) és a meta-prompt összefoglalója.
- **P7 — élő próba** (`D18`): a `alespec-demo` átvezetése a Felhasználóval (`/as-project-setup frissítés`, a workflow-komment), a demo workflow klónja a próba idejére a kör ágára (`D18`), egy valódi PR-kör SonarCloud ellen; a futás azonosítója és a Quality Gate eredménye a Naplóba.

## 6. Elfogadási próbák

- **E1** — `Sonar mode in cycle` mellett a `sonar_common.py check` és `mode` a mai módon működik; a régi `Sonar mode:` sor `exit 2` a `/as-project-setup frissítés` paranccsal.
- **E2** — az effektív mód a kombinációkra (ciklus `none`/`local`/`remote` × CI `none`/`local`/`remote` × CI-futás igen/nem) a várt értéket adja (T0).
- **E3** — `static-checks.py` CI-futásban, CI `remote` mellett nem hív `podman` / `docker`-t, nem fut alap-scan, a parancsban a `{sonar_url}` / `{sonar_key}` helyén a környezet `SONAR_HOST_URL`-je és állandó `SONAR_PROJECT_KEY`-e áll, `SONAR_ORGANIZATION` mellett a `-Dsonar.organization` kapcsoló is; helyben ugyanaz a sor a konténer címét és a `-cycle-NN` kulcsot kapja; hiányzó változónál `exit 2` a változó nevével.
- **E4** — `sonar-gate.py` CI-futásban, CI `none` mellett `VERDICT: SKIPPED`; CI `remote` mellett a környezetből kérdez, állandó kulccsal, a PR Quality Gate-jét (`pullRequest=<AS_PR_ID>`); a `static-checks.py` parancsában a három `sonar.pullrequest.*` kapcsoló áll; hiányzó `AS_PR_ID` → `exit 2`.
- **E5** — a `CE-PRE` a hiányzó CI-változót a nevével és a GitHub-helyével jelzi, az ágens-futás előtt; `local` CI-mezőnél a mai `container` ág fut.
- **E5′** — CI-futásban, ciklus `local` + CI `remote` mellett, `SONAR_HOST_URL` nélkül a `static-checks.py`, a `sonar-gate.py` és a `CE-PRE` `exit 2`-vel áll meg a változó nevével; a `.alespec-env/sonar.env` `127.0.0.1`-e nem kerül a parancsba (`D19`).
- **E6** — a `2`-es jelölőjű `conventions.md`-n a fázis belépője megáll a `frissítés` paranccsal; a `frissítés` ág a két mezőt és a jelölőt egy jóváhagyással átvezeti.
- **E7** — a projekt-beállítás `centralized` mellett a CI-mezőt kérdezi, a tokent nem kéri, `remote`-nál a teendő-blokkot kiírja.
- **E8** — élő próba: egy valódi PR-kör a SonarCloud-ra elemez PR-elemzésként (a SonarCloud a PR-hez rendeli, a fő ág elemzése nem változik), a `sonar-gate.py` a PR Quality Gate-jét onnan olvassa; a fejlesztő gépén a validálás a ciklus-mező szerint fut.
- **E9** — `lang-parity-check.py` (alap és `--strict`), `product-text-check.py --check`, `docs-tree-check.py`, `improvement-status.py --check` zöld; a telepített `as-quick-flow` ≤ 445 sor (a quick-flow nem érintett, mérve); a régi mezőnevek söprése a `docs/`-ban és a `prompts/`-ban üres.

### 6.1 Tesztelés

A kör scripteket (`sonar_common.py`, `static-checks.py`, `sonar-gate.py`, `roadmap-close.py`, `doc_parsers.py`, `secrets_env.py`, `product-text-check.py`), a CI belépőjét, a projekt-beállítás skilljét és nyelvi blokkját, egy közös és egy nyelvi blokkot, a nyelvi táblát, a tesztkészletet és a dokumentációt érinti. **A futtató számolt hatóköre a teljes mátrix** (`--auto --dry-run`, 2026-10-14, a felvételi tervvel: 1155 eset, ~38 perc, T2/T3-mal): a `status-keys.json` minden skillbe beemelt tábla, ezért „26 skill érintett (≥ 33%) → teljes mátrix”.

**A záró teszt token nélküli** (`L23.3-D13`): `python3 tests/run-framework-test.py --type full --level 0 --level 1 --level 1p --plan improvements/improvement-cycles/improve-list23.3.md` (T0 + T1 + T1′, ~6–7 perc, LLM-hívás nélkül). Ez méri a kör érdemi részét: a scriptek új ágait a T0 új script-esetei (`D12`), a kiinduló állapotokat a `T0/states/*` a mai kapukon (a frissítésük után), a telepített fát és a `ui` kulcsokat a T0 referencia-jegyzéke és nyelvi táblája, a CI belépőjét a T1 CI-esetei. A távoli szerver valódi próbája a `P7`, a tesztkészleten kívül. Ez `dev` futás; a `can-merge` zöld `--auto` futást kér — ezt a feltételt a beolvasztáskor a Felhasználó oldja fel, a Naplóban rögzítve. Felmentett `skip` nincs. **A kiinduló állapotok mind frissítendők** (2.5): a `conventions.md` két mezőneve és a jelölő változik; az útjuk a gépi átírás (`L23.3-D20`).

```framework-test
type: auto
paths:
  - prompts/scripts/sonar_common.py
  - prompts/scripts/static-checks.py
  - prompts/scripts/sonar-gate.py
  - prompts/scripts/roadmap-close.py
  - prompts/scripts/doc_parsers.py
  - prompts/scripts/secrets_env.py
  - prompts/scripts/product-text-check.py
  - prompts/ci/ci-run-review-merge.sh
  - prompts/ci/pipelines/github-pr-round.example.yml
  - prompts/ci/pipelines/github-pr-round-antigravity.example.yml
  - prompts/lang/status-keys.json
  - prompts/lang/hu/00-project-setup.md
  - prompts/lang/en/00-project-setup.md
  - prompts/lang/hu/secrets-readme.md
  - prompts/lang/en/secrets-readme.md
  - prompts/skills-hu/00-project-setup.md
  - prompts/skills-en/00-project-setup.md
  - prompts/shared-hu/validate-steps.md
  - prompts/shared-en/validate-steps.md
  - tests/lib/t0scripts.py
  - tests/lib/t3cases.py
  - tests/answers/00-project-setup.hu.md
  - tests/answers/00-project-setup.en.md
  - tests/script-calls
  - tests/states
  - docs/hu/centralized-ci.md
  - docs/en/centralized-ci.md
  - docs/hu/conventions.md
  - docs/en/conventions.md
  - docs/hu/quality-gates.md
  - docs/en/quality-gates.md
  - docs/hu/upgrade.md
  - docs/en/upgrade.md
  - ale-spec-directory-structure.md
  - improvements/meta-improve-prompts.md
extra: []
skip_exemptions: []
refresh_states:
  - after-00
  - after-01
  - after-02
  - after-03a
  - after-03b
  - after-04
  - after-05
  - after-06
  - after-07
  - after-08
  - after-09
  - after-qf
```

## 7. Napló

- 2026-10-14 — a kör felvéve a `03-sonar-in-ci-remote` beszélgetésből (`b1e489c`); a sorszám `23.3` a Felhasználó döntése; a beszélgetés tényei a mai `main`-en (`64bb86f`) újramérve; új lelet: a `sonar-gate.py` nem ismeri a `Sonar in CI` mezőt (2.3).
- 2026-10-14 — a Felhasználó az `SDD mode` értékeit kérdezte (2.2), majd irányt váltott: két szimmetrikus mező, átnevezéssel (a `03` beszélgetés frissített változata szerint). A lista az új irányra átírva; a Q4 lezárva; új kérdések: Q8 (ugyanaz a távoli szerver), Q9 (a kiinduló állapotok); új mérés: az átnevezés lábnyoma és a kiinduló állapotok (2.5), a demo új alakú `conventions.md`-je (2.4).
- 2026-10-14 — a kérdések lezárva, egyesével: Q1 (a) helyőrzők → `D14`; Q5 `SONAR_ORGANIZATION` → `D15`; Q2 PR-elemzés → `D16`; Q3 `Sonar mode in CI` → `D3`; Q6 Azure csak egy mondat → `D17`; Q7 `alespec-demo` → `D18` (a próba idejére a demo klónja a kör ágára); Q8 a CI `remote` ága csak a környezetből → `D19`; Q9 gépi átírás → `D20`. Mérés közben: a demo SonarCloud-projektje privát, névtelenül `Project doesn't exist` (2.6); a `fixture` állapotban nincs `conventions.md` (12 állapot, 24 bundle).
- 2026-10-14 — **a validálás kimaradt** a Felhasználó döntésével („nincs idő validálásra, indítsd a fejlesztést”): `improvement-validator` nem futott, `-validation.md` nincs; a státusz `Végrehajtásra kész`. A végrehajtás ezért a mérésekre (2.) a csomagok elején újra rámér, és ha egy döntés a mai kóddal nem egyezik, megáll és kérdez.
- 2026-10-14 — a Felhasználó jelezte, hogy a demo repó Actions-változói és -titkai be vannak állítva; API-val mérve (2.4): a négy név (`SONAR_HOST_URL`, `SONAR_ORGANIZATION`, `SONAR_PROJECT_KEY`, `SONAR_TOKEN`) megvan. Utána a workflow is: commitolva, a négy változót a job `env:`-jébe köti, a keretet a `ale-spec` fő ágáról telepíti (`install.sh … --sdd-mode centralized --ci-agent antigravity`, `:77–79`) — a kör tehát a beolvasztás után ér el a demóba.
- 2026-10-14 — **P1 kész:** a két mezőnév a nyelvi táblában (`f_sonar_mode` = `Sonar mode in cycle`, `f_sonar_in_ci` = `Sonar mode in CI`, hu + en); a `sonar_common.py` közös szabálya: `read_ci_mode` (`none` · `local` · `remote` · `undecided` · `n/a`), `ci_scope` + `effective_mode` (a futás effektív módja), `ci_settings` / `missing_ci_settings` / `ci_missing_message` (a CI `remote` ágának adatai csak a környezetből), a régi mezőnév `exit 2` a `frissítés`-sel, a CLI `ci-mode` helyett `effective-mode [--ci]`, a `check` a CI-mezőt is nézi (`centralized` mellett kötelező); a `secrets_env.py` a fájlból betöltött neveket az `AS_ENV_FROM_FILES`-ba írja, az `env_only()` ezeket kihagyja; a jelölő `3` (`doc_parsers.CONVENTIONS_FORMAT`, a `main-ahead-check.py` innen veszi; a `has_format_marker` az értéket is nézi); `UNDECIDED_FIELDS` → `Sonar mode in CI`; `RETIRED` + `Sonar in CI`, `container`. **Eltérés a listától, végrehajtva:** (1) a lista a CI-futás jeleként az `AS_CI_RUN`-t nevezi, de a `ci-run-skill.sh` a `--local` körben is beállítja (`ci-run-skill.sh:915`, `:927`) — ezért a CI-belépő egy kifejezett `AS_SONAR_SCOPE` (`ci` · `cycle`) változót ad (a P3-ban), és az elsőbbséget élvez; (2) a `D19` „csak a környezetből” szabálya azért kellett a betöltők nyomával (`AS_ENV_FROM_FILES`), mert a `load_secrets()` (és a CI-belépő shell-betöltője) a `.alespec-env/` értékeit is a környezetbe exportálja; (3) a lista a jelölő értékét a `has_format_marker`-be teszi, de a belépő formátum-kapuja (`main-ahead-check.py`) már ma is értéket hasonlít (`CONVENTIONS_FORMAT = 2`) — a konstans a `doc_parsers`-be költözött, `3`-mal. Az angol `--help` szövegek (`sqc_doc`, `rcl_doc`) is a két mezőt írják. **Próbák:** új T0-esetek (`main-ahead-check/old-format-2`, `sonar-common/old-field-names`, `sonar-common/effective-mode` — 3 × 3 mód × 4 futás-fajta + `--ci` + `undecided` / `n/a` / hiányzó mező —, `sonar-common/check-ci-field`), zöldek; a T0 többi esete zöld, kivéve a telepített fa referencia-jegyzékét (144 eset, a változott scriptek — a lista szerint a P5 fogadja el); a `T0/states/*` zöld, mert a kiinduló állapotok a saját, régi telepített scriptjeikkel futnak (a P5 frissíti őket). `lang-parity-check.py` (alap + `--strict`), `product-text-check.py --check`, `docs-tree-check.py` zöld.
- 2026-10-14 — **P2 kész:** a `sonar_common.py` `run_target` (a futás célja az effektív mód szerint: `local` → `127.0.0.1:<SONAR_PORT>` + `-cycle-NN`; ciklus `remote` → `.alespec-env/` + `-cycle-NN` + `SONAR_ORGANIZATION`; CI `remote` → csak a környezet, állandó kulcs, PR-adatok) és `scan_command` (a `{sonar_url}` / `{sonar_key}` kitöltése, `-Dsonar.organization`, a három `sonar.pullrequest.*` kapcsoló, ha a parancs nem tartalmazza); a `check_reachable` `strict` ága (a CI `remote` ágán a 404 hiba, a kulcs nevével és a privát projekt figyelmeztetésével); a `reachable` CLI az effektív mód szerint; a `delete_cycle_key` (és így a `roadmap-close.py`) csak effektív `local` módban. A `static-checks.py` a `pr-validate/` mappanév helyett a `ci_scope`-ot nézi, a CI `remote` ágán nem indít konténert és alap-scant, a hiányzó CI-változót és PR-változót a nevével `exit 2`-vel jelzi. **Kiegészítés a listához (a `D14`/`D19` következménye, végrehajtva):** a CI `remote` ágán a `sonar` sor beírt címe vagy kulcsa (`-Dsonar.host.url=…` helyőrző nélkül) `exit 2` a `frissítés` paranccsal — különben a régi alakú sor csendben a `127.0.0.1`-re elemezne; a PR-elemzéshez a `D16` csak az `AS_PR_ID`-t nevezi, a script mindhármat (`AS_PR_ID`, `AS_HEAD_REF`, `AS_BASE_REF`) kéri, mert a SonarCloud PR-elemzése mindhármat igényli. A `sonar-gate.py` az effektív mód szerint dönt (`--ci` kapcsoló is), a `--url`/`--project-key`/`--token` alapértéke többé nem a környezet (a CI `remote` ágán a fájlból jött érték nem számíthat), a CI `remote` ágán `pullRequest=<AS_PR_ID>` a Quality Gate- és a találat-kérésben, `organization` a találatoknál; a `SKIPPED` sor a döntő mező nevét írja. **Próbák:** új T0-esetek egy helyi ál-Sonar szerverrel és ál-`podman`/`docker`-rel: `static-checks/ci-remote` (E3, E5′: nincs konténer, alap-scan, `127.0.0.1`, `-cycle-`; a négy hiányzó változó és a fájlban álló kulcs `exit 2`; a beírt cím `exit 2`), `static-checks/sonar-targets` (a helyőrzők `local` / ciklus `remote` / CI `none`), `sonar-gate/ci-modes` (E4: `SKIPPED`; a PR Quality Gate-je állandó kulccsal, `pullRequest=7`, `organization=acme`; `exit 2`), `sonar-common/reachable-strict-404` — zöldek; a T0 többi része zöld a referencia-jegyzéken kívül (P5). Mellékes lelet: a bukott T0-esetek megtartják a munkamappájukat (`/tmp/alespec-ft-*`, futásonként ~5 GB a 144 jegyzék-eltérésnél) — a lemezkvóta egyszer betelt; a saját futásaim mappáit törlöm.

## 8. Végrehajtási utasítás

A csomagok sorrendje `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7`; csomagonként egy commit (`feat|docs: improve-list23.3 Pk — …`), a hozzá tartozó dokumentáció-sorokkal és T0-esetekkel együtt. A `P1`–`P4` után a kiinduló állapotok és a T3-ellenőrzések addig buknak, amíg a `P5` el nem készül — a `P5` előtt nincs záró teszt. Minden commit előtt a kötelező ellenőrzések (`framework-development.md` 1.). A `P7` élő próbája a Felhasználó jelére indul (a demo projekt átvezetése a Felhasználóval, valódi PR, valódi SonarCloud-token a CI-platformon); ha a token vagy a workflow hiányzik, a végrehajtás itt megáll, és megnevezi a hiányt. A kör végén a token nélküli záró teszt (6.1); piros futással a kör nem zárható le.

## 9. Dokumentáció

Mérve (2026-10-14): `git grep -c 'Sonar mode\|Sonar in CI'` és `grep -c -i sonar` a `docs/hu`, `docs/en` fában, a nyitólapokon, az `ale-spec-directory-structure.md`-ben, a `framework-development.md`-ben és a meta-promptban.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/centralized-ci.md` | a kész-tábla Sonar-sora (`:12`); a CI-változók táblája (`SONAR_TOKEN`, `:338`); „A Sonar üzemmódja kimondott mező” bekezdés (`:346`) — 8 találat | a két mező; a CI-mező három értéke; új alszakasz: a GitHub-recept (`vars.*` + `secrets.SONAR_TOKEN` a workflow `env:` blokkjában, a változók nevei, a hiányzó változó üzenete), a SonarCloud automatikus elemzésének kikapcsolása egy mondatban | `D1`, `D3`–`D7`, `D14`–`D17` |
| `docs/{hu,en}/conventions.md` | a Sonar-szekció leírása (`:18`); az `undecided` bekezdés (`:31`, a `Sonar in CI` a felsorolásban) | a két mezőnév, a CI-mező értékei, hogy a paraméterei nem a repóban élnek; a jelölő `3` | `D2`, `D3`, `D9` |
| `docs/{hu,en}/quality-gates.md` | „A PR köre `local` Sonar mellett” (`:29`) és a Sonar-mód említései (5 találat) | a két mező; a PR-kör effektív módja; a `sonar-gate.py` is a CI-mező szerint dönt | `D4`, `D5` |
| `docs/{hu,en}/upgrade.md` | „Mit szeretnél?” tábla, a `frissítés` sor (`:14`) | a jelölő `3`: a két Sonar-mező átvezetése a megszűnt mezők között | `D9`, `D11` |
| `ale-spec-directory-structure.md` | a `static-checks.py` (`:156`), `sonar_common.py` (`:167`), `sonar-gate.py` (`:169`) sora; a `.alespec-env/` sora (`:293`) — 2 találat | a mezőnevek; az effektív mód; a `sonar-gate.py` a CI-mezőt is olvassa | `D2`–`D5` |
| `README.md`, `README-HU.md` | a folyamatábra Sonar-csomópontjai (`:120`, `:135`) | nem érintett — a „távoli” és a „lokális” Sonar mezőnév nélkül szerepel, mérve | — |
| `docs/{hu,en}/full-flow.md`, `self-healing-loops.md`, `process-diagram.md`, `skills-and-agents.md`, `cycle-artifacts.md`, `alespec-sdlc.md`, `installation.md`, `model-selection.md`, `troubleshooting.md`, `README.md` | Sonar-említések (a validálás lépése, a `QG1`, a `.alespec-env/`) | nem érintett — egyik sem nevezi a két mezőt (`git grep` 0 találat), mérve | — |
| `improvements/framework-development.md` | — | nem érintett (Sonar-említés nincs), mérve | — |
| `improvements/meta-improve-prompts.md` | a `sonar_common.py`, `sonar-gate.py`, `static-checks.py`, `ci/ci-run-review-merge.sh`, `secrets_env.py` sora; a `00-project-setup` sora; „A promptok aktuális állapota” | `list23.3` bejegyzés a soraikban és egy összefoglaló bekezdés | mind |
