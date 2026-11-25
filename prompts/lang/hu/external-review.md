<!--
  A külső review (PR / MR) kivonat-fájljának PROJEKT-NYELVI blokkjai.
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/external-review.md#<horgony>`.
  A fejléc mezőit és a tételeket az `external-review-check.py` olvassa: a mezőnevek, az
  állapot-értékek és a `## Kör N` címsor a `status-keys.json`-ból jönnek — ne írd át őket
  szabad szövegre.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók.
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:felulbiralas-kerdes -->
*„A PR-t (#<N>) a szerzője (<ki>) maga olvasztotta be, és más nem hagyta jóvá — a review így nincs elfogadva, a fázis nem zárhat. Felülbírálod? Ha igen: ki dönt így, és miért (a te szavaiddal kerül a kivonatba és a fázis-záró commitba). Ha nem: a kiút egy új review-kör (`/as-external-review-create`)."*
