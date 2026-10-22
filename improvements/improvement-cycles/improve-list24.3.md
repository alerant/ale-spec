# `list24.3` — Dev deploy és dev-teszt a validálásban, a `conventions.md` feltételei szerint

> **Állapot:** `Specifikáció alatt` (2026-10-22) — felvéve a 24.2 futása közben; végrehajtás csak a 24.2 beolvasztása után
> **Branch:** `improve-list24.3`
>
> **A cél** (a Felhasználó, 2026-10-22): *„A convension.md-be kell egy olyan szekció ami megmondja,
> mikor kell dev deploy és dev teszt a cikluson belül a validate fázisban (pl. ha config módosul, vagy
> környezeti változó kerül bevezetésre, stb...), lényeg hogy ennek egy script ellenörzése kell legyen,
> és a validate deploy és dev config már be kell kerüljön a plan-be is ilyenkor, ha detektálja, hogy a
> convension.md-ben meghatározott feltétel telejsül.”* A 24.2 még fut; ezt a kört előre specifikáljuk.
> Kiindulás: `main` `3723a7e` (a `list24.1` beolvasztása után). A kör egy külön worktree-ben készül
> (`../ale-spec-improve-list24.3`), mert a fő munkakönyvtárban a 24.2 nem commitolt változásai állnak.

## 1. A kör hatóköre

**Benne van:**

- egy új `conventions.md`-szekció (a `## Deploy a teszt-környezetre` után): a **telepítést érintő
  változás feltételei** egy gépileg olvasható táblában (`files: <glob>` · `config: any | env |
  deploy-source`), és az, hogy a feltétel teljesülésekor a validálás (`07`) **valódi dev deployt és
  dev-tesztet** futtat-e, és melyik ciklusvég-úton (PR-rel is, vagy csak PR nélkül);
- egyetlen felismerő: a mai `Telepítési fájlok` mező mintái ebbe a táblába költöznek, és a `DA1` kapu
  ebből olvas (a `conventions.md` formátuma `4` → `5`, a `/as-project-setup frissítés` átvezeti);
- a terv számonkérése az `05` kapujában (`analyze-gate-check.py`): ha a feltétel teljesül, és a
  projekt a validálásban dev deployt kér, a tervben ott a `Dev deploy a validálásban` mező, a gépi
  táblában a `dev-test` sor(ok), és a `Dev-konfiguráció` mező (a dev-környezet értékeinek helye,
  a lefedett paraméterekkel — a `Smoke-konfiguráció` mintájára);
- a `07` teljes körének új lépése: dev deploy a közös dev-környezetre (egyszeri megerősítéssel a
  futás elején), health-check, a `dev-test` sorok futtatása, bukáskor diagnosztika és a javító hurok;
  egy scriptből (`run-tests.py`), a próba-telepítés mintájára;
- a `07` belépőjén a diffből a `files:` feltételek újramérése;
- a másik út (`validate-quick-flow`): a diffből a `files:` feltételek, ugyanaz a lépés;
- a tesztek (T0-esetek), a dokumentáció mindkét nyelven, a meta-prompt.

**Nincs benne:**

- a `09` (`as-merge-deploy-test`) dev deployja és dev-tesztje **változatlan** (L24.3-D3): a 07-es
  telepítés korai, javítható jelzés, a 09-es a landoló, léptetett verzió bizonyítéka;
- a PR köre (`pr-validate`, CI vagy helyben) **nem** telepít a dev-környezetre (L24.3-D4);
- `diff: <regex>` fajtájú feltétel (Q3: a Felhasználó a fájl + konfig változatot választotta);
- a `09` javító hurkában (`kör-mappa: dev-test`) futó validálás nem telepít külön (a 09 maga telepít).

## 2. A mért állapot (2026-10-22, `main` `3723a7e`)

**A „telepítést érint” felismerése ma rögzített, a projekt nem szabhatja meg.**

- A `conventions.md` sablonja (`prompts/lang/hu/00-project-setup.md:167–215`): `## Deploy a
  teszt-környezetre` (`Deploy állapota`, öt literál), alatta `### Próba-telepítés` a `Telepítési
  fájlok` (glob-minták, `:207`), a `Próba-telepítés állapota` és `módja` mezővel. A szakasz szövege:
  *„A valódi telepítést csak a PR nélküli ciklusvég (`/as-merge-deploy-test`) használja”* (`:169`).
- A terv `<sec:plan_deployment>` alszakasza (`prompts/skills-hu/03a-write-code-plan.md:314–325`):
  `Telepítést érint: igen — <mi változik> | nem — <indok>`; a kód-terv szövege szerint a konfigurációs
  kulcs, az új titok, az új környezeti változó a telepítési leíróban mind `igen`.
- A kapu (`prompts/scripts/analyze-gate-check.py`): `deploy_signals()` (`:1396`) két gépi jelet néz —
  (1) a `[P-…]` fájljai a `Telepítési fájlok` mintáira (`doc_parsers.deploy_affected_by_paths`,
  `doc_parsers.py:933`), (2) a KF1 tábla sorai, amelyek `Dev deploy` cellája telepítéskor beadott
  forrást nevez (`kf_deploy_source_rows`, `:1365`); `DA1` (`:1415`) jel mellett `igen`-t kér; `DA2`
  (`:1467`) a `sandbox` / `package-smoke` sort; `DA3` (`:1493`) a `Smoke-konfiguráció` mezőt, a KF1
  minden telepítéskor beadott sorával. A `DA` szabályok csak akkor élnek, ha a dev deploy `ready`
  vagy a próba-telepítés `ready` / `planned` / `needed` (`_deploy_gate_active`, `:1407`).
- A KF1 tábla (`03a-write-code-plan.md:454–458`): minden új / módosított paraméter egy sor, oszlopai
  `Paraméter | Honnan jön (default / fájl / env) | Lokális futás | Unit/integrációs teszt | Konténer /
  compose | Dev deploy | Ha hiányzik | Hatás | Igazoló teszt`. „Új” és „módosított” paramétert a
  tábla nem különböztet meg — ezért a `config:` fajta értékei `any` · `env` · `deploy-source` (L24.3-D6).

**A validálás ma csak próba-telepít, a közös dev-környezethez nem nyúl.**

- `prompts/shared-hu/validate-steps.md:176–198` (3/b): a próba-telepítés a projekt hookjával
  (`.alespec-hooks/sandbox.sh`), `run-tests.py --sandbox <próba-verzió>`; kilépő kódok `0` (zöld vagy
  kimondott kimaradás) · `1` (bukás → `as-implement-fixer`, ugyanazon a számlálón) · `2` (ellentmondás,
  megállás) · `4` (környezeti hiba). A `DEPLOY_LAST_SUCCESS`-t nem írja (`:198`).
- `run-tests.py`: `cycle_deploy_affected()` (`:1209`) — teljes flow-ban a terv mezője dönt, quick-flow
  ciklusban a diff és a `spec-plan.md` útvonalai a `Telepítési fájlok` mintáira
  (`quick_flow_deploy_affected`, `:1222`); a próba-verzió a ciklus-címke `<VERSION>-cycle-NN-<rövid
  commit>` (`:1200–1206`). Kapcsolók: `--deploy-state`, `--deploy-success`, `--deploy-failure`,
  `--deploy-skip`, `--deploy-dir`, `--sandbox`, `--deploy-affected` (`:1677–1695`).
- A valódi dev deploy és dev-teszt ma csak a `09`-ben fut (`prompts/skills-hu/09-merge-deploy-test.md`
  3. szakasz, `:151–360`): `--deploy-state` → megerősítés minden deploy előtt (3/a) → a `Build és deploy
  parancs` szó szerint → health-check a `Rollout-időkorlát`-ig → a `dev-test` sorok → bukáskor
  `--deploy-failure` (diagnosztika, majd visszaállítás) és javító hurok a `dev-test/` mappába.
- A PR-es úton a keretben nincs deploy-lépés (`docs/hu/alespec-sdlc.md:16–17`).

**A formátum, a kötött mezők és a másik út.**

- `doc_parsers.CONVENTIONS_FORMAT = 4` (`doc_parsers.py:1362`); a régi formátumon a fázis belépője
  megáll (`main-ahead-check.py:313–367`), a javítás `/as-project-setup frissítés`. A kötött értékű
  mezők listája `doc_parsers.BOUND_FIELDS` (`:1538`), az ellenőrző `conventions-check.py`.
- A telepített `as-quick-flow` mérete (scratch-telepítés, `claude`, isolated): **439** sor (`hu`),
  **441** sor (`en`) — a határ 445; a quick-flow skillbe nettó sor nem fér. Az `as-validate-quick-flow`
  1302 / 1305 sor, határ nélkül.
- Tesztek: a `DA1`–`DA3`-nak nincs T0-esete (`grep 'DA[123]' tests/lib/t0scripts.py` üres); a dev-teszt
  esetei `run-tests/dev-test-*` (`t0scripts.py:4606–4616`), az olvasóké `readers/deploy-state-*`,
  `readers/sandbox-*` (`:4632–4635`). A végigfutás a `00` után a formátum-jelölő `4`-ét nézi
  (`tests/lib/e2e.py:121`). A `tests/t0-data/after-03b-hu/conventions.md` a `Telepítési fájlok`
  mezőt hordozza.

**A 24.2 átfedése.** A 24.2 (fut, nem beolvasztott) a `validate-steps.md`, a `validate-quick-flow.md`,
a `quick-flow.md`, a `09-merge-deploy-test.md`, a `09b-merge.md` és a `tests/lib/t0scripts.py` fájlt is
módosítja (a fő munkakönyvtár `git status`-a, 2026-10-22). A fenti sorszámok a `3723a7e`-re szólnak; a
végrehajtás előtt a 24.3 ága a 24.2 beolvasztása utáni `main`-re kerül, és a hivatkozásokat újra kell
mérni (8. szakasz).

## 3. Döntések

- **L24.3-D1 — A feltétel teljesülésekor a `07` valódi dev deployt és dev-tesztet futtat** a közös
  dev-környezeten (Q1). A próba-telepítés (`sandbox`) és a `package-smoke` marad, ahol ma van; a dev
  deploy a teljes kör utolsó lépése, a próba-telepítés után.
- **L24.3-D2 — Egy felismerő** (Q4). Az új szekció feltétel-táblája az egyetlen forrás arra, hogy a
  ciklus a telepítést érinti. A `Telepítési fájlok` mező megszűnik, mintái `files:` sorokká válnak; a
  KF1 mai jele `config: deploy-source` sorként él tovább. A `DA1` a táblából olvas; a terv `Telepítést
  érint` mezője marad. Igen mellett a 07 a próba-telepítést futtatja (ha van próba-cél), és ha a
  szekció kéri, a dev deployt is.
- **L24.3-D3 — A `09` változatlan** (Q2): a léptetett verziót újra telepíti, a dev-tesztet újra futtatja.
- **L24.3-D4 — Az útvonal a `conventions.md`-ben áll** (Q5, a Felhasználó szavaival: *„ebben az új
  szekcióban azt is szabályozzuk, hogy ha teljesülnek a feltételek, akkor ci topologiától függetlenül
  fut e a dev deploy és dev teszt a helyi gépen”*). Egy kötött mező dönt: `all` (PR-es úton is) ·
  `no-pr` (csak PR nélkül). A dev deploy mindig a fejlesztő gépén, a helyi `07`-ben fut; a PR köre
  (`pr-validate`) és a `09` javító hurka (`dev-test`) nem telepít, ezt a script kimondja.
- **L24.3-D5 — A szekció alakja** (javasolt nevek; a pontos kulcs a `status-keys.json`-ba kerül):

  ```md
  ## Telepítést érintő változások

  | Fajta | Minta | Miért |
  |---|---|---|
  | `files` | `deploy/**` | a telepítő készlet |
  | `files` | `src/main/resources/application*.yml` | a futásidejű konfiguráció |
  | `config` | `deploy-source` | telepítéskor beadott paraméter (KF1 `Dev deploy` cella) |
  | `config` | `env` | új / módosított környezeti változó (KF1 `Honnan jön` cella) |

  **Dev deploy a validálásban:** `undecided` _(`undecided` · `no — <indok>` · `yes`)_
  **Dev deploy útvonala:** — _(`all` · `no-pr`; csak `yes` mellett, különben `—`)_
  ```

  Az angol nevek: `## Deploy-affecting changes`, `Dev deploy during validation`, `Dev deploy route`.
  A két mező a `BOUND_FIELDS`-be kerül; a tábla üres sora vagy ismeretlen fajtája / értéke hiba
  (`conventions-check.py values`). Az `undecided` mellett a 07 nem telepít, kimondva, a pótlás
  parancsával (`/as-project-setup deploy`) — a mai nem-mag mezők mintája.
- **L24.3-D6 — A feltételek fajtái és mérésük** (Q3): `files: <glob>` — terv-időben a `[P-…]` érintett
  fájljai, a `07` belépőjén a diff (a fő ág óta); `config: any` — a KF1 tábla bármely sora; `config:
  env` — a KF1 sora, amelynek `Honnan jön` cellája környezeti változót nevez (az `env` szó vagy egy
  csupa nagybetűs, `_`-os név); `config: deploy-source` — a mai `kf_deploy_source_rows` jele. A
  `config:` fajtát csak terv-időben lehet mérni (a quick-flow-ban nincs KF1, ott csak a `files:`
  dönt, kimondva).
- **L24.3-D7 — A terv számonkérése** (Q6, az `05` kapuja, új szabály: `DA4`): ha a ciklus a
  feltétel szerint a telepítést érinti, a szekció `Dev deploy a validálásban: yes`, az útvonal illik a
  projekt `PR submission` értékére, és a `Deploy állapota` `ready`, akkor a tervben (1) a
  `<sec:plan_deployment>` alszakaszban `Dev deploy a validálásban: igen — <mely feltétel>`; (2) a gépi
  táblában legalább egy `dev-test` fázisú sor (a projekt-tábla öröklött sora is elég); (3) a `Dev-
  konfiguráció` mező: a dev-környezet értékeinek helye (fájl, ConfigMap / Secret neve) és a lefedett
  paraméterek — a KF1 minden, a feltételt kiváltó `config:` sora a listán (a `DA3` mintájára, ahol a
  fájl a repóban van, szó szerinti kereséssel). A hiány `Must fix`, a `03`-ra (a mező, a konfig) vagy
  a `03b`-re (a sor) címezve. Ha a `Deploy állapota` nem `ready`, a `DA4` nem él, a 07 kimondja a
  kihagyást.
- **L24.3-D8 — A `07` lépése** (Q1, a próba-telepítés mintájára): a teljes kör utolsó lépése, a próba-telepítés után, egy
  scriptből (`run-tests.py --dev-deploy <kör-mappa>`; a pontos kapcsoló a végrehajtásé). A sorrend:
  előfeltétel-ellenőrzés → deploy a ciklus-címkével (`{version}` = `<VERSION>-cycle-NN-<rövid
  commit>`, mint a próba-telepítésnél) → health-check a `Rollout-időkorlát`-ig → a `dev-test` sorok
  → riport a `test-report/validate/round-NN/dev-deploy/` mappába. Kilépő kódok a próba-telepítés
  mintájára: `0` zöld vagy kimondott kimaradás (nem érinti · a szekció `no` / `undecided` · az útvonal
  nem erre az útra szól · a deploy nem `ready` · `pr-validate` / `dev-test` kör-mappa) · `1` bukás →
  diagnosztika (`Hiba-diagnosztika`), a tétel a javító hurokba, ugyanazon a számlálón · `2`
  ellentmondás → megállás · `4` környezeti hiba → megállás. A `DEPLOY_LAST_SUCCESS` nem íródik (az a
  landolt verzióé).
- **L24.3-D9 — Egyszeri megerősítés, visszaállítás csak a végén, ha nem zöld** (Q7): a 07 az első
  dev deploy előtt egyszer kér megerősítést (a 09 3/a szövegének mintájára, a futó verzióval),
  kimondva, hogy a hurok köreiben újra telepíthet; ez a futás végéig szól. Zöld végén a példány marad.
  A hurok kimerülésekor vagy megállásakor a `Visszaállító parancs` fut (a `--deploy-failure` ága).
- **L24.3-D10 — A `07` belépője a diffből újramér** (a 7/s drift-modell szerint): ha a diff egy
  `files:` feltételre esik, de a terv `Telepítést érint` mezője nem `igen`, a terv tartalmilag hiányos
  → a belépő megáll, és a drift útját adja (a pontos parancsokkal). A `config:` fajtát itt nem méri.
- **L24.3-D11 — A másik út:** az `as-validate-quick-flow` a diffből és a `spec-plan.md` útvonalaiból a
  `files:` feltételeket méri (a mai `quick_flow_deploy_affected` helyén), és ugyanazt a lépést
  futtatja a projekt-tábla `dev-test` soraival; `Dev-konfiguráció` mező a quick-flow-ban nincs. Az
  `as-quick-flow` skillbe nettó sor nem kerül (439 / 441 a 445-ből).
- **L24.3-D12 — Átvezetés, nincs visszafelé kompatibilitás:** `CONVENTIONS_FORMAT` `4` → `5`; a régi
  `conventions.md`-n a fázis belépője megáll; a `/as-project-setup frissítés` a `Telepítési fájlok`
  mintáit `files:` sorokká írja, egy `config: deploy-source` sort tesz hozzá (a mai viselkedés), és a
  két új mezőt `undecided`-del veszi fel, egy jóváhagyással. A kiadás ezért **MAJOR** (`v4.0.0`).

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| Q1 | A feltétel teljesülése mit indítson a 07-ben: valódi dev deployt, csak a próba-telepítést, vagy szintenként mindkettőt? | lezárva | valódi dev deploy (a próba-telepítés marad, ahol van) | L24.3-D1 |
| Q2 | Mit csináljon a 09, ha a 07 már telepített és zöld volt? | lezárva | a 09 változatlan | L24.3-D3 |
| Q3 | Milyen alakú feltételek legyenek? | lezárva | fájl + konfig, két ponton mérve | L24.3-D6 |
| Q4 | Egy felismerő vagy két külön jel a próba-telepítéssel? | lezárva | egy felismerő | L24.3-D2 |
| Q5 | Melyik úton fusson a 07-es dev deploy? | lezárva | a `conventions.md` új szekciója dönti el, topológiától függetlenül fut-e, mindig a helyi gépen | L24.3-D4 |
| Q6 | Mit kérjen a terv („validate deploy és dev config”)? | lezárva | mező + `dev-test` sorok + `Dev-konfiguráció` | L24.3-D7 |
| Q7 | Megerősítés és visszaállítás a 07-ben? | lezárva | egyszer a 07 elején; zöldnél marad, kimerülésnél vissza | L24.3-D9 |

Precedensből döntve, kérdés nélkül (a validálásnál felülvizsgálható): a nem `ready` deploy kimondott
kihagyás (L24.3-D7, a nem-mag mezők mintája); a diff-találat a 07 belépőjén drift (L24.3-D10, 7/s); a
ciklus-címke mint verzió és a `DEPLOY_LAST_SUCCESS` érintetlensége (L24.3-D8, a próba-telepítés
mintája); a quick-flow csak a `files:` fajtát méri (L24.3-D11).

## 5. Végrehajtási csomagok

- **P1 — A `conventions.md` új szekciója és az olvasók** (L24.3-D2, D5, D12): a sablon
  (`prompts/lang/{hu,en}/00-project-setup.md`; a `### Próba-telepítés` `Telepítési fájlok` mezője
  ki, az új `##` szekció be, a `## Deploy a teszt-környezetre` bevezetője a 07-es dev deployjal);
  `status-keys.json` (a szekció, a két mező, a tábla fejlécei, az új `ui` kulcsok mindkét nyelven);
  `doc_parsers.py` (a feltétel-tábla olvasója; `deploy_state()` a `files:` mintákat a táblából adja;
  a két kötött mező a `BOUND_FIELDS`-be; `CONVENTIONS_FORMAT = 5`); `conventions-check.py`;
  `main-ahead-check.py` üzenetei; az `00` skill (`prompts/skills-{hu,en}/00-project-setup.md`): a
  javasolt-értékes tábla új sora, a `deploy` szakasz-argumentum, a `frissítés` átvezetése; T0: az
  olvasó esetei, a `conventions-check/values` bővítése, a `tests/t0-data/*/conventions.md` átvezetése
  `5`-ös formátumra, a `tests/lib/e2e.py:121` jelölő-ellenőrzése `5`-re.
- **P2 — A terv számonkérése** (L24.3-D6, D7): `analyze-gate-check.py` — `deploy_signals()` a
  feltétel-táblából (`files` + a három `config` érték), az új `DA4` (mező, `dev-test` sor,
  `Dev-konfiguráció` lefedettség); `doc_parsers.py` — a két új terv-mező olvasója; a terv sablonja
  (`03a`: `Dev deploy a validálásban`, `Dev-konfiguráció`, kalibrációs minta mindkét értékre; `03b`: a
  `dev-test` sor kötelessége `DA4` mellett); `shared-{hu,en}/quality-check-plan-code.md`,
  `quality-check-plan-test.md`, `fix-mode-plan.md`; `agents-{hu,en}/as-analyzer.md` (a `DA1` mondata a
  táblára); T0: `analyze-gate-check/deploy-conditions-files`, `…-config-env`, `…-config-deploy-source`,
  `analyze-gate-check/da4-missing-field`, `…-no-dev-test-row`, `…-dev-config-coverage`,
  `…-route-no-pr` (a PR-es projektben `no-pr` mellett a `DA4` nem él), `…-deploy-not-ready`.
- **P3 — A `07` lépése** (L24.3-D4, D8, D9, D10): `run-tests.py` — az új dev-deploy mód (a kihagyások
  okkal, a deploy, a health-check, a `dev-test` sorok, a riport, a bukás-ág a `--deploy-failure`
  diagnosztikájával, a visszaállítás a kimerüléskor); a `07` belépőjének diff-újramérése (a
  `validate-gate-check.py` `--stage start` ága vagy a `run-tests.py --deploy-affected`); a
  `shared-{hu,en}/validate-steps.md` új lépése és kilépő-kód táblája; a `skills-{hu,en}/07-validate.md`
  egyszeri megerősítése (új `lang/{hu,en}` include, ha a 09-é nem használható szó szerint);
  `shared-{hu,en}/fix-mode-implement.md` (a dev-deploy tétel bemenete: a riport és a diagnosztika);
  `report-gate-check.py` / `round-log.py`, ha a kör lépés-táblája új sort kap; T0:
  `run-tests/dev-deploy-skip-reasons`, `…-pass`, `…-fail-diag`, `…-env-error`, `…-rollback-on-stop`,
  `…-pr-validate-skip`, `validate-gate-check/diff-deploy-drift`; ha a mód új scriptbe kerül, a neve a
  `REQUIRED_SCRIPT_CASES`-be.
- **P4 — A másik út** (L24.3-D11): `skills-{hu,en}/validate-quick-flow.md` (a felismerés a `files:`
  sorokból, a dev-deploy lépés); `run-tests.py` `quick_flow_deploy_affected()` a táblából; a
  `skills-{hu,en}/quick-flow.md` legfeljebb szóváltozással; a telepített `as-quick-flow` mérete ≤ 445
  mindkét nyelven (mérve); T0: `run-tests/quick-flow-deploy-conditions`.
- **P5 — Dokumentáció, meta-prompt, záró próbák** (9. szakasz minden sora; a meta-prompt workflow-
  sora a `07`-nél, a `7/v` elv kiegészítése egy mondattal és egy „Prompt-módosításnál” kérdéssel, a
  kör összefoglalója az „aktuális állapot” részben); `docs-tree-check.py`, `product-text-check.py
  --check`, `lang-parity-check.py` (+ `--strict`); a referencia-jegyzék elfogadása (`--type auto
  --level 0 --accept`, a Naplóban az indok: új szekció, új mezők, formátum `5`); a keret-teszt a
  tervvel (6.1).

## 6. Elfogadási próbák

- **E1** — Egy friss `00` után a `conventions.md` `5`-ös formátumú, benne az új szekció a tábla
  fejlécével és a két `undecided` mezővel; a `conventions-check.py values` zöld; egy `4`-es formátumú
  fájlon a fázis belépője megáll, és a `/as-project-setup frissítés` parancsot adja.
- **E2** — A `frissítés` egy `Telepítési fájlok: `deploy/**`, `Dockerfile*``-os régi fájlból két
  `files:` sort és egy `config: deploy-source` sort ír, a `DA1` ugyanarra a tervre ugyanazt a leletet
  adja, mint előtte (T0-eset).
- **E3** — Terv-idő: `config: env` sor mellett egy KF1 sor `Honnan jön: env` cellával a `DA1`-et
  kiváltja; `Dev deploy a validálásban: yes`, `ready` deploy mellett a mező, a `dev-test` sor vagy a
  `Dev-konfiguráció` lefedettsége hiányában a `DA4` `Must fix`, a megfelelő fázisra címezve (T0).
- **E4** — Ugyanez a terv `PR submission: yes` és `Dev deploy útvonala: no-pr` mellett: a `DA4` nem
  él; `all` mellett él (T0).
- **E5** — A `07` lépése egy csonk deploy-, health- és rollback-paranccsal: zöldnél `0`, riport a
  `validate/round-NN/dev-deploy/`-ban, a `DEPLOY_LAST_SUCCESS` változatlan; bukott dev-tesztnél `1`, a
  diagnosztika lefutott; környezeti hibánál `4`; `pr-validate` kör-mappával `0`, a kihagyás okával;
  `undecided` szekciónál `0`, a pótlás parancsával (T0).
- **E6** — A `07` belépője: a diff egy `files:` mintára esik, a terv `Telepítést érint: nem` → megállás
  a drift útjával (T0).
- **E7** — Quick-flow: a diff `files:` találata mellett a felismerés `igen`, `config:` sor nélkül is;
  a telepített `as-quick-flow` ≤ 445 sor mindkét nyelven.
- **E8** — Söprés: a `Telepítési fájlok` / `Deploy files` mező neve a `docs/`-ban, a nyitólapokon és a
  `prompts/`-ban csak az átvezetés leírásában áll; a „valódi telepítést csak a PR nélküli ciklusvég
  használja” állítás sehol nem maradt.
- **E9** — Minden kötelező ellenőrzés zöld (`framework-development.md` 1.), és a keret-teszt a terv
  szerint zöld.

### 6.1 Tesztelés

`type: auto` — a kör scripteket, kaput, sablont és a telepített fát változtat; ezt a T0 (a script-
esetek, a referencia-jegyzék, a teljesség) és a T1 / T1′ (a telepítők, változatlanul) token nélkül
méri. A végigfutás (`e2e`) nem kell: a fixture projekt deployja `not-needed`, így a 07 új lépése ott a
kihagyás ágán menne, és a viselkedést a T0 csonk-parancsos esetei pontosabban mérik; a jelölő-ellenőrzés
(`e2e.py:121`) a P1-ben átíródik. Felmentett skip nincs.

```framework-test
type: auto
skip_exemptions: []
```

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list24.3.md` kimenete:

```
Keret-teszt — típus: auto; terv: …/improve-list24.3.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 665; becsült idő: 4.9 perc
```

A becslés a fő munkakönyvtár futásidő-táblájából (`tests/results/case-times.json`) számolt. A
worktree-ben, korábbi futások nélkül, ugyanez a parancs 617 esetet és 146,5 percet ír ki — ez csak az
ismeretlen esetidők alapértéke, nem valós becslés. A különbség a 48 eset a 24.2 munkafájának új
T0-eseteiből jön. A végrehajtás a 24.2 utáni `main`-en, a fő munkakönyvtárban fut.

## 7. Napló

- 2026-10-22 — felvéve a `main` `3723a7e`-ről, külön worktree-ben (a 24.2 a fő munkakönyvtárban fut);
  Q1–Q7 lezárva a felvételi beszélgetésben.

## 8. Végrehajtási utasítás

1. **Előfeltétel:** a `list24.2` `Master merge kész`. Utána a 24.3 ága a friss `main`-re kerül
   (`git rebase main`; ütközés csak az `improvements/improvement-status.md`-ben várható — újragenerálva),
   és a 2. szakasz sorszámait újra kell mérni a 24.2 utáni állapoton (a `validate-steps.md`,
   `validate-quick-flow.md`, `09-merge-deploy-test.md`, `t0scripts.py`). Ha a 24.2 egy itt
   felhasznált szerkezetet megváltoztatott, a csomag előtt megállás és kérdés.
2. Sorrend: P1 → P2 → P3 → P4 → P5; csomagonként egy commit (`feat|fix|docs: improve-list24.3 Pk — …`),
   előtte a kötelező ellenőrzések és a csomag T0-esetei (`--type auto --level 0`).
3. Minden prompt-változás mindkét nyelvi fán; a dokumentáció a hozzá tartozó csomag commitjában.
4. Megállás: ha a 24.2 utáni állapot egy döntést ellentmondásossá tesz; ha a quick-flow 445 sor fölé
   menne; ha egy T0-eset a mai viselkedés megváltozását mutatja, amit a döntések nem fednek.
5. A kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list24.3.md`;
   a futás azonosítója a Naplóba; piros futással a kör nem zárható le.

## 9. Dokumentáció

Mérve: `grep` a `Telepítési fájlok|Telepítést érint|próba-telepítés|dev-teszt|dev deploy|Smoke-konfiguráció|DA1`
(magyar) és a `Deploy files|Affects deployment|trial deploy|dev-test|dev deploy|Smoke configuration|DA1`
(angol) mintára, szakaszonként, 2026-10-22, `main` `3723a7e`.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/conventions.md` | `Deploy a teszt-környezetre` / `Deploy to the test environment` (107–124), `A próba-telepítés…` / `The trial deploy…` (126–160) | új alszakasz az új `conventions.md`-szekcióról (a tábla, a két mező, példa); a `Telepítési fájlok` helyett a feltétel-tábla; a „csak a ciklusvég telepít” állítás javítva | D2, D4, D5 |
| `docs/{hu,en}/alespec-sdlc.md` | `A legfontosabb határvonal` / `The most important boundary` (16–23) | a dev deploy a validálásban is lehet, a szekció szerint, mindkét ágon, a helyi gépen | D1, D4 |
| `docs/{hu,en}/full-flow.md` | `Tesztelési pontok` / `Test points` (130–163), `09 — Merge and deploy test` (285–292) | a 07 pontja a dev deployjal; a 09 változatlansága egy mondatban | D1, D3, D8 |
| `docs/{hu,en}/quality-gates.md` | `A terv kapui és a drift őrei` / `The gates of the plan…` (181–223), `Validációs riport` (57–88) | a `DA1` forrása, az új `DA4`; a riport `dev-deploy/` része | D6, D7, D8 |
| `docs/{hu,en}/self-healing-loops.md` | `Az 07-validate önjavító hurok` (107–243) | a dev-deploy tétel a hurokban, a megerősítés és a visszaállítás | D8, D9 |
| `docs/{hu,en}/cycle-artifacts.md` | `Egy ciklus artifact fájljai` (13–41), en `Machine-readable run table` (224–237) | `round-NN/dev-deploy/`; a terv két új mezője | D7, D8 |
| `docs/{hu,en}/lightweight-flow.md` | `A kötelező validálás…` (141–157) | a felismerés a `files:` sorokból, a dev deploy a quick-flow validálásában | D11 |
| `docs/{hu,en}/centralized-ci.md` | `A PR köre — a validálás` (90) | a PR köre nem telepít a dev-re, kimondva | D4 |
| `docs/{hu,en}/process-diagram.md` | `A részletes folyamatábra` (129–170) | a 07 ága a dev deployjal | D1, D8 |
| `docs/{hu,en}/troubleshooting.md` | `Tünet, ok, teendő` (20–27), `Szójegyzék` (59–72) | a `DA4` a szójegyzékbe (a script kimenetében látszik); tünet: „a 07 dev deployja kimaradt: `undecided`” | D5, D7 |
| `docs/{hu,en}/upgrade.md` | a frissítés táblája (14–15, 38–39) | a `5`-ös formátum átvezetése: a `Telepítési fájlok` → feltétel-tábla | D12 |
| `docs/{hu,en}/skills-and-agents.md` | `Skill-index` (11–24), `Agent-index` (50–59) | a `07` és a `validate-quick-flow` sora; az `as-analyzer` „Hívja” oszlopa változatlan — csak a leírás ellenőrzése | D8, D11 |
| `docs/{hu,en}/installation.md` | `.alespec-secrets/` és `.alespec-env/` (110) | mérve: csak a hook és a `deploy.env` leírása; a `DEPLOY_LAST_SUCCESS`-t a 07 nem írja — egy félmondat | D8 |
| `docs/{hu,en}/concepts.md`, `quick-start.md` | `Mit nem állít…` (36), `Beolvasztás` (174) | mérve: általános dev-teszt említés; nem érintett, a végrehajtáskor újraolvasva | — |
| `docs/en/living-docs.md` | `specs/test-conventions.md` (61) | mérve: általános említés; nem érintett | — |
| `docs/{hu,en}/README.md`, `existing-project.md`, `living-docs.md` (hu), `model-selection.md`, `platform-integration.md`, `routes.md` | — | mérve: nincs találat; nem érintett | — |
| `README.md`, `README-HU.md` | `Teljes SDLC` (118–132), `A folyamat` / `The process` (194–231), `Hol tesztelünk` / `Where we test` (237–264) | a 07 dev deployja egy mondatban; a határvonal-tábla | D1, D4 |
| `ale-spec-directory-structure.md` | 1.6 `prompts/scripts/` (146–176), 2.3 a ciklus mappája (372–413) | a `run-tests.py` új módja; `round-NN/dev-deploy/` | D8 |
| `improvements/framework-development.md` | — | mérve: nincs találat; a kör a fejlesztési folyamatot nem változtatja — nem érintett | — |
| `improvements/meta-improve-prompts.md` | `A workflow felépítése` (a `07` sora), `7/v` elv, `A promptok aktuális állapota` | a 07 dev deployja; a 7/v egy mondattal és a kérdéssel; a kör összefoglalója | D1–D12 |
