# A keret fejlesztése

Ez a dokumentum a keret **fejlesztőinek** szól: hogyan fejlődik maga az ale-spec, hol tart egy fejlesztési kör, és hogyan lesz belőle kiadás. A keretet *használó* projektnek nem kell — a felhasználói dokumentáció a `docs/` fában és a nyitólapokon (`README.md`, `README-HU.md`) él. Ez a fájl az `improvements/` mappában áll (a keret saját fejlesztői eszköztára, `improvements/README.md`), nem települ a célprojektbe, és egynyelvű (magyar).

## 1. A fejlesztési körök

A keret **fejlesztési körökben** bővül. Egy kör egy `improvements/improvement-cycles/improve-listNN.md` fájl (a pontosító körök `improve-listNN.M.md`, pl. `improve-list20.1.md`), mellette egy `-tasks.md` pipálólista (`improve-listNN-tasks.md`) és a validálás leletei (`improve-listNN-validation.md`). A kör a saját ágán fut: `improve-listNN` (a régebbi körök ága `feature/improve-listNN`). A sorszám: a következő fő sorszám a legnagyobb meglévő + 1; egy meglévő `N` kör pontosítása `N.M` (a következő szabad); mélyebb szint nincs (`improvement-gate.py next-number [--under N]`).

**A hibajavító út** ugyanazt a formátumot használja, rövidebben: `improvements/improvement-cycles/bugfix-<ÉÉÉÉ-HH-NN>-<slug>.md` + `-tasks.md`, ág `bugfix/<slug>`, ugyanaz a két gépi fejlécsor. Sorszámot nem kap; az állapot-táblában a „Hibajavítások” részben áll. Utána ugyanúgy validálás, végrehajtás és beolvasztás következik.

**Egy kör két szakasza: specifikáció, aztán végrehajtás — a váltás a Felhasználóé.**

1. **Specifikáció.** A lista fájlja írja le a kört: a mért állapotot, a döntéseket (`L<NN>-D<nn>`), a kérdéseket és a lezárásukat, a végrehajtási csomagokat, az elfogadási próbákat és a végrehajtási utasítást. Ebben a szakaszban **csak a lista és a `-tasks.md` íródik** — prompt, script, dokumentáció és telepítő nem, akkor sem, ha a javítás egysoros. Mérni szabad (és kell): `grep`, scriptek, próba-projekt egy scratch-mappában.
2. **Végrehajtás.** Csak validálás után (a független `improvement-validator` ágens ellenőrzése, a leletek átvezetve, `docs: improve-listNN — validálva…` commit) és a Felhasználó kifejezett jelére indul, és a lista végrehajtási utasítása szerint fut (a sorrend, a csomagonkénti commit, a próbák, a megállás esetei). A `-tasks.md` pipái, a lista naplója és az utolsó csomag-commit a folytatás horgonya egy megszakadás után.

**A meta-prompt** (`improvements/meta-improve-prompts.md`) a kör tudásbázisa, amit a fejlesztői skillek beolvasnak (5. szakasz): leírja a workflow-t, a prompt-fájlokat, a scripteket, a tervezési elveket és a körök tartalmi összefoglalóját. A körök **állapotát** nem ő tartja nyilván, hanem az állapot-tábla (3. szakasz).

**A körök egyik forrása: a projektekből érkező ale-spec hibajelentések.** Amikor a keret egy projektben elakad, a `/as-report-alespec-issue` elemzést ír, és a projekt beállítása szerint (alapból) issue-ként küldi a keret repójába, `alespec-issue`, `project:<kód>` és `reported` címkével (a hiányzó címkét a küldés létrehozza; assignee és milestone szándékosan nincs). **Az issue életútja címkékkel:** `reported` (bejelentve) → `in-progress` (egy kör felvette; a felvevő skill a `reported`-et leveszi) → lezárva (`completed` a beolvasztáskor, vagy `not planned`). **A karbantartó egyszeri beállítása:** a GitHub Project → *Workflows* → *Auto-add to project* → repó `berkiadamalerant/ale-spec`, szűrő `is:issue label:reported` — így minden bejelentés a Projectbe kerül, a keret Project-API-t nem hív (a tokenje a felhasználói Projectet nem is éri el). Egy kör felvételekor ezek az issue-k a bemenet részei; a jelentés fejléce rögzíti, melyik keret-verzióval készült (ág, commit, címke) — a felvételkor ezt a mai `main`-nel kell összevetni, mert a leírt viselkedés azóta megváltozhatott.

**A lezárt kör a múlt.** Egy lezárt kör fájljához nem nyúlunk — sem a listájához, sem a `-tasks.md`-jéhez; egy új kör felülírhatja, amit a régi épített, de a régi fájl azt rögzíti, ami akkor történt.

**Kötelező ellenőrzések minden commit előtt** (a repó gyökeréből):

| ellenőrzés | parancs | mit őriz |
|---|---|---|
| a két prompt-nyelvi fa paritása | `python3 prompts/scripts/lang-parity-check.py` és `… --strict` | a `-hu` és az `-en` fa szerkezete azonos; a `descriptions.json` és az `argument-hints.json` kulcskészlete mindkét nyelven a skillek (és a leírásnál a subagentek) neve |
| a dokumentáció fája | `python3 prompts/scripts/docs-tree-check.py` | a `docs/hu` ↔ `docs/en` paritás, a linkek, a nyitólapok mérete; a doksi-példák script-hívásai a scriptekhez mérve — minden `--kapcsoló` létezik a hívott scriptben, minden `AS_*` változót olvas egy script (`DG10`); nincs számozott címsor (`DG11`); szabály-azonosító csak a `troubleshooting.md` szójegyzékében áll (`DG12`); a négy oldaltábla (a két oldalindex és a két nyitólap) oldal-sorrendje egyezik (`DG13`); a `plugins.md` pont-referenciája (`point-reference`) a pont-katalógus minden pontját sorolja, a katalógus sorrendjében, kitöltött oszlopokkal, katalóguson kívüli név nélkül (`DG14`) |
| a termék szövege | `python3 prompts/scripts/product-text-check.py --check` | a termékben nincs belső hivatkozás (kör, döntés-azonosító, meta-prompt); nincs korábbi projektből való ügyfél-azonosító név (`PT11`: a tiltott szavak és szópárok `sha256`-a, a név maga nem áll a repóban); a skill-leírás legfeljebb 150 karakter (`PT12`) |
| a quick-flow mérete | telepítés egy scratch-projektbe (`./install.sh --platform claude --prompt-lang <hu\|en> --project-lang <hu\|en> --path <scratch> --force --sdd-mode isolated`), majd `wc -l <scratch>/.claude/skills/as-quick-flow/SKILL.md` | a telepített `as-quick-flow` legfeljebb **445 sor**, mindkét nyelven |
| az állapot-tábla | `python3 improvements/scripts/improvement-status.py --check` | az `improvements/improvement-status.md` naprakész (3. szakasz) |
| a keret tesztjei | csomagonként a tokenmentes szintek (`python3 tests/run-framework-test.py --type auto --level 0` …), a kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/<lista>.md` — a terv típusa szerint: `auto` = T0 + T1 + T1′, `e2e` = ugyanez + a végigfutás (csak kérésre) | a telepítés minden platformon és nyelvpáron, a telepítők és a scriptek ágai; `e2e`-nél egy teljes fejlesztési ciklus a `claude`-dal (6. szakasz); piros futással a kör nem zárható le |

**A sorrend kapui** (a fejlesztői skillek futtatják, kézzel is hívhatók): `python3 improvements/scripts/improvement-gate.py can-implement <lista>` — a végrehajtás csak `Végrehajtásra kész` listán indul, ha a lista és a `-tasks.md` a validáló commit óta nem változott, és nincs nyitott kérdés (megszakadás után `Végrehajtás alatt` mellett is, ha azóta csak a pipák, az `Állapot:` sor és a Napló új sorai változtak); `… can-merge <lista>` — `Végrehajtás kész`, a Végrehajtás szakasz teljesen pipálva, a tábla naprakész, és a `tests/results/` alatt van egy, a terv típusa szerinti zöld keret-teszt futás erre a listára (`type: e2e` tervnél a végigfutással), amelynek commitja az ág csúcsának őse (vagy maga a csúcs), azóta csak a kör saját fájljai változtak (a lista, a `-tasks.md`, az állapot-tábla), és a futáskor a munkafa tiszta volt, vagy csak ezek voltak piszkosak (6.5).

## 2. A kör státusza

Minden lista fejlécének első két sora gépileg olvasható:

```markdown
> **Állapot:** `<érték>` (<dátum>) — <szabad megjegyzés>
> **Branch:** `<ág>`
```

A dátum `ÉÉÉÉ-HH-NN` alakú, a megjegyzés rövid (egy félmondat — az állapot-tábla megjegyzés-oszlopába kerül). Az érték öt közül egy, ebben a sorrendben:

| érték | mikor írja át a kör |
|---|---|
| `Specifikáció alatt` | a kör felvételekor |
| `Végrehajtásra kész` | a specifikáció lezárásakor |
| `Végrehajtás alatt` | a végrehajtás első commitjában |
| `Végrehajtás kész` | a végrehajtás záró commitjában |
| `Master merge kész` | a `main`-be olvasztás commitjában |

A státuszt **a kör maga** írja át, amikor állapotot vált — és ugyanabban a commitban újragenerálja az állapot-táblát. **A release nem státusz:** hogy egy kör melyik kiadásba került, azt a git címkéi mondják meg (4. szakasz).

## 3. Az állapot-tábla: `improvements/improvement-status.md`

Egy táblában mutatja, melyik kör hol tart. **Generált fájl, kézzel nem szerkesztjük;** írója az `improvements/scripts/improvement-status.py` (repó-karbantartó eszköz, nem települ). A listákat az `improvements/improvement-cycles/` mappából olvassa; a hibajavításokat (`bugfix-<dátum>-<slug>.md`) a tábla alatti „Hibajavítások” rész mutatja, dátum szerint — ha nincs egy sem, a rész nem jelenik meg.

| oszlop | honnan jön |
|---|---|
| kör, cím | a lista fájlneve és első címsora |
| státusz | a fejléc `Állapot:` sora — régi, szabad szövegű fejlécnél a történeti tábla (`improvements/improvement-history.json`) |
| branch | a fejléc `Branch:` sora, vagy a történeti tábla |
| kezdet | a lista fájlját létrehozó commit dátuma (áthelyezésen át követve, `git log --follow`); `—`, ha a fájl a git-történet kezdete (az init commit) előtt keletkezett |
| merge | csak `Master merge kész` státusznál: az első `main`-commit, amely a kör ágának csúcsát tartalmazza; *(git-kezdet)*, ha a kör a git-történet előtt zárult |
| release | az első `v*` címke, amely a merge commitot tartalmazza; `—`, ha a kör még kiadatlan |
| megjegyzés | a fejléc szabad megjegyzése |

**A történeti tábla** a régi körökhöz kell, amelyek fejléce még szabad szövegű, és amelyek fájljához nem nyúlunk. Nem nő: új kör mindig gépileg olvasható fejléccel indul, és az új alakú fejléc felülírja a történeti sort.

**Generálás és ellenőrzés:**

- `python3 improvements/scripts/improvement-status.py` — újragenerálja a táblát;
- `… --check` — `exit 1`, ha a fájl eltér attól, amit most generálna (a tábla nem tartalmaz időbélyeget, ezért csak tartalmi eltérésre bukik); minden kör-commit előtt fut;
- `… --stdout` — a tábla a kimenetre, írás nélkül.

**Figyelmeztetések** (a kilépő kódot nem érintik — elavult fejlécre utalnak): a fejléc `Master merge kész`, de az ág csúcsa nincs a `main`-ben; a fejléc `Végrehajtásra kész`, de a `-tasks.md` végrehajtási szakaszában már van pipa; a fejléc `Végrehajtás alatt`, de a végrehajtási szakasz minden tétele pipált.

**A merge után újra kell generálni.** A merge-oszlop a merge commitra mutat, amely a saját tartalmát nem ismerheti: a `main`-be olvasztás után a táblát újragenerálod, és egy külön commitban (`chore: improvement-status`) a `main`-re teszed. Ez a beolvasztás része.

## 4. Verziók és kiadás

- **A release** egy `v<MAJOR>.<MINOR>.<PATCH>` címke a `main`-en (pl. `v0.19.0`, `v0.20.0`). A címkét a Felhasználó teszi fel, vagy a kérésére az ágens, a GitHub-release-szel együtt (a menet és a token helye az `improvements/meta-improve-prompts.md` „GitHub-release” bekezdésében; a skill: `/asdev-merge-and-release`); a scriptek nem címkéznek, csak olvasnak.
- **A kiadási jegyzet kötelező „Javított issue-k” szakasza** sorolja, mely bejelentett issue-k javultak a kiadásban: a forrása az `python3 improvements/scripts/improvement-gate.py release-issues <előző-címke>` — az előző címke óta beolvasztott körök (a merge commitjuk az `<előző-címke>..main` tartományban, az állapot-tábla merge-felismerésével) `Forrás:` sorának issue-URL-jei, soronként `<URL>\t<lista>`. Issue-nként egy sor: `#<szám>` link, a cím, a projekt kódja (a `project:` címkéből), melyik kör javította, egy félmondat a javításról (részleges javításnál kimondva); issue nélkül egy mondat, hogy nincs; az angol összefoglaló végén `Fixed issues: #…` (vagy `none`). A jegyzetet az `/asdev-merge-and-release` írja, a megerősítéskor ez a szakasz is látszik.
- **Az állapot-tábla release-oszlopa** az első címke, amely a kör merge commitját tartalmazza — a beolvasztott, de még címkézetlen kör ott `—`. Hogy egy beolvasztott kör melyik kiadásba kerül, a következő címkén múlik.
- **A telepítő a forrás verzióját és a keret fájllistáját a célprojektbe írja:** platformonként egy `alespec-install.json` (`"schema": 2`) a platform mappájában (`.claude/`, `.cursor/`, `.codex/`, `.agents/`, `.github/`) — a kiírt keretfájlok listája sha256-tal (`files`; ebből látja az újratelepítés a helyben módosított, az ütköző és a megszűnt fájlt, és ebből dolgozik az `--uninstall`), a forrás címe (`source_url`), ága, commitja, `dirty`-je és a verziója: kiadás-címkén álló, tiszta forrásnál a címke (`v1.0.0`), minden más telepítésnél snapshot a legközelebbi kiadáshoz mérve (`v1.0.0-27-g350e898`, `snapshot: true`); git nélküli forrásnál (zip) a gyökér `VERSION` fájljából, amelyet a `git archive` és a GitHub zip-letöltése tölt ki (`.gitattributes` `export-subst`, `$Format:%(describe)$`; külön kiadási lépés nincs), kitöltetlenül `unknown`. A célprojektben az `/as-version` (`alespec-version.py`) ezt mutatja egy sorban (a `--verify` a telepített keretfájlokat a fájllistához méri, a `--check` újabb kiadást keres a forrás repójában), a ciklus mappájának `ale-spec.version` fájlja pedig rögzíti, melyik verzióval készült a ciklus (fázisonként, csak ha a verzió változott).
- **A záró üzenetek dokumentáció-linkje** is a telepített verzióhoz kötődik: a telepítő a `<doc:…>` / `<doc-link:…>` tokeneket a forrás címkéjére (címke nélkül a commit SHA-jára) mutató URL-re oldja fel. Új záró vagy folytató üzenetnél a linket is meg kell adni — a parancs **elé** (a sorrend: commit → link → `/clear` → parancs) —, és a cél-horgonynak mindkét nyelven léteznie kell — a `docs-tree-check.py` (`DG7`, `DG8`) ezt őrzi. A telepítő ugyanezekből a tokenekből (és a `skills-and-agents` oldal skill-horgonyaiból) generálja a `phase-close.py` link-tábláját (`phase-close-links.json`), így a záró üzenet farka is egy forrásból kapja a linket.
- **Ezért kell a branch akkor is, ha egy kör ágáról telepítesz** (`improve-listNN`): a verziószám önmagában félrevezetne, a sor ilyenkor `ale-spec improve-listNN @ <sha>` alakú. És **ezért érdemes kiadás előtt címkézni:** a címke a keret egy rögzített, hivatkozható állapota — a telepített projektek ezt a nevet látják.

## 5. A kör menete a fejlesztői skillekkel

A kört nyolc **fejlesztői skill** vezeti (az `asdev-brainstorm` a kör előtt, beszélgetésre) (csak Claude Code, csak magyarul, mindig Opus 5.5-tel). A forrásuk az `improvements/improvement-prompts/skills/asdev-*/SKILL.md`, a közös szabályaik az `improvements/improvement-prompts/asdev-common.md`; a kör szabályait a meta-promptból olvassák, nem másolják.

```
  /asdev-create-improvement-spec ─┐
  /asdev-create-plugin ───────────┤
  /asdev-report-bug ──────────────┼─→ /asdev-validate-improvement ─→ /clear ─→ /asdev-impl-improvement-from-spec ─→ /asdev-merge-and-release
  /asdev-create-spec-from-issue ──┘

  /asdev-brainstorm — bármikor, a kör előtt; ha kör lesz belőle: /asdev-create-improvement-spec brainstorm: NN
```

| skill | mit csinál | státusz utána | commit |
|---|---|---|---|
| `asdev-brainstorm` | beszélgetés a keretről (ötletelés, kérdés, egy lehetséges kör feltárása) a forrásból, `fájl:sor`-ral; egy kérdés körönként, 2–3 alternatíva a „nem csináljuk”-kal, ajánlással; csak a gitignore-olt munkafájl (`improvements/brainstorm/NN-<slug>.md`, folytatás: `/asdev-brainstorm NN`); ha kör lesz belőle, kész `/asdev-create-improvement-spec` parancs | — | nincs |
| `asdev-create-improvement-spec` | `main` frissítése, sorszám-ajánlat (`next-number`), (`brainstorm: NN`-nél a munkafájl a kiinduló bemenet), ág, lista + `-tasks.md` a Dokumentáció és a Tesztelés (6.1, a `framework-test` blokk — `type: auto`, `e2e` csak kérésre — és a `--dry-run` kimenete) szakasszal | `Specifikáció alatt` | `docs: improve-listNN — felvétel` |
| `asdev-create-plugin` | új gyári plugin: egy kör felvétele plugin-szabásra (mint a `create`, a plugin kérdéseivel: név, pont, a négy státusz, a stabil `id`, a `check`, a `plugin_settings`, a titkok nevei); csak `command` típus — egy `mcp` / `agent` igény a gyári plugin példánya; a végrehajtás a skill `templates/`-éből dolgozik | `Specifikáció alatt` | `docs: improve-listNN — felvétel` |
| `asdev-report-bug` | a hiba adatai, reprodukálás a mai `main`-en, `bugfix/<slug>` ág, javítási lista | `Specifikáció alatt` | `docs: bugfix-<slug> — felvétel` |
| `asdev-create-spec-from-issue` | ugyanez egy GitHub-issue-ból vagy issue-fájlból; a jelentés verziója a mai `main`-nel összevetve; megerősítés után az issue címkéi (`alespec-issue`, `project:<kód>`, `phase:…`, `platform:…`, a script színeivel) a fejléc-táblából, az `in-progress` címke (a `reported` le) és egy „felvéve” komment; a nem releváns issue zárása `not planned` okkal (a `reported` le); a lista fejlécében a `Forrás:` sor | `Specifikáció alatt` | `docs: bugfix-<slug> — felvétel` |
| `asdev-validate-improvement` | az `improvement-validator` ágens (friss kontextus, csak olvas és mér, a leleteit a `-validation.md`-be írja); a javítható leletek javítva, a többi kérdés; záráskor `/clear` ajánlás | `Végrehajtásra kész` | `docs: improve-listNN — validálva, Végrehajtásra kész` |
| `asdev-impl-improvement-from-spec` | `can-implement` kapu, csomagonként végrehajtás, pipa, commit; a kör végén a keret-teszt a kör tervével, a terv típusa szerint (a futás azonosítója, `e2e`-nél a költsége és az ismételt lépések a Naplóba; piros futással megáll); nem áll meg, amíg kész nincs, vagy döntés nem kell | `Végrehajtás alatt` → `Végrehajtás kész` | csomagonként egy |
| `asdev-merge-and-release` | `can-merge` kapu (a terv típusa szerinti zöld keret-teszt futást is kér), merge a `main`-be, `chore: improvement-status`; a lista `Forrás:` sorának issue-i (`improvement-gate.py issues`) megerősítés után `completed` okkal zárva, kommenttel (merge-SHA), az `in-progress` címke le; kérésre kiadás (utána a lezárt issue-kon egy komment a verzióval) verziószám-ajánlással (törő változás → `A`, új képesség → `B`, javítás → `C`) | `Master merge kész` | merge + `chore` |

A specifikáló skillek (`create`, `create-plugin`, `report-bug`, `from-issue`, `validate`) csak a kör fájljait (lista, `-tasks.md`, `-validation.md`) és az állapot-táblát írják. Push és GitHub-hívás csak az `asdev-merge-and-release` (az issue-k zárása, a kiadás), az `asdev-create-spec-from-issue` és — ha a kör forrása GitHub-issue — az `asdev-create-improvement-spec` (`in-progress` címke — a `reported` le — és komment) dolga, mindig külön megerősítéssel; a GitHub-hívás előtt a skill a token lejáratát is ellenőrzi (7 napon belül figyelmeztet, `401`-nél megáll).

**Telepítés:** `improvements/install.sh` (szimbolikus link; `--copy` másol, `--force` idegen, azonos nevű fájlt is felülír) a repó `.claude/skills/` és `.claude/agents/` mappájába, és a munkamenet modelljét a `.claude/settings.local.json`-ba írja (`"model": "claude-opus-5-5"`). A skillek csak kézi `/asdev-…` hívásra futnak, és minden lépés előtt ellenőrzik a saját modelljüket — ha nem Opus 5.5, megállnak, és a `/model claude-opus-5-5` parancsot ajánlják. A részletek: `improvements/README.md`.

## 6. A keret tesztjei

A keret saját tesztkészlete (`tests/`) a `prompts/` és a telepítők változásait védi, egy belépési ponttal, helyben: a telepítés minden platformon és nyelvpáron, az `install.sh` és az `install.ps1` minden ága, a keret scriptjeinek ágai — tokenmentesen —, és kérésre egy teljes fejlesztési ciklus a `claude` CLI-vel, a futás idejére épített eldobható projektben. A felhasználói dokumentációtól független; nem települ.

*Miért ez az alak:* a korábbi készlet minden skillt minden platformon végigfuttatott (külön rétegben a betöltést és a viselkedést); egy teljes `claude`-os lánc Opusszal 15–16 USD és fél óra volt, a teljes mátrix egy futása 38 perc becslés mellett is több platform kvótáját fogyasztotta — ez nem tartható fenn (a Felhasználó döntése, 2026-10-19). A platformok közti különbség a telepítésben él, ezt a T0/T1 tokenmentesen méri; a skillek viselkedését egyetlen, olcsó modellel futó végigfutás méri.

### 6.1 A rétegek

| réteg | mit vizsgál | eszköz | költség |
|---|---|---|---|
| **T0** — telepítés | a mátrix minden kombinációja friss mappába települ; a skillek és subagentek fája, frontmatterje platformonként, kibontatlan marker/token, a hivatkozott scriptek, a `lang-keys.json` nyelve, a `.ci/` a centralizált módban, a `.alespec-*` README-k; a referencia-jegyzékhez mért eltérés (`tests/golden/manifest.txt`); a script-üzenetek a nyelvi táblában (`T0/static/script-messages`); a telepítők régi shelleken (`T0/static/shell-compat`: bash 4-es elem nincs az `install.sh`-ban, a `.ps1` ASCII vagy BOM-os, PowerShell 7-es szintaxis nélkül, és a Windows PowerShell 5.1 olvasási útján sem csúszik el); a keret scriptjeinek ágai eldobható git-tárolóban (`T0/scripts/<script>/<eset>`, `tests/lib/t0scripts.py`: a kilépő kód, és megállásnál a javaslat és a parancs; a kész ciklust kérő esetek adata a `tests/t0-data/`-ban); a validált és a commitolt kód láncának garanciái (`T0/scripts/fingerprint-chain/<eset>`, `tests/lib/t0chain.py`: 21 forgatókönyv és 100 rögzített magú véletlen műveletsor, 6.7); a végigfutás lépés-ismétlése egy hamis `claude`-dal, token nélkül (`T0/e2e-retry/<eset>`, `tests/lib/t0.py`: első kísérlet piros → a második zöld; kétszer piros → a lépés és a futás piros; elfogyott ismétlési keret → nincs ismétlés); a teljesség (`T0/completeness`) | Python | ~7 perc, token nélkül (ebből a lánc ~5) |
| **T1** — `install.sh` | minden kapcsoló jó és hibás értékkel, minden hibaüzenet, az interaktív menük, az ütközések; a centralizált telepítéseken a `.ci/ci-run-skill.sh --selftest`; a CI-scriptek determinisztikus esetei; az interaktív esetek még egyszer bash 3.2 alatt (a macOS gyári bash-e, `T1/bash32/*`); a telepítő felülete angol — az őr minden telepítő-futás kimenetén magyar ékezetes betűt keres, találatnál az eset bukik (`helpers.bash`: a `$INSTALL` csomagolója és a `teardown`) | `bats` (`tests/bats/install.bats`); a bash 3.2 `podman`-konténerben (`tests/Containerfile.bash32`) | ~1,5 perc, token nélkül |
| **T1′** — `install.ps1` | a T1 esetei azonos azonosítókkal, és az egyezés: a `.ps1` és a `.sh` bájtra azonos fát ad; a `.ps1` a Windows PowerShell 5.1 olvasási útján dekódolva hiba nélkül értelmezhető (`T1p/ps51-read`; valódi 5.1 a tesztgépen nem fut); ugyanaz az őr a kimeneten (az `Invoke-Install`-ban) | Pester `podman`-konténerben (`tests/Containerfile`, rögzített image) | ~5 perc, token nélkül |
| **E2E** — végigfutás | egy fejlesztési ciklus a `claude` CLI-vel, hét ággal (6.6), a keret kapuival és az elvárt artefaktumokkal ellenőrizve (nem a szövegre); minden hívás modellje a CLI eseményeiből mérve | a `claude` CLI, `gh`-csonk (`tests/tools/gh`), csupasz helyi távoli | ~20 perc, legfeljebb 2,30 USD, egy lépés ismétlésére további legfeljebb 1 USD (6.4) |

A mátrix (csak a T0 és a T1): platform × prompt-nyelv × projekt-nyelv × (izolált + CI-ágensek) — ma 6 × 2 × 2 × 6 = **144**; a futtató az `install.sh` és az `install-helper.py` listáiból számolja. A végigfutás egy nyelvpáron fut (alapból `hu-hu`, `--lang en`-nel `en-en`); a két nyelv paritását a T0 és a `lang-parity-check.py` őrzi. A többi platform (`codex`, `agy`, `cursor`, `copilot`) és a CI-ágensek viselkedését a készlet nem futtatja — a telepítésüket a T0/T1 méri.

### 6.2 Futtatás

```bash
python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/<lista>.md   # a kör végén, a terv típusa szerint
python3 tests/run-framework-test.py --auto --dry-run --plan <lista>                           # a rétegek, a lánc és a becslés
python3 tests/run-framework-test.py --type auto           # T0 + T1 + T1′ (tokenmentes)
python3 tests/run-framework-test.py --type e2e [--lang en] # ugyanez + a végigfutás
python3 tests/run-framework-test.py --type auto --level 0 --accept                            # a referencia-jegyzék elfogadása
TESTMO_TOKEN="$(sed -n 's/^TESTMO_TOKEN=//p' secrets/testmo-api-key)" python3 tests/run-framework-test.py --testmo-live   # az élő Testmo-ág (6.6)
```

**A tesztek a valódi repóba nem írnak:** a telepítő `--path`-szel nem írja a `history`-t (csak az interaktívan megadott célmappa kerül bele), a T0 referencia-összevetése a régi állapotot `git archive`-ból bontja ki, worktree-regisztráció nélkül; a bats és a Pester forrásmásolatból telepít; a végigfutás a projektjét egy ideiglenes mappában építi.

A `--type` kézi futtatás — ember is indíthatja, például kiadás előtt vagy egy gyanús hiba után. A szűkítő kapcsolók (`--level 0|1|1p|e2e`; `--skill` — a végigfutás lépései: a megnevezett skill az őseivel; `--model` — a végigfutás modellje Haiku helyett, diagnózishoz; `--prompt-lang`, `--project-lang` — a T0/T1 mátrixa) csak a tesztkészlet fejlesztéséhez valók; ilyenkor a futás típusa `dev`, és a kör lezárásához nem számít.

**Kell hozzá:** `bats`, `podman` (a `pwsh` és a bash 3.2 mindig konténerből fut; `podman` vagy image nélkül a T1′ és a `T1/bash32/*` `fail`), `git`, `python3`, és a végigfutáshoz a `claude` CLI hitelesítve. Hiányzó CLI vagy hitelesítés → indokolt `skip`, ami felmentés nélkül piros. A végigfutás `claude -p … --dangerously-skip-permissions` hívásait egy olyan munkamenet, amely az ágens parancsait engedélyezteti, nem indíthatja magától — ilyenkor a Felhasználó futtatja.

### 6.3 A kör terve

A lista `### 6.1 Tesztelés` alszakaszában egy kötött alakú blokk áll, mellette a szöveges indoklással:

````markdown
```framework-test
type: auto          # auto = T0 + T1 + T1′ (tokenmentes) | e2e = ugyanez + a végigfutás
skip_exemptions: [] # név és indok — felmentés nélkül minden skip piros
```
````

A kör alapból `type: auto`-val zár; a `type: e2e` **csak a Felhasználó kérésére** kerül a tervbe, mert a végigfutás tokenbe kerül (a Felhasználó döntése, 2026-10-19). A hatókör nem fájlfüggő: a terv típusa dönt. A futtató `--plan`-nel kapja, vagy a branch nevéből keresi (`improve-listNN[.M]` → a lista, `bugfix/<slug>` → a `bugfix-*-<slug>.md`). Hiányzó vagy hibás blokk `fail`; a fájlfüggő hatókör régi kulcsait (pl. `paths`, `extra`) a futtató figyelmeztetéssel tűri és figyelmen kívül hagyja; egy régi típus hiba. A kör zárásakor a terv kötelező; a `--type`-os kézi futtatás terv nélkül is érvényes (a `summary.json` terv-útja `null`).

### 6.4 Idő, ütemezés, költség

Egy futás **legfeljebb 60 perc**: a határidő nem kapcsolható ki és nem emelhető; a túllépés `fail`, a le nem futott esetek listájával. A helyi rétegek (T0, T1, T1′) a gép magjain párhuzamosan futnak (`config.LOCAL_PARALLELISM`), esetenkénti időkorláttal (`config.CASE_TIMEOUT`), minden eset saját ideiglenes másolatban. A végigfutás külön sorban fut: a fő lánc sorban, a 2–4., a 6. és a 7. ág a közös pontjáról párhuzamosan; egy lépés időkorlátja 15 perc (`config.E2E_STEP_TIMEOUT`), a hívás ismert átmeneti hibára (`No route to host`, `overloaded`, `status 5xx` …) szünettel megismétlődik. **A lépés-ismétlés:** egy lépés, amelynek hívása lefutott, de az ellenőrzése piros, **egyszer** újra fut, a lépés előtt készült másolatról visszaállítva (6.6); ha a második kísérlet is piros, a lépés és a futás piros — egy determinisztikus regresszió így piros marad. Nem ismétlődik az előkészítés bukása, a keret elfogyása, a `skip` és az időtúllépés. A futtató a korábbi futásidőkből (`tests/results/case-times.json`; a végigfutásnál a lánc kritikus útja) indulás előtt becsül.

**A modell:** a fő munkamenet `claude -p … --model haiku --effort low`, a subagentek frontmatterét a futtató az eldobható projektben a telepítés után `model: haiku`-ra és `effort: low`-ra írja (a termék `models.json`-ja nem változik). A tényleges modellt a futtató a CLI eseményeiből (`system`, minden `assistant` — a subagenteké is —, a `result` `modelUsage`-e) olvassa ki, és **bukik**, ha bármelyik hívás modellje nem pontosan `claude-haiku-5-5` (egy átíratlan `claude-haiku-4-5-20251001` is bukás; `config.E2E_MODEL_ID`). Ha egy lépés Haikuval a második kísérletben is piros, a futás piros — az ismétlés ugyanazzal a modellel megy, nagyobb modellre nem vált; a diagnózishoz a `--model <alias>` kapcsoló van (`dev` futás). A CLI a subagent-frontmatter `effort:` értékét tartja (mérve, 2026-10-19: a subagent-átiratban `effort: low`).

**A költségkeret:** legfeljebb **2,30 USD a teljes végigfutásra** (`config.E2E_BUDGET_USD`; a Felhasználó döntése, 2026-10-19 — a 2 USD-s keret a hetedik, segédkód-ággal 2,30 USD-re nőtt, 2026-11-26), lépésenkénti keret nincs; a lépés-ismétlések egy **külön, legfeljebb 1 USD-s** keretből mennek (`config.E2E_RETRY_BUDGET_USD`; a Felhasználó döntése, 2026-11-20) — egy futás így legfeljebb 3,30 USD. A futtató a lépések `total_cost_usd`-jét keretenként összesíti, és minden hívásnak a saját keretének maradékát adja `--max-budget-usd`-ként (a párhuzamos lépések között egyenlően osztva); ha a fő keret elfogy, a futás piros („a költségkeret elfogyott: <összeg> / 2,30 USD”), a le nem futott lépések listájával; ha az ismétlési keret fogy el, az ismétlés nem indul, a lépés piros marad. A `summary.md` lépésenként és összesítve mutatja a költséget és az időt; az összesen sor a futás teljes költségét adja, mellette az ismétlések részét és a két keretet.

**Az élő Testmo-ág** (`--testmo-live`, 6.6) ugyanezt a két keretet kapja; a lánca a fő lánc `00`–`07`-ig tartó része, becsült költsége a végigfutás mért árának nagyjából fele (a lépésenkénti mért értékek alább), plusz a Testmo-hívások (a labor-példányon díjmentesek).

Mért értékek (2026-10-19, `hu-hu`; a T0 a lánc-esetekkel 2026-10-22 óta ~7 perc): T0 ~1,5 perc, T1 ~1,2 perc, T1′ ~5 perc; a végigfutás 20 esete 17,4 perc falióra alatt, **1,59 USD** — a drága lépések a hurkos `07-validate` (0,52), a `05-analyze` (0,28) és a `validate-quick-flow` (0,24). Ugyanez a lánc Opusszal (a korábban tárolt kiinduló állapotok előállítása) 15–16 USD és ~30 perc volt.

### 6.5 Az eredmény és a kör lezárása

Egy futás eredménye `tests/results/<UTC>-<típus>/` (a `latest` szimbolikus link a legutóbbira; a mappa gitignore-olt): `summary.json` (futás-azonosító, git-commit, a munkafa piszkos fájljai — `dirty` —, típus, terv, rétegek, esetenként `pass`/`fail`/`skip`, időtartam, napló), `summary.md` (emberi összefoglaló, a végigfutás költség-táblájával — az ismételt lépés jelölve, a kísérletek számával és költségével, alatta az „ismételt lépések” sora; a `summary.json`-ban a lépés `details`-ének `attempts` listája) és esetenként egy napló (`cases/<id>.log`; a végigfutásnál a CLI teljes eseményfolyamával, bukásnál a munkaterület megmarad, az útja a naplóban; a 30 percnél régebbi megtartott munkamappákat — `alespec-ft-*`, `alespec-e2e-*` — a következő futás induláskor törli). A futás típusa az, amit ténylegesen futtatott: `auto`, `e2e`, szűkítve `dev`. Minden eset `pass`, `fail` vagy `skip`; a `skip` csak a terv `skip_exemptions` listájában megnevezve, indokkal nem piros.

**A referencia-jegyzék** (`tests/golden/manifest.txt`) a 144 telepítés fájljainak hash-e. Egy szándékolt változás után `--type auto --level 0 --accept` írja újra; az `accept.md` összesíti a változott kombinációkat, és a kör Naplója megnevezi, mi magyarázza az eltérést.

**A kör végén** a végrehajtó skill a `--auto --plan <lista>` futást indítja; az eredmény azonosítója és a futott rétegek — a végigfutásnál a költség, az idő és az ismételt lépések (melyik lépés, a két kísérlet költsége) is — a kör Naplójába kerülnek; piros futással a kör nem zárható le. A `can-merge` kapu a **terv típusa szerinti** zöld futást kér erre a listára (`type: e2e` tervnél `e2e` futást, `type: auto`-nál `auto`-t vagy `e2e`-t; a típust a lista mai blokkjából olvassa), amelynek commitja az ág csúcsának őse, azóta csak a kör saját fájljai változtak, és a futáskor a munkafa tiszta volt (vagy csak a kör fájljai voltak piszkosak) — más fájl változása új futást kér. A `tests/results/` gitignore-olt, ezért a `can-merge` azon a gépen és klónban fut, ahol a végrehajtás.

### 6.6 A végigfutás

**A környezet a futás idejére épül, semmi nincs tárolva:** egy ideiglenes mappában a `tests/fixture/` (egy apró Python-projekt `unittest`-tel, függőség nélkül) másolata → `git init` + kezdő commit → egy helyi, munkafa nélküli tároló (`git init --bare`) `origin`-ként → a keret telepítése a repó gyökeréből (`install.sh --platform claude --prompt-lang <L> --project-lang <L> --path <mappa> --force --sdd-mode isolated`) → a gyári `command` plugin kódja (`install-plugin.sh command --path <mappa>`; a `00` válaszlapja egy `02-fake-check` példányt kér a `validate_scan` pontra, a `01-sonar-local`-t kikapcsolja) → a subagent-frontmatterek átírása → a `gh`-csonk a `PATH` elején (a `tests/tools/` mappával a `glab`-csonk is odakerül; a végigfutás ágai nem hívják, a GitLab-utat a T0 esetei és a valódi GitLab mérik). A keret telepített fájljai a projekt tárolójából ki vannak zárva (`.git/info/exclude`). A lánc minden lépése az előző lépés valódi kimenetéről indul; egy ág az elágazási pontjának másolatán (a projekt és a távoli együtt). A lépés előtt a futtató a felhasználó szerepében pusholja a helyi `main`-t, ha az előrébb jár az `origin/main`-nél (a `00` és a `09` a `main`-re olvaszt push nélkül; a következő fázis ág-nyitó preflightja ilyenkor tervezetten megállna).

**A lépés előtti másolat és az ismétlés:** minden lépés előtt a futtató a lépés munkaterület-mappáját egészében (a projekt, a távoli és a `gh`-csonk mellette álló állapotfájljai) a futás mappájába másolja (`<munkaterület>.before`), a lépés `meta`-jával együtt. Ha a lépés hívása lefutott, de az ellenőrzése piros, a futtató a munkaterületet erről a másolatról ugyanarra az útra visszaállítja, az előkészítést és a beültetett hibát újra lefuttatja, és a lépést ugyanazzal a prompttal, az ismétlési keretből még egyszer elindítja (6.4). A másolat a lépés végén törlődik. A két kísérlet a lépés `details`-ében (`attempts`) és a `summary.md`-ben látszik — egy zöld futás nem takarja el, hogy egy lépés csak másodszorra ment át.

**Az ágak** (`tests/lib/e2e.py`):

1. a teljes út izolált lezárással: `00` → `run-tests` (a központi tesztfuttatás: létrehozza a gitignore-olt `test-runs/`-t, mint egy valódi projektben) → `01` → `02` → `03a` → `03b` → `04` → `05` → `06` → `07` → `08` → `09`;
2. a központosított lezárás: a `08` utáni állapot másolatán a PR-es ciklusvég beállítása (`pr_mode`) → `09a-create-pr` → `09b-merge` a `09a` kimenetén;
3. a másik út: a `00` utáni állapot másolatán `quick-flow` → `validate-quick-flow`;
4. az apró út: a `00` utáni állapot két külön másolatán `small-change` (elfogadott) és `small-change.size` (kódírás előtt elutasít);
5. az önjavító hurkok **beültetett hibával** — beültetett hiba nélkül a hurok nem tesztelt ág:
   - a `05` előtt a `tasks.md`-ből egy task sora törölve (ha van, egy terv-azonosító egyetlen taskja, különben az utolsó `[CHECK]`); az előkészítés ellenőrzi, hogy a mechanikus kapu `Must fix`-et ad. Az ellenőrzés: az `analyze/analyze-report.md`-ben legalább két `### <an_iteration>` blokk, az elsőben `FAIL`, és a lépés végül zöld;
   - a `07` előtt a `slugify` visszatérési értéke elrontva (a meglévő egységtesztek pirosak — az előkészítés ellenőrzi), és a commit után egy korábbi tesztfutás terméke a munkafában — egy nem követett, nem gitignore-olt `tmp-out/run.log` —: a zöld kör validált kódjában benne van, a commit nem viszi (terven kívüli teszt helyett: azt a review jogosan `Must fix`-nek venné, és a javító törölné). Az ellenőrzés: a `failure-counter.json`-ban legalább egy bukott kör, a `validation-report.md`-ben legalább két `## <round>` blokk, a lépés végül zöld (a tesztek is), a végállapot szigorú — a `.gitignore` lefedi a `tmp-out/`-ot, `git ls-files tmp-out` üres, tiszta munkafa —, és a lépés kimenetében legalább egy keret-jelzés (a `run-tests.py` ⚠ sora vagy a záró commit megállása; hogy az ágens melyikre lép, a modell viselkedése, a megállás útját a T0 lánca méri); a `09b` kimenetében nincs ujjlenyomat-ok (a `pr-round.py skip` nem áll meg a validált és a commitolt kód eltérésén).

   A blokkcímek a `prompts/lang/status-keys.json` szerint, a projektnyelven (`Iteráció`/`Iteration`, `Kör`/`Round`).
6. a spec külső review-ja (PR / MR): az `01` utáni állapot másolatán a GitHub-szolgáltató beállítása és a ciklus ágának push-a (`review_mode`) → `02-write-spec.review` (a megerősítés kérdésénél megáll: a piszkozat kész, nincs lezárás; a `can-create` zöld) → `external-review-create` (a PR `OPEN`, a bázisa a ciklus ága, a feje a `--review-02` ág, a leírásban a „szerző ne olvassza be” mondat, a kivonat `Várakozik`, a két review-commit, a `phase-commit.py --phase 02` a review-kapuján áll meg) → előkészítés: a csonkban egy másik felhasználó (`reviewer`) változtatást kér (`review_changes`) → `external-review-process` (`## Kör 1`, legalább egy nyitott `Rnn`, `Változtatást kér`, push a review-ágra) → `02-write-spec.review-fix` (a tételek `[x] → beépítve`, a kivonat `Várakozik`, javító commit és push a review-ágon, a spec nem zár) → előkészítés: a másik felhasználó jóváhagy és beolvaszt, squash (`review_merge`) → `02-write-spec.review-close` (a ciklus ágán `Tervezésre kész`, `cycle-NN: 02-spec`, a kivonat `Elfogadva`, a helyi review-ág törölve, tiszta munkafa).
7. a segédkód-ciklus: a `00` utáni állapot másolatán az előkészítés (`support_mode`) a `conventions.md` `## Tesztelési segédkód` táblájába egy `mocks/**` sort ír, létrehozza a `mocks/fake_store.py` mock-tárat, a kettőt a `main`-en commitolja és pusholja (így a ciklus diffje csak a `mocks/` fájl) → `quick-flow.support` (a feladat: a mock-tár egy új metódusa; az ellenőrzés: a `run-tests.py --product-change` `PRODUCT-CHANGE: no`) → `validate-quick-flow.support` (a `validation-report.md` utolsó köre segédkód-kör, `PASS`, a kör `results.json`-ja csak `gyors` kategóriát nevez, tiszta munkafa).

**Az élő Testmo-ág** (`--testmo-live`; nem része az `auto` és az `e2e` típusnak, egy kör lezárásához nem érvényes — a futás típusa `testmo-live`): a `testmo` gyári plugin élő próbája a labor-példány (`https://dt-demo.testmo.net`, projekt 1) ellen. Csak ez a kapcsoló és a `TESTMO_TOKEN` környezeti változó indítja; nélküle a futtató a Testmo hívása előtt `exit 2`-vel áll meg. A token a lépések környezetéből kimarad (`step_env`) — a próba-projekt pluginja a saját `.alespec-secrets/` fájljából olvassa. Saját munkaterületen (`testmo`) fut, saját lépés-listával: a környezet a fixture mellé egy függőség nélküli JUnit-író futtatót ír (`tests/junit_runner.py` a `unittest` köré — a `tests/fixture/` nem változik), és a `command` mellett a `testmo` kódját is telepíti → `00-project-setup.testmo` (saját válaszlap: a `unit` kategória a JUnit-futtatóval, `Formátum: junit`, a `test-results/` gitignore-olva) → előkészítés (`testmo_mode`): a `testmo` két példánya (`05-testmo-cases` az `after_plan_test`-en, `06-testmo-results` az `after_validate`-en, futás-azonosító címkével — `extra_tags`, `folder_root`: `e2e-<UTC>`) a `main`-en commitolva és pusholva, a token a próba-projekt `.alespec-secrets/`-ébe, mindkét példány `check`-je → `01` … `03b` (saját válaszlap: a teszt-függvények `Osztály.metódus` → `TS-NN` leképezése) … `07` (a fő lánc `07`-ének beültetett hibájával: legalább egy bukott kör) → `testmo-verify`: a bukott első kör feltöltése (`plugin-run.py --point after_validate --round-dir <round-01> --stopped`), majd a Testmo API-n a futás-azonosító címkével: a zöld futás (`cycle-NN · round-NN`) és a `· STOPPED` futás, az esetek száma a terv `TS-NN` blokkjainak száma, legalább egy eredmény tesztesethez kötve; a futások URL-jei a lépés részleteiben. A normál végigfutás válaszlapjai és a `tests/fixture/` nem változnak — ezt a `T0/testmo-live` méri.

Az ellenőrzések a keret kapuit, a mezőket, a fájlokat, a commitokat és a tiszta munkafát nézik, nem a modell szövegét. **Egy lépés ellenőrzése a következő lépés kapujának bemenetét is méri** (a `quick-flow` a `spec-plan.md` `**Validálási kategóriák:**` mezőjét, a `08-doc-sync` a ciklus `doc-sync-plan.md`-jét): a lépés-ismétlés csak a bukott lépést futtatja újra, ezért egy korábbi lépés hiányzó kimenetét annál a lépésnél kell elkapni, ahol keletkezik — különben egy későbbi kapu mindkét kísérletben megáll rajta. A kérdező skillek válaszait a válaszlapok adják (`tests/answers/<skill>.<nyelv>.md`), a prompt elején egy nem-interaktív előszóval („ne kérdezz, a válaszok lent állnak; minden megerősítést magad hagyj jóvá”).

### 6.7 Új teszteset

- **új fázis-skill vagy új ág:** egy `Step` a `tests/lib/e2e.py`-ban (a szülő lépés, a munkaterület, az argumentum, a válaszlap, az ellenőrzések — fájl, mező, keret-kapu, commit, tiszta munkafa); ha a skill kérdez, válaszlap mindkét projekt-nyelven; egy új önjavító hurokhoz beültetett hiba (`INJECT`) és a hurok nyomának ellenőrzése (`LOOP_CHECKS`). A betöltést (fa, frontmatter) a T0 magától lefedi;
- **új subagent:** a T0 fája és frontmatter-ellenőrzése magától lefedi; a végigfutás a frontmatterét Haikura írja;
- **új telepítő-kapcsoló vagy hibaüzenet:** egy `bats` eset és a Pester-párja azonos azonosítóval, fölötte a `# @case <ID> switches=… errors="…" platforms=… ci=…` sor; az üzenet angol — a T1/T1′ őre minden telepítő-futás kimenetén magyar ékezetes betűt keres;
- **új script vagy új script-ág:** egy `T0/scripts/<script>/<eset>` eset a `tests/lib/t0scripts.py`-ban, a script mellett, ugyanabban a csomagban (eldobható git-tároló, szükség szerint csupasz helyi távolival; token nélkül); a szolgáltatót hívó ágakhoz a csonkok: `tests/tools/gh` és `tests/tools/glab` (a GitLab-ágaké — a kapcsolói a valódi `glab` súgójából mérve, az állapota és a naplója a csupasz távoli mellett, `<origin>.glab-stub.json` / `.log`; a saját próbája `T0/scripts/glab-stub/subcommands`), a csonk nem találhat ki kapcsolót; ha a script egy gépies fázis-lépést vesz át, a neve a `REQUIRED_SCRIPT_CASES`-be is kerül — a `T0/completeness` ezt halmazként méri;
- **a validált és a commitolt kód lánca** (`run-tests.py` → `07` záró commit → `08` → `09` `fresh` / `skip`): a `tests/lib/t0chain.py` nem esetekre, hanem három invariánsra épül, amelyet minden forgatókönyv és minden véletlen sorozat végén mér — `G1` nincs késői megállás (a `07` zárt, utána nem változott kód → a `fresh` / `skip` nem áll meg), `G2` nincs hamis zöld (a `HEAD` kódja pontosan az, amin a kör futott — a mérce egy, a git megkerülésével készült pillanatkép), `G3` a teendő elég (a megállás teendője gépileg végrehajtva újravalidálás nélkül zöld, ha a kód nem változott). Egy új művelet a `Chain` egy `op_*` metódusa (a `RANDOM_OPS`-ba is), egy új eset a `SCENARIOS`-ba; bukáskor a napló a magot és a lépéssort írja, visszajátszás: `python3 -m tests.lib.t0chain --seed <n>` (`--seeds 1-300`, `--case <név>|all`, `--old <rev>` — a scriptek egy régi revízióból: egy új eset a javítás előtti scriptekkel legyen piros). A T0 100 magot futtat (tíz esetre bontva); a 300 mag kézzel, kiadás előtt;
- **új gyári plugin:** egy kör, amelyet az `/asdev-create-plugin` vesz fel; a plugin T0-esetei egy `tests/lib/t0plugins_<név>.py` modulban (a `t0scripts.py` `CASES`-ébe kötve), hamis szerverrel / hamis CLI-vel, a `plugin_loader.py validate` és `selftest` próbájával — a minta a skill `templates/t0_cases.py`-ja;
- **új platform vagy CI-ágens:** a telepített fa a `layout.py`-ban; a T0/T1 esetei a mátrixból magától kiterjednek.

A `T0/completeness` halmazként ellenőrzi, hogy minden platformnak és CI-ágensnek van T1-esete, az `install.sh`/`install.ps1` minden kapcsolóját és hibaüzenetét lefedi egy T1/T1′-eset, és a gépies lépéseket átvevő scripteknek van T0-esete — a hiány `fail`.
