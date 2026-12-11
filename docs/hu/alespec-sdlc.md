# Az Ale-spec SDLC — a fejlesztés teljes menete

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

Ez a fejezet a **teljes szoftverfejlesztési életciklust** írja le — attól kezdve, hogy egy
igényből ciklus lesz, addig, hogy a kód élesben fut. A többi oldal azt magyarázza, **hogyan**
működnek a fázisok; ez az oldal azt, **hol a keret határa**, és mi történik azon túl.

## A legfontosabb határvonal

**Az ale-spec a ciklus zárásáig tart — és hogy hol zárul a ciklus, azt a PR megléte dönti el** (a `conventions.md` `## Review and merge` szekciójának `PR submission` mezője). Ami azon túl van, az a projekt CI/CD-jének a dolga.

| Szakasz | PR nélkül | PR-es ágon |
|---|---|---|
| Ciklus nyitása → spec → terv → taskok → implementálás → validálás → doc-sync | **az ale-spec** (`00`–`08`; a validálás a telepítést érintő ciklusnál — ha a terv a kipróbálásról `igen`-nel dönt — próba-telepít, és ha a projekt kéri, a dev-környezetre is telepít és dev-tesztel, a fejlesztő gépén) | **az ale-spec** (`00`–`08`; ugyanígy, ha a `Dev deploy útvonala` `all`) |
| Ciklusvég | **az ale-spec**: a fő ág ellenőrzése (ha mozdult: szinkron + újravalidálás) + léptetés → deploy a teszt-környezetre + **dev-teszt** (ha a `Deploy állapota` `ready` és a `Ciklusvégi dev-teszt` `igen`; bukásnál javító hurok) → roadmap-lezárás a ciklus ágán → **merge** (`09`, `as-merge-deploy-test`; minden commit előtt titok-próba) | **az ale-spec**: PR megnyitása (`09a`) → a PR köre: validálás a `pr-validate/` mappába (próba-telepítéssel, ha a ciklus a telepítést érinti) → **merge** (`09b`, `as-merge`) |
| Dev deploy · dev-teszt · teszt-menedzsment feltöltés · tagelés · **kiadás** · prod | PR nélkül a deploy és a dev-teszt a ciklus része, ha a projekt `Ciklusvégi dev-teszt: igen` (alapból `nem`: a cikluson kívül, a CI-ban vagy kézzel); a többi **a projekt CI/CD-jéé** | a merge utáni telepítés **a projekt CI/CD-jéé** (a validálás dev deployja a merge előtt, a helyi gépen fut, ha a projekt kéri) |

Gyakorló telepítésben (`--training-mode`) a validálás és a ciklusvég dev-teszt utáni javító köre legfeljebb két kört fut egy javítással, tesztátnézés és telepítés nélkül, és utána nyitott tétellel is továbbmegy — lásd [Gyakorló mód](installation.md#gyakorló-mód---training-mode).

**Miért különbözik a két ág?** A keret **ciklus-fogalmakkal** dolgozik: minden bizonyítéka egy ciklushoz és egy körhöz kötődik. A PR-es ágon a dev-környezet osztott erőforrás, és a telepítés a `main` egy **állapotát** viszi ki — nem egy ciklust: egy zöld dev-teszt azt bizonyítja, hogy „a `main` adott állapota működik", és semmit nem mond külön egy ciklusról. Egy olyan képességet, amit a keret nem tud helyesen a saját fogalmaihoz kötni, jobb kihagyni, mint hamis bizonyítékot termelni vele.

A **PR nélküli ágon** ez másképp áll: egy fejlesztő dolgozik, nincs párhuzamos merge, és ha a projekt a ciklusvégi dev-tesztet kéri (`Ciklusvégi dev-teszt: igen`), a deploy a merge **előtt** fut, a ciklus ágának kódjával — így a dev-teszt pontosan a ciklust méri, a bizonyítéka a ciklus mappájába kerül (`test-report/dev-test/`), és a bukás még a merge előtt javító hurokba megy. Ezért a PR nélküli ág a **POC-ra, kísérleti, egyfejlesztős** projektekre való; komolyabb fejlesztésre a PR-es ág ajánlott.

**A telepítés kipróbálása mindkét ágon a kereten belül van, a merge előtt.** Ha a ciklus a telepítést érinti (a terv `Telepítést érint: igen` mezője), a terv a kipróbálásról `igen`-nel dönt (`Telepítés kipróbálása a validálásban` — a tervíráskor a Felhasználó dönti el, ciklusonként; `nem`-nél a fejlesztő gépén a próba-telepítés, a `package-smoke` és a dev deploy kimarad, a PR köre viszont akkor is próba-telepít), és a projekt `Próba-telepítés állapota` `ready`, a validálás teljes köre **próba-telepítéssel** zárul: a projekt saját hookja (`.alespec-hooks/sandbox.sh`) a végleges telepítő készletből a ciklus nevével előállított példányt egy **próba-célba** telepíti (`sandbox` mód: homokozó a dev-környezetben; `local-cluster` mód: helyi klaszter), smoke-teszteli, majd lebontja — a közös dev-környezet futó példányához nem nyúl. Ugyanez a hook fut a `07`-ben, a PR körében (központosított úton a CI-ben) és a `09` javító hurkában. Ami a kereten kívül marad: a PR-es ágon a merge **utáni** valódi dev-telepítés, az a projekt CI/CD-jéé. A hook szerződése: [conventions.md](conventions.md#a-próba-telepítés-és-a-alespec-hookssandboxsh).

**A dev deploy a validálásban — ha a projekt kéri, mindkét ágon.** A `conventions.md` `## Telepítést érintő változások` szakasza dönti el, hogy a telepítést érintő ciklus validálása — ha a ciklus terve a kipróbálásról `igen`-nel dönt — a próba-telepítés után a **közös dev-környezetre is telepítsen**, és ott dev-tesztet futtasson (`Dev deploy a validálásban: yes`), és melyik úton: `all` — a PR-es ágon is, `no-pr` — csak PR nélkül. A dev deploy **mindig a fejlesztő gépén, a helyi validálásban** fut, a topológiától függetlenül; a PR köre (`pr-validate`) nem telepít a dev-környezetre. A PR nélküli ciklusvég ettől függetlenül újra telepít — a léptetett, landoló verziót. A feltételek és a döntési tábla: [conventions.md](conventions.md#telepítést-érintő-változások-mikor-telepít-a-validálás).

## Ciklusok és verziók

### A ciklus a fejlesztés egysége

A ciklusok **egymás után** következnek, és **minden ciklus pontosan egy verziót termel** — kivéve a
segédkód-ciklust (lent). A verziót a keret lépteti; a `VERSION` fájl a projekt gyökerében az igazság forrása.

**Viselkedést érintő kódot cikluson kívül nem lehet módosítani.** Az SDD megkerülése nem opció —
ezért **minden ciklusnak van verziója; ciklus nélküli verzió csak az apró út kifejezett kérésre adott
`PATCH`-e**, és minden viselkedés-változás visszakövethető ahhoz a spec-hez, tervhez és
bizonyítékhoz, amiből lett. **A kivétel az apró út** (`/as-small-change`): POC-hoz és gyors
beavatkozáshoz, tényleg csak nagyon apró, viselkedést nem érintő változásra (pl. egy config map),
cikluson kívül, verzió nélkül (kérésre `PATCH`) — éles kódhoz a quick-flow vagy a teljes ciklus való.
**A segédkód-ciklus sem léptet:** ha egy ciklus csak tesztelési segédkódot változtat (mock, stub,
teszt-app, segédscript — a `conventions.md` `## Tesztelési segédkód` táblája szerint), a termék nem
változik, ezért a ciklusvég nem léptet verziót (`VERSION_STEP=NONE`), nem telepít és nem dev-tesztel
([Konvenciók](conventions.md#tesztelési-segédkód-ami-nem-a-termék)).

### Melyik számjegy mozog

A verzió semver: `MAJOR.MINOR.PATCH`.

| Számjegy | Ki lépteti | Mikor |
|---|---|---|
| `MAJOR` | **a keret javasolja, a felhasználó hagyja jóvá** | jel láttán (lásd lent); a `plan.md` `Verzió-lépés: major` mezője (gépi mező: más értéket a `03a` és a `05` kapuja megállít) — váltáskor a `MINOR` és a `PATCH` nullázódik |
| `MINOR` | **a keret** | minden normál ciklus (a segédkód-ciklus semmit nem léptet) |
| `PATCH` | **a keret** | hibajavító ciklus; az apró út kifejezett kérésre |

**A `MAJOR` jelei** — ha bármelyik fennáll, a `02` vagy a `03a` **kötelezően rákérdez**, javaslattal és indokkal; jel nélkül nincs kérdés, és a keret semmit nem számol:

| Jel | Miért törés |
|---|---|
| szerződés-elem **kivezetése** (endpoint, mező, enum, hibakód) | a régi hívó eltörik |
| egy **kompatibilitási verzió kivezető ciklusa** | a contract-fázis maga a törés |
| **szerződés-változás a régi verzió megtartása nélkül** | nincs mellette kompatibilitási verzió |
| **destruktív séma-migráció** | adat-szintű törés |

Nem jel a törő interfész, ha mellette a régi verzió megmarad (in-app verziózás, `3.1`) — ott a `MINOR` elég.

A léptetés a **merge ágában** történik — a PR-es ágon a fő branch behozása, a PR nélkülin a fő ág ellenőrzése után —, a PR körének validálása (PR nélkül: a deploy) **előtt** — így az utolsó
kapu pontosan azt méri, ami landol, és egy félbehagyott ciklus nem „fogyaszt" verziót.

A natív verzió (`pom.xml`, `package.json`, `Chart.yaml`) szinkronban tartása a `conventions.md`
`## Verziózás` szekciójának verzió-szinkron tábláján (modul · munkakönyvtár · parancs) át megy — modulonként egy sor, a modul mappájából (a léptetést a `version-bump.py` végzi, egyetlen hívással): a natív fájlt **a projekt saját eszköze** írja,
nem a keret. Ettől marad a keret ökoszisztéma-semleges.

**Az első ciklus építi a buildet.** Egy üres (vagy félkész) repóban a beállítás a build-függő sorokat — a teszt-futtatás, a riport, a verzió-szinkron — `planned — <a tervezett parancs>` alakban írja: a fázisok nem állnak meg rajta, a `07` és a `09` igen. Az `01` a `conventions-check.py planned` listáját a következő ciklus kötelező tételeként veszi fel; a terv fejléce `A ciklus a buildet építi: igen`, a terv leltárban sorolja, mit kell a buildnek futtatnia (a tervezett sorok, a kötött plugin-példányok, a tesztkeret), és a ciklus a sorokat a valódi parancsra írja át — a próba a saját validálásában fut (a deployert építő ciklus mintájára).

### Kidolgozott példa

Kiindulás: a `main`-en `0.32.0` áll, élesben a `0.30.0` fut, a fejlesztő a 33-ason dolgozik.
Bejön egy hibajavítás:

| Lépés | Ciklus | Lépés | `VERSION` a `main`-en |
|---|---|---|---|
| kiindulás | — | — | `0.32.0` |
| a bugfix beelőz | `cycle-32.1_bugfix_login-500` | **PATCH** | `0.32.1` |
| a 33-as merge-el | `cycle-33-<név>` | **MINOR** | `0.33.0` |
| egy ciklus elé szúrva (a futó 34-es 35-ös lesz) | `cycle-34_priority_<név>` | **MINOR** | `0.34.0` |

**Három dolog, ami ebből nem olvasható ki magától:**

1. **A lépés mindig a `main` AKTUÁLIS verziójából indul**, nem az érintett kiadáséból. A hiba a
   `0.30.0`-n jelentkezett, de **nincs `0.30.1`** — a javítás a `main`-ről megy ki, ami már
   tartalmazza a 31-est és a 32-est. Itt fizetjük meg a roll-forward árát: nem szállítható
   javítás a `0.30`-ra anélkül, hogy a 31–32 is kimenne.
2. **A `MINOR` léptetés nullázza a `PATCH`-et** (`0.32.1` → `0.33.0`). A javítás nem vész el: a
   `0.33.0` tartalmazza a `0.32.1`-et, csak külön már nem látszik. A nyoma a tagben marad.
3. **A ciklusszám és a verzió szétválik.** A bugfix ciklus a **32.1** azonosítót kapta, és a
   **`0.32.1`** verziót — a hasonlóság véletlen: a ciklusszám azt mondja meg, **hol áll a munkadarab
   a ciklusok sorában**, a verzió azt, **mit tartalmaz a kiadás**. A kettőt nem szabad összeolvasni.
   A `32.1` a futó (már elkezdett) 33-as **elé** szúrt hibajavító ciklus: a `.1` alsorszám jelzi,
   hogy időben megelőzi a futót; a 33-as száma végleges — az elkezdett szám végleges, kivéve, ha egy
   előrevett ciklus elé kerül: akkor eggyel hátrébb tolódik —, és a roadmap tervezett tételei sem
   tolódnak. Futó ciklus nélkül a hibajavító ciklus a következő egész számot kapja
   (`cycle-34_bugfix_<név>`), és a tervezett tételek mögé tolódnak.

Több egymás utáni bugfix sorozatban megy: `0.32.1` → `0.32.2` → …, majd a következő normál ciklus
`0.33.0`-ra visz.

## Mindig előre menekülünk

**Roll-forward: régi kódhoz nem nyúlunk.** Nincs karbantartó ág, nincs visszaágazás egy kiadási
tagről, nincs cherry-pick oda-vissza.

**Nincsenek párhuzamos verziók** — egyetlen élő kódvonal van, a `main`. Egy éles hiba javítása a
`main`-en készül, és a következő kiadással távozik, a közben elkészült ciklusokkal együtt.

Ezt két dolog teszi vállalhatóvá.

### In-app verziózás (expand–contract)

**Minden fejlesztés expand–contract módban készül.** Ha egy ciklus inkompatibilisen változtat egy
interfészt, a régi verziójú szolgáltatás **megmarad mellette a jelenlegi kódban**, és egy későbbi
ciklus vezeti ki.

A régi viselkedés tehát nem egy régi *kódvonalon* él tovább, hanem a **mostani kódbázisban**,
verziózott szolgáltatásként. **Ez az, ami lehetővé teszi, hogy az élesben futó kódot a jelenlegi
kódban javítsuk.**

Miért jobb, mint egy karbantartó ág: egy ágon a régi kód **rohad**, és senki nem futtatja a
tesztjeit. In-app verziózással ugyanaz a teszt-szvit méri minden ciklusban — a kompatibilitási
ígéret **mérhető** lesz, nem remélt. Ezért **minden élő in-app verzióra kötelező teszt**.

### Feature flag

Ha egy elkészült működést **még nem akarunk élesre engedni**, flag mögé kerül — mert
roll-forwarddal különben az is kimenne. A flag maga projekt-képesség; a keret annyit követel meg,
hogy a **döntés rögzüljön a specben**.

### Ami ideiglenes, annak kivezetési dátuma van

**Minden ideiglenes szerkezet kivezetése a roadmapba kerül — a létrehozása pillanatában.**

| Mit hoz létre a ciklus | Mi kerül a roadmapba |
|---|---|
| Kompatibilitási verzió (in-app) | a kivezető ciklus tétele |
| Feature flag | a flag kivezetésének tétele, **dátummal** |

**Hogyan:** a spec kötelező `## Ideiglenes szerkezetek` szekciója soronként egy `TMP-NN`-t deklarál (típus · mit tart meg · kivezetési kritérium · határidő — flagnél kötelező dátum; ha nincs ilyen: `nincs ideiglenes szerkezet`), és a `02` ugyanabban a commitban felveszi a sort a roadmap `## Kivezetési tételek` táblájába. A `01` a be nem ütemezett sorokat ciklusként ajánlja. A kapu (`analyze-gate-check.py --temp-only`, és az `05` minden körében) kétirányban joinolja a kettőt; azt, hogy a spec bevezet valamit, de nem deklarálja, a `quality-check-spec` és az `as-analyzer` fogja meg. Minden élő verzióra kötelező teszt jár.

A „valamelyik jövőbeli ciklusban majd kivezetjük" **szándék, nem artefaktum**. Enélkül a verziók
és a flagek felhalmozódnak, és az alkalmazás múzeummá válik. A spec rögzítse a **kivezetési
kritériumot** is (pl. „ha a v30 forgalom 30 napig nulla"); azt, hogy *ki használja még*,
telemetria mondja meg — az a kereten kívül van.

**Amit az in-app verziózás NEM old meg:** a destruktív séma-migrációt. Egy adatbázisnak egy alakja
van; ha egy ciklus oszlopot töröl vagy jelentést vált, azt nem lehet két verzióban tartani.

## Párhuzamosság — pontosan

**Az implementációs sáv egyszálú, a tervezés nem az.**

| Fázis | Párhuzamosan futhat? | Miért |
|---|---|---|
| `01`–`05` (ciklus, spec, terv, taskok, analyze) | **Igen**, külön `git worktree`-ben | Csak a ciklus saját mappáját írják |
| `06`–`09` (implementálás → merge) | **Nem** | A `06` a forrásfát írja, a `07` közös futtatási erőforrást fogyaszt, a `08` ütköző fájlokat ír, a `09` a `main`-t igényli |

A sávot az **aktív** munka foglalja, nem a megnyitott ciklus: egy **felfüggesztett** ciklus
(minden commitolva, az ág leparkolva, a mappájában `suspended.md` jelölő) nem foglalja — de amíg a jelölő áll, minden fázis-skill belépője (`main-ahead-check.py`) megáll — CI-ben is —, és a `/as-synchronize`-re irányít.

**Ha mégis keletkezik párhuzam** — jellemzően egy beelőző hibajavítás miatt —, azt a később
mergelődő ciklusban **még a fejlesztési időben, a ciklus ágán** kell szinkronizálni, nem a merge
pillanatában. Erre való a `/as-synchronize` (lásd lent: [Szinkronizálás](#szinkronizálás--as-synchronize)).

**A roadmap kivétel:** azt a tervezési ablakban is mindkét ciklus írja, és ez nem okoz megállást —
a fő branch behozásakor a `roadmap-merge.py` ciklus-szakaszonként egyesíti a két oldalt, és csak
akkor kérdez, ha ugyanazt a szakaszt mindkét oldal érdemben átírta.

## A hibajavítás

### A belépő: `/as-report-bug`

> **A keret saját elakadása nem ide tartozik:** ha nem a projekt hibás, hanem az ale-spec akadt el vagy viselkedett rosszul, a `/as-report-alespec-issue` ír róla elemzést a keret fejlesztőinek; a megálló záró üzenetek egy sorban emlékeztetnek rá. Ami kifelé megy, abban ügyféladat nem lehet: a küldés előtt a projekt nevei és útvonalai helyettesítővel állnak, és géppel meg egy friss szemű ágenssel is átnézi.

Nem fázis: státuszt nem változtat, kódot nem ír, bármikor futtatható. Két dolgot csinál.

**Gyűjt.** Hibaanyag, jegyszám, repró-lépések, az érintett kiadás (`found-in: 0.30.0`), egy brainstorm
munkafájlja (`/as-report-bug brainstorm: NN`: a feltárt tények, a gyanús kódút és a repró terve kész
bemenet, a hibajegybe a tartalma kerül), és a **reprodukáló teszt** — ebből lesz a javítás `[RED]`-je. A hiányzó adatokra rákérdez. Ez azért
kell, mert a hibaanyag egyébként a beszélgetésben marad, és egy `/clear` megeszi.

> A `found-in` **eredet**, nem branch-alap: roll-forward mellett a javítás nem a `0.30.0`-ból megy
> ki, hanem a `main`-be kerül.

**Ítél.** A repró után és az irányítás előtt egy kutató subagent (`as-researcher`) megkeresi a gyanús kódutat, és azt, hogy a spec, a doksi, egy teszt vagy egy korábbi hibajegy leírja-e a tapasztalt viselkedést. Ebből a skill ítéletet mond — `valódi hiba`, `elvárt viselkedés` vagy `duplikátum` —, súlyossággal (`blokkoló` · `magas` · `közepes` · `alacsony`); az ítélet ajánlás, a felhasználó felülbírálhatja. **„Nem hiba” ítéletnél** nincs irányítás és nincs felfüggesztés: futó ciklusban a hibajegy `Lezárva — nem hiba` státusszal commitolódik a `bugfix-XX/` mappába (a fázisok nem olvassák be), futó ciklus nélkül csak az indokolt válasz készül.

**Megkeresi a futó ciklust — minden ágon.** A skill a mostani ágtól függetlenül megkeresi a nyitott ciklusokat (`cycle-open.py --list-open`: a fő ágba be nem olvasztott ciklus-ágak, helyiek és távoliak; az elvetett ciklus ága — a roadmap `## Törölt ciklusok` szakaszában — és a spec / terv külső review-jának ága — `<a ciklus ága>--review-<fázis>` — nem számít) — egy aktív ciklusnál tiszta munkafával átvált az ágára, többnél megkérdezi, melyik a futó. **A felfüggesztett ciklus a számozásban futónak számít:** ha csak felfüggesztett nyitott ciklus áll, az új hibajavító ciklus elé kerül, kérdés nélkül (felfüggesztett ciklusba nem ír). **A hibajavítás helye ciklusonként egyszer dől el, az első hibánál:** ha a ciklus egyszer külön hibajavító ciklust kapott, a szinkron után sem kerül a mappájába hiba — az újabb hiba is elé szúrt hibajavító ciklust kap, kérdés nélkül (a `--list-open` jelzi: egyszer már felfüggesztve). **Futó ciklus** csak akkor nincs, ha egy nyitott ciklus sincs, egyik ágon sem. **A `/as-cycle-status` is tud az ágakról:** ha a kért ciklusnak nyitott ága van, és nem azon állsz, a kimenet tetején figyelmeztetés áll a `git switch <ág>` paranccsal, és a fázis-állapotokat nem ítéli meg (így nem mond hamis „MÉG NEM FUTOTT”-ot); a csak ignorált maradványt tartalmazó mappa csonka mappa, állapot nélkül, az ág nevével; a ciklus nélküli hívás listájában a nyitott ágak ciklusai is ott állnak, az ág nevével. Egy nyitott tervezési fázisnál, amelynek záró kapuja már zöld, a sor „KAPU ZÖLD — a fázis újrafuttatása zárja”, a következő lépés a fázis parancsa.

**Irányít.** Valódi hibánál két szempont alapján ajánl: a futó ciklus fázisa, és hogy a hiba a futó ciklusé-e (az érintett ciklus a futó, vagy a gyanús kódút a futó ciklus tervezett változásai közé esik). Egy korábbi, kiadott ciklus hibájánál az ajánlás a tervezés alatt is a külön hibajavító ciklus — a futóban a javítás a funkcióval együtt, `PATCH`-lépés nélkül menne ki. A kérdésben a súlyosság is látszik, ebből dönthető el, megéri-e felfüggeszteni a futó ciklust; bármelyik választható — két kivétellel, ahol a kérdés el sem hangzik: **ha a futó ciklus maga is hibajavító ciklus**, az új hiba annak része (futó hibajavító ciklust másik nem előzhet meg), **ha a futó ciklus felfüggesztett**, az új hibajavító ciklus elé kerül. A külön ciklusnál a flow-ra is ajánl: `quick-flow` a kicsi, egy komponensre szorítkozó javításra, teljes flow, ha több komponenst érint, vagy a spec szerinti viselkedést változtatja:

| A futó ciklus hol tart | Az ajánlás |
|---|---|
| Nyitva, a spec még nem indult (a `01` után) | A bugfix legyen a **futó ciklus része** (a `02` bemenetként olvassa) |
| Még a tervezési fázisban (`02`/`03`/`04`) | A bugfix legyen a **futó ciklus része** |
| Már túl a tervezésen (`05`–`09`) | **Külön hibajavító ciklus**, ami logikailag megelőzi a futót |
| A futó ciklus maga is hibajavító ciklus | A bugfix a **futó hibajavító ciklus része** (`bugfix-XX/`) — kérdés nélkül |
| Csak felfüggesztett ciklus áll (más ágon is) | **Külön hibajavító ciklus** a felfüggesztett **elé** (`NN.M`) — kérdés nélkül |
| Egy nyitott ciklus sincs, egyik ágon sem | **Külön hibajavító ciklus**, fő sorszámmal — kérdés és felfüggesztés nélkül |

### Első eset — a futó ciklus része

A hibaanyag a ciklus mappájában kap egy `bugfix-XX/` almappát (benne a `bug-report.md`), és a
**`02` meg a `03a` bemenetként olvassa** — a `02` a viselkedést (elfogadási feltétel + a
reprodukáló teszt), a `03a` a megvalósítást. Több ilyen mappa is lehet. A mappa **státusz-mezőt** hordoz (`Rögzítve` →
`Bedolgozva`), hogy egy `/clear` után is eldönthető legyen, beépült-e már; a „nem hiba” ítéletű hibajegy státusza `Lezárva — nem hiba` — ezt egyik fázis sem olvassa be, és a ciklus záró üzenete sem ajánl miatta szinkronizálást.

Ez az egyszerű eset: a ciklus még tervez, tehát a javítás rendesen betervezhető — nincs
scope-sértés és nincs visszalépés.

### Második eset — külön hibajavító ciklus

A `/as-report-bug` kezeli a git-et: mindent commitol a futó ciklus ágára, a mappájába
**felfüggesztés-jelölőt** (`suspended.md`) tesz, majd a `main`-ről új ágat és ciklusmappát nyit
(a hibajegy a `bugfix-01/` alá kerül, a ciklus a roadmapba), és átvált rá:

```
cycle-32.1_bugfix_login-500
```

A számot a `/as-report-bug` a `cycle-open.py`-jal kéri (`--bugfix --before 33`): a futó 33-as előtti, legnagyobb elkezdett egész szám (`32`) a következő szabad alsorszámmal — `32.1`, utána `32.2`; a futó `01` előtt `00.1`. **A szám a helyet hordozza:** a `.1` jelzi, hogy a hibajavító ciklus időben megelőzi a futót, a roadmapban a futó ciklus elé kerül (`## Cycle 32.1 — <cím> (bugfix)`), és a tervezett tételek **nem tolódnak**. A név a `bugfix` szót hordozza, a javított ciklus számát nem: a hiba több ciklusból is eredhet — hogy melyikből, azt a hibajegy `Érintett ciklus` mezője mondja. **Futó ciklus nélkül** (egy nyitott ciklus sincs, egyik ágon sem) a hibajavító ciklus a következő egész számot kapja — `cycle-34_bugfix_login-500` —, és a roadmap tervezett tételei mögé tolódnak (a `cycle-open.py` végzi, a záró üzenet kimondja). Futó hibajavító ciklust másik hibajavító ciklus nem előzhet meg: a `cycle-open.py --before` erre megáll. A fő ágra váltás után a felfüggesztett ciklus gitignore-olt futási termékei (riportok, coverage, a `05` szeletei) a lemezen maradnának, és a ciklus mappája az új ágon is ott állna; a `cycle-open.py` az új ág nyitása előtt eltakarítja őket (a követett tartalom a felfüggesztett ág commitjaiban megvan), más nem követett vagy gitignore-olt fájlnál pedig megáll, és semmit nem töröl.

Quick-flow-val a név `cycle-32.1_bugfix_quick-flow_login-500` — előbb a `bugfix`, utána a flow-tag; hogy teljes ciklus vagy quick-flow lesz, a hiba súlyától függő döntés. A régi nevű hibajavító ciklusok (`cycle-34_bugfix-for-32_…`, `cycle-34_quick-flow_bugfix-for-32_…`) maradnak, ahogy vannak: a keret a számukat olvassa, és ugyanúgy hibajavító ciklusnak ismeri. A hibajavító ciklus normál módon fut végig, a merge-kor `PATCH`-et léptet, és a
ciklusvég záró üzenete a scriptből adja a visszatérést: figyelmeztet a felfüggesztett ciklusra (az ága, a fázis, ahol
megállt), a szinkron parancsát és a várható folytatást adja — a fő ágon állva a `/clear` előtt a váltás parancsát (`git switch <ág>`) is —, és az ágens felajánlja a visszaváltást; a
felfüggesztett ágon az első lépés a `/as-synchronize`. A jelölő addig minden fázis-skillt megállít — a szinkron nem
felejthető el.

### Egy ciklus elé szúrása — `/as-add-cycle-before-current`

Egy **nem hiba jellegű**, sürgős feladat a futó ciklus elé kerülhet: az új ciklus a futó ciklus **számát veszi át** (`cycle-34_priority_<név>`), a futó és minden mögötte álló, nem lezárt ciklus **eggyel hátrébb tolódik** (a 34-esből 35-ös lesz), a futó felfüggesztődik. A futó ciklus bármely fázisban állhat — a hiányzó terv nem akadály; a próbafuttatás (`--dry-run`) a futó ciklus dokumentumait is kiírja. **Melyik ágon mi történik:** minden eltolódó ciklus a saját ágán számozódik át (`cycle-renumber.py`, egy hívás: `git mv` a mappára, a roadmap címsorai és hivatkozásai, a futónál a `suspended.md` az `Előrevett ciklus` mezővel, egy `cycle-<új>: renumber (…)` commit, `git branch -m`); a nyoma a minden ágon azonos `specs/renumber-log.md` napló. Az új ciklus ága a fő ágról nyílik, a roadmapot és a naplót a futó ciklus ágáról veszi át. **A szinkron** ezután változatlanul működik: a felfüggesztést okozó ciklus — hibajavító vagy előrevett — beolvadása után a felfüggesztett ágon a `/as-synchronize` behozza a fő ágat, a roadmapot pedig a `roadmap-merge.py` a napló szerint eltolva fésüli össze. A ciklus régi számú commitjait a keret a mappája szerint keresi (a napló alapján), így az elé szúrt ciklus azonos számú commitjai nem keverednek bele. Részletesen: [Egy ciklus elé szúrása](full-flow.md#priority-cycle).

## Szinkronizálás — `/as-synchronize`

Egy belépő, három ág. Ha a fő branch **előrébb jár** a ciklus ágánál, minden fázis-skill megáll, kiírja a tényt, és felajánlja ezt a parancsot (a ciklusvég, a `00`/`01`, a cikluson kívüli segédparancsok és a CI-futás kivétel).

**A) Volt hibajavító ciklus.** Előbb gépileg ellenőrzi, hogy a hibajavító ciklus (a `suspended.md` `Hibajavító ciklus` mezője) a fő branch roadmapjában lezárt-e (`✅`): ha nem, megáll, mert a ciklus a javítás nélkül folytatódna (`main-ahead-check.py --suspension`). Utána behozza a friss `main`-t a ciklus ágába — rebase, ha az ág nincs
pusholva; **merge**, ha PR van nyitva rá —, törli a felfüggesztés jelölőjét, és az `05-analyze`-ra
adja át a szót: horgonyok, fájllétezés, terv↔kód konzisztencia, szemantikai kör. `PASS` esetén a
ciklus ott folytatódik, ahol tartott; `FAIL` esetén a megállapítások a terv- vagy a task-fázis
dolga. A roadmap ütközését a behozás közben a `roadmap-merge.py` gépileg oldja fel; csak a többi
fájl ütközése állítja meg.

A referenciapont a **`main`**, nem a bugfix ága: a hibajavító ciklus ága a merge után törlődik, és
közben több is landolhatott.

**B) A bugfix a futó ciklusba került.** A még be nem dolgozott (`Rögzítve`) `bugfix-XX/`
hibajegyekből dolgozik, megállapítja, meddig jutott a ciklus, és megmondja, melyik fázistól kell
újrajárni (a `02`-től, ha a viselkedés változik; a `03a`-tól, ha csak a megvalósítás). A
bedolgozó fázis **újranyitja a saját, már kész dokumentumát**, bedolgozza a hibajegyet, és a hibajegy státuszát `Bedolgozva`-ra írja; a lánc innen a következő fázisokon végigmegy. A `failed-validation-NN.md` hibaleírást is a megnevezett fázis dolgozza be (kódhibát a `06`, a generált dokumentáció eltérését a `08`); a jóváhagyott spec és terv hibája viszont nem visz vissza a `02`/`03`-hoz, hanem mechanikus javítás vagy drift lesz (lásd lent: [Hol van kódreview és hol vannak tesztek](#hol-van-kódreview-és-hol-vannak-tesztek)).

**C) A fő branch egyszerűen előrébb jár.** Jelölő és hibajegy nélkül: behozza a friss `main`-t a ciklus ágába (az A) ág szabályaival), és a ciklus helyzete szerint adja át a szót: validálás után a validálásnak (az újraelemzés elmarad, teljes flow-ban utána a doc-sync jön), elemzés után az `05`-nek, tervezés közben a soron következő fázisnak, quick-flow ciklusban a quick-flow-nak. A helyi fő ágat is nézi: ha az előrébb jár az `origin`-nál (egy másik ciklus PR nélkül beolvadt, de még nincs push-olva), azt hozza be; ha a kettő elágazott, megáll, és előbb a fő ágat kell rendbe tenni (`git pull` a fő ágon).

**Amit egyik ág sem csinál:** nem ír felül jóváhagyott artefaktumot, és **nem futtatja le maga a
fázisokat**. A fázisok külön skillek, saját belépő kapuval; a parancs **irányít és könyvel**, a
fázist a fejlesztő futtatja.

## Hol van kódreview és hol vannak tesztek

**Emberi review a tervezésben — kérésre.** A kész spec-re (`02`) vagy a teljes tervre (a `03b` végén, a kód-terv és a teszt-terv együtt) PR (GitLabon MR) kérhető a ciklus ágára (`/as-external-review-create`, GitHubon és GitLabon); innentől a ciklus zárva, és a fázis addig nem zár, amíg a PR-t a szerzőn kívül valaki a review-ág utolsó commitja után jóvá nem hagyta. A kört a PR szerzője viszi az `/as-external-review-process`-szel: interjú a megjegyzésekről, a módosítandók az eredményfájlba kerülnek, a javítás ugyanarra a PR-re megy, a jóváhagyás után pedig a process olvasztja be a PR-t és zárja a fázist. Kérés nélkül a tervezés a mai úton zár; a ciklusvégi kód-PR (`09a` / `09b`) ettől független.

A tesztelés a fejlesztő gépén kezdődik, és a ciklusvég két ága szerint folytatódik.

**A `07-validate` köre — a minőségi kapu.** A ciklus ágán, a merge előtt. Négy lépés, olcsótól a drágáig:

1. **gyors tesztek** (unit, integrációs, typecheck);
2. **statikus réteg** — a `validate_scan` pont plugin-példányai (alapból a Sonar, `01-sonar-local`; mellette például egy lint vagy egy biztonsági szkenner; példányonként a válasz a kör `plugins/validate_scan/<példány>/result.json`-jában — [Pluginok](plugins.md)) **és a kódreview** (az `as-reviewer` ágens a ciklus diffjén), csak ha a gyors tesztek zöldek;
3. **nehéz tesztek** és regresszió (E2E); `ready` deploy mellett a **`package-smoke`** is — elindul-e a megépített csomag a telepítési sablon konfigurációjával (vagy kimondott kivétel; nélküle már a belépő megáll; a telepítést érintő ciklus `nem` kipróbálási döntésénél nem fut); ha a ciklus a telepítést érinti, és a terve `igen`-nel dönt, utána a **próba-telepítés** (a projekt hookja próba-célba telepít, smoke-tesztel és lebont — a bukása ugyanabba a javító hurokba megy, a környezeti hiba megállít; ha a `Próba-telepítés állapota` nem `ready`, kimondott kihagyás, és `needed` / `planned` mellett a pótlás parancsa `/as-project-setup deploy`);
4. **DoD-, task- és riport-kapuk.**

A zöld teljes kör végén az **`as-test-reviewer`** ágens összeveti a teszteket a `test-conventions.md`-vel, a speccel és a tervvel. A statikus réteg azért előzi meg a nehéz teszteket, mert a findingjaik javítása megváltoztatja a kódot — fordított sorrendben minden finding ára egy eldobott E2E-futás lenne. A riport a `test-report/validate/validation-report.md`, körönként egy `round-NN/` mappával (benne a kör review-ja, `code-review.md`, és a tesztátnézés, `test-review.md`). A riport körönként négy szakasz: teszt lépések, megállapítások (`Állapot`: új · nyitva · lezárult · nem javítjuk), javított tételek (mi változott, melyik fájlban) és a kör döntése. A hurok **legfeljebb három javítási kísérletet** tesz; **a megállás előtt besorol:** ha egy nyitott `Must fix` tartalmi (köztük, ha a helyes javítás egy `DoD-NN` szövegével ütközik — `[spec-ütközés: DoD-NN]`), drift jön, a három kísérlet után is. Ha a hiba nem szűnik meg, vagy eleve nem javítható, a validálás megáll, és `failed-validation-NN.md` hibaleírás készül a javasolt fázissal (kódszintű döntés → `06`; tervezési fázisba nem küld vissza).

**Ha a hiba a jóváhagyott spec-ben vagy tervben van.** Az elírást, egy rossz parancs-cellát, egy futás közben igazolt futtatási előfeltétel (környezeti változó, indító flag, port) pótlását a terv e2e-infrastruktúra szakaszában a validálás helyben javítja (**mechanikus javítás**, a `Módosítások` naplóba írva; hogy valóban mechanikus-e, a `contract-guard.py` szerkezeti összevetése dönti el). A **tartalmi** hiány — a zöldhöz teszt- vagy DoD-módosítás kellene, a helyes javítás egy `DoD-NN` szó szerinti szövegével ütközne (fordított irány, a review `[spec-ütközés: DoD-NN]` jelölése), vagy a terv egy DoD-pontot nem fed le — **drift**: `spec-drift-NN.md` / `plan-drift-NN.md` és a `tasks.md` `## drift-NN` szekciója készül, a felhasználó jóváhagyja, a változás a helyére épül, a drift taskjait az `as-implement-fixer` végzi, és új teljes kör indul. Egy ciklusban legfeljebb három drift lehet; a PR körében a drift csak javaslat. Részletesen: [A jóváhagyott spec és terv változása](full-flow.md#a-jóváhagyott-spec-és-terv-változása-mechanikus-javítás-vagy-drift).

**PR-es ágon — a PR köre (`09b`, `as-merge`).** A fő branch behozása és a verzió-léptetés után **ugyanaz a validáló skill fut** a `test-report/pr-validate/` mappába (quick-flow ciklusban az `as-validate-quick-flow`), mint a fejlesztő gépén, ugyanazzal a javító hurokkal — a kód- és tesztreview tehát nem külön lépés a PR-en, hanem a validálás része. A próba-telepítés is ugyanazt a projekt-hookot hívja (a CI-ben `AS_CI_RUN=1` mellett); a merge utáni valódi dev-telepítés a projekt CI/CD-jéé marad. Ha a helyi zöld teljes kör ugyanerre a kódra szól, a kör kihagyható (`skipped.md`; telepítést érintő ciklusnál csak akkor, ha a helyi kör próba-telepítése valóban lefutott — a terv `nem` döntésénél ezért nem hagyható ki, és a PR köre próbával fut); ha mégis javít, a helyi validálás hiányos volt. Ember csak akkor kell, ha a hiba három kísérlet után sem javul, nem javítható, vagy drift-javaslatról kell dönteni (a drift-javaslatos megállás emberi döntés, nem `EXHAUSTED`); javítás után a PR-en komment szól, és ha a projekt beállította, az `after_merge` pont egy `webhook` / `command` példánya értesít (a fejlesztő a folytatás előtt `git pull`-t futtat). **A beolvaszthatóságot a szolgáltató policy-je mondja ki**; ajánlás: két kötelező jóváhagyás, egy **Tesztelőtől** és egy **Fejlesztőtől** — a keret ezt nem kényszeríti ki.

**PR nélküli ágon — deploy + dev-teszt (`09`, `as-merge-deploy-test`).** Merge előtti tesztkör nincs: a helyi `07` a minőségi kapu. A skill a fő ágat **nem hozza be**, hanem megméri (`pr-round.py fresh`): ha nem mozdult — a validálás utolsó zöld teljes köre a mai fő ág csúcsán áll, és azóta nem változott kód —, újratesztelés nélkül megy tovább; ha mozdult, a deploy előtt megáll, és a teendőt adja: `/as-synchronize`, utána `/as-validate` (teljes flow-ban `/as-doc-sync` is), utána újra a `09`. Az eredmény sora a dev-teszt riportjába (`test-report/dev-test/dev-test-report.md`) és a záró üzenetbe kerül; ugyanide írja a script kísérletenként a dev-teszt eredményét is (a futott kategóriák, a darabszámok, a bukott tételek). Az ellenőrzés és a léptetés után — ha a `Deploy állapota` `ready`, és a `Ciklusvégi dev-teszt` `igen` (`nem` mellett, ami az alapérték, a skill egy mondatban kimondja, hogy a dev deploy és a dev-teszt a cikluson kívül történik, és beolvaszt) — a skill megerősítést kér, három választással: telepítés · nem · a deploy kimarad, és a dev-teszt a futó példányon fut (ezt ajánlja, ha a terv `A ciklus maga telepít` mezője `igen`). Utána telepít a teszt-környezetre, health-checket vár, és lefuttatja a dev-tesztet — csak a telepített példány elleni teszteket: a `dev-test` sor környezete nem lokális (`test-report/dev-test/`; a riport-kapuja csak a lefutott kategóriák riportjait kéri). Bukásnál a bizonyíték marad, a `Hiba-diagnosztika` parancsa menti az okot (`dev-test/diagnostics.log`), és **önjáró javító hurok** indul, emberi beavatkozás nélkül, a PR körének mintájára: a validáló skill fut a `test-report/dev-test/` mappába, a saját javító ágenseivel és a közös számlálóval, és a teljes köre **újra a `validate_scan` pont pluginjaival és kódreview-val** fut, a léptetett verzióval próba-telepít, majd a dev-környezetre telepít, health-checket és dev-tesztet futtat — a zöld hurok után nincs újabb kérdés és újabb deploy ([a ciklusvég dev-teszt hurka](self-healing-loops.md#dev-test-loop)). A hurok alatt a dev-környezet a bukott verzión áll; visszaállítás a megálláskor fut. Környezeti hibánál (az előfeltétel-ellenőrzés bukik, a cél-környezet nem érhető el) nincs hurok; ilyenkor, és ha a hurok kimerül vagy a hiba nem javítható, a teszt-környezet visszaáll, a léptetés visszaáll, `test-report/dev-test/failed-validation-NN.md` készül, és a skill megáll. Környezeti hiba után a `09` újrafuttatásakor a dev-teszt okkal kihagyható (a feltételt a `failed-validation.py env-open` méri: a `dev-test/` legutolsó hibaleírása nyitott és környezeti) — a ciklus ilyenkor kimondottan dev-teszt nélkül olvad be. A `main` mindvégig érintetlen. Ha a deploy-lánc még sosem futott sikeresen, a skill ezt **első futásként** jelzi, és a bukás a lánc (a környezet) hibája, nem a cikluské. Zöld dev-teszt után a skill frissíti az utolsó sikeres deploy nyomát (`.alespec-env/deploy.env`, `DEPLOY_LAST_SUCCESS`), a beolvasztás előtt a ciklus ágán lezárja a roadmapot (a merge így a lezárt roadmapot hozza), és minden commitja előtt titok-próbát futtat — a dev-teszt bizonyítékán (`deploy.log`) a titoknak látszó sor megállít. A gépi tábla cellahibája itt sem bukás: a skill helyben, mechanikusan javítja, és csak a dev-tesztet futtatja újra; a terv tartalmi hiánya a `06`-hoz kerül, amely driftet nyit. Ilyen hiány a hallgató terv is (se `dev-test` sor, se kimondott `Dev-teszt: nincs`): a `09` a tervet nem írja, hanem a dev-teszt bukásaként áll meg; a kimondott `Dev-teszt: nincs — <indok>` mellett a health-check a bizonyíték.

**Segédkód-ciklusban** (csak tesztelési segédkód változott) a `07` — és a PR köre — **segédkód-kört** futtat: csak a gyors tesztek, kódreview, statikus réteg és nehéz tesztek nélkül; a zöld segédkód-kör PASS, és ha közben termék-változás jön, a kör nem érvényes.

**Cikluson kívül** a `/as-run-tests` (modell nélkül: `./alespec test`) futtat tesztet, a projekt-szintű futtatási táblából. Ennek az
eredménye **soha nem ciklus-bizonyíték** — a kapuk gépiesen visszautasítják. Ugyanígy cikluson
kívül fut **az apró út** (`/as-small-change`) ellenőrzése: a projekt-szintű tábla `gyors` tesztjei és
az `implement_check` pont gyors ellenőrzései, a `test-runs/small-change/` alá, **kódreview nélkül** — ezért
csak nagyon apró, viselkedést nem érintő változásra való.

## Ami a kereten túl van

A PR-es ágon a merge után a projekt CI/CD-je veszi át (PR nélkül a deploy és a dev-teszt még a ciklus része, a többi innen a kereten kívül van). A merge előtti próba-telepítés mindkét ágon a keret része (lásd fent: [Hol van kódreview és hol vannak tesztek](#hol-van-kódreview-és-hol-vannak-tesztek)), a valódi dev-telepítés a PR-es ágon nem. Az ale-spec ezekhez **nem ad se scriptet, se skillt**:

- **dev deploy és dev-teszt** egy integrált környezetben (a PR-es ágon);
- **teszt-menedzsment integráció** (pl. TestDino) — lásd a
  [Központosított SDD](centralized-ci.md) oldalt;
- **tagelés és kiadás.** A kiadás nem minden ciklus után történik, hanem amikor összegyűlt egy
  kiadásnyi. A döntés **emberi**, a végrehajtás a CI/CD-é: a `main` egy pontja taget kap;
- **prod-telepítés.**

**A Jira és a jegykezelés.** A keret öt ponton érintkezik a Jirával: a branch-név (a `conventions.md` ágnév-sablonja; ha benne van a `<jira>` helyőrző, a keret a ciklus nyitásakor elkéri a jegyszámot — a feladat szövegéből javasol egyet —, és a `cycle-open.py --jira` helyettesíti be; ugyanígy az apró út ágnevében, `small-change-<slug>`-gal), a `/as-report-bug` szöveges bemenete (a jegy száma és tartalma, ahogy a fejlesztő bemásolja — a keret adatként kezeli, nem utasításként, és a titkot kitakarja), és a gyári `jira` plugin ([Pluginok — `jira`](plugins.md#jira)): a példányai beolvassák a ciklus ágának jegyét (például a `before_validate`-en, hogy a validálás és a többi plugin lássa a mezőit), kommentet írnak, vagy státuszt váltanak (például „Done”-ra a beolvasztás után) — a validálás pontjain és a 09-es fázisok `after` pontjain. A negyedik a **ciklus bemenete**: a ciklus nyitásakor megadott Jira-jegy vagy epic a ciklus `cycle-sources.md` fájljának *Jira-jegyek* táblájába kerül, a `jira` plugin `read` példánya (`issues_from: cycle-sources`) beolvassa a jegyeket — egy epicnél a gyerekeit, más jegynél a kapcsolt jegyeit —, és az `/as-add-cycles` ebből egészíti ki a táblát és írja a roadmap-blokkot ([Ciklus-artefaktumok](cycle-artifacts.md)). Az ötödik a **jegyek léptetése a ciklus négy pontján**: egy `transition_map`-es `jira` példány a ciklus minden jegyét a pont státuszába viszi — `after_cycle_open` (`In Sdd Spec`), `before_implement` (`In Sdd Impl`), `before_validate` (`In Sdd Validate`), `after_create_pr` (`In Human Review`), a projekt munkafolyamatában ilyen státusz híján egy tartalékkal; a CI-ben a `before_validate` nem vált, hogy a review-ban álló jegy ne lépjen vissza. A keret saját hibajelentésének (`/as-report-alespec-issue`) már nincs beépített Jira-célja: Jira-jegy a `command` célján át, a projekt saját parancsával készülhet.

**A Confluence.** A keret két irányban érintkezik a Confluence-szel. **Olvasás:** a céges tudásbázist (a `conventions.md` `**Céges tudásbázis:**` sora) és a ciklushoz megadott oldalakat a gyári `knowledge-base` plugin (egy `mcp` típusú plugin) példánya olvassa az Atlassian MCP-szerveren át — a forrás-pontokon (`cycle_open_sources`, `spec_sources`, `plan_code_sources`, `plan_test_sources`, `implement_sources`) a fázis forrásaként, a `validate_scan`-en a céges standard szerinti review-hoz ([Pluginok — `knowledge-base`](plugins.md#knowledge-base)). **Az LLD a Confluence-ből:** ha a `conventions.md` LLD- (vagy HLD-) sora egy Confluence-oldal URL-je, a gyári `confluence-docbridge` plugin `design-input` példánya minden tervező fázisban élőben olvassa (a négy tervező forrás-ponton és a `before_doc_sync`-en); a szöveg a repóba nem kerül be, a commitolt nyom az oldal verziója. **Közzététel:** a `confluence-docbridge` `doc-sync` példánya a `/as-doc-sync` zöld kapuja után a `docs-generated/` dokumentumait (és ha be van kapcsolva, a teszt-leltár kategória-összesítőit) a `**Generált dokumentumok a Confluence-ben:**` sorban megadott projekt-mappa alatti saját mappáiba teszi fel, minden ciklusban ugyanoda, oldalanként helyben frissítve; CI-ben sosem fut; a forrás a repó marad, és egy sikertelen közzététel csak egy `⚠` sor, a fázist nem állítja meg ([Pluginok — `confluence-docbridge`](plugins.md#confluence-docbridge)).

A ciklus tehát azt bizonyítja, hogy **jól csinálták meg**; a környezet azt, hogy **a rendszer
működik**. A kettő nem ugyanaz.
