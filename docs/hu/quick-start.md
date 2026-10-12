# Quick start

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

Az AleSpec egy fegyelmezett, spec-driven development (SDD) keretrendszer AI-ágensekkel való páros programozáshoz.

## A keretrendszer működési elve:
* **Ciklusok (Cycles):** A fejlesztést jól körülhatárolt, egyértelmű céllal leírható, könnyen kézben tartható egységekre (ciklusokra) osztjuk. Minden új ciklus saját Git branch-et kap, és a ciklus összes tervezési és naplózási dokumentuma a projekt gyökerében lévő `specs/cycle-NN-<cycle-name>/` mappába kerül.
* **Fázisok (Phases):** Minden ciklus szigorú fázisokra van bontva, amelyek végigvezetik a folyamatot a követelményektől a megvalósításig és a merge-ig.

## Teljes ciklus vs. quick flow:
A feladat összetettségétől függően kétféle flow áll rendelkezésre:
1. **Teljes SDD Flow:** Részletes specifikációt (`spec.md`), technikai tervet (`plan.md`) és feladatlistát (`tasks.md`) készít, valamint automatikus önjavító minőségi hurkokat (analyze, validate, review) futtat.
2. **Könnyű (Lightweight) Flow:** Kisebb módosításokhoz, konfigurációkhoz vagy egyszerű scriptekhez. Egy lépésben fut le, nincs külön fázisbontása.

## Alapvető parancsok (Slash Commands):
A telepítés után a platform chat felületén a `/` karakter leütésével érheted el a skilleket:

* **`/as-project-setup`**: projekt-beállítás, bármikor újrafuttatható. Az első futás rövid: a keret a repóból javasol értékeket, legfeljebb 6 fő kérdést tesz fel ajánlással (git, tech stack, teszt-stack, teszt-futtatás, Sonar, statikus és biztonsági ellenőrzések), a többi mezőt pedig egy javasolt értékes táblában egyetlen jóváhagyásra adja (`mind ok`, vagy soronként). Ami még nincs eldöntve, arra `undecided` mondható; az a fázis, amelynek a mező kell, megáll rajta, és később a `/as-project-setup <szakasz>` paranccsal pótolható (pl. `/as-project-setup deploy`). Az első futás létrehozza a `conventions.md` fájlt.
* **`/as-add-cycles`**: Új fejlesztési ciklus hozzáadása az ütemtervhez (`roadmap.md`).
* **`/as-write-spec`**: Követelmények rögzítése, új ciklus specifikációjának elkészítése (`spec.md` + `spec-questions.md`).
* **`/as-write-code-plan`**: A technikai megvalósítási terv **kód-oldala** (`plan.md` kód-szekciói + `plan-questions.md`) — koordináták, tervezett módosítások, konfiguráció, séma.
* **`/as-write-test-plan`**: Ugyanannak a `plan.md`-nek a **teszt-fele** — `TS-NN` forgatókönyvek, gépi futtatási tábla, környezet-felkészítés, tesztfájl-adatlapok.
* **`/as-write-tasks`**: A technikai terv lebontása mérhető feladatokra (`tasks.md` + `tasks-questions.md`).
* **`/as-analyze`**: Kereszt-fázisos konzisztencia-ellenőrzés és automatikus javítás (spec/plan/tasks egyezés).
* **`/as-implement`**: Tényleges kódfejlesztés a feladatlista alapján, a haladás rögzítésével a `tasks.md`-ben.
* **`/as-validate`**: Tesztek, statikus ellenőrzés **és kódreview** (as-reviewer, a végén as-test-reviewer agent) egyetlen önjavító hurokban — legfeljebb három javítási kísérlettel; sikeres futtatás után 'Kész' státusz. A jóváhagyott spec vagy terv hibája nem visz vissza tervezési fázisba: a mechanikus hibát helyben javítja, a tartalmi hiányból drift lesz, amelyet te hagysz jóvá — akkor is, ha a helyes javítás egy jóváhagyott `DoD-NN` szövegével ütközik, és a besorolás a megállás előtt fut, így a drift a három kísérlet után is jön. Ha a hurok megáll (a drift-korlátnál a nyitott spec-kérdés a te döntésed), `failed-validation-NN.md` hibaleírást készít, és kiírja, hogyan folytasd.
* **`/as-validate-quick-flow`**: ugyanez a kör és hurok az egyszerűsített flow-hoz — a quick-flow kötelező záró lépése.
* **`/as-doc-sync`**: Az élő dokumentáció (`docs-generated/`) és README-k szinkronizálása a kódváltozásokkal, valamint a `specs/test-conventions.md` (visszatérő teszt-elvárások és receptek) karbantartása.
* **`/as-merge-deploy-test`**: A ciklus lezárása, ha nincs PR feladás (`PR submission: no`): a fő branch behozása és a verzió-léptetés → ha a `conventions.md` `Deploy állapota` `ready`: deploy a teszt-környezetre és **dev-teszt** (bukáskor előbb hiba-diagnosztika, aztán visszaállítás és javító hurok — a validálás a `dev-test/` mappába, utána újra deploy és dev-teszt; a deploy-lánc első futását külön jelzi); `not-needed` mellett nincs deploy; `undecided` / `needed` / `planned` mellett a deploy és a dev-teszt kimondva kimarad, a záró üzenet a `/as-project-setup deploy` parancsot ajánlja → beolvasztás kötelező felhasználói megerősítéssel. Merge előtti tesztkör nincs: a helyi `/as-validate` a minőségi kapu, ezért ez az út **POC-ra, kísérleti, egyfejlesztős projektre** való — komolyabb fejlesztésre a PR-es ág ajánlott.
* **`/as-create-pr` → `/as-merge`**: a PR-es ág **két lépésben**, ha van PR feladás (`PR submission: yes`) — a PR megnyitása, majd a beolvasztás: az `/as-merge` behozza a fő branch-et, **lefuttatja a validálást** a `test-report/pr-validate/` mappába (központosított SDD-ben a CI-ben, javító hurokkal), és csak zöld után olvaszt be.
* **A merge után a PR-es ágon — a kereten kívül:** a dev deployt és a **valódi e2e teszteket** egy integrált környezetben a **projekt CI/CD-je** futtatja; a ciklust addigra a PR-es ágon a beolvasztás zárta le (PR nélkül a dev-teszt a keret része) ([Az Ale-spec SDLC](alespec-sdlc.md)).
* **`/as-cycle-status`**: Ciklusok státuszának ellenőrzése (interaktív TUI vagy parancssori státusz).
* **`/as-version`**: A telepített ale-spec verziója (kiadás-címke, vagy snapshot a legközelebbi kiadáshoz mérve; branch, commit) — egy sor.
* **`/as-brainstorm`**: Feltáró ötletelés és közös tervezés **a spec előtt** — perzisztens munkafájllal (`.as-brainstorm/`), olcsó `as-researcher` feltárással; a végén átad a `/as-add-cycles`-nak vagy a `/as-quick-flow`-nak.
* **`/as-quick-flow`**: Az egyszerűsített (lightweight) flow elindítása kis feladatokhoz (spec → task → implementáció).
* **`/as-export-doc`**: Verziózott PDF export a markdown doksikból (mermaid ábrákkal együtt) az `export/` mappába — paraméter nélkül az `architecture.md`-ből és a `system-overview.md`-ből.
* **`/as-manual-test-plan`**: **Kézi tesztterv** összeállítása a ciklushoz (`manual-test-plan.md`): komponens-indítás, tesztadatok, kézi hívási szekvenciák (`curl` + `.http`), elvárt eredmények és az automata tesztek eredményének helye. Két mód: `Tervezett` (implementáció előtt, a `plan.md` alapján) vagy `As-built` (validálás után, a kódhoz ellenőrizve). Előfeltétele az `analyze-report.md` `PASS` státusza; nem fázis, nem változtat ciklus-státuszt, és bármikor újrafuttatható (a kézi kiegészítéseket megőrzi).
* **`/as-run-tests`**: **Teszt-futtatás cikluson kívül**, kategóriánként (`unit`, `rest-e2e`, `ui` — a projekt szótára szerint). A `conventions.md` `## Teszt-futtatás` szekciójának projekt-szintű táblájából futtat, és a gitignore-olt `test-runs/<kategória>/<UTC-időbélyeg>/<env>/` fába ír, kategóriánkénti `latest.json` mutatóval. Nem fázis, és az eredménye **soha nem ciklus-bizonyíték** — lásd: [Élő dokumentáció](living-docs.md#test-runs--cikluson-kívüli-teszt-futtatás-as-run-tests).

---
