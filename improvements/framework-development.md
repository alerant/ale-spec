# A keret fejlesztése

Ez a dokumentum a keret **fejlesztőinek** szól: hogyan fejlődik maga az ale-spec, hol tart egy fejlesztési kör, és hogyan lesz belőle kiadás. A keretet *használó* projektnek nem kell — a felhasználói dokumentáció a `docs/` fában és a nyitólapokon (`README.md`, `README-HU.md`) él. Ez a fájl az `improvements/` mappában áll (a keret saját fejlesztői eszköztára, `improvements/README.md`), nem települ a célprojektbe, és egynyelvű (magyar).

## 1. A fejlesztési körök

A keret **fejlesztési körökben** bővül. Egy kör egy `improvements/improvement-cycles/improve-listNN.md` fájl (a pontosító körök `improve-listNN.M.md`, pl. `improve-list20.1.md`), mellette egy `-tasks.md` pipálólista (`improve-listNN-tasks.md`) és a validálás leletei (`improve-listNN-validation.md`). A kör a saját ágán fut: `improve-listNN` (a régebbi körök ága `feature/improve-listNN`). A sorszám: a következő fő sorszám a legnagyobb meglévő + 1; egy meglévő `N` kör pontosítása `N.M` (a következő szabad); mélyebb szint nincs (`improvement-gate.py next-number [--under N]`).

**A hibajavító út** ugyanazt a formátumot használja, rövidebben: `improvements/improvement-cycles/bugfix-<ÉÉÉÉ-HH-NN>-<slug>.md` + `-tasks.md`, ág `bugfix/<slug>`, ugyanaz a két gépi fejlécsor. Sorszámot nem kap; az állapot-táblában a „Hibajavítások” részben áll. Utána ugyanúgy validálás, végrehajtás és beolvasztás következik.

**Egy kör két szakasza: specifikáció, aztán végrehajtás — a váltás a Felhasználóé.**

1. **Specifikáció.** A lista fájlja írja le a kört: a mért állapotot, a döntéseket (`L<NN>-D<nn>`), a kérdéseket és a lezárásukat, a végrehajtási csomagokat, az elfogadási próbákat és a végrehajtási utasítást. Ebben a szakaszban **csak a lista és a `-tasks.md` íródik** — prompt, script, dokumentáció és telepítő nem, akkor sem, ha a javítás egysoros. Mérni szabad (és kell): `grep`, scriptek, próba-projekt egy scratch-mappában.
2. **Végrehajtás.** Csak validálás után (a független `improvement-validator` ágens ellenőrzése, a leletek átvezetve, `docs: improve-listNN — validálva…` commit) és a Felhasználó kifejezett jelére indul, és a lista végrehajtási utasítása szerint fut (a sorrend, a csomagonkénti commit, a próbák, a megállás esetei). A `-tasks.md` pipái, a lista naplója és az utolsó csomag-commit a folytatás horgonya egy megszakadás után.

**A meta-prompt** (`improvements/meta-improve-prompts.md`) a kör tudásbázisa, amit a fejlesztői skillek beolvasnak (5. szakasz): leírja a workflow-t, a prompt-fájlokat, a scripteket, a tervezési elveket és a körök tartalmi összefoglalóját. A körök **állapotát** nem ő tartja nyilván, hanem az állapot-tábla (3. szakasz).

**A körök egyik forrása: a projektekből érkező ale-spec hibajelentések.** Amikor a keret egy projektben elakad, a `/as-report-alespec-issue` elemzést ír, és a projekt beállítása szerint (alapból) issue-ként küldi a keret repójába, `alespec-issue` címkével és `project:<kód>` címkével. Egy kör felvételekor ezek az issue-k a bemenet részei; a jelentés fejléce rögzíti, melyik keret-verzióval készült (ág, commit, címke) — a felvételkor ezt a mai `main`-nel kell összevetni, mert a leírt viselkedés azóta megváltozhatott.

**A lezárt kör a múlt.** Egy lezárt kör fájljához nem nyúlunk — sem a listájához, sem a `-tasks.md`-jéhez; egy új kör felülírhatja, amit a régi épített, de a régi fájl azt rögzíti, ami akkor történt.

**Kötelező ellenőrzések minden commit előtt** (a repó gyökeréből):

| ellenőrzés | parancs | mit őriz |
|---|---|---|
| a két prompt-nyelvi fa paritása | `python3 prompts/scripts/lang-parity-check.py` és `… --strict` | a `-hu` és az `-en` fa szerkezete azonos |
| a dokumentáció fája | `python3 prompts/scripts/docs-tree-check.py` | a `docs/hu` ↔ `docs/en` paritás, a linkek, a nyitólapok mérete; a doksi-példák script-hívásai a scriptekhez mérve — minden `--kapcsoló` létezik a hívott scriptben, minden `AS_*` változót olvas egy script (`DG10`) |
| a termék szövege | `python3 prompts/scripts/product-text-check.py --check` | a termékben nincs belső hivatkozás (kör, döntés-azonosító, meta-prompt) |
| a quick-flow mérete | telepítés egy scratch-projektbe (`./install.sh --platform claude --prompt-lang <hu\|en> --project-lang <hu\|en> --path <scratch> --force --sdd-mode isolated`), majd `wc -l <scratch>/.claude/skills/as-quick-flow/SKILL.md` | a telepített `as-quick-flow` legfeljebb **445 sor**, mindkét nyelven |
| az állapot-tábla | `python3 improvements/scripts/improvement-status.py --check` | az `improvements/improvement-status.md` naprakész (3. szakasz) |

**A sorrend kapui** (a fejlesztői skillek futtatják, kézzel is hívhatók): `python3 improvements/scripts/improvement-gate.py can-implement <lista>` — a végrehajtás csak `Végrehajtásra kész` listán indul, ha a lista és a `-tasks.md` a validáló commit óta nem változott, és nincs nyitott kérdés (megszakadás után `Végrehajtás alatt` mellett is, ha azóta csak a pipák, az `Állapot:` sor és a Napló új sorai változtak); `… can-merge <lista>` — `Végrehajtás kész`, a Végrehajtás szakasz teljesen pipálva, a tábla naprakész.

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
- **Az állapot-tábla release-oszlopa** az első címke, amely a kör merge commitját tartalmazza — a beolvasztott, de még címkézetlen kör ott `—`. Hogy egy beolvasztott kör melyik kiadásba kerül, a következő címkén múlik.
- **A telepítő a forrás verzióját a célprojektbe írja:** platformonként egy `alespec-install.json` a platform mappájában (`.claude/`, `.cursor/`, `.codex/`, `.agents/`, `.github/`) — a forrás ága, commitja, `dirty`-je és a verziója: kiadás-címkén álló, tiszta forrásnál a címke (`v1.0.0`), minden más telepítésnél snapshot a legközelebbi kiadáshoz mérve (`v1.0.0-27-g350e898`, `snapshot: true`). A célprojektben az `/as-version` (`alespec-version.py`) ezt mutatja egy sorban, a ciklus mappájának `ale-spec.version` fájlja pedig rögzíti, melyik verzióval készült a ciklus (fázisonként, csak ha a verzió változott).
- **A záró üzenetek dokumentáció-linkje** is a telepített verzióhoz kötődik: a telepítő a `<doc:…>` / `<doc-link:…>` tokeneket a forrás címkéjére (címke nélkül a commit SHA-jára) mutató URL-re oldja fel. Új záró vagy folytató üzenetnél a linket is meg kell adni — a parancs **elé** (a sorrend: commit → link → `/clear` → parancs) —, és a cél-horgonynak mindkét nyelven léteznie kell — a `docs-tree-check.py` (`DG7`, `DG8`) ezt őrzi. A telepítő ugyanezekből a tokenekből (és a `skills-and-agents` oldal skill-horgonyaiból) generálja a `phase-close.py` link-tábláját (`phase-close-links.json`), így a záró üzenet farka is egy forrásból kapja a linket.
- **Ezért kell a branch akkor is, ha egy kör ágáról telepítesz** (`improve-listNN`): a verziószám önmagában félrevezetne, a sor ilyenkor `ale-spec improve-listNN @ <sha>` alakú. És **ezért érdemes kiadás előtt címkézni:** a címke a keret egy rögzített, hivatkozható állapota — a telepített projektek ezt a nevet látják.

## 5. A kör menete a fejlesztői skillekkel

A kört hat **fejlesztői skill** vezeti (csak Claude Code, csak magyarul, mindig Opus 5.5-tel). A forrásuk az `improvements/improvement-prompts/skills/asdev-*/SKILL.md`, a közös szabályaik az `improvements/improvement-prompts/asdev-common.md`; a kör szabályait a meta-promptból olvassák, nem másolják.

```
  /asdev-create-improvement-spec ─┐
  /asdev-report-bug ──────────────┼─→ /asdev-validate-improvement ─→ /clear ─→ /asdev-impl-improvement-from-spec ─→ /asdev-merge-and-release
  /asdev-create-spec-from-issue ──┘
```

| skill | mit csinál | státusz utána | commit |
|---|---|---|---|
| `asdev-create-improvement-spec` | `main` frissítése, sorszám-ajánlat (`next-number`), ág, lista + `-tasks.md` a Dokumentáció szakasszal | `Specifikáció alatt` | `docs: improve-listNN — felvétel` |
| `asdev-report-bug` | a hiba adatai, reprodukálás a mai `main`-en, `bugfix/<slug>` ág, javítási lista | `Specifikáció alatt` | `docs: bugfix-<slug> — felvétel` |
| `asdev-create-spec-from-issue` | ugyanez egy GitHub-issue-ból vagy issue-fájlból; a jelentés verziója a mai `main`-nel összevetve; megerősítés után az issue címkéi (`alespec-issue`, `project:<kód>`, `phase:…`, `platform:…`) a fejléc-táblából | `Specifikáció alatt` | `docs: bugfix-<slug> — felvétel` |
| `asdev-validate-improvement` | az `improvement-validator` ágens (friss kontextus, csak olvas és mér, a leleteit a `-validation.md`-be írja); a javítható leletek javítva, a többi kérdés; záráskor `/clear` ajánlás | `Végrehajtásra kész` | `docs: improve-listNN — validálva, Végrehajtásra kész` |
| `asdev-impl-improvement-from-spec` | `can-implement` kapu, csomagonként végrehajtás, pipa, commit; nem áll meg, amíg kész nincs, vagy döntés nem kell | `Végrehajtás alatt` → `Végrehajtás kész` | csomagonként egy |
| `asdev-merge-and-release` | `can-merge` kapu, merge a `main`-be, `chore: improvement-status`; kérésre kiadás verziószám-ajánlással (törő változás → `A`, új képesség → `B`, javítás → `C`) | `Master merge kész` | merge + `chore` |

A specifikáló skillek (`create`, `report-bug`, `from-issue`, `validate`) csak a kör fájljait (lista, `-tasks.md`, `-validation.md`) és az állapot-táblát írják. Push és GitHub-hívás csak az `asdev-merge-and-release` és az `asdev-create-spec-from-issue` dolga, mindig külön megerősítéssel; a GitHub-hívás előtt a skill a token lejáratát is ellenőrzi (7 napon belül figyelmeztet, `401`-nél megáll).

**Telepítés:** `improvements/install.sh` (szimbolikus link; `--copy` másol, `--force` idegen, azonos nevű fájlt is felülír) a repó `.claude/skills/` és `.claude/agents/` mappájába, és a munkamenet modelljét a `.claude/settings.local.json`-ba írja (`"model": "claude-opus-5-5"`). A skillek csak kézi `/asdev-…` hívásra futnak, és minden lépés előtt ellenőrzik a saját modelljüket — ha nem Opus 5.5, megállnak, és a `/model claude-opus-5-5` parancsot ajánlják. A részletek: `improvements/README.md`.
