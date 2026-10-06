# A keretrendszer saját tesztkészlete: minden platform, minden skill és subagent, a telepítő minden ága

> **Állapot: SPECIFIKÁCIÓ ALATT (2026-10-06), nyitott kérdés nincs** (`Q1`–`Q4` lezárva, 5. szakasz). Végrehajtás nem indult; tesztfájl, fixture, `Framework-development.md` és meta-prompt még nincs. **Sorrend:** a `list20` végrehajtása után (az `agent.md`-telepítés megváltoztatja a telepítési kimenetet, a referencia-kimenetet arra kell felvenni), és a `list21` előtt (a CI-ágens tiltásának feloldását már a tesztkészlet védi).
>
> | téma | állapot | döntések | kérdés |
> |---|---|---|---|
> | 1. a rétegek: telepítési mátrix, telepítő-ágak, betöltési próba, viselkedési próba; **ami tesztelve van, minden nyelven és minden platformon** | specifikálandó, mérve; a szélesség a Felhasználó döntése | `L22-D1`, `L22-D11` | `Q3`, `Q4` lezárva |
> | 2. csak helyben fut, egy belépési ponttal (`tests/run-framework-test.py --type smoke\|regression\|full`), ember is futtathatja; **minden improve-kör maga határozza meg, mi fusson, a futtató számolta hatókör a minimum** | a Felhasználó döntése | `L22-D2`, `L22-D9`, `L22-D12` | `Q2`, `Q4` lezárva |
> | 3. saját, minimális fixture-projekt | a Felhasználó döntése | `L22-D3` | — |
> | 4. az eredmények helye és formátuma; a referencia hash-jegyzékként | specifikálandó, mérve | `L22-D4` | — |
> | 9. az `acceptance-check.sh` kivezetése | ágens-javaslat | `L22-D10` | — |
> | 5. a teljesség gépi ellenőrzése (új skill, subagent, kapcsoló teszt nélkül ne maradhasson) | specifikálandó | `L22-D5` | — |
> | 6. az `install.ps1` tesztje: **a `pwsh` mindig `podman`-konténerből** | a Felhasználó döntése | `L22-D6` | `Q1` lezárva |
> | 7. a `Framework-development.md` a gyökérben, a keret doksijától függetlenül | a Felhasználó döntése | `L22-D7` | — |
> | 8. a meta-prompt: minden kör meghatározza és lefuttatja a tesztjeit; kétség esetén többet tesztelünk | a Felhasználó döntése | `L22-D8` | `Q4` lezárva |
>
> *(Források: a Felhasználó kérése (2026-10-06); `prompts/scripts/acceptance-check.sh` (a `SHA256SUMS`-minta); `install.sh` `parse_args`; `install-helper.py` `main`; a `list20` 2.4 (`unknown component: tool "Edit"` — a hiba, amit csak a valódi CLI fog meg). Pipálólista: `prompts/improve-list22-tasks.md`. Branch a specifikáláskor: `improve-list22`.)*

---

## 0. Hogyan használd ezt a dokumentumot

- **0.1** a hatókör, **1.** az indíték, **2.** a mért állapot, **3.** a döntések, **4.** az elvetett alternatívák, **5.** a nyitott kérdések, **6.** a végrehajtás csomagjai, **7.** a napló.
- A specifikálás alatt csak ez a fájl és a `-tasks.md` párja íródik; a végrehajtás a Felhasználó jelére indul.

## 0.1 A kör hatóköre

A keretrendszer **saját** tesztkészlete, amely a `prompts/` és a telepítők változásait védi: minden platform (`claude`, `codex`, `antigravity`, `antigravity-legacy`, `cursor`, `copilot`) minden skillje és subagentje, valamint az `install.sh` és az `install.ps1` minden ága. Egy belépési ponttal, helyben fut, egy saját minimális fixture-projekten. A fejlesztési folyamat leírása (hogyan bővül a keret improve-listákkal, hogyan futnak a tesztek) egy új, a gyökérben álló `Framework-development.md`-be kerül.

**Nem tartozik ide:** a telepített projektek tesztjei (azok a keret *terméke*: `run-tests.py`, `/as-run-tests`); GitHub Actions vagy más távoli futtatás (`L22-D2`); a `prompts/scripts/` kapu-scriptjeinek egységtesztje (külön kör lehet; itt a scriptek csak orákulumként szerepelnek a viselkedési próbában).

## 1. Az indíték

A Felhasználó kérése (2026-10-06): *„Minden ágens minden skill-jére írjunk futtatható teszt eseteket és az install.sh minden ágára is, hogy többet ne fordulhasson elő, hogy egy változtatás elront mindent.”* Ma egy módosítás után csak a szöveges ellenőrzők futnak (`lang-parity-check.py`, `docs-tree-check.py`, `product-text-check.py`); azt, hogy a telepített skill és subagent egy valódi platformon betöltődik és működik, semmi nem méri. A `list20` 2.4-ben például egy ismeretlen eszköznév minden író ágenst elrontott volna, pedig minden szöveges ellenőrzés zöld lett volna.

## 2. A mért állapot (2026-10-06)

- **Meglévő teszt-jellegű eszköz:** egyetlen egy, az `acceptance-check.sh`. Ez a kétnyelvűsítés egyszeri elfogadási sora: hash-listát készít a telepítési kimenetről (5 platform × skillek + subagentek), és azt veti össze egy alapfelvétellel. Általános regressziós készletként nem használható, de a mintája átvehető.
- **Az `install.sh` ágai** (`parse_args`, `main`): 8 kapcsoló (`--platform`, `--prompt-lang`, `--project-lang`, `--path`, `--force`, `--sdd-mode`, `--ci-agent`, `--ci-agent-command`, `-h`), legalább 12 hibaág `exit 2`-vel, interaktív menük (útvonal, platform, nyelvek, SDD-mód), a `history`-fájl, a régi Antigravity-kapcsoló kezelése (`check_legacy_antigravity_flag`), a `--force` felülírása. Az `install.ps1` ugyanezt adja PowerShellben (1208 sor).
- **A számosság:** 6 platform, 22 skill, 12 subagent (nyelvenként). A telepítési mátrix: 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 4 CI-ágens) = 120 telepítés.
- **Eszközök a gépen:** `bats`; `podman` 5.8.4; mind az öt ágens-CLI (`claude`, `agy`, `codex`, `cursor-agent`, `copilot`). **Nincs:** `pwsh` (nem is kell: konténerből fut, `L22-D6`), `pytest`, `shellcheck`.
- **A telepítési mátrix mérve** (2026-10-06, a `list20` végrehajtott, még nem commitolt munkafáján; a mérés a scratchpadben): mind a 120 kombináció hibátlanul települ, **együtt 14 másodperc alatt**. Egy telepítés ~2,6 MB és 67–68 fájl (22 skill, 12 subagent, 31 script, `.gitignore`, `secrets/`); a 120 együtt 8348 fájl, 320 MB. **Az egyedi tartalom 758 fájl, 37 MB** — a teljes referencia-fa a repóba nem fér (`D4` pontosítva). A legnagyobb fájlok: `analyze-gate-check.py` 202 KB, `as-03b` 166 KB, `as-07` 160 KB. A dimenziók hatása: a projekt-nyelv 36 fájlt változtat, a CI-ág csak a `.ci/` mappát teszi hozzá.
- **A betöltés mérése platformonként** (`T2`):
  - `claude`: egyetlen `claude -p … --output-format stream-json --verbose` hívás első (`init`) eseménye **gépileg felsorolja** a betöltött skilleket (`skills`) és subagenteket (`agents`) — mind a 22 + 12 megjelent. A lista nem a modell válasza, tehát determinisztikus; egy hívás platformonként és prompt-nyelvenként.
  - `agy` 1.3.0: van `agy agents` („List available agents”), de a telepített projektben **üres kimenetet ad**, `rc=0`-val — vagy csak a globális ágenseket listázza, vagy más feltétel kell. A végrehajtásban mérendő; addig az `agy` betöltési próbája ágensenkénti hívás.
  - `codex`, `cursor-agent`, `copilot`: van fejetlen mód (`codex exec`, `-p`, `--output-format json`), felsoroló parancs nincs; a betöltési próba itt ágensenkénti és skillenkénti hívás.
  - **A felsorolás nem bizonyítja az indíthatóságot:** a `list20` hibája (ismeretlen eszköznév) az ágens *indításakor* jön elő. Ezért a subagentekre minden platformon kell egy valódi indítás is („indítsd a `<név>` subagentet, válaszoljon egy szóval”).
- **Az `antigravity-legacy`** (`agent.json`) a gépen lévő `agy` 1.3.0-val **nem töltődik be** — ez a sor lényege (deprecated, `list20`). A T2–T3 rajta nem lehet zöld.
- **Az `acceptance-check.sh` elavult:** 5 platformot, „14 skillt” és „11 agentet” ír, a `list20` óta 6 platform, 22 skill, 12 subagent van. A T0 kiváltja.
- **A T3 akadályai skillenként** (a skillek szövegéből): kérdező skillek (`as-brainstorm`, `as-00-init-project`, a jóváhagyásra váró fázisok, `as-quick-flow`), külső függésű skillek (`as-09a-create-pr` és `as-09b-merge`: GitHub és `gh`; `as-09-merge-deploy-test`: telepítési parancs; a `07`: Sonar mód). Fejetlen futásban egyik sem kaphat választ embertől.

## 3. Döntések

A `D2`, `D3`, `D6`, `D7`, `D8`, `D9` lényegét a Felhasználó döntötte el (2026-10-06); a részletek és a többi döntés ágens-javaslat, a specifikálás alatt véglegesítendő.

- **`L22-D1` — négy réteg, olcsótól a drágáig:**
  - **T0 – telepítési mátrix:** mind a 120 kombináció telepítése ideiglenes mappába. Vizsgálja a fájlfát, a frontmattert a platform sémája szerint (az Antigravity eszközneveit a `ANTIGRAVITY_TOOL_MAP` mért regiszteréből), hogy minden hivatkozás feloldódik (a skillek által hívott scriptek és a közös blokkok a helyükön vannak), és hogy nem maradt kibontatlan helyőrző. Összeveti a kimenetet a rögzített referencia-kimenettel (`D4`). Másodpercek alatt lefut, tokenköltsége nincs.
  - **T1 – a telepítők ágai:** `bats` az `install.sh`-ra, Pester az `install.ps1`-re (`D6`). Minden kapcsolóra van egy jó és egy hibás eset, minden hibaágra az elvárt `exit 2` és üzenet. Az interaktív menük stdin-ről kapják a választ; külön eset a `--force`, a `history`-fájl, a `centralized` mód `.ci/` mappája és a régi Antigravity-kapcsoló. Egyezésvizsgálat: ugyanazokkal a kapcsolókkal az `.sh` és a `.ps1` ugyanazt a fát hozza létre.
  - **T2 – betöltési próba:** minden platform valódi CLI-je fejetlen (headless) módban betölti-e a telepített skilleket és subagenteket hiba nélkül, olcsó modellel. Két lépés (2. szakasz, mérve):
    - **felsorolás:** ahol a CLI gépileg kiírja a betöltött skilleket és ágenseket (`claude`: a `stream-json` `init` eseménye), egy hívás platformonként és prompt-nyelvenként, és a lista halmazként egyezik a telepítettel; ahol nincs ilyen, skillenként egy rövid hívás („töltsd be, és add vissza az első fejlécét”);
    - **indítás:** minden subagent minden platformon ténylegesen elindul egy egyszavas feladattal — a felsorolás ezt nem bizonyítja (a `list20` 2.4 hibája indításkor jön elő).
    Ez fogja meg azt, ami fájlszinten hibátlan, a platformon mégsem él.
  - **T3 – viselkedési próba:** a fixture-projekten (`D3`) minden skill lefut egy előkészített kiinduló állapotból. Az eredményt nem szövegre vizsgálja, hanem a keret meglévő determinisztikus kapuival (`analyze-gate-check.py`, `dod-check.py`, `validate-gate-check.py` stb.) és az elvárt artefaktumok jelenlétével. A futás véletlenszerűsége miatt egy bukott esetet egyszer újrapróbál; az eredményben mindkét futás megmarad. A fejetlen futás akadályai (2. szakasz) így oldódnak fel:
    - **kérdező skill:** az eset a skill promptja mellé egy előre megírt válaszlapot ad („ha kérdeznél, ezek a válaszok”), és ha a skill ettől eltérő kérdésnél megáll, az `fail`, a kérdés a naplóban;
    - **GitHub:** a `list18` próbájának mintájára `gh`-csonk és egy helyi, csupasz (`bare`) git-távoli, hálózat és token nélkül;
    - **telepítés, Sonar:** a fixture `conventions.md`-je egy helyi, ártalmatlan telepítési parancsot és `Sonar mode: none`-t deklarál.
- **`L22-D2` — csak helyben, egy belépési ponttal:** `tests/run-framework-test.py` (Python, mint a keret többi scriptje). Két használat:
  - **a kör zárása:** az improve-kört végrehajtó ágens futtatja a kör végén, a kör saját teszt-tervével (`L22-D12`); a futtató a módosításból kiszámolja a minimális hatókört (`--auto [--base <ref>]`, `L22-D9`), és a kör terve ezt csak bővítheti, szűkíteni nem;
  - **kézi futtatás:** ember is indíthatja a típus megadásával (`--type smoke|regression|full`, `L22-D11`), pl. kiadás előtt vagy egy projektben előjött hiba után; a `Framework-development.md` leírja.
  A szűkítő kapcsolók (`--level`, `--platform`, `--skill`, `--lang`) csak a tesztkészlet saját fejlesztéséhez és hibakereséshez valók; egy kör lezárásához szűkített futás nem érvényes. Távoli pipeline nincs.
- **`L22-D3` — saját minimális fixture:** `tests/fixture/`, egy apró, futtatható projekt (javaslat: néhány Python-függvény `unittest`-tel, külső függőség nélkül), amelyhez a skillek kiinduló állapotai (`specs/cycle-…` a fázisok előtti állapotban) rögzített pillanatképekként tartoznak. Így minden skill önállóan, az előző fázisok újrafuttatása nélkül próbálható. A `demo/` érintetlen marad.
- **`L22-D4` — az eredmények helye és formátuma:**
  - hely: `tests/results/<UTC-időbélyeg>-<szint>/`, gitignore-olva; a `tests/results/latest` a legutóbbira mutat;
  - formátum: `summary.json` (gépi: futás-azonosító, git-commit, szint, esetenként `id`, `pass`/`fail`/`skip`, időtartam, a napló útja), `summary.md` (emberi összefoglaló), esetenként egy napló (`cases/<id>.log`, T2–T3-nál a CLI teljes kimenetével);
  - a `skip` **sosem csendes**: oka mindig a `summary`-ban áll (pl. nincs hitelesítés egy CLI-hez), és a kilépési kód `0` csak akkor lehet, ha nincs `fail`;
  - a referencia-kimenet (T0) a repóban, verziókezelve, **hash-jegyzékként** (`tests/golden/manifest.txt`: kombináció, relatív út, SHA-256 — az `acceptance-check.sh` mintája), nem teljes fával: az egyedi tartalom 37 MB (2. szakasz). Eltérésnél a teszt elbukik, és a futtató az eltérő fájlok tartalmi diffjét is kiírja a naplóba: a `<base>` ref telepítését egy ideiglenes `git worktree`-ből újraépíti, és azzal veti össze. Csak `tests/run-framework-test.py --level 0 --accept` frissítheti a jegyzéket, így a szándékos változás (mely kombináció, mely fájl) diffként látszik a commitban;
  - az `--accept`-et a kört végrehajtó ágens futtatja, ezért az elfogadás nem bizonyíték: a kör naplójába a megváltozott kombinációk és fájlok összesítése kerül, és **egy olyan változás, amelyet a kör módosítása nem magyaráz** (pl. csak a `claude`-ág változott, mégis módosul a `codex` kimenete), a kör naplójában külön megnevezendő;
  - az improve-kör naplójába a futás azonosítója és egy összesítő sor kerül.
- **`L22-D5` — teljesség gépi ellenőrzéssel:** a T0 maga ellenőrzi halmazként, hogy minden `skills-*/` skillnek és `agents-*/` subagentnek van T2- és T3-esete, és hogy az `install.sh`/`install.ps1` minden kapcsolóját és minden `error` üzenetét legalább egy T1-eset lefedi. Felmentő lista nincs. Egy új skill, subagent vagy kapcsoló így nem maradhat teszt nélkül.
- **`L22-D6` — az `install.ps1`:** a T1′ Pester-esetei a T1 `bats`-eseteinek párjai, azonos azonosítókkal. **A `pwsh` mindig `podman`-konténerből fut** (a hivatalos PowerShell-image, rögzített címkével, a Pester a konténerben), akkor is, ha a gépen van helyi `pwsh` — így a futás gépenként azonos. A T1′ sosem `skip`: ha a `podman` vagy az image nem érhető el, az `fail`, a kiírt teendővel (a `podman` mindig beszerezhető).
- **`L22-D7` — `Framework-development.md` a gyökérben:** a keret fejlesztőinek szól, és **független** a keret felhasználói dokumentációjától (`docs/`, `README`). Tartalma:
  - a fejlesztési folyamat: a keret `prompts/improve-listXX.md` körökben bővül, mindegyikhez egy `improve-listXX-tasks.md` pipálólista készül; a körök menete (felvétel, specifikálás, végrehajtás a Felhasználó jelére, lezárás);
  - a tesztek: mit tesztel melyik réteg (T0–T3), hogyan futnak (`tests/run-framework-test.py` példákkal, a három típus — `D11` — és hogy ember is futtathatja, pl. kiadás előtt vagy egy gyanús hiba után), mi kell hozzá (`bats`, `pwsh`, a CLI-k hitelesítése), mennyi idő és költség;
  - az eredmények helye és formátuma (`D4`), a referencia-kimenet elfogadása;
  - hogyan kell új tesztesetet írni új skillhez, subagenthez vagy kapcsolóhoz.
  Egynyelvű (magyar), mert nem települ és nem a termék része; a `lang-parity-check.py` hatókörén kívül esik.
- **`L22-D8` — a meta-prompt:** a `prompts/meta-improve-prompts.md` „Feladatod” részébe kötelező pont kerül:
  - **az elv:** egy hiba sokkal többe kerül, ha egy projekt fejlesztése közben jön elő, mint ha a keret fejlesztése közben sokáig tesztelünk — ezért kétség esetén többet tesztelünk, és a teszt ideje vagy költsége nem ok a szűkítésre;
  - **a specifikáció része a teszt-terv:** minden `improve-listNN.md` kap egy „Tesztelés” szakaszt (`L22-D12`), amely megmondja, milyen típus és mely esetek futnak, és miért;
  - **a kör végén** az ágens lefuttatja a `tests/run-framework-test.py`-t a kör tervével; az eredmény azonosítója, a futtató számolta és a ténylegesen futott hatókör a kör naplójába kerül, és piros futással a kör nem zárható le. Új skillnél, subagentnél vagy telepítő-kapcsolónál a hozzá tartozó teszteset is a kör része. A meta-prompt a részletekért a `Framework-development.md`-re mutat.

- **`L22-D9` — a minimális hatókör a módosítás nagyságából, gépiesen:** a `tests/run-framework-test.py --auto` a kör teljes módosítását nézi (`git diff <base>...` + a munkafa, ahol a `<base>` alapból a `main`), és ebből számolja ki, mi fut. A szabály a futtatóban él, nem az ágens mérlegelésén múlik; a `Framework-development.md` leírja:
  - **mindig:** T0 és T1/T1′ (olcsók, és a telepítő minden módosítás kimenetét érinti);
  - **T2:** az érintett skillek és subagentek, minden platformon és nyelven; ha a telepítő (`install.sh`, `install.ps1`, `install-helper.py`), a `models.json` vagy egy platform-ág változott, az összes skill és subagent az érintett platformokon;
  - **T3:** az érintett skillek — közvetlenül módosítva, vagy egy általuk beemelt közös blokk, subagent, script változott — **minden platformon és mindkét prompt-nyelven** (`L22-D11`);
  - **teljes mátrix** (T0–T3 minden skillre, minden platformon): ha a módosítás széles — a skillek legalább harmadát érinti, vagy a telepítő magja (`install-helper.py` közös része), illetve egy minden skillbe beemelt blokk változott. A küszöböt a futtató egy helyen tartja; az értéke a végrehajtáskor véglegesítendő;
  - a kiszámolt hatókört és az okát (melyik fájl miatt) a `summary.md` elején kiírja, hogy a kör naplójából visszakereshető legyen.

- **`L22-D11` — ami tesztelve van, minden nyelven és minden platformon; a három típus:** egy kiválasztott eset sosem szűkül nyelvre vagy platformra — a válogatás csak azt dönti el, *mely* skillek, subagentek és ágak futnak, nem azt, hogy hol (a Felhasználó döntése, `Q4`). Egyetlen kivétel az `antigravity-legacy` T2–T3-ja (`Q3`). A típusok:
  - **`smoke`:** T0 + T1/T1′ + T2 — minden kombináció, minden skill és subagent; a betöltésig jut, viselkedést nem vizsgál;
  - **`regression`:** a `smoke` + T3 a `D9` szerint érintett skillekre, minden platformon és nyelven;
  - **`full`:** T0–T3 minden skillre, minden platformon, mindkét prompt-nyelven (22 × 5 × 2 = 220 viselkedési futás, a legacy sor nélkül).
  Az `--auto` a `D9` alapján `regression`-t vagy `full`-t választ.
- **`L22-D12` — minden kör maga határozza meg a tesztjeit:** a specifikáció alatt a kör listájába egy „Tesztelés” szakasz kerül: a típus, a futtató számolta hatókörön felül futó esetek és az indok, és ha a kör új skillt, subagentet vagy kapcsolót hoz, a hozzá írandó esetek. A terv a futtató `--auto` hatókörét **csak bővítheti**; ha a kettő eltér, a futás a bővebbet futtatja, és a `summary.md` mindkettőt kiírja. A mérce a `D8` elve: kétség esetén a bővebb.
- **`L22-D10` — az `acceptance-check.sh` kivezetése:** a T0 kiváltja (ugyanaz a hash-minta, a mai számossággal); a script a `P2`-ben törlődik, a rá mutató hivatkozások a `Framework-development.md`-re mutatnak át.

## 4. Elvetett alternatívák

- **Csak valódi LLM-futás minden kombinációra** (T3 mindenhol): drága és lassú, és a véletlenszerűsége miatt nem jelez megbízhatóan. A hibák többségét a T0–T2 olcsóbban és determinisztikusan megfogja.
- **Szöveg-összevetés a T3-ban** (a skill kimenete egy elvárt szöveggel): minden modellváltásnál hamis riasztást adna. A keret kapui pontosan erre valók.
- **A `demo/` mint fixture:** túl nagy, és a fejlesztése a tesztet is elmozdítaná.
- **`pytest`:** új függőség lenne; a `unittest` és a `bats` elég.
- **A kör tesztje kézi döntésre bízva** (pl. a teljes T3-mátrix csak kézzel, kiadás előtt): a Felhasználó elvetette (`Q2`) — ami kézen múlik, kimarad. A kézi futtatás *lehetősége* megmarad (`D2`), de a kör tesztje nem múlhat rajta.
- **A T3 szűkítése nyelvre vagy platformra** (a `claude` két nyelven, a többi platform egyen, ~130 futás): ágens-javaslat volt, a Felhasználó elvetette (`Q4`) — ami tesztelve van, mindenhol tesztelve van.
- **Helyi `pwsh`, vagy `skip`, ha nincs:** a Felhasználó elvetette (`Q1`) — a `podman` mindig beszerezhető, a konténer pedig gépenként azonos futást ad.

## 5. Kérdések

**`Q3` — Mi legyen a deprecated `antigravity-legacy` sorral a T2–T3-ban?** — LEZÁRVA (2026-10-06)
*Háttér:* a `D5` szerint felmentő lista nincs: minden platformnak minden skillre és subagentre kell betöltési és viselkedési eset. Az `antigravity-legacy` viszont a gépen lévő `agy` 1.3.0-val mérten nem töltődik be — ezért deprecated. A T2–T3 rajta mindig piros lenne, és minden kör lezárását blokkolná.
*Javaslat:* a legacy sor T0 + T1 tesztet kap (a telepítés és a figyelmeztetés helyes-e), a T2–T3-ból **a futtatóba írt, indokolt kivétellel** marad ki; a kivétel a `summary.md`-ben minden futásnál látszik, és a sor megszűnésekor törlődik. Ez az egyetlen kivétel; a `D5` többi része változatlan.
*Döntés (a Felhasználó):* a javaslat elfogadva (*„Q3 ok”*).

**`Q4` — A T3 a két prompt-nyelven és minden platformon fusson-e?** — LEZÁRVA (2026-10-06)
*Háttér:* a T3 a drága réteg: egy `06-implement` vagy `07-validate` futás valódi modellel percekig tart és subagenteket indít. A `D9` teljes mátrixa: 22 skill × 5 betölthető platform × 2 prompt-nyelv = 220 viselkedési futás — órák, és jelentős költség. A két prompt-nyelv szövege párhuzamos (`lang-parity-check.py` őrzi), a platformok közti különbséget pedig a T2 nagyrészt lefedi.
*Javaslat:* a T3 a **referencia-platformon (claude) mindkét prompt-nyelven** fut; a többi platformon **egy prompt-nyelven** (a módosított fájl nyelvén, ha csak egy nyelv változott; különben angolul), és teljes mátrixnál is így. A T2 marad minden platformon, mindkét nyelven (olcsó). Ez a teljes mátrixot ~130 futásra viszi le.
*Döntés (a Felhasználó):* a javaslat elvetve. *„fontos hogy amit tesztelünk azt minden nyelven és minden platformon. Mindig meg kell határozni a hogy mit érdemes tesztelni. Ettől függetlenül lehet egy run-test.py aminek lenne paramétere: type: smoke, regressenion, full […] És ezt ember tudja futtatni, erről is írni kell a dokumentácibban. Viszont minden improvement körbe meg kell határozni hogy milyen tesztek fussanak. Sokkal nagyobb a veszteség, ha fejlesztés közben egy projekten jön elő a hiba, mint sem a keretrendszer fejleszétse közbne sokáig tesztelni. Ezt a meta-improve-prompts.md-ban is rögzíteni kell.”* → `L22-D11` (minden nyelv és platform, a három típus), `L22-D12` (a kör teszt-terve), `L22-D2` (kézi futtatás is), `L22-D8` (az elv a meta-promptban).


**`Q1` — Mi legyen az `install.ps1` tesztjével, ha nincs `pwsh`?** — LEZÁRVA (2026-10-06)
*Háttér:* a gépen nincs PowerShell; Fedorán telepíthető, vagy konténerből futtatható.
*Döntés (a Felhasználó):* *„a pwerShel-t mindig podman-el el kell indítani! ez mindig beszerezhető.”* → `L22-D6`: mindig konténerből, `skip` nincs.

**`Q2` — Melyik szint kötelező egy improve-kör végén?** — LEZÁRVA (2026-10-06)
*Háttér:* a T0–T1 olcsó, a T2 platformonként hitelesítést és skillenként egy hívást kér, a T3 teljes mátrixa drága. A javaslat egy kötelező alapszint volt, a teljes mátrix kézi indítással.
*Döntés (a Felhasználó):* *„A teszteket sosem kézzel futtatjuk, hanem a módosítás nagyságától kell megállapítsa az improvement kör.”* → `L22-D2` (csak `--auto`), `L22-D9` (a hatókör-szabály).

## 6. Végrehajtás

Csomagok (a `-tasks.md` tételesen):

- `P1` — váz: `tests/run-framework-test.py` a három típussal és az `--auto` hatókör-szabállyal (`D2`, `D9`, `D11`, `D12`), az eredmény-formátum (`D4`), a `.gitignore`;
- `P2` — T0 + a teljesség ellenőrzése (`D5`) + a referencia-kimenet felvétele;
- `P3` — T1 (`bats`) és T1′ (Pester, `podman`-konténerben, `D6`);
- `P4` — a fixture és a kiinduló állapotok (`D3`);
- `P5` — T2, platformonként;
- `P6` — T3, skillenként;
- `P7` — `Framework-development.md` (`D7`), meta-prompt (`D8`);
- `P8` — próba: egy szándékosan elrontott skill, subagent-frontmatter és telepítő-ág — mindegyiket meg kell fognia a megfelelő rétegnek; utána a teljes készlet zöld futása.

### 6.1 Tesztelés (`D12`)

A kör maga a tesztkészlet, ezért a végén **`full`** fut: T0–T3 minden skillre, minden platformon, mindkét prompt-nyelven (a legacy sor T2–T3 nélkül, `Q3`). Ez veszi fel a referencia-kimenetet is, és a `P8` szándékos hibáit mindegyik rétegnek meg kell fognia.

## 7. Napló

- **2026-10-06** — a lista felvéve a Felhasználó kérésére (*„Minden ágens minden skill-jére írjunk futtatható teszt eseteket és az install.sh minden ágára is…”*). A Felhasználó döntései: önálló kör (`list22`), csak helyben fut, saját minimális fixture, a gyökérben egy `Framework-development.md` a keret dokumentációjától függetlenül (a tesztek leírása és az improve-listás fejlesztési folyamat), a meta-promptban kötelező tesztfuttatás minden kör végén. A rétegek és a részletek ágens-javaslatok. Nyitott: `Q1`, `Q2`. Fájlt a 22-es listán kívül csak a `list21` fejlécében írtam (az előfeltétel-hivatkozás).
- **2026-10-06** — `Q1` és `Q2` lezárva a Felhasználó döntésével: a `pwsh` mindig `podman`-konténerből fut, `skip` nélkül (`L22-D6`); a teszteket sosem kézzel futtatjuk, a hatókört a kör a módosítás nagyságából számolja ki (`L22-D2`, új `L22-D9`). Nyitott kérdés nincs; a teljes mátrix küszöbértéke a végrehajtáskor véglegesítendő.
- **2026-10-06** — mérés (a `list20` munkafáján, scratchpadben): a 120 telepítés 14 s alatt hibátlan, az egyedi tartalom 758 fájl / 37 MB → a referencia hash-jegyzék, a tartalmi diff a `<base>` újratelepítéséből (`D4`); a `claude` `stream-json` `init` eseménye gépileg felsorolja a betöltött skilleket és ágenseket, az `agy agents` a projektben üres; a felsorolás nem bizonyít indíthatóságot → T2 = felsorolás + subagent-indítás (`D1`); a T3 akadályai (kérdező és GitHub-függő skillek) válaszlappal, `gh`-csonkkal és helyi csupasz távolival (`D1`); az `acceptance-check.sh` elavult → `D10`. Új nyitott kérdések: `Q3` (a legacy sor T2–T3-kivétele), `Q4` (a T3 nyelvi és platform-szélessége).
- **2026-10-06** — `Q3` lezárva (a legacy sor csak T0 + T1, egyetlen indokolt kivétellel). `Q4` lezárva, a javaslat elvetve: ami tesztelve van, minden nyelven és platformon (`L22-D11`); a futtató `tests/run-framework-test.py` lett (`--type smoke|regression|full`), ember is futtathatja, a doksi leírja (`D2`, `D7`); minden kör a specifikációban meghatározza a tesztjeit, a futtató `--auto` hatóköre a minimum (`L22-D12`); a meta-prompt rögzíti az elvet: a projektben előjövő hiba drágább, mint a keret hosszú tesztelése (`D8`). Nyitott kérdés nincs.
- **2026-10-06** — a futtató neve `tests/run-framework-test.py` (a Felhasználó döntése), hogy ne keveredjen a termék `run-tests.py`-jával.
