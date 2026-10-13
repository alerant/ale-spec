<!--
  A `06-implement` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/06-implement.md#<horgony>`.
  A blokkok SZÓ SZERINT kerültek ide — ne fogalmazd át, ne egységesítsd.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:check-log-sablon -->
# `[CHECK]` futásnapló — cycle-NN-<cycle-name>

_(Append-only. A 06-implement írja, taskonként. A 07/09 nem ír bele.)_

| Idő | Task | Próba | Mód | Parancs | Eredmény |
|---|---|---|---|---|---|
| 2026-08-07 09:58 | T003 | 1/3 | normál | `npx tsx --test test/unit/token-store.test.ts` | ✗ 0 passed / 1 failed — `refreshes once for 5 parallel readers` (RED1: a teszt megvan, az implementáció még nincs) |
| 2026-08-07 10:12 | T004 | 1/3 | normál | `npm test -- token-store` | ✗ 12 passed / 1 failed — `initHash returns stable hash` |
| 2026-08-07 10:19 | T004 | 2/3 | normál | `npm test -- token-store` | ✓ 13 passed / 0 failed / 0 skipped |
| 2026-08-07 11:40 | T041 | 1/3 | validate-loop | `npm test -- auth` | ✓ 27 passed / 0 failed / 0 skipped |

## Megjegyzések
- **T004** — átmeneti port-csere a `[CHECK]` futtatásához: 5432 → 5433 (`docker-compose.yml`); a commit előtt visszaállítva.
- **RED-EXEMPT: TREG1** — a `test/e2e/auth-login.spec.ts` meglévő tesztje a middleware-változás után is joggal zöld; a task csak a szelektort frissíti.

<!-- ANCHOR:check-log-pelda-sor -->
## <Task azonosító> — <rövid cím>

**Mi volt a gond:** <a hiba tömör leírása>
**Mit próbáltunk:** <sikertelen kísérletek röviden>
**Mi lett a megoldás:** <a végül működő megközelítés>

<!-- ANCHOR:zaro-uzenet -->
**A záró üzenet:** a fázis saját mondata, utána a `phase-commit.py` kimenete — ez a hívás **commitol is** (a *Fázis-záró commit* szabályai szerint: írási határ, titok-védelem, `cycle-status.md`, a commit a pontos üzenettel, önellenőrzés), és a kimenete végén a záró farok áll: futtasd, és **szó szerint** add tovább; utána semmi. A farok a commit sorát, a következő lépés leírásának linkjét, a `/clear` felszólítást és a parancsot adja, ebben a sorrendben:

> *"Az implementáció kész. Folytathatjuk a 7. lépéssel (validate)."*

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase 06 --cycle specs/cycle-NN-<cycle-name> --message "cycle-NN: 06-implement - kész, validálásra kész"
```

_Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben:_
> `Commit: <azonosító> — <üzenet>`
> <doc-link:`/as-validate`|skills-and-agents#as-validate>
> *Az új fázis megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:*
> ```
> /as-validate input: @specs/cycle-NN-<cycle-name>
> # ha a 06 egy hibaleírást dolgozott be (Bedolgozva): /as-validate input: @specs/cycle-NN-<cycle-name>/test-report/<dev-test|validate>/failed-validation-NN.md
> ```
*Ha a parancs egy hibaleírásra mutat, alatta a script zárójeles mondata áll: a validálás a parancsból tudja, hogy a hibaleírás bedolgozása után fut, és a kézi indítás oka a `/clear`.*
