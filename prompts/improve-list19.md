# Az `05-analyze` javító hurka: a hívó átadása, a fixerek fegyelme és lépéshatára — a `plan-fixer` 82 perces futása nyomán

> **Állapot: SPECIFIKÁCIÓ ALATT (2026-10-05), a P1 mérések lefutottak.** A fixer és az orchestrátor futási naplója előkerült (`2.1/b`), és több ponton átírta a jelentés okait: a fő ok az orchestrátor saját, hibás konkrétumokkal kiegészített utasítása volt, a lassulás pedig a szolgáltatói oldalon keletkezett. Végrehajtás nem indult; a prompt, a script, a doksi és a meta-prompt érintetlen. **Nyitott kérdés és nyitott mérés nincs**: a `Q1`–`Q5` lezárva (5. szakasz); a lista a végrehajtás jelére vár.
>
> | téma | állapot | döntések | lezárt kérdés |
> |---|---|---|---|
> | 1. **a hívó oldal: szó szerinti átadás többlet-konkrétum nélkül, élő riport** — a napló szerint a fő ok | specifikálva | `L19-D3` | `Q3` |
> | 2. a fixer fegyelme: a kapu mint ítélőszék, a szerkesztés horgonya, ellentmondó utasítás kezelése | specifikálva | `L19-D1` | — |
> | 3. lépéshatár és elakadás-kezelés | specifikálva | `L19-D2` | `Q2` |
> | 4. a fixer promptja: az ellentmondó pontok most, a méret később | specifikálva | `L19-D5` | `Q1`, `Q5` |
> | 5. az Antigravity EN tükör eszközlistája | specifikálva | `L19-D4` | `Q4` |
> | 6. a gépi tábla két szabályának hangja (TP4/b, EV1–EV5) | specifikálva | `L19-D7` | — |
>
> *(Források: a hibajelentés `tmp/anlize-bug-report.md` — a `tmp/` gitignore-olt, ezért a lényege az 1–2. szakaszban szerepel —; a projekt `analyze/` mappája: `/home/adam/repositories/OTP/sajat/flowx-token-exchange-java/specs/cycle-01-skeleton-health-deploy/analyze/`; a fixer és az orchestrátor futási naplója (útvonal: `2.1/b`). A tételes pipálólista: `prompts/improve-list19-tasks.md`; branch: `improve-list19`.)*

---

## 0. Hogyan használd ezt a dokumentumot

- **0.1** a kör hatóköre, **1.** az indíték, **2.** a mért állapot (a jelentés állításai külön táblában, megerősítve vagy cáfolva), **3.** a döntések (melyik a Felhasználóé, melyik ágens-javaslat — a 3. szakasz eleje mondja meg), **4.** az elvetett alternatívák, **5.** a lezárt kérdések és a hátterük, **6.** a végrehajtás sorrendje és az ellenőrzés, **7.** a napló.
- A specifikálás alatt csak ez a fájl és a `-tasks.md` párja íródik; a végrehajtás csomagonként, a Felhasználó jelére indul. A napló lépés-sorszámai mindenhol a napló `step_index`-ei (2.1/b).

## 0.1 A kör hatóköre

Az `05-analyze` önjavító hurkának `plan-fixer` ágense egy három tételes, jól körülhatárolt listán (`AC-03`, `AF-05`, `AF-06`) **45 eszközhívással és 82 perc alatt** sem végzett (a jelentés 90 lépést írt — 2.1), és a Felhasználónak kellett leállítania. A kör célja, hogy az `05` orchestrátora a fixernek **ne adjon ellentmondó utasítást** (a napló szerint ez indította el a csúszást), és hogy a fixerek (`spec-fixer`, `plan-fixer`, `tasks-fixer`) **ne tudjanak ilyen módon elcsúszni**, és ha mégis elakadnak, **jelentsenek, ne keressenek tovább**. Ide tartozik a fixerbe is beemelt két gépi-tábla szabály hangja is (TP4/b, EV1–EV5): a szabály marad, a riasztó elbeszélés megy (`L19-D7`).

**Nem tartozik ide:** az `implement-fixer` és a `review-fixer` (a 06 fix-módját használják, tesztet futtatnak, a futtatás a dolguk); az `analyzer` és a többi diagnoszta; a szolgáltatói oldali késleltetés (2.8). A jelentés „3–4 KB-os fixer" javaslatát **nem** vesszük át (4. szakasz, `Q1`).

## 1. Az indíték

2026-10-05-én a `flowx-token-exchange-java` `cycle-01` ciklusának `05-analyze` hurka a 3. iterációban három, a Felhasználó által jóváhagyott tételt adott a `plan-fixer`-nek (Antigravity CLI, `flash` tier, `low` effort):

- `AC-03` — a gépi futtatási táblából hiányzik a lokális `rest-e2e` sor;
- `AF-05` — ellentmondó konténer-image tag (`0.0.0-…` ↔ `${APP_VERSION_TAG}-…`);
- `AF-06` — a Gradle wrapper inicializálása hiányzik a `[P-BUILD]`-ből.

A jelentés szerint a fixer a 11–39. lépésben (28 lépés) az `analyze-gate-check.py` forrását fejtette vissza `python3 -c` egysorosokkal, később mikroszerkesztésekbe és három `replace_file_content` hibába futott, és a lépések közti idő 19–20 percre nőtt. A Felhasználó 21:08-kor leállította (1 óra 21 perc 55 mp, 90 lépés, ~81 500 token kontextus).

**A futási napló szerint (`2.1/b`) a kép más:** a 90 „lépés” 90 naplósor, azaz **45 eszközhívás**; a script-olvasás 11 hívás és kb. 50 másodperc volt; a fixer az első 29 hívást **5 perc alatt** végezte el (17:46–17:51Z), ebből 3 szerkesztés volt; a többi szerkesztés a lassú sávba esett. A 82 percből ~75 a szolgáltatói oldal lassulása volt (percekig tartó `view_file` is), amely ugyanabban az idősávban az orchestrátort is megakasztotta. A script-olvasást az orchestrátor üzenetének a tervnek ellentmondó konkrétumai indították el.

## 2. A mért mai állapot

### 2.1 A jelentés állításai, egyenként (mérve 2026-10-05)

| a jelentés állítása | mért | ítélet |
|---|---|---|
| a `plan-fixer` rendszerprompja 76 594 bájt | a projekt telepített `.agents/agents/plan-fixer/agent.json`-ja **76 594 B** (EN telepítés, 2026-10-05 13:25); a mai repóból épített: **77 387 B** (HU), **76 116 B** (EN); Claude-fa: 77 498 B | igaz |
| a méret oka a teljes `03a`/`03b` szabályrendszer beemelése | a 77 KB: ~5,7 KB wrapper + beemelt blokkok ~62,9 KB (2.2) | igaz |
| a TP4/b szövege ijesztő, és ez vitte a fixert a script olvasására | a szöveg megvan (`shared-hu/quality-check-plan-test.md:15`: *„nem hibaüzenetet ad, hanem rossz cellákat használ … így tűnt el nyom nélkül egy egész `dev` teszt-kategória”*); a napló szerint viszont a fixer **az orchestrátor üzenete és a terv közti ellentmondás** miatt nyitotta meg a scriptet (`2.1/b`, 15. és 17. lépés gondolatmenete) | **cáfolva mint fő ok**; a hang hozzájárulhatott |
| a promptok nem tiltják a segédszkriptek olvasását | a `plan-fixer.md` és a `fix-mode-plan.md` teljes egészében olvasva: nincs ilyen szabály; a beépített prompt a scriptekről csak a kapu futtatásánál és az útvonal-konvenciónál beszél | igaz |
| nincs lépés- vagy elakadás-korlát | a fixerben csak a kapu-újrafuttatásra van korlát (*„legfeljebb két körben”*, `plan-fixer.md:45`); az `05` `max X = 3` iterációja a hurkot, nem a fixer futását fogja | igaz |
| 90 lépés | a napló 90 sora fele modell-válasz, fele eszköz-eredmény: **45 eszközhívás** | félreolvasás |
| a normál lefutás 4–6 lépés | **nem igaz.** A fixer a szerkesztés előtt 5 hívással olvasta a tervet és a kérdésfájlt, 2-vel futtatta a kaput; a tényleges futásban 8 sikeres szerkesztés készült (és 3 hibás), az `AF-05` utolsó helye pedig még hátra volt — az `AF-05` öt helyen érintette a tervet. Egészséges futás: **~25–30 hívás** egy ilyen listán | cáfolva (a „12 hívás” korlát egy egészséges futást is megállítana) |
| a kontextus mérete miatt lett 19–20 perces a lépések közti idő | **cáfolva (`2.8`):** ~80–94 ezer tokenes kontextussal a 69–87. lépés másodpercek alatt futott; a lassú hívásoknál a gyorsítótár kiürült (`cache_read_tokens: 0`), és maga a **`view_file` eszköz is 5–7 percig futott**; ugyanebben az idősávban az orchestrátor is 17 percet állt | cáfolva |
| a `run_command` egyetlen deklarált célja a kapu futtatása volt | a prompt eszközhasználatról egyáltalán nem szól; az EN tükör a `run_command`-ot cél nélkül adja (2.6) | pontatlan |
| a fixer kapu-szkript olvasása „25 lépés” | **11 hívás** (1 `view_file` + 10 `python3 -c`), 17:46:41–17:47:31Z, kb. 50 mp, ~12–16 ezer token a kontextusba | túlzás |
| a mikroszerkesztés okozta a három szerkesztési hibát, mert elcsúsztak a sorszámok | **cáfolva:** a három hibás hívás cél-szövege a **behúzásban** tért el (3 szóköz a fájlbeli 2 helyett, 6 az 5 helyett), mert a fixer a számozott nézetből másolt; a `python3 -c "repr(...)"` ezt tette láthatóvá, és utána a szerkesztés sikerült | cáfolva |
| a négy pontos javítás „véglegesen felszámolja” a jelenséget | semmi nem mér ilyet; a javítás hatását csak egy újrajátszás mutatja (`L19-D6`) | nem igazolt |

### 2.1/b A futási napló (mérve 2026-10-05)

**Források:** a fixer naplója `~/.gemini/antigravity-cli/brain/fc2b3268-78cc-4e43-97ac-374af3dc06b9/.system_generated/logs/transcript.jsonl` (90 sor, 45 eszközhívás), az orchestrátoré ugyanott a `0b78d3a5-1de2-40fd-bb13-2790fdbb21ef` alatt. A számok a naplóból jönnek (`created_at`, `input_tokens`, `cache_read_tokens`, `tool_calls`, `error`). **Számozás:** az „N. lépés” a napló `step_index`-e — a páratlan lépés a modell-válasz az eszközhívással, a páros az eszköz eredménye; a 45 eszközhívás tehát az 1., 3., …, 89. lépés. A „hívás” darabszámot jelent.

**(a) Az orchestrátor üzenete a fixernek (0. sor).** Nem a task-lista szövegét adta tovább, hanem saját „Hogyan javítsd” utasítást írt, a tervnek ellentmondó konkrétumokkal. Az `AC-03`-nál: `TARGET_URL=http://localhost:8080` (a tervben és a TS-05-ben `https://localhost:8080`), és `Riport: test-runs/rest-e2e/<timestamp>/local/` — ez **a cikluson kívüli futtatás útvonala**, amit a keret ciklus-bizonyítéknak kifejezetten tilt, ráadásul `Riport` nevű oszlop a gépi tábla sémájában nincs. Az `http` már az orchestrátor által írt `analyze-task.md`-ben is szerepel; a riport `Hogyan lenne helyes` mezője csak annyit mond: *„a helyi szerverre mutató `TARGET_URL`-lel”*. Az orchestrátor tehát a riportnál konkrétabb, és **hibás** célállapotot adott át.

**(b) Ezért olvasta a scriptet.** A fixer gondolatmenete: 15. lépés — *„a távoli sor `Result file`-ja egy lehetségesen hibás útvonalra mutat”*; 17. lépés — *„az utasítás `http`-t ír, a `plan.md` `https`-t; ki kell deríteni, melyik a helyes”*. Ezután nyitotta meg az `analyze-gate-check.py`-t, és 10 `python3 -c` hívással kereste a gépi tábla szabályait (`machine_run_table`, `KT2`, `EV2`, `check_run_table_schema`, `check_run_table_phase`). A 45. lépésben jutott a döntésre: *„biztonságos szervernél a `TARGET_URL` `https://localhost:8080` kell legyen”* — vagyis a terv nyert az utasítással szemben. A hiba helyesen dőlt el, csak drágán.

**(c) A menet.** 1–9: a terv négy szeletben (az 1–160, 200–370, 450–600, 600–757. sor) és a kérdésfájl. 11, 13: a kapu kétszer (`--plan-only` az orchestrátor kérésére, és teljes módban a saját promptja szerint), mindkettő tiszta. 17–37: a script. 39–45: tervrészek keresése, a `tasks.md` két szelete, egy `git grep` (a platform jogosultság-kérése elutasította, 1 perc várakozás). 47–87: **11 szerkesztés** (státusz, Érintett komponensek, koordináta-tábla, `[P-BUILD]`, `[P-DOCKER-BUILD]` ×4 próbálkozás, deploy, TS-05 előfeltétel, gépi tábla), ebből 3 hibás (behúzás, 2.1), a köztük lévő 73., 77., 81., 85. lépés `python3 -c` sorolvasás. 89: a terv 511–535. sorát kérte le — ez az `AF-05` utolsó, `plan.md:531`-es előfordulása, tehát **a fixer még a feladaton dolgozott**, nem kalandozott. Ennél a lépésnél állt meg, és 18 perc múlva leállították.

**(d) Az idő.** Az 57. lépésig (a 29. hívás, 17:50:57Z) minden hívás másodpercek alatt lefutott. Utána: modell-válasz 13,5 perc (59.), 14 perc (61.), 12 perc (65.); eszköz-futás: `replace_file_content` 6 perc (60.), **`view_file` 4,8 perc (62.) és 7 perc (66.)**. Ezeknél a lépéseknél `cache_read_tokens: 0`, az egész kontextus (81–90 ezer token) gyorsítótár nélkül ment ki. A 69. lépéstől a gyorsítótár újra élt (`cache_read` ~86–94 ezer), és a hívások ugyanekkora kontextussal ismét másodpercek alatt lefutottak — egészen a 89.-ig (`cache 0`, 101 ezer token, nem tért vissza). Ugyanebben a sávban az orchestrátor maga is 17 percet állt (a naplójának 375. és 377. lépése közt, 18:19:29 → 18:36:09Z).

**(e) Az eszközlista.** Az EN tükör `plan-fixer` `toolNames`-éből hiányzik a `replace_file_content`, a fixer mégis hibátlanul használta — az Antigravity **nem kötelező listaként** kezeli a `toolNames`-t (2.6).

**(f) A kontextus összetétele ~80 ezer tokennél** (a `cache_read` növekedéséből): rendszerprompt és üzenet ~12 ezer (az első hívás `input_tokens`-e 12 124), a terv teljes olvasása ~20 ezer, a script ~12–16 ezer, a kapu kimenetei ~4 ezer, a többi a szerkesztések visszajelzése és a gondolatmenet.

### 2.2 A `plan-fixer` összetétele (HU, bájt)

| rész | bájt |
|---|---|
| a wrapper (`agents-hu/plan-fixer.md`) | 5 730 |
| `fix-mode-plan.md` — a fix-mód szabályai | 5 807 |
| `quality-check-plan-code.md` + `quality-check-plan-test.md` — a kapuk (a **javított részekre**) | 13 094 + 16 220 |
| `test-scenario-design.md` — a `TS-NN` forgatókönyvek **létrehozásának** receptje (TD0–TD7) | 11 796 |
| `write-boundary.md` | 5 999 |
| `dereferencing.md` + `spec-artifact-transfer.md` | 4 627 + 4 866 |
| `python-cmd.md` | 460 |
| összesen a forrásokban / telepítve (kiírt nyelvi tokenekkel, figyelmeztetéssel) | ~68,6 KB / 77,4 KB |

A másik két dokumentum-fixer: `tasks-fixer` 33,8 KB, `spec-fixer` 29,1 KB; a 06 fix-módját használóké `implement-fixer` 15,4 KB, `review-fixer` 15,7 KB (HU, Antigravity). A kapuk (38%) a TP4/b-t is hordozzák — éppen azt az oszlop-sémát, amelyet az `AC-03` új sorának be kellett tartania.

### 2.3 A kapu önmagyarázó — a script olvasására nem volt szükség (mérve)

A projekt tervének egy másolatán (scratchpad) a lokális `rest-e2e` sorból egy cellát töröltem, és lefuttattam az `analyze-gate-check.py --plan-only`-t. A kimenet néhány másodperc alatt négy blokkoló megállapítást adott, mindegyik megnevezi a hibás cellát **és a helyes alakot**:

- `G-01 [TP4/b]` — az `Eredményfájl` oszlopban nem útvonal áll, *„a tábla oszlopai eltolódtak … Az oszlop értéke útvonal”*;
- `G-02 [PH1]` — a `Fázis` cella üres, tételesen felsorolja az érvényes értékeket és egy példát;
- `G-03 [EV3]`, `G-04 [EV5]` — a cél-host a parancsban nem látszik / lokális cím.

Következmény: **szerkesztés → kapu → a kimenet szerint javítás** tévedés nélkül vezet a helyes sorhoz. A fixer előre, a script forrásából akarta bebizonyítani, hogy a szerkesztése át fog menni — erre a kapu futtatása olcsóbb és pontosabb.

### 2.4 Nincs tiltás, nincs vészfék, és a szerkesztés cél-szövege törékeny

- A `plan-fixer` nem mond semmit arról, **hogyan** olvas és szerkeszt (eszköz vagy shell), arról, mit tegyen, ha egy szerkesztés meghiúsul, és arról sem, mikor kell leállnia.
- A három hibás szerkesztés oka a **behúzás** (2.1, 2.1/b): a számozott nézet (`<sorszám>: <sor>`) után a fixer rossz számú szóközt másolt a cél-szöveg elejére. A sorszám-elcsúszás (az `analyze-task.md` `Hol` mezője a diagnózis pillanatáé) elvben ugyanilyen hibát adhat, de **ebben a futásban nem ez történt**. A jelentés „tilos a mikroszerkesztés” szabálya egyiket sem orvosolja.
- A kényszerített leállítás után a lemezen: a `plan.md` módosított (a három tétel már benne van, pl. `plan.md:493`), az `analyze-task.md` iter-03 viszont `3 nyitott · 0 javítás alatt`. Egy újrainduló fixer ezért azt hinné, hogy a tétel nyitott.

### 2.5 A fixer-fegyelem szerepe a keretben

A fixer **nem** tervező (`fix-mode-plan.md`: *„szűkített belépő”*, a lezárt kérdéseket megőrzi). A hurok egyik tervezési elve: a gépiesen eldönthetőt script, nem LLM dönti el — ez a kapu. A fixer által felfedezett „saját ellenőrzés” (a parser visszafejtése) ugyanezt duplikálja egy kisebb modellel.

### 2.6 Az Antigravity tükör eszközlistája (`toolNames`) — HU és EN eltér (mérve)

A `prompts/agents-{hu,en}/gemini-agent/*/agent.json` `toolNames` listája:

| ágens | HU | EN |
|---|---|---|
| `plan-fixer`, `spec-fixer`, `tasks-fixer` | `view_file`, `list_dir`, szerkesztő eszközök (`Edit`, `replace_file_content`, `multi_replace_file_content`, `write_to_file`), `grep_search`, `run_command` (`plan-fixer`: + `Glob`) | `view_file`, `list_dir`, `grep_search`, `run_command` — **szerkesztő eszköz nélkül** |
| `implement-fixer`, `review-fixer` | szerkesztő eszközök + `grep_search` + `Glob` + `run_command` | `view_file`, `list_dir`, `grep_search` — **sem szerkesztő eszköz, sem `run_command`** |
| `test-runner` | `run_command` + olvasók | `view_file`, `list_dir`, `grep_search` — **`run_command` nélkül** |
| `doc-sync-planner` | olvasók + `run_command`, `Glob` | csak olvasók |
| `reviewer` | olvasók + `run_command` | csak olvasók |
| `researcher` | olvasók + `Glob` | csak olvasók |
| `analyzer`, `analyzer-exec`, `test-reviewer` | egyezik | egyezik |

A 12 ágensből **9-nél** tér el a két lista.

A `sync-gemini-agents.py` csak a rendszerprompt szövegét szinkronizálja; a `toolNames`-t nem, és a `lang-parity-check.py` sem fedi. **Melyik az újabb (mérve, `git log -S`):** egyik sem — a két tükör `toolNames`-e az `init commit` (2026-09-28) óta változatlan; azóta a tükrökhöz csak a `list17` végrehajtása nyúlt (`bc05398`), és az is csak a prompt szövegéhez (a `sync-gemini-agents.py` a `toolNames`-t nem érinti). A HU listák a mért mintákon megfelelnek az `.md` frontmatter `tools:` mezejének (`plan-fixer`: `Bash, Read, Edit, Write, Grep, Glob`; `test-runner`: `Bash, Read, Grep`; a teljes összevetés a végrehajtás része, `D4`); az EN listák a script új-ágens vázának alapértéke (`view_file`, `list_dir`, `grep_search`), néhol egy kézzel hozzáadott `run_command`-dal. Az EN tükör tehát **soha nem kapta meg** a valódi listát.

**Mérve (2.1/b e):** a flowx-projekt EN telepítésében a `plan-fixer` a listán nem szereplő `replace_file_content`-et hibátlanul használta — az Antigravity a `toolNames`-t nem kötelező listaként kezeli. Az EN eltérés tehát **ebben a futásban nem játszott szerepet**; tükör-higiéniai hiba (a lista nem azt mondja, amit az ágens kap), és egy szigorúbb platformverzió alatt valódi hiba lenne.

### 2.7 A hívó oldal: az élő riport nem mutatta a futó fixert

Az `analyze-report.md` fejlécében (`:5`) az áll: *„Iteráció 3 · a felhasználó döntésére vár”*, és a `#### Javítás` blokk (`:236`) *„A javítási lépések a felhasználói döntés után indulnak”* — miközben a fixer már futott. A `05` szabálya szerint (`skills-hu/05-analyze.md:328`, `:338`) a fixer indítása előtt a fejléc lépés-sorának és az érintett tételek `javítás alatt` állapotának frissülnie kell. **Mérve (az orchestrátor naplója, 347–357. lépés):** a Felhasználó válasza után az orchestrátor a döntési tábla egy celláját, az iter-03 `analyze-task.md`-t (`3 nyitott · 0 javítás alatt`) és a `plan.md` státuszát írta, majd elindította a fixert — a fejléc „Aktuális lépés” sora és a `javítás alatt` jelölés **elmaradt**. Az orchestrátor mulasztott, nem a leállítás miatt maradt el. A megszakadás-tűrés (a meta-prompt 13. elve) pontosan ezen a nyomon épül.

**Az átadás tartalma (2.1/b a):** az orchestrátor a riportnál **konkrétabb** célállapotot írt az `analyze-task.md`-be (`http://localhost:8080`), és a fixernek küldött üzenetbe még egy keretidegen elemet is tett (`Riport: test-runs/…`). Ez két szabályt sért: a riport tételeit **szó szerint** kell átvenni (`05-analyze.md:352`), és a `Hogyan lenne helyes` mező *„nem a te tervezési döntésed”* (`:350`). A fixer csak ezért kezdett nyomozni.

**Ugyanaz a minta az orchestrátornál:** a saját riportjának kapu-hibájánál (`RC6`) az orchestrátor is a script forrásába nézett (`grep -n -C 10 "RC6" .agents/scripts/analyze-gate-check.py`, naplójának 334–339. lépése).

### 2.7/b A projekt telepítése: melyik változaton futott (mérve, a teljes `.agents/` mappa)

A projekt `.agents/` mappáját (`flowx-token-exchange-java/.agents/`, telepítve 2026-10-05 13:25) összevetettem a mai repóból épített Antigravity telepítéssel (`install-helper.py antigravity . <tmp> en hu`: angol prompt-nyelv, magyar projekt-nyelv — a riportok magyarok):

- **A 12 ágens `agent.json`-ja bájtra egyezik** a mai builddel, a `plan-fixer` is (76 594 B, `flash`, `toolNames`: `view_file`, `list_dir`, `grep_search`, `run_command`). A futás tehát a mai fixer-prompttal történt; a 2.1–2.6 megállapítások a mai állapotra érvényesek.
- **A skillek és a scriptek a `list18` végrehajtása előttiek**: hiányzik a `roadmap-close.py`, a `secrets_env.py`, a `secrets-check.py` és a `sonar_common.py`; 14 skill és 8 meglévő script eltér. Az `as-05-analyze` eltérése egyetlen bekezdés (a `secrets/` őr a záró commit előtt), az `analyze-gate-check.py`-é 83 sor (a `list18` `EV11`/`EV12` figyelmeztetései). Egyik sem érinti a fixer indítását vagy a hurok menetét.
- A jelentés „a legújabb változaton” állítása így az ágensekre igaz, a skillekre és a scriptekre nem; az eset szempontjából ez nem számít, az újrajátszás (`D6`) előtt viszont a projektet újra kell telepíteni.

### 2.8 Ami a kereten kívül marad

**Mérve (2.1/b d): a 12–14 perces modell-válaszok és az 5–7 perces `view_file` futások a szolgáltatói oldalon keletkeztek** (gyorsítótár-kiesés, platform-lassulás; ugyanabban a sávban az orchestrátor is állt). A keret ezt nem tudja kezelni. Amit tud: kevesebb hívás (`L19-D1`, `L19-D2`) és kisebb kontextus (`L19-D5`) — egy gyorsítótár-kiesés ára a kontextus méretével arányos, ezért a script ~12–16 ezer tokenje itt valóban drága volt.

### 2.9 Ellentmondások a `plan-fixer` saját promptjában (mérve)

A wrapper szerint a fixer **a terv mindkét felét** javíthatja, és ezért kapja *„a kód-terv és a teszt-terv kapuját együtt”*. A két beemelt kapu azonban az **író** fázisoknak szól, és két `🔴` pontja ezt a fixert épp a mostani tételektől tiltja el:

- `quality-check-plan-code.md:54` — *„🔴 A teszt-szekciókat NEM te írod. A … `<sec:machine_run_table>` … szekciót **meg sem nyitod**”* — az `AC-03` épp egy gépi táblasor felvétele volt;
- `quality-check-plan-test.md:35` — *„🔴 A kód-felet NEM te írod át. … `<sec:planned_changes>` … nem módosítottad: nincs átírt `[P-…]` bejegyzés”* — az `AF-05` és az `AF-06` épp `[P-BUILD]`/`[P-DOCKER-BUILD]` átírás volt.

További, fix-módban értelmetlen pontok ugyanebben a két blokkban: `CD1` (`quality-check-plan-code.md:44`, a `cycle-design-input.md` feldolgozása), két `IP1` pont (`:45`, `:46`, a `*-input-from-prev.md` fájlok — a fix-mód ezeket *„teljesen figyelmen kívül hagyja”*), `GS2/a` (`:53`) és `GS2` (`quality-check-plan-test.md:18`) (a lezáró kapu nyoma a fejlécben — a fixernek a saját `GS1`-e van). A két szerep-határral együtt hét pont, ~3,8 KB. A napló nem mutatja, hogy a fixer ezekbe ütközött volna, de egy kisebb modellnek ellentmondó `🔴` szabályt adni pont a bizonytalanságot növeli, amely a script-olvasáshoz vezetett.

A `test-scenario-design.md` (TD0–TD7, 11,8 KB) a három tétel egyikéhez sem kellett.

**A másik két dokumentum-fixer (mérve):** a `spec-fixer` a `quality-check-spec.md`-t, a `tasks-fixer` a `quality-check-tasks.md`-t emeli be. Szerep-határ jellegű („nem te írod”) pont **egyikben sincs**; a bemeneti fájlokra vonatkozó, fix-módban értelmetlen pontok viszont igen, és ugyanúgy ütköznek a saját fix-mód szabályukkal (*„A `*-input-from-prev.md` fájlokat fix-módban teljesen figyelmen kívül hagyod”*, `fix-mode-spec.md:10`, `fix-mode-tasks.md:9`):
- `quality-check-spec.md`: `:29` `CD1`, `:30` és `:31` `IP1` (~970 B); a `:14` `KX2` pont a bemenetek közt a `cycle-design-input.md`-t és a `spec-input-from-prev.md`-t is felsorolja — ott csak a felsorolás érintett, a pont maga fix-módban is érvényes;
- `quality-check-tasks.md`: `:27` `IP1` (~300 B).

## 3. Döntések

> **Állapot (2026-10-05):** a Felhasználó döntése (`Q1`–`Q5`, 5. szakasz): a `D2/iv` (60 hívás), a `D3/a` (szó szerinti átadás), a `D4` (EN `toolNames` kapuval), a `D5` (most csak az ellentmondó pontok) és a `plan-fixer` modelljének változatlansága. Ágens-javaslat a mérések alapján, amelyet a Felhasználó a végrehajtás jelével hagy jóvá: a `D1`, a `D2` többi része, a `D3/b`–`e`, a `D6` és a `D7`. **Ezeket ne döntsd el újra másképp** — ha mégis kell, írd oda, mi változott.

- **`L19-D1` — közös fegyelmi blokk a három dokumentum-fixerhez.** Új `prompts/shared-{hu,en}/fixer-discipline.md`, beemelve a `spec-fixer`, `plan-fixer`, `tasks-fixer` wrapperébe (egy szabály, egy hely; a 06 fixerei nem kapják). Tartalma — **platformfüggetlen szóhasználattal** (a prompt-fa a Claude, Copilot, Cursor, Codex és Antigravity telepítésnek közös; `view_file` és hasonló eszköznév nem kerül bele):
  - **(a) A kapu az ítélőszék.** A keret scriptjeinek forrását nem olvasod; a kapu fekete doboz, a kimenete megmondja a hibát és a helyes alakot (2.3). Sorrend: szerkessz → futtasd a kaput → a kimenet szerint javíts. Előre nem bizonyítod, hogy a szerkesztés átmegy.
  - **(b) Az eszköz.** A dokumentumot a fájl-szerkesztő eszközzel írod; shell-parancs (python egysoros, `sed`, `tee`, átirányítás) dokumentumot nem ír. A shell-lel történő **olvasást nem tiltjuk**: a napló szerint a `python3 -c "repr(...)"` volt az, ami a behúzás-hibát láthatóvá tette (2.1/b c).
  - **(c) A cél-szöveg horgonya.** A szerkesztés cél-szövege ne a sor eleji behúzással kezdődjön: egyedi, nem szóközzel kezdődő szövegrészre horgonyozz (a számozott nézetből a behúzás pontatlanul másolható — ez okozta a három hibát). Ha egy szerkesztés „nem található” hibát ad, közvetlenül előtte olvasd újra a pár sort, és rövidebb, egyedi cél-szöveggel próbáld; ugyanazt a cél-szöveget nem küldöd el újra. A kapott sorszámok a diagnózis állapotára vonatkoznak, a szerkesztés közben elavulnak.
  - **(d) A már megtett javítás.** Ha a tétel javítása már a dokumentumban van (megszakadt korábbi futásból), nem írod újra: javítottnak jelented, és kimondod, hogy már megvolt (2.4, utolsó pont).
  - **(e) Ha az utasítás és a dokumentum ellentmond.** Ha az átadott „hogyan javítsd” konkrétuma (cím, útvonal, oszlop) eltér attól, amit a terv máshol rögzít vagy amit a kapu elfogad, **nem nyomozol**: a terv és a séma szerinti alakot írod, a kaput lefuttatod, és az eltérést egy sorban jelented az összefoglalóban (azonosítóval, a két értékkel). A napló szerint épp ez az ellentmondás indította a script-olvasást (2.1/b a–b).
  - **Hang:** egy mondat szabályonként és egy mondat indoklás; nincs felkiáltójeles tiltás, nincs „egy éles ciklusban eltűnt” történet (a TP4/b szövegének hangja ez; a fix-módban nem erősítjük tovább).
- **`L19-D2` — vészfékek, viselkedés-alapon, a blokkban.** A fixer megáll és jelent, ha: (i) három egymás utáni szerkesztése hibára fut; (ii) a keret telepített fájljait nyitná meg — a scripteket (`<platform-scripts-mappa>`), a skilleket vagy az ágens-promptokat (a projekt saját fájljai — `conventions.md`, a terv által hivatkozott forrásfájlok — olvashatók, mert a kapu horgony-verifikációja ezt kéri); (iii) a kapu a második futás után is a saját tételét jelzi (ez a mai szabály, a blokk csak átveszi); (iv) a hívásszáma eléri a **60**-at (`Q2`). A jelentés a **meglévő harmadik ág** (`fix-mode-*`: *„nem tudtam kezelni”*: azonosító + egysoros ok), kiegészítve a már megtett részleges szerkesztések felsorolásával. **Nem** `Knn` kérdés: az döntéshez való, az elakadás nem döntés.
- **`L19-D3` — a hívó oldal (`05-analyze`). A napló szerint ez a fő ok.** (a) **Átadás szó szerint, többlet nélkül.** A fixer üzenete az `analyze-task.md` tételeit és a riport részletes blokkját **szó szerint** viszi (a mai `05-analyze.md:514` ezt mondja, a futás nem így tette); saját „hogyan javítsd”, saját konkrétum (cím, útvonal, oszlopnév, parancs) nem kerül bele. Ugyanez az `analyze-task.md` „Mit kell tenni” mezőjére: a riport `Hogyan lenne helyes` mezőjénél **konkrétabb** nem lehet (a futásban innen jött a `http`). A szabály a két helyen kimondva, a „Fixer-subagent indítása” pontban egy mondatos indoklással: a hívó által kitalált konkrétum ellentmondást szül, és a fixer azt kezdi feloldani. (b) Az átadás egy mondatban kimondja, hogy a `Hol` mezők sorszámai a diagnózis állapotát tükrözik. (c) A fixer indítása **előtt** a fejléc lépés-sora és a tételek `javítás alatt` állapota íródik — mérve elmaradt (2.7); a „Fixer-subagent indítása” pont első lépése lesz, nem egy másik szakasz táblázatának sora. (d) Az orchestrátor maga sem olvassa a scriptek forrását (2.7, `RC6`): a `--report-only` kimenete szerint javítja a riportot. (e) A `docs/{hu,en}/self-healing-loops.md` leírja, mi történik, ha a fixer futását a Felhasználó leállítja: a dokumentum részben szerkesztett lehet, a folytatás az `analyze-task.md`-ből indul, és az újraindított fixer a már megtett javítást megtalálja és jelzi (`D1/d`). A doksi azt is kimondja, hogy a fixer lassúsága lehet szolgáltatói (2.8): leállítás előtt érdemes a fixer naplójában megnézni, dolgozik-e még a feladaton.
- **`L19-D4` — az Antigravity EN tükör eszközlistája igazodik a HU-hoz, és egy kapu őrzi.** A mérce az ágens `.md` frontmatterének `tools:` listája (a HU tükör ennek feleltethető meg), nem a HU tükör mint olyan. A `sync-gemini-agents.py` `--check` módja a `toolNames`-t is összeveti HU↔EN között, eltérésnél DRIFT. Mérve: a lista ma nem kötelező (2.1/b e), tehát ez higiénia, nem az eset oka — de olcsó, és szigorúbb platformverziónál a fixerek nem tudnának írni. Mérve az is, hogy az EN tükör az `init commit` óta a váz alapértékét hordozza (2.6), tehát a javítás a 9 eltérő EN lista kitöltése a HU (= frontmatter) szerint (a másik 3 egyezik). A `sync-gemini-agents.py` ezen felül a `tools:` frontmatterből is ellenőrizheti a listát (egy névleképezési táblával: `Bash` → `run_command`, `Read` → `view_file`, `Edit`/`Write` → a szerkesztő eszközök, `Grep` → `grep_search`, `Glob` → `list_dir`/`Glob`); hogy ez is a kör része legyen, vagy elég a HU↔EN egyezés, a végrehajtáskor a meglévő HU listák és a frontmatter összevetése dönti el.
- **`L19-D5` — a rendszerprompt: előbb az ellentmondások mennek, a vágás utána.** (a) **Most:** a `plan-fixer` a két kapu-blokkot **horgonyos részhalmazként** emeli be (a `shared` blokkok `#horgony` beemelését a telepítő már ismeri, pl. `write-boundary.md#wb-rule`), és kimarad belőle a 2.9 hét pontja: a két szerep-határ (`quality-check-plan-code.md:54`, `quality-check-plan-test.md:35`), a `CD1`, a két `IP1`, a `GS2/a` és a `GS2` (~3,8 KB). A helyükre a wrapper egy mondata: *„fix-módban a terv mindkét felét javíthatod, a `[P-…]` azonosítókat megőrzöd”* (ez a `fix-mode-plan.md` PID1-ével egyezik). Ugyanez a minta a `spec-fixer` és a `tasks-fixer` kapu-blokkján (mérve, 2.9 vége): a `spec-fixer`-ből a `CD1` és a két `IP1` pont, a `tasks-fixer`-ből az `IP1` pont marad ki; a `spec` `KX2` pontja fix-módban a bemenet-felsorolás nélkül kerül be (külön horgonnyal, vagy a felsorolás egy fix-módban kihagyott alpontba kerül át). A `02`, `03a`, `03b` és `04` skill a teljes blokkot kapja tovább (a telepített szövegük bájtra változatlan), így nincs második igazság. (b) **Később (`Q1`):** a `test-scenario-design.md` kivétele és a további vágás az újrajátszás után dől el.
- **`L19-D6` — az ellenőrzés újrajátszással történik, a Felhasználó indításával.** A telepített Antigravity CLI-nek nincs headless módja (`install-helper.py:180`), ezért a próbát a Felhasználó futtatja. Elfogadás: a három tétel javítva; `kapu: tiszta`; **egyetlen** olvasás sem a `.agents/scripts/` alól; **egyetlen** shell-parancs sem ír dokumentumot; az orchestrátor üzenete a task-lista tételeit szó szerint hordja, saját konkrétum nélkül (`D3/a`); a fixer indítása előtt a riport fejléce és a `javítás alatt` állapot frissült (`D3/c`); az eszközhívások száma a `Q2` szerinti határ alatt; nincs 3 egymás utáni szerkesztési hiba. Az **idő nem elfogadási feltétel** — a szolgáltatói lassulás (2.8) a keret hatókörén kívül esik; a naplóból a hívásonkénti idő és a `cache_read_tokens` kerül a jegyzőkönyvbe. Előtte a projekt újratelepítése a kör végén épülő változatra (a mai telepítés skillje és scriptjei a `list18` előttiek, `2.7/b`). A kiinduló állapot egyeztetendő: a projekt 3. iterációs állapota nincs commitolva (a `plan.md` már tartalmazza a javításokat), a másolaton vissza kell állítani a három tétel előtti szöveget — a fixer naplójának szerkesztési hívásai (`TargetContent` → `ReplacementContent`, 47–87. lépés) pontosan megadják, mit kell visszafordítani.

- **`L19-D7` — a TP4/b és az EV1–EV5 ellenőrző pont hangja: a szabály marad, a riasztó elbeszélés megy.** A `shared-{hu,en}/quality-check-plan-test.md` két pontja (`:11` EV1–EV5, `:15` TP4/b) a jelentés két idézetének forrása. Mérve: a `plan-fixer`-be beemelt hét blokkban (`fix-mode-plan`, `quality-check-plan-code`, `quality-check-plan-test`, `test-scenario-design`, `dereferencing`, `spec-artifact-transfer`, `write-boundary`) ez az **egyetlen** „egy éles ciklusban …” elbeszélés (`grep`, HU+EN), a hangja a többi ponténál élesebb (nagybetűs kiemelés, *„nem hibaüzenetet ad, hanem rossz cellákat használ”*, *„nyom nélkül eltűnt egy egész kategória”*). Az átírás:
  - **megmarad minden tény:** az oszlopok sorrendje és nevei, a `Típus` és az `Eredményfájl` megengedett értéke, hogy a `run-tests.py` fix oszlop-pozíciókkal olvas, és **egy mondatban** a következmény (a rossz oszlop-sorrendű tábla rossz cellákat ad a futtatónak, a kapuk nem futnak le); az EV-pontnál a cél-host a parancsban, az elérhetőségi probe, a `localhost`-tilalom;
  - **kimarad:** az esettörténet, a nagybetűs kiemelés, a halmozott következmény-felsorolás; a következmény helyett utalás arra, hogy a kapu (`analyze-gate-check.py`) a hibát a pontos cellával jelzi (2.3) — ez ad a fixernek és a `03b` írójának is egy olcsó utat a bizonytalanságra;
  - **nem változik:** a `03b` skill és a kapu viselkedése; a pont `🔴` jelölése (a többi kötelező ponttal egyező súly); a meta-prompt `7/g` és `7/m` elve, ahol a történet a helyén van (az nem települ).
  A blokkot a `03b` írója és a `plan-fixer` közösen kapja, tehát mindkettőnél hat; a `03b` oldalon a szabályt a kapu (TP4/b, EV3–EV5) méri, így a szöveg itt másodlagos, és a rövidítés nem gyengíti.

## 4. Elvetett alternatívák (indok nélkül ne javasold újra)

- **A fixer promptját 3–4 KB-ra vágni** (a jelentés 3.1 pontja). Elvetve: a 77 KB 38%-a a kapuk szövege; ezekben áll a TP4/b oszlop-séma, az `EV3`–`EV5` és a `KX3` csonkítás-tilalom. A 3–4 KB-os prompt nem tudná, milyen alakú az `AC-03` új sora, és saját oszlopokat találna ki — éppen azt, amit a TP4/b véd. A dokumentum-fixerek promptja ráadásul azért önhordó (a fix-mód és a kapu build-time beemelve), hogy **ne olvassanak fázis-skillt**; egy vékony prompt a skill beolvasására csábítana.
- **„Legfeljebb 12 eszközhívás”** (a jelentés 3.3 pontja). Elvetve: ezen a listán az egészséges futás ~25–30 hívás (2.1); a 12-es határ a tisztességes futást is leállítaná. Helyette viselkedés-alapú vészfékek és egy megengedőbb szám (`Q2`).
- **A „TILOS a mikroszerkesztés” szabály, 3–5 sor kontextussal.** Elvetve: a három hibát a **behúzás** okozta (2.1/b c), nem a szerkesztés mérete; a javítás a behúzás nélküli horgony és a rövidebb újrapróba (`D1/c`). Az `AF-05` öt különböző helyet érintett a tervben — az öt szerkesztés nem mikroszerkesztés, hanem a tétel mérete.
- **A shell-lel való olvasás teljes tiltása** (a jelentés 3.2/2. pontja). Elvetve: a futásban a `python3 -c "repr(...)"` oldotta meg a behúzás-hibát (2.1/b c). A shell nem írhat dokumentumot, és a keret scriptjeit nem olvassa — ez marad (`D1/a`, `D1/b`).
- **A hurok `Knn` kérdésbe tegye az elakadást** (a jelentés 3.3 pontja). Elvetve: a `Knn` döntéshez való; az elakadásnak a „nem tudtam kezelni” ág felel meg, amelyet az `05` teljességi ellenőrzése már kezel.
- **Szó szerint beillesztendő blokk az `analyze-task.md`-ben** (a jelentés 3.4 pontja). Elvetve: **a napló épp ennek az ellenkezőjét mutatja** — az orchestrátor konkrétabb utasítást adott, és a konkrétumai hibásak voltak (`http`, `test-runs/…`, nem létező `Riport` oszlop; 2.1/b a); a fixer ezek feloldásába kezdett. Az `analyzer`-ek és az orchestrátor nem ismerik a TP4/b sémát, a kapu kimenete pedig a pontos alakot úgyis megadja (2.3). Lásd `Q3`, `D3/a`.
- **Az `analyzer`-ek bevonása** a fegyelmi blokkba. Nem része a körnek: a diagnoszták csak olvasnak, a jelentés róluk nem szól.

## 5. Nyitott kérdések

**Nincs nyitott kérdés.** A Felhasználó 2026-10-05-én mind az ötnél az ajánlott választ jelölte meg:

- **`Q1`** lezárva → `D5/a` most (az ellentmondó pontok kimennek), minden további vágás az újrajátszás után.
- **`Q2`** lezárva → a viselkedés-alapú vészfékek mellé **60 hívás** felső határ (`D2/iv`).
- **`Q3`** lezárva → szó szerinti átadás, saját konkrétum nélkül; ellentmondásnál a terv nyer (`D3/a`, `D1/e`). A kész beillesztendő blokk elvetve.
- **`Q4`** lezárva → az EN `toolNames` javítása a kör része, kapuval (`D4`: `sync-gemini-agents.py --check` HU↔EN).
- **`Q5`** lezárva → a `plan-fixer` marad `flash` + `low`; a modellről az újrajátszás után döntünk.

A kérdések háttere, ahogy a döntéskor álltak:

**`Q1` — Mennyit vágjunk a fixerek promptjából, és mikor?**
*Háttér:* a `plan-fixer` 77 KB, a naplóban ~12 ezer token (az első hívás `input_tokens`-e); a beemelt szabályok 63 KB. A jelentés szerint ez a hiba oka, és 3–4 KB-ra vágná. A napló ezt nem igazolja: a fixer az első 29 hívást 5 perc alatt végezte el ezzel a prompttal, a lassulás szolgáltatói volt (2.8), és a TP4/b-t a fixernek az új gépi sorhoz **ismernie kell** (2.2). A prompt mérete egy gyorsítótár-kiesésnél számít, de a ~80 ezer tokenből csak ~12 ezer a prompt.
*Javaslat:* (A) a `D5/a` most (az ellentmondó pontok mennek, ~3,8 KB), a további vágás az újrajátszás után.
*Lehetséges válasz:* (A) a javaslat; (B) mellé már most vegyük ki a `test-scenario-design.md`-t (11,8 KB, −15%) — a három tétel egyikéhez sem kellett (2.9), de egy „nincs elég teszt-lépés” jellegű tétel gyengébb forgatókönyvet kaphat; (C) a jelentés szerinti vékony prompt (nem ajánlott, 4. szakasz).

**`Q2` — Mekkora legyen a fixer felső eszközhívás-határa?**
*Háttér:* a jelentés 12-t javasol. A tényleges futás 45 hívás volt; ebből 11 a script, 3 a hibás szerkesztés, 1 a `git grep` — nélkülük ~30, vagyis egy ilyen három tételes listán az egészséges futás **~25–30 hívás** (2.1). A modell a számlálást hosszú kontextusban pontatlanul tartja, ezért a viselkedés-alapú vészfékek (három egymás utáni szerkesztési hiba, a keret scriptjének vagy más telepített fájljának a megnyitása) megbízhatóbbak.
*Javaslat:* a viselkedés-alapú vészfékek elsődlegesek, mellé egy durva felső határ: **60 hívás** (kb. a duplája az egészséges futásnak; a mostani futás 45-nél még dolgozott a feladaton). A számot az újrajátszás pontosíthatja.

**`Q3` — Kapjon-e a fixer szó szerinti sort az orchestrátortól?**
*Háttér:* a jelentés szerint a fixer azért kutatott, mert csak elvont célt kapott. **A napló az ellenkezőjét mutatja:** az orchestrátor konkrét — és hibás — értékeket adott (`http://localhost:8080` a terv `https`-e helyett, `Riport: test-runs/…` a ciklus `{round}` útvonala helyett, nem létező oszlopnévvel), és a fixer ezek feloldásába kezdett (2.1/b a–b). Szó szerinti sort az `analyzer` vagy az orchestrátor írhatna, de egyik sem ismeri a TP4/b oszlop-sémát.
*Javaslat:* nem; sőt az ellenkező irányt erősítjük (`D3/a`): a hívó a riport szövegét adja tovább, saját konkrétum nélkül; a fixer a célállapotból írja meg a sort, a kapu a kimenetével jelzi, ha nem stimmel (2.3), és ha a hívó mégis ellentmondó konkrétumot ad, a terv nyer és az eltérés jelentve (`D1/e`).

**`Q4` — Az EN tükör `toolNames` hiánya (2.6) ennek a körnek a része legyen-e?**
*Háttér:* a flowx-projektben az EN telepítés futott. Az EN `plan-fixer` listájából hiányoznak a szerkesztő eszközök, az EN `implement-fixer`/`review-fixer` listájából a `run_command`, az EN `test-runner`-éből ugyanez. Mérve: ebben a futásban nem játszott szerepet, mert az Antigravity a listát nem kötelezőként kezeli (2.1/b e); de a tükör nem azt mondja, amit az ágens kap, olcsó javítani, és az eltérést ma semmi nem fogja meg.
*Javaslat:* igen, `D4` szerint.

**`Q5` — Maradjon-e a `plan-fixer` `flash` tier + `low` effort az Antigravity-n?**
*Háttér:* a `models.json` szerint minden fixer `effort: low`, az Antigravity-n `flash` modellel. A célzott szerkesztés pontos munka; egy gyengébb modell hajlamosabb kerülőutakra. Hatása nem mért, a tier-váltás pedig költséggel jár.
*Javaslat:* most maradjon; ha az újrajátszás a `D1`–`D3` után is kerülőutakat mutat, a tier a következő lépés.

## 6. Végrehajtás (a Felhasználó jelére) és ellenőrzés

A végrehajtás **csak a Felhasználó kifejezett jelére** indul. Sorrend (a `-tasks.md` pipái ezt követik):

- **P1 — mérések — KÉSZ (2026-10-05):** a fixer és az orchestrátor naplója (2.1/b), a `toolNames` nem kötelező (2.1/b e), a `05` mulasztása igazolva (2.7), a fixer promptjának ellentmondásai (2.9). Utólag mérve: az EN tükör az `init commit` óta a váz alapértékét hordozza (2.6), a `spec-fixer`/`tasks-fixer` kapu-blokkjában szerep-határ nincs, csak `CD1`/`IP1` pont (2.9 vége). **Nyitott mérés nincs**; ami maradt, az a végrehajtás része (a HU listák ↔ frontmatter összevetése a `D4`-nél, a `03a`/`03b` telepített szövegének bájt-egyezése a `P2c`-nél).
- **P2 — a fegyelmi blokk** (`D1`, `D2`): `shared-{hu,en}/fixer-discipline.md`, beemelve a `spec-fixer`, `plan-fixer`, `tasks-fixer` wrapperébe (frontmatter `shared:` + `INCLUDE`), a gemini-tükrök a `sync-gemini-agents.py`-val; mindkét nyelven.
- **P2b — a két ellenőrző pont hangja** (`D7`): `shared-{hu,en}/quality-check-plan-test.md` `:11` és `:15`; utána a tények listája összevetve a régi szöveggel (semmi nem veszhet el), és a `2.3` gate-mérés megismételve.
- **P2c — a fixer kapu-részhalmaza** (`D5/a`): `#horgony` jelölők a `quality-check-plan-{code,test}.md`-ben (HU+EN), a `plan-fixer` wrapper beemelése a részhalmazokra, a szerep-mondat; a `quality-check-spec.md` (`CD1`, 2 × `IP1`, a `KX2` bemenet-felsorolása) és a `quality-check-tasks.md` (`IP1`) ugyanígy, a `spec-fixer`/`tasks-fixer` wrapperével; a `02`/`03a`/`03b`/`04` skill telepített szövege változatlan (bájtra összevetve előtte–utána).
- **P3 — a hívó oldal** (`D3`) — **a kör legfontosabb csomagja**: `05-analyze` HU+EN (szó szerinti átadás, többlet-konkrétum tilalma a fixer üzenetében és az `analyze-task.md`-ben, a `javítás alatt` mint az indítás első lépése, a scriptek forrása az orchestrátornak sem olvasnivaló).
- **P4 — az eszközlista** (`D4`): az EN `toolNames` igazítása, a `sync-gemini-agents.py` `toolNames` ellenőrzése.
- **P5 — a méret:** a `Q1` döntése szerint most nincs további vágás; az újrajátszás után nyílik újra (`D5/b`).
- **P6 — a dokumentáció:** `self-healing-loops.md` (fixer-fegyelem, vészfék, szó szerinti átadás, megszakított fixer folytatása, a szolgáltatói lassulás felismerése — `D3/e`), `skills-and-agents.md`; HU+EN.
- **P7 — az újrajátszás** (`D6`, a Felhasználó indítja).
- **P8 — a lezárás:** a fejléc állapota, a napló, a `meta-improve-prompts.md` új bekezdése (javasolt tanulság: *a hívó által kitalált konkrétum ellentmondást szül, és a végrehajtó ágens azt kezdi feloldani — ezért a hívó szó szerint ad át, a végrehajtó pedig ellentmondásnál nem nyomoz, hanem a forrás és a séma szerint ír, és jelent; ahol a kapu kimenete elég, ott „a kapu az ítélőszék”; és egy fixer promptjába beemelt kapu-blokkból ki kell venni az író fázisnak szóló pontokat*), a script-tábla frissítése, ha új ellenőrzés született.

Ellenőrzés, csomagonként is, a végén együtt:
1. `lang-parity-check.py` default + `--strict` (az új blokk szerkezete és az imperatívusz-darabszám HU↔EN); `product-text-check.py` (a blokk nem hivatkozhat listára, döntés-azonosítóra, `7/<betű>` elvre); `docs-tree-check.py`; `sync-gemini-agents.py --check`.
2. A három fixer telepített mérete mindkét nyelven és mindkét platformon (Antigravity, Claude) a végrehajtás előtt és után (`install-helper.py` a scratchpadbe); a változás összevetve a `2.2` táblával.
3. A gate-kimenet próbája a scratchpadben (a `2.3` mérés megismételve): a fixer prompt szerinti sorrend (szerkesztés → kapu → javítás) reprodukálható.
4. **Quick-flow:** igaz-e ugyanez a másik úton (a quick-flow-ban nincs önjavító hurok, tehát nincs fixer — a fegyelmi blokk nem kerül bele; a telepített `as-quick-flow` mérete mindkét nyelven ≤ 445 sor marad).
5. **Az agent-szerződés:** a `called_by` listák változatlanok; az új blokk nem lép be a 06 fixereibe.
6. **Megszakadás-tűrés:** az `analyze-task.md` és a dokumentum állapota alapján egy leállított fixer folytatása a skill leírása szerint működik (`D1/d`, `D3/c`).
7. Az újrajátszás (`P7`) eredménye a `-tasks.md`-ben és a naplóban.
8. A `D7` után a `grep -i -E 'éles ciklus|real cycle|live cycle'` a `plan-fixer`-be beemelt hét blokkon (felsorolva a `D7`-ben) üres, és a TP4/b oszlop-sorrendje szó szerint egyezik a `run-tests.py` által olvasott sémával.

## 7. Napló

- **2026-10-05** — a lista megkezdve a Felhasználó kérésére, a `tmp/anlize-bug-report.md` és a flowx-projekt `analyze/` mappája alapján. A jelentés állításait mértem (`2.1`): a prompt mérete, az összetétel és a tiltás hiánya igaz; a „4–6 lépés”, az ok-okozati állítások és a méret–késleltetés kapcsolat nem igazolt. A kapu önmagyarázó voltát a projekt tervének scratchpad-másolatán mértem (`2.3`). Az Antigravity EN/HU `toolNames` eltérése a mérés mellékterméke (`2.6`). Fájlt a 19-es listán kívül nem írtam; a scratchpadben a telepítési próbák (Antigravity HU+EN, Claude HU) és a projekt-másolat maradt.
- **2026-10-05** — a Felhasználó kérésére (*„amit szerinted javítani kell, azt tedd bele”*) a 6. téma felvéve: `L19-D7` (a TP4/b és az EV1–EV5 pont hangja). Mérve: a fixerbe beemelt hét blokkban ez az egyetlen esettörténet (HU+EN). A méret (`D5`, `Q1`) továbbra is mérés utáni döntés — ennél többet ma nem tartok indokoltnak, mert a vágás tartalmat veszítene (4. szakasz).
- **2026-10-05** — **P1 mérések (a Felhasználó jelére: „kezd a mérést”).** Előkerült a fixer (`fc2b3268…`) és az orchestrátor (`0b78d3a5…`) futási naplója a `~/.gemini/antigravity-cli/brain/` alatt. A jelentés okait a napló több ponton cáfolta (2.1, 2.1/b): 45 hívás, nem 90 lépés; a script-olvasás 11 hívás és 50 mp; a fő ok az orchestrátor hibás többlet-konkrétuma (`http`, `test-runs/…`); a három szerkesztési hiba a behúzás miatt történt; a lassulás szolgáltatói (gyorsítótár-kiesés, percekig tartó `view_file`, az orchestrátor is állt); a `toolNames` nem kötelező; az orchestrátor nem írta ki a `javítás alatt` állapotot. Új mérés: a `plan-fixer` saját promptjában két ellentmondó `🔴` szerep-határ (2.9). Módosult: `D1/b`, `D1/c`, új `D1/e`; `D3` (fő ok, új `a` és `d`); `D4`; `D5` (konkrét első lépés); `D6` elfogadás; `Q1`–`Q4`; a 4. szakasz. Fájlt a 19-es listán kívül nem írtam.
- **2026-10-05** — `Q1`–`Q5` lezárva (a Felhasználó döntése, egyenként, mind az ajánlott válasz): `D5/a` most, a vágás később; 60 hívás; szó szerinti átadás; EN `toolNames` kapuval; `flash` + `low` marad. A lista nyitott kérdés és nyitott mérés nélkül áll, a végrehajtás jelére vár.
- **2026-10-05** — a maradék két mérés (a Felhasználó kérésére): (1) a `toolNames` HU/EN eltérése az `init commit` óta áll, az EN a váz alapértéke (2.6, `D4` pontosítva); (2) a `spec-fixer` és a `tasks-fixer` kapu-blokkjában nincs szerep-határ, csak fix-módban értelmetlen `CD1`/`IP1` pont (2.9, `D5/a` pontosítva). Nyitott mérés nem maradt.
- **2026-10-05** — a Felhasználó kérdésére a projekt teljes `.agents/` mappáját összevetettem a mai builddel (`2.7/b`): az ágensek bájtra egyeznek, a skillek és a scriptek a `list18` előttiek, és az eset szempontjából ez nem számít. Az újrajátszás előtt újratelepítés kell (`D6`).
- **2026-10-06** — branch `improve-list19` és a `prompts/improve-list19-tasks.md` pipálólista elkészült (a Felhasználó jelére). Konzisztencia-ellenőrzés a két fájlon: javítva a hívás- és lépés-számozás keveredése (új számozási szabály a 2.1/b elején), a „90 eszközhívás” (helyesen 45), a „3 tétel nagy része az 5. percre” (helyesen 3 szerkesztés), a „11 szerkesztés kellett” (8 sikeres + 3 hibás), a 2.7/b skill- és script-számai (14 és 8), a 2.6 táblája (9 eltérő ágens, nem 12), a `D2/ii` vészfék (a projekt saját fájljai olvashatók, a keret telepített fájljai nem), a `D5` hatóköre (a `02`/`04` skill is változatlan), a `D13` belső hivatkozás feloldása, a 6. szakasz elavult `P2c`/`P5`/`P8` sorai; a 3. szakasz pontosan mondja meg, mi a Felhasználó döntése és mi ágens-javaslat.
