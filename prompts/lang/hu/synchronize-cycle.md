<!--
  A `synchronize-cycle` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/synchronize-cycle.md#<horgony>`.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:zaro-uzenet-a -->
*„A friss fő branch be van hozva a ciklus ágába (<rebase | merge>), a felfüggesztés jelölője törölve (`<commit>`). Az elágazás óta a fő branch-en változott: <a fájlok rövid összegzése>. A terv a régi alapon készült, ezért a következő lépés az újravalidálás — előtte futtass egy `/clear` parancsot:*
```
/as-analyze input: @specs/<cycle-NN-név>
```
*`PASS` esetén a ciklus ott folytatódik, ahol állt (`<fázis>`); `FAIL` esetén az `05` megmondja, melyik fázis (`03`/`04`, szükség esetén `02`) javít."*
<!-- ANCHOR:zaro-uzenet-b -->
*„Be nem dolgozott hibajegy: <`bugfix-XX` — cím>. A ciklus a `<fázis>` fázisban áll, a hibajegyet a `<02 | 03a>` olvassa, ezért onnan kell újrajárni: <a fázisok sorrendben>. A fázisokat a szokásos skillekkel futtasd, a szokásos jóváhagyásokkal; a bedolgozó fázis a hibajegy státuszát `Bedolgozva`-ra írja. Az első — előtte `/clear`:*
```
<az első újrajárandó fázis parancsa, pl. /as-write-spec input: @specs/<cycle-NN-név>>
```
*"*
<!-- ANCHOR:nincs-teendo -->
*„Nincs mit szinkronizálni: a ciklus nincs felfüggesztve, és minden hibajegye be van dolgozva. Folytasd a ciklust a `<következő fázis>` fázissal."*
