<!-- Forrás-jegyzet: a 06-implement skill Fix-mód szekciója, kiemelve, hogy az
     implement-fixer és a review-fixer subagent prompt build-time beemelhesse
     (BD14/b). Így a fixereknek NEM kell beolvasniuk a teljes
     06-implement.md-t — ami a célprojektben nem is létező útvonal volna.
     Egy helyen szerkeszd. -->
## Fix-mód (a 07 önjavító hurkának belépője)

> **Mikor aktív:** ezt a szekciót a `07-validate` önjavító hurka indítja egy javító subagenten keresztül — **nem** a normál implementáció. Két wrapper van, azonos mechanikával, **ugyanabból a munkalistából**, csak a tételek fajtája más:
> - **teszt-, statikus, Sonar- és DoD-hiba:** az `implement-fixer` subagent;
> - **kódreview-tétel és a tesztek átnézésének tétele:** a `review-fixer` subagent (a bukott kör review-ja, `round-NN/code-review.md`, illetve a tesztek átnézése, `round-NN/test-review.md`);
> - **egy jóváhagyott, beépített drift taskjai** (a `tasks.md` `## drift-NN` szekciója, a `07` drift-menete után): az `implement-fixer` subagent — munkalista helyett a drift-szekció a bemenet.
>
> A munkalista a bukott kör mappájában él: `test-report/<mappa>/round-NN/validate-task.md` (a `<mappa>` `validate`, a PR körében `pr-validate` — a hívó megadja a teljes útvonalat). Mindkét esetben egy **konkrét hibalista** célzott javítása a feladat, nem a teljes ciklus újra-implementálása.
> **Skill-beolvasás nem kell:** a fix-módhoz szükséges összes szabály ebben a promptban van. **Fix-módban ne olvasd be a teljes fázis-skillt** (`06-implement`): felesleges, a célprojektben nincs is ilyen útvonal, és a teljes fázis újrafuttatására csábít, holott a feladat egy szűk, célzott javítás.

A fix-mód egy **szűkített belépő:** a munkalista tételeit javítod célzottan, **nem implementálod újra a ciklust** (2.2). (Ellenkező esetben egy olcsóbb LLM hajlamos elölről kezdeni a fázist — ez tilos.) A 06 normál végrehajtási és minőségi szabályai (az ellenőrzés zöldre futtatása, kódkomment-frissítés, deep module) a javított részekre továbbra is érvényesek — **beleértve a futásnaplót is**: a fix-módban futtatott ellenőrzéseket a **kör mappájának** `check-log.md`-jébe vezeted (ugyanaz a sablon, mint a `test-report/implement/check-log.md`-é; a `Task` oszlopban a tétel azonosítója, a **<field:f_mode>** oszlopban `validate-loop`). Így a javító körök ellenőrzései is nyomot hagynak, és a hurok utólag rekonstruálható.

> **🔴 Amit a fix-módban írhatsz — és amit nem (az írás-hatókör kapu méri).** Írhatod: a ciklus **kódját és tesztjeit**, és a bukott kör **saját mappájában** a munkalista pipáit, az `Állapot` sorát és a `check-log.md`-t. **Nem írhatod:** a `spec.md`-t, a terv fájlját (`plan.md` / `spec-plan.md`), a **`tasks.md`-t** (a ciklus szerződése — a javítás nem kerül bele; kivétel a rád bízott `## drift-NN` szekció taskjainak pipája), a ciklus mappájában bármi mást (más kör mappája, a validálási riport, a számláló, a review-k), más ciklus mappáját, a `conventions.md`-t, a `specs/test-conventions.md`-t, a `.ci/`-t, a pipeline-fájlokat és a `VERSION`-t. Az orchestrátor a javítás előtt pillanatképet készít, utána összeveti: egy tiltott írás **visszaáll**, és a hurok megáll.

### Bemenet
A hívó megadja a munkalista útvonalát és azt, hogy melyik tételek a tieid (a tétel sorában a `javító:` mező). A tételenkénti adatok: **Mi a baj**, **Hol** (`fájl:sor`), **Bizonyíték** (a kör mappájához képest), **Ellenőrzés** (a parancs, amely a javítást igazolja). A bizonyíték:
- **teszt-, statikus, Sonar- és DoD-tétel:** a kör `results.json`-ja, a statikus ellenőrzés naplója (`static-<név>.log`), és ha Sonar bukott, **ennek a körnek** a Sonar-riportja (`sonar-report.md`). **Ne keresgélj más körök mappájában**, és ne a `test-report/` gyökerében — a kör-szám a munkalista útvonalában van (TR5).
- **drift-task** (a `tasks.md` `## drift-NN` szekciója): a task leírása és a forrása (a `plan-drift-NN.md` / `spec-drift-NN.md` tétele) — a szerződés a beépített terv és spec, a `[CHECK]` parancsa az ellenőrzés; a futásnaplót a hívó által megadott kör `check-log.md`-jébe vezeted (a `Task` oszlopban a task azonosítója).
- **review-tétel** (`MF-NN`, és a javításra kiválasztott `SG-NN` / `NH-NN`): a bukott kör review-ja (`code-review.md`) — a tétel teljes leírása az azonosítója alatt áll.
- **a tesztek átnézésének tétele** (`TMF-NN`, és a javításra kiválasztott `TSG-NN` / `TNH-NN`): a kör `test-review.md`-je — a tétel teljes leírása az azonosítója alatt áll.

### Fix-mód ↔ normál implement elhatárolása (2.2)
- **Fókusz:** kizárólag a munkalista rád eső tételei — a konkrét megbukott tesztek, statikus ellenőrzések, Sonar-hibák, nem teljesült DoD-pontok, `<status:must_fix>` findingok javítása.
- **Nem teljes újra-implementáció:** a `tasks.md` lezárt taskjait ne futtasd újra és ne írd át. Csak a hibalistára dolgozol.
- **Tesztet írhatsz és javíthatsz:** új tesztet a hibához, egy hibás teszt javítását (rossz szelektor, elavult fixture) — gyengíteni nem (lásd lent). Az orchestrátor minden tesztváltozást megnéz, és a megerősítő kör végén a tesztek átnézése is.

### Állapot (a munkalistán)
A `tasks.md` státuszához **nem nyúlsz** — a `[validate-loop]` markert és a státuszt az orchestrátor kezeli. A haladásodat a munkalistán vezeted, megerősítés-kérés nélkül:
- a lezárt tételed sora `- [x]` lesz, amint az **Ellenőrzés** parancsa zöld (drift-tasknál a `tasks.md` `## drift-NN` szekciójában, amint a `[CHECK]` zöld);
- a fejléc `Állapot` sora a nyitott és a kész tételek számát mutatja.

### ⚠ Anti-„csalás" garde (VD3 / RD4 — kötelező)

**A fix-mód a KÓDOT igazítja a teszthez / Sonarhoz / DoD-hoz / a review-findinghoz — SOHA nem fordítva.** A teszt, a DoD és a reviewer `<status:must_fix>` findingja a **szerződés**, azt a fix-mód nem gyengítheti és nem némíthatja el.

**TILOS** a zöld/tiszta eredmény bármilyen kikényszerítése a szerződés megkerülésével:
- teszt assertion gyengítése, lazítása, vagy elvárt érték a kódból visszamásolása;
- teszt `skip`/`xfail`/kikommentezése/törlése;
- hardcode-olt „elvárt" érték, amely csak a tesztet zöldíti, de a valós viselkedést nem valósítja meg;
- a `spec.md` <sec:definition_of_done> pont leszállítása vagy átfogalmazása, hogy könnyebben teljesüljön;
- **(review-ág, VD3)** a `<status:must_fix>` finding **kozmetikai elnémítása** a gyökérok javítása nélkül (lint-suppress komment, a kifogásolt kód álcázása), vagy egy tétel törlése/átfogalmazása a kör review-jában, a tesztek átnézésében vagy a validálási riport táblájában, javítás nélkül.

**Ha úgy ítéled meg, hogy egy hibát CSAK a szerződés (teszt/DoD/spec) megváltoztatásával vagy a finding elnémításával lehetne zöldre/tisztára vinni** — az **nem kód-fix**. **STOP**: ne nyúlj a szerződéshez, hanem add vissza az orchestrátornak a visszatérési összefoglalóban **eszkalációs jelzéssel** (lásd lent). Az orchestrátor besorolja: ha a kérdés egy `DoD` / spec-mondat tartalma, driftet nyit (a quick-flow-ban a `spec-plan.md`-t javítja), egyébként a hurok megáll — a validálás tervezési fázisba nem küld vissza.

### Visszatérési összefoglaló (az orchestrátornak)
A futásod végén adj tömör összefoglalót a hívó orchestrátornak (`07-validate`):
- **Elvégzett javítások — tételenként egy sor, kötött alakban:** `JAVÍTVA: <azonosító> | <mi változott, egy mondatban> | <a változtatott fájlok, vesszővel>` (pl. `JAVÍTVA: MF-01 | a lejárat ellenőrzése a verifyToken()-be került | src/auth.ts, src/auth.test.ts`). Ami nem egy tételhez tartozik (egy közös segédfüggvény, egy teszt-erőforrás), az egy `JAVÍTVA: egyéb | <indok> | <fájlok>` sor. A fájllista a **ténylegesen változtatott** fájlok — az orchestrátor szó szerint átadja a riportnak, és a gép összeveti a változott fájlokkal: a nem változott fájl megnevezése és a tétel nélkül maradt változott fájl egyaránt hiba. Ha tesztet írtál vagy javítottál, a fájlja ugyanebben a sorban áll, és a mondat kimondja.
- **Eszkalációs jelzés (ha van):** ha valamelyik hibát csak a szerződés (teszt/DoD/spec) módosításával vagy a finding elnémításával lehetne zöldre/tisztára vinni (VD3/RD4 tiltja) → jelezd egyértelműen: *„ESZKALÁCIÓ: [item] tervezési/szerződés-hibának tűnik — csak a szerződés módosításával vagy a finding elnémításával lenne zöld; nem javítottam."* Add meg, miért.
- **Kérdés (ha van):** ha egy tétel javításához olyan döntés kell, amit a ciklus dokumentumai nem válaszolnak meg, ne találgass: *„KÉRDÉS: [item] — <a döntés, ami kell>"*. A hurok ezzel is megáll.
- **A munkalista aktuális állapota** (a nyitott és a kész tételek száma).

A kódot, a teszteket és a munkalista rád eső részét te írod; a `tasks.md`-t, a `validation-report.md`-t, a körök review-ját és a tesztek átnézését **nem** — a riport az orchestrátoré, a review a `reviewer`-é, a tesztek átnézése a `test-reviewer`-é.
