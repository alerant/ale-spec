<!--
  Az `external-review-process` PROJEKT-NYELVI blokkjai.
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/external-review-process.md#<horgony>`.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók.
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:dontes-kerdes -->
*„<ki> a(z) <`fájl:sor` | PR egészére> ezt írta: <egy mondatos kivonat>. Miért számít: <egy mondat — mit érint a piszkozatban>. Lehetőségek: (a) módosítunk — <hogyan, egy mondatban>; (b) nem módosítunk — <miért lehet ez is helyes>. A javaslatom: <a | b>, mert <egy mondat>. Melyik?"*
<!-- ANCHOR:zaro-uzenet -->
*„A review kivonata kész: `<a kivonat-fájl>` — `## Kör <N>`, <k> visszajelzés, <t> tétel (<Rnn, …>), az állapot `<Változtatást kér | Elutasítva | változatlan>`; commit: `<sha>`, push a review-ágra (`<a review-ág>`).*

*<Ha maradt nyitott tétel:> A tételeket a fázis dolgozza be a review-ágon, majd a javítást ugyanerre a PR-re pusholja — <doc-link:`/as-write-spec`|skills-and-agents#as-write-spec> · <doc-link:`/as-write-code-plan`|skills-and-agents#as-write-code-plan> · <doc-link:`/as-write-test-plan`|skills-and-agents#as-write-test-plan> közül a fázisé. Futtass egy `/clear` parancsot, majd:*

```
</as-write-spec cycle-NN-<név> | /as-write-code-plan input: @specs/cycle-NN-<név> | /as-write-test-plan input: @specs/cycle-NN-<név>>
```

*<Ha nincs tétel, és a PR nyitott:> Nincs mit módosítani: a PR (<URL>) a reviewerre vár; új visszajelzés után újra `/as-external-review-process pr: <N>`, elfogadás után a fázis parancsa (fent).*

*<Beolvasztott PR-nél:> A PR beolvasztva — a kivonathoz nem nyúltam: az elfogadást a fázis rögzíti a ciklus ágán, és ott zár. `/clear`, majd a fázis parancsa (fent).*

*<Elutasított review-nál, tétel nélkül:> A review elutasítva. Új PR ugyanarról a review-ágról: <doc-link:`/as-external-review-create`|skills-and-agents#as-external-review-create> → `/as-external-review-create`; vagy a ciklus elvetése: `/as-add-cycles elvetés: NN`."*
