# `list22` — A keretrendszer saját tesztkészlete: minden platform, minden skill és subagent, a telepítő minden ága

> **Állapot:** `Specifikáció alatt` (2026-10-10) — újramérve a mai `main`-en, új sablonon; nyitott kérdés: `Q17`
> **Branch:** `improve-list22`
>
> **A cél** (a Felhasználó, 2026-10-06): *„Minden ágens minden skill-jére írjunk futtatható teszt eseteket és az install.sh minden ágára is, hogy többet ne fordulhasson elő, hogy egy változtatás elront mindent.”* A specifikáció 2026-10-06-án készült az `improve-list21` munkafáján (`01f0a4b`), saját ág nélkül; 2026-10-10-én a Felhasználó kérésére folytatódik (*„a list22-ön fogunk tovább dolgozni”*): saját ág (`improve-list22`) a `main` `0a66800`-ról, a lista az új sablonra igazítva, és a mért állapot újramérve, mert közben a `list20.1`–`list20.5`, a `list21` és a `list21.1` beolvadt.
>
> | téma | állapot | döntések | kérdés |
> |---|---|---|---|
> | 1. a rétegek (telepítési mátrix, telepítő-ágak, betöltési próba, viselkedési próba); ami tesztelve van, minden nyelven és minden platformon; a T3 a `models.json` modelljeivel | a Felhasználó döntése | `L22-D1`, `L22-D11` | `Q3`, `Q4`, `Q7`, `Q8`, `Q12` lezárva |
> | 2. csak helyben, egy belépési ponttal (`tests/run-framework-test.py --type smoke\|regression\|full`), ember is futtathatja; a kör maga határozza meg, mi fusson, a futtató számolta hatókör a minimum | a Felhasználó döntése | `L22-D2`, `L22-D9`, `L22-D12` | `Q2`, `Q4` lezárva |
> | 3. saját, minimális fixture-projekt; a kiinduló állapotok frissessége a kör dolga | a Felhasználó döntése | `L22-D3`, `L22-D15` | `Q11` lezárva; `Q17` nyitva |
> | 4. az eredmények helye és formátuma; a referencia hash-jegyzékként; `skip` csak névre szóló felmentéssel | a Felhasználó döntése | `L22-D4` | `Q6`, `Q12` lezárva |
> | 5. a teljesség gépi ellenőrzése | jóváhagyva | `L22-D5` | `Q12` lezárva |
> | 6. az `install.ps1` tesztje `podman`-konténerből | a Felhasználó döntése | `L22-D6` | `Q1` lezárva |
> | 7. a `framework-development.md` teszt-részei | a Felhasználó döntése | `L22-D7` | — |
> | 8. a meta-prompt: minden kör meghatározza és lefuttatja a tesztjeit, a legkisebb bizonyító halmazzal | a Felhasználó döntése | `L22-D8` | `Q4`, `Q9` lezárva |
> | 9. az `acceptance-check.sh` kivezetése | jóváhagyva | `L22-D10` | `Q12` lezárva |
> | 10. a mátrix a telepítő listáiból | a Felhasználó döntése | `L22-D13` | `Q5` lezárva |
> | 11. egy futás legfeljebb 1 óra, maximális párhuzamossággal | a Felhasználó döntése | `L22-D14` | `Q9`, `Q10` lezárva |
> | 12. a kör tesztterve gépi blokkban | a Felhasználó döntése | `L22-D16` | `Q13` lezárva |
> | 13. engedélyek: teljes engedély az eldobható másolatban | a Felhasználó döntése | `L22-D17` | `Q14` lezárva |
> | 14. a CI-út: `--selftest` és egy valódi hívás CI-ágensenként | a Felhasználó döntése | `L22-D18` | `Q15` lezárva |
> | 15. a `copilot` skilljei `.github/skills/`-be | **a `list20.2` végrehajtotta** — ebből a körből kikerül | `L22-D19` | `Q16` lezárva |
> | 16. a telepített scriptek üzenetei a projekt nyelvén | a Felhasználó döntése, újramérve | `L22-D20` | `Q16` lezárva |
> | 17. a fejlesztői skillek és a lista sablonja ismerik a „Tesztelés” szakaszt és a kör végi futást | új (2026-10-10), a `list21.1` következménye | `L22-D21` | — |
> | 18. a `.alespec-*` mappák README-jének gépi őre (a `list20.5` ígérete) | új (2026-10-10) | `L22-D22` | — |

## 1. A kör hatóköre

**Benne van.** A keretrendszer **saját** tesztkészlete, amely a `prompts/` és a telepítők változásait védi: minden platform (`claude`, `codex`, `antigravity`, `antigravity-legacy`, `cursor`, `copilot`) minden skillje és subagentje, valamint az `install.sh` és az `install.ps1` minden ága. Egy belépési ponttal, helyben fut, egy saját minimális fixture-projekten. A fejlesztési folyamat leírása (`improvements/framework-development.md`) a tesztek részeivel bővül, a meta-prompt és a fejlesztői skillek (`improvements/improvement-prompts/`) pedig a kör végi tesztfuttatással. **A kör a specifikáció mérésében talált egyik termékhibát is javítja** (`P9`, `Q16`): a telepített scriptek üzeneteinek nyelvét (`D20`) — ez a termék szövegét és a felhasználói dokumentációt is érinti (9. szakasz).

**Nincs benne:**

- a telepített projektek tesztjei (azok a keret *terméke*: `run-tests.py`, `/as-run-tests`);
- GitHub Actions vagy más távoli futtatás (`L22-D2`);
- a `prompts/scripts/` kapu-scriptjeinek egységtesztje (külön kör lehet; itt a scriptek csak orákulumként szerepelnek a viselkedési próbában);
- a `copilot` skill-formátuma (`L22-D19`): a `list20.2` `P2`-je (`3ef05d2`) végrehajtotta, a T2 statikus-kontextus ellenőrzése viszont marad (`D1`);
- a fejlesztői skillek saját tesztje (`improvements/`): nem települnek, a `list21.1` élő próbája fedte le őket.

## 2. A mért állapot (2026-10-10, `main` `0a66800`)

### 2.1 Újramérés a mai `main`-en

A 2026-10-06-i mérés (2.2, 2.3) a `01f0a4b` munkafáján készült. Azóta öt kör olvadt be; ami a lista döntéseit érinti:

- **A számosság:** 24 skill (`ls prompts/skills-hu | wc -l`; új: `report-alespec-issue`, `validate-quick-flow`), 12 subagent, 6 platform, 5 CI-ágens (`prompts/scripts/install-helper.py:205`: `claude-code, cursor, copilot, antigravity, command`). A mátrix: 6 × 2 × 2 × (izolált + 5) = **144** telepítés — a `D13` képlete adja, a futtató számolja.
- **Az `install.sh`** 1211 sor, **11 kapcsoló** (`--platform`, `--prompt-lang`, `--project-lang`, `--path`, `--force`, `--sdd-mode`, `--ci-agent`, `--ci-agent-command`, `--ci-agent-permissions`, `--docs-base-url`, `--docs-url-template`) és a `-h`; `exit 2` 23 helyen. Az `install.ps1` 1264 sor, a paraméterei a kapcsolók párjai (`-CiAgentPermissions`, `-DocsBaseUrl`, `-DocsUrlTemplate` új). A 2.2 „8 kapcsoló” és „1208 sor” adata elavult.
- **A `copilot` hibája (2.3) javítva:** az `install-helper.py:1387–1408` a skilleket `.github/skills/<név>/SKILL.md`-be írja, a régi `as-*.instructions.md`-t eltávolítja, és a telepítés után ellenőrzi, nem tölt-e be a Copilot statikusan keretfájlt (`check_copilot_instructions`). A `docs/{hu,en}/platform-integration.md` 114–116. sora már az új alakot írja. → `D19` kikerül; a T2-ben a statikus-kontextus üzenet `fail`-je marad, mert a hibaosztály visszatérhet.
- **A magyar üzenetek mérete, ugyanazzal a módszerrel, mint 2026-10-06-án** (a kiíró hívás — `print`, `warn`, `echo`, `SystemExit` — sorában ékezetes szöveg, megjegyzés nélkül, a karbantartói eszközök nélkül): **638 sor 34 fájlban** (akkor 636 sor 31 fájlban). A legtöbb: `ci-run-review-merge.sh` 59 (akkor 114 — a `list20.5` óta `ui_text` segéddel olvas a nyelvi táblából, a `list21` `L21-D13` a `ci-run-skill.sh` új sorait is oda vitte), `ci-run-skill.sh` 50, `failure-counter.py` 46, `tc8-gate-check.py` 46, `analyze-gate-check.py` 43, `round-log.py` 40. A nyelvi tábla `ui` része nyelvenként **216 kulcs** (akkor 125). A `ui_text` minta tehát megvan a `.sh` belépőkben (`prompts/ci/`: `ci-status.sh` 5, `ci-run-review-merge.sh` 14, `ci-run-skill.sh` 24 hívás); a Python-scriptekben nincs.
- **Az `acceptance-check.sh`** még megvan (`prompts/scripts/acceptance-check.sh`); hivatkozik rá: `prompts/scripts/install-helper.py:242` (a karbantartói kizáró lista), `ale-spec-directory-structure.md:127`, `improvements/meta-improve-prompts.md:179`.
- **A `framework-development.md`** a `list20.2` óta létezik, a `list21.1` óta az `improvements/` mappában (110 sor, öt szakasz: a körök, a státusz, az állapot-tábla, verziók és kiadás, a fejlesztői skillek). Teszt-rész nincs benne. A `tests/` mappa nem létezik.
- **A meta-prompt** ellenőrzőlistája ma **tizenkét** pontú (`improvements/meta-improve-prompts.md:469`), a 12. pont a fejlesztői skillekről szól.
- **A fejlesztői skillek** (`list21.1`): a lista sablonja az `improvements/improvement-prompts/asdev-common.md` 6. szakaszában áll (kilenc szakasz, „Tesztelés” nélkül); a végrehajtó skill (`asdev-impl-improvement-from-spec`) a kör végén nem futtat keret-tesztet; a `can-merge` kapu (`improvements/scripts/improvement-gate.py:279`) csak a státuszt, a pipákat és a táblát nézi; az `improvement-validator` ellenőrzőlistája (`improvements/improvement-prompts/agents/improvement-validator.md:35–64`) kilenc pont, tesztterv nélkül.
- **A régi fejléc nem gépileg olvasható:** a lista eddig szabad szövegű `Állapot:` sorral állt, az állapot-tábla a történeti táblából (`improvements/improvement-history.json:33`) vette a státuszt, a `improvement-gate.py` pedig nem olvasta volna (`status_of`). Ez a változat az új fejléccel indul; a történeti sort a gépi fejléc felülírja.
- **Más körök a `list22`-re hagyott ígéretei:**
  - `list20.5` (`improve-list20.5.md:194`): *„a `list22` tesztkészlete minden telepítés után ellenőrzi, hogy a projekt gyökerében minden `.alespec-*` mappában van `README.md`”* → `D22`;
  - `list20.2` `L20.2-D6` (`improve-list20.2.md:90`, `Q6`): az `analyzer` keretrendszer-feltevéseit vizsgáló célzott fixture *„a `list22` tesztkészletének első darabja lehet (a `list22` ezt átveszi)”* → `Q17`;
  - `list20.1` (`improve-list20.1.md:380`): a próbák valódi bemenettel (a flowx Java projekt `plan.md`-jének öt git-verziója, a Node projekt tervei, az `alespec-demo`) — *„ha a `list22` elkészül, ezek a fixture-jei lesznek”* → `Q17`;
  - `list21` (`improve-list21.md:177`, `193`): a `ci-run-skill.sh` új `warn` sorait a `list22` fordítja le (`D20`), és a lista elavult tényei a saját specifikálásakor javítandók — ez a 2.1.
- **Eszközök a gépen** (2026-10-10): `claude` 2.1.296, `agy` 1.3.3, `codex` 0.147.0, `cursor-agent` 2026.10.01, `copilot` 1.0.95, `bats` 1.12.0, `podman` 5.8.4; **nincs** `pwsh` (konténerből fut, `D6`), `shellcheck`, `pytest`. A 2.3 engedély-módjait és felsorolási méréseit a `P5` az akkori verziókon mérte; a végrehajtás első T2-futása ellenőrzi őket.

### 2.2 Az első mérés (2026-10-06, a `list20` munkafáján)

*A számok a mérés pillanatára igazak; ahol azóta változtak, a 2.1 a mérvadó.*

- **Meglévő teszt-jellegű eszköz:** egyetlen egy, az `acceptance-check.sh`. Ez a kétnyelvűsítés egyszeri elfogadási sora: hash-listát készít a telepítési kimenetről (5 platform × skillek + subagentek), és azt veti össze egy alapfelvétellel. Általános regressziós készletként nem használható, de a mintája átvehető. Elavult: 5 platformot, „14 skillt” és „11 agentet” ír.
- **Az `install.sh` ágai** (`parse_args`, `main`): akkor 8 kapcsoló és a `-h`, legalább 12 hibaág `exit 2`-vel, interaktív menük (útvonal, platform, nyelvek, SDD-mód), a `history`-fájl, a régi Antigravity-kapcsoló kezelése (`check_legacy_antigravity_flag`), a `--force` felülírása.
- **A telepítési mátrix mérve** (a scratchpadben): akkor mind a 120 kombináció hibátlanul települt, **együtt 14 másodperc alatt**. Egy telepítés ~2,6 MB és 67–68 fájl; a 120 együtt 8348 fájl, 320 MB. **Az egyedi tartalom 758 fájl, 37 MB** — a teljes referencia-fa a repóba nem fér (`D4`). A legnagyobb fájlok: `analyze-gate-check.py` 202 KB, `as-03b` 166 KB, `as-07` 160 KB. A projekt-nyelv 36 fájlt változtat, a CI-ág csak a `.ci/` mappát teszi hozzá.
- **A betöltés mérése platformonként** (T2):
  - `claude`: egyetlen `claude -p … --output-format stream-json --verbose` hívás első (`init`) eseménye **gépileg felsorolja** a betöltött skilleket (`skills`) és subagenteket (`agents`). A lista nem a modell válasza, tehát determinisztikus.
  - `agy`: van `agy agents`, de a telepített projektben **üres kimenetet ad**, `rc=0`-val.
  - `codex`, `cursor-agent`, `copilot`: van fejetlen mód (`codex exec`, `-p`, `--output-format json`), felsoroló parancs nincs.
  - **A felsorolás nem bizonyítja az indíthatóságot:** a `list20` hibája (ismeretlen eszköznév) az ágens *indításakor* jön elő. Ezért a subagentekre minden platformon kell egy valódi indítás is.
- **Az `antigravity-legacy`** (`agent.json`) az `agy`-vel **nem töltődik be** — ezért deprecated. A T2–T3 rajta nem lehet zöld.
- **A T3 akadályai skillenként:** kérdező skillek (`as-brainstorm`, `as-00-init-project`, a jóváhagyásra váró fázisok, `as-quick-flow`), külső függésű skillek (`as-09a-create-pr` és `as-09b-merge`: GitHub és `gh`; `as-09-merge-deploy-test`: telepítési parancs; a `07`: Sonar mód). Fejetlen futásban egyik sem kaphat választ embertől.

### 2.3 A második mérés (2026-10-06, a `01f0a4b` munkafáján)

Telepítés: `--prompt-lang en --project-lang en`, platformonként egy üres git-repóba.

- **A legengedékenyebb fejetlen mód platformonként** (`D17`, a `--help` kimenetéből, a `claude`-on, az `agy`-n, a `cursor`-on és a `copilot`-on futással is igazolva):

  | platform | parancs | megjegyzés |
  |---|---|---|
  | `claude` 2.1.291 | `claude -p … --dangerously-skip-permissions` | `--max-budget-usd` költségkorlátnak |
  | `antigravity` (`agy` 1.3.0) | `agy -p … --dangerously-skip-permissions` | az `init` esemény `permission_mode: always-proceed`; `--print-timeout` időkorlátnak |
  | `codex` 0.147.0 | `codex exec --dangerously-bypass-approvals-and-sandbox … </dev/null` | stdin nélkül `Failed to read prompt from stdin` |
  | `cursor-agent` 2026.10.01 | `cursor-agent -p … --force --trust` | |
  | `copilot` 1.0.80 | `copilot -p … --allow-all` | |

- **T2, felsorolás:** a `claude` `stream-json` `init` eseménye minden `as-*` skillt és subagentet felsorol, a beépített ágensekkel (`Explore`, `Plan`, `general-purpose` …) együtt, ezért az összevetés: **a telepített halmaz része a felsoroltnak**; egy hívás `haiku`-val 3,7 s, 0,02 USD. Az `agy` `init` eseménye csak az eszközöket sorolja, az `agy agents` üres; **egy modell-kérdés viszont mind a 12 subagentet és mind a 22 skillt visszaadta** (15,6 s) — itt a hiány `fail`, a meglétet csak az indítás bizonyítja.
- **T2, subagent-indítás** (`implement-fixer`, egyszavas feladat): `claude` 15,2 s ✓ · `agy` 34,6 s ✓ · `cursor` 29,5 s ✓ · `copilot` ✗ (a statikus kontextus a modell ablakának 230%-a — a `list20.2` javította, 2.1) · `codex` nem mérhető.
- **A `codex` nem mérhető ebből a környezetből:** `invalid peer certificate: UnknownIssuer` (céges gyökértanúsítvány a rendszer trust-tárában, a `codex` nem azt olvassa). Kézi parancs a Felhasználónak, egy telepített `codex` projektben: `SSL_CERT_FILE=/etc/pki/tls/certs/ca-bundle.crt codex exec --dangerously-bypass-approvals-and-sandbox "invoke the implement-fixer subagent, reply PONG" </dev/null`.
- **A projekt nyelve:** angol projektben a `cycle-status` kimenete magyar (`L18-D50`) — a `D11` négy nyelvpárja ezért szükséges.
- **Párhuzamosság (`claude`, `haiku`, rövid hívás):** 1 hívás 2,9 s; 8 párhuzamos 5,6 s, 8/8 ✓; 16 párhuzamos 8,3 s, 16/16 ✓ — kéréskorlátba nem ütközött.
- **T3, alsó becslés:** a `/as-cycle-status` teljes fejetlen futása a telepített modellbeosztással 9,9 s, 0,18 USD.
- **Az órás korlát becslése:** akkor a `full` 440 T3-futása platformonként 88; 16 párhuzamos sorral 6 hullám, vagyis **egy T3-eset legfeljebb ~8 percig tarthat**. A 24 skill-lel 480 futás, platformonként 96 — 16 párhuzamos sorral ugyanúgy 6 hullám.
- **T1′, `pwsh` a konténerben:** a hivatalos `mcr.microsoft.com/powershell:lts-7.4-ubuntu-22.04` (329 MB) **nem tartalmaz sem Pestert, sem `python3`-at**. Saját image kell: a hivatalos image + `python3` + `git` + Pester 5.7.1 — az építés 33 s, egy telepítés a konténerben 0,5 s. **Az `install.ps1` PowerShell-paramétereket vár** (`-Platform` …), nem `--` kapcsolókat — a T1′ eset-azonosítói a T1-ével egyeznek, a kapcsolók nem.
- **Egyezésvizsgálat, egy kombinációra** (`claude`, en/en): az `install.ps1` a konténerben és az `install.sh` bájtra azonos fát hoz létre (68 fájl); az egyetlen eltérés két `__pycache__/*.pyc` volt, egy korábbi skillfutás maradéka — **a T0 és az egyezésvizsgálat csak friss telepítésen fusson, és a `__pycache__`-t hagyja figyelmen kívül.**
- **A CI `--selftest`** (`D18`): az akkori négy CI-ágensre `rc=0`, ~10 ms.

## 3. Döntések

Minden döntés jóváhagyva. A `D2`, `D3`, `D6`–`D9`, `D11`–`D20` lényegét a Felhasználó döntötte el (2026-10-06); a `D1`, `D4`, `D5`, `D10` ágens-javaslat volt, a Felhasználó a jóváhagyást rám bízta (`Q12`). A `D21` és a `D22` (2026-10-10) a mai mérés következménye: a `D21` a `D8`/`D12`/`D16` átvitele a `list21.1` óta létező fejlesztői skillekre, a `D22` a `list20.5` ígérete.

- **`L22-D1` — négy réteg, olcsótól a drágáig:**
  - **T0 – telepítési mátrix:** a teljes mátrix (a futtató számolja, `D13`) minden kombinációjának telepítése ideiglenes mappába. Mindig friss mappába telepít, és a `__pycache__`-t figyelmen kívül hagyja (2.3). Vizsgálja a fájlfát, a frontmattert a platform sémája szerint (az Antigravity eszközneveit a `ANTIGRAVITY_TOOL_MAP` mért regiszteréből), hogy minden hivatkozás feloldódik (a skillek által hívott scriptek és a közös blokkok a helyükön vannak), és hogy nem maradt kibontatlan helyőrző. Összeveti a kimenetet a rögzített referencia-kimenettel (`D4`), a fixture kiinduló állapotait a keret kapuival ellenőrzi (`D15`), és a `.alespec-*` mappák README-jét (`D22`). Másodpercek alatt lefut, tokenköltsége nincs.
  - **T1 – a telepítők ágai:** `bats` az `install.sh`-ra, Pester az `install.ps1`-re (`D6`). Minden kapcsolóra van egy jó és egy hibás eset, minden hibaágra az elvárt `exit 2` és üzenet. Az interaktív menük stdin-ről kapják a választ; külön eset a `--force`, a `history`-fájl, a `centralized` mód `.ci/` mappája, a `--ci-agent-permissions`, a `--docs-base-url` / `--docs-url-template` és a régi Antigravity-kapcsoló. Egyezésvizsgálat: ugyanazokkal a kapcsolókkal az `.sh` és a `.ps1` ugyanazt a fát hozza létre.
  - **T2 – betöltési próba:** minden platform valódi CLI-je fejetlen módban betölti-e a telepített skilleket és subagenteket hiba nélkül. A fő munkamenet olcsó modellel fut, a subagentek viszont a telepített frontmatterük szerinti modellel indulnak, mert egy hibás modell-azonosító (`models.json`) is csak indításkor derül ki. Két lépés:
    - **felsorolás:** ahol a CLI gépileg kiírja a betöltött skilleket és ágenseket (`claude`: a `stream-json` `init` eseménye), egy hívás platformonként és nyelvpáronként (`D11`), és a telepített halmaz része a felsoroltnak; ahol nincs ilyen, egy modell-kérdés nyelvpáronként (az `agy`-n mérve mind visszajött, 2.3), és ha ez nem ad teljes listát, skillenként egy rövid hívás („töltsd be, és add vissza az első fejlécét”);
    - **indítás:** minden subagent minden platformon ténylegesen elindul egy egyszavas feladattal — a felsorolás ezt nem bizonyítja.
    - **a `copilot` statikus kontextusa:** a `Static context` / `exceed the model's usable context budget` üzenet `fail` (a `list20.2` javította, a T2 őrzi).
    Ez fogja meg azt, ami fájlszinten hibátlan, a platformon mégsem él.
  - **T3 – viselkedési próba:** a fixture-projekten (`D3`) minden skill lefut egy előkészített kiinduló állapotból, **a telepített `models.json` szerinti modellekkel** (`Q8`). Egy eset a skill legkisebb, még bizonyító szeletét futtatja, minimális kiinduló állapotból, hogy a futás beférjen az órás korlátba (`D14`). Az eredményt nem szövegre vizsgálja, hanem a keret meglévő determinisztikus kapuival (`analyze-gate-check.py`, `dod-check.py`, `validate-gate-check.py` stb.) és az elvárt artefaktumok jelenlétével. Egy bukott esetet egyszer újrapróbál; az eredményben mindkét futás megmarad. A fejetlen futás akadályai (2.2) így oldódnak fel:
    - **kérdező skill:** az eset a skill promptja mellé egy előre megírt válaszlapot ad („ha kérdeznél, ezek a válaszok”), és ha a skill ettől eltérő kérdésnél megáll, az `fail`, a kérdés a naplóban;
    - **GitHub:** a `list18` próbájának mintájára `gh`-csonk és egy helyi, csupasz (`bare`) git-távoli, hálózat és token nélkül;
    - **telepítés, Sonar, próba-telepítés:** a fixture `conventions.md`-je egy helyi, ártalmatlan telepítési parancsot, `Sonar mode: none`-t és a próba-telepítésre `nincs — <indok>`-ot deklarál (a `.alespec-hooks/sandbox.sh` útja külön eset, ha a `Q17` vagy a `P6` mérése szerint kell).
- **`L22-D2` — csak helyben, egy belépési ponttal:** `tests/run-framework-test.py` (Python, mint a keret többi scriptje). Két használat:
  - **a kör zárása:** az improve-kört végrehajtó ágens futtatja a kör végén, a kör saját teszt-tervével (`D12`); a futtató a módosításból kiszámolja a minimális hatókört (`--auto [--base <ref>]`, `D9`), és a kör terve ezt csak bővítheti, szűkíteni nem;
  - **kézi futtatás:** ember is indíthatja a típus megadásával (`--type smoke|regression|full`, `D11`), pl. kiadás előtt vagy egy projektben előjött hiba után; a `framework-development.md` leírja.
  - **`--dry-run`:** a kiszámolt hatókört és a becsült időt írja ki, futtatás nélkül — a specifikáló és a validáló skill ezzel méri a kör tervét (`D21`).
  A szűkítő kapcsolók (`--level`, `--platform`, `--skill`, `--prompt-lang`, `--project-lang`) csak a tesztkészlet saját fejlesztéséhez és hibakereséshez valók; egy kör lezárásához szűkített futás nem érvényes. Távoli pipeline nincs.
- **`L22-D3` — saját minimális fixture:** `tests/fixture/`, egy apró, futtatható projekt (néhány Python-függvény `unittest`-tel, külső függőség nélkül), amelyhez a skillek kiinduló állapotai (`specs/cycle-…` a fázisok előtti állapotban) rögzített pillanatképekként tartoznak. Így minden skill önállóan, az előző fázisok újrafuttatása nélkül próbálható. A `demo/` érintetlen marad. Más körök fixture-jeinek átvétele: `Q17`.
- **`L22-D4` — az eredmények helye és formátuma:**
  - hely: `tests/results/<UTC-időbélyeg>-<típus>/` (a típus `smoke`, `regression`, `full`, vagy `dev` a szűkített fejlesztői futásnál), gitignore-olva; a `tests/results/latest` a legutóbbira mutat;
  - formátum: `summary.json` (gépi: futás-azonosító, git-commit, típus, a terv útja, a futott rétegek, esetenként `id`, `pass`/`fail`/`skip`, időtartam, a napló útja), `summary.md` (emberi összefoglaló), esetenként egy napló (`cases/<id>.log`, T2–T3-nál a CLI teljes kimenetével);
  - a `skip` **sosem csendes**: oka mindig a `summary`-ban áll (pl. nincs hitelesítés egy CLI-hez), és a kilépési kód `0` csak akkor lehet, ha nincs `fail`;
  - **a `skip` a kör lezárásánál pirosnak számít** (`Q6`), kivéve, ha a kör „Tesztelés” szakasza az adott platformot vagy esetet **név szerint, indokkal** felmenti; a felmentés a `summary.md`-ben a `skip` mellett látszik. Felmentés nélküli `skip` mellett a futtató `--auto` és `--type` módban is nem nulla kóddal lép ki;
  - a referencia-kimenet (T0) a repóban, verziókezelve, **hash-jegyzékként** (`tests/golden/manifest.txt`: kombináció, relatív út, SHA-256 — az `acceptance-check.sh` mintája), nem teljes fával: az egyedi tartalom 37 MB (2.2). Eltérésnél a teszt elbukik, és a futtató az eltérő fájlok tartalmi diffjét is kiírja a naplóba: a `<base>` ref telepítését egy ideiglenes `git worktree`-ből újraépíti, és azzal veti össze. Csak `tests/run-framework-test.py --level 0 --accept` frissítheti a jegyzéket, így a szándékos változás (mely kombináció, mely fájl) diffként látszik a commitban;
  - az `--accept`-et a kört végrehajtó ágens futtatja, ezért az elfogadás nem bizonyíték: a kör naplójába a megváltozott kombinációk és fájlok összesítése kerül, és **egy olyan változás, amelyet a kör módosítása nem magyaráz** (pl. csak a `claude`-ág változott, mégis módosul a `codex` kimenete), a kör naplójában külön megnevezendő;
  - az improve-kör naplójába a futás azonosítója és egy összesítő sor kerül.
- **`L22-D5` — teljesség gépi ellenőrzéssel:** a T0 maga ellenőrzi halmazként, hogy minden `skills-*/` skillnek van T2- és T3-esete, minden `agents-*/` subagentnek T2-esete (betöltés és indítás; viselkedését a hívó skill T3-esete méri), minden platformnak és minden `SUPPORTED_CI_AGENTS`-elemnek legalább egy esete, és hogy az `install.sh`/`install.ps1` minden kapcsolóját és minden `error` üzenetét legalább egy T1-eset lefedi. Felmentő lista nincs; az egyetlen kivétel a legacy sor T2–T3-ja (`Q3`), a futtatóban indokkal. Egy új skill, subagent vagy kapcsoló így nem maradhat teszt nélkül.
- **`L22-D6` — az `install.ps1`:** a T1′ Pester-esetei a T1 `bats`-eseteinek párjai, azonos azonosítókkal. **A `pwsh` mindig `podman`-konténerből fut** (saját image a `tests/`-ben álló `Containerfile`-ból: a hivatalos `powershell:lts-7.4` rögzített címkével + `python3` + `git` + Pester 5.7.1, 2.3), akkor is, ha a gépen van helyi `pwsh` — így a futás gépenként azonos. A T1′ sosem `skip`: ha a `podman` vagy az image nem érhető el, az `fail`, a kiírt teendővel.
- **`L22-D7` — a `framework-development.md` teszt-részei:** a fájl a `list20.2` óta létezik, a `list21.1` óta az `improvements/` mappában; ez a kör egy új, „A keret tesztjei” szakasszal és a kötelező ellenőrzések táblájának egy új sorával bővíti. A keret fejlesztőinek szól, és **független** a felhasználói dokumentációtól (`docs/`, README). Az új tartalom:
  - mit tesztel melyik réteg (T0–T3), hogyan futnak (`tests/run-framework-test.py` példákkal, a három típus — `D11` —, a `--dry-run`, és hogy ember is futtathatja, pl. kiadás előtt vagy egy gyanús hiba után), mi kell hozzá (`bats`, `podman` a `pwsh`-hoz, a CLI-k hitelesítése), mennyi idő és költség;
  - a mátrix képlete (`D13`), az órás korlát és az ütemezés (`D14`), az engedély-módok (`D17`), a CI-út esetei (`D18`);
  - az eredmények helye és formátuma, a `skip`-felmentés (`D4`), a referencia-kimenet elfogadása;
  - a kör „Tesztelés” szakasza és a `framework-test` blokk sémája (`D12`, `D16`), a hatókör-szabály (`D9`);
  - a kiinduló állapotok frissítése, ha egy kör fájlszerkezetet változtat (`D15`);
  - hogyan kell új tesztesetet írni új skillhez, subagenthez vagy kapcsolóhoz.
  Egynyelvű (magyar), nem települ; az `improvements/` mappa a `lang-parity-check.py` és a `product-text-check.py` hatókörén kívül esik (`ale-spec-directory-structure.md:25`).
- **`L22-D8` — a meta-prompt:** az `improvements/meta-improve-prompts.md` „Feladatod” részébe kötelező pont kerül:
  - **az elv** (`Q9`): a kör **a legkisebb esethalmazt** futtatja, amellyel igazolható, hogy semmi nem romlott el, és a keret mehet az ügyfelek felé; egy futás **legfeljebb 1 óra**, maximális párhuzamossággal (`D14`). A szűkítés azon múlik, *mely* esetek futnak és mennyire rövidek — egy kiválasztott eset nyelvre vagy platformra nem szűkül (`D11`). Az indok: egy projektben előjövő hiba drágább, mint a keret tesztelése, ezért a minimális halmaz sem hagyhat ki érintett skillt, subagentet vagy ágat;
  - **a specifikáció része a teszt-terv:** minden lista kap egy „Tesztelés” szakaszt (`D12`, `D21`), amely megmondja, milyen típus és mely esetek futnak, és miért, mely `skip` van felmentve (`D4`), és mely kiinduló állapotot kell frissíteni (`D15`);
  - **a kör végén** az ágens lefuttatja a `tests/run-framework-test.py`-t a kör tervével; az eredmény azonosítója, a futtató számolta és a ténylegesen futott hatókör a kör naplójába kerül, és piros futással a kör nem zárható le. Új skillnél, subagentnél, telepítő-kapcsolónál vagy CI-ágensnél a hozzá tartozó teszteset is a kör része. A meta-prompt a részletekért a `framework-development.md`-re mutat;
  - **a „Bármit is módosítasz” ellenőrzőlista** (469. sor) tizenharmadik pontot kap: zöld-e a kör tesztterve szerinti futás, és fedi-e eset az új skillt, subagentet, kapcsolót, CI-ágenst; a „tizenkét” szó „tizenhárom”-ra változik;
  - a meta-prompt többi érintett helye: a 179. sor `acceptance-check.sh`-hivatkozása (`D10`), és a lezáráskor a szokásos „A promptok aktuális állapota” bekezdés a `list22`-ről (a `D20` javításával).
- **`L22-D9` — a minimális hatókör a módosítás nagyságából, gépiesen:** a `tests/run-framework-test.py --auto` a kör teljes módosítását nézi (`git diff <base>...` + a munkafa, ahol a `<base>` alapból a `main`), és ebből számolja ki, mi fut. A szabály a futtatóban él, nem az ágens mérlegelésén múlik; a `framework-development.md` leírja:
  - **mindig:** T0 és T1/T1′ (olcsók, és a telepítő minden módosítás kimenetét érinti);
  - **T2:** az érintett skillek és subagentek, minden platformon és a négy nyelvpáron; ha a telepítő (`install.sh`, `install.ps1`, `install-helper.py`), a `models.json` vagy egy platform-ág változott, az összes skill és subagent az érintett platformokon;
  - **T3:** az érintett skillek — közvetlenül módosítva, vagy egy általuk beemelt közös blokk, subagent, script változott — **minden platformon és a négy nyelvpáron** (`D11`);
  - **teljes mátrix** (T0–T3 minden skillre, minden platformon): ha a módosítás széles — a skillek legalább harmadát érinti, vagy a telepítő magja (`install-helper.py` közös része), illetve egy minden skillbe beemelt blokk változott. A küszöböt a futtató egy helyen tartja; az értékét a `P8` mérése véglegesíti;
  - **a tesztkészlet saját változása** (`tests/`): az érintett réteg teljes futása (a fixture vagy egy kiinduló állapot változásánál az érintett skillek T3-ja is);
  - **csak dokumentáció** (`docs/`, README, `improvements/`) változása: a „mindig” sor (T0 + T1/T1′) elég, a szöveges kapuk mellett;
  - **CI-scriptek** (`prompts/ci/`) változása: a `D18` T1- és T2-esetei minden CI-ágensre, a `ci-run-review-merge.sh`-é a T3-eset is;
  - a kiszámolt hatókört és az okát (melyik fájl miatt) a `summary.md` elején kiírja, hogy a kör naplójából visszakereshető legyen.
- **`L22-D10` — az `acceptance-check.sh` kivezetése:** a T0 kiváltja (ugyanaz a hash-minta, a mai számossággal); a script a `P2`-ben törlődik, a rá mutató hivatkozások (mérve, 2.1: `install-helper.py:242`, `ale-spec-directory-structure.md:127`, `meta-improve-prompts.md:179`) a `framework-development.md`-re mutatnak át, vagy törlődnek. A telepítési kimenet ettől nem változik (a script eddig sem települt).
- **`L22-D11` — ami tesztelve van, minden nyelven és minden platformon; a három típus:** egy kiválasztott eset sosem szűkül nyelvre vagy platformra — a válogatás csak azt dönti el, *mely* skillek, subagentek és ágak futnak (`Q4`). **A „minden nyelv” a prompt nyelve × a projekt nyelve mind a négy párosítása** (`Q7`); a T2 és a T3 **izolált módban** fut; a CI-ágakat (`.ci/`) a T0 fájlszinten, a CI-scripteket a `D18` saját esetei fedik le. Egyetlen kivétel az `antigravity-legacy` T2–T3-ja (`Q3`). A típusok:
  - **`smoke`:** T0 + T1/T1′ + T2 — a T0 a teljes mátrixon, a T2 minden skillre és subagentre, minden platformon, a négy nyelvpáron; a betöltésig jut, viselkedést nem vizsgál;
  - **`regression`:** a `smoke` + T3 a `D9` szerint érintett skillekre, minden platformon és a négy nyelvpáron;
  - **`full`:** T0–T3 minden skillre, minden platformon, a négy nyelvpáron (ma 24 × 5 × 4 = 480 viselkedési futás, a legacy sor nélkül) — és ez is az órás korláton belül (`D14`).
  Az `--auto` a `D9` alapján `regression`-t vagy `full`-t választ.
- **`L22-D12` — minden kör maga határozza meg a tesztjeit:** a specifikáció alatt a kör listájába egy „Tesztelés” szakasz kerül (`D21`): a típus, a futtató számolta hatókörön felül futó esetek és az indok, és ha a kör új skillt, subagentet vagy kapcsolót hoz, a hozzá írandó esetek. A terv a futtató `--auto` hatókörét **csak bővítheti**; ha a kettő eltér, a futás a bővebbet futtatja, és a `summary.md` mindkettőt kiírja. A bővítés csak olyan esetet vehet fel, amely a kör módosítása miatt kell az igazoláshoz, és az egész belefér az órás korlátba (`D14`). A terv itt nevezi meg a `D4` szerinti `skip`-felmentéseket is.
- **`L22-D13` — a mátrix a telepítő listáiból** (`Q5`): a futtató a platformok, a prompt- és projekt-nyelvek és a `SUPPORTED_CI_AGENTS` listájából állítja elő a mátrixot, nem rögzített számból. A lista és a `framework-development.md` csak a képletet írja le; a `summary.md` minden futásnál kiírja a tényleges darabszámot (ma 144, 2.1). Egy új CI-ágens vagy platform így magától bekerül, és a `D5` teljesség-ellenőrzése jelez, ha nincs hozzá eset.
- **`L22-D14` — egy futás legfeljebb 1 óra, maximális párhuzamossággal** (`Q9`, `Q10`):
  - **tervezési követelmény:** az eseteket úgy kell megírni, hogy a `full` is beérjen 1 órán belül — a T3-esetek a skill legkisebb, még bizonyító szeletét futtatják, minimális kiinduló állapotból;
  - **ütemezés:** platformonként külön sor, a platformok párhuzamosan, **és a platformon belül is párhuzamosan, a szolgáltató kéréskorlátjáig**; a párhuzamosság platformonkénti felső határa a futtatóban egy helyen él, kezdőértéke 16 (a `claude`-on mérve, 2.3), a végleges értéket a `P8` mérése adja;
  - **egy T3-eset költségvetése:** legfeljebb ~8 perc (2.3) — az esetenkénti időkorlát kezdőértéke ez;
  - **elszigetelés:** minden eset saját ideiglenes másolatban fut (fixture, git-állapot, csupasz távoli), így a párhuzamos esetek nem írják egymás fájljait;
  - **esetenkénti időkorlát:** a túllépés `fail`, a napló a helyén marad;
  - **becslés indulás előtt:** a futtató a korábbi futásidőkből megbecsüli a futást, és a `summary.md` elejére kiírja;
  - **kemény leállítás 60 percnél:** a futás `fail`, a le nem futott esetek listájával; a kör nem zárható le. A határidő nem kapcsolható ki és nem emelhető (a szűkítő kapcsolós fejlesztői futást sem kivéve).
- **`L22-D15` — a kiinduló állapotok frissessége** (`Q11`): ha egy kör megváltoztatja egy keret-fájl szerkezetét (pl. `plan.md`, `analyze-report.md`), a hozzá tartozó kiinduló állapot frissítése a kör része, és a kör „Tesztelés” szakasza megnevezi. A T0 minden kiinduló állapotot lefuttat a keret saját szerkezeti kapuin (azon a szinten, ameddig az állapot eljutott); az elavult állapot `fail` — így a régi szerkezeten nem lehet hamisan zöld a T3.
- **`L22-D16` — a kör tesztterve gépileg olvasható** (`Q13`): a lista „Tesztelés” szakaszában egy kötött alakú blokk áll (```` ```framework-test ```` YAML: `type`, a számolt hatókörön felüli esetek, a `skip`-felmentések indokkal, a frissítendő kiinduló állapotok), mellette a szöveges indoklás. A futtató `--plan improvements/improvement-cycles/<lista>.md`-vel kapja meg; ha nincs megadva, a branch nevéből keresi (`improve-listNN[.M]` → `improve-listNN[.M].md`, `bugfix/<slug>` → a `bugfix-*-<slug>.md`). Hiányzó vagy hibás blokk `fail` — a terv és a tényleges futás így nem térhet el csendben. A blokk sémáját a `framework-development.md` írja le, és ennek a listának a 6.1-es szakasza is ilyen blokkot kap a `P1`-ben.
- **`L22-D17` — engedélyek a fejetlen futásban** (`Q14`): a T2 és a T3 minden platformon a legengedékenyebb fejetlen módban fut (a 2.3 táblája szerint), mert az eset eldobható másolatban fut (`D14`), és a keret viselkedését méri, nem a platform jóváhagyó felületét. A mód platformonként egy helyen él a futtatóban. **Az EX1 ág** (a blokkolt subagent nem talál ki eredményt, a hívó maga futtatja a scriptet, vagy a fázis megáll) **külön T3-esetet kap korlátozott engedéllyel**, platformonként, ahol a korlátozás kifejezhető.
- **`L22-D18` — a CI-út lefedése** (`Q15`):
  - **T1:** minden `centralized` telepítésen lefut a `.ci/ci-run-skill.sh --selftest` (tokenköltség nélkül: parancs-összeállítás, végrehajtható fájl, kapu-scriptek); a `ci-status.sh` is T1-esetet kap;
  - **T2:** CI-ágensenként (ma öt, köztük az `antigravity`) egy valódi, rövid skill-hívás a `ci-run-skill.sh`-n keresztül, a négy nyelvpáron; a `command` ág egy rögzített, tesztre szánt parancs-sablonnal;
  - **T3:** a `ci-run-review-merge.sh` egy esete `gh`-csonkkal és helyi csupasz távolival;
  - így a CLI-kapcsolók elavulása a keret fejlesztésekor derül ki, nem egy ügyfél PR-jén.
- **`L22-D19` — a `copilot` skilljei `.github/skills/<név>/SKILL.md`-be** (`Q16`) — **kivezetve ebből a körből (2026-10-10):** a `list20.2` `P2`-je (`3ef05d2`) végrehajtotta, a doksi az új alakot írja (2.1). Ami marad: a T2 statikus-kontextus ellenőrzése (`D1`).
- **`L22-D20` — a telepített scriptek üzenetei a projekt nyelvén** (`Q16`; az `L18-D50` hibája, a 2.1 mérése szerint ma ~638 sor 34 fájlban): minden felhasználónak szóló kiírás (hiba, figyelmeztetés, összesítő, a CI-napló sorai) a nyelvi tábla `ui` részéből jön, mindkét nyelven. A `.sh` belépők (`prompts/ci/`) a meglévő `ui_text <kulcs> '<alapszöveg>'` mintát követik (a `list20.5` óta), és a még kimaradt soraik is erre állnak át; a Python-scriptek a `lang_keys.py`-n át ugyanabból a táblából olvasnak (egy közös segéd, nem scriptenként másolt kód). **Kapu:** a T0 egy statikus ellenőrzése a telepített scriptekben kiíró hívásban álló, a nyelvi táblán kívüli ékezetes szöveget `fail`-nek veszi (a megjegyzés és a kód nem számít); a viselkedési oldalt a T3 angol projektpárja fogja. A karbantartói eszközök (`install-helper.py`, `lang-parity-check.py` stb.) nem települnek, rájuk a szabály nem vonatkozik. **A magyar képesség nem vész el:** a magyar szövegek változatlanul a tábla `hu` szeletébe kerülnek, az angol fordítás az `en` szeletbe; a két szelet kulcs-paritását a `lang-parity-check.py` már ma őrzi. A `docs/{hu,en}/installation.md` „A kapu-scriptek is követik a projekt nyelvét” megjegyzése (hu 136., en 135. sor) ma csak a mező- és fejlécnevekre igaz; a javítás után az üzenetekre is, és a szöveg ezt mondja ki. **Ellenőrzés:** a `P9` előtt és után ugyanazokat a script-hívásokat (hibaágakat is) lefuttatjuk egy `--project-lang hu` telepítésben, és a kimenetnek szó szerint egyeznie kell; csak az `en` telepítés kimenete változhat.
- **`L22-D21` — a fejlesztői skillek és a lista sablonja** (2026-10-10; a `D8`, `D12`, `D16` átvitele a `list21.1` eszközeire, a meta-prompt 12. ellenőrző pontja szerint):
  - **a sablon** (`improvements/improvement-prompts/asdev-common.md` 6.): a fő kör és a hibajavítás „6. Elfogadási próbák” szakasza alá egy `### 6.1 Tesztelés` alszakasz kerül, benne a `framework-test` blokk (`D16`) és az indoklás. A szakaszok számozása nem változik (a `improvement-gate.py` a `## ` címekből olvas, 2.1);
  - **`asdev-create-improvement-spec`, `asdev-report-bug`, `asdev-create-spec-from-issue`:** a lista megírásakor a „Tesztelés” alszakaszt is kitöltik, és a `tests/run-framework-test.py --auto --dry-run --plan <lista>` kimenetét (a számolt hatókört) a szakaszba írják;
  - **`improvement-validator`:** új ellenőrző pont — a blokk megvan és a séma szerint érvényes, a felmentések indokoltak, és a `--dry-run` szerinti hatókör a terv mellett nem szűkül;
  - **`asdev-impl-improvement-from-spec`:** a záró lépés előtt lefuttatja a `tests/run-framework-test.py --plan <lista>`-t; a futás azonosítója és összesítője a Naplóba kerül; piros futással nem ír `Végrehajtás kész`-t, hanem megáll;
  - **`can-merge`** (`improvement-gate.py`): a meglévő feltételek mellett megköveteli, hogy a `tests/results/` alatt legyen egy zöld futás, amelynek `summary.json`-ja erre a listára (a terv útja) és az ág mai csúcsára (git-commit) szól. A ki nem elégített feltétel `Closed`, a teendővel;
  - a `framework-development.md` 5. szakaszának táblája ezt egy-egy félmondattal mondja ki.
- **`L22-D22` — a `.alespec-*` mappák README-jének gépi őre** (2026-10-10; a `list20.5` ígérete, `improve-list20.5.md:194`): a T0 minden telepítés után ellenőrzi, hogy a célprojekt gyökerében minden `.alespec-*` mappában van `README.md`; hiánya `fail`.

### 3.1 Elvetett alternatívák

- **Csak valódi LLM-futás minden kombinációra** (T3 mindenhol): drága és lassú, és a véletlenszerűsége miatt nem jelez megbízhatóan. A hibák többségét a T0–T2 olcsóbban és determinisztikusan megfogja.
- **Szöveg-összevetés a T3-ban** (a skill kimenete egy elvárt szöveggel): minden modellváltásnál hamis riasztást adna. A keret kapui pontosan erre valók.
- **A `demo/` mint fixture:** túl nagy, és a fejlesztése a tesztet is elmozdítaná.
- **`pytest`:** új függőség lenne; a `unittest` és a `bats` elég.
- **A kör tesztje kézi döntésre bízva** (pl. a teljes T3-mátrix csak kézzel, kiadás előtt): a Felhasználó elvetette (`Q2`) — ami kézen múlik, kimarad. A kézi futtatás *lehetősége* megmarad (`D2`), de a kör tesztje nem múlhat rajta.
- **A T3 szűkítése nyelvre vagy platformra** (a `claude` két nyelven, a többi platform egyen): a Felhasználó elvetette (`Q4`).
- **Helyi `pwsh`, vagy `skip`, ha nincs:** a Felhasználó elvetette (`Q1`).
- **Rögzített mátrix-darabszám a listában** (`Q5`): minden új CI-ágens vagy platform elavulttá tenné — a 2.1 ezt már meg is mutatta (120 → 144).
- **A hitelesítés hiánya feltétel nélküli `skip`** (`Q6`): egy kör lezárulhatna úgy, hogy egy platformot nem tesztelt. A másik véglet (mindig `fail`, felmentés nélkül) sem kellett: a névre szóló felmentés látható és indokolt.
- **A T2–T3 csak a prompt nyelvén, vagy a CI-ágakon is** (`Q7`).
- **Olcsó modell a T3-ban, vagy olcsó + bukásnál a valódi** (`Q8`): hamis piros, illetve a két futás nem ugyanazt mérné.
- **„Kétség esetén többet tesztelünk, az idő nem ok a szűkítésre”** (a `D8` korábbi elve): a Felhasználó felváltotta (`Q9`). Ugyanitt elvetve: az egymás utáni futtatás és a szabadon állítható `--jobs`.
- **A futtató maga szűkít, ha a becslés szerint nem fér bele** (`Q10`).
- **A kiinduló állapotok generálása az előző fázisok futtatásával** (`Q11`): a skillek nem futnának önállóan, és az órás korlát ellen dolgozna.
- **A tesztterv külön fájlban, vagy csak kapcsolókkal** (`Q13`).
- **A keret ajánlott engedélylistája a tesztben, vagy a T3 a `ci-run-skill.sh`-n át** (`Q14`).
- **A CI-út csak `--selftest`-tel, vagy csak fájlszinten** (`Q15`).
- **A két hiba külön körben, vagy javító kör előbb** (`Q16`).
- **A „Tesztelés” új, tizedik `## ` szakaszként a sablonban** (`D21`): minden meglévő lista és a validáló szövege átszámozódna; a 6. alá tett alszakasz ugyanazt adja, és az elfogadási próbák mellé tartozik.
- **A `can-merge` csak a Naplóban keresi a futás azonosítóját** (`D21`): a Napló szövegét bárki beírhatja; a `summary.json` commitja és terve gépileg összevethető.

## 4. Kérdések

| kérdés | állapot | döntés | hová került |
|---|---|---|---|
| `Q1` — az `install.ps1` tesztje `pwsh` nélkül | lezárva (2026-10-06): *„a pwerShel-t mindig podman-el el kell indítani! ez mindig beszerezhető.”* | mindig konténerből, `skip` nincs | `D6` |
| `Q2` — melyik szint kötelező egy kör végén | lezárva (2026-10-06): *„A teszteket sosem kézzel futtatjuk, hanem a módosítás nagyságától kell megállapítsa az improvement kör.”* | `--auto`, a módosításból | `D2`, `D9` |
| `Q3` — a deprecated `antigravity-legacy` a T2–T3-ban | lezárva (2026-10-06): *„Q3 ok”* | csak T0 + T1, a futtatóba írt, indokolt kivétellel, amely minden `summary.md`-ben látszik, és a sor megszűnésekor törlődik | `D5`, `D11` |
| `Q4` — a T3 a két prompt-nyelven és minden platformon | lezárva (2026-10-06), a javaslat (referencia-platform két nyelven, a többi egyen) elvetve: *„fontos hogy amit tesztelünk azt minden nyelven és minden platformon. Mindig meg kell határozni a hogy mit érdemes tesztelni. Ettől függetlenül lehet egy run-test.py aminek lenne paramétere: type: smoke, regressenion, full […] És ezt ember tudja futtatni, erről is írni kell a dokumentácibban. Viszont minden improvement körbe meg kell határozni hogy milyen tesztek fussanak. Sokkal nagyobb a veszteség, ha fejlesztés közben egy projekten jön elő a hiba, mint sem a keretrendszer fejleszétse közbne sokáig tesztelni. Ezt a meta-improve-prompts.md-ban is rögzíteni kell.”* | minden nyelv és platform; három típus; a kör maga határozza meg | `D2`, `D8`, `D11`, `D12` |
| `Q5` — honnan a mátrix mérete | lezárva (2026-10-06) | a telepítő listáiból | `D13` |
| `Q6` — a CLI-hitelesítés hiánya | lezárva (2026-10-06) | `skip` csak névre szóló, indokolt felmentéssel | `D4`, `D12` |
| `Q7` — a T2 és a T3 nyelvi kiterjedése | lezárva (2026-10-06) | prompt-nyelv × projekt-nyelv, négy pár, izoláltan | `D11` |
| `Q8` — a T3 modellje | lezárva (2026-10-06) | a telepített `models.json` szerint | `D1` |
| `Q9` — ütemezés és elv | lezárva (2026-10-06): *„de sose tarthat tovább a teszt még extrém esetben sem 1 óránál. És maximálisan párhuzamosítani kell, és törekedni kell a leg minimálisabb regresszióra, vagyis a legkisebb teszt halmaz kiválasztására, amivel igazolható, hogy nem romlott el semmi, mehet a keretrendszer az ügyfelek felé”*; az új elv felváltja a régit, a `Q4` marad | legkisebb bizonyító halmaz, legfeljebb 1 óra | `D8`, `D14` |
| `Q10` — ha egy futás nem fér bele az 1 órába | lezárva (2026-10-06) | tervezési követelmény + kemény leállítás 60 percnél | `D14` |
| `Q11` — a kiinduló állapotok frissessége | lezárva (2026-10-06) | a kör dolga, a T0 ellenőrzi | `D15` |
| `Q12` — az ágens-javaslatok jóváhagyása (`D1`, `D4`, `D5`, `D10`) | lezárva (2026-10-06): *„rádbízom, ahogy jónak látod”* | mind a négy elfogadva | `D1`, `D4`, `D5`, `D10` |
| `Q13` — hogyan kapja meg a futtató a teszttervet | lezárva (2026-10-06) | gépi blokk, `--plan`, alapból a branch nevéből | `D16` |
| `Q14` — engedély-mód a T2–T3-ban | lezárva (2026-10-06) | teljes engedély az eldobható másolatban, az EX1 külön esettel | `D17` |
| `Q15` — a CI-út lefedése | lezárva (2026-10-06) | `--selftest`, egy valódi hívás CI-ágensenként, a `ci-run-review-merge.sh` T3-esete | `D18` |
| `Q16` — hol javítsuk a mérésben talált két hibát | lezárva (2026-10-06): **a `list22`-ben** (a javaslat — külön kör, felmentéssel — elvetve) | a `copilot`-hibát közben a `list20.2` javította (2.1) | `D19` (kivezetve), `D20`, `P9` |
| `Q17` — átvegye-e a kör más körök fixture-jeit (`L20.2-D6` célzott `analyzer`-fixture; a `list20.1` valódi bemenetei: a flowx `plan.md` öt verziója, a Node projekt tervei, az `alespec-demo`) | nyitva | — | `D3`, `P4`, `P6` |

## 5. Végrehajtási csomagok

**A sorrend:** `P1` → `P9` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8` (a `P9` azért korai, mert a referencia-kimenetet már a javított telepítésből kell felvenni).

- **`P1` — váz** (`D2`, `D4`, `D9`, `D11`–`D14`, `D16`, `D17`): `tests/run-framework-test.py` a három típussal, az `--auto` hatókör-szabállyal és a `--dry-run`-nal; a tesztterv blokkja és a `--plan`; az engedély-módok platformonként; a mátrix a telepítő listáiból; az ütemező, az időkorlátok és a 60 perces leállítás; az eredmény-formátum és a `skip`-felmentés; a legacy kivétel; a `.gitignore`; ennek a listának a 6.1-es `framework-test` blokkja.
- **`P9` — a script-üzenetek nyelve** (`D20`): a telepített scriptek minden kiírása a nyelvi tábla `ui` részéből, mindkét nyelven; a T0 statikus kapuja; a doksi; a magyar kimenet változatlansága.
- **`P2` — T0** (`D1`, `D5`, `D10`, `D15`, `D22`): a mátrix telepítése és vizsgálata, a teljesség-ellenőrzés, a kiinduló állapotok kapu-ellenőrzése, a `.alespec-*` README-őr, a referencia-kimenet felvétele, az `acceptance-check.sh` kivezetése.
- **`P3` — T1 és T1′** (`D1`, `D6`, `D18`): `bats` és Pester (`podman`-konténerben), az egyezésvizsgálat, a CI-scriptek T1-esetei.
- **`P4` — a fixture és a kiinduló állapotok** (`D3`; a `Q17` válasza szerint).
- **`P5` — T2** (`D1`, `D11`, `D18`): platformonként felsorolás és indítás, a `copilot` statikus-kontextus ellenőrzése, a CI-ágensenkénti valódi hívás; elsőként a 2.3 engedély-módjainak és felsorolásának újramérése a mai CLI-verziókon, és a `codex` mérése (a Felhasználó gépén).
- **`P6` — T3** (`D1`, `D11`, `D17`, `D18`): skillenként egy eset; az EX1-esetek; a `ci-run-review-merge.sh` esete.
- **`P7` — dokumentáció és a fejlesztői eszközök** (`D7`, `D8`, `D10`, `D21`): a `framework-development.md`, a meta-prompt, a sablon, a fejlesztői skillek, a validáló ágens, a `can-merge` kapu.
- **`P8` — próba** (`D9`, `D14`): a szándékosan elrontott skill, subagent-frontmatter és telepítő-ág; a hatókör-szabály kipróbálása; a teljes `full` zöld futása 1 órán belül; a mérésből a párhuzamosság felső határa, az esetenkénti időkorlát és a `D9` küszöbe; a lezáráskor „A promptok aktuális állapota” bekezdés.

## 6. Elfogadási próbák

*(Az azonosítók `E`-vel kezdődnek, hogy ne keveredjenek a T0–T3 rétegekkel.)*

- **`E1`** — egy szándékosan elrontott skill (kibontatlan helyőrző, hiányzó script-hivatkozás) → a T0 vagy a T3 `fail`-t ad, az eset azonosítójával.
- **`E2`** — egy szándékosan elrontott subagent-frontmatter (ismeretlen eszköznév) → a T0 vagy a T2 `fail`.
- **`E3`** — egy szándékosan elrontott telepítő-ág (rossz `exit` kód vagy üzenet) → a T1 és a T1′ `fail`.
- **`E4`** — a `D9` hatókör-szabálya: egy csak-dokumentációs, egy `tests/`-beli, egy `prompts/ci/`-beli és egy egyetlen skillt érintő változásra a `--auto --dry-run` a `D9` szerinti hatókört írja ki, az okkal.
- **`E5`** — egy felmentés nélküli `skip` (egy CLI hitelesítése nélkül) → nem nulla kilépési kód; ugyanez névre szóló felmentéssel → `0`, a felmentés a `summary.md`-ben.
- **`E6`** — egy új, eset nélküli skill (ideiglenes fájl a `skills-hu/` és `skills-en/` alatt) → a T0 teljesség-ellenőrzése `fail`.
- **`E7`** — a `D20`: egy `--project-lang en` telepítésben a 2.3 `cycle-status` hívása és a scriptek hibaágai angolul írnak; egy `--project-lang hu` telepítésben a kimenet a `P9` előtti állapottal szó szerint egyezik; a T0 statikus kapuja egy ideiglenesen beírt magyar `print`-re `fail`.
- **`E8`** — a `D21`: a `can-merge` zöld futás nélkül `Closed`; egy másik commitra vagy másik listára szóló zöld futással is `Closed`; a mai csúcsra szóló zöld futással `OK`.
- **`E9`** — a `D22`: egy telepítés után egy `.alespec-*` mappából törölt `README.md` → a T0 `fail`.
- **`E10`** — a teljes `full` zöld, felmentés nélkül, 1 órán belül; az azonosító a Naplóban.
- **`E11`** — a `lang-parity-check.py` (default + `--strict`), a `docs-tree-check.py`, a `product-text-check.py --check` és az `improvement-status.py --check` zöld.

### 6.1 Tesztelés (`D12`)

A kör maga a tesztkészlet, ezért a végén **`full`** fut: T0–T3 minden skillre, minden platformon, a négy nyelvpáron (a legacy sor T2–T3 nélkül, `Q3`), **1 órán belül** (`D14`). Ez veszi fel a referencia-kimenetet is, és az `E1`–`E3` szándékos hibáit mindegyik rétegnek meg kell fognia. Ha a `full` nem fér bele az órába, a kör nem zárható le: az eseteket kell rövidíteni, nem a korlátot emelni. `skip`-felmentés nincs: minden CLI-nek hitelesítve kell lennie. A terv a `P1`-ben `framework-test` blokkot kap (`D16`): `type: full`, felmentés nélkül.

## 7. Napló

- **2026-10-06** — sorrend-módosítás: a `list21` fut előbb (a Felhasználó döntése, a `list21` specifikálása közben); a tesztkészlet a feloldott `antigravity` CI-ágat is lefedi.
- **2026-10-06** — a lista felvéve a Felhasználó kérésére. A Felhasználó döntései: önálló kör (`list22`), csak helyben fut, saját minimális fixture, egy `framework-development.md` a keret dokumentációjától függetlenül, a meta-promptban kötelező tesztfuttatás minden kör végén. Nyitott: `Q1`, `Q2`.
- **2026-10-06** — `Q1` és `Q2` lezárva: a `pwsh` mindig `podman`-konténerből fut, `skip` nélkül (`D6`); a teszteket sosem kézzel futtatjuk, a hatókört a kör a módosítás nagyságából számolja ki (`D2`, új `D9`).
- **2026-10-06** — első mérés (2.2): a 120 telepítés 14 s alatt hibátlan, az egyedi tartalom 758 fájl / 37 MB → hash-jegyzék (`D4`); a `claude` `init`-felsorolása; a felsorolás nem bizonyít indíthatóságot → T2 = felsorolás + indítás (`D1`); a T3 akadályai; az `acceptance-check.sh` elavult → `D10`. Új kérdések: `Q3`, `Q4`.
- **2026-10-06** — `Q3` és `Q4` lezárva (`D11`, `D12`, `D2`, `D8`); a futtató neve `tests/run-framework-test.py` (a Felhasználó döntése, hogy ne keveredjen a termék `run-tests.py`-jával).
- **2026-10-06** — újraolvasás a `list21` futása közben; `Q5`–`Q12` lezárva (`D13`, `D4`, `D11`, `D1`, `D8`, `D14`, `D15`).
- **2026-10-06** — konzisztencia-ellenőrzés; új döntések: a tesztterv gépi blokkban (`D16`, `Q13`), engedélyek (`D17`, `Q14`), a CI-út (`D18`, `Q15`).
- **2026-10-06** — második mérés (2.3): engedély-módok, T2-felsorolás és -indítás, párhuzamosság, `pwsh`-image, `install.ps1` egyezés, CI `--selftest`. Két valódi hiba: a `copilot` statikus kontextusa és a magyar script-üzenetek. A `codex` nem mérve (céges tanúsítvány).
- **2026-10-06** — `Q16` lezárva: a két hibát a `list22` javítja (`D19`, `D20`, `P9`); konzisztencia- és dokumentum-ellenőrzés.
- **2026-10-10** — a `list21.1` a lista útvonalait az `improvements/` mappára írta át (csak az útvonalakat).
- **2026-10-10** — folytatás a Felhasználó kérésére (*„a list22-ön fogunk tovább dolgozni”*): saját ág (`improve-list22`, a `main` `0a66800`-ról); a lista az új sablonra igazítva (gépi fejléc, kilenc szakasz, `-tasks.md` A–D szakaszokkal; a régi 6.2 a 9. szakasz lett, a régi 4. az 3.1); a döntések tartalma nem változott, csak a mért tényeik. Újramérés (2.1): 24 skill, 5 CI-ágens, 144 telepítés, 11 kapcsoló; a `copilot`-hibát a `list20.2` javította → `D19` kivezetve, a T2-ellenőrzése marad; a magyar üzenetek ~638 sor 34 fájlban, a `ui` tábla 216 kulcs, a `.sh` belépőkben már van `ui_text` minta (`D20` pontosítva). Új döntések: `D21` (a fejlesztői skillek, a sablon és a `can-merge` ismerik a kör tesztjét), `D22` (a `.alespec-*` README-őr, a `list20.5` ígérete). Új kérdés: `Q17` (más körök fixture-jei).

## 8. Végrehajtási utasítás

- **Kapu:** `python3 improvements/scripts/improvement-gate.py can-implement improve-list22.md` — csak validálás után és a Felhasználó jelére.
- **Sorrend:** `P1` → `P9` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8`.
- **Csomagonként egy commit:** `feat|fix|docs: improve-list22 Pk — <egy félmondat>`; a `-tasks.md` pipái és a Napló sora ugyanabban a commitban; az első csomag commitjában a fejléc `Végrehajtás alatt`, a tábla újragenerálva.
- **Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` · `product-text-check.py --check` · `improvement-status.py --check` · a `P2` után a `tests/run-framework-test.py` addig elkészült szintjei.
- **Megállás:** ha egy mérés a lista döntésének ellentmond (pl. egy CLI engedély-módja vagy felsorolása a mai verzión másképp viselkedik, mint a 2.3-ban); ha a `full` a `P8`-ban nem fér bele az órába, és az esetek rövidítése döntést kíván; ha a `codex` a Felhasználó gépén sem mérhető; ha a `P9` után a `hu` kimenet nem egyezik szó szerint.
- **Zárás:** az `E10` zöld futásának azonosítója a Naplóban, a fejléc `Végrehajtás kész`, `docs: improve-list22 — Végrehajtás kész`.

## 9. Dokumentáció

Mérve 2026-10-10, `main` `0a66800`: `grep` az `acceptance-check`, `lang-keys` / `lang_keys`, `követik a projekt nyelvét` / `follow the language of the project`, `tests/`, `tizenkét`, `copilot` szavakra a `docs/{hu,en}` fán, a nyitólapokon, az `ale-spec-directory-structure.md`-ben, az `improvements/framework-development.md`-ben, az `improvements/README.md`-ben, a fejlesztői skillekben és a meta-promptban. A `docs/` oldalai mindig párban (`hu` + `en`) változnak.

| oldal | szakasz | változás | döntés | csomag |
|---|---|---|---|---|
| `improvements/framework-development.md` | 1. (a kötelező ellenőrzések táblája) | új sor: `tests/run-framework-test.py` a kör tervével | `D8` | `P7` |
| `improvements/framework-development.md` | 5. (a fejlesztői skillek táblája) | a végrehajtás a kör végén futtat; a `can-merge` zöld futást kér | `D21` | `P7` |
| `improvements/framework-development.md` | új 6. „A keret tesztjei” | a teljes teszt-leírás | `D7`, `D9`, `D11`–`D18` | `P7` |
| `improvements/meta-improve-prompts.md` | „Feladatod” (426–) | az elv, a „Tesztelés” alszakasz, a kör végi futás | `D8`, `D16` | `P7` |
| `improvements/meta-improve-prompts.md` | 469. sor és a lista vége | „tizenkét” → „tizenhárom”, új 13. pont | `D8` | `P7` |
| `improvements/meta-improve-prompts.md` | 179. sor (a karbantartói eszközök) | az `acceptance-check.sh` kikerül, a tesztkészlet bekerül | `D10` | `P2` |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” | a `list22` bekezdése | `D8` | `P8` |
| `improvements/improvement-prompts/asdev-common.md` | 6. (a sablon) | `### 6.1 Tesztelés` a fő körnél és a hibajavításnál | `D21` | `P7` |
| `improvements/improvement-prompts/skills/asdev-create-improvement-spec/SKILL.md`, `asdev-report-bug`, `asdev-create-spec-from-issue` | 4. lépés (a fájlok megírása) | a „Tesztelés” kitöltése `--dry-run`-nal | `D21` | `P7` |
| `improvements/improvement-prompts/skills/asdev-impl-improvement-from-spec/SKILL.md` | a záró lépések (85–86. sor) | a keret-teszt futtatása a zárás előtt | `D21` | `P7` |
| `improvements/improvement-prompts/skills/asdev-merge-and-release/SKILL.md` | a kapu lépése | a `can-merge` új feltétele | `D21` | `P7` |
| `improvements/improvement-prompts/agents/improvement-validator.md` | „Mit ellenőrzöl” (35–64) | új pont: a tesztterv | `D21` | `P7` |
| `improvements/README.md` | 21. és 78. sor (`can-merge`) | a kapu új feltétele egy félmondatban | `D21` | `P7` |
| `ale-spec-directory-structure.md` | 1.1 (a gyökér táblája) | új sor: `tests/` (a keret saját tesztkészlete, nem települ) | `D3` | `P1` |
| `ale-spec-directory-structure.md` | 127. sor (a karbantartói eszközök kivétel-listája) | az `acceptance-check.sh` kikerül | `D10` | `P2` |
| `ale-spec-directory-structure.md` | 134. sor (`lang_keys.py`), 221. sor (`lang-keys.json`) | az üzenetek is innen jönnek | `D20` | `P9` |
| `docs/hu/installation.md` 136. / `docs/en/installation.md` 135. sor | „A kapu-scriptek is követik a projekt nyelvét” | az üzenetekre is igaz | `D20` | `P9` |
| `prompts/lang/status-keys.json` | `ui` (mindkét szelet) | az új kulcsok | `D20` | `P9` |
| `prompts/scripts/install-helper.py` | 242. sor (a kizáró lista) | az `acceptance-check.sh` kikerül | `D10` | `P2` |
| `.gitignore` | — | `tests/results/` | `D4` | `P1` |

**Nem érintett, mérve:** `README.md`, `README-HU.md` (a `tests/` szó nem szerepel; a `/as-run-tests` a termék parancsa, nem a keret tesztje); `docs/{hu,en}/platform-integration.md` és `docs/{hu,en}/model-selection.md` (a `copilot` `.github/skills/` alakját a `list20.2` már átvezette, 114–116. sor); `docs/{hu,en}/conventions.md`, `docs/{hu,en}/skills-and-agents.md` (a tesztkészlet nem települ, skill és subagent nem változik). A lezárt improve-listák régi említései a múltat rögzítik, nem íródnak át.
