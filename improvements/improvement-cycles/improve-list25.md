# `list25` — A telepítő angolul beszél

> **Állapot:** `Master merge kész` (2026-11-19) — a telepítő angolul beszél; beolvasztva a `main`-be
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
- a három betűs választó angol betűkre (`[s/a]`, `[o/k/a]`, `[o/k]`), a régi betűk csendben elfogadva (`L25-D9`);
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
  paramétert kap (a `format_line` és a `head_of`), de a projektben az `/as-version` kimenete ugyanaz marad (`L25-D8`);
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
- A helper hibajelölője vegyes: `HIBA:` (`:502`, `:572`), `FIGYELEM:` (`:463`, `:574`, `:720`, `:2669`, `:2753`) és
  `Error: a {field}.model\` értéke…` (`:317–330`), `Error: a --docs-base-url nem http(s) URL` (`:2613`).
- **Ékezet nélküli magyar kimenet** (validálás #5; az ékezet-mérés és az őr nem látja): az `install.ps1`
  `Show-Usage` súgója (`:1066–1124`, „AleSpec telepito”, „Hasznalat:”), a `.ps1` `history` fejléce (`:122–123`),
  `Write-Warn` `:132`, `Write-Error` `:1140` („A megadott celprojekt nem letezik”), a „Projekt mappa: ” kérdés
  (`install.sh:194`, `install.ps1:240`).
- **A verzió-sor első fele** a `head_of(info)` (`alespec-version.py:97–114`), és az is a projekt nyelvét olvassa
  (`:99`); a hívói a `format_line` (`:123`) és a `version_key` (`:201`): `(ismeretlen forrás, git nélkül)`, `(leválasztott HEAD)`. A T1/T1′ forrása git nélküli másolat
  (`helpers.bash:10`), a projekt nyelve alapból `hu` — az őr enélkül szinte minden futáson piros lenne (validálás #2).
- **A `sandbox.sh` két sora**: meglévő hooknál `hook_kept` (`install-helper.py:2526`, `hu`: „megtartva (a projekt
  fájlja, …)”), újnál `hook_created` (`:2530`); mindkettő egy közös `load_status_keys(src_dir)` hívásból (`:2524`;
  a függvény `:703–708`), amely a `PROJECT_LANG` szeletét adja, nyelv-paraméter nélkül; a `:386` és a `:735` hívó
  a telepített tartalomhoz kéri
  (validálás #3).
- Az `install-helper.py` a célprojektbe nem települ (`ale-spec-directory-structure.md:139`); az
  `alespec-version.py` igen.

### 2.3 Az igen/nem kérdések

- `install.sh`: `:314` „Biztosan a régi változat kell? [i/N]”, a másik hármon `[i/n]` `${BOLD}` közé zárt
  betűkkel (`:689`, `:737`, `:813`); az elfogadás `i|igen)` a `:317`, `:692`, `:741`, `:817` sorban.
- `install.ps1`: `:376`/`:378` (`-eq "i" -or -eq "igen"`), `:792` (`-in @("i", "igen")`), `:834–835`, `:910–911`
  (`switch` `"i"` / `"igen"` ágak); a kérdés szövege `:376` `[i/N]`, `:790`, `:831`, `:907` `[i/n]`.
- **Három betűs választó** (validálás #4): ütköző fájlok `[k/m]` (`install.sh:601`, `:604`
  `k|kihagyás|kihagyas`; `install.ps1:692`, `:694`), helyben módosított keretfájlok `[f/t/m]` (`install.sh:620`, `:623–624`;
  `install.ps1:713`, `:715`, `:717`), eltérő Copilot-modell `[f/t]` (`install.sh:650`, `:653–654`; `install.ps1:744`,
  `:746`, `:748`). A választók bemenetei: Pester `install.Tests.ps1:499` (`'t'`), `:506` (`'f'`), `:774` (`'k'`),
  `:958` (`'t'`), `:962` (`'f'`); bats `install.bats:438` (`t`), `:445` (`f`), `:712` (`k`), `:903` (`t`), `:906` (`f`).
  A megszakítás `m` bemenete: bats `:442`, `:709`, Pester `:503`, `:771` — ma a `*)` ág viszi (bármely más válasz
  megszakít).
- **A T1 és a T1′ is beírja a régi betűket** — a brainstorm „a tesztek nem táplálnak be `i`-t” állítása nem igaz:
  Pester `install.Tests.ps1:464`, `:530`, `:863` (`'i'`); bats (a `printf` bemenetei idézőjel nélkül, ezért a
  felvétel `'i'`-re szűrő `grep`-je nem látta — validálás 2. kör #1) `install.bats:403`, `:469`, `:809` (`i`).

### 2.4 A tesztek és a telepítő szövege

- **T0/completeness**: a `tests/lib/catalog.py` az `install.sh` `error "…"` (`:12`) és az `install.ps1`
  `Write-Err(or) "…"` (`:14`) üzeneteit a forrásból olvassa, és mindegyikhez egy `# @case … errors="…"`
  sort kér a bats-ban és a Pesterben (`:51–75`). 85 `@case` sor fájlonként. Egy lefordított hibaüzenet tehát
  a `@case` sort is magával viszi — különben a T0 piros.
- **T1**: 115 `run`; telepítő-futás az `$INSTALL`-on át 71 `run "$INSTALL"` + 24 `run bash -c "printf … |
  '$INSTALL'"` + 4 `run env … "$INSTALL"` (`:479`, `:487`, `:497`, `:806`) + az `install_ok` segéd
  (`helpers.bash:44–47`) 54 hívása — kb. 153; egy archív futás (`:606`, `run "$ARCH/install.sh"`, a T1-080: a
  **mai forrás** `git archive`-ja, nem régi változat) nem az `$INSTALL`-on megy. A többi `run` a telepített
  scripteket hívja (`.ci/*` `:515–589`, `write-scope-check.py` `:562–570`, `alespec-version.py --verify` `:756`,
  `:777`, `:1009`) — **azok kimenete a projekt nyelvét követi, ezért az őr nem nézheti őket**. A `:487` szűk
  `PATH`-szal futtatja a telepítőt: a `:482–486` csak a `bash dirname cat sed grep tr mkdir uname printf` eszközöket
  linkeli be (`tee` nincs köztük). A közös előkészítés `helpers.bash`
  `setup()` (`:5`); a bash 3.2-es futás már ma is egy csomagoló scriptet tesz az `$INSTALL` helyére (`:15–19`).
  `teardown` nincs. *(A felvétel „95 telepítő-hívás” és „a maradék a CI-scripteket hívja” állítása hibás volt —
  validálás #10.)*
- **A tesztek a helper kiírását is idézik** (validálás #7): bats `install.bats:649` „Elárvult, helyben módosított
  keretfájl”, `:670`, `:714`, `:799`, `:866`, `:938`; Pester `:713`, `:733`, `:920`, `:989`.
- **T1′**: minden telepítő-futás az `Invoke-Install` függvényen megy át (`install.Tests.ps1:40–55`; az
  `$script:INSTALL` máshol nem fut, `:85`, `:682` csak beállítja); 155 hívás.
- **T1′ egyezés**: a `.ps1` és a `.sh` bájtra azonos fát ad (`framework-development.md` 6.1) — a kimenet
  szövege ebben nem szerepel.
- **Referencia-jegyzék**: a `tests/golden/manifest.txt` a telepített fájlok hash-e; a telepítő kimenete és a
  `history` nincs benne (`grep -ci 'history\|stdout'` = 0). A telepített `alespec-version.py` 24 sorban áll benne
  (`grep -c alespec-version.py` = 24) — az `L25-D8` ezeket mozdítja.
- **Az `alespec-version.py` T0-lefedése** ma a `tests/lib/t0.py` `T0/version-verify` (`:18`, `:700`); a
  `t0scripts.py` `CASES`-ában nincs `alespec-version/…` eset (validálás #14).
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
- `docs/hu/installation.md:27`, `:33`, `:98` (`Projekt: …`); `docs/en/installation.md:98` (`Projekt: …`, validálás
  #12); `docs/hu/upgrade.md:30–32`, `:34`, `:35`, `:37`;
- `docs/hu/platform-integration.md:65–66` (a menüsorok neve magyarul; az en párja már angol, `:65–66`);
- **nem érintett, mérve** (a kulcsszó más jelentésben): `docs/hu/centralized-ci.md:190`,
  `docs/hu/cycle-artifacts.md:211`, `docs/hu/troubleshooting.md:47`, `docs/{hu,en}/platform-integration.md:11`
  (a doksi saját platform-táblája — `Antigravity (`agy` 1.2.11 vagy újabb)` —, nem a menüsor; az en párja „or
  newer”; mérve, validálás #13);
  `docs/hu/upgrade.md:36` (az `/as-version --verify` sora — telepített script, a projekt nyelvén);
  a meta-prompt `:427` és `:459` (`Projekt: <abszolút út>`) — lezárt körök összefoglalói.

## 3. Döntések

- **L25-D1 — A telepítő csak angolul beszél** (brainstorm `D1`). Az `install.sh`, az `install.ps1` és az
  `install-helper.py` minden felhasználónak szóló kiírása, kérdése, hibaüzenete és súgója angol, a két nyelvi
  választástól függetlenül; kétnyelvű felület és nyelvválasztó nincs — az **ékezet nélküli** magyar kimenet is
  (2.2: a `.ps1` súgója, `:132`, `:1140`, „Projekt mappa: ”). A `history` fejléce (`install.sh:111–112`,
  `install.ps1:122–123`) is angol. A nyelvi címkék: `English` / `Hungarian` (ma `Magyar`). A helper jelölői
  (`HIBA:`, `FIGYELEM:`, `Error:`) egységesen `Error:` / `Warning:`. A szöveg a keretet nem ismerő fejlesztőnek szól, természetes angolsággal —
  a `docs/en` már meglévő fordításai (pl. `upgrade.md:30–37` zárójelei) kiindulásnak jók, de nem kötelezőek.
- **L25-D2 — A kódmegjegyzések és a docstringek magyarok maradnak** (brainstorm `D2`; a `prompts/scripts/` 54
  scriptjéből 50 magyar megjegyzésű). A Python `argparse` súgói és a felhasználónak kiírt docstringek nem
  megjegyzések — ha egy docstring a kimenetre kerül (pl. `--help`), az `L25-D1` alá esik.
- **L25-D3 — `[y/N]`, a régi `i`/`igen` csendben igen** (brainstorm `D3`). A kérdés `[y/N]`, az elfogadás
  `y|yes|i|igen` (kis- és nagybetű a mai viselkedés szerint), mind a 8 helyen (2.3). A T1′ három (`:464`, `:530`, `:863`) és a
  T1 három (`:403`, `:469`, `:809`) `i` bemenete `y`-ra vált, és egy új eset a régi `i`-t is megtartja (a visszafelé
  kompatibilitás próbája) — a bats-ban és a Pesterben azonos azonosítóval.
- **L25-D4 — Az `improvements/install.sh` nincs a hatókörben** (brainstorm `D4`; a fejlesztői eszköztár
  egynyelvű magyar, `framework-development.md:3`).
- **L25-D5 — Kimenet-alapú őr a T1-ben és a T1′-ben** (brainstorm `D5`). Csak a telepítő futásait nézi, a
  telepített CI-scriptekét nem (2.4):
  - **T1:** a `helpers.bash` `setup()`-ja az `$INSTALL` helyére egy csomagolót tesz (a bash 3.2-es csomagoló
    láncolva marad), amely a telepítő teljes kimenetét — stdout és stderr — egy, a teszt ideiglenes mappájában
    lévő naplóba is hozzáfűzi, a kilépő kódot és a bemenetet változatlanul továbbadva; egy új `teardown()` a
    naplóban magyar ékezetes betűt keres (`[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]`), és találatnál a sorral együtt bukik. Így a
    telepítő-hívások (2.4, kb. 153) egyike sem változik. **Kötöttség:** a csomagoló külső eszközt (`tee`, `cat`)
    nem hívhat a `PATH`-ból, mert a `:487` szűk `PATH`-szal fut (`tee` nincs benne) — bash-beépítettel naplóz (`while IFS= read -r`
    + `printf`, a sorvég nélküli utolsó sort is), a shebangje és az értelmező útja abszolút (a `setup()`-ban
    `command -v`-vel feloldva). A T1-080 archív futása (`:606`) után a teszt egy segéddel a `$output`-ot a
    naplóhoz fűzi (a mai forrás, kivétel nem jár neki).
  - **T1′:** az `Invoke-Install` ugyanezt a mintát nézi a kimeneten (`$out`), és találatnál bukik.
  - A színkódok kiszűrve; a vizsgált minta a 18 ékezetes betű — az ékezet nélküli magyar szót az őr nem fogja
    meg (elfogadott korlát, brainstorm `A4`); a kör egyszeri átírásában ezt az `E1`/`E2` szólistája méri.
  - **Kivétel nincs** — a felhasználó adta útvonal sem tartalmaz ékezetet a tesztekben; ha egy jövőbeli eset
    ékezetes útvonalat próbál, az őr kivétele abban a csomagban, indokkal kerül be.
- **L25-D6 — A gépi `PLAN …` sor nem változik** (2.5): a kulcsai és az alakja maradnak, mert két telepítő
  olvassa; ez nem felület.
- **L25-D7 — A doksi a valódi, angol kimenetet idézi, mindkét nyelven.** A `docs/en` a magyar idézetek és a
  zárójeles fordítások helyett az angol üzenetet idézi; a `docs/hu` az angol üzenetet idézi szó szerint (a
  felhasználó ezt látja a képernyőn), a magyarázó szöveg magyar marad; a „the installer speaks Hungarian”
  félmondat törlődik. A végrehajtás a doksi-idézetet a futó telepítő kimenetéből veszi, nem emlékezetből.
- **L25-D8 — A ma a projekt nyelvét követő sorok a telepítőben mindig angol** (`Q1` (a), a Felhasználó,
  2026-11-18: *„1-es, mindig angol”*; mérés: 2.2):
  - a `.alespec-*/README.md` állapot-sora (`install-helper.py:2456–2458`): mindig `created` / `refreshed`;
  - a `sandbox.sh` két sora (`:2526` `hook_kept`, `:2530` `hook_created`): a `load_status_keys(src_dir, lang=None)`
    (`:703`) elhagyható `lang` paramétert kap (a gyorsítótár kulcsa `(src_dir, lang or PROJECT_LANG)`), a két sor
    közös hívása (`:2524`) `lang="en"`-nel hív; a `:386` és a `:735` hívás változatlan; a nyelvi tábla nem változik;
  - a verzió-sor (`:2365`): az `alespec-version.py` `format_line(info, lang=None)` (`:117`) és `head_of(info,
    lang=None)` (`:97`) elhagyható `lang` paramétert kap — a `format_line` (`:123`) továbbadja a `head_of`-nak; `None` esetén
    a mai viselkedés (`info["project_lang"]`), a helper `lang="en"`-nel hívja; a `version_key` (`:201`) hívása
    változatlan (a stamp-összevetés kulcsa a projekt nyelvén marad);
    a sor címkéje `ale-spec version:`. A script négy saját hívása (`:229`, `:260`, `:263`, `:265`) változatlan,
    így az `/as-version` és a stamp a projekt nyelvén marad (`grep -n format_line prompts/scripts/*.py`: más hívó nincs).
  - Az őr (`L25-D5`) kivétel nélkül fut.

- **L25-D9 — A három betűs választó angol betűkkel, a régiek csendben elfogadva** (`Q2` (a), a Felhasználó,
  2026-11-18: *„1-es, angol betűk”*; mérés: 2.3). Ütköző fájlok `[s/a]` (skip/abort; a kihagyás `s|skip|k|kihagyás|kihagyas`),
  helyben módosított keretfájlok `[o/k/a]` (overwrite/keep/abort; `o|overwrite|f|felülírás|feluliras`,
  `k|keep|t|megtartás|megtartas`), eltérő Copilot-modell `[o/k]` (ugyanígy; az üres válasz ma is felülírás, ez marad).
  A megszakítás ma is minden más válasz (`*)`, `install.sh:605`, `:625`, `:655`) — ez nem változik, az `a` betű csak
  a kérdés szövegében jelenik meg, és a `*)` ág viszi. Egy kérdésen belül a régi és az új betűk nem ütköznek. A választók öt-öt
  bemenete (Pester `:499`, `:506`, `:774`, `:958`, `:962`; bats `:438`, `:445`, `:712`, `:903`, `:906`) az új betűre
  vált, a megszakítás `m` bemenete (bats `:442`, `:709`; Pester `:503`, `:771`) `a`-ra; egy új eset (bats és Pester,
  azonos azonosítóval) egy régi betűt (`t`) is mér, az `L25-D3` esetével együtt.

## 4. Kérdések

| kérdés | lehetőségek | állapot |
|---|---|---|
| ~~`Q1` — a három, ma a projekt nyelvét követő kimeneti sor (a `.alespec-*/README.md` állapota, a `sandbox.sh` váza, a verzió-sor)~~ | (a) a telepítőben mindig angol: a helper a README- és a váz-sort angolul írja, az `alespec-version.py` `format_line`-ja egy elhagyható `lang` paramétert kap, a helper `en`-nel hívja (az `/as-version` a projektben változatlan) · (b) a projekt nyelvét követik tovább, az őr ezt a három sort kivételként kezeli · (c) a verzió-sor a projekt nyelvén marad (az `/as-version`-nel azonos), a másik kettő angol | **lezárva (2026-11-18): (a)** — *„1-es, mindig angol”* (`L25-D8`, P3) |
| ~~`Q2` — (validálás #4) a három betűs választó (`[k/m]`, `[f/t/m]`, `[f/t]`)~~ | (a) angol betűk, a régiek csendben elfogadva · (b) a betűk maradnak, csak a szöveg angol · (c) számozott választás | **lezárva (2026-11-18): (a)** — *„1-es, angol betűk”* (`L25-D9`, P1, P2) |

## 5. Végrehajtási csomagok

- **P1** — `install.sh` (`L25-D1`, `D3`, `D6`, `D9`): minden kiírás, kérdés, `warn`/`error`/`success`/`step` szöveg, a
  `usage()`, a `history` fejléce, a `lang_label` angolra; a 4 igen/nem kérdés `[y/N]`, az elfogadás
  `y|yes|i|igen`; a 3 betűs választó `L25-D9` szerint; a megjegyzések nem változnak. `tests/bats/install.bats`: az `assert_output_has` szövegek és a
  `# @case … errors="…"` sorok az új üzenetekre; a tesztnevek (`@test "T1-…"`) magyar része maradhat (a teszt
  neve nem kimenet); a bemenetek `L25-D3` és `L25-D9` szerint (`:403`, `:469`, `:809`; `:438`, `:442`, `:445`, `:709`,
  `:712`, `:903`, `:906`); új esetek (`T1-<következő>`) a régi `i` és egy régi választó-betű elfogadására.
- **P2** — `install.ps1` (`L25-D1`, `D3`, `D6`, `D9`): ugyanez a `.ps1`-ben (a `Show-Usage` ékezet nélküli súgója,
  a `history` fejléce `:122–123`, `:132`, `:1140`, `:240`, a `Write-*` szövegek, a 4 igen/nem hely, a 3 választó);
  a fájl BOM-os marad. `tests/pester/install.Tests.ps1`: a szövegek, a `@case` sorok, a `:464`, `:530`, `:863`
  bemenete `'y'`, a `:499`, `:506`, `:774`, `:958`, `:962` bemenete az új betű, a `:503`, `:771` `'m'`-je `'a'`, és a P1 új eseteinek párja azonos
  azonosítóval.
- **P3** — `prompts/scripts/install-helper.py` (`L25-D1`, `D2`, `D6`, `D8`): a konzolra írt sorok (`print`, a
  `HIBA:` / `FIGYELEM:` / `Error:` jelölők, a `Nyelvek — …` sor, az `AFTER_INSTALL` sorai, a telepített fa
  magyarázatai, ha a helperből jönnek) angolra; a `PLAN …` sor érintetlen; a projekt-nyelvű sorok `L25-D8` szerint
  (a `load_status_keys` `lang` paramétere). `prompts/scripts/alespec-version.py`: a `format_line` és a `head_of`
  elhagyható `lang` paramétere (a megjegyzés magyar). **Új T0-eset** a `tests/lib/t0scripts.py` `CASES`-ában:
  `alespec-version/format-line-lang` — egy `hu` projektű infóra (git-es, `source: no-git` és `branch: null`
  változatban) a `format_line(info)` a mai magyar sort, a `format_line(info, lang="en")` az angolt adja, ékezet
  nélkül; az eset előbb, a változás nélkül piros (`framework-development.md` 6.7). **A tesztek a helper
  kiírását is idézik** (2.4): a `tests/bats/install.bats` és a `tests/pester/install.Tests.ps1` ezen elvárásai
  (`:649`, `:670`, `:714`, `:799`, `:866`, `:938`; Pester `:713`, `:733`, `:920`, `:989` — a végrehajtás a helper
  minden átírt szövegére újramér) ugyanebben a commitban az új szövegre. A referencia-jegyzék: 8. szakasz 3. pont.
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
  T1′ konténerében (`-Help`, egy telepítés). Ugyanezekben a kimenetekben az ékezet nélküli magyar szólista sem
  talál: `grep -ciwE 'hasznalat|parameterek|telepito|nem|vagy|nincs|mappa|eseten|mellett|nelkul|FIGYELEM|HIBA|Magyar|oldal|horgony'`
  = 0 (a `Magyar` nyelvi címke `install.sh:407`, `:425`, `:552`, `install.ps1:450`, `:476`, `:492` → `Hungarian`; a
  `<oldal>` / `<horgony>` helyőrző `install-helper.py:2366` → angol). A `projekt` szó nincs a listában, mert a
  próba-útvonal része lehet; a kimenetben a végrehajtás külön `grep -ci 'projekt'`-tel nézi, és a találatokat a
  Naplóban minősíti (csak útvonal-rész maradhat).
- **E2** — A három fájl nem-megjegyzés soraiban a megmaradt ékezetes sorok mind docstringek vagy sorvégi
  megjegyzések (`L25-D2`): a végrehajtás a `grep -nP` listáját a Naplóba írja, soronként minősítve
  („docstring” / „sorvégi megjegyzés” / „régi válasz elfogadása” — `L25-D3`, `D9` `case`-mintái, pl. `kihagyás`),
  kimeneti szöveg nem maradhat köztük; ugyanígy az `E1` szólistájának találatai a nem-megjegyzés sorokban.
- **E3** — `grep -nE 'i\|igen|"igen"' install.sh install.ps1` mind a 8 helyen `y`/`yes` mellett áll; a kérdés
  szövegében nincs régi alak: `grep -cE '\[(\$\{BOLD\})?i(\$\{RESET\})?/' install.sh install.ps1` = 0 mindkét fájlban,
  és az új alak (`y` … `/` … `N`/`n`) fájlonként 4; a három választó (`L25-D9`) kérdésében `grep -cE
  '\[(\$\{BOLD\})?(k|f)(\$\{RESET\})?/' install.sh install.ps1` = 0, és az új alak (`[s/a]`, `[o/k/a]`, `[o/k]`,
  `${BOLD}`-dal vagy anélkül) fájlonként 3; a régi `i` és egy régi választó-betű elfogadását
  egy-egy T1 és T1′ eset méri.
- **E4** — Az őr fog: a P4 negatív próbája a T1-ben és a T1′-ben piros, visszaállítva zöld (a Napló két sora).
- **E5** — A T0/completeness zöld (minden lefordított hibaüzenetnek van `@case` sora mindkét tesztkészletben).
- **E6** — A referencia-jegyzékben (`--level 0 --accept`) csak a telepített `alespec-version.py` 24 sora változik;
  más eltérés nincs — az `accept.md` és a Napló ezt nevezi meg. Az `/as-version` változatlansága: ugyanarra az
  `alespec-install.json`-ra (egy kör előtti `hu` próba-telepítésé, és egy `source: no-git` párja) a régi
  (`git show 32b1ac7:prompts/scripts/alespec-version.py`) és az új script kimenete argumentum nélkül és a
  `--stamp`-ágon bájtra azonos.
- **E7** — A gépi `PLAN …` sor bájtra azonos (`install-helper.py … --plan` kimenete a kör előtt és után ugyanarra a
  projektre).
- **E8** — Doksi-söprés: `grep -rnE 'speaks Hungarian|\[i/N\]|vagy újabb\)|\(ajánlott\)|Nincs mit
  eltávolítani|Ütköző fájlok|Régi telepítés \(nincs|A Python nem található|Projekt: |Helyben módosított
  keretfájl|Eltérő Copilot-modell|Megtartva \(a projekt|Elárvult, helyben' docs README.md README-HU.md` —
  csak a 2.6-ban „nem érintett”-ként mért sorok maradnak; `docs-tree-check.py`, `lang-parity-check.py` (+
  `--strict`), `product-text-check.py --check`, `improvement-status.py --check` zöld.
- **E9** — A fejlesztői telepítő nem változott (`L25-D4`): `git diff 32b1ac7 -- improvements/install.sh` üres a kör végén.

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
9,2 percet becsült mért időkkel (`framework-development.md` 6.4: T0 ~7, T1 ~1,2, T1′ ~5 perc). A végrehajtás
első csomag-szintű futása (`--level 1`) után a becslés újra kérhető; ha mért időkkel is 60 perc fölött marad,
állj meg (8. szakasz).

## 7. Napló

| dátum | esemény |
|---|---|
| 2026-11-18 | felvéve a `improvements/brainstorm/12-install-angolositas.md`-ből (`D1`–`D5`); a tények újramérve a `main` `32b1ac7`-on. Eltérés a brainstormtól: a sorszámok (szűrt `grep`), a T1′ `'i'` bemenetei (2.3), a három projekt-nyelvű sor (2.2 → `Q1`), a `T0/completeness` kötése (2.4), a gépi `PLAN` sor (2.5). |
| 2026-11-18 | **Az állapot-tábla és a helyi ágak.** Ebben a klónban (és az `origin`-on) a `list20.1`–`list24.4` 14 beolvasztott ága nem létezik, ezért az `improvement-status.py` a merge- és a release-oszlopukat `—`-ra írta volna (`FIGYELMEZTETÉS: … az ág / commit nem található`). A helyi ág-hivatkozások visszaállítva a `main` merge-commitjainak második szülőjére (`git branch -f improve-listNN <merge>^2`; a `list20.1` a `0b3dac1`-re, a `list20.2` merge-ében, `a0b21d4`, olvadt be) — a tábla így a `main`-hez képest csak a `list25` sorával bővül. A script ezen nem változott. |
| 2026-11-18 | **A `list25` „kezdet” oszlopa 2026-10-13** — nem e kör dátuma: egy korábbi, félbehagyott `improve-list25.md` tervezet (GitHub Projects board, `9e9652e`) a `list24` felvételekor törlődött (`addecad`, `improve-list24.md:207`), és az `improvement-status.py` `git log --follow --diff-filter=A` hívása (`:197`) a legelső létrehozó commitot adja. A tábla generált, kézzel nem javítjuk; a script hibája egy külön hibajavító kör tárgya lehet (`/asdev-report-bug`), e kör hatókörén kívül. |
| 2026-11-18 | `Q1` lezárva: (a) — a három projekt-nyelvű sor a telepítőben mindig angol (`L25-D8`); a P3 az `alespec-version.py`-t és egy T0-esetet is visz; az E6 pontosítva. |
| 2026-11-18 | **Validálás, 1. kör** (`improvement-validator`, `improve-list25-validation.md`): 15 lelet — 14 javítható, mind átvezetve (a mérések újramérve: `head_of` `:96–98`, `hook_kept` `:2526`, `load_status_keys` `:703–708`, a referencia-jegyzék 24 sora, az `install_ok` 54 hívása, a `:487` üres `PATH`-a, a `:606` archív futás, a választók sorai, a doksi `:98`); 1 döntés kell → `Q2` → `L25-D9`. |
| 2026-11-18 | **Validálás, 2. kör**: 10 lelet, mind javítható, mind átvezetve, újramérve (a bats régi betű-bemenetei `:403`, `:438`, `:442`, `:445`, `:469`, `:709`, `:712`, `:809`, `:903`, `:906`; a `:2524` közös hívás; a `head_of` `:97`/`:99`, hívói `:123`, `:201`; a `:650`, `.ps1:692`; a `:482–486` szűk `PATH`; a `Magyar` címke és a `<oldal>` helyőrző; a `installation.md:88–91`). |
| 2026-11-18 | **Validálva** — két kör, 25 lelet: 24 javítva, 1 kérdésből döntés (`Q2` → `L25-D9`); 3. kör nem kellett (a 2. kör leletei nem változtattak döntést). Állapot: `Végrehajtásra kész`. |
| 2026-11-18 | **P3 kész** — az `install-helper.py` minden konzolra írt sora angol (`Error:` / `Warning:` / `Note`, a `Project:` sor, a `.alespec-*/README.md` `created`/`refreshed`, a `sandbox.sh` két sora a `load_status_keys(src_dir, lang="en")`-ből, a verzió-sor `format_line(info, lang='en')`-nel, `ale-spec version:`); a `PLAN …` sor érintetlen. Az angol üzenetekben nincs aposztróf (a Pester egyszeres idézőjeles elvárásai miatt: *files of the project*). Az `alespec-version.py` `head_of`/`format_line` elhagyható `lang`-ot kapott; más hívó nincs (`grep`). Új T0-eset `alespec-version/format-line-lang`: a régi scripttel piros (`TypeError: … unexpected keyword argument 'lang'`), az újjal zöld. **E6:** `--level 0 --accept` → 144 kombináció, mind csak a telepített `alespec-version.py` miatt (a jegyzék 24 sora, más eltérés nincs, `accept.md`); a régi (`32b1ac7`) és az új script kimenete egy `hu` próba-telepítés `alespec-install.json`-ján (git-es, `no-git`, `branch: null`) argumentum nélkül és a `--stamp`-ágon bájtra azonos. **E7:** a helper `--plan` és `--uninstall --plan` standard kimenete (`PLAN …`) egy módosított fájlos próba-projekten a kör előtt és után bájtra azonos. A helpert idéző T1/T1′ elvárások (és két negatív `grep`) az új szövegre. **A teljes `--type auto` (`tests/results/20261118T133445Z-auto`):** T0 zöld egy eset kivételével — a `T0/scripts/ci-run-review-merge/ce-pre-sonar` a változás nélkül (`git stash`) is piros, mert ezen a gépen nincs `gh` CLI; **a T1 és a T1′ ezen a gépen nem fut**: nincs `bats`, `podman` (és `pwsh`), a `T1/selftest` a `cursor-agent` / `copilot` … CLI-ket kéri (`tests/results/` korábban nem is létezett itt). Egy job-mappabeli `bats`-klón és `podman`→`docker` burkoló próbáját az engedélykezelő elutasította. A T1/T1′ ellenőrzése a Felhasználó gépére marad. |
| 2026-11-18 | **P1 kész** — az `install.sh` minden kiírása, kérdése, `warn`/`error`/`success`/`step` szövege, a `usage()` (`Options:`, `Examples:`), a `history` fejléce és a `lang_label` (`Hungarian`) angol; a 4 igen/nem kérdés `[y/N]` / `[y/n]`, az elfogadás `y|yes|i|igen`; a 3 választó `[s/a]`, `[o/k/a]`, `[o/k]` (a régi betűk és szavak a `case`-ben). Megjegyzés-sor egy változott: a `:238` a menü `„(recommended)”` jelölését idézi. A `install.bats`: az elvárások és a `@case … errors=` sorok az új üzenetekre, a bemenetek (`:403`, `:469`, `:809` `y`; `:438`, `:903` `k`; `:445`, `:906` `o`; `:442`, `:709` `a`; `:712` `s`), a T1-045 súgó-elvárása `Options:`, új eset **T1-098** (a régi `t` és `i` válasz). **Próbák:** `bash -n` zöld; **E3** (`.sh`): a régi `[i/` és `[k/` / `[f/` alak 0, az új `[y/…N|n]` 4, a választó 3; **E1** (`.sh`): a 4 nyelvpár, az `--uninstall` és a `--help` kimenetében 0 ékezetes sor, a szólista 0, `projekt` 0; `--level 0`: 450 zöld, 1 piros — a `gh` nélküli `ce-pre-sonar`, mint a P3-nál (`tests/results/20261118T134244Z-dev`). **A `--level 1` (bats) ezen a gépen nem fut** (nincs `bats`); helyette egy saját, job-mappabeli bats-utánzattal (`minibats.py`: a `@test` törzsek `set -eE` alatt, a `helpers.bash` `setup()`-jával, a `run` a kimenetet és a kódot gyűjti) a 85 esetből 84 zöld, a T1-071 (`ci-status.sh`) a `gh` hiánya miatt piros — ez nem a hivatalos futtató, a T1 hivatalos futása a Felhasználó gépére marad. |
| 2026-11-18 | **P2 kész** — az `install.ps1` ugyanazokat az angol üzeneteket adja, mint az `install.sh` (a `-Force` / `-OnCopilotSettings` alakkal); az ékezet nélküli magyar szöveg is angol: a `Show-Usage` (`Parameters:`, `Examples:`), a `history` fejléce (`:122–123`), a `Write-Warn` (`:132`), a `Write-Error` (a lista `:1140`-je, a bővülés után `:1145`), a „Projekt mappa: ” kérdés, a hiányzó Python súgó-sora; a 4 igen/nem hely `y|yes|i|igen` (a `:376` `-eq` helyett `.ToLower() -in`, a két `switch` `y`/`yes` ággal bővült — ezért a fájl 5 sorral hosszabb), a 3 választó `L25-D9` szerint; a fájl BOM-os maradt. A globális csere három megjegyzés-sort érintett: kettő visszaállítva, a `:238`-as (a `„(recommended)”` jelölést idézi) marad, mint az `.sh`-ban. A Pester: az elvárások és a `@case` sorok az új üzenetekre, a bemenetek (`:464`, `:530`, `:863` `y`; `:499`, `:958` `k`; `:506`, `:962` `o`; `:503`, `:771` `a`; `:774` `s`), új eset **T1-098** (a bats párja). **Pótlás a P3-ból:** a Pester `:776` regex-escape-elt `Kihagyva \(a projekt saját fájljai` elvárása a P3 cseréjén kimaradt (a `\(` miatt) — most `Skipped \(files of the project`. **Próbák:** **E3** (`.ps1`): a régi alak 0, az új `[y/…]` 4, a választó 3; a nem-megjegyzés sorokban ékezet és szólista csak a `case`-minták régi szavaiban; `--level 0` (`tests/results/20261118T134715Z-dev`): 449 zöld, 2 piros — a `ce-pre-sonar` (`gh`), és a `run-tests/untracked-warning`, amely külön háromszor futtatva zöld (a párhuzamos terhelés alatti ingadozás, e kör nem érinti). **A `--level 1p` (Pester, `podman`) és az E1 `pwsh`-része ezen a gépen nem fut** (nincs `podman`, `pwsh`) — a Felhasználó gépére marad. |
| 2026-11-18 | **P4 kész** — az őr. **T1:** a `helpers.bash` `setup()`-ja az `$INSTALL` helyére egy csomagolót ír (`install-guarded.sh`; a bash 3.2-es csomagoló a belső hívás, láncolva), amely a telepítő stdout-ját és stderr-jét egy `while IFS= read -r l || [[ -n "$l" ]]` + `printf` hurokkal a kimenetre és a `$BATS_TEST_TMPDIR/install-output.log`-ba írja, a kilépő kódot `${PIPESTATUS[0]}`-ból adja tovább; a shebang a `setup()`-ban `command -v bash`-sel feloldott abszolút út, külső eszközt nem hív (a T1-062 szűk `PATH`-a). Új `teardown()`: a naplóban (a színkódok nélkül) `[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]`-t keres, találatnál az első öt sorral bukik (a keresés `python3`-mal, mert `C` locale alatt egy bájt-osztály a `═` keretrajzoló karaktert is megfogná). A T1-080 archív futása után `guard_output "$output"`. **T1′:** az `Invoke-Install` a (színkód nélküli) kimenetet soronként `-cmatch`-csel nézi, találatnál `throw`. **E4 (T1, emulálva):** egy ideiglenesen visszaírt magyar üzenettel (`install.sh`: `info "Fájlok másolása és modellek konfigurálása..."`) a T1-001, T1-050, T1-080 piros (`magyar szöveg a telepítő kimenetében (33. sor): ℹ  Fájlok másolása…`; a T1-080-nál a `guard_output` sora is), visszaállítva zöld; a próba nem került commitba. A teljes emulált T1: 84/85 zöld (a T1-071 a `gh` hiánya). **A T1′ negatív próbája ezen a gépen nem futtatható** (nincs `pwsh`/`podman`) — a Felhasználó gépére marad. `--level 0` (`tests/results/20261118T135221Z-dev`): 449 zöld, 2 piros — a `ce-pre-sonar` (`gh`) és ismét a `run-tests/untracked-warning` (külön futtatva háromszor zöld; a `run-tests.py`-t és az esetet ez a kör nem érinti — `git diff 32b1ac7` üres —, a kör előtti `main` egy ideiglenes worktree-ben futtatott `--level 0`-ján zöld volt: terhelésfüggő ingadozás, e kör hatókörén kívül). |
| 2026-11-18 | **P5 kész** — a 9. szakasz sorai mindkét nyelven: `installation.md` `:27` (a két Python-hiba angolul, a zárójeles fordítás nélkül), `:33` (a menüsorok, `(recommended)`, `[y/N]`; a „the installer speaks Hungarian” törölve), `:98` (`Project: …`); `upgrade.md` `:30–32`, `:34`, `:35`, `:37` (az első oszlop az angol üzenet, a fordítás nélkül; a `:32` `Project:` sora is), a `:36` változatlan; a `hu` `platform-integration.md` `:65–66` az angol menüsorokat idézi. **A 9. szakasz mérése hiányos volt:** az `installation.md` `:35–36` (mindkét nyelven) a nyelvválasztó menüt idézi (`1) English [alapértelmezett]` / `2) Magyar`; az en-ben `2) Magyar`) — a 2.6 `grep`-je nem kereste a `[alapértelmezett]` / `Magyar` alakot; átvezetve (`[default]`, `Hungarian`). **Szóhasználat:** a régi Antigravity-sort a telepítő a P1/P2-ben „old”-nak hívta, az angol doksi (és a platform-kulcs, `antigravity-legacy`) „legacy”-t mond — a két telepítő és a T1-008 elvárása (`@case` és `assert`) „legacy”-ra igazítva (`— legacy, before agy 1.2.11 (deprecated)`, `— legacy (deprecated)`, `The legacy Antigravity option…`, `Do you really want the legacy version?`). A `framework-development.md` 6.1 T1/T1′ sora és 6.7 az őrről egy-egy félmondattal; a meta-prompt „A promptok aktuális állapota” összefoglaló bekezdése és az `install-helper.py` bekezdése (`list25`: a konzol-kimenet angol). **A referencia-jegyzék:** a doksi a célprojektbe is települ (`.alespec-docs/`), ezért a doksi-változás a jegyzéket is mozdítja — `--level 0 --accept` (`tests/results/20261118T140215Z-dev`): 144 kombináció, 60 sor, mind a `.alespec-docs/installation.md`, `upgrade.md`, `platform-integration.md`; más eltérés nincs. *(Az E6 „csak az `alespec-version.py` 24 sora” állítása a P3-ra igaz volt; a P5 doksi-változását a lista nem számolta.)* **Próbák:** **E8** — a söprés `grep`-je csak a 2.6-ban „nem érintett”-ként mért két sort adja (`docs/hu/cycle-artifacts.md:211`, `docs/hu/platform-integration.md:11`); `docs-tree-check.py`, `lang-parity-check.py` (+ `--strict`), `product-text-check.py --check`, `improvement-status.py --check` zöld. **E9** — `git diff 32b1ac7 -- improvements/install.sh` üres. **E3** (a „legacy” után újra) — mindkét fájlban a régi alak 0, `[y/…]` 4, a választó 3. **E1** (`.sh`, újra) — a 4 nyelvpár, az `--uninstall`, a `--help` és egy interaktív régi-Antigravity út (`2 n 9 2 y`) kimenetében 0 ékezetes sor, a szólista 0, `projekt` 0. Emulált T1: 84/85 (T1-071: `gh`). `--level 0` (`tests/results/20261118T140253Z-dev`): 450 zöld, 1 piros (`ce-pre-sonar`, `gh`). **Mellékhatás:** az interaktív próba a forrás gyökerének gitignore-olt `history` fájlját felülírta (a telepítő így működik), utána a fájlt töröltem — ha korábban egy saját legutóbbi célmappa állt benne, az elveszett; a repót és a kör fájljait nem érinti. |
| 2026-11-18 | **E2** — a nem-megjegyzés sorokban maradt ékezetes és szólistás sorok, minősítve: `install.sh` `:43`, `:45`, `:46`, `:47` sorvégi megjegyzés; `:604`, `:623`, `:624`, `:653`, `:654` régi válasz elfogadása (`L25-D9` `case`-mintái: `kihagyás`, `felülírás`, `megtartás`); `:317`, `:692`, `:741`, `:817` `y|yes|i|igen` (`L25-D3`). `install.ps1` `:141`, `:143` sorvégi megjegyzés; `:694`, `:715`, `:717`, `:746`, `:748` régi válasz elfogadása (`L25-D9`); `:378`, `:792`, `:837`, `:915` `igen` (`L25-D3`). `install-helper.py`: 210 docstring-sor, 6 sorvégi megjegyzés, és két nem kimeneti sor — `:846` az `INCLUDE-ON-DEMAND` sor magyar változata (telepített tartalom, a projekt nyelvén), `:413` a `<platform-scripts-mappa>` helyőrző (a prompt-forrás tokenje). Kimeneti szöveg nincs köztük. |
| 2026-11-18 | **Megállás a záró keret-teszt előtt.** A `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list25.md` (`tests/results/20261118T140530Z-auto`, T0 + T1 + T1′, 1,8 perc): 497 zöld, 263 piros — **mind környezeti**: 85 `T1/bats` (nincs `bats`), 85 `T1p/pester` + `T1p/equal` + `T1p/ps51-read` + 17 `T1/bash32` (nincs `podman`), 72 `T1/selftest` (a `cursor-agent`, `copilot` … CLI nincs a `PATH`-on), a T0 `ce-pre-sonar` (nincs `gh`), és a terhelésfüggő `run-tests/untracked-warning`. Ezen a gépen a kör nem zárható zölden; a hivatalos T1/T1′ (és vele a T1-098, az őr és az E4 Pester-fele, az E1 `pwsh`-része) a Felhasználó gépén fut. A `Végrehajtás kész` a zöld futás után, ugyanezzel a paranccsal folytatva. |
| 2026-11-18 | **Folytatás a Felhasználó telepítései után** (`bats`, `podman`, `gh`, `agy`; a `copilot` az nvm-mappából, a `PATH` elé téve). **A hivatalos T1 + T1′** (`--level 1 --level 1p`, `tests/results/20261118T150445Z-dev`, 7,8 perc): 309/309 zöld — a T1-098 mindkét oldala, az őr minden futáson, a helpert és a telepítőket idéző elvárások; a P1–P4 commitjai javítás nélkül átmentek. **E4, T1′-fele:** az `install.ps1` `Write-Info` sora ideiglenesen magyarra írva → `--level 1p` (`tests/results/20261118T151303Z-dev`): 54 eset bukik az `Invoke-Install` őrén (`RuntimeException: magyar szöveg a telepítő kimenetében:   ℹ  Fájlok másolása…`), a fájl visszaállítva (a munkafa tiszta), a zöld állapotot az előző futás mérte; commit nélkül. **E1, `pwsh`-része:** a `alespec-pwsh` konténerben `install.ps1 -Help` és egy `-Platform claude -PromptLang hu -ProjectLang hu` telepítés: `exit 0`, 0 ékezetes sor, a szólista 0. |
| 2026-11-18 | **A záró keret-teszt** (`--auto --plan`, `tests/results/20261118T151736Z-auto`, T0 + T1 + T1′, 6,9 perc): 759 zöld, **1 piros** — a `T0/scripts/run-tests/untracked-warning`, a kör korábbi futásai óta ismert ingadozó eset (ezen az ágon az öt teljes T0-futásból háromban piros, külön mindig zöld; a kör előtti `main` egy futásán zöld). **Az ok:** a `run-tests.py` `run_wrote_warning`-ja (`:771–794`) a futás után keletkezett nem követett fájlt az `mtime >= started_at - 0.05` feltétellel ismeri fel; az eset a futás előtt létező `config/x/password`-öt közvetlenül a script indítása előtt írja, így ha az indulás 50 ms-nál rövidebb, a régi fájl is „a futás alatt írtnak” látszik. A `run-tests.py`-t ez a kör nem érinti — a javítás a hatókört bővítené, ezért **megállás, a Felhasználó döntésére vár**: újrafuttatás (és külön hibajavító kör), vagy a javítás ebben a körben. |
| 2026-11-18 | A Felhasználó döntése: újrafuttatás; a `run-tests.py` `run_wrote_warning` időzítési hibája (az 50 ms-os `mtime`-küszöb a futás előtt írt fájlt is a futás alattinak látja) külön hibajavító kör tárgya (`/asdev-report-bug`). |
| 2026-11-18 | **Végrehajtás kész.** A záró keret-teszt: `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list25.md` → **`tests/results/20261118T152615Z-auto`**, `type: auto`, rétegek T0 + T1 + T1′, **760/760 zöld**, 7,4 perc, tiszta munkafán (a `copilot` az nvm-mappából a `PATH` elé téve). Minden C-tétel pipálva. |
| 2026-11-18 | **Pontosítás az előző sorhoz:** a `20261118T152615Z-auto` futás **nem** tiszta munkafán futott — a nem követett, nem gitignore-olt `.idea/` (a Felhasználó IDE-mappája) piszkosnak számított, ezért a `can-merge` nem fogadta el. A Felhasználó döntése: helyi kizárás — `.idea/` a `.git/info/exclude`-ba (nem commitolódik, a fájlokhoz nem nyúl). **Az érvényes záró futás: `tests/results/20261118T153741Z-auto`**, `type: auto`, T0 + T1 + T1′, **760/760 zöld**, 7,1 perc, `dirty: []`. |
| 2026-11-19 | **Beolvasztva** a `main`-be (`--no-ff`, ütközés nélkül), a PR #17 jóváhagyása után (https://github.com/berkiadamalerant/ale-spec/pull/17). A kör forrása nem issue — lezárandó issue nincs. |
| 2026-11-19 | **Release-döntés:** most nincs kiadás (a Felhasználó döntése); a `list25` a következő címkébe kerül (az ajánlat `v3.3.0` volt: visszafelé kompatibilis, de látható felület-változás). |

## 8. Végrehajtási utasítás

1. `can-implement` kapu; a sorrend **P3 → P1 → P2 → P4 → P5** (a helper előbb, mert a kimenete mindkét
   telepítő futásában megjelenik; az őr a fordítás után, amikor zöld lehet).
2. Csomagonként egy commit (`feat: improve-list25 Pk — <félmondat>`), benne a 9. szakasz csomaghoz tartozó
   doksi-sorai, mindkét nyelven; commit előtt a kötelező ellenőrzések (`framework-development.md` 1.) és a
   csomag tokenmentes szintje: P1 után `--type auto --level 1`, P2 után `--level 1p`, P3 és P4 után a teljes
   `--type auto`.
3. A P1 és a P2 a `@case` sorokat ugyanabban a commitban viszi, mint az üzenetet (különben a T0 piros). A P3
   commitja előtt `python3 tests/run-framework-test.py --type auto --level 0 --accept` (az `alespec-version.py`
   24 sora, E6); az `accept.md` összegzése a Naplóba; utána a teljes `--type auto`.
4. A P4 negatív próbája (E4) a Naplóba, commit nélkül.
5. A kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list25.md`;
   a futás azonosítója a Naplóba; piros futással nincs zárás.
6. **Megállás:** ha egy üzenet fordítása egy gépi szerződést érintene (egy script vagy CI a szövegét olvassa —
   a 2.5 mérése szerint nincs ilyen), vagy ha a `format_line` / `head_of` / `load_status_keys`-nek a mérésen túl más
   hívója is van, vagy ha a `--auto --dry-run --plan` becslése az első `--level 1` futás mért időivel is 60 perc
   fölött marad: állj meg és kérdezz.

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
| `docs/en/installation.md` | a régi telepítés (`:98`, `Projekt: …`) | az idézett kimenet angolul (`Project: …` vagy a végrehajtás szerinti alak) | `L25-D1`, `D7` | P5 |
| `docs/en/upgrade.md` | a telepítő üzeneteinek táblája (`:30–32`, `:34`, `:35`, `:37`) | az első oszlop az angol üzenet, a zárójeles fordítás nélkül | `L25-D1`, `D7` | P5 |
| `docs/hu/upgrade.md` | ugyanaz a tábla (`:30–32`, `:34`, `:35`, `:37`) | az első oszlop az angol üzenet; a `:36` (`/as-version --verify`) nem változik | `L25-D1`, `D7` | P5 |
| `docs/hu/platform-integration.md` | a menüsorok táblája (`:65–66`) | a „Sor” oszlop az angol menüsort idézi (az en pár `:65–66` már az) | `L25-D7` | P5 |
| `docs/{hu,en}/installation.md` | a három választó leírása (`:88–91`) | nem érintett, mérve (szóval írja le a választásokat, betűt nem idéz) | `L25-D9` | — |
| `docs/{hu,en}/platform-integration.md` | a platform-tábla (`:11`) | nem érintett, mérve (a doksi saját platform-táblája, nem menü-idézet) | — | — |
| `improvements/framework-development.md` | 6.1 (a T1/T1′ sora), 6.7 („új telepítő-kapcsoló vagy hibaüzenet”) | egy félmondat: a telepítő kimenete angol, az őr a T1/T1′-ben minden telepítő-futáson magyar ékezetet keres | `L25-D5` | P5 |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” | a kör összefoglaló bekezdése; az `install-helper.py` bekezdése (a scriptek táblája) egy félmondattal: a konzol-kimenet angol | `L25-D1`, `D5` | P5 |
| `README.md`, `README-HU.md` | — | nem érintett, mérve (a telepítő kimenetét nem idézik) | — | — |
| `ale-spec-directory-structure.md` | — | nem érintett, mérve (`:27`, `:139`, `:143` a telepítő szerepét írja le, a nyelvét nem) | — | — |
| `docs/hu/centralized-ci.md:190`, `cycle-artifacts.md:211`, `troubleshooting.md:47` | — | nem érintett, mérve (a kulcsszó más jelentésben) | — | — |
