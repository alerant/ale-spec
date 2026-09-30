# A termék szövege és riportjai — belső hivatkozások, a plan táblái, az analyze- és a validálási riport, a PR nélküli ciklusvég a dev-tesztig

> **Állapot: SPECIFIKÁCIÓ (2026-09-30).** A végrehajtás a Felhasználó kifejezett jelére indul
> (`L17-D13`). A tételes munkalista: `prompts/improve-list17-tasks.md`.
>
> | téma | állapot | döntések | nyitott |
> |---|---|---|---|
> | 1. list-hivatkozások felszámolása | terv | `L17-D1`, `D2` | `Q1`–`Q3` |
> | 2. a CI-belépő lokális módja | **KÉSZ** (2026-09-30) | `L17-D3`–`D7` | — |
> | 3. a `plan.md` három táblája a doksiban | terv | `L17-D8`–`D12`, `D66`, `D67` | `Q4` |
> | 4. a kör munkarendje (meta-prompt) | terv | `L17-D13`–`D15` | — |
> | 5. az analyze-riport | terv | `L17-D16`–`D34`, `D36`–`D47` | — |
> | 6. „próza" és suta tükörfordítás | terv | `L17-D35`, `D48` | — |
> | 7. a validálási és a review-riport | terv | `L17-D49`–`D59` | — |
> | 8. `as-merge-deploy-test` | terv | `L17-D60`–`D65`, `D68`–`D73` | `Q17` |
>
> **⚠ Eltérés a munkarendtől (4. téma):** a **2. téma** kódja és doksija, valamint az **1. téma**
> első tétele (`installation.md`) a specifikáció lezárása **előtt** készült el. A Felhasználó
> döntése (2026-09-30): **megmaradnak**, nem állítjuk vissza — de a kör többi tételére nem
> precedens.

---

## 0. Hogyan használd ezt a dokumentumot

- **0.1** a kör hatóköre témánként, **0.2** a lista fogalmai — **olvasd el először**.
- **2.** a mért mai állapot, `fájl:sor` hivatkozásokkal (a sorszámok a 2026-09-30-i állapotra
  vonatkoznak; végrehajtás előtt újramérendők).
- **3.** a lezárt döntések **témánként** (3.1–3.8), mindegyik végén a téma **dokumentációs**
  érintettségével. **Ezeket ne döntsd el újra másképp** — ha mégis kell, írd oda, mi változott.
- **4.** az elvetett alternatívák (audit-nyom — ne javasold újra indok nélkül).
- **5.** a 3. témában megírandó doksi-szakasz vázlata; **8.** az új analyze-riport vázlata;
  **9.** a meta-promptba beírandó szabály.
- **6.** a végrehajtási csomagok és a sorrend; a tételes pipálólista a `-tasks.md`.
- **7.** a nyitott kérdések. **10.** a napló — ami ott nincs dátummal, az nem készült el.

## 0.1 A kör hatóköre

**1. téma — az improve-listákra és a meta-promptra mutató hivatkozások felszámolása.** Az
`improve-list*.md` és a `meta-improve-prompts.md` a keret fejlesztésének **belső** anyagai. A
dokumentáció és a telepített kimenet a **termék** leírása: annak az olvasónak szól, aki ezeket a
fájlokat nem látja. Egy „a list16 utáni állapotra" alcím vagy egy `(L16-D25)` zárójel számára
feloldhatatlan, és a termék állításait egy belső munkadokumentumhoz köti.

**A „termék"** ebben a körben: `README.md`, `README-HU.md`, `ale-spec-directory-structure.md`, a
`docs/` fa, és minden, ami települ vagy telepít — `prompts/skills-{hu,en}/`,
`prompts/shared-{hu,en}/`, `prompts/agents-{hu,en}/`, `prompts/lang/`, `prompts/scripts/`,
`prompts/ci/`, `install.sh`, `install.ps1`. **Nem termék:** `prompts/improve-list*.md`,
`prompts/meta-improve-prompts.md`.

**2. téma — a `ci-run-review-merge.sh` lokális módja.** A központosított kör belépője csak CI-ben
volt teljesen futtatható: a `claude-code` ágens kulcsát env varból követelte akkor is, ha a
fejlesztő gépén a `claude` be van jelentkezve, és a doksi 12. példája ki sem írta ezt a kulcsot.
Cél: a kör a fejlesztő gépéről, a meglévő `gh` és `claude` bejelentkezéssel is fusson.

**3. téma — a `plan.md` három táblája a dokumentációban.** A **Gépi futtatási tábla**, a
**Spec-lefedettség** és a **Fordított lefedettség** kötelező, gépileg olvasott táblák, a doksiban
mégsincs leírva sem a felépítésük, sem a szerepük. A Felhasználó egy éles projekt `plan.md`-je
kapcsán vette észre (a `Fázis` cellában a régi `mindkettő` érték állt, és nem volt világos, hová
kerül a post-merge és a dev-teszt jelölése).

**4. téma — a kör munkarendje.** Ebben a körben az ágens specifikálás közben már végrehajtott
(átírt egy CI-scriptet és négy doksi-fájlt). A keret fejlesztési folyamatában nincs kimondva, hogy
a specifikáció és a végrehajtás két szakasz, és a váltás a Felhasználó döntése.

**5. téma — az `analyze-report.md`.** Egy éles riport (`cycle-37`) alapján nem egyértelmű: mit
jelent a „Javítandó tételek (AR1)"; mi a „Must Fix" és a „Suggestions" viszonya; minek pipálós a
riport listája, ha az `analyze-task.md`-ben is van egy; és hogy a lista az első feltérképezésé vagy
az összes iterációé. A tételek szövege olvashatatlan, a leltár és a generált táblák kódokkal teliek.

**6. téma — a „próza" szó és a suta tükörfordítások.** A keret a saját szövegeiben „prózá"-nak
nevezi a folyó szöveget, a kapu nélküli szabályt és a szabad leírást, és több fogalmat szó szerint
fordít („Validált alap", „túlélt tétel", „triázs"). A felhasználó ezekből nem érti, miről van szó.

**7. téma — a `validation-report.md` és a `code-review.md`.** A validálási riport jobb szerkezetű
(kör-fejezetek, lépés-tábla, DoD-tábla, döntés), de ugyanazok a nyelvi hibák vannak benne, a
review-riport pedig egyetlen, minden körben felülírt fájl.

**8. téma — `as-merge-deploy-test`: PR nélkül a ciklus a dev-tesztig tart.** A PR nélküli
ciklusvég ma a merge előtti tesztekkel és a beolvasztással zárul, a dev deploy és a dev-teszt a
`list16` óta a kereten kívül van. PR nélkül (izolált, lokális mód) minden a fejlesztő kezében van,
tehát a ciklus a teszt-környezetig vihető, és a dev-teszt eredménye visszacsatornázható — POC-nál
ez különösen kényelmes.

## 0.2 A lista fogalmai

- **iteráció** — az analyze hurok egysége: egy diagnózis + a felhasználó döntése + a javítás.
- **elemzés** — egy ágens-futás egy hatókörrel; egy iteráció diagnózisa négy, egyszerre futó
  elemzés (duplikáció és alulspecifikáció · ambiguitás és lefedettség · konvenció-ütközés ·
  végrehajthatóság), plusz a mechanikus kapu.
- **kör** — kizárólag a validálás egysége (`07`: egy validálási futás, `validate/round-NN/`).
- **merge előtti kör** — a `post-merge` fázis (a friss `main`-nel egyesített ciklus-ágon, a
  beolvasztás előtt).
- **PR nélküli ág** — a `conventions.md` `PR submission: no` ciklusvége (ma `09`
  `as-review-and-merge`, a 8. téma után `as-merge-deploy-test`); **PR-es ág** — `09a` → `09b` →
  `09c`, izolált és központosított módban.
- **súlyosság** — `Must fix` · `Suggested` · `Nice to have` (`L17-D22`); **kategória** — a hiba
  fajtája (`L17-D29`).

---

## 2. Mért állapot (2026-09-30)

### 2.1 Kimondott hivatkozás egy listára (1. téma)

| Hely | Szöveg |
|---|---|
| `docs/{hu,en}/centralized-ci.md:342` | `6.2 Futtatási példák — a list16 utáni állapotra` |
| `docs/{hu,en}/installation.md:7` | `Frissítés a list16 után (L16-D14) — …` — **javítva** (10. napló) |
| `prompts/skills-hu/07-validate.md:724`, `skills-en/07-validate.md:726` | `…a list2 analyze-szellemű tervezési hurokra tartozik` |
| `prompts/ci/ci-run-review-merge.sh:2` | `(CE0–CE15, list15 3.1)` |
| `prompts/ci/pipelines/github-test-management.example.yml:14` | `Mért tények (list13 6.9, …)` |
| `prompts/scripts/cycle-status.py:243` | `a list13 előtt inicializált projekt` |
| `install.sh:59` | `(mint a list13-ban volt)` |
| `ale-spec-directory-structure.md:162-163` | a `meta-improve-prompts.md` és az `improve-list*.md` sora |

### 2.2 Rejtett hivatkozás: döntés-azonosítók (1. téma)

`L<kör>-D<nn>` a termékben **~480 előfordulás** (`L13` 106 · `L14` 1 · `L15` 61 · `L16` 275):
skillek 97 + 97 · scriptek 85 · `prompts/ci` 64 · `docs` 44 · `ale-spec-directory-structure.md` 30 ·
`prompts/lang` 24 · közös blokkok 12 + 12 · ágensek 4 + 4 · `install.ps1` 5 · `install.sh` 4.
Legsűrűbb: `ci-run-review-merge.sh` (36), `09-review-and-merge.md` (26 + 26), `run-tests.py` (22),
`version-bump.py` (20), `09c-merge.md` (19 + 19), `analyze-gate-check.py` (17).
**`7/<betű>`** (a meta-prompt elveire): 24 — `docs/*/self-healing-loops.md` (4 + 4), `run-tests.py`
(3), `analyze-gate-check.py` (2), `03b`/`06`/`07` (1-1, mindkét nyelven).

### 2.3 Csupasz azonosítók (1. téma)

Nyers előfordulás: `D<n>` 783 · `CE<n>` 293 · `P<n>` 167 · `Q<n>` 43 · `G<n>` 37 — egy részük a
termék saját kódja vagy nem is azonosító. Példák: `docs/en/living-docs.md:24` `(D3)`;
`skills-{hu,en}/09c-merge.md:53` `(L13-D1 / Q21)`; `docs/en/conventions.md:18` `(L16-D4–D7)`.
A `CE0`–`CE15` definíciója **csak a `list15` `3.1`-ében** áll. A termék saját szabálykódja
(`QF1`, `PW1`, `VP2`, `RD8`, `TMP1`…) nem tartozik ide, ha a definíciója a termékben van.

### 2.4 A lokális futás akadályai (2. téma — kész)

`ci-run-review-merge.sh:412`: a `claude-code` kulcsát csak env varból fogadta el; a 12. doksi-példa
az ágens kulcsa nélkül `exit 2`-vel állt meg; a git-oldal (credential helper, `gh auth token`) már
lokálisan is működött; a `--ci-agent command` újratelepítés megkerülő út volt, de commitolva a CI-t
is kulcs-ellenőrzés nélkülivé tette volna.

### 2.5 A három plan-tábla a dokumentációban (3. téma)

**Ma csak említés:** `docs/*/cycle-artifacts.md:13` (a `plan.md` egyetlen hosszú cellája: a
kilenc oszlop neve, fél mondat a fordított lefedettségről); `self-healing-loops.md:85-90`,
`:205-224` (a táblára épülő kapuk); `living-docs.md:129` (a projekt-szintű tábla sémája
„azonos"); `skills-and-agents.md:12` (felsorolás).
**Hiányzik:** az oszlopok jelentése; a `;`-nkénti külön shell; a takarítás bukáskor is fut;
`{round}` vs. `{phase}` és a dupla `test-report/` előtag (`exit 3`); `junit`/`text`; a `Környezet`
szabályai (`exit 4`); `gyors`/`nehéz` ↔ gyors/teljes kör; a `Fázis` értékei és a régi jelölés; a
fordított lefedettség felépítése és a „nincs spec-forrás → három út"; a spec-lefedettség oszlopai,
a kötelező `TS-NN`, a `Szint` szabálya; a két tábla viszonya; kidolgozott példa.
**Források:** fordított lefedettség — `skills-hu/03a-write-code-plan.md:395-414`, `:48-50`,
`shared-hu/quality-check-plan-code.md:39`; spec-lefedettség — `skills-hu/03b-write-test-plan.md:403-418`,
`:240`, `:462-470`, `shared-hu/quality-check-plan-test.md:27`; gépi tábla — `03b:288-325`,
`run-tests.py` fejléc (20–45.) és `row_phases()`, `quality-check-plan-test.md:16`; a `03b` joga új
sorra a fordított lefedettségben — `03b:81`.
**Amit a kapu mér** (`analyze-gate-check.py:908-965`): `S3` — a sor viseli-e a `[P-…]`-t; `C1` —
minden `DoD-NN`-re vezet-e vissza `[P-…]` (a táblát **visszafelé** olvasva, tehát a „normál" irányt
is ebből méri). **Nem méri**, hogy egy sornak van-e spec-forrása, és hogy minden `[P-…]` szekció
szerepel-e a táblában. A tesztek szintjén a normál irányt a spec-lefedettség méri (`C3`, `TS7`).
**Külső leírás a Felhasználótól:** két kérdéssel keretezi a két irányt („Megterveztünk-e mindent,
amit a spec kért?" / „Van-e a tervben olyan, amit senki nem kért?"), a fordított irányt a
hatókör-túllépés és a kéretlen aranyozás elleni védelemnek nevezi („Scope gate"). Pontatlan benne:
„a kapu azonnal FAIL-re fut" (ma nem); „két lehetőség" (a termékben három); „nem szűkítheti" (azt
a normál irány méri).
**A példa forrása:** egy éles projekt `cycle-40` planje (route-szintű autorizáció egy proxyban) —
szó szerint nem vehető át (ügyfél-, környezet- és registry-nevek).

### 2.6 Az analyze-riport ma (5. téma)

- **Szerkezet** (`lang/hu/05-analyze.md`, `skills-hu/05-analyze.md`): fejléc (`Státusz` · `Futás` ·
  `Aktuális lépés` · `Hurok` · `Triázs (TR1)` · `Javítási lista` · `Validált alap … (BR1)`) ·
  `Összefoglaló` · `## Javítandó tételek (AR1)` (`### Must Fix` pipálható tételekkel, `###
  Suggestions` szabad felsorolás) · `Végrehajthatósági leltár (6. kategória)` · két generált tábla ·
  `## Hurok-napló` (`### Iteráció N`, azonosítókkal és darabszámokkal, **tétel-lista nélkül**).
- **`analyze-task.md`** (`lang/hu/05-analyze.md:108-133`): a triázsban jóváhagyott tételek +
  `## Elvetett tételek` (a későbbi iterációk szűrő-memóriája).
- **Új tételek a lista végére** (`05-analyze.md:307`), triázs minden diagnózis után az új
  tételekre (`:396`), azonosítók stabilak (`agents-hu/analyzer-exec.md:108`) — **egyik fájl sem
  mondja meg, melyik iteráció találta a tételt**.
- **Kettős állapot:** riport `[x]` + `megoldva (iter n)` ↔ task-lista `[x]` + `kész (iter n)`.
- **Kódok a felhasználónak szóló szövegben:** `AR1` (az „élő riport" szabály, `05-analyze.md:297`),
  `TR1`, `BR1`, `KX3`; az `AF`/`AC`/`AN`/`AX` előtag magyarázatlan (`analyzer.md:34-36`).
- **A kapu** (`--report-only`, RC1–RC3, `analyze-gate-check.py:2625-2722`): a task-tételek
  azonosítója szerepel-e a riportban; megvan-e a négy mező; `PASS` mellett nincs `[ ]`. A mezők
  **meglétét** méri, a tartalmukat nem.
- **Olvasók:** `cycle-status.py:312`, `:548`; `06-implement`, `manual-test-plan` (a `Státusz` és a
  `Validált alap` mező); a fixer-ágensek és a `fix-mode-*` blokkok.
- **Az éles `cycle-37`:** „18 kész" ↔ „16 Must Fix"; a task-lista az `AF-01 … AF-05`-öt egy sorba
  vonja; a „10/10 + 6/6 felvéve" két triázsból három diagnózis — csak a fejléc számából sejthető;
  a naplóban egyetlen „Iteráció 1" fogja össze a kettőt, a fejléc „Hurok: 1 / 3"; az `AF-08` és az
  `AF-10` nyom nélkül hiányzik, miközben „0 elvetve".

### 2.7 A tételek szövege (5. téma)

A `cycle-37` négy tétele szó szerint: *„AF-01 · Az ellentmondás: A Spec-lefedettség tábla kétszer
szerepelt. · Miért blokkol: Elcsúszó TS/DoD mapping. · Hogyan lenne helyes: Egy kanonikus tábla."*
· *„AF-02 · alulspecifikáció (KX3) · … Hogyan lenne helyes: TS-08 + manual: spec TS-02 (AC-01
szerint)."* · *„AF-03 · … Miért blokkol: Naplóregresszió zöld HTTP mellett. · Hogyan lenne helyes:
TC-27/TC-28."* · *„AF-04 · … Miért blokkol: Pytest-író találgatna."*
**Hibák:** távirati töredék; magyarázatlan azonosítók és kódok; nincs `fájl:hely`; a `Hogyan lenne
helyes` a **javítás során született** azonosítókat nevezi meg (utólag átírt mező); a `Miért
blokkol` nem következmény. A szabály megvan (`analyzer.md:150`, `05-analyze.md:313-319`), formai
padló nélkül; az orchestrátor az azonosítót szó szerint veszi át (`:321`), a szöveget tömöríti.

### 2.8 A végrehajthatósági leltár (5. téma)

Az `analyzer-exec` (`analyzer-exec.md:99-104`) és a kapu sorai: futtatott artefaktumok (`A1`),
szövegben ígért tesztek, artefaktum-tulajdon, státusz-frissítő task (`T3`), marker (`T1`/`T2`),
destruktív műveletek, horgony (`A2`), artefaktum-hang (`A3`). Kötelező, mert a 6. kategória
tipikus eredménye „nincs baj", és üres listából nem látszik, hogy lefutott (`05-analyze.md:553-560`).
**Gondok:** csak a 6. kategóriának van; kódokkal teli; nem iterációhoz kötött; a „rendben" sorok
a felhasználónak nem döntési információk. A `cycle-37` szövege: *„Futtatott artefaktumok (kapu,
A1): rendben · Prózában ígért tesztek: rendben · … · Destruktív műveletek: rendben — jóváhagyás
(T051) + immutable tag + rollback (T057 -n dsp01) + .rollback-state · Horgony-feloldás (kapu A2 +
szimbólum-ítélet): feloldható · Artefaktum-hang (kapu A3 + címzett-ítélet): rendben"*.

### 2.9 A „próza" szó (6. téma)

Magyarul **61** (`prózában` 25 · `próza` 15 · `prózaként` 5 · `prózát` 4 · `prózája` 3 · `prózai`
3 · egyéb 6), angolul `prose` **53**. Legsűrűbb: `analyze-gate-check.py` (9), `03b` (7 + …),
`docs/*/self-healing-loops.md` (7 + …), `analyzer-exec.md` (4), gemini-agent JSON-ok,
`lang/*/00-init-project.md` (3); továbbá `05`, `08`, `09`, `quick-flow`, `quality-check-plan-*`,
`spec-artifact-transfer`, `run-tests.py`, `version-bump.py`, `install-helper.py`,
`ci-run-review-merge.sh`, `docs/*/{living-docs,conventions,centralized-ci,skills-and-agents,cycle-artifacts}.md`,
`lang/hu/descriptions.json`, `lang/hu/05-analyze.md` (a riport-sablon: „Prózában ígért tesztek").
**Négy jelentés:** (1) folyó szöveg vs. tábla; (2) szabad szöveg vs. előírt szerkezet; (3) kapu
nélküli szabály; (4) emberi olvasásra szánt magyarázat.

### 2.10 A két generált lefedettségi tábla (5. téma)

`## Lefedettségi mátrix (követelmény ↔ task)` (`DoD-NN` → `[P-…]` → task, egyszer, a konvergáló
iteráció kapu-kimenetéből, `lang/hu/05-analyze.md:63-77`) és `## Plan-szekció ↔ task (PID1)`
(`[P-…]` → taskok, `:79-88`). A `[P-…]` → task hozzárendelés mindkettőben szerepel; a második a
**támogató** szekciókat (mock, tesztstratégia) és a „nincs task, indokolt" sorokat adja hozzá.
Iterációnként egyik sem kell: a lyuk megállapításként jelenik meg.

### 2.11 A négy párhuzamos elemzés és a `slices/` (5. téma)

Az orchestrátor egy üzenetben indítja az `analyzer`-t háromszor (három hatókör) és az
`analyzer-exec`-et (`05-analyze.md:43`, `:192`). A `slices/` a három `analyzer`-futás bemenete (a
kapu szó szerint kivágja a dokumentumokból; saját `.gitignore`: `*`; minden futás felülírja; a
`cycle-37`-ben 100 + 90 + 58 KB). A riport-sablon a felhasználónak magyarázza, hogy bemenet
(`lang/hu/05-analyze.md:26-36`). A „kör" a promptokban egyszerre elemzés és iteráció. A doksi
kódokkal, a 4.6 közös konvenciói között említi (`self-healing-loops.md:7`, `:26`, `:172`).

### 2.12 A validálási riport (7. téma)

Sablon: `lang/{hu,en}/07-validate.md:15-110`; a kör-fejezetet és az `## Összegzés`-t a
`round-log.py` írja, a `# Validation History`-t a `failure-counter.py` (`round-log.py:37`). Az éles
`cycle-36`: 3 kör (FAIL → megszakadt → PASS).
**Jó:** kör-fejezetek, lépés-tábla, DoD-tábla, a kör döntése, összegzés.
**Hibák:** (1) szabálykódok (`RV1`, `2/a`, `2/b`, `VD3/VD3a`, `VD10`, `VD13`, `TR3`, `TR5`, `TB1`);
(2) a bukott elemek puszta azonosítók (a sablon leírást kér, `:40-44`); (3) a `Suggestion`-ök
tartalma és sorsa nem látszik; (4) a `### Kódreview` a lépés-táblát ismétli, egy lépés két sort kap,
az időrend keveredik; (5) `# Validation History`: angol, gépi, más számozású; (6) `RUN-EXEMPT:`,
`TELJES`/`KÖNNYŰ`, `Interrupted` a felhasználónak szóló szövegben; (7) a „Javító kör" a körön belül;
(8) az eredmény-cella technikai részletet hoz a következtetés helyett.

### 2.13 A kódreview riportja (7. téma)

Egy fájl (`test-report/code-review.md`), minden kör felülírja (`07-validate.md:379-380`); a review
körönként fut (teljes körben a teljes diffre, gyors körben a nyitott `Must Fix`-ekre, `:195`,
`:339`). A Sonar-riport és a `results.json` körönként a kör mappájába kerül, a review nem — a
`cycle-36` 1. körének review-ja elveszett. A tételek szövege **jó**; gond: nincs körökre bontva, a
`[x]` = javítva (hol „✅ javítva", hol nem), a `Suggestion`-ök sorsa hiányzik, kódok (`TB1`,
`VD12`, `K02`), eltérő címkék, a `Státusz: Kész` mást jelent, mint a ciklus `Kész`-e. A PR-review
(`09b`) a `test-report/ci-code-review.md`-be ír (`09b-review.md:72`), ugyanabba a mappába; a `09c`
kapuja mindkét fájlt olvassa (`09c-merge.md:59`).

### 2.14 A PR nélküli ciklusvég és a `list16` határa (8. téma)

A `09` lépései (`09-review-and-merge.md:79-86`): doc-sync ellenőrzés → a `main` behozása + verzió-
léptetés → merge előtti kör (`test-report/post-merge/`) → beolvasztás megerősítés után → roadmap,
`cycle-status.md`; a merge előtti kör bukásakor a léptetés visszaáll, a `main` érintetlen
(`:205-219`). A `list16` (lezárt): `L16-D2` — a dev-teszt kikerül (*„a `main` egy állapotát méri,
ciklushoz nem köthető"*); `L16-D3` — a ciklus a merge-nél zárul; `L16-D32` — a doksi kereten kívül
mutatja. Ma **nincs deploy-szekció** a `conventions.md`-ben (`lang/hu/00-init-project.md:136`); a
deploy-receptek a ciklusok `plan.md`-jében és a `test-conventions.md` környezet-táblájában élnek. A
`Fázis` ma három értéket ismer; a régi dev-teszt értékre `exit 3`.

---

## 3. Lezárt döntések

### 3.1 List-hivatkozások (1. téma)

- **`L17-D1` — a hatókör a kimondott hivatkozás (2.1) és minden `L<kör>-D<nn>` és `7/<betű>`
  (2.2), a 0.1 minden termék-fájljában.** Ahol a hivatkozás egy szabály indoklását hordozta, a
  tartalom marad (ha a termék olvasójának kell), csak a mutató tűnik el. A csupasz kódok (2.3)
  sorsa: `Q1`, `Q2`.
- **`L17-D2` — az `ale-spec-directory-structure.md`-ből is kikerül** a `meta-improve-prompts.md`
  és az `improve-list*.md` sora.

**Dokumentáció:** a téma maga a doksi (és a telepített kimenet) átírása; minden érintett oldal
mindkét nyelven, a `docs-tree-check.py` paritásával.

### 3.2 A CI-belépő lokális módja (2. téma — KÉSZ)

- **`L17-D3`** — `--local` kapcsoló a `ci-run-review-merge.sh`-n (nem új script); CI-ben változatlan.
- **`L17-D4`** — `GH_TOKEN` hiányában `gh auth token`; `AS_PROVIDER` alapból `github`; a
  `claude-code` kulcsa helyett `claude auth status` `loggedIn: true`; a beállított env var elsőbb.
- **`L17-D5`** — csak a `claude-code` helyi bejelentkezését ismeri fel (a `cursor`-nál a kulcs
  kötelező marad: a `cursor-agent` kulcs nélkül is `exit 0`).
- **`L17-D6`** — két lokális védelem a `CE1`-ben (`exit 2`): nincs commitolatlan módosítás a
  követett fájlokban, a helyi ág nem jár az origin előtt.
- **`L17-D7`** — a kör egyébként azonos (review, push, pipa, merge); a CI-commitok szerzője marad
  `alespec CI` (a `CE9` felismerése miatt). Próbához `--local --dry-run`.

**Dokumentáció:** kész — `docs/{hu,en}/centralized-ci.md` (3.1, 5. *Lokális mód*, 12. példa),
`ale-spec-directory-structure.md`.

### 3.3 A `plan.md` három táblája (3. téma)

- **`L17-D8` — a leírás helye: új `10.2` szakasz a `docs/{hu,en}/cycle-artifacts.md`-ben** („A
  `plan.md` táblái"), a `10.1` után. Nem új oldal, nem a `full-flow`, nem a `self-healing-loops`.
- **`L17-D9`** — a `cycle-artifacts.md:13` `plan.md` cellája rövidül: a tábla-részletek helyett
  egy mondat és egy link a `10.2`-re.
- **`L17-D10`** — kereszt-linkek a `10.2`-re: `full-flow.md` 4.2, `self-healing-loops.md` 4.6
  (`TP4/b`/`RUN1`), `living-docs.md` 11.3; az oldalindex (`docs/*/README.md`) és a nyitólapok
  (`README.md`, `README-HU.md`) sora kiegészül a „`plan.md` táblái" szavakkal.
- **`L17-D11`** — a példa anonimizált: a `cycle-40` szerkezete, semleges nevekkel és
  `127.0.0.1`/`<host>` címekkel; a gépi tábla a **mai** szabályt mutatja (a 8. téma után a
  `dev-test` értékkel együtt), nem a régi `mindkettő`-t.
- **`L17-D12`** — a leírás nem hivatkozik listára; a termék saját kódjai (`SC1`, `TP1`, `TP4`,
  `PH1`, `TS7`, `EV2`–`EV5`, `S3`, `C1`, `C3`, `RUN1`) maradhatnak.
- **`L17-D66` — a `10.2` a két irányt két kérdéssel vezeti be** (spec → terv: „megterveztünk-e
  mindent, amit a spec kért?"; terv → spec: „van-e a tervben olyan, amit senki nem kért?"), a
  fordított irányt a hatókör-túllépés és a kéretlen aranyozás elleni védelemként indokolja, és
  kimondja, hogy a normál irányt a keret **két helyen** méri: a képességek szintjén ugyanabból a
  Fordított lefedettség táblából visszafelé (`C1`), a tesztek szintjén a Spec-lefedettségből (`C3`,
  `TS7`). A külső leírás három pontatlanságát nem veszi át.
- **`L17-D67` — a scope-kapu rése bezárul:** új ellenőrzés az `analyze-gate-check.py`-ban (a
  `03a` lezárásakor és a `05`-ben), FAIL, ha (a) a Fordított lefedettség egy sorában nincs
  `DoD-NN` / követelmény-hivatkozás, vagy (b) a `Tervezett módosítások` egy `[P-…]` szekciója nem
  szerepel a táblában. Kivétel: teszt- és támogató szekciók, amelyek forrása a támogatott `DoD-NN`
  vagy egy kimondott „támogató" jelölés (az alak a `L17-D36` „Támogató plan-szekciók" blokkjával
  összhangban, a végrehajtáskor).

**Dokumentáció:**

| oldal (hu + en) | mi változik |
|---|---|
| `cycle-artifacts.md` | új `10.2` (5. szakasz vázlata); a `:13` cella rövidül |
| `full-flow.md` 4.2 · `self-healing-loops.md` 4.6 · `living-docs.md` 11.3 | link a `10.2`-re |
| `docs/*/README.md` · `README.md` · `README-HU.md` | az oldalindex-sor leírása |
| `self-healing-loops.md` (kapu-tábla) | az `L17-D67` új kapu-sora |

### 3.4 A kör munkarendje (4. téma)

- **`L17-D13` — két szakasz, kimondott váltással.** Specifikáció alatt az ágens **csak** a
  `prompts/improve-listNN.md`-t (és a `-tasks.md` párját) írja, a kör branch-én. A végrehajtás
  csak a Felhasználó kifejezett jelére indul („hajtsd végre"), és a lista állapota ezt rögzíti.
- **`L17-D14`** — a kétértelmű kérés („írjuk át", „kerüljön be") specifikációs kérés: a listába
  kerül; bizonytalanságnál az ágens rákérdez.
- **`L17-D15`** — olvasni, mérni, scriptet futtatni, a scratchpadben próbálni szabad; a repó
  fájljait írni nem.

**Dokumentáció:** nincs termék-doksi (a meta-prompt nem termék); a beírandó szöveg a 9. szakaszban.

### 3.5 Az analyze-riport (5. téma)

**Súlyosság és a `Must fix`**

- **`L17-D22` — három súlyosság, angol néven mindkét nyelven: `Must fix` · `Suggested` · `Nice to
  have`.** `Must fix` — kötelező, a hurok kérdés nélkül javítja (a kapu minden blokkoló tétele és
  az `L17-D25` szerinti elemzés-tétel); `Suggested` — javasolt javítás, amely blokkolhat,
  rákérdezünk (a mai triázsba menő „Must Fix" nagy része); `Nice to have` — nem blokkoló
  finomítás (a mai `Suggestion`), rákérdezünk. A címkék nem fordítódnak.
- **`L17-D23` — a felhasználó csak a `Suggested` és a `Nice to have` tételekről dönt**,
  iterációnként egy üzenetben, az ágens ajánlásával; a riportban a „triázs" és a `TR1` helyett
  „A felhasználó döntése: mit javítsunk".
- **`L17-D24` — `PASS`:** a lezáró iteráció nem hozott új `Must fix`-et, és minden iterációban
  minden `Must fix` és minden kért `Suggested` / `Nice to have` elkészült; a nem kért tétel nem
  blokkol.
- **`L17-D25` — a `Must fix` zárt kritériumlistához kötött (`MK1`–`MK6`), bizonyítékkal.** Egy
  elemzés-tétel csak akkor `Must fix`, ha megnevezi a kritériumot és a `Bizonyíték` mezőben hozza
  az előírt `fájl:sor` konkrétumot; különben — és kétség esetén — `Suggested`. Próbakérdés: *a `06`
  e nélkül mást vagy semmit nem implementálna, illetve a `07` nem tudná bizonyítani, hogy kész?*

  | kód | kritérium | a `Bizonyíték` kötelező tartalma |
  |---|---|---|
  | `MK1` | lefedettségi rés — egy `DoD-NN` / követelmény nem jut el `[P-…]`-ig vagy taskig | a `DoD-NN` helye + a hiányzó láncszem |
  | `MK2` | ellentmondó konkrétum — két dokumentum ugyanarra eltérő konkrét értéket mond | mindkét oldal `fájl:sor` + a két szó szerinti érték |
  | `MK3` | végrehajthatatlan task — nem létező parancs / fájl / előfeltétel létrehozó task nélkül, vagy a sorrend miatt nem futhat | a task + a hiányzó elem + hogy nincs létrehozója |
  | `MK4` | bizonyíthatatlan kész — egy `DoD-NN`-hez nincs a `07`-ben lefutó teszt, vagy az elfogadási feltétel nem eldönthető | a `DoD-NN` + a hiányzó / nem eldönthető elem |
  | `MK5` | kötelező szabály megsértése — ütközés a `conventions.md` / `test-conventions.md` egy kötelező szabályával | a szabály `fájl:sor`-a szó szerint + a sértő hely |
  | `MK6` | veszélyes művelet védelem nélkül — osztott környezetet érintő destruktív lépés jóváhagyás / visszaállítás nélkül, titok parancssorban | a lépés + a hiányzó védelem |

  **Nem `Must fix`:** átfogalmazás; eltérő értéket nem hordozó duplikáció; levezethető hiányzó
  részlet; stílus, hang, útvonal-formátum. A kapu **visszasorolja** `Suggested`-be azt a `Must
  fix`-et, amelyből hiányzik az `MK` kód vagy a bizonyíték (`MK2`/`MK5`: két `fájl:sor`, a többi:
  legalább egy). A kapu saját blokkoló tételei (`G-NN`) kód nélkül is `Must fix`-ek.
  Érintett: `agents-{hu,en}/analyzer.md:106`, `analyzer-exec.md:70`, `05-analyze.md:220`, `:367`, a
  gemini-agent JSON-ok, a `fix-mode-*` blokkok, `analyze-gate-check.py`.
- **`L17-D29` — a kategória marad, az `MK` nem váltja ki.** Minden tétel viseli a kategóriáját
  (duplikáció · alulspecifikáció · ambiguitás · lefedettség · konvenció-ütközés · végrehajthatóság;
  a kapu tételeinél „mechanikus kapu" + a kapu-szabály); az `MK` csak a `Must fix`-en áll, emberi
  névvel és zárójeles kóddal („végrehajthatatlan task (`MK3`)"). A táblában külön `Kategória` és
  `Súlyosság` oszlop.
- **`L17-D41`** — a `Nice to have` teljes blokkot kap (azonosító + a mezők), mint a `Suggested`.
- **`L17-D42`** — a kapu nem blokkoló javaslatai `Nice to have` tételek (`G-NN`, a `Kategória`
  oszlopban „mechanikus kapu" + a szabály).
- **`L17-D47` — a két javítás után is visszajövő hiba:** ha a javító ágens két egymást követő
  iterációban megpróbálta kijavítani, de az elemzés mindkétszer újra megtalálta, az `A felhasználó
  kérte a javítást` oszlopban **„döntésed kell"** áll (a `Must fix`-nél is), mellette „két javítás
  után is visszajött"; a hurok megáll, a `Hogyan lenne helyes` mezőben a döntendő kérdés. A
  „túlélés-szabály" / „túlélt tétel" kifejezés a termékből kikerül.

**Szerkezet**

- **`L17-D16` — a tételek a meglévő `## Hurok-napló` `### Iteráció N` alfejezeteibe kerülnek**;
  a riport tetején álló összefésült lista megszűnik. Minden iteráció a saját megállapításait
  hordozza, a napló mai mezői (célfázis, javítás, újragenerálás, eredmény) mellette maradnak; a
  lezárt iteráció nem íródik át.
- **`L17-D28` — egy iteráció = egy diagnózis + a felhasználó döntése + a javítás.** Minden
  re-analyze új iterációt nyit; a `max X` ezeket számolja; a záró iteráció is kap alfejezetet („nincs
  megállapítás"). A `cycle-37` így három iteráció lett volna.
- **`L17-D26` — az iteráció áttekintő táblája; a pipa oszlopának neve „A felhasználó kérte a
  javítást".** Értékek: `[x]` · `[ ]` · `kötelező` (`Must fix`) · `döntésed kell` (`L17-D47`).
  Alatta tételenként a részletes blokk **pipa nélkül**.
- **`L17-D17` — a pipa a felhasználó javítási döntése, nem a javítás állapota**; csak a `Suggested`
  és a `Nice to have` tételek pipálhatók; a döntés után nem változik; a „javítás alatt / kész"
  állapot a task-listán él (`L17-D27`).
- **`L17-D18`** — a lista címe nem „Javítandó tételek", és nincs benne szabálykód; a táblát
  „Megállapítások és a felhasználó döntése" cím vezeti be (a végleges szöveg mindkét nyelven a
  végrehajtáskor).
- **`L17-D19` — a tétel mezői:** `Az ellentmondás` (vagy `MK`-nál `Bizonyíték`) · `Miért
  blokkol(hat)` · `Hogyan lenne helyes` · `Célfázis`; `Állapot` mező nincs. Egy korábbi
  iterációból visszatérő tétel az új iterációban ugyanazzal az azonosítóval, „visszatérő, Iteráció
  N-ből" jelöléssel jelenik meg.
- **`L17-D20`** — amit egy korábbi iterációban nem kért a felhasználó (`[ ]`), azt a későbbi döntés
  nem kérdezi újra (ez váltja ki a mai `## Elvetett tételek` szakaszt).
- **`L17-D27` — minden iterációnak saját task-listája van: `analyze/iter-NN/analyze-task.md`**
  (a riport `### Iteráció N` számozásával). Pontosan az iteráció `kötelező` és `[x]` sorai —
  sem több, sem kevesebb. Az ágens munkalistája (`nyitott` · `javítás alatt` · `kérdés` · `kész`),
  a fixerek bemenete ebből szűrődik; lezárt iteráció listája nem íródik át. A mai egyetlen
  `analyze-task.md` megszűnik.
- **`L17-D21` — a kapu (RC1–RC3) átírandó:** iterációnként (a) a task-lista = a tábla `kötelező`
  + `[x]` sorai; (b) az iteráció lezárásakor minden tétel `kész`; (c) a mezők megvannak (`L17-D43`);
  (d) az iteráció táblája minden, az elemzésektől és a kaputól kapott azonosítót tartalmaz (az
  `AF-08`/`AF-10`-típusú nyom nélküli eltűnés ellen).
- **`L17-D44` — a fejléc öt sor:** `Státusz` · `Futás` · `Aktuális lépés` · `Iterációk: n / max
  X` · **`Elemzett állapot`** (*„main @ `<SHA>` · ciklus ág `<branch>` @ `<SHA>` · a friss main
  behozása: igen / nem kellett"*, a mai `Validált alap` helyett). A `Triázs` és a `Javítási lista`
  sor megszűnik, a `BR1` kód kikerül. A mező kulcsa minden olvasóban változik (`06-implement`,
  `manual-test-plan`, a merge-ág, `analyze-gate-check.py`, `cycle-status.py`).
- **`L17-D40` — az `Összefoglaló` alatt egy sor:** *„Minden iteráció négy elemzést futtat egyszerre:
  duplikáció és alulspecifikáció · ambiguitás és lefedettség · konvenció-ütközés ·
  végrehajthatóság — plusz a mechanikus kaput."* A `slices/` magyarázata kikerül a riportból
  (legfeljebb egy lábjegyzet).

**Szöveg**

- **`L17-D30` — a tétel szövege laikus olvasónak is érthető.** Mérce: egy fejlesztő, aki a
  ciklust nem ismeri és a dokumentumokat nem nyitja meg, megérti, mi a baj, mi lenne a
  következménye, mi lenne a jó. Teljes mondatok; minden azonosító az első említéskor a jelentésével
  („a `TS-02` forgatókönyv (token nélküli asset-letöltés)"); nincs szabálykód; `Az ellentmondás`
  mindkét oldala `fájl:sor`-ral (vagy egyoldalú hiánynál: mi hiányzik, mi várná el); `Miért
  blokkol(hat)` = konkrét következmény a `06` / `07` szemszögéből; `Hogyan lenne helyes` = a
  dokumentum célállapota a javítás előtti nézőpontból, nem a javításkor születő azonosító.
- **`L17-D31`** — a diagnózis-szöveg a diagnózis pillanatában rögzül; a javítás eredménye az
  iteráció `Javítás` blokkjába és a task-listára kerül.
- **`L17-D32`** — a szöveget az elemzés írja, az orchestrátor szó szerint veszi át; összefésüléskor
  nem tömörít (két azonos találatnál az egyiket tartja, a másik azonosítóját hozzáírja).
- **`L17-D43` — gépi padló a szövegen**, a riport lezárásakor FAIL: `Az ellentmondás` legalább egy
  `fájl:sor`; nincs szabálykód a mezők szövegében; a `Hogyan lenne helyes` nem hivatkozik a
  diagnózis pillanatában még nem létező `TC-NN`/`TS-NN`-re. Minimális szószám nincs.

**Ellenőrző és lefedettségi táblák**

- **`L17-D33` — a `Végrehajthatósági leltár` beolvad egy iterációnkénti ellenőrző táblába**, hét
  sorral (a hat kategória + a mechanikus kapu); a kapu gépiesen ellenőrzi, hogy mind a hét sor
  megvan és lefutott — ez váltja ki a mai „megvan-e a leltár" minőségellenőrzési pontot.
- **`L17-D37` — angol cím, tábla, szabad szöveg nélkül:** `Checks run` (`Check` · `Ran` ·
  `Findings`); a végrehajthatóság alatt `Executability checks` altábla (`Check` · `Result`), a
  nyolc ellenőrzés soronként. Szabad szöveges blokk, „x + y + z" egy cellában, szabálykód nem
  megengedett. A sorok neve és a cellák a projekt nyelvén.
- **`L17-D34` — a sorok a felhasználó nyelvén szólnak** — minta a `cycle-37` leltárából:

  | ma | helyette |
  |---|---|
  | Futtatott artefaktumok (kapu, A1): rendben | Minden script és fájl, amelyet egy task futtat, létezik, vagy egy korábbi task létrehozza. |
  | Prózában ígért tesztek: rendben | Minden teszt, amelyet a terv szövege megígér, szerepel a teszt-táblákban, és van task, amely megírja. |
  | Artefaktum-tulajdon: rendben | A terv csak a ciklus saját fájljait írja elő — másik fázis vagy a felhasználó fájlját nem. |
  | Státusz-frissítő task (kapu, T3): nincs | Nincs olyan task, amely egy dokumentum státuszát frissítené; ebben a ciklusban nem is kell. |
  | Marker-helyesség (kapu, T1/T2): rendben | Minden task jelöli, hogy tesztet ír, kódot ír, ellenőriz vagy környezetet módosít; környezet-módosító jelölés nem áll repó-fájlon. |
  | Destruktív műveletek: rendben — jóváhagyás (T051) + immutable tag + rollback (T057 …) | A megosztott környezetet módosító lépés (a T051 telepítés) előtt jóváhagyást kér, változatlan image-címkével dolgozik, és van visszaállító lépése (T057). |
  | Horgony-feloldás (kapu A2 + szimbólum-ítélet): feloldható | Minden fájl- és sorhivatkozás létező helyre mutat, és ott a hivatkozott kód áll. |
  | Artefaktum-hang (kapu A3 + címzett-ítélet): rendben | A dokumentumokban nem maradt az AI-ágensnek szóló utasítás-szöveg. |

  Hibánál a cella a megállapítás azonosítójára mutat („Hiba — lásd `AX-01`").
- **`L17-D36` — a két lefedettségi tábla egy táblává olvad, a riport végén, egyszer**: „A
  jóváhagyott terv lefedettsége" = a `DoD`-kulcsú mátrix + „Támogató plan-szekciók (nem egy
  DoD-hoz tartoznak)" + „`DoD-NN`-en túli követelmények". A `Plan-szekció ↔ task (PID1)` szekció
  megszűnik; a kapu egy blokkot generál (a `[P-…]` ↔ task ellenőrzés a generálásban marad);
  emberi fejlécek, kód nélküli cím.

**Szóhasználat és hatókör**

- **`L17-D38` — *iteráció* és *elemzés*** (0.2): a riportban, a `05` skillben, a sablonban, az
  ágensekben és a doksiban; a „kör" / „diagnoszta-kör" / „hurok-kör" az analyze-ban nem használatos.
- **`L17-D45` — a quick-flow-ban csak a címkék változnak** (a quick-flow ugyanazt az `analyzer`
  ágenst hívja, a három szint és az `MK` onnan átjön): a skill ágens-táblája a három szintet nevezi
  meg; a `Must fix`-et javítja, a másik kettőt megkérdezi. Új szabály nincs, a telepített méret
  ≤ 445 sor marad.
- **Futó ciklusok régi szerkezetű riportjával nem foglalkozunk** (a Felhasználó döntése).

**Dokumentáció (5. téma):**

| oldal (hu + en) | mi változik |
|---|---|
| `self-healing-loops.md` 4.4 | az elején a négy elemzés egyszerű magyarázata + tábla (`L17-D39`); az ábra (triázs-csomópont, `analyze-task.md`) az új szerkezetre; a `:172` bekezdés kódok nélkül, a 4.4-re mutat |
| `self-healing-loops.md` 4.6 | a három súlyosság, az `MK` kritériumok, a „két javítás után is visszajövő hiba" |
| `cycle-artifacts.md` | az `analyze-report.md`, az `analyze-task.md` → `analyze/iter-NN/analyze-task.md`, a `slices/` sora |
| `full-flow.md` · `skills-and-agents.md` (a `05` sora) · `process-diagram.md` | triázs → „a felhasználó döntése"; a három címke |
| `quality-gates.md` · `lightweight-flow.md` · `conventions.md` · `centralized-ci.md` | a „Must Fix / Suggestion" előfordulások a három címkére |
| `ale-spec-directory-structure.md` | az `analyze/` alatti fájlok |

- **`L17-D39` — a doksi egyszerűen elmagyarázza, hogy egy iteráció négy dolgot keres egyszerre:**
  a `self-healing-loops.md` 4.4 elején, egy bekezdés + tábla (`elemzés` · `mit keres` · `mit
  olvas`), alatta egy mondat a `slices/` mappáról.

### 3.6 „Próza" és suta tükörfordítás (6. téma)

- **`L17-D35` — a „próza" / „prose" szó kivezetése a teljes termékből**, jelentés szerinti
  csere-szótárral:

  | jelentés (2.9) | helyette (HU) | helyette (EN) |
  |---|---|---|
  | 1. folyó szöveg vs. tábla | *a dokumentum szövegében*, *a leírásban* | *in the text of the document* |
  | 2. szabad szöveg vs. előírt szerkezet | *szabad szövegként* | *as free text* |
  | 3. kapu nélküli szabály | *leírt szabály, kapu nélkül* | *a written rule without a gate* |
  | 4. emberi olvasásra szánt magyarázat | *a magyarázó szöveg*, *a leírás* | *the explanatory text* |

  Ahol a szó sablon-mezőben vagy script-üzenetben áll, a hozzá tartozó parszolót is ellenőrizni
  kell. A `próz` / `prose` szótő a visszaesés elleni kapu jelöltje (`Q3`).
- **`L17-D48` — suta tükörfordítás a termékben nem maradhat.** Mérce: egy fejlesztő, aki a keretet
  nem ismeri, a szóból érti, mit jelent; a felhasználónak szóló kimenet mezőnevei elsődlegesek.
  Ismert jelöltek: „Validált alap" → „Elemzett állapot" (`L17-D44`); „túlélés-szabály" / „túlélt
  tétel" → „két javítás után is visszajövő hiba" (`L17-D47`); „triázs" → „a felhasználó döntése:
  mit javítsunk" (`L17-D23`); „diagnoszta-kör" → „elemzés" (`L17-D38`); „artefaktum-tulajdon",
  „horgony-feloldás", „címzett-ítélet", „artefaktum-hang", „marker-helyesség" (`L17-D34`).

**Dokumentáció:** a téma a doksi (és minden termék-szöveg) átnézése; mindkét nyelven.

### 3.7 A validálási és a review-riport (7. téma)

- **`L17-D49`** — nincs szabálykód (`RV1`, `2/a`, `2/b`, `VD3/VD3a`, `VD10`, `VD13`, `TR3`, `TR5`,
  `TB1`) a címekben, a lépésnevekben, a cellákban és az összegzésben; helyette érthető félmondat.
  A fejezet neve marad **„Kör N"**; a körön belüli javítás alfejezete **„Javítás"**.
- **`L17-D50` — körönként egy „Megállapítások" tábla minden találattal:** `Azonosító` ·
  `Súlyosság` · `Mi a baj` (érthető mondat, `fájl:sor`) · `Mi lett vele` (javítva ebben a körben ·
  nyitva · nem javítjuk, indokkal · hányadszor bukik egymás után). Ide kerülnek a review-tételek
  (rövid mondat + link a kör review-jára, `L17-D55`), a bukott tesztek és a bukott DoD-pontok
  (teljes leírással). A `### Bukott elemek` és a `### Kódreview` szakasz megszűnik.
- **`L17-D51`** — a lépés-táblában egy lépés = egy sor (a `round-log.py step` a befejezéskor ír,
  vagy felülírja a saját „indul" sorát); az `Idő` a kezdés, a sorrend a végrehajtás sorrendje.
- **`L17-D52` — a bukás-számláló külön gépi fájlba kerül** a `test-report/validate/` alá (név és
  formátum a végrehajtáskor); a `# Validation History` a riportból kikerül. Érintett:
  `failure-counter.py` (a `05` is használja), `round-log.py` (`HISTORY_HEADER`), a `07`, a
  sablon, `validate-gate-check.py`.
- **`L17-D53`** — a felmentés (`RUN-EXEMPT:`) a lépés-tábla „kihagyva" sorába kerül indokkal, és a
  kapu azt olvassa; `TELJES` / `KÖNNYŰ` helyett „teljes kör" / „gyors kör", a riport elején egy
  mondattal magyarázva; „megszakadt", nem „Interrupted".
- **`L17-D54`** — az `Eredmény` cellában előbb a következtetés emberi nyelven, utána, ha kell, a
  technikai részlet; egy exit-kód önmagában nem eredmény.
- **`L17-D46` — a kódreview (`reviewer`, `07`, `09b`) átveszi a három címkét**; a működés marad
  (`Must fix` = a kör bukik; a többit az orchestrátor saját hatáskörben javíthatja, kérdezés
  nélkül — a `Mi lett vele` oszlop mutatja). Az `MF-NN` / `S-NN` azonosítók sorsa a végrehajtáskor.
- **`L17-D55` — a review körönként a kör mappájába kerül: `test-report/validate/round-NN/code-review.md`.**
  A gyors kör review-ja az előző kör fájlját kapja bemenetnek, a saját mappájába ír; a
  `test-report/code-review.md` megszűnik. A teljes tétel-leírás csak itt áll.
- **`L17-D56`** — a kör review-riportjában nincs pipa és nincs állapot, csak a diagnózis (gyors
  körben: az előző kör nyitott tételei közül melyik zárult le).
- **`L17-D57`** — a review-riport eleje: *Review állapota:* folyamatban / befejezve (a
  megszakadás felismeréséhez) · *Kör:* N — teljes / gyors · *Mit nézett:* a teljes diff / az előző
  kör nyitott tételei; 2–3 mondatos összefoglaló kódok nélkül; szakaszcímek a három címke.
- **`L17-D58` — a PR-review saját mappába kerül: `test-report/pr-review/code-review.md`** (a mai
  `ci-code-review.md` helyett), a `L17-D56`/`D57` formájával; egy futás, nincs `round-NN`. **A
  merge előtti tesztek mappája marad `test-report/post-merge/`** (a mappa neve = a `Fázis`-érték, és
  a PR nélküli ágon is igaz).
- **`L17-D59` — a merge-kapu a „nincs nyitott Must fix" tényt nem a review-riportból veszi:** a `07`
  oldalán a validálási riport utolsó körének táblájából (`Mi lett vele`), a PR oldalán a
  `pr-review/code-review.md`-ből és a hozzá tartozó javítási nyomból (a PR-oldali állapot helye a
  végrehajtáskor, a `09b` alapján). Érintett: `09c-merge.md:7`, `:59`, `09b-review.md` (`:10`,
  `:33`, `:47`, `:72`, `:87`, `:116`), `07-validate.md` (`:127-128`, `:211`, `:217`, `:228`),
  `ci-run-review-merge.sh:568`, `validate-gate-check.py`, `review-fixer`.

**Dokumentáció (7. téma):**

| oldal (hu + en) | mi változik |
|---|---|
| `quality-gates.md` 16. (validációs riport) · 17. (reviewer) | az új riport-szerkezet, a három címke, a körönkénti review, a `Validation History` kivezetése |
| `self-healing-loops.md` 4.5 (validate hurok) | a körönkénti review, a bukás-számláló helye, a „teljes / gyors kör" |
| `cycle-artifacts.md` | `code-review.md` → `validate/round-NN/`; `ci-code-review.md` → `pr-review/code-review.md`; a `Validation History` és a bukás-számláló fájlja |
| `alespec-sdlc.md` · `skills-and-agents.md` · `process-diagram.md` · `lightweight-flow.md` | a review-fájlok útvonala és a címkék |
| `ale-spec-directory-structure.md` | a `test-report/` szerkezete |

### 3.8 `as-merge-deploy-test` (8. téma)

- **`L17-D60` — a PR nélküli ciklusvég neve `as-merge-deploy-test`**, és a mai
  `as-review-and-merge`-et (`09`) váltja ki. A lépései a maiak, egy újjal a merge előtti kör és a
  beolvasztás **között**: *deploy a teszt-környezetre + dev-teszt*. A PR-es ág nem változik.
- **`L17-D61` — a deploy és a dev-teszt a `main`-be olvasztás ELŐTT fut, az egyesített és
  verzió-léptetett ciklus-ágról**; csak zöld dev-teszt után jön a beolvasztás. Ugyanaz a logika,
  mint a PR-es ágon: van visszaút, bukásnál a `main` tiszta marad.
- **`L17-D62`** — a dev-teszt bizonyítéka a ciklus mappájába kerül (`L17-D71`).
- **`L17-D63` — a ciklus határát a PR megléte dönti el, és ezt a doksi kihangsúlyozza:** **PR
  nélkül** (izolált, lokális) a ciklus a dev-teszttel zárul — minden a fejlesztő kezében van, a
  dev-teszt ennek a ciklusnak az eredményét méri; **PR-rel** (központosított és izolált módban is) a
  PR beolvasztásával zárul, utána a projekt CI/CD-je jön (ott párhuzamos merge-ek vannak, a
  dev-teszt a `main` állapotát méri).
- **`L17-D64`** — a deploy lépés a `conventions.md` új deploy-szekciójából dolgozik; ha hiányzik,
  a lépés kimarad, és a ciklusvég a mai módon zárul (mint a Sonar-szekció hiányakor).
- **`L17-D65` — felülírja a `list16` három döntését, a PR nélküli ágra:** `L16-D2`, `L16-D3`,
  `L16-D32`. **Mi változott:** a `list16` indoka („a dev-teszt a `main` állapotát méri") PR nélkül
  nem áll — egy fejlesztő, nincs párhuzamos merge, és a deploy a merge előtt, a ciklus egyesített
  ágáról fut; plusz a POC-használat igénye. A PR-es ágra a három döntés érvényben marad.
- **`L17-D68`** — minden deploy előtt kifejezett megerősítés (mit, hova, milyen címkével); a
  beolvasztás megerősítésével egy kérdésbe vonható.
- **`L17-D69` — a deploy-szekció kötelező mezői:** cél-környezet (név, elérés) · build és deploy
  parancs (szó szerint) · a csomag / image címkéje = a léptetett `VERSION` · health-check a
  cél-hostra + rollout-időkorlát (amíg nem zöld, a dev-teszt nem indul) · **visszaállító parancs**
  (nélküle a deploy nem indul). A futó verzió kiolvasása nem kötelező.
- **`L17-D70` — a dev-teszt tesztjei a `plan.md` gépi táblájából jönnek, új `dev-test`
  `Fázis`-értékkel.** A `03b` írja (tipikusan `remote` sorok, az `EV2`–`EV5` szerint), az `05`
  ellenőrzi, a `run-tests.py --phase dev-test` szűr. Az érték **csak deploy-szekció mellett**
  érvényes, különben `exit 3`. A `Riport-fázisok` mező új értéke `dev-test`.
- **`L17-D71`** — a bizonyíték mappája `test-report/dev-test/`: `results.json`, a tesztriportok és a
  deploy naplója (mit, hova, melyik címkével, a health-check eredménye).
- **`L17-D72` — bukáskor:** 1. a bizonyíték marad; 2. a teszt-környezet a visszaállító paranccsal
  az előző verzióra áll; 3. a verzió-léptetés visszaáll; 4. értesítés; 5. a felhasználó dönti el,
  hova megy vissza (kódhiba → `07`, tervhiba → `03`, környezeti hiba → újrapróbálás); a skill
  megáll, a `main` érintetlen.
- **`L17-D73`** — csak a PR nélküli ágon; az izolált, PR-es ág (`09c`) nem kap deploy-lépést.

**Dokumentáció (8. téma):**

| oldal (hu + en) | mi változik |
|---|---|
| `alespec-sdlc.md` | hol ér véget a keret: a PR megléte szerinti két határ (`L17-D63`) |
| `full-flow.md` 4.2 (tesztelési pontok) + ábra | PR nélkül a dev-teszt a kereten **belül**, a merge előtt |
| `centralized-ci.md` | a PR-es határ változatlan, egy mondat a PR nélküli különbségről |
| `conventions.md` | az új deploy-szekció; a `Riport-fázisok` `dev-test` értéke |
| `cycle-artifacts.md` | `test-report/dev-test/`; a `10.2` gépi táblájának `dev-test` értéke (3. téma) |
| `README.md` · `README-HU.md` · `quick-start.md` · `installation.md` · `skills-and-agents.md` · `process-diagram.md` · `routes.md` | a skill átnevezése `as-merge-deploy-test`-re |
| `ale-spec-directory-structure.md` | a skill-fájl neve, a `test-report/dev-test/` |

---

## 4. Elvetett alternatívák — audit-nyom

| alternatíva | miért nem |
|---|---|
| Az analyze egyetlen listája a riportban, `analyze-task.md` nélkül (5.) | A Felhasználó a riport pipáját a döntésre, a task-listát a munkára szánja (`L17-D17`, `D27`). |
| Az állapot csak a task-listában, a riport pipa nélkül (5.) | A pipa a döntést mutatja, az is kell (`L17-D26`). |
| „Iteráció" a validálási riportban is (7.) | A `validate/round-NN/` mappanévvel nem egyezne; a „kör" a validálásban marad (`L17-D49`). |
| Minimális szószám a tételek szövegén (5.) | Durva mérés; a `fájl:sor`, a kód-tilalom és az utólagos azonosító tilalma elég (`L17-D43`). |
| A `post-merge/` átnevezése `pr-post-merge/`-ra (7.) | A merge előtti kör PR nélkül is fut; a mappanév = a `Fázis`-érték (`L17-D58`). |
| Külön `as-deploy-test` skill a merge után, verzió szerinti bizonyítékkal (8.) | PR nélkül a dev-teszt a ciklus része, a merge előtt, a ciklus mappájában (`L17-D60`–`D62`). |
| Deploy a merge után (8.) | Bukásnál a kód már a `main`-ben lenne, visszaút nélkül (`L17-D61`). |
| Deploy-lépés a PR-es izolált ágon (`09c`) (8.) | A Felhasználó döntése: a PR-es ág a központosított mintát követi (`L17-D73`). |
| Átmeneti, WARN-os elfogadás a régi riportra futó ciklusban (5.) | A Felhasználó döntése: nem foglalkozunk vele. |

## 5. A megírandó `10.2` szakasz (3. téma)

Kétnyelvű, azonos szerkezettel (`docs-tree-check.py`). Vázlat:

**Bevezető** — a két kérdés (`L17-D66`), és egy összefoglaló tábla a három tábláról: ki írja (`03a`
/ `03b`), melyik irányt méri, ki olvassa (melyik kapu, melyik script). Egy bekezdés: a normál irányt
a keret két helyen méri (a képességeknél a Fordított lefedettség táblából visszafelé, a teszteknél a
Spec-lefedettségből), együtt adják a `DoD-NN → [P-…] → task` láncot.

**10.2.1 Fordított lefedettség — a scope-kapu (SC1).** *Szerep:* van-e a tervben olyan, amit senki
nem kért — hatókör-túllépés és kéretlen aranyozás ellen. *Felépítés:* két oszlop, az első a `[P-…]`
(nem sorszám, nem cím), a második a `DoD-NN` / követelmény; a teszt- és a támogató szekciók is
sort kapnak (a `03b` hozzáadhat, meglévőt nem módosít). *Ha nincs forrás:* vissza a `02`-be /
hatókörön kívül / `plan-questions.md` — negyedik nincs. *Kapu:* `S3`, `C1`, és az új ellenőrzés
(`L17-D67`). *Példa-tábla* (6–8 sor, anonimizált).

**10.2.2 Spec-lefedettség (TP1).** *Szerep:* megterveztünk-e mindent — a spec minden tesztesete és
`DoD-NN`-je legalább egy plan-tesztesetre képződik, mert a `test-runner` csak a `plan.md`-t olvassa.
*Felépítés:* `Spec forrás` · `Plan teszteset(ek)` (kötelező `TS-NN`, mellette `TC-NN`) · `Szint`.
*Szabályok:* UI-viselkedés → browser E2E; nem tesztelhető sor indoklással marad; a spec
teszt-szerkezetét nem másoljuk át szabad szövegként. *Kapu:* `C3`, `TS7`. *Példa-tábla* (4–5 sor).

**10.2.3 Gépi futtatási tábla (TP4).** *Szerep:* a `run-tests.py` receptje; nélküle a `07` a
`test-runner` subagentre esik vissza. *Oszlopok* soronként a jelentéssel és a csapdával (`;`-nkénti
külön shell, a takarítás bukáskor is fut, gépi riporter). *Helyőrzők:* `{round}` vs. `{phase}`, a
dupla előtag `exit 3`. *`Környezet`:* `lokális`/`remote`, a cél-host a parancsban, probe az
előfeltételben, `localhost` tilos (`exit 4`). *`Fázis`:* tábla a **négy** értékről (`implement` ·
`validate` · `post-merge` · `dev-test` — ki futtatja, mikor jelöld); DoD-bizonyíték sosem csak
`implement`; legalább egy `validate`; `Post-merge tests: yes` → legalább egy `post-merge`; a
`dev-test` csak deploy-szekció mellett érvényes (PR nélküli ág), különben `exit 3`; a
`mindkettő`/üres régi jelölés (WARN futáskor, a `03b` kapuja új planbe nem engedi). *Kapuk:*
`TP4/b`, `PH1`, `EV2`–`EV5`, `RUN1`. *Példa-tábla* (unit / rest-e2e / ui / egy `dev-test` sor).
*Rokon tábla:* a `conventions.md` projekt-szintű táblája (`Fázis` = `—`), link a `living-docs.md`
11.3-ra.

**Ellenőrzés:** `docs-tree-check.py` zöld; minden állítást a 2.5 forrás-sorai igazolnak; a két fájlban
nincs `list<NN>` / `L<NN>-D<nn>` / `7/<betű>` / „próza".

## 6. Végrehajtási csomagok és sorrend

> Minden csomag: mindkét nyelvi fa → kapuk (`lang-parity-check.py` default + `--strict`,
> `docs-tree-check.py`, ágens-változásnál `sync-gemini-agents.py`, quick-flow-változásnál a
> telepített méret ≤ 445 sor) → pipák a `-tasks.md`-ben → napló-sor a 10.-ben → **STOP**.
> Commit csak kérésre. A végrehajtás csak a Felhasználó jelére indul (`L17-D13`).

### 6.0 A sorrend elve

1. **Előbb a munkarend** (`P1`): a meta-prompt szabálya a többi csomag végrehajtását is keretezi.
2. **Előbb az új szerkezet, aztán a szöveg-söprés.** Az 5., 7., 8. téma új szöveget ír (`P2`–`P5`);
   a list-hivatkozások és a „próza" / tükörfordítás söprése (`P7`, `P8`) ezek **után** jön, így az
   új szöveget is lefedi, és egy bekezdést nem kell kétszer átírni.
3. **A doksi a promptok után** (`P6`), mert a promptok véglegesítik a neveket és az útvonalakat
   (`iter-NN`, `round-NN/code-review.md`, `pr-review/`, `dev-test`, `as-merge-deploy-test`).
4. **A visszaesés elleni kapu a végén** (`P9`), a már tiszta termékre.

### 6.1 A csomagok

| # | csomag | döntések | fő fájlok |
|---|---|---|---|
| **P0** | **A nyitott kérdések lezárása** (`Q1`–`Q4`, `Q17`) és a lista végső átnézése | 7. | `improve-list17.md`, `-tasks.md` |
| **P1** | **Munkarend** — a szabály a meta-promptba | `L17-D13`–`D15`, 9. | `meta-improve-prompts.md` |
| **P2** | **Az analyze-riport és a `Must fix`** — `MK1`–`MK6` és a három szint az ágensekben; a riport-sablon; `iter-NN/analyze-task.md`; a kapu (RC, visszasorolás, szöveg-padló, ellenőrző tábla, egyesített lefedettség, `L17-D67` scope-kapu); a fejléc és az olvasói; quick-flow címkék | 3.3 (`D67`), 3.5 | `agents-*/analyzer*.md` + gemini JSON, `skills-*/05-analyze.md`, `lang/*/05-analyze.md`, `shared-*/fix-mode-*`, `analyze-gate-check.py`, `cycle-status.py`, `06`, `manual-test-plan`, `quick-flow`, `03a` |
| **P3** | **A validálási és a review-riport** — `round-log.py`, `failure-counter.py`, a sablon, a körönkénti review, a `pr-review/`, a merge-kapu, a reviewer címkéi | 3.7 | `skills-*/07-validate.md`, `09b`, `09c`, `lang/*/07-validate.md`, `agents-*/reviewer.md`, `review-fixer`, `round-log.py`, `failure-counter.py`, `validate-gate-check.py`, `ci-run-review-merge.sh` |
| **P4** | **`as-merge-deploy-test`** — a `09` átnevezése és az új lépés; a deploy-szekció a `conventions.md` sablonban és a `00` kérdéseiben; a `dev-test` fázis (`run-tests.py`, `PH1`, `Riport-fázisok`, riport-kapu); a `03b` szabálya; telepítő | 3.8 | `skills-*/09-review-and-merge.md` → új név, `lang/*/00-init-project.md`, `skills-*/00`, `03b`, `run-tests.py`, `analyze-gate-check.py`, `report-gate-check.py`, `install-helper.py`, `install.sh`/`.ps1`, `lang/*/descriptions.json` |
| **P5** | **A `plan.md` táblái a doksiban** — `10.2` + kereszt-linkek | 3.3 | `docs/*/cycle-artifacts.md`, `full-flow.md`, `self-healing-loops.md`, `living-docs.md`, indexek |
| **P6** | **Doksi az 5., 7., 8. témához** — a 3.5, 3.7, 3.8 dokumentációs táblái | 3.5, 3.7, 3.8 | a táblák oldalai, `ale-spec-directory-structure.md` |
| **P7** | **List-hivatkozások felszámolása** — 2.1, 2.2, a `Q1`/`Q2` szerint a 2.3 | 3.1 | a teljes termék |
| **P8** | **„Próza" és tükörfordítás** — csere-szótár, jelöltek, a felhasználónak szóló mezőnevek | 3.6 | a teljes termék |
| **P9** | **Lezárás** — a visszaesés elleni kapu (`Q3`), teljes kapu-futás, próbaprojekt (egy analyze- és egy validate-riport generálása, egy `--phase dev-test` futás), a fejléc → VÉGREHAJTVA | `Q3` | `prompts/scripts/` (új kapu, ha `Q3` igen), `improve-list17.md` |

## 7. Nyitott kérdések

- **Q1 — a csupasz azonosítók (2.3) besorolása.** Melyik `D<n>` / `Q<n>` / `G<n>` / `P<n>` /
  `CE<n>` lista-belső, és melyik a termék saját kódja?
- **Q2 — a csak listában definiált szabálykészletek (`CE0`–`CE15`).** A definíciót áthozzuk a
  termékbe (`centralized-ci.md` vagy a script fejléce), vagy megszüntetjük a kódokat?
- **Q3 — a visszaesés elleni védelem.** Legyen-e repó-karbantartó kapu (mint a
  `docs-tree-check.py`), amely elbuktatja a terméket, ha abban `list<NN>`, `improve-list`,
  `L<NN>-D<nn>`, `7/<betű>` vagy a `próz` / `prose` szótő szerepel? És szabályként a meta-promptba?
- **Q4 — a Fordított lefedettség opcionális harmadik oszlopa.** Az éles `cycle-40` plan egy
  `Indoklás és összefüggés` oszlopot is visel, a `03a` sablonja kétoszlopos. A `10.2.1` mutassa-e
  opcionálisként (ha a kapu elfogadja — az `S3` parszolóján ellenőrizendő)?
- **Q17 — a quick-flow és a 8. téma (a másik út kérdése).** Kapjon-e a quick-flow is deploy +
  dev-teszt lépést, ha a `conventions.md`-ben van deploy-szekció? A quick-flow méretkorlátja
  (≤ 445 sor) csak valami kiváltásával enged új szabályt.

**Eldöntve a beszélgetés során:** `Q5` → `L17-D27` · `Q6` → `L17-D41`, `D42` · `Q7` → `L17-D16`,
`D28` · `Q8`, `Q10` → `L17-D43` · `Q9` → `L17-D25` · `Q11` → `L17-D58`, `D59` · `Q12`–`Q16` →
`L17-D68`–`D73`.

## 8. Az `analyze-report.md` új szerkezete (5. téma) — vázlat

```md
# Cycle NN: <cím> — Analyze report

**Státusz:** IN_PROGRESS | PASS | FAIL
**Futás:** YYYY-MM-DD HH:MM
**Aktuális lépés:** <Iteráció N · elemzés | a felhasználó döntésére vár | javítás | lezárva>
**Iterációk:** <n> / <max X>
**Elemzett állapot:** main @ `<SHA>` · ciklus ág `<branch>` @ `<SHA>` · a friss main behozása: <igen | nem kellett>

## Összefoglaló
_Egy-két mondat: hány iteráció volt, iterációnként mennyi megállapítás, hogyan zárult._

_Minden iteráció négy elemzést futtat egyszerre — duplikáció és alulspecifikáció · ambiguitás és
lefedettség · konvenció-ütközés · végrehajthatóság —, plusz a mechanikus kaput._

## Hurok-napló

### Iteráció 1 — első diagnózis

#### Checks run

| Check | Ran | Findings |
|---|---|---|
| duplikáció | ✓ | 1 Suggested |
| ambiguitás | ✓ | 1 Suggested |
| alulspecifikáció | ✓ | 0 — minden komponens és feltétel meghatározott |
| konvenció-ütközés | ✓ | 1 Nice to have |
| lefedettség | ✓ | 0 — minden `DoD-NN` eljut taskig |
| végrehajthatóság | ✓ | 1 Must fix — részletek lent |
| mechanikus kapu | ✓ | 1 Must fix |

##### Executability checks

| Check | Result |
|---|---|
| A taskok által futtatott scriptek és fájlok | Hiba — lásd `AX-01`. |
| A terv szövegében ígért tesztek | Mindegyik szerepel a teszt-táblákban, és van task, amely megírja. |
| Kinek a fájljait írja elő a terv | Csak a ciklus saját fájljait. |
| Státusz-frissítő task | Nincs, és ebben a ciklusban nem is kell. |
| A taskok jelölése | Minden task jelöli, hogy tesztet ír, kódot ír, ellenőriz vagy környezetet módosít. |
| A megosztott környezetet módosító lépések | A T051 telepítés előtt jóváhagyást kér, változatlan image-címkével dolgozik, és van visszaállító lépése (T057). |
| A fájl- és sorhivatkozások | Mind létező helyre mutat, és ott a hivatkozott kód áll. |
| Az ágensnek szóló szöveg a dokumentumokban | Nem maradt. |

#### Megállapítások és a felhasználó döntése

| Azonosító | Kategória | Súlyosság | Mi a baj (röviden) | Célfázis | A felhasználó kérte a javítást |
|---|---|---|---|---|---|
| `G-01` | mechanikus kapu | Must fix | A Fordított lefedettség egy sora nem nevezi meg a plan-szekciót. | 03-plan | kötelező |
| `AX-01` | végrehajthatóság | Must fix — végrehajthatatlan task (`MK3`) | A T012 egy nem létező scriptet hív. | 04-tasks | kötelező |
| `AF-01` | duplikáció | Suggested | A Spec-lefedettség tábla kétszer szerepel, eltérő sorokkal. | 03-plan | [x] |
| `AC-02` | ambiguitás | Suggested | … | 02-spec | [ ] |
| `AN-03` | konvenció-ütközés | Nice to have | … | 03-plan | [ ] |

**Az iteráció task-listája:** `analyze/iter-01/analyze-task.md` (a `kötelező` és az `[x]` sorok).

#### Részletek
- **AX-01** · végrehajthatóság · Must fix — végrehajthatatlan task (`MK3`) · `tasks.md:NN`
      **Bizonyíték:** a `tasks.md:NN` a `scripts/seed.sh`-t hívja; a fájl nem létezik, és egyetlen task sem hozza létre.
      **Miért blokkol:** a `06` ágens a T012-nél megáll, mert a parancs `No such file` hibával bukik.
      **Hogyan lenne helyes:** egy korábbi task létrehozza a `scripts/seed.sh`-t, vagy a T012 a létező `scripts/seed-db.sh`-t hívja.
      **Célfázis:** 04-tasks
- **AF-01** · duplikáció · Suggested · `plan.md:NN`, `plan.md:MM`
      **Az ellentmondás:** …
      **Miért blokkolhat:** …
      **Hogyan lenne helyes:** …
      **Célfázis:** 03-plan

#### Javítás
- **Célfázis:** … · **Javító ágens:** … · **Újragenerált fázisok:** … · **Mi keletkezett:** …
- **Eredmény:** FAIL → Iteráció 2

### Iteráció 2 — újraelemzés az Iteráció 1 javításai után
_(ugyanez a szerkezet; egy nem javult tétel ugyanazzal az azonosítóval, „visszatérő, Iteráció
1-ből" jelöléssel; két javítás után is visszajövő tételnél: „döntésed kell"; az Iteráció 1-ben
nem kért tételt nem kérdezi újra)_

### Iteráció 3 — újraelemzés
_Nincs megállapítás._ **Eredmény:** PASS

## A jóváhagyott terv lefedettsége
_(a záró iteráció kapu-kimenetéből, egyszer)_

| Követelmény | Plan-szekciók | Taskok | Le van fedve | Megjegyzés |
|---|---|---|---|---|
| `DoD-01` — <a követelmény röviden> | `[P-…]` | T001, T003 | ✓ | |

**Támogató plan-szekciók (nem egy DoD-hoz tartoznak)**

| Plan-szekció | Taskok | Megjegyzés |
|---|---|---|
| `[P-MOCK-…]` | T002, T007 | a tesztek mock-környezete |
| `[P-TEST-DIM]` | — | nem igényel taskot: a tesztek darabszámát indokolja |

**`DoD-NN`-en túli követelmények:** <nincs hiány / felsorolás>

## Jelmagyarázat
_Azonosítók: `G` = mechanikus kapu · `AF` = duplikáció / alulspecifikáció · `AC` = ambiguitás /
lefedettség · `AN` = konvenció-ütközés · `AX` = végrehajthatóság._
_Must fix kritériumok: `MK1` lefedettségi rés · `MK2` ellentmondó konkrétum · `MK3`
végrehajthatatlan task · `MK4` bizonyíthatatlan kész · `MK5` kötelező szabály megsértése · `MK6`
veszélyes művelet védelem nélkül._
```

## 9. A `meta-improve-prompts.md`-be beírandó szabály (4. téma)

**Hely:** a `## Feladatod` szekció eleje, a „Bármit is módosítasz, … mindig ellenőrizz" lista elé.

> **🔴 Egy kör két szakasza: specifikáció, aztán végrehajtás — és a váltás a Felhasználóé.**
> Az improve-kör a `prompts/improve-listNN.md` megírásával indul, a kör saját branch-én. Amíg a
> lista **nincs kész**, és a Felhasználó nem mondta ki kifejezetten, hogy a végrehajtás
> következik, **csak a lista fájlját (és a `-tasks.md` párját) írod** — promptot, scriptet,
> dokumentációt, telepítőt és ezt a meta-promptot nem, akkor sem, ha a javítás egysoros. Olvasni,
> mérni (`grep`, scriptek, próba-projekt a scratchpadben) szabad: a mérés a lista része. Ha egy
> kérés végrehajtásnak is olvasható („írjuk át", „kerüljön be"), a változást **a listába írod** —
> mit, hol, hogyan, milyen ellenőrzéssel —, és ha bizonytalan vagy, megkérdezed.
> **Miért:** a `list17`-ben az ágens specifikálás közben átírt egy CI-scriptet és négy
> doksi-fájlt; a lista így már nem terv volt, hanem egy elkészült változás utólagos leírása, és a
> Felhasználó nem dönthetett előtte.

A meta-prompt nem termék, ott a lista-hivatkozás megengedett. A quick-flow-ra és a fázis-skillekre
nem kell átvinni: a keret fejlesztési folyamatáról szól, nem a telepített flow-ról.

## 10. Napló

- **2026-09-30 — 1. téma, első tétel:** `docs/{hu,en}/installation.md:7` — a frissítési
  figyelmeztetés címe a `list16` / `L16-D14` hivatkozás helyett a változás tartalmát mondja.
- **2026-09-30 — 2. téma KÉSZ.**
  - `prompts/ci/ci-run-review-merge.sh`: `--local` kapcsoló (fejléc, `usage`), `ce1_local_guard`
    (tiszta munkafa + nincs push-olatlan commit), a `CE-PRE`-ben a `gh auth token` és a `claude auth
    status` ág; CI-módban a kulcs-hiány üzenete a `--local`-ra utal.
  - `docs/{hu,en}/centralized-ci.md`: a 3.1 használati blokk, új *Lokális mód* bekezdés + tábla az
    5. szakaszban, a 12. példa átírva.
  - `ale-spec-directory-structure.md`: a `ci-run-review-merge.sh` sora.
  - **Mérve** eldobható próbaprojekten (központosított telepítés, `claude-code`, bare `origin`): env
    var nélkül `--local --dry-run` → `exit 0` (a `gh auth token` ágat helyettesítő `gh`-val);
    kijelentkezett `claude` → `exit 2`; commitolatlan módosítás → `exit 2`; push-olatlan commit →
    `exit 2`; `--local` nélkül a régi viselkedés. A teljes (nem dry-run) kör lokálisan **nem**
    futott — éles PR kell hozzá. `docs-tree-check.py`: zöld.
- **2026-09-30 — a lista rendbetétele:** a döntések témánként (3.1–3.8), témánkénti dokumentációs
  táblák, elvetett alternatívák (4.), végrehajtási csomagok (6.), a nyitott kérdések frissítve
  (7.), a riport-vázlat az `L17-D44`/`D38`/`D23` szerint (8.); a `-tasks.md` megírva.
