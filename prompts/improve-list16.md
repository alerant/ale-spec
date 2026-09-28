# „Hol ér véget az SDD?" — a ciklus utáni élet az alespecet használó projektekben

> **Állapot: BESZÉLGETÉS ALATT.** Ez a dokumentum a `list16` kör **készülő** anyaga: a mért mai
> állapotot és a beszélgetésben **lezárt döntéseket** rögzíti, ahogy megszületnek. Amíg a
> végrehajtási szakasz (`6.`) nincs kitöltve és lepipálva, a repó egyetlen promptja és scriptje
> sem változott ettől a körtől.
>
> **A fájl neve** a repó konvencióját követi (`improve-listNN.md`), nem az `improvement-` alakot.

---

## 0. Hogyan használd ezt a dokumentumot

- A **0.1** a kör hatóköre — **olvasd el először**, mert ez a kör egy félreértés kijavítása után
  állt a helyére.
- A **2.** szakasz a mért mai állapot, `fájl:sor` hivatkozásokkal.
- A **3.** szakasz a lezárt döntések (`L16-D1`…), **négy témacsoportba** rendezve.
  **Ezeket ne döntsd el újra másképp** — ha mégis kell, írd oda, mi változott és miért.
- A **4.** szakasz az **elvetett alternatívák** indokkal. Audit-nyom — ne javasold újra anélkül,
  hogy elolvasnád.
- Az **5.** szakasz az új képességek specifikációja (`as-report-bug`, `as-synchronize-from-main`).
- A **7.** szakasz a nyitott kérdések. A kör akkor kezdődhet, amikor ez kiürül.
- A **8.** szakasz a `list15` koordinációs ütközése — **olvasd el, mielőtt a `15`-höz nyúlsz.**
- A **9.** szakasz függelék: a **keret saját** verziózása. **Nem ennek a körnek a tárgya.**

## 0.1 A kör hatóköre

Ez a kör **az alespecet HASZNÁLÓ projektek szoftverfejlesztési életciklusáról** szól: mi
történik a ciklus elkészülte után, hol húzódik a keret felelősségének határa, és hogyan kezelünk
egy soron kívül érkező hibát.

**Nem** szól az `alespec` saját kiadási folyamatáról (9. függelék, külön kör).

> **⚠ Egy félreértés nyoma, hogy ne ismétlődjön.** A beszélgetés úgy indult, hogy *„a
> keretrendszer hogy kezelje a verziózást… hogy ne legyen java függő vagy node függő"*. Ezt
> először a **keret saját** verziózásaként olvastam. A helyes olvasat: **a keret hogyan kezelje a
> fejlesztett TERMÉK verziózását úgy, hogy ne kösse meg a projekt ökoszisztémáját** — erre utalt
> a Java/Node kitétel, aminek a keretben (Python) nincs értelme. **Prompt-módosításnál:** ha egy
> kérdés „a keretrendszer"-ről szól, mindig tisztázd, hogy a **keretről magáról** vagy a
> **keretet használó projektről** van-e szó — a két válasz teljesen eltér.

---

## 1. A kiváltó megfigyelés

A kérdés úgy indult, hogy *„ki és mikor dönti el, hogy egy verzióból release készül?"* — egy
konkrét forgatókönyvvel: a fejlesztő feladja a PR-t a 13-as ciklusra, és megkezdi a 14-est.

**A keretnek erre ma nincs válasza**, és a válasz keresése három további hiányt hozott elő: a
`VP3` hibás ciklushoz kötését (`M2`), a kiadás teljes hiányát (`M1`) és azt, hogy egy soron kívül
érkező hibára **nincs belépő** (`M6`).

---

## 2. Mérés — a mai állapot (2026-09-25 / 2026-09-27)

### 2.1 `M1` — A ciklus élete a `09d` zöld körénél véget ér, és utána nincs semmi

A `09d` zöld köre lezárja a ciklust (`09d-dev-test.md:136`). **Ezután a keret nem mond semmit:**
nincs kiadás-fogalom, nincs termék-verzió, nincs prod-telepítés. A `conventions.md`
`## Review and merge` mezői mind a **ciklus** verifikációjáról szólnak.

### 2.2 `M2` — A `VP3` ciklushoz kötése kategóriahiba

A dev környezet **osztott erőforrás**, és a telepítés a `main` egy **állapotát** viszi ki, nem egy
ciklust. Ha a 13-as dev-tesztje közben a 14-es beolvad, a zöld eredmény azt bizonyítja, hogy *„a
main `def456` állapota működik"* — és semmit nem mond külön a 13-asról. Mivel a `main`-re bármi
bekerülhet, amíg a dev-teszt fut, **a dev-teszt elvileg sem köthető explicit ciklushoz.**

Ez a `7/n` pontos esete: *ha a bizonyíték szemcsézettsége durvább, mint a döntésé, amit
alátámaszt, a rést nem tölti ki semmi — csak reméljük.*

A kötés ma három ponton él: a `09d` a ciklus mappájába ír és lezárja a ciklust (`09d:136`); a
`dev-test` felvehető `Fázis`/`Riport-fázis` érték (`PH1`, `L13-D3`); a `cycle-status.py` a `VP3`
sort a ciklus fázis-listájába teszi (`cycle-status.py:487–489`).

### 2.3 `M3` — A bizonyíték nem rögzíti, MELYIK kódon futott

A `run-tests.py` a `results.json`-be ezt írja (`run-tests.py:930–934`):
`started_at · cycle · table_source · results · suggestions`. **Commit SHA nincs benne.**
A `L16-D2` után ez már nem a keret problémája, de a rés a ciklus-bizonyítéknál is nyitva áll
(`Q4`).

### 2.4 `M4` — A ripple mérete: ~70 fájl

Mérés: `grep -rlniE "dev-test|09d|VP3|dev deployment"` a `*.md`/`*.py`/`*.sh`/`*.json`/`*.ps1`
fájlokra.

| Súly | Fájl | Találat |
|---|---|---|
| 🔴 | `prompts/improve-list13.md` | 94 *(múlt — nem írjuk át, `L16-D13`)* |
| 🔴 | `prompts/improve-list15.md` | 42 *(**ütközés** — 8. szakasz)* |
| 🔴 | `prompts/skills-{hu,en}/09d-dev-test.md` | 30 + 30 *(törlendő)* |
| 🟠 | `prompts/lang/{hu,en}/00-init-project.md` | 15 + 16 |
| 🟠 | `prompts/meta-improve-prompts.md` | 12 |
| 🟡 | `prompts/scripts/report-gate-check.py` | 9 |
| 🟡 | `ale-spec-directory-structure.md` | 8 |
| 🟡 | `prompts/scripts/run-tests.py` · `cycle-status.py` | 7 + 7 |
| 🟡 | `prompts/skills-{hu,en}/09c-merge.md` | 6 + 6 |
| 🟡 | `docs/{hu,en}/full-flow.md` | 6 + 6 |
| 🟢 | `ci-run-skill.sh` (5) · `00-init-project` skill (4+4) · `lang/*/09-merge.md` (4+4) · `analyze-gate-check.py` (3) · `06`/`03b`/`fix-mode-implement`/`test-manager.py` (2 each) · `notify.py` (1) | |

Plusz a doksik és a két nyitólap, ahol a **„három bizonyítási pont"** kettőre fogy:
`README.md`, `README-HU.md`, `docs/{hu,en}/`: `full-flow.md`, `process-diagram.md`,
`quick-start.md`, `skills-and-agents.md`, `cycle-artifacts.md`, `conventions.md`,
`installation.md`.

**Külön tétel:** a `tasks.md` `## Post-merge javítások` szekciója (`L13-D8` gépezete) a
`VP2`-bukásra **megmarad** (ott a ciklus ága még él), a `dev-test`-es ága viszont **meghal** —
`06-implement.md:74` (c) pontja és `09d:135`.

### 2.5 `M5` — 🔴 A három script MARAD — csak az águk esik ki

| Script | Mi marad | Mi esik ki |
|---|---|---|
| `ci-run-skill.sh` | a teljes adapter, négy platform-ág, `--selftest`, az `as-create-pr`/`as-review`/`as-merge` esetek | egy `case` ág (`164–169`) + egy szó a használati sorból (`72`) |
| `notify.py` | **teljes egészében** — a `09b` review és a `09c` merge is értesít | egy szó a `--phase` súgójában (`114`) |
| `cycle-status.py` | a teljes státusz-riport, a `VP2` sorral | a `VP3` fázis-sor (`487–489`), a `ph_dev_test` UI-kulcs (`574`), a `dev-test` a két ciklusban (`612`, `616`) |
| `test-manager.py` | a teljes adapter-készlet | egy érték a `PHASES` tuple-ből (`58`) + a súgó (`7`) — **de lásd `Q3`** |

### 2.6 `M6` — Egy soron kívül érkező hibára nincs belépő

Ma két út van, egyik sem hibára szabott: a teljes `00–09` ciklus, vagy az `as-quick-flow`. A keret
**ismeri a kivezetést** (`quality-check-spec.md:41–42`: a megszüntetett név a spec saját
szekcióiból is törlendő, és kell rá tiltást ellenőrző DoD-pont; a teszt-leltárban a `TL-NNN`
tétel `Kivezetve` jelölést kap a kivezető ciklussal), de **nem ismeri a „mindkét verzió él
egyszerre" állapotot**, és nincs helye a hibaanyagnak (Jira, log, repró) sem.

### 2.7 `M7` — A párhuzamosság kemény határa (`PW1`)

A `shared-hu/parallel-cycles.md` szerint **egyszerre egy ciklus lehet a `06`–`09` szakaszban**.
Indokok: a `06` a forrásfát írja (valódi merge-konfliktus), a `07` közös futtatási erőforrást
fogyaszt, a `08` garantáltan ütköző fájlokat ír (`docs-generated/`, `test-conventions.md`), a `09`
a `main`-t igényli.

A `PW2` ezért a `06` **előtt** kötelezővé teszi az `05-analyze` újrafuttatását a friss alapon
(`BR1`: rebase vagy merge). **De csak a `06` előtt** — ha a friss `main` a `06` alatt vagy után
érkezik, nincs visszatérési pont (`L16-D12` ezt tölti be).

### 2.8 `M8` — A ciklusnevet minden script tiszta egészként olvassa

| Hely | Minta |
|---|---|
| `cycle-status.py:70`, `:199` | `re.search(r'cycle-(\d+)', …)` |
| `tc8-gate-check.py:63`, `:433` | `cycle-(\d+)` · `\bcycle[- ]?\d+\b` |
| `cycle-status.py:210` | roadmap-illesztés: `cycle[-\s]*0*{num}\b` |

Ezért egy `cycle-32.1` vagy `cycle-32b` alak **némán `32`-nek olvasódna** — nem hibaüzenet, hanem
rossz cella (`7/m`). Ez zárta ki a tizedes ciklusszámot (`L16-D11`).

---

## 3. Lezárt döntések

### 3.a A hatókör határa

#### `L16-D1` — A kiadás az SDD-n KÍVÜL van; a release egy tag, amit a CI/CD tesz ki (2026-09-27)

A rendszer egy adott verzión áll: ami a `main`-en van, és a dev-teszten átment. Ha ettől
függetlenül azt mondjuk, hogy „release", akkor a git repó egy pontja **taget kap**, és a tag arra
a kódra mutat, ami átment a dev-teszten.

- a kiadás **nem minden ciklus után** történik, hanem amikor összegyűlt egy kiadásnyi ciklus;
- a kiadást a **CI/CD eszköz** végzi, központi helyen;
- a döntés, hogy „most kiadunk", **emberi** döntés — nem kapu.

**Az alespec ehhez semmilyen artefaktumot, scriptet vagy segédparancsot nem ad.**

#### `L16-D2` — A dev-teszt kikerül a keret hatóköréből (2026-09-27)

Az `as-dev-test` (`09d`) skill **megszűnik**. Nem alakul át segédparanccsá, nem költözik a
`test-runs/` fába — **törlődik**. Az `alespec` semmilyen segédletet nem nyújt a dev-teszthez.

**Az indok fogalmi:** a dev-teszt a `main` egy állapotát méri, ciklushoz elvileg sem köthető
(`M2`). Egy képesség, amit a keret nem tud helyesen a saját fogalmaihoz kötni, **nem tartozik a
keretbe**.

#### `L16-D3` — Az SDD hatóköre a PR mergeig tart; a ciklust a `VP2` + merge zárja (2026-09-27)

A ciklus élete a `main`-be kerüléssel véget ér. Minden, ami utána történik — dev deploy,
dev-teszt, tagelés, kiadás, prod-telepítés —, az SDD-n **kívül** van.

- A **`VP2` marad**: a post-merge kör a fő branchre juttatás **előtt** fut (`L13-D14`), tehát a
  „PR mergeig" hatókörön **belül** van.
- A `⏳ verifikációra vár` roadmap-állapot értelmét veszti.
- A **három bizonyítási pontból kettő** lesz: `VP1` (a `07`) és `VP2` (merge előtt).

**Ez felülír négy `list13` döntést** — szándékosan:

| Azonosító | Ma | Ezután |
|---|---|---|
| `L13-D8` | a ciklus az utolsó engedélyezett verifikációnál zárul | a ciklus a **`VP2`-nél** és a merge-dzsel zárul |
| `L13-D4` | a merge utáni körök bizonyítéka a ciklus mappájába megy | csak a `post-merge` marad |
| `L13-D3` / `PH1` | a `Fázis` oszlop **négy** értéke | **három** érték |
| `L13-D26` köre | `09` = öt skill | **négy** skill |

**A vállalt veszteség, kimondva:** ezután a ciklus `DoD`-ját semmi nem bizonyítja valódi,
integrált környezetben. A csere tudatos: *a ciklus azt bizonyítja, hogy jól csinálták meg; a
környezet azt, hogy a rendszer működik.*

### 3.b Verziózás

#### `L16-D4` — A VERZIÓT a keret kezeli, a KIADÁST nem (2026-09-27)

| | Ki kezeli | Hogyan |
|---|---|---|
| **A termék verziója** | **a keret** | minden ciklus **eggyel növeli** |
| **A kiadás (release)** | a CI/CD, emberi döntésre | tag a `main` egy pontjára (`L16-D1`) |

A verzió **a ciklussal mozog**, nem a kiadással. Egy kiadás több ciklust — tehát több
verzió-lépést — foglalhat magába, és a kiadás pillanatát a keret nem ismeri.

#### `L16-D5` — A termék verziója semver; a ciklus a `MINOR`-t lépteti (2026-09-27)

**`MAJOR.MINOR.PATCH`**, és minden ciklus a `MINOR`-t lépteti eggyel (`0.13.0` → `0.14.0`).

| Számjegy | Ki lépteti | Mikor |
|---|---|---|
| `MAJOR` | **ember**, üzleti döntés | a keret nem lépteti; váltáskor a `MINOR` **nullázódik** |
| `MINOR` | **a keret** | minden normál ciklus, mechanikusan |
| `PATCH` | **a keret** | **hibajavító ciklusnál** (`L16-D11`) |

**Miért semver és nem egyetlen monoton egész:** mert a hotfixnek kell hely. Emellett a külvilág
(Maven, npm, Docker-tagek, Helm) semver-alakot vár.

**Következmény:** a `MINOR` **nem azonos** a ciklusszámmal (a `MAJOR`-váltás és a hibajavító
ciklusok eltolják), tehát a verzió **nem származtatható** a roadmapból — tárolni kell.

#### `L16-D6` — A verzió helye: `VERSION` fájl + deklarált szinkron-parancs (2026-09-27)

**Az igazság forrása** a projekt gyökerében álló `VERSION` fájl — egy sor, semver:

```
0.14.0
```

A fájl **a keret tulajdona**. Minden platformon olvasható (`cat`, `Get-Content`, Python), tehát a
keret **soha nem érti meg a projekt építőrendszerét** — ez az ökoszisztéma-semlegesség egész
mechanizmusa.

**A natív verzió szinkronban tartása deklarált parancson át megy.** A `conventions.md` új,
**opcionális** mezőt kap:

```
Version sync command: mvn versions:set -DnewVersion=$(cat VERSION) -q
```

**A natív fájlt a projekt saját eszköze írja, nem a keret.** Üres mező (`—`) esetén a `VERSION`
az egyetlen hely.

**Miért nem ír a keret natív fájlba:** ahhoz XML-t, JSON-t, YAML-t és `.csproj`-ot kellene
szerkesztenie, projektenként más sémával — pontosan az a Java/Node-függőség, amit ez a kör
elkerül. **A minta nem új:** a `Dev deployment command` ugyanígy működött; a `GC1` elve is ez.

#### `L16-D7` — A verziót a merge ága lépteti, a `VP2` kör ELŐTT (2026-09-27)

A `09` (PR nélkül) és a `09c` (PR-rel) a `main` behozása után, a `VP2` **indítása előtt** írja a
`VERSION`-t és futtatja a `Version sync command`-ot.

| Szempont | Miért teljesül itt |
|---|---|
| Félbehagyott ciklus **ne fogyasszon** verziót | Idáig el sem jut. A `01`-ben léptetve lyukak keletkeznének, párhuzamos ciklusoknál ütközés. |
| Az **utolsó kapu** azt tesztelje, ami landol | A `VP2` a merge előtti kapu. Ha a verzió a merge *részeként* lépne, a `VP2` a régi verziójú artefaktumot mérte volna — és a szinkron-parancs a build **koordinátáit** is változtathatja. |

**`PE1`-konzisztencia:** a léptetés a merge-commit része. **Mellékhatás:** a ciklus alatt a
fejlesztői buildek a régi verziószámot viselik (`-SNAPSHOT` a projekt konvenciója, nem a kereté).

### 3.c Törő változás és hibajavítás

#### `L16-D8` — Roll-forward az alapstratégia; a törésre in-app verziózás a válasz (2026-09-27)

**Nincs karbantartó ág.** Egy éles hiba javítása a `main`-re megy, és a következő kiadással
távozik — a közben elkészült ciklusokkal együtt.

Ezt az teszi vállalhatóvá, hogy a **törő interfész-változásra in-app verziózás** a válasz
(expand–contract / parallel change): az app „szolgáltatásonként" **több verziót tart karban**. Ha
a 33-as inkompatibilisen változtat, a 30-as verziójú szolgáltatás **megmarad** mellette, és egy
későbbi ciklus vezeti ki.

**Miért jobb, mint a karbantartó ág:** egy ágon a régi kód **rohad**, és senki nem futtatja a
tesztjeit; in-app verziózással a régi viselkedés a termékben marad, és **ugyanaz a teszt-szvit
méri minden ciklusban**. A kompatibilitási ígéret mérhetővé válik.

**Két következmény, amit ki kell mondani:**
- **minden élő in-app verzióra kötelező teszt** — különben a kompatibilitási állítás mérés nélkül
  marad (`7/l`: *egy zöld teszt nem bizonyítja, hogy bármit ellenőriztünk*);
- **a ciklus verziója a ciklusé**: a `VERSION` a termék verziója, az in-app szolgáltatás-verziók
  ettől függetlenek.

**A szabály egy mondatban: mindig előre menekülünk — régi kódhoz nem nyúlunk.**

**És a kulcs: NINCSENEK párhuzamos verziók.** Egyetlen élő kódvonal van, a `main`. Nincs
karbantartott régi kiadás, nincs visszaágazás, nincs cherry-pick oda-vissza. Ez az, amit az
in-app verziózás **kivált**: a régi viselkedés nem egy régi *kódvonalon* él tovább, hanem a
**jelenlegi kódban**, verziózott szolgáltatásként. Ez teszi lehetővé, hogy az élesben futó kódot
a **mostani** kódbázisban javítsuk.

**Amit ez NEM old meg:**
1. **Destruktív séma-migráció** — egy adatbázisnak egy alakja van.
2. **A be nem jelentett funkció** — roll-forwarddal az is kimegy. Erre **feature flag** kell; a
   keret flaget nem tud bevezetni, csak megkövetelni, hogy a **döntés rögzüljön a specben**
   („ez a ciklus bugfixet is szállít, ezért a 32-es funkciója flag mögött megy ki") — és hogy a
   flag **kivezetése** is dátumot kapjon a roadmapban (`L16-D9`).

#### `L16-D9` — Minden ideiglenes szerkezet KIVEZETÉSE a roadmapba kerül, a létrehozása pillanatában (2026-09-27)

**Két dologra vonatkozik**, ugyanazzal a logikával:

| Mit hoz létre a ciklus | Mi kerül a roadmapba |
|---|---|
| **Kompatibilitási verzió** (in-app, a régi szolgáltatás megtartása) | a **kivezető ciklus** tétele |
| **Feature flag** (egy kész működést még nem engedünk élesre) | a **flag kivezetésének** tétele, **dátummal** |

Mindkettő **ideiglenes szerkezet**, és mindkettő hajlamos örökre bennmaradni.

**Az indok a `7/n`:** *ha egy szabály azt mondja, „ezt mindig gondold végig", mi bizonyítja, hogy
végig lett gondolva — van-e olyan artefaktum, amiből a mulasztás hiányként kiolvasható?* A
„valamelyik jövőbeli ciklusban majd kivezetjük" **szándék, nem artefaktum**. Enélkül a verziók
felhalmozódnak, és az app múzeummá válik.

**Kiegészítés:** a spec rögzítse a **kivezetési kritériumot** is (pl. „ha a v30 forgalom 30 napig
nulla"), különben a kivezető ciklust sosem lehet felelősen elindítani. Azt, hogy *ki használja
még*, telemetria mondja meg — az a kereten kívül van.

**A verziózás levezetése — kidolgozott példa**

Kiindulás: a `main`-en `0.32.0` áll (a 32-es ciklus vitte oda), élesben a `0.30.0` fut, a
fejlesztő a 33-ason dolgozik. Bejön egy hibajavítás:

| Lépés | Ciklus | Lépés | `VERSION` a `main`-en |
|---|---|---|---|
| kiindulás | — | — | `0.32.0` |
| a bugfix beelőz | `cycle-34_bugfix-for-32` | **PATCH** | `0.32.1` |
| a 33-as merge-el | `cycle-33-<név>` | **MINOR** | `0.33.0` |

**Három következmény, ami a szabály szövegéből nem olvasható ki:**

1. **A lépés mindig a `main` AKTUÁLIS verziójából indul**, nem az érintett kiadáséból. A hiba a
   `0.30.0`-n jelentkezett, de **nincs `0.30.1`** — a javítás a `main`-ről megy ki, ami már
   tartalmazza a 31-est és a 32-est, tehát `0.32.1`. **Itt fizeted meg a roll-forward árát:** nem
   szállítható javítás a `0.30`-ra anélkül, hogy a 31–32 is kimenne. Ezért kell mellé az in-app
   verziózás (`L16-D8`) — hogy a 31–32 ne törjön el semmit.
2. **A `MINOR` léptetés nullázza a `PATCH`-et** (`0.32.1` → `0.33.0`, semver-alapszabály). A
   javítás nem vész el: a `0.33.0` **tartalmazza** a `0.32.1`-et, csak külön már nem látszik. A
   nyoma a tagben és a git-történetben marad.
3. **A ciklusszám és a verzió láthatóan szétválik:** a bugfix ciklus a **34-es** sorszámot kapta,
   de a **`0.32.1`** verziót — egy *magasabb* sorszámú ciklus *alacsonyabb* verziót termelt, mint
   a 33-as. Ez az `L16-D11` kimondott következménye: *a ciklusszám azt mondja meg, hányadik
   munkadarab; a verzió azt, mit tartalmaz a kiadás.* A két számot nem szabad összeolvasni.

Több egymás utáni bugfix sorozatban megy: `0.32.1` → `0.32.2` → …, majd a 33-as `0.33.0`-ra visz.

#### `L16-D10` — `as-report-bug`: gyűjtés és irányítás, nem fázis (2026-09-27)

Új segédparancs az `as-brainstorm` mintájára: **nem fázis**, státuszt nem változtat, kódot nem ír.
A részletes szerződése az **5.1**-ben.

Két dolgot csinál:
1. **Gyűjt** — hibaanyag, Jira-jegy, repró-lépések, érintett kiadás, a reprodukáló teszt; a
   hiányzó adatokra rákérdez. Ez a 13. elv alkalmazása: a hibaanyag ma a beszélgetésben él, és a
   `/clear` megeszi.
2. **Irányít** — a futó ciklus fázisa alapján **ajánl**, de a felhasználó **bármikor bármelyiket
   választhatja**:

| A futó ciklus hol tart | Az AJÁNLÁS |
|---|---|
| Még a tervezési fázisban (`02`/`03`/`04`) | A bugfix legyen a **futó ciklus része** — a spec és a plan rendesen tervezi be |
| Már túl a tervezésen (`05`–`09`) | **Külön hibajavító ciklus**, ami logikailag megelőzi a futót |

#### `L16-D11` — A hibajavító ciklus neve és verzió-lépése (2026-09-27)

**A név:**

```
cycle-34_bugfix-for-32_login-500
```

Friss `BQ2` ciklusszám (**tiszta egész** — az `M8` szerint minden script így olvassa) + leíró tag
alulvonások között, ami megnevezi az érintett ciklust. Ez szó szerint a `QF22` mintája
(`cycle-NN_quick-flow_<name>`), tehát **nulla script-módosítással** megy.

Az ág: `feature/cycle-34_bugfix-for-32_login-500`; a mappa ugyanez a `specs/` alatt.

**A „logikailag megelőzi" információt nem a szám hordozza**, hanem a `bugfix-for-32` tag és az a
tény, hogy **előbb landol a `main`-en** — ez az egyetlen sorrend, ami számít.

**A verzió-lépés: `PATCH`, nem `MINOR`** (ez pontosítja az `L16-D5`-öt). A `cycle-34` hibajavító
ciklusból `0.32.1` lesz, nem `0.34.0`. A ciklusszám azt mondja meg, **hányadik munkadarab**; a
verzió azt, **mit tartalmaz a kiadás**.

#### `L16-D12` — `as-synchronize-cycle`: EGY belépő, két ág (2026-09-27)

A szinkronizálás **egyetlen parancs**, amely mindkét `as-report-bug` ágat kiszolgálja:

| Ág | Mit csinál |
|---|---|
| **Volt hibajavító ciklus** | Behozza a friss `main`-t (`BR1`), majd `05-analyze`. Jó eséllyel `PASS` — spec/plan/task módosítás nem kell. |
| **A bugfix a futó ciklusba került** | A `bugfix-XXX/` mappák artefaktumait **bedolgozza**, és a ciklust fázisról fázisra visszaviszi oda, ahol tartott. |

A neve azért nem `…-from-main`: a második ágban **nincs `main`-ről szinkronizálás**, ott lokális
artefaktumok bedolgozása történik. A szerződése az **5.2**-ben.

**Két korrekció a beszélgetés eredeti javaslatához — mindkettő a keret meglévő szabályából:**

**(1) Nem újraírás, hanem újravalidálás.** Az eredeti ötlet szerint implementáció után „újra kell
kezdeni a spec írást". Ez felülírna egy **jóváhagyott, commitolt** artefaktumot, elveszne a
jóváhagyás nyoma, és a `DoD` változna meg már megírt kód alatt. A `PW2` kész válasza ehelyett: az
`05` behozza a friss `main`-t (`BR1`), újravalidál, és **csak `FAIL` esetén** küld vissza a
`03`/`04`-re, konkrét megállapításokkal. A legtöbb bugfix után az `05` **PASS**-t ad, és semmit
nem kell újraírni.

**(2) Nem autonóm.** Az eredeti ötlet szerint a skill magától végigvinné a spec → plan → task →
implementáció láncot. Ez a `PE1`-be ütközik (*a fázis a commit kiírásával véget ér; a következő
fázisból semmit nem kezdesz el*), és minden érintett fázis **explicit felhasználói jóváhagyással**
zárul. A skill ezért **orchestrátor, ami megáll**: behozza a `main`-t, futtatja az `05`-öt,
**megmondja**, mely fázisokat kell újrajárni, és átadja a szót.

### 3.d A kör végrehajtásáról

#### `L16-D18` — Új docs-oldal: `alespec-sdlc.md`, a tartalomjegyzék ELSŐ tétele (2026-09-27)

Új témaoldal mindkét nyelvi fában, **azonos fájlnévvel** (`L14-D6`, és a `docs-tree-check.py`
`DG1` halmaz-paritása megköveteli):

```
docs/en/alespec-sdlc.md
docs/hu/alespec-sdlc.md
```

A tartalomjegyzékben (mindkét nyitólap + `docs/{en,hu}/README.md` index) **az első tétel**.

**Az oldal gerince a HATÁRVONAL.** A teljes szoftverfejlesztési életciklust írja le — beleértve
azt is, ami a kereten **kívül** van —, és minden lépésnél megmondja, **ki csinálja**: a
`alespec` vagy a projekt CI/CD-je. Ez a kör fő témája (`L16-D1`–`L16-D3`).

**Amit tartalmaznia kell:**

1. **A ciklusok egymás után következnek; egy ciklus egy verziót termel.** Pontosítva: minden
   ciklus **pontosan egy** verziót termel, de **nem minden ciklus léptet `MINOR`-t** — a
   hibajavító ciklus `PATCH`-et (`L16-D11`).
2. **Cikluson kívül nem lehet kódot módosítani**, az SDD-t megkerülni nem lehet — ezért **minden
   éles verzióhoz tartozik egy ciklus**.
3. **Párhuzamosság — pontosan.** A `PW1` nem tiltja a párhuzamosságot, csak az **implementációs
   sávot** sorosítja: `01`–`05` párhuzamosítható (külön worktree), `06`–`09` nem. Ha mégis
   keletkezik párhuzam (pl. bugfix), azt a később mergelődő ciklusban **még a fejlesztési időben,
   a ciklus ágán** kell szinkronizálni (`as-synchronize-cycle`, `L16-D12`).
4. **A bugfix használata** — a két eset (`bugfix-XXX/` a futó ciklusba, vagy önálló hibajavító
   ciklus), és hogy melyik ág **mit és hogyan** szinkronizál (`L16-D10`–`L16-D12`).
5. **Hol van kódreview és hol vannak tesztek** — `VP1` (a `07`: gyors tesztek → statikus réteg
   Sonar + reviewer → nehéz tesztek → DoD), `VP2` (merge előtt), és a PR-ág review-ja (`09b`).
6. **A kereten KÍVÜLI szakasz:** dev deploy, dev-teszt, **test manager integráció** (pl.
   TestDino), tagelés, kiadás, prod. Ezeket a projekt CI/CD-je végzi — az `alespec` nem ad hozzá
   se scriptet, se skillt (`L16-D1`, `L16-D2`, `L16-D17`).
7. **A verziózás levezetése, a `L16-D9` kidolgozott példájával** — a bugfix `PATCH`-et léptet, a
   `MINOR` nullázza, és a lépés mindig a `main` aktuális verziójából indul, nem az érintett
   kiadáséból.
8. **Mindig roll-forward: előre menekülünk, régi kódhoz nem nyúlunk** (`L16-D8`). **Nincsenek
   párhuzamos verziók** — egyetlen élő kódvonal van, a `main`.
9. **Minden fejlesztés in-app verziózásban / expand–contract módban készül**, és **minden
   ideiglenes szerkezet kivezetése a roadmapba kerül a létrehozása pillanatában** — a
   kompatibilitási verzióé és a **feature flagé** is, dátummal (`L16-D9`). Ez az, ami lehetővé
   teszi, hogy az élesben futó kódot a **mostani** kódbázisban javítsuk.
10. **A feature flag szerepe:** ha egy elkészült működést még nem akarunk élesre engedni, flag
    mögé kerül — mert roll-forwarddal különben az is kimenne (`L16-D8`).

**ÁLLAPOT (2026-09-27): az első változat MEGÍRVA**, a Felhasználó kérésére, a kör végrehajtása
előtt. Mindkét nyelven, plusz első tételként a négy tartalomjegyzékben (`docs/{en,hu}/README.md`,
`README.md`, `README-HU.md`). A `docs-tree-check.py` **zöld** (36 oldal, 18 fájlpár).

> **🔴 Az oldal tetején STÁTUSZ-SÁV áll**, ami kimondja, hogy a kör **utáni** állapotot írja le,
> és hogy addig a `09d` meg a test manager még létezik. **A sávot a kör lezárásakor törölni kell**
> — mindkét nyelven. Ez a kör utolsó csomagjának kötelező tétele.

#### `L16-D17` — A test manager integráció TELJESEN kikerül az SDD életciklusából (2026-09-27)

A `test-manager.py`, a `conventions.md` hat test-manager mezője és minden fázis-beli hívás
**megszűnik**. A keret teszteredményt külső szolgáltatóhoz **nem tölt fel**.

**Helyette két dolog:**
- a **GitHub-flow anyagához példafájl** adható az integrációra — de az az **alespec cikluson
  kívül** fut, a projekt CI-jének a dolga;
- a `docs/{en,hu}/centralized-ci.md` kap egy **külön, említés-szintű szakaszt** arról, hogy a
  teszt-menedzsment integráció (pl. TestDino) a CI-ben, a cikluson kívül a helye.

**A `fixtures/testdino-smoke/` mappa TÖRLENDŐ** (a `Q10` lezárva): a `TM1`–`TM10` mérési terepe
funkció nélkül marad. *(A próba-fiók kulcsa amúgy sem a repóban él, hanem a
`~/.config/alespec/testdino.env`-ben — azt ez nem érinti.)*

**Miért következetes:** ez ugyanaz a határhúzás, mint az `L16-D1`–`L16-D3`. Az SDD a PR mergeig
tart; ami azon túl van (kiadás, dev-teszt, külső riportálás), az a projekté. A `00` eredeti
indoklása maga is ebbe az irányba mutatott — *a `07` nem válhat token- és hálózatfüggővé, mert az
sértené az izolált SDD üzemmódot* (`lang/hu/00-init-project.md:231`); ez a döntés a szabályt
**minden** fázisra kiterjeszti.

**A `Q3` ezzel tárgytalan:** nem kell új alapértelmezett feltöltő fázist keresni, mert nem lesz
feltöltés.

**Ripple — mérés (2026-09-27), `grep -rlniE "test.manager|testdino|reportportal|qase|TEST_MANAGER"`:**

| Súly | Fájl | Találat |
|---|---|---|
| 🔴 | `prompts/improve-list13.md` | 116 *(múlt — nem írjuk át, `L16-D13`)* |
| 🔴 | `prompts/scripts/test-manager.py` | 68 *(**törlendő** — a teljes script)* |
| 🔴 | `prompts/improve-list15.md` | 22 *(ütközés — 8. szakasz)* |
| 🟠 | `prompts/lang/{hu,en}/00-init-project.md` | 17 + 17 *(a hat mező + a `TM3` kérdés)* |
| 🟠 | `fixtures/testdino-smoke/` | a teljes mappa — a `TM1`–`TM10` mérési terepe *(lásd `Q10`)* |
| 🟡 | `prompts/skills-{hu,en}/09-review-and-merge.md` | 6 + 6 |
| 🟡 | `prompts/scripts/cycle-status.py` | 6 *(`test_manager_run_url` join)* |
| 🟢 | `06-implement` (4+4) · `09c-merge` (3+3) · `00-init-project` skill (3+3) · `run-tests` · `07-validate` · `notify.py` (2) · `lang/*/09-merge.md` · `status-keys.json` | |
| 🟢 | Doksik | `docs/{hu,en}/`: `centralized-ci.md`, `conventions.md`, `skills-and-agents.md`; `README.md`, `README-HU.md`, `ale-spec-directory-structure.md` |

#### `L16-D16` — A `PW1` PONTOSÍTÁSA: a sávot az AKTÍV munka foglalja (2026-09-27)

A `PW1` alól **nem kell kivétel** a hibajavító ciklushoz — mert az `as-report-bug` **nem
párhuzamosít, hanem felfüggeszt**: mindent commitol a futó ciklus ágára, átvált a hibajavító
ciklusra, az lefut egyedül, majd visszavált. Egyszerre **továbbra is egy ciklus dolgozik**.

Egyetlen finomítás kell. A `PW1` betűje ma azt mondja, hogy *„egyszerre egy ciklus lehet a
`06`–`09` szakaszban"* — egy felfüggesztett ciklus formálisan benne **van** a sávban, miközben
semmit nem csinál. A `PW1` négy indoka viszont mind **aktív** munkáról szól (forrásfa-írás, közös
futtatási erőforrás, ütköző fájlok, `main`-igény); egy leparkolt ág egyiket sem teszi.

**A pontosított szabály:** a sávot az **aktív** munka foglalja, nem a megnyitott ciklus. A
felfüggesztés akkor szabályos, ha

- minden commitolva van a ciklus ágára (`PE1`), és
- visszatéréskor **kötelezően** lefut az `as-synchronize-cycle` (`L16-D12`).

Ez a `PW2` logikájának kiterjesztése: ott is azért kell az újra-analyze, mert a terv a **régi**
`main`-en készült.

**Hol kell átvezetni:** `prompts/shared-{hu,en}/parallel-cycles.md` (`PW1` szövege), és a `06`
belépő kapuja, amely a `PW2`-re hivatkozik.

#### `L16-D15` — A fájl-metszet kapu NEM épül meg (2026-09-27)

Az `as-synchronize-cycle` **nem** kap determinisztikus fájl-metszet ellenőrzést (a `main` diffje a
futó ciklus `<sec:planned_changes>` fájllistája ellen).

**Három ok:**
1. **Az `05` már elvégzi a teljes munkát** — horgonyok, fájllétezés, plan↔kód konzisztencia,
   szemantikai kör. A metszet nem tesz hozzá információt.
2. **Optimalizációként veszélyes.** Az egyetlen értelme az lenne, hogy diszjunkt halmaznál
   *kihagyjuk* az `05`-öt — de pont ott bújik meg a finom eset: a bugfix megváltoztat egy
   viselkedést, amit a futó ciklus spec-je feltételez, **anélkül hogy a fájljait érintené**. A
   metszet ilyenkor üres, az `05` viszont megfogná.
3. **A `7/h` zárómondata:** *kapu-fogat csak akkor fizess, ha egy valódi ciklus megmutatja, hogy
   a recept nem elég.* Itt még egy valódi ciklus sem futott le ezzel a mechanizmussal.

**Visszatérhető:** ha egy éles szinkronizálás megmutatja, hogy az `05` túl drága ehhez.

#### `L16-D13` — A `list13` és a `list15` MÚLTJÁT nem írjuk át (2026-09-27)

A meta-prompt elve szerint (*„ezek a múltat rögzítik, visszamenőleg nem írjuk át őket"*) nem
nyúlunk hozzájuk — **egyetlen kivétellel**: mindkét fájl fejlécébe kerül egy egysoros
felülírás-jelölő, ami erre a körre mutat, hogy egy friss session ne a tárgytalan szerződést
kezdje megvalósítani. A `list15` esete **sürgősebb** (8. szakasz).

#### `L16-D14` — Ez TÖRŐ változás a telepített projektekre (2026-09-27)

Megszűnt skill, megszűnt `conventions.md` mezők, megszűnt `Fázis`-érték. A frissítés
**újratelepítés**, plusz a `conventions.md` kézi igazítása — mint a `list13` után
(`docs/hu/installation.md:7`). A meglévő artefaktum-adat külön kérdés (`Q5`).

---

## 4. Elvetett alternatívák — audit-nyom

| Amit felvetettünk | Miért vetettük el |
|---|---|
| **`as-release` segédparancs** — a keret gyűjtse össze a kiadás tartalmát, generáljon kiadási jegyzetet | A kiadást a CI/CD végzi, SDD-től függetlenül (`L16-D1`). |
| **A keret a verziót ciklus-hatásdeklarációkból SZÁMOLJA** (törő/képesség/javítás) | Gépezetet épített volna a `spec.md`-be és a roadmapba, és minden ciklusban ítéletet kért volna. Helyette mechanikus: minden ciklus eggyel léptet (`L16-D4`). *(A léptetés maga nem elvetett — csak ez a változata.)* |
| **Kiadhatósági kapu-script** — „az előző tag óta minden ciklus `✅`?" | A CI/CD nem olvas SDD-artefaktumot. |
| **`devtest/cycle-NN` git tag** minden zöld dev-tesztre | Tárgytalan: a dev-teszt ciklushoz elvileg sem köthető (`M2`) — `cycle-NN` nevű tag hamis állítás lenne. |
| **`commit` mező a `results.json`-ben** a dev-teszt bizonyítékához | A dev-teszt kikerül a keretből. A megfigyelés megmarad (`M3`, `Q4`). |
| **A `09d` átalakítása cikluson kívüli segédparanccsá** az `as-run-tests` mintájára | Az `alespec` **semmilyen** segédletet ne nyújtson a dev-teszthez (`L16-D2`). |
| **Karbantartó ág a kiadott verzióhoz** (`hotfix/0.30.1` a tagről, majd forward-port) | Az SDD **szerkezetileg trunk-based**: a `git-preflight` friss `main`-t követel, a `BQ2` onnan számoz, a roadmap lineáris, a `09` a `main`-be olvaszt. Egy tagről indított ág egyik gépezetbe sem fér bele. Helyette roll-forward + in-app verziózás (`L16-D8`). |
| **Tizedes ciklusszám** (`cycle-32.1`) a logikai sorrend jelölésére | Minden script `cycle-(\d+)`-t olvas (`M8`) — némán `32`-nek értené. Öt regex-hely + `BQ2` + roadmap-illesztés átírása lenne az ára; a `QF22`-minta ugyanezt ingyen elmondja (`L16-D11`). |
| **`as-sync-cycle-from-master` mint ÚJ képesség** | A funkció nagy része **már létezik**: `05-analyze` + `PW2`/`BR1`. Az új rész csak a `06` utáni eset (`L16-D12`). |
| **Az `05` mellőzése, teljes spec→plan→task újrafuttatás** szinkronizáláskor | Jóváhagyott, commitolt artefaktumot írna felül, és a `DoD`-t változtatná megírt kód alatt (`L16-D12`/1). |
| **Autonóm, végigfutó szinkron-skill** | `PE1`-be ütközik; minden érintett fázis explicit jóváhagyással zárul (`L16-D12`/2). |
| **`PW1` alóli kivétel: párhuzamos quick-flow bugfix** a futó ciklus mellett | A `PW1` négy indokából kettő a quick-flow-ra nem áll (nincs `08`, nincs nehéz `07`), tehát **elvileg lenne hely** — és mérhető is lenne a futó ciklus `<sec:planned_changes>` fájllistája ellen. De új gépezet, és most nincs rá bizonyított igény. **Nem véglegesen elvetve** — `Q2`. |

---

## 5. Az új képességek — specifikáció

### 5.1 `as-report-bug`

**Nem fázis** (az `as-brainstorm` mintájára): státuszt nem változtat, kódot nem ír, a saját
mappáján kívül semmit. Bármikor futtatható.

**Bemenet:** szabad szöveg, Jira-jegy, logrészlet, képernyőkép — plusz opcionálisan az érintett
kiadás (`found-in: 0.30.0`).

> **Megnevezés.** A `from 30` alak félrevezető lenne: roll-forward mellett (`L16-D8`) a javítás
> **nem a 30-asból megy ki**, hanem a `main`-be kerül. A `30` **eredet**, nem branch-alap — ezért
> a mező neve `found-in` / „észlelve".

**Amit gyűjt:** várt vs. tapasztalt viselkedés, reprodukálhatóság, repró-lépések, érintett
kiadás, a hibaanyag fájljai, és a **reprodukáló teszt** (ebből lesz a javítás `[RED]`-je — a
`RED1` kapu már ma megköveteli, hogy minden `[RED]`-hez legyen bukott futás).

**Amit kérdez:** a hiányzó adatokat, egyesével (3. elv), és az irányítást (`L16-D10` táblája).

**Kimenet — két ág:**

| Ág | Mi történik |
|---|---|
| **A bugfix a futó ciklus része** | `specs/cycle-NN-<name>/bugfix-XX/` almappa az artefaktumokkal (az `analyze/` almappa mintája, `AD1`). A `03a` **bemenetként olvassa** — több `bugfix-XX/` mappa is lehet. |
| **Külön hibajavító ciklus** | A skill kezeli a git-et: minden commitolva a futó ciklus ágára (`PE1`) → új ág és mappa a `main`-ről (`cycle-34_bugfix-for-32_<slug>`, `L16-D11`) → átváltás. A ciklusvég után (PR vagy lokális merge) **visszavált** a felfüggesztett ágra, és közli, hogy az `as-synchronize-cycle` következik. |

### 5.2 `as-synchronize-cycle`

**Egy belépő, két ág** (`L16-D12`).

#### Ág A — volt hibajavító ciklus

**Mikor fut:** miután a hibajavító ciklus landolt a `main`-en, és visszatérünk a felfüggesztett
ciklus ágára — **függetlenül attól, hol tart a ciklus**.

1. Behozza a friss `main`-t a ciklus ágába. **Nem hardkódolt rebase:** a `BR1` szerint *rebase,
   ha a branch nincs pusholva; **merge**, ha PR van nyitva rá* — egy pusholt ág átírása mások
   munkáját rontaná el.
2. Lefuttatja az `05-analyze`-t (horgonyok, fájllétezés, plan↔kód konzisztencia, szemantikai kör).
3. **Megáll, és megmondja**, mely fázisokat kell újrajárni: `PASS` → a ciklus ott folytatódik,
   ahol tartott; `FAIL` → a megállapítások a `03`/`04` (szükség esetén `02`) dolga.

> **🔴 A referenciapont a `main`, nem a bugfix-ág.** A hibajavító ciklus ága a merge után
> **törlődik** (`L13-D7`), és közben több ilyen is landolhatott. A szinkronizáció ezért nem
> bugfix-ágakat keres, hanem azt nézi, mi változott a `main`-en a ciklus elágazása óta:
> `git diff $(git merge-base HEAD main) main --name-only`. Ugyanaz a hibaosztály, mint a
> „váltsunk át a 30-as ciklus ágára" ötletnél — az az ág sincs már meg.

#### Ág B — a bugfix a futó ciklusba került

**Mikor fut:** ha a `bugfix-XXX/` mappa artefaktumai még nincsenek bedolgozva (a mappa
státusz-artefaktuma mondja meg).

1. Beolvassa a **még be nem dolgozott** `bugfix-XXX/` mappákat.
2. Megállapítja, **meddig jutott** a ciklus, és melyik fázistól kell újrajárni.
3. Fázisról fázisra **átadja a szót** — a felhasználó a szokásos fázis-skilleket futtatja, a
   szokásos jóváhagyásokkal és fázis-záró commitokkal.
4. A bedolgozás után a mappa státusza `<bedolgozva>`-ra vált.

> **⚠ A legtöbb esetben az Ág B-re nincs is szükség.** Az `L16-D10` csak akkor ajánlja a „futó
> ciklus része" utat, ha a ciklus **még a tervezési fázisban** van — ott a `bugfix-XXX/` mappa
> egyszerűen **bemenet** a `03a`-nak, és a fázisok a normál menetben olvassák. Az újrajárás
> tehát a **felülbírálás** esete: amikor a felhasználó a tervezés után is a futó ciklusba kérte a
> bugfixet.

#### A `bugfix-XXX/` státusz-artefaktuma

A mappa **státusz-mezőt** hordoz (`Rögzítve` → `Bedolgozva (cycle-NN, <fázis>)`). Enélkül a
`/clear` után nem eldönthető, hogy a hibaanyag már be lett-e építve — ez a 13. elv (b)/(c)
horgonya: *munkalista-artefaktum, amelyen a jóváhagyott, még el nem végzett munka áll.*

#### Amit NEM csinál

- Nem ír felül jóváhagyott artefaktumot (`L16-D12`/1).
- **Nem futtatja le maga a fázisokat.** A fázisok külön skillek, saját belépő kapuval és
  `/clear`-határral; egy sessionben végigvezetve a kontextus-költségvetés borul, és a `PE1`
  sérül. A skill **irányít és könyvel**, a fázist a felhasználó futtatja.

> **Fájl-metszet kapu: NEM építjük meg** (`L16-D15`). Az `05` a teljes munkát elvégzi; a metszet
> csak a **kód**-ütközést mérné, a **spec**-ütközést nem.

---

## 6. *(a végrehajtási csomagok és sorrend helye — még nincs kitöltve)*

---

## 7. Nyitott kérdések

| # | Kérdés | Állapot |
|---|---|---|
| ~~`Q1`~~ | ~~A fájl-metszet segédkapu~~ | **LEZÁRVA** → `L16-D15` (nem épül meg) |
| ~~`Q2`~~ | ~~A `PW1` alóli kivétel~~ | **LEZÁRVA** → `L16-D16` (nem kivétel, hanem pontosítás) |
| ~~`Q3`~~ | ~~A test-manager új alapértelmezett feltöltő fázisa~~ | **TÁRGYTALAN** → `L16-D17` (nincs feltöltés) |
| `Q4` | Kerüljön-e **`commit` mező** a ciklus-bizonyítékba (`results.json`), hogy utólag is látszódjon, melyik kódon futott (`M3`)? | **KÖVETKEZŐ** |
| ~~`Q10`~~ | ~~A `fixtures/testdino-smoke/` sorsa~~ | **LEZÁRVA** → `L16-D17` (törlendő) |
| `Q5` | A telepített projektekben lévő **legacy adat**: a `conventions.md` `Riport-fázisok: dev-test` és a `plan.md` `Fázis` oszlop `dev-test` cellái — WARN-nal elfogadjuk (`L13-D18` mintájára), vagy kemény hiba? | nyitott |
| `Q6` | A `ci-run-skill.sh` az `as-dev-test` névre **beszédes hibával** álljon meg, vagy ismeretlen névként kezelje? | nyitott |
| `Q7` | Ha a `Version sync command` **bukik**, a fázis megáll, vagy WARN-nal továbbmegy? A `VERSION` ekkor már léptetve van (`L16-D6`). | nyitott |
| `Q8` | A **`MAJOR` léptetése** emberi döntés (`L16-D5`) — hol és hogyan mondja ki az ember? Kézi `VERSION`-szerkesztés, vagy a `09` kérdezi meg? | nyitott |

---

## 8. 🔴 Koordináció — a `list15` ütközése

**Olvasd el, mielőtt a `list15`-höz nyúlsz.**

A `prompts/improve-list15.md` a **központosított SDD CI-láncának** terve, és **42 találata** van a
`dev-test`/`09d`/`VP3` alakokra. A terv a `09a`–`09d` családra épül:

- a `G8` hézag címe kifejezetten *„A `09d` visszaintegrálása rekurzív"*;
- a `ci-run-review-merge.sh` specifikációja (`CE0`–`CE15`) számol a `09d` körrel;
- a `L15-D4` a merge utáni tesztek PR-checkként futásáról szól.

**A `list15` terve KÉSZ, de a kör MÉG NEM INDULT EL.** Az `L16-D2`/`L16-D3` után a specifikáció
egy része **tárgytalanná válik, mielőtt megíródna**.

**Ajánlás:** a `list15` `09d`-re vonatkozó ágait **ne dolgozd ki**, amíg ez a kör le nem zárul. A
többi rész (`G1`–`G7`, `G9`–`G12`, a pipeline-minták, a ciklus-feloldás a PR diffjéből)
**érintetlen**.

*(A beszélgetés idején a `list15` egy párhuzamos sessionben, spec-írás alatt állt.)*

---

## 9. Függelék — amit a KERET saját verziózásáról mondtunk

> **Ez NEM ennek a körnek a tárgya.** A beszélgetés első fele félreértésen alapult (`0.1`), és a
> `alespec` **saját** kiadási folyamatára adott válaszokat. Az anyag értékes, ezért megőrizzük
> — de külön körbe való, és **nem lezárt döntés**.

**A mért hézag.** A keret kimondja magáról, hogy *„nincs verzió-fogalma"*
(`docs/hu/installation.md:7`), miközben a nyitólap azt tanácsolja, hogy *„tagelt verzióról
telepíts"* (`README-HU.md:24`). A kettő ellentmond, és a második kivitelezhetetlen: egyetlen tag
van (`v0.1.0`, 2026-09-18), az pedig a `main` csúcsán áll. Nincs `VERSION` fájl, nincs
`CHANGELOG.md`.

**A felvetett irányok** (egyik sem lezárt):
- a keret verziója egy `VERSION` fájl a repó gyökerében, semver szerint; a git tag a kiadás
  **jele**, a fájl az **igazság** (mert ZIP-ből, git nélkül is telepíthető);
- mellé `CHANGELOG.md`, verziónkénti szakaszokkal és törő változásonként `Migráció` blokkal;
- a semver jelentése prompt-keretnél: **MAJOR** = egy telepített projekt eltörik, **MINOR** =
  visszafelé kompatibilis képesség, **PATCH** = szerződés-változás nélküli javítás;
- a telepített projekt kapjon `alespec-manifest.json`-t a scriptek mellé (`version`, `commit`,
  `dirty`, `platform`, két nyelv, időbélyeg), a `lang-keys.json` mintájára
  (`install-helper.py:209–220`) — **commitolva**;
- a keret hibajavítási útja: trunk-based, tag a `main`-en, alkalmi `hotfix/vX.Y.Z` ág **csak
  akkor**, ha a `main` már tovább lépett.

---

## 10. Napló

| Dátum | Mi történt |
|---|---|
| 2026-09-25 | A beszélgetés indulása. *(A verziózási kérdést tévesen a keret saját verziózásaként olvastam — `0.1`.)* |
| 2026-09-27 | A kiadás és a dev-teszt kérdéséből szerkezeti hiba került elő (`M2`). A ripple mérése (`M4`, ~70 fájl), a hatókör-határ és a verziózás döntései. |
| 2026-09-27 | **A kör átirányítása:** a hatókör az alespecet **használó projektek** SDLC-je (`0.1`). A keret saját verziózása a 9. függelékbe került. |
| 2026-09-27 | A test manager kivezetése (`L16-D17`) és az új `alespec-sdlc.md` oldal (`L16-D18`) — **az első változat megírva mindkét nyelven**, a négy tartalomjegyzék élére téve, `docs-tree-check.py` zöld. |
| 2026-09-28 | **`L16-D17` — a `centralized-ci.md` említés-szintű szakasza megírva** (`6.1` mindkét nyelven: a teszt-menedzsment — pl. TestDino — a pipeline-ban, a cikluson kívül; a feltöltés nem bizonyíték; a Node ≥ 22.12 és az `exit 0`-hamis-zöld tanulság; átmeneti-állapot sáv). Az `alespec-sdlc.md` 8. szakaszának linkje így már valós tartalomra mutat. A `ci-run-review-merge.sh` a `test-manager.py` **hiányát** már nem kezeli hibaként, tehát a script törlése nem töri meg a CI-belépőt. **Hátra van:** maga a kivezetés (a script, a hat mező, a fázis-beli hívások és a `fixtures/testdino-smoke/` törlése). |
| 2026-09-27 | A törő változás és a hibajavítás szakasza: roll-forward + in-app verziózás (`L16-D8`), kivezetés a roadmapba (`L16-D9`), `as-report-bug` (`L16-D10`), a hibajavító ciklus neve és `PATCH`-léptetése (`L16-D11`), `as-synchronize-from-main` (`L16-D12`). **A döntések egyszeri újraszámozása** logikai sorrendbe (`3.a`–`3.d`) — további átszámozás nem lesz. |
