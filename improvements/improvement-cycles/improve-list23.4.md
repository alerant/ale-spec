# `list23.4` — A `list23.3` lezárása: dokumentáció, mechanikus próbák, a CI-belépő formátum-kapuja és az `agy` telepítőjének zaja

> **Állapot:** `Specifikáció alatt` (2026-10-14) — a kérdések lezárva, validálásra vár
> **Branch:** `improve-list23.4`
>
> **A cél** (a Felhasználó, 2026-10-14): a `list23.3` elmaradt részei és egy CI-napló zaja. A Felhasználó szavaival: *„majd később egy 23.3-ban javítod a dokumentációt”* · *„kezd el írni a 23.4-et, ezt tedd bele* [az `agy` telepítőjének `ERROR: logging before google.Init` sorai] *és a 23.3 elmaradt tesztelés is legyen benne, de tokent használó tesztelés nem lehet. És a 23.4 végén is csak mechanikus tesztelés lehet.”* A sorszám (`23.4`) a Felhasználó döntése (a `next-number --under 23` is ezt adja). Kiinduló `main`: `dd39e51`.

## 1. A kör hatóköre

**Benne van:**

1. **A `list23.3` dokumentációja** (a `list23.3` P6-ja, a 9. szakasza szerint): a `docs/{hu,en}` négy oldala és az `ale-spec-directory-structure.md` a két Sonar-mezőre; a meta-prompt sorai és a `list23.3` összefoglaló bekezdése.
2. **A `list23.3` elmaradt mechanikus próbái:** a T0 referencia-jegyzékének elfogadása (`--level 0 --accept`), a kiinduló állapotok újramérése a mai kapukon, a quick-flow mérete, és a token nélküli T0 + T1 + T1′.
3. **Az `agy` telepítőjének zaja** a minta-pipeline-ban és a `centralized-ci.md` receptjében: a telepítő kimenete fájlba, bukáskor kiírva.
4. **A CI-belépő formátum-kapuja** (Q1): a `CE-PRE` a `conventions.md` formátum-jelölőjét is nézze, a drága ágens-futás előtt.

**Nincs benne:**

- **tokent használó próba** (T2, T3, az élő PR-kör SonarCloud ellen — a `list23.3` P7-je): a Felhasználó döntése; az élő próba egy későbbi körbe vagy a Felhasználó kezébe kerül;
- **az `alespec-demo` átvezetése** (`/as-project-setup frissítés`, a workflow `agy`-lépése): az a demo repója, a Felhasználó végzi — a lista csak a teendőt rögzíti (2.4);
- a jegyzet többi tétele (a PR-nyitás tokenje, a telepítő CI/CD-kezelése, a bug-report issue-ból): külön kör.

## 2. A mért állapot (2026-10-14, `main` `dd39e51`)

### 2.1 A `list23.3` dokumentációja

- A régi mezőnevek (`git grep -P 'Sonar mode(?! in)|Sonar in CI'`): `docs/{hu,en}/centralized-ci.md` 8–8 találat (a kész-tábla Sonar-sora `:12`, a CI-változók táblája `:320`, `:338`, „A Sonar üzemmódja kimondott mező” `:346`, a 12–13. recept `:604`, `:632`, a hibatábla `:765`); `docs/{hu,en}/conventions.md` 2–2 (`:18`, `:31`); `docs/{hu,en}/quality-gates.md` 5–5 (`:7`, `:9`, `:19`, `:20`, `:29`); `ale-spec-directory-structure.md` 2 (`:167`, `:168`). A `README.md`, a `README-HU.md` és az `improvements/framework-development.md` 0 találat.
- A `docs/{hu,en}/upgrade.md` „Mit szeretnél?” táblájának `frissítés` sora (`:14`) a főverzió-váltást általában írja; a `3`-as jelölő (a két Sonar-mező) nem szerepel.
- A meta-prompt: a scriptek táblájában a `sonar-gate.py` (`:151`), a `static-checks.py` (`:161`), a `ci/ci-run-review-merge.sh` (`:174`), a `secrets_env.py` (`:179`), a `sonar_common.py` (`:181`) sora, a prompt-táblában a `00-project-setup` sora (`:106`); „A promptok aktuális állapota” utolsó bejegyzése a `list23.2` (`:451`) — a `list23.3`-é hiányzik.

### 2.2 A `list23.3` mechanikus próbái

- A `list23.3` Naplója szerint (2026-10-14) a P4 után a T0 Sonar-esetei, a T1 és a T1′ zöld volt; piros a T0 referencia-jegyzéke (144 `T0/install/*` eset — a változott scriptek, szándékos) és a két `T0/states/after-00` állapot (a P5 átírta, újramérés nélkül). A záró teszt nem futott, a jegyzék nincs elfogadva: a mai `main`-en a `T0/install/*` piros.
- A bukott T0-esetek megtartják a munkamappájukat (`/tmp/alespec-ft-*`): a 144 jegyzék-eltérésnél futásonként ~5 GB; a `list23.3` alatt a lemezkvóta egyszer betelt.

### 2.3 Az `agy` telepítőjének zaja

- A minta (`prompts/ci/pipelines/github-pr-round-antigravity.example.yml:111–114`) és a recept (`docs/{hu,en}/centralized-ci.md:695`) a telepítőt közvetlenül futtatja: `curl -fsSL https://antigravity.google/cli/install.sh | bash`.
- Mérve (a demo `38607666106` futásának naplója, 2026-10-14): a telepítő 8 sort ír `ERROR: logging before google.Init: I1014 …` alakban — mind INFO-sor (`I`), a tartalmuk sikert jelent (PATH beállítva). Az előtagot a Go `glog` könyvtára írja, ha a program a beállítása előtt naplóz; kapcsolóval nem némítható. Az `agy -p` futás közben ilyen sor nem volt (a napló többi része `stream-json`).

### 2.4 A demo futása: a formátum-kapu késve szól

- A demo (`alespec-demo`, `38607666106`, a keret a mai `main`-ről): a `CE-PRE` minden sora zöld, a Sonaré is (`✓ Sonar (CI remote): elérhető` — a `list23.3` új útja élesben átment). Utána a `CE5` elindította a fizetős ágenst (Gemini, ~5 perc), és az első lépésében a `main-ahead-check.py` megállt: *„a `conventions.md` régi formátumú … (`2`, a mai: `3`)”* → `VERDICT: INCOMPLETE`, `exit 2`, piros pipa, PR-komment.
- A `CE-PRE` a formátum-jelölőt nem nézi (`grep -n 'format\|main-ahead-check' prompts/ci/ci-run-review-merge.sh` — 0 találat); a jelölőt csak a fázis belépője (`main-ahead-check.py` `format_gate`, `:283`) méri, az ágens első lépésében.
- A demo `conventions.md`-je a mezőneveket kézzel már az új alakra írta, a jelölő `2` maradt — a Felhasználó teendője a demóban: `/as-project-setup frissítés` (a `list23.3` `D18`-a), és a workflow `agy`-lépése a 2.3 szerint.

## 3. Döntések

- **`L23.4-D1` — a `list23.3` dokumentációja a `list23.3` 9. szakasza szerint**, mindkét nyelven, újramérve (2.1): a két mező, a CI-mező három értéke, hogy a CI paraméterei a CI-platformon élnek (GitHub-recept: `vars.*` + `secrets.SONAR_TOKEN`), a futás effektív módja (a `--local` kör a ciklus-mezőt követi), a helyőrzős `sonar` sor, a PR-elemzés, a SonarCloud automatikus elemzésének kikapcsolása egy mondatban, az Azure egy mondata (`L23.3-D17`); az `upgrade.md` `frissítés` sora a `3`-as jelölővel. A felhasználói doksiban szabály-azonosító nem áll (`DG12`). (A Felhasználó, 2026-10-14.)
- **`L23.4-D2` — a meta-prompt** a scriptek és a `00` sorában `list23.3` bejegyzést kap, „A promptok aktuális állapota” a `list23.3` és a `list23.4` bekezdését.
- **`L23.4-D3` — a `list23.3` elmaradt próbái mechanikusak, token nélkül** (a Felhasználó, 2026-10-14): a T0 referencia-jegyzéke `--level 0 --accept`-tel, a Naplóban megindokolva (a `list23.3` P1–P5 és e kör scriptjei); a `T0/states/*` újramérve; a quick-flow mérete mindkét nyelven (≤ 445); a záró teszt T0 + T1 + T1′. T2, T3 és élő PR-kör nincs.
- **`L23.4-D4` — az `agy` telepítője csendben fut, bukáskor beszél:** a minta lépése és a recept a telepítő kimenetét a `$RUNNER_TEMP/agy-install.log`-ba írja (`set -o pipefail`), bukáskor kiírja és `exit 1`; siker után egy `agy --version` sor igazolja a CLI-t. A recept (`centralized-ci.md`) ugyanígy, mindkét nyelven. A futás közbeni `agy` kimenet nem változik (2.3: ott nincs ilyen sor).
- **`L23.4-D5` — a `CE-PRE` a formátum-jelölőt is nézi** (lezárta: Q1): a többi előfeltétel mellett a `main-ahead-check.py` formátum-kapuját hívja (`--skill as-validate`, a `conventions.md`-re); régi vagy hiányzó jelölőnél `✗` sor a kapu szövegével (benne a `/as-project-setup frissítés` parancs), `bad=1` → `exit 2`, az ágens nem indul. A szöveg a meglévő `mac_old_format` kulcsból jön (nincs új szöveg a táblában, ha a kimenet egy az egyben átvehető); a `--local` kör ugyanígy. T0-eset: a `2`-es jelölőjű projekten a `ci-run-review-merge.sh --dry-run` (és `--local --dry-run`) a `CE-PRE`-ben áll meg a `frissítés` paranccsal. (A Felhasználó, 2026-10-14.)
- **`L23.4-D6` — a záró teszt token nélküli** (T0 + T1 + T1′); a `can-merge` `--auto` feltételét a Felhasználó oldja fel, mint a `list23.2`-ben (a Felhasználó állandó döntése, 2026-10-13; e körre kimondva 2026-10-14).

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| Q1 | A `CE-PRE` nézze-e a `conventions.md` formátum-jelölőjét (a `main-ahead-check.py` formátum-kapujával, `--skill as-validate`), hogy a régi formátum a drága ágens-futás **előtt** álljon meg (2.4)? (a) igen, a `CE-PRE`-ben, egy T0-esettel; (b) nem, maradjon a fázis belépőjében | lezárva | (a) igen (a Felhasználó, 2026-10-14) → `L23.4-D5`, `P3`, `E4` |

## 5. Végrehajtási csomagok

- **P1 — dokumentáció** (`D1`, `D2`): a 9. szakasz minden sora, mindkét nyelven; a meta-prompt sorai és a `list23.3` bekezdése.
- **P2 — az `agy` telepítője** (`D4`): `prompts/ci/pipelines/github-pr-round-antigravity.example.yml`, `docs/{hu,en}/centralized-ci.md` (16. recept).
- **P3 — a CI-belépő formátum-kapuja** (`D5`): `prompts/ci/ci-run-review-merge.sh` `CE-PRE`, a `ui` kulcsok (hu + en), T0-eset (a `ci-run-review-merge/ce-pre-sonar` mintájára).
- **P4 — a mechanikus próbák** (`D3`): a referencia-jegyzék elfogadása, a `T0/states/*` újramérése, a quick-flow mérete; a Naplóba a számok; a meta-prompt `list23.4` bekezdése.

## 6. Elfogadási próbák

- **E1** — a régi mezőnevek söprése (`git grep -P 'Sonar mode(?! in)|Sonar in CI'`) a `docs/`-ban, a nyitólapokon és az `ale-spec-directory-structure.md`-ben üres, kivéve a régi alakot kimondottan leíró mondatot (az `upgrade.md` / a hibatábla, ha ilyen marad, a Naplóban megnevezve).
- **E2** — `docs-tree-check.py`, `product-text-check.py --check`, `lang-parity-check.py` (alap + `--strict`), `improvement-status.py --check` zöld.
- **E3** — a minta-pipeline YAML-ként érvényes; a telepítő lépése `set -o pipefail`-lel, naplófájlba, bukáskor kiírva.
- **E4** — a `2`-es jelölőjű `conventions.md`-vel a `ci-run-review-merge.sh --dry-run` a `CE-PRE`-ben áll meg, a `/as-project-setup frissítés` paranccsal, `exit 2` — az ágens nem indul.
- **E5** — `--level 0 --accept` után a T0 zöld (a `T0/states/*` is); a telepített `as-quick-flow` ≤ 445 sor mindkét nyelven.
- **E6** — a záró teszt (T0 + T1 + T1′) zöld.

### 6.1 Tesztelés

**Csak mechanikus, token nélküli próba** (`L23.4-D3`, `L23.4-D6`, a Felhasználó döntése): `python3 tests/run-framework-test.py --type full --level 0 --level 1 --level 1p --plan improvements/improvement-cycles/improve-list23.4.md` (T0 + T1 + T1′, ~10 perc, LLM-hívás nélkül). A T2 és a T3 nem fut — a `--auto --dry-run` számolt hatóköre (2026-10-14, a felvételi tervvel) a teljes mátrix: 1164 eset, ~38 perc, T2/T3-mal („26 skill érintett (≥ 33%) → teljes mátrix”, a `status-keys.json` miatt) —, de a kör a token nélküli részhalmazt futtatja; ez `dev` futás, a `can-merge` feltételét a Felhasználó oldja fel. A kiinduló állapotok a `list23.3`-ban frissültek (gépi átírás); itt csak újramérés van, frissítés nincs. Felmentett `skip` nincs. A bukott esetek munkamappáit (`/tmp/alespec-ft-*`) a futás után törölni kell (2.2).

```framework-test
type: auto
paths:
  - prompts/ci/ci-run-review-merge.sh
  - prompts/ci/pipelines/github-pr-round-antigravity.example.yml
  - prompts/lang/status-keys.json
  - tests/lib/t0scripts.py
  - tests/golden/manifest.txt
  - docs/hu/centralized-ci.md
  - docs/en/centralized-ci.md
  - docs/hu/conventions.md
  - docs/en/conventions.md
  - docs/hu/quality-gates.md
  - docs/en/quality-gates.md
  - docs/hu/upgrade.md
  - docs/en/upgrade.md
  - ale-spec-directory-structure.md
  - improvements/meta-improve-prompts.md
extra: []
skip_exemptions: []
refresh_states: []
```

## 7. Napló

- 2026-10-14 — a kör felvéve a Felhasználó kérésére, a `list23.3` beolvasztása után (`dd39e51`); a sorszám `23.4` a Felhasználó döntése. Mérve: a régi mezőnevek lábnyoma a doksiban (2.1), az `agy` telepítőjének sorai a demo naplójában (2.3), és egy új lelet: a demo PR-köre a `CE-PRE` után, a fizetős ágens első lépésében állt meg a régi formátum-jelölőn (2.4) → Q1.
- 2026-10-14 — Q1 lezárva: (a) a `CE-PRE` nézi a formátum-jelölőt → `D5`, `P3`.

## 8. Végrehajtási utasítás

A csomagok sorrendje `P1` → `P2` → `P3` → `P4`; csomagonként egy commit (`feat|docs: improve-list23.4 Pk — …`). Minden commit előtt a kötelező ellenőrzések (`framework-development.md` 1.). Tokent használó próba nem fut. A referencia-jegyzék elfogadása a `P4`-ben, a csomagok kódváltozásai után. A kör végén a token nélküli záró teszt (6.1); piros futással a kör nem zárható le. A bukott T0-esetek munkamappáit minden futás után törölni kell.

## 9. Dokumentáció

Mérve (2026-10-14): `git grep -nP 'Sonar mode(?! in)|Sonar in CI'` és `grep -n 'install.sh | bash'` a `docs/hu`, `docs/en` fában, a nyitólapokon, az `ale-spec-directory-structure.md`-ben, a `framework-development.md`-ben és a meta-promptban.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/centralized-ci.md` | a kész-tábla Sonar-sora (`:12`); a CI-változók táblája (`:320`, `:338`); „A Sonar üzemmódja kimondott mező” (`:346`); a 12–13. recept (`:604`, `:632`); a hibatábla (`:765`) | a két mező; a CI-mező három értéke; új alszakasz: a GitHub-recept (`vars.*` + `secrets.SONAR_TOKEN`, a négy név, a hiányzó változó üzenete), a SonarCloud automatikus elemzésének kikapcsolása, az Azure egy mondata; a hibatáblába a régi mezőnév és a régi formátum sora | `D1` |
| `docs/{hu,en}/centralized-ci.md` | 16. recept, az `agy` telepítése (`:695`) | a telepítő naplófájlba, bukáskor kiírva | `D4` |
| `docs/{hu,en}/centralized-ci.md` | a `CE-PRE` leírása | a formátum-jelölő próbája, a drága lépés előtt | `D5` |
| `docs/{hu,en}/conventions.md` | a Sonar-szekció leírása (`:18`); az `undecided` bekezdés (`:31`) | a két mezőnév, hogy a CI paraméterei nem a repóban élnek; a jelölő `3` | `D1` |
| `docs/{hu,en}/quality-gates.md` | `:7`, `:9`, `:19`, `:20`, „A PR köre `local` Sonar mellett” (`:29`) | a két mező; a futás effektív módja; a `sonar-gate.py` a CI-mező szerint, PR Quality Gate | `D1` |
| `docs/{hu,en}/upgrade.md` | „Mit szeretnél?”, a `frissítés` sor (`:14`) | a `3`-as jelölő: a két Sonar-mező átvezetése | `D1` |
| `ale-spec-directory-structure.md` | a `sonar_common.py` (`:167`), `roadmap-close.py` (`:168`) sora; a `static-checks.py`, `sonar-gate.py` sora, a `.alespec-env/` sora | a mezőnevek; az effektív mód; a CI `remote` ága csak a környezetből | `D1` |
| `README.md`, `README-HU.md` | — | nem érintett (0 találat), mérve | — |
| `improvements/framework-development.md` | — | nem érintett (0 találat), mérve | — |
| `improvements/meta-improve-prompts.md` | a `00-project-setup` (`:106`), `sonar-gate.py` (`:151`), `static-checks.py` (`:161`), `ci/ci-run-review-merge.sh` (`:174`), `secrets_env.py` (`:179`), `sonar_common.py` (`:181`) sora; „A promptok aktuális állapota” | `list23.3` bejegyzések; a `list23.3` és a `list23.4` összefoglaló bekezdése | `D2` |
