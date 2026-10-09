<!-- Forrás-jegyzet: a jóváhagyott spec és terv változásának szabálya — a mechanikus
     javítás és a tartalmi változás (drift) határa, a drift-fájlok, a sorszám, az
     életciklus, a beépítés és a `Módosítások` napló, és az indulási kapu. Horgonyonként
     emelik be: a `06` és a `07` mindkét horgonyt (ők hoznak létre driftet), a `02`,
     `03a`, `03b` a `#drift-rules` horgonyt (a jóváhagyott dokumentum újrafuttatása
     driftre irányít), a `08` és a ciklusvég a `#drift-gate` horgonyt. A PR körében
     (`09a`) csak drift-javaslat készül, emberi döntésre. A quick-flow nem emeli be:
     ott nincs drift. A gép oldalán a `drift-check.py`, a `contract-guard.py` és a
     `failure-counter.py` olvassa ugyanezt a formátumot. Egy helyen szerkeszd. -->
<!-- ANCHOR:drift-rules -->
### A jóváhagyott spec és terv változása: mechanikus javítás vagy drift (DR1–DR6)

A spec és a terv komoly jóváhagyáson ment át. A jóváhagyás után **egyetlen fázis sem küldi vissza a felhasználót** a spec- vagy a tervezési fázisba — az a ciklus elölről kezdését jelentené egy változás miatt. Helyette: **a mechanikus hiba helyben javul, a tartalmi változás jóváhagyott, sorszámozott drift**, és a fázis, amelyik felfedezte, végigviszi.

- **DR1 — a határ.** **Mechanikus** az a változás, amely nem módosítja, hogy mit kell a ciklusnak teljesítenie, mit tesztelünk, és mi az elvárt eredmény: hiányzó `DoD-NN` azonosító, rossz kereszthivatkozás, elírás, a gépi futtatási tábla egy parancs-cellája (az `Előfeltétel`, a `Parancs` és a `Takarítás` futtatási szövege), két dokumentum eltérésének feloldása a már jóváhagyott érték javára, és egy **futás közben igazolt futtatási előfeltétel** (környezeti változó, indító flag, port) pótlása a terv `<sec:e2e_infrastructure>` / `<sec:environment_coords>` szakaszában, ha a viselkedést nem változtatja. Ez **kérdés nélkül, helyben javítható** — a `tasks.md` pedig bármikor, drift nélkül. **Tartalmi** minden, ami egy `DoD` értelmét, egy forgatókönyv elvárt eredményét, a hatókört vagy a megfigyelhető viselkedést változtatja: valami nem valósítható meg úgy, ahogy kitaláltuk; valami kimaradt; új igény jött. Ez **drift**.
- **DR2 — a határt gép őrzi.** A javítás után a `contract-guard.py` a régi és az új `spec.md`/`plan.md` szerkezetét veti össze: a `DoD`-sorok szövege, a `TS-NN` blokkok elvárt eredménye, a futtatási tábla tartalmi oszlopai (`Kategória`, `Típus`, `<field:f_environment>`, `<field:f_phase>`, `Eredményfájl`, `Formátum`) és a parancs szelektor-tokenjei (`-k`, `--tests`, `--grep`, a tesztfájl útvonala). Ha ezek közül valami változott, és nem egy jóváhagyott drift nevezi meg, `VERDICT: SUSPECT` — a javítás **nem mechanikus**: a tartalmi részt visszaállítod (`git checkout -- <fájl>`, a mechanikus részt újra elvégzed), és a drift útja jön. Az ágens ítélete itt nem elég.
- **DR3 — a fájlok és a sorszám.** A sorszám **ciklusszintű, és egy változást azonosít**, nem egy fájlt: `drift-01` … `drift-99`, a következő szabad számot a `drift-check.py <ciklus-mappa> --next` adja (az `<status:drift_rejected>` sorszám is foglalt). Fájlok a ciklus mappájában: `spec-drift-NN.md`, `plan-drift-NN.md`, és a `tasks.md` végén a `## drift-NN` szekció. Egy drift nem kell, hogy mindhármat érintse; a sorszám akkor is közös. A **láncot nyitó fájl** (a spec-drift, vagy ha a spec nem érintett, a plan-drift) fejlécében kötelező az `**<field:f_drift_affected>:**` sor: `spec · plan: <status:drift_not_affected> — <miért> · tasks`. **Ha a drift új teszt-forgatókönyvet vagy tesztesetet vesz fel**, az azonosítója se a spec, se a terv meglévő számával ne ütközzön (a kettő külön számoz): a következő szabadot a `drift-check.py <ciklus-mappa> --next-ids` adja (`TS: TS-NN`, `TC: TC-NN`, a spec, a terv és a drift-fájlok közös legnagyobbja + 1).
- **DR4 — a tartalom és a jóváhagyás.** Kötelező ok-kategória: `<status:drift_reason_infeasible>` · `<status:drift_reason_missed>` · `<status:drift_reason_new>`. Az `<status:drift_reason_new>`-hez indoklás kell, miért nem várhat a következő ciklusig — **az alapajánlásod a következő ciklus** (a roadmap célciklusának `Input from prev cycle` alszakasza). A **`DoD`-gyengítést** (elhagyás, lazítás) a fájl külön, kiemelt sorban mondja ki (`**<field:f_drift_dod_weakening>:** VAN — DoD-NN: …`): a jóváhagyás itt a teszt-csalás elleni védelem, ezért látszania kell. Az életciklus: `<status:drift_pending>` → `<status:drift_approved>` → `<status:drift_applied>`, vagy `<status:drift_rejected>` (a fájl és a sorszám ekkor is megmarad). A `<status:drift_approved>` köztes állapot a megszakadás miatt kell: a döntés megvan, a beépítés maradt el — a következő indulás nem kérdez újra, befejezi. **Sorrend:** spec → plan → tasks; a plan-drift a spec-drift beépítése után készül (a terv a módosított spec-ből indul), a task-szekció a plan-drift után, és a felhasználó minden részt **sorban** hagy jóvá. A drift-fájl mintája:

```md
<!-- INCLUDE:lang/drift.md#drift-sablon -->
```

- **DR5 — a beépítés a helyére.** Jóváhagyás után a változás az eredeti szakaszba kerül, és a dokumentum marad az igazságforrás: szövegnél, címsornál, felsorolásnál és `DoD`-sornál a módosított mondat végére `(drift-NN)` jelölés kerül; **táblasorba nem kerül jelölés** (egy parancs-cellába írt jelölés a cella-ellenőrzést bukná, és a futtatást is elrontaná) — a táblasort a napló és a drift-fájl `<field:f_drift_ids>` oszlopa (`run-table: <Kategória>/<Fázis>`) köti a drifthez. A dokumentum **végén** a `## <sec:changes_log>` napló kap sort (ha még nincs, a beépítés hozza létre); a dokumentum státusza marad, ami volt. A `tasks.md` `## drift-NN` szekciója a `04` task-formátumát követi, a task-azonosítók a meglévő számozást folytatják. Minden beépítés után: `drift-check.py <ciklus-mappa> --stage after-apply` — `exit 1` → a lánc következő része jön; `exit 3` → a felsorolt tétel jelölése vagy napló-sora hiányzik, pótold; `exit 0` → a drift kész.

```md
<!-- INCLUDE:lang/drift.md#modositasok-sablon -->
```

- **DR6 — ki hoz létre driftet.** A `06` (a terv a valóság miatt nem valósítható meg úgy, ahogy áll, vagy valami kimaradt), a `07` (a validálás tartalmi hiányt talál) és a felhasználó kérése a `02`/`03a`/`03b` újrafuttatásakor egy már jóváhagyott dokumentumon. Az `05` nem (a tervezés része: a dokumentumot közvetlenül javítja, a tartalmi kérdést a felhasználó elé teszi), a segédparancsok sem. **A PR körében** nincs, aki jóváhagyjon: ott a validálás megírja a drift-javaslatot (`<status:drift_pending>`), és emberi döntésre megáll. Egy ciklusban a validálásban legfeljebb **három** drift születhet: a negyediknél (`failure-counter.py <ciklus-mappa> --can-open-drift` → `exit 3`) a ciklus nem konvergál — megállás, a felhasználó dönt.

<!-- ANCHOR:drift-gate -->
### Függő drift mellett nincs futás (DR7)

Indulás előtt — a kontextus-ellenőrzés után, a fázis első lépése előtt:

```bash
python3 <platform-scripts-mappa>/drift-check.py specs/cycle-NN-<cycle-name> --stage start
```

- **`exit 0`** → nincs függő drift, mehet a fázis.
- **`exit 1`** → van `<status:drift_pending>` vagy `<status:drift_approved>` drift, vagy a lánc egy érintett része még hiányzik: **a fázis nem indul.** Nevezd meg a felhasználónak a kiírt driftet, és azt, hogy a driftet nyitó fázis viszi végig (a `<field:f_drift_created_by>` mezője mondja meg, melyik) — az a fázis újraindulva, kérdés nélkül folytatja a beépítést. **Ha a driftet te nyitottad** (a `<field:f_drift_created_by>` mezője a te fázisod), az `exit 1` nem megállás: folytasd ott, ahol abbamaradt — `<status:drift_pending>` állapotban a jóváhagyásra kérdezel rá, `<status:drift_approved>` állapotban kérdés nélkül befejezed a beépítést.
- **`exit 3`** → egy `<status:drift_applied>` drift beépítése hiányos (jelölés vagy napló-sor nélküli tétel): a kimenet tételesen megnevezi — pótold a dokumentumban (mechanikus javítás), és futtasd újra.
- **`exit 2`** → egy drift-fájl fejléce olvashatatlan: jelezd, ne találgass.
