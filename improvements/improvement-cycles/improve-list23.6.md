# `list23.6` — a `conventions.md` kötött értékű mezői: korai ellenőrzés helyben és a CI-ben, és a CE8 megállásai a PR-en

> **Állapot:** `Specifikáció alatt` (2026-10-15) — a kötött mezők közös ellenőrzője, a belépő, a `00`, a CE8
> **Branch:** `improve-list23.6`
>
> A kör célja a Felhasználó szavaival (2026-10-15, a demó PR-körének elemzése után, `improvements/brainstorm/04-demo-pr-round-merge-tipusa.md`): *„ezt az ellenőrzést át kéne venni a keretrendszer lokális használatához is, hogy azonnal kijöjjön egy ilyen hiba, és a as-project-setup frissítés-nek ezt észre kellett volna venni.”* A kiváltó eset: a `berkiadamalerant/alespec-demo` PR #1 köre (run `38711203105`, 51 perc) a validálás zöldje után a CE8-ban `exit 2`-vel állt meg, mert a `conventions.md` `Merge típusa` mezőjében magyarázó farok állt. A kör a `list23` családba tartozik (a `list23.4`/`23.5` CI-belépőjének és ciklusvégének folytatása). Kiinduló `main`: `8c4cc61`.

## 1. A kör hatóköre

**Benne van:**

1. **Egy közös lista és ellenőrző** a `conventions.md` kötött értékkészletű mezőire (mező · szakasz · megengedett értékek · a pótlás parancsa), a `doc_parsers.py`-ban; a meglévő saját olvasóval bíró mezők (deploy, HTTPS, Sonar) a saját olvasójuk szabályát adják, nem másolatot.
2. **A fázis belépője** (`main-ahead-check.py`) minden fázisban megáll a hibás értéken, a javaslattal és a `/as-project-setup <szakasz>` paranccsal; a CI `CE-PRE`-je ugyanebből a hívásból kapja (a `--format-only` mód bővül).
3. **Új script, `conventions-check.py`:** `values` (a teljes fájl ellenőrzése, `--json`-nal a `frissítés` táblájához) és `get <mező>` (a normalizált érték a CE8-nak).
4. **A `00`** új lezáró pontja a teljes fájlra (első futás, szakasz-újrafuttatás és `frissítés` egyaránt), a `frissítés` ág „többi literál” tétele a script kimenetéből; **a sablon** kimondja, hogy a kötött mezőben csak az érték áll.
5. **A CE8** a merge-típust a közös olvasóból veszi (az awk `merge_type` megszűnik), és a megállásai PR-kommentet és értesítést adnak, a zöld pipa megtartásával.
6. **A kiinduló állapotok** gépi átírása (a 24 bundle `conventions.md`-jében a `Merge típusa` / `Merge type` farka), a referencia-jegyzék elfogadása, token nélküli tesztesetek.
7. **Bizonyíték a demón**, token nélkül: a demó `feature/cycle-01-health` ágának másolatán az új belépő és a `conventions-check.py` megtalálja a `conventions.md:82` hibáját, a javaslattal.

**Nincs benne:**

- a zöld pipa jelentésének változása — marad a validálásé, mert a CE9 erre épít (`prompts/ci/ci-run-review-merge.sh:41-43`, `:879-888`);
- a mezők tartalmának (nem értékkészletének) ellenőrzése: például az `Authentication` (`CLI (…) | token (env var név) | SSH`) szabad szöveget hordoz (`token (env var név): \`GH_TOKEN\` — …`), ezért nem kerül a listára;
- a mezők alkalmazhatóságának szabálya (például `Skip PR validation if unchanged` csak `PR submission: yes` mellett számít) — az `n/a` elfogadott érték, a viszonyt ez a kör nem méri;
- az Azure CE8 (UNDER DEVELOPMENT, `ci-run-review-merge.sh:1177-1182`);
- a helyi `09` / `09b` merge-típus olvasása (a skill szövege olvassa; a belépő ezután garantálja, hogy a mező tiszta érték);
- a CI többi `rm_field`-olvasója (`PR submission`, `Skip PR validation if unchanged`, `Notification channel`, `ci-run-review-merge.sh:178-192`) — a `CE-PRE` a drága lépés előtt már a tiszta értéket garantálja; a bash olvasók egységesítése külön kör;
- a demó PR #1 tényleges beolvasztása a GitHubon: a demó pipeline-ja az ale-spec `main`-jét klónozza (a job naplója, `git clone --depth 1 "…${ALESPEC_REPO_URL#https://}"`), ezért az új keret ott csak a beolvasztás után fut — ez a `-tasks.md` D. szakaszában a Felhasználó lépése.

## 2. A mért állapot (2026-10-15, `main` `8c4cc61`)

**A kiváltó futás** (`gh run view 38711203105 -R berkiadamalerant/alespec-demo --log`):

- CE1–CE7/b zöld: léptetés `0.0.0` → `0.1.0`, `as-validate` (antigravity, `gemini-3.1-pro-high`) `VERDICT: PASS`, a 07-validate kapu `EREDMÉNY: OK`, push `4d684f2`, pipa `success`, roadmap-lezárás push `2162a86`.
- CE8: `HIBA: a conventions.md Merge stratégia → Merge típusa értéke 'merge commit, hogy a ciklus ága a történetben is látsszon' (squash | merge commit | rebase).` → `exit 2`.
- A hibaágon futó `ci-status.sh failure --only-if-missing`: „már kint van (success) … nem írom felül”. A PR #1 `OPEN MERGEABLE`, az utolsó komment 2026-10-14 17:39-es (egy korábbi futásé) — erről a megállásról a PR-en semmi nem látszik.
- A demó `conventions.md:82` (`feature/cycle-01-health`): `- **Merge típusa:** merge commit, hogy a ciklus ága a történetben is látsszon`; a bemenete `demo-input/conventions.md:83` (`main`): `merge commit (\`git merge --no-ff\`), hogy …`. A frissítés commitja `13be54b` („chore(conventions): frissítés a formátum 4-re”, 2026-10-15 09:11Z), a PR-kör 09:12Z-kor indult.

**A CI olvasója és a CE8** (`prompts/ci/ci-run-review-merge.sh`):

- `merge_type()` (`:229-241`): a `**Merge típusa:**` / `**Merge type:**` utáni teljes sort veszi (backtick le), a `|`-t tartalmazó sort kihagyja; a `case` (`:1190-1196`) csak `squash` · `merge commit` · `merge` · `rebase` értéket fogad.
- A CE8 (`ce8_merge`, `:1170-1236`) nem nulla kilépései sima `exit`-ek, `ce_fail` nélkül: `:1181` (nem GitHub, Azure — UNDER DEVELOPMENT), `:1186` (nincs PR), `:1195` (merge-típus), `:1202` (a PR állapota nem kérdezhető le, `exit 1`), `:1206` (`CLOSED`), `:1214` (`DIRTY`), `:1215` (`BEHIND`), `:1235` (a `gh pr merge` bukott, `exit 1`). A `exit 0` ágak (fork `:1176`, `MERGED` `:1205`, draft `:1210`, jóváhagyásra vár `:1222`, beolvasztva `:1232`) rendben vannak.
- A `ce_fail` (`:428-461`): léptetés vissza → bizonyíték push → piros pipa (`ci-status.sh failure`) → `pr_comment` (`:373-398`, a `pr-round.py comment` a validálási kör szövegével) → `notify fail` → `exit`. A CE8-ban a piros pipa és a léptetés visszaállítása hibás volna (a validálás zöld, a pipa a CE9 rövidítése).
- A `CE-PRE` első próbája (`:649-657`): `main-ahead-check.py --format-only`; nem nulla kódnál a kimenet minden sora `✗`-sorként, `bad=1` → a CE-PRE `exit 2`, az ágens nem indul. Többsoros kimenetet már kezel.
- A `CE2` kötelező scriptjei (`:555-561`): a `conventions-check.py` nincs köztük (még nem létezik).
- A CI többi review-and-merge olvasója a `rm_field` (`:178-192`); a `skip_decision` (`:981-995`) a `Skip PR validation if unchanged` értékét pontosan `yes`-hez méri — egy `yes — megjegyzés` csendben `run` (a validálás lefut); a `pr_submission` (`doc_parsers.py:1228-1237`) viszont az első szót veszi (`split()[0]`). **A három olvasó háromféleképpen tűri a farkot.**

**A helyi ellenőrzés** (`prompts/scripts/doc_parsers.py`):

- A `conventions.md`-ből script ma ennyit mér: a formátum-jelölő (`format_marker`, `:1324`), a hiányzó nem-mag szakaszok (`missing_sections`, `:1377`), az `undecided` mezők (`undecided_fields`, `:1392`; `UNDECIDED_FIELDS` `:1251-1266`). **A kötött értékű mezők értékét egyik sem nézi.**
- Saját, szigorú olvasóval bíró kötött mezők: `HTTPS mindenhol` (`https_everywhere`, `:735-757`: `igen` · `nem — <indok>` · `undecided`, ismeretlen → `errors`), a deploy két állapot-mezője és a próba-telepítés módja (`deploy_state`, `:552`; `DEPLOY_VALUES` `:484`), a `Sonar mode in cycle` / `in CI` (`sonar_common.read_mode` `:153`, `read_ci_mode` `:232`; `MODES` `:78`). Ezek csak a saját fogyasztójuknál, későn szólnak.
- A `read_review_and_merge` (`:1198-1222`) a `|`-t tartalmazó értéket kihagyja; olvasói: `notify.py:111`, `cycle-status.py:254,547`, `sonar_common.py:693`, `doc_parsers.py:1230,1450`.

**A fázis belépője** (`prompts/scripts/main-ahead-check.py`):

- Lépések (`main`, `:468-520`): `format_gate` (`:322`) → (a `report-bug` itt kilép) → `suspension_gate` (`:335`) → `fields_gate` (`:347`, a `SKILL_REQUIRED_FIELDS` szerint) → `quick_flow_gate` → előresietés. A `FORMAT_EXEMPT = {"project-setup"}` (`:113`), `WARN_ONLY = {"cycle-status"}` (`:125`). Az `EXEMPT` (`:117-124`, köztük a `merge`, `merge-deploy-test`) csak az előresietés-lépést érinti; az 1–3. lépés a ciklusvégen is fut.
- `check_format_only` (`:307-319`): csak a jelölő; sikerkor a szám, régi jelölőnél `exit 1` a `mac_old_format_ci` szöveggel.
- A quick-flow és az apró út is ezt hívja (a `context-check` blokk, illetve `main-ahead-check.py --skill as-small-change`) — a belépő bővítése a quick-flow szövegét nem növeli (7/q).

**A `00`** (`prompts/skills-hu/00-project-setup.md`, 278 sor; az `-en` pár azonos szerkezetű):

- A `frissítés` ág (`:172-192`): „**a többi literál** — ha egy mező a mai sablonban kötött értékkészletű, és a mostani értéke nem abból való, javaslatot teszel” (`:180`) — ágensi ítélet, script nélkül; „a próbák **csak a megváltozott sorokra** futnak” (`:188`); „a többi szakasz pontjait nem futtatod újra” (`:191`). A demón a `Merge típusa` sora nem változott — semmi nem nézte meg.
- A lezárás minőségi pontjai (`:218-260`) szakaszonként futtatnak scriptet (`sonar_common.py check`, `run-tests.py --deploy-state`, `notify.py --dry-run`); a kötött mezők értékére nincs pont. A `9.` pont (`:235`) a Review and merge ellentmondásmentességét az ágens ítéletére bízza.
- A sablon (`prompts/lang/hu/00-project-setup.md`): a kötött mezők `a | b | c` alakban — `Szolgáltató` (`:105`), `Merge típusa` (`:109`), `PR submission` (`:124`), `SDD mode` (`:125`), `Skip PR validation if unchanged` (`:126`), `Notification channel` (`:127`); az `en` pár (`prompts/lang/en/00-project-setup.md:105-127`) ugyanez, a `Provider` értéke `Local (no PR)`. **Sehol nem áll, hogy a mezőben csak az érték állhat.** A szakasz `n/a`-ja No-VCS-ben: `:151`.
- Mezőnév-kulcsok (`prompts/lang/status-keys.json`): `f_provider` (`Szolgáltató` / `Provider`), `f_merge_type` (`Merge típusa` / `Merge type`); a Review and merge mezőnevei angol literálok (`doc_parsers.py:1191-1193`).

**A keret saját futása is farkat ír** (a 24 kiinduló állapot `conventions.md`-je, `tests/states/after-*/{hu,en}.bundle`, a `head` commiton; a parancs: a bundle klónja a scratchpadbe, `grep` a hat mezőre):

- mind a 24: `Merge típusa: merge commit (közvetlen, helyi \`git merge\` a \`main\`-be)` / `Merge type: merge commit (direct \`git merge\` into \`main\` on the developer machine)`; `Szolgáltató: Lokális (nincs PR)` / `Provider: Local (no PR)`; `PR submission: no`; `SDD mode: isolated`; `Skip PR validation if unchanged: n/a`; `Notification channel: none`.
- Tehát a `00` a sablon szerint is zárójeles farkat ír, és a `Skip PR validation if unchanged` értéke `n/a` — a sablon `yes | no | undecided` készletén kívül, a `:151` szabálya szerint viszont érthető.

**Tesztek:**

- `T0/scripts` (`tests/lib/t0scripts.py`): `main-ahead-check` esetek (`:111-140`), a `CE-PRE` esetei `ci-run-review-merge.sh --local --dry-run`-nal (`:960-1060`, `_ce_setup`, `_ce_run`); `REQUIRED_SCRIPT_CASES` (`:2910`).
- A `gh`-csonk (`tests/tools/gh`): `pr merge`, `pr comment`, commit-státuszok (`:335-345`); a `mergeStateStatus` rögzítetten `CLEAN` (`:220`) — `DIRTY` / `BEHIND` ma nem állítható elő.
- A referencia-jegyzék (`tests/golden/manifest.txt`): minden telepített keretfájl hash-e — új script és módosított fájlok mellett elfogadás kell (`--type smoke --level 0 --accept`).

## 3. Döntések

- **`L23.6-D1` — egy közös lista, egy ellenőrző** (a brainstorm (a) döntése, 2026-10-15). A `doc_parsers.py`-ban `BOUND_FIELDS`: mező-kulcs → (szakasz `sec`-kulcsa, a mezőnév — `fld`-kulcs, ha van, különben az angol literál —, a megengedett értékek, a `/as-project-setup` szakasz-argumentuma); és `bound_field_errors(text)` → tételenként `{mező, szakasz, talált, megengedett, javaslat, parancs}`. A meglévő saját olvasóval bíró mezők (`HTTPS mindenhol`, a deploy két állapota és a próba-telepítés módja, a két Sonar-mező) a saját olvasójuk hibáit adják a listába — **az értékkészlet egy helyen él**: a Sonar `MODES` tuple-jét a `bound_field_errors` importálja vagy a `doc_parsers`-be kerül, és a `sonar_common` onnan veszi (a körkörös import elkerülésével; a döntés a `P1`-é, a mérce: egy készlet, egy definíció). A hiányzó mező nem ennek a dolga (azt a `missing_sections` / az `undecided` útja és a saját olvasók mérik). A listát a `P1` a sablon mindkét nyelvén `a | b | c` és `` `a` · `b` `` alakú mezőinek felmérésével zárja; biztosan rajta: `Szolgáltató`/`Provider`, `Merge típusa`/`Merge type`, `PR submission`, `SDD mode`, `Skip PR validation if unchanged`, `Notification channel`.
- **`L23.6-D2` — az elfogadott alak: csak az érték.** A mező értéke a megengedett értékek egyike (kis-nagybetűtől és a körülvevő backticktől függetlenül), utána legfeljebb a sablon saját `_(…)_` súgója; minden más farok (vessző, zárójel, gondolatjel utáni szöveg) hiba. A megjegyzés a mező alatti, behúzott külön sorba kerül. **Indok (mérés):** a három olvasó háromféleképpen tűri a farkot (`merge_type` awk: hiba; `skip_decision`: csendben `run`; `pr_submission`: az első szó) — a szigorú alak az egyetlen, amelyet mindegyik ugyanúgy ért; a `nem — <indok>` / `not-needed — <indok>` alak csak ott marad, ahol a sablon kéri, és a mező saját olvasója méri. A **javaslat**: ha a talált szöveg egy megengedett értékkel kezdődik (a leghosszabb egyezés), a javaslat az az érték, a farok a megjegyzés-sorba; különben nincs javasolt érték, csak a megengedett készlet.
- **`L23.6-D3` — az `n/a` elfogadott** a `D1` hat Review-and-merge / Merge-stratégia mezőjén, az `SDD mode` kivételével (az mindig a `.ci/` mappából jön, `list23.4`). **Indok:** a sablon No-VCS-ben az egész szakaszt `n/a`-nak írja (`prompts/lang/hu/00-project-setup.md:151`), és a keret saját futása a nem alkalmazható `Skip PR validation if unchanged`-re `n/a`-t ír (a 24 kiinduló állapot). Az alkalmazhatóságot ez a kör nem méri (1. szakasz).
- **`L23.6-D4` — a belépő minden fázisban megáll** (`Q1` = (a), 2026-10-15). A `main-ahead-check.py` új lépése a formátum után, a `report-bug` kilépése előtt: `values_gate` — hibás értéknél `⛔` + mezőnként egy sor (mező · szakasz · talált · megengedett · javaslat) + a `/as-project-setup <szakasz>` parancs, `exit 1`. Kivétel a `project-setup` (ő javítja — a `FORMAT_EXEMPT` mintájára) és a `report-bug` (a hibát akkor is rögzíteni kell, ha a konvenció hibás); a `cycle-status` csak figyelmeztet (`WARN_ONLY`). A `--format-only` mód (a CI `CE-PRE`-je) ugyanezt nézi a jelölő után, CI-re szabott szöveggel, `exit 1`-gyel; a CE-PRE-ben ehhez nem kell kódváltozás (a `:649-657` minden nem nulla kódot `✗`-sorokká alakít).
- **`L23.6-D5` — új script: `prompts/scripts/conventions-check.py`.** `values [--conventions <út>] [--json]` → `exit 0` tiszta · `1` hibás érték (a `D4` sorai, vagy JSON) · `2` nincs `conventions.md`; `get <mező-kulcs> [--conventions]` → a normalizált érték egy sorban (`exit 0`), hibás vagy hiányzó értéknél `exit 1` a hiba sorával. Minden kiírt szöveg `ui` kulcs (`cc_*`). A `main-ahead-check.py` nem hívja, hanem importálja a `doc_parsers.bound_field_errors`-t (egy szabály, két belépő). **Indok:** a `00` lezárásának és a `frissítés` táblájának gépi lista kell (`--json`), a CE8-nak egy olvasó (`get`), és egyik sem a fázis belépőjének a dolga.
- **`L23.6-D6` — a `00`** (mindkét nyelven, `prompts/skills-{hu,en}/00-project-setup.md`): (1) új minőségi pont a lezárás előtt — `conventions-check.py values` `exit 0`, **mindig a teljes fájlra**, az első futáskor, a szakasz-újrafuttatáskor és a `frissítés` ágon is (kimondott kivétel a `:191` „a többi szakasz pontjait nem futtatod újra” szabálya alól); hibánál a javasolt érték egy jóváhagyással a helyére, a farok a megjegyzés-sorba; (2) a `frissítés` ág „többi literál” tétele (`:180`) a `conventions-check.py values --json` kimenetéből építi a táblasort (mező · mostani érték · javasolt érték · indok), nem ágensi ítéletből; (3) a mezőket író utasítások (a mag git-kérdése, a T03, a javasolt értékes tábla) kimondják: a kötött mezőbe csak az érték kerül.
- **`L23.6-D7` — a sablon** (`prompts/lang/{hu,en}/00-project-setup.md`): a `## Merge stratégia` és a `## Review and merge` szakasz magyarázó sora kimondja, hogy a kötött mezőben csak a felsorolt értékek egyike áll, a megjegyzés a mező alatti külön sorba kerül (egy példával: `merge commit` + alatta `_a ciklus ága a történetben is látsszon_`), és hogy ezt a fázis belépője ellenőrzi.
- **`L23.6-D8` — a CE8 a közös olvasóból olvas:** a `merge_type()` awk (`:229-241`) megszűnik; a CE8 a `conventions-check.py get merge-type` kimenetét képezi le (`squash` → `--squash`, `merge commit` → `--merge`, `rebase` → `--rebase`); a `CE2` kötelező scriptjei közé a `conventions-check.py` (`:555-561`). A `CE-PRE` után a hibás érték ide már nem jut el — a CE8 ága védőháló.
- **`L23.6-D9` — a CE8 megállásai a PR-en** (a brainstorm (a) döntése, 2026-10-15): új `ce8_stop <kód> <ok> <folytatás>` függvény — PR-komment (`gh pr comment`, a szöveg `ui` kulcsokból: az ok, a folytatás pontos lépése, a futás URL-je), `notify fail` ugyanezzel, **piros pipa nélkül és a léptetés visszaállítása nélkül** (a validálás zöld, a pipa a CE9 rövidítése: az újrafuttatás egyenesen a CE8-ra ugrik), a kilépő kód változatlan. Hívói: `:1186` (nincs PR — csak értesítés, komment nincs hová), `:1195`, `:1202`, `:1206`, `:1214`, `:1215`, `:1235`. Az `:1181` (Azure) kimarad. A folytatás esetenként: `DIRTY` → az ütközés feloldása a forrás-ágon (új push, teljes kör); `BEHIND` → a job újrafuttatása; `CLOSED` → a PR újranyitása; a merge-típus → `conventions.md` javítása (`/as-project-setup review-and-merge`) és push; a PR állapota / a `gh pr merge` bukása → a job újrafuttatása (a CE9 a CE8-ra ugrik), a `gh` kimenetével. Forkos PR-en (`FORK=1`) a CE8 nem ér idáig (`:1173-1176`).
- **`L23.6-D10` — a kiinduló állapotok gépi átírással** (a `L23.4-D12` mintájára, token nélkül): a 24 bundle `conventions.md`-jében a `Merge típusa` / `Merge type` sora `merge commit`, alatta a megjegyzés-sor a régi zárójeles szöveggel; más mező nem változik (a `Skip PR validation if unchanged: n/a` a `D3` szerint érvényes). A `T0/states/*` a mai belépőn méri az állapotokat — átírás nélkül piros volna. A futás és a parancs a Naplóba.
- **`L23.6-D11` — tesztek, token nélkül:** `T0/scripts/conventions-check/*` (tiszta fájl; farok javaslattal; ismeretlen érték javaslat nélkül; `n/a`; hiányzó fájl `exit 2`; `get` tiszta és hibás értékre; a meglévő olvasójú mező — HTTPS — hibája a listában); `T0/scripts/main-ahead-check/*` (hibás értéken `exit 1` a paranccsal; `project-setup` és `report-bug` átmegy; `cycle-status` `⚠`, `exit 0`; `--format-only` `exit 1` a CI-szöveggel); egy `CE-PRE` eset (`_ce_setup` + `--local --dry-run`: a hibás `Merge típusa` `✗` és `exit 2`); egy CE8-eset a `gh`-csonkkal (a head SHA-n `success` státusz → CE9 → CE8, a csonk új `GH_STUB_MERGE_STATE` változójával `DIRTY`: PR-komment van, `failure` státusz nincs, `exit 2`); `REQUIRED_SCRIPT_CASES` += `conventions-check`.
- **`L23.6-D12` — a záró próba token nélkül:** T0 + T1 + T1′ (`--type full --level 0 --level 1 --level 1p`), a `list23.4`/`23.5` mintájára — a Felhasználó állandó szabálya (T2/T3 csak kérésre).

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| `Q1` | Melyik fázist állítsa meg a belépő hibás kötött értéken: (a) mindet, (b) csak a mezőt igénylőt (`SKILL_REQUIRED_FIELDS`), (c) csak figyelmeztessen? | lezárva (2026-10-15) | (a) — minden fázist | `L23.6-D4` |

## 5. Végrehajtási csomagok

- **`P1` — a közös lista és ellenőrző** (`D1`, `D2`, `D3`): `prompts/scripts/doc_parsers.py` (`BOUND_FIELDS`, `bound_field_errors`, a normalizáló, a javaslat-képzés; a meglévő olvasók hibáinak bekötése; a Sonar-készlet egy helyen — `prompts/scripts/sonar_common.py`, ha a definíció költözik); a sablon mindkét nyelvének felmérése (a lista a felméréssel zárul, a Naplóba a mért mezők); `prompts/lang/status-keys.json` (`ui`: `dp_bound_*`).
- **`P2` — a `conventions-check.py`** (`D5`): `prompts/scripts/conventions-check.py` (`values`, `values --json`, `get`; `--help`), `ui` kulcsok (`cc_*`); `tests/lib/t0scripts.py` — a `conventions-check` esetei és a `REQUIRED_SCRIPT_CASES`.
- **`P3` — a belépő** (`D4`): `prompts/scripts/main-ahead-check.py` (`values_gate` a sorrendben, a kivételek, a `--format-only` bővítése), `ui` kulcsok (`mac_bad_value*`, a CI-szöveg); `tests/lib/t0scripts.py` — a belépő esetei és a `CE-PRE` esete.
- **`P4` — a `00` és a sablon** (`D6`, `D7`): `prompts/skills-hu/00-project-setup.md`, `prompts/skills-en/00-project-setup.md`, `prompts/lang/hu/00-project-setup.md`, `prompts/lang/en/00-project-setup.md`.
- **`P5` — a CE8** (`D8`, `D9`): `prompts/ci/ci-run-review-merge.sh` (a `merge_type` törlése, a `get` hívása, a `CE2` lista, `ce8_stop`, a fejléc lépés-táblájának CE8-sora), `ui` kulcsok (`cirm_*`); `tests/tools/gh` (`GH_STUB_MERGE_STATE`); `tests/lib/t0scripts.py` — a CE8-eset.
- **`P6` — a kiinduló állapotok és a referencia-jegyzék** (`D10`): a 24 bundle gépi átírása (`tests/states/after-*/{hu,en}.bundle` + `.json` `head`), `python3 tests/run-framework-test.py --type smoke --level 0 --accept` (`tests/golden/manifest.txt`).
- **`P7` — a dokumentáció** (9. szakasz), mindkét nyelven, és a meta-prompt.
- **`P8` — a próbák** (6. szakasz): a demó-bizonyíték (`E7`), a záró keret-teszt (`D12`).

## 6. Elfogadási próbák

- **`E1`** — `conventions-check.py values` egy scratchpad-másolaton: a sablon szerinti tiszta fájl `exit 0`; a `Merge típusa: merge commit, hogy …` sor `exit 1`, a sorában a mező, a talált érték, a megengedett készlet és a javaslat (`merge commit`) és a `/as-project-setup review-and-merge` (vagy a `P1` által rögzített szakasz-argumentum) parancs; `Merge típusa: fast-forward` javaslat nélkül; `Skip PR validation if unchanged: n/a` tiszta; `SDD mode: n/a` hiba; `conventions.md` nélkül `exit 2`. A `--json` ugyanezeket a tételeket adja.
- **`E2`** — `conventions-check.py get merge-type`: `merge commit` → kimenet `merge commit`, `exit 0`; farkos érték → `exit 1`.
- **`E3`** — `main-ahead-check.py --skill as-write-spec` a hibás `Merge típusa` mellett `exit 1`, a `⛔` sorral és a paranccsal; `--skill as-project-setup` és `--skill as-report-bug` átmegy; `--skill as-cycle-status` `⚠`, `exit 0`; `--format-only` `exit 1`, a CI-szöveggel; tiszta fájlon mind változatlan (`exit 0`).
- **`E4`** — a `CE-PRE` (`ci-run-review-merge.sh --local --dry-run`) a hibás `Merge típusa` mellett `✗`-sorral és `exit 2`-vel áll meg, az ágens előtt.
- **`E5`** — a CE8-eset a csonkkal: `DIRTY` → a csonk állapotában egy új PR-komment (az ok és a folytatás), `failure` státusz nincs a head SHA-n, `exit 2`; a `merge commit` értékkel `CLEAN` mellett `gh pr merge --merge` hívás a csonk naplójában. `grep -n "merge_type()" prompts/ci/ci-run-review-merge.sh` üres.
- **`E6`** — a `T0/states/*` zöld az átírt bundle-ökkel; a 24 állapot `conventions-check.py values`-a `exit 0`.
- **`E7`** — a demó-bizonyíték, token nélkül: az `alespec-demo` `feature/cycle-01-health` ágának klónja a scratchpadbe (`gh repo clone` vagy `git clone`, csak olvasás), a keret telepítése rá az `improve-list23.6` ágról (`./install.sh --platform antigravity --path <klón> --force --sdd-mode centralized --ci-agent antigravity`, a demó telepítésének mintájára); `conventions-check.py values` és `main-ahead-check.py --format-only` a klónban `exit 1`, a `conventions.md:82` sorára a `merge commit` javaslattal. A demó repójába nem írunk.
- **`E8`** — a dokumentáció söprése: `grep -rn "merge_type()" prompts docs` üres; a 9. szakasz minden sora átvezetve mindkét nyelven; `lang-parity-check.py` (default + `--strict`), `product-text-check.py --check`, `docs-tree-check.py`, `improvement-status.py --check` zöld.
- **`E9`** — a záró keret-teszt zöld (6.1).

### 6.1 Tesztelés

A kör egy közös modult (`doc_parsers.py`), két belépő-scriptet (`main-ahead-check.py`, az új `conventions-check.py`), a CI-belépőt és a `00` szövegét érinti, és a kiinduló állapotokat gépileg átírja. **Típus: token nélküli** — T0 + T1 + T1′ (`L23.6-D12`, a Felhasználó szabálya). A `T0/scripts` új esetei (`D11`) a script-ágakat, a `T0/states` az átírt állapotokat, a T0 referencia-jegyzéke az új és a módosított telepített fájlokat méri; a T1 a CI `--selftest`-et és a telepítő ágait (a `CE2` listája ott is fut). A számolt `--auto` hatókör ennél bővebb (a `doc_parsers.py` minden skill scriptjének függősége, a `prompts/ci/` a T2/T3 CI-eseteit is kérné): a T2/T3 kimarad — indok: a változás determinisztikus script-viselkedés, és minden új ága token nélküli T0-esetet kap; a `00` szövegének változását (`P4`) a T0 telepítési és paritás-ellenőrzése méri, a viselkedését a `conventions-check.py` kapuja. Ha a T2/T3 kell, a Felhasználó kéri.

A futás: `python3 tests/run-framework-test.py --type full --level 0 --level 1 --level 1p --plan improvements/improvement-cycles/improve-list23.6.md` (T0 + T1 + T1′). Ez `dev` futás (a szűkítő kapcsolók miatt); a `can-merge` `--auto` feltételét — a `list23.4`/`23.5` mintájára — a Felhasználó oldja fel. Felmentett `skip` nincs. A bukott T0-esetek munkamappáit (`/tmp/alespec-ft-*`) a futás után törölni kell.

```framework-test
type: auto
paths:
  - prompts/scripts/doc_parsers.py
  - prompts/scripts/sonar_common.py
  - prompts/scripts/conventions-check.py
  - prompts/scripts/main-ahead-check.py
  - prompts/ci/ci-run-review-merge.sh
  - prompts/lang/status-keys.json
  - prompts/lang/hu/00-project-setup.md
  - prompts/lang/en/00-project-setup.md
  - prompts/skills-hu/00-project-setup.md
  - prompts/skills-en/00-project-setup.md
  - tests/lib/t0scripts.py
  - tests/tools/gh
  - tests/states/
  - tests/golden/manifest.txt
  - docs/hu/conventions.md
  - docs/en/conventions.md
  - docs/hu/quality-gates.md
  - docs/en/quality-gates.md
  - docs/hu/skills-and-agents.md
  - docs/en/skills-and-agents.md
  - docs/hu/centralized-ci.md
  - docs/en/centralized-ci.md
  - docs/hu/troubleshooting.md
  - docs/en/troubleshooting.md
  - docs/hu/upgrade.md
  - docs/en/upgrade.md
  - ale-spec-directory-structure.md
  - improvements/meta-improve-prompts.md
extra: []
skip_exemptions: []
refresh_states:
  - after-00
  - after-01
  - after-02
  - after-03a
  - after-03b
  - after-04
  - after-05
  - after-06
  - after-07
  - after-08
  - after-09
  - after-qf
```

**A `--auto --dry-run` hatóköre** (`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list23.6.md`, 2026-10-15, a végleges tervvel): a futtató számolt hatóköre a **teljes mátrix** (T0–T3 minden skillre, minden platformon, a négy nyelvpáron) — okai: a `status-keys.json`, a `doc_parsers.py` és a `main-ahead-check.py` minden skill függősége (26 skill, ≥ 33%), a `tests/tools/gh` a futtató magja, a `prompts/ci/ci-run-review-merge.sh` a CI-eseteket kéri; **1190 eset, ~38 perc**. A terv (`T0; T1; T1′`) szűkebb, ezért `--auto`-val a bővebb futna; a kör ebből a token nélküli részhalmazt futtatja: `--type full --level 0 --level 1 --level 1p --dry-run` → **587 eset, ~4 perc** (becslés). A `conventions-check.py`-ra a dry-run ma „egyetlen skill sem hivatkozza (T0)” — a `P4` után a `00` hivatkozza.

## 7. Napló

- 2026-10-15 — felvétel a `brainstorm: 04` munkafájlból (`improvements/brainstorm/04-demo-pr-round-merge-tipusa.md`); a tényeket a `main` `8c4cc61`-en újramérve (2. szakasz). Új mérés a brainstormhoz képest: a keret saját 24 kiinduló állapota is zárójeles farkat ír a `Merge típusa` mezőbe, és a `Skip PR validation if unchanged` értéke `n/a` (→ `D3`, `D10`); a CI három olvasója háromféleképpen tűri a farkot (→ `D2`).
- 2026-10-15 — `Q1` lezárva: (a) — a belépő minden fázisban megáll (`D4`).

## 8. Végrehajtási utasítás

1. A sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8`; csomagonként egy commit (`feat|test|docs: improve-list23.6 Pk — <egy félmondat>`), a `-tasks.md` pipájával és egy Napló-sorral.
2. Minden commit előtt a kötelező ellenőrzések (`improvements/framework-development.md` 1.): `lang-parity-check.py` (default + `--strict`), `product-text-check.py --check`, `docs-tree-check.py`, `improvement-status.py --check`; script-csomagnál a saját T0-esetek (`python3 tests/run-framework-test.py --type smoke --level 0`).
3. Minden új kiírt szöveg `ui` kulcs, mindkét nyelven (`status-keys.json`); a shellben `ui_text <kulcs> '<magyar tartalék>'`.
4. A `P6` a bundle-öket gépi scripttel írja át (a scratchpadben, nem a repóban maradó eszközzel); a parancs, a darabszám és az ellenőrzés (`E6`) a Naplóba.
5. A `E7` a demó repójába nem ír: klón a scratchpadbe, telepítés a klónra; a push és a PR-kör a `-tasks.md` D. szakaszában a Felhasználóé.
6. Tokent használó próba nem fut.
7. **Megállás:** ha a `P1` felmérése olyan kötött mezőt talál, amelynek a meglévő olvasója a `D2` alaktól eltérő alakot fogad el (a farkot értelmezi), a csomag megáll, és kérdés kerül a 4. szakaszba; ha a Sonar-készlet egy helyre költöztetése körkörös importot okoz, a `P1` a `sonar_common`-ban hagyja, a `doc_parsers` onnan importál — és ezt a Naplóba írja.

## 9. Dokumentáció

Mérés: `grep -rln` a `Merge típusa|Merge type`, `CE8`, `CE-PRE`, `main-ahead-check`, `frissítés|/as-project-setup update` fogalmakra a `docs/hu`, `docs/en`, `README.md`, `README-HU.md`, `ale-spec-directory-structure.md`, `improvements/framework-development.md` fájlokban és a meta-promptban (2026-10-15).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/conventions.md` · `docs/en/conventions.md` | a mezők felsorolása — `Merge stratégia` (`:23`), és a `Formátum-jelölő` bekezdés (`:9`) | a kötött mezőben csak az érték áll, a megjegyzés külön sorban; a fázis belépője és a `00` ellenőrzi | `D2`, `D4`, `D6` |
| `docs/hu/quality-gates.md` · `docs/en/quality-gates.md` | „A terv kapui…” — „A fázis belépője (`main-ahead-check.py`)” (`:174-`) | új lépés a formátum után: a kötött mezők értéke (kivételek: `project-setup`, `report-bug`; `cycle-status` figyelmeztet); a `conventions-check.py` két módja | `D4`, `D5` |
| `docs/hu/skills-and-agents.md` · `docs/en/skills-and-agents.md` | a belépő bekezdése (`:40`) | a belépő sorolásában az új lépés | `D4` |
| `docs/hu/centralized-ci.md` · `docs/en/centralized-ci.md` | a lánc ábrája (`:205` CE-PRE, `:228` CE8), a `ci-run-review-merge.sh` belső működése (`:285-347`), Hibakezelés (`:1057-`) | a CE-PRE formátum-próbája a kötött mezőket is méri; a CE8 a `conventions-check.py get`-ből olvas; a CE8 megállása PR-kommentet és értesítést ad, a zöld pipa marad (miért: a CE9) | `D4`, `D8`, `D9` |
| `docs/hu/troubleshooting.md` · `docs/en/troubleshooting.md` | Tünet, ok, teendő (`:7-`) | új sor: „egy fázis megáll: a `conventions.md` … mezőjének értéke nem megengedett” → a javasolt érték, `/as-project-setup <szakasz>`; és: „a PR-kör zöld pipával megállt a beolvasztásnál” → a PR-komment folytatása | `D4`, `D9` |
| `docs/hu/upgrade.md` · `docs/en/upgrade.md` | a teendők táblája (`:14`, `:37` környéke) | új sor: frissítés után a belépő a régi, farkos mezőértéken megáll → `/as-project-setup frissítés` (a javaslat egy jóváhagyással) | `D4`, `D6` |
| `ale-spec-directory-structure.md` | a scriptek táblája (`:156` `main-ahead-check.py`, `:196` `ci-run-review-merge.sh`) | új sor: `conventions-check.py`; a `main-ahead-check.py` sorában az új lépés; a `ci-run-review-merge.sh` sorában a CE8 olvasója és megállása | `D4`, `D5`, `D8`, `D9` |
| `improvements/meta-improve-prompts.md` | a scriptek táblája (`doc_parsers.py`, `main-ahead-check.py`, `ci/ci-run-review-merge.sh` sor + új `conventions-check.py` sor), a `00` sora a prompt-fájlok táblájában, „A promptok aktuális állapota” (a kör összefoglalója a beolvasztáskor) | `list23.6`-bejegyzések | mind |
| `docs/hu/process-diagram.md` · `docs/en/process-diagram.md` | `:70` (`Merge … a Merge típusa szerint`) | **nem érintett** (mérve: a lokális merge leírása, a viselkedése nem változik) | — |
| `docs/hu/full-flow.md` · `docs/en/full-flow.md` | `:207` (a fő branch előresietése) | **nem érintett** (mérve: az előresietés-lépésről szól) | — |
| `README.md` · `README-HU.md` | — | **nem érintett** (mérve: a belépőt, a CE8-at és a `Merge típusa`-t nem írja le) | — |
| `improvements/framework-development.md` | — | **nem érintett** (mérve: a találatok a kör menetéről szólnak, nem a termék belépőjéről) | — |
