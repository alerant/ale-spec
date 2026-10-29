<!-- Forrás-jegyzet: a kész dokumentum ÚJRANYITÁSA nyitott bemenet mellett — közös
     szabály a `02`, `03a`, `03b`, `04` és `06` fázisnak. A fázis belépő szakaszának
     végén emelik be. Erre épül a `bugfix-input.md` (a hibajegy mint bemenet): az
     azt mondja meg, MIT visz át a fázis a bemenetből, ez azt, MIKOR nyitja újra a már
     kész dokumentumát. A jóváhagyott spec és terv tartalmi változása nem újranyitás,
     hanem drift (RO5, `drift.md`). Bemenet nélkül a fázis mai megállási szabálya változatlan.
     Egy helyen szerkeszd. -->
### Ha a dokumentumod már kész: újranyitás nyitott bemenetnél (RO1–RO5)

Újrafuttatáskor a saját dokumentumod már lezárt státuszon állhat. Ilyenkor **nem állsz meg rögtön**: előbb nézd meg, vár-e a ciklusban nyitott bemenet. Ha igen, újranyitod a dokumentumodat, bedolgozod a bemenetet, és a szokásos módon lezárod. Ha nem, a fázis mai megállási szabálya érvényes (a dokumentum kész, jelezd a következő lépést).

| Fázis | A dokumentumod | Kész, ha a státusza | Újranyitáskor erre állítod |
|---|---|---|---|
| `02` | `spec.md` | `<status:ready_for_plan>` · `<status:done>` | `<status:draft>` |
| `03a` | `plan.md` (a kód-fele) | `<status:ready_for_test_plan>` · `<status:ready_for_tasks>` · `<status:done>` | `<status:draft>` |
| `03b` | `plan.md` (a teszt-fele) | `<status:ready_for_tasks>` · `<status:done>` | `<status:ready_for_test_plan>` — a kód-fél lezárva marad |
| `04` | `tasks.md` | `<status:ready_for_implement>` · `<status:ready_for_validate>` · `<status:done>` | `<status:draft>` |
| `06` | `tasks.md` (a megvalósítás) | `<status:ready_for_validate>` · `<status:done>` | `<status:ready_for_implement>` |

**RO1 — mi számít nyitott bemenetnek.** Négyféle, mind a ciklus mappájában:

- **Hibajegy:** `bugfix-*/bug-report.md` `<status:bugfix_recorded>` státusszal (az `as-report-bug` írta). Olvasója a `02` (viselkedés) és a `03a` (megvalósítás) — a részleteket a hibajegy-bemenet szabálya mondja meg.
- **Validálási hibaleírás (csak a `06`-nak):** `test-report/*/failed-validation-NN.md` `<status:fv_open>` státusszal, a `<field:f_fv_phase>` mezője `06` — a validálás a kódot három javítási kísérlettel sem tudta zöldre vinni, vagy a javításhoz döntés kellett. A hibaleírás a valódi megállást írja le, a tervezési fázisba nem küld vissza: a terv tartalmi hibája drift, nem újranyitás (RO5).
- **Újra lezárt előző dokumentum** (csak a `03a`-nál és a `04`-nél): az előtted álló fázis a te lezárásod **után** újranyitotta és újra lezárta a saját dokumentumát — a `02` a `spec.md`-t (a `03a`-nak), a `03b` a `plan.md` teszt-felét (a `04`-nek). Így halad végig az újranyitás a láncon. Gitből olvasod: a két fázis-záró commit közül melyik az újabb (az első sor):

  ```bash
  python3 <platform-scripts-mappa>/cycle_ids.py --commit specs/cycle-NN-<cycle-name> '(<előző fázis tagje>|<a te fázisod tagje>)$' --subject
  ```

  (A script a ciklus commitjait a mappája szerint keresi: egy átszámozott ciklus régi számú commitjait is.)

  Ha az első sor az előző fázisé (`02-spec`, illetve `03b-test-plan`), a dokumentumod régebbi alapon készült. No-VCS projektben kérdezd meg a felhasználót, változott-e az előző dokumentum a lezárásod óta.
- **Visszaküldött tétel** (csak a `02`-nél, a `03a`-nál és a `03b`-nél): nyitott `[ ]` tétel a fázisod `*-input-from-next.md`-jében — a `02`-nek a `spec-input-from-next.md`, a `03a`-nak és a `03b`-nek a `plan-input-from-next.md` azon tétele, amelynek `célfázis` mezője a te fázisod. Egy későbbi tervezési fázis írta, mert a dokumentumodban hiányt talált (a visszaküldés szabálya, NX1–NX5).

**RO2 — ha a bemenet egy korábbi fázisé, nem a tiéd.** Egy `<status:bugfix_recorded>` hibajegyet a `03b`, a `04` és a `06` nem dolgoz be, és a `03a` sem, ha a hibajegy viselkedést változtat, amit a spec még nem tartalmaz. Ilyenkor **ne nyisd újra a dokumentumodat**: STOP, nevezd meg a bemenetet és a fázist, ahol a lánc újraindul, és add meg annak a parancsát (`/as-write-spec`, illetve `/as-write-code-plan`, `input: @specs/<a ciklus mappája>`).

**RO3 — az újranyitás menete.**

1. Mondd ki egy mondatban, melyik bemenet miatt nyitod újra a dokumentumodat.
2. Írd át a dokumentumod státuszát a fenti tábla szerint. **Újranyitáskor a belépő kapud az előző dokumentum `<status:done>` státuszát is elfogadja** — a ciklus a validálás után is visszatérhet ide.
3. Dolgozd be a bemenetet a fázisod szabályai szerint: a hibajegyet a hibajegy-bemenet szabálya, a hibaleírást a saját részeként (mi a te fázisodra tartozó teendő), az újra lezárt előző dokumentum változását úgy, mint a normál menetben. A jóváhagyott tartalmat **kiegészíted**, nem írod újra; ami nem változik, az marad.
4. Zárd le a szokásos úton: minőségellenőrzés, a felhasználó kifejezett megerősítése, az írási határ ellenőrzése, státuszírás, fázis-záró commit. A bemenet státuszát **ugyanebben a commitban** írod át: hibajegynél `<status:bugfix_incorporated> (cycle-NN, <fázis>)`, hibaleírásnál `<status:fv_incorporated> (<fázis>)` — ha egy korábbi fázis már átírta, nem írod felül. Újra lezárt előző dokumentumnál nincs mit átírni. Visszaküldött tételnél a tételt **a zárókapud futtatása előtt** `[x]`-re zárod (`→ beépítve: <hova>`, vagy indokkal és a felhasználó jóváhagyásával `→ elvetve: <miért>`), és a záró üzeneted a küldő parancsát adja, a tétel `forrás` mezőjéből (NX5).

**RO4 — az újranyitás is a ciklus mappáján belül marad.** A tervezési fázis (`02`–`04`) újranyitáskor is csak a ciklus mappájában ír: a saját dokumentumába, a kérdés-fájljába, az átadó fájlokba és a bemenet státusz-mezőjébe. A hibajegy és a hibaleírás többi részéhez nem nyúlsz — azok bizonyítékok. A `<status:fv_closed>` státuszt nem te írod: a hibaleírást a következő zöld validálás zárja le.

**RO5 — a jóváhagyott dokumentum újrafuttatása az `05` lezárása után: drift, nem újraírás (a `02`, `03a`, `03b`).** Ha a felhasználó egy már jóváhagyott `spec.md`-re vagy `plan.md`-re indít újra, nézd meg, hol tart a ciklus: van-e `cycle-NN: 05-analyze` commit (`python3 <platform-scripts-mappa>/cycle_ids.py --commit specs/cycle-NN-<cycle-name> 05-analyze` egy hash-t ad), vagy futott-e már a `06` (van `cycle-NN: T…` vagy `cycle-NN: 06-implement` commit: `… --commit specs/cycle-NN-<cycle-name> '(T|06-implement)'`). Ha igen, a dokumentumot **nem írod át**: felajánlod, hogy a kért változásból drift legyen (a létrehozó ilyenkor a felhasználó kérése, a drift-szabályok szerint), és a jóváhagyás után a beépítést végigviszed. Ha a ciklus az `05` lezárása előtt tart, célzottan módosíthatsz — csak a kért változást, a dokumentumot nem írod újra elölről.
