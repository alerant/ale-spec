<!--
  A `validate-quick-flow` PROJEKT-NYELVI blokkjai.
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/validate-quick-flow.md#<horgony>`.
  A megállás üzenete és a hibaleírás sablonja közös a `07`-tel: a
  `lang/07-validate.md` horgonyaiban él.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:zaro-uzenet -->
5. Jelezd: *"Validálás sikeres, a `tasks.md` státusza `<status:done>`. Folytathatjuk a ciklusvéggel, a `conventions.md` `## <sec:cv_review_and_merge>` szekciója szerint (`PR submission: no` → a beolvasztás a gépeden, `yes` → pull request). Az új lépés előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd a megfelelő parancsot:*
   > ```
   > /as-merge-deploy-test input: @specs/cycle-NN_quick-flow_<cycle-name>
   > /as-create-pr input: @specs/cycle-NN_quick-flow_<cycle-name>
   > ```
   > *<doc-link:`/as-merge-deploy-test`|skills-and-agents#as-merge-deploy-test> · <doc-link:`/as-create-pr`|skills-and-agents#as-create-pr>*
   *<ha egy felsorolt kategóriában volt kihagyott teszt: melyik, és mi maradt így bizonyítatlanul>"*
