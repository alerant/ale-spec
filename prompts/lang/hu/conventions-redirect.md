<!--
  A KONVENCIÓ-KÉRÉS közös, projekt-nyelvi szövege: mit mond egy fázis, amikor a
  `conventions.md` változása merül fel, de a fázis a fájlt nem írhatja. Mindkét horgony
  EGYETLEN bekezdés, hogy soron belül (listaelemben, táblacellában) is beemelhető legyen.
  `#ket-ut-kerdes`: a tervezési fázis kérdése (a ciklus része, vagy projekt-konvenció);
  `#parancs`: a kimásolható `/as-project-setup` parancs a szakasz-szavakkal és a kérés-fájllal.
  Beemeli: a `write-boundary` (WB2), a `05`, `06`, `07`, `08`, `small-change`, `brainstorm`,
  `report-alespec-issue`; a quick-flow a méretkorlátja miatt egy mondatban, blokk nélkül.
  Egy helyen szerkeszd. FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->
<!-- ANCHOR:ket-ut-kerdes -->
*„Ez a `conventions.md`-változás a ciklus része legyen (a ciklus kódjával együtt mozog — a terv rögzíti, az implementálás hajtja végre), vagy projekt-konvenció (a `/as-project-setup` módosítja, a ciklustól függetlenül)? Javaslat: <a ciklus része, ha a ciklus kódja hozza magával — új riport-sor, új teszt-kategória —; különben projekt-konvenció> — mert <egy mondat>."*
<!-- ANCHOR:parancs -->
*„A `conventions.md`-hez itt nem nyúlok — a projekt-konvenciót a `/as-project-setup` módosítja. Add ki (a fázis lezárása után, `/clear`-rel vagy egy új munkamenetben): `/as-project-setup <szakasz> <a kérés egy mondatban>`, ahol a `<szakasz>` az érintett szakasz szava: `architecture` · `test-report` · `review-and-merge` · `deploy` · `notification` · `https` · `issue-report` · `versioning` · `references` · `support-code` · `code-analysis` · `sonar` · `static-checks`. Hosszabb, több szakaszt érintő kérésnél a kérést a `.alespec-requests/conventions-NN.md` fájlba írtam, és a parancs: `/as-project-setup kérés: .alespec-requests/conventions-NN.md`."*
