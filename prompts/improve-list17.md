# A termék szövege és riportjai — belső hivatkozások, a plan táblái, az analyze- és a validálási riport, a PR nélküli ciklusvég a dev-tesztig, a PR körének önjavító hurka

> **Állapot: VÉGREHAJTVA és élőben ellenőrizve (2026-10-04).** Egyetlen, nem elért ág: a három javítási kísérlet kimerülése valódi ágenssel (a hamis ágenses mérés fedi).
> (`L17-D13`), és jóváhagyta az ágens önálló döntéseit (`L17-D114`–`D121`, `D126`–`D136`, `D138`,
> `D142`–`D143`, `D145`–`D150`, köztük a `D132`-t). A tételes munkalista: `prompts/improve-list17-tasks.md`.
>
> | téma | állapot | döntések | nyitott |
> |---|---|---|---|
> | 1. list-hivatkozások felszámolása | terv | `L17-D1`, `D2`, `D114`–`D116` | — |
> | 2. a CI-belépő lokális módja | **KÉSZ** (2026-09-30) | `L17-D3`–`D7` | — |
> | 3. a `plan.md` három táblája a doksiban | terv | `L17-D8`–`D12`, `D66`, `D67`, `D117` | — |
> | 4. a kör munkarendje (meta-prompt) | terv | `L17-D13`–`D15` | — |
> | 5. az analyze-riport | terv | `L17-D16`–`D34`, `D36`–`D47` | — |
> | 6. „próza" és suta tükörfordítás | terv | `L17-D35`, `D48` | — |
> | 7. a validálási és a review-riport | terv | `L17-D49`–`D59` | — |
> | 8. `as-merge-deploy-test` | terv | `L17-D60`–`D65`, `D68`–`D73`, `D118`, `D120` | — |
> | 9. a PR körének önjavító hurka (az `as-validate` a CI-ben), `as-validate-quick-flow`, közös validálási blokkok, `test-reviewer`, a jóváhagyás ajánlása | terv | `L17-D74`–`D113`, `D119`, `D121`, `D122` | — |
> | 10. a jegyzet pontjai: a `main` előresietése, „csak `Must fix` → nincs kérdés", a tesztek helye | terv | `L17-D123`–`D125` | — |
> | 11. az `as-synchronize-cycle` és az `as-report-bug` felülvizsgálata | terv | `L17-D126`–`D130` | — |
> | az önhordósági átnézés javításai (a 3., 9. téma pontosításai) | terv | `L17-D131`–`D136` | — |
> | 12. a kód-terv (`03a`) és a teszt-terv (`03b`) határa | terv | `L17-D137`–`D139` | — |
> | 13. a tervezési fázisok írási határa: a ciklus mappáján kívül semmi | terv | `L17-D140`–`D144` | — |
> | a második teljes átnézés javításai (9., 13. téma) | terv | `L17-D145`–`D150` | — |
>
> **2026-10-01 — a Felhasználó felhatalmazása:** a 9. téma után az ágens önállóan zárta le a
> maradék kérdéseket (`Q1`–`Q4`, `Q17`) és javította a lista belső ellentmondásait. Ezek a
> döntések (`L17-D114`–`D121`, `D126`–`D130`, `D131`–`D136`, `D138`, `D142`–`D143`, `D145`–`D150`) **az ágens javaslatai**, mérésen alapulnak, és a végső átnézésnél
> (`P0`) felülbírálhatók.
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
- **3.** a lezárt döntések **témánként** (3.1–3.16), mindegyik végén a téma **dokumentációs**
  érintettségével. **Ezeket ne döntsd el újra másképp** — ha mégis kell, írd oda, mi változott.
- **4.** az elvetett alternatívák (audit-nyom — ne javasold újra indok nélkül).
- **5.** a 3. témában megírandó doksi-szakasz vázlata; **8.** az új analyze-riport vázlata;
  **9.** a meta-promptba beírandó szabály.
- **6.** a végrehajtási csomagok és a **végrehajtási sorrend** (6.0 — a `-tasks.md` fizikai sorrendje ettől eltér, a 6.0 az irányadó); a tételes pipálólista a `-tasks.md`.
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

**9. téma — a PR körének önjavító hurka.** A `ci-run-review-merge.sh` ma az első bukott review-nál
vagy tesztnél megáll, piros pipát tesz ki és értesít; a javítást ember indítja. A `Failure
handling: auto-fix-loop` érték létezik, de a mechanizmusa nincs megépítve (választásakor a `00`
megáll, a script `exit 2`-vel kilép). Cél: a review és a merge előtti tesztek hibáit a CI-ben egy
önjavító hurok javítsa, a review-nak és a merge előtti teszteknek saját, körönkénti almappája
legyen a `test-report/` alatt (ebből dolgozik a hurok), és ember csak akkor kelljen, ha a hiba
három kör alatt sem javul, vagy eleve nem javítható. Ha a review, utána a tesztek is zöldek (akár
javítás után), a kör zárja a ciklust: zöld pipa és beolvasztás.
A téma a beszélgetés során kibővült: a PR körében **ugyanaz az `as-validate` (`07`) fut, mint a
fejlesztő gépén**, csak más mappába (`test-report/pr-validate/`); a quick-flow ciklusokra egy
egyszerűsített testvér, az `as-validate-quick-flow` fut, ugyanígy mindkét helyen; a két skill közös
részei közös blokkokba kerülnek; a `09b` megszűnik; a hurok tesztet is írhat, a szerződést (spec,
plan, tasks) viszont nem, és ezt script őrzi; a teszteket egy új ágens, a `test-reviewer` nézi át
a validálás végén, a fejlesztő gépén és a CI-ben is; a doksi azt ajánlja, hogy a PR-t egy
**Tesztelő** és egy **Fejlesztő** hagyja jóvá (a keret ezt nem kényszeríti ki); ha javítás történt, erről a PR-en komment és értesítés szól.

**10. téma — a Felhasználó saját jegyzetfájljának (`jegyzet.md`, nem termék) maradék pontjai.** (a) Egy futó ciklus
fázisai nem szólnak, ha a fő branch közben előrement — a szinkronizálás így a PR-körig vagy a
merge-ig marad el. (b) Az analyze-ban és a validálásban kimondva legyen: ha csak `Must fix` van,
nincs kérdés. (c) Hol íródnak az új tesztek — az implementálásban vagy a validálásban?

**11. téma — az `as-synchronize-cycle` és az `as-report-bug` felülvizsgálata** (a Felhasználó
kérése): a `list16`-ban készült két segédparancs statikus átnézése a mai termékhez és a `list17`
változásaihoz.

**12. téma — a kód-terv és a teszt-terv átfedése.** A Felhasználó egy éles ciklusban azt
tapasztalta, hogy a `03a` (kód-terv) tesztekről faggatta. A teszteket tisztán a `03b`-ben kellene
megbeszélni; a `03a` semmit ne kérdezzen és ne írjon teszt ügyben.

**13. téma — a tervezési fázisok írási határa.** Plan-írás közben, amikor a Felhasználó hozzátette,
hogy „egy template-et is írjunk át", az ágens azonnal módosította a fájlt, ahelyett, hogy a tervbe
írta volna. A Felhasználó szabálya: **a spec, a plan és a tasks fázis a ciklus mappáján kívül
SEMMIT nem írhat.** (A hibázó ágens — egy másik AI-ágens, az Antigravity — saját diagnózisa három hiányt nevezett meg: nincs
kimondott fájl-határ, nincs szabály arra, hogy a tervezés alatt a fejlesztői nyelvű kérés tervbe
kerül, és nincs gépi ellenőrzés.)

## 0.2 A lista fogalmai

- **iteráció** — az analyze hurok egysége: egy diagnózis + a felhasználó döntése + a javítás.
- **elemzés** — egy ágens-futás egy hatókörrel; egy iteráció diagnózisa négy, egyszerre futó
  elemzés (duplikáció és alulspecifikáció · ambiguitás és lefedettség · konvenció-ütközés ·
  végrehajthatóság), plusz a mechanikus kapu.
- **kör** — a validálás egysége (`07`: egy validálási futás) — helyben `validate/round-NN/`, a PR
  körében `pr-validate/round-NN/` (9. téma). Az analyze-ban nem használatos.
- **javítási kísérlet** — egy javító-menet egy bukott kör után; a hurok leállási számlálója ezt
  számolja, nem a köröket (`L17-D93`).
- **gyors kör** — a javítás utáni kör: a gyors tesztek, a bukott elem, és a javítás diffjének
  review-ja az előző kör nyitott tételeivel; **teljes (megerősítő) kör** — teljes review, minden
  teszt, DoD-kapu; PASS csak teljes körből adható (`L17-D93`).
- **a PR köre** — a `ci-run-review-merge.sh` egy futása (review → a `main` behozása → merge előtti
  tesztek → pipa → beolvasztás); a 9. téma után: a `main` behozása és a verzió-léptetés → az
  `as-validate` a `pr-validate/` mappába → pipa és beolvasztás, vagy a bukás-ág (`L17-D91`).
- **Tesztelő** és **Fejlesztő** — a doksi által ajánlott két jóváhagyó szerep a PR-en (`L17-D87`, `D103`). A „test manager"
  szó a termékben egy teszteredmény-kezelő **eszközt** jelentett (`L16-D17`), ezért a szerep neve
  nem ez.
- **a ciklus gazdája** — aki a ciklust futtatta, a PR szerzője (a PR-t a `09a` nyitja a gépén).
  Nem jóváhagyó, csak értesített (`L17-D89`).
- **merge előtti kör** — ma a `post-merge` fázis (a friss `main`-nel egyesített ciklus-ágon, a
  beolvasztás előtt). A 9. téma után a PR-es ágon a `pr-validate/` kör veszi át (`L17-D91`), a PR
  nélküli ágon nincs (`L17-D109`), a `post-merge` érték kivezetődik (`L17-D110`).
- **PR nélküli ág** — a `conventions.md` `PR submission: no` ciklusvége (ma `09`
  `as-review-and-merge`, a 8. téma után `as-merge-deploy-test`); **PR-es ág** — ma `09a` → `09b` →
  `09c`, a 9. téma után `09a` → `09b` (a `09b` a mai `09c` átszámozva — `L17-D97`, `D100`, `D133`), izolált és központosított módban.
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

### 2.15 A PR köre bukáskor (9. téma)

- **A mező megvan, a mechanizmus nincs.** `lang/{hu,en}/00-init-project.md:122` — `Failure
  handling: notify | auto-fix-loop`; `:138` — az `auto-fix-loop` leírása („a `07` hurkának
  változatlan leállási korlátaival": per-item 3 egymást követő / 5 összes bukás, 5 egymást követő
  bukott futás). A `L15-D12` óta a választása hangos hiba: a `00` megáll, a
  `ci-run-review-merge.sh:415-417` `exit 2`-vel kilép, a `docs/*/centralized-ci.md:615` szerint
  „jön". Ugyanezt a hurkot ígéri a `09b-review.md:96` és a `09c-merge.md:146`.
- **A script ma nem javít.** Fejléce kimondja (`ci-run-review-merge.sh:37`, `CE10`). Minden bukás a
  közös bukás-ágba fut (`ce_fail`, `:256`): a verzió-léptetés visszaáll, a bizonyíték commit + push,
  piros pipa, értesítés, `exit 1|2`.
- **Review (`CE3`):** a `ci-run-skill.sh as-review` fut; a bukott review `exit 1` (`:591`). Az
  írás-hatókör kapu (`CE3-SCOPE`, `:557-586`) csak három fájlt enged írni: `test-report/ci-code-review.md`,
  `cycle-status.md`, `review-questions.md` — javító ágens a mai körben írni sem tudna.
- **Merge előtti tesztek (`CE5`, `:669`):** egyetlen mappa, `test-report/post-merge/`; az első bukott
  menet (gyors · Sonar · nehéz · riport-kapu) azonnal a bukás-ágba visz. Az első menet `--append`
  nélkül fut, tehát egy újabb futás felülírja az előző `results.json`-t — körönkénti előzmény nincs.
- **Újrafutás (`CE9`, `:519`):** ha a head a CI saját bizonyíték-commitja, és már bukott, a script
  `exit 1`-gyel kilép („új push kell"). Ez a pipeline-szintű végtelen hurkot töri meg — egy
  körönként push-oló javító hurkot is megállítana.
- **Ágens-belépő:** a `ci-run-skill.sh` négy skillt ismer (`:101`: `as-create-pr` · `as-review` ·
  `as-merge` · `as-review-and-merge`); javító skill nincs. A javító ágensek (`review-fixer`,
  `implement-fixer` = a `06` fix-módja) ma csak a `07` hurkából hívódnak.
- **Az ember által indított javítás ma:** a tételek a `tasks.md` `## <sec:review_fixes>`
  (`09b-review.md:95`) ill. `## <sec:post_merge_fixes>` (`09c-merge.md:145`) szekciójába kerülnek,
  utána `/as-implement` fix-mód → `/as-validate` → vissza a PR körébe.
- **A lépés-sorrend két helyen él** (`CE11`, `ci-run-review-merge.sh:41`): a script és a `09c`
  skill leírása — ha az egyik változik, a másik is.
- **Ütközés egy korábbi döntéssel:** a `L17-D58` a PR-review-t egy futásnak vette, `round-NN`
  nélkül (`test-report/pr-review/code-review.md`).
- **A tesztek ma kétféle ellenőrzést kapnak:** a `reviewer` szempontlistájában két pont
  (`shared-hu/review-checklist.md:13-14`: lefedik-e az új logikát, és nincs-e üres teszt-törzs), és
  a `test-substance-check.py` (üres törzs, a `[CHECK]` szelektor létezése). Olyan ágens, amely a
  teszteket a `test-conventions.md`-hez, a spec-hez és a planhez méri, nincs; tizenegy ágens van
  (`prompts/agents-hu/`).
- **A tesztek védelme a `07` hurkában:** a `contract-guard.py` (`:9-20`) a tesztfájlok, a
  `spec.md`, a review-riport és a Sonar-/lint-konfig változását figyeli; `REVIEW` ítéletnél
  (tesztfájl változott, csalás-minta nélkül) az orchestrátor-ágens dönt — a CI-ben ilyen ágens ma
  nincs.
- **„Lefutott-e minden előírt teszt":** a `RUN1` (`validate-gate-check.py:642`) csak a `validate`
  fázisra méri, hogy a plan minden kategóriája lefutott-e. A merge előtti körre ilyen join nincs:
  ma azért nem hiányzik, mert a `CE5` minden kategóriát lefuttat, vagy megáll — egy javító
  hurokban, ahol egy kör csak egy részt futtatna újra, már hiányozna.
- **Jóváhagyás ma:** a beolvaszthatóságot a szolgáltató policy-je mondja ki (`centralized-ci.md:72-75`),
  a `CE8` csak megkérdezi (`BLOCKED` → „jóváhagyásra vár", `exit 0`). A PR szerzője a GitHubon nem
  hagyhatja jóvá a saját PR-jét. A „Dismiss stale pull request approvals" alapból ki van kapcsolva:
  így egy korábbi jóváhagyás a CI commitja után is érvényes marad.
- **Értesítés ma:** csak bukáskor megy (`ce_fail` → `notify.py`); zöld futásról, és arról, hogy
  mi történt a körben, sem értesítés, sem PR-komment nem szól.
- **Jira:** a termékben csak a branch-név előtagjaként (`skills-hu/00-init-project.md:57`) és az
  `as-report-bug` bemeneteként szerepel; integráció nincs.

### 2.16 A `main` előresietése és a két segédparancs (10–11. téma)

- **A `main` előresietését ma csak három hely nézi:** a branch-nyitó preflight (`00`/`01`), az
  `as-synchronize-cycle`, és a ciklusvég (a `main` behozása). A közös `context-check` blokk
  (`shared-hu/context-check.md`) csak a felfüggesztést (`suspended.md`, `:29`) ellenőrzi.
- **Az `as-synchronize-cycle`** (`skills-hu/synchronize-cycle.md`, 80 sor): két ág — **A** a
  `suspended.md`-re, **B** a be nem dolgozott `bugfix-XX/`-re; „egyik sem → nincs teendő". A
  „csak előrébb jár a `main`" esetre nincs ága. Az A/5 lépés *„mindig az `05-analyze`, függetlenül
  attól, hol tart a ciklus"* — egy tervezés közben felfüggesztett ciklusnál ez a még meg sem írt
  `tasks.md`-re futna, quick-flow ciklusnál pedig `05` nincs is. Az A/5 a `Validált alap` mezőre
  hivatkozik (`L17-D44` átnevezi). Az A/1 bedrótozott ágnevet használ (`feature/cycle-NN-…`), a
  `conventions.md` `<field:f_branch_naming>` helyett.
- **Az `as-report-bug`** (`skills-hu/report-bug.md`, 138 sor): az Ág 2 4. lépése a
  `<field:f_branch_naming>`-ra hivatkozik, az 5. lépés mégis `git switch -c feature/<név>`-et ír. Az
  irányító tábla a `05`–`09` fázisokra hivatkozik (a 9. téma után `09a`/`09c`,
  `as-merge-deploy-test`).
- **A hibajegy-bemenet a quick-flow-ban nem létezik:** a `shared/bugfix-input.md`-t csak a `02` és
  a `03a` emeli be; a `quick-flow.md` egyszer sem említi a `bugfix-XX/`-et. Egy futó quick-flow
  ciklusba tett hibajegyet (Ág 1) senki nem olvas, és a státusza örökké `Rögzítve` marad. (Az Ág 2
  quick-flow ciklusa a nyitó parancsban kapja meg: `lang/hu/report-bug.md`, `/as-quick-flow input:
  @…/bugfix-01/bug-report.md`.)
- **Az újranyitásnak nincs útja:** a tervezési fázisok újrafuttatáskor megállnak, ha a saját
  dokumentumuk már kész (`02-write-spec.md:363`: *„A státusz már `Tervezésre kész` … állj meg"*;
  `04-write-tasks.md:314` ugyanígy). A szinkronizálás B ága (*„a `02`-től kell újrajárni … a fázis
  kiegészíti"*) és a `L17-D107` (a fogadó fázis nyitja újra a sajátját) erre a falra fut.
- **Ami rendben van:** a felfüggesztett ciklusba való visszatérést a ciklusvég kimondja
  (`09-review-and-merge.md:284`, `09c-merge.md:176`, a `<field:f_suspended_cycle>` mezőből); a
  `context-check` STOP-ja a `suspended.md`-re működik; a két skill paritása rendben (80 + 80, 138 +
  138 sor).

### 2.17 A tesztek a `03a`-ban (12. téma)

A `03a` (`skills-hu/03a-write-code-plan.md`, 593 sor) papíron nem ír teszt-szekciót (`:44`,
`:67-69`, `:412`), a gyakorlatban hét ponton mégis teszt-ügyben dolgozik:

1. **Kötelező első kérdés: E2E teszt-stratégia** (`:46`, `:147-151`): a `plan-questions.md` `K01`-e
   mindig ez — a meglévő teszt-infrastruktúra átvizsgálásával, a `test-conventions.md`
   receptjeivel, a teszt-infra konténerizálásának kérdésével és három mock-szint ajánlásával. A
   `03b` erre épül (`03b-write-test-plan.md:73`, `:121`, `:150`, `:152`, `:188`: *„a `K01`
   E2E-döntés a te `<sec:e2e_infrastructure>` szekciód alapja"*). Ez a Felhasználó tapasztalatának
   közvetlen oka. A doksi is így írja (`docs/hu/full-flow.md:184`).
2. **A `test-conventions.md` beolvasása és a recept-kérdések** (`:221-242`): elavult recept,
   `scope_shared_remote` recept, egy korábbi ciklus által kiépített teszt-előfeltétel — a `03b`
   ugyanezt külön is elvégzi (`03b:192-199`).
3. **A spec „túlnyúló" tartalmának beemelése** (`:485-495`): a teszt-eszköz, a tesztfájl-útvonal és
   a mock-szint döntés a `<sec:testing_strategy>` / `<sec:e2e_infrastructure>` szekcióba (*„emeld
   be őket"*) — ellentmond a `:67-69`-nek.
4. **Megállási szabály a tesztkörnyezet konténerizációjára** (`:516`).
5. **Minőségellenőrzés:** *„Minden új tesztelhető komponenshez meg van-e tervezve a DI override
   típusa?"* (`:461`); a közös `quality-check-plan-code.md` teszt-pontjai (`:17` teszt-user, `:18`
   teszt-parancs, `:25` a `<sec:test_specification>` belépési pontja, `:51` teszt-eszköz a
   Constitution Checkben).
6. **A `Konfiguráció-életút` tábla** (KF1, `:380`) `Unit/integrációs teszt` oszlopa — üres cella a
   `--plan-code-only` kapun is bukás.
7. **A közös `spec-artifact-transfer.md`** (KX3) a `03a`-ban is előírja a többlépéses
   teszt-forgatókönyvek szó szerinti átvitelét (`:16`).

A teszt-api-userek (`<sec:test_api_users>`, `:307`) a környezeti koordináták (KO1) része: a fejlesztés
és a teszt is használja.

### 2.18 Az írási határ a tervezési fázisokban (13. téma)

- **Kimondott tiltás nincs.** A `02` *„Ne készíts plan-t, task listát vagy implementációt"*
  (`02-write-spec.md:72`); a `03b` a `plan.md` belső felosztását szabályozza részletesen (*„Amit NEM
  írsz: a kód-fél szekcióit"*, `03b-write-test-plan.md:78`); a repó fájljaira egyik fázis sem mondja
  ki, hogy a ciklus mappáján kívül nem írhat. A quick-flow-ban van ilyen szabály: *„kódot írni vagy
  módosítani tilos, amíg az 1. és a 2. fázis le nem zárult"* (`quick-flow.md:71`) — de ez is csak a
  kódról szól, nem minden fájlról.
- **A fázis-záró commit vak a mappán kívülre.** A közös `phase-commit.md` csak a ciklus mappáját
  adja hozzá (`:30`, `git add specs/cycle-NN-…/`), és csak arra ellenőriz (`:36`, `git status
  --short specs/cycle-NN-…/`). Egy mappán kívül átírt fájl commitolatlanul a munkafában marad,
  senki nem szól, és később egy `06`-os task-commitba keveredhet.
- **Rokon hibaosztály a keret saját fejlesztésében:** a `L17-D13`/`D14` ugyanezt mondta ki az
  improve-körökre („írjuk át" = specifikációs kérés, a listába kerül).
- **A fixerek** (`spec-fixer`, `plan-fixer`, `tasks-fixer`, a `05` hurkában) sem kapnak kimondott
  fájl-határt.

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
- **`L17-D11`** — a példa anonimizált (a `cycle-40` egy éles projektben él, a repóban nincs: **a
  végrehajtó állít össze egy semleges példát** egy route-szintű autorizáció mintájára), semleges nevekkel és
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
  vagy egy kimondott „támogató" jelölés — az alakja: `L17-D136`.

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
- **`L17-D52` — a bukás-számláló külön gépi fájlba kerül** a `test-report/validate/` alá (a név és
  a hely: `L17-D148` — `test-report/<mappa>/failure-counter.json`); a `# Validation History` a
  riportból kikerül. Érintett: `failure-counter.py` (az `05` saját használata változatlan,
  `L17-D148`), `round-log.py` (`HISTORY_HEADER`), a `07`, a
  sablon, `validate-gate-check.py`.
- **`L17-D53`** — a felmentés (`RUN-EXEMPT:`) a lépés-tábla „kihagyva" sorába kerül indokkal, és a
  kapu azt olvassa; `TELJES` / `KÖNNYŰ` helyett „teljes kör" / „gyors kör", a riport elején egy
  mondattal magyarázva; „megszakadt", nem „Interrupted".
- **`L17-D54`** — az `Eredmény` cellában előbb a következtetés emberi nyelven, utána, ha kell, a
  technikai részlet; egy exit-kód önmagában nem eredmény.
- **`L17-D46` — a kódreview (`reviewer`, `07`, `09b`) átveszi a három címkét** (a `09b` a 9. téma
  után megszűnik, `L17-D97` — a címkék a két validáló skill review-jában élnek); a működés marad
  (`Must fix` = a kör bukik; a többit az orchestrátor saját hatáskörben javíthatja, kérdezés
  nélkül — a `Mi lett vele` oszlop mutatja). Az azonosítók: `L17-D135`.
- **`L17-D55` — a review körönként a kör mappájába kerül: `test-report/validate/round-NN/code-review.md`.**
  A gyors kör review-ja az előző kör fájlját kapja bemenetnek, a saját mappájába ír; a
  `test-report/code-review.md` megszűnik. A teljes tétel-leírás csak itt áll.
- **`L17-D56`** — a kör review-riportjában nincs pipa és nincs állapot, csak a diagnózis (gyors
  körben: az előző kör nyitott tételei közül melyik zárult le).
- **`L17-D57`** — a review-riport eleje: *Review állapota:* folyamatban / befejezve (a
  megszakadás felismeréséhez) · *Kör:* N — teljes / gyors · *Mit nézett:* a teljes diff / az előző
  kör nyitott tételei; 2–3 mondatos összefoglaló kódok nélkül; szakaszcímek a három címke.
- ~~**`L17-D58`**~~ *(a PR-review mappája felülírva: `L17-D92` — `pr-validate/round-NN/`; a
  `post-merge/` sorsa: `L17-D110`)* — **a PR-review saját mappába kerül: `test-report/pr-review/code-review.md`** (a mai
  `ci-code-review.md` helyett), a `L17-D56`/`D57` formájával; egy futás, nincs `round-NN`
  (**pontosítva: `L17-D92`** — a PR körében az `as-validate` fut, a review a
  `pr-validate/round-NN/` kör-mappába kerül, `pr-review/` mappa nem lesz). **A
  merge előtti tesztek mappája marad `test-report/post-merge/`** (a mappa neve = a `Fázis`-érték, és
  a PR nélküli ágon is igaz). *(A 9. téma után a PR-es ágon a `pr-validate/` (`L17-D92`), a PR
  nélküli ágon nincs merge előtti kör (`L17-D109`) — a `post-merge/` mappa sorsa: `L17-D110`.)*
- **`L17-D59` — a merge-kapu a „nincs nyitott Must fix" tényt nem a review-riportból veszi:** a `07`
  oldalán a validálási riport utolsó körének táblájából (`Mi lett vele`), a PR oldalán
  ugyanígy: a `pr-validate/` utolsó körének táblájából (`L17-D91`, `D92`); kihagyott PR-körnél a
  `validate/` utolsó körének táblájából (`L17-D147`). Érintett:
  `09c-merge.md:7`, `:59` (a `L17-D133` óta `09b-merge.md`), `07-validate.md` (`:127-128`, `:211`, `:217`, `:228`),
  `ci-run-review-merge.sh:568`, `validate-gate-check.py`, `review-fixer`.

**Dokumentáció (7. téma):**

| oldal (hu + en) | mi változik |
|---|---|
| `quality-gates.md` 16. (validációs riport) · 17. (reviewer) | az új riport-szerkezet, a három címke, a körönkénti review, a `Validation History` kivezetése |
| `self-healing-loops.md` 4.5 (validate hurok) | a körönkénti review, a bukás-számláló helye, a „teljes / gyors kör" |
| `cycle-artifacts.md` | `code-review.md` → `validate/round-NN/`; `ci-code-review.md` → `pr-validate/round-NN/code-review.md` (`L17-D92`); a `Validation History` és a bukás-számláló fájlja |
| `alespec-sdlc.md` · `skills-and-agents.md` · `process-diagram.md` · `lightweight-flow.md` | a review-fájlok útvonala és a címkék |
| `ale-spec-directory-structure.md` | a `test-report/` szerkezete |

### 3.8 `as-merge-deploy-test` (8. téma)

- **`L17-D60` — a PR nélküli ciklusvég neve `as-merge-deploy-test`**, és a mai
  `as-review-and-merge`-et (`09`) váltja ki. A lépései a maiak, egy újjal a merge előtti kör és a
  beolvasztás **között**: *deploy a teszt-környezetre + dev-teszt*. A PR-es ág nem változik.
  **Pontosítva: `L17-D109`** — a merge előtti tesztkör kimarad.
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
| `alespec-sdlc.md` | hol ér véget a keret: a PR megléte szerinti két határ (`L17-D63`); **a PR nélküli ág szerepe és indoklása** (`L17-D109`): POC, kísérleti, egyfejlesztős projekt — a helyi `07` a minőségi kapu, merge előtti tesztkör nincs; komolyabb fejlesztésre a PR-es ág |
| `full-flow.md` 4.2 (tesztelési pontok) + ábra | PR nélkül a dev-teszt a kereten **belül**, a merge előtt; PR nélkül **nincs** merge előtti tesztkör, a `L17-D109` indoklásával |
| `centralized-ci.md` | a PR-es határ változatlan, egy mondat a PR nélküli különbségről |
| `conventions.md` | az új deploy-szekció; a `Riport-fázisok` `dev-test` értéke |
| `cycle-artifacts.md` | `test-report/dev-test/`; a `10.2` gépi táblájának `dev-test` értéke (3. téma) |
| `README.md` · `README-HU.md` · `quick-start.md` · `installation.md` · `skills-and-agents.md` · `process-diagram.md` · `routes.md` | a skill átnevezése `as-merge-deploy-test`-re |
| `ale-spec-directory-structure.md` | a skill-fájl neve, a `test-report/dev-test/` |

### 3.9 A PR körének önjavító hurka (9. téma)

> **Olvasási sorrend:** a téma a beszélgetés során kétszer fordult. Előbb a CI-scriptbe tervezett
> hurok (`L17-D74`–`D81`), aztán egy külön `as-pr-validate` skill (`L17-D82`), végül **az
> `as-validate` (`07`) maga, mindkét helyen ugyanaz, csak a mappa más** (`L17-D91`–`D95`). A
> felülírt döntések áthúzva, a helyükre mutató hivatkozással maradnak — audit-nyomnak.

**Egy skill, két hely**

- **`L17-D91` — a PR körében a `CE3`–`CE5` helyett az `as-validate` (`07`) fut, a helyivel
  teljesen azonos módon; a skillben a különbség csak a hívó paramétere** (a kör mappája, `L17-D92`,
  és a `L17-D131` szerinti „javíthat-e"). Minden más CI-eltérés a script keretében él, nem a
  skillben (`L17-D131`).
  Nincs PR-mód a skillben: ami a CI-ben más, az a környezeté — a `ci-run-skill.sh` meglévő
  szabálya szerint gépi futtatásban a kérdés = STOP (`*-questions.md` + `exit 2`). A keretezés a
  scriptben marad: **előtte** a `main` behozása (`CE4`, merge, nem rebase — a rebase force pusht
  kérne, és elszakítaná a fejlesztő helyi ágát) és a verzió-léptetés (`CE4/b`); **utána** a
  bizonyíték, a pipa és a beolvasztás (`CE6`–`CE8`), bukásnál a bukás-ág. *Miért:* a `07` már
  tudja, ami kell (review, gyors → Sonar → nehéz tesztek, javító hurok, `contract-guard.py`,
  `RUN1`); egy külön skill ezt másolná, és visszahozná a `CE11`-típusú duplikációt; és a
  `L17-D90` így nem ígéret, hanem a szerkezetből következik. **Felülírja: `L17-D82`.**
- **`L17-D92` — a kör mappája: helyben `test-report/validate/round-NN/` (marad), a PR körében
  `test-report/pr-validate/round-NN/`**; mindkettőben ugyanaz a készlet (review, tesztriportok,
  `results.json`, Sonar, a javítás munkalistája, a `test-reviewer` riportja). A `validate/` nem
  nevezzük át (`impl-validate/`): a `validate` egyben a `Fázis`-érték, a `Riport-fázisok` értéke és
  a `run-tests.py --phase` paramétere — az átnevezés vagy szétválasztaná a mappanevet a
  `Fázis`-értéktől, vagy minden futó projekt `plan.md`-jét migrálná. **Felülírja: `L17-D75`;
  pontosítja: `L17-D58`** (a `pr-review/` mappa nem jön létre). A PR nélküli ágon nincs merge
  előtti kör (`L17-D109`).
- **`L17-D93` — egy hurokszabály, mindkét helyen:** a `07` mai kör-szerkezete marad — bukott kör
  → javítás → **gyors kör** (a gyors tesztek, a bukott elem, a javítás diffjének review-ja a
  nyitott tételekkel) → ha zöld, **teljes megerősítő kör** (teljes review, minden teszt, DoD) —, és
  PASS csak teljes körből adható. **A leállás: legfeljebb három javítási kísérlet, egy közös
  számlálóval** (review-, teszt- és kapu-javítás együtt), plusz a `L17-D81` esetei. A számláló a
  **javításokat** számolja, nem a köröket. *Példa:* 1. teljes kör — a review bukik → 1. javítás;
  gyors kör zöld → teljes kör — egy nehéz teszt bukik → 2. javítás; gyors kör zöld → teljes kör
  zöld → PASS. Ha a harmadik javítás után sincs zöld teljes kör: ember kell. **A doksi kimondja,
  miért közös a számláló:** a lépések sorosak — a tesztjavítás kódot változtat, ezért új review-t
  indít. **A helyi `07` korlátja is ez lesz** (a mai 3 / 5 / 5 helyett); helyben ez annyit jelent,
  hogy a fejlesztőt hamarabb bevonja. **Felülírja: `L17-D80`; pontosítja: `L17-D78`, `D79`.** A
  `L17-D79` elfogadott kockázatát (a diff-review nem lát egy érintetlen fájlt) a teljes megerősítő
  kör zárja be.
- **`L17-D94` — a PR körében ugyanazok a tesztek futnak, mint helyben: a gépi tábla `validate`
  sorai**, a DoD-kapuval együtt; a „lefutott-e minden előírt teszt" így a meglévő `RUN1` (a
  `pr-validate/` kör-mappáján). *Ára:* a CI-futás hosszabb, mert a nehéz tesztek is lefutnak. A
  `post-merge` `Fázis`-érték kivezetődik (`L17-D110`). **Felülírja: `L17-D85`.** A PR-kör
  kihagyásának szabálya: `L17-D132`.
- **`L17-D95` — a javítás munkalistája és az írás-hatókör kapu helyben is ugyanaz:** a helyi `07`
  sem a `tasks.md`-be írja a javítandókat (`## Validációs javítások` / `## Review javítások`), hanem a
  kör mappájába; és az írás-hatókör kapu (`L17-D84`) helyben is fut. A `tasks.md` így mindkét
  helyen tiszta szerződés. A javító ágensek (`implement-fixer`, `review-fixer`) bemenete ez a
  munkalista — kontraktus-változás, a `fix-mode-implement` blokkal együtt. Az ember indította
  javítás (a `09`/`09c` `notify` ágának `post_merge_fixes` / `review_fixes` szekciója) sorsa: `L17-D105`, `D106`.

**A hurok, a leállás és a zárás**

- **`L17-D74` — az `auto-fix-loop` megépül a PR körében** (`ci-run-review-merge.sh`): a review és a
  tesztek hibáit egy javító hurok javítja a CI-ben — a `L17-D91` óta az `as-validate` hurka.
  Megszűnik a „még nincs kész" jelölés (a `00` megállása, a script `exit 2`-je, a doksi „jön"
  mondata) és a `CE10` „nem javít" sora. **Felülírja: `L15-D12`.** *Mi változott:* a Felhasználó
  kérése (2026-09-30).
- ~~**`L17-D75`** — körönként `pr-review/round-NN/` és `post-merge/round-NN/`~~ → `L17-D92`
  (egy mappa: `pr-validate/round-NN/`).
- **`L17-D76` — ember csak két esetben kell:** (a) a hiba **három javítási kísérlet** után sem
  javul (`L17-D93`); (b) a hiba eleve nem javítható (`L17-D81`). Ilyenkor a mai bukás-ág fut:
  bizonyíték commit + push, piros pipa, értesítés, a PR nyitva marad. A `09b-review.md:96`, a
  `09c-merge.md:146`, a `lang/*/00-init-project.md:138` és a `centralized-ci.md:615` „a `07`
  változatlan korlátai" mondata erre változik.
- **`L17-D77` — zárás:** ha az `as-validate` a PR körében PASS-ra zár (akár javítás után), a script
  lezárja a ciklust: bizonyíték push (`CE6`), zöld pipa (`CE7`), beolvasztás (`CE8`). Zöld pipa
  csak a teljes, zöld futás végén kerül ki, köztes kör után nem. **Kivétel:** a `L17-D132`
  kihagyásánál a pipa futás nélkül kerül ki, a `pr-validate/skipped.md` bizonyítékával.
- **`L17-D78` — egy közös számláló** (`Q18` → (a)), **legfeljebb három javítási kísérlet**; a mai
  alakja: `L17-D93`. **Az indok, amelyet a doksi is kimond:** a lépések sorosak — a tesztjavítás
  kódot változtat, ezért új review-t indít. Két külön számláló ugyanazt a sort kétszer számolná.
- **`L17-D79` — a javítás utáni review csak a javítás diffjét nézi** (`Q19` → (b)), az előző kör
  nyitott tételeivel — ez a `07` gyors köre. A teljes diffet a teljes megerősítő kör nézi újra
  (`L17-D93`), így az itt elfogadott kockázat bezárul.
- ~~**`L17-D80`** — minden javítás lezárja a kört, teljes megerősítő kör nélkül~~ → `L17-D93` (a
  `07` kör-szerkezete marad; a számláló a javításokat számolja).
- **`L17-D81` — a nem javítható hibák zárt listája és a kilépő kódok** (`Q20`). A hurok ezeknél
  nem próbálkozik, azonnal megáll, **`exit 2`**-vel (emberi döntés kell):
  1. merge-ütközés a `main` behozásakor (`CE4` — ez még a skill előtt);
  2. a futtatási tábla vagy a környezet hibája: `run-tests.py` `exit 2`/`3`/`4`, vagy a
     Sonar-elemzés el sem indul;
  3. a javítás a tesztelt szerződést írná át (`contract-guard.py` `SUSPECT`);
  4. a hiba a tervben vagy a spec-ben van — a `03`/`02` fázisba kellene visszamenni (a `07` mai
     eszkalációja);
  5. a javító ágens kérdést hagy (`*-questions.md`);
  6. ugyanaz a hiba két javítás után is visszajön (a `L17-D47` mintája);
  7. a bukás nem ehhez a ciklushoz tartozik (másik ciklus regressziója, környezeti hiba —
     `09c-merge.md:147`).

  A három javítási kísérlet kimerülése **`exit 1`** (bukás). Mindkét esetben a bukás-ág fut:
  bizonyíték commit + push, piros pipa, értesítés; az értesítés megnevezi, melyik eset állította
  meg. Helyben ugyanezek az esetek a felhasználónak szóló megállások.

**A tesztek, a szerződés és a `test-reviewer`** (a Felhasználó döntései, 2026-09-30)

- ~~**`L17-D82`** — külön `as-pr-validate` skill~~ → `L17-D91` (az `as-validate` fut, csak a mappa
  más).
- **`L17-D83` — a javító kör írhat tesztet**: új tesztet, és meglévőt javíthat is — gyengíteni
  nem (kihagyás, törlés, assertion-lazítás: a `contract-guard.py` `SUSPECT` ítélete → visszaállítás,
  `exit 2`, a `L17-D81` 3. esete). A `REVIEW` ítéletet (tesztfájl változott, csalás-minta nélkül)
  mindkét helyen a `07` orchestrátora bírálja el, mint ma, és minden tesztváltozást a
  `test-reviewer` is ellenőriz (`L17-D86`).
- **`L17-D84` — a javító kör nem módosíthatja a szerződést, és nem nyúlhat másik körhöz — ezt
  script őrzi, mindkét helyen** (`L17-D95`). Tilos: `spec.md`, `plan.md`, `tasks.md`; egy másik kör
  mappája (`round-NN/`), egy másik ciklus mappája; a `conventions.md`, a `test-conventions.md`, a
  `.ci/`, a pipeline-fájlok, a `VERSION`. Szabad: a ciklus kódja és tesztjei, és a **saját** kör
  mappája. A kapu minden javítás után fut (pillanatkép-összevetés, mint a `CE3-SCOPE`); sértésnél
  a javítás visszaáll, `exit 2`. A munkalista a kör mappájában él (`L17-D95`; minta:
  `analyze/iter-NN/analyze-task.md`, `L17-D27`). **Lezárja: `Q21`.**
- ~~**`L17-D85`** — a `post-merge` kategóriák join-ja~~ → `L17-D94` (ugyanazok a `validate` sorok,
  a meglévő `RUN1`).
- **`L17-D86` — új ágens: `test-reviewer`.** Csak olvas, és a teszteket méri: (a) a
  `test-conventions.md` szerint — a tesztek minősége és fajtája (szint, kategória, a regiszter
  kötelező elvárásai); (b) a spec-hez — minden `DoD-NN` és spec-teszteset mögött valódi, a
  viselkedést ellenőrző teszt áll; (c) a planhez — a `TS-NN` forgatókönyvek, a Spec-lefedettség és
  a gépi futtatási tábla szerint készült-e a teszt. **Az `as-validate` legvégén fut**, tehát a
  fejlesztő gépén és a CI-ben is. A határ a meglévő ellenőrzésekkel (a `reviewer` két teszt-pontja,
  a `test-substance-check.py`), a kimenet és a találatok sorsa: `Q31`.

**Jóváhagyás, értesítés, a CI-kör szerepe**

- **`L17-D87` — a PR-t egy Tesztelő és egy Fejlesztő hagyja jóvá — ajánlásként** (a módja:
  `L17-D103`). Minden PR-en, attól függetlenül, volt-e javító kör. **A ciklus gazdájának nem kell
  jóváhagynia** — nincs külön modul-gazda szint.
- **`L17-D89` — ha a PR körében javítás történt, arról szólni kell, akkor is, ha a PR végül zöld:**
  (a) **PR-komment**: hány javítási kísérlet volt, mit javított (review-tétel / teszt / kapu),
  módosított-e tesztet, és hol a bizonyíték (a `pr-validate/round-NN/` mappák); (b) **értesítés a
  ciklus gazdájának** a `notify.py` csatornáján, a PR szerzőjét megnevezve. Javítás nélküli zöld
  futásról nem megy külön értesítés. A részletek a körök artefaktumaiban amúgy is látszanak; a
  komment és az értesítés arra való, hogy a gazda ne csak a pipát lássa.
- **`L17-D90` — a doksi kimondja: a CI-kör formális kapu, nem az elsődleges minőségi kapu.** A
  CI-ben futó validálás nagyon nem térhet el a helyitől: (a) ugyanaz a skill fut, ugyanazzal a
  Sonarral és ugyanazokkal a biztonsági ellenőrzésekkel (`L17-D91`, `D94`); (b) a `main` behozása
  elvileg nem hoz változást, ha a ciklus ága a validálás előtt a friss `main`-nel szinkronban volt.
  A CI-kör az ellen véd, amikor ez mégsem így van (a helyi futás kimaradt vagy eltért, vagy a
  `main` közben előrement). **Ezért a javító kör a kivétel, nem a szokásos út** — ha rendszeresen
  javít, a helyi validálás hiányos. A két futás ellenőrzés-listája egy forrásból jön: `L17-D104`.
- **`L17-D88` — a Jira (és más jegykezelő) integráció nem ennek a körnek a része**; egy későbbi kör
  hozza (ciklusonként egy jegy, a jegy állapota mutatja a fázist és a PR helyzetét).

**A quick-flow validálása és a közös blokkok** (a Felhasználó döntései, 2026-10-01)

- **`L17-D96` — új skill: `as-validate-quick-flow`, a quick-flow ciklusok validálása**, a `07`
  egyszerűsített testvére. Ugyanúgy fut **helyben** (a quick-flow 3. fázisának végén) és **a CI-ben**
  (a PR körében), csak a kör mappája más (`validate/` · `pr-validate/`, `L17-D92`). **Felülírja a
  meta-prompt elvét**, hogy a quick-flow-ban nincs önjavító hurok (a `P9` meta-prompt frissítése
  átvezeti).

  | | `as-validate` (`07`) | `as-validate-quick-flow` |
  |---|---|---|
  | review | `reviewer` a teljes diffre | `reviewer` a quick-flow szerződésével (`QF18`: a `spec-plan.md` a terv helyén) |
  | Sonar | `sonar-gate.py` | ugyanaz |
  | tesztek | a plan gépi táblája (`validate` sorok) | a `conventions.md` táblája a `spec-plan.md` kategóriáival (`--table-source conventions --only …`) |
  | lefutott-e minden előírt teszt | `RUN1` | ugyanez a felsorolt kategóriákra |
  | DoD-kapu (`dod-check.py`) | igen | nincs (a `spec-plan.md`-ben nincs `DoD-NN` / `TS-NN`) |
  | `test-reviewer` | a végén | nincs — nincs `TS-NN` és Spec-lefedettség, amihez mérne |
  | javító hurok | igen | **igen, ugyanazokkal a szabályokkal** (`L17-D93`, `D81`, `D84`, `D95`) |

  **A quick-flow ígérete ezzel változik:** a 3. fázis végén kötelező validálás fut (a mai
  opcionális `reviewer`-lépés helyett). A quick-flow skillbe csak egy mutató kerül; a telepített
  mérete ≤ 445 sor marad (7/q), mert a validálás külön skillben él, és csak a futtatásakor töltődik
  be. **Lezárja: `Q26` (b).**
- **`L17-D97` — a `09b` (`as-review`) megszűnik.** A teljes flow ciklusainak review-ja az
  `as-validate` része (`L17-D91`), a quick-flow ciklusoké az `as-validate-quick-flow`-é
  (`L17-D96`). A `ci-run-skill.sh` a ciklus típusa szerint hívja az egyiket (van `plan.md` → `07`,
  van `spec-plan.md` → a quick-flow testvér). A `09c` alakja: `Q30`.
- **`L17-D98` — a két validáló skill közös részei három közös blokkba kerülnek**, egy szabály, egy
  hely:
  - `shared/validate-round.md` — a kör mappája és típusai (gyors / teljes megerősítő kör), a kör
    megnyitása és lezárása, a megszakadt futás kezelése, a riport (`validation-report.md`);
  - `shared/validate-steps.md` — gyors tesztek → Sonar + review → nehéz tesztek, a találatok
    összevonása egy javító-menetbe;
  - `shared/validate-loop.md` — a hurok: három javítási kísérlet közös számlálóval, a nem javítható
    esetek, az írás-hatókör kapu, a munkalista a kör mappájában, a teszt-csalás elleni védelem
    (`contract-guard.py`), a javító ágensek indítása, az eszkaláció, a commitok.

  **A blokkok szövege flow-semleges**; ahol a két flow eltér, a hívó skill **paramétertáblájára**
  mutatnak (a terv fájlja · a tesztek forrása · az eszkaláció célja · a PASS státusz-írása · van-e
  DoD-kapu és `test-reviewer`) — ugyanaz a kontraktus-minta, mint a `QF18`. **Skill-specifikus
  marad:** az előfeltétel (státuszok), a paramétertábla, a DoD-kapu és a `test-reviewer` (csak a
  `07`), a kontextus-szabály és az `IP1` átadás (csak a `07`), a PASS státusz-írása.
  **A telepített méret nem csökken** (az `INCLUDE` build-time beágyaz): a nyereség az egy hely,
  nem a rövidebb prompt. **Ellenőrzés:** a kiemelés tiszta áthelyezés — a telepített `07`-et a
  kiemelés előtt és után is legeneráljuk, és a két változat különbsége csak a szándékolt
  változásokat (a flow-semleges átfogalmazás, a `L17-D93`/`D95`) mutathatja. A `07` a keret
  legtöbbet edzett skillje (`7/f`–`7/n` tanulságai); minden más eltérés hiba.
- **`L17-D99` — a dokumentáció leírja az `as-validate-quick-flow`-t és a két validáló skill
  viszonyát**: a quick-flow új, kötelező validálását (a „nincs validate" állítás minden helyen
  kikerül), azt, hogy a két skill ugyanazokból a közös részekből épül, és miben tér el (a fenti
  tábla), és hogy mindkettő ugyanúgy fut helyben és a CI-ben. A doksi-oldalak: a 9. téma
  dokumentációs táblája.
- **`L17-D103` — a két jóváhagyás csak ajánlás a dokumentációban, a keret nem ellenőrzi** (`Q32`).
  A beolvaszthatóságról továbbra is a szolgáltató policy-je dönt, a `CE8` csak megkérdezi (a
  `centralized-ci.md:72-75` elve: a keret nem dönt a policy helyett). Nincs `conventions.md`-mező a
  szerepekre, és nincs jóváhagyás-ellenőrző script. **A doksi ajánlja:** a branch policy-ben két
  kötelező jóváhagyás, egy Tesztelőtől és egy Fejlesztőtől (GitHubon például `CODEOWNERS` a
  tesztmappákra és a kódra + „Require review from Code Owners", vagy két kötelező reviewer); és a
  **„Dismiss stale pull request approvals"** bekapcsolását, hogy a CI javító commitja előtt adott
  jóváhagyás ne számítson. A doksi kimondja a `CODEOWNERS` korlátját is: útvonal szerint dönt, egy
  csak kódot érintő PR-hez nem kér tesztelőt.
- **`L17-D104` — a statikus és biztonsági ellenőrzések egy listából futnak, helyben és a CI-ben is**
  (`Q33`). Új lista a `conventions.md`-ben (munkacím: „Statikus és biztonsági ellenőrzések"):
  soronként az ellenőrzés neve, a futtatási parancs **szó szerint**, és mi a bukás (kilépő kód,
  vagy Sonarnál a `sonar-gate.py` küszöbe). Ide kerül a Sonar-elemzés indítása is, és ide vehető fel
  a függőség- és titok-szkenner. A két validáló skill statikus lépése ebből futtat; a pipeline csak
  a környezetet adja (futtatókép, hálózat, titkok env varban), a parancsot nem. Az
  `AS_SONAR_SCAN_CMD` megszűnik; ha a végrehajtáskor kiderül, hogy egy scanner csak a pipeline
  képében érhető el, felülbírálásként marad, a doksiban jelölve. A `00` interjúja a listát
  kitölteti (üresen is kimondott válasz). Így a `L17-D90` „ugyanazt futtatja" a szerkezetből
  következik.
- **`L17-D105` — a `tasks.md` javító-szekciói megszűnnek** (`Q34`): `validation_fixes`,
  `review_fixes`, `post_merge_fixes` — a `tasks.md` mindenhol szerződés. A hurok munkalistája a kör
  mappájában él (`L17-D95`); ha a validálás emberre vár, a teendőt a `failed-validation-NN.md`
  írja le (`L17-D106`). Külön `fix-tasks.md` nincs (a `Q36` javaslata elvetve).
- **`L17-D106` — ha a validálás emberi beavatkozásra vár, egy fázistól független hibaleírás készül:
  `failed-validation-NN.md`** — a `test-report/validate/` vagy a `test-report/pr-validate/`
  alatt, sorszámozva. Mindkét validáló skill írja (`as-validate`, `as-validate-quick-flow`), helyben
  és a CI-ben is. **Mikor:** a `L17-D81` hét esete, a három javítási kísérlet kimerülése, és a mai
  tervezési eszkaláció (a `07` „felfelé menekülő ága", `07-validate.md:710`). **Tartalom** (a
  `L17-D30` mércéjével: laikus olvasónak érthető, teljes mondatok, `fájl:sor`, szabálykód nélkül):
  mi bukott, a bizonyíték helyével a kör mappájában; miért állt meg a hurok; mit próbált, és miért
  nem sikerült; **melyik fázisban lehet a hiba** és miért (kód → `06` · task → `04` · terv → `03a` /
  `03b` · spec / DoD → `02` · generált doksi → `08` (`L17-D112`) · quick-flow-ban a
  `spec-plan.md` / `tasks.md` · környezet → nincs fázis, ember dönt); a pontos belépő parancs. **Életút, státusz-mezővel:** `Nyitott` → `Bedolgozva
  (<fázis>)` (a fogadó fázis írja, a saját záró commitjában) → `Lezárva` (a következő zöld
  validálás írja, miután ellenőrizte, hogy a leírt hibák megszűntek). **A fázisok felkészítése:**
  új közös blokk, `shared/validation-failure-input.md` (a `shared/bugfix-input.md` mintájára), a
  `02`, `03a`, `03b`, `04`, `06`, `08` fázisba és a quick-flow-ba: ha a ciklusban `Nyitott` leírás van,
  az bemenet, és a fázis a saját részét viszi át belőle. **A validálás zárása:** a belépő parancs
  kiírása, például *„Menj vissza a `02` fázisba: `/as-write-spec input:
  @specs/cycle-NN-…/test-report/validate/failed-validation-01.md` — vedd figyelembe az ott
  leírtakat."*; a CI-ben ugyanez az értesítésbe és a PR-kommentbe kerül. A mai eszkalációs üzenet
  (`lang/*/07-validate.md` `VD5-eszkalacio-uzenet`, amely a `plan.md`-re mutat) erre változik. A
  név, a számozás és a lezárás: `L17-D134`.
- **`L17-D107` — a validálás nem állít státuszt a tervezési dokumentumokon.** A mai eszkaláció 2.
  lépése (`plan.md` vagy `spec.md` → `Piszkozat`, `07-validate.md:722`) megszűnik: a validálás nem
  tudhatja, a spec, a terv vagy a task hibás-e — ezt a leírás javasolja, de a döntés a fogadó
  fázisé. **A fogadó fázis maga nyitja újra a saját dokumentumát**, amikor a leírással újra lefut
  (a `validation-failure-input.md` blokk szabálya), és a saját lezárásakor állítja vissza; a
  belépő kapuja ezért elfogadja a `Nyitott` leírást mint újranyitási okot. A lánc onnan a szokásos
  úton tér vissza (`02` → … → `05` → `06` → `07`).
- **`L17-D108` — a `Failure handling` mező megszűnik** (`Q27`). A `L17-D91` óta a PR körében is az
  `as-validate` fut, amelynek mindig van hurka; egy `notify` érték azt jelentené, hogy a CI-ben a
  skill másképp fut, mint helyben. Az értesítés minden bukáskor megy (a `failed-validation-NN.md`
  linkjével), és javítás után zöld zárásnál is (`L17-D89`). A `lang/*/00-init-project.md:122` és
  `:138` sora kikerül; a `:336` sorból **csak** a `notify` / `auto-fix-loop` mondat (az értesítési
  csatorna kérdése — `slack` / `teams` / `command` / `none` — marad); a `ci-run-review-merge.sh:413-421`
  ága megszűnik.
- **`L17-D109` — a PR nélküli ágon nincs merge előtti tesztkör** (`Q26` (a)). Az
  `as-merge-deploy-test` lépései: a `main` behozása + verzió-léptetés → deploy a teszt-környezetre
  + dev-teszt → beolvasztás (`L17-D60`, `D61` pontosítva). Sem az `as-validate`, sem a mai, hurok
  nélküli `post-merge` kör nem fut. **Az indoklás, amelyet a doksi szó szerint kimond:** a PR
  nélküli ág nem komoly, csapatban folyó fejlesztésre való, hanem POC-ra, kísérleti vagy
  egyfejlesztős projektre; ott a helyi `07` a minőségi kapu, és egy második tesztkör a merge előtt
  felesleges. A beolvasztás előtti dev-teszt amúgy is az egyesített és léptetett ágat méri. Ha
  egy projekt több ellenőrzést kíván, a PR-es ág való neki — a doksi ezt ajánlásként mondja ki.
  **Következmény:** a `post-merge` `Fázis`-érték és a `test-report/post-merge/` mappa a 9. téma
  után sehol nem kell (a PR-es ágon a `validate` sorok futnak, `L17-D94`) — a sorsuk: `L17-D110`.
- **`L17-D110` — a `post-merge` maradványai** (`Q35`). (a) **A `post-merge` `Fázis`-érték kivezetése,
  törés nélkül:** a `run-tests.py` a régi `post-merge` sort figyelmeztetéssel kihagyja (nem `exit
  3`, hogy a futó projektek planje ne törjön), a `03b` új planbe nem engedi, a `Riport-fázisok`
  mezőből kikerül; a `test-report/post-merge/` mappa nem jön létre. (b) ~~a két mező a PR-es ágra
  szól (`Post-merge tests: no` → csak review; a kihagyásnál a review fut)~~ → **felülírva:
  `L17-D132`** (a „PASS csak teljes körből" szabállyal ütközött). *Miért:* a `L17-D94` óta a CI a teljes készletet futtatja; ugyanarra a
  commitra, mozdulatlan `main` mellett a második futás nem ad új információt.
- **`L17-D111` — a CI-hurok egy jobon belül fut, körönként push-ol** (`Q23`). A számláló a futás
  saját állapota; a `CE9` változatlan (a CI saját, bukott commitjára nem indul újra). Minden kör
  után commit + push `[skip ci]`-vel — ha a job közben elhal, a PR-en ott van minden addigi kör
  bizonyítéka és javítása; a `[skip ci]` optimalizáció, a védelem a `CE9`. A zöld pipa csak a
  végén, a végső head-re kerül (`L17-D77`). **Időkorlát:** az `AS_REVIEW_TIMEOUT` helyett
  `AS_VALIDATE_TIMEOUT` a teljes `as-validate` futásra; a pipeline-példák job-időkorlátja a teljes
  tesztkészletre és három javítási kísérletre méretezve, a doksiban kimondott becslési szabállyal
  (egy teljes kör ideje × 4, plusz tartalék).
- **`L17-D112` — a generált dokumentáció a CI-javítás után** (`Q25`). Ha a PR körében volt
  javítás, a kör végén, a zöld pipa előtt lefut a `ds22-gate-check.py`. Zöld → mehet a pipa.
  Bukás → a CI nem javít (a doc-sync ember-vezérelt, `08`): `exit 2`, és `failed-validation-NN.md`
  készül, amely a `08`-at nevezi meg fogadó fázisként (`/as-doc-sync`). Javítás nélküli PR-körben
  a kapu nem fut — **kivéve**, ha a ciklusban `Nyitott` `ds22`-ből született leírás áll: akkor
  mindig lefut, hogy a leírást lezárhassa (`L17-D134`). A kapu csak a gépileg mérhető eltérést fogja meg; a tartalmi elavulást a
  `L17-D89` PR-kommentje teszi láthatóvá a jóváhagyónak.
- **`L17-D113` — ha a validálás emberre vár, a folytatás módja a felhasználó szeme elé kerül,
  részletesen:** **helyben** a konzol kiírja a teljes folytató promptot — melyik fázis, a pontos
  parancs a `failed-validation-NN.md`-re mutató `input:`-tal, és egy-két mondatban, mit kell abban
  figyelembe venni; **PR-en** ugyanez a PR-kommentbe kerül (az értesítés mellett, amely a kommentre
  és a leírásra linkel). A szöveg a projekt nyelvén, a `lang/<L>/` horgonyaiban él, a mai
  `VD5-eszkalacio-uzenet` helyén. Pontosítja: `L17-D106`, `D89`.
- **`L17-D100` — a `09c` négy lépés** (`Q30`), és a CI-script pontosan ezt a négyet hajtja végre:
  (1) a `main` behozása (merge) és a verzió-léptetés; (2) a validálás a `pr-validate/` mappába — az
  `as-validate` vagy az `as-validate-quick-flow`, a ciklus típusa szerint; (3) a beolvaszthatóság
  a szolgáltató policy-je szerint (a mai `CE8`; a két jóváhagyás ajánlás, `L17-D103`); (4) a beolvasztás — bukásnál a léptetés visszaállítása és az értesítés.
  Az izolált PR-es ágon a fejlesztő ugyanezt a `09c`-t futtatja a gépén. A `CE11` duplikáció így
  négy lépésre szűkül; a számozás: `L17-D133` (`09c` → `09b`).
- **`L17-D101` — a kör mappájának alapértéke `test-report/validate/`**, mindkét validáló skillben:
  ha a hívó nem ad meg mappát, ide ír. A `pr-validate/` csak akkor, ha a hívó (a `09c` vagy a
  CI-script) kifejezetten megadja. Így a fejlesztő kézi `/as-validate` hívása soha nem kerül
  véletlenül a PR-kör mappájába.
- **`L17-D102` — a `test-reviewer` részletei** (`Q31`): (a) **csak azt nézi, ami ma sehol nincs** —
  a tesztek összevetését a `test-conventions.md`-vel, a spec-kel és a plannel; a `reviewer` két
  teszt-pontja (lefedik-e az új logikát, üres teszt-törzs) és a `test-substance-check.py` a
  helyén marad; (b) a kör mappájába ír: `round-NN/test-review.md` (a `validate/` és a
  `pr-validate/` alatt is); (c) a találatai a három címkét kapják (`L17-D46`); a `Must fix` bukja a
  kört, a hurok javítja, és ez a közös számlálón egy javítási kísérlet (`L17-D93`); (d) **csak a
  zöld teljes megerősítő kör végén fut** — `Must fix` esetén javítás → gyors kör → teljes kör →
  újra lefut; a gyors körökben nem, mert ott a tesztek még változhatnak.

**Dokumentáció (9. téma):**

| oldal (hu + en) | mi változik |
|---|---|
| `centralized-ci.md` | a 3. (a script lépései: `CE4` → `as-validate` → `CE6`–`CE8`) és a 7. szakasz (a „még nincs kész" bekezdés helyett a hurok); a script belsejét mutató ábra; a `CE10` „nem javít" mondata; **ajánlásként** a két jóváhagyó szerep (Tesztelő, Fejlesztő) a branch policy-ben, a `CODEOWNERS` korlátjával, és a `Dismiss stale approvals` (`L17-D103`); a PR-komment és az értesítés javítás után (`L17-D89`); **a CI-kör formális kapu** — ugyanaz a skill fut, a `main` behozása elvileg nem hoz változást, a javító kör a kivétel (`L17-D90`) |
| `self-healing-loops.md` 4.5 (validate hurok) | a hurok **két helyen fut, ugyanúgy** (csak a mappa más); a leállás: három javítási kísérlet, közös számláló — **kimondva, miért közös** (`L17-D78`/`D93`: soros lépések, a tesztjavítás új review-t indít), a példával; a nem javítható esetek (`L17-D81`); a munkalista a kör mappájában (`L17-D95`); az írás-hatókör kapu |
| `quality-gates.md` · `full-flow.md` (`07`) | a `test-reviewer` a `07` végén — mit mér, mit nem; a helyi `07` ugyanazt ellenőrzi, mint a CI (`L17-D90`) |
| `conventions.md` | a `Failure handling` mező kivezetése (`L17-D108`); a „Statikus és biztonsági ellenőrzések" lista (`L17-D104`) |
| `self-healing-loops.md` · `full-flow.md` · `cycle-artifacts.md` · `lightweight-flow.md` | a `failed-validation-NN.md`: mikor készül, mi van benne, az életútja (`Nyitott` → `Bedolgozva` → `Lezárva`), melyik fázis olvassa, és hogy a validálás nem állít státuszt — a fogadó fázis nyitja újra a saját dokumentumát (`L17-D106`, `D107`); a visszatérés útja ábrán is |
| `cycle-artifacts.md` · `ale-spec-directory-structure.md` | `test-report/pr-validate/round-NN/`; a munkalista a kör mappájában, a `tasks.md` javító-szekciói nélkül |
| `skills-and-agents.md` | az új `test-reviewer` ágens; az `as-validate` új hívója (a `ci-run-review-merge.sh`); a `review-fixer` / `implement-fixer` bemenete |
| `model-selection.md` | a `test-reviewer` modellje és effortja |
| `process-diagram.md` · `alespec-sdlc.md` | a PR-es ágon az `as-validate`; a jóváhagyás a szolgáltatónál (ajánlás: Tesztelő + Fejlesztő); a `09b` kiesése |
| `lightweight-flow.md` | az `as-validate-quick-flow`: a 3. fázis végén kötelező, javító hurokkal; a két validáló skill táblája (`L17-D96`); a „nincs validate / nincs önjavító hurok" állítások kivezetése |
| `skills-and-agents.md` · `README.md` · `README-HU.md` · `quick-start.md` · `installation.md` · `routes.md` | az új skill; a `09b` megszűnése; a skillek száma |
| `self-healing-loops.md` · `quality-gates.md` | a validálási hurok **két skillben, közös részekből** (`L17-D98`) — mi közös, mi tér el |
| `ale-spec-directory-structure.md` | az új skill-fájl és a három közös blokk; a `09b` fájljainak kivezetése |

### 3.10 A maradék kérdések és a lista belső rendje (az ágens döntései, 2026-10-01)

> A Felhasználó felhatalmazásával (*„mehetsz tovább önállóan, a javításokkal a list17-ben"*). Mind
> mérésen alapul; a `P0` végső átnézésénél felülbírálható.

- **`L17-D114` — a csupasz azonosítók (2.3) sorsa szabállyal dől el, nem listával** (`Q1`). Egy
  azonosító a termékben akkor maradhat, ha a **definíciója a termékben van** (prompt, doksi vagy
  script-fejléc); különben kikerül, és ahol a szabály tartalma a termék olvasójának kell, a
  tartalom marad a kód helyett. A `P7` elején egy egyszeri leltár-script (scratchpad, nem termék)
  minden `D<n>` / `Q<n>` / `G<n>` / `P<n>` / `CE<n>` előfordulásról megmondja, van-e definíciója a
  termékben; a határeseteket a végrehajtó ember elé teszi. *Miért:* a 2.3 nyers számai (783 · 293 ·
  167 · …) egy része a termék saját kódja vagy nem is azonosító — kézi besorolásuk előre nem
  éri meg, a szabály viszont egyértelmű.
- **`L17-D115` — a `CE` kódok a 9. téma új lépés-sorához igazodnak, és a definíciójuk a termékbe
  kerül** (`Q2`). A `ci-run-review-merge.sh` a `L17-D100` után négy fő lépésből és néhány
  előkészítő lépésből áll; ezek kódja és rövid leírása egy táblában a `centralized-ci.md`-ben és a
  script fejlécében él (a termék saját kódjai, mint a `QF1`). A már nem létező lépések kódja
  (`CE3`, `CE5` mai alakja, `CE10`, `CE11` a régi tartalommal) kikerül; ahol más termék-fájl
  hivatkozik rájuk, a lépés neve vagy az új kód áll. *Miért:* a régi `CE0`–`CE15` a `list15`
  tervét írta le, és a 9. téma úgyis átszámozza; definíció nélkül hagyni a kódot a 0.1 hibája.
- **`L17-D116` — legyen visszaesés elleni kapu és meta-prompt szabály** (`Q3`). Új
  repó-karbantartó script (a név a végrehajtáskor, pl. `product-text-check.py`), a
  `docs-tree-check.py` mintájára: a 0.1 termék-fájljaiban FAIL, ha `list<NN>`, `improve-list`,
  `meta-improve-prompts`, `L<NN>-D<nn>`, `7/<betű>` (szóhatárral, hogy ne fogja a `24/7`-et) vagy a
  `próz` / `prose` szótő szerepel; kis, indokolt kivétel-lista (fájl + minta + indok). A
  meta-prompt „Bármit is módosítasz" listája új ponttal hivatkozik rá. *Miért:* a `P7`/`P8`
  söprése ~480 + ~110 helyet ír át; kapu nélkül a következő kör első új bekezdése visszahozza.
- **`L17-D117` — a `10.2.1` a harmadik oszlopot opcionálisként mutatja** (`Q4`). **Mérve:** a kapu
  a Fordított lefedettség sorából csak az első két cellát olvassa (`analyze-gate-check.py:922-923`,
  `cells[0]` a `[P-…]`, `cells[1]` a forrás), a többit figyelmen kívül hagyja — egy `Indoklás`
  oszlop nem töri el. A `03a` sablonja kétoszlopos marad (új szabály nincs); a doksi megmondja,
  hogy egy harmadik, emberi olvasásra szánt oszlop megengedett, és a kapu nem olvassa. Az
  `L17-D67` új ellenőrzése is csak a második oszlopot nézi.
- **`L17-D118` — a quick-flow ciklus a PR nélküli ágon is kap deploy + dev-tesztet, a quick-flow
  skill bővítése nélkül** (`Q17`). A deploy és a dev-teszt az `as-merge-deploy-test` dolga
  (`L17-D60`), és a quick-flow ciklus is végigmegy a ciklusvégen (`QF24`). A dev-teszt kategóriái
  quick-flow ciklusban a `spec-plan.md` kategória-mezőjéből jönnek: a mai `QF23` mező (`**Post-merge
  test categories:**`, a `L17-D110` óta értelmét vesztett név) **két mezővé válik ugyanabban a
  sorban** — a validálás kategóriái (az `as-validate-quick-flow` olvassa, `L17-D96`) és a
  dev-teszt kategóriái (csak deploy-szekció mellett). A quick-flow skillben ez nettó nulla sor.
- **`L17-D119` — a quick-flow méretkeretének rendezése** (7/q). **Mérve:** a `list16` lezárásakor a
  telepített `as-quick-flow` **440 / 442 sor** volt (≤ 445); **újramérve 2026-10-01** (`install-helper`, claude): **443 / 443** — a tartalék **2 sor**. A 9. téma két dolgot tenne bele: az
  `as-validate-quick-flow` mutatóját (`L17-D96`) és a hibaleírás bemenetét (`L17-D106`). **Mi esik
  ki helyette:** (a) a mutató a 3. fázis mai, opcionális `reviewer`-lépését **váltja ki** (a
  `quick-flow.md:233` bekezdése és a `:261` ágens-sor) — nettó negatív; (b) a
  `validation-failure-input.md` blokkot a quick-flow **nem** emeli be (mint az `artifact-voice`-ot,
  7/q), helyette egy kétsoros szabály: *„ha a ciklusban `Nyitott` `failed-validation-NN.md` áll, az
  bemenet: a `spec-plan.md`-be / `tasks.md`-be vidd át, a státuszát `Bedolgozva`-ra írd"*; (c) a
  `QF23` mező a `L17-D118` szerint nettó nulla. A `P9` méri mindkét nyelven; a végleges keret: `L17-D149` (a `QT4` a 7/q elve szerint nem vágható).
- **`L17-D120` — a dev-teszt bukása is `failed-validation-NN.md`-t ír** (a `L17-D72` pontosítása): a
  `test-report/dev-test/` alá, a `L17-D106` formájával — mi bukott, a deploy naplója, melyik fázis
  lehet a hibás (kód · terv · környezet) —, és a `L17-D113` szerint a konzol kiírja a folytató
  promptot. A `L17-D72` 1–4. lépése (bizonyíték, visszaállítás, verzió-visszaállítás, értesítés)
  változatlan; az 5. lépés („a felhasználó dönti el, hova megy vissza") a leíráson keresztül megy.
- **`L17-D121` — a csomag-sorrend: a közös validálási blokkok kiemelése (`P10a`) közvetlenül a `P1`
  után**, minden más előtt (6.0 5. pont). A `L17-D98` tiszta áthelyezést és előtte–utána
  összevetést ír elő, ehhez a még változatlan `07` kell; a `P3` (validálási riport) és a `P10b`
  már a blokkokat szerkeszti. A `P10` ezért `P10a` + `P10b` lett.

- **`L17-D122` — a CI-ben javító ágens biztonsága** (a Felhasználó döntése az átnézéskor). (a) **A
  javító hurok csak a repó saját ágairól nyitott PR-en fut**; forkból nyitott PR-en a review és a
  tesztek futnak, javítás nélkül (a forkos PR pipeline-ja amúgy is titkok nélkül fut). (b) **A CI
  tokenje a lehető legszűkebb:** írás csak a PR ágára (`contents: write`) és a pipára
  (`statuses: write`); a pipeline-fájlokat a `L17-D84` is tiltja. (c) **A doksi ajánlja, hogy a CI
  ágens bezárt, eldobható környezetben fusson** (konténer vagy hasonló homokozó), ahol a
  munkaterületen kívül másban nem tehet kárt: nincs hozzáférése a futtató gép más részeihez, a
  hálózata csak a szükséges végpontokra (a git-szolgáltató, az ágens API-ja, a Sonar, a
  teszt-környezet) nyílik, és a futás végén megsemmisül. (d) **A doksi kimondja a maradék
  kockázatot:** a CI-ben futó ágens látja a titkait, és a PR tartalma utasítást csempészhet neki
  (prompt-injekció) — ezért a hurok megbízható közreműködőkkel dolgozó repóba ajánlott.

### 3.11 A jegyzet pontjai (10. téma, a Felhasználó döntései, 2026-10-01)

- **`L17-D123` — ha a fő branch előrébb jár, a fázis-skill megáll, és felajánlja a
  szinkronizálást** (a megvalósítás scripttel: `L17-D149`). A közös `context-check` blokk új szabálya (minden fázis-skill és a quick-flow
  beemeli): a belépő kapunál `git fetch`, majd ha a `origin/<fő branch>` olyan commitot hordoz,
  amely a ciklus ágában nincs (`git log HEAD..origin/<fő branch>` nem üres) → **STOP**, és a
  kiírás: *„A fő branch előrébb jár, mint a ciklus ága (N commit). Ajánlott a szinkronizálás:"* +
  a **kimásolható parancs** (`/as-synchronize-cycle input: @specs/cycle-NN-…`) + az **ajánlat, hogy
  a skill maga hívja meg** (igen esetén, ahol a platform engedi; különben a parancs marad). **Nem
  vonatkozik:** az `as-synchronize-cycle`-ra (ő oldja fel), a ciklusvégre (`09c`,
  `as-merge-deploy-test` — maguk hozzák be a `main`-t), a CI-ben futó validálásra (a `main` épp
  előtte jött be), a `00`/`01`-re (a preflight méri), a cikluson kívüli segédparancsokra
  (`brainstorm`, `report-bug`, `export-doc`, `run-tests`); az `as-cycle-status` nem áll meg, csak
  kiírja. **Hálózati hibánál** (a `fetch` nem megy) figyelmeztet és továbbmegy; No-VCS-ben nincs
  ellenőrzés. A szöveg a `lang/<L>/context-check.md` horgonyában. Ehhez az `as-synchronize-cycle`
  új ága kell (`L17-D128`).
- **`L17-D124` — „ha csak `Must fix` van, nincs kérdés" — kimondva** (a jegyzet 3. pontja; a
  `L17-D23` következménye, de eddig nem állt szó szerint). **Az analyze-ban** (`05`) és a quick-flow
  `analyzer`-lépésében: ha egy iterációban csak `Must fix` tétel van, a javítás kérdés nélkül
  azonnal indul. **Mindkét validáló skillben** (`as-validate`, `as-validate-quick-flow` — a
  `shared/validate-loop.md`-ben): a `Must fix` javítása sosem kérdez; kérdés csak a `L17-D81`
  eseteinél van. **Kivétel mindkét helyen:** a két javítás után is visszajövő `Must fix` — az
  analyze-ban „döntésed kell" (`L17-D47`), a validálásban megállás (`L17-D81` 6.).
- **`L17-D125` — a tesztet mindig az implementálás logikája írja.** A teszteket a `03b` tervezi és
  a `06` írja (`[RED]` / `[GREEN]`). A validálás maga **nem ír tesztet**: a javító körben is az
  `implement-fixer` (a `06` fix-módja) írja — ez implementálás, csak a hurok hívja. Amit így írhat
  vagy javíthat: amit a terv előír (`TS-NN`, a Spec-lefedettség egy sora, egy `DoD-NN`), vagy ami a
  ciklus saját módosítását védi (egy review-tétel: „erre az ágra nincs teszt"). **Ha egy teszt
  olyan követelményhez kellene, ami se a spec-ben, se a tervben nincs**, nem íródik meg:
  `failed-validation-NN.md`, és vissza a `02`-be vagy a `03b`-be. A `test-reviewer` ezt a határt is
  nézi. Pontosítja: `L17-D83`.

### 3.12 A két segédparancs felülvizsgálata (11. téma, az ágens javaslatai a Felhasználó kérésére, 2026-10-01)

> A 2.16 mérése alapján. A `P0` végső átnézésénél felülbírálhatók. A felülvizsgálat statikus volt;
> a két skill futtatása a `P9` próbaprojektjében.

- **`L17-D126` — közös újranyitási szabály a tervezési fázisokban.** Új közös blokk (munkacím
  `shared/reopen-on-input.md`), a `02`, `03a`, `03b`, `04` (és a `06`) beemeli: ha a fázis
  dokumentuma már kész státuszú, **de** a ciklusban nyitott bemenet áll — `bugfix-XX/bug-report.md`
  `Rögzítve` státusszal, vagy `failed-validation-NN.md` `Nyitott` státusszal —, a fázis **nem áll
  meg**, hanem újranyitja a saját dokumentumát (`Piszkozat`), bedolgozza a bemenetet, a bemenet
  státuszát átírja, és a szokásos jóváhagyással, záró committal lezár. Bemenet nélkül a mai STOP
  marad (`02-write-spec.md:363`, `04-write-tasks.md:314`). Ez adja a szinkronizálás B ágának és a
  `L17-D107`-nek a hiányzó útját; a `L17-D106` `validation-failure-input.md` blokkja és a
  `bugfix-input.md` erre épül.
- **`L17-D127` — a quick-flow olvassa a hibajegyet is.** A `L17-D119` kétsoros szabálya
  általánosodik: *„ha a ciklusban `Rögzítve` hibajegy (`bugfix-XX/`) vagy `Nyitott` hibaleírás
  (`failed-validation-NN.md`) áll, az bemenet: a `spec-plan.md`-be / `tasks.md`-be vidd át, és a
  státuszát írd át."* Nettó nulla sor a `L17-D119` keretéhez képest.
- **`L17-D128` — az `as-synchronize-cycle` új ága és a javított A/5.** **C ág — a fő branch előrébb
  jár** (jelölő és hibajegy nélkül, a `L17-D123` hívja): az A/2–A/3 lépései (a változások listája,
  a behozás: ha az ág nincs push-olva → `rebase`, ha push-olva van / PR van rá → `merge` — a mai `BR1` szabály szövegesen; ütközésnél STOP), jelölő-törlés nélkül. **Az átadás** (A és C ágon
  is) a ciklus helyzetétől függ: ha a ciklus már túl van az `05`-ön → `05` (a terv a régi alapon
  készült); ha még a tervezésben van → a soron következő fázis; **quick-flow ciklusnál** → a
  quick-flow folytatása ott, ahol tartott (a végén az `as-validate-quick-flow` úgyis a friss alapon
  fut). Az A/5 mai „mindig az `05`" mondata erre változik.
- **`L17-D129` — a két skill hivatkozásai a `list17` után:** a `Validált alap` → `Elemzett állapot`
  (az `as-synchronize-cycle` A/5-e — a `L17-D44` olvasó-listájából kimaradt); a `09` / `05`–`09`
  hivatkozások a `09a` / `09c` / `as-merge-deploy-test` nevekre; az `as-report-bug` irányító
  táblája a 9. téma fázisaira; a két skill `L16-D…` hivatkozásai a `P7` söprésében.
- **`L17-D130` — a bedrótozott ágnevek helyett a `conventions.md` `<field:f_branch_naming>`:** az
  `as-synchronize-cycle` A/1-e és az `as-report-bug` Ág 2 / 5. lépése (`git switch -c
  feature/<név>`).

**Dokumentáció (3.11–3.12):**

| oldal (hu + en) | mi változik |
|---|---|
| `full-flow.md` · `alespec-sdlc.md` | a fázis megáll, ha a fő branch előrébb jár, és felajánlja a szinkronizálást (`L17-D123`); az újranyitás útja egy hibajegy vagy hibaleírás után (`L17-D126`) |
| `skills-and-agents.md` | az `as-synchronize-cycle` C ága; az átadás a ciklus helyzete szerint (`L17-D128`) |
| `self-healing-loops.md` 4.4 · 4.5 | „ha csak `Must fix` van, nincs kérdés" (`L17-D124`); a tesztet az implementálás logikája írja, a határral (`L17-D125`) |
| `lightweight-flow.md` | a quick-flow a hibajegyet és a hibaleírást is bemenetként olvassa (`L17-D127`) |

**Dokumentáció (3.10):**

| oldal (hu + en) | mi változik |
|---|---|
| `centralized-ci.md` | a lépés-kódok táblája (`L17-D115`); **a CI ágens biztonsága** (`L17-D122`): a hurok csak saját ágú PR-en, a token jogai, az ajánlott bezárt, eldobható futtató környezet, a maradék kockázat (titkok, prompt-injekció) |
| `cycle-artifacts.md` 10.2.1 | az opcionális harmadik oszlop (`L17-D117`) |
| `lightweight-flow.md` | a `spec-plan.md` két kategória-mezője; a quick-flow ciklus a PR nélküli ágon deploy + dev-teszttel (`L17-D118`) |
| `alespec-sdlc.md` · `full-flow.md` | a dev-teszt bukása `failed-validation-NN.md`-t ír (`L17-D120`) |

### 3.13 Az önhordósági átnézés javításai (az ágens döntései, 2026-10-01)

> Egy független, a beszélgetést nem ismerő ellenőrzés találta meg az ellentmondásokat; a
> javítások az ágens javaslatai, a `P0`-nál felülbírálhatók. **A `L17-D132` egy korábban
> elfogadott döntést (`L17-D110` (b)) ír felül — a `P0`-nál külön jóváhagyandó.**

- **`L17-D131` — a validáló skill két hívói paramétere, és hol él a többi CI-eltérés.** A skill
  paraméterei: (1) **a kör mappája** (alap `test-report/validate/`, `L17-D101`); (2) **javíthat-e**
  (alap: igen) — forkból nyitott PR-en a script „nem"-et ad (`L17-D122` (a)): ilyenkor a kör a
  diagnózisig fut, bukásnál javítás nélkül `failed-validation-NN.md`-vel áll meg. **A script
  keretében, a skillen kívül él:** a kihagyás döntése (`L17-D132`), a `ds22` kapu a PR-kör végén
  (`L17-D112`), a pipa, a komment, az értesítés, a beolvasztás. A `L17-D123` fő branch-ellenőrzése a
  CI-ben külön kivétel nélkül is teljesül, mert a `main` épp előtte jött be (`CE4`).
- **`L17-D132` — a PR-kör kihagyása: vagy a teljes `as-validate` fut, vagy semmi** (a feltétel
  és a merge-kapu pontosítva: `L17-D147`) (felülírja a
  `L17-D110` (b)-t). Ha a `main` nem ment előre, **és** a helyi `07` PASS-a ugyanarra a commitra
  szól (a `validate/` utolsó körének `results.json` `commit` mezője ↔ a PR head-je a `main`
  behozása előtt), a script az `as-validate`-et **nem hívja**: `pr-validate/skipped.md`-be írja a
  bizonyítékot (melyik helyi kör, melyik commit, a `main` SHA-ja), és a pipa kikerül. Különben a
  teljes `as-validate` fut. **A `Post-merge tests: no` lehetőség megszűnik** — egy tesztek nélküli
  PASS a „PASS csak teljes körből" szabállyal (`L17-D93`) ütközne. A mező: **`Skip PR validation if
  unchanged: yes | no`** (a mai `Skip post-merge tests if master unchanged` helyett; a `Post-merge
  tests` mező megszűnik). *Miért:* a kihagyás feltétele mellett a CI pontosan azt nézné újra, amit
  a helyi `07` már átnézett — sem a review, sem a teszt nem ad új információt (`L17-D90`).
- **`L17-D133` — a `09c` átszámozása `09b`-re** (`L17-D100`): `09c-merge.md` → `09b-merge.md`
  (hu + en), a skill neve (`as-merge`) változatlan; a PR-es ág: `09a` → `09b`. A telepítő, a
  `descriptions.json`, a doksi és a `09a` `next:` mezője ennek megfelelően. **A lista többi helyén a `09c` a mai fájlnevet jelöli.**
- **`L17-D134` — a `failed-validation-NN.md` neve, számozása, lezárása** (`L17-D106`). **Név:**
  `failed-validation-NN.md` (végleges). **Számozás:** mappánként folyamatos (`validate/`,
  `pr-validate/`, `dev-test/`), a sorszám nem hasznosul újra. **Lezárás:** a `Lezárva` státuszt
  **annak az ellenőrzésnek a következő zöld futása** írja, amelyik a leírást létrehozta — `validate/`
  → a következő PASS-os `07`; `pr-validate/` → a következő zöld PR-kör; `dev-test/` → a következő
  zöld dev-teszt; a `ds22` bukásából született leírás → a következő PR-kör zöld `ds22`-je (amely
  ilyenkor javítás nélkül is lefut, `L17-D112`). Ha a
  zöld futás helyett újra bukás jön, a régi leírás `Bedolgozva` marad, és új sorszámú leírás
  készül, amely a régire hivatkozik.
- **`L17-D135` — a review-tételek azonosítói a három címkéhez** (`L17-D46` halasztása): `MF-NN`
  (`Must fix`) · `SG-NN` (`Suggested`) · `NH-NN` (`Nice to have`). A `review-fixer` mindhármat
  fogadja. **A `contract-guard.py` 4. ellenőrzése** ma a `- [ ] **MF-NN**` sorok eltűnését nézi; a
  `L17-D56` óta a review-riportban nincs pipa, ezért az ellenőrzés átíródik: a kör review-jának
  `MF-NN` azonosítói ↔ a kör „Megállapítások" táblája (`L17-D50`) — egy `MF-NN` nem tűnhet el
  javítás nélkül.
- **Dokumentáció (3.13):** `conventions.md` — a `Skip PR validation if unchanged` mező, a `Post-merge
  tests` megszűnése (`L17-D132`); `centralized-ci.md` — a kihagyás feltétele és a
  `pr-validate/skipped.md`, a forkos PR „javíthat-e: nem" futása (`L17-D131`, `D132`), a `09a` →
  `09b` sor (`L17-D133`); `cycle-artifacts.md` — `pr-validate/skipped.md`, a `failed-validation-NN.md`
  mappánkénti számozása és lezárása (`L17-D134`); `quality-gates.md` — a review-azonosítók (`L17-D135`).
- **`L17-D136` — a „támogató" jelölés alakja a Fordított lefedettségben** (`L17-D67` halasztása): a
  második oszlopban `támogató — <a támogatott DoD-NN, vagy egy mondatos indok>`. A kapu ezt
  forrásnak fogadja el; a riport egyesített lefedettségi táblájának „Támogató plan-szekciók"
  blokkja (`L17-D36`) ezekből a sorokból generálódik; a `10.2.1` doksi-szakasz ezt az alakot
  mutatja.

### 3.14 A kód-terv és a teszt-terv határa (12. téma)

- **`L17-D137` — a `03a` semmit nem kérdez és nem ír teszt ügyben; minden teszttel kapcsolatos
  egyeztetés a `03b`-ben van** (a Felhasználó döntése, 2026-10-01). A `03a` kimenete a kód-terv:
  koordináták, tervezett módosítások, konfiguráció, séma, scope-kapu. Teszt-stratégia, mock-szint,
  teszt-infrastruktúra, teszt-recept, teszt-eszköz, tesztfájl, teszt-user, teszt-parancs: mind a
  `03b`-é.
- **`L17-D138` — a hét pont áthelyezése** (az ágens javaslata, 2.17 szerint; a `P0`-nál
  felülbírálható):
  1. az **E2E teszt-stratégia kérdés a `03b` kötelező első kérdése** lesz (a `03b` első új `Knn`-je,
     a mai `K01` tartalmával: infrastruktúra-átvizsgálás, `test-conventions.md`, konténerizálás, a
     három mock-szint ajánlással); a `03b` `K01`-re épülő mondatai erre a saját kérdésére mutatnak.
     **Futó ciklusnál**, ahol a `03a` már lezárt egy E2E-`K01`-et, a `03b` azt használja, nem kérdez
     újra;
  2. a `test-conventions.md` beolvasása és a recept-kérdések a `03a`-ból kikerülnek (a `03b`
     megvan rájuk);
  3. a spec „túlnyúló" tartalmából a `03a` csak a kód-oldali adatot emeli be (URL, image,
     build-/deploy-parancs, fájl, `.env`) a kód-szekciókba; a teszt-eszköz, a tesztfájl és a
     mock-szint a `03b`-é, amely a spec-et maga olvassa — a `03a` erről nem kérdez;
  4. a tesztkörnyezet-konténerizáció megállási szabálya a `03b`-be kerül;
  5. a DI override kérdés és a `quality-check-plan-code.md` teszt-pontjai a
     `quality-check-plan-test.md`-be kerülnek; a kód-oldali pontok szövegéből a „teszt" kikerül
     (a 6. sor: API-user; a 7. sor: build, deploy, indítás); a `03b` a DI-varratot új `[P-…]`
     sorként veheti fel (a `03b` meglévő joga, `03b:81`);
  6. a `Konfiguráció-életút` `Unit/integrációs teszt` oszlopát a `03a` `→ 03b` jelöléssel hagyja; a
     `--plan-code-only` kapu ezt elfogadja, a teljes (`--plan-only`) kapu kitöltve követeli;
  7. a `spec-artifact-transfer.md` a `03a`-ban a teszt-forgatókönyvekre nem vonatkozik — a blokk
     egy mondattal mondja ki, hogy a teszt-forgatókönyvek átvitele a `03b`-é (a `03b` és a
     `plan-fixer` változatlanul alkalmazza).

  A `<sec:test_api_users>` a `03a`-ban marad mint koordináta (amit a fejlesztés is használ, a
  `03a` a meglévő forrásokból tölti, kérdezés nélkül); csak teszthez szükséges usert a `03b` vesz
  fel.
- **`L17-D139` — a másik útra (7/o) és a doksira.** A quick-flow-ban a spec és a terv egy
  dokumentum (`spec-plan.md`), egy fázisban — itt nincs határ, nincs teendő. A doksi (`full-flow.md`
  4.2 / `:184`, `skills-and-agents.md`, `cycle-artifacts.md` `plan-questions.md`) a `03a` → `03b`
  munkamegosztást így írja le: a `03a` kérdései a kódról szólnak, az E2E teszt-stratégia a `03b`
  első kérdése.

**Dokumentáció (3.14):**

| oldal (hu + en) | mi változik |
|---|---|
| `full-flow.md` 4.2 (`:184`) | az E2E-stratégia a `03b` első kérdése; a `03a` teszt ügyben nem kérdez |
| `skills-and-agents.md` | a `03a` / `03b` sor: ki mit kérdez |
| `cycle-artifacts.md` | a `plan-questions.md` közös, a teszt-kérdések a `03b`-től jönnek |

### 3.15 A tervezési fázisok írási határa (13. téma)

- **`L17-D140` — a tervezési fázisok a ciklus mappáján kívül SEMMIT nem írnak** (a Felhasználó
  döntése, 2026-10-01). Érintett: a `02`, `03a`, `03b`, `04`, a `05` javító ágensei (`spec-fixer`,
  `plan-fixer`, `tasks-fixer`), és a quick-flow 1–2. fázisa (`spec-plan.md`, `tasks.md`). Írhatnak:
  a `specs/cycle-NN-<cycle-name>/` mappán belül bármit, ami a fázisuk dolga. Nem írhatnak: forrást,
  konfigurációt, template-et, scriptet, `conventions.md`-t, `test-conventions.md`-t,
  `docs-generated/`-et, roadmapot, más ciklus mappáját — **akkor sem, ha a Felhasználó kifejezetten
  kéri**: a kérés a tervbe kerül (`L17-D141`), a végrehajtás a `06` dolga. (A `conventions.md`
  változása ma is így megy: a plan tervezi, egy `[GREEN]` task hajtja végre — `GC1`.)
- **`L17-D141` — a kérés fordítása: tervezés közben a fejlesztői nyelvű kérés tervbe kerül**
  (a `L17-D14` párja a termékben). Ha a Felhasználó tervezés közben egy fájl módosítását kéri
  („írjuk át a template-et is", „az OpenShift-konfigban is legyen debug"), a fázis **a saját
  dokumentumába írja**: a `02` viselkedésként / elfogadási feltételként (ha a kérés viselkedést
  változtat), a `03a` egy `[P-…]` `Tervezett módosítások` bejegyzésként, a konkrét tartalommal (mit,
  melyik fájlban, mire), a `04` taskként. A válaszban kimondja: *„A `<fájl>` módosítását a tervbe
  írtam (`[P-…]`); a fájlhoz most nem nyúlok — a `06` hajtja végre."* Ha nem egyértelmű, hogy a
  kérés a ciklus része-e, kérdez.
- **`L17-D142` — gépi őr: a fázis lezárása előtt script ellenőrzi az írási határt** (a hatóköre
  pontosítva: `L17-D146`; a roadmap kivételei: `L17-D145`). Új script
  (munkacím `write-scope-check.py`): a ciklus mappáján kívüli **minden** változást listázza — a
  munkafa commitolatlan módosításait **és** az előző fázis-záró commit óta keletkezett commitokat.
  A tervezési fázis a commit előtt futtatja (`L17-D146`); ha talál ilyet → **STOP**, a fázis nem commitol, és
  megkérdezi a Felhasználót fájlonként: *„ez a te saját módosításod (marad), vagy az enyém
  (visszaállítom)?"* — automatikusan nem állít vissza, mert a munkafában a Felhasználó saját munkája
  is lehet. A script a lemezről dolgozik (git), tehát a `/clear` után is működik. **A `05` hurka**
  minden javító ágens után futtatja (ugyanazzal a határral). **Ugyanez a script a validálás javító
  körének írás-hatókör kapuja** (`L17-D84`) — más engedélyezett halmazzal (a ciklus kódja és
  tesztjei is); egy eszköz, két hatókör.
- **`L17-D143` — a szabály szövege egy közös blokkban**, munkacím `shared/write-boundary.md`: a
  `L17-D140` határa, a `L17-D141` fordítása és a `L17-D142` ellenőrzés hívása. A `02`, `03a`, `03b`,
  `04` és a három fixer beemeli; a scriptet **ez a blokk** hívja a fázis-záró commit előtt (nem a `phase-commit.md`, `L17-D146`). **A quick-flow** nem emeli be
  a blokkot (7/q, `L17-D119`): a mai `:71` mondata bővül („…a ciklus mappáján kívül semmit nem írsz,
  a kérés a `spec-plan.md` technikai vázlatába kerül"), nettó nulla sor; a script hívása a
  záró commit-lépésébe kerül, ha a méret engedi — különben a `P9` méréséig kimondott hiányként.
- **`L17-D144` — a doksi kimondja**: a tervezési fázisok csak a ciklus mappáját írják; egy
  „írjuk át" kérés tervezés közben a tervbe kerül, a `06` hajtja végre; a fázis lezárásakor script
  ellenőrzi. Oldalak: `full-flow.md` (a tervezési fázisok leírása), `skills-and-agents.md`,
  `quality-gates.md` (az új kapu), `lightweight-flow.md` (a quick-flow 1–2. fázisa).

**Dokumentáció (3.15):**

| oldal (hu + en) | mi változik |
|---|---|
| `full-flow.md` | a tervezési fázisok írási határa és a kérés fordítása (`L17-D140`, `D141`) |
| `quality-gates.md` | a `write-scope-check.py`: mit mér, ki futtatja, mi történik bukáskor (`L17-D142`) |
| `skills-and-agents.md` | a `02`–`04` és a fixerek sora |
| `lightweight-flow.md` | a quick-flow 1–2. fázisa ugyanígy |

### 3.16 A második teljes átnézés javításai (az ágens döntései, 2026-10-01)

> Egy második, a korábbi változatokat sem ismerő független átnézés hat súlyos hibát talált a 9. és
> a 13. téma friss döntéseiben — mind hamis megállást vagy soha nem teljesülő feltételt adott
> volna a mai terméken. A javítások az ágens javaslatai, a `P0`-nál felülbírálhatók.

- **`L17-D145` — a `L17-D140` két kimondott kivétele: a roadmap két sora.** A `02` ma is a
  `specs/roadmap.md`-be írja az ideiglenes szerkezetek `TMP-NN` kivezetési sorát, a fázis-záró
  commitjában (`02-write-spec.md:231`, `:380`; a `TMP4` kapu méri, `analyze-gate-check.py:469`); a
  quick-flow 1. fázisa a ciklus roadmap-sorát írja (`quick-flow.md:111`, `QF6`). Ez a két írás
  **megengedett** — csak ez a két fázis, csak a `specs/roadmap.md`, csak a saját ciklusa sora. A
  `write-scope-check.py` engedélyezett halmaza fázisonként adható meg.
- **`L17-D146` — a `L17-D142` hatóköre pontosítva; a scriptnek két módja van.** **Tervezési mód**
  (commit-tartomány, (a)–(c) lent) és **validálási mód** (`L17-D84`: pillanatkép a javítás előtt,
  összevetés utána — a javító kör változásait nézi, a fenti commit-logika nélkül). (a) **A tervezési
  módot a tervezési fázisok hívják**: a `write-boundary.md` blokk a fázis-záró commit **előtt** —
  nem a közös `phase-commit.md`,
  amelyet a `07` és a `manual-test-plan` is beemel (ott a `06` kódcommitjai miatt hamis STOP lenne).
  (b) **Csak a fázis saját változásait nézi:** a commitolatlan munkafát, és a ciklus ágának saját,
  nem-merge commitjait az előző fázis-záró commit óta (`git log --no-merges
  origin/<fő branch>..HEAD`), így a szinkronizáláskor behozott `main`-commitok nem számítanak. (c)
  **Az előző fázis-záró commitot az üzenet tagje alapján keresi** (`cycle-NN: <fázis-tag>`), nem
  SHA szerint — egy rebase után is megtalálja.
- **`L17-D147` — a PR-kör kihagyásának javított feltétele és a merge-kapu** (a `L17-D132`
  pontosítása). **A feltétel:** a helyi `07` PASS-ának commitja (a `validate/` utolsó körének
  `results.json` `commit` mezője) (a) már tartalmazza a mostani fő branch-et (`git merge-base
  --is-ancestor origin/<fő branch> <commit>`), és (b) azóta **nincs kódváltozás** (`git diff --quiet
  <commit> HEAD -- . ':(exclude)specs/' ':(exclude)docs-generated/'`) — a `07` riport-commitja, a
  `08` doc-sync és a `09a` így nem rontja el. **A merge-kapu kihagyáskor** a `pr-validate/skipped.md`
  mutatóján át a `validate/` utolsó körének táblájából veszi a „nincs nyitott `Must fix`" tényt
  (a `L17-D59` kiegészítése).
- **`L17-D148` — a riport és a bukás-számláló helye, mappánként.** Mindkét validáló skill a
  `test-report/<mappa>/` alá írja a riportot és a számlálót (a körök `round-NN/` almappái mellé): `test-report/<mappa>/validation-report.md` és
  `test-report/<mappa>/failure-counter.json` (`<mappa>` = `validate` vagy `pr-validate`); a körök
  számozása mappánként külön fut, a helyi és a CI-kör nem keveredik. A helyi riport a mai
  `test-report/validation-report.md`-ből a `validate/` alá kerül. **Az olvasók (mérve, a `P10b`
  elején `grep`-pel újramérendő):** `07`, `08-doc-sync`, `09-review-and-merge`, `09c`,
  `manual-test-plan`, `implement-fixer`, `reviewer`, `test-runner` (+ a gemini JSON-ok),
  `fix-mode-implement`, `cycle-status.py`, `round-log.py`, `validate-gate-check.py`,
  `report-gate-check.py`, `analyze-gate-check.py`, `install-helper.py`, `lang/*/00-init-project.md`,
  `lang/*/descriptions.json`; a doksiban `self-healing-loops`, `quality-gates`, `skills-and-agents`,
  `process-diagram`, `cycle-artifacts`. A
  `L17-D52` halasztott neve így eldőlt. **A `failure-counter.py`** a korlátokat paraméterként kapja
  (a validálásban három javítási kísérlet, `L17-D93`); az `05` saját használata (saját fájl az
  `analyze/` alatt, a saját szabályával) változatlan.
- **`L17-D149` — a quick-flow méretkerete, újraszámolva** (a `L17-D119` pontosítása). A fő branch
  ellenőrzése (`L17-D123`) **script lesz** (munkacím `main-ahead-check.py`): kiírja a tényt és a
  kimásolható parancsot; a `context-check` blokkba csak két sor kerül (*„futtasd `--skill <a skill
  neve>`-vel; ha `exit 1`, állj meg, írd ki a kimenetét, és ajánld fel a szinkronizálás
  meghívását"*). **A kivételeket a script ismeri** a `--skill` paraméterből (a `L17-D123` teljes
  listája: szinkronizálás, ciklusvég, `00`/`01`, a cikluson kívüli segédparancsok, a CI-futás; a
  `cycle-status`-nál csak figyelmeztet, `exit 0`). **A keret** (telepített sorok, mért alap 443 /
  443; a `QT`-csomag a 7/q elve szerint **nem vágható**, ezért a `QT4` marad):

  | tétel | sor |
  |---|---|
  | `L17-D123` (a `context-check` két sora, `INCLUDE`-dal) | +2 |
  | `L17-D124` (csak `Must fix` → nincs kérdés — a meglévő `analyzer`-sorba olvasztva) | 0 |
  | `L17-D119` / `D127` (a bemeneti szabály: hibajegy, hibaleírás — egy sorban) | +1 |
  | `L17-D143` (a meglévő `:71` mondat bővítése; a script hívása a meglévő commit-sorban) | 0 |
  | `L17-D118` (a `QF23` két mezője egy sorban) | 0 |
  | `L17-D96` (a mutató a `reviewer`-lépés helyett, `:233` + `:261`) | −2 |
  | **összesen** | **+1 → 444** |

  *(Egy korábbi változat a `QT4` kivételét tervezte −3 sorral; a `QT4` valójában egy sor
  (`quick-flow.md:172`), és a 7/q elve a `QT`-csomag vágását tiltja — elvetve.)*

  Minden quick-flow-t érintő csomag (`P10b`, `P12`, `P13`, `P15`) a saját lépése után **méri** a
  telepített méretet mindkét nyelven; 445 fölött a csomag nem zárható.
- **`L17-D150` — a csomagok közti függőségek javítva.** (a) A `failed-validation-NN.md` sablonja és
  a `Nyitott` / `Bedolgozva` / `Lezárva` státusz-kulcsok a **`P13`**-ba kerülnek (az újranyitási
  blokkal együtt, amely rájuk épül); a `P10b` már használja őket. (b) A quick-flow bemeneti szabálya
  (`L17-D119` / `D127`) a **`P10b`**-be kerül (ott születik a quick-flow validálás-mutatója). (c) A
  `P3` „a `09c` merge-kapuja a `pr-validate/`-ből" tétele a `P10b`-be kerül. (d) A `P10b` végén
  söprő tétel: **`09c` → `09b` minden hivatkozásban** (a `P2` / `P13` még a régi nevet írja).

### 3.17 Végrehajtás közben eldöntve

- **`L17-D151` — a későbbi ciklusnak szóló tétel a ciklus mappájába kerül, nem a roadmapba** (`Q37`;
  az ágens döntése a végrehajtás közben, a `L17-D140` betűje szerint, a Felhasználó „ne állj meg"
  utasításával; felülbírálható). A közös `input-from-prev.md` 5. szabálya erre változik: a
  tervezési fázis a **saját ciklusa mappájába** írja egy átadó fájlba (munkacím
  `later-cycles-input.md`: a tétel, melyik ciklusnak szól — meglévő vagy új —, és miért), a
  roadmaphoz nem nyúl. Az **`01-add-cycles`** a roadmap karbantartásakor minden ciklus átadó
  fájlját beolvassa, a tételeket felajánlja a megfelelő ciklusba, és a bedolgozott tételt
  megjelöli. A `write-scope-check.py` engedélyezett halmaza így nem bővül.

- **`L17-D152` — a PR-kör bizonyítéka a futás végén, leállításkor és időkorlátnál kerül fel** (`Q38`;
  az ágens döntése végrehajtás közben, felülbírálható). A `L17-D111` körönkénti pusht írt elő, de a
  validáló skill a hurok alatt nem commitol, csak a végén egyszer (a `07` commit-szabálya), és a
  körönkénti commit a helyi futást is megváltoztatná. A script a futás végén push-ol, és a job
  leállításakor, valamint az időkorlát elérésekor is (jelzéskezelővel). **A maradék rés,** amelyet a
  doksi kimond: a futtató gép váratlan leállásakor a félbemaradt kör bizonyítéka elveszhet. A
  `L17-D111` „körönként commit + push" része erre változik.
- **`L17-D153` — a telepítő eltávolítja a megszűnt skillek mappáit** (`Q39`; az ágens döntése). A
  `install-helper.py` egy kimondott listát kap a megszűnt skillekről (`as-review` / `09b-review`,
  a régi `09c-merge`, az `as-review-and-merge`, amit a `P4` nevez át), és frissítéskor
  (`--force`) törli a célprojekt platform-mappájából, naplósorral. Más, nem a keret által telepített
  mappához nem nyúl. A `P4`-ben készül, mert az is skillt nevez át.

---

## 4. Elvetett alternatívák — audit-nyom

| alternatíva | miért nem |
|---|---|
| Az analyze egyetlen listája a riportban, `analyze-task.md` nélkül (5.) | A Felhasználó a riport pipáját a döntésre, a task-listát a munkára szánja (`L17-D17`, `D27`). |
| Az állapot csak a task-listában, a riport pipa nélkül (5.) | A pipa a döntést mutatja, az is kell (`L17-D26`). |
| „Iteráció" a validálási riportban is (7.) | A `validate/round-NN/` mappanévvel nem egyezne; a „kör" a validálásban marad (`L17-D49`). |
| Minimális szószám a tételek szövegén (5.) | Durva mérés; a `fájl:sor`, a kód-tilalom és az utólagos azonosító tilalma elég (`L17-D43`). |
| A `post-merge/` átnevezése `pr-post-merge/`-ra (7.) | Tárgytalan: a `post-merge/` mappa a 9. téma után megszűnik (`L17-D109`, `D110`). |
| Külön `as-deploy-test` skill a merge után, verzió szerinti bizonyítékkal (8.) | PR nélkül a dev-teszt a ciklus része, a merge előtt, a ciklus mappájában (`L17-D60`–`D62`). |
| Deploy a merge után (8.) | Bukásnál a kód már a `main`-ben lenne, visszaút nélkül (`L17-D61`). |
| Deploy-lépés a PR-es izolált ágon (`09c`) (8.) | A Felhasználó döntése: a PR-es ág a központosított mintát követi (`L17-D73`). |
| Átmeneti, WARN-os elfogadás a régi riportra futó ciklusban (5.) | A Felhasználó döntése: nem foglalkozunk vele. |
| A PR körének hurka a `07` változatlan korlátaival (3 / 5 / 5), ahogy a `L15-D12` ígérte (9.) | A Felhasználó döntése: három kör, utána ember (`L17-D76`). |
| Eszköz-szintű őr (a platform hookja, pl. Claude Code `PreToolUse` a `Write`/`Edit` hívásokra) (13.) | Platformfüggő (a keret öt platformra telepít); a lemezről mérő, platformfüggetlen script (`L17-D142`) mindenhol fut. Egy későbbi kör opcionális kiegészítésként felveheti. |
| Automatikus visszaállítás a mappán kívüli változásra (13.) | A munkafában a Felhasználó saját munkája is lehet; fájlonként kérdez (`L17-D142`). |
| Külön `fix-tasks.md` az ember indította javításhoz (9., `Q36`) | A `failed-validation-NN.md` fázistól független leírása ezt is lefedi (`L17-D106`). |
| A validálás visszaállítja a hibásnak vélt dokumentum státuszát (a mai eszkaláció) (9.) | A validálás nem tudhatja, melyik dokumentum hibás; a fogadó fázis nyitja újra a sajátját (`L17-D107`). |
| `Failure handling: notify` a PR körében (9.) | Az `as-validate` mindig hurokkal fut, helyben és a CI-ben azonosan (`L17-D108`). |
| A két jóváhagyás ellenőrzése a keretben (`conventions.md`-mezők + jóváhagyás-ellenőrző script a `CE8` előtt) (9.) | A Felhasználó döntése: csak ajánlás a doksiban; a beolvaszthatóság a szolgáltató policy-jéé (`L17-D103`). |
| A ciklus gazdájának külön jóváhagyása javító kör után (PR-komment / címke / megnevezett gazda) (9.) | A Felhasználó döntése: nincs modul-gazda szint; a gazdát komment és értesítés tájékoztatja (`L17-D87`, `D89`). |
| A javító kör munkalistája a `tasks.md` `review_fixes` / `post_merge_fixes` szekciójában (9.) | A `tasks.md` szerződés, a javító kör nem írhatja (`L17-D84`). |
| Jira-integráció ebben a körben (9.) | A Felhasználó döntése: egy későbbi kör (`L17-D88`). |
| A `09b` megtartása a quick-flow ciklusok PR-review-jára (9.) | A Felhasználó döntése: a quick-flow ciklusok is kapnak validálást, javító hurokkal (`L17-D96`, `D97`). |
| A `07` megtanulja a `spec-plan.md`-t (9.) | Flow szerinti elágazás a `07`-ben; helyette külön testvér-skill, közös blokkokkal (`L17-D96`, `D98`). |
| Külön `as-pr-validate` skill (9., `L17-D82`) | Ugyanazt tudná, mint a `07`, duplikációval; a helyi és a CI-futás így szerkezetileg azonos (`L17-D91`). |
| PR-mód az `as-validate`-ben (eltérő sorok, korlátok, munkalista) (9.) | Az eltérések egységesíthetők; csak a mappa marad paraméter (`L17-D91`–`D95`). |
| A `validate/` mappa átnevezése `impl-validate/`-re (9.) | A `validate` `Fázis`-érték és paraméter is; a futó projektek migrációja nagy, a haszon kicsi (`L17-D92`). |
| Rebase a `main` behozására (9.) | Force pusht kérne, elszakítaná a fejlesztő helyi ágát; marad a merge (`L17-D91`). |
| Minden javítás lezárja a kört, teljes megerősítő kör nélkül (9., `L17-D80`) | A teljes megerősítő kör fogja meg, amit a diff-review nem lát (`L17-D93`). |
| Egy `pr-review/` és egy `post-merge/` mappa, amelyet minden kör felülír (9.) | A hurok az előző kör bizonyítékából dolgozik, és a bukott kör nyoma kell az embernek (`L17-D75`, felülírva: `L17-D92` — `pr-validate/round-NN/`). |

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
előfeltételben, `localhost` tilos (`exit 4`). *`Fázis`:* tábla a **három** értékről (`implement` ·
`validate` · `dev-test` — ki futtatja, mikor jelöld; a PR körében is a `validate` sorok futnak,
`L17-D94`); a régi `post-merge` érték: figyelmeztetés + kihagyás (`L17-D110`); DoD-bizonyíték sosem
csak `implement`; legalább egy `validate`; a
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

> **Módosítva a végrehajtás közben (2026-10-01, a Felhasználó kérésére: a validálás előre):**
> `P1` → `P10a` → `P2` → `P14` → `P15` → `P3` → **`P13` → `P10b` → `P12`** → `P4` (+ a `P11`
> dev-teszt `failed-validation` tétele, mert az `as-merge-deploy-test`-re épül) → `P5` → `P6` → `P7`
> → `P8` → `P9`. Az alábbi eredeti sorrendhez képest csak a `P4` került a `P12` mögé.

> **A végrehajtási sorrend (irányadó; a `-tasks.md` fizikai sorrendje ettől eltér):**
> **`P1` → `P10a` → `P2` → `P14` → `P15` → `P3` → `P4` → `P13` → `P10b` (+ a `P11` lépés-kód, fork és dev-teszt
> tételei — a dev-teszt `failed-validation`-je a `P13` sablonjára és a `P10b` írójára épül) → `P12` → `P5` (+ a `P11` 10.2.1 tétele) → `P6` → `P7` (a `P11`
> leltár-scriptjével az elején) → `P8` → `P9` (+ a `P11` visszaesés elleni kapuja).**
> A `P13` a `P10b` előtt, mert a `P10b` `validation-failure-input.md` blokkja a `P13` közös
> újranyitási blokkjára épül (`L17-D126`); a `P12` a `P13` után, mert a `context-check` új
> szabálya a szinkronizálás C ágát hívja (`L17-D128`).

1. **Előbb a munkarend** (`P1`): a meta-prompt szabálya a többi csomag végrehajtását is keretezi.
2. **Előbb az új szerkezet, aztán a szöveg-söprés.** Az 5., 7., 8. téma új szöveget ír (`P2`–`P5`);
   a list-hivatkozások és a „próza" / tükörfordítás söprése (`P7`, `P8`) ezek **után** jön, így az
   új szöveget is lefedi, és egy bekezdést nem kell kétszer átírni.
3. **A doksi a promptok után** (`P6`), mert a promptok véglegesítik a neveket és az útvonalakat
   (`iter-NN`, `round-NN/code-review.md`, `pr-validate/`, `failed-validation-NN.md`, `dev-test`,
   `as-merge-deploy-test`, `as-validate-quick-flow`).
4. **A visszaesés elleni kapu a végén** (`P9`), a már tiszta termékre.
5. **A közös validálási blokkok kiemelése (`P10a`) közvetlenül a `P1` után, minden más előtt**
   (`L17-D121`): a tiszta áthelyezés ellenőrzéséhez a változatlan `07` kell összevetési alapnak; a
   `P3` és a `P10b` már a blokkokat szerkeszti.
6. **A PR körének hurka (`P10b`) a `P3` és a `P4` után, a `P6` előtt fut:** a `P3` adja a review
   három címkéjét és a körönkénti review-t, a `P4` a PR nélküli ág új nevét; a doksija a `P6`-ba
   kerül.

### 6.1 A csomagok

| # | csomag | döntések | fő fájlok |
|---|---|---|---|
| **P0** | **A nyitott kérdések lezárása** (mind lezárva, 2026-10-01) és a lista végső átnézése — az ágens önálló döntéseinek (`L17-D114`–`D121`, `D126`–`D130`, `D131`–`D136`, `D138`, `D142`–`D143`, `D145`–`D150`; a `D132` külön, mert felülírja a `D110` (b)-t) jóváhagyása | 7. | `improve-list17.md`, `-tasks.md` |
| **P1** | **Munkarend** — a szabály a meta-promptba | `L17-D13`–`D15`, 9. | `meta-improve-prompts.md` |
| **P2** | **Az analyze-riport és a `Must fix`** — `MK1`–`MK6` és a három szint az ágensekben; a riport-sablon; `iter-NN/analyze-task.md`; a kapu (RC, visszasorolás, szöveg-padló, ellenőrző tábla, egyesített lefedettség, `L17-D67` scope-kapu); a fejléc és az olvasói; quick-flow címkék | 3.3 (`D67`), 3.5 | `agents-*/analyzer*.md` + gemini JSON, `skills-*/05-analyze.md`, `lang/*/05-analyze.md`, `shared-*/fix-mode-*`, `analyze-gate-check.py`, `cycle-status.py`, `06`, `manual-test-plan`, `quick-flow`, `03a` |
| **P3** | **A validálási és a review-riport** — `round-log.py`, `failure-counter.py`, a sablon (a közös blokkokban), a körönkénti review, a merge-kapu, a reviewer címkéi | 3.7 | `skills-*/07-validate.md` + `shared-*/validate-*.md`, `09c`, `lang/*/07-validate.md`, `agents-*/reviewer.md`, `review-fixer`, `round-log.py`, `failure-counter.py`, `validate-gate-check.py`, `ci-run-review-merge.sh` |
| **P4** | **`as-merge-deploy-test`** — a `09` átnevezése és az új lépés; a deploy-szekció a `conventions.md` sablonban és a `00` kérdéseiben; a `dev-test` fázis (`run-tests.py`, `PH1`, `Riport-fázisok`, riport-kapu); a `03b` szabálya; telepítő | 3.8 | `skills-*/09-review-and-merge.md` → új név, `lang/*/00-init-project.md`, `skills-*/00`, `03b`, `run-tests.py`, `analyze-gate-check.py`, `report-gate-check.py`, `install-helper.py`, `install.sh`/`.ps1`, `lang/*/descriptions.json` |
| **P5** | **A `plan.md` táblái a doksiban** — `10.2` + kereszt-linkek | 3.3 | `docs/*/cycle-artifacts.md`, `full-flow.md`, `self-healing-loops.md`, `living-docs.md`, indexek |
| **P6** | **Doksi az 5., 7., 8. témához** — a 3.5, 3.7, 3.8 dokumentációs táblái | 3.5, 3.7, 3.8 | a táblák oldalai, `ale-spec-directory-structure.md` |
| **P7** | **List-hivatkozások felszámolása** — 2.1, 2.2, a `Q1`/`Q2` szerint a 2.3 | 3.1 | a teljes termék |
| **P8** | **„Próza" és tükörfordítás** — csere-szótár, jelöltek, a felhasználónak szóló mezőnevek | 3.6 | a teljes termék |
| **P10a** | **A közös validálási blokkok kiemelése** — tiszta áthelyezés a `07`-ből, a telepített `07` előtte–utána összevetésével (`L17-D98`, `D121`) | 3.9 | `skills-*/07-validate.md`, új `shared-*/validate-{round,steps,loop}.md` |
| **P10b** | **A PR körének önjavító hurka** — az `as-validate` a CI-ben (a `pr-validate/` mappa), az új `as-validate-quick-flow`, a `09b` megszüntetése, az egységes hurokszabály, a munkalista a kör mappájában, a körönkénti mappák, a javító kör írás-hatóköre és a lefutott tesztek kapuja, a `test-reviewer` ágens (a `07`-ben is), a komment és az értesítés javítás után, a `failed-validation-NN.md` és a fázisok bemeneti blokkja, a `Failure handling` mező kivezetése, a `09c` négy lépése | 3.9 | a `P10a`-ban létrehozott `shared-*/validate-{round,steps,loop}.md`, új `skills-*/…validate-quick-flow…`, `skills-*/quick-flow.md`, új `agents-*/test-reviewer.md` + gemini JSON, `skills-*/07-validate.md`, `ci-run-review-merge.sh`, `ci-run-skill.sh`, `skills-*/09b-review.md`, `09c-merge.md`, `contract-guard.py`, `notify.py`, `lang/*/descriptions.json`, telepítő, `skills-*/00`, `lang/*/00-init-project.md`, `agents-*/review-fixer.md`, `implement-fixer.md` + gemini JSON, `shared-*/fix-mode-implement.md`, `report-gate-check.py`, `validate-gate-check.py`, `cycle-status.py`, `prompts/ci/pipelines/*` (időkorlát) |
| **P11** | **A 3.10 döntései** — a tételek a rokon csomaggal együtt futnak: a lépés-kódok a `P10b`-vel, az opcionális oszlop a `P5`-tel, a quick-flow dev-teszt mezője a `P4`-gyel, a dev-teszt `failed-validation`-je a `P10b` után, a leltár-script a `P7` elején, a visszaesés elleni kapu a `P9`-ben | 3.10 | lásd a `-tasks.md` `P11` szakaszát |
| **P12** | **A jegyzet pontjai** — a `context-check` új szabálya, a „csak `Must fix`" mondat, a tesztírás határa | 3.11 | `shared-*/context-check.md`, `lang/*/context-check.md`, `05`, `quick-flow`, `shared-*/validate-loop.md`, `agents-*/implement-fixer.md`, `test-reviewer` |
| **P13** | **A két segédparancs javítása** — a közös újranyitási blokk, a quick-flow bemenete, a szinkronizálás C ága és átadása, a hivatkozások, az ágnevek | 3.12 | új `shared-*/reopen-on-input.md`, `02`, `03a`, `03b`, `04`, `06`, `quick-flow`, `skills-*/synchronize-cycle.md`, `report-bug.md`, `lang/*/synchronize-cycle.md`, `report-bug.md` |
| **P14** | **A kód-terv és a teszt-terv határa** — a hét pont áthelyezése (`L17-D138`) | 3.14 | `skills-*/03a-write-code-plan.md`, `03b-write-test-plan.md`, `shared-*/quality-check-plan-{code,test}.md`, `shared-*/spec-artifact-transfer.md`, `analyze-gate-check.py` (`--plan-code-only` és a `→ 03b` jelölés), `lang/*/03a`/`03b` |
| **P15** | **A tervezési fázisok írási határa** — a `write-scope-check.py` (a `P10b` is ezt használja), a közös blokk (amely a scriptet a fázis-záró commit előtt hívja, `L17-D146`), a fixerek, a quick-flow mondata | 3.15 | új `prompts/scripts/write-scope-check.py`, új `shared-*/write-boundary.md`, `shared-*/phase-commit.md`, `02`, `03a`, `03b`, `04`, `05`, `agents-*/{spec,plan,tasks}-fixer.md` + gemini JSON, `quick-flow.md`, telepítő (a script) |
| **P9** | **Lezárás** — a visszaesés elleni kapu (`L17-D116`), teljes kapu-futás, a quick-flow mérete (`L17-D119`), próbaprojekt (analyze- és validate-riport, PR-kör javítással és `failed-validation`-nel, `--phase dev-test`), a fejléc → VÉGREHAJTVA | `L17-D116`, `D119` | `prompts/scripts/` (új kapu), `meta-improve-prompts.md`, `improve-list17.md` |

## 7. Nyitott kérdések

**Minden kérdés lezárva (2026-10-01)** — a `P15` végrehajtásakor felmerült `Q37` is (→ `L17-D151`). **Nyitott:** a `P10b` C részének végrehajtásakor felmerült `Q38` és `Q39` (lent). Az 1., 3., 8. téma maradék kérdéseit az ágens zárta le a
Felhasználó felhatalmazásával (`L17-D114`–`D118`, 3.10):

- ~~**Q1 — a csupasz azonosítók (2.3) besorolása.**~~ → `L17-D114`.
- ~~**Q2 — a csak listában definiált szabálykészletek (`CE0`–`CE15`).**~~ → `L17-D115`.
- ~~**Q3 — a visszaesés elleni védelem.**~~ → `L17-D116`.
- ~~**Q4 — a Fordított lefedettség opcionális harmadik oszlopa.**~~ → `L17-D117`.
- ~~**Q17 — a quick-flow és a 8. téma.**~~ → `L17-D118`.

**A 9. téma kérdései** (a PR körének önjavító hurka):

- ~~**Q18 — mit számol a „három kör"?**~~ → `L17-D78` (közös számláló).
- ~~**Q19 — a tesztjavítás utáni review mekkora?**~~ → `L17-D79` (csak a javítás diffje).
- ~~**Q28 — hol ér véget egy kör?**~~ → `L17-D80` (minden javítás lezárja a kört — **felülírva: `L17-D93`**). `Q20` → `L17-D81` (a nem javítható hibák zárt listája, `exit 2`; a három kör kimerülése `exit 1`).
  *Az eredeti kérdés:* A `L17-D77` szerint a tesztek csak zöld review után futhatnak,
  tehát egy review-javítás után is kell egy review a javítás diffjére, mielőtt a tesztek jönnek.
  (a) **Minden javítás lezárja a kört:** egy kör = egy review, és ha az zöld, a tesztek; a kör
  legfeljebb egy javítással ér véget, a következő kör a javítás diffjének review-jával indul.
  (b) **A kör a `L17-D78` eredeti alakja** (review → javítás → tesztek → javítás), a
  review-javítás diffjét pedig a körön belül egy közbenső review nézi — ez nem számít külön
  körnek. *Ajánlás:* (a) — egyetlen szabály, a számláló a javításokat számolja, és a „három kör"
  pontosan három javítási kísérletet jelent.
- ~~**Q20 — mi a „nem javítható" hiba (a zárt lista), és milyen kilépő kóddal áll meg?**~~ →
  `L17-D81`. *Az eredeti kérdés:* Jelöltek:
  merge-ütközés (`CE4`); a futtatási tábla vagy a környezet hibája (`run-tests.py` `exit 2`/`3`/`4`,
  a Sonar-elemzés el sem indul); a javítás a tesztelt szerződést írná át (`contract-guard.py`); a
  hiba a tervben vagy a spec-ben van (a `03`/`02`-re kellene visszamenni); a javító ágens kérdést
  hagy (`*-questions.md`); ugyanaz a hiba két javítás után is visszajön (a `L17-D47` mintája); a
  bukás nem ehhez a ciklushoz tartozik (`09c-merge.md:147`). *Ajánlás:* ez a lista, `exit 2`
  (emberi döntés); a három kör kimerülése `exit 1`.
- ~~**Q21 — a javító ágens írás-hatóköre a CI-ben.**~~ → `L17-D84` (a `tasks.md` is tilos; a
  munkalista a kör mappájába kerül). *Az eredeti kérdés:* Ma a `CE3-SCOPE` csak három fájlt enged.
  *Ajánlás:* szabad a ciklus kódja és tesztjei, a `tasks.md` `review_fixes` / `post_merge_fixes`
  szekciója és a kör mappája; tilos a `spec.md`, a `plan.md`, a `conventions.md`, a
  `test-conventions.md`, a `.ci/`, a pipeline-fájlok és a `VERSION`. A kapu ugyanúgy
  pillanatkép-összevetés, mint a `CE3-SCOPE`.
- ~~**Q22 — mit javít a hurok?**~~ → a `L17-D91` következménye: ugyanazt, mint helyben — a `Must
  fix`-et kötelezően, a `Suggested` / `Nice to have` tételt a `07` orchestrátora a saját
  hatáskörében (`L17-D46`); a sorsuk a kör táblájában látszik.
- ~~**Q23 — egy jobon belül fut-e a hurok, és mikor push-ol?**~~ → `L17-D111`. *Az eredeti kérdés:* Ma a `CE9` megállítja az újrafutást a
  CI saját bukott commitján. *Ajánlás:* egy jobon belül, körönként commit + push `[skip ci]`-vel (a
  bukott kör nyoma a PR-en is látszódjon); az `as-validate` futására új időkorlát
  (`AS_VALIDATE_TIMEOUT`, a mai `AS_REVIEW_TIMEOUT` helyett), és a pipeline-példák job-időkorlátja a
  teljes tesztkészletre és három javítási kísérletre méretezve (`L17-D94`).
- ~~**Q24 — melyik ágens javít?**~~ → a `L17-D91` következménye: ugyanazok, mint helyben
  (`implement-fixer`, `review-fixer`), a bemenetük a kör mappájában lévő munkalista (`L17-D95`) —
  kontraktus-változás, a meta-prompt 6. ellenőrző pontja szerint.
- ~~**Q25 — mi lesz a `docs-generated/`-del a javítás után?**~~ → `L17-D112`. *Az eredeti kérdés:* A `08` a PR előtt futott; egy
  kódjavítás elavíthatja. *Ajánlás:* a kör végén a `ds22-gate-check.py` újra fut; bukásnál nem
  javít, hanem `exit 2` (a doc-sync ember-vezérelt, `08`).
- ~~**Q26 — igaz-e ugyanez a többi ágon (a meta-prompt 7/o kérdése)?**~~ → (a) `L17-D109` (a PR
  nélküli ágon nincs merge előtti kör), (b) `L17-D96`. *Az eredeti kérdés:* (a) **A PR nélküli ciklusvég**
  (`as-merge-deploy-test`): a merge előtti köre ma a `post-merge` sorokat futtatja, hurok nélkül,
  bukásnál vissza a `07`-re. Ugyanaz a minta lehetne: a `main` behozása → az `as-validate` a
  `post-merge/` mappába → deploy + dev-teszt → beolvasztás. (b) **Quick-flow ciklus a PR körében:**
  ott nincs `plan.md`, tehát a `07` nem futhat — a mai `CE3` review + `CE5` a `spec-plan.md`
  kategóriáival marad, javító hurok nélkül. *Ajánlás:* (a) igen — egy szabály mindenhol, és a
  `post-merge` `Fázis`-érték így megszűnhet; (b) a mai út marad, hurok nélkül (a quick-flow mérete
  korlát, 7/q).
- ~~**Q27 — a `Failure handling` alapértéke.**~~ → `L17-D108` (a mező megszűnik: a hurok mindig fut).
- ~~**Q30 — mi lesz a `09c`-vel?**~~ → `L17-D100` (négy lépés). (A `09b` sorsa: `L17-D97`.)
  *Az eredeti kérdés:* Ma a PR-es ágon a `09b` (`as-review`) review-t, a
  `09c` (`as-merge`) a `main` behozását, a verzió-léptetést, a merge előtti teszteket és a
  beolvasztást végzi; a `ci-run-review-merge.sh` a `09c` sorrendjét írja újra (`CE11`). *Ajánlás:*
  a `09b` megszűnik (a review az `as-validate` része); a `09c` négy lépés lesz — a `main` behozása
  + verzió-léptetés → `as-validate` a `pr-validate/` mappába → a két jóváhagyás (`L17-D87`) → beolvasztás
  —, és a script ugyanezt a négy lépést hajtja végre (a `CE11` duplikáció négy lépésre szűkül). Az
  izolált PR-es ágon a fejlesztő a `09c`-t futtatja a gépén; a sorszámok (`09a` → `09c`) átszámozása
  a végrehajtáskor.
- ~~**Q31 — a `test-reviewer` részletei.**~~ → `L17-D102`. *Az eredeti kérdés:* (a) Mit **nem** néz (a `reviewer` teszt-pontjai és a
  `test-substance-check.py` maradnak, vagy átkerülnek hozzá)? (b) Hova ír: `validate/round-NN/test-review.md`
  és `pr-validate/round-NN/test-review.md`? (c) A találatai a három címkét kapják (`L17-D46`), és a
  `Must fix` a kört bukja, tehát a hurok javítja? (d) „A legvégén" = csak az utolsó, egyébként
  zöld körben, vagy minden körben? *Ajánlás:* (a) maradnak, a `test-reviewer` a
  `test-conventions.md` / spec / plan összevetést végzi; (b) igen; (c) igen — a `Must fix`-je
  javítási kísérlet, a közös számlálón (`L17-D93`); (d) csak a zöld teljes kör végén — ha `Must
  fix`-et talál, a javítás után gyors kör, aztán teljes kör, és a végén újra fut.
- ~~**Q32 — hogyan érvényesül a két jóváhagyás?**~~ → `L17-D103` (csak ajánlás a doksiban; a
  keret nem ellenőrzi). *Az eredeti kérdés:* (a) **A szolgáltató** (GitHub `CODEOWNERS`: a
  tesztmappák → a tesztelők csapata, a kód → a fejlesztők; „Require review from Code Owners") —
  útvonal-alapú, tehát egy csak kódot érintő PR-hez nem kérne tesztelőt; (b) **a keret**: a
  `conventions.md` `## Review and merge` szekciójában a két szerep tagjai (GitHub csapat vagy
  felhasználónevek), és a `CE8` a beolvasztás előtt megnézi, hogy a head commitra van-e
  jóváhagyás mindkét szerepből, különböző emberektől, a PR szerzőjén kívül. *Ajánlás:* (b) — a
  szabály „minden PR-en mindkét szerep", ezt az útvonal-alapú `CODEOWNERS` nem fejezi ki; a doksi
  mellé előírja a „Dismiss stale approvals" beállítást. Azure-on a `CE8` ma is kézi, ott „under
  development".
- ~~**Q33 — egy forrásból jöjjön-e a helyi és a CI-futás ellenőrzés-listája (`L17-D90`)?**~~ →
  `L17-D104`. *Az eredeti kérdés:* Ma a
  Sonar-szekció a `conventions.md`-ben van, a CI viszont a Sonar-elemzés parancsát a pipeline-tól
  kapja (`AS_SONAR_SCAN_CMD`); más biztonsági ellenőrzésnek (függőség-, titok-szkenner) nincs
  helye. *Ajánlás:* a `conventions.md`-ben egy lista (Sonar + a projekt biztonsági ellenőrzései,
  parancsostul), a `07` helyben és a CI-ben is ebből futtat, a pipeline csak a környezetet adja
  (a futtatókép, a hálózat, a titkok).
- ~~**Q34 — az ember indította javítás helye.**~~ → `L17-D105` (a `tasks.md` javító-szekciói megszűnnek; a
  hurok munkalistája a kör mappájában, az emberi teendő a `failed-validation-NN.md`-ben — `L17-D95`, `D106`). *Az eredeti kérdés:* A `L17-D95` után a `07` nem ír a `tasks.md`-be. Ma
  azonban a `notify` ágon (`09b`/`09c`) és a PR nélküli ág bukásánál a tételek a `tasks.md`
  `review_fixes` / `post_merge_fixes` szekciójába kerülnek, és a fejlesztő `/as-implement`
  fix-móddal javít. *Ajánlás:* ezek is a bukott kör mappájában maradnak (a kör munkalistája), és a
  fix-mód onnan olvas; a `tasks.md` javító-szekciói megszűnnek.
- ~~**Q36 — a javítási artefaktum neve és felépítése.**~~ → elvetve: helyette a
  `failed-validation-NN.md` (`L17-D106`). *Az eredeti javaslat:* **`fix-tasks.md`** a
  ciklus mappájában, egyetlen fájl, bukásonként egy szakasszal (*„## <dátum> — <honnan>: <kör
  mappája> bukása"*: a bukott tételek pipálható listája, mindegyiknél a bizonyíték helye a kör
  mappájában), fejlécben a nyitott szakasz száma; a fix-mód a nyitott szakaszt dolgozza fel, a
  lezárt szakasz nem íródik át. A hurok saját munkalistája (`L17-D95`) ugyanezt a nevet és
  formát kapja a kör mappájában (`round-NN/fix-tasks.md`), hogy a javító ágens egyetlen formát
  ismerjen.
- ~~**Q35 — a `Post-merge tests` és a `Skip post-merge tests if master unchanged` mező a PR-es ágon;**~~ → `L17-D110`. *Az eredeti kérdés:*
  a `post-merge` `Fázis`-érték és a `test-report/post-merge/` mappa sorsa.** A `L17-D94` óta a PR
  körében a `validate` sorok futnak, a PR nélküli ágon pedig nincs merge előtti kör (`L17-D109`) —
  a `post-merge` érték és mappa így sehol nem kell. *Ajánlás a mezőkre:* a
  `Post-merge tests: no` a PR-es ágon is kikapcsolja a tesztet (csak a review fut); a `Skip … if
  master unchanged: yes` esetén, ha a `main` nem ment előre, **és** a helyi `07` PASS-a ugyanarra a
  commitra szól (a `results.json` `commit` mezője), a CI a teszteket kihagyja — a review és a
  `test-reviewer` ekkor is fut. *Ajánlás az értékre és a mappára:* kivezetés — a `run-tests.py` a
  régi `post-merge` sort WARN-nal kihagyja (nem `exit 3`, hogy a futó projektek planje ne törjön),
  a `03b` új planbe nem engedi, a `Riport-fázisok` mezőből kikerül; a mezőnevek a PR-es ágra
  átnevezhetők (például `PR validation tests`).

**A `P15` végrehajtásakor felmerült kérdés (2026-10-01, nyitott):**

- ~~**Q37 — a későbbi ciklusnak szóló tétel helye a tervezési fázisokban.**~~ → `L17-D151`. *Az eredeti kérdés:* *Mérve:* a közös
  `shared-{hu,en}/input-from-prev.md` 5. szabálya (*„Ami nem a következő fázisba, hanem egy későbbi
  CIKLUSBA tartozik, az … a `specs/roadmap.md`-be [kerül] (új vagy meglévő ciklus
  bejegyzéséhez)"*) a `02`, `03a`, `03b`, `04`-be is beépül, és roadmap-írást ír elő; a `L17-D140`
  a roadmapot (a `L17-D145` két kivételén túl) tiltja, a `write-scope-check.py` pedig ezt
  `exit 1`-gyel megfogja. A két szabály a telepített promptban ellentmond. A `P15` a `D140`-et
  építette meg, az IP1/5 szövegéhez nem nyúlt. *Lehetőségek:* (a) a tervezési fázis a tételt a
  záró üzenetében adja át a Felhasználónak, aki a `01`-gyel veszi fel (az IP1/5 átírva); (b) egy
  ciklus-mappabeli átadó fájl (pl. `roadmap-input-from-prev.md`), amelyet a következő `01` olvas;
  (c) a roadmap egy harmadik kivétele (a `D145` bővítése). *Az ágens ajánlása:* (b) — a határ
  tiszta marad, és a tétel nem vész el a `/clear`-rel.

**A `P10b` C részének végrehajtásakor felmerült kérdések (2026-10-01, nyitott):**

- ~~**Q38 — a körönkénti push a PR körében (`L17-D111`) és a validálás egyetlen lezáró commitja (VD8).**~~ → `L17-D152`. *Mérve:* a `L17-D111` szerint a CI minden kör után commitol és `[skip ci]`-vel push-ol, hogy egy elhaló job után is ott legyen a PR-en minden addigi kör. A PR körében viszont maga az `as-validate` fut, egyetlen ágens-folyamatként (`ci-run-skill.sh`), és a `07` — a `L17-D91` szerint a helyivel azonos módon — a hurok alatt **nem commitol**, csak a végén egyszer (`shared-*/validate-loop.md` „Commit-stratégia”, VD8); a skillnek pedig a `L17-D131` óta csak két hívói paramétere van (a kör mappája, javíthat-e). A script a futás közben nem tud a körök közé lépni. *Amit a `P10b` megépített:* a script a validálás végén (zöldnél és megálláskor) commitol és push-ol, és a job megszakításakor (`TERM`/`INT`) és a saját időkorlátjánál (`AS_VALIDATE_TIMEOUT`, a pipeline job-korlátja alatt) is felteszi az addigi körök bizonyítékát; csak egy kemény leállás (a futtató gép halála) viszi el a köröket. *Lehetőségek:* (a) így marad — a doksi kimondja, hogy a bizonyíték a futás végén és megszakításkor kerül fel; (b) harmadik hívói paraméter (például `kör-push: igen`), amellyel a `validate-loop.md` a PR körében körönként commitol és push-ol (a `L17-D131` bővítése, a VD8 kivétele); (c) a `ci-run-skill.sh` egy háttérfigyelővel push-ol, valahányszor egy kör lezárul (a `round-log.py close` nyoma). *Az ágens ajánlása:* (a) — a `TERM` és az időkorlát lefedi a gyakori esetet, és a skill a két helyen azonos marad.
- ~~**Q39 — a telepítő nem takarítja a megszűnt skilleket.**~~ → `L17-D153`. *Mérve:* a `09b-review.md` megszűnt, a `09c-merge.md` `09b-merge.md` lett; az `install-helper.py` a skill-fájlok neveiből képzi a célmappákat (pl. `.agents/skills/as-09b-merge`), és egy régebbi telepítés mappáit (`as-09b-review`, `as-09c-merge`) **nem törli** (nincs elavult-lista). Egy frissített projektben így megmarad a régi `as-review` skill, amely a megszűnt `--require-ci-review` kapuval hívná a scriptet. *Lehetőségek:* (a) a telepítő egy kis listából törli a megszűnt skillek mappáit (`--force` mellett, kiírva); (b) a frissítési útmutató (`installation.md`, `P6`) mondja ki a kézi törlést. *Az ágens ajánlása:* (a), mert a régi skill csendben rossz hívást tenne.

**Eldöntve a beszélgetés során:** `Q1` → `L17-D114` · `Q2` → `L17-D115` · `Q3` → `L17-D116` · `Q4` → `L17-D117` · `Q17` → `L17-D118` · `Q18` → `L17-D78` · `Q19` → `L17-D79` · `Q28` → `L17-D80` (felülírva: `L17-D93`) · `Q20` → `L17-D81` · `Q21` → `L17-D84` · `Q22`, `Q24` → a `L17-D91` következménye · `Q26` (b) → `L17-D96` · `Q30` → `L17-D100` · `Q31` → `L17-D102` · `Q32` → `L17-D103` · `Q33` → `L17-D104` · `Q34` → `L17-D105` · `Q26` (a) → `L17-D109` · `Q35` → `L17-D110` · `Q23` → `L17-D111` · `Q25` → `L17-D112` · `Q27` → `L17-D108` · `Q36` → elvetve (`L17-D106`) · `Q5` → `L17-D27` · `Q6` → `L17-D41`, `D42` · `Q7` → `L17-D16`,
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
- **2026-09-30 — 9. téma felvéve** (a PR körének önjavító hurka): hatókör (0.1), fogalmak (0.2),
  mért állapot (2.15), `L17-D74`–`D77` (3.9), a `L17-D58` pontosítása, elvetett alternatívák,
  `P10` csomag, `Q18`–`Q27`. `Q18` → `L17-D78` (közös számláló; a doksi kimondja, miért). `Q19` → `L17-D79` (a javítás utáni review csak a javítás diffjét nézi); új kérdés: `Q28` (hol ér véget egy kör) → `L17-D80` (minden javítás lezárja a kört).
- **2026-09-30 — 9. téma bővítve (a Felhasználó döntései):** `L17-D82` `as-pr-validate` · `D83` a
  javító kör tesztet írhat, gyengíteni nem · `D84` a szerződés (`spec`/`plan`/`tasks`), más kör és
  más ciklus érinthetetlen, script őrzi (`Q21` lezárva) · `D85` a lefutott tesztek kapuja · `D86`
  `test-reviewer` ágens, a `07` és az `as-pr-validate` végén · `D87` Tesztelő + Fejlesztő
  jóváhagyás, a gazdának nem kell jóváhagynia · `D89` javítás után PR-komment + értesítés a
  gazdának, zöld zárásnál is · `D90` a doksi: a CI-kör formális kapu, a helyi és a CI-futás
  ugyanazt ellenőrzi · `D88` a Jira egy későbbi kör. Új kérdések: `Q30`–`Q33`; a `Q24` átírva.
- **2026-09-30 — 9. téma: egy skill, két hely (a Felhasználó döntése).** A PR körében az
  `as-validate` fut, a helyivel teljesen azonosan, csak a mappa más: `L17-D91` (felülírja a
  `D82`-t), `D92` `pr-validate/round-NN/` (felülírja a `D75`-öt), `D93` egy hurokszabály — a `07`
  kör-szerkezete + három javítási kísérlet közös számlálóval, helyben is (felülírja a `D80`-at),
  `D94` ugyanazok a `validate` sorok (felülírja a `D85`-öt), `D95` a munkalista a kör mappájában,
  helyben is. A `validate/` nem nevezzük át. A `Q22`, `Q24` a `D91` következményeként lezárva; új
  kérdések: `Q34`, `Q35`; a `Q26`, `Q30`, `Q31`, `Q33` átírva.
- **2026-10-01 — 9. téma: a quick-flow validálása.** `L17-D96` új `as-validate-quick-flow`
  (egyszerűsített review + Sonar + a `spec-plan.md` kategóriái, javító hurokkal, `test-reviewer`
  nélkül; helyben a quick-flow végén és a CI-ben) · `D97` a `09b` megszűnik · `D98` három közös
  blokk (`validate-round` · `validate-steps` · `validate-loop`), paramétertáblákkal, tiszta
  áthelyezéssel és a telepített `07` előtte–utána összevetésével · `D99` a doksi leírja. `Q26` (b)
  lezárva; a `Q30` a `09c`-re szűkült.
- **2026-10-01 — `Q30` → `L17-D100`** (a `09c` négy lépése, a CI-script ugyanezt hajtja végre) ·
  **`L17-D101`** — a kör mappájának alapértéke `test-report/validate/`, a `pr-validate/` csak
  kifejezett megadásra.
- **2026-10-01 — `Q31` → `L17-D102`** (a `test-reviewer`: csak a `test-conventions.md` / spec / plan
  összevetés, `round-NN/test-review.md`, három címke, a zöld teljes kör végén).
- **2026-10-01 — `Q32` → `L17-D103`:** a Tesztelő + Fejlesztő jóváhagyás csak ajánlás a doksiban
  (branch policy, `CODEOWNERS` a korlátjával, `Dismiss stale approvals`); a keret nem ellenőrzi.
  A `L17-D87` és a `D100` 3. lépése ennek megfelelően átírva.
- **2026-10-01 — `Q33` → `L17-D104`:** a statikus és biztonsági ellenőrzések egy `conventions.md`
  listából futnak helyben és a CI-ben; az `AS_SONAR_SCAN_CMD` megszűnik (vagy jelölt felülbírálás).
- **2026-10-01 — `Q34` → `L17-D105`:** az ember indította javítás külön artefaktum a ciklus
  mappájában, nem a `tasks.md`; a `tasks.md` javító-szekciói megszűnnek. Új kérdés: `Q36` (a név és
  a felépítés).
- **2026-10-01 — a validálás és az ember: `L17-D105` átírva** (a `tasks.md` javító-szekciói
  megszűnnek, `fix-tasks.md` nincs) · **`D106`** `failed-validation-NN.md`, fázistól független
  hibaleírás, életúttal, a fázisok közös bemeneti blokkjával · **`D107`** a validálás nem állít
  státuszt, a fogadó fázis nyitja újra a saját dokumentumát · **`D108`** a `Failure handling` mező
  megszűnik (`Q27`). `Q36` elvetve.
- **2026-10-01 — `Q26` (a) → `L17-D109`:** a PR nélküli ágon nincs merge előtti tesztkör; a doksi
  a Felhasználó indoklásával írja le (POC, kísérleti, egyfejlesztős használat).
- **2026-10-01 — `Q35` → `L17-D110`:** a `post-merge` érték törés nélküli kivezetése; a két mező a
  PR-es ágra szól, a kihagyás a helyi PASS commitjához kötve.
- **2026-10-01 — `Q23` → `L17-D111`:** egy job, körönkénti push `[skip ci]`-vel, `AS_VALIDATE_TIMEOUT`,
  a job-időkorlát becslési szabálya.
- **2026-10-01 — `Q25` → `L17-D112`:** CI-javítás után `ds22-gate-check.py` a pipa előtt; bukásnál
  `exit 2` + `failed-validation-NN.md` a `08`-ra. **A 9. téma minden kérdése lezárva.**
- **2026-10-01 — `L17-D113`:** ha a validálás emberre vár, helyben a konzol, PR-en a PR-komment
  írja ki részletesen a folytató promptot.
- **2026-10-01 — az ágens önálló köre (a Felhasználó felhatalmazásával):** (a `L17-D113` a
  Felhasználó döntése, csak ugyanebben a körben íródott be); `D114`–`D118` (`Q1`–`Q4`, `Q17` lezárva; a `Q4` mérve:
  `analyze-gate-check.py:922-923`); `D119` (a quick-flow 440/442 soros keretének rendezése); `D120`
  (a dev-teszt bukása is `failed-validation`); `D121` (`P10a` a `P1` után). Belső javítások: 0.2
  (merge előtti kör, PR-es ág), `D46`/`D58`/`D59` jelölve, az 5. szakasz `Fázis`-értékei, 6.0,
  6.1 (`P0`, `P3`, `P9`, `P10a`/`P10b`). **Minden nyitott kérdés lezárva.**
- **2026-10-01 — átnézés:** a `-tasks.md` `P9`-e kiegészült a meta-prompt teljes frissítésével; a
  `centralized-ci.md` teendői a `git pull`-lal a CI-javítás után.
- **2026-10-01 — `L17-D122`:** a CI-ben javító ágens biztonsága — csak saját ágú PR, szűk token,
  ajánlott bezárt, eldobható futtató környezet, a maradék kockázat a doksiban.
- **2026-10-01 — a jegyzet pontjai és a két segédparancs:** 10. téma — `L17-D123` (a fázis megáll,
  ha a fő branch előrébb jár, és felajánlja a szinkronizálást), `D124` („csak `Must fix` → nincs
  kérdés" az analyze-ban és mindkét validálásban), `D125` (a tesztet az implementálás logikája
  írja); 11. téma — felülvizsgálat (2.16): `D126` közös újranyitási szabály, `D127` a quick-flow a
  hibajegyet is olvassa, `D128` a szinkronizálás C ága és helyzet-függő átadása, `D129`
  hivatkozások, `D130` ágnevek. A jegyzet 5. pontja (Jira) a `L17-D88` szerint később.
- **2026-10-01 — önhordósági átnézés** (független, a beszélgetést nem ismerő ellenőrzés): a mért
  `fájl:sor` állítások helyesek; javítva: a `L17-D94` ellentmondó mondata, a felülírt döntésekre
  mutató helyek (`D59`, a 3.7 doksi-táblája, a 4. tábla, `D94`/`D95` mutatói), a 0. és 0.2 (gyors /
  teljes kör), a `D11` példa-forrása, a `D108` `:336` sora, a `D119` újramérve (443 / 443), a `D128`
  `BR1` szövegesen, az explicit végrehajtási sorrend (6.0). Új döntések: `L17-D131`–`D136` (a skill
  két paramétere · a PR-kör kihagyása — **felülírja a `D110` (b)-t** · `09c` → `09b` · a
  `failed-validation` neve/számozása/lezárása · a review-azonosítók · a „támogató" jelölés alakja).
- **2026-10-01 — újraellenőrzés:** a korábbi 12 pont rendben; javítva: a dev-teszt
  `failed-validation` tétele a `P10b`-be (sorrend), a `ds22`-leírás lezárása (`D112` ↔ `D134`), a
  `P0` jóváhagyási köre (`D131`–`D136`), a 3.13 doksi-teendői, a 0.2 és a meta-prompt tétel
  számozása (`09a` → `09b`), a `D77` kivétele.
- **2026-10-01 — 12. téma:** a `03a` teszt ügyben nem kérdez és nem ír (`L17-D137`, a Felhasználó
  döntése); a mért hét pont (2.17) áthelyezése a `03b`-be (`D138`, az ágens javaslata); a
  quick-flow nem érintett, a doksi teendői (`D139`).
- **2026-10-01 — 13. téma:** a tervezési fázisok a ciklus mappáján kívül semmit nem írnak
  (`L17-D140`, a Felhasználó döntése); a kérés tervbe kerül (`D141`); gépi őr a fázis lezárásakor,
  ugyanaz a script, mint a validálás írás-hatókör kapuja (`D142`); közös blokk, a quick-flow
  mondata (`D143`); doksi (`D144`). Mérve (2.18): a `phase-commit.md` csak a ciklus mappáját nézi.
- **2026-10-01 — második teljes átnézés** (független, a korábbi változatokat sem ismerő ellenőrzés;
  a mért állítások mind helyesek): `L17-D145` (a roadmap két kivétele), `D146` (a scope-script
  hatóköre: csak tervezésben, saját commitok, tag szerint), `D147` (a PR-kör kihagyásának javított
  feltétele, a merge-kapu kihagyáskor), `D148` (riport és számláló mappánként), `D149` (a
  quick-flow kerete újraszámolva, a `QT4` tervezetten ki, a fő branch-ellenőrzés scripttel), `D150`
  (a csomag-függőségek). Kisebb javítások: a `D124` kivétele, a `D96` és a meta-prompt elve,
  elavult mutatók (`Q28`, `Q34`, a 4. tábla, 6.1), a 0. szakasz számai, definiálatlan kifejezések.
- **2026-10-01 — célzott újraellenőrzés után:** a `D149` keretének számítása javítva (a `QT4` marad
  a 7/q elve szerint; a két új sor meglévő sorokba olvad; 444 sor); a `main-ahead-check.py` a
  kivételeket `--skill` paraméterből ismeri; a `D146` két módja (tervezés: commit-tartomány;
  validálás: pillanatkép); a `D148` olvasói listája mérve; a `D143`, a `P15` sora, a `D52` mutatója
  és a 6.0 szövege igazítva.
- **2026-10-01 — VÉGREHAJTÁS indul.** `P0` lezárva (a Felhasználó jele és jóváhagyása). **`P1` kész:**
  a munkarend szabálya (9. szakasz) a `meta-improve-prompts.md` `## Feladatod` szekciójának elején.
  Kapuk: `lang-parity-check.py` default + `--strict` ✓ (85 fájlpár), `docs-tree-check.py` ✓,
  `sync-gemini-agents.py --check` ✓.
- **2026-10-01 — `P10a` kész:** a `07` közös részei három új blokkba költöztek, mindkét nyelven (`shared-{hu,en}/validate-round.md`, `validate-steps.md`, `validate-loop.md`). A `steps` egy darab (gyors tesztek → statikus réteg → nehéz tesztek); a `round` és a `loop` **horgonyonként** kerül be (`#round-interrupted`, `#round-types-open`, `#round-close-report` · `#loop-logging-limits`, `#loop-core`, `#loop-fail-escalation`), mert a skillben a részeik között skill-specifikus szakaszok állnak (kontextus-szabály, `IP1`, a `4.` DoD-kapu, a fázis-záró commit `07`-es címkéje, a PASS); így a telepített sorrend nem változott. A `07`-ben maradt: előfeltétel, ismételt hibák korai ellenőrzése, Feladatod, kontextus, `IP1`, a `4.` lépés, a `phase-commit` + PC1/VD9-guard + LC2, a PASS. Új a `07`-ben: `## A hívó skill paraméterei` tábla; a blokkokban a `plan.md` 21 előfordulása `<terv-fájl>` / `<plan-file>` helyőrző lett (az első előfordulásnál blokkonként mutató a paramétertáblára); a `07` frontmatter `shared:` listája a három blokkal bővült; a `review-checklist.md` forrás-jegyzete igazítva. **Összevetés** (`prepare_skill_content`, claude, hu/hu és en/en): a tiszta áthelyezés után a telepített `07` **bájtra azonos** volt; a szerkesztések után 1126 → 1141 (hu) és 1130 → 1145 (en) sor, mindkét nyelven 53 változott sor, 18 hunk: frontmatter (+3), paramétertábla (+12), 16 egysoros/kétsoros helyőrző-csere (21 előfordulás) — más eltérés nincs; a valódi `install-helper.py claude` kimenet azonos az „utána” változattal. A `L17-D93` (3 kísérletes korlát) és a `D95` szándékosan nem ebben a csomagban. Kapuk: `lang-parity-check.py` default + `--strict` ✓ (88 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py --check` ✓. Nyitva a `P10b`-nek: a paramétertábla `test-reviewer: igen` sora az ágens elkészültéig előre mutat; a blokkokban a `03`/`02` eszkalációs cél, a `cycle-NN: 07-validate` commit-címke és a `spec.md` / `tasks.md` hivatkozások még szó szerint állnak.
- **2026-10-01 — `P2` kész:** az analyze-riport új szerkezete mindkét nyelven. **Ágensek:** `analyzer` / `analyzer-exec` — három súlyosság (`Must fix` · `Suggested` · `Nice to have`), `MK1`–`MK6` bizonyítékkal, kategória marad, a tétel szövegének mércéje, iteráció / elemzés; a kimenet új alakja (részletes blokk a négy mezővel; az `analyzer-exec` az `Executability checks` öt sorát adja); a három fixer és a `fix-mode-{spec,plan,tasks}` bemenete az `analyze/iter-NN/analyze-task.md`; gemini JSON-ok szinkronban. **`05` skill:** újraírt súlyosság (MK-tábla, visszasorolás), iteráció = diagnózis + döntés + javítás, „A felhasználó döntése: mit javítsunk” (csak `Suggested` / `Nice to have`), „döntésed kell” a két javítás után is visszajövő tételnél, iterációnkénti task-lista, a négy elemzés összefésülése szó szerint; a „triázs”, „túlélés-szabály”, „diagnoszta-kör”, `TR1` kikerült. **Sablon** (`lang/*/05-analyze.md`): a 8. vázlat (fejléc öt sora `Elemzett állapot`-tal, `Checks run` + `Executability checks`, megállapítás-tábla, részletek pipa nélkül, `Javítás`, „A jóváhagyott terv lefedettsége” a „Támogató plan-szekciók” altáblával, jelmagyarázat); az `## Elvetett tételek` megszűnt. **`status-keys.json`:** `f_validated_base` → `f_analyzed_state` (minden olvasó: `05`, `06`, `09`, `synchronize-cycle` + új keresztellenőrzés a `09c`-ben), új kulcsok a riport szakaszaihoz/mezőihez, `must_fix` értéke `Must fix`, új `suggested` / `nice_to_have` (a `suggestion` kulcs a review-é marad a `P3`-ig). **Kapu** (`analyze-gate-check.py`): `G-NN` azonosítók (`Must fix` / `Nice to have`), `--iteration N` → `analyze/iter-NN/gate-findings.md` kapu-napló (a kapu tételei + a diagnóziskor létező `TS`/`TC` azonosítók — ebből méri az RC4 a kapu-tételek eltűnését és az RC7 az utólagos azonosítót); `--report-only` = RC1–RC10 (task-lista ↔ tábla, részletes mezők, lezárt iteráció kész, teljesség + `Checks run` darabszámok, hét + nyolc ellenőrző sor, MK-visszasorolás, szöveg-padló, fejléc, PASS, a döntés szabályai); egyetlen generált lefedettségi blokk (a PID-tábla megszűnt); scope-kapu `SC2` / `SC3` minden plan-módban (a `--plan-code-only`-ban is), a `támogató — <indok>` alak (nem számít DoD-lefedésnek). **Egyéb:** `03a` sablon + `quality-check-plan-code` (a támogató sor, a scope-szabály), `03a`/`03b` „Mit fed le” sora, `04` (`## Nice to have`), `quick-flow` (a három címke egy meglévő táblasorban), `cycle-status.py` (kétnyelvű státusz-olvasó). **Mérve** (scratch fixture): a jó riport 0 tétel; 17 rossz eset mind a várt RC-kóddal bukik (köztük a döntés előtti állapot átmegy, a két javítás után visszajövő tétel csak „döntésed kell”-lel); angol kulcs-szelettel ugyanez; SC2 (forrás nélküli / indok nélküli támogató sor) és SC3 (kimaradt `[P-CACHE]`) a `--plan-code-only`-ban is; valódi `install-helper.py claude` en/en telepítés rendben, tokenek feloldva. **Kapuk:** `lang-parity-check.py` default + `--strict` ✓ (88 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py` (írás, 10 agent) + `--check` ✓, telepített `as-quick-flow` 443 (hu) / 445 (en). **Nyitva:** a doksi (`self-healing-loops`, `cycle-artifacts`, mappaleírás — benne az új `iter-NN/gate-findings.md`) a `P6`-é; a „csak `Must fix` → nincs kérdés” kimondott mondata a `P12`-é; a review címkéi (`suggestion` → három szint) a `P3`-é; a hozzányúlt, de nem átírt régi sorokban maradt `L16-D30` és „prózában” a `P7` / `P8` söprésé.
- **2026-10-01 — `P14` kész:** a `03a` teszt ügyben nem kérdez és nem ír, mindkét nyelven. **`03a`:** a kötelező E2E-kérdés (`K01`) és a cheat sheet sora kikerült, helyette egy mondat: a kérdései a kódról szólnak; a `03b`-re mutató `K01`-mondat ki; a `test-conventions.md`-ből csak a 0. blokk (Koordináták) maradt, koordináta-forrásként, kérdezés nélkül (a recept- és teszt-szekciók, a TC1/a blokk, a recept-kérdések és a TP3/a korábbi-ciklus kivétel ki — **értelmezés:** a teljes kivétel a KO1-et és a `<sec:test_api_users>`-t forrás nélkül hagyta volna); a spec túlnyúlásából csak kód-oldali adat, a kód-szekciókba; a konténerizációs megállás és a DI override ki; a KO1 szövegében „API-user", a csak teszthez kellő usert a `03b` veszi fel; a példa a build-eszközről szól; a `[P-MOCK-IDP]` támogató példasor helyett `[P-DEV-SEED]`; a `Konfiguráció-életút` teszt-oszlopa `→ 03b`. **`03b`:** a kötelező első kérdés (a régi `K01` tartalmával), futó ciklusban a lezárt régi E2E-kérdés használata; a `K01`-mondatok a saját kérdésére; négy megengedett bővítés (új: a `→ 03b` cellák kitöltése), a DI override mint teszt-artefaktum `[P-…]`, új validációs pont; a belépő kapu `<status:open_questions>` + PASS-bélyeg ága (a `03b` saját kérdései megszakítás után ne küldjenek vissza a `03a`-ra). **Közös blokkok:** a `quality-check-plan-code` 6./7. sora, a KO1 (c)/(d), a belépési pont (→ `quality-check-plan-test`), a KX3 és a Constitution Check teszt-elemei ki; a `quality-check-plan-test` új pontjai: belépési pont, DI override, a KF1 teszt-oszlop, a teszt-eszközök (SK4), négy bővítés; a `TP2-code` 2., 3., 5., 7. pontjából a teszt-elemek ki; a `spec-artifact-transfer` egy mondata. A `02` mondata (a mock-szint a `03b` első kérdése) igazítva. **Kapu** (`analyze-gate-check.py` C4): a teszt-oszlop (fejléc `teszt`/`test`) `→ 03b` jelölése `--plan-code-only`-ban elfogadott, a teljes plan-módokban FAIL, más oszlopban mindig FAIL; a tábla fejléc-felismerése most mindkét prompt-nyelven működik (eddig angol fejlécnél a C4 némán kimaradt). **Mérve** (scratch fixture): jelölés a teszt-oszlopban → `--plan-code-only` 0 tétel, `--plan-only` C4; rossz oszlop → C4; üres teszt-cella → C4; kitöltött cella → nincs C4; `-> 03b` backtick nélkül is; angol fejléccel ugyanez; a telepített `03a`/`03b`/`02`/`plan-fixer` (hu/hu, en/en) tokenjei feloldva. **Kapuk:** `lang-parity-check.py` default + `--strict` ✓ (88 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py` + `--check` ✓ (a `plan-fixer` saját szövege nem változott); a quick-flow nem érintett. **Nyitva:** a doksi (`full-flow.md:184`, `skills-and-agents.md`, `cycle-artifacts.md`) a `P6.10`-é; a meta-prompt 7/k „három bővítés" mondata (most négy) a `P9` meta-prompt frissítéséé; a próba a `P9`-é; a GC1 (a kapu-olvasott teszt-parancs változása a `conventions.md`-ben) szándékosan a `03a`-ban maradt, mert a `03b` a `conventions.md` módosítását a kód-tervre bízza.
- **2026-10-01 — `P15` kész:** a tervezési fázisok írási határa, mindkét nyelven. **Script:** új `prompts/scripts/write-scope-check.py` (a telepítő `*.py`-söprése külön lista nélkül viszi — mérve: a hu és az en telepítésben ott van). Tervezési mód (`--phase <tag>`): a commitolatlan munkafa (nem követett fájlokkal) + a saját, nem-merge commitok az előző fázis-záró commit óta (`git log --no-merges <fő branch>..HEAD`, az alap a `cycle-NN:` üzenet szerint, `--since-tag`-gel szűkíthető); a fő branch a `conventions.md` mezőjéből / `origin/main` / `main` / `master`; a nettó változatlan (visszaállított) fájl nem számít; `--keep` a felhasználó sajátjára; a kimenet `Alap:` sora a visszaállítás célja. Roadmap: a `02-spec` a saját létrehozójú `TMP-NN` sort (és a tábla vázát), a `quick-flow` a saját `Cycle NN` bejegyzést írhatja; a nyelvi szekciónév a `lang_keys`-ből (hu és en fejléc is). Validálási mód (`--snapshot` / `--compare`, `--allow` / `--deny`; alapból tiltott a ciklus `spec`/`plan`/`tasks`/`spec-plan`-ja, más ciklus mappája, `conventions.md`, `specs/test-conventions.md`, `.ci/`, `VERSION`) — a `P10b` adja a megengedett halmazt. Exit `0` / `1` / `2`, semmit nem állít vissza. **Két mért eltérés a döntés betűjétől:** (1) a quick-flow commitjai a `conventions.md` szerinti üzenetet viselik, tag nélkül (`quick-flow.md:103`), ezért ott az alap a ciklus mappáját érintő legújabb saját commit; a quick-flow 1. fázisa a roadmap-sort nem commitolja, ezért a kivétel a 2. fázisra is él (egy `--phase quick-flow`); (2) a `TMP4`/`TMP5` célfázisa a `02` (`analyze-gate-check.py:484`, `:489`), tehát a `spec-fixer`-nek is fel kell vennie a saját `TMP-NN` sort — a `05-analyze` fázis ugyanazt a sor-kivételt kapja, mint a `02` (a fix-módja). **Blokk:** új `shared-{hu,en}/write-boundary.md`, három horgonnyal: `#wb-rule` (WB1), `#wb-request` (WB2: fázisonkénti táblázat — `02` spec / `plan-input-from-prev.md`, `03a` `[P-…]`, `03b` teszt-artefaktum `[P-…]` vagy a `03a` visszanyitása, `04` task vagy a `03a` visszanyitása), `#wb-check` (WB3: a megerősítés után, a státuszírás előtt; STOP, fájlonkénti kérdés, visszaállítás az `Alap:` állapotra, `--keep`). Beemelve: `02` (a „Ne készíts plan-t" után), `03a`, `03b` (a `plan-self-contained` előtt), `04` (a Feladatod végén) + `#wb-check` a `phase-commit` elé, a lezáró felsorolásban egy-egy sor; `spec-fixer`, `plan-fixer`, `tasks-fixer` (`#wb-rule`); frontmatter `shared:` / `scripts:` bővítve. A `phase-commit.md`-ben csak a forrás-jegyzet mondja ki, miért nem ott fut. **Mondatok:** új `lang/{hu,en}/write-boundary.md` (`WB2-tervbe-irtam`, `WB3-fajl-kerdes`). **`05`:** új `3.a` lépés — minden fixer-hívás után (párhuzamos batch, újraindítás, downstream), a `4.a` előtt `--phase 05-analyze`; találatnál STOP és ugyanaz a kérdés. **Quick-flow:** a `:71` mondata bővült; a `:79` „EGYETLEN kötelező determinisztikus kapu" → „tartalmi kapu" (különben hamis lett volna); a script hívása a két fázis-zárás meglévő sorában; a frontmatter `scripts:` listája szándékosan nem bővült (+1 sor lett volna). Telepített `as-quick-flow`: **443 (hu) / 445 (en)**, változatlan. **Meta-prompt:** a script-tábla és a közös blokkok táblája egy-egy sorral; `ale-spec-directory-structure.md`: a script és a blokk sora. **Mérve** (eldobható git repók, bare `origin`-nal; 25 eset, mind a várt kóddal): tiszta eset, mappán kívüli módosítás a munkafában (+ `--keep`), a `02` TMP-sora a tábla vázával (átmegy) / ugyanez a `03a`-ban, más ciklus TMP-sora, a ciklus-bejegyzés átírása a `02`-ben (bukik), mappán kívüli commit, visszaállítás az alapra (nettó nulla → átmegy), behozott `main`-commitok merge-dzsel (nem számítanak), rebase után a tag szerinti alap (tiszta / kóbor commit bukik), új és törölt fájl, használati hibák (`exit 2`), quick-flow 1. és 2. fázis (saját bejegyzés átmegy, más cikluséé és a kóbor commit bukik), validálási mód (pillanatkép, megengedett / tiltott, a javítás commitolva); a telepített en példányon angol `Removal items` fejléccel és `lang-keys.json`-nal is; a saját `__pycache__` nem zaj. **Kapuk:** `lang-parity-check.py` default + `--strict` ✓ (90 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py` (írás, 6 agent) + `--check` ✓. **Nyitva:** a doksi (`P6.11`); a próba (`P9`); **`Q37`** (7.) — az IP1 5. szabálya a későbbi ciklus tételét a roadmapba íratja, ami a határral ütközik; a telepített promptban a `05` `3.a` lépésében és a WB3 felsorolásában a beemelt nyelvi mondat (idézet-blokk) elveszti a lista behúzását — a telepítő meglévő viselkedése, más blokkokban is így van.
- **2026-10-01 — `Q37` → `L17-D151`** (az ágens döntése végrehajtás közben): a későbbi ciklusnak
  szóló tétel a ciklus mappájának átadó fájljába kerül, az `01` olvassa; a teendő a `P13`-ban.
- **2026-10-01 — a végrehajtási sorrend módosítva** (a Felhasználó kérésére a validálás előre):
  `… P3 → P13 → P10b → P12 → P4 …` (6.0).
- **2026-10-01 — `P3` kész:** a validálási és a review-riport új szerkezete, mindkét nyelven. **Sablon** (`lang/*/07-validate.md`): kódok nélkül, a riport elején egy mondat a „teljes kör” / „gyors kör” típusról, egy lépés = egy sor, az eredmény-cellában előbb a következtetés, körönként „Megállapítások” tábla (`Azonosító` · `Súlyosság` · `Mi a baj` · `Mi lett vele`, a review-tételeknél link a kör review-jára), „Javítás” alfejezet; a `### Bukott elemek`, a `### Kódreview` és a `# Validation History` megszűnt. **Review** (`agents-*/reviewer.md`, `lang/*/reviewer.md`, `shared-*/review-checklist.md`): körönként `test-report/validate/round-NN/code-review.md`, fejléc (`Review állapota` · `Kör` · `Mit nézett`), kódmentes összefoglaló, három szakasz (`Must fix` · `Suggested` · `Nice to have`), `MF-NN` / `SG-NN` / `NH-NN`, pipa és állapot nélkül, gyors körben „Az előző kör tételei”; a `review-fixer`, a `fix-mode-implement`, a `06` és az `implement-fixer` bemenete a bukott kör review-ja. **Közös blokkok és a `07`**: a fenti szerkezet, a `round-log.py fix` lépés a hurok 7. pontjában, a `Suggested` / `Nice to have` az orchestrátor hatáskörében (a sorsa a táblában), a megerősítő kör review-ja teljes, a zárt fájl-lista, a megszakadás-felismerés a számlálóból; „könnyű kör” → „gyors kör”, `TELJES`/`KÖNNYŰ` → „teljes kör” / „gyors kör” (a `test-runner`-ben és a `03b` egy sorában is). **A `07` review-kapujának olvasói** (`09`, `09a` — a PR leírása az utolsó kör review-ja —, `09b`, `09c`, `lang/*/09-merge.md`, `descriptions.json`): a `validate-gate-check.py --review-only`, amely a riport utolsó lezárt körének tábláját olvassa; a `09c` PR-oldali forrása (`pr-validate/`) a `P10b`-é. **Scriptek:** új `round_report.py` (a riport, a kör-mappák, a tábla és a review közös olvasója); `round-log.py` (`step --start`, `--skip-category`, `close --finding`, `fix`, `INTERRUPTED`, a `HISTORY_HEADER` ki); `failure-counter.py` (a ciklus mappájából `test-report/<--folder>/failure-counter.json`, alap `validate`; más útvonalon a régi markdown-napló, az `05` változatlan); `validate-gate-check.py` (RUN1 a lépés-tábla indokolt kihagyás-sorából, RV1 a táblából és a kör review-jából, VD9-guard a számlálóból); `contract-guard.py` (4. ellenőrzés: a kör review-jának `MF-NN`-jei ↔ a kör táblája, és a review-ból törölt `MF-NN` sor); `cycle-status.py`, `analyze-gate-check.py` (olvasók); `lang-parity-check.py` (a `--type teljes|full`, `gyors|quick` CLI-szinonima). **`status-keys.json`:** új kulcsok (`round_findings`, `round_fix`, `review_prev_items`, a tábla és a review fejlécének mezői, a tételek sorsa, `round_interrupted`, `step_started`, `review_running` / `review_finished`, négy `ui` mondat), a kör-típusok értéke „teljes kör” / „gyors kör”; kivezetve: `critical_fixes`, `suggested_improvements`, `validation_history`, `code_review_section`, `suggestion`, `fixed_marker`. **Mérve** (scratch fixture, hu és telepített en): három körös hurok (teljes FAIL → javítás → gyors FAIL → gyors PASS), a „hányadszor bukik” a számlálóból, a `fix` sorsai, PASS nyitott `Must fix`-szel `exit 1`; a számláló JSON-módja, `--status`, `--folder pr-validate`, a markdown-mód (`--header`), nem létező mappa `exit 1`, a harmadik bukás `exit 3`; RUN1 a kihagyás-sorral átmegy, nélküle bukik; `--review-only` (gyors utolsó kör bukik, teljes + review átmegy); `contract-guard` (tiszta; review-ban táblán kívüli `MF-02` → `SUSPECT`; review-ból törölt `MF-01` → `SUSPECT`; táblából törölt sor → `SUSPECT`); régi riport `# Validation History`-val (az új kör elé kerül, a VD9-guard a régi naplót számolja); a telepített `07` (hu, en) tokenjei feloldva. **Kapuk:** `lang-parity-check.py` default + `--strict` ✓ (90 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py` (írás, 6 agent) + `--check` ✓, telepített `as-quick-flow` 443 (hu) / 445 (en), változatlan. **Nyitva:** a doksi (`P6.2`, mappaleírás `P6.4` — benne a `failure-counter.json`, a körönkénti review és az új `round_report.py`); a riport áthelyezése a `validate/` alá és a mappánkénti olvasók (`P10b`; a scriptek már mindkét helyet olvassák); a három kísérletes korlát (`P10b`); a `09c` PR-oldali forrása (`P10b`); a quick-flow saját `code-review.md`-je (`QF18`, `P10b`); a meta-prompt script-táblája (`round_report.py`) a `P9`-é.
- **2026-10-01 — `P13` kész:** a két segédparancs és a közös bemenetek, mindkét nyelven. **Újranyitás:** új `shared-{hu,en}/reopen-on-input.md` (`RO1`–`RO4`), a `02`, `03a`, `03b`, `04`, `06` belépő szakaszának végén (frontmatter `shared:` is); fázisonkénti tábla: mi a dokumentum, melyik státusz „kész”, mire nyit újra (`03b` → `Teszt-tervezésre kész`, `06` → `Implementálásra kész`, a többi → `Piszkozat`). Nyitott bemenet: `Rögzítve` hibajegy · `Nyitott` hibaleírás (ha neked adták át, vagy a `Javasolt fázis` téged nevez meg) · **értelmezés:** az előző dokumentum a lezárásod után újra lezárult (`03a` ← `02-spec`, `04` ← `03b-test-plan`, a két fázis-záró commit sorrendje gitből) — enélkül a `02` újranyitása után a `03a` megállna, és a `D107` láncának nem lenne útja. Korábbi fázisnak szóló bemenetnél STOP és irányítás; újranyitáskor a belépő kapu az előző dokumentum `Kész` státuszát is elfogadja; a bemenet státusza ugyanabban a záró commitban; az írási határ újranyitáskor is a ciklus mappája. A mai STOP-mondatok kivétellel (`02` megállási szabály, `03b` 3. pont, `06` 1. pont; a `03a`/`03b`/`04`/`06` záró mondata); a `bugfix-input.md` ide mutat. **Sablon és kulcsok:** `lang/*/07-validate.md#failed-validation-sablon` (fejléc: Státusz · Ellenőrzés · Bizonyíték · Javasolt fázis · Előzmény · Készült; hat szakasz a `D106` tartalmával, a lezárás a `D134` szerint); `status-keys.json`: `fv_open` / `fv_incorporated` / `fv_closed`, `f_fv_phase`. A horgony árva lett volna (11.3 bukott), ezért a `validate-loop.md` VD5 eszkalációja már beemeli (`2/b` + *A validálási hibaleírás*: hely, sorszám, előzmény) — a többi eset, a `pr-validate/` / `dev-test/`, a `Lezárva` írása és a státusz-visszafordítás megszüntetése a `P10b`-é. **`as-synchronize-cycle`:** három ág (új C: a fő branch előrébb jár, jelölő nélkül), a felismerés `git log HEAD..origin/main`-nel; a behozás szövegesen (nincs push és PR → `rebase`, push vagy PR → `merge`, `git ls-remote --heads`); közös *Átadás a ciklus helyzete szerint* (túl az elemzésen → `05`; tervezésben → a soron következő fázis; quick-flow → folytatás); A/1 ágneve a `<field:f_branch_naming>`-ból; a B ág a közös újranyitási szabályra mutat; új `zaro-uzenet-c` horgony; `descriptions.json`. **`as-report-bug`:** az irányító tábla `05`–`08` + ciklusvég (`09` / `09a`–`09c`, mai nevek); Ág 1 / 4. pont és a záró üzenet: az olvasó fázis lezártsága dönt; Ág 2 / 5. `git switch -c <a 4. pont szerinti ágnév>`. **Későbbi ciklus (`D151`):** az IP1 5. szabálya → `later-cycles-input.md` (új horgony `#IP5-kesobbi-ciklus-formatum`, új táblasor, nyitva maradhat a fázis lezárásakor), a `01` új szakasza (gyűjtés minden ciklus-mappából, felajánlás egy kérdésben, jelölés a forrásban, a commit viszi) és a mód-detektálás 3. lépése; a WB2 „későbbi ciklusé” mondata; a `write-scope-check.py` nem változott (a mappán belül). `ale-spec-directory-structure.md`: a `synchronize-cycle` sora, új `reopen-on-input.md` és `later-cycles-input.md` sor, az `input-from-prev.md` sora. **Mérve:** a telepített `02` (hu 807 / en 809 sor) a blokkot a belépő szakasz végén hordozza, a STOP-mondat „és nincs nyitott bemenet” kitétellel; tokenek feloldva tíz telepített skillben mindkét nyelven; eldobható repóban (`cycle-07-demo`: `02-spec` → `03a-code-plan` → `Rögzítve` hibajegy → a `02` újranyitása és zárása) a lánc-ellenőrzés első sora előtte `03a-code-plan`, utána `02-spec` — vagyis a `03a` újranyit. **Kapuk:** `lang-parity-check.py` default + `--strict` ✓ (91 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py --check` ✓ (ágens nem változott), telepített `as-quick-flow` 443 (hu) / 445 (en), változatlan. **Nyitva:** a doksi (`P6.8`; a `docs/*/cycle-artifacts.md:70` még a roadmapot nevezi meg a későbbi ciklus tételére — `P6`); a két skill élő próbája (`P9`); `09c` → `09b` (`P10b`), `as-merge-deploy-test` (`P4`).
- **2026-10-01 — `P10b` A része (a validálás hurka az `as-validate`-ben) kész:** mindkét nyelven. **Hurokszabály** (`shared-*/validate-loop.md`, `validate-round.md`, `validate-steps.md`, `07`): a kör-szerkezet marad (gyors kör, utána teljes megerősítő kör, PASS csak teljes körből); a leállás legfeljebb három javítási kísérlet egy közös számlálón; a hét nem javítható eset zárt listája azonnali megállással; minden megállás egy úton (VD5): hibaleírás, `--result STOP`, a marker le, commit, a konzolon a teljes folytató prompt (`lang/*/07-validate.md#megallas-folytatas-uzenet`, a `VD5-eszkalacio-uzenet` helyett) — a tervezési dokumentumok státusza nem változik. **Két hívói paraméter** a `07` paramétertáblájában (`kör-mappa: pr-validate`, `javíthat: nem`), a blokkokban `<val-mappa>` / `<val-folder>`. **Munkalista:** `round-NN/validate-task.md` (új horgony `#validate-task-sablon`); a `tasks.md` javító-szekciói és a három `status-keys.json` kulcs kivezetve; a javító ágensek a munkalistából dolgoznak, a kör `check-log.md`-jébe naplóznak, a `tasks.md`-hez nem nyúlnak (a marker `Validálásra kész [validate-loop]`). **Két kapu a javítás után:** `write-scope-check.py` `--snapshot` / `--compare --round-dir` (új: a ciklus mappájában csak a saját kör-mappa írható, a pipeline-fájlok tiltottak) és `contract-guard.py` (`SUSPECT` → visszaállítás + megállás; a `TMF-NN` tételek is). **Új ágens:** `test-reviewer` (+ `lang/*/test-reviewer.md`, gemini JSON, `descriptions.json`, `models.json`), a `07` új `4/C` lépése a zöld teljes kör végén. **Statikus lista:** új `## Statikus és biztonsági ellenőrzések` a `conventions.md` sablonban és a `00` interjújában, új `static-checks.py`. **Scriptek:** `failure-counter.py` (JSON-mód: `--round-type`, `--max-fixes`, `--max-recur`, `STOP`, `exit 3` / `4`; a markdown-mód változatlan), `round-log.py` (`--round-base` a riport mappájából, `final`, a `TMF-NN` link, a `--round-type` kiírása), `round_report.py`, `validate-gate-check.py` (`--folder`, `--require-test-review`, a régi javító-szekciók literál névvel, a `STOP` nem kör), `report-gate-check.py` (`pr-validate/`), `cycle-status.py`, új `failed-validation.py` (`next` / `list` / `close`). **Olvasók:** `06`, `08`, `09`, `09a`–`09c`, `reviewer`, `test-runner`, `implement-fixer`, `review-fixer`, `fix-mode-implement`; `ale-spec-directory-structure.md` (a két új script és az ágens sora), meta-prompt (script-tábla, ágensek). **Mérve** (scratch): a számláló (teljes FAIL → gyors PASS → teljes FAIL → … → `exit 3`; három bukás ugyanazon itemmel `exit 4`; `STOP` után nulláról; a markdown-napló a régi korlátokkal), az írás-hatókör kapu (kód, teszt, saját kör-mappa → `CLEAN`; `tasks.md`, más kör, riport, pipeline-fájl, más ciklus → `OUTSIDE`), egy `pr-validate/` hurok a `round-log.py` + számláló + `validate-gate-check.py --folder pr-validate --require-test-review` láncon, a `contract-guard.py` a táblából hiányzó `TMF-02`-re `SUSPECT`, a `failed-validation.py` sorszáma és lezárása, a `static-checks.py` öt esete; a `test-reviewer` mind az öt platformon települ, a telepített `07` (hu 1302 sor) tokenjei feloldva. **Kapuk:** `lang-parity-check.py` default + `--strict` ✓ (93 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py` (írás) + `--check` ✓; a quick-flow nem változott (443 / 445). **Nyitva:** a B rész (`as-validate-quick-flow`), a C rész (CI, `AS_SONAR_SCAN_CMD`, `09c` → `09b`, `Failure handling`, PR-komment); a `validation-failure-input.md` blokk és a `cycle-status.py` hibaleírás-sora nem az A része; a doksi a `P6`-é (`self-healing-loops`, `quality-gates`, `cycle-artifacts`, `skills-and-agents`, `process-diagram`, `model-selection`, `conventions` — és az `ale-spec-directory-structure.md` `test-report/` fája). **Megfigyelés:** végrehajtás közben a `lang/*/07-validate.md` és a `status-keys.json` egy-egy korábbi állapota visszakerült (a régi horgony és a három kulcs) — kívülről írt változásnak tűnik; visszaállítottam, a kapuk utána futottak.
- **2026-10-01 — `P10b` B része (`as-validate-quick-flow`, quick-flow, a hibaleírás bemeneti blokkja) kész:** mindkét nyelven. **Új skill:** `skills-{hu,en}/validate-quick-flow.md` (`as-validate-quick-flow`) a három `validate-*` blokkból, saját paramétertáblával (`spec-plan.md` a terv és a spec helyén; tesztek: a `conventions.md` projekt-szintű táblája a `Validálási kategóriák` mezőre szűrve, `--dry-run` felosztással gyors/nehéz menetre, `--append`; `RUN1` a felsorolt kategóriákon; fogadó: a quick-flow, `/as-quick-flow input: @…/failed-validation-NN.md`; PASS: `tasks.md` → `Kész`; DoD-kapu, `test-reviewer`, teszt-riport kapu nincs; commit a `conventions.md` formátumával), `lang/*/validate-quick-flow.md#zaro-uzenet`, `descriptions.json`; a `reviewer` / `implement-fixer` / `review-fixer` `called_by`-ja + gemini JSON. **Quick-flow:** a `reviewer`-lépés (`:233`) helyén a kötelező mutató, a `:261` ágens-sor és a frontmatter `reviewer` sora ki; a 3. fázis a `tasks.md`-t `Validálásra kész`-re zárja; a „nincs validate / hurok” mondatok igazítva; a bemeneti szabály (`D119`/`D127`) a „Hívás-alakok” sorába olvadt; a `QF23` két mező egy sorban (`f_validation_categories` · `f_dev_test_categories`, szekció `test_categories` a `merge_tests` helyett). **Hibaleírás-bemenet:** új `shared-{hu,en}/validation-failure-input.md` (VF1–VF3, a MIKOR a `reopen-on-input.md`-é), beemelve: `02`, `03a`, `03b`, `04`, `06`, `08`; a `#megallas-folytatas-uzenet` a quick-flow parancsát is ismeri. **`MT1`:** a quick-flow ág három értéket fogad el (`+ Validálásra kész`). **Scriptek:** `validate-gate-check.py` (quick-flow ág: belépő, DoD nélkül, `RUN1` a mezőből, régi mezőnév is), `cycle-status.py` (a quick-flow validálás fázis-sora, `N/A` a régi `Kész` ciklusnál; fejléc: hibaleírások mindkét flow-ban és a quick-flow körei), `run-tests.py` (a `--table-source conventions` futás a ciklus `test-report/` fája alatt ciklus-bizonyíték: helyes `{phase}` és `cycle`; a projekt-szintű tábla a szekció alfejezetében is megtalálható — a `00` sablonja `### Projekt-szintű futtatási tábla` alatt tartja, a régi parser ott üres táblát látott), `ci-run-review-merge.sh` CE5 olvasója az új mezőnévre (szerkezet változatlan). **Közös blokk javítás:** a `validate-steps.md` 3. lépésének parancsa `--append`-et kapott — enélkül a nehéz menet felülírta a gyors menet `results.json`-ját, és a `RUN1` a gyors kategóriákat hiányolta volna (a `07`-et is érintette). **Mérve:** telepített `as-quick-flow` 441 (hu) / 443 (en) (előtte 443 / 445), `as-validate-quick-flow` 1109 / 1111, `as-07-validate` 1301 / 1305, tokenek feloldva; mind az öt platformon települ; eldobható projektben (`cycle-03_quick-flow_demo`, sablon-alakú `conventions.md`, `Nyitott` hibaleírás): belépő kapu, `--dry-run` felosztás (`REPORT_PHASE_DIR=validate/round-01`), gyors + nehéz `--append`, kör-zárás, `RUN1` zöld és hiányzó kategóriára bukás, `nincs` / régi mező / hiányzó mező, teljes flow regressziója; `cycle-status.py` (konzol + `--write`) a hibaleírással és a körökkel. **Kapuk:** `lang-parity-check.py` default + `--strict` ✓ (96 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py` (írás) + `--check` ✓. **Nyitva:** a C rész (CI, `ci-run-skill.sh` a ciklus típusa szerint, `09c` → `09b`, a skill-szám); a `D124` a `P12`-é; a doksi a `P6`-é (`lightweight-flow`, `self-healing-loops`, `cycle-artifacts`, `skills-and-agents`, README-k).
- **2026-10-01 — `P10b` C része (a CI / PR köre) kész — a `P10b` lezárva, a `Q38` és a `Q39` nyitva:** **Script (`ci-run-review-merge.sh`, újraírva):** a fejlécben lépés-kód tábla (`CE1`, `CE2`, `CE-PRE`, `CE9`, `CE4`, `CE4/b`, `CE5`, `CE6`–`CE8`, `CE-FAIL`, `CE-ID`, `CE11`, `CE13`, `CE14`; a `CE3`, `CE10`, `CE0`/`CE15` a termékből kikerült); `CE4` merge (ütközés → hibaleírás + `exit 2`) → `CE4/b` → `CE5`: a kihagyás döntése (`Skip PR validation if unchanged` + `pr-round.py skip`, `skipped.md`), különben `ci-run-skill.sh as-validate --folder pr-validate` (forkos PR-en `--no-fix`) az `AS_VALIDATE_TIMEOUT` alatt, utána a CI saját írás-hatókör kapuja (a CI saját írásai `--keep`-pel; sértésnél a validálás commitjai visszavéve, hibaleírás, `exit 2`), javítás után vagy nyitott `ds22`-leírásnál a `ds22-gate-check.py` (bukás → hibaleírás a `08`-nak, `exit 2`; zöld → `close --ds22`) → `CE6` (a javítás fájljai a pillanatkép-különbségből) → javítás után PR-komment + értesítés zölden is → `CE7` → `CE8`; `CE-FAIL`: léptetés vissza, bizonyíték, piros pipa, PR-komment a folytatással, értesítés a leírás útvonalával; `TERM`/`INT` → a bizonyíték felkerül. A `Failure handling` ága, az `AS_REVIEW_TIMEOUT` és az `AS_SONAR_SCAN_CMD` megszűnt (felülbírálás nem kellett: a scanner a pipeline képéből a statikus listából hívható). **Új `prompts/scripts/pr-round.py`** (`skip`, `verdict`, `comment`, `describe` — merge-ütközés, `ds22`, írás-hatókör —, `open-ds22`; a szövegek új `ui` kulcsokból: a hibaleírás fejlécei és mondatai, a PR-komment, a `skipped.md`). **`ci-run-skill.sh`:** `as-validate` a ciklus típusa szerint (`as-validate-quick-flow` is), `--folder` / `--no-fix` a prompt-nyelven (a telepítő új `__BS_PROMPT_LANG__` helyőrzője), a verdikt `pr-round.py verdict` + `validate-gate-check.py --require-review` (teljes flow-ban `--require-test-review`); az `as-review` és a `--require-ci-review` ki; az `as-merge` kapuja a `pr-validate/`-ből. **`validate-gate-check.py`:** a `ci-code-review.md` ága és a `--require-ci-review` ki; `--review-only --folder pr-validate` a `skipped.md` mellett a `validate/` utolsó körét nézi. **`failed-validation.py`:** a `ds22`-ből született leírást az alap `close` kihagyja, a `--ds22` csak azt zárja. **`post-merge` kivezetve:** `run-tests.py` (WARN, az érték kiesik, a csak így jelölt sor kimarad, a `--phase post-merge` megszűnt), `analyze-gate-check.py` PH1, `report-gate-check.py`, `cycle-status.py` (a VP2-sor helyén a PR köre), `03b`, `quality-check-plan-test`, `lang/*/quality-check-plan.md`, `08`, `cycle-status` skill. **Skillek:** a `09b-review.md` törölve, a `09c-merge.md` → `09b-merge.md` négy lépésre írva (mindkét nyelven); `09a`, `00` (+ `lang`: `Skip PR validation if unchanged`, a `Post-merge tests` és a `Failure handling` ki, új kérdés-horgony), `lang/*/09-merge.md`, `reviewer` (+ gemini JSON), `validate-round.md`, `conventions-change.md`, `report-bug`, `synchronize-cycle`, `quick-flow` (azonos sorszám), `descriptions.json`, `ale-spec-directory-structure.md`, meta-prompt (13 skill). **Pipeline:** új `prompts/ci/pipelines/github-pr-round.example.yml` (a token legszűkebb jogai, forkos PR, `timeout-minutes` a × 4 + tartalék szabállyal). **Mérve** (scratch, központosított telepítés, bare `origin`, hamis `gh`/`claude`, a skill kimenetét szkript játssza, a kör-kapu csonk): `--local --dry-run` → `exit 0` a kihagyás döntésével; kihagyás → `skipped.md` + `VERSION` push, pipa, merge; egy javítás után zöld → komment (1 kísérlet, `MF-01`, a módosított tesztfájl), a javítás a commitban; nem javítható megállás → `exit 2`, komment a folytató paranccsal; kimerülés → `exit 1`; merge-ütközés → leírás + `exit 2`; írás-hatókör sértés → `exit 2`; `ds22` bukás → leírás, a következő körben `close --ds22`; forkos PR → `javíthat: nem`, push nélkül, `exit 1`; `pr-round.py skip` kilenc esettel; `ci-run-skill.sh --selftest` zöld, `en`/`hu`/bedrótozatlan prompt-nyelv; `run-tests.py` régi `post-merge` sorral WARN + kihagyás; a PH1 `--plan-only`-ban FAIL, olvasáskor javaslat; a merge-kapu a `skipped.md` mellett; öt platformon települ. Telepített méret: `as-quick-flow` 441 / 443 (változatlan), `as-09b-merge` 257 / 259, tokenek feloldva. **Kapuk:** `lang-parity-check.py` default + `--strict` ✓ (95 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py` (írás) + `--check` ✓. **Nyitva:** `Q38` (körönkénti push — a skill egy lezáró commitot ír), `Q39` (a telepítő nem törli a megszűnt skillek mappáit); a valódi ágenssel futó PR-kör és a helyi `07` próbája a `P9`-é; a `09` (`as-review-and-merge`) még a `VP2`-t, a `--phase post-merge`-et és a `Post-merge tests` mezőt használja, a `ci-run-skill.sh as-review-and-merge` kapuja a `post-merge/`-et — a `P4`-é (a `phase_post_merge` kulcs addig marad); a doksi (`centralized-ci.md` lépés-tábla, becslési szabály, fork, `docs/`, `README*`, `demo/`) a `P6`-é.
- **2026-10-01 — `P10b` kész** (A + B + C rész, a részletek a fenti napló-sorokban); végrehajtás közben
  eldöntve: `Q38` → `L17-D152` (a bizonyíték a végén, leállításkor és időkorlátnál), `Q39` →
  `L17-D153` (a telepítő törli a megszűnt skilleket, a `P4`-ben).
- **2026-10-01 — `P12` kész:** a jegyzet pontjai, mindkét nyelven. **Script:** új `prompts/scripts/main-ahead-check.py --skill <név> [--cycle …] [--ci]` — `git fetch origin <fő branch>` (hálózati hiba → figyelmeztetés, `exit 0`), `git rev-list HEAD..origin/<fő branch>`; remote nélkül a helyi fő branch-csel vet össze (párhuzamos worktree-ciklusok); előrébb jár → a tény, a legújabb öt commit, a kimásolható `/as-synchronize-cycle input: @specs/<ciklus>` parancs és a felajánlás, `exit 1`; a kivételek a scriptben, a normalizált skill-névből (`as-` és fázisszám nélkül: `synchronize-cycle`, `merge`, `review-and-merge`, `merge-deploy-test`, `init-project`, `add-cycles`, `brainstorm`, `report-bug`, `export-doc`, `run-tests`), a `cycle-status` csak figyelmeztet (`exit 0`); CI: `--ci`, `AS_CI_RUN` (a `ci-run-skill.sh` mostantól az ágens-futásra állítja) vagy a szabványos CI env varok; No-VCS (nem git munkafa, vagy a `Verziókezelő` mező „NINCS” / „NO”) → `exit 0`; a fő branch-en állva `exit 0`. A szövegek a `status-keys.json` új `ui` kulcsaiból (`mac_*`) — a `lang/*/context-check.md` horgony helyett, a `pr-round.py` mintájára. A telepítő `*.py`-söprése viszi (mind az öt platform közös útja; claude-on mérve). **`context-check`:** két sor a felfüggesztés szabálya után (a script hívása `--skill`-lel és `--cycle`-lal; `exit 1` → STOP, a kimenet szó szerint, igen esetén a szinkronizálás meghívása, ha a platform engedi). **`L17-D124`:** `05` „Mikor marad el a kérdés” első pontja (csak `Must fix` → nincs kérdés, azonnal indul; kivétel a „döntésed kell”), a quick-flow `analyzer`-sora (beolvasztva), `validate-loop.md` `#loop-core` (a `Must fix` javítása sosem kérdez; a felhasználóhoz csak a nem javítható esetek fordulnak, köztük a 6.). **`L17-D125`:** `validate-loop.md` (a VD3 után: a tesztet az implementálás logikája írja, mit írhat a javító kör, a határon kívüli teszt a 4. nem javítható eset → `02` / `03b`), `implement-fixer` (új 5. pont, az eszkalációs jelzés második alakja), `test-reviewer` (új (d) összevetés, `Must fix`); gemini JSON. **Mellékesen:** `ale-spec-directory-structure.md` script-sora és `context-check` sora, a meta-prompt script- és blokk-táblája. **Mérve** (eldobható repók, bare `origin`): nem jár előrébb → `exit 0`; két commit előrébb → `exit 1` a ciklus-mappát az ág nevéből feloldva; `cycle-status` → figyelmeztetés, `exit 0`; tíz kivételes skill-név → `exit 0`; `AS_CI_RUN` / `CI=true` / `--ci` → `exit 0`; elérhetetlen remote → figyelmeztetés, `exit 0`; remote nélkül helyi `main` előrébb → `exit 1`, utána merge → `exit 0`; a fő branch-en → `exit 0`; nem git mappa és „NINCS” / „NO” mező → `exit 0`; `master` tartalék → `exit 1`; `--skill` nélkül `exit 2`; a telepített angol példány angolul ír. Telepített `as-quick-flow` 443 (hu) / 445 (en) (előtte 441 / 443). **Kapuk:** `lang-parity-check.py` default + `--strict` ✓ (95 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py` (írás) + `--check` ✓. **Nyitva:** a `09a` (`as-create-pr`) a döntés listája szerint nem kivétel — előrébb járó fő branch-nél megáll; a doksi a `P6.8`-é; a quick-flow angolul pontosan a 445-ös korláton áll.

- **2026-10-01 — `P4` kész (+ a `P11` két dev-teszt tétele):** a PR nélküli ciklusvég `as-merge-deploy-test`, mindkét nyelven. **Skill:** `skills-{hu,en}/09-merge-deploy-test.md` (a `09-review-and-merge` helyén) — doc-sync-ellenőrzés (csak teljes flow) → a fő branch behozása, kód- vagy teszt-változásnál STOP és vissza a `07`-re (merge előtti tesztkör nincs, `L17-D109`) → `version-bump.py` a deploy ELŐTT, commitolva → ha van deploy-szekció: megerősítés (`D68`), deploy (`deploy.log` + `deploy-log.md`), health-check a rollout-időkorlátig és a futó verzió egyezése, dev-teszt (teljes flow: `run-tests.py --phase dev-test`; quick-flow: `--table-source conventions --only …` a `spec-plan.md` dev-teszt kategóriáiból, `D118`), riport-kapu → megerősített beolvasztás, a ciklus ágának törlése a verifikáció mögött → roadmap, `cycle-status.md`. **Bukás** (`D72`, `D120`): a bizonyíték marad → a teszt-környezet visszaáll → `version-bump.py --restore` → `failed-validation.py next --folder dev-test` + hibaleírás → commit a ciklus ágára → `notify.py` → a folytató prompt; a `main` érintetlen. A deploy nélküli projektben a lépés kimarad (`D64`). **Sablon és kulcsok:** `lang/*/00-init-project.md` új `## Deploy a teszt-környezetre` / `## Deploy to the test environment` szekció (hét mező, a visszaállító parancs nélkül a deploy nem indul), új `deploy-kerdes` horgony, a `00` skill kérdése (DP1, csak `PR submission: no` mellett) és új 9.b ellenőrzése, a `Riport-fázisok` leírása a `dev-test`-tel; `lang/*/09-merge.md`: új horgonyok (`deploy-megerosites`, `deploy-naplo-sablon`, `dev-teszt-bukas-uzenet`), a `L13-D1-pr-kotelezo` / `-felesleges` horgony `pr-kotelezo` / `pr-felesleges` lett (a `09a` beemelője is). **Terv-oldal:** a `03b` és a `quality-check-plan-test` + `lang/*/quality-check-plan.md` PH1-pontja három értéket nevez (`dev-test` csak deploy-szekció mellett). **Átnevezés:** `as-review-and-merge` → `as-merge-deploy-test` a skillekben, a `lang`-ban, a `descriptions.json`-ban, a `08` `next:` mezőjében, a `09a`/`09b`/`00`/`validate-quick-flow` hivatkozásaiban, a `main-ahead-check.py` kivétel-listájában; a `ci-run-skill.sh` `as-review-and-merge` ága és a `post-merge/` kapuja kikerült (a központosított út a PR-es ágat hajtja). **Mérve:** a telepítés mind az öt platformon (`as-09-merge-deploy-test` mappa; a Copilotnál `as-merge-deploy-test.instructions.md`), tokenek feloldva (479 / 481 sor); a megszűnt skill régi telepítése frissítéskor mind az öt platformon törlődik naplósorral, a felhasználó saját mappája érintetlen (`L17-D153`); `run-tests.py --phase dev-test`: `—` parancsnál `exit 3`, kitöltött deploy-szekciónál lefut és a `test-report/dev-test/results.json`-t írja; a `version-bump.py --restore` a commitolt léptetést is visszaállítja (a nyom a léptetés előtti `HEAD`-et rögzíti). **Kapuk:** `lang-parity-check.py` default + `--strict` ✓ (95 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py --check` ✓, telepített `as-quick-flow` 443 (hu) / 445 (en), változatlan. **Nyitva:** a doksi (`P6.3`, `P6.6`, `README*`, `ale-spec-directory-structure.md`, `quick-start`, `routes` — a régi névre még mutatnak); a meta-prompt (`P9`); a valódi deploy-futás próbája (`P9`: `--phase dev-test` deploy-szekcióval és anélkül).
- **2026-10-01 — `P5` kész (+ a `P11` 10.2.1 tétele):** a `plan.md` három táblája a doksiban, mindkét nyelven. `docs/{hu,en}/cycle-artifacts.md`: új `10.2` (bevezető a két kérdéssel és az összefoglaló táblával; `10.2.1` Fordított lefedettség — szerep, felépítés, támogató-jelölés, opcionális harmadik oszlop, három út, `S3`/`SC2`/`SC3`/`C1`; `10.2.2` Spec-lefedettség — `TS-NN` kötelező, `Szint`, `C3`/`TS7`; `10.2.3` Gépi futtatási tábla — kilenc oszlop csapdákkal, `{round}` / `{phase}`, `Környezet` (`EV2`–`EV5`), a `Fázis` három értéke és a régi jelölések, példa-tábla négy sorral `dev-test`-tel, `TP4/b`/`PH1`/`RUN1`), a `plan.md` cella rövidítve; kereszt-linkek: `full-flow` 4.2, `self-healing-loops` (új `SC2`·`SC3` kapu-sor), `living-docs` 11.3; az oldalindexek és a nyitólapok sora. A példa semleges (útvonal-szintű jogosultság egy fordított proxyban, `<host>`). Mérve: az új szakaszban nincs lista-hivatkozás és „próza”; `docs-tree-check.py` ✓. **Megfigyelés:** a `docs-tree-check.py` slug-képzése a `—`-t tartalmazó fejlécnél (`11.3 test-runs/ — …`) egy kötőjelet ad, a GitHub kettőt — ezért a `living-docs` 11.3-ra horgony nélkül hivatkozik a doksi. **Nyitva:** a `cycle-artifacts.md` többi sora (régi `post-merge`, `code-review.md`) a `P6`-é.
- **2026-10-02 — `P6` kész:** a doksi az 5., 7., 8. témához és a 3.9–3.15 teendőihez, mindkét nyelven, öt párhuzamos csoportban. `centralized-ci.md` (a PR köre `CE4`→`CE5`, lépés-kód tábla, kihagyás, forkos PR, jóváhagyás-ajánlás, ágens-biztonság, időkorlát-szabály); `self-healing-loops.md` 4.4–4.6 + `quality-gates.md` (új 18., 19.) + `model-selection.md` (`test-reviewer`); `cycle-artifacts.md`, `conventions.md`, `ale-spec-directory-structure.md`; `alespec-sdlc.md`, `full-flow.md` (új 4.4, 4.5), `process-diagram.md`, `lightweight-flow.md` (új 5.7); `skills-and-agents.md`, `quick-start.md`, `installation.md`, `README*`. **Pótolva a doksi miatt:** a `pr-round.py comment` javító commit után a `git pull` mondatát is kiírja (új `pr_c_pull` `ui` kulcs, hu + en), mert a doksi ezt állítja. **Nyitva a `P7`/`P8`-ra:** a meglévő `L13`/`L15`/`L16` hivatkozások, a `7/<betű>`, a „próza”; a `README*` további szakaszainak átnézése régi `VP2` / `9c` hivatkozásra. Kapuk: `lang-parity-check.py` default + `--strict` ✓, `docs-tree-check.py` ✓ (18 fájlpár), `sync-gemini-agents.py --check` ✓.
- **2026-10-04 — `P7`, `P8`, `P9` kész (a teljes kör lezárva, az élő ágens-futásokat kivéve — lásd a `-tasks.md` nyitott pontjait):**
  - **`P7`.** A termék minden fájlja (0.1) tiszta a `list<NN>`, `improve-list`, `meta-improve-prompts`,
    `L<NN>-D<nn>` és `7/<betű>` hivatkozásoktól; ahol a hivatkozás indoklást hordozott, a tartalom
    maradt. Az `ale-spec-directory-structure.md` két sora (`L17-D2`) törölve. A csupasz azonosítók
    (`L17-D114`): a definíció nélküli döntés-hivatkozások (`D3`–`D13`) kikerültek, a script saját
    ellenőrző-azonosítói (`D1`/`D2` az `analyze-gate-check.py`-ban, `G1`), a `CE` kódok (táblájuk a
    script fejlécében és a `centralized-ci.md`-ben él), a kérdés-azonosítók (`Q01`–`Q03`) és a
    fázis-/csomagnevek maradtak.
  - **`P8`.** A „próza” / `prose` szó minden előfordulása kicserélve a csere-szótár szerint
    (`L17-D35`), a tükörfordítások (`L17-D48`): `Validált alap` → `Elemzett állapot`,
    `diagnoszta-kör` → `elemzés`, `artefaktum-tulajdon` → `fájlhatár`, `artefaktum-hang` → `a
    dokumentum hangja`, `marker-helyesség`, `címzett-ítélet`, `horgony-szimbólum`.
  - **`P9`.** Új repó-karbantartó kapu: `prompts/scripts/product-text-check.py` (`PT1`–`PT5`,
    `L17-D116`; a telepítő nem másolja) — a teljes terméken PASS (302 fájl, 0 találat). Teljes
    kapu-futás zöld: `lang-parity-check.py` (default + `--strict`), `docs-tree-check.py`,
    `sync-gemini-agents.py --check`; a telepített `as-quick-flow` angolul 445, magyarul 443 sor
    mind az öt platformon (`L17-D119`); mind az öt platform × két nyelv telepítése `exit 0`, a
    telepített kimenetben nincs belső hivatkozás és nincs feloldatlan INCLUDE-marker. Szkript-szintű
    próba egy eldobható projektben: a `run-tests.py` `--phase dev-test` deploy-szekcióval fut és
    nélküle `exit 3`; a régi `post-merge` cella WARN-nal kiesik; egy három körös validálási riport
    (`round-log.py`, `failure-counter.py`) magyarul, kódok nélkül, körönkénti review-linkkel; a
    `write-scope-check.py` a ciklus mappáján kívüli módosításra `OUTSIDE` (`exit 1`), tisztára `CLEAN`.
  - **Mérés közben talált hibák, javítva:** (1) a `lang/en/00-init-project.md` végén egy magyar
    nyelvű, duplikált `statikus-ellenorzes-kerdes` horgony állt (a `P10b` C részéből) — törölve;
    (2) a `run-tests.py` a kifejezetten megadott `implement, validate` cellát tévesen legacy-ként
    figyelmeztette — a három explicit alak kikerült a legacy-szavak közül.
  - **Meta-prompt:** a workflow-leírás (`09` = `as-merge-deploy-test`, a PR nélküli ág a dev-tesztig
    tart), a fájl-tábla, a script-tábla, a `post-merge` kivezetése, a `list17` bekezdés és a
    „Bármit is módosítasz” 7. pontja (a termék szövege nem hivatkozik belső anyagra).
  - **Régi, e kör előtti eltérés (nem ennek a körnek a hibája, nem javítva):** az
    `acceptance-check.sh` két sora (`nincs feloldatlan nyelvi token`, `0 magyar ékezet az en fákon`)
    már a kör előtt sem volt zöld — a telepített scriptek docstringjeiben `<sec:…>` literálok, az
    `en` fákban pedig a scriptek magyar kimeneti literáljai (`downstream-hatás:`, `MEGJEGYZÉS`,
    `előző:`, `FAIL (megállt)`) állnak.
  - **Élő próba (2026-10-04, telepített `claude`/`en`, eldobható projekt, külön ágens):** a `03a`
    teszt-kérdés és teszt-szekció nélkül zár, a kapu zöld; a `03b` az E2E-kérdéssel indul; a
    fájl-módosítási kérés `[P-…]` bejegyzés lett, a fájl érintetlen; a mappán kívüli módosításra a
    `write-scope-check.py` megállít. **Megfigyelések (nyitott, nem e kör hibái):** az
    `analyze-gate-check.py` a `127.0.0.1:8000` alakú szöveget `fájl:sor` horgonynak olvassa (`A2`
    téves találat); a scriptek kimenete a `--prompt-lang en` telepítésben is magyar; a `03a` nem
    mondja meg, milyen spec-forrást nevezzen meg egy tervezés közben érkezett kérés `[P-…]`
    bejegyzése (az ágens a `supporting` forrást használta, a kapu elfogadta).
- **2026-10-04 — a három élő futás (külön ágensek, telepített `claude`/`en`, eldobható projektek).**
  - **`as-report-bug` + `as-synchronize-cycle`:** minden forgatókönyv lefutott (Ág 1 teljes és quick-flow,
    Ág 2, A/B/C ág, „nincs teendő”). Javítva: az RP1-kapu a friss hibajavító ciklus mappáján `exit 2`-t
    ad (a skill most kimondja, hogy ott ez nem hiba); a quick-flow ciklus sora az irányítási táblában;
    remote nélkül az ág „nincs pusholva” (rebase); az olvasó fázis „lezárt” definíciója.
  - **Analyze (két iteráció) + quick-flow + `as-validate-quick-flow`:** lefutott. Javítva:
    `round-log.py close` a teljes kör típusát tévesen `gyors`-nak írta (a fej átírása után elcsúszott
    eltolás) — most a blokk fejlécéből jön; egy zöld gyors kör nem állítja a riport státuszát `PASS`-ra;
    a `validate-gate-check.py` elutasítja, ha az utolsó `PASS` futás nem teljes kör; a lezáró commit nem
    vitte a hurok kód- és tesztjavításait (`git add -u` + az új fájlok név szerint); az
    `analyze-gate-check.py` szakasz-értelmezője a kódblokkon belüli `###` sort címsornak vette (hamis
    `Must fix`); a lefedettségi tábla a DoD-szöveg nyitó backtickjét levágta; a riport-kapu (`RC4`) a
    korábbi iteráció azonosítóinak igazolását hamis hiányként jelezte; az angol `05` skill a fixer
    `downstream-hatás` / `kapu` mezőit magyar névvel és értékkel követelte (az ágensek angolul adják);
    `--final "FAIL (megállt)"` ↔ `"FAIL (stopped)"` ellentmondás (a script most mindkettőt elfogadja, a
    projekt nyelvén írja); a megosztott blokkok fejléc-kommentjében a `-->` lezárta a kommentet, és
    `` ` marker). `` sor került a telepített skillekbe; megkettőzött mondat az `04` skillben;
    `<FÁZIS-TAG>` az angol skillekben; `cycle-folder` ↔ `round-folder`.
  - **A PR köre valódi ágenssel — NYITVA, a Felhasználó döntése kell.** A `ci-run-skill.sh`
    `claude-code` ága `claude -p … --permission-mode acceptEdits`-t hív engedélylista nélkül: a CI-ágens
    nem futtathat shell-parancsot (a kapu-scripteket sem), ezért az első kör `exit 2`-vel megáll; a
    projekt `.claude/settings.json`-ja egy nem megbízott checkoutban figyelmen kívül marad. Az
    engedélylista (mely eszközök, mely parancsok) biztonsági döntés, a script fejléce is „a három nehéz
    rész” egyikének nevezi; a próbát egy széles listával nem futtattuk. Közben javítva: a PR köre a
    `Kész` státuszú `tasks.md`-t is elfogadja (`--folder pr-validate`), a PR körében a commitolatlan
    verzió-léptetésről nem kérdez, a megállás PR-kommentje megmondja az okot (`pr-round.py`).
- **2026-10-04 — a PR köre valódi ágenssel (a Felhasználó kérésére).** A `ci-run-skill.sh` `claude-code` ága
  szűk engedélylistát kapott (fájl-eszközök, `python3 *`, csak helyi git-műveletek; bővítés az
  `AS_CI_ALLOWED_TOOLS`-szel; doksi: `centralized-ci.md`). Hamis `gh`-val és helyi bare `origin`-nel a valódi
  `claude -p` mellett lefutott: zöld kör, kihagyás, javítható teszthiba, javítható review-hiba, nem javítható
  eset, merge-ütközés, forkos PR, helyi `as-validate`; az engedélylista minden forgatókönyvhöz elég volt.
  Javítva: a belépő kapu parancsa a skillekben `--folder <val-folder>`-t kap (enélkül a `Kész` státuszú
  `tasks.md`-t elutasította); a PR-komment csak akkor mondja, hogy „a CI javító commitot küldött”, ha az
  tényleg felkerült. **Ismert, nem javított:** a scriptek által írt gépi mezők (`version-bump.json` `reason`,
  `failure-counter.json` `note`) és a pipa-leírások magyarul íródnak angol telepítésben is.
- **2026-10-04 — a „nem javított” megfigyelések javítva.** A CI-scriptek által írt szövegek a projekt
  nyelvén íródnak (`ci-status.sh` pipa-leírás, a bizonyíték-commit üzenete és a megállás-leírás — új `ui`
  kulcsok: `ci_*`; `ui_text` segéd a scriptekben), a gépi mezők is (`version-bump.json` `reason`,
  `failure-counter.json` `note`). A `run-tests.py` `text` formátuma érti a Python `unittest` kimenetét
  (`Ran N tests`, `FAILED (failures=…, errors=…, skipped=…)`), így a 0 teszt FAIL. Az `analyze-gate-check.py`
  `A2` ellenőrzése a `host:port` alakot (`127.0.0.1:8000`) nem olvassa `fájl:sor` horgonynak. Az
  `acceptance-check.sh` kilenc sora zöld (a scriptek docstringjei és a scriptek idézett magyar literáljai
  kivétel). **Továbbra is magyar:** a scriptek konzol-kimenete és `--help`-je (tervezett).
