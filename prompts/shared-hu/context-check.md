## Kontextus ellenőrzés

**Determinisztikus szabály — ne mérlegelj, számolj.**

Számold meg a beszélgetésben a **saját, korábbi fázis-záró üzeneteidet**. Fázis-zárónak **kizárólag** az az üzenet számít, amely **mindhárom** elemet tartalmazza:

1. egy commit-azonosító, **és**
2. a `/clear` futtatására szóló felszólítás, **és**
3. a következő fázis `/as-*` parancsa.

A számláló **csak a saját, korábbi fázis-záró üzeneteidre** vonatkozik. Semmilyen más tartalom nem növeli — akármit is látsz a kontextusban, az a számot nem érinti.

| Számláló | Teendő |
| --- | --- |
| **0** | **A kontextus friss — kérdés nélkül folytatod.** Ez a normál eset. |
| **≥1** | Egyszer rákérdezel (lásd alább), és megvárod a választ. |

**Két kemény kivétel, amely felülírja a számlálást — mindkettőben tilos kérdezni:**

- ha a jelen skill-hívás az **első felhasználói üzenet** a beszélgetésben, a számláló **definíció szerint 0**;
- ha **bizonytalan** vagy a számban, a számláló **0**.

Ha (és csak ha) a számláló **≥1**, kérdezz rá:

<!-- INCLUDE:lang/context-check.md#kontextus-nem-friss -->

Várd meg a választ, mielőtt folytatnád.

**🔴 Felfüggesztett ciklus — ez a szabály a számlálástól függetlenül él.** Amint a ciklus mappája ismert (a belépő kapunál), nézd meg, áll-e benne `suspended.md`. Ha igen → **STOP**: a ciklust az `as-report-bug` egy külön hibajavító ciklus miatt felfüggesztette, és a terve a régi fő branch-en készült. Az első lépés: `/as-synchronize-cycle input: @specs/<a ciklus mappája>`. Két kivétel: az `as-synchronize-cycle` (ő oldja fel a jelölőt) és az `as-cycle-status` (nem áll meg, csak kijelzi).
**🔴 A fő branch előrébb jár — ugyanott, a belépő kapunál:** futtasd: `python3 <platform-scripts-mappa>/main-ahead-check.py --skill <ennek a skillnek a neve> --cycle specs/<a ciklus mappája>` (a kivételeket a script ismeri).
`exit 1` → **STOP**: írd ki a kimenetét szó szerint, és várd meg a választ; igen esetén hívd meg a benne álló `/as-synchronize-cycle` parancsot, ha a platformod engedi (különben a kimásolható parancs marad). `exit 0` → folytasd.
