<!--
  Az `add-cycle-before-current` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/add-cycle-before-current.md#<horgony>`.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:design-input-sablon -->
# cycle NN design input from user

**<field:f_suspended_cycle>:** <cycle-NN-név> · `<a futó ciklus ága>` ág · <a fázis, ahol állt>

> **Előrevett ciklus.** A futó ciklus elé került (`/as-add-cycle-before-current`): a futó ciklus eggyel hátrébb
> tolódott, és felfüggesztve vár, amíg ez a ciklus beolvad. A fenti mezőt a ciklusvég olvassa (hova kell
> visszatérni) — ne írd át.
>
> Ide kerül a feladat: elvárások, viselkedés-vázlat, korlátok, hivatkozások. A `as-write-spec` (02) a viselkedési,
> az `as-write-code-plan` (03a) a technikai tartalmat olvassa belőle; quick-flow-ban az `as-quick-flow` bemenete.

<A feladat leírása — a felhasználó szavai, vagy a brainstorm munkafájljának tartalma.>

<!-- ANCHOR:zaro-uzenet -->
*„A futó ciklus (`<cycle-NN-név>`) eggyel hátrébb tolódott (`<cycle-NN+1-név>`, ág `<…>`) és felfüggesztve vár; <a többi eltolódott ciklus, ha van>. Az előrevett ciklus elindult: `specs/<cycle-NN_priority_…>/`, ág `<feature/…>`. A következő lépés — előtte futtass egy `/clear` parancsot:*

Utána a `phase-commit.py` kimenete (ez a hívás commitol is, a *Fázis-záró commit* szerint), **szó szerint**; utána semmi:

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase add-cycle-before-current --cycle specs/<cycle-NN_priority_…>
```

_Ha a script nem futtatható, a link a parancs előtt:_
*<doc-link:egy ciklus elé szúrása|full-flow#priority-cycle>*
```
<teljes flow: /as-write-spec input: @specs/<cycle-NN_priority_slug> | quick-flow: /as-quick-flow input: @specs/<cycle-NN_priority_quick-flow_slug>/cycle-design-input.md>
```
*Az előrevett ciklus beolvasztása után a ciklusvég záró üzenete visszavezet a felfüggesztett ciklusba (`/as-synchronize-cycle`)."*
