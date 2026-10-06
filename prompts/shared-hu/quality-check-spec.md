<!-- Forrás-jegyzet: ezt a szekciót a 02-write-spec.md skill ÉS a hozzá tartozó
     fix-mode-* shared fájl is beemeli (build-time INCLUDE). Egy helyen szerkeszd.
     A 02 a teljes blokkot emeli be (a horgony-sorok a telepítéskor kiesnek); a spec-fixer
     a `#qc-spec-core`, `#qc-spec-checks` és `#qc-spec-close` részt, a `#qc-spec-kx2`
     helyett a saját, bemenet-felsorolás nélküli KX2 sorával — a bemeneti fájlokat
     (`#qc-spec-inputs`) fix-módban nem olvassa. -->
<!-- ANCHOR:qc-spec-core -->
## Minőségellenőrzés — minden iteráció végén kérdezd meg magadtól:

- Van bármi ami a spec fájlban nem egyértelmű, hiányzik, vagy pontosításra szorul?
- Van-e olyan tartalom, ami plan-be vagy tasks-ba való, nem spec-be? Ha igen, töröld.
- Minden "<sec:definition_of_done>" pont ellenőrizhető és egyértelmű?
- **Minden DoD-pontnak van `DoD-NN` azonosítója (DI1), és nincs két azonos szám?** Ha hiányzik, pótold — a `07-validate` per-item leállító számlálója erre épül.
- **DoD anti-minta: nincs „meta" pont?** — A *„X leírása elkészült"*, *„a teszt definiált"*, *„a menete dokumentált"* típusú pont **nem DoD**: egy doksi létét ellenőrzi, nem a rendszer működését. Minden DoD-pont **megfigyelhető viselkedésre** legyen igen/nem eldönthető. Rossz: *„a dev Keycloak SPI-frissítés menetének tesztje definiált."* Jó: *„a frissített SPI-val a status endpoint 200-at és `spi-ok` státuszt ad."*
- Az "<sec:out_of_scope>" szekció megakadályozza-e a scope creep-et?
- A "<sec:referenced_files>" lista teljes, **és kizárólag dokumentációs anyagokat tartalmaz?** (OpenAPI leírók, README-k, sémák, meglévő spec fájlok, viselkedés-referencia szkriptek) — `.ts`, `.tsx`, `.js`, `.mjs`, `package.json` és egyéb forrásfájlok **nem szerepelhetnek**; ha szerepelnek, töröld őket. Forrásfájlok azonosítása a plan fázis feladata. **Szigorú szabály: a specifikáció szöveges részeiben sem szerepelhetnek (még a Kockázatok, az Out of scope vagy a Teszt specifikáció szekciókban sem) konkrét forrásfájlnevek — és ugyanez érvényes a build-/deploy-parancsokra (`mvn`, `oc`, `kubectl`, `docker`/`podman`, `npm run`), az image-nevekre és tagekre, a registry/namespace/pod/deployment nevekre, valamint a konkrét `host:port` és abszolút URL értékekre (KX). Ezeket nem törölni kell, hanem a `plan-input-from-prev.md`-be áthelyezni. A fájlok elérési útjai/linkjei mindig a fájl aktuális könyvtárához képest relatív útvonalak legyenek (a mappa mélységének megfelelő számú visszalépéssel a projekt gyökeréig, pl. `../../apps/legacy-login/README.md`), abszolút útvonalak vagy `file://` sémájú linkek nem szerepelhetnek bennük.**
- **Artefaktum-hang (AV1)?** — Nincs a spec-ben skill-hangú meta-utasítás (`🔴`, `[!CAUTION]`, „Tilos…", „kötelező ellenőrizned…", „menj végig…")? Ami szabályból származik, az **döntésként** van megfogalmazva, az indoklás pedig a `<sec:risks>` szekcióban.
- **🔴 Minden teszteset megmondja, MIT ellenőriz és MIÉRT (TD7)?** — A `<sec:test_specification>` minden esete a lépések előtt egy mondatban kimondja a **viselkedést, amit bizonyít** (eldönthető állításként), és megnevezi a `DoD-NN`-t vagy a kockázatot, amit igazol. A cím vagy a téma megismétlése („konkurencia-teszt", „a login tesztelése") **nem cél**. Ez a mondat megy tovább a `03`-ba (`<field:f_what_we_test>`) és dönti el a `07`-ben, hogy egy bukás valódi hiba-e vagy rossz teszt.
<!-- ANCHOR:qc-spec-kx2 -->
- **Nem veszett el részlet a kiszűrés során (KX2)?** — Vesd össze a `<sec:test_specification>`-t (és az érintett viselkedés-leírásokat) a bemenetekkel — `cycle-design-input.md`, `spec-input-from-prev.md`, roadmap-bejegyzés —, és ellenőrizd **lépésszám-szinten**: minden ott leírt lépés, elágazás, közbenső ellenőrzés és elvárt eredmény megvan a spec-ben? A KX **csak** koordinátát cserélhetett szimbolikus hivatkozásra; ha a bemenetben 8 lépés volt és a spec-ben 3 mondat van, **a spec hibás** — állítsd vissza a részletességet. Összevont vagy „a folyamat végigfut" típusú összefoglaló nem elfogadható helyettesítés. **Az átfogalmazás, a pontosítás, a hiányzó lépés kifejtése és az indokolt átrendezés nem hiba** (KX2/b) — csak az elhagyás és az összevonás az; ha átrendeztél vagy lépést szúrtál be, jelezted a felhasználónak.
<!-- ANCHOR:qc-spec-checks -->
- **Koordináta-kiszűrés (KX) lefutott?** — Végigmentél a spec teljes szövegén, és nincs benne környezeti koordináta (abszolút URL hosttal, `host:port`, image-név, namespace/pod/deployment, registry) vagy eljárás-leírás (build/deploy parancs, runbook, forrás-/artefaktum-fájl útvonal)? Ami volt, azt **áthelyezted** a `plan-input-from-prev.md`-be (nem törölted), teljes szöveggel, és **jelezted a felhasználónak**? A `<sec:test_specification>` szekciót külön is nézd át — ott szivárog be a leggyakrabban egy deployment-runbook „teszt" címszó alatt.

- **Minden hivatkozott érték, struktúra és adat specifikálva van?** — **<field:f_scope>:** ez a szabály a **szerződés-adatokra** vonatkozik (payload-mezők, fejlécnevek, hibakódok, endpoint-útvonalak, konfigurációs paraméterek neve és szemantikája) — **nem** a környezeti koordinátákra. Egy hostra/portra/namespace-re **nem** az a helyes válasz, hogy „írjuk be a konkrét értéket", hanem hogy **szimbolikusan hivatkozunk rá, az értéket pedig a plan tartalmazza** (KX). Ha a spec szerződés-adatot említ vagy hivatkozik rá, teljesülnie kell:
  - A konkrét értéke vagy egyértelmű generálási szabálya szerepel a spec-ben
  - Van legalább egy példa (example request/response, example payload, stb.)
  - Ahol értelmezhető: szerepel vagy hivatkozva van egy séma (OpenAPI, JSON Schema, Avro, stb.)
  - Az implementálónak ne kelljen semmit kitalálnia — ha a spec leír egy mezőt, tudnia kell mi kerül bele
- **Minden hibaág specifikálva van?** — Menj végig az összes komponensen és hívási láncon, és ellenőrizd, hogy minden hibaeset explicit le van-e írva. Ez az ellenőrzés minden módosítási iteráció végén kötelező. Különösen:
  - REST hívásoknál: minden nem-200 válasz esetén meg kell adni a HTTP státuszkódot és az errorCode-ot (ha van), valamint a response body struktúráját
  - Validációs hibáknál: mi a feltétel, mi a visszatérési kód, mi kerül a response body-ba
  - Külső service hibáknál (timeout, 5xx): hogyan kezeli a hívó komponens, mit ad vissza a kliensnek
  - Ha egy hibaág nincs specifikálva, ne töltsd ki magad — jelezd nyitott kérdésként
- **E2E elfogadási feltétel a DoD-ban?** — Ha a ciklus bármilyen funkcionális viselkedést vezet be (API, service, UI flow), a DoD-ban szerepelnie kell egy E2E szintű elfogadási feltételnek. A konkrét módszertant (Playwright, pytest, mock szint) a plan fázis határozza meg — a spec az elvárást rögzíti, nem az implementációt. Ha nincs ilyen pont a DoD-ban, add hozzá.

<!-- ANCHOR:qc-spec-inputs -->
- **A `cycle-design-input.md` feldolgozva? (CD1)** — Ha a fájl létezik és van benne érdemi felhasználói tartalom, minden tételének van követhető sorsa: beépült a `spec.md`-be, átkerült a `plan-input-from-prev.md`/`tasks-input-from-prev.md`-be, explicit `<sec:out_of_scope>` lett, vagy nyitott `Knn` kérdéssé vált — és ezt jelezted a felhasználónak? A fájlt **nem** írtad át? Ha a design input és a `roadmap.md` bejegyzése ütközik, ez `spec-questions.md` kérdés lett (nem saját döntés)?
- **A `spec-input-from-prev.md` minden tétele lezárva? (IP1)** — Ha a fájl létezik, nem maradhat benne `[ ]` tétel: mindegyik vagy beépült a `spec.md`-be (a megjegyzés mutatja, hova), vagy explicit indokkal elvetett. Csendben átlépni tilos.
- **A spec-ből kivett, de értékes infó át lett adva? (IP1)** — Ha technikai/implementációs részletet vettél ki a spec-ből, az a `plan-input-from-prev.md`-be került (nem a kukába)?
<!-- ANCHOR:qc-spec-close -->

- **Visszatérő teszt-elvárások átvezetve? (TC1)** — Ha létezik `specs/test-conventions.md`, végigmentél a 2. és 3. szekción, és minden olyan tétel, amelyet ez a ciklus elfogadási feltételként vállal, megjelenik a `<sec:test_specification>`-ban (viselkedés-szinten, a tétel ID-jára hivatkozva)? Bekerült-e parancs, tesztfájl-útvonal vagy eszköznév a spec-be? Ha igen, **töröld** — az a `plan.md`-be tartozik. A ciklus által érvénytelenített baseline tételek explicit jelölve vannak a 08 számára?

- **Szükséges-e regressziós ellenőrzés?** — Ha a ciklus meglévő funkciót bővít vagy módosít, a spec <sec:test_specification> szekciójában jelezni kell, hogy a korábbi működés regressziós tesztekkel ellenőrizendő. Ez különösen kritikus, ha:
  - Meglévő interfész új funkcióval vagy elágazással bővül (pl. új paraméter, új kód ág, flow detection bevezetése) — a meglévő hívási út nem törhetett el
  - Közös komponens módosul (route handler, middleware, shared service) — minden fogyasztóját ellenőrizni kell
  - Meglévő viselkedés mellé új viselkedés kerül ugyanarra a végpontra vagy belépési pontra — a két ág egymástól függetlenül kell működjön

- **Szerződés-változás → KÉT DoD-pont (leíró ÉS kód)?** — Ha a ciklus **szerződés-elemet** változtat (hibakód, mezőnév, endpoint-útvonal, enum-érték, státuszkód), akkor **külön DoD-pont kell** (a) a leíróra/sémára (OpenAPI, Avro, JSON Schema) **és** (b) a **futó kód** viselkedésére. Mechanikus ellenőrzés: keresd meg a szerződés-változást leíró DoD-pontot — ha csak dokumentumot/leírót ellenőriz („az OpenAPI-ban a régi kód nem szerepel"), **hiányzik a párja**: „a `<végpont>` hibaesetben ténylegesen `<új kód>`-ot ad vissza". Egy frissített leíró nem bizonyítja, hogy a kód is azt adja.
- **Kivezetés (eltávolítás) — a spec saját szövege is tiszta?** — Ha a ciklus egy paramétert/mezőt/env-változót **megszüntet**, menj végig a spec **saját** szekcióin (séma-leírás, példa payload, `<sec:components_behavior>`, `<sec:test_specification>`, DoD), és **töröld minden előfordulását** — tipikus hiba, hogy a DoD kimondja a megszűnést, de a séma-blokk még felsorolja. Kell egy DoD-pont, ami a **tiltást** ellenőrzi (a régi név sehol nem elfogadott / a rendszer hibát ad rá), nem csak azt, hogy „már nem kötelező". **Ha a kivezetett elem egy `TMP-NN` kompatibilitási verzió vagy flag** (egy korábbi ciklus roadmap-beli kivezetési tétele), a spec hivatkozza meg a roadmap sorát — ez a ciklus annak a kivezető ciklusa, és egy szerződés-elem kivezetése **`MAJOR`-jel** (a verzió-lépés jelei).
- **🔴 Ideiglenes szerkezetek — deklarálva és a roadmapba felvéve?** — A `## <sec:spec_temp_structures>` szekció **létezik**: `TMP-NN` sorokat visel, vagy kimondja: `<status:tmp_none>`. **Ellenőrizd a hallgatást is:** ha a spec bárhol megtart egy régi szerződést (a DoD szerint a `/v1/orders` tovább él), kapcsolóhoz köt egy funkciót, vagy egy törő interfész-változás mellett a régi hívót kiszolgálja, az **ideiglenes szerkezet** — `<status:tmp_none>` mellett ez hiba, amit gép nem lát. **Törő interfész-változásnál** döntés kell: vagy kompatibilitási verzió (`TMP-NN`, a régi szolgáltatás megmarad), vagy kimondott `MAJOR` (a verzió-lépés jelei). Flagnél a határidő dátum; minden sornál eldönthető kivezetési kritérium. A mechanikus rész kapuja — **futtasd**, ne szemre nézd:

  ```bash
  python3 <platform-scripts-mappa>/analyze-gate-check.py specs/cycle-NN-<cycle-name> --temp-only
  ```

  `TMP1` a szekció hiánya/üressége · `TMP2` az azonosító és a hézagmentes számozás · `TMP3` a típus, a kritérium és a flag dátuma · `TMP4`/`TMP5` a roadmap `## <sec:roadmap_removal_items>` táblájával való kétirányú join. Nem `0` → javítsd, és futtasd újra; a spec `PASS` nélkül nem záródik.
- **Rename / projekt-szintű csere — teljes lefedettség a DoD-ban?** — Ha a ciklus célja egy név (végpont, szimbólum, env-változó, fájlnév) **lecserélése vagy kivezetése az egész projektben** (a célkitűzés ilyenkor jellemzően „a teljes projektben" / „mindenhol" fordulatot tartalmaz), akkor a DoD nem elég, ha csak a *forráskódot* sorolja fel. A spec íráskor menj végig az alábbi artefaktum-osztályokon, és minden olyanra, ahol a régi név **ténylegesen előfordulhat**, vagy legyen explicit DoD-pont, vagy kerüljön az **<sec:out_of_scope>**-ba (indokkal). Ne maradjon szürke zóna:
  - **Forráskód** (`src/`, `apps/*/src/`) és a hozzá tartozó tesztek
  - **Élő, nem-forrás dokumentáció:** gyökér `README.md`, app-szintű README-k, `docs/` (architektúra, diagramok pl. `.drawio`), **az `.agent/` alatti skill/agent leírások** — ezek a rendszer *aktuális* viselkedését írják le, ezért átírandók
  - **Build-kimenet / generált artefaktum:** ha a `dist/` (vagy más generált mappa) verziókövetett, a DoD-ban szerepeljen egy **tiszta újrabuild** (a régi, átnevezett forrás orphan kimenete nem törlődik magától — pl. a `tsc` nem takarítja); vagy mondd ki Out of scope-ként, hogy a `dist/` nem követett
  - **Konfiguráció és env:** `.env*` minták, compose/CI fájlok, env-változó nevek
  - **Történeti artefaktumok** (lezárt ciklusok `spec.md`/`test-report`-jai, dátumozott logok, `roadmap.md` múltbeli bejegyzései): ezek **szándékosan érintetlenek** — tedd explicit Out of scope-ba, hogy az analyze/review ne jelezze hibaként, és hogy ne is írja át őket senki visszamenőleg.
  Megkülönböztető szabály: az **endpoint/szimbólum neve** (átírandó) ≠ az azonos szót használó **fogalom** (pl. „token cache", „Redis Cache" — marad). A DoD fogalmazzon elég pontosan ahhoz, hogy ez ne mosódjon össze.

<!-- INCLUDE:shared/path-format.md -->
