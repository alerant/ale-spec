# `list23.2` — A régi telepítés üzenete megnevezi a projektet; a tesztek nem írnak a valódi repóba; a privát kulcs commitja és a platform elutasítása; a bejelentett issue mezői; a hibabejelentés irányítása; a teszt-oldali HTTP-kivételek

> **Állapot:** `Végrehajtás alatt` (2026-10-14) — P1–P10 végrehajtása
> **Branch:** `improve-list23.2`
> **Forrás:** https://github.com/berkiadamalerant/ale-spec/issues/6, https://github.com/berkiadamalerant/ale-spec/issues/7
>
> A Felhasználó szavaival (2026-10-14): „Megint telepíteni akartam egy projektbe az ale-spec-et, de nem sikerül: […] Régi telepítés: a platformnak nincs nyilvántartása, de a keret mappáiban 43 keretfájl áll […] Projekt: `/home/adam/OneDrive/Project/Alerant/avhga/ale-spec-demo/`. Pedig nincs benne semmilyen mappa.” A kör a `list23.1` folytatása (annak régi-telepítés felismerését pontosítja). Kiinduló `main`: `481b282` (a `list23.1` beolvasztása után).
>
> Bővítés (2026-10-14, a Felhasználó kérésére): „van még egy nyitott issue, ezt is vegyük hozzá” — a #6-os projekt-jelentés: a kivétel-listára írt privát kulcsok commitját a platform engedély-osztályozója megállította, és a keret erre nem ad útmutatást (2.5).
>
> Harmadik téma (2026-10-14, a Felhasználó szavaival): „mikor issue-t ad fel a project az as-report-alespec-issue-val akkor ezeket töltse ki: Assignees, Labels, Projects, Milestone, Relationships, Development […] A label lehetne: reported vagy valami init állapot” (2.6).
>
> Negyedik téma (2026-10-14): „az as-report-bug hogyan dönti el, hogy quick flow legyen vagy teljes? és hogy meglévő ciklusba vagy elé? ezt vizsgáld meg, hogy minden rendben van-e e körül” (2.7).
>
> Ötödik téma (2026-10-14): „van még egy issue, ezt is vedd hozzá” — a #7-es projekt-jelentés: a `03b` a lezárásakor a kód-terv `HTTP-kivételek` listáján bukik, amelyhez nem nyúlhat (2.8).

## 1. A kör hatóköre

**Benne van:**

1. **A régi telepítés üzenete megnevezi a projektet** — a telepítés és az `--uninstall` régi-telepítés kimenete a célprojekt teljes útjával kezdődik, és a törlendő keret-mappákat teljes úttal sorolja; a terv többi listája (módosított, ütköző, elárvult) előtt is ott a projekt sora (`L23.2-D1`).
2. **A `history` csak interaktív célmappa-megadásnál íródik** — `--path`-szel (tesztek, scriptek, CI) a telepítő nem írja felül a legutóbbi célmappát; `install.sh` és `install.ps1` egyformán (`L23.2-D2`, `L23.2-D3`).
3. **A T0 referencia-összevetése nem regisztrál worktree-t a valódi repóban** — a régi állapot `git archive`-ból (`L23.2-D4`).
4. **A privát kulcs és a platform elutasítása (#6)** — a kivétel-ág fájlonként kéri a kulcs eredetét, az indok a felhasználó szava, és a lista nem platform-jóváhagyás (`L23.2-D6`); a platform által letiltott commitot az ágens nem próbálja újra és nem kerüli meg (`L23.2-D7`); a fázis eleji munkafa-ellenőrzés (PC3) a mappán kívüli változás commitja előtt lefuttatja a titok-védelmet (`L23.2-D8`, `L23.2-D9`).
5. **A bejelentett issue mezői** — a bejelentés `reported` státusz-címkét kap, a hiányzó címkéket a script létrehozza (`L23.2-D10`, `L23.2-D11`); az Assignees és a Milestone szándékosan üres (`L23.2-D12`); a Projectbe a GitHub beépített „Auto-add” munkafolyamata teszi (`L23.2-D13`); a fejlesztői skillek a felvételkor a `reported`-et `in-progress`-re cserélik (`L23.2-D14`).
6. **A hibabejelentés irányítása (`as-report-bug`)** — az ajánlás indoka megnevezi, melyik ciklus vezette be a hibát, és ha nem a futó, az „elé” utat ajánlja (`L23.2-D16`); a quick-flow / teljes kérdés ajánlással (`L23.2-D17`); a nyitott ciklus felismerése a többi ciklus-ágon is (`L23.2-D18`, `L23.2-D19`); három kisebb hiba (`L23.2-D20`). A döntés menete nem változik: van futó ciklus → a skill ajánl, a felhasználó dönt.
7. **A teszt-oldali HTTP-kivételek (#7)** — a `03b` saját `HTTP-kivételek (teszt)` listát kap, a `HT1` a kettőt együtt olvassa, és a találatot a sor szakasza szerint irányítja (`L23.2-D21`); a `03b` a HTTPS-t korán méri (`L23.2-D22`); az `EV5` lépés-ellenőrzés elfogadja a `[local]` címkét (`L23.2-D23`); a `TI1` csak a teszt-táblák azonosító-oszlopát számolja (`L23.2-D24`); T0-esetek (`L23.2-D25`); a jelentés nyitott kérdésére a válasz (`L23.2-D26`).
8. A dokumentáció (9. szakasz) és a meta-prompt összefoglalója.

**Nincs benne:**

- a régi-telepítés felismerésének szabálya (a küszöb, a mappák, a közös `.agents/skills/`) — a `list23.1` óta változatlan, és a mérés szerint helyesen működött (2.1);
- a shell hibasorainak szövege (`install.sh:588`, `:683`; `install.ps1:679`, `:784`) — a T1-katalógus (`# @case … errors=`) ezekhez kötött; a projekt útja a helper kimenetébe kerül, amely közvetlenül fölöttük áll;
- a most beragadt 7 worktree-bejegyzés eltakarítása (`git worktree prune`) — egyszeri helyi teendő, nem a keret része (a Felhasználónak ajánlva, 7. Napló);
- a #6 jelentésének „mérlegelt alternatívája” (a `phase-commit.py` ismerje fel az elutasítást, és maga hívja a parancsot) — a jelentés maga is elveti: a script nem látja a platform döntését, és a megkerülés a védelem célja ellen menne;
- a Projectbe tétel a scriptből (GraphQL) — a Q7 szerint nem; a Relationships és a Development mező — a bejelentéskor nincs mihez kötni (a javító ág és a PR később keletkezik; a kör a beolvasztáskor kommentben a merge-SHA-t adja);
- a hibabejelentés „később” útja (egy nem sürgős, a futó ciklushoz nem tartozó hiba felfüggesztés nélkül egy későbbi ciklus bemenete) — a Felhasználó szerint a mai két út elég: van futó ciklus → bele vagy elé, a felhasználó dönt;
- a korábbi issue-k (#1–#6) utólagos címkézése — egyszeri karbantartói lépés, nem a keret része;
- a #6 „projekt saját teendője” (a hat kulcs sorsa a jelentő projektben) — nem a keret dolga;
- a tesztek Python-rétegének forrásmásolatra állítása (a Q1 (b) útja) — a `L23.2-D2` után a `--path`-os hívás a `history`-t nem írja, más írás a forrásba a telepítőből nem megy (2.2).

## 2. A mért állapot (2026-10-14, `main` `481b282`)

### 2.1 A bejelentett hiba reprodukálása

A Felhasználó futása a `improve-list23.1` ág telepítőjével ment (`24a01e2`; az üzenet szövege csak ott állt, a `main`-en akkor még nem — `git grep "fájllista előtti" improve-list23.1`), a régi-telepítés logikája a `14573c1` (P1) óta változatlan (`git diff 14573c1 24a01e2 -- prompts/scripts/install-helper.py install.sh` üres).

- A megnevezett projektben (`/home/adam/OneDrive/Project/Alerant/avhga/ale-spec-demo`) **nincs** `.agents` mappa; a régi `.agents` és `.claude` a Kukában áll (`~/.local/share/Trash/info/.7.agents.trashinfo`: `DeletionDate=2026-10-13T22:35:47`), a projekt mappájának mtime-ja azóta változatlan (`2026-10-13 22:35:47`) — a futás idején (01:13 után) sem volt benne.
- A `24a01e2` telepítője ennek a projektnek a másolatain (scratchpad; `node_modules` nélkül és vele; `--path`-szel és interaktívan, a Felhasználó választásaival: antigravity, központosított, `antigravity` CI-ágens, `skip`) **minden esetben `Success`**.
- A „43 keretfájl” pontosan egy **másik** projektre illik: `/home/adam/repositories/Alerant/alespec-demo` (régi antigravity-telepítés 2026-10-01-ről, nyilvántartás nélkül, 60 fájl a három keret-mappában) — `install-helper.py antigravity … --plan` a másolatán: „a keret mappáiban **43** keretfájl áll”, `PLAN legacy=1`. A Kukából visszaállított régi `ale-spec-demo/.agents` 36-ot adna, más jelölt (`find /home /tmp -path '*/.agents/scripts'`) egyiket sem.

**Következtetés:** a felismerés helyesen működött, a telepítő egy másik célmappára futott. Két hiba tette ezt észrevehetetlenné és valószínűvé:

1. **A kimenet nem nevezi meg a projektet.** `prompts/scripts/install-helper.py:2006-2017` (`print_plan`) és `:2127-2135` (`uninstall`) csak a darabszámot és a mappák **relatív** útját írja ki (`print_legacy_removal`, `:1795-1802`: `    - .agents/agents`); a `install.sh:588` / `:683` hibasora sem. A célmappa egyetlen sora az 1. lépés `Célprojekt:` sora (`install.sh:225`, `install.ps1:282`), amely a hibaüzenet előtt képernyőkkel korábban áll — a Felhasználó idézete ezt már nem tartalmazza.
2. **Az Enter-alapértelmezés megbízhatatlan** (2.2): a „Legutóbbi telepítés helye” a keret tesztjeinek utolsó célmappája lehet.

Mellékmérés: az interaktív célmappa nem lesz abszolút (`install.sh:229` `PROJECT_PATH="${project_path}"`, a `--path` ága igen: `:1146` `cd … && pwd`) — egy relatív bevitel relatívan jutna a helperhez; a kiírásnál ezért a helper oldja fel (`L23.2-D1`).

### 2.2 A `history` fájl

- Író: `install.sh:107-121` (`save_history`), hívás `:1185` — **minden** sikeres telepítés után, `--path`-nél is; `install.ps1:118-133` (`Save-History`), hívás `:1235-1237` ugyanígy. Olvasó: csak az interaktív 1. lépés (`install.sh:179` `load_last_project_path`, `install.ps1` `Ask-ProjectPath`).
- A repó `history`-ja a felvételkor: `LAST_PROJECT_PATH=/tmp/alespec-ft-27roltu4/sh/copilot__en-en__command`, `LAST_INSTALL=2026-10-14 02:18:45` — a `list23.1` záró tesztjének (`20261014T001226Z-dev`, 02:12–02:18) egy T1′ esete. A 2.7 gépi próbája után (10:32) már `…/scratchpad/rb/after-02` — a specifikálás saját, `--path`-os mérése is felülírta (a `L23.2-D2` második bizonyítéka; a validálás mérése).
- A forrás: a tesztek Python-rétege a **valódi repó** telepítőjét hívja — `tests/lib/layout.py:39-47` (`install()`, `src_root` nélkül `ROOT`), hívói: `tests/lib/t0.py` (4 hívás, köztük a 144 telepítés), `t1.py:115`, `t1p.py:150` (a `sh/<kombináció>` célmappa — ez írta a mai sort), `t3core.py:117`, `t0scripts.py:213`. A bats és a Pester forrásmásolatból telepít (`tests/bats/helpers.bash:1-11`: „a valódi repóba nem írhat teszt”; `tests/pester/install.Tests.ps1:28`) — a Python-réteg ezt a szabályt sérti.
- A `history`-ra épülő esetek: `T1-050` (interaktív út → `history` íródik, `tests/bats/install.bats:356-363`, Pester `:420-424`), `T1-053` (Enter = a legutóbbi hely; a megszűnt hely jelezve, bats `:380-391`, Pester `:442-448`) — mindkettő interaktív, `--path`-os `history`-írást egyik teszt sem vár (`grep -n history tests/bats/install.bats tests/pester/install.Tests.ps1`).
- A dokumentáció: `docs/{hu,en}/installation.md:32` („Újratelepítéskor a legutóbbi célmappa automatikusan fel van kínálva … `history`”), `ale-spec-directory-structure.md:29` (a `history` sora).

### 2.3 A T0 referencia-összevetése és a worktree-k

- `tests/lib/t0.py:416-437` (`golden_diff`, hívás `:469`): a `<base>` ref telepítéséhez `git worktree add --detach <workdir>/base-src <base>` **a valódi repóban**, a `finally` ágban `worktree remove --force`. Megszakadt futásnál (időkorlát, Ctrl+C) a `finally` nem fut, a `/tmp` munkamappa viszont eltűnik → a bejegyzés beragad.
- Ma: `git worktree list` 7 `prunable` bejegyzés, mind `/tmp/alespec-ft-*/base-src`, mind `0e1fad4`, a mappájuk nem létezik.
- `git archive` a `.gitattributes` szerint a `VERSION` helyőrzőjét kitölti (`VERSION export-subst`) — a régi állapot telepítése így a git nélküli (zip) úton kapja a verzióját; a `golden_diff` csak naplóba ír (a változott fájlok diffje), kapu nem épül rá.
- `tests/lib/t0scripts.py:282` is `worktree add`-ot hív, de egy eldobható tárolóban (`root`), nem a repóban — nem érintett.

### 2.4 A régi telepítés kimenetére épülő tesztek

`T1-085`, `T1-087`, `T1-094`, `T1-095` (bats `:719-735`, `:794-817`, `:930-946`, `:1045-1049`; Pester `:781-796`, `:848-874`, `:980-996`, `:1092-1096`) a shell hibasorát és a „Régi telepítés” szót várják — a `L23.2-D1` ezeket nem változtatja (a shell sorai maradnak, a helper sora bővül). A `T1-094` a törlendő és a közös mappák sorát **relatív** alakban várja — bats `:973` („A .agents/skills egy másik telepített platformé is (antigravity) — ezt ne töröld.”), `:974` (`- .codex/agents`), `:975` (negatív: `- .agents/skills$`), `:991` (`- .github/instructions/as-*.instructions.md`), `:992` (`- .github/scripts`); Pester `:1020-1022`, `:1038-1039` ugyanezek. A `L23.2-D1` ezeket abszolútra írja át, ezért a két tesztfájl a `P1` része. (A felvételkori `grep -n "    - \."` a négy szóköz miatt nem talált — a validálás mérése, 2026-10-14.)

### 2.5 A #6-os issue: a privát kulcs commitja és a platform elutasítása

A jelentés (`[FLOWX-JAVA]`, 2026-10-13, `improve-list23 @ 6566622`, `dirty`, `claude`, prompt `en`, projekt `hu`; címke nélkül, komment nincs): a `03a` belépésekor hat **követetlen** privát kulcs (PKCS#8) állt a munkafában a ciklus mappáján kívül; a PC3 kérdésére a fejlesztő a „commitold most”-ot választotta; a kulcsok nélküli commit átment, a kivétel-lista és a `.gitignore` commitja is, a hat kulcs `git add` + `git commit` hívását viszont a platform engedély-osztályozója háromszor, indoklás nélkül elutasította. A kivétel-lista indokát az ágens fogalmazta („szándékosan követett fejlesztői kulcs”), a kulcsok eredetét nem kérdezte. A jelentés elfogadási kritériumai: fájlonként az eredet, az indok a fejlesztő szava; platform-elutasításnál nincs újrapróbálás és kerülő út; a lista dokumentációja kimondja, hogy nem platform-jóváhagyás.

Összevetve a mai `main`-nel (`481b282`) — **mind a három nyitott**:

- **A kivétel-ág** (változatlan a jelentés óta): `prompts/shared-hu/write-boundary.md:19` / `shared-en/write-boundary.md:21` („ha … a felhasználó azt mondja, szándékosan követett tesztkulcs, … egy új sort írsz (`<útvonal> # <a felhasználó indoka>`)”); `prompts/shared-{hu,en}/phase-commit.md:33` („fájlonként megkérdezed, szándékosan követett tesztkulcs-e”); a script kiírása `prompts/lang/status-keys.json:647` `hu/ui/tls_private_key_action` (és az `en` párja): „kérdezd meg a felhasználót fájlonként, szándékosan követett fejlesztői / teszt kulcs-e”; `prompts/scripts/secrets-check.py:12-18` (a fejléc); `prompts/lang/{hu,en}/env-readme.md:12` (a telepített `.alespec-env/README.md`). Az eredetet (helyben generált / dev-környezet / külső szolgáltatás) egyik sem kérdezi, és egyik sem mondja ki, hogy a lista csak a keret kapuját engedi át.
- **A platform elutasítása:** `grep -rn -i -E "letilt|elutasít|engedély-osztályoz|auto mode" prompts/shared-hu prompts/skills-hu` — a commitra vonatkozó találat nincs. Az egyetlen rokon szabály az `EX1` (`shared-hu/validate-steps.md:41`, `validate-loop.md:174`: a parancs-jóváhagyást kérni nem tudó subagent), a fő ágens letiltott hívására nem szól. A PC2 (`shared-{hu,en}/commit-no-ask.md#commit-rule`, egy bekezdés) 20 skillbe jut el (13 közvetlenül, 7 a `phase-commit.md`-n át), a quick-flow-ba soron belül (a forrás-jegyzet szerint, `commit-no-ask.md:1-8`) — egy mondat a bekezdésben a quick-flow sorszámát nem növeli.
- **A PC3 commitja a titok-védelem nélkül** (a jelentésben nem szereplő, saját mérés): a `commit-no-ask.md#worktree-check` (PC3, `:12`; 10 skill: `02`, `03a`, `03b`, `05`, `06`, `07`, `08`, `09`, `09a`, `validate-quick-flow`) a mappán kívüli változásra „egy körben megkérdezed, commitáld-e most vagy folytasd” — a commit kézi `git add` + `git commit`, a `secrets-check.py` itt nem fut (az a `phase-commit.py`-ban fut). Scratch-próba (friss tároló, egy `certs/dev.key` PKCS#8-fejléccel): követetlenül `secrets-check.py` → `exit 0`; `git add` után → `exit 1`, a `tls_private_key_action` teendőjével. A meglévő script tehát a stage-elt kulcsot elkapja — a PC3-nak a commit előtt le kell futtatnia.
- **T0:** `tests/lib/t0scripts.py:543-575` (`_sx_exceptions`) a követett (commitolt) kulcsot méri; stage-elt, még nem commitolt kulcsra eset nincs.
- **Dokumentáció:** `docs/{hu,en}/quality-gates.md:140-142` (a kivétel-lista mint a validálási írási határ kivétele), `docs/{hu,en}/troubleshooting.md:17` („A commit megáll a titok-védelmen” sor), `docs/{hu,en}/conventions.md:100` (a PC3 leírása: „a mappán kívüli változásra … rákérdez”), `docs/hu/troubleshooting.md:80` (a `PC1`–`PC3` szójegyzék-sora).

### 2.6 A bejelentett issue mezői (harmadik téma)

- **A címkék:** a `prompts/scripts/alespec-issue.py` `build()` (`:741-748`) a `alespec-issue`, `project:<kód>`, `phase:<a Fázis első szava>`, `platform:<platform>` címkét adja; a küldés **eldobja** a repóban nem létezőt — a `gh`-úton `:789-799` (`gh label list`, `kept` / `dropped`, a `dropped` üzenet), az API-úton `:838-846` ugyanígy; a Jira-cél (`:885`) a címkéket szabadon felveszi. Státusz-címke nincs.
- **A repó mai címkéi** (`gh label list -R berkiadamalerant/ale-spec`): a GitHub 9 alapcímkéje (2026-09-27) és az `in-progress` (2026-10-14, a #6 felvételekor jött létre) — a keret címkéi közül **egy sincs**. Ezért az #1–#6 egyike sem kapott címkét a bejelentéskor (`gh issue list --state all`: `labels=` üres, kivéve a #6 `in-progress`-ét); mind a hat issue szerzője `berkiadamalerant` (a repó gazdája).
- **Assignees, Milestone:** a script nem küldi (`_gh_cmd` `:761-766`: csak `--title`, `-F`, `--label`; az API-törzs `:848`: `title`, `body`, `labels`). A repóban milestone nincs (`/milestones` → 0).
- **Projects:** a felhasználónak egy Project (v2) van (`user.projectsV2.totalCount = 1`), de a `secrets/gh-api-key` finomhangolt tokenje nem éri el (`FORBIDDEN: Resource not accessible by personal access token`) — felhasználói Projecthez klasszikus token kellene `project` jogkörrel. A Projects v2 beépített „Auto-add to project” munkafolyamata egy repó issue-it szűrő szerint (pl. `is:issue label:reported`) token nélkül felveszi.
- **A jogosultság:** a GitHub a címkét, az assignee-t és a milestone-t a létrehozáskor csendben figyelmen kívül hagyja, ha a bejelentőnek nincs írási (triage) joga a repóhoz; címkét létrehozni `Issues: Read and write` joggal lehet — ezt a jogot a `docs/{hu,en}/conventions.md:260` már kéri a `ALESPEC_ISSUE_GITHUB_TOKEN`-hez.
- **A fejlesztői skillek:** `asdev-create-spec-from-issue/SKILL.md:88-110` (a címkék listája, a hiányzók létrehozása, `--add-label …,in-progress`), `asdev-create-improvement-spec/SKILL.md:92-97` (`in-progress` + komment), `asdev-merge-and-release/SKILL.md:65-70` (`--remove-label in-progress`, zárás) — a `reported`-et egyik sem ismeri.
- **A tesztek:** a `tests/lib/t0scripts.py` `alespec-issue` esetei (`:646-720`: `scan`, `send` a `command` célon) a GitHub-utat nem mérik; a `tests/tools/gh` csonk (`:1-20`) a `pr`, `api`, `auth`, `repo` alparancsokat ismeri, az `issue create`-et és a `label`-t nem.
- **A dokumentáció:** `docs/{hu,en}/conventions.md:262` („címkék, ahol a cél ismeri őket (`alespec-issue`, `project:<kód>`, `phase:<fázis>`, `platform:<platform>`; a repóban nem létező címke kimarad, egy sorban jelezve)”); a `prompts/lang/{hu,en}/00-project-setup.md:228` („a címben a projekt-kód, címkékkel”); `improvements/framework-development.md:107`, `:110` és a meta-prompt „Az issue életútja” bekezdése (`:507`).

### 2.7 A hibabejelentés irányítása (negyedik téma)

A mai menet (`prompts/skills-{hu,en}/report-bug.md`):

- **A futó ciklus** a mostani ágból (`:55-61`: `git branch --show-current` → `cycle-NN…`, a fázis a `cycle-status.py`-ból); **nincs futó ciklus** → csak a külön hibajavító ciklus, felfüggesztés nélkül (`:63`).
- **Az irányítás** (`:104-114`): a futó ciklus **fázisa** szerint ajánl — tervezés (`02`–`04`) és a quick-flow első két fázisa → a futó ciklusba (Ág 1); azon túl (`05`–`09`, a quick-flow implementáció és validálás) → elé, külön hibajavító ciklusba, a futó felfüggesztésével (Ág 2). A felhasználó **bármelyiket választhatja** (`:114`); a tervezésen túli Ág 1 a ciklus újrajárását jelenti az olvasó fázistól (`:128`, `as-synchronize-cycle`). A kérdés szövege (`lang/{hu,en}/report-bug.md` `iranyitas-kerdes`) a súlyosságot, a fázist és az ajánlást mutatja.
- **Quick-flow vagy teljes**: csak az Ág 2-nél kérdés, egy félmondatnyi támpont („egy kis, körülhatárolt javításnál a `quick-flow` a természetes”, `:114`); a quick-flow saját feltételei (`prompts/skills-hu/quick-flow.md:26-34`: 3–4 lépés, egy komponens, nincs architektúrális döntés) és a kutató subagent lelete (a gyanús kódút) nem része az ajánlásnak.

**Gépi próba** (scratchpad, a `tests/states/after-01` és `after-02` (hu) klónja, claude-telepítés): Ág 1 a spec előtt (`after-01`) → `phase-close.py --phase report-bug` → `/as-write-spec input: @specs/roadmap.md, ciklus: cycle-01-slugify`; a spec után (`after-02`) → `/as-synchronize-cycle input: @specs/cycle-01-slugify`; Ág 2 a fő ágon `cycle-open.py --create bad-slug --bugfix-for 01` → `cycle-02_bugfix-for-01_bad-slug`, a következő lépés `/as-write-spec …`; `--flow quick-flow` → `cycle-02_quick-flow_bugfix-for-01_bad-slug`, a következő lépés `/as-quick-flow input: @…/bugfix-01/bug-report.md`. A `02` a hibajegyet bemenetként olvassa (`02-write-spec.md:303`, `shared/bugfix-input.md`); a visszatérést a `09` (`:413`) és a `09b` (`:214`) záró üzenete mondja ki — a quick-flow hibajavító ciklus is ezeken zárul (`lang/hu/validate-quick-flow.md:24-28`). **A script-oldal rendben van.**

**A hiányok:**

1. **Az ajánlás csak a fázist nézi**, azt nem, hogy a hiba a futó ciklusé-e: az **Érintett ciklus** mezőt (`lang/hu/report-bug.md` sablon) a skill összegyűjti, de az irányítás nem használja. Egy régi, kiadott ciklus hibája a tervezés alatt „a futó ciklusba” ajánlást kap — a javítás a funkcióval együtt, `bugfix-for` PATCH-lépés nélkül menne ki. (A döntés a felhasználóé marad; a kérdésből hiányzik ez az információ.)
2. **Quick-flow vagy teljes: nincs ajánlás**, csak kérdés (fent).
3. **A futó ciklus csak a mostani ágból**: a fő ágon állva egy másik ágon nyitott ciklus nem látszik. Mérve (`after-02` klón, a `main`-en, a `feature/cycle-01-slugify` ág nyitott): `cycle-open.py --create … --bugfix-for 01 --json` → `"warnings": []`; a skill „nincs futó ciklus”-t lát, és felfüggesztés nélkül nyit egy újat. Ha a másik ciklus a `06`–`09` sávban jár, ez a `PW1`-et sérti (`shared-hu/parallel-cycles.md:21`: egyszerre egy aktív ciklus a `06`–`09` sávban; a felfüggesztett nem foglalja). A `cycle-open.py` `scan()` (`:122-146`) csak a számokat gyűjti (helyi, távoli ágak, `specs/`, roadmap), a nyitottságot (be nem olvasztott ág, `suspended.md`) nem; más script sem (`grep -l "no-merged" prompts/scripts/*.py` üres).
4. **Kisebb hibák:** (a) a ki nem indult ciklus (a `01` után, a spec előtt — `after-01`: minden fázis „MÉG NEM FUTOTT”) nem szerepel az irányítás táblájában (`report-bug.md:106-110`, `docs/{hu,en}/full-flow.md#bugfix-route`, `docs/{hu,en}/alespec-sdlc.md` hu `:181-184`, en `:187-190`) — a script helyesen kezeli (`/as-write-spec`); (b) ugyanaz a mondat kétszer (`report-bug.md:149` és `:151`, az `en` párban is); (c) a quick-flow sora `bugfix-01/`-et ír (`:109`), a sorszám-szabály a következő szabad `XX` (`:120`).

**Tesztek:** `T0/scripts/cycle-open/*` (`tests/lib/t0scripts.py:298-…`, `:1114`), a T3 `report-bug` két esete (`tests/lib/t3cases.py:208-221`, `after-06`-ból). **Dokumentáció:** `docs/{hu,en}/full-flow.md` hu `:168-…`, en `:167-…` (`#bugfix-route`, a tábla), `docs/{hu,en}/alespec-sdlc.md:164-210` („Irányít”, a tábla), `docs/{hu,en}/skills-and-agents.md:28` (az `as-report-bug` sora), `docs/{hu,en}/conventions.md:42` (a `cycle-open.py`), `ale-spec-directory-structure.md:179` (a `cycle-open.py` sora).

### 2.8 A #7-es issue: a teszt-oldali HTTP-kivételek (ötödik téma)

A jelentés (`[FLOWX-JAVA]`, 2026-10-14, `improve-list23 @ 6566622`, `dirty`, `claude`, prompt `en`, projekt `hu`; címke nélkül): a `03b` a helyi mockok `http://` címeit a `test-conventions.md` receptjeiből szó szerint átemeli (`TC1/a`); a záró `analyze-gate-check.py --plan-only` 53 `Must fix`-et adott (`HT1` ×11, `HT3` ×2, `TS3` ×5, `TI1` ×1, `EV5` ×34); a teszt-oldaliak javítása után 9 `HT1` maradt `célfázis: 03`-mal, amelyet a `03b` nem javíthat (a `HTTP-kivételek` lista a kód-félé), ezért a lezárt `03a` újranyílt. Javaslatai: saját teszt-oldali kivétel-lista, a `HT1` célfázisa a sor szakaszából, korai mérés a `03b`-ben, az `EV5` névszabályának kimondása, a `TI1` hézag-számolásának szűkítése; nyitott kérdés: a `03a` újrazáró commitja a `03b` félkész teszt-tervét is vitte.

Összevetve a mai `main`-nel (`481b282`, a `list23.1` visszaküldésével):

- **A `HT1` (fő pont) — áll.** A kivétel-lista egyetlen szakaszból jön (`prompts/scripts/doc_parsers.py:742-751` `http_exceptions`: `sec("plan_http_exceptions")`, a `Környezeti koordináták` alatt, `03a-write-code-plan.md:351`); a `check_http_everywhere` (`analyze-gate-check.py:1542-1563`) a terv egészét a kivétel-szakasz nélkül pásztázza, és minden találatot fix `f.add("HT1", "03", …)`-mal jelöl (`:1560`). A `HT3` már ismeri a `03b`-t (`:1634`), a `HT1` nem. A `03b` négy megengedett bővítése (`03b-write-test-plan.md:94-98`) között a lista nincs. **A különbség a jelentéshez képest:** a `03b` záró kapujának `exit 1` ága ma a kód-félre eső tételt visszaküldi a `03a`-nak (`plan-input-from-next.md`, NX3, `:733`) — formális út, de a `03a` ugyanúgy újranyílik egy olyan sor miatt, amelyet nem láthatott.
- **A korai mérés — hiányzik.** A `03b` a kaput csak a lezáráskor futtatja (`:719-735`); a `quality-check-plan-test.md`-ben HTTPS-tétel nincs (`grep -n -i "https\|HT1"`: csak a `:44` „HTTP státusz” sor), a kód-oldaliban van (`quality-check-plan-code.md:48`).
- **Az `EV5` — valódi kapu-hiba, reprodukálva.** A forgatókönyv kanonikus fejlécében (`#### TS-01 [local] — <cím>`, `03b-write-test-plan.md:310`, EV8) a `parse_ts_blocks` (`doc_parsers.py:226-240`) a címkét a `scope` mezőbe teszi, a `cim`-ből kiveszi (próba: `'#### TS-01 [local] — Bejelentkezés mockkal'` → `cim = 'Bejelentkezés mockkal'`); az `EV5` lépés-ellenőrzés (`analyze-gate-check.py:2997-3002`) csak a `cim`-ben keresi a `lokális|local` szót, a `scope`-ot nem nézi → a `[local]` címkés forgatókönyv lokális hívása is `Must fix` (a jelentés 34 találata). Az üzenet (`status-keys.json:961` `ag_ev5_step`) „írd bele a nevébe”-t mond, a skill a címkét írja elő.
- **A `TI1` — áll.** A `check_test_ids` (`:2419-2435`) a `TC-NN`-eket a három teszt-szakasz **teljes szövegéből** gyűjti (`TC_ID_RE`, `:2402`, `plan_test_ids` `:2409-2416`) — egy szövegbeli hivatkozás egy más ciklus tesztjére (`TC-12`) hézagot okoz.
- **A nyitott kérdés** (a `03a` újrazáró commitja a `03b` félkész tervét is vitte): a két fél egy fájl (`plan.md`); a `list23.1` óta szabály, hogy visszaküldéskor a küldő félkész dokumentuma a munkafában marad, és a fogadó fázis-záró commitja viszi (`L23.1-D14`, `commit-no-ask.md` PC3 kivétele) — szándékos.
- **Tesztek:** a `tests/lib/t0scripts.py` `analyze-gate-check` esetei (`:769-777`, `:873`, `:1241`, `:1569`) `HT1`-et, `EV5`-öt, `TI1`-et nem mérnek (`grep -n "HT1\|EV5\|TI1"` üres).
- **Dokumentáció:** `docs/{hu,en}/quality-gates.md` hu `:101`, en `:100` (a szempontlista HTTPS-pontja) és hu `:218`, en `:217` (a kapu `http://`-mérése), `docs/{hu,en}/cycle-artifacts.md:129` (a `TLS-kapcsolatok` tábla és a `HTTP-kivételek` lista), `docs/{hu,en}/full-flow.md:134` (a tanúsítvány a helyi tesztekben); a `troubleshooting.md:59` szójegyzék-sora (`HT1`–`HT3`).

## 3. Döntések

**`L23.2-D1` — a projekt a kimenetben, teljes úttal.** (2.1) A helper minden olyan kimenete, amely a célprojekt fájljairól vagy mappáiról listát ad, egy sorral kezdődik: `  Projekt: <a célmappa abszolút útja>` (`Path(dest).resolve()`). Érintett: `print_plan` — a régi telepítés ága és a többi lista (módosított, ütköző, elárvult), ha legalább egy listát kiír; az `uninstall` — a régi telepítés két ága, a rendes ág listája (`install-helper.py:2163-2167`: „Törlődik (változatlan keretfájl)”, „Marad — …”; és a végrehajtás utáni „Eltávolítva … / Megmaradt …” sorok) és a „Nincs mit eltávolítani” előtti sor („Ehhez a platformhoz nincs ale-spec telepítés **a `<út>` projektben**”). A `print_legacy_removal` a törlendő keret-mappákat **abszolút** úttal sorolja (`    - /…/projekt/.agents/agents`), így a sor másolható, és a felhasználó látja, hol keresse; a közös mappa sora is abszolút. A darabszámos mondat változatlan. A `T1-094` állításai (2.4) az új alakra váltanak: `"- ${PROJ}/.codex/agents"`, `"A ${PROJ}/.agents/skills egy másik telepített platformé is …"`, a negatív állítás a `- ${PROJ}/.agents/skills$` sorra (bats és Pester azonos azonosítóval). A shell hibasorai (`install.sh:588`, `:683`, `install.ps1:679`, `:784`) változatlanok (1. hatókör). A helper kimenete mindkét telepítőn ugyanaz (a `.ps1` is a helpert hívja) — a `T1p/equal` bájtra azonos fát vár, a konzolkimenetet nem.

**`L23.2-D2` — a `history` csak interaktív célmappánál.** (Q1 (a)) Az `install.sh` a `history`-t csak akkor írja, ha a célmappát az 1. lépés kérdezte (`ask_project_path`); `--path` mellett nem — sem létrehozni, sem felülírni. Megvalósítás: egy jelző (`PATH_ASKED=1` az `ask_project_path` végén), a `main()` `save_history` hívása ehhez kötve (`install.sh:1185`); az `install.ps1` ugyanígy (`Ask-ProjectPath` → `$script:PATH_ASKED`, `:1235-1237`). Az `--uninstall` ma sem ír `history`-t — nem változik. Következmény: a tesztek Python-rétege (2.2) és minden scriptelt / CI-telepítés a felhasználó alapértelmezését többé nem írja felül; egy `--path`-os kézi telepítés sem frissíti — a felajánlott mappa a legutóbbi **interaktívan megadott** célmappa.

**`L23.2-D3` — új T1-eset: `T1-096`.** (`framework-development.md` 6.8) bats és Pester azonos azonosítóval, `# @case T1-096 switches=--path platforms=claude` sorral: (a) a forrásban nincs `history` → egy `--path`-os telepítés után sincs; (b) a forrásban egy ismert `history` áll → a `--path`-os telepítés után bájtra azonos. A `T1-050` (interaktív → íródik) és a `T1-053` változatlanul zöld — ez a D2 másik fele.

**`L23.2-D4` — a T0 régi állapota `git archive`-ból.** (Q2) A `golden_diff` (`tests/lib/t0.py:416-437`) a `<base>` refet `git archive --format=tar <base>` + kicsomagolás útján teszi a futás saját mappájába (`<workdir>/base-src`), worktree-regisztráció nélkül; a `finally` ág helyett a munkamappa a futással együtt törlődik. Hibánál (ismeretlen ref) a mai napló-sor marad („a `<base>` … nem jött létre: …”). A naplóba írt diff tartalma nem változik, kivéve a verzió-mezőket (a régi állapot a `VERSION` fájlból kapja a verzióját, 2.3) — a `golden_diff` csak tájékoztat, kapu nem épül rá.

**`L23.2-D5` — a záró teszt token nélkül.** (A Felhasználó állandó szabálya, és ebben a körben kifejezetten jóváhagyva — Q11; a `list23.1` 6.1-gyel egyezően.) A kockázat ismert: a PC2/PC3 szöveg és a `03b` korai mérésének valódi hatását csak a `grep` és a T0 méri. A kör T0 + T1 + T1′ futással zár (6.1); a T2/T3 csak kifejezett kérésre. A `can-merge` `--auto` feltételét a beolvasztáskor a Felhasználó oldja fel, a Naplóban rögzítve.

**`L23.2-D6` — a kivétel-ág: fájlonként az eredet, a lista nem platform-jóváhagyás.** (Q4 (1); #6) A titok-védelem kivétel-ága kulcsonként kérdez: **honnan való** — (a) helyben generált teszt- / fejlesztői kulcs, (b) egy közös fejlesztői környezet kulcsa, (c) egy külső szolgáltatás kulcsa —, és **megosztott-e a remote** (a `git remote -v` alapján az ágens megnevezi). A kivétel-lista sorának indoka a felhasználó szava az eredettel (`<útvonal> # <eredet>: <a felhasználó indoka>`), nem az ágens fogalmazása. (b)-nél és (c)-nél az ágens a követésből való kivételt ajánlja (a második út), és csak a felhasználó kifejezett ismételt igenjére ír a listára. Minden helyen egy mondat: **a lista csak a keret titok-védelmét engedi át** — a platform engedély-rendszerét, a szerver push-védelmét és a git-történetet nem; egy valódi kulcs a történetben marad. Helyek (hu + en): `write-boundary.md` (a kivétel bekezdése), `phase-commit.md:33` (az `exit 1` titok-ága), `status-keys.json` `tls_private_key_action`, `secrets-check.py` fejléce, `env-readme.md:12`, és `skills-{hu,en}/00-project-setup.md:76` (a `static-checks` lépés: a tesztkulcsokat „egy jóváhagyással” veszi fel a listára — itt is kulcsonként az eredet, és a „nem platform-jóváhagyás” mondat; a validálás mérése).

**`L23.2-D7` — a platform elutasítása: nincs újrapróbálás, nincs kerülő út.** (Q4 (2); #6) A PC2 bekezdése (`commit-no-ask.md#commit-rule`, egy bekezdés marad) egy mondattal bővül: ha a platform engedély-rendszere a commitot (vagy bármely git-hívást) letiltja, az ágens **nem ismétli** ugyanazt a hívást, **nem keres kerülő utat** (más parancs-alak, darabolás, script), hanem megáll, megmondja, melyik hívás akadt el és a valószínű okát (például privát kulcs a commitban), és a felhasználónak a pontos parancsot adja, amit maga futtathat (Claude Code-on `! <parancs>`). A szabály minden commitoló skillt elér (20), a quick-flow-t is; a `phase-commit.md:33` „legfeljebb 2 próbálkozás” mondata a keret saját megállására szól — elé egy félmondat: a platform elutasítása nem próbálkozás, hanem azonnali megállás.

**`L23.2-D8` — a PC3 commitja előtt a titok-védelem.** (Q4 (3)) A PC3 (`commit-no-ask.md#worktree-check`, egy bekezdés marad): a mappán kívüli változás listájában az ágens a privát kulcsnak látszó fájlt (név: `*.pem`, `*.key`, `*.p12`, `*.pfx`, `id_*`, vagy kulcs-fejléc) **külön megnevezi** a kérdésben; ha a felhasználó a commitot kéri, a menet: `git add <a megnevezett fájlok>` → `python3 <scripts>/secrets-check.py` → `exit 0`-nál a commit; `exit 1`-nél a kimenet teendője (a `L23.2-D6` szerinti kivétel-ág, vagy a kivétel a követésből) — a stage-elt kulcs commit nélkül marad (`git restore --staged <fájl>`, ha a felhasználó a második utat választja). A `phase-commit.py` és a `secrets-check.py` kódja nem változik.

**`L23.2-D9` — T0-eset a stage-elt kulcsra.** Új eset a `tests/lib/t0scripts.py` `CASES`-ében: `secrets-check/staged` (a `secrets-check/exception-list` után, `:1640`); a `REQUIRED_SCRIPT_CASES` (`:1679-1680`) változatlan — a `T0/completeness` a `secrets-check`-et nem követeli, de az eset a `CASES`-ben fut. Az eset egy stage-elt, nem commitolt privát kulcsra `exit 1`-et vár a teendővel; ugyanez a kulcs a kivétel-listán `exit 0`. Ez a `L23.2-D8` menetének gépi alapja; a teendő-szöveg új eleme (az eredet kérdése) is a várt kimenetben áll.

**`L23.2-D10` — a `reported` státusz-címke.** (Q5) A `build()` címkéi a `reported`-del bővülnek (minden cél kapja, amelyik címkét visz: GitHub, Jira). Az issue életútja címkékkel: `reported` (bejelentve) → `in-progress` (a kör felvette, `L23.2-D14`) → lezárva (`completed` / `not planned`).

**`L23.2-D11` — a hiányzó címkét a script létrehozza.** (Q5) A GitHub-út mindkét ága (`gh` és API) a hiányzó címkét **létrehozza**, nem dobja el: `gh label create <név> --color <szín> --description <leírás> -R <repo>`, illetve `POST /repos/<repo>/labels`. Rögzített színek és angol leírások (a címkenevek is angolok, és a repó minden bejelentő projekté): `reported` (`fbca04`, „Reported by a project, not yet triaged”), `alespec-issue` (`5319e7`, „Analysis sent by as-report-alespec-issue”), `project:*` (`0e8a16`), `phase:*` (`1d76db`), `platform:*` (`c5def5`) — a három előtagos egy-egy közös leírással. Ha a létrehozás bukik (`403`/`404`: a tokennek nincs joga), a mai viselkedés marad: a címke kimarad, a `dropped` üzenet jelzi — a küldés nem bukik el emiatt. A kimenet egy sorban mondja, mely címkék jöttek létre (új kulcs a script saját `_MSG` táblájában, `:144`, hu + en, a `"dropped"` mellett: `:180`, `:241`). A létrehozás és a szűrés egy közös segédfüggvényben, a két ág ezt hívja.

**`L23.2-D12` — Assignees és Milestone: szándékosan üres.** (Q6, a Felhasználó szavaival: „legyen unassigned, a feladó nem tudhatja, kihez kell hozzárendelni”) A script nem küld assignee-t és milestone-t, beállítás sincs hozzá; a kijelölés és az ütemezés a karbantartóé. A dokumentáció ezt kimondja, hogy az üres mező ne tűnjön hibának.

**`L23.2-D13` — a Project: a GitHub beépített „Auto-add” munkafolyamata.** (Q7) A keret Project-API-t nem hív, tokent nem bővít; a beállítás a Felhasználó kézi lépése a GitHub felületén (a token a Projectet nem éri el, 2.6) — a `-tasks.md` D szakaszában külön sor. Az `improvements/framework-development.md` leírja a karbantartó egyszeri beállítását: a Project → *Workflows* → *Auto-add to project* → repó `berkiadamalerant/ale-spec`, szűrő `is:issue label:reported`. A felhasználói doksi (`conventions.md`) egy félmondatban: a cél-repó gazdája a bejelentéseket a `reported` címkére szűrve automatikusan felveheti a Projectjébe.

**`L23.2-D14` — a fejlesztői skillek: `reported` → `in-progress`.** Az `asdev-create-spec-from-issue` (`:88-110`) és az `asdev-create-improvement-spec` (`:92-97`) a felvételkor a `--add-label in-progress` mellé `--remove-label reported`-et tesz (ha nincs rajta, nem hiba); a `asdev-create-spec-from-issue` címkelistájába a `reported` nem kerül (a felvett issue már nem „bejelentett”), és a `not planned` zárásnál is lekerül. Az `asdev-merge-and-release` (`:65-70`) változatlan (az `in-progress` lekerül, az issue zárul). Az `asdev-common.md` `:86` („`in-progress` címke és komment”) → „`in-progress` címke (a `reported` le) és komment”. Az `asdev-create-spec-from-issue` `gh label create` sora (`:107`) a `L23.2-D11` rögzített színeivel és leírásaival (`--color … --description …`), hogy a skill által előbb létrehozott címke se legyen más színű.

**`L23.2-D15` — a GitHub-út tesztje.** A `tests/tools/gh` csonk a `label list`, `label create` és `issue create` alparancsokkal bővül (állapot a csonk JSON-fájljában, a hívások a naplóba). Új T0-eset (`alespec-issue/github-labels`, a `t0scripts.py`-ban, a csonk a `PATH` elején, `ALESPEC_ISSUE_GITHUB_TOKEN` nélkül → a `gh`-út): (a) üres címkekészletnél a `send` létrehozza a `reported`, `alespec-issue`, `project:<kód>`, `phase:<…>`, `platform:<…>` címkét a rögzített színnel, és az `issue create` mind az ötöt viszi, `--assignee` és `--milestone` nélkül; (b) ha a csonk a `label create`-et `403`-mal utasítja el, a címke kimarad, a `dropped` sor kiíródik, és a küldés `exit 0`. Az API-ág ugyanazt a közös segédfüggvényt hívja (`L23.2-D11`), ezért külön hálózati csonk nem kell.

**`L23.2-D16` — az ajánlás indoka: melyik ciklus vezette be a hibát.** (Q8 (1)) Az irányítás (`report-bug.md` 3. szakasz, a tábla alatt) két szempontot mond ki: a fázist (ahogy ma) és azt, hogy a hiba **a futó ciklusé-e** — az Érintett ciklus a futó ciklus, vagy a gyanús kódút a futó ciklus tervezett változásai közé esik (ha a `plan.md` / `spec-plan.md` már áll). Ha nem a futó ciklusé (egy korábbi, kiadott ciklus hibája), az ajánlás **elé** szól a tervezés alatt is (külön hibajavító ciklus, `bugfix-for-MM`, PATCH), és az indok ezt mondja. A felhasználó ugyanúgy bármelyiket választhatja. A kérdés (`lang/{hu,en}/report-bug.md` `iranyitas-kerdes`) az Érintett ciklust is megmutatja.

**`L23.2-D17` — quick-flow vagy teljes: ajánlással.** (Q8 (2)) Az elé út kérdése ajánlást ad indokkal: **quick-flow**, ha a javítás a quick-flow feltételeinek felel meg (3–4 lépés, egy komponens, nincs architektúrális döntés — egy mondatban, a `quick-flow.md` „Mikor ezt a flow-t” szakaszára utalva) és a kutató lelete egy körülhatárolt kódutat mutat; **teljes flow**, ha a gyanús kódút több komponenst érint, vagy a javítás viselkedés-változást kér a specben. A kérdés kimondja, hogy a quick-flow menet közben a teljes flow-ra válthat (a quick-flow saját szabálya).

**`L23.2-D18` — a nyitott ciklusok felismerése: `cycle-open.py --list-open`.** (Q8 (3)) Új, mellékhatás nélküli mód a `cycle-open.py`-ban: `--list-open [--json]` — a ciklus-ágak (helyi és távoli-követő, a `cycle-NN` mintával), amelyek **nincsenek beolvasztva** a fő ágba (`conventions.md` `<field:f_main_branch>`; `git for-each-ref --no-merged <fő ág>`), mindegyikhez az ág, a ciklus mappája (az ág fájáról, `git ls-tree`) és a `suspended.md` jelenléte (`git cat-file -e <ág>:specs/<mappa>/suspended.md`); No-VCS projektben üres lista, `exit 0`. A `report-bug.md` 1. szakasza: ha a mostani ág nem ciklus-ág, a skill lefuttatja; **nincs aktív** (nem felfüggesztett) nyitott ciklus → a mai „nincs futó ciklus” út; **egy** van → megnevezi, és az lesz a futó ciklus: tiszta munkafával átvált az ágára (különben megáll: commitold vagy tedd félre), és onnan a szokásos irányítás (ajánlás, a felhasználó dönt; Ág 2-nél a felfüggesztés azon az ágon); **több** (a párhuzamos tervezési ablak) → megkérdezi, melyik a futó — **fázis nélkül** (ág, mappa, felfüggesztett-e; Q10): a `cycle-status.py` csak a munkafát olvassa (`main()`, `:1247-1268`, ág-kapcsoló nincs), ezért a fázist a skill a választás után, az ágra váltva méri, és onnan jön az ajánlás. A felfüggesztett ciklusok listázva, de nem aktívak (egy felfüggesztett ciklus mellé második hiba is bejelenthető, `:51`). Új `ui` kulcsok (hu + en).

**`L23.2-D19` — T0-eset a `--list-open`-re.** `T0/scripts/cycle-open/list-open` (`t0scripts.py`, eldobható tároló, csupasz helyi távolival): egy be nem olvasztott aktív ciklus-ág listázva `suspended: false`-szal; egy `suspended.md`-s ág `true`-val; egy beolvasztott ciklus-ág nem; egy csak távoli ág (a helyi törölve) listázva; No-VCS mappán üres lista, `exit 0`.

**`L23.2-D20` — három kisebb javítás.** (Q8 (4)) (a) Az irányítás táblája (a skillben és a két doksi-oldalon) egy sorral: a ciklus nyitva, a spec még nem indult → a futó ciklusba (mint a tervezés alatt); (b) a duplikált mondat törlése (`report-bug.md:151`, hu + en); (c) a quick-flow sora `bugfix-XX/` (a következő szabad sorszám), nem `bugfix-01/`.

**`L23.2-D21` — saját teszt-oldali kivétel-lista; a `HT1` célfázisa a sor szakaszából.** (Q9; #7) A terv teszt-felében új, nem kötelező alszakasz a `<sec:e2e_infrastructure>` alatt: `#### <sec:plan_http_exceptions_test>` (hu „HTTP-kivételek (teszt)”, en „HTTP exceptions (tests)”, új `sec` kulcs a `status-keys.json` mindkét ágában), ugyanazzal a sor-alakkal (`- <host:port> — <indok>`). A `03b` írja (a teszt-fél része, nem a kód-félé — nem ötödik bővítés); a `03a` listája változatlan, a `03b` ahhoz nem nyúl. A `TC1/a` átemelés szabálya kimondja: ha egy átemelt recept TLS nélküli helyi címet hoz, a cím ebbe a listába kerül, indokkal. A `http_exceptions` (`doc_parsers.py`) a két szakaszt együtt olvassa; a `check_http_everywhere` a pásztázásból mindkét listát kihagyja, és a találatot a **sor szakasza** szerint irányítja: a `<sec:testing_strategy>` és a `<sec:test_specification>` alatti sor → `03b`, minden más → `03` (ma). Régi tervekre nincs hatás (a teszt-lista hiánya üres lista). A `03b` záró kapujának `exit 1` ága (`:733`) a `03b` célfázisú `HT1`-et saját javításnak veszi. **A névütközés:** a `section_body` (`doc_parsers.py:193-216`) részszöveg szerint keres, és a teszt-lista címe tartalmazza a kód-lista címét — ezért a kód-lista olvasása pontos címre szűkül (vagy kizárja a `plan_http_exceptions_test` címét), és a `_without_section` (`analyze-gate-check.py:1532-1539`, `:1554`) a két szakaszt külön veszi ki. **A második fogyasztó:** a `run-tests.py` `http_findings` (`:1195-1220`) a gépi tábla (teszt-fél) `http://` címeit méri — a két listát ugyanígy együtt olvassa, és a javaslata (`rt_d_ht1_fix`, `:1219`) a teszt-listát nevezi meg; a `check_http_everywhere` üzenete (`ag_http_url`, `:1560`, `v3`) a sor szakasza szerinti listát.

**`L23.2-D22` — a `03b` korán méri a HTTPS-t.** (#7) A `quality-check-plan-test.md` egy tétellel bővül (a `quality-check-plan-code.md:48` párja): `HTTPS mindenhol: igen` mellett a teszt-fél minden `http://` címe a `HTTP-kivételek (teszt)` listán áll, indokkal. A `03b` a `--plan-only` kaput a forgatókönyvek, az `E2E infrastruktúra` és a gépi tábla megírása után egyszer lefuttatja (a minőség-ellenőrzés része, státuszváltás nélkül), nem csak a lezáráskor.

**`L23.2-D23` — az `EV5` lépés-ellenőrzés elfogadja a `[local]` címkét.** (#7; kapu-hiba) Az `analyze-gate-check.py` `EV5` lépés-ága (`:2997-3002`) a forgatókönyvet lokálisnak veszi, ha a `scope` `local`, **vagy** (a régi tervekért) a címben áll a `lokális|local` szó. Az `ag_ev5_step` üzenet (hu + en) a `[local]` címkét ajánlja („ha ez szándékosan lokális forgatókönyv, jelöld a fejlécben `[local]`-lal”).

**`L23.2-D24` — a `TI1` csak a teszt-táblák azonosító-oszlopát számolja.** (#7) Csak a `check_test_ids` (TI1) hézag- és laza-alak mérése szűkül a három teszt-szakasz táblasorainak **első cellájára** (`| TC-NN |`), egy saját segédfüggvénnyel; a szövegbeli hivatkozás (más ciklus tesztje, egy lépés leírása) nem számít a hézagba. A `plan_test_ids` **változatlan**: azt a `TI2` (`check_task_test_refs`, `:2438`) és a `TT1` (`_tt1_expected`, `:2503`) is használja, az eredményük nem változhat (a validálás mérése).

**`L23.2-D25` — T0-esetek a kapura.** `T0/scripts/analyze-gate-check/https-test-list`: `HTTPS mindenhol: igen` mellett (a) a teszt-szakasz `http://` címe a teszt-listán → nincs `HT1`; (b) nincs rajta → `HT1` `célfázis: 03b`; (c) egy kód-félbeli `http://` cím a kód-lista nélkül → `HT1` `célfázis: 03` (a mai viselkedés); (d) teszt-lista nélküli régi terv → a mai eredmény; (e) csak teszt-lista áll, kód-lista nincs → a kód-félbeli `http://` cím `HT1` `célfázis: 03` (a névütközés próbája). `…/ev5-local-tag`: `[local]` címkés, a címben a szó nélküli forgatókönyv lokális hívása → nincs `EV5`; címke és szó nélkül → `EV5`. `…/ti1-reference`: egy szövegbeli `TC-12` hivatkozás mellett `TC-01`–`TC-03` táblával → nincs `TI1`; egy valódi táblabeli hézag → `TI1`.

**`L23.2-D26` — a #7 nyitott kérdése: szándékos.** A két tervfél egy `plan.md`; visszaküldéskor a küldő félkész dokumentuma a munkafában marad, és a fogadó fázis-záró commitja viszi (`L23.1-D14`). Változás nincs; a #7 lezáró kommentje ezt mondja.

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| Q1 | Hogyan ne írják felül a tesztek a `history` alapértelmezését: (a) csak az interaktív célmappa írja; (b) a tesztek forrásmásolatból telepítenek; (c) mindkettő? | lezárva (2026-10-14) | (a) | `L23.2-D2`, `L23.2-D3`, `P2`, `E3`, `E4` |
| Q2 | A beragadt teszt-worktree-k (2.3) bekerüljenek-e a körbe? | lezárva (2026-10-14) | igen, `git archive`-szal | `L23.2-D4`, `P3`, `E6` |
| Q4 | A #6-os issue mely részei kerüljenek a körbe: (1) a kivétel-ág fájlonkénti eredettel és a „nem platform-jóváhagyás” kimondásával; (2) a platform elutasításánál nincs újrapróbálás; (3) a PC3 commitja előtt a titok-védelem? | lezárva (2026-10-14) | mind a három | `L23.2-D6`–`L23.2-D9`, `P4`, `E9`–`E12` |
| Q5 | Hogyan legyenek címkék a bejelentett issue-n: `reported` státusz-címke és a hiányzó címkék létrehozása? | lezárva (2026-10-14) | `reported` + létrehozás | `L23.2-D10`, `L23.2-D11`, `L23.2-D14`, `P5`, `P6` |
| Q6 | Kit jelöljön ki a script felelősnek (Assignees)? | lezárva (2026-10-14) | senkit — „a feladó nem tudhatja, kihez kell hozzárendelni”; a Milestone ugyanígy | `L23.2-D12` |
| Q7 | Hogyan kerüljön az issue a GitHub Projectbe? | lezárva (2026-10-14) | a GitHub beépített „Auto-add” munkafolyamata, `label:reported` szűrővel | `L23.2-D13`, `P9` |
| Q8 | Mi kerüljön a körbe a `as-report-bug` irányításából: (1) az ajánlás indoka megnevezi a hibát bevezető ciklust; (2) quick-flow / teljes ajánlással; (3) a nyitott ciklus felismerése a többi ciklus-ágon; (4) a kisebb hibák? | lezárva (2026-10-14) | mind a négy; a menet marad (van futó ciklus → ajánlás, a felhasználó dönt; a fázis az ajánlást és a következményt határozza meg) | `L23.2-D16`–`L23.2-D20`, `P7` |
| Q9 | Kié legyen a teszt-oldali `http://` címek (helyi mockok) kivétele: saját teszt-lista, ötödik bővítés a kód-terv listájára, vagy marad + korai jelzés? | lezárva (2026-10-14) | saját teszt-lista (a jelentés javaslata) | `L23.2-D21`, `P8` |
| Q10 | (validálás #11) Több nyitott ciklus-ágnál honnan látsszon a fázisuk a kérdésben: fázis nélküli lista, a `--list-open` adja, vagy ideiglenes worktree? | lezárva (2026-10-14) | fázis nélküli lista; a fázist a skill a választás után, az ágra váltva méri | `L23.2-D18`, `P7` |
| Q11 | (validálás #21) A záró teszt: token nélkül (T0 + T1 + T1′, a `can-merge` `--auto` feltételének feloldásával), vagy szűk T2 is? | lezárva (2026-10-14) | token nélkül, ebben a körben kifejezetten jóváhagyva | `L23.2-D5`, 6.1, `P10` |
| Q3 | Honnan induljon az ág: előbb a `list23.1` beolvasztása, vagy a `list23.1` ágáról? | lezárva (2026-10-14) | előbb a beolvasztás (`0866d31`), az ág a frissített `main`-ről | fejléc, 2. szakasz |

## 5. Végrehajtási csomagok

| csomag | mit | döntés | fájlok |
|---|---|---|---|
| `P1` | a projekt sora és az abszolút mappák a helper terv- és eltávolítás-kimenetében; a `T1-094` állításai | `L23.2-D1` | `prompts/scripts/install-helper.py`, `tests/bats/install.bats`, `tests/pester/install.Tests.ps1` |
| `P2` | a `history` csak interaktív célmappánál; `T1-096` bats + Pester | `L23.2-D2`, `L23.2-D3` | `install.sh`, `install.ps1`, `tests/bats/install.bats`, `tests/pester/install.Tests.ps1` |
| `P3` | a `golden_diff` `git archive`-ból | `L23.2-D4` | `tests/lib/t0.py` |
| `P4` | a #6: a kivétel-ág, a platform elutasítása, a PC3 titok-védelme (hu + en); a T0-eset | `L23.2-D6`–`L23.2-D9` | `prompts/shared-{hu,en}/write-boundary.md`, `prompts/shared-{hu,en}/phase-commit.md`, `prompts/shared-{hu,en}/commit-no-ask.md`, `prompts/lang/status-keys.json`, `prompts/lang/{hu,en}/env-readme.md`, `prompts/scripts/secrets-check.py` (csak a fejléc), `prompts/skills-{hu,en}/00-project-setup.md`, `tests/lib/t0scripts.py`, `tests/golden/manifest.txt` |
| `P5` | a bejelentett issue mezői: `reported`, a hiányzó címkék létrehozása; a `gh`-csonk és a T0-eset | `L23.2-D10`–`L23.2-D12`, `L23.2-D15` | `prompts/scripts/alespec-issue.py` (a `_MSG` hu + en ága), `tests/tools/gh`, `tests/lib/t0scripts.py`, `tests/golden/manifest.txt` |
| `P6` | a fejlesztői skillek: `reported` → `in-progress` | `L23.2-D14` | `improvements/improvement-prompts/skills/asdev-create-spec-from-issue/SKILL.md`, `…/asdev-create-improvement-spec/SKILL.md`, `improvements/improvement-prompts/asdev-common.md` |
| `P7` | a hibabejelentés irányítása: az ajánlás két szempontja, a quick-flow / teljes ajánlás, a `cycle-open.py --list-open` és a T0-eset, a kisebb hibák (hu + en) | `L23.2-D16`–`L23.2-D20` | `prompts/skills-{hu,en}/report-bug.md`, `prompts/lang/{hu,en}/report-bug.md`, `prompts/scripts/cycle-open.py`, `prompts/lang/status-keys.json` (az `ui` kulcsok), `tests/lib/t0scripts.py`, `tests/golden/manifest.txt` |
| `P8` | a #7: a teszt-oldali `HTTP-kivételek` lista és a `HT1` irányítása, a `03b` korai mérése, az `EV5` `[local]`-ja, a `TI1` szűkítése, a T0-esetek (hu + en) | `L23.2-D21`–`L23.2-D25` | `prompts/scripts/analyze-gate-check.py`, `prompts/scripts/doc_parsers.py`, `prompts/scripts/run-tests.py`, `prompts/skills-{hu,en}/03b-write-test-plan.md`, `prompts/shared-{hu,en}/quality-check-plan-test.md`, `prompts/lang/status-keys.json`, `tests/lib/t0scripts.py`, `tests/golden/manifest.txt` |
| `P9` | a dokumentáció (9. szakasz, hu + en), az „Auto-add” beállításának leírása (a `framework-development.md`-ben) és a meta-prompt összefoglalója | 9., `L23.2-D13` | lásd 9.; `tests/golden/manifest.txt` |
| `P10` | a záró teszt (token nélkül) és a Napló | `L23.2-D5`, `L23.2-D26` (a #7 lezáró kommentje a beolvasztáskor) | — |

## 6. Elfogadási próbák

- **E1** (`P1`) — a `/home/adam/repositories/Alerant/alespec-demo` scratchpad-másolatán `install-helper.py antigravity <forrás> <másolat> hu hu --plan`: a kimenet első sora `  Projekt: <a másolat abszolút útja>`, a törlendő mappák `    - <abszolút út>/.agents/agents` alakúak, `PLAN legacy=1`; ugyanez **relatív** célmappával (`cd <szülő> && … ./<másolat>`) is abszolút utat ír; a `T1-094` (az új, abszolút állításokkal) zöld a bats-ban és a Pesterben.
- **E2** (`P1`) — ugyanott `--uninstall` (`PLAN missing=0 legacy=1`): a projekt sora és az abszolút mappák; egy üres mappán a „Nincs mit eltávolítani” előtti sor a projekt útját nevezi meg; egy nyilvántartott (rendes) telepítés `--uninstall` kimenete is a projekt sorával kezdődik.
- **E3** (`P2`) — scratchpad-forrásmásolaton: `install.sh --platform claude --path <p> …` után a forrás `history`-ja nem jön létre; egy előre beírt `history` `sha256`-a előtte és utána azonos; az interaktív út (`printf … | install.sh`) után a `history` a megadott mappát tartalmazza.
- **E4** (`P2`) — `T1-096` (a), (b) zöld a bats-ban és a Pesterben; `T1-050`, `T1-053` zöld; a `T0/completeness` az új esetet fedettnek látja.
- **E5** (`P2`, `P3`) — a repó `history` fájljának `sha256`-a és a `git worktree list` kimenete egy `python3 tests/run-framework-test.py --type smoke --level 0 --level 1 --level 1p` futás előtt és után azonos.
- **E6** (`P3`) — a `golden_diff` közvetlen hívása (egy `ctx` csonkkal: ideiglenes `workdir`, naplógyűjtő; `Combo("claude","hu","hu")`, `base="main"`, egy változott fájllal): a napló a diffet tartalmazza, a „nem jött létre” sor nem; `git worktree list` változatlan; ismeretlen refre (`base="nincs-ilyen"`) a „nem jött létre” sor, kivétel nélkül.
- **E9** (`P4`, `L23.2-D6`) — claude-telepítés hu és en (scratchpad, `--force --sdd-mode isolated`): a `03a` `SKILL.md`-jében (a kivétel-ág soron belül épül be; mérve: a `phase-commit`, a `write-boundary` és a `commit-no-ask` nem igény szerinti blokk) és a telepített `as-project-setup` `SKILL.md`-jében a kivétel-ág az eredet három kategóriáját és a „csak a keret titok-védelmét engedi át” mondatot hordozza; a `secrets-check.py` `exit 1` kimenete (a 2.5 scratch-próbája) az eredetet kéri; a telepített `.alespec-env/README.md` kimondja, hogy a lista nem platform-jóváhagyás.
- **E10** (`P4`, `L23.2-D7`) — ugyanott: a PC2 mondata (nincs újrapróbálás, nincs kerülő út, a pontos parancs a felhasználónak) a commitoló skillekben (`grep -l` a 20 skill `SKILL.md`-jén) és a telepített `as-quick-flow`-ban; a quick-flow ≤ 445 sor mindkét nyelven.
- **E11** (`P4`, `L23.2-D8`) — ugyanott: a PC3 a 10 munkafa-ellenőrző skillben a kulcsnak látszó fájl külön megnevezését és a `git add` → `secrets-check.py` → commit menetét írja elő; a PC3 egy bekezdés marad (`commit-no-ask.md` horgonyonként egy bekezdés).
- **E12** (`P4`, `L23.2-D9`) — a T0-eset zöld: stage-elt kulcs → `exit 1` a teendővel (az eredet kérdésével), a listán → `exit 0`; `T0/completeness` zöld.
- **E13** (`P5`) — a T0-eset `alespec-issue/github-labels` (a) és (b) zöld; a `REQUIRED_SCRIPT_CASES` változatlan (az eset a `CASES`-ben fut), a `T0/completeness` zöld.
- **E14** (`P5`) — `send --dry-run` a `gh`-célon: a kiírt parancs a `--label reported`-et is tartalmazza, `--assignee` és `--milestone` nincs benne.
- **E15** (`P6`) — `grep -n "remove-label reported"` a két felvevő skillben talál; az `asdev-merge-and-release` változatlan; az `improvements/install.sh` után a `.claude/skills/` linkjei a módosított fájlra mutatnak.
- **E16** (`P7`) — `cycle-open.py --list-open` a T0-esetben (`L23.2-D19`) zöld; a 2.7 próbája (`after-02` klón, a `main`-en) a `feature/cycle-01-slugify`-t `suspended: false`-szal listázza.
- **E17** (`P7`) — claude-telepítés hu és en: a `as-report-bug` `SKILL.md`-je az 1. szakaszban a `--list-open` hívását és a három ágat (nincs / egy / több aktív), a 3. szakaszban a két szempontot és a quick-flow / teljes ajánlást hordozza; a kérdés-blokk az Érintett ciklust mutatja; a duplikált mondat egyszer áll; a quick-flow sora `bugfix-XX/`; a tábla a ki nem indult ciklus sorával.
- **E18** (`P8`) — a T0-esetek (`L23.2-D25`) zöldek; a `T0/states/*` minden kiinduló állapota a mai kapukon zöld marad (a régi tervekben nincs teszt-lista, a `TI1` és az `EV5` szűkül, nem bővül); a `TI2` és a `TT1` eredménye a kiinduló állapotokon változatlan.
- **E19** (`P8`) — claude-telepítés hu és en: a `03b` `SKILL.md`-je a `HTTP-kivételek (teszt)` alszakaszt, a `TC1/a` mondatát és a korai kapufutást hordozza; a telepített `quality-check-plan-test` blokk a HTTPS-tételt; a `03b` záró kapujának `exit 1` ága a `03b` célfázisú `HT1`-et saját javításnak mondja.
- **E7** — a kötelező ellenőrzések zöldek (`lang-parity-check.py` + `--strict`, `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check`); a referencia-jegyzék a `P1`–`P3` után nem változik (a helper csak a konzolkimenetet, a telepítők csak a forrás `history`-ját érintik); a `P4` után szándékosan változik (a beemelő skillek, az `alespec-blocks/`, a `secrets-check.py`, a `lang-keys.json` / `status-keys.json`, a `.alespec-env/README.md` — az `accept.md` a Naplóba); a `P5`, a `P7` és a `P8` után is (a módosított scriptek, a nyelvi tábla, az `as-report-bug` és a `03b` települ); a `P9` után is: a projekt-nyelv dokumentációja `.alespec-docs/`-ként települ, ezért a `P9` commitja is tartalmazza a `--type smoke --level 0 --accept`-et — kombinációnként pontosan a projekt-nyelv megváltozott oldalai (a `list23.1` P8-javításának tanulsága).
- **E8** (`P9`) — a söprés: `grep -n "history" docs/{hu,en}/installation.md ale-spec-directory-structure.md` minden találata az interaktív megkötést mondja; a `docs/{hu,en}/upgrade.md` régi-telepítés sora a projekt sorára utal; a `docs/{hu,en}/conventions.md` issue-tartalom bekezdése a `reported`-et, a címkék létrehozását, az üres Assignees / Milestone okát és az „Auto-add” lehetőségét mondja, a „kimarad, egy sorban jelezve” csak a jog hiányára szól; a `quality-gates.md` és a `cycle-artifacts.md` a két `HTTP-kivételek` listát és a `HT1` szakasz szerinti célfázisát mondja; a `full-flow.md#bugfix-route` és az `alespec-sdlc.md` irányítási táblája a ki nem indult ciklus sorát, a két szempontot és a nyitott ciklus felismerését hordozza; `grep -rn "szándékosan követett tesztkulcs" docs/` minden találata mellett ott az eredet kérdése vagy a „nem platform-jóváhagyás” mondat.

### 6.1 Tesztelés

A `P1` a telepítő segédjét változtatja — a futtató ezért a **teljes mátrixot** számolja (1147 eset, ~38 perc, T2/T3-mal) („a telepítő magja”). A helper változása csak a konzolkimenetet érinti (a kiírt fájlokat nem): a T0 (a 144 telepítés referencia-jegyzéke, változatlan) és a T1/T1′ (a régi telepítés esetei: `T1-085`, `T1-087`, `T1-094`, `T1-095`) bizonyítja. A `P2` a két telepítőt és a T1-készletet változtatja — a T1/T1′ (`T1-050`, `T1-053`, az új `T1-096`) méri, a `T1p/equal` a két telepítő bájtra azonos fáját. A `P3` a T0 réteget változtatja — a tesztkészlet változásánál az érintett réteg teljes futása (T0), és az `E5`, `E6`. A `P4` (#6) közös blokkok szövegét változtatja (a PC2 20, a PC3 10, a kivétel-ág a `write-boundary` 4 és a `phase-commit` 7 skillbe épül be) és a `status-keys.json` egy szövegét: a futtató ettől is a teljes mátrixot számolja. A gépi részt (a stage-elt kulcs megállása) a T0 script-esete méri (`E12`), a telepített szöveget az `E9`–`E11` `grep`-mérése és a referencia-jegyzék. A `P5` egy script gépies ágát változtatja: a T0 új esete méri a `gh`-csonkon (`E13`), hálózat és token nélkül; a `P6` a fejlesztői skilleket (`improvements/`, nem települ) — a futtató a „mindig” sorba sorolja, a hatását az `E15` `grep`-je. A `P8` a kapu scriptjét és a `03b`-t változtatja: a gépi részt a T0 új esetei mérik (`E18`), a `T0/states/*` a régi tervek változatlan zöldjét; a kiinduló állapotokat nem kell frissíteni (az új alszakasz nem kötelező, a `TI1` és az `EV5` csak szűkül). A `P7` egy skillt (`as-report-bug`) és egy scriptet (`cycle-open.py`) változtat: a script új módját a T0 esete méri (`E16`), a skill szövegét az `E17` `grep`-je; a skill valódi irányítását a T3 `report-bug` két esete mérné (`tests/lib/t3cases.py:208-221`) — LLM-hívás, ezért csak kérésre. A szabály valódi hatását (egy ágens a letiltott commitnál valóban megáll és parancsot ad; a PC3 valóban lefuttatja a titok-védelmet) csak T3 mérné — a platform-elutasítás egy fejetlen, legengedékenyebb módú futásban (6.6) nem is idézhető elő —, ezért T2/T3 nem fut; a kockázatot a `grep`-mérések és a T0 fedik.

**A záró teszt ezért token nélküli** (`L23.2-D5`): `python3 tests/run-framework-test.py --type full --level 0 --level 1 --level 1p --plan improvements/improvement-cycles/improve-list23.2.md` (T0 + T1 + T1′, ~6–7 perc, LLM-hívás nélkül). Ez `dev` futás; a `can-merge` zöld `--auto` futást kér — ezt a feltételt a beolvasztáskor a Felhasználó oldja fel, a Naplóban rögzítve. Kiinduló állapotot nem kell frissíteni (a kör egy keret-fájl szerkezetét sem változtatja). Felmentett `skip` nincs.

```framework-test
type: auto
paths:
  - prompts/scripts/install-helper.py
  - install.sh
  - install.ps1
  - tests/bats/install.bats
  - tests/pester/install.Tests.ps1
  - tests/lib/t0.py
  - tests/lib/t0scripts.py
  - tests/golden/manifest.txt
  - prompts/shared-hu/write-boundary.md
  - prompts/shared-en/write-boundary.md
  - prompts/shared-hu/phase-commit.md
  - prompts/shared-en/phase-commit.md
  - prompts/shared-hu/commit-no-ask.md
  - prompts/shared-en/commit-no-ask.md
  - prompts/lang/status-keys.json
  - prompts/lang/hu/env-readme.md
  - prompts/lang/en/env-readme.md
  - prompts/scripts/secrets-check.py
  - prompts/skills-hu/00-project-setup.md
  - prompts/skills-en/00-project-setup.md
  - prompts/scripts/alespec-issue.py
  - prompts/scripts/cycle-open.py
  - prompts/scripts/analyze-gate-check.py
  - prompts/scripts/doc_parsers.py
  - prompts/scripts/run-tests.py
  - prompts/skills-hu/03b-write-test-plan.md
  - prompts/skills-en/03b-write-test-plan.md
  - prompts/shared-hu/quality-check-plan-test.md
  - prompts/shared-en/quality-check-plan-test.md
  - prompts/skills-hu/report-bug.md
  - prompts/skills-en/report-bug.md
  - prompts/lang/hu/report-bug.md
  - prompts/lang/en/report-bug.md
  - tests/tools/gh
  - improvements/improvement-prompts/skills/asdev-create-spec-from-issue/SKILL.md
  - improvements/improvement-prompts/skills/asdev-create-improvement-spec/SKILL.md
  - improvements/improvement-prompts/asdev-common.md
  - docs/hu/installation.md
  - docs/en/installation.md
  - docs/hu/upgrade.md
  - docs/en/upgrade.md
  - docs/hu/quality-gates.md
  - docs/en/quality-gates.md
  - docs/hu/troubleshooting.md
  - docs/en/troubleshooting.md
  - docs/hu/conventions.md
  - docs/en/conventions.md
  - docs/hu/full-flow.md
  - docs/en/full-flow.md
  - docs/hu/alespec-sdlc.md
  - docs/en/alespec-sdlc.md
  - docs/hu/skills-and-agents.md
  - docs/en/skills-and-agents.md
  - docs/hu/cycle-artifacts.md
  - docs/en/cycle-artifacts.md
  - ale-spec-directory-structure.md
  - improvements/framework-development.md
  - improvements/meta-improve-prompts.md
extra: []
skip_exemptions: []
refresh_states: []
```

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list23.2.md` kimenete (2026-10-14, az ötödik téma és a validálás után):

```
a futtató számolta hatókör: teljes mátrix (T0–T3 minden skillre, minden platformon, a négy nyelvpáron)
a terv hatóköre: T0; T1; T1′
a terv szűkebb a számoltnál → a bővebb fut
esetek: 1147; becsült idő: 38.0 perc
okok: prompts/scripts/install-helper.py: a telepítő magja → teljes mátrix;
      tests/tools/gh: a futtató magja → teljes mátrix;
      —: 26 skill érintett (≥ 33% a 26-ból) → teljes mátrix;
      install.sh, install.ps1: a telepítő → T2 minden skillre és subagentre;
      prompts/shared-*/commit-no-ask.md, phase-commit.md, write-boundary.md, quality-check-plan-test.md,
      prompts/lang/status-keys.json, prompts/scripts/{analyze-gate-check,doc_parsers,cycle-open,secrets-check,alespec-issue}.py:
        a beemelő / hívó skillek és subagentek;
      tests/…: T0/T1 (a „mindig” sor); a docs/…, ale-spec-directory-structure.md, improvements/…: a „mindig” sor
```

A futtató a `docs/` oldalait „nem települ”-nek írja, pedig a projekt-nyelv fája `.alespec-docs/`-ként települ (`install_alespec_docs`) — a hatókört ez nem szűkíti (a T0 mindig fut, és a referencia-jegyzéken méri), csak a kiírt ok pontatlan; ebben a körben nem javítjuk.

## 7. Napló

- 2026-10-14 — **Felvétel.** A Felhasználó telepítési hibajelentéséből (a fejléc idézete). Mérve (2.1): a felismerés helyes volt, a telepítő egy másik projektre (`repositories/Alerant/alespec-demo`) futott; a kimenet nem nevezi meg a projektet, és az Enter-alapértelmezést a tesztek felülírják (2.2). Q3 alapján előbb a `list23.1` beolvasztása (`0866d31`, `481b282`, push), az ág a frissített `main`-ről. Q1 → `L23.2-D2`, Q2 → `L23.2-D4`. A Felhasználónak ajánlva, a körön kívül: a 7 beragadt bejegyzés `git worktree prune`-nal eltakarítható; a telepítéshez most az 1. lépésben a célmappát beírni (nem Enterrel elfogadni).

- 2026-10-14 — **Bővítés a #6-os issue-val** (a Felhasználó kérésére). A jelentés (`improve-list23 @ 6566622`) a mai `main`-nel összevetve: mind a három hiány nyitott (2.5); saját mérésből egy negyedik: a PC3 commitja a titok-védelem nélkül megy (scratch-próba: követetlen kulcs `exit 0`, stage-elt `exit 1`). Q4 → mind a három rész (`L23.2-D6`–`L23.2-D9`). A fejlécbe a `Forrás:` sor; a csomagok `P4` (új, a #6) → `P5` (dokumentáció) → `P6` (záró teszt).

- 2026-10-14 — **Harmadik téma: a bejelentett issue mezői** (a Felhasználó kérésére). Mérve (2.6): a keret címkéi a repóban nem léteznek, ezért a script mindet eldobta — az #1–#6 egyike sem kapott címkét; assignee-t és milestone-t nem küld; a Project a mostani tokennel nem érhető el. Q5 → `reported` + a hiányzók létrehozása (`L23.2-D10`, `L23.2-D11`, `L23.2-D14`); Q6 → az Assignees (és a Milestone) szándékosan üres (`L23.2-D12`); Q7 → a GitHub „Auto-add” (`L23.2-D13`); a teszt: `L23.2-D15`. A csomagok: `P5` (script), `P6` (fejlesztői skillek), `P7` (dokumentáció), `P8` (záró teszt).

- 2026-10-14 — **Negyedik téma: a hibabejelentés irányítása** (a Felhasználó kérésére: „meglévő ciklusba vagy elé”). Mérve (2.7): a script-oldal rendben (négy út a kiinduló állapotokon); a hiányok: az ajánlás csak a fázist nézi, a quick-flow / teljes kérdésnek nincs ajánlása, a nyitott ciklus csak a mostani ágból látszik (a fő ágon `cycle-open.py` `warnings: []`), és három kisebb hiba. A Felhasználó pontosítása: a menet jó — nincs nyitott ciklus → egyértelmű; van → a skill megkérdezi, a futóba vagy elé, és a fázis az ajánlást határozza meg. Q8 → mind a négy javítás, a menet változatlan (`L23.2-D16`–`L23.2-D20`). A csomagok: `P7` (report-bug), `P8` (dokumentáció), `P9` (záró teszt).

- 2026-10-14 — **Ötödik téma: a #7-es issue** (a Felhasználó kérésére). A jelentés (`improve-list23 @ 6566622`) a mai `main`-nel összevetve (2.8): a `HT1` fix `03` célfázisa és az egyetlen (kód-oldali) kivétel-lista áll — a `list23.1` óta a `03b` formálisan visszaküld a `03a`-nak, de az ugyanúgy újranyílik; a korai mérés hiányzik; az `EV5` lépés-ellenőrzés valódi kapu-hiba (a `[local]` címkét a parser kiveszi a címből — reprodukálva); a `TI1` a szövegbeli hivatkozást is számolja; a nyitott kérdés a `list23.1` óta szándékos viselkedés. Q9 → saját teszt-lista (`L23.2-D21`); a többi a mérésből (`L23.2-D22`–`L23.2-D26`). A fejléc `Forrás:` sora a #7-tel bővült. A csomagok: `P8` (#7), `P9` (dokumentáció), `P10` (záró teszt).

- 2026-10-14 — **Validálás, 1. kör** (`improve-list23.2-validation.md`): 22 lelet — 20 javítható, mind átvezetve (köztük: a `T1-094` relatív állításai a `P1`-be; a `section_body` névütközése és a `run-tests.py` mint második `HT1`-fogyasztó a `L23.2-D21`-be; a `TI1` szűkítése csak a `check_test_ids`-ben; a `00-project-setup` mint harmadik kivétel-író; a `_MSG` tábla; a Dokumentáció 3–5. témás grep-mérése és új sorai); 2 döntés → Q10 (fázis nélküli lista), Q11 (token nélküli zárás, kifejezett jóváhagyással).
- 2026-10-14 — **Validálás lezárva.** A második validálási kört a Felhasználó nem kérte („nem kell még egy validate. Mehet a fejlesztés”) — az elindított kört leállítottuk, leletet nem írt. Nyitott kérdés nincs (Q1–Q11 lezárva) → `Végrehajtásra kész`.
- 2026-10-14 — **P1 kész.** A helper (`install-helper.py`) a terv- és az eltávolítás-kimenet elején `  Projekt: <abszolút út>` sort ír (`print_project`); a régi telepítés törlendő és közös mappái abszolút úttal; a „nincs telepítés” sor a projekt útját nevezi meg. Az abszolút út `os.path.abspath` (nem `Path.resolve()`, ahogy a `L23.2-D1` írja): a shell `cd … && pwd` alakját követi, a szimbolikus linket nem oldja fel, így a sor a felhasználó által megadott mappát mutatja, és a T1-állítások (`${PROJ}`) szimbolikus linkes ideiglenes mappán sem csúsznak el. A `T1-094` állításai abszolútra váltak (bats + Pester). Próbák: E1 (az `alespec-demo` másolatán `Projekt:` sor, abszolút mappák, `PLAN legacy=1`, relatív célmappával is abszolút), E2 (`--uninstall --plan` régi és rendes telepítésen a projekt sorával; üres mappán „… a `<út>` projektben”) zöld; `--type smoke --level 0 --level 1 --level 1p` → `20261014T092652Z-dev`, 544 pass, 0 fail (a referencia-jegyzék változatlan, `T1-094`, `T1p/equal` zöld).
- 2026-10-14 — **P2 kész.** Az `install.sh` (`PATH_ASKED`) és az `install.ps1` (`$script:PATH_ASKED`) a `history`-t csak akkor írja, ha a célmappát az 1. lépés kérdezte; új `T1-096` (bats + Pester): `--path` mellett a `history` nem jön létre, egy meglévő bájtra azonos marad. Próbák: E3 (scratchpad-forrásmásolaton: `--path` után nincs `history`, az előre beírt `sha256`-a azonos, az interaktív út után a megadott mappa áll benne) zöld; E4: `--type smoke --level 0 --level 1 --level 1p` → `20261014T093515Z-dev`, 546 pass, 0 fail (`T1-050`, `T1-053`, `T1-096` bats, bash 3.2 és Pester alatt, `T1p/equal`, `T0/completeness` zöld; a referencia-jegyzék változatlan).

## 8. Végrehajtási utasítás

1. A `can-implement` kapu után a csomagok sorrendje: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8` → `P9` → `P10`; csomagonként egy commit (`feat|fix|docs: improve-list23.2 Pk — …`), a `-tasks.md` pipájával és egy Napló-sorral (a próbák eredményével).
2. Minden commit előtt a kötelező ellenőrzések (`framework-development.md` 1.), a `P4` után a quick-flow mérete is; a `P1`–`P4` után a csomag rétegei (`--type smoke --level 0`, `--level 1 --level 1p`); a `P4`, a `P5`, a `P7`, a `P8` és a `P9` commitja a referencia-jegyzék elfogadásával (`E7`); a `P6` után `improvements/install.sh` (a fejlesztői skillek linkje).
3. A `P4` a promptok változását mindig a `-hu` és az `-en` páron együtt vezeti át (a `status-keys.json` mindkét nyelvi ágát is); a `P9` a 9. szakasz minden sorát mindkét nyelven, ugyanabban a commitban vezeti át, a referencia-jegyzék elfogadásával együtt (`E7`); a meta-prompt „A promptok aktuális állapota” szakasza a kör összefoglalójával bővül.
4. **Megállás:** ha a `P4` után a telepített `as-quick-flow` 445 sor fölé nő; ha a `T1p/equal` a `P2` után eltérést mutat (a két telepítő nem ugyanazt teszi), vagy ha a `golden_diff` `git archive`-os útja egy kombinációban más fájlkészletet ad, mint a worktree-s (az `export-ignore` vagy a `VERSION` miatt) — a Felhasználó dönt.
5. `P10`: a záró teszt (6.1); piros futással a kör nem zárható; a futás azonosítója és a hatókör a Naplóba; utána `Végrehajtás kész`.

## 9. Dokumentáció

Mérve (2026-10-14, `grep -n -i "history\|régi telepítés\|old install\|nyilvántartás nélkül"`, a #6-hoz `grep -rn -i "secret-exceptions\|szándékosan követett\|PC2\|PC3\|saját munkája\|letilt"`, a 3–5. témához (a validálás után) `grep -rn -i "reported\|címk\|label\|cycle-open\|HTTP-kivétel\|HTTP exception\|HT1\|EV5\|TI1\|\[local\]\|secrets-check\|alespec-issue.py"` a `docs/hu`, `docs/en`, `README.md`, `README-HU.md`, `ale-spec-directory-structure.md`, `improvements/framework-development.md`, `improvements/meta-improve-prompts.md` fölött):

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/installation.md`, `docs/en/installation.md` | „Telepítés lépései”, `:32` (a legutóbbi célmappa) | a `history`-t csak az interaktívan megadott célmappa írja; `--path`-szel (scriptek, CI) nem | `L23.2-D2` |
| `docs/hu/installation.md`, `docs/en/installation.md` | „Újratelepítés: …”, `:98` (a régi telepítés teendője) | a kimenet a projekt teljes útjával kezdődik, a törlendő mappákat teljes úttal sorolja — ellenőrizd, hogy a jó projektre mutat | `L23.2-D1` |
| `docs/hu/upgrade.md`, `docs/en/upgrade.md` | a hibaüzenetek táblája, `:31` („Régi telepítés (nincs fájllista) …”) | egy félmondat: a fölötte álló `Projekt:` sor mutatja, melyik mappát nézte a telepítő — ha nem azt vártad, az 1. lépésben add meg a célmappát | `L23.2-D1`, `L23.2-D2` |
| `docs/hu/quality-gates.md`, `docs/en/quality-gates.md` | a validálási írási határ, `:140-142` (a kivétel-lista) | egy félmondat: a lista csak a keret titok-védelmét engedi át, a sor indoka a felhasználó szava az eredettel | `L23.2-D6` |
| `docs/hu/troubleshooting.md`, `docs/en/troubleshooting.md` | „A commit megáll a titok-védelmen”, `:17` | a privát kulcs útja: az ágens kulcsonként az eredetet kérdezi; közös környezet / külső szolgáltatás kulcsánál a követésből való kivételt ajánlja; a lista nem platform-jóváhagyás | `L23.2-D6` |
| `docs/hu/troubleshooting.md`, `docs/en/troubleshooting.md` | a tünet-tábla, új sor | „A platform letiltja a commitot” — ok: a platform engedély-rendszere (például privát kulcs a commitban); teendő: az ágens nem próbálja újra, a pontos parancsot adja, te döntöd el, futtatod-e (vagy kiveszed a fájlt a követésből) | `L23.2-D7` |
| `docs/hu/troubleshooting.md`, `docs/en/troubleshooting.md` | a szójegyzék `PC1`–`PC3` sora, `:80` | nem változik — a sor a szabályok nevét adja, a tartalmuk a `conventions.md`-ben; mérve | — |
| `docs/hu/conventions.md`, `docs/en/conventions.md` | a fázis-záró commit bekezdése, `:100` | a PC2 mondata (a platform elutasításánál nincs újrapróbálás); a PC3: a mappán kívüli változás commitja előtt a titok-védelem, a kulcsnak látszó fájl külön megnevezve | `L23.2-D7`, `L23.2-D8` |
| `docs/hu/conventions.md`, `docs/en/conventions.md` | „Az issue tartalma”, `:262` | a címkék: `reported` is; a hiányzó címkét a script létrehozza (`Issues: Read and write` joggal), jog nélkül kimarad, egy sorban jelezve; Assignees és Milestone szándékosan üres (a karbantartó dönt); a cél-repó gazdája a `reported` címkére szűrő „Auto-add” munkafolyamattal a Projectjébe veheti | `L23.2-D10`–`L23.2-D13` |
| `docs/hu/conventions.md`, `docs/en/conventions.md` | a beállítás-tábla, `:260` (a token) | nem változik — az `Issues: Read and write` jog a címke létrehozását is fedi; mérve | — |
| `improvements/framework-development.md` | 1. („A körök egyik forrása …”, `:18`) és az 5. tábla `:107`, `:110` | az issue életútja címkékkel: `reported` → `in-progress` → zárva; a karbantartó egyszeri „Auto-add to project” beállítása (Project → Workflows, `is:issue label:reported`) | `L23.2-D13`, `L23.2-D14` |
| `improvements/meta-improve-prompts.md` | „Az issue életútja” bekezdés (`:507`) | a `reported` címke és a csere a felvételkor | `L23.2-D14` |
| `prompts/lang/{hu,en}/00-project-setup.md` | `:228` („a címben a projekt-kód, címkékkel”) | nem változik — a címkék felsorolása a doksiban áll, a mondat igaz marad; mérve | — |
| `docs/hu/full-flow.md`, `docs/en/full-flow.md` | `#bugfix-route` (`:168-…`), a tábla és a bekezdés | a tábla: a ki nem indult ciklus sora; a két szempont (fázis, és hogy a hiba a futó ciklusé-e — ha nem, elé); a quick-flow / teljes ajánlás szempontja; ha a fő ágon állsz, a skill a többi ágon nyitott ciklust is megtalálja | `L23.2-D16`–`L23.2-D18`, `L23.2-D20` |
| `docs/hu/alespec-sdlc.md`, `docs/en/alespec-sdlc.md` | „A belépő: `/as-report-bug`” — „Irányít” és a tábla (hu `:181-184`, en `:187-190`) | ugyanaz a két szempont és a tábla sora; a nyitott ciklus felismerése | `L23.2-D16`, `L23.2-D18`, `L23.2-D20` |
| `docs/hu/skills-and-agents.md`, `docs/en/skills-and-agents.md` | az `as-report-bug` sora (`:28`) | „a futó ciklus fázisa szerint ajánl” → „a fázis és az alapján ajánl, hogy a hiba a futó ciklusé-e; a fő ágon a többi ágon nyitott ciklust is megtalálja” (mérve: a sor az irányítást leírja) | `L23.2-D16`, `L23.2-D18` |
| `docs/hu/conventions.md`, `docs/en/conventions.md` | „Számozás és ágnyitás scripttel” (`:42`) | a `--list-open`: a be nem olvasztott ciklus-ágak és a felfüggesztésük, mellékhatás nélkül | `L23.2-D18` |
| `ale-spec-directory-structure.md` | a scriptek táblája, `:179` (`cycle-open.py`) | a `--list-open` mód és a hívója (`as-report-bug`) | `L23.2-D18` |
| `docs/hu/quality-gates.md`, `docs/en/quality-gates.md` | a szempontlista HTTPS-pontja (hu `:101`, en `:100`) és a kapu `http://`-mérése (hu `:218`, en `:217`) | két kivétel-lista: a kód-terv `HTTP-kivételek`-je és a teszt-fél `HTTP-kivételek (teszt)`-je; a találat célfázisa a sor szakaszából (teszt-szakasz → `03b`); a `03b` a kaput a forgatókönyvek után is futtatja | `L23.2-D21`, `L23.2-D22` |
| `docs/hu/cycle-artifacts.md`, `docs/en/cycle-artifacts.md` | „A `TLS-kapcsolatok` tábla és a `HTTP-kivételek` lista” (`:129`) | a teszt-fél saját listája: hol áll, ki írja (`03b`), mikor kell (átemelt recept TLS nélküli helyi címe) | `L23.2-D21` |
| `docs/hu/full-flow.md`, `docs/en/full-flow.md` | „A tanúsítvány a helyi tesztekben” (hu `:134`, en `:133`) | egy félmondat: ha egy helyi mock mégis TLS nélkül fut, a teszt-terv saját kivétel-listájára kerül, indokkal | `L23.2-D21` |
| `docs/hu/troubleshooting.md`, `docs/en/troubleshooting.md` | a szójegyzék `HT1`–`HT3` sora (`:59`) | nem változik — a sor a szabályok csoportját nevezi; mérve | — |
| `docs/hu/conventions.md`, `docs/en/conventions.md` | „A kivétel komponensenként” (`:225`) | a teszt-fél saját listája: `HTTP-kivételek (teszt)`, a `03b` írja (a helyi mock, segédszerver címe) | `L23.2-D21` |
| `ale-spec-directory-structure.md` | a skillek táblája, `:44` (`03b-write-test-plan.md`) | a teszt-fél `HTTP exceptions (tests)` listája és a korai kapufutás | `L23.2-D21`, `L23.2-D22` |
| `ale-spec-directory-structure.md` | a scriptek táblája, `:147` (`analyze-gate-check.py`) | a `HT1` célfázisa a sor szakaszából, két kivétel-lista; az `EV5` a `[local]` címkét elfogadja; a `TI1` a táblák első celláját számolja | `L23.2-D21`, `L23.2-D23`, `L23.2-D24` |
| `ale-spec-directory-structure.md` | `:148` (`run-tests.py`) | a `--lint` `HT1`-e mindkét listát ismeri | `L23.2-D21` |
| `ale-spec-directory-structure.md` | `:162` (`alespec-issue.py`) | a `send` a hiányzó címkét létrehozza, `reported` státusz-címke | `L23.2-D10`, `L23.2-D11` |
| `ale-spec-directory-structure.md` | `:166` (`secrets-check.py`) | új hívó: a fázis eleji munkafa-ellenőrzés (PC3) a mappán kívüli változás commitja előtt | `L23.2-D8` |
| `ale-spec-directory-structure.md` | `:43` (`03a-write-code-plan.md`, a `HTTP exceptions` lista) | nem változik — a kód-fél listája marad; mérve | — |
| `improvements/meta-improve-prompts.md` | a skill- és a script-tábla: `:106` (`00`, `secret-exceptions`), `:110` (`03b`), `:145` (`analyze-gate-check.py`), `:159` (`cycle-open.py` módjai: `--list-open`), `:180` (`secrets-check.py`: a PC3 hívó), `:187` (`alespec-issue.py` `send`: `reported`, címke-létrehozás) | soronként egy félmondat, a fenti döntések szerint | `L23.2-D6`, `L23.2-D8`, `L23.2-D10`, `L23.2-D11`, `L23.2-D18`, `L23.2-D21`–`L23.2-D24` |
| `docs/{hu,en}/lightweight-flow.md` (hu `:139`, en `:138`), `docs/{hu,en}/troubleshooting.md:56` (`TI1`), `docs/{hu,en}/skills-and-agents.md:14`, `:15` (a `03a` / `03b` sora), `README.md`, `README-HU.md:34`, `:76` | — | nem érintett — a quick-flow `--http-only`-ja csak a kód-listát nézi (a quick-flow-nak nincs teszt-fele), a szójegyzék a nevet adja, a skill-sorok és a nyitólapok általánosak; mérve | — |
| `ale-spec-directory-structure.md` | a gyökér táblája, `:29` (`history`) | „only an interactively given target folder is recorded; `--path` runs leave it untouched” | `L23.2-D2` |
| `improvements/framework-development.md` | 6.2 „Futtatás” | egy mondat: a tesztek a valódi repóba nem írnak (a telepítő `--path`-szel nem ír `history`-t; a T0 régi állapota `git archive`-ból, worktree nélkül) | `L23.2-D2`, `L23.2-D4` |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” | a kör összefoglalója egy bekezdésben (mind az öt téma) | — |
| `docs/{hu,en}/centralized-ci.md` | `:372` (a `--force` és a régi telepítés) | nem érintett — a pipeline viselkedése nem változik, a kimenet bővülése nem igényel mondatot; mérve | — |
| `README.md`, `README-HU.md` | — | nem érintett — sem a `history`, sem a régi telepítés nem szerepel; mérve | — |
| `docs/{hu,en}/installation.md` | `:108` (a `.alespec-env/` mappa) | nem érintett — a `secret-exceptions.txt`-t nem említi (a leírása a telepített `.alespec-env/README.md`-ben, `P4`); mérve | — |
| a többi `docs/` oldal | — | nem érintett — a `history` találatai (`conventions.md:88`, `centralized-ci.md:123`, `:151`, `:614`, `quality-gates.md:111`) a git-történetet jelentik, nem a fájlt; mérve | — |
