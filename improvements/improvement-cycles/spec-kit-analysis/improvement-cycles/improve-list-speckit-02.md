# `list-speckit-02` — A tervezési fázisok szövege: kérdések egy szavas válasszal, feltevések, a terv vakfoltjai, ciklus-összefoglaló

> **Állapot:** `Vázlat` (2026-10-11) — a spec-kit elemzés roadmapjának B köre; még nem kör; a menetet a `../prompt.md` írja le
> **Branch:** `speckit-adoption` (közös ág a négy körnek, a `main`-ről; lásd `../prompt.md`)
>
> **A cél** (a Felhasználó, 2026-10-11): a spec-kit elemzés alapján négy körben átvenni, ami az ale-spec **használatát** olcsóbbá teszi, a szigor feladása nélkül (`../roadmap.md`). Ez a második kör. Egy közepes funkció ma 20–40 kérdést kér, a spec- és a plan-kérdés csupasz (nincs mellette opció és ajánlás), a ciklus végén pedig nincs egyoldalas válasz arra, mi készült el és mi bizonyítja. Az A körrel párhuzamosan futhat, mert nincs közös fájljuk; a C kör erre épül.
>
> **Ez vázlat.** A 2. szakasz mérései az elemzés pillanatképei (`../00-osszesito.md`, `../cmp-1-templates.md`, `../cmp-7-hasznalat.md`); a kör indításakor a mai `main`-en újra kell mérni őket. A 3. szakasz döntései **javaslatok**, a 4. szakasz kérdései nyitottak.

## 1. A kör hatóköre

**Benne van.**
- **A kérdések alakja** minden tervezési fázisban, ahol a keret kérdést rögzít (`01`, `02`, `03a`, `03b`), a már jó alakú `04` és `08` mintájára; a sorrend hatás szerint; a `mind ok`; a „ne maradjon elavult mondat” szabály (`1.1`, `3.4`).
- **Feltevések, jóváhagyásra:** új spec-szakasz.
- **A terv vakfoltjai:** normatív állítás → `DoD-NN` (`3.10`); egyszerűség- és döntés-tábla a `03a`-ban (`1.12`); terminológiai sodródás az `analyzer`-ben (`1.13`); a spec-ellenőrzés nyoma a fejlécben.
- **Egyoldalas ciklus-összefoglaló** a `07`/`09` végén (`2.5`).
- **7/o:** mindez a quick-flow-ban is, a 7/q méretkorláton belül.

**Nincs benne:**
- a `00` kérdései és a fokozatos beállítás (C kör, de ugyanezt az alakot használja);
- a kérdések kemény plafonja (`Q1`);
- szakterületi checklist (`2.9`, igény szerint).

## 2. A mért állapot (2026-10-11, az elemzés pillanatképe — újramérendő)

- **Csupasz kérdés-sablon:** `prompts/lang/hu/02-write-spec.md:11–16` és `prompts/lang/hu/03a-write-code-plan.md:11–16` — `- [ ] K01 — [kérdés szövege]`; nincs opció, ajánlás, indok. Ugyanez az `en` fán.
- **A jó alak már megvan, máshol:** `prompts/lang/hu/questions-tasks.md:14–16` és `prompts/lang/hu/08-doc-sync.md:42–44` (`· (a) … · (b) … · javaslat: (a), mert …`, `ok` = a javaslat). A tudásbázis már hivatkozik erre a sablonra (`meta-improve-prompts.md:215`), de a `02`/`03a` nem követte.
- **Sorrend és keret:** a `02-write-spec.md:314–327` tíz kategóriája sorrend nélkül; a kérdések addig jönnek, amíg van `[ ]` (`:355–358`); korai lezárásra nincs út.
- **Feltevések:** egy mondat a `<sec:risks>`-ben (`02-write-spec.md:231–233`); a minőségkapu helyesen tiltja a magától kitöltést (`quality-check-spec.md:34`), ezért minden apróság külön kérdéskör.
- **Elavult mondat:** a `02-write-spec.md:356` csak az átvezetést kéri, a régi, ellentmondó mondat törlését nem.
- **Vakfolt:** a `<sec:components_behavior>` szabad próza (`02-write-spec.md:184–192`); a benne álló követelmény csak `DoD-NN`-nel követhető a láncon. Az `analyzer` maga írja, hogy ezeket a lefedettségi blokk nem látja (`agents-hu/analyzer.md:102`).
- **Egyszerűség:** a `03a` a döntés indokát egy mondatban kéri (`03a-write-code-plan.md:482–484`); az elvetett, egyszerűbb alternatívát semmi nem kéri.
- **Terminológia:** az `analyzer` kategóriái között (`analyzer.md:86–103`) nincs; az `MK2` az eltérő értéket fogja, az eltérő nevet nem.
- **A spec-ellenőrzés nyoma:** a plannek van (`<field:f_gate>`), a specnek nincs.
- **A ciklus vége:** a felhasználó több riportot kap (`validation-report.md`, `code-review.md`, körönként `round-NN/`), de nincs egyoldalas összefoglaló.
- **Becslés** (`cmp-7` 11.): egy közepes funkció 20–40 kérdés-választ kér; a spec-kit 0–11-et, kérdésenként ajánlással.

## 3. Döntések (javaslatok)

- **`LSK2-D1` — egységes kérdés-alak.** A `lang/<L>/02-write-spec.md#spec-questions-struktura`, a `03a-write-code-plan.md#plan-questions-struktura`, valamint az `01` és a `03b` kérdés-sablonja a `questions-tasks` alakjára:
  `- [ ] K01 — <teljes kérdő mondat>? — Miért számít: <egy mondat> · (a) … · (b) … · javaslat: (a), mert …`
  A szabály a skillben: a kérdés kérdő mondat, nem téma-címke vagy `DoD-NN`; az `ok` a javaslatot fogadja el, a `mind ok` minden nyitottra. Mindkét nyelven. *(`1.1`, `3.4`)*
- **`LSK2-D2` — sorrend hatás szerint.** A nyitott kérdések közül előbb a hatókört, utána a biztonságot, a viselkedést, végül a technikai részletet kérdezi. Az alacsony hatású kérdés alapértékkel a Feltevésekbe kerül (`LSK2-D3`).
- **`LSK2-D3` — Feltevések (jóváhagyandó).** Új spec-szakasz a `<sec:risks>` előtt: `FT-NN` sorok, mindegyik egy javasolt alapérték. A felhasználó **egy kérdésben, tételesen** hagyja jóvá vagy veti el őket. A jóvá nem hagyott feltevés nyitott kérdés marad, vagyis a hallgatás nem jelent jóváhagyást. Új szekció-kulcs a `status-keys.json`-ba.
- **`LSK2-D4` — puha plafon.** Egy körben legfeljebb 5 kérdés; a többi alapértékkel a Feltevésekbe megy. Kemény plafon nincs (`Q1`).
- **`LSK2-D5` — elavult mondat.** A válasz bedolgozásakor az érvénytelenné vált mondatot ki kell cserélni, nem mellé írni; terminológiai egységesítésnél egyszeri „(korábban: X)” jelöléssel.
- **`LSK2-D6` — normatív állítás → `DoD-NN`.** A `<sec:components_behavior>` minden normatív állítása (végpont-viselkedés, hibaág) hivatkozik egy `DoD-NN`-re, vagy kimondja, miért nincs. Egy pont a `quality-check-spec.md`-ben, és egy gépi ellenőrzés az `analyze-gate-check.py`-ban (a pontos mintát a kör méri fel, `Q3`). *(`3.10`)*
- **`LSK2-D7` — egyszerűség- és döntés-tábla.** A `03a` `<sec:risks_and_decisions>` szakaszában kötelező tábla: `Döntés | Választott megoldás | Elvetett egyszerűbb alternatíva | Miért nem elég`, egy sor minden olyan `[P-…]`-hoz, amely új réteget, absztrakciót, függőséget vagy a `conventions.md` architektúrájától eltérő hívást vezet be. Ha nincs ilyen, egy kimondott „nincs” sor kerül oda (7/u). Pont a `quality-check-plan-code.md`-ben. *(`1.12`)*
- **`LSK2-D8` — terminológiai sodródás.** Az `analyzer` 2. kategóriájában: ugyanaz a fogalom két néven a spec, a plan és a tasks között → `Suggested`, célfázis 02/03. *(`1.13`)*
- **`LSK2-D9` — a spec-ellenőrzés nyoma.** A `spec.md` fejlécébe `Kapu:` sor a lezáró ellenőrzés kimenetéből, a plan `f_gate` mintájára.
- **`LSK2-D10` — ciklus-összefoglaló.** `cycle-summary.md` a ciklus mappájában, a `07` PASS-a után generálva (script, nem LLM-próza): DoD-pontok a bizonyíték linkjével, nyitott és driftelt tételek, „ezt a három fájlt nyisd meg”. A `09` frissíti a merge eredményével. A quick-flow-ban az `as-validate-quick-flow` PASS-a írja. *(`2.5`)*

## 4. Kérdések

- **`Q1` (nyitott) — legyen-e kemény plafon a kérdések számára?** *Miről szól:* a spec-kit legfeljebb 5 kérdést tesz fel, a többit maga dönti el. Az ale-spec ma addig kérdez, amíg van nyitott pont, mert inkább kérdez, mint feltételez. *Javaslat:* puha plafon (`LSK2-D4`): legfeljebb 5 kérdés körönként, a többi alapérték jóváhagyandó feltevés. A szigor megmarad, a terhelés csökken.
- **`Q2` (nyitott) — a `cycle-summary.md` a kapuk forrása legyen-e, vagy csak generált nézet?** *Miről szól:* a `cycle-status.md` mintája szerint ami rendering, az sosem forrás, és kapu nem olvassa, így nem avulhat el. *Javaslat:* csak nézet, mint a `cycle-status.md`.
- **`Q3` (nyitott) — milyen mintán mérje a gép a „normatív állítást”?** *Miről szól:* a `LSK2-D6` gépi ellenőrzéséhez meg kell mondani, mi számít normatív mondatnak (pl. felsorolás-elem a `<sec:components_behavior>` alatt). Túl tág minta hamis riasztást ad, túl szűk semmit nem fog. *Javaslat:* a kör mérje fel a meglévő ciklusokon (demó, fixture), és ha nincs megbízható minta, maradjon minőségkapu-pont, gépi ellenőrzés nélkül.

## 5. Végrehajtási csomagok

| Csomag | Mit | Döntés |
|---|---|---|
| `P1` | egységes kérdés-alak a `01`/`02`/`03a`/`03b` sablonjaiban és szabályaiban, `mind ok` | `LSK2-D1` |
| `P2` | sorrend és puha plafon | `LSK2-D2`, `LSK2-D4` |
| `P3` | Feltevések szakasz (`status-keys.json`, spec-sablon, minőségkapu) | `LSK2-D3` |
| `P4` | elavult mondat szabálya | `LSK2-D5` |
| `P5` | normatív állítás → `DoD-NN` (minőségkapu, és ha `Q3` engedi, gépi ellenőrzés) | `LSK2-D6` |
| `P6` | egyszerűség- és döntés-tábla a `03a`-ban | `LSK2-D7` |
| `P7` | terminológia az `analyzer`-ben; a spec `Kapu:` sora | `LSK2-D8`, `LSK2-D9` |
| `P8` | `cycle-summary.md` (script, `07`/`09`, quick-flow) | `LSK2-D10` |
| `P9` | quick-flow (7/o): kérdés-alak, feltevések, összefoglaló a méretkorláton belül | `LSK2-D1`, `D3`, `D10` |
| `P10` | doksi a 9. szakasz szerint | — |

## 6. Elfogadási próbák

- **`E1`** A `01`, `02`, `03a`, `03b` kérdés-sablonjában minden kérdés alakja `kérdő mondat + Miért számít + opciók + javaslat`; a `lang-parity-check.py` zöld.
- **`E2`** Egy mintaciklus `02`–`03b` fázisában (T3) a felhasználó `mind ok`-kal átléphet a kérdéseken, és a válaszok a spec/plan megfelelő szakaszába kerülnek.
- **`E3`** A mintán a kérdés-válaszok száma legalább a felére csökken a kör előtti futáshoz képest (a fixture ugyanazon kiinduló állapotán mérve).
- **`E4`** A spec-ben megvan a `Feltevések (jóváhagyandó)` szakasz; jóvá nem hagyott feltevéssel a spec nem kap `Tervezésre kész` státuszt.
- **`E5`** Egy `DoD-NN` nélküli normatív állítás a minőségkapun (és ha van, a gépi ellenőrzésen) jelzést kap.
- **`E6`** Egy új függőséget bevezető `[P-…]` mellett a `03a` döntés-táblája nélkül a lezáró kapu bukik, „nincs” sorral átmegy.
- **`E7`** Az `analyzer` egy szándékosan két néven szereplő fogalmat `Suggested` szinten jelez.
- **`E8`** A `07` PASS-a után a `cycle-summary.md` megvan, minden DoD-pont mellett bizonyíték-link áll; quick-flow-ban is.
- **`E9`** A quick-flow telepített mérete a 7/q korláton belül marad.

### 6.1 Tesztelés

A kör a prompt-szöveget, a projekt-nyelvi sablonokat, a `status-keys.json`-t, egy kapu-scriptet és egy új összefoglaló-scriptet módosít. Fut a T0 (a referencia-jegyzék és a tokenek változnak), a T2 betöltés, és a T3-ból a `02`, `03a`, `03b`, `05`, `07` és a quick-flow esetei. A kiinduló állapotokat frissíteni kell, ha a spec-sablon új szakasza miatt egy állapot elavul.

```framework-test
type: auto
paths:
  - prompts/lang/hu/01-add-cycles.md
  - prompts/lang/en/01-add-cycles.md
  - prompts/lang/hu/02-write-spec.md
  - prompts/lang/en/02-write-spec.md
  - prompts/lang/hu/03a-write-code-plan.md
  - prompts/lang/en/03a-write-code-plan.md
  - prompts/lang/hu/03b-write-test-plan.md
  - prompts/lang/en/03b-write-test-plan.md
  - prompts/lang/status-keys.json
  - prompts/skills-hu/02-write-spec.md
  - prompts/skills-en/02-write-spec.md
  - prompts/skills-hu/03a-write-code-plan.md
  - prompts/skills-en/03a-write-code-plan.md
  - prompts/skills-hu/quick-flow.md
  - prompts/skills-en/quick-flow.md
  - prompts/shared-hu/quality-check-spec.md
  - prompts/shared-en/quality-check-spec.md
  - prompts/shared-hu/quality-check-plan-code.md
  - prompts/shared-en/quality-check-plan-code.md
  - prompts/agents-hu/analyzer.md
  - prompts/agents-en/analyzer.md
  - prompts/scripts/analyze-gate-check.py
extra: []
skip_exemptions: []
refresh_states: []   # a kör méri fel, melyik állapot avul el
```

## 7. Napló

- 2026-10-11 — vázlat a spec-kit elemzés roadmapjából (B kör).

## 8. Végrehajtási utasítás

Sorrend: `P1` → `P2` → `P3` → `P4` → `P6` → `P7` → `P5` → `P8` → `P9` → `P10`. Csomagonként commit, mindkét nyelvi fán egyszerre (`lang-parity-check.py`). Új szekciónév előbb a `status-keys.json`-ba, csak utána tokenként a promptba. A `P5` gépi része a `Q3`-tól függ. A `P9` minden csomag után méri a quick-flow méretét; ha a korlát sérülne, megáll.

## 9. Dokumentáció

| Oldal | Szakasz | Változás | Döntés |
|---|---|---|---|
| `docs/{hu,en}/full-flow.md` | `02`, `03a`, `03b` leírása | a kérdés-alak, `mind ok`, Feltevések, döntés-tábla | `LSK2-D1`–`D4`, `D7` |
| `docs/{hu,en}/cycle-artifacts.md` | `spec.md`, `plan.md`, új `cycle-summary.md` | az új szakaszok és fájl | `LSK2-D3`, `D7`, `D10` |
| `docs/{hu,en}/quality-gates.md` | spec- és plan-kapu | a normatív állítás és a döntés-tábla pontja | `LSK2-D6`, `D7` |
| `docs/{hu,en}/lightweight-flow.md` | kérdések, zárás | a quick-flow változásai | `LSK2-D1`, `D10` |
| `docs/{hu,en}/skills-and-agents.md` | `analyzer` | a terminológiai pont | `LSK2-D8` |
