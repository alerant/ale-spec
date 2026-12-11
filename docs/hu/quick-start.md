# Quick start

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

Ez az oldal **egy teljes ciklust visz végig egy kis példán**, lépésről lépésre: mit írsz be, milyen fájl keletkezik, és mivel zárul a lépés. A példa a keret saját tesztkészletének projektje — `textkit`, egy apró, függőség nélküli Python-könyvtár (`src/textkit/`, `unittest`-tel) —, a ciklus pedig egy új `slugify(text)` függvény. A záró üzenetek egy valódi futásból valók (Claude Code, magyar prompt- és projekt-nyelv); a commit-azonosítók helyén `<sha>` áll, és a hosszabb üzeneteknek csak a vége szerepel.

**Egy szabály végig:** minden lépés egy **záró üzenettel** ér véget, amelynek a vége mindig ugyanaz — a commit, a következő lépés leírásának linkje, a `/clear` felszólítás és **a következő parancs, bemásolható alakban**. A fázisok közti utat tehát nem kell fejben tartani: a parancsot a keret adja.

## Telepítés

```bash
git clone <a-alespec-repó-url-je>
cd alespec
./install.sh --platform claude --prompt-lang hu --project-lang hu --path ~/textkit
```

**Keletkezik:** a projektben a `.claude/skills/as-*/`, `.claude/agents/`, `.claude/scripts/` (a keret scriptjei), egy `alespec-install.json`, és a `.alespec-docs/` — ez a dokumentáció, a projekt nyelvén; az induló fájlja a `.alespec-docs/00-KEZDD-ITT.md`. Kérdésed van a keretről? `/as-help <kérdés>` — ebből a mappából válaszol. A projekt gyökerében a parancssor is ott van: `./alespec help` (Windowson `.\alespec.ps1 help`) a parancsait sorolja — például `./alespec doctor`, a telepítés állapota. Az előfeltételek és a többi platform: [Installáció](installation.md).

### Gyakorló telepítés (`--training-mode`)

Oktatáshoz, gyakorláshoz: a `--training-mode` kapcsolóval a tervezés (`/as-write-spec`, `/as-write-code-plan`, `/as-write-test-plan`, `/as-write-tasks`, `/as-quick-flow`), az elemzés (`/as-analyze`) és a két validálás (`/as-validate`, `/as-validate-quick-flow`) egy **rövid, percek alatt lefutó** változattal települ — a tervezésben a modell kérdezés helyett dönt, és a záró üzenetben felsorolja a döntéseit; két elemzés egy javító lépéssel, illetve legfeljebb két validálási kör egy javítással, utána nyitott tétellel is tovább; a parancsok ugyanazok.

```bash
./install.sh --platform claude --prompt-lang hu --project-lang hu --path ~/textkit --training-mode
```

**Éles projektre nem való:** minden ciklus-fájl, a `specs/roadmap.md` és a `conventions.md` elejére ez a piros figyelmeztetés kerül:

```markdown
> [!CAUTION]
> ❗ **GYAKORLÓ MÓD — ÉLES (PRODUCTION) HASZNÁLATRA TILOS.** Ez a fájl egy `--training-mode`-dal telepített keretben készült: az elemzés és a validálás rövidített: a validálás legfeljebb két kört fut egy javítással, és nyitott tétellel is továbbléphet.
```

Izolált ciklusvéggel, központosítottal csak szabály alapúan (`--ci-agent none`) adható meg; a teljes változathoz telepíts újra a kapcsoló nélkül (`--force`). A részletek: [Gyakorló mód](installation.md#gyakorló-mód---training-mode).

### PR-es lezárás izolált módban

Ha a ciklus végén PR-t adsz fel, és a PR-t a projekt saját CI-a dolgozza fel (a saját szabályai szerint, nem a keret), az **izolált** ciklusvég elég — a `.ci/` mappa és a CI-ágens nem kell hozzá:

```bash
./install.sh --platform claude --prompt-lang hu --project-lang hu --path ~/textkit \
             --sdd-mode isolated --git-provider github      # vagy: --git-provider gitlab
```

A `/as-project-setup` ciklusvég-kérdésére („Van-e PR feladás?”) `igen` → a `conventions.md` `## Review and merge` szakaszába `PR submission: yes` kerül. A ciklus végén a `/as-merge-deploy-test` helyett két lépés jön: `/as-create-pr` (a fejlesztő gépéről nyitja a PR-t, `gh pr create` / `glab mr create`), majd a CI zöldje és a jóváhagyás után `/as-merge` — vagy, ha a PR-t a szolgáltató felületén olvasztjátok be, a beolvasztás után `/as-finish-pr`. A gyakorló móddal együtt is működik (`--training-mode`).

## Projekt-beállítás

```
/as-project-setup
```

A keret a repó fájljaiból javasol (itt: Python, `unittest`, a teszt-parancs): a beállítás motorja kérdez, a modell ajánl; a mag kérdései után a ciklusok előfeltételét (architektúra, referenciák, teszt-konvenciók) kérdezi, a többi beállítást egy táblában kéri jóváhagyásra (`mind ok`). A próbák — a teszt-parancs próba-futása, a tábla ellenőrzése — a jóváhagyás után futnak.

Egy üres projektben az első kérdés az, hogy akarsz-e előbb dokumentum-kezelő pluginokat beállítani (LLD / HLD a Confluence-ben, céges tudásbázis, Jira). Itt `nem` (a textkit dokumentumai a repóban vannak); ha az LLD a Confluence-ben áll, `igen` — akkor előbb a pluginok készülnek el, és a második `/as-project-setup` már az LLD-ből javasol ([Üres projektben előbb a pluginok](plugins.md#empty-project)).

**Keletkezik:** `conventions.md` (a projekt konvenciói — benne az architektúra és a begyűjtött projekt-dokumentációk), `specs/test-conventions.md` (a teszt-konvenciók; mindhárom a ciklusok előfeltétele, lehet „még nincs megadva” is), `VERSION` (`0.1.0`), `.alespec-env/`; a `feature/project-setup` ág beolvad a `main`-be (PR-es projektben a záró üzenet az `/as-create-pr`-t adja: a beállítás is PR-rel kerül a fő ágra).

```text
A projekt konvenciók rögzítve. Megkezdhető a ciklusok kezelése.

A fázis commitja: `<sha>` — Merge feature/project-setup: 00-project-setup
A(z) `/as-add-cycles` leírása: https://…/docs/hu/skills-and-agents.md#as-add-cycles
Az új lépés megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:
/as-add-cycles
```

## Ciklus felvétele

```
/as-add-cycles
```

Elmondod, mit szeretnél (*„a `textkit` kapjon egy `slugify` függvényt URL-barát slugokhoz”*); a keret ciklusra bontja, és megnyitja a ciklus ágát.

**Keletkezik:** `specs/roadmap.md`, `specs/cycle-01-slugify/` (benne a kitölthető `cycle-design-input.md`), az ág: `feature/cycle-01-slugify`.

```text
A fázis commitja: `<sha>` — cycle-01: 01-cycles
A(z) `/as-write-spec` leírása: https://…/docs/hu/skills-and-agents.md#as-write-spec
Az új lépés megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:
/as-write-spec input: @specs/roadmap.md, ciklus: cycle-01-slugify
```

## Specifikáció

```
/as-write-spec input: @specs/roadmap.md, ciklus: cycle-01-slugify
```

A spec eldönthető állításokban írja le a viselkedést: példák (`"Hello, World!"` → `"hello-world"`), teszt-esetek, elfogadási feltételek (`DoD-NN`), mindegyikhez a bizonyítékával. Ha valami nyitott, egy körben legfeljebb öt kérdést kapsz, mindegyiket javaslattal (`mind ok` = minden javaslat elfogadva); az apróságok javasolt alapértékkel, jóváhagyandó feltevésként állnak a specben.

**Keletkezik:** `spec.md` (`Tervezésre kész`), `spec-questions.md`.

**Opcionális külső review:** a megerősítés helyett a kész spec-re PR-t (GitLabon MR-t) kérhetsz egy kollégától — `/as-external-review-create`; amíg a kör tart, a ciklus zárva: a kolléga megjegyzéseit és jóváhagyását az `/as-external-review-process` dolgozza fel, és a jóváhagyás után ez olvasztja be a PR-t és zárja a fázist ([A ciklus fájljai](cycle-artifacts.md)). A tervre ugyanez egészben kérhető, a teszt-terv végén.

```text
A spec kész. Folytathatjuk a 3. lépéssel (plan).

A fázis commitja: `<sha>` — cycle-01: 02-spec
A(z) `/as-write-code-plan` leírása: https://…/docs/hu/skills-and-agents.md#as-write-code-plan
Az új lépés megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:
/as-write-code-plan input: @specs/cycle-01-slugify/spec.md, ciklus: cycle-01-slugify
```

## A terv kód-oldala és teszt-oldala

```
/as-write-code-plan input: @specs/cycle-01-slugify/spec.md, ciklus: cycle-01-slugify
```

Majd a záró üzenet parancsával:

```
/as-write-test-plan input: @specs/cycle-01-slugify/plan.md
```

Ugyanabba a `plan.md`-be előbb a kód-oldal kerül (melyik fájl, mi változik, miért), utána a teszt-oldal (forgatókönyvek, a gépi futtatási tábla, a tesztfájlok adatlapja). Mindkettőt a gépi kapu zárja.

**Keletkezik:** `plan.md` (`Task írásra kész`), `plan-questions.md`.

```text
ANALYZE-GATE: 0 Must fix, 0 Nice to have

A plan kész. Folytathatjuk a 4. lépéssel (tasks): plan.md
…
/as-write-tasks input: @specs/cycle-01-slugify/plan.md
```

## Feladatlista és ellenőrzés

```
/as-write-tasks input: @specs/cycle-01-slugify/plan.md
```

A terv mérhető feladatokra bomlik: először a piros teszt (`[RED]`), utána a kód (`[GREEN]`), majd tesztenként külön ellenőrző lépés (a jelölők jelentése, példákkal: [A `tasks.md` jelölői — TDD](cycle-artifacts.md#a-tasksmd-jelölői--tdd)). Utána az ellenőrzés (`/as-analyze`) a specet, a tervet és a feladatlistát egymáshoz méri; a talált hibát a javító ágensek javítják, a döntést igénylő tételről egy kérdésben, ajánlással kérdez. A [gyakorló telepítésben](installation.md#gyakorló-mód---training-mode) a javaslatokról a modell dönt, két elemzés fut, egy javító lépéssel, újraelemzés nélkül (javítás után egy rövid záró ellenőrzéssel).

```
/as-analyze input: @specs/cycle-01-slugify
```

**Keletkezik:** `tasks.md` (`Implementálásra kész`), `analyze/analyze-report.md` (`PASS`).

```text
A fázis commitja: `<sha>` — cycle-01: 05-analyze
A(z) `/as-implement` leírása: https://…/docs/hu/skills-and-agents.md#as-implement
Az új lépés megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:
/as-implement input: @specs/cycle-01-slugify/tasks.md
```

## Implementáció

```
/as-implement input: @specs/cycle-01-slugify/tasks.md
```

A feladatok sorban, taskonként commitolva; a piros tesztnek valóban pirosnak kell lennie, mielőtt a kód elkészül.

**Keletkezik:** a `slugify` a `src/textkit/__init__.py`-ban, a tesztek a `tests/test_textkit.py`-ban, a napló a `test-report/implement/check-log.md`-ben; a `tasks.md` `Validálásra kész`.

```text
Az implementáció kész: a `slugify` bekerült a `src/textkit/__init__.py`-ba, a hét új egységteszt a `tests/test_textkit.py`-ba. A `T001` teszt először valóban piros volt (ImportError). A teljes készlet zöld: 11 teszt fut, 0 bukott.
…
/as-validate input: @specs/cycle-01-slugify
```

## Validálás

```
/as-validate input: @specs/cycle-01-slugify
```

Gyors tesztek, statikus ellenőrzés, kódreview, nehéz tesztek és a DoD-kapu egy önjavító körben, legfeljebb három javítási kísérlettel. A zöld kör végén egy ágens a teszteket is átnézi. Gyakorló telepítésben legfeljebb két kör fut, egy javítással, tesztátnézés és telepítés nélkül — egy kör gépi részét egy script végzi, összesen körülbelül tíz perc alatt; a 2. kör után a nyitva maradt tételekkel is tovább lehet lépni.

**Keletkezik:** `test-report/validate/validation-report.md`, körönként `round-NN/` (review, eredmények); a spec, a terv és a feladatlista `Kész`.

```text
A fázis commitja: `<sha>` — cycle-01: 07-validate
A(z) `/as-doc-sync` leírása: https://…/docs/hu/skills-and-agents.md#as-doc-sync
Az új lépés megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:
/as-doc-sync input: @specs/cycle-01-slugify
```

## Dokumentáció-szinkron

```
/as-doc-sync input: @specs/cycle-01-slugify
```

Az első ciklusban a `docs-generated/` mappa most születik: a keret egy kérdésben megkérdezi, a teljes rendszert írja-e le a kódból, vagy csak a ciklust (meglévő kódbázisnál az első az ajánlás — lásd [Meglévő kódbázis](existing-project.md)).

**Keletkezik:** `docs-generated/` (`system-overview.md`, `architecture.md`, `CHANGELOG.md`, a mappa-index), és ha van visszatérő teszt-elvárás, a `specs/test-conventions.md`.

```text
A dokumentáció szinkronban van a megvalósult rendszerrel, a konzisztencia-kapu zöld. Folytathatjuk a 9. lépéssel: review & merge (09).
…
/as-merge-deploy-test input: @specs/cycle-01-slugify
```

## Beolvasztás

```
/as-merge-deploy-test input: @specs/cycle-01-slugify
```

PR nélküli projektben (ez a példa) a ciklusvég ellenőrzi, hogy a validálás a mai fő ágon futott (ha a fő ág mozdult, megáll, és a szinkron meg az újravalidálás parancsát adja), lépteti a verziót (`0.1.0` → `0.2.0`), a ciklus ágán lezárja a roadmapot, és megerősítés után beolvaszt — minden commit előtt titok-próbával; ha a telepítés be van állítva (`Deploy állapota: ready`), és a projekt a ciklusvégi dev-tesztet is kéri (`Ciklusvégi dev-teszt: igen`), előtte telepít a teszt-környezetre, és dev-tesztet futtat — alapból ez a cikluson kívül, a CI-ban vagy kézzel történik. PR-es projektben izolált úton két lépés: `/as-create-pr`, majd `/as-merge`; központosított úton a `/as-create-pr` után a PR körét a CI viszi, a zöld pipa után a PR-t te olvasztod be, és utána az `/as-finish-pr` zárja le a ciklust a gépeden. A PR-es lezárás izolált módban: lásd a [Telepítés](#telepítés) példáját.

**Keletkezik:** `VERSION` `0.2.0`, a roadmapon `✅`, a ciklus a `main`-en.

```text
A fázis commitja: `<sha>` — cycle-01: 09-merge - slugify
A(z) `/as-add-cycles` leírása: https://…/docs/hu/skills-and-agents.md#as-add-cycles
Az új lépés megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:
/as-add-cycles
```

## Egy apró változás

Egy nagyon apró, viselkedést nem érintő változásra (POC, gyors beavatkozás) nem kell ciklus — de **éles kódhoz a quick-flow vagy a teljes ciklus való**:

```
/as-small-change a README-ben a „Python 3.10+” követelmény legyen „Python 3.9+”
```

Egy bekezdés terv, a változtatás, a méret-őr, a gyors tesztek, egy jóváhagyás, majd saját rövid ág, commit és fast-forward a `main`-re:

```text
Beolvasztva fast-forwarddal a `main` ágra; az ág (`feature/small-change-readme-python-39`) törölve. Push nincs.
A fázis commitja: `<sha>` — small-change: README — Python 3.9+ követelmény
A(z) `/as-small-change` leírása: https://…/docs/hu/skills-and-agents.md#as-small-change
Az apró változás a fő branch-en van (fast-forward, push nélkül). Nincs következő lépés — ha éles kódba kerülne, előbb a `/as-quick-flow` vagy egy teljes ciklus.
```

Ha a változás túl nagy, a méret-őr megállít, a változás a munkafában marad, és a záró üzenet a quick-flow parancsát adja:

```text
A változás a `main`-hez mérve: 1 fájl, 52 sor (hozzáadott + törölt); az apró út határa: 3 fájl / 30 sor.
STOP: a változás nem fér bele az apró útba. Nincs commit, a változás a munkafában marad. Javaslat: a quick-flow (kis, körülhatárolt feladat, spec-tervvel és validálással):
/as-quick-flow input: <a leírás>
```

## Egy hibabejelentés

```
/as-report-bug a slugify("Café au lait") eredménye "caf-au-lait"; azt vártam, hogy "cafe-au-lait"
```

A keret összegyűjti a hibaanyagot, egy kutató ágenssel megnézi a kódot és a specet, és **ítéletet** mond. Itt a spec éppen ezt a viselkedést írja elő, ezért „nem hiba”: a hibajegy lezárva kerül a ciklus mappájába, a futó ciklus nem függesztődik fel.

**Keletkezik:** `specs/cycle-01-slugify/bugfix-01/bug-report.md` (`Lezárva — nem hiba`).

```text
A bejelentés nem hiba (elvárt viselkedés). A spec előírja, hogy a nem ASCII betű elválasztó legyen, és az ASCII-ra átírást (`é` → `e`) kifejezetten kizárja: `specs/cycle-01-slugify/spec.md` 33. és 50. sor, valamint a DoD-05 a 120. sorban.
…
A fázis commitja: `<sha>` — cycle-01: report-bug 01
```

Valódi hibánál a keret a futó ciklus fázisa szerint ajánl: a hibajegy a ciklus része lesz, vagy külön hibajavító ciklus indul, a futót felfüggesztve. Részletek: [A hibajavítás útja](full-flow.md#bugfix-route).

## Tovább

- a részletes, fázisonkénti leírás: [Teljes alespec flow](full-flow.md);
- melyik út illik a feladathoz: [Teljes ciklus vs. quick flow](routes.md);
- ha egy lépés megáll: [Hibaelhárítás](troubleshooting.md);
- minden parancs: [Skillek, agentek és a frontmatter séma](skills-and-agents.md).
