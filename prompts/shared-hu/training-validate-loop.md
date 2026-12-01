## A gyakorló javító hurok — legfeljebb három kör, utána továbblépés

A gyakorló validálás **megmutat mindent**, ami az élesben is fut — a teszteket, a `validate_scan` pont pluginjait (például a Sonart), a kódreview-t, az önjavítást a két kapuval, az artefaktumokat és az `after_validate` pontot (például a Testmót) —, de **percek alatt** végez: legfeljebb **három kör** és **két javítás**, és a harmadik kör után a ciklus **akkor is továbbmegy**, ha maradt nyitott tétel (*gyakorló elfogadás*). A valódi minőséget ez nem garantálja — gyakorló módban nem is ez a cél.

### A körök

| Kör | Típusa | Mi fut |
|---|---|---|
| 1. | teljes (`round-log.py open --type teljes`) | a fenti lépések: gyors tesztek → a `validate_scan` pont + `as-reviewer` → nehéz tesztek → DoD-, tasks- és riport-kapu |
| 2. és 3. — csak egy javítás után | gyors (`--type gyors`) | a **teljes** gyors teszt-készlet; a bukott plugin-példány(ok) újra, **csak** azok (`plugin-run.py --point validate_scan --only <példány> --round-dir …`); ha review-tétel volt a javításban, az `as-reviewer` gyors körös futása (az előző kör nyitott tételei és a javítás diffje); a DoD-, tasks- és riport-kapu. **A nehéz tesztek nem futnak újra** — az eredményük az 1. körből marad |

Megerősítő teljes kör **nincs**: egy zöld gyors kör a validálás vége.

### A javítás egy kör bukása után (az 1. és a 2. kör után)

1. **A kör lezárása és a naplózás:** `round-log.py close … --result FAIL`, majd **egyetlen** `failure-counter.py … --result FAIL --max-fixes 2 --failed-item …` hívás. `exit 0` → jöhet a javítás; `exit 3` vagy `exit 4` → nincs több javítás: **gyakorló elfogadás** (lent).
2. **A munkalista** a bukott kör mappájában (`round-NN/validate-task.md`, a fájl-író eszközzel): **csak a `<status:must_fix>` tételek** — bukott teszt, plugin-tétel (`<példány>: <id>`), `DoD-NN`, `MF-NN`; tételenként a javító (`as-implement-fixer` vagy `as-review-fixer`), a bizonyíték helye és az ellenőrző parancs. `<status:suggested>` és `<status:nice_to_have>` tételt gyakorló módban nem javítunk. Üres lista (nincs kód-szintű tétel, például csak egy projekt-szintű küszöb) → nincs javítás: gyakorló elfogadás.
3. **Pillanatkép:** `write-scope-check.py specs/cycle-NN-<cycle-name> --snapshot <a kör mappája>/scope-before.json`.
4. **A javítók — egy-egy hívás:** ha van teszt-, DoD- vagy plugin-tétel, egyszer az `as-implement-fixer`; ha van review-tétel, utána egyszer az `as-review-fixer` — ugyanarra a munkalistára, a bukott kör mappájának útjával. Visszakérdezés, második próbálkozás ugyanarra a tételre, kézi javítás **nincs**. Egy eszkaláció („csak a teszt vagy a DoD módosításával lenne zöld”) vagy egy kérdés → a tétel nyitva marad (a következő kör vagy a gyakorló elfogadás viszi).
5. **A két kapu — ez az önjavítás bizonyítéka, nem marad ki:** `write-scope-check.py … --compare <a kör mappája>/scope-before.json --round-dir <a kör mappája> --json <a kör mappája>/scope-after.json`, utána `contract-guard.py specs/cycle-NN-<cycle-name> --round-base <val-mappa>`. `OUTSIDE` vagy `SUSPECT` → a felsorolt fájlok visszaállnak (`git checkout -- <fájl>`, az új fájl törlődik), és a tétel nyitva marad. `REVIEW` → csak az érintett fájlok diffjét olvasod; teszt-gyengítés → visszaállítás, egyébként rendben.
6. **A javítás rögzítése:** a `round-NN/fix-items.json` (a javítók `JAVÍTVA:` sorai szó szerint, tételenként egy objektum), majd `round-log.py fix … --items-file … --fixer <a futott javítók> --scope-json … --verdict "write-scope=<…>;contract=<…>"`.
7. **Új kör — gyors**, a fenti tábla szerint, a következő `round-NN` mappába.

### A validálás vége

- **Zöld kör** (bármelyik) → a lenti „PASS” teendői. Ha a zöld kör gyors kör volt, a PASS előtt egy gyakorló elfogadás tételek nélkül: `training-accept.py specs/cycle-NN-<cycle-name> --folder <val-mappa> --reason "zöld gyors kör, megerősítő kör nélkül (gyakorló mód)" --timestamp "<YYYY-MM-DD HH:MM>"`.
- **A 3. kör is bukott, vagy a `failure-counter.py` `exit 3` / `exit 4`, vagy nincs javítható tétel** → **gyakorló elfogadás**, és utána a „PASS” teendői:
  1. a kör lezárása a nyitott tételekkel: a `close.json` megállapításaiban a nyitva maradt `<status:must_fix>` tételek állapota `<status:finding_wontfix> — gyakorló mód, a körkorlát elérve`; `round-log.py close … --result PASS --note "Gyakorló elfogadás: <N> nyitott tétel — <azonosítók>"`;
  2. `failure-counter.py … --result PASS --round-type <a kör típusa>`;
  3. `training-accept.py specs/cycle-NN-<cycle-name> --folder <val-mappa> --item <azonosító> [--item …] --reason "a körkorlát után a nyitott tételekkel tovább (gyakorló mód)" --timestamp "<YYYY-MM-DD HH:MM>"` — a záró kapu (`validate-gate-check.py`, a `phase-commit.py` is ezt hívja) ebből tudja, hogy a maradék ✗ sorai figyelmeztetések;
  4. a záró üzenet első sora: `⚠ Gyakorló elfogadás: <N> tétel nyitva maradt (<azonosítók>) — éles telepítésben a validálás itt megállna.`
- **Megállás csak nem javítható esetben** — környezeti hiba (`run-tests.py` `exit 4`, egy elérhetetlen szerver), hiányzó konfiguráció (a `conventions.md` vagy a `test-reporting` szakasz), egy `${…}` változó hiánya: ezek nem kód-tételek, a gyakorló elfogadás sem lép át rajtuk; a lenti „Megállás” ága jön, hibaleírással.

### A sebesség szabályai

- A riportokat, a nyers teszt-logot és a diffet **nem olvasod** — a scriptek kimenetének összegzése elég; diffet csak a `contract-guard.py` `REVIEW` ítéleténél.
- Egy kör = egy `round-log.py open` és egy `close`; egy javítás = legfeljebb két javító-hívás.
- A Sonar és a többi `validate_scan` példány gyors körben csak a bukott példány (`--only`); a review gyors körben csak akkor fut, ha review-tétel volt a javításban.
- Az `after_validate` pont (például a Testmo) a validálás végén **egyszer** fut.
