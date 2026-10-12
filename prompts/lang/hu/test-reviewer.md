<!--
  Az `as-test-reviewer` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/test-reviewer.md#<horgony>`.
  A blokkok SZÓ SZERINT kerültek ide — ne fogalmazd át, ne egységesítsd.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:test-review-formatum -->
# A tesztek átnézése — cycle-NN-<cycle-name>, N. kör

**Review állapota:** folyamatban | befejezve
**Kör:** N — teljes kör
**Mit nézett:** a ciklus tesztjei (`<target>...HEAD`, a tesztfájlok) — a `test-conventions.md`, a `spec.md` és a `plan.md` szerint

## Összefoglaló

_Két-három mondat kódok nélkül: ellenőrzik-e a tesztek azt, amit a spec és a terv elvár, és ha nem, mi a legfontosabb hiány. Ha egy összevetés elmaradt (például nincs `test-conventions.md`), itt mondd ki._

## Lefedettség

| Mihez | Teszt | Ítélet |
|---|---|---|
| DoD-01 | `<fájl> > <teszt neve>` | ✓ a viselkedést ellenőrzi |
| TS-02 | — | ✗ nincs hozzá teszt — lásd TMF-01 |

## Must fix

- **TMF-01** — `<fájl>:<sor>` — <mi a baj, érthető mondatban, és miért nem ellenőrzi a teszt a viselkedést> — mérce: `TS-02`

## Suggested

- **TSG-01** — `<fájl>:<sor>` — <a javasolt javítás és az oka> — mérce: <`DoD-NN` / `TS-NN` / a `test-conventions.md` elvárása>

## Nice to have

- **TNH-01** — `<fájl>:<sor>` — <a finomítás>
