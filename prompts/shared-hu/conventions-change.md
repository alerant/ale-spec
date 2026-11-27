<!-- Forrás-jegyzet: mikor és hogyan módosíthat egy CIKLUS a projekt-szintű
     conventions.md-t, és mi mozog vele együtt (GC1). A 03 skill és a 03 minőségi
     kapuja (tehát az as-plan-fixer is) beemeli. Egy helyen szerkeszd. -->
**Kapu-konfiguráció együtt mozog a struktúrával (GC1).**

A `conventions.md` a **projekt** szintű igazságforrás, és a `00-project-setup` a tulajdonosa — de több **determinisztikus kapu is ebből olvas**, ezért ha egy ciklus olyat változtat, amit egy kapu itt keres, a `conventions.md`-t **ugyanabban a ciklusban** hozzá kell igazítani. Ellenkező esetben a kapu a régi helyen/értékkel keres, és a `07-validate` bukik — a hiba két fázissal később, a validálásban derül ki.

**Amit kapu olvas a `conventions.md`-ből** (ha a ciklus ezekhez hozzáér, a szekció frissítése a ciklus része):

| `conventions.md` szekció | Ki olvassa | Mi romlik el, ha nem mozog vele |
|---|---|---|
| `## <sec:cv_test_reporting>` (artefaktumok, útvonal-alap, riport-fázisok, riport-parancsok) | `report-gate-check.py` (TR3/TR6, 06 + 07) | a kapu a régi útvonalon keresi a riportot, vagy rossz fázisban kéri számon → FAIL |
| `## <sec:cv_static_checks>`, `## <sec:cv_code_analysis>` és a kódelemző pluginjának szakasza (például a `## Sonar`: projekt-kulcs, küszöbök) | `static-checks.py` és a plugin (07) | a kódelemző hibás projektre / küszöbre fut, vagy a megnevezett sora hiányzik |
| `## <sec:cv_test_tools>` / teszt-parancsok | `run-tests.py`, `as-test-runner` (07) | nem létező parancsot futtat |
| `## <sec:cv_merge_strategy>` | a ciklusvég merge-ága (`09`/`09a`–`09b`) | a merge-ág rossz úton próbálkozik |
| `## <sec:cv_review_and_merge>` | a ciklusvég skill-családja (`09`/`09a`–`09b`) | rossz topológia: a PR megkerülése vagy felesleges PR; a PR körének validálása kimarad vagy fölöslegesen fut |
| `## <sec:cv_ports>`, `## <sec:cv_env_vars_short>` | 06/07 futtatás | a teszt más konfigurációval fut, mint a fejlesztés |
| `## <sec:cv_support_code>` | `run-tests.py` termék-változás döntése (a 07 belépője, a `09` / `09b` / CI léptetése, a PR köre) | egy fel nem vett mock- vagy teszt-app-mappa felesleges teljes kört és verzióléptetést okoz |

**Hogyan módosít egy ciklus konvenciót — a négy feltétel:**
1. **Explicit döntés,** nem melléktermék: a `spec.md`-ben legyen rá `DoD-NN` pont (vagy legalább a plan `<sec:goal_and_approach>` szekciójában kimondott döntés), hogy a ciklus a konvenciót is megváltoztatja.
2. **A plan tervezi:** a `conventions.md` érintett szekciója szerepel a `<sec:planned_changes>`-ban, a **konkrét új tartalommal** (nem „frissítjük a konvenciókat" jelleggel).
3. **Van rá task:** a `tasks.md`-ben külön task szerkeszti a `conventions.md`-t. A marker `[GREEN]` (repo-fájlt módosít), **nem** `[OPS]`.
4. **A kapu ugyanebben a ciklusban újra fut:** a 07 TELJES köre a frissített `conventions.md`-vel validál — így a változás bizonyítottan működik, nem a következő ciklusra hagyott adósság. Kivétel: ha a ciklus a `conventions.md`-ből csak a `## <sec:cv_support_code>` szakaszt, a kódból csak tesztelési segédkódot változtat, a 07 segédkód-köre validál (csak a gyors tesztek).

> **Mikor NEM a ciklus dolga:** ha a kérdés az, hogy a **projekt-konvenció maga** helyes-e (más teszt-eszköz, más merge-stratégia, más naming), az **emberi döntés**, és a `conventions.md`-hez a fázis nem nyúl — a felhasználónak ezt mondja: <!-- INCLUDE:lang/conventions-redirect.md#parancs --> (A `05-analyze` súlyos konvenció-ütközés ága ugyanígy a `00`-ra irányít.) A GC1 arról szól, amikor a döntés **már megvan**, és a ciklus végrehajtja: azt nem kell a `00`-ba visszatolni.

> **A `specs/test-conventions.md` NEM helyettesíti (TC1/c):** riport-artefaktum, útvonal-alap és riport-parancs → `conventions.md` (ezt olvassa a TR3 kapu); teszt-recept és koordináta → `test-conventions.md` (a 08-doc-sync tartja karban). Ha a ciklus a riport-struktúrát alakítja át, **a `test-conventions.md` frissítése önmagában nem elég.**
