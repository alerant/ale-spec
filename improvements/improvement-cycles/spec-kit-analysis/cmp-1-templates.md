# spec-kit ↔ ale-spec — 1. rész: a parancs- és artefaktum-sablonok

**Terület:** a spec-kit `templates/` mappája (a `commands/*.md` mind a tíz fájlja, az öt `*-template.md`, a `vscode-settings.json`), a `spec-driven.md`, valamint a `presets/lean` és a `presets/constitution-sync` minden fájlja — mind végigolvasva. Az ale-spec oldalán a megfelelő skillek, ágensek, közös blokkok és projekt-nyelvi sablonok, valamint a tudásbázis (`improvements/meta-improve-prompts.md`, „A workflow felépítése”, „A prompt fájlok”, „Tervezési elvek”).

**Rövidítések az útvonalakban:** `SK` = `/home/adam/tmp/flowx/spec-kit`, `AS` = `/home/adam/repositories/Alerant/ale-spec`. A spec-kit parancsfájljaiban a horog-blokkok (`.specify/extensions.yml`, `before_*`/`after_*`) minden fájlban szóról szóra azonosak (md5-tel ellenőrizve: a `specify`/`clarify`/`plan`/`tasks`/`implement` blokkja bájtra egyezik). Ezeket egyszer, a 2.1-es tételnél tárgyalom.

**A súly és a költség jelölése:** súly = **nagy / közepes / kicsi haszon**; költség = **kicsi** (egy-két sablon vagy blokk, kétnyelvű szerkesztés, nincs új script) · **közepes** (több skill vagy egy új szakasz, esetleg egy kapu-check) · **nagy** (új script vagy telepítő-módosítás, sok skillt érint).

**Megfeleltetés:**

| spec-kit | ale-spec |
|---|---|
| `specify` + `spec-template.md` | `02-write-spec` + a spec-struktúra (`AS/prompts/skills-hu/02-write-spec.md:164-255`) + `shared-hu/quality-check-spec.md` |
| `clarify` | a `02` kérdés-folyamata (`spec-questions.md`, `02-write-spec.md:312-362`) |
| `plan` + `plan-template.md` | `03a-write-code-plan` + `03b-write-test-plan` (egy `plan.md`) |
| `tasks` + `tasks-template.md` | `04-write-tasks` |
| `analyze` | `05-analyze` + `agents-hu/analyzer.md` + `analyzer-exec.md` + `analyze-gate-check.py` |
| `implement` | `06-implement` |
| `checklist` + `checklist-template.md` | a négy `shared-hu/quality-check-*.md` blokk (más a céljuk, lásd 2.3) |
| `constitution` + `constitution-template.md` | `00-project-setup` → `conventions.md`; a módosítás ciklusból: `shared-hu/conventions-change.md` |
| `converge` | nincs külön skill; a legközelebbi a `07-validate` (DoD-join + review + javító hurok) |
| `taskstoissues` | nincs megfelelője |
| `presets/lean` | `as-quick-flow` (de az nem „lean”, lásd 4.4) |
| `presets/constitution-sync` | nincs megfelelője; az ale-spec build-time beégeti a sablonokat |

---

## 1. Mi van jobban megcsinálva a spec-kitben, és hogyan lehetne átvenni?

### 1.1 A kérdés megfogalmazásának minősége: önálló kérdés, „miért számít”, ajánlás indoklással, egy szóval elfogadható — **nagy haszon, kicsi költség**

- **spec-kit:** `SK/templates/commands/clarify.md:141-146` (a fájl saját sorszámai): „Lead with `**Question:**` followed by a full interrogative… NEVER use a topic label, section heading, or requirement id as the question itself” · „add one plain-language »Why it matters« sentence” · „a reader who does not know Spec Kit must be able to answer from the Question line alone”. Ajánlás indoklással: `clarify.md:153-154` (`**Recommended:** Option [X] - <reasoning>`), opció-tábla, és a „yes”/„recommended” válasz elfogadja az ajánlást (`clarify.md:170`). A `specify` hasonlóan: kontextus-idézet + opciók + következmények oszlop (`specify.md:204-221`).
- **ale-spec:** a spec-kérdések sablonja csupasz: `AS/prompts/lang/hu/02-write-spec.md:11-16` — `- [ ] K01 — [kérdés szövege]`, nincs benne opció, ajánlás vagy indok. A plan-kérdéseké ugyanilyen: `AS/prompts/lang/hu/03a-write-code-plan.md:11-16`. **Közben a keret másik két helyén már megvan a jobb alak:** `AS/prompts/lang/hu/questions-tasks.md:14-16` és `AS/prompts/lang/hu/08-doc-sync.md:42-44` (`· (a) … · (b) … · javaslat: (a), mert …`, „`ok` = a javaslat”). A legtöbb kérdést viszont épp a `02` és a `03a` teszi fel — ott hiányzik. A `02-write-spec.md:355` csak annyit mond: „tegyél fel **egyet**”. (A felhasználó saját visszajelzése is ez: döntési kérdés előtt mindig el kell magyarázni, miről szól.)
- **Átvétel:** a `lang/hu/02-write-spec.md#spec-questions-struktura` és a `lang/hu/03a-write-code-plan.md#plan-questions-struktura` horgonyt a `questions-tasks` alakjára kell hozni, kiegészítve egy „miért számít” fél mondattal: `- [ ] K01 — <teljes kérdő mondat>? — Miért számít: <egy mondat a következményről> · (a) … · (b) … · javaslat: (a), mert …`. A `02-write-spec.md:355` és a `03a-write-code-plan.md` „Munkafolyamat” szakaszába (a 156. sortól) kerüljön egy szabály: a kérdés kérdő mondat, nem téma-címke vagy `DoD-NN`; az `ok` válasz a javaslatot fogadja el. Mindkét nyelven (`lang/en/…`), a `lang-parity-check.py` miatt.

### 1.2 A kérdések sorrendje hatás szerint, és egy kimondott kérdés-keret — **közepes haszon, kicsi költség**

- **spec-kit:** `clarify.md:128-137` — legfeljebb 5 kérdés, „Only include questions whose answers materially impact architecture, data modeling, task decomposition, test design…”, és (Impact × Uncertainty) alapján választ. A `specify.md:129` sorrendje: „scope > security/privacy > user experience > technical details”. Ha a keret elfogy, a maradékot nyíltan „Deferred”-ként jelöli (`clarify.md:236`).
- **ale-spec:** a `02-write-spec.md:314-327` tíz kategóriája „iránymutatás, nem kötelezettség”, sorrend vagy prioritás nélkül. A kérdések addig jönnek, amíg van `[ ]` (`02-write-spec.md:355-358`). Kérdés-plafon nincs; ez szándékos (az ale-spec inkább kérdez, mint feltételez), de a **sorrend** hiánya miatt egy fontos kérdés a tizedik helyre is kerülhet egy fáradt felhasználónál.
- **Átvétel:** plafon nem kell, sorrend igen. A `02-write-spec.md` „Iterációs szabályok” 1. pontjába (`:355`) kerüljön egy mondat: a nyitott kérdések közül a legnagyobb hatásút kérdezd először (hatókör > biztonság > viselkedés/UX > technikai részlet), az alacsony hatásút pedig javasolt alapértékkel ajánld fel (lásd 1.3).

### 1.3 Feltevések kimondott szakasza alapértékekkel — **közepes haszon, kicsi költség**

- **spec-kit:** `SK/templates/spec-template.md:120-131` (`## Assumptions`), és a `specify.md:297-316` „Make informed guesses… Document assumptions”, példákkal arra, mire NEM kell rákérdezni (adatmegőrzés, teljesítmény, hibakezelés, auth-mód).
- **ale-spec:** a feltevések a `## <sec:risks>` egyetlen mondatába vannak zsúfolva (`02-write-spec.md:231-233`: „Milyen feltételezéseken alapul a spec?”). Közben a minőségkapu kifejezetten tiltja a magától kitöltést: `quality-check-spec.md:34` („Ha egy hibaág nincs specifikálva, ne töltsd ki magad — jelezd nyitott kérdésként”). Ez helyes elv, de minden apróság külön kérdéskört jelent.
- **Átvétel:** nem a spec-kit „találgass” elve kell, hanem a köztes út. Új szakasz a spec-sablonba (`02-write-spec.md:164-255`, a `## <sec:risks>` előtt): `## Feltevések (jóváhagyandó)` — minden sor egy `FT-NN` alapérték, amit a modell javasol, és amit a felhasználó **egy kérdésben, tételesen** fogad el vagy vet el. Ezzel a kis tétek nem esznek el egy-egy kérdéskört, és a hallgatás sem válik feltevéssé. Kapu nem kell hozzá.

### 1.4 A „ne maradjon elavult, ellentmondó szöveg” szabály a válasz bedolgozásakor — **kicsi haszon, kicsi költség**

- **spec-kit:** `clarify.md:194` — „If the clarification invalidates an earlier ambiguous statement, replace that statement instead of duplicating; leave no obsolete contradictory text”; terminológiai ütközésnél egységesítés, egyszeri `(formerly referred to as "X")` jelöléssel (`clarify.md:193`).
- **ale-spec:** a `02-write-spec.md:356` csak annyi: „vezessük át a döntést a `spec.md` megfelelő szekciójába”. Az elavult mondat törlésére nincs szabály (grep: az „ellentmond” szó a 02-ben nem fordul elő ebben az értelemben). A `05` analyzer `MK2`-je később megfogja (`agents-hu/analyzer.md:122`), de az egy javító kört jelent.
- **Átvétel:** egy mondat a `02-write-spec.md:356`-ba és a `03a` „Munkafolyamat” megfelelő pontjába.

### 1.5 Egyszerűség-kapu és indokolt bonyolultság („Complexity Tracking”) a tervben — **közepes haszon, közepes költség**

- **spec-kit:** `SK/templates/plan-template.md:39-43` (Constitution Check kapu, Phase 0 előtt és Phase 1 után újra) és `:106-113`: `| Violation | Why Needed | Simpler Alternative Rejected Because |`. A `SK/templates/commands/plan.md:69` ERROR-t kér indokolatlan sértésre.
- **ale-spec:** a terv a döntés indokát egy mondatban kéri (`AS/prompts/skills-hu/03a-write-code-plan.md:482-484`: „Hol van választási lehetőség, és melyiket választjuk, miért?”); az elvetett, egyszerűbb alternatívát semmi nem kéri. Az architektúrát a `AT1`/`AT2` kapu méri (rétegtábla, `Réteg:` mező), de a réteghatártól való **szándékos** eltérésnek nincs helye: vagy sértés, vagy nem. A reviewer kód-szinten nézi a „túl bonyolult függvényeket” (`shared-hu/review-checklist.md:9`), terv-szinten senki.
- **Átvétel:** a `03a` `<sec:risks_and_decisions>` szakasza kapjon egy kötelező táblát: `Döntés | Választott megoldás | Elvetett egyszerűbb alternatíva | Miért nem elég`, és egy sort minden olyan `[P-…]`-hoz, amely új réteget, absztrakciót, függőséget vagy a `conventions.md` architektúrájától eltérő hívást vezet be. A `shared-hu/quality-check-plan-code.md`-be egy pont; később, ha bevált, egy `analyze-gate-check.py` check (a tábla megléte, ha a `<sec:new_dependencies>` nem üres).

### 1.6 Kutatási döntésnapló a tervhez: döntés · indok · mérlegelt alternatívák — **közepes haszon, közepes költség**

- **spec-kit:** `SK/templates/commands/plan.md:114-138` — minden „NEEDS CLARIFICATION”-ből és technológia-választásból kutatási feladat lesz, a kimenet `research.md`: „Decision / Rationale / Alternatives considered”.
- **ale-spec:** a `researcher` ágens csak a **kódbázist** látja (`AS/prompts/agents-hu/researcher.md:20`: `tools: ["Read", "Grep", "Glob"]`, `:26` „kódbázis- és dokumentáció-kutató”). Külső kutatás (könyvtár-kompatibilitás, verzió, ismert hiba) nincs, és a technológiai döntés indoklása nem kap saját szerkezetet. A spec csak jelez: „Technológiai alapdöntések tisztázandók a plan fázisban.” (`02-write-spec.md:190`).
- **Átvétel:** (a) a `03a` sablonjában a 02 jelzésére („Technológiai alapdöntések tisztázandók”) kötelező döntés-blokk `Döntés / Indok / Mérlegelt alternatívák` alakban, a `<sec:risks_and_decisions>` alatt; (b) opcionálisan a `researcher` egy „Mód C”-t kap webes eszközzel (platformfüggő — a telepítőnek kell tudnia, melyik platformon van ilyen eszköz; ezért a költség közepes).

### 1.7 Terminológiai sodródás mint analízis-kategória — **kicsi–közepes haszon, kicsi költség**

- **spec-kit:** `SK/templates/commands/analyze.md:148` („Terminology drift (same concept named differently across files)”), és a clarify taxonómiájában külön kategória (`clarify.md:112-114`: „Canonical glossary terms / Avoided synonyms”).
- **ale-spec:** az `analyzer` kategóriái (`AS/prompts/agents-hu/analyzer.md:86-103`) között nincs; grep a `terminol|szinonim|glossz|szójegyz` mintára a skillekben és az ágensekben egyetlen, nem idevágó találatot ad (`08-doc-sync.md:101`). Az `MK2` csak az eltérő **értéket** fogja meg, az eltérő **nevet** ugyanarra a fogalomra nem.
- **Átvétel:** az `analyzer.md` 2. kategóriájába (ambiguitás, `:88`) egy pont: ugyanaz a fogalom két néven a spec/plan/tasks között → `<status:suggested>`, célfázis 02/03. Nem `Must fix`, mert nincs mögötte eltérő érték.

### 1.8 A spec ambiguitás-taxonómiájának hiányzó tételei — **kicsi haszon, kicsi költség**

- **spec-kit:** `clarify.md:72-123` — többek között: azonosság és egyediség szabályai, állapotátmenetek, adatmennyiség/skála, üres/betöltő állapotok, akadálymentesség és lokalizáció, megbízhatóság és helyreállás, rate limiting, egyidejű szerkesztés ütközése, elvetett alternatívák, mennyiség nélküli jelzők („robust”, „intuitive”).
- **ale-spec:** `02-write-spec.md:316-325` tíz kategóriája ezek felét lefedi (a teljesítmény, a biztonság, a hibakezelés nagyon alaposan, a TLS-kérdésekkel együtt), de az **állapotátmenetek**, az **egyediség/idempotencia**, a **skála** és a **konkurens módosítás** nincs benne. (A konkurencia példaként szerepel a TD7-ben, `02-write-spec.md:208`, de nem kategóriaként.)
- **Átvétel:** a „2. Adatmodell” pont példái közé az egyediség és az állapotátmenet, a „7. Hibakezelés” mellé a konkurens módosítás és a terhelési korlát. Egy-egy fél mondat, mindkét nyelven.

### 1.9 A tervezési parancs hatókör-őre a projekt-beállításban („Scope Guard”) — **kicsi haszon, kicsi költség**

- **spec-kit:** `SK/templates/commands/constitution.md:21-38` — a bemenetet szétválasztja „alkotmány-tartalomra” és „nem-irányítási szándékra”; az utóbbit nem hajtja végre, hanem `Next Actions` alatt a megfelelő parancsra irányítja. A `lean` preset is átvette (`SK/presets/lean/commands/speckit.constitution.md:11-27`).
- **ale-spec:** a `02`–`04` írási határa nagyon erős (`shared-hu/write-boundary.md`, WB1–WB3, `write-scope-check.py`), a `00`-nak viszont nincs ilyen őre: ha a felhasználó a projekt-beállításba „és csináld meg a login-végpontot is”-t ír, a skill nem mondja ki, hogy ez nem az ő dolga.
- **Átvétel:** a `00-project-setup.md` „Feladatod” szakaszába (a 41. sor környéke) egy bekezdés: a nem konvenció-jellegű kérést nem hajtja végre, hanem a záró üzenetben a `/as-add-cycles` vagy `/as-quick-flow` parancsra irányítja.

---

## 2. Milyen funkció van a spec-kitben, ami az ale-spec-ben nincs?

### 2.1 Általános bővítési horgok minden fázis előtt és után (`before_*` / `after_*`) — **közepes haszon, nagy költség**

- **spec-kit:** minden parancs elején és végén (`SK/templates/commands/specify.md:21-54` és `:236-268`, a többi fájlban azonos blokk): a `.specify/extensions.yml` `hooks.before_specify` / `after_specify` kulcsai, `optional` (felajánlja) és kötelező (`EXECUTE_COMMAND:`, le is futtatja és megvárja) horgokkal; a hibás YAML-t nem nyeli le csendben (`specify.md:26`). Ezen fut a branch-nyitás is (`specify.md:74-78`).
- **ale-spec:** egyetlen projekt-horog van, a próba-telepítésé: `AS/prompts/lang/hu/hooks-readme.md` (`.alespec-hooks/sandbox.sh`, `down`/`up`/`smoke`/`diag`). Általános fázis-horog (például „a spec lezárása után frissítsd a Jira-jegyet”, „a merge után indítsd a belső release-folyamatot”) nincs; grep a `hooks` szóra a skillekben csak a sandboxot találja.
- **Átvétel, ha kell:** egy `shared-hu/phase-hooks.md` blokk, amelyet a `context-check.md` (belépés) és a `phase-commit.md` (lezárás) emel be; a horgok listája a `conventions.md` új szakaszában (`## Fázis-horgok`, fázis · mikor · parancs · kötelező-e), a futtatást egy kis script végzi a kilépő kód alapján (az ale-spec elve: script dönt, nem LLM). Csak akkor érdemes, ha van konkrét szervezeti igény — enélkül a karbantartása többe kerül, mint amennyit hoz.

### 2.2 Sablon-felülírás projektenként (preset-verem, `wrap` stratégia) — **közepes haszon (szervezeti szinten nagy), nagy költség**

- **spec-kit:** a parancs a sablont „a preset/sablon-feloldási vermen át” veszi (`specify.md:96`, `constitution.md` 1. lépése: „project overrides, composing preset layers, and extension layers before the core template fallback”). Egy preset a teljes parancsot lecserélheti (`SK/presets/lean/preset.yml:17-45`, `replaces:`), vagy körbecsomagolhatja (`SK/presets/constitution-sync/commands/speckit.constitution.md:10`, `{CORE_TEMPLATE}` + saját kiegészítés). A `constitution-sync/README.md:19-29` meg is indokolja: egy központi csapat verziózott presetként adhatja ki a szervezeti szabályt sok repóba.
- **ale-spec:** a sablonok build-time, a telepítéskor égnek be (`AS/prompts/scripts/install-helper.py`, INCLUDE és token-feloldás); projekt-szintű felülírás nincs (grep az `override` szóra a telepítőben csak a modell-beállítást találja, `install-helper.py:114-129`). Ha egy cég saját spec-szakaszt akar (például adatvédelmi hatásvizsgálat), forkolnia kell a keretet.
- **Átvétel, ha kell:** a telepítő a `prompts/lang/<L>/*.md` horgonyait egy projekt-oldali `.alespec-overrides/lang/<L>/<fájl>.md#<horgony>` fájlból is feloldhatná (ha létezik, az nyer). A horgony-rendszer már megvan, ezért ez kezelhető bővítés, de a kapuk (`analyze-gate-check.py` szekciónevei) miatt csak az **artefaktum-prózára** biztonságos, a gép által olvasott szerkezetre nem.

### 2.3 Igény szerinti, szakterületi „követelmény-unit-teszt” checklist — **közepes haszon, közepes költség**

- **spec-kit:** `SK/templates/commands/checklist.md:9-37` — a checklist a **követelmények írásának** unit-tesztje, nem az implementációé („Is 'prominent display' quantified…?”); szakterületenként külön fájl (`ux.md`, `security.md`, `api.md`, `performance.md`, `:266-272`), legalább 80% nyomkövethető hivatkozással (`:225-227`), tiltott „Verify/Test/Confirm” mintákkal (`:242-248`), és a jelölőnégyzet a reviewer-é, nem az ágensé (`:30-37`, `SK/templates/checklist-template.md:8-9`). Az `implement` kapuként olvassa: nyitott tételnél megáll és rákérdez (`implement.md:56-88`).
- **ale-spec:** a négy `quality-check-*` blokk **rögzített** lista, és azt a fázis maga futtatja le önellenőrzésként (`AS/prompts/shared-hu/quality-check-spec.md:8-68`). Ezek konkrétabbak és keményebbek, mint a spec-kit checklistjei (lásd 5.), de **nincs** mód arra, hogy egy reviewer vagy biztonsági felelős a saját szempontjaiból generált, a ciklushoz igazított listát kapjon, és azt ő pipálja ki.
- **Átvétel, ha kell:** egy új, nem-fázis segédparancs (`as-requirements-checklist <terület>`) a `02` után, a spec-kit szabályaival (kérdés-alak, `[Gap]`/`[Ambiguity]` jelölés, `DoD-NN` / szekció-hivatkozás), kimenet: `specs/cycle-NN-…/checklists/<terület>.md`. Ha a `05` vagy a `06` belépője olvassa (nyitott tétel → kérdés, nem STOP), akkor a skill-szöveg mellett két belépő-szakasz is módosul.

### 2.4 Utólagos „konvergencia” a kód és a szándék között (`converge`) — **kicsi–közepes haszon, közepes költség**

- **spec-kit:** `SK/templates/commands/converge.md` (a fájl saját sorszámai): a spec/plan/tasks a szándék egyetlen forrása, a kódot ehhez méri (`:57-66`), **csak hozzáfűz** egy `## Phase N: Convergence` szakaszt a `tasks.md` végére (`:73-83`), és ha nincs rés, a fájl bájtra változatlan marad (`:82-83`). Négy rés-típus: `missing` / `partial` / `contradicts` / `unrequested` (`:156-163`). „completion claims are not evidence” (`:147-149`): a kipipált taskot is újraellenőrzi.
- **ale-spec:** külön ilyen lépés nincs. A `07` lényegesen erősebb azon a ponton, amit mér (lefuttatja a teszteket, `dod-check.py` joinol, `contract-guard.py`, javító hurok), de **csak a `DoD-NN`-ekre** joinol; a spec `<sec:components_behavior>` olyan követelménye, amely nem kapott `DoD-NN`-t, a kód szintjén csak a reviewer általános „Spec eltérés” pontján múlik (`AS/prompts/shared-hu/review-checklist.md:11`). Terv-szinten az analyzer rákérdez a DoD-on túli követelményekre (`agents-hu/analyzer.md:102`), kód-szinten senki. Az `unrequested` megfelelője megvan (`review-checklist.md:10`, scope creep).
- **Átvétel:** nem külön skill, hanem egy pont a `review-checklist.md`-be: a spec `<sec:components_behavior>` minden olyan viselkedési állítására, amelynek nincs `DoD-NN`-je, a reviewer mondja meg, megvalósult-e (`missing`/`partial`/`contradicts`). A `converge` hozzáfűző modellje az ale-spec drift-modelljével (`shared-hu/drift.md`) ütközne — azt ne vegyük át.

### 2.5 Taskok exportja issue-követőbe (`taskstoissues`) — **kicsi haszon, közepes költség**

- **spec-kit:** `SK/templates/commands/taskstoissues.md:61-81` — a `tasks.md` taskjaiból GitHub-issue, duplikáció-szűréssel (`\bT\d{3,}\b` a meglévő issue-címekben, `:75`), és csak a remote repójába (`:80-81`). Maga a spec-kit is elavultnak jelöli, és egy bővítménybe tolja (`:10-16`).
- **ale-spec:** nincs (a Jira/GitHub-továbbítás csak a keret saját hibájára létezik: `as-report-alespec-issue`, `alespec-issue.py send`). A `04-write-tasks.md`-ben a „jira” szó csak a branch-elnevezésnél fordul elő.
- **Megjegyzés:** ha lesz fázis-horog (2.1), ez egy `after_04` horogként olcsón megoldható; önálló skillnek nem érdemes.

### 2.6 A „karcsú” út: sablon nélküli, ötparancsos minimum (`presets/lean`) — **kicsi haszon, kicsi költség**

- **spec-kit:** `SK/presets/lean/commands/*.md` — 19–33 soros parancsok, sablon és kapu nélkül.
- **ale-spec:** a legkisebb út az `as-quick-flow` (`AS/prompts/skills-hu/quick-flow.md`, 303 sor + a kötelező `as-validate-quick-flow`, 304 sor). Ez nem karcsú, hanem „kisebb nagy flow”.
- **Megjegyzés:** az ale-spec célja (következetes, tesztelt minőség, kapukkal) miatt egy kapu nélküli út ellentmondana az alapelveknek; nem javaslom. Csak a különbség rögzítése miatt szerepel itt.

### 2.7 Az aktív ciklus mentése fájlba (`.specify/feature.json`) — **kicsi haszon, kicsi költség**

- **spec-kit:** `specify.md:99-106` — a feloldott mappát `.specify/feature.json`-ba írja, hogy a későbbi parancsok a branch nevétől függetlenül megtalálják.
- **ale-spec:** minden fázis elején ciklus-beazonosítás: ha nincs megadva, „a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre” (például `02-write-spec.md:43`, `04-write-tasks.md:41`, `06-implement.md:45`). A `phase-close.py` a következő parancsba beleírja a ciklust (`lang/hu/02-write-spec.md:35`), így a normál úton ez nem gond; párhuzamos ciklusoknál (worktree) viszont a „legfrissebb mappa” rossz tipp lehet.
- **Átvétel:** a „legfrissebb” helyett a jelenlegi branch nevéből levezetett ciklus legyen az első javaslat (a `conventions.md` branch-elnevezése alapján). Egy mondat a `lang/hu/common.md#ciklus-beazonositas` horgonyban.

---

## 3. Mi van az ale-spec-ben rosszul megcsinálva a spec-kithez képest?

### 3.1 A kérdés-sablonok következetlenek — a legtöbb kérdést feltevő fázisban a leggyengébb alak — **nagy haszon, kicsi költség**

Részletesen az 1.1-ben. A tény: négy kérdés-nyilvántartó van, kettő (`tasks`, `doc-sync`) opcióval és ajánlással (`lang/hu/questions-tasks.md:14-16`, `lang/hu/08-doc-sync.md:42-44`), kettő (`spec`, `plan`) csupaszon (`lang/hu/02-write-spec.md:11-16`, `lang/hu/03a-write-code-plan.md:11-16`). Ez nem tervezési döntés, hanem egy félbemaradt egységesítés: a `quality-check` blokkokban a `list20.5` már hivatkozik „a kérdés-sablonra („válaszként elég a sorszám; `ok` = a javaslat”)” (`meta-improve-prompts.md:215`), de a `02`/`03a` sablonja nem követte.

### 3.2 A spec nem tesz különbséget a viselkedési követelmény és az elfogadási feltétel között — nincs stabil azonosítójú követelménylista — **közepes haszon, közepes költség**

- **spec-kit:** `spec-template.md:88-99` — `FR-001`… funkcionális követelmények, külön `SC-001`… mérhető sikerkritériumok (`:106-118`); az `analyze` mindkettőre stabil kulccsal épít leltárt (`analyze.md:110`), a `converge` szintén (`converge.md:137-139`).
- **ale-spec:** a spec egyetlen azonosított egysége a `DoD-NN` (`02-write-spec.md:247-259`). A `<sec:components_behavior>` szabad próza (`:184-192`) — a benne álló követelmény csak akkor követhető a teljes láncon (`DoD → [P-…] → task → bizonyíték`), ha valaki DoD-pontot írt hozzá. Az analyzer ezt a rést maga is látja és külön kérdésként kezeli (`agents-hu/analyzer.md:102`: „A spec … tartalmazhat olyan követelményt, amely nem kapott `DoD-NN`-t — a lefedettségi blokk ezeket nem látja”) — vagyis a keret egy **ismert vakfoltot** LLM-ítéletre bíz, holott a saját elve (7/i: „a kötelező szekció csak akkor kötelező, ha a HIÁNYA is mérhető”) épp az ellenkezőjét mondja.
- **Javítás:** nem kell `FR-NNN` mellé. Elég, ha a `<sec:components_behavior>` minden normatív állítása (végpont-viselkedés, hibaág) hivatkozik egy `DoD-NN`-re, vagy kimondja, miért nincs (például: „a 4. pont következménye”). A `quality-check-spec.md` kap egy pontot, később egy `analyze-gate-check.py` check (normatív mondat → `DoD-NN` hivatkozás) mérheti.

### 3.3 Nincs kimondott helye a nem-funkcionális célértékeknek — **kicsi–közepes haszon, kicsi költség**

- **spec-kit:** `SK/templates/spec-template.md:106-118` (mérhető, technológiafüggetlen kimenetek), `specify.md:318-339` (jó és rossz példákkal: „Users see results instantly” vs. „API response time is under 200ms”).
- **ale-spec:** a teljesítmény csak kérdés-kategória (`02-write-spec.md:319`); ha a válasz egy célérték, nincs neki szakasza, csak a DoD (ahol elveszik a funkcionális pontok között) vagy a kockázat. A kód-szintű sikerkritériumot (latencia, áteresztőképesség) a `03b` nem is tudja forgatókönyvvé tenni, ha a spec nem nevezte meg.
- **Javítás:** a spec-sablonban (`02-write-spec.md:164-255`) egy opcionális `## Nem-funkcionális célértékek` szakasz, `DoD-NN` hivatkozással; ha nincs ilyen, kimondott „nincs” sor (az ale-spec saját 7/u elve szerint).

### 3.4 A spec-minőségellenőrzés eredménye nem marad meg — **kicsi haszon, kicsi költség**

- **spec-kit:** a `specify` a minőségellenőrzést fájlba írja (`checklists/requirements.md`, `specify.md:144-234`), a `clarify` minden kör után újraértékeli, és jelenti, mi lett jó és mi romlott el („12/16 → 15/16”, `clarify.md:209-227`).
- **ale-spec:** a spec minőségellenőrzése a fázison belül fut, nyoma csak a státusz és a felhasználó megerősítése (`02-write-spec.md:351`, `:359-360`). A plan lezáró kapujának van nyoma (`<field:f_gate>`, 7/j), a spec-nek nincs; így utólag nem dönthető el, a spec mely pontjait ellenőrizte a modell, és melyeket ugrotta át.
- **Javítás:** a `spec.md` fejlécébe egy `Kapu:` sor a `--temp-only` kimenetéből (ahogy a `03` `GS2`-je), és a záró üzenetben a minőségellenőrzés tételes pipa-listája. Fájl nem kell.

### 3.5 A kérdés-folyamatnak nincs kimondott „elég volt” feltétele — **kicsi haszon, kicsi költség**

- **spec-kit:** a felhasználó bármikor lezárhatja („done”, „no more”, `clarify.md:174-177`); ha nincs érdemi kérdés, ezt egy mondatban kimondja és továbbenged (`clarify.md:230`).
- **ale-spec:** `02-write-spec.md:358` „Addig iterálj, amíg minden kérdés `[x]`” — korai lezárásra nincs út. A felhasználó persze mondhatja, hogy „a maradékra a javaslat jó”, de ezt a sablon nem ismeri, mert ajánlás sincs (3.1).
- **Javítás:** az 1.1 átvételével együtt egy mondat: „`mind ok` = minden nyitott kérdésre a javaslat”.

---

## 4. Miben sokkal jobb a spec-kit?

Őszintén: **sablon-tartalomban kevés dologban**. Az ale-spec a minőség, a mérés és a megszakítás-tűrés terén nagyságrenddel mélyebb. A spec-kit ott jobb, ahol az ale-spec-nek nem volt célja: hordozhatóság, bővíthetőség, egyszerűség, a felhasználó ideje.

### 4.1 Kiterjeszthetőség és szervezeti testreszabás — **nagy különbség**

A preset-verem (`replaces:`, `wrap` + `{CORE_TEMPLATE}`), a bővítmény-horgok és a futásidejű sablon-feloldás (2.1, 2.2) együtt azt jelenti, hogy a spec-kitet egy központi csapat a forrás forkolása nélkül igazíthatja a szervezethez, és ezt verziózottan adhatja ki. A `constitution-sync/README.md:69-96` ráadásul őszintén leírja a beégetés (materializáció) és a futásidejű feloldás közti kompromisszumot — ez a fajta tervezési dokumentáció egy felhasználónak szól, és jó minta. Az ale-spec-ben minden testreszabás a keret forrásának módosítását jelenti.

### 4.2 Belépési küszöb és a felhasználó ideje — **nagy különbség**

A spec-kit `specify` parancsa 345 sor, ebből kb. 90 a horog-ismétlés; a `lean` presettel 23 sor. Kérdésből legfeljebb 3 + 5 (`specify.md:128`, `clarify.md:128`), ajánlással, egy betűvel megválaszolhatóan. Az ale-spec `02` skillje 414 sor + 6 beemelt közös blokk + a projekt-nyelvi sablon; egy ciklus a `02`–`05` alatt kérdés-plafon nélkül kérdez, csupasz kérdés-alakkal (3.1). A szigor megéri, de az ale-spec a felhasználó idejét olcsóbbnak kezeli, mint a modellét — és ez a kérdések alakján javítható úgy, hogy a szigor megmarad.

### 4.3 A kérdés mint UX-termék — **közepes különbség**

`clarify.md:141-170`: a kérdés-írás minőségi szabályai (önálló kérdő mondat, „miért számít”, ajánlás indokkal, egy szavas elfogadás, nem fedi fel előre a következő kérdéseket, a válasz után azonnal fájlba ír). Az ale-spec ezt a négy kérdés-nyilvántartójának kettőjében sem követi következetesen (3.1).

### 4.4 Ügynök-függetlenség a sablon szintjén — **közepes különbség**

A spec-kit parancsai `__SPECKIT_COMMAND_X__` helyőrzőkkel és `{SCRIPT}` alakkal (sh / ps / py változat a frontmatterben, például `clarify.md:6-9` a saját számozásban) dolgoznak, és a horog-blokk kimondja, hogy a hívás alakja platformonként eltér (`specify.md:53`). Az ale-spec is öt platformot támogat, de bash-központú (`python3 <platform-scripts-mappa>/…`), és a CI-oldali platform-különbségeket a skillek szövegében kezeli (például `06-implement.md:61`, a `$( )`-tilalom indoka). Ez működik, de a spec-kit tisztábban választja szét.

---

## 5. Miben jobb az ale-spec? (röviden)

- **A mérés, nem a próza dönt.** A spec-kit minden ellenőrzése LLM-önellenőrzés (még az `analyze` „Deterministic results” igénye is csak kérés, `analyze.md:243`); az ale-spec-ben a lánc `DoD-NN → [P-…] → task → bizonyíték` gépi (`analyze-gate-check.py`, `dod-check.py`, `run-tests.py`, `contract-guard.py` — `meta-improve-prompts.md:142-180`), és a fogadó fázis futtatja az előző kapuját (7/j, `04-write-tasks.md:45-57`).
- **A TDD kötelező és ellenőrzött.** A spec-kitben a tesztek **opcionálisak** (`tasks.md:147`, `tasks-template.md:12`), az `implement` csak „Follow TDD approach”-ot kér (`implement.md:152`); az ale-spec-ben `[RED]`/`[GREEN]`/`[CHECK]` minden taskon (`04-write-tasks.md:153-163`), `RED1`, `CK1`, `TB1` kapukkal (7/l).
- **A teszt-terv valódi termék.** A spec-kit `quickstart.md`-je egy futtatási útmutató (`plan.md:152-159`); az ale-spec `03b`-je `TS-NN` forgatókönyveket, gépi futtatási táblát, cél-környezetet és lefedettségi joint ír (7/f–7/n).
- **Önjavító hurkok számlálóval.** A spec-kit `analyze` csak jelent és javasol (`analyze.md:58`, `:200-202`); az ale-spec `05` és `07` fixer-ágensekkel javít, eszkalációval és leállási korláttal (`05-analyze.md:269`, `validate-loop.md`).
- **A hallgatás nem jelent semmit.** A spec-kit a nem releváns szakaszt törli („don't leave as N/A”, `specify.md:291`); az ale-spec kimondott „nincs” sort kér (például `<status:tmp_none>`, `02-write-spec.md:237`), így a hiány mérhető (7/i, 7/u).
- **A dokumentáció és a sablon nem csúszik szét.** A spec-kit `spec-driven.md` több ponton ellentmond a saját sablonjainak: „Don't guess: If the prompt doesn't specify something, mark it” (`spec-driven.md:184-188`) ↔ „Make informed guesses… LIMIT: Maximum 3” (`specify.md:123-128`); a „Phase -1: Pre-Implementation Gates” és az `implementation-details/` mappa (`spec-driven.md:208-236`, `:355-378`) a mai `plan-template.md`-ben nincs; a kilenc cikkely (`spec-driven.md:278`) a sablon öt elvével (`constitution-template.md:6-30`) nem egyezik. Az ale-spec-ben ezt a `docs-tree-check.py` és a `product-text-check.py` kapu őrzi.
- **Megszakítás-tűrés, párhuzamos ciklusok, kétnyelvűség, verzió-léptetés, deploy és próba-telepítés** — a spec-kit sablonjaiban ezeknek nincs megfelelője.
