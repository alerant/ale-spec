<!--
  A `01-add-cycles` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/01-add-cycles.md#<horgony>`.
  A blokkok SZÓ SZERINT kerültek ide — ne fogalmazd át, ne egységesítsd.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:roadmap-struktura -->
# Fejlesztési Roadmap

**Státusz:** `Piszkozat` | `Nyitott kérdések vannak` | `Kész`

## Nyitott kérdések

<!-- ANCHOR:roadmap-struktura-folytatas -->
## Kivezetési tételek

_Az ideiglenes szerkezetek (kompatibilitási verzió, feature flag) kivezetése — a sort a létrehozó ciklus `02`-je veszi fel a spec lezárásakor; a „Kivezető ciklus” cellát a `01` tölti ki, amikor beütemezi, és a kivezető ciklus lezárása után `✅`-t kap. Ha még nincs tétel, a tábla üres._

| TMP | Létrehozta | Mit | Kivezetési kritérium | Határidő | Kivezető ciklus |
|---|---|---|---|---|---|
| _TMP-01_ | _cycle-NN_ | _<a régi szolgáltatás / a flag>_ | _<eldönthető feltétel>_ | _<dátum vagy —>_ | _<üres, amíg nincs beütemezve>_ |

## Cycle 01 — <cím>

**Viselkedés:** Mit tud a rendszer a ciklus végén? (1-2 mondat, felhasználói perspektívából — összefoglaló; a részletek, pl. hibaeset, mezőlista, példa kérés/válasz, üzleti szabály, a `spec-input-from-prev.md`-be kerülnek)

**Érintett komponensek:** Mely rendszerrészek változnak?

**Előfeltétel:** — (vagy: Cycle NN)

**Mock stratégia:** Mit kell mock-olni a még nem kész komponensekből?

**Teszt kritérium:** Hogyan ellenőrizhető, hogy the ciklus kész? (konkrét, eldönthető állítás)

_A ciklus **állapotát a címsor jelölése** hordozza, és a ciklusvég skilljei írják: `✅` — a `VP2` + merge lezárta a ciklust. Jelölés nélkül a ciklus még folyamatban van._

---

## Cycle 02 — <cím>

...

<!-- ANCHOR:BD5-ciklus-blokk-sablon -->
## Cycle NN — <cím>

**Viselkedés:** Mit tud a rendszer a ciklus végén? (1-2 mondat, felhasználói perspektívából — összefoglaló; a részletek, pl. hibaeset, mezőlista, példa kérés/válasz, üzleti szabály, a `spec-input-from-prev.md`-be kerülnek)

**Érintett komponensek:** Mely rendszerrészek változnak?

**Előfeltétel:** — (vagy: Cycle NN — a meglévők közül)

**Mock stratégia:** Mit kell mock-olni a még nem kész komponensekből?

**Teszt kritérium:** Hogyan ellenőrizhető, hogy a ciklus kész? (konkrét, eldönthető állítás)

<!-- ANCHOR:CD1-design-input-sablon -->
# cycle NN design input from user

> **Ez a fájl a Tiéd.** Ide írhatod le a saját szavaiddal, hogy mit szeretnél ebben a ciklusban:
> elvárások, viselkedés-vázlat, példa kérés/válasz, folyamatleírás, korlátok, hivatkozások, jegyzetek.
>
> **Kitöltése nem kötelező** — üresen hagyva a flow változatlanul működik.
> Ha viszont írsz ide, két fázis is automatikusan beolvassa:
> - `as-write-spec` (02) — a **viselkedési** tartalmat, a `spec.md` kiindulópontjaként (a `roadmap.md` bejegyzése mellett);
> - `as-write-code-plan` (03a) — a **technikai/eljárás-jellegű** tartalmat (parancsok, hostok, komponensek, korlátok) a `plan.md`-hez.
>
> Formátum nincs megkötve: folyó szöveg, felsorolás, táblázat, kódrészlet — bármi jó.
> Ezt a fájlt egyik fázis sem írja felül.

<!-- Írj ide. -->

<!-- ANCHOR:cycle-sources-sablon -->
# cycle NN — források (`cycle-sources.md`)

> A ciklus **gépi** forráslistája: a Jira-bemenet és a megadott oldalak (Confluence, wiki, SharePoint, …). Az `01` írja a ciklus nyitásakor,
> a `02` új sort fűzhet hozzá (a meglévőt nem írja át). Olvassa: a `jira` plugin (a jegyek beolvasása és léptetése),
> a forrás-pontok példányai és a fázisok. Csak a két táblát szerkeszd, a fejlécüket ne.

## Jira-jegyek

| kulcs | típus | cím | szerep |
|---|---|---|---|
| <kulcs> | <Epic / Story / …> | <a jegy címe> | <fő / gyerek / hivatkozott / megadott> |

## Megadott oldalak

| URL | cím | mire való | fázis |
|---|---|---|---|
| <URL> | <az oldal címe> | <mire forrás: követelmény, tervezési szabály, …> | <01 / 02> |

<!-- ANCHOR:specs-ures-kerdes -->
> *"A `specs/` könyvtár üres. Mit szeretnél csinálni?*
> *A) Teljes roadmap tervezés — meghatározzuk az összes fejlesztési ciklust és létrehozzuk a `specs/roadmap.md`-t*
> *B) Egyetlen ciklus hozzáadása — csak egy új ciklust adunk a roadmap-hez"*

<!-- ANCHOR:ciklusok-roadmappal -->
     > *"Találtam [N] meglévő ciklust: [cycle-01-xxx, cycle-02-xxx, ...]. Új ciklust adok a roadmap-hez."*

<!-- ANCHOR:ciklusok-roadmap-nelkul -->
     > *"Találtam [N] meglévő ciklust a `specs/` mappában, de nem találom a `specs/roadmap.md` fájlt. Melyik ciklussal dolgozunk most? Az adott ciklus roadmap-blokkját pótolom (per-ciklus, a ciklus feature branch-én) — a többi ciklus a saját branch-én / a merge-elt main-roadmap-ben él."*

<!-- ANCHOR:roadmap-statusz-megerosites -->
*"A roadmap minőségellenőrzése átment és minden kérdés lezárt. Készen áll a roadmap? Ha megerősíted, átállítom `Kész` státuszra."*

<!-- ANCHOR:A-mod-zaro-uzenet -->
**A záró üzenet:** a fázis saját mondata, utána a `phase-commit.py` kimenete — ez a hívás **commitol is** (a *Fázis-záró commit* szabályai szerint: írási határ, titok-védelem, `cycle-status.md`, a commit a pontos üzenettel, önellenőrzés), és a kimenete végén a záró farok áll: futtasd, és **szó szerint** add tovább; utána semmi. A farok a commit sorát, a következő lépés leírásának linkjét, a `/clear` felszólítást és a parancsot adja, ebben a sorrendben:

> *"A roadmap kész. Folytathatjuk az 1. ciklus spec fázisával (02). Létrehoztam a `specs/cycle-01-<name>/cycle-design-input.md` fájlt — ide leírhatod a saját szavaiddal az 1. ciklus specifikációját. Kitöltése nem kötelező, de ha írsz bele, az `as-write-spec` figyelembe fogja venni."*

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase 01 --cycle specs/cycle-01-<name>
```

_Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben:_
> `Commit: <azonosító> — <üzenet>`
> <doc-link:`/as-write-spec`|skills-and-agents#as-write-spec>
> *Az új fázis megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:*
> ```
> /as-write-spec input: @specs/roadmap.md, ciklus: cycle-01-<name>
> ```

<!-- ANCHOR:BQ2-ciklusszam-jelzes -->
   > *"Meglévő ciklusok: [N db — cycle-01-xxx, ...]. Következő ciklusszám: [NN]."*

<!-- ANCHOR:BD5-cel-kerdes -->
   > *"Mi az új ciklus célja? Röviden írd le, milyen viselkedést szeretnél megvalósítani."*

<!-- ANCHOR:BS-quick-flow-javaslat -->
   > > *„Ez a feladat elég kicsinek tűnik a teljes fejlesztési ciklushoz (külön spec/plan/tasks + analyze/validate/review). Javaslom helyette az egyszerűsített flow-t (`/as-quick-flow`): `spec-plan.md` → `tasks.md` → implementáció, néhány lépésben. Mehetünk azzal, vagy mégis teljes ciklust szeretnél?"*

<!-- ANCHOR:BD5-nevjavaslat -->
   > *"A cél alapján a javasolt név: `[javasolt-név]`. Ez lesz a branch és a mappa neve is (pl. `cycle-NN-[javasolt-név]`). Megfelelő, vagy inkább mást szeretnél?"*

<!-- ANCHOR:BD5-roadmap-megerosites -->
   > *"Hozzáadtam a Cycle NN — [cím] leírást. Ha megerősíted, frissítem a roadmap státuszát `Kész`-re és létrehozom a ciklus könyvtárát."*

<!-- ANCHOR:B-mod-zaro-uzenet -->
     **A záró üzenet:** a fázis saját mondata, utána a `phase-commit.py` kimenete — ez a hívás **commitol is** (a *Fázis-záró commit* szabályai szerint: írási határ, titok-védelem, `cycle-status.md`, a commit a pontos üzenettel, önellenőrzés), és a kimenete végén a záró farok áll: futtasd, és **szó szerint** add tovább; utána semmi. A farok a commit sorát, a következő lépés leírásának linkjét, a `/clear` felszólítást és a parancsot adja, ebben a sorrendben:

     > *"Cycle NN — [cím] hozzáadva. Könyvtár létrehozva: `specs/cycle-NN-<cycle-name>/`*
     > >
     > *Létrehoztam a `specs/cycle-NN-<cycle-name>/cycle-design-input.md` fájlt. **Ide leírhatod a saját szavaiddal a ciklus specifikációját** — elvárásokat, vázlatot, példákat, bármit, ami a fejedben van. **Kitöltése nem kötelező**, üresen is folytatható a flow; de ha írsz bele, az `as-write-spec` (02) beolvassa és a spec kiindulópontjaként figyelembe veszi. Érdemes a spec fázis indítása ELŐTT kitölteni."*

     ```bash
     python3 <platform-scripts-mappa>/phase-commit.py --phase 01 --cycle specs/cycle-NN-<cycle-name>
     ```

     _Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben:_
     > `Commit: <azonosító> — <üzenet>`
     > <doc-link:`/as-write-spec`|skills-and-agents#as-write-spec>
     > *Az új fázis megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:*
     > ```
     > /as-write-spec input: @specs/roadmap.md, ciklus: cycle-NN-<cycle-name>
     > ```

<!-- ANCHOR:BS18-elvetett-brainstorm -->
*„A NN. brainstorm **elvetve** zárult (<az ok a munkafájl Döntések szakaszából>) — ebből nem készül ciklus. Ha mégis folytatnád, nyisd újra: `/as-brainstorm folytassuk a NN-est`.”*
<!-- ANCHOR:BS18-design-input-brainstormbol -->
> *„Létrehoztam a `specs/cycle-NN-<name>/cycle-design-input.md` fájlt, és feltöltöttem a NN. brainstorm session döntéseivel. **Olvasd át** — ez lesz az `as-write-spec` (02) kiindulópontja. Bátran javítsd, bővítsd vagy húzz ki belőle; a fájl a Tiéd, egyik fázis sem írja felül."*

<!-- ANCHOR:BQ5-C-mod-jelzes -->
   > *"A(z) `cycle-NN-<name>` roadmap-blokkját pótoltam/javítottam a `specs/roadmap.md`-ben. Kérlek nézd át. Ha rendben van és megerősíted, commitolom a ciklus branch-én."*

<!-- ANCHOR:D-mod-megerosites -->
   > *"Elvetem a `cycle-NN` ciklust („<cím>”, ág: `<ág>`): a roadmap-bejegyzése szám nélkül a törölt ciklusok közé kerül, a helyi ága törlődik, a mögötte álló tervezett tételek előre zárnak. Mi az elvetés oka? Egy mondatban írd meg — a bejegyzésbe kerül —, vagy írd: mégse."*

<!-- ANCHOR:B-tervezett-kerdes -->
   > *"A roadmapban tervezett, még el nem kezdett tételek állnak: [NN — cím, …]. A) új ciklus — a tervezett tételek mögé tolódnak; B) a(z) NN tervezett tétel indítása — a bejegyzését egészítem ki, és az kapja az új számot. Ajánlásom: [A/B] — [egy mondat, miért]."*
