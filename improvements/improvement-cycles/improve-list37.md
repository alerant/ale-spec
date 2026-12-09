# `list37` — a telepítő ismeri a gépen lévő telepítéseket: új projekt, tömeges frissítés, újratelepítés

> **Állapot:** `Specifikáció alatt` (2026-12-09) — a kérdések lezárva, a validálásra vár
> **Branch:** `improve-list37`
>
> **A cél** (a Felhasználó, 2026-12-09): *„mikor telepítünk a ./install.sh -val, akkor nézze meg hogy volt e korábbi
> alespec installáció”*; ha nem volt, a telepítés úgy indul, mint eddig; ha volt, egy kérdés: *„1. új projektbe
> installálom 2. frissítem a meglévő installációkat tömegesen (beállításokat nem módosít) 3. újra telepítem új
> beállításokkal (egy projektben)”*. A telepítő *„ne csak azt jegyezze meg, hanem az összes telepítést ahol a gépünkon
> feltelepítettük, az összes projektben. és legyen megjelölve az utolsó”*; *„Nem kell szerintem az ágenseket is
> lementeni, ezeket induláskor térképezze fel az ottani verzióval együtt”* — *„csak az útvonalakat kell eltárolja”*.
> A 2-es pontban pipálós fa (all → projekt → ágens, a verzióval és a telepítési beállításokkal, a gyakorló mód
> pirossal); a 3-as pontban egy ágens választása vagy *„nem látom a listán, megadom a projekt útvonalat”*. A
> `--training-mode` az 1-es és a 3-as pontra hat, a 2-esre nem. Kiindulás: `main` `0c974e2`.

## 1. A kör hatóköre

**Benne:**
- a `history` fájl új formája: a gépen telepített projektek útvonalainak listája, az utolsó jelölve (`L37-D1`);
- induláskor a lista felderítése: projektenként az ágensek, a verziójuk és a telepítési beállításaik a projekt saját
  `alespec-install.json`-jaiból, a törölt projektek kiírása és levétele (`L37-D2`, `L37-D3`);
- a nyitó kérdés (1 / 2 / 3), ha a lista nem üres (`L37-D4`);
- a 2-es pont: a pipálós fa, a tömeges újratelepítés a projektek saját beállításaival (`L37-D5`–`L37-D8`);
- a 3-as pont: egy ágens választása, a beállításai alapértékként; vagy előtöltés nélküli útvonal (`L37-D9`);
- a nem interaktív `--update-all` (`L37-D10`);
- az `install.ps1` ugyanígy, egy közös Python segéddel (`L37-D11`);
- tesztek (T0, bats, Pester), dokumentáció mindkét nyelven.

**Nincs benne:**
- a pluginok külön frissítése (`install-plugin.sh`): a keret újratelepítése ma is újratelepíti a regisztrált
  pluginokat (`docs/hu/upgrade.md` táblája) — ez marad;
- a gép átfésülése korábbi telepítések után (`Q2`: a lista az utolsó útvonalból indul és gyűlik);
- kiadás-kezelés (melyik verzióra frissít): a telepítő klónjának mostani állapota a forrás, mint ma.

## 2. A mért állapot (2026-12-09, `main` `0c974e2`)

### 2.1 A kör sorszáma

`python3 improvements/scripts/improvement-gate.py next-number` → `37`. Új téma, főszám.

### 2.2 A `history` fájl ma

- `install.sh:35` `HISTORY_FILE="${SCRIPT_DIR}/history"`, `install.ps1:118` ugyanígy; a `.gitignore:6` `/history`.
- Tartalma (`install.sh:122–135` `save_history`, `install.ps1:133–147` `Save-History`): `LAST_PROJECT_PATH=`,
  `LAST_PLATFORM=`, `LAST_INSTALL=` — egyetlen projekt.
- Olvasása: `install.sh:114–120` `load_last_project_path`, `install.ps1:125–131`; a célmappa-kérdés felkínálja
  (`install.sh:197–217`; a nem létező útvonalat kiírja és eldobja: `:205`).
- **Csak a kézzel beírt útvonal kerül bele:** `install.sh:43` `PATH_ASKED`, `:1585–1587` — `--path` mellett nem íródik.
  Ez szándékos: a tesztek `--path`-szal telepítenek (`improvements/framework-development.md:156`).
- Az `--uninstall` (`install.sh:996–1010`, `install.ps1:1111–1140`) a `history`-hoz nem nyúl.

### 2.3 A projekt telepítési naplója: `<platform-mappa>/alespec-install.json`

- Írja: `prompts/scripts/install-helper.py:2655–2690` `write_install_info`; `INSTALL_SCHEMA = 2` (`:2015`).
  Mezők: `version`, `base_version`, `commits_since`, `platform`, `prompt_lang`, `project_lang`, `git_provider`
  (csak ha eldőlt), `docs_base_url`, `copilot_settings` (csak Copilotnál), `training_mode` (**csak ha `true`**:
  `:2673`, `:2683`), `ci_agent` (modell + effort), `plugins`, `files` (a kiírt keretfájlok hash-sel).
- A platform → mappa: `install.sh:296–298` (`claude` → `.claude`, `cursor` → `.cursor`, `codex` → `.codex`,
  `copilot` → `.github`, `antigravity` / `antigravity-legacy` → `.agents`); a segédben `registry_rel` (`:2073`),
  az összes napló beolvasása `load_registries` (`:2078`).
- **A gyakorló mód kiolvasható** (`training_mode`; hiánya = nem gyakorló — a `list33` óta íródik).
- **Az SDD-mód és a CI-ágens nincs külön mezőben, de kiolvasható:** a `print_git_provider` (`:2741–2768`) ma is
  így teszi — centralizált, ha egy napló `files`-a `.ci/` fájlt tart; a CI-ágens a `.ci/ci-run-skill.sh`
  `CI_AGENT` sora, szabály alapú zárásnál (`none`) a `.ci/README.md`-é. Ebből: *local CI* = izolált; *remote CI
  with alespec* = centralizált + ágens; *remote CI with no alespec* = centralizált + `none`.
- **Régi típusú napló:** amelyikben nincs `files` (a 2-es séma előtti) — ebből a centralizált mód nem dönthető el.
- Egy projekt egy platformjának verziója ma is kiolvasható: `install.sh:292–310` `installed_version` (a
  platform-menü „Already installed (…)” jelölése).

### 2.4 A meglévő nyilas választó

- `install-plugin.sh:277–320` és `install-plugin.ps1:243–280`: a shell olvassa a billentyűt (`read -rsn1` /
  `[Console]::ReadKey`), a sorokat a segéd rajzolja (`install-helper.py list … --marked=<lista> --cursor <n>`,
  `:3350`). A Windows PowerShell 5.1 az üres argumentumot eldobja — ezért az egybeírt `--marked=<lista>` alak
  (`improve-list36` Napló, 2026-12-08).

### 2.5 Ütközés és visszalépés újratelepítéskor

- Az ütköző (helyben módosított) keretfájlokat a segéd sorolja fel, a shell kérdez (`install.sh:885` körül;
  `docs/hu/installation.md` *Újratelepítés: a fájllista, a módosított és az ütköző fájlok*); `--force` felülír.
- A forrás verziója: `install-helper.py:2615` `source_version` (`base_version` + `commits_since`).

### 2.6 A tesztek

- T0: `tests/lib/t0scripts.py` (a telepítő-esetek), a `tests/bats/` és a `tests/pester/` (T1, T1′) a két shellt.
- A tesztek nem írhatják a valódi repó `history`-ját (`framework-development.md:156`).

### 2.7 A dokumentáció (grep: `history`, `LAST_PROJECT_PATH`, „legutóbbi célmappa”, „újratelepít”)

Lásd a 9. szakaszt.

## 3. Döntések

- **`L37-D1` — a lista: csak útvonalak, a klón `history` fájljában** (`Q3`). A gitignore-olt `history` új formája:
  soronként egy projekt teljes útvonala, az utolsó jelölve (pl. `PROJECT=<útvonal>` és `LAST=<útvonal>`); a régi
  `LAST_PROJECT_PATH=` sor az első olvasáskor a lista első eleme lesz, utána az új forma íródik. Ágenst, verziót,
  beállítást a lista **nem** tárol.
- **`L37-D2` — felderítés induláskor** (a Felhasználó: *„térképezze fel … on-the-fly”*). Minden útvonalon a
  platform-mappák `alespec-install.json`-ja (`load_registries`): platform, verzió, nyelvek, git-szolgáltató,
  gyakorló mód (`training_mode`), SDD-mód és CI-ágens (2.3: a `.ci/` a fájllistában, a `CI_AGENT` sor). A sorban
  a telepítéskor kérdezett beállítások: gyakorló mód (**pirossal**), *local CI* / *remote CI with alespec* /
  *remote CI with no alespec*, a projekt nyelve.
- **`L37-D3` — törölt projekt.** Ha az útvonal nem létezik, vagy egyik platform-mappájában sincs
  `alespec-install.json`: a sora egyszer megjelenik (`- <útvonal>: -> deleted`), és lekerül a listáról.
- **`L37-D4` — a nyitó kérdés** (`Q11`). Ha a felderítés után a listán marad legalább egy élő projekt: kérdés
  1 / 2 / 3; egyébként a telepítés úgy indul, mint eddig. Csak terminálon; `--path` vagy terminál nélküli futás
  esetén nincs kérdés (`L37-D10`).
- **`L37-D5` — a 2-es pont fája.** Fejléc: *„Az összes ágens az összes mappában megtartja az alespec telepítési
  beállításokat. Ha ezen változtatni akarsz, válaszd az előző menüben a 3-as opciót.”* Sorai: `[x] all`; projektenként
  `[x] <teljes útvonal>`, alatta ágensenként `[x] <platform>: <verzió> (<beállítások>)`. A projekt pipája az összes
  ágensét viszi, az ágensé csak a sajátját, az `all` mindent. Vezérlés: ↑/↓ a sorokon (a kijelölt sor kiemelve),
  szóköz: pipa, Enter: indítás, Esc vagy `b`: vissza az 1/2/3 kérdésre, `q`: kilépés; alul súgósor (`Q9`).
- **`L37-D6` — a 2-es pont újratelepítése.** Minden kipipált ágensre a telepítés a projekt saját beállításaival
  (platform, nyelvek, SDD-mód, CI-ágens, git-szolgáltató, gyakorló mód — **megtartva, ahol úgy volt**), nem
  módosítható; a `--training-mode` kapcsoló a 2-es pontra nem hat. A pluginok a mai módon (a regisztráltak
  újratelepülnek).
- **`L37-D7` — régi típusú telepítés** (`Q1`). Amelyik napló régi típusú (2.3), annak a sora pipálhatatlan, mellette:
  *„régi telepítés, a beállításai nem ismertek — telepítsd újra egyszer a 3-as ponttal”*.
- **`L37-D8` — ütközés és visszalépés** (`Q4`, `Q5`). Ütköző keretfájlnál azt az ágenst kihagyja, a többit
  befejezi, a végén összesít (*„N frissítve, M kihagyva: ütközés — futtasd a 3-as ponttal”*). Ha a projekt verziója
  újabb a forrásénál: a sor jelölve (*„újabb, mint a forrás: X > Y”*), alapból nincs kipipálva.
- **`L37-D9` — a 3-as pont** (`Q6`). Ugyanaz a fa, pipák nélkül: egy **ágens** választható, és egy utolsó sor:
  *„nem látom a listán, megadom a projekt útvonalát”*. Ágensre: interaktív telepítés, minden kérdés alapértéke az
  ágens mostani beállítása, az útvonalat nem kérdezi. Az utolsó sorra: a telepítés az útvonal kérdésével indul,
  előtöltés nélkül. A `--training-mode` itt is hat (mint az 1-esben).
- **`L37-D10` — szkriptből** (`Q8`). Terminál nélkül vagy `--path`-szal minden úgy megy, mint ma, kérdés nélkül. Új
  kapcsoló: `--update-all` (`install.ps1`: `-UpdateAll`) — a 2-es pont minden élő ágensre; `--path`-szal egy
  projekt minden ágensére. A végén felsorolja, melyiket nem frissítette és miért (régi típusú, ütközés, újabb verzió).
- **`L37-D11` — egy logika, két shell** (`Q7`). A felderítés, a fa rajzolása és a lista írása az
  `install-helper.py`-ban (új alparancsok); a billentyűt a shell olvassa, mint a pluginválasztóban (2.4). Az
  `install.ps1` ugyanazt tudja.
- **`L37-D12` — minden telepítés a listára kerül** (`Q10`). A `--path`-szal indított telepítés is (a
  `PATH_ASKED` feltétel megszűnik); az `--uninstall` leveszi a listáról, ha a projektben nem marad ágens. A tesztek
  egy környezeti változóval kapcsolják ki (`ALESPEC_NO_HISTORY=1`); a tesztfuttatók ezt beállítják, és egy T0-eset
  méri, hogy a valódi `history` nem változik.

## 4. Kérdések

| # | kérdés | válasz (a Felhasználó, 2026-12-09) | hová |
|---|---|---|---|
| `Q1` | a régi telepítés, amelynek a beállításai nem olvashatók ki | pipálhatatlan sor, „telepítsd újra egyszer a 3-as ponttal” (a mérés szerint csak a fájllista nélküli napló ilyen, 2.3) | `L37-D7` |
| `Q2` | honnan induljon a lista | az utolsó útvonalból, utána gyűlik | `L37-D1` |
| `Q3` | hol legyen | a klón `history` fájlja, csak útvonalak, az utolsó jelölve | `L37-D1` |
| `Q4` | ütközés a tömeges frissítésben | kihagyja, a végén összesít | `L37-D8` |
| `Q5` | újabb verzió a projektben | jelöli, alapból nincs kipipálva | `L37-D8` |
| `Q6` | a 3-as pontban mi választható | egy ágens | `L37-D9` |
| `Q7` | Windows | közös Python segéd | `L37-D11` |
| `Q8` | szkriptből | mint ma + `--update-all`; a végén a nem frissítettek listája (régi típus) | `L37-D10` |
| `Q9` | a fa vezérlése | Esc / `b` vissza, `q` kilép, súgósor | `L37-D5` |
| `Q10` | a `--path`-szal indított telepítés a listára kerül-e | igen, minden; a tesztek kikapcsolják | `L37-D12` |
| `Q11` | mi számít korábbi telepítésnek | a listán van legalább egy élő projekt | `L37-D4` |

## 5. Végrehajtási csomagok

| # | mit | döntés |
|---|---|---|
| `P1` | `install-helper.py`: a `history` új formája (olvasás a régiből, írás, utolsó jelölése, levétel), `ALESPEC_NO_HISTORY`; a felderítés (projekt → ágensek, verzió, beállítások, régi típus, törölt, újabb verzió); alparancsok a shelleknek (a fa rajzolása a kurzorral és a pipákkal, az ágens beállításai telepítési kapcsolókként) | `L37-D1`–`D3`, `D7`, `D8`, `D11`, `D12` |
| `P2` | `install.sh`: a nyitó kérdés, a 2-es fa (billentyűk), a tömeges futás összesítéssel, a 3-as választás és az alapértékek, `--update-all`, a `history` írása minden telepítésnél és az `--uninstall`-nál | `L37-D4`–`D6`, `D8`–`D10`, `D12` |
| `P3` | `install.ps1` ugyanígy (`-UpdateAll`) | `L37-D11` |
| `P4` | tesztek: T0 (a segéd alparancsai, a `history` átalakítása, a felderítés fixture-projekteken, a valódi `history` érintetlen), bats és Pester (a menü, `--update-all`); a tesztfuttatók `ALESPEC_NO_HISTORY=1` | `L37-D12` |
| `P5` | dokumentáció (9. szakasz), `ale-spec-directory-structure.md`, `framework-development.md:156` | — |

## 6. Elfogadási próbák

- `E1` — régi `history` (`LAST_PROJECT_PATH=`) → az első futás után új formában, ugyanazzal az útvonallal, utolsóként jelölve.
- `E2` — két fixture-projekt (egyikben két platform, egyik gyakorló, egyik centralizált + `none`) és egy törölt útvonal →
  a fa sorai a verzióval és a beállításokkal; a törölt egyszer `deleted`, a következő futáson már nincs.
- `E3` — fájllista nélküli napló → a sor pipálhatatlan, a szöveggel; `--update-all` a végén felsorolja.
- `E4` — `--update-all` → minden élő ágens a saját beállításaival újratelepül (a napló beállításai változatlanok,
  a gyakorló mód megmarad); a `--training-mode` kapcsoló nem változtat rajta.
- `E5` — ütköző keretfájl az egyik projektben → az kimarad, a többi frissül, az összesítés kiírja.
- `E6` — a forrásnál újabb verziójú projekt → jelölve, alapból nincs kipipálva.
- `E7` — a 3-as pont ágenssel → a kérdések alapértékei az ágens beállításai, útvonal-kérdés nélkül; „megadom az
  útvonalat” → üres útvonal-kérdés.
- `E8` — `--path`-szal indított telepítés a listára kerül; `ALESPEC_NO_HISTORY=1` mellett nem; az `--uninstall`
  az utolsó ágens után leveszi.
- `E9` — üres lista (vagy csak törölt) → nincs nyitó kérdés, a telepítés a mai módon.
- `E10` — `install.ps1` ugyanezekre (Pester); a T0 végén a valódi `history` változatlan.

### 6.1 Tesztelés

Token nélküli záró teszt: a kör a telepítőt és a segédet érinti (shell + Python), modellhívás nincs benne, ezért
`type: auto` (T0 + T1 + T1′). Felmentett kihagyás nincs.

```framework-test
type: auto
skip_exemptions: []
```

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list37.md`
kimenete (2026-12-09): rétegek T0, T1, T1′; mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv ×
(izolált + 5 CI-ágens) = 144; 1111 eset; becsült idő 15,6 perc.

## 7. Napló

- 2026-12-09 — Felvétel: a cél és a döntések a Felhasználóval egyeztetve (`Q1`–`Q11`, egyenként); a mérés
  szerint a gyakorló mód már a naplóban van, az SDD-mód és a CI-ágens a `.ci/` fájlokból kiolvasható, így új
  naplómező nem kell (2.3).

## 8. Végrehajtási utasítás

- Sorrend: `P1` → `P2` → `P3` → `P4` → `P5`; csomagonként egy commit (`feat|fix|docs: improve-list37 Pk — …`).
- A `P2` és a `P3` a `P1` alparancsaira épül; a `P4` T0-esetei a `P1` commitjával együtt is jöhetnek.
- Élő próba (a Felhasználó gépén, interaktív terminál) a `P3` után: a fa billentyűi Linuxon és Windowson.
- Megállás: ha a felderítés egy valódi projektben a mérttől eltérő naplót talál (pl. más séma), a Felhasználó dönt.

## 9. Dokumentáció

Mérve (`grep -rn` a `history`, `LAST_PROJECT_PATH`, „legutóbbi célmappa” / „most recent target folder”, „újratelepít” /
„reinstall” szavakra a `docs/hu`, `docs/en`, a `README.md` / `README-HU.md`, az `ale-spec-directory-structure.md`, a
`framework-development.md` és a meta-prompt fájljaiban):

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/installation.md`, `docs/en/installation.md` | *Telepítés lépései* (`:32`, „a legutóbbi célmappa automatikusan fel van kínálva”) | a nyitó kérdés (1/2/3), a 2-es fa, a 3-as választás; a lista tartalma | `L37-D1`, `D4`–`D9` |
| `docs/hu/installation.md`, `docs/en/installation.md` | *A telepített verzió: `alespec-install.json`* | a felderítés ebből olvas; a régi típusú napló | `L37-D2`, `D7` |
| `docs/hu/upgrade.md`, `docs/en/upgrade.md` | *Mit szeretnél?* táblája | új sorok: „minden telepítést frissíteni a gépen” (`./install.sh`, 2-es pont, vagy `--update-all`), „egy projektet új beállításokkal” (3-as pont) | `L37-D6`, `D9`, `D10` |
| `docs/hu/troubleshooting.md`, `docs/en/troubleshooting.md` | — | egy sor: „a projekt nincs a listán” → 3-as pont, megadom az útvonalat; „régi telepítés” → 3-as pont | `L37-D7`, `D9` |
| `ale-spec-directory-structure.md` | `:30` `history` sor | az új forma (útvonalak, utolsó jelölve), `ALESPEC_NO_HISTORY` | `L37-D1`, `D12` |
| `improvements/framework-development.md` | `:156` (*The tests do not write into the real repo*) | a `--path` már ír; a tesztek `ALESPEC_NO_HISTORY=1`-gyel | `L37-D12` |
| `README.md`, `README-HU.md` | — | nem érintett (mérve: a telepítés parancsa nem változik) | — |
| `improvements/meta-improve-prompts.md` | — | nem érintett (mérve: a `history`-t nem írja le) | — |
| `docs/{hu,en}/centralized-ci.md`, `plugins.md` | — | nem érintett (mérve: a „history” / „legutóbbi” találatok a git-előzményre és a plugin-példányra vonatkoznak) | — |
