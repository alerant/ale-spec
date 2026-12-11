<!--
  Az `external-review-create` PROJEKT-NYELVI blokkjai.
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/external-review-create.md#<horgony>`.
  A PR leírása a reviewernek szól (a projekt nyelvén); a „hagyd jóvá, ne olvaszd be” mondata
  kötelező — a szerző `/as-external-review-process`-e olvaszt be, a review-ág utolsó commitja
  utáni jóváhagyással.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók.
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:pr-cim -->
A PR címe: `cycle-NN: <spec | terv> review (<02 | 03b>)`.
<!-- ANCHOR:pr-leiras -->
## Külső review — <spec | a teljes terv (kód-terv + teszt-terv)>, cycle-NN

Ez a PR a(z) `<spec.md | plan.md>` **piszkozatát** küldi átnézésre, mielőtt a fázis lezárul. A PR célja a ciklus ága (`<a ciklus ága>`), a review-ág (`<a review-ág>`) a piszkozatot hordozza. A dokumentum **új fájlként, egészben** látszik: a review idejére lekerült a ciklus ágáról, így az egészet nézed át, nem csak a legutóbbi változást.

**Mit nézz:** <spec: az üzleti viselkedés, az elfogadási feltételek (`DoD-NN`) és a teszt-specifikáció | terv: a tervezett módosítások, az érintett komponensek, a kockázatok és a döntések; a teszt-forgatókönyvek, a teszt-adatlapok és a gépi futtatási tábla>.

**Hogyan jelezz:** bármilyen formában, amit a szolgáltató megenged — komment, kérdés, review, sor szintű megjegyzés. A szerző végigmegy a megjegyzéseken, mindegyikről dönt, és a javítást erre az ágra pusholja — utána újranézed.

**Hogyan fogadd el:** **hagyd jóvá** a PR-t az utolsó commitja után — ne olvaszd be: a szerző olvasztja be, amikor minden megjegyzés be van dolgozva. A jóváhagyásod utáni új commit (egy bedolgozott javítás) újra kéri a jóváhagyásodat.

Ha a piszkozat így nem fogadható el, zárd le a PR-t beolvasztás nélkül, és írd meg az okát egy kommentben.
<!-- ANCHOR:zaro-uzenet -->
*„A külső review megnyílt: <a PR / MR URL-je> (#<N>), a review-ág `<a review-ág>` → a ciklus ága `<a ciklus ága>`. Az eredményfájl: `specs/<a ciklus mappája>/<spec | plan>-pr-result-<N>.md` (Várakozik), a(z) `<spec.md | plan.md>` státusza: `<status:under_review>`; commit: `<sha>`.*

*A review idejére a ciklus ágán nincs `<spec.md | plan.md>`: a review-ágon él (ezért mutatja a PR egészben), és a beolvasztás hozza vissza.*

*Mostantól a ciklus zárva: amíg a kör nem zárul, más parancs nem fut benne — csak a review feldolgozása viszi tovább (vagy a ciklus elvetése).*

*Mi jön:*
- *a kollégának: a fenti PR linkje — a leírása megmondja, mit nézzen, és hogy jóváhagyjon, ne beolvasszon;*
- *ha kommentelt, kérdezett vagy jóváhagyott — <doc-link:`/as-external-review-process`|skills-and-agents#as-external-review-process> —, futtass egy `/clear`-t, majd:*

  ```
  /as-external-review-process pr: <N>
  ```

  *Ez végigkérdez a megjegyzésekről, és megmondja, mi jön (bedolgozás a review-ágon, vagy — a jóváhagyás után — a beolvasztás és a fázis lezárása).*
*"*
