# Meglévő kódbázis

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

Ez az oldal arról szól, hogyan vezeted be az ale-spec-et egy **már működő, meglévő kódbázisba** — ahol a kód évek óta él, de spec, roadmap és generált rendszerdokumentáció még nincs. A keret ugyanúgy működik, mint egy új projektben; három ponton kell másképp gondolkodni: a beállításnál, az első ciklus kiválasztásánál és a dokumentáció első felvételénél.

## A beállítás a meglévő kódból

A `/as-project-setup` rövid beállítása **a repó fájljaiból javasol**: a build-fájlokból (`pom.xml`, `package.json`, `pyproject.toml`, `*.csproj`), a CI-fájlokból (`.github/workflows/`, `.gitlab-ci.yml`, `Jenkinsfile`) és a csomagkezelőből olvassa ki a tech stacket, a teszt-keretrendszert, a teszt-futtatás parancsát, a statikus ellenőrzéseket, és ebből ajánlja a validálás ellenőrzéseit is (például egy meglévő `sonar-project.properties` kulcsát a Sonar-példánynak, egy lint-parancsot egy `command` példánynak). A Sonar alapból a validálás része: az `/as-project-setup` kérdés nélkül létrehozza a `01-sonar-local` plugin-példányt; ha a csapatnak már van Sonar-szervere, egy `sonar-remote` példány a jobb választás ([Pluginok](plugins.md#sonar-remote)). A mag kérdések (öt) mindegyike javaslattal érkezik — meglévő kódbázisnál ezek többnyire csak megerősítést kérnek. A többi mező egy javasolt értékes táblában jön, egy jóváhagyással; amit most nem tudsz eldönteni, az `undecided` maradhat, és később pótolható (`/as-project-setup <szakasz>`). A deploy alapból ki van kapcsolva (`not-needed — <indok>`, `Ciklusvégi dev-teszt: nem`) akkor is, ha a repóban telepítő fájlok vannak (`deploy/`, `k8s/`, `helm/` …) — a javaslat indoka megnevezi őket; bekapcsolni később az `/as-project-setup deploy` tudja.

**Amire figyelj:**
- a **teszt-futtatás táblájába** a meglévő tesztkészlet *valódi* parancsa kerüljön (amit a CI is futtat), gépi riporterrel (`junit.xml`) — erre épül minden későbbi validálás;
- a **tesztfájl-helyek** globjai a meglévő tesztek helyét írják le; a dokumentáció első felvételekor a teszt-leltár ezekből készül;
- a **fő branch** és az **ágnév-sablon** a csapat mai gyakorlata legyen (ha a Jira-jegyszám az ágnév része, a sablonba a `<jira>` helyőrző kerül — értéke a ciklus Jira-bemenetének fő kulcsa);
- a **projekt-referenciák** közé a céges tudásbázis és a generált dokumentumok Confluence-célja is felvehető (`/as-project-setup references`; ha nem kell: `nincs — <indok>`).

## Az első ciklus: kicsi és határolt

Az első ciklus a keret és a kódbázis „összeismerkedése”: a spec, a terv és a tesztek először találkoznak a meglévő kóddal. Válassz hozzá **egy jól körülhatárolt, kis felületű feladatot** — egy új végpontot, egy validációs szabályt, egy kisebb funkciót egy komponensben —, amelynek a viselkedése egy-két mondatban leírható, és egy-két teszttel bizonyítható.

```
/as-add-cycles
```

A `01` a roadmapba ezt az egy ciklust veszi fel; a `02` a spec írásakor a kódból és a beszélgetésből dolgozik (a rendszerdokumentáció még nincs meg). A tervezés a meglévő kódot is feltárja — egy olcsó kutató ágens keresi meg az érintett fájlokat —, így a terv a valódi kódhoz igazodik.

Ha a feladat ennél is kisebb: egy kis, körülhatárolt javításra a `/as-quick-flow`, egy nagyon apró, viselkedést nem érintő változásra (például egy config map) a `/as-small-change` is jó belépő — utóbbi POC-hoz és gyors beavatkozáshoz való, éles kódhoz nem.

## A dokumentáció első felvétele: a teljes rendszer vagy csak a ciklus

Az első ciklus `08`-as fázisa (doc-sync) a `docs-generated/` mappát először rakja össze. Ilyenkor **egy kérdésben, ajánlással** megkérdezi, mit írjon le:

- **a teljes rendszert a kódból** — a tervező ágens a kódbázist is bejárja (belépési pontok, komponensek, konfiguráció, build- és CI-fájlok), és a rendszer minden komponensét leírja; a terv nagyobb, ezért képességenként hagyod jóvá;
- **csak a ciklust** — a dokumentáció most csak azt írja le, amit a roadmap ciklusai; a rendszer többi része kimondva „még nincs leírva”.

Meglévő kódbázisnál **az első az ajánlás**, mert a roadmap itt egyetlen ciklust ír le, a rendszer többi része a kódban él. Ha a teljes leírás most túl nagy falat, a második út is rendben van: a későbbi ciklusok a saját területüket úgyis leírják. Részletek: [docs-generated/ — élő dokumentáció](living-docs.md).

A dokumentáció első felvétele a teszt-konvenciókat is elindítja: a doc-sync a meglévő anyagból (tesztek, CI-fájlok) **javaslatot** állít össze, és arról kérdez — nem üres lapról.

## Mit ne tegyél elsőre

- **Ne nagy refaktorral kezdj.** Egy modul átírása első ciklusnak túl sok ismeretlen egyszerre: a spec nem tudja leírni, mi marad változatlan.
- **Ne várd az első ciklustól a teljes régi tesztkészlet rendbetételét.** A ciklus a saját viselkedését bizonyítja; a régi tesztek a regressziós körben futnak, a hiányukat a dokumentáció első felvétele jelzi.
- **Ne írd kézzel a `docs-generated/` mappát.** Az a `08` kizárólagos területe; amit kézzel írnál, az a projekt saját `docs/` mappájába való.
- **Ne kapcsold be azonnal a központosított, PR-alapú CI-utat**, ha a csapat még csak ismerkedik a kerettel — az első ciklusokra a helyi validálás és a PR nélküli ciklusvég (vagy a PR-es út helyben) is elég; a központosított út később, egy `/as-project-setup review-and-merge` futással bekapcsolható.
- **Ne hagyd `needed` vagy `planned` állapotban a deployt a ciklusvégig**, ha a ciklus telepítést érint — a spec-írás egy kérdéssel figyelmeztet rá.

## Lásd még

- [Gyorsindítás](quick-start.md) — egy ciklus végigvitele egy kis példán;
- [Teljes ciklus vs. quick flow](routes.md) — melyik út illik a feladathoz;
- [Fogalmak](concepts.md) — miért így működik a keret, és mit nem állít.
