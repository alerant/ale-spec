<!-- Forrás-jegyzet: ezt a szekciót a 03a-write-code-plan.md skill ÉS az as-plan-fixer
     agent emeli be (build-time INCLUDE). Egy helyen szerkeszd. A teszt-oldali párja a
     quality-check-plan-test.md (D7).
     A 03a a teljes blokkot emeli be (a horgony-sorok a telepítéskor kiesnek); az as-plan-fixer
     csak a `#qc-code-core`, `#qc-code-checks` és `#qc-code-close` részt — a bemeneti
     fájlok (`#qc-code-inputs`) és az író fázis szerep-határa meg lezáró nyoma
     (`#qc-code-writer`) fix-módban ellentmondana a fix-mód szabályainak. -->
<!-- ANCHOR:qc-code-core -->
## Minőségellenőrzés — a kód-terv lezárása előtt

Mielőtt `<status:ready_for_test_plan>` státuszra váltasz, tedd fel magadnak:

- **🔴 ÖNHORDÓSÁG-LELTÁR — menj végig tételesen.** Minden sorra vagy „megvan, konkrétan", vagy „erre a ciklusra nem értelmezhető" a válasz. „Majd az implementáló kitalálja" **nem** elfogadható válasz:

  | # | Kell-e a plan-ben? | Ellenőrzés |
  |---|---|---|
  | 1 | érintett fájlok **teljes útvonala** | nincs „a megfelelő modulban" jellegű utalás |
  | 2 | függvény-/osztálynevek, **szignatúrák, interfészváltozás** | a hívó oldal is tudja, mit hív és mit kap |
  | 3 | adatszerkezetek **konkrét mezőkkel**, példa request/response | nem csak mezőnevek felsorolása — **tényleges payload** |
  | 4 | hibaágak: feltétel → státusz + errorCode + body | minden spec-beli hibaesethez van megfelelője |
  | 5 | konfiguráció: env-változó **neve ÉS értéke**, hol állítódik | nincs „konfigurálandó" önmagában |
  | 6 | külső integráció: URL, port, realm/kliens/scope, API-user, példa `curl` | a hívás **átmásolható és lefuttatható** |
  | 7 | futtatható parancsok **szó szerint** (build, deploy, indítás) | nincs „futtasd a `build.sh`-t" jellegű utalás |
  | 8 | végrehajtási sorrend + előfeltételek | mi mitől függ, mi kell előtte |
  | 9 | migráció és rollback, ha sémaváltozás van | — |
- **🔴 <sec:environment_coords> szekció kész? (KO1)** — A `<sec:environment_coords>` szekció **létezik és ki van töltve**: (a) minden komponensnél base URL, port(ok), health endpoint, **szó szerinti indító és leállító parancs**, repo-útvonal/image; (b) minden szükséges REST hívásnál ige + teljes URL + fejlécek + **konkrét request body** + elvárt válasz + a kinyerendő mező, a **token-beszerzést is beleértve**, másolható `curl` példával; (c) **minden API-user felsorolva a jelszavával/credentialjével** (dev-hatókörű érték konkrétan, klaszter/registry/VPN/IAM/éles credential **pointerként**, TC5); (d) minden további fejlesztéshez/futtatáshoz kellő paraméter (azonosítók, scope, client-id, namespace, timeout); (e) a hálózati/hozzáférési előfeltételek. **Placeholder és üres cella tilos** — ami hiányzik vagy elavult, az `Knn` kérdés a `plan-questions.md`-ben; ami nem értelmezhető, ott `—` áll. Ha egy koordináta a spec-ben, a `test-conventions.md`-ben vagy a beszélgetésben szerepel, de itt nem, a minőségellenőrzés **SIKERTELEN**.
- **Artefaktum-hang (AV1)?** — Nincs a plan-ben skill-hangú meta-utasítás (`🔴`, `[!CAUTION]`, „Tilos…", „kötelező…", „menj végig…")? Ami szabályból származik, az **döntésként** szerepel (pl. „az image tagje futásonként egyedi: `v1-<UTC időbélyeg>`"), az indoklás pedig a `<sec:risks_and_decisions>` szekcióban.
- **🔴 Eldöntetlen alternatíva tilalma.** A plan **nem tartalmazhat választást**: nincs benne „`X` **vagy** `Y`", „esetleg", „vagy az új …", két port/URL/azonosító ugyanarra a dologra, két lehetséges elvárt válasz. A terv **végrehajtási utasítás**, nem mérlegelés — ha valóban két opció van, az **`plan-questions.md` kérdés**, és a plan csak a **döntött**, konkrét változattal zárható le. (Tipikus előfordulás: portok, régi/új elemnevek átnevezéskor.)
- **Hivatkozott script/fájl létezik vagy tervezve van?** — Menj végig **minden** fájlon és scripten, amit a plan futtatni akar (indító, build- és deploy-parancsok, segéd-scriptek): mindegyik vagy **már létezik a repóban**, vagy szerepel a `<sec:planned_changes>` közt **új fájlként**. Egy futtatandó, de sehol nem létrehozott script biztos bukás a végrehajtáskor.
- **Kereszt-dokumentum konzisztencia.** Ugyanaz az erőforrás **mindenhol ugyanazzal** az URL-lel, porttal, azonosítóval és útvonallal szerepel — a plan-en belül **és** a spec-hez képest is. Ha egy útvonal/host a spec-ben és a plan-ben eltér (vagy a plan két helyén más), az **egyikük hibás**: állítsd meg magad, és tisztázd (`plan-questions.md`), ne hagyd, hogy egy `[CHECK]` később bukjon el rajta.
- **`docs-generated/` nincs a tervezett módosítások közt? (DS4)** — A generált doksik a 08-doc-sync tulajdonai; ha bekerültek, töröld őket a `<sec:planned_changes>`-ból. **Meglévő** komponens README-je szintén nem tervezhető be (az is a 08 dolga) — **csak új komponens első README-je** kerülhet ide.
- **Osztott környezetet érintő destruktív művelet teljes? (jóváhagyás + immutable azonosító + rollback)** — Ha a terv közös klasztert/registryt/adatbázist módosít, mindhárom megvan? Felülírt image-tag vagy konfiguráció esetén **nincs mihez visszaállni** — ez blokkoló hiányosság.
- **🔴 Minden `[P-…]` bejegyzés megmondja a CÉLT? (WY1)** — A `<sec:planned_changes>` **minden** `[P-…]` szekciója visel `**<field:f_purpose>:**` sort: mit akarunk elérni (a változás UTÁNI viselkedés), miért (a megszüntetett hiányosság vagy hiba), és melyik spec-forrásból (`DoD-NN` vagy követelmény — ugyanaz, ami a `<sec:reverse_coverage>` táblában áll ehhez az ID-hoz). **A módosítás megismétlése nem cél** („bevezetjük a `getX()` metódust"), és a fájlnév sem („frissítjük a configot"). Ha egy bejegyzéshez nem tudsz célt írni, az vagy scope-szivárgás (nincs spec-forrása), vagy `plan-questions.md` kérdés.
- **🔴 Az architektúra a tervben? (a kapu méri)** — A `<sec:goal_and_approach>` alatt ott a `### <sec:architecture_in_cycle>` alszakasz: rétegtábla mellett rétegenként, mit kap a ciklus, a fő hívási lánc a rétegeken át (a `conventions.md` `## <sec:cv_architecture>` táblájának `<field:f_arch_may_call>` oszlopával összhangban — réteghatárt sértő hívást nem tervezel), és a feldolgozási modell következménye a fő folyamatra; előírás nélkül a kimondott „<status:arch_not_prescribed>; …” mondat az érintett modulokkal. Rétegtábla mellett minden `[P-…]` bejegyzés visel `**<field:f_layer>:**` mezőt, a tábla rétegnevével (vagy `—`)?
- **🔴 Döntés-tábla — az egyszerűbb út kimondva? (a kapu a meglétét méri)** — A `<sec:risks_and_decisions>` alatt ott a `### <sec:decision_table>` tábla (`<field:f_dt_decision>` | `<field:f_dt_choice>` | `<field:f_dt_simpler>` | `<field:f_dt_why_not>`). Minden `[P-…]`, amely új réteget, absztrakciót, függőséget vagy a `conventions.md` architektúrájától eltérő hívást vezet be, egy sor; a „miért nem elég” egy konkrét ok (mérhető igény, a spec egy pontja), nem „jobb így”. Ha nincs ilyen bejegyzés, egyetlen `<status:dt_none>` sor. Új függőség mellett a „<status:dt_none>” sor egymagában hiba (`DT2`).
- **Hivatkozás-feloldás megtörtént?** — Nincs a plan-ben olyan mondat, amely **scriptre, eljárásra, meglévő tesztre vagy külső API-ra hivatkozik** anélkül, hogy a belőle szükséges konkrétumot (parancs, URL, payload-séma, paraméter) kiírná? Ha a bemenet magas absztrakciós szinten fogalmazott, **te lementél a forrásig**?
- **Nincs tiltott megfogalmazás?** — „lásd a spec-et", „a szokásos módon", „a megfelelő végpontra", „futtasd a `build.sh`-t", „a korábbi ciklus paramétereivel", `<ide jön …>`, `TODO`.
- Hiányzik még valami a plan-ből?
- Van bármi, ami nem egyértelmű vagy kétértelmű?
- Minden érintett fájl szerepel a tervezett módosításokban?
- **Dokumentációk frissítése:** Minden, a változtatások által érintett leírás, README és diagram (pl. `.drawio` fájl) fel van-e tüntetve a tervezett módosítások között?
- **Kommentek és docstringek:** A tervezett módosítások figyelembe veszik-e a forráskódban lévő kommentek és leírások frissítését az új elnevezéseknek/működésnek megfelelően?
<!-- INCLUDE:shared/path-format.md -->
- **Szekció-ID-k (PID1):** minden végrehajtható terv-szekció visel egyedi `[P-…]` ID-t, a korábbiak változatlanok, leltár-szekció nem kapott ID-t?
- **Scope-kapu (SC1):** a `<sec:reverse_coverage>` tábla kitöltve, minden plan-képességnek van spec-forrása (vagy <sec:out_of_scope> / kérdés)? Az első oszlop a szekció `[P-…]` azonosítóját viseli, a második a `DoD-NN`-t (vagy egy `spec.md`-helyet, vagy a `<status:support_marker> — <indok>` jelölést) — ezen fut a 05 lefedettségi lánca (`S3`). A `<sec:planned_changes>` minden `[P-…]` szekciója szerepel a táblában (`SC3`), és egyik sor második cellája sem üres vagy szabad szöveg (`SC2`)?
- **<sec:config_lifecycle> (KF1):** minden új/módosított paraméterhez van sor a táblában, **minden futtatási módra** kitöltve (lokális, konténer/compose, remote deploy) + a „ha hiányzik" viselkedés? A teszt-oszlopban `→ 03b` áll — azt a teszt-terv tölti ki. A telepítéskor beadott forrást nevező `Dev deploy` cellában `[P-…]` hivatkozás a telepítési sablon módosítására, vagy a meglévő sablon fájlja (`fájl` vagy `fájl:sor`) áll; titoknál a név a `Szükséges titkok` mezőben is; és a `Telepítés` szakasz nem mondja, hogy „a telepítés nem változik”?
- **<field:f_deploy_affected> (DA1):** ha a projekt a telepítést kezeli, a `<sec:plan_deployment>` alszakaszban ott a mező `igen — <mi változik>` vagy `nem — <miért elég a sima csomag-csere>` alakban; ha egy `[P-…]` a `conventions.md` `## <sec:cv_deploy_conditions>` táblájának egy `files` mintájára eső fájlt érint, vagy a `<sec:config_lifecycle>` egy sora egy `config` feltételt kivált, az érték `igen`; próba-cél nélkül (a próba-telepítés nem `ready`) kimondva a maradék kockázat? `igen` mellett ott a **<field:f_deploy_trial>** döntés (`igen | nem — <indok>`, a Felhasználó válasza alapján; `nem`-nél a maradék kockázat útfüggően)?
- **<field:f_dev_deploy_validate> és <field:f_dev_config> (DA4):** ha a ciklus a telepítést érinti, a kipróbálás döntése `igen`, és a `conventions.md` a validálásban dev deployt kér (`yes`, illő útvonal, `ready` deploy), a mező `igen — <mely feltétel>`, és a `<field:f_dev_config>` megnevezi a dev-környezet értékeinek helyét, a feltételt kiváltó minden KF1-sor paraméterével?
- **HTTPS és a tanúsítványok (HT1, HT2):** `<field:f_https_everywhere>: igen` mellett a tervben nincs `http://` cím, ami nem szerepel a `<sec:plan_http_exceptions>` listán (indokkal); a `#### <sec:plan_tls_connections>` tábla minden HTTPS-kapcsolatot sorol — a mockokat és a segédkomponenseket is —, üres cella nélkül, a telepítéskori forrás a `<sec:config_lifecycle>` táblával egyezik?
- **A kulcs hatása (KF2):** a `<sec:config_lifecycle>` tábla minden sorában a `<field:f_kf_effect>` kitöltött — kapcsolónál `true: …` és `false: …` is —, a `<field:f_kf_proof_test>` `→ 03b` vagy egy létező `TC-NN` / `TS-NN`; referencia-implementációnál a `#### <sec:plan_key_parity>` tábla minden referencia-kulcsról?
- **Horgony-verifikáció:** minden `fájl:hely` és „ez a szimbólum/asszertáció ott van" állítás Grep/Read-del visszaigazolva?
- **Érték-józanság:** portok, időegységek, URL-séma↔port, verziók, útvonalak átnézve (tipikus elgépelés: `433` a `443` helyett)?
- **A kapu-konfiguráció együtt mozog? (GC1)** — Ha a ciklus a riport-struktúrát, a riport-parancsokat, a plugin-példányok beállítását (`.alespec-plugins/`), a teszt-parancsokat, a portokat vagy a merge-stratégiát érinti, vagy új mock-, stub-, teszt-app- vagy segédscript-mappát hoz (a `## <sec:cv_support_code>` sora): a `conventions.md` **érintett szekciója szerepel a `<sec:planned_changes>`-ban, konkrét új tartalommal**, és a 04 tud rá taskot írni? (A `specs/test-conventions.md` frissítése ezt **nem** helyettesíti — a TR3 kapu a `conventions.md`-t olvassa.) **A fordított irány** (építő ciklusnál): minden parancs, amelyet a projekt a ciklus végéig futtat — a `planned` sorok, a `implement_check` / `validate_scan` horgonyra kötött plugin-példányok (`.alespec-plugins/instance/*/config.json`), a tesztkeret —, szerepel a `[P-BUILD]` `<field:f_build_consumers>` listáján, és van mögötte tervezett függőség vagy build-plugin, vagy `nem ebben a ciklusban — <ok>`.
- **A kidolgozott spec-artefaktumok CSONKÍTÁS NÉLKÜL jöttek át? (KX3)** — Menj végig a spec kód-blokkjain (OpenAPI/JSON/YAML/SQL/payload) és hibamátrixain (a teszt-forgatókönyveket a `03b` viszi át): mindegyik **szó szerint, teljes egészében** szerepel a plan-ben? Nincs összevont lépés, mezőnév-felsorolásra cserélt payload, szabad szövegre cserélt tábla, sem „lásd a spec-et" / „a többi eset hasonlóan" hivatkozás? **A plan érintett szekciója nem rövidebb a spec forrás-szekciójánál** — ha mégis, meg tudod nevezni, hova került át a többi?
<!-- ANCHOR:qc-code-inputs -->
- **A `cycle-design-input.md` feldolgozva? (CD1)** — Ha a fájl létezik és van benne érdemi tartalom, beolvastad, és minden technikai/eljárás-jellegű tételének van követhető sorsa: **szó szerint, önhordóan** beépült a `plan.md`-be (nem hivatkozásként!), vagy átkerült a `tasks-`/`validate-input-from-prev.md`-be, vagy `Knn` kérdés lett, vagy a 02-be visszairányított spec-hiányosság. A fájlt **nem** írtad át?
- **A `plan-input-from-prev.md` minden tétele lezárva? (IP1)** — Ha a fájl létezik, nem maradhat benne `[ ]` tétel: mindegyik vagy beépült a `plan.md`-be (a megjegyzés mutatja, hova), vagy explicit indokkal elvetett.
- **A plan-ből kihagyott, de értékes infó át lett adva? (IP1)** — Task-szintű előkészítő lépés a `tasks-input-from-prev.md`-be, validálás-specifikus futtatási előfeltétel a `validate-input-from-prev.md`-be került?
<!-- ANCHOR:qc-code-checks -->
- Minden szükséges schema artifact azonosítva és a táblázatban szerepel?
- **Adatbázis módosítások:** Ha a ciklus sémaváltozást/új entitást hoz be, meg van-e tervezve és dokumentálva a migrációs és rollback (visszaállítási) forgatókönyv?
- Minden schema artifact státusza `<status:reviewed>`? (Ha van `<status:review_required>`, a plan nem zárható le.)
- **Constitution Check (SK4):** minden plan-döntés (tech stack, naming, struktúra, merge stratégia, biztonság) összhangban van a `conventions.md`-vel?
  - **Kis eltérés** (pl. egy elnevezés finomítása): vedd fel a `plan-questions.md`-be, és kérdezz rá a felhasználótól.
  - **Súlyos eltérés** (alapvetően ütközik a konvenciókkal): **STOP**, vissza a `02` vagy `00` fázishoz a konvenció felülvizsgálatára.
<!-- ANCHOR:qc-code-writer -->
- **🔴 A kód-terv kapuja lefutott, és a nyoma bent van? (GS2/a)** — A lezárás előtt tényleg lefuttattad az `analyze-gate-check.py --plan-code-only`-t, `0`-t adott, és az eredménye **két helyen** látszik: a `plan.md` fejlécének `**<field:f_gate_code>:**` sorában és a fázis-záró válaszod `ANALYZE-GATE: …` sorában? A státusz-mező önbevallás — a `03b` belépő kapuja ugyanezt a kaput **újra lefuttatja**, tehát a valótlan bélyeg egy fázissal később úgyis kiderül.
- **🔴 A teszt-szekciókat NEM te írod.** A `<sec:testing_strategy>`, a `<sec:plan_test_scenarios>`, a `<sec:machine_run_table>`, a `<sec:e2e_infrastructure>`, a `<sec:regression_impact>` és a `<sec:test_specification>` szekciót **meg sem nyitod**, és nem írsz `TS-NN` / `TC-NN` azonosítót. Ha a spec tesztesetei „kikéredzkednek", azok a `03b` bemenetei — a `<sec:reverse_coverage>` táblába felveheted a hozzájuk tartozó sort, a forgatókönyvet nem. **Miért kapu ez:** a fél-kész teszt-szekció **rosszabb az üresnél**, mert a `03b` `TS7`-konverziója egy már meglévő, hibás szerkezetet másolna tovább — pontosan azt a hibát, ami miatt ez a fázis kettéhasadt.
<!-- ANCHOR:qc-code-close -->

Ha bármelyikre nem teljesül a feltétel (vagy hiányzik valami), egészítsd ki a plan-t, mielőtt lezárod.

---

## Lezárási kapu — a kód-terv önhordósága, koordinátái és scope-ja (TP2-code)

> **Ezt a listát a `<status:ready_for_test_plan>` státusz ELŐTT, tételesen le kell futtatnod, és a válaszodban ki kell írnod a kipipált listát.** Nem „érzésre" — minden pontnál nevezd meg, **hol** teljesül (szekció, `[P-…]` ID), vagy hogy miért nem értelmezhető ebben a ciklusban. **Egyetlen `[ ]` maradék esetén a kód-terv nem zárható le** — javítsd, és futtasd újra a listát.

```
<!-- INCLUDE:lang/quality-check-plan.md#TP2-code -->
```

**Miért kapu ez, és nem checklist-sor:** a `03b` a te kimenetedből dolgozik, és a `TA1` adatlapok, a `TS-NN` hívások és a gépi futtatási tábla **literál értékei** innen jönnek. Egy hiányzó koordináta itt még egy sor; a teszt-tervben már egy egész forgatókönyv találgatásra épül — és a `03b` belépő kapuja úgyis visszaküld ide.
