# A keretrendszer saját tesztkészlete: minden platform, minden skill és subagent, a telepítő minden ága

> **Állapot: SPECIFIKÁCIÓ ALATT (2026-10-06), nyitott kérdés nincs** (`Q1`–`Q16` lezárva, 5. szakasz; minden döntés jóváhagyva). Végrehajtás nem indult; tesztfájl, fixture, a `framework-development.md` teszt-részei (a fájl a `list20.2` óta van, ma az `improvements/` mappában) és a meta-prompt pontja még nincs. **Sorrend:** a `list20` végrehajtása után (az `agent.md`-telepítés megváltoztatja a telepítési kimenetet, a referencia-kimenetet arra kell felvenni), és a `list21` **után** (a Felhasználó döntése, 2026-10-06: *„a 21 fut előbb”*; a `list21` saját ellenőrzéssel fut, a tesztkészletnek a feloldott `antigravity` CI-ágat is le kell fednie).
>
> | téma | állapot | döntések | kérdés |
> |---|---|---|---|
> | 1. a rétegek: telepítési mátrix, telepítő-ágak, betöltési próba, viselkedési próba; **ami tesztelve van, minden nyelven (prompt × projekt) és minden platformon**; a T3 a `models.json` modelljeivel | a Felhasználó döntése | `L22-D1`, `L22-D11` | `Q3`, `Q4`, `Q7`, `Q8`, `Q12` lezárva |
> | 2. csak helyben fut, egy belépési ponttal (`tests/run-framework-test.py --type smoke\|regression\|full`), ember is futtathatja; **minden improve-kör maga határozza meg, mi fusson, a futtató számolta hatókör a minimum** | a Felhasználó döntése | `L22-D2`, `L22-D9`, `L22-D12` | `Q2`, `Q4` lezárva |
> | 3. saját, minimális fixture-projekt; **a kiinduló állapotok frissessége a kör dolga, a T0 ellenőrzi** | a Felhasználó döntése | `L22-D3`, `L22-D15` | `Q11` lezárva |
> | 4. az eredmények helye és formátuma; a referencia hash-jegyzékként; **`skip` csak névre szóló felmentéssel** | a Felhasználó döntése | `L22-D4` | `Q6`, `Q12` lezárva |
> | 5. a teljesség gépi ellenőrzése (új skill, subagent, kapcsoló teszt nélkül ne maradhasson) | jóváhagyva | `L22-D5` | `Q12` lezárva |
> | 6. az `install.ps1` tesztje: **a `pwsh` mindig `podman`-konténerből** | a Felhasználó döntése | `L22-D6` | `Q1` lezárva |
> | 7. a `framework-development.md` az `improvements/` mappában, a keret doksijától függetlenül | a Felhasználó döntése | `L22-D7` | — |
> | 8. a meta-prompt: minden kör meghatározza és lefuttatja a tesztjeit; **a legkisebb halmaz, amely igazolja, hogy semmi nem romlott el** | a Felhasználó döntése | `L22-D8` | `Q4`, `Q9` lezárva |
> | 9. az `acceptance-check.sh` kivezetése | jóváhagyva | `L22-D10` | `Q12` lezárva |
> | 10. a mátrix a telepítő támogatott listáiból, nem rögzített számmal | a Felhasználó döntése | `L22-D13` | `Q5` lezárva |
> | 11. **egy futás legfeljebb 1 óra**, maximális párhuzamossággal | a Felhasználó döntése | `L22-D14` | `Q9`, `Q10` lezárva |
> | 12. a kör tesztterve gépi blokkban, `--plan`-nel | a Felhasználó döntése | `L22-D16` | `Q13` lezárva |
> | 13. engedélyek: teljes engedély az eldobható másolatban, az EX1 külön esettel | a Felhasználó döntése | `L22-D17` | `Q14` lezárva |
> | 14. a CI-út: `--selftest` és egy valódi hívás CI-ágensenként | a Felhasználó döntése | `L22-D18` | `Q15` lezárva |
> | 15. **a mérésben talált két hiba javítása ebben a körben** (`P9`): a `copilot` skilljei `.github/skills/`-be, a scriptek üzenetei a projekt nyelvén | a Felhasználó döntése, mérve | `L22-D19`, `L22-D20` | `Q16` lezárva |
>
> *(Források: a Felhasználó kérése (2026-10-06); `prompts/scripts/acceptance-check.sh` (a `SHA256SUMS`-minta); `install.sh` `parse_args`; `install-helper.py` `main`; a `list20` 2.4 (`unknown component: tool "Edit"` — a hiba, amit csak a valódi CLI fog meg). Pipálólista: `improvements/improvement-cycles/improve-list22-tasks.md`. A specifikáció az `improve-list21` munkafáján készült, a `list21` végrehajtásával párhuzamosan (2026-10-06); a végrehajtás saját `improve-list22` branch-en fut, amely még nem létezik.)*

---

## 0. Hogyan használd ezt a dokumentumot

- **0.1** a hatókör, **1.** az indíték, **2.** a mért állapot, **3.** a döntések, **4.** az elvetett alternatívák, **5.** a nyitott kérdések, **6.** a végrehajtás csomagjai, **7.** a napló.
- A specifikálás alatt csak ez a fájl és a `-tasks.md` párja íródik; a végrehajtás a Felhasználó jelére indul.

## 0.1 A kör hatóköre

A keretrendszer **saját** tesztkészlete, amely a `prompts/` és a telepítők változásait védi: minden platform (`claude`, `codex`, `antigravity`, `antigravity-legacy`, `cursor`, `copilot`) minden skillje és subagentje, valamint az `install.sh` és az `install.ps1` minden ága. Egy belépési ponttal, helyben fut, egy saját minimális fixture-projekten. A fejlesztési folyamat leírása (hogyan bővül a keret improve-listákkal, hogyan futnak a tesztek) egy új, a gyökérben álló `framework-development.md`-be kerül. **A kör a specifikáció mérésében talált két termékhibát is javítja** (`P9`, a Felhasználó döntése, `Q16`): a `copilot` skilljeinek formátumát (`D19`) és a telepített scriptek üzeneteinek nyelvét (`D20`) — ezek a termék szövegét és a felhasználói dokumentációt is érintik (6.2).

**Nem tartozik ide:** a telepített projektek tesztjei (azok a keret *terméke*: `run-tests.py`, `/as-run-tests`); GitHub Actions vagy más távoli futtatás (`L22-D2`); a `prompts/scripts/` kapu-scriptjeinek egységtesztje (külön kör lehet; itt a scriptek csak orákulumként szerepelnek a viselkedési próbában).

## 1. Az indíték

A Felhasználó kérése (2026-10-06): *„Minden ágens minden skill-jére írjunk futtatható teszt eseteket és az install.sh minden ágára is, hogy többet ne fordulhasson elő, hogy egy változtatás elront mindent.”* Ma egy módosítás után csak a szöveges ellenőrzők futnak (`lang-parity-check.py`, `docs-tree-check.py`, `product-text-check.py`); azt, hogy a telepített skill és subagent egy valódi platformon betöltődik és működik, semmi nem méri. A `list20` 2.4-ben például egy ismeretlen eszköznév minden író ágenst elrontott volna, pedig minden szöveges ellenőrzés zöld lett volna.

## 2. A mért állapot (2026-10-06)

- **Meglévő teszt-jellegű eszköz:** egyetlen egy, az `acceptance-check.sh`. Ez a kétnyelvűsítés egyszeri elfogadási sora: hash-listát készít a telepítési kimenetről (5 platform × skillek + subagentek), és azt veti össze egy alapfelvétellel. Általános regressziós készletként nem használható, de a mintája átvehető.
- **Az `install.sh` ágai** (`parse_args`, `main`): 8 kapcsoló (`--platform`, `--prompt-lang`, `--project-lang`, `--path`, `--force`, `--sdd-mode`, `--ci-agent`, `--ci-agent-command`) és a `-h`, legalább 12 hibaág `exit 2`-vel, interaktív menük (útvonal, platform, nyelvek, SDD-mód), a `history`-fájl, a régi Antigravity-kapcsoló kezelése (`check_legacy_antigravity_flag`), a `--force` felülírása. Az `install.ps1` ugyanezt adja PowerShellben (1208 sor).
- **A számosság:** 6 platform, 22 skill, 12 subagent (nyelvenként). A telepítési mátrix ma: 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 4 CI-ágens: `SUPPORTED_CI_AGENTS = claude-code, cursor, copilot, command`) = 120 telepítés. A `list21` felveszi az `antigravity` CI-ágenst, ezzel 6 × 2 × 2 × 6 = 144 lesz — ezért a darabszámot a futtató számolja (`L22-D13`); a lentebb álló „120” a mérés pillanatára igaz.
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

### 2.1 Második mérés (2026-10-06, a specifikáció lezárása előtt)

A mérés a scratchpadben futott, a `01f0a4b` munkafáján (a `list21` addig csak a saját listáit módosította, a telepítő változatlan). Telepítés: `--prompt-lang en --project-lang en`, platformonként egy üres git-repóba.

- **A legengedékenyebb fejetlen mód platformonként** (`D17`, a `--help` kimenetéből, a `claude`-on, az `agy`-n, a `cursor`-on és a `copilot`-on futással is igazolva):

  | platform | parancs | megjegyzés |
  |---|---|---|
  | `claude` 2.1.291 | `claude -p … --dangerously-skip-permissions` | `--max-budget-usd` költségkorlátnak |
  | `antigravity` (`agy` 1.3.0) | `agy -p … --dangerously-skip-permissions` | az `init` esemény `permission_mode: always-proceed`; `--print-timeout` időkorlátnak |
  | `codex` 0.147.0 | `codex exec --dangerously-bypass-approvals-and-sandbox … </dev/null` | stdin nélkül `Failed to read prompt from stdin` |
  | `cursor-agent` 2026.10.01 | `cursor-agent -p … --force --trust` | |
  | `copilot` 1.0.80 | `copilot -p … --allow-all` | |

- **T2, felsorolás:**
  - `claude`: a `stream-json` `init` eseménye mind a 22 `as-*` skillt és mind a 12 subagentet felsorolja, a beépített ágensekkel (`Explore`, `Plan`, `general-purpose` …) együtt, ezért az összevetés: **a telepített halmaz része a felsoroltnak**. Egy hívás `haiku`-val: 3,7 s, 0,02 USD.
  - `agy`: az `init` esemény csak az eszközöket sorolja; az `agy agents` a projektben továbbra is üres (`rc=0`), az okát a `--help` nem árulja el. **Egy modell-kérdés viszont mind a 12 subagentet és mind a 22 skillt visszaadta** (az `invoke_subagent` eszköz leírásából; 15,6 s). A felsorolás itt nem determinisztikus forrásból jön, ezért a hiány `fail`, de a meglét csak az indítással (lent) bizonyított.
- **T2, subagent-indítás** (`implement-fixer`, egyszavas feladat, az öt platform párhuzamosan): `claude` 15,2 s ✓ · `agy` 34,6 s ✓ · `cursor` 29,5 s ✓ · `copilot` **✗** (lent) · `codex` **nem mérhető** (lent).
- **🔴 Valódi hiba, a `copilot` sor: a statikus kontextus a modell ablakának 230%-a.** A Copilot CLI minden `.github/instructions/*.instructions.md`-t betölt; a keret 22 skillje ott 1,5 MB, `applyTo` nélkül. A hívás *„Static context is using 230% of available input tokens”* figyelmeztetéssel, érdemi válasz nélkül ér véget. Ugyanebben a telepítésben az `instructions/` mappa nélkül a hívás 26,6 ezer bemeneti tokennel hibátlan (üres repóban 25,2 ezer). Ok-szűkítés (ugyanaz a hívás, fájlokat kivéve): az ágensek nélkül 229% (marad a hiba), az utasítás-fájlok nélkül `OK`, 2 utasítás-fájllal (111 KB) `OK` 65,8 ezer tokennel — **a 22 `.instructions.md` okozza**, mert a CLI mindet minden munkamenet elejére beteszi. **A Felhasználó egy valódi, telepített projektjében is igazolta** (2026-10-06): *„Static system messages and tool definitions exceed the model's usable context budget”*, *„No response was returned”*, `AI Credits 0`; ugyanez a hívás a home mappában (keret nélkül) `OK`. A VS Code-beli Copilot Chat viselkedését nem mértük. **A `copilot` platform a CLI-ben ma nem használható** — pontosan az a hibaosztály, amelyet a T2-nek meg kell fognia, és amelyet egyetlen szöveges ellenőrző sem lát.
- **A `codex` nem mérhető ebből a környezetből:** a Claude Code sandboxán és azon kívül is `invalid peer certificate: UnknownIssuer` (a gépen céges gyökértanúsítvány van a rendszer trust-tárában, a `codex` nem azt olvassa); a rendszer CA-csomagjával való próbát a munkamenet engedély-szabálya nem engedte. A Felhasználónak kézzel kell lefuttatnia (a parancs a 7. szakasz naplójában).
- **🔴 Valódi hiba, a projekt nyelve:** angol projektben (`--project-lang en`) a `cycle-status` script kimenete magyar (a `list18` `L18-D50` ezt már feljegyezte, és még fennáll). A `D11` négy nyelvpárja ezért szükséges: az angol projektpáron a T3 ezt piroson fogja.
- **Párhuzamosság (`claude`, `haiku`, rövid hívás):** 1 hívás 2,9 s; 8 párhuzamos 5,6 s, 8/8 ✓; 16 párhuzamos 8,3 s, 16/16 ✓ — kéréskorlátba nem ütközött; a többletidő a CLI-indítás helyi költsége.
- **T3, alsó becslés:** a `/as-cycle-status` teljes fejetlen futása a telepített modellbeosztással: 9,9 s, 3 kör, 0,18 USD. Nehéz skill (pl. `06`, `07`) futásidejét csak a fixture (`P4`) mellett lehet mérni.
- **Az órás korlát becslése:** a `full` 440 T3-futása platformonként 88; 16 párhuzamos sorral ez 6 hullám, vagyis **egy T3-eset legfeljebb ~8 percig tarthat**, hogy a T0–T2 és az újrapróbálások mellett beférjen. A T2 platformonként 4 felsorolás + 48 indítás, 16 párhuzamossal 1–3 perc.
- **T1′, `pwsh` a konténerben:** a hivatalos `mcr.microsoft.com/powershell:lts-7.4-ubuntu-22.04` (329 MB, letöltés 10,7 s) **nem tartalmaz sem Pestert, sem `python3`-at**, pedig az `install.ps1` az `install-helper.py`-t hívja. Saját image kell: a hivatalos image + `python3` + `git` + Pester 5.7.1 — az építés 33 s, egy telepítés a konténerben 0,5 s. **Az `install.ps1` PowerShell-paramétereket vár** (`-Platform`, `-PromptLang`, `-ProjectLang`, `-Path`, `-Force`, `-SddMode`, `-CiAgent`, `-CiAgentCommand`, `-Help`), nem `--` kapcsolókat — a T1′ eset-azonosítói a T1-ével egyeznek, a kapcsolók nem.
- **Egyezésvizsgálat, egy kombinációra** (`claude`, en/en): az `install.ps1` a konténerben és az `install.sh` bájtra azonos fát hoz létre (68 fájl). Az egyetlen eltérés két `__pycache__/*.pyc` volt, de azokat a korábbi skillfutás hagyta ott — **a T0 és az egyezésvizsgálat csak friss telepítésen fusson, és a `__pycache__`-t hagyja figyelmen kívül.**
- **A `copilot` javítási útja, mérve:** a `copilot skill --help` szerint a CLI a projekt `.github/skills/`, `.agents/skills/` vagy `.claude/skills/` mappájából `SKILL.md`-ket igény szerint tölt be. A próba-projektben a 22 `.instructions.md`-t változatlan tartalommal `.github/skills/<név>/SKILL.md`-be tettem, az `instructions/` mappát töröltem: a statikus kontextus **29,8 ezer token** (230% helyett), a `copilot skill list` mind a 22-t látja, és a `/as-cycle-status` betöltődik és lefuttatja a `.github/scripts/cycle-status.py`-t (19,7 s). A VS Code-beli Copilot Chat viselkedését ezzel a formával sem mértük.
- **A magyar üzenetek mérete, mérve:** a telepített scriptek (`prompts/scripts/`, a karbantartói eszközök nélkül, és `prompts/ci/`) közül **31 fájlban ~636 olyan sor** van, amely kiíró hívásban (`print`, `warn`, `echo`, `SystemExit` …) ékezetes magyar szöveget tartalmaz (alsó becslés: a többsoros szövegeket nem számolja). A legtöbb: `ci-run-review-merge.sh` 114, `ci-run-skill.sh` 50, `tc8-gate-check.py` 43, `failure-counter.py` 37, `analyze-gate-check.py` 37. A nyelvi tábla (`prompts/lang/status-keys.json`) `ui` része ma nyelvenként 125 kulcs; a telepítő a `lang-keys.json`-be helyesen `lang = en`-t ír, a scriptek a mező- és fejlécneveket már onnan veszik, az üzeneteket nem.
- **A CI `--selftest`** (`D18`): mind a négy CI-ágensre (`claude-code`, `cursor`, `copilot`, `command`) `rc=0`, ~10 ms — a T1 költsége elhanyagolható.

## 3. Döntések

Minden döntés jóváhagyva (2026-10-06). A `D2`, `D3`, `D6`–`D9`, `D11`–`D20` lényegét a Felhasználó döntötte el; a `D1`, `D4`, `D5`, `D10` ágens-javaslat volt, a Felhasználó a jóváhagyást rám bízta (`Q12`), és változatlanul elfogadtam őket, a `Q5`–`Q11` döntéseivel kiegészítve.

- **`L22-D1` — négy réteg, olcsótól a drágáig:**
  - **T0 – telepítési mátrix:** a teljes mátrix (a futtató számolja, `D13`) minden kombinációjának telepítése ideiglenes mappába. Mindig friss mappába telepít, és a `__pycache__`-t figyelmen kívül hagyja (2.1). Vizsgálja a fájlfát, a frontmattert a platform sémája szerint (az Antigravity eszközneveit a `ANTIGRAVITY_TOOL_MAP` mért regiszteréből), hogy minden hivatkozás feloldódik (a skillek által hívott scriptek és a közös blokkok a helyükön vannak), és hogy nem maradt kibontatlan helyőrző. Összeveti a kimenetet a rögzített referencia-kimenettel (`D4`), és a fixture kiinduló állapotait a keret kapuival ellenőrzi (`D15`). Másodpercek alatt lefut, tokenköltsége nincs.
  - **T1 – a telepítők ágai:** `bats` az `install.sh`-ra, Pester az `install.ps1`-re (`D6`). Minden kapcsolóra van egy jó és egy hibás eset, minden hibaágra az elvárt `exit 2` és üzenet. Az interaktív menük stdin-ről kapják a választ; külön eset a `--force`, a `history`-fájl, a `centralized` mód `.ci/` mappája és a régi Antigravity-kapcsoló. Egyezésvizsgálat: ugyanazokkal a kapcsolókkal az `.sh` és a `.ps1` ugyanazt a fát hozza létre.
  - **T2 – betöltési próba:** minden platform valódi CLI-je fejetlen (headless) módban betölti-e a telepített skilleket és subagenteket hiba nélkül. A fő munkamenet olcsó modellel fut, a subagentek viszont a telepített frontmatterük szerinti modellel indulnak, mert egy hibás modell-azonosító (`models.json`) is csak indításkor derül ki. Két lépés (2. szakasz, mérve):
    - **felsorolás:** ahol a CLI gépileg kiírja a betöltött skilleket és ágenseket (`claude`: a `stream-json` `init` eseménye), egy hívás platformonként és nyelvpáronként (`D11`), és a telepített halmaz része a felsoroltnak (a beépített ágensek is megjelennek, 2.1); ahol nincs ilyen, egy modell-kérdés nyelvpáronként (az `agy`-n mérve mind a 34 név visszajött, 2.1), és ha ez nem ad teljes listát, skillenként egy rövid hívás („töltsd be, és add vissza az első fejlécét”);
    - **indítás:** minden subagent minden platformon ténylegesen elindul egy egyszavas feladattal — a felsorolás ezt nem bizonyítja (a `list20` 2.4 hibája indításkor jön elő).
    Ez fogja meg azt, ami fájlszinten hibátlan, a platformon mégsem él.
  - **T3 – viselkedési próba:** a fixture-projekten (`D3`) minden skill lefut egy előkészített kiinduló állapotból, **a telepített `models.json` szerinti modellekkel** (`Q8`: azt méri, ami egy projektben is fut; olcsó modellel a bukás oka a modell is lehetne). Egy eset a skill legkisebb, még bizonyító szeletét futtatja, minimális kiinduló állapotból, hogy a futás beférjen az órás korlátba (`D14`). Az eredményt nem szövegre vizsgálja, hanem a keret meglévő determinisztikus kapuival (`analyze-gate-check.py`, `dod-check.py`, `validate-gate-check.py` stb.) és az elvárt artefaktumok jelenlétével. A futás véletlenszerűsége miatt egy bukott esetet egyszer újrapróbál; az eredményben mindkét futás megmarad. A fejetlen futás akadályai (2. szakasz) így oldódnak fel:
    - **kérdező skill:** az eset a skill promptja mellé egy előre megírt válaszlapot ad („ha kérdeznél, ezek a válaszok”), és ha a skill ettől eltérő kérdésnél megáll, az `fail`, a kérdés a naplóban;
    - **GitHub:** a `list18` próbájának mintájára `gh`-csonk és egy helyi, csupasz (`bare`) git-távoli, hálózat és token nélkül;
    - **telepítés, Sonar:** a fixture `conventions.md`-je egy helyi, ártalmatlan telepítési parancsot és `Sonar mode: none`-t deklarál.
- **`L22-D2` — csak helyben, egy belépési ponttal:** `tests/run-framework-test.py` (Python, mint a keret többi scriptje). Két használat:
  - **a kör zárása:** az improve-kört végrehajtó ágens futtatja a kör végén, a kör saját teszt-tervével (`L22-D12`); a futtató a módosításból kiszámolja a minimális hatókört (`--auto [--base <ref>]`, `L22-D9`), és a kör terve ezt csak bővítheti, szűkíteni nem;
  - **kézi futtatás:** ember is indíthatja a típus megadásával (`--type smoke|regression|full`, `L22-D11`), pl. kiadás előtt vagy egy projektben előjött hiba után; a `framework-development.md` leírja.
  A szűkítő kapcsolók (`--level`, `--platform`, `--skill`, `--prompt-lang`, `--project-lang`) csak a tesztkészlet saját fejlesztéséhez és hibakereséshez valók; egy kör lezárásához szűkített futás nem érvényes. Távoli pipeline nincs.
- **`L22-D3` — saját minimális fixture:** `tests/fixture/`, egy apró, futtatható projekt (néhány Python-függvény `unittest`-tel, külső függőség nélkül), amelyhez a skillek kiinduló állapotai (`specs/cycle-…` a fázisok előtti állapotban) rögzített pillanatképekként tartoznak. Így minden skill önállóan, az előző fázisok újrafuttatása nélkül próbálható. A `demo/` érintetlen marad.
- **`L22-D4` — az eredmények helye és formátuma:**
  - hely: `tests/results/<UTC-időbélyeg>-<típus>/` (a típus `smoke`, `regression`, `full`, vagy `dev` a szűkített fejlesztői futásnál), gitignore-olva; a `tests/results/latest` a legutóbbira mutat;
  - formátum: `summary.json` (gépi: futás-azonosító, git-commit, típus, a futott rétegek, esetenként `id`, `pass`/`fail`/`skip`, időtartam, a napló útja), `summary.md` (emberi összefoglaló), esetenként egy napló (`cases/<id>.log`, T2–T3-nál a CLI teljes kimenetével);
  - a `skip` **sosem csendes**: oka mindig a `summary`-ban áll (pl. nincs hitelesítés egy CLI-hez), és a kilépési kód `0` csak akkor lehet, ha nincs `fail`;
  - **a `skip` a kör lezárásánál pirosnak számít** (`Q6`), kivéve, ha a kör „Tesztelés” szakasza az adott platformot vagy esetet **név szerint, indokkal** felmenti; a felmentés a `summary.md`-ben a `skip` mellett látszik. Felmentés nélküli `skip` mellett a futtató `--auto` és `--type` módban is nem nulla kóddal lép ki;
  - a referencia-kimenet (T0) a repóban, verziókezelve, **hash-jegyzékként** (`tests/golden/manifest.txt`: kombináció, relatív út, SHA-256 — az `acceptance-check.sh` mintája), nem teljes fával: az egyedi tartalom 37 MB (2. szakasz). Eltérésnél a teszt elbukik, és a futtató az eltérő fájlok tartalmi diffjét is kiírja a naplóba: a `<base>` ref telepítését egy ideiglenes `git worktree`-ből újraépíti, és azzal veti össze. Csak `tests/run-framework-test.py --level 0 --accept` frissítheti a jegyzéket, így a szándékos változás (mely kombináció, mely fájl) diffként látszik a commitban;
  - az `--accept`-et a kört végrehajtó ágens futtatja, ezért az elfogadás nem bizonyíték: a kör naplójába a megváltozott kombinációk és fájlok összesítése kerül, és **egy olyan változás, amelyet a kör módosítása nem magyaráz** (pl. csak a `claude`-ág változott, mégis módosul a `codex` kimenete), a kör naplójában külön megnevezendő;
  - az improve-kör naplójába a futás azonosítója és egy összesítő sor kerül.
- **`L22-D5` — teljesség gépi ellenőrzéssel:** a T0 maga ellenőrzi halmazként, hogy minden `skills-*/` skillnek van T2- és T3-esete, minden `agents-*/` subagentnek T2-esete (betöltés és indítás; viselkedését a hívó skill T3-esete méri), minden platformnak és minden `SUPPORTED_CI_AGENTS`-elemnek legalább egy esete, és hogy az `install.sh`/`install.ps1` minden kapcsolóját és minden `error` üzenetét legalább egy T1-eset lefedi. Felmentő lista nincs; az egyetlen kivétel a legacy sor T2–T3-ja (`Q3`), a futtatóban indokkal. Egy új skill, subagent vagy kapcsoló így nem maradhat teszt nélkül.
- **`L22-D6` — az `install.ps1`:** a T1′ Pester-esetei a T1 `bats`-eseteinek párjai, azonos azonosítókkal. **A `pwsh` mindig `podman`-konténerből fut** (saját image a `tests/`-ben álló `Containerfile`-ból: a hivatalos `powershell:lts-7.4` rögzített címkével + `python3` + `git` + Pester 5.7.1, mert a hivatalos image-ben egyik sincs, 2.1), akkor is, ha a gépen van helyi `pwsh` — így a futás gépenként azonos. A T1′ sosem `skip`: ha a `podman` vagy az image nem érhető el, az `fail`, a kiírt teendővel (a `podman` mindig beszerezhető).
- **`L22-D7` — `framework-development.md` az `improvements/` mappában:** a keret fejlesztőinek szól, és **független** a keret felhasználói dokumentációjától (`docs/`, `README`). Tartalma:
  - a fejlesztési folyamat: a keret `improvements/improvement-cycles/improve-listXX.md` körökben bővül, mindegyikhez egy `improve-listXX-tasks.md` pipálólista készül; a körök menete (felvétel, specifikálás, végrehajtás a Felhasználó jelére, lezárás);
  - a tesztek: mit tesztel melyik réteg (T0–T3), hogyan futnak (`tests/run-framework-test.py` példákkal, a három típus — `D11` — és hogy ember is futtathatja, pl. kiadás előtt vagy egy gyanús hiba után), mi kell hozzá (`bats`, `podman` a `pwsh`-hoz, a CLI-k hitelesítése), mennyi idő és költség;
  - a mátrix képlete (`D13`), az órás korlát és az ütemezés (`D14`);
  - az eredmények helye és formátuma, a `skip`-felmentés (`D4`), a referencia-kimenet elfogadása;
  - a kiinduló állapotok frissítése, ha egy kör fájlszerkezetet változtat (`D15`);
  - hogyan kell új tesztesetet írni új skillhez, subagenthez vagy kapcsolóhoz.
  Egynyelvű (magyar), mert nem települ és nem a termék része; a `lang-parity-check.py` hatókörén kívül esik, és a `product-text-check.py` `ROOT_FILES` listájába sem kerül (abban szabadon hivatkozhat improve-listára és döntés-azonosítóra). A `docs-tree-check.py` a gyökérből csak a README-párt nézi, ezért nem érinti.
- **`L22-D8` — a meta-prompt:** a `improvements/meta-improve-prompts.md` „Feladatod” részébe kötelező pont kerül:
  - **az elv** (`Q9`, a korábbi „kétség esetén többet tesztelünk, az idő nem ok a szűkítésre” helyett): a kör **a legkisebb esethalmazt** futtatja, amellyel igazolható, hogy semmi nem romlott el, és a keret mehet az ügyfelek felé; egy futás **legfeljebb 1 óra**, maximális párhuzamossággal (`D14`). A szűkítés azon múlik, *mely* esetek futnak és mennyire rövidek — egy kiválasztott eset nyelvre vagy platformra nem szűkül (`D11`). Az indok változatlan: egy projektben előjövő hiba drágább, mint a keret tesztelése, ezért a minimális halmaz sem hagyhat ki érintett skillt, subagentet vagy ágat;
  - **a specifikáció része a teszt-terv:** minden `improve-listNN.md` kap egy „Tesztelés” szakaszt (`L22-D12`), amely megmondja, milyen típus és mely esetek futnak, és miért, mely `skip` van felmentve (`D4`), és mely kiinduló állapotot kell frissíteni (`D15`);
  - **a kör végén** az ágens lefuttatja a `tests/run-framework-test.py`-t a kör tervével; az eredmény azonosítója, a futtató számolta és a ténylegesen futott hatókör a kör naplójába kerül, és piros futással a kör nem zárható le. Új skillnél, subagentnél vagy telepítő-kapcsolónál a hozzá tartozó teszteset is a kör része. A meta-prompt a részletekért a `framework-development.md`-re mutat;
  - **a „Bármit is módosítasz” ellenőrzőlista** új, tizenharmadik pontot kap: zöld-e a kör tesztterve szerinti futás, és fedi-e eset az új skillt, subagentet, kapcsolót, CI-ágenst; a „tizenkét dolgot” szöveg „tizenhárom”-ra változik;
  - a meta-prompt többi érintett helye: a 179. sor `acceptance-check.sh`-hivatkozása (`D10`), és a lezáráskor a szokásos „A promptok aktuális állapota” bekezdés a `list22`-ről (a két javítással, `D19`, `D20`).

- **`L22-D9` — a minimális hatókör a módosítás nagyságából, gépiesen:** a `tests/run-framework-test.py --auto` a kör teljes módosítását nézi (`git diff <base>...` + a munkafa, ahol a `<base>` alapból a `main`), és ebből számolja ki, mi fut. A szabály a futtatóban él, nem az ágens mérlegelésén múlik; a `framework-development.md` leírja:
  - **mindig:** T0 és T1/T1′ (olcsók, és a telepítő minden módosítás kimenetét érinti);
  - **T2:** az érintett skillek és subagentek, minden platformon és a négy nyelvpáron; ha a telepítő (`install.sh`, `install.ps1`, `install-helper.py`), a `models.json` vagy egy platform-ág változott, az összes skill és subagent az érintett platformokon;
  - **T3:** az érintett skillek — közvetlenül módosítva, vagy egy általuk beemelt közös blokk, subagent, script változott — **minden platformon és a négy nyelvpáron** (`L22-D11`);
  - **teljes mátrix** (T0–T3 minden skillre, minden platformon): ha a módosítás széles — a skillek legalább harmadát érinti, vagy a telepítő magja (`install-helper.py` közös része), illetve egy minden skillbe beemelt blokk változott. A küszöböt a futtató egy helyen tartja; az értéke a végrehajtáskor véglegesítendő;
  - **a tesztkészlet saját változása** (`tests/`): az érintett réteg teljes futása (a fixture vagy egy kiinduló állapot változásánál az érintett skillek T3-ja is);
  - **csak dokumentáció** (`docs/`, README, `framework-development.md`) változása: a „mindig” sor (T0 + T1/T1′) elég, a szöveges kapuk mellett;
  - **CI-scriptek** (`prompts/ci/`) változása: a `D18` T1- és T2-esetei minden CI-ágensre, a `ci-run-review-merge.sh`-é a T3-eset is;
  - a kiszámolt hatókört és az okát (melyik fájl miatt) a `summary.md` elején kiírja, hogy a kör naplójából visszakereshető legyen.

- **`L22-D11` — ami tesztelve van, minden nyelven és minden platformon; a három típus:** egy kiválasztott eset sosem szűkül nyelvre vagy platformra — a válogatás csak azt dönti el, *mely* skillek, subagentek és ágak futnak, nem azt, hogy hol (a Felhasználó döntése, `Q4`). **A „minden nyelv” a prompt nyelve × a projekt nyelve mind a négy párosítása** (`Q7`: a projekt nyelve 36 fájlt változtat, és a scriptek kimenetének nyelvét is adja); a T2 és a T3 **izolált módban** fut; a CI-ágakat (`.ci/`) a T0 fájlszinten, a CI-scripteket a `D18` saját esetei fedik le. Egyetlen kivétel az `antigravity-legacy` T2–T3-ja (`Q3`). A típusok:
  - **`smoke`:** T0 + T1/T1′ + T2 — a T0 a teljes mátrixon, a T2 minden skillre és subagentre, minden platformon, a négy nyelvpáron; a betöltésig jut, viselkedést nem vizsgál;
  - **`regression`:** a `smoke` + T3 a `D9` szerint érintett skillekre, minden platformon és a négy nyelvpáron;
  - **`full`:** T0–T3 minden skillre, minden platformon, a négy nyelvpáron (22 × 5 × 4 = 440 viselkedési futás, a legacy sor nélkül) — és ez is az órás korláton belül (`D14`).
  Az `--auto` a `D9` alapján `regression`-t vagy `full`-t választ.
- **`L22-D12` — minden kör maga határozza meg a tesztjeit:** a specifikáció alatt a kör listájába egy „Tesztelés” szakasz kerül: a típus, a futtató számolta hatókörön felül futó esetek és az indok, és ha a kör új skillt, subagentet vagy kapcsolót hoz, a hozzá írandó esetek. A terv a futtató `--auto` hatókörét **csak bővítheti**; ha a kettő eltér, a futás a bővebbet futtatja, és a `summary.md` mindkettőt kiírja. A mérce a `D8` elve: a bővítés csak olyan esetet vehet fel, amely a kör módosítása miatt kell az igazoláshoz, és az egész belefér az órás korlátba (`D14`). A terv itt nevezi meg a `D4` szerinti `skip`-felmentéseket is.
- **`L22-D10` — az `acceptance-check.sh` kivezetése:** a T0 kiváltja (ugyanaz a hash-minta, a mai számossággal); a script a `P2`-ben törlődik, a rá mutató hivatkozások (mérve, 2026-10-06: az `install-helper.py` karbantartói kizáró listája, az `ale-spec-directory-structure.md` 122. sora, a `meta-improve-prompts.md` 167. sora) a `framework-development.md`-re mutatnak át, vagy törlődnek. A telepítési kimenet ettől nem változik (a script eddig sem települt).
- **`L22-D13` — a mátrix a telepítő listáiból** (`Q5`): a futtató a platformok, a prompt- és projekt-nyelvek és a `SUPPORTED_CI_AGENTS` listájából állítja elő a mátrixot, nem rögzített számból. A lista és a `framework-development.md` csak a képletet írja le; a `summary.md` minden futásnál kiírja a tényleges darabszámot. Egy új CI-ágens vagy platform így magától bekerül, és a `D5` teljesség-ellenőrzése jelez, ha nincs hozzá eset.
- **`L22-D14` — egy futás legfeljebb 1 óra, maximális párhuzamossággal** (`Q9`, `Q10`):
  - **tervezési követelmény:** az eseteket úgy kell megírni, hogy a `full` is beérjen 1 órán belül — a T3-esetek a skill legkisebb, még bizonyító szeletét futtatják, minimális kiinduló állapotból;
  - **ütemezés:** platformonként külön sor, a platformok párhuzamosan, **és a platformon belül is párhuzamosan, a szolgáltató kéréskorlátjáig**; a párhuzamosság platformonkénti felső határa a futtatóban egy helyen él, kezdőértéke 16 (a `claude`-on mérve kéréskorlát nélkül, 2.1), a végleges értéket a `P8` mérése adja;
  - **egy T3-eset költségvetése:** legfeljebb ~8 perc (a 2.1 becslése: 88 eset platformonként, 16 párhuzamos sor, 6 hullám) — az esetenkénti időkorlát kezdőértéke ez;
  - **elszigetelés:** minden eset saját ideiglenes másolatban fut (fixture, git-állapot, csupasz távoli), így a párhuzamos esetek nem írják egymás fájljait;
  - **esetenkénti időkorlát:** a túllépés `fail`, a napló a helyén marad (egy kérdésre váró vagy hurokba került skill nem akasztja meg a futást);
  - **becslés indulás előtt:** a futtató a korábbi futásidőkből megbecsüli a futást, és a `summary.md` elejére kiírja;
  - **kemény leállítás 60 percnél:** a futás `fail`, a le nem futott esetek listájával; a kör nem zárható le. A határidő nem kapcsolható ki és nem emelhető (a szűkítő kapcsolós fejlesztői futást sem kivéve).
- **`L22-D15` — a kiinduló állapotok frissessége** (`Q11`): ha egy kör megváltoztatja egy keret-fájl szerkezetét (pl. `plan.md`, `analyze-report.md`), a hozzá tartozó kiinduló állapot frissítése a kör része, és a kör „Tesztelés” szakasza megnevezi. A T0 minden kiinduló állapotot lefuttat a keret saját szerkezeti kapuin (azon a szinten, ameddig az állapot eljutott); az elavult állapot `fail` — így a régi szerkezeten nem lehet hamisan zöld a T3.
- **`L22-D16` — a kör tesztterve gépileg olvasható** (`Q13`): a lista „Tesztelés” szakaszában egy kötött alakú blokk áll (```` ```framework-test ```` YAML: `type`, a számolt hatókörön felüli esetek, a `skip`-felmentések indokkal, a frissítendő kiinduló állapotok), mellette a szöveges indoklás. A futtató `--plan improvements/improvement-cycles/improve-listNN.md`-vel kapja meg; ha nincs megadva, a branch nevéből (`improve-listNN`) keresi. Hiányzó vagy hibás blokk `fail` — a terv és a tényleges futás így nem térhet el csendben. A blokk sémáját a `framework-development.md` írja le, és ennek a listának a 6.1-es szakasza is ilyen blokkot kap a `P1`-ben.
- **`L22-D17` — engedélyek a fejetlen futásban** (`Q14`): a T2 és a T3 minden platformon a legengedékenyebb fejetlen módban fut (a 2.1 táblája szerint: `claude`/`agy` `--dangerously-skip-permissions`, `codex exec --dangerously-bypass-approvals-and-sandbox`, `cursor-agent --force --trust`, `copilot --allow-all`), mert az eset eldobható másolatban fut (`D14`), és a keret viselkedését méri, nem a platform jóváhagyó felületét. A mód platformonként egy helyen él a futtatóban. **Az EX1 ág** (a blokkolt subagent nem talál ki eredményt, a hívó maga futtatja a scriptet, vagy a fázis megáll) **külön T3-esetet kap korlátozott engedéllyel**, platformonként, ahol a korlátozás kifejezhető.
- **`L22-D18` — a CI-út lefedése** (`Q15`; a fejléc ígérete, hogy a `list21` `antigravity` CI-ága is védett):
  - **T1:** minden `centralized` telepítésen lefut a `.ci/ci-run-skill.sh --selftest` (tokenköltség nélkül: parancs-összeállítás, végrehajtható fájl, kapu-scriptek); a `ci-status.sh` is T1-esetet kap;
  - **T2:** CI-ágensenként egy valódi, rövid skill-hívás a `ci-run-skill.sh`-n keresztül, a négy nyelvpáron; a `command` ág egy rögzített, tesztre szánt parancs-sablonnal;
  - **T3:** a `ci-run-review-merge.sh` egy esete `gh`-csonkkal és helyi csupasz távolival;
  - így a CLI-kapcsolók elavulása a keret fejlesztésekor derül ki, nem egy ügyfél PR-jén.
- **`L22-D19` — a `copilot` skilljei `.github/skills/<név>/SKILL.md`-be** (`Q16`; a 2.1 hibája és mért javítása): a telepítő a `copilot` platformra a skilleket nem `.github/instructions/*.instructions.md`-ként, hanem `.github/skills/<név>/SKILL.md`-ként írja, így a CLI igény szerint tölti be őket. A régi `.instructions.md`-ket a telepítő `--force`-szal eltávolítja (csak a keret saját, `as-` előtagú fájljait), és erről üzen. A dokumentációban minden említés átíródik (a lista a 6.2-ben), köztük a meghívás módja is: a `docs/en/installation.md` 120. sora ma `@as-init-project`-et ír, a `SKILL.md`-skillt a CLI `/as-init-project`-tel hívja (mérve, 2.1). A végrehajtás első lépése a VS Code-beli Copilot Chat mérése ezzel a formával; ha ott nem töltődik be, a különbség a doksiba kerül, és a Felhasználó dönt. A T2-ben a `copilot` statikus kontextusa külön ellenőrzés: a `Static context`/`exceed the model's usable context budget` üzenet `fail`.
- **`L22-D20` — a telepített scriptek üzenetei a projekt nyelvén** (`Q16`; az `L18-D50` hibája, a 2.1 mérése szerint ~636 sor 31 fájlban): minden felhasználónak szóló kiírás (hiba, figyelmeztetés, összesítő, a CI-napló sorai) a nyelvi tábla `ui` részéből jön, mindkét nyelven; a `.sh` belépők (`prompts/ci/`) ugyanígy, a telepítéskor beírt nyelvi szeletből. **Kapu:** a T0 egy statikus ellenőrzése a telepített scriptekben kiíró hívásban álló, a nyelvi táblán kívüli ékezetes szöveget `fail`-nek veszi (a megjegyzés és a kód nem számít); a viselkedési oldalt a T3 angol projektpárja fogja. A karbantartói eszközök (`install-helper.py`, `lang-parity-check.py` stb.) nem települnek, rájuk a szabály nem vonatkozik. **A magyar képesség nem vész el:** a magyar szövegek változatlanul a tábla `hu` szeletébe kerülnek, az angol fordítás az `en` szeletbe; a két szelet kulcs-paritását a `lang-parity-check.py` (11.5) már ma őrzi. A `docs/{hu,en}/installation.md` „A kapu-scriptek is követik a projekt nyelvét” megjegyzése ma csak a mező- és fejlécnevekre igaz; a javítás után az üzenetekre is, és a szöveg ezt mondja ki (6.2). **Ellenőrzés:** a `P9` előtt és után ugyanazokat a script-hívásokat (hibaágakat is) lefuttatjuk egy `--project-lang hu` telepítésben, és a kimenetnek szó szerint egyeznie kell; csak az `en` telepítés kimenete változhat.

## 4. Elvetett alternatívák

- **Csak valódi LLM-futás minden kombinációra** (T3 mindenhol): drága és lassú, és a véletlenszerűsége miatt nem jelez megbízhatóan. A hibák többségét a T0–T2 olcsóbban és determinisztikusan megfogja.
- **Szöveg-összevetés a T3-ban** (a skill kimenete egy elvárt szöveggel): minden modellváltásnál hamis riasztást adna. A keret kapui pontosan erre valók.
- **A `demo/` mint fixture:** túl nagy, és a fejlesztése a tesztet is elmozdítaná.
- **`pytest`:** új függőség lenne; a `unittest` és a `bats` elég.
- **A kör tesztje kézi döntésre bízva** (pl. a teljes T3-mátrix csak kézzel, kiadás előtt): a Felhasználó elvetette (`Q2`) — ami kézen múlik, kimarad. A kézi futtatás *lehetősége* megmarad (`D2`), de a kör tesztje nem múlhat rajta.
- **A T3 szűkítése nyelvre vagy platformra** (a `claude` két nyelven, a többi platform egyen, ~130 futás): ágens-javaslat volt, a Felhasználó elvetette (`Q4`) — ami tesztelve van, mindenhol tesztelve van.
- **Helyi `pwsh`, vagy `skip`, ha nincs:** a Felhasználó elvetette (`Q1`) — a `podman` mindig beszerezhető, a konténer pedig gépenként azonos futást ad.
- **Rögzített mátrix-darabszám a listában** (`Q5`): minden új CI-ágens vagy platform elavulttá tenné.
- **A hitelesítés hiánya feltétel nélküli `skip`** (`Q6`): egy kör lezárulhatna úgy, hogy egy platformot nem tesztelt. A másik véglet (mindig `fail`, felmentés nélkül) sem kellett: a névre szóló felmentés látható és indokolt.
- **A T2–T3 csak a prompt nyelvén, vagy a CI-ágakon is** (`Q7`): az előbbi kihagyná a projekt-nyelvi blokkokat és a scriptek kimeneti nyelvét; az utóbbi a CI-ágon ugyanazt a skill-szöveget futtatná, a `.ci/` mappát a T0 fájlszinten lefedi.
- **Olcsó modell a T3-ban, vagy olcsó + bukásnál a valódi** (`Q8`): hamis piros, illetve a két futás nem ugyanazt mérné.
- **„Kétség esetén többet tesztelünk, az idő nem ok a szűkítésre”** (a `D8` korábbi elve): a Felhasználó felváltotta (`Q9`) a legkisebb bizonyító halmazzal és az órás korláttal. Ugyanitt elvetve: az egymás utáni futtatás és a szabadon állítható `--jobs` (a kör lezárása nem függhet egy beállítástól).
- **A futtató maga szűkít, ha a becslés szerint nem fér bele** (`Q10`): a kör lezárása nem múlhat egy, a futtató által csendben választott részhalmazon; helyette az esetek tervezése a követelmény, és a túllépés `fail`.
- **A kiinduló állapotok generálása az előző fázisok futtatásával** (`Q11`): mindig friss lenne, de a skillek nem futnának önállóan, és az órás korlát ellen dolgozna.
- **A tesztterv külön fájlban, vagy csak kapcsolókkal** (`Q13`): az előbbi körönként egy harmadik fájl, az utóbbinál a terv és a futás csendben eltérhet.
- **A keret ajánlott engedélylistája a tesztben, vagy a T3 a `ci-run-skill.sh`-n át** (`Q14`): az előbbi minden platformra mért, elegendő listát kívánna, és hiányos lista mellett hamis piros jön; az utóbbi a `codex`-et kihagyná (nem CI-ágens).
- **A CI-út csak `--selftest`-tel, vagy csak fájlszinten** (`Q15`): egyik sem fogja meg a fejetlen hívás kapcsolóinak elavulását.
- **A két hiba külön körben, a `list22` felmentéssel zár; vagy javító kör előbb, a `list22` utána** (`Q16`): a Felhasználó a javítást ebben a körben választotta, így a kör valódi, felmentés nélküli zöld `full`-lal zár.

## 5. Kérdések

**`Q1` — Mi legyen az `install.ps1` tesztjével, ha nincs `pwsh`?** — LEZÁRVA (2026-10-06)
*Háttér:* a gépen nincs PowerShell; Fedorán telepíthető, vagy konténerből futtatható.
*Döntés (a Felhasználó):* *„a pwerShel-t mindig podman-el el kell indítani! ez mindig beszerezhető.”* → `L22-D6`: mindig konténerből, `skip` nincs.

**`Q2` — Melyik szint kötelező egy improve-kör végén?** — LEZÁRVA (2026-10-06)
*Háttér:* a T0–T1 olcsó, a T2 platformonként hitelesítést és skillenként egy hívást kér, a T3 teljes mátrixa drága. A javaslat egy kötelező alapszint volt, a teljes mátrix kézi indítással.
*Döntés (a Felhasználó):* *„A teszteket sosem kézzel futtatjuk, hanem a módosítás nagyságától kell megállapítsa az improvement kör.”* → `L22-D2` (a kör tesztje `--auto`-val, a módosításból; a kézi futtatás lehetőségét a `Q4` adta hozzá, de a kör lezárása nem múlhat rajta), `L22-D9` (a hatókör-szabály).

**`Q3` — Mi legyen a deprecated `antigravity-legacy` sorral a T2–T3-ban?** — LEZÁRVA (2026-10-06)
*Háttér:* a `D5` szerint felmentő lista nincs: minden platformnak minden skillre és subagentre kell betöltési és viselkedési eset. Az `antigravity-legacy` viszont a gépen lévő `agy` 1.3.0-val mérten nem töltődik be — ezért deprecated. A T2–T3 rajta mindig piros lenne, és minden kör lezárását blokkolná.
*Javaslat:* a legacy sor T0 + T1 tesztet kap (a telepítés és a figyelmeztetés helyes-e), a T2–T3-ból **a futtatóba írt, indokolt kivétellel** marad ki; a kivétel a `summary.md`-ben minden futásnál látszik, és a sor megszűnésekor törlődik. Ez az egyetlen kivétel; a `D5` többi része változatlan.
*Döntés (a Felhasználó):* a javaslat elfogadva (*„Q3 ok”*).

**`Q4` — A T3 a két prompt-nyelven és minden platformon fusson-e?** — LEZÁRVA (2026-10-06)
*Háttér:* a T3 a drága réteg: egy `06-implement` vagy `07-validate` futás valódi modellel percekig tart és subagenteket indít. A `D9` teljes mátrixa: 22 skill × 5 betölthető platform × 2 prompt-nyelv = 220 viselkedési futás — órák, és jelentős költség. A két prompt-nyelv szövege párhuzamos (`lang-parity-check.py` őrzi), a platformok közti különbséget pedig a T2 nagyrészt lefedi.
*Javaslat:* a T3 a **referencia-platformon (claude) mindkét prompt-nyelven** fut; a többi platformon **egy prompt-nyelven** (a módosított fájl nyelvén, ha csak egy nyelv változott; különben angolul), és teljes mátrixnál is így. A T2 marad minden platformon, mindkét nyelven (olcsó). Ez a teljes mátrixot ~130 futásra viszi le.
*Döntés (a Felhasználó):* a javaslat elvetve. *„fontos hogy amit tesztelünk azt minden nyelven és minden platformon. Mindig meg kell határozni a hogy mit érdemes tesztelni. Ettől függetlenül lehet egy run-test.py aminek lenne paramétere: type: smoke, regressenion, full […] És ezt ember tudja futtatni, erről is írni kell a dokumentácibban. Viszont minden improvement körbe meg kell határozni hogy milyen tesztek fussanak. Sokkal nagyobb a veszteség, ha fejlesztés közben egy projekten jön elő a hiba, mint sem a keretrendszer fejleszétse közbne sokáig tesztelni. Ezt a meta-improve-prompts.md-ban is rögzíteni kell.”* → `L22-D11` (minden nyelv és platform, a három típus), `L22-D12` (a kör teszt-terve), `L22-D2` (kézi futtatás is), `L22-D8` (az elv a meta-promptban).

**`Q5` — Honnan vegye a tesztkészlet a mátrix méretét?** — LEZÁRVA (2026-10-06)
*Háttér:* a „120 telepítés” a mai négy CI-ágensre igaz; a `list21` az `antigravity`-vel 144-re emeli, és minden új ág újra elavulttá tenné a számot.
*Döntés (a Felhasználó):* a futtató számolja a telepítő listáiból (a javaslat). → `L22-D13`.

**`Q6` — Mi legyen a CLI-hitelesítés hiányával?** — LEZÁRVA (2026-10-06)
*Háttér:* a `skip` nem piros, így egy kör egy teszteletlen platformmal is lezárulhatott volna; a `pwsh`-nál (`Q1`) nincs `skip`.
*Döntés (a Felhasználó):* `skip` csak a kör „Tesztelés” szakaszának névre szóló, indokolt felmentésével; anélkül a lezárásnál pirosnak számít (a javaslat). → `L22-D4`, `L22-D12`.

**`Q7` — Mire terjedjen ki a T2 és a T3 nyelvileg?** — LEZÁRVA (2026-10-06)
*Háttér:* a `Q4` „minden nyelve” csak a prompt nyelvét írta le; a projekt nyelve 36 fájlt változtat, és a scriptek kimeneti nyelvét is adja (a `list18` itt talált hibát). A CI-ágak csak a `.ci/` mappát teszik hozzá.
*Döntés (a Felhasználó):* prompt-nyelv × projekt-nyelv, mind a négy párosítás, izolált módban (a javaslat); a T3 teljes mátrixa 440 futás. → `L22-D11`.

**`Q8` — Melyik modellel fusson a T3?** — LEZÁRVA (2026-10-06)
*Háttér:* olcsó modellel egy `06` vagy `07` a modell gyengesége miatt is bukhat — hamis piros; a valódi beosztás drágább.
*Döntés (a Felhasználó):* a telepített `models.json` szerint (a javaslat). → `L22-D1`.

**`Q9` — Hogyan ütemezzen a futtató, és mi az elv?** — LEZÁRVA (2026-10-06)
*Háttér:* a `full` több száz modellhívás; a lista nem írt párhuzamosságot és időkorlátot. A javaslat: platformonként egy sor, köztük párhuzamosan, esetenkénti időkorláttal.
*Döntés (a Felhasználó):* *„de sose tarthat tovább a teszt még extrém esetben sem 1 óránál. És maximálisan párhuzamosítani kell, és törekedni kell a leg minimálisabb regresszióra, vagyis a legkisebb teszt halmaz kiválasztására, amivel igazolható, hogy nem romlott el semmi, mehet a keretrendszer az ügyfelek felé”*. A `D8` korábbi elvével („kétség esetén többet”) ütközött; a tisztázó kérdésre a Felhasználó döntése: **az új elv felváltja a régit, a `Q4` marad** — a kiválasztott esetek minden nyelven és platformon futnak, a szűkítés azon múlik, mely esetek futnak és mennyire rövidek. → `L22-D8`, `L22-D14`.

**`Q10` — Mi legyen, ha egy futás nem fér bele az 1 órába?** — LEZÁRVA (2026-10-06)
*Háttér:* a korlát a `full`-ra is vonatkozik, amely a mai leírással (440 T3-futás) nem fér bele.
*Döntés (a Felhasználó):* tervezési követelmény az esetekre (a legkisebb bizonyító szelet, minimális kiinduló állapot), és kemény leállítás 60 percnél: `fail`, a le nem futott esetek listájával (a javaslat). → `L22-D14`.

**`Q11` — Ki gondoskodjon a kiinduló állapotok frissességéről?** — LEZÁRVA (2026-10-06)
*Háttér:* egy fájlszerkezet-változás elavulttá teszi a pillanatképet; a T3 ilyenkor hamisan bukik vagy hamisan zöld. A `D5` csak a meglétet nézi.
*Döntés (a Felhasználó):* a kör feladata, és a T0 a keret kapuival ellenőrzi (a javaslat). → `L22-D15`.

**`Q12` — Jóváhagyhatók-e az ágens-javaslatként maradt döntések (`D1`, `D4`, `D5`, `D10`)?** — LEZÁRVA (2026-10-06)
*Döntés (a Felhasználó):* *„rádbízom, ahogy jónak látod”*. Mind a négyet elfogadtam; a `D1` a `Q8`, `Q10`, `Q11`, a `D4` a `Q6` döntésével bővült.

**`Q13` — Hogyan kapja meg a futtató a kör teszttervét?** — LEZÁRVA (2026-10-06)
*Háttér:* a `D12` szerint a futtató beolvassa a „Tesztelés” szakaszt (bővítés, `skip`-felmentés), de sem a lista megtalálása, sem a szakasz alakja nem volt leírva; szabad szövegből nem olvasható ki megbízhatóan, mi fusson.
*Döntés (a Felhasználó):* gépi blokk a szakaszban, `--plan` kapcsoló, alapból a branch nevéből (a javaslat). → `L22-D16`.

**`Q14` — Milyen engedély-módban fusson a T2 és a T3?** — LEZÁRVA (2026-10-06)
*Háttér:* fejetlen futásban senki nem hagy jóvá; az EX1 szerint a subagentek parancsai ilyenkor elhasalnak, a T3 nagy része nem a keret hibája miatt bukna.
*Döntés (a Felhasználó):* teljes engedély az eldobható másolatban, az EX1 ág külön esettel (a javaslat). → `L22-D17`.

**`Q15` — Mennyire fedje le a készlet a CI-utat?** — LEZÁRVA (2026-10-06)
*Háttér:* a fejléc a `list21` `antigravity` CI-ágának lefedését ígérte, de a CI-ágakat csak a T0 nézte, fájlszinten; a CI-scripteket semmi nem futtatta.
*Döntés (a Felhasználó):* `--selftest` minden `centralized` telepítésen, egy valódi hívás CI-ágensenként, és a `ci-run-review-merge.sh` T3-esete (a javaslat). → `L22-D18`.

**`Q16` — Hol javítsuk a mérésben talált két hibát?** — LEZÁRVA (2026-10-06)
*Háttér:* a 2.1 mérése két valódi hibát talált: a `copilot` CLI egy telepített projektben nem válaszol (a Felhasználó a saját projektjében igazolta), és angol projektben a scriptek üzenetei magyarok. A `list22` csak felmentés nélküli zöld `full`-lal zárható, a tesztkészlet pedig mindkettőt pirosnak jelzi. A lehetőségek: külön javító kör és a `list22` felmentéssel zár; javítás a `list22`-ben; javító kör előbb, a `list22` utána.
*Javaslat:* külön kör (`list23`), a `list22` névre szóló felmentéssel.
*Döntés (a Felhasználó):* **a `list22`-ben javítjuk.** → `L22-D19`, `L22-D20`, `P9`. A magyar üzenetek mérete a döntés után mérve (2.1): ~636 sor 31 fájlban, a kérdésben becsült „23 script” helyett.

## 6. Végrehajtás

Csomagok (a `-tasks.md` tételesen). **A végrehajtás sorrendje:** `P1` → `P9` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8` (a `P9` azért korai, mert a referencia-kimenetet már a javított telepítésből kell felvenni).

- `P1` — váz: `tests/run-framework-test.py` a három típussal és az `--auto` hatókör-szabállyal (`D2`, `D9`, `D11`, `D12`), a tesztterv blokkja és a `--plan` (`D16`), az engedély-módok platformonként (`D17`), a mátrix a telepítő listáiból (`D13`), az ütemező, az időkorlátok és a 60 perces leállítás (`D14`), az eredmény-formátum és a `skip`-felmentés (`D4`), a `.gitignore`;
- `P2` — T0 + a teljesség ellenőrzése (`D5`) + a kiinduló állapotok kapu-ellenőrzése (`D15`) + a referencia-kimenet felvétele;
- `P3` — T1 (`bats`) és T1′ (Pester, `podman`-konténerben, `D6`), a CI-scriptek T1-esetei (`D18`);
- `P4` — a fixture és a kiinduló állapotok (`D3`);
- `P5` — T2, platformonként, és a CI-ágensenkénti valódi hívás (`D18`);
- `P6` — T3, skillenként; az EX1-esetek (`D17`) és a `ci-run-review-merge.sh` esete (`D18`);
- `P7` — `framework-development.md` (`D7`), meta-prompt (`D8`);
- `P9` — a két hiba javítása (`D19`, `D20`): a `copilot` skill-formátuma, a telepítő és a doksi; a scriptek üzenetei a nyelvi táblából, a T0 statikus kapuja. A `P2` (T0) és a `P5` (T2) **előtt** kell elkészülnie annyira, hogy a referencia-kimenetet már a javított telepítésből vegyük fel; sorrendben a `P1` után;
- `P8` — próba: egy szándékosan elrontott skill, subagent-frontmatter és telepítő-ág — mindegyiket meg kell fognia a megfelelő rétegnek; utána a teljes készlet zöld futása **1 órán belül**; a mért futásidőből a párhuzamosság felső határa és az esetenkénti időkorlát (`D14`), valamint a `D9` küszöbértéke.

### 6.1 Tesztelés (`D12`)

A kör maga a tesztkészlet, ezért a végén **`full`** fut: T0–T3 minden skillre, minden platformon, a négy nyelvpáron (a legacy sor T2–T3 nélkül, `Q3`), **1 órán belül** (`D14`). Ez veszi fel a referencia-kimenetet is, és a `P8` szándékos hibáit mindegyik rétegnek meg kell fognia. Ha a `full` nem fér bele az órába, a kör nem zárható le: az eseteket kell rövidíteni, nem a korlátot emelni. `skip`-felmentés nincs: minden CLI-nek hitelesítve kell lennie. A terv a `P1` után `framework-test` blokkot kap (`D16`): `type: full`, felmentés nélkül.

### 6.2 Dokumentum-frissítési pontok

Minden fájl, amelyet a kör a kódon és a teszteken kívül ír (mérve, 2026-10-06, `grep`-pel; a sorszámok a mérés pillanatára igazak). A `docs/` oldalai mindig párban (`hu` + `en`) változnak, és a végén a `docs-tree-check.py`, a `product-text-check.py` és a `lang-parity-check.py` zöld.

| fájl | mi változik | döntés | csomag |
|---|---|---|---|
| `improvements/framework-development.md` | a teljes fejlesztői leírás | `D7`, `D13`–`D18` | `P7` |
| `improvements/meta-improve-prompts.md` | „Feladatod”: az elv, a „Tesztelés” szakasz `framework-test` blokkal, a kör végi futás, a tizenharmadik ellenőrző pont; a 179. sor; a lezáráskor „A promptok aktuális állapota” bekezdés | `D8`, `D10`, `D16` | `P7` |
| `ale-spec-directory-structure.md` | 127. sor (`acceptance-check.sh` a karbantartói eszközök kivétel-listáján); 215. sor (a `copilot` skill-helye); 134. és 221. sor (`lang_keys.py`, `lang-keys.json`: az üzenetek is innen jönnek) | `D10`, `D19`, `D20` | `P2`, `P9` |
| `docs/{hu,en}/platform-integration.md` | 13. sor, a platform-tábla `copilot` sora | `D19` | `P9` |
| `docs/{hu,en}/installation.md` | a `copilot` telepítési leírása (hu 82., en 81. sor), a meghívás módja (`@as-…` → `/as-…`, hu 121., en 120. sor), a „kapu-scriptek is követik a projekt nyelvét” megjegyzés (hu 114., en 113. sor) | `D19`, `D20` | `P9` |
| `docs/{hu,en}/model-selection.md` | 36. sor: a `copilot` `.instructions.md`-je nem ismer `model` mezőt — a `SKILL.md`-re igaz állítás kell (a végrehajtáskor mérendő) | `D19` | `P9` |
| `install.sh`, `install.ps1`, `prompts/scripts/install-helper.py` | a `copilot` ág célmappája és üzenetei (`install.sh` 723–754., `install.ps1` 788–824. sor), a régi `as-*.instructions.md` eltávolítása; a kizáró lista (`acceptance-check.sh`) | `D10`, `D19` | `P2`, `P9` |
| `prompts/lang/status-keys.json` | az új `ui` kulcsok mindkét nyelven | `D20` | `P9` |
| `.gitignore` | `tests/results/` | `D4` | `P1` |

Nem változik: `README.md`, `README-HU.md` (a `copilot` skill-helyét nem írják), `docs/{hu,en}/conventions.md` (a `copilot` → `.github/` sor marad igaz), `docs/{hu,en}/skills-and-agents.md` (nem nevez meg fájlhelyet). A lezárt improve-listák (`list3`, `list4`, `list15`, `list17`) régi említései múltat rögzítenek, nem íródnak át.

## 7. Napló

- **2026-10-06** — sorrend-módosítás: a `list21` fut előbb (a Felhasználó döntése, a `list21` specifikálása közben); a tesztkészlet a feloldott `antigravity` CI-ágat is lefedi.
- **2026-10-06** — a lista felvéve a Felhasználó kérésére (*„Minden ágens minden skill-jére írjunk futtatható teszt eseteket és az install.sh minden ágára is…”*). A Felhasználó döntései: önálló kör (`list22`), csak helyben fut, saját minimális fixture, a gyökérben egy `Framework-development.md` a keret dokumentációjától függetlenül (a tesztek leírása és az improve-listás fejlesztési folyamat), a meta-promptban kötelező tesztfuttatás minden kör végén. A rétegek és a részletek ágens-javaslatok. Nyitott: `Q1`, `Q2`. Fájlt a 22-es listán kívül csak a `list21` fejlécében írtam (az előfeltétel-hivatkozás).
- **2026-10-06** — `Q1` és `Q2` lezárva a Felhasználó döntésével: a `pwsh` mindig `podman`-konténerből fut, `skip` nélkül (`L22-D6`); a teszteket sosem kézzel futtatjuk, a hatókört a kör a módosítás nagyságából számolja ki (`L22-D2`, új `L22-D9`). Nyitott kérdés nincs; a teljes mátrix küszöbértéke a végrehajtáskor véglegesítendő.
- **2026-10-06** — mérés (a `list20` munkafáján, scratchpadben): a 120 telepítés 14 s alatt hibátlan, az egyedi tartalom 758 fájl / 37 MB → a referencia hash-jegyzék, a tartalmi diff a `<base>` újratelepítéséből (`D4`); a `claude` `stream-json` `init` eseménye gépileg felsorolja a betöltött skilleket és ágenseket, az `agy agents` a projektben üres; a felsorolás nem bizonyít indíthatóságot → T2 = felsorolás + subagent-indítás (`D1`); a T3 akadályai (kérdező és GitHub-függő skillek) válaszlappal, `gh`-csonkkal és helyi csupasz távolival (`D1`); az `acceptance-check.sh` elavult → `D10`. Új nyitott kérdések: `Q3` (a legacy sor T2–T3-kivétele), `Q4` (a T3 nyelvi és platform-szélessége).
- **2026-10-06** — `Q3` lezárva (a legacy sor csak T0 + T1, egyetlen indokolt kivétellel). `Q4` lezárva, a javaslat elvetve: ami tesztelve van, minden nyelven és platformon (`L22-D11`); a futtató `tests/run-framework-test.py` lett (`--type smoke|regression|full`), ember is futtathatja, a doksi leírja (`D2`, `D7`); minden kör a specifikációban meghatározza a tesztjeit, a futtató `--auto` hatóköre a minimum (`L22-D12`); a meta-prompt rögzíti az elvet: a projektben előjövő hiba drágább, mint a keret hosszú tesztelése (`D8`). Nyitott kérdés nincs.
- **2026-10-06** — a futtató neve `tests/run-framework-test.py` (a Felhasználó döntése), hogy ne keveredjen a termék `run-tests.py`-jával.
- **2026-10-06** — újraolvasás a `list21` futása közben; hat rejtett nyitott pont kérdésként (`Q5`–`Q12`), mind lezárva. A mátrix a telepítő listáiból (`D13`; a `list21` után 144); `skip` csak névre szóló felmentéssel (`D4`); a T2–T3 a prompt × projekt nyelv négy párosításán, izoláltan (`D11`; a `full` 440 T3-futás); a T3 a `models.json` modelljeivel (`D1`); **egy futás legfeljebb 1 óra, maximális párhuzamossággal, a legkisebb bizonyító halmazzal** — ez felváltja a `D8` korábbi „kétség esetén többet” elvét, a `Q4` marad (`D8`, `D14`); a kiinduló állapotok frissessége a kör dolga, a T0 ellenőrzi (`D15`); a `D1`, `D4`, `D5`, `D10` jóváhagyva. Fájlt a 22-es listán és a `-tasks.md`-n kívül nem írtam.
- **2026-10-06** — konzisztencia-ellenőrzés. Szöveges javítások: a fejléc táblájának sorrendje és a branch (a specifikáció az `improve-list21` munkafáján készült); a kapcsolók száma; a T2 subagentjei a telepített modelljükkel indulnak; a szűkítő kapcsolók a két nyelvre; az eredménymappa a típus nevét viseli; a `D5` a subagentekre csak T2-t ír elő, a platformokra és CI-ágensekre is kiterjed; a `D7` és a `D8` a `D4`/`D13`–`D15` tartalmával; a `D9` T2-je a négy nyelvpáron; a `D10` hivatkozásai mérve; a `D14` esetenkénti elszigeteléssel. Új döntések: a tesztterv gépi blokkban (`D16`, `Q13`), engedélyek (`D17`, `Q14`), a CI-út (`D18`, `Q15`).
- **2026-10-06** — második mérés (2.1, scratchpad). Mérve: a platformonkénti legengedékenyebb fejetlen mód (`D17` konkrét kapcsolókkal); a `claude` `init`-felsorolása (3,7 s), az `agy` modell-kérdéses felsorolása (15,6 s, mind a 34 név); a subagent-indítás a `claude`-on, az `agy`-n és a `cursor`-on ✓; a `claude` 16 párhuzamos hívást kéréskorlát nélkül bír (a `D14` kezdőértéke 16, egy T3-eset ≤ ~8 perc); a hivatalos PowerShell-image-ben nincs Pester és `python3` → saját image (`D6`); az `install.ps1` `-Platform`-stílusú paraméterekkel fut, és egy kombinációban bájtra azonos fát ad; a CI `--selftest` mind a négy ágensre zöld. **Két valódi hiba:** a `copilot` statikus kontextusa a modell ablakának 230%-a (a 22 skill `applyTo` nélküli `.instructions.md`-ként, 1,5 MB), és angol projektben a `cycle-status` kimenete magyar (`L18-D50`). **Nem mérve:** a `codex` (`UnknownIssuer` a céges tanúsítvány miatt; a CA-csomagos próbát a munkamenet engedélye nem engedte). Kézi parancs a Felhasználónak, egy telepített `codex` projektben: `SSL_CERT_FILE=/etc/pki/tls/certs/ca-bundle.crt codex exec --dangerously-bypass-approvals-and-sandbox "invoke the implement-fixer subagent, reply PONG" </dev/null`. A `D9` küszöbe továbbra is a `P8`-ra vár (tesztkészlet nélkül nem mérhető).
- **2026-10-06** — `Q16` lezárva: a két hibát a `list22` javítja (`D19`, `D20`, `P9`). Mérve (2.1): a `copilot` a `.github/skills/<név>/SKILL.md` formával 29,8 ezer tokennel indul, és a skillt igény szerint tölti be; a telepített scriptekben ~636 magyar üzenetsor van 31 fájlban. A `copilot` hibáját a Felhasználó a saját telepített projektjében is igazolta.
- **2026-10-06** — konzisztencia- és dokumentum-ellenőrzés: a hatókör (0.1) a két javítással; a `D7` a szöveges kapuk hatókörével; a `D8` a nyolcadik ellenőrző ponttal, a 167. sorral és a lezáró bekezdéssel; a `D9` a `tests/` és a csak-dokumentációs változással; a `D19`/`D20` a dokumentációs pontokkal; a `Q16` elvetett alternatívái; a kérdések sorszám szerint; a végrehajtás sorrendje (`P1` → `P9` → `P2` …); új 6.2: minden érintett dokumentum, döntéssel és csomaggal (mérve).
