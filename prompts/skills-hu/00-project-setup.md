---
phase: 00
name: as-project-setup
description: "(descriptions.json)"
prerequisites: []
output:
  - "conventions.md (projekt gyökér)"
prev: null
next: as-add-cycles
subagents:
  - "agents/as-researcher.md"
shared:
  - "shared/subagent-missing.md"
---
# 00 — Projekt-beállítás
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE-TRAINING:shared/training-setup.md -->
<!-- INCLUDE:shared/context-check.md -->

---

Ez a prompt új projekt indulásakor fut le először, és **bármikor újrafuttatható** — például a deploy utólagos beállítására (lásd „Az argumentumok”). Célja a projekt konvencióinak rögzítése, amelyekre az összes fejlesztési ciklus (02–09) hivatkozni fog.

**A motor és te.** A beállítás **motorja** a `./alespec setup-engine` (Windowson `.\alespec.ps1 setup-engine`; ugyanaz, mint `python3 <platform-scripts-mappa>/setup-engine.py`): ő tudja a kérdéseket és a sorrendjüket, a repóból felismerhető javaslatokat, a megengedett értékeket, a `conventions.md` és a többi fájl alakját, a próbákat, a minőségi ellenőrzést és a commitot. Az állapota a lemezen van (`.alespec-requests/setup-state.json`), ezért egy megszakított futás ott folytatódik, ahol abbamaradt. **Te közvetítesz:** a motor kérdését a felhasználó nyelvén, a közös kérdés-alakban teszed fel, a választ visszaadod neki, és elvégzed az ítéletes lépéseket (M1–M7, lent), amelyekhez a repó megértése vagy a felhasználó szabad szövege kell. **Saját szabályod a kérdések sorrendjére és a fájlok alakjára nincs:** a `conventions.md`-t nem írod kézzel, kérdést nem hagysz ki és nem találsz ki — amit a motor nem kérdez, az nem a te döntésed.

---

## Az argumentumok

- **nincs argumentum** — új projektben a teljes beállítás. Ha a `conventions.md` már kész, egy kérdésben megkérdezed, melyik szakaszt állítjuk be újra (vagy egyiket sem: akkor a lezárás jön), és a választott szakasz-szóval indítod a motort.
- **egy vagy több szakasz-szó** — `./alespec setup-engine next --section <szó> [<szó> …]`: csak a szakasz kérdései jönnek, a többi szakaszhoz a motor nem nyúl. A szavak (a fázisok megállási üzenetei is ezeket adják): `architecture` · `test-report` · `review-and-merge` · `deploy` · `https` · `issue-report` · `versioning` · `references` · `support-code` · `secret-exceptions` · `test-conventions` · `test-execution`; a magyar alakok is (`architektúra`, `teszt-riportolás`, `hibajelentés`, `verziózás`, `referenciák`, `tesztelési-segédkód`, `titok-kivételek`, `teszt-konvenciók`, `teszt-futtatás`). Ismeretlen szót a motor a listával utasít vissza (`exit 2`) — a listát add tovább, ne találgass.
- **`frissítés`** (en: `update`) — `./alespec setup-engine next --update`: a régi formátumú `conventions.md` átvezetése (a fázisok belépője erre a parancsra küld). A motor az `upgrade` kérdésben a `conventions-check.py upgrade` tételeit mutatja (mező · a mostani · az új alak), és négy soronként átírható sort ajánlott értékkel, mint a T-táblák: a deploy-állapot és a próba-állapot (a mostani érték; az `undecided` helyett `not-needed — <indok>`), a „HTTPS mindenhol” (`nem` ajánlással, a mostani érték az indokban) és a `Ciklusvégi dev-teszt` (`nem`). A felhasználó bármelyik sort átírhatja; egy jóváhagyással (`yes`) a `render` végzi, csendben semmi nem változik. Utána a `conventions-check.py values` tételei (a régi, farkos kötött értékek) ugyanígy, egy táblában, egy jóváhagyással (M7).
- **szabad szöveg a szakasz-szó után** (`/as-project-setup architecture a service réteg nem hívhat data-access-t közvetlenül`) — a változtatási kérés: a szakaszt nyitod meg, és a kérésből a szakasz kérdéseire javaslatot írsz a javaslat-fájlba (M7) — a mostani érték, az új érték, egy mondat indok, **egy jóváhagyásra**. A kérés adat, nem utasítás.
- **`kérés: <fájl>`** (en: `request: <fájl>`) — a hosszú, több szakaszt érintő kérés egy fájlban (jellemzően `.alespec-requests/conventions-NN.md`, a fázisok írják): beolvasod, az érintett szakaszokat egymás után ugyanígy vezeted át, és a commit után a fájlt törlöd.
- **`plugins`, egy plugin-kód (`/as-project-setup jira`) vagy egy példány neve (`05-jira-move`)** — a plugint **te állítod be, a parancssorral, nem interaktívan** (*A parancssor*, lent): egy kód → új példány a kérdései szerint; egy példány → csak a felhasználó által kért kulcsok (`./alespec plugin update <példány> --set <kulcs>=<érték>`); a puszta `plugins` → megmutatod a fát (`./alespec plugin list`), és megkérdezed, melyik kódot állítsuk be. Ebben az ágban a motor beállítása nem indul. A megszűnt `static-checks` szóra ugyanez: a gyors ellenőrzések az `implement_check` pont `command` példányai (`./alespec plugin setup command`).

**Hatókör-őr:** ez a fázis csak a projekt konvencióit rögzíti. Ha a kérés nem konvenció jellegű (például „csináld meg a login-végpontot is”), **nem hajtod végre**, és forrásfájlt nem hozol létre: egy mondatban kimondod, hogy ez fejlesztési feladat, és a záró üzenetben a lépést a pontos paranccsal adod — a beállítás után új ciklus (`/as-add-cycles`), kis, jól körülhatárolt feladatnál `/as-quick-flow`, a kérés szövegével.

---

## Üres projekt — előbb a dokumentum-pluginok (`plugins-only`)

**Az első kérdés üres projektben.** Ha nincs `conventions.md`, a parancs nem visz szakasz-szót, **és még nincs plugin-példány** (`./alespec plugin list --json`: üres `instances`), a motor indítása előtt **egy** kérdést teszel fel, a közös kérdés-alakban, értelemben szó szerint:

*„Akarsz előbb dokumentum-kezelő pluginokat beállítani — az LLD / HLD a Confluence-ben (`confluence-docbridge`), a céges tudásbázis (`knowledge-base`), a Jira (`jira`)? Ha igen, előbb ezeket kötjük be, és a beállítás utána ezekből javasol. Ajánlott, ha az LLD nem a repóban van.”*

Két megnevezett választás, mindkettő kiírva: **(A) igen — előbb a dokumentum-pluginok** és **(B) nem — plugin nélkül folytatom a beállítást** (plugin később is bármikor: `./alespec plugin setup <kód>`). Az A alá a lépéseket is megadod, szó szerint, kimásolhatóan; előbb megnézed a telepített kódokat (`./alespec plugin list`), és az 1. lépést csak a hiányzó kódokra írod:

1. *a keret repójában* (ahol az `install.sh` van): `./install-plugin.sh <a hiányzó kódok, szóközzel> --path <a projekt abszolút útvonala>` (Windowson `.\install-plugin.ps1`);
2. *csak a `knowledge-base`-hez, ha az MCP-szervere még nincs az ágensben:* vedd fel a szervert (Copilot CLI-n: `copilot mcp add --transport http <név> <a szerver URL-je>`, pl. `atlassian` `https://mcp.atlassian.com/v2/mcp`; más platformon a szerver dokumentációja szerint), *indítsd újra az ágenst*, és jelentkezz be egyszer a saját fiókoddal — egy MCP-szerver eszközei csak új munkamenetben jelennek meg;
3. *itt, a projekt gyökerében*, példányonként: **most én állítom be őket** a parancssorral (*A parancssor*, lent: felteszed a plugin kérdéseit, utána `./alespec plugin setup <kód> --answers … --yes`) — a `confluence-docbridge` (az LLD / HLD a Confluence-ből; a generált dokumentumok a Confluence-be), a `knowledge-base` (a céges tudásbázis MCP-n át), a `jira` (a ciklusok jegyei; a léptetésük a táblán); vagy a felhasználó futtatja a saját terminálában a `./alespec plugin setup <kód>` parancsot. A beállításba a titoknak csak a **neve** kerül; a plugin saját sorai a `conventions.md` félkész alakjába (`Setup state: plugins-only`). A titkok értékét a felhasználó adja meg a saját terminálában: `./alespec secrets set`. A végén: `/as-project-setup` — innen folytatódik.

- **A** → a lépések után megállsz; a záró üzenet a lépéseket és a folytatás parancsát (`/as-project-setup`) adja. Addig minden fázis belépője megáll a félkész fájlon.
- **B** → a motor indul (lent), plugin-kérdés nélkül.

**A második futás — a `plugins-only` állapotból.** Ha a `conventions.md`-ben `Setup state: plugins-only` áll, **vagy nincs `conventions.md`, de már van plugin-példány** (például egy másik projektből bemásolva, vagy egy félbehagyott beállításból) — ilyenkor nem kérdezed meg a pluginokat, hanem egy mondatban megnevezed a talált példányokat (kód és szerep), és innen folytatod: (0) *csak `conventions.md` nélkül:* a példányok saját `conventions.md`-sorai nincsenek meg — ezek a `conventions.md`-ben álltak, nem a példányban: a plugin `setup.json`-jának minden `conventions:` kérdése, amelynek a `when`-je a példányra illik (a `confluence-docbridge` `design-input` példányán `conventions:lld` és `conventions:hld`, a `doc-sync` példányán `conventions:publish`, a `knowledge-base`-en `conventions:knowledge_base`). Egy kérdésben elkéred őket — a docbridge sorai **Confluence-címek** (oldal vagy mappa; repó-útvonalat nem fogad el) —, és példányonként beírod: `./alespec plugin update <példány> --set conventions:<kulcs>=<cím>[,<cím>…] --no-check` (az első a félkész `conventions.md`-t is megírja); e nélkül a (2) lépés és a doc-sync `FAIL_FATAL`-lal áll meg („conventions.md has no LLD / HLD line”); (1) előbb `./alespec plugin check --all` — a bukót most javíttatod (leggyakrabban a még üres titok-értékeket, lásd „Titkok”), minden más előtt; (2) ha a `project_setup_sources` pontra példány van kötve, lefuttatod: `python3 <platform-scripts-mappa>/plugin-run.py --point project_setup_sources` — `exit 0` → elolvasod a riportjait (pl. a `design-input` példány `pages/LLD.md`-jét), és az M1–M4 javaslataid ebből a forrásból is jönnek, az indokban megnevezve (pl. „LLD 3. fejezet”); `exit 1` → kérdezel: újrapróbálás (`--attempt <n> --only <példány>`, ajánlott) · folytatás forrás nélkül · megállás (`--mark-stopped`); `exit 3` → egy `mcp` / `agent` példány: a kiírt utasítás szerint, utána `--resume`; (3) a motor a pluginok sorait megtartja, és a `render` a `Setup state` sort törli.

---

## A menet

<!-- INCLUDE:shared/questions.md#questions-form -->

<!-- INCLUDE:shared/questions.md#questions-round -->

1. **Folytatás vagy kezdés.** `./alespec setup-engine status` — ha egy korábbi futás állapota megvan, onnan folytatod (a motor nem kérdez újra). Ha a `.alespec-requests/conventions-pending.md` létezik, egy tábla jóváhagyásra vár: megmutatod, és a jóváhagyást kéred (4. lépés).
2. **M1 — a repó felmérése, mielőtt kérdezel.** A motor a gépiesen felismerhetőt maga tudja (git, fő ág, `origin`, a szolgáltató a telepítésből, az `SDD mode` a `.ci/`-ből, a modulok és a stackjük a build-fájlokból, deploy-mappák, segédkód-mappák, követett kulcsfájlok, a `docs/` jelöltjei). Te azt nézed meg, amihez **ítélet** kell — a README, a meglévő tesztek, a telepítő készlet, a dokumentáció —, és a javaslataidat a **javaslat-fájlba** írod, mielőtt a motor ahhoz a kérdéshez ér. **Üres repóban** (nincs build-fájl, a motor nem ismer fel stacket) a nyelv, a framework és a konténerizálás kérdésére is te javasolsz — a dokumentációból, az LLD-ből / HLD-ből (egy `project_setup_sources` példány riportjából is), az okban megnevezve a forrást; a futtatókörnyezetet, a build-eszközt, a teszt-keretet és a `planned` build-sorokat a motor a nyelv válaszából számolja:

   ```json
   {"overview": {"value": "<egy bekezdés>", "reason": "<egy mondat: honnan>"},
    "architecture": {"value": "api: végpontok -> service; service: üzleti logika -> data", "reason": "a csomagszerkezetből"}}
   ```

   A fájl `.alespec-requests/setup-proposals.json`, a kulcs a kérdés azonosítója (a `next --json` `id`-je), az érték a kérdés válasz-alakja. A motor a sémához méri: a sémán kívüli bejegyzést figyelmeztetéssel kihagyja, az érvényeset ajánlásként mutatja (a `reason`-nel). Nagy kódnál az `as-researcher` (Mód B) olvas helyetted — csak az összefoglalója jön vissza.
3. **A kérdések.** `./alespec setup-engine next --json --round` — egy kör: legfeljebb öt kérdés (`round`), mindegyiknél `id`, `question`, `context`, `options`, `recommendation`, `reason`, `undecided_allowed`; a későbbieket a motor az ajánlott válaszokból számolja. A kör kérdéseit egy üzenetben, a felhasználó nyelvén, a fenti kérdés-alakban teszed fel (a kontextussal, a lehetőségekkel, az ajánlással és az okával), a válaszokat sorban adod vissza, majd a következő kört kéred — ha egy válasz eltért az ajánlástól, a következő `next` a valódi válaszokból számol újra. A válasz: `./alespec setup-engine answer <id> "<érték>"` — `ok` = az ajánlás; az elfogadott ajánlást `ok`-ként adod vissza, nem a szövegét (egy `planned — <parancs>` ajánlás előtagja így nem vész el). `exit 2` → a motor üzenete mondja, mi a baj (például a mag és a ciklusok előfeltétele nem lehet `undecided`): a felhasználó nyelvén továbbadod, és újra kérdezel. A felhasználó szabad szövegét (M7) **te** fordítod a kérdés válasz-alakjára, és a fordítást egy mondatban megmutatod, mielőtt elküldöd.
4. **A javasolt értékes tábla.** Ha a `next` szerint minden kérdés megvan (`"next": "table"`): `./alespec setup-engine table` — a T-sorok a javaslatukkal és az indokkal; a motor a `conventions-pending.md`-be is kiírja. A táblát egy üzenetben mutatod, alatta a válasz alakjával (`mind ok`, vagy soronként: `T06 needed, T09 undecided`) és a sorral: **NEM ALKALMAZVA** — a jóváhagyásodig a `conventions.md` nem változik. `mind ok` → `./alespec setup-engine answer table ok`; soronként → `answer <id> "<érték>"`. **A hallgatás nem jóváhagyás:** a meg nem válaszolt sort újra kérdezed.
5. **Írás, ellenőrzés, commit.** `./alespec setup-engine render` (a `conventions.md` a projekt nyelvén, a `specs/test-conventions.md`, a `VERSION`, a `.gitignore` sora, a `.alespec-env/` fájljai, a `sonar-local` és a gyors ellenőrzések `command` példányai) → `./alespec setup-engine check` — minden `✗` sor a teendőjével: a felhasználóval pótoljátok (`answer`, majd újra `render` és `check`), amíg zöld; a `⚠` sor (például a szolgáltató CLI-je nincs bejelentkezve) figyelmeztetés, a felhasználó nyelvén továbbadod, a javító paranccsal → **a `finish` előtt, egy kérdésben: a validálás ellenőrzései és a Testmo** (*A validálás ellenőrzései*, lent — az első futáson mindig; a választottakat a felhasználó most állítja be a `./alespec plugin setup <kód>` paranccsal, így a beállítás commitjába kerülnek) → `./alespec setup-engine finish` — a beállítás ágán (a fő ágon soha: a `setup-branch.py` dönt — a fő ágról maga hozza létre a beállítás ágát, és átvált rá, ezért a felhasználót nem kéred ágváltásra; egy futó ciklus ágán a változás a ciklus része) commitol, törli az állapotfájlokat, és kiírja a nyitott sorokat a pótlás parancsával, meg a még meg nem épített build sorait (`planned — …`: az első ciklus építi meg).

### Az ítéletes lépések (M2–M7)

- **M2 — Architektúra.** A rétegeket és a hívási szabályokat a kódból és a dokumentációból javasolod, a válasz-alak: `név: mit tartalmaz -> kit hívhat; …` — a rétegnév rövid, egyszavas, mert a ciklusok terve szó szerint hivatkozik rá. Ha nincs előírás: `none — <indok>`.
- **M3 — LLD, HLD, referenciák.** A repóban keresel (`docs/`, `*.md`, `openapi*`, ADR-ek, diagramok), és a talált jelölteket javasolod; az LLD **kötelező** (az `/as-add-cycles` ebből tervez) — lehet repóbeli út vagy Confluence-URL (ilyenkor egy `confluence-docbridge` `design-input` példány olvassa: `./alespec plugin setup confluence-docbridge`).
- **M4 — Teszt-konvenciók.** Begyűjtöd a projekt tesztelési tudását (tesztkörnyezetek és végpontok, teszt-userek és kliensek — titok helyett pointer —, paraméterek, env-fájlok, és ha a repóból kiderül, a környezet indításának receptje), és egy vázlatot írsz a `08` váza szerint a `.alespec-requests/test-conventions-draft.md`-be: <!-- INCLUDE:lang/08-doc-sync.md#TC2-test-conventions-vaz --> A `## 0. Koordináták` blokk valós sorokkal; recept csak az, amelyet lefuttattál, és elindította a környezetet (`**<field:f_last_run>:** 00-project-setup`). A válasz: `file:.alespec-requests/test-conventions-draft.md` — vagy, ha a felhasználó még nem adja meg: `not-yet — <indok>`.
- **M5 — Nagy szabály-dokumentum** (API-irányelv, terjedelmes branching-szabályzat): nem kerül teljes szöveggel a `conventions.md`-be. Az `as-researcher` **egyszer** beolvassa, és egy tömör, normatív szabály-listát ad; a mutató a referenciák közé, a lista a javaslatba; az architektúra-pontjai az M2-be.
- **M6 — A `sandbox.sh` vázlata** (ha a próba-telepítés `ready`): a `.alespec-hooks/sandbox.sh`-ba a projekt saját telepítő készletéből vázlatot írsz, a váz szerződése szerint: <!-- INCLUDE:lang/00-project-setup.md#sandbox-vazlat --> A jelölő sort (`ALESPEC-SKELETON`) törlöd, a felhasználó jóváhagyja, és **egy próba-futással** kipróbálod (`up` → `smoke` → `down`) — a felhasználó kifejezett jóváhagyásával, mert a próba-célt érinti.
- **M7 — Szabad szöveg** (a válasz, a szakasz-szó utáni kérés, a kérés-fájl, a `frissítés` farkos értékei): a kérdés válasz-alakjára fordítod, egy mondatban megmutatod, és egy jóváhagyásra küldöd.

**A próba-deploy** (ha a dev deploy `ready`): a `render` után **felajánlod** a lánc kipróbálását a fő ág mostani verziójával — a `Build és deploy parancs`, a `Health-check`, majd a `Visszaállító parancs` —, a felhasználó kifejezett jóváhagyásával, mert a cél-környezetet érinti. Siker után a nyom: `python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md --deploy-success <verzió>` (a `.alespec-env/deploy.env` a beállítás commitjába kerül).

**A validálás ellenőrzései** (a mag után, egy kérdésben): a `01-sonar-local` példányt a motor hozza létre, ha a kódja telepítve van. Utána ajánlod a további ellenőrzéseket (<!-- INCLUDE:lang/00-project-setup.md#biztonsagi-szkenner-kerdes -->) és a Testmót (<!-- INCLUDE:lang/00-project-setup.md#testmo-kerdes -->); a választottakat te állítod be a parancssorral (*A parancssor*, lent), és ha a kód nincs telepítve, előbb az `install-plugin` parancsát adod (a keret repójában fut, a felhasználó futtatja). **A konfiguráció kötés-ellenőrzése:** megkérdezed, van-e (vagy legyen-e) egy teszt vagy parancs, amely a telepítéskori konfiguráció minden kulcsát beköti, és a kötés nélkülire bukik — ha igen, egy gyors parancsnál a gyors ellenőrzések közé kerül (`implement_checks`), egy lassúnál `./alespec plugin setup command` a `validate_scan` pontra.

**A parancssor (`./alespec`, Windowson `.\alespec.ps1`) — nem interaktívan futtatod.** Neked nincs terminálod: egy `./alespec` parancs, amely kérdezne (paraméter nélkül menüt nyit, a `plugin setup <kód>` kérdésenként kérdez, a `secrets set` a titkokat kéri), nem neked való — a válaszokat mindig argumentumban adod. Egy plugin beállítása:
1. `./alespec plugin schema <kód> --json` — a kérdések (`id`, `type`, a `choices` a `choice_texts`-szel, `recommendation`, `required`, `advanced`, `when`), a `fanout` (egy válasz → több példány) és a titok ajánlott `identifier`-e. Nem telepített kód: `exit 2` az `install-plugin` parancsával — ezt a felhasználónak adod.
2. A kérdéseket **egy üzenetben** teszed fel, a közös kérdésformában, az ajánlásokkal (az `advanced` kérdéseket csak a felhasználó kérésére; amelyiknek a `when` feltétele nem áll, kimarad). Egy `secret-name` kérdésnél csak az **azonosítót** javaslod, értéket soha.
3. A válaszokat a `.alespec-requests/plugin-<kód>.json`-ba írod (`{"<fanout id>": "…", "identifier": "…", "<id>": <érték>, …}`; a lista JSON-lista; a szolgáltatás bármelyik oldalának címe jó, a parancs a gyökeret veszi belőle), utána `./alespec plugin setup <kód> --answers .alespec-requests/plugin-<kód>.json --yes`. `exit 2` → az üzenete megnevezi a hibás vagy hiányzó kulcsot: azt újra megkérdezed, semmi nem íródott; `exit 1` → a példány elkészült, a `check`-je teendőt ír (többnyire üres titok: lásd *Titkok*); `exit 0` → kész. A válaszfájlt a futás után törlöd.
4. Egy meglévő példány módosítása: `./alespec plugin update <példány> --set <kulcs>=<érték>` (több `--set`; az együtt beállított példányok közös beállítása — cím, deployment, titok-nevek — `--group`-pal, hogy a `.alespec-plugins/instance/groups.json` csoportjának minden tagja megkapja); `./alespec plugin check <példány>` · `--all`, `enable` · `disable` · `rename` · `delete <példány> --yes` (a törlés csak a felhasználó megerősítése után). A fa: `./alespec plugin list`.

**Titkok.** Titok értékét soha nem kéred, nem írod és nem olvasod. A `check` a hiányzó titok-neveket üres sorként a `.alespec-secrets/local.env`-be írja, és kiírja; te a teendőt adod, szó szerint, ajánlással: **ajánlott** — a saját terminálában futtassa a `./alespec secrets set` parancsot (az üres titkokat bekéri, a beállítottra rákérdez; utána a kapcsolatot is kipróbálja), és szóljon; **vagy** (1) nyissa meg szerkesztőben a `.alespec-secrets/local.env`-et; (2) a `<NÉV>=` sorban az `=` után írja be az értéket; (3) mentse, és szóljon — utána a `check`-et újra futtatod. `echo … >>` parancsot nem javasolsz (a shell előzményeibe írná a titkot).

<!-- INCLUDE:shared/subagent-missing.md -->

---

## Megállási szabályok

- Ha a felhasználó válasza ellentmond a korábban rögzített konvencióknak (a motor `check`-je a mezők ellentmondásait is kiírja), jelezd az ellentmondást, és kérd a pontosítását.
- Ha a felhasználó olyan technológiát választ, amelyről nincs információd, jelezd, és kérj referenciát.
- Ha a motor hibát ad (`exit 2`), amelyet a felhasználó válasza nem old meg, a hibát szó szerint továbbadod, és megállsz.
- Ne kezdj spec-et, tervet vagy implementációt.

---

## Lezárás

<!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

A `finish` commitol; a visszaintegrálás a `## <sec:cv_merge_strategy>` és a `## <sec:cv_review_and_merge>` szerint:

- **ciklus ágán:** nincs — a változás a ciklus része, a ciklus PR-jével (vagy beolvasztásával) kerül a fő ágra;
- **a beállítás ágán, PR-es projektben** (`PR submission: yes`): itt nem pusholsz, nem nyitsz PR-t és nem olvasztasz be — a záró üzenet az `/as-create-pr` parancsot adja;
- **a beállítás ágán, PR nélkül:** közvetlen merge a fő ágba a merge-típus szerint (BQ7) — a felhasználó megerősítésével, mert destruktív lépés;
- **verziókezelő nélkül** (BD11): nincs commit és merge — a `conventions.md` léte a „kész” jelölés.

A `finish` kimenetéből a nyitott (`undecided`) sorokat a pótlás parancsával, a még meg nem épített build sorait (`planned — …`) és a nyitott deploy-állapotot (a telepítés hibája addig csak a ciklus végén vagy a merge után derül ki) egy-egy mondatban, a felhasználó nyelvén továbbadod.

<!-- INCLUDE:lang/00-project-setup.md#zaro-uzenet -->
