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

**🔴 A fázis belépője — a számlálástól függetlenül, a belépő kapunál, egyetlen hívással:** amint a ciklus mappája ismert, futtasd: `python3 <platform-scripts-mappa>/main-ahead-check.py --skill <ennek a skillnek a neve> --cycle specs/<a ciklus mappája>` (cikluson kívüli skillnél a `--cycle` elmarad; a kivételeket a script ismeri). A script nyolc dolgot néz, ebben a sorrendben: a `conventions.md` formátumát (egy `planned — …` sor mellett — a buildet az első ciklus építi — a `/as-quick-flow` nem indul: előbb egy teljes ciklus építse meg), a kötött értékű mezőinek értékét (például a `Merge típusa` mezőben csak az érték állhat), a plugin-példányok saját sorait (az LLD / HLD, a generált dokumentumok Confluence-mappája, a céges tudásbázis: hiányzik a `conventions.md`-ből, vagy eltér a példány `to-conventions.json`-jától — a parancs `./alespec plugin conventions`), a felfüggesztett ciklust (`suspended.md`), a skill szükséges, még el nem döntött (`undecided`) mezőit, a quick-flow meglévő ciklusába való visszatéréskor a ciklus állapotát (`RESUME:` sor) és a ciklus mappáján kívüli változást, a külső review alatt álló ciklus zárját (élő PR / MR mellett csak a review feldolgozása, a tárgy fázisa és a cikluson kívüli parancs megy tovább — a többi a process parancsával megáll), a spec vagy a teljes terv külső review-ját a `02` / `03a` / `03b` belépőjén (eredményfájl nélkül néma; a sora a teendőt a fázis *Külső review* szabálya szerint kéri), végül hogy a fő branch előrébb jár-e.
`exit 1` → **STOP**: írd ki a kimenetét szó szerint — benne a javaslat és a pontos parancs (`/as-project-setup`, `/as-project-setup frissítés`, `/as-synchronize …` vagy `/as-project-setup <szakasz>`; a ciklus mappáján kívüli fájloknál fájlonként kérdezel, és a felhasználó maradó fájljával `--keep <fájl>`-lal hívod újra) —, és várd meg a választ; ha a felhasználó a szinkronizálást kéri, hívd meg a benne álló `/as-synchronize` parancsot, ha a platformod engedi (különben a kimásolható parancs marad). A kiírt parancs munkáját — a `conventions.md` átírását, egy `/as-project-setup` javaslat alkalmazását, a szinkronizálást — a saját menetedben **nem végzed el**, és fel sem ajánlod: csak a parancsot adod, vagy kérésre a parancs skilljét hívod. `exit 0` → folytasd; ha a kimenetben `⚠` sor áll (például a nem kész deploy a spec-írásnál), azt a fázis a saját szabálya szerint viszi tovább. `exit 2` → **STOP**: a kiírt ok (a mérés nem futott le); add tovább, és ne lépj át rajta.
