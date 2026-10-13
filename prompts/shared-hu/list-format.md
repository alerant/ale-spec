<!--
  KÖZÖS "felsorolások egymás alatt" szabály (LS1) — a ciklus mappájába markdownt író
  skillekhez és ágensekhez. Ez NEM önálló skill/agent, hanem megosztott szövegblokk, amelyet a
  telepítő (install-helper.py) build-time INLINE beágyaz a hivatkozó skill / ágens telepített
  változatába (a `INCLUDE:shared/list-format.md` marker helyére).
  Hivatkozik rá: 01, 02, 03a, 03b, 04, 05, 06, 07, 08, 09-merge-deploy-test, manual-test-plan,
  report-bug, validate-quick-flow; as-reviewer, as-test-reviewer, as-doc-sync-planner,
  as-spec-fixer, as-plan-fixer, as-tasks-fixer. A mérés: list-format-check.py (a phase-commit.py
  hívja a fázis-záró commit előtt). Nincs frontmattere: a tartalma szó szerint bemásolódik.
-->

> **Felsorolások egymás alatt (LS1).** A ciklus mappájába írt dokumentumban (spec, terv, feladatlista, kérdés- és átadó fájl, drift, riport, terv-jegyzet) egy felsorolás — két vagy több egyenrangú tétel, lépés, eset, alternatíva — **mindig egymás alatti lista**: számozott (`1.`), ha a sorrend számít, különben `-`. Egy bekezdésbe írt `(1) … (2) …`, `(a) … (b) …` vagy `1) … 2) …` nem állhat. A bevezető mondat maradhat, a tételek alatta, egy szinttel beljebb. Táblacellában, ahol lista nem állhat, a tételeket `<br>` választja el, egy tétel egy sor; ha a cella így is hosszú, a részlet a tábla alá kerül, a cellában hivatkozással.
>
> ❌ `**Szint:** négy szint: (1) unit a tiszta függvényekre, (2) integráció a valódi adatbázissal, (3) e2e a telepített példányon, (4) kézi próba a kiadás előtt.`
>
> ✅
> ```md
> **Szint:** négy szint:
>   1. unit a tiszta függvényekre;
>   2. integráció a valódi adatbázissal;
>   3. e2e a telepített példányon;
>   4. kézi próba a kiadás előtt.
> ```
>
> A fázis-záró commit (`phase-commit.py`) a dokumentum új soraiban az egy sorba írt felsorolásnál megáll, és kiírja a sorokat: bontsd őket egymás alatti listává, és hívd újra.
