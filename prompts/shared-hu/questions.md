<!-- Forrás-jegyzet: a kérdés-nyilvántartók közös szabályai. A `#questions-form` a kérdés
     alakja (minden fázis, amely kérdést rögzít, és a dokumentum-fixerek); a `#tasks-questions`
     a 04-write-tasks „Nyitott kérdések kezelése" szekciója, kiemelve, hogy az as-tasks-fixer
     subagent prompt is beemelhesse (BD14/b). -->
<!-- ANCHOR:questions-form -->
**A kérdés alakja.** Minden kérdés **teljes kérdő mondat** (nem téma-címke és nem egy `DoD-NN`), egy mondattal arról, **miért számít** (mi múlik a válaszon), két-három lehetőséggel és a **javaslatoddal**, egy mondatos indokkal — a lenti sablon szerint: a kérdés és a `Miért számít` a fejsorban, a lehetőségek és a javaslat alatta, egymás alatt, egy szinttel beljebb. A javaslat sora csak a saját betűjét nevezi meg; a lehetőségek összevetése a saját sorukba kerül, nem a javaslatéba. A felhasználónak így elég egy szó: `ok` = a javaslat, `mind ok` = minden nyitott kérdésre a javaslat, vagy a sorszám és a betű (`K02 b`). A szabad szöveges válasz is érvényes. A megválaszolt kérdés `[x]`-et kap, a sorai változatlanok maradnak, a fejsor végére egy soros összefoglaló kerül (`→ …`); a `mind ok` minden nyitott kérdést lezár a saját javaslatával.

```md
<!-- INCLUDE:lang/questions.md#questions-struktura -->
```

<!-- ANCHOR:questions-round -->
**A kérdezési kör — sorrend és puha plafon.** A nyitott kérdéseket nem egyenként, hanem **körönként** teszed fel, **hatás szerinti sorrendben**: előbb a hatókört, utána a biztonságot, majd a viselkedést, végül a technikai részletet érintőket. Egy körben **legfeljebb 5** kérdés megy a felhasználó elé, a teljes szövegével, hogy egy üzenetben válaszolhasson (`mind ok`, vagy `K02 b, K04 ok`). A többi, alacsony hatású pontra javasolt alapértéket írsz, és **feltevésként** teszed a felhasználó elé, egy tételes jóváhagyásra (a fázis feltevés-szabálya szerint) — a feltevést ő hagyja jóvá, nem te döntöd el. Ha egy válasz új, nagy hatású kérdést nyit, jöhet a következő kör; kemény plafon nincs. **Kérdést csak a felhasználó zár le:** a saját javaslatoddal soha nem pipálsz ki kérdést — akkor sem, ha a munkamenet nem-interaktívnak látszik (egyszeri futás, senki nem válaszol): megírod a kört, megállsz, és várod a választ.

<!-- ANCHOR:plan-assumptions -->
**Feltevések a plan-oldalon.** Az alacsony hatású technikai pontokra (elnevezés, alapérték, korlát, könyvtár-választás két egyenrangú közül) javasolt alapértéket írsz, és **egyetlen** `Knn` kérdésként veszed fel a `plan-questions.md`-be: a kérdés „Jóváhagyod ezeket a technikai alapértékeket?”, alatta a tételek számozva, egy-egy mondat indokkal; javaslat: mind. A válasz tételes lehet (`mind ok`, vagy „2 nem, 60 mp”); a jóvá nem hagyott tételből új `Knn` lesz. Új plan-szakasz ehhez nincs; a jóváhagyott érték a terv megfelelő helyére kerül.

<!-- ANCHOR:tasks-questions -->
## Nyitott kérdések kezelése (tasks-questions.md)

A `tasks-questions.md` a tasks fázis kérdés-nyilvántartója, a `spec-questions.md` / `plan-questions.md` mintájára. **Scope:** elsősorban a Fix-mód (lásd lent) használja, amikor task-szintű döntés merül fel; a normál 04 flow is hivatkozhat rá, ha kérdés keletkezik a megszokott „STOP és jelezd" helyett (pl. új sessionban folytatott, megszakítás-biztos rögzítés).

**Struktúra** (ha még nem létezik, hozd létre a `specs/cycle-NN-<cycle-name>/` mappában, ezzel a címsorral, alatta a fenti kérdés-listával):

```md
<!-- INCLUDE:lang/04-write-tasks.md#tasks-questions-cim -->
```

**Szabályok** (azonosak a spec/plan kérdés-nyilvántartóval):
- Egyszerre **egy** kérdés kerül a felhasználó elé — várd meg a választ.
- A listából **soha nem törlünk** — lezárt kérdést `[x]`-szel jelölünk, a döntés megmarad.
- Új kérdés a lista végére kerül a következő szekvenciális `Knn` számmal.
- **`tasks.md` státusz-kölcsönhatás:** ha van legalább egy nyitott `[ ]` kérdés a `tasks-questions.md`-ben, a `tasks.md` **nem lehet** `<status:ready_for_implement>`. A státusz `<status:draft>` marad, amíg minden kérdés `[x]`. (Fix-módban a `[analyze-loop]` markeres megfelelők szerint — lásd lent.)
