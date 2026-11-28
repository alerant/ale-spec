# `list31` — A plugin-pontok minden fázisban; a statikus tábla helyén az `implement` pontja; a `sonar-remote` két gyengesége; három új gyári plugin

> **Állapot:** `Specifikáció alatt` (2026-11-28) — felvéve; a kérdések nyitva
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

Külön fájlban, ha a kérdések lezárásakor valami kimarad: `improvements/improvement-cycles/improve-list31-for-nextcycle.md`.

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

*(a kérdések lezárásával töltődik)*

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| `Q1` | A `FAIL_FIXABLE` következménye az új pontokon: hol vezet javításhoz (a fázis maga javít / önjavító hurok), és hol megállás? | nyitva | |
| `Q2` | A statikus tábla helyére melyik pont lép: a fázison belüli `implement_check` (a mai helyén, a fázis önjavításával), vagy az `after_implement`? | nyitva | |
| `Q3` | A régi projektek átvezetése: a tábla sorai → `command` példányok (`/as-project-setup frissítés`), formátum-jelölő 7? | nyitva | |
| `Q4` | A quick-flow és a `small-change` pontjai: kapnak-e a katalógus pontjaiból (és melyiket), vagy csak az `implement_check`-et? (a 445 soros korlát) | nyitva | |
| `Q5` | A `before_deploy` / `after_deploy` csak a 09-es telepítésen fut, vagy a validálás próba-telepítésén és dev deployán is? | nyitva | |
| `Q6` | A `sonar-remote` takarítása: melyik ponton törölje a ciklus projektjét (`after_validate` / `after_merge` / a ciklus lezárása), és mi történjen jog nélkül? | nyitva | |
| `Q7` | A `sonar-remote` a CI-ben Community szerveren: mit elemezzen PR-elemzés helyett? | nyitva | |
| `Q8` | Az új pluginok alapértékei: pont, küszöb, alapból telepítve-e; a ZAP célcíme honnan jön? | nyitva | |
| `Q9` | Melyik új pont fut a CI-ben (`CI_POINTS`)? | nyitva | |
| `Q10` | A kör tesztje: `type: auto`, vagy `e2e` (a végigfutás a sok új pont miatt mérne — tokenbe kerül)? | nyitva | |

## 5. Végrehajtási csomagok

*(a döntések után)*

## 6. Elfogadási próbák

*(a döntések után)*

### 6.1 Tesztelés

```framework-test
type: auto
skip_exemptions: []
```

*(az indoklás és a `--auto --dry-run` kimenete a `Q10` után)*

## 7. Napló

- 2026-11-28 — felvéve a `main` `815de85`-ről; a hatókör a Felhasználó válasza szerint (mind a négy terület), a
  sorszám `list31` (a Felhasználó választása a `list30.1` helyett). A bekötési helyek mérése (2.2) egy kereső
  ágenssel, a többi mérés közvetlenül.

## 8. Végrehajtás

*(a döntések után)*

## 9. Dokumentáció

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/plugins.md` | a pontok (`:35` „Ma hat pont fut”, `:57` quick-flow / small-change, `:70–73` a nem futó pont), a plugin-fa és a `catalog` példái (`:328`, `:349`), a gyári pluginok (`:567` „Az `implement` fázis gyors ellenőrzései még a `conventions.md` statikus táblájában állnak”), a `sonar-remote` alfejezet | minden pont fut; a pontonkénti következmény-tábla; a három új gyári plugin alfejezete; a `sonar-remote` takarítása és CI-viselkedése | Q1–Q9 |
| `docs/{hu,en}/conventions.md` | a `Statikus és biztonsági ellenőrzések` szakasz; az `implement_check` / `after_implement` említése | a szakasz megszűnik (vagy átírva), a formátum-jelölő | Q2, Q3 |
| `docs/{hu,en}/quality-gates.md` | a statikus ellenőrzések, a `sonar-remote` | átírva a pontokra | Q2, Q6, Q7 |
| `docs/{hu,en}/centralized-ci.md` | a statikus ellenőrzések listája, a Sonar PR-elemzés Community szerveren (`exit 4`) | átírva | Q7, Q9 |
| `docs/{hu,en}/lightweight-flow.md`, `troubleshooting.md`, `skills-and-agents.md` | a `static-checks` említései; a hibák szójegyzéke | átírva | Q2, Q4 |
| `docs/{hu,en}/upgrade.md`, `existing-project.md` | a `sonar-remote`; az átvezetés | a frissítés lépései | Q3, Q6 |
| `docs/en/installation.md` | a pont-katalógus említése | igazítva | Q1 |
| `README.md`, `README-HU.md` | a `sonar-remote`, a gyári pluginok száma | igazítva | Q8 |
| `ale-spec-directory-structure.md` | a `static-checks.py`, a `plugin-run.py`, a `plugin_loader.py` sora, a gyári pluginok | igazítva | mind |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota”, a script-tábla | a kör összefoglalója | mind |
| `improvements/framework-development.md` | 6.6 (a végigfutás próba-pluginja) | ha a végigfutás ága változik | Q10 |
| a többi `docs/` oldal | — | a véglegesítéskor újramérve | — |
