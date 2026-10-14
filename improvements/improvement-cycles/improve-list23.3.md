# `list23.3` — Távoli Sonar a PR körében: helyben a keret konténere, a CI-ben egy távoli szerver (pl. SonarCloud)

> **Állapot:** `Specifikáció alatt` (2026-10-14) — tervezet, hét nyitott kérdéssel
> **Branch:** `improve-list23.3`
>
> **A cél** (a Felhasználó, 2026-10-14, a `03-sonar-in-ci-remote` beszélgetésből): a keret **legalább a tényt** kezelje: a projekt `conventions.md`-je mondja ki, hogy a PR körében (a központi CI-ben) **egy távoli Sonar** fut, miközben a fejlesztő gépén a keret saját konténere (`Sonar mode: local`). A CI paraméterei (cím, projekt-kulcs, szervezet, token) **a CI-platformon élnek** — *„inkább a github-on kéne beállítani közvetlenül”* —, a repóba legfeljebb a döntés ténye kerül. A minimum: a döntés egy mezőben, a CI előzetes ellenőrzése ezt érti és a megfelelő környezeti változókat keresi, a beállító skill rákérdez, a dokumentáció leírja a GitHub-oldali beállítást. A sorszám (`23.3`) a Felhasználó döntése. Kiinduló `main`: `64bb86f`.

## 1. A kör hatóköre

**Benne van:**

1. **Új érték a `Sonar in CI` mezőben** a `container` · `none` mellé: a PR körében egy távoli szerver elemez, a paraméterei a CI környezeti változóiból (a név és az érték a Q3 szerint).
2. **A CI előzetes ellenőrzése** (`ci-run-review-merge.sh` `CE-PRE`): `local` mód + az új érték → a távoli szerver próbája a CI változóiból; a hiányzó változó a nevével és a helyével (GitHub: *Settings → Secrets and variables → Actions*) áll meg, a drága ágens-futás előtt.
3. **A validálás a PR körében a távoli szerverre elemez:** a `static-checks.py` nem indít konténert, nem futtat alap-scant, nem fűzi a `local` kapcsolóit a parancshoz; a `sonar-gate.py` a CI változóiból kérdez (a Q1, Q2 szerint).
4. **A projekt-beállítás** (`00`, T05) a harmadik lehetőséget is kínálja, és kimondja: a paraméterek a CI-platformon élnek, a repóba csak a döntés kerül; a token értékét nem kéri el.
5. **Két mért rés** a Sonar-rétegben, amely ezt az utat érinti (2.4, 2.5).
6. **A minta-pipeline-ok** (`prompts/ci/pipelines/github-pr-round*.example.yml`) `env:` blokkja a távoli Sonar változóival (`vars.*`, `secrets.SONAR_TOKEN`).
7. **Élő próba** egy valódi PR-körrel SonarCloud ellen (Q7).
8. A dokumentáció (9. szakasz) és a meta-prompt összefoglalója.

**Nincs benne:**

- `Sonar mode: remote` mellett egy **eltérő** CI-szerver (helyben is távoli, a CI-ben egy másik távoli) — nincs rá igény, a `remote` mód ma is a CI-ben is fut;
- saját SonarCloud-mód vagy -ág a keretben: a SonarCloud a `remote` út egy esete (a szervezet a Q5 szerint);
- a SonarCloud **automatikus elemzésének** kezelése a keretből — a dokumentáció egy mondatban említi, hogy a CI-ből futó elemzés mellett ki kell kapcsolni (2.6);
- az Azure DevOps pipeline-változóinak receptje (Q6 szerint);
- a `Sonar mode` mező értékei és a `local` / `remote` mód viselkedése a fejlesztő gépén — változatlan.

## 2. A mért állapot (2026-10-14, `main` `64bb86f`)

### 2.1 A mai modell: egy projekt, egy mód

- A `Sonar mode` értéke `local` · `remote` · `none` (`prompts/scripts/sonar_common.py:130–166`, `read_mode`). A `.alespec-env/sonar.env` `SONAR_MODE`-ja vagy egy azonos nevű környezeti változó **nem térhet el** a `conventions.md`-től: eltérésnél hiba (`sonar_common.py:157–159`). → A CI-ben tehát a `SONAR_MODE=remote` beállítás ma megállítja a kört; a távoli CI-elemzés nem a mód átírásával oldható meg.
- A `Sonar in CI` mező csak `local` mód mellett él: `read_ci_mode` a `container` · `none` · `undecided` értéket fogadja el, minden más `None`, mintha a mező hiányozna (`sonar_common.py:204–213`); a CLI `ci-mode` ága `None`-nál `exit 2` (`:577–590`).
- A mező a `doc_parsers.py` el-nem-döntött mezői között a `review_and_merge` szakaszhoz tartozik (`prompts/scripts/doc_parsers.py:1228`); a `CE-PRE` ebből a szakaszból jelzi az `undecided`-et (`prompts/ci/ci-run-review-merge.sh:630–643`).
- A sablon: `Sonar in CI: n/a`, „csak `PR submission: yes` és `local` mód mellett” (`prompts/lang/hu/00-project-setup.md:362`, angolul ugyanott); a beállító kérdése a `#sonar-ci-kerdes` horgony (`prompts/lang/hu/00-project-setup.md:401–402`), a skill T05 sora (`prompts/skills-hu/00-project-setup.md:109`); a T3 válaszlapja `T05 Sonar in CI: n/a` (`tests/answers/00-project-setup.hu.md:13`).

### 2.2 A PR körének Sonar-ágai ma

- **`CE-PRE`** (`prompts/ci/ci-run-review-merge.sh:743–790`): `none` → kimarad; `local` + `--local` → `container`; `local` + `ci-mode` hiba → `✗` és a teendő (`container` vagy `none`, `:761–766`); `local` + `container` → `sonar_common.py ensure-local` (`:769–776`); `local` + `none` → kimarad; `remote` → `sonar_common.py check` (`:780–788`).
- **`static-checks.py`** (`prompts/scripts/static-checks.py:265–310`): a PR körét a `--ci` kapcsoló vagy a `pr-validate/` alatti `--round-dir` jelzi (`:273`); `local` + PR-kör → `read_ci_mode`: hiány → `exit 2`, `none` → a `sonar` sorok kimaradnak (`:275–288`); `local` → `ensure_local_server` (`:291–296`); a `sonar` sorhoz `local` módban `local_scan_command` (`-Dsonar.scm.disabled=true`, `-Dsonar.projectVersion=<ciklus>`) és a ciklus első elemzése előtt alap-scan (`:316–335`, `sonar_common.py:512–520`).
- **`sonar-gate.py`** a `Sonar in CI` mezőt **nem olvassa**: a módot a `read_mode`-ból veszi, és `local` módban a `settings` `127.0.0.1:<port>` címét kérdezi (`prompts/scripts/sonar-gate.py:163–200`). → A PR körében `local` + `none` mellett a `static-checks.py` kihagyja az elemzést, a `sonar-gate.py` viszont a helyi címet keresné (következtetés, élő futásban nem mérve); a `validate-steps.md` 2/a. pontja csak annyit mond: „ha a lista tartalmaz Sonar-elemzést, utána a kaput a `sonar-gate.py` értékeli” (`prompts/shared-hu/validate-steps.md:92`).
- A minta-pipeline `env:` blokkjában csak a `SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}` áll (`prompts/ci/pipelines/github-pr-round.example.yml:80`, `github-pr-round-antigravity.example.yml:90`).

### 2.3 Ami már ma is segít

- A beállítások betöltési sorrendje **környezeti változó → `.alespec-secrets/` → `.alespec-env/`**, a környezeti változó nyer (`prompts/scripts/secrets_env.py:214–243`). A CI paraméterei így fájl nélkül, a workflow `env:` blokkjából is eljutnak a scriptekhez.
- A `SONAR_HOST_URL` környezeti változó felülírja a host/port/séma hármast — **minden módban**, a `local`-ban is (`sonar_common.py:179`); a `sonar-gate.py` a `--url` alapértékét is ebből veszi (`sonar-gate.py:147–149`).
- A `static-checks.py` a `load_secrets()` után futtatja a parancsokat, így a scanner örökli a környezetet.
- SonarCloud (a `02-demo-merge-action` beszélgetés mérése, 2026-10-14): a `https://sonarcloud.io` a keret két próba-végpontjára válaszol (`/api/system/status` → `UP`; `/api/qualitygates/project_status` → 200), a `check_reachable` tokennel `(True, …)`.

### 2.4 Rés: a scanner parancsa egy, és a címe bele van írva

A „Statikus és biztonsági ellenőrzések” táblájában a `sonar` sor **egy** parancs — helyben és a PR körében ugyanaz fut (`static-checks.py` docstring, `:18`). A sablon `local` példája a címet **beírja** a parancsba: `… -Dsonar.host.url=http://127.0.0.1:<SONAR_PORT>` (`prompts/lang/hu/00-project-setup.md:359–360`), a `remote`-é a tokent is (`-Dsonar.token=$SONAR_TOKEN`). → Egy `local` projekt `sonar` sora a CI-ben is a `127.0.0.1`-re elemezne; a távoli CI-elemzéshez a parancsnak a címet (és a szervezetet) a módtól függően kell kapnia (Q1).

### 2.5 Rés: a ciklusonkénti projekt-kulcs távoli szerveren

A projekt-kulcs **mindkét módban** ciklusonként külön: `<projekt-kulcs>-cycle-NN` (`sonar_common.py:84`, `project_key_for`; a sablon `:356`). `local` módban a keret konténere a névtelen felhasználónak `provisioning` jogot ad, ezért az első elemzés létrehozza a projektet; `remote` módban ez a szerver beállításán múlik. A SonarCloud-on a projekt a szervezethez kötött, és tudásból (nem mérve) a scanner nem hoz létre új projektet; a `02` beszélgetésben mért demo-projekt (`berkiadamalerant_alespec-demo`) egyetlen kulcs, ciklus-utótag nélkül. → A ciklusonkénti kulcs a SonarCloud-on vagy előzetes létrehozást, vagy más kulcs-szabályt kér (Q2).

### 2.6 Egyéb leletek

- **`check_reachable` 404-e:** a `/api/qualitygates/project_status` 404-ét „a projekt még nincs” üzenettel sikernek veszi (`sonar_common.py:320–323`). Egy privát SonarCloud-projekt jogosulatlan kérésre is 404-et ad, így egy elgépelt kulcs vagy rossz szervezet is zöld próbát adhat (a `02` beszélgetés mérése: token nélkül is átment). `remote` módban a `missing_settings` a tokent már ma is kötelezőnek veszi (`sonar_common.py:195–196`), tehát a token nélküli eset ott nem fordul elő; az új CI-ágon a próba ugyanígy tokennel fut.
- **A `SONAR_HOST_URL` `local` módban is felülír** (`sonar_common.py:179`): ha a CI vagy a fejlesztő környezetében ez a változó áll, a `local` mód is oda mutat. Az új ágon ez a szándékolt viselkedés lesz; a helyi futásnál mellékhatás (a dokumentáció nem említi).
- **A SonarCloud automatikus elemzése** és a CI-ből futó scanner egyszerre nem mehet (tudásból, nem ellenőrizve); a `alespec-demo` projekten ma ki van kapcsolva (`02`, napló).
- **A `list24`** (biztonsági szkennerek a Sonar mellett, `Specifikáció alatt`) ugyanahhoz a statikus ellenőrzési táblához nyúl, de a `sonar` sorhoz nem; a két kör sorrendje nem kötött.

## 3. Döntések

- **`L23.3-D1` — a CI paraméterei nem kerülnek projektfájlba.** A távoli CI-szerver címe, kulcsa, szervezete és tokenje a CI-platform változóiban és titkaiban él; a `conventions.md`-be csak a döntés ténye (a `Sonar in CI` mező értéke), a `.alespec-env/`-be semmi. (A Felhasználó döntése, 2026-10-14, a `03` beszélgetésben.) A scriptek a meglévő betöltési sorrenddel olvasnak (2.3) — új betöltő nem kell.
- **`L23.3-D2` — a `Sonar mode` nem változik.** A projekt módja helyben `local` marad; a CI-ben sem írjuk át (a `SONAR_MODE` eltérése ma is hiba, 2.1). Az új út a `Sonar in CI` mező harmadik értéke.
- **`L23.3-D3` — a `sonar-gate.py` is olvassa a `Sonar in CI` mezőt** a PR körében, ugyanazzal a felismeréssel, mint a `static-checks.py` (`--ci` vagy `pr-validate/`): `none` → `VERDICT: SKIPPED`, az új érték → a CI változóiból kérdez, `container` → a mai `local` út. Mérve (2.2): ma csak a `static-checks.py` ismeri a mezőt; a közös döntés egy `sonar_common.py`-függvénybe kerül (a PR-kör effektív módja), amelyet mindkét script és a `CE-PRE` hív — egy szabály, egy hely.
- **`L23.3-D4` — a hiányzó CI-változó a nevével és a helyével áll meg**, a `CE-PRE`-ben, az ágens-futás előtt (`exit 2`-es emberi döntés, mint a mai `ci-mode` hiánya); a szöveg a nyelvi táblából (`ui` kulcs), mindkét nyelven, és megnevezi a GitHub-helyet (*Settings → Secrets and variables → Actions*; változó: `vars.*`, titok: `secrets.*`).
- **`L23.3-D5` — az új ágon nincs konténer, alap-scan és `local`-kapcsoló:** a `static-checks.py` a `sonar` sorhoz nem hívja az `ensure_local_server`-t, a `base_scan`-t és a `local_scan_command`-ot; a távoli szerver „új kód” fogalmát a szerver adja (a Q2 kulcs-szabálya szerint).
- **`L23.3-D6` — a `check_reachable` 404-e a távoli ágon nem siker**, ha a kulcs-szabály (Q2) szerint a projektnek már léteznie kell; ha a szabály szerint az első elemzés hozza létre, a 404 marad „még nincs projekt”, de az üzenet kimondja, hogy egy privát projekt jogosulatlan kérésre is 404-et ad, és a szervezetet / kulcsot is ellenőrizni kell. (A pontos alak a Q2 válaszán múlik.)
- **`L23.3-D7` — a projekt-beállítás a tokent nem kéri el**, és a harmadik válasznál kiírja a teendőt: mely változókat és titkot kell a CI-platformon beállítani (a nevükkel), egy kimásolható `env:` blokkal.
- **`L23.3-D8` — új T0-esetek a scriptek ágaira** (`tests/lib/t0scripts.py`): a `sonar_common.py ci-mode` az új értékkel; a PR-kör effektív módja (`D3`) a négy kombinációra; a `static-checks.py` az új ágon nem indít konténert, és a hiányzó változót nevezi meg; a `sonar-gate.py` `none`-nál `SKIPPED`. Token és hálózat nélkül (a távoli próba egy helyi csonk-szerverrel vagy a hiányzó-változó ágon).
- **`L23.3-D9` — a záró teszt token nélküli** (T0 + T1 + T1′): a futtató a `status-keys.json` miatt a teljes mátrixot számolja, de a kör változását a token nélküli rétegek mérik (6.1); a T2/T3 nem fut, a `can-merge` `--auto` feltételét a Felhasználó oldja fel. (A Felhasználó állandó döntése a záró tesztekről, 2026-10-13.)

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| Q1 | Hogyan kapja a `sonar` sor parancsa a módtól függő címet (és a szervezetet)? (a) helyőrző a parancsban (`{sonar_url}`), amelyet a `static-checks.py` tölt ki; (b) külön CI-parancs a táblában; (c) a parancs a `$SONAR_HOST_URL` változót használja, a keret mindkét módban beállítja | nyitva | |
| Q2 | Milyen projekt-kulcs a PR körének távoli elemzésében? (a) a mai `<kulcs>-cycle-NN` (a szervernek engednie kell a létrehozást); (b) egy rögzített kulcs, a PR-elemzéssel (`sonar.pullrequest.*`); (c) a keret API-val létrehozza a ciklus kulcsát | nyitva | |
| Q3 | Mi legyen az új érték neve: `remote`, `server`, vagy más (a `Sonar mode: remote`-tal való keveredés miatt)? | nyitva | |
| Q4 | Hol érvényes az új érték: csak a központi CI-ben (`AS_CI_RUN` / `--ci`), vagy minden PR-körben, a fejlesztő gépén futó `09b`-ben is (`pr-validate/`)? | nyitva | |
| Q5 | A szervezet: saját változó (`SONAR_ORGANIZATION`), vagy a scanner saját `SONAR_SCANNER_OPTS`-a? | nyitva | |
| Q6 | Az Azure DevOps pipeline-változóinak receptje része-e a körnek? | nyitva | |
| Q7 | Az élő próba helye: `ale-spec-test` (Antigravity, van workflow) vagy `alespec-demo` (Cursor, nincs workflow; ott van a SonarCloud-projekt)? | nyitva | |

## 5. Végrehajtási csomagok

*(Vázlat — a kérdések lezárása után pontosítva.)*

- **P1 — a mező és a közös szabály** (`D2`, `D3`, Q3, Q4): `sonar_common.py` `read_ci_mode` az új értékkel, a PR-kör effektív módja egy függvényben, a `ci-mode` CLI; a `status-keys.json` új `ui` kulcsai (hu, en); T0-esetek (`D8`).
- **P2 — a scanner és a kapu** (`D5`, `D6`, Q1, Q2, Q5): `static-checks.py` (az új ág, a parancs címe), `sonar-gate.py` (`D3`), `check_reachable`; T0-esetek.
- **P3 — a CI belépője és a minta-pipeline-ok** (`D4`): `ci-run-review-merge.sh` `CE-PRE` új ága, a fejléc lépés-táblája; `prompts/ci/pipelines/github-pr-round*.example.yml` `env:` blokkja; T1-eset a `CE-PRE` hiányzó-változó ágára, ha a T1 CI-esetei elérik (különben T0).
- **P4 — a projekt-beállítás** (`D7`): `prompts/lang/{hu,en}/00-project-setup.md` (`Sonar in CI` sor, `#sonar-ci-kerdes`, a teendő-blokk), `prompts/skills-{hu,en}/00-project-setup.md` (T05); a T3 válaszlap, ha a T05 kérdése változik.
- **P5 — dokumentáció** (9. szakasz) és a meta-prompt összefoglalója.
- **P6 — élő próba** (Q7): egy valódi PR-kör SonarCloud ellen; a futás azonosítója és a Quality Gate eredménye a Naplóba.

## 6. Elfogadási próbák

*(Vázlat — a kérdések lezárása után pontosítva.)*

- **E1** — `sonar_common.py ci-mode` az új értékre `exit 0`-val kiírja; ismeretlen értékre `exit 2` a három érvényes értékkel.
- **E2** — a PR-kör effektív módja a négy kombinációra (`local` + `container` / `none` / új érték; `remote`) a várt értéket adja (T0).
- **E3** — `static-checks.py --ci` `local` + új érték mellett nem hív `podman` / `docker`-t, nem fut alap-scan, és a parancsban a távoli cím áll; hiányzó változónál `exit 2` a változó nevével.
- **E4** — `sonar-gate.py` a PR körében `local` + `none` mellett `VERDICT: SKIPPED`; az új értéknél a CI változóiból kérdez.
- **E5** — a `CE-PRE` a hiányzó CI-változót a nevével és a GitHub-helyével jelzi, az ágens-futás előtt.
- **E6** — a projekt-beállítás a harmadik választ felkínálja, a tokent nem kéri, a teendő-blokkot kiírja.
- **E7** — élő próba: egy valódi PR-kör a SonarCloud-ra elemez, a `sonar-gate.py` a Quality Gate-et onnan olvassa, a fejlesztő gépén a validálás közben a keret konténere fut.
- **E8** — `lang-parity-check.py` (alap és `--strict`), `product-text-check.py --check`, `docs-tree-check.py`, `improvement-status.py --check` zöld; a telepített `as-quick-flow` ≤ 445 sor (nem érintett, mérve).

### 6.1 Tesztelés

*(A `framework-test` blokk a felvételkori becslés; a kérdések lezárása után pontosítva.)*

A kör scripteket (`sonar_common.py`, `static-checks.py`, `sonar-gate.py`), a CI belépőjét (`ci-run-review-merge.sh`), a projekt-beállítás skilljét és nyelvi blokkját, a nyelvi táblát és a dokumentációt érinti. **A futtató számolt hatóköre a teljes mátrix** (`--auto --dry-run`, 2026-10-14: 1155 eset, ~38 perc, T2/T3-mal): a `status-keys.json` minden skillbe beemelt tábla, ezért „26 skill érintett (≥ 33%) → teljes mátrix”; a terv `paths:` mezője a `T0; T1; T1′` hatókört adná, a bővebb fut.

**A záró teszt token nélküli** (`L23.3-D9`): `python3 tests/run-framework-test.py --type full --level 0 --level 1 --level 1p --plan improvements/improvement-cycles/improve-list23.3.md` (T0 + T1 + T1′, ~6–7 perc, LLM-hívás nélkül). Ez bizonyítja a kör érdemi részét: a scriptek új ágait a T0 új script-esetei (`D8`), a telepített fát és a `ui` kulcsokat a T0 referencia-jegyzéke és nyelvi táblája, a CI belépőjét a T1 CI-esetei. A `status-keys.json` új kulcsai a skillek szövegét nem változtatják (csak a scriptek kimenetét), ezért a T2/T3 a kör változására nem mond újat. A távoli szerver valódi próbája a `P6` (Q7), a tesztkészleten kívül. Ez `dev` futás; a `can-merge` zöld `--auto` futást kér — ezt a feltételt a beolvasztáskor a Felhasználó oldja fel, a Naplóban rögzítve. Felmentett `skip` nincs; kiinduló állapot nem változik (a `conventions.md` szerkezete nem változik, csak egy mező új értéket vehet fel).

```framework-test
type: auto
paths:
  - prompts/scripts/sonar_common.py
  - prompts/scripts/static-checks.py
  - prompts/scripts/sonar-gate.py
  - prompts/ci/ci-run-review-merge.sh
  - prompts/ci/pipelines/github-pr-round.example.yml
  - prompts/ci/pipelines/github-pr-round-antigravity.example.yml
  - prompts/lang/status-keys.json
  - prompts/lang/hu/00-project-setup.md
  - prompts/lang/en/00-project-setup.md
  - prompts/skills-hu/00-project-setup.md
  - prompts/skills-en/00-project-setup.md
  - tests/lib/t0scripts.py
  - docs/hu/centralized-ci.md
  - docs/en/centralized-ci.md
  - docs/hu/conventions.md
  - docs/en/conventions.md
  - docs/hu/quality-gates.md
  - docs/en/quality-gates.md
  - ale-spec-directory-structure.md
  - improvements/meta-improve-prompts.md
extra: []
skip_exemptions: []
refresh_states: []
```


## 7. Napló

- 2026-10-14 — a kör felvéve a `03-sonar-in-ci-remote` beszélgetésből (`improvements/brainstorm/03-sonar-in-ci-remote.md`); a sorszám `23.3` a Felhasználó döntése; a beszélgetés tényei a mai `main`-en (`64bb86f`) újramérve (2.); két új lelet a beszélgetéshez képest: a `sonar-gate.py` nem ismeri a `Sonar in CI` mezőt (2.2), és a ciklusonkénti projekt-kulcs távoli szerveren (2.5).

## 8. Végrehajtási utasítás

A csomagok sorrendje `P1` → `P2` → `P3` → `P4` → `P5` → `P6`; csomagonként egy commit (`feat|docs: improve-list23.3 Pk — …`), a hozzá tartozó dokumentáció-sorokkal és T0-esetekkel együtt. Minden commit előtt a kötelező ellenőrzések (`framework-development.md` 1.). A `P6` élő próbája a Felhasználó jelére indul (valódi PR, valódi SonarCloud-token a CI-platformon); ha a token vagy a workflow hiányzik, a végrehajtás itt megáll, és megnevezi a hiányt. A kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list23.3.md`; piros futással a kör nem zárható le.

## 9. Dokumentáció

Mérve (2026-10-14): `grep -rn -i 'sonar in ci\|f_sonar_in_ci'` és `grep -c -i sonar` a `docs/hu`, `docs/en` fában, a nyitólapokon, az `ale-spec-directory-structure.md`-ben, a `framework-development.md`-ben és a meta-promptban.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/centralized-ci.md` | a kész-tábla Sonar-sora (`:12`); a CI-változók táblája (`SONAR_TOKEN`, `:338`); „A Sonar üzemmódja kimondott mező” bekezdés (`:346`) | az új érték; új alszakasz: a GitHub-recept (`vars.*` + `secrets.SONAR_TOKEN` a workflow `env:` blokkjában), a változók nevei, a SonarCloud automatikus elemzésének kikapcsolása egy mondatban | `D1`, `D4`, Q1–Q6 |
| `docs/{hu,en}/conventions.md` | a Sonar-szekció leírása (`:18`, a `Sonar in CI` értékei); az `undecided` bekezdés (`:31`) változatlan | az új érték, és hogy a paraméterei nem a repóban élnek | `D1`, Q3 |
| `docs/{hu,en}/quality-gates.md` | „A PR köre `local` Sonar mellett” (`:29`) | a harmadik út; a `sonar-gate.py` a PR körében a mező szerint dönt | `D3` |
| `ale-spec-directory-structure.md` | a `sonar_common.py` (`:167`), `sonar-gate.py` (`:169`), `static-checks.py` (`:156`) sora | a PR-kör effektív módja; a `sonar-gate.py` is olvassa a mezőt | `D3` |
| `README.md`, `README-HU.md` | a folyamatábra Sonar-csomópontjai (`:120`, `:135`), a kapuk felsorolása | nem érintett — a „távoli” és a „lokális” Sonar már szerepel, mérve | — |
| `docs/{hu,en}/full-flow.md`, `self-healing-loops.md`, `process-diagram.md`, `skills-and-agents.md`, `cycle-artifacts.md`, `alespec-sdlc.md`, `installation.md`, `model-selection.md`, `troubleshooting.md`, `README.md` | Sonar-említések (a validálás lépése, a `QG1`, a `.alespec-env/`) | nem érintett — egyik sem a `Sonar in CI` mezőről szól, mérve | — |
| `improvements/framework-development.md` | — | nem érintett (Sonar-említés nincs), mérve | — |
| `improvements/meta-improve-prompts.md` | a `sonar_common.py`, `sonar-gate.py`, `static-checks.py`, `ci/ci-run-review-merge.sh` sora; „A promptok aktuális állapota” | `list23.3` bejegyzés a scriptek soraiban és egy összefoglaló bekezdés | mind |
