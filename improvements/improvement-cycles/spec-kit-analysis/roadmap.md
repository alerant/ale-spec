# Roadmap: mit veszünk át a spec-kitből, és milyen sorrendben

**Alap:** `00-osszesito.md` és `cmp-7-hasznalat.md`. A tételszámok (pl. `1.1`, `3.4`) az összesítőre mutatnak.
**Állapot:** terv, 2026-10-11. A Felhasználó döntése alapján **négy kör**. Mindegyik a szokásos improve-list körként indul, saját specifikációval és validálással; a tartalmukról még nincs döntés.

## A cél egy mondatban

**Az ale-spec megbízhatósága maradjon meg, de a használata legyen lényegesen olcsóbb:** kevesebb és jobb kérdés, kevesebb mechanikus lépés, könnyebb belépés és frissítés, és legyen út a kis feladatokhoz.

**Mérhető célok a negyedik kör végére** (a `cmp-7` 11. szakaszának becslése szerint mérve):

| Mérőszám | Ma | Cél |
|---|---|---|
| Egy közepes funkció emberi lépései | ~40–60 | ~25–35 |
| Ebből kérdésre adott válasz | 20–40, csupasz kérdésekre | ~10–15, mindegyik ajánlással, egy szóval elfogadható |
| Első projekt-beállítás | 20–35 kérdés egyenként | legfeljebb ~8 kérdés a magra, a többi „később” |
| Pár soros változás | quick-flow: 3–4 parancs, 4–6 jóváhagyás | 1 parancs, 1 jóváhagyás |
| Frissítés helyben módosított fájllal | szó nélküli felülírás | megállás, listával |
| Telepítés macOS-en és Windows PowerShell 5.1 alatt | valószínűleg elhasal | működik, mérve |

**Amihez nem nyúlunk**, mert ebben az ale-spec jobb (az összesítő 5–6. szakasza): a kötelező, előre megtervezett teszt; a fázishatár jóváhagyással és committal; a gépi kapuk; az önjavító hurkok; a merge-ig tartó ciklus. A súrlódást a kérdések alakján és számán, valamint a gépies lépések gépesítésén csökkentjük, **nem a jóváhagyások és a tesztek rovására**.

---

## Áttekintés

| Kör | Téma | Fő tételek | Méret | Függ |
|---|---|---|---|---|
| (előtte) | **bugfix:** a telepítő élő hibái | 3.1, 3.2 | S (~1 óra + mérés) | — |
| **A** (`list23`) | A telepítő: élő hibák, védett frissítés, eltávolítás | 3.1, 3.2, 3.6, 3.13, 3.14, 3.16 · 1.3, 2.3, 3.3, 3.8, 1.14 | M–L | — |
| **B** (`list24`) | A tervezési fázisok szövege: kérdések, feltevések, a terv minősége, ciklus-összefoglaló | 1.1, 3.4 · 2.5, 1.12, 1.13, 3.10 | M–L | — |
| **C** (`list25`) | Fokozatos beállítás és a gépies lépések scriptbe | 1.2 · 1.6, 1.10, 1.11, 3.5, 3.11, 3.12, 2.13 | L | B |
| **D** (`list26`) | Kis feladatok, hibák, ötletek; belépés és dokumentáció | 2.1, 1.7, 1.8, 1.9, 3.9 · 1.4, 1.5, 3.7, 3.15 | L | A, B, C |
| (igény szerint) | Testreszabás és integráció | 2.2, 2.4, 2.6–2.11 | M–L | A |

**Sorrend:** A és B párhuzamosan futhat, mert nincs közös fájljuk. Utánuk jön C, mert a fokozatos beállítás a B kérdés-alakjára épül. Végül D, mert a könnyű út a C scriptjeire épül, a doksi pedig mindent leír. A körszámok tájékoztató jellegűek; a valódi számot a kör indulásakor adjuk ki.

**Miért ez a vágás:** egy körbe az kerül, ami ugyanazokat a fájlokat módosítja, vagy egymásra épül. Így egy sablont vagy scriptet egyszer nyitunk meg, és egy kör bukása nem tart vissza egy tőle független, kész részt.

**A körök mérete:** C és D nagyjából akkora, mint a `list20.5` (24 csomag), A és B kisebb. A 60 perces tesztkeretet és a quick-flow méretkorlátját (7/q) mindhárom prompt-körben (B, C, D) mérni kell.

---

## Előtte: a telepítő élő hibái (bugfix, javasolt)

Két hiba miatt a telepítő egy támogatottnak mondott platformon valószínűleg el sem indul. A javítás kb. egy óra. **Ha az A kör nem a következő, ez menjen előre külön bugfixként**; ha az A azonnal indul, ez lesz az első csomagja.
- **3.1** `install.sh`: a `${x,,}` helyett bash 3.2-kompatibilis kisbetűsítés (négy hely).
- **3.2** `install.ps1`: UTF-8 BOM, vagy `#Requires -Version 7` és ennek kimondása a doksiban.

**Kész, ha:** a telepítő lefut egy valódi macOS-en a gyári bash-sel, és egy valódi Windowson PowerShell 5.1-gyel.

**Nyitott kérdés:** van-e hozzáférés valódi macOS- és Windows-géphez? Ha nincs, a javítás elvégezhető, de a „kész” csak részben bizonyítható.

---

## A kör: a telepítő (`list23`, M–L)

**Miért:** ma a frissítés annyi, hogy „írj felül mindent”. Szó nélkül elvész a helyben módosított fájl, a megszűnt subagent és script pedig örökre a projektben marad. Ugyanezekben a fájlokban (`install.sh`, `install.ps1`, `install-helper.py`) van a két élő hiba és az apróbb pontatlanságok is, és mindegyiket ugyanaz a T0/T1 teszt-réteg méri. A későbbi testreszabás is erre a körre épül.

**1. rész — hibák és rendrakás**
- **3.1, 3.2**, ha nem mentek előre bugfixként.
- **3.13** A Codex hívási alakjának mérése egy valódi Codex-munkamenetben (`/as-…` vagy `$as-…`). Ha a `$` kell, a `phase-close.py` platformonkénti előtagot kap, és a `platform-integration.md` is javul.
- **3.6** A README státuszsora a valós kiadáshoz igazítva, mindkét nyelven.
- **3.14** Takarítás: `as-mine/`, az üres `demo/src` és `demo/README.md`, a `docs/talks/` kiköltöztetése.
- **3.16** A „symlink” szövegek és a `create_symlinks` függvénynév; a zip-ből telepített verzió ne legyen `null`.

**2. rész — védett frissítés**
- **1.3** Fájllista sha256-tal az `alespec-install.json`-ban, sémamezővel. Minden telepítő-írás egy nyilvántartó függvényen megy át.
- Újratelepítéskor **módosítás-felismerés**: ha egy keretfájlt helyben módosítottak, interaktívan kérdés, nem interaktívan `--force` nélkül megállás, a fájlok listájával. Ez váltja ki a mai „üres-e a mappa” vizsgálatot.
- **Takarítás:** ami a régi listában szerepel, az újban nem, és változatlan, az törlődik. A `DEPRECATED_SKILL_STEMS` és az eseti függvények egy körig maradnak, aztán kivezethetők.
- **2.3** `--uninstall --platform X` (a módosított fájl marad, és listázza), és erre építve a platformváltás.
- **3.8** Névütközés: ha a célfájl létezik, de nem a keret telepítette, kérdés vagy megállás.
- `/as-version --verify` (hiányzó vagy módosított fájlok) és `--check` (van-e újabb kiadás).
- **1.14** `argument-hint` a Claude-skillekbe (ugyanazon a frontmatter-úton megy).
- **Doksi:** `docs/{hu,en}/upgrade.md` gyors-táblával és hibaelhárítással; az `installation.md` tetejéről ide költöznek a migrációs dobozok.

**Kész, ha:** a telepítő macOS-en és Windows PowerShell 5.1 alatt is lefut; egy helyben módosított skill újratelepítéskor nem vész el; egy megszűnt script eltűnik; az `--uninstall` után csak a módosított és a projekt-tulajdonú fájlok maradnak; a Codex hívási alakja mérve.

**Döntés:** kapjanak-e a subagentek `as-` előtagot (`as-reviewer`, `as-researcher`…)?
- *Miről szól:* ma az általános nevű ágensek ütközhetnek a projekt saját ágenseivel. Az előtag végleg megoldja, de törő változás: a skillek névvel hívják a subagenteket, és a `models.json` kulcsai is változnak.
- *Javaslat:* ebben a körben csak az ütközés-ellenőrzés; az előtag akkor jöjjön, ha valódi ütközést jelent valaki.

---

## B kör: a tervezési fázisok szövege (`list24`, M–L)

**Miért:** ez a legnagyobb haszon a legkisebb költséggel, mert minden ciklus minden tervezési fázisát érinti. Ugyanazokat a sablonokat módosítja (`02`, `03a`, `03b`, `analyzer`), ezért a kérdések és a terv minősége egy körbe való. A C kör is erre épül.

**1. rész — kérdések, amelyekre egy szóval lehet válaszolni**
- **1.1 / 3.4** A spec-, plan-, roadmap- és projekt-beállítási kérdések egységes alakja, a `questions-tasks` mintájára:
  `K01 — <teljes kérdő mondat>? — Miért számít: <egy mondat> · (a) … · (b) … · javaslat: (a), mert …`
  Az `ok` a javaslatot fogadja el, a `mind ok` minden nyitott kérdésre.
- A kérdések **sorrendje hatás szerint**: hatókör > biztonság > viselkedés > technikai részlet.
- **Feltevések, jóváhagyásra:** a spec új `## Feltevések (jóváhagyandó)` szakasza (`FT-NN`). Az apró tétek nem kapnak külön kérdéskört, hanem egyetlen kérdésben, tételesen hagyja jóvá őket a felhasználó. A hallgatás így sem válik feltevéssé.
- A válasz bedolgozásakor ne maradjon elavult, ellentmondó mondat.

**2. rész — a terv minősége és a ciklus vége**
- **3.10** A `<sec:components_behavior>` minden normatív állítása hivatkozik egy `DoD-NN`-re, vagy kimondja, miért nincs; a minőségkapuban és később gépi ellenőrzéssel.
- **1.12** A `03a`-ban egyszerűség- és döntés-tábla (Döntés / Elvetett egyszerűbb alternatíva / Miért nem elég) minden új rétegre, absztrakcióra vagy függőségre.
- **1.13** Terminológiai sodródás mint `analyzer`-pont (`Suggested`).
- A spec-ellenőrzés nyoma a `spec.md` fejlécében (`Kapu:` sor), a `03` mintájára.
- **2.5** `cycle-summary.md` a `07`/`09` végén: DoD-pontok a bizonyíték linkjével, nyitott tételek, „ezt a három fájlt nyisd meg”.

**7/o:** a kérdés-alak, a feltevések és a ciklus-összefoglaló a quick-flow-ban is, a 7/q méretkorláton belül.

**Kész, ha:**
- egy mintaciklus `02`–`03b` fázisában minden kérdésnek van javaslata, és a felhasználó `mind ok`-kal át tud lépni rajtuk;
- a kérdések száma a mintán legalább a felére csökken;
- a ciklus végén egyetlen fájlból kiderül, mi készült el és mi bizonyítja;
- a DoD-hivatkozás nélküli követelményt gépi ellenőrzés jelzi, nem ítélet.

**Döntés a kör elején:** legyen-e **kemény plafon** a kérdések számára fázisonként (pl. 5)?
- *Miről szól:* a spec-kit legfeljebb 5 kérdést tesz fel, a többit maga dönti el. Az ale-spec ma addig kérdez, amíg van nyitott pont, mert inkább kérdez, mint feltételez.
- *Javaslat:* kemény plafon ne legyen, hanem puha: az első körben legfeljebb 5 kérdés, a többi alapérték a Feltevések szakaszba megy jóváhagyásra. A szigor így megmarad, a terhelés csökken.

---

## C kör: fokozatos beállítás és a gépies lépések scriptbe (`list25`, L)

**Miért:**
- Az első benyomás ma egy 20–35 kérdéses interjú, mielőtt a felhasználó egyetlen ciklust látna.
- A ciklusszámot, a branch-nyitást, a git-preflightot és a fázis-záró commitot ma az LLM hajtja végre prózából. Ez lassú, hibázhat, párhuzamos ciklusoknál számütközést okozhat, és ellentmond a keret „script dönt” elvének.
- Mindkét változás a fázisok belépőjét és zárását módosítja (`context-check`, `phase-commit`), ezért egy körbe való.

**1. rész — fokozatos projekt-beállítás**
- **1.2** A `00` egy minimális maggal zár: nyelv, tech stack, git-konvenció, teszt-futtatás. Minden más mező lehet `később`.
- Az első fázis, amelynek szüksége van egy mezőre, maga kérdez rá, a B kör kérdés-alakjával. Például a Sonart a `07` belépője kérdezi meg, a deployt a `03a` `Telepítést érint` mezője vagy a `09`. Ez a fázis írja be a `conventions.md`-be, a meglévő `conventions-change` szabály szerint.
- A `később` érték a kapuk számára olvasható állapot: a kapu nem bukik el rajta, hanem a felelős fázisra mutat.
- Hatókör-őr: a nem konvenció jellegű kérést (pl. „csináld meg a login-végpontot is”) a beállítás nem hajtja végre, hanem a ciklusokra vagy a quick-flow-ra irányítja.

**2. rész — a gépies lépések scriptbe**
- **1.6** `cycle-open.py --next | --create <név>`: a következő szám a helyi és a távoli branchekből, a `specs/` mappából és a roadmapból; a branch a `conventions.md` elnevezése szerint; No-VCS ág; JSON-kimenet; `--dry-run`; a 244 bájtos korlát (2.13).
- `phase-commit.py --phase --cycle`: titok-ellenőrzés, `cycle-status --write`, csak a ciklus mappájának stage-elése, commit, önellenőrzés, végül a `phase-close` kimenete, egyetlen hívásban.
- `git-preflight.py --json`: worktree, HEAD, piszkos fa, push-olatlan commit, felfüggesztett ciklus. A próza ezután csak elágazik a kimenet alapján.
- **1.11** `round-log.py --items-file / --findings-file`: LLM-szöveg ne shell-argumentumban utazzon.
- **3.12** Csendes kihagyás helyett kemény hiba, ha egy script hiányzik.
- **1.10 / 3.11** Windows: a működő Python-parancs futtatással kiválasztva és a skillekbe beégetve (`py -3` is); közös UTF-8 beállítás minden scriptben.

**7/o:** a quick-flow ugyanezeket a scripteket hívja, és ugyanígy olvassa a `később` mezőket.

**Kész, ha:**
- egy üres projekt a `00` után legfeljebb ~8 kérdéssel eljut az első `02`-ig;
- a később bekért mezők a megfelelő fázisban egyszer, egy kérdéssel bekerülnek;
- a `01` és minden fázis-záró commit egyetlen script-hívás, és a skillekben nem marad `git switch -c` vagy kézi `git add` / `git commit` lépéssor.

**Kockázat:** ma több kapu és fázis abból indul ki, hogy a `conventions.md` teljes. A kör specifikációjában fel kell mérni, melyik kapu melyik mezőt olvassa, és melyik fázisnak kell átvennie a kérdést.

---

## D kör: kis feladatok, hibák, ötletek; belépés és dokumentáció (`list26`, L)

**Miért:**
- A pár soros változásnak és a hibabejelentésnek ma nincs igazán könnyű útja, és a beolvasott tartalom (log, Jira-szöveg) védelem nélkül kerül commitba.
- A felhasználói doksi akkor írható meg jól, ha minden, amit leír, már létezik: a könnyű beállítás, a védett frissítés és az új út. Ezért a doksi az utolsó körbe kerül.

**1. rész — kis feladatok, hibák, ötletek**
- **2.1 „Apró” út** a pár soros változáshoz: nincs ciklusmappa, egy jóváhagyás a diffre, gyors ellenőrzések (a `conventions.md` statikus táblája és a gyors tesztek), méret-őr, amely túlnövéskor a quick-flow-ra irányít. A C kör scriptjeire épül.
- **1.7** `shared/untrusted-input.md`: a beolvasott szöveg adat, nem utasítás, a titok kitakarva. A `report-bug`, a `brainstorm` és a `report-alespec-issue` emeli be. **3.9:** titok-ellenőrzés a `report-bug` commitja előtt, a `bugfix-XX/` mappára is.
- **1.8** Ítélet a hibáról kódírás előtt (`valódi hiba` / `elvárt viselkedés` / `duplikátum`, súlyosság, gyanús kódút a `researcher`-rel); a „nem hiba” ítéletnél nincs felfüggesztés. A javítás végén `verified / partial / failed`; reprodukció nélkül nem lehet `verified`.
- **1.9** `as-brainstorm`: a „nem csináljuk” mindig az alternatívák között van; `Ellenérvek` és `Miből látszik a siker` szakasz; `rejected` lezárás.

**2. rész — belépés és dokumentáció**
- **1.4** A README elején „mit akarsz csinálni?” tábla (új funkció, kis változás, még nem tudom, hiba); az előfeltételek listája (Python-minimum, git, bash/pwsh, a platform CLI-je); rövidebb parancstábla.
- **Valódi quick start** egy végigvitt példán: lépésenként a bemásolható parancs, a keletkező fájl és a várható záró üzenet.
- **1.5** `docs/{hu,en}/existing-project.md`: hogyan válassz határolt első ciklust egy élő kódbázison, és mit tegyél a `00` előtt. A `docs-generated/` bootstrapja a **kódból** (ma a roadmapból indul, ami ilyenkor nincs).
- **3.15** A témaoldalak saját számozása, és szójegyzék a belső szabály-azonosítókhoz (vagy helyettük a szabály neve).
- `troubleshooting.md`: tünet → ok → teendő; a forrása a scriptek `exit 2` üzenetei és az eddigi hibajelentések.
- Egy fogalmi oldal: miért SDD, és mit nem állít az ale-spec.

**Kész, ha:**
- egy pár soros változás egy paranccsal és egy jóváhagyással lezárul, ellenőrzéssel;
- egy félreértésből jövő hibajegy nem függeszt fel ciklust;
- egy új felhasználó a README-ből, külső segítség nélkül eljut az első lezárt `02`-ig;
- a meglévő kódbázis útja le van írva és ki van próbálva.

**Döntések a kör elején:**
- **Kell-e új skill a kis változáshoz?**
  - *Miről szól:* a 7/q szerint a quick-flow mérete korlát, és minden új út újabb karbantartás (7/o). A másik lehetőség, hogy a quick-flow kap egy „apró” módot.
  - *Javaslat:* először a mód; új skill csak akkor, ha a mód a méretkorlátot sértené.
- **Legyen-e végigvitt, anonimizált példaciklus a repóban** (a teljes `specs/cycle-NN/` riportokkal, a `docs-generated/` állapotával)?
  - *Miről szól:* ez a legerősebb érv egy új felhasználónak (a spec-kitnek hét nyilvános ilyen projektje van), de drága, és valódi projektből kell anonimizálni.
  - *Javaslat:* a quick start példája ebben a körben készül el; a teljes példaciklus külön kör, ha a demó célja ismert.

---

## Igény szerint: testreszabás és integráció (M–L)

Ezek a spec-kit legerősebb területei, de nálunk csak akkor érik meg, ha egy konkrét csapat vagy cég kéri; igény nélkül többe kerül a karbantartásuk, mint amennyit hoznak. Az A kör fájllistája az előfeltételük.
- **2.2** `.alespec-overrides/`: projekt-szintű kiegészítés skillenként és horgonyonként, csak `append`/`prepend` (a teljes csere eltörné a kapuk szerződését); `--resolve` kimenet; a nyilvántartásban látszik, mit írt felül a projekt.
- **2.4** `.alespec-hooks/phase-closed.sh`: a `phase-close.py` hívja, a `sandbox.sh` kilépőkód-szerződésével. Ezen át megy a Jira-szinkron és a projekt saját lépései (**2.11**, a taskok exportja is).
- **2.6** A párhuzamos implementációs sáv (`PW1`) kapcsolható projekt-beállításként.
- **2.7** `generic` platform a nem támogatott ágensekhez.
- **2.8** Natív ágens-hook a `.alespec-secrets/` olvasási tiltására a nem-Claude platformokon (platformonként mérve, hogy tényleg blokkol-e).
- **2.9** Szakterületi követelmény-checklist; **2.10** fej nélküli lánc-futtatás a `05–08` szakaszra.

**Döntés:** van-e ma olyan csapat vagy projekt, amelynek ezek közül bármelyik kell (pl. Jira-szinkron, céges spec-szakasz)? Ha nincs, ez vár.

---

## Kívül marad

- Amit az összesítő 6. szakasza „nem érdemes átvenni” alá sorol: opcionális teszt, jóváhagyás nélküli fázisváltás, katalógusok, workflow-motor, letöltés-biztonság, MCP-szerver, hármas scriptkészlet.
- A keret saját fejlesztését érintő leletek (az összesítő melléklete): egységtesztek, CI, kiadás. Ezek nem a használatot javítják, ezért külön döntés alá tartoznak. Kivétel a két telepítő-hiba, mert az a felhasználót éri.
