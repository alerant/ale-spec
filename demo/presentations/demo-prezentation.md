# Alerant Agentic SDLC bemutatósorozat — a négy alkalom

> **A fájl célja:** ebből a vázlatból készül a pptx. Az első (0.) dia a roadmap, utána alkalmanként egy dia következik.
> Diánként rögzített mezők: **Címke** (kis, nagybetűs felirat a cím fölött), **Cím**, **Alcím**,
> **Tartalom** (blokkokra bontva, ahogy a dián elrendezve megjelenik), **Vizuális elem**
> (ábra- vagy elrendezési javaslat) és **Előadói jegyzet** (a pptx notes mezőjébe kerül).
> A diákat `---` választja el. A stílus az `SDD-general.pptx`-hez igazodik: címke + cím + egysoros
> alcím, alatta számozott vagy oszlopos blokkok.

---

## 0. dia — Roadmap: a négy állomás

**Címke:** ROADMAP

**Cím:** Alerant Agentic SDLC bemutatósorozat

**Alcím:** Négy állomás a stratégiától a vállalati szállítási láncig: minden alkalom az előzőre épül

**Tartalom:**

- **Doboz 1 — Stratégia:** az autonóm, agentic enterprise és a szervezeti átalakulás
- **Doboz 2 — Elmélet és architektúra:** az SDD és az ale-spec felépítése, ábrákkal
- **Doboz 3 — Hands-on demo I.:** alapműveletek egy demóalkalmazáson, lokálisan, PR nélkül
- **Doboz 4 — Hands-on demo II.:** CI/CD, PR, review, dev-teszt, hibajavítás, párhuzamos ciklusok

**Vizuális elem:** négy azonos szélességű, lekerekített doboz egymás alatt, középre igazítva.
A dobozokat lefelé mutató nyilak kötik össze (1 → 2 → 3 → 4). Mindegyik doboz bal szélén
nagy sorszám (1–4), mellette a félkövér állomásnév és alatta egysoros leírás. A színek
fentről lefelé fokozatosan sötétednek, hogy látsszon a haladás iránya. A dobozokba csak a
fenti rövid szöveg kerül, a részletek a következő négy dián vannak.

**Előadói jegyzet:**
Ez a dia a sorozat térképe. Minden alkalom elején és végén érdemes visszahozni, és
megmutatni, hol tartunk. Az első két alkalom a „miért” és a „hogyan épül fel” kérdésre
felel, a második kettő gyakorlati: előbb egyetlen fejlesztő gépén, aztán a vállalati
szállítási láncban.

---

## 1. dia — Első alkalom: az autonóm, agentic enterprise

**Címke:** 1. ALKALOM · STRATÉGIA

**Cím:** Az AI-agent alapú fejlesztés a nagyvállalatnál

**Alcím:** Nem eszközcsere, hanem módszertanváltás és szervezeti átalakulás

**Tartalom:**

- **Blokk 1 — Kiindulás és döntési helyzet**
  - Az AI ma nem része a fejlesztési és tesztelési folyamatnak
  - AI-asszisztált fejlesztés vagy specifikáció-vezérelt, agentic modell?
  - Ha csak a kódolás gyorsul, az igényoldal és a tesztelés lesz a szűk keresztmetszet
- **Blokk 2 — Spec-Driven Development dióhéjban**
  - A jóváhagyott, verziózott specifikáció vezérli a teljes életciklust
  - SPECIFY → PLAN → TASKS → IMPLEMENT → VERIFY → LEARN
  - A specifikáció emberi tevékenység marad
- **Blokk 3 — Szervezeti oldal**
  - Squad-szerepek az SDD célállapotában (elemző, tervező, Technical Owner)
  - A Technical Owner vezérli az SDD-hurkot: spec, prioritás, review, kiadás
  - Irányítás, AI governance, kompetencia — egymásra épülő képességek
- **Blokk 4 — Bizalom és megfelelőség**
  - Zárt, auditálható ciklus: igény → spec → agent → CI/CD → riport
  - Beépített kontrollok: adatosztályozás, DLP, legkisebb jogosultság
  - MNB-megfelelőség: a tooling (coding agent · AI gateway · LLM) is ezen múlik
- **Lábléc:** Forrás: `SDD-general.pptx` (18 dia)

**Vizuális elem:** négy oszlopos kártya a négy blokkal; alattuk vékony sáv a bevezetési
ütemmel: *Alapozás → Pilot → Platform → Skálázás*, fázisonként GO / NO-GO ponttal.

**Előadói jegyzet:**
Az első alkalom a döntéshozóknak szól, nem a fejlesztőknek. A teljes anyag az
`SDD-general.pptx`-ben van; ez a dia a sorozatban csak a helyét mutatja. A fő üzenet: a
sebességet nem az AI-eszköz adja, hanem az, hogy a folyamat, a szerepek és a kontrollok
alkalmazkodnak hozzá. A következő alkalmakon ezt az elvet egy konkrét keretrendszeren, az
ale-specen mutatjuk meg.

---

## 2. dia — Második alkalom: az SDD és az ale-spec felépítése

**Címke:** 2. ALKALOM · ELMÉLET ÉS ARCHITEKTÚRA

**Cím:** Ale-spec: az Alerant SDD-megoldás bemutatása

**Alcím:** A specifikáció a forrás, nem a melléktermék — és a verdiktet script mondja ki, nem a modell

**Tartalom:**

- **Blokk 1 — Az SDD elmélete**
  - A terv, a feladatlista, a teszt és a kód a specifikációból vezethető le
  - A munka önállóan tesztelhető ciklusokra bomlik
  - Egy ciklus végén production-ready egység áll, nem prototípus
- **Blokk 2 — A folyamat: 0–9. fázis**
  - 0 projekt setup · 1 ciklusok (roadmap) · 2 specifikáció
  - 3a kód-terv + 3b teszt-terv · 4 feladatlista · 5 konzisztencia-elemzés
  - 6 implementáció · 7 validálás és kódreview · 8 dokumentáció-szinkron · 9 merge
- **Blokk 3 — Ami miatt más**
  - Multi-ágens felállás: aki diagnosztizál, az nem javít
  - Önjavító hurkok az 5. és a 7. fázisban
  - Test-first: a tesztterv az implementáció előtt készül
  - Determinisztikus kapuk: a PASS/FAIL scriptből jön
  - Élő, as-built dokumentáció minden ciklusban (`docs-generated/`)
- **Blokk 4 — Két üzemmód, egy határvonal**
  - Izolált SDD: minden a fejlesztő gépén fut
  - Központosított SDD: a PR feladása után CI/CD végzi a review-t és a merge-et
  - A határvonal egyetlen pont: a PR feladása
- **Lábléc:** Végigjárt dokumentáció: `README-HU.md` · `docs/hu/alespec-sdlc.md` ·
  `full-flow.md` · `process-diagram.md` · `self-healing-loops.md` · `quality-gates.md` ·
  `skills-and-agents.md` · `model-selection.md`

**Vizuális elem:** a dia közepén a fázisfolyamat (a `README-HU.md` 4. fejezetének ábrája
egyszerűsítve): vízszintes lánc 0-tól 9-ig, két visszacsatoló nyíllal
(*5 → 2: eltérés esetén önjavító hurok*, *7 → 6: hiba vagy review-finding esetén önjavító hurok*).
A 9. fázisnál kétfelé ágazik: *izolált SDD* és *PR → CI/CD*. Mellette kis ábra a
szerepkörökről: **diagnoszta** (csak olvas) → **végrehajtó** (futtat) → **javító** (célzottan
javít) → **script-kapu** (PASS/FAIL).

**Előadói jegyzet:**
Ezen az alkalmon végigmegyünk az ale-spec dokumentációján, és minden fontos részhez a
dokumentációban szereplő mermaid ábrát vetítjük. Javasolt sorrend: (1) a fő elv és a ciklus
fogalma, (2) a teljes folyamatábra, (3) a skillek és ágensek szereposztása, (4) az önjavító
hurkok, (5) a minőségi kapuk és a bizonyíték fogalma, (6) a két üzemmód, (7) a modell- és
effort-választás: olcsóbb modellek, determinisztikus védőhálóval. Itt még nincs élő demo, az
alkalom célja, hogy a következő két gyakorlati alkalom előtt mindenki értse a logikát.

---

## 3. dia — Harmadik alkalom: első hands-on demo, az alapműveletek

**Címke:** 3. ALKALOM · HANDS-ON DEMO I.

**Cím:** Az ale-spec alapjai egy demóalkalmazáson

**Alcím:** Telepítéstől két lezárt ciklusig, izolált SDD-ben: CI/CD-integráció és PR feladás nélkül

**Tartalom:**

- **Lépés 1 — Telepítés**
  - `./install.sh` — platform, prompt-nyelv és projekt-nyelv kiválasztása
  - Mi kerül a célprojektbe: skillek, ágensek, scriptek
- **Lépés 2 — Projekt-inicializálás**
  - `/as-init-project` → `conventions.md` (tech stack, minőségi kapuk, branching)
- **Lépés 3 — Roadmap**
  - `/as-add-cycles` → `specs/roadmap.md`, ciklusvágás, függőségek
  - Opcionálisan saját szavas input: `cycle-design-input.md`
- **Lépés 4 — Két ciklus végig, lokálisan**
  - `/as-write-spec` → `/as-write-code-plan` → `/as-write-test-plan` → `/as-write-tasks`
  - `/as-analyze` → `/as-implement` → `/as-validate` → `/as-doc-sync`
  - `/as-review-and-merge` — lezárás egy lépésben, PR nélkül
  - Haladás követése: `/as-cycle-status`
- **Lépés 5 — Az artefaktumok részletesen**
  - `spec.md` (DoD-pontok bizonyítékkal) · `plan.md` (környezeti koordináták, gépi futtatási tábla, teszt-forgatókönyvek) · `tasks.md` (`[RED]`/`[GREEN]`/`[CHECK]`)
  - `analyze/analyze-report.md` · `test-report/validation-report.md` · `test-report/code-review.md`
  - `docs-generated/` — az as-built rendszerdokumentáció

**Vizuális elem:** bal oldalon függőleges lépéslista (1–5) parancsikonokkal; jobb oldalon
egy ciklusmappa fa-nézete (`specs/cycle-01-<név>/` a fő fájlokkal), színnel jelölve, melyik
fázis írta az adott fájlt. Alul kis sáv: *1. ciklus → 2. ciklus*, a második ciklusban már
látszik, ahogy a `docs-generated/` és a roadmap a korábbi ciklusra épül.

**Előadói jegyzet:**
A demóalkalmazás szándékosan egyszerű, hogy a figyelem a folyamaton maradjon, ne a
domainen. Az első ciklusnál minden fázis után megállunk, megnyitjuk a keletkezett fájlt, és
megmutatjuk, mit tartalmaz és melyik kapu ellenőrzi. A második ciklus már gyorsabb, ott azt
emeljük ki, hogyan épít a korábbi ciklus eredményére (élő dokumentáció, teszt-regiszter,
roadmap-státusz). Érdemes legalább egy önjavító kört élőben megmutatni: például egy
`analyze` eltérést, vagy egy bukó tesztet a `validate` hurokban, amit a javító ágens rendbe
tesz. Vállalati elemek ezen az alkalmon még nincsenek: nincs PR, nincs CI.

---

## 4. dia — Negyedik alkalom: hands-on demo nagyvállalati környezetben

**Címke:** 4. ALKALOM · HANDS-ON DEMO II.

**Cím:** Az ale-spec a vállalati szállítási láncban

**Alcím:** Központosított SDD: PR, CI/CD, review, dev-tesztelés, hibajavítás és párhuzamos ciklusok

**Tartalom:**

- **Blokk 1 — CI/CD-be illesztés**
  - A `.ci/` belépők és a pipeline-minták
  - Szolgáltatói beállítások (branch policy) és titkok kezelése környezeti változóban
  - Értesítés Slacken vagy Teamsen: csak bukásnál és emberi döntésnél
- **Blokk 2 — PR feladás és kezelés**
  - `/as-create-pr` → `/as-review` → `/as-merge`
  - A CI-ben gépi kódreview, merge és merge utáni tesztkör
  - A bizonyíték a verziókezelőbe kerül, commitolva
- **Blokk 3 — Kódreview és dev-tesztelés**
  - A lokális (7. fázis) és a CI-beli review szerepe
  - Dev deploy és dev-teszt a projekt saját CI/CD-jében, a kereten kívül
  - Kézi tesztterv: `/as-manual-test-plan`; teszt-menedzsment rendszer (pl. TestDino)
- **Blokk 4 — Hibajavítás és párhuzamosság**
  - `/as-report-bug`: a hiba a futó ciklus része, vagy külön hibajavító ciklus lesz
  - Felfüggesztett ciklus visszaszinkronizálása: `/as-synchronize-cycle`
  - Párhuzamos ciklusok git worktree-kben, verzió-léptetés és roll-forward

**Vizuális elem:** háromsávos folyamatábra (a `docs/hu/centralized-ci.md` 2. fejezete
alapján): **💻 Fejlesztő gépe** (0–9a fázis) → `PR` → **⚙️ CI/CD** (9b review, 9c merge +
merge utáni tesztek) → **Dev deploy + dev-teszt**. Visszafelé szaggatott nyíl:
*hiba → javító kör*, és egy leágazás: *Slack / Teams értesítés*. A dia jobb szélén kis
betét két párhuzamos worktree-vel és egy közbeékelt `bugfix` ciklussal.

**Előadói jegyzet:**
Ez az alkalom a nagyvállalati működésről szól: ugyanaz a ciklus, mint a 3. alkalmon, de a
PR feladásától gépi lánc veszi át. Javasolt menet: (1) a CI beállítása a demó repón, (2) egy
ciklus lezárása PR-rel, a CI-futás és a review-riport megmutatása, (3) dev-teszt és egy
élőben bejelentett hiba, `/as-report-bug`-gal, (4) a hibajavító ciklus és a felfüggesztett
ciklus visszaszinkronizálása, (5) két ciklus párhuzamosan, külön worktree-ben. Hangsúlyozzuk:
a határvonal egyetlen pont, a PR feladása, előtte minden lépés azonos a lokális úttal. Ha
nincs elérhető CI, a `ci-run-review-merge.sh --local` ugyanazt a kört a fejlesztő gépéről
futtatja, egy nyitott PR-rel.
