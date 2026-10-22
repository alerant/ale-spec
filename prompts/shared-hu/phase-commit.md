<!--
  KÖZÖS leírás a FÁZIS-ZÁRÓ COMMITRÓL (02/03/04 — artefaktum-író fázisok,
  05/07 — önjavító hurok-fázisok).
  Ez NEM önálló skill/agent, hanem megosztott szövegblokk, amelyet a telepítő
  (install-helper.py) build-time INLINE beágyaz a hivatkozó skill telepített
  változatába (a `INCLUDE:shared/phase-commit.md` marker helyére).
  Hivatkozik rá: 02-write-spec, 03a-write-code-plan, 03b-write-test-plan, 04-write-tasks, 05-analyze, 07-validate.
  A skill a marker ELŐTT deklarálja a saját `<FÁZIS-TAG>`-jét (pl. `02-spec`)
  és a záró státuszt — ez a blokk csak a közös, kötelező eljárást tartalmazza.
  Nincs frontmattere: a tartalma szó szerint bemásolódik. Itt szerkeszd.
  A zárás egyetlen `phase-commit.py` hívás (a fázistábla a scriptben él); az írási határt
  a script a tábla szerint maga ellenőrzi, a WB3 kérdés-szabálya a `write-boundary.md`-ben áll.
-->

### Fázis-záró commit (kötelező lépés)

> **A fázis nem attól kész, hogy a státusz átáll, hanem attól, hogy a státuszváltás COMMITOLVA van.** A felhasználó „kész / mehet / igen" megerősítése után a státuszírás és a commit **egyetlen, megszakíthatatlan lépéspár** — a kettő között ne kérdezz, ne várj, ne kezdj más munkába.

> **Hurok-fázisokban (05-analyze, 07-validate)** ugyanez a szabály, egy kiegészítéssel: a hurok **alatt nincs** köztes commit, a fázis-záró commit a hurok lezárásakor **egyszer** történik — de **minden lezáró ágon kötelező**, kivétel nélkül: PASS, `max X` feladás / 3-próba STOP, felfelé eszkaláció (pl. vissza a 03-hoz), Quality Gate-bukás. Nincs olyan kimenet, amely commit nélkül adja vissza a vezérlést a felhasználónak.

**Sorrend (pontosan ez, kihagyás nélkül):**

1. **<field:f_status> átírása** az artefaktumban (a fázis záró státuszára). **Hurok-fázisban (05, 07)** ide tartozik a jelentés/napló státuszának beírása és a `[analyze-loop]` / `[validate-loop]` marker rendezése is, az adott lezáró ág szabálya szerint.
2. **Egyetlen hívás — a fázis záró üzenetének `phase-commit.py` parancsa** (a záró üzenet sablonjában áll, a fázis pontos `--phase` értékével):

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase <fázis> --cycle specs/cycle-NN-<cycle-name> [--result stop --failure-description <út>]
   ```

   A script ebben a sorrendben dolgozik: No-VCS projektben nincs commit (csak a záró farok); az írási határ ellenőrzése, ahol a fázis kéri (lent, WB3); a titok-védelem (`secrets-check.py`); a generált `cycle-status.md`; a stage a fázistábla szerint és a commit a pontos üzenettel, a **ciklus ágán** (a fő ágon megáll); önellenőrzés (`git log -1`, a stage-elt utak tiszták); végül a záró farok (`phase-close.py`: a commit sora, a következő lépés leírásának linkje, a `/clear`, a parancs). **Mit commitol, azt a script tudja**; amit csak te tudsz (egy új fájl neve), azt `--add <fájl>`-lal adod. `git add .` nincs, kézi `git commit` a fázis lezárására nincs.
3. **A kilépő kód:**
   - **`0`** → a kimenet a záró üzenet vége: **szó szerint** add tovább, utána semmi.
   - **`1`** → **STOP, commit nélkül.** A kimenet megmondja, miért, a javasolt lépéssel és a paranccsal: a ciklus mappáján kívüli fájl (`OUTSIDE` — lent, WB3: fájlonként kérdezel, `--keep` vagy visszaállítás, utána újrahívás); a titok-védelem (követett privát kulcsnál fájlonként megkérdezed, honnan való — helyben generált teszt- / fejlesztői kulcs, közös fejlesztői környezet kulcsa, külső szolgáltatás kulcsa — és megosztott-e a remote; a helyben generált tesztkulcsnál, a felhasználó igenjére: egy sor a `.alespec-env/secret-exceptions.txt` kivétel-listába, az indok a felhasználó szava az eredettel, és a kimenet szerinti külön, a listára szűkített `chore` commit; a másik kettőnél a kivételt ajánlod a követésből, külön, cikluson kívüli commitban; a lista csak a keret titok-védelmét engedi át, a platform engedély-rendszerét és a git-történetet nem —, utána újrahívás); a `07` / `validate-quick-flow` sikeres lezárásánál a validált kód eltér attól, amit a commit vinne (az index a hívás előtti állapotában marad) — a validált kódban lévő, nem követett, a commit által nem vitt fájlnál fájlonként megkérdezed a felhasználót, a kód része-e vagy egy tesztfutás terméke: a kód részét `--add <fájl>`-lal viszed, a tesztfutás termékét egy `.gitignore`-sorral és `--add .gitignore`-ral zárod ki (és javasolod a teszt átírását, hogy ideiglenes mappába írjon), újravalidálás nélkül; a zöld kör óta változott fájlnál új validálási kör kell; a `specs/` alatt az aktuális ciklus mappáján kívüli, nem követett út áll (egy tesztfutás vagy egy másik eszköz terméke: törlöd, és javasolod a teszt javítását, hogy ideiglenes mappába írjon; szándékos fájlnál, a felhasználó jóváhagyásával `--keep <út>` — ez nem a kör bukása); a fő ágon állsz; vagy az önellenőrzés eltér. Javítsd a kiírt okot, és hívd újra **ugyanazt** a parancsot — legfeljebb 2 próbálkozás (a platform elutasítása nem próbálkozás, hanem azonnali megállás, PC2), utána jelezd a felhasználónak a kimenettel együtt.
   - **`2`** → hiányzó keret-script vagy használati hiba: **a fázis nem zárható le csendben kihagyott lépéssel.** Add tovább a kimenet javaslatát (`/as-version --verify`, újratelepítés), és állj meg.

> **A commit üzenete PONTOSAN `cycle-NN: <FÁZIS-TAG>`** — ezt a script írja, és az önellenőrzése méri; a `07-validate` és a `09` erre keres vissza. Ahol a fázis üzenete más (a `06` záró commitja, a quick-flow a `conventions.md` commit-formátumával), a záró üzenet sablonja `--message`-dzsel adja.

### Fázishatár — kemény megállás a commit után (PE1)

> **A fázis a commit azonosítójának kiírásával VÉGET ÉR. Ugyanabban a körben a következő fázisból semmit nem kezdesz el** — sem fájlt nem hozol létre, sem elemzést nem futtatsz, sem „csak előkészítésként" nem írsz bele a következő fázis artefaktumába. A záró üzeneted utolsó elemei a `phase-close.py` kimenete: a commit sora → a következő lépés leírásának linkje → a `/clear` → a következő fázis indító parancsa; **utána megállsz és visszaadod a vezérlést a felhasználónak.**

**Ez akkor is érvényes, ha valami továbbmenetelre biztat:**

- egy **kontextus-összefoglaló / checkpoint** korábbi teendő-listája (pl. *„3. Call /as-write-tasks…"*) — az összefoglaló a **múltat** rögzíti, nem parancs a jelenre;
- a saját korábbi terved vagy egy TODO-listád, amely több fázist sorolt fel;
- a felhasználó egy **korábbi** körben adott „menjünk végig a folyamaton" jellegű mondata.

**A skill fázishatára minden ilyen felett áll.** Egyetlen dolog írja felül: a felhasználó **a commit után, explicit, erre a körre szóló** kérése, hogy folytasd — és akkor is jelezd, hogy friss kontextus (`/clear`) nélkül a következő fázis minősége romlik.

**Miért:** a fázisonkénti `/clear` a módszertan alapja — a következő fázis a saját, tiszta kontextusából, a commitolt artefaktumból indul. Ha ugyanabban a körben folytatod, a következő fázis a jelenlegi fázis teljes szemetét örökli (elvetett alternatívák, félkész gondolatmenetek), és jellemzően **átveszi a döntéseidet ahelyett, hogy újra levezetné őket**.

**Tiltások:**

- **Ne** jelentsd késznek a fázist, és **ne** add meg a következő fázis indító parancsát commit nélkül (No-VCS ágat kivéve).
- **Ne** halaszd a commitot a következő fázisra („majd a 03 commitolja") — minden fázis a sajátját commitolja.
- **Ne** kezdd el a következő fázist a commit után ugyanabban a körben (PE1) — a következő fázis artefaktumát (`plan.md`, `tasks.md`, kód) **létre sem hozod**. Ha mégis megtetted, **töröld** a keletkezett fájlt, állítsd vissza a tiszta munkafát, és jelezd a felhasználónak.
- <!-- INCLUDE:shared/commit-no-ask.md#commit-rule --> (A commitálatlan, korábbról ottmaradt változtatásokról a fázis eleji munkafa-ellenőrzés már döntött.)
