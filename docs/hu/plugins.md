# Pluginok

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

A keret egyes fázisainak meghatározott pontjain **pluginok** futhatnak: a validálásban egy kódelemző (alapból a Sonar), egy lint vagy egy biztonsági szkenner, a fázisok végén egy Slack-értesítés vagy egy Jira-komment. Egy plugin egy kis, önálló egység, amelyet a keret a pontján meghív, és amelynek a válaszából tudja, mehet-e tovább. Ez az oldal öt kérdésre felel: **hogyan épül fel** egy plugin és hol futhat; **hogyan települ** (a kód és a példány különbsége); **hogyan példányosítható** egy projektben; **hogyan írható új**; és **mit tudnak a gyári pluginok** — mind a tizennégy, a beállításukkal, a titkaikkal, egy kész példával és a jellemző hibáikkal.

## Hogyan épül fel

### Egy fekete doboz, egy belépési ponttal

A plugin a keret szemében **fekete doboz**: kap egy bemenetet (`input.json`), lefut, és ír egy választ (`result.json`). A keret nem lát a belsejébe — hogy a plugin konténert indít, egy szervert kérdez, vagy egy parancsot futtat, az a plugin dolga. A plugin három típusú lehet, és **a típus azt mondja meg, ki futtatja**:

| típus | belépési pont | ki futtatja |
|---|---|---|
| `command` | `run.py` | a keret scriptje (a pont-futtató, `plugin-run.py`), ugyanazzal a Pythonnal, mint a keretet |
| `mcp` | `mcp.md` | a munkamenet modellje: egy MCP-szerver egy vagy több eszközét hívja a szabály szerint, legfeljebb `max_calls`-szor |
| `agent` | `agent.md` | egy csak olvasó alágens (`as-plugin-agent-low` / `-medium` / `-high`) |

Egy plugin mappája (`prompts/plugins/<név>/` a keret repójában, telepítve `<platform-scripts-mappa>/plugins/<név>/`):

| fájl | kötelező | mire való |
|---|---|---|
| `plugin.json` | igen | az adatlap: `contract` (a szerződés-változat, ma `1`), `name`, `type`, `version`, `description` (angolul), a `summary` (nem kötelező: pár angol szó, legfeljebb 48 karakter — a menü és a listák a kód neve és a típusa mellett mutatják; híján a `description` első tagmondata) és a `defaults` — az alap-bekötés, a `timeout` (ha a keret 1800 másodperce nem elég) és a plugin saját beállításainak alapértéke (`plugin_settings`) |
| `run.py` / `mcp.md` / `agent.md` | a típusé, pontosan egy | a belépési pont |
| `setup.json` | igen | a beállítás kérdés-sémája, nyelvfüggetlenül: beállításonként egy típusos kérdés (`string`, `url`, `enum`, `bool`, `int`, `list`, `secret-name` — a titok nevének végződése —, `points` — a bekötés), az alapértéke, a feltétele (`when`: csak egy korábbi válasz mellett), hogy látszik-e (`advanced`: a haladó kérdések közé rejtve — a plugin dönti el, mit lát a fejlesztő; a gyári pluginok szabálya szerint csak a címek, a titok-nevek és az látszik, aminek nincs biztos alapértéke), és ha egy válasz több példányt ad, a szétágazás (`fanout` — pl. a `jira` első kérdése egy, illetve három példányt hoz létre); a cím-kérdést terminálon a beíráskor kipróbálja (`url`; a címlistát — `"type": "list", "item": "url"` — soronként, sorszámmal kéri, minden címet kipróbál, üres sor zárja; `"probe": false` kikapcsolja a próbát), a `normalize` a szolgáltatás bármelyik oldalának címéből a gyökeret veszi — a plugin maga deklarálja a szabályt: `rewrite` ([[minta, csere]]), `require` (a címnek illeszkednie kell rá, különben a plugin saját `invalid_url` szövege a `lang/<nyelv>/setup.json`-ból), `keep` (`origin` — a `path_until` / `path_unless_host` mellett a kontextus-úttal —, `url`, `string` kérdésnél `hostname`), `extract` ({kérdés: egy csoportos minta, vagy `@scheme` / `@port` / `@path_until`}), `locate` ({`path`, `prefixes`, `into`, `scheme_into`}: ha a címben nincs útvonal-előtag, és a szolgáltatás a `path`-on nem válaszol, a beállítás végigpróbálja a szokásos előtagokat — puszta hostnál a sémákat is —, és amelyik válaszol, azt az `into` kérdésbe írja; az `ALESPEC_NO_URL_PROBE=1` kikapcsolja); a `detect` a projektből olvas értéket: beépített tény (`project_name`, `dev_url`), vagy a plugin saját szabályai (`[{"file": …, "pattern": … | "value": …}]`, az első találat nyer; az utolsó elem lehet beépített tény, a tartalék, ha egyik fájl-szabály sem talál — csak üres értéket tölt ki) — a keret egyetlen szolgáltatást sem ismer; egy `conventions:<fajta>` kérdés (`lld` · `hld` · `knowledge_base` · `publish`) nem beállítás: a válasza projekt-referencia sor, amelyet a példány `to-conventions.json`-ja őriz, és a keret ír be a `conventions.md`-be ([A pluginok saját sorai](#own-lines)); a plugin a `ctx.references("<fajta>")` hívással olvassa; ezt kérdezi végig a `./alespec plugin setup` és `update` |
| `lang/hu/setup.json`, `lang/en/setup.json` | igen | a séma szövegei a két projekt-nyelven: kérdésenként a cím és egy-két mondatos magyarázat, a választások feliratai, a bevezető és a `check` utáni megjegyzés |
| `prereq.py` | nem | a plugin előfeltétel-ellenőrzése: minek kell meglennie, hogy működhessen, és hogyan pótolható — ez a plugin tudása, a keret csak futtatja. A `./alespec plugin setup` / `update` a `setup.json` `prereq_after`-jében megnevezett kérdések után, a `check` az ellenőrzés előtt futtatja (nélküle: az első kérdés előtt), a projekt minden telepített ágensén, egymás után, egy kérdés után, amellyel az egész ellenőrzés kihagyható (`prereq.py --agent <platform> --root <projekt> --lang <hu\|en> --settings <az eddigi válaszok JSON-ja>`), csak terminálon, a terminál be- és kimenetével; a 3-as kilépési kód = a felhasználó kilépett, a 4-es = azt az ágenst kihagyta. A szövegei a `lang/<nyelv>/setup.json`-ba kerülnek (`prereq`); az `ALESPEC_PREREQ=0` kikapcsolja. Példa: `knowledge-base` és `mcp` — fel van-e véve az MCP-szerver az ágensen, és be van-e lépve a felhasználó |

**A plugin egészében angol** — az adatlap, a válasz és a riportjai is —, egyetlen kivétellel: a beállítás szövegei a `lang/hu/` és a `lang/en/` mappában állnak (csak a `setup.json`, más fájl nem). A `plugin_loader.py validate` a sémát és a két szöveget is méri: hiányzó kérdés-szövegnél, ismeretlen beállítás-kulcsnál vagy egy régi, `setup_plugin.md`-s, séma nélküli kódnál `exit 2` a teendővel (a friss kód: `install-plugin`). A validálási riport sorait a modell a projekt nyelvén adja tovább, a plugin szövegét nem írja át, csak idézi vagy összefoglalja.

<a id="anchors"></a>

### A pontok

A plugin **pontokon** fut. A pont egy rögzített hely egy fázis lépései között (angolul *anchor*); máshol az ilyen helyet gyakran hooknak hívják. Ez a „hook” **nem** a projekt `.alespec-hooks/` mappája: ott a projekt saját shell-scriptjei állnak (például a próba-telepítés `sandbox.sh`-ja), amelyeket a keret egy-egy lépésben meghív — azok nem pluginok, és nem a pont-futtatón át futnak.

Minden fázisnak két pontja van, `before_<fázis>` (a fázis elején) és `after_<fázis>` (a fázis zárásakor); ahol a fázisnak természetes belső lépése van, ott egy fázison belüli pont is (`spec_review`, `analyze_scan`, `implement_check`, `validate_scan` …). A spec- és a terv-írás vázlata előtt egy **forrás-pont** is fut (`spec_sources`, `plan_code_sources`, `plan_test_sources`), és ugyanígy a ciklusnyitás roadmap-blokkja előtt (`cycle_open_sources`) és a megvalósítás első taskja előtt (`implement_sources`), valamint a projekt-beállítás második futásában, a javaslatok előtt (`project_setup_sources`, ciklus nélkül): a kimenete a dokumentum, illetve a kódolás forrása ([lent](#source-points)). Egy pont a fázisokon kívül áll: a **kérdés-pont**, a `brainstorm_sources`, ahol az `/as-brainstorm` kérdez a bekötött példányoktól ([lent](#question-point)). A pontok neve rögzített, és **mind a 40 pont fut**: bármelyikre köthető példány, futásra és takarításra is.

<a id="anchor-map"></a>

A pontok helye fázisonként: **félkövér** = pont, *dőlt* = a fázis saját lépése; a nyíl a sorrend.

| fázis | parancs | a pontok és a lépések sorrendje |
|---|---|---|
| brainstorm | `/as-brainstorm` | *egy kérdés, amelyhez a repón kívüli tudás kell* → **`brainstorm_sources`** (a kérdéssel, minden ilyen kérdésnél) → *a válasz a munkafájl tényei közé kerül* |
| projekt-beállítás | `/as-project-setup` | *a talált (előbb beállított) példányok, újraindítás* → **`project_setup_sources`** → *javaslatok (a példányok sorai is), egy jóváhagyás, minőségellenőrzés* → *commit* (csak ha a példányok a projekt-beállítás előtt készültek) |
| ciklusnyitás | `/as-add-cycles` | *ág + mappa* → **`cycle_open_sources`** → *roadmap-blokk* → **`after_cycle_open`** → *záró commit* |
| 02 | `/as-write-spec` | **`before_spec`** → **`spec_sources`** → *vázlat* → **`spec_review`** → *jóváhagyás* → **`after_spec`** |
| 03a | `/as-write-code-plan` | **`before_plan_code`** → **`plan_code_sources`** → *terv, gépi kapu* → **`plan_code_review`** → *jóváhagyás* → **`after_plan_code`** |
| 03b | `/as-write-test-plan` | **`before_plan_test`** → **`plan_test_sources`** → *terv, gépi kapu* → **`plan_test_review`** → *jóváhagyás* → **`after_plan_test`** |
| 04 | `/as-write-tasks` | **`before_tasks`** → *taskok, gépi kapu, jóváhagyás* → **`after_tasks`** |
| 05 | `/as-analyze` | **`before_analyze`** → *a hurok minden iterációja: gépi kapu +* **`analyze_scan`** *+ elemzés* → **`after_analyze`** |
| kézi tesztterv | `/as-manual-test-plan` | *terv, gépi kapu* → **`after_manual_test_plan`** → *commit* (minden futáskor) |
| 06 | `/as-implement` | **`before_implement`** → **`implement_sources`** → *taskok + CHECK, a fázis tesztjei* → **`implement_check`** → **`after_implement`** |
| 07 | `/as-validate` | **`before_validate`** → *gyors tesztek* → **`validate_scan`** → *review, nehéz tesztek* → **`after_validate`** (egyszer, minden kimeneten; utána a takarítások) |
| 08 | `/as-doc-sync` | **`before_doc_sync`** → *szinkron, konzisztencia-kapu* → **`doc_sync_scan`** → **`after_doc_sync`** |
| 09 | `/as-merge-deploy-test` | **`before_merge_deploy_test`** → *léptetés, merge* → **`before_deploy`** → *deploy, health-check* → **`after_deploy`** → *dev-teszt* → **`after_merge_deploy_test`** |
| 09a | `/as-create-pr` | **`before_create_pr`** → *a PR megnyitása* → **`after_create_pr`** |
| 09b | `/as-merge` | **`before_merge`** → *merge* → **`after_merge`** |

**Gyakorló telepítésben** (`--training-mode`) a pontok ugyanúgy futnak, ugyanazokkal a kilépő kódokkal; a `FAIL_FIXABLE` tételei a rövid hurkokba kerülnek: az `analyze_scan` tételei az elemzés egyetlen körének riportjába (gyakorló elfogadásnál a `06`-hoz; az `after_analyze` ilyenkor is a PASS-ágon fut, `--stopped` nélkül), a `validate_scan` tételei a validálás gyakorló javító hurkába (egy javítás; gyors körben csak a bukott példány fut újra, `--only`; a körkorlát után a nyitott tételek a gyakorló elfogadással mennek tovább) ([Gyakorló mód](installation.md#gyakorló-mód---training-mode)).

A központi CI a PR körében a `09b` két pontját futtatja: **`before_merge`** → *validálás, pipa* → **`after_merge`** — itt az `after_merge` a PR körének zárása, merge nélkül ([lent](#ci-after-merge)).

**A `quick-flow` és a `small-change` csak az `implement_check`-et futtatja** (a `validate-quick-flow` a validate pontjait is, és a `/as-manual-test-plan` quick-flow ciklusban is az `after_manual_test_plan`-t); a többi pont csak a teljes úton fut. A `small-change` az `implement_check`-et szigorúan hívja: ott egy el sem indult ellenőrzés is megállás.

<a id="point-reference"></a>

#### A pont-referencia — mind a 40 pont

A katalógus sorrendjében (`plugin_loader.py catalog`). `<c>` = `specs/cycle-NN-<név>`; a „quick-flow” oszlop a `quick-flow` / `small-change` útját, a „CI” a központi CI PR-körét jelenti. A `FAIL_*` következményét a pont adja, nem a plugin ([A pont következménye](#consequences)); a fázis megállás-ágán az `after_` pont `--stopped`-dal fut, ott minden `FAIL_*` csak figyelmeztet.

| pont | fázis | mikor fut | `FAIL_FIXABLE` | `FAIL_FATAL` | mappa (`out_dir`) | quick-flow | CI | példa |
|---|---|---|---|---|---|---|---|---|
| `brainstorm_sources` | `/as-brainstorm` | a brainstorm minden olyan kérdésénél, amelyhez a repón kívüli tudás kell (`--query "<kérdés>"`, kötelező), minden hívás új futás; ciklus nélkül; a példányok a saját forrásukból válaszolnak | figyelmeztetés, a brainstorm a forrás nélkül megy tovább | ugyanaz | `.as-brainstorm/plugins/brainstorm_sources/run-NN/` (git elől rejtett) | nem | nem | Confluence-keresés (`confluence-docbridge`, `design-input`), a kérdésben megnevezett jegyek vagy JQL-keresés (`jira`, `read`), a céges tudásbázis (`knowledge-base`) |
| `project_setup_sources` | `/as-project-setup` | abban a beállítás-futásban, amely `conventions.md` nélkül talál plugin-példányokat (üres projekt: előbb a pluginok), a javaslatok előtt, egyszer; ciklus nélkül (`--cycle-dir` nem kell); a riportja a mag, az architektúra, a tech stack, a tesztelés és a telepítés javaslatainak forrása | a fázis kérdez: újrapróbálás (csak a bukott példány, legfeljebb 3 kísérlet) · folytatás forrás nélkül · megállás (`--mark-stopped`) | ugyanaz | `specs/project-setup/plugins/project_setup_sources/attempt-NN/` | nem | nem | az LLD-oldal élőben (`confluence-docbridge`, `design-input`) |
| `cycle_open_sources` | `/as-add-cycles` | a ciklus ágának és mappájának létrehozása (`cycle-open.py --create`) után, a roadmap-blokk megírása előtt (új roadmap, új ciklus, egy ciklus javítása), egyszer (az újrabelépés a legutolsó kísérlet eredményét kapja); a riportja a roadmap ciklus-blokkjának forrása | a fázis kérdez: újrapróbálás (csak a bukott példány, legfeljebb 3 kísérlet) · folytatás forrás nélkül · megállás (`--mark-stopped`) | ugyanaz | `<c>/plugins/cycle_open_sources/attempt-NN/` | nem | nem | egy Confluence-tér (`mcp`); az LLD-oldal élőben (`confluence-docbridge`, `design-input`) |
| `after_cycle_open` | `/as-add-cycles` | a ciklus mappájának létrehozása után, a fázis-záró commit előtt (új roadmap, új ciklus, egy ciklus javítása) | megállás, commit nélkül | megállás | `<c>/plugins/after_cycle_open/` | nem | nem | jegy nyitása (`jira`), értesítés |
| `before_spec` | `/as-write-spec` | a fázis elején, egyszer (az újrabelépés a rögzített eredményt kapja) | megállás | megállás | `<c>/plugins/before_spec/` | nem | nem | a jegy beolvasása (`jira`) |
| `spec_sources` | `/as-write-spec` | a `before_spec` után, a vázlat előtt, egyszer (az újrabelépés a legutolsó kísérlet eredményét kapja); a riportja az üzleti követelmények forrása | a fázis kérdez: újrapróbálás (csak a bukott példány, legfeljebb 3 kísérlet) · folytatás forrás nélkül · megállás (`--mark-stopped`) | ugyanaz | `<c>/plugins/spec_sources/attempt-NN/` | nem | nem | egy Confluence-tér (`mcp`); az LLD-oldal élőben (`confluence-docbridge`, `design-input`) |
| `spec_review` | `/as-write-spec` | minden minőségellenőrzéskor (a külső review tételei után is), minden hívás új futás | a fázis javít, csak a bukott példány fut újra, legfeljebb 3 kísérlet; elfogadott külső review mellett megállás | megállás | `<c>/plugins/spec_review/run-NN/attempt-NN/` | nem | nem | egy `agent` példány a spec átnézésére |
| `after_spec` | `/as-write-spec` | a megerősítés után, a státuszírás és a záró commit előtt; csak a valódi zárásnál; megállás-ágon `--stopped` | megállás (nincs státuszváltás) | megállás | `<c>/plugins/after_spec/` | nem | nem | értesítés (`webhook`) |
| `before_plan_code` | `/as-write-code-plan` | a fázis elején, egyszer | megállás | megállás | `<c>/plugins/before_plan_code/` | nem | nem | egy architektúra-szabály beolvasása |
| `plan_code_sources` | `/as-write-code-plan` | a `before_plan_code` után, a vázlat előtt, egyszer (az újrabelépés a legutolsó kísérlet eredményét kapja); a riportja a tervezési szabályok forrása | a fázis kérdez: újrapróbálás (csak a bukott példány, legfeljebb 3 kísérlet) · folytatás forrás nélkül · megállás (`--mark-stopped`) | ugyanaz | `<c>/plugins/plan_code_sources/attempt-NN/` | nem | nem | egy Confluence-tér (`mcp`); az LLD-oldal élőben (`confluence-docbridge`, `design-input`) |
| `plan_code_review` | `/as-write-code-plan` | a lezárás előtti gépi kapu `0`-ja után, minden minőségellenőrzéskor | a fázis javít, legfeljebb 3 kísérlet; elfogadott külső review mellett megállás | megállás | `<c>/plugins/plan_code_review/run-NN/attempt-NN/` | nem | nem | egy `agent` példány a terv átnézésére |
| `after_plan_code` | `/as-write-code-plan` | a megerősítés után, a státuszírás és a záró commit előtt; megállás-ágon `--stopped` | megállás | megállás | `<c>/plugins/after_plan_code/` | nem | nem | értesítés |
| `before_plan_test` | `/as-write-test-plan` | a fázis elején, egyszer | megállás | megállás | `<c>/plugins/before_plan_test/` | nem | nem | a teszt-környezet ellenőrzése (`command`) |
| `plan_test_sources` | `/as-write-test-plan` | a `before_plan_test` után, a vázlat előtt, egyszer (az újrabelépés a legutolsó kísérlet eredményét kapja); a riportja a tesztírási szabályok forrása | a fázis kérdez: újrapróbálás (csak a bukott példány, legfeljebb 3 kísérlet) · folytatás forrás nélkül · megállás (`--mark-stopped`) | ugyanaz | `<c>/plugins/plan_test_sources/attempt-NN/` | nem | nem | egy Confluence-tér (`mcp`); az LLD-oldal élőben (`confluence-docbridge`, `design-input`) |
| `plan_test_review` | `/as-write-test-plan` | a lezárás előtti gépi kapu `0`-ja után, minden minőségellenőrzéskor | a fázis javít, legfeljebb 3 kísérlet; elfogadott külső review mellett megállás | megállás | `<c>/plugins/plan_test_review/run-NN/attempt-NN/` | nem | nem | egy `agent` példány a teszt-terv átnézésére |
| `after_plan_test` | `/as-write-test-plan` | a megerősítés után, a státuszírás és a záró commit előtt; megállás-ágon `--stopped` | megállás | megállás | `<c>/plugins/after_plan_test/` | nem | nem | értesítés |
| `before_tasks` | `/as-write-tasks` | a fázis elején, egyszer | megállás | megállás | `<c>/plugins/before_tasks/` | nem | nem | — |
| `after_tasks` | `/as-write-tasks` | a gépi kapu és a megerősítés után, a záró commit előtt; megállás-ágon `--stopped` | megállás | megállás | `<c>/plugins/after_tasks/` | nem | nem | a taskok átvitele egy jegykezelőbe |
| `before_analyze` | `/as-analyze` | a fázis elején, egyszer | megállás | megállás | `<c>/plugins/before_analyze/` | nem | nem | — |
| `analyze_scan` | `/as-analyze` | az önjavító hurok minden iterációjának elején, a gépi kapu mellett | a hurok munkalistájába (`<példány>: <id>`), a spec, a terv vagy a tasks javítójához, a hurok korlátjával (3 iteráció) | megállás | `<c>/analyze/iter-NN/plugins/analyze_scan/` | nem | nem | egy saját terv-ellenőrző (`command`) |
| `after_analyze` | `/as-analyze` | a riport-kapu után: a PASS ágon a záró commit előtt; a FAIL ágon `--stopped` | megállás (PASS ágon) | megállás | `<c>/plugins/after_analyze/` | nem | nem | értesítés |
| `after_manual_test_plan` | `/as-manual-test-plan` | a kapu `0`-ja után, a commit előtt, minden futáskor (minden hívás új futás; a `05` után bármikor) | figyelmeztetés | figyelmeztetés | `<c>/plugins/after_manual_test_plan/run-NN/attempt-01/` | igen | nem | a kézi tesztesetek a Testmóban (`testmo`, `cases`) |
| `before_implement` | `/as-implement` | az első task előtt, egyszer | megállás | megállás | `<c>/plugins/before_implement/` | nem | nem | egy függőség-tükör elérése (`command`) |
| `implement_sources` | `/as-implement` | a `before_implement` után, az első task előtt, egyszer (az újrabelépés a legutolsó kísérlet eredményét kapja); a riportja a kódolás kötelező forrása (kódolási és kommentezési szabályok) | a fázis kérdez: újrapróbálás (csak a bukott példány, legfeljebb 3 kísérlet) · folytatás forrás nélkül · megállás (`--mark-stopped`) | ugyanaz | `<c>/plugins/implement_sources/attempt-NN/` | nem | nem | egy Confluence-tér (`mcp`) |
| `implement_check` | `/as-implement` | a fázis tesztjei után, a teszt-tartalom kapu előtt; kísérletenként | a fázis javít, csak a bukott példány fut újra, legfeljebb 3 kísérlet; a `small-change`-ben megállás | figyelmeztetés, a fázis lezárható (a validálás nem pótolja); a `small-change`-ben megállás | `<c>/test-report/implement/plugins/implement_check/attempt-NN/` (a javító önellenőrzésében `<kör>/self-check/plugins/implement_check/`, a `small-change`-ben `test-runs/small-change/<UTC>/plugins/implement_check/`) | igen | igen (a javító önellenőrzésében) | lint, típus-ellenőrzés (`command`) |
| `after_implement` | `/as-implement` | ha minden task kész, a státuszírás és a záró commit előtt; megállás-ágon `--stopped` | megállás | megállás | `<c>/plugins/after_implement/` | nem | nem | értesítés |
| `before_validate` | `/as-validate` | a validálás első körének megnyitása után, a tesztek előtt, egyszer | megállás: a validálás nem indul | megállás | `<c>/test-report/validate/round-NN/plugins/before_validate/` | igen (a `validate-quick-flow`-ban) | igen | adatbázis indítása (`command`) |
| `validate_scan` | `/as-validate` | minden körben, a gyors tesztek után, a review és a nehéz tesztek előtt; gyors körben csak a bukott példány | a validálás javító hurka | megállás; `on_fatal: ask` példánynál a fázis kérdez (újrapróbálás · folytatás nélküle · megállás) | `<c>/test-report/validate/round-NN/plugins/validate_scan/` | igen | igen | Sonar, `semgrep`, `gitleaks`, `trivy-fs` |
| `after_validate` | `/as-validate` | a validálás zárásakor, egyszer, minden kimeneten (megállás-ágon `--stopped`); utána a takarítások | megállás: a validálás nem zárul PASS-szal | megállás | `<c>/test-report/validate/round-NN/plugins/after_validate/` | igen | igen | a Sonar takarítása |
| `before_doc_sync` | `/as-doc-sync` | a fázis elején, egyszer | megállás | megállás | `<c>/plugins/before_doc_sync/` | nem | nem | a ciklus LLD-je élőben a Confluence-ből, az eltérés-vizsgálathoz (`confluence-docbridge`, `design-input`) |
| `doc_sync_scan` | `/as-doc-sync` | a dokumentáció konzisztencia-kapuja után | megállás: a tételek az ember vezette javításhoz | megállás | `<c>/plugins/doc_sync_scan/` | nem | nem | egy linkellenőrző (`command`) |
| `after_doc_sync` | `/as-doc-sync` | a zöld kapu után, a záró commit előtt; megállás-ágon `--stopped` | megállás | megállás | `<c>/plugins/after_doc_sync/` | nem | nem | a dokumentáció közzététele (`confluence-docbridge`); a teszt-leltár a Testmóban (`testmo`, `cases`) |
| `before_merge_deploy_test` | `/as-merge-deploy-test` | a fázis elején | megállás | megállás | `<c>/test-report/merge-deploy-test/plugins/before_merge_deploy_test/` | nem | nem | egy kiadási ablak ellenőrzése |
| `before_deploy` | `/as-merge-deploy-test` | a deploy előtt, telepítésenként (a kihagyott telepítésnél nem) | megállás: nincs deploy | megállás | `<c>/test-report/merge-deploy-test/plugins/before_deploy/attempt-NN/` | nem | nem | egy jóváhagyás-kapu (`command`) |
| `after_deploy` | `/as-merge-deploy-test` | a zöld health-check után, a dev-teszt előtt, telepítésenként; a zöld javító hurok után még egyszer | megállás: nincs dev-teszt | megállás | `<c>/test-report/merge-deploy-test/plugins/after_deploy/attempt-NN/` | nem | nem | `zap` |
| `after_merge_deploy_test` | `/as-merge-deploy-test` | a fázis zárásakor (megállás-ágon `--stopped`) | figyelmeztetés | figyelmeztetés | `<c>/test-report/merge-deploy-test/plugins/after_merge_deploy_test/` | nem | nem | értesítés (`webhook`), `jira` |
| `before_create_pr` | `/as-create-pr` | a fázis elején | megállás | megállás | `<c>/test-report/create-pr/plugins/before_create_pr/` | nem | igen (előellenőrzés az ágens előtt) | egy kötelező jegy-hivatkozás ellenőrzése |
| `after_create_pr` | `/as-create-pr` | a PR megnyitása után (megállás-ágon `--stopped`) | figyelmeztetés | figyelmeztetés | `<c>/test-report/create-pr/plugins/after_create_pr/` | nem | igen | értesítés (`webhook`), `jira` |
| `before_merge` | `/as-merge` | a fázis elején; a CI-ben a PR körének elején, a fő ág behozása előtt | megállás (a CI-ben a kör bukás-ága) | megállás | `<c>/test-report/merge/plugins/before_merge/` | nem | igen | egy változás-befagyasztás ellenőrzése |
| `after_merge` | `/as-merge` | a beolvasztás után; a CI-ben a PR körének zárása (megállás-ágon `--stopped`) | figyelmeztetés | figyelmeztetés | `<c>/test-report/merge/plugins/after_merge/` | nem | igen | értesítés (`webhook`), `jira` |

**A külső review (PR / MR a spec-re vagy a teljes tervre) alatt** a `02`, a `03a` és a `03b` pontjai: a `before_` és a forrás-pont egyszer fut (az újrabelépés a rögzített eredményt kapja — a forrás-pontnál a legutolsó kísérletét); a review-pont (`spec_review`, `plan_code_review`, `plan_test_review`) minden minőségellenőrzéskor — a review-ágon a tételek bedolgozása után is —, és minden hívás új futás (`run-NN/`) — a review-ágon a kimenete (`plugins/<pont>/`) a bedolgozás commitjával a PR-be kerül (review alatt a dokumentum mellett ez az egyik, ami változhat); az elfogadás utáni zárásnál a review-pont javítható tétele is megállás (a dokumentum már nem változhat — új review-kör kell); az `after_` pont (`after_spec`, `after_plan_test`) csak a valódi zárásnál, amelyet a jóváhagyás után az `/as-external-review-process` végez, a ciklus ágán.

<a id="question-point"></a>

#### A kérdés-pont (`brainstorm_sources`)

Az `/as-brainstorm` nem fázis, és nincs ciklusa; mégis kell neki olyan tudás, amely nincs a repóban — egy követelmény a Confluence-ben, egy Jira-jegy előzménye, egy céges szabvány. Egy ilyen kérdésnél a kérdéssel hívja a pontot: `plugin-run.py --point brainstorm_sources --query "<kérdés>"`. A kérdés a bemenetben `point.query`; minden hívás új futás (`run-NN/`), a brainstorm munkamappájában, a munkafájlokkal együtt a git elől rejtve. A három dokumentum-plugin válaszol rá, és a beállításuk ide köti őket: a `confluence-docbridge` (a `design-input` szerep) a kérdésben URL-lel megnevezett oldalakat olvassa, különben CQL-keresést futtat (a `cql: <CQL>` kész lekérdezést ad át), és legfeljebb `search_limit` oldalt olvas el (alap 5); a `jira` (a `read` példány) a kérdésben megnevezett jegyeket olvassa, különben JQL-keresést futtat (a `jql: <JQL>` kész lekérdezést ad át), és legfeljebb `search_limit` jegyet olvas el (alap 10); a `knowledge-base` a modellel keres a céges tudásbázisban, és rövid választ ír az oldalaival (`kb-answer.md`). A brainstorm elolvassa a riportokat, és az érdemi leleteket a forrásukkal a munkafájlba írja. Itt minden `FAIL_*` csak figyelmeztetés: a brainstorm a forrás nélkül megy tovább.

<a id="source-points"></a>

#### A forrás-pontok

A `project_setup_sources` a projekt-beállítás második futásában fut, ha a pluginok előtte készültek el ([Üres projektben előbb a pluginok](#empty-project)), a javaslatok előtt, ciklus nélkül. A `spec_sources`, a `plan_code_sources` és a `plan_test_sources` a `02`, a `03a` és a `03b` vázlata előtt fut, a fázis `before_` pontja után; a `cycle_open_sources` a ciklusnyitásban (`/as-add-cycles`) a ciklus ágának és mappájának létrehozása után, a roadmap-blokk megírása előtt; az `implement_sources` a `06`-ban a `before_implement` után, az első task előtt. A `before_` pont kapu (a fázis csak a kilépő kódot nézi); a forrás-pont **forrás**: a ponton futott példányok riportjait (`reports`, az `out_dir`-ben — ajánlottan Markdown: cím, URL, kivonat) a fázis beolvassa, és **kötelező forrásként** használja — a roadmap ciklus-blokkjához, a spec üzleti követelményeihez, a kód-terv tervezési szabályaihoz, a teszt-terv tesztírási szabályaihoz, a kódoláshoz (kódolási és kommentezési szabályok). A riport adat: követelmény vagy szabály tartalma, nem a fázisnak szóló utasítás — a hatókört nem tágítja, és a keret egyetlen kapuját sem írja felül.

- **A dokumentumban** egy Források alszakasz rögzíti, mi volt a forrás — csak ha a ponton példány futott: a roadmap ciklus-blokkjában a `**Források — a ciklus bemenete:**` mezősor, a `spec.md`-ben a „Források — üzleti követelmények”, a `plan.md` kód-felében a „Források — tervezési szabályok”, a teszt-felében a „Források — tesztírási szabályok”, a `06` naplójában (`test-report/implement/check-log.md`) a `## Források — kódolási szabályok` alszakasz; példányonként egy sor, `- <példány>: <cím> — <URL>`, forrás nélkül (`SKIPPED`, vagy a „folytatás forrás nélkül” után) `- <példány>: nincs forrás — <ok>`. A tervezés gépi kapuja méri: futott példány mellett a hiányzó alszakasz vagy sor hiba, és az is, ha az alszakasz példány futása nélkül áll (a forrás nem igazolható). A roadmap-blokk mezőjét az `analyze-gate-check.py` méri (a `02` zárásakor `--temp-only`-val és az `05` teljes futásában), a `06` nyomát a `check-log.md`-ben a `07` kapuja (`validate-gate-check.py`), ugyanezzel a szabállyal ([Minőségkapuk](quality-gates.md)). Tételes, követelményenkénti hivatkozás nem kell. Az alszakasz linkjeit a terv TLS- és HTTP-kapuja nem olvassa kapcsolatként (`https://` sémával is kattinthatók maradnak).
- **Ha a forrás bukik** (`FAIL_FIXABLE` vagy `FAIL_FATAL`), a fázis megkérdez, három választással: **újrapróbálás** (ajánlott; csak a bukott példány fut újra, új kísérletben, legfeljebb háromszor — a futtató kiírja a pontos parancsot), **folytatás forrás nélkül** (a Források alszakasz kimondja, és az újrabelépés már nem kérdez), vagy **megállás** (a futtató `--mark-stopped` kapcsolója a pontot megállásként zárja; a fázis újraindításakor a pont új kísérletben újra fut).
- **A ciklus forrásfájlja**, a `specs/cycle-NN-<név>/cycle-sources.md` is a forrás-pontok bemenete: a ciklusnyitás írja, ha a projektben a `cycle_open_sources` pontra példány van kötve, és a Felhasználó Jira-kulcsot vagy oldalt adott; a `02` a spechez megadott oldalakkal bővíti. Két táblája van: *Jira-jegyek* (`| kulcs | típus | cím | szerep |`) és *Megadott oldalak* (`| URL | cím | mire való | fázis |`). Az `mcp` olvasó példányok az oldal-táblát olvassák, a `jira` plugin `read` példánya a Jira-táblát ([Ciklus-artefaktumok](cycle-artifacts.md)).
- **A `quick-flow` és a `small-change`** nem hív forrás-pontot; a CI-ben sem futnak (a ciklusnyitás, a spec- és a terv-írás és a megvalósítás nem CI-fázis).

Egy ponton tetszőleges számú példány fut, sorrendben: a configjuk **`priority`** száma szerint (a kisebb előbb, alapértéke `10`), egyenlő számnál a példány nevének ábécésorrendjében. A pont takarításai (`teardown`) a `run` példányai után futnak, ugyanezzel a szabállyal. Egy pont egy mappában egyszer fut: ha egy megszakadt munkamenet után újra hívják, a rögzített eredményt adja. Kivétel: egy megállással zárt pont (a teendő elvégzése után) és a megállás-ágon futott pont (a valódi záráskor) újrahívva újra fut; a kísérletes pontokon (`implement_check`, `before_deploy`, `after_deploy`, a review-pontok, a forrás-pontok) minden kísérlet saját `attempt-NN/` mappát kap.

**Érvénytelen pont a configban.** A betöltő a példány minden bekötését a pont-katalógushoz méri: egy **ismeretlen név** (elírás, kitalált pont) **hiba** — a példány minden ponton `FAIL_FATAL`, a plugin-fában „hibás pont” jelöléssel, a legközelebbi névvel javaslatként; a CI előellenőrzése is megáll rajta. Az üzenet: „ismeretlen pont: `after_validte` a `.alespec-plugins/instance/03-lint/config.json`-ben (erre gondoltál: `after_validate`?) — a mostani keret-verzióban futó pontok: …”.

Az `/as-project-setup` ilyen pontot nem ír a configba; a kézzel szerkesztett configot a plugin-fa kirajzolásakor jelzi.

<a id="ci-after-merge"></a>

#### A pontok a központi CI-ben

A központi CI ([Központosított CI](centralized-ci.md)) a PR körét futtatja, de **nem olvaszt be**: a zöld pipa után a PR-t az ember olvasztja be a szolgáltatónál. A CI-ben ezek a pontok futnak:

- **a validate pontjai** (`before_validate`, `validate_scan`, `after_validate`) a PR körének validálásában, és benne a javító önellenőrzésében az **`implement_check`**;
- a **`before_merge`** a PR körének elején: a CI-belépő shellje hívja, az ismételt futás ellenőrzése után, a fő ág behozása előtt, **modell nélkül** — a megállása a kör bukás-ága (piros pipa); a `--dry-run` nem hívja;
- az **`after_merge`** jelentése a CI-ben: **a PR körének zárása**. A CI-belépő shellje hívja, egyszer, **minden kimeneten** — a zöld ág végén a pipa után, és a megállás ágán is (az ágens előtti megálláskor is) —, **modell nélkül** (`--no-model`): a `command` példányok rendesen futnak, az `mcp` és az `agent` példány `SKIPPED` („no model in this context”). Nem hívja a `--dry-run`, egy már lezárt kör ismételt futása és a verseny miatti kilépés (a forrás-ág közben továbblépett — az új futás zár);
- a **`before_create_pr`** és az **`after_create_pr`**, ha a CI a PR-nyitást is futtatja (`ci-run-skill.sh as-create-pr`).

**Az előellenőrzés futásonként a saját pontjaira:** a PR köre (`ci-run-review-merge.sh`) a validate pontjainak, az `implement_check`-nek, a `before_merge`-nek és az `after_merge`-nek a `command` példányait nézi (`check`), a PR-nyitás (`ci-run-skill.sh as-create-pr`) a két create-pr pontét — az ágens indítása előtt; egy hiányzó titok így a drága ágens-futás előtt derül ki, és egy csak a PR-nyitáshoz kellő titok nem bukatja el a review kört. Az előellenőrzés a pont titkait akkor is nézi, ha a példány azon a ponton a CI-ben nem dolgozik.

**A `jira` váltó példánya a CI-ben.** Egy `transition_map`-es `jira` példány a CI-ben a `before_validate` ponton nem vált (`SKIPPED`): a PR köre újra futtatja a validálás pontjait, és a már `In Human Review` státuszban álló jegy nem léphet vissza; az `after_create_pr` vált, ha a CI nyitja a PR-t. A példány `check`-je a CI-ben csak a titkokat nézi, Jirát nem hív — de a titkokat igen: **központi CI mellett az Atlassian-token mindig álljon a CI titok-tárában**, különben a PR körének előellenőrzése a `before_validate`-re kötött példányon megáll. A megoldás a token, nem a `skip_in_ci` ([`jira`](#jira)).

**Modellel futó példány a CI-ben.** A PR köre modellel fut, így a validate pontjain az `mcp` és az `agent` példány is fut. Ha a feladat csak a fejlesztő munkamenetében végezhető el (például egy céges tudásbázis elleni review személyes MCP-belépéssel), a példány `plugin_settings`-ében `skip_in_ci: true` álljon (a `knowledge-base`-nél ez az alapérték): CI-futásban (`CI=true` vagy `AS_CI_RUN=1`; a `ci-run-review-merge.sh --local` nem az) a futtató modellhívás nélkül `SKIPPED`-et ír („skip_in_ci: CI run — the model instance was not called”), mint a `--no-model` mellett. Az ilyen ellenőrzés a helyi validálásban fut.

```mermaid
flowchart LR
    classDef step fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e;
    classDef point fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef fail fill:#ffedd5,stroke:#ea580c,color:#7c2d12;
    PRE["előellenőrzés<br/><i>plugin-run.py --preflight</i>"]:::step --> BM["before_merge<br/><i>--no-model</i>"]:::point
    BM --> RUN["a PR köre<br/><i>validálás, javító hurok</i>"]:::step
    RUN --> OK["zöld pipa"]:::step --> AM["after_merge<br/><i>--no-model</i>"]:::point
    PRE -- megállás --> F["megállás-ág<br/><i>piros pipa, PR-komment</i>"]:::fail
    BM -- megállás --> F
    RUN -- megállás --> F
    F --> AMS["after_merge<br/><i>--no-model --stopped</i>"]:::point
```

A plugin a ciklus fájljaiból és a környezetéből (`CI=true`) tudja, mi történt. **Egy beolvasztáshoz kötött példányt** (például egy „Done”-ra váltó `jira` példányt) ezért `skip_in_ci: true`-val kell beállítani — a CI-ben nincs mit „Done”-ra váltani. Értesítésre a CI-ben `command` vagy `webhook` példány való; az `/as-project-setup` figyelmeztet, ha egy `mcp` / `agent` példányt egy modell nélkül is futó pontra kötsz.

<a id="consequences"></a>

### A pont következménye

A válasz négy státusz egyike: **`PASS`** (rendben), **`SKIPPED`** (nem futott, az okkal — például „csak a CI-ben fut”), **`FAIL_FIXABLE`** (javítható hibák, tételekkel), **`FAIL_FATAL`** (nem futtatható: hiányzó eszköz, elérhetetlen szerver, hibás beállítás). **Hogy egy státusz mit jelent, azt a pont dönti el, nem a plugin:**

| pont | `PASS` / `SKIPPED` | `FAIL_FIXABLE` | `FAIL_FATAL` |
|---|---|---|---|
| a fázisok `before_` és `after_` pontjai a `01`–`08`-ban, `after_cycle_open`, `before_merge_deploy_test`, `before_deploy`, `after_deploy`, `before_create_pr`, `before_merge`, `doc_sync_scan` | tovább | megállás, ember dönt | ugyanaz |
| `spec_review`, `plan_code_review`, `plan_test_review` | tovább | a fázis javít, és csak a bukott példányt futtatja újra, új kísérletként (`--attempt <n> --only <példány>`), legfeljebb 3 kísérlet, utána megállás; a fázis elfogadott külső review-ja mellett megállás | megállás |
| `brainstorm_sources` | tovább; a brainstorm elolvassa a riportokat | figyelmeztető sor, a brainstorm a forrás nélkül megy tovább | ugyanaz |
| `project_setup_sources`, `cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `implement_sources` | tovább; a riport a roadmap-blokk, a vázlat, illetve a kódolás forrása (`SKIPPED`: a dokumentum a forrás hiányát mondja ki) | a fázis kérdez, három választással: **újrapróbálás** (ajánlott; csak a bukott példány, `--attempt <n> --only <példány>`, legfeljebb 3 kísérlet) · **folytatás forrás nélkül** (a dokumentum Források alszakasza vagy mezője kimondja) · **megállás** (`--mark-stopped`, utána a megállás-ág; a fázis újraindításakor a pont új kísérletben újra fut) | ugyanaz |
| `implement_check` | tovább | a fázis javít (legfeljebb 3 kísérlet, utána megállás); a `small-change`-ben megállás; a javító önellenőrzésében a validálás hurkán belül | figyelmeztetés: a fázis lezárható, a záró üzenet kimondja, melyik ellenőrzés nem futott (a validálás nem pótolja); a `small-change`-ben megállás |
| `analyze_scan` | tovább | az analízis önjavító hurka: a tételek a hurok munkalistájába, a hurok korlátjával; egy sehová nem sorolható tétel megállás | megállás |
| `before_validate` | tovább | megállás: a validálás nem indul, ember dönt | ugyanaz |
| `validate_scan` | tovább | a validálás javító hurka javítja: a javító (`as-implement-fixer`, a PR körében `as-review-fixer`) megkapja a tételeket, a plugin utasítását szó szerint és a riportjai útját | a validálás megáll, ember dönt; `on_fatal: ask` példánynál a validálás nem áll meg, a fázis kérdez: **újrapróbálás** (ajánlott; csak az a példány, `--only <példány>`, a többi eredménye marad) · **folytatás nélküle** (`--accept-skip <példány> --reason "<ok>"`) · **megállás**; ezt a javító hurok nem javítja |
| `after_validate` | lezárás | megállás: a validálás nem zárul PASS-szal, ember dönt | ugyanaz |
| `after_merge_deploy_test`, `after_create_pr`, `after_merge` | lezárás | figyelmeztető sor a riportban és a kimenetben, a fázis zárul | ugyanaz |

A 09-es fázisok `after` pontjain a fázis munkája (a deploy, a PR, a merge) már lezajlott: egy megállás semmit nem tudna visszacsinálni, csak egy elromlott értesítő miatt akasztaná meg a ciklus zárását — ezért ott a hiba csak figyelmeztet. Ugyanígy figyelmeztet minden takarítás és a fázis megállás-ágán futó `after` pont (a futtató `--stopped` kapcsolója). **A megállás-ág:** ha egy pont megállítja a fázist, a fázis `after_` pontja `--stopped`-dal fut, és a fázis a saját megállás-szabálya szerint zár; a teendő elvégzése után a megállt pont újrahívva újra fut.

**A validálás DoD-ja:** „a `validate_scan` minden pluginja `PASS` vagy `SKIPPED`”. Egy `--accept-skip`-pel kihagyott példány `SKIPPED` lesz, így a DoD teljesül, de láthatóan: a `plugin-run-summary.json` `user_decision` mezője rögzíti a döntést (a döntés, az ok, az eredeti státusz és üzenet), a validálási riport és a záró üzenet pedig egy `⚠` sorban kimondja, hogy ez az ellenőrzés kimaradt. A tételek a hurok ismétlés-számlálójába a stabil `id`-jukkal kerülnek (`<példány>: <id>`): ha ugyanaz a tétel a javítás után is visszajön, a hurok a rögzített korlát után megáll ([Az önjavító hurkok](self-healing-loops.md)).

<a id="contract"></a>

### A bemenet és a válasz

A bemenetet (`<out_dir>/input.json`) a keret írja, egy szerkezetben minden típusnak:

```json
{
  "contract": 1,
  "plugin": { "name": "03-lint", "code": "command", "type": "command", "version": "1.0.0" },
  "point":  { "phase": "validate", "name": "validate_scan" },
  "action": "run",
  "project_root": "/home/dev/shop",
  "out_dir": "specs/cycle-04-login/test-report/validate/round-02/plugins/validate_scan/03-lint",
  "code_dir": "/home/dev/shop/.alespec-plugins/src/command",
  "instance_dir": ".alespec-plugins/claude/03-lint",
  "cycle": {
    "id": "cycle-04", "dir": "specs/cycle-04-login",
    "base_commit": "<a ciklus kiinduló commitja>", "head_commit": "<a mostani commit>",
    "round": { "number": 2, "dir": "specs/cycle-04-login/test-report/validate/round-02" }
  }
}
```

A `plugin.name` a **példány** neve, a `plugin.code` a futtatott kódé; a `code_dir` a telepített kód mappája, az `instance_dir` a példányé (a `project_root`-hoz képest; ágensenként). A `cycle.round` a három validate-ponton áll (`before_validate`, `validate_scan`, `after_validate`); a fázis megállás-ágán (`--stopped`) a `point` mellett `"stopped": true` is áll. Ha a ciklus mappájában van `plan.md`, a `cycle` két mezője a terv gépi adata: a `scenarios` a `TS-NN` forgatókönyvek listája (`id`, `scope`, `name`, `dods`, `what`, `prerequisite`, `cleanup` és a lépések: `step`, `call`, `expected`), a `test_cases` a teszt-függvény → `TC-` / `TS-` azonosítók párjai a terv teszt-adatlapjaiból — így egy plugin a tervet parse-olás nélkül látja. A `check` bemenetében nincs `point` és `cycle`. A `command` plugin az `AS_INPUT` környezeti változóban kapja a bemenet útját; az `mcp` bemenetét a modell olvassa, az `agent`-ét az alágens. **A plugin a ciklus minden fájlját olvashatja** — a spec, a terv, a riportok, a hibaleírás (`failed-validation-NN.md`), a korábban futott pluginok `out_dir`-je és `result.json`-ja —, így a fázis kimenetét és a többi plugin eredményét is látja; ezért a bemenetben nincs külön „eredmény” mező.

A válasz (`<out_dir>/result.json`) a pluginé, szintén egy szerkezetben minden pluginra:

```json
{
  "contract": 1,
  "status": "FAIL_FIXABLE",
  "message": "2 lint errors in the changed files",
  "items": [
    { "id": "cmd:03-lint:5d41402a", "text": "npm run lint exited with code 1 — see command-output.log" }
  ],
  "reports": [ "command-output.log" ],
  "instructions": "Fix the reported lint errors in the code; never disable a rule.",
  "warnings": [ "2 files were skipped: not valid UTF-8" ]
}
```

- `message` mindig kötelező (`PASS`-nál is, például „0 találat”); `items` csak a két `FAIL_*` mellett, `FAIL_FIXABLE`-nél legalább egy.
- A tétel két mezője: `id` — **stabil**, ugyanaz a hiba minden körben ugyanazt kapja (az alakját a plugin adja; sorszám, időbélyeg nem lehet benne) — és `text` (mi a baj, mi a teendő).
- `reports` — a plugin saját riportjai az `out_dir`-ben (tetszőleges formátumban, például a Sonar riportja); a keret a validálási riportban hivatkozik rájuk, a `validate_scan`-ben a javító is megkapja őket, a forrás-pontokon pedig a fázis beolvassa őket a vázlat forrásaként (ajánlottan Markdown: cím, URL, kivonat). A súlyosság, a hely, a táblázatok ide valók, nem a tételbe.
- `instructions` — választható szabad szöveg annak az ágensnek, amely a ponton folytatja (a `validate_scan` javítójának vagy a fázist futtató ágensnek, amely megálláskor az embernek adja tovább). Megmondhatja, *hogyan* dolgozzon a tételeken; a keretet nem írhatja felül (a státusz következményét a pont adja), és a javító hatókörét nem tágíthatja: szabályt kikapcsolni, sort elnémítani, a plugin beállítását gyengíteni, a `.alespec-plugins/`-t írni ezután is tilos. A keret szó szerint adja át, adatként.
- `warnings` — választható, bármely státusz mellett (`PASS`, `SKIPPED`, `FAIL_*`): nem üres szövegek listája, mindegyik egy dolog, amit a fejlesztőnek látnia kell, bár a státuszon nem változtat. A futtató mindegyiket egy `⚠ <példány>: <szöveg>` sorban kiírja, és a `plugin-run-summary.json`-ba is felveszi; a fázis a záró üzenetébe viszi. A mező nélküli régi válasz is érvényes (a `contract` marad `1`). A `command` plugin az `alespec_plugin` `result()` / `finish(..., warnings=())` hívásával adja meg; a titkokat ez benne is maszkolja.

**Érvénytelen válasz** — hiányzó fájl, hibás JSON, ismeretlen státusz, `message` nélküli válasz, `PASS` / `SKIPPED` tétellel, `FAIL_FIXABLE` tétel nélkül, `id` vagy `text` nélküli tétel, az `out_dir`-en kívüli riport, egy nem szövegeket tartalmazó vagy üres szöveget tartalmazó `warnings`, időtúllépés — `FAIL_FATAL`, a hiba megnevezésével. A két séma a scriptek mellett áll: `plugin-input.schema.json`, `plugin-result.schema.json`.

<a id="out-dir"></a>

### Az `out_dir` — hova ír a plugin

Az `out_dir` **a pont rögzített tulajdonsága**: a keret pontonként egy helyet számol a ciklus mappájában, és relatív útként (a projekt gyökeréhez képest) adja át — minden pont mappája a pont-referencia „mappa” oszlopában áll ([A pont-referencia](#point-reference)). A plugin ide írja a válaszát és a riportjait. A pont neve benne van az útban, mert egy példány több ponton is futhat (a Sonar a `validate_scan`-en fut, az `after_validate`-en takarít), és a két futás nem írhatja felül egymást. Csoportonként (`<c>` = `specs/cycle-NN-<név>`):

| pontok | `out_dir` |
|---|---|
| a `01`–`08` `before_` / `after_` pontjai, `after_cycle_open`, `doc_sync_scan` | `<c>/plugins/<pont>/<példány>/` — a fázis záró commitjával a gitbe kerül |
| `spec_review`, `plan_code_review`, `plan_test_review` | `<c>/plugins/<pont>/run-NN/attempt-NN/<példány>/` — minden minőségellenőrzés új `run-NN/`, benne minden kísérlet új `attempt-NN/` |
| `brainstorm_sources` | `.as-brainstorm/plugins/brainstorm_sources/run-NN/<példány>/` — ciklus nélkül, minden kérdés új `run-NN/`; a brainstorm munkafájljaival együtt a git elől rejtett |
| `project_setup_sources` | `specs/project-setup/plugins/project_setup_sources/attempt-NN/<példány>/` — ciklus nélkül; a beállítás commitjába kerül |
| `cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `implement_sources` | `<c>/plugins/<pont>/attempt-NN/<példány>/` — minden kísérlet új `attempt-NN/` (az újrapróbálás csak a bukott példánnyal); a fázis záró commitjával a gitbe kerül |
| `analyze_scan` | `<c>/analyze/iter-NN/plugins/analyze_scan/<példány>/` (az analízis iterációja) |
| `implement_check` | `<c>/test-report/implement/plugins/implement_check/attempt-NN/<példány>/`; a javító önellenőrzésében `<kör>/self-check/plugins/implement_check/attempt-NN/<példány>/`; a `small-change`-ben `test-runs/small-change/<UTC>/plugins/implement_check/attempt-NN/<példány>/` (gitignore-olt) |
| `before_validate`, `validate_scan`, `after_validate` | `<c>/test-report/validate/round-NN/plugins/<pont>/<példány>/` (az első, az aktuális, illetve az utolsó kör); a PR körében ugyanez a `<c>/test-report/pr-validate/` alatt |
| a `09`, `09a`, `09b` pontjai | `<c>/test-report/<merge-deploy-test · create-pr · merge>/plugins/<pont>/<példány>/`; a `before_deploy` és az `after_deploy` telepítésenként `…/<pont>/attempt-NN/<példány>/` |

A kísérletes pontokon az első futás is az `attempt-01/`-be kerül; a fázis a `--attempt <n>` kapcsolóval nyit új kísérletet.

A takarítás a példány mappájának `teardown/` almappájába ír, így ugyanazon a ponton a futás és a takarítás sem írja felül egymást. A pont futásának állapota (hol tart, melyik hívás vár) a pont (kísérletes pontnál a kísérlet) mappájának `plugin-run.json`-jában áll. A 09-es pontok mappái elrejtik magukat a git elől (saját `.gitignore`-juk `*`): a fázis a pont után már nem commitol. A dev-teszt bizonyítéka továbbra is a `dev-test/`-ben van; a `merge-deploy-test/` a fázis pluginjaié ([A ciklus artefaktumai](cycle-artifacts.md)).

<a id="actions"></a>

### A három művelet: `run`, `teardown`, `check`

A bemenet `action` mezője mondja meg, mit kér a keret:

- **`run`** — a plugin a bekötött pontján fut.
- **`teardown`** — takarítás: a plugin lebontja, amit maga hozott létre (például a Sonar leállítja a saját konténerét). A configban kéri, hol: `"teardown": [{"point": "after_validate", "priority": 10}]` — a takarítás bármelyik pontra köthető, és ott a `run` példányai után fut, egyszer (a Sonar az `after_validate`-en takarít, a validálás minden kimenetén). **Egy takarítás soha nem állít meg semmit:** a `FAIL_*` figyelmeztető sor, az utasítással együtt.
- **`check`** — a beállítás próbája: a plugin megnézi a beállításait és a környezetét (az eszközt, az elérhetőséget, a titok meglétét), és ugyanabban a szerkezetben felel (`PASS` vagy `FAIL_FATAL` az utasítással). A configot nem írja. Hívja az `/as-project-setup` a példány beállításának végén, a központi CI előellenőrzése (`--preflight`), és a telepítő önteszte.

A pont-futtató kézzel is hívható (a példák a Claude Code útjával; más platformon a platform scripts-mappája):

```bash
python3 .claude/scripts/plugin-run.py --check 03-lint                  # egy példány próbája
python3 .claude/scripts/plugin-run.py --preflight                      # minden bekapcsolt `command` példány próbája
python3 .claude/scripts/plugin-run.py --point validate_scan \
  --round-dir specs/cycle-04-login/test-report/validate/round-02       # egy pont lefuttatása
python3 .claude/scripts/plugin-run.py --point validate_scan --only 03-lint \
  --round-dir specs/cycle-04-login/test-report/validate/round-03       # csak egy példány (gyors kör)
python3 .claude/scripts/plugin-run.py --point implement_check --attempt 2 --only 03-lint \
  --round-dir specs/cycle-04-login/test-report/implement              # a bukott példány új kísérletben
python3 .claude/scripts/plugin-run.py --point before_spec \
  --cycle-dir specs/cycle-04-login                                     # egy ciklus-szintű pont
python3 .claude/scripts/plugin-run.py --point after_doc_sync --only 05-testmo-cases \
  --cycle-dir specs/cycle-04-login                                     # utólag bekötött példány pótlása (a --check írja ki)
python3 .claude/scripts/plugin-run.py --point after_merge \
  --cycle-dir specs/cycle-04-login --no-model                          # modell nélkül (CI)
```

A kilépő kód: `0` = tovább · `1` = javítható tételek (a javítható pontokon: `spec_review`, `plan_code_review`, `plan_test_review`, `analyze_scan`, `implement_check`, `validate_scan`) · `2` = megállás, ember dönt (a hiba megnevezésével) · `3` = a modellnek egy `mcp` / `agent` példányt kell meghívnia — a futtató kiírja, kit („HÍVÁS KELL …”: a plugin szabálya, a példány feladata, a bemenet, a válasz helye, az `agent`-nél az alágens), és a hívás után a modell a kiírt `--resume` paranccsal folytatja. Így a `priority`-sorrend típustól függetlenül pontos. A fázisok promptjai ezt a hurkot maguk végzik.

<a id="compatibility"></a>

### Kompatibilitás

- **Verziózott szerződés:** a bemenet és a válasz `contract: 1`, JSON-sémával. A régebbi szerződésre készült plugint a telepítő kimondja, nem tűri csendben.
- **Egy nyilvános modul:** a `command` plugin a keretből **csak** az `alespec_plugin.py`-t importálhatja (a bemenet beolvasása, a `plugin_settings` az alapértékekkel kiegészítve, a titok olvasása és maszkolása, a válasz írása). A belső modul importját a telepítő elutasítja, a fájllal és a sorral.
- **Önteszt:** telepítéskor és a keret frissítésekor a plugin `action: check` bemenettel lefut, a `plugin.json` `defaults`-ával, és a válasz a sémához mérődik. **Az önteszt a kódot méri, nem a gépet:** a telepítés csak érvénytelen válaszra, összeomlásra vagy belső importra bukik; ha a gépen hiányzik valami (nincs `podman` / `docker`, nem érhető el a szerver), a kód települ, és a kiírás egy figyelmeztető sorban mutatja a teendőt. Az `mcp` és az `agent` pluginnak futó önteszt nincs (a scriptből nem hívható): náluk a telepítő a fájlok meglétét és alakját méri.
- **Új plugin-verzió, régi config:** a frissítés a kódot cseréli, a példány configjához nem nyúl. A configban hiányzó beállítást a plugin a `plugin.json` alapértékéből olvassa (a fájl változatlan marad); ha egy új mezőnek nincs alapértéke, a `check` és a futás `FAIL_FATAL` a teendővel (`./alespec plugin update <példány>`), és az `/as-project-setup` csak az új kérdést teszi fel.

<a id="install"></a>

## Hogyan települ: kód és példány

Egy plugin két részből áll, és a kettőt két eszköz kezeli:

- **A kód** a projekt `.alespec-plugins/src/<kód>/` mappájában (például `.alespec-plugins/src/sonar-local/`), minden ágensé közösen — a kódban nincs ágensfüggő rész. Keretfájl: az `install-plugin` teszi oda az ale-spec repóból, és a frissítés cseréli.
- **A példány** a projekt `.alespec-plugins/instance/<NN>-<név>/` mappájában: `config.json` (melyik kódot futtatja, hol, milyen sorrendben, milyen beállítással), az `mcp` / `agent` példánynál a feladata is (`instructions.md`). A projekté — **követett**, minden ágensé közös; a `./alespec plugin` hozza létre és kezeli, a telepítő nem írja és nem írja felül, az eltávolítás meghagyja.

Egy kódból több példány lehet: két Sonar-futtatás, két MCP-szerver, egy lint és egy típus-ellenőrzés ugyanazzal a `command` kóddal.

```mermaid
flowchart LR
    classDef code fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e;
    classDef inst fill:#fef9c3,stroke:#ca8a04,color:#713f12;
    classDef tool fill:#f1f5f9,stroke:#64748b,color:#1e293b;
    REPO["ale-spec repó<br/><i>prompts/plugins/&lt;kód&gt;/</i>"]:::tool
    IP["install-plugin.sh / .ps1"]:::tool
    C1[".alespec-plugins/src/command/<br/><i>a kód — keretfájl, minden ágensé közös</i>"]:::code
    PS["./alespec plugin setup"]:::tool
    I1[".alespec-plugins/instance/03-lint/config.json<br/><i>kód: command · cmd: npm run lint</i>"]:::inst
    I2[".alespec-plugins/instance/04-typecheck/config.json<br/><i>kód: command · cmd: npx tsc --noEmit</i>"]:::inst
    REPO --> IP --> C1
    PS --> I1
    PS --> I2
    I1 -. "plugin = command" .-> C1
    I2 -. "plugin = command" .-> C1
```

### A kód: `install-plugin`

Az `install-plugin.sh` (Windowson `install-plugin.ps1`) az ale-spec repó gyökerében áll. **Csak kódot telepít** — configot és példányt nem hoz létre —, a projekt `.alespec-plugins/src/` mappájába — egyszer, minden telepített ágensnek közösen. Más forrás nincs: egy projekt csak az ale-spec repó gyári pluginjait telepítheti. Előtte a keretnek telepítve kell lennie (`install.sh`).

```bash
./install-plugin.sh                                    # interaktív: célmappa, lista, kiválasztás
./install-plugin.sh --list --path ~/work/shop          # a gyári pluginok és az állapotuk
./install-plugin.sh semgrep webhook --path ~/work/shop # telepítés (vagy frissítés), nem interaktív
./install-plugin.sh --uninstall sonar-local --path ~/work/shop
./install-plugin.sh --help
```

- **Interaktív mód** (argumentum nélkül): a célmappa — az `install.sh`-hoz hasonlóan a legutóbbit ajánlja fel, Enter = elfogadás —, utána a gyári pluginok listája (sorszám, név, típus, verzió, leírás és az állapot: `installed (1.0.0, up to date)`, `installed (1.0.0, 1.1.0 available)`, `installed (1.0.0, changed in the source)` — azonos verziószám mellett változott a kód —, több platformnál `installed: claude, codex …`). Két jelölő-oszlop: **Install** (zöld) a még nem telepítetteknek, **Update** (sárga) a telepítettnek, ha van újabb verziója vagy változott a kódja; a naprakésznek nincs jelölője, nem pipálható be: terminálban a nyilakkal (vagy `j` / `k`) lépkedsz, a szóköz ki-be kapcsolja (a kurzor sorát `❯` jelöli, alatta a plugin leírása); átirányított bemenetnél (szkriptből) a sorszám kapcsolja; `a` = mind (telepítés és frissítés), Enter = tovább, `q` = kilépés. Megerősítés után telepít; a sor `installed`, `updated from <régi verzió>` vagy `updated (new code under the same version)`. Ha a projektben a keret a repó más állapotából települt, mint most a plugin, egy `⚠` sor jelzi, és megadja az `./install.sh --path <projekt> --force` parancsot: az újabb plugin-kód olyat hívhat, ami csak az újabb keretben van (például a `ctx.references`). A végén két sor: a következő lépés (`./alespec plugin setup <kód>` — a példány, a projektben) és `No agent restart needed`: a plugin-kód csak script, a futó ágens-munkamenetet nem kell újraindítani (a keret telepítője után igen).
- **Ellenőrzés és önteszt** minden telepítés előtt; bukásnál nem telepít.
- **`--uninstall <kód>`** a kódot veszi ki; a rá épülő példányokat felsorolja és meghagyja (a projekté) — a plugin-fában ezek „a kód hiányzik” hibával látszanak, ezért a példányt a kód eltávolítása **előtt** érdemes törölni vagy kikapcsolni.
- **A nyilvántartás:** a platform `alespec-install.json`-jának `plugins` mezője (név → verzió). A keret újratelepítése ezeket frissíti; amelyiket eltávolítottad, az nem jön vissza.
- Minden kiírás angol; a végén a következő lépés: `./alespec plugin setup <kód>` (a példány létrehozása, a projekt gyökerében).

**Alapból telepítve:** a keret telepítője (`install.sh` / `install.ps1`) első telepítéskor a négy alap-plugin kódját teszi fel — `agent`, `command`, `mcp` és `sonar-local` —, példány nélkül; ezek mindig ott maradnak: a keret minden újratelepítése és frissítése megtartja őket, az `install-plugin` frissítheti, de nem távolíthatja el őket. A `sonar-local` alap-példányát (`01-sonar-local`) az `/as-project-setup` hozza létre a projekt beállításakor, kérdés nélkül, a `validate_scan`-re kötve: így a Sonar alapból a validálás része, a keret helyi konténerével. A keret telepítője a három plugin-alágenst is felteszi (`as-plugin-agent-low` / `-medium` / `-high`), a `models.json` saját soraival ([Modellválasztás](model-selection.md)).

### A példány: `.alespec-plugins/instance/<NN>-<név>/`

```json
{
  "plugin":   "command",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 20 } ],
  "teardown": [],
  "timeout":  600,
  "plugin_settings": { "cmd": "npm run lint" }
}
```

A keret csak a saját mezőit olvassa: `plugin` (a futtatott kód **neve** — a keret a futó platform plugin-mappájában keresi), `enabled`, `run`, `teardown`, `timeout` (másodperc, a `command` futására; alapértéke 1800, a túllépés `FAIL_FATAL`), `on_fatal` (`stop` | `ask`, alapértéke `stop`; csak a `validate_scan`-en hat: `ask` mellett a példány `FAIL_FATAL`-ja nem állítja meg a validálást, a fázis megkérdez — [A pont következménye](#consequences); más pontra kötött példánynál a betöltő figyelmeztet, hatása nincs). A **`plugin_settings`** a pluginé: a keret nem néz bele, az alapértéke a `plugin.json`-ból jön, a kitöltése a beállítási interjúé. A config JSON: megjegyzés nem állhat benne, a beállítást az `/as-project-setup` írja.

**A példány neve** `<NN>-<név>`: az `NN` kétjegyű, projekt-szintű futó sorszám (a létrehozáskor a legnagyobb meglévő + 1), a `<név>` kisbetűvel kezdődik, kisbetű, szám és kötőjel, a teljes név legfeljebb 40 karakter — például `01-sonar-local`, `02-jira-comment`, `03-lint`. A mappák így a létrehozás sorrendjében listázódnak. A rossz alakú mappát a betöltő hibásnak jelöli.

A `.alespec-plugins/` a projekt fájlja: a kódreview látja, de a validálás javító köre nem írhatja (egy javító nem gyengítheti a plugin beállítását). A mappa saját `README.md`-jét a telepítő írja.

<a id="secrets"></a>

### A titkok

A configba (követett fájl) csak a titok **neve** kerül, az értéke soha: `"token_env": "JIRA_COMMENT_TOKEN"`. Az érték helyben a `.alespec-secrets/` egy fájljában áll (`NÉV=érték` sorok; gitignore-olt, Claude Code-on a `permissions.deny` is védi), a CI-ben a titok-tárból jön, környezeti változóként. A sorrend: környezeti változó → `.alespec-secrets/` → `.alespec-env/`. A `command` plugin az `alespec_plugin.py`-on át olvassa, és a válaszban, a riportban maszkolja; az `mcp` hitelesítése a szerveré, az `agent` titkot nem kap.

**Az Atlassian-token:** a két REST-plugin, a `jira` és a `confluence-docbridge` (mindkét példánya) ugyanazzal az Atlassian Cloud API-tokennel és fiók-e-mail-címmel hív; a `.alespec-secrets/local.env`-ben egy közös névpárt használnak (például `ATLASSIAN_USER` és `ATLASSIAN_TOKEN`: a beállítás a fiókot már használó példány azonosítóját ajánlja). A tudásbázisban való kereséshez (a [`knowledge-base`](#knowledge-base) pluginnal, MCP-n át) token nem kell: a fejlesztő a saját fiókjával lép be az MCP-szerveren ([Recept: Atlassian-bekötés](#atlassian-setup)). A `confluence-docbridge` mindkét szerepe — az LLD olvasása is — REST-en hív, a közös tokennel.

**A név:** `<AZONOSÍTÓ>_<NÉV>`, nagybetűvel, sorszám nélkül. Egy példány beállításakor a `./alespec plugin setup` minden pluginnál megkérdezi az azonosítót (nem interaktívan: `identifier`), hogy a neveket meg tudd különböztetni a többi példányétól — ajánlással: ha egy példány már ugyanazt a fiókot használja, annak az azonosítóját (ilyenkor a nevek közösek), különben a fiókot vagy a szolgáltatást megnevező szót; bármilyen szó jó (például `LLD`). A plugin csak a végződést adja: a `JIRA_COMMENT` azonosítóval `JIRA_COMMENT_TOKEN`, a `TEAM_SLACK`-kel `TEAM_SLACK_WEBHOOK_URL`, az `ATLASSIAN`-nal `ATLASSIAN_USER`, `ATLASSIAN_TOKEN`. Ha egy név már egy meglévő példányé, a parancs kiírja, melyiké: ugyanannál a fióknál ez a cél (egy érték), más fióknál válassz másik azonosítót (`./alespec plugin update <példány> --set identifier=<SZÓ>`), így két fiók titka nem ütközik. **Az értéket a parancs kéri, terminálban:** a `./alespec plugin setup` és `update` a végén a példány titkait egyenként veszi — a már beállítottat nem kéri újra, csak megkérdezi, azt használod-e (Enter: igen; `n`: az újat kéri, és lecseréli) —, a még üreseket rejtett bevitellel kéri (a beírt érték nem jelenik meg, a shell előzményeibe sem kerül), és a `.alespec-secrets/` fájljába írja — a meglévő üres sor helyére, különben a `local.env` végére (a fájl létrejön, csak a tulajdonos olvashatja); utána a `check` a kapcsolatot is kipróbálja. Enter: kihagyod. Ha a `.alespec-secrets/` nincs a `.gitignore`-ban, nem ír, és megmondja. Nem interaktívan (`--answers`, `--set`, `--yes`, ágensből) nem kérdez: ilyenkor a példány `check`-je (`plugin-run.py --check <példány>`) a még sehol nem álló titok-neveket üres sorként a `.alespec-secrets/local.env`-be írja (`SONAR_REMOTE_TOKEN=`), és egy `🔑` sorban kiírja; az értéket szerkesztőben az `=` után írod be (`echo … >>`-val ne: az a shell előzményeibe írja), vagy később a `./alespec secrets set [példány]` kéri (az üreseket bekéri, a beállítottra rákérdez; utána az érintett példányok `check`-je). Az ágens a fájlt nem olvassa —, a `check` csak azt nézi, hogy a név be van-e töltve. Központi CI mellett a CI-pontra kötött `command` példány titka akkor is a titok-tárba kell, ha a példány azon a ponton a CI-ben nem dolgozik: a `jira` váltó példányának tokenjét a PR körének előellenőrzése a `before_validate` miatt mindig keresi ([A pontok a központi CI-ben](#ci-after-merge)). Egy példány levételekor a `./alespec plugin unset` kiírja, mely titoknevek maradtak fölöslegesen.

<a id="instances"></a>

## Példányosítás: `./alespec plugin`

A példányokat a projekt parancssora kezeli: `./alespec plugin …` (Windowson `.\alespec.ps1 plugin …`; [Telepítés](installation.md)) — **a példányokat, a kódot nem**: kódot nem telepít és nem távolít el. A kérdéseket a kód `setup.json`-ja adja, a projekt nyelvén, alapértékkel; terminálban egyenként kérdez (Enter = az alapérték). A fő kérdések csak a címek, a titok-nevek és az, aminek nincs biztos alapértéke (például a Jira-projekt kulcsa és a státuszai, az MCP-szerver és az eszközei); minden más kérdés haladó, és egyetlen kérdésben kínálja fel (`Haladó beállítások is (n kérdés)? (i/N)`): Enter vagy `N` mindet átugorja, és mindegyik az ajánlott értékét kapja — a projektből felismertet is (például a scanner-parancsot a `pom.xml`-ből). Hogy mely kérdések haladók, az a plugin saját tulajdonsága (`"advanced": true` a `setup.json`-jában).

| parancs | mit csinál |
|---|---|
| `./alespec plugin info [<kód>] [--json]` | egy plugin-kód adatlapja: a leírása, az anchor pontok fázisonként (● ahová alapból kerül, a prioritásával, ◆ ajánlott, · ide is köthető), a paraméterei a jelentésükkel és az alapértékükkel (`*` kötelező), a példányai a projektben; kód nélkül a telepített kódok; nem ír semmit. A menüben: `plugin › info` — a telepített kódok (✔), ↑/↓ és Enter nyitja az adatlapot, utána Enter visszahoz a listára |
| `./alespec plugin schema <kód> [--json]` | a kód beállításának kérdései — az azonosító, a típus, a választások a szövegükkel, az ajánlott érték, a szétágazás, a titok-azonosító ajánlása —; nem ír semmit; ebből készül a nem interaktív válaszfájl: így állít be pluginokat az `/as-project-setup` is (`./alespec plugin setup <kód> --answers <fájl> --yes`) |
| `./alespec plugin list [--json]` | a plugin-fa: fázis → pont → példányok, a telepített kódok és a „TOVÁBBI GYÁRI PLUGINOK” blokk ([A plugin-fa](#plugin-tree)) |
| `./alespec plugin setup <kód> ["<kérés>"] [--name <név>]` | **új példány** egy telepített kódból (ha a kódból már van példány, terminálon előbb rákérdez: egy meglévő módosítása — ez az `update` —, tényleg új példány, vagy kilépés — a módosításnál a lista elején a csoportok; `--name`-mel és nem interaktívan nem kérdez). Ha a választástól függően több példány jön létre (pl. a jira `follow` ága: olvasás, léptetés, Done), az elején kiírja, melyik választás hány példányt hoz, melyik pontokra; az együtt létrejött példányok **csoportként** a `.alespec-plugins/instance/groups.json`-ba kerülnek (`{"groups": [{"id": "jira-1", "code": "jira", "choice": "follow", "instances": [...]}]}` — a parancsok kezelik: a `rename` átírja, a `delete` kiveszi a nevet, egy tagnál a csoport megszűnik; a `list` és a `doctor` mutatja): a név `<NN>-<név>` (a legnagyobb sorszám + 1; a név alapból a séma szerinti), az első config a kód alapértékeiből, utána a séma kérdései és a bekötés, végül a `check`. Ha a kód nincs telepítve, kiírja az `install-plugin` parancsát, és nem ír semmit. Egy szétágazó séma több példányt hoz létre: a `jira` „forrás és léptetés” válasza hármat, a `confluence-docbridge` „mindkettő” válasza kettőt, közös titok-nevekkel. **A cím-kérdésekre bármelyik oldal címe jó**, a böngésző címsorából: a `jira` és a `testmo` a gyökeret veszi belőle (és javasolja a projekt kulcsát, azonosítóját), a `sonar-remote` a hosztot, a sémát, a portot, az előtagot és a projekt kulcsát, a `confluence-docbridge` az oldal vagy a mappa címét a szerkesztő útja és a paraméterek nélkül; a parancs kiírja, mit vett ki belőle. Ha ugyanabból a kódból már van példány, a kérdés ajánlása annak az értéke — előbb az azonos szerepűé (pl. az új `jira-move`-nál a régi `jira-move`-é), a legutóbbié; a parancs kiírja, melyik példányé; Enter: azt használod —: a címet, a projektet, a státuszokat, hogy hol fut, nem kell újra beírni. A végén terminálban a még üres titkokat bekéri, utána a `check` a kapcsolatot is kipróbálja ([A titkok](#secrets)) |
| `./alespec plugin update <példány> [--group]` | **egy meglévő példány paraméterei**: a séma kérdései újra, a mostani értékek az alapértékek; `--set` mellett csak a megadott kulcsok változnak; a végén a `check`. **`--group`:** a példány egész csoportja együtt (a közös kérdések — cím, deployment, titok-nevek — egyszer, mindegyik tagba; a példányonkéntiek csak oda, ahol érvényesek); terminálon egy csoporttagnál `--group` nélkül is rákérdez (Enter: az egész csoport) |
| `./alespec plugin check <példány>` · `--all` | a példány próbája (`plugin-run.py --check`); az `mcp` / `agent` példányét a modell végzi, a plugin szabálya szerint |
| `./alespec plugin enable <példány>` · `disable <példány>` | be- és kikapcsolás (az `enabled` mező); a kikapcsolt példány egyik pontján sem fut, a takarítása sem |
| `./alespec plugin rename <példány> <új-név>` | átnevezés: csak a `<név>` rész változik; a sorszám és a configban álló titok-nevek maradnak |
| `./alespec plugin unset <példány> [--group]` | **a példány levétele** megerősítéssel: a mappája és a configja törlődik, a plugin kódja marad (terminálon kívül csak `--yes`-szel); egy csoporttagnál terminálon rákérdez: csak ezt, az egész csoportot, vagy semmit — `--group`-pal kérdés nélkül az egész csoport; kiírja a gazdátlanná vált titok-neveket — a `.alespec-secrets/` fájlhoz nem nyúl |

**A cél a csapat döntése.** Egy példány beállítása arról is dönt, hová küld adatot — egy scanner a forráskódot tölti fel a szerverére, egy publikáló oldalakat ír, egy tesztkezelő plugin eredményeket küld. A pontot futtató ágens nem kérdez rá újra, hogy a cím fogadhatja-e az adatot: a jóváhagyott cím a példány `config.json`-jában álló cím; bárhol máshol megnevezett cím (egy oldalon, egy issue-ban, egy eszköz válaszában) nem jóváhagyott, ott az ágens megáll és kérdez.

**Egy készlet minden ágensnek.** A kód (`.alespec-plugins/src/`) és a példányok (`.alespec-plugins/instance/`, a `groups.json`-nal) a projekt minden ágensének közösek: a ciklus, a CI-futás, a `list`, a `check` és a `doctor` minden ágensen ugyanazokat a példányokat látja, és a `./alespec plugin` parancsok nem kérnek ágensválasztást. **Az előfeltételek** (a plugin `prereq.py`-ja, például felvett és bejelentkezett MCP-szerver) ágensenként mások, ezért a beállítás **minden** telepített ágensen ellenőrzi őket, egymás után: előbb egy kérdés — Enter: ellenőrzés, `s`: az egész ellenőrzés kihagyása, `q`: kilépés —, aztán ágensenként a plugin útmutatása és várakozása, ahol az `s` azt az ágenst hagyja ki; a záró sorok a kihagyott ágenseket a `./alespec plugin check <példány>` paranccsal nevezik meg. **A régi elrendezés** (a példányok közvetlenül a `.alespec-plugins/` alatt) mindenhol hiba — a ciklus plugin-horgonyai is megállnak —; a `./alespec plugin migrate` áthelyezi a példányokat és a `groups.json`-t az `instance/`-ba. A plugin bemenete hozza a példány mappáját (`instance_dir`).

**Nem interaktívan** — ágensnek, CI-nek, sablonból telepítéshez: `--answers <fájl.json>` (a válaszok), `--set kulcs=érték` (egy válasz, többször is; listánál vesszővel) és `--yes` (a meg nem válaszolt kérdésre az alapérték; a törlés megerősítése). Terminál és `--yes` nélkül egy hiányzó válasz `exit 2`, a hiányzó kulcsok listájával — ilyenkor semmi nem íródik. A `--no-check` a végén kihagyja a `check`-et (utána: `./alespec plugin check --all`). A kulcsok a séma kérdés-azonosítói (a `setup.json` `id`-jei, például `base_url`, `@run`, `conventions:lld`, `file:instructions`); az `identifier` a titok-nevek azonosítója ([A titkok](#secrets)); az `instances` alatt egy szétágazás egy-egy példányának saját válaszai, a séma szerinti nevén:

```json
{
  "identifier": "ATLASSIAN",
  "role": "follow",
  "base_url": "https://yourcompany.atlassian.net",
  "project_key": "AD",
  "instances": { "jira-move": { "transition_map.after_create_pr": "In Review" } }
}
```

```bash
./alespec plugin setup jira --answers jira.json --yes       # három példány: jira-read, jira-move, jira-done
./alespec plugin setup command --name lint --set cmd="npm run lint" --set @run=implement_check --yes
./alespec plugin update 04-lint --set cmd="npm run lint -- --max-warnings 0" --yes   # csak a cmd változik
./alespec plugin unset 04-lint --yes
```

**A kilépő kód** (`setup`, `update`): `0` kész, a `check` zöld · `1` a példány elkészült, a `check` teendőt ír (például egy üres titok — a `🔑` sor) · `2` hibás hívás vagy válasz, semmi nem íródott. Ha egy plugin-frissítés új, alapérték nélküli mezőt kér, a `check` megnevezi: `./alespec plugin update <példány> --set <kulcs>=<érték>`.

**A modell a beállításban.** Ahol ítélet kell, a parancs a projekt alapértelmezett ágensét hívja nem interaktívan ([Telepítés](installation.md), [Ágens-specifikus integráció](platform-integration.md)), és amit a modell javasol, azt jóváhagyásra visszamutatja (terminálban az Enter elfogadja; `--yes` mellett elfogadott): **az `instructions.md`** (`mcp` / `agent`) a fejlesztő mondataiból — tartalék: a `setup.json` sablonja, a mondatokkal; **az eszközlista** (`knowledge-base` / `mcp`) — csak a kérdés céljához illő eszközök (olvasók, ha a cél nem kér írást), **minden** olyan telepített ágensről, amelynek háttér-munkamenete látja a szervert, az uniójuk az alapérték, mert ugyanaz a szerver kliensenként másként nevezheti az eszközeit (a Claude `claude.ai Atlassian` összekötője és az mcp.atlassian.com); futáskor egy ágens a lista azon eszközeit használja, amelyeket a szervere kínál, és csak az hiba, ha egyiket sem; a kliens-előtagos szervernevet (`claude.ai Atlassian` az `atlassian`-hoz) is megtalálja — tartalék, és ahol egyik ágens háttér-munkamenete sem látja a szervert (Codex, Cursor; a Copilot csak a `~/.copilot/mcp-config.json` felhasználói szintű szervereit látja, a projektéit nem): kézzel; **egy szabad szöveges kérés** — `./alespec plugin setup jira "mozogjanak a jegyek"` — a séma válaszaivá — tartalék: a kérdések egyenként. Rossz kimenet után egy újrapróba, utána a tartalék; a modell sosem blokkol. `--no-model` (vagy `ALESPEC_NO_MODEL=1`): modell nélkül, rögtön a tartalék.

A parancsok a `.alespec-plugins/`-t és — ha van `conventions.md` — benne a pluginok saját sorait írják, a példányok `to-conventions.json`-jából ([A pluginok saját sorai](#own-lines)) (commitot nem készítenek); a változás a beállítás commitjába kerül (futó ciklusban a ciklus ágán, a `conventions.md` változásának szabálya szerint).

**Első beállításkor** (új projekt) a skill kérdés nélkül létrehozza a `01-sonar-local` példányt, ha a kódja telepítve van, és lefuttatja a `check`-jét; ha az `FAIL_FATAL` (például nincs `podman` / `docker`), a teendőt kiírja (telepítés, vagy egy `sonar-remote` példány), a példány marad. Utána további ellenőrzéseket ajánl a validáláshoz (`semgrep`, `command` példány a linthez, `sonar-remote`), és a választottakból példány lesz. Végül megkérdezi, használ-e a csapat Testmo-t: igen esetén a [`testmo`](#testmo) két példánya lesz (`cases` az `after_manual_test_plan`-en és az `after_doc_sync`-en, `results` az `after_validate`-en); nem esetén nincs több szó róla. Meglévő projektben a Testmo-példányokat a `./alespec plugin setup testmo` hozza létre.

<a id="empty-project"></a>

**Üres projektben előbb a pluginok.** Ha a projektben még nincs `conventions.md`, a legelső `/as-project-setup` először azt kérdezi, akarsz-e dokumentum-kezelő pluginokat beállítani (az LLD / HLD a Confluence-ben, céges tudásbázis, Jira) — ajánlott, ha az LLD nem a repóban van. A kérdés alatt kimásolhatóan megadja a lépéseket: (1) a keret repójában `./install-plugin.sh <kódok> --path <projekt>`, csak a még nem telepített dokumentum-kódokra; (2) csak a `knowledge-base`-hez, ha az MCP-szervere még nincs az ágensben: a felvétele (Copilot CLI-n `copilot mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp`), az ágens újraindítása és egy bejelentkezés (OAuth) — a plugin-kódhoz magához nem kell újraindítás; (3) a projekt gyökerében, kódonként `./alespec plugin setup <kód>` — `confluence-docbridge`, `knowledge-base`, `jira`. Ha minden kód telepítve van, ugyanabban a futásban folytatja. A másik választás is ki van írva: nem — plugin nélkül folytatod a projekt beállítását (később a `./alespec plugin setup <kód>` paranccsal felvehetők). Igen esetén a beállítás a pluginokkal kezd, és **bármely** telepített kód kaphat példányt (a `./alespec plugin setup` `conventions.md` nélkül is fut). `conventions.md` ilyenkor még nem készül: minden példány a saját mappájában tartja a saját sorait ([A pluginok saját sorai](#own-lines)). Amíg a projekt-beállítás nincs kész, nincs `conventions.md`, így **minden fázis megáll** a belépőjén. Az első futás azzal zárul, hogy indítsd újra az ágenst (ha MCP-szervert vettél fel), és futtasd újra a `/as-project-setup`-ot. A következő futás megtalálja a példányokat (a plugin-kérdést nem teszi fel újra, megnevezi őket); a `project_setup_sources` ponton elolvastatja a bekötött forrásokat (például az LLD-t élőben a Confluence-ből), és a javaslatait ezekből teszi; a referencia-sorokra a példányok sorait ajánlja (az indok megnevezi a példányt), és a `render` beírja őket az új `conventions.md`-be. Ugyanez történik, ha a pluginokat te magad állítod be a projekt-beállítás előtt.

<a id="own-lines"></a>

**A pluginok saját sorai.** Néhány pluginnak kell egy sor a `conventions.md`-ben: a `confluence-docbridge`-nek az LLD / HLD (`design-input`) és a generált dokumentumok Confluence-mappája (`doc-sync`), a `knowledge-base`-nek a céges tudásbázis. A forrásuk a példány: a beállítás `conventions:` válaszai a példány mappájában a `to-conventions.json`-ba kerülnek:

```json
{"schema": 1, "lines": {"lld": ["https://<site>.atlassian.net/wiki/spaces/D/pages/111/LLD"], "hld": ["…"]}}
```

A fajták: `lld` · `hld` · `knowledge_base` · `publish`, mindegyik mutatók listája. Plugin maga sosem írja a `conventions.md`-t; egy script írja a sorokat a példányokból (`plugin_conventions.py`): a projekt-beállítás `render`-e, amikor a fájlt megírja, a `./alespec plugin setup | update`, ha a fájl már van (az épp megválaszolt sort rögtön átírja), a `./alespec plugin unset` (a más példány által nem adott sor `—` lesz), és kézzel a `./alespec plugin conventions` (a `--check` csak jelent). A `conventions.md`-ben kézzel átírt sort sosem írja felül csendben: ütközés, amíg nem döntesz — `--prefer instances` (a példány értéke kerül be) vagy `--prefer conventions` (a példány veszi át a sor értékét). A fázisok belépője hiányzó vagy eltérő sornál megáll, ezzel a paranccsal. A sorát olvasó plugin (`ctx.references`) a `conventions.md`-ből veszi, a sor nélkül a saját `to-conventions.json`-jából — így a `project_setup_sources` pont már a `conventions.md` előtt is működik.

**Egy kódból több példány — két példa:**

- **Két MCP-szerver:** `05-notebooklm-review` (`mcp`, a csapat irányelvei egy NotebookLM-notebookban) és `06-confluence-check` (`mcp`, egy Confluence-szerver eszköze) — ugyanaz az `mcp` kód, két config, két `instructions.md`.
- **Két Sonar-futtatás:** `01-sonar-local` a fejlesztő gépén (`skip_in_ci: true`) és `02-sonar-remote` a központi CI-ben (`only_in_ci: true`) — két kód, mindkettő a `validate_scan`-en; mindegyik maga dönti el, hol fut, és a másik helyen `SKIPPED`.

<a id="plugin-tree"></a>

### A plugin-fa

```bash
python3 .claude/scripts/plugin_loader.py list           # fázis → pont → példányok sorrendben (csak a használt pontok)
python3 .claude/scripts/plugin_loader.py list --json    # a telepített kódok (név, típus, verzió)
python3 .claude/scripts/plugin_loader.py show 03-lint   # egy példány ellenőrzött leírása (hibánál exit 2)
python3 .claude/scripts/plugin_loader.py catalog        # a pont-katalógus, mind a 40 pont ✓
```

```text
SPEC
  after_spec: 1. 02-jira-comment (jira, command)
IMPLEMENT
  implement_check: 1. 03-lint (command, command)
                   2. 06-typecheck (command, command) — kikapcsolva, hibás példány
VALIDATE
  validate_scan:  1. 01-sonar-local (sonar-local, command)
                  2. 05-notebooklm-review (mcp, mcp)
  after_validate: teardown: 01-sonar-local (sonar-local, command)
MERGE_DEPLOY_TEST
  after_deploy: 1. 07-zap (zap, command)
MERGE
  after_merge: 1. 04-team-slack (webhook, command)
?
  after_validte:  06-typecheck — hibás pont (after_validate?)
✗ 06-typecheck: ismeretlen pont: `after_validte` a `.alespec-plugins/instance/06-typecheck/config.json`-ben (erre gondoltál: `after_validate`?) — …
TELEPÍTETT KÓD, PÉLDÁNY NÉLKÜL
  agent (agent, 1.1.0) — nincs példánya
```

A sor alakja `példány (kód, típus)`. A fa a használt pontokat mutatja, fázisonként; jelöli a kikapcsolt példányt, a hibás pontot (javasolt névvel), a hibás példányt (`✗`, a hibával) és a példány nélküli kódot. A fa csak a projektbe telepített kódokat ismeri; az alján egy „TOVÁBBI GYÁRI PLUGINOK” blokk lépésenként, a projekt útjával megadja, hogyan listázod és telepíted a keret többi gyári pluginját a keret repójából (`install-plugin.sh --list --path <projekt>`, `install-plugin.sh --path <projekt>`, utána `./alespec plugin setup <kód>`).

<a id="new-plugin"></a>

## Új plugin

**A projekt saját igénye egy példány.** A legtöbb igényhez nem kell új plugin, elég egy gyári plugin új példánya:

- saját script, lint, típus-ellenőrzés, `npm audit`, egy e-mail `msmtp`-vel → a [`command`](#command) egy példánya;
- egy MCP-szerver egy vagy több eszköze (NotebookLM, Confluence, egy belső tudástár) → az [`mcp`](#mcp) egy példánya; a céges tudásbázis olvasására és a standard szerinti review-ra a [`knowledge-base`](#knowledge-base) egy példánya;
- egy alágenses, ítéletet igénylő ellenőrzés (elfogadási feltételek, changelog, architektúra-szabályok) → az [`agent`](#agent) egy példánya.

**Új gyári plugin csak az ale-spec repóban készül.** A termékben nincs plugin-létrehozó parancs, és az `install-plugin` más forrásból nem telepít: minden plugin gyári. Egy új plugint (például egy `gitleaks`- vagy `trivy`-szkennert) a keret fejlesztője vesz fel, az ale-spec repóban, a `/asdev-create-plugin` fejlesztői skillel: ez egy fejlesztési kört nyit plugin-szabásra — a kérdései a pluginéi (név és típus, az alap-bekötés pontja és sorrendje, mit vizsgál, mikor `PASS` / `SKIPPED` / `FAIL_FIXABLE` / `FAIL_FATAL`, a stabil `id` szabálya, a `check`, a `teardown`, a `plugin_settings` és az interjú kérdései, a futás feltételei) —, és a kör a szokásos úton megy végig (validálás, végrehajtás, kiadás). Új `mcp` vagy `agent` igényre a skill figyelmeztet: az példány, nem plugin.

**A szerződés egy új `command` pluginnak** — a fenti fejezetek összefoglalása: a mappa `prompts/plugins/<név>/` (`plugin.json`, `run.py`, `setup.json`, angolul, és a beállítás szövegei a `lang/hu/setup.json`-ban és a `lang/en/setup.json`-ban); a `run.py` az `AS_INPUT`-ból olvas, és az `out_dir`-be írja a `result.json`-t; a keretből csak az `alespec_plugin.py`-t importálja; a `check` nem ír configot és nem indít drága futást; a tétel-`id` stabil; amit a plugin létrehoz (konténer, ideiglenes projekt), azt a saját `teardown`-ja bontja le. A minta bármelyik gyári `command` plugin (a legegyszerűbb a `command`, a legteljesebb a `sonar-local`).

<a id="factory-plugins"></a>

## A gyári pluginok

| plugin | típus | mire való | alap-bekötés | alapból telepítve |
|---|---|---|---|---|
| [`sonar-local`](#sonar-local) | `command` | Sonar-elemzés a keret saját helyi konténerében | `validate_scan` (10), takarítás `after_validate` | igen, és a `01-sonar-local` példány is |
| [`sonar-remote`](#sonar-remote) | `command` | Sonar-elemzés egy meglévő szerveren (céges SonarQube, SonarCloud) | `validate_scan` (10) | nem |
| [`command`](#command) | `command` | egy parancssor a beállításból; `0` → `PASS`, más → egy javítható tétel | `validate_scan` (20) | nem |
| [`semgrep`](#semgrep) | `command` | kódszintű biztonsági elemzés konténerből, alapból az OWASP Top Ten szabálykészlettel | `validate_scan` (30) | nem |
| [`gitleaks`](#gitleaks) | `command` | titok-szkennelés konténerből: a munkafa és a ciklus commitjai; minden találat egy tétel (eltávolítás és csere) | `validate_scan` (25) | nem |
| [`trivy-fs`](#trivy-fs) | `command` | a függőségek ismert sebezhetőségei a lock-fájlokból, konténerből; a küszöb fölötti, javítható sebezhetőség egy tétel | `validate_scan` (40) | nem |
| [`zap`](#zap) | `command` | OWASP ZAP baseline (passzív) egy futó példány ellen, konténerből; a `FAIL` szintű riasztás egy tétel | `after_deploy` (10) | nem |
| [`mcp`](#mcp) | `mcp` | egy MCP-szerver egy vagy több eszközének hívása, legfeljebb `max_calls`-szor, a példány feladata szerint | nincs | igen (példány nélkül) |
| [`knowledge-base`](#knowledge-base) | `mcp` | a céges tudásbázis MCP-n át: a forrás-pontokon a tudásbázist és a ciklushoz megadott oldalakat olvassa a fázis forrásaként (`kb-sources.md`), a kérdés-ponton a brainstorm kérdéseire válaszol (`kb-answer.md`), a `validate_scan`-en a ciklus változását a céges standardokhoz méri | a kérdés-pont, az öt forrás-pont (20) és a `validate_scan` (40) | nem |
| [`agent`](#agent) | `agent` | egy csak olvasó alágens a példány feladatával | nincs | igen (példány nélkül) |
| [`webhook`](#webhook) | `command` | üzenet Slack- vagy Teams-webhookra | nincs (a 09-es `after` pontokra) | nem |
| [`jira`](#jira) | `command` | Jira-jegy olvasása (a ciklus jegyei egy epic gyerekeivel vagy a kapcsolt jegyekkel), komment, státusz-váltás — a ciklus pontjain a ciklus minden jegyén; az olvasó a brainstorm kérdéseire is válaszol | nincs | nem |
| [`confluence-docbridge`](#confluence-docbridge) | `command` | híd a repó és a Confluence között, szerepenként egy példány, közös tokennel: `design-input` — az LLD- / HLD-oldal élőben a tervező fázisok forrásaként (a repóba nem kerül másolat), és Confluence-keresés a brainstorm kérdéseire; `doc-sync` — a generált dokumentumok (ha kéred, a teszt-leltár kategória-összesítői is) a plugin saját mappáiban a projekt mappája alatt, oldalanként helyben frissítve; CI-ben soha | nincs (a szerep adja: `design-input` — a brainstorm kérdés-pontja, a tervező forrás-pontok és a `before_doc_sync`; `doc-sync` — `after_doc_sync` (50)) | nem |
| [`testmo`](#testmo) | `command` | a validálás JUnit-eredményei Testmo automation run-okként, a teszt-leltár `TI-…` tételei Testmo-tesztesetként kategóriánként, az eredmények hozzájuk kötve, a ciklus kézi teszttervének `TG-NN` csoportjai kézi tesztesetként | nincs (`results` → `after_validate`, `cases` → `after_manual_test_plan` + `after_doc_sync`) | nem |

Az alfejezetek a `plugin_settings` fontos kulcsait sorolják; a teljes lista és az alapértékek a plugin `plugin.json`-jában, a kérdések a `setup.json`-ban (a szövegük a `lang/<nyelv>/setup.json`-ban). A `check` mindegyiknél a beállítás végén fut (`./alespec plugin check <példány>`, azaz `plugin-run.py --check <példány>`).

<a id="sonar"></a>

### `sonar-local`

**Mire való.** Sonar-kódelemzés (SonarQube Community) a keret saját konténerében: projektenként egy `ale-spec.managed=local` címkés konténer, tartós nevesített kötettel, csak a `127.0.0.1:<port>` címen, token nélkül (a token nélküli elemzést a SonarQube gyári `admin:admin` fiókjával engedélyezi). A validálás indítja (ha nincs, létrehozza), és a végén leállítja — csak azt, amelyet ő indított. Ez a projekt alap-kódelemzője (`01-sonar-local`). **`podman` vagy `docker` kell.**

**Pont.** `run: validate_scan` (10), `teardown: after_validate` — a takarítás törli a ciklus Sonar-projektjét (`<kulcs>-cycle-NN`), és leállítja a konténert, ha ez a plugin indította. Ha a validálás ugyanabban a ciklusban újra fut (például a PR köre a fejlesztő gépén), az alap-scan újra lefut (néhány perc).

**`plugin_settings`:**

| kulcs | alapérték | jelentése |
|---|---|---|
| `runtime` | `auto` | `auto` (`podman`, utána `docker`) · `podman` · `docker` |
| `project_key` | üres (= a projekt mappájának neve) | az alapkulcs; ciklusonként `<project_key>-cycle-NN` lesz belőle |
| `scanner_command` | a hivatalos scanner-konténer | a scanner parancsa, helyőrzőkkel: `{sonar_url}`, `{sonar_key}`, `{scan_dir}`, `{runtime}` ([lent](#sonar-scanner)) |
| `skip_in_ci` | `true` | a CI-ben `SKIPPED` (a CI-ben jellemzően a `sonar-remote` elemez) |
| `image` | `docker.io/library/sonarqube:community` | a SonarQube-kép |
| `blocking_severities` | `BLOCKER`, `CRITICAL`, `MAJOR` | ezek a súlyosságok lesznek tételek |
| `startup_timeout`, `analysis_wait` | 300, 300 | másodperc: a szerver indulására, illetve az elemzés feldolgozására vár |

**Titok:** nincs. **Gépi állapot:** a szabad portot (9100–9399), a konténer és a kötet nevét az első futás választja, és a projekt `.alespec-env/local/<példány>.json`-jában tartja nyilván — ez a gépenkénti állapot, nem a config; a `local/` mappa elrejti magát a git elől. Portot és konténernevet ezért nem kell megadni.

**Egy kész példány:**

```json
{
  "plugin":   "sonar-local",
  "enabled":  true,
  "run":      [ { "point": "validate_scan",  "priority": 10 } ],
  "teardown": [ { "point": "after_validate", "priority": 10 } ],
  "timeout":  3600,
  "plugin_settings": { "runtime": "auto", "project_key": "shop", "skip_in_ci": true }
}
```

**Egy címke nélküli helyi Sonar** (például egy régebben kézzel indított `sonarqube` konténer) nem a `sonar-local`-é — a plugin az ilyet soha nem indítja, nem állítja le és nem törli. Ha azt akarod használni, az egy `sonar-remote` példány, tokennel.

### `sonar-remote`

**Mire való.** Sonar-kódelemzés egy **meglévő** szerveren — céges SonarQube, SonarCloud, vagy egy útvonal-előtag alatt futó szerver (például `https://k8s.example.com/sonar`). A plugin a szerveren semmit nem indít, nem állít le és nem töröl.

**Minden elemzés a megjelölt projektbe megy** (`project_key`) — a fejlesztő gépén és a CI-ben is; a köröket a Sonar *Activity* oldalán a címkéjük különbözteti meg (`sonar.buildString`: `cycle-NN/validate/round-NN`, az alap-scan `cycle-NN/base/<commit>`). Ág-elemzés nélküli szerveren (Community) ez azt jelenti: amíg egy ciklus fut, a projekt a ciklus ágát mutatja, nem a fő ágat, és két párhuzamosan elemzett ciklus felülírja egymás utolsó elemzését.

**Pont.** `run: validate_scan` (10); takarítás nincs.

**`plugin_settings`:**

| kulcs | jelentése |
|---|---|
| `scheme`, `host`, `port`, `path_prefix` | a cím: `https` (alap) vagy `http`; a hostnév — vagy bármelyik Sonar-oldal beillesztett címe: a `./alespec plugin setup` kiveszi belőle a hosztot, és kitölti a sémát, a portot, az előtagot (és a `project_key`-t a cím `id=` paraméteréből); a port csak akkor, ha nem a séma alapértéke (443 / 80); az előtag, ha a szerver útvonal alatt fut (`/sonar`) — a cím ekkor `<séma>://<host>:<port>/sonar` |
| `project_key` | a projekt kulcsa — minden elemzés ide megy (a fejlesztő gépén és a CI-ben is; a CI-ben fizetős kiadásnál PR-elemzés); a beállítás a `sonar-project.properties` `sonar.projectKey`-ét ajánlja, nélküle a projektmappa nevét |
| `organization` | csak SonarCloudnál (vagy ha a szerver kéri) |
| `token_env` | a tokent tartó változó **neve**, például `SONAR_REMOTE_TOKEN` |
| `scanner_command` | a scanner parancsa, mint a `sonar-local`-nál; a token a `SONAR_TOKEN` környezeti változóban jut a scannerhez (konténerben `-e SONAR_TOKEN`), a parancsba soha |
| `only_in_ci`, `skip_in_ci` | hol fusson: mindkettő `false` alapból (mindenhol fut) |
| `blocking_severities`, `analysis_wait` | mint a `sonar-local`-nál |

**Titok:** a token (`token_env`), a `.alespec-secrets/` egy fájljában, például `SONAR_REMOTE_TOKEN=<token>`; a CI-ben a CI-platform titka ugyanezen a néven (tartalékként a `SONAR_TOKEN` is elfogadott). Jelszó-beállítás nincs: ha a szerverhez csak felhasználónév és jelszó van, generálj tokent a Sonar felületén (*My Account → Security*).

**Egy kész példány** (a fejlesztő gépén a `01-sonar-local`, a CI-ben ez):

```json
{
  "plugin":   "sonar-remote",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 10 } ],
  "teardown": [],
  "timeout":  3600,
  "plugin_settings": {
    "scheme": "https", "host": "sonar.example.com", "port": "", "path_prefix": "",
    "project_key": "shop", "organization": "",
    "token_env": "SONAR_REMOTE_TOKEN",
    "only_in_ci": true
  }
}
```

**A váltás `sonar-local` → `sonar-remote`** egy példány cseréje: `install-plugin.sh sonar-remote` (a kód, ha még nincs) → `./alespec plugin setup sonar-remote` (cím, kulcs, a token változójának neve; a végén `check`) → a `01-sonar-local` kikapcsolása vagy törlése (`./alespec plugin disable 01-sonar-local` vagy `delete 01-sonar-local`) → ha a helyi kód már nem kell, `install-plugin.sh --uninstall sonar-local`. A példány a kód eltávolítása **előtt** menjen, különben a validálás „a kód hiányzik” hibával áll meg.

<a id="sonar-common"></a>

### A Sonar közös tudnivalói

Ez a két Sonar-pluginra egyformán érvényes.

<a id="sonar-scanner"></a>

**A scanner parancsa — mit ad a plugin, mit a projekt.** A plugin nyelvfüggetlen: a nyelvi beállításokat nem ismeri és nem ellenőrzi.

| ki adja | mit |
|---|---|
| **a plugin** | a cím és a kulcs (a `{sonar_url}` és a `{sonar_key}` helyőrző), a szervezet, a CI-ben a PR három kapcsolója, a CI-n kívül a `-Dsonar.scm.disabled=true` és a rögzített `sonar.projectVersion`; `sonar.exclusions`: a projekt saját kizárásai (a `sonar-project.properties`-ből és a scanner-parancsból), a `specs/**` (a ciklusmappák: dokumentumok, bizonyítékok, átmásolt riportok) és a git által figyelmen kívül hagyott utak (például `target/**`) — SCM nélkül a scanner nem nézi a `.gitignore`-t, és a build kimenetét is elemezné (a szerveroldali `sonar.global.exclusions` parancssorból nem hat); a Quality Gate kiértékelése |
| **a projekt** | a forrás és a tesztek helye, a fordított osztályok, a lefedettségi riport útja, a kizárások, a nyelvi verzió — a Sonar saját `sonar.*` beállításai, a `sonar-project.properties`-ben, a build-fájlban vagy a parancs `-D` kapcsolóiban |
| **a Sonar szerver** | a Quality Gate (például a lefedettség küszöbe az új kódon) és a Quality Profile |

A parancsba **ne írj címet, kulcsot vagy tokent**: a helyőrzőket a plugin a futás szerint tölti ki (a `{scan_dir}` a projekt gyökere, az alap-scannél egy tiszta klón; a `{runtime}` a `podman` vagy a `docker`). Egy beírt cím a CI-ben rossz szerverre elemezne. Nyelvenként:

**Python** — a scanner-konténerrel, a beállítások a parancsban (vagy a `sonar-project.properties`-ben):

```text
{runtime} run --rm --network=host -v "{scan_dir}:/usr/src:z" docker.io/sonarsource/sonar-scanner-cli -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url} -Dsonar.sources=src -Dsonar.tests=tests -Dsonar.python.version=3.12 -Dsonar.python.coverage.reportPaths=coverage.xml
```

(`sonar-remote`-nál a konténer a tokent `-e SONAR_TOKEN`-nel kapja.)

**Java, Maven** — a parancs `mvn sonar:sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}`, a beállítások a `pom.xml`-ben:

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

**Node.js / TypeScript** — a scanner-konténerrel, a beállítások a `sonar-project.properties`-ben:

```properties
sonar.sources=src
sonar.tests=src
sonar.test.inclusions=**/*.test.ts,**/*.spec.ts
sonar.exclusions=**/node_modules/**,dist/**
sonar.javascript.lcov.reportPaths=coverage/lcov.info
```

SELinuxos gépen a kötet `":/usr/src:z"` legyen. A `./alespec plugin setup` a parancsot a repó szerkezetéből javasolja (`pom.xml` mellett a Maven-, `build.gradle` mellett a Gradle-alakot); ez javaslat, nem gépileg ellenőrzött recept — az első validálás megmutatja, jó-e.

<a id="sonar-coverage"></a>

**A tesztek és a lefedettség.** **A Sonar nem futtat teszteket:** a kódot olvassa, és a tesztek által *már előállított* riportokat tölti be. Egy validálási kör sorrendje: gyors tesztek (ha a parancs lefedettségi riportot is ír, itt keletkezik) → a `validate_scan` pont (a scanner a forrást és a kész riportot olvassa) → nehéz tesztek (az ő lefedettségük nem kerül a Sonarba). A lefedettség ezért két helyen dől el, és a kettőnek egyeznie kell:

- **a tesztparancs írja** a riportot (a `conventions.md` tesztfuttatási táblája) — például `python3 -m pytest --cov=src --cov-report=xml:coverage.xml`, `mvn test jacoco:report`, `jest --coverage`;
- **a Sonar-beállítás olvassa** — `sonar.python.coverage.reportPaths`, `sonar.coverage.jacoco.xmlReportPaths`, `sonar.javascript.lcov.reportPaths`.

Ha a riport hiányzik vagy rossz úton áll, a Sonar `0%` lefedettséget lát, és a Quality Gate lefedettségi feltétele bukik (`qg:new_coverage` tétel). Ha a scanner kimenete szerint egyetlen riportot sem töltött be, a plugin a tételben ezt mondja ki: ez konfigurációs hiány, nem hiányzó teszt, és a teendő a riport előállítása a gyors sorban, meg az útja a projekt Sonar-beállításában; a tétel a build-fájlban látott hiányt is megnevezi (például a `verify`-hoz kötött JaCoCo `report` célt, amelyig a gyors `mvn test` nem jut el), és a javítás ellenőrzése a gyors tesztparanccsal megy, nem a `verify`-jal. **Kis változás:** 20 új sornál kevesebbre a Sonar nem alkalmazza a lefedettségi és a duplikációs feltételt — a Quality Gate ilyenkor a lefedettségtől függetlenül OK; a plugin válasza és a `sonar-report.md` ezt kimondja, hogy a zöld kaput ne olvassa senki lefedett kódnak. Mivel a nehéz tesztek lefedettsége nem jut el a Sonarig, azt a kódot, amelyet csak integrációs teszt fed le (például egy HTTP-végpontot), egy gyors teszt is fedje le (Spring Bootban például egy `@WebMvcTest`). Egy régi riport is beolvasódik; a plugin ezt észreveszi: ha a riport (a megadott útján, vagy a scanner alapértelmezett helyén) régebbi a kör indulásánál, a lefedettségi tétel és a riport megnevezi — a gyors sornak kell előállítania a scan előtt. **Már a beállításkor kiderül:** a `plugin-run.py --check <példány>` (a `./alespec plugin setup` végén fut) a build-fájlból nézi, megírja-e a gyors tesztfutás a riportot — Mavenben a JaCoCo `report` célja a `test` fázishoz kötve (a saját fázisa `verify`, a `mvn test` nem éri el), vagy a gyors sor `jacoco:report`-ot kér; Gradle-ben `finalizedBy jacocoTestReport`; build-fájl nélkül azt, hogy az első ciklusnak így kell építenie —, és azt is, ismeri-e a scanner CLI a teszt-mappákat (`sonar.tests` a `sonar-project.properties`-ben — a build-fájl `sonar.*` tulajdonságait nem olvassa; nélküle a tesztkód lefedetlen termékkódnak számít, és a lefedettség riporttal is alacsony marad), és a hiányt `⚠ coverage:` résszel nevezi meg (nem bukás); egy futás lefedettség-tétele ugyanezt a hiányt nevezi meg. **Konténerben futó scanner és abszolút utak:** a scanner a projektet `/usr/src`-ként látja; ha a riport a gép abszolút útjait tartalmazza (a `coverage.py` XML-riportja alapból ilyen), a lefedettség hiányzik. Python-projektben a megoldás a relatív út: a `.coveragerc`-ben `[run]` alatt `relative_files = True`, a `pyproject.toml`-ban `[tool.coverage.run]` alatt `relative_files = true`.

<a id="sonar-new-code"></a>

**Az „új kód”.** A plugin minden futásban **a most feltöltött elemzés** Quality Gate-jét és új kódon talált találatait olvassa (megvárja, míg a szerver feldolgozza). Hogy mi az „új kód”:

- **A fejlesztő gépén** a `sonar-remote` a megjelölt projektbe elemez, a `sonar-local` ciklusonként külön Sonar-projektbe (`<kulcs>-cycle-NN`, a saját konténerében); egy cikluson belül a körök elemzései egymásra épülnek. **A ciklus első elemzése előtt alap-scan fut** (a `sonar-remote`-nál a kör-mappa `baseline.json` jelölője mondja, hogy a ciklusnak volt-e már) a ciklus kiinduló commitjából (a fő ággal közös pont), egy önálló helyi klónban — mindkét pluginnál. Minden ilyen scan `-Dsonar.scm.disabled=true`-val és rögzített `sonar.projectVersion`-nel fut, így az „új kód” pontosan a ciklus változása, és az első kör új-kód feltételei sem üresek. Az alap-scan klónjában nincs lefedettségi riport — ott csak a kiinduló állapot kell.
- **A `sonar-local`** a ciklus projektjét az `after_validate` takarításában törli; **a `sonar-remote`** nem töröl semmit — a próba-projekteket a Sonar felületén kézzel törölheted.
- **A CI-ben PR-elemzés** fut, az állandó kulccsal, alap-scan nélkül: a viszonyítási pont a fő ág elemzése a szerveren, amelyet a projekt saját CI-jének kell előállítania. **Community szerveren** (a PR-elemzést a kiadás nem engedi) a CI is úgy elemez, mint a fejlesztő gépén: a megjelölt projektbe, alap-scannel.

**A tételek.** `FAIL_FIXABLE` minden blokkoló súlyosságú, új kódon talált találatra (`id`: `<szabály>:<fájl>:<a Sonar sor-hash-e>` — a sorszámtól független) és minden bukott Quality Gate-feltételre (`id`: `qg:<metrika>`). A riport a példány `out_dir`-jében: `sonar-report.md` (a Quality Gate, a bukott feltételek, a nyitott találatok súlyosság szerint). A javító kapja: a szabályt kikapcsolni, a sort `NOSONAR`-ral elnémítani vagy a Sonar-beállítást gyengíteni nem javítás.

<a id="sonar-ci"></a>

**A központi CI.** A CI-ben (`CI=true`) a `sonar-remote` a CI változóit olvassa, és ezek felülírják a configot: `SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` és a token (`token_env`, tartalékként `SONAR_TOKEN`). GitHubon: *Settings → Secrets and variables → Actions* — a **Variables** fülön a három változó, a **Secrets** fülön a token; mind a job `env:` blokkjába kötve. Az elemzés PR-elemzés: a plugin a PR három kapcsolóját (`sonar.pullrequest.key`, `.branch`, `.base`) az `AS_PR_ID`, `AS_HEAD_REF` és `AS_BASE_REF` értékéből fűzi a parancshoz. A projektnek az állandó kulccsal már léteznie kell a szerveren, és SonarCloudon az automatikus elemzést ki kell kapcsolni (*Administration → Analysis Method*). A hiányzó változót a CI előellenőrzése (`plugin-run.py --preflight`) a drága ágens-futás előtt jelzi. A szokásos céges beállítás: a fejlesztő gépén `01-sonar-local` (`skip_in_ci: true`), a CI-ben egy `sonar-remote` példány (`only_in_ci: true`). A részletek és a pipeline-minták: [Központosított CI — Sonar a központi CI-ben](centralized-ci.md#sonar-a-központi-ci-ben).

<a id="sonar-errors"></a>

**Jellemző hibák:**

| tünet | ok | teendő |
|---|---|---|
| `FAIL_FATAL`: nincs `podman` / `docker` (`sonar-local`) | a helyi konténerhez konténer-futtató kell | telepíts egyet, vagy válts `sonar-remote`-ra ([fent](#sonar-remote)) |
| `FAIL_FATAL`: a szerver nem indult el időben (`sonar-local`) | az első indulás (a kép letöltése, a szerver indulása) lassú, vagy kevés a memória | futtasd újra; tartósan lassú gépen emeld a `startup_timeout`-ot (`./alespec plugin update 01-sonar-local`) |
| `FAIL_FATAL`: a szerver nem érhető el, vagy `401` (`sonar-remote`) | rossz cím, a szerver nem fut, a token hiányzik vagy nincs joga | a cím próbája: `curl <séma>://<host>:<port><előtag>/api/system/status` → `UP`; a token a `.alespec-secrets/`-ben a `token_env` nevén |
| `404` az API-ra, pedig a böngészőben a Sonar a `…/sonar` címen él | a szerver útvonal-előtag alatt fut, a `path_prefix` üres (a beállítás a hostból magától megtalálja — kivéve, ha a próba ki van kapcsolva, vagy a szerver akkor nem volt elérhető) — a `check` ilyenkor a host szokásos előtagjait (`/sonar`, `/sonarqube`) is kipróbálja, és megnevezi, ahol a Sonar válaszol | `path_prefix: "/sonar"` (`./alespec plugin update <példány>`; a hostba és a portba ne írj előtagot) |
| `FAIL_FATAL`: a scanner nem nulla kóddal tért vissza | a scanner-parancs vagy a projekt-oldali beállítás hibás (Java-nál gyakran a `sonar.java.binaries`) | a példány `out_dir`-jében a scanner naplója; a parancs javítása: `./alespec plugin update <példány>` |
| `qg:new_coverage` tétel, pedig vannak tesztek | a Sonar nem látja a lefedettséget: a tesztparancs nem ír riportot, más úton írja, vagy abszolút utakkal | lásd [fent](#sonar-coverage) |
| A CI-ben `404` a projektre | PR-elemzésnél a projektnek az állandó kulccsal léteznie kell; egy privát projekt jogosulatlan kérésre is `404`-et ad | a `SONAR_PROJECT_KEY`, a `SONAR_ORGANIZATION` és a token joga |
| `SKIPPED`: „only in CI” / „skipped in CI” | a példány `only_in_ci` / `skip_in_ci` beállítása szerint nem ezen a helyen fut | ez szándékos; ha mégis itt kell, `./alespec plugin update <példány>` |
| A takarítás figyelmeztet: a ciklus kulcsa nem törölhető (`sonar-local`) | a konténer admin jelszavát átírták | ha a konténer tartalma nem kell, töröld a kötetével együtt (a plugin újra létrehozza), vagy vedd fel `sonar-remote`-ként, tokennel |

### `command`

**Mire való.** Az általános plugin. Egy parancssort futtat a beállításából, a projekt gyökerében, a rendszer shelljével (a csövek és a `&&` működnek). Kilépő kód `0` → `PASS`; más → `FAIL_FIXABLE` egy tétellel, a teljes kimenet a `command-output.log` riportban. Ide való a lint, a típus-ellenőrzés, az `npm audit`, a projekt saját scriptje — és egy e-mail-értesítés (`msmtp`, `sendmail`). Egy példány = egy parancs: a linthez és a típus-ellenőrzéshez két példány kell.

**Pont.** Alapból `validate_scan` (20); bármelyik pontra köthető. **Az `implement` fázis gyors ellenőrzései** (lint, típus-ellenőrzés, gyors titok-szkenner) `command` példányok az `implement_check` ponton — a `06` a tesztjei után futtatja őket, és a bukást maga javítja; egy e-mail a 09-es `after` pontokra köthető. A parancsban két helyőrző: `{out_dir}` (a példány kimeneti mappája, a projekt gyökeréhez képest — oda írhat riportot) és `{cycle}` (a ciklus azonosítója, `cycle-NN`; a `small-change`-ben üres).

**`plugin_settings`:** `cmd` (kötelező — a parancs nem módosíthat fájlt, `--fix`-szerű kapcsoló nem való bele: a javító hurok a tételeken dolgozik), `teardown_cmd` (választható: a takarítás parancsa, ha a példány takarításra is be van kötve), `cwd` (választható: a munkakönyvtár a projekt gyökeréhez képest — például `frontend`; üres = a gyökér; a `{out_dir}` ilyenkor abszolút út; egy `planned — <parancs>` `cmd` a még meg nem épített build: a `check` zöld, a futás `FAIL_FATAL`), `skip_in_ci` / `only_in_ci` (mindkettő `false` alapból, a kettő együtt nem lehet `true`).

**Titok:** a parancs örökli a környezetet; ha tokent kér, az a `.alespec-secrets/`-be kerül a javasolt néven (például `LINT_TOKEN`), és a parancs a változóra hivatkozik. A configba érték soha.

**Egy kész példány:**

```json
{
  "plugin":   "command",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 20 } ],
  "teardown": [],
  "plugin_settings": { "cmd": "npm run lint", "skip_in_ci": false, "only_in_ci": false }
}
```

A tétel `id`-je `cmd:<példány>:<a parancssor sha1-ének 8 jele>`: a példánytól és a parancstól függ, a kimenettől nem, így ugyanaz a bukó parancs minden körben ugyanazt kapja.

**Jellemző hibák:**

| tünet | ok | teendő |
|---|---|---|
| `FAIL_FATAL`: nincs `cmd` | a példány beállítása hiányos | `./alespec plugin update <példány>` |
| a `check` `FAIL_FATAL`: a program nem található | a parancs első szava nincs a `PATH`-on, és nem egy út a projektben | telepítsd az eszközt, vagy írd át a parancsot |
| `FAIL_FATAL`: időtúllépés | a parancs a `timeout`-nál (alap 1800 s) tovább fut | a config `timeout` mezőjének emelése, vagy egy gyorsabb parancs |
| a javító hurok ugyanazon a tételen megáll | a parancs a javítás után is bukik | a `command-output.log` a példány `out_dir`-jében; ha a hiba nem a kódban van (környezet, hálózat), ez nem kód-hiba |

### `semgrep`

**Mire való.** Kódszintű biztonsági elemzés a [Semgrep](https://semgrep.dev)-pel, konténerből (`podman`, utána `docker`), alapból az **OWASP Top Ten** szabálykészlettel (`p/owasp-top-ten`). A SARIF-kimenetből a küszöb fölötti találatok tételek lesznek; a küszöb alattiak csak a riportban állnak. (Az OWASP Top 10 egy lista, nem eszköz: kódszinten a Semgrep méri.)

**Pont.** `validate_scan` (30).

**`plugin_settings`:** `runtime` (`auto` · `podman` · `docker`), `image` (alap `docker.io/semgrep/semgrep`; tükörhöz vagy rögzített verzióhoz), `config` (egy vagy több szabálykészlet vagy helyi szabályfájl — érdemes mellé egy nyelvi csomag, például `p/python`, `p/javascript`, `p/java`), `threshold` (`critical` · `high` · `medium` · `low` · `info`, alap `high` — alacsonyabb küszöb több javítási kört jelent), `exclude` (kihagyott utak: generált kód, beemelt könyvtárak — forráskódot kizárni a zöldért nem szabad), `command` (választható: a konténer helyett egy saját parancs, amely az `AS_SEMGREP_SARIF` útra írja a SARIF-ot; a szabálykészlet az `AS_SEMGREP_CONFIG`-ban).

**Titok:** nincs.

**Egy kész példány:**

```json
{
  "plugin":   "semgrep",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 30 } ],
  "teardown": [],
  "timeout":  1800,
  "plugin_settings": {
    "runtime": "auto", "config": ["p/owasp-top-ten", "p/javascript"],
    "threshold": "high", "exclude": ["dist/", "vendor/"]
  }
}
```

A tétel `id`-je `semgrep:<szabály>:<út>:<ujjlenyomat>` (a SARIF ujjlenyomatából, a sorszámtól függetlenül; ennek híján a sorral).

**Jellemző hibák:**

| tünet | ok | teendő |
|---|---|---|
| `FAIL_FATAL`: nincs `podman` / `docker` | a konténerhez futtató kell — a CI futtatóján is | telepíts egyet, vagy adj meg egy helyi `semgrep`-et a `command` kulcsban |
| `FAIL_FATAL`: nincs olvasható SARIF | a kép nem tölthető le (hálózat, tükör), vagy a saját parancs nem írt SARIF-ot | a riportban a futás naplója; az `image` vagy a `command` javítása |
| túl sok tétel, sok javítási kör | a küszöb alacsony, vagy generált kód is elemződik | a `threshold` emelése vagy az `exclude` bővítése — indokolt esetben, nem a zöldért |

### `gitleaks`

**Mire való.** Titok-szkennelés (token, kulcs, jelszó a kódban) a [Gitleaks](https://github.com/gitleaks/gitleaks)-szel, konténerből (`podman`, utána `docker`): a **munkafa** (csak a git által követett vagy követhető fájlok — a gitignore-olt `.alespec-secrets/` a titok helye, nem találat) és a **ciklus commitjai** (a ciklus alap-commitjától a fejéig). Minden találat egy javítható tétel: a teendő a titok **eltávolítása és cseréje** — egy commitba került titok a történetben marad, ezért kompromittált.

**Pont.** `validate_scan` (25).

**`plugin_settings`:** `runtime` (`auto` · `podman` · `docker`), `image` (alap `docker.io/zricethezav/gitleaks`), `config` (választható: egy `.gitleaks.toml` útja a projektben — saját szabályok, egy indokolt kivétel-lista ismert tesztértékekre), `scan_commits` (alap `true`; `false`-nál csak a munkafa), `command` (választható: a konténer helyett egy saját parancs, amely az `AS_GITLEAKS_REPORT` útra írja a Gitleaks JSON-riportját; a mód az `AS_GITLEAKS_MODE`-ban — `dir` / `git` —, a commit-tartomány az `AS_GITLEAKS_LOG_OPTS`-ban).

**Titok:** nincs.

**Egy kész példány:**

```json
{
  "plugin":   "gitleaks",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 25 } ],
  "teardown": [],
  "plugin_settings": { "runtime": "auto", "scan_commits": true }
}
```

A tétel `id`-je `gitleaks:<szabály>:<fájl>:<ujjlenyomat>` — az ujjlenyomat magának a titoknak a hash-e (a titok nem), így a sortól és a committól független: ugyanaz a titok a munkafában és egy commitban egy tétel. **A titok értéke sem a válaszba, sem a kimeneti mappába nem kerül:** a Gitleaks nyers riportja egy ideiglenes, a projekten kívüli mappába megy, és csak a titok nélküli másolata marad.

**Jellemző hibák:**

| tünet | ok | teendő |
|---|---|---|
| `FAIL_FATAL`: nincs `podman` / `docker` | a konténerhez futtató kell — a CI futtatóján is | telepíts egyet, vagy adj meg egy helyi `gitleaks`-et a `command` kulcsban |
| a tétel a titok törlése után is megmarad | a titok a ciklus egy commitjában áll, a történetben | a titok cseréje (az új érték a `.alespec-secrets/`-be), és a ciklus ágának átírása a beolvasztás előtt; ez emberi döntés |
| hamis találat egy tesztértékre | egy szándékos, nem titkos minta | egy `.gitleaks.toml` kivétel-lista, indokkal (`config`) — valódi titokra soha |

### `trivy-fs`

**Mire való.** A függőségek ismert sebezhetőségei a [Trivy](https://trivy.dev)-vel (`trivy fs`, csak sebezhetőség), konténerből (`podman`, utána `docker`), a projekt lock-fájljaiból (`package-lock.json`, `poetry.lock`, `go.sum`, `pom.xml`, `Cargo.lock` …). A küszöb fölötti — alapból csak a már javított verzióval bíró — sebezhetőség egy javítható tétel: a javítás a csomag frissítése.

**Pont.** `validate_scan` (40).

**`plugin_settings`:** `runtime` (`auto` · `podman` · `docker`), `image` (alap `docker.io/aquasec/trivy`), `threshold` (`critical` · `high` · `medium` · `low` · `unknown`, alap `high`), `ignore_unfixed` (alap `true`: a javított verzió nélküli sebezhetőség csak a riportban; `false`-nál az is tétel, akkor ember dönt róla), `skip_dirs` (kihagyott mappák: beemelt vagy generált fák — a projekt saját lock-fájlját kihagyni a zöldért nem szabad), `cache_volume` (a sebezhetőségi adatbázis konténer-kötete, alap `alespec-trivy-cache`; üresen minden futás újra letölti), `command` (választható: a konténer helyett egy saját parancs, amely az `AS_TRIVY_REPORT` útra írja a Trivy JSON-riportját).

**Titok:** nincs. A Trivy az első futáskor a hálózatról tölti le az adatbázisát.

**Egy kész példány:**

```json
{
  "plugin":   "trivy-fs",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 40 } ],
  "teardown": [],
  "plugin_settings": { "threshold": "high", "ignore_unfixed": true, "skip_dirs": ["examples/"] }
}
```

A tétel `id`-je `trivy:<CVE>:<csomag>:<lock-fájl>` — a telepített verziótól független, így a tétel addig ugyanaz, amíg a frissítés el nem tünteti.

**Jellemző hibák:**

| tünet | ok | teendő |
|---|---|---|
| `FAIL_FATAL`: nincs olvasható riport | a kép vagy az adatbázis nem tölthető le (hálózat, tükör) | a riportban a futás naplója; az `image` tükörre, vagy egy helyi `trivy` a `command` kulcsban |
| a tétel a frissítés után is megmarad | a lock-fájl nem változott (csak a manifeszt) | a csomagkezelővel frissíts, hogy a lock-fájl is változzon |
| egy javítás nélküli kritikus sebezhetőség | `ignore_unfixed: true` mellett csak a riportban áll | ember dönt: másik csomag, kerülő megoldás, vagy kockázat-elfogadás |

### `zap`

**Mire való.** Az [OWASP ZAP](https://www.zaproxy.org) **baseline** vizsgálata — passzív: bejárás és passzív szabályok, támadás nélkül — konténerből (`podman`, utána `docker`), egy **futó** példány ellen. A `FAIL` szintű riasztás egy tétel: egy hiányzó biztonsági fejléc, egy nem biztonságos süti, egy információ-szivárgás.

**Pont.** `after_deploy` (10) — a `merge-deploy-test` telepítése után, a zöld health-check után, a dev-teszt előtt, **telepítésenként** (`attempt-NN/`), és a zöld javító hurok után még egyszer, a javított példány ellen. Ezen a ponton minden `FAIL_*` megállás: ember dönt.

**`plugin_settings`:** `target_url` (**kötelező**: a futó példány címe — a `./alespec plugin setup` a `conventions.md` deploy-szakaszának címét ajánlja; üresen a `check` `FAIL_FATAL`), `fail_risk` (`high` · `medium` · `low` · `informational` · `none`, alap `high`: ennél nem kisebb kockázatú riasztás `FAIL` szintű szabályfájl nélkül is; `none` = csak a szabályfájl dönt), `rules_file` (választható: egy ZAP baseline szabályfájl a projektben, `<szabály-azonosító> TAB <IGNORE|WARN|FAIL>` sorokkal — a `zap-baseline.py -g` készít egyet; a `FAIL` szabálya tétel, az `IGNORE`-é soha), `spider_minutes` (alap 1), `network` (alap `host`, hogy a `localhost`-on futó cél elérhető legyen; üresen a futtató alap-hálózata), `runtime`, `image` (alap `ghcr.io/zaproxy/zaproxy:stable`), `command` (választható: a konténer helyett egy saját parancs, amely az `AS_ZAP_REPORT` útra írja a ZAP JSON-riportját; a cél az `AS_ZAP_TARGET`-ben).

**Titok:** nincs.

**Egy kész példány:**

```json
{
  "plugin":   "zap",
  "enabled":  true,
  "run":      [ { "point": "after_deploy", "priority": 10 } ],
  "teardown": [],
  "plugin_settings": { "target_url": "https://dev.example.com", "fail_risk": "high", "network": "" }
}
```

A tétel `id`-je `zap:<szabály-azonosító>` (a ZAP szabálya); a tétel szövege az első érintett URL-eket sorolja.

**Jellemző hibák:**

| tünet | ok | teendő |
|---|---|---|
| `FAIL_FATAL`: nincs `target_url` | a példány nincs beállítva | `./alespec plugin update <példány>` — a futó példány címe |
| `FAIL_FATAL`: nincs olvasható riport | a cél a konténerből nem érhető el, vagy a kép nem tölthető le | a `network` (helyi célnál `host`), a cím, a tükör |
| túl sok tétel | az alacsony `fail_risk` | a `fail_risk` emelése, vagy egy szabályfájl indokolt `WARN` / `IGNORE` soraival — nem a zöldért |

### `mcp`

**Mire való.** Az általános MCP-plugin. A munkamenet modellje egy MCP-szerver egy vagy több eszközét hívja (például egy keresést és egy oldal-lekérést), egy futásban legfeljebb `max_calls`-szor, a példány feladata (`instructions.md`) szerint rakja össze az argumentumokat, és a válaszokat a szerződés szerinti válaszra fordítja. Egy MCP-hívás csak beállításban különbözik a másiktól (melyik szerver, melyik eszközök, hogyan kell érteni a választ), ezért nem kell rá új plugin; a gyári `mcp` alapból települ, példány nélkül. A céges tudásbázis olvasására és a standard szerinti review-ra nem az `mcp`, hanem a beépített feladatú [`knowledge-base`](#knowledge-base) való. **Csak ott fut, ahol modell fut:** a CI-ben (`--no-model`) `SKIPPED`. Az eredmény nem determinisztikus — ez az `mcp` és az `agent` természete.

**Pont.** Nincs alap-bekötés; jellemzően `validate_scan` (a talált problémák a javító hurokba mennek), egy dokumentum- vagy szabály-forrásnál (például egy Confluence-tér) egy forrás-pont: `cycle_open_sources` (a ciklus bemenete: a megadott oldalak, a roadmap-blokk forrása), `spec_sources` (üzleti követelmények), `plan_code_sources` (tervezési szabályok), `plan_test_sources` (tesztírási szabályok), `implement_sources` (kódolási és kommentezési szabályok) — egy Confluence-tudásbázisra viszont a [`knowledge-base`](#knowledge-base) plugin való, saját alap-bekötéssel.

**`plugin_settings`:** `server` (a szerver neve a platform beállításában), `tools` (a hívható eszközök listája, például egy keresés és egy oldal-lekérés), `tool` (egyetlen eszköz rövid alakja; ha mindkettő meg van adva, a `tools` érvényes), `max_calls` (egy futásban legfeljebb ennyi hívás, az újrapróbálás is hívásnak számít; alap 10), `check_tool` (választható: egy olcsó eszköz, amely igazolja, hogy a szerver működik), `instructions` (a feladat-fájl neve, alap `instructions.md`), `skip_in_ci` (alap `false`; `true` mellett CI-futásban modellhívás nélkül `SKIPPED` — [A pontok a központi CI-ben](#ci-after-merge)), és a példány saját értékei (egy notebook címe, egy fókusz), amelyekre az `instructions.md` név szerint hivatkozik.

**A futás.** A modell minden nyers választ riportként ment, a hívások sorrendjében számozva: `mcp-reply-1.md`, `mcp-reply-2.md`, … (`.json`, ha a válasz JSON), és mindet felsorolja a `reports`-ban. A `max_calls` elérése nem hiba: a modell abból dolgozik, amit addig elolvasott, és egy `warnings` sorban jelzi, hogy elérte a korlátot, és mi maradt olvasatlan. **A beállításokat a modell ellenőrzi, nem a futtató:** üres `server`, se `tool`, se `tools`, érvénytelen `max_calls` (nem pozitív egész szám), vagy egy felsorolt eszköz, amely a munkamenetben nem látható → `FAIL_FATAL`. A `check` a `tools` minden elemén megnézi, hogy látható-e. A `tools` és a `max_calls` az `mcp` 1.1.0-s verziójától van; a meglévő, egy `tool`-os példány ugyanúgy fut, mint eddig.

**Titok:** nincs — a belépés a szerveré. Az MCP-hez token nem kell: a fejlesztő egyszer, a saját fiókjával belép (OAuth) az MCP-szerveren, és a `.alespec-secrets/`-be semmi nem kerül. Az MCP-szervert te veszed fel a platform beállításában (Claude Code-on a projekt `.mcp.json`-jában vagy a felhasználói beállításokban; a többi platformon: [Ágens-specifikus integráció](platform-integration.md#mcp-servers)); a plugin nem indítja. **A plugin a beállításban, a szerver neve után rögtön ellenőrzi** (a `prereq.py`-ja; az eszközök kérdése előtt; a `knowledge-base`-nél az alapértelmezett név `atlassian`), a beállításhoz kiválasztott ágensen, az ágens saját parancssorával: `claude mcp list` (felvéve, bejelentkezve vagy *needs authentication*), `codex mcp list` (a bejelentkezés állapota), `copilot mcp list` (csak a felvétel — a Copilot ott nem mutatja a bejelentkezést; kérésre — `t` — egy Copilot-hívás kipróbálja a szerver egy eszközének meghívásával, kb. 10–30 mp; a többi a parancssorból nem ellenőrizhető). Ha valami hiányzik, kiírja a lépéseket (a szerver felvétele — az Atlassiannél a `https://mcp.atlassian.com/v1/mcp` címmel —, és a bejelentkezés), amelyeket egy másik terminálban, a projekt gyökerében kell elvégezni, és vár: az Enter újra ellenőriz, az `s` kihagyja későbbre — a felvételt és a bejelentkezést is (a példány elkészül, akkor működik, ha ezek megvannak; a záró sorok emlékeztetnek rá a `./alespec plugin check <példány>` paranccsal), a `q` kilép. Csak terminálon: a nem interaktív beállítás (`--yes`, a modellé) nem ellenőriz. Hogy a szerver a munkamenetben működik-e, a példány `check`-je mondja meg (a `check_tool` hívásával, ha van). Mivel a belépés személyes, és a CI-ben nincs meg, az ilyen példány `skip_in_ci: true`-val álljon (a `knowledge-base`-nél ez az alapérték).

**A céges tudásbázisra a `knowledge-base`.** Az `mcp` kész feladat-fájlt nem hoz: a feladatot a példány `instructions.md`-je írja le, amelyet a `./alespec plugin setup` a fejlesztő mondataiból (a `file:instructions` kérdés) a modellel ír — tartalékként a `setup.json` sablonjából, a mondatokkal. A céges tudásbázis és a ciklushoz megadott oldalak olvasására, valamint a céges standard szerinti review-ra az interjú a gyári [`knowledge-base`](#knowledge-base) plugint ajánlja: annak a feladata a kódjában van, maga tudja, hova kell kötni, és a kerettel együtt frissül. Az eszközök neve MCP-szerverenként más: a beállításkor a szerver eszközeit listázd, és azokat írd be.

**Példa — `05-notebooklm-review`:** a csapat architektúra- és biztonsági irányelvei egy NotebookLM-notebookban állnak; a példány megkérdezi, sérti-e a ciklus változása valamelyiket.

```json
{
  "plugin":   "mcp",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 30 } ],
  "teardown": [],
  "plugin_settings": {
    "server": "notebooklm", "tool": "ask_question", "check_tool": "get_health",
    "instructions": "instructions.md",
    "notebook_url": "https://notebooklm.google.com/notebook/<azonosító>",
    "focus": "architecture and security guidelines"
  }
}
```

A `.alespec-plugins/instance/05-notebooklm-review/instructions.md` (angolul; a `./alespec plugin setup` a modellel írja a fejlesztő mondataiból — tartalékként a `setup.json` sablonjából, a *Task* részbe a mondatokat téve):

```markdown
# 05-notebooklm-review — MCP task

## Task
Ask the team's NotebookLM notebook whether the cycle's change breaks one of our
architecture or security guidelines.

## Arguments
Call `ask_question` on `notebooklm` with:
- `notebook_url`: the `notebook_url` setting;
- `question`: "Does this change violate any of our <focus>? Answer NONE or list each
  violated guideline by its title." followed by a summary of
  `git diff <base_commit>..<head_commit>`.

## Reading the reply
- PASS when: the reply is NONE.
- FAIL_FIXABLE when: the reply names violated guidelines; one item per guideline.
- FAIL_FATAL when: the tool errors, the reply cannot be read, or login is missing.

## Stable item id
`nblm-` + a lowercase slug of the violated guideline's title.

## In CI
SKIPPED in CI (the message says why).

## Report
Save every raw reply as `mcp-reply-<n>.md` in the out_dir and list them all in `reports`.
```

**Jellemző hibák:**

| tünet | ok | teendő |
|---|---|---|
| `FAIL_FATAL`: „MCP server `<server>` is not available in this session” | a szerver nincs felvéve a platform beállításában, vagy a munkamenet a felvétel előtt indult | vedd fel (például a `.mcp.json`-ba), indítsd újra a munkamenetet, majd `./alespec plugin update <példány>` |
| `FAIL_FATAL`: „the instance has no MCP server / tool configured” | a `server` üres, vagy se `tool`, se `tools` nincs megadva | `./alespec plugin update <példány>` |
| `FAIL_FATAL`: „max_calls must be a positive whole number” | a `max_calls` nem pozitív egész szám | `./alespec plugin update <példány>` |
| `FAIL_FATAL`: „MCP tool `<tool>` is not available on `<server>`” | egy felsorolt eszköz nincs a szerver látható eszközei közt (elírás, vagy a szerver másképp nevezi) | `./alespec plugin update <példány>`, az eszköz nevét a szerver eszköz-listájából |
| `FAIL_FATAL`: belépési hiba a szerver üzenetével | a szerver hitelesítése lejárt | lépj be újra a saját fiókoddal az MCP-szerveren (OAuth; a keret nem tárol hozzá titkot) |
| `⚠ <példány>:` sor: a `max_calls` korlát elérve | a feladat több hívást kért, mint a korlát | ha a kimaradt rész kell, emeld a `max_calls`-t (`./alespec plugin update <példány>`) |
| `SKIPPED`: „no model in this context” | a pont modell nélkül fut (az `after_merge` a központi CI-ben) | szándékos; értesítésre ott `command` / `webhook` példány való |
| ugyanaz a probléma körről körre más tételként jön vissza | az `instructions.md` stabil-`id` szabálya a válasz sorrendjétől vagy szövegétől függ | az `id` a változatlan részből (például az irányelv címéből) készüljön |

<a id="knowledge-base"></a>

### `knowledge-base`

**Mire való.** A céges tudásbázis egy MCP-szerveren át (például az Atlassian, a Notion vagy a SharePoint MCP-szerverén): a forrás-pontokon a tudásbázist és a ciklushoz megadott oldalakat olvassa a fázis forrásaként, a kérdés-ponton a tudásbázisból válaszol az `/as-brainstorm` kérdéseire, a `validate_scan`-en a ciklus változását a céges standardokhoz méri. A típusa `mcp`, de a feladata nem egy példány `instructions.md`-jében, hanem a plugin saját szabályában (`mcp.md`) áll, pontonként: feladat-fájl nem kell, és a feladat a kerettel együtt frissül (egy példányba másolt feladat nem frissülne). Mint minden `mcp` típusú plugin, **csak ott fut, ahol modell fut**, és az eredménye nem determinisztikus.

**Honnan olvas.** A tudásbázis címe a `conventions.md` `**Céges tudásbázis:**` sora (angol projektben `**Company knowledge base:**`; a sor nélkül a példány saját értéke, [A pluginok saját sorai](#own-lines)): a tudásbázis URL-je a példány MCP-szerverén — Confluence-tér vagy -oldal, Notion-oldal, SharePoint-webhely, wiki ([conventions.md](conventions.md)); ha a sor hiányzik, vagy `nincs` áll benne, nincs tudásbázis. A ciklushoz megadott oldalak a ciklus `cycle-sources.md` fájljának *Megadott oldalak* táblájában állnak ([Ciklus-artefaktumok](cycle-artifacts.md)). A cím a példány válasza, a `to-conventions.json`-ja őrzi ([A pluginok saját sorai](#own-lines)): ha a tér költözik, a `./alespec plugin update <példány> --set conventions:knowledge_base=<URL>` egyszerre írja át a példányt és a sort. Két hely kérdezi: a plugin saját beállítása (*A tudásbázis gyökere*), és a `/as-project-setup references` — ha a sor üres, de van `knowledge-base` példány, a példány Confluence-terének gyökerét ajánlja (a `standard_pages` alapján), és kimondja, hogy ide URL kell, nem az, hogy a plugin maradjon.

**Pont.** Az alap-bekötés (a `plugin.json` `defaults.run`-ja) a brainstorm kérdés-pontja, az öt forrás-pont és a `validate_scan` — a plugin tudja, hova kell kötni. A `./alespec plugin setup` ezt ajánlja, és a fejlesztő elhagyhatja azokat a pontokat, amelyekhez a tudásbázisban nincs anyag.

| pont | mit olvas vagy mér |
|---|---|
| `brainstorm_sources` (20) | a kérdésben megnevezett oldalakat, különben a tudásbázist keresi a kérdés szavaival — rövid válasz az oldalaival (`kb-answer.md`) az `/as-brainstorm`-nak |
| `cycle_open_sources` (20) | a megadott oldalak közül a `01` fázisúakat és a tudásbázist — a roadmap-blokk forrása |
| `spec_sources` (20) | minden megadott oldalt, és a tudásbázis üzleti szabályait és szakkifejezéseit |
| `plan_code_sources` (20) | a tudásbázis tervezési és architektúra-szabályait |
| `plan_test_sources` (20) | a tudásbázis tesztírási szabályait |
| `implement_sources` (20) | a tudásbázis kódolási és kommentezési standardjait |
| `validate_scan` (40) | a ciklus változását (`git diff <base_commit>..<head_commit>`) a céges standardokhoz méri |

**A forrás-pontokon** a riport a `kb-sources.md`: oldalanként a cím, az URL, a származás (`given page` / `knowledge base`) és az, amit az oldal a ciklusra és a pont témájára kimond, az oldal saját szavaival. A fázis ezt olvassa forrásként, és a dokumentum Források mezője megnevezi; a nyers válaszok `mcp-reply-<n>.md` néven mellette állnak (a hosszú rövidítve, a kihagyások jelölve). A tudásbázisból pontonként legfeljebb 5 oldalt olvas. `PASS`, ha legalább egy oldalt elolvasott; `SKIPPED`, ha a ponthoz se tudásbázis, se megadott oldal nincs, vagy a keresés nem talált semmit (a `message` megmondja, mire keresett); egy olvashatatlan oldal csak egy `warnings` sor. Ha a forrás nem érhető el, a forrás-pont szokásos kérdése jön (újrapróbálás · folytatás forrás nélkül · megállás).

**A kérdés-ponton** (`brainstorm_sources`) a riport a `kb-answer.md`: elöl rövid válasz a kérdésre, csak abból, amit az oldalak kimondanak, minden állítás az oldalával; utána oldalanként a cím, az URL és az, amit az oldal a kérdésről kimond. Legfeljebb 5 oldal; kimondja, ha az oldalak nem válaszolnak a kérdésre. Ott minden hiba csak figyelmeztetés: a brainstorm a tudásbázis nélkül megy tovább ([A kérdés-pont](#question-point)).

**A review (`validate_scan`).** A standardok a `standard_pages` oldalai; ha a lista üres, a plugin a tudásbázisban keresi a kódolási és kommentezési standardokat (legfeljebb 5 oldalt, és ami egy standard részeként hivatkozik, legfeljebb még 3-at). Csak a változott sorokat és az általuk érintett kódot ítéli meg. Szabályonként és fájlonként egy `FAIL_FIXABLE` tétel: a szabály az oldal szavaival és címével, a fájl és a teendő. Az `id` stabil, `kb-` kezdetű (`kb-<a szabály slugja>-<a fájl útvonala>`), így a javító hurok körről körre ugyanannak a tételnek látja. Se tudásbázis, se `standard_pages` → `SKIPPED`. Ha a standardok nem olvashatók (eszközhiba, belépés, hozzáférés), `FAIL_FATAL`; ezért a `./alespec plugin setup` a review-hoz az **`on_fatal: ask`** keret-mezőt ajánlja: egy lejárt belépés nem állítja meg a validálást, hanem a fejlesztő dönt (újrapróbálás · folytatás e review nélkül · megállás).

**`plugin_settings`:** `server` (az MCP-szerver neve a platform beállításában, Atlassiannál jellemzően `atlassian`), `tools` (a hívható eszközök: jellemzően egy keresés, például CQL-keresés a Confluence-ben, és egy oldal-lekérés), `max_calls` (egy futásban legfeljebb ennyi hívás, az újrapróbálás is hívásnak számít; alap 10), `check_tool` (választható: egy olcsó eszköz, amely igazolja, hogy a belépés működik), `standard_pages` (választható: a kódolási és kommentezési standardok oldalainak URL-jei a review-hoz; megadva a review stabilabb), `instructions` (alap `instructions.md`; a fájl választható, és csak a projekt fókuszát adja — keresőszavak, előnyben részesített terek vagy oldalak, kiemelt standardok —, a plugin határait nem tágíthatja), `skip_in_ci` (alap `true`).

**Titok:** nincs. Mint az `mcp`-nél, a fejlesztő egyszer, a saját fiókjával belép az MCP-szerveren (OAuth), és a `.alespec-secrets/`-be semmi nem kerül. A szervert te veszed fel a platform beállításában (Claude Code-on a projekt `.mcp.json`-jában; a többi platformon: [Ágens-specifikus integráció](platform-integration.md#mcp-servers)), és utána új munkamenetet indítasz; a plugin nem indítja a szervert. A belépés személyes, a CI-ben nincs meg: ezért alapból `skip_in_ci: true`, és a review a helyi validálásban fut.

**A `check`.** A futtató `--check`-je csak kiírja, hogy a modell végzi. A modell a plugin szabálya szerint nézi a beállítást (`server`, legalább egy eszköz, érvényes `max_calls`) és a `conventions.md` sorát — ha hiányzik, az csak egy `⚠` sor: a forrás-pontok ekkor csak a megadott oldalakat olvassák, a review-hoz `standard_pages` kell —, meghívja a `check_tool`-t, ha van, és megnézi, hogy a `tools` minden eleme látható-e a munkamenetben. A configot nem módosítja.

**Telepítés:** nem része az alap-telepítésnek: `./install-plugin.sh knowledge-base --path <projekt>`, utána a projektben `./alespec plugin setup knowledge-base`. A teljes Atlassian-bekötés: [Recept: Atlassian-bekötés](#atlassian-setup).

**Egy kész példány:**

```json
{
  "plugin":   "knowledge-base",
  "enabled":  true,
  "on_fatal": "ask",
  "run":      [ { "point": "brainstorm_sources", "priority": 20 },
                { "point": "cycle_open_sources", "priority": 20 },
                { "point": "spec_sources", "priority": 20 },
                { "point": "plan_code_sources", "priority": 20 },
                { "point": "plan_test_sources", "priority": 20 },
                { "point": "implement_sources", "priority": 20 },
                { "point": "validate_scan", "priority": 40 } ],
  "teardown": [],
  "plugin_settings": {
    "server": "atlassian",
    "tools": ["searchConfluence", "getConfluenceContent"],
    "max_calls": 10,
    "check_tool": "",
    "standard_pages": ["https://<site>.atlassian.net/wiki/spaces/<KULCS>/pages/<id>"],
    "instructions": "instructions.md",
    "skip_in_ci": true
  }
}
```

**Jellemző hibák:**

| tünet | ok | teendő |
|---|---|---|
| `FAIL_FATAL`: „MCP server `<server>` is not available in this session” | a szerver nincs felvéve a platform beállításában, vagy a munkamenet a felvétel előtt indult | vedd fel (például a `.mcp.json`-ba), indítsd újra a munkamenetet, lépj be, majd `./alespec plugin update <példány>` |
| `FAIL_FATAL`: „the instance has no MCP server / tool configured” | a `server` üres, vagy a `tools` lista üres | `./alespec plugin update <példány>` |
| `FAIL_FATAL`: „MCP tool `<tool>` is not available on `<server>`” | egy felsorolt eszköz nincs a szerver látható eszközei közt (például egy régi, Atlassian `/v1/`-es eszköznév: `searchConfluenceUsingCql`, `getConfluencePage`) | `./alespec plugin update <példány>`, az eszköz nevét a szerver eszköz-listájából |
| `FAIL_FATAL`: belépési hiba a szerver üzenetével | a szerver hitelesítése lejárt | lépj be újra a saját fiókoddal az MCP-szerveren, majd a fázis kérdésére az újrapróbálást válaszd |
| `SKIPPED`: „no company standard to review against” | a `conventions.md`-ben nincs tudásbázis-sor, és a `standard_pages` üres | `./alespec plugin update <példány> --set conventions:knowledge_base=<URL>` (a `**Céges tudásbázis:**` sort is beírja), vagy a `standard_pages` (`./alespec plugin update <példány>`) |
| egy forrás-pont `SKIPPED`, a `message` a keresett szavakkal | a tudásbázisban nincs a témához illő oldal, vagy a keresés rossz szavakkal ment | a projekt fókusza a példány `instructions.md`-jébe (keresőszavak, terek, oldalak) |
| `⚠ <példány>:` sor: a `max_calls` korlát elérve | sok megadott oldal vagy sok standard | emeld a `max_calls`-t (`./alespec plugin update <példány>`) |

<a id="confluence-source-pattern"></a>

#### Minta: Confluence-forrás a spec- és a terv-íráshoz

Egy Confluence-tér (üzleti követelmények, tervezési, tesztírási, kódolási szabályok) a gyári `knowledge-base` egy példányával köthető a forrás-pontokra — **új plugin-kód és feladat-fájl nem kell**. Egy ismert, rögzített dokumentum (a projekt LLD-je vagy HLD-je) viszont nem keresés tárgya: azt a [`confluence-docbridge`](#confluence-docbridge) `design-input` példánya olvassa szó szerint, modell nélkül. Az Atlassian MCP-szervert a projekt veszi fel a platform beállításában (mint minden MCP-szervert), és a fejlesztő egyszer belép rajta a saját fiókjával; a keret nem telepíti és nem tárol hozzá titkot. Egy példány két forrást olvas:

- a **céges tudásbázist**: a tér címét a `conventions.md` `**Céges tudásbázis:**` sorából veszi ([conventions.md](conventions.md)), és pontonként a fázishoz illő szabályokat keresi benne (az `implement_sources`-on kódolási és kommentezési szabályokat, a `plan_code_sources`-on tervezési, a `plan_test_sources`-on tesztírási szabályokat, a `spec_sources`-on és a `cycle_open_sources`-on üzleti szabályokat és szakkifejezéseket);
- a **ciklushoz megadott oldalakat**: a ciklus `cycle-sources.md` fájljának *Megadott oldalak* táblájából olvassa, mely oldalakat kell elolvasni ([Ciklus-artefaktumok](cycle-artifacts.md)) — a `cycle_open_sources`-on a `01` fázisú sorokat, a `spec_sources`-on mindet.

Egy csak forrásként használt példány (a fejlesztő a `validate_scan`-t elhagyta):

```json
{
  "plugin":   "knowledge-base",
  "enabled":  true,
  "run":      [ { "point": "cycle_open_sources", "priority": 20 },
                { "point": "spec_sources", "priority": 20 },
                { "point": "plan_code_sources", "priority": 20 },
                { "point": "plan_test_sources", "priority": 20 },
                { "point": "implement_sources", "priority": 20 } ],
  "teardown": [],
  "plugin_settings": {
    "server": "atlassian",
    "tools": ["searchConfluence", "getConfluenceContent"],
    "max_calls": 10,
    "instructions": "instructions.md",
    "skip_in_ci": true
  }
}
```

Egy példány elég: a bemenet `point.name` mezője szerint ágazik, így ugyanaz a példány minden forrás-pontra köthető. Pontonként külön példány akkor kell, ha egy pontnak egészen más fókusz kell (saját `instructions.md`-vel). A riport (`kb-sources.md`: oldalanként a cím, az URL és a ciklusra vonatkozó tartalom) a fázis forrása, és a dokumentum Források mezője megnevezi. Ha a tudásbázis vagy a megadott oldalak nem érhetők el, a forrás-pont szokásos kérdése jön (újrapróbálás · folytatás forrás nélkül · megállás). A Jirával és a közzététellel együtt, lépésenként: [Recept: Atlassian-bekötés](#atlassian-setup).

### `agent`

**Mire való.** Az általános alágens-plugin. Egy **csak olvasó** alágens elvégzi a példány feladatát (`instructions.md`), és megírja a választ. Ítéletet igénylő ellenőrzésekre való: az elfogadási feltételek mérése a változáson, egy changelog-bejegyzés megléte, architektúra-szabályok. Alapból települ, példány nélkül. **Csak ott fut, ahol modell fut** (a CI-ben `SKIPPED`).

**Az alágens:** a keret telepítője minden platformra három előre telepített plugin-alágenst tesz fel — `as-plugin-agent-low`, `as-plugin-agent-medium`, `as-plugin-agent-high` —, amelyek csak a modelljükben és az effortjukban különböznek (a `models.json` saját sorai adják, platformonként; [Modellválasztás](model-selection.md)). A példány csak a szintet nevezi meg, modellnevet nem — a config a platformok közt közös. **Az alágens parancsot nem futtat:** fájlokat olvas, és csak az `out_dir`-be ír. A pont-futtató a hívás előtt megírja a gyakran kellő bemeneteket: `input/diff.patch` (a ciklus diffje, `base_commit..head_commit`) és `input/changed-files.txt`. Ha más parancs kimenete kell (lefedettség, egy teszt naplója), egy kisebb `priority`-jű `command` példány állítsa elő a saját `out_dir`-jébe, és az `instructions.md` arra hivatkozzon.

**Pont.** Nincs alap-bekötés; jellemzően `validate_scan` (a problémák a javító hurokba mennek) vagy `after_validate`.

**`plugin_settings`:** `subagent` — **kötelező, alapérték nélkül**: `low` (gyors és olcsó, listaszerű feladatra), `medium` (a legtöbb review-feladatra, ez az ajánlás), `high` (lassú és drága: nagy diff, finom feltételek); `instructions` (a feladat-fájl neve, alap `instructions.md`); `skip_in_ci` (alap `false`): `true` mellett CI-futásban a futtató modellhívás nélkül `SKIPPED`-et ír — akkor ajánlott, ha a feladat csak a fejlesztő munkamenetében végezhető el (személyes MCP-belépés, a fejlesztőnek szóló kérdés), vagy ha elég a helyi futás ([A pontok a központi CI-ben](#ci-after-merge)). A `skip_in_ci` az `agent` 1.1.0-s verziójától van; a meglévő példány nélküle ugyanúgy fut, mint eddig. Titok nincs.

**Ha a feladat külső forrástól függ** (egy tudásbázis, egy wiki, amely elérhetetlen lehet), a `validate_scan`-en az `on_fatal: ask` az ajánlás: a forrás kiesése nem állítja meg a validálást, a fázis megkérdez (újrapróbálás · folytatás nélküle · megállás — [A pont következménye](#consequences)).

**Példa — `07-acceptance-check`:** a ciklus elfogadási feltételeinek mérése a változáson.

```json
{
  "plugin":   "agent",
  "enabled":  true,
  "run":      [ { "point": "validate_scan", "priority": 40 } ],
  "teardown": [],
  "plugin_settings": { "subagent": "high", "instructions": "instructions.md" }
}
```

```markdown
# 07-acceptance-check — agent task

## Task
Measure the cycle's acceptance criteria against the change. Read the spec
(`<cycle.dir>/spec.md`, its acceptance criteria section) and the prepared
`input/diff.patch` and `input/changed-files.txt`. For every criterion decide: met
(with evidence), not met, or not verifiable from the diff.

## Judging
- PASS when: every criterion is met or not verifiable from the diff (list those in the report).
- FAIL_FIXABLE when: a criterion is not met; one item per criterion, naming what is missing.
- FAIL_FATAL when: the spec or its acceptance criteria cannot be found.

## Stable item id
`ac-` + the criterion's number (e.g. `ac-3`).

## In CI
Run normally (the runner skips it where there is no model).

## Report
Write `acceptance-report.md` in the out_dir (criterion, verdict, evidence) and list it in `reports`.
```

**Jellemző hibák:**

| tünet | ok | teendő |
|---|---|---|
| `FAIL_FATAL` / a futtató megáll: a `subagent` hiányzik vagy hibás | a kötelező szint nincs megadva | `./alespec plugin update <példány>` — `low`, `medium` vagy `high` |
| `FAIL_FATAL`: egy szükséges kimenet hiányzik | a feladat egy parancs kimenetét kérné, de az alágens parancsot nem futtat | egy kisebb `priority`-jű `command` példány írja meg, és az `instructions.md` arra mutasson |
| az alágens nem indul a platformon | a három plugin-alágens nincs telepítve (régi telepítés) | a keret újratelepítése (`install.sh`) |
| `SKIPPED`: „no model in this context” | a pont modell nélkül fut (CI) | szándékos |

### `webhook`

**Mire való.** Rövid üzenet egy **Slack** vagy **Microsoft Teams** bejövő webhookra — jellemzően egy 09-es fázis végén. Egy értesítő soha nem állít meg fázist: az elérhetetlen webhook vagy a nem 2xx válasz `SKIPPED`, az okkal. E-mailhez egy `command` példány való (például `msmtp`).

**Pont.** Nincs alap-bekötés; a 09-es `after` pontok egyike példányonként: `after_merge_deploy_test`, `after_create_pr`, `after_merge` (a központi CI-ben a PR körének zárása, [fent](#ci-after-merge)).

**`plugin_settings`:** `format` (`slack` · `teams` — Slacknél egy Slack-app *Incoming Webhook* címe, Teamsnél egy *Workflows* folyam „Post to a channel when a webhook request is received” címe; a plugin egy Adaptive Cardot küld), `url_env` (a webhook címét tartó változó **neve**), `text` és `title` (sablonok, helyőrzőkkel: `{cycle}`, `{cycle_dir}`, `{point}`, `{phase}`, `{branch}`, `{outcome}`, `{where}` — `CI` vagy `local` —, `{run_url}`, `{instance}`), `skip_in_ci` / `only_in_ci`, `http_timeout`. Az `{outcome}` a ciklus fájljaiból készül: egy frissebb `failed-validation-NN.md` → „stopped - human decision needed (…)”, egy riport → „passed”, egyébként „finished”; a CI `after_merge`-jén elé kerül: „PR round closed (CI, no merge)”. Az elküldött üzenet a `message.json` riport.

**Titok:** a webhook címe — maga is hitelesítő adat. Helyben a `.alespec-secrets/` egy fájljában (`TEAM_SLACK_WEBHOOK_URL=https://…`), a CI-ben a titok-tárban ugyanezen a néven.

**Egy kész példány:**

```json
{
  "plugin":   "webhook",
  "enabled":  true,
  "run":      [ { "point": "after_merge", "priority": 10 } ],
  "teardown": [],
  "plugin_settings": {
    "format": "slack", "url_env": "TEAM_SLACK_WEBHOOK_URL",
    "text": "ale-spec {cycle}: {point} on {branch} - {outcome} {run_url}",
    "only_in_ci": true
  }
}
```

**Jellemző hibák:**

| tünet | ok | teendő |
|---|---|---|
| a `check` / a CI előellenőrzése `FAIL_FATAL`: a változó nincs beállítva | a `url_env` nevén nincs érték | helyben a `.alespec-secrets/`-be, a CI-ben a titok-tárba és a job környezetébe |
| `SKIPPED`: HTTP-hiba vagy időtúllépés | a webhook címe elavult, vagy a hálózat nem engedi | új webhook-cím; a CI futtatójáról a cél elérhetősége |
| Teamsen nem jelenik meg az üzenet | a cím egy régi *Incoming Webhook* connectoré, nem egy *Workflows* folyamé | a Teams *Workflows* „Post to a channel when a webhook request is received” folyamának címe |

### `jira`

**Mire való.** Példányonként egy Jira-művelet: **`read`** (a jegy mezői az `out_dir`-be — `issue.json` és egy rövid `issue.md` —, így egy későbbi plugin vagy az ágens olvashatja), **`comment`** (komment a `text` sablonból), **`transition`** (státusz-váltás az átmenet neve szerint, például „Done”, vagy pontonként egy térkép szerint, lent). Jira REST API v2. Egy `read` példány az `/as-brainstorm` kérdéseire is válaszol (lent). Egy sikertelen hívás (nincs jegyszám, nincs `cycle-sources.md`, elérhetetlen szerver, HTTP-hiba, ismeretlen átmenet) `SKIPPED`, az okkal — fázist nem állít meg. Több művelet = több példány (például `02-jira-read`, `04-jira-comment`, `05-jira-move`).

**A beállítás első kérdése: csak forrás, vagy a jegyek is lépjenek.** A `./alespec plugin setup jira` először azt kérdezi, hogy a Jira csak a ciklusok forrása-e (egy `read` példány), vagy a plugin a jegyeket is léptesse a ciklus fázisaival (ajánlott, ha a csapat Jira-táblán követi a munkát): ilyenkor az olvasó mellé egy `transition` példány is készül, ugyanazokkal a szerver- és titok-nevekkel, és ajánlottan még egy a Done-ra a merge után (`transition: Done` az `after_merge`-en, `skip_in_ci: true`; a `transition_map` sora nem lehet, mert a `skip_in_ci` az egész példányé, a léptető példány pedig a központi CI-ben is fut). Enélkül semmi nem teszi Done-ba a jegyeket. Egy `comment` példány választható.

**Melyik jegyen (`issues_from`).** `branch` (az alapérték, az 1.0.0-s viselkedés): a jegyszám a ciklus ágnevéből jön (az ágnév-sablon `<jira>` helyőrzője, [A ciklusok](concepts.md)); ha az ágban nincs, a ciklus mappájának nevéből. `cycle-sources`: a ciklus `cycle-sources.md` fájljának *Jira-jegyek* táblájában álló jegyek ([Ciklus-artefaktumok](cycle-artifacts.md)); hiányzó fájlnál vagy üres táblánál `SKIPPED`, az okkal. A `comment` mindig az ág jegyén fut.

**`read` a ciklus jegyein** (`issues_from: cycle-sources`). Ha a táblában egy sor áll, a példány azt a jegyet és a szomszédait olvassa: egy epic gyerekeit (JQL `parent = <kulcs>`; Cloudon `GET /rest/api/2/search/jql`, datacenteren `GET /rest/api/2/search`, ott az `"Epic Link"` mezővel is, ha a `parent` semmit sem talál), más jegynél a hozzá kapcsolt jegyeket. Több sornál pontosan azokat a jegyeket. A kimenet `issues.json` és `issues.md`: jegyenként a kulcs, a szerep (`main` · `given` · `child` · `linked`), a típus, a cím, a státusz és a mezők; az `issues.md`-ben a leírás a Jira wiki-jelöléséből markdownná alakítva. Az `/as-add-cycles` az `issues.json`-ból egészíti ki a `cycle-sources.md` tábláját (a gyerek és a hivatkozott jegyek soraival). Egy nem olvasható szomszéd egy `warnings` sor; ha már az első jegy sem olvasható, `SKIPPED`.

**`read` a brainstorm egy kérdésén** (`brainstorm_sources`, [A kérdés-pont](#question-point)). A kérdésben álló jegykulcsokat úgy olvassa, mint a ciklus jegyeit (egy kulcsnál a szomszédaival, több kulcsnál pontosan azokat); kulcs nélküli kérdésnél JQL-keresés — `text ~ "<kérdés>"`, a `project_key`-en belül, ha meg van adva, a legfrissebb elöl, vagy `jql:` után a kérdés saját JQL-je, ez is a `project_key`-en belül, ha a JQL nem nevez meg saját hatókört (projektet, jegykulcsot, szülőt) —, amely legfeljebb `search_limit` jegyet olvas (alap 10). A beállítás a `project_key`-t egyszer kérdezi a `read` és a `move` példánynak (közös kérdés), így a brainstorm a projekt jegyei között keres, nem az egész oldalon. A kimenet ugyanaz az `issues.json` és `issues.md`. Csak a `read` példány válaszol: az ide kötött `transition` vagy `comment` példány `SKIPPED`, így a brainstorm soha nem léptet jegyet. A beállítás az olvasó példányt ide köti (a *csak a forrás* és a *forrás és léptetés* válasznál is).

**A jegyek a ciklus pontjain (`transition_map`).** Egy `transition` példány pontonként más státuszba viheti a ciklus jegyeit: a `transition_map` pontonként egy átmenet vagy cél-státusz neve, mellé kötelező a `project_key` (a Jira-projekt kulcsa, például `AD`). A `./alespec plugin setup` a négy sort egyenként kérdezi, mindegyiknél az ideális státusszal és egy tartalékkal arra az esetre, ha a projektben nincs ilyen státusz; kérdezés nélkül sort nem ír:

| a ciklus szakasza | pont | ideális | tartalék |
|---|---|---|---|
| a ciklusba húzástól a feladatlista végéig | `after_cycle_open` | `In Sdd Spec` | `In Progress` |
| megvalósítás | `before_implement` | `In Sdd Impl` | `In Progress` |
| a validálástól a PR-ig | `before_validate` | `In Sdd Validate` | `In Progress` |
| a PR után | `after_create_pr` | `In Human Review` | `In Review`, vagy egyik sem (a sor kimarad) |

A példány a sorok pontjaira kötődik. PR nélkül (közvetlen beolvasztás, `09`) az `after_create_pr` sor nincs bekötve; ha a csapat kéri, a beállítás helyette a `before_merge_deploy_test`-et kínálja. **A ciklus minden jegye vált.** Ha a táblában egy sor áll, a példány ugyanúgy megkeresi a jegy szomszédait, mint a `read` (egy epic gyerekeit, más jegy hivatkozott jegyeit), így azok akkor is váltanak, ha a fázis nem írta be őket a `cycle-sources.md`-be; több sornál pontosan azokat. A már cél-státuszban álló jegy siker, hívás és figyelmeztetés nélkül. Az a jegy, amelynek a munkafolyamatában most nincs ilyen átmenet (például egy epic), kimarad, és egy `warnings` sorban áll — `⚠ <példány>: <kulcs> (<típus>) not moved: …` —, ezt a fázis záró üzenete is megmutatja. Ha legalább egy jegy vált vagy már ott állt, `PASS`; ha egy sem, `SKIPPED`. A riport `transitions.md`. A `skip_issue_types` típusai (például `["Epic"]`) eleve kimaradnak, a riport megnevezi őket. Megállással zárult futáson (`--stopped`, például az `after_create_pr`, ha nem nyílt PR) nincs váltás (`SKIPPED`). Hiányzó `cycle-sources.md` vagy üres tábla mellett szintén `SKIPPED`: a `quick-flow`-nak nincs ilyen fájlja (a `before_validate` példánya `SKIPPED`), a `small-change` a négy pont egyikét sem futtatja.

**A CI-ben.** CI-futtatón (`CI=true` vagy `AS_CI_RUN=1`) a `before_validate` ponton nincs váltás (`SKIPPED`, „CI run - no transition on before_validate”): a PR köre újra futtatja a validálás pontjait, és a már `In Human Review` státuszban álló jegy nem léphet vissza. Az `after_create_pr` vált, ha a CI nyitja a PR-t; az `after_cycle_open` és a `before_implement` a CI-ben nem fut. **Központi CI mellett az Atlassian-token mindig álljon a CI titok-tárában:** a PR körének előellenőrzése (`plugin-run.py --preflight`) a CI-pontokra — így a `before_validate`-re — kötött `command` példányok `check`-jét futtatja, és a `check` a hiányzó titkon elbukik. A megoldás a token a tárban, nem a `skip_in_ci` (az a CI-ben az `after_create_pr` váltását is kikapcsolná).

**A `check`.** CI-futtatón csak a titkokat nézi, Jirát nem hív. Helyben a `transition_map`-es `transition` példány lekéri a projekt státuszait (`GET /rest/api/2/project/<project_key>/statuses`): ha egy jegytípusnál (amely nincs a `skip_issue_types`-ban) hiányzik egy cél-státusz, `FAIL_FATAL`, a típus, a hiányzó és az elérhető státuszok megnevezésével; HTTP `401` / `403` mellett `FAIL_FATAL`, a token teendőjével. Ilyenkor csak a hibás sorokat írod át: `./alespec plugin update <példány>` (terminálban a mostani státusz az alapérték; nem interaktívan `--set transition_map.<pont>=<státusz>`; egy epicnél a `skip_issue_types`), a végén a `check` újra fut. A többi példány (`read`, `comment`) helyben a kapcsolatot próbálja: `GET /rest/api/2/myself` (`401` / `403` / `404` → `FAIL_FATAL`, a token teendőjével), utána, ha van `project_key`, a projekt (`404` → `FAIL_FATAL`: nincs ilyen projekt); a `PASS` a fiók nevét és a projektet írja. A beállítás sorrendje: a szerver, a `project_key` és a titok-nevek → a négy státusz → a token és az e-mail-cím (a parancs bekéri) → `check` → a hibás sorok újrakérdezése.

**Pont.** Nincs alap-bekötés. Ajánlott: `read` → `brainstorm_sources` és `before_validate`, `issues_from: cycle-sources`-szal a `cycle_open_sources` (és a `spec_sources`, ha a story-k leírása a spec forrása); `comment` → `after_create_pr` vagy `after_merge_deploy_test`; `transition` → `after_merge`, `transition_map`-pel a sorai pontjai. A szokásos pár, ha a projekt a munkáját Jirából kapja: egy `read` és egy `transition_map`-es `transition` példány, mindkettő `issues_from: cycle-sources`-szal ([Recept: Atlassian-bekötés](#atlassian-setup)). **Egy beolvasztáshoz kötött példány** (egy „Done”-ra váltó `transition` az `after_merge`-en) `skip_in_ci: true`-val álljon: a központi CI-ben az `after_merge` a PR körének zárása, beolvasztás nélkül ([fent](#ci-after-merge)).

**`plugin_settings`:** `operation` (`read` · `comment` · `transition`), `base_url` (például `https://yourcompany.atlassian.net`; a `./alespec plugin setup jira` bármelyik Jira-oldal címéből — board, backlog, jegy — a gyökeret vágja le, és kiírja; a `project_key`-t is javasolja belőle), `deployment` (`cloud` — e-mail és API-token, Basic hitelesítéssel; `datacenter` — személyes hozzáférési token, Bearer), `user_env` (csak Cloudnál: az e-mail-címet tartó változó neve), `token_env` (a token változójának neve), `issue_pattern` (a jegyszám mintája, alap `[A-Z][A-Z0-9]+-\d+`), `issues_from` (`branch` · `cycle-sources`, alap `branch`), `text` (a komment sablonja, a `webhook` helyőrzőivel és az `{issue}`-val), `transition` (az átmenet neve), `transition_map` (pont → átmenet vagy cél-státusz neve), `project_key` (a Jira-projekt kulcsa; a `transition_map` mellé kötelező), `skip_issue_types` (a váltásból kihagyott jegytípusok), `fields` (a `read` mezői), `search_limit` (legfeljebb ennyi jegyet olvas egy brainstorm-kérdés keresése, 1–50, alap 10), `skip_in_ci` / `only_in_ci`, `http_timeout`.

**Titok:** Cloudnál egy Atlassian Cloud API-token (fiókhoz kötött) és a fiók e-mail-címe, datacenteren a személyes hozzáférési token. Helyben a `.alespec-secrets/local.env`-ben, a példány változóneveivel: `JIRA_COMMENT_TOKEN=…`, `JIRA_COMMENT_USER=nev@example.com`; a CI-ben a titok-tárban ugyanezeken a neveken. A configba csak a változó neve kerül; a token soha nem kerül a kimenetbe.

**Egy kész példány:**

```json
{
  "plugin":   "jira",
  "enabled":  true,
  "run":      [ { "point": "after_create_pr", "priority": 20 } ],
  "teardown": [],
  "plugin_settings": {
    "operation": "comment",
    "base_url": "https://yourcompany.atlassian.net", "deployment": "cloud",
    "user_env": "JIRA_COMMENT_USER", "token_env": "JIRA_COMMENT_TOKEN",
    "text": "ale-spec {cycle}: {point} on {branch} - {outcome}"
  }
}
```

**A ciklus jegyeit léptető példány:**

```json
{
  "plugin":   "jira",
  "enabled":  true,
  "run":      [ { "point": "after_cycle_open" }, { "point": "before_implement" },
                { "point": "before_validate" }, { "point": "after_create_pr" } ],
  "teardown": [],
  "plugin_settings": {
    "operation": "transition", "issues_from": "cycle-sources",
    "base_url": "https://yourcompany.atlassian.net", "deployment": "cloud",
    "user_env": "ATLASSIAN_USER", "token_env": "ATLASSIAN_TOKEN",
    "project_key": "AD",
    "transition_map": { "after_cycle_open": "In Sdd Spec", "before_implement": "In Sdd Impl",
                        "before_validate": "In Sdd Validate", "after_create_pr": "In Human Review" },
    "skip_issue_types": [ "Epic" ]
  }
}
```

**Jellemző hibák:**

| tünet | ok | teendő |
|---|---|---|
| `SKIPPED`: nincs jegyszám | az ág neve nem tartalmaz jegyszámot (a ciklus `--jira` nélkül nyílt), vagy más a minta | az ágnév-sablon `<jira>` helyőrzője; vagy az `issue_pattern` igazítása |
| `SKIPPED`: nincs `cycle-sources.md`, vagy üres a *Jira-jegyek* tábla | a ciklus Jira-bemenet nélkül nyílt, vagy a `quick-flow` futott | a ciklusnyitáskor a Jira-kulcs megadása; a `quick-flow`-ban ez várt |
| `SKIPPED`: HTTP `401` / `403` | a token lejárt, vagy nincs joga a projekthez; Cloudnál hiányzik az e-mail-cím | új token; a `user_env` és a `token_env` értéke |
| `SKIPPED`: ismeretlen átmenet | a `transition` neve nem egyezik a munkafolyamat átmenetével vagy cél-státuszával | a név a Jira felületéről, pontosan |
| `⚠ <példány>: <kulcs> (<típus>) not moved: …` | a jegy munkafolyamatában most nincs ilyen átmenet (például egy epicnél) | a munkafolyamat kiegészítése az átmenettel; vagy a típus a `skip_issue_types`-ba |
| a `check` `FAIL_FATAL`: egy jegytípusnál hiányzik egy státusz | a `transition_map` egy státusza nincs meg a projekt munkafolyamatában; az üzenet a hiányzó és az elérhető státuszokat sorolja | `./alespec plugin update <példány>`: csak a hibás sorok újra, egy elérhető státusszal; vagy a típus a `skip_issue_types`-ba |
| a CI előellenőrzése `FAIL_FATAL` a váltó példányon | a token nincs a CI titok-tárában (a `before_validate`-re kötött példányt a PR köre ellenőrzi) | a token és az e-mail-cím a titok-tárba, a példány neveivel — nem `skip_in_ci` |
| a CI-ben „Done”-ra vált egy be nem olvasztott PR jegye | a beolvasztáshoz kötött `transition` példány a CI-ben is fut | `skip_in_ci: true` |
| a `check` `FAIL_FATAL`: egy beállítás vagy titok hiányzik | a példány hiányos, vagy a titok nincs a megnevezett helyen | `./alespec plugin update <példány>`; a titok a `.alespec-secrets/`-be |

### `confluence-docbridge`

**Mire való.** Híd a repó és a Confluence között, két szerepben. A két szerep egy kód, de **szerepenként egy példány** (`role`), közös Confluence-fiókkal és tokennel; mindkettőnek saját címe van a `conventions.md`-ben:

| szerep | mit csinál | a címe a `conventions.md`-ben | a pontjai |
|---|---|---|---|
| `design-input` | a tervezési dokumentumokat (LLD, HLD) **élőben olvassa a Confluence-ből** minden fázisban, amely belőlük tervez; a repóba nem kerül másolat; Confluence-kereséssel válaszol az `/as-brainstorm` kérdéseire | az `**LLD …:**` és a `**HLD …:**` sor (oldal-URL) | `brainstorm_sources`, `project_setup_sources`, `cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources` (20), `before_doc_sync` (50) |
| `doc-sync` | a `/as-doc-sync` zöld kapuja után közzéteszi a generált dokumentumokat, dokumentumonként egy oldalon, a projekt Confluence-mappája alatti saját mappáiba, helyben frissítve | a `**Generált dokumentumok a Confluence-ben:**` sor (mappa- vagy oldal-URL) | `after_doc_sync` (50) |

A Confluence-t a script hívja, a modell nem. A szerep tudja a pontjait: az interjú ezeket írja a `run`-ba, és ha a példány mégis más ponton fut, a futás `FAIL_FATAL` (megnevezi a szerep pontjait). CI-ben egyik szerep sem fut: CI-futtatón (`CI=true` vagy `AS_CI_RUN=1`) a futás `SKIPPED`, a `check` `PASS`, Confluence-hívás nélkül; CI-titok nem kell. A céges standard szerinti review és a tudásbázis modellel való olvasása nem ennek a pluginnak a dolga, hanem a [`knowledge-base`](#knowledge-base)-é: a `confluence-docbridge` ismert dokumentumokat olvas vagy ír, modell nélkül; egyetlen keresése a brainstorm-kérdés CQL-keresése.

#### A `design-input` szerep

**Honnan olvas.** A `conventions.md` `## Projekt referenciák` szakaszának LLD- és HLD-sorából (`references`: melyikből, alapból mindkettő): ha a sor mutatója egy Confluence-oldal URL-je (`https://<site>.atlassian.net/wiki/spaces/<KULCS>/pages/<id>/...`), azt olvassa; ha repóbeli útvonal, azt a fázis maga olvassa, mint eddig. **Több oldal:** ha az LLD (vagy a HLD) több Confluence-oldalra van bontva, sorold fel őket közvetlenül a sor alatt, elemenként egy URL-lel, a sort magát hagyd üresen — minden oldalt elolvas, ebben a sorrendben:

```markdown
- **LLD (Low Level Design):**
  - https://yourcompany.atlassian.net/wiki/spaces/DT/pages/111/Overview
  - https://yourcompany.atlassian.net/wiki/spaces/DT/pages/222/Time-API
```

A ciklusok belépő kapuja az URL-t is valós LLD-mutatónak fogadja el.

**Hogyan.** Minden pontján frissen lekéri az oldalt (`GET /wiki/api/v2/pages/<id>?body-format=storage`), és a saját kódjával markdownra alakítja: címsorok, bekezdések, listák (egymásba ágyazva), táblák, kód- és noformat-makró, idézet, a megjegyzés-makrók (info, note, warning, tip, panel, expand) idézetként, feladatlista, vízszintes vonal, félkövér, dőlt, kód, hivatkozás, oldal-hivatkozás (az oldal címe), dátum. Amit nem tud átalakítani (kép, diagram, más makró), arra helyőrző sort tesz az oldal linkjével, és egy `⚠` sort ad: ott az oldal a forrás. A szöveg a futás `pages/` mappájába kerül (`pages/LLD.md`, `pages/HLD.md`; több oldalnál `pages/LLD-1.md`, `pages/LLD-2.md` …, a nyomban `LLD 1`, `LLD 2`), amely elrejti magát a git elől (`.gitignore` = `*`): **sosem kerül commitba**. A commitolt nyom a `design-input.md`: oldalanként a cím, az URL, a verziószám és az olvasás ideje — ebből látszik, melyik fázis melyik változatból dolgozott. Ha az oldal verziója eltér attól, amit a ciklus egy korábbi pontja olvasott, egy `⚠` sor jelzi: a terv a ciklus közben változott, a korábbi fázisok dokumentumai a régebbi változatból készültek.

**Ki olvassa.** A forrás-pontokon a riport a fázis kötelező forrása, mint minden forrás-pontnál: a projekt-beállítás második futása (`project_setup_sources`, ha előbb a pluginok készültek el) ebből javasolja a stack-et, az architektúrát, a tesztelést és a telepítést, a `01` ebből tervezi a ciklusokat (A módban a pont a tervezés előtt fut), a `02` a követelményeket, a `03a` / `03b` a terveket. A `before_doc_sync`-en a `08` eltérés-vizsgálata (`design-drift.md`) ebből veszi a tervezési szándékot.

**A brainstorm egy kérdése** (`brainstorm_sources`, [A kérdés-pont](#question-point)). A kérdésben URL-lel megnevezett oldalakat olvassa; oldal-URL nélküli kérdésnél CQL-keresés a webhelyen (`GET /wiki/rest/api/search`, `type = page AND text ~ "<kérdés>"`, vagy `cql:` után a kérdés saját CQL-je), amely legfeljebb `search_limit` oldalt olvas (alap 5) — minden teret, amelyet a fiók lát, nem csak az LLD-ét. A webhely a `base_url`-é, különben a kérdés oldaláé, az LLD- / HLD-soré vagy a generált dokumentumok mappájáé. Minden oldal a `pages/<NN>-<id>.md`-be kerül, a lista (cím, URL, verzió, a keresés kivonata) a `search.md`-be; a mappa a brainstormé, a git elől rejtett. Ott a hiba csak figyelmeztetés: a brainstorm a Confluence nélkül megy tovább.

**Hibakezelés.** A forrás-pontokon a hiba (elérhetetlen szerver, HTTP-hiba, hiányzó token, hiányzó LLD-sor) `FAIL_FATAL`: a fázis kérdez — újrapróbálás · folytatás forrás nélkül · megállás. A `before_doc_sync`-en `SKIPPED` és egy `⚠` sor: a doc-sync nem vár a Confluence-re, az eltérés-vizsgálat ilyenkor a Confluence-oldal nélkül fut. Ha egyik sor sem Confluence-oldal, a futás `SKIPPED` (a fázis maga olvassa a fájlt).

**A `check`.** A beállítást, a sorokat és a titkokat nézi, majd oldalanként lekéri a címet és a verziót: HTTP `401` / `403` → `FAIL_FATAL`, a token vagy a hozzáférés teendőjével; `404` → `FAIL_FATAL`, az oldal címe hibás. Ha egyik sorban sincs Confluence-oldal, `FAIL_FATAL`: a szerepnek nincs mit olvasnia.

#### A `doc-sync` szerep

**Mit.** Két rész, mindkettő külön kapcsolható: a **generált dokumentumok** — a `docs-generated/` minden legfelső szintű fájlja (`sync_docs`, alapból be) — és, ha kéred, a **teszt-leltár** — tesztkategóriánként a `docs-generated/test-inventory/<kategória>/<kategória>-inventory.md` összesítő (`sync_test_inventory`, alapból ki: a leltár rendszerint a Testmóba megy, [`testmo`](#testmo) `cases`). Az egyes `TI-*.md` tételek sosem kerülnek ki, és a ciklus `specs/` dokumentumai sem. A forrás a repó marad; a Confluence a közzétett másolat. A fájlokat a script olvassa és tölti fel; a modell nem látja őket.

**Hova.** A `conventions.md` `**Generált dokumentumok a Confluence-ben:**` sora (angol projektben `**Generated docs in Confluence:**`; a sor nélkül a példány saját értéke, [A pluginok saját sorai](#own-lines)) a **projekt Confluence-mappájának** (`https://<site>.atlassian.net/wiki/spaces/<KULCS>/folder/<id>`) vagy szülőoldalának (`.../wiki/spaces/<KULCS>/pages/<id>`) címe. Ez alatt a plugin a saját mappáiban dolgozik, minden ciklusban ugyanazokban — sosem ciklusonként újban: `<title_prefix> — docs-alespec-autogenerated` a dokumentumoknak, `<title_prefix> — testinventory-alespec-autogenerated` a leltárnak. A mappa közvetlen gyerekei között keresi őket, a hiányzót az első futás létrehozza. Az előtag azért kell, mert a Confluence-címek — a mappáké is — egy téren belül egyediek, és egy térben rendszerint több projekt vagy modul áll. Ha a sor hiányzik, vagy `nincs` áll benne, a `check` és a futás is `FAIL_FATAL`, a teendő `/as-project-setup references`.

**Hogyan.** Confluence Cloud REST v2. Dokumentumonként egy állandó cím: `<title_prefix> — <útvonal a docs-generated-ben, .md nélkül>` (például `adam-demo — architecture`; a `title_prefix` alapértéke a projekt mappájának neve). Ha a térben már van ilyen című oldal, a plugin helyben frissíti, új verzióval — a Confluence megőrzi az előzményeket, a hivatkozások élnek —; ha az oldal a tér más részén áll (például egy korábbi cél alatt), a plugin ugyanazzal a költöztető hívással teszi a mappájába, amelyet a Confluence felülete használ, ha áthúzod az oldalt (`PUT /wiki/rest/api/content/<id>/move/append/<mappa>` — a v2 frissítés `parentId`-val a szülőt átírja, de az oldal kimaradhat az oldalfából, a mappa listájából és az oldalsávból), változatlan tartalomnál új verzió nélkül, és egy `⚠` sor megnevezi a költöztetett oldalakat; ha nincs ilyen oldal, ott hozza létre. Változatlan tartalomra nem lesz új verzió: a tartalom SHA-256 ujjlenyomata az oldal `alespec-fingerprint` tulajdonságában áll. A markdownt a plugin maga alakítja a Confluence tárolási formátumára: címsorok, listák, táblák, kódblokkok (a `mermaid` is kód-makróként), hivatkozások. Egy másik közzétett dokumentumra mutató hivatkozás oldal-hivatkozás lesz; egy közzé nem tett repófájlra (például egy `TI-*.md`-re) mutató hivatkozás sima szöveg marad, a fájl útvonalával. A riport `publish.md`: részenként a mappa (meglévő vagy most létrehozott), dokumentumonként a cím, az eredmény (`created` · `updated` · `unchanged` · `updated (moved into the folder)` · `unchanged (moved into the folder)` · `failed`) és az oldal címe.

**Hibakezelés.** Futás közbeni hiba (elérhetetlen szerver, HTTP-hiba, hiányzó token, a tér más részén álló azonos című mappa) → `SKIPPED` és egy `warnings` sor, amelyet a fázis záró üzenete `⚠ <példány>: …` sorként mutat: a doc-sync commitja soha nem vár a Confluence-re. Az újbóli közzététel: `plugin-run.py --point after_doc_sync --cycle-dir <ciklus> --only <példány>`. Ha csak egy oldal bukik el, az az oldal egy `warnings` sor, a többi megy tovább (`PASS`). Megállással zárult futás (`--stopped`) semmit nem tesz közzé. Hiányzó vagy érvénytelen beállítás (két kikapcsolt rész is), vagy hiányzó mappa-sor → `FAIL_FATAL`.

**A `check`.** A beállítást, a mappa-sort és a titkokat nézi, majd lekéri a mappát, és részenként megmondja, hogy a plugin mappája megvan-e, vagy az első futás hozza létre: HTTP `401` / `403` → `FAIL_FATAL`, a token vagy a hozzáférés teendőjével; `404` → `FAIL_FATAL`, a mappa címe hibás.

#### Közös

**A beállító interjú** (`./alespec plugin setup confluence-docbridge`): (1) mire kell — a ciklus tervezési bemenete, dokumentum-szinkron, vagy mindkettő (ajánlott, ha az LLD Confluence-oldal): mindkettőnél két példány készül egymás után, a szerep szerinti névvel (`<NN>-docbridge-design-input`, `<NN>-docbridge-doc-sync`); (2) a szerep pontjai, megmutatva; (3) a címek a `conventions.md` soraiba: az LLD- (és HLD-) oldal URL-je, illetve a projekt Confluence-mappája; (4) a szerver és a titkok neve — a két példányé ugyanaz; (5) csak a `doc-sync`-nél: a részek és a `title_prefix` (a projekt nevét ajánlva); végül példányonként a `check`.

**`plugin_settings`:** `role` (`design-input` vagy `doc-sync`, kötelező), `base_url` (üresen a cím URL-jéből jön, például `https://yourcompany.atlassian.net`), `deployment` (`cloud`; a Confluence Data Centernek nincs REST v2-je, nem támogatott), `user_env` (a fiók e-mail-címét tartó változó neve), `token_env` (a token változójának neve), `references` (`design-input`: `["LLD", "HLD"]`), `search_limit` (`design-input`: legfeljebb ennyi oldalt olvas egy brainstorm-kérdés, 1–20, `5`), `title_prefix` (`doc-sync`: a mappa- és oldalcímek előtagja; üresen a projekt mappájának neve), `sync_docs` (`doc-sync`: `true`), `sync_test_inventory` (`doc-sync`: `false`), `http_timeout` (`30`).

**Titok:** egy Atlassian Cloud API-token (fiókhoz kötött; ugyanaz a token jó a Jirához és a Confluence-hez) és a fiók e-mail-címe, **a két példányban ugyanazokkal a nevekkel**. Egy script nem használhatja az ágens-munkamenet Atlassian MCP-bejelentkezését, ezért kell a token. Helyben a `.alespec-secrets/local.env`-ben, soronként egy: `ATLASSIAN_USER=nev@example.com`, `ATLASSIAN_TOKEN=…`. Ha a projektben már van egy `jira` példány ugyanazzal a fiókkal, a beállítás annak az azonosítóját ajánlja, így a nevek közösek. A fióknak olvasási joga kell a tervezési oldalakhoz, és írási joga a `doc-sync` mappájának terében (mappát és oldalt hoz létre).

**Telepítés:** nem része az alap-telepítésnek: `./install-plugin.sh confluence-docbridge --path <projekt>`, utána a projektben `./alespec plugin setup confluence-docbridge`. A teljes Atlassian-bekötés: [Recept: Atlassian-bekötés](#atlassian-setup).

**Két kész példány** (közös titoknevekkel):

```json
{
  "plugin":   "confluence-docbridge",
  "enabled":  true,
  "run":      [ { "point": "brainstorm_sources", "priority": 20 },
                { "point": "project_setup_sources", "priority": 20 },
                { "point": "cycle_open_sources", "priority": 20 },
                { "point": "spec_sources", "priority": 20 },
                { "point": "plan_code_sources", "priority": 20 },
                { "point": "plan_test_sources", "priority": 20 },
                { "point": "before_doc_sync", "priority": 50 } ],
  "teardown": [],
  "plugin_settings": {
    "role": "design-input", "references": ["LLD", "HLD"],
    "deployment": "cloud",
    "user_env": "ATLASSIAN_USER", "token_env": "ATLASSIAN_TOKEN"
  }
}
```

```json
{
  "plugin":   "confluence-docbridge",
  "enabled":  true,
  "run":      [ { "point": "after_doc_sync", "priority": 50 } ],
  "teardown": [],
  "plugin_settings": {
    "role": "doc-sync",
    "deployment": "cloud",
    "user_env": "ATLASSIAN_USER", "token_env": "ATLASSIAN_TOKEN",
    "title_prefix": "adam-demo",
    "sync_docs": true, "sync_test_inventory": false
  }
}
```

**Jellemző hibák:**

| tünet | ok | teendő |
|---|---|---|
| `FAIL_FATAL`: `role must be design-input … or doc-sync` | a `role` hiányzik vagy elírt | `./alespec plugin update <példány>`: a szerep |
| `FAIL_FATAL`: `the design-input role runs at …, not at after_doc_sync` | a példány a másik szerep pontjára van kötve | a `run` a szerep pontjaival; a másik feladatra külön példány |
| a `design-input` `FAIL_FATAL`: nincs Confluence-oldal az LLD-sorban | az LLD-sor repóbeli útvonal, vagy hiányzik | `./alespec plugin update <a design-input példány> --set conventions:lld=<URL>`: az LLD-oldal URL-je (a sort is beírja) |
| `⚠ … changed during the cycle` | az LLD-oldal új verziót kapott a ciklus közben | a korábbi fázisok dokumentumait az új változathoz kell igazítani, ha a változás érinti őket |
| `⚠ … not converted` | az oldalon kép, diagram vagy más makró áll | az a rész az oldalon olvasandó; a fázis a helyőrző linkjét követi |
| `FAIL_FATAL`: a `conventions.md`-ben nincs Confluence-mappa | a `**Generált dokumentumok a Confluence-ben:**` sor hiányzik, vagy `nincs` áll benne | `./alespec plugin update <a doc-sync példány> --set conventions:publish=<URL>`: a projekt mappájának vagy szülőoldalának címe (a sort is beírja) |
| `FAIL_FATAL`: a gyökér nem mappa- vagy oldal-cím | a sor címe nem `.../spaces/<KULCS>/folder/<id>` vagy `.../spaces/<KULCS>/pages/<id>` alakú | a mappa vagy az oldal címe a böngészőből, pontosan |
| `FAIL_FATAL`: `sync_docs and sync_test_inventory are both false` | a `doc-sync` példányban mindkét rész ki van kapcsolva | `./alespec plugin update <példány>`: az egyiket bekapcsolni |
| a `check` `FAIL_FATAL`: HTTP `401` / `403` | a token vagy az e-mail-cím hibás, vagy a fióknak nincs hozzáférése a térhez | új token; a `user_env` és a `token_env` értéke; jog a térhez |

### `testmo`

**Mire való.** A projekt teszt-eredményei ne csak a ciklus `test-report/` mappájában legyenek, hanem a csapat Testmo-példányában is, futásonként visszakereshetően. Példányonként egy mód (`mode`):

- **`results`** (`after_validate`) — a validálás köreinek `results.json`-jából a `junit` formátumú kategóriák eredményfájljai Testmo **automation run**-okba: **körönként és tesztkategóriánként egy futás, saját forrással** (`unit`, `integration` …, előtte a `source_prefix`, ha meg van adva — a Testmo a futásokat és a trendjeiket forrásonként csoportosítja); a futás és a szála az időtartamát is hordozza; **a validálás minden köre felkerül** — az utolsó előtt a korábbi körök (`superseded by round-NN` kimenettel), így a bukott kör és a javítás utáni kör is látszik (`rounds: last` csak az utolsót). A futás neve a **teljes ciklusmappa-név** és a kör (`cycle-05-tariffs · round-01`, `cycle-06_quick-flow_fix-rounding · round-01`, `cycle-06.1_bugfix_quick-flow_x · round-01` — így egy quick-flow vagy hibajavító ciklus futása sosem kapja a szülő ciklus nevét), a PR körében `· pr`, a megállás-ágon `· STOPPED`; a címkék `alespec`, a teljes ciklusmappa-név, az ág és az `extra_tags`; a mezők a ciklus, a kör, a commit, az ág, a `dirty` és a kimenet; a linkek a PR és a CI-futás, ha ismertek. Feltöltés után az utolsó kör tesztjeit **a teszt-leltár `TI-…` eseteihez köti**: a tétel lépéseinek tesztnevei (az `Ellenőrző tesztek` sorok) pontosan megadják a teszteket; ha ilyen nincs, a tétel futtató parancsának szelektora (`::test_up`, `-Dtest=Osztály#metódus`, egy egész osztály `-Dtest=QuoteServiceTest`, `-k`, `-t`) adja a teszt nevét, a fájlja az osztályt (a beágyazott osztály, `Külső$Belső`, a külső osztály fájljához tartozik) — így egy teszt eredményei ciklusokon át egy esetnél gyűlnek. Ha egy tétel fájlja lefutott, de a nevei egyik tesztjére sem illenek, az figyelmeztetés a riportban, sosem néma kihagyás. A futások azonosítóit a doc-syncnek is elmenti (`testmo-runs.json`). **Quick-flow ciklusban** (a hibajavító quick-flow is) a leltárba semmi nem kerül, ezért minden feltöltött teszt, amelyet egy `TI-…` eset sem köt, **saját esetet** kap a `cycles / <ciklus-mappa> / automated` mappában (név: `<osztály vagy fájl>.<teszt>`, címkék `alespec`, `alespec-automated`, a ciklus), és az eset a teszt eredményeire hivatkozik (automation link); egy következő kör ugyanazt az esetet találja meg (a link vagy a név szerint), második eset nem keletkezik.

**A Testmo-tárhely szerkezete** (a `cases` mód):

```text
Test-inventory/            ← a projekt teszt-leltára: a ciklusokon át élő tesztek
  unit/  integration/  manual/  …     (kategóriánként egy mappa, `TI-<PREFIX>-NNNN` esetekkel)
cycles/
  cycle-01-<név>/
    manual/                ← a ciklus kézi teszttervének `TG-NN` csoportjai
  cycle-06_quick-flow_<név>/
    automated/             ← quick-flow ciklusban: a ciklus leltáron kívüli tesztjei (a `results` mód hozza létre)
```

A terv `TS-NN` / `TC-NN` forgatókönyvei **nem** Testmo-esetek: a még nem létező tesztek terve. Egy teszt akkor lesz leltár-eset, amikor a doc-sync a leltárba veszi; egy quick-flow ciklus saját tesztje sosem kerül a leltárba, az esete az `automated` mappában él — a tartalmát a ciklus `spec-plan.md`-je adja: a leírásban a ciklus célja, a teszt sora a teszt-stratégiából (a teszt metódus- vagy osztálynevéről megtalálva), a teszt és a ciklus; egy lépés a futtató paranccsal és az elvárt eredménnyel; a sor minden megnevezett DoD-jához egy `dod-nn` címke (a meglévő eset frissül, ha eltér).

- **`cases`** az **`after_doc_sync`**-en — a projekt teszt-leltára (`docs-generated/test-inventory/`, a bemenet `cycle.inventory`) a `Test-inventory` mappába (`inventory_folder`; a meglévő azonos nevű mappát használja), **kategóriánként egy almappával**: `TI-…`-nként **egy** eset (`TI-… — <cím>`), a `ti-…` címke szerint megtalálva, ezért egy újrahasznált teszt soha nem lesz második eset; a tétel lépései lépésenként, mindegyik a saját elvárt eredményével és az őt ellenőrző tesztek nevével (a régi, egyetlen mezős tételnél a teljes elvárás az utolsó lépésen), a leírásban a cél, a kategória, a környezet, a futtató parancs, a recept, az utolsó futás és a forrás-ciklus; címkék `alespec`, `alespec-inventory`, `ti-…`, a kategória és a forrás-ciklus. A leltárban kivezetett, vagy a leltárban már nem szereplő tétel esete `alespec-retired` (törlés soha). Ugyanekkor a ciklus **utolsó validálási körének eredményeit** a `TI-…` esetekhez köti (az új teszt épp most kapott esetet), és a leltárba visszatérő kézi tesztként átemelt csoport (`TI-M-…`, a `Forrás-csoport` mezője szerint) `TG-NN` esete `alespec-promoted` és `ti-…` címkét kap — a teszt egy élő esettel él. Ha egy `TI-…`-nek kézzel két esete van, a plugin az elsőt frissíti, és figyelmeztet.
- **`cases`** az **`after_manual_test_plan`**-en — a `manual-test-plan.md` (`/as-manual-test-plan`; a bemenet `cycle.manual`) `TG-NN` csoportjai **kézi tesztesetként** a `cycles / <ciklus mappa> / manual` mappába: a ciklus egyszeri kézi ellenőrzései, amelyeket a tesztelő a Testmóban futtat. A név `TG-NN — <név>`; a csoport lépés-táblájának soronként egy lépés (a lépés és a `curl` / URL hívás → lépés, az elvárt eredmény → elvárt); a leírásban mit tesztelünk, az előfeltétel, a csoport által megnevezett környezet-sorok indító parancsai (ha egyet sem nevez meg, mind), azok a `.http` blokkok, amelyek kérését egyik lépés hívása sem tartalmazza, a takarítás, az automatikusan fedő tesztek és a lefedett `DoD-NN` / `TS-NN` / `TI-…`; címkék: `alespec`, `alespec-manual`, `cycle-NN`, `tg-nn`, `dod-nn`, `from-ts-nn`, `ti-…`. Az eset a tervdokumentum nélkül, önmagában végrehajtható. A `/as-manual-test-plan` minden futása újra szinkronizál (`TG-NN` szerint: frissítés, `alespec-retired`, törlés soha). Mindkét `cases`-ponton a változatlan tartalmú esethez nem nyúl (`unchanged`; a HTML-entitásokat feloldva veti össze, ahogy a Testmo tárolja), így az ismételt szinkron nem nyit új esetverziót a Testmo-ban.

A két mód együtt adja a teljes képet, ezért egy Testmo-t használó csapatnak **két példány** kell, ugyanazzal a példánnyal, projekttel és tokennel.

**Több alkalmazás közös Testmo-projektje.** A Testmóban a repository mappái és az automation források projektszintűek, és egy forrás nem tehető mappába. A beállítás ezért megkérdezi, használja-e más alkalmazás is ugyanazt a Testmo-projektet: ha igen, mindkét példány a projekt nevét kapja `folder_root`-nak (a repository: `adam-demo / Test-inventory / <kategória>`, `adam-demo / cycles / <ciklus-mappa> / manual`) és `source_prefix`-nek (a források: `adam-demo-unit`, `adam-demo-integration`) — enélkül két alkalmazás `unit` futásai egy forrásba esnek, és a trendjeik összekeverednek; ha a projekt csak az alkalmazásé, mindkettő üres marad.

**Két feltöltési út** (`uploader`, csak a `results`-nél): **`rest`** (alap) — a plugin maga alakítja a JUnit-et a Testmo teszt-tételévé (a hivatalos CLI szabályai szerint: a kulcs a `<classname>.<name>` sha256-ja, az idő mikroszekundumban, a hiba szövege kiemelt mezőben), és a REST API-t hívja, kötegenként legfeljebb 250 teszttel; **`cli`** — a hivatalos Testmo CLI (`@testmo/testmo-cli`, `cli_version`) egy konténerben (`runtime: auto` = podman, aztán docker; `local` = a gépen lévő `npx`), a kör mappája csak olvasható kötettel, a token csak `-e TESTMO_TOKEN`-nel; a CLI kimenete az `out_dir` `testmo-cli.log`-jába. A két út ugyanazt a futás-alakot adja. A `cases` mód és az összekötés mindig REST.

**Az összekötés bekapcsolása.** A Testmo-projekt beállításaiban az **„Automation linking”** legyen bekapcsolva; nélküle a feltöltés megtörténik, az összekötés figyelmeztetéssel elmarad.

**Pont.** Nincs alap-bekötés; a `./alespec plugin setup testmo` első kérdése dönt róla: `results` → `after_validate` (50), `cases` → `after_manual_test_plan` (50) és `after_doc_sync` (50).

**`plugin_settings`:** `mode` (`results` · `cases`), `instance` (a példány címe, például `https://yourcompany.testmo.net`; a `./alespec plugin setup testmo` bármelyik Testmo-oldal címéből a gyökeret veszi, és a `project_id`-t is javasolja belőle), `project_id` (a projekt száma), `token_env` (a token változójának neve), `uploader` (`rest` · `cli`), `cli_version` (`1.5.0`), `runtime` (`auto` · `podman` · `docker` · `local`), `image` (`docker.io/library/node:22-alpine`), `source_prefix`, `rounds` (`all` · `last`), `run_name` (`{cycle} · {round}{suffix}`, a `{cycle}` a teljes ciklusmappa-név; további helyőrzők: `{cycle_dir}` — ugyanaz —, `{branch}`), `milestone` (egy meglévő mérföldkő neve; a hiányzó figyelmeztetés), `extra_tags`, `folder_root`, `inventory_folder` (`Test-inventory`), `template` (`Case (steps)`), `only_in_ci` / `skip_in_ci`, `fail_on_upload_error` (`false`), `http_timeout` (`30`).

**Hibakezelés.** Beállítási hiba (hiányzó `instance`, `project_id`, token, ismeretlen `mode`, nem létező `template`) → `FAIL_FATAL` a teendővel. Futás közbeni Testmo-hiba (`401`, `403`, elérhetetlen példány, `5xx`) → `PASS` figyelmeztetéssel (az üzenetben és a `testmo-report.md`-ben); `fail_on_upload_error: true` mellett `FAIL_FATAL`. Hiányzó JUnit-fájl → figyelmeztetés, a többi feltöltődik; egyetlen sincs → `SKIPPED`.

**Titok:** a Testmo API-token (Testmo: a profil, API access), a `.alespec-secrets/`-ben: `QA_TESTMO_TOKEN=…`; a második példány ugyanazt a nevet használja. A CI-ben a titok-tárban ugyanezen a néven, tartalékként `TESTMO_TOKEN`-ként. A token csak az `Authorization: Bearer` fejlécbe kerül; parancssorba, naplóba, riportba soha.

**Két kész példány:**

```json
{
  "plugin":   "testmo",
  "enabled":  true,
  "run":      [ { "point": "after_manual_test_plan", "priority": 50 },
                { "point": "after_doc_sync", "priority": 50 } ],
  "teardown": [],
  "plugin_settings": {
    "mode": "cases",
    "instance": "https://yourcompany.testmo.net", "project_id": "1",
    "token_env": "QA_TESTMO_TOKEN"
  }
}
```

```json
{
  "plugin":   "testmo",
  "enabled":  true,
  "run":      [ { "point": "after_validate", "priority": 50 } ],
  "teardown": [],
  "plugin_settings": {
    "mode": "results",
    "instance": "https://yourcompany.testmo.net", "project_id": "1",
    "token_env": "QA_TESTMO_TOKEN", "uploader": "rest"
  }
}
```

**Jellemző hibák:**

| tünet | ok | teendő |
|---|---|---|
| `PASS` figyelmeztetéssel: HTTP `401` / `403` | a token lejárt, vagy nincs joga a projekthez | új token a Testmo-profilban; a `token_env` értéke |
| figyelmeztetés: „automation linking is disabled” | a Testmo-projektben ki van kapcsolva az összekötés | a projekt beállításaiban az „Automation linking” bekapcsolása |
| figyelmeztetés: a Testmóban még nincs teszt-leltár mappa | a `cases` példány még nem futott az `after_doc_sync`-en (vagy más a `folder_root`) — az első doc-sync előtt ez természetes | a `cases` példány az `after_doc_sync`-en, ugyanazzal a `folder_root`-tal |
| figyelmeztetés: egy `TI-<PREFIX>-NNNN`-nek több esete van a leltár-mappában | valaki kézzel is létrehozta | a fölösleges eset törlése a Testmóban (a plugin az elsőt frissíti) |
| `FAIL_FATAL`: a sablon nem létezik | a `template` neve nem egyezik a projekt egyik eset-sablonjával | a sablon neve a Testmo-projekt beállításaiból |
| `SKIPPED`: nincs JUnit-fájl | a futtatási tábla `Formátum` cellája nem `junit`, vagy a riport nem jött létre | a projekt futtatási táblája (`/as-project-setup`), a teszt-riportolás JUnit-tel |
| `FAIL_FATAL`: nincs futtató a CLI-hez | `uploader: cli`, de nincs podman / docker (vagy `npx` a `local`-hoz) | a futtató telepítése, vagy `uploader: rest` |

<a id="atlassian-setup"></a>

## Recept: Atlassian-bekötés

Ez a recept lépésenként köti be a projektet a céges Atlassian-környezetbe: a ciklus a munkáját Jirából kapja, a céges tudásbázist és a projekt dokumentumait Confluence-ből olvassa, a jegyeket a ciklus pontjain lépteti, a generált dokumentumokat pedig Confluence-be teszi közzé. Három plugin osztozik a feladaton: a tudásbázisban való **keresés** a gyári [`knowledge-base`](#knowledge-base) pluginnal megy (egy `mcp` típusú plugin: Atlassian MCP-szerver, a fejlesztő saját belépésével, token nélkül), a **Jira** a [`jira`](#jira), az **LLD élő olvasása** és a **közzététel** a [`confluence-docbridge`](#confluence-docbridge) két példányával (`design-input`, `doc-sync`; a `jira` és a `confluence-docbridge` REST, egy közös Atlassian API-tokennel).

**Üres projektben** ez a recept a projekt-beállítás előtt jön: a legelső `/as-project-setup` kérdésére („Akarsz előbb dokumentum-kezelő pluginokat beállítani?”) igennel válaszolsz, a 2–7. lépés a pluginok első futásában megy (a példányok a `./alespec plugin setup <kód>` paranccsal), és a beállítás második futása már az LLD-ből javasol ([fent](#empty-project)).

**1. A kód.** A három plugin egyike sem része az alap-telepítésnek; a kódjukat a keret repójából kell feltenni:

```bash
./install-plugin.sh jira confluence-docbridge knowledge-base --path <projekt>
```

**2. A `conventions.md` sorai.** `/as-project-setup references` — a referenciák interjúja az LLD helyét mindig kérdezi: ha az LLD Confluence-oldal, az `**LLD (Low Level Design):**` sorba az oldal URL-je kerül (például `https://<site>.atlassian.net/wiki/spaces/<KULCS>/pages/<id>/LLD`), és a `design-input` példány onnan olvassa — a HLD-sor ugyanígy. Mellette két Confluence-sort kérdez: a `**Céges tudásbázis:**` sort (a tudásbázis URL-je — Confluence-tér vagy -oldal, wiki, SharePoint-webhely —, egy mondattal, mire való: kódolási, komment- és API-standardok, tervezési szabályok) és a `**Generált dokumentumok a Confluence-ben:**` sort (a projekt Confluence-mappájának vagy szülőoldalának URL-je — a `confluence-docbridge` `doc-sync` példánya e mappa alatt tartja a saját mappáit —, például `https://<site>.atlassian.net/wiki/spaces/<KULCS>/folder/<id>`). Mindkettőre mondható `nincs — <indok>`; ilyenkor a `knowledge-base` csak a ciklushoz megadott oldalakat olvassa (a review-hoz `standard_pages` kell), a `doc-sync` példány pedig `FAIL_FATAL`. Ha ezek a pluginok be vannak állítva, a címek az ő válaszaik (`to-conventions.json`, [A pluginok saját sorai](#own-lines)): az interjú ezeket ajánlja, és az eltérő válasz a példányba is bekerül; ha a tér vagy a mappa költözik, a `./alespec plugin update <példány> --set conventions:<fajta>=<URL>` egyszerre írja át a példányt és a sort ([conventions.md](conventions.md)).

**3. Az Atlassian MCP-szerver (a Confluence olvasásához).** Claude Code-on a projekt gyökerében a `.mcp.json`-ba veszed fel az Atlassian MCP-szervert (távoli `http`-szerver, címe `https://mcp.atlassian.com/v2/mcp`; a régi `/v1/` címet kivezetik) a szerver saját leírása szerint (a többi platformon a saját MCP-beállításába: [Ágens-specifikus integráció](platform-integration.md#mcp-servers)), majd újraindítod a munkamenetet — a futó munkamenet az új szervert nem látja. Az első híváskor egyszer belépsz rajta a saját Atlassian-fiókoddal (OAuth): a jóváhagyó oldalon a cég site-ját választod; az olvasáshoz a Read és a Search jog elég. Token nem kell: a `.alespec-secrets/`-be és a configba semmi nem kerül. A szerver `.mcp.json`-beli neve (például `atlassian`) lesz a `knowledge-base` példány `server` beállítása. A belépés személyes, a CI-ben nincs meg — ezért a `knowledge-base` alapértéke `skip_in_ci: true`.

**4. Az Atlassian API-token (a két REST-pluginhoz).** A `jira` és a `confluence-docbridge` egy Atlassian Cloud API-tokennel és a fiók e-mail-címével hív (a token fiókhoz kötött, mindkét termékre jó). Az 5. és a 7. lépés példányainak beállításakor a `./alespec plugin setup` megkérdezi a változónevek azonosítóját: az első példánynál add meg az `ATLASSIAN`-t (ez az ajánlás) → `ATLASSIAN_USER` / `ATLASSIAN_TOKEN`; a többinél ugyanezt ajánlja, így minden `jira` és `confluence-docbridge` példány ezt az egy párt használja. Az első példány `check`-je üres sorként a `.alespec-secrets/local.env`-be írja őket, és te szerkesztőben egyszer beírod az értékeket. A configba csak a nevek kerülnek, az érték soha. Központi CI mellett a `jira` példányok tokenje és e-mail-címe a CI titok-tárába is kell, ugyanezeken a neveken ([A titkok](#secrets)) — a `confluence-docbridge` CI-ben sosem fut —; a `jira` léptető példányáé mindig, mert a PR körének előellenőrzése a `before_validate` miatt keresi.

**5. A `jira`: egy olvasó és egy léptető példány** (`./alespec plugin setup jira`). Az interjú első kérdése: a Jira csak a ciklusok forrása, vagy a plugin a jegyeket is léptesse — a második válaszra (Jira-tábla mellett ajánlott) mindkét alábbi példány elkészül, és a merge utáni Done-példány is (`transition: Done`, `after_merge`, `skip_in_ci: true`); az elsőre csak az olvasó.

- **Az olvasó** (`operation: read`, `issues_from: cycle-sources`) a `brainstorm_sources`-ra, a `cycle_open_sources`-ra és a `spec_sources`-ra kötve: az `/as-brainstorm` kérdéseire a megnevezett jegyekkel vagy JQL-kereséssel válaszol; a ciklusnyitáskor egy kulcsnál az epic gyerekeit vagy a hivatkozott jegyeket is beolvassa (`issues.json`, `issues.md`), a spec írásakor a story-k leírása a spec forrása.
- **A léptető** (`operation: transition`, `issues_from: cycle-sources`, `project_key`, `transition_map`): a beállítás a négy ciklus-szakasz státuszát egyenként kérdezi, az ideálissal és egy tartalékkal — `after_cycle_open` → `In Sdd Spec` (tartalék `In Progress`), `before_implement` → `In Sdd Impl` (`In Progress`), `before_validate` → `In Sdd Validate` (`In Progress`), `after_create_pr` → `In Human Review` (`In Review`, vagy egyik sem). A token beírása után a `check` jegytípusonként lekéri a projekt státuszait; ha egy hiányzik, megnevezi a hiányzót és az elérhetőket, és a hibás sorokat a `./alespec plugin update <példány>` írja át (egy epicnél a `skip_issue_types`). A kész config: [`jira` — a ciklus jegyeit léptető példány](#jira).

```json
{
  "plugin":   "jira",
  "enabled":  true,
  "run":      [ { "point": "brainstorm_sources", "priority": 20 },
                { "point": "cycle_open_sources", "priority": 10 },
                { "point": "spec_sources", "priority": 10 } ],
  "teardown": [],
  "plugin_settings": {
    "operation": "read", "issues_from": "cycle-sources",
    "base_url": "https://yourcompany.atlassian.net", "deployment": "cloud",
    "user_env": "ATLASSIAN_USER", "token_env": "ATLASSIAN_TOKEN"
  }
}
```

**6. A `knowledge-base`: a tudásbázis, a megadott oldalak és a review** (`./alespec plugin setup knowledge-base`; az eszközök neve a szerver eszköz-listájából). Egy példány elég: az alap-bekötése a brainstorm kérdés-pontja, az öt forrás-pont és a `validate_scan`, ezt a `./alespec plugin setup` ajánlja, és a fejlesztő elhagyhatja a pontokat, amelyekhez a tudásbázisban nincs anyag.

- **A forrás-pontokon** (`cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `implement_sources`) a címet a `**Céges tudásbázis:**` sorból veszi, és pontonként a fázishoz illő szabályokat keresi; a `cycle_open_sources`-on és a `spec_sources`-on a ciklushoz megadott oldalakat is olvassa (a `cycle-sources.md` *Megadott oldalak* táblája). A riport a `kb-sources.md`.
- **A `brainstorm_sources`-on** a tudásbázisból válaszol az `/as-brainstorm` kérdéseire (`kb-answer.md`).
- **A `validate_scan`-en** a ciklus változását a standardokhoz méri (a `standard_pages` oldalai, vagy a tudásbázisban keresve), az eltérés javítható tétel a javító hurokba. A review-hoz az `on_fatal: ask` keret-mező illik: ha a Confluence nem érhető el, a validálás nem áll meg, hanem kérdez.

A beállítás: `server: atlassian`, a `tools` a szerver keresés- és oldal-lekérés-eszköze (az Atlassian-szerveren `searchConfluence` és `getConfluenceContent`), `max_calls: 10`, `skip_in_ci: true`, és ha a fejlesztő ismeri, a standardok oldalai (`standard_pages`). Feladat-fájl nem kell; `instructions.md` csak a projekt saját fókuszához. A kész config: [`knowledge-base`](#knowledge-base).

**7. A `confluence-docbridge`: a `design-input` és a `doc-sync` példány** (`./alespec plugin setup confluence-docbridge`). Az interjú első kérdése, mire kell: a ciklus tervezési bemenete, dokumentum-szinkron, vagy mindkettő — ha az LLD Confluence-oldal, a mindkettőt ajánlja, és egymás után elkészül a két példány, közös titoknevekkel.

- **A `design-input`** a brainstorm kérdés-pontjára (`brainstorm_sources`: Confluence-keresés a kérdésre), a tervező forrás-pontokra (`project_setup_sources`, `cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`) és a `before_doc_sync`-re kötve az LLD- (és HLD-) sorban álló oldalt minden ponton frissen olvassa; a szövege a futás git elől rejtett `pages/` mappájába kerül, a commitolt nyom az oldal verziója. A `check` oldalanként lekéri a címet és a verziót.
- **A `doc-sync`** az `after_doc_sync`-en (50): az interjú megkérdezi, mit szinkronizáljon (a generált dokumentumokat — ajánlott — és/vagy a teszt-leltárt), a projekt Confluence-mappáját (a `conventions.md` sorába) és a `title_prefix`-et (a projekt nevét ajánlva); a mappa alatt a plugin a `<előtag> — docs-alespec-autogenerated` (és a `<előtag> — testinventory-alespec-autogenerated`) mappát tartja, minden ciklusban ugyanazt. A `check` lekéri a mappát (`401` / `403`: a token vagy a jog; `404`: hibás cím), és megmondja, melyik mappáját hozza létre az első futás.

A kész configok: [`confluence-docbridge`](#confluence-docbridge).

**8. Egy ciklus a bekötés után.**

- **`/as-brainstorm` (bármikor):** a repón kívüli tudást kívánó kérdés egyszerre megy mindhárom pluginhoz (`brainstorm_sources`): a `confluence-docbridge` a Confluence-ben keres, a `jira` olvasó a kérdésben megnevezett jegyeket olvassa vagy JQL-lel keres, a `knowledge-base` a tudásbázisból válaszol; a brainstorm a leleteket a forrásukkal a munkafájlba írja.
- **`/as-add-cycles` (01):** a ciklus nyitásakor a fázis elkéri a Jira-bemenetet (egy kulcs — például egy epicé —, kulcslista vagy `nincs`; a feladat szövegében álló kulcsot javasolja) és a megadott oldalakat (Confluence, wiki, SharePoint, …), és megírja a `cycle-sources.md`-t. A `cycle_open_sources`-on az olvasó `jira` bejárja az epic gyerekeit, a `design-input` élőben olvassa az LLD-oldalt (a ciklusok tervezésének alapja), a `knowledge-base` a tudásbázist és a megadott oldalakat olvassa; a talált anyag a roadmap-blokk *Források* sorába kerül. Az `after_cycle_open` a jegyeket `In Sdd Spec`-be lépteti.
- **`/as-write-spec` (02) és a tervek:** újabb oldalak adhatók (a fázis a `cycle-sources.md`-hez fűzi őket); a `spec_sources` riportjai (a story-k leírása, a tudásbázis üzleti szabályai, a megadott oldalak) a spec forrásai, a spec Források alszakasza megnevezi őket. A terv-írás (`plan_code_sources`, `plan_test_sources`) és a megvalósítás (`implement_sources`) ugyanígy a tudásbázis szabályait kapja; a spec és a tervek az LLD-t a `design-input` friss olvasásából kapják, és ha az oldal a ciklus közben új verziót kapott, egy `⚠` sor jelzi.
- **A jegyek a pontokkal haladnak:** `before_implement` → `In Sdd Impl`, `before_validate` → `In Sdd Validate`, `after_create_pr` → `In Human Review`. A kimaradt jegy (például egy epic) egy `⚠` sor a fázis záró üzenetében.
- **`/as-validate` (07):** a `validate_scan`-en a `knowledge-base` standard szerinti review-ja; az eltérést a javító hurok javítja.
- **`/as-doc-sync` (08):** a `before_doc_sync`-en a `design-input` az eltérés-vizsgálathoz újra olvassa az LLD-t; a zöld kapu után, az `after_doc_sync`-en a `doc-sync` példány a saját mappáiba teszi a `docs-generated/` fő dokumentumait (és ha be van kapcsolva, a leltár-összesítőket), a meglévő oldalakat helyben frissítve. Ha a Confluence nem érhető el, egy `⚠` sor jelzi, a pótlás `--only`-val megy.

Ha egy forrás kiesik, vagy az MCP-belépés lejárt, a fázis megkérdez: [Hibaelhárítás](troubleshooting.md).

## Lásd még

- [Minőségi kapuk, döntési napló és review](quality-gates.md) — a `validate_scan` pont a validálásban és a DoD;
- [Az önjavító hurkok](self-healing-loops.md) — hogyan lesz egy plugin-tételből javítási munka;
- [A ciklus artefaktumai](cycle-artifacts.md) — a pontok mappái a ciklus `test-report/` mappájában;
- [Központosított CI](centralized-ci.md) — az előellenőrzés, az `after_merge` és a Sonar a CI-ben;
- [Installáció](installation.md) — a keret telepítője, az alapból telepített pluginok és a plugin-alágensek;
- [Hibaelhárítás](troubleshooting.md) — ha egy plugin betöltése, öntesztje vagy válasza megáll.
