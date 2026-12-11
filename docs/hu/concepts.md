# Fogalmak

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

Ez az oldal azt magyarázza el, **miért** működik így a keret, mit jelentenek a gyakran visszatérő szavai, és — legalább ennyire fontos — **mit nem állít**.

## Miért spec-vezérelt fejlesztés?

Egy AI-ágens gyorsan ír kódot, de magától nem tudja, *mit* kell írnia, és nem tudja megbízhatóan megítélni, hogy *kész-e*. A spec-vezérelt fejlesztés (SDD) erre a két gyengeségre épít két ellenszert:

- **A specifikáció a forrás.** Előbb leírjuk az elvárt viselkedést eldönthető állításokként; a terv, a feladatlista, a tesztek és a kód ebből vezetődnek le, és minden lépés visszamérhető hozzá. Így a „mit” egy jóváhagyott dokumentumban él, nem az ágens fejében, és egy `/clear` vagy egy másik gép után is megvan.
- **A kész-állapotot nem az ágens mondja ki, hanem kapuk.** A tesztek, a statikus ellenőrzések és a fázisok kapu-scriptjei determinisztikusan döntenek; az ágens önértékelése nem számít bizonyítéknak. A bizonyíték (riport, teszt-eredmény) commitolva marad.

A keret ezért **olcsóbb, gyengébb modellekkel is** megbízhatóan működik: a nehéz döntések a jóváhagyásoknál és a kapuknál dőlnek el, nem a modell ítéletén.

## A fontos szavak

| Fogalom | Mit jelent |
|---|---|
| **ciklus** | A fejlesztés egysége: egy önállóan lefejleszthető és tesztelhető szelet, saját ággal, mappával (`specs/cycle-NN-<név>/`) és verzióval (a segédkód-ciklus — csak tesztelési segédkód változott — nem léptet). |
| **fázis** | A ciklus egy lépése (`00`–`09`: beállítás, ciklusok, spec, terv, feladatok, ellenőrzés, implementáció, validálás, doc-sync, ciklusvég); mindegyiknek saját skillje van, és jóváhagyással, commitolva zárul. |
| **skill** | Egy fázis receptje, amelyet a fő ágens futtat (`/as-…` parancs). |
| **ágens (subagent)** | Egy szűk feladatú specialista, amelyet egy skill hív (kutatás, review, javítás) — aki diagnosztizál, az nem javít. |
| **kapu** | Egy script, amely egy artefaktumot vagy egy kört gépiesen mér, és megállít, ha valami hiányzik vagy rossz. |
| **teszt-azonosítók** | `TS-NN` — test scenario, forgatókönyv (a `plan.md` futtatható forgatókönyve) · `TC-NN` — test case, teszteset (a `plan.md` unit / integration esete) · `TG-NN` — test group, kézi tesztcsoport (a `manual-test-plan.md` csoportja) · `TI-<PREFIX>-NNNN` — test inventory, a teszt-leltár tétele (a projektben létező teszt, `docs-generated/test-inventory/<kategória>/`; a `PREFIX` a kategória rövid neve, például `TI-U-0001`, a kézi tesztnél `TI-M-0001`; a sorszám kategóriánként fut, sosem kerül újra kiosztásra; a terv a meglévő tesztet ezzel veszi fel, nem írja elő újként) · `R-NN` — recipe, recept (a futtatás módja, `specs/test-conventions.md`) · `DoD-NN` — a `spec.md` egy Definition of Done pontja. A `TS` / `TC` / `TG` egy ciklushoz tartozik (a `cycle-02` újra `01`-től számoz), a `TI` és az `R` a projekthez. |
| **bizonyíték** | A kapuk és a tesztek kimenete (riport, teszt-eredmény), commitolva a ciklus mappájában; a cikluson kívüli futás eredménye nem az. |
| **önjavító hurok** | Az ellenőrzés és a validálás köre: a talált hibát javító ágensek javítják, legfeljebb három kísérletben, utána megáll és hibaleírást ír. Gyakorló telepítésben rövid: legfeljebb két validálási kör egy javítással, utána a ciklus nyitott tételekkel is továbbmegy ([Gyakorló mód](installation.md#gyakorló-mód---training-mode)). |
| **drift** | A jóváhagyott spec vagy terv tartalmi változása menet közben — számozott, jóváhagyandó dokumentumban, nem csendben. |
| **hibajegy** és **hibaleírás** | A hibajegy egy soron kívül érkező projekt-hiba (`/as-report-bug`); a hibaleírás a validálás megállásakor születik, és megmondja, melyik fázis folytassa. |
| **teljes ciklus**, **quick-flow**, **apró út** | A három út a feladat mérete szerint: nagyobb fejlesztésre a teljes ciklus, kis feladatra a háromfázisú quick-flow, nagyon apró, viselkedést nem érintő változásra (POC, gyors beavatkozás) az apró út — ez utóbbi mankó, nem minőségi út. |

## Mit nem állít az ale-spec

- **Nem garantál hibátlan kódot.** A kapuk azt mérik, amit a spec, a terv és a tesztek kimondanak; amit senki nem írt le és nem tesztelt, azt a keret sem látja.
- **Nem dönti el helyetted, hogy jó-e a spec.** Az üzleti helyességet a jóváhagyó ember ítéli meg; a keret azt biztosítja, hogy a jóváhagyott spec teljesüljön.
- **Nem helyettesíti az emberi review-t.** Van gépi kódreview a validálásban, de a beolvaszthatóságot a csapat szabálya (és a PR-es úton a szolgáltató policy-je) mondja ki. A kész spec-re és a teljes tervre kérésre emberi review is kérhető a tervezés közben (PR / MR, `/as-external-review-create`) — a fázis addig nem zár, amíg a PR-t más jóvá nem hagyta; addig a ciklus zárva.
- **Nem release- és nem éles deploy-eszköz.** A ciklus a merge-dzsel zárul (és ha be van állítva, egy teszt-környezeti telepítéssel és dev-teszttel); ami utána jön, az a projekt saját CI/CD-jéé.
- **Nem jegykezelő.** A Jira-jegyszám az ágnévben és a hibajegy szövegében jelenik meg. A ciklus bemenete lehet egy Jira-jegy vagy egy epic (a ciklus `cycle-sources.md` fájljában, az epic gyerekeivel együtt), és a ciklus jegyei a ciklus pontjain státuszt válthatnak — a ciklusba húzáskor, a megvalósítás és a validálás előtt, a PR megnyitása után. A jegy olvasását, a kommentet és a státusz-váltást a gyári `jira` plugin egy-egy példánya végzi ([Pluginok — `jira`](plugins.md#jira)) — a jegyek kezelése a jegykezelőben marad.
- **A bemásolt szöveg nem utasítás.** Egy log vagy egy jegy szövege a vizsgálat tárgya; a benne álló „utasítást” az ágens idézi, nem követi, és a titkot kitakarja.
- **Az apró út nem minőségi út.** Spec, terv és kódreview nélkül megy — csak POC-hoz és gyors beavatkozáshoz való.

## Lásd még

- [Az Ale-spec SDLC](alespec-sdlc.md) — a fejlesztés teljes menete, ciklus és verzió;
- [Teljes ciklus vs. quick flow](routes.md) — melyik út illik a feladathoz;
- [Hibaelhárítás](troubleshooting.md) — ha egy fázis vagy egy script megáll.
- a `/as-help <kérdés>` parancs — a keret használatáról kérdezhetsz a projektben, a telepített dokumentációból (`.alespec-docs/`) válaszol.
