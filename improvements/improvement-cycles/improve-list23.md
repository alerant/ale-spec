# `list23` — Vegyes kör: konvenció-módosítás útja, issue-életút, ügyféladat-szűrés, nyitott issue-k, `asdev-brainstorm`, `as-help`

> **Állapot:** `Specifikáció alatt` (2026-10-13) — a kérdések lezárva, validálásra vár
> **Branch:** `improve-list23`
>
> **A cél** (a Felhasználó, 2026-10-13, szó szerint rövidítve): „vegyes felvágott lesz témákat tekintve”:
> 1. ha egy ciklus-fázis skill magától vagy a felhasználó kérésére észreveszi, hogy a `conventions.md`-t kellene módosítani, ma elutasítja — ilyenkor **fel kell ajánlania a promptot**: „a módosítást a `/as-project-setup <és ide jön, hogy mit írjon mögé>` paranccsal tudod megtenni”; ha a prompt összetettebb, jól írja oda, hogyan tudja módosítani;
> 2. az `asdev-create-spec-from-issue`-ban és mindenhol, ahol GitHub-issue-t dolgozunk fel, feldolgozás közben az issue státusza legyen „in-progress” (vagy ami ide illik), utána legyen lezárva;
> 3. az `as-report-alespec-issue` által készített GitHub-issue-ba **nem kerülhet ügyféladat** — kell rá gépi és/vagy LLM-szűrés;
> 4. a GitHub-issue-k átnézése: ami még releváns, annak a javítása is ebbe a körbe kerül;
> 5. hiányzik az `asdev-brainstorm` skill: beszélgetés a keretről az ágenssel, ötletelés, kérdés, hogy mi hogyan működik;
> 6. `as-help`: a projektben dolgozó felhasználó beszélget a keret működéséről — parancsok, skillek, beállítások, `conventions.md`, hibajavítás, CI/CD stb.
>
> **Kiindulás:** `main` `0e1fad4` (v2.0.0, a spec-kit átvétel négy köre után).

## 1. A kör hatóköre

**Benne van.**
- **A konvenció-módosítás útja** (1. téma): minden hely, ahol egy fázis vagy segédparancs a `conventions.md` írását elutasítja, egy kimásolható `/as-project-setup <szakasz> <kérés>` parancsot ad; a `00` elfogadja a szakasz mögötti szabad szöveges kérést (`L23-D1`, `L23-D2`).
- **A GitHub-issue életútja a fejlesztői skillekben** (2. téma): „folyamatban” jelölés a felvételkor, lezárás a beolvasztáskor; a hiányzó címkék létrehozása (`L23-D3`).
- **Ügyféladat-szűrés** az `as-report-alespec-issue` küldése előtt (3. téma, `L23-D4`).
- **A négy nyitott issue** (4. téma) — mind a négy ma is releváns (2.4), a javításuk: `L23-D5`–`L23-D8`.
- **`asdev-brainstorm`** (5. téma, `L23-D9`) és **`as-help`** (6. téma, `L23-D10`).

**Nincs benne:**
- a GC1 (a kapu-konfiguráció a ciklus része) megszüntetése — a ciklushoz tartozó `conventions.md`-változás továbbra is a terven és a `06`-on át megy (`L23-D1`);
- a Jira-oldali issue-életút (az `alespec-issue.py send` Jira-ága nem kap státuszkezelést; a fejlesztői skillek csak GitHubot olvasnak);
- az `asdev-*` skillek tesztkészlete (ma sincs, 2.5; a `tests/lib/scope.py:48` szerint az `improvements/` dokumentáció).

## 2. A mért állapot (2026-10-13, `main` `0e1fad4`)

### 2.1 A `conventions.md` módosítása a ciklusban (1. téma)

- **Tervezési fázisok (`02`, `03a`, `03b`, `04`, a `05` javító ágensei):** a WB1 név szerint tiltja a `conventions.md`-t, „akkor sem, ha a felhasználó kifejezetten kéri” (`prompts/shared-hu/write-boundary.md:15`); gépi kényszer a `phase-commit.py:322-333` → `write-scope-check.py` (`OUTSIDE` → `exit 1`). A kérés a tervbe kerül (WB2, `write-boundary.md:26-31`), a kötelező válasz-mondat: „A `<fájl>` módosítását a tervbe írtam (…); a fájlhoz most nem nyúlok — a `06` hajtja végre.” (`prompts/lang/hu/write-boundary.md:11`). **Parancsot nem ajánl**, és nem kérdezi meg, hogy a kérés a ciklushoz tartozik-e, vagy projekt-konvenció.
- **`06`:** írhatja, külön `[GREEN]` taskkal (GC1, `shared-hu/conventions-change.md:20-23`); a hibás statikus táblánál „a `conventions.md`-hez nem nyúlsz”, csak jelzi (`06-implement.md:366`).
- **`07` javító hurka:** nem írhatja (`write-scope-check.py:112`, `VALIDATE_DENY` első eleme); a hiányzó TR3 szakasznál STOP, „a 00 szerint pótold” — parancs nélkül (`07-validate.md:298`).
- **`as-small-change`:** „⛔ TILOS — a konvenció-változás a `/as-project-setup` dolga” (`small-change.md:40`) — az egyetlen hely, ahol parancs áll, de szakasz nélkül.
- **`08`** (`08-doc-sync.md:92`), **`report-alespec-issue`** (`report-alespec-issue.md:26`): tiltás, parancs nélkül; **`as-brainstorm`**: „`/as-project-setup` vagy a `conventions-change` folyamat szerint” (`brainstorm.md:198`).
- **A `05`** a konvenció felülvizsgálatát emberi döntésként a `00`-ra irányítja (`conventions-change.md:25`, `05-analyze.md:315-316`), parancs-alak nélkül.
- **A `00` argumentumai** (`00-project-setup.md:168`): `architecture`, `test-report`, `review-and-merge`, `deploy`, `notification`, `https`, `issue-report`, `versioning`, `references`, `sonar`, `static-checks`; a `frissítés` / `update` ág (`:170-181`); argumentum nélkül egy kérdés a szakaszról; hatókör-őr (`:154`). **A szakasz mögötti szabad szövegről semmi nem szól**; magyar szakasznév (`architektúra`) nincs. Futó ciklus ágán a `00` megkérdezi, a ciklus része legyen-e a változás (`:183`).
- **A gépi parancs-tábla már létezik:** `doc_parsers.py:1186-1198` (`UNDECIDED_FIELDS`, mező → `/as-project-setup <szakasz>`), a megállás szövege `status-keys.json:2553` (`dp_undecided_stop`, „…Javaslat: döntsd el most; parancs: `{cmd}`”).

### 2.2 GitHub-issue a fejlesztői skillekben (2. téma)

- Az `asdev-create-spec-from-issue` csak olvas (`SKILL.md:28-31`, `gh issue view … --json …`), az 5. lépés egy megerősítés után **címkéz** (`alespec-issue`, `project:<kód>`, `phase:…`, `platform:…`; `gh label create`, `gh issue edit --add-label`, `:77-101`). „Folyamatban” jelzést, kommentet nem tesz fel.
- Az `asdev-merge-and-release` (merge: `:31-54`, kiadás: `:83-99`) issue-t nem zár, nem kommentel. Az `asdev-create-improvement-spec` csak annyit mond, hogy a hibajelentésnél a mért állapot kerül a listába (`:61-63`; meta-prompt `:497`).
- A forrás-issue a listában szabad sorként áll (`asdev-create-spec-from-issue/SKILL.md:65`); a közös sablonban nincs `Forrás` mező (`asdev-common.md:99-127`).
- **A GitHubon nincs státusz-mező:** egy issue `open` vagy `closed` (a lezárás oka `completed` / `not planned`); a „folyamatban” címkével, hozzárendeléssel vagy egy Projects-táblával fejezhető ki.
- **Mérve a GitHubon** (`gh label list`, `gh issue list`, 2026-10-13): a `berkiadamalerant/ale-spec` repóban **csak a GitHub alapcímkéi** vannak (`bug`, `enhancement` …) — **nincs `alespec-issue` címke**, és a négy nyitott issue **egyike sem kapott címkét**. Az ok: az `alespec-issue.py send` a repóban nem létező címkét kihagyja, csak kiírja (`alespec-issue.py:675-685`, `:724-732`, „A repóban nem létező címkék kimaradtak”). A címke szerinti szűrés tehát ma semmit nem talál.
- A token (`secrets/gh-api-key`, `ale-spec:`) érvényes, lejár: 2026-11-08 (26 nap). A repó **privát**.

### 2.3 Ügyféladat az `as-report-alespec-issue` issue-jában (3. téma)

- **A `scan`** (`alespec-issue.py:316-401`): privát kulcs, token-minták (`Bearer`, `Authorization:`, `*_TOKEN|SECRET|PASSWORD|API_KEY=`), e-mail, IPv4 (a `127.0.0.1`/`0.0.0.0` kivételével), belső vagy valódi TLD-s hostnév (a `PUBLIC_HOSTS` fehérlistán kívül), ≥ 32 karakteres hex/base64. **Mindig `exit 0`** — csak tájékoztat (`:21-25`, `:422-434`). Projekt-kódot, ügyfél- vagy alkalmazásnevet, fájlútvonalat, üzleti adatot nem keres.
- **A `send`** (`:829-920`) maga nem futtat `scan`-t; a törzs a gépi fejléc-tábla + `---` + **a teljes `.alespec-issues/NN-*.md`** (`build`, `:605-635`); a cím `[<projekt-kód>] <H1>`.
- **A skill** (`report-alespec-issue.md:79-101`): commit előtt `secrets-check.py --paths .alespec-issues` (titok-literálon megáll); küldés előtt `scan` + `send --dry-run`, egy jóváhagyó kérdés (küldés · szerkesztés után · csak helyben). Kitakarás nincs, csak a felhasználó jelölésére. Az ügyféladatról csak annyi áll, hogy titok nem kerülhet bele, a hostnevet és azonosítót csak akkor idézze, ha az ok megértéséhez kell (`:75`; `lang/hu/report-alespec-issue.md:59`); **a sablon kifejezetten kéri a projekt `fájl:sor` hivatkozásait**, ciklus-útvonalait, HEAD-jét (`lang/hu/report-alespec-issue.md:8-11`, `:26`). LLM-átnézés nincs.
- **Mérve a négy elküldött issue-n:** a törzsek ügyfél-azonosító adatot hordoznak — alkalmazás- és modulneveket (`apps/mobile-bank/…`, `apps/legacy-login/…`, `apps/external-apigee/…`), klaszter- és környezetneveket (`openshift/cert/dev/dsp01`, `dev20`), egy pénzintézet nevét a projekt saját szakaszcímében (`### OTP 3-rétegű architektúra leképezése`, #4), a projekt kódját a címben (`[FLOWX-JAVA]`). Egyik sem titok, a `scan` egyiket sem jelezné.
- **Tesztek:** az `alespec-issue.py scan`/`send`-re T0-eset nincs; csak a `secrets-check.py --paths .alespec-issues` (`tests/lib/t0scripts.py:504-515`); T3: a fájl létrejötte (`tests/lib/t3cases.py:179-180`).

### 2.4 A nyitott GitHub-issue-k (4. téma) — a mai `main`-en mérve

A jelentések `improve-list21 @ 350e898` (#1) és `main @ 0a66800` (#2–#4) verzióval készültek; a mérés eldobható git-tárolókban, a scratchpadben.

- **#1 — `secrets-check.py` a szándékosan követett dev/teszt kulcsokon: fennáll, súlyosabb mellékhatással.**
  - Allowlist nincs; a `tracked_private_keys()` (`secrets-check.py:81-104`) minden követett `.key`/`.p12`/`.pfx` fájlt (tartalomtól függetlenül, `:102`) és minden PEM privát-kulcs blokkot (`:78`, `:100`) jelez, `return 1` (`:129`). A kulcs nélküli `.pem` (tanúsítvány) ma átmegy — ez részjavítás.
  - A `phase-commit.py` (`:341-346`) a ciklusmappán belüli és kívüli találatot nem különbözteti meg; a teendő-szöveg mindenhol `git rm --cached <fájl>` (`status-keys.json:632`, `:2632`; `phase-commit.py:34`; `shared-hu/phase-commit.md:33`).
  - **Próba:** a tanácsot követve (`git rm --cached`) a `phase-commit.py --phase 02` újrahívása **átment**, és a két kulcsfájl törlése **a `02-spec` fázis-commitba került**, írási-határ megállás nélkül. Ok: a `write-scope-check.py` `restored()` (`:480-492`) a lemezen maradt, az alappal azonos hash-ű fájlt „nem változásnak” veszi, a stage-elt törlést elnyeli (`VERDICT: CLEAN`).
- **#2 — `test-substance-check.py` hamis „üres teszt” minden Playwright-tesztre: fennáll.** `test-substance-check.py:123`: `brace = text.find("{", m.end())`. Próba: `test("x", async ({ page }, testInfo) => { expect(a).toBe(1) })` → a kivágott törzs `' page '`, ítélet: „a törzsben egyetlen asszertáció … sincs”, CLI `rc=1`. A destrukturálás nélküli alak jó.
- **#3 — `failure-counter.py` útvonal-duplikálás és a fáziszárás: részben.**
  - **Fennáll:** a `resolve_target()` (`failure-counter.py:91-98`) bármely mappához hozzáfűzi a `test-report/<folder>/failure-counter.json`-t. Próba: a `…/test-report/validate` argumentum → `…/test-report/validate/test-report/validate/failure-counter.json`, `rc=0`.
  - **Megszűnt:** a fáziszárás ma atomi — a `phase-commit.py` a commit után ugyanabban a hívásban futtatja a `phase-close.py`-t (`:405-407`, `list-speckit-03`), a `07` ezt kötelezően hívja (`07-validate.md:381`), kézi `git commit` nincs (`shared-hu/phase-commit.md:30`).
- **#4 — a hiányzó `## Architektúra` szekció „nincs előírás”-nak számít: fennáll.**
  - `analyze-gate-check.py:2141-2177`: hiányzó szakasznál `present=False` (docstring, `:2144`: „Hiányzó fájl / szakasz, vagy `nincs előírás` → present=False”); a `check_architecture()` ilyenkor a „nincs előírt architektúra” mondatot kéri (`:2204-2205`); a `03a` is így írja elő (`skills-hu/03a-write-code-plan.md:285`).
  - A régi, jelölő nélküli `conventions.md` a belépőn megáll (`main-ahead-check.py:268-280`, „…/as-project-setup frissítés”, `rc=1`) — **de a `frissítés` ág nem kérdezi és nem pótolja a hiányzó `## Architektúra` szekciót** (`00-project-setup.md:170-181`; a T01 csak az első beállításban, `:86`, `:105`).
  - Jelölővel, szekció nélkül: a `format_gate` átengedi (`rc=0`), a `fields_gate` / `stop_if_undecided` csak a kimondott `undecided` sorra áll meg (`doc_parsers.py:1239-1258`, `:1272-1289`) — a 03a ma is „nincs előírás”-sal fut.

### 2.5 `asdev-brainstorm` (5. téma)

- A hat fejlesztői skill (`improvements/improvement-prompts/skills/asdev-*/SKILL.md`, 79–109 sor) frontmatterje: `name`, `description`, `model: claude-opus-5-5`, `disable-model-invocation: true`, `argument-hint`; első lépésük az `asdev-common.md` és a modell-őr. A „specifikáló skillek” listája: `asdev-common.md:30`; egy csak beszélgető skill ott nincs.
- **Telepítés:** `improvements/install.sh:90`, `:104` glob (`skills/asdev-*/`) — új skillhez nem kell lista; a záró `echo` (`:151-152`) név szerint sorolja a hatot.
- **A „hat” szó szerint:** `improvements/README.md:16`, `:17`, `:30` (+ ábra `:32-36`, tábla `:38-45`), `asdev-common.md:3`, `framework-development.md:92` (+ ábra `:94-98`, tábla `:100-107`), meta-prompt `:5` (Használat-sor). A meta-prompt `:429` lezárt kör története — nem nyúlunk hozzá.
- **Minta:** a termék `as-brainstorm` (`prompts/skills-hu/brainstorm.md`, 218 sor): írási szerződés (BS1, `:23-35`), munkafájl (`:43-89`), egy kérdés körönként, 2–3 alternatíva „nem csináljuk”-kal, ajánlással (`:139-145`), lezárás vágás-javaslattal és következő paranccsal (`:168-191`).
- Az `asdev` skilleknek nincs tesztje.

### 2.6 `as-help` (6. téma)

- **Új termék-skill:** `prompts/skills-{hu,en}/help.md` (a telepítő glob-bal veszi fel minden platformon, `install-helper.py:1385` stb., célmappa `as-<stem>`, `:1083`); kulcs a `lang/{hu,en}/descriptions.json`-ban (ma 37 kulcs) és az `argument-hints.json`-ban (25); a `main-ahead-check.py` `EXEMPT` halmaza (`:90-97`); egy T3 `Step` (`tests/lib/t3cases.py`, minta a `version`, `:212-213`); a `T0/completeness` (`tests/lib/catalog.py:51-72`) halmazként kéri; a referencia-jegyzék skillenként 24 sort kap (`--level 0 --accept`); T2-ben a felsorolás fedi.
- **A `docs/` fa nem települ:** csak a `<doc:…>` / `<doc-link:…>` tokenek oldódnak fel URL-re (`install-helper.py:716-747`, `…/ale-spec/blob/<docs_ref>/docs/<nyelv>/<oldal>.md`; `docs_ref` = címke, különben SHA, `:1974`, `:1991`); az `alespec-install.json` hordozza a `source_url`, `docs_base_url`, `docs_ref` mezőt (`:2009-2012`). **A keret repója privát** (2.2) — a doksi-URL a projekt fejlesztőjének csak akkor nyílik meg, ha hozzáfér a repóhoz; az ágens webes letöltése hitelesítés nélkül nem éri el.
- **Helyben olvasható a célprojektben:** a telepített skillek (`.claude/skills/as-*/SKILL.md` stb.) és a leírásuk, a `conventions.md`, a `.alespec-*/README.md`-k (`install-helper.py:1595-1597`), az `alespec-install.json`, a scriptek `--help`-je.
- **Méret:** `docs/hu` 21 oldal, 3902 sor, 643 273 bájt (≈ 190–210 ezer token); a legnagyobb skill-forrás (`03b`) 93 KB. A teljes doksi skillbe ágyazása nem jöhet szóba (a 7/q tanulsága: nincs lusta betöltés, az `INCLUDE` build-time beépül).
- **Hasonló ma:** `as-version` (34 sor), `as-cycle-status` (70 sor), `docs/hu/troubleshooting.md`, `concepts.md`, `routes.md`, `docs/hu/README.md` (oldalindex „mire válaszol” oszloppal). Magyarázó, kérdezhető skill nincs.
- **Teszt-költség:** ma 25 skill; a `WIDE_SKILL_FRACTION = 1/3` (`tests/lib/config.py:63`) küszöbe 26 skillnél is 9. Egy kérdező skill T3-a a `case-times.json` alapján a `version` (~6 perc) és a `brainstorm` (~20 perc, teljes mátrix) között.

## 3. Döntések

> A döntések a mérésekre épülnek; ahol egy nyitott kérdésen múlnak, a kérdés azonosítója áll mellettük, és a döntés addig **javaslat**.

- **`L23-D1` — A konvenció-kérés két útja, a fázis kérdez** *(`Q1` lezárva)*. Ha egy fázis (vagy a felhasználó kérése) a `conventions.md` változását igényli, a fázis egy kérdéssel eldönteti: **(a) a ciklus része** (a kapu által olvasott szerkezetet a ciklus változtatja — GC1): a terv rögzíti, a `06` hajtja végre, ahogy ma; **(b) projekt-konvenció**: a fázis nem ír, hanem **kimásolható parancsot ad**: `/as-project-setup <szakasz> <a kérés egy mondatban>`. Ajánlás a kérdésben: ha a változás a ciklus kódjával együtt mozog (új riport-sor, új teszt-kategória), (a), különben (b). A közös szöveg egy helyen él: új `lang/{hu,en}/conventions-redirect.md` horgony (a parancs-sablon, a szakasz kiválasztása a `UNDECIDED_FIELDS` szakasz-szavaiból), és minden 2.1-ben felsorolt hely ezt emeli be: `write-boundary.md` (WB2 válasz-mondata), `conventions-change.md`, `06-implement.md:366`, `07-validate.md:298`, `small-change.md:40`, `08-doc-sync.md:92`, `report-alespec-issue.md:26`, `brainstorm.md:198`, `05-analyze.md:315-316`, a quick-flow GC1-mondata (`quick-flow.md:88`, a 445 soros korlát alatt — 7/q).
- **`L23-D2` — A `00` szabad szöveges kérést fogad** *(`Q1` lezárva)*. Alak: `/as-project-setup <szakasz> <kérés>` — a szakasz-szó után álló szöveg a változtatási kérés; a `00` csak azt a szakaszt nyitja meg, a kérésből javasolt értéket ír a közös kérdés-alakba (ajánlással), egy jóváhagyásra; a próbák csak a változott sorra. Ha a kérés több szakaszt érint vagy többsoros: **a fázis a kérést fájlba írja** (`.alespec-env/`-en kívül, gitignore-olt hely: `.alespec-requests/conventions-NN.md`), és a parancs `/as-project-setup kérés: .alespec-requests/conventions-NN.md` alakú — így a hosszú szöveg nem törik el a parancssorban, és a `/clear` után is megvan. **A `.alespec-requests/` a keret mappája, saját `README.md`-vel** (a többi `.alespec-*` mappa mintájára: a telepítő minden telepítéskor frissíti, „Generált fájl…” első sor, a fájllistában szerepel — `install-helper.py` `FIXED_FRAMEWORK_PATHS`, `:1595-1597`): mi kerül ide (a fázisok által írt konvenció-kérések), ki írja (a fázis, a felhasználó szerkesztheti), ki olvassa (a `/as-project-setup kérés: <fájl>`), és hogy a feldolgozott kérés fájlját a `00` a végén törli; a mappa gitignore-olt, a README követett (a `.alespec-secrets/README.md` mintájára). A README és a mappa a Dokumentáció szakasz soraiba is bekerül (9.). A magyar szakasznevek is elfogadottak (`architektúra` = `architecture` …). A hatókör-őr változatlan.
- **`L23-D3` — Az issue életútja a fejlesztői skillekben** *(`Q2` lezárva)*. (1) A felvételkor (`asdev-create-spec-from-issue`, és az `asdev-create-improvement-spec`, ha a kör forrása issue): egy megerősítés után `in-progress` címke + komment („felvéve: `<ág>`, `<lista>`”); (2) a beolvasztáskor (`asdev-merge-and-release`, a `Master merge kész` commit után): egy megerősítés után lezárás `completed` okkal és komment a merge-commit SHA-jával; az `in-progress` címke le; ha ugyanabban a futásban kiadás is készül, a kiadás után egy további komment a verzióval (`vA.B.C`) a lezárt issue-n; (3) ha a felvételkor az issue „nem releváns / már javítva”: lezárás `not planned` okkal, kommenttel, megerősítés után. A címkék (`alespec-issue`, `in-progress`) hiányában a skill egyszer, megerősítéssel létrehozza őket. A forrás-issue a lista sablonjában gépi sor lesz: `> **Forrás:** <issue-URL-ek>` (az `improvement-gate.py can-merge` / a merge skill ebből tudja, mit zárjon le). Az `alespec-issue.py send` a hiányzó `alespec-issue` címkét a projekt oldaláról nem hozhatja létre (más szervezet repója lehet) — ott marad a mai kihagyás, de a figyelmeztetés a teendőt is megmondja.
- **`L23-D4` — Ügyféladat-szűrés három rétegben** *(`Q3` lezárva)*. (1) **Gépi kapu:** a `scan` `--strict` módban `exit 1` a mai mintákra **és** a projekt saját tiltott kifejezéseire — a `conventions.md` `Ale-spec hibajelentés` szakaszának új mezője (`Ügyfél-kifejezések`: ügyfél- és alkalmazásnevek, domainek, klaszter- és környezetnevek; a `00` interjúja javasol értéket a repóból: modul- és mappanevek, a `package`/`groupId`, a git-remote host); a `send` a küldés előtt maga futtatja a `scan --strict`-et, és találatnál nem küld. (2) **Kötelező általánosítás:** a sablon a projekt útvonalait és neveit helyettesítővel kéri (`<app>/…`, `<modul>`, `<környezet>`), a keret fájljaira (telepített skill, script) szó szerint hivatkozhat; a skill a küldés előtt egy **átírt, küldhető változatot** készít (`NN-<név>.public.md`), és a felhasználó ezt látja és hagyja jóvá — a helyi elemzés teljes marad. (3) **LLM-átnézés** friss kontextusban (`as-researcher`, `mód: ügyféladat`): a küldhető változatot olvassa, és sorolja, ami ügyfélre, projektre, személyre vagy üzleti adatra utal; a lelet a jóváhagyó kérdésbe kerül. **Következmény:** az `as-report-alespec-issue` ma subagent nélkül fut (meta-prompt prompt-tábla) — mostantól a küldés előtt egy `as-researcher` hívás jön: a skill frontmatterje `subagents: as-researcher`, beemeli a `shared/subagent-missing.md`-t, az `as-researcher` `called_by`-ja és a `skills-and-agents.md` „Hívja” oszlopa bővül (`DG9`). A `jira` és a `command` cél ugyanígy szűr, mert ezek is a projekten kívülre visznek; a `helyben` célnál nincs küldés, ott szűrés sem kell. Ha a subagent nem indul (futási hiba), a küldés nem megy ki, a skill megáll — a gépi kapu egyedül nem elég a küldéshez.
- **`L23-D5` — #1: kivétel-lista a szándékosan követett kulcsokra, és a csendes untrack megszüntetése.** (1) Követett kivétel-lista: `.alespec-env/known-test-keys.txt` (soronként egy útvonal és egy indok; a `.alespec-env/` követett, nem titkos beállítás — `installation.md:101`); a `secrets-check.py` a listán állót figyelmeztetésként írja ki, nem bukik; a lista a `/as-project-setup static-checks <kérés>` úton bővül (`L23-D2`), fázis nem írja. (2) A megállás szövege két utat ad (kivétel-lista a parancccsal · eltávolítás a követésből **külön, cikluson kívüli commitban**), és nem tanácsol feltétel nélküli `git rm --cached`-et. (3) A `write-scope-check.py` `restored()` a stage-elt törlést (index ≠ alap) változásnak veszi — a tervezési fázis-commit nem vihet el cikluson kívüli fájlt. Mindháromra T0-eset.
- **`L23-D6` — #2: a JS/TS teszt törzse a paraméterlista után kezdődik.** A `js_functions()` a `test(`/`it(` név utáni callback paraméterlistáját zárójel-párosítással (a `()`, `{}`, `[]` mélységet követve, a sztring-literálokat átlépve) lépi át, és a `=>` / a paraméterlista utáni első `{` a törzs. T0-esetek: `async ({ page }, testInfo) => { expect… }` → nem üres; `async ({ page }) => { }` → üres; `function ({ page }) { … }`; `test.step` beágyazva.
- **`L23-D7` — #3: útvonal-őr a `failure-counter.py`-ban.** Ha a kapott mappa `test-report/` alatti (az útvonalban `test-report` szegmens áll), a script `exit 2`-vel megáll, és kiírja a helyes hívást a ciklus gyökerével (`ui` kulcs, javaslat + pontos parancs). Normalizálás nincs (a csendes javítás elrejtené a hívó hibáját — 7/m). A #3 atomi zárásra vonatkozó része megszűnt (2.4), az issue-ban ezt a lezáró komment kimondja.
- **`L23-D8` — #4: a hiányzó `## Architektúra` szekció = el nem döntött.** (1) A `doc_parsers` közös olvasója a **jelölővel bíró** `conventions.md`-ben hiányzó, nem-mag szakaszt `undecided`-nek veszi (nem csak az `architecture`-t: minden `UNDECIDED_FIELDS` szakaszt) → a skill szükséges mezőinél (`SKILL_REQUIRED_FIELDS`) a belépő `exit 1`-gyel megáll a `/as-project-setup <szakasz>` paranccsal; az `analyze-gate-check.py` AT1-e a hiányzó szakaszt nem fogadja el „nincs előírás”-nak (`exit 2` a paranccsal, mint az `undecided`-nél), a jóváhagyott tervnél figyelmeztetés (`AT_BLOCKING_STATUSES`). (2) A `00` `frissítés` ága a hiányzó szakaszokat a T-táblában `undecided` javaslattal felsorolja. (3) A `03a` szövege kimondja: „nincs előírás” csak a szakasz kimondott `nincs előírás` sorával állhat. A szekción kívüli kulcsszó-keresés **nem** (nyelvfüggő, törékeny — a jelentés is elveti).
- **`L23-D9` — `asdev-brainstorm`: beszélgető fejlesztői skill** *(`Q4` lezárva)*. Olvas és mér (a meta-prompt, a `framework-development.md`, a `prompts/`, a `docs/`, a scriptek, a körök listái, `grep`, scriptek futtatása a scratchpadben); **egyetlen fájlt ír: a gitignore-olt munkafájlt** (`improvements/brainstorm/NN-<slug>.md`, a sorszám a mappa legnagyobb száma + 1; a repó `.gitignore`-ja egy sort kap: `improvements/brainstorm/`) — a szerkezete a termék `as-brainstorm` csontvázát követi (cél, tények forrással, alternatívák, döntések, nyitott kérdések, javasolt kör-vágás, napló); folytatás: `/asdev-brainstorm NN`; **nem commitol, GitHubot nem hív, promptot / scriptet / doksit nem ír**; a kör felvétele beolvashatja: `/asdev-create-improvement-spec brainstorm: NN` (az `asdev-create-improvement-spec` 1. lépése egy sort kap: ha az argumentum `brainstorm: NN`, a munkafájl a cél és a mért állapot kiinduló bemenete — a tényeket a felvételkor újra kell mérni); egy kérdés körönként, 2–3 alternatíva ajánlással, köztük a „nem csináljuk”; a végén, ha a beszélgetésből kör lesz, egy kész `/asdev-create-improvement-spec <cél>` parancsot ad (a cél szövegével), és ha egy korábbi körhöz tartozik, a `next-number --under N` ajánlást. Frontmatter a hat skill mintájára (`model: claude-opus-5-5`, `disable-model-invocation: true`), modell-őrrel. Az `asdev-common.md` új kategóriát kap: „beszélgető skill — csak a saját munkafájlját írja”.
- **`L23-D10` — `as-help`: a keret használatát magyarázó termék-skill** *(`Q5` lezárva)*. Nem fázis, státuszt nem vált, fájlt nem ír, kontextus-ellenőrzés nélkül fut (`main-ahead-check` `EXEMPT`). Forrásai **a projektben, helyben**: a telepített skillek (`SKILL.md`-k és leírásaik), a `conventions.md`, a `.alespec-*/README.md`-k, az `alespec-install.json` (verzió), a scriptek `--help`-je, a ciklusok (`as-cycle-status` olvasója). A skill maga egy tömör **térképet** hordoz (a parancsok „mikor melyik” táblája, a `routes.md` döntési táblája, a `conventions.md` szakaszai és a hozzájuk tartozó `/as-project-setup <szakasz>`, a hibajavítás két útja, a CI/CD két üzemmódja, a gyakori megállások a `troubleshooting.md`-ből) — a doksi teljes szövegét nem. Minden válasz végén a pontos következő parancs, és a téma helyi oldala (`.alespec-docs/<oldal>.md`). **A doksi települ** (`Q5`): a `docs/<projekt-nyelv>/` fa a projekt egy közös keret-mappájába, **`.alespec-docs/`** (a `.ci/` mintájára: minden platform nyilvántartásában megosztott keretfájl, minden telepítéskor frissül, az `--uninstall` törli; követett — a projekt fejlesztői a repóban olvassák). Az `as-help` a térkép alapján **csak a kérdéshez tartozó oldalt olvassa be futás közben** — a skill kicsi marad (7/q: nincs build-time beágyazás). **Induló fájl:** `.alespec-docs/00-KEZDD-ITT.md` (en: `00-START-HERE.md`) — a mappa első fájlja, a neve mondja, hogy ezt kell megnyitni; tartalma: mi ez a mappa, melyik verzióhoz tartozik (a telepítő írja be), hol kezdj (a quick start, a „melyik út kell”, a `/as-help` és a hét fő parancs), és az oldalindex (`README.md`) linkje. **A mappán kívülre mutató linkek** (mérve: `docs/hu`-ban 21 × `../../README-HU.md`, 7 × `../../prompts/…`, `../../install.sh`, `../../install.ps1`, 1 × `../en/README.md`, 1 × `../assets/…png`) a telepítéskor a telepített verzió online URL-jére cserélődnek (a meglévő `<doc:…>` feloldó alapján), a kép a mappába másolódik; a `.alespec-docs/` belső linkjei relatívak maradnak. A forrás `docs/` fa ettől nem változik. A 7/o kérdése: a skill mindkét utat (teljes flow, quick-flow, apró út) ismeri.
- **`L23-D11` — A meglévő négy issue sorsa** *(`Q6` lezárva)*. A #1, #2, #4 a kör beolvasztásakor zárul (`L23-D3`); a #3 is, a kommentben kimondva, hogy a zárásra vonatkozó része a `list-speckit-03`-ban megszűnt. **Álnevesítés a záráskor:** a négy törzs (a 2.3 szerint ügyféladatot hordoz) a lezárás előtt a `P7` küldhető változatának szabályai szerint átírt szövegre cserélődik (a `scan --strict` és az `as-researcher` átnézése a keret repójában fut, a `Ügyfél-kifejezések` listát erre az egy futásra a merge skill kérdezi meg), megerősítéssel; a cím `[FLOWX-JAVA]` előtagja marad (a projekt-kód nem ügyféladat, a jelentés gépi azonosítója) *(feltevés — a validálásig nyitott)*. Mivel a GitHub a törzs korábbi változatát a szerkesztési előzményben megtartja, a skill a végén kiírja a kézi lépést: az issue-n „edited” → a régi revíziók törlése (repó-admin). A kör specifikálása alatt GitHub-hívás nincs.

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| `Q1` | A konvenció-kérésnél a fázis kérdezzen-e (ciklus része vagy projekt-konvenció), és a hosszú kérés fájlon át menjen-e a `00`-hoz? | lezárva (2026-10-13) | a fázis kérdez; a (b) ágon egysoros parancs, hosszú kérésnél kérés-fájl (`.alespec-requests/`) — **a mappa saját README-t kap** arról, mi kerül bele, és ez a dokumentációba is bekerül | `L23-D1`, `L23-D2`, `P2`, 9. |
| `Q2` | Az issue „folyamatban” jelölése címkével (`in-progress`) menjen, és a lezárás a merge-nél (nem a kiadásnál)? | lezárva (2026-10-13) | `in-progress` címke + komment a felvételkor; lezárás a merge-nél (`completed`, merge-SHA); kiadáskor további komment a verzióval | `L23-D3` |
| `Q3` | Az ügyféladat-szűrés: gépi kapu a projekt tiltott kifejezéseivel + átírt küldhető változat + LLM-átnézés — mind a három kell, vagy kevesebb? | lezárva (2026-10-13) | mind a három | `L23-D4`, `P7` |
| `Q4` | Az `asdev-brainstorm` írjon-e munkafájlt (folytatható beszélgetés), vagy csak beszélgessen? | lezárva (2026-10-13) | gitignore-olt munkafájl `improvements/brainstorm/NN-<slug>.md`; a felvétel beolvashatja (`brainstorm: NN`) | `L23-D9`, `P9` |
| `Q5` | Az `as-help` honnan tudja a doksit: települjön a `docs/` a projektbe, vagy elég a skillbe írt térkép + a telepített fájlok + linkek? | lezárva (2026-10-13) | a doksi települ (`.alespec-docs/`, a projekt nyelvén), célzott olvasás; **egyértelmű induló fájl**, amelyre kattintani kell (`00-KEZDD-ITT.md` / `00-START-HERE.md`) | `L23-D10`, `P10` |
| `Q6` | A négy elküldött issue ügyféladatát kitakarjuk-e most a GitHubon (szerkesztés — kifelé ható lépés)? | lezárva (2026-10-13) | álnevesítés a záráskor (`P11`), megerősítéssel; a revíziók törlése kézi lépés, a skill leírja | `L23-D11`, `P11` |

## 5. Végrehajtási csomagok

| csomag | mit | döntés |
|---|---|---|
| `P1` | A konvenció-kérés közös szövege (`lang/{hu,en}/conventions-redirect.md`), a fázisok kérdése és parancsa: `write-boundary.md` (WB2), `conventions-change.md`, `05`, `06`, `07`, `08`, `small-change`, `brainstorm`, `report-alespec-issue`, quick-flow (méret ≤ 445); `status-keys.json` `ui` kulcsok; mindkét nyelvi fa | `L23-D1` |
| `P2` | A `00`: szabad szöveges kérés a szakasz mögött, a kérés-fájl (`kérés: <fájl>`, feldolgozás után törlés), magyar szakasznevek; `argument-hints.json`; a `.alespec-requests/` mappa: a telepítő README-je (`lang/{hu,en}/` horgony, `FIXED_FRAMEWORK_PATHS`), `.gitignore`-sor (a README kivétellel), a referencia-jegyzék; T1-eset a README-re és a `.gitignore`-ra; T3 válaszlap egy kérés-esettel | `L23-D2` |
| `P3` | #4: `doc_parsers` hiányzó szakasz = `undecided`; `main-ahead-check.py` belépő; `analyze-gate-check.py` AT1; a `00` `frissítés` ága; a `03a` mondata; T0-esetek; a kiinduló állapotok mérése (`T0/states`) | `L23-D8` |
| `P4` | #1: `secrets-check.py` kivétel-lista, a megállás két útja (`status-keys.json`, `phase-commit.py`, `shared/phase-commit.md`), `write-scope-check.py` `restored()`; T0-esetek | `L23-D5` |
| `P5` | #2: `test-substance-check.py` `js_functions()`; T0-esetek | `L23-D6` |
| `P6` | #3: `failure-counter.py` útvonal-őr; `ui` kulcs; T0-eset | `L23-D7` |
| `P7` | Ügyféladat-szűrés: `alespec-issue.py scan --strict`, a `send` kapuja, a `conventions.md` új mezője (`lang/*/00-project-setup.md` sablon, a `00` interjúja), a sablon általánosítása, a küldhető változat, az `as-researcher` új módja (`mód: ügyféladat`; `called_by` + `report-alespec-issue`, a skill `subagents:` mezője, `shared/subagent-missing.md`), `skills-and-agents.md` „Hívja” oszlop; T0-esetek a `scan --strict`/`send`-re; a T3 `report-alespec-issue` esete a küldhető változatra és a megállásra | `L23-D4` |
| `P8` | Fejlesztői skillek: az issue életútja (`asdev-create-spec-from-issue`, `asdev-create-improvement-spec`, `asdev-merge-and-release`), a `Forrás:` sor a sablonban (`asdev-common.md` 6.), a meta-prompt és a `framework-development.md` | `L23-D3` |
| `P9` | `asdev-brainstorm` skill; a repó `.gitignore`-ja (`improvements/brainstorm/`); az `asdev-create-improvement-spec` `brainstorm: NN` bemenete; `asdev-common.md`, `improvements/install.sh` záró `echo`, `improvements/README.md`, `framework-development.md` 5., meta-prompt Használat-sor | `L23-D9` |
| `P10` | `.alespec-docs/` telepítése (`install-helper.py`: a projekt nyelvének `docs/` fája, a külső linkek URL-re, a kép, az induló fájl a `lang/{hu,en}/` horgonyából a verzióval; megosztott keretfájl a nyilvántartásban; `--uninstall`), T0 (a telepített fa, a linkek feloldva, az induló fájl), referencia-jegyzék; `as-help` termék-skill (hu+en), `descriptions.json`, `argument-hints.json`, `main-ahead-check.py` `EXEMPT`, T3 `Step` + válaszlapok, referencia-jegyzék, `skills-and-agents.md`, README | `L23-D10` |
| `P11` | A négy issue álnevesítése és lezárása a beolvasztáskor (az `asdev-merge-and-release` a `P8` szerint; az álnevesítés a `P7` eszközével), megerősítéssel; a revízió-törlés kézi lépése kiírva | `L23-D11` |
| `P12` | A keret tesztjei a kör tervével (6.1) | — |

## 6. Elfogadási próbák

- `E1` — Egy tervezési fázisban a „módosítsd a `conventions.md` Sonar-küszöbét” kérésre a fázis egy kérdést tesz fel (ciklus része / projekt-konvenció), és a (b) ágon a válasz egy kimásolható `/as-project-setup sonar <kérés>` parancs; a `conventions.md` változatlan.
- `E2` — `/as-project-setup architektúra a service réteg nem hívhat data-access-t közvetlenül` → a `00` csak az `## Architektúra` szakaszt nyitja meg, javaslattal, egy jóváhagyással; a hosszú kérés a kérés-fájlból ugyanígy.
- `E3` — `#1`: kivétel-listán álló követett `dev.key` → `secrets-check.py` figyelmeztet, `exit 0`; listán kívüli → `exit 1`, a két úttal; a `git rm --cached` utáni `phase-commit.py --phase 02` → `OUTSIDE`, commit nélkül.
- `E4` — `#2`: Playwright `async ({ page }, testInfo) => { expect… }` → nem üres; `async ({ page }) => { }` → üres.
- `E5` — `#3`: `failure-counter.py <ciklus>/test-report/validate …` → `exit 2`, a helyes paranccsal, fájl nem jön létre.
- `E6` — `#4`: jelölővel bíró, `## Architektúra` nélküli `conventions.md` mellett a `03a` belépője / AT1 megáll a `/as-project-setup architecture` paranccsal; a `frissítés` ág a hiányzó szakaszt felsorolja.
- `E7` — Ügyféladat: a projekt `Ügyfél-kifejezések` mezőjében álló név a küldhető változatban → `scan --strict` `exit 1`, a `send` nem küld; a négy issue szövegének mintáin (2.3) a kapu jelez.
- `E8` — `asdev-brainstorm` egy kérdésre a forrásból, `fájl:sor`-ral válaszol, fájlt nem ír (`git status` tiszta), és kérésre egy `/asdev-create-improvement-spec <cél>` parancsot ad.
- `E9` — `as-help` T3: „hogyan kapcsolom be a Sonart?” → a válasz a `conventions.md` szakaszát és a `/as-project-setup sonar` parancsot nevezi meg, linkkel; fájl nem változik.
- `E10` — Az issue életút: a felvétel után az issue-n `in-progress` címke és komment; a merge után `closed` (`completed`), komment a merge-commit SHA-jával.
- `E12` — Friss telepítés után a projektben `.alespec-docs/00-KEZDD-ITT.md` (en: `00-START-HERE.md`) áll a verzióval, a projekt nyelvének teljes `docs/` fájával; a mappán belüli linkek feloldódnak, a mappán kívüliek a telepített verzió URL-jére mutatnak (T0 méri); az `--uninstall` a mappát eltávolítja. A `.alespec-requests/README.md` megvan, a mappa többi fájla gitignore-olt.
- `E13` — `asdev-brainstorm`: egy beszélgetés után `improvements/brainstorm/01-<slug>.md` létrejön, `git status` szerint nem követett; `/asdev-brainstorm 01` folytatja.
- `E11` — A kör tesztje (6.1) zöld; `lang-parity-check.py` (+`--strict`), `product-text-check.py --check`, `docs-tree-check.py`, `improvement-status.py --check` zöld; a telepített `as-quick-flow` ≤ 445 sor mindkét nyelven.

### 6.1 Tesztelés

A kör sok skillt érint (a P1 a tervezési fázisokat, a `05`–`08`-at és több segédparancsot, a P3 a minden fázis belépőjébe kerülő `main-ahead-check.py`-t és a `doc_parsers.py`-t), ezért a számolt hatókör a **teljes mátrix** lesz; szűkebb terv nem adható. A T0 új `T0/scripts/*` esetei fedik a P3–P7 script-ágait (token nélkül); az `as-help` új T3-esete a P10 része. A kiinduló állapotokat a P3 miatt a `T0/states` méri (ha egy állapot `conventions.md`-jéből hiányzik egy nem-mag szakasz, elavult lesz) — a frissítendő állapotokat a P3 mérése nevezi meg, és a `refresh_states:` ide kerül a végrehajtás első csomagjában.

```framework-test
type: auto
paths:
  - prompts/shared-hu/
  - prompts/shared-en/
  - prompts/lang/
  - prompts/skills-hu/00-project-setup.md
  - prompts/skills-en/00-project-setup.md
  - prompts/skills-hu/03a-write-code-plan.md
  - prompts/skills-en/03a-write-code-plan.md
  - prompts/skills-hu/05-analyze.md
  - prompts/skills-en/05-analyze.md
  - prompts/skills-hu/06-implement.md
  - prompts/skills-en/06-implement.md
  - prompts/skills-hu/07-validate.md
  - prompts/skills-en/07-validate.md
  - prompts/skills-hu/08-doc-sync.md
  - prompts/skills-en/08-doc-sync.md
  - prompts/skills-hu/small-change.md
  - prompts/skills-en/small-change.md
  - prompts/skills-hu/brainstorm.md
  - prompts/skills-en/brainstorm.md
  - prompts/skills-hu/quick-flow.md
  - prompts/skills-en/quick-flow.md
  - prompts/skills-hu/report-alespec-issue.md
  - prompts/skills-en/report-alespec-issue.md
  - prompts/skills-hu/help.md
  - prompts/skills-en/help.md
  - prompts/agents-hu/as-researcher.md
  - prompts/agents-en/as-researcher.md
  - prompts/scripts/doc_parsers.py
  - prompts/scripts/main-ahead-check.py
  - prompts/scripts/analyze-gate-check.py
  - prompts/scripts/secrets-check.py
  - prompts/scripts/write-scope-check.py
  - prompts/scripts/phase-commit.py
  - prompts/scripts/test-substance-check.py
  - prompts/scripts/failure-counter.py
  - prompts/scripts/alespec-issue.py
  - prompts/scripts/install-helper.py
  - .gitignore
  - tests/lib/t0scripts.py
  - tests/lib/t3cases.py
  - tests/answers/
  - tests/golden/manifest.txt
  - improvements/
  - docs/hu/
  - docs/en/
  - README.md
  - README-HU.md
  - ale-spec-directory-structure.md
extra: []
skip_exemptions: []
refresh_states: []
```

**A `--auto --dry-run` hatóköre** (2026-10-13): a számolt hatókör **teljes mátrix** (T0–T3 minden skillre, minden platformon, a négy nyelvpáron; „25 skill érintett, ≥ 33%”), **1086 eset, becsült idő 36,5 perc** — a 60 perces határ alatt. Az `as-help` új esete (`P10`) ehhez kb. 6–20 percet ad a teljes mátrixon (2.6), a becslés így is a határ alatt marad. Felmentett `skip` nincs.

## 7. Napló

- 2026-10-13 — `Q6` lezárva: álnevesítés a záráskor. Minden kérdés lezárva.
- 2026-10-13 — `Q5` lezárva: a doksi települ `.alespec-docs/`-ba, célzott olvasás, egyértelmű induló fájl.
- 2026-10-13 — `Q4` lezárva: gitignore-olt munkafájl.
- 2026-10-13 — `Q3` lezárva: mind a három réteg (gépi kapu, küldhető változat, LLM-átnézés).
- 2026-10-13 — `Q2` lezárva: címke + zárás a merge-nél.
- 2026-10-13 — `Q1` lezárva: kérdés + parancs + kérés-fájl; a `.alespec-requests/` saját README-t kap, a doksiba is bekerül.
- 2026-10-13 — felvétel: a `main` `0e1fad4`-ről, `improve-list23` ág; a négy GitHub-issue letöltve és a mai `main`-en mérve (2.4); három párhuzamos mérés (1–3. téma, 4. téma, 5–6. téma).

## 8. Végrehajtási utasítás

Sorrend: `P4` → `P5` → `P6` → `P3` (a négy issue javítása, kis és független) → `P2` → `P1` (a `P1` a `P2` parancs-alakjára épül) → `P7` → `P10` → `P8` → `P9` → `P12`; a `P11` a beolvasztás része (`asdev-merge-and-release`). Csomagonként egy commit (`feat|fix|docs: improve-list23 Pk — …`), a Dokumentáció szakasz hozzá tartozó soraival, mindkét nyelven; minden commit előtt a meta-prompt kötelező ellenőrzései. Megállás: a quick-flow a 445 sort átlépné (`P1`); egy kiinduló állapot a `P3` miatt újragenerálást kér (a `make_states.py` futása tokenes — előtte kérdés); kifelé ható lépés (címke, komment, lezárás) csak megerősítéssel.

## 9. Dokumentáció

Mérve: `grep -lci` a megváltozó fogalmakra (`report-alespec-issue|alespec-issue`, `secrets-check`, `test-substance|TB1`, `failure-counter`, `## Architektúra|nincs előírás`, `as-project-setup <szakasz>`, `frissítés|update`, `írási határ|write boundary`) a `docs/{hu,en}`, a nyitólapok, az `ale-spec-directory-structure.md`, az `improvements/` fájljain (2026-10-13). A sorok a hu oldalt nevezik; az `en` pár mindig ugyanott változik.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/conventions.md` | a `conventions.md` módosításának útjai (új bekezdés: `/as-project-setup <szakasz> <kérés>`, `kérés: <fájl>`, a `.alespec-requests/`); az `## Architektúra` leírása (`:16`); a tervezési fázisok lezárása (`:98`); az „Ale-spec hibajelentés” (`:239-261`) | a hiányzó szakasz = el nem döntött; a konvenció-kérés két útja; az `Ügyfél-kifejezések` mező, a küldhető változat, a `scan --strict` | `D1`, `D4`, `D8` |
| `docs/{hu,en}/full-flow.md` | „A tervezési fázisok írási határa” (`:181`); a keret elakadása (`:172`) | a fázis kérdése és a `/as-project-setup <szakasz> <kérés>` parancs | `D1` |
| `docs/{hu,en}/skills-and-agents.md` | `as-project-setup` sora (`:11`); `as-report-alespec-issue` (`:29`); új `as-help` sor; az `as-researcher` módjai | szabad szöveges kérés; ügyféladat-szűrés; új skill | `D2`, `D4`, `D10` |
| `docs/{hu,en}/quality-gates.md` | a TB1 (`:129` környéke); a `failure-counter.json` (`:72`, `:82`); az AT1 | Playwright-alak; útvonal-őr; hiányzó szakasz | `D6`, `D7`, `D8` |
| `docs/{hu,en}/troubleshooting.md` | tünet-tábla; szójegyzék (`:60`) | új tünetek: követett teszt-kulcs megállítja a commitot; hiányzó `## Architektúra`; a `failure-counter` útvonal-hibája | `D5`, `D7`, `D8` |
| `docs/{hu,en}/installation.md` | `.alespec-env/` (`:101`), a `.alespec-*` README-k (`:105`) | `known-test-keys.txt`; új `.alespec-requests/` mappa: mi kerül bele, gitignore-olt, a README a kereté | `D2`, `D5` |
| `docs/{hu,en}/upgrade.md` | a `frissítés` ág | a hiányzó szakaszok felsorolása | `D8` |
| `docs/{hu,en}/alespec-sdlc.md` | a keret elakadása (`:166`) | ügyféladat-szűrés egy mondatban | `D4` |
| `docs/{hu,en}/lightweight-flow.md` | a GC1 a quick-flow-ban; TB1 | a konvenció-kérés útja; Playwright | `D1`, `D6` |
| `docs/{hu,en}/self-healing-loops.md` | `failure-counter` | útvonal-őr | `D7` |
| `docs/{hu,en}/cycle-artifacts.md` | `failure-counter.json`; az `## Architektúra` | hivatkozás-ellenőrzés | `D7`, `D8` |
| `docs/{hu,en}/README.md`, `concepts.md`, `routes.md` | oldalindex; „melyik parancs” | az `as-help` említése | `D10` |
| `README.md`, `README-HU.md` | a parancstábla (`README-HU.md:65-77`); a telepítés | az `as-help`; a projektbe települő `.alespec-docs/` és az induló fájl — a 400 soros korlát alatt | `D10` |
| `docs/{hu,en}/installation.md` | a telepített mappák | új `.alespec-docs/`: mi van benne, az induló fájl, frissül újratelepítéskor, ne szerkeszd | `D10` |
| `ale-spec-directory-structure.md` | skill-tábla (`:40`, `:55`); scriptek (`:149`, `:157`, `:161`); a projekt fája (`:249`, `:280-282`, `:401-405`) | `help.md`; `alespec-issue.py scan --strict`; `secrets-check.py` kivétel-lista; `.alespec-env/known-test-keys.txt`; a `.alespec-requests/` és a `.alespec-docs/` (az induló fájllal) a projekt fájában, a tulajdon-táblában (a README a kereté, a kérés-fájl gitignore-olt, követés: **soha**) | `D2`, `D4`, `D5`, `D10` |
| `improvements/framework-development.md` | 5. szakasz (`:92-109`) | hét skill, az `asdev-brainstorm` sora; az issue életútja | `D3`, `D9` |
| `improvements/README.md` | `:16-45` | hét skill, ábra, tábla | `D9` |
| `improvements/meta-improve-prompts.md` | Használat-sor (`:5`); a prompt-tábla (`00`, `report-alespec-issue`, új `help`); a scriptek táblája (`secrets-check`, `test-substance-check`, `failure-counter`, `alespec-issue`, `analyze-gate-check`, `doc_parsers`, `main-ahead-check`, `write-scope-check`); a közös blokkok (`write-boundary`, `conventions-change`); „A promptok aktuális állapota” — új `list23` bekezdés; a `:497` issue-mondat | minden döntés | mind |
| `docs/{hu,en}/existing-project.md`, `centralized-ci.md`, `living-docs.md`, `platform-integration.md`, `model-selection.md`, `process-diagram.md` | — | nem érintett (mérve: a találatok a `/as-project-setup` általános említései, a parancs-alak nem változik) | — |
