# `list31` — A plugin-pontok minden fázisban; a statikus tábla helyén az `implement` pontja; a `sonar-remote` két gyengesége; három új gyári plugin

> **Állapot:** `Specifikáció alatt` (2026-11-28) — minden kérdés lezárva (`Q1`–`Q10`); validálásra vár
> **Branch:** `improve-list31`
>
> **A cél** (a Felhasználó, 2026-11-28): *„most készítsük el ami az első plugin körből kimaradt. Ehhez nézd meg a
> 30-as kört és az utolsó brainstormot amit velem beszéltél”* — a forrás a
> `improvements/improvement-cycles/improve-list30-for-nextcycle.md` és a `improvements/brainstorm/12-sonar-remote-k8s-szerver.md`
> „Nincs benne” része (a brainstorm mappa gitignore-olt, csak a helyi gépen él). A Felhasználó a négy javasolt
> területet mind kérte (2026-11-28): (1) az `implement` fázis pontja a `conventions.md` statikus táblája helyett;
> (2) a pont-katalógus többi pontja; (3) a `sonar-remote` két gyengesége; (4) új gyári pluginok (`gitleaks`,
> `trivy-fs`, OWASP ZAP). Az eredeti szándék a brainstormból: *„minden fázisban legyen egy plugin run szekció, és
> oda lehessen rakni tetszőleges számú plugint”*.
> Kiinduló `main`: `815de85`.

## 1. A kör hatóköre

**Benne van:**

- a pont-katalógus (`prompts/scripts/plugin_loader.py:75–89`, 33 pont) **minden még nem futó pontjának** bekötése
  (27 pont): a 01–09. fázis `before_` / `after_` pontjai, a fázison belüli pontok (`spec_review`,
  `plan_code_review`, `plan_test_review`, `analyze_scan`, `implement_check`, `doc_sync_scan`), az `after_cycle_open`,
  a `before_deploy` és az `after_deploy` — pontonként kimondott következménnyel;
- az `implement` fázis pontja a `conventions.md` `## Statikus és biztonsági ellenőrzések` táblája helyett: a tábla
  megszűnik, a gyors ellenőrzések (lint, típus-ellenőrzés) `command` plugin-példányok; a `conventions.md`-ben nem
  marad plugin-tartalom;
- a `sonar-remote` két gyengesége: a ciklus `<kulcs>-cycle-NN` projektjének törlése a szerveren (jog nélkül
  figyelmeztetés), és a CI-ben Community szerveren a PR-elemzés helyett működő elemzés;
- három új gyári plugin: `gitleaks`, `trivy-fs`, `zap` (OWASP ZAP baseline, telepítés utáni ponton);
- a dokumentáció (9.) és a tesztek (6.1).

**Nincs benne:**

- plugin-katalógus, keresés, külső plugin-forrás (`--from <git-cím>`) — a `L30-D11` („minden plugin gyári”)
  változatlan, a gyári pluginok száma (11) még nem indokolja;
- új pont a katalógusba (a nevek rögzítettek, `docs/hu/plugins.md:35`);
- a plugin-szerződés (`contract: 1`) változása.

### 1.1 Következő körökre

Külön fájlban: `improvements/improvement-cycles/improve-list31-for-nextcycle.md` (a külső review mint plugin).

## 2. A mért állapot (2026-11-28, `main` `815de85`)

### 2.1 A pontok

- A katalógus 33 pontja: `plugin_loader.py:75–89`; ebből fut 6 (`IMPLEMENTED`, `:92–93`): `before_validate`,
  `validate_scan`, `after_validate`, `after_merge_deploy_test`, `after_create_pr`, `after_merge`; takarítás csak az
  `after_validate`-en (`TEARDOWN_IMPLEMENTED`, `:95`). A nem futó pontra kötött példány figyelmeztetés
  (`docs/hu/plugins.md:73`).
- A pont-futtató (`prompts/scripts/plugin-run.py`, 504 sor) általános, de a pontok tulajdonságai benne kötöttek:
  a pont mappája (`:23–28`, `PHASE_DIRS` `:68–70`), a következmény (`:33–40`), a CI-ben futó pontok
  (`CI_POINTS`, `:73`: a három validate-pont és az `after_merge`). Egy új pont = egy mappa-szabály, egy
  következmény-szabály és a fázis promptjában egy hívás.
- A megvalósított pontok mintája: az `after_` pont a záró üzenet / commit előtt, `--cycle-dir`-rel, a megállás
  ágain külön `--stopped` hívással (`09a-create-pr.md:145`, `09b-merge.md:219,230`, `09-merge-deploy-test.md:359,441`);
  a validate-pontok `--round-dir`-rel (`shared-hu/validate-round.md:158–170`, `validate-steps.md:75–93`,
  `validate-loop.md:217–231`).
- A 02, 03a, 03b, 04, 05 a `shared/phase-commit.md` include-dal zár (a parancs a `lang/*#zaro-uzenet` include-ban);
  a 06 nem, ott a záró üzenet include-ja (`06-implement.md:444`).

### 2.2 A bekötési helyek (HU; az EN párok szerkezete azonos)

| pont | hely | mi előtt / után | van-e javító hurok |
|---|---|---|---|
| `after_cycle_open` | `01-add-cycles.md:286` (A), `:360` (B), `:416–422` (brainstormból), `:450` (C, javítás) | a `phase-commit.py --phase 01` előtt; a mappa a `cycle-open.py --create`-tel jön létre (`:170`, `:326`) | nincs |
| `before_spec` | `02-write-spec.md:79` | az előfeltételek után, a „Feladatod” előtt | nincs |
| `spec_review` | `02-write-spec.md:384` (+ `quality-check-spec.md`) | az 5. lépés: a minőségellenőrzés, amikor minden kérdés lezárt | önellenőrzés: javít és újrafuttat (`:402`); subagent nincs |
| `after_spec` | `02-write-spec.md:385–427` | a jóváhagyás és a státusz után, a `phase-commit` include előtt | nincs |
| `before_plan_code` | `03a-write-code-plan.md:124` | az előfeltételek (spec-státusz, CD1) után | nincs |
| `plan_code_review` | `03a-write-code-plan.md:652–683` | a gépi kapu (`analyze-gate-check.py --plan-code-only`, `:658`); `exit 1` → a fázis javít és újrafuttat (`:677`) | önjavítás + kapu |
| `after_plan_code` | `03a-write-code-plan.md:685–694` | a jóváhagyás után, a `phase-commit` include előtt | nincs |
| `before_plan_test` | `03b-write-test-plan.md:150` | a fogadó kapu (`:128–141`) után | nincs |
| `plan_test_review` | `03b-write-test-plan.md:729–760` | a gépi kapu (`--plan-only`, `:737`) | önjavítás + kapu |
| `after_plan_test` | `03b-write-test-plan.md:762–771` | a `phase-commit` include előtt | nincs |
| `before_tasks` | `04-write-tasks.md:70` | az EG1 kapu (`:52–63`) után | nincs |
| `after_tasks` | `04-write-tasks.md:324–331` | a gépi kapu (`:302–318`) és a jóváhagyás után | a kapu: önjavítás (`:313–315`) |
| `before_analyze` | `05-analyze.md:143` | a friss `main`-re hozás (BR1, `:110–141`) után | — |
| `analyze_scan` | `05-analyze.md:459` (a hurok 0. lépése; `:281–288`) | minden diagnózis előtt, a gépi kapu mellett | **van**: önjavító hurok (`:452–570`), javítók `as-spec/plan/tasks-fixer` (`:538–546`), legfeljebb 3 kör (`:548`) |
| `after_analyze` | `05-analyze.md:654` (PASS) · `:671–674` (FAIL, `--no-close`) | a riport-kapu után, a commit előtt; a FAIL ág a `--stopped` | — |
| `before_implement` | `06-implement.md:89` | a párhuzamos ciklus kapuja (PW1/PW2, `:57–85`) után | nincs |
| `implement_check` | `06-implement.md:362–374` (`static-checks.py --phase implement`, `:367`); `small-change.md:99`; `quick-flow.md:59`; `shared-hu/fix-mode-implement.md:61` | a PH1 tesztek után, a TB1 kapu előtt | a 06-ban a fázis maga javít (3 kísérlet, `:372`); a `small-change`-ben bukás = megállás (`:105`); a javító önellenőrzése a 07 hurkán belül |
| `after_implement` | `06-implement.md:438–445` | a TB1, az írási határ és a TR6 után, a záró üzenet előtt | nincs |
| `before_doc_sync` | `08-doc-sync.md:85` | a státusz-kapu (`:78–83`) után | nincs |
| `doc_sync_scan` | `08-doc-sync.md:701–735` (`ds22-gate-check.py`, `:710`) | a végrehajtás után | ember vezette javítás (DS10, `:741–749`; kimondottan „nem negyedik önjavító hurok”) |
| `after_doc_sync` | `08-doc-sync.md:909–917` | a zöld kapu után, a `phase-commit --phase 08` előtt | — |
| `before_merge_deploy_test` | `09-merge-deploy-test.md:90` | az előfeltételek (`:56–89`) után | — |
| `before_deploy` | `09-merge-deploy-test.md:216–225` | a 3/a megerősítés után, a telepítő parancs előtt | — |
| `after_deploy` | `09-merge-deploy-test.md:236–240` | a zöld health-check után, a dev-teszt előtt | a dev-teszt bukása a 07 hurkát indítja (`:300–327`) |
| `before_create_pr` | `09a-create-pr.md:70` | az előfeltételek után | nincs; CI-ben a kérdés = megállás (`:139`) |
| `before_merge` | `09b-merge.md:56` | az előfeltételek (`:46–55`) után | a PR köre a 07-et futtatja (`:117–125`) — ott a validate-pontok már futnak |

- A validálás körén belül is van telepítés: a próba-telepítés (`validate-steps.md:156`) és a dev deploy (`:180`) —
  ezek nem a 09-es telepítés.
- **A quick-flow út:** `quick-flow.md` (299 sor) 1. fázisa a spec + a két terv (zárás `--phase quick-flow-1`),
  a 2. a feladatlista (`:187–204`), a 3. az implementálás (`:207–247`; a statikus ellenőrzés csak az összefoglaló
  6. lépésében, `:59`); analyze és doc-sync nincs; a validálás (`validate-quick-flow.md`) a közös részekből, így a
  validate-pontok már futnak. A `small-change.md` (151 sor) egyetlen ellenőrzési helye a `:99`.
  **A dokumentáció ma kimondja:** „A `quick-flow` és a `small-change` nem kap saját pontot” (`docs/hu/plugins.md:57`).
- **A méretkorlát:** a telepített `as-quick-flow/SKILL.md` legfeljebb 445 sor (`framework-development.md:29`);
  egy 2026-11-26-i próba-telepítésben 440 sor volt — a felvételkor újramérendő (P-csomag előtt).
- **A CI:** csak a PR köre fut (`ci-run-review-merge.sh`), a tervezés és az implementálás nem; a
  `ci-run-skill.sh` az `as-create-pr`-t is tudja futtatni (`:151`, `:947`), de az `after_create_pr` nincs a
  `CI_POINTS`-ban.

### 2.3 A statikus tábla

- A `conventions.md` `## Statikus és biztonsági ellenőrzések` szakasza ma csak `implement` sorokat tart
  (`docs/hu/conventions.md`; a `list30` óta „átmeneti alak, amíg az `implement` fázis saját pontja … el nem
  készül”); kötelező szakasz, kimondottan üres is lehet.
- Futtatója a `static-checks.py` (198 sor; a szakasz olvasása `:63`, `:125–156`); hívói: `06-implement.md:367`,
  `small-change.md:99`, `quick-flow.md:59`, `shared-hu/fix-mode-implement.md:61`.
- A kitöltése a `00` kérdése (`prompts/lang/hu/00-project-setup.md:387–388`, `statikus-ellenorzes-kerdes`), a
  zárópont 4.a ellenőrzi (`00-project-setup.md:266`); a változás-tábla (`shared-hu/conventions-change.md:13`)
  és a `08` határvonala (`08-doc-sync.md:99`) hivatkozik rá.
- A `conventions.md` formátum-jelölője `CONVENTIONS_FORMAT = 6` (`doc_parsers.py:1596`); a régebbi jelölőt a
  belépő megállítja (`/as-project-setup frissítés`).
- A gyári `command` plugin (`prompts/plugins/command/run.py`, 126 sor) egy parancssort futtat kilépő kóddal —
  ez a tábla egy sorának megfelelője.

### 2.4 A `sonar-remote`

- „The plugin neither starts nor deletes anything on the server” (`prompts/plugins/sonar-remote/run.py:5`); a
  takarítás `PASS` „creates nothing” (`:561`); a `plugin.json` `teardown` listája üres.
- A fejlesztő gépén a kulcs `<project_key>-<ciklus>` (ciklusonként egy Sonar-projekt, `:12–13`); az első elemzés
  előtt alap-scan a ciklus alap-commitjáról.
- A CI-ben a kulcs állandó, és az elemzés mindig PR-elemzés (`:25–27`, `PR_VARS` `:61–62`); a szerver kiadását
  (`/api/navigation/global` `edition`) nem nézi. Community szerveren a PR-elemzés nem megy — a doksi szerint a
  scanner `exit 4`-gyel bukik (`docs/hu/centralized-ci.md`, a Sonar-rész).
- A Felhasználó szervere (brainstorm, 2026-11-25): Community 26.11, `sonar.forceAuthentication=true`; a
  `sonar-users` csoportnak `scan` és `provisioning` joga van, törlési (`admin`) nincs.

### 2.5 A gyári pluginok

- Ma nyolc: `agent`, `command`, `jira`, `mcp`, `semgrep`, `sonar-local`, `sonar-remote`, `webhook`
  (`prompts/plugins/`). A konténeres szkenner mintája a `semgrep` (`run.py` 236 sor: futtató-választás
  podman → docker, SARIF, küszöb, stabil `id` a SARIF ujjlenyomatából).
- A `gitleaks`, a `trivy` és a ZAP a fejlesztő gépén nincs telepítve, `podman` és `docker` van — a konténeres út
  mérhető.
- Új gyári plugin csak az `/asdev-create-plugin` körével (`L30-D11`); ez a kör a három plugint a saját csomagjaiban
  viszi, a skill `templates/`-ét követve (Q-ban dönteni).

### 2.6 A dokumentáció (grep, 2026-11-28)

Lásd 9.

## 3. Döntések

**`L31-D1` — a `FAIL_FIXABLE` következménye az új pontokon: ahol a fázisnak ma is van javítási útja, oda megy;
máshol megállás** (`Q1`, a Felhasználó, 2026-11-28; mérés: 2.2).

| pont | `FAIL_FIXABLE` | `FAIL_FATAL` |
|---|---|---|
| `analyze_scan` | a 05 önjavító hurka: a tételek a hurok munkalistájába (`<példány>: <id>`), a hurok korlátjával (legfeljebb 3 kör) | megállás |
| `spec_review`, `plan_code_review`, `plan_test_review`, `implement_check` | a fázis maga javít, és újrafuttatja a pontot (`--only <példány>`), legfeljebb 3 kísérlet; utána megállás | megállás |
| minden `before_` / `after_` pont (a 01–08-ban és a 09-esek `before_` pontja), `after_cycle_open`, `before_deploy`, `after_deploy`, `doc_sync_scan` | megállás, ember dönt (mint a `before_validate` / `after_validate`-en) | megállás |
| a már futó hat pont | változatlan (a 09-es `after` pontokon figyelmeztetés) | változatlan |

A fázis megállás-ágán az `after_<fázis>` `--stopped`-dal fut (minden `FAIL_*` csak figyelmeztetés), mint ma a
validate-ben és a 09-esekben. A `doc_sync_scan` szándékosan megállás: a 08 javítása ember vezette (DS10,
`08-doc-sync.md:741–749`).

**`L31-D2` — a `conventions.md` statikus táblája megszűnik; a helyén az `implement_check` pont** (`Q2`, a
Felhasználó, 2026-11-28). A gyors ellenőrzések (lint, típus-ellenőrzés, gyors titok-szkenner) a gyári `command`
plugin példányai az `implement_check` ponton; a pont ott fut, ahol ma a tábla (a 06-ban a PH1 tesztek után, a TB1
kapu előtt, `06-implement.md:362–374`), és ugyanezt hívja a `small-change` (`:99`), a quick-flow
implementálása (`:59`) és a javító önellenőrzése (`fix-mode-implement.md:61`). A `FAIL_FIXABLE` a fázis
önjavítása (`L31-D1`) — a viselkedés a mai táblával azonos. A `static-checks.py` megszűnik; a `conventions.md`-ben
nem marad plugin-tartalom. Az `after_implement` ettől függetlenül a 06 végén fut (megállás-következménnyel).

**`L31-D3` — a régi projektek átvezetése automatikus** (`Q3`, a Felhasználó, 2026-11-28). A `conventions.md`
formátum-jelölője `7` (`doc_parsers.py` `CONVENTIONS_FORMAT`); a régebbi jelölőt a belépő megállítja (a mai
szabály). Az `/as-project-setup frissítés` a `## Statikus és biztonsági ellenőrzések` tábla minden sorából egy
gyári `command` példányt hoz létre az `implement_check` pontra (`.alespec-plugins/<NN>-<név>/config.json`, a sor
neve és szó szerinti parancsa, `priority` a sor sorrendjében), lefuttatja a `check`-jét, és törli a szakaszt —
egy jóváhagyással (a frissítés mai menete). Kimondottan üres tábla: csak a szakasz törlése. A `{round}`
helyőrzős parancs a példány `out_dir`-jére fordul (a pont mappája). Visszafelé kompatibilitás nincs: a régi
szakaszt a keret nem olvassa tovább.

**`L31-D4` — a quick-flow és a `small-change` csak az `implement_check`-et futtatja** (`Q4`, a Felhasználó,
2026-11-28) a validate-pontokon túl (azok a `validate-quick-flow`-ban már futnak). A többi pont csak a teljes
úton fut; a doksi mondata (`docs/hu/plugins.md:57`) erre a kivételre igazodik. A telepített `as-quick-flow`
legfeljebb 445 sor marad.

**`L31-D5` — a `before_deploy` / `after_deploy` csak a 09-es telepítésen fut** (`Q5`, a Felhasználó,
2026-11-28): a `before_deploy` a 3/a megerősítés után, a telepítő parancs előtt; az `after_deploy` a zöld
health-check után, a dev-teszt előtt (`09-merge-deploy-test.md:216–240`). A validálás próba-telepítése és dev
deployja nem futtat pontot. Következmény: `L31-D1` (megállás).

**`L31-D6` — a `sonar-remote` nem töröl a szerveren; a doksi mondja ki a takarítást** (`Q6`, a Felhasználó,
2026-11-28). Indok: a törlés csak rendrakás (a ciklusonkénti projekt a listát és a tárhelyet növeli, fizetős
kiadásban a kódsor-licencet is), a működéshez nem kell, és a Felhasználó szerverén a tokennek nincs törlési joga
(2.4). A plugin viselkedése nem változik (`run.py:5`, `:561`); a `plugins.md` `sonar-remote` alfejezete kimondja,
hogy ciklusonként egy `<kulcs>-cycle-NN` projekt marad, és hogyan takarítható (kézzel, vagy a szerver adminjának
szabályával). A `list30-for-nextcycle` tétele ezzel lezárul.

**`L31-D7` — a `sonar-remote` a CI-ben Community szerveren a ciklus-projektet elemzi** (`Q7`, a Felhasználó,
2026-11-28). A plugin a CI-ben lekérdezi a szerver kiadását (`/api/navigation/global` → `edition`); ha
`community`, a PR-elemzés (`sonar.pullrequest.*`, `run.py:25–27`, `:61–62`) helyett a fejlesztő gépén használt
`<kulcs>-cycle-NN` projektet elemzi (a ciklus azonosítója a bemenet `cycle.id`-je); ha a projekt még nincs a
szerveren, előbb alap-scan a ciklus alap-commitjáról (a fejlesztő gépén ma is így megy). Fizetős kiadáson a
PR-elemzés marad. A választás a válasz `message`-ében kimondva („Community edition: cycle project analysis instead
of pull request analysis”). A `centralized-ci.md` `exit 4`-es mondata átírva.

**`L31-D8` — három új gyári `command` plugin, alapból egyik sem települ** (`Q8`, a Felhasználó, 2026-11-28). Mind
konténerből fut (podman, ennek híján docker — a `semgrep` mintája, 2.5), az `install-plugin`-nel telepíthető, a
saját `plugin.json` / `run.py` / `setup_plugin.md` hármassal (`L30-D15`), az `/asdev-create-plugin` skill
`templates/`-e szerint:

| plugin | mit vizsgál | alap-pont (`priority`) | tétel / küszöb | kötelező beállítás |
|---|---|---|---|---|
| `gitleaks` | titok a munkafában és a ciklus commitjaiban (`cycle.base_commit..head_commit`) | `validate_scan` (25) | minden találat egy `FAIL_FIXABLE` tétel; az `instructions`: a titok eltávolítása **és** cseréje (a történetben maradt titok kompromittált); stabil `id`: `gitleaks:<szabály>:<fájl>:<ujjlenyomat>` | — (opcionális: a `.gitleaks.toml` útja, kivételek) |
| `trivy-fs` | sebezhető függőségek a lock-fájlokból (`trivy fs`, csak `vuln`) | `validate_scan` (40) | `HIGH` és fölötte tétel (`threshold`), alapból csak a javított verzióval bíró sebezhetőség (`ignore_unfixed: true`); stabil `id`: `trivy:<CVE>:<csomag>:<lock-fájl>` | — |
| `zap` | OWASP ZAP baseline (passzív) egy futó példány ellen | `after_deploy` (`L31-D5`) | a ZAP `FAIL` szintű szabályai tételek; a következmény megállás (`L31-D1`) | `target_url` — üresen a `check` `FAIL_FATAL`; az `/as-project-setup` a beállításkor a `conventions.md` dev-címét ajánlja |

**`L31-D9` — a CI-ben az új pontok közül csak az `implement_check` fut** (`Q9`, méréssel, 2026-11-28): a CI csak a
PR körét futtatja (validálás + `after_merge`, 2.2), és benne a javító önellenőrzése (`fix-mode-implement.md:61`)
a `L31-D2` óta az `implement_check`-et hívja. A `CI_POINTS` (`plugin-run.py:73`) és az előellenőrzés
(`--preflight`) ezzel bővül.

**`L31-D10` — a kör tesztje `type: auto`** (`Q10`, a Felhasználó, 2026-11-28): T0 + T1 + T1′; a scriptek új ágai
(a pontok, az átvezetés, a három plugin, a `sonar-remote` Community-ága) T0-esetekkel. A végigfutás nem fut; a
fázis-promptok új hívási helyeit a T0 statikusan méri (E-próba: minden pont-hívás a fázis promptjában a
telepített fában).

**`L31-D11` — a pont-futtató a 27 új pontra** (a `L31-D1`–`D9` gépi oldala; mérés: 2.1). A `plugin_loader.py`
`IMPLEMENTED` a teljes katalógus; a takarítás (`teardown`) minden ponton futtatható, ahová a példány köti
(`TEARDOWN_IMPLEMENTED` megszűnik). A `plugin-run.py`-ban:
- **a pont mappája:** a 01–08. fázis pontjai (az `implement_check` kivételével) `<ciklus>/plugins/<pont>/<példány>/`
  — a fázis záró commitjával együtt kerül a gitbe; az `analyze_scan` `<ciklus>/analyze/iter-NN/plugins/<példány>/`
  (`--round-dir` = az iteráció mappája); az `implement_check` a 06-ban és a `small-change`-ben
  `<ciklus>/test-report/implement/plugins/<példány>/`, a quick-flow-ban ugyanígy, a javító önellenőrzésében
  `<kör>/self-check/plugins/<példány>/` (`--round-dir`); a 09-es új pontok (`before_merge_deploy_test`,
  `before_deploy`, `after_deploy`, `before_create_pr`, `before_merge`) a fázisuk mai mappájában, a git elől rejtve
  (mint ma a 09-es `after` pontok);
- **a kísérletek:** a fázison belüli javítható pontok (`spec_review`, `plan_code_review`, `plan_test_review`,
  `implement_check`) újrafuttatása `--attempt <n>`-nel külön almappába (`attempt-NN/`), `--only <példány>`-nyal
  csak a bukott példány; a „kész pont újrahívása a rögzített eredményt adja” szabály kísérletenként érvényes;
- **a következmény** a `L31-D1` táblája szerint (`exit 1` = javítható tételek a négy fázison belüli ponton és az
  `analyze_scan`-en; `exit 2` = megállás; `--stopped` és a takarítás: figyelmeztetés);
- a fázisok írási határa (`phase-commit.py:365`, `:403–409`) a pontok mappáit engedi.

**`L31-D12` — a fázis-promptok bekötése** (a mérés helyein, 2.2; hu és en párban): minden `before_<fázis>` az
előfeltételek után, a „Feladatod” előtt; minden `after_<fázis>` a záró commit / záró üzenet előtt, a megállás
ágain `--stopped`-dal; a fázison belüli pontok a 2.2 sorai szerint. A közös szöveg (a hívás alakja, a négy
kilépő kód, az `exit 3`-as modell-hívás és a `--resume`) **egy** közös blokkba kerül (`shared-{hu,en}/plugin-point.md`),
a fázisok egy-egy sorral hivatkoznak rá; a validate-pontok mai szövege ehhez igazodik. Az `analyze_scan` tételeit a 05
hurka a tétel szövege alapján sorolja a `spec` / `plan` / `tasks` javítóhoz; ha nem sorolható, megállás.

**`L31-D13` — a dokumentációban a teljes pont-lista, és minden érintett oldal bővítve** (a Felhasználó,
2026-11-28: *„fontos, hogy a dokumentációba bekerüljön a teljes anchor lista, bővítsd vele a doksi minden
szükséges pontját”*). Mérés (2026-11-28): a `docs/hu/plugins.md` „A pontok” szakasza (`:31–77`) a 33 pontot csak
a fázis-ábrán sorolja (`anchors` blokk, `:37–55`, a futók ★-gal); a pontonkénti „hol fut” tábla (`:59–66`) csak
a hat futó pontot írja le; a következmény (`:99`), az `out_dir` (`:163`) és a takarítás (`:181`) szakasza a hat
pontra szól.

1. **A pont-referencia** — a `docs/{hu,en}/plugins.md`-ben egy tábla **mind a 33 pontról**, a katalógus sorrendjében
   (`plugin_loader.py` `POINTS`), pontonként: a fázis és a skill; **pontosan mikor fut** (melyik lépés után, mi
   előtt; egyszer vagy körönként / kísérletenként); a `FAIL_FIXABLE` és a `FAIL_FATAL` következménye
   (`L31-D1`); a pont mappája (`out_dir`, `L31-D11`); fut-e a quick-flow-ban / `small-change`-ben (`L31-D4`) és a
   központi CI-ben (`L31-D9`); a `--stopped` ág (az `after_` pontoknál); egy tipikus felhasználás (például
   `implement_check` — lint; `after_deploy` — `zap`; `after_merge` — `webhook`). Az ábra (`anchors` blokk)
   megmarad, a ★ jelölés megszűnik (minden pont fut); a „Ma hat pont fut” mondat és a „még nem fut” figyelmeztetés
   leírása (`:35`, `:70–73`) átírva.
2. **A pont-specifikus szakaszok** a `plugins.md`-ben: „A pont következménye” (`:99`) a teljes `L31-D1` táblával;
   „Az `out_dir`” (`:163`) minden pont mappájával és az `attempt-NN/` almappával; „A három művelet” (`:181`) a
   takarítással minden ponton; a plugin-fa és a `catalog` példái (`:322–356`) az új állapottal; „Az `after_merge`
   a központi CI-ben” (`:79`) mellett az `implement_check` a CI-ben.
3. **A fázisokat leíró oldalak** — ahol egy fázis lépései le vannak írva, ott a fázis pontjai is, a
   pont-referenciára linkelve: `full-flow.md`, `process-diagram.md`, `self-healing-loops.md` (a 05 hurkában az
   `analyze_scan`, a 07-ében a validate-pontok, a fázison belüli kísérletek), `lightweight-flow.md` (a quick-flow
   és a `small-change`: csak az `implement_check`), `skills-and-agents.md` (a skill-indexben fázisonként a pontok),
   `cycle-artifacts.md` (a pontok mappái a ciklus-mappában: `plugins/<pont>/`, `analyze/iter-NN/plugins/`,
   `test-report/implement/plugins/`), `quality-gates.md` (az ellenőrzések pontjai), `centralized-ci.md` (a CI-ben
   futó pontok, az előellenőrzés), `conventions.md` (a statikus tábla megszűnése, a formátum-jelölő 7),
   `upgrade.md` (az átvezetés lépései), `troubleshooting.md` (az új üzenetek: a pont megállása, a kísérletek, az
   átvezetés), `installation.md` és a két nyitólap (a gyári pluginok listája az új hárommal).
4. **Gépi őr:** a `docs-tree-check.py` új szabálya (`DG14`): a `plugin_loader.py` `POINTS` minden pontneve
   szerepel a `docs/{hu,en}/plugins.md` pont-referencia táblájában (a táblát egy horgony jelöli:
   `<a id="point-reference"></a>`), és a táblában nincs a katalógusban nem szereplő név.

**`L31-D14` — a pontok és a külső review (PR / MR) együttélése a 02 / 03a / 03b-ben** (mérés, 2026-11-28; a
Felhasználó kérdésére). Mérés: a külső review opcionális, a két nem-fázis skill indítja (`as-external-review-create`,
`as-external-review-process`); a fázis csak a belépőn ismeri fel (`main-ahead-check.py` 4b., `:43–49`,
`external-review-check.py status`), és a záró commitot a `phase-commit.py` tiltja, amíg nincs elfogadva
(`can-close`); a fázis így többször is indul: a piszkozat, a tételek bedolgozása a review-ágon (commit
`--phase external-review`, zárás nélkül, `phase-commit.py:172`, `:581`), és az elfogadás után a zárás a ciklus ágán,
amikor a dokumentum tartalma már nem változhat (`shared-hu/external-review-input.md`, „Elfogadva” 3.).

1. **`before_spec` / `before_plan_code` / `before_plan_test`** egyszer fut, az első belépéskor; az újrabelépés
   (a review-ágon, az elfogadás után) a rögzített eredményt kapja — a pont mappája a piszkozat commitjával a
   review-ágra is átmegy.
2. **`spec_review` / `plan_code_review` / `plan_test_review`** a fázis minden minőségellenőrzésekor fut — a
   review-ágon a tételek bedolgozása után is —, és nem a rögzített eredményt adja: minden futás új, számozott
   almappába kerül (`run-NN/`; a `L31-D11` `attempt-NN/`-je ezen belül); a 3 kísérletes korlát futásonként
   számít.
3. **Az elfogadott review utáni zárásnál** (a belépő „Elfogadva” sora) a review-pont `FAIL_FIXABLE`-je
   **megállás**, nem javítás (a tartalom nem változhat, a `can-close` a javítást megtagadná); a teendő az
   `instructions` szerint egy új review-kör (`/as-external-review-create`). Ez a `L31-D1` táblájának kivétele.
4. **`after_spec` / `after_plan_code` / `after_plan_test`** csak a valódi záráskor fut (a fázis-záró commit
   előtt, a ciklus ágán); a review-ág javító commitja előtt nem. A review-ág commitjának írási határa a teljes
   ciklus-mappa (`phase-commit.py:172`), a pontok mappái ott nem ütköznek.

A külső review két skillje nem fázis, ezért pontja sincs; a külső review plugin-ként való újratervezése
következő körre kerül (a Felhasználó, 2026-11-28; `improve-list31-for-nextcycle.md`).

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| `Q1` | A `FAIL_FIXABLE` következménye az új pontokon: hol vezet javításhoz (a fázis maga javít / önjavító hurok), és hol megállás? | lezárva (2026-11-28) | ahol ma is van javítási út, oda megy; máshol megállás → `L31-D1` |
| `Q2` | A statikus tábla helyére melyik pont lép: a fázison belüli `implement_check` (a mai helyén, a fázis önjavításával), vagy az `after_implement`? | lezárva (2026-11-28) | a tábla megszűnik, a helyén az `implement_check` → `L31-D2` |
| `Q3` | A régi projektek átvezetése: a tábla sorai → `command` példányok (`/as-project-setup frissítés`), formátum-jelölő 7? | lezárva (2026-11-28) | automatikus, egy jóváhagyással → `L31-D3` |
| `Q4` | A quick-flow és a `small-change` pontjai: kapnak-e a katalógus pontjaiból (és melyiket), vagy csak az `implement_check`-et? (a 445 soros korlát) | lezárva (2026-11-28) | csak az `implement_check` → `L31-D4` |
| `Q5` | A `before_deploy` / `after_deploy` csak a 09-es telepítésen fut, vagy a validálás próba-telepítésén és dev deployán is? | lezárva (2026-11-28) | csak a 09-es telepítésen → `L31-D5` |
| `Q6` | A `sonar-remote` takarítása: melyik ponton törölje a ciklus projektjét (`after_validate` / `after_merge` / a ciklus lezárása), és mi történjen jog nélkül? | lezárva (2026-11-28) | nincs automatikus törlés, csak doksi → `L31-D6` |
| `Q7` | A `sonar-remote` a CI-ben Community szerveren: mit elemezzen PR-elemzés helyett? | lezárva (2026-11-28) | a ciklus-projektet (`<kulcs>-cycle-NN`) → `L31-D7` |
| `Q8` | Az új pluginok alapértékei: pont, küszöb, alapból telepítve-e; a ZAP célcíme honnan jön? | lezárva (2026-11-28) | a javaslat szerint → `L31-D8` |
| `Q9` | Melyik új pont fut a CI-ben (`CI_POINTS`)? | lezárva méréssel (2026-11-28) | csak az `implement_check` → `L31-D9` |
| `Q10` | A kör tesztje: `type: auto`, vagy `e2e` (a végigfutás a sok új pont miatt mérne — tokenbe kerül)? | lezárva (2026-11-28) | `type: auto` → `L31-D10`, 6.1 |

## 5. Végrehajtási csomagok

| csomag | tartalom | döntés |
|---|---|---|
| `P1` | a pont-futtató és a betöltő: `IMPLEMENTED` a teljes katalógus, a takarítás minden ponton, a pontok mappái, a következmény-tábla, `--attempt`, az `--only` a javítható pontokon, `CI_POINTS` + `--preflight`; a `phase-commit.py` írási határa; T0-esetek pontonként (mappa, következmény, `--stopped`, `--attempt`) | D1, D9, D11 |
| `P2` | a közös blokk (`shared-{hu,en}/plugin-point.md`); a validate-pontok szövege ráhivatkozva | D12 |
| `P3` | a statikus tábla megszűnése: a `static-checks.py` törölve (a `product-text-check.py` `RETIRED`-jére indokkal), a 06 / `small-change` / quick-flow / `fix-mode-implement` az `implement_check`-et hívja; a `conventions.md` sablonjából a szakasz ki, a `00` kérdése a gyors ellenőrzésekre `command` példányokat hoz létre (az `implement_check`-re), a zárópont 4.a átírva; `conventions-change.md`, a `08` határvonala; `CONVENTIONS_FORMAT = 7`, az `/as-project-setup frissítés` átvezetése (`L31-D3`); a quick-flow mérete ≤ 445 sor; T0-esetek (átvezetés: tábla → példányok; üres tábla; a régi jelölő megállít) | D2, D3, D4 |
| `P4` | a 01–05 és a 08 fázis pontjai (hu + en): `after_cycle_open`, `before_`/`after_` minden fázisban, `spec_review`, `plan_code_review`, `plan_test_review`, `analyze_scan`, `doc_sync_scan`; a külső review-val való együttélés (`L31-D14`: a review-pontok `run-NN/` futásai, az elfogadás utáni megállás, az `after_` csak a valódi záráskor; a `plugin-run.py` `--run`-ja és az `external-review-input.md` mondatai) | D1, D12, D14 |
| `P5` | a 06 és a 09-esek pontjai (hu + en): `before_implement`, `after_implement`, `before_merge_deploy_test`, `before_deploy`, `after_deploy`, `before_create_pr`, `before_merge` | D1, D5, D12 |
| `P6` | a `sonar-remote`: a kiadás lekérdezése, Community szerveren a CI-ben a ciklus-projekt (hiányában alap-scan); T0-eset csonk-szerverrel (`community` / `developer`) | D7 |
| `P7` | `gitleaks` gyári plugin (kód, `setup_plugin.md`, leírás, `install-plugin` listája, önteszt, T0 hamis futtatóval) | D8 |
| `P8` | `trivy-fs` gyári plugin (ugyanígy) | D8 |
| `P9` | `zap` gyári plugin (ugyanígy; a `target_url` `check`-je) | D8 |
| `P10` | a dokumentáció (9., hu + en): a pont-referencia (33 pont) és a pont-specifikus szakaszok a `plugins.md`-ben, a fázisokat leíró oldalak bővítése (`L31-D13` 1–3.), a `sonar-remote` takarításának mondata (`L31-D6`); a `docs-tree-check.py` `DG14` szabálya (`L31-D13` 4.) | D13, mind |
| `P11` | zárás: a meta-prompt („A promptok aktuális állapota”, a script-tábla), az `ale-spec-directory-structure.md`, a referencia-jegyzék (`--level 0 --accept`), a záró teszt | mind |

## 6. Elfogadási próbák

| # | próba | eldönti |
|---|---|---|
| `E1` | `python3 prompts/scripts/plugin_loader.py catalog` — mind a 33 pont `✓`; egy nem futó pontra kötött példány figyelmeztetése nem jön elő | D11 |
| `E2` | T0: pontonként egy-egy eset a pont mappájára és következményére (`PASS`, `FAIL_FIXABLE`, `FAIL_FATAL`, `--stopped`) a `L31-D1` táblája szerint | D1, D11 |
| `E3` | T0: `implement_check` `FAIL_FIXABLE` → `exit 1`; `--attempt 2 --only <példány>` új almappába fut, a többi példány nem fut újra | D11 |
| `E4` | `grep -rn 'static-checks' prompts/ install.sh install.ps1 docs/` — nincs találat (a `RETIRED` kivételével); a `product-text-check.py --check` zöld | D2 |
| `E5` | T0: egy 6-os jelölőjű `conventions.md` két sorral → a belépő megállít; az átvezetés két `command` példányt hoz létre az `implement_check`-re, a szakasz törölve, a jelölő 7; üres táblánál csak a szakasz törlődik | D3 |
| `E6` | a telepített `as-quick-flow/SKILL.md` ≤ 445 sor mindkét nyelven | D4 |
| `E7` | T0: minden új pont hívása (`plugin-run.py --point <pont>`) szerepel a fázisa telepített skilljében (hu és en), a `--stopped` ág az `after_` pontoknál | D12 |
| `E8` | T0: a `sonar-remote` csonk-szerverrel — `community` kiadásnál a CI-ben `<kulcs>-cycle-NN` kulcs, PR-kapcsoló nélkül; `developer` kiadásnál PR-elemzés | D7 |
| `E9` | a három új plugin: `plugin_loader.py validate` és `selftest` zöld; T0 hamis konténer-futtatóval: találat → `FAIL_FIXABLE` stabil `id`-vel, tiszta → `PASS`, nincs futtató → `FAIL_FATAL`; a `zap` üres `target_url`-lel `FAIL_FATAL` | D8 |
| `E10` | `ci-run-review-merge.sh --preflight` az `implement_check` példányait is ellenőrzi (T1) | D9 |
| `E11` | `lang-parity-check.py --strict`, `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check` zöld | 9. |
| `E14` | T0: egy elfogadott review-t jelző kivonat mellett a `spec_review` `FAIL_FIXABLE` → `exit 2` (nem `1`); a `spec_review` második futása új `run-NN/` almappába kerül; az `after_spec` hívása a 02 telepített skilljében a záró commit előtt áll, és az `external-review-input.md` „Nyitott tétel” ágán nincs | D14 |
| `E13` | `docs-tree-check.py` `DG14`: a `POINTS` mind a 33 neve a `plugins.md` pont-referenciájában, mindkét nyelven; egy kitörölt sor (próba a scratchpadben) `DG14`-hibát ad; a táblában minden sorban kitöltött a hely, a két következmény, a mappa, a quick-flow és a CI oszlop | D13 |
| `E12` | a záró teszt (`--auto --plan`) zöld | D10 |

### 6.1 Tesztelés

```framework-test
type: auto
skip_exemptions: []
```

**Indoklás:** `type: auto` (`L31-D10`, a Felhasználó döntése): a kör scriptjei (`plugin-run.py`, `plugin_loader.py`,
az átvezetés, a három plugin, a `sonar-remote`) és a telepítés a tokenmentes rétegekben mérhetők; a fázis-promptok
új hívási helyeit az `E7` statikusan méri. Felmentés nincs.

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list31.md`
kimenete (2026-11-28):

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list31.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 917; becsült idő: 10.7 perc
```

## 7. Napló

- 2026-11-28 — a Felhasználó kérdésére mérve a külső review (PR / MR, `list28`) menete; a pontok együttélése vele → `L31-D14`, `P4`, `E14`; a külső review plugin-ként való újratervezése a Felhasználó döntése szerint következő körre (`improve-list31-for-nextcycle.md`).
- 2026-11-28 — a Felhasználó kérése: a teljes pont-lista a dokumentációba, és a doksi minden érintett pontja bővítve → `L31-D13`, a 9. szakasz újramérve és bővítve, `P10`, `E13` (új `DG14` őr).
- 2026-11-28 — specifikáció: `Q1`–`Q10` lezárva (`L31-D1`–`D12`); a csomagok (`P1`–`P11`), a próbák (`E1`–`E12`), a
  végrehajtási utasítás. Mérve még: a fázis-commit írási határa (`phase-commit.py:365`, `:403–409`), az analyze
  iterációinak mappája (`analyze/iter-NN/`), az `--only` ma csak a `validate_scan`-en.
- 2026-11-28 — felvéve a `main` `815de85`-ről; a hatókör a Felhasználó válasza szerint (mind a négy terület), a
  sorszám `list31` (a Felhasználó választása a `list30.1` helyett). A bekötési helyek mérése (2.2) egy kereső
  ágenssel, a többi mérés közvetlenül.

## 8. Végrehajtás

- **Sorrend:** `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8` → `P9` → `P10` → `P11`. Csomagonként egy
  commit (`feat|fix|docs: improve-list31 P<n> — <mi>`), a `-tasks.md` pipája és a Napló sora ugyanabban.
- **Minden commit előtt** a `framework-development.md` 1. szakaszának ellenőrzései (paritás, doksi-fa,
  termék-szöveg, állapot-tábla); csomagonként `python3 tests/run-framework-test.py --type auto --level 0`.
- **A doksi** a hozzá tartozó csomag commitjában (9.), mindkét nyelven; a `P10` a maradékot és a söprést viszi.
- **Megállás:** ha egy fázis-prompt bekötése a 2.2 helyén nem tartható (a szöveg közben változott), vagy a
  quick-flow a 445 sort átlépi és include-ba szervezés sem elég, vagy egy konténer-image nem érhető el a
  tesztgépen — a Felhasználó dönt.
- **A zárás:** `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list31.md`;
  az eredmény azonosítója a Naplóba; zöld futással `Végrehajtás kész`.

## 9. Dokumentáció

A tartalmi követelmény: `L31-D13`. Mérés: `grep` a pont-nevekre, a `static-checks`-re, a statikus tábla címére,
a `sonar-remote`-ra és az új pluginok nevére a `docs/{hu,en}`, a nyitólapok, az `ale-spec-directory-structure.md`,
a `framework-development.md` és a meta-prompt fájljaiban (2026-11-28).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/plugins.md` | „A pontok” (`:31–77`: az ábra ★-gal, „Ma hat pont fut”, a hat pontos „hol fut” tábla, a „még nem fut” figyelmeztetés) | **a pont-referencia: mind a 33 pont** (hely, két következmény, mappa, quick-flow, CI, `--stopped`, példa), horgony `point-reference`; az ábra ★ nélkül; a quick-flow / `small-change` mondata (`:57`) az `implement_check`-re | D13 1., D1, D4, D9, D11 |
| `docs/{hu,en}/plugins.md` | „A pont következménye” (`:99`), „Az `out_dir`” (`:163`), „A három művelet” (`:181`), a plugin-fa és a `catalog` (`:322–356`), „Az `after_merge` a központi CI-ben” (`:79`) | a teljes következmény-tábla, minden pont mappája és az `attempt-NN/`, takarítás minden ponton, a példák az új állapottal, az `implement_check` a CI-ben | D13 2., D1, D9, D11 |
| `docs/{hu,en}/plugins.md` | „A gyári pluginok” (`:372`), `command` (`:563–567`: „Az `implement` fázis gyors ellenőrzései még a `conventions.md` statikus táblájában állnak”), `sonar-remote` (`:424`) | három új alfejezet (`gitleaks`, `trivy-fs`, `zap`); a `command` a lint példájával az `implement_check`-en; a `sonar-remote`: a ciklus-projektek megmaradnak és a kézi takarítás, a CI Community szerveren | D2, D6, D7, D8 |
| `docs/{hu,en}/full-flow.md` | a fázisok leírása (10 fázis-említés) | fázisonként a pontok, link a pont-referenciára | D13 3. |
| `docs/{hu,en}/process-diagram.md` | a részletes ábra | a pontok az ábrán (vagy egy mondat + link, ha az ábra nem bírja) | D13 3. |
| `docs/{hu,en}/plugins.md`, a külső review leírása (`skills-and-agents.md` a két skill sora, `full-flow.md`) | a pont-referencia a 02 / 03a / 03b soraiban | a külső review alatt: a `before_` egyszer, a review-pont futásonként, elfogadás után megállás, az `after_` csak záráskor | D14 |
| `docs/{hu,en}/self-healing-loops.md` | a 05 és a 07 hurka | az `analyze_scan` a 05 hurkában (a tételek a javítókhoz); a fázison belüli kísérletek (`spec_review` … `implement_check`, legfeljebb 3) | D1, D13 3. |
| `docs/{hu,en}/lightweight-flow.md` | a quick-flow, a `small-change`; a `static-checks` említése | csak az `implement_check` (a tábla helyén) | D2, D4 |
| `docs/{hu,en}/skills-and-agents.md` | a skill-index; a `static-checks` említése | fázisonként a pontok (link); a `/as-project-setup` sora: a statikus tábla helyett a példányok, a `frissítés` átvezetése | D2, D3, D13 3. |
| `docs/{hu,en}/cycle-artifacts.md` | a ciklus-mappa fája | `plugins/<pont>/`, `analyze/iter-NN/plugins/`, `test-report/implement/plugins/`, `attempt-NN/` | D11, D13 3. |
| `docs/{hu,en}/conventions.md` | „Statikus és biztonsági ellenőrzések”; a formátum-jelölő; az `implement_check` / `after_implement` említése | a szakasz megszűnik (egy mondat: a gyors ellenőrzések az `implement_check` példányai), a jelölő 7 | D2, D3 |
| `docs/{hu,en}/quality-gates.md` | a statikus ellenőrzések, a `sonar-remote` | az ellenőrzések pontjai; az `implement_check` | D2, D7, D13 3. |
| `docs/{hu,en}/centralized-ci.md` | a statikus ellenőrzések listája, az előellenőrzés, a Sonar PR-elemzés Community szerveren (`exit 4`) | az `implement_check` a CI-ben és a `--preflight`-ban; a Community-ág | D7, D9 |
| `docs/{hu,en}/upgrade.md`, `existing-project.md` | a frissítés; a `sonar-remote` | az átvezetés (tábla → példányok, jelölő 7) lépései | D3, D6 |
| `docs/{hu,en}/troubleshooting.md` | a `static-checks` üzenetei, a szójegyzék | a régi üzenetek ki; az új: a pont megállása (`exit 2`) pontonként, a kísérletek kifogyása, az átvezetés, a `zap` üres `target_url`-je | D1, D3, D8, D13 3. |
| `docs/en/installation.md`, `docs/hu/installation.md` | a pont-katalógus említése, az `install-plugin` listája | minden pont fut; a három új plugin | D8, D11 |
| `README.md`, `README-HU.md`, `docs/{hu,en}/README.md` | a gyári pluginok, a `plugins.md` sora | 11 gyári plugin; a `plugins.md` leírása a pont-referenciával | D8, D13 |
| `ale-spec-directory-structure.md` | a `static-checks.py` (törlődik), a `plugin-run.py`, a `plugin_loader.py`, a `phase-commit.py`, a `docs-tree-check.py` (`DG14`) sora, a gyári pluginok | igazítva | mind |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota”, a script-tábla | a kör összefoglalója | mind |
| `improvements/framework-development.md` | 1. (a kötelező ellenőrzések táblája: a `docs-tree-check.py` sora `DG13`-ig) | `DG14` | D13 4. |
| a többi `docs/` oldal (`concepts.md`, `living-docs.md`, `model-selection.md`, `platform-integration.md`, `routes.md`, `quick-start.md`, `alespec-sdlc.md`) | — | a végrehajtáskor újramérve (`grep` a pont-nevekre és a `static-checks`-re); ma pont-tartalmuk nincs vagy csak említés | — |
