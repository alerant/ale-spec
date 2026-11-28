<!-- Forrás-jegyzet: az önjavító hurok közös leírása — naplózás és a leállás (legfeljebb
     három javítási kísérlet, egy közös számlálóval), a nem javítható esetek, a
     teszt-csalás elleni védelem és a két kapu a javítás után (szerződés-integritás,
     írás-hatókör), a hurok iterációja, a javítás munkalistája a kör mappájában, a
     javító ágensek indítása, a megállás (emberre vár: hibaleírás + folytató prompt),
     a commit-stratégia. A 07-validate és a validate-quick-flow skill emeli be (build-time INCLUDE),
     HORGONYONKÉNT: a három horgony a skill szövegének három, egymástól elválasztott
     helyére kerül, a skill sorrendjében. A szöveg flow-semleges; ahol a validáló
     skillek eltérnek, a hívó skill paramétertáblájára mutat. Egy helyen szerkeszd. -->
<!-- ANCHOR:loop-logging-limits -->
### Naplózás és a leállás (VD4 — determinisztikus, szkripttel)

> **🔴 EGY VALIDÁLÁSI KÖR = EGY futás-bejegyzés (VD4a).** Egy kör az 1–4. lépés (gyors tesztek → statikus réteg [a `validate_scan` pluginjai, kódreview] → nehéz tesztek → DoD/tasks/riport-kapu, és ha a hívó skillben van, a tesztek átnézése) — **a gyors kör is teljes értékű kör** (VD10), és a segédkód-kör is (egyetlen lépése az 1., a gyors tesztek): a végén ugyanúgy pontosan egy bejegyzés készül, ugyanazokkal az item-nevekkel. A kör eredményét **a kör VÉGÉN, egyetlen `failure-counter.py` hívással** naplózod, az összes bukott itemmel együtt. **TILOS részeredményt külön naplózni** (pl. „a gyors tesztek zöldek" bejegyzést az 1. lépés után): a számláló a köröket a típusukkal együtt látja, és egy kitalált bejegyzés elrontja, hány javítási kísérlet volt. Az 1–4. lépés részeredménye a kör **lépés-táblájába** kerül (lásd „A `validation-report.md` — teljes validálási riport"), nem a számlálóba.
>
> Mikor zárul a kör (mi kerül egy bejegyzésbe)?
> - **Az 1. lépés (gyors tesztek) bukott** → a kör itt véget ér (sem statikus réteg, sem nehéz tesztek): egy FAIL bejegyzés a gyors teszt-itemekkel.
> - **Az 1. zöld, a 2. (statikus réteg) bukott** → **egy** FAIL bejegyzés, amiben a `validate_scan` pluginjainak tételei **és** az `MF-NN` findingok együtt szerepelnek (VD13) — a nehéz tesztek nem futnak.
> - **Az 1–2. zöld, a 3. (nehéz tesztek) bukott** → egy FAIL bejegyzés a nehéz teszt-itemekkel (a zöld gyors teszteket és a tiszta review-t nem naplózod külön).
> - **Az 1–3. zöld, a 4. (DoD/tasks/riport-kapu, a tesztek átnézése) bukott** → egy FAIL bejegyzés a bukott `DoD-NN` / `TMF-NN` azonosítókkal.
> - **Minden zöld** → egy PASS bejegyzés, `--failed-item` nélkül.

**A futás-bejegyzést és a számlálót NE kézzel írd/számold** — a `failure-counter.py` szkript végzi. A szkriptek útvonala a telepített skillben **konkrét értékre van feloldva** (a telepítő platformonként cseréli: `.claude/scripts/` / `.agents/scripts/` / `.cursor/scripts/` / `.github/scripts/` / `.codex/scripts/`); ha mégis `<platform-scripts-mappa>` alakot látsz, a fenti öt közül keresd meg, melyik létezik a projektben. Az `as-test-runner` által **szó szerint** visszaadott bukott-item neveket add át neki (DoD-bukásnál a `DoD-NN` azonosítót — lásd a DoD-kapu lépését), és a kör típusát (`teljes` / `gyors` — a `round-log.py close` kiírja):

```bash
# FAIL — minden bukott itemet külön --failed-item-ként (az as-test-runner szó szerinti nevein):
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN-<cycle-name> --folder <val-mappa> \
  --result FAIL --round-type <kör-típus> --timestamp "2026-08-06 14:32" \
  --failed-item "<pontos tesztnév/azonosító>" [--failed-item "<másik>" ...] \
  --details "<rövid ok>"
# PASS (minden zöld — --failed-item nélkül):
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN-<cycle-name> --folder <val-mappa> \
  --result PASS --round-type <kör-típus> --timestamp "2026-08-06 14:32"
# STOP — a validálás emberre vár (a hibaleírás elkészült):
python3 <platform-scripts-mappa>/failure-counter.py \
  specs/cycle-NN-<cycle-name> --folder <val-mappa> \
  --result STOP --timestamp "2026-08-06 14:40" --details "<a megállás oka>"
```

A szkript a ciklus mappájából a `test-report/<val-mappa>/failure-counter.json` fájlba ír (a `<val-mappa>` a hívó skill paramétertáblája szerint `validate` vagy `pr-validate`) — ez a hurok gépi memóriája, a riportba nem kerül. A FAIL-bejegyzés `--failed-item` értékei pontosan azok, amelyeket a `round-log.py close` kiírt (`failure-counter --failed-item: …` sor).

**Időbélyeg (hordozhatóság):** a `--timestamp` értékét **konkrét stringként** add meg (`YYYY-MM-DD HH:MM`) — a szkript szándékosan nem olvas rendszeridőt. Az időt egy **külön** hívás adja — bash/zsh: `date '+%Y-%m-%d %H:%M'`, PowerShell: `Get-Date -Format 'yyyy-MM-dd HH:mm'` —, a kiírt értéket írod a kapcsolóba; parancs-behelyettesítést (`$(…)`) ne használj, mert egy engedélylistával futó futtató nem engedi, és a lépés kimarad.

**A leállás: legfeljebb három javítási kísérlet, egy közös számlálóval.** Minden bukott kör után egy javítás jön — review-, teszt-, statikus és kapu-javítás egyaránt ugyanazon a számlálón. A számláló a **javításokat** számolja, nem a köröket: egy zöld gyors kör nem nullázza (utána még a megerősítő kör jön), csak a zöld teljes kör vagy a megállás zárja le a validálást. *Miért közös:* a lépések sorosak — egy tesztjavítás kódot változtat, ezért új review-t indít, egy review-javítás pedig eltörhet egy tesztet; két külön számláló ugyanazt a sort kétszer számolná. *Példa:* 1. teljes kör — a review bukik → 1. javítás; gyors kör zöld → teljes kör — egy nehéz teszt bukik → 2. javítás; gyors kör zöld → teljes kör zöld → PASS. Ha a harmadik javítás után sincs zöld teljes kör, ember kell.

**A kilépő kód dönt, nem a saját ítéleted:**

| Kód | Jelentés | Teendő |
|---|---|---|
| `0` | naplózva, jöhet a következő javítás (a szkript kiírja: „Jöhet a(z) N. javítási kísérlet (N/3)”) | a hurok folytatódik |
| `3` | elfogyott a három javítási kísérlet — a harmadik javítás után sincs zöld teljes kör | **megállás** (VD5): a hibaleírás „elfogyott a három javítási kísérlet” okkal |
| `4` | egy item két javítás után is visszajött (a mostani körrel harmadszor bukik) | **megállás** (VD5): nem javítható eset, a 6. pont |
| `1` | hiba a hívásban, a napló **nem** módosult | **tilos kézzel naplózni**: olvasd el a hibaüzenetet (leggyakrabban: `FAIL` `--failed-item` nélkül, hiányzó `--timestamp` vagy `--round-type`, `PASS` melletti `--failed-item`), javítsd a hívást, futtasd újra; ha kétszer sem sikerül, **STOP + humán** a paranccsal és a hibaüzenettel |

<!-- ANCHOR:loop-core -->
## Az önjavító hurok (orchestrátor-hurok)

FAIL esetén **nem** adod vissza egyszerűen a vezérlést a felhasználónak. Levezényelsz egy iteratív javító hurkot — javító ágens → a két kapu → újra-validálás —, amíg PASS nem lesz, vagy amíg a **leállás (VD4)** vagy egy **nem javítható eset** meg nem állítja. A javítást nem te végzed: azt az `as-implement-fixer` és az `as-review-fixer` subagent (= a 06 Fix-módja) csinálja; te validálsz, naplózol, döntesz, és a megállásnál megírod a hibaleírást.

**A hívó két paramétere** (a hívó skill paramétertáblája írja le, hogyan kapod meg): **a kör mappája** (`<val-mappa>`: alapból `validate`; a `pr-validate` csak akkor, ha a hívó kifejezetten megadja) és **javíthat-e** (alapból igen). Ha a hívó azt mondta, hogy **nem javíthat**, a kör a diagnózisig fut: bukásnál nem indul javítás, hanem a megállás ága jön (VD5), a hibaleírás okával: *„ebben a futásban a javítás nem engedélyezett”*. Más eltérés a futás helyétől nem függ — a hurok ugyanaz a fejlesztő gépén és a PR körében.

**A `<status:must_fix>` javítása sosem kérdez.** Ha a kör csak ilyen tételt hozott, a javítás kérdés nélkül, azonnal indul (a `<status:suggested>` / `<status:nice_to_have>` sorsáról is te döntesz, lásd a statikus réteget). A felhasználóhoz csak az alábbi nem javítható esetek fordulnak, megállással és hibaleírással — köztük a két javítás után is visszajövő hiba (6. eset).

### A nem javítható esetek — azonnali megállás, javítási kísérlet nélkül

Ezeknél a hurok nem próbálkozik: a megállás ága jön (VD5), és a hibaleírás megnevezi, melyik eset állította meg. A lista zárt:

1. **merge-ütközés a fő branch behozásakor** — ez a PR körében a skill előtt történik; helyben nincs ilyen lépés;
2. **a környezet hibája:** egy be nem állított `${…}` változó (a belépő kapu vagy a `run-tests.py` `exit 4`-e), az `exit 2` (nincs gépi tábla), ha az `as-test-runner` fallback sem futtatható, egy plugin-példány, amely nem futtatható (a `plugin-run.py` `exit 2`-je: `FAIL_FATAL`, érvénytelen válasz, hibás config), egy riport, amely két próbára sem jön létre, vagy az `as-reviewer` futtathatatlansága platform-korlát miatt;
3. **a javítás a tesztelt szerződést gyengítené, vagy a megengedett körén kívül írt:** a `contract-guard.py` `SUSPECT`-je, a `write-scope-check.py` `OUTSIDE`-ja (lásd lent — a javítás visszaáll);
4. **a hiba a tervben vagy a spec-ben van — ez nem megállás:** a mechanikus hibát javítod, a tartalmi hibából drift lesz (lásd *A terv és a spec hibája a validálásban*, VD3b); megállás csak a PR körében (a drift-javaslat emberi döntésre vár) és a drift-korlátnál (`failure-counter.py --can-open-drift` → `exit 3`). **A drift a három javítási kísérlet elfogyása után is nyitható:** a drift-korlát a saját számlálója (a validálásban született drift-fájlok), a kísérletek számát nem nézi — ezért a besorolás a kimerülés miatti megállás **előtt** fut (lásd a hurok 2. lépését);
5. **a javító ágens kódszintű kérdést hagy:** a visszatérési összefoglalójában olyan döntést kér, amit a ciklus dokumentumai nem válaszolnak meg, és a döntés a kódé (nem egy `DoD` vagy spec-mondat tartalma — az a besorolás szerint drift);
6. **ugyanaz a hiba két javítás után is visszajön:** a `failure-counter.py` `exit 4`-e;
7. **a bukás nem ehhez a ciklushoz tartozik:** egy másik ciklus regressziója, egy örökölt, csak a ciklus hatókörén kívül javítható plugin-tétel (például egy projekt-szintű küszöb), vagy a környezet hibája. **„Örökölt” csak bizonyítékkal:** a bukó tesztet a javítás előtti állapoton (a kör `scope-before.json`-ja szerint, egy ideiglenes worktree-ben — a Fix-mód „Örökölt bukás csak bizonyítékkal” receptje) is le kell futtatni, és ott is bukott; a parancs és a kimenet a hibaleírásba kerül. Bizonyíték nélkül a bukás a javításé, és a hurok szokásos útja jön.

A három javítási kísérlet kimerülése (`failure-counter.py` `exit 3`) nem ezek egyike: az a hurok szokásos vége, ha nem konvergál. **A PR körében** a nem javítható eset emberi döntést kér (a script `exit 2`-je), a kimerülés bukás (`exit 1`); **helyben** mindkettő a felhasználónak szóló megállás. **A `failure-counter.py` `exit 2`-je más:** a hívás hibás (a ciklus mappája helyett egy `test-report/` alatti mappát kapott) — a napló nem módosult, ez nem javítási kísérlet és nem megállás: hívd újra a kimenetben kiírt paranccsal.

### A terv és a spec hibája a validálásban: mechanikus javítás vagy drift (VD3b)

A jóváhagyott terv és spec hibája **nem küld vissza** tervezési fázisba. A hívó skill paramétertáblájának `drift` sora mondja meg, ebben a skillben mi a tartalmi változás útja; a határ mindkét úton ugyanaz:

- **mechanikus hiba** — a futtatási tábla egy parancs-cellája (a `run-tests.py` `exit 3`-a, a futtathatósági kapu jelzése), egy elírás, egy elavult kereszthivatkozás, a tábla önellentmondása, amely a már deklarált `<field:f_environment>` javára oldható fel (a `run-tests.py` EV5-ös `exit 4`-e, ha a parancs célpontja téves), a validálás közben igazolt futtatási előfeltétel (környezeti változó, indító flag, port) pótlása a terv `<sec:e2e_infrastructure>` / `<sec:environment_coords>` szakaszában, ha a viselkedést nem változtatja, és a `tasks.md` bármely javítása: **te javítod**, kérdés nélkül, a `<terv-fájl>`-ban, a `spec.md`-ben vagy a `tasks.md`-ben. Utána a két kapu: az írás-hatókör ezt megengedi, a `contract-guard.py` szerkezeti összevetése pedig eldönti, tényleg mechanikus volt-e (`SUSPECT` → a tartalmi részt visszaállítod, és a tartalmi út jön). A javítás a kör „<sec:round_fix>” alfejezetébe kerül. Ha a kör a hiba miatt le sem futott (a futtató `exit 3`-ja), a javítás után ugyanaz a kör indul újra — ez nem javítási kísérlet.
- **tartalmi hiba** — egy forgatókönyv elvárt eredménye, egy `DoD`, a hatókör vagy a megfigyelhető viselkedés; egy teszt, amely olyan követelményhez kellene, amely se a spec-ben, se a tervben nincs; egy hiba, amely csak a teszt vagy a <sec:definition_of_done> megváltoztatásával lenne zöld; **és a fordított irány: egy `<status:must_fix>` tétel, amelynek a helyes javítása ellentmond egy jóváhagyott `DoD-NN` vagy spec-mondat szó szerinti szövegének** (a teszt a `DoD` szövegét követi, a kód helyes javítása ütközne vele — a review és a tesztek átnézése ezt a `[<status:spec_conflict_marker>: DoD-NN]` jelöléssel mutatja); **egy jóváhagyott `DoD-NN`, amelyet a terv egyetlen forgatókönyve sem fed le** (a kódot és a tesztet a `DoD` alapján javíthatod, de a terv hiánya attól még tartalmi: `<status:drift_reason_missed>` plan-drift, és te nyitod meg — nem a felhasználóra hagyod): a hívó `drift` paramétere szerint. **A teljes flow-ban drift**: a drift-szabályok szerint megírod (előbb `failure-counter.py … --can-open-drift`), és a jóváhagyásig a hurok áll; jóváhagyás után a beépítést (spec → plan → tasks) te viszed végig, a `tasks.md` `## drift-NN` szekciójának taskjait az `as-implement-fixer` végzi, a számláló `failure-counter.py … --result DRIFT --drift drift-NN` bejegyzéssel nulláról indul (új a szerződés), és teljes kör jön, a sikeres validálásig. **A PR körében** (`<val-mappa>` = `pr-validate`) nincs jóváhagyó: a drift-javaslatot megírod (`<status:drift_pending>`, `<field:f_drift_created_by>`: `pr-validate`), beépítés nélkül, és a megállás ága jön — emberi döntés.

### ⚠ Anti-„teszt-csalás" garde (VD3 — a hurok legfontosabb szabálya)

**A hurok a KÓDOT igazítja a teszthez / a plugin-tételhez / DoD-hoz / review-findinghoz — SOHA nem fordítva.** A teszt, a <sec:definition_of_done> és az as-reviewer findingja a **szerződés**; a hurok ezt a zöld eredmény érdekében **nem gyengítheti**. **Tesztet viszont írhat:** új tesztet a hibához, és egy hibás teszt javítását (rossz szelektor, elavult fixture) — ez nem gyengítés, és a tesztek átnézése ezt is ellenőrzi.

**A tesztet az implementálás logikája írja — a határa.** A teszteket a teszt-terv tervezi és az implementálás írja; a validálás maga nem ír tesztet: a javító körben is az `as-implement-fixer` (az implementálás javító módja) írja, a hurok csak hívja. Így írhat vagy javíthat tesztet, ha (a) **a terv előírja** — egy `TS-NN` forgatókönyv, a Spec-lefedettség egy sora vagy egy `DoD-NN` —, vagy (b) **a ciklus saját módosítását védi** (egy review-tétel: „erre az ágra nincs teszt”). **Ha a teszt olyan követelményhez kellene, amely se a spec-ben, se a tervben nincs**, a jóváhagyás előtt nem íródik meg: ez tartalmi változás — a hívó `drift` paramétere szerint (teljes flow: drift `<status:drift_reason_missed>` vagy `<status:drift_reason_new>` okkal, VD3b). A tesztek átnézése ezt a határt is nézi: az ilyen `TMF-NN` tétele is ezen az úton megy.

**STOP — tilos** bármelyik:
- teszt assertion gyengítése/lazítása, vagy az elvárt érték a kódból visszamásolása;
- teszt `skip`/`xfail`/kikommentezése/törlése a zöldért;
- hardcode-olt „elvárt" érték, amely a tesztet zöldíti, de a valós viselkedést nem valósítja meg;
- a `spec.md` DoD-pont leszállítása/átfogalmazása, hogy könnyebben teljesüljön;
- a `<status:must_fix>` finding **kozmetikai elnémítása** a gyökérok javítása nélkül (lint-suppress komment, a kifogásolt kód álcázása);
- egy `<status:must_fix>` tétel törlése/átfogalmazása a kör review-jában, vagy eltüntetése a kör „<sec:round_findings>” táblájából, javítás nélkül.

Ezt a szabályt a javító ágens is megkapja (a 06 Fix-mód garde-ja) — egy olcsóbb LLM se sodródjon teszt-csalásba. **Ha egy hiba csak a teszt/DoD megváltoztatásával lenne zöld** → az nem kód-fix, hanem **tartalmi változás** → a hívó `drift` paramétere szerint (teljes flow: drift, a `DoD`-gyengítés kiemelt sorával — a felhasználó jóváhagyásával), sosem a teszt csendes lazítása.

#### 🔴 Két kapu a javítás után (VD3a — determinisztikus, kötelező)

A fenti tiltás önmagában **csak instrukció** — a javító ágens olcsóbb modellen fut, és a hurok teljes értéke azon áll, hogy a zöld eredmény valódi. Ezért minden javítás **előtt** pillanatképet készítesz, és a javító ágens minden visszatérése után, **még az újra-validálás előtt**, ténylegesen megnézed, mit írt.

**Írás-hatókör kapu** — a javítás előtt, a kör mappájában:

```bash
python3 <platform-scripts-mappa>/write-scope-check.py specs/cycle-NN-<cycle-name> \
  --snapshot specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/scope-before.json
```

a javítás után:

```bash
python3 <platform-scripts-mappa>/write-scope-check.py specs/cycle-NN-<cycle-name> \
  --compare specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/scope-before.json \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN \
  --json specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/scope-after.json
```

A `--json` a javítás által ténylegesen érintett fájlok gépi listája (`changed`) — a kör „<sec:round_fixed_items>” táblájának fájl-oszlopát a `round-log.py fix` ez ellen ellenőrzi.

A javítás **szabadon** írhatja a ciklus kódját és tesztjeit, és a **saját** kör-mappáját (a munkalista pipáit, a `check-log.md`-t). A `spec.md`, a <terv-fájl> (lásd a hívó skill paramétertábláját) és a `tasks.md` írható — a mechanikus javítás és egy jóváhagyott drift beépítése (VD3b); hogy a változás mechanikus-e, azt a `contract-guard.py` dönti el, nem ez a kapu. A `specs/roadmap.md`-ben csak hozzáfűzés a bemeneti szakaszokba. **Tilos:** a ciklus mappájában bármi más (egy másik kör mappája, a riport, a számláló); egy másik ciklus mappája; a `conventions.md`, a `specs/test-conventions.md`, a `.ci/`, a pipeline-fájlok és a `VERSION`. `VERDICT: CLEAN` (`exit 0`) → tovább. `VERDICT: OUTSIDE` (`exit 1`) → **a javítás visszaáll**: a felsorolt fájlok közül azt, amelyik a pillanatkép előtt tiszta volt, állítsd vissza (`git checkout -- <fájl>`; az új fájlt töröld), és a hurok megáll — a 3. nem javítható eset; amit nem lehetett visszaállítani, azt a hibaleírás nevezi meg. No-VCS projektben (`exit 2`) a kapu kimarad — ezt a kör lépés-táblájában jelezd.

**Szerződés-integritás kapu:**

```bash
python3 <platform-scripts-mappa>/contract-guard.py specs/cycle-NN-<cycle-name> --round-base <val-mappa>
```

A szkript megnézi, hogy változott-e védett útvonal (tesztfájlok a `conventions.md` „<sec:cv_test_structure>" szerint, `spec.md`, a körök review-jai és a tesztek átnézései, a `.alespec-plugins/` példány-configjai — például a Sonaré — és a lint konfigurációja), és a **hozzáadott sorokban** keresi a klasszikus csalás-mintákat (`.skip(`, `xit(`, `@pytest.mark.skip`, `@Disabled`, `NOSONAR`, `eslint-disable`, `@ts-ignore`), a **törölt sorokban** pedig az eltűnt assertionöket és elnémított `MF-NN` / `TMF-NN` tételeket. A `spec.md`-t és a <terv-fájl>-t **szerkezetileg** veti össze a javítás előtti állapottal (a `DoD`-sorok, a `TS-NN` elvárt eredménye, a futtatási tábla tartalmi oszlopai és szelektorai): a mechanikus változás nem érinti a verdiktet, a jóváhagyott drift által megnevezett azonosító sem, minden más tartalmi változás `SUSPECT`. Ezen felül összeveti az utolsó lezárt kör review-ját és a tesztek átnézését a kör „<sec:round_findings>” táblájával: egy `Must fix` tétel nem tűnhet el javítás nélkül.

A kimenet utolsó sora dönti el, kell-e egyáltalán diffet olvasnod:

- **`VERDICT: CLEAN`** (`exit 0`) → egyetlen védett útvonal sem változott → **ne olvasd el a diffet**, mehet az újra-validálás.
- **`VERDICT: SUSPECT`** (`exit 1`) → csalás-mintát talált → ez **szerződés-gyengítés**: állítsd vissza az érintett fájlokat (`git checkout -- <fájl>`), és a hurok megáll — a 3. nem javítható eset. Ne indíts új javítást ugyanarra az itemre. A gyanús sorokat a szkript kiírja, nem kell keresned. **Kivétel:** ha a `SUSPECT` oka csak a `spec.md` / <terv-fájl> tartalmi változása (`TARTALMI VÁLTOZÁS` sor), az nem csalás, hanem rossz úton járó javítás: a tartalmi részt állítsd vissza, és a tartalmi út jön (VD3b) — a hurok nem áll meg.
- **`VERDICT: REVIEW`** (`exit 1`) → védett útvonal változott, de mintát nem talált → **csak ekkor** olvasd el az érintett fájlok diffjét, és döntsd el, melyik eset:
  - **Legitim** (új teszt a hibához, egy hibás teszt javítása, `DoD-NN`/`MF-NN` azonosító pótlása, elgépelés javítása a teszt *nevében*) → ✓ — a javító ágens `JAVÍTVA:` sora (a tétel, mi változott, a tesztfájl) a kör „<sec:round_fixed_items>” táblájába kerül (`round-log.py fix --items-file`), a kapu ítélete (`REVIEW`) a döntésbe (`--verdict`). A tesztváltozást a megerősítő kör végén a tesztek átnézése is ellenőrzi (ha a hívó skillben van).
  - **Szerződés-gyengítés** (assertion lazítása, `skip`/`xfail`, teszt törlése, elvárt érték kódból visszamásolva, DoD-pont átfogalmazása/leszállítása, egy plugin szabályának (például egy Sonar-szabálynak) kikapcsolása, `<status:must_fix>` finding törlése/átfogalmazása vagy suppress-kommenttel elnémítása) → **STOP, ez teszt-csalás**: ugyanaz, mint a `SUSPECT` — visszaállítás, és a hurok megáll.

Ez a két kapu az egyetlen hely, ahol a VD3 nem csak szándék, hanem **ellenőrzött tény** — ne hagyd ki őket, még akkor sem, ha a javító ágens összefoglalója azt állítja, hogy nem nyúlt a tesztekhez.

### A hurok egy iterációja

1. **A kör lezárása és a FAIL naplózása (VD4a) — körönként EGYSZER.** Előbb zárd le a kör `## <sec:round> N` blokkját a `validation-report.md`-ben (VD9), utána futtasd a `failure-counter.py`-t `--result FAIL`-lal, a kör **összes** bukott item-nevével és a kör típusával (lásd „Naplózás és a leállás"). **Ne kézzel.**
2. **Besorolás a megállás ELŐTT (VD3b) — minden nyitott `<status:must_fix>` tételre.** Mielőtt a szkript kilépő kódja szerint megállnál, nézd meg tételenként: **tartalmi-e a hiba?** Tartalmi, ha a VD3b valamelyik esete — köztük a `[<status:spec_conflict_marker>: DoD-NN]` jelölésű tétel (a review vagy a tesztek átnézése jelölte: a hiba oka egy `DoD-NN` / spec-mondat szó szerinti követése, vagy a helyes javítás ütközne vele) és a javító ágens eszkalációja („csak a szerződés módosításával lenne zöld”). **Ha bármelyik tartalmi → a hívó `drift` paramétere szerinti út** (teljes flow: drift, előbb `--can-open-drift`), akkor is, ha a `failure-counter.py` `exit 3`-at adott: a drift-korlát a saját számlálója, a beépített drift (`--result DRIFT`) pedig nullázza a kísérleteket. Csak ha egyik sem tartalmi, jön a 3. lépés.
3. **Leállás-döntés a szkript kilépő kódjából (VD4).** `exit 3` → elfogyott a három javítási kísérlet → megállás (VD5). `exit 4` → egy item két javítás után is visszajött → megállás (VD5, 6. eset). `exit 1` → hibás hívás, javítsd és futtasd újra (kézzel naplózni TILOS). `exit 0` → tovább.
3.a **A nem javítható esetek ellenőrzése.** Ha a kör bukása a fenti zárt lista valamelyik esete (pl. környezeti hiba, egy másik ciklus regressziója), vagy az előző javítás kódszintű kérdéssel vagy egy kapu sértésével tért vissza → **megállás** (VD5), javítási kísérlet nélkül. Ha a hívó azt mondta, hogy **nem javíthat**, itt is a megállás jön. **A javító ágens eszkalációja és kérdése mindig hozzád jön, és a 2. lépés besorolása dönt róla:** tartalmi → drift, egyébként → megállás — más út nincs, és visszaküldés sincs.
4. **A javítás munkalistája a kör mappájában.** Írd meg a bukott kör mappájába a `test-report/<val-mappa>/round-NN/validate-task.md` munkalistát a lenti sablon szerint, a fájl-író eszközzel (nem shell-átirányítással): a kör minden `<status:must_fix>` tétele (bukott teszt, plugin-tétel — `<példány>: <id>` —, `DoD-NN`, `MF-NN`, `TMF-NN`), és a javításra kiválasztott `<status:suggested>` / `<status:nice_to_have>` tétel (`SG-NN` / `NH-NN`, `TSG-NN` / `TNH-NN`), tételenként a javító ágenssel, a bizonyíték helyével és az ellenőrző paranccsal. **A munkalistát nem a `tasks.md`-be írod** — az a ciklus szerződése (bele csak mechanikus javítás és egy jóváhagyott drift szekciója kerül), a munkalista körhöz kötött. **Üres listával nem indul javítás** — ha nincs konkrét javítandó tétel (pl. egy projekt-szintű küszöb kód-tétel nélkül), a hurok megáll (VD5, 7. eset).
5. **Marker (VD6) — csak az első javítás előtt.** A `tasks.md` státusza `<status:ready_for_validate> [validate-loop]` lesz: a státusz marad, a marker jelzi, hogy a hurok fut (a megszakadás felismeréséhez). A javító ágens a `tasks.md`-hez csak egy beépített drift `## drift-NN` szekciójának pipáiért nyúl.
6. **Pillanatkép** — az írás-hatókör kapu `--snapshot` hívása (lásd fent), a javító ágens indítása előtt.
7. **A javító ágens indítása (VD2) — a tételek `javító:` mezője szerint.** A munkalista minden tétele hordozza a javítóját: a review-tételé (`MF-NN`, `SG-NN`, `NH-NN`, `TMF-NN`, …) `as-review-fixer`; a plugin-tételé `as-implement-fixer` (a PR körében `as-review-fixer`); a teszt, a DoD és a próba-telepítés tételéé `as-implement-fixer`. Ha a munkalistán **csak** `as-review-fixer` tétel van → `as-review-fixer`; egyébként `as-implement-fixer`. Ha **mindkettő** van, előbb az `as-implement-fixer` fut (a zöld teszt az alap), utána ugyanabban az iterációban az `as-review-fixer`, ugyanarra a munkalistára (mindkettő csak a saját tételeit pipálja). Ugyanaz a pillanatkép és ugyanaz a két kapu fedi mindkettőt (lásd „A javító ágensek indítása").
8. **A két kapu (VD3a).** A javító ágens(ek) visszatérése után az írás-hatókör kapu `--compare` hívása, utána a `contract-guard.py`. Sértés → visszaállítás, és megállás (VD5, 3. eset). **Utána rögzítsd a javítást a lezárt körben** — a „<sec:round_fixed_items>” tábla (a javító ágensek `JAVÍTVA:` sorai **szó szerint**, tételenként egy objektum a fájlban) és a döntés kiegészítése a javítókkal és a két kapu ítéletével:
   Előbb a fájl-író eszközzel (nem shell-átirányítással, nem `echo`-val) írd meg a kör mappájába a `round-NN/fix-items.json`-t — a javító ágensek `JAVÍTVA:` sorai **szó szerint**, tételenként egy objektum (az `OK:` sor a `cause`-ba), a nem javított tételek a `wontfix`-be:
   ```json
   {"items": [
      {"id": "DoD-03", "what": "a correlationId a válasz fejlécébe kerül", "files": ["src/verify.ts"]},
      {"id": "MF-01", "what": "a lejárat ellenőrzése a verifyToken()-be került", "files": ["src/auth.ts", "src/auth.test.ts"],
       "cause": "OK: ellenőrzött — round-01/auth.log"}],
    "wontfix": [{"id": "NH-01", "reason": "a ciklus hatókörén kívül esik"}]}
   ```
   Utána:
   ```bash
   python3 <platform-scripts-mappa>/round-log.py fix \
     specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/validation-report.md \
     --items-file specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/fix-items.json \
     --fixer as-implement-fixer --fixer as-review-fixer \
     --scope-json specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN/scope-after.json \
     --verdict "write-scope=CLEAN;contract=CLEAN"
   ```
   **Az ágensből jött szöveg nem kerül shell-argumentumba** (egy backtick vagy `$` benne parancs-helyettesítés lenne) — a régi `--item` / `--wontfix` kapcsoló megszűnt.
   - **A `Fájlok` oszlopot gép ellenőrzi:** ha a javító olyan fájlt nevez meg, amely nem változott, vagy egy változott fájl (a ciklus `test-report/` mappáján kívül) egyetlen tételhez sem tartozik, a szkript `exit 1`-gyel megáll — ilyenkor kérdezd vissza a javítót, vagy a tétel nélküli változást egy `{"id": "egyéb", "what": "<indok>", "files": [...]}` tétellel rögzítsd. A `--verdict` a két kapu kimenetének utolsó `VERDICT:` szava; enélkül a `validate-gate-check.py` jelez.
   - **Ha a javító ágens `FUTTATÁS BLOKKOLVA (EX1)` jelzéssel tért vissza** (nem tudta lefuttatni az ellenőrző parancsot, mert a subagentje nem kaphat parancs-jóváhagyást): ez **nem** hiba és **nem** megállási ok — a javítás elkészült, csak az ellenőrzés maradt el. A következő kör `run-tests.py` futása úgyis lefuttatja a teljes gyors készletet.
9. **Újra-validálás — gyors körrel (VD10).** A javítás után **nem** a teljes menet indul: a teljes gyors teszt-készlet fut, plusz a bukott item(ek), ha a bukás nehéz teszt, plugin-tétel (csak a bukott példány: `--only <példány>`) vagy review-finding volt (utóbbinál az `as-reviewer` gyors körös futása, az előző kör review-jával). Ez egy **új kör** — a végén megint pontosan egy naplóbejegyzés készül. Segédkód-körös validálásban a javítás után is segédkód-kör jön (csak a gyors tesztek).
   - **FAIL** → új iteráció az 1. ponttól (megint gyors kör).
   - **Zöld** → **még NEM PASS.** Naplózd (`--result PASS --round-type gyors`), és azonnal, javítás nélkül indíts egy **TELJES megerősítő kört** (gyors tesztek → statikus réteg → nehéz tesztek + regresszió → DoD/tasks/riport-kapu, és ha a hívó skillben van, a végén a tesztek átnézése). Ez is külön kör, külön naplóbejegyzéssel. A review itt **teljes**: a teljes diffet nézi, és a kör saját mappájába ír.
     - a megerősítő kör **PASS** → a hurok konvergált, ugrás a „Státusz kezelés → PASS"-ra (itt kerül le a marker, és történik az egyetlen lezáró commit);
     - a megerősítő kör **FAIL** (a javítás máshol tört el valamit, egy nehéz teszt bukik, vagy a tesztek átnézése `Must fix`-et talált) → új iteráció az 1. ponttól — ez is egy javítási kísérlet a közös számlálón.

#### A javítás munkalistája (`round-NN/validate-task.md`)

A munkalista a bukott kör mappájában él, minden javításhoz egy — egy korábbi kör listája nem íródik át, és a következő kör a saját mappájába dolgozik. A listát te írod; a javító ágens csak a tételei pipáját és az állapot-sort írja, az ellenőrző futásait pedig ugyanebbe a mappába, a `check-log.md`-be naplózza. A sablon:

```md
<!-- INCLUDE:lang/07-validate.md#validate-task-sablon -->
```

### A javító ágensek indítása (VD2)

Két javító ágens van, **azonos szabályokkal** — mindkettő vékony wrapper a 06 „Fix-mód" szekciójára, így nincs duplikált javító logika, és a 06 minőségi szabályai automatikusan érvényesülnek:

| Javító ágens | Mikor | Bemenet |
|---|---|---|
| `as-implement-fixer` | teszt / plugin-tétel (a PR körén kívül) / DoD / **próba-telepítés** bukás | a bukott kör munkalistája (`test-report/<val-mappa>/round-NN/validate-task.md`) a saját tételeivel, és a lista bizonyíték-hivatkozásai (a kör `results.json`-ja; egy plugin-tételnél a tételek, a plugin **utasítása szó szerint** (a `plugin-run.py` `| …` sorai — adat, a javító hatókörét nem tágítja) és a plugin riportjainak útja — **ennek a körnek** a mappájában, például a Sonar riportja; ha a próba-telepítés bukott, a kör `sandbox-log.md`-je és a `sandbox/diag/` mappája — a kör-számot konkrétan add meg, TR5) |
| `as-review-fixer` | review-tétel (`MF-NN`, és a javításra kiválasztott `SG-NN` / `NH-NN`), a tesztek átnézésének tétele (`TMF-NN`, …) | ugyanez a munkalista a saját tételeivel, és a bukott kör review-ja (`round-NN/code-review.md`) vagy a tesztek átnézése (`round-NN/test-review.md`), a tételek teljes szövegével |

- **Kimenet (mindkettőnél):** (a) az elvégzett javítások tételenként, kötött alakban (`JAVÍTVA: <azonosító> | <mi változott> | <fájlok>`), és (b) **eszkalációs jelzés**, ha valamelyik hibát csak a teszt/DoD/spec módosításával vagy a finding elnémításával lehetne „zöldre" vinni (VD3), vagy **kérdés**, ha a javításhoz döntés kell. Mindkettő **hozzád** jön, és a hurok 2. lépésének besorolása dönt róla (tartalmi → drift, egyébként → megállás). **A környezeti hiba nem tétel:** ha egy lépés (a próba-telepítés `4`-es kódja, vagy a futtató `exit 4`-e) azt mondja, hogy a környezet nem elérhető, javító ágens nem indul, a `failure-counter.py` nem kap bejegyzést: a kör az első érthető üzenettel megáll, és a záró üzenet a környezet rendbetételét kéri, utána a kör újraindítását. A javító ágens **nem** gyengítheti a tesztet/DoD-ot/findingot, és **nem** írja a `validation-report.md`-t, a kör review-ját, a tesztek átnézését, a `tasks.md`-t — a riportot te (az orchestrátor) írod, a review az `as-reviewer`-é, a tesztek átnézése az `as-test-reviewer`-é.

### Megállás: a validálás emberre vár (VD5)

Ha a hurok megáll — elfogyott a három javítási kísérlet, egy nem javítható eset jött, vagy a hívó nem engedett javítást —, a teendő mindig ugyanaz. **A validálás nem állít státuszt a tervezési dokumentumokon**, és a hibaleírás nem küld vissza tervezési fázisba: a terv és a spec hibája mechanikus javítás vagy drift (VD3b). A hibaleírás a **valódi megállást** írja le — külső ok, a hurok nem konvergál, a drift-korlát, vagy a PR körében a jóváhagyás hiánya.

**Melyik fázisban lehet a hiba** — a hibaleírás `<field:f_fv_phase>` mezője, indoklással:
- a kód hibás, és a javítás három próbára sem sikerült, vagy **kódszintű** döntés kell hozzá → `06`;
- a spec / `DoD` szintű döntés (egy `DoD-NN` vagy spec-mondat tartalma) → `drift-NN` — helyi futásban is: a drift útja, nem a `06`. Egy `[<status:spec_conflict_marker>: …]` jelölésű nyitott tétel mellett a mező nem lehet `06` (a `validate-gate-check.py` ezt bukatja);
- a generált dokumentáció → `08`;
- a PR körében egy tartalmi hiány → a drift-javaslat sorszáma (`drift-NN`): a felhasználó dönt róla;
- a drift-korlát (egy negyedik drift kellene) → nincs fázis, a felhasználó dönt: a hibaleírás és a záró üzenet a nyitott spec-kérdést adja döntésre — nem az `/as-implement` parancsot;
- környezet, egy másik ciklus regressziója, projekt-szintű küszöb → nincs fázis, ember dönt.

**Teendő, sorban:**
1. **A riport végállapota:** ha a kör még nyitott (a megállás oka egy kör közbeni eset, pl. a `run-tests.py` `exit 4`-e), `round-log.py close` a kör eredményével (FAIL, a bukott item a megállás oka) és a `--final "FAIL (megállt)"` kapcsolóval; ha a kör már le van zárva (a `failure-counter.py` `exit 3`/`4`-e után), `round-log.py final … --final "FAIL (megállt)"`. Mindkettő a riport fejlécébe és az összegzésbe írja a végállapotot.
2. **A hibaleírás:** írd meg a következő szabad sorszámú `failed-validation-NN.md`-t a lenti *A validálási hibaleírás* szerint. Utána a kapu: `validate-gate-check.py … --stage close` — bukik, ha egy `[<status:spec_conflict_marker>: …]` jelölésű nyitott tétel mellett a `<field:f_fv_phase>` `06`.
2.b **A dev deploy visszaállítása** (ha a futás közben a 3/c lépés a dev-környezetre telepített, és a `<val-mappa>` nem `dev-test`): `run-tests.py --conventions conventions.md --deploy-failure specs/cycle-NN-<cycle-name>/test-report/<val-mappa>` — a script a legutolsó telepítő kör `dev-deploy/` mappájába előbb a diagnosztikát, utána a `rollback.log`-ot írja; ha a validálás nem telepített, nincs mit visszaállítani (`exit 0`). `exit 1` → a visszaállítás is bukott: a záró üzenet **hangsúlyosan** kimondja, hogy a dev-környezet a hibás verzión áll. A `dev-test` mappában a visszaállítás a ciklusvég megállásáé.
3. **A számláló:** `failure-counter.py … --result STOP --details "<a megállás oka>"` — ez zárja le az aktuális validálást; a következő `/as-validate` futás nulláról számol.
3.b **Az `after_validate` pont a megállás ágán:** `plugin-run.py --point after_validate --stopped …` (lásd „A validálás vége”) — egyszer, a lezáró commit előtt.
4. **A marker:** vedd le a `[validate-loop]` markert a `tasks.md`-ről (a státusz `<status:ready_for_validate>` marad) — a megállás nyoma a hibaleírás, nem a marker.
5. **Egyetlen lezáró commit** (VD8) — a *Fázis-záró commit* szekció eljárása szerint, **kötelező** (a megállás sem kivétel). A commit viszi a hibaleírást, a munkalistát és a kör bizonyítékait.
6. **A folytatás a felhasználó szeme elé:** a konzolon a teljes folytató prompt (lásd *A megállás jelzése*) — melyik fázis, a pontos parancs a hibaleírásra mutató `input:`-tal, és egy-két mondat arról, mit kell abban figyelembe venni. Ne folytasd a javítást a felhasználó válasza nélkül.

### A validálás vége — az `after_validate` pont (egyszer, minden kimeneten)

A validálás zárásakor — a PASS ágán és minden megálláson is, **egyszer**, a lezáró commit **előtt** — a pont-futtató az `after_validate` pont pluginjait futtatja, utána a pont takarításait (például a Sonar leállítja a saját helyi konténerét, és törli a ciklus elemzését), a validálás **utolsó körének** mappájával:

```bash
# a PASS ágán:
python3 <platform-scripts-mappa>/plugin-run.py --point after_validate \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN
# a megállás ágán (a `FAIL_*` itt csak figyelmeztet):
python3 <platform-scripts-mappa>/plugin-run.py --point after_validate --stopped \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/round-NN
```

- **`exit 0`** → tovább a lezárásra; a takarítás figyelmeztető sora (`⚠ … figyelmeztetés`) a riportba kerül, nem állít meg semmit;
- **`exit 2`** (csak a PASS ágán) → a validálás **nem zárul PASS-szal**: egy plugin `FAIL_*`-t adott (például egy elfogadási ellenőrzés bukott) — a megállás ága jön (VD5), a pont már lefutott, újra nem hívod;
- **`exit 3`** → egy `mcp` / `agent` példány hívása (a plugin-pontok közös leírása szerint), utána a kiírt `--resume`.

A pont egy mappában egyszer fut: ha egy megszakadt futás után újra hívod, a rögzített eredményt adja.

### Commit-stratégia a hurokban (VD8)

- **A hurokban nincs iterációnkénti commit** — a korábbi FAIL-enkénti commit megszűnik.
- **Egyetlen lezáró commit** a hurok végén (PASS vagy megállás), a hívó skill fázis-záró commitjának eljárásával.
- **Megszakítás-biztos:** a köztes commit hiányát a bukás-számláló, a riport kör-blokkjai, a körök munkalistái és a `[validate-loop]` státusz-marker pótolja — ezekből a folytatás rekonstruálható (lásd „Megszakított futás kezelése").

**A lezáró commit KÖTELEZŐ, kivétel nélkül minden lezáró ágon** (PASS, megállás) — az eljárást lásd a *Fázis-záró commit* szekcióban. Commit nélkül nem adhatod vissza a vezérlést a felhasználónak.

<!-- ANCHOR:loop-fail-escalation -->
### FAIL — a javítás előkészítése (a hurok 1–8. lépése)

Ha bármely teszt, plugin-tétel, a review, a DoD vagy a tesztek átnézése hibázik, **nem** adod vissza a vezérlést a felhasználónak — a hurok következő iterációját készíted elő és indítod (lásd „Az önjavító hurok"). Lépések **sorban**:

```
[ ] 0. validation-report.md létezik, és a ## <sec:round> N blokk a kör ELEJÉN megnyílt
        (0/b lépés) — ha nincs, a riport üres → pótold, mielőtt továbbmész
[ ] 1. ## <sec:round> N blokk lezárva (VD9, 5. lépés): lépés-tábla a végrehajtási
        sorrenddel + az as-test-runner bizonyítékaival, a „Megállapítások” tábla,
        DoD-tábla, a kör döntése
[ ] 2. failure-counter.py EGYSZER, a kör VÉGÉN (--result FAIL + a kör ÖSSZES bukott
        iteme + --round-type); exit 1 → javítsd a hívást (kézzel naplózni TILOS)
[ ] 3. BESOROLÁS a megállás ELŐTT: van-e tartalmi nyitott Must fix (VD3b,
        [spec-ütközés] jelölés, eszkaláció)? → igen: drift (--can-open-drift),
        a 3 kísérlet elfogyása sem zárja ki; nem: exit 3/4 → megállás (VD5);
        nem javítható eset / nem javíthat a hívó → megállás (VD5)
[ ] 4. round-NN/validate-task.md megírva (a kör mappájában — NEM a tasks.md-ben):
        tételenként a javító ágens, a bizonyíték helye (a kör-számmal, TR5),
        az ellenőrző parancs ⚠ üres lista (QG1) → nem indul javítás
[ ] 5. tasks.md státusz → <status:ready_for_validate> [validate-loop] (VD6)
[ ] 6. write-scope-check.py --snapshot a kör mappájába
[ ] 7. javító ágens(ek) indítva a munkalistával (VD2)
[ ] 8. write-scope-check.py --compare --round-dir + contract-guard.py (VD3a):
        sértés → visszaállítás + megállás; eszkaláció / kérdés → a 3. pont
        besorolása (tartalmi → drift, egyébként → megállás);
        egyébként → round-log.py fix → új kör (gyors)
```

**A FAIL ág itt NEM commitol és NEM ad vissza vezérlést a felhasználónak** — a commit a hurok végén egyetlen alkalommal történik (VD8), a felhasználói érintkezés pedig csak a megállásnál (VD7).

#### A megállás jelzése a felhasználónak (VD5)

A „Hol járunk" fejléccel (LC2), a hibaleírás adataival kitöltve:
<!-- INCLUDE:lang/07-validate.md#megallas-folytatas-uzenet -->

#### A validálási hibaleírás (`failed-validation-NN.md`)

Ha a hurok emberre vár, a teendőt egy fázistól független hibaleírás rögzíti a kör-mappák mellett: `test-report/<val-mappa>/failed-validation-NN.md`, `<status:fv_open>` státusszal. **A sorszámot ne számold kézzel** — a mappában a következő szabad sorszám, amely sosem hasznosul újra:

```bash
python3 <platform-scripts-mappa>/failed-validation.py next specs/cycle-NN-<cycle-name> --folder <val-mappa>
```

A kimenet `path:` sora a fájl útvonala; az `<ui:mk_previous>:` sor a legutóbbi leírás és a státusza. A szöveg a ciklust nem ismerő olvasónak szól: teljes mondatok, `fájl:sor`, a bizonyíték fájljára mutató relatív link, szabálykód nélkül; a *Miért állt meg* szakasz megnevezi a megállás okát (az elfogyott javítási kísérletek, vagy a nem javítható esetek közül melyik, vagy hogy a hívó nem engedett javítást). Ha egy korábbi leírás bedolgozása után jön újra bukás, a régi leírás marad, ahogy van, és az új a `**Előzmény:**` sorában hivatkozik rá. A fogadó fázis ebből nyitja újra a saját dokumentumát. **A lezárás:** a `<status:fv_closed>` státuszt a validálás következő zöld futása írja (lásd „Státusz kezelés → PASS"). A sablon:

**A kiváltó ok: ellenőrzött vagy feltevés — a leírás előtt.** Egy hibaleírás téves oka a fogadó fázist rossz javításra küldi, és az ok a következő leírásba is öröklődik. Ezért a leírás előtt az okot **ellenőrzöd**, a bukás jellege szerint: **konfigurációs vagy kapcsolati hibánál** (TLS, URL, hitelesítés, időtúllépés) kereséssel nézd meg, hogy a kód **valóban olvassa-e** a konfiguráció kulcsát, és hogy a telepített példány **mit kapott** (telepítési bukásnál a diagnosztika `deploy-snapshot.md`-je: a környezeti változók és a csatolt források nevei és kulcsai); **kódhibánál** reprodukáld helyben (egy teszt vagy parancs, a kimenete a bizonyíték-mappába). A fejléc `Kiváltó ok` mezője ennek eredménye: `ellenőrzött` — az `Ellenőrzés módja` egy, a bizonyíték-mappában lévő kimenetet vagy egy `fájl:sor`-t nevez; `feltevés` — a „Melyik fázisban lehet a hiba” szakasz kimondja, hogy feltevés, és a „Hogyan folytasd” első lépése az ok ellenőrzése. Ha van előzmény, az **előzmény oka nem öröklődik**: a „Az előzmény oka ennél a bukásnál” mondat kimondja (`ugyanaz` · `más ok` · `nem vizsgált`). A commit előtt a kapu: `python3 <platform-scripts-mappa>/failed-validation.py check <a leírás útvonala>` → `exit 1` a hiányzó elem nevével (javítsd, és futtasd újra).

```md
<!-- INCLUDE:lang/07-validate.md#failed-validation-sablon -->
```
