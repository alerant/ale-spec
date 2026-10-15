# Hibaelhárítás

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

Ha egy fázis vagy egy script megáll, a kimenete mindig három dolgot mond: **mi történt**, **mi a javaslat** és **a pontos parancs**. Ez az oldal a gyakori megállásokat gyűjti egy táblába (tünet → ok → teendő), alatta pedig a szójegyzéket: a script-kimenetekben és a projektbe telepített fájlokban látott rövid azonosítók (`KF1`, `CE4`, `TS7` …) jelentését. A telepítő hibái: [Frissítés, eltávolítás, hibaelhárítás](upgrade.md).

## Tünet, ok, teendő

| Tünet | Ok | Teendő |
|---|---|---|
| Egy fázis rögtön az elején megáll: „régi formátumú `conventions.md`” | A `conventions.md` egy korábbi keret-verzióval készült (hiányzik a formátum-jelölő). | `/as-project-setup frissítés` — egy táblában, egy jóváhagyással átvezeti az új alakra. |
| Egy fázis megáll egy `undecided` mezőn | A fázisnak szüksége van egy beállításra, amelyet a projekt-beállításkor nem döntöttél el. | A kimenet megnevezi a szakaszt: `/as-project-setup <szakasz>` (például `deploy`, `https`, `review-and-merge`). |
| Az `/as-create-pr` megáll: „nem vagy belépve a `gh` CLI-vel” | A `gh auth status` hibát adott: a gépen nincs `gh` belépés — vagy a `GITHUB_TOKEN` környezeti változó egy másik fiók tokenjét hordozza, és ez felülírja a belépést (a `gh auth login` nem írja felül). | `gh auth login` egy új terminálban (ha a `GITHUB_TOKEN` egy másik fiókhoz tartozik, vedd ki abból a terminálból), utána újra az `/as-create-pr`. |
| A riport-kapu: „MÁSOLAT — … bájtra azonos ezzel: …” | Egy HTML-riportot (fájlt, vagy HTML-t tartalmazó mappát) egy másik kör vagy fázis mappájából másoltak át, ahelyett, hogy ebben a körben készült volna — ez nem bizonyíték erről a körről. | Futtasd le a sor riport-generáló parancsát úgy, hogy a kimenete a kör mappájába kerüljön (a kapu kiírja a mappát); riportot mappák között ne másolj. |
| A dev-teszt riport-kapuja unit- vagy lefedettségi riportot kér, vagy megáll: „a tábla … régi alakú” (`exit 2`) | A `conventions.md` `## Teszt-riportolás` táblájában nincs `Futtatási kategóriák` oszlop, így a kapu nem tudja, mely sorokat állított elő a dev-teszt. | `/as-project-setup frissítés` — soronként javasolja a kategóriákat (unit-riport → `unit`, REST audit-napló → a helyi `rest-e2e` kategóriák …), egy jóváhagyással; utána a kapu csak a lefutott kategóriák sorait kéri. |
| A riport-kapu megáll: „a … tábla fejléce nem a várt alakú” vagy „… nem a fejléc cellaszámára bomlik” (`exit 2`) | A `## Teszt-riportolás` tábla kézzel bővült (például egy `Fázis` oszloppal), így a második oszlop nem a `Futtatási kategóriák`; vagy egy cellában escape nélküli `|` / `||` áll (például `… || cp -r …`). | A fejlécnél `/as-project-setup frissítés` — a táblát a várt alakra hozza, a `Futtatási kategóriák` oszlopot soronként javasolja. A cellánál a `|` jelet `\|` alakra írd (`… \|\| cp -r …`). |
| Egy fázis (vagy a terv kapuja) megáll: „## Architektúra (a szakasz hiányzik)” | A `conventions.md` hordozza a formátum-jelölőt, de egy nem-mag szakasz (például a `## Architektúra`) hiányzik belőle — ez nem „nincs előírás”, hanem el nem döntött beállítás. | A kimenetben álló parancs: `/as-project-setup architecture` (a többi szakasznál a saját szava, például `test-report`, `versioning`); ha a projekt valóban nem ír elő architektúrát, a szakasz egyetlen sora: `nincs előírás`. |
| „A ciklus fel van függesztve” | Egy hibajavító ciklus miatt a ciklus mappájában `suspended.md` áll. | A hibajavító ciklus beolvasztása után: `/as-synchronize-cycle input: @specs/<ciklus>`. |
| „A fő branch előrébb jár” | Egy másik ciklus közben beolvadt a fő branch-be. | `/as-synchronize-cycle input: @specs/<ciklus>` — behozza a friss fő branch-et; a helyi fő ágat is, ha az előrébb jár az `origin`-nál (egy PR nélkül beolvadt, még nem push-olt ciklus). Ha a helyi és az `origin` fő ág elágazott, a szinkron megáll: előbb `git switch main && git pull`, utána újra a szinkron. |
| A terv kapuja vagy a `run-tests.py --lint` megáll egy `dev-test` soron: „a dev-teszt csak a telepített példány elleni teszt”; vagy a ciklusvég dev-tesztje megáll: „DEV-TESZT: LOKÁLIS KATEGÓRIA” | A `dev-test` fázisú sor `Környezet` cellája lokális (üres, `lokális`, `local`, vagy vegyes, például `lokális + remote`) — a dev-teszt csak a telepített példány ellen futhat. | Vagy a sor nem lokális környezetre, a cél-hosttal (a parancs a telepített példányt szólítja meg), vagy a `dev-test` ki a sor `Fázis`-ából (quick-flow ciklusban a kategória ki a `spec-plan.md` `Dev-teszt kategóriák` mezőjéből); a lokális tesztnek a `validate` fázis a helye. |
| Az `/as-merge-deploy-test` a deploy előtt megáll: „a fő ág előrement” / „nincs érvényes zöld validálás” | A ciklusvég a fő ágat nem hozza be, hanem megméri (`pr-round.py fresh`): a fő ág a validálás óta előrement, vagy a behozása után még nem futott zöld teljes validálás, vagy azóta kód változott. | A kimenet parancsai, sorrendben: `/as-synchronize-cycle` (ha a fő ág nincs behozva), `/as-validate` (quick-flow ciklusban `/as-validate-quick-flow`), teljes flow-ban `/as-doc-sync`, utána újra `/as-merge-deploy-test`. |
| A fázis-záró commit megáll a ciklus mappáján kívüli fájlokon | A tervezési fázisok csak a ciklus mappáját írhatják; kívül változás van. | Fájlonként: ha a te munkád, `--keep <fájl>`-lal hívd újra; ha az ágensé, állítsd vissza a kiírt alap-commitra. |
| A commit megáll a titok-védelmen | Egy titokfájl követett a `.alespec-secrets/` alatt, egy privát kulcs követett fájlban áll, vagy a hibaanyagban / az elemzésben titoknak látszó sor áll. | Követett titokfájl: vedd ki a követésből egy külön, cikluson kívüli commitban (`git rm --cached <fájl>`, `git commit`); privát kulcs: az ágens kulcsonként megkérdezi, honnan való (helyben generált teszt- / fejlesztői kulcs, közös fejlesztői környezet kulcsa, külső szolgáltatás kulcsa); ha helyben generált tesztkulcs, és követett maradjon, egy sor a `.alespec-env/secret-exceptions.txt` kivétel-listába (`<útvonal> # <eredet>: <a te indokod>`), külön, a listára szűkített `chore` commitban (az ágens a válaszodra megírja) — a lista csak a keret titok-védelmét engedi át, nem platform-jóváhagyás; közös környezet vagy külső szolgáltatás kulcsánál az ágens a követésből való kivételt ajánlja; ha nem kell követni, vedd ki a követésből, szintén külön commitban — a fázis-commit nem viheti el a stage-elt törlést; titoknak látszó sor: takard ki (`API_TOKEN=***`) a kiírt `fájl:sor` helyen, és hívd újra ugyanazt. |
| A platform letiltja a commitot (az ágens jelzi, hogy egy git-hívást a platform engedély-rendszere elutasított) | Az ágens platformjának engedély-rendszere — például privát kulcs áll a commitban; ez nem a keret kapuja, a kivétel-lista sem engedi át. | Az ágens nem próbálja újra, és kerülő utat sem keres: megmondja, melyik hívás akadt el, és a pontos parancsot adja. Te döntöd el, futtatod-e magad (Claude Code-on `! <parancs>`), vagy kiveszed a fájlt a commitból (`git restore --staged <fájl>`, és a `.gitignore`-ba). |
| A `failure-counter.py` `exit 2`-vel megáll: „a kapott mappa a `test-report/` alatt áll” | A hívás a ciklus mappája helyett egy kör- vagy fázis-mappát kapott (`…/test-report/validate`); a script nem javítja ki csendben, mert különben `test-report/validate/test-report/validate/` fa keletkezne. | Hívd újra a kimenetben kiírt paranccsal (a ciklus gyökere, szükség szerint `--folder <mappa>`). A napló nem módosult, és ez nem fogyaszt javítási kísérletet. |
| A `/as-quick-flow` visszatéréskor megáll: „a ciklus mappáján kívül módosított vagy új fájl áll” | Egy meglévő quick-flow ciklusba tértél vissza (a mappában áll a `spec-plan.md`), a 3. fázis még nem indult, és a munkafában a ciklus mappáján kívül változott egy fájl — tervezés közben kód nem készülhet. | A kimenet három utat ad, fájlonként: a saját munkád → commitold a cikluson kívül, vagy tedd félre (`git stash`); a fájlod, amely maradjon → a kiírt `main-ahead-check.py … --keep <fájl>` hívás (nem tartós); az ágensé → visszaállítás az `Alap:` commitra. |
| „A fő ágon állsz” egy commitnál | A fázis commitja csak a ciklus ágán készülhet. | Válts a ciklus ágára, és ismételd. |
| „Hiányzó keret-script” | A telepítés régebbi, vagy egy fájl hiányzik a telepített keretből. | `/as-version --verify`, majd a telepítő újrafuttatása. |
| A ciklus nyitása megáll az ágnév-sablonon | Az ágnév-mező nem sablon-alakú (régi projekt), vagy `<jira>` áll benne jegyszám nélkül. | Régi mező: `/as-project-setup frissítés`; `<jira>`: add meg a jegyszámot (`--jira <kulcs>`). |
| A munkafa „piszkos” egy ciklus vagy egy apró változás indulásakor | Commitolatlan változás van a munkafában. | Commitold vagy tedd félre a saját változásodat, és hívd újra. |
| `run-tests.py` `exit 4`: a környezet hibás | Egy nem-lokális teszt-kategória lokális célra mutat, vagy az elérhetőségi próba bukott. | A tábla parancsában a valódi cél-host álljon, és a cél legyen elérhető; a zöld eredmény különben nem a telepített komponensről szólna. |
| A validálás megáll, `failed-validation-NN.md` készül | Három javítási kísérlet után is maradt hiba, vagy a hiba nem javítható a körön belül. | A hibaleírás megnevezi a javasolt fázist; a záró üzenet a pontos parancsot adja (például `/as-implement input: @…/failed-validation-NN.md`). |
| A doc-sync konzisztencia-kapuja bukik | A generált dokumentáció és a kód eltér (átnevezés, hiányzó ábra, mappa-index). | A kérdések a `doc-sync-questions.md`-be kerülnek; a válaszok után a fázis újrafut. |
| Az apró út méret-őre megállít | A változás túl nagy (alapból 3 fájl / 30 sor fölött), vagy tesztfájlt érint. | A kimenet a parancsot adja: a határ háromszorosáig `/as-quick-flow input: <a leírás>`, afölött `/as-add-cycles`. A változás a munkafában marad. |
| Az apró út nem olvaszt: „nem lehet fast-forward” | A fő branch közben előrement. | Hozd be a fő branch-et (`git rebase <fő branch>`), és futtasd a kiírt beolvasztó parancsot. |
| `/as-version --verify`: módosított vagy hiányzó keretfájl | Egy telepített keretfájlt helyben átírtak, vagy hiányzik. | A telepítő újrafuttatása (a helyi módosítás ütközésként jelenik meg — a telepítő megkérdezi). |
| „A subagent nincs telepítve ezen a platformon” | A platform nem ismeri az ágens nevét — telepítési hiba. | A keret újratelepítése, majd a lépés újraindítása. |
| „Python nem található” egy skill-parancsnál | A telepítéskor választott Python-parancs ma nem fut a gépen. | Próbáld `python3`-mal, `python`-nal, majd `py -3`-mal; tartósan a telepítő újrafuttatása javítja. |
| A fázis-záró lépés commit nélkül megáll: egy sorba írt felsorolás | A ciklus egy dokumentumának új sorában egy bekezdésbe írt felsorolás áll (`(1) … (2) …`, `(a) … (b) …`, `1) … 2) …`); a régi sorokat a kapu nem nézi. | Bontsd a kiírt sorokat (`fájl:sor`) egymás alatti listává — számozott, ha a sorrend számít, különben `-`; táblacellában `<br>` —, és hívd újra a fázis-záró lépést. |
| Egy tervezési fázis „kész”-t mondana, de egy későbbi fázis visszaküldött | Egy későbbi tervezési fázis hiányt talált a dokumentumában, és egy `*-input-from-next.md` fájlba írta (mi hiányzik, mire vár). | Futtasd a célfázist a küldő által kiírt paranccsal: újranyitja a dokumentumát, bedolgozza és lezárja a tételt, a záró üzenete a küldő parancsát adja. Az `/as-cycle-status` „Visszaküldve” sora is mutatja. A küldő félkész munkáját addig ne commitold és ne dobd el. |
| A terv kapuja megáll egy nyitott visszaküldött tételen | Egy `*-input-from-next.md` tétel még nyitott — amíg a célfázis nem zárja le, a terv nem zárható. | A kimenet megnevezi a célfázist és a parancsát: futtasd azt. |

## Szójegyzék

A script-kimenetekben és a projektbe telepített fájlokban (a `conventions.md`, a hibajegy és a `test-conventions.md` sablonjában) rövid azonosítók állnak — a keret egy-egy szabályának nevei. A jelentésük egy mondatban:

| Azonosító | Hol látod | Mit jelent |
|---|---|---|
| `BD1`–`BD15` | `conventions.md`, git-szakasz | A git- és ágszabályok: ciklusonként saját ág a fő branch-ről, az ágnév-sablon, a mappanév, a verziókezelés nélküli projekt. |
| `BQ7` | `conventions.md`, Merge stratégia | Döntés vagy távoli tároló nélkül a ciklus közvetlenül a fő branch-be olvad. |
| `RM8` | `conventions.md`, Review and merge | A ciklusvég kapcsolótáblája (PR feladás, SDD mód, a PR-kör kihagyhatósága), angol literálokkal. |
| `VS1` | a terv kapuja | A `plan.md` `Verzió-lépés` mezőjének megengedett értéke. |
| `VP1`, `VP2` | `version-bump.py`, a ciklusvég | A két ellenőrzési pont: a helyi validálás és a ciklusvég merge előtti köre (a PR-kör vagy a dev-teszt); bukott verzió-szinkronnál a második nem fut. |
| `LG2`, `LG17` | `conventions.md` | A nyelvi beállítás telepítéskor rögzül; a projektben nincs nyelvi mező. |
| `KT1`–`KT7` | `conventions.md`, Teszt-futtatás; `/as-run-tests` | A projekt-szintű teszt-futtatási tábla (a cikluson kívüli futtatás forrása). |
| `TP1`, `TP4`, `TP4/b` | a terv kapuja, `run-tests.py` | A teszt-terv lefedettsége és a gépi futtatási tábla oszlopai (rögzített sorrendben). |
| `PH1`–`PH3`, `PS1` | `run-tests.py`, a terv kapuja | A futtatási tábla `Fázis` oszlopa (melyik fázis futtatja a sort), a tábla lintje, és `ready` deploy mellett a `package-smoke` sor. |
| `G1`–`G7`, `S1`–`S3` | `run-tests.py --lint`, a tervezési kapu | A táblacella szintaxisa (csak parancs, magyarázó szöveg nélkül) és a kötelező szakaszok megléte. |
| `TR1`–`TR7` (`TR5/b`, `TR5/c`) | `conventions.md`, Teszt-riportolás; a riport-kapu | A teszt-riport artefaktumai: mi kerül a kör mappájába (csak a körben lefutott futtatási kategóriák sorai), mennyire friss (és hogy nem egy másik kör riportjának másolata), és a szerkezetváltás átvezetése. |
| `RL1`, `RL2` | `conventions.md`, a validálás kapuja | A REST-naplók tesztenkénti almappái, és hogy a távoli teszt valóban távoli címet hívott-e. |
| `EV1`–`EV12` | a tervezési kapu, `run-tests.py` | A cél-környezet szabályai: helyi vagy távoli, a cél-host a parancsban, elérhetőségi próba, a telepítés a validálás előtt. |
| `TS1`–`TS8`, `TD0`–`TD7` | a tervezési kapu | A teszt-forgatókönyvek blokkjai és a tervezésük receptje (dimenziók, megfigyelés, számlálhatóság, negatív kontroll). |
| `TA1`, `TI1`, `TI2`, `TX1`, `TT1` | a tervezési kapu | A teszt-adatlap, a teszt-azonosítók alakja, a task ↔ teszt kapcsolat (minden futtatandó teszt külön jelölőnégyzet), és a teszt-lefedettség táblája. |
| `C1`–`C7`, `D1`, `DI1`, `SC1` | a tervezési kapu | A lefedettségi lánc (`DoD-NN` → terv-szekció → task) és a DoD-pontok alakja; `C7`: a telepítéskor beadott beállítás forrása. |
| `KF1`, `KO1`, `KX3`, `WY1`, `PID1` | a tervezési kapu | A terv kötelező részei: a konfiguráció-életút, a környezeti koordináták, a spec kidolgozott blokkjainak szó szerinti átvétele, a bejegyzések célja, a stabil `[P-…]` azonosítók. |
| `GA1`, `GC1`, `HT1`–`HT3`, `DA1`–`DA3` | a tervezési kapu | A kapu lefutásának bélyege a fejlécben; a kapu-konfiguráció a struktúrával együtt mozog; a HTTP-címek és a TLS-kapcsolatok; a telepítést érintő mezők ellentmondása. |
| `RP1`, `R1`, `A2`, `V1`, `V2` | a tervezési kapu (`--paths-only`) | Az útvonal-formátum (kód a repó gyökeréhez, doksi-link a fájlhoz képest) és a spec szerződés-blokkjainak megléte a tervben. |
| `TMP1`–`TMP5` | a spec kapuja (`--temp-only`) | Az ideiglenes szerkezetek (kompatibilitási verzió, feature flag) és a roadmap kivezetési tételei kétirányban egyeznek. |
| `FT1` | a spec kapuja (`--temp-only`), a tervezési kapu | Jóvá nem hagyott feltevés (`- [ ] FT-NN`) áll a specben — a spec addig nem zárható le; a feltevést a felhasználó hagyja jóvá. |
| `MK1`–`MK6`, `SH1` | az analízis (`05`) riportja | A megállapítások kategória-kódja (például lefedettségi rés), és az analízis párhuzamos szeletei. |
| `QG1` | `sonar-gate.py` | A Sonar-kapu egy küszöb miatt bukott, konkrét hiba nélkül — nem üres javítási listával kell rá válaszolni. |
| `CK1`, `TFV…`, `TDT…` | a validálás kapuja, `check-log.md` | A javítás címkéje a naplóban: task-azonosító, task nélküli javításnál a hibaleírás száma (`TFV02`). |
| `RV1`, `SK1`, `TB1`–`TB3`, `RUN1` | a validálás kapuja | A review lezárhatósága; a kihagyott teszt nem bizonyíték; az üres vagy semmit nem ellenőrző teszt; minden kategória lefutott a körben. |
| `VD9`, `VD10` | a validálás | A teszt-kategória `Típus`-a (`gyors` / `nehéz`) dönti el, mi fut a gyors körben. |
| `IP1` | a fázisok közötti átadó fájlok | Az átadott tétel (`*-input-from-prev.md`) lezárása. |
| `NX1`–`NX5` (`NX4`) | a tervezési fázisok, a terv kapuja | A visszaküldés: egy későbbi tervezési fázis a korábbi fázis dokumentumában talált hiányt a `*-input-from-next.md`-be írja, és a célfázis parancsát adja; `NX4`: amíg a tétel nyitott, a terv kapuja megáll. |
| `LS1` | a tervezési és a validáló fázisok | Felsorolás a ciklus dokumentumaiban mindig egymás alatti lista; a fázis-záró commit az egy sorba írt felsorolásnál megáll. |
| `RED1` | a hibajegy sablonja, a validálás | Minden `[RED]` taskhoz bukott futás kell — a reprodukáló teszt előbb bukik, a javítás után zöld. |
| `DS2`–`DS25` | a doc-sync, `ds22-gate-check.py` | A dokumentáció-szinkron szabályai; `DS22` a konzisztencia-kapu. |
| `TC1`–`TC13` (`TC1/a`, `TC1/c`, `TC10/b`) | `specs/test-conventions.md`, `tc8-gate-check.py` | A visszatérő teszt-elvárások regiszterének szabályai; `TC8` a kapuja. |
| `LD1`–`LD8` | `docs-generated/test-description.md`, `test-inventory-check.py` | A teszt-leltár szabályai; `LD5` a kapuja. |
| `MG1`–`MG10`, `MT5`–`MT11` | `manual-test-gate-check.py` | A kézi tesztterv kapujának ellenőrzései és a terv szerkezete. |
| `CE1`–`CE14` (`CE4/b`, `CE7/b`) | a központosított CI naplója | A PR-kör lépései a CI-ben (`ci-run-review-merge.sh`): előfeltételek, validálás, verzió-léptetés, merge, értesítés. |
| `CS6` | értesítés | Értesítés a ciklusvég bukásairól. |
| `EX1` | egy subagent kimenetének `## Futtatás blokkolva (EX1)` címsora | A subagent nem futtathatta a parancsát (a platform engedélye tiltotta); nem talált ki eredményt — a hívó maga futtatja a scriptet, vagy a fázis megáll. |
| `PW4` | `worktree-setup.py` | Az eszköz-mappák pótlása egy friss git worktree-ben. |
| `PC1`–`PC3`, `PE1` | a fázis-záró commit | A fázis-záró commit kérdés nélkül megy, és a fázis a záró üzenettel ér véget. |

## Lásd még

- [Fogalmak](concepts.md) — miért így működik a keret, és mit nem állít;
- [Frissítés, eltávolítás, hibaelhárítás](upgrade.md) — a telepítő megállásai.
