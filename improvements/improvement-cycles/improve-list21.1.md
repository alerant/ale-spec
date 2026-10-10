# `list21.1` — A keret fejlesztésének saját skilljei és az `improvements/` mappa

> **Állapot:** `Végrehajtás alatt` (2026-10-10) — a végrehajtás fut; a pipák a `-tasks.md` C szakaszában, a napló a 7. szakaszban
> **Branch:** `improve-list21.1`
>
> A kör a `list21` beolvasztása után (`main` `bdc5b8d`), a `list22` előtt fut. Végrehajtás nem indult; a specifikálás alatt csak ez a fájl és a `-tasks.md` párja íródik. **A cél** (a Felhasználó, 2026-10-10): a keret fejlesztése ma egy kézzel bemásolt meta-promptból indul, és minden lépését (lista felvétele, ellenőrzése, végrehajtása, beolvasztás, kiadás, hibajavítás) az ágens a meta-prompt prózájából rakja össze. Ehelyett **saját skillek** vezessék a kört, saját telepítővel, kizárólag Claude Code-ra, mindig Opus 5.5-tel; a körök fájljai pedig egy új, külön mappába kerüljenek.
>
> | téma | állapot | döntések | kérdés |
> |---|---|---|---|
> | 1. az `improvements/` mappa és a körök fájljainak áthelyezése | mérve (2.1–2.3), lezárva | `L21.1-D1`–`D4`, `D12`, `D18` | `Q2`–`Q5`, `Q10` lezárva |
> | 2. a hat fejlesztői skill, az ellenőrző ágens és a kapu-script | lezárva | `L21.1-D5`–`D11`, `D16`, `D17`, `D19`, `D20` | `Q1`, `Q6`–`Q8`, `Q11`, `Q13`–`Q15` lezárva |
> | 3. a saját telepítő (`improvements/install.sh`) és a README | lezárva | `L21.1-D13`, `D14` | `Q9`, `Q12` lezárva |
> | 4. a meta-prompt és a `framework-development.md` átírása | mérve (2.4) | `L21.1-D15` | — |
> | 5. dokumentáció | mérve (9.) | — | — |

## 1. A kör hatóköre

**Benne van:**

1. Új mappa a repó gyökerében: `improvements/` (a Felhasználó vázlatának elírásai javítva: *imporovemnts → improvements*, *improvment-cycles → improvement-cycles*, *improvemnt-promts → improvement-prompts*, *agenst → agents*):
   ```
   improvements/
     improvement-cycles/        ← minden eddigi és jövőbeli kör-fájl (lista, -tasks, -notes, bugfix-…)
     improvement-prompts/
       skills/                  ← a fejlesztői skillek forrása
       agents/                  ← a fejlesztői ágens(ek) forrása (improvement-validator)
     scripts/                   ← improvement-status.py, improvement-gate.py (Q3, Q7)
     meta-improve-prompts.md    ← a prompts/ alól (Q2)
     framework-development.md   ← a repó gyökeréből (Q2)
     improvement-status.md      ← a prompts/ alól (Q2)
     improvement-history.json   ← a prompts/ alól (Q2)
     install.sh                 ← a skilleket és az ágenst a .claude mappába telepíti
     README.md
   ```
2. A hat fejlesztői skill (a nevek elírása javítva; az előtag `asdev-`, `Q1`):

   | # | skill | mit csinál | státuszváltás |
   |---|---|---|---|
   | 1 | `asdev-create-improvement-spec` | frissíti a `main`-t, felajánlja a következő fő sorszámot (a Felhasználó választhat alsorszámot, pl. `21.1`), ágat nyit, létrehozza a listát és a `-tasks.md`-t a meta-prompt alapján; a dokumentáció érintettségének felmérése mindig része | → `Specifikáció alatt` |
   | 2 | `asdev-validate-improvement` | **mindig a második lépés**, nélküle nincs végrehajtás: a lista és a feladatlista egyezik-e, nincs-e kihagyva semmi, helyes-e, ami benne áll (a mérésekkel szemben), és fel van-e sorolva minden dokumentációs hely, amin változtatni kell; amit tud, maga javít, amit nem tud eldönteni, megkérdez; ha minden jó, commitol | → `Végrehajtásra kész` |
   | 3 | `asdev-impl-improvement-from-spec` | végrehajtja a listát, pipálja a feladatlistát, nem áll meg, amíg kész nincs, vagy olyan akadályba nem fut, amihez a Felhasználó kell; csomagonként commitol | → `Végrehajtás alatt` → `Végrehajtás kész` |
   | 4 | `asdev-merge-and-release` | a kör ágát a `main`-be olvasztja, megkérdezi, legyen-e GitHub-release; ha igen, ajánl egy verziószámot (`A.B.C`: `C` javítás, `B` új, visszafelé kompatibilis képesség, `A` visszafelé nem kompatibilis változás), és a Felhasználó dönt | → `Master merge kész` |
   | 5 | `asdev-report-bug` | hibajavító ágat nyit, bekéri az elérhető információt, és javítási listát ír | → `Specifikáció alatt` |
   | 6 | `asdev-create-spec-from-issue` | GitHub-issue URL-jéből vagy egy issue-fájlból hibajavító ágat és javítási listát készít | → `Specifikáció alatt` |

   Az 5. és a 6. után ugyanúgy a 2. (`validate`), majd a 3. (`impl`) következik.
3. A saját telepítő és a README.
4. A meta-prompt, a `framework-development.md`, az `improvement-status.py` és a `product-text-check.py` átvezetése az új helyekre; az ellenőrző ágens (`improvement-validator`) és a kapu-script (`improvement-gate.py`).
5. A dokumentáció (9.).

**Nincs benne:** a termék skilljei, ágensei, scriptjei és telepítője (`install.sh`, `install.ps1`, `install-helper.py`) nem változnak — kivéve, ha a mérés szerint egy útvonal miatt muszáj (2.3: nem kell). Más platform (Cursor, Codex, Antigravity, Copilot) és angol nyelvű változat nincs (`L21.1-D6`). A lezárt körök fájljainak **tartalma** nem változik (`L21.1-D2`).

## 2. A mért állapot (2026-10-10, `main` `bdc5b8d`)

### 2.1 A körök fájljai

- A `prompts/` mappában **42** `improve-list*` fájl áll (listák, `-tasks.md`, egy `-notes.md`): 40 a `main` `bdc5b8d`-n (`git ls-files`), és a kör 2 saját fájlja; mellettük a `prompts/improvement-status.md` (generált tábla), a `prompts/improvement-history.json` (a régi körök rögzített sorai) és a `prompts/meta-improve-prompts.md` (475 sor, ~190 KB).
- A lezárt listákban **4 relatív link** mutat kifelé (`../README.md`, `../../README.md`, `../../README-HU.md`, `../docs/tanulságok.md`; a `improve-list.md`, `improve-list10.md`, `improve-list14.md` fájlokban). Egy mélyebb mappában ezek eltörnek.
- A meta-prompt **16 helyen** hivatkozik `prompts/improve-list…` útvonalra; a `framework-development.md` 1–3. szakasza a fájlok nevét és helyét írja le.

### 2.2 Az `improvement-status.py` — mit olvas, és mi törik el áthelyezéskor

- A listákat **csak** a `prompts/` mappából gyűjti (`(root / "prompts").glob("improve-list*.md")`, 76. sor); a kimenet és a történeti tábla útvonala rögzített (`OUT_REL`, `HISTORY_REL`, 49–50. sor); a gyökeret a saját helyéből számolja (`parents[2]`, 291. sor).
- **A „kezdet” oszlop áthelyezés után minden körnél hamis lesz:** `created()` a `git log --diff-filter=A -- <új útvonal>` legrégebbi commitját veszi (156. sor), és egy `git mv` után ez maga az áthelyező commit — minden git-ből számolt kezdetű sornál (a 28-ból 26-nál; a `list15` kezdete a történeti táblából jön, a `list21.1`-é véletlenül ugyanaz a nap) a kezdet a mai nap lenne (mérve egy eldobható klónban). Kell a `--follow` (fájlonként működik), vagy a régi útvonal is a keresésbe.
- `LIST_RE` (46. sor) legfeljebb **egy** pontot enged (`20.1` igen, `21.1.1` nem) — a `Q4` szerint nem kell mélyebb (`D4`); a `LIST_RE` marad.
- A generált tábla a listákra relatív linkkel mutat (`](improve-list20.1.md)`); ha a tábla és a listák külön mappába kerülnek, a link elejét át kell írni.

### 2.3 Egyéb kapuk és a telepítő

- `product-text-check.py`: a terméket felsorolja (`install.sh`, `install.ps1` a gyökérben, `prompts/…`, `docs/`), a „nem termék” sorban a `prompts/improve-list*.md` és a `prompts/meta-improve-prompts.md` áll (37. sor) — átírandó: „NEM termék: az `improvements/` mappa (körök, meta-prompt, `framework-development.md`, fejlesztői skillek, ágens, scriptek)”; az `EXEMPT` lista `prompts/scripts/improvement-status.py` sora (108–110.) a költözés után halott, törlendő; az `improvements/install.sh` nem termék, nem kerül a hatókörébe.
- `install-helper.py`: a `prompts/scripts/` alól másol, az `improvement-status.py`-t kihagyja (243. sor). A script az `improvements/scripts/` alá költözik (`Q3`), így ez a kivétel feleslegessé válik, és a `P1` törli; a termék telepítőjének más változás nem kell.
- `lang-parity-check.py` és `docs-tree-check.py` a `prompts/{skills,agents,shared}-*` és a `docs/` fát nézi — az `improvements/` egyiket sem érinti.
- `.gitignore`: a `.claude/` alól csak a `settings.json` és a `settings.local.json` van kizárva; a repó `.claude/` mappájában ma **nincs** `skills/` és `agents/`. A telepített fejlesztői skillek tehát nem követett fájlokként jelennének meg a `git status`-ban, ha nincs kizárva (`L21.1-D13`).

### 2.4 Névütközés és modell

- **A termékben már van `as-report-bug`** (`prompts/skills-hu/report-bug.md` → telepítve `.claude/skills/as-report-bug/`), egészen más szerepben (a célprojekt hibájának rögzítése a ciklusba). Az `as-` előtag a termék skilljeinek előtagja; ha valaki a terméket is telepíti a keret repójába (vagy a felhasználói `~/.claude`-ba), a két `as-report-bug` ütközik, és a `/as-…` parancslistában a fejlesztői és a termék-skillek összekeverednek (`Q1`).
- `prompts/models.json`-ban a Claude Code-tier legerősebb modellje a `claude-opus-4-8` (`claude.deep_reasoning_agent`; a `claude-opus-5` csak a komment-listában áll), a Cursoré a `claude-opus-5-5-high` (Cursor-azonosító); a fejlesztői skillek modellje ettől független: `claude-opus-5-5` (a Felhasználó, `L21.1-D7`). A Claude Code skill-frontmatter `model` mezője és az ágens-frontmatter `model` mezője a telepítés után élő próbával mérendő (6. próba `T5`).
- A meta-prompt „Feladatod” szakasza ma kézzel írja le a kör menetét (specifikáció → végrehajtás, státuszok, kiadás a `secrets/gh-api-key` tokenjével, `gh … -R berkiadamalerant/ale-spec`). Ezek lesznek a skillek lépései; a szabályok forrása marad egy helyen (`L21.1-D15`).
- **A skill `model` mezője csak egy körre szól** (a Claude Code dokumentációja, `code.claude.com/docs/en/skills.md`): „the override applies for the rest of the current turn … the session model resumes when you send your next prompt”. A skilljeink kérdeznek, így a válasz után a munkamenet modellje folytatná. Az ágens `model:` mezője tartós, és teljes azonosítót (`claude-opus-5-5`) is elfogad (`sub-agents.md`). A szimbolikusan linkelt skill-mappát a Claude Code betölti; a linkelt ágens-fájlról a dokumentáció nem szól (`T4`/`T5` méri). A `disable-model-invocation: true` a skillt csak kézi `/név` hívásra engedi.
- **GitHub-hozzáférés** (mérve 2026-10-10): a keret tokenje (`secrets/gh-api-key`, `ale-spec:`) fine-grained token, a repó tulajdonos fiókjáé (`admin`), **lejár 2026-11-08-án**. A repó, a `contents`, a release-ek és a címkék olvashatók; az issue-k olvasása eredetileg `403` volt, a Felhasználó ugyanaznap `Issues: Read and write` jogot adott hozzá — utána `200` (az írást nem próbáltuk: kifelé menő lépés). A keret repójában **nincs `alespec-issue` címke**; az `alespec-issue.py send` a nem létező címkét kihagyja (`alespec-issue.py:670–680`, `719–727`), ezért a projektek jelentései címke nélkül érkeznek: a keret repójában `#1` (`[FLOWX-JAVA]`, a `secrets-check.py` és a `WB1` ütközése), a tesztrepóban `ale-spec-test#6` (próba-jelentés). Új issue-ra címkét a GitHub csak írási szerepű fióktól fogad el, egyébként csendben eldobja.
- Egy helyi `21-bugfix` ágon két, a `main`-be nem olvasztott javító commit áll (`6b65b10`, `ebf86e9`) — ez a kör nem nyúl hozzájuk; a jövőben az ilyen javítás az `asdev-report-bug` útján menne.

## 3. Döntések

- **`L21.1-D1` — az áthelyezés `git mv`-vel, egy commitban.** Mind a 42 kör-fájl az `improvements/improvement-cycles/`-be kerül, a fájlnevük nem változik (`improve-listNN[.M][-tasks|-notes].md`); a branch-nevek (`improve-listNN`) sem. Ugyanebben a commitban költözik a meta-prompt, az `improvement-status.md`, az `improvement-history.json` (a `prompts/` alól) és a `framework-development.md` (a gyökérből) az `improvements/` gyökerébe (`Q2`), valamint az `improvement-status.py` az `improvements/scripts/`-be (`Q3`).
- **`L21.1-D2` — a lezárt listák tartalma nem változik.** A 2.1-ben mért 4 relatív link eltörik; ez elfogadott (a lezárt kör a múlt). A szövegükben álló `prompts/improve-list…` útvonalak is maradnak — ott a kör idején érvényes helyet rögzítik.
- **`L21.1-D3` — az `improvement-status.py` az új helyről olvas, és a kezdetet áthelyezés után is helyesen adja.** `created()` `--follow`-val keres; a listákat az `improvements/improvement-cycles/`-ből gyűjti, a táblát az `improvements/improvement-status.md`-be írja (a linkek `improvement-cycles/…` alakúak), a történeti táblát az `improvements/`-ből olvassa, a gyökeret a saját helyéből számolja (`parents[2]` marad: `improvements/scripts/` → repó); a script saját szövegeiben (docstring 2. és 8. sor, a generált fejléc 260–261. sora: „Írója”, „A folyamat leírása”, a jelmagyarázat 273. sora) minden útvonal az új helyre kerül; a hibajavító listákat külön minta olvassa (`D12`); az elfogadási próba: `T2`.
- **`L21.1-D4` — a sorszámozás.** A következő fő sorszám = a legnagyobb meglévő egész sorszám + 1 (ma `list22` áll specifikáció alatt → az ajánlat **23**). Alsorszám: a választott `N` alatt a következő szabad `N.M`. Mélyebb szint (`N.M.K`) nincs (`Q4`); a `LIST_RE` nem változik.
- **`L21.1-D5` — a skillek forrásformátuma a Claude Code formátuma.** Forrás: `improvements/improvement-prompts/skills/<név>/SKILL.md`, frontmatterrel (`name`, `description`, `model`); a telepítő változtatás nélkül linkeli (vagy `--copy`-val másolja, `D13`) — nincs build, nincs `descriptions.json`, nincs nyelvi fa. A nevek `asdev-<név>` alakúak, a termék `as-` előtagjától elkülönülve (`Q1`).
- **`L21.1-D6` — csak magyarul, csak Claude Code-ra; a termék nem változik.** A kör nem szüntet meg termék-skillt, -ágenst vagy -ágat, így a `product-text-check.py` `RETIRED` listája nem bővül; a quick-flow-t (`as-quick-flow`) nem érinti, mert egyetlen termék-promptot sem módosít. A keret fejlesztése ma is magyar (`framework-development.md`, meta-prompt, listák); a `lang-parity-check.py` és a `product-text-check.py` hatóköre nem bővül.
- **`L21.1-D7` — mindig Opus 5.5, hármas védelemmel** (`Q14`). (1) Minden skill és ágens frontmatterében `model: claude-opus-5-5` (`asdev-*`, `improvement-validator`) — a skillnél ez csak az első körre szól (2.4), az ágensnél tartós. (2) Az `improvements/install.sh` a repó `.claude/settings.local.json`-jába (gitignore-olt, gépre szóló) beírja a `"model": "claude-opus-5-5"` értéket — a meglévő kulcsokat megtartja, és kiírja, mit állított be —, így a munkamenet is Opus 5.5. (3) A skill minden lépése előtt (különösen egy Felhasználói válasz után) ellenőrzi a saját modell-azonosítóját (a munkamenetből ismeri); ha nem `claude-opus-5-5`, megáll, és a `/model claude-opus-5-5` parancsot ajánlja. A skillek frontmatterében `disable-model-invocation: true`: csak kézi `/asdev-…` hívásra futnak, magától egyik sem indul (a `merge-and-release` és az `impl` kifelé ható lépései miatt).
- **`L21.1-D8` — a skillek a meta-promptra támaszkodnak, nem másolják.** A tervezési elvek, a meta-prompt ellenőrzési listája, a státuszok és a kiadás menete egy helyen marad (`L21.1-D15`); a skill a saját lépéseit írja le, és a szabályokat onnan olvastatja be. Így egy szabály nem csúszhat el két példány között.
- **`L21.1-D9` — a sorrend kapuja.** Az `impl` csak `Végrehajtásra kész` státuszú listán indul, és csak akkor, ha a lista és a `-tasks.md` a validáló commit óta nem változott (`git diff --quiet <validáló commit> -- <két fájl>`; a validáló commitot a commit-üzenet jelöli: `docs: improve-listNN — validálva`). Megszakadás után a kapu `Végrehajtás alatt` mellett is átenged, ha a validáló commit óta a két fájlon csak a végrehajtás nyomai változtak: az `Állapot:` sor, `[ ]` → `[x]` pipák és a 7. Napló szakasz új sorai (`Q11`). Egyébként megáll, és a `validate`-et ajánlja. A kaput az `improvement-gate.py` méri (`D16`), nem a skill ítélete. **Nyitott kérdés** gépileg: a `-tasks.md` B szakaszában van `[ ]` állapotú `` `Q…` `` sor, vagy a lista 4. szakaszában áll a „nyitva” szó. A hibajavító lista validáló commitja: `docs: bugfix-<slug> — validálva`.
- **`L21.1-D10` — a skillek viselkedési szabályai** (a Felhasználó eddigi visszajelzéseiből): a specifikáló skillek (`create`, `report-bug`, `from-issue`, `validate`) csak a kör fájljait (lista, `-tasks.md`, `-validation.md`) és a generált állapot-táblát írják, mást nem (`Q13`); döntési kérdés előtt mindig elmagyarázzák, miről szól (melyik fájl, script, mikor fut); a szövegben nincs suta tükörfordítás.
- **`L21.1-D11` — a release menete változatlan,** a meta-prompt „GitHub-release” bekezdése szerint (token a `secrets/gh-api-key`-ből, `GH_TOKEN=… env -u GITHUB_TOKEN gh release … -R berkiadamalerant/ale-spec`). Az `asdev-merge-and-release` a verziószámot az előző címke óta beolvasztott körök **törő változásai** alapján ajánlja (a listák Dokumentáció és döntés szakaszaiból: új kötelező mező, tábla, kapu, újratelepítés → `A`; új képesség → `B`; csak javítás → `C`). A `push` és a `gh release create` előtt külön megerősítést kér.
- **`L21.1-D12` — a hibajavító út ugyanazt a lista-formátumot használja,** rövidebb tartalommal (hatókör, mért állapot, döntés, csomag, próba, dokumentáció, napló), így a `validate` és az `impl` változatlanul fut rajta. Fájl: `improvement-cycles/bugfix-<YYYY-MM-DD>-<slug>.md` és `-tasks.md`; ág: `bugfix/<slug>`; a fejléc ugyanaz a két gépi sor (`Állapot`, `Branch`). Az állapot-táblában külön „Hibajavítások” részben kapnak sort (`Q5`): az `improvement-status.py` egy második mintával olvassa őket (`BUGFIX_RE = ^bugfix-(\d{4}-\d{2}-\d{2})-([a-z0-9-]+?)\.md$`, a `-tasks`/`-validation` végűek kizárva), dátum szerint rendezi, és ha nincs egy sem, a rész nem jelenik meg. Sorszámot nem kapnak, a `D4` ajánlatát nem befolyásolják. Az `asdev-create-spec-from-issue` a meta-prompt szabályát követi: a jelentés telepített verzióját a mai `main`-nel veti össze, és a mért állapot kerül a listába, nem a jelentés szövege. Az issue a `gh issue view <URL> --json …`-nal töltődik (token mint a `D11`-ben; az `Issues: Read and write` jog megvan, 2.4). A projekt felől semmi nem változik (`Q15`): a projekt tokenje a mai módon küld, írási szerep nélkül, a címkék kimaradnak. A felismerés a cím `[KÓD]` előtagjából és a törzs gépi fejléc-táblájából megy; az `asdev-create-spec-from-issue` a fejléc-táblából a keret tokenjével utólag felteszi a címkéket (`alespec-issue`, `project:<kód>`, `phase:…`, `platform:…`), és a hiányzót létrehozza — mindkettő kifelé ható lépés, előtte egy megerősítést kér. Az `alespec-issue.py` ebben a körben nem változik.
- **`L21.1-D13` — a telepítő.** `improvements/install.sh` a repó gyökerének `.claude/skills/` és `.claude/agents/` mappájába telepít, alapból **szimbolikus linkkel** (a forrás szerkesztése azonnal él), a `--copy` kapcsolóval másolással (`Q9`); a **saját** korábbi telepítését mindig frissíti; idegen (nem tőle származó) azonos nevű fájlt csak `--force`-szal ír felül, nélküle figyelmeztet és kihagyja (`Q12`). Saját: a link célja az `improvements/improvement-prompts/` alatt van, illetve másolatnál a mappában (ágensnél a fájl mellett) `.asdev-installed` jelölőfájl áll a forrás útvonalával. A `.gitignore` kiegészül a telepített fejlesztői skillekkel. A munkamenet modelljét a `.claude/settings.local.json`-ba írja (`D7`). Futás végén kiírja, mit telepített, és figyelmeztet, ha a `.claude/skills/` alatt azonos nevű, nem tőle származó skill áll.
- **`L21.1-D14` — `improvements/README.md`:** a mappa szerkezete, a hat skill és a sorrendjük (ábrával: `create`/`report-bug`/`from-issue` → `validate` → `impl` → `merge-and-release`), a telepítés, a modell-kikötés, és a mappa többi fájlja (meta-prompt, `framework-development.md`, állapot-tábla, scriptek).
- **`L21.1-D15` — a meta-prompt és a `framework-development.md`.** A meta-prompt „Használat: Másold be…” bevezetője és „Feladatod” szakasza a skillekre mutat (a meta-prompt marad a tudásbázis, amit a skillek beolvastatnak); a 16 útvonal az új helyre kerül; a `framework-development.md` a kör menetét a skillekkel írja le, a 3. szakasz az új táblahelyet. A meta-promptban és a `framework-development.md`-ben nincs relatív markdown-link (mérve: 0); ahol a szöveg egy fájl helyét nevezi meg (pl. „a repó gyökerében, a `framework-development.md`”, a meta-prompt 446. sora), ott az `improvements/` a hely. A meta-prompt ellenőrzési listája egy tizenkettedik ponttal bővül: *a fejlesztői skillek (`improvements/improvement-prompts/`) a meta-prompt szabályaira hivatkoznak, nem másolják őket; ha egy szabály változik, a skill lépései igazak-e még.* A kör lezárásakor a szokásos összefoglaló bekezdés („A `prompts/improve-list21.1.md` VÉGREHAJTVA…”, már az új útvonallal) bekerül az „A promptok aktuális állapota” szakaszba.
- **`L21.1-D16` — az ellenőrző ágens és a kapu-script** (`Q7`).
  - **`improvement-validator`** (`improvements/improvement-prompts/agents/improvement-validator.md`, `model: claude-opus-5-5`): friss kontextusban, csak olvasva és mérve (`Read`, `Grep`, `Glob`, `Bash` a méréshez; kódot és listát nem ír) veti össze a listát a feladatlistával, a döntéseket a 2. szakasz méréseivel és a repó mai állapotával, a csomagokat a döntésekkel, és a 9. Dokumentáció szakaszt egy saját `grep`-pel. A leleteit egyetlen fájlba írja (`Write`, csak oda): `improvement-cycles/<lista neve>-validation.md` — lelet, hely, súly (`javítható` / `döntés kell`), javaslat.
  - **Az `asdev-validate-improvement`** meghívja az ágenst, a `javítható` leleteket maga javítja a listában (amit csak tud), a `döntés kell` leleteket kérdésként a Felhasználó elé teszi (kontextussal), a választ a lista 4. szakaszába írja; ha nem marad nyitott lelet, a státuszt `Végrehajtásra kész`-re állítja, a táblát újragenerálja, és commitol (`docs: improve-listNN — validálva`). A validálási fájl a commit része (`Q6`).
  - **`improvements/scripts/improvement-gate.py`**: `next-number` (a következő fő és a szabad alsorszámok, `D4`), `can-implement <lista>` (`Végrehajtásra kész`, a validáló commit óta változatlan lista és `-tasks.md`, nincs nyitott `Q` — vagy `Végrehajtás alatt`, és a validálás óta csak a végrehajtás nyomai változtak; `exit 1` az okkal, `D9`), `can-merge <lista>` (`Végrehajtás kész`, a `-tasks.md` Végrehajtás szakasza teljesen pipálva, az `improvement-status.py --check` zöld).
- **`L21.1-D18` — a futó `list22` útvonalai** (`Q10`): a `list22` nem lezárt kör, ezért a `P1` a `improve-list22.md` és az `improve-list22-tasks.md` régi útvonalait (a gyökérbeli `framework-development.md`, a `prompts/meta-improve-prompts.md`, a `--plan prompts/improve-listNN.md`, a `product-text-check.py` `ROOT_FILES`-ra vonatkozó mondat; mérve 7 hely: `list22.md` 13., 118., 126., 283., 284. sor, `-tasks.md` 28., 85. sor) az új helyre írja. A tartalmához nem nyúl.
- **`L21.1-D19` — a token lejárata.** A GitHubot hívó skillek (`asdev-merge-and-release`, `asdev-create-spec-from-issue`) a hívás előtt kiolvassák a token lejáratát (`github-authentication-token-expiration` fejléc); 7 napon belüli lejáratnál figyelmeztetnek, `401`-nél pedig megállnak azzal, hogy a `secrets/gh-api-key` tokenje lejárt vagy visszavonták — a token értékét soha nem írják ki.
- **`L21.1-D20` — `/clear` a végrehajtás előtt, csak ott** (a Felhasználó, 2026-10-10). Az `asdev-validate-improvement` sikeres záró üzenete (a `Végrehajtásra kész` commit után) kifejezetten figyelmeztet: a végrehajtás előtt `/clear` kell, hogy az `impl` friss kontextussal, a specifikálás beszélgetése nélkül induljon, és megadja a pontos következő parancsot (`/clear`, majd `/asdev-impl-improvement-from-spec <lista>`). A többi skill záró üzenete nem ajánl `/clear`-t.
- **`L21.1-D17` — a létrehozó skillek commitolnak** (`Q8`): az `asdev-create-improvement-spec`, az `asdev-report-bug` és az `asdev-create-spec-from-issue` a felvételkor commitol (`docs: improve-listNN — felvétel` / `docs: bugfix-<slug> — felvétel`, `Specifikáció alatt`, a tábla újragenerálva). Push egyik skill sem végez, kivéve az `asdev-merge-and-release`-t, külön megerősítéssel (`D11`). Mindhárom létrehozó skill előtte frissíti a `main`-t (`git switch main && git pull --ff-only`; ha a munkakönyvtár nem tiszta, megáll), és onnan nyitja az ágat.

## 4. Kérdések

Mind lezárva (2026-10-10, a Felhasználó; a `Q10`–`Q13` az első validálás leleteiből, a `Q14`–`Q15` a modell- és a GitHub-mérésből):

| kérdés | válasz | hová került |
|---|---|---|
| `Q1` — a skillek előtagja (a termék `as-report-bug`-jával ütközne) | `asdev-` | 1., `D5` |
| `Q2` — mi kerül még az `improvements/` alá | mind a négy: a meta-prompt, az `improvement-status.md`, az `improvement-history.json` és a `framework-development.md` | 1., `D1`, 9. |
| `Q3` — az `improvement-status.py` helye | `improvements/scripts/` | `D1`, `D3` |
| `Q4` — a sorszám mélysége | `N` és `N.M`, mélyebb nincs | `D4` |
| `Q5` — a hibajavító kör neve és helye | `bugfix-<dátum>-<slug>.md`, ág `bugfix/<slug>`, a táblában külön „Hibajavítások” rész | `D12` |
| `Q6` — a `validate` hibánál | amit csak tud, maga javít; amit nem tud eldönteni, megkérdez | `D16` |
| `Q7` — független ellenőrző ágens és kapu-script | mindkettő: `improvement-validator` + `improvement-gate.py` | `D16` |
| `Q8` — commitol-e a létrehozó skill | igen, a felvételkor; a `validate` a lezáró commitot teszi; push egyik sem | `D17` |
| `Q9` — telepítés módja | szimbolikus link, `--copy` kapcsolóval másolás | `D13` |
| `Q10` — a futó `list22` régi útvonalai | ez a kör átírja (csak az útvonalakat) | `D18`, 9. |
| `Q11` — újraindulás megszakadt végrehajtás után | a `can-implement` `Végrehajtás alatt` mellett is átenged, ha csak a végrehajtás nyomai változtak | `D9`, `D16` |
| `Q12` — mit ír felül a telepítő | a saját telepítést mindig frissíti; idegen fájlt csak `--force`-szal | `D13` |
| `Q13` — mit írhatnak a specifikáló skillek | a kör fájljait (lista, `-tasks`, `-validation`) és a generált állapot-táblát | `D10` |
| `Q14` — hogyan fusson végig Opus 5.5-tel (a skill `model` mezője csak egy körre szól) | hármas védelem: frontmatter, a telepítő a `settings.local.json`-ba írja, a skill minden lépés előtt ellenőriz | `D7`, `D13` |
| `Q15` — issue-hozzáférés és címkék | a projekt tokenje marad; a keret tokenje `Issues: Read and write` (a Felhasználó beállította); a címkéket a keret oldala teszi fel a fejléc-táblából | `D12`, `D19` |

## 5. Végrehajtási csomagok

- **`P1` — a mappa és az áthelyezés** (`D1`–`D4`, `D12`, `D18`): `git mv` a 42 kör-fájlra, a meta-promptra, az `improvement-status.md`-re, az `improvement-history.json`-ra, a `framework-development.md`-re és az `improvement-status.py`-ra; az `improvement-status.py` új útvonalai, `--follow`, a „Hibajavítások” rész; a `product-text-check.py` „nem termék” sora és a halott `EXEMPT` sor (108–110.); a `list22` két fájljának útvonalai (`D18`); az `install-helper.py` kivétel-listájából az `improvement-status.py` törölve; a tábla újragenerálva, `T1`–`T3` itt fut.
- **`P2` — a kapu-script** (`D4`, `D9`, `D16`): `improvements/scripts/improvement-gate.py` (`next-number`, `can-implement`, `can-merge`), egységtesztje a scratchpadben próba-repón.
- **`P3` — az ellenőrző ágens** (`D16`): `improvements/improvement-prompts/agents/improvement-validator.md`.
- **`P4` — a hat skill** (`D5`–`D12`, `D16`, `D17`, `D19`, `D20`): `improvements/improvement-prompts/skills/asdev-<név>/SKILL.md`.
- **`P5` — telepítő, `.gitignore` és README** (`D13`, `D14`).
- **`P6` — meta-prompt és `framework-development.md`** (`D15`).
- **`P7` — dokumentáció** (9.).
- **`P8` — elfogadási próbák** (6., `T1`–`T11`), az élő próbák naplója a 7. szakaszban.

## 6. Elfogadási próbák

- **`T1`** — a 42 fájl az új helyen, a régi helyen egy sem; `git log --follow` minden fájlnál a régi történetig visszaér.
- **`T2`** — `improvement-status.py --check` zöld; a kör-sorok az áthelyezés előtt és után soronként azonosak (különösen a „kezdet” oszlop), csak a link útvonala tér el; kivétel a `list21.1` saját sora (a `P1` commitja `Végrehajtás alatt`), és eltér a fejléc meg a jelmagyarázat útvonala.
- **`T3`** — `product-text-check.py`, `lang-parity-check.py` (default és `--strict`), `docs-tree-check.py` zöld.
- **`T4`** — `improvements/install.sh` egy tiszta munkapéldányon: a hat skill és az ágens linkként a `.claude/` alatt (`--copy`-val másolatként), a `git status` tiszta; második futás idempotens, és `--copy` módban a módosított forrást frissíti; egy idegen, azonos nevű `.claude/skills/asdev-…` mappát `--force` nélkül nem ír felül, azzal igen.
- **`T5`** — élő próba Claude Code-ban: a skillek megjelennek a parancslistában (linkelve is), magától egyik sem indul; a telepítés után a munkamenet modellje `claude-opus-5-5`; egy kérdező skill a Felhasználó válasza után is Opus 5.5-tel folytat, és ha a munkamenetet közben más modellre váltjuk, a következő lépésnél megáll a `/model` ajánlásával (`D7`); a `improvement-validator` linkelt ágens-fájlként is betöltődik (ha nem, a telepítő az ágenst mindig másolja — a naplóba írva).
- **`T6`** — élő próba egy eldobható körrel (`list99`), **egy scratchpad-klónban**, nem a valódi repóban (a `create` `git switch main && git pull`-t futtat): `create` (ajánlott sorszám, alsorszám-választás, ág, két fájl, Dokumentáció szakasz) → `validate` szándékosan elrontott listán (megtalálja a hiányt) és javított listán (commitol, és a záró üzenete a `/clear`-t és a pontos `impl` parancsot adja, `D20`; a `create` záró üzenetében nincs `/clear`) → `impl` egy egysoros csomaggal (pipál, csomagonként commitol) → `merge-and-release` a klón `main`-jén, push és `gh release` nélkül, de a skill kiírja az ajánlott verziószámot és az indokát (`D11`). A próba után a klón törölve, a valódi repó érintetlen.
- **`T7`** — `improvement-gate.py can-implement` validálatlan, validálás után módosított, illetve nyitott `Q`-t tartalmazó listán `exit 1`, validált listán `exit 0`; `next-number` a mai repón `23`-at ajánl, és a `21` alatt a `21.2`-t; az `impl` skill a kapu bukásakor megáll.
- **`T8`** — `asdev-create-spec-from-issue` egy scratchpad-klónban a `ale-spec-test#6` URL-jével (a címke-feltevés és -létrehozás itt, a tesztrepóban, megerősítés után élesben fut), a keret repójának `#1` issue-jával csak olvasva (a címke-lépés kihagyva, a lista a klónban marad), és egy helyi issue-fájllal; `asdev-report-bug` kézi leírással — mindkettőből `bugfix-<dátum>-<slug>.md` lista lesz `bugfix/<slug>` ágon, amit a `validate` elfogad, és amely a táblában a „Hibajavítások” részben jelenik meg.
- **`T9`** — a záró söprés (9. szakasz vége) a megengedett kivételekkel nulla; a gyökérben nincs `framework-development.md`; a meta-prompt „Használat” és „Feladatod” szakasza a skillekre mutat, és a 12. ellenőrzés megvan.
- **`T10`** — az `improvements/README.md` minden fájlra és skillre, amit felsorol, létező útvonallal hivatkozik, és a telepítési parancsa egy tiszta klónon lefut (`T4`-gyel együtt).
- **`T11`** — `D19`: lejárt vagy hamis tokennel (egy ideiglenes, rossz értékű token-fájllal a klónban) a skill `401`-nél megáll, a token értéke a kimenetben nem jelenik meg.

## 7. Napló

- 2026-10-10 — a kör felvéve; a cél a Felhasználótól; a mérés kész (2.); `Q1`–`Q9` nyitva.
- 2026-10-10 — `Q1`–`Q9` lezárva (4.); új döntés: `D16`, `D17`; a csomagok és a próbák véglegesítve.
- 2026-10-10 — első validálás (független ellenőrző ágens, eldobható klónban mérve): 20 javítható lelet átvezetve (2.1–2.4 számai és a `models.json`, `D3`, `D5`, `D8`, `D9`, `D12`, `D15`, `D17`, `T2`, `T6`, `T8`, új `T9`, `T10`, 8., 9., `-tasks.md` D szakasz); 4 lelet döntésre várt, a Felhasználó ugyanaznap lezárta (`Q10`–`Q13`: `D18`, `D9`, `D13`, `D10`). Átment: a `--follow` mérése, a `parents[2]`, a `next-number` (23, 21.2), a kapuk zöldek az áthelyezés után a klónban.
- 2026-10-10 — utólagos mérés: a skill `model` mezője csak egy körre szól (→ `Q14`, `D7`); a keret tokenjének nem volt issue-joga, a Felhasználó megadta (`Issues: Read and write`, utána `200`); a keret repójában nincs `alespec-issue` címke, a `#1` és az `ale-spec-test#6` címke nélkül (→ `Q15`, `D12`); a token 2026-11-08-án lejár (→ `D19`).
- 2026-10-10 — a Felhasználó kérése: a végrehajtás előtt, és csak ott, figyelmeztetés a `/clear`-re (→ `D20`).
- 2026-10-10 — a Felhasználó jóváhagyta: `Végrehajtásra kész`.
- 2026-10-10 — `P1` kész: a 42 kör-fájl, a meta-prompt, az `improvement-status.md`, az `improvement-history.json`, a `framework-development.md` és az `improvement-status.py` az `improvements/` alatt (`git mv`). Az `improvement-status.py` a `--follow` mellett a még commitolatlan (staged) áthelyezés régi útvonalán is keres — nélküle a commit előtt generált tábla „kezdet” oszlopa `—` lett volna, és a commit után a `--check` elbukott volna. `T2`: a kör-sorok az áthelyezés előtt és után azonosak, csak a link, a fejléc és a jelmagyarázat útvonala tér el. A `list22`-ben a mért 7 hely mellett ugyanilyen régi útvonal állt még 3 helyen (`list22.md` 119., `-tasks.md` 3. és 82. sor) — azok is az új helyre kerültek (`D18` szerint, csak az útvonal).
- 2026-10-10 — `P2` kész: `improvement-gate.py` (`next-number`, `can-implement`, `can-merge`); 12 egységteszt egy scratchpad-próbarepón zöld (validálatlan, validálás után módosított, nyitott `Q` a `-tasks.md`-ben és a Kérdések szakaszban, rossz státusz → `exit 1`; validált, megszakadás után csak pipával / `Állapot:` sorral / naplósorral változott, áthelyezett és hibajavító lista → `exit 0`; `can-merge` nyitott tétellel és elavult táblával zár). A mai repón `next-number` → `23`, `--under 21` → `21.2` (`T7`). A validáló commitot a tárgya alapján keresi (a validálás érintheti csak a `-tasks.md`-t is), a régi útvonalat a lista áthelyezésen át követett történetéből. A saját listánkon (`list21.1`) a kapu helyesen zár: a `P1` a `-tasks.md` fejlécének útvonalát a 9. szakasz előírására írta át, és ez nem végrehajtási nyom — a kör a kapu előtt validálódott, ezért ez nem akadály.

## 8. Végrehajtási utasítás (a végrehajtó ágensnek)

A csomagokat az 5. szakasz sorrendjében hajtsd végre, csomagonként egy commit, a `-tasks.md` pipálásával. A `P1` commitja a fejlécet `Végrehajtás alatt`-ra, a záró commit `Végrehajtás kész`-re állítja, mindkettő újragenerált táblával. Minden commit előtt `improvement-status.py --check` — a `P1` után már az `improvements/scripts/` alól. Az élő próbák (`T5`, `T6`, `T8`) eredményét a 7. szakasz naplójába írd. Megállni csak akkor szabad, ha egy próba olyan hibát hoz, amelyhez a Felhasználó döntése kell.

## 9. Dokumentáció (mérve 2026-10-10, `grep` az `improve-list`, `meta-improve`, `improvement-status`, `improvement-history`, `framework-development` szavakra a `docs/{hu,en}` fán, a nyitólapokon, az `ale-spec-directory-structure.md`-n, a `framework-development.md`-n és a meta-prompton)

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `-tasks.md` (a kör sajátja) | fejléc (3. sor: a `prompts/improve-list21.1.md` útvonal) | a `P1` átírja az új útvonalra | `D1` |
| `docs/hu`, `docs/en` | — | **nem érintett** (mérve: egyik szóra sincs találat) | — |
| `README.md`, `README-HU.md` | — | **nem érintett** (mérve: a `framework-development.md`-re sem hivatkoznak) | — |
| `ale-spec-directory-structure.md` | gyökér-tábla (25. sor: `framework-development.md`) | a sor helyett `improvements/`: szerkezet, a hat `asdev-` skill, az ágens, a scriptek, a saját telepítő, a `framework-development.md` új helye; nem települ a célprojektbe, kívül esik a `lang-parity-check.py` és a `product-text-check.py` hatókörén. **Az oldal termék** (`product-text-check.py` `ROOT_FILES`): a sorban nem állhat `improve-list…`, `meta-improve-prompts` vagy `listNN` — fájlnév-minta nélkül írandó. A 17. sor („The framework consists of a single folder, `prompts/`…”) egy fél mondattal bővül: az `improvements/` a keret saját fejlesztői eszköztára | `D1`, `D13` |
| `ale-spec-directory-structure.md` | 1.6 `prompts/scripts/` (127. sor: kivétel-lista; 134. sor: `improvement-status.py`) | a 134. sor törölve, a 127. sor kivétel-listájából az `improvement-status.py` törölve | `D1` |
| `ale-spec-directory-structure.md` | a `prompts/` fájl-tábla (196–197. sor: `improvement-status.md`, `improvement-history.json`) | a két sor törölve (az `improvements/` sora írja le őket) | `D1` |
| `improvements/framework-development.md` (új helyen) | 1. (a kör fájljai és ága, a hibajavító út), 2. (ellenőrzések: az `improvement-status.py` útvonala, az `improvement-gate.py`), 3. (az állapot-tábla helye, a „Hibajavítások” rész), 4. (release: a meta-prompt útvonala); új szakasz: a kör menete a hat skillel és a telepítés | `D1`–`D4`, `D9`, `D12`, `D15`–`D17` |
| `improvements/meta-improve-prompts.md` (új helyen) | „Használat”, „A promptok aktuális állapota” (a 16 `prompts/improve-list` útvonalból 15, 384–413. sor; lezáráskor a `list21.1` összefoglaló bekezdése), „Determinisztikus kapu- és segéd-scriptek” (179. sor: az `improvement-status.py` leírása, mellé az `improvement-gate.py`), a parancs-blokk (230. sor: `python3 prompts/scripts/improvement-status.py --check`), „Feladatod” (1 útvonal, 426. sor; a 446. sor „a repó gyökerében, a `framework-development.md`”; a 8. ellenőrzés script-útvonala; a menet) | a skillekre mutat; új útvonalak és helyek; a 12. ellenőrzés (`D15`) | `D8`, `D15` |
| `improve-list22.md`, `improve-list22-tasks.md` (futó kör) | 7 útvonal (`D18`) | az új helyre | `D18` |
| `improvements/improvement-history.json` | a `list22` megjegyzése a `framework-development.md`-t név szerint említi | nem változik (a név ugyanaz, csak a hely más) | — |
| `improvements/README.md` | új | — | `D14` |

A záró söprés: `grep -rn "prompts/improve-list\|prompts/improvement-status\|prompts/improvement-history\|prompts/meta-improve\|prompts/scripts/improvement-status"` nulla találat az `improvement-cycles/` mappán kívül — a lezárt listák szövege `D2` szerint marad, a futó kör (`list21.1`) a mért régi útvonalakat idézi; a `list22`-t a `P1` átírja (`D18`) —; a gyökérben nincs `framework-development.md`. (`T9`)
