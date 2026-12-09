<!--
  KÖZÖS szabály a VISSZAKÜLDÉSRŐL (`*-input-from-next.md`) — NX1–NX5.
  Ez NEM önálló skill/agent, hanem megosztott szövegblokk, amelyet a telepítő
  (install-helper.py) build-time beágyaz a hivatkozó skill telepített változatába (a `04`-ben
  INCLUDE, a `02`, `03a`, `03b`-ben INCLUDE-ON-DEMAND marker).
  Hivatkozik rá: 02-write-spec, 03a-write-code-plan, 03b-write-test-plan, 04-write-tasks.
  A párja az `input-from-prev.md` (előre visz); ez vissza. A gépi őr: analyze-gate-check.py
  (NX4) és cycle-status.py. Nincs frontmattere: a tartalma szó szerint bemásolódik. Itt szerkeszd.
-->
### Visszaküldés egy korábbi tervezési fázisba (`*-input-from-next.md`) — NX1–NX5

**NX1 — a csatorna és a hatókör.** Ha egy későbbi tervezési fázis egy korábbi fázis lezárt dokumentumában olyan hiányt talál, amely nélkül a saját munkája nem végezhető el, és amelyet nem ő pótol, a hiány okát egy átadó fájlba írja, a ciklus mappájában:

| Fájl | Ki írja | Ki fogyasztja |
|---|---|---|
| `spec-input-from-next.md` | `03a`, `03b` | `02` |
| `plan-input-from-next.md` | `03b` (a kód-félnek), `04` (bármelyik félnek) | `03a` vagy `03b`, a tétel `célfázis` mezője szerint |

**A küszöb — mi megy vissza, és mi nem.** Csak az a hiány megy vissza, amely nélkül a fázisod nem tud dolgozni: nincs meg a fájl vagy a szakasz, nincs elfogadási feltétel, vagy két különböző viselkedés közül kell választani. Az ellentmondó mondatot és a végrehajtási részletet te döntöd el, **feltevésként**: lezárt kérdés a saját `*-questions.md`-dbe (`[x] Knn … → feltevés: <a döntés, egy mondat indokkal>`), és az `05` elemzése ellenőrzi. Gyakorló telepítésben nincs visszaküldés: ott a fázis mindig maga dönt (a gyakorló szabály szerint).

A csatorna csak a tervezési szakaszban él, az `05` lezárásáig — utána a jóváhagyott dokumentum változása drift. A fájl csak tétellel jön létre, és a tételt **csak az `input-from-next.py` írja** (NX3) — kézzel írt tételen a kapu megáll. A tétel nem törlődik: lezáráskor `[x]` és `→ beépítve: <hova>` vagy `→ elvetve: <miért>`. A határ: az `*-input-from-prev.md` előre visz („tudom, de nem ide tartozik”), ez a csatorna vissza („hiányzik, és nem az én dolgom pótolni”). Ha a felhasználó egy válasszal eldöntheti, az nem visszaküldés, hanem a saját fázisod kérdése.

**NX2 — a tétel alakja.** Egy tétel egy hiány: a forrás (a küldő fázis és a dátum), a célfázis, mi hiányzik (egymás alatti listában), a hivatkozások (`DoD-NN`, `TS-NN`, `[P-…]`, `Knn`, a kapu kimenete szó szerint), és mire vár a küldő. Az azonosító a fájlban a következő szabad `Nnn`:

```md
<!-- INCLUDE:lang/input-from-next.md#NX2-tetel-formatum -->
```

**NX3 — a küldő: egyszerre átad, szól, parancsot ad, megáll.**

1. **Mindent egyszerre.** Előbb végigmegy a teljes bemenetén, és minden hiányt (a küszöb fölöttit, NX1) **egy** hívásban ad át — egy köteg. A tételeket egy JSON-fájlba írja (hiányonként egy objektum: `missing` — a hiányok listája, `refs` — a hivatkozások, `waits` — mire vár), és a script a célfájl végére írja őket, gépi sorral:

   ```bash
   python3 <platform-scripts-mappa>/input-from-next.py add --cycle specs/cycle-NN-<cycle-name> \
     --from <03a|03b|04> --to <02|03a|03b> --items-file <a JSON-fájl>
   ```

   A tételt **nem** írod kézzel a fájlba. **A korlát:** küldő → célfázis páronként legfeljebb két köteg, és új köteg csak az előző lezárása után. Ha a script `exit 1`-et ad, nem próbálkozol újra: a kiírt kiutat követed — feltevéssel döntesz (lezárt kérdés a saját `*-questions.md`-dbe), vagy egy kérdést teszel fel a felhasználónak ajánlással.
2. A felhasználónak megmondja, melyik fájlba (kattintható úttal), melyik azonosítóval írta, és miért.
3. Bemásolható parancsot ad a célfázisra, a mai argumentum-alakjával — a tételt a célfázis magától megtalálja (NX5).
4. Megáll. A saját félkész dokumentumát nem commitolja, és a státuszát nem írja át; a célfázis dokumentumához — a státuszához sem — nem nyúl. A tétel és a félkész munka a munkafában marad; a célfázis fázis-záró commitja viszi (a fázis eleji munkafa-ellenőrzés kivétele).

Az üzenet:

<!-- INCLUDE:lang/input-from-next.md#NX3-uzenet -->

**NX4 — a nyitott tétel blokkol.** Amíg egy tétel nyitott `[ ]`, a célfázis utáni kapu megáll rajta: az `analyze-gate-check.py` `NX4` megállapítása (`--plan-code-only` a `02`-nek és a `03a`-nak szóló tételre; `--plan-only` és a teljes mód mindegyikre). Ha a belépő kapud egy ilyen tétel miatt bukik, új tételt nem írsz: a felhasználót a tétel `célfázis`-ához küldöd, az azonosítóval és a célfázis parancsával.

**NX5 — a fogadó: újranyit, bedolgoz, lezár, visszaküld.** A neked szóló nyitott tétel nyitott bemenet (az újranyitás szabálya szerint): újranyitod a dokumentumodat, bedolgozod a hiányt, és a tételt **a saját zárókapud futtatása előtt** a scripttel lezárod — `input-from-next.py close --cycle <mappa> --id Nnn --note "<hova>"` (`→ beépítve: <hova>`), vagy indokkal és a felhasználó jóváhagyásával `--rejected --note "<miért>"` (`→ elvetve: <miért>`). A lezárt tétel a fázis-záró commitodban megy át. A záró üzeneted megnevezi a küldőt, és a következő lépésként az ő parancsát adja (a tétel `forrás` mezőjéből). Ha a bedolgozás közben te is hiányt találsz egy még korábbi fázisban, ugyanígy továbbküldöd (NX3). A küldő újrafuttatáskor a belépőjén, a belépő kapu előtt megnézi a saját nyitott tételeit: ha van még nyitott, újra megadja a célfázis parancsát, és megáll.
