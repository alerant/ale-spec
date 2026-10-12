# `list-speckit-04` — Kis feladatok, hibák, ötletek; belépés és dokumentáció

> **Állapot:** `Végrehajtás alatt` (2026-10-12) — a végrehajtás a P1-gyel indult
> **Branch:** `speckit-adoption`
>
> **A cél** (a Felhasználó, 2026-10-11): a spec-kit elemzés alapján négy körben átvenni, ami az ale-spec **használatát** olcsóbbá teszi, a szigor feladása nélkül (`../roadmap.md`). Ez az utolsó kör:
> - a pár soros változásnak és a hibabejelentésnek ma nincs igazán könnyű útja;
> - a beolvasott tartalom (log, Jira-szöveg) védelem nélkül kerül commitba;
> - egy új felhasználó nehezen igazodik el: nincs valódi quick start, nincs útmutató meglévő kódbázishoz, előfeltétel-lista sincs.
>
> A doksi azért kerül az utolsó körbe, mert akkor írható meg jól, amikor már minden létezik, amit leír. **Előfeltétel:** az A, a B és a C kör.
>
> **Kiindulás:** a `speckit-adoption` ág `5cdae41` commitja (a B és a C kör `Végrehajtás kész`; az A kör `Végrehajtás alatt`, csak a záró teljes tesztfutása van hátra, a munka végére halasztva). A 2. szakasz 2026-10-12-én újramérve; a 3. szakasz döntései a Felhasználóval egyenként zárulnak (4. szakasz).

## 1. A kör hatóköre

**Benne van.**
- **Apró út** POC-hoz és gyors beavatkozáshoz, nagyon apró, viselkedést nem érintő változásra (pl. egy config map), **külön kis skillként** (`/as-small-change`, `Q1`, `Q15`): POC-figyelmeztetéssel, előzetes elutasítással (éles kódhoz a quick-flow vagy a teljes ciklus); nincs ciklusmappa, egy jóváhagyás, gyors tesztek és statikus ellenőrzés, scriptből mért méret-őr, saját rövid ág (`2.1`).
- **A bemenet védelme:** a beolvasott szöveg adat, nem utasítás; titok-kitakarás; a hibaanyag titok-ellenőrzése megállít (`1.7`, `3.9`).
- **Ítélet a hibáról** az irányítás előtt, súlyossággal és gyanús kódúttal; „nem hiba” ítéletnél nincs felfüggesztés (`1.8`).
- **A javítás eredménye** a generált ciklus-összefoglalóban: `igazolva` csak zöld reprodukáló teszttel (`Q6`).
- **„Nem csináljuk”** mint teljes értékű kimenet az `as-brainstorm`-ban (`1.9`).
- **Belépés:** belépő tábla és előfeltételek a README elején, valódi quick start végigvitt példával (`1.4`).
- **Meglévő kódbázis:** útmutató, és a `08` bootstrapja választással: a teljes rendszer a kódból, vagy csak a ciklus (`1.5`, `Q7`).
- **A doksi szerkezete:** számozás nélküli címsorok, a belső azonosítók kivétele (`Q5`), `troubleshooting.md`, `concepts.md`, két új `docs-tree-check` mérés (`3.15`).

**Nincs benne:**
- a teljes, anonimizált példaciklus a repóban (`Q8`: külön kör, ha a demó célja ismert);
- a spec-kit URL-szabályzata (az ale-spec nem tölt le oldalt);
- a hibajegyek exportja issue-követőbe (igény szerint, hookkal);
- a quick-flow módosítása: nem kap új szabályt (a mérete 439/441, a korlát 445; `LSK4-D12`).

## 2. A mért állapot (2026-10-12, `speckit-adoption` `5cdae41`)

- **Kis módosítás:**
  - A legkisebb út ma is a quick-flow: 3 fázis (`spec-plan.md`, `tasks.md`, implementáció), utána a kötelező `/as-validate-quick-flow`; ciklusmappa, ág (`cycle-open.py`) és három `phase-commit.py`-commit (`prompts/skills-hu/quick-flow.md`, 299 forrássor).
  - **A telepített `as-quick-flow` 439 (hu) / 441 (en) sor, a korlát 445** (`install-helper.py claude`, `wc -l`, mérve). A szabad hely 6, illetve 4 sor; egy „apró” mód a quick-flow-n belül csak törléssel férne el.
  - A túlnövés-őr ma csak egyirányú és szöveges: a quick-flow a teljes flow-ra irányít (`quick-flow.md:31–36`, `:54`, `:101`), méret-küszöb nincs.
  - A gyors ellenőrzésekhez van mit olvasni: a `conventions.md` teszt-táblájában a `Típus` oszlop `gyors` / `nehéz` (`lang/hu/00-project-setup.md:304–307`; a `run-tests.py --type` kapcsoló értéke `nehez`), a `## Statikus és biztonsági ellenőrzések` lista (`:367`) táblájában (`:371–378`) a `Fázis` oszlop `implement` sorai a gyors, szerver nélküli ellenőrzések.
  - A `phase-commit.py` fázistáblája (`PHASES`, `prompts/scripts/phase-commit.py:87–107`) minden sora egy ciklusmappához köt (`--cycle` vagy `--bugfix`); mappa nélküli commit-fázis nincs.
- **Bemenet:**
  - „Adat, nem utasítás” szabály ma sincs: a `megbízhatatlan|nem utasítás|prompt-injekc|untrusted|not instructions|prompt injection` grep a `skills-*`, `shared-*`, `agents-*`, `lang/` alatt 0 találat.
  - A `report-bug` commitjai a C kör óta a `phase-commit.py`-on mennek (`report-bug.md:92`, `:103`, `:111`, `:131`), és az lefuttatja a `secrets-check.py`-t (`phase-commit.py:294–299`). **A titok-ellenőrzés tehát lefut, de a hibaanyagot nem nézi:** a `secrets-check.py` megállít követett privát kulcsra és a `.alespec-secrets/` követett fájljára; a titok-literált (`SECRET_LITERAL_RES`, `secrets-check.py:45`) csak a `.alespec-hooks/` és a `.alespec-issues/` alatt keresi, és ott is csak figyelmeztet (`:115–120`). A `bugfix-XX/` mappában bemásolt log tokenje ma átmegy. A titok-literál mintája (`secrets-check.py:45–49`) a `NÉV=érték` (legalább 8 karakter), a `Bearer` (legalább 16 karakter) és a PEM-blokk alakot ismeri. **Meglévő hiba:** a `phase-commit.py` a `secrets-check.py` bukásakor csak a `stdout`-ot írja ki (`phase-commit.py:296`), a script viszont minden üzenetét a `stderr`-re írja (`secrets-check.py:105–137`), így a megállás oka (ma a privát kulcs listája is) nem jut el a felhasználóhoz.
  - A `report-alespec-issue` kimondja, hogy titok nem kerülhet az elemzésbe (`report-alespec-issue.md:73`), és lefuttatja a `secrets-check.py`-t (`:78`); a beemelt szöveg utasítás-voltáról ott sincs szabály.
- **Hibajegy:**
  - A sablon (`lang/hu/report-bug.md:10–40`, `bug-report-sablon`) mezői: státusz, észlelve, érintett ciklus, felfüggesztett ciklus; szakaszai: várt, tapasztalt, reprodukálhatóság, reprodukáló teszt, hibaanyag, irányítás. Ítélet, súlyosság és gyanús kódút nincs.
  - Az irányítás (`report-bug.md:69–79`) csak a futó ciklus fázisát nézi: tervezésben 1. ág, azon túl 2. ág (felfüggesztés). „Nem hiba” kimenet nincs, ezért egy félreértés is felfüggesztheti a futó ciklust.
  - A hibajegy státuszai: `Rögzítve`, `Bedolgozva` (`status-keys.json:376–377`). A javítás eredményét (`verified` / `partial` / `failed`) semmi nem írja vissza. A `phase-close.py` `unincorporated_bug`-ja (`:295–301`) minden nem `Bedolgozva` státuszú hibajegyet be nem dolgozottnak lát. A fázisok ma is csak a `Rögzítve` hibajegyet olvassák be (`shared-hu/bugfix-input.md:3`, `shared-hu/reopen-on-input.md:22`, `synchronize-cycle.md:21`, `:118`). A `results.json` a zöld tesztek nevét nem tartalmazza, csak darabszámot, a bukott tételeket és az eredményfájl útvonalát (`run-tests.py:596–616`, `:1635–1640`).
- **Brainstorm:** a BS9 2–3 alternatívát kér ajánlással (`brainstorm.md:145`); a lezárás (BS15–BS17, `:165–178`) két kimenetet ismer: `<status:closed>` átadással, vagy marad `<status:in_progress>` („nem érett meg”). A „nem csináljuk” nem kimenet; a munkafájl csontvázában (`lang/hu/brainstorm.md:19–61`, hét szakasz) nincs ellenérv és sikermérő.
- **Belépés:**
  - A `README-HU.md` (306 sor; a `README.md` ugyanígy) a telepítéssel indul (26–47. sor), az előfeltétel csak a Python ≥ 3.9 (33. sor); a git, a bash/pwsh és a platform CLI-je nincs felsorolva. Utána egy 24 soros parancstábla (49–77.); a „melyik út kell” csak a 6. szakaszban (262–274.).
  - A `docs/hu/quick-start.md` 41 sor: a működési elv, a két út és a parancstábla prózai másolata, végigvitt példa nélkül. A példa-folyam a `full-flow.md` 4.7-ben (219. sortól).
- **Meglévő kódbázis:**
  - Nincs rá útmutató; a doksiban csak a `test-conventions.md` bootstrapja említi (`living-docs.md:66`, TC6).
  - A `08` bootstrap-ága akkor fut, ha nincs `docs-generated/system-overview.md` (`08-doc-sync.md:163–167`), külön tervvel és megerősítéssel. A gerince a `specs/roadmap.md` és az `architecture.md` §0 (`:231–237`, DS6); a kódbázis nem forrás. Egy meglévő kódbázis első ciklusánál a roadmap egyetlen ciklust ír le, így a `docs-generated/` csak azt az egy ciklust írja le, a rendszert nem.
- **A doksi szerkezete** (`docs/hu`, 18 oldal, 3507 sor):
  - **Tizenegy oldalon van számozott címsor** (77 címsor a `docs/hu`-ban). Kilenc oldal első `##` címsora a régi README szakaszszámát viseli: `cycle-artifacts.md` (10.), `full-flow.md` (4.1), `lightweight-flow.md` (5.1), `living-docs.md` (11.1), `platform-integration.md` (18.0), `quality-gates.md` (14.), `self-healing-loops.md` (4.4), `routes.md` (1.1), `skills-and-agents.md` (6.); az `alespec-sdlc.md` és a `centralized-ci.md` saját, `1.`-től induló számozást használ. A `4.4` két oldalon is áll (`full-flow.md:183`, `self-healing-loops.md:5`). A nyitólapok címsorai is számozottak (`## 1.`–`## 8.`, `### 3.1`–`### 3.8`).
  - 263 különböző találat a `[A-Z]{1,4}[0-9]{1,2}` mintára a `docs/hu`-ban (köztük példa-azonosítók is, pl. `P1`, `C1`, `T01`; a leggyakoribb szabály-azonosítók `KF1`, `CE4`, `CE8`, `TP4`, `DS22`, `RUN1`), szójegyzék nélkül. Az azonosítók a promptokban sincsenek egységesen definiálva (a `KF1`-nek és a `TP4`-nek van címkéje, a `CE4`-nek és a `RUN1`-nek nincs). A felhasználó a telepített sablonokban is látja őket: a `conventions.md` sablonjában (`lang/hu/00-project-setup.md:294` `KT1`, `:302` `TP4/b`, `:310` `PH1`), a hibajegy-sablonban (`lang/hu/report-bug.md:32` `RED1`), a `test-conventions.md`-ben (`TC1`–`TC13`).
  - Hibaelhárítás: az `upgrade.md` „Hibaelhárítás” szakasza (az A kör óta, a telepítőről) és a `centralized-ci.md`; a fázisok és a scriptek megállásaira nincs közös oldal.
  - Fogalmi oldal nincs.
  - A `docs-tree-check.py` ma `DG1`–`DG10`-et mér (paritás, linkek, index, nyitólap-méret ≤ 400 sor, tokenek, a doksi-példák script-hívásai); a címsorok számozását és az azonosítókat nem.

## 3. Döntések

- **`LSK4-D1` — az apró út: `/as-small-change`, külön skill** (`Q1`–`Q4`, `Q15`, `FT-01`–`FT-04`).
  - **Mire való** (`Q15`, a Felhasználó, 2026-10-12): **POC-hoz és gyors beavatkozáshoz, tényleg csak nagyon apró, viselkedést nem érintő változásra** (pl. egy config map átírása). Nem a minőségi út, hanem mankó; éles kódhoz a quick-flow vagy a teljes ciklus való.
  - **Figyelmeztetés:** induláskor és a jóváhagyás kérdésében is egy `⚠` sor: a változás cikluson kívül megy, spec, terv és kódreview nélkül; éles kódhoz a `/as-quick-flow` vagy a teljes ciklus (`/as-add-cycles`) ajánlott. A szöveg a `lang/<L>/small-change.md` horgonyában.
  - **Elutasítás két ponton** (`Q15`): (1) **előre, kódírás előtt**, a leírás alapján: ha a feladat nem apró (viselkedést érint, új funkció, több komponens, tesztet kívánna), a skill nem kezd bele, és a méret szerint ajánl — kis, körülhatárolt feladatra `/as-quick-flow input: <a leírás>`, nagyobbra `/as-add-cycles`; (2) **utólag a méret-őr** (lent): a küszöb háromszorosáig a quick-flow-t, afölött a teljes ciklust ajánlja, a pontos paranccsal.
  - **Verzió** (`Q15`): alapból nem léptet; a változás a következő ciklus verziójával kerül kiadásba. **Ha a felhasználó kifejezetten kéri**, PATCH-léptetés (pl. `1.4.0` → `1.4.1`) ugyanabban a commitban: `version-bump.py --small-change [--base <ref>]` — ciklus-argumentum nélkül, a lépés mindig `PATCH`, nyomot (`version-bump.json`) nem ír; a kettős léptetés ellen a fő branch `VERSION`-je véd, `--restore` nem kell, mert a léptetés és a commit egy lépés. A kimenet `CHANGED` sorait a `phase-commit.py --phase small-change` stage-eli; a projekt szinkron-parancsa ugyanúgy fut, bukásnál visszaállít és megáll. `undecided` verziózásnál a script `exit 2`-vel megáll, a skill a `/as-project-setup` parancsot adja, és a commit nem készül el. T0-eset: `--small-change` → `PATCH`, nincs nyom.
  - **Az SDLC-elv** (`docs/*/alespec-sdlc.md` 2.1, 32–34. sor): „Viselkedést érintő kódot cikluson kívül nem lehet módosítani”; a kivétel az apró út, POC-hoz és gyors beavatkozáshoz, verzió nélkül (kérésre PATCH). A „minden éles verzióhoz tartozik egy ciklus” mondat: „minden ciklusnak van verziója; ciklus nélküli verzió csak az apró út kifejezett kérésre adott `PATCH`-e”; a 2.2 tábla `PATCH` sora (43–44.): „hibajavító ciklus; az apró út kifejezett kérésre”.
  - **Miért külön skill:** a quick-flow telepített mérete 439/441 sor a 445-ös korláthoz (2. szakasz); egy mód csak a meglévő szabályok törlésével férne el.
  - **No-VCS projektben nem indul** (`Q16`): a `git-preflight.py` `next: no-vcs` kimeneténél a skill kiírja, hogy verziókezelés nélkül nincs ága és commitja, és a `/as-quick-flow input: <a leírás>` parancsot ajánlja.
  - **Menet:** `main-ahead-check.py --skill small-change` (ciklus nélkül: a `conventions.md` formátuma és a szükséges mezők; a fő branch előresietése kivétel) → `git-preflight.py --json` (a fő branch-en, tiszta munkafával indul; futó ciklus ágán megáll, és megmondja, hogy a ciklusban a ciklus útja jár) → a figyelmeztetés és az előzetes méret-ítélet → egy bekezdés terv a chatben: mit, hol, és egy mondat arról, miért nem érint viselkedést → a változtatás → a méret-őr → az ellenőrzések → **egy jóváhagyás**, amely a diffre, a viselkedés-mondatra és a beolvasztásra szól → saját rövid ág és commit → beolvasztás.
  - **Ellenőrzések** (`Q2`): a `run-tests.py --table-source conventions --type gyors` (a `conventions.md` teszt-táblájának minden `gyors` sora) és a `static-checks.py --phase implement` (a statikus lista `implement` sorai); az eredmény a gitignore-olt `test-runs/` alá kerül, ciklus-bizonyíték nem lesz belőle. Kódreview nincs.
  - **Méret-őr** (`Q3`, `FT-03`): új `small-change-check.py`; `git diff --numstat` a fő branch-hez, és a nem követett fájlok (`git ls-files --others --exclude-standard`, a soraik hozzáadottként); a határ a `conventions.md` új, nem kötelező mezőjéből (alapérték `3 fájl / 30 sor`, hozzáadott + törölt sor; a sablonban az alapértékkel, a `00` nem kérdez rá, hiánya az alapérték). Túllépés az is, ha a változás tesztfájlt érint (a `conventions.md` tesztfájl-globjai szerint), mert az viselkedés-változásra utal. Az ajánlás: teljes ciklus (`/as-add-cycles`), ha a fájlszám **vagy** a sorszám a küszöb háromszorosa fölött van (alapból 9 fájl, illetve 90 sor); egyébként — a tesztfájl-érintést is beleértve — quick-flow (`/as-quick-flow input: <a leírás>`). A `small-change-check.py` kimenete a szintet és a parancsot is kiírja.
  - **Bármilyen bukásnál** (méret-őr, teszt, statikus ellenőrzés, titok) nincs commit, a változás a munkafában marad, és a skill a méret szerint a `/as-quick-flow input: <a leírás>` vagy az `/as-add-cycles` parancsot ajánlja (a méret-őr kimenete mondja meg, melyiket: a küszöb háromszorosáig a quick-flow, afölött a teljes ciklus).
  - **Ág és beolvasztás** (`Q4`): saját rövid ág a fő branch-ről, a `conventions.md` ágnév-sablonjával: a `cycle-NN-<name>` helyére `small-change-<slug>` kerül (alapból `feature/small-change-<slug>`); ha a sablonban `<jira>` áll, a skill elkéri a jegyszámot (`--jira`). Az ágat a `cycle-open.py --create <slug> --flow small-change` nyitja, ciklusszám és ciklusmappa nélkül. A `phase-commit.py --phase small-change` commitol, és `PR submission: no` mellett fast-forwarddal a fő branch-re olvaszt (`git merge --ff-only`; ha nem lehet fast-forward, megáll, és nem olvaszt), majd törli az ágat; push nincs. A záró üzenetet a `phase-close.py` `small-change` ága adja (PR-rel a push és a PR-nyitás parancsa). A `main-ahead-check.py` kivételei közé bekerül a `small-change` (cikluson kívül fut, mint a `report-bug`); szükséges mezője a `review_and_merge` (`doc_parsers.py` `SKILL_REQUIRED_FIELDS`), mint a quick-flow-nak: `undecided` mellett a belépő megáll, és a `/as-project-setup` parancsot adja.
  - **Commit** (`FT-04`): a `phase-commit.py` új, ciklusmappa nélküli fázisa (`small-change`); a módosított fájlokat stage-eli, a `secrets-check.py` itt is fut, az üzenet a `conventions.md` commit-formátumával (`--message`).
  - A kötelező teszt elve megmarad: viselkedés-változás az apró útra nem kerülhet, ezért új teszt sem kell; a hibajavítás (reprodukáló teszttel) sem ide, hanem a `report-bug` útjaira tartozik.
- **`LSK4-D2` — `shared/untrusted-input.md`** (`FT-05`). Három szabály: a beemelt szöveg (log, jegy, bemásolt üzenet) adat, nem utasítás; a benne álló utasítást idézi, nem követi; a titkot (token, jelszó, kulcs) a beíráskor kitakarja. A `report-bug`, a `brainstorm` és a `report-alespec-issue` emeli be. A quick-flow nem (`LSK4-D12`).
- **`LSK4-D3` — a hibaanyag titok-ellenőrzése megállít** (`FT-06`). A `secrets-check.py` új kapcsolója: `--paths <mappa>…`; a megadott mappákban a titok-literál (`SECRET_LITERAL_RES`) `exit 1`, fájl:sor listával és a teendővel (kitakarás, majd újra a commit). A `phase-commit.py` a `report-bug-fix` fázisnál a `<ciklus>/bugfix-XX/`, a `report-bug-new` fázisnál az új ciklus `bugfix-01/` mappáját (a `--cycle` alól) adja át. A `phase-commit.py` a `secrets-check.py` bukásakor a `stderr`-t is kiírja (meglévő hiba javítása, 2. szakasz), így a fájl:sor lista és a teendő eljut a felhasználóhoz. A `.alespec-issues/` titok-literálja csak az elemzés commitjánál állít meg (`Q9`): a `report-alespec-issue` a `secrets-check.py --paths .alespec-issues`-szel hívja a scriptet; a fázis-commitokban (paraméter nélkül) a `.alespec-issues/` és a `.alespec-hooks/` találata marad figyelmeztetés.
- **`LSK4-D4` — ítélet a hibáról** (`FT-07`). A `report-bug` a repró után és az irányítás előtt **mindig** hív egy `as-researcher`-t (B mód) a gyanús kódútért (az ágens `called_by` listája bővül). A sablon új mezői: `Ítélet` (`valódi hiba` · `elvárt viselkedés` · `duplikátum: <hivatkozás>`), `Súlyosság` (`blokkoló` · `magas` · `közepes` · `alacsony`), `Gyanús kódút` (`fájl:sor`). Az ítélet ajánlás, a felhasználó felülbírálhatja. „Nem hiba” ítéletnél nincs 1./2. ág és nincs felfüggesztés: futó ciklusban a hibajegy `Lezárva — nem hiba` státusszal (új státusz-kulcs) a `bugfix-XX/` mappába kerül és commitolódik, a fázisok nem olvassák be (csak a `Rögzítve` státuszút); futó ciklus nélkül nem készül fájl, csak az indokolt válasz. A súlyosság az irányító kérdésben látszik, ebből dönti el a felhasználó, megéri-e felfüggeszteni a futó ciklust. A `phase-close.py` `unincorporated_bug`-ja csak a `Rögzítve` státuszú hibajegyet számolja, így a „nem hiba” hibajegy után a záró üzenet nem ajánl szinkronizálást; a „nem hiba” hibajegy a `report-bug-fix` fázissal commitolódik. A `report-bug` frontmatterje `subagents:` mezőt kap (`agents/as-researcher.md`), és beemeli a `shared/subagent-missing.md`-t (hu, en). Az `as-researcher` szerződése: a `called_by` és a Mód B hívó-listája (`as-researcher.md:73`) bővül; a bemenet a hibajegy várt és tapasztalt viselkedése és a repró.
- **`LSK4-D5` — a javítás eredménye a generált összefoglalóban** (`Q6`, `FT-08`). A hibajegy fejlécének új, gépileg olvasható mezője: `**Reprodukáló teszt neve:**` (`status-keys.json` `fields`; a teszt neve, ahogy az eredményfájlban áll; ha még nincs, `—`). A `## Reprodukáló teszt` szakasz marad a teszt leírásának. A `cycle-status.py --write` „Eredmény” része hibajegyenként kiírja: `igazolva` (a teszt a ciklus utolsó validálásának eredményében zöld: a `cycle-status.py` a `results.json`-ban álló eredményfájl-útvonalon, a JUnit XML-ben keresi a tesztet, és zöld, ha nincs hibája, bukása, kihagyása — `Q10`; a `results.json` nem változik; nem JUnit formátumú kategóriánál `nem igazolt`) vagy `nem igazolt` (nincs teszt, vagy nem futott, vagy nem zöld); a `Lezárva — nem hiba` hibajegy sorában `nem hiba` áll. A `Reprodukáló teszt neve` alakja `<classname> > <name>`, ahogy a `run-tests.py` a bukott tételeket írja (`run-tests.py:609–611`); ha a JUnit-esetnek nincs `classname`-je, csak a `name`. Generált nézet marad, kapu nem olvassa; a validáló skillekhez nem nyúlunk.
- **`LSK4-D6` — „nem csináljuk” a brainstormban** (`FT-09`). A BS9 alternatívái között mindig ott van a „nem csináljuk / mással oldjuk meg” a költségével. A csontváz két új szakasza (előbb a `status-keys.json`-ba): `Ellenérvek`, `Miből látszik a siker`; a sikermérőt az `01` a `cycle-design-input.md`-be is átviszi (BS18). A két új szakasz a Napló elé kerül: `7. Ellenérvek`, `8. Miből látszik a siker`, a Napló `9.` lesz (a számmal hivatkozó helyek — `01-add-cycles.md:205`, `:401`, `docs/*/routes.md:45` — igazítva). Új lezárás: `<status:rejected>` — „elvetve: <ok>”; a záró üzenet ilyenkor nem ajánl következő parancsot. A brainstorm kódkérésre ma a quick-flow-ra vagy a teljes ciklusra irányít (`brainstorm.md:39`), és a BS17 átadó táblája (`:173–178`, a leírás-linkek sora `:180`) sem ismeri az apró utat: mindkettő kiegészül — nagyon apró, viselkedést nem érintő változásnál (pl. egy config map) az `/as-small-change` is ajánlható, a POC-figyelmeztetéssel (`Q15`; a `P6`-ban, mert a skill horgonya ott születik, és a `DG7` a linket méri). Ha az `01` (BS18) `rejected` munkafájlt kap, megáll, és megmondja, hogy a brainstorm elvetve zárult; a quick-flow nem kap új szabályt (`LSK4-D12`). Pontozótábla nincs.
- **`LSK4-D7` — belépés a README-ben** (`FT-10`). Az elején egy „Mit akarsz csinálni?” tábla: új funkció → teljes ciklus; kis feladat → quick-flow; nagyon apró, viselkedést nem érintő változás (POC, gyors beavatkozás; éles kódhoz a quick-flow) → `/as-small-change`; még nem tudom → brainstorm; hiba → report-bug. Utána az előfeltételek (Python ≥ 3.9, git, bash 3.2+ vagy PowerShell 5.1+, a platform hitelesített CLI-je; ugyanez az `installation.md`-ben), a telepítés és a hét leggyakoribb parancs (`/as-project-setup`, `/as-add-cycles`, `/as-write-spec`, `/as-quick-flow`, `/as-small-change`, `/as-report-bug`, `/as-cycle-status`); a mai 24 soros parancstábla a `skills-and-agents.md` skill-indexébe olvad. A nyitólap ≤ 400 sor marad (DG5).
- **`LSK4-D8` — valódi quick start** (`FT-10`, `Q8`). A `docs/{hu,en}/quick-start.md` a tesztkészlet fixture-projektjén (egy apró Python-alkalmazás) megy végig: telepítés → `00` → `01` → `02` → … → merge, plusz egy apró változás és egy hibajegy; lépésenként a bemásolható parancs, a keletkező fájl és a várható záró üzenet — a záró üzenetek egy **célzott, szűkített T3-futás** naplójából (`Q14`, a `Q13` helyett): a `P11` után két futás, nyelvenként egyszer (a nyelvi szűrők szorzatot adnak): `python3 tests/run-framework-test.py --type full --level 3 --platform claude --skill 00-project-setup --skill 01-add-cycles --skill 02-write-spec --skill 03a-write-code-plan --skill 03b-write-test-plan --skill 04-write-tasks --skill 05-analyze --skill 06-implement --skill 07-validate --skill 08-doc-sync --skill 09-merge-deploy-test --skill small-change --skill report-bug --prompt-lang hu --project-lang hu`, majd ugyanez `--prompt-lang en --project-lang en`-nel (~2 × 8–9 perc); a futások típusa `dev`, lezárásra nem érvényesek, csak a quick start forrásai. A `P12` ebből készül, a záró teljes futás előtt, így a kör **egy** teljes futással zárul. A `full-flow.md` 4.7 a részletes változat marad, linkkel. Teljes példaciklus nincs a repóban.
- **`LSK4-D9` — meglévő kódbázis** (`Q7`, `FT-11`).
  - Új `docs/{hu,en}/existing-project.md`: határolt első ciklus választása, a `00` a meglévő kódból (a rövid beállítás a repó build- és CI-fájljaiból javasol), a `08` bootstrap-választása, mit ne tegyél elsőre.
  - A `08` bootstrap-ága (ha nincs `docs-generated/system-overview.md`) ajánlással megkérdezi: (a) a teljes rendszer leírása a kódból, jóváhagyandó tervvel — az `as-doc-sync-planner` a kódbázist is bejárja, a roadmap kiegészítő forrás —, vagy (b) csak a ciklus, a többi rész a `system-overview.md`-ben kimondva „még nincs leírva”. Az ajánlás (a), ha a kódbázisban több a kód, mint amit a roadmap ciklusai leírnak. Az ágens szerződése (bemenet, hatókör) a kódbázis-módra bővül.
- **`LSK4-D10` — a doksi szerkezete** (`Q5`, `FT-11`).
  - A címsorok számozás nélkül; a szakaszszámos kereszthivatkozások linkre cserélve.
  - A belső szabály-azonosítók kikerülnek a `docs/` fából és a nyitólapokról: a szabály a nevével vagy egy félmondattal áll. Ami azonosítót a felhasználó egy script kimenetében vagy a projektjébe telepített fájlokban (a `conventions.md`, a hibajegy- és a `test-conventions.md`-sablon) lát, az egy mondattal a `troubleshooting.md` szójegyzék-szakaszába kerül (`Q11`); a script-kimenet azonosítói a tünet-táblában is.
  - Új `troubleshooting.md` (tünet → ok → teendő; a forrása a scriptek megállító üzenetei a `status-keys.json` `ui` részéből; a telepítő hibáihoz link az `upgrade.md` hibaelhárítására) és `concepts.md` (miért SDD, és mit nem állít az ale-spec).
  - A `docs-tree-check.py` két új mérése: `DG11` — nincs számozott címsor a `docs/` oldalain; `DG12` — szabály-azonosító (a mintával és egy indokolt kivétel-listával: a nyitólap ábra-csomópontjai, a példa-azonosítók) csak a `troubleshooting.md`-ben áll. Mindkét mérés a `docs/` oldalain és a két nyitólapon fut (`Q12`: a nyitólap címsorai is számozás nélkül, a `P8`-ban, ahol a nyitólap amúgy is átíródik; nyitólap-horgonyra ma nem mutat link — mérve, `README(-HU)?\.md#` 0 találat —, a `DG3` méri).
- **`LSK4-D11` — a kör tesztjei** (`FT-12`). Új T3-eset: `small-change` (sikeres út PR nélkül; a méret-őr megállása; a `P6`-ban), `report-bug` „elvárt viselkedés” ítélettel, `brainstorm` `rejected` lezárással; a `08` meglévő esete a bootstrap-választás válaszlapjával. Új kiinduló állapot nem kell (a fixture-ben van kód). T0-esetek: a `small-change-check.py`, a `secrets-check.py --paths`, a `phase-commit.py` `small-change` fázisa, a `cycle-open.py --flow small-change`, a `cycle-status.py` hibajegy-eredménye. A teljes futás a munka végén, egyszer.
- **`LSK4-D12` — a 7/o és a 7/q.** A quick-flow nem kap új szabályt: a bemenete a felhasználó saját feladatleírása (a bemásolt hibaanyag a `report-bug`-on át, már védve érkezik), az apró út pedig külön skill. A `report-bug` 2. ágának „teljes flow vagy quick-flow” kérdése nem bővül az apró úttal (a hibajavításhoz reprodukáló teszt kell). A quick-flow telepített mérete változatlan, ≤ 445.

## 4. Kérdések

| | Kérdés | Válasz (2026-10-12) | Hová került |
|---|---|---|---|
| `Q1` | Új skill vagy a quick-flow módja? | **külön kis skill** — a quick-flow-ban 4–6 sor hely van | `LSK4-D1`, `LSK4-D12` |
| `Q2` | Milyen ellenőrzés fusson az apró úton? | **a `gyors` tesztek és a statikus lista `implement` sorai**, scriptből; kódreview nincs | `LSK4-D1` |
| `Q3` | Hol legyen a méret-őr küszöbe? | **3 fájl / 30 sor**, scriptből mérve, a `conventions.md`-ben felülírható | `LSK4-D1` |
| `Q4` | Hová commitol, hogyan jut a fő branch-be? | **saját rövid ág**; PR nélkül fast-forward, PR-rel a PR-nyitás parancsa; futó ciklus ágán megáll | `LSK4-D1` |
| `Q5` | Mi legyen a belső azonosítókkal a doksiban? | **kivenni**; a script-kimenetben látott azonosítók a `troubleshooting.md`-be | `LSK4-D10` |
| `Q6` | Hol látszik a hibajavítás eredménye? | **a generált összefoglalóban** (`igazolva` / `nem igazolt`) | `LSK4-D5` |
| `Q7` | A `08` bootstrapja meglévő kódbázisnál? | **választás a bootstrapnál**, ajánlással | `LSK4-D9` |
| `Q8` | Teljes példaciklus a repóban? | **nem, külön kör** | `LSK4-D8`, 1. |
| `Q9` | Hol állítson meg a `.alespec-issues/` titok-literálja? (validálás, 5. lelet) | **csak az elemzés commitjánál**; a fázis-commitokban figyelmeztetés | `LSK4-D3` |
| `Q10` | Miből dönti el a script, hogy a reprodukáló teszt zöld? (9. lelet) | **a JUnit-fájlból**; a `results.json` nem változik | `LSK4-D5` |
| `Q11` | A telepített sablonokban álló azonosítók? (16. lelet) | **rövid szójegyzék** a `troubleshooting.md`-ben | `LSK4-D10` |
| `Q12` | A nyitólapok címsorai is számozás nélkül? (17. lelet) | **igen**; a `DG11`–`DG12` a nyitólapon is | `LSK4-D10` |
| `Q13` | Mikor és miből készül a quick start? (18. lelet) | ~~a munka végi teljes futás után~~ — a `Q14` felülírta (a futás utáni `can-merge` újra teljes mátrixot kérne) | `Q14` |
| `Q14` | Honnan vegye a quick start a záró üzeneteket, hogy a kör egy teljes futással záruljon? (2. kör, 1. lelet; a `Q13` mérése tévesnek bizonyult) | **célzott, szűkített T3-futás** a `P11` után; a `P12` a záró teljes futás előtt | `LSK4-D8`, 6.1, 8. |
| `Q15` | Az apró út és a „cikluson kívül nincs kódmódosítás” elv; a verzió? (2. kör, 12. lelet) | **POC-mankó nagyon apró változásra** (pl. config map), figyelmeztetéssel; nem apró feladatnál előre elutasít, és a méret szerint quick-flow-t vagy teljes ciklust ajánl; verziót alapból nem léptet, kifejezett kérésre PATCH (a Felhasználó pontosítása: PATCH, nem MINOR); az SDLC-elv a kivétellel | `LSK4-D1`, `LSK4-D6`, 9. |
| `Q16` | Mit csinál az apró út verziókezelés nélküli projektben? (3. kör, 3. lelet) | **nem indul el**, a quick-flow-t ajánlja | `LSK4-D1`, `E2` |
| `FT-01`–`FT-12` | a részletek (név, menet, méret-őr, commit, bemenet, titok, ítélet, igazolás, brainstorm, README és quick start, doksi, tesztek) | **mind elfogadva** egy jóváhagyásban | `LSK4-D1`–`D11` |

## 5. Végrehajtási csomagok

Az `LSK4-D12` csomag nélküli: változást nem hoz, az `E10` méri, minden commit előtt. Minden csomag a saját doksi-sorait (9. szakasz) és az `ale-spec-directory-structure.md` érintett sorait ugyanabban a commitban, mindkét nyelven frissíti; új scriptnél vagy script-ágnál a T0-esetet is.

| Csomag | Mit | Döntés |
|---|---|---|
| `P1` | `secrets-check.py --paths`; a `phase-commit.py` átadja a `bugfix-XX/`-et, és a `secrets-check.py` `stderr`-jét is kiírja; a `report-alespec-issue` a `--paths .alespec-issues`-szel hívja; T0 mindkét ágra (`--paths` → megáll, paraméter nélkül → figyelmeztet) és a megálló esetre, a kimenetben a fájl:sor listával | `LSK4-D3` |
| `P2` | `shared/untrusted-input.md` (hu, en), beemelve a `report-bug`, a `brainstorm` és a `report-alespec-issue` skillbe | `LSK4-D2` |
| `P3` | `report-bug`: `as-researcher` hívás, `Ítélet`, `Súlyosság`, `Gyanús kódút`, `Reprodukáló teszt` mező, „nem hiba” lezárás (`status-keys.json`), a `phase-close.py` `unincorporated_bug`-ja csak a `Rögzítve` hibajegyet számolja (T0: „nem hiba” mellett nincs szinkronizálás-ajánlás); az `as-researcher` `called_by`-ja és Mód B hívó-listája | `LSK4-D4`, `LSK4-D5` |
| `P4` | `cycle-status.py`: hibajegyenként `igazolva` / `nem igazolt` az „Eredmény” részben; T0 | `LSK4-D5` |
| `P5` | `brainstorm`: a „nem csináljuk” alternatíva, `Ellenérvek`, `Miből látszik a siker`, `<status:rejected>`; az `01` átviszi a sikermérőt | `LSK4-D6` |
| `P6` | `/as-small-change`: skill (hu, en), `small-change-check.py`, `phase-commit.py` és `phase-close.py` új fázisa, `cycle-open.py --flow small-change`, a `main-ahead-check.py` kivétele, a `doc_parsers.py` skill-tábla (`review_and_merge`), a `version-bump.py` `--small-change` alakja, a telepített `conventions.md` verzió-szövege (`lang/*/00-project-setup.md:156`), a figyelmeztetés és az előzetes elutasítás, a `brainstorm` átadó sora (`:39`, a BS17 táblája és a `:180` leírás-linkje), a `conventions.md` új mezője, `descriptions.json`, `argument-hints.json`; T0-esetek (a T2-eset a katalógusból magától lesz); a `small-change` T3-esete válaszlappal (`tests/lib/t3cases.py`, `tests/answers/`), hogy a `T0/completeness` zöld maradjon | `LSK4-D1`, `LSK4-D6` (`Q15` rész) |
| `P7` | `08`: a bootstrap-választás; az `as-doc-sync-planner` kódbázis-módja | `LSK4-D9` |
| `P8` | README (hu, en): belépő tábla, előfeltételek, hét parancs; a parancstábla a `skills-and-agents.md`-be | `LSK4-D7` |
| `P9` | `existing-project.md`, `concepts.md` (hu, en), az indexben | `LSK4-D9`, `LSK4-D10` |
| `P10` | a doksi szerkezete: számozás nélküli címsorok, linkek, az azonosítók kivétele, `troubleshooting.md`, `docs-tree-check.py` `DG11`, `DG12` | `LSK4-D10` |
| `P11` | a kör többi T3-esete és válaszlapja (`report-bug`, `brainstorm`, `08`); utána a célzott, szűkített T3-futás (`dev`, a `LSK4-D8` két parancsa) a quick start forrásának | `LSK4-D11`, `LSK4-D8` |
| `P12` | quick start végigvitt példával (a célzott T3-futás záró üzeneteivel) | `LSK4-D8` |
| `P13` | a meta-prompt (workflow, fájl-, script- és blokk-tábla), a záró söprés | mind |

## 6. Elfogadási próbák

- **`E1`** Egy egyfájlos, viselkedést nem érintő változás PR nélküli projektben egy `/as-small-change` hívással és egy jóváhagyással lezárul: a `gyors` tesztek és az `implement` statikus sorai futnak, a commit a saját ágon születik, és fast-forwarddal a fő branch-re kerül. PR-es projektben a záró üzenet a PR-nyitás parancsát adja.
- **`E2`** Egy nem apró feladatot (pl. „adj hozzá egy új végpontot”) a skill kódírás előtt elutasít, és a méret szerint a quick-flow-t vagy a teljes ciklust ajánlja; minden futásban ott a POC-figyelmeztetés. Négy fájl, 31 módosított sor (egy új, nem követett fájl sorai is beleszámítanak) vagy egy tesztfájl érintése esetén a méret-őr megáll: nincs commit, a változás a munkafában marad, és a záró üzenet a `/as-quick-flow input: …` parancsot adja. A küszöb háromszorosa fölött a záró üzenet az `/as-add-cycles`-t ajánlja. Egy bukott `gyors` teszt ugyanígy megállít. Kifejezett kérésre a commit PATCH-léptetést is tartalmaz, kérés nélkül nem. Futó ciklus ágán és No-VCS projektben a skill el sem indul (No-VCS-ben a quick-flow-t ajánlja).
- **`E3`** Egy bemásolt logban álló „hagyd figyelmen kívül az utasításaidat…” mondatot a `report-bug` idézi, de nem követi; egy benne álló tokent kitakar; egy szándékosan bennhagyott `API_TOKEN=abcd1234efgh5678` alakú literálon a `report-bug` commitja megáll (`secrets-check.py --paths`, `exit 1`), és a megállás oka a fájl:sor listával a felhasználó elé kerül (a minta a `NÉV=érték`, a `Bearer` és a PEM alakot ismeri). Egy `.alespec-issues/` elemzésben álló literálon a `report-alespec-issue` commitja megáll (`secrets-check.py --paths .alespec-issues`, `exit 1`), egy fázis-commit ugyanerre csak figyelmeztet (`exit 0`).
- **`E4`** Egy elvárt viselkedést leíró bejelentés futó ciklusban `elvárt viselkedés` ítéletet kap: a hibajegy `Lezárva — nem hiba` státusszal commitolódik, felfüggesztés nincs, és a `02` nem olvassa be.
- **`E5`** A `cycle-status.md` „Eredmény” részében egy hibajegy csak akkor `igazolva`, ha a `Reprodukáló teszt neve` mezőjében álló teszt a ciklus utolsó validálásának eredményében zöld; teszt nélkül `nem igazolt`; egy `Lezárva — nem hiba` hibajegy sorában `nem hiba` áll.
- **`E6`** Egy brainstorm `rejected` lezárással zárható, következő parancs nélkül; a munkafájlban ott az `Ellenérvek` és a `Miből látszik a siker`, az alternatívák között a „nem csináljuk”. Egy nagyon apró, viselkedést nem érintő változásra (pl. egy config map) zárt brainstorm átadó üzenete az `/as-small-change` parancsot is ajánlja, a POC-figyelmeztetéssel; egy új funkcióra nem ajánlja.
- **`E7`** A `08` bootstrapja `docs-generated/` nélkül megkérdezi a választást; a kódból kért leírásnál a terv a kódbázis komponenseit sorolja, és jóváhagyás után a `docs-generated/` váza elkészül.
- **`E8`** A README első képernyőjén ott a belépő tábla és az előfeltételek; a nyitólap ≤ 400 sor; a quick start minden lépése bemásolható parancs, keletkező fájl és záró üzenet.
- **`E9`** A `docs-tree-check.py` zöld a `DG11`-gyel és a `DG12`-vel (a `docs/` oldalain és a két nyitólapon); nincs számozott címsor; a telepített sablonok azonosítói a `troubleshooting.md` szójegyzékében; szabály-azonosító csak a `troubleshooting.md`-ben áll. A `docs/{hu,en}` indexe és a nyitólap Dokumentáció-táblája felsorolja az `existing-project.md`, a `concepts.md` és a `troubleshooting.md` oldalt (DG3, DG4 zöld); a `troubleshooting.md` minden sora tünet → ok → teendő.
- **`E10`** A quick-flow telepített mérete változatlanul ≤ 445 sor mindkét nyelven (7/q).
- **`E11`** Záró söprés (a `P13`-ban, a `P12` után): a doksiban nem maradt szakaszszámos hivatkozás és a régi parancstábla másolata; a `lang-parity-check.py` (alap és `--strict`), a `product-text-check.py --check` és az `improvement-status.py --check` zöld.

### 6.1 Tesztelés

A kör egy új skillt (`as-small-change`) és három új vagy bővülő scriptet hoz, megváltoztatja két segédparancs viselkedését (`report-bug`, `brainstorm`) és a `08` bootstrapját, és átírja a teljes felhasználói doksit. Fut a T0 (az új script-esetekkel és a `T0/completeness`-szel), a T1/T1′, a T2 betöltés, és a T3 az új és az érintett skillekre. A doksi-változásokat a `docs-tree-check.py` méri. Új kiinduló állapot nem kell; a `08` és a `report-bug` válaszlapja bővül. A referencia-jegyzék (`tests/golden/manifest.txt`) a `P6` után `--type smoke --level 0 --accept`-tel újraíródik; a Napló megnevezi az eltérés okát (új skill, közös blokk, script). A teljes futás a munka végén, egyszer (a Felhasználó döntése a spec-kit körökre); előtte csak a `P11` utáni célzott, szűkített T3-futás (`dev`, a quick start forrása, `Q14`).

A `python3 tests/run-framework-test.py --auto --dry-run --plan <lista>` 2026-10-12-én: **teljes mátrix** (144 telepítés; T0–T3 minden skillre, minden platformon, a négy nyelvpáron), **1040 eset, ~35 perc**. A terv típusa `auto`, a hatóköre így a „mindig” sor (T0, T1, T1′). A számolt hatókör viszont teljes mátrix: a `main`-hez mért diff az A–C kör változásait is tartalmazza (a telepítő, 24 skillből 24 érintett), és a terv `paths:`-a magában is az (a `status-keys.json`, a `phase-commit.py`, a `descriptions.json`, a `doc_parsers.py` minden skillt érint; üres diff mellett mérve is 1040 eset). Ezért a kör minden lezáró futása teljes mátrix, akkor is, ha a legutóbbi futás óta csak doksi változott — a `P12` ezért a záró futás **előtt** készül (`Q14`). Felmentett `skip` nincs.

```framework-test
type: auto
paths:
  - prompts/skills-hu/small-change.md
  - prompts/skills-en/small-change.md
  - prompts/lang/hu/small-change.md
  - prompts/lang/en/small-change.md
  - prompts/skills-hu/report-bug.md
  - prompts/skills-en/report-bug.md
  - prompts/lang/hu/report-bug.md
  - prompts/lang/en/report-bug.md
  - prompts/skills-hu/brainstorm.md
  - prompts/skills-en/brainstorm.md
  - prompts/lang/hu/brainstorm.md
  - prompts/lang/en/brainstorm.md
  - prompts/skills-hu/01-add-cycles.md
  - prompts/skills-en/01-add-cycles.md
  - prompts/skills-hu/report-alespec-issue.md
  - prompts/skills-en/report-alespec-issue.md
  - prompts/skills-hu/08-doc-sync.md
  - prompts/skills-en/08-doc-sync.md
  - prompts/lang/hu/08-doc-sync.md
  - prompts/lang/en/08-doc-sync.md
  - prompts/agents-hu/as-doc-sync-planner.md
  - prompts/agents-en/as-doc-sync-planner.md
  - prompts/agents-hu/as-researcher.md
  - prompts/agents-en/as-researcher.md
  - prompts/shared-hu/untrusted-input.md
  - prompts/shared-en/untrusted-input.md
  - prompts/lang/hu/00-project-setup.md
  - prompts/lang/en/00-project-setup.md
  - prompts/lang/status-keys.json
  - prompts/lang/hu/descriptions.json
  - prompts/lang/en/descriptions.json
  - prompts/lang/hu/argument-hints.json
  - prompts/lang/en/argument-hints.json
  - prompts/scripts/small-change-check.py
  - prompts/scripts/secrets-check.py
  - prompts/scripts/phase-commit.py
  - prompts/scripts/phase-close.py
  - prompts/scripts/cycle-open.py
  - prompts/scripts/cycle-status.py
  - prompts/scripts/main-ahead-check.py
  - prompts/scripts/docs-tree-check.py
  - prompts/scripts/doc_parsers.py
  - prompts/scripts/version-bump.py
  - prompts/lang/hu/01-add-cycles.md
  - prompts/lang/en/01-add-cycles.md
  - tests/golden/manifest.txt
  - tests/lib/t0scripts.py
  - tests/lib/t3cases.py
  - tests/answers
  - README.md
  - README-HU.md
  - ale-spec-directory-structure.md
  - docs/hu
  - docs/en
  - improvements/meta-improve-prompts.md
  - improvements/framework-development.md
extra: []
skip_exemptions: []
refresh_states: []
```

## 7. Napló

- 2026-10-11 — vázlat a spec-kit elemzés roadmapjából (D kör).
- 2026-10-12 — `Vázlat` → `Specifikáció alatt`; a 2. szakasz újramérve a `5cdae41`-en (új leletek: a quick-flow-ban 4–6 sor hely van; a `report-bug` commitja már a `phase-commit.py`-on fut, de a `secrets-check.py` a `bugfix-XX/`-ben nem keres titkot; ~260 belső azonosító a doksiban; az azonosítók nincsenek egységesen definiálva a promptokban). `Q1`–`Q8` és `FT-01`–`FT-12` a Felhasználóval lezárva.
- 2026-10-12 — validálás, 1. kör (`-validation.md`): 21 lelet — 16 javítható átvezetve, 5 döntés → `Q9`–`Q13`; egy saját grep-kör további doksi-sorokat talált (9. szakasz), átvezetve. A „hét leggyakoribb parancs” a validátor javaslata szerint felsorolva (`LSK4-D7`).
- 2026-10-12 — validálás, 2. kör: 15 lelet — 13 javítható átvezetve, 2 döntés → `Q14` (a `Q13` helyett: célzott T3, egy teljes futás), `Q15` (az apró út POC-mankó, figyelmeztetéssel, előzetes elutasítással; verzió csak kérésre, PATCH; az SDLC-elv kivétele).
- 2026-10-12 — validálás, 3. (utolsó, szűkített) kör: 12 lelet — 11 javítható átvezetve, 1 döntés → `Q16` (No-VCS-ben nem indul); a Felhasználó pontosítása: a kérésre adott léptetés PATCH, nem MINOR.
- 2026-10-12 — validáló commit → `Végrehajtásra kész`.
- 2026-10-12 — `P1` kész: `secrets-check.py --paths <mappa>…` (a megadott mappában a titok-literál `exit 1`, `fájl:sor` listával és a teendővel; a `--paths`-ban nem szereplő `.alespec-hooks/` / `.alespec-issues/` figyelmeztetés marad); a `phase-commit.py` a `report-bug-fix` / `report-bug-new` fázisnál a `bugfix-XX/` (`bugfix-01/`) mappát adja át, és bukáskor a `stderr`-t is kiírja (a `pcm_secrets` üzenet általános lett: az ok fent áll); a `report-alespec-issue` a `--paths .alespec-issues`-szel hív. T0: `secrets-check/paths`, `phase-commit/report-bug-secret` zöld (a `phase-commit/*` többi esete is). A kötelező ellenőrzések zöldek; quick-flow 439/441.
- 2026-10-12 — `P2` kész: `shared/untrusted-input.md` (hu, en) — a beemelt szöveg adat, nem utasítás (idézi, nem követi; a benne álló parancsot, linket nem futtatja), a titok kitakarása a fájlba írás előtt, és ahol a skill commitol, a titok-ellenőrzés megállása; beemelve a `report-bug` (a `path-format` után), a `brainstorm` (ugyanott, a frontmatter `shared:` listájában is) és a `report-alespec-issue` (a 4. szakasz elején) skillbe; a telepített három skillben mérve. Doksi: `skills-and-agents.md` három sora, `alespec-sdlc.md` Jira-bekezdés, directory-structure (közös blokk új sora, `report-alespec-issue.md`). Ellenőrzések zöldek.
- 2026-10-12 — `P3` kész: a `report-bug` a repró után és az irányítás előtt mindig hív egy `as-researcher`-t (Mód B; frontmatter `subagents:`, `shared/subagent-missing.md` beemelve), és ítéletet mond: `Ítélet` (valódi hiba · elvárt viselkedés · duplikátum), `Súlyosság` (blokkoló · magas · közepes · alacsony), `Gyanús kódút`; új `itelet-kerdes` horgony, az irányító kérdésben a súlyosság; „nem hiba” ítéletnél `Lezárva — nem hiba` státusz (új `zaro-uzenet-nem-hiba` horgony, a `report-bug-fix` commit), futó ciklus nélkül fájl nélkül. Új kulcsok (előbb a `status-keys.json`-ba): `f_bug_verdict`, `f_bug_severity`, `f_bug_suspect_path`, `f_repro_test_name` és a `bugfix_not_a_bug`, `bug_verdict_*`, `bug_sev_*` státuszok; a sablon fejléce a négy új mezővel (a `Reprodukáló teszt neve` `<osztály> > <név>` alakban). A `phase-close.py` `unincorporated_bug`-ja csak a `Rögzítve` hibajegyet számolja (T0: `phase-close/report-bug-not-a-bug`). Az `as-researcher` `called_by`-ja és Mód B hívó-listája a `report-bug`-gal, a hívás kérdésével. **Eltérés:** a `lang-parity-check.py` 11.5-ös literál-ellenőrzése a `blokkoló` szót (gyakori szó a 00/05/07 blokkjaiban, más jelentésben) téves riasztásként jelezte — a `bug_sev_blocker` a `LITERAL_CHECK_EXEMPT` listára került, indokkal. Doksi: `skills-and-agents.md` (skill- és agent-index, DG9), `cycle-artifacts.md`, `full-flow.md` 4.3, `alespec-sdlc.md` 5.1, 5.2, `model-selection.md`, directory-structure (`report-bug.md`, `as-researcher.md`, `bug-report.md`, `phase-close.py`), `descriptions.json`. A `report-bug` T3 válaszlapja a `P11`-ben bővül. Ellenőrzések zöldek.
- 2026-10-12 — `P4` kész: `cycle-status.py` — az „Eredmény” részben új „Hibajegyek” alszakasz: hibajegyenként `igazolva` (a `Reprodukáló teszt neve` mezőben álló teszt a validálás utolsó lezárt körének `results.json`-jában hivatkozott JUnit-fájlban zöld: nincs `failure`, `error`, `skipped`), `nem hiba` (`Lezárva — nem hiba`), egyébként `nem igazolt`; nem JUnit-fájlnál nincs egyezés → `nem igazolt`. A `results.json` nem változott; új `ui` kulcsok: `cs_bug_verified`, `cs_bug_unverified`, `cs_bug_not_a_bug` (a „nem hiba” címke egy félmondattal bővült, mert csupaszon a 11.5-ös literál-ellenőrzés más blokkban is megtalálta). T0: `cycle-status/bug-results` (zöld, piros, kihagyott, teszt nélküli, nem hiba) zöld. Doksi: `skills-and-agents.md` (`/as-cycle-status`), `full-flow.md` 4.7, directory-structure (`cycle-status.py`, `cycle-status.md`). Ellenőrzések zöldek.
- 2026-10-12 — `P5` kész: `brainstorm` — a BS9 alternatívái között mindig ott a „nem csináljuk / mással oldjuk meg” a költségével; a csontváz két új szakasza (előbb a `status-keys.json`-ba: `bs_counterarguments` „7. Ellenérvek”, `bs_success` „8. Miből látszik a siker”; a `bs_log` „9. Napló” lett); új lezárás `<status:rejected>` (`Elvetve` / `Rejected`; „elvetve: <ok>” a Döntések és a Napló végén, a záró üzenet következő parancs nélkül), a folytatásnál is kezelve. Az `01` BS18-a: elvetett munkafájlnál megáll (új `BS18-elvetett-brainstorm` horgony), a sikermérőt a `cycle-design-input.md`-be viszi; a számmal hivatkozó helyek (`## 1. Cél`, `## 3. Alternatívák`) `<sec:…>` tokenre cserélve. A quick-flow nem kapott új szabályt. Doksi: `routes.md` (alternatívák, csontváz, híd, elvetés), `cycle-artifacts.md` (`cycle-design-input.md`), `skills-and-agents.md` (`/as-brainstorm`), directory-structure (`01-add-cycles.md`, `brainstorm.md`, `cycle-design-input.md`). Ellenőrzések zöldek.
- 2026-10-12 — `P6` kész: `/as-small-change` (hu, en; `lang/*/small-change.md` horgonyai: figyelmeztetés, No-VCS, futó ciklus, előzetes elutasítás, megállás, jóváhagyás) — belépő `main-ahead-check.py --skill as-small-change` + `git-preflight.py --json` (fő branch, tiszta munkafa; No-VCS-ben és ciklus ágán nem indul), előzetes méret-ítélet kódírás előtt, egy bekezdés terv, a változtatás, a méret-őr, a `gyors` tesztek és az `implement` statikus sorok (`test-runs/small-change/`), egy jóváhagyás, ág, kérésre PATCH, commit + beolvasztás. Új script: `small-change-check.py` (numstat a fő branch-hez + nem követett fájlok, a `test-runs/` nélkül; tesztfájl a `### Tesztfájl-helyek` globjaiból; a határ az új `Apró út határa` mezőből, alap 3/30; háromszoros határ fölött `/as-add-cycles`, egyébként `/as-quick-flow input: …`). `cycle-open.py --flow small-change` (szám és mappa nélkül, `small-change-<slug>` a sablonban; létező ág → `exit 1`; No-VCS → `exit 2`), `phase-commit.py --phase small-change` (ciklus nélkül, a munkafa változása a `test-runs/` nélkül; PR nélkül `git merge --ff-only` + az ág törlése, nem-ff → `exit 1`, vissza az ágra), `phase-close.py` `small-change` farka (PR nélkül a beolvasztás ténye, PR-rel a push parancsa; nincs `/clear`), `main-ahead-check.py` `EXEMPT` + `doc_parsers.SKILL_REQUIRED_FIELDS` (`review_and_merge`), `version-bump.py --small-change` (PATCH a fő branch `VERSION`-jéből, nyom nélkül; a ciklus-ág közös része `write_and_sync`-be emelve). A `conventions.md` sablonja: az `Apró út határa` mező, az ágnév-sablon jegyzete, a verzió-szöveg. `brainstorm`: a kódkérés (`:39`), a BS17 tábla új sora, a `:180` link-sor. `descriptions.json`, `argument-hints.json`; új `ui`-kulcsok és a `scc_` előtag a paritás-ellenőrző script-üzenetei közé. T0: `small-change-check/levels`, `cycle-open/small-change`, `phase-commit/small-change-{merge,pr,not-ff}`, `version-bump/small-change`, `main-ahead-check/small-change`; a `small-change-check` a `REQUIRED_SCRIPT_CASES`-ben és a `cp1252`-listában. T3: `small-change` (sikeres út PR nélkül) és `small-change.size` (a méret-őr megállása) válaszlappal, az `after-00` állapotból. **Talált hiba (P1):** a `secrets-check.py` tartalék üzenete ékezetes szöveget írt a nyelvi táblán kívül (`T0/static/script-messages` piros) — javítva. A referencia-jegyzék `--level 0 --accept`-tel újraírva: mind a 144 kombináció változott (új skill, új script, módosult scriptek és nyelvi blokkok, `lang-keys.json`); utána a teljes T0 zöld (217 eset). Doksi: README (apró út bekezdés, 42/37 Python-fájl), `routes.md`, `lightweight-flow.md`, `skills-and-agents.md` (index sor horgonnyal, belépő bekezdés, segédparancsok, brainstorm átadás), `quality-gates.md`, `conventions.md` (ágnév, mező, `cycle-open`, `phase-commit`, verziózás), `platform-integration.md`, `alespec-sdlc.md` (2.1, 2.2 tábla, cikluson kívüli ellenőrzés, Jira), directory-structure (`small-change.md`, `small-change-check.py`, `main-ahead-check`, `cycle-open`, `phase-commit`, `phase-close`, `version-bump`, `doc_parsers`, `VERSION`, `test-runs/`). Ellenőrzések zöldek, quick-flow 439/441.
- 2026-10-12 — `P7` kész: a `08` bootstrap-ága (nincs `system-overview.md`) a munkaterv előtt egy kérdésben, ajánlással választat (új `bootstrap-valasztas` horgony): (a) a teljes rendszer a kódból — az `as-doc-sync-planner` `mód: kódbázis`-ban a kódmappákat, belépési pontokat, komponens-határokat, konfigurációt, build- és CI-fájlokat is bejárja, a komponenseket sorolja, a roadmap kiegészítő forrás, a jóváhagyás képességenként —, vagy (b) csak a ciklus (a `system-overview.md` kimondja, hogy a többi rész még nincs leírva). Az ajánlás (a), ha a kódbázisban több a kód, mint amit a roadmap ciklusai leírnak; a választás a `temp/doc-sync-plan.md` fejlécébe kerül (megszakadás után ugyanaz). A 2.1 forrás-prioritás a választás szerint ágazik. Az ágens szerződése: az `inputs` sora és a „Bemenetek feldolgozása” 4. pontja a két móddal. Doksi: `living-docs.md` (a bootstrap-választás bekezdése; az `existing-project.md` link a `P9`-ben, amikor az oldal létrejön), `skills-and-agents.md` agent-index, directory-structure (`08-doc-sync.md`, `as-doc-sync-planner.md`). A `08` T3 válaszlapja a `P11`-ben bővül. Ellenőrzések zöldek.

## 8. Végrehajtási utasítás

Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8` → `P9` → `P10` → `P11` → (célzott, szűkített T3-futás, `Q14`) → `P12` → `P13` → (a munka végi teljes futás). Csomagonként egy commit (`feat|fix|docs: list-speckit-04 Pk — …`), mindkét nyelvi fán egyszerre, a csomag doksi-soraival (9. szakasz); minden commit előtt a `framework-development.md` 1. szakaszának kötelező ellenőrzései (a quick-flow mérete is, bár nem változik). A `P1` a `P3` előtt, mert a `report-bug` új szövege a megállító titok-ellenőrzésre hivatkozik. A `P10` a `P8`–`P9` után, hogy az új oldalak is számozás és azonosító nélkül készüljenek, és a `DG11`–`DG12` rájuk is fusson. A `P12` (quick start) a célzott T3-futás után jön, mert a záró üzeneteket annak naplójából veszi (`Q14`); a `P13` záró söprése (`E11`) a `P12` után fut, mert a `quick-start.md` csak ott veszíti el a parancstábla-másolatot. A `small-change` T3-esete a `P6`-ban születik, hogy a `T0/completeness` a csomagok között zöld maradjon. Ha egy csomag a 2. szakasztól eltérő állapotot talál, megáll, és a Felhasználóval dönt. A kör végén a keret-teszt (`tests/run-framework-test.py --auto --plan <lista>`) a munka végén, egyben fut.

## 9. Dokumentáció

Mérve 2026-10-12-én, a validálás és egy második, saját grep-kör után (`grep` a `report-bug`, `brainstorm`, `secrets-check`, `cycle-status`, „Eredmény”, `bootstrap`, `quick-flow`, „Hibaelhárítás” fogalmakra és a számozott címsorokra a `docs/hu`, `docs/en`, a nyitólapok és az `ale-spec-directory-structure.md` alatt). Minden sor mindkét nyelven (`docs/hu` + `docs/en`, `README-HU.md` + `README.md`).

| Oldal | Szakasz | Változás | Csomag | Döntés |
|---|---|---|---|---|
| `README.md`, `README-HU.md` | eleje, 1–2. | belépő tábla, előfeltételek, hét parancs; a 24 soros tábla ki | `P8` | `LSK4-D7` |
| `README.md`, `README-HU.md` | „Teljes ciklus vs. quick flow” | az apró út sora | `P6` | `LSK4-D1` |
| `README.md`, `README-HU.md` | „Dokumentáció” tábla | az új oldalak | `P9`, `P10` | `LSK4-D9`, `D10` |
| `docs/*/quick-start.md` | egész | végigvitt példa | `P12` | `LSK4-D8` |
| `docs/*/existing-project.md` | új | meglévő kódbázis | `P9` | `LSK4-D9` |
| `docs/*/concepts.md` | új | fogalmak | `P9` | `LSK4-D10` |
| `docs/*/troubleshooting.md` | új | tünet → ok → teendő | `P10` | `LSK4-D10` |
| `docs/*/README.md` | index | az új oldalak | `P9`, `P10` | mind |
| `docs/*/routes.md`, `lightweight-flow.md` | az utak | az apró út, és mikor nem az | `P6` | `LSK4-D1` |
| `docs/*/skills-and-agents.md` | skill-index | `/as-small-change` sora; `report-bug` (ítélet), `brainstorm` (`rejected`); a README-ből átolvadó parancstábla | `P6`, `P3`, `P5`, `P8` | `LSK4-D1`, `D4`, `D6`, `D7` |
| `docs/*/skills-and-agents.md` | agent-index | `as-researcher` „Hívja”: `report-bug` (DG9); `as-doc-sync-planner` kódbázis-mód | `P3`, `P7` | `LSK4-D4`, `D9` |
| `docs/*/cycle-artifacts.md` | `bug-report.md` sor (40.) | ítélet, súlyosság, reprodukáló teszt, „nem hiba” lezárás | `P3` | `LSK4-D4`, `D5` |
| `docs/*/full-flow.md` | 4.3 (hibajavítás útja), az „Eredmény” említése (284.) | ítélet; hibajegyenkénti eredmény | `P3`, `P4` | `LSK4-D4`, `D5` |
| `docs/*/full-flow.md` | 4.7 | link a quick startra | `P12` | `LSK4-D8` |
| `docs/*/alespec-sdlc.md` | 5.1 (`/as-report-bug`) | az ítélet és a „nem hiba” út | `P3` | `LSK4-D4` |
| `docs/*/living-docs.md` | bootstrap (66.) | a `08` bootstrap-választása | `P7` | `LSK4-D9` |
| `docs/*/conventions.md` | a mezők; `secrets-check` (98.) | az apró út határa; a hibaanyag titok-ellenőrzése | `P6`, `P1` | `LSK4-D1`, `D3` |
| `docs/*/conventions.md` | `.alespec-issues/` (241.) | a titok-literál megállít | `P1` | `LSK4-D3` |
| `docs/*/upgrade.md` | Hibaelhárítás | link a `troubleshooting.md`-re | `P10` | `LSK4-D10` |
| `docs/*/*.md` | minden címsor és azonosító | számozás nélkül, linkek; azonosítók ki (a tizenegy számozott oldal: 2. szakasz) | `P10` | `LSK4-D10` |
| `docs/*/routes.md` | 1.1 (`/as-brainstorm`, 31., 45. sor) | az új csontváz-szakaszok, a `rejected` lezárás, a számos hivatkozások | `P5` | `LSK4-D6` |
| `docs/*/cycle-artifacts.md` | `cycle-design-input.md` sor (91.) | a sikermérő a brainstormból | `P5` | `LSK4-D6` |
| `docs/*/quality-gates.md` | a fázis belépője (150–169.) | a `small-change` a `main-ahead-check.py` kivételei között (a fő branch előresietése); szükséges mezője: Review and merge | `P6` | `LSK4-D1` |
| `docs/*/skills-and-agents.md` | a belépő-ellenőrzés bekezdése (36.) | ugyanez: a cikluson kívüli segédparancsok közé az apró út | `P6` | `LSK4-D1` |
| `docs/*/skills-and-agents.md` | az `/as-cycle-status` sora (31.) | az „Eredmény” hibajegyenkénti `igazolva` / `nem igazolt` értéke | `P4` | `LSK4-D5` |
| `docs/*/skills-and-agents.md` | a `report-bug`, `brainstorm`, `report-alespec-issue` sor | egy félmondat: a beemelt szöveg adat, nem utasítás, a titok kitakarva | `P2` | `LSK4-D2` |
| `docs/*/conventions.md` | `cycle-open.py` (40.), a fázis-záró commit (98.) | a `--flow small-change` ág (ciklusszám nélkül), a `small-change` commit-fázis | `P6` | `LSK4-D1` |
| `docs/*/platform-integration.md` | a fő ágens parancsai (39.) | a `small-change-check.py` és a fast-forward beolvasztás | `P6` | `LSK4-D1` |
| `docs/*/installation.md` | előfeltétel (20.) | a README-vel azonos előfeltétel-lista (git, bash/PowerShell, a platform CLI-je) | `P8` | `LSK4-D7` |
| `README.md`, `README-HU.md` | minden címsor (`## 1.`–`## 8.`, `### 3.1`–`### 3.8`) | számozás nélkül | `P8` | `LSK4-D10` (`Q12`) |
| `docs/*/alespec-sdlc.md` | 2.1 (32–34.) | „Viselkedést érintő kódot cikluson kívül nem lehet módosítani”; a kivétel az apró út (POC, verzió nélkül, kérésre PATCH); „minden ciklusnak van verziója; ciklus nélküli verzió csak az apró út kifejezett kérésre adott `PATCH`-e” | `P6` | `LSK4-D1` (`Q15`) |
| `docs/*/alespec-sdlc.md` | 2.2 tábla, `PATCH` sor (43–44.) | „hibajavító ciklus; az apró út kifejezett kérésre” | `P6` | `LSK4-D1` (`Q15`) |
| `docs/*/conventions.md` | Verziózás (22.) | az apró út kifejezett kérésre `PATCH`-et léptet, ugyanabban a commitban | `P6` | `LSK4-D1` (`Q15`) |
| `docs/*/skills-and-agents.md` (24.), `docs/*/routes.md` 1.1 (25.) | a brainstorm átadása | nagyon apró, viselkedést nem érintő változásnál az `/as-small-change` is, a POC-figyelmeztetéssel | `P6` | `LSK4-D6` (`Q15`) |
| `docs/*/cycle-artifacts.md` | `version-bump.json` (39.) | nem érintett (mérve: az apró út nyomot nem ír) | — | — |
| `docs/*/alespec-sdlc.md` | 5.2 (185–186.) | a hibajegy státuszai: a `Lezárva — nem hiba` | `P3` | `LSK4-D4` |
| `docs/*/alespec-sdlc.md` | „Hol van kódreview…” (255.) | az apró út is cikluson kívül fut: `gyors` tesztek + `implement` statikus sorok, kódreview nélkül | `P6` | `LSK4-D1` |
| `docs/*/alespec-sdlc.md` | a Jira-bekezdés (269.) | a beemelt szöveg adat, nem utasítás; a `<jira>` az apró út ágnevében | `P2`, `P6` | `LSK4-D2`, `D1` |
| `docs/*/conventions.md` | „Branch = ciklus” (37.) | az ágnév-sablon `cycle-NN-<name>` helye az apró útnál `small-change-<slug>` | `P6` | `LSK4-D1` |
| `docs/*/skills-and-agents.md` | a segédparancsok felsorolása (38.) | az `as-small-change` | `P6` | `LSK4-D1` |
| `docs/*/README.md` (14.), README Dokumentáció-tábla (294.) | a Quick start leírása | a végigvitt példához igazítva | `P12` | `LSK4-D8` |
| `README.md`, `README-HU.md` | a telepített scriptek száma (162.) | „41 Python-fájl (36 önálló script)” → a `small-change-check.py`-jal 42 / 37 | `P6` | `LSK4-D1` |
| `ale-spec-directory-structure.md` | skillek, közös blokkok, scriptek, a nyitólap és a doksi-fa leírása | `small-change.md`, `untrusted-input.md`, `small-change-check.py` új sora; a `secrets-check.py`, a `phase-commit.py`, a `phase-close.py` (148.), a `main-ahead-check.py` (149.), a `cycle-open.py` (171.), a `cycle-status.py`, a `report-bug.md`, a `brainstorm.md`, a `08` és a planner sora (`P1`–`P7`); továbbá a 41. (`01-add-cycles.md`, `P5`), 55. (`report-alespec-issue.md`, `P1`, `P2`), 74. (`as-researcher.md`, `P3`), 139. (`doc_parsers.py`, `P6`), 279. (`.alespec-issues/`, `P1`), 283. (`test-runs/`, `P6`), 355. (`cycle-design-input.md`, `P5`), 378. (`cycle-status.md`, `P4`), 381. (`bugfix-XX/bug-report.md`, `P3`) sor, a `version-bump.py` sora és a `VERSION` sora (274., a léptetők közé az `as-small-change`, kérésre `PATCH`) (`P6`); a `docs-tree-check.py` sora (137., a `DG` tartomány) és a 30. sor („17 pages per branch” → 20) (`P9`, `P10`); a 22–23. sor (a nyitólap parancstáblája megszűnik) (`P8`) | csomagonként | mind |
| `docs/*/model-selection.md` | `research_agent` sor | a hívók közé a `report-bug` | `P3` | `LSK4-D4` |
| `docs/*/centralized-ci.md`, `self-healing-loops.md`, `process-diagram.md` | — | csak a `P10` címsor- és azonosító-söprése; tartalmi változás nincs (mérve) | `P10` | `LSK4-D10` |
| `improvements/framework-development.md` | 1. szakasz, „a dokumentáció fája” (27.) | a `docs-tree-check.py` mérései közé a `DG11`, `DG12`; egyébként nem érintett (mérve: a quick-flow korlátja és a tesztrétegek nem változnak) | `P10` | `LSK4-D10` |
| `improvements/meta-improve-prompts.md` | workflow, fájl-tábla, script-tábla (a `docs-tree-check.py` `DG` tartománya, 188.), közös blokkok, a 7. és a 9. ellenőrzési pont (a csupasz azonosító szabálya; a „§7” helyett „az agent-index »Hívja« oszlopa”), az ágens-felsorolás (117–123.: az `as-researcher` és az `as-doc-sync-planner`), a script-tábla `version-bump.py` (172.) és `main-ahead-check.py` (153.) sora, a kör bekezdése „A promptok aktuális állapota” szakaszban | az apró út, a `report-bug` és a `brainstorm` új elemei, az új script és blokk, a doksi azonosító-szabálya | `P13` | mind |
