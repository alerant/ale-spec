# Az Ale-spec SDLC — a fejlesztés teljes menete

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

Ez a fejezet a **teljes szoftverfejlesztési életciklust** írja le — attól kezdve, hogy egy
igényből ciklus lesz, addig, hogy a kód élesben fut. A többi oldal azt magyarázza, **hogyan**
működnek a fázisok; ez az oldal azt, **hol a keret határa**, és mi történik azon túl.

## 1. A legfontosabb határvonal

**Az ale-spec a PR mergeig tart.** Ami azon túl van, az a projekt CI/CD-jének a dolga.

| Szakasz | Ki csinálja |
|---|---|
| Ciklus nyitása → spec → terv → taskok → implementálás → validálás → doc-sync → **merge** | **az ale-spec** (`00`–`09`) |
| Dev deploy · dev-teszt · teszt-menedzsment feltöltés · tagelés · **kiadás** · prod | **a projekt CI/CD-je** |

Ez nem hiányosság, hanem döntés. A keret **ciklus-fogalmakkal** dolgozik: minden bizonyítéka egy
ciklushoz és egy körhöz kötődik. A dev-környezet viszont osztott erőforrás, és a telepítés a
`main` egy **állapotát** viszi ki — nem egy ciklust. Egy zöld dev-teszt azt bizonyítja, hogy „a
`main` adott állapota működik", és semmit nem mond külön egy ciklusról. Egy olyan képességet,
amit a keret nem tud helyesen a saját fogalmaihoz kötni, jobb kihagyni, mint hamis bizonyítékot
termelni vele.

## 2. Ciklusok és verziók

### 2.1 A ciklus a fejlesztés egysége

A ciklusok **egymás után** következnek, és **minden ciklus pontosan egy verziót termel**. A
verziót a keret lépteti; a `VERSION` fájl a projekt gyökerében az igazság forrása.

**Cikluson kívül nem lehet kódot módosítani.** Az SDD megkerülése nem opció — ezért **minden éles
verzióhoz tartozik egy ciklus**, és minden változás visszakövethető ahhoz a spec-hez, tervhez és
bizonyítékhoz, amiből lett.

### 2.2 Melyik számjegy mozog

A verzió semver: `MAJOR.MINOR.PATCH`.

| Számjegy | Ki lépteti | Mikor |
|---|---|---|
| `MAJOR` | **a keret javasolja, a felhasználó hagyja jóvá** | jel láttán (lásd lent); a `plan.md` `Verzió-lépés: major` mezője — váltáskor a `MINOR` és a `PATCH` nullázódik |
| `MINOR` | **a keret** | minden normál ciklus |
| `PATCH` | **a keret** | hibajavító ciklus |

**A `MAJOR` jelei** — ha bármelyik fennáll, a `02` vagy a `03a` **kötelezően rákérdez**, javaslattal és indokkal; jel nélkül nincs kérdés, és a keret semmit nem számol:

| Jel | Miért törés |
|---|---|
| szerződés-elem **kivezetése** (endpoint, mező, enum, hibakód) | a régi hívó eltörik |
| egy **kompatibilitási verzió kivezető ciklusa** | a contract-fázis maga a törés |
| **szerződés-változás a régi verzió megtartása nélkül** | nincs mellette kompatibilitási verzió |
| **destruktív séma-migráció** | adat-szintű törés |

Nem jel a törő interfész, ha mellette a régi verzió megmarad (in-app verziózás, `3.1`) — ott a `MINOR` elég.

A léptetés a **merge ágában**, a post-merge teszt-kör (`VP2`) **előtt** történik — így az utolsó
kapu pontosan azt méri, ami landol, és egy félbehagyott ciklus nem „fogyaszt" verziót.

A natív verzió (`pom.xml`, `package.json`, `Chart.yaml`) szinkronban tartása a `conventions.md`
`## Verziózás` szekciójának opcionális `Verzió-szinkron parancs` mezőjén át megy (a léptetést a `version-bump.py` végzi, egyetlen hívással): a natív fájlt **a projekt saját eszköze** írja,
nem a keret. Ettől marad a keret ökoszisztéma-semleges.

### 2.3 Kidolgozott példa

Kiindulás: a `main`-en `0.32.0` áll, élesben a `0.30.0` fut, a fejlesztő a 33-ason dolgozik.
Bejön egy hibajavítás:

| Lépés | Ciklus | Lépés | `VERSION` a `main`-en |
|---|---|---|---|
| kiindulás | — | — | `0.32.0` |
| a bugfix beelőz | `cycle-34_bugfix-for-32` | **PATCH** | `0.32.1` |
| a 33-as merge-el | `cycle-33-<név>` | **MINOR** | `0.33.0` |

**Három dolog, ami ebből nem olvasható ki magától:**

1. **A lépés mindig a `main` AKTUÁLIS verziójából indul**, nem az érintett kiadáséból. A hiba a
   `0.30.0`-n jelentkezett, de **nincs `0.30.1`** — a javítás a `main`-ről megy ki, ami már
   tartalmazza a 31-est és a 32-est. Itt fizetjük meg a roll-forward árát: nem szállítható
   javítás a `0.30`-ra anélkül, hogy a 31–32 is kimenne.
2. **A `MINOR` léptetés nullázza a `PATCH`-et** (`0.32.1` → `0.33.0`). A javítás nem vész el: a
   `0.33.0` tartalmazza a `0.32.1`-et, csak külön már nem látszik. A nyoma a tagben marad.
3. **A ciklusszám és a verzió szétválik.** A bugfix ciklus a **34-es** sorszámot kapta, de a
   **`0.32.1`** verziót. A ciklusszám azt mondja meg, **hányadik munkadarab**; a verzió azt,
   **mit tartalmaz a kiadás**. A kettőt nem szabad összeolvasni.

Több egymás utáni bugfix sorozatban megy: `0.32.1` → `0.32.2` → …, majd a következő normál ciklus
`0.33.0`-ra visz.

## 3. Mindig előre menekülünk

**Roll-forward: régi kódhoz nem nyúlunk.** Nincs karbantartó ág, nincs visszaágazás egy kiadási
tagről, nincs cherry-pick oda-vissza.

**Nincsenek párhuzamos verziók** — egyetlen élő kódvonal van, a `main`. Egy éles hiba javítása a
`main`-en készül, és a következő kiadással távozik, a közben elkészült ciklusokkal együtt.

Ezt két dolog teszi vállalhatóvá.

### 3.1 In-app verziózás (expand–contract)

**Minden fejlesztés expand–contract módban készül.** Ha egy ciklus inkompatibilisen változtat egy
interfészt, a régi verziójú szolgáltatás **megmarad mellette a jelenlegi kódban**, és egy későbbi
ciklus vezeti ki.

A régi viselkedés tehát nem egy régi *kódvonalon* él tovább, hanem a **mostani kódbázisban**,
verziózott szolgáltatásként. **Ez az, ami lehetővé teszi, hogy az élesben futó kódot a jelenlegi
kódban javítsuk.**

Miért jobb, mint egy karbantartó ág: egy ágon a régi kód **rohad**, és senki nem futtatja a
tesztjeit. In-app verziózással ugyanaz a teszt-szvit méri minden ciklusban — a kompatibilitási
ígéret **mérhető** lesz, nem remélt. Ezért **minden élő in-app verzióra kötelező teszt**.

### 3.2 Feature flag

Ha egy elkészült működést **még nem akarunk élesre engedni**, flag mögé kerül — mert
roll-forwarddal különben az is kimenne. A flag maga projekt-képesség; a keret annyit követel meg,
hogy a **döntés rögzüljön a specben**.

### 3.3 Ami ideiglenes, annak kivezetési dátuma van

**Minden ideiglenes szerkezet kivezetése a roadmapba kerül — a létrehozása pillanatában.**

| Mit hoz létre a ciklus | Mi kerül a roadmapba |
|---|---|
| Kompatibilitási verzió (in-app) | a kivezető ciklus tétele |
| Feature flag | a flag kivezetésének tétele, **dátummal** |

**Hogyan (L16-D29/L16-D30):** a spec kötelező `## Ideiglenes szerkezetek` szekciója soronként egy `TMP-NN`-t deklarál (típus · mit tart meg · kivezetési kritérium · határidő — flagnél kötelező dátum; ha nincs ilyen: `nincs ideiglenes szerkezet`), és a `02` ugyanabban a commitban felveszi a sort a roadmap `## Kivezetési tételek` táblájába. A `01` a be nem ütemezett sorokat ciklusként ajánlja. A kapu (`analyze-gate-check.py --temp-only`, és az `05` minden körében) kétirányban joinolja a kettőt; azt, hogy a spec bevezet valamit, de nem deklarálja, a `quality-check-spec` és az `analyzer` fogja meg. Minden élő verzióra kötelező teszt jár.

A „valamelyik jövőbeli ciklusban majd kivezetjük" **szándék, nem artefaktum**. Enélkül a verziók
és a flagek felhalmozódnak, és az alkalmazás múzeummá válik. A spec rögzítse a **kivezetési
kritériumot** is (pl. „ha a v30 forgalom 30 napig nulla"); azt, hogy *ki használja még*,
telemetria mondja meg — az a kereten kívül van.

**Amit az in-app verziózás NEM old meg:** a destruktív séma-migrációt. Egy adatbázisnak egy alakja
van; ha egy ciklus oszlopot töröl vagy jelentést vált, azt nem lehet két verzióban tartani.

## 4. Párhuzamosság — pontosan

**Az implementációs sáv egyszálú, a tervezés nem az.**

| Fázis | Párhuzamosan futhat? | Miért |
|---|---|---|
| `01`–`05` (ciklus, spec, terv, taskok, analyze) | **Igen**, külön `git worktree`-ben | Csak a ciklus saját mappáját írják |
| `06`–`09` (implementálás → merge) | **Nem** | A `06` a forrásfát írja, a `07` közös futtatási erőforrást fogyaszt, a `08` ütköző fájlokat ír, a `09` a `main`-t igényli |

A sávot az **aktív** munka foglalja, nem a megnyitott ciklus: egy **felfüggesztett** ciklus
(minden commitolva, az ág leparkolva, a mappájában `suspended.md` jelölő) nem foglalja — de amíg a jelölő áll, minden fázis-skill megáll, és a `/as-synchronize-cycle`-re irányít.

**Ha mégis keletkezik párhuzam** — jellemzően egy beelőző hibajavítás miatt —, azt a később
mergelődő ciklusban **még a fejlesztési időben, a ciklus ágán** kell szinkronizálni, nem a merge
pillanatában. Erre való a `/as-synchronize-cycle` (6. szakasz).

## 5. A hibajavítás

### 5.1 A belépő: `/as-report-bug`

Nem fázis: státuszt nem változtat, kódot nem ír, bármikor futtatható. Két dolgot csinál.

**Gyűjt.** Hibaanyag, jegyszám, repró-lépések, az érintett kiadás (`found-in: 0.30.0`), és a
**reprodukáló teszt** — ebből lesz a javítás `[RED]`-je. A hiányzó adatokra rákérdez. Ez azért
kell, mert a hibaanyag egyébként a beszélgetésben marad, és egy `/clear` megeszi.

> A `found-in` **eredet**, nem branch-alap: roll-forward mellett a javítás nem a `0.30.0`-ból megy
> ki, hanem a `main`-be kerül.

**Irányít.** A futó ciklus fázisa alapján ajánl — de bármikor bármelyik választható:

| A futó ciklus hol tart | Az ajánlás |
|---|---|
| Még a tervezési fázisban (`02`/`03`/`04`) | A bugfix legyen a **futó ciklus része** |
| Már túl a tervezésen (`05`–`09`) | **Külön hibajavító ciklus**, ami logikailag megelőzi a futót |

### 5.2 Első eset — a futó ciklus része

A hibaanyag a ciklus mappájában kap egy `bugfix-XX/` almappát (benne a `bug-report.md`), és a
**`02` meg a `03a` bemenetként olvassa** — a `02` a viselkedést (elfogadási feltétel + a
reprodukáló teszt), a `03a` a megvalósítást. Több ilyen mappa is lehet. A mappa **státusz-mezőt** hordoz (`Rögzítve` →
`Bedolgozva`), hogy egy `/clear` után is eldönthető legyen, beépült-e már.

Ez az egyszerű eset: a ciklus még tervez, tehát a javítás rendesen betervezhető — nincs
scope-sértés és nincs visszalépés.

### 5.3 Második eset — külön hibajavító ciklus

A `/as-report-bug` kezeli a git-et: mindent commitol a futó ciklus ágára, a mappájába
**felfüggesztés-jelölőt** (`suspended.md`) tesz, majd a `main`-ről új ágat és ciklusmappát nyit
(a hibajegy a `bugfix-01/` alá kerül, a ciklus a roadmapba), és átvált rá:

```
cycle-34_bugfix-for-32_login-500
```

A szám friss ciklusszám; a `bugfix-for-32` tag mondja meg, melyik ciklus kódja hibázott. A
„logikailag megelőzi" információt nem a szám hordozza, hanem az a tény, hogy **előbb landol a
`main`-en**.

Quick-flow-val a név `cycle-34_quick-flow_bugfix-for-32_login-500` — előbb a flow-tag, utána a
bugfix-tag. A hibajavító ciklus normál módon fut végig, a merge-kor `PATCH`-et léptet, és a
ciklusvég záró üzenete kimondja a visszatérést: vissza a felfüggesztett ágra, és ott az első lépés
a `/as-synchronize-cycle`. A jelölő addig minden fázis-skillt megállít — a szinkron nem
felejthető el.

## 6. Szinkronizálás — `/as-synchronize-cycle`

Egy belépő, két ág.

**A) Volt hibajavító ciklus.** Behozza a friss `main`-t a ciklus ágába — rebase, ha az ág nincs
pusholva; **merge**, ha PR van nyitva rá —, törli a felfüggesztés jelölőjét, és az `05-analyze`-ra
adja át a szót: horgonyok, fájllétezés, terv↔kód konzisztencia, szemantikai kör. `PASS` esetén a
ciklus ott folytatódik, ahol tartott; `FAIL` esetén a megállapítások a terv- vagy a task-fázis
dolga.

A referenciapont a **`main`**, nem a bugfix ága: a hibajavító ciklus ága a merge után törlődik, és
közben több is landolhatott.

**B) A bugfix a futó ciklusba került.** A még be nem dolgozott (`Rögzítve`) `bugfix-XX/`
hibajegyekből dolgozik, megállapítja, meddig jutott a ciklus, és megmondja, melyik fázistól kell
újrajárni (a `02`-től, ha a viselkedés változik; a `03a`-tól, ha csak a megvalósítás). A
bedolgozó fázis a hibajegy státuszát `Bedolgozva`-ra írja.

**Amit egyik ág sem csinál:** nem ír felül jóváhagyott artefaktumot, és **nem futtatja le maga a
fázisokat**. A fázisok külön skillek, saját belépő kapuval; a parancs **irányít és könyvel**, a
fázist a fejlesztő futtatja.

## 7. Hol van kódreview és hol vannak tesztek

A keret **két bizonyítási pontot** ismer.

**`VP1` — a `07-validate` köre.** A ciklus ágán, a merge előtt. Négy lépés, olcsótól a drágáig:

1. **gyors tesztek** (unit, integrációs, typecheck);
2. **statikus réteg** — Sonar **és kódreview** (a `reviewer` ágens a ciklus diffjén), csak ha a
   gyors tesztek zöldek;
3. **nehéz tesztek** és regresszió (E2E);
4. **DoD-, task- és riport-kapuk.**

A statikus réteg azért előzi meg a nehéz teszteket, mert a findingjaik javítása megváltoztatja a
kódot — fordított sorrendben minden finding ára egy eldobott E2E-futás lenne. Bármelyik lépés
bukása a kör bukása, és önjavító hurkot indít.

**`VP2` — a post-merge kör.** A friss `main` behozása után, de még a fő branchre juttatás
**előtt**: tesztek és Sonar a `main`-nel egyesített állapoton. Bukásnál a `main` érintetlen marad.
**Ez az utolsó kapu**, és a ciklus ezzel zárul.

**PR-es üzemmódban** a review kétszer fut: a `07` köre a ciklus ágán (`code-review.md`), és a
PR-en még egyszer, a CI-ben (`ci-code-review.md`). A kettő nem írja felül egymást.

**Cikluson kívül** a `/as-run-tests` futtat tesztet, a projekt-szintű futtatási táblából. Ennek az
eredménye **soha nem ciklus-bizonyíték** — a kapuk gépiesen visszautasítják.

## 8. Ami a kereten túl van

A merge után a projekt CI/CD-je veszi át. Az ale-spec ezekhez **nem ad se scriptet, se skillt**:

- **dev deploy és dev-teszt** egy integrált környezetben;
- **teszt-menedzsment integráció** (pl. TestDino) — lásd a
  [Központosított SDD](centralized-ci.md) oldalt;
- **tagelés és kiadás.** A kiadás nem minden ciklus után történik, hanem amikor összegyűlt egy
  kiadásnyi. A döntés **emberi**, a végrehajtás a CI/CD-é: a `main` egy pontja taget kap;
- **prod-telepítés.**

A ciklus tehát azt bizonyítja, hogy **jól csinálták meg**; a környezet azt, hogy **a rendszer
működik**. A kettő nem ugyanaz.
