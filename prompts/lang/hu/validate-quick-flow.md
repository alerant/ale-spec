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
5. Jelezd:
   **A záró üzenet:** a fázis saját mondata, utána a `phase-commit.py` kimenete — ez a hívás **commitol is** (a *Fázis-záró commit* szabályai szerint: írási határ, titok-védelem, `cycle-status.md`, a commit a pontos üzenettel, önellenőrzés), és a kimenete végén a záró farok áll: futtasd, és **szó szerint** add tovább; utána semmi. A farok a commit sorát, a következő lépés leírásának linkjét, a `/clear` felszólítást és a parancsot adja, ebben a sorrendben:

   > *"Validálás sikeres, a `tasks.md` státusza `<status:done>`. Folytathatjuk a ciklusvéggel, a `conventions.md` `## <sec:cv_review_and_merge>` szekciója szerint (`PR submission: no` → a beolvasztás a gépeden, `yes` → pull request). <ha egy felsorolt kategóriában volt kihagyott teszt: melyik, és mi maradt így bizonyítatlanul>"*

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase validate-quick-flow --cycle specs/cycle-NN_quick-flow_<cycle-name> --message "<a commit-üzenet a conventions.md commit-formátuma szerint>"
   ```

   _Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben:_
   > `Commit: <azonosító> — <üzenet>`
   > <a `PR submission` mező szerint: `no` és `n/a` (verziókezelő nélkül) → <doc-link:`/as-merge-deploy-test`|skills-and-agents#as-merge-deploy-test> · `yes` → <doc-link:`/as-create-pr`|skills-and-agents#as-create-pr>>
   > *Az új lépés előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:*
   > ```
   > <a `PR submission` mező szerint EGY parancs:>
   > <no, n/a: /as-merge-deploy-test input: @specs/cycle-NN_quick-flow_<cycle-name> | yes: /as-create-pr input: @specs/cycle-NN_quick-flow_<cycle-name>>
   > ```
