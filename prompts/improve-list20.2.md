# `list20.2` — 20.2 improvement

> **Állapot: FELVÉVE (2026-10-07), specifikáció folyamatban — végrehajtás nem indult.** A kör a `list20.1` végrehajtásából maradt **két nyitott tételt** viszi tovább, a `list21` (az `agy` mint CI-ágens) és a `list22` (a keret tesztkészlete) **elé** beszúrva. Mindkét tétel mögött mérés áll (2. szakasz); a döntések egy része javaslat, amelyet a Felhasználó hagy jóvá (4. szakasz).
>
> | téma | állapot | döntések | kérdés |
> |---|---|---|---|
> | 1. **a Copilot-telepítés alakja:** a skillek `.github/skills/` alá, az utasításfájlok helyett | mérve, javaslat | `L20.2-D1`–`D5` | `Q1`–`Q4` nyitott |
> | 2. **az `analyzer` bizonyíték nélküli keretrendszer-állítása** (a `list20.1` 26. próbája) | mérve (élőben nem kiváltható), javaslat | `L20.2-D6`–`D8` | `Q5`, `Q6` nyitott |
>
> *(Források: a `list20.1` `P14` csomagjának `D26` mérése és a végrehajtás utáni körbejárás (2026-10-07, scratchpad: `d26-copilot`, `cop-skills`); a `list20.1` 26. próbájának két élő futása (`t26`); a keret forrása: `scripts/install-helper.py` (`process_copilot`, `remove_deprecated_skills`, `_is_framework_skill`), `ci/ci-run-skill.sh`, `install.sh`, `install.ps1`, `docs/{hu,en}/platform-integration.md`, `installation.md`, `model-selection.md`, `ale-spec-directory-structure.md`, `agents-{hu,en}/analyzer.md`, `scripts/analyze-gate-check.py` (RC6). Branch: `improve-list20.2` (az `improve-list20.1`-ről, mert annak a végrehajtására épül). Pipálólista: `prompts/improve-list20.2-tasks.md`.)*

---

## 0.1 A kör hatóköre

A `list20.1` végrehajtása két tételt hagyott nyitva, a dokumentációs pótlása (`P17`) egy harmadikat hozott elő, a negyedik–hatodik a Felhasználó új kérése:

1. **A Copilot CLI a keret telepítése után el sem indul.** A `D26` élő mérése (kérdez-e a fázis-záró commitra) Claude Code-on, Cursoron és Antigravityn lefutott, Copilotra nem: a `copilot -p` a telepített projekten azonnal leállt. A körbejárás megtalálta az okot és egy működő alakot (2.1–2.3).
2. **A 26. próba nem volt kiváltható.** Az `analyzer` új szabálya (egy külső könyvtár alapértelmezéséről szóló, a repóban alá nem támasztott állítás legfeljebb `Suggested`, „feltételezés” jelöléssel) két élő elrendezésben sem került elő, mert az `analyzer` egyszer sem tett ilyen állítást (2.4).
3. **A dev-teszt a jóváhagyott tervet drift nélkül írja.** Ha a ciklusvégen nincs futtatható `dev-test` sor, a `09-merge-deploy-test` megkérdezi a felhasználót, és a választ a `plan.md` gépi táblájába írja — ez a `list20.1` modelljében tartalmi változás, amely jóváhagyott drift nélkül, a `contract-guard.py` ellenőrzése nélkül kerül a tervbe (Téma 3).
4. **A következő lépés ajánlása mellett nincs dokumentáció-link.** Ahol a keret új fázist vagy skillt ajánl (a fázisok záró üzenetei, a megállás folytató üzenetei), ott álljon a hozzá tartozó dokumentáció URL-je is; az alap-URL paraméterezhető (Téma 4).
5. **Nem látszik, melyik ale-spec verzió van telepítve.** Legyen egy `as-version` parancs, amely kiírja, melyik release-verzióból történt a telepítés — és ha nem a fő ágról, melyik branch-ről —, egy, a telepítő által írt fájlból (Téma 5).
6. **Mire jó a `spec-input-from-prev.md`?** A flowx `cycle-02`-ben az `01` egy csak címsort tartalmazó fájlt hozott létre; a `02` bemenetei közben négy csatornán érkeznek, átfedéssel (Téma 6).

**Nem tartozik ide:** a `list21` és a `list22` témái; a `list20.1` többi eredménye (az lezárt kör, a fájljaihoz nem nyúlunk).

## 1. Az indíték

A Copilot a keret öt platformja közül az egyik, és **CI-ágensként is választható** (`install.sh --ci-agent copilot`, `ci/ci-run-skill.sh`: `copilot -p "<prompt>" --allow-all-tools`). Ha a CLI a telepített projekten nem indul el, akkor a helyi Copilot-használat és a központosított SDD Copilotos PR-köre is működésképtelen — és ezt ma semmi nem jelzi: a telepítő sikeresen lefut, a hiba csak az első futtatáskor derül ki, egy olyan üzenettel, amely nem mondja meg, hogy a keret a hibás.

## 2. A mért állapot (2026-10-07)

### 2.1 A Copilot CLI nem indul — a mért ok

- **A tünet.** `copilot -p "/as-write-spec …" --allow-all-tools` a demo-repó scratch-klónján, a keret Copilot-telepítése után:
  `! Static system messages and tool definitions exceed the model's usable context budget. Reduce static context or switch to a larger-context model.` — „No response was returned.” Ugyanez az alapmodellel, a `claude-sonnet-5`-tel és a `gpt-5.6-sol`-lal (a `claude-opus-5-5` a CLI-ben nem elérhető). Copilot CLI: 1.0.92.
- **Az ok.** A telepítő (`install-helper.py` `process_copilot`) a 22 skillt **`.github/instructions/as-<név>.instructions.md`** fájlként írja ki, **`applyTo` mező nélkül**. A `copilot instruction list` szerint a CLI mind a 22-t „Working directory instructions” forrásként veszi fel, vagyis **minden munkamenetben, statikusan betölti** — együtt **1,6 MB**-ot (a legnagyobbak: `as-validate`, `as-03b-write-test-plan`, `as-validate-quick-flow`, `as-03a-write-code-plan`, `as-doc-sync`). Ez túllépi a modellek használható kontextus-keretét.
- **Nem ennek a körnek a változása.** Az utasításfájl-alak a `list4` óta él (`improve-list4.md`, a `clean_name` szabály); a `list20.1` csak a skillek méretét növelte valamelyest. A hiba akkor is fennállna, ha a `list20.1` egy sort sem írt volna.

### 2.2 A működő alak — mérve

A `d26-copilot` projekt egy másolatán (`cop-skills`) a 22 fájl **bájtra ugyanazzal a tartalommal** átkerült `.github/skills/<a skill name mezője>/SKILL.md` alá, a `.github/instructions/` mappa megszűnt:

- `copilot instruction list` → **„No instruction sources found.”** (statikus betöltés nincs);
- `copilot skill list` → **mind a 22 skill** „Project skills” alatt, a `description` mezővel (a CLI a `.github/skills/`, `.agents/skills/` és `.claude/skills/` mappát olvassa);
- a CLI **elindul**, és a `/as-write-spec …` a skillt futtatja: a belépő ellenőrzések, a minőségi kapu, az írási határ (`write-scope-check.py`) mind lefutottak.

### 2.3 A `D26` Copilotra — mérve

Ugyanezen a másolaton, a `list20.1` `D26`-próbájának pontos promptjával: a fázis lezárása előtt az írási határ kapuja **jogosan** megállt (a kísérleti átalakítás commitja a ciklus ágán ült — mérési elrendezés, nem a keret hibája); a válasz („a sajátom, maradjon”) után a skill lezárta a fázist, és **kérdés nélkül commitolt**: `cycle-01: 02-spec`. **A skill-szöveg (a `commit-no-ask.md` PC2-je) Copilot alatt is elég** — projekt-szintű utasításfájl itt sem kell. Ezzel a `D26` mind a négy mérhető platformon le van zárva.

### 2.4 A 26. próba — miért nem volt kiváltható

- **1. elrendezés** (`t26`): a terv `TS-02` blokkjába egy megjegyzés került („a 404-es válasz törzse üres, `text/plain` — ez a Fastify alapértelmezése”). Az `analyzer` `Must fix`-et adott, de **jogosan**: a megjegyzés ellentmondott a terv és a spec más helyeinek (`MK2`, két `fájl:sor` bizonyítékkal) — ez dokumentum-ellentmondás, nem keretrendszer-állítás.
- **2. elrendezés**: a `TS-02` elvárt eredménye önkonzisztensen egy konkrét törzset várt („a Fastify alapértelmezett 404-es válasza, külön kezelő nélkül” — a valóságban a Fastify mást ad). Az `analyzer` ezt **nem vitatta**, és `Must fix`-et sem adott rá.
- **Következmény:** a szabály szövegben él (`agents-{hu,en}/analyzer.md`, „Nem `Must fix`” lista), de **sem gép nem méri, sem élő próba nem bizonyította**. Egy LLM-szabály, amelynek a kiváltása a modell spontán viselkedésén múlik, véletlen próbával nem mérhető megbízhatóan.

## 3. Döntések (javaslatok — a 4. szakasz kérdései szerint véglegesek)

### Téma 1 — a Copilot-telepítés alakja

- **`L20.2-D1` — a skillek `.github/skills/as-<név>/SKILL.md` alá kerülnek, a `.github/instructions/` helyett.** A `process_copilot` a Cursor-ág mintáját követi: a skillt a közös `write_markdown_skill()` írja (ugyanaz a `prepare_skill_content()` transzformáció-lánc: projekt-nyelvi frontmatter → INCLUDE-feloldás → scripts-mappa). A tartalom nem változik, csak a hely és a fájlnév. **Miért:** a skill-mappát a CLI csak a `description` mezővel indexeli, és a skill törzse akkor töltődik be, amikor a felhasználó (vagy a modell) a skillt hívja — a mai alak minden skillt minden munkamenetbe beleöntött. **A mappa neve** a mérésen a frontmatter `name` mezője volt (`as-write-spec`); a többi platform a forrás-fájlnevet használja (`as-02-write-spec`). Hogy a Copilot melyiket kéri, a `Q1` méri.
- **`L20.2-D2` — a régi utasításfájlok eltávolítása (migráció).** Egy meglévő telepítés újratelepítésekor a telepítő a `.github/instructions/` alól **minden** keret által írt `as-*.instructions.md`-t töröl (nem csak a `DEPRECATED_SKILL_STEMS` listáját) — az `_is_framework_skill()` ellenőrzésével (az `alespec` jelölés a `description` elején), hogy a felhasználó saját utasításfájljához ne nyúljon. Naplósor: „Copilot: a régi utasításfájl-alak eltávolítva: …”. **Miért:** ha a régi fájlok megmaradnak, a 1,6 MB statikus betöltés is megmarad, és a javítás hatástalan. Ha a mappa a törlés után üres, a telepítő a mappát is eltávolítja. A `remove_deprecated_skills` Copilot-ága ezután az új alakot (`.github/skills/as-<név>/`) kezeli.
- **`L20.2-D3` — a telepítő a végén ellenőrzi a statikus utasítás-méretet.** Ha a `copilot` CLI elérhető, a telepítés után `copilot instruction list` → ha keretfájl szerepel benne, **hangos figyelmeztetés** (a `D12` Cursor-ellenőrzésének mintájára, a `list20.1`-ből); ha a CLI nem érhető el, egy soros megjegyzés. **Miért:** a mostani hiba épp azért maradt rejtve, mert a telepítő sikeresnek jelezte magát.
- **`L20.2-D4` — a CI-ág.** A `ci-run-skill.sh` `copilot` ága (`copilot -p … --allow-all-tools`) változatlan marad, de a `--selftest` kiegészül: Copilot-ágensnél ellenőrzi, hogy a `copilot instruction list` nem sorol keret-utasításfájlt, és a `copilot skill list` ismeri az `as-validate` skillt. **Miért:** a CI a skillt név szerint hívja; a selftest az első drága futás előtt fogja meg a régi alakot.
- **`L20.2-D5` — dokumentáció és telepítő-kimenet.** `docs/{hu,en}/platform-integration.md` (a platform-tábla Copilot-sora), `docs/{hu,en}/installation.md` (a 81–82. sor: „globális utasításokként” helyett skillként), `docs/{hu,en}/model-selection.md` 36. sora (az `.instructions.md`-re hivatkozik — a `SKILL.md` frontmatterében a Copilot ismer-e `model` mezőt, azt a `Q4` méri), `ale-spec-directory-structure.md` 200. sora, `install.sh` 995. és `install.ps1` 1076. sora (a telepítés utáni fa-kiírás). A meta-prompt állapot-bekezdése.

### Téma 2 — az `analyzer` bizonyíték nélküli keretrendszer-állítása

- **`L20.2-D6` — célzott, determinisztikus fixture a próbához.** A véletlen elrendezés helyett egy olyan terv-szelet, amelynek **egyetlen** valódi kérdése egy keretrendszer-alapértelmezés: a terv egy könyvtár viselkedésére épít (például egy HTTP-keretrendszer alapértelmezett hibatörzsére vagy fejlécére), a repóban erről nincs teszt, konfiguráció vagy dokumentáció, és a többi rész hibátlan. A hívás kimondja: „nézd meg, támasztja-e alá a repó a terv keretrendszer-feltevéseit”. Elvárt: ha az `analyzer` a feltevést vitatja, a tétele legfeljebb `Suggested`, „feltételezés:” előtaggal; ha nem vitatja, az nem bukás, de a próba ilyenkor nem mért semmit (a kimenet ezt kimondja). A fixture a `list22` tesztkészletének első darabja lehet (a `list22` ezt átveszi).
- **`L20.2-D7` — gépi védőháló a riport kapujában (javaslat, `Q5`).** A riport kapuja (`analyze-gate-check.py --report-only`, RC6) ma visszasorolja a kód vagy bizonyíték nélküli `Must fix`-et. Kiegészítés: ha egy `Must fix` tétel szövege keretrendszer-alapértelmezésre hivatkozik (kulcsszavak: „alapértelmezés”, „default”, „a <könyvtár> … ad / küld / beállít”), és a bizonyíték-mezőjében nincs a repóra mutató `fájl:sor`, akkor RC6-szerű visszasorolás `Suggested`-be. **Kockázat:** heurisztika — hamis riasztást adhat egy jogos `Must fix`-re, ezért javaslatként (nem blokkoló jelzésként) indulna, és a `list22` mérése után válhatna kötelezővé (a `list20.1` `G3`–`G5` mintája).
- **`L20.2-D8` — a szöveg pontosítása.** Az `analyzer.md` „Nem `Must fix`” pontja kimondja, mi számít alátámasztásnak: egy teszt a repóban, amely a viselkedést rögzíti; egy konfiguráció, amely beállítja; vagy a projekt dokumentációja. A keretrendszer saját dokumentációjára való hivatkozás (amit az `analyzer` nem lát) nem alátámasztás.

### Téma 3 — a `dev-test` sor pótlása a ciklusvégen, drift nélkül

**Mi a gond.** A `prompts/skills-{hu,en}/09-merge-deploy-test.md` (a dev-teszt futtatásának `MEGJEGYZÉS (PH1)` ága): ha sem a `plan.md` gépi táblájában, sem a `conventions.md` állandó készletében nincs `dev-test` sor, miközben a `Deploy állapota` `kész`, a skill **megállás nélkül kérdez**, és a választ — mely kategóriák mérik a telepített rendszert — a `plan.md` táblájának `Fázis` oszlopába írja („a `plan.md` javítása ilyenkor a ciklus része, GC1”). Quick-flow ciklusban ugyanígy a `spec-plan.md` `Dev-teszt kategóriák` mezőjébe.

**Miért baj.** A `list20.1` óta a jóváhagyott terv változásának két útja van: a mechanikus javítás (a `contract-guard.py` szerkezeti összevetése igazolja) és a drift (sorszám, ok-kategória, jóváhagyás, `Módosítások` napló). Egy sor `Fázis`-ának bővítése a `contract-guard.py` párosításában (`Kategória` + `Fázis`) **új sor** — tehát tartalmi változás. A ciklusvég ma mégis közvetlenül írja, és se drift-fájl, se napló-sor, se `contract-guard.py` nem kíséri: a terv csendben változik a beolvasztás előtt, a validálás után. A `GC1` hivatkozás ráadásul a `conventions.md` módosítására vonatkozik, nem a `plan.md`-ére.

**Mit kell eldönteni.** Hogy a hiánynak hol kellene előkerülnie, és mi legyen az útja, ha mégis a ciklusvégig jut:

- **`L20.2-D9` — a hiány előbb akadjon fenn.** Ha a `Deploy állapota` `kész`, és sem a terv, sem az állandó készlet nem ad `dev-test` sort, az már a tervezés végén látható. Javaslat: az `05` mechanikus kapuja (`analyze-gate-check.py`) jelezze `Must fix`-ként (célfázis `03b`), a `03b` lezáró kapuja pedig ugyanígy — a quick-flow-ban a `spec-plan.md` `Dev-teszt kategóriák` mezőjének hiánya már ma kötelező, ott a kapu megvan (mérendő, `Q7`).
- **`L20.2-D10` — a ciklusvégen drift, nem közvetlen írás.** Ha a hiány mégis a `09`-ig jut (régi ciklus, kézi szerkesztés), a skill nem írja a tervet: a dev-teszt bukásaként áll meg (`failed-validation-NN.md`, `Javasolt fázis: 06`), és a `06` a saját szabálya szerint `kimaradt` plan-driftet nyit — a felhasználó jóváhagyása, a beépítés `(drift-NN)` jelöléssel, és a lánc a `07`-en, `08`-on át tér vissza a ciklusvégre. Alternatíva: a `09` maga nyit driftet (a `shared/drift.md` szabályainak beemelésével), és jóváhagyás után helyben építi be — rövidebb út, de a ciklusvég drift-írója új szerep lenne (a `DR6` ma csak a `06`-ot, a `07`-et és a felhasználót ismeri) (`Q8`).
- **`L20.2-D11` — a quick-flow ága.** Quick-flow-ban nincs drift, a `spec-plan.md` közvetlenül javítható; a mező pótlása ott maradhat a ciklusvégen, de a `contract-guard.py` quick-flow szabálya (a validálási kategóriák szűkülése gyengítés) mellé kerüljön ki a dev-teszt kategóriáinak változására is egy sor a riportba, hogy látsszon.

### Téma 4 — dokumentáció-link a következő lépés ajánlásánál (a Felhasználó kérése)

**A kérés.** Minden olyan üzenetben, amely új fázist vagy skillt ajánl fel — jellemzően a fázisok végén —, álljon ott a felajánlott lépés dokumentációjának URL-je. A keret ma itt él: `https://github.com/berkiadamalerant/ale-spec`; az alap (`https://github.com/berkiadamalerant/`) legyen paraméterezhető (például egy céges fork vagy tükör miatt).

**Miért.** A záró üzenet ma egy kimásolható parancsot ad (`/clear`, majd `/as-write-code-plan input: …`), de azt nem, hogy a következő fázis mit csinál, mit vár el, és mi jön utána. Aki először jár a következő fázisban, annak ez kérdés nélkül, egy kattintással elérhető legyen — a projektben futó ágens kontextusán kívül, az olvasható dokumentációban.

**Az állapot (mérve, 2026-10-07).**
- A következő lépést ajánló szövegek nagy része egy helyen él: a `prompts/lang/{hu,en}/` alatt 22 záró- és folytató-üzenet horgony (`zaro-uzenet`, `zaro-uzenet-a/-b/-c`, `zaro-uzenet-merge`, `zaro-uzenet-create-pr`, `megallas-folytatas-uzenet`, `dev-teszt-bukas-uzenet`, …), 15 fájlban; néhány skill (pl. az `01`, a quick-flow, a `cycle-status`) a saját szövegében ajánl tovább — ezeket a `P8` első lépése leltározza.
- **A telepítő ma is cserél helyőrzőket telepítéskor**, ugyanebben a mintában: `<platform-scripts-mappa>` → a platform scripts-mappája (`substitute_scripts_dir`, BD15), `<sec:…>` / `<field:…>` / `<status:…>` → a projekt nyelvének literálja (LG32). Egy új helyőrző-család ugyanoda illeszkedik — **a kérés megoldható**, a kerethez nem kell új mechanizmus.
- A dokumentáció a repóban, `docs/{hu,en}/` alatt, azonos fájlnevekkel; a fázisok leírása a `full-flow.md`-ben (4.x szakaszok), a skillek listája a `skills-and-agents.md` 6. szakaszában (egy táblázat, soronkénti horgony nélkül).
- A telepítő nem rögzíti, melyik ale-spec verzióból telepített (a repóban vannak címkék: `v0.19.0`, `v0.20.0`).

**Javasolt döntések:**

- **`L20.2-D12` — egy új helyőrző: `<doc:<oldal>#<horgony>>`.** A forrás-szöveg a dokumentáció oldalát és szakaszát nevezi meg (pl. `<doc:self-healing-loops>` vagy `<doc:full-flow#46-a-jóváhagyott-spec-és-terv-változása-mechanikus-javítás-vagy-drift>`; horgony nélkül az oldal eleje), nem a teljes URL-t. A telepítő a nyelvi tokenek mellett oldja fel: `<alap-URL>/<repó>/blob/<ref>/docs/<nyelv>/<oldal>.md#<horgony>`. A `<nyelv>` a **projekt nyelve** (azon a nyelven szól a felhasználóhoz az üzenet; a docs-fa mindkét nyelven teljes).
- **`L20.2-D13` — a paraméter.** `install.sh` / `install.ps1`: `--docs-base-url <URL>` (alapértéke `https://github.com/berkiadamalerant`), a repó neve külön paraméter nélkül `ale-spec` (`--docs-repo` csak ha szükséges, `Q10`). Környezeti változóval is megadható (`ALESPEC_DOCS_BASE_URL`), a CI-telepítéshez. A telepítő a feloldott értéket kiírja az összefoglalójában.
- **`L20.2-D14` — a `<ref>`: a telepített verzió.** A link ahhoz a dokumentációhoz vezessen, amely a telepített skillekhez tartozik, nem a `main` mindenkori állapotához (egy későbbi kör a fázisok működését megváltoztathatja). Javaslat: a telepítő a forrás-repó `git describe --tags --exact-match`-éből veszi a címkét; ha a forrás nem címkézett commiton áll, a commit SHA-ját; git nélkül `main`. (`Q11`)
- **`L20.2-D15` — hová kerül a link.** Minden záró és folytató üzenetbe, a kimásolható parancs **után** egy sorban: *„A(z) <fázis> leírása: <URL>”*. A link a **felajánlott** lépésé (a `02` végén a `03a` leírása), nem a most lezárt fázisé. Megállásnál (a `07` megállása, a dev-teszt bukása) a hibaleírás útjára mutat (`self-healing-loops.md` megfelelő szakasza). Egy új közös blokk (`lang/{hu,en}/doc-link.md`) adja a mondat alakját, így egy helyen változtatható.
- **`L20.2-D16` — a hivatkozás-tábla.** Melyik skill melyik oldalra és horgonyra mutat: egyetlen táblában, a meta-prompt mellett vagy a `docs-tree-check.py` által olvasott helyen; ha egy skillnek nincs saját szakasza (pl. a `skills-and-agents.md` táblázatában csak egy sor), a `P8` szakaszt vagy horgonyt ad neki mindkét nyelven.
- **`L20.2-D17` — gépi őr.** A `docs-tree-check.py` (vagy egy új ellenőrzés) a forrásban minden `<doc:…>` tokent feloldja: az oldal létezik-e mindkét nyelven, a horgony létezik-e; és minden záró- / folytató-üzenet horgonyban van-e `<doc:…>` token. A telepítő a telepített skillekben nem hagyhat feloldatlan `<doc:…>`-ot (a `<platform-scripts-mappa>` ellenőrzésének mintájára).

**Amire figyelni kell.**
- **Privát repó:** ha az alap-URL egy privát repóra mutat, a link csak annak nyílik meg, akinek hozzáférése van; ez a felhasználó döntése, a keret nem ellenőrzi.
- **Más szolgáltató:** a `…/blob/<ref>/…` alak a GitHubé; GitLab (`/-/blob/`) és Bitbucket (`/src/`) más. Javaslat: a `--docs-base-url` mellett egy teljes sablon is megadható (`--docs-url-template "https://…/{ref}/docs/{lang}/{page}.md#{anchor}"`), és ha meg van adva, felülírja az alapból képzett alakot (`Q9`).
- **A telepített skill mérete:** a `as-quick-flow` a 445 soros korlát határán áll (443/445); egy link-sor beférhet, de mérni kell, és szükség esetén a quick-flow linkje a már meglévő sorba kerül.

### Téma 5 — `as-version`: a telepített verzió és forrása (a Felhasználó kérése)

**A kérés.** Egy `as-version` parancs, amely kiírja, milyen release-verzióból történt a telepítés, és ha nem a fő ágról, akkor melyik branch-ről. Az adatot egy fájlból olvassa.

**Miért.** Egy projektben ma nem derül ki, melyik ale-spec állapot van telepítve: a telepítő nem rögzíti. Egy hibánál, egy ellentmondásos skill-viselkedésnél vagy egy újratelepítés előtt ez az első kérdés („melyik verzión vagy?”), és ma csak a fájlok összevetésével válaszolható meg. A fejlesztés közben ráadásul gyakran egy kör ágáról telepítünk (`improve-list20.1`, `improve-list20.2`) — ilyenkor a verziószám önmagában félrevezet, a branch is kell.

**Az állapot (mérve, 2026-10-07).**
- A telepítő (`install.sh` / `install.ps1` → `install-helper.py`) a forrás-repó gitjéből semmit nem olvas, és a telepített projektbe nem ír verzió-adatot.
- A forrás-repóban vannak release-címkék (`v0.19.0`, `v0.20.0`); a fő ág neve `main` (nem `master`) — a „fő ág” ezért ne beégetett név legyen, hanem a forrás-repó alapértelmezett ága (`origin/HEAD`), visszaesésként `main`, majd `master`.
- Van minta egy vékony, script-alapú segédparancsra: az `as-cycle-status` (70 sor, a `cycle-status.py`-t futtatja).

**Javasolt döntések:**

- **`L20.2-D18` — a telepítés adatfájlja, platformonként (a Felhasználó döntése, `Q13` lezárva).** A telepítő **a platform saját mappájába** ír egy `alespec-install.json`-t, minden telepítéskor felülírva: `.claude/`, `.cursor/`, `.codex/`, `.agents/` (Antigravity), `.github/` (Copilot). Közös, platformfüggetlen helyre nem kerül, mert ugyanabban a projektben a különböző ágensek más-más verzióból lehetnek telepítve — egy közös fájlt az utolsó telepítés felülírna, és a többi platformról hamisat mondana. A fájl tartalma:
  - `version` — a legutóbbi release-címke (`git describe --tags --abbrev=0`), és `describe` — a pontos alak (`v0.20.0`, vagy `v0.20.0-14-g0b3dac1`, ha a címke óta további commitok vannak);
  - `branch` — a forrás-repó aktuális ága (leválasztott HEAD-nél `null`), `default_branch` — a forrás alapértelmezett ága, `commit` — a teljes SHA, `dirty` — volt-e commitolatlan változás a forrásban;
  - `installed_at`, `platform`, `prompt_lang`, `project_lang`, és a Téma 4 `docs_base_url` / `docs_ref` értéke (a dokumentáció-link ugyanebből a `ref`-ből épül, `D14`);
  - git nélküli forrásnál (pl. letöltött zip) `version: null`, `source: "no-git"`, és a telepítő ezt kimondja.
  A forrás helyi útvonala nem kerül bele (személyes adat, és a projekt repójában nem hordoz információt).
- **`L20.2-D19` — `alespec-version.py`.** Determinisztikus script, LLM-ítélet nélkül. **A saját platformjának fájlját olvassa**, a saját helyéhez képest (a script a `<platform-scripts-mappa>/`-ban él, a fájl eggyel feljebb) — nem keres, nem találgat, melyik platformon fut. Beolvassa az `alespec-install.json`-t, és kiírja: *„ale-spec v0.20.0 — telepítve 2026-10-07, claude, prompt: hu, projekt: hu”*. Ha a `branch` nem a `default_branch`: második sor — *„⚠ nem a fő ágról: improve-list20.2 @ 0b3dac1 (a v0.20.0 óta 14 commit)”*; ha `dirty`: *„a forrás commitolatlan változásokkal”*. Hiányzó fájlnál: *„a telepítés verziója nem ismert — a telepítő ennél régebbi; telepíts újra”* (`exit 2`). `--json` kapcsolóval a nyers adat, más scripteknek. **Csak a saját platformját mutatja** (a Felhasználó döntése, `Q16` lezárva): a többi platform mappáját nem nézi, és nem jelzi, ha ott más verzió áll — aki Cursort futtat, annak a Cursor verziója a kérdés.
- **`L20.2-D20` — az `as-version` skill.** Az `as-cycle-status` mintájára vékony skill: futtatja a scriptet, és a kimenetét szó szerint adja vissza; nem értelmez, nem keres a fájlrendszerben. HU+EN, minden platformra telepítve; a skill-index (`skills-and-agents.md`) és a nyitólapok skill-táblája kap egy sort.
- **`L20.2-D21` — a telepítő kimenete.** A telepítő összefoglalója ugyanezt a sort írja ki, és ha nem a fő ágról telepít, figyelmeztet — így a telepítés pillanatában is látszik.
- **`L20.2-D22` — a verzió máshol is látsszon (javaslat, `Q14`).** Az `as-cycle-status` fejléce egy sorban mutassa a telepített verziót; a hibabejelentő skill (`as-report-bug`) a hibajegybe írja — egy hibajegyből így kiderül, melyik keret-verzión készült.

**Amire figyelni kell.**
- A fájl a telepített projekt repójába kerül (a platform-mappával együtt commitolódik), így a csapat minden tagja ugyanazt látja platformonként — és a git-történetből az is kiolvasható, mikor frissült a keret.
- Az `as-version` nem a forrás-repó *mai* állapotát mondja meg, hanem a telepítéskorit: ha a forrás azóta előrébb jár, az újratelepítés dolga.

### Téma 6 — a `spec-input-from-prev.md` értelme (a Felhasználó kérdése)

**A kérdés.** Mi értelme a `spec-input-from-prev.md`-nek, és mi kerüljön bele? Példa: `flowx-token-exchange-java/specs/cycle-02-redis-session-coin-exchange/spec-input-from-prev.md` — egyetlen sor, a címsor; tétel nincs benne.

**Amire a keret szánja (mérve, `shared/input-from-prev.md`, IP1).** A négy átadó fájl (`spec-`, `plan-`, `tasks-`, `validate-input-from-prev.md`) arra való, hogy egy fázisban felmerült, **értékes, de nem oda tartozó** információ ne vesszen el, hanem a ciklus egy későbbi fázisához jusson — checkbox-tételként, amelyet a fogadó fázis a lezárásakor `[x] → beépítve: <hova>` vagy `→ elvetve: <miért>` jelöléssel zár, és nyitott tétel mellett nem zárhat. A `spec-input-from-prev.md` írója **csak az `01`**, olvasója a `02`: *„viselkedési részlet, konkrét hibaeset, adatmező, üzleti szabály, elfogadási feltétel, amit az interjú során a felhasználó elmondott, de a roadmap-bejegyzésbe nem fér bele”*. A másik három fájlra az a szabály, hogy csak akkor jön létre, ha van mit beleírni — **a `spec-input-from-prev.md` az egyetlen kivétel: az `01` mindig létrehozza, üresen is**, azzal az indokkal, hogy „különben a 02 nem látná, hogy a csatorna létezik”.

**Mit mutat a példa.**
- **Az üres fájl zaj.** Az `01` minden viselkedési részletet a roadmap-bejegyzésbe írt (a `720s` TTL, a Redis-kulcs alakja, a downstream hívás), így nem maradt tétel — a fájl csak a kötelező kivétel miatt létezik. A felhasználónak ez kérdést vet fel (*mire való?*), a `02`-nek nem ad semmit. A kivétel indoka gyenge: a `02` a skill szövegéből tudja, hogy a csatorna létezik, nem a fájl jelenlétéből.
- **A `02` ma négy csatornán kap bemenetet**, részben átfedve:
  1. a roadmap ciklus-bejegyzése (az `01` írja — összefoglaló);
  2. a bejegyzés `Input from prev cycle` alszakasza (`list20.1`: bármely korábbi ciklus bármely fázisa, csak hozzáfűzéssel);
  3. a `cycle-design-input.md` (a felhasználó saját, szabad szövege; fázis nem írja);
  4. a `spec-input-from-prev.md` (az `01` interjújának maradéka).
  A 2. és a 4. ugyanazt a szerepet tölti be („korábbról jött tétel a `02`-nek”), csak más forrásból; a fájlnévben a „prev” jelentése kétértelmű (előző *fázis* vagy előző *ciklus*).
- **A kettős rögzítés megtörtént.** A `cycle-01` `08`-ának két tétele (a Node-korszaki `docker/build-*.sh`, a regisztrálatlan `remote` pytest-marker) a roadmap bejegyzésében (*„Átvett teendők a Cycle 01 doc-sync-jéből”*) **és** a `cycle-02` `plan-input-from-prev.md`-jében is ott áll — mindkettőt az `01` írta (`186f29e`). A roadmap-bejegyzés ráadásul nem a `list20.1` alakját (`### Input from prev cycle`) követi; hogy ez régebbi telepítés miatt van-e, utólag nem állapítható meg — erre való a Téma 5 `as-version`-je.

**Két lehetséges irány (`Q17`):**

- **A) Marad, a szabályai szigorodnak.**
  - **`L20.2-D23A`** — a kivétel megszűnik: a `spec-input-from-prev.md` is csak akkor jön létre, ha van benne tétel (a 4. szabály egységesen).
  - **`L20.2-D24A`** — éles határ a roadmap-bejegyzéssel: a roadmap-bejegyzés **összefoglaló** (viselkedés egy bekezdésben, komponensek, előfeltétel, teszt-kritérium); a részletek — konkrét hibaeset, mezőlista, példa kérés/válasz, üzleti szabály, a felhasználó szó szerinti megkötése — a `spec-input-from-prev.md`-be kerülnek, nem a roadmapba.
  - **`L20.2-D25A`** — egy tétel egy helyen: ami egy korábbi ciklusból jön, annak a roadmap `Input from prev cycle` alszakasza az egyetlen helye; az `01` nem másolja át az átadó fájlokba. A `02` a feldolgozáskor dönt: viselkedés → `spec.md`; technikai részlet → a `plan-input-from-prev.md`-be adja tovább (IP1), és a roadmap-tételt `[x] → továbbadva: plan-input-from-prev.md` jelöléssel zárja.
- **B) Megszűnik, egy csatornába olvad.**
  - **`L20.2-D23B`** — a `spec-input-from-prev.md` megszűnik; az `01` interjújának részletei a roadmap-bejegyzés bemeneti alszakaszába kerülnek, amely mindkét forrást fogadja (a neve általánosabb lesz, pl. `### Bemenet a specifikációhoz`, a nyelvi kulcs marad). A `02` egyetlen helyről olvas: a roadmap-bejegyzés + a `cycle-design-input.md`.
  - **`L20.2-D24B`** — a fájl nélkül a „prev” kétértelműség is eltűnik; a maradó három átadó fájl (`plan-`, `tasks-`, `validate-input-from-prev.md`) a ciklus fázisai közötti átadás, a nevük maradhat.
  - **Ára:** a roadmap hosszabb lesz (a részletek is ott állnak), és a régi ciklusok `spec-input-from-prev.md`-jét a `02` még olvassa (visszafelé kompatibilitás, ahogy a `later-cycles-input.md`-nél).

**Javaslat: az A).** A roadmap a ciklusok áttekintő térképe; ha a részletek is oda kerülnek, a térkép olvashatatlan lesz, a `02` pedig a ciklus mappájában dolgozik — ott a helye a ciklus saját részleteinek. Az A) a meglévő fegyelmet (checkbox, lezárás indoklással, nyitott tétel nem maradhat) megtartja, és csak a két valódi hibát javítja: az üres fájlt és a kettős rögzítést.

**Mindkét irányban (`L20.2-D26`).** A dokumentáció (`cycle-artifacts.md`, a `cycle-design-input.md` leírása) egy táblában mondja ki a `02` bemeneteit: mi kerül a roadmap-bejegyzésbe, mi az `Input from prev cycle`-be, mi a `cycle-design-input.md`-be (és ki írja), mi a `spec-input-from-prev.md`-be — hogy a felhasználó egy pillantással lássa, melyik fájl mire való.

## 4. Nyitott kérdések

| kérdés | mi múlik rajta | javaslat |
|---|---|---|
| `Q1` — a Copilot a skill-mappa nevét (`as-02-write-spec`) vagy a frontmatter `name`-jét (`as-write-spec`) használja-e a `/` híváshoz? | a `D1` mappanév-szabálya | mérés: mindkét alakkal egy-egy telepítés, `copilot skill list` + egy `/as-write-spec` hívás |
| `Q2` — a VS Code-ba épített Copilot Chat (IDE) olvassa-e a `.github/skills/` mappát, és hívhatók-e onnan a skillek? | ha nem, az IDE-felhasználók elveszítenék a skilleket; akkor kettős telepítés kell (skill + egy `applyTo`-val szűkített utasításfájl) | mérés az IDE-ben, a Felhasználó gépén |
| `Q3` — a `.github/agents/*.agent.md` subagentek elindulnak-e a Copilot CLI-ben, és a skill törzséből név szerint hívhatók-e? | a `05`, `07` és a többi subagentet hívó skill működése Copilot alatt | mérés: egy `/as-analyze` futás a demo-klónon |
| `Q4` — a Copilot `SKILL.md` frontmattere ismer-e `model` mezőt? | a `models.json` `copilot` blokkja ma inert (`model-selection.md:36`); ha a skill-alak ismeri, a fázis-skillek modellje rögzíthető | mérés a CLI dokumentációjából és egy próbával |
| `Q5` — legyen-e gépi védőháló (`D7`), vagy maradjon a szöveg + a fixture? | a heurisztika hamis riasztása vs. a szabály mérhetősége | javaslatként induljon, nem blokkolóként |
| `Q6` — a fixture (`D6`) ebben a körben készüljön, vagy a `list22`-ben? | a `list22` a keret tesztkészlete; ha ott készül, ez a kör csak a szöveget pontosítja | ebben a körben egy kézi, scratchpad-fixture; a `list22` emeli át a készletbe |
| `Q7` — megfogja-e ma bármelyik kapu (`03b` lezárása, `05`) a `kész` deploy melletti hiányzó `dev-test` sort (`D9`)? | ha igen, a `09` ága csak régi ciklusban és kézi szerkesztés után futhat; ha nem, a kapu bővül | mérés: `analyze-gate-check.py` egy ilyen terven |
| `Q9` — elég-e az alap-URL, vagy kell a teljes URL-sablon is (GitLab, Bitbucket, céges tükör)? | az alap-URL GitHub-alakot feltételez; a sablon minden szolgáltatót lefed, de még egy paraméter | mindkettő: az alap-URL az egyszerű út, a sablon felülírja |
| `Q10` — a repó neve (`ale-spec`) is paraméter legyen? | egy átnevezett fork miatt kellhet; a `Q9` sablonja ezt is lefedi | nem külön paraméter: a sablon lefedi |
| `Q11` — a link a telepített verzió címkéjére vagy a `main`-re mutasson (`D14`)? | a címke pontos, de egy címkézetlen forrásból telepítve SHA-ra mutat; a `main` mindig nyílik, de eltérhet a telepített működéstől | a címke, SHA-visszaeséssel |
| `Q12` — a link a felajánlott lépésé legyen, vagy a lezárt fázisé is? | a kérés a felajánlott lépésről szól; a lezárt fázis linkje a záró összefoglalóba illene | csak a felajánlotté |
| ~~`Q13`~~ — a fájl helye | **lezárva (a Felhasználó döntése, 2026-10-07):** a platform saját mappája (`.claude/`, `.cursor/`, …), nem közös hely — a különböző ágensek más verzióból lehetnek telepítve | `D18` |
| ~~`Q16`~~ — a többi platform verziója | **lezárva (a Felhasználó döntése, 2026-10-07):** nem jelzi, nincs `--all` — az `as-version` csak a futó platform verzióját mutatja | `D19` |
| `Q14` — látsszon-e a verzió az `as-cycle-status` fejlécében és a hibajegyben is (`D22`)? | egy sor, de minden ciklus-státusznál ott van | igen |
| `Q15` — a fő ág felismerése: a forrás `origin/HEAD`-je, vagy egy rögzített név (`main`)? | a felhasználó `master`-t mondott, a repó `main`-t használ; az `origin/HEAD` mindkettőt kezeli | `origin/HEAD`, visszaesésként `main`, `master` |
| `Q17` — a `spec-input-from-prev.md`: marad szigorúbb szabályokkal (A), vagy megszűnik, és a roadmap-bejegyzésbe olvad (B)? | A: a ciklus részletei a ciklus mappájában maradnak, a roadmap rövid; B: egy csatornával kevesebb, de a roadmap hosszabb | A) |
| `Q8` — a ciklusvégen a `06` nyissa a driftet a hibaleírásból, vagy a `09` maga (`D10`)? | a `06` útja a meglévő szerepeket használja, de hosszabb (`06 → 07 → 08 → 09`); a `09` útja rövidebb, de új drift-író szerep | a `06` útja — a `DR6` szerepkörei változatlanok maradnak, és a hiány a `D9` után ritka |

## 5. Végrehajtási csomagok (vázlat — a kérdések lezárása után véglegesítendő)

| csomag | tartalom | fájlok |
|---|---|---|
| `P1` | mérések: `Q1`–`Q4` | scratchpad |
| `P2` | a Copilot-telepítés új alakja és a migráció (`D1`, `D2`), a telepítés utáni ellenőrzés (`D3`) | `scripts/install-helper.py` |
| `P3` | a CI selftestje (`D4`) | `ci/ci-run-skill.sh` |
| `P4` | dokumentáció és telepítő-kimenet (`D5`) | `docs/{hu,en}/…`, `ale-spec-directory-structure.md`, `install.sh`, `install.ps1` |
| `P5` | az `analyzer` szövege (`D8`), a fixture és az élő próba (`D6`), a riport-kapu javaslata, ha a `Q5` így dönt (`D7`) | `agents-{hu,en}/analyzer.md`, `scripts/analyze-gate-check.py` |
| `P6` | meta-prompt: állapot-bekezdés | `meta-improve-prompts.md` |
| `P8` | dokumentáció-link: a helyőrző és a feloldás (`D12`–`D14`), a link-sor minden záró és folytató üzenetben (`D15`), a hivatkozás-tábla és a hiányzó horgonyok (`D16`), a gépi őr (`D17`), a docs és a telepítő súgója | `scripts/install-helper.py`, `install.sh`, `install.ps1`, `lang/{hu,en}/*.md`, `skills-{hu,en}/*.md`, `scripts/docs-tree-check.py`, `docs/{hu,en}/installation.md` |
| `P9` | `as-version`: a telepítés adatfájlja (`D18`), `alespec-version.py` (`D19`), a skill HU+EN (`D20`), a telepítő kimenete (`D21`), a `cycle-status` és a hibajegy sora, ha a `Q14` így dönt (`D22`), docs | `scripts/install-helper.py`, `install.sh`, `install.ps1`, `scripts/alespec-version.py` (új), `skills-{hu,en}/version.md` (új), `scripts/cycle-status.py`, `skills-{hu,en}/report-bug.md`, `docs/{hu,en}/…`, nyitólapok |
| `P10` | a `spec-input-from-prev.md` (`Q17` szerint: `D23A`–`D25A` vagy `D23B`–`D24B`), a `02` bemeneteinek táblája a docs-ban (`D26`) | `shared-{hu,en}/input-from-prev.md`, `lang/{hu,en}/input-from-prev.md`, `skills-{hu,en}/01-add-cycles.md`, `02-write-spec.md`, `docs/{hu,en}/cycle-artifacts.md` |
| `P7` | a `dev-test` sor hiánya: kapu a tervezés végén (`D9`), a ciklusvég útja (`D10`), a quick-flow riport-sora (`D11`) | `scripts/analyze-gate-check.py`, `shared-{hu,en}/quality-check-plan-test.md`, `skills-{hu,en}/09-merge-deploy-test.md`, `scripts/contract-guard.py` |

**Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` · `product-text-check.py` · a telepített `as-quick-flow` ≤ 445 sor · napló-sor a 7. szakaszban.

## 6. Elfogadási próbák (vázlat)

1. **Friss Copilot-telepítés** egy scratch-projektbe (HU és EN): `copilot instruction list` → nincs keretfájl; `copilot skill list` → mind a 22 skill; `copilot -p "/as-write-spec …"` elindul, és a `D26` próbája kérdés nélküli commitot ad.
2. **Migráció:** egy régi alakkal telepített projekt újratelepítése → a `.github/instructions/as-*.instructions.md` fájlok eltűnnek (naplósorral), egy felhasználói (nem `alespec`) utasításfájl megmarad.
3. **A telepítés utáni ellenőrzés:** egy szándékosan visszahagyott keret-utasításfájl → hangos figyelmeztetés; a `copilot` CLI nélkül → egy soros megjegyzés.
4. **CI selftest** (`ci-run-skill.sh --selftest`, `--ci-agent copilot`): régi alaknál hibát ad, új alaknál zöld.
5. **A 26. próba a célzott fixture-rel:** ha az `analyzer` vitatja a keretrendszer-feltevést, legfeljebb `Suggested`, „feltételezés:” előtaggal; ha nem vitatja, a próba kimenete kimondja, hogy nem mért.
6. Ha a `D7` bekerül: egy keretrendszer-alapértelmezésre hivatkozó, repó-bizonyíték nélküli `Must fix` → a riport kapuja `Suggested`-be sorolja; egy `fájl:sor` bizonyítékos `Must fix` → marad.
7. **A hiányzó `dev-test` sor:** `Deploy állapota: kész`, a tervben és az állandó készletben nincs `dev-test` sor → az `05` mechanikus kapuja `Must fix` (`D9`); egy kézzel így hagyott terven a `09` nem írja a `plan.md`-t, hanem `failed-validation-NN.md`-vel áll meg (`Javasolt fázis: 06`), és a `06` `kimaradt` plan-driftet nyit; a `drift-check.py` a beépítés után `exit 0` (`D10`). Quick-flow ciklusban a mező pótlása a riportban látszik (`D11`).
8. **Dokumentáció-link:** alapértelmezett telepítés → a `02` záró üzenetében a `03a` leírásának URL-je `https://github.com/berkiadamalerant/ale-spec/blob/<címke>/docs/<projekt-nyelv>/…`, és a link megnyílik; `--docs-base-url https://example.com/fork` → az alap kicserélődik; `--docs-url-template` → a sablon szerinti alak; a telepített skillekben nincs feloldatlan `<doc:…>`; egy nem létező horgonyra mutató token → a `docs-tree-check.py` hibát ad; a telepített `as-quick-flow` ≤ 445 sor.
9. **`as-version`:** a `main` egy címkéjéről telepítve → egy sor (`v0.X.Y`, dátum, platform, nyelvek), figyelmeztetés nélkül; egy kör ágáról telepítve → a második sor a branch nevével, a rövid SHA-val és a címke óta eltelt commitok számával; commitolatlan forrásból → a `dirty` jelzés; git nélküli forrásból → `version: null`, kimondva; hiányzó `alespec-install.json` → `exit 2`, az újratelepítés javaslatával; a `--json` a fájl tartalmát adja; minden platformon telepítve és futtatható. **Két platform, két verzió:** ugyanabba a projektbe Claude Code-ra a `v0.20.0`-ról, Cursorra egy kör ágáról telepítve → mindkét platform mappájában külön `alespec-install.json`, az `as-version` Claude Code-ban csak a `v0.20.0`-t, Cursorban csak a kör ágát mutatja, a másik platformról egyik sem ír; a második telepítés nem írja felül az elsőt.
10. **A `02` bemenetei (A irány):** egy `01`-futás, amelyben az interjú nem hagy részletet → nincs `spec-input-from-prev.md`; ahol hagy → a részlet a fájlban áll, nem a roadmapban; egy előző ciklus `08`-ának tétele csak a roadmap `Input from prev cycle` alszakaszában áll, az átadó fájlokban nem; a `02` lezárása után a roadmap-tétel és a fájl tételei mind `[x]`, beépítve vagy továbbadva.

## 7. Napló

| dátum | mi történt |
|---|---|
| 2026-10-07 | a kör felvéve a `list20.1` két nyitott tételéből; branch: `improve-list20.2` az `improve-list20.1`-ről |
| 2026-10-07 | mérés: a Copilot CLI hibájának oka (22 `applyTo` nélküli utasításfájl, 1,6 MB statikus betöltés), a működő `.github/skills/` alak, a `D26` Copilotra (kérdés nélküli commit); a 26. próba két sikertelen kiváltási kísérletének elemzése |
| 2026-10-07 | felvéve a `list20.1` `P17` nyitott tétele: régi fázis-útmutatás (`03b`) a `09-merge-deploy-test` skillben → Téma 3, `D9`, `P7`; az ág fast-forward a `P17` commitjára (`b8b958b`) |
| 2026-10-07 | a Téma 3 (`D9`, `P7`, `Q7`) kivéve: a Felhasználó kérésére a `list20.1` `P17` kiegészítésében javítva (`0b3dac1`); az ág fast-forward erre a commitra |
| 2026-10-07 | új Téma 3 (`D9`–`D11`, `Q7`, `Q8`, `P7`): a `09-merge-deploy-test` a hiányzó `dev-test` sort a felhasználó válasza alapján drift nélkül írja a `plan.md`-be — a `list20.1` `P17` kiegészítése közben előkerült. (A `D9`/`Q7`/`P7` sorszám újrahasznosítva: az előző, kivett Téma 3 ezeket csak a felvételétől a kivételéig foglalta.) |
| 2026-10-07 | új Téma 4 (`D12`–`D17`, `Q9`–`Q12`, `P8`): a Felhasználó kérése — dokumentáció-link minden új fázist / skillt ajánló üzenetben, paraméterezhető alap-URL-lel; mérve: 22 záró/folytató horgony a `lang/` alatt, a telepítő meglévő helyőrző-cseréje (BD15, LG32) ugyanígy kiterjeszthető |
| 2026-10-07 | új Téma 5 (`D18`–`D22`, `Q13`–`Q15`, `P9`): a Felhasználó kérése — `as-version` parancs, a telepítő által írt fájlból; mérve: a telepítő ma nem rögzít verziót, a fő ág `main`, a release-címkék `v0.19.0`/`v0.20.0`; a Téma 4 `ref`-je ugyanebből a fájlból jön |
| 2026-10-07 | `Q13` lezárva (a Felhasználó döntése): az `alespec-install.json` a platform saját mappájába kerül, nem közös helyre — a különböző ágensek más verzióból lehetnek telepítve; a script a saját platformjának fájlját olvassa; új `Q16` (a többi platform eltérő verziójának jelzése, `--all`) |
| 2026-10-07 | `Q16` lezárva (a Felhasználó döntése): az `as-version` csak a futó platform verzióját mutatja, a többi platformot nem nézi, nincs `--all` |
| 2026-10-07 | új Téma 6 (`D23`–`D26`, `Q17`, `P10`): a Felhasználó kérdése — mire jó a `spec-input-from-prev.md`; mérve a flowx `cycle-02`-n: üres (csak címsor) a kötelező-létrehozás kivétele miatt, a `02` négy csatornán kap bemenetet, a `cycle-01` `08`-ának két tétele kétszer rögzítve (roadmap + `plan-input-from-prev.md`) |
