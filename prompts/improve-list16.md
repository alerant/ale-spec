# „Hol ér véget az SDD?" — a ciklus utáni élet az alespecet használó projektekben

> **Állapot: VÉGREHAJTVA (2026-09-30).** Mind a tíz csomag (`P0`–`P9`) elkészült — a naplóját a
> `10.` szakasz, a tételes pipáit a `prompts/improve-list16-tasks.md` rögzíti. A végrehajtás közben
> két pontosítás született (a `L16-D19` `dirty` mezője csak követett fájlokra; a `P5`-ben a bukott
> `VP2` utáni léptetés-visszaállítás) — mindkettő a naplóban és a döntésnél. **Ami a `10.` naplóban
> nincs benne dátummal, az nem készült el.**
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
- Az **5.** szakasz az új képességek specifikációja (`as-report-bug`, `as-synchronize-cycle`).
- A **6.** szakasz a végrehajtási csomagok (`P0`–`P9`) és a sorrend; a tételes munkalista a
  `prompts/improve-list16-tasks.md`.
- A **7.** szakasz a nyitott kérdések — **kiürült** (2026-09-30).
- A **8.** szakasz a `list15` viszonya: **lezárt múlt**, a fájljához nem nyúlunk, a `list16`
  felülírhatja, amit épített.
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
| `MAJOR` | **ember**, üzleti döntés — *pontosítva: a keret jel láttán javasolja, a user jóváhagyja (`L16-D23`)* | a keret nem lépteti magától; váltáskor a `MINOR` **nullázódik** |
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
`VERSION`-t és futtatja a `Version sync command`-ot — a `version-bump.py`-jal (`L16-D25`); bukásnál
`L16-D22`, No-VCS-ben `L16-D27`, a kezdőérték `L16-D24`.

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

**Megvalósítás:** a spec `Ideiglenes szerkezetek` szekciója + a roadmap `## Kivezetési tételek` táblája, a `02` írja (`L16-D29`); a join mechanikus kapu (`L16-D30`).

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

Az ág: `feature/cycle-34_bugfix-for-32_login-500`; a mappa ugyanez a `specs/` alatt. *Quick-flow-val: `cycle-34_quick-flow_bugfix-for-32_login-500` (`L16-D28`).*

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

> **Módosítva 2026-09-30 (a Felhasználó):** *„a 15-ös kört már lezártuk, ami abban van az a múlt,
> a 16-os egy új kör, ami felülírhat minden változtatást, amit a 15-ös kör csinált. A 15-ös
> improvement fájlba már nem nyúlunk bele."* → A `list15` fájlja **jelölőt sem kap**; a
> `list13` fejléc-jelölője marad. A `list15` által épített állapotot a `list16` szabadon
> felülírhatja — a hivatkozás iránya: a `list16` mondja meg, mi érvényes.

#### `L16-D19` — A ciklus-bizonyíték rögzíti, MILYEN KÓDÁLLAPOTON futott (2026-09-30, a `Q4` lezárása)

A `run-tests.py` a `results.json` fejlécébe két új mezőt ír:

- **`commit`** — a projekt `git rev-parse HEAD` értéke a kör indításakor;
- **`dirty`** — `true`, ha a munkafában volt commitolatlan változás **egy követett fájlon**
  (`git status --porcelain --untracked-files=no` nem üres).
  > **Pontosítás (2026-09-30, a `P4` közben, a Felhasználó döntése):** az eredeti alak a teljes
  > `git status --porcelain` volt. Így a `CE5` második (`--append`) menete az első menet riport-
  > és Sonar-kimenetét (`test-report/post-merge/`, `.scannerwork/` — untracked) látva mindig
  > `dirty: true`-t kapott volna, és az `--append`-őr `exit 2`-vel megállította volna a CI-t; a
  > `07`-ben pedig a 2. kör elejétől minden kör `dirty` lett volna. **A vállalt veszteség:** egy
  > fixer által létrehozott ÚJ, még commitolatlan fájl nem teszi `dirty`-vé a munkafát.

**Miért kell a `dirty` is:** a `07` hurkában nincs köztes commit (VD8), a fixerek a kör-2…N előtt
commitolatlanul módosítanak — csak SHA-val minden kör ugyanazt a kódot állítaná.

- **No-VCS** projektben (vagy ha a `git` nem érhető el) mindkettő `null` — nem hiba.
- **`--append`:** eltérő `commit` (vagy `dirty`) a meglévő `results.json`-hoz képest → `exit 2`,
  a `cycle`/`table_source` őr mintájára — a `CE5` két menete ugyanazon a kódon kell fusson.
- **Kapu nem ítél belőle** (audit-nyom, nem ítélet — `7/h` zárómondata). Visszatérhető, ha egy
  valódi ciklus megmutatja, hogy kell.
- A cikluson kívüli `as-run-tests` (`"cycle": null`) ugyanígy rögzíti — a mező a futás ténye.

#### `L16-D20` — Nincs legacy-kezelés a `dev-test` értékre; az ismeretlen `Fázis` érték FAIL (2026-09-30, a `Q5` lezárása)

**A kiinduló tény (a Felhasználó, 2026-09-30):** *„nem használja ezt még senki, az egész ale-spec
még experimental fázisban van"* — nincs telepített projekt, amelynek a legacy adatát védeni kéne.
*(Az első válasz az `L13-D18` mintája volt — olvasáskor WARN, íráskor FAIL —; a `Q6`-nál
előkerült tény után a Felhasználó az egyszerűsítést választotta.)*

- A `dev-test` érték **kikerül** a scriptekből (`run-tests.py`, `analyze-gate-check.py`,
  `report-gate-check.py`) és a `status-keys.json`-ból — nincs WARN-ág, és a `test-report/dev-test/`
  nem engedélyezett gyökér-mappa többé.
- **🔴 Ami ettől független és kötelező:** a `run-tests.py` ma az **ismeretlen** `Fázis` értéket
  csendben a legacy `implement` + `validate` jelentésre ejti vissza (`run-tests.py:206`). Ez
  helyett **FAIL** (beszédes hibával, a cella értékével). Enélkül egy maradvány `dev-test` cella —
  vagy egy elgépelés — csendben a `07`-be tenne egy kategóriát (`7/m`). Az üres cella és a
  `mindkettő` `L13-D18`-as legacy-olvasása **nem** ennek a döntésnek a tárgya — marad.

#### `L16-D21` — `ci-run-skill.sh`: az `as-dev-test` ág egyszerűen törlődik (2026-09-30, a `Q6` lezárása)

Nincs beszédes hiba és nincs átirányítás — ugyanazon ok miatt, mint az `L16-D20` (experimental,
nincs régi pipeline). Törlődik a `case` ág és a szó a súgóból.

> **Megfigyelés, NEM ennek a körnek a tárgya:** a `ci-run-skill.sh` a
> skill-nevet csak az ágens futtatása **után**, a kapuknál ellenőrzi (`:340`) — egy ismeretlen
> névre az ágens előbb elindul. Az engedélyezett név-lista az ágens indítása **elé** való.

#### `L16-D22` — Bukó `Version sync command`: STOP, és a verzió-léptetés visszaáll (2026-09-30, a `Q7` lezárása)

Ha a merge-ágon (`09` / `09c` / a CI `CE4`→`CE5` közti lépése) a `Version sync command` nem
nullával lép ki:

1. **STOP** — a parancs kimenetével; a `VP2` és a merge **nem** fut, a `main` érintetlen.
2. **A léptetés visszaáll:** a `VERSION` és a szinkron-parancs által módosított fájlok a
   léptetés előtti állapotra (`git checkout -- VERSION <a módosított fájlok>`), hogy a munkafában
   ne maradjon `VERSION` ≠ natív verzió állapot.
3. **Az újrafuttatás biztonságos, mert a cél a `main`-ből számolódik:** a következő futás a
   `main` aktuális `VERSION`-jéből lép (`L16-D9` kidolgozott példa, 1. pont), **nem** a munkafáéból
   — így sosem léptet kétszer. **Ezt a promptban ki kell mondani.**

A központosított úton ugyanez a `CE-FAIL` ágon megy (bizonyíték → piros pipa → értesítés).

**Miért nem WARN:** az `L16-D7` indoka — *az utolsó kapu azt tesztelje, ami landol* — bukott
szinkron után sérülne: a `VP2` a régi natív verziójú buildet mérné.

#### `L16-D23` — A `MAJOR`-t a keret JAVASOLJA, a felhasználó hagyja jóvá; a jelzés a `plan.md`-ben él (2026-09-30, a `Q8` lezárása)

Ez **pontosítja az `L16-D5`-öt**: a `MAJOR` nem „kizárólag emberi" döntés. A keret a jelek
láttán **egyértelműen javasolja**, a felhasználó jóváhagyja (vagy maga mondja ki a `02`-ben vagy a
`03a`-ban).

**A mező:** a `plan.md` fejlécében opcionális `Verzió-lépés: major` (új `<field:…>` kulcs a
`status-keys.json`-ba); **hiánya = mechanikus lépés** (`MINOR`, hibajavító ciklusnál `PATCH`). A
`03a` írja. Ha a felhasználó már a `02`-ben kimondja, a `02` a `plan-input-from-prev.md`-n (`IP1`)
viszi át. A quick-flow `spec-plan.md`-je ugyanezt a mezőt kapja (`7/o`). A merge-lépés
(`09` / `09c` / CI `CE4`→`CE5`) ezt olvassa: `major` → `MAJOR` +1, `MINOR` és `PATCH` nullázódik.

**A jelek — ha bármelyik fennáll, a `02` / `03a` KÖTELEZŐEN rákérdez** (javaslat + indok):

| Jel | Hol olvasható | Miért törés |
|---|---|---|
| szerződés-elem **kivezetése** (endpoint, mező, enum, hibakód) | spec: a kivezetés tiltást ellenőrző DoD-pontja (`quality-check-spec.md:41–42`) | a régi hívó eltörik |
| egy **kompatibilitási verzió kivezető ciklusa** | roadmap kivezető tétel (`L16-D9`) | a contract-fázis maga a törés |
| **szerződés-változás régi verzió megtartása nélkül** | spec szerződés-DoD-pár; plan `<sec:schema_artifacts>` | nincs mellette kompatibilitási verzió (`L16-D8`) |
| **destruktív séma-migráció** | plan `<sec:planned_changes>` / `<sec:config_build_changes>` | adat-szintű törés |

**Nem jel:** törő interfész, ha mellette a régi verzió megmarad (in-app verziózás) — ott `MINOR` elég.

**Viszony a `4.` elvetett alternatívájához** (*„a verziót hatásdeklarációkból SZÁMOLJA"*): nem
sérül — a keret nem számol és nem dönt, hanem **jel láttán kérdez**; jel nélkül nincs kérdés.
A rögzített döntés a felhasználóé.

**Doksi:** a `docs/{hu,en}/alespec-sdlc.md` `2.2` szakasza (ma: *„`MAJOR` — ember, üzleti döntés"*)
erre igazítandó, a jelek táblájával.

#### `L16-D24` — A `VERSION` kezdőértéke: a `00` kérdezi, alapértéke `0.0.0` (2026-09-30)

A `00-init-project` a `VERSION` létrehozásakor **megkérdezi** a termék mostani verzióját.
- **Új projekt:** az alapérték `0.0.0` — „még semmi nincs leszállítva"; az első ciklus merge-e
  `0.1.0`-t ad.
- **Meglévő termék** (a keret egy élő projektre települ, pl. `pom.xml`: `2.3.1`): a felhasználó
  adja meg — különben az első merge `Version sync command`-ja **visszaléptetné** a natív verziót.
  A keret a natív fájlt nem olvassa (`L16-D6`), ezért ezt csak a felhasználó tudja.
- A válasz **semver-alakra ellenőrizve** (`MAJOR.MINOR.PATCH`, három nemnegatív egész).

#### `L16-D25` — A verzió-léptetést script végzi: `version-bump.py` (2026-09-30)

*Ami gépiesen eldönthető, azt script döntse el* — a léptetés teljesen mechanikus, és prózában
négy helyen (`09`, `09c`, `ci-run-review-merge.sh`, közvetve a quick-flow) íródna le.

`prompts/scripts/version-bump.py <ciklus-mappa> [--dry-run]`:

1. a **`main`** `VERSION`-jét olvassa (a merge-bázisét, nem a munkafáét — `L16-D22`);
2. lépés-típus: `plan.md` / `spec-plan.md` `Verzió-lépés: major` → `MAJOR` (`L16-D23`); a
   ciklusnév `bugfix-for` tagje → `PATCH` (`L16-D11`); egyébként `MINOR` — a nullázásokkal;
3. beírja a `VERSION`-t, lefuttatja a `conventions.md` `Version sync command`-ját (`—` → kihagyja);
4. bukott szinkronnál **visszaállít** (`L16-D22`).

**Kilépő kódok:** `0` kész · `1` a szinkron bukott (visszaállítva) · `2` használati hiba (nincs
`VERSION`, nem semver alak, nem feloldható a `main`). **`--dry-run`:** csak kiírja a várható
értéket és a lépés-típust, nem ír — ezt a `cycle-status.py` is használhatja.

A `09`, a `09c` és a CI `CE4`→`CE5` lépése **egyetlen hívás**; a `CE11` duplikáció így nem bővül.

#### `L16-D26` — A `cycle-status` mutatja a verziót: várható vagy előállított (2026-09-30)

Új fejléc-sor a `cycle-status.py` kimenetében és a generált `cycle-status.md`-ben (új UI-kulcs a
`status-keys.json`-ba):

- **futó ciklus:** *várható* verzió a `version-bump.py --dry-run`-ból, a lépés-típussal és a
  kiinduló értékkel — pl. `0.14.0 (MINOR, a main 0.13.0-jából)`; így a `03a` után már látszik,
  ha a ciklus `MAJOR`-t vagy `PATCH`-et léptet;
- **lezárt ciklus:** az *előállított* verzió — a ciklus záró commitjában álló `VERSION`
  (`git show <záró commit>:VERSION`), determinisztikus és utólag is visszakereshető;
- **No-VCS** projektben, vagy ha nincs `VERSION` fájl: a sor elmarad.

A futó ciklus ágán a `VERSION` még a régi értéken áll (`L16-D7`) — a fájl nyers kiírása
félrevezető lenne, ezért nem az.

#### `L16-D27` — No-VCS projektben is lép a verzió — a lezáró lépésben (2026-09-30)

No-VCS projektben (`BD11`) nincs merge-ág, a ciklus a `08` után zárul; enélkül a `VERSION` sosem
lépne, és az `L16-D18` állítása (*minden ciklus pontosan egy verziót termel*) ott nem lenne igaz.

- A `09` `n/a` ága (`09-review-and-merge.md:51`) és a quick-flow No-VCS zárása a roadmap-lezárás
  **előtt** futtatja a `version-bump.py`-t.
- **A kiinduló érték a helyi `VERSION`** (nincs `main`); a kettős léptetés elleni őr a ciklus
  mappájába írt **nyom** (a léptetés ténye és értéke) — ha a nyom megvan, a script nem lép újra.
- A `Version sync command` lefut; bukásnál ugyanaz a STOP + visszaállítás (`L16-D22`).
- Nincs `VP2` — a léptetés után ellenőrző kör nem fut (No-VCS-ben eddig sem volt).

#### `L16-D28` — Quick-flow hibajavító ciklus: mindkét tag, rögzített sorrendben (2026-09-30)

`cycle-34_quick-flow_bugfix-for-32_login-500` — **előbb a flow-tag (`QF22`), utána a
bugfix-tag (`L16-D11`)**, az ág `feature/` + ugyanez. Mindkét tény a névből olvasható.

**Mérve (2026-09-30):** a `quick-flow` taget egyetlen script sem olvassa — a flow fajtáját az
artefaktum dönti el (`cycle-status.py:318`, `analyze-gate-check.py:2728`); a ciklusszám
`cycle-(\d+)` (`M8`). Script-módosítás nem kell; a `version-bump.py` a `bugfix-for-\d+` taget a
név **bármely** részén keresi.

#### `L16-D29` — Az ideiglenes szerkezet a specben születik, a kivezetési tétele a roadmap táblájába kerül — a `02` írja (2026-09-30)

Az `L16-D9` „a létrehozás pillanatában a roadmapba" elvének megvalósítása:

1. **A spec új szekciója** — `Ideiglenes szerkezetek` (új `<sec:…>` kulcs): soronként egy
   `TMP-NN` azonosító · típus (`kompatibilitási verzió` / `feature flag`) · mit tart meg / mi
   van mögötte · **kivezetési kritérium** · **határidő** (flagnél **kötelező** dátum,
   kompatibilitási verziónál opcionális). Ha a ciklus nem hoz ilyet, a szekció kimondja: `nincs`.
2. **A roadmap új táblája** — `## Kivezetési tételek` (új `<sec:…>` kulcs), a ciklus-blokkok
   **mellett**: `TMP-NN` · létrehozta (`cycle-NN`) · mit · kritérium · határidő · kivezető ciklus.
   **Ciklusszámot nem foglal** (`BQ2`): a „kivezető ciklus" cellája üres, amíg a `01` be nem tervezi.
3. **A `02` írja** a sort a spec lezárásakor, **ugyanabban a fázis-záró commitban** (`PE1`) — a
   roadmap-tulajdon kivétele, a `GC1` (a `conventions.md` a ciklus része) mintájára: a fázis a
   saját döntésének nyomát írja, nem a roadmap tervét.
4. **A `01`** a nyitott (kivezető ciklus nélküli) sorokat ciklusként **ajánlja**; beütemezéskor
   a cellába írja a ciklust. A kivezető ciklus lezárása után a sor `✅`.

#### `L16-D30` — A `TMP-NN` ↔ roadmap join mechanikus kapu; a „bevezetett, de nem deklarált" eset szemantikai (2026-09-30)

**Az `analyze-gate-check.py` új checkje** (a `02` lezárásakor és az `05` minden körében):
- a spec `Ideiglenes szerkezetek` szekciója **létezik**; ha üres, kimondja: `nincs` (`7/i`);
- minden `TMP-NN`-nek van sora a roadmap `## Kivezetési tételek` táblájában (és fordítva: a
  tábla `cycle-NN`-re hivatkozó sora a ciklus specjében is szerepel);
- `feature flag` típusnál a határidő **dátum**; hézagmentes `TMP-NN` számozás a ciklusban.

**Ami gépileg nem dönthető el** — a spec bevezet ideiglenes szerkezetet (pl. a DoD szerint a
`/v1/orders` megmarad), de a szekcióban `nincs` áll —: a `quality-check-spec` pontja és az `05`
`analyzer` szemantikai köre (a konvenció-/alulspecifikáció kategóriában).

#### `L16-D31` — A felfüggesztés commitolt jelölő; a `context-check` megállít; a `cycle-status` kijelzi (2026-09-30)

Az `L16-D16` „visszatéréskor **kötelezően** lefut az `as-synchronize-cycle`" szabálya enélkül
szándék maradna (`7/n`, 13. elv):

- **Jelölő:** az `as-report-bug` a felfüggesztéskor a futó ciklus mappájába commitol egy
  jelölő-fájlt (mikor, melyik hibajavító ciklus miatt, melyik fázisnál állt); az
  `as-synchronize-cycle` a szinkron végén — commitolva — törli.
- **STOP:** a `shared-{hu,en}/context-check.md` (minden fázis-skill beemeli) új szabálya: ha a
  ciklus mappájában a jelölő áll → **STOP**, `/as-synchronize-cycle`. Egy hely, minden fázisra.
- **Kijelzés:** a `cycle-status.py` a jelölőből „felfüggesztve" állapotot, a `bugfix-XX/`
  almappákból a státuszukat (`Rögzítve` / `Bedolgozva (…)`) mutatja.
- **Korlát:** amíg a hibajavító ágon állsz, a felfüggesztett ciklus mappája a másik ágon van —
  a jelölő **visszatéréskor** hat, ott, ahol kell.

#### `L16-D32` — A dokumentáció NEM vezeti ki a dev-tesztet és a test managert: a kereten KÍVÜLI lépésként marad, az ábrákon is (2026-09-30)

A Felhasználó: *„a dokumentációból nem vezetjük ki, nagyon fontos, hogy ott meglegyen említve, és
az ábrákon is"* — a **dev deploy + dev-teszt** és a **test manager** feltöltés egyaránt.

- **Ábrák:** a doboz **marad**, de a merge **után**, a határvonalon túl, „projekt CI/CD — a
  kereten kívül" felirattal és külső stílussal (a `centralized-ci.md` `6.1` `:::ext` mintája). A
  „három bizonyítási pont" ábrája **két** alespec-pontot (`VP1`, `VP2`) mutat + egy kereten kívüli
  dobozt; a `VP3` név megszűnik.
- **Próza:** megemlítve, ki végzi (a projekt CI/CD-je), hivatkozással az `alespec-sdlc.md`
  `8.` szakaszára és a `centralized-ci.md` `6.1`-re.
- **Ami kikerül:** csak az, ami **alespec-képességet** állítana — a skill-táblák `/as-dev-test`
  sora, a `conventions.md` mező-leírásai (`Dev deployment command`, a hat test-manager mező), a
  `test-manager.py` script-sora.
- **A promptokból és scriptekből** (`P1`, `P2`) a kivezetés változatlan (`L16-D2`, `L16-D17`).

#### `L16-D14` — Ez TÖRŐ változás a telepített projektekre (2026-09-27)

Megszűnt skill, megszűnt `conventions.md` mezők, megszűnt `Fázis`-érték. A frissítés
**újratelepítés**, plusz a `conventions.md` kézi igazítása — mint a `list13` után
(`docs/hu/installation.md:7`). A meglévő artefaktum-adat: `L16-D20` (nincs legacy-kezelés — a keret experimental).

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
| **Külön hibajavító ciklus** | A skill kezeli a git-et: minden commitolva a futó ciklus ágára (`PE1`) + **felfüggesztés-jelölő** a futó ciklus mappájába (`L16-D31`) → új ág és mappa a `main`-ről (`cycle-34_bugfix-for-32_<slug>`, `L16-D11`; quick-flow-val `L16-D28`) → átváltás. A ciklusvég után (PR vagy lokális merge) **visszavált** a felfüggesztett ágra, és közli, hogy az `as-synchronize-cycle` következik. |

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
4. **Törli a felfüggesztés-jelölőt** (`L16-D31`), commitolva — ettől kezdve a `context-check` nem
   állítja meg a fázisokat.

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

## 6. Végrehajtási csomagok és sorrend (2026-09-30)

> A tételes munkalista a `prompts/improve-list16-tasks.md` (betűjelei: `A`–`J`); ez a szakasz a
> **csomagolást** és a **sorrendet** rögzíti. Minden csomag: mindkét nyelvi fa → kapuk
> (`lang-parity-check.py --strict`, `docs-tree-check.py`, `sync-gemini-agents.py --check`) →
> pipák a feladatlistában → napló-sor a `10.`-ben → **STOP**. Commit csak kérésre.

### 6.0 A sorrend elve

1. **Előbb a törlés, aztán az új.** A `P1`–`P3` kiveszi a test managert és a dev-tesztet; a
   `09`/`09c`/`00` szövegét így az új tartalom (`P5` verziózás) már a **kivezetett** állapotra
   írja — nem kell ugyanazt a bekezdést kétszer átírni.
2. **A kicsi, független tétel korán megy** (`P4`), mert ugyanazt a `run-tests.py`-t érinti, mint a
   `P2`, és friss kontextusban olcsó.
3. **A lánc szabályai (`P5`, `P6`) az új skillek (`P7`) előtt**, mert az `as-report-bug` és az
   `as-synchronize-cycle` a hibajavító ciklus `PATCH`-lépésére és a kivezetési tételre hivatkozik.
4. **A CI-példák (`P8`) a végén**, mert a `list16` utáni állapotot mutatják (test manager, dev-teszt
   nélkül, verzió-léptetéssel) — és a `list15` `C` csomagjával fednek át.

### 6.1 A csomagok

| # | csomag | tételek (a feladatlistából) | felülírt `list15`-állapot (`6.2`) |
|---|---|---|---|
| **P0** | **Koordináció és rendrakás** — a `list13` felülírás-jelölője (a `list15`-é nem, `L16-D13` mód.), a `list16` névegységesítése (`as-synchronize-cycle`), a napló sorrendje, a fejléc → **FUT**, a meta-prompt `list15`-állapota → **LEZÁRVA**, a commitolt `prompts/scripts/tmp/` törlése | `A.3`, `H` (első két + 🧹 tétel) | — |
| **P1** | **A test manager kivezetése** (`L16-D17`) — a `test-manager.py` törlése, a hat mező + `TM3` a `00`-ból, a fázis-beli hívások, a `cycle-status.py` join, `notify.py`/`run-tests.py` utalások, `status-keys.json`, meta-prompt; a doksikban **csak a mező- és script-leírás** megy ki, az említés marad (`L16-D32`, a többi doksi a `P3`-ban); a példafájl a GitHub-flow anyaghoz | `D.1` | `ci-run-review-merge.sh` (a hívások törlése), `lang/*/00-init-project.md` (a `list15` `D`/`S`/`R` is ide nyúl) |
| **P2** | **A dev-teszt kivezetése — promptok és scriptek** (`L16-D2`/`D3`, `L16-D20`, `L16-D21`) — a `09d` skill törlése, a `09` család négy skillre, a `VP3` és a `⏳ verifikációra vár` kivezetése, `PH1` három érték, a `06` (c) ága, a `07` zárt listája, `fix-mode-implement` + `implement-fixer` (+ gemini tükör), a scriptek `dev-test` ágai, **az ismeretlen `Fázis` érték FAIL** | `C.1`–`C.3` | `09c-merge.md` (`list15` `K`), `07-validate.md` + `run-tests.py` docstring (`list15` `J`), `ci-run-skill.sh`, `ci-run-review-merge.sh` fejléc-komment |
| **P3** | **A dev-teszt és a test manager a doksikban — kereten KÍVÜLI lépésként** (`L16-D32`): a dobozok maradnak, a merge után, „projekt CI/CD” jelöléssel; „három bizonyítási pont” → két alespec-pont + egy külső doboz; a skill-táblákból az `/as-dev-test` ki | `C.4` | `centralized-ci.md` (a `list15` `Z`-je frissíti) |
| **P4** | **A kódállapot a bizonyítékban** (`L16-D19`) — `commit` + `dirty` a `results.json`-ben, `--append` egyezés-őr, docstring, `cycle-artifacts.md` | `H` (`L16-D19` tételei) | `run-tests.py` (a `list15` `N`-je kész — nincs nyitott ütközés) |
| **P5** | **A termék verziózása** (`L16-D4`–`D7`, `L16-D11`, `L16-D22`, `L16-D23`) — `VERSION` a `00`-ban, `Version sync command` mező, léptetés a merge-ágon a `VP2` előtt (`09`, `09c`, `lang/*/09-merge.md`, CI `CE4`→`CE5`), `PATCH` a `bugfix-for` névre, a `MAJOR` jel-alapú javaslata a `02`/`03a`-ban + a `plan.md` mező, quick-flow `spec-plan.md` (≤ 445 sor), bukó szinkron → STOP + visszaállítás, doksik (az `alespec-sdlc.md` `2.2` is) | `E` | `09c-merge.md` (`K`), `09-review-and-merge.md` (`K2` **átnevezi**), `ci-run-review-merge.sh` (`CE11` duplikáció), `lang/*/00-init-project.md` |
| **P6** | **Törő változás és ideiglenes szerkezetek** (`L16-D8`/`D9`) — kompatibilitási verzió, feature flag és kivezetési kritérium a `02`-ben; kivezető tétel a roadmapba (`01`); kötelező teszt minden élő in-app verzióra (`03b`); a mulasztás mérhetősége (kapu vagy `05`-pont — **a csomagban eldöntendő**) | `F` | — |
| **P7** | **Az új képességek** (`L16-D10`–`D12`, `L16-D16`) — `as-report-bug`, `as-synchronize-cycle`, a `PW1` pontosítása, a `bugfix-XX/` bemenet a `02`/`03a`-ban, a `M8` regex-próba a bugfix-névre, telepítés, doksik | `G` | `docs/*/skills-and-agents.md`, `README*` (a `list15` `Z′`) |
| **P8** | **CI/CD futtatási példák** (a Felhasználó kérése) — a `list16` utáni állapotra, valódi `--dry-run`/`--selftest` futtatással | `I` | a `centralized-ci.md` és a `prompts/ci/pipelines/` mintái (a `list15` `C`-je nem készült el — a `P8` a mai állapotra épít) |
| **P9** | **Lezárás** — az `alespec-sdlc.md` újraolvasása a kész keretre, a státusz-sávok törlése (`alespec-sdlc.md`, `centralized-ci.md` `6.1`), `installation.md` frissítési megjegyzés (`L16-D14`, experimental — rövid), telepítés-próba öt platformra × két nyelv, záró grepek, állapot → **VÉGREHAJTVA** | `B` (hátralévő), `D.1` (utolsó két), `H` (kapuk, záró grep, lezárás) | `centralized-ci.md` |

### 6.2 A `list15` öröksége

A `list15` lezárt (`8.`); a `6.1` utolsó oszlopa csak azt jelzi, **melyik `list15`-ös állapotot
írja felül** a csomag — ütközés nincs, egyeztetni nem kell. Két `list15`-ös nyitott tétel a
`list16` munkájába esik, ezért **a `list16` végzi el, a saját nevén:**

| `list15` nyitott tétel | Hol megy a `list16`-ban |
|---|---|
| `K` — a ciklus a merge-nél zárul a `09c`-ben (`L15-D17`) | a `P2` része (`L16-D3`) |
| `J` — a `07` zárt listája (`dev-test/`) + a `run-tests.py` docstring | a `P2` része (a `dev-test/` rész); a többi (`post-merge/`, `ci-code-review.md`) a `P2`-ben **ellenőrizendő** |

A többi nyitott `list15`-tétel (pl. a `K2` átnevezés `as-local-merge`-re, a `C` pipeline-minták)
**nem** része a `list16`-nak. A `P8` (CI-példák) a mai mintákra épül, azok `🚧` állapotát
kimondva.

---

## 7. Nyitott kérdések

| # | Kérdés | Állapot |
|---|---|---|
| ~~`Q1`~~ | ~~A fájl-metszet segédkapu~~ | **LEZÁRVA** → `L16-D15` (nem épül meg) |
| ~~`Q2`~~ | ~~A `PW1` alóli kivétel~~ | **LEZÁRVA** → `L16-D16` (nem kivétel, hanem pontosítás) |
| ~~`Q3`~~ | ~~A test-manager új alapértelmezett feltöltő fázisa~~ | **TÁRGYTALAN** → `L16-D17` (nincs feltöltés) |
| ~~`Q4`~~ | ~~`commit` mező a ciklus-bizonyítékba~~ | **LEZÁRVA** → `L16-D19` (`commit` + `dirty`, kapu nélkül) |
| ~~`Q10`~~ | ~~A `fixtures/testdino-smoke/` sorsa~~ | **LEZÁRVA** → `L16-D17` (törlendő) |
| ~~`Q5`~~ | ~~Legacy `dev-test` adat a telepített projektekben~~ | **LEZÁRVA** → `L16-D20` (nincs legacy-kezelés — experimental; az ismeretlen `Fázis` érték FAIL) |
| ~~`Q6`~~ | ~~`ci-run-skill.sh` az `as-dev-test` névre~~ | **LEZÁRVA** → `L16-D21` (az ág egyszerűen törlődik) |
| ~~`Q7`~~ | ~~Bukó `Version sync command`~~ | **LEZÁRVA** → `L16-D22` (STOP, a léptetés visszaáll; a cél mindig `main` + 1) |
| ~~`Q8`~~ | ~~A `MAJOR` léptetése~~ | **LEZÁRVA** → `L16-D23` (a keret jel láttán javasol, a user jóváhagy; mező a `plan.md`-ben) |

---

## 8. A `list15` viszonya — LEZÁRT MÚLT (2026-09-30)

A `list15` kör **lezárult** (a Felhasználó, 2026-09-30). Ami a fájljában áll, az a **múlt**: a
fájlhoz nem nyúlunk (jelölőt sem kap, `L16-D13` módosítása), a nyitva maradt csomagjai (`C`, `C′`,
`D`, `G`, `H`, `J`, `K`, `K2`, `P`, `R`, `S`, `Z′`, `M`) **nem futnak le** abban a körben.

**A `list16` felülírhat mindent, amit a `list15` épített** — a scripteket (`ci-run-skill.sh`,
`ci-run-review-merge.sh`, `ci-status.sh`, `run-tests.py --append`), a promptokat és a doksikat.
Ha egy `list15`-ös nyitott tétel a `list16` munkája közben **szükségessé válik** (pl. a
`09c` merge-nél záródó ciklusa, `L15-D17` ≈ `L16-D3`), az **a `list16` tételeként** kerül be a
feladatlistába, a `list16` azonosítójával — nem a `list15` folytatásaként.

*(Az eredeti, 2026-09-27-es szöveg a `list15` futó körével való ütközésről szólt; a kör lezárása
tárgytalanná tette. A `09d`-re vonatkozó `list15`-ágak így sosem íródtak meg — ez volt az ajánlás.)*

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
| 2026-09-27 | A törő változás és a hibajavítás szakasza: roll-forward + in-app verziózás (`L16-D8`), kivezetés a roadmapba (`L16-D9`), `as-report-bug` (`L16-D10`), a hibajavító ciklus neve és `PATCH`-léptetése (`L16-D11`), `as-synchronize-cycle` (`L16-D12`; a beszélgetésben még `as-synchronize-from-main` néven). **A döntések egyszeri újraszámozása** logikai sorrendbe (`3.a`–`3.d`) — további átszámozás nem lesz. |
| 2026-09-28 | **`L16-D17` — a `centralized-ci.md` említés-szintű szakasza megírva** (`6.1` mindkét nyelven: a teszt-menedzsment — pl. TestDino — a pipeline-ban, a cikluson kívül; a feltöltés nem bizonyíték; a Node ≥ 22.12 és az `exit 0`-hamis-zöld tanulság; átmeneti-állapot sáv). Az `alespec-sdlc.md` 8. szakaszának linkje így már valós tartalomra mutat. A `ci-run-review-merge.sh` a `test-manager.py` **hiányát** már nem kezeli hibaként, tehát a script törlése nem töri meg a CI-belépőt. **Hátra van:** maga a kivezetés (a script, a hat mező, a fázis-beli hívások és a `fixtures/testdino-smoke/` törlése). |
| 2026-09-30 | **A nyitott kérdések kiürültek:** `Q4` → `L16-D19` (`commit` + `dirty` a `results.json`-ben), `Q5` → `L16-D20` (nincs legacy-kezelés — a keret experimental; az ismeretlen `Fázis` érték FAIL), `Q6` → `L16-D21` (az `as-dev-test` CI-ág egyszerű törlése), `Q7` → `L16-D22` (bukó szinkron: STOP + visszaállítás), `Q8` → `L16-D23` (a `MAJOR`-t a keret jel láttán javasolja, a user jóváhagyja; mező a `plan.md`-ben). **A `6.` szakasz kitöltve:** `P0`–`P9` csomagok, sorrend és a `list15`-koordináció (`6.2`). Prompt és script még nem változott. |
| 2026-09-30 | **`P0` kész — koordináció és rendrakás.** A `list15` lezárt múlt (a Felhasználó): a fájljához nem nyúlunk, a `list16` felülírhatja, amit épített (`L16-D13` módosítva, `8.` és `6.2` átírva; a `list15` `K`/`J` tételei a `P2`-be). A `list13` fejléce egysoros felülírás-jelölőt kapott; a meta-prompt `list15`-bekezdése → **LEZÁRVA**, mellé a `list16` **FUT** bekezdése. A `list16` fejléce → **FUT**, a `0.` útmutató a `6.`–`8.`-ra frissítve, `as-synchronize-from-main` → `as-synchronize-cycle`, a napló dátumsorrendbe. A commitolt `prompts/scripts/tmp/` scratchpad törölve (`git rm -r`, 3 fájl). Kapuk: `lang-parity-check.py --strict` ✓ (80 fájlpár), `docs-tree-check.py` ✓ (36 oldal), `sync-gemini-agents.py --check` ✓. Nincs commit. |
| 2026-09-30 | **A végrehajtás közbeni kérdések lezárva** (a Felhasználó kérésére sorban, a csomagok előtt): `L16-D24` (`VERSION` kezdőérték: a `00` kérdezi, alap `0.0.0`), `L16-D25` (új `version-bump.py`), `L16-D26` (`cycle-status`: várható / előállított verzió), `L16-D27` (No-VCS-ben is lép, a lezáró lépésben), `L16-D28` (quick-flow bugfix: mindkét tag), `L16-D29` (`Ideiglenes szerkezetek` a specben + `## Kivezetési tételek` a roadmapban, a `02` írja), `L16-D30` (`TMP-NN` ↔ roadmap mechanikus kapu + analyzer), `L16-D31` (felfüggesztés-jelölő, `context-check` STOP, kijelzés). A feladatlista frissítve; eldöntendő tétel nem maradt. |
| 2026-09-30 | **`L16-D32`:** a dev-teszt és a test manager a **dokumentációban és az ábrákon marad**, kereten kívüli, projekt CI/CD lépésként (a merge után); csak az alespec-képességet állító sorok mennek ki. A `P1`/`P3` leírása és a feladatlista `C.4`/`D.1`/`H` záró grepjei ehhez igazítva. |
| 2026-09-30 | **Implementálhatósági átnézés.** Kereszthivatkozások a korábbi döntésekből az újakra (`L16-D5` → `D23`, `L16-D7` → `D22`/`D24`/`D25`/`D27`, `L16-D9` → `D29`/`D30`, `L16-D11` → `D28`, `5.1`/`5.2` → `D31`), hogy egy friss session ne az elavult szöveget valósítsa meg. Mérve: a roadmap-lezárás felismerése csak a címsorokat olvassa (`cycle-status.py:207`) — az új `## Kivezetési tételek` tábla nem zavarja; egy címsorba írt `cycle-NN` viszont igen → új tétel a feladatlista `G.3`-ban. |
| 2026-09-30 | **`P1` kész — a test manager kivezetése (`L16-D17`).** Törölve: `prompts/scripts/test-manager.py`; a `ci-run-review-merge.sh` `CE5` preflight/publish hívásai; a `conventions.md` hat test-manager mezője és a `TM3` kérdés (`lang/*/00`, helyette egy kereten-kívüli megjegyzés), a `00` skill `TM3` pontja és a selftest-lépése; a fázis-beli hívások a `06`, `07`, `09`, `09c`, `run-tests` skillekből — és a `09d`-ből is (a skill a `P2`-ben törlődik, de a kivezetett kulcsokra hivatkozva bukott a `--strict`); a `cycle-status.py` futás-URL joinja + a `cycle-status` skill leírása; a `notify.py` súgója; hét kulcs a `status-keys.json`-ból; a meta-prompt script-sora. A `run-tests.py`-ban mérve nem volt hivatkozás. **Doksi (`L16-D32`):** a `conventions.md` mezőleírása → egy kereten-kívüli mondat, a `centralized-ci.md` `3.1` token-sora ki, a README-k, a `skills-and-agents.md` és az `ale-spec-directory-structure.md` (`test-manager.py`, `fixtures/`) igazítva; az ábrák külső test-manager doboza marad. **Új példafájl:** `prompts/ci/pipelines/github-test-management.example.yml` (dev deploy + dev-teszt + TestDino riporter, a futás-URL-ellenőrzéssel; nem települ, a `centralized-ci.md` `6.1` linkeli); a `6.1` átmeneti sávja a mostani állapotra igazítva (a törlése `P9`). Kapuk: `lang-parity-check.py` default + `--strict` ✓ (80 fájlpár), `docs-tree-check.py` ✓ (36 oldal), `sync-gemini-agents.py --check` ✓. Nincs commit. |
| 2026-09-30 | **`P2` kész — a dev-teszt kivezetése a promptokból és a scriptekből (`L16-D2`/`D3`, `L16-D20`, `L16-D21`).** Törölve: `skills-{hu,en}/09d-dev-test.md` (`git rm`), az `as-dev-test` leírás, a `ci-run-skill.sh` `as-dev-test` ága és súgó-szava, a `status-keys.json` `phase_dev_test` / `ph_dev_test` / `waiting_for_verification` kulcsa. A `09` család **négy skill**; „két bizonyítási pont” (`VP1`, `VP2`); a ciklust a **`VP2` + merge zárja** a `09`-ben és a `09c`-ben (`list15` `K`), a `⏳ verifikációra vár` állapot megszűnt (`09a`, `lang/*/09-merge.md`, `lang/*/01`, `cycle-status.py`). `PH1` **három** érték (`03b`, `quality-check-plan*`, `lang/*/00`); a `00` `Dev deployment test`/`command` mezői, kérdése és szabályai ki, helyette egy kereten-kívüli mondat. `06` (c) ág, `07` (`VP2`), `08` recept-bekezdés, `fix-mode-implement`, `conventions-change`, `implement-fixer` (+ gemini tükör újragenerálva), `cycle-status` skill, meta-prompt (14 skill, tábla- és elv-sorok). **Scriptek:** `run-tests.py` — az **ismeretlen `Fázis` érték `exit 3`** (a „cella-hibás tábla” ága: nem fut semmi, nincs `test-runner`-visszaesés; próbával mérve `dev-test`, `implement, dev-test`, `validat` cellán), a docstring a három értékre (`list15` `J`); `analyze-gate-check.py`, `report-gate-check.py` (a `dev-test/` idegen gyökér-mappa), `cycle-status.py`, `notify.py`, `ci-run-review-merge.sh` fejléc. **A `list15` `J` ellenőrzése:** a `07` zárt listájából a `post-merge/` és a `ci-code-review.md` hiányzott (a script és a `09b` szerint létezik) → felvéve. A `## Post-merge javítások` gépezete a `VP2`-re marad. Telepítés-próba (`claude`, `hu` + `en`, központosított): ✓, `as-dev-test` nincs a kimenetben, a `.ci/ci-run-skill.sh --selftest` exit 0; a telepített `as-quick-flow` 440/442 sor (≤ 445 — a `P5`-nek kevés a hely). Kapuk: `lang-parity-check.py` default + `--strict` ✓ (79 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py --check` ✓. A meta-prompt kör-történeti bekezdései (`list13`/`list15`/`list16`) a `VP3`-at múltként említik — a `P9` záró grepje ezeket is múltnak veszi. Nincs commit. |
| 2026-09-30 | **`P3` kész — a dev-teszt és a test manager a doksikban, kereten KÍVÜLI lépésként (`L16-D32`).** Az ábrákon a `9d` doboz → szaggatott, „projekt CI/CD — a kereten kívül” doboz a merge **után** (új `classDef out`, a `centralized-ci.md` `6.1` mintájára): `README.md`/`README-HU.md` (a `3.4` CI/CD-ábra — a test-manager doboz a külső dev-teszt dobozra kötve —, a fő folyamatábra, a „hol tesztelünk” ábra), `full-flow.md` (`4.1`, `4.2`), `process-diagram.md`. „Három bizonyítási pont” → **két alespec-pont + egy kereten kívüli ellenőrzés**; „a ciklus az utolsó engedélyezett verifikációnál zárul” / `⏳ verifikációra vár` → **`VP2` + merge** (`full-flow`, `cycle-artifacts`, `centralized-ci` `1.`/`2.` ábra, `skills-and-agents`, `ale-spec-directory-structure`). Kiment: az `/as-dev-test` skill-sor (README, `skills-and-agents`, `quick-start` → kereten-kívüli mondat), a `09d-dev-test.md` és a `test-report/dev-test/` sora, a `Dev deployment test`/`command` mezőleírás és ellenőrzési szabály (`conventions.md`); a `9d` fázis-táblasor → „A merge után — a kereten kívül” sor, link az `alespec-sdlc.md`-re; `installation.md`: „öt skill” → „ma négy”; a telepített fájlok száma 21 → **20** (a `test-manager.py` nélkül). Az `alespec-sdlc.md` státusz-sávja marad (`P9`). A módosított 18 mermaid-ábra a helyi `mermaid-cli`-vel renderel. Kapuk: `docs-tree-check.py` ✓ (36 oldal), `lang-parity-check.py --strict` ✓, `sync-gemini-agents.py --check` ✓. Nincs commit. |
| 2026-09-30 | **`P4` kész — a kódállapot a bizonyítékban (`L16-D19`).** A `run-tests.py` a `results.json` fejlécébe `commit` (a `HEAD` SHA a kör indításakor) és `dirty` mezőt ír; No-VCS / nincs `git` → mindkettő `null`; az `--append` eltérő `commit`/`dirty` esetén (a `cycle`/`table_source` őr mellett) `exit 2`, a futtatás előtt. **Pontosítás (a Felhasználó döntése):** a `dirty` csak a **követett** fájlokat nézi (`git status --porcelain --untracked-files=no`) — a teljes porcelain a `CE5` második menetét az első menet riport- és Sonar-kimenete miatt mindig megállította volna; az `L16-D19` szövege kiegészítve. Próbával mérve: azonos állapotú `--append` → exit 0, módosított követett fájl → exit 2, No-VCS → `null`/`null`. Docstring, `--append` súgó, `docs/{hu,en}/cycle-artifacts.md` (új `results.json` sor, és a `plan.md` sor `PH1`-leírása a három értékre javítva), meta-prompt script-sor. Kapuk: `lang-parity-check.py --strict` ✓, `docs-tree-check.py` ✓, `sync-gemini-agents.py --check` ✓. Nincs commit. |
| 2026-09-30 | **`P5` kész — a termék verziózása (`L16-D4`–`D7`, `L16-D11`, `L16-D22`–`D27`).** **Új script:** `prompts/scripts/version-bump.py <ciklus> [--base <ref>] [--dry-run] [--restore] [--no-vcs]` — a **fő branch** `VERSION`-jéből számol (`git show <base>:VERSION`), lépés-típus: `plan.md`/`spec-plan.md` `Verzió-lépés: major` → `MAJOR`, `bugfix-for-\d+` a név bármely részén → `PATCH`, egyébként `MINOR`; beírja a `VERSION`-t, lefuttatja a `conventions.md` új **`## Verziózás`** szekciójának `Verzió-szinkron parancs`-át (`{version}` helyőrző, `AS_VERSION` env), bukásnál visszaállít (`git checkout` + a szinkron által létrehozott fájlok törlése), és `version-bump.json` nyomot ír a ciklus mappájába (ebből dolgozik a `--restore`, és No-VCS-ben ez a kettős léptetés elleni őr); exit `0`/`1`/`2`; a telepítő globbal másolja. Próbával mérve: MINOR / PATCH (a quick-flow + bugfix néven is) / MAJOR, idempotens újrafuttatás, bukó szinkron → visszaállítás, `--restore` egy második futás után is, No-VCS őr, ismeretlen `Verzió-lépés` → exit 2, a telepített angol kulcs-szelettel is. **Beépítés:** `09` új `2/b` lépés (a `VP2` előtt; a `VP2` kihagyásakor is fut; a léptetés a zöld `VP2` után a bizonyítékkal egy commitban megy a ciklus ágára → a squash merge-commit része; bukott `VP2` → `--restore`; a No-VCS `n/a` ág a roadmap-lezárás előtt `--no-vcs`-szel léptet), `09c` új `1/b` lépés (`CE11` jelöléssel), `ci-run-review-merge.sh` új **`CE4/b`** lépés (a léptetett fájlok a `CE6` bizonyíték-commitjába mennek; a `CE-FAIL` ág előbb visszaállítja a léptetést, hogy a bukott kör ne vigye magával — izoláltan kipróbálva). **Pontosítás a végrehajtás közben (a lezárt döntéseken belül):** a bukott `VP2` utáni visszaállítás — különben a ciklus ágán léptetett, be nem olvasztott `VERSION` egy közben előrelépő `main`-nel ütközne. `00`: kötelező `VS1` kérdés (kezdőérték semver-ellenőrzéssel, alap `0.0.0`, élő terméknél a mostani; a szinkron-parancs platform-példákkal), a `VERSION` a `conventions.md`-vel egy commitban, zárás előtt a parancs egyszeri futtatása a mostani verzióval. `MAJOR` (`L16-D23`): új közös blokk `shared-{hu,en}/version-major.md` (a négy jel, kötelező kérdés, `IP1` átadás a `02`-ből), a `02` és a `03a` beemeli, a `plan.md` fejléc-sablonja új `Verzió-lépés` sort kap; quick-flow: a `spec-plan.md` fejléc-sora + a No-VCS léptetés (a telepített `as-quick-flow` **441/443 sor**, ≤ 445). `cycle-status.py`: „Verzió” fejléc-sor (futó: *várható* a `--dry-run`-ból, lezárt: a ciklus mappáját utoljára érintő commit `VERSION`-je; No-VCS / nincs `VERSION` → elmarad) + a skill leírása; `status-keys.json`: `cv_versioning`, `f_version_sync_command`, `f_version_step`, `cs_version*`; záró üzenetek a verzióval. **Doksi:** `alespec-sdlc.md` `2.2` (`MAJOR`: a keret javasol, a user jóváhagy + a jelek táblája), `conventions.md`, `cycle-artifacts.md` (`version-bump.json`), `full-flow.md` `4.2`, `centralized-ci.md` (`CE4/b` az ábrán), `ale-spec-directory-structure.md` (`VERSION`, script-sor, közös blokk, nyom), README-k (21 telepített fájl), meta-prompt (script- és blokk-tábla, `09` leírás). **Nyitva marad** (`P7`): az `L16-D28` névképzése a quick-flow-ban és az `as-report-bug`-ban. Kapuk: `lang-parity-check.py` default + `--strict` ✓ (80 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py --check` ✓; telepítés-próba (`claude`, `hu` + `en`, központosított) ✓, feloldatlan token nincs. Nincs commit. |
| 2026-09-30 | **`P6` kész — törő változás és ideiglenes szerkezetek (`L16-D8`/`D9`, `L16-D29`/`D30`).** A `02` spec-sablonja új, kötelező **`## Ideiglenes szerkezetek`** szekciót kap (`TMP-NN` · típus: kompatibilitási verzió / feature flag · mit tart meg · kivezetési kritérium · határidő — flagnél kötelező dátum; üresen `nincs ideiglenes szerkezet`), a törő interfész-változás, a bugfix melletti flag és a kivezetési kritérium szabályaival, és azzal, hogy minden élő verzió külön `DoD-NN`-t kap; a `02` a lezáró commitban (a `git add specs/roadmap.md`-vel) felveszi a sort a roadmap új **`## Kivezetési tételek`** táblájába (`lang/*/01` sablon). A `01` új szakasza: a be nem ütemezett sorok ciklusként ajánlása, a kivezető ciklus beírása, lezáráskor `✅`, a címsor-szabály. **Kapu (`L16-D30`):** `analyze-gate-check.py` `TMP1`–`TMP5` (szekció / azonosító + hézagmentesség / típus, kritérium, flag-dátum / kétirányú roadmap-join), új **`--temp-only`** mód a `02` lezárásához (a `quality-check-spec` futtatja), a teljes módban (`05`, `04`) is fut; a spec szekciója az `s1` analyzer-szeletbe került. A „bevezetett, de nem deklarált” eset: `quality-check-spec` pont + `analyzer` 3. kategória (+ gemini tükör). `quality-check-spec` kivezetés-pontja: `TMP-NN` kivezető ciklus → roadmap-hivatkozás + `MAJOR`-jel. `03b`: a `quality-check-plan-test` új pontja — minden élő verzióra (régi és új szerződés) külön `TS-NN`. `status-keys.json`: `spec_temp_structures`, `roadmap_removal_items`, `tmp_compat_version`, `tmp_feature_flag`, `tmp_none` (a „nincs” jelölő érték eredetileg puszta `nincs` volt — a paritás-kapu minden `nincs` szót ennek a státusznak vett, ezért `nincs ideiglenes szerkezet` / `no temporary structure` lett). Próbával mérve (hu + telepített en kulcsok): hiányzó szekció, üres szekció, jó `nincs`-jelölő, hézagos számozás, flag dátum nélkül, hiányzó roadmap, egyező join, árva roadmap-sor. Doksi: `alespec-sdlc.md` `3.3`, `cycle-artifacts.md`, meta-prompt kapu-sora. **7/o:** a quick-flow nem kapta meg (a telepített mérete 441/443 sor — nincs hely, és egy kompatibilitási verziót vagy flaget hozó feladat a nagy flow-ba való). Kapuk: `lang-parity-check.py` default + `--strict` ✓ (80 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py --check` ✓; telepítés-próba ✓. Nincs commit. |
| 2026-09-30 | **`P7` kész — az új képességek (`L16-D10`–`D12`, `L16-D16`, `L16-D28`, `L16-D31`).** **Két új segédparancs**, mindkét nyelven, projekt-nyelvi blokkokkal (`lang/{hu,en}/report-bug.md`, `synchronize-cycle.md`) és `descriptions.json` leírással: **`as-report-bug`** (`skills-{hu,en}/report-bug.md`) — gyűjt (várt/tapasztalt, repró, `found-in`, érintett ciklus, reprodukáló teszt → `[RED]`, hibaanyag fájlként), egyesével kérdez, a futó ciklus fázisa szerint ajánl; **1. ág** `bugfix-XX/bug-report.md` (`Rögzítve`) + commit; **2. ág** commit a futó ágra + `suspended.md` jelölő (commitolva) → friss `main` → `BQ2` szám → `cycle-KK_bugfix-for-MM_<slug>` (quick-flow: `cycle-KK_quick-flow_bugfix-for-MM_<slug>`) ág és mappa `bugfix-01/`-gyel (a `Felfüggesztett ciklus` mezővel) + roadmap-bejegyzés a `01`/quick-flow sablonjával, címsorban `(bugfix for MM)`, soha `cycle-MM`. **`as-synchronize-cycle`** (`skills-{hu,en}/synchronize-cycle.md`) — a lemezről dönt az ágról; **A:** ágváltás, a fő branch változásai a `merge-base`-től, behozás a `BR1` szerint, a jelölő törlése commitolva, átadás a `/as-analyze`-nek; **B:** a `Rögzítve` hibajegyekhez az újrajárás kezdőfázisa (`02` viselkedésnél, `03a` megvalósításnál). Nem ír felül jóváhagyott artefaktumot, fázist maga nem futtat (5.2). **Beépítés:** új közös blokk `shared-{hu,en}/bugfix-input.md` a `02`-ben és a `03a`-ban (a viselkedés / a megvalósítás átvétele, az első olvasó fázis írja a `Bedolgozva (cycle-NN, <fázis>)` státuszt); `context-check` közös STOP-szabálya a `suspended.md`-re (kivétel: `as-synchronize-cycle`, `as-cycle-status`); `parallel-cycles` `PW1`: a sávot az aktív munka foglalja, a felfüggesztés feltételei; `06` belépő kapuja rá hivatkozik; a `09`/`09c` záró lépése hibajavító ciklusnál kimondja a visszatérést; a quick-flow `QF22` sora a hibajavító névvel és a már létrehozott mappával (a telepített `as-quick-flow` **443/445 sor** — a korláton belül, de az angol most pontosan 445: új sort a quick-flow már nem bír). `cycle-status.py`: „⏸ felfüggesztve” sor és a hibajegyek státusza; `status-keys.json`: `bugfix_recorded`/`bugfix_incorporated`, `f_found_in`/`f_affected_cycle`/`f_suspended_cycle`, `cs_suspended`/`cs_bug_reports`. **`M8`-próba:** a hibajavító nevek (`cycle-34_bugfix-for-32_login-500`, `cycle-35_quick-flow_bugfix-for-32_x`) script-módosítás nélkül mennek (`cycle-status.py` sorrend/számkinyerés, `tc8-gate-check.py`, `version-bump.py` PATCH); a `(bugfix for 32)` címsor a 34-est lezárja, a 32-est nem. Telepítés: glob, a két új skill települ (`claude`, hu + en), feloldatlan token nincs. Doksi: `README.md`/`README-HU.md` skill-tábla, `skills-and-agents.md`, `full-flow.md` új `4.3` (a hibajavítás útja), `cycle-artifacts.md` (`bugfix-XX/`, `suspended.md`), `ale-spec-directory-structure.md`, meta-prompt (segédparancsok, skill- és blokk-tábla, `cycle-status.py`, `context-check`). Kapuk: `lang-parity-check.py` default + `--strict` ✓ (85 fájlpár), `docs-tree-check.py` ✓, `sync-gemini-agents.py --check` ✓. Nincs commit. |
| 2026-09-30 | **`P8` kész — CI/CD futtatási példák** (a Felhasználó kérése, a `list16` utáni állapotra). A `docs/{hu,en}/centralized-ci.md` új **`6.2`** szakasza tizennégy kimásolható példát ad: telepítés a CI-ben (teljes flag-készlet) · a fő belépő alapesete a kötelező env varokkal · `--cycle` · `--dry-run` a **valódi kimenettel** · Sonar (`AS_SONAR_SCAN_CMD` + `SONAR_TOKEN`) · időkorlátok és CI-szerző · Azure (🚧) · a pipa kézzel és az `always()` ág (`ci-status.sh --only-if-missing`, `--query`) · egy skill önállóan (`ci-run-skill.sh as-review`, `--resolve-cycle`, `--selftest`) · **teljes GitHub Actions job** (jogosultságok, konkurencia-kulcs, `fetch-depth: 0`, `ref: head_ref`, ágens-CLI, telepítés, fő belépő, `always()` pipa) · **teljes Azure Pipelines job** (🚧) · lokális próba CI nélkül (`gh auth token`, csak `--dry-run`) · a kilépő kódok kezelése · a verzió-léptetés a CI-ben (`CE4/b`, a szinkron-parancs eszköze a runneren). A `6.` szakasz `🚧` sávja a kész állapotra írva (az Azure-változat marad 🚧). **Valódi futtatással ellenőrizve:** egy központosított módban telepített próbaprojekten (bare `origin`): `--dry-run` zöld és hiányzó tokennel `exit 2`, `--cycle` · `--selftest` · `--resolve-cycle`; a YAML-blokkok `yaml.safe_load`-dal, a bash-blokkok `bash -n`-nel ellenőrizve; a szolgáltatói API-t érintő hívások éles PR nélkül nem futtathatók — ezt a szakasz ki is mondja. **Közben talált hiba, javítva** (`list15` öröksége): a `ci-run-skill.sh` a `CI agent command: —` („nincs felülbírálás”) — és a sablon dőlt helyőrzőjét — parancsnak vette, így a `--selftest` egy szabályosan kitöltött projekten is bukott volna; most az üres-jelölők „nincs felülbírálás”-t jelentenek. Kapuk: `docs-tree-check.py` ✓, `lang-parity-check.py --strict` ✓, `sync-gemini-agents.py --check` ✓. Nincs commit. |
| 2026-09-30 | **`P9` kész — lezárás; a kör VÉGREHAJTVA.** Az `alespec-sdlc.md` újraolvasva a kész keretre, és igazítva (mindkét nyelv): `4.` (a `suspended.md` jelölő), `5.2` (`bugfix-XX/bug-report.md`, a `02`/`03a` olvassa), `5.3` (jelölő, roadmap-bejegyzés, a quick-flow név, a visszatérést a ciklusvég záró üzenete mondja ki), `6. A)` (a szinkron az `05`-re adja át a szót, nem maga futtatja — a `5.2` „Amit NEM csinál” szerint), `6. B)`. **Törölve:** az `alespec-sdlc.md` státusz-sávja és a `centralized-ci.md` `6.1` átmeneti sávja (mindkét nyelven). `installation.md`: rövid frissítési útmutató (`L16-D14`) — újratelepítés + a `conventions.md` három kézi igazítása (`Dev deployment …` és a hat `Test manager …` mező ki, `## Verziózás` + `VERSION` be) + a futó ciklusok két artefaktum-hatása (`dev-test` `Fázis` → `exit 3`; a spec `Ideiglenes szerkezetek` szekciója). **Telepítés-próba** öt platformra × két nyelvre (`claude`, `codex`, `antigravity`, `cursor`, `copilot` × `hu`, `en`): mind exit 0, feloldatlan jelölő 0, a két új skill települ, `as-dev-test` és `test-manager.py` sehol; `as-quick-flow` 443 / 445 sor. **Záró grepek:** a `prompts/` alatt az `improve-list*`-en kívül csak kereten-kívüli említés (a példafájl, a `lang/*/00` megjegyzése, a meta-prompt kör-történeti bekezdései); a doksikban a dev-teszt és a test manager mindenhol kereten kívüli lépés, a `09d` / `VP3` / `/as-dev-test` sehol, a `Dev deployment` név csak az `installation.md` törlendő mezőjeként. A `list14` és a `list15` fájlja érintetlen. Minden script `py_compile` / `bash -n` ✓. Kapuk: `lang-parity-check.py` default + `--strict` ✓ (85 fájlpár), `docs-tree-check.py` ✓ (36 oldal), `sync-gemini-agents.py --check` ✓. A fejléc és a meta-prompt `list16` bekezdése → **VÉGREHAJTVA**. Nincs commit. |
