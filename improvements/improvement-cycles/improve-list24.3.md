# `list24.3` — Dev deploy és dev-teszt a validálásban, a `conventions.md` feltételei szerint; önjáró dev-teszt hurok

> **Állapot:** `Master merge kész` (2026-10-26) — beolvasztva a `main`-be; kiadás: `v3.1.0` (a Felhasználó döntése)
> **Branch:** `improve-list24.3`
> **Forrás:** https://github.com/berkiadamalerant/ale-spec/issues/13
>
> **A cél** (a Felhasználó, 2026-10-22): *„A convension.md-be kell egy olyan szekció ami megmondja,
> mikor kell dev deploy és dev teszt a cikluson belül a validate fázisban (pl. ha config módosul, vagy
> környezeti változó kerül bevezetésre, stb...), lényeg hogy ennek egy script ellenörzése kell legyen,
> és a validate deploy és dev config már be kell kerüljön a plan-be is ilyenkor, ha detektálja, hogy a
> convension.md-ben meghatározott feltétel telejsül.”* A 24.2 még fut; ezt a kört előre specifikáljuk.
> Kiindulás: `main` `3723a7e` (a `list24.1` beolvasztása után). A kör egy külön worktree-ben készül
> (`../ale-spec-improve-list24.3`), mert a fő munkakönyvtárban a 24.2 nem commitolt változásai álltak.
> **2026-10-26:** a `list24.2` beolvasztva (`8cca783`); az ág a `main` `95d09d0`-ra téve (`git rebase main`),
> a 2. szakasz sorszámai újramérve.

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
- **a PR nélküli ciklusvég dev-tesztjének javító hurka önjáró** (Q8, L24.3-D13–D15): a `09`
  dev-tesztjének bukása után a hurok emberi beavatkozás nélkül fut — a javító ágensek, utána a
  teljes validálási kör (tesztek, Sonar és a többi statikus ellenőrzés, kódreview, próba-telepítés),
  **és a kör része az újra-deploy és a dev-teszt is** (a 07 új lépésével, a léptetett verzióval);
  megerősítés csak a 09 első deployja előtt;
- **második téma (a Felhasználó kérése, 2026-10-26): a #13 issue** — a futó ciklus elé beszúrt
  hibajavító ciklus sorszáma (*„A futó ciklus elé szúrt hibajavító ciklusok nem kaphatnak decimális
  alsorszámot (pl. 11.1, 11.2)”*, `FLOWX-JAVA`, `as-report-bug`); a mért állapot a 2. szakasz végén,
  a döntés `Q9`-től;
- **harmadik téma (a Felhasználó kérése a végrehajtás végén, 2026-10-26): a hibajavító ciklus vége
  visszavezet a felfüggesztett ciklushoz** — *„mikor egy bugfix ciklus befejeződik, akkor figyelmeztesse a
  user-t hogy most folytathatja a félbehagyott másik branch-en lévő ciklust és ajálja fel, hogy visszavált arra
  a branch-re és még adjon példa promotet is hogy hogyan folytassa azt attól függően hogy hol hagyta abba.
  central CI-nál: a pr feladás után; local merge-nél: a merge után.”*; a mért állapot a 2. szakasz végén, a
  döntés `Q14`-től (L24.3-D22–D24), a csomag a P8;
- a tesztek (T0-esetek), a dokumentáció mindkét nyelven, a meta-prompt.

**Nincs benne:**

- a `09` (`as-merge-deploy-test`) első deployja és dev-tesztje a léptetett verzióval **marad**
  (L24.3-D3): a 07-es telepítés korai, javítható jelzés, a 09-es a landoló verzió bizonyítéka
  (a 09 hurka változik, D13–D15);
- a PR köre (`pr-validate`, CI vagy helyben) **nem** telepít a dev-környezetre (L24.3-D4);
- `diff: <regex>` fajtájú feltétel (Q3: a Felhasználó a fájl + konfig változatot választotta);
- a meglévő (régi nevű) ciklusok átnevezése (L24.3-D18); kétszintű alsorszám (`12.1.1`);
- a környezeti hiba és a deploy-lánc első futásának bukása továbbra is megállít: ezen a javító
  hurok nem segít (L24.3-D15).

## 2. A mért állapot (2026-10-22, `main` `3723a7e`; a sorszámok újramérve 2026-10-26, `main` `95d09d0`)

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

- `prompts/shared-hu/validate-steps.md:177–199` (3/b): a próba-telepítés a projekt hookjával
  (`.alespec-hooks/sandbox.sh`), `run-tests.py --sandbox [--version <próba-verzió>]` (a `--sandbox` kapcsoló
  `store_true`, `run-tests.py:1762`; a verzió a `--version`-nel, `:1766`) — a `validate-steps.md:187` példája ma
  `--sandbox <próba-verzió>`, ami `exit 2`-t ad (mérve: `error: unrecognized arguments`), a `07-validate.md:187`
  helyesen `--version`-t ír; kilépő kódok `0` (zöld vagy
  kimondott kimaradás) · `1` (bukás → `as-implement-fixer`, ugyanazon a számlálón) · `2` (ellentmondás,
  megállás) · `4` (környezeti hiba). A `DEPLOY_LAST_SUCCESS`-t nem írja (`:199`).
- `run-tests.py`: `cycle_deploy_affected()` (`:1277`) — teljes flow-ban a terv mezője dönt, quick-flow
  ciklusban a diff és a `spec-plan.md` útvonalai a `Telepítési fájlok` mintáira
  (`quick_flow_deploy_affected`, `:1290`); a próba-verzió a ciklus-címke `<VERSION>-cycle-NN-<rövid
  commit>` (`cycle_tag()`, `:1258`). Kapcsolók: `--deploy-state`, `--allow-undecided`, `--deploy-success`, `--deploy-failure`,
  `--deploy-skip`, `--deploy-dir`, `--dev-test-attempt`, `--user-skip`, `--sandbox`, `--deploy-affected`, `--version`
  (`:1746–1767`). A `--deploy-failure` a `dev-test-report.md` utolsó kísérlet-blokkjára épül: blokk nélkül
  `exit 2` (`dtr_last_block`, `:1024`; a hívás `:1203`) — a kísérlet-blokk modellt a `list24.1` vezette be.
- A valódi dev deploy és dev-teszt ma csak a `09`-ben fut (`prompts/skills-hu/09-merge-deploy-test.md`
  3. szakasz, `:151–363`): `--deploy-state` → megerősítés minden deploy előtt (3/a) → a `Build és deploy
  parancs` szó szerint → health-check a `Rollout-időkorlát`-ig → a `dev-test` sorok → bukáskor
  `--deploy-failure` (diagnosztika, majd visszaállítás) és javító hurok a `dev-test/` mappába.
- A PR-es úton a keretben nincs deploy-lépés (`docs/hu/alespec-sdlc.md:16–17`).

**A formátum, a kötött mezők és a másik út.**

- `doc_parsers.CONVENTIONS_FORMAT = 4` (`doc_parsers.py:1362`); a régi formátumon a fázis belépője
  megáll (`main-ahead-check.py:313–367`), a javítás `/as-project-setup frissítés`. A kötött értékű
  mezők listája `doc_parsers.BOUND_FIELDS` (`:1538`), az ellenőrző `conventions-check.py`.
- A telepített `as-quick-flow` mérete (scratch-telepítés, `claude`, isolated): **439** sor (`hu`),
  **441** sor (`en`) — a határ 445; a quick-flow skillbe nettó sor nem fér. Az `as-validate-quick-flow`
  1303 / 1306 sor, határ nélkül (mérve 2026-10-26, `95d09d0`).
- Tesztek: a `DA1`–`DA3`-nak nincs T0-esete (`grep 'DA[123]' tests/lib/t0scripts.py` üres); a dev-teszt
  esetei `run-tests/dev-test-*` (`t0scripts.py:5079–5089`), az olvasóké `readers/deploy-state-*`,
  `readers/sandbox-*` (`:5105–5108`). A végigfutás a `00` után a formátum-jelölő `4`-ét nézi
  (`tests/lib/e2e.py:132`). A `tests/t0-data/after-03b-hu/conventions.md` a `Telepítési fájlok`
  mezőt hordozza.

**A `09` dev-tesztjének javító hurka ma** (`prompts/skills-hu/09-merge-deploy-test.md:299–363`):

- bukáskor a `run-tests.py --deploy-failure` **azonnal** diagnosztikát ment és visszaállít (`:304–309`);
  környezeti hiba és a lánc első futása → megállás (`:310`);
- a hurok a validáló skill a `dev-test` mappába (`/as-validate … kör-mappa: dev-test`, `:313–318`):
  az első kör a dev-teszt bukásából indul, a javító ágensek javítanak, a teljes kör a tesztekkel, a
  statikus réteggel (Sonar, kódreview) és **próba-telepítéssel** fut — **de a dev deploy és a
  dev-teszt nem része a körnek**; a számláló a közös `failure-counter.py` (`--max-fixes 3`
  alapérték, ugyanaz, mint a 07-ben — `failure-counter.py:403–418`);
- **ha a platform skillből nem tud skillt indítani, megáll**, és a parancsot a felhasználónak adja
  (`:320`);
- zöld hurok után **vissza a 3/a lépéshez: újra megerősítés** (három választással), deploy,
  health-check, dev-teszt; újra bukás → újra a hurok, ugyanazon a számlálón (`:326`). Ez a két pont
  (a 3/a ismételt kérdése és a skill-hívás korlátja) kéri ma a felhasználót a hurok közben.
- A validáló skill paramétertáblája a `dev-test` mappára a próba-telepítést a léptetett verzióval
  futtatja (`prompts/skills-hu/07-validate.md:187`).

**A 24.2 átfedése — mérve a beolvasztás után** (`git diff 3723a7e 95d09d0`). A 24.2 a 24.3 által
használt szerkezeteket nem változtatta, csak sorszámokat tolt el (fent átvezetve):

- `validate-steps.md`: egy új bekezdés a nem követett fájlok `⚠` soráról (a 3/b előtt, a próba-telepítés
  lépése változatlan); `09-merge-deploy-test.md`: az 1. lépés `exit 1` mondata (a 3. szakasz és a javító
  hurok változatlan); `validate-quick-flow.md`: a záró commit lépése; `07-validate.md`, `03a`, `00`,
  `analyze-gate-check.py`, `doc_parsers.py`, `main-ahead-check.py`, `failure-counter.py` érintetlen.
- `run-tests.py`: `fingerprint_version` a `results.json`-ban (a `sandbox_main` is írja, `:1473`), a két
  új `⚠` figyelmeztetés (`untracked_code_warning`, `run_wrote_warning`); a deploy-kapcsolók és a
  `cycle_tag()` változatlanok. A `run_wrote_warning` a ciklus `test-report/`-ján és a `test-runs/`-on
  kívül a futás alatt írt, nem követett utakat jelzi — a 07 új lépésének riportja (`test-report/validate/
  round-NN/dev-deploy/`) ezen belül van, így nem jelez; ha a projekt deploy-parancsa a repóba ír nem
  követett fájlt, az a `⚠` sorban látszik, és a 07 záró commitja (a 24.2 `P3`-a) a validált kódot a
  stage-elt fával veti össze — ez a 24.3 lépésére is érvényes, külön döntés nem kell (következtetés).
- `tests/lib/t0scripts.py` (+488 sor: a lánc-esetek) és `tests/lib/e2e.py` (a `break_return` teszttermék,
  a jelölő-ellenőrzés `:121` → `:132`).
- A dokumentációban a 24.2 a `quality-gates.md` új szakaszát (*A validált kód és a commitolt kód*, `:174`),
  a `troubleshooting.md` három sorát és a `conventions.md`, `cycle-artifacts.md`, `full-flow.md`,
  `centralized-ci.md` egy-egy sorát változtatta; a 9. szakasz sorszámai ehhez igazítva.

**A #13 issue — a ciklus sorszáma (mérve 2026-10-26, `main` `95d09d0`).** A jelentés a
`v3.0.0+123` (`improve-list24.2` `7799706`) telepítésén készült; a hivatkozott helyek a mai `main`-en
ugyanígy állnak:

- `prompts/scripts/cycle-open.py:103` `CYCLE_NUM_RE = re.compile(r"cycle-0*(\d+)")`, `:104` a roadmap
  címsorának mintája (`cycle|ciklus` + `\d+`), `:106` `EXISTING_RE = ^cycle-\d+[-_]`; `next_number()`
  (`:197–200`) a legnagyobb **elkezdett** szám + 1 (ág, mappa, lezárt címsor; a tervezett címsor nem
  foglal); `folder_name()` (`:203–`) `cycle-{num:02d}…`, a `bugfix-for-MM` taggel.
- A ciklusszámot egész számként olvassa (`cycle-(\d+)` / `cycle-0*(\d+)` / `int(...)`) **15 script**:
  `run-tests.py`, `analyze-gate-check.py`, `tc8-gate-check.py`, `test-inventory-check.py`, `pr-round.py`,
  `ds22-gate-check.py`, `cycle-status.py`, `main-ahead-check.py`, `cycle-open.py`, `write-scope-check.py`,
  `sonar_common.py`, `roadmap-close.py`, `phase-close.py`, `git-preflight.py`, `phase-commit.py`
  (`grep -rlE 'cycle-0\*\(\\d\+\)|cycle-\(\\d\+\)|cycle-\\d|Cycle \(\\d' prompts/scripts/*.py`). A
  `version-bump.py:81` `BUGFIX_RE = bugfix-for-\d+` (a `PATCH`-lépés jele).
- **A roadmap invariánsa egész számra épül** (2. validálási kör, mérve): a `cycle-open.py` `roadmap_state()`
  (`:362`) a `## Cycle 12.1 — … ✅` címsort `12`-nek olvassa (`ROADMAP_HEAD_RE`, `:104`) → *„dupla ciklusszám a
  roadmapban: 12”*, `exit 1` — utána minden `--create` megáll; ugyanez a `REF_RE` (`:284`, `_renumber_refs`), a
  `--renumber` (`:449`), a sorrend-ellenőrzés és az `--abandon` (`:639`, `isdigit`). A címsor-illesztés
  (`cycle[-\s]*0*{num}\b`, a `\b` a pont előtt is illeszkedik) még itt áll: `main-ahead-check.py:245–248`
  (`roadmap_closed` — mérve: a lezárt `12` címsora mellett a nyitott `cycle-12.1_bugfix_x`-re `True`, vagyis a
  felfüggesztés belépője hamisan „beolvadt”-at mond), `write-scope-check.py:257`, `git-preflight.py:51`,
  `tc8-gate-check.py:439`, `phase-close.py:74`, `cycle-status.py:248`, `roadmap-close.py:49`. A
  `roadmap-merge.py` (`CYCLE_RE`, `:107`; elhelyezés `:341–352`) a szinkronban az új címsort „a mi oldalunk új
  szakaszai után” teszi — mérve: base `11 ✅`, `12 ✅`; ours `+ 13`; theirs `+ 12.1 ✅` → `11, 12, 13, 12.1`.
- **A CI két shell-scriptje is egész számot olvas** (`prompts/ci/`, a fenti `grep` nem nézte):
  `ci-run-skill.sh:251–252, 267, 277` (`sed 's/.*cycle-\([0-9][0-9]*\).*/\1/p'` — a `feature/cycle-12.1_bugfix_x`
  ágból `12`; beolvadt PR-nél két mappa, `exit 2`), `ci-run-review-merge.sh:255` (`cycle_prefix` → `cycle-12`, a
  CI-commitok tárgysorában `:314`, `:330`, `:912`, `:1157` és a `ds22-gate-check.py --marker`-ben `:1118`).
- **A felfüggesztett ciklus a mai keretben nem futó:** `report-bug.md:69` (*„Ha nincs futó ciklus (minden
  ciklus lezárva, vagy a nyitottak mind felfüggesztettek)”*); a nyitott ciklusokat a többi ágon is a
  `cycle-open.py --list-open` keresi (`:16`, `:60`, `report-bug.md:56`), a felfüggesztést jelölve.
- Egy `cycle-11.1_…` mappát a `CYCLE_NUM_RE` `11`-nek olvasna (ütközés a lezárt 11-essel), az
  `EXISTING_RE` pedig nem ismerné fel ciklusmappának (a pont miatt) (következtetés, a regexekből).
- A mai szabály szándékos: `prompts/skills-{hu,en}/report-bug.md:164` — *„a „logikailag megelőzi”
  információt nem a szám hordozza, hanem az, hogy **előbb landol** a fő branch-en”*; a Branch 2 a
  futó ciklus felfüggesztése és a következő egész szám.
- Az issue nyitott kérdése: több korábbi ciklust javító hibánál melyikhez kötődjön az alsorszám.
- **Az eredeti terv (`list16`, `L16-D11`):** a külön hibajavító ciklus neve `cycle-KK_bugfix-for-MM_<slug>`
  (quick-flow-ban `cycle-KK_quick-flow_bugfix-for-MM_<slug>`) — a `bugfix` szó és a javított ciklus száma a
  névben van, a `KK` a következő egész szám (`improve-list16.md` 9. / `L16-D11`; ma `report-bug.md:161–165`,
  `cycle-open.py:203–217`, `--bugfix-for MM`); a `bugfix-for-MM` a merge-kor `PATCH`-lépés
  (`version-bump.py:81`). A **tizedes ciklusszámot** (`cycle-32.1`) a `list16` kifejezetten elvetette
  (`improve-list16.md:814`: *„Minden script `cycle-(\d+)`-t olvas — némán `32`-nek értené. Öt regex-hely +
  `BQ2` + roadmap-illesztés átírása lenne az ára; a `QF22`-minta ugyanezt ingyen elmondja”*).
- A jelentésben az ágens `cycle-13_quick-flow_...`-t javasolt (`bugfix-for` tag nélkül, az issue
  idővonalának 3. lépése) — a projekt munkamenete nélkül nem mérhető, hogy a tag kimaradt-e, vagy csak a
  jelentés rövidítette (nyitott; a FLOWX-JAVA fejlesztőjétől kérdezhető).
- **A dokumentáció** (`docs/{hu,en}/alespec-sdlc.md:200–220`, *Második eset — külön hibajavító ciklus*): a
  név `cycle-34_bugfix-for-32_login-500`; *„Quick-flow-val a név `cycle-34_quick-flow_bugfix-for-32_login-500`
  — előbb a flow-tag, utána a bugfix-tag”* (`:217`); ugyanígy `full-flow.md:178`, `report-bug.md:161–162`. A
  flow-tag a `list16` óta (`72d0a4b`, 2026-09-30) része a névnek.
- **A `/as-report-bug` mai irányítása — a Felhasználó elvárásával összevetve** (2026-10-26):
  | a Felhasználó elvárása | ma | eltérés |
  |---|---|---|
  | nincs futó ciklus → kérdés nélkül új, fő sorszámú `bugfix` ciklus | `report-bug.md:69`: *„Ha nincs futó ciklus … csak az Ág 2 értelmes — felfüggesztés nélkül”*; a név `cycle-KK_bugfix-for-MM_<slug>` | csak a név |
  | van futó ciklus → kérdés: a futó ciklus része legyen-e | `report-bug.md:110–117` (az irányítás szakasza, a tábla `:112–117`, ajánlás a fázis szerint, a felhasználó bármelyiket választhatja) | nincs |
  | (1) a futó ciklus része → sorszámozott `bugfix-XX/` almappa a részletekkel | Ág 1, `report-bug.md` 4. szakasz: `specs/cycle-NN-<name>/bugfix-XX/bug-report.md` (`XX` a következő szabad szám); doksi: `alespec-sdlc.md:191–197` *Első eset — a futó ciklus része* | nincs — működik |
  | (2) a futó ciklus elé → a megelőző sorszám `.X`, új ág, a futó ág érintetlen, roadmap-bejegyzés | Ág 2, `report-bug.md` 5. szakasz: a futó ág commitolva + `suspended.md` jelölő (a futó ág tartalma nem változik), új ág a friss fő ágról, `bugfix-01/`, roadmap-bejegyzés (`:166–172`); doksi: `alespec-sdlc.md:201–222` (en `208–229`) | **a sorszám**: ma a következő egész (`cycle-open.py next_number`, a tervezett roadmap-tételek tolódnak), nem `NN.X`; a név `bugfix-for-MM` (+ quick-flow-ban flow-tag) |

  Vagyis a mai keretben a folyamat (a két ág, a kérdés, az almappa, az új ág, a felfüggesztés, a
  roadmap) megvan; **új csak a sorszám** (`NN.X` a futó ciklus elé) és **a név** (`bugfix`, flow-tag és
  `-for-MM` nélkül).
- **A flow-tag gépi szerepe:** a quick-flow ciklust a scriptek a mappanévből ismerik fel — `cycle-status.py:311–314`
  (`"_quick-flow_" not in cycle_path.name`), `write-scope-check.py:478`, `cycle-open.py:217` (a név bontása).
  A `cycle-NN.M_bugfix_quick-flow_<slug>` alakban a `_quick-flow_` névrész megmarad, így ez a felismerés
  változatlanul működik (következtetés a mintákból: `"_quick-flow_" in name`).
- **A hibajavító ciklus vége és a felfüggesztett ciklus (P8; mérve 2026-10-26, az ág `46892cf`-jén):**
  - **A záró parancs ma félrevezet.** A `phase-close.py` a `09` és a `09b` sikeres zárásakor (`:457–459`)
    az `after_merge_next()`-et (`:256–260`) hívja: a roadmap első, a mostaninál nagyobb, `✅` nélküli
    címsora (`next_roadmap_cycle()`, `:168–182`) → `/as-write-spec`. A futó elé szúrt hibajavító ciklus
    (`12.1`) után ez a **felfüggesztett** 13-as. Mérve (scratchpad, git-repó, roadmap `12 ✅`, `12.1`, `13`,
    `14`; `phase-close.py --phase 09 --result pass --cycle specs/cycle-12.1_bugfix_login`): a kimenet
    `/as-write-spec input: @specs/roadmap.md, ciklus: cycle-13` — a félkész, a saját ágán felfüggesztett
    ciklus újraspecifikálása.
  - **A visszatérést ma az ágens prózája mondja**, a script parancsa mellett: `skills-{hu,en}/09-merge-deploy-test.md:444`
    és `09b-merge.md:214` (*„Hibajavító ciklusnál … nézd meg a `bugfix-01/bug-report.md` Felfüggesztett ciklus
    mezőjét: ha egy felfüggesztett ciklust nevez meg, a záró üzenetben mondd ki a visszatérést is — `git switch
    <a felfüggesztett ág>`, majd `/as-synchronize-cycle …`”*, a `list17` óta). Ugyanabban az üzenetben a
    kódblokk a fenti `/as-write-spec`-et adja; a felhasználó a kimásolható parancsot követi. Visszaváltás-ajánlat,
    a megállás fázisa és a folytatás példája nincs; másik worktree-ben álló ágra a `git switch` nem fut.
  - **Központi CI-nál (`09a`, `SDD mode: centralized`)** a `create_pr_tail()` (`:243–253`) parancs és `/clear`
    nélkül egy sort ír (`pc_09a_centralized`); a felfüggesztett ciklusról semmit. A `09a-create-pr.md` 4.
    szakasza (`:139–144`) nem említi.
  - **A forrás megvan:** a hibajavító ciklus `bugfix-01/bug-report.md`-jének `Felfüggesztett ciklus` mezője
    (`lang/{hu,en}/report-bug.md:19`: *„cycle-NN-<név> · `feature/…` ág · a fázis, ahol állt — csak külön
    hibajavító ciklusnál, egyébként `—`”*), a `report-bug` Ág 2 írja. A nyitott ágak és a felfüggesztés jele a
    `cycle-open.py --list-open` adataiban (`:263–299`, `suspended`); a felfüggesztett ciklus újraindításának
    egyetlen útja az `/as-synchronize-cycle` (a `main-ahead-check.py` 2. lépése minden más fázis-skillt megállít),
    és az A ága csak akkor enged tovább, ha a hibajavító ciklus címsora a fő branch roadmapján `✅`
    (`main-ahead-check.py --suspension`) — központi CI-nál ez a PR beolvasztásakor, nem a feladásakor teljesül.
  - **A szinkron utáni lépés** a `phase-close.py --phase synchronize-cycle` döntése (`:473–490`: quick-flow →
    validált-e; be nem dolgozott hibajegy → `/as-write-spec`; validált → `/as-validate`; van elemzési riport →
    `/as-analyze`; különben az első nyitott fázis) — a felfüggesztett ciklus mappájából számolható.
  - **No-VCS projektben** (`PR submission: n/a`, BD11) a `09` család nem zár farokkal: a `09-merge-deploy-test.md:65`
    `n/a` ága (*„a ciklus a `08-doc-sync` után lezárul: a merge-család egyetlen skillje sem fut”*) a verziót
    lépteti (`version-bump.py --no-vcs`) és a roadmapot lezárja (`✅`), `phase-close.py` hívás nélkül. A `08` záró
    farka pedig ma **hibával áll meg**: a `phase-close.py --phase 08` a `cycle_end_next()`-ben (`:229–240`) a
    `pr_submission()`-t (`doc_parsers.py:1402–1410`) hívja, amely csak `yes` / `no`-t ismer; `n/a`-ra `None` →
    `exit 2` (*„a `PR submission` mezője hiányzik vagy érvénytelen”*). Mérve (scratchpad, `- **PR submission:** n/a`,
    `phase-close.py --phase 08 --result pass`): `rc 2`; ugyanez `no`-val `/as-merge-deploy-test`. Régi hiba, a P8-tól
    függetlenül; a No-VCS felfüggesztés viszont létezik (`skills-{hu,en}/report-bug.md:179`: a jelölő a futó ciklus
    mappájába kerül).
  - **A dokumentáció** ugyanezt prózában mondja: `docs/{hu,en}/full-flow.md:186`, `alespec-sdlc.md:220–223`
    (en `:227–230`), `skills-{hu,en}/report-bug.md:181`.

## 3. Döntések

- **L24.3-D1 — A feltétel teljesülésekor a `07` valódi dev deployt és dev-tesztet futtat** a közös
  dev-környezeten (Q1). A próba-telepítés (`sandbox`) és a `package-smoke` marad, ahol ma van; a dev
  deploy a teljes kör utolsó lépése, a próba-telepítés után.
- **L24.3-D2 — Egy felismerő** (Q4). Az új szekció feltétel-táblája az egyetlen forrás arra, hogy a
  ciklus a telepítést érinti. A `Telepítési fájlok` mező megszűnik, mintái `files:` sorokká válnak; a
  KF1 mai jele `config: deploy-source` sorként él tovább. A `DA1` a táblából olvas; a terv `Telepítést
  érint` mezője marad. Igen mellett a 07 a próba-telepítést futtatja (ha van próba-cél), és ha a
  szekció kéri, a dev deployt is.
- **L24.3-D3 — A `09` első deployja marad** (Q2): a léptetett verziót újra telepíti, a dev-tesztet újra
  futtatja (a hurka változik: L24.3-D13–D15). Végrehajtási tétele nincs (a `09` 3/a–3/d változatlan; a
  hurka a P6-ban).
- **L24.3-D4 — Az útvonal a `conventions.md`-ben áll** (Q5, a Felhasználó szavaival: *„ebben az új
  szekcióban azt is szabályozzuk, hogy ha teljesülnek a feltételek, akkor ci topologiától függetlenül
  fut e a dev deploy és dev teszt a helyi gépen”*). Egy kötött mező dönt: `all` (PR-es úton is) ·
  `no-pr` (csak PR nélkül). A dev deploy mindig a fejlesztő gépén, a helyi `07`-ben fut; a PR köre
  (`pr-validate`) nem telepít, ezt a script kimondja. A `09` javító hurka (`kör-mappa: dev-test`) telepít
  (L24.3-D13).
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
  parancsával (`/as-project-setup deploy`) — a mai nem-mag mezők mintája. `ready` dev deploy vagy `ready` /
  `planned` próba-telepítés mellett a táblában legalább egy `files` sor kell (a mai `dp_c060` / `dp_c050` utóda,
  `doc_parsers.py:626–629`; a `--deploy-state` `exit 2`).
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
- **L24.3-D8 — A `07` lépése** (Q1, a próba-telepítés mintájára): a teljes kör tesztlépései közül az utolsó —
  a próba-telepítés után, a DoD- és a riport-kapuk **előtt** (ma a próba-telepítés is a kapuk előtt fut,
  `validate-steps.md:179`, VD10) —, egy scriptből: `run-tests.py --dev-deploy` (a kör mappája a `--round-dir`-rel,
  mint a `--sandbox`-nál; a verzió a `--version`-nel). A sorrend:
  előfeltétel-ellenőrzés → deploy a ciklus-címkével (`{version}` = `<VERSION>-cycle-NN-<rövid
  commit>`, mint a próba-telepítésnél) → health-check a `Rollout-időkorlát`-ig → a `dev-test` sorok
  → riport a `test-report/validate/round-NN/dev-deploy/` mappába. Kilépő kódok a próba-telepítés
  mintájára: `0` zöld vagy kimondott kimaradás (nem érinti · a szekció `no` / `undecided` · az útvonal
  nem erre az útra szól · a deploy nem `ready` · `pr-validate` kör-mappa; a `dev-test` kör-mappában
  a lépés fut, L24.3-D13) · `1` bukás →
  diagnosztika (`Hiba-diagnosztika`), a tétel a javító hurokba, ugyanazon a számlálón · `2`
  ellentmondás → megállás · `4` környezeti hiba → megállás. A `DEPLOY_LAST_SUCCESS` nem íródik (az a
  landolt verzióé). A `validate/` mappában a diagnosztikát (`Hiba-diagnosztika`) maga a `--dev-deploy` mód
  futtatja a `round-NN/dev-deploy/`-ba, a `--deploy-failure` kapcsoló nélkül (az kísérlet-blokkot kér); a
  `dev-test/` mappában lásd L24.3-D19.
- **L24.3-D9 — Egyszeri megerősítés, visszaállítás csak a végén, ha nem zöld** (Q7): a 07 az első
  dev deploy előtt egyszer kér megerősítést (a 09 3/a szövegének mintájára, a futó verzióval),
  kimondva, hogy a hurok köreiben újra telepíthet; ez a futás végéig szól. Zöld végén a példány marad.
  A hurok kimerülésekor vagy megállásakor a `Visszaállító parancs` fut (a `--deploy-failure` ága).
  `kör-mappa: dev-test` mellett a `07` nem kérdez: a `09` 3/a megerősítése a hurok köreire is szól (L24.3-D14).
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
- **L24.3-D13 — A `09` dev-teszt hurka a validálás önjavító hurka, a dev deployjal együtt** (Q8, a
  Felhasználó szavaival: *„a dev teszt ugyan olyan önjavító hurok legyen mint a validate, ne kérjen
  user beavatkozást, ő futtassa a megfelelő fix-ereket és utána újra validáljon, tehát itt újra kell
  sonar, meg code review-er”*). A `kör-mappa: dev-test` validálás teljes körének utolsó lépése az
  L24.3-D8 dev-deploy lépése, **a léptetett verzióval** (`--version`, mint a próba-telepítésnél) és a
  terv / projekt-tábla `dev-test` soraival. Egy kör tehát: javító ágensek (`as-implement-fixer`,
  `as-review-fixer`) → gyors tesztek → statikus réteg (a `Statikus és biztonsági ellenőrzések`, Sonar,
  `as-reviewer`) → nehéz tesztek → próba-telepítés → **dev deploy, health-check, dev-teszt** → DoD /
  riport-kapu → `as-test-reviewer` a zöld kör végén. A `dev-test` kör-mappában a lépés a `Deploy állapota:
  ready` mellett **mindig** fut: a feltétel-tábla, a `Dev deploy a validálásban` és a `Dev deploy útvonala` itt
  nem számít, mert a `09` már telepített. A hurok ítéletét a validálás adja
  (`pr-round.py verdict --folder dev-test`); a zöld hurok után a `09` a generált dokumentáció kapujával
  (`ds22-gate-check.py`, ahogy ma, `09-merge-deploy-test.md:326`), majd a 3/e lépéssel (riport-kapu,
  `DEPLOY_LAST_SUCCESS`) folytatja — **nem** telepít újra, és nem kér újra megerősítést —, mert az
  utolsó zöld kör már a javított kódot telepítette és tesztelte. A számláló és a korlátok a validálás
  korlátai (`failure-counter.py` alapértékei, a `dev-test` mappán) — ma is ezek, kimondva.
  Ezzel a 09 3/a lépésének „javított kód ≠ futó példány” miatti ismételt kérdése megszűnik.
- **L24.3-D14 — Megerősítés egyszer, a `09` első deployja előtt** (az L24.3-D9 mintájára): a 3/a kérdés
  kimondja, hogy bukás esetén a javító hurok emberi beavatkozás nélkül újra telepíthet a dev-környezetre
  a hurok köreiben; ez a ciklusvég végéig szól. A `09` hívja a validáló skillt **megállás nélkül**
  (a platform skill-hívásával). Ha a platform skillből nem tud skillt indítani, a mai megállás
  marad: ez platform-korlát, nem döntés — a záró üzenet a pontos parancsot adja, és a validálás után
  a `09` a 3/e lépéssel folytat.
- **L24.3-D15 — A bukás-ág egységesítése:** bukáskor a `--deploy-failure` a diagnosztikát menti, de
  **nem állít vissza** a hurok előtt (a következő kör úgyis újra telepít); a visszaállítás a hurok
  megállásakor fut (kimerülés, nem javítható, környezeti hiba) — ugyanaz a viselkedés, mint a 07 dev
  deployjánál (L24.3-D9). Megállít továbbra is: a környezeti hiba (`exit 4`, elérhetetlen cél,
  bukott előfeltétel-ellenőrzés) és a deploy-lánc első futásának bukása — ezeken a kód javítása nem
  segít. A kézi út (hibaleírás → `06` → … → `09`) csak megállás után jön, ahogy ma. A `--deploy-failure`
  alapból továbbra is visszaállít (a *Megállás* és a 3/d `exit 3` ága így hívja); a hurok előtti hívás egy új
  kapcsolóval (`--no-rollback`) csak diagnosztikát ment.
- **L24.3-D19 — A `dev-test` mappa bizonyítéka: kísérlet-blokk** (validálási lelet #4, a Felhasználó döntése:
  (a), 2026-10-26). A `kör-mappa: dev-test` hurok minden dev deployja új `## Kísérlet N` blokkot nyit a
  `test-report/dev-test/dev-test-report.md`-ben (`--dev-test-attempt`), és a dev-teszt eredményét a mappa
  gyökerébe is írja (`results.json`, a kategóriák riportjai, `deploy.log`), ahogy a `09` 3/b–3/d ma; a kör
  `round-NN/dev-deploy/` mappájában a kör saját kimenete és egy mutató a kísérlet-blokkra áll. Így a 3/e
  riport-kapuja (`report-gate-check.py --report-subdir test-report/dev-test`), a `--deploy-success` és a
  `--deploy-failure` (`dtr_last_block`) változatlanul a legutolsó kísérlet-blokkra épül; a 24.1 egyetlen,
  ember által olvasható dev-teszt riportja marad. Az ára: a kör mappája és a kísérlet-blokk ugyanazt a
  futást kétszer rögzíti (a kör mappájában mutatóval).
- **L24.3-D16 — A hibajavító ciklus neve: tizedes alsorszám és a `bugfix` szó** (Q9, #13; a Felhasználó
  szavaival: *„a bugfix szónak is benne kéne lennie és az alsorszám”*, *„a quickflow nem kéne bele … csak
  annyi hogy bugfix … az döntés attól függően, hogy mekkora a baj”*, *„azért nem írjuk bele hogy for- mert
  lehet hogy három négy ciklusból jön a hiba”*). A külön hibajavító ciklus (`/as-report-bug` 2. ága) neve
  `cycle-NN.M_bugfix_<slug>` (például `cycle-11.1_bugfix_media-leak`), az ága a `conventions.md`
  ágsablonja szerint (alapból `feature/cycle-11.1_bugfix_<slug>`). A szám a **hely**: a futó ciklus előtt,
  az utolsó előtte álló ciklus alsorszámaként (`11.1`, `11.2`, …; egy szint). A hibajavító ciklus lehet teljes ciklus vagy quick-flow —
  a hiba súlyától függő döntés (a mai irányítás flow-ajánlása szerint) —; **quick-flow-nál a flow-tag a `bugfix` után
  áll**: `cycle-NN.M_bugfix_quick-flow_<slug>` (a Felhasználó, 2026-10-26: *„a bugfix-ből is lehet quick flow vagy
  teljes ciklus … ha quick, akkor ez a névbe a bugfix után bele kell kerüljön”*; a mai sorrend fordított:
  `quick-flow_bugfix-for-MM`). A mappanév bontása a tagok után kötelezően `_`-t vár
  (`cycle-<id>(?:_bugfix(?=_))?(?:_quick-flow(?=_))?_<slug>`), így egy teljes flow-s hibajavító ciklus `quick-flow-…`
  kezdetű slugja nem bomlik félre. **Nincs `-for-MM`**
  (a hiba több ciklusból is eredhet; hogy melyik(ek)ből, azt a `bugfix-01/bug-report.md` mondja). A
  `bugfix` tag a merge-kor `PATCH`-lépés (a `version-bump.py` jele a `bugfix-for-\d+` helyett). A
  ciklusszám a scriptekben számsor (`(11, 1)` < `(11, 2)` < `(12,)`), egyetlen közös olvasóval. A
  `list16` (`L16-D11`) tizedes-elvetése és a `cycle-KK_bugfix-for-MM_<slug>` / `cycle-KK_quick-flow_bugfix-for-MM_<slug>`
  séma ezzel felülíródik.
- **L24.3-D17 — A sorszám szabálya** (a Felhasználó, 2026-10-26): *„ha nincs futó ciklus, nincs kérdés, mert
  nyitunk egy új fő sorszámú bugfix prefixű ciklust”* → `cycle-NN_bugfix_<slug>`, `NN` a következő egész (a mai
  `next_number`). Ha van futó ciklus, és a felhasználó a futó ciklus **elé** kéri (Ág 2): *„Ha volt egy korábbi
  lezárt 12-es és most a 13-ason vagyunk, akkor a kettő közé ékeljük be a 12.1-et”* → a szám a futó ciklus
  előtti ciklus száma + `.X` (a következő szabad alsorszám: `12.1`, `12.2`, …), ez jelzi, hogy időben megelőzi a
  futó ciklust; a roadmapban a futó ciklus elé kerül, a tervezett tételek **nem tolódnak** (a mai `renumbered`
  ág ezen az úton nem fut). Új ág a fő ágról; a futó ciklus ágához a mai módon (commit + `suspended.md`) sem
  nyúl másképp. **A `--before <NN>` számítása:** az alap a legnagyobb elkezdett egész, amely kisebb a futó (vagy
  felfüggesztett, L24.3-D20) ciklus számánál — nem `NN − 1`; ha nincs ilyen (a futó a `01`), az alap `0`
  (`cycle-00.1_bugfix_<slug>`); az alsorszám az alapon a következő szabad (egy már beolvadt `12.1` mellett
  `12.2`). Az egész rész kétjegyű, mint ma (`cycle-05.1_bugfix_<slug>`). A roadmapban a fő ág roadmapján az
  első, a `12.1`-nél nagyobb számú címsor elé kerül (ha nincs ilyen, a lezárt címsorok után, a tervezettek
  elé); a futó ciklus ágán a sorrendet a szinkron (`roadmap-merge.py`, a számsor szerint) állítja helyre.
  Futó ciklus nélkül a tervezett tételek a mai módon tolódnak (`renumbered`); csak a `--before` úton nem.
- **L24.3-D20 — Felfüggesztett és futó hibajavító ciklus** (a 2. validálás 7. lelete, a Felhasználó döntése
  2026-10-26: *„(a), de mivel külön branch-en van a futó 13-as, meg kell nézze, hogy nincs-e suspended-es nyitott
  ciklus másik branch-en. És még valami, futó bugfix-et nem előzhet meg másik bugfix. Tehát érzékelnie kell,
  mikor egy futó bugfix alatt kiadom a /as-report-bug parancsot, hogy ami jelenleg fut az nem normál ciklus,
  hanem bugfix.”*). (1) A **felfüggesztett, nyitott ciklus a számozásban futónak számít**: a `/as-report-bug`
  minden ágon megkeresi a nyitott ciklusokat (`cycle-open.py --list-open`, a helyi és a távoli-követő ágak),
  és ha egy felfüggesztett normál ciklus áll (például a 13-as egy beolvadt `12.1` után), az új hibajavító ciklus
  elé kerül (`12.2`), nem új fő sorszámot kap; felfüggesztett ciklusba nem ír (az Ág 1 itt nem kínálható), a
  kérdés elmarad. A „nincs futó ciklus” (új fő sorszám) csak akkor áll, ha egy nyitott ciklus sincs, egyik ágon
  sem. (2) **Futó hibajavító ciklust nem előzhet meg másik hibajavító ciklus:** a `/as-report-bug` a futó
  ciklus nevéből (`_bugfix` tag, a régi `bugfix-for-MM` is) felismeri, hogy hibajavító ciklus fut, és ilyenkor
  az Ág 2 („elé”) nem kínálható — az új hiba a futó hibajavító ciklus része lesz (Ág 1, `bugfix-XX/` almappa)
  (a Felhasználó megerősítette, 2026-10-26: *„A futó bugfix része lesz”*), kérdés nélkül. A `cycle-open.py
  --before` egy hibajavító ciklusra mutató `NN`-re `exit 2`-vel megáll (a gépi őr). Egy már felfüggesztett
  ciklusnál az Ág 2 1–2. lépése (a futó ág commitja, a jelölő) kimarad.
- **L24.3-D21 — A felfüggesztés kapuja minden nyitott hibajavító ciklust néz** (a 3. validálás 3. lelete, `Q13`, a
  Felhasználó döntése: (b), 2026-10-26). A `suspended.md` jelölő nem változik (a felfüggesztett ciklus ágához nem
  nyúlunk). A `main-ahead-check.py --suspension` (`:271–298`) a jelölőben nevezett hibajavító ciklus mellett
  minden ágon (a `cycle-open.py --list-open` adataival) megnézi, áll-e nyitott hibajavító ciklus a felfüggesztett
  ciklus száma előtt (`12.1`, `12.2`, …); ha igen, `exit 1`, a nyitott ciklus(ok) nevével, egy új `mac_*`
  üzenettel (hu, en). Verziókezelés nélkül csak a jelölőt nézheti (kimondva).
- **L24.3-D18 — A régi ciklusokhoz nem nyúlunk** (a Felhasználó: *„Nem kell régi ciklushoz nyúlni … A 12-höz nem
  nyúlunk”*): a meglévő mappák, ágak, roadmap-címsorok változatlanok; az olvasó a számukat olvassa. A `version-bump.py` `PATCH`-jele a ciklus-azonosító utáni helyhez kötött `bugfix` tag:
  `^cycle-0*\d+(?:\.\d+)?(?:_quick-flow)?_bugfix(?:_|-for-\d+_)` (az új `_bugfix_` és `_bugfix_quick-flow_`, a régi
  `_bugfix-for-MM_` és `_quick-flow_bugfix-for-MM_` név) — egy normál quick-flow ciklus `bugfix-…` kezdetű
  slugja (`cycle-05_quick-flow_bugfix-login`) így nem lesz `PATCH` (mérve: a puszta `_bugfix[-_]` erre
  illeszkedne).
- **L24.3-D22 — Mikor szól** (`Q14`, a Felhasználó döntése 2026-10-26: *„09, 09b, központi 09a”*; a No-VCS
  `Q16`). A `phase-close.py` sikeres zárásnál — `09` (PR nélküli beolvasztás; No-VCS-ben az `n/a` ág vége, L24.3-D25),
  `09b` (a PR helyi beolvasztása), és `09a` csak `SDD mode: centralized` mellett (a PR feladása; izolált úton a `09b`
  szól) — megnézi: a lezárt ciklus hibajavító (`cycle_ids.is_bugfix`), és a `bugfix-01/bug-report.md` `Felfüggesztett
  ciklus` mezője egy ciklust nevez meg (nem `—`). **A párosítás:** a mező első `cycle-…` tagjának azonosítója
  (`cycle_ids.parse`) a `cycle-open.py --list-open` sorainak `id` mezőjére; az ágat, a `ref`-et és a mappát a
  `--list-open` adja, nem a mező; a sor `suspended: true` kell (No-VCS-ben: a munkafában a mappa, benne a
  `suspended.md`). Ha nincs ilyen sor: a farok a mai. Ha a felfüggesztett ciklus előtt egy **másik nyitott hibajavító
  ciklus** is áll (a D21 szabálya: `12.2`), a felfüggesztett ciklus még vár — a farok ezt mondja ki, és annak a
  hibajavító ciklusnak a folytatását adja (ugyanígy: az ága, a fázisa, a parancsa). **A keresésből a lezárt ciklus
  kimarad** (a `--cycle` azonosítója), akkor is, ha az ága a `--list-open` szerint még nyitott: központi `09a`-n a PR
  még nyitott, `09b`-n a beolvasztás a szolgáltatónál történt (`gh pr merge`), a helyi fő ág nem tud róla. **No-VCS-ben**
  (a felismerés a `conventions.md` VCS-mezőjéből, a `phase-commit.py:208` `is_no_vcs()` mintájára, nem a git
  hiányából) a „másik nyitott hibajavító ciklus” vizsgálata elmarad (a `--list-open` ott üres; a D21 mintája).
- **L24.3-D23 — Mit ír: a figyelmeztetés, a megállás helye és a folytatás példája, a scriptből** (`Q15`,
  a Felhasználó döntése: *„Kérdez, vált, teljes példa”*). A farok determinisztikus, a `phase-close.py` írja
  (nem az ágens prózája): (1) egy figyelmeztető bekezdés — a hibajavító ciklus kész, a felfüggesztett ciklus
  (`<név>`, ág `<ág>`) most folytatható; a fázis, ahol megállt: a kiolvasott mappa fázis-státuszaiból
  (`phase_states`, az első le nem zárt fázis), a mező harmadik tagja csak akkor, ha a mappa nem olvasható; (2) a
  kimásolható parancs a roadmap-következő **helyett**: `/as-synchronize-cycle input: @specs/<felfüggesztett ciklus>`
  (a felfüggesztett ciklus csak ezzel indul újra), előtte a `/clear` sora; (3) a szinkron utáni várható lépés — a
  felfüggesztett ciklus mappáját a script a saját ágáról olvassa (`git archive <ref> specs/<mappa>`, kibontva
  `<tmp>/specs/<mappa>` alá, **a mappanév változatlan**, mert a quick-flow felismerése a névből történik), és rá a
  `synchronize-cycle` zárásának döntését alkalmazza: közös függvény, `sync_next(c, shown)` (a `:473–490` kiemelve; a
  fájlokat a `c` mappából olvassa, a parancsba a `shown` útvonal kerül — `specs/<mappa>`, nem az ideiglenes; a mai
  `synchronize-cycle` ág viselkedése nem változik). Példa egy `06`-nál álló ciklusra (van `analyze-report.md`):
  *„a szinkron után várhatóan: `/as-analyze input: @specs/cycle-13-…` — a friss fő ágon újraelemzés, utána ott
  folytatódik, ahol állt”*. No-VCS-ben a mappa a munkafából olvasódik. **Központi `09a`-n** felfüggesztett ciklusnál a
  `pc_09a_centralized` helyett a `pc_resume_09a_centralized` áll: a PR körét a CI viszi; ha a PR beolvadt, a
  felfüggesztett ciklus a lenti paranccsal folytatható (előtte `/clear`) — a szinkron addig megáll, mert a fő branch
  roadmapján még nincs `✅`; ha a PR köre bukik, a javítás a hibajavító ciklus ágán folyik. Utána a kódblokk, a
  várható lépés és a kérdés. A `09:444` és a `09b:214` prózája helyett egy mondat: a visszatérést a script farka
  adja. Új `ui` kulcsok (`pc_resume_*`) mindkét nyelven.
- **L24.3-D24 — A visszaváltás felajánlása.** A farok utolsó sora a kérdés: *„Visszaváltsak most a `<ág>`
  ágra?”* — a skill (`09`, `09a`, `09b`) erre az egy kérdésre a „szó szerint, utána semmi” szabály kivételeként
  vár: igenre tiszta munkafán (`git status --porcelain` üres) `git switch <ág>`, és kiírja, hogy most `/clear`,
  majd a fenti parancs; nem tiszta munkafán nem vált, megmondja, mi nem tiszta. Ha az ág **másik worktree-ben**
  áll (`git worktree list --porcelain`, a `branch refs/heads/<ág>` sor), kérdés nincs: a farok a `cd <útvonal>` sort
  adja, és hogy ott, új munkamenetben jön a parancs. A `--list-open` távoli-követő (`remote_only`) ágánál a váltás
  `git switch <ág>` (a git a követő ágat maga hozza létre). **CI-futásban** (`AS_CI_RUN=1`, vagy a
  `main-ahead-check.py` CI-jelei — a `09a` a `ci-run-skill.sh` alatt is fut, ahol egy kérdés megállás) a farok a
  figyelmeztetést és a parancsot adja, a kérdés sorát nem, és a skill nem vált ágat. **No-VCS-ben** nincs ág és
  nincs kérdés, csak a figyelmeztetés és a parancs.
- **L24.3-D25 — No-VCS: a ciklusvég farka a `09` `n/a` ágára vezet, és a folytatás ott szól** (`Q16`, a
  Felhasználó döntése 2026-10-26: *„08→09 n/a, ott szól”*). (1) A régi hiba javítása: a `phase-close.py`
  `cycle_end_next()` — a `08` **és** a `validate-quick-flow` farka is ezt hívja — a nyers mezőt nézi (`rm_field`, ahogy
  az `undecided`-et): `PR submission: n/a` → `/as-merge-deploy-test` (annak `n/a` ága a No-VCS ciklusvég:
  verzióléptetés + roadmap `✅`), nem `exit 2`. A `pr_submission()` **nem változik** (`True` / `False` / `None`): egy
  szöveges `"n/a"` visszatérési értéket három hívó igaznak, azaz PR-es projektnek olvasna (`phase-close.py:403`,
  `phase-commit.py:447`, `:486`). A hiányzó és az érvénytelen érték továbbra is `exit 2`; a `pcl_no_pr_submission`
  üzenete a megengedett értékek közt az `n/a`-t is sorolja. (2) A `09-merge-deploy-test.md` `n/a` ága (`:65`, mindkét
  nyelven) a roadmap lezárása után a `phase-close.py --phase 09 --result pass` farkát is kiírja — így a No-VCS ciklus
  vége is zár farokkal (normál ciklusnál a roadmap-következő; hibajavító ciklusnál a D23 folytatás-farka, a `✅`
  után, így a szinkron azonnal továbbenged). (3) A „No-VCS-ben a ciklus a `08` után lezárul, a ciklusvég egyetlen
  skillje sem fut” állítás a D25 után nem igaz; átírandó: az `/as-merge-deploy-test` `n/a` ága fut (verzió, roadmap
  `✅`, záró farok), a PR-es skillek nem — `lang/{hu,en}/00-project-setup.md:153` (a `conventions.md` sablonja),
  `skills-{hu,en}/00-project-setup.md:251`, `skills-{hu,en}/09-merge-deploy-test.md:65` saját mondata,
  `docs/{hu,en}/conventions.md:26`. A `08` és a `validate-quick-flow` kézi farka (`lang/{hu,en}/08-doc-sync.md`,
  `lang/{hu,en}/validate-quick-flow.md:24`, `:28`) a `n/a` ágat is megnevezi.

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
| Q8 | (a Felhasználó új témája) A PR nélküli ciklusvég dev-tesztje legyen ugyanolyan önjavító hurok, mint a validálás, beavatkozás nélkül, újra Sonarral és kódreview-val? | lezárva (a Felhasználó kérése) | igen; a megvalósítás módja (a dev deploy a validálási kör része, egyszeri megerősítés, visszaállítás csak megálláskor) precedensből | L24.3-D13–D15 |
| Q9 | (#13) Hogyan kapjon sorszámot és nevet a futó ciklus elé beszúrt hibajavító ciklus? | lezárva | tizedes alsorszám + a `bugfix` szó: `cycle-11.1_bugfix_<slug>`, quick-flow-nál `cycle-11.1_bugfix_quick-flow_<slug>`; `-for-MM` nincs a névben | L24.3-D16 |
| Q10 | Mi a sorszám futó ciklus nélkül és a futó ciklus elé; mi legyen a régi nevű ciklusokkal? | lezárva | futó nélkül új fő sorszám; a futó elé a megelőző szám `.X`; régihez nem nyúlunk | L24.3-D17, D18 |
| Q11 | (validálási lelet #4) Honnan veszi a `09` 3/e a zöld hurok bizonyítékát? | lezárva | (a) a hurok dev deployja új kísérlet-blokkot nyit, a mappa gyökerébe is ír | L24.3-D19 |
| Q12 | (2. validálás, 7. lelet) Felfüggesztett ciklus mellett új hiba: új fő sorszám vagy a felfüggesztett elé? | lezárva | (a) a felfüggesztett futónak számít (minden ágon keresve); futó hibajavító ciklust másik nem előzhet meg | L24.3-D20 |
| Q13 | (3. validálás, 3. lelet) A felfüggesztett ciklus kapuja egy második hibajavító ciklus mellett: a jelölő átírása vagy a kapu szigorítása? | lezárva | (b) a kapu minden nyitott hibajavító ciklust néz, a jelölő marad | L24.3-D21 |
| Q14 | (a Felhasználó késői kérése, P8) Hol szóljon a hibajavító ciklus vége a felfüggesztett ciklusról? | lezárva (2026-10-26) | `09` és `09b` a beolvasztás után, központi CI-nál a `09a` a PR feladása után (izolált PR-es úton a `09b`) | L24.3-D22 |
| Q15 | Hogyan ajánlja fel a visszaváltást és a folytatást? | lezárva (2026-10-26) | a script írja a figyelmeztetést, a megállás fázisát, a szinkron parancsát és a várható folytatást; az ágens megkérdezi, visszaváltson-e, és igenre vált | L24.3-D23, D24 |
| Q16 | (4. validálás, 3. lelet; mérve: a `08` farka No-VCS-ben ma `exit 2`) No-VCS-ben, ahol a `09` család nem zár farokkal, hol szóljon a hibajavító ciklus vége? | lezárva (2026-10-26) | a `08` farka `n/a` mellett a `/as-merge-deploy-test`-re vezet (a régi hiba javítva), és a `09` `n/a` ága a roadmap `✅` után a záró farkat is kiírja — ott szól, váltás-kérdés nélkül | L24.3-D22, D25 |

Precedensből döntve, kérdés nélkül (a validálásnál felülvizsgálható): a nem `ready` deploy kimondott
kihagyás (L24.3-D7, a nem-mag mezők mintája); a diff-találat a 07 belépőjén drift (L24.3-D10, 7/s); a
ciklus-címke mint verzió és a `DEPLOY_LAST_SUCCESS` érintetlensége (L24.3-D8, a próba-telepítés
mintája); a quick-flow csak a `files:` fajtát méri (L24.3-D11); a `09` hurkában a dev deploy a
validálási kör része, nem külső hurok (L24.3-D13, egy mechanizmus — 7/v (a)); a visszaállítás csak
megálláskor (L24.3-D15, a Q7 válaszának mintájára).

## 5. Végrehajtási csomagok

- **P1 — A `conventions.md` új szekciója és az olvasók** (L24.3-D2, D5, D12): a sablon
  (`prompts/lang/{hu,en}/00-project-setup.md`; a `### Próba-telepítés` `Telepítési fájlok` mezője
  ki, az új `##` szekció be, a `## Deploy a teszt-környezetre` bevezetője a 07-es dev deployjal);
  `status-keys.json` (a szekció, a két mező, a tábla fejlécei, az új `ui` kulcsok mindkét nyelven);
  `doc_parsers.py` (a feltétel-tábla olvasója; `deploy_state()` a `files:` mintákat a táblából adja;
  a két kötött mező a `BOUND_FIELDS`-be; `CONVENTIONS_FORMAT = 5`); `conventions-check.py`;
  `main-ahead-check.py` üzenetei; az `00` skill (`prompts/skills-{hu,en}/00-project-setup.md`): a
  javasolt-értékes tábla új sora, a `deploy` szakasz-argumentum, a `frissítés` átvezetése; T0: az
  olvasó esetei, a `conventions-check/values` bővítése, `readers/deploy-state-no-files-row` (D5), a
  `tests/t0-data/*/conventions.md` és a `tests/lib/t0scripts.py` `DEPLOY` töredéke (`:37–39`) átvezetése
  `5`-ös formátumra, a `tests/lib/e2e.py:132` jelölő-ellenőrzése `5`-re.
- **P2 — A terv számonkérése** (L24.3-D6, D7): `analyze-gate-check.py` — `deploy_signals()` a
  feltétel-táblából (`files` + a három `config` érték), az új `DA4` (mező, `dev-test` sor,
  `Dev-konfiguráció` lefedettség); `doc_parsers.py` — a két új terv-mező olvasója; a terv sablonja
  (`03a`: `Dev deploy a validálásban`, `Dev-konfiguráció`, kalibrációs minta mindkét értékre; `03b`: a
  `dev-test` sor kötelessége `DA4` mellett); `shared-{hu,en}/quality-check-plan-code.md`,
  `quality-check-plan-test.md`, `fix-mode-plan.md`; `agents-{hu,en}/as-analyzer.md` (a `DA1` mondata a
  táblára); T0: `analyze-gate-check/deploy-conditions-files`, `…-config-env`, `…-config-deploy-source`,
  `analyze-gate-check/da4-missing-field`, `…-no-dev-test-row`, `…-dev-config-coverage`,
  `…-route-no-pr` (a PR-es projektben `no-pr` mellett a `DA4` nem él), `…-deploy-not-ready`.
- **P3 — A `07` lépése** (L24.3-D1, D4, D8, D9, D10): `run-tests.py` — az új dev-deploy mód (`--dev-deploy`) (a kihagyások
  okkal, a deploy, a health-check, a `dev-test` sorok, a riport, a bukás-ág a `--deploy-failure`
  diagnosztikájával, a visszaállítás a kimerüléskor); a `07` belépőjének diff-újramérése a
  `validate-gate-check.py` `--stage start` ága (a belépő már ezt hívja, `07-validate.md:104`); a
  `validate-gate-check.py` `--stage close`: a `dev-deploy` kategória a várt kategóriák közé kerül, ha a D8
  feltételei teljesülnek (a felismerés a `run-tests` modulból, mint a `sandbox`-nál, `:975–985`); a
  `shared-{hu,en}/validate-steps.md` új lépése és kilépő-kód táblája, és a `:187` hibás példájának javítása
  (`--sandbox --version <próba-verzió>`, üresen a ciklus-címke); a `skills-{hu,en}/07-validate.md`
  egyszeri megerősítése (új `lang/{hu,en}` include, ha a 09-é nem használható szó szerint);
  `shared-{hu,en}/fix-mode-implement.md` (a dev-deploy tétel bemenete: a riport és a diagnosztika);
  `report-gate-check.py` / `round-log.py`, ha a kör lépés-táblája új sort kap; T0:
  `run-tests/dev-deploy-skip-reasons`, `…-pass`, `…-fail-diag`, `…-env-error`, `…-rollback-on-stop`,
  `…-pr-validate-skip`, `validate-gate-check/diff-deploy-drift`, `validate-gate-check/dev-deploy-expected`; ha a mód új scriptbe kerül, a neve a
  `REQUIRED_SCRIPT_CASES`-be.
- **P4 — A másik út** (L24.3-D11): `skills-{hu,en}/validate-quick-flow.md` (a felismerés a `files:`
  sorokból, a dev-deploy lépés); `run-tests.py` `quick_flow_deploy_affected()` a táblából; a
  `skills-{hu,en}/quick-flow.md` legfeljebb szóváltozással; a telepített `as-quick-flow` mérete ≤ 445
  mindkét nyelven (mérve); T0: `run-tests/quick-flow-deploy-conditions`.
- **P6 — A `09` önjáró dev-teszt hurka** (L24.3-D13–D15): `skills-{hu,en}/09-merge-deploy-test.md`
  (3/a: a kérdés kimondja a hurok újra-deployját; a „Dev-teszt bukása” szakasz: diagnosztika
  visszaállítás nélkül, a validáló skill hívása megállás nélkül, zöld hurok után a 3/e, nem a 3/a;
  „Megállás”: a visszaállítás itt fut); `lang/{hu,en}/09-merge.md` (a deploy-megerősítés és a bukás
  üzenete); `skills-{hu,en}/07-validate.md` és `validate-quick-flow.md` paramétertáblája (`dev-test`
  kör-mappában a dev-deploy lépés fut, a léptetett verzióval); `shared-{hu,en}/validate-steps.md`
  (a lépés a `dev-test` mappára); `run-tests.py` (`--deploy-failure --no-rollback`, a dev-deploy mód
  `--version`-nel, a `dev-test` mappában kísérlet-blokkal és a gyökérbe írt eredménnyel — L24.3-D19); T0:
  `run-tests/dev-deploy-dev-test-folder` (`no` szekcióval is: a lépés fut), `run-tests/dev-deploy-attempt-block`
  (új kísérlet-blokk; a 3/e riport-kapuja és a `--deploy-success` a zöld blokkra zöld),
  `run-tests/deploy-failure-no-rollback`, a meglévő `run-tests/dev-test-*` esetek változatlanul zöldek (a `--deploy-failure` alapviselkedése nem
  változik, L24.3-D15).
- **P7 — A hibajavító ciklus sorszáma és neve** (L24.3-D16–D18, D20, D21, #13): egy közös ciklusazonosító-olvasó —
  új modul `prompts/scripts/cycle_ids.py` (`CYCLE_ID_RE` = `cycle-0*(\d+(?:\.\d+)?)`, `parse()` → számsor,
  `sort_key()`, `format()` → `12` / `12.1`, a mappanév bontása `cycle-<id>[_bugfix][_quick-flow]_<slug>`, a régi `cycle-<id>[_quick-flow][_bugfix-for-MM]_<slug>` olvasva); a 15
  ciklusszám-olvasó script (2. szakasz) erre áll át; `cycle-open.py`: `--bugfix` (a `--bugfix-for MM` helyett,
  a név `cycle-NN_bugfix_<slug>`, quick-flow-nál `cycle-NN_bugfix_quick-flow_<slug>`) és `--before NN` (a futó ciklus előtti szám `.X`, a következő
  szabad alsorszám, L24.3-D17; ezen az úton nincs `renumbered`; hibajavító ciklusra mutató `NN`-re `exit 2`,
  L24.3-D20 — a `NN` ciklus mappáját vagy ágát (helyi, távoli, `specs/`) a `cycle_ids` bontásával olvassa: `_bugfix`
  vagy `bugfix-for-MM` tag → `exit 2`); `list_open()` (`:259–267`): a mappa visszaesési keresése a `cycle_ids`
  számsorával (a `12.1` ág nem a beolvadt `12`-es mappát kapja, előtagos ágsablonnál sem), az `EXISTING_RE`, a `:217` bontás a `cycle_ids` közös bontásával (a tagok után kötelező `_`, az új és
  a régi sorrend); a roadmap invariánsa a számsoron: `roadmap_state()` (a dupla szám, a sorrend és a lyuk
  számsorral; az alsorszám nem lyuk és nem foglal egész számot), `REF_RE` / `_renumber_refs` (a `Cycle 12.1`
  hivatkozás nem a `12`-é), `--renumber` (az alsorszámos blokk a helyén marad), `--abandon` az alsorszámmal; a quick-flow felismerése a `_quick-flow_` névrészből marad (`cycle-status.py:314`, `write-scope-check.py:478`;
  az új sorrendben is illeszkedik); `version-bump.py` `BUGFIX_RE` → a D18 mintája
  (`^cycle-0*\d+(?:\.\d+)?(?:_quick-flow)?_bugfix(?:_|-for-\d+_)`); `phase-close.py:468`; a roadmap címsora `## Cycle 12.1 — <cím> (bugfix)`; a címsort a `cycle_ids` egyetlen illesztője olvassa
  (`heading_id()`, a pontos számsorral: a `12` címsora nem egyezik a `12.1`-re, és fordítva), hívói:
  `cycle-status.py:248`, `roadmap-close.py:49`, `main-ahead-check.py:248`, `write-scope-check.py:257`,
  `git-preflight.py:51`, `cycle-open.py:104`, `:284`, `tc8-gate-check.py:439`, `phase-close.py:74`;
  `roadmap-merge.py`: az új ciklus-szakasz a számsor szerinti helyére kerül; `main-ahead-check.py --suspension`
  (L24.3-D21: minden nyitott hibajavító ciklus a felfüggesztett előtt, a `--list-open` adataival; új `mac_*` kulcs); a CI két scriptje
  (`prompts/ci/ci-run-skill.sh:251–277`, `ci-run-review-merge.sh:255`) a pontot is olvassa
  (`cycle-0*\([0-9][0-9]*\(\.[0-9][0-9]*\)\{0,1\}\)`, a számok összevetése szövegként, vezető nullák nélkül); a promptok mindkét
  nyelven: `skills-{hu,en}/report-bug.md` (4–6. pont, a frontmatter, a `:164` „nem a szám hordozza” mondata),
  `lang/{hu,en}/report-bug.md` (sablonok, a címsor-szabály; az `Érintett ciklus` mező egy vagy több ciklus —
  `cycle-MM[, cycle-KK]` —, az irányítás kérdése is így nevezi; az `alespec-issue.py:111` olvasója nem változik);
  a `report-bug.md` irányítása: a nyitott ciklusok minden ágon, a felfüggesztett futónak számít, futó
  hibajavító ciklusnál az Ág 2 nem kínálható (L24.3-D20); `lang/status-keys.json` (a `co_*bugfix*` és a
  `vb_reason_bugfix` kulcs mindkét nyelven, az új kapcsolók súgója); `tests/t0-data/*/conventions.md` (a
  verziózás mondata, `after-03b-hu/conventions.md:107`); a promptok `_quick-flow_` mappanév-állításai
  (`09-merge-deploy-test.md:58`, `quick-flow.md:103`, `09b-merge.md:124`, mindkét nyelven) a
  `cycle-NN.M_bugfix_quick-flow_<slug>` alakkal kiegészítve; és a `bugfix-for` / `cycle-open` minden további
  előfordulása (mérve: `01-add-cycles`, `02-write-spec`, `quick-flow`, `small-change`, `09-merge-deploy-test`,
  `09b-merge`, `shared-*/git-preflight.md`, `lang/*/00-project-setup.md` — szakaszonként újramérve); T0:
  `cycle-ids/parse-sort` (`11` < `11.1` < `11.2` < `12`), `cycle-open/bugfix-no-running` (`cycle-14_bugfix_x`),
  `cycle-open/bugfix-before-running` (futó 13 → `cycle-12.1_bugfix_x`, a roadmap nem tolódik),
  `cycle-open/bugfix-before-merged-sub` (beolvadt `12.1`, felfüggesztett 13 → `12.2`), `cycle-open/bugfix-before-first`
  (futó `01` → `00.1`), `cycle-open/bugfix-padding` (`05.1`), `cycle-open/bugfix-before-bugfix` (`--before` egy
  hibajavító ciklusra → `exit 2`, három esettel: `12.1`, `cycle-14_bugfix_x`, régi `cycle-34_bugfix-for-32_x`),
  `cycle-open/list-open-subcycle` (beolvadt `cycle-12-…` mappa, `<jira>`-előtagú ágsablon: a nyitott
  `cycle-12.1_bugfix_x` ág a saját mappájával a kimenetben, egy felfüggesztett `13` `suspended: true`-val), `cycle-open/bugfix-quick-flow-name` (`cycle-14_bugfix_quick-flow_x`),
  `cycle-ids/split` (új, régi és `quick-flow-…` slugú név), `cycle-open/check-roadmap-subcycle` (`12 ✅`,
  `12.1 ✅`, `13` → `exit 0`, utána egy `--create` zöld), `cycle-open/abandon-subcycle`,
  `main-ahead-check/suspension-subcycle` (`12 ✅`, `12.1` nyitott → `mac_susp_pending`),
  `main-ahead-check/suspension-later-bugfix` (`12.1 ✅`, nyitott `12.2` más ágon → `exit 1`, az új üzenettel),
  `roadmap-merge/subcycle-order` (→ `11, 12, 12.1, 13`), a `ci-run-skill` feloldó esetei közé egy
  `cycle-12.1_bugfix_x` ág egy `cycle-12-x` mappa mellett, `cycle-open/branch-ref-format` (`git
  check-ref-format`; mérve: `feature/cycle-12.1_bugfix_x` érvényes), `version-bump/bugfix-tag` (új és régi név → `PATCH`; negatív: `cycle-05_quick-flow_bugfix-login` → `MINOR`), `cycle-status/subcycle-order-and-flow`, `roadmap-close/subcycle-heading`, és a 15 script mindegyikére
  egy `…/subcycle-folder` eset (`cycle-12.1_bugfix_x` nem ütközik a `12`-vel); a meglévő `bugfix-for` T0-esetek
  (`t0scripts.py:562`, `:2754–2765`) az új névre; a `cycle_ids.py` a `REQUIRED_SCRIPT_CASES`-be.
- **P5 — Meta-prompt, söprés, záró próbák** (a dokumentáció a P1–P4 és a P6 commitjában frissül, a
  9. szakasz `csomag` oszlopa szerint; a P5 ellenőrzi, hogy minden sor át van-e vezetve; a meta-prompt
  workflow-sora a `07`-nél és a `09`-nél, a `7/v` elv kiegészítése egy mondattal és egy „Prompt-módosításnál” kérdéssel, a
  kör összefoglalója az „aktuális állapot” részben); `docs-tree-check.py`, `product-text-check.py
  --check`, `lang-parity-check.py` (+ `--strict`); a referencia-jegyzék elfogadása (`--type auto
  --level 0 --accept`, a Naplóban az indok: új szekció, új mezők, formátum `5`; a `cycle-open` új kapcsolói, P7); a keret-teszt a
  tervvel (6.1).
- **P8 — A hibajavító ciklus vége visszavezet a felfüggesztett ciklushoz** (L24.3-D22–D25; a Felhasználó
  késői kérése, a P5 után): `phase-close.py` — a felfüggesztett ciklus felismerése (a `bugfix-01/bug-report.md`
  mezőjének azonosítója a `cycle-open.py --list-open` `id`-jére, a lezárt ciklus kihagyásával; No-VCS-ben a
  munkafa), a `sync_next(c, shown)` kiemelése a `synchronize-cycle` ágából (`:473–490`), a mappa kiolvasása az
  ágról (`git archive`, a mappanév megtartásával), a megállás fázisa (`phase_states`), a worktree felismerése, a
  CI-futás (kérdés-sor nélkül), a `09` / `09b` ága (`after_merge_next` helyett a folytatás) és a `09a` központi ága
  (`create_pr_tail`, `pc_resume_09a_centralized`); a `cycle_end_next()` `n/a` ága a nyers mezőből (D25; a `pr_submission()` változatlan); a No-VCS felismerése a
  VCS-mezőből (`is_no_vcs()` mintájára); a docstring döntési forrásai
  és a Kimenet-felsorolás új eleme (hibajavító ciklus végén a folytatás-farok, utolsó sora a visszaváltás kérdése);
  `lang/status-keys.json` (`pc_resume_*`; a `pcl_no_pr_submission` az `n/a`-val; hu, en);
  `lang/{hu,en}/09-merge.md` — a három záró sablon „szó szerint” mondata (`:20`, `:141`, `:165`): *„ha az utolsó
  sora a visszaváltás kérdése, várd meg a választ”*, és a kézi farkuk (ha a script nem futtatható);
  `lang/{hu,en}/08-doc-sync.md` és `lang/{hu,en}/validate-quick-flow.md:24`, `:28` kézi farka (`n/a`); a No-VCS
  ciklusvég mondata: `lang/{hu,en}/00-project-setup.md:153`, `skills-{hu,en}/00-project-setup.md:251`;
  `skills-{hu,en}/09-merge-deploy-test.md:444` és `:65` (`n/a` ág: a saját mondata és a záró farok), `09b-merge.md:214`, `09a-create-pr.md` 4. szakasz (a kérdés és a váltás szabálya, D24),
  `skills-{hu,en}/report-bug.md:181`; a dokumentáció (9. szakasz, `P8` sorok) és a meta-prompt ugyanebben a
  commitban; T0: `phase-close/bugfix-resume-09` (git-repó, felfüggesztett 13 a saját ágán, `06`-nál állt, van
  `analyze-report.md` → a parancs `/as-synchronize-cycle input: @specs/cycle-13-…`, nem `/as-write-spec`; a várható
  lépés `/as-analyze input: @specs/cycle-13-…`; a kérdés az utolsó sor; nincs ideiglenes útvonal a kimenetben),
  `phase-close/bugfix-resume-validated` (a 13 `validate/` zöld teljes kör → a várható lépés `/as-validate`),
  `phase-close/bugfix-resume-09b` és `phase-close/bugfix-resume-09a-centralized` (a lezárt `12.1` ága a helyi fő ágba
  be nem olvasztva — a farok a 13-ast nevezi meg, nem a `12.1`-et; központi úton a PR beolvasztásának mondata, a
  `pc_09a_centralized` mondata nélkül), `phase-close/bugfix-resume-09a-isolated` (változatlan `/as-merge`),
  `phase-close/bugfix-resume-09a-ci` (`AS_CI_RUN=1` → nincs kérdés-sor), `phase-close/bugfix-resume-worktree`
  (`cd` sor, kérdés nélkül), `phase-close/bugfix-resume-other-open` (nyitott `12.2`, a mezője fázis nélkül → azt nevezi
  meg), `phase-close/bugfix-no-suspended` (a mező `—` → a mai farok), `phase-close/08-novcs` (`n/a` →
  `/as-merge-deploy-test`, `rc 0`), `phase-close/validate-quick-flow-novcs` (ugyanez a quick-flow farkán),
  `phase-close/cycle-end-invalid-value` (érvénytelen `PR submission` → továbbra is `exit 2`), `phase-close/bugfix-resume-novcs` (`--phase 09`, No-VCS, a munkafa `suspended.md`-je
  → a szinkron parancsa, kérdés nélkül); a meglévő `phase-close/*` esetek (a `synchronize-cycle` és a `09` / `09b`
  ágai) változatlanul zöldek; a referencia-jegyzék elfogadása, ha a telepített fa változik; a kötelező ellenőrzések;
  a keret tesztje (6.1) a P8 után újra.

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
  `undecided` szekciónál `0`, a pótlás parancsával (T0); a hurok kimerülésekor a `Visszaállító parancs`
  lefutott (`rollback.log`), zöld végén nem; a `07-validate.md` mindkét nyelven egyszer kér megerősítést, kimondja
  a hurok újra-deployját, és a `dev-test` ágon nem kérdez (`grep`).
- **E6** — A `07` belépője: a diff egy `files:` mintára esik, a terv `Telepítést érint: nem` → megállás
  a drift útjával (T0).
- **E7** — Quick-flow: a diff `files:` találata mellett a felismerés `igen`, `config:` sor nélkül is;
  a telepített `as-quick-flow` ≤ 445 sor mindkét nyelven.
- **E8** — Söprés: a `Telepítési fájlok` / `Deploy files` mező neve a `docs/`-ban, a nyitólapokon és a
  `prompts/`-ban csak az átvezetés leírásában áll; a „valódi telepítést csak a PR nélküli ciklusvég
  használja” állítás sehol nem maradt.
- **E10** — A `09` hurka (T0, csonk deploy- / health- / dev-teszt-paranccsal, `kör-mappa: dev-test`):
  a validálás teljes köre a léptetett verzióval telepít és dev-tesztel; a bukott dev-teszt `1`-et ad,
  a tétel a javító hurokba megy, visszaállítás nincs; a zöld kör után a `pr-round.py verdict --folder
  dev-test` `PASS`; a kimerülés után a visszaállítás lefutott. A `09-merge-deploy-test.md` mindkét
  nyelven: a zöld hurok után nincs újra-megerősítés és újra-deploy (a 3/e jön); a 3/a kérdés kimondja
  a hurok újra-deployját (szöveg-ellenőrzés `grep`-pel). A hurok minden dev deployja új `## Kísérlet N` blokkot
  nyit a `test-report/dev-test/dev-test-report.md`-ben, az eredmény a mappa gyökerébe is kerül; a zöld kör után a
  `report-gate-check.py --report-subdir test-report/dev-test` és a `--deploy-success` zöld (T0).
- **E11** — Dokumentáció: a 9. szakasz minden sora mindkét nyelven átvezetve, a `csomag` oszlop szerinti
  commitban; a `docs/{hu,en}/self-healing-loops.md` új alszakasza megvan, a horgonya mindkét nyelven
  létezik, és a `full-flow`, az `alespec-sdlc`, a `skills-and-agents`, a `conventions` és a nyitólapok
  dev-teszt bekezdése rá mutat; `grep -n -iE 'újra megerős|zöld → újra deploy|green → deploy \+ dev-test again'`
  a `docs/`-ban és a nyitólapokon nem talál a 09 hurkára vonatkozó régi állítást; a `docs-tree-check.py`
  zöld.
- **E12** — `cycle-open.py` (T0): futó ciklus nélkül `--bugfix` → `cycle-14_bugfix_<slug>`; futó 13 mellett
  `--bugfix --before 13` → `cycle-12.1_bugfix_<slug>`, a következő `12.2` (felfüggesztett 13 mellett is); egy
  hibajavító ciklus elé `exit 2`; a `12.1` címsora után a `--check-roadmap` és egy új `--create` zöld; a roadmap tervezett tételei nem
  tolódnak; az ág `feature/cycle-12.1_bugfix_<slug>` érvényes git-ref; `--bugfix --flow quick-flow` → `cycle-14_bugfix_quick-flow_<slug>` (a flow-tag a `bugfix` után); a név nem
  tartalmaz `bugfix-for`-t.
- **E13** — A 15 script egy `cycle-12.1_bugfix_x` mappát `12.1`-nek olvas (nem `12`-nek), a `cycle-status` a
  `12` és a `13` közé sorolja, a `cycle-12.1_bugfix_quick-flow_x`-et quick-flow ciklusnak ismeri fel; a `version-bump.py` az új és a
  régi (`bugfix-for-MM`) névre is `PATCH`-et léptet (T0).
- **E14** — Söprés: a `bugfix-for-MM` / `quick-flow_bugfix-for` alak a `prompts/`-ban, a `docs/`-ban és a
  nyitólapokon csak a régi ciklusok leírásában áll; a „logikailag megelőzi … nem a szám hordozza” állítás
  sehol nem maradt (`grep`).
- **E15** — `skills-{hu,en}/report-bug.md` (`grep`): a `--list-open` a mostani ágtól függetlenül fut; a „nyitottak mind
  felfüggesztettek” / „open ones are all suspended” szöveg nincs meg; felfüggesztett ciklusnál a szöveg kimondja, hogy
  az új hibajavító ciklus elé kerül, kérdés nélkül; futó hibajavító ciklusnál az Ág 1 jön kérdés nélkül, az
  irányítás-kérdés nem hangzik el.
- **E16** — `phase-close.py` (T0, a P8 esetei): egy felfüggesztett ciklusra váró hibajavító ciklus `09` / `09b`
  zárásakor, központi `09a`-n és No-VCS-ben a `09` `n/a` ágának végén a parancs `/as-synchronize-cycle input:
  @specs/<felfüggesztett>`, a farok megnevezi a ciklust, az ágát, a megállás fázisát és a szinkron utáni várható
  parancsot (a szinkron döntése szerint: `06`-nál álló ciklusra `/as-analyze`), és — interaktív, gites futásban —
  az utolsó sora a visszaváltás kérdése; a lezárt ciklus nem „másik nyitott hibajavító ciklus”; a központi `09a`
  kimondja, hogy a szinkron a PR beolvasztása után enged tovább, és nem mondja, hogy „nincs helyi parancs”;
  CI-futásban és worktree-ben álló ágnál kérdés nincs (worktree-nél `cd` sor); izolált `09a`-n és felfüggesztett ciklus
  nélkül a farok a mai; a `08` és a `validate-quick-flow` farka `PR submission: n/a` mellett `/as-merge-deploy-test`,
  `rc 0`, érvénytelen értékre `exit 2`; a „No-VCS-ben egyik ciklusvég-skill sem fut” állítás a `prompts/`-ban és a
  `docs/`-ban nem maradt (`grep`). A skillek (`grep`,
  mindkét nyelven): a `09:444` / `09b:214` prózája a scriptre hivatkozik, a váltás szabálya (tiszta munkafa,
  `git switch`) a `09`, `09a`, `09b` skillben áll, a `09` `n/a` ága a záró farkat kiírja, a `09-merge.md` három
  „szó szerint” mondata a kérdés kivételét kimondja.
- **E9** — Minden kötelező ellenőrzés zöld (`framework-development.md` 1.), és a keret-teszt a terv
  szerint zöld.

### 6.1 Tesztelés

`type: auto` — a kör scripteket, kaput, sablont és a telepített fát változtat; ezt a T0 (a script-
esetek, a referencia-jegyzék, a teljesség) és a T1 / T1′ (a telepítők, változatlanul) token nélkül
méri. A végigfutás (`e2e`) nem kell: a fixture projekt deployja `not-needed`, így a 07 új lépése ott a
kihagyás ágán menne, és a viselkedést a T0 csonk-parancsos esetei pontosabban mérik; a jelölő-ellenőrzés
(`e2e.py:132`) a P1-ben átíródik. Felmentett skip nincs.

```framework-test
type: auto
skip_exemptions: []
```

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list24.3.md` kimenete:

```
Keret-teszt — típus: auto; terv: …/improve-list24.3.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 723; becsült idő: 9.2 perc
```

2026-10-26, a `main` `95d09d0`-n, a fő munkakönyvtár futásidő-táblájával: 665 eset, **10,8 perc** — a
24.2 lánc-esetei (`fingerprint-chain/*`) a T0-t ~7 percre növelték (a 24.2 Naplója szerint).

A becslés a fő munkakönyvtár futásidő-táblájából (`tests/results/case-times.json`) számolt. A
worktree-ben, korábbi futások nélkül, ugyanez a parancs 665 esetet és 156,5 percet ír ki (mérve
2026-10-26): az esetszám egyezik, az idő csak az ismeretlen esetidők alapértéke, nem valós becslés. A P7
új T0-esetei (~25) a végrehajtás után növelik az esetszámot. **Újramérve 2026-10-26, a `30df816`-on, a worktree-ben**
(a kódblokk ezt mutatja): 723 eset, 9,2 perc — a P7 és a P5 esetei már benne vannak; a P8 új T0-esetei (~13) a
végrehajtás után növelik az esetszámot.

## 7. Napló

- 2026-10-26 — **Kiadás:** `v3.1.0` (a Felhasználó döntése; az ajánlás a formátum-váltás miatt `v4.0.0` volt). A #13 lezárva (`completed`, komment a merge-SHA-val, a `reported` címke le).
- 2026-10-26 — **Master merge kész.** Az `improve-list24.3` ág beolvasztva a `main`-be (`--no-ff`, ütközés nélkül); utána a #13 lezárása és a kiadás, a Felhasználó kérésére.
- 2026-10-26 — **Végrehajtás kész.** A keret tesztje a kör tervével (`--auto --plan`, `type: auto`), tiszta munkafán, a P8 commitján (`088448e`): `tests/results/20261026T214634Z-auto` — T0 + T1 + T1′, **736 zöld, 0 piros, 0 skip**, 9,7 perc. Minden C-tétel pipálva; a meta-prompt összefoglalója a P8 commitjában. Következő: `/asdev-merge-and-release improve-list24.3`.
- 2026-10-26 — **P8 kész.** `phase-close.py`: hibajavító ciklus végén (`09`, `09b`, központosított `09a`) a folytatás-farok (`suspended_resume`, `emit_resume`) — a `bugfix-01/bug-report.md` `Felfüggesztett ciklus` mezőjének azonosítója a `cycle-open.py --list-open` `id`-jére (`suspended`, a lezárt ciklus kihagyva; No-VCS-ben a munkafa mappája a `suspended.md`-vel), a mappa a saját ágáról (`git archive`, a mappanév megtartva, ideiglenes mappába), a megállás fázisa a `phase_states`-ből (a mező tagja csak tartalék), a várható lépés a kiemelt `sync_next(c, shown)`-ból (a `synchronize-cycle` ága is ezt hívja, viselkedése változatlan), a másik munkafa `cd` sora kérdés nélkül, CI-ben (a `main-ahead-check.py` `in_ci`-je, modulként betöltve; a `is_no_vcs` is onnan) kérdés-sor nélkül, egy másik nyitott hibajavító ciklus a felfüggesztett előtt → annak a folytatása (`pc_resume_wait`); a `cycle_end_next` a nyers mezőből: `n/a` → `/as-merge-deploy-test`, a `pr_submission()` változatlan. Új `ui` kulcsok (`pc_resume_warn`, `…_warn_novcs`, `…_wait`, `…_09a_centralized`, `…_worktree`, `…_expected`, `…_question`; a `pcl_no_pr_submission` az `n/a`-val), hu + en. Promptok mindkét nyelven: a `lang/*/09-merge.md` három „szó szerint” mondata a kérdés kivételével és a kézi farkak (a `09`, `09b` roadmap-farka után és a központosított `09a`-ban a folytatás); a `09` (`:444`), `09b` (`:214`) és `09a` 4. szakasza: a visszatérést a script farka adja, a váltás szabálya (tiszta munkafa → `git switch`, különben a nem tiszta fájlok; `cd` sornál nincs kérdés; CI-ben nincs váltás); a `09` `n/a` ága a roadmap `✅` után a záró farkat is kiírja; a `08` / `validate-quick-flow` kézi farka és a No-VCS ciklusvég mondata (`lang/*/00-project-setup.md`, `skills-*/00-project-setup.md`), `report-bug.md` „A visszatérés”. Doksi (9. szakasz, `P8` sorok, mindkét nyelven): `full-flow`, `alespec-sdlc`, `skills-and-agents` (négy sor), `centralized-ci`, `conventions`, `cycle-artifacts`, könyvtárszerkezet; meta-prompt (a `09`/`09a`/`09b` sor, a `phase-close.py` sor, az összefoglaló (6) pontja). **Végrehajtás közben talált régi hiba, javítva:** a `next_roadmap_cycle` csak a `cycle-NN` címsort ismerte, a roadmap sablonja (`## Cycle 02 — <cím>`) mellett a `09` / `09b` farka mindig `/as-add-cycles`-t adott (a `main`-en is így; a P7 `phase-close.py:74` tétele ezt a közös `heading_id`-re írta elő, kimaradt) — most a `cycle_ids.heading_id` olvassa (a `bugfix-no-suspended` eset méri). T0 (13 új eset): `phase-close/bugfix-resume-09`, `…-validated`, `…-09b`, `…-09a-centralized`, `…-09a-isolated`, `…-09a-ci`, `…-worktree`, `…-other-open`, `bugfix-no-suspended`, `bugfix-resume-novcs`, `08-novcs`, `validate-quick-flow-novcs`, `cycle-end-invalid-value`; a meglévő `phase-close/*` esetek zöldek. A teljes T0 (`20261026T213617Z-dev`): 286 zöld, 144 piros — mind a referencia-jegyzék szándékolt eltérése; **elfogadva** (`--type auto --level 0 --accept`, `20261026T214338Z-dev`: 144 kombináció változott — az ok: a `phase-close.py`, a `status-keys.json`, a `09`/`09a`/`09b`/`00`/`report-bug` skillek, a `lang/*/09-merge.md`, `08-doc-sync.md`, `validate-quick-flow.md`, `00-project-setup.md` és a telepített `.alespec-docs/` P8-as változása). Paritás (default + `--strict`), doksi-fa, termék szövege zöld; a quick-flow nem érintett. Az E16 söprése: a „No-VCS-ben egyik ciklusvég-skill sem fut” állítás a `prompts/`-ban és a `docs/`-ban nem maradt.
- 2026-10-26 — **Újravalidálva** (`/asdev-validate-improvement improve-list24.3`, a P8 miatt a 4. és az 5. ágens-kör):
  17 lelet — 16 javítható (mind átvezetve), 1 döntés → `Q16` (L24.3-D25). Nyitott kérdés nincs; a lista
  `Végrehajtásra kész`, a végrehajtás a P8-cal folytatódik.
- 2026-10-26 — **Újravalidálás, 5. kör:** 6 lelet, mind javítható, átvezetve — a D25 (1) a nyers mezőből dönt, a
  `pr_submission()` változatlan (egy szöveges `n/a` három hívónál PR-es projektet jelentene); a `validate-quick-flow`
  farka ugyanúgy `exit 2`-vel állt meg `n/a`-ra — a D25 ezt is javítja; a „No-VCS-ben egyik ciklusvég-skill sem fut”
  hat helye a P8-ba és a 9. szakaszba; No-VCS-felismerés a VCS-mezőből, a „másik nyitott hibajavító” vizsgálat ott
  elmarad; két megkettőzött címsor törölve; a 6.1 esetszáma (~13) a két új esettel egyezik.
- 2026-10-26 — **Újravalidálás a P8-cal (4. kör):** 11 lelet — 10 javítható (mind átvezetve: sorszámok; a lezárt
  ciklus kimarad a „másik nyitott hibajavító” keresésből; a D23 példája `/as-analyze`; `sync_next(c, shown)` és a
  mappanév; a központi `09a` saját kulcsa; CI-ben nincs kérdés; a párosítás `id`-vel, a fázis `phase_states`-ből; a
  „szó szerint” kivételének helye; a 9. szakasz négy új helye; a 6.1 számai), 1 döntés kell → `Q16`. A No-VCS
  kérdésnél mérve: a `08` farka `n/a` mellett ma `exit 2` (régi hiba) — a Felhasználó döntése: a `08` a `09` `n/a`
  ágára vezet, és a folytatás ott szól (L24.3-D25).
- 2026-10-26 — **A Felhasználó késői kérése: P8** (a végrehajtás végén, a keret tesztjének futása közben).
  A hibajavító ciklus végén figyelmeztetés a felfüggesztett ciklusra, a visszaváltás felajánlása és a folytatás
  példája; két kérdés (`Q14`, `Q15`), mindkettőre az ajánlott út (L24.3-D22–D24). Mérve (2. szakasz vége): a mai
  `phase-close.py` egy `12.1` hibajavító ciklus `09`-es zárásakor a felfüggesztett 13-as újraspecifikálását adja
  parancsnak. A kérés a hatókört bővíti, ezért a lista `Specifikáció alatt`-ra állt: a P1–P7 commitjai maradnak,
  a bővített listát újra kell validálni. A félbeszakadt tesztfutás (`20261026T182353Z-auto`, a munkamenet
  vége) és a P8 kérésekor elindított futás eredménye érvénytelen — törölve; a keret tesztje a P8 után fut.
- 2026-10-26 — **A keret tesztjének első futása piros** (`tests/results/20261026T180916Z-auto`: 722 zöld, 1 piros —
  `T1p/equal`, mind a 144 kombinációban 26 fájl eltér). Az ok a tesztkörnyezet, nem a termék: a kör worktree-ben fut,
  ahol a `.git` csak mutató a fő checkout `.git/worktrees/<név>` mappájára; a konténerbe csak a worktree van becsatolva,
  így ott a git „git nélküli” forrást lát, és az `install.ps1` a doksi-linkekbe `blob/main/`-t ír, a gazdagépen futó
  `install.sh` pedig `blob/<commit>/`-ot (és az `alespec-install.json` forrás-mezői is eltérnek). Reprodukálva egy
  kombináción; a közös git-mappát csak olvashatóan, a saját útvonalán becsatolva a konténerben a `git rev-parse HEAD` a
  helyes commitot adja. Javítva: `tests/lib/t1p.py` `_podman_run` — worktree-nél a közös git-mappa is becsatolódik.
- 2026-10-26 — **P5 kész.** A meta-prompt: a `07` és a `09` workflow-sora, az `as-report-bug` sora és a fájl-tábla
  `report-bug.md` sora, a `7/v` elv egy bekezdéssel és a (c) „Prompt-módosításnál” kérdéssel (közös környezetet író lépés:
  egy megerősítés a hurok köreire, visszaállítás csak megálláskor), a scriptek táblájában az `analyze-gate-check.py`, a
  `run-tests.py`, a `cycle-open.py`, a `version-bump.py`, a `doc_parsers.py` sora és az új `cycle_ids.py` sor, és a kör
  összefoglalója az „aktuális állapot” részben. A söprés (E8): a `Telepítési fájlok` / `Deploy files` név a `docs/`-ban, a
  nyitólapokon és a `prompts/`-ban csak az átvezetés leírásában áll (a `skills-and-agents` két sora, a `full-flow`
  telepítést érintő bekezdése, a könyvtárszerkezet `run-tests.py` sora és két docstring „két gépi jel” mondata itt javítva);
  a „valódi telepítést csak a PR nélküli ciklusvég használja” állítás sehol. A 9. szakasz minden sora átvezetve (E11
  ellenőrizve: a `skills-and-agents` és a két nyitólap dev-teszt mondata is a `#dev-test-loop` horgonyra mutat — itt
  pótolva; a könyvtárszerkezet `roadmap-merge.py` / `roadmap-close.py` sora kiegészítve). **A referencia-jegyzék elfogadva**
  (`--type auto --level 0 --accept`: 144 kombináció, 56 változott) — az indok: a `conventions.md` sablonjának új szekciója
  és mezői, formátum `5` (P1); a terv két új mezője és a `DA4` (P2); a `07` / quick-flow / `09` promptjai és a
  `run-tests.py` dev-deploy módja (P3, P4, P6); a `cycle_ids.py` új telepített script, a `cycle-open.py` új kapcsolói és a
  15 átírt script (P7); a telepített `.alespec-docs/`. A második elfogadás a végleges állapotra (közben doksi változott):
  144 zöld, további eltérés nincs. A `tests/script-calls/baseline-*.txt` kézi eszköz (a tesztkészlet nem futtatja) már a
  korábbi körök óta elavult (pl. a `cycle-open` `--check-roadmap` / `--abandon` kapcsolói hiányoznak belőle); nem
  generáltam újra — nem a kör tárgya.
- 2026-10-26 — **P7 kész (#13).** Új közös modul: `prompts/scripts/cycle_ids.py` (a ciklusazonosító számsorként —
  `(12,) < (12, 1) < (12, 2) < (13,)` —, `fmt` / `ident` / `parse` / `to_id`, a mappanév bontása az új
  `cycle-<id>[_bugfix][_quick-flow]_<név>` és a régi `cycle-<n>[_quick-flow][_bugfix-for-MM]_<név>` alakra — a tagok
  után kötelező `_` —, a roadmap-címsor pontos illesztése `heading_id` / `heading_matches`, a `PATCH`-jel
  `BUGFIX_TAG_RE`). `cycle-open.py`: `--bugfix` (a `--bugfix-for MM` helyett) és `--before NN` (`next_sub`: a futó
  előtti legnagyobb elkezdett egész + a következő szabad alsorszám, a futó `01` előtt `00.1`; nincs `renumbered`, a
  bejegyzés helye az első nagyobb címsor előtt; hibajavító ciklus elé — alsorszám, `_bugfix` vagy régi `bugfix-for-MM` név,
  mappa vagy ág — `exit 2`), a roadmap invariánsa számsoron (az alsorszám nem lyuk, nem tervezett, nem foglal egészet;
  a `REF_RE` a `Cycle 12.1` hivatkozást nem a `12`-nek olvassa; a `--renumber` / `--drop-planned` / `--abandon` vele is),
  a `--list-open` mappa-keresése az azonosító számsorával, új `id` és `bugfix` mező. A 14 további script a `cycle_ids`-ra
  állt (`run-tests` ciklus-címke, `analyze-gate-check` 05-jelölő, `tc8-gate-check`, `test-inventory-check`, `pr-round`
  `_last_doc_sync` — a `--grep` minta escape-elve —, `ds22-gate-check`, `cycle-status` sorrend és lezárás,
  `main-ahead-check` `roadmap_closed`, `write-scope-check`, `sonar_common`, `roadmap-close`, `phase-close`,
  `git-preflight` `is_own` — a `cycle-12 in branch` részszöveg-egyezés kivéve —, `phase-commit` a `cycle-NN.M:` tárggyal);
  a quick-flow felismerése a `_quick-flow_` névrészből változatlan (az új sorrendben is illeszkedik). `version-bump.py` a
  `BUGFIX_TAG_RE`-vel (a `cycle-05_quick-flow_bugfix-login` `MINOR`); `roadmap-merge.py` az új ciklus-szakaszt a számsor
  szerinti helyére teszi; `main-ahead-check.py --suspension` (L24.3-D21): a jelölő ciklusának beolvadása után minden ágon
  (a `--list-open` adataival) nézi, áll-e még nyitott hibajavító ciklus a felfüggesztett előtt — új `mac_susp_other_bugfix`
  (hu, en); a két CI-script a pontot is olvassa (`id_norm`, szöveges összevetés vezető nullák nélkül, bash 3.2-kompatibilis
  `sed`). Promptok mindkét nyelven: `report-bug.md` (a frontmatter, az 1. szakasz: a `--list-open` mindig, a mostani ágtól
  függetlenül; csak felfüggesztett ciklusnál az Ág 2 elé, kérdés nélkül; futó hibajavító ciklusnál Ág 1, kérdés nélkül; a 3.
  szakasz két kivétele; az 5. szakasz: az új név és sorszám, a `--bugfix [--before NN]`, a „nem a szám hordozza” mondat
  ki, a címsor-szabály `## Cycle NN.M — <cím> (bugfix)`), `lang/*/report-bug.md` (`Érintett ciklus`: egy vagy több ciklus;
  a jelölő; a záró üzenet három esete), `09-merge-deploy-test.md`, `09b-merge.md` (a `PATCH`-jel, a hibajavító ciklus
  felismerése, a `_quick-flow_` mappa-állítás kiegészítve), `quick-flow.md` (sorszám-változás nélkül — a telepített méret
  **439** / **441**), `01-add-cycles.md` (az elvetés alsorszámmal), `lang/*/00-project-setup.md` és a `t0-data` verziózási
  mondata; a `status-keys.json`: `co_h_bugfix`, `co_h_before`, `co_before_*`, `co_bad_before`, `co_open_bugfix`, a
  `co_small_change_bugfix` és a `vb_reason_bugfix` új szövege, a `co_h_bugfix_for` / `co_bad_bugfix_for` törölve. Doksi:
  `alespec-sdlc` (a verzió-tábla, a „Három dolog” 3. pontja, a futó ciklus keresése, az irányítás és a táblája három új
  sorral, a *Második eset*), `full-flow` (a hiba-belépő, a döntési tábla három új sora), `conventions` (*Számozás és
  ágnyitás*, *Egy ciklus elvetése*), `skills-and-agents`, könyvtárszerkezet (az új `cycle_ids.py` sor és a 8 érintett
  sor). T0 (35 új eset): `cycle-ids/parse-sort`, `…/split`, `cycle-open/bugfix-no-running`, `…/bugfix-before-running`,
  `…/bugfix-before-merged-sub`, `…/bugfix-before-first`, `…/bugfix-padding`, `…/bugfix-before-bugfix`,
  `…/list-open-subcycle`, `…/bugfix-quick-flow-name`, `…/check-roadmap-subcycle`, `…/abandon-subcycle`,
  `…/branch-ref-format`, `main-ahead-check/suspension-subcycle`, `…/suspension-later-bugfix`,
  `roadmap-merge/subcycle-order`, `ci-run-skill/resolve-subcycle`, `version-bump/bugfix-tag`,
  `cycle-status/subcycle-order-and-flow`, `roadmap-close/subcycle-heading` és a 15 script `…/subcycle-folder` esete; a
  meglévő `cycle-open/create-forms` az új névre; a `cycle-ids` a `REQUIRED_SCRIPT_CASES`-ben. A T0 script-esetei (235), a
  lánc-esetek és a statikus / teljességi esetek zöldek; paritás, doksi-fa, termék szövege zöld. Az E14 söprése: a
  `bugfix-for-MM` alak csak a régi ciklusok leírásában áll, a „nem a szám hordozza” állítás sehol.
- 2026-10-26 — **P6 kész.** `09-merge-deploy-test.md` mindkét nyelven: a 3/a címe és a `lang/*/09-merge.md`
  megerősítése kimondja, hogy bukáskor a hurok körei kérdés nélkül újra telepítenek (a jóváhagyás a hurok köreire is szól);
  a bukás 2. pontja diagnosztika visszaállítás nélkül (`run-tests.py --deploy-failure … --no-rollback`, új kapcsoló: a
  blokkba a „visszaállítás a hurok megállásakor” sor, `exit 0`); a 4. pont a validáló skillt megállás nélkül hívja, a teljes
  kör dev deployjával (a léptetett verzióval, `ready` deploy mellett mindig, új kísérlet-blokkal — a `--dev-deploy` `dev-test`
  ága a P3 óta); a platform-korlát kimondva; az 5. pont: zöld hurok után a 3/e (nincs újra-megerősítés, újra-deploy); a
  *Megállás* új 1. pontja a visszaállítás (`--deploy-failure test-report/dev-test`), a többi pont eggyel tolódott (a lokális
  kategória `exit 3`-jának hivatkozása átírva). A `07-validate.md` és a `validate-quick-flow.md` `dev-test` paramétersora:
  a valódi igazolás a kör dev deployja. Doksi: a `self-healing-loops.md` új alszakasza (*A ciklusvég dev-teszt hurka (PR
  nélkül)*, horgony `#dev-test-loop` mindkét nyelven) és az „Egy hurok, három belépővel” sora; `conventions` (a
  `Visszaállítás` sor, a „Ha a ciklus maga telepített” bekezdés), `full-flow` (2. pont, a két ábra, a `failed-validation`
  bekezdés), `alespec-sdlc` (a PR nélküli ág bekezdése), `process-diagram`, `cycle-artifacts` (`dev-test/`), `troubleshooting`
  (a környezeti hiba sora, új tünet: a hurok alatt a bukott verzión áll), `skills-and-agents`, `quality-gates` (a fa),
  nyitólapok, könyvtárszerkezet. Az E11 söprése (`újra megerős|zöld → újra deploy|green → deploy + dev-test again` és a
  rokon alakok) üres. T0: `run-tests/dev-deploy-dev-test-folder` (`no` szekcióval és `Telepítést érint: nem` mellett is fut,
  a léptetett verzióval; bukáskor a blokk `FAIL`, visszaállítás nincs), `run-tests/dev-deploy-attempt-block` (a ciklusvég
  bukott 1. kísérlete után a hurok a 2.-at nyitja, `PASS`, a gyökérben `results.json` és `deploy.log`; a riport-kapu és a
  `--deploy-success` zöld), `run-tests/deploy-failure-no-rollback`; a meglévő `run-tests/dev-test-*` esetek változatlanul
  zöldek (a `--deploy-failure` alapviselkedése nem változott). A T0 script-esetei (200) és a statikus / teljességi esetek
  zöldek; paritás, doksi-fa, termék szövege zöld.
- 2026-10-26 — **P4 kész.** `validate-quick-flow.md` mindkét nyelven: a 3.b felismerés a feltétel-tábla `files` soraiból
  (a `config` itt nem számít, kimondva), a dev-deploy lépés említése, új 3.d pont: az egyszeri megerősítés (ugyanaz a
  `lang/*/07-validate.md#dev-deploy-megerosites` horgony), a paramétertábla verzió-sora; a `run-tests.py`
  `quick_flow_deploy_affected()` a P1 óta a táblából olvas, a `--dev-deploy` quick-flow ciklusban a projekt-tábla
  `dev-test` soraival fut (`--table-source conventions`). Az `as-quick-flow` skill nem változott: a telepített mérete
  **439** (hu) / **441** (en) sor, a határ 445 (mérve, scratch-telepítés). Doksi: `lightweight-flow`, a
  `/as-validate-quick-flow` index-sora, könyvtárszerkezet. T0: `run-tests/quick-flow-deploy-conditions` (csak kód → `NEM`;
  `files` találat `config` sor nélkül → `IGEN`; a dev deploy a quick-flow ciklusban `PASS`; `files` sor nélkül `NEM` a tábla
  nevével) zöld; paritás, doksi-fa, termék szövege zöld.
- 2026-10-26 — **P3 kész.** `run-tests.py --dev-deploy` (`dev_deploy_decision`, `_dev_deploy_run`): a döntés (a PR köre
  kimarad; nem érinti · `undecided` · `no` · az útvonal · nem `ready` deploy → `exit 0` okkal, `results.json` `NOT_RUN`), az
  előfeltétel-ellenőrzés, a deploy a ciklus-címkével (`--version`), a health-check a `Rollout-időkorlát`-ig, a futó verzió, a
  `dev-test` sorok (alfolyamatként, a `round-NN/dev-deploy/` mappába; a `--phase dev-test` ott nem kér kísérlet-blokkot),
  bukáskor a diagnosztika; `exit 0/1/2/4`, a `dev-deploy.md` riport, `DEPLOY_LAST_SUCCESS` és visszaállítás nélkül; a
  `--dry-run` a döntést írja (`DEV-DEPLOY: <ui:mk_dd_yes>` / `<ui:mk_dd_skip>`). A `--deploy-failure` a kör-mappát (vagy egy
  `dev-deploy/` mappát) is elfogadja: a legutolsó telepítő kör visszaállítása kísérlet-blokk nélkül, telepítés nélkül `exit 0`.
  `validate-gate-check.py`: a `--stage start` a diffből újramér (`check_deploy_drift`, a `dev-test` mappa és a quick-flow
  kivétel), a `--stage close` a `dev-deploy` sort kéri, ha a lépésnek futnia kellett; `report-gate-check.py`
  `check_dev_deploy_evidence`. Promptok mindkét nyelven: `validate-steps.md` új 3/c lépése (a régi 3/c → 3/d; a `:187`
  hibás `--sandbox <próba-verzió>` példája `--sandbox [--version …]`-ra javítva), `validate-loop.md` megállás 2.b
  (visszaállítás), `validate-round.md`, `fix-mode-implement.md` (a dev-deploy tétel), `07-validate.md` belépő (a drift-pont,
  a 6. lépés: egyszeri megerősítés a `lang/*/07-validate.md#dev-deploy-megerosites` horgonnyal), paramétertábla. Doksi:
  `full-flow`, `quality-gates`, `self-healing-loops`, `cycle-artifacts` (a gépi tábla `dev-test` sora is), `alespec-sdlc`,
  `centralized-ci`, `troubleshooting`, `installation`, `process-diagram`, `skills-and-agents` (`/as-validate`), nyitólapok,
  könyvtárszerkezet. T0: `run-tests/dev-deploy-pass`, `…-skip-reasons`, `…-fail-diag`, `…-env-error`, `…-rollback-on-stop`,
  `…-pr-validate-skip`, `validate-gate-check/diff-deploy-drift`, `…/dev-deploy-expected` — a T0 script-esetei (196) és a
  statikus / teljességi esetek zöldek; paritás, doksi-fa, termék szövege zöld. **Végrehajtás közben eldöntve (a listából
  következik, nem új döntés):** a megerősítés „nem” válaszára a validálás nem indul (deploy megerősítés nélkül nincs; a
  kihagyás útja a `conventions.md` `no — <indok>`-a); a deploy-lánc első futásának bukott deployja / health-checkje a `07`-ben
  is környezeti hiba (`exit 4`, L24.3-D15 mintájára). A `dev-test` kör-mappa kísérlet-blokkja (L24.3-D19) a kódban már itt
  készült (a `_dev_deploy_run` ága), a T0-esete és a promptja a P6-é.
- 2026-10-26 — **P2 kész.** `analyze-gate-check.py`: a `DA1` jelei a feltétel-táblából (`files` minták; a KF1 sorai
  a `config` feltételek szerint — `deploy-source`: a mai kulcsszavas `Dev deploy` cella, `env`: a `Honnan jön` cella `env`
  szava vagy csupa nagybetűs `_`-os neve, `any`: bármely sor; `config_condition_rows`); új `DA4` (`Telepítést érint: igen`,
  a projekt `yes`-e, illő útvonal — `doc_parsers.dev_deploy_route_fits` — és `ready` deploy mellett: a terv `Dev deploy a
  validálásban: igen — <feltétel>` mezője és a `Dev-konfiguráció` a kiváltó KF1-sorokkal, fájlnál a kulcsok a fájlban is
  — `03`; a teszt-félben `dev-test` sor, a projekt-tábláé is elég — `03b`). A terv sablonja (`03a`: a két mező, kalibrációs
  minta mindkét értékre; `03b`: a `dev-test` sor kötelessége, a `Fázis` oszlop `dev-test` értékének új jelentése), a
  `quality-check-plan-*`, a `fix-mode-plan`, az `as-analyzer` mindkét nyelven; doksi: `quality-gates`, `cycle-artifacts`,
  `troubleshooting` (`DA1`–`DA4`), könyvtárszerkezet. T0: `analyze-gate-check/deploy-conditions-files`, `…-config-env`,
  `…-config-deploy-source`, `da4-missing-field`, `da4-no-dev-test-row`, `da4-dev-config-coverage`, `da4-route-no-pr`,
  `da4-deploy-not-ready` — a T0 script-esetei (188) zöldek; paritás, doksi-fa, termék szövege zöld. A `cycle-artifacts`
  gépi táblájának `dev-test` sora (ki futtatja) a P3-ra marad (a `07` futtatja).
- 2026-10-26 — **P1 kész.** A `conventions.md` új `## Telepítést érintő változások` szekciója (feltétel-tábla `files` /
  `config: any | env | deploy-source`, `Dev deploy a validálásban`, `Dev deploy útvonala`) a sablonban mindkét nyelven, a
  `Telepítési fájlok` mező ki; `doc_parsers.deploy_conditions` (a `deploy_state` a `files` mintákat innen adja, a
  `dp_c060` / `dp_c050` utóda a tábla `files` sora; a sor-hibák a `conventions-check.py values`-ban), a két mező a
  `BOUND_FIELDS`-ben, `CONVENTIONS_FORMAT = 5`; a `--deploy-state` kiírja a feltételeket és a két mezőt; az `00` skill új
  `T14` sora, a `deploy` argumentum, a `frissítés` `5`-ös tétele. T0: `readers/deploy-state-no-files-row`,
  `conventions-check/deploy-conditions`, `main-ahead-check/format-4`, a `format-only` eset a `4`-es jelölőre is; a
  `MARKER`, a `DEPLOY` töredék, a `t0-data` és az `e2e.py:132` az `5`-ös formátumra. Próbák: a T0 script-esetei
  (180) zöldek; a teljes T0 (`--type auto --level 0`): 218 zöld, 144 piros — mind a referencia-jegyzék szándékolt
  eltérése (a telepített sablon, scriptek, doksi), az elfogadás a P5-ben; paritás (default + `--strict`), doksi-fa,
  termék szövege zöld. **Eltérés a listától:** a `docs/{hu,en}/quality-gates.md:191` és a `centralized-ci.md`
  minta-kimenete (`formátuma: 4`) a 9. szakaszban nem állt, de a formátum-váltás miatt átírva; a P1 és a P2 munkája
  egy munkafán készült, a P1 commitja csak a P1 hunkjait viszi (a staged állapot külön kibontva mérve).
- 2026-10-26 — **validálva, `Végrehajtásra kész`.** Három `improvement-validator` kör: 23 + 14 + 7 = 44 lelet; 40 javítható,
  mind átvezetve; 4 döntés (`Q11`, `Q12`, `Q13`, és a 2. kör korábbi 5. lelete, amely a névsorrend döntésével tárgytalan
  lett) a Felhasználóval lezárva. Közben a kör második témát kapott (#13, `Q9`, `Q10`, P7). Nyitott kérdés nincs.
- 2026-10-26 — `Q13` lezárva: (b) → L24.3-D21 (a felfüggesztés kapuja minden nyitott hibajavító ciklust néz).
- 2026-10-26 — 3. (utolsó) validálási kör: 7 lelet — 6 javítható, mind átvezetve; 1 döntés → `Q13` (a felfüggesztett
  ciklus kapuja egy második hibajavító ciklus mellett).
- 2026-10-26 — a Felhasználó megerősítette: futó hibajavító ciklus alatt az új hiba a futó ciklus része lesz
  (Ág 1, `bugfix-XX/`), kérdés nélkül (L24.3-D20 (2)).
- 2026-10-26 — 2. validálási kör: 14 lelet (13 javítható, mind átvezetve; 1 döntés → `Q12` → L24.3-D20).
  A Felhasználó a `Q12`-höz hozzátette: a felfüggesztett ciklust minden ágon keresni kell, és futó hibajavító
  ciklust másik nem előzhet meg (L24.3-D20 (2)).
- 2026-10-26 — a Felhasználó: *„a bugfix-ből is lehet quick flow vagy teljes ciklus. Attól függ mit kell csinálni.
  És ha quick, akkor ez a névbe a bugfix után bele kell kerüljön”* — L24.3-D16, P7, E12, E13 és a 9. szakasz
  átírva: `cycle-NN.M_bugfix_quick-flow_<slug>`; a quick-flow felismerése a névrészből marad.
- 2026-10-26 — `Q11` (a validálás #4 lelete) lezárva: (a) → `L24.3-D19`. A validálás többi 22 lelete átvezetve
  (a `-validation.md` Átvezetés szakasza); a #13 témája csomaggá vált (`P7`, `E12`–`E14`, a 9. szakasz sorai).
- 2026-10-26 — a Felhasználó leírta a `/as-report-bug` elvárt menetét (futó ciklus nélkül új fő sorszám; futó
  ciklusnál kérdés: a ciklus része → `bugfix-XX/` almappa, vagy elé → `NN.X`, új ág, roadmap). Mérve: a menet
  ma is megvan, csak a sorszám és a név új (2. szakasz, a tábla). `Q10` lezárva → `L24.3-D17`, `D18`.
- 2026-10-26 — a Felhasználó: *„azért nem írjuk bele hogy for- mert lehet hogy három négy ciklusból jön a hiba.”*
  `Q9` lezárva → `L24.3-D16` (`cycle-NN.M_bugfix_<slug>`).
- 2026-10-26 — a Felhasználó: *„a quickflow nem kéne bele … csak annyi hogy bugfix. Nem kell quick flow legyen
  belőle, az döntés attól függően, hogy mekkora a baj.”* A hibajavító ciklus nevében nincs flow-tag; a flow a
  hiba súlyától függő döntés. Mérve a doksi és a flow-tag gépi szerepe (2. szakasz).
- 2026-10-26 — a Felhasználó a `Q9`-re: *„az eredeti név szerint a bugfix szónak is benne kéne lennie és az
  alsorszám. Tuti így volt eredendően.”* Mérve: a `bugfix` szó (`bugfix-for-MM`) a `list16` óta a névben van;
  a tizedes alsorszámot a `list16` elvetette (2. szakasz). A `Q9` pontosított kérdéssel nyitva.
- 2026-10-26 — a validálás közben a Felhasználó kérése: a #13 issue (a futó ciklus elé beszúrt hibajavító
  ciklus decimális alsorszáma) ennek a körnek a második témája; `Forrás:` sor, mért állapot (2. szakasz), `Q9` nyitva.
  A validálás 23 lelete közül a `#4` (döntés) és a 22 javítható átvezetése a `Q9` után folytatódik.
- 2026-10-26 — a `list24.2` beolvasztva; az ág a `main` `95d09d0`-ra téve (ütközés csak az állapot-táblában,
  újragenerálva); a 2. és a 9. szakasz sorszámai újramérve, a 24.2 átfedése mérve (2. szakasz) — szerkezeti
  ütközés nincs, új kérdés nem kell; a keret-teszt becslése 10,8 perc.
- 2026-10-22 — felvéve a `main` `3723a7e`-ről, külön worktree-ben (a 24.2 a fő munkakönyvtárban fut);
  Q1–Q7 lezárva a felvételi beszélgetésben.
- 2026-10-22 — a Felhasználó új témája (Q8): a PR nélküli ciklusvég dev-tesztjének önjáró javító
  hurka; L24.3-D13–D15, P6, E10 felvéve.
- 2026-10-22 — a Felhasználó kérése: a Q8 témája a dokumentációba is kerüljön — a 9. szakasz `csomag`
  oszloppal (a doksi a csomag commitjában), a `self-healing-loops.md` új alszakasza, E11.

## 8. Végrehajtási utasítás

1. **Előfeltétel — teljesült (2026-10-26):** a `list24.2` `Master merge kész` (`8cca783`), az ág a `main`
   `95d09d0`-n, a 2. szakasz és a 9. szakasz sorszámai újramérve; a 24.2 egy itt felhasznált szerkezetet
   sem változtatott (2. szakasz, *A 24.2 átfedése*). A végrehajtás előtt egy újabb `main`-lépésnél a mérés
   megismétlendő. Az eredeti feltétel: a `list24.2` `Master merge kész`. Utána a 24.3 ága a friss `main`-re kerül
   (`git rebase main`; ütközés csak az `improvements/improvement-status.md`-ben várható — újragenerálva),
   és a 2. szakasz sorszámait újra kell mérni a 24.2 utáni állapoton (a `validate-steps.md`,
   `validate-quick-flow.md`, `09-merge-deploy-test.md`, `t0scripts.py`). Ha a 24.2 egy itt
   felhasznált szerkezetet megváltoztatott, a csomag előtt megállás és kérdés.
2. Sorrend: P1 → P2 → P3 → P4 → P6 → P7 → P5 → P8 (a P6 a P3 dev-deploy lépésére épül; a P7 független; a P8 a
   Felhasználó késői kérése, a P5 után — a saját dokumentációját és a meta-prompt kiegészítését maga viszi, a
   keret tesztje utána fut); csomagonként egy commit (`feat|fix|docs: improve-list24.3 Pk — …`),
   előtte a kötelező ellenőrzések és a csomag T0-esetei (`--type auto --level 0`).
3. Minden prompt-változás mindkét nyelvi fán; a dokumentáció a hozzá tartozó csomag commitjában.
4. Megállás: ha a 24.2 utáni állapot egy döntést ellentmondásossá tesz; ha a quick-flow 445 sor fölé
   menne; ha egy T0-eset a mai viselkedés megváltozását mutatja, amit a döntések nem fednek.
5. A kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list24.3.md`;
   a futás azonosítója a Naplóba; piros futással a kör nem zárható le.

## 9. Dokumentáció

Mérve: `grep` a `Telepítési fájlok|Telepítést érint|próba-telepítés|dev-teszt|dev deploy|Smoke-konfiguráció|DA1`
(magyar) és a `Deploy files|Affects deployment|trial deploy|dev-test|dev deploy|Smoke configuration|DA1`
(angol) mintára, szakaszonként; a Q8-hoz külön a `dev-teszt.*(hurok|bukás)|dev-test.*(loop|fail)|kör-mappa:
dev-test|újra megerős` mintára — 2026-10-22, `main` `3723a7e`; a 24.2 által érintett oldalak sorszámai újramérve
2026-10-26, `main` `95d09d0` (`quality-gates`, `troubleshooting`, `conventions`, `full-flow`, `centralized-ci`).
A #13-hoz külön: `grep -rnE 'bugfix-for|_bugfix|tolód|renumber|cycle-open'` a `docs/`, a nyitólapok, az
`ale-spec-directory-structure.md` és a meta-prompt fáján, 2026-10-26. A sorszámok a magyar oldalra szólnak, az
angol pár ugyanazon a szakaszon áll (eltérésnél mindkettő megadva).

**A doksi a csomaggal együtt változik** (a meta-prompt szabálya): minden sor a `csomag` oszlopban
megnevezett csomag commitjában frissül, mindkét nyelven; a P5 csak a meta-promptot, a söprést és a
záró próbákat viszi. **A Q8 témája (az önjáró dev-teszt hurok) kiemelten**: a Felhasználó kérése
(2026-10-22), hogy ez a dokumentációban is benne legyen — ezért a `self-healing-loops.md` egy **saját
alszakaszt** kap róla (lent), nem csak egy mellékmondatot, és az E11 próba ezt méri.

| oldal | szakasz | változás | döntés | csomag |
|---|---|---|---|---|
| `docs/{hu,en}/conventions.md` | `Deploy a teszt-környezetre` / `Deploy to the test environment` (105–125), `A próba-telepítés…` / `The trial deploy…` (126–) | **új alszakasz** az új `conventions.md`-szekcióról: a feltétel-tábla (`files:` / `config:`, példával), a `Dev deploy a validálásban` és a `Dev deploy útvonala` mező, mikor mi fut; a `Telepítési fájlok` helyett a feltétel-tábla; a „valódi telepítést csak a ciklusvég használja” állítás javítva | D2, D4, D5 | P1 |
| `docs/{hu,en}/conventions.md` | `Ha a ciklus maga telepített` (124) | a 3/a megerősítése egyszer szól, a javító hurok köreinek újra-deployjára is | D14 | P6 |
| `docs/{hu,en}/upgrade.md` | a frissítés táblája (14–15), a tünet-tábla (38–39) | az `5`-ös formátum átvezetése: a `Telepítési fájlok` → feltétel-tábla, a két új mező `undecided`-del | D12 | P1 |
| `docs/{hu,en}/quality-gates.md` | `A terv kapui és a drift őrei` / `The gates of the plan…` (186–) | a telepítést érintő ciklus felismerése a feltétel-táblából; új szabály: a dev deploy számonkérése a tervben (mező, `dev-test` sor, `Dev-konfiguráció`) — név szerint, szabály-azonosító nélkül (`DG12`) | D6, D7 | P2 |
| `docs/{hu,en}/cycle-artifacts.md` | `Egy ciklus artifact fájljai` (13–41), en `Machine-readable run table` (224–237) | a terv két új mezője (`Dev deploy a validálásban`, `Dev-konfiguráció`) | D7 | P2 |
| `docs/{hu,en}/troubleshooting.md` | `Szójegyzék` (52–97) | a `DA1`–`DA3` sor (`:75`) → `DA1`–`DA4` (a script kimenetében látszik) | D7 | P2 |
| `docs/{hu,en}/full-flow.md` | `Tesztelési pontok` / `Test points` (126–) | a 07 pontja: a feltétel teljesülésekor dev deploy és dev-teszt a teljes kör végén | D1, D8 | P3 |
| `docs/{hu,en}/quality-gates.md` | `Validációs riport` (51–) | a kör `dev-deploy/` része, a kihagyás okai | D8 | P3 |
| `docs/{hu,en}/self-healing-loops.md` | `Az 07-validate önjavító hurok` (103–244) | a dev-deploy tétel a hurokban; egyszeri megerősítés; visszaállítás csak megálláskor | D8, D9 | P3 |
| `docs/{hu,en}/cycle-artifacts.md` | `Egy ciklus artifact fájljai` (13–41) | `validate/round-NN/dev-deploy/` | D8 | P3 |
| `docs/{hu,en}/alespec-sdlc.md` | `A legfontosabb határvonal` / `The most important boundary` (16–23) | a dev deploy a validálásban is lehet, a szekció szerint, mindkét ágon, a helyi gépen | D1, D4 | P3 |
| `docs/{hu,en}/centralized-ci.md` | `A PR köre — a validálás` (79) | a PR köre nem telepít a dev-re, kimondva | D4 | P3 |
| `docs/{hu,en}/troubleshooting.md` | `Tünet, ok, teendő` (7–51) | tünet: „a 07 dev deployja kimaradt” (`undecided`, nem `ready`, más útvonal) — az ok és a pótlás parancsa | D5, D8 | P3 |
| `docs/{hu,en}/installation.md` | `.alespec-secrets/` és `.alespec-env/` (104; a `deploy.env` mondata 108) | a `DEPLOY_LAST_SUCCESS`-t a 07 nem írja — egy félmondat | D8 | P3 |
| `docs/{hu,en}/process-diagram.md` | `A részletes folyamatábra` (129–160) | a 07 ága a dev deployjal | D1, D8 | P3 |
| `docs/{hu,en}/skills-and-agents.md` | `Skill-index` (19–20) | a `/as-validate` és a `/as-validate-quick-flow` sora: a dev deploy | D8, D11 | P3, P4 |
| `docs/{hu,en}/lightweight-flow.md` | `A kötelező validálás…` (141–157) | a felismerés a `files:` sorokból, a dev deploy a quick-flow validálásában | D11 | P4 |
| `docs/{hu,en}/self-healing-loops.md` | **új alszakasz** a `07` hurok-szakasza után: *„A ciklusvég dev-teszt hurka (PR nélkül)”* / *„The dev-test loop of the cycle end (without a PR)”*, saját horgonnyal | a teljes leírás: mikor indul (a 09 dev-tesztjének bukása); egy kör lépései (javító ágensek → tesztek → statikus réteg és Sonar → kódreview → próba-telepítés → dev deploy a léptetett verzióval → health-check → dev-teszt → `as-test-reviewer`); emberi beavatkozás nincs, egyetlen megerősítés a 09 első deployja előtt; a korlátok (ugyanazok, mint a 07-ben); mi állítja meg (kimerülés, nem javítható, környezeti hiba, a lánc első futása) és ilyenkor a visszaállítás; a platform-korlát (skillből skill) | D13–D15 | P6 |
| `docs/{hu,en}/self-healing-loops.md` | `Egy hurok, három belépővel` (107) | a `dev-test` belépő: a kör a dev deployt is tartalmazza, a zöld hurok után nincs újra-deploy és újra-kérdés; link az új alszakaszra | D13 | P6 |
| `docs/{hu,en}/full-flow.md` | `Tesztelési pontok` 2. pont (131), `failed-validation-NN.md` (211), `09 — Merge and deploy test` ábra (282–) | a 09 dev-tesztje bukáskor önjavító hurokba megy, beavatkozás nélkül; a 211. sor „a dev-teszt megbukott” esete a hurok megállására pontosítva; az ábra: diagnosztika → javító hurok (dev deployjal) → zöld → lezárás; visszaállítás csak megálláskor | D13–D15 | P6 |
| `docs/{hu,en}/alespec-sdlc.md` | `Hol van kódreview…` / `Where code review…` (265 / 271) | a PR nélküli ág bekezdése: a dev-teszt bukása önjáró hurok, újra Sonarral és kódreview-val | D13 | P6 |
| `docs/{hu,en}/process-diagram.md` | `A részletes folyamatábra` (161–169) | a 09 hurka: a „visszaállítás” él a megállásra kerül, a „zöld → újra deploy + dev-teszt” él helyett a hurok maga telepít | D13, D15 | P6 |
| `docs/{hu,en}/cycle-artifacts.md` | `test-report/dev-test/` sora (34) | a mappában a hurok körei (`round-NN/`, benne `dev-deploy/`) is állnak; a `dev-test-report.md` kísérlet-blokkjai a hurok köreire mutatnak | D13 | P6 |
| `docs/{hu,en}/troubleshooting.md` | `Tünet, ok, teendő` (29) | a környezeti hiba sora változatlan, egy mondat: a javító hurok ezen nem segít, ezért itt megáll; új tünet: „a hurok alatt a dev-környezet a bukott verzión áll” — ez szándékos, a megállás visszaállít | D15 | P6 |
| `docs/{hu,en}/skills-and-agents.md` | `Skill-index` (22) | a `/as-merge-deploy-test` sora: bukásnál önjavító hurok, beavatkozás nélkül | D13 | P6 |
| `docs/{hu,en}/conventions.md` | áttekintő lista, `Deploy a teszt-környezetre` pont (25) | a „csak a PR nélküli ciklusvég használja” helyett: a validálás dev deployja is, a szekció szerint | D1, D4 | P1 |
| `docs/{hu,en}/conventions.md` | a `Visszaállítás` sor (115) | a visszaállítás a hurok megállásakor fut, a hurok előtt csak diagnosztika | D15 | P6 |
| `docs/{hu,en}/full-flow.md` | a magas szintű ábra (114) | a bukás-él a javító hurokra; visszaállítás csak megálláskor | D13, D15 | P6 |
| `docs/{hu,en}/quality-gates.md` | a `test-report/` fa `dev-test/` ága (84–90) | `round-NN/dev-deploy/`, a kísérlet-blokk mutatója; a `rollback.log` csak megálláskor | D13, D15, D19 | P6 |
| `docs/{hu,en}/alespec-sdlc.md` | a verzió-tábla (hu 75–76, en 77–78), a „Három dolog” 3. pontja (hu 86–90, en 88–92), *Második eset — külön hibajavító ciklus* (hu 201–222, en 208–229) | a név `cycle-12.1_bugfix_<slug>`; a futó (vagy felfüggesztett) ciklus elé szúrt hibajavító ciklus a helyét a számában hordozza, a tervezett tételek nem tolódnak; futó ciklus nélkül `cycle-14_bugfix_<slug>`, és a tervezettek a mai módon mögé tolódnak; futó hibajavító ciklust másik nem előzhet meg; quick-flow-nál `cycle-12.1_bugfix_quick-flow_<slug>` (a flow-tag a `bugfix` után); `-for-MM` nincs; a „nem a szám hordozza” mondat helyett: a `.X` jelzi az időbeli megelőzést; *Megkeresi a futó ciklust* (hu 181, en 187), *Irányít* (183 / 189) és az irányítás táblája (185–189 / 191–195): a nyitott ciklusokat minden ágon keresi, a felfüggesztett ciklus a számozásban futónak számít (az új hibajavító ciklus elé kerül, kérdés nélkül), futó hibajavító ciklusnál az új hiba annak része, kérdés nélkül — a „bármikor bármelyik választható” itt már nem igaz | D16, D17, D20 | P7 |
| `docs/{hu,en}/full-flow.md` | a hiba-belépő bekezdése (170), a döntési tábla (174–178), *Két szempont* (180) | a hibajavító ciklus neve és sorszáma; a tábla új sora: futó hibajavító ciklus → az új hiba annak része; felfüggesztett ciklus → elé kerül | D16, D17, D20 | P7 |
| `docs/{hu,en}/conventions.md` | *Számozás és ágnyitás scripttel* (42), *Egy ciklus elvetése* (43) | az alsorszám (`NN.X`) és a `bugfix` név; a roadmap-szabály új mondata: az alsorszám (`12.1`) a két egész közé esik, nem foglal egész számot; az `elvetés: NN` alsorszámmal is | D16, D17 | P7 |
| `docs/{hu,en}/skills-and-agents.md` | a `/as-report-bug` sora (28) | a 2. ág mappaneve; a nyitott ciklusok keresése minden ágon, a felfüggesztett futónak számít, futó hibajavítónál Ág 1 | D16, D20 | P7 |
| `docs/{hu,en}/centralized-ci.md` | (137, 403, 414) | mérve: az ág `cycle-NN` száma általános említés; nem érintett, a végrehajtáskor újraolvasva | — | — |
| `docs/{hu,en}/lightweight-flow.md`, `platform-integration.md` (41), `cycle-artifacts.md` | — | mérve: a `cycle-NN_quick-flow_<név>` a normál quick-flow ciklusé, a `cycle-open.py` említése általános — nem érintett, a végrehajtáskor újraolvasva | — | — |
| `README.md`, `README-HU.md` | `A folyamat` / `The process` (197, 230), `Hol tesztelünk` / `Where we test` (237–264), `Teljes SDLC` (118–132) | a 07 dev deployja egy mondatban, a határvonal-tábla (P3); a 9. lépés sora és a „Hol tesztelünk” dev-teszt bekezdése: az önjáró hurok, Sonarral és kódreview-val (P6) | D1, D4, D13 | P3, P6 |
| `ale-spec-directory-structure.md` | 1.6 `prompts/scripts/` (146–176), 2.3 a ciklus mappája (372–413); 1.2 a `09-merge-deploy-test.md` sora (51), a `test-report/dev-test/` sora (397) | a `run-tests.py` új módja, `round-NN/dev-deploy/` (P3); a 09 hurka (P6) | D8, D13 | P3, P6 |
| `ale-spec-directory-structure.md` | 1.2 `00-project-setup.md` (41), `03a` (44), `validate-quick-flow.md` (60); 1.6 `doc_parsers.py` (146), `analyze-gate-check.py` (148) | a feltétel-tábla, a két mező, a tábla olvasója, formátum `5` (P1); `DA1` a táblából, `DA4` (P2); a quick-flow felismerése a `files:` sorokból (P4) | D2, D5, D7, D11 | P1, P2, P4 |
| `ale-spec-directory-structure.md` | 1.2 `01-add-cycles.md` (42), `report-bug.md` (55), `quick-flow.md` (58), `small-change.md` (59); 1.6 `phase-commit.py` (156), `phase-close.py` (157), `main-ahead-check.py` (158), `roadmap-merge.py` (168), `roadmap-close.py` (172), `cycle-open.py` (183), `version-bump.py` (186), `ci-run-skill.sh` / `ci-run-review-merge.sh` (198–199), új sor: `cycle_ids.py`; 2.3 `spec-plan.md` (382) | a hibajavító ciklus neve `cycle-NN.M_bugfix_<slug>`, a `cycle_ids.py` új sora; a `report-bug.md` (55) és a `cycle-open.py` (183) sorában a `--list-open` szerepe (minden ágon, a felfüggesztett futó) és a `--bugfix` / `--before` a `--bugfix-for MM` helyett — szakaszonként újramérve | D16–D18 | P7 |
| `docs/{hu,en}/concepts.md`, `quick-start.md` | `Mit nem állít…` (36), `Beolvasztás` (174) | mérve: általános dev-teszt említés; nem érintett, a végrehajtáskor újraolvasva | — | — |
| `docs/en/living-docs.md` | `specs/test-conventions.md` (61) | mérve: általános említés; nem érintett | — | — |
| `docs/{hu,en}/README.md`, `existing-project.md`, `living-docs.md` (hu), `model-selection.md`, `platform-integration.md`, `routes.md` | — | mérve: nincs találat; nem érintett | — | — |
| `improvements/framework-development.md` | — | mérve: nincs találat; a kör a fejlesztési folyamatot nem változtatja — nem érintett | — | — |
| `improvements/meta-improve-prompts.md` | `A workflow felépítése` (a `07` és a `09` sora), `7/v` elv, `A promptok aktuális állapota`; a `Determinisztikus kapu- és segéd-scriptek` táblájának `analyze-gate-check.py`, `run-tests.py`, `doc_parsers.py` sora (145, 146, 187); az `as-report-bug` sora (28), a `cycle-open.py` (160) és a `version-bump.py` (180) sora | a 07 dev deployja; a 09 önjáró hurka; a 7/v egy mondattal és a kérdéssel; `DA4`, a dev-deploy mód, a `--deploy-failure --no-rollback`, `CONVENTIONS_FORMAT = 5`; a hibajavító ciklus neve és sorszáma, `--bugfix` / `--before`, a `bugfix` tag mint `PATCH`-jel, a `cycle_ids.py` új sora; a kör összefoglalója | D1–D21 | P5 |
| `docs/{hu,en}/full-flow.md` | a hibajavító út bekezdése (186) | a hibajavító ciklus záró üzenete (`09`, `09b`; központi CI-nál a `09a`; No-VCS-ben a `09` `n/a` ága) figyelmeztet a felfüggesztett ciklusra, megnevezi az ágát és a megállás fázisát, a szinkron parancsát és a várható folytatást adja, és felajánlja a visszaváltást; központi CI-nál a szinkron a PR beolvasztása után enged tovább | D22–D25 | P8 |
| `docs/{hu,en}/alespec-sdlc.md` | *Második eset — külön hibajavító ciklus*, a visszatérés mondata (hu 220–223, en 227–230) | ugyanez röviden; a „kimondja a visszatérést” helyett: a script adja, az ágens felajánlja a váltást | D22–D24 | P8 |
| `docs/{hu,en}/skills-and-agents.md` | a `/as-merge-deploy-test` (22), `/as-create-pr` (23), `/as-merge` (24) és `/as-synchronize-cycle` (30) sora | hibajavító ciklus végén: a felfüggesztett ciklus folytatása, a visszaváltás felajánlása; a 23. sorban: „központosított úton nincs helyi parancs — kivéve, ha egy felfüggesztett ciklus vár”; a 22. sorban: No-VCS-ben az `n/a` ág záró farka | D22–D25 | P8 |
| `docs/{hu,en}/centralized-ci.md` | *Mi a központosított SDD* (22) | a „helyi parancs nem következik” kivétele: hibajavító ciklusnál a felfüggesztett ciklus folytatása (a szinkron a PR beolvasztása után) | D22, D23 | P8 |
| `docs/{hu,en}/conventions.md` | az áttekintő lista `Review and merge` pontja (26) | No-VCS-ben (`n/a`) a ciklusvég az `/as-merge-deploy-test` `n/a` ága (verzió, roadmap `✅`, záró farok); a PR-es skillek nem futnak | D25 | P8 |
| `docs/{hu,en}/cycle-artifacts.md` | a `bugfix-XX/bug-report.md` sora (43) | a fogyasztók közé: a ciklusvég záró üzenete (`09`, `09a`, `09b`) — a `Felfüggesztett ciklus` mező | D22 | P8 |
| `ale-spec-directory-structure.md` | 1.6 `phase-close.py` (157) | a hibajavító ciklus végének folytatás-farka; a `08` `n/a` ága | D23, D25 | P8 |
| `improvements/meta-improve-prompts.md` | a prompt-tábla `09-merge-deploy-test.md`, `09a-create-pr.md`, `09b-merge.md` sora (116–118); a scriptek táblájának `phase-close.py` sora (168; a mai „`n/a` → `exit 2`” állítással); a kör összefoglalója | a visszaváltás kérdése és a folytatás-farok; a `09` `n/a` ágának záró farka; a ciklusvég `n/a` ága `/as-merge-deploy-test` (nem `exit 2`); a P8 egy mondattal | D22–D25 | P8 |
| `docs/{hu,en}/troubleshooting.md` (23), `quality-gates.md` (198), `alespec-sdlc.md` (157–162), `README.md`, `README-HU.md`, `improvements/framework-development.md` | — | mérve (4. validálás, `grep -rnE 'felfüggeszt|visszatér|visszavált|synchronize-cycle'`): a felfüggesztett ciklus említése általános, a teendőjük igaz marad — nem érintett | — | — |
