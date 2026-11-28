# `list31` — A plugin-pontok minden fázisban; a statikus tábla helyén az `implement` pontja; a `sonar-remote` két gyengesége; három új gyári plugin

> **Állapot:** `Master merge kész` (2026-11-28) — beolvasztva a main-be; P1–P11, a keret tesztje zöld (928 eset)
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
| `plan_code_review` | `03a-write-code-plan.md:652–683` | a gépi kapu (`analyze-gate-check.py --plan-code-only`, `:659`); `exit 1` → a fázis javít és újrafuttat (`:667`) | önjavítás + kapu |
| `after_plan_code` | `03a-write-code-plan.md:685–694` | a jóváhagyás után, a `phase-commit` include előtt | nincs |
| `before_plan_test` | `03b-write-test-plan.md:150` | a fogadó kapu (`:128–141`) után | nincs |
| `plan_test_review` | `03b-write-test-plan.md:729–760` | a gépi kapu (`--plan-only`, `:738`; `exit 1` ága `:744`) | önjavítás + kapu |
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
  mérve (2026-11-28, `./install.sh … --sdd-mode isolated`, a négy nyelvpár): 441 sor hu, 443 sor en
  projekt-nyelven (a prompt-nyelvtől függetlenül) — az en projekt-nyelven csak 2 sor tartalék: a `static-checks` hívása helyben cserélendő, új
  sor nélkül.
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
  viszi, a skill `templates/`-ét követve (`L31-D8`).

### 2.6 A dokumentáció (grep, 2026-11-28)

Lásd 9.

## 3. Döntések

**`L31-D1` — a `FAIL_FIXABLE` következménye az új pontokon: ahol a fázisnak ma is van javítási útja, oda megy;
máshol megállás** (`Q1`, a Felhasználó, 2026-11-28; mérés: 2.2).

| pont | `FAIL_FIXABLE` | `FAIL_FATAL` |
|---|---|---|
| `analyze_scan` | a 05 önjavító hurka: a tételek a hurok munkalistájába (`<példány>: <id>`), a hurok korlátjával (legfeljebb 3 kör) | megállás |
| `spec_review`, `plan_code_review`, `plan_test_review`, `implement_check` | a fázis maga javít, és újrafuttatja a pontot (`--only <példány>`), legfeljebb 3 kísérlet; utána megállás | megállás; **kivétel az `implement_check`** `--strict` nélkül (a 06, a quick-flow és a javító önellenőrzése): figyelmeztetés a záró üzenetben; a `small-change` `--strict`-tel hív: megállás; a fázis lezárható (a mai `exit 4`, `06-implement.md:374`; `Q12`); az ellenőrzés legközelebb csak a javító önellenőrzésében fut — a validálás `validate_scan`-je nem pótolja (a `06-implement.md:374` „a validálás újra futtatja” mondata pontatlan, a `P5` kijavítja); ha kell, a példány a `validate_scan`-re is köthető |
| minden `before_` / `after_` pont (a 01–08-ban és a 09-esek `before_` pontja), `after_cycle_open`, `before_deploy`, `after_deploy`, `doc_sync_scan` | megállás, ember dönt (mint a `before_validate` / `after_validate`-en) | megállás |
| a már futó hat pont | változatlan (a 09-es `after` pontokon figyelmeztetés) | változatlan |

Az `implement_check` hívónként (a mai szabályok szerint):

| hívó | `FAIL_FIXABLE` | `FAIL_FATAL` |
|---|---|---|
| a 06 és a quick-flow implementálása | a fázis javít, legfeljebb 3 kísérlet, utána megállás | figyelmeztetés |
| `small-change` (`--strict`) | megállás (a mai szabály, `small-change.md:105`) | megállás |
| a javító önellenőrzése (`fix-mode-implement.md:61`) | a 07 hurkán belül, mint ma | figyelmeztetés |

A fázis megállás-ágán az `after_<fázis>` `--stopped`-dal fut (minden `FAIL_*` csak figyelmeztetés), mint ma a
validate-ben és a 09-esekben. A `doc_sync_scan` szándékosan megállás: a 08 javítása ember vezette (DS10,
`08-doc-sync.md:741–749`).

**`L31-D2` — a `conventions.md` statikus táblája megszűnik; a helyén az `implement_check` pont** (`Q2`, a
Felhasználó, 2026-11-28). A gyors ellenőrzések (lint, típus-ellenőrzés, gyors titok-szkenner) a gyári `command`
plugin példányai az `implement_check` ponton; a pont ott fut, ahol ma a tábla (a 06-ban a PH1 tesztek után, a TB1
kapu előtt, `06-implement.md:362–374`), és ugyanezt hívja a `small-change` (`:99`), a quick-flow
implementálása (`:59`) és a javító önellenőrzése (`fix-mode-implement.md:61`). A `FAIL_FIXABLE` a fázis
önjavítása, a `small-change`-ben megállás (`L31-D1`, hívónként) — a viselkedés a mai táblával azonos. A `static-checks.py` megszűnik; a `conventions.md`-ben
nem marad plugin-tartalom. **Az `/as-project-setup static-checks` argumentum is megszűnik** (`Q11`, a Felhasználó,
2026-11-28): a `static-checks` a `product-text-check.py` `RETIRED`-jére kerül, és a négy helyen, ahol a termék
ajánlja (és az en párjuk): a `skills-hu/help.md:42` és a `lang/hu/conventions-redirect.md:14` szakasz-listájából
kimarad (a `plugins` nem a `conventions.md` szakasza, ott nem csere); a `skills-{hu,en}/00-project-setup.md:197`
szakasz-argumentumaiból a „a magból `static-checks`” és a statikus példa törölve (a `plugins` ott már áll); a
`lang/hu/env-readme.md:12` a `secret-exceptions`-t ajánlja (lent). A `00` (`:197` mellett) egy mondatot kap:
ismeretlen szakasz-szóra (és nem létező példányra) a válasz a szakaszok és a `plugins` listája; a
`static-checks`-re külön sor — a gyors ellenőrzések ma az `implement_check` `command` példányai:
`/as-project-setup plugins` (ma nincs ilyen szabály, a `:170` egy ismeretlen szót példány-névként is olvashat).
**A statikus kérdés két mellékfeladata** (`skills-hu/00-project-setup.md:74`; `Q17`, a Felhasználó, 2026-11-28):
a konfiguráció kötés-ellenőrzése egy `command` példány az `implement_check`-en (gyors) vagy a `validate_scan`-en,
a `plugins` beállításában kérdezve; a tesztkulcsok kivétel-listája (`.alespec-env/secret-exceptions.txt`)
**saját szakasz-szót kap: `/as-project-setup secret-exceptions`** (magyar álneve `titok-kivételek`) — a `00`
argumentum-listája (`:197`) felveszi, az álnév-listából (`:199`) a `statikus-ellenőrzések` = `static-checks`
törölve, a `titok-kivételek` = `secret-exceptions` felvéve; a `help.md` a `plugins` mellett, külön mondatban
sorolja (nem `conventions.md`-szakasz); a `conventions-redirect.md` nem veszi fel (ugyanezért); az
`env-readme.md:12` ezt ajánlja. Az első beállítás a kivétel-lista kérdését továbbra is felteszi (a mai `:74`
helyén, a mag-kérdések végén), a `secret-exceptions` szó ezt nyitja meg újra; a commit megállásakori kulcsonkénti
kérdés változatlan. Az `after_implement` ettől függetlenül a 06 végén fut (megállás-következménnyel).

**`L31-D3` — a régi projektek átvezetése automatikus** (`Q3`, a Felhasználó, 2026-11-28). A `conventions.md`
formátum-jelölője `7` (`doc_parsers.py` `CONVENTIONS_FORMAT`); a régebbi jelölőt a belépő megállítja (a mai
szabály). Az `/as-project-setup frissítés` a `## Statikus és biztonsági ellenőrzések` tábla minden sorából egy
gyári `command` példányt hoz létre az `implement_check` pontra (`.alespec-plugins/<NN>-<név>/config.json`, a sor
neve és szó szerinti parancsa, `priority` a sor sorrendjében), lefuttatja a `check`-jét, és törli a szakaszt —
egy jóváhagyással (a frissítés mai menete). Kimondottan üres tábla: csak a szakasz törlése. Az átvezetést a
`conventions-check.py upgrade --apply` végzi (ma csak az előző formátumról emel, `:98–137`; bővül a 6 → 7 lépéssel:
a tábla sorai → `.alespec-plugins/<NN>-<név>/config.json`, a szakasz törlése, a jelölő 7); a `frissítés` ág a
tervét mutatja (`upgrade` `--apply` nélkül), és egy jóváhagyás után futtatja. **A helyőrzők:** a `command`
plugin `cmd`-je két helyőrzőt kap — `{out_dir}` (a példány mappája) és `{cycle}` (a bemenet `cycle.id`-je; a
`small-change`-ben üres) —, mert ma egyiket sem helyettesíti be (`plugins/command/run.py`), a `static-checks.py`
viszont a `{round}`-ot és a `{cycle}`-t is (`:21–22`, `:168`); az átvezetés a `{round}`-ot `{out_dir}`-re írja át. Visszafelé kompatibilitás nincs: a régi
szakaszt a keret nem olvassa tovább.

**`L31-D4` — a quick-flow és a `small-change` csak az `implement_check`-et futtatja** (`Q4`, a Felhasználó,
2026-11-28) a validate-pontokon túl (azok a `validate-quick-flow`-ban már futnak). A többi pont csak a teljes
úton fut; a doksi mondata (`docs/hu/plugins.md:57`) erre a kivételre igazodik. A telepített `as-quick-flow`
legfeljebb 445 sor marad.

**`L31-D5` — a `before_deploy` / `after_deploy` csak a 09-es telepítésen fut** (`Q5`, a Felhasználó,
2026-11-28): a `before_deploy` a 3/a megerősítés után, a telepítő parancs előtt; az `after_deploy` a zöld
health-check után, a dev-teszt előtt (`09-merge-deploy-test.md:216–240`). A validálás próba-telepítése és dev
deployja nem futtat pontot. Következmény: `L31-D1` (megállás). **Telepítésenként fut** (`Q14`, a Felhasználó,
2026-11-28; a helye `Q16`, a Felhasználó, 2026-11-28). A mai 09-ben a dev-teszt bukása után nem a 09 telepít
újra, hanem a validálás hurka (`/as-validate … kör-mappa: dev-test`, `09-merge-deploy-test.md:315`, a
`validate-steps.md` próba- és dev deployjával), és a zöld hurok után a 09 „újra-deploy nélkül” megy tovább
(`:327`). Ezért: **a zöld hurok után — a „A dev-teszt bukása” lista 5. lépésében (`:327`), a `ds22` kapu után, a
3/e előtt — a 09 az `after_deploy`-t `--attempt <n>`-nel újrafuttatja a futó példány ellen** (új `attempt-NN/` almappa; a `before_deploy` itt nem fut, mert a 09 nem telepít) — így a
`zap` a javított változatot vizsgálja, a validálás érintetlen. A 09 saját újabb telepítése (a kézi út új
09-futása, `:365`) szintén új kísérlet mindkét ponton. A `--deploy-skip` ágon (`:206–214`) a 09 saját, kihagyott
telepítésénél a két pont nem fut; a zöld hurok utáni `after_deploy` viszont itt is fut, mert a hurok telepített
(„a kihagyás a hurokra nem vonatkozik”, `:214`) — ezen az ágon ez az első deploy-pont futás. **Az `n`** a dev-teszt
riport aktuális `## Kísérlet N` száma (a `run-tests.py --dev-test-attempt` nyitja; a hurok és a 09 újrafuttatása
is új blokkot nyit, `:304`), így a 09 minden telepítése és a zöld hurok utáni futás saját `attempt-NN/`-t kap
(a számozásban lehet rés).

**`L31-D6` — a `sonar-remote` nem töröl a szerveren; a doksi mondja ki a takarítást** (`Q6`, a Felhasználó,
2026-11-28). Indok: a törlés csak rendrakás (a ciklusonkénti projekt a listát és a tárhelyet növeli, fizetős
kiadásban a kódsor-licencet is), a működéshez nem kell, és a Felhasználó szerverén a tokennek nincs törlési joga
(2.4). A plugin viselkedése nem változik (`run.py:5`, `:561`); a `plugins.md` `sonar-remote` alfejezete kimondja,
hogy ciklusonként egy `<kulcs>-cycle-NN` projekt marad, és hogyan takarítható (kézzel, vagy a szerver adminjának
szabályával). A `list30-for-nextcycle` tétele ezzel lezárul.

**`L31-D7` — a `sonar-remote` a CI-ben Community szerveren a ciklus-projektet elemzi** (`Q7`, a Felhasználó,
2026-11-28). A plugin a CI-ben lekérdezi a szerver kiadását (`/api/navigation/global` → `edition`); ha
`community`, a PR-elemzés (`sonar.pullrequest.*`, `run.py:25–27`, `:61–62`) helyett a fejlesztő gépén használt
`<kulcs>-cycle-NN` projektet elemzi (a ciklus azonosítója a bemenet `cycle.id`-je; a `<kulcs>` a példány
`project_key`-e, a `SONAR_PROJECT_KEY` ezen az ágon nem számít — `Q15`, a Felhasználó, 2026-11-28); ha a projekt még nincs a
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

**`L31-D9` — a CI-ben az új pontok közül az `implement_check`, a `before_create_pr` és a `before_merge` fut**
(`Q9`, méréssel, 2026-11-28; a validálás javítása `Q13`, a Felhasználó, 2026-11-28). A CI a PR körét futtatja
(validálás + `after_merge`, 2.2), és benne a javító önellenőrzése (`fix-mode-implement.md:61`) a `L31-D2` óta az
`implement_check`-et hívja. A validálás mérése szerint ennél több is fut: a `ci-run-skill.sh` futtatja az
`as-create-pr`-t (`:151`, `:947`), így a 09a `before_create_pr`-je a CI-ben is lefut; a `ci-run-review-merge.sh` a
09b lépéseit vállaltan megkettőzi (CE11, `:72`, `:89–94`), és az `after_merge`-et maga hívja (`:376–387`,
`:1315`) — a `before_merge`-et ezért a CI-script is hívja, az `after_merge` párjaként: az előellenőrzés és a
ciklus feloldása után, a 09b 1. lépésének megfelelője (a fő ág behozása, a léptetés; `09b-merge.md:56`, `:69`)
előtt — a script nem olvaszt be (`:89–94`) —, `--no-model`-lel (mint az `after_merge`-et, `:376–387`); `exit 2`
→ a kör bukás-ága (`ce_fail`, `:485–518`: `after_merge` `--stopped`-dal), a pipeline piros. A pontos hely: a CE9
(`:1270`) után, közvetlenül a `ce4_merge_base` (`:1276`) előtt; a `--dry-run`-ban és a CE9 `done` / `failed` ágán
nem fut (mint az `after_merge`, `:376–379`). **Az előellenőrzés futásonként a saját
pontjaira** (`Q18`, a Felhasználó, 2026-11-28): a `ci-run-review-merge.sh` `--preflight`-ja (`:842`) a
validate-pontokat, az `implement_check`-et, a `before_merge`-et és az `after_merge`-et nézi (`CI_POINTS`,
`plugin-run.py:73`; ma csak az előellenőrzést szűri, `:484`); a `ci-run-skill.sh` (ma előellenőrzés nélkül) `main()`-je az
`as-create-pr`-nél az ágens indítása előtt (a `case "$skill"` `*)` ága, `:968–971`) futtatja: `plugin-run.py
--preflight --points before_create_pr,after_create_pr` (a kapcsoló ma is létezik, `:471`, `:484`); bukás →
`exit 2`, ágens nélkül. Így egy titkot kérő példány hiánya a saját futása drága ágens-része előtt
derül ki, és egy csak a PR-nyitáshoz kellő titok nem bukatja el a review kört.

**`L31-D10` — a kör tesztje `type: auto`** (`Q10`, a Felhasználó, 2026-11-28): T0 + T1 + T1′; a scriptek új ágai
(a pontok, az átvezetés, a három plugin, a `sonar-remote` Community-ága) T0-esetekkel. A végigfutás nem fut; a
fázis-promptok új hívási helyeit a T0 statikusan méri (E-próba: minden pont-hívás a fázis promptjában a
telepített fában).

**`L31-D11` — a pont-futtató a 27 új pontra** (a `L31-D1`–`D9` gépi oldala; mérés: 2.1). A `plugin_loader.py`
`IMPLEMENTED` a teljes katalógus; a takarítás (`teardown`) minden ponton futtatható, ahová a példány köti
(`TEARDOWN_IMPLEMENTED` megszűnik). A `plugin-run.py`-ban:
- **a pont mappája:** a 01–08. fázis pontjai (az `implement_check` és a `--round-dir`-es pontok kivételével)
  `<ciklus>/plugins/<pont>/<példány>/` — a fázis záró commitjával együtt kerül a gitbe; a három review-pont
  (`spec_review`, `plan_code_review`, `plan_test_review`) a `L31-D14` szerint
  `<ciklus>/plugins/<pont>/run-NN/attempt-NN/<példány>/`, minden hívás új `run-NN/`. **A `--round-dir`-es pontok
  mappája egységesen `<round-dir>/plugins/<pont>/<példány>/`** (mint ma a validate-pontoké; a `plugins/<pont>/`
  részt a futtató fűzi hozzá, `plugin-run.py:22`, `:125`): az `analyze_scan`
  `<ciklus>/analyze/iter-NN/plugins/analyze_scan/<példány>/` (`--round-dir` = az iteráció mappája); az
  `implement_check` a 06-ban és a quick-flow-ban `--round-dir <ciklus>/test-report/implement` →
  `…/implement/plugins/implement_check/<példány>/`, a javító önellenőrzésében
  `<kör>/self-check/plugins/implement_check/<példány>/`; a `small-change`-nek nincs ciklus-mappája, ott
  `--round-dir test-runs/small-change/<UTC>` → `test-runs/small-change/<UTC>/plugins/implement_check/<példány>/`
  (gitignore-olt, a mai `static` mappa helyén, `small-change.md:94–101`), a bemenet `cycle.id`-je `null`, a
  `base_commit` a fő ág;
- **a 09-es pontok** (a meglévő hármat is beleértve: `before_merge_deploy_test`, `before_deploy`, `after_deploy`,
  `after_merge_deploy_test`, `before_create_pr`, `after_create_pr`, `before_merge`, `after_merge`)
  **pontonként külön** mappába írnak: `<ciklus>/test-report/<fázis>/plugins/<pont>/<példány>/`, a git elől
  rejtve; az állapotfájl (`plugin-run.json`) is pontonként a `plugins/<pont>/`-ban. Ma a 09-es pont mappája
  pont nélküli (`plugin-run.py:131`), és ugyanide kerül az állapotfájl (`:68`): egy fázis második pontja a
  „már lefutott” (`plr_already_done`) választ kapná;
- **a kísérletek:** a fázison belüli javítható pontok (`spec_review`, `plan_code_review`, `plan_test_review`,
  `implement_check`) és a két telepítési pont (`before_deploy`, `after_deploy`, telepítésenként, `L31-D5`)
  újrafuttatása `--attempt <n>`-nel külön almappába (`attempt-NN/`), `--only <példány>`-nyal
  csak a bukott példány; ezeken a pontokon az első futás is az `attempt-01/`-be kerül, a `--attempt <n>` az
  `attempt-<n>/`-be; a „kész pont újrahívása a rögzített eredményt adja” szabály kísérletenként érvényes (a
  review-pontokon a `L31-D14` szerint futásonként új `run-NN/`);
- **a következmény** a `L31-D1` táblája szerint (`exit 1` = javítható tételek a négy fázison belüli ponton és az
  `analyze_scan`-en; `exit 2` = megállás; `--stopped`, a takarítás és az `implement_check` `FAIL_FATAL`-ja a 06-ban
  és a quick-flow-ban: figyelmeztetés, `exit 0` — a `small-change` a pontot `--strict` kapcsolóval hívja, így
  nála az `implement_check` `FAIL_FATAL`-ja `exit 2`, és a mai „nem nulla kód → STOP” szabálya megállít; a 06, a
  quick-flow és a javító önellenőrzése kapcsoló nélkül hív);
- a fázisok írási határa (`phase-commit.py:365`, `:403–409`) a pontok mappáit engedi; a stage-szabályok közül
  a `roadmap+design` (01, `:345–346`), a `roadmap` (`01-repair`, `:347–348`, a C ág `after_cycle_open`-je) és az
  `implement` (06, `:363–365`) felveszi a `<ciklus>/plugins/` mappát — ma ezek csak a saját fájljaikat stage-elik,
  így az `after_cycle_open` és a `before_implement` / `after_implement` kimenete commitolatlanul maradna.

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
   a központi CI-ben” (`:79`) mellett az `implement_check`, a `before_create_pr` és a `before_merge` a CI-ben; a
   deploy-pontok telepítésenként.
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
   számít. **A gépi oldal:** a mappa `<ciklus>/plugins/<pont>/run-NN/attempt-NN/<példány>/`; a review-pontokon a
   `plugin-run.py` külön kapcsoló nélkül a pont mappájában a következő szabad `run-NN/`-t nyitja (`--attempt n`
   a legutolsó `run-NN/`-n belül fut), a `--resume` a legutolsót folytatja.
3. **Az elfogadott review utáni zárásnál** (a belépő „Elfogadva” sora) a review-pont `FAIL_FIXABLE`-je
   **megállás**, nem javítás (a tartalom nem változhat, a `can-close` a javítást megtagadná); az elfogadott
   állapotot a `plugin-run.py` maga kérdezi le (`external-review-check.py status --phase <fázis>`), és elfogadott
   review mellett a `FAIL_FIXABLE` → `exit 2`; a teendő az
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
| `Q11` | (validálás, 3. lelet) Az `/as-project-setup static-checks` argumentum: megszűnik, vagy álnévként az `implement_check` példányait állítja be? | lezárva (2026-11-28) | megszűnik, `RETIRED`; a felsorolásokból kimarad, a beállítás `/as-project-setup plugins` (a pontos alak a 2. kör után, `Q17`) → `L31-D2`, `P3`, `E4` |
| `Q12` | (validálás, 9. lelet) Az `implement_check` `FAIL_FATAL`-ja (egy ellenőrzés el sem indul) megállítja-e a 06-ot? Ma az `exit 4` nem állítja meg. | lezárva (2026-11-28) | figyelmeztetés, a fázis lezárható (a `small-change`-ben megállás marad) → `L31-D1`, `L31-D11`, `E3` |
| `Q13` | (validálás, 11. lelet) A CI-ben a `before_create_pr` és a `before_merge` is lefut (a CI futtatja a 09a-t és megkettőzi a 09b-t): futtassa a CI is, vagy hagyja ki őket? | lezárva (2026-11-28) | a CI is futtatja; `CI_POINTS` + `--preflight` bővül → `L31-D9`, `P1`, `P5`, `E10` |
| `Q14` | (validálás, 12. lelet) A `before_deploy` / `after_deploy` a 09 újratelepítésekor újra fut, vagy ciklusonként egyszer? | lezárva (2026-11-28) | telepítésenként, `attempt-NN/`; a `--deploy-skip` ágon nem fut → `L31-D5`, `L31-D11`, `E17` |
| `Q15` | (validálás, 14. lelet) A `sonar-remote` Community-ágán a CI-ben a ciklus-projekt kulcsa a `project_key`-ből vagy a `SONAR_PROJECT_KEY`-ből képződjön? | lezárva (2026-11-28) | a példány `project_key`-éből → `L31-D7`, `E8` |
| `Q16` | (validálás 2. kör, 1. lelet) A dev-teszt bukása után a validálás hurka telepít újra, nem a 09: hogyan lássa a `zap` (`after_deploy`) a javított változatot? | lezárva (2026-11-28) | a zöld hurok után a 09 az `after_deploy`-t `--attempt`-tel újrafuttatja → `L31-D5`, `P5`, `E17` |
| `Q17` | (validálás 2. kör, 4. lelet) A statikus kérdés mellékfeladatai: hová kerül a tesztkulcsok kivétel-listájának kérdése (`plugins` ág / saját szakasz-szó / parancs nélkül)? | lezárva (2026-11-28) | saját szakasz-szó: `/as-project-setup secret-exceptions`; a kötés-ellenőrzés `command` példány → `L31-D2`, `P3`, 9. |
| `Q18` | (validálás 2. kör, 6. lelet) A `before_create_pr` előellenőrzése: a `ci-run-skill.sh` `as-create-pr` ága saját előellenőrzést kap, vagy a pont kimarad a `CI_POINTS`-ból? | lezárva (2026-11-28) | saját előellenőrzés a két create-pr pontra; a review kör a saját pontjait → `L31-D9`, `P1`, `P5`, `E10` |

## 5. Végrehajtási csomagok

| csomag | tartalom | döntés |
|---|---|---|
| `P1` | a pont-futtató és a betöltő: `IMPLEMENTED` a teljes katalógus, a takarítás minden ponton, a pontok mappái, a következmény-tábla (az `implement_check` `FAIL_FATAL`-ja figyelmeztetés; `--strict` a `small-change`-nek), `--attempt` (a deploy-pontokon is; az első futás `attempt-01/`), a `--round-dir`-es pontok egységes `plugins/<pont>/` mappája, az `--only` a javítható pontokon, `CI_POINTS` + `--preflight`; a 09-es pontok pontonkénti mappája és állapotfájlja; a `phase-commit.py` írási határa és a `roadmap+design` / `roadmap` / `implement` stage-szabálya; a review-pontok `run-NN/` mappái és az elfogadott review lekérdezése (`L31-D14`); a `CI_POINTS` bővítése (a `--preflight --points` ma is létezik); T0-esetek pontonként (mappa, következmény, `--stopped`, `--attempt`, `--strict`); a meglévő T0-esetek a pontonkénti 09-es mappára igazítva (`tests/lib/t0plugins.py:269–270`, `tests/lib/t0scripts.py:3531`) | D1, D5, D9, D11, D14 |
| `P2` | a közös blokk (`shared-{hu,en}/plugin-point.md`); a validate-pontok szövege ráhivatkozva | D12 |
| `P3` | a statikus tábla megszűnése: a `static-checks.py` törölve (a `product-text-check.py` `RETIRED`-jére indokkal), a 06 / `small-change` / quick-flow / `fix-mode-implement` az `implement_check`-et hívja; a `conventions.md` sablonjából a szakasz ki, a `00` kérdése a gyors ellenőrzésekre `command` példányokat hoz létre (az `implement_check`-re), a zárópont 4.a átírva; `conventions-change.md`, a `08` határvonala; `CONVENTIONS_FORMAT = 7`, az átvezetés a `conventions-check.py upgrade`-ben és az `/as-project-setup frissítés` ága (`L31-D3`); a `command` plugin `{out_dir}` / `{cycle}` helyőrzője (`run.py`, `setup_plugin.md`); a `small-change` hívása (`--round-dir test-runs/small-change/<UTC>`, `--strict`); a `ci-run-review-merge.sh` szakasz-ellenőrzése (`:824–832`, a `cirm_115`–`cirm_117` kulcsok) törölve; a maradékok: a `status-keys.json` `stc_*` kulcsai törölve (a `cv_static_checks` csak az átvezetésnek marad), a `tests/lib/t0plugins.py` `static-checks/implement-only` esete (`:386–419`) törölve (helyén az `E5` esetei), `doc_parsers.py:41`, `run-tests.py:2343`, `00-project-setup.md:74`, `:218`, a `ci-run-review-merge.sh:35` megjegyzése; a `tests/script-calls/baseline-*.txt` és a `tests/golden/manifest.txt` a `P11` `--level 0 --accept`-jével újraírva; az `/as-project-setup static-checks` argumentum megszűnése (`help.md` / `conventions-redirect.md`: kimarad; `00:197`: a magból törölve; `RETIRED`; a `00` ismeretlen szakasz-szóra adott válasza; `Q11`); az `/as-project-setup secret-exceptions` szakasz-szó (a `00` kérdése ide költözik; `help.md`, `00` listája, `env-readme.md:12`; `Q17`); a kötés-ellenőrzés kérdése a `plugins` beállításában; a quick-flow mérete ≤ 445 sor; T0-esetek (átvezetés: tábla → példányok; üres tábla; `{round}` → `{out_dir}`; a régi jelölő megállít) | D2, D3, D4 |
| `P4` | a 01–05 és a 08 fázis pontjai (hu + en): `after_cycle_open`, `before_`/`after_` minden fázisban, `spec_review`, `plan_code_review`, `plan_test_review`, `analyze_scan`, `doc_sync_scan`; a külső review-val való együttélés (`L31-D14`: a review-pontok `run-NN/` futásai, az elfogadás utáni megállás, az `after_` csak a valódi záráskor; a `plugin-run.py` ehhez tartozó részét a `P1` viszi; itt az `external-review-input.md` mondatai) | D1, D12, D14 |
| `P5` | a 06 és a 09-esek pontjai (hu + en): `before_implement`, `after_implement`, `before_merge_deploy_test`, `before_deploy`, `after_deploy` (a zöld dev-test hurok után az `after_deploy` újra, `--attempt`-tel; a `--deploy-skip` ágon nem), `before_create_pr`, `before_merge`; a `06-implement.md:374` pontatlan mondata (`L31-D1`); a `ci-run-review-merge.sh` a `before_merge`-et a fő ág behozása előtt, `--no-model`-lel hívja, `exit 2` → bukás-ág; a `ci-run-skill.sh` `as-create-pr` ágának előellenőrzése (`L31-D9`) | D1, D5, D9, D12 |
| `P6` | a `sonar-remote`: a kiadás lekérdezése, Community szerveren a CI-ben a ciklus-projekt (a kulcs a `project_key`-ből; hiányában alap-scan); T0-eset csonk-szerverrel (`community` / `developer`) | D7 |
| `P7` | `gitleaks` gyári plugin (kód, `setup_plugin.md`, leírás, `install-plugin` listája, önteszt, T0 hamis futtatóval) | D8 |
| `P8` | `trivy-fs` gyári plugin (ugyanígy) | D8 |
| `P9` | `zap` gyári plugin (ugyanígy; a `target_url` `check`-je) | D8 |
| `P10` | a dokumentáció (9., hu + en): a pont-referencia (33 pont) és a pont-specifikus szakaszok a `plugins.md`-ben, a fázisokat leíró oldalak bővítése (`L31-D13` 1–3.), a `sonar-remote` takarításának mondata (`L31-D6`); a `docs-tree-check.py` `DG14` szabálya (`L31-D13` 4.) | D13, mind |
| `P11` | zárás: a meta-prompt („A promptok aktuális állapota”, a script-tábla), az `ale-spec-directory-structure.md`, a referencia-jegyzék (`--level 0 --accept`), a záró teszt | mind |

## 6. Elfogadási próbák

| # | próba | eldönti |
|---|---|---|
| `E1` | `python3 prompts/scripts/plugin_loader.py catalog` — mind a 33 pont `✓`; egy nem futó pontra kötött példány figyelmeztetése nem jön elő | D11 |
| `E2` | T0: pontonként egy-egy eset a pont mappájára és következményére (`PASS`, `FAIL_FIXABLE`, `FAIL_FATAL`, `--stopped`) a `L31-D1` táblája szerint; egy 09-es fázis két pontja egymás után fut, mindkettő a saját mappájába, a második nem kapja a `plr_already_done`-t; a `01` és a `06` záró commitja (`phase-commit.py` stage-listája) tartalmazza a pont mappáját; egy `small-change`-es `implement_check` a `test-runs/small-change/<UTC>/plugins/implement_check/<példány>/`-ba fut; az `analyze_scan` az `iter-NN/plugins/analyze_scan/`-ba | D1, D11 |
| `E3` | T0: `implement_check` `FAIL_FIXABLE` → `exit 1`; `--attempt 2 --only <példány>` új almappába fut, a többi példány nem fut újra; `FAIL_FATAL` → figyelmeztetés (`exit 0`); ugyanez `--strict`-tel → `exit 2` | D1, D11 |
| `E4` | `grep -rn 'static-checks' prompts/ install.sh install.ps1 docs/` — találat csak a `product-text-check.py` `RETIRED` sorában és a `skills-{hu,en}/00-project-setup.md` „megszűnt szakasz-szó” mondatában; a telepített `as-help`, `as-project-setup` és az `.alespec-env/README.md` tartalmazza a `secret-exceptions` szakasz-szót, az `env-readme` nem tartalmazza a `/as-project-setup static-checks`-et; a `product-text-check.py --check` zöld | D2 |
| `E5` | T0: egy 6-os jelölőjű `conventions.md` két sorral → a belépő megállít; a `conventions-check.py upgrade --apply` két `command` példányt hoz létre az `implement_check`-re, a szakasz törölve, a jelölő 7; egy `{round}`-os sor parancsa `{out_dir}`-rel kerül át, és a `command` plugin behelyettesíti; üres táblánál csak a szakasz törlődik | D3 |
| `E6` | a telepített `as-quick-flow/SKILL.md` ≤ 445 sor a négy nyelvpáron (prompt-nyelv × projekt-nyelv) | D4 |
| `E7` | T0: minden új pont hívása (`plugin-run.py --point <pont>`) szerepel a fázisa telepített skilljében (hu és en), a `--stopped` ág az `after_` pontoknál | D12 |
| `E8` | T0: a `sonar-remote` csonk-szerverrel — `community` kiadásnál a CI-ben `<project_key>-cycle-NN` kulcs (egy eltérő `SONAR_PROJECT_KEY` mellett is), PR-kapcsoló nélkül; `developer` kiadásnál PR-elemzés | D7 |
| `E9` | a három új plugin: `plugin_loader.py validate` és `selftest` zöld; T0 hamis konténer-futtatóval: találat → `FAIL_FIXABLE` stabil `id`-vel, tiszta → `PASS`, nincs futtató → `FAIL_FATAL`; a `zap` üres `target_url`-lel `FAIL_FATAL` | D8 |
| `E10` | `ci-run-review-merge.sh --preflight` az `implement_check` példányait is ellenőrzi (T1); egy 7-es jelölőjű, statikus szakasz nélküli `conventions.md`-vel a `--preflight` zöld; a `before_merge` példányainak `check`-je is lefut, a `before_create_pr`-éi nem; a `ci-run-review-merge.sh` a `before_merge`-et a fő ág behozása előtt hívja, és `exit 2`-jére a kör a bukás-ágon zár; a `--dry-run` nem hívja a `before_merge`-et; a `ci-run-skill.sh as-create-pr` előellenőrzése a `before_create_pr` / `after_create_pr` példányait nézi, egy hiányzó titoknál az ágens indítása előtt megáll | D2, D9 |
| `E11` | `lang-parity-check.py --strict`, `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check` zöld | 9. |
| `E12` | a záró teszt (`--auto --plan`) zöld | D10 |
| `E13` | `docs-tree-check.py` `DG14`: a `POINTS` mind a 33 neve a `plugins.md` pont-referenciájában, mindkét nyelven; egy kitörölt sor (próba a scratchpadben) `DG14`-hibát ad; a táblában minden sorban kitöltött a hely, a két következmény, a mappa, a quick-flow és a CI oszlop | D13 |
| `E14` | T0: egy elfogadott review-t jelző kivonat mellett a `spec_review` `FAIL_FIXABLE` → `exit 2` (nem `1`); a `spec_review` második futása új `run-NN/` almappába kerül; az `after_spec` hívása a 02 telepített skilljében a záró commit előtt áll, és az `external-review-input.md` „Nyitott tétel” ágán nincs | D14 |
| `E15` | a telepített `as-validate` és `as-validate-quick-flow` skillben nincs `before_deploy` / `after_deploy` (`grep`); a telepített `as-quick-flow` és `as-small-change` `plugin-run.py --point` hívásai közül csak az `implement_check` (és a validate-pontok); a `small-change` hívásában `--strict` áll | D4, D5 |
| `E16` | a `docs/{hu,en}/plugins.md` `sonar-remote` alfejezete kimondja, hogy ciklusonként egy `<kulcs>-cycle-NN` projekt marad, és a takarítás kézi vagy a szerver adminjának szabálya (`grep` a két mondatra) | D6 |
| `E17` | T0: a `before_deploy` / `after_deploy` `--attempt 2`-vel új `attempt-NN/` almappába fut, és nem a rögzített eredményt adja; a telepített 09-es skillben a zöld dev-test hurok ágán (`:327`, a 3/e előtt) áll egy `after_deploy --attempt` hívás; a `--deploy-skip` ág 3/b-jén nincs deploy-pont hívás, a zöld hurok ágán igen; egy második 09-futás `--attempt <N>`-nel új almappába fut | D5, D11 |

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

- 2026-11-28 — **beolvasztva a `main`-be** (`can-merge` zöld; `--no-ff`). Kiadás most nincs (a Felhasználó döntése).
- 2026-11-28 — **a záró keret-teszt zöld:** `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list31.md` → `tests/results/20261128T215007Z-auto` (`type: auto`; T0 + T1 + T1′, 928 pass · 0 fail · 0 skip, 13,4 perc, tiszta munkafán, a `2a49868` commiton; `E12`). Minden C-tétel kész; a kör `Végrehajtás kész`. A következő lépés: `/asdev-merge-and-release improve-list31`.
- 2026-11-28 — `P11` kész: a meta-prompt („A promptok aktuális állapota”: a kör összefoglalója és tanulsága; a script-tábla `plugin_loader.py` / `plugin-run.py` / `secrets_env.py` sora, a `static-checks.py` sora ki; a közös blokkok táblája a `plugin-point.md`-vel; a `00` és az `as-small-change` sora), az `ale-spec-directory-structure.md` (a `static-checks.py` sora ki, a `plugin_loader.py` / `plugin-run.py` / `secrets_env.py` / `docs-tree-check.py` (`DG14`) sora, a gyári pluginok táblája a három újjal, a `command` és a `sonar-remote` sora). **A referencia-jegyzék** (`tests/golden/manifest.txt`) a `--type auto --level 0 --accept`-tel újraírva — 144 kombináció, mind változott: a megváltozott és törölt scriptek (`plugin-run.py`, `plugin_loader.py`, `phase-commit.py`, `conventions-check.py`, `doc_parsers.py`, `docs-tree-check.py`, a `static-checks.py` törlése), a nyelvi tábla, a fázis-skillek pont-szakaszai, a `plugin-point` blokk, a gyári pluginok (`command`, `sonar-remote` új verziója) és a CI-scriptek. **A script-hívás baseline-ok** (`tests/script-calls/baseline-{hu-hu,en-hu}.txt`) nem a `--accept` írja, hanem a `tests/script_calls.py record` — azzal újrarögzítve; a különbség a `static-checks.py` eltűnésén és a 7-es formátumon túl régebbi eltéréseket is mutatott (az `external-review-check.py` és a `phase-commit.py` `external-review` fázisa a `list28` óta hiányzott belőlük). Próbák: a T0 elfogadó futása `144 pass` (`tests/results/20261128T214713Z-dev`); paritás (`--strict` is), doksi-fa, termék-szöveg zöld (`E11`).
- 2026-11-28 — `P10` kész: a `plugins.md` (hu + en) „A pontok” szakasza újraírva — a fázis-ábra `★` nélkül (a 06 sora javítva: az `implement_check` a fázis tesztjei után, egyszer fut, nem taskonként), a quick-flow / `small-change` mondata, **a pont-referencia mind a 32 pontról** (`<a id="point-reference"></a>`; fázis, mikor fut, a két következmény, a mappa, quick-flow, CI, példa), a külső review alatti viselkedés, a „még nem fut” figyelmeztetés ki; „A pontok a központi CI-ben” (a `before_merge`, az `implement_check`, a create-pr pontok, az előellenőrzés futásonként, a folyamatábra a `before_merge`-dzsel); a teljes következmény-tábla és a megállás-ág; az `out_dir` csoportonként (`run-NN/`, `attempt-NN/`); a takarítás minden ponton; az `--attempt` és a ciklus-szintű pont példája; a kilépő kód 1 a javítható pontokon; a plugin-fa és a `catalog` példája valódi kimenetből; a `command` alfejezete az `implement_check`-kel és a két helyőrzővel. A fázisokat leíró oldalak (egy alágenssel, a tényeket átadva, utána szúrópróbával ellenőrizve): `full-flow.md` (új „A plugin-pontok fázisonként” szakasz, a külső review), `process-diagram.md` (egy bekezdés és link — az ábra nem bírja), `self-healing-loops.md` (`analyze_scan`, a kísérletes pontok, az `after_deploy` a zöld hurok után), `lightweight-flow.md`, `skills-and-agents.md` (13 skill-sor és a két külső review sor), `cycle-artifacts.md`, `quality-gates.md`, `centralized-ci.md` (a CI pontjai, a `before_merge` lépés-sora, a create-pr előellenőrzés), `troubleshooting.md` (a „még nincs megvalósítva” sor ki, öt új sor), `installation.md`, a négy nyitólap (11 gyári plugin, a pont-referencia). **A mérés közben kiderült, és javítva:** a `00` skill (hu + en) még a „csak megvalósított pontot kínálsz” szabályt és a „még nem fut” jelölést írta (a `P1` termék-következménye) — most a katalógus bármelyik pontja, a pont-referencia linkjével; az `as-plugin-agent-low/-medium/-high` `called_by`-ja (hu + en) és a `skills-and-agents.md` hívó-cellája a pontokat hívó minden skillre bővült (egy `agent` példány most bármelyik pontra köthető; az ágens-szerződés naprakész). A `docs-tree-check.py` `DG14` szabálya (a `POINTS` a forrásból, import nélkül; hiányzó, katalóguson kívüli és rossz sorrendű név, üres oszlop), a `framework-development.md` ellenőrzés-táblájában is. Próbák: T0 `docs-tree-check/point-reference` (E13: a valódi fa másolatán nincs `DG14`, egy törölt sor, egy kiürített mappa-cella és egy idegen név mindkét nyelven `DG14`), egy kézi negatív próba a scratchpadben; doksi-fa, paritás, termék-szöveg zöld.
- 2026-11-28 — `P9` kész: a `zap` gyári plugin (konténerből, `after_deploy` 10): `zap-baseline.py -t <cél> -J zap.json -I` egy ideiglenes, mindenki által írható munkamappába (a ZAP a konténerben saját felhasználóként ír), a riport másolata a példány mappájába; üres `target_url`-lel a `check` és a futás `FAIL_FATAL`; a `network` alapból `host` (helyi célhoz). **Eltérés a listától:** a ZAP baseline szabályfájl nélkül minden szabályt `WARN`-nak vesz, így a „`FAIL` szintű szabály” csak egy szabályfájllal lenne valaha tétel — ezért a `FAIL` szint: a `rules_file` `FAIL` sora vagy a kimenet `FAIL-NEW` / `FAIL-INPROG` sora, **vagy** a `fail_risk` (alap `high`) feletti kockázat; `fail_risk: none` = csak a szabályfájl; az `IGNORE` sor soha nem tétel. Stabil `id` `zap:<szabály-azonosító>`. A doksi: a `plugins.md` táblája és alfejezete (hu + en). Próbák: `validate` / `selftest` zöld (a cél nélküli önteszt csak figyelmeztet); T0 `zap/scan` (`tests/lib/t0plugins_zap.py`: cél nélkül `FAIL_FATAL`, a `high` riasztás és a `FAIL-NEW` szabály tétel, a pont megáll, `fail_risk: none`, tiszta → `PASS`, futtató nélkül `FAIL_FATAL`); egy valódi `podman` futás egy helyi HTTP-szerver ellen két riasztást adott (`fail_risk: medium`); paritás, doksi-fa, termék-szöveg zöld.
- 2026-11-28 — `P8` kész: a `trivy-fs` gyári plugin (konténerből, `validate_scan` 40): `trivy fs --scanners vuln --format json`, a lock-fájlokból; tétel a `threshold` (alap `high`) fölötti, alapból csak a javított verzióval bíró sebezhetőség (`ignore_unfixed: true`; a többi a riportban), stabil `id` `trivy:<CVE>:<csomag>:<lock-fájl>` (a telepített verziótól független); a sebezhetőségi adatbázis egy nevesített konténer-kötetben (`cache_volume`, alap `alespec-trivy-cache`) — ez a beállítás a listában nem állt, a futásonkénti letöltés elkerülésére került be. A doksi: a `plugins.md` táblája és alfejezete (hu + en), a `00` ajánló kérdése. Próbák: `validate` / `selftest` zöld; T0 `trivy-fs/scan` (`tests/lib/t0plugins_trivy_fs.py`: a tétel stabil `id`-je a verzió változásakor is, a nem-tételek a riportban, `ignore_unfixed: false`, tiszta → `PASS`, olvashatatlan riport és futtató nélkül → `FAIL_FATAL`); egy valódi `podman` futás egy `lodash 4.17.15`-ös `package-lock.json`-ra négy tételt adott; paritás, doksi-fa, termék-szöveg zöld.
- 2026-11-28 — `P7` kész: a `gitleaks` gyári plugin (`plugin.json`, `run.py`, `setup_plugin.md`; konténerből, `validate_scan` 25): két scan — a munkafa (`gitleaks dir`) és a ciklus commitjai (`gitleaks git --log-opts <alap>..<fej>`) —; tétel minden találat, az `instructions` a titok eltávolítása és cseréje; stabil `id` `gitleaks:<szabály>:<fájl>:<ujjlenyomat>`, az ujjlenyomat a titok sha1-e, így a munkafa és a commit ugyanazon titka egy tétel. **A mérés közben kiderült, és a pluginban kezelve:** a `--redact` a `Secret` mezőt kitakarná (két titok egy fájlban ugyanazt az `id`-t kapná), redakció nélkül viszont a titok a commitolt kör-mappába kerülne — ezért a nyers riport egy ideiglenes, a projekten kívüli mappába megy, és csak a titok nélküli másolata marad; a `gitleaks dir` a gitignore-olt fájlokat is nézi (a projekt `.alespec-secrets/`-ét is), ezért a munkafa-találatok a `git ls-files --cached --others --exclude-standard` fájljaira szűkülnek. A doksi: a `plugins.md` gyári-plugin táblája és alfejezete (hu + en); a `00` validálási ajánló kérdése a `gitleaks`-szel. A `install-plugin` a `prompts/plugins/` mappáit sorolja, külön lista nincs. Próbák: `plugin_loader.py validate` / `selftest` zöld; T0 `gitleaks/scan` (`tests/lib/t0plugins_gitleaks.py`, egy általános hamis konténer-futtatóval, amelyet a `trivy-fs` és a `zap` is használ: két kör, stabil `id`, a gitignore-olt találat kimarad, a titok sehol, tiszta → `PASS`, olvashatatlan riport és futtató nélkül → `FAIL_FATAL`); egy valódi `podman` futás egy scratch-projekten (a munkafa és a commit titka egy tétel, a `.alespec-secrets/` kimarad); paritás, doksi-fa, termék-szöveg zöld.
- 2026-11-28 — `P6` kész: a `sonar-remote` (1.1.0) a CI-ben előbb lekérdezi a szerver kiadását (`/api/navigation/global`, `edition`); `community`-nél a PR-elemzés helyett a ciklus-projektet elemzi — a kulcs a példány `project_key`-éből `<project_key>-cycle-NN` (a `SONAR_PROJECT_KEY` ezen az ágon nem számít), hiányzó projektnél alap-scan, a `probe` nem szigorú —, és a válasz `message`-e kimondja („Community edition: cycle project analysis instead of pull request analysis”); fizetős vagy ismeretlen kiadásnál a PR-elemzés marad. A plugin szövege kimondja, hogy a ciklus-projekteket nem törli. A doksi (hu + en): a `plugins.md` `sonar-remote` alfejezete (a ciklus-projektek megmaradnak, a takarítás kézi vagy a szerver adminjának szabálya — `E16`; a `project_key` sora), a Sonar közös részének CI-pontja, a `centralized-ci.md` `exit 4`-es mondata a Community-ágra írva (`L31-D6`, `L31-D7`). A `list30-for-nextcycle` tétele ezzel lezárul — a lezárt kör fájljához nem nyúltam. Próbák: T0 `sonar-remote/ci-community` (E8: `community` → `filekey-cycle-01` egy eltérő `SONAR_PROJECT_KEY` mellett, alap-scan, PR-kapcsoló nélkül; `developer` → PR-elemzés), a csonk-szerver a `/api/navigation/global` végponttal; minden sonar-eset zöld; paritás, doksi-fa, termék-szöveg zöld.
- 2026-11-28 — `P5` kész: a 06 (hu + en) „Plugin-pontok” szakasza (`before_implement` az első task előtt, az `implement_check` hivatkozással, `after_implement` a státuszírás előtt, a megállás-ág `--stopped`-dal), a kimerítő megállási lista (IM1) az „egy plugin-pont megállít” esettel ötre bővült; a 09 (`before_merge_deploy_test` most; `before_deploy` a 3/b kísérlet-blokkja után, a deploy előtt, `after_deploy` a 3/c zöld health-checkje után — mindkettő `--attempt <N>`-nel, a dev-teszt riport `## Kísérlet N`-jéből —; a zöld hurok után a 3/e előtt még egy `after_deploy`, `before_deploy` nélkül; a `--deploy-skip` ág mondata; a deploy-pont megállása a *Megállás* 4–6. lépésével, hibaleírás nélkül); a 09a (`before_create_pr`) és a 09b (`before_merge`) szakasza; a három 09-es skill frontmatter-sora; a `06-implement.md` pontatlan „a validálás újra futtatja” mondata a `P3`-ban már kikerült. A CI: a `ci-run-review-merge.sh` `before_merge_point`-ja a CE9 után, a `ce4_merge_base` előtt, `--no-model`-lel, `exit 2` → `ce_fail 2` (az `after_merge` `--stopped`), a `--dry-run` és a CE9 `done` / `failed` ága nem hívja, a dry-run terv-sora (`cirm_192`) is említi; a `ci-run-skill.sh` az `as-create-pr`-nél az ágens előtt `plugin-run.py --preflight --points before_create_pr,after_create_pr`, bukásra `exit 2`. Próbák: T0 `ci-run-review-merge/preflight-points` és `before-merge` (E10; a CI-esetek `conventions.md`-jéből a statikus szakasz kikerült), a `ci-run-skill/no-merge-skill` a create-pr előellenőrzéssel, `plugin-run/phase-calls` (E7, E14 statikus része, E15, E17 statikus része: a telepített hu-hu és en-en fában minden pont hívása a fázisa skilljében; az `after_cycle_open`-nek nincs megállás-ága, ezért ott `--stopped` sincs); quick-flow 440 / 442 sor; paritás, doksi-fa, termék-szöveg zöld. A `D9` / `D13` doksi-sorai a `P10`-ben.
- 2026-11-28 — `P4` kész: a 01, 02, 03a, 03b, 04, 05 és 08 skill (hu + en) egy-egy „Plugin-pontok” szakaszt kapott az előfeltételek után (a `before_` pont azonnal, a fázison belüli pont a helyén, az `after_` a megerősítés után, a státuszírás és a záró commit előtt; a megállás-ág `--stopped`-dal; a `plugin-point` blokk igény szerint), és a lépéseknél egy-egy hivatkozó sort (01: az A / B / C mód zárása előtt; 02: a minőségellenőrzés és a megerősítés; 03a / 03b: a mechanikus kapu `0`-ja és a megerősítés; 04: a megerősítés; 05: a hurok 0. lépése, a PASS és a FAIL ág záró commitja; 08: a DS22 magkapu után és a záró commit előtt); az `external-review-input.md` (hu + en) egy bekezdést a pontok és a külső review együttéléséről. **A mérés közben kiderült, és a futtatóban javítva:** egy megállással (`exit 2`) zárt pont újrahívása — a teendő elvégzése után — a rögzített megállást adta volna (a ciklus-szintű pontok mappája állandó), és a megállás-ágon `--stopped`-dal futott `after_` pont a valódi záráskor a figyelmeztető eredményt; mindkettő most újra fut (`plr_rerun_after_stop`, az állapotfájl `exit` mezője), a zöld pont újrahívása változatlanul a rögzített eredmény. Próbák: a `plugin-run/points-folders` T0-eset a két újrafuttatással bővült, a plugin-run esetek zöldek; a telepített hét skill (hu-hu, en-en) minden pontjának `plugin-run.py --point` hívása megvan; paritás, doksi-fa, termék-szöveg zöld. A `D13` / `D14` doksi-sorai a `P10`-ben.
- 2026-11-28 — `P3` kész: a `static-checks.py` törölve (a `product-text-check.py` `RETIRED`-jén a `static-checks` minta, indokkal), a `stc_*` és a `cirm_115`–`117` kulcsok és a CI szakasz-ellenőrzése törölve; a 06 / `small-change` (`--strict`, `--round-dir test-runs/small-change/<UTC>`) / quick-flow (helyben, új sor nélkül; a `plugin-point` blokk egy sorban, a mondat végén) / a javító önellenőrzése az `implement_check`-et hívja; a `conventions.md` sablonjából a szakasz ki, a jelölő 7 (`CONVENTIONS_FORMAT = 7`); a `conventions-check.py upgrade` a 6 → 7 lépéssel (a sorokból `command` példány az `implement_check`-re, `{round}` → `{out_dir}`, a `plugin:` sor kimarad figyelmeztetéssel, a szakasz törlése, a `--check` parancsok kiírva); a `00`: a gyors ellenőrzések `command` példányok, a tesztkulcsok kivétel-listája saját kérdés és `secret-exceptions` / `titok-kivételek` szakasz-szó, az ismeretlen szakasz-szó válasza, a kötés-ellenőrzés a pluginok első futásában, a `frissítés` 7-es tétele, a zárópont 4.a; a `command` plugin `{out_dir}` / `{cycle}` helyőrzője (1.1.0; a stabil `id` a behelyettesítés előtti parancsból, mert az `{out_dir}` körönként változik). **Eltérések:** a javító önellenőrzése `--no-model`-lel hív (alágensből nem hívható `mcp` / `agent` példány), és ugyanabban a körben az újrafuttatás `--attempt <n>`; a `command` kód alapból nem települ (`DEFAULT_PLUGINS` változatlan), ezért a `00` és a `frissítés` hiányzó kódnál a `check` utasítását (`install-plugin`) adja tovább. A `D2` / `D3` doksi-sorai itt (`conventions.md`, `quality-gates.md`, `upgrade.md`, `troubleshooting.md`, `routes.md`, `lightweight-flow.md`, `alespec-sdlc.md`, `self-healing-loops.md`, `centralized-ci.md`, `skills-and-agents.md`, a nyitólapok script-száma: 50 / 40), mindkét nyelven; a `plugins.md#point-reference` horgony a `P10`-ig `#anchors`. A tárolt T0-állapot (`tests/t0-data/after-03b-hu/conventions.md`) a scripttel 7-esre vezetve; a válaszlapok szövege igazítva. Próbák: T0 `conventions-check/upgrade-7` (E5), a `--format-only` a 6-ost is régiként, a CI-, plugin-, factory-, main-ahead-esetek zöldek; `E4` grep: csak a `RETIRED` sor és a `00` „megszűnt szakasz-szó” mondata, a telepített `as-help`, `as-project-setup` és `.alespec-env/README.md` a `secret-exceptions`-t hordozza; `E6` quick-flow 440 / 442 sor a négy nyelvpáron; paritás, doksi-fa, termék-szöveg zöld.
- 2026-11-28 — `P2` kész: a közös `shared-{hu,en}/plugin-point.md` (a hívás alakja, a négy kilépő kód, a kísérletek, a modell-hívás és a `--resume`, az `instructions` mint adat, a megszakadás) **igény szerint betöltött blokk** (`INCLUDE-ON-DEMAND`): a skill egy sort kap, a blokk a telepítéskor az `alespec-blocks/plugin-point.md`-be kerül — így a fázisok egy-egy sorral hivatkoznak rá, és a 445 soros quick-flow sem nő tőle. A validate-pontok szövege (`validate-steps.md` 2/a `exit 3` és az utasítás bekezdése, `validate-round.md` 0/c, `validate-loop.md` a vége) rá hivatkozik; a sor a `07-validate` és a `validate-quick-flow` skillben. Próbák: telepítés (a blokk-fájl megvan, a két skill hivatkozik rá), paritás (`--strict` is), doksi-fa, termék-szöveg zöld.
- 2026-11-28 — `P1` kész: a `plugin_loader.py` `IMPLEMENTED` / `TEARDOWN_IMPLEMENTED` megszűnt (minden pont fut, a takarítás is; a „még nincs megvalósítva” figyelmeztetés és a plugin-fa „még nem fut” jelölése ki); a `plugin-run.py` pontonkénti mappái, a következmény-tábla, az `--attempt` / `--only` / `--strict`, a review-pontok `run-NN/`-je, a 09-es pontok pontonkénti mappája és állapotfájlja, `CI_POINTS` bővítve; a `phase-commit.py` `roadmap+design` / `01-repair` / `implement` stage-szabálya a `<ciklus>/plugins/`-szal. **A mérés eltért a listától:** a katalógus **32** pontból áll, nem 33-ból (a `POINTS` fázisonként 1+3+3+3+2+3+3+3+3+4+2+2), így az új pont 26 — a próbák és a doksi 32-vel dolgoznak. Az `implement_check` első futása a kísérlet-szabály szerint (`L31-D11`) az `attempt-01/`-be kerül, a `small-change`-ben is (`…/plugins/implement_check/attempt-01/<példány>/`; az `E2` szövege ezt az almappát nem írja). Az elfogadott review-t a `plugin-run.py` a kivonat-fájlokból olvassa (az `external-review-check.py` olvasójával, szolgáltató-hívás nélkül), nem a `status` móddal — az a szolgáltatót hívná. A `D11` doksi-sorai a `P10`-ben. Próbák: T0 új esetek `plugin-run/points-folders` (E2), `implement-check-attempts` (E3), `review-runs` (E14 gépi része), `deploy-attempts` (E17 gépi része), a `catalog-and-tree` a 32 ✓-ra (E1); a meglévő 09-es esetek (`no-model`, a CI `after-merge`, a `notify-plugins` útja) a pontonkénti mappára igazítva; a plugin-, jira-, webhook-, sonar-, CI- és phase-commit-esetek zöldek; paritás, doksi-fa, termék-szöveg zöld.
- 2026-11-28 — validálás, 3. kör: 9 lelet, mind javítva (a zöld hurok utáni `after_deploy` pontos helye, a `--deploy-skip` ág, a deploy-pontok `--attempt` száma a `## Kísérlet N`-ből, a CI `before_merge` helye a `ce4_merge_base` előtt és a `--dry-run`, a `ci-run-skill.sh` előellenőrzésének helye, az `E4`, a `secret-exceptions` álneve és listái, a 9. szakasz szakasz-szó listái, a `L31-D1` `FAIL_FATAL`-oszlopa); döntést igénylő lelet nem maradt.
- 2026-11-28 — validálás, 2. kör: 11 lelet — 8 javítva (a `small-change` `--strict` kapcsolója, a `Q12` kivételének indoka, a `Q11` cseréjének pontos alakja és az ismeretlen szakasz-szó válasza, a `before_merge` helye és kimenete a CI-ben, a review-pontok és a `--round-dir`-es pontok mappája, az első kísérlet `attempt-01/`, két meglévő T0-eset, a quick-flow mérete nyelvpáronként); 3 kérdésből döntés: `Q16` (a zöld dev-test hurok után az `after_deploy` újra), `Q17` (`/as-project-setup secret-exceptions`), `Q18` (a `ci-run-skill.sh` saját előellenőrzése a create-pr pontokra).
- 2026-11-28 — validálás (`improve-list31-validation.md`): 18 lelet — 13 javítva a listában (a 09-es pontok pontonkénti mappája, a CI szakasz-ellenőrzése, a `static-checks` maradékai, a `{out_dir}` / `{cycle}` helyőrző, az átvezető script, a `small-change` mappája és szabálya, a stage-szabályok, a review-pontok `run-NN/` gépi oldala, a 2. szakasz sorszámai és mérete, a Dokumentáció szakasz, az `E15`–`E16` próba, a próbák sorrendje és a `-tasks.md` E-sorai); 5 kérdésből döntés: `Q11` (a `static-checks` argumentum megszűnik), `Q12` (az `implement_check` `FAIL_FATAL`-ja figyelmeztetés), `Q13` (a CI a `before_create_pr`-t és a `before_merge`-et is futtatja), `Q14` (a deploy-pontok telepítésenként, `E17`), `Q15` (a Sonar Community-kulcsa a `project_key`-ből).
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
| `docs/{hu,en}/plugins.md` | „A pont következménye” (`:99`), „Az `out_dir`” (`:163`), „A három művelet” (`:181`), a plugin-fa és a `catalog` (`:322–356`), „Az `after_merge` a központi CI-ben” (`:79`) | a teljes következmény-tábla, minden pont mappája, az `attempt-NN/` és a `run-NN/` (a review-pontok), takarítás minden ponton, a példák az új állapottal, az `implement_check`, a `before_create_pr` és a `before_merge` a CI-ben | D13 2., D1, D9, D11 |
| `docs/{hu,en}/plugins.md` | „A gyári pluginok” (`:372`), `command` (`:563–567`: „Az `implement` fázis gyors ellenőrzései még a `conventions.md` statikus táblájában állnak”), `sonar-remote` (`:424`) | három új alfejezet (`gitleaks`, `trivy-fs`, `zap`); a `command` a lint példájával az `implement_check`-en; a `sonar-remote`: a ciklus-projektek megmaradnak és a kézi takarítás, a CI Community szerveren | D2, D6, D7, D8 |
| `docs/{hu,en}/full-flow.md` | a fázisok leírása (10 fázis-említés) | fázisonként a pontok, link a pont-referenciára | D13 3. |
| `docs/{hu,en}/process-diagram.md` | a részletes ábra | a pontok az ábrán (vagy egy mondat + link, ha az ábra nem bírja) | D13 3. |
| `docs/{hu,en}/plugins.md`, a külső review leírása (`skills-and-agents.md` a két skill sora, `full-flow.md`) | a pont-referencia a 02 / 03a / 03b soraiban | a külső review alatt: a `before_` egyszer, a review-pont futásonként, elfogadás után megállás, az `after_` csak záráskor | D14 |
| `docs/{hu,en}/self-healing-loops.md` | a 05 és a 07 hurka | az `analyze_scan` a 05 hurkában (a tételek a javítókhoz); a fázison belüli kísérletek (`spec_review` … `implement_check`, legfeljebb 3) | D1, D13 3. |
| `docs/{hu,en}/lightweight-flow.md` | a quick-flow, a `small-change`; a `static-checks` említése | csak az `implement_check` (a tábla helyén) | D2, D4 |
| `docs/{hu,en}/skills-and-agents.md` | a skill-index; a `static-checks` említése | fázisonként a pontok (link); a `/as-project-setup` sora (`:11`): a statikus tábla helyett a példányok, a `frissítés` átvezetése, a szakasz-szavakból a `static-checks` ki, a `secret-exceptions` be, a mag-kérdések közt a statikus kérdés az `implement_check` példányaira | D2, D3, D13 3. |
| `docs/{hu,en}/cycle-artifacts.md` | a ciklus-mappa fája | `plugins/<pont>/`, `run-NN/` (a review-pontok), `analyze/iter-NN/plugins/analyze_scan/`, `test-report/implement/plugins/implement_check/`, `attempt-NN/`, a 09-es `plugins/<pont>/` | D11, D13 3., D14 |
| `docs/{hu,en}/conventions.md` | „Statikus és biztonsági ellenőrzések”; a formátum-jelölő; az `implement_check` / `after_implement` említése | a szakasz megszűnik (egy mondat: a gyors ellenőrzések az `implement_check` példányai), a jelölő 7; a konfiguráció kötés-ellenőrzésének bekezdése (`:330`: „a »Statikus és biztonsági ellenőrzések« listán”) → `command` példány; a tesztkulcsok kivétel-listája: `/as-project-setup secret-exceptions`; a szakasz-szavak listája (`:33`): a `static-checks` / `statikus-ellenőrzések` ki, a `secret-exceptions` / `titok-kivételek` külön mondatban | D2, D3 |
| `docs/{hu,en}/quality-gates.md` | a statikus ellenőrzések, a `sonar-remote` | az ellenőrzések pontjai; az `implement_check` | D2, D7, D13 3. |
| `docs/{hu,en}/centralized-ci.md` | a statikus ellenőrzések listája, az előellenőrzés, a Sonar PR-elemzés Community szerveren (`exit 4`) | az `implement_check`, a `before_create_pr` és a `before_merge` a CI-ben és a `--preflight`-ban; a statikus szakasz-ellenőrzés megszűnése; a Community-ág (a kulcs a `project_key`-ből) | D2, D7, D9 |
| `docs/{hu,en}/upgrade.md`, `existing-project.md` | a frissítés; a `sonar-remote` | az átvezetés (tábla → példányok, jelölő 7) lépései | D3, D6 |
| `docs/{hu,en}/troubleshooting.md` | a `static-checks` üzenetei, a szójegyzék | a régi üzenetek ki; az új: a pont megállása (`exit 2`) pontonként, a kísérletek kifogyása, az átvezetés, a `zap` üres `target_url`-je, az `implement_check` `FAIL_FATAL` figyelmeztetése (a validálás nem pótolja) | D1, D3, D8, D13 3. |
| `docs/en/installation.md`, `docs/hu/installation.md` | a pont-katalógus említése, az `install-plugin` listája | minden pont fut; a három új plugin | D8, D11 |
| `README.md`, `README-HU.md`, `docs/{hu,en}/README.md` | a gyári pluginok, a `plugins.md` sora; a telepített Python-fájlok és önálló scriptek száma (`README*.md:168`: 51 / 41) | 11 gyári plugin; a `plugins.md` leírása a pont-referenciával; a script-szám a `static-checks.py` törlésével eggyel kevesebb | D2, D8, D13 |
| `docs/{hu,en}/routes.md` | az apró út bekezdése (`:24`: „a statikus lista `implement` sorai”) | a statikus lista helyett az `implement_check` példányai | D2, D4 |
| `ale-spec-directory-structure.md` | a `static-checks.py` (törlődik), a `plugin-run.py`, a `plugin_loader.py`, a `phase-commit.py`, a `docs-tree-check.py` (`DG14`) sora, a gyári pluginok | igazítva | mind |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota”, a script-tábla | a kör összefoglalója | mind |
| `improvements/framework-development.md` | 1. (a kötelező ellenőrzések táblája: a `docs-tree-check.py` sora `DG13`-ig) | `DG14` | D13 4. |
| a többi `docs/` oldal (`concepts.md`, `living-docs.md`, `model-selection.md`, `platform-integration.md`, `quick-start.md`, `alespec-sdlc.md`) | — | mérve (2026-11-28, validálás): nem érintett — pont-tartalmuk nincs, az `alespec-sdlc.md:279`, `:302` csak a futó pontokat említi példaként | — |
