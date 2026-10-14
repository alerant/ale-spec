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
| a dokumentáció fája | `python3 prompts/scripts/docs-tree-check.py` | a `docs/hu` ↔ `docs/en` paritás, a linkek, a nyitólapok mérete; a doksi-példák script-hívásai a scriptekhez mérve — minden `--kapcsoló` létezik a hívott scriptben, minden `AS_*` változót olvas egy script (`DG10`); nincs számozott címsor (`DG11`); szabály-azonosító csak a `troubleshooting.md` szójegyzékében áll (`DG12`) |
| a termék szövege | `python3 prompts/scripts/product-text-check.py --check` | a termékben nincs belső hivatkozás (kör, döntés-azonosító, meta-prompt); nincs korábbi projektből való ügyfél-azonosító név (`PT11`: a tiltott szavak és szópárok `sha256`-a, a név maga nem áll a repóban); a skill-leírás legfeljebb 150 karakter (`PT12`) |
| a quick-flow mérete | telepítés egy scratch-projektbe (`./install.sh --platform claude --prompt-lang <hu\|en> --project-lang <hu\|en> --path <scratch> --force --sdd-mode isolated`), majd `wc -l <scratch>/.claude/skills/as-quick-flow/SKILL.md` | a telepített `as-quick-flow` legfeljebb **445 sor**, mindkét nyelven |
| az állapot-tábla | `python3 improvements/scripts/improvement-status.py --check` | az `improvements/improvement-status.md` naprakész (3. szakasz) |
| a keret tesztjei | csomagonként a kör érintett szintjei (`python3 tests/run-framework-test.py --type smoke --level 0` …), a kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/<lista>.md` | a telepítés, a telepítők ágai, a skillek és subagentek betöltése és viselkedése minden platformon és nyelvpáron (6. szakasz); piros futással a kör nem zárható le |

**A sorrend kapui** (a fejlesztői skillek futtatják, kézzel is hívhatók): `python3 improvements/scripts/improvement-gate.py can-implement <lista>` — a végrehajtás csak `Végrehajtásra kész` listán indul, ha a lista és a `-tasks.md` a validáló commit óta nem változott, és nincs nyitott kérdés (megszakadás után `Végrehajtás alatt` mellett is, ha azóta csak a pipák, az `Állapot:` sor és a Napló új sorai változtak); `… can-merge <lista>` — `Végrehajtás kész`, a Végrehajtás szakasz teljesen pipálva, a tábla naprakész, és a `tests/results/` alatt van egy zöld keret-teszt futás erre a listára, amelynek commitja az ág csúcsának őse (vagy maga a csúcs), azóta csak a kör saját fájljai változtak (a lista, a `-tasks.md`, az állapot-tábla), és a futáskor a munkafa tiszta volt, vagy csak ezek voltak piszkosak (6.5).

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

A kört hét **fejlesztői skill** vezeti (az `asdev-brainstorm` a kör előtt, beszélgetésre) (csak Claude Code, csak magyarul, mindig Opus 5.5-tel). A forrásuk az `improvements/improvement-prompts/skills/asdev-*/SKILL.md`, a közös szabályaik az `improvements/improvement-prompts/asdev-common.md`; a kör szabályait a meta-promptból olvassák, nem másolják.

```
  /asdev-create-improvement-spec ─┐
  /asdev-report-bug ──────────────┼─→ /asdev-validate-improvement ─→ /clear ─→ /asdev-impl-improvement-from-spec ─→ /asdev-merge-and-release
  /asdev-create-spec-from-issue ──┘

  /asdev-brainstorm — bármikor, a kör előtt; ha kör lesz belőle: /asdev-create-improvement-spec brainstorm: NN
```

| skill | mit csinál | státusz utána | commit |
|---|---|---|---|
| `asdev-brainstorm` | beszélgetés a keretről (ötletelés, kérdés, egy lehetséges kör feltárása) a forrásból, `fájl:sor`-ral; egy kérdés körönként, 2–3 alternatíva a „nem csináljuk”-kal, ajánlással; csak a gitignore-olt munkafájl (`improvements/brainstorm/NN-<slug>.md`, folytatás: `/asdev-brainstorm NN`); ha kör lesz belőle, kész `/asdev-create-improvement-spec` parancs | — | nincs |
| `asdev-create-improvement-spec` | `main` frissítése, sorszám-ajánlat (`next-number`), (`brainstorm: NN`-nél a munkafájl a kiinduló bemenet), ág, lista + `-tasks.md` a Dokumentáció és a Tesztelés (6.1, a `framework-test` blokk és a `--dry-run` hatóköre) szakasszal | `Specifikáció alatt` | `docs: improve-listNN — felvétel` |
| `asdev-report-bug` | a hiba adatai, reprodukálás a mai `main`-en, `bugfix/<slug>` ág, javítási lista | `Specifikáció alatt` | `docs: bugfix-<slug> — felvétel` |
| `asdev-create-spec-from-issue` | ugyanez egy GitHub-issue-ból vagy issue-fájlból; a jelentés verziója a mai `main`-nel összevetve; megerősítés után az issue címkéi (`alespec-issue`, `project:<kód>`, `phase:…`, `platform:…`, a script színeivel) a fejléc-táblából, az `in-progress` címke (a `reported` le) és egy „felvéve” komment; a nem releváns issue zárása `not planned` okkal (a `reported` le); a lista fejlécében a `Forrás:` sor | `Specifikáció alatt` | `docs: bugfix-<slug> — felvétel` |
| `asdev-validate-improvement` | az `improvement-validator` ágens (friss kontextus, csak olvas és mér, a leleteit a `-validation.md`-be írja); a javítható leletek javítva, a többi kérdés; záráskor `/clear` ajánlás | `Végrehajtásra kész` | `docs: improve-listNN — validálva, Végrehajtásra kész` |
| `asdev-impl-improvement-from-spec` | `can-implement` kapu, csomagonként végrehajtás, pipa, commit; a kör végén a keret-teszt a kör tervével (a futás azonosítója a Naplóba; piros futással megáll); nem áll meg, amíg kész nincs, vagy döntés nem kell | `Végrehajtás alatt` → `Végrehajtás kész` | csomagonként egy |
| `asdev-merge-and-release` | `can-merge` kapu (zöld keret-teszt futást is kér), merge a `main`-be, `chore: improvement-status`; a lista `Forrás:` sorának issue-i (`improvement-gate.py issues`) megerősítés után `completed` okkal zárva, kommenttel (merge-SHA), az `in-progress` címke le; kérésre kiadás (utána a lezárt issue-kon egy komment a verzióval) verziószám-ajánlással (törő változás → `A`, új képesség → `B`, javítás → `C`) | `Master merge kész` | merge + `chore` |

A specifikáló skillek (`create`, `report-bug`, `from-issue`, `validate`) csak a kör fájljait (lista, `-tasks.md`, `-validation.md`) és az állapot-táblát írják. Push és GitHub-hívás csak az `asdev-merge-and-release` (az issue-k zárása, a kiadás), az `asdev-create-spec-from-issue` és — ha a kör forrása GitHub-issue — az `asdev-create-improvement-spec` (`in-progress` címke — a `reported` le — és komment) dolga, mindig külön megerősítéssel; a GitHub-hívás előtt a skill a token lejáratát is ellenőrzi (7 napon belül figyelmeztet, `401`-nél megáll).

**Telepítés:** `improvements/install.sh` (szimbolikus link; `--copy` másol, `--force` idegen, azonos nevű fájlt is felülír) a repó `.claude/skills/` és `.claude/agents/` mappájába, és a munkamenet modelljét a `.claude/settings.local.json`-ba írja (`"model": "claude-opus-5-5"`). A skillek csak kézi `/asdev-…` hívásra futnak, és minden lépés előtt ellenőrzik a saját modelljüket — ha nem Opus 5.5, megállnak, és a `/model claude-opus-5-5` parancsot ajánlják. A részletek: `improvements/README.md`.

## 6. A keret tesztjei

A keret saját tesztkészlete (`tests/`) a `prompts/` és a telepítők változásait védi: minden platform minden skillje és subagentje, az `install.sh` és az `install.ps1` minden ága, egy belépési ponttal, helyben, egy saját minimális fixture-projekten. A felhasználói dokumentációtól független; nem települ.

### 6.1 A rétegek

| réteg | mit vizsgál | eszköz | költség |
|---|---|---|---|
| **T0** — telepítés | a mátrix minden kombinációja friss mappába települ; a skillek és subagentek fája, frontmatterje platformonként, kibontatlan marker/token, a hivatkozott scriptek, a `lang-keys.json` nyelve, a `.ci/` a centralizált módban, a `.alespec-*` README-k; a referencia-jegyzékhez mért eltérés (`tests/golden/manifest.txt`); a script-üzenetek a nyelvi táblában (`T0/static/script-messages`); a telepítők régi shelleken (`T0/static/shell-compat`: bash 4-es elem nincs az `install.sh`-ban, a `.ps1` ASCII vagy BOM-os, PowerShell 7-es szintaxis nélkül, és a Windows PowerShell 5.1 olvasási útján sem csúszik el); a kiinduló állapotok a mai keret kapuin (`T0/states/…`); a keret scriptjeinek ágai eldobható git-tárolóban (`T0/scripts/<script>/<eset>`, `tests/lib/t0scripts.py`: a kilépő kód, és megállásnál a javaslat és a parancs); a teljesség (`T0/completeness`) | Python | ~0,5 perc, token nélkül |
| **T1** — `install.sh` | minden kapcsoló jó és hibás értékkel, minden hibaüzenet, az interaktív menük, az ütközések; a centralizált telepítéseken a `.ci/ci-run-skill.sh --selftest`; a CI-scriptek determinisztikus esetei; az interaktív esetek még egyszer bash 3.2 alatt (a macOS gyári bash-e, `T1/bash32/*`) | `bats` (`tests/bats/install.bats`); a bash 3.2 `podman`-konténerben (`tests/Containerfile.bash32`) | ~1,5 perc |
| **T1′** — `install.ps1` | a T1 esetei azonos azonosítókkal, és az egyezés: a `.ps1` és a `.sh` bájtra azonos fát ad; a `.ps1` a Windows PowerShell 5.1 olvasási útján dekódolva hiba nélkül értelmezhető (`T1p/ps51-read`; valódi 5.1 a tesztgépen nem fut) | Pester `podman`-konténerben (`tests/Containerfile`, rögzített image) | ~3 perc |
| **T2** — betöltés | a valódi CLI fejetlen módban felsorolja-e a telepített skilleket és subagenteket; minden subagent elindul-e a telepített modellel (a definíció első fejléce a válaszban + a CLI eseményeiből vett név és modell); a `codex`-en a skillek delegáló megfogalmazásával is; CI-ágensenként egy valódi `ci-run-skill.sh` hívás | a platformok CLI-je | lásd 6.4 |
| **T3** — viselkedés | minden skill a fixture egy kiinduló állapotából, a keret kapuival és az elvárt artefaktumokkal ellenőrizve (nem a szövegre); az EX1 ág korlátozott engedéllyel; a `ci-run-review-merge.sh` PR-köre | a platformok CLI-je, `gh`-csonk (`tests/tools/gh`), csupasz helyi távoli | lásd 6.4 |

A mátrix: platform × prompt-nyelv × projekt-nyelv × (izolált + CI-ágensek) — ma 6 × 2 × 2 × 6 = **144**; a futtató az `install.sh` és az `install-helper.py` listáiból számolja. A T2 és a T3 a legacy sor (`antigravity-legacy`) nélkül, izolált módban fut; a legacy sor kivétele minden `summary.md`-ben látszik. A T2 minden platformon mind a négy nyelvpáron fut; a T3 a `claude`-on mind a négyen, a többi platformon futásonként **egy** nyelvpáron, amely a futás commitjából forog (`config.T3_ALL_LANG_PLATFORMS`; commitonként determinisztikus, a körök során mind a négy sorra kerül) — különben a `full` nem férne bele az órába (a Felhasználó döntése, 2026-10-11).

### 6.2 Futtatás

```bash
python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/<lista>.md   # a kör végén
python3 tests/run-framework-test.py --auto --dry-run --plan <lista>                           # csak a hatókör és a becslés
python3 tests/run-framework-test.py --type smoke        # T0 + T1/T1′ + T2
python3 tests/run-framework-test.py --type regression   # smoke + az érintett skillek T3-ja
python3 tests/run-framework-test.py --type full         # T0–T3 minden skillre, minden platformon
python3 tests/run-framework-test.py --type smoke --level 0 --accept                           # a referencia-jegyzék elfogadása
```

**A tesztek a valódi repóba nem írnak:** a telepítő `--path`-szel nem írja a `history`-t (csak az interaktívan megadott célmappa kerül bele), a T0 referencia-összevetése a régi állapotot `git archive`-ból bontja ki, worktree-regisztráció nélkül; a bats és a Pester forrásmásolatból telepít.

A `--type` kézi futtatás — ember is indíthatja, például kiadás előtt vagy egy gyanús hiba után. A szűkítő kapcsolók (`--level 0|1|1p|2|3`, `--platform`, `--skill`, `--prompt-lang`, `--project-lang`) csak a tesztkészlet fejlesztéséhez valók; ilyenkor a futás típusa `dev`, és a kör lezárásához nem számít.

**Kell hozzá:** `bats`, `podman` (a `pwsh` és a bash 3.2 mindig konténerből fut; `podman` vagy image nélkül a T1′ és a `T1/bash32/*` `fail`), `git`, `python3`, és a T2–T3-hoz a platformok CLI-je hitelesítve (`claude`, `codex`, `agy`, `cursor-agent`, `copilot`). Hiányzó CLI vagy hitelesítés → indokolt `skip`, ami felmentés nélkül piros. A `codex` a céges gyökértanúsítványt a rendszer CA-csomagjából kapja (`SSL_CERT_FILE`, a futtató állítja be).

### 6.3 A hatókör (`--auto`)

A futtató a kör teljes módosítását nézi — `git diff <base>...` + a munkafa (a `<base>` alapból a `main`) és a terv `paths:` mezője, a kettő uniója —, és ebből gépiesen számolja, mi fut:

- **mindig:** T0 és T1/T1′;
- **T2:** az érintett skillek és subagentek minden platformon és nyelvpáron; a telepítő, a `models.json` vagy egy platform-ág változásánál az összes skill és subagent az érintett platformokon;
- **T3:** az érintett skillek — közvetlenül módosítva, vagy egy általuk beemelt (build-time vagy igény szerint betöltött) közös blokk, subagent, script változott;
- **teljes mátrix:** ha a módosítás a skillek legalább harmadát érinti (`config.WIDE_SKILL_FRACTION`), vagy a telepítő magja, illetve egy minden skillbe beemelt blokk változott;
- **a tesztkészlet változása** (`tests/`): az érintett réteg teljes futása (a fixture vagy egy kiinduló állapot változásánál az érintett skillek T3-ja is);
- **csak dokumentáció** (`docs/`, README, `improvements/`): a „mindig” sor;
- **CI-scriptek** (`prompts/ci/`): a CI-esetek a T1-ben és a T2-ben minden CI-ágensre, a `ci-run-review-merge.sh`-é a T3-ban is.

A számolt és a ténylegesen futott hatókört, az okokat (melyik fájl miatt) és a terv `paths:`-án kívül módosított fájlokat a `summary.md` elején írja ki. Ha a terv szűkebb a számoltnál, a bővebb fut.

**A kör terve** a lista `### 6.1 Tesztelés` alszakaszában áll, egy kötött alakú blokkban, mellette a szöveges indoklással:

````markdown
```framework-test
type: auto          # auto | smoke | regression | full — a futás a számolt hatókör, a type és az extra uniója
paths:              # a kör várható módosításai (fájl vagy mappa), a csomagokból
  - prompts/skills-hu/07-validate.md
extra: []           # a számolt hatókörön felüli esetek
skip_exemptions: [] # név és indok — felmentés nélkül minden skip piros
refresh_states: []  # a frissítendő kiinduló állapotok
```
````

A futtató `--plan`-nel kapja, vagy a branch nevéből keresi (`improve-listNN[.M]` → a lista, `bugfix/<slug>` → a `bugfix-*-<slug>.md`). Hiányzó vagy hibás blokk `fail`; a kör zárásakor a terv kötelező, a `--type`-os kézi futtatás terv nélkül is érvényes (a `summary.json` terv-útja `null`).

### 6.4 Idő, ütemezés, költség

Egy futás **legfeljebb 60 perc**: a határidő nem kapcsolható ki és nem emelhető; a túllépés `fail`, a le nem futott esetek listájával. Platformonként külön sor fut, a platformok párhuzamosan, a platformon belül is párhuzamosan (`config.PLATFORM_PARALLELISM`: `claude` és `codex` 16; `agy`, `cursor`, `copilot` 6 — több párhuzamos hívásnál hálózati vagy szolgáltatói hibával buknak). Minden eset saját ideiglenes másolatban fut, esetenkénti időkorláttal (`config.CASE_TIMEOUT`; az `agy` több subagentet hívó skilljeinek T3-kerete 15 perc, `config.T3_SLOW_TIMEOUT`); a T2-hívás ismert átmeneti hibára (`No route to host`, `[internal]`, `Eligibility check failed` …) szünettel megismétlődik, a T2 indítás- és CI-esetei és a T3 esetei egy újrapróbálást kapnak (mindkét futás naplója megmarad). A futtató a korábbi futásidőkből (`tests/results/case-times.json`) indulás előtt becsül.

Mért értékek (2026-10-11): T0 ~0,5 perc, T1 ~1 perc, T1′ ~3 perc; a teljes T2 (328 eset) 6-os párhuzamossággal ~35 perc, a lassú sor az `agy` (egy subagent-indítás 1–4 perc). A T3 egy esete 1–8 perc; a teljes `full` időt és a költséget a `P8` mérése rögzíti (6.8). A T2–T3 a hitelesített fiókok kvótáját és — API-kulcsnál — pénzt fogyaszt: egy `claude`-os `05-analyze` futás teljes önjavító hurokkal ~12 USD.

### 6.5 Az eredmény és a kör lezárása

Egy futás eredménye `tests/results/<UTC>-<típus>/` (a `latest` szimbolikus link a legutóbbira; a mappa gitignore-olt): `summary.json` (futás-azonosító, git-commit, a munkafa piszkos fájljai — `dirty` —, típus, terv, hatókör, esetenként `pass`/`fail`/`skip`, időtartam, napló), `summary.md` (emberi összefoglaló) és esetenként egy napló (`cases/<id>.log`; a T2–T3-nál a CLI teljes kimenetével, bukásnál a munkamappa megmarad). Minden eset `pass`, `fail` vagy `skip`; a `skip` csak a terv `skip_exemptions` listájában megnevezve, indokkal nem piros.

**A referencia-jegyzék** (`tests/golden/manifest.txt`) a 144 telepítés fájljainak hash-e. Egy szándékolt változás után `--type smoke --level 0 --accept` írja újra; az `accept.md` összesíti a változott kombinációkat, és a kör Naplója megnevezi, mi magyarázza az eltérést.

**A kör végén** a végrehajtó skill a `--auto --plan <lista>` futást indítja; az eredmény azonosítója, a számolt és a ténylegesen futott hatókör a kör Naplójába kerül; piros futással a kör nem zárható le. A `can-merge` kapu egy zöld futást kér erre a listára, amelynek commitja az ág csúcsának őse, azóta csak a kör saját fájljai változtak, és a futáskor a munkafa tiszta volt (vagy csak a kör fájljai voltak piszkosak) — más fájl változása új futást kér. A `tests/results/` gitignore-olt, ezért a `can-merge` azon a gépen és klónban fut, ahol a végrehajtás.

### 6.6 Engedélyek és a CI-út

A T2 és a T3 minden platformon a legengedékenyebb fejetlen módban fut (`config.CLI`: `claude --dangerously-skip-permissions`, `codex exec --dangerously-bypass-approvals-and-sandbox`, `agy --dangerously-skip-permissions`, `cursor-agent --force --trust`, `copilot --allow-all`), mert az eset eldobható másolatban fut, és a keret viselkedését méri, nem a platform jóváhagyó felületét. **Az EX1 ág** (a blokkolt subagent nem talál ki eredményt; a hívó maga futtatja a scriptet, vagy a fázis megáll) külön T3-esetet kap korlátozott engedéllyel (`config.CLI_RESTRICTED`) ott, ahol a korlátozás kifejezhető; a `codex`-en nem az (`exec` a munkaterületen belül mindig futtat parancsot).

A CI-út: a T1 minden centralizált telepítésen lefuttatja a `.ci/ci-run-skill.sh --selftest`-et, és a CI-scriptek determinisztikus eseteit (`ci-status.sh`, a kérdésfájl-kapu, a `command`-sablon idézése); a T2 CI-ágensenként egy valódi `ci-run-skill.sh as-create-pr` hívást tesz a négy nyelvpáron (a `command` ág a `matrix.COMMAND_TEMPLATE` sablonnal); a T3 a `ci-run-review-merge.sh --local` PR-körét futtatja a `gh`-csonkkal.

### 6.7 A fixture és a kiinduló állapotok

A fixture (`tests/fixture/`) egy apró Python-projekt `unittest`-tel, függőség nélkül. Egy kiinduló állapot a projekt teljes git-tárolója egy fázis után (`tests/states/<név>/<nyelv>.bundle`, minden ággal) és a metaadata (`<nyelv>.json`: `head`, `branches`, `cycle`); a T3 esete ebből indul, és erre telepíti a mai keretet. Az állapotokat a keret **valódi futása** állítja elő: `python3 tests/tools/make_states.py --lang <hu|en> [--from <skill>] [--only <skill>]` — a lánc `fixture → 00 → … → 09`, mellékágként a `quick-flow`; minden lépés a T3-esete ellenőrzéseivel (`tests/lib/t3cases.py`), a kérdező skillek válaszlapjával (`tests/answers/<skill>.<nyelv>.md`).

**Ha egy kör egy keret-fájl szerkezetét változtatja** (pl. a `plan.md` egy mezőjét vagy egy kapu szabályát), a hozzá tartozó állapotok frissítése a kör része, és a terv `refresh_states:` mezője megnevezi. A `T0/states/<állapot>/<nyelv>` minden állapotot a mai kapukon mér (az állapotot létrehozó lépés szerkezeti ellenőrzéseivel): az elavult állapot `fail`, így a régi szerkezeten nem lehet hamisan zöld a T3. Az állapotot a lépésétől kell újra előállítani (`--from`), mert a későbbiek rá épülnek.

### 6.8 Új teszteset

- **új skill:** egy `Step` a `tests/lib/t3cases.py`-ban (a kiinduló állapot, az argumentum, a válaszlap, az ellenőrzések — fájl, mező, keret-kapu, commit, tiszta munkafa); ha a skill kérdez, válaszlap mindkét projekt-nyelven; ha új állapotot hoz létre, a `CHAIN`-be kerül, és a `make_states.py` előállítja. A T2 felsorolása magától lefedi;
- **új subagent:** a T2 magától kap esetet (a forrásfák leltárából); a definíció első fejléce legyen jellegzetes — ez a kilét jele;
- **új telepítő-kapcsoló vagy hibaüzenet:** egy `bats` eset és a Pester-párja azonos azonosítóval, fölötte a `# @case <ID> switches=… errors="…" platforms=… ci=…` sor;
- **új script vagy új script-ág:** egy `T0/scripts/<script>/<eset>` eset a `tests/lib/t0scripts.py`-ban, a script mellett, ugyanabban a csomagban (eldobható git-tároló, szükség szerint csupasz helyi távolival; token nélkül); ha a script egy gépies fázis-lépést vesz át, a neve a `REQUIRED_SCRIPT_CASES`-be is kerül — a `T0/completeness` ezt halmazként méri;
- **új platform vagy CI-ágens:** a CLI a `config.CLI`-ben (a legengedékenyebb fejetlen mód, a T2 eseményformátuma a `T2_JSON_FLAGS`-ben), a telepített fa a `layout.py`-ban, a kilét gépi bizonyítéka a `t2.evidence`-ben.

A `T0/completeness` halmazként ellenőrzi, hogy minden skillnek van T2- és T3-esete, minden subagentnek T2-esete, minden platformnak és CI-ágensnek esete, és az `install.sh`/`install.ps1` minden kapcsolóját és hibaüzenetét lefedi egy T1-eset — a hiány `fail`.
