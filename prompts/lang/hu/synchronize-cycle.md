<!--
  A `synchronize-cycle` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/synchronize-cycle.md#<horgony>`.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:zaro-uzenet-a -->
*„A friss fő branch be van hozva a ciklus ágába (<rebase | merge>), a felfüggesztés jelölője törölve (`<commit>`). Az elágazás óta a fő branch-en változott: <a fájlok rövid összegzése>. <túl az elemzésen: A terv a régi alapon ment át, ezért a következő lépés az újraelemzés; `PASS` esetén a ciklus ott folytatódik, ahol állt (`<fázis>`), `FAIL` esetén az `05` megmondja, melyik fázis javít. | tervezés közben: A tervezés a soron következő fázissal folytatódik; az elemzés már a friss alapon fut. | quick-flow ciklusban: A quick-flow ott folytatódik, ahol állt (`<fázis>`); a záró ellenőrzései már a friss alapon futnak.> Előtte futtass egy `/clear` parancsot:*

Utána a `phase-close.py` kimenete, **szó szerint** (a parancsot a script a ciklus fázis-státuszaiból választja); utána semmi:

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase synchronize-cycle --result pass --cycle specs/<cycle-NN-név>
```

_Ha a script nem futtatható, a link a parancs előtt:_
*<doc-link:fő-branch szinkron|full-flow#main-ahead>*
```
</as-analyze input: @specs/<cycle-NN-név> | a soron következő fázis parancsa | /as-quick-flow input: @specs/<cycle-NN_quick-flow_név>>
```
*"*
<!-- ANCHOR:zaro-uzenet-c -->
*„A fő branch előrébb járt: a friss fő branch be van hozva a ciklus ágába (<rebase | merge>). Az elágazás óta a fő branch-en változott: <a fájlok rövid összegzése>. <túl az elemzésen: A terv a régi alapon ment át, ezért a következő lépés az újraelemzés; `PASS` esetén a ciklus ott folytatódik, ahol állt (`<fázis>`), `FAIL` esetén az `05` megmondja, melyik fázis javít. | tervezés közben: A tervezés a soron következő fázissal folytatódik; az elemzés már a friss alapon fut. | quick-flow ciklusban: A quick-flow ott folytatódik, ahol állt (`<fázis>`); a záró ellenőrzései már a friss alapon futnak.> Előtte futtass egy `/clear` parancsot:*

Utána a `phase-close.py` kimenete, **szó szerint** (a parancsot a script a ciklus fázis-státuszaiból választja); utána semmi:

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase synchronize-cycle --result pass --cycle specs/<cycle-NN-név>
```

_Ha a script nem futtatható, a link a parancs előtt:_
*<doc-link:fő-branch szinkron|full-flow#main-ahead>*
```
</as-analyze input: @specs/<cycle-NN-név> | a soron következő fázis parancsa | /as-quick-flow input: @specs/<cycle-NN_quick-flow_név>>
```
*"*
<!-- ANCHOR:zaro-uzenet-b -->
*„Be nem dolgozott hibajegy: <`bugfix-XX` — cím>. A ciklus a `<fázis>` fázisban áll, a hibajegyet a `<02 | 03a>` olvassa, ezért onnan kell újrajárni: <a fázisok sorrendben>. A fázisokat a szokásos skillekkel futtasd: a kész dokumentumú fázis a hibajegy miatt újranyitja a sajátját, és a szokásos jóváhagyással zárja le; a bedolgozó fázis a hibajegy státuszát `Bedolgozva`-ra írja. Az első — előtte `/clear`:*

Utána a `phase-close.py` kimenete, **szó szerint** (a parancsot a script a ciklus fázis-státuszaiból választja); utána semmi:

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase synchronize-cycle --result pass --cycle specs/<cycle-NN-név>
```

_Ha a script nem futtatható, a link a parancs előtt:_
*<doc-link:hibajavító út|full-flow#bugfix-route>*
```
<az első újrajárandó fázis parancsa, pl. /as-write-spec input: @specs/<cycle-NN-név>>
```
*"*
<!-- ANCHOR:nincs-teendo -->
*„Nincs mit szinkronizálni: a ciklus nincs felfüggesztve, a fő branch nem jár előrébb, és minden hibajegye be van dolgozva. Folytasd a ciklust a `<következő fázis>` fázissal."*
