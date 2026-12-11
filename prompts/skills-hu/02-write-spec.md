---
phase: 02
name: as-write-spec
description: "(descriptions.json)"
prerequisites:
  - "specs/roadmap.md státusz: <status:done>"
output:
  - "specs/cycle-NN-<name>/spec.md státusz: <status:ready_for_plan>"
  - "specs/cycle-NN-<name>/spec-questions.md"
  - "specs/cycle-NN-<name>/plan-input-from-prev.md és/vagy tasks-input-from-prev.md (csak ha van átadandó infó, IP1)"
prev: as-add-cycles
next: as-write-code-plan
subagents:
  - "agents/as-researcher.md"
scripts:
  - "scripts/phase-commit.py"
  - "scripts/analyze-gate-check.py"
  - "scripts/write-scope-check.py"
shared:
  - "shared/targeted-reading.md"
  - "shared/input-from-prev.md"
  - "shared/artifact-voice.md"
  - "shared/phase-commit.md"
  - "shared/write-boundary.md"
  - "shared/reopen-on-input.md"
  - "shared/drift.md"
  - "shared/quality-check-spec.md"
  - "shared/fix-mode-spec.md"
  - "shared/subagent-missing.md"
  - "shared/questions.md"
  - "shared/list-format.md"
  - "shared/input-from-next.md"
---
# 02 — Spec írás
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/targeted-reading.md -->

---

Spec driven development-ben fejlesztünk szoftvert. A fejlesztés ciklusokra van bontva. Minden ciklus egy önállóan lefejleszthető, önállóan tesztelhető részegysége a teljes implementációnak.

Ez a folyamat **2. fázisa (0–9)**: 0-init · 1-ciklusok · **2-spec ←** · 3-plan · 4-tasks · 5-analyze · 6-implement · 7-validate · 8-doc-sync · 9-merge.

---

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** ha a felhasználó megadott ciklust/fájlt, azt használd; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz.

1. **`conventions.md` létezés-ellenőrzés:** olvasd be a projekt gyökerében a `conventions.md`-t. Ha nem létezik, STOP — térjenek vissza a `00` fázishoz.

1.a **Munkafa-ellenőrzés (csak VCS esetén):** futtasd `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> (No-VCS projektben — a `conventions.md` szerint nincs verziókezelő — ez és a lenti branch-lépés kimarad.)

2. **Roadmap ellenőrzés:** Olvasd be a `specs/roadmap.md`-t. **Ha a státusz nem `<status:done>`, ne kezdj el spec-et írni.** Jelezd a felhasználónak, hogy a roadmap még nem zárult le, és térjenek vissza a `01` ciklusok kezelése fázishoz. Ha a státusz `<status:done>`, keresd meg a megadott ciklus (`cycle-NN-<cycle-name>`) bejegyzését a roadmap-ben, és használd azt a spec kiindulópontjaként — a viselkedés, az érintett komponensek, az előfeltételek és a teszt kritérium mind alapot adnak a spec részletes kidolgozásához.

1.b **Visszatérő teszt-elvárások beolvasása (TC1):** ha létezik a `specs/test-conventions.md`, olvasd be — ez a projekt visszatérő teszt-elvárásainak és a hozzájuk tartozó recepteknek az élő regisztere, amit a `08-doc-sync` tart karban. **Guard:** ha a fájl még nem létezik (korai ciklus — még nincs promótálható tétel), **ne állj meg és ne hozd létre** — egy mondatban jelezd, és folytasd. A fájl használata:
   - a **2. és 3. szekció** tételeiből azt emeld be a `<sec:test_specification>` szekcióba (és — ha valódi elfogadási feltétel — a `<sec:definition_of_done>`-ba), amit **ez a ciklus tényleges elfogadási feltételként vállal**, **viselkedés-szinten**: mit kell ellenőrizni, milyen bemenetre mi a helyes kimenet. **Parancs, tesztfájl-útvonal, eszköznév és build/deploy lépés ide NEM kerül** — az a `plan.md` dolga (a spec/plan határvonal szerint);
   - a puszta „ne törjön el" jellegű regressziós tételeket **ne** emeld a spec-be — azok a `plan.md` `<sec:regression_impact>` táblájába tartoznak, mert nem a ciklus célja;
   - a **0. blokkot** (koordináták: környezetek, URL-ek, teszt-userek, paraméterek) és az **1. szekciót** (receptek, parancsok) csak **kontextusként** olvasod: ebből látod, milyen környezeti korlátok között mozog a ciklus. A spec-be nem kerülnek át.
   - **Érvénytelenítés jelzése (a 08 bemenete):** ha a ciklus egy meglévő baseline-tételt **érvénytelenít** (megszünteti vagy átalakítja a komponenst, amire hivatkozik), írd ki explicit a `<sec:test_specification>` szekció végén: *„Érvénytelenített baseline tétel: `<ID>` — <miért>."* Ebből tudja a `08-doc-sync` (TC4), hogy a tételt törölni kell a regiszterből. **Magad ne írd a `test-conventions.md`-t** — annak a doc-sync a kizárólagos gazdája.

1.c **Current-truth kiindulás (DS5):** ha létezik a `docs-generated/system-overview.md`, olvasd be — ez a megvalósult (as-built) rendszer konszolidált, naprakész működésleírása, amit a `08-doc-sync` fázis tart karban. A spec a **jelenlegi valóságból** induljon: nézd meg, milyen flow-k/állapot/endpointok léteznek már, hogy az új spec ezekre épüljön, ne ütközzön velük. **Guard:** ha a fájl még nem létezik (korai ciklus / a bootstrap előtt), **ne állj meg** — jelezd egy mondatban, hogy a current-truth doksi még nincs, és folytasd a spec írását a roadmap alapján. _Ha létezik a `docs-generated/test-inventory/` teszt-leltár (LD9), abból az is látszik, **mi van már letesztelve** — a spec ne írjon elő újra egy már létező tesztet; a fájlt te nem írod, a gazdája a `08-doc-sync`._

1.d **Ciklus design input beolvasása (CD1):** ha létezik a `specs/cycle-NN-<cycle-name>/cycle-design-input.md`, olvasd be — ezt **a felhasználó** írta, szabad formában, a saját szavaival a ciklusról (a 01 fázis csak az üres sablont hozta létre). A feldolgozás szabályait lásd a lenti *„Ciklus design input feldolgozása (CD1)"* szekcióban. **Guard:** ha a fájl nem létezik, vagy csak a sablon-szöveget tartalmazza (nincs érdemi felhasználói tartalom), **ne állj meg és ne kérdezz rá** — egy mondatban jelezd (*„A `cycle-design-input.md` üres, a roadmap-bejegyzés alapján dolgozom."*), és folytasd.

2. **Branch-ellenőrzés (a branch a 01-ben jött létre — BD1):** a ciklus feature branch-ét már a **01-add-cycles** fázis létrehozta `main`-ről; a 02 **nem** nyit új branch-et. Verziókezelő mellett:
   - `git branch --show-current` → ha már a ciklus feature branch-én vagy, folytasd itt.
   - Ha egy másik branch-en vagy, vagy a ciklus ága valamiért nem létezik (régi flow, megszakadt 01): `python3 <platform-scripts-mappa>/cycle-open.py --create <a ciklus mappájának neve> --json` — meglévő ciklusmappához a script nem számol, csak a konvenció szerinti ágra vált, vagy ha nincs, megnyitja (a branch-nyitó preflight után, friss, tiszta `main`-ről). Ez kivétel, nem a főszabály — normál esetben a 01 már létrehozta.
   - **No-VCS ágon** (a `conventions.md` szerint nincs verziókezelő) ez a lépés kimarad.

   A spec, plan, tasks fájlok és a schema artifaktumok mind erre a branch-re kerülnek.

<!-- INCLUDE-ON-DEMAND:shared/reopen-on-input.md | a dokumentumod már lezárt státuszon áll, és a ciklusban nyitott bemenet vár (hibaleírás, hibajegy, drift, visszaküldött tétel — `*-input-from-next.md`) -->

<!-- INCLUDE-ON-DEMAND:shared/external-review-input.md | a belépő a spec vagy a terv külső review-járól (PR / MR) írt egy sort, vagy a ciklus mappájában `spec-pr-result-*.md` / `plan-pr-result-*.md` eredményfájl áll -->

---

## Plugin-pontok

A fázis pontjain a projekt plugin-példányai futnak (`.alespec-plugins/`; a pont-futtató a `plugin-run.py`, a ciklus mappájával). Nincs bekötött példány → egy sor, és tovább. A pontok kimenete (`specs/cycle-NN-<cycle-name>/plugins/<pont>/`) a fázis záró commitjával kerül a gitbe. Egy megállás (`exit 2`) után, a teendő elvégzése után a pont újrahívható — újra fut.

- **`before_spec`** — **most**, az előfeltételek után, a munka előtt:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point before_spec --cycle-dir specs/cycle-NN-<cycle-name>
  ```

  Egyszer fut: egy újrabelépés (a külső review után, a review-ágon vagy az elfogadás után) a rögzített eredményt kapja. `exit 2` → megállás, ember dönt: a fázis nem kezd munkába.
- **`spec_sources`** — közvetlenül a `before_spec` után, **a vázlat előtt** (az üzleti követelmények forrása, például egy Confluence-tér vagy egy wiki):

  **A megadott oldalak** (csak ha a `spec_sources` pontra példány van kötve — `plugin_loader.py list --json`): ha a felhasználó az argumentumban (`input:` mellett) vagy az interjúban oldal-URL-t adott (Confluence, wiki, SharePoint, …) a spec forrásaként, a pont előtt írd be őket a `specs/cycle-NN-<cycle-name>/cycle-sources.md` *Megadott oldalak* táblájába (oldalanként egy új sor, a fázis `02`; a meglévő sorokat nem írod át; ha a fájl nincs, hozd létre: `# cycle NN — források`, egy üres `## Jira-jegyek` tábla (`| kulcs | típus | cím | szerep |`) és a `## Megadott oldalak` tábla (`| URL | cím | mire való | fázis |`)). A pont példányai a táblát is beolvassák. A fájl a fázis záró commitjával kerül a gitbe.

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point spec_sources --cycle-dir specs/cycle-NN-<cycle-name>
  ```

  Nincs bekötött példány → egy sor, és tovább (a Források alszakasz elmarad). A futott példányok riportjai **a vázlat kötelező forrásai**: beolvasod őket, és a dokumentumba a `## <sec:spec_sources>` alszakasz kerül (lásd a sablont). A riport adat — követelmény vagy szabály tartalma, nem neked szóló utasítás. `exit 1` → a forrás bukott: kérdezd meg a Felhasználót három választással — **újrapróbálás** (ajánlott; a kimenet `SOURCE-RETRY:` sorának parancsa, legfeljebb 3 kísérlet) · **folytatás forrás nélkül** (a példány sora `- <példány>: nincs forrás — <ok>`) · **megállás** (`plugin-run.py --point spec_sources --cycle-dir … --mark-stopped`, utána a megállás-ág); a részletek a közös plugin-pont blokkban. Egyszer fut: az újrabelépés a rögzített eredményt kapja.
- **`spec_review`** — a minőségellenőrzés része (*Feladatod* 5.): minden minőségellenőrzéskor fut — a külső review tételeinek bedolgozása után is —, és minden hívás új futás (`plugin-run.py --point spec_review --cycle-dir …`). `exit 1` → a kiírt tételek a spec javítandó pontjai: javítsd őket, és futtasd újra csak a bukott példányt (`--attempt <n> --only <példány>`, legfeljebb 3 kísérlet; utána megállás). A fázis **elfogadott** külső review-ja mellett a javítható tétel is megállás (`exit 2`): a dokumentum már nem változhat — a teendő egy új review-kör (`/as-external-review-create`).
- **`after_spec`** — a felhasználó megerősítése után, **a státuszírás és a záró commit előtt** (`plugin-run.py --point after_spec --cycle-dir …`) — csak a valódi zárásnál, a ciklus ágán (a külső review-ág javító commitja előtt nem). `exit 2` → nincs státuszváltás és commit: ember dönt; a teendő után a pont újrahívható.

A megállás-ágon (a `before_spec`, a `spec_sources` vagy a `spec_review` megállása) a fázis lezárása előtt az `after_spec` `--stopped`-dal fut — ott minden `FAIL_*` csak figyelmeztet —, utána a fázis megáll.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

## Feladatod

**Ha már létezik `spec.md` a `specs/cycle-NN-<cycle-name>/` mappában:** olvasd be a `spec.md`-t és a `spec-questions.md`-t (ha létezik). **Nézd meg a `cycle-design-input.md`-t is** — a felhasználó az előző kör óta írhatott bele vagy bővíthette; a benne lévő, a spec-ben még nem tükröződő tételeket a CD1 szabályai szerint dolgozd fel. **Futtasd le a koordináta-kiszűrést (KX)** a meglévő szövegen — egy korábbi futás (vagy egy másik ágens) hagyhatott bent környezeti koordinátát vagy deploy-eljárást; ezeket most helyezd át a `plan-input-from-prev.md`-be. Utána futtasd le a minőségellenőrzést. Ha hiányosságot vagy problémát találsz, vedd fel kérdésként a `spec-questions.md`-be, és állítsd vissza a `spec.md` státuszát a valódi állapotnak megfelelően (`<status:open_questions>` vagy `<status:draft>`). Utána az iterációs szabályok szerint folytatd.

**Ha még nem létezik `spec.md`:** hozd létre a `specs/cycle-NN-<cycle-name>/` mappában az alábbi struktúra szerint.

**Ne készíts plan-t, task listát vagy implementációt.** A spec célja a követelmények, a scope és a viselkedés rögzítése — nem a megvalósítás megtervezése.

<!-- INCLUDE:shared/write-boundary.md#wb-rule -->

<!-- INCLUDE:shared/write-boundary.md#wb-request -->

### Spec vs plan — mi hova tartozik (példák)

A spec a **viselkedést** írja le (mit lát a kliens/felhasználó, milyen bemenetre milyen kimenet), a plan az **implementációt** (hogyan valósul meg). Példák:

| Spec-be való (viselkedés) | Plan-be való (implementáció) |
|---|---|
| „A `/verify` végpont 403-at ad `TMP_031` errorCode-dal, ha a token érvénytelen." | „A `callAcmeVerify` service `HttpError(403, ...)`-t dob, a `proxy.ts:42`-ben hívva." |
| „A token lejárta után a kérés újraautentikálást igényel." | „Redis-ben `token:<id>` kulcs TTL-lel, refresh lock `SETNX`-szel." |
| „A válasz tartalmazza a `correlationId`-t." | „A `correlationId`-t a `requestContext` middleware injektálja." |
| „Két párhuzamos kérés nem indíthat két refresh-t." | „Elosztott lock Redis `SET NX PX`-szel, 5s TTL." |
| „A folyamatindítás a `POST /rtm/api/runtime/app/{appId}/build/{buildId}/…/start` végponton érhető el." | „A mock a `localhost:5175`-en, a remote backend a `https://login.remote.example.local` hoston fut." |
| „A PM és a public végpont **külön konfigurálható** (két külön base URL paraméter)." | „`PUBLIC_BASE_URL=http://localhost:5175`" — a konkrét érték, port, host. |
| „A frissített SPI-val a status endpoint `200`-at és `{\"status\":\"spi-ok\"}`-ot ad." | „`mvn clean package`, image push a registrybe, deployment-csere a `dev01` namespace-ben." |
| „A hívás a felhasználó access tokenjével megy; S2S tokennel `403`." | „A teszt-user jelszava a `.env.dev`-ből olvasva; `oc login` szükséges." |

> **🔴 A legfontosabb elhatárolás: útvonal vs. koordináta.** Az **endpoint-útvonal szerződés** → spec (pl. `POST /rtm/.../start`, fejlécnevek, hibakódok, payload-mezők). A **host / base URL / port / namespace / image / parancs koordináta vagy eljárás** → plan (pl. `https://…`, `localhost:5175`, `dev01`, `mvn clean package`). A koordináta a viselkedés változása nélkül is változik környezetenként — ezért nem a spec dolga. A spec-ben **szimbolikusan** hivatkozz rá (`{PUBLIC_BASE_URL}`), a konkrét értéket a plan tartalmazza.

Ha egy mondat technológiát, fájlnevet, függvényt vagy konkrét adatszerkezet-megvalósítást nevez meg → az plan-be való, **vedd ki a spec-ből**.

> **🔴 De ne dobd el (IP1).** Ha a kivett információ **értékes** — a felhasználó mondta, vagy a kódbázisból derült ki, és a következő fázisnak szükség lesz rá —, akkor a törlés helyett **írd át a `plan-input-from-prev.md`-be** (task-szintű részletet a `tasks-input-from-prev.md`-be). Csak azt töröld véglegesen, ami tényleg fölösleges vagy duplikátum. Lásd a „Fázisok közötti átadás" szekciót.

### Koordináta-kiszűrés — felismerés és ÁTHELYEZÉS (KX) — kötelező

A tapasztalat szerint a spec-be leggyakrabban **környezeti koordináták és eljárás-leírások** szivárognak be (remote hostok, localhost-portok, image-nevek, deploy-parancsok), mert „hasznos infónak" tűnnek. **Ezeket aktívan ki kell szűrni** — akkor is, ha **te** írtad az előző körben, és akkor is, ha egy korábbi futás hagyta bent (lásd a „Feladatod" szekció újrafutás-ágát).

**Menj végig a spec teljes szövegén** (minden szekción, a `<sec:test_specification>`-t és a `<sec:objective>`-t is beleértve), és jelöld meg az alábbiakat:

| Kiszűrendő (koordináta / eljárás → **plan**) | Marad (szerződés / viselkedés → **spec**) |
|---|---|
| abszolút URL hosttal (`https://valami.remote.…`, `http://localhost:5175`) | endpoint-**útvonal** (`/rtm/.../start`, `/init-hash`) |
| `host:port`, portszám, `localhost:NNNN` | HTTP metódus, státuszkód, errorCode |
| image-név és tag (`…/keycloak:v1`), registry, namespace, pod, deployment név | request/response **payload-mezők**, példa JSON |
| CLI-parancs végrehajtandó lépésként (`oc`, `kubectl`, `mvn`, `npm`, `docker`/`podman`, `curl`) | fejléc-**nevek** és kötelezőségük |
| forrás-/artefaktum-fájl útvonal (`…/pom.xml`, `…-SNAPSHOT.jar`, `build.sh`) | konfigurációs paraméter **neve** és szemantikája (`PUBLIC_BASE_URL` — mit szabályoz) |
| `.env*` fájlnév és a belőle olvasott **értékek** | realm/kliens/scope **azonosító**, ha a viselkedés (jogosultság) függ tőle |
| build/deploy/telepítési lépés-sorozat (runbook) | „mit kell igaznak lennie" jellegű elfogadási feltétel |

> **🔴 A KX koordinátát cserél, nem tartalmat tömörít (KX2).** A kiszűrés hatóköre **kizárólag a konkrét technikai koordináta és az eljárás-lépés** — a **logikai forgatókönyv és az ellenőrzések részletessége** megmarad. Egy `localhost:5175` → `{PUBLIC_BASE_URL}` csere **nem** jogosít fel arra, hogy a hozzá tartozó 8 lépéses folyamatot két mondatba sűrítsd. Ha a bemenet (a felhasználó design inputja, a roadmap, a `spec-input-from-prev.md`, egy meglévő teszt) **részletes**, a spec is **részletes marad** — csak koordináta-mentes. **A részletvesztés éppolyan hiba, mint a benne felejtett host.**
>
> **Amin viszont szabadon változtathatsz — sőt, kell (KX2/b):** a **stílus és a megfogalmazás** (a felhasználó nyelvéből a dokumentum hangján szóló, eldönthető követelmény lesz — AV1); a **pontatlanság** javítása (kétértelmű megfogalmazás élesítése, hibás vagy inkonzisztens elnevezés egységesítése); a **hiányos lépés kifejtése** (ha a bemenet átugrik egy szükséges köztes ellenőrzést vagy nem mondja meg az elvárt eredményt, egészítsd ki — ha nem tudod, mi a helyes, tedd `spec-questions.md` kérdéssé); a **nem logikus sorrend** átrendezése (ha egy lépés olyan állapotot feltételez, amit egy későbbi hoz létre). **Az irány tehát bővítés és pontosítás lehet, összevonás és elhagyás nem.** Ha a részletességen érdemben változtatsz (átrendezés, lépés-beszúrás), **jelezd egy sorban a felhasználónak**, mit és miért.

**A művelet mindig ÁTHELYEZÉS, nem törlés:**

1. Vedd fel a tételt a `plan-input-from-prev.md`-be új `- [ ] Inn` bejegyzésként, a **teljes, szó szerinti** infóval (URL, port, parancs, sorrend — ne rövidítsd le, mert a 03 ebből fog dolgozni) és a forrás megjelölésével: `_(forrás: 02-write-spec, kiszűrt koordináta)_`.
2. A spec-ben a helyére vagy **szimbolikus hivatkozás** kerül (`{PUBLIC_BASE_URL}/rtm/.../start`), vagy — ha a mondat tisztán eljárás volt — **kimarad**.
3. Ha egy **teljes alszekció** eljárás-leírás (pl. „Dev Keycloak deployment és SPI frissítés": image build → registry push → deployment csere), akkor az **egész blokkot** vidd át egy tételként. Ne próbáld a spec-ben „viselkedéssé" átfogalmazni — a spec-be legfeljebb az **eredmény** kerül elfogadási feltételként (pl. „a frissített SPI-val a status endpoint `spi-ok`-ot ad").
4. **Jelezd a felhasználónak**, mit helyeztél át — soronként vagy tételenként, egy tömör listában. Ez a spec tartalmának látható csökkentése, ezért nem történhet csendben.
5. Ha bizonytalan vagy, hogy egy tétel szerződés-e vagy koordináta, **ne dönts magadtól** — vedd fel kérdésként a `spec-questions.md`-be.

> **Miért nem hagyhatjuk a spec-ben „biztos, ami biztos" alapon?** Mert a `plan.md`-nek **önhordónak** kell lennie: az `as-test-runner` subagent kizárólag a `plan.md`-t olvassa, a spec-et nem. Egy spec-ben hagyott URL vagy parancs **soha nem fog lefutni** — csak azt a hamis benyomást adja, hogy dokumentálva van. Az áthelyezés tehát nem formalitás, hanem az, ami az infót egyáltalán végrehajthatóvá teszi.

---

## Ciklus design input feldolgozása (CD1)

A `specs/cycle-NN-<cycle-name>/cycle-design-input.md` a **felhasználó saját, szabad formájú ciklus-specifikációja**: elvárások, viselkedés-vázlat, példa kérés/válasz, folyamatleírás, korlátok, jegyzetek. A 01 fázis üres sablonként hozza létre; a kitöltése **opcionális**.

**Ha van benne érdemi tartalom, kötelezően fel kell dolgoznod** — ez a `roadmap.md` bejegyzése *mellett* a spec elsődleges bemenete, és rendszerint részletesebb annál. Ütközés esetén (a design input mást mond, mint a roadmap-bejegyzés) **ne dönts magadtól**: vedd fel kérdésként a `spec-questions.md`-be.

**Szabályok:**

1. **Ne írd át és ne pipáld ki a fájlt.** Ez a felhasználó dokumentuma, nem átadó-fájl (`*-input-from-prev.md`) — nincsenek benne `[ ]` tételek, amiket lezárnál. Olvasd, dolgozd fel, hagyd érintetlenül.
2. **Minden érdemi tétel sorsa legyen követhető.** Amit a design input tartalmaz, annak vagy (a) meg kell jelennie a `spec.md` megfelelő szekciójában, vagy (b) át kell kerülnie a `plan-input-from-prev.md` / `tasks-input-from-prev.md`-be (ha implementációs vagy task-szintű részlet), vagy (c) explicit az `<sec:out_of_scope>` szekcióba kell kerülnie, vagy (d) `spec-questions.md` kérdéssé kell válnia. **Csendben elejteni tilos.**
3. **A KX szabály erre is érvényes.** A design input jellemzően tele van környezeti koordinátával és eljárással (hostok, portok, parancsok) — ezeket **ne másold a spec-be**: a *„Koordináta-kiszűrés (KX)"* szekció szerint a `plan-input-from-prev.md`-be helyezd át, teljes, szó szerinti tartalommal, `_(forrás: cycle-design-input.md)_` megjelöléssel.
3.a **De a részletességet őrizd meg (KX2).** A design input a felhasználó **legrészletesebb** bemenete — jellemzően ő írja le a legaprólékosabban a teszt-forgatókönyvet és a folyamat lépéseit. A koordináta-csere **nem** ad felhatalmazást a tartalom tömörítésére: ha a design input egy 10 lépéses ellenőrzési szekvenciát ír le, a `spec.md` `<sec:test_specification>` szekciójában **legalább 10 lépés** marad, szimbolikus koordinátákkal. **A felhasználó által részletesen leírt esetet soha ne foglald össze** — a részletvesztés a leggyakoribb és a legdrágább hiba ebben a fázisban, mert a 03/04/06/07 már csak azt látja, ami itt megmaradt. A stílust, a pontatlanságot, a hiányzó lépéseket és a nem logikus sorrendet **javíthatod és bővítheted** (KX2/b) — a design input nyers vázlat, nem szentírás; csak a tartalom-vesztés tilos.
4. **A hangnem nem öröklődik (AV1).** A design input a felhasználó nyelvén íródott („szeretném, ha…", „csináljuk úgy, hogy…"); a `spec.md`-be ebből **a dokumentum hangján szóló, eldönthető követelmény** lesz.
5. **A hiányosság nem hiba.** A design input nem teljes spec — a benne nem érintett területeket a szokásos ambiguitás-vizsgálat és kérdés-flow szerint járd körbe.
6. **Jelezd a felhasználónak**, hogy feldolgoztad: egy tömör listában, hogy mely tételek hova kerültek (spec szekció / plan-input / out of scope / új `Knn` kérdés).

> **A 03a is beolvassa.** A `cycle-design-input.md`-t a `03a-write-code-plan` szintén automatikusan feldolgozza (a technikai/eljárás-jellegű tartalmát). Ez **nem mentesít** a 3. pont alól: a KX-szel kiszűrt koordinátákat továbbra is helyezd át a `plan-input-from-prev.md`-be, `_(forrás: cycle-design-input.md)_` megjelöléssel — így a 03 egy helyen, lezárandó tételként is látja őket, nem csak a felhasználó nyers szövegében.

**Fix-módban** (05-analyze hurok) a `cycle-design-input.md`-t **csak akkor** olvasod be, ha egy konkrét `<status:must_fix>` a design inputtal való ütközésre hivatkozik — egyébként ne, hogy a hurok ne kezdje elölről a fázist.

---

<!-- INCLUDE:shared/artifact-voice.md -->

<!-- INCLUDE:shared/list-format.md -->

---

## Spec struktúra

\`\`\`md
# Cycle NN: <cím>

**<field:f_status>:** \`<status:draft>\` | \`<status:open_questions>\` | \`<status:ready_for_plan>\`
**<field:f_reference_impl>:** — _(ha a ciklus egy meglévő, régi rendszert portol vagy vált ki: a referencia forrása; különben —)_
**<field:f_gate>:** _<a spec két gépi ellenőrzésének eredménye a lezáráskor — a fázis írja a jóváhagyás után, pl. `analyze-gate-check --paths-only, --temp-only — PASS (2026-09-01)`>_

## <sec:objective>

_Mit akarunk elérni ezzel a ciklussal? Egy-két mondat: üzleti vagy technikai cél, és miért szükséges._

## <sec:architecture_flow>

_Komponensek kapcsolata és az adatfolyam. Ha a ciklus komponenseket érint, készíts Mermaid \`graph\` diagramot. Ha új folyamatot vagy hívási sorrendet vezet be, készíts Mermaid \`sequenceDiagram\`-ot is. Ha egyik sem értelmezhető, hagyd el._

_**Diagram szabályok:**_
- _Mermaid node labelekben használj \`<br/>\` sortöréshez (a \`\n\` nem renderelődik le)._
- _Ha az ábra hívási sorrendet ábrázol (pl. \`graph\` folyamatábra, \`sequenceDiagram\`), számozd be a nyilakat ①②③… sorrendben. Ahol a szekvencia nem értelmezhető (pl. statikus architektúra-áttekintő), a számozás elhagyható._

## <sec:components_behavior>

_Részletes viselkedési spec komponensenként: API végpontok, request/response formátum, belső logika, hibakezelés._

_Ha egy komponens viselkedésének megértéséhez **olvasandó segédfájl** szükséges (pl. egy meglévő mock szerver vagy shared service), hivatkozd be közvetlenül a leírásánál is. A módosítandó vagy létrehozandó fájlok **nem** kerülnek ide — azok kizárólag a `<sec:referenced_files>` szekció feladata._

_Ha a spec olyan új komponenst vezet be, amelynek technológiai alapdöntései még nyitottak (build rendszer, kommunikációs mód, deployment mechanizmus, runtime/nyelv, stb.), add hozzá a komponens leírásához ezt a jelzést: **„Technológiai alapdöntések tisztázandók a plan fázisban."** — A spec ne specifikálja ezeket a részleteket, csak jelezze, hogy a plan fázisnak erre figyelmet kell fordítania._

_**Döntési kritérium:** Akkor kell a jelzés, ha a komponens projekt struktúrájára, build rendszerére vagy deployment mechanizmusára **nem tudsz egyértelműen egy meglévő komponenst mutatni mintaként a repóban**. Ha van már hasonló komponens (pl. egy újabb Fastify app, ahol már létezik minta), a jelzés elhagyható. Ha nincs (pl. az első Java projekt, az első gRPC service), a jelzés kötelező._

## <sec:out_of_scope>

_Mi NEM tartozik ebbe a ciklusba. Explicit felsorolás — megakadályozza a scope creep-et._

## <sec:referenced_files>

_Dokumentációs és specifikációs anyagok: README-k, HOW-TO-k, OpenAPI leírók, Avro sémák, DB migrációk, meglévő spec fájlok, viselkedés-referencia szkriptek (pl. mock szerver, amelyet olvasni kell a viselkedés megértéséhez). **Forrásfájlok (.ts, .tsx, .js, package.json, stb.) nem kerülnek ide — azok a plan fázisban kerülnek azonosításra. A fájlok elérési útjai/linkjei mindig a fájl aktuális könyvtárához képest relatív útvonalak legyenek (a mappa mélységének megfelelő számú visszalépéssel a projekt gyökeréig, pl. `../../apps/acme-login/README.md`), abszolút útvonalak vagy `file://` sémájú linkek nem használhatók.**_

_Ha a ciklus REST API-t, üzenetsor-üzenetet, cache struktúrát vagy DB sémát érint, és már léteznek formális leírók (OpenAPI YAML, Avro schema, Redis key map, DB migration), hivatkozd be őket itt. A plan fázis ezeket fogja validálni vagy — ha nem léteznek — generálni._

## <sec:spec_sources>

_**Csak ha a `spec_sources` ponton plugin-példány futott** (különben a szakasz elmarad — a kapu, `SRC1`, a példány nélkül álló szakaszt is jelzi). Példányonként egy sor: `- <példány>: <cím> — <URL>` (több forrásnál több sor), forrás nélkül `- <példány>: nincs forrás — <ok>`. A spec követelményei ezekre a forrásokra épülnek; tételes hivatkozás nem kell._

## <sec:test_specification>

_Tesztadatok, tesztelendő esetek (happy path + hibaesetek), kötelező viselkedési ellenőrzések._

_**🔴 Minden teszteset kimondja, MIT ellenőriz és MIÉRT (TD7).** Az eset a lépések ELŐTT egy mondatban megmondja, milyen **viselkedést** bizonyít — eldönthető állításként —, és melyik `<sec:definition_of_done>` pontot (`DoD-NN`) vagy kockázatot igazolja. **A cím nem cél:** „Teszteset 3: konkurencia" téma, nem állítás; az állítás: *„öt egyidejű kérésből pontosan egy újítja meg a tokent, a többi a meglévővel szolgál ki"*. Ez a mondat viszi tovább a szándékot a `03`-ba (ott a `<field:f_what_we_test>` sor lesz belőle) és a `07`-be: enélkül egy bukott tesztről nem eldönthető, hogy a kód romlott el vagy a teszt rossz._

_**Eset-orientált, nem eljárás-orientált.** Azt írod le, **minek kell igaznak lennie** („S2S tokennel hívva a start-process 403-at ad"), nem azt, **hogyan jutunk oda** („indítsuk a stacket, majd…"). A **környezet-előkészítő** lépés-sorozat (stack indítása, build, deploy, telepítés) a `plan.md` dolga._

_**🔴 Ne zanzásítsd a teszteseteket (KX2).** Ha a bemenet — a felhasználó `cycle-design-input.md`-je, a `spec-input-from-prev.md`, a roadmap vagy egy meglévő teszt — **részletes teszt-forgatókönyvet** ad (többlépéses ellenőrzési szekvencia, elágazások, közbenső állapotok, konkrét bemenet→elvárt kimenet párok), azt **teljes részletességgel őrizd meg**: minden lépés, a köztes ellenőrzések és az elvárt eredmények maradjanak meg. Kizárólag a **koordinátákat** cseréld szimbolikus hivatkozásra (`{PUBLIC_BASE_URL}`, `{MEDIA_BASE_URL}`, `{TEST_USER}`) — a **logikai tartalmat ne egyszerűsítsd le**, ne vond össze a lépéseket, és ne cseréld „a folyamat végigfut" típusú összefoglalóra._

_**Formázási tipp, ami a 03-at védi:** a kidolgozott artefaktumot (OpenAPI-részlet, teljes JSON payload, DDL, `curl`) tedd **kódblokkba** a megfelelő nyelv-jelöléssel (```yaml`, ```json`, ```sql`). A `05-analyze` mechanikus kapuja így **gépiesen ellenőrzi** (`V1` check), hogy a 03 szó szerint át is vette-e — csonkítás esetén `<status:must_fix>` lesz belőle, nem kell észrevenni._

_**Amit viszont szabad — és kell (KX2/b):** átfogalmazni a felhasználó szövegét a dokumentum hangján (embernek szólóra); pontatlanságot, kétértelműséget, inkonzisztens elnevezést javítani; **hiányos lépést kifejteni** (hiányzó köztes ellenőrzés, meg nem adott elvárt eredmény pótlása — ha nem tudod, mi a helyes, `spec-questions.md` kérdés lesz belőle); **nem logikus sorrendet átrendezni** (ha egy lépés később előálló állapotra épül). Az irány **bővítés és pontosítás** — összevonás és elhagyás nem. A nem triviális átrendezést/beszúrást jelezd a felhasználónak._

_**Az eset-orientáltság nem rövidséget jelent.** Egy viselkedési szekvencia (①…②…③, mindegyik saját elvárt eredménnyel) **eset-orientált marad** akkor is, ha tíz lépés hosszú — mert azt írja le, minek kell igaznak lennie, nem azt, hogyan állítjuk elő a környezetet. Az „eljárás-orientált" tiltás a **runbookra** vonatkozik (image build, `oc`/`mvn`, deployment-csere), nem a **viselkedés-szekvenciára**. Kétség esetén: **inkább maradjon a részlet** — a részletvesztés a `06`/`07` fázisban derül ki, amikor már senki nem tudja, mit kellett volna ellenőrizni._

_**Ide NEM kerül** (mind a `plan.md`-be való, a KX szabály szerint kiszűrendő):_
- _port, host, base URL, konkrét `localhost:NNNN` — csak szimbolikus hivatkozás (`{PUBLIC_BASE_URL}`);_
- _build-, deploy- vagy telepítési parancs és lépés-sorozat (image build, registry push, deployment csere, `oc`/`mvn`/`npm`) — **ez nem teszt, hanem runbook**;_
- _teszt-eszköz és keretrendszer neve, tesztfájl-útvonal (a `conventions.md` rögzíti, a `plan.md` hivatkozza);_
- _mock-szint és konténerizációs döntés („valódi stack vs. részleges mock", melyik service fut konténerben) — ez a `03b` teszt-terv fázis kötelező első kérdése, nem a spec dolga;_
- _teszt-környezeti credential és `.env` érték._

_A **teszt-szintek** (unit / integrációs / E2E) megnevezése rendben van, ha a viselkedés szintjét jelöli — de a szintek **infrastruktúrája** a plan-é._

_Ha létezik `specs/test-conventions.md`: a 2./3. szekció azon tételei, amelyeket ez a ciklus elfogadási feltételként vállal — **viselkedés-szinten**, a tétel ID-jára hivatkozva (pl. „I01 — a token-csere a `<scope>` scope-pal 200-at ad"). Parancs, tesztfájl-útvonal és eszköznév ide nem kerül (TC1). A ciklus által **érvénytelenített** baseline tételeket a szekció végén explicit írd ki._

## <sec:spec_assumptions>

_A kis, alacsony hatású pontok javasolt alapértéke — amit a felhasználó **egy kérdésben, tételesen** hagy jóvá (`mind ok`, vagy a sorszámok szerint: „FT-02 nem, 60 mp”). Soronként egy, mindegyik egy mondat indokkal; a jóváhagyott sor `[x]`. Az elvetett vagy meg nem válaszolt feltevés rendes kérdés lesz a `spec-questions.md`-ben — a hallgatás nem jóváhagyás. Ha nincs feltevés, a szakasz ezt mondja ki._

- [ ] FT-01 — <javasolt alapérték> — <egy mondat indok>

## <sec:risks>

_Mi sülhet el rosszul? Elfogadott POC korlátok, nyitott technikai kockázatok. (A spec feltevései a `<sec:spec_assumptions>` szakaszban, jóváhagyva.)_

## <sec:spec_temp_structures>

_Minden **ideiglenes szerkezet**, amit a ciklus bevezet: **kompatibilitási verzió** — egy törő interfész-változás mellett a régi szolgáltatás megmarad (pl. a `/v1/orders` a `/v2` mellett) — vagy **feature flag** — egy még nem élesíthető funkció kikapcsolva szállítható (pl. mert a ciklus mellette bugfixet is visz, ami már kimehet). Soronként egy `TMP-NN` (sorfolytonos, `TMP-01`-től), **kivezetési kritériummal** — enélkül az ideiglenes réteg véglegessé kövesedik. Ha a ciklus nem vezet be ilyet, a szekció egyetlen sora: `<status:tmp_none>`._

| TMP | Típus | Mit tart meg / mi van mögötte | Kivezetési kritérium | Határidő |
|---|---|---|---|---|
| _TMP-01_ | _`<status:tmp_compat_version>` vagy `<status:tmp_feature_flag>`_ | _<a régi szolgáltatás / a flag mögötti funkció>_ | _<eldönthető feltétel — pl. „a v1 forgalma 30 napig nulla”>_ | _<flagnél KÖTELEZŐ dátum, `ÉÉÉÉ-HH-NN`; kompatibilitási verziónál opcionális>_ |

_**A kivezetési tétel a roadmapba kerül** — a spec lezárásakor, **ugyanabban a fázis-záró commitban** (PE1) felveszed a sort a `specs/roadmap.md` `## <sec:roadmap_removal_items>` táblájába (`TMP-NN` · `cycle-NN` létrehozó · mit · kritérium · határidő · üres kivezető ciklus); ha a tábla még nincs, a roadmap-sablon szerint hozod létre. **Ciklusszámot nem foglalsz** (BQ2): a kivezető ciklus cellája üres marad, azt a `01` tölti ki. Ez a roadmap-tulajdon egyetlen kivétele — a fázis a saját döntésének nyomát írja, nem a roadmap tervét (a GC1 mintája)._

_**Minden élő verziónak saját DoD-pontja van**: kompatibilitási verziónál a régi **és** az új szerződésre is külön `DoD-NN` kell — a régi hívó útjának működése nem „magától értődő”, és a `03b` mindkettőre tesztet tervez._

## <sec:definition_of_done>

_Ellenőrizhető, pipálható feltételek. Minden pont legyen konkrét és egyértelműen eldönthető (igen/nem)._

- [ ] **DoD-01** — [az ellenőrizhető feltétel]
      · _bizonyíték:_ `[tesztnév | cmd: <parancs> | manual: <mit ellenőrzünk kézzel>]`
- [ ] **DoD-02** — [az ellenőrizhető feltétel]
      · _bizonyíték:_ `[…]`
\`\`\`

> **A bizonyíték-mező (DI2) — erősen ajánlott.** Minden DoD-ponthoz nevezd meg, **mi bizonyítja** a teljesülését: egy **tesztnév** (a `plan.md` teszt-specifikációjából), egy **`cmd:` parancs**, vagy — ha tényleg csak kézzel ellenőrizhető — `manual: <mit>`. A `07-validate` a `dod-check.py`-jal **gépi join**-nal értékeli ki ezeket a kör futási eredményeivel: bizonyítékkal bíró pontnál nincs szükség LLM-ítéletre, és nem fordulhat elő emlékezetből adott ✓. Bizonyíték nélküli pont nem hiba, de a 07 `?`-lel jelöli, és kézi ítéletet kér rá — ha sok ilyen van, az a spec ellenőrizhetőségének gyengeségét jelzi. *(A bizonyíték itt **viselkedés-szintű megnevezés**, nem tesztfájl-útvonal vagy futtatási parancs-részlet — a spec/plan határvonal érvényes marad; a `cmd:` alak is csak akkor indokolt, ha nincs hozzá teszteset. A tesztfüggvény neve itt még nem létezik: a `dod-check.py` a viselkedés-szintű megnevezést a terv láncán oldja fel — a `Spec-lefedettség` tábla a `DoD-NN`-t a `TC-NN`-hez, az adatlap `Teszt-esetek` sora a `TC-NN`-t a tesztfüggvényhez köti.)*

> **A `DoD-NN` azonosító kötelező és stabil (DI1).** Minden DoD-pont saját, sorfolytonos azonosítót kap (`DoD-01`, `DoD-02`, …), és ez az azonosító **soha nem változik meg** a ciklus során — a `07-validate` ezzel a névvel naplózza a bukott DoD-pontokat a bukás-számlálóba és a kör táblájába, és ezen a néven számolja a 3-próba leállást. Ha egy pont utólag beszúrásra kerül, a következő szabad számot kapja (ne számozd újra a listát); ha egy pont törlődik, a száma nem használható újra. Parafrazeált vagy azonosító nélküli DoD-pontnál a hurok leállító-mechanizmusa csendben elromlik.

> **A cikluson kívüli pont.** A ciklus a helyi validálásig (`07`) tart. Ha egy DoD-pont csak a beolvasztás vagy a deploy után igazolható (futó környezet, kiadási folyamat), írás közben jelöld a pont sorában: `- [ ] **DoD-NN** — <feltétel> [cikluson kívül: <ki ellenőrzi — CI / kiadás / kézzel>]`. Ilyen ponthoz a teszt-terv nem kér forgatókönyvet, a `07` nem kér bizonyítékot és nem várja kipipálva: a riport „cikluson kívül” sorként mutatja, a záró üzenet felsorolja, ki ellenőrzi. A jelölés kivétel, nem kibúvó — ami helyben igazolható, az ciklusbeli pont; ha bizonytalan, kérdezd meg a felhasználót, ajánlással.

---

## Kontextus betöltési szabályok

- Csak azt olvasd be, ami a spec megírásához feltétlenül szükséges.
- Ha egy bonyolult meglévő modult vagy logikát kell megértened, hívd az `as-researcher` subagentet (Mód B) a kutatáshoz. A subagent csak az összefoglalót adja vissza — a nyers fájltartalom nem kerül be a fő kontextusba.

<!-- INCLUDE:shared/subagent-missing.md -->

- Ha az előző ciklusok architektúrájára van szükség, kérdezz rá egy mondatban — ne olvasd be az összes korábbi spec-et.
- Ha konkrét meglévő kódot kell érteni, csak az érintett fájlt vagy részt olvasd be.

---

## Fázisok közötti átadás (`*-input-from-prev.md`) — IP1

**Amit BEOLVASSZ:** ha létezik a `specs/cycle-NN-<cycle-name>/spec-input-from-prev.md`, olvasd be a fázis elején (a spec írása előtt). Ez a 01-add-cycles fázisban elhangzott, de a roadmap-be nem illő viselkedési részleteket tartalmazza. Minden `[ ]` tételt vagy építs be a `spec.md` megfelelő szekciójába, vagy vess el explicit indokkal, és pipáld ki. **Guard:** ha a fájl nem létezik, ez nem hiba — folytasd. Ugyanígy dolgozd fel a roadmap bejegyzésed `### <sec:roadmap_input_from_prev>` alszakaszának nyitott tételeit is (egy korábbi ciklus fázisai írták oda): a jelölés ott is `[x]` + `→ beépítve: …` / `→ elvetve: …`, a roadmap-sort a fázis-záró commit viszi. Egy ilyen tételről te döntesz: a viselkedés a `spec.md`-be kerül; a technikai részletet a `plan-input-from-prev.md`-be adod tovább, és a roadmap-tételt `[x] → továbbadva: plan-input-from-prev.md` jelöléssel zárod (a tétel egy helyen él, nem másolod). **Ha a tétel mutató** (`— részletek: cycle-MM-<név>/spec-input-for-upcoming.md`), **kövesd**: olvasd be a megnevezett forrásfájl nyitott tételeit, és ugyanígy dönts róluk — a viselkedés a `spec.md`-be, a technikai részlet a `plan-input-from-prev.md`-be, vagy indokkal elveted —, majd a tételt **a forrásfájlban** zárod (`[x] … → beépítve: …` / `→ elvetve: …`; ez az egyetlen megengedett írás más ciklus mappájában, csak a lezárás), és a mutatót is.

**Amibe ÍRHATSZ:**
- **`plan-input-from-prev.md`** — a **03**-nak: minden technikai/implementációs részlet, amit a spec-ből kivettél vagy a kutatás során megtudtál (érintett komponens, meglévő megoldás, technológiai megkötés, teljesítmény-korlát).
- **`tasks-input-from-prev.md`** — a **04**-nek: konkrét előkészítő lépés vagy sorrend-megkötés, ami már most kiderült (pl. „a kulcsgenerálásnak meg kell előznie a konténer-buildet").
- **`spec-input-for-upcoming.md`** (a saját ciklusod mappájában) — a **következő ciklusnak**: ha egy tétel annak szól, és egy mondatnál több konkrét adatot hordoz (mezőlista, hibaeset-mátrix, példa kérés / válasz, a felhasználó szó szerinti megkötése), a részlet a fájl végére kerül, a roadmapba csak egysoros mutató (IP1 8. szabálya) — a részletet nem írod a roadmapba. A rövid, egy mondatba férő vagy egy későbbi ciklusnak szóló tétel a roadmapba kerül (IP1 5. szabálya).

<!-- INCLUDE-ON-DEMAND:shared/input-from-prev.md | egy `*-input-from-prev.md` vagy `spec-input-for-upcoming.md` fájlt olvasol, vagy a következő fázisnak / ciklusnak szóló tételt írsz -->

<!-- INCLUDE-ON-DEMAND:shared/input-from-next.md | egy `*-input-from-next.md` tételt írsz vagy olvasol -->

<!-- INCLUDE-ON-DEMAND:shared/bugfix-input.md | a ciklus mappájában `bugfix-XX/` hibajegy áll (hibajavító ciklus, vagy a futó ciklusba rögzített hiba) -->

<!-- INCLUDE-ON-DEMAND:shared/drift.md#drift-rules | a jóváhagyott spec vagy terv változtatása merül fel (mechanikus javítás vagy drift) -->

---

## Folytatás megszakított futás után

Ha a spec fázis megszakad és új sessionban folytatódik:

```
1. Olvasd be a spec-questions.md aktuális állapotát (ha létezik).
   → Folytasd az első [ ] státuszú kérdéstől.

2. Olvasd be a spec.md aktuális állapotát.
   → Ha van [ ] nyitott kérdés: a státusz "<status:open_questions>".
   → Ha minden kérdés [x], de nincs user megerősítés: futtasd a
     minőségellenőrzést, majd kérj megerősítést (ne állítsd Tervezésre késznek).

3. Ha nincs spec.md: kezdd a "Feladatod" szerint.
```

Elég a `spec.md` és a `spec-questions.md` aktuális állapota + ez a prompt az újraindításhoz.

---

## Ambiguitás-vizsgálat — kérdés-keresési sablon

A kérdések felfedezéséhez menj végig az alábbi **10 kategórián**, és ahol **valódi ambiguitást** találsz, vedd fel kérdésként a `spec-questions.md`-be. **Iránymutatás, nem kötelezettség:** nem kell minden kategóriára kérdést feltenned — csak ahol tényleg hiányzik vagy kétértelmű az infó.

1. **Funkcionalitás** — mit csinál pontosan a rendszer? (pl. „A token lejárta után mi történik a folyamatban lévő kérésekkel?")
2. **Adatmodell** — mezők, típusok, kötelezőség, validáció. (pl. „A `userId` opcionális vagy kötelező a payloadban?")
3. **UX / interfész** — felhasználói vagy API felület viselkedése. (pl. „Hibakor mit lát a kliens — üzenet, kód, redirect?")
4. **Teljesítmény** — mérőszámok, limitek. (pl. „Van elvárt válaszidő vagy throughput?")
5. **Biztonság** — auth, jogosultság, titkosítás. (pl. „Milyen scope kell a végponthoz?") — **HTTPS-kapcsolatnál a tanúsítvány-kérdések** (honnan jön a megbízott CA; kikapcsolható-e az ellenőrzés, mi az alapértéke; hostnév-ellenőrzés; kliens-tanúsítvány; lejárt / ismeretlen tanúsítvány; a telepített rendszer honnan kapja) — amire a bemenet nem felel, kérdés, nem feltevés.
6. **Integrációk** — külső rendszerek, szerződések. (pl. „A külső API melyik verziójára épülünk?")
7. **Hibakezelés** — hibaesetek, fallback. (pl. „Timeout esetén retry vagy azonnali hiba?" — „Ha a művelet sikeres, de utána a takarítás / a zár feloldása hibázik, mi a végeredmény: megmarad a siker?")
8. **Jogosultság / szerepkörök** — ki mit tehet. (pl. „Admin és sima user között van különbség?")
9. **Observability** — naplózás, metrika, trace. (pl. „Mit kell naplózni a flow-ban korrelációhoz?")
10. **Egyéb** — minden, ami a fentiekbe nem fér be, de tisztázandó.

Ez csak a **kérdés-felfedezés segédlete** — a kérdések sorrendjét nem a kategória adja, hanem a kérdezési kör szabálya (a *Nyitott kérdések kezelése* alatt); a meglévő `spec-questions.md` flow változatlan.

---

## Nyitott kérdések kezelése

A `spec-questions.md` a spec fázis kérdés-nyilvántartója. **Minden felmerülő kérdést — bármilyen okból — azonnal ide kell felvenni, mielőtt a felhasználónak feltennéd.** Ez vonatkozik az üzleti döntésekre, ismeretlen korlátokra, kétértelmű követelményekre, hibaágakra és bármilyen más bizonytalanságra egyaránt.

**Alapszabály: a listából soha nem törlünk. Lezárt kérdést csak `[x]`-szel jelölünk — a szövege és a döntés megmarad.**

### spec-questions.md struktúra

Ha még nem létezik, hozd létre a `specs/cycle-NN-<cycle-name>/` mappában, ezzel a címsorral, alatta a lenti kérdés-listával:

```md
<!-- INCLUDE:lang/02-write-spec.md#spec-questions-cim -->
```

<!-- INCLUDE:shared/questions.md#questions-form -->

Az új kérdést mindig a lista végére fűzd, a következő szekvenciális `Knn` számmal.

### Státusz átmenetek (spec.md státusz mező)

- Új spec indításakor: `<status:draft>`
- Ha van legalább egy `[ ]` státuszú kérdés a `spec-questions.md`-ben, vagy egy `- [ ] FT` sor a `<sec:spec_assumptions>` szakaszban: `<status:open_questions>`
- Ha minden kérdés és minden feltevés `[x]` státuszú és a minőségellenőrzés átment, és a user explicit megerősítette: `<status:ready_for_plan>`

### Iterációs szabályok

<!-- INCLUDE:shared/questions.md#questions-round -->

1. Ha van `[ ]` státuszú kérdés a `spec-questions.md`-ben, tedd fel őket egy körben, a fenti sorrendben és plafonnal, és várd meg a választ. **Minden alkalommal, amikor kérdést teszel fel vagy jóváhagyást/véleményezést kérsz, a válaszod végén kötelezően helyezz el egy közvetlen, kattintható markdown linket az érintett fájlokra (pl. `[spec-questions.md](file:///abszolút/útvonal/specs/cycle-NN-name/spec-questions.md)` formában).**
1/b. **Feltevések:** ha a `<sec:spec_assumptions>` szakaszban van `- [ ] FT` sor, ugyanebben az üzenetben, **egy** kérdésben, tételesen kérd a jóváhagyásukat (a sorokat a teljes szövegükkel sorold fel; `mind ok` = mindet jóváhagyja, vagy a sorszámok szerint: „FT-02 nem, 60 mp”). A jóváhagyott sor `[x]`. Az elvetett és a meg nem válaszolt sorból `Knn` kérdés lesz a `spec-questions.md`-ben (ha az elvetéskor a felhasználó értéket is adott, a kérdés azzal az értékkel lezárva), a sor pedig `[x] … → elvetve: Knn` alakot kap. Semmit nem döntesz el a felhasználó helyett: a feltevés csak a kérdezés alakja.
1/c. **A nem kész deploy:** ha a belépő (`main-ahead-check.py --skill as-write-spec`) `⚠` sort írt a deployról (a dev deploy vagy a próba-telepítés `needed` vagy `planned`; az alapértelmezett `not-needed` nem kérdés), az első kérdezési körbe vegyél fel **egy** kérdést a közös kérdés-alakban: *„A deploy még nincs kész (`<mező>: <állapot>`). Foglalkozzon-e vele ez a ciklus?”* — miért számít: amíg nincs kész, a telepítés hibája csak a ciklus végén vagy a merge után derül ki; lehetőségek: (a) most a projekt-beállításban döntitek el / írjátok le (`/as-project-setup deploy`), (b) ez a ciklus építi meg a telepítőt (akkor a spec hatókörébe kerül), (c) nem ebben a ciklusban; javaslat: (c), ha a ciklus nem érinti a telepítést, különben (a). A ciklus a deploy miatt nem áll meg; a válasz a spec megfelelő helyére kerül.
2. Ha a kérdés megválaszolódott: jelöld `[x]`-szel a `spec-questions.md`-ben, írj mellé egy soros összefoglalót (`→ ...`), és vezessük át a döntést a `spec.md` megfelelő szekciójába. **A döntést a dokumentum helyére vezesd:** a válasz miatt érvénytelenné vált mondatot cseréld ki, ne írd mellé az újat; egy fogalom átnevezésénél az első előfordulásnál egyszer jelöld: „(korábban: X)”.
3. Ha a válasz új kérdést nyit meg: azonnal vedd fel a `spec-questions.md` lista végére a következő `Knn` számmal, mielőtt folytatnád.
4. Addig iterálj, amíg minden kérdés és minden feltevés `[x]` státuszban van.
5. Ha minden kérdés és feltevés lezárt, futtasd le a minőségellenőrzést (része a `spec_review` pont — lásd *Plugin-pontok*). Ha átment, **tedd fel a kérdést a felhasználónak**: <!-- INCLUDE:lang/02-write-spec.md#statusz-megerosites --> — Ne állítsd át a státuszt a megerősítés előtt. **A válasz végén helyezd el a `spec.md` közvetlen, kattintható linkjét.** **Külső review (opt-in):** a megerősítés helyett a felhasználó a kész spec-re külső review-t is kérhet (`/as-external-review-create` — PR / MR a ciklus ágára, a spec `<status:under_review>`); innentől a ciklus zárva, és a fázist a jóváhagyás után az `/as-external-review-process` zárja, a ciklus ágán (*Külső review*). Ha nem kér, a szokásos út a megerősítés.
6. Ha a felhasználó explicit megerősíti (pl. "igen", "kész", "mehet"), előbb az `after_spec` pont fut (lásd *Plugin-pontok*; `exit 2`-nél nincs státuszváltás), utána állítsd a `spec.md` státuszát `<status:ready_for_plan>`-re, a fejléc `**<field:f_gate>:**` sorába írd a két gépi ellenőrzés nyomát — `analyze-gate-check --paths-only, --temp-only — PASS (ÉÉÉÉ-HH-NN)`, csak ha a lezáráskor mindkettő `0`-t adott; a bélyeg nélkül a `phase-commit.py --phase 02` megáll —, **és azonnal commitolj** — lásd a lenti *Fázis-záró commit* szekciót (`<FÁZIS-TAG>` = `02-spec`). Megerősítés → státuszírás → commit: ez egyetlen lépéssor; az *írási határ ellenőrzése* (lent, WB3) a megerősítés után, a státuszírás előtt fut.

Minden iteráció indítható új kontextussal: elég a `spec.md` és a `spec-questions.md` aktuális állapota + ez a prompt. Újraindításkor olvasd be a `spec-questions.md`-t, és folytasd az első `[ ]` státuszú kérdéstől.

---

## Verzió-lépés — a `MAJOR` jelei

<!-- INCLUDE-ON-DEMAND:shared/version-major.md | a ciklus egy szerződés-elemet kivezet, vagy a régi változat megtartása nélkül változtat szerződést (a `MAJOR` verzió-lépés jele lehet) -->

---

## Megállási szabályok

Ha az alábbiak bármelyike teljesül, **STOP — állj meg és ne lépj tovább**:

- **Van `[ ]` státuszú kérdés a `spec-questions.md`-ben** — tedd fel őket egy kérdezési körben (legfeljebb 5, hatás szerinti sorrendben), várj a válaszra, majd folytasd.
- **A minőségellenőrzés hibát talált** — javítsd a hibát, majd futtasd újra. Ne állítsd `<status:ready_for_plan>`-re a státuszt, amíg nem ment át.
- **A felhasználó megerősítése hiányzik** — a státusz `<status:ready_for_plan>`-re csak explicit megerősítés után állítható. Ne állítsd át kérdezés nélkül.
- **A spec plan-tartalmú elemet tartalmaz** (pl. technológiaválasztás, implementációs részlet, konkrét fájlterv) — töröld, nem spec-be való.
- **A státusz `<status:ready_for_plan>`, de a fázis-záró commit hiányzik** (VCS-es projekt, `git log -1 --oneline` nem a `cycle-NN: 02-spec` commitot mutatja; a `renumber` commit nem zárja a fázist) — először commitolj a *Fázis-záró commit* szerint, csak utána zárd le a fázist.
- **A státusz már `<status:ready_for_plan>`** (és a commit megvan), **és nincs nyitott bemenet** — állj meg. (Nyitott bemenetnél a *Ha a dokumentumod már kész: újranyitás nyitott bemenetnél* szakasz szerint újranyitod.) Ne kezdj plan-t vagy task listát. Jelezd a felhasználónak a következő lépést és a fázis indító parancsát, például:
<!-- INCLUDE:lang/02-write-spec.md#zaro-uzenet -->
> **Helyezd el a `spec.md` közvetlen, kattintható linkjét** — a fázis saját mondatában, a `phase-commit.py` kimenete **előtt**: a script kimenete a válasz vége, utána semmi.


---

## Státusz kezelés

| Állapot | Feltétel |
|---|---|
| `<status:draft>` | Spec indításakor |
| `<status:open_questions>` | Van legalább egy `[ ]` kérdés a `spec-questions.md`-ben |
| `<status:ready_for_plan>` | Minden kérdés `[x]` + minőségellenőrzés átment + **felhasználó explicit megerősítette** |

A `<status:ready_for_plan>`-re váltás után **kötelező** git commit (`cycle-NN: 02-spec`) — az eljárást lásd a *Fázis-záró commit* szekcióban. Ne állítsd át a státuszt megerősítés nélkül.

**Ha a spec `TMP-NN` sort deklarál, a lezáró commit a roadmapot is viszi:** a `specs/roadmap.md` `## <sec:roadmap_removal_items>` táblájába felvett sor(ok) miatt a `phase-commit.py` ezt a spec `TMP-NN` sorából maga méri, és a `specs/roadmap.md`-t is stage-eli — a kivezetési tétel a létrehozás pillanatában, ugyanabban a commitban kerül a roadmapba, és a `--temp-only` kapu (`TMP4`) ezt méri. **A változott roadmap egyébként is a fázissal megy** — a ciklus egy bemeneti tételének lezárása (`→ beépítve`), egy későbbi ciklusnak hozzáfűzött tétel: a `phase-commit.py` a változott `specs/roadmap.md`-t stage-eli. **Külső review alatt nem:** a review-ág commitja csak a dokumentumot (és a hozzá tartozó, gépi úton írt fájlokat) viszi — a roadmap-változást ilyenkor tedd félre, az elfogadás után a fázis záró commitjával megy a ciklus ágán.

<!-- INCLUDE:shared/write-boundary.md#wb-check -->

<!-- INCLUDE:shared/phase-commit.md -->

A fenti blokkban a `<FÁZIS-TAG>` értéke ebben a fázisban: **`02-spec`**, a záró státusz: **`<status:ready_for_plan>`**.

> **Kész lifecycle:** a `spec.md` a `<status:ready_for_plan>` után a ciklus végén — amikor a validate (07) PASS lezárja a ciklust — `<status:done>` státuszra lép. A 08 fázis már `<status:done>`-t vár. Ezt az átmenetet a 07 végzi, itt nem.

---

<!-- INCLUDE-ON-DEMAND:shared/quality-check-spec.md | a fázis lezárása előtt a minőségellenőrzést futtatod (egyszer) -->

---

<!-- INCLUDE-ON-DEMAND:shared/fix-mode-spec.md | javító módban hívtak (az analyze hurkának javító ágenseként, egy javítási listával) -->
