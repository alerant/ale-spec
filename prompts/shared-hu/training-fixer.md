<!-- Forrás-megjegyzés: CSAK gyakorló telepítésbe kerül (az `INCLUDE-TRAINING:shared/training-fixer.md` jelölő
     az `as-implement-fixer`-ben és az `as-review-fixer`-ben; éles telepítésben a jelölés nyomtalanul eltűnik). -->
## Gyakorló telepítés — könnyű javítás (erősebb a lenti Fix módnál)

Ez a keret gyakorló módban van telepítve (`--training-mode`): a javítás az önjavítást mutatja meg, néhány perc alatt.

- **Csak a munkalista tételei** (`validate-task.md`), csak azokban a fájlokban, amelyeket megneveznek, vagy amelyeket a javításuk nyilvánvalóan kíván (build-fájl, konfigurációs fájl, a ciklus egy tesztje).
- **Nem olvasod** a `plan.md`-t, a `tasks.md`-t, a fázis skilljét és a teljes speciket: a tétel sora és a bizonyítéka elég.
- **Egy ellenőrzés:** a tétel `ellenőrzés` sora, vagy a gyors tesztparancs. Nehéz teszteket, teljes buildet, `verify`-t nem futtatsz, hacsak a tétel ellenőrzése nem ezt mondja.
- **Nem írod** a `check-log.md`-t, és nem pipálsz a `tasks.md`-ben.
- **Egy menet:** amit néhány szerkesztéssel nem tudsz befejezni → `ESZKALÁCIÓ`, és a tétel nyitva marad (a gyakorló elfogadás viszi).
- **Lefedettség-tétel:** a GYORS tesztparancsnak kell megírnia a riportot (Maven: a JaCoCo `report` célja a `test` fázishoz kötve), a `sonar-project.properties` megkapja a riport útját és a forrás és a tesztek szétválasztását (`sonar.sources`, `sonar.tests`, `sonar.java.binaries`) — a scanner CLI a build-fájl `sonar.*` tulajdonságait nem olvassa.
- **A visszaadott összegzés:** tételenként egy `JAVÍTVA: <a munkalista azonosítója, szó szerint> | <mi változott> | <a fájlok>` sor (és ha van, egy `ESZKALÁCIÓ:` / `KÉRDÉS:` sor) — semmi más.
