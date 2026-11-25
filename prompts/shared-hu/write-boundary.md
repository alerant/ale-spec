<!-- Forrás-jegyzet: a tervezési fázisok ÍRÁSI HATÁRA — a ciklus mappáján kívül semmi
     (WB1), a fájl-módosítási kérés fordítása a tervbe (WB2), és a határ gépi
     ellenőrzése a fázis-záró commit előtt (WB3). Horgonyonként emelik be:
     a `02`, `03a`, `03b`, `04` a `#wb-rule` és a `#wb-request` horgonyt a fázis
     scope-szabályai mellé, a `#wb-check` horgonyt közvetlenül a fázis-záró commit
     blokkja elé; az `as-spec-fixer`, `as-plan-fixer`, `as-tasks-fixer` csak a `#wb-rule`
     horgonyt (a `05` hurka a fixerek után maga futtatja a scriptet).
     A scriptet ez a blokk hívja, nem a közös `phase-commit.md`: azt a `07` és a
     `manual-test-plan` is beemeli, ahol a `06` kódcommitjai miatt hamis STOP lenne.
     A user-facing mondatok a `lang/write-boundary.md` horgonyaiban élnek.
     Egy helyen szerkeszd. -->
<!-- ANCHOR:wb-rule -->
### Írási határ: a ciklus mappáján kívül semmi (WB1)

> **🔴 A tervezési fázis kizárólag a ciklus mappáján belül ír** (`specs/cycle-NN-<cycle-name>/`). A mappán kívül **semmit** nem hozol létre, nem módosítasz és nem törölsz: forrást, konfigurációt, template-et, scriptet, `conventions.md`-t, `specs/test-conventions.md`-t, `docs-generated/`-et, roadmapot, más ciklus mappáját — **akkor sem, ha a felhasználó kifejezetten kéri.** A tervezés dolga, hogy a változás a tervbe kerüljön; a végrehajtás a `06` dolga.

- **Az egyetlen kivétel a `02`-é (a fix-módjában, az `as-spec-fixer`-ben is):** a spec ideiglenes szerkezeteinek `TMP-NN` kivezetési sorát a `specs/roadmap.md` `## <sec:roadmap_removal_items>` táblájába veszi fel (ha a tábla még nincs, a vázával együtt) — csak a saját ciklusa sorát. A roadmap más része a `02`-nek is tiltott, a többi tervezési fázisnak az egész — **egy kivétellel, minden fázisnak:** a későbbi ciklusnak szóló tétel hozzáfűzése a célciklus `<sec:roadmap_input_from_prev>` alszakaszába vagy a `<sec:roadmap_input_future>` szakaszba (IP1, 5. szabály); a meglévő szöveghez ott sem nyúlsz.
- **A konvenció-kérés kivétele:** ha a felhasználó a `conventions.md` olyan változását kéri, amely nem a ciklus része, hanem projekt-konvenció, és a kérés több szakaszt érint vagy több soros, a kérést a gitignore-olt `.alespec-requests/conventions-NN.md` kérés-fájlba írod (a következő szabad sorszámmal), és a `/as-project-setup kérés: <fájl>` parancsot adod — a `conventions.md`-hez nem nyúlsz. A mappa nem követett, az írási határ nem látja.
- **A titok-védelem kivétele:** ha a fázis-záró hívás egy követett (vagy commitra stage-elt) privát kulcson megáll, **kulcsonként** megkérdezed, honnan való — (a) helyben generált teszt- / fejlesztői kulcs, (b) egy közös fejlesztői környezet kulcsa, (c) egy külső szolgáltatás kulcsa —, és megnevezed, hová jutna (a `git remote -v` alapján: megosztott-e a remote). (b)-nél és (c)-nél a követésből való kivételt ajánlod (a fájl ki a commitból, be a `.gitignore`-ba), és csak a felhasználó kifejezett, ismételt igenjére írsz a listára. A `.alespec-env/secret-exceptions.txt` kivétel-listába egy új sort írsz (`<útvonal> # <eredet>: <a felhasználó indoka>` — a felhasználó szavaival, nem a te fogalmazásodban), és a kimenet szerinti külön, a listára szűkített `chore` commitban commitolod — csak a felhasználó igenje után, és a listán mást nem változtatsz. **A lista csak a keret titok-védelmét engedi át** — a platform engedély-rendszerét, a szerver push-védelmét és a git-történetet nem: egy valódi kulcs a történetben marad.
- **Javító ágensként** (az analyze hurkában) ugyanez a határ: ha egy tétel javításához a mappán kívüli fájl módosítása kellene, a fájlhoz nem nyúlsz — a változást a saját dokumentumodba írod (a fázis szabálya szerint, lásd lent: WB2), és az összefoglalóban megnevezed a fájlt.
- **Miért ilyen szigorú:** a fázis-záró commit csak a ciklus mappáját commitolja. Egy mappán kívül átírt fájl commitolatlanul a munkafában marad, senki nem szól, és később egy implementációs task commitjába keveredik — a változásról pedig se terv, se task, se teszt nem tud.

<!-- ANCHOR:wb-request -->
### Ha a felhasználó tervezés közben egy fájl módosítását kéri (WB2)

Egy „írjuk át a template-et is", „az OpenShift-konfigban is legyen debug" jellegű kérés tervezés közben **specifikációs kérés**: a tervbe kerül, nem a fájlba. **A saját dokumentumodba írod**, a konkrét tartalommal (mit, melyik fájlban, mire):

| Fázis | Hová kerül a kérés |
|---|---|
| `02` | viselkedésként vagy elfogadási feltételként a `spec.md`-be, ha a kérés a rendszer viselkedését változtatja; ha csak technikai részlet, a `plan-input-from-prev.md`-be (IP1) |
| `03a` | egy `[P-…]` bejegyzésként a `<sec:planned_changes>` szekcióba, a kötelező `**<field:f_purpose>:**` sorral |
| `03b` | teszt-artefaktumnál (tesztfájl, fixture, mock, seed-adat) egy `[P-…]` bejegyzésként a `<sec:planned_changes>` szekcióba; más fájlnál ez a kód-terv dolga — mondd ki, és küldd vissza a `03a`-nak (`plan-input-from-next.md`, a visszaküldés szabálya) |
| `04` | taskként a `tasks.md`-be, ha a terv már tartalmazza (`[P-…]`); ha nem, ez a terv hiánya — mondd ki, és küldd vissza a `03a`-nak (`plan-input-from-next.md`, a visszaküldés szabálya) |

A válaszodban mondd ki, mit tettél — ezzel a mondattal, a helyőrzőket kitöltve:

<!-- INCLUDE:lang/write-boundary.md#WB2-tervbe-irtam -->

**Ha nem egyértelmű, hogy a kérés a ciklus része-e** (lehet, hogy egy későbbi ciklusé, vagy a felhasználó csak gondolkodik), ne dönts helyette: kérdezz rá, egyetlen kérdésben. Ha egy későbbi ciklusé, a roadmapba kerül, csak hozzáfűzéssel (IP1 5. szabálya); ha a következő ciklusnak szóló, részletgazdag tétel, a saját ciklusod `spec-input-for-upcoming.md`-jébe, a roadmapba egysoros mutatóval (IP1 8. szabálya).

**Ha a kérés a `conventions.md`-t érinti** (egy kapu-beállítás, a kódelemző küszöbe, egy teszt-parancs), előbb egy kérdéssel eldönteted az útját: <!-- INCLUDE:lang/conventions-redirect.md#ket-ut-kerdes --> **A ciklus része** → a fenti tábla szerint a tervbe kerül (a `conventions.md` frissítése a ciklus része: a terv rögzíti, a `06` hajtja végre), a WB2 mondatával. **Projekt-konvenció** → a tervbe nem írod, a `conventions.md`-hez nem nyúlsz, és a válaszodban ez áll: <!-- INCLUDE:lang/conventions-redirect.md#parancs --> A hosszú kérés fájlját a WB1 kivétele szerint írod.

<!-- ANCHOR:wb-check -->
### Az írási határ ellenőrzése — a fázis-záró commit része (WB3)

Az írási határt a fázis-záró hívás (`phase-commit.py`, a záró üzenet sablonjában) **a commit előtt maga ellenőrzi** (`write-scope-check.py`; No-VCS ágon kimarad): a munkafa commitolatlan változásait és a ciklus ágának saját commitjait nézi az előző fázis-záró commit óta (a fő branch behozott commitjait nem), és minden olyan útvonalat listáz, amely a ciklus mappáján kívül esik, és nem a fázis megengedett kivétele.

Ha talál ilyet, a hívás **`exit 1`-gyel, commit nélkül** áll meg, a fájllistával (`VERDICT: OUTSIDE`) és az `Alap:` sorral. A munkafában a felhasználó saját munkája is lehet, ezért **semmit nem állítasz vissza magadtól.** A listázott fájlokról egyenként kérdezz, ezzel a kérdéssel:

  <!-- INCLUDE:lang/write-boundary.md#WB3-fajl-kerdes -->

- **A felhasználó saját módosítása** → a fájl marad, ahogy van; a következő hívásban add meg `--keep <fájl>`-lal. A fázis-záró commit **nem** viszi.
- **A tiéd (az ágensé)** → hozd vissza a fájlt az `Alap:` sorban álló commit állapotára (`git checkout <alap> -- <fájl>`; ha ott még nem létezett, töröld), és ha a kérés a tervbe tartozik, írd be a WB2 szerint. Ha a visszaállított fájl korábban egy saját commitodban változott, add meg `--add <fájl>`-lal, hogy a commit a visszaállítást is vigye.
- Ha minden fájl eldőlt, hívd újra ugyanazt a `phase-commit.py` parancsot (a `--keep` / `--add` kiegészítéssel). Ha a hívás `exit 2`-t ad (nincs git, rossz mappa, a fő branch nem oldható fel), írd ki a hibát a felhasználónak, és kérdezd meg, hogyan folytassátok; csendben ne lépj át rajta.
