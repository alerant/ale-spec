<!-- Forrás-megjegyzés: a gyakorló `07-validate` és `validate-quick-flow` megállás-ágába `INCLUDE`-dal, a `09` és a `09b`
     megállás-ágába `INCLUDE-TRAINING`-gel kerül (rendes telepítésben ott a jelölő nyomtalanul eltűnik). -->
**Gyakorló telepítés — a megállt validálás lezárható.** A megállás ebben a telepítésben nem végállomás. Ha a hibaleírás megvan (a `failed-validation.py check` zöld), és nem a CI-ben futsz (`AS_CI_RUN` nincs beállítva — a CI-ben nincs kérdés és nincs elfogadás), tedd fel ezt a kérdést, ajánlással:

> *„Gyakorló módban a ciklus ennek ellenére lezárható: a hibaleírás megmarad, a riport `FAIL (megállt)` marad, a ciklus gyakorló elfogadással továbbmegy. Lezárjam? Ajánlott: igen.”*

- **Igen** → a rekord (a kör-mappa gyökerében, `training-accept.json`, `stopped: true`):
  ```bash
  python3 <platform-scripts-mappa>/training-accept.py specs/cycle-NN-<cycle-name> --folder <val-mappa> \
    --stopped --failure specs/cycle-NN-<cycle-name>/test-report/<val-mappa>/failed-validation-NN.md \
    --reason "<a megállás oka, egy mondat>" --timestamp "<ÉÉÉÉ-HH-NN ÓÓ:PP>"
  ```
  A hibaleírást **nem** zárod le. A záró kapu, a fázis-zárás, a PR-kör scriptje és az `/as-cycle-status` a rekordot a közös olvasón át látja: a ✗ sorok ⚠ figyelmeztetések, az állapotsor: „lezárva gyakorló elfogadással (a validálás megállt)”. A `<val-mappa>` a kör mappája: a validáló skillben a hívótól kapott, a `09`-ben `dev-test`, a `09b`-ben `pr-validate`. A folytatást a hívó skill alább adja meg.
- **Nem** → a megállás a lenti lépések szerint, változatlanul.

Ha a rekord már áll (a validáló skill a kérdést feltette, és igen volt a válasz — `training-accept.py … --folder <val-mappa> --show`), nem kérdezel újra: a folytatás az igen ágé.
