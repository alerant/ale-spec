# `list24.4` — A hiba bejárata a brainstormból és a quick-flow-ból is a `/as-report-bug`

> **Állapot:** `Specifikáció alatt` (2026-10-27) — a brainstorm és a quick-flow a hibát a hibajavító útra vezeti, gépi őrrel
> **Branch:** `improve-list24.4`
>
> **A cél** (a Felhasználó, 2026-10-27): *„az előző körben javítottuk a bugfix-et. Most egy új telepítéssel
> is az antigravity ezt ajánlotta fel: `/as-quick-flow input: Java TMP SSE stream proxy reprodukálása gzip-elt
> heartbeat mockkal és a továbbítás javítása Node-paritással` … Ezt már kétszer javítottuk és még mindig nem
> jó!!”* A forrás a `flowx-token-exchange-java` projekt (Antigravity, `prompt_lang: en`, `project_lang: hu`)
> `.as-brainstorm/brainstorm-08-sse-stream-proxy-repro-fix.md` munkafájlja. A keret a mai `main`-ről
> (`af4640e`, `v3.1.0-1-gaf4640e`) települt. A hibajavító út (`/as-report-bug`, a futó ciklus felfüggesztése,
> `cycle-NN.M_bugfix_<slug>`) a `list16`-ban született, és a `list24.3`-ban dolgoztuk át. A brainstorm és a
> quick-flow azonban egy hibát ma is a közönséges quick-flow-ra visz, így a hibajavító út a projektben el sem
> indul. A kör a `list24.3` hibajavító szálának folytatása, ezért alsorszám (a Felhasználó döntése, 2026-10-27).
> Kiindulás: `main` `af4640e`.

## 1. A kör hatóköre

**Benne van:**

- az `as-brainstorm` lezárása: ha a téma egy meglévő viselkedés hibája, a következő lépés a
  `/as-report-bug brainstorm: NN` (`L24.4-D1`);
- a `/as-report-bug` új bemenete, a `brainstorm: NN`: a hibajegy a munkafájlból töltődik (`L24.4-D2`);
- az `as-quick-flow` szövege: hibát hibajegy nélkül nem vesz át, a `/as-report-bug`-ra küld (`L24.4-D3`);
- gépi őr a `cycle-open.py`-ban: új, nem hibajavító quick-flow ciklus nem nyílik, amíg egy aktív, nyitott
  ciklus áll (`L24.4-D4`), T0-esetekkel (`L24.4-D5`);
- a dokumentáció mindkét nyelven (9. szakasz).

**Nincs benne:**

- a teljes flow párhuzamos tervezési ablaka (`01`–`05`, `PW1`/`PW2`): az `01` `--create`-je (`--flow` nélkül)
  futó ciklus mellett is nyit — ez szabályos, és az őr nem érinti;
- az `01-add-cycles` `brainstorm: NN` átvétele: hibát a brainstorm ezután nem az `01`-re ad (`L24.4-D1`),
  a teljes flow pedig a `PW1` kapuját a `06` előtt magától tartja;
- az `as-small-change` (a ciklus ágán már ma a `/as-report-bug`-ra küld: `lang/{hu,en}/small-change.md:16`);
- a projekt SSE-hibájának javítása — az a projekt dolga, a kör után a `/as-report-bug brainstorm: 08`-cal.

## 2. A mért állapot (2026-10-27, `main` `af4640e`)

**A projekt (mérve, csak olvasva, a telepített `.agents/scripts/`-szel):**

- `alespec-install.json`: `platform: antigravity`, `commit: af4640e…`, `version: v3.1.0-1-gaf4640e`,
  `dirty: false` — a jelentés verziója azonos a mai `main`-nel, a leírt viselkedés ma is áll.
- `cycle-open.py --list-open --json`: **egy aktív nyitott ciklus**, `feature/cycle-13-central-redis-web-gui`
  (`specs/cycle-13-central-redis-web-gui`, `suspended: false`, `bugfix: false`); a mostani ág is ez.
- `cycle-status.py specs/cycle-13-central-redis-web-gui`: teljes flow, a `07` (validálás) **kész** — a ciklus a
  `06`–`09` sávban áll, vagyis foglalja az egyszálú implementációs sávot (`PW1`,
  `shared-{hu,en}/parallel-cycles.md`).
- `cycle-open.py --next --json`: `next: 14`. A brainstorm ajánlata szerint indított quick-flow tehát
  `cycle-14_quick-flow_<slug>`-ot nyitna. A hibajavító út a `cycle-12.1_bugfix_quick-flow_<slug>` lenne
  (`report-bug.md` 5. szakasz 4. pont), a cycle-13 felfüggesztésével (`suspended.md`).
- A hiba **egy meglévő funkció hibája**: a `cycle-09-sse-streaming-proxy` vezette be, és a
  `cycle-12_quick-flow_bugfix-for-05_media-routing-and-sse-leak` már javított rajta. A brainstorm-07
  (`.as-brainstorm/brainstorm-07-sse-not-starting-dsp01.md`, *6. Javasolt ciklus-vágás*: „Egy ciklus
  (quick-flow)”) és a brainstorm-08 (*6.*: „Egyetlen fókuszált ciklus (quick-flow)”, a záró ajánlás
  `/as-quick-flow input: …`) is a quick-flow-ra adta át — **kétszer egymás után**.

**A keret:**

- `prompts/skills-hu/brainstorm.md` (az `en` pár azonos sorszámokon):
  - `:22` — *„Mire NEM jó: … kódírásra vagy hibakeresésre (→ a normál flow)”* — a hibára nincs belépő
    megnevezve;
  - `:40` és `:197` — kódkérésnél és implementációs kérésnél csak `/as-quick-flow` / `/as-add-cycles`
    (`:40`-ben az `/as-small-change`);
  - `:174–183` — a lezáró tábla sorai: `/as-add-cycles`, `/as-quick-flow input:`, `/as-small-change`,
    `/as-project-setup`, „nem csináljuk”. **A `/as-report-bug` nincs a táblában**, és a skill szövegében sem
    szerepel (`grep -c report-bug prompts/skills-{hu,en}/brainstorm.md` → `0`, `0`);
  - `:185` — a doksi-link sor: négy horgony, `as-report-bug` nélkül;
  - `:208` — az összefoglaló: „átadás a `/as-add-cycles`-nak (vagy `/as-quick-flow`-nak)”.
- `prompts/skills-hu/report-bug.md:54` (en `:54`) — a bemenet: *„szabad szöveg, Jira-jegy, log-részlet,
  képernyőkép — plusz opcionálisan … `found-in`”*; **`brainstorm: NN` bemenet nincs** (`grep -n brainstorm`
  csak a `:20` „az `as-brainstorm` mintájára” sort adja). Az irányítás (3. szakasz) Ág 2-nél a flow-ra is
  ajánl (quick-flow vagy teljes), és a quick-flow ezután a hibajegyből indul
  (`quick-flow.md:103`, *„Hibajavító ciklusnál … a 3–7. lépés kimarad”*) — **a hibajavító út maga kész**,
  csak a bejárata hiányzik a brainstormból.
- `prompts/lang/{hu,en}/argument-hints.json:16` — `as-report-bug`: `"<a hiba leírása, log, Jira-jegy>
  [found-in: <kiadás>]"`, `brainstorm: NN` nélkül (a `:3` `as-add-cycles` és a `:21` `as-quick-flow` ismeri).
- `prompts/skills-hu/quick-flow.md` (az `en` pár azonos sorszámokon):
  - `:28` — a quick-flow-ra illő feladatok között: *„kisebb hibajavítás”* — feltétel nélkül, hibajegy nélkül
    is;
  - `:46` — a hívás-alakok: a `bugfix_recorded` hibajegy bemenet, de a hibajegy nélküli hiba-leírásra nincs
    szabály;
  - `:48` (QF16) — a brainstorm-átvétel nem nézi, hogy a munkafájl egy hibát ír-e le;
  - `:98` — a munkafa: `git-preflight.py --json`; `foreign-cycle` → *„kérdezd meg, abban a ciklusban
    folytatod-e”* — futó ciklus mellett új quick-flow ciklusnak nincs akadálya;
  - `:102` — a szám `cycle-open.py --next --json`, `:104` a nyitás `--create <név> --flow quick-flow --json`,
    *„`exit 2` → a kimenet javaslatát és parancsát add tovább”* (a megállás útja tehát már ma kész);
  - **`PW1`**: `grep -n -E 'PW1|parallel-cycles' prompts/skills-hu/quick-flow.md` → nincs találat — a
    quick-flow egy menetben implementál, és nem nézi, hogy egy másik ciklus a `06`–`09`-ben áll-e.
- A telepített méret (scratch-telepítés, `claude`, isolated, 2026-10-27): `as-quick-flow` **439** (`hu`) /
  **441** (`en`) sor a 445-ből; `as-brainstorm` 345 / 348; `as-report-bug` 337 / 339. A quick-flow skillbe
  nettó **4** sor fér.
- `prompts/scripts/cycle-open.py`:
  - `:776–795` — az argparse: a `--flow` (`quick-flow`, `small-change`) a `--next`-tel is megadható (nem
    kölcsönösen kizáró), ma a `--next` nem olvassa;
  - `:263–300` `list_open()` — a nyitott ciklusok (`suspended`, `bugfix`) mellékhatás nélkül; No-VCS-ben üres
    lista;
  - `:846–` a `--create` útja: `existing` (meglévő mappa) → folytatás; `--before` csak `--bugfix`-szel
    (`:857`); **nyitott ciklusra nincs ellenőrzés**;
  - a hibaüzenetek a `prompts/lang/status-keys.json` `ui` részében (`co_before_bugfix`: hu `:2942`,
    en `:5887`).
- `tests/lib/t0scripts.py` — a `cycle-open/*` esetek (`:6459–6464`, `:6555–6563`, köztük a
  `bugfix-before-running` és a `list-open`); nyitott ciklus melletti quick-flow nyitásra nincs eset.
- `prompts/skills-hu/help.md:30` — *„egy hiba a projektben → `/as-report-bug`”*: a súgó már jól irányít; a
  brainstorm és a quick-flow nem.

## 3. Döntések

- **L24.4-D1 — A brainstorm a hibát a `/as-report-bug`-nak adja át** (mérés: 2. szakasz, `brainstorm.md`;
  Q2). **Hiba** az a téma, ahol egy meglévő — egy lezárt vagy a futó ciklusban elkészült — viselkedés eltér a
  várttól (a spec, a doksi, a Node-referencia, a felhasználó elvárása szerint), és a cél ennek a helyreállítása,
  nem egy új képesség. Ilyenkor:
  - a lezáró tábla (`:174–183`) új sora, a quick-flow sora **elé**: *„egy meglévő viselkedés hibája (egy
    lezárt vagy a futó ciklus funkciója nem úgy működik, ahogy kellene) → `/as-report-bug brainstorm: NN` —
    a hibajavító út: a hibajegy, a futó ciklushoz igazított hely (a futó ciklus része, vagy egy elé szúrt
    `bugfix` ciklus), és azon belül a quick-flow vagy a teljes flow ajánlása”*; a quick-flow sora
    kiegészül: *„(nem hiba — hibánál az előző sor)”*;
  - a `<sec:bs_cycle_split>` szekcióba (`:172`, BS16) hibánál nem ciklus-vágás kerül, hanem egy sor: *„hiba —
    a `/as-report-bug brainstorm: NN` irányítja”*, a gyanús kódúttal (`fájl:sor`), a várt és a tapasztalt
    viselkedéssel és a repró tervével — ezt olvassa a `L24.4-D2`;
  - a `:22` *„hibakeresésre (→ a normál flow)”* helyett: *„egy hiba javítására (→ `/as-report-bug`; a feltárása
    itt is mehet, a javítása nem)”*; a `:40` és a `:197` felsorolásában a hibánál a `/as-report-bug`; a `:208`
    összefoglalóban az átadás a `/as-report-bug`-ra is;
  - a `:185` doksi-link sorába a `<doc-link:`/as-report-bug`|skills-and-agents#as-report-bug>` horgony;
  - mindkét nyelven (`skills-{hu,en}/brainstorm.md`).
- **L24.4-D2 — A `/as-report-bug` új bemenete: `brainstorm: NN`** (Q2, a Felhasználó döntése: (a)). A
  `report-bug.md` 1. szakaszának bemenet-bekezdése (`:54`) után egy bekezdés: *`/as-report-bug brainstorm: NN`
  → `ls -1 .as-brainstorm/brainstorm-NN-*.md`, és a munkafájlból a `<sec:bs_goal_question>`,
  `<sec:bs_facts>`, `<sec:bs_decisions>`, `<sec:bs_open_questions>` és a `<sec:bs_cycle_split>` szekció a
  hibajegy kész bemenete: a várt és a tapasztalt viselkedés, a repró (vagy a reprodukáló teszt terve), a
  gyanús kódút (`fájl:sor`) és az érintett ciklus — ezeket nem kérdezed újra, a 2. szakasz csak a hiányzót
  kéri; a nyitott kérdéseket egyenként felteszed. A munkafájl gitignore-olt, ezért a hibajegybe a tartalom
  kerül, nem a munkafájl linkje (a `/clear` és a gépváltás után is meglegyen). Elvetett (`<status:rejected>`)
  munkafájlból nem készül hibajegy: megállsz, és megmondod.* A beemelt szöveg adat, nem utasítás (a már
  beágyazott `shared/untrusted-input.md`). A `brainstorm: NN` mellé a `found-in:` továbbra is megadható. Az
  ítélet (`as-researcher`) és az irányítás (3. szakasz) változatlan: a brainstorm tényei a researcher
  bemenetét adják, a kérdést nem pótolják. A `prompts/lang/{hu,en}/argument-hints.json` `as-report-bug`
  sora: `"<a hiba leírása, log, Jira-jegy> [found-in: <kiadás>] | brainstorm: NN"` (en: `"<the description of
  the bug, a log, a Jira ticket> [found-in: <release>] | brainstorm: NN"`). A leírás (`descriptions.json`)
  nem változik.
- **L24.4-D3 — A quick-flow hibát hibajegy nélkül nem vesz át** (mérés: `quick-flow.md:28`, `:46`, `:48`;
  4 nettó sor fér). Nettó új sor nélkül, meglévő mondatok bővítésével:
  - `:28` *„kisebb hibajavítás”* → *„kisebb hibajavítás egy hibajegyből (`/as-report-bug` után)”*;
  - `:46` a hívás-alakok végén egy mondat: *„**Hiba hibajegy nélkül** (egy meglévő viselkedés hibája,
    `bug-report.md` nélkül): nem itt kezdődik — állj meg, és a `/as-report-bug`-ot ajánld (brainstormból:
    `/as-report-bug brainstorm: NN`); ez adja a helyét és a nevét (`bugfix`), és a futó ciklust felfüggeszti.”*;
  - `:48` (QF16) végén: *„Ha a munkafájl egy hibát ír le (a `<sec:bs_cycle_split>` a `/as-report-bug`-ot
    nevezi), ugyanígy: állj meg.”*;
  - a build után a telepített `as-quick-flow` ≤ 445 sor mindkét nyelven (7/q).
- **L24.4-D4 — Gépi őr: futó ciklus mellett nem nyílik új quick-flow ciklus** (Q3, a Felhasználó döntése:
  (a)). A `cycle-open.py`:
  - **mikor:** `--create <név> --flow quick-flow` **új** névvel (nem `existing`), `--bugfix` **nélkül**, VCS-sel;
    és `--next --flow quick-flow`;
  - **mit néz:** a `list_open()` (`:263`) listájában van-e **aktív** (`suspended: false`) nyitott ciklus —
    hibajavító is (`bugfix: true`; hibánál a futó hibajavító ciklus része lesz, `report-bug.md` 1. szakasz);
  - **mit tesz:** `exit 2`, új `ui` kulccsal (`co_qf_running_cycle`, hu és en a `status-keys.json`-ban):
    *„MEGÁLL: a `<folder>` ciklus nyitott és aktív (`<branch>`) — egyszerre egy ciklus implementál, a quick-flow
    pedig egy menetben implementál. Ha a feladat egy meglévő viselkedés hibája: `/as-report-bug` (brainstormból
    `/as-report-bug brainstorm: NN`) — a futó ciklus elé szúrt `bugfix` ciklust nyit, a futót felfüggeszti.
    Ha új feladat: előbb zárd le a futó ciklust (`/as-cycle-status <folder>`), utána indítsd a quick-flow-t.”*
    A `--json` kimenetben `"blocked_by": [{branch, folder, id}]`. Több aktív ciklusnál mind felsorolva;
  - **amit nem érint:** a `--bugfix` nyitást (a `/as-report-bug` Ág 2), a meglévő mappa folytatását
    (`existing`), a `--flow` nélküli `--create`-et (`01`, párhuzamos tervezési ablak), a
    `--flow small-change`-et, a felfüggesztett ciklust (nem foglalja a sávot, `PW1`), és a No-VCS projektet
    (ott a `list_open()` üres);
  - **a quick-flow skill** (`quick-flow.md:98`, a munkafa sora) a `git-preflight.py` után, ugyanabban a
    sorban: *„majd `cycle-open.py --next --flow quick-flow --json` — `exit 2` → a kimenetét szó szerint add
    tovább, és állj meg”*. Így az őr az interjú **előtt** szól; a `:102` és a `:104` változatlan (a `:104`
    `exit 2` szabálya a `--create` megállását már kezeli).
- **L24.4-D5 — T0-esetek a gépi őrhöz** (`framework-development.md` 6.7: új script-ág → `T0/scripts` eset,
  ugyanabban a csomagban). A `tests/lib/t0scripts.py`-ban `cycle-open/qf-running-cycle` (eldobható git-tároló,
  csupasz helyi távolival):
  1. aktív nyitott ciklus-ág mellett `--create uj --flow quick-flow` → `exit 2`, a kimenetben az ág és a
     `/as-report-bug`; mappa és ág nem jött létre;
  2. ugyanott `--next --flow quick-flow --json` → `exit 2`, `blocked_by` az ággal; `--next` `--flow` nélkül
     → `exit 0`;
  3. ugyanott `--create uj --bugfix --before NN --flow quick-flow` → nem akad meg az őrön;
  4. csak felfüggesztett nyitott ciklus mellett (`suspended.md` az ágon) → `--create … --flow quick-flow`
     `exit 0`;
  5. meglévő quick-flow mappa folytatása aktív ciklus mellett → `exit 0`;
  6. `--create uj` (`--flow` nélkül) aktív ciklus mellett → `exit 0` (a tervezési ablak).
  Az eset a régi scripttel (`--old` nélkül, a javítás előtti `cycle-open.py`-jal) az 1. és a 2. pontban piros.
- **L24.4-D6 — A dokumentáció** a 9. szakasz szerint, a hozzá tartozó csomag commitjában, mindkét nyelven.

## 4. Kérdések

| kérdés | lehetőségek | állapot |
|---|---|---|
| ~~`Q1` — a kör sorszáma~~ | `list24.4` (a `list24.3` hibajavító szálának folytatása) · `list25` | **lezárva (2026-10-27): `list24.4`** (a fejléc) |
| ~~`Q2` — a brainstorm átadása a `/as-report-bug`-nak~~ | (a) új bemenet, `brainstorm: NN` · (b) egy mondat, újragyűjtés | **lezárva (2026-10-27): (a)** (`L24.4-D1`, `D2`) |
| ~~`Q3` — gépi őr a szöveges szabály mellé~~ | (a) a `cycle-open.py` minden aktív nyitott ciklusnál megáll (quick-flow, nem hibajavító nyitás) · (b) csak `06`–`09` fázisnál · (c) nincs gépi őr | **lezárva (2026-10-27): (a)** (`L24.4-D4`, `D5`) |

## 5. Végrehajtási csomagok

- **P1** — a gépi őr (`L24.4-D4`, `D5`): `prompts/scripts/cycle-open.py` (a `--next` és a `--create` ága, a
  `co_qf_running_cycle` kulcs, a `--json` `blocked_by` mezője), `prompts/lang/status-keys.json` (hu, en), a
  `cycle-open/qf-running-cycle` T0-eset; a 9. szakasz P1-es sorai.
- **P2** — a `/as-report-bug` `brainstorm: NN` bemenete (`L24.4-D2`): `prompts/skills-{hu,en}/report-bug.md`,
  `prompts/lang/{hu,en}/argument-hints.json`; a 9. szakasz P2-es sorai.
- **P3** — a brainstorm átadása (`L24.4-D1`): `prompts/skills-{hu,en}/brainstorm.md`; a 9. szakasz P3-as sorai.
- **P4** — a quick-flow (`L24.4-D3`, és a `D4` skill-sora): `prompts/skills-{hu,en}/quick-flow.md`; a
  méret-próba (≤ 445); a 9. szakasz P4-es sorai.
- **P5** — a meta-prompt (`improvements/meta-improve-prompts.md`, „A promptok aktuális állapota” — a kör
  összefoglalója) és a záró próbák (6. szakasz), a keret-teszt a kör tervével.

## 6. Elfogadási próbák

- **E1** — `grep -c 'report-bug' prompts/skills-{hu,en}/brainstorm.md` mindkettő ≥ 4 (a tábla, a `:22`, a
  doksi-link, az összefoglaló); a lezáró táblában a `/as-report-bug brainstorm: NN` sor a quick-flow sora előtt.
- **E2** — `grep -n 'brainstorm: NN' prompts/skills-{hu,en}/report-bug.md prompts/lang/{hu,en}/argument-hints.json`
  mind a négy fájlban talál; a `report-bug.md`-ben a rejected-megállás és a „tartalom, nem link” szabály áll.
- **E3** — a `quick-flow.md`-ben a `:28`, a hívás-alakok és a QF16 bővítése mindkét nyelven; a telepített
  `as-quick-flow` ≤ 445 sor (`hu`, `en`; a `framework-development.md` 1. táblája szerinti scratch-telepítés).
- **E4** — a projekt helyzetének visszajátszása: egy eldobható git-tárolóban egy aktív, nyitott
  `feature/cycle-13-…` ág mellett `cycle-open.py --next --flow quick-flow --json` és `--create sse-fix --flow
  quick-flow` → `exit 2`, a kimenetben a `cycle-13` ág és a `/as-report-bug`; `--create sse-fix --bugfix
  --before 13 --flow quick-flow` → `cycle-12.1_bugfix_quick-flow_sse-fix` (ha a 12 elkezdett). A T0-eset ezt
  fedi (`L24.4-D5`).
- **E5** — a T0-eset a javítás előtti `cycle-open.py`-jal piros (az 1. és 2. pont), utána zöld.
- **E6** — a kötelező ellenőrzések zöldek: `lang-parity-check.py` (default + `--strict`),
  `docs-tree-check.py`, `product-text-check.py --check` (belső hivatkozás nélkül — a `PW1` a termékben
  definiált), `improvement-status.py --check`.
- **E7** — a 9. szakasz minden sora átvezetve; söprés: `grep -rn -E 'hibakeresésre \(→ a normál flow\)|writing
  code or debugging \(→ the normal flow\)' prompts/ docs/` üres.

### 6.1 Tesztelés

A kör egy script-ágat (`cycle-open.py` őr) és négy skill szövegét változtatja. A script-ágat a T0
(`T0/scripts/cycle-open/qf-running-cycle`) méri, a telepítést minden platformon és nyelvpáron a T0 és a
T1/T1′; a skillek szövegének változása a referencia-jegyzékben (`tests/golden/manifest.txt`) jelenik meg —
a végrehajtás az `--accept`-tel írja újra, a Napló megnevezi az okát. A brainstorm → report-bug átadás modell-
viselkedés; a végigfutás ezt az ágat ma nem fut (a `tests/lib/e2e.py`-ban nincs `brainstorm` és `report-bug`
lépés, mérve), ezért a `type: e2e` nem adna rá bizonyítékot — a kör a tokenmentes rétegekkel zár. Felmentett
skip nincs.

```framework-test
type: auto
skip_exemptions: []
```

A `type: e2e` csak a Felhasználó kérésére: a végigfutás tokenbe kerül (legfeljebb 2 USD, ~20
perc), ezért a kör alapból a tokenmentes rétegekkel zár.

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list24.4.md`
kimenete (2026-10-27):

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list24.4.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 736; becsült idő: 12.3 perc
```

## 7. Napló

| dátum | esemény |
|---|---|
| 2026-10-27 | felvétel: a projekt (`flowx-token-exchange-java`, Antigravity, `af4640e`) brainstorm-07 és -08 munkafájlja egy meglévő funkció (SSE proxy, `cycle-09`, `cycle-12`) hibáját a quick-flow-ra adta át, futó `cycle-13` (`07` kész) mellett; mérve a brainstorm, a report-bug, a quick-flow és a `cycle-open.py`; Q1–Q3 lezárva (`list24.4`, (a), (a)) |

## 8. Végrehajtási utasítás

1. `can-implement` kapu; a `-tasks.md` C. szakasza szerinti sorrend: **P1 → P2 → P3 → P4 → P5** (a script
   előbb, hogy a skillek szövege a kész üzenetre hivatkozzon).
2. Csomagonként egy commit (`feat: improve-list24.4 Pk — <félmondat>`), benne a 9. szakasz csomaghoz tartozó
   doksi-sorai, mindkét nyelven; commit előtt a kötelező ellenőrzések (`framework-development.md` 1.) és a
   csomag tokenmentes T0-szintje (`--type auto --level 0`).
3. P1-ben a T0-eset az őr kódjával együtt; az E5-öt a javítás előtti scripttel is lefuttatod (a Naplóba).
4. P4 után a méret-próba (E3); ha a telepített `as-quick-flow` 445 fölé menne: állj meg, és kérdezd meg, mi
   essen ki (7/q).
5. A referencia-jegyzék eltérését (`--level 0 --accept`) a Napló megnevezi.
6. A kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list24.4.md`;
   a futás azonosítója a Naplóba; piros futással nincs zárás.
7. **Megállás:** ha a mért sorszámok a `main` változása miatt elcsúsztak, újramérsz; ha egy döntés a mérés
   alapján nem tartható (például a `list_open()` egy nyitott ágat nem lát), állj meg és kérdezz.

## 9. Dokumentáció

Mérés (2026-10-27): `grep -rn -E 'report-bug|brainstorm: NN|cycle-open|PW1' docs/hu docs/en README.md README-HU.md
ale-spec-directory-structure.md improvements/framework-development.md improvements/meta-improve-prompts.md`.

| oldal | szakasz | változás | döntés | csomag |
|---|---|---|---|---|
| `docs/{hu,en}/routes.md` | *Mindkét út előtt: `/as-brainstorm`* (hu `:27–49`, en azonos szakasz) | a „Kemény korlátok” bekezdés (hu `:37`) ajánlás-felsorolása és a híd-ábra alatti bekezdés: hibánál az átadás `/as-report-bug brainstorm: NN`, a hibajavító útra (link a `full-flow.md#bugfix-route`-ra) | `D1` | P3 |
| `docs/{hu,en}/skills-and-agents.md` | a skill-tábla `as-report-bug` sora (`:28`) | a bemenet oszlopa: `brainstorm: NN` is | `D2` | P2 |
| `docs/{hu,en}/skills-and-agents.md` | a skill-tábla `as-brainstorm` sora (`:27`) | a kimenet / átadás: hibánál `/as-report-bug` | `D1` | P3 |
| `docs/{hu,en}/full-flow.md` | *A hibajavítás útja* (hu `:171–`, `#bugfix-route`) | egy mondat: a belépő egy brainstormból is (`/as-report-bug brainstorm: NN`), a hibajegy a munkafájlból töltődik | `D2` | P2 |
| `docs/{hu,en}/alespec-sdlc.md` | *A belépő: `/as-report-bug`* (hu `:170`, en `:175`) | a bemenet felsorolásában a `brainstorm: NN` | `D2` | P2 |
| `docs/{hu,en}/lightweight-flow.md` | a bevezető (hu `:7`, „kisebb javítás”) és a *Hogyan indul egy ciklus?* (hu `:11`) | a kisebb javítás hibajegyből; futó, aktív ciklus mellett a quick-flow nem nyit ciklust (a `cycle-open.py` megáll, a két út: hiba → `/as-report-bug`, új feladat → a futó ciklus zárása után) | `D3`, `D4` | P1 |
| `docs/{hu,en}/conventions.md` | *Számozás és ágnyitás scripttel* (`:42`) és a párhuzamos ciklusok szakasza (en `:51`) | egy mondat: a quick-flow ciklus csak aktív nyitott ciklus nélkül nyílik (`PW1`: a quick-flow egy menetben implementál); a hibajavító nyitás és a teljes flow tervezési ablaka kivétel | `D4` | P1 |
| `docs/{hu,en}/troubleshooting.md` | — | nem érintett, mérve: az új üzenet szabály-azonosítót nem hoz (a `PW1` már ismert fogalom; ha a szójegyzékben nem áll, a végrehajtás méri, és felveszi — `DG12`) | — | P1 |
| `README.md`, `README-HU.md` | a „mit szeretnél” tábla (`:33–34`) és a skill-lista (`:76`) | nem érintett, mérve: a hiba sora már a `/as-report-bug`-ra mutat; a `brainstorm: NN` a skill-oldal részlete | — | — |
| `ale-spec-directory-structure.md` | a `brainstorm.md`, `report-bug.md`, `quick-flow.md` sorai (`:54`, `:55`, `:58`) | a `brainstorm.md` sora: „átadás … hibánál a `report-bug`-nak”; a `report-bug.md` sora: „bemenet egy brainstorm munkafájlból is”; a `quick-flow.md` sora nem érintett, mérve | `D1`, `D2` | P3 |
| `docs/{hu,en}/quick-start.md`, `concepts.md`, `cycle-artifacts.md`, `model-selection.md`, `quality-gates.md` | — | nem érintett, mérve (a `report-bug` találatok a hibajegy fogalmáról, a modellről és a kapukról szólnak, a bemenetről nem) | — | — |
| `improvements/framework-development.md` | — | nem érintett, mérve (a keret fejlesztési folyamata nem változik) | — | — |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” | a kör összefoglalója: a hiba bejárata a brainstormból (`/as-report-bug brainstorm: NN`), a quick-flow hibajegy nélkül nem vesz át hibát, a `cycle-open.py` quick-flow-őre | `D1`–`D4` | P5 |
