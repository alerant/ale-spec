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
*<Az interjú után, nyitott PR-nél:> „A kör kész: `<az eredményfájl>` — `## Kör <N>`, <k> megjegyzés, <t> tétel (<Rnn, …>), az állapot `<status:er_changes_requested>`; commit: `<sha>`, pusholva a review-ágra (`<a review-ág>`). A ciklus zárva marad. Következik a tételek bedolgozása a review-ágon — a tárgy fázisa: <doc-link:`/as-write-spec`|skills-and-agents#as-write-spec> (spec) · <doc-link:`/as-write-test-plan`|skills-and-agents#as-write-test-plan> (terv; a kód-tervet érintő tételhez: <doc-link:`/as-write-code-plan`|skills-and-agents#as-write-code-plan>). A javítást ugyanebbe a PR-be pusholja; utána a kolléga újranézi, és ha kommentelt vagy jóváhagyott, újra `/as-external-review-process pr: <N>`. Futtass egy `/clear`-t, majd:*

```
</as-write-spec cycle-NN-<név> | /as-write-test-plan input: @specs/cycle-NN-<név>>
```
*"*

*<A lezárás után:> a `phase-close.py` záró üzenete (a fázis lezárva, a következő parancs) — szó szerint, egy mondat után: „A PR #<N> beolvasztva (elfogadta: <ki>), az eredményfájl `<status:er_accepted>`, a review-ág törölve; a <spec | terv> `<status:ready_for_plan | ready_for_tasks>`.”*

*<Az elutasítás után:> „A PR #<N> beolvasztás nélkül lezárult: a review elutasítva. A ciklus ágán (`<a ciklus ága>`) állsz, a piszkozat és az eredményfájl ott commitolva (`<sha>`), a(z) `<spec.md | plan.md>` státusza `<status:draft>`, a review-ág törölve. Következik a tételek (<Rnn, …>) bedolgozása a ciklus ágán — utána a fázis szokásos záró kérdése jön (kész, vagy új külső review). Futtass egy `/clear`-t, majd:*

```
</as-write-spec cycle-NN-<név> | /as-write-test-plan input: @specs/cycle-NN-<név>>
```
*"*
