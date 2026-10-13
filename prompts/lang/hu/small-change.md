<!--
  A `small-change` PROJEKT-NYELVI blokkjai.
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/small-change.md#<horgony>`.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók.
  Minden horgony EGYETLEN bekezdés, hogy soron belül is beemelhető legyen.
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:figyelmeztetes -->
*„⚠ Ez a változás cikluson kívül megy: spec, terv és kódreview nélkül, csak gyors tesztekkel és statikus ellenőrzéssel. POC-hoz és gyors beavatkozáshoz való; éles kódhoz a `/as-quick-flow` vagy egy teljes ciklus (`/as-add-cycles`) ajánlott.”*
<!-- ANCHOR:no-vcs -->
*„Verziókezelés nélküli projektben az apró útnak nincs ága és commitja, ezért itt nem indul. Kis feladatra: `/as-quick-flow input: <a leírás>`.”*
<!-- ANCHOR:futo-ciklus -->
*„Egy ciklus ágán állsz (`<ág>`): a ciklusban a ciklus útja jár (a soron következő fázis, vagy egy hibánál a `/as-report-bug`). Az apró út a fő branch-ről, tiszta munkafával indul — válts át (`git switch <fő branch>`), és hívd újra.”*
<!-- ANCHOR:elutasitas -->
*„⚠ Ez nem apró, viselkedést nem érintő változás (<egy mondat: miért — viselkedést érint / új funkció / több komponens / tesztet kívánna>), ezért az apró út nem kezd bele. Kis, körülhatárolt feladatra: `/as-quick-flow input: <a leírás>`; nagyobbra, több lépésre: `/as-add-cycles`.”*
<!-- ANCHOR:megallas -->
*„STOP: <mi bukott: a gyors teszt / a statikus ellenőrzés — a kimenet lényege>. Nincs commit, a változás a munkafában maradt. A javasolt út: <a méret-őr szintje szerint: `/as-quick-flow input: <a leírás>` | `/as-add-cycles`>.”*
<!-- ANCHOR:jovahagyas-kerdes -->
*„⚠ Cikluson kívüli változás — POC-hoz és gyors beavatkozáshoz; éles kódhoz a `/as-quick-flow` vagy egy teljes ciklus való. **A változás:** <a diff összefoglalója: fájlok, a lényeges sorok>. **Miért nem érint viselkedést:** <egy mondat>. **Ellenőrzések:** gyors tesztek <zöld | nem futott: <ok>>, statikus ellenőrzés <zöld | nincs `implement` sor>. **Beolvasztás:** <PR nélkül: fast-forward a `<fő branch>`-re, push nélkül | PR-rel: a záró üzenet adja a push és a PR-nyitás parancsát>. **Verzió:** <nem léptet | PATCH, ahogy kérted>. Jóváhagyod így?”*
