<!-- Forrás-jegyzet: a validálási KÖR közös leírása — a megszakadt futás kezelése, a
     kör-típusok (teljes / gyors), a riport-mappa és a kör megnyitása, a kör lezárása
     és a `validation-report.md` riport. A 07-validate és a validate-quick-flow skill emeli be (build-time
     INCLUDE), HORGONYONKÉNT: a három horgony a skill szövegének három, egymástól
     elválasztott helyére kerül, a skill sorrendjében. A szöveg flow-semleges; ahol a
     validáló skillek eltérnek (a kör mappája, a terv fájlja, a tesztek forrása, a PASS
     státusz-írása, a DoD-kapu), a hívó skill paramétertáblájára mutat.
     Egy helyen szerkeszd. -->
<!-- ANCHOR:round-interrupted -->
## Megszakított futás kezelése

A validáció bármikor megszakadhat. Újraindítás (ismételt futtatás) esetén:
1. **Idempotens futás**: Kezdd elölről a validálási lépéseket — **a folytatás első köre mindig teljes kör** (VD10), mert nem tudhatod, mi futott le épen a megszakadás előtt. Ha a korábbi futás naplózott már valamit a `test-report/<val-mappa>/validation-report.md`-be (a `<val-mappa>` a hívó skill paramétertáblája szerint `validate` vagy `pr-validate`), az az előző (félbeszakadt) futásnak tekintendő: **olvasd el az utolsó `## <sec:round> N` blokkot** — ebből látod, meddig jutott (mely lépések futottak le, mi bukott, indult-e fixer). A megszakadt kört **ne írd felül**: zárd le a blokkját a `round-log.py close --result INTERRUPTED` hívással (a fejlécbe „<status:round_interrupted>” kerül, a `--decision` egy mondatban mondja el, meddig jutott a futás), és az új kör új `## <sec:round> N+1` blokkot kap. **A megszakadt kör riport-mappáját (`<val-mappa>/round-N/`) sem törlöd és nem használod újra** — az új kör új mappát kap (`round-N+1`), hogy a részleges és a teljes bizonyíték ne keveredjen (TR5).
2. **Beragadt erőforrások**: Ha a korábbi megszakított futásból beragadt teszt konténerek vagy folyamatok miatt portütközést tapasztalsz, lődd ki azokat, vagy keress új szabad portot a korábban leírt módon.
3. **Duplikált javítás elkerülése**: a javítás munkalistája körhöz kötött (`round-NN/validate-task.md`, a bukott kör mappájában). Ha a megszakadás előtt a lista már elkészült, **ne írd újra és ne nyiss mellé másikat** — a nyitott tételeivel folytatod (lásd a 4. pontot).

3/b. **A megszakadt diagnoszta-futás részleletei (RV-INC):** ha az előző kör egy **elemző subagent futása közben** szakadt meg (`as-reviewer`, `as-test-runner`, `as-analyzer`), a subagent már elvégzett munkája jellemzően **nincs teljes egészében a lemezen** — a jelentését a futás során írja ki, nem egyetlen záró művelettel. Mielőtt az új körben újraindítod:
   - **Nézd meg a részleges artefaktumot.** Az `as-reviewer` inkrementálisan ír (RV-INC): ha a megszakadt kör review-jának (`test-report/<val-mappa>/round-NN/code-review.md`, a tesztek átnézésénél `round-NN/test-review.md`) fejlécében `<field:f_review_state>` = `<status:review_running>` áll, a benne lévő tételek valósak, csak hiányosak — **ne dobd el és ne írd felül őket**.
   - **Kérdezd meg a felhasználót egy sorban:** *„A megszakadt `<subagent>` futásából ismert-e olyan részlelet (a platform naplójából vagy transcriptjéből), amit át kell adnom az új futásnak?"*
   - A kapott tételeket **és** a részleges artefaktum findingjait add át az új subagent bemenetében **„ellenőrizendő tételek"** blokként — nem kész findingként, hanem célzott ellenőrzési pontként.

   **Guard:** ha nincs ilyen részlelet, folytasd — ez nem hiba. Ezek nélkül viszont az új futás **vakon indul**, és egy már bizonyított hibát is elnézhet.

4. **Megszakadt önjavító hurok felismerése (`[validate-loop]` marker + a bukás-számláló):** ha a `tasks.md` státusza `[validate-loop]` markert visel, egy korábbi validate-hurok szakadt meg — **ne** kezdj tiszta lapról. Derítsd ki a hurok állapotát:
   - Kérdezd le a számláló állapotát: `failure-counter.py specs/cycle-NN-<cycle-name> --folder <val-mappa> --status` — ez adja meg az utolsó futást, a javítási kísérletek számát az aktuális validálásban és a bukott itemeket. Kézzel ne parse-old.
   - Nézd meg az utolsó lezárt kör munkalistáját (`test-report/<val-mappa>/round-NN/validate-task.md`): vannak-e még nyitott `[ ]` tételek?
     - **Ha igen** (a javító ágens nem futott le vagy félbeszakadt): új pillanatkép, majd a megfelelő javító ágens újraindítása a nyitott tételekre (lásd „A javító ágensek indítása"), a két kapu, és újra-validálás. Ez ugyanaz a javítási kísérlet — a számláló nem lép.
     - **Ha nincs** (a javítás elkészült, de az újra-validálás maradt el): futtasd le a két kaput, ha a kör „<sec:round_fixed_items>” táblája hiányzik, aztán az újra-validálást, és értékeld az eredményt a hurok szerint.
   - A számláló a leállás alapja — a folytatáskor a szkript automatikusan onnan számol tovább (a számláló-fájl a memória). **Ne nullázd, ne írd át kézzel a `test-report/<val-mappa>/failure-counter.json`-t.**

<!-- ANCHOR:round-types-open -->
## Kör-típusok — inkrementális hurok (VD10)

> **Nem minden kör teljes.** A hurok költségének nagy részét a nehéz tesztek (stack fel/le, E2E, regresszió) adják; ezeket **javítás után azonnal újrafuttatni pazarlás**, mert a javítás jellemzően egyetlen itemre irányult, és gyakran nem is sikerül elsőre.
>
> **A teljes kör lépéssorrendje is ezt szolgálja (VD13): olcsó → statikus → drága.** A `validate_scan` pluginjai (kódelemzés, lint, szkennerek) és a kódreview stack nélkül futnak, és a tételeik javítása **megváltoztatja a kódot** — ezért mindkettő a nehéz tesztek **elé** kerül. Fordítva minden statikus finding ára egy eldobott E2E-futás lenne.

| Kör-típus | Mikor | Mi fut |
|---|---|---|
| **Teljes kör** | (a) a fázis **első** köre; (b) a **záró megerősítő** kör | 1. gyors tesztek → 2. **statikus réteg: a `validate_scan` pluginjai + kódreview** (csak ha 1. zöld) → 3. nehéz tesztek + regresszió (csak ha 1–2. zöld) → 3/b. **próba-telepítés**, ha a ciklus a telepítést érinti, és a terv döntése nem `nem` (csak ha 1–3. zöld) → 3/c. **dev deploy**, ha a projekt a validálásban kéri (csak ha 1–3/b. zöld) → 4. DoD/tasks/riport-kapu, és ha a hívó skillben van, a végén a tesztek átnézése |
| **Gyors kör** | minden **javítás utáni** kör, amíg zöld nem lesz | **a teljes gyors teszt-készlet** (unit/typecheck) + **kizárólag az(ok) a bukott item(ek)**, ami(k) nehéz teszt, plugin-tétel (csak a bukott példány: `--only <példány>`) vagy review-finding volt(ak) — semmi más. Review-tételnél az `as-reviewer` gyors körös futása: az előző kör nyitott tételeit és a javítás diffjét nézi, és a saját kör-mappájába ír (RV2). **A próba-telepítés és a dev deploy gyors körben nem fut** — egy bukott próba-telepítés vagy dev deploy javítását a következő teljes kör igazolja vissza |
| **Segédkód-kör** | a ciklusban nincs termék-változás — csak tesztelési segédkód változott (a belépő `PRODUCT-CHANGE: no` és `QUICK-CATEGORY: yes` sora); a fázis minden köre ilyen | **csak a gyors tesztek** (1.) — a statikus réteg, a nehéz tesztek, a próba-telepítés, a dev deploy, a DoD-, a tasks- és a riport-kapu, és a tesztek átnézése kimarad, a lépés-táblában `<status:skipped> — nincs termék-változás` sorral. Zöld → PASS; piros → a szokásos javító hurok, utána újra segédkód-kör. Ha közben termék-változás jön, a kör nem érvényes (a záró kapu és a ciklusvég újramér) |

**A hurok menete:**

```
1. kör      teljes kör  → FAIL  → javítás
2. kör      gyors kör   → FAIL  → javítás
3. kör      gyors kör   → zöld  → NEM PASS! kötelező megerősítő kör
4. kör      teljes kör  → PASS (vagy FAIL → a hurok folytatódik)
```

**Kötelező szabályok:**

1. **PASS kizárólag teljes körből adható**, amelyben a **kódreview is lefutott és tiszta** (RV1). Egy zöld gyors kör **nem** validálás — utána **azonnal** teljes megerősítő kör indul, ugyanabban a menetben, javítás nélkül. („Zöld volt a unit, biztos jó" → tilos.) **Kivétel a segédkód-kör:** termék-változás nélküli ciklusban a zöld segédkód-kör PASS — review nélkül, mert nincs termékkód, amit nézni kellene.
2. **A gyors kör is EGY kör** (VD4a): a végén pontosan egy `failure-counter.py` bejegyzés készül, ugyanazokkal az item-nevekkel. A bukott gyors kör után ugyanúgy javítás jön, ugyanazon a közös számlálón; a zöld gyors kör nem nullázza a számlálót.
3. **Ha a bukás nehéz teszt, plugin-tétel vagy review-finding volt**, azt az **egy** itemet a gyors körben is vissza kell igazolni (review-tételnél az `as-reviewer` gyors körös futásával, amely az előző kör nyitott tételeit nézi), azaz le kell futtatni (különben nem lehet visszaigazolni a javítást) — de csak azt, nem a teljes nehéz készletet. Egyetlen E2E teszteset futtatásához a stack felhúzása is kell; ha ez nem oldható meg részlegesen (a plan szerint csak a teljes készlet futtatható), akkor **az a kör teljes lesz** — jelöld így a riportban.
4. **A gyors készletet nem szűkítjük.** A gyors körben a **teljes** unit/typecheck suite fut (nem csak a bukott tesztfájl) — másodpercekbe kerül, viszont elkapja, ha a javítás máshol tört el valamit. Teszt-fájl kiválogatás nem a te dolgod.
5. **A stack életciklusa változatlan:** minden nehéz-teszt futás tiszta indítás + takarítás. Az inkrementális hurokkal ez tipikusan csak 2× történik meg egy validálásban.
6. **A kör típusa a `## <sec:round> N` blokk fejlécében áll**: `— <status:round_type_full>`, `— <status:round_type_light>` vagy `— <status:round_type_support>` (a `round-log.py open --type teljes|gyors|support` írja). A riport eleje egy mondatban elmagyarázza a három típust — ezt a szkript írja a fájl létrehozásakor.

---

## Validálási lépések

### 0. Riport mappa előkészítése — körönkénti bontás (TR5)

A `test-report/` mappa **két rétegre** oszlik, és ezt a szétválasztást végig tartani kell:

```
specs/cycle-NN-<cycle-name>/test-report/
├── implement/                    ← a 06 check-logja (nem te írod)
│   └── check-log.md
├── validate/                     ← a validálás a fejlesztő gépén (a <val-mappa> alapértéke)
│   ├── validation-report.md      ← a te riportod: körönként egy fejezet, APPEND-ONLY (soha nem írod felül egyben)
│   ├── failure-counter.json      ← a bukás-számláló (a failure-counter.py írja — kézzel nem szerkeszted)
│   ├── failed-validation-01.md   ← hibaleírás, ha a validálás emberre várt (sorszámozva, sosem újrahasznosítva)
│   ├── round-01/                 ← az 1. kör ÖSSZES artefaktuma (allure/unit/coverage, plugins/<sor>/, results.json)
│   │   ├── code-review.md        ← az 1. kör review-ja (RV1) — az as-reviewer írja, te értékeled
│   │   ├── test-review.md        ← a tesztek átnézése — csak a zöld teljes kör végén, az as-test-reviewer írja
│   │   ├── validate-task.md      ← a javítás munkalistája — csak bukott kör után, te írod
│   │   ├── check-log.md          ← a javítás ellenőrző futásai — a javító ágens írja
│   │   └── scope-before.json     ← a javítás előtti pillanatkép (write-scope-check.py)
│   └── round-02/                 ← a 2. köré — az 1. körét SOHA nem írja felül
├── pr-validate/                  ← ugyanez a PR körében (csak ha a hívó kifejezetten ezt adja meg); kihagyáskor csak skipped.md
├── dev-test/                     ← a PR nélküli ciklusvég dev-tesztje a deploy után (nem te írod — ne töröld)
├── ci-code-review.md             ← LEGACY: régi ciklusok PR-review-ja (új ciklusban nem keletkezik)
├── post-merge/                   ← LEGACY: régi ciklusok merge előtti köre (új ciklusban nem keletkezik)
├── validation-report.md          ← LEGACY: a riport régi helye (új ciklusban nem keletkezik)
├── code-review.md                ← LEGACY: régi ciklusok egyetlen review-ja (új ciklusban nem keletkezik)
└── review/                       ← LEGACY: régi ciklusok 09-review köreiből maradhat (új ciklusban nem keletkezik)
```

**Minden kör elején hozd létre a saját mappáját:** `specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/`, ahol `NN` **pontosan a `validation-report.md` `## <sec:round> N` sorszáma**, két számjegyre nullázva (`round-01`, `round-02`, …). Ez a párosítás adja a fázis egész értelmét: a lépés-táblából olvasott bukáshoz azonnal megnyitható a hozzá tartozó riport. **Ha a mappanév és a `## <sec:round> N` elcsúszik, a napló használhatatlan** — ellenőrizd a kör lezárásakor. **Egy bukott kör mappájába nem futtatsz újra:** a javítás után új kör jön (`round-log.py open`); a `run-tests.py` egy `round-NN` mappa bukott `results.json`-ját nem írja felül (`exit 2`) — különben a bukás és a javító hurok nyoma eltűnne.

- **Korábbi körök mappáit nem törlöd, nem írod felül, nem takarítod.** Minden kör megmarad, a bukottak is — épp azok a legértékesebbek a hibanyomozáshoz.
- **A `validation-report.md` a `test-report/<val-mappa>/` mappában él, a körök mellett** (nem kör-mappában): ez a több körre átívelő riport, az embernek szól. A bukás-számláló külön gépi fájl ugyanott (`<val-mappa>/failure-counter.json`) — a riportba gépi napló nem kerül. A helyi és a PR-kör riportja, számlálója és körszámozása így nem keveredik.
- **A kör-mappa útvonalát add át az `as-test-runner`-nek** minden hívásnál — a subagent nem találja ki, és ha nem kapja meg, visszakérdez.

- **A fenti lista ZÁRT (TR5/c).** A `test-report/` alatt **csak** `implement/`, `validate/`, `pr-validate/`, `dev-test/` és a 09-es pontok plugin-mappái (`merge-deploy-test/`, `create-pr/`, `merge/` — elrejtik magukat a git elől) (bennük a riport, a számláló, a hibaleírások és a `round-NN/` mappák; a `pr-validate/` alatt kihagyáskor a `skipped.md`) és a legacy `validation-report.md` / `code-review.md` / `ci-code-review.md` / `post-merge/` / `review/` létezhet. Ha bármi mást találsz — különösen `test-report/test-report/` vagy `test-report/specs/` nevű mappát —, az **elrontott útvonal-bázis nyoma, nem bizonyíték: töröld**, és futtasd újra a lépést a helyes bázissal. A fenti „korábbi körök mappáit nem törlöd" szabály **kizárólag a `<val-mappa>/round-NN/` mappákra** vonatkozik. A `report-gate-check.py` layout-őre ezt determinisztikusan méri.

#### 0/a. A kör-mappa három útvonal-alakja (TR5/c)

Ugyanannak a mappának **három alakja van, három különböző bázissal**. A leggyakoribb hiba, hogy az egyik alakot a másik bázisát váró paraméterbe másolod — ilyenkor nem hibaüzenet keletkezik, hanem egy rekurzív riport-fa (`test-report/test-report/…`, `test-report/specs/…`), és a bizonyíték olyan helyre kerül, ahol a kapu nem találja meg.

| Alak | Bázis | Hol használod |
|---|---|---|
| `specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN` | repó gyökér | `run-tests.py --round-dir`, az `as-test-runner`-nek átadott útvonal, a `{round}` helyőrző értéke |
| `test-report/<val-mappa>/round-NN` | ciklus-mappa | `report-gate-check.py --report-subdir` |
| `<val-mappa>/round-NN` | `test-report/` | a `conventions.md` riport-parancsainak `<phase-dir>` helyőrzője vagy `REPORT_PHASE_DIR`-szerű környezeti változója, és a `{phase}` helyőrző |

> **🔴 Ha a `conventions.md` riport-generáló parancsa helyőrzővel vagy környezeti változóval kéri a fázis-mappát, oda a HARMADIK alak megy** (`<val-mappa>/round-NN`) — soha nem a másik kettő. A `run-tests.py` minden futásnál kiírja a helyes értéket `REPORT_PHASE_DIR=` sorként: **azt másold**, ne azt az útvonalat, amit épp előtte begépeltél.
>
> A szkriptek mindhárom alakot elfogadják és normalizálják (`<ui:mk_note_tr5c>` sorral jelzik) — a `<terv-fájl>` (lásd a hívó skill paramétertábláját) gépi táblájában viszont a két helyőrző (`{round}` / `{phase}`) **nem cserélhető fel**: a `run-tests.py` a futtatás előtt ellenőrzi, és dupla prefix esetén `exit 3`-mal megáll.

**A riport-artefaktumok a ciklus részei — NEM kell őket kizárni a diffből.** A fázis-záró commit (`phase-commit.py`) szándékosan beveszi a `test-report/` teljes tartalmát: a teszt-eszköz saját riportja (Allure/Playwright HTML, coverage, JUnit XML) az egyetlen utólag megnyitható bizonyíték a futásról. A méret ellen az egyfájlos HTML a védekezés (`--single-file`), nem a `.gitignore`. Ha korábbi ciklusból maradt `test-report/.gitignore`, amely a riportokat kizárja, **töröld** — különben a TR3 kapu olyan fájlt keres, ami sosem kerül be a repóba.

**A riportok a `conventions.md` `## <sec:cv_test_reporting>` táblája szerint kötelezők (TR3)** — a tábla utolsó oszlopa **a kör-mappához képest relatív** útvonal. A listát az `as-test-runner` állítja elő, és a PASS előtt determinisztikus kapu ellenőrzi (lásd „Kötelező teszt-riportok kapuja").

#### 0/b. A kör MEGNYITÁSA a `validation-report.md`-ben (VD9 — kötelező, a tesztek indítása ELŐTT)

> **🔴 Ez nem a kör végi feladat, hanem a kör első lépése.** A riport írása nem opcionális mellékhatás: a `validation-report.md` **a fázis kötelező outputja**. Ha ezt kihagyod, a bukás-számláló ettől még nő, a riport viszont üres marad — a futás sikeresnek látszik, közben a riportból semmi nem derül ki. Pontosan ez a hiba, amit a VD9 tilt.

**Ne kézzel írd — a `round-log.py` csinálja.** A szkript létrehozza a fájlt (ha nincs), kiszámolja a kör sorszámát, megnyitja a `## <sec:round> N` blokkot, és létrehozza a hozzá tartozó `round-NN/` mappát — így a mappanév és a kör-szám **strukturálisan** nem tud elcsúszni (TR5):

```bash
python3 <platform-scripts-mappa>/round-log.py open \
  specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/validation-report.md \
  --type teljes --timestamp "2026-08-10 10:32" \
  --trigger "a 07-validate első futása"
```

- A `--timestamp` konkrét string: egy külön `date '+%Y-%m-%d %H:%M'` hívással kérdezd le, és a kiírt értéket írd be — ne `$(date …)`-vel (lásd a hurok időbélyeg-szabályát).
- A `--type` értéke `teljes`, `gyors` vagy `support` (segédkód-kör; lásd „Kör-típusok"), a `--trigger` a kör indítója érthető szavakkal (a 07-validate első futása / a N. javítás után / megerősítő kör / egy megszakadt futás folytatása).
- A kimenet utolsó sora a **`round-subdir:`** — ezt az útvonalat add át a `run-tests.py`-nak, az `as-test-runner`-nek és a riport-kapunak.
- **Megszakadt futás folytatásakor** add hozzá a `--reuse-open` kapcsolót: ha az utolsó kör még `folyamatban`, nem nyit újat.
- **Újravalidálás egy hibaleírás bedolgozása után** (a belépő felismerte, lásd a skill belépőjét): az első kör megnyitásakor add hozzá a `--revalidation <mappa>/failed-validation-NN.md` kapcsolót (és ha a bedolgozás driftet épített be, a `--revalidation-drift drift-NN`-t) — a szkript a riport fejlécébe és a kör döntésének első mondatába írja, miért fut újra a validálás.

**A lépés-táblát menet közben töltsd — egy lépés = egy sor.** A lépés indulásakor egy „<status:step_started>” sor kerül be (`--start`), a befejezéskor ugyanazzal a lépés-névvel a végleges eredmény: a szkript a saját „elindult” sorát írja felül, az `Idő` a kezdés marad, a sorrend a végrehajtás sorrendje. Ha egy „<status:step_started>” sor eredmény nélkül marad (más névvel zártad le), a `round-log.py close` nem zárja le a kört:

```bash
python3 <platform-scripts-mappa>/round-log.py step \
  specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/validation-report.md \
  --start --step "10:32|gyors tesztek|npm test -- --run"
python3 <platform-scripts-mappa>/round-log.py step \
  specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/validation-report.md \
  --step "10:34|gyors tesztek|npm test -- --run|✓ minden gyors teszt átment — 43 passed / 0 failed / 0 skipped"
```

- **Az eredmény-cellában előbb a következtetés áll, emberi nyelven, utána — ha kell — a technikai részlet** (darabszám, méret, a bukott elem neve). Egy kilépő kód önmagában nem eredmény.
- **A riport az embernek szól: a lépés nevében és az eredményben nincs szabálykód** (a prompt kódjai — `VD10`, `TR3`, `RV1` — a riportba nem kerülnek); helyettük egy érthető félmondat (`kódreview`, `teszt-riportok ellenőrzése`, `kihagyva — gyors kör`).
- **A teszt-lépések kategóriánként külön sort kapnak, a környezettel és a fázissal** — a `run-tests.py` kimenetéből (`@ <környezet> · <ui:mk_phase>: <fázisok>`; a `results.json` `kornyezet` és `fazis` mezője): `Teszt-kategória: rest-e2e (remote · validate, dev-test)`. Így a kör után látszik, melyik teszt hol és melyik fázisban futott.
- **Egy tudatosan kihagyott teszt-kategória** a lépés-tábla „kihagyva” sora, indokkal: `round-log.py step … --skip-category "<kategória>|<miért>"` (pl. „nincs VPN ebben a körben”). A kör-lefedettség kapuja (RUN1) ezt a sort fogadja el felmentésként — indok nélkül nem. **A kihagyott kategória sorát csak a `--skip-category` írhatja:** egy kézzel beírt „<status:skipped>” sor nem felmentés.

Így egy megszakadt futás után is látszik, meddig jutott (lásd „Megszakított futás kezelése").

#### 0/c. A validálás eleje — a `before_validate` pont (csak az első körben)

**A validálás első körének megnyitása után, a tesztek előtt, egyszer** a pont-futtató a `before_validate` pont pluginjait futtatja (például egy adatbázis indítása, egy Jira-jegy beolvasása) — gyors és megerősítő körben nem:

```bash
python3 <platform-scripts-mappa>/plugin-run.py --point before_validate \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-01
```

- **`exit 0`** → tovább az 1. lépésre; nincs bekötött példány → egy sor mondja ki;
- **`exit 2`** → **a validálás nem indul**: egy plugin `FAIL_*`-t adott, vagy egy példány hibás — STOP + humán (VD5), a teendő a kiírt sorokban; utána a megállás ága, köztük az `after_validate` (`--stopped`);
- **`exit 3`** → egy `mcp` / `agent` példány hívása (a plugin-pontok közös leírása szerint), utána a kiírt `--resume`.

<!-- ANCHOR:round-close-report -->
### 5. A kör LEZÁRÁSA a `validation-report.md`-ben (VD9 — kötelező, a naplózó szkript ELŐTT)

> **🔴 Ez a lépés minden körben lefut — PASS-nál és FAIL-nál egyaránt, minden ágon.** A sorrend kötött: **előbb a `## <sec:round> N` blokk lezárása, csak utána a `failure-counter.py`.** A lezárás írja ki a számlálónak átadandó azonosítókat (`failure-counter --failed-item: …` sor), így a kör táblája és a számláló nem csúszhat el egymástól.

**A blokkot a `round-log.py close` zárja le** — a mechanikus mezőket (eredmény, lépés-sorok, a „<sec:round_findings>” tábla, DoD-tábla, fejléc, `## <sec:closing_summary>`) a szkript írja, te csak a szabad szöveges részeket adod meg:

A szabad szöveget **fájlban** adod át, nem shell-argumentumban: a fájl-író eszközzel írd meg a kör mappájába a `round-NN/close.json`-t, utána hívd a scriptet:

```json
{"steps": ["10:35|teszt-riportok ellenőrzése|report-gate-check.py …|✓ minden előírt riport elkészült"],
 "findings": [
   {"id": "MF-01", "severity": "Must fix", "what": "a verifyToken() a lejárt kulcsot érvényesnek fogadja el — src/auth.ts:42"},
   {"id": "SG-01", "severity": "Suggested", "what": "a hibaüzenet két helyen ismétlődik — src/auth.ts:80"},
   {"id": "DoD-03", "severity": "Must fix", "what": "a /verify végpont válaszából hiányzik a correlationId"}],
 "dod": [{"id": "DoD-01", "result": "✓", "reason": "a token-csere 200-at ad"},
         {"id": "DoD-03", "result": "✗", "reason": "hiányzik a correlationId"}],
 "decision": "FAIL → javítás, utána gyors kör."}
```

```bash
python3 <platform-scripts-mappa>/round-log.py close \
  specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/validation-report.md \
  --result FAIL --timestamp "2026-08-10 10:36" \
  --findings-file specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/close.json
```

Egy tétel `state` mezője — az `<field:f_state>` — a négy alak egyike (egy későbbi kör példáján):

```json
{"findings": [
  {"id": "MF-04", "severity": "Must fix", "what": "a cache a hibát is megőrzi — src/cache.ts:12"},
  {"id": "MF-01", "severity": "Must fix", "what": "a verifyToken() a lejárt kulcsot elfogadja — src/auth.ts:42", "state": "<status:finding_open>"},
  {"id": "DoD-03", "severity": "Must fix", "what": "hiányzik a correlationId", "state": "<status:finding_closed> — a válasz fejlécébe került"},
  {"id": "NH-01", "severity": "Nice to have", "what": "a log-üzenet hosszú", "state": "<status:finding_wontfix> — a ciklus hatókörén kívül esik"}]}
```

- **A `findings` lista a kör minden találata**, egy táblában (`<field:f_an_id>` · `<field:f_severity>` · `<field:f_what_is_wrong>` · `<field:f_state>`): a review tételei (`MF-NN` / `SG-NN` / `NH-NN` — rövid mondat, a szkript linket tesz mellé a kör review-jára, a teljes leírás ott marad), a bukott tesztek (az `as-test-runner` szó szerinti nevével) és a nem teljesült DoD-pontok (`DoD-NN`, teljes leírással). A súlyosság `Must fix` / `Suggested` / `Nice to have`; a bukott teszt és a bukott DoD-pont `Must fix`.
- **Az `<field:f_state>` a kör lezárásakor érvényes, négy értékkel:** `<status:finding_new>` (a kör találta) · `<status:finding_open>` (egy korábbi körből átjött, most is bukik) · `<status:finding_closed> — <mi változott>` (korábbi körben javítva, ez a kör igazolta) · `<status:finding_wontfix> — <indok>` (a `<status:must_fix>` nem kaphatja; az indok a „<field:f_what_is_wrong>” cella végére kerül). **A `state` elhagyható:** ilyenkor — és `<status:finding_new>` / `<status:finding_open>` megadásakor is — a szkript az előző kör táblájából dönti el, `<status:finding_new>`-e vagy `<status:finding_open>`; mindkettő **nyitott**. A „hányadszor bukik egymás után” számláló csak a `<status:finding_open>` `<status:must_fix>` során áll (a számlálóból). Az állapot a javítás után **nem** íródik át: hogy a javítás bevált-e, a következő kör `<status:finding_closed>` sora mondja meg.
- **A kör eredménye a táblából következik:** FAIL-körben legalább egy nyitott (`<status:finding_new>` / `<status:finding_open>`) `Must fix` áll, PASS-körben egy sem — a szkript mindkettőt ellenőrzi, és ellentmondásnál `exit 1`-gyel megáll; a hibaüzenet megnevezi a tételt és a helyes alakot (egy lezárult tétel `state` mezője: `<status:finding_closed> — <mi változott>`).
- PASS-nál (vagy STOP/eszkaláció esetén) add hozzá a `--final "PASS"` / `--final "FAIL (megállt)"` / `--final "eszkalálva"` kapcsolót: ez frissíti a fejlécet és újragenerálja az `## <sec:closing_summary>` szekciót.
- A szkript **csak a nyitott blokkot** módosítja; lezárt kört nem érint — egyetlen kivétellel: a javítás után, a következő kör megnyitása előtt a `round-log.py fix` a lezárt kör „<sec:round_fixed_items>” tábláját írja, és a „<sec:round_verdict>” szakaszt kiegészíti a javítókkal és a javítás utáni két kapu ítéletével (lásd az önjavító hurok 8. lépését). A „<sec:round_findings>” tábla `<field:f_state>` celláihoz nem nyúl.

A blokk tartalmi elvárásai (amit a fájl `steps` / `findings` / `dod` / `decision` mezőivel töltesz):

1. **Fejléc-sor**: a `— folyamatban` helyére a kör eredménye (`— PASS` / `— FAIL` / `— <status:round_interrupted>`); a kör típusa (`<status:round_type_full>` / `<status:round_type_light>` / `<status:round_type_support>`) maradjon.
2. **`### <sec:round_steps>`** — egy lépés egy sor, a végrehajtás sorrendjében, a kezdés idejével; az eredményben előbb a következtetés, utána az `as-test-runner` **szó szerinti bizonyítéka** (kiadott parancs + `X passed / Y failed / Z skipped`); a **kihagyott** lépésnél az indok (`kihagyva — az 1. lépés bukott`, `kihagyva — a statikus réteg bukott`, `kihagyva — gyors kör`, `kihagyva — a terv nem írja le, hogyan fut`).
3. **`### <sec:round_findings>`** — minden találat, a fenti tábla szerint. Külön „bukott elemek” és „kódreview” szakasz nincs: a review eredménye a lépés-tábla egy sora (egy szó és egy mondat, a tételek felsorolása nélkül), a tételek ebben a táblában állnak.
4. **`### <sec:definition_of_done>`** tábla, **`### Teszt-riportok`**, **`### Tasks elvégzettsége`**, és ha volt javítás: **`### <sec:round_fixed_items>`** (tételenként: `<field:f_fixed_item>` · `<field:f_what_changed>` · `<field:f_files>` — a `round-log.py fix` írja a javító ágensek tételenkénti jelentéséből, és a fájllistát az írás-hatókör kapu ténylegesen változott fájljai ellen ellenőrzi).
5. **`### <sec:round_verdict>`** — az első mondatot a `close` írja (`--decision`: miért indul új kör, vagy miért állt meg / konvergált a hurok); javítás után a `fix` egészíti ki a javítók nevével és a két kapu ítéletével (`write-scope`: `CLEAN` / `OUTSIDE`, `contract`: `CLEAN` / `REVIEW` / `SUSPECT`).
5.a **Minden szakasz címe alatt egy dőlt magyarázó sor** („Mit mutat ez a táblázat: …”) — a szkript írja, az olvasónak szól.
6. **Frissítsd a fájl fejlécét** (`<field:f_current_status>`, `<field:f_round_count>`, `<field:f_last_updated>`), a fázis lezárásakor (PASS, STOP, eszkaláció — **mindhárom ágon**) pedig az `## <sec:closing_summary>` szekciót is (végeredmény, körök teljes/gyors bontásban, újrafuttatott elemek, eszkaláció, ideiglenes környezeti módosítás).

**Determinisztikus önellenőrzés** — a `round-log.py close` után, a `failure-counter.py` **előtt**:

```bash
python3 <platform-scripts-mappa>/validate-gate-check.py specs/cycle-NN-<cycle-name> --folder <val-mappa> --stage close --conventions conventions.md
```

Ez ellenőrzi a kör-blokk meglétét, a `## <sec:round> N` ↔ `round-NN/` egyezést (TR5) és a nyitott tételeket. Ha `exit 1`, **ne futtasd a naplózó szkriptet**, és ne zárd le a fázist — előbb rendezd a kiírt ✗ pontokat.

Amit ezen felül mér:

- **`RUN1` — kör-lefedettség.** A teljes körben a plan gépi futtatási táblájának **minden** `<status:phase_validate>`-fázisú kategóriája szerepel a kör `results.json`-jában. A bukott kör, amely az első bukott lépésnél (a statikus rétegnél, a review-nál, egy környezeti hibánál) megállt, kivétel: a le nem futott kategóriája nem RUN1-hiba, kihagyás-sor sem kell hozzá. **Ha a kör-mappában nincs `results.json`, a kört nem a gépi táblából hajtottad** — futtasd a `run-tests.py`-jal, ne kézzel kiadott parancsokkal: a kézi futásnak nincs gépi nyoma, egyetlen `EV` kapu sem fut le rajta, és egy egész teszt-kategória tud belőle nyomtalanul kimaradni. Ha egy kategória ebben a körben tudatosan nem futtatható (pl. nincs VPN), rögzítsd **a kör lépés-táblájában** kihagyottként, indokkal (`round-log.py step --skip-category "<kategória>|<miért>"`) — a felmentés így a körhöz kötött, nem az egész riporthoz.
- **`SK1` — a néma skip nem bizonyíték.** Ha a kör JUnit XML-jeiben olyan eset `skipped`, amelyet a plan tesztfájl-adatlapja `<field:f_test_cases>` sorában `TC-NN` bizonyítékként jelöl, a kapu bukik: a kihagyott teszt **nem ellenőriz semmit**, mégis zöldnek látszik. Futtasd le (állítsd be a kihagyást okozó env-változót), vagy — ha ebben a körben tényleg nem futtatható — írj `SKIP-EXEMPT: <teszt> — <miért>` sort a `check-log.md` `## <sec:notes>` szekciójába. Ugyanez a szabály a `dod-check.py`-ban is él: a `skipped` eset ott `?`-t ad, nem ✓-t.

---

## A `validation-report.md` — teljes validálási riport (VD9)

> **A fájl nem egysoros run-log, hanem a validálás teljes, embernek szóló riportja.** Utólag ebből kell kiderülnie, hogy **mi futott, milyen sorrendben, milyen eredménnyel, mi futott újra és miért, és mi lett az egyes találatokkal** — anélkül, hogy bárkinek vissza kellene keresnie a chatet (`/clear` után az nem is létezik). Ha a fájlban nincs `## <sec:round> N` blokk, a fázis **nem** végezte el a dolgát.

**Ki mit ír — a riport és a gépi számláló két külön fájl:**

| Mi | Hol | Gazda | Tartalom |
|---|---|---|---|
| Fejléc + `## <sec:round> N` blokkok + `## <sec:closing_summary>` | `test-report/<val-mappa>/validation-report.md` | **te (az orchestrátor)**, a `round-log.py`-jal | a futás eseménynaplója, körönként egy fejezet, **hozzáfűzve — korábbi kört SOHA nem írsz felül** |
| a bukás-számláló | `test-report/<val-mappa>/failure-counter.json` | **kizárólag a `failure-counter.py`** | gépi napló a leálláshoz (a javítási kísérletek száma) — nem a riport része |
| a kör review-ja | `test-report/<val-mappa>/round-NN/code-review.md` | az `as-reviewer` | a review-tételek teljes leírása — a riport táblája rövid mondattal és linkkel hivatkozik rá |
| a tesztek átnézése | `test-report/<val-mappa>/round-NN/test-review.md` | az `as-test-reviewer` (ha a hívó skillben van) | a tesztek tételeinek teljes leírása — a riport táblája ugyanígy hivatkozik rá |
| a javítás munkalistája | `test-report/<val-mappa>/round-NN/validate-task.md` | **te**; a javító ágens csak a pipát és az állapot-sort írja | a bukott kör javítandó tételei — a `tasks.md` szerződés, oda nem kerül javítás |
| a hibaleírás | `test-report/<val-mappa>/failed-validation-NN.md` | **te**, a megálláskor; a fogadó fázis és a következő zöld validálás a státuszát | ha a validálás emberre vár: mi bukott, miért állt meg, melyik fázisban lehet a hiba |

**🔴 Írási szabály — APPEND-ONLY, a fájlt SOHA nem írod ki egyben újra.** A riportot a `round-log.py` írja: az új kör a fájl végére kerül, a szkript csak az utolsó kör blokkját módosítja. Ha mégis kézzel kell beavatkoznod, **célzott szerkesztéssel** (egyetlen horgony-szövegre illesztve) teszed — a teljes fájl újraírása tilos, mert egy hosszú riportnál a modell menet közben „összefoglalja" vagy elhagyja a korábbi köröket, és a történet visszaállíthatatlanul elvész. Amit felülírhatsz: **kizárólag** a fejléc 3 sora (`<field:f_current_status>` / `<field:f_round_count>` / `<field:f_last_updated>`), az `## <sec:closing_summary>` szekció, a **még nyitott** (`folyamatban`) `## <sec:round> N` blokk, és — a javítás után, a következő kör megnyitása előtt — a lezárt utolsó kör „<sec:round_fixed_items>” táblája és a „<sec:round_verdict>” kiegészítése (`round-log.py fix`). **Korábbi kör blokkjához soha nem nyúlsz** — nem szerkeszted, nem rendezed át, nem törlöd.

**Mikor írsz:** minden körben — ez a „Validálási lépések" **0/b** és **5.** lépése, nem külön ceremónia:
1. **a kör elején (0/b)**: a fájl létrehozása, ha még nincs + az új `## <sec:round> N` blokk megnyitása;
2. **menet közben**: minden lépés (as-test-runner hívás, kapu, review) sora a lépés-táblába — induláskor és befejezéskor ugyanaz a sor, hogy egy megszakadt futás után is megmaradjon a nyom;
3. **a kör végén (5.)**: a blokk lezárása + a fejléc (és a fázis lezárásakor az `## <sec:closing_summary>`) frissítése — **a naplózó szkript futtatása előtt**, PASS-nál és FAIL-nál egyaránt;
4. **a javítás után**: a „<sec:round_fixed_items>” tábla és a döntés kiegészítése (`round-log.py fix`), a következő kör megnyitása előtt.

### A fájl sablonja

```md
<!-- INCLUDE:lang/07-validate.md#validation-report-sablon -->
```

### Kötelező tartalmi elemek (ezek nélkül a riport hiányos)

0. **Kódok nélkül** — a címekben, a lépésnevekben, a cellákban és az összegzésben nincs szabálykód; a fejezet neve „<sec:round> N”, a körön belüli javítás táblája „<sec:round_fixed_items>”.
1. **Végrehajtási sorrend, időbélyeggel** — a lépés-tábla mutassa, mi futott, milyen sorrendben, és **mi maradt ki, miért** (pl. a nehéz tesztek kihagyása bukott gyors tesztek után). A „<status:skipped>" sor ugyanolyan fontos, mint a lefutott lépés.
2. **Az `as-test-runner` bizonyítékai szó szerint** — a kiadott parancs és a `X passed / Y failed / Z skipped` darabszámok (TR1), a következtetés után. Ez teszi utólag ellenőrizhetővé, hogy a PASS mögött tényleges futtatás állt.
2.a **A teszt-eszköz saját riportja a kör mappájában (TR3/TR5)** — a `## <sec:round> N` fejlécében a `**Riport-mappa:**` sor, a lépés-táblában a riport-ellenőrzés eredménye (mely artefaktumok kerültek be, mekkorák). A riport a napló mellett, a kör saját mappájában él; a szöveges napló nem helyettesíti, a riport nem helyettesíti a naplót. **A mappanév száma és a `## <sec:round> N` sorszáma kötelezően egyezik** — ez teszi a bukott lépést és a hozzá tartozó bizonyítékot összepárosíthatóvá.
3. **Az újrafuttatások láthatósága** — minden kör külön blokk, és az `## <sec:closing_summary>` sorolja fel, mely elemek futottak többször (ez a „mi futott újra" kérdés válasza).
4. **A találatok és az állapotuk** — a „<sec:round_findings>” tábla minden találattal, és az `<field:f_state>` oszlopban az állapotuk a kör lezárásakor (`<status:finding_new>` · `<status:finding_open>`, hányadszor bukik egymás után · `<status:finding_closed>` · `<status:finding_wontfix>`, indokkal). A `<status:suggested>` és a `<status:nice_to_have>` tétel sorsa is itt látszik.
5. **A javítás nyoma** — a „<sec:round_fixed_items>” tábla: tételenként mi változott, melyik fájlban (a változásból, nem a javító szabad összefoglalójából); a „<sec:round_verdict>” szakaszban a javítók és a két kapu (VD3a) ítélete. Ha a kapu gyengítést talált, **az érintett fájl és a visszaállítás ténye is** kerüljön be (a megállás hibaleírásába).
6. **A kör döntése egy mondatban** — miért indult új kör, vagy miért állt meg a hurok.
7. **A kör típusa (VD10)** — a `## <sec:round> N` fejlécben `<status:round_type_full>`, `<status:round_type_light>` vagy `<status:round_type_support>`, és a lépés-táblában a kihagyott lépéseknél az indok: „<status:skipped> — gyors kör" (segédkód-körben „<status:skipped> — nincs termék-változás"). Az `## <sec:closing_summary>` **Körök** sora bontsa: hány teljes, hány gyors, hány segédkód-kör. Enélkül utólag nem ellenőrizhető, hogy a PASS teljes körből (vagy termék-változás nélküli segédkód-körből) származik-e.

> **A review körei is ide kerülnek** (RV1): a `validation-report.md` a ciklus **teljes** minőségi története — tesztek és review egyaránt. A kör review-ja (`round-NN/code-review.md`) a tételek teljes leírása, nem napló: a tételek sorsát a riport kör-táblája, a próbaszámokat és a leállási korlátokat a bukás-számláló tartja nyilván.
