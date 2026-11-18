# `list25` — A telepítő angolul beszél

> **Állapot:** `Specifikáció alatt` (2026-11-18) — felvéve a 12-es brainstormból; a kérdések lezárva
> **Branch:** `improve-list25`
>
> **A cél** (a Felhasználó, 2026-11-18): *„Az ale-spec install scripteket szeretném angolosítani.”* A
> beszélgetés (`improvements/brainstorm/12-install-angolositas.md`, lezárva) a hatókört így szűkítette: *„1-es,
> csak angol felület”*, *„1-es, a megjegyzések maradnak magyarok”*, *„1-es”* (`[y/N]`, a régi `i`/`igen` is
> igen), *„a fejlesztői telepítő maradjon ki”*, *„1-es, kimenet-alapú őr”*. A kör a `main` `32b1ac7`-ról
> (`v3.2.0+2`) indul; a brainstorm tényeit a felvétel újramérte (2. szakasz), az eltéréseket ott jelöli.

## 1. A kör hatóköre

**Benne van:**

- a termék telepítője — `install.sh`, `install.ps1`, `prompts/scripts/install-helper.py` — minden, a
  felhasználónak szóló kiírása angolra: az üdvözlés, a lépések, a menük, a kérdések, a figyelmeztetések, a
  hibaüzenetek, a `--help` / `-Help`, a záró összefoglaló, a helper konzolra írt sorai (`HIBA:` / `Error:`
  jelölővel együtt), és a repó gyökerébe írt `history` fájl fejléce (`L25-D1`);
- az igen/nem kérdések `[y/N]` alakra; a `y`/`yes` mellett a régi `i`/`igen` is igent jelent (`L25-D3`);
- a T1 (`tests/bats/install.bats`) és a T1′ (`tests/pester/install.Tests.ps1`) elvárt szövegei és `# @case …
  errors="…"` sorai az új üzenetekhez;
- kimenet-alapú őr: a T1 és a T1′ minden **telepítő-futás** kimenetén magyar ékezetes betűt keres (`L25-D5`);
- a dokumentáció, amely a telepítő kimenetét idézi, mindkét nyelven (9. szakasz).

**Nincs benne:**

- a kódmegjegyzések és a docstringek — magyarok maradnak, mint a termék többi scriptjében (`L25-D2`);
- kétnyelvű felület, nyelvválasztó kapcsoló (`L25-D1`);
- a fejlesztői telepítő, `improvements/install.sh` (`L25-D4`);
- a telepített tartalom (skillek, ágensek, `.alespec-*` README-k, scriptek) nyelve — azt továbbra is a
  projekt nyelve dönti el; a telepített scriptek kimenete sem változik — az `alespec-version.py` egy elhagyható
  paramétert kap, de a projektben az `/as-version` kimenete ugyanaz marad (`L25-D8`);
- a helper és a telepítő közti gépi `PLAN …` sor (`L25-D6`) — ASCII, nem a felhasználónak szól.

## 2. A mért állapot (2026-11-18, `main` `32b1ac7`)

### 2.1 A magyar szöveg mennyisége

`grep -cP '[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]'`, megjegyzés-sor = `^\s*#`:

| fájl | ékezetes sor | ebből megjegyzés | kódsor |
|---|---|---|---|
| `install.sh` (1195 sor) | 374 | 133 | 241 |
| `install.ps1` (1246 sor, UTF-8 BOM) | 304 | 132 | 172 |
| `prompts/scripts/install-helper.py` (2806 sor) | 783 | 434 | 349 |
| `tests/bats/install.bats` | 253 | 80 | 173 |
| `tests/pester/install.Tests.ps1` | 198 | 49 | 149 |

A három telepítőfájl kódsoraiban **193 különböző**, legalább 12 karakteres, ékezetes idézett szöveg áll (Python-
mérés: `"…"` a nem-megjegyzés sorokban, a változó-behelyettesítés előtti részig). A Python kódsorai között a
docstringek is ott vannak — ezek `L25-D2` szerint maradnak. Az ékezet nélküli magyar szót (`hiba`, `igen`) ez a
mérés nem fogja meg.

### 2.2 A felület ma

- Mindig magyar, a két nyelvi választástól függetlenül: `install.sh:158` „Üdvözöllek az AleSpec telepítőben!”,
  `:170` „1. lépés: Projekt mappa”, `:209` „Kérlek adj meg egy útvonalat.”, `:221` „Nem telepítheted az
  AleSpec-et önmagába!”; a `usage()` `:969`-től (41 ékezetes sor), az `install.ps1` `Show-Usage` `:1066`-tól;
  a `history` fejléce `install.sh:111–112`. *(A brainstorm `:107`, `:118`, `:153` sorszámai egy szűrt `grep`
  sorszámai voltak — itt a valódiak.)*
- **Próba-telepítés** (`./install.sh --platform claude --prompt-lang en --project-lang en --path <tmp> --force
  --sdd-mode isolated`, `NO_COLOR=1`; a scratchpad nem volt elérhető, egy `mktemp -d` mappában, utána törölve):
  `exit 0`, 67 sor, **21 ékezetes sor** — „v1.2 · Telepítő”, „3. lépés: Telepítés”, „🎉 Telepítés kész!”,
  „Prompt nyelve: English (amit az ágens olvas)”, „Mindkét nyelv bedrótozódott…”, a telepített fa magyarázatai.
- **Három sor ma a projekt nyelvét követi** (ugyanez `--prompt-lang hu --project-lang hu`-val, a két kimenet
  `diff`-je): a `.alespec-*/README.md: created|létrehozva / refreshed|frissítve` sorok
  (`install-helper.py:2456–2458`), a `.alespec-hooks/sandbox.sh: skeleton created | váz létrehozva`
  (`:2530`, `status-keys.json` `ui.hook_created`), és a verzió-sor (`:2365`, `alespec-version.py` `format_line`,
  `:117–122`, a `TEXT` tábla `:42–50`: „telepítve … projekt” / „installed … project”). A verzió-sor a
  telepítőben **ugyanaz**, amit a projektben az `/as-version` kiír (a docstring: *„ezt írja ki az
  `as-version`, a telepítő és a stamp”*). Ezt a brainstorm nem látta — `Q1`.
- A `Nyelvek — prompt: EN, projekt: EN` sor (`:2728`) csak nem `hu-hu` párnál jelenik meg, és mindig magyar.
- A helper hibajelölője vegyes: `HIBA:` (`:502`, `:572`) és `Error: a {field}.model\` értéke…` (`:317–330`).
- Az `install-helper.py` a célprojektbe nem települ (`ale-spec-directory-structure.md:139`); az
  `alespec-version.py` igen.

### 2.3 Az igen/nem kérdések

- `install.sh`: `:314` „Biztosan a régi változat kell? [i/N]”, az elfogadás `i|igen)` a `:317`, `:692`,
  `:741`, `:817` sorban.
- `install.ps1`: `:376`/`:378` (`-eq "i" -or -eq "igen"`), `:792` (`-in @("i", "igen")`), `:834–835`, `:910–911`
  (`switch` `"i"` / `"igen"` ágak).
- **A T1′ beírja az `i`-t** — a brainstorm „a tesztek nem táplálnak be `i`-t” állítása nem igaz:
  `install.Tests.ps1:464`, `:530`, `:863` (`Invoke-Install -Stdin @(…, 'i')`). A bats-ban nincs ilyen
  (`grep` a `printf` bemenetekre).

### 2.4 A tesztek és a telepítő szövege

- **T0/completeness**: a `tests/lib/catalog.py` az `install.sh` `error "…"` (`:12`) és az `install.ps1`
  `Write-Err(or) "…"` (`:14`) üzeneteit a forrásból olvassa, és mindegyikhez egy `# @case … errors="…"`
  sort kér a bats-ban és a Pesterben (`:51–75`). 85 `@case` sor fájlonként. Egy lefordított hibaüzenet tehát
  a `@case` sort is magával viszi — különben a T0 piros.
- **T1**: 115 `run`; ebből 71 `run "$INSTALL"`, 24 `run bash -c "printf … | '$INSTALL'"`, a maradék a
  telepített CI-scripteket hívja (`.ci/ci-status.sh`, `.ci/ci-run-skill.sh`, `:515–550`) — **azok kimenete a
  projekt nyelvét követi, ezért az őr nem nézheti őket**. A közös előkészítés `tests/bats/helpers.bash`
  `setup()` (`:5`); a bash 3.2-es futás már ma is egy csomagoló scriptet tesz az `$INSTALL` helyére (`:13–18`).
  `teardown` nincs.
- **T1′**: minden telepítő-futás az `Invoke-Install` függvényen megy át (`install.Tests.ps1:40–55`; az
  `$script:INSTALL` máshol nem fut, `:85`, `:682` csak beállítja); 155 hívás.
- **T1′ egyezés**: a `.ps1` és a `.sh` bájtra azonos fát ad (`framework-development.md` 6.1) — a kimenet
  szövege ebben nem szerepel.
- **Referencia-jegyzék**: a `tests/golden/manifest.txt` a telepített fájlok hash-e; a telepítő kimenete és a
  `history` nincs benne (`grep -ci 'history\|stdout'` = 0). A telepített tartalom ebben a körben nem változik
  — kivéve, ha a `Q1` az `alespec-version.py`-t érinti (az telepített script).
- **T0/static/shell-compat**: a `.ps1` ASCII vagy BOM-os — a mai fájl BOM-os (`efbbbf`); az angol szöveg ezen
  nem ront.

### 2.5 Gépi szerződések a kimenetben

- A helper `--plan` összesítő sora: `PLAN legacy=… modified=… …` (`install-helper.py:2085`, `:2181`, `:2194`,
  `:2230`); az `install.sh` `plan_value`-val (`:575–684`), az `install.ps1` `-like "PLAN *"`-gal (`:666`)
  olvassa. ASCII, angol kulcsok.
- Más script nem olvassa a telepítő szövegét (`grep` a jellegzetes üzenetekre a `prompts/` `.sh`/`.py`/`.yml`
  fájljaiban: nincs találat a helperen kívül).

### 2.6 A dokumentáció, amely a kimenetet idézi

`grep` a jellegzetes kimenetekre (`[i/N]`, `(ajánlott)`, „vagy újabb”, „A Python nem található”, „Ütköző
fájlok”, „Nincs mit eltávolítani”, `Projekt: …` …) a `docs/`, a nyitólapok, az
`ale-spec-directory-structure.md`, a `framework-development.md` és a meta-prompt fájljaiban:

- `docs/en/installation.md:27` (a két Python-hiba magyarul, zárójeles fordítással), `:33` (a két Antigravity-
  menüsor magyarul, „the installer speaks Hungarian”, `(ajánlott)`, `[i/N]`);
- `docs/en/upgrade.md:30–32`, `:34`, `:35`, `:37` (a telepítő üzenetei magyarul, zárójeles fordítással);
- `docs/hu/installation.md:27`, `:33`, `:98` (`Projekt: …`); `docs/hu/upgrade.md:30–32`, `:34`, `:35`, `:37`;
- `docs/hu/platform-integration.md:65–66` (a menüsorok neve magyarul; az en párja már angol, `:65–66`);
- **nem érintett, mérve** (a kulcsszó más jelentésben): `docs/hu/centralized-ci.md:190`,
  `docs/hu/cycle-artifacts.md:211`, `docs/hu/troubleshooting.md:47`, `docs/hu/platform-integration.md:11`
  (a platform verziója, nem menüsor — `(következtetés)`, a végrehajtás döntse el az en párral együtt);
  `docs/hu/upgrade.md:36` (az `/as-version --verify` sora — telepített script, a projekt nyelvén);
  a meta-prompt `:427` (lezárt kör összefoglalója).

## 3. Döntések

- **L25-D1 — A telepítő csak angolul beszél** (brainstorm `D1`). Az `install.sh`, az `install.ps1` és az
  `install-helper.py` minden felhasználónak szóló kiírása, kérdése, hibaüzenete és súgója angol, a két nyelvi
  választástól függetlenül; kétnyelvű felület és nyelvválasztó nincs. A `history` fejléce (`install.sh:111–112`
  és az `.ps1` párja) is angol. A nyelvi címkék: `English` / `Hungarian` (ma `Magyar`). A helper hibajelölője
  egységesen `Error:` / `Warning:`. A szöveg a keretet nem ismerő fejlesztőnek szól, természetes angolsággal —
  a `docs/en` már meglévő fordításai (pl. `upgrade.md:30–37` zárójelei) kiindulásnak jók, de nem kötelezőek.
- **L25-D2 — A kódmegjegyzések és a docstringek magyarok maradnak** (brainstorm `D2`; a `prompts/scripts/` 54
  scriptjéből 50 magyar megjegyzésű). A Python `argparse` súgói és a felhasználónak kiírt docstringek nem
  megjegyzések — ha egy docstring a kimenetre kerül (pl. `--help`), az `L25-D1` alá esik.
- **L25-D3 — `[y/N]`, a régi `i`/`igen` csendben igen** (brainstorm `D3`). A kérdés `[y/N]`, az elfogadás
  `y|yes|i|igen` (kis- és nagybetű a mai viselkedés szerint), mind a 8 helyen (2.3). A T1′ három `'i'` bemenete
  `'y'`-ra vált, és egy eset a régi `'i'`-t is megtartja (a visszafelé kompatibilitás próbája) — a bats-ban
  ugyanez az eset a párja azonos azonosítóval.
- **L25-D4 — Az `improvements/install.sh` nincs a hatókörben** (brainstorm `D4`; a fejlesztői eszköztár
  egynyelvű magyar, `framework-development.md:3`).
- **L25-D5 — Kimenet-alapú őr a T1-ben és a T1′-ben** (brainstorm `D5`). Csak a telepítő futásait nézi, a
  telepített CI-scriptekét nem (2.4):
  - **T1:** a `helpers.bash` `setup()`-ja az `$INSTALL` helyére egy csomagolót tesz (a bash 3.2-es csomagoló
    láncolva marad), amely a telepítő teljes kimenetét — stdout és stderr — egy, a teszt ideiglenes mappájában
    lévő naplóba is hozzáfűzi, a kilépő kódot és a bemenetet változatlanul továbbadva; egy új `teardown()` a
    naplóban magyar ékezetes betűt keres (`[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]`), és találatnál a sorral együtt bukik. Így a
    95 telepítő-hívás egyike sem változik.
  - **T1′:** az `Invoke-Install` ugyanezt a mintát nézi a kimeneten (`$out`), és találatnál bukik.
  - A színkódok kiszűrve; a vizsgált minta a 18 ékezetes betű — az ékezet nélküli magyar szót az őr nem fogja
    meg (elfogadott korlát, brainstorm `A4`).
  - **Kivétel nincs** — a felhasználó adta útvonal sem tartalmaz ékezetet a tesztekben; ha egy jövőbeli eset
    ékezetes útvonalat próbál, az őr kivétele abban a csomagban, indokkal kerül be.
- **L25-D6 — A gépi `PLAN …` sor nem változik** (2.5): a kulcsai és az alakja maradnak, mert két telepítő
  olvassa; ez nem felület.
- **L25-D7 — A doksi a valódi, angol kimenetet idézi, mindkét nyelven.** A `docs/en` a magyar idézetek és a
  zárójeles fordítások helyett az angol üzenetet idézi; a `docs/hu` az angol üzenetet idézi szó szerint (a
  felhasználó ezt látja a képernyőn), a magyarázó szöveg magyar marad; a „the installer speaks Hungarian”
  félmondat törlődik. A végrehajtás a doksi-idézetet a futó telepítő kimenetéből veszi, nem emlékezetből.
- **L25-D8 — A három, ma a projekt nyelvét követő sor a telepítőben mindig angol** (`Q1` (a), a Felhasználó,
  2026-11-18: *„1-es, mindig angol”*; mérés: 2.2):
  - a `.alespec-*/README.md` állapot-sora (`install-helper.py:2456–2458`): mindig `created` / `refreshed`;
  - a `sandbox.sh` váz-sora (`:2530`): a helper az angol kulcsot olvassa (`status-keys.json` `en` → `ui.hook_created`),
    a projekt nyelvétől függetlenül; a nyelvi tábla nem változik;
  - a verzió-sor (`:2365`): az `alespec-version.py` `format_line(info, lang=None)` (`:117`) egy elhagyható
    `lang` paramétert kap — `None` esetén a mai viselkedés (`info["project_lang"]`), a helper `lang="en"`-nel hívja;
    a sor címkéje `ale-spec version:`. A script négy saját hívása (`:229`, `:260`, `:263`, `:265`) változatlan,
    így az `/as-version` és a stamp a projekt nyelvén marad (`grep -n format_line prompts/scripts/*.py`: más hívó nincs).
  - Az őr (`L25-D5`) kivétel nélkül fut.

## 4. Kérdések

| kérdés | lehetőségek | állapot |
|---|---|---|
| ~~`Q1` — a három, ma a projekt nyelvét követő kimeneti sor (a `.alespec-*/README.md` állapota, a `sandbox.sh` váza, a verzió-sor)~~ | (a) a telepítőben mindig angol: a helper a README- és a váz-sort angolul írja, az `alespec-version.py` `format_line`-ja egy elhagyható `lang` paramétert kap, a helper `en`-nel hívja (az `/as-version` a projektben változatlan) · (b) a projekt nyelvét követik tovább, az őr ezt a három sort kivételként kezeli · (c) a verzió-sor a projekt nyelvén marad (az `/as-version`-nel azonos), a másik kettő angol | **lezárva (2026-11-18): (a)** — *„1-es, mindig angol”* (`L25-D8`, P3) |

## 5. Végrehajtási csomagok

- **P1** — `install.sh` (`L25-D1`, `D3`, `D6`): minden kiírás, kérdés, `warn`/`error`/`success`/`step` szöveg, a
  `usage()`, a `history` fejléce, a `lang_label` angolra; a 4 igen/nem kérdés `[y/N]`, az elfogadás
  `y|yes|i|igen`; a megjegyzések nem változnak. `tests/bats/install.bats`: az `assert_output_has` szövegek és a
  `# @case … errors="…"` sorok az új üzenetekre; a tesztnevek (`@test "T1-…"`) magyar része maradhat (a teszt
  neve nem kimenet) — egy új eset (`T1-<következő>`) a régi `i` elfogadására.
- **P2** — `install.ps1` (`L25-D1`, `D3`, `D6`): ugyanez a `.ps1`-ben (a `Show-Usage`, a `Write-*` szövegek, a 4
  igen/nem hely); a fájl BOM-os marad. `tests/pester/install.Tests.ps1`: a szövegek, a `@case` sorok, a `:464`,
  `:530`, `:863` bemenete `'y'`, és a P1 új esetének párja azonos azonosítóval.
- **P3** — `prompts/scripts/install-helper.py` (`L25-D1`, `D2`, `D6`, `Q1`): a konzolra írt sorok (`print`, a
  `HIBA:` / `Error:` jelölők, a `Nyelvek — …` sor, az `AFTER_INSTALL` sorai, a telepített fa magyarázatai, ha
  a helperből jönnek) angolra; a `PLAN …` sor érintetlen; a három projekt-nyelvű sor `L25-D8` szerint.
  `prompts/scripts/alespec-version.py`: a `format_line` elhagyható `lang` paramétere (a megjegyzés magyar).
  T0-eset (`tests/lib/t0scripts.py`, az `alespec-version` meglévő esetei mellé): egy `hu` projektű
  `alespec-install.json`-ra a `format_line(info)` a mai magyar sort, a `format_line(info, lang="en")` az angolt
  adja — az eset előbb, a változás nélkül piros (`framework-development.md` 6.7).
- **P4** — az őr (`L25-D5`): a `helpers.bash` csomagolója és `teardown()`-ja, az `Invoke-Install` ellenőrzése.
  Előbb egy negatív próba: egy ideiglenesen visszaírt magyar üzenettel a T1 és a T1′ piros (a Naplóba), utána
  visszaállítva zöld; a próba nem kerül commitba.
- **P5** — dokumentáció (`L25-D7`): a 9. szakasz sorai mindkét nyelven; a meta-prompt „A promptok aktuális
  állapota” szakasza egy összefoglaló bekezdéssel; a `framework-development.md` 6.1 T1/T1′ sora és 6.7 („új
  telepítő-kapcsoló vagy hibaüzenet”) egy félmondattal az őrről.

## 6. Elfogadási próbák

- **E1** — Egy próba-telepítés mind a négy nyelvpáron (`./install.sh --platform claude --prompt-lang <hu|en>
  --project-lang <hu|en> --path <scratch> --force --sdd-mode isolated`, `NO_COLOR=1`) kimenetében nincs
  `[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]` (`grep -cP` = 0); ugyanez `--uninstall`-lal és `--help`-pel. A `pwsh`-ra ugyanez a
  T1′ konténerében (`-Help`, egy telepítés).
- **E2** — A három fájl nem-megjegyzés soraiban a megmaradt ékezetes sorok mind docstringek vagy sorvégi
  megjegyzések (`L25-D2`): a végrehajtás a `grep -nP` listáját a Naplóba írja, soronként minősítve
  („docstring” / „sorvégi megjegyzés”), kimeneti szöveg nem maradhat köztük.
- **E3** — `grep -nE 'i\|igen|"igen"' install.sh install.ps1` mind a 8 helyen `y`/`yes` mellett áll; a kérdés
  szövegében `[y/N]` (`grep -c '\[i/'` = 0 mindkét fájlban); a régi `i` elfogadását egy T1 és egy T1′ eset méri.
- **E4** — Az őr fog: a P4 negatív próbája a T1-ben és a T1′-ben piros, visszaállítva zöld (a Napló két sora).
- **E5** — A T0/completeness zöld (minden lefordított hibaüzenetnek van `@case` sora mindkét tesztkészletben).
- **E6** — A referencia-jegyzékben (`--level 0 --accept`) csak a telepített `alespec-version.py` hash-e változik,
  minden kombinációban; más eltérés nincs — az `accept.md` és a Napló ezt nevezi meg. A projektben az
  `alespec-version.py` kimenete egy `hu` projekten a kör előtt és után bájtra azonos (E1 próba-telepítésén).
- **E7** — A gépi `PLAN …` sor bájtra azonos (`install-helper.py … --plan` kimenete a kör előtt és után ugyanarra a
  projektre).
- **E8** — Doksi-söprés: `grep -rnE 'speaks Hungarian|\[i/N\]|vagy újabb\)|\(ajánlott\)|Nincs mit
  eltávolítani|Ütköző fájlok|Régi telepítés \(nincs|A Python nem található' docs README.md README-HU.md` —
  csak a 2.6-ban „nem érintett”-ként mért sorok maradnak; `docs-tree-check.py`, `lang-parity-check.py` (+
  `--strict`), `product-text-check.py --check`, `improvement-status.py --check` zöld.

### 6.1 Tesztelés

A kör a két telepítőt és a helpert írja át, és a T1/T1′ közös előkészítését bővíti egy őrrel. A telepítők
minden ágát és hibaüzenetét a T1 és a T1′ méri (a `T0/completeness` ezt halmazként őrzi), a telepített fát
minden platformon és nyelvpáron a T0 — ez a kör minden változását lefedi, token nélkül. A végigfutás a
telepítőt egyszer, nem interaktívan hívja, és a skillek viselkedését méri — erre a körre nem ad bizonyítékot,
és a Felhasználó nem kérte. Felmentett skip nincs.

```framework-test
type: auto
skip_exemptions: []
```

A `type: e2e` csak a Felhasználó kérésére: a végigfutás tokenbe kerül (legfeljebb 2 USD, ~20
perc), ezért a kör alapból a tokenmentes rétegekkel zár.

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list25.md`
kimenete (2026-11-18):

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list25.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 756; becsült idő: 263.1 perc
  ⚠ a becslés meghaladja a 60 percet — a futás a határidőnél leáll
```

A becslés ezen a gépen **korábbi futásidők nélkül** készült: a `tests/results/` (és benne a
`case-times.json`) nem létezik, a futtató az alapértékekkel számol. A `list24.4` ugyanilyen terve 738 esettel
9,2 percet becsült mért időkkel (`framework-development.md` 6.4: T0 ~7, T1 ~1,5, T1′ ~5 perc). A végrehajtás
első csomag-szintű futása (`--level 1`) után a becslés újra kérhető; ha mért időkkel is 60 perc fölött marad,
állj meg (8. szakasz).

## 7. Napló

| dátum | esemény |
|---|---|
| 2026-11-18 | felvéve a `improvements/brainstorm/12-install-angolositas.md`-ből (`D1`–`D5`); a tények újramérve a `main` `32b1ac7`-on. Eltérés a brainstormtól: a sorszámok (szűrt `grep`), a T1′ `'i'` bemenetei (2.3), a három projekt-nyelvű sor (2.2 → `Q1`), a `T0/completeness` kötése (2.4), a gépi `PLAN` sor (2.5). |
| 2026-11-18 | **Az állapot-tábla és a helyi ágak.** Ebben a klónban (és az `origin`-on) a `list20.1`–`list24.4` 14 beolvasztott ága nem létezik, ezért az `improvement-status.py` a merge- és a release-oszlopukat `—`-ra írta volna (`FIGYELMEZTETÉS: … az ág / commit nem található`). A helyi ág-hivatkozások visszaállítva a `main` merge-commitjainak második szülőjére (`git branch -f improve-listNN <merge>^2`; a `list20.1` a `0b3dac1`-re, a `list20.2` merge-ében, `a0b21d4`, olvadt be) — a tábla így a `main`-hez képest csak a `list25` sorával bővül. A script ezen nem változott. |
| 2026-11-18 | **A `list25` „kezdet” oszlopa 2026-10-13** — nem e kör dátuma: egy korábbi, félbehagyott `improve-list25.md` tervezet (GitHub Projects board, `9e9652e`) a `list24` felvételekor törlődött (`addecad`, `improve-list24.md:207`), és az `improvement-status.py` `git log --follow --diff-filter=A` hívása (`:197`) a legelső létrehozó commitot adja. A tábla generált, kézzel nem javítjuk; a script hibája egy külön hibajavító kör tárgya lehet (`/asdev-report-bug`), e kör hatókörén kívül. |
| 2026-11-18 | `Q1` lezárva: (a) — a három projekt-nyelvű sor a telepítőben mindig angol (`L25-D8`); a P3 az `alespec-version.py`-t és egy T0-esetet is visz; az E6 pontosítva. |

## 8. Végrehajtási utasítás

1. `can-implement` kapu; a sorrend **P3 → P1 → P2 → P4 → P5** (a helper előbb, mert a kimenete mindkét
   telepítő futásában megjelenik; az őr a fordítás után, amikor zöld lehet).
2. Csomagonként egy commit (`feat: improve-list25 Pk — <félmondat>`), benne a 9. szakasz csomaghoz tartozó
   doksi-sorai, mindkét nyelven; commit előtt a kötelező ellenőrzések (`framework-development.md` 1.) és a
   csomag tokenmentes szintje: P1 után `--type auto --level 1`, P2 után `--level 1p`, P3 és P4 után a teljes
   `--type auto`.
3. A P1 és a P2 a `@case` sorokat ugyanabban a commitban viszi, mint az üzenetet (különben a T0 piros).
4. A P4 negatív próbája (E4) a Naplóba, commit nélkül.
5. A kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list25.md`;
   a futás azonosítója a Naplóba; piros futással nincs zárás.
6. **Megállás:** ha egy üzenet fordítása egy gépi szerződést érintene (egy script vagy CI a szövegét olvassa —
   a 2.5 mérése szerint nincs ilyen), vagy ha a `format_line`-nak a mérésen túl más hívója is van: állj meg és
   kérdezz.

## 9. Dokumentáció

Mérés (2026-11-18): a 2.6 `grep`-je a `docs/hu`, `docs/en`, `README.md`, `README-HU.md`,
`ale-spec-directory-structure.md`, `improvements/framework-development.md` és `improvements/meta-improve-prompts.md`
fájlokon; és egy Python-mérés: a telepítő 193 ékezetes üzenetének szó szerinti előfordulása ugyanezekben
(találat: `docs/{hu,en}/installation.md:27`, `docs/{hu,en}/upgrade.md:30–32`, `docs/hu/installation.md:98`,
`docs/hu/platform-integration.md:66`).

| oldal | szakasz | változás | döntés | csomag |
|---|---|---|---|---|
| `docs/en/installation.md` | a lépések: Python-előfeltétel (`:27`), a platform-menü (`:33`) | a magyar idézetek és a zárójeles fordítások helyett az angol üzenetek; „the installer speaks Hungarian” törölve; `(ajánlott)` → az angol jelölés; `[i/N]` → `[y/N]` | `L25-D1`, `D3`, `D7` | P5 |
| `docs/hu/installation.md` | ugyanott (`:27`, `:33`); a régi telepítés (`:98`, `Projekt: …`) | az idézett kimenet angolul, a magyarázat magyar | `L25-D1`, `D3`, `D7` | P5 |
| `docs/en/upgrade.md` | a telepítő üzeneteinek táblája (`:30–32`, `:34`, `:35`, `:37`) | az első oszlop az angol üzenet, a zárójeles fordítás nélkül | `L25-D1`, `D7` | P5 |
| `docs/hu/upgrade.md` | ugyanaz a tábla (`:30–32`, `:34`, `:35`, `:37`) | az első oszlop az angol üzenet; a `:36` (`/as-version --verify`) nem változik | `L25-D1`, `D7` | P5 |
| `docs/hu/platform-integration.md` | a menüsorok táblája (`:65–66`) | a „Sor” oszlop az angol menüsort idézi (az en pár `:65–66` már az) | `L25-D7` | P5 |
| `docs/{hu,en}/platform-integration.md` | a platform-tábla (`:11`) | nem menüsor — ha a végrehajtás menü-idézetnek méri, mint a `:65`; különben nem változik | `L25-D7` | P5 |
| `improvements/framework-development.md` | 6.1 (a T1/T1′ sora), 6.7 („új telepítő-kapcsoló vagy hibaüzenet”) | egy félmondat: a telepítő kimenete angol, az őr a T1/T1′-ben minden telepítő-futáson magyar ékezetet keres | `L25-D5` | P5 |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” | a kör összefoglaló bekezdése; az `install-helper.py` bekezdése (a scriptek táblája) egy félmondattal: a konzol-kimenet angol | `L25-D1`, `D5` | P5 |
| `README.md`, `README-HU.md` | — | nem érintett, mérve (a telepítő kimenetét nem idézik) | — | — |
| `ale-spec-directory-structure.md` | — | nem érintett, mérve (`:27`, `:139`, `:143` a telepítő szerepét írja le, a nyelvét nem) | — | — |
| `docs/hu/centralized-ci.md:190`, `cycle-artifacts.md:211`, `troubleshooting.md:47` | — | nem érintett, mérve (a kulcsszó más jelentésben) | — | — |
