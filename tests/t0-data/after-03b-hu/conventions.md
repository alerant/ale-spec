# Projekt konvenciók

**Konvenciók formátuma:** 6

_A fenti sor gépi jelölő: a keret ebből ismeri fel, hogy ez a fájl a mai formátumban áll. Ne írd át kézzel; egy régebbi formátumot a `/as-project-setup frissítés` vezet át. A nem-mag mezők értéke lehet `undecided` (angol literál, fordítás nélkül): még nincs eldöntve — a fázis, amelynek a mező kell, megáll rajta, és a pótlás parancsát adja (`/as-project-setup <szakasz>`)._

## Projekt áttekintés

A `textkit` egy apró, függőség nélküli szöveg-segédkönyvtár (whitespace-normalizálás, szószámlálás). Az ale-spec keret saját tesztkészletének fixture-projektje: egyetlen kis Python-modul, amely sosem települ, hálózati kapcsolata nincs.

## Tech stack

- **Nyelv:** Python 3 (3.10+)
- **Runtime:** CPython 3 (`python3`)
- **Framework:** nincs — csak a Python szabványos könyvtára
- **Csomagkezelő:** nincs (külső függőség nincs)
- **Build eszköz:** nincs (a modul forrásból, közvetlenül importálható)
- **Konténerizáció:** nincs

## Projekt referenciák

A fejlesztés és a doc-sync (08) során az alábbi globális tervezési, API és külső referencia-dokumentumok az irányadóak. Az ágens köteles ezeket figyelembe venni a ciklusok tervezésekor és a generált dokumentáció drift-összevetésekor:

- **HLD (High Level Design):** nincs
- **LLD (Low Level Design):** nincs
- **API Specifikáció / API-leírók:** nincs
- **API design guideline / API-szabályzat (BD9):** nincs
- **Adatbázis Séma:** nincs
- **Külső / üzleti referencia-doksik:** nincs (a projekt leírása a `README.md`-ben)
- **Branching-szabályzat (BD8/BD10, ha nagy dokumentum):** nincs — a szabály a `## Git és branching konvenciók` szakaszban áll

## Projekt struktúra

- `src/textkit/` — a könyvtár-modul forráskódja (`__init__.py`)
- `tests/` — a `unittest` tesztek (`test_*.py`)
- `specs/` — fejlesztési ciklus specifikációk
- `README.md` — a projekt rövid leírása és a teszt-futtatás parancsa

## Architektúra

nincs előírás

_Egyetlen kis könyvtár-modul (`src/textkit/`); a ciklusok terve ezt a mondatot írja, és a ciklus által érintett modulokat sorolja fel._

## Fejlesztési módszertan

Spec-driven development. A fejlesztés ciklusokra van bontva. A workflow két egyszeri setup lépésből és egy 8 lépéses per-ciklus loop-ból áll:

**Setup (egyszer):**
- `00` — projekt-beállítás
- `01` — ciklusok kezelése (`specs/roadmap.md`)

**Per-ciklus loop:**
- `02` — spec (`specs/cycle-NN-<cycle-name>/spec.md`)
- `03` — plan (`specs/cycle-NN-<cycle-name>/plan.md`)
- `04` — tasks (`specs/cycle-NN-<cycle-name>/tasks.md`)
- `05` — analyze (kereszt-fázisos konzisztencia ellenőrzés)
- `06` — implement (kód + `tasks.md` frissítése)
- `07` — validate (tesztek futtatása és DoD ellenőrzés)
- `08` — doc-sync (`docs-generated/` frissítése és konzisztencia-kapu)
- `09` — review & merge (a `## Review and merge` szekció szerint: `09` egyetlen lépésben — vagy `09a` create-pr → `09b` merge, PR feladása esetén)

Minden ciklus mappája: `specs/cycle-NN-<cycle-name>/`

## Git és branching konvenciók

- **Verziókezelő:** git
- **Fő branch:** `main` — a ciklus-branch-ek leágazási bázisa (BD2).
- **Cycle branch:** minden fejlesztési ciklus **saját branch-en** él, `main`-ről ágazva (BD1–BD2). A branch a `specs/`, `docs/` és `src/` változásokat egyaránt tartalmazza.
- **Branch nyitás:** a **ciklusok kezelése fázisban (01)** jön létre, a ciklus legelején (nem a 02/06-ban); a 00 projekt-beállítás maga a `feature/project-setup` branch-en fut (BD12).
- **Branch-elnevezési stratégia (BD8):** `feature/cycle-NN-<name>` — a **mappanév** ettől függetlenül mindig prefix nélkül, tisztán `cycle-NN-<name>` (BD3).
- **Merge / visszaintegrálás:** a `## Merge stratégia` szekció szerint — közvetlen merge `main`-be (BQ7), a 09 sikeres lefutása után; ugyanez adja a 00 beállító ága visszaintegrálását is (BD7/BD15).
- **Commit granularitás:** taskonként egy commit.
- **Commit-formátum:** a keret alapértelmezése (`cycle-NN: <fázis / task>`).

## Merge stratégia

_A ciklus lezárásakor (09 fázis) ezt használja az ágens. **Egyetlen igazságforrás a visszaintegrálásra (BD15)** — a ciklus-branch (09), a 01/00 branch-figyelmeztetés (BD6) és a 00 saját `feature/project-setup` branch-ének visszaintegrálása (BD12) is ebből dolgozik._

- **Szolgáltató:** Lokális (nincs PR)
- **Repository URL:** — (helyi tároló, távoli nélkül)
- **Authentication:** — (nincs távoli szolgáltató)
- **PR target branch:** — (nincs PR; a közvetlen merge célja `main`)
- **Merge típusa:** merge commit
  _közvetlen, helyi `git merge` a `main`-be_
- **Branch védelem:** nincs
- **Access teszt parancs:** — (Lokális: nincs validáció)

## Review and merge

_**A ciklus utolsó fázisát ez a szekció vezérli (RM8).** A szekciónév, a mezőnevek és az értékek angol literálok — ezeket gép olvassa._

- **PR submission:** no
- **SDD mode:** isolated
- **Skip PR validation if unchanged:** n/a
- **Notification channel:** none
- **Notification secret (env var):** —
- **Notification command:** —
- **CI agent command:** —

_`PR submission: no` → a ciklust egyetlen skill zárja: `/as-merge-deploy-test` (09). A `none` értesítés kimondott döntés (a tesztelő utasítása, 2026-10-12): egyszemélyes fixture-projekt, PR-kör nincs._

## Verziózás

**Verzió-szinkron parancs:** —

_**A termék verziója.** A projekt gyökerében álló `VERSION` fájl egyetlen sor semver (`MAJOR.MINOR.PATCH`) — ez az igazság (kezdő érték: `0.1.0`). A keret a ciklusvég merge-ágán, a fő branch behozása után lépteti (`version-bump.py`): normál ciklus → `MINOR` +1 (a `PATCH` nullázódik), hibajavító ciklus (`cycle-NN.M_bugfix_…`, futó ciklus nélkül `cycle-NN_bugfix_…`) → `PATCH` +1, a `plan.md` `**Verzió-lépés:** major` mezője → `MAJOR` +1. A lépés **mindig a fő branch `VERSION`-jéből** számol. Natív verzió-fájl nincs, ezért a szinkron-parancs `—`._

## Deploy a teszt-környezetre

_A valódi telepítést csak a PR nélküli ciklusvég (`/as-merge-deploy-test`) használja; a `### Próba-telepítés` alszakaszt a validálás. Ez a projekt egy könyvtár, amely sosem települ: a ciklusvég telepítés és dev-teszt nélkül olvaszt be._

**Deploy állapota:** `not-needed — egy könyvtár, amely sosem települ`

### Hova

**Cél-környezet:** —
**Engedélyezett célok:** —

### Előfeltételek

**Hozzáférés:** —
**Előfeltétel-ellenőrzés:** —
**Szükséges eszközök:** —
**Szükséges titkok:** —
**Hálózat:** —

### Előállítás

**Build és deploy parancs:** —
**Csomag-címke:** —
**Csomag tárolója:** —
**package-smoke:** —

### Deploy-ellenőrzés

**Health-check:** —
**Futó verzió lekérdezése:** —
**Rollout-időkorlát:** —

### Visszaállítás

**Visszaállító parancs:** —
**Mikor használandó:** —
**Hiba-diagnosztika:** —

### Próba-telepítés

**Próba-telepítés állapota:** `not-needed — egy könyvtár, amely sosem települ`
**Próba-telepítés módja:** —

## Telepítést érintő változások

| Fajta | Minta | Miért |
|---|---|---|
| `config` | `deploy-source` | telepítéskor beadott paraméter (a terv konfigurációs táblájának `Dev deploy` cellája) |

**Dev deploy a validálásban:** `no — egy könyvtár, amely sosem települ`
**Dev deploy útvonala:** —

## HTTPS és tanúsítványok

**HTTPS mindenhol:** nem — egy helyi könyvtár hálózati kapcsolat nélkül
**Helyi tanúsítványok:** `local-tls.py` _(a keret segédje; ebben a projektben nem használt)_

## Ale-spec hibajelentés

**Hibajelentés célja:** `helyben`
**Projekt-kód:** TXK

_A `/as-report-alespec-issue` elemzése a `.alespec-issues/` mappában marad, továbbítás nincs._

## Teszt struktúra

```
tests/
  test_*.py      — izolált unit tesztek a `textkit` függvényeire (`unittest`), gyors
```

### Tesztelési elvek

- Új üzleti logikához (új vagy módosított függvényhez) unit test kötelező.
- A tesztek a `tests/` mappában, `test_<modul>.py` néven élnek, és a `src/` mappát a `sys.path`-ra téve importálják a modult.
- Minden teszt önállóan futtatható, külső erőforrást nem használ, állapotmentes.

## Teszt keretrendszer

_A fejlesztő döntése (00 fázis, 2026-10-12): a Python 3 szabványos `unittest`-je. Innentől ez a szekció a single source of truth._

- **Unit tesztek:** Python 3 `unittest` (szabványos könyvtár)
  - Tesztfájlok helye: `tests/` — _embernek szóló tájékoztatás; a gépi felderítés globjait a `## Teszt-futtatás` szekció `### Tesztfájl-helyek` táblája adja_
  - Teszt-függőségek: nincsenek
- **E2E infrastruktúra:** nincs (könyvtár, futó szolgáltatás nélkül)
- **Mock eszközök:** szükség esetén a szabványos `unittest.mock`

## Teszt-riportolás

**Riport-generálás kötelező:** nem — ennél az apró könyvtárnál a `unittest` konzol-kimenete elég (a fejlesztő döntése, 2026-10-12)
**Artefaktum-útvonal alapja:** kör-mappa
**Riport-fázisok:** validate

| Teszt-kategória | Futtatási kategóriák | Eszköz | Riport-generáló parancs | Artefaktum a kör-mappában |
|---|---|---|---|---|
| Unit | unit | `unittest` | — (nincs riport-generálás; a konzol-kimenet a bizonyíték) | - |

## Teszt-futtatás

**Teszt-kategóriák:** unit

### Projekt-szintű futtatási tábla

| Kategória | Típus | Előfeltétel | Parancs | Eredményfájl | Formátum | Takarítás | Környezet | Fázis | Előkészítés |
|---|---|---|---|---|---|---|---|---|---|
| unit | gyors | — | `python3 -m unittest discover -s tests -v` | — | exit | — | lokális | — | — |

### Tesztfájl-helyek

| Kategória | Glob |
|---|---|
| unit | `tests/test_*.py` |

## Naming konvenciók

- **Fájlok és modulok (Python):** `snake_case`
- **Osztályok:** `PascalCase`
- **Függvények, változók:** `snake_case`
- **Konstansok:** `UPPER_SNAKE_CASE`
- **Unit tesztfájlok:** `test_<modul>.py`
- **Teszt-osztályok:** `<Függvény>Test`, a metódusok `test_<eset>`

## Portok és service-ek

Nincsenek — a projekt könyvtár, nem futtat szolgáltatást.

## Környezeti változók

Nincsenek kötelező környezeti változók.

## Sonar minőségellenőrzés

- **Sonar mode in cycle:** none — a tesztelő kimondott utasítása (2026-10-12): ez a fixture Sonar nélkül fut
- **Az adatok helye:** — (Sonar nélkül nincs `.alespec-env/sonar.env`)
- **Projekt-kulcs:** —
- **Sonar mode in CI:** `n/a`
- **Scanner-beállítások helye:** —
- **Speciális beállítások:** nincs
- **Token:** —
- **Quality Gate elvárás:** — (Sonar-réteg nincs)
- **Sonar riport helye:** — (Sonar-réteg nincs)

## Statikus és biztonsági ellenőrzések

_A fejlesztő kimondott válasza (2026-10-12): a projektnek nincs statikus és biztonsági ellenőrzése, további biztonsági szkenner sincs, és konfigurációs fájl híján kötés-ellenőrzés sincs. A tábla ezért szándékosan üres._

| Ellenőrzés | Parancs | Bukás | Fázis |
|---|---|---|---|

## Kódelemzés

_A validálás kódelemzője: a statikus ellenőrzések táblájának egy (vagy vesszővel több) sora, `plugin: <név>` vagy `sarif: …` ítélettel, `validate` fázisban — vagy kimondva `none — <ki, mikor, miért>`. A projekt magja: `undecided` nem lehet._

- **Kódelemző:** none — a tesztelő kimondott utasítása (2026-10-12): ez a fixture Sonar nélkül fut

## Kockázatok és ismert korlátok

- Nincs statikus elemzés és Sonar: a minőségi kapu a `unittest` tesztkészlet és a kódreview.
- Nincs teszt-riport artefaktum: a validálás bizonyítéka a konzol-kimenet és a `check-log.md`.
