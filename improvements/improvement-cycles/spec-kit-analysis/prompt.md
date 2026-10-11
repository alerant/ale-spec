# A spec-kit átvétele: munka-utasítás

**Ha ezt a fájlt kaptad meg (`@…/spec-kit-analysis/prompt.md`), olvasd végig, és utána dolgozz.** Ebből megtudod, mit csinálunk, mi a cél, hol vannak a fájlok, és hogyan haladj a négy körön. Ez a fájl a fejlesztői skilleket (`/asdev-*`) **helyettesíti** erre a speciális feladatra: a szabályaikat használod, de nem hívod őket.

---

## 1. Mit csinálunk, és mi a cél

Összevetettük a GitHub **spec-kit** keretet az **ale-spec**-kel **a használat szemszögéből**: mit kap és mit csinál egy fejlesztő vagy csapat a saját projektjén az egyik és a másik kerettel. Az eredmény:

- **Az ale-spec végeredménye lényegesen megbízhatóbb:** kötelező és előre megtervezett teszt, review, gépi kapuk, commitolt bizonyíték, a merge-ig tartó ciklus. A spec-kitben a teszt opcionális.
- **Az ára viszont magas a felhasználónak.** Egy közepes funkció kb. 40–60 emberi lépés (a spec-kitben 6–25), és az első beállítás 20–35 kérdés. A spec- és a plan-kérdések csupaszok, a kis változásnak nincs könnyű útja, a frissítés felülírja a helyi módosításokat, és a dokumentáció nehezen járható.

**A cél:** az ale-spec megbízhatósága maradjon meg, de a használata legyen lényegesen olcsóbb. A spec-kitből azt vesszük át, ami **a súrlódást csökkenti, de a szigort nem gyengíti**. A jóváhagyásokhoz, a kötelező teszthez, a gépi kapukhoz és az önjavító hurkokhoz nem nyúlunk. A mérhető célokat a `roadmap.md` eleje sorolja fel.

**A fókusz a használat.** Az ale-spec saját fejlesztési folyamata (tesztkészlet, CI, kiadás) nem része ennek a munkának, kivéve azt a kevés eszközt, amely a négy kör vitelét szolgálja (5. szakasz).

---

## 2. A mappa térképe

Minden útvonal az `improvements/improvement-cycles/spec-kit-analysis/` alatt értendő.

| Fájl | Mire való | Mikor olvasd |
|---|---|---|
| `prompt.md` | ez a munka-utasítás | mindig, elsőként |
| `roadmap.md` | **a terv:** négy kör (A–D), sorrend, függőségek, mérhető célok, a körönkénti döntési pontok | mindig, másodikként |
| `improvement-cycles/improve-list-speckit-01.md` … `-04.md` | **a négy kör listája** (A: telepítő · B: a tervezési fázisok szövege · C: fokozatos beállítás és gépesítés · D: kis feladatok, hibák, belépés, doksi). Ma `Vázlat` állapotúak, a döntéseik javaslatok. | azt, amelyiken dolgozol |
| `improvement-cycles/improve-list-speckit-0N-tasks.md` | a kör feladatlistája; **még nincs**, a kör specifikációjának elején készül (6. szakasz) | ha már létezik |
| `improvement-cycles/improve-list-speckit-0N-validation.md` | a független validálás eredménye; a validáló ágens írja | a végrehajtás előtt |
| `00-osszesito.md` | az elemzés összesítője; a listák `1.1`, `3.4` stb. tételszámai erre mutatnak | ha egy tétel hátterét keresed |
| `cmp-7-hasznalat.md` | a fő riport: tíz használati helyzet mindkét keretben | ha egy használati helyzet kell |
| `cmp-1` … `cmp-5` | területenkénti riportok fájl:sor hivatkozásokkal | ha egy tétel pontos forrása kell |
| `cmp-6-tests-ci.md` | melléklet a keret saját tesztjeiről; **nem a munka része** | csak ha a Felhasználó kéri |

---

## 3. Miben más ez, mint egy normál fejlesztési kör

Egy normál kör listája az `improvements/improvement-cycles/improve-listNN.md`, és a `/asdev-*` skillek viszik végig. **Itt három dolog más:**

1. **A listák helye és neve.**
   - Hely: `spec-kit-analysis/improvement-cycles/improve-list-speckit-0N.md`.
   - A lista neve a commitokban és a fejlécben: `list-speckit-0N`.
   - A döntések azonosítója: `LSKN-Dk` (pl. `LSK2-D3`). Ez szándékos, hogy ne ütközzön a normál körök `LNN-D…` azonosítóival.
2. **Nem a `/asdev-*` skillekkel dolgozunk.** A menetet ez a fájl vezeti. A skillek szabályait viszont **beolvasod és alkalmazod**, a 4. szakasz eltéréseivel:
   - `improvements/improvement-prompts/asdev-common.md` — viselkedés, commitok, a lista és a `-tasks.md` sablonja;
   - a lépés skilljének `SKILL.md`-je az `improvements/improvement-prompts/skills/` alatt (`asdev-create-improvement-spec`, `asdev-validate-improvement`, `asdev-impl-improvement-from-spec`, `asdev-merge-and-release`);
   - a kör szabályai: `improvements/meta-improve-prompts.md` és `improvements/framework-development.md`.

   Ne emlékezetből dolgozz: minden lépés előtt olvasd be a hozzá tartozó `SKILL.md`-t.
3. **Egy közös ág.** Mind a négy kör a `speckit-adoption` ágon fut, amely a `main`-ről indul. A körök egymás után zárulnak ugyanezen az ágon, és **körönként nincs beolvasztás a `main`-be**. A `main`-be csak a munka végén olvasztunk, a Felhasználó döntésére (egyben, vagy ha ő úgy kéri, körönként).

---

## 4. A menet

### 4.1 Az első lépés: előkészítés (`P0`, a `speckit-adoption` ágon, egyszer)

A fejlesztés kapu-scriptjei ma nem látják ezeket a listákat: csak az `improvement-cycles/` legfelső szintjén keresnek, csak az `improve-listNN.md` nevet ismerik, és csak a `docs: improve-listNN — …` commit-tárgyakat olvassák. Ezért **az első kör előtt** az alábbiakat kell kiegészíteni:

- **`improvements/scripts/improvement-gate.py`:** a `can-implement` és a `can-merge` fogadja el a `spec-kit-analysis/improvement-cycles/improve-list-speckit-0N.md` útvonalat és a `list-speckit-0N` rövid nevet. Ugyanígy a hozzá tartozó `-tasks.md`-t és `-validation.md`-t, valamint ezeket a commit-tárgyakat:
  - `docs: list-speckit-0N — felvétel`
  - `docs: list-speckit-0N — validálva, Végrehajtásra kész`
  - `feat|fix|docs: list-speckit-0N Pk — …`

  A `can-merge` itt **a kör lezárhatóságát** jelenti a közös ágon, nem a `main`-be olvasztást.
- **`improvements/scripts/improvement-status.py`:** a táblában külön szakaszban („spec-kit átvétel”) jelenjenek meg a négy kör sorai; a `Vázlat` állapot is legyen érvényes, a megszokott öt előtt. A `--check` maradjon zöld.
- A `tests/run-framework-test.py --plan <lista>` fogadja el ezeket az útvonalakat (a `framework-test` blokkot olvassa).

A `P0` a keret fejlesztési eszközeit érinti, a terméket nem. Saját commit (`feat: list-speckit P0 — a kapuk ismerik a spec-kit köröket`), a Felhasználó jóváhagyása után. **Ha a `P0` még nincs kész, a körök specifikációja elkezdhető, de a validálás és a végrehajtás nem.**

### 4.2 Egy kör menete (A → B → C → D)

A sorrend a `roadmap.md` szerint: **A és B** független egymástól, bármelyik jöhet előbb. **C** a B után jön, **D** a végére. Minden kör négy lépésből áll; az állapot a lista fejlécének `Állapot:` sorában van.

| Lépés | Mit csinálsz | A szabály forrása | Állapot a végén |
|---|---|---|---|
| **1. Specifikáció** | lásd lent | `asdev-create-improvement-spec/SKILL.md` | `Specifikáció alatt` → (validálásra kész) |
| **2. Validálás** | a független `improvement-validator` ágenst indítod friss kontextusban; ő csak olvas és mér, a leleteit a `-validation.md`-be írja; a leleteket a Felhasználóval lezárod | `asdev-validate-improvement/SKILL.md` | `Végrehajtásra kész`; utána `/clear`-t ajánlasz |
| **3. Végrehajtás** | lásd lent | `asdev-impl-improvement-from-spec/SKILL.md` | `Végrehajtás alatt` → `Végrehajtás kész` |
| **4. Lezárás** | a kapu a lezárhatóságot nézi; a kör a közös ágon zárul (nincs `main`-merge, nincs release) | `asdev-merge-and-release/SKILL.md`, csak a lezáró része | `Végrehajtás kész`; a következő kör indulhat |

**1. Specifikáció:**
- a `Vázlat` → `Specifikáció alatt` váltás;
- a 2. szakasz (mért állapot) **újramérése** a mai ágon, fájl:sor hivatkozásokkal;
- a javasolt döntések eldöntése a Felhasználóval, egyszerre egy kérdéssel, kontextussal;
- a nyitott kérdések lezárása;
- **a `-tasks.md` elkészítése** az `asdev-common.md` sablonja szerint;
- a Dokumentáció szakasz grep-méréssel.

Ebben a lépésben **csak a kör fájljait írod.**

**3. Végrehajtás:**
- a `can-implement` kapu;
- csomagonként commit, a `-tasks.md` pipálása;
- a kör tesztjei (`tests/run-framework-test.py --auto --plan <lista>`);
- a talált termékhibát javítod.

**A munka vége** (mind a négy kör `Végrehajtás kész`): a `speckit-adoption` ág beolvasztása a `main`-be és a kiadás az `asdev-merge-and-release/SKILL.md` szerint, **a Felhasználó kifejezett döntésére**, külön megerősítéssel minden kifelé ható lépés előtt.

### 4.3 Hogyan indulj, ha ezt a fájlt kaptad

1. Olvasd be: ez a fájl → `roadmap.md` → `asdev-common.md`.
2. Mérd fel, hol tartunk:
   - a mostani ág (`git branch --show-current`), és létezik-e a `speckit-adoption`;
   - kész-e a `P0` (a `git log` és a kapu-scriptek);
   - a négy lista `Állapot:` sora;
   - melyik `-tasks.md` és `-validation.md` létezik, és mi van bennük pipálva.
3. Mondd meg röviden a Felhasználónak, hol tartunk, és javasold a következő lépést. Ha a Felhasználó már megnevezte a feladatot (pl. „a B kör specifikációja”), azzal kezdj, de ha egy előfeltétel hiányzik (rossz ág, hiányzó `P0`, nem validált lista), előbb ezt mondd ki.
4. A lépés skilljének `SKILL.md`-jét olvasd be, és a 3–4. szakasz eltéréseivel kövesd.

---

## 5. Szabályok

- **A Felhasználóval magyarul beszélsz**, a kör fájljaiba is magyarul írsz, természetes magyarsággal. Tükörfordítást ne használj: a mérce, hogy a keretet nem ismerő fejlesztő a szóból érti-e.
- **Döntési kérdés előtt elmagyarázod, miről szól:** melyik fájl vagy lépés, mi a két-három út, mi a következményük. Egyszerre egy kérdés, ajánlással és egymondatos indokkal.
- **Specifikáció és validálás közben csak a kör fájljait írod** (a lista, a `-tasks.md`, a `-validation.md`, az állapot-tábla). Promptot, scriptet, doksit, telepítőt nem. Végrehajtás csak validálás után, a Felhasználó jelére indul.
- **A fókusz a használat.** Ha egy tétel a keret saját fejlesztéséről szól (egységteszt, CI, kiadás), az nem ennek a munkának a része; jelezd, és ne vedd fel.
- **A szigort nem gyengítjük.** Egy javaslat sem hagyhat ki jóváhagyást, kötelező tesztet vagy gépi kaput; a súrlódás csökkentése a kérdések alakján és számán, valamint a gépies lépések gépesítésén múlik.
- **A keret elvei érvényesek:** két nyelvi fa (`lang-parity-check.py`); új szekciónév előbb a `status-keys.json`-ba; a quick-flow-ra is igaz-e (7/o); a quick-flow mérete korlát (7/q). Ezek a meta-promptban állnak.
- **A lezárt kör fájljához nem nyúlsz.** Ha egy kör `Végrehajtás kész`, a későbbi kör hivatkozhat rá, de nem írja át.
- **Kifelé ható lépés** (push, release, issue) előtt külön megerősítés kell.

---

## 6. Háttér: honnan jön az elemzés

**Dátum:** 2026-10-11. **Forrás:** spec-kit `04437605` (2026-10-09, `specify-cli 1.1.4.dev0`), helyben: `/home/adam/tmp/flowx/spec-kit`.

A Felhasználó kérése egy tételes összevetés volt, négy kérdéssel:
- mit csinál jobban a spec-kit;
- mi van meg benne, ami az ale-spec-ből hiányzik;
- mi rossz az ale-spec-ben hozzá képest;
- miben sokkal jobb a spec-kit.

Hat ágens dolgozta fel területenként (`cmp-1` … `cmp-6`), csak olvasva, fájl:sor hivatkozással, és a hiányokat grep-pel ellenőrizték. Az egyik terület a keret saját fejlesztését vetette össze; a Felhasználó jelezte, hogy a cél a **használat** összevetése. Ezért egy hetedik ágens végigjárta a felhasználó útját tíz helyzetben (`cmp-7`), és az összesítő e köré épült. A legfontosabb leleteket utólag újramértük. A négy kör ebből készült: az összesítőből lett a roadmap, a roadmapból a négy vázlat.

**Ismert korlátok:**
- Az emberi lépések száma a promptokból és a doksi példáiból készült becslés, nem mért munkamenet.
- Néhány állítás csak a saját platformján mérhető: az `install.ps1` Windows PowerShell 5.1 alatt, a Codex hívási alakja, a stdout-kódolás Windowson.
- A sorszám-hivatkozások a 2026-10-11-i állapotra szólnak, ezért minden kör a specifikációja elején újramér.
