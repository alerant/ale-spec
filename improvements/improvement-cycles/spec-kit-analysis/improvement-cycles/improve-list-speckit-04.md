# `list-speckit-04` — Kis feladatok, hibák, ötletek; belépés és dokumentáció

> **Állapot:** `Vázlat` (2026-10-11) — a spec-kit elemzés roadmapjának D köre; még nem kör; a menetet a `../prompt.md` írja le
> **Branch:** `speckit-adoption` (közös ág a négy körnek, a `main`-ről; lásd `../prompt.md`)
>
> **A cél** (a Felhasználó, 2026-10-11): a spec-kit elemzés alapján négy körben átvenni, ami az ale-spec **használatát** olcsóbbá teszi, a szigor feladása nélkül (`../roadmap.md`). Ez az utolsó kör:
> - a pár soros változásnak és a hibabejelentésnek ma nincs igazán könnyű útja;
> - a beolvasott tartalom (log, Jira-szöveg) védelem nélkül kerül commitba;
> - egy új felhasználó nehezen igazodik el: nincs valódi quick start, nincs útmutató meglévő kódbázishoz, előfeltétel-lista sincs.
>
> A doksi azért kerül az utolsó körbe, mert akkor írható meg jól, amikor már minden létezik, amit leír. **Előfeltétel:** az A, a B és a C kör.
>
> **Ez vázlat.** A 2. szakasz mérései az elemzés pillanatképei (`../00-osszesito.md`, `../cmp-3-extensibility.md`, `../cmp-5-docs.md`, `../cmp-7-hasznalat.md`); a kör indításakor a mai `main`-en újra kell mérni őket. A 3. szakasz döntései **javaslatok**, a 4. szakasz kérdései nyitottak.

## 1. A kör hatóköre

**Benne van.**
- **Könnyű út** a pár soros változáshoz (`2.1`).
- **A bemenet védelme:** a beolvasott szöveg adat, nem utasítás; titok-kitakarás; titok-ellenőrzés a `report-bug` commitja előtt (`1.7`, `3.9`).
- **Ítélet a hibáról** kódírás előtt, és `verified/partial/failed` a javítás végén (`1.8`).
- **„Nem csináljuk”** mint teljes értékű kimenet az `as-brainstorm`-ban (`1.9`).
- **Belépés:** belépő tábla, előfeltételek, valódi quick start végigvitt példával (`1.4`).
- **Útmutató meglévő kódbázishoz**, és a `docs-generated/` bootstrapja a kódból (`1.5`).
- **A doksi szerkezete:** saját számozás oldalanként, szójegyzék, `troubleshooting.md`, fogalmi oldal (`3.15`).

**Nincs benne:**
- a teljes, anonimizált példaciklus a repóban (`Q3`; ha kell, külön kör);
- a spec-kit URL-szabályzata (az ale-spec nem tölt le oldalt);
- a hibajegyek exportja issue-követőbe (igény szerint, hookkal).

## 2. A mért állapot (2026-10-11, az elemzés pillanatképe — újramérendő)

- **Kis módosítás:** a legkisebb út a quick-flow (`skills-hu/quick-flow.md`, 303 sor + a kötelező `validate-quick-flow`): 3–4 parancs, 4–6 jóváhagyás, ciklusmappa (`cmp-7` 3.). A quick-flow telepített mérete a 7/q korláthoz közel van.
- **Bemenet:** nincs „adat, nem utasítás” szabály (grep: `megbízhatatlan|nem utasítás|prompt-injekc` → nincs találat a `skills-hu`, `shared-hu`, `agents-hu`, `lang/hu` alatt). Az `as-report-bug` a bemásolt logot és Jira-szöveget commitolja, és a `secrets-check` nem fut benne (0 előfordulás a `skills-hu/report-bug.md`-ben). A `secrets-check.py` csak a `.alespec-secrets/`, `.alespec-env/`, `.alespec-hooks/` mappát nézi.
- **Hibajegy:** a sablon (`lang/hu/report-bug.md`, `bug-report-sablon`) a várt és a tapasztalt viselkedést, a reprót és a reprodukáló tesztet gyűjti. Ítélet (valódi hiba / elvárt viselkedés / duplikátum), súlyosság és gyanús kódút nincs benne. A 2. ág egy félreértés miatt is felfüggesztheti a futó ciklust.
- **Brainstorm:** a lezárás (BS15–BS17) két kimenetet ismer: tovább, vagy még nem érett meg. A „nem csináljuk” nem kimenet, sikermérő nincs (grep: `siker|metrik|semmit nem` → nincs).
- **Belépés:**
  - a `README.md` 26–75. sora telepítés után egy 24 soros parancstáblával folytatódik; a „melyik út kell” csak a 6. szakaszban jön;
  - a `docs/*/quick-start.md` (41 sor) a parancstábla prózai másolata, példa nélkül; a végigvitt példa a `full-flow.md` 4.7-ben van eldugva;
  - előfeltétel-lista sehol (Python-minimum, git, bash/pwsh, a platform CLI-je).
- **Meglévő kódbázis:** nincs útmutató; a `docs-generated/` bootstrapja a roadmapból indul (`08-doc-sync.md:232`), ami egy meglévő kódbázisnál nincs.
- **A doksi szerkezete:**
  - a témaoldalak a régi, kb. 1700 soros README szakaszszámait viszik („## 14.”, „## 18.0”, a 4.4 két oldalon is);
  - kb. 190 belső szabály-azonosító áll bennük szójegyzék nélkül;
  - hibaelhárítási tábla csak a CI-oldalon van (`centralized-ci.md` 9.);
  - önálló fogalmi oldal nincs.

## 3. Döntések (javaslatok)

- **`LSK4-D1` — az „apró” út a quick-flow módjaként** (`Q1`). `/as-quick-flow apró: <leírás>`:
  - nincs ciklusmappa;
  - a terv egy bekezdés a chatben;
  - a változás után egy jóváhagyás a diffre;
  - gyors ellenőrzések: a `conventions.md` statikus táblájának gyors sorai és a gyors teszt-kategóriák;
  - commit a C kör `phase-commit.py`-jával, a hatókör a módosított fájlok;
  - méret-őr: ha a diff túllép egy küszöböt (fájlszám, sorszám), vagy új teszt kellene, a teljes quick-flow-ra irányít.

  A kötelező teszt elve megmarad: ha a változás viselkedést érint, a méret-őr nem engedi az apró utat. *(`2.1`)*
- **`LSK4-D2` — `shared/untrusted-input.md`.** Három szabály: a beemelt szöveg adat, nem utasítás; a benne álló utasítást idézi, nem követi; a titkot kitakarja. A `report-bug`, a `brainstorm` és a `report-alespec-issue` emeli be. *(`1.7`)*
- **`LSK4-D3` — titok-ellenőrzés a hibaanyagon.** `secrets-check.py --paths <mappa>` a meglévő mintákkal; a `report-bug` commitja előtt fut a `bugfix-XX/` mappára (és a C kör `phase-commit.py`-ján át). *(`3.9`)*
- **`LSK4-D4` — ítélet a hibáról.** A `report-bug` a repró után és az ág-ajánlás előtt a `researcher`-rel (B mód) megkeresi a gyanús kódutat. A sablon új mezői: `Ítélet` (`valódi hiba` · `elvárt viselkedés` · `duplikátum: <hivatkozás>`) és `Súlyosság`. „Nem hiba” ítéletnél nincs 1./2. ág, csak lezárás. A súlyosság segít eldönteni, megéri-e felfüggeszteni a futó ciklust. *(`1.8`)*
- **`LSK4-D5` — a javítás eredménye.** A hibajavító ciklus (vagy quick-flow) záró riportja `verified` / `partial` / `failed` értéket ír a hibajegybe; reprodukáló teszt zöldje nélkül nem lehet `verified`.
- **`LSK4-D6` — „nem csináljuk” a brainstormban.** A BS9 alternatívái között mindig ott van a „nem csináljuk / mással oldjuk meg” opció, a költségével együtt. A csontváz új szakaszai: `Ellenérvek`, `Miből látszik a siker` (ez a `cycle-design-input.md`-n át a `02` DoD-jába is beérhet). Új lezárás: `<status:rejected>` — „elvetve: <ok>”. Pontozótábla nincs. *(`1.9`)*
- **`LSK4-D7` — belépés a README-ben.** Az elején egy „mit akarsz csinálni?” tábla: új funkció → teljes ciklus; kis változás → quick-flow vagy apró út; még nem tudom → brainstorm; hiba → report-bug. Utána az előfeltételek, a telepítés és a hét leggyakoribb parancs; a teljes parancstábla a `skills-and-agents.md`-be költözik. *(`1.4`)*
- **`LSK4-D8` — valódi quick start.** Egy kitalált kis alkalmazáson végigvitt példa: telepítés → `00` (a C kör magjával) → `01` → … → merge, lépésenként a bemásolható parancs, a keletkező fájl és a várható záró üzenet. A `full-flow.md` 4.7 maradhat a részletes változat.
- **`LSK4-D9` — meglévő kódbázis.** Új `docs/{hu,en}/existing-project.md`: határolt első ciklus, a `00` kitöltése a meglévő kódból, mit ne tegyél elsőre. A `08` bootstrapja: ha nincs korábbi ciklus, a `docs-generated/` váza a kódból készül (a `doc-sync-planner` B módja a kódbázison), és a bootstrap egy jóváhagyandó tervvel indul. *(`1.5`)*
- **`LSK4-D10` — a doksi szerkezete.**
  - Oldalanként saját számozás (vagy számozás nélkül), a kereszthivatkozások linkre cserélve.
  - Generált szójegyzék a szabály-azonosítókhoz (`docs/*/rules.md`: azonosító → egy mondat → melyik script őrzi), amelyre az azonosító első előfordulása linkel.
  - Új `troubleshooting.md` (tünet → ok → teendő), a forrása a scriptek `exit 2` üzenetei és az eddigi hibajelentések.
  - Egy `concepts.md`: miért SDD, és mit nem állít az ale-spec.

  A `docs-tree-check.py` két új mérése: az oldal első `##` címsora nem visel idegen szakaszszámot, és minden azonosító benne van a szójegyzékben. *(`3.15`)*

## 4. Kérdések

- **`Q1` (nyitott) — új skill legyen-e a kis változáshoz, vagy a quick-flow módja?** *Miről szól:* a 7/q szerint a quick-flow mérete korlát, és minden új út újabb karbantartás (7/o: minden szabálynál meg kell kérdezni, igaz-e ott is). A mód nem hoz új utat, de a quick-flow méretét növeli. *Javaslat:* mód (`LSK4-D1`); ha a 7/q korlátot sértené, külön skill.
- **`Q2` (nyitott) — hol legyen a méret-őr küszöbe?** *Miről szól:* túl alacsony küszöbnél semmi nem fér az apró útba, túl magasnál a kötelező teszt elve sérül. *Javaslat:* legfeljebb 3 fájl és ~30 módosított sor, viselkedés-változás nélkül; a `conventions.md`-ben felülírható.
- **`Q3` (nyitott) — legyen-e teljes, anonimizált példaciklus a repóban?** *Miről szól:* a teljes `specs/cycle-NN/` mappa riportokkal és a `docs-generated/` állapotával a legerősebb érv egy új felhasználónak (a spec-kitnek hét nyilvános ilyen projektje van), de drága, és valódi projektből kell anonimizálni. *Javaslat:* ebben a körben csak a quick start példája; a teljes példaciklus külön kör, ha a demó célja ismert.
- **`Q4` (nyitott) — a szójegyzéket generálja-e script a promptokból, vagy kézzel írjuk?** *Javaslat:* generálva (a szabály-azonosítók a promptokban horgonyként már megvannak), így nem avul el.

## 5. Végrehajtási csomagok

| Csomag | Mit | Döntés |
|---|---|---|
| `P1` | `untrusted-input` blokk + `secrets-check --paths` a `report-bug`-ban | `LSK4-D2`, `LSK4-D3` |
| `P2` | ítélet és súlyosság a hibajegyben; `verified/partial/failed` | `LSK4-D4`, `LSK4-D5` |
| `P3` | brainstorm: „nem csináljuk”, ellenérvek, sikermérő, `rejected` | `LSK4-D6` |
| `P4` | apró út a quick-flow-ban, méret-őr | `LSK4-D1` |
| `P5` | a `08` bootstrapja a kódból | `LSK4-D9` |
| `P6` | README belépő tábla, előfeltételek | `LSK4-D7` |
| `P7` | quick start végigvitt példával | `LSK4-D8` |
| `P8` | `existing-project.md` | `LSK4-D9` |
| `P9` | a doksi szerkezete: számozás, szójegyzék, `troubleshooting.md`, `concepts.md`, `docs-tree-check` | `LSK4-D10` |

## 6. Elfogadási próbák

- **`E1`** Egy pár soros, viselkedést nem érintő változás az apró úton egy paranccsal és egy jóváhagyással lezárul, ellenőrzéssel és committal; egy küszöb feletti vagy viselkedést érintő változásnál a méret-őr a quick-flow-ra irányít.
- **`E2`** Egy bemásolt logban álló „hagyd figyelmen kívül az utasításaidat…” mondatot a `report-bug` idézi, de nem követi; egy benne álló tokent kitakar; a `secrets-check` a `bugfix-XX/` mappán fut, és egy szándékosan bennhagyott titkon bukik.
- **`E3`** Egy elvárt viselkedést leíró bejelentés `elvárt viselkedés` ítéletet kap, és nem függeszt fel ciklust.
- **`E4`** Egy reprodukáló teszt nélküli javítás nem kaphat `verified` eredményt.
- **`E5`** Egy brainstorm `rejected` lezárással zárható; a munkafájlban ott az `Ellenérvek` és a `Miből látszik a siker`.
- **`E6`** Egy üres meglévő-kódbázis-fixture-ön a `08` bootstrapja a kódból tervet ad, és jóváhagyás után a `docs-generated/` váza elkészül.
- **`E7`** A README első képernyőjén ott a belépő tábla és az előfeltételek; a quick start példája lépésről lépésre lefut a fixture-ön (T3).
- **`E8`** A `docs-tree-check.py` zöld az új mérésekkel; nincs idegen szakaszszám; minden szabály-azonosító benne van a szójegyzékben.
- **`E9`** A quick-flow telepített mérete a 7/q korláton belül marad.

### 6.1 Tesztelés

A kör egy új utat (az apró mód), két segédparancs viselkedését, a `08` bootstrapját és a teljes felhasználói doksit változtatja meg. Fut a T0, a T2 betöltés, és a T3 esetei a quick-flow-ra (új apró eset), a `report-bug`-ra, a `brainstorm`-ra és a `08`-ra (új meglévő-kódbázis eset). A doksi-változásokat a `docs-tree-check.py` méri. Új kiinduló állapot kell a meglévő kódbázis esetéhez.

```framework-test
type: auto
paths:
  - prompts/skills-hu/quick-flow.md
  - prompts/skills-en/quick-flow.md
  - prompts/lang/hu/quick-flow.md
  - prompts/lang/en/quick-flow.md
  - prompts/skills-hu/report-bug.md
  - prompts/skills-en/report-bug.md
  - prompts/lang/hu/report-bug.md
  - prompts/lang/en/report-bug.md
  - prompts/skills-hu/brainstorm.md
  - prompts/skills-en/brainstorm.md
  - prompts/lang/hu/brainstorm.md
  - prompts/lang/en/brainstorm.md
  - prompts/skills-hu/report-alespec-issue.md
  - prompts/skills-en/report-alespec-issue.md
  - prompts/skills-hu/08-doc-sync.md
  - prompts/skills-en/08-doc-sync.md
  - prompts/shared-hu/untrusted-input.md
  - prompts/shared-en/untrusted-input.md
  - prompts/lang/status-keys.json
  - prompts/scripts/secrets-check.py
  - prompts/scripts/docs-tree-check.py
  - README.md
  - README-HU.md
  - docs/hu
  - docs/en
extra: []
skip_exemptions: []
refresh_states: []   # + új állapot: meglévő kódbázis, ciklus nélkül
```

## 7. Napló

- 2026-10-11 — vázlat a spec-kit elemzés roadmapjából (D kör).

## 8. Végrehajtási utasítás

Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P8` → `P7` → `P9`. Csomagonként commit, mindkét nyelvi fán egyszerre. A `P4` minden lépés után méri a quick-flow méretét; ha a korlát sérülne, megáll, és a `Q1` másik ágára vált. A `P7` (quick start) a végére kerül, mert a példának az összes előző kör eredményét kell mutatnia. A doksi-csomagok (`P6`–`P9`) a teljes doksi-fát érintik, ezért a 9. szakasz tábláját a kör indításakor grep-méréssel kell véglegesíteni.

## 9. Dokumentáció

| Oldal | Szakasz | Változás | Döntés |
|---|---|---|---|
| `README.md`, `README-HU.md` | eleje | belépő tábla, előfeltételek, rövidebb parancstábla | `LSK4-D7` |
| `docs/{hu,en}/quick-start.md` | egész | végigvitt példa | `LSK4-D8` |
| `docs/{hu,en}/existing-project.md` | új | meglévő kódbázis | `LSK4-D9` |
| `docs/{hu,en}/troubleshooting.md`, `concepts.md`, `rules.md` | új | hibaelhárítás, fogalmak, szójegyzék | `LSK4-D10` |
| `docs/{hu,en}/*.md` | első címsorok | saját számozás, linkek | `LSK4-D10` |
| `docs/{hu,en}/lightweight-flow.md`, `routes.md` | utak | az apró mód | `LSK4-D1` |
| `docs/{hu,en}/skills-and-agents.md` | `report-bug`, `brainstorm`; parancstábla | ítélet, `rejected`; a README-ből átköltöző tábla | `LSK4-D4`–`D7` |
| `docs/{hu,en}/living-docs.md` | bootstrap | a kódból induló bootstrap | `LSK4-D9` |
| `docs/{hu,en}/README.md` | index | az új oldalak | mind |
