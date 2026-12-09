<!--
  Az `input-from-next` (visszaküldés) PROJEKT-NYELVI blokkjai.
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/input-from-next.md#<horgony>`.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók.
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:NX2-tetel-formatum -->
# Cycle NN: <cím> — visszaküldött tételek

- [ ] N01 — forrás: 03b (teszt-terv), ÉÉÉÉ-HH-NN · célfázis: 02
  - **Mi hiányzik:**
    - a `DoD-07`-hez nincs teszteset a spec-ben;
    - a `TS-12` elvárt eredménye nem eldönthető („sikeresen lefut”).
  - **Hivatkozások:** `DoD-07`, `TS-12`
  - **Mire vár a küldő:** a két teszteset a `spec.md` teszt-specifikációjában, konkrét elvárt értékkel.
  <!-- nx: 03b→02 batch=1 -->
- [x] N02 — forrás: 04 (feladatlista), ÉÉÉÉ-HH-NN · célfázis: 03a → beépítve: plan.md `[P-04]` (a migráció futtatási sorrendje)
  - **Mi hiányzik:**
    - a `[P-04]` nem mondja meg, a séma-migráció a szolgáltatás indítása előtt vagy után fut.
  - **Hivatkozások:** `[P-04]`
  - **Mire vár a küldő:** a sorrend a `[P-04]` bejegyzésben.
  <!-- nx: 04→03a batch=1 -->
<!-- ANCHOR:NX3-uzenet -->
**Visszaküldés** — egy korábbi fázis dokumentumában hiányt találtam, amelyet nem én pótolok:

- a fájl: [`<a célfájl>`](<a ciklus mappájához képest relatív út>), a tétel: `Nnn`;
- miért: <egy mondat — mi hiányzik, és miért a célfázis dolga>;
- a fázisom itt megáll; a félkész dokumentumom a munkafában marad — ne commitold és ne dobd el, a célfázis fázis-záró commitja viszi.

A célfázis újranyitja a dokumentumát, bedolgozza a tételt, lezárja, és visszaküld ide. A célfázis leírása: <doc-link:`/as-write-spec`|skills-and-agents#as-write-spec> · <doc-link:`/as-write-code-plan`|skills-and-agents#as-write-code-plan> · <doc-link:`/as-write-test-plan`|skills-and-agents#as-write-test-plan> — közülük a célfázisé. *Futtass egy `/clear` parancsot, majd a célfázis parancsát (egyet a háromból, a tétel `célfázis` mezője szerint):*

```
/as-write-spec cycle-NN-<cycle-name>
/as-write-code-plan input: @specs/cycle-NN-<cycle-name>
/as-write-test-plan input: @specs/cycle-NN-<cycle-name>
```
