# A felhasználó szemszögéből: spec-kit és ale-spec a mindennapi használatban

> Terület: mit él át egy fejlesztő, aki a saját projektjén használja a keretet — a telepítéstől a
> beolvasztásig, a hibajavításon, a csapatmunkán és a frissítésen át. A keretek saját fejlesztését
> (tesztek, CI, kiadás) itt nem nézzük. Csak olvasva, 2026-10-11-i állapot.
>
> - **spec-kit:** `/home/adam/tmp/flowx/spec-kit` (`specify-cli 1.1.4.dev0`)
> - **ale-spec:** `/home/adam/repositories/Alerant/ale-spec` (`main`, `027bae3`)
>
> Forrás: amit a felhasználó lát és amit az ágens nála végrehajt — README, `docs/`, a parancs- és
> skill-promptok, az artefaktum-sablonok, a telepítő. Minden „nincs” állítást `grep`-pel
> ellenőriztem. **Súly:** mennyit számít a felhasználónak (nagy / közepes / kicsi).
> **Költség:** S ≈ fél nap, M ≈ 1–2 nap, L ≈ egy teljes kör vagy több.

---

## 0. Röviden

A két keret **más felhasználót képzel el**. A spec-kit egy fejlesztőt, aki az ágensét strukturáltabban
akarja használni: kevés parancs, kevés kérdés, a jóváhagyás a fejlesztő saját szokása, a minőség
nagyrészt az ágens önértékelésén és a fejlesztő figyelmén múlik. Az ale-spec egy csapatot, amelyik
**bizonyítékot** akar: minden fázis jóváhagyással és commitolt státusszal zárul, a tesztek kötelezők,
a PASS-t script mondja ki, a végén élő dokumentáció és beolvasztott ág van.

Ennek ára a **súrlódás**. Egy közepes funkció a spec-kitben nagyjából 6–25 emberi lépés, az ale-spec-ben
40–60 (a becslés a 11. szakaszban). Az első használat az ale-spec-ben egy 20–35 kérdéses, egyenként
feltett interjú (Sonar, deploy, értesítés, verziózás, HTTPS…), a spec-kitben egy egysoros
`/speckit-constitution`. A kis módosításnak és a hibajavításnak az ale-spec-ben nincs igazán könnyű
útja, a frissítés kézi lépésekkel járó újratelepítés, és a testreszabás egyetlen tartós eszköze a
`conventions.md`.

Amiben az ale-spec **egyértelműen többet ad**: kötelező, előre megtervezett tesztek (a spec-kitben a
teszt **opcionális**), független review és determinisztikus kapuk, önjavító hurkok rögzített leállással,
megszakítás-biztos állapot, élő dokumentáció, beolvasztás és csapatmunka-szabályok. Amiben a
spec-kit **jobb**: belépés, kis feladatok, bevezetés meglévő kódba, frissítés, testreszabás, több
platform, és hogy a felhasználó idejével takarékosabban bánik (kérdés-limit, ajánlott válasz minden
kérdésnél).

---

## 1. Első használat: telepítés → projekt-beállítás → első futás

### spec-kit

- **Előfeltétel, előre tudható:** Python 3.11+, `uv`, egy támogatott ágens; git csak a git-bővítményhez
  kell (`docs/installation.md:3-9`, `README.md:40-41`).
- **Telepítés:** két terminálparancs — `uv tool install specify-cli`, `specify init my-project
  --integration copilot` (`README.md:44-48`). Az `init` interaktívan legfeljebb két dolgot kérdez:
  az ágenst és a script-változatot (`docs/installation.md:67`, `84-88`;
  `src/specify_cli/command_init.py:553`, `622`). Van `--non-interactive` mód
  (`docs/installation.md:98-109`) és ellenőrző parancs (`specify version`, `specify check`).
- **Projekt-beállítás:** egyetlen chat-parancs, szabad szöveggel:
  `/speckit-constitution Create principles focused on code quality…` (`README.md:82`). Az alkotmány
  sablonja 50 sor (`templates/constitution-template.md`). Kötelező kérdéssor nincs.
- **Első futás:** azonnal jöhet a `/speckit-specify <leírás>` (`README.md:83`). A README minden
  parancsnál megmondja, hogy **a chatbe** írandó, nem a terminálba (`README.md:62-66`).
- **Hány lépés:** 2 terminálparancs + 1 chat-parancs, és indulhat a munka.

### ale-spec

- **Előfeltétel:** sehol nincs leírva. A dokumentáció nem sorolja fel a Python 3-at, a git-et, a
  konténer-futtatót (a helyi Sonarhoz) — `grep -i 'előfeltétel|python ?3'` a `docs/hu/installation.md`-ben
  és a README-ben nem talál előfeltétel-listát.
- **Telepítés:** a keret repóját klónozni kell, és onnan futtatni a telepítőt a célprojektre
  (`README-HU.md:28-34`). Az interaktív telepítő négy dolgot kér: célmappa, platform (1–7), prompt-nyelv,
  projekt-nyelv (`docs/hu/installation.md:13-31`); flagekkel automatizálható (`:32-51`). A doksi szerint
  „symlinkelt definíciók” (`docs/hu/installation.md:139`, `install.sh:6`), valójában a telepítő
  generált fájlokat ír (`prompts/scripts/install-helper.py:1042`, `1298`, `1362`) — a felhasználó
  rossz mentális modellt kap arról, mi frissül magától.
- **Az installációs oldal három „⚠ törő változás” dobozzal kezdődik** (`docs/hu/installation.md:7`, `9`,
  `11`), mielőtt egyáltalán a telepítés lépései jönnének (`:13`). Egy új felhasználónak ez zaj.
- **Projekt-beállítás:** `/as-project-setup` (`README-HU.md:49`). Ez egy **egyenként feltett** interjú
  (`prompts/skills-hu/00-project-setup.md:93-97`), a kötelező témák listája 20 fölött van
  (`00-project-setup.md:45-80`): VCS, alapértelmezett flow, architektúra-rétegek, teszt stack,
  teszt-riportolás, teszt-futtatás, Sonar-kérdéssor (kihagyhatatlan, `none` csak kifejezett utasításra,
  `:53`), statikus és biztonsági ellenőrzések, merge-stratégia **élő hozzáférés-próbával** (`:56`),
  PR-kör, deploy és próba-telepítés (hook-vázlat + próbafutás, `:60-62`), értesítés, HTTPS, keret-hibajelentés,
  verziózás (`VERSION` fájl), branch-elnevezés, `.gitignore`, API-szabályzat. A lezárás előtti
  ellenőrzés 11 pontos (`:146-189`), több script kapuval. A kimenet egy ~370 soros sablon szerinti
  `conventions.md` (`prompts/lang/hu/00-project-setup.md`, 478 sor).
- **Jó benne:** megszakítható és folytatható (`00-project-setup.md:122-138`), bármikor
  újrafuttatható egy-egy szakaszra (`/as-project-setup deploy`, `:114-121`), és a „még nem tudjuk”
  kimondható a deploy-nál (`:62`, `trial_undecided`).
- **Első futás:** `/as-add-cycles` (roadmap + ciklus-ág), utána `/as-write-spec`.

### Ítélet

**A spec-kit nyer, nagy különbséggel.** Percek alatt indul, és semmit nem kell előre eldönteni, ami
nem a funkcióról szól. Az ale-spec első órája Sonar-üzemmódról, rollback-parancsról, HTTPS-ről és
issue-tokenről szól — mind valódi kérdés, de egy első próbálkozásnál ijesztő, és sok csapat itt
feladja. Az ale-spec előnye, hogy a beállítás **kipróbált** (access-próba, riport-parancs próbafutása),
tehát később nem a ciklus végén derül ki, hogy valami nem megy.

**Átvehető:** (a) előfeltétel-lista a telepítési oldal elejére; (b) a törő-változás dobozok egy külön
„Frissítés” oldalra; (c) **fokozatos beállítás**: a 00 egy minimális maggal (VCS, teszt-parancs,
merge-mód) záruljon, a Sonar / deploy / értesítés / HTTPS / issue-cél pedig „később” értékkel
maradhasson, és az a fázis kérje be, amelyiknek először kell (a `trial_undecided` mintája már megvan).

---

## 2. Új, közepes funkció ötlettől a beolvasztásig (greenfield)

### spec-kit — lépésről lépésre

| # | Mit ír be | Mit kérdez az ágens | Mi keletkezik | Hol áll meg |
|---|---|---|---|---|
| 1 | `/speckit-specify <leírás>` | legfeljebb **3** tisztázó kérdés, **egyszerre**, mindegyik A/B/C opciós táblával és következményekkel; a válasz egy sor („Q1: A, Q2: B”) (`templates/commands/specify.md:128`, `199-230`) | `spec.md` (sablon: 4 kötelező szakasz, `templates/spec-template.md`), `checklists/requirements.md` önellenőrzéssel, legfeljebb 3 javítási körrel (`specify.md:144-197`) | csak ha van kérdés |
| 2 | `/speckit-clarify` (opcionális) | legfeljebb **5** kérdés, **egyenként**; minden kérdésnél „Miért számít” mondat, **ajánlott opció indoklással**, a „yes” elfogadja (`clarify.md:129-178`, `155`, `165`) | a válaszok a spec `## Clarifications` szakaszába | minden kérdésnél |
| 3 | `/speckit-plan <tech stack>` | nem kérdez; az ismeretlent `research.md`-ben maga dönti el (`plan.md:66-72`, `114-135`) | `plan.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md` (`plan.md:137-159`) | nem |
| 4 | `/speckit-checklist` (opcionális) | legfeljebb 3+2 kérdés (`checklist.md:90-120`) | egyedi ellenőrzőlista, amit **a felhasználó pipál** | igen |
| 5 | `/speckit-tasks` | nem | `tasks.md` user story-nként; **a teszt-taskok opcionálisak** (`tasks.md:147`) | nem |
| 6 | `/speckit-analyze` (opcionális) | a végén: „javasoljak-e konkrét javításokat?” (`analyze.md:200-202`) | riport a chatben, **csak olvas** (`analyze.md:58`) | igen |
| 7 | `/speckit-implement` | ha egy ellenőrzőlista nincs kipipálva: „mehetünk-e?” (`implement.md:79-84`) | kód, `[X]` a taskokon | csak a checklist-kapunál |
| 8 | `/speckit-converge` | nem | ha hiány van, új taskok a `tasks.md` végére (`converge.md:73-83`) | nem |
| 9 | 7–8 ismétlése, amíg „Converged” | — | — | — |

- **Kontextus:** a keret nem kér `/clear`-t és új munkamenetet (`grep '/clear|new session'` a
  parancsokban és a doksiban üres). Az állapot a fájlokban és a `.specify/feature.json`-ban van
  (`docs/quickstart.md:25`). Nagy funkciónál a doksi azt javasolja, hogy az implementációt a
  felhasználó maga szeletelje (`/speckit.implement only execute tasks T001-T010`, vagy subagentekre
  osztva; `docs/concepts/complex-features.md:18-49`).
- **Mi garantálja a minőséget:** az ágens önellenőrzése (spec-checklist), az opcionális `analyze`, és a
  `converge`, amelyik a kódot a spec/plan/tasks ellen méri, és a „kész” pipát nem fogadja el
  bizonyítéknak (`converge.md:148`). Független review, kötelező teszt, script-kapu **nincs**; a
  `implement` „validálja, hogy a tesztek zöldek” (`implement.md:174`), de ha a tasks nem kért tesztet,
  nincs mit futtatni. A `implement.md:152` ugyan TDD-t ír, a `tasks.md:147` viszont kimondja, hogy
  tesztet csak kérésre generál — a kettő ellentmond.
- **Jóváhagyás:** a keret nem kényszeríti; a README kéri, hogy „nézd át az eredményt, mielőtt
  továbblépsz” (`README.md:63-64`). Kapus változat csak a workflow-motorral van
  (`workflows/speckit/workflow.yml:46-62`: spec és plan után approve/reject).
- **Bukáskor:** az `implement` megáll a nem párhuzamos task hibájánál, és hibaüzenetet ad
  (`implement.md:163-168`); onnan a felhasználó dönt. Nincs hibaleírás-fájl, nincs leállási korlát.
- **Beolvasztás:** **nincs** a keretben. Nincs PR-, merge- vagy verzió-lépés (`grep -il 'pull
  request|merge'` a `templates/commands`-ban csak a `checklist.md`-t és az `analyze.md`-t adja, más
  értelemben). Az opcionális git-bővítmény ágat nyit és (alapból kikapcsolt) auto-commitot ad
  (`extensions/git/README.md:28-48`, `config-template.yml:30-31`).

### ale-spec — lépésről lépésre (PR nélküli ág)

| # | Mit ír be | Mit kérdez | Mi keletkezik | Hol áll meg |
|---|---|---|---|---|
| 1 | `/as-add-cycles input: <cél>` | cél, névjavaslat jóváhagyása, átfedés/függőség — **egyenként** (`01-add-cycles.md:295-311`); a végén a roadmap jóváhagyása (`:268-271`) | ciklus-ág, `specs/roadmap.md`, ciklusmappa, üres `cycle-design-input.md` | minden kérdésnél + jóváhagyás |
| 2 | `/clear`, `/as-write-spec input: @specs/roadmap.md` | a `spec-questions.md` kérdései **egyenként**, **felső korlát nélkül** (`02-write-spec.md:355-358`); a kérdés-sablon csupasz: `- [ ] K01 — [kérdés szövege]` (`prompts/lang/hu/02-write-spec.md:11-16`) — nincs opció, nincs ajánlás; a végén explicit „mehet” (`:359-360`) | `spec.md` (9 szakasz, `DoD-NN` pontokkal, `02-write-spec.md:164-262`), `spec-questions.md`, esetleg `plan-input-from-prev.md` | minden kérdésnél + jóváhagyás |
| 3 | `/clear`, `/as-write-code-plan` | kód-kérdések egyenként, a `plan-questions.md` ugyanolyan csupasz sablonnal (`lang/hu/03a-write-code-plan.md:11-16`) + jóváhagyás (`03a-write-code-plan.md:605`) | `plan.md` kód-fele | igen |
| 4 | `/clear`, `/as-write-test-plan` | **kötelező első kérdés: E2E teszt-stratégia** (`03b-write-test-plan.md:52`), mock-döntés jóváhagyással (`:174`) + jóváhagyás (`:686`) | `plan.md` teszt-fele: `TS-NN` forgatókönyvek, gépi futtatási tábla | igen |
| 5 | `/clear`, `/as-write-tasks` | ritkán kérdez; jóváhagyás (`04-write-tasks.md:310-315`) | `tasks.md` `[RED]/[GREEN]/[CHECK]/[OPS]` jelöléssel | jóváhagyás |
| 6 | `/clear`, `/as-analyze` | iterációnként egy üzenetben a `Suggested` / `Nice to have` tételekről dönt, legfeljebb 3 iteráció (`05-analyze.md:44-48`) | `analyze/analyze-report.md`, javított dokumentumok | döntésenként |
| 7 | `/clear`, `/as-implement` | nem kérdez; tervtől eltérésnél drift-jóváhagyás (`06-implement.md:77`) | kód, `check-log.md`, `imp-decision.md` | csak driftnél / STOP-nál |
| 8 | `/clear`, `/as-validate` | nem kérdez; egyetlen emberi érintkezés a megállás vagy a drift (`07-validate.md:336`) | `test-report/validate/round-NN/` (tesztriportok, Sonar, `code-review.md`), `validation-report.md` | csak megálláskor |
| 9 | `/clear`, `/as-doc-sync` | egy rövid, célzott megerősítés (`08-doc-sync.md:389-396`) | `docs-generated/`, `specs/test-conventions.md` | igen |
| 10 | `/clear`, `/as-merge-deploy-test` | deploy-megerősítés három opcióval (`09-merge-deploy-test.md:187-193`), merge-megerősítés (`:344-349`) | verzió-léptetés, deploy + dev-teszt, beolvasztott ág, lezárt roadmap | kétszer |

- **Kontextus:** minden fázis után `/clear` és új munkamenet (`docs/hu/full-flow.md:221`). A záró üzenet
  farkát script írja: commit → doksi-link → `/clear` → a következő parancs, kimásolhatóan
  (`docs/hu/conventions.md:94`). Ha a felhasználó elfelejti a `/clear`-t, a fázis egyszer rákérdez
  (`prompts/shared-hu/context-check.md:3-25`). Ez fegyelmezett, de **minden fázishatár két beírás**.
- **Mi garantálja a minőséget:** kódreview külön ágenssel, teszt-review, Sonar és statikus ellenőrzések,
  DoD ↔ bizonyíték kapu, „nulla lefutott teszt = FAIL” (`shared-hu/validate-steps.md:50`), a `[RED]`
  taskhoz bukott futás kell (`07-validate.md:244`, `274`), a tesztelt szerződés gyengítését gép szűri
  (`docs/hu/full-flow.md:214`). A PASS-t script mondja ki, nem a modell (`README-HU.md:85`).
- **Bukáskor:** önjavító hurok legfeljebb három javítási kísérlettel, utána `failed-validation-NN.md`
  a folytató paranccsal (`docs/hu/full-flow.md:208`); tartalmi hiánynál drift, amit a felhasználó hagy
  jóvá (`:210-217`). A felhasználót egyetlen fázis sem küldi vissza spec-et írni.
- **Beolvasztás:** a keret része, két ágon (PR nélkül / PR-rel), verzió-léptetéssel
  (`README-HU.md:224`).

### Ítélet

**A végeredményért az ale-spec nyer, a menetért a spec-kit.** Ha a kérdés az, hogy „mennyire bízhatok
abban, ami a végén a `main`-en van”, az ale-spec egy másik ligában játszik: tesztek, review,
bizonyíték, dokumentáció, beolvasztás. Ha az, hogy „mennyi időmbe és figyelmembe kerül”, a spec-kit
sokkal olcsóbb, és két dologban **minden helyzetben** jobban bánik a felhasználóval:

1. **A kérdések.** A spec-kit kérdése önmagában megválaszolható, indoklással, opciókkal és ajánlással
   jön, a „yes” elfogadja az ajánlást (`clarify.md:141-171`), és a kérdések száma korlátos (3 + 5). Az
   ale-spec spec- és terv-kérdése egy csupasz sor, korlát nélkül. (A `tasks-questions.md` sablonjában
   már ott az opció és a javaslat — `prompts/lang/hu/questions-tasks.md:14-16` —, a spec és a plan
   sablonjából hiányzik. A brainstorm is ad alternatívát és ajánlást: `docs/hu/routes.md:32`.)
2. **A spec mérete.** A spec-kit spec-je 4 kötelező szakasz, „üzleti olvasónak” (`specify.md:282-285`).
   Az ale-spec spec-je 9 szakasz, a plan két fázisban, sok kötelező táblával
   (`docs/hu/cycle-artifacts.md:10-16`). Többet kell elolvasni és jóváhagyni.

**Átvehető:** (a) a clarify-kérdés formája az ale-spec spec- és plan-kérdéseire: önálló kérdés + „miért
számít” + 2–4 opció + ajánlás + „ok = az ajánlás”; (b) kérdés-limit fázisonként (pl. 5 egy körben, a
többi „ésszerű alapértelmezés” az Assumptions-szakaszba, mint `specify.md:296-316`); (c) a
`converge` gondolata: a „kész” pipa nem bizonyíték — ez az ale-spec-ben megvan, de a spec-kit
„unrequested” kategóriája (`converge.md:161`) jó mintája a scope-creep riportnak (az ale-spec reviewere
ezt nézi: `prompts/shared-hu/review-checklist.md:10`).

---

## 3. Kis módosítás (pár soros változtatás)

### spec-kit

Nincs külön kis-feladat útja a magban. A legrövidebb a `specify → plan → tasks → implement → converge`
(`docs/quickstart.md:32-38`), vagy a `lean` preset, amelyik ugyanezt öt rövid, sablon nélküli prompttal
adja (`presets/lean/README.md`, a parancsok együtt 116 sor). A közösségi katalógusban van egy
„TinySpec” bővítmény kifejezetten erre (`docs/community/extensions.md:194`), és a keret saját
fejlesztési leírása kimondja, hogy egy kis változás maradhat egy issue-ban és egy PR-ben
(`docs/guides/agentic-sdlc.md:280`). A gyakorlatban: a felhasználó egyszerűen nem használja a keretet.

### ale-spec

Az út a `/as-quick-flow` (`docs/hu/routes.md:9`, `docs/hu/lightweight-flow.md:7`): git-ág + rövid interjú +
névjóváhagyás → `spec-plan.md` → **jóváhagyás** → `tasks.md` → **jóváhagyás** → implementáció → `/clear`
→ **kötelező** `/as-validate-quick-flow` → `/clear` → `/as-merge-deploy-test` (merge-megerősítéssel)
vagy `/as-create-pr` + `/as-merge`. Ez legalább 3–4 parancs, 2 `/clear`, 4–6 jóváhagyás, saját
ciklusmappa és roadmap-sor. A `conventions.md` megléte előfeltétel (`prompts/skills-hu/quick-flow.md:56`).
Ennél könnyebb út nincs (`grep -i 'triviális|egysoros'` a doksiban és a skillben nem talál ilyet).

### Ítélet

**Egy pár soros javításnál a spec-kit nyer** — nem azért, mert jobb utat ad, hanem mert nem kényszerít
semmire. Az ale-spec quick-flow-ja valójában „kis ciklus”: egy elírás javításához is ciklusszám, két
jóváhagyott dokumentum, validálási kör és merge-lépés tartozik. Ez a felhasználóban azt a reflexet
építi, hogy a kis dolgokat a keret **mellett** csinálja, és akkor elvész a bizonyíték is.

**Átvehető:** egy harmadik, „apró” út (pl. `/as-tweak`): nincs ciklusmappa és roadmap-sor, egyetlen
jóváhagyás a diffre, a `conventions.md` `implement` fázisú statikus ellenőrzései és az érintett tesztek
futnak, egy commit egy sorral a `CHANGELOG`/roadmap-naplóba; a méret-őr (a quick-flow mintájára)
átirányít, ha a változás nő. Alternatíva: a quick-flow két jóváhagyását egyre vonni (a `spec-plan.md`
és a `tasks.md` együtt).

---

## 4. Hibajavítás bejelentéstől a javításig

### spec-kit

Opcionális, beépített `bug` bővítmény, egy terminálparancs a bekapcsolása (`README.md:105-109`). Három
chat-parancs, egy közös `slug`-gal (`docs/guides/bugfix.md:239-274`):

1. `/speckit-bug-assess "<tünet>" slug=login-crash` — szöveget, stack trace-t vagy **URL-t** is elfogad;
   a lekért oldalt nem megbízható bemenetként kezeli (`extensions/bug/commands/speckit.bug.assess.md:15-45`).
   Kódot nem ír; `assessment.md` diagnózissal és javaslattal. Slug nélkül rákérdez (`:28`).
2. `/speckit-bug-fix slug=…` — csak a felmért okot javítja, a hatókörön kívüli eltérést rögzíti, és
   regressziós tesztet ír, ha a felmérés kérte (`speckit.bug.fix.md:86`). `fix.md`.
3. `/speckit-bug-test slug=…` — lefuttatja a reprót és a teszteket, kódot nem ír; verdikt: `verified` /
   `partial` / `failed`, és „a zöld tesztkészlet nem elég, ha az eredeti repró nem futott”
   (`speckit.bug.test.md:98-100`, `191-193`).

Nem kell hozzá SDD-funkció, ág, merge (`docs/guides/bugfix.md:211-213`). Ugyanígy működik egy
`specify workflow run bugfix` is (`workflows/bugfix/workflow.yml`).

### ale-spec

A `/as-report-bug` gyűjt (várt / tapasztalt viselkedés, repró, `found-in`, érintett ciklus, hibaanyag
fájlként, **reprodukáló teszt** — egyenként kérdezve, `prompts/skills-hu/report-bug.md:56-62`), és
irányít: futó ciklus tervezésénél a ciklus része lesz (Ág 1), később **külön hibajavító ciklus**, ami a
futót felfüggeszti (Ág 2, `:66-72`, `:104-140`). A javítás innentől egy teljes ciklus vagy quick-flow,
merge-kor `PATCH` léptetéssel; a felfüggesztett ciklus visszatérésekor kötelező az
`/as-synchronize-cycle` (`docs/hu/full-flow.md:181`). A reprodukáló tesztből `[RED]` lesz, amihez bukott
futás kell (`07-validate.md:244`, `274`).

### Ítélet

**Döntetlen, más-más felhasználónak.** A spec-kit a gyors, jól elkülönített diagnózis → javítás →
ellenőrzés hármasban jobb: kevés lépés, egyértelmű verdikt, és az URL-ből olvasott hibajegy
biztonságos kezelése példaértékű. Az ale-spec a hosszú távon jobb: a hiba szerződés-helyreállításként
kerül be, bukó teszttel, verzió-lépéssel, és a futó munka nem keveredik vele. De egy egyszerű bugnál az
ale-spec ára (új ciklus, felfüggesztés, szinkron) aránytalan, és **nincs külön diagnózis-lépés**,
amelyik kódírás nélkül megmondaná, egyáltalán hiba-e.

**Átvehető:** (a) a `bug-test` verdiktje (`verified/partial/failed`) és a „repró nélkül nem verified”
szabály a hibajavító ciklus záró riportjába; (b) a hibajegy URL-ként is jöhessen, a spec-kit
URL-biztonsági szabályaival (`speckit.bug.assess.md:38-63`); (c) egy opcionális „assess” lépés a
`report-bug` végén: gyökérok-hipotézis kódolvasással, mielőtt ciklust nyitunk.

---

## 5. Bevezetés meglévő, nagy kódbázison (brownfield)

### spec-kit

Külön, rövid útmutató (`docs/guides/existing-projects.md`, 112 sor), és a README második bekezdése oda
mutat (`README.md:56-57`):

1. tiszta alap és külön ág, `specify init --here --force` (`:9-27`) — a diff átnézhető;
2. az alkotmányba **csak** a már igaz vagy kifejezetten elfogadott szabály kerüljön, a README, ADR, CI
   alapján; „ne találj ki szabványt a sablon kitöltéséért” (`:42-54`);
3. az első feladat egy **határolt** változás, ne „dokumentáljuk az egész rendszert” (`:56-73`);
4. a spec a változást írja le, nem visszamenőleg a meglévő viselkedést (`:71-73`);
5. egyezzetek meg, hogyan öregszenek a spec-ek (`:93-105`, és a három modell:
   `docs/concepts/spec-persistence.md`).

Monorepóhoz külön oldal (`docs/guides/monorepo.md`).

### ale-spec

Bevezetési útmutató **nincs** (`grep -i 'brownfield|meglévő kódbázis'` a `docs/hu/`-ban nem ad ilyen
oldalt). Ami van: a 00 a meglévő kódot `researcher` subagenttel nézi meg, ha kell
(`00-project-setup.md:89`); a deploy-fájlokat a repóból javasolja (`:62`); a `08-doc-sync`
**bootstrap-ága** egyszeri nagy munkaként összerakja a `docs-generated/`-et, megerősítéssel
(`08-doc-sync.md:226-238`), és a `test-conventions.md`-t akár a 30. ciklusban is
(`docs/hu/living-docs.md:66`). A bootstrap forrása viszont a roadmap és a korábbi ciklusok spec-jei
(`08-doc-sync.md:232`) — egy ale-spec nélkül épült kódbázisban ezek nincsenek, így az első ciklus
`/as-write-spec`-je üres „current truth”-ból indul (`02-write-spec.md:57`, guard).

### Ítélet

**A spec-kit nyer**, mert kimondja azt, amit egy brownfield-felhasználónak először hallania kell: ne
akard az egészet leírni, kezdj egy határolt változással, és a szabályokat a meglévő bizonyítékból vedd.
Az ale-spec technikailag felkészültebb (bootstrap, as-built dokumentáció, architektúra-rétegek), de
a felhasználónak magának kell kitalálnia a sorrendet, és a 00 kérdései (Sonar-kulcs, deploy,
próba-telepítés) egy régi rendszeren hetekig nyitva maradhatnak.

**Átvehető:** egy `docs/hu/existing-project.md` oldal a spec-kit öt lépésének mintájára, ale-spec-re
szabva: (1) külön ág, telepítés, diff-review; (2) `/as-project-setup` a meglévő CI-ból és README-ből,
„még nem tudjuk” értékekkel; (3) az első ciklus határolt; (4) a `docs-generated/` bootstrapja **a
kódból** (a `doc-sync-planner` a kódbázist olvassa, nem a nem létező roadmapot) — ezt a skillben is meg
kell nyitni.

---

## 6. Megszakítás és folytatás; több funkció párhuzamosan; csapatban

### spec-kit

- **Megszakítás:** az állapot a `tasks.md` pipáiban és a `.specify/feature.json`-ban van; a következő
  `implement` ott folytatja (`docs/concepts/complex-features.md:33-35`). Státuszmező, fázis-commit nincs;
  a félbehagyott spec vagy plan állapotát a felhasználó ítéli meg.
- **Több funkció:** a `feature.json` gépenkénti mutató, gitignore alatt
  (`src/specify_cli/shared_infra.py:24-31`); a funkció váltása ennek átírása, nem a `git checkout`
  (`docs/quickstart.md:25`). Párhuzamosság-szabály nincs; a számozás lehet időbélyeges, hogy ne ütközzön
  (`specify.md:87-91`).
- **Csapat:** a `specs/` közös; a git-bővítmény ágat és opcionális auto-commitot ad; a `github` bővítmény
  a taskokat issue-vá alakítja (`docs/installation.md:150-158`). A spec-ek öregedési modelljét a csapatnak
  kell eldöntenie (`docs/concepts/spec-persistence.md:3-8`).

### ale-spec

- **Megszakítás:** minden artefaktum státuszmezőt hordoz, a jóváhagyás státuszírás + commit egy
  lépésben (`docs/hu/conventions.md:94`); minden skillnek van „folytatás megszakított futás után”
  szakasza (pl. `02-write-spec.md:292-310`, `06-implement.md:90-94`); a `/as-cycle-status` megmutatja,
  hol tart (`README-HU.md:71`). A README ezt kiemelt ígéretként hozza (`README-HU.md:278`).
- **Párhuzamosan:** két ciklus tervezése mehet külön worktree-ben, de az implementációs sáv (06–09)
  **egyszálú** (`prompts/shared-hu/parallel-cycles.md:10-21`); a worktree-be az ágenst is át kell
  költöztetni (`:48`), a `06` előtt a másik ciklusnak be kell olvadnia és újra kell futtatni az
  analízist (`:23-36`). A roadmap ütközését script oldja fel (`:19`).
- **Csapat:** PR-es ág, központosított CI-validálás, ajánlás két jóváhagyóra (Tesztelő + Fejlesztő,
  `docs/hu/full-flow.md:138`), értesítés Slack/Teams-re, a telepített verzió commitolva
  (`docs/hu/installation.md:72`).

### Ítélet

**Megszakításban és csapatmunkában az ale-spec nyer**: a `/clear` vagy egy napokkal későbbi visszatérés
után is pontosan tudja, hol tart, és a csapatnak kész szabályai vannak (PR-kör, jóváhagyók, roadmap
egyesítése). **Párhuzamosságban viszont szigorúbb, mint amit egy csapat elvár**: egyszerre egy ciklus
implementálhat **a repóban** — ez egy fejlesztőnél védelem, öt fejlesztőnél szűk keresztmetszet (a
`PW1` indokai — közös port, dev-deploy, `docs-generated/` ütközés — valósak, de nem minden projektben
állnak). A spec-kit itt túl laza (semmi nem óv az ütközéstől), az ale-spec túl szoros.

**Átvehető:** (a) a `PW1` legyen projekt-szintű beállítás a `conventions.md`-ben (egyszálú /
párhuzamos, ha a ciklusok nem osztoznak futtatási erőforráson), a `docs-generated/` ütközését pedig
oldja a `roadmap-merge.py` mintájára egy script; (b) a spec-kit `feature.json`-ja helyett nálunk az ág a
mutató — ez jó, megtartandó; (c) a `taskstoissues` mintájára egy opcionális export a roadmapból
issue-kba, ha a csapat issue-trackerben követi a munkát.

---

## 7. Testreszabás a projekt vagy a cég igényeire

### spec-kit

Négy építőelem, döntési táblával (`docs/guides/customization.md:9-18`): **extension** (új parancs,
külső eszköz), **preset** (sablon és parancs felülírása, pl. szabályozói nyomonkövethetőség,
test-first sorrend, lokalizáció — `:48-53`; egymásra rakhatók prioritással), **projekt-szintű
override** a `.specify/templates/overrides/` alatt (`:62-75`), **workflow** (több lépés automatizálása,
kapukkal) és **bundle** (szerepkör-alapú csomag). Hookok minden parancs előtt és után
(`specify.md:23-54`). Katalógus, keresés, telepítés parancsból (`customization.md:26-29`, `43-46`).

### ale-spec

A testreszabás fő eszköze a `conventions.md` (`README-HU.md:164`): parancsok, teszt-kategóriák,
statikus ellenőrzések, merge-mód, ág-elnevezés, deploy — ez a projekt-szintű beállítás erős és jól
dokumentált (`docs/hu/conventions.md`). Mellette: `models.json` a modellválasztáshoz
(`docs/hu/model-selection.md:32`), a projekt saját hookja (`.alespec-hooks/sandbox.sh`,
`docs/hu/installation.md:80`), a `--docs-url-template` a céges tükörhöz (`:50`). **Ami nincs:** a skillek
vagy az artefaktum-sablonok projekt-szintű felülírása, ami túléli az újratelepítést — a telepítő a
generált skillfájlokat felülírja, helyi módosítás-érzékelés nélkül (`install-helper.py`-ban nincs
hash vagy manifest; `grep -i 'hash|manifest|modified'` csak a `sonar`/`settings` írást adja), és
bővítmény- vagy preset-mechanizmus sincs.

### Ítélet

**A spec-kit nyer.** Ha egy cég a saját spec-sablonját, egy kötelező biztonsági review-lépést vagy a
saját issue-trackerét akarja, a spec-kitben erre van hely, az ale-spec-ben a forrás-repó forkja. Az
ale-spec `conventions.md`-je viszont a *paraméterek* szintjén jobb: a spec-kit alkotmánya szabad szöveg,
amit az ágens értelmez, a `conventions.md` mezőit script olvassa.

**Átvehető:** egy projekt-szintű felülírási mappa (pl. `.alespec-overrides/`), amelyből a telepítő a
`lang/` blokkokat és a sablonokat (spec-, plan-, riport-sablon) előbb veszi, mint a keretéből, és amit
újratelepítéskor nem ír felül; plusz egy rövid „Testreszabás” oldal, amely megmondja, mi a projekté és
mi a kereté (a `.ci/` és a `.alespec-hooks/` tulajdonviszonya már le van írva:
`docs/hu/conventions.md:132` — ezt kell általánosítani).

---

## 8. Frissítés a keret új verziójára egy már használt projektben

### spec-kit

Külön oldal (`docs/upgrade.md`, 550 sor), gyorstáblával az elején (`:9-16`): a CLI-t
`specify self upgrade` frissíti, a projektet `specify integration upgrade <key>` + `specify extension
update`. Az upgrade **manifest alapján** dolgozik: ha egy kezelt fájlt helyben módosítottál, megáll, és
`--force` nélkül nem írja felül (`:102`, `:175-187`); a spec-ek, az alkotmány, a kód biztosan nem
változik (`:106-114`). `specify self check` szól, ha van újabb kiadás (`docs/installation.md:137`).

### ale-spec

Nincs külön frissítési oldal. A frissítés: a keret-repóban `git pull`, majd `install.sh --force`, és
a **törő változásoknál kézi lépések**, amelyeket az installációs oldal elején álló dobozok sorolnak fel
(`docs/hu/installation.md:7-11`): mappák áthelyezése, `.gitignore`-sorok cseréje, `conventions.md`-mezők
törlése és felvétele, `VERSION` fájl létrehozása, futó ciklusok `plan.md`-jének javítása. A keret
maga mondja: „nincs verzió-fogalma: nincs alias, nincs fallback, nincs migrációs gépezet” (`:11`), és a
README alpha-figyelmeztetése szerint egy frissítés törhet (`README-HU.md:24`). Ami segít: a scriptek a
régi alakot felismerik és `exit 2`-vel a kézi lépéseket írják ki (`installation.md:7`), a
`/as-project-setup` újrafuttatása végigvezet a `conventions.md` átállásán (`:7`, `:11`), és a
`/as-version` + `alespec-install.json` megmondja, mi van telepítve (`:72`). A helyben módosított
skillfájlt az újratelepítés szó nélkül felülírja (lásd 7.).

### Ítélet

**A spec-kit nyer, nagy különbséggel.** Az ale-spec-ben egy frissítés kockázatos, kézi munka egy futó
projekten, és a felhasználónak a changelog helyett három, egyre hosszabb figyelmeztető dobozból kell
kitalálnia, mi vonatkozik rá. A „van-e újabb verzió” kérdésre sincs válasz.

**Átvehető:** (a) `docs/hu/upgrade.md` gyorstáblával és verziónkénti „mit kell kézzel tenned”
listával (a mostani dobozok átköltöztetve); (b) a telepítő írjon fájl-hash manifestet, és újratelepítéskor
a helyben módosított keret-fájlnál álljon meg (`--force` nélkül); (c) `/as-version --check`: összeveti
a telepített verziót a forrás-repó legújabb címkéjével; (d) a `conventions.md`-átállást egy
`/as-project-setup migrate` ág végezze gépi diff-javaslattal.

---

## 9. Több AI-ágens és platform

### spec-kit

41 ágens-integráció és egy `generic` (saját ágenshez) egy táblában (`docs/reference/integrations.md:5-50`), mindegyiknél a hívás alakja
(`:52`). Egy projektbe **több integráció** is telepíthető, és a „multi-install safe” integrációk
ütközés nélkül élnek egymás mellett (`:125-135`, `:478-490`); van `switch`, `use`, `uninstall`,
`status`. Az extensionök és presetek a váltáskor újra-generálódnak (`:135`, `:260`). Csapatban ez azt
jelenti, hogy ugyanabban a repóban az egyik fejlesztő Claude Code-dal, a másik Copilottal dolgozik.

### ale-spec

Öt platform (`README-HU.md:36`), platformonként saját mappaszerkezet (`docs/hu/platform-integration.md:5-13`),
modell- és effort-leosztás platformonként (`docs/hu/model-selection.md:15-36`), a platformok
korlátainak őszinte leírása (subagent-parancsfuttatás, `platform-integration.md:27-45`). Több platform
egy projektben: a `alespec-install.json` platformonként külön fájl (`docs/hu/installation.md:72`), tehát
elvileg működik, de a Codex és az Antigravity kölcsönösen kizárja egymást (`platform-integration.md:103`),
és a Copilot más platformok skilljeit is felveszi, ellenőrzés nélkül (`:118`). Platformváltás =
újratelepítés. A CI-ágens öt ágon választható (`README-HU.md:142`).

### Ítélet

**Szélességben és váltásban a spec-kit nyer, mélységben az ale-spec.** A spec-kit gyakorlatilag bármely
ágenssel megy, és a vegyes csapatot kezeli. Az ale-spec az öt platformon mért viselkedésre épít
(modell-tier, subagent-korlátok, Copilot statikus betöltés), ami a felhasználónak kevesebb meglepetést
ad azon az öt platformon — de egy hatodiknál nincs „generic” kiút.

**Átvehető:** (a) egy `generic` platform (skill-mappa és agent-mappa megadható útvonallal), a spec-kit
`--commands-dir` mintájára (`integrations.md:439-448`); (b) a vegyes csapat esete a doksiban: két
platform egy projektben — mit kell tenni, mi ütközik; (c) a telepítő figyelmeztessen, ha a Copilot egy
másik platform skilljeit venné fel.

---

## 10. A végeredmény: mit kap kézbe a felhasználó, és mennyire bízhat benne

### spec-kit

`specs/NNN-<név>/`: `spec.md` (+ `Clarifications`), `plan.md`, `research.md`, `data-model.md`,
`contracts/`, `quickstart.md`, `tasks.md`, `checklists/` — és a kód. Teszt csak akkor, ha a spec vagy a
felhasználó kérte (`tasks.md:147`). A minőség bizonyítéka a `converge` „Converged” üzenete
(`converge.md:231`) — egy ágens állítása a chatben, nem fájl. Kódreview, statikus elemzés, riport,
élő rendszerdokumentáció, merge **nincs** a magban. A spec-ek sorsa (történeti lenyomat, élő
szerződés, visszafolyó) a csapat döntése (`docs/concepts/spec-persistence.md`). A hibajavításnál a
`test.md` verdiktje már bizonyíték-központú.

### ale-spec

A ciklus mappája (`docs/hu/cycle-artifacts.md:10-40`): `spec.md` `DoD-NN` pontokkal és
bizonyíték-hivatkozással, `plan.md` gépi futtatási táblával, `tasks.md` `[RED]/[GREEN]` jelöléssel,
`analyze-report.md`, `check-log.md` a ténylegesen kiadott parancsokkal, körönkénti tesztriportok,
Sonar-riport, `code-review.md`, `validation-report.md`, döntési napló, drift-fájlok, `ale-spec.version`
— mind commitolva. Ciklusokon át: `docs-generated/` (as-built rendszerleírás, architektúra, changelog,
design-drift, teszt-leltár), `specs/test-conventions.md`, PDF-export (`README-HU.md:150-154`, `:75`).
A PASS-t script mondja ki, a látszat-zöld (nulla teszt, skipped, üres tesztkód) ki van zárva
(`README-HU.md:148`).

### Ítélet

**Az ale-spec nyer, nagy különbséggel.** A spec-kit végén egy jól megírt spec és terv van, és kód,
amiről az ágens azt mondja, hogy kész. Az ale-spec végén **ellenőrizhető bizonyíték** van, amit egy
év múlva egy auditor is el tud olvasni. A bizalom ára a mennyiség: egy ciklus tucatnyi fájlt hagy
hátra, amiből a felhasználónak néhányat ténylegesen olvasnia kell, és ezt sehol nem mondja meg neki
senki.

**Átvehető:** a ciklus végén egy **egyoldalas összefoglaló** (`cycle-summary.md` vagy a záró üzenet
része): mit szállítottunk (DoD-pontok pipával és bizonyíték-linkkel), mi maradt nyitva (drift,
„Suggested” tételek), melyik három fájlt érdemes megnyitni. A spec-kit `converge` összesítő táblája
(`converge.md:188-201`) jó minta a formára.

---

## 11. Becslés: egy közepes funkció emberi igénye

Feltevés: 3–5 user story-s funkció, egy fejlesztő, a projekt már be van állítva (a 00 / alkotmány kész),
nincs váratlan hiba. A számok a promptokból következő **minimum–tipikus** sávok; a spec-kitnél a
kérdés-limitek szigorúak, az ale-spec-nél a kérdések száma nincs korlátozva, ezért ott a felső határ
tapasztalati becslés.

| | spec-kit — rövid út | spec-kit — teljes út | ale-spec — teljes flow, PR nélkül |
|---|---|---|---|
| Beírt parancs (chat) | 5–7 (`specify, plan, tasks, implement, converge` + 0–1 ismétlés) | 9–11 (+ `clarify, checklist, analyze`) | 10 fázisparancs (`01`–`09`) + 9 `/clear` = **19** (PR-rel 21) |
| Kérdésre adott válasz | 0–1 üzenet (a specify ≤3 kérdése egy üzenetben) | 6–11 (specify 1, clarify ≤5, checklist 1–2, analyze 1, implement-kapu 0–1) | **20–40** (`01`: 3–5, `02`: 5–12, `03a`: 3–8, `03b`: 2–5, `04`: 0–2, `05`: 1–3, `08`: 1, `09`: 2) |
| Kötelező formális jóváhagyás | 0 | 0–1 (a checklist-kapu) | **8–9** (roadmap, spec, kód-terv, teszt-terv, tasks, analyze-döntés, doc-sync, deploy, merge) |
| Elolvasandó artefaktum | `spec.md`, `plan.md`, `tasks.md` (+ a kód) | + `research.md`, `data-model.md`, checklistek, analyze-riport | `roadmap.md`, `spec.md`, `plan.md` (két fél), `tasks.md`, `analyze-report.md`, validálási riport/review, doc-sync terv |
| Merge / PR | a kereten kívül, kézzel | a kereten kívül, kézzel | a keret része |
| **Összes emberi lépés** | **~6–9** | **~18–25** | **~40–60** |

Források: spec-kit `README.md:81-90`, `docs/quickstart.md:32-50`, `specify.md:128`, `199-230`,
`clarify.md:129-178`, `checklist.md:90-120`, `analyze.md:200-202`, `implement.md:79-84`; ale-spec
`docs/hu/full-flow.md:221-283`, `01-add-cycles.md:268-311`, `02-write-spec.md:355-360`,
`03a-write-code-plan.md:605`, `03b-write-test-plan.md:52`, `686`, `04-write-tasks.md:310`,
`05-analyze.md:44-48`, `08-doc-sync.md:394`, `09-merge-deploy-test.md:187-193`, `344-349`.

Egyszeri költség: spec-kit 2 terminálparancs + 1 alkotmány-parancs; ale-spec 1 telepítés (4 kérdés) +
a 00 interjúja, **20–35 egyenként feltett kérdés**, próbafutásokkal (access, riport-parancs, Sonar,
sandbox, értesítés).

**Mit jelent ez?** Az ale-spec egy közepes funkcióra 2–3-szor annyi emberi lépést kér, mint a spec-kit
teljes útja, és ebből a `/clear` + parancs páros (19 beírás) tisztán mechanikus. A jóváhagyások egy
része (spec, terv) valódi érték; a mechanikus rész (a `/clear`, a ciklusnév-jóváhagyás, a kérdések
csupasz formája miatti visszakérdezés) csökkenthető anélkül, hogy a bizonyíték sérülne.

---

## 12. Összegző táblázat

| Helyzet | spec-kit | ale-spec | Ki nyer | Átvehető ötlet |
|---|---|---|---|---|
| 1. Első használat | 2 terminál- + 1 chat-parancs, előfeltétel-lista, alkotmány szabad szöveggel | repó-klón + telepítő 4 kérdéssel, 20–35 kérdéses 00-interjú, előfeltétel-lista nincs, a telepítési oldal törő-változás dobozokkal kezd | **spec-kit** | fokozatos 00 („később” értékek), előfeltétel-lista, a dobozok külön oldalra |
| 2. Közepes funkció | 5–11 parancs, korlátos kérdések ajánlással, opcionális teszt, merge nincs | 10 fázis + `/clear`, korlátlan, csupasz kérdések, kötelező teszt, review, kapuk, merge | **minőségben ale-spec, menetben spec-kit** | clarify-formájú kérdés (opció + ajánlás + „ok”), kérdés-limit |
| 3. Kis módosítás | nincs kötelező út; `lean` preset, közösségi TinySpec | quick-flow: 3–4 parancs, 4–6 jóváhagyás, ciklusmappa | **spec-kit** | harmadik, „apró” út egy jóváhagyással |
| 4. Hibajavítás | assess → fix → test, `verified/partial/failed`, URL-bemenet biztonságosan | report-bug → ciklus vagy quick-flow, reprodukáló `[RED]` teszt, felfüggesztés + szinkron | **döntetlen** (gyorsban spec-kit, tartósban ale-spec) | verdikt-hármas, URL-bemenet, „assess” lépés kódírás nélkül |
| 5. Brownfield | külön útmutató: határolt első változás, szabály bizonyítékból | nincs útmutató; doc-sync bootstrap a roadmapból (ami brownfielden nincs) | **spec-kit** | `existing-project.md`, bootstrap a kódból |
| 6. Megszakítás / párhuzam / csapat | `tasks.md` pipák + `feature.json`; párhuzam-szabály nincs; issue-export | státuszmező + commit minden fázisnál, `cycle-status`; egyszálú implementációs sáv; PR-kör, két jóváhagyó | **ale-spec** (a párhuzamban túl szoros) | `PW1` projekt-beállításként, `docs-generated/` script-egyesítés |
| 7. Testreszabás | extension, preset, override, workflow, bundle, hookok | `conventions.md` (erős), `models.json`, hook; sablon-felülírás nincs, újratelepítés felülír | **spec-kit** | `.alespec-overrides/`, „mi a tiéd, mi a kereté” oldal |
| 8. Frissítés | `self upgrade`, manifest-alapú, helyi módosítást véd, `self check` | `git pull` + `--force` + kézi lépések dobozokból, nincs verzió-ellenőrzés, helyi módosítást felülír | **spec-kit** | `upgrade.md`, hash-manifest, `/as-version --check`, `project-setup migrate` |
| 9. Több platform | 41 integráció, multi-install, `switch/use` | 5 platform mért viselkedéssel, Codex/Antigravity kizárja egymást, váltás = újratelepítés | **szélességben spec-kit, mélységben ale-spec** | `generic` platform, vegyes csapat leírása |
| 10. Végeredmény | spec, terv, tasks, kód; teszt opcionális, „Converged” a chatben | commitolt bizonyíték-lánc, review, riportok, élő doksi, beolvasztott ág | **ale-spec** | egyoldalas ciklus-összefoglaló |

---

## 13. A felhasználó szemszögéből a 10 legfontosabb átvehető dolog

| # | Mit | Honnan (spec-kit) | Hova (ale-spec) | Súly | Költség |
|---|---|---|---|---|---|
| 1 | **Kérdés-forma és -limit:** önálló kérdés + „miért számít” + 2–4 opció + indokolt ajánlás + „ok = az ajánlás”; fázisonként legfeljebb ~5 kérdés, a többi alapértelmezés az „Feltételezések” szakaszba | `clarify.md:129-178`, `specify.md:128`, `296-316` | `lang/hu/02-write-spec.md:11-16`, `lang/hu/03a-write-code-plan.md:11-16`, a `01` és a `00` kérdései | nagy | S–M |
| 2 | **Fokozatos projekt-beállítás:** a 00 egy minimális maggal zárul, a Sonar / deploy / értesítés / HTTPS / issue-cél „később” lehet, és az első fogyasztó fázis kéri be | (az alkotmány egysorossága, `README.md:82`) | `00-project-setup.md:45-80`, `146-189` | nagy | M |
| 3 | **„Apró” út a pár soros változáshoz:** nincs ciklusmappa, egy jóváhagyás a diffre, gyors ellenőrzések, méret-őr | `presets/lean`, `agentic-sdlc.md:280` | új skill a `quick-flow` mellé | nagy | M |
| 4 | **Frissítési útmutató + védett frissítés:** `upgrade.md` gyorstáblával, hash-manifest a telepített fájlokra, megállás helyi módosításnál, verzió-ellenőrzés | `docs/upgrade.md:9-16`, `102`, `175-187`, `installation.md:137` | `docs/hu/installation.md:7-11`, `install-helper.py`, `/as-version` | nagy | M–L |
| 5 | **Bevezetés meglévő kódbázisba:** külön oldal (határolt első ciklus, szabály bizonyítékból), és a `docs-generated/` bootstrapja a kódból | `docs/guides/existing-projects.md` | új `docs/hu/existing-project.md`, `08-doc-sync.md:232` | nagy | S (doksi) + M (bootstrap) |
| 6 | **Projekt-szintű felülírás, ami túléli az újratelepítést** (sablonok, `lang/` blokkok) | `customization.md:62-75` | új `.alespec-overrides/`, telepítő | közepes | M |
| 7 | **Könnyebb hibajavítás:** diagnózis kódírás nélkül, `verified/partial/failed` verdikt, „repró nélkül nem verified”, URL-bemenet biztonsági szabályokkal | `extensions/bug/commands/*` | `report-bug.md`, a hibajavító ciklus záró riportja | közepes | M |
| 8 | **Belépő és futó példa:** „mit akarsz csinálni?” tábla a README elején, egy végigvitt példa-projekt (a `demo/` ma üres: `demo/README.md` 0 bájt) | `README.md:24-33`, `docs/quickstart.md` (Taskify) | `README-HU.md:47-75`, `demo/` | közepes | S–M |
| 9 | **Egyoldalas ciklus-összefoglaló** a végén: DoD-pontok bizonyíték-linkkel, nyitott tételek, a három fájl, amit érdemes megnyitni | `converge.md:188-201` | a `07`/`09` záró üzenete, új `cycle-summary.md` | közepes | S |
| 10 | **Párhuzamosság projekt-beállításként:** a `PW1` egyszálúsága kapcsolható, ha a ciklusok nem osztoznak futtatási erőforráson; plusz `generic` platform a nem támogatott ágensekhez | (`integrations.md:439-448`; a spec-kit nem korlátoz) | `shared-hu/parallel-cycles.md:21`, `install-helper.py` | közepes | M–L |

---

## 14. Amit nem érdemes átvenni, és amiben az ale-spec már jobb

- **Opcionális teszt** (`tasks.md:147`): a spec-kit legnagyobb gyengesége a felhasználó szemszögéből is —
  a „Converged” teszt nélkül csak állítás. Az ale-spec kötelező, kód előtt tervezett tesztje megtartandó.
- **Jóváhagyás nélküli fázisváltás:** a spec-kitben semmi nem állítja meg a plant egy rossz spec-en. Az
  ale-spec státusz + commit + PE1 fázishatára a megszakítás-biztonság alapja — a súrlódást a kérdések
  formáján és számán kell csökkenteni, nem a jóváhagyásokon.
- **Az `analyze` csak olvas:** a spec-kitben a felhasználónak kell kézzel javíttatnia a talált
  ellentmondást; az ale-spec önjavító hurka itt kényelmesebb is.
- **Merge a kereten kívül:** a spec-kitben a funkció a `converge` után „lóg”; az ale-spec ciklusvége
  (verzió-lépés, dev-teszt, merge, roadmap-lezárás) valódi felhasználói érték.
- **A `/clear` + új munkamenet:** kényelmetlen, de a hosszú munkamenet degradációja ellen ez működik, és a
  spec-kit is kénytelen kézi szeletelést javasolni rá (`docs/concepts/complex-features.md:3-16`). Inkább
  egyszerűsíteni kell (pl. a platformon, ahol lehet, a következő fázis automatikus indítása friss
  subagent-kontextusban), nem elhagyni.

---

## 15. Korlátok

- A becslés (11. szakasz) a promptokból és a doksi példa-folyamából készült, nem mért munkamenetből.
  Az ale-spec kérdésszáma nincs korlátozva, ezért a felső sáv tapasztalati.
- A spec-kit közösségi bővítményeit (pl. TinySpec, review-bővítmények) nem olvastam végig, csak a
  katalógus-sort; az összevetés a magra és a beépített (`bug`, `assess`, `git`, `lean`) részekre szól.
- A sorszám-hivatkozások a fejlécben megadott állapotra érvényesek.
