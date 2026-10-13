# `list24` — Biztonsági szkennerek a Sonar mellett: függőség- és titok-szkenner alapból, ZAP baseline a validálásban

> **Állapot:** `Specifikáció alatt` (2026-10-13) — tervezet, öt nyitott kérdéssel
> **Branch:** `improve-list24`
>
> **A cél** (a Felhasználó, 2026-10-13): *„milyen security scan toolt kéne még a sonar után beépíteni?”* — majd a beszélgetés eredménye: a függőség-sebezhetőség (SCA) és a titok-szkenner a Sonar után **alapból** ajánlott sor legyen, ne választható menü; a futó alkalmazás biztonsági próbája (DAST, OWASP ZAP baseline) pedig a **validálásban**, konténerből fusson, a `package-smoke` példánya ellen (*„futó alkalmazást nem lehet gyártani validate fázisban konténerben?”*). A jegyzet tétele: `improvements/jegyzet.md` — *„milyen security scan tool kéne még a folyamatba a sonar mellé.”*
>
> Kiinduló pont: `main` `0e1fad4`. A tervezet a Felhasználó kérésére (2026-10-13) átmenetileg az `improve-list23` munkafáján készült, commit nélkül; saját ágat (`improve-list24`, a `main`-ről) később kap.
>
> | téma | állapot | döntések | kérdés |
> |---|---|---|---|
> | 1. a függőség-szkenner (SCA) alapból ajánlott sor, egy nyelvfüggetlen eszközzel | javaslat | `L24-D1`, `L24-D2` | `Q1`, `Q4` nyitva |
> | 2. a titok-szkenner (`gitleaks`) alapból, `implement, validate` fázissal | javaslat | `L24-D3` | `Q2` nyitva |
> | 3. az IaC- és konténer-szkenner feltételesen, a menü marad a SAST-nak | javaslat | `L24-D4` | — |
> | 4. a DAST: ZAP baseline a validálás teljes körében, a `package-smoke` példánya ellen | javaslat | `L24-D5`, `L24-D6` | `Q3`, `Q5` nyitva |
> | 5. a SARIF-feldolgozás az új eszközök kimenetén | mérendő a végrehajtásban | `L24-D7` | — |

## 1. A kör hatóköre

**Benne van.**

- Az `00-project-setup` biztonsági kérdése (`prompts/lang/{hu,en}/00-project-setup.md`, `biztonsagi-szkenner-kerdes` horgony) és a `conventions.md` sablonjának `## Statikus és biztonsági ellenőrzések` táblája: a függőség- és a titok-szkenner előre kitöltött, alapból ajánlott sor. Elhagyni csak kimondott kivétellel lehet, ugyanúgy, mint a `package-smoke` sort.
- A futó alkalmazás biztonsági próbája (DAST): az OWASP ZAP baseline scan a validálás **teljes** körében, konténerből, ugyanazon az elindított csomagon, amelyen a `package-smoke` fut.
- A `static-checks.py` SARIF-feldolgozásának igazítása, ha az új eszközök (`trivy`, `gitleaks`) kimenete ezt kéri (`L24-D7`, mérés a végrehajtásban).
- A két nyelv (`hu`, `en`) minden érintett prompt- és doksi-fájlja.

**Nincs benne:**

- a ZAP aktív scanje (`zap-full-scan`): hosszú, és írási kéréseket küld az alkalmazásnak — nem való a javító hurokba;
- SBOM és licenc-ellenőrzés (`syft`, `trivy --format cyclonedx`): csak ügyféli vagy compliance-igény esetén; külön kör lehet;
- a fejlécek (HSTS, CSP) ellenőrzése a valódi cél-környezeten: ez a dev-teszt dolga lenne, de helyben nem mérhető (`L24-D6`); külön kör lehet;
- a Sonar működése (a `list18` köre) és a `semgrep` sor alakja (marad, ahogy van);
- a quick-flow saját szabályai: a quick-flow ugyanazt a projekt-szintű statikus táblát és `package-smoke` sort használja (2.4), ezért az új sorokat változtatás nélkül örökli; csak a `dast` sor öröklését kell kimondani (`P4`).

## 2. A mért állapot (2026-10-13, `main` `0e1fad4`)

### 2.1 A Sonar utáni szkennerek ma: választható menü

- Az `00` a Sonar után külön kérdésben **ajánl** további eszközöket (`prompts/lang/hu/00-project-setup.md:397–398`, `biztonsagi-szkenner-kerdes`): *„függőség-sebezhetőség: `npm audit` / OWASP Dependency-Check / `trivy fs` · SAST: `semgrep` · titok-szkenner: `gitleaks` · konténer-image: `trivy image`”*, mind választható. A skill ugyanebben a kérdésben teszi fel (`prompts/skills-hu/00-project-setup.md:77`).
- A `conventions.md` sablonjának táblája (`prompts/lang/hu/00-project-setup.md:372–378`) példasorai: `sonar`, `lint`, `függőségek` (`npm audit --audit-level=high`, kilépő kódos bukással), `semgrep` (SARIF-küszöbbel). **Titok-szkenner sor nincs** a sablonban.
- A tábla `Fázis` oszlopa (`00-project-setup.md:370`): `implement` csak gyors, szerver nélküli ellenőrzés (*„lint, típus-ellenőrzés, gyors titok-szkenner”*) — a `06` a fázis végén futtatja (`prompts/skills-hu/06-implement.md:357`); a nehéz szkennerek és a `sonar` csak `validate`.
- A docs ugyanezt a menüt írja: `docs/hu/quality-gates.md:33`, `docs/en/quality-gates.md:33`; a táblát: `docs/{hu,en}/conventions.md:24`.

### 2.2 A SARIF-feldolgozás

- A `static-checks.py` (409 sor) a `sarif: <fájl> ≥ <súlyosság>` bukási alakot ismeri (`prompts/scripts/static-checks.py:88`, `SARIF_RE`). A súlyosság a SARIF `security-severity` tulajdonságából jön, ha nincs, a `level`-ből (`error` → high, `warning` → medium, `note` → low; a docstring `:27–31`). A küszöb feletti találat tételenként a kör bukott eleme; ha egy SARIF-ot ígérő eszköz nem adott SARIF-ot, az `exit 4` (környezeti hiba, `prompts/shared-hu/validate-steps.md:85`).
- Nem mért: a `trivy fs` / `osv-scanner` és a `gitleaks` SARIF-jának súlyossági mezői. A `gitleaks` találata titok, súlyossága a `level`-ből jönne — ha a mező hiányzik, a találat a mai leképezésben elveszhet (`L24-D7`).

### 2.3 A validálás lépéseinek sorrendje — a futó alkalmazás

- A validálás lépései (`prompts/shared-hu/validate-steps.md`): **1.** gyors tesztek (`:7`), **2.** statikus réteg — `static-checks.py`, Sonar, review (`:63`, `:75`), **3.** nehéz tesztek (`:158`), **3/b.** próba-telepítés (`:175`).
- **A statikus lépés a nehéz tesztek ELŐTT fut**, ezért ott az alkalmazás nem fut. A futó alkalmazást a gépi futtatási tábla nehéz sorainak `Előkészítés` oszlopa indítja el egy szkripttel, a `Takarítás` bontja (`prompts/skills-hu/03b-write-test-plan.md:340`).
- **A `package-smoke` sor** (`03b-write-test-plan.md:357`): a megépített csomagot (konténer-image, archívum, bináris) a **telepítési sablon szerinti konfigurációval** indítja el, megvárja a health-checket, utána leállítja. `<field:f_phase>`: validate, környezete lokális; `ready` deploy mellett kötelező (`PS1`). Ha a projekt-tábla már tartalmazza, a ciklus örökli. Kivétel: `**package-smoke:** none — <ki, mikor, miért>` (`00-project-setup.md:189`).
- **A kategória-szótár** (`00-project-setup.md:297–299`): `unit, rest-e2e, ui`, opcionálisan `coverage`, `ready` deploy mellett `package-smoke`. A plan táblájának kategóriái ennek részhalmazai (KT2, `analyze-gate-check.py:2760`); új kategória a szótár bővítésével jár.
- **A `run-tests.py` eredmény-formátuma:** `junit` vagy `text`; a `text` a stdout-ból regexszel számol (`prompts/scripts/run-tests.py:659`, `parse_text`, a `TEXT_PATTERNS` mintái). A ZAP baseline kimenete (`FAIL-NEW: n … WARN-NEW: n … PASS: n`) egyik mintára sem illeszkedik — **mérve** a minták listáján.
- A ZAP baseline (`zaproxy/zap-stable`, `zap-baseline.py`) kilépő kódjai: `0` rendben, `1` FAIL szintű találat, `2` csak WARN, `3` egyéb hiba (a ZAP dokumentációja szerint; a végrehajtásban mérendő). A `-c <szabályfájl>` szabályonként `IGNORE` / `WARN` / `FAIL` szintet ad; a `-I` a WARN-t nem bukásként kezeli.
- A `dast` és a `zap` szó ma sehol nem szerepel a `prompts/` és a `docs/` fában (`grep -rn -i "dast\|zap"` — üres).

### 2.4 Ahol a változás még átmegy

- A `package-smoke` szó 26 doksi-oldalon és a két nyitólapon szerepel (`grep -rln package-smoke docs README*.md`); a `dast` kategória ott jelenik meg, ahol a `package-smoke` szerepét írják: `docs/{hu,en}/quality-gates.md`, `docs/{hu,en}/conventions.md`, `docs/{hu,en}/cycle-artifacts.md` (a 9. szakasz méri).
- A PR köre (központosított SDD) ugyanazt a táblát futtatja (`00-project-setup.md:370`: *„a fejlesztő gépén és a PR körében is ugyanebből”*); a konténer a CI-futtatón ugyanaz a feltétel, mint a `Sonar in CI: container` (`00-project-setup.md:361`).
- **A quick-flow (7/o):** az `as-quick-flow` a lezáráskor a statikus tábla `implement` sorait futtatja (`prompts/skills-hu/quick-flow.md:59`, `--phase implement`) — a `gitleaks` sor ott is futna. A `validate-quick-flow` a projekt-táblából fut, és ismeri a `package-smoke`-ot (`validate-quick-flow.md:106`, `:118` — `PS1`); a `dast` sor öröklése ott a `Q3` döntésétől függ.

## 3. Döntések

- **`L24-D1` — a függőség-szkenner alapból ajánlott sor.** Az `00` a Sonar után nem menüből ajánl, hanem előre kitölti a `függőségek` sort a projekt stackjéhez illő paranccsal; a felhasználó elhagyhatja, de csak kimondva (`függőségek: none — <ki, mikor, miért>`, a `package-smoke` kivételének mintájára). **Indok:** a Sonar ingyenes kiadásai a függőségeket nem nézik (2.1), és ez a legnagyobb rés mellette. *(Javaslat — a `Q4` dönti el, alapból vagy menüből.)*
- **`L24-D2` — egy nyelvfüggetlen eszköz a stackenkénti lista helyett.** Az ajánlott parancs konténerből fut, SARIF-ot ad, és a bukás `sarif: {round}/deps.sarif ≥ high`. Az eszköz a `Q1` válasza (`trivy fs` vagy `osv-scanner`). A stack saját eszköze (`npm audit`, OWASP Dependency-Check) maradhat választható alternatívaként.
- **`L24-D3` — a titok-szkenner (`gitleaks`) alapból, `implement, validate` fázissal.** Gyors, szerver nélküli, ezért a `06` végén is fut (2.1). A sor a ciklus változását nézi, nem a teljes történetet. A pontos hatókört (`--log-opts`, munkafa) és a pre-commit hookot a `Q2` dönti el. A sablonba új példasor kerül.
- **`L24-D4` — az IaC- és konténer-szkenner feltételesen.** Az `00` csak akkor ajánlja a `trivy config` (Dockerfile, k8s, Terraform) és a `trivy image` sort, ha a projektben ilyen fájl van, vagy a deploy-szakasz konténer-image-et épít. A `semgrep` választható marad: a Sonar SAST-ja mellett a haszna a legkisebb.
- **`L24-D5` — a DAST: ZAP baseline a validálás teljes körében, a `package-smoke` példánya ellen.** Csak passzív baseline, konténerből (`zaproxy/zap-stable`), csak teljes körben (nehéz, a gyors kör kihagyja). Az alkalmazást ugyanaz az `Előkészítés` indítja, mint a `package-smoke`-ot. **Indok:** az a példány áll a legközelebb az éleshez (a valódi csomag, a telepítési sablon konfigurációjával), a fejlesztői stack debug-beállításai hamis riasztást adnának. *Hogy a gépi futtatási tábla `dast` kategóriájú sora legyen, vagy a statikus tábla egy saját indító szkriptes sora, azt a `Q3` dönti el.*
- **`L24-D6` — a helyben nem mérhető szabályok ignorálva.** Az ingress, a TLS és a proxy szintjén beállított fejlécek (HSTS, CSP, …) a helyi konténerben hiányoznak; ezeket a projekt `zap-rules.tsv`-je `IGNORE`-ra teszi, a fájl a repóban él (az `00` hozza létre egy kezdő változattal), és a `ZAP` parancsa `-c`-vel hivatkozik rá. A fájl módosítása konvenció-módosítás (a `list23` konvenció-módosítási útja szerint).
- **`L24-D7` — a SARIF-leképezés a mért kimenet szerint.** A végrehajtás első lépése a `trivy fs` / `osv-scanner` és a `gitleaks` valódi SARIF-jának mérése egy próba-projekten a scratchpadben. Ha egy találat a mai leképezésben (2.2) súlyosság nélkül marad, a `static-checks.py` eszközönként ad alapértéket (a titok mindig `high`). Ha nem kell változás, a csomag kimondva elmarad.

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| `Q1` | Melyik legyen az alapból ajánlott függőség-szkenner: a `trivy fs` vagy az `osv-scanner`? | nyitva | — | `L24-D2` |
| `Q2` | A `gitleaks` csak a statikus táblában fusson (`implement, validate`), vagy pre-commit hookként is? | nyitva | — | `L24-D3` |
| `Q3` | A ZAP baseline a gépi futtatási tábla `dast` sora legyen, vagy a statikus tábla saját indító szkriptes sora? | nyitva | — | `L24-D5` |
| `Q4` | Az SCA és a titok-szkenner alapból ajánlott, csak kimondva elhagyható sor legyen, vagy maradjon választható? | nyitva | — | `L24-D1`, `L24-D3` |
| `Q5` | A PR körében (CI) fusson-e a ZAP baseline, és ha a futtatón nincs konténer-futtató, mi történjen? | nyitva | — | `L24-D5` |

**A kérdések háttere és az ajánlás** (a Felhasználónak egyenként tesszük fel):

- **`Q1`.** Mindkettő konténerből fut, nyelvfüggetlen, és SARIF-ot ad. A `trivy` mellett az szól, hogy ugyanaz az eszköz adja a `trivy config` és a `trivy image` sort is (`L24-D4`), és a SARIF-jában van `security-severity`. Az `osv-scanner` az OSV adatbázist közvetlenül használja, és kevesebb hamis riasztást ad. **Ajánlás: `trivy fs`** — egy eszköz három sorhoz.
- **`Q2`.** A statikus tábla a `06` végén fut, ekkor a titok már egy helyi commitban van: push előtt még kivehető, de a történet átírásával. Egy pre-commit hook ezt megelőzi, de **új mechanizmus** a keretben (a `prompts/hooks/` ma csak `sandbox.sh`-t ad), és minden platformon telepíteni kell. **Ajánlás: csak a statikus tábla** ebben a körben; a hook külön kör lehet.
- **`Q3`.** (a) **A gépi futtatási tábla `dast` sora:** a 3. lépésben fut, a `package-smoke` `Előkészítés`-ét használja; kell hozzá a kategória-szótár bővítése, a `03b` sorszabálya (`PS1` mintájára), és egy ZAP-minta a `run-tests.py` `text` formátumához. A bukás a teljes sor bukása, a javító a naplót kapja. (b) **A statikus tábla sora:** a 2. lépésben fut, amikor az alkalmazás még nem él, ezért a sor parancsa egy saját szkript, amely elindítja a csomagot, futtatja a ZAP-ot, és leállítja. Tételes SARIF-bukást ad, de a SARIF-hoz a ZAP Automation Framework kell, és a statikus réteg gyors körben is fut. **Ajánlás: (a)** — illeszkedik a `package-smoke` meglévő mintájához, és csak teljes körben fut.
- **`Q4`.** Az alapból ajánlott sor (kimondott kivétellel) biztosítja, hogy egy projekt ne felejtse el; a menü kevesebb súrlódás a beállításkor. **Ajánlás: alapból**, a `package-smoke` kivételének mintájára.
- **`Q5`.** A PR körében a `Sonar in CI` mező már eldönti, indíthat-e a CI konténert a futtatón (`00-project-setup.md:361`). **Ajánlás:** ugyanez a feltétel szóljon a ZAP-ra is; konténer-futtató nélkül a sor környezeti hibával (`exit 4`) álljon meg, ne csendben maradjon ki.

## 5. Végrehajtási csomagok

| csomag | döntés | fájlok | tartalom |
|---|---|---|---|
| `P1` | `L24-D7` | `prompts/scripts/static-checks.py` (ha kell) | a `trivy`/`osv-scanner` és a `gitleaks` SARIF-jának mérése próba-projekten; a leképezés eszközönkénti alapértéke, ha kell |
| `P2` | `L24-D1`, `L24-D2`, `L24-D3`, `L24-D4` | `prompts/lang/{hu,en}/00-project-setup.md`, `prompts/skills-{hu,en}/00-project-setup.md` | a biztonsági kérdés átírása (alapból ajánlott SCA- és titok-sor, feltételes IaC/konténer, választható `semgrep`); a sablon táblájának példasorai; a kimondott kivétel alakja |
| `P3` | `L24-D5`, `L24-D6` | `prompts/lang/{hu,en}/00-project-setup.md` (kategória-szótár, a deploy-szakasz `dast` mezője, a `zap-rules.tsv` kezdő változata), `prompts/skills-{hu,en}/03b-write-test-plan.md`, `prompts/shared-{hu,en}/quality-check-plan-test.md`, `prompts/scripts/run-tests.py` (a ZAP `text`-mintája), `prompts/scripts/analyze-gate-check.py` (ha a `dast` sor kötelezősége gépi kapu) | a `dast` sor — a `Q3` (a) válasza esetén; (b) esetén a statikus tábla sora és az indító szkript |
| `P4` | `L24-D5` | `prompts/skills-{hu,en}/validate-quick-flow.md`, a CI-belépő (ha a `Q5` kéri) | a quick-flow öröklése és a PR köre a `Q3`/`Q5` szerint |
| `P5` | — | a 9. szakasz fájljai | dokumentáció |

## 6. Elfogadási próbák

- **`E1`** — egy friss próba-projekten az `00` interjúja után a `conventions.md` statikus táblájában van `függőségek` és `gitleaks` sor, a parancs konténerből fut, a bukás SARIF-küszöbös; kivétel csak `none — …` alakban.
- **`E2`** — a `static-checks.py` egy beültetett sebezhető függőséggel és egy beültetett titokkal (próba-kulcs) tételesen bukik: `static: függőségek: <CVE> <fájl> (high)`, `static: gitleaks: <szabály> <fájl:sor> (high)`.
- **`E3`** — ugyanez a projekt tiszta állapotban zöld, a `--phase implement` futás a `gitleaks` sort futtatja, a `függőségek` sort nem.
- **`E4`** — egy `ready` deployos próba-projekten a `dast` sor a `package-smoke` példánya ellen fut, a `zap-rules.tsv` fejléc-szabályai `IGNORE`-on vannak; egy beültetett hiba (pl. hiányzó `X-Content-Type-Options` egy `FAIL`-ra tett szabálynál) bukást ad, a kör riportjában a ZAP kimenetével.
- **`E5`** — gyors körben a `dast` sor nem fut (`gyors kör` kihagyás).
- **`E6`** — konténer-futtató nélkül a `dast` (és az SCA) sor környezeti hibával áll meg, nem csendben zöld.
- **`E7`** — a keret tesztjei (6.1) zöldek.

### 6.1 Tesztelés

A kör prompt- és script-változás; a záró teszt a tokenmentes rétegek (T0 + T1 + T1′), a T2/T3 csak kérésre, szűken. A futtatók (`run-tests.py`, `static-checks.py`) változását az `E2`–`E6` élő próbája méri a scratchpad próba-projektjén. A `--dry-run` hatókörét a lista ágra kerülése után kell lefuttatni és ide írni (a tervezet az `improve-list23` munkafáján készült, ott az `--auto` a list23 változását is számolná).

```framework-test
type: auto
paths:
  - prompts/lang/hu/00-project-setup.md
  - prompts/lang/en/00-project-setup.md
  - prompts/skills-hu/00-project-setup.md
  - prompts/skills-en/00-project-setup.md
  - prompts/skills-hu/03b-write-test-plan.md
  - prompts/skills-en/03b-write-test-plan.md
  - prompts/shared-hu/quality-check-plan-test.md
  - prompts/shared-en/quality-check-plan-test.md
  - prompts/skills-hu/validate-quick-flow.md
  - prompts/skills-en/validate-quick-flow.md
  - prompts/scripts/static-checks.py
  - prompts/scripts/run-tests.py
  - prompts/scripts/analyze-gate-check.py
  - docs/hu/quality-gates.md
  - docs/en/quality-gates.md
  - docs/hu/conventions.md
  - docs/en/conventions.md
extra: []
skip_exemptions: []
refresh_states: []
```

## 7. Napló

- 2026-10-13 — a tervezet felvétele a Felhasználó kérésére, az `improve-list23` munkafáján, commit nélkül; a mérés a `main` `0e1fad4` tartalmán (a mért fájlokat a list23 nem érinti). Öt nyitott kérdés.

## 8. Végrehajtási utasítás

1. A lista saját ágra kerül (`improve-list24` a `main`-ről), felvételi commit, a `--dry-run` hatókör a 6.1-be.
2. A kérdések lezárása (`Q1`–`Q5`), validálás (`/asdev-validate-improvement improve-list24`).
3. Sorrend: `P1` (a mérés dönti el a `P2` bukási alakját) → `P2` → `P3` → `P4` → `P5`. Csomagonként egy commit (`feat|docs: improve-list24 Pk — …`), a doksi a csomagja commitjában.
4. Megállás: ha a `P1` mérése szerint egy eszköz nem ad használható SARIF-ot, vagy a ZAP kilépő kódjai eltérnek a 2.3-ban leírttól — a döntés visszamegy a Felhasználóhoz.

## 9. Dokumentáció

Mérve: `grep -rn -i "szkenner\|scanner\|semgrep\|trivy\|gitleaks\|package-smoke\|Teszt-kategóriák\|Test categories" docs README.md README-HU.md ale-spec-directory-structure.md improvements/framework-development.md improvements/meta-improve-prompts.md` (2026-10-13).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/quality-gates.md` · `docs/en/quality-gates.md` | `:33` „További szkennerek, SARIF-küszöbbel” | az alapból ajánlott SCA- és titok-sor, a feltételes IaC/konténer, a DAST-sor és a `zap-rules.tsv` | `L24-D1`–`D6` |
| `docs/hu/conventions.md` · `docs/en/conventions.md` | `:24` a statikus tábla leírása; a kategória-szótár | a kimondott kivétel; a `dast` kategória | `L24-D1`, `L24-D5` |
| `docs/hu/cycle-artifacts.md` · `docs/en/cycle-artifacts.md` | a kör mappájának tartalma | a `dast` sor riportja (a ZAP kimenete) | `L24-D5` |
| `docs/hu/centralized-ci.md` · `docs/en/centralized-ci.md` | a futtató feltételei (`Sonar in CI`) | a ZAP konténere a futtatón — csak ha a `Q5` így dönt | `L24-D5` |
| `ale-spec-directory-structure.md` | `:152` `static-checks.py` | csak ha a `P1` változtat | `L24-D7` |
| `improvements/meta-improve-prompts.md` | `:159` script-tábla; „A promptok aktuális állapota” | a `static-checks.py` sora (ha a `P1` változtat); a kör bejegyzése a lezáráskor | `L24-D7` |
| `README.md` · `README-HU.md` | — | nem érintett (a `package-smoke` említése marad), **mérve** | — |
| a többi `package-smoke`-ot említő oldal (`full-flow`, `lightweight-flow`, `living-docs`, `self-healing-loops`, `skills-and-agents`, `troubleshooting`, `alespec-sdlc`) | — | nem érintett, **mérve** — a `dast` sor megjelenése a végrehajtásban újramérendő | — |
| `improvements/framework-development.md` | — | nem érintett, **mérve** | — |
