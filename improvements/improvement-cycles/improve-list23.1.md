# `list23.1` — A régi telepítés felismerése; felsorolások egymás alatt; a visszaküldés oka fájlban (`*-input-from-next.md`)

> **Állapot:** `Specifikáció alatt` (2026-10-13) — három téma, hét kérdés lezárva, validálásra vár
> **Branch:** `improve-list23.1`
>
> **A cél** (a Felhasználó, 2026-10-13, a `brainstorm: 01` beszélgetésből): az `ale-spec-demo` újratelepítésekor 43 keretfájl *„Ütköző fájlok — nem a keret telepítette őket”* címmel jelent meg — *„Mi ez, és mit kellene tennie a telepítőnek.”* A beszélgetés vágása: *„a nyilvántartás nélküli régi telepítést a telepítő régi telepítésnek ismerje fel, ne idegen ütközésnek.”*
>
> **2. téma** (a Felhasználó, 2026-10-13): *„ne legyenek egybefüggő szövegként felsorolások a spec-ben, plan-ben, analízis és validációs reportokban, mert olvashatatlan, ezek mindig egymás alá rendezett listaelemekből álljanak.”* A példája egy ügyfélprojekt `plan.md`-jének „Tesztelési stratégia” bekezdése: egyetlen sorban négy tesztszint, `(1) … (2) … (3) … (4) …` alakban. *„Nézd végig, hol van még ilyen, és ezeket javítsuk.”*
>
> **3. téma** (a Felhasználó, 2026-10-13): *„Amikor a plan vagy a plan-teszt visszaküld a plan-code-ba, vagy a plan visszaküld a spec-be, akkor csak annyit ír, hogy futtasd a megfelelő skillt. De sehol sincs rögzítve, honnan fogja tudni az a skill, pl. az `as-write-spec`, hogy miért lett oda visszaküldve, mi az, ami hiányzik, ami egy későbbi fázisban derült ki.”* A döntése: külön fájl, `*-input-from-next.md` néven, és *„mikor ezt beírja egy fázis, akkor erről értesítse is a usert, hogy oda beleírta … de azért tegye oda neki a példa promptot”*. Rokon jegyzete: `improvements/jegyzet.md` (*„honnan tudja a spec író, mivel kell bővíteni?”*, *„pl. to-be-corrected”*).
>
> **A sorszám:** `23.1` a Felhasználó döntése (2026-10-13) — a kör így a még specifikáció alatt álló `list24` és `list25` elé kerül. Tartalmilag nem a `list23` folytatása (az `improvement-gate.py next-number` `26`-ot adott, a `--under 23` `23.1`-et).
>
> Kiinduló pont: `main` `9e9652e`.

## 1. A kör hatóköre

**Benne van:**

- a `compute_plan` (`prompts/scripts/install-helper.py`) a nyilvántartás nélküli, de keret-alakú telepítést régi telepítésnek (`legacy=1`) jelöli (`L23.1-D1`, `L23.1-D2`);
- a régi telepítés üzenete egy figyelmeztető sort kap: a törlendő keret-mappákban a projekt saját skilljei, ágensei is állhatnak (`L23.1-D3`) — a mostani, fájllista nélküli ágon is;
- az `--uninstall` ugyanezt a jelet használja, és a régi telepítésre nem azt mondja, hogy „nincs telepítés” (`L23.1-D4`);
- T1-eset (bats + Pester, azonos azonosítóval) a régi alakú projektre és a küszöb alatti saját fájlra (`L23.1-D5`);
- **minden támogatott platformon** (`claude`, `codex`, `antigravity`, `antigravity-legacy`, `cursor`, `copilot`) az életút próbája: üres projektbe telepítés, változatlan újratelepítés, eltávolítás meglévő telepítésről, eltávolítás ott, ahol nincs telepítés, és a nyilvántartás nélküli régi telepítés — automatikusan (T1/T1′) és kézzel is, a valódi régi telepítővel (`L23.1-D6`);
- a dokumentáció mindkét nyelven (9. szakasz).

**Benne van — 2. téma (a felsorolások):**

- egy közös írási szabály: a ciklus-artefaktumokban (spec, plan, tasks, a kérdés-fájlok, a drift, az analízis-riport, a validálás riportjai, a doc-sync terv, a quick-flow artefaktumai) egy felsorolás mindig egymás alatti lista, nem egy bekezdésbe írt `(1) … (2) …` (`L23.1-D7`, `L23.1-D8`);
- egy megállító script, amelyet a fázis-záró `phase-commit.py` futtat a commit előtt a ciklus mappájának új soraira (`L23.1-D9`, `L23.1-D10`);
- a promptok azon helyei, amelyek az artefaktumnak mintát adnak, és maguk is egybeírt felsorolások (`L23.1-D11`).

**Benne van — 3. téma (a visszaküldés):**

- két új átadó fájl a ciklus mappájában: `spec-input-from-next.md` (célja a `02`) és `plan-input-from-next.md` (célja a `03a` vagy a `03b`, tételenként megnevezve) — a később kiderült hiány oka, hivatkozásokkal (`L23.1-D12`, `L23.1-D13`);
- a küldő fázis (`03a`, `03b`, `04`) a tételt beírja, a felhasználónak megmondja, hova írta, és egy bemásolható parancsot ad (`L23.1-D14`);
- a fogadó fázis a nyitott tételt nyitott bemenetnek látja (az újranyitás szabálya, RO1), újranyit, bedolgozza, lezárja, és visszaküld a küldőhöz (`L23.1-D15`);
- egy gépi őr a nyitott tételre (`analyze-gate-check.py`) és a ciklus állapotában (`cycle-status.py`) (`L23.1-D16`).

**Nincs benne:**

- automatikus átvétel vagy migrálás, hash nélküli felülírás (a brainstorm 2. alternatívája — a keret elve szerint helyben módosított fájlt hash nélkül nem írunk felül);
- a régi keret neveinek (`analyzer.md`, `as-00-init-project` …) nyilvántartása a forrásban;
- az `install.sh` / `install.ps1` üzenetei — a shell az összesítő sor `legacy` mezőjéből dönt, a listát és a figyelmeztetést a helper írja ki (mérve, 2.4).
- a projektekben már meglévő artefaktumok átírása — a script csak a commit új sorait méri (`L23.1-D10`);
- a jóváhagyott spec / plan változása az `05` lezárása után — az ott is drift marad (`drift.md`), visszaküldés nincs (`L23.1-D12`);
- az `05` javító hurkai és a quick-flow — az `05` a saját javító ágenseivel javít, a quick-flow egy kontextusban fut;
- a promptok saját, az ágensnek szóló szövegének és a `docs/` egybeírt felsorolásainak átírása (Q4: a Felhasználó csak az artefaktumokat és a mintákat kérte).

## 2. A mért állapot (2026-10-13, `main` `9e9652e`)

### 2.1 A tervező lépés ágai

- A `compute_plan` (`install-helper.py:1744`) a saját nyilvántartást (`own`) a `load_registries`-ből veszi (`:1714`). **Régi telepítés** csak akkor, ha `own is not None and not _is_current(own)` (`:1760-1763`) — vagyis van `alespec-install.json`, csak `"schema": 2` / `files` nélkül.
- Ha nyilvántartás egyáltalán nincs (`own is None`), a terv a normál ágon fut: a létező célfájl, amely egyik nyilvántartásban sincs és nem rögzített keret-út (`is_fixed_framework_path`, `:1704`), **ütköző** (`:1786-1789`).
- A keret-mappák listája: `framework_folders(platform)` (`:1738`) — `<base>/agents`, a skillek mappája (codexnél `.agents/skills`), `<base>/scripts` és a nyilvántartás.
- A nyilvántartás 2026-10-07-én jelent meg (`75e38ef`), a fájllista 2026-10-12-én (`0075888`) — a brainstorm mérése; az előtte készült telepítésnek nincs jelölője.

### 2.2 Reprodukálás a mai `main`-en

A `de10faf` (2026-10-01) telepítője egy friss git-tárolóba (scratchpad, `--sdd-mode isolated --force`), utána a mai `./install.sh` ugyanarra:

| platform | a régi telepítés fájljai | a mai terv | ütköző |
|---|---|---|---|
| `claude` | `.claude/agents` 11, `.claude/skills` 22, `.claude/scripts` 21; nincs `alespec-install.json` | `PLAN legacy=0 modified=0 conflicts=39 …` | `.claude/scripts` 21, `.claude/skills` 18 |
| `antigravity` | `.agents/agents` 11, `.agents/skills` 22, `.agents/scripts` 21; nincs `alespec-install.json` | `exit 1`, „Ütköző fájlok — nem a keret telepítette őket (39)” | `.agents/scripts` 21, `.agents/skills` 18 |

- A régi ágensek neve `as-` előtag nélküli (`analyzer.md`, `reviewer.md` …; antigravity-n `analyzer/` …) — a mai `as-*` utakkal nem ütköznek, ezért a listában nincsenek, de a telepítés után is ott maradnának.
- A régi skillek közül 4 a mai keretben nincs (`as-00-init-project`, `as-09-review-and-merge`, `as-09b-review`, `as-09c-merge`); a mai névlistából ezek sem ismerhetők fel.
- Interaktív `k` (kihagyás) válasznál a régi skillek és scriptek maradnak, a mai újak melléjük kerülnek, a nyilvántartás a régieket nem ismeri → vegyes keret (következtetés, a brainstorm mérése alapján).
- Az ütköző fájl a doksi példájában egyetlen saját fájl (`.claude/agents/as-reviewer.md`, `docs/hu/upgrade.md:30`; a `T1-085` második fele, `tests/bats/install.bats:737-743`).

### 2.3 Az eltávolítás

- `uninstall()` (`install-helper.py:2034`): `own is None` → *„Ehhez a platformhoz nincs ale-spec telepítés ebben a projektben (nincs .claude/alespec-install.json).”*, `PLAN missing=1` (`:2042-2046`); az `install.sh:678` erre „Nincs mit eltávolítani …”, `exit 1`. **Mérve** a `de10faf`-os claude-telepítésen: pontosan ez, holott 54 keretfájl áll a projektben.
- A fájllista nélküli ág (`:2047-2053`) a meglévő keret-mappákat sorolja, `legacy=1`.
- Az `uninstall()` a keret fájljait nem gyűjti: a `main()` az uninstall ágat a gyűjtés (`COLLECT`, `:2600-2626`) **előtt** zárja (`:2596-2598`). A keret-név jelhez a gyűjtésnek az eltávolítás előtt is le kell futnia.

### 2.4 A shell és az üzenetek

- `install.sh:587-590`: `legacy != 0` → *„Régi telepítés (nincs fájllista): töröld a fenti keret-mappákat, majd telepíts újra.”*, `exit 1`; `:682-685` az eltávolításé. Az `install.ps1:678`, `:783` ugyanígy. A listát mindkét shell a helper kimenetéből adja tovább (`print_plan`, `install-helper.py:1935-1943`) — **a shell nem változik**, ha a helper a nyilvántartás nélküli esetre is `legacy=1`-et ad.
- A régi telepítés mostani üzenete (`:1938-1943`) egész mappákat sorol; ezekben a projekt saját skilljei, ágensei is állhatnak — erről ma egy szó sem esik.
- A centralizált `--force`-os újratelepítés a `legacy=1`-en ma is megáll (`T1-085`, `tests/bats/install.bats:719-744`, Pester-párja `tests/pester/install.Tests.ps1:774-790`).

### 2.5 A tesztek

- Az utolsó T1-azonosító: `T1-093` (bats és Pester). A régi telepítést ma a `T1-085` (telepítés) és a `T1-087` (eltávolítás) méri, mindkettő csak a „van nyilvántartás, nincs fájllista” alakon.
- A `compute_plan`-nek nincs saját T0-esete; a `t0scripts.py:1287` csak egy telepítést hív.
- **A telepítés életútja platformonként** (a `tests/bats/install.bats` `# @case` sorai és `--uninstall` hívásai, 2026-10-13):

| eset | claude | codex | antigravity | antigravity-legacy | cursor | copilot |
|---|---|---|---|---|---|---|
| üres projektbe telepítés | `T1-001` | `T1-004` | `T1-005` | `T1-009` | `T1-006` | `T1-007` |
| változatlan újratelepítés ugyanarra a platformra | — | — | — | — | — | `T1-082`, `T1-091` (részben) |
| eltávolítás meglévő telepítésről | `T1-083`, `T1-087` | — | `T1-086` (mellékesen) | — | — | `T1-083`, `T1-091` |
| eltávolítás, ahol nincs telepítés | — | — | — | — | — | `T1-083` |
| régi telepítés, fájllista nélkül | `T1-085`, `T1-087` | — | — | — | — | — |
| régi telepítés, nyilvántartás nélkül | — | — | — | — | — | — |

  A T0 mind a 144 kombinációt üres mappába telepíti, újratelepítést és eltávolítást nem mér.

### 2.6 Egybeírt felsorolások az artefaktumokban (2. téma)

**Egy ügyfélprojekt ciklus-artefaktumain mérve** (csak olvasva; a nevét a lista szándékosan nem írja le), `grep -E` kódblokkon belül és kívül, egy sorban:

- `(1) … (2)`: 18 sor; `(a) … (b)`: 41 sor; `1) … 2)`: 4 sor;
- legalább 600 karakteres, legalább három `;`-vel tagolt sor: 58;
- az előfordulás helyei:
  - `plan.md` (a „Tesztelési stratégia” `**Szint:**` bekezdése, pre-flight lépések, a tesztfájlok adatlapjai);
  - `spec.md` (a teszt-forgatókönyvek `**Bemenet:**` / `**Elvárt eredmény:**` mezői: `(a) … (b) …`);
  - a kérdés-fájlok (`plan-questions.md`, `spec-questions.md`, `plan-input-from-prev.md`: a döntési pontok `(a) … (b) …` alakban);
  - a drift-fájlok (`plan-drift-NN.md`, `spec-drift-NN.md`: a tábla „Változás” cellái);
  - `analyze/analyze-report.md`;
  - a validálás riportjai (`test-report/validate/round-NN/code-review.md`, `test-review.md`, `validate-task.md`);
  - `imp-decision.md`, `doc-sync-plan.md`, `tasks.md` (egy-egy sor).
- A minták nagyrészt valódi egybeírt felsorolások; tévedés a kódban (`fn(a)`) és a hivatkozásban („lásd (a), (j)”) fordul elő — ezért a kódblokk és a `` `kód` `` kívül marad.

**A keretben:**

- Felsorolás-alakra **nincs szabály**. A legközelebbi közös blokk az „Artefaktum-hang” (`prompts/shared-hu/artifact-voice.md`, AV1, 28 sor) — a címzettről szól, nem a formáról; a `02`, `03a`, `03b`, `04` emeli be, az `05`, a `07`, a `08` és az ágensek nem.
- A sablonok sehol nem írják elő a `(1) …` alakot; a `03b` sablona a „Tesztelési stratégia” `**Szint:**` mezőjét szabad szövegként hagyja. Az ágens maga tömörít.
- **A minták:** a promptok maguk is így írnak — `(1) … (2)` 3 sor, `(a) … (b)` 42 sor, mindkét nyelvi fán azonos számmal. Közülük artefaktum-mintát ad például a `prompts/skills-hu/03b-write-test-plan.md:179` (a három infrastruktúra-szint egy mondatban: az ágens így írja tovább a plan-be); a többi nagyrészt az ágensnek szóló utasítás (pl. `04-write-tasks.md:267`).
- **A lezárás egy ponton fut:** a `phase-commit.py` minden író fázis commitját végzi — `02`, `03a`, `03b`, `04`, `05`, `07`, `08`, `manual-test-plan`, `quick-flow-1`/`-2`/`-impl`, `validate-quick-flow`, `synchronize-cycle`, `report-bug-*`, `small-change` (`phase-commit.py:103-123`). A commit előtti kapuk mintája: `write-scope-check.py` (`:353-364`, `exit 1` → a fájllista és `pcm_outside`), utána a `secrets-check.py` (`:371-380`). Az üzenetek a `prompts/lang/status-keys.json` `pcm_*` kulcsai.
- **A riportok egy része append-only** (`validation-report.md`, körönként egy fejezet — `prompts/shared-hu/validate-round.md:74`): a régi kör szövege nem írható át, ezért a mérés csak az új sorokra mehet.
- **A quick-flow mérete:** telepítve 439 sor (hu) és 441 sor (en), a korlát 445 — közös blokk nem fér bele, a `phase-commit.py` kapuja viszont prompt-sor nélkül is fut a quick-flow commitjain.
- Ki írja a riportokat: az `analyze-report.md`-t a `05` skill (az `as-analyzer`-nek nincs `Write`-ja); a `code-review.md`-t az `as-reviewer`, a `test-review.md`-t az `as-test-reviewer` (mindkettőnek van `Bash`-e és `Write`-ja); a `doc-sync-plan.md`-t a `08` az `as-doc-sync-planner` alapján.

### 2.7 A visszaküldés (3. téma)

**A küldő oldal csak szól — a csevegésben, fájl nélkül:**

- `03b-write-test-plan.md:661` — a spec hiányos tesztesete: *„irányítsd vissza a spec fázisba (`02`), és jelezd pontosan, mi hiányzik. A `spec.md`-t nem írod.”*
- `03b-write-test-plan.md:667`, `:677` — a kód-tervből hiányzó koordináta, parancs, termelő-kód-változás: *„`Knn` kérdés vagy visszairányítás a `/as-write-code-plan`-ra”*.
- `03b-write-test-plan.md:121`, `:133` — a kód-terv kapuja (`analyze-gate-check.py --plan-code-only`) `exit 1`: a `must_fix` tételek felsorolása, vissza a `/as-write-code-plan`-ra (a kapu megismételhető, a tételei a `03a`-ban is előállnak).
- `03a-write-code-plan.md:60`, `:70` — a spec hiánya: *„vissza a 02 fázisba”*.
- `04-write-tasks.md:282-283` — a plan alulspecifikált: *„Állítsd a `plan.md` státuszát vissza `<status:draft>`-ra, jelezd pontosan mi az alulspecifikált lépés”* — a `04` itt a másik fázis artefaktumába ír (az IP7 szelleme ellen).
- `write-boundary.md:32-33` — a `03b` / `04` kérdése, „visszanyissátok-e a `03a`-t”.

**A fogadó oldal ma megáll:**

- A `reopen-on-input.md` (RO1, `:22-30`) háromféle nyitott bemenetre nyit újra: hibajegy, validálási hibaleírás (csak a `06`), újra lezárt előző dokumentum. A visszaküldés nincs köztük.
- Ha a `02` lezárt (`<status:ready_for_plan>`) spec-re fut újra, és nincs ilyen bemenet, a fázis „mai megállási szabálya” érvényes: a dokumentum kész (`reopen-on-input.md:10`). A `/as-write-spec` tehát nem tudja, mit kell bővíteni, hacsak a felhasználó fejből le nem írja.
- A `03b` újranyitása a `04`-ből ugyanígy: csak a `plan.md` `draft`-ja jelzi, hogy baj van, az ok nem.

**A meglévő csatornák:**

- `input-from-prev.md` (IP1–IP8, `prompts/shared-hu/input-from-prev.md`): csak előre visz („tudom, de nem ide tartozik”); egy nyitott tétel nem blokkol (IP2); az önjavító hurkok figyelmen kívül hagyják (IP6); a fogyasztó fázis zárásakor minden tétel beépül vagy indokkal elvetett. A tétel-formátum: `prompts/lang/{hu,en}/input-from-prev.md`.
- A nyitott tételt ma a `validate-gate-check.py` (a `validate-input-from-prev.md`-re) és az `as-analyzer` (lefedettségi hiányként, `as-analyzer.md:13`, `:145`) látja; az `analyze-gate-check.py`-ban ilyen ellenőrzés nincs.
- A `cycle-status.py` a hibajegyeket és a felfüggesztést mutatja (`:650-670`), a visszaküldést nem.
- A skillek argumentuma (`prompts/lang/hu/argument-hints.json:4-6`): `as-write-code-plan` és `as-write-test-plan` — `input: @specs/cycle-NN-<név>`; `as-write-spec` — `<a ciklus neve>`.
- A ciklus mappáján belül minden fázis írhat (`write-scope-check.py:28`) — a küldőnek az új fájl írása nem sért írási határt.
- A jóváhagyott dokumentum az `05` után: *„egyetlen fázis sem küldi vissza a felhasználót a spec- vagy a tervezési fázisba”* (`drift.md:13`) — a visszaküldés tehát a tervezési szakasz (`02`–`04`, az `05` lezárása előtt) ügye.
- Az azonosító: az `NX` előtag szabad (`grep`; az `LF1` foglalt — az `05` párhuzamos javító kötege, ezért a 2. téma blokkja `LS1`).

## 3. Döntések

- **`L23.1-D1` — a jel: nyilvántartás nélkül, legalább 5 keret-nevű fájl a keret-mappákban → régi telepítés.** Ha a platform saját nyilvántartása hiányzik (`own is None`), és a telepítendő keretfájlok (`new_files`) közül legalább `LEGACY_MIN_FRAMEWORK_FILES = 5` már létezik a projektben, egyik másik nyilvántartás sem ismeri, és a `framework_folders(platform)` valamelyik mappájában áll (`agents`, skillek, `scripts`), a terv `legacy=True`, a `legacy_folders` a létező keret-mappák. Küszöb alatt marad a mostani ütközés-ág. *(Q1; mérve: a régi telepítés 39, a doksi saját-fájl példája 1.)*
- **`L23.1-D2` — egy közös segédfüggvény.** A számolás egy helyen áll (pl. `unregistered_framework_files(dest, platform, new_files, others)`), a `compute_plan` és az `uninstall` is ezt hívja; a küszöb egy nevesített állandó a helper elején, indokló megjegyzéssel.
- **`L23.1-D3` — a törlendő: az egész keret-mappák, és egy figyelmeztető sor.** A régi telepítés üzenete (telepítésnél és eltávolításnál, mindkét régi ágon) a mappák után kiírja: *„Ha ezekben a mappákban a projekt saját skilljei vagy ágensei is állnak, előbb mentsd ki őket.”* A pontos fájllista nem elég, mert a régi ágensek és a megszűnt skillek nevét a mai keret nem ismeri (2.2). *(Q2)*
- **`L23.1-D4` — az eltávolítás ugyanezzel a jellel.** Nyilvántartás nélkül az `--uninstall` is lefuttatja a gyűjtést (írás nélkül — a `COLLECT` alatt a `write_tracked` nem ír, `install-helper.py:1676-1686`), és a `L23.1-D1` jelére `PLAN missing=0 legacy=1` (a mappákkal és a figyelmeztetéssel); a jel nélkül marad a `missing=1`. A végrehajtásnak mérnie kell, hogy a gyűjtés a projekt egyetlen fájlját sem írja (`E3`). *(Q3)*
- **`L23.1-D5` — a tesztek.** Új T1-eset `T1-094` (bats + Pester, azonos azonosítóval, `# @case` sorral): (a) egy nyilvántartás nélküli, keret-alakú projekt (a mai telepítés után a nyilvántartás törölve, és 5+ keretfájl a helyén) → telepítés `exit 1` a régi telepítés üzenetével és a figyelmeztetéssel, semmit nem ír; (b) ugyanez `--uninstall`-lal → `legacy`, semmit nem töröl; (c) egy-négy saját, keret-nevű fájl nyilvántartás nélkül → a mostani ütközés-ág. A `T1-085` és a `T1-087` elvárt kimenete a figyelmeztető sorral bővül.
- **`L23.1-D6` — az életút minden támogatott platformon** (a Felhasználó kérése, 2026-10-13: *„az összes támogatott platformra kipróbáld a zöld mezős, üres telepítést, az újratelepítést és az uninstall-t is létező és nem létező telepítésre”*). A hat platform (`claude`, `codex`, `antigravity`, `antigravity-legacy` `--force`-szal, `cursor`, `copilot`) mindegyikén, platformonként külön, friss git-tárolóban, öt lépés:
  1. **üres projektbe telepítés** → `exit 0`, a nyilvántartás `"schema": 2` fájllistával, az `alespec-version.py --verify` `exit 0`;
  2. **változatlan újratelepítés** (nem interaktív, `--force` nélkül) → `exit 0`, kérdés, módosított és ütköző fájl nélkül, a projekt fájljainak `sha256`-a és a nyilvántartás `files` mezője változatlan;
  3. **eltávolítás meglévő telepítésről** → `exit 0`, a fájllista minden fájlja és a nyilvántartás eltűnt, a projekt fájljai (`specs/`, `.alespec-*` saját fájljai) megmaradtak;
  4. **eltávolítás, ahol nincs telepítés** (a 3. után, és egy érintetlen üres projektben is) → `exit 1`, „Nincs mit eltávolítani”, semmit nem ír;
  5. **régi telepítés nyilvántartás nélkül** (az 1. lépés telepítése, a nyilvántartás törölve) → a telepítés és az eltávolítás is `legacy`, a figyelmeztető sorral, semmit nem ír és nem töröl (`L23.1-D1`, `L23.1-D4`).

  **Automatikusan:** egy új, platformonként ciklusban futó T1-eset, `T1-095` (bats + Pester, azonos azonosítóval, `# @case T1-095 switches=--uninstall,--force platforms=claude,codex,antigravity,antigravity-legacy,cursor,copilot`). **Kézzel is** (`E7`): a valódi régi telepítővel (`de10faf`) a scratchpadben az öt akkori platformon (`antigravity-legacy` akkor még nem volt), majd a mai telepítő telepítése, újratelepítése és eltávolítása — az eredmény platformonként egy sor a Naplóba.

- **`L23.1-D7` — a szabály (2. téma).** A ciklus-artefaktumokban egy felsorolás — két vagy több egyenrangú tétel, lépés, eset, alternatíva — **mindig egymás alatti lista**: számozott (`1.`), ha a sorrend számít, különben `-`. Egy bekezdésbe írt `(1) … (2) …`, `(a) … (b) …`, `1) … 2) …` nem áll. A bevezető mondat maradhat („**Szint:** négy szint:”), a tételek alatta, egy szinttel beljebb. **Táblacellában**, ahol lista nem állhat, a tételeket `<br>` választja el, egy tétel egy sor; ha a cella így is hosszú, a részlet a tábla alá kerül, a cellában hivatkozással. *(Q4)*
- **`L23.1-D8` — a szabály helye: egy új közös blokk.** `prompts/shared-{hu,en}/list-format.md` (`LS1`, néhány sor, egy ❌ / ✅ példával — a ✅ a Felhasználó példájának egymás alatti alakja, ügyfél-név nélkül). Beemeli minden skill és ágens, amely a ciklus mappájába markdownt ír: `02`, `03a`, `03b`, `04`, `05`, `07` (a `validate-round.md`-n át), `08`, `manual-test-plan`, `report-bug`, `synchronize-cycle`, `small-change`, `validate-quick-flow`, és az `as-reviewer`, `as-test-reviewer`, `as-doc-sync-planner`, `as-spec-fixer`, `as-plan-fixer`, `as-tasks-fixer`. A végleges lista a végrehajtáskor `grep`-pel mérve (a `phase-commit.py` hívói + a riportot író ágensek). **A quick-flow nem kap blokkot** (a 445 soros korlát, 2.6) — rajta a `L23.1-D9` kapuja és annak üzenete dolgozik.
- **`L23.1-D9` — a mérés: egy megállító script.** Új `prompts/scripts/list-format-check.py <fájl>… [--lines <fájl>:<tól>-<ig>…]`: jelzi azt a sort, amelyben kódblokkon és `` `kód` ``-on kívül ugyanabból a sorozatból legalább két egymást követő jelölő áll — `(1)` `(2)`, `(a)` `(b)`, `1)` `2)` (a cellákat is, `|`-tól `|`-ig). Kimenet: `fájl:sor: <részlet>`, `exit 1` találatnál, `exit 0` tisztán, `exit 2` hibánál. A teendő a kimenetben: a sor egymás alatti listává bontása (`LS1`). *(Q5)*
- **`L23.1-D10` — a kapu helye: a `phase-commit.py`, csak az új sorokra.** A `write-scope-check` után, a `secrets-check` előtt egy új lépés: a commitba kerülő, a ciklus mappájában álló `.md` fájlok **hozzáadott sorai** (`git diff` a `HEAD`-hez, a munkafa és az új fájlok is) mennek a scriptbe. Találatnál `exit 1`, commit nélkül, a sorokkal és egy új `pcm_list_format` üzenettel (`status-keys.json`, hu + en): *a jelölt sorokat bontsd egymás alatti listává, és hívd újra*. Így a régi artefaktum és a riport append-only régi része nem állít meg, a quick-flow commitja is mérve van, és a skill a mostani `pcm_outside` mintáját követi. A `NEEDED_SCRIPTS` (`phase-commit.py:126`) bővül.
- **`L23.1-D11` — a minták átírása.** A promptok egybeírt felsorolásai közül (`(1) … (2)` 3, `(a) … (b)` 42 sor fánként) azok, amelyek **artefaktumba kerülő szöveget mintáznak** — sablon-blokk, példa-sor, vagy olyan utasítás, amelynek tételei egy az egyben az artefaktumba kerülnek (pl. `03b-write-test-plan.md:179`) —, egymás alatti listára írva, mindkét nyelven. Az ágensnek szóló utasítás-szöveg marad. A besorolás soronként a végrehajtás Naplójába kerül (mi lett átírva, mi maradt és miért).

- **`L23.1-D12` — a csatorna: két új fájl (3. téma).** `spec-input-from-next.md` — írja a `03a` és a `03b`, fogyasztja a `02`; `plan-input-from-next.md` — írja a `03b` (a kód-félnek) és a `04` (bármelyik félnek), fogyasztja a `03a` vagy a `03b`, a tétel `célfázis` mezője szerint. Csak a tervezési szakaszban (az `05` lezárásáig); utána drift. Csak tétellel jön létre (az IP4 mintájára). A tétel nem törlődik: lezáráskor `[x]` + `→ beépítve: <hova>` / `→ elvetve: <miért>`. *(Q6, Q7)*
- **`L23.1-D13` — a tétel alakja és a szabály helye.** Új közös blokk: `prompts/shared-{hu,en}/input-from-next.md` (`NX1`–`NX5`); a tétel-formátum `prompts/lang/{hu,en}/input-from-next.md` (az `input-from-prev` mintájára, `INCLUDE:lang/…#…`). A tétel (a 2. téma szerint egymás alatti listával):

  ```md
  - [ ] N01 — forrás: 03b (teszt-terv), 2026-10-13 · célfázis: 02
    - **Mi hiányzik:**
      - a `DoD-07`-hez nincs teszteset a spec-ben;
      - a `TS-12` elvárt eredménye nem eldönthető („sikeresen lefut”).
    - **Hivatkozások:** `DoD-07`, `TS-12`
    - **Mire vár a küldő:** a két teszteset a `spec.md` „Teszt specifikáció” szakaszában, konkrét elvárt értékkel.
  ```

  Beemeli: `02`, `03a`, `03b`, `04` (a meglévő `input-from-prev` marker mellett).
- **`L23.1-D14` — a küldő: beír, szól, parancsot ad, megáll.** A `03a` (→ `02`), a `03b` (→ `02`, → `03a`) és a `04` (→ `03a` / `03b`) a mostani „irányítsd vissza … jelezd” helyein (2.7): (1) beírja a tételt a célfájlba, (2) a felhasználónak megmondja, melyik fájlba, melyik azonosítóval írta, és miért, (3) egy **bemásolható parancsot** ad, pl. `/as-write-spec input: @specs/cycle-NN-<név>/spec-input-from-next.md`, illetve `/as-write-code-plan input: @specs/cycle-NN-<név>/plan-input-from-next.md`, (4) megáll; a saját dokumentuma marad, ahol volt. **A másik fázis artefaktumához nem nyúl:** a `04` a `plan.md` státuszát nem írja át (`04-write-tasks.md:282-283` erre módosul). A tételt a küldő nem commitolja külön: a munkafában marad, és a fogadó fázis-záró commitja viszi (a `phase-commit.py` a ciklus mappáját adja hozzá). Ha a `02` argumentuma az `input: @…` alakot ma nem fogadja (`argument-hints.json:4`), a hint és a `02` belépője ezzel bővül — a végrehajtáskor mérve. A kód-terv kapujának bukása (`03b:121`, `:133`) a kapu kimenetét írja a tételbe, mert a `03a` újrafuttatásakor a lezárt kód-tervet a kapu nélkül nem nyitná újra.
- **`L23.1-D15` — a fogadó: újranyit, bedolgoz, zár, visszaküld.** A `reopen-on-input.md` RO1 negyedik bemenete: **visszaküldött tétel** — nyitott `[ ]` tétel a fázis `*-input-from-next.md`-jében, a `plan-input-from-next.md`-nél a saját `célfázis`-ával. A `02`, a `03a` és a `03b` erre az RO3 szerint újranyit (a tábla meglévő sorai), bedolgozza, és a lezáró commitban `[x]`-re zárja (`→ beépítve` / `→ elvetve`, az elvetés indokkal és a felhasználó jóváhagyásával). A záró üzenete megnevezi a küldőt, és annak a parancsát adja a következő lépésként (a tétel `forrás` mezőjéből). Ha a fogadó maga is hiányt talál egy korábbi fázisban (pl. a `03a` a spec-ben), ugyanígy továbbküld. A küldő újrafuttatáskor a belépőjén megnézi a saját nyitott tételeit: ha van még nyitott, újra megadja a parancsot, és megáll.
- **`L23.1-D16` — a gépi őr.** (1) Az `analyze-gate-check.py` új ellenőrzése (`NX1`): nyitott tétel a `spec-input-from-next.md`-ben vagy a `plan-input-from-next.md`-ben → `must_fix`, `célfázis` = a tétel célfázisa; a `04` belépője (a terv-kapu módja) és az `05` is látja. (2) A `cycle-status.py` a nyitott visszaküldött tételt kiírja (a hibajegyek mintájára): célfázis, azonosító, és a parancs. A `T0/scripts/analyze-gate-check/*` és a `cycle-status` esetei bővülnek.

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| Q1 | Nyilvántartás nélkül miből ismerje fel a telepítő a régi keret-telepítést? (küszöb ≥ 5 / bármely script-egyezés / minden ütközés) | lezárva (2026-10-13) | küszöb: legalább 5 ütköző fájl a keret-mappákban | `L23.1-D1` |
| Q2 | A felismert régi telepítésnél mit soroljon fel törlendőként? (mappák + figyelmeztetés / pontos fájllista / mappák figyelmeztetés nélkül) | lezárva (2026-10-13) | a mappák, és egy figyelmeztető sor a saját skillekről, ágensekről | `L23.1-D3` |
| Q3 | Az `--uninstall` is ismerje fel? (igen, ugyanazzal a jellel / külön körben) | lezárva (2026-10-13) | igen, ugyanazzal a jellel | `L23.1-D4` |
| Q4 | Hova terjedjen ki a „felsorolás mindig egymás alatti lista” szabály? (artefaktumok + a minták / csak az artefaktumok / minden, a doksi is) | lezárva (2026-10-13) | az artefaktumok és a promptok artefaktum-mintái | `L23.1-D7`, `L23.1-D8`, `L23.1-D11` |
| Q5 | Legyen-e gépi ellenőrzés? (script, megállító / script, csak figyelmeztet / csak szöveges szabály) | lezárva (2026-10-13) | script, megállító | `L23.1-D9`, `L23.1-D10` |
| Q6 | Hol rögzül, miért küld vissza egy későbbi fázis egy korábbiba? (külön fájl + RO1 / az `input-from-prev`-be / csak egy teljes prompt) | lezárva (2026-10-13) | külön fájl, a fogadó RO1-bemenete; a küldő a felhasználónak is szól, példa-paranccsal | `L23.1-D12`, `L23.1-D14`, `L23.1-D15` |
| Q7 | Mi legyen a fájl neve? (`…-input-from-next.md` / `…-rework.md` / `…-to-be-corrected.md`) | lezárva (2026-10-13) | `spec-input-from-next.md`, `plan-input-from-next.md` | `L23.1-D12` |

## 5. Végrehajtási csomagok

- **`P1` — a helper** (`L23.1-D1`, `L23.1-D2`, `L23.1-D3`, `L23.1-D4`): `prompts/scripts/install-helper.py` — az állandó és a segédfüggvény; a `compute_plan` új ága; a `print_plan` és az `uninstall` figyelmeztető sora; a `main()`-ben nyilvántartás nélküli eltávolításnál a gyűjtés az `uninstall()` előtt, és a gyűjtött lista átadása. A modul elején álló docstring / a `compute_plan` docstringje a jellel bővül.
- **`P2` — a tesztek** (`L23.1-D5`, `L23.1-D6`): `tests/bats/install.bats` (`T1-094`, `T1-095`, a `T1-085` és a `T1-087` elvárt kimenete), `tests/pester/install.Tests.ps1` (ugyanez); utána a kézi próba (`E7`) a scratchpadben, az eredmény a Naplóba.
- **`P3` — a script és a kapu** (`L23.1-D9`, `L23.1-D10`): `prompts/scripts/list-format-check.py` (új); `prompts/scripts/phase-commit.py` (az új lépés, a `NEEDED_SCRIPTS`, a modul-docstring „Sorrend” listája); `prompts/lang/status-keys.json` (`pcm_list_format`, hu + en); `tests/lib/t0scripts.py` — `T0/scripts/list-format-check/*` (a három jelölő-sorozat; kódblokk, `` `kód` ``, táblacella; egy tétel nem találat; `exit 2`) és `T0/scripts/phase-commit/list-format` (egy új egybeírt sor megállít, egy régi nem; a javítás után a commit átmegy); a `REQUIRED_SCRIPT_CASES` bővül a `list-format-check`-kel.
- **`P4` — a szabály** (`L23.1-D7`, `L23.1-D8`): `prompts/shared-{hu,en}/list-format.md` (új); az `INCLUDE:shared/list-format.md` marker a `L23.1-D8` íróiban, mindkét nyelvi fán; ha egy ágens beemeli, a `called_by`/szerződés nem változik (csak írási szabály).
- **`P5` — a minták** (`L23.1-D11`): a `03b-write-test-plan.md:179` és a mérés szerint a többi artefaktum-minta, `-hu` és `-en`; a besorolás a Naplóba.
- **`P6` — a visszaküldés: a szabály és a fázisok** (`L23.1-D12`–`D15`): `prompts/shared-{hu,en}/input-from-next.md` (új, `NX1`–`NX5`); `prompts/lang/{hu,en}/input-from-next.md` (új, a tétel-formátum); `prompts/shared-{hu,en}/reopen-on-input.md` (RO1 negyedik bemenete, RO3 a zárásról és a visszaküldésről); `prompts/skills-{hu,en}/02-write-spec.md`, `03a-write-code-plan.md`, `03b-write-test-plan.md`, `04-write-tasks.md` (a marker; a 2.7 helyein a küldés és a felhasználó értesítése a paranccsal; a `04` nem írja a `plan.md` státuszát); `prompts/shared-{hu,en}/write-boundary.md` (`:32-33`); szükség szerint `prompts/lang/{hu,en}/argument-hints.json` (a `02` `input: @…` alakja); `prompts/shared-{hu,en}/input-from-prev.md` egy mondata (a két csatorna határa: előre vs. vissza).
- **`P7` — a visszaküldés gépi őre** (`L23.1-D16`): `prompts/scripts/analyze-gate-check.py` (`NX1`), `prompts/scripts/cycle-status.py`, `prompts/lang/status-keys.json` (az új üzenetek, hu + en); `tests/lib/t0scripts.py` (az esetek).
- **`P8` — a dokumentáció** (9. szakasz): mindhárom téma, mindkét nyelven, a P1, a P3–P4 és a P6–P7 viselkedése szerint.
- **`P9` — a kör zárása:** a keret-teszt a kör tervével (6.1), a Napló, a záró söprés, `Végrehajtás kész`.

## 6. Elfogadási próbák

- **`E1`** — a `de10faf`-os telepítésre (scratchpad, claude és antigravity) a mai `install-helper.py … --plan` összesítője `legacy=1 … conflicts=0`, a kimenet a meglévő keret-mappákat és a figyelmeztető sort sorolja; az `install.sh` `exit 1` a „Régi telepítés …” üzenettel.
- **`E2`** — egy friss projektben, nyilvántartás nélkül, egyetlen saját `.claude/agents/as-reviewer.md` mellett a terv `legacy=0 conflicts=1` (a küszöb alatt a mostani ág; a `T1-085` második fele zöld marad).
- **`E3`** — az `--uninstall` a `de10faf`-os telepítésen `legacy=1`-et ad, nem `missing=1`-et; a projekt fájljainak `sha256`-a a futás előtt és után azonos (a gyűjtés nem ír).
- **`E4`** — egy üres projektben az `--uninstall` továbbra is „Nincs mit eltávolítani” (`missing=1`).
- **`E5`** — `T1-094`, `T1-085`, `T1-087` zöld a bats-ban és a Pesterben; a `T0/completeness` zöld (az új eset a `# @case` sorral fedett).
- **`E7`** — az életút minden platformon (`L23.1-D6`): a `T1-095` zöld a bats-ban és a Pesterben mind a hat platformon, mind az öt lépéssel; a kézi próba a `de10faf`-os telepítésre az öt akkori platformon (`claude`, `codex`, `antigravity`, `cursor`, `copilot`): a mai telepítés `legacy`-vel megáll, a keret-mappák törlése után üresként települ, a változatlan újratelepítés csendes, az eltávolítás után nem marad keretfájl, a második eltávolítás „Nincs mit eltávolítani”. Platformonként egy Napló-sor a mért kilépő kódokkal.
- **`E8`** — a `list-format-check.py` a 2.6 példa-sorára (egy sorban `(1) … (4)`) `exit 1`-et ad a sor számával; ugyanennek egymás alatti alakjára, egy kódblokkba tett `(1) … (2)`-re és egy `` `f(a)` `` / `(b)`-t nem tartalmazó sorra `exit 0`; táblacellában az egybeírt `(a) … (b)` találat, a `<br>`-rel tagolt nem.
- **`E9`** — egy scratch-ciklusban a `phase-commit.py --phase 02`: egy új egybeírt sor a `spec.md`-ben → `exit 1`, commit nélkül, a `pcm_list_format` üzenettel; a sor bontása után → commit. Egy előző commitban már meglévő egybeírt sor nem állít meg.
- **`E10`** — a `list-format.md` blokk a `L23.1-D8` minden írójának telepített változatában benne van (claude, hu + en; `grep -l "LS1"`); a telepített `as-quick-flow` mindkét nyelven legfeljebb 445 sor.
- **`E11`** — a minták: a `03b-write-test-plan.md:179` mindkét nyelven egymás alatti lista; a `(1) … (2)` / `(a) … (b)` találatok minden maradó sora a Naplóban, indokkal.
- **`E12`** — egy scratch-ciklusban (a `03b` a `DoD-07` hiányán): a `spec-input-from-next.md` létrejön egy `N01` tétellel, a `03b` záró üzenete megnevezi a fájlt, az azonosítót, és a `/as-write-spec input: @specs/cycle-NN-<név>/spec-input-from-next.md` parancsot adja; a `spec.md` és a `plan.md` nem változik. (Prompt-szintű próba: a `03b` szövegének és a parancs alakjának mérése `grep`-pel; viselkedési futás csak kérésre — 6.1.)
- **`E13`** — az `analyze-gate-check.py` egy nyitott `N01`-re `exit 1`, `NX1`, `célfázis: 02`; lezárt (`[x] … → beépítve: …`) tételre nincs `NX1`. A `cycle-status.py` kiírja a nyitott tételt a paranccsal. (T0-esetek.)
- **`E14`** — a `reopen-on-input.md` RO1 négy bemenetet sorol, mindkét nyelven; a `04-write-tasks.md`-ben nem áll, hogy a `plan.md` státuszát a `04` írja; a `02`, `03a`, `03b`, `04` telepített változatában benne van az `NX1` blokk (claude, hu + en).
- **`E6`** — a záró söprés: `grep -rn "nincs \`\"schema\": 2\`)\|no \`\"schema\": 2\`)" docs/` — a régi telepítés meghatározása mindenütt a nyilvántartás nélküli esetet is említi; a kötelező ellenőrzések (`lang-parity-check.py` + `--strict`, `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check`) zöldek.

### 6.1 Tesztelés

A kör a telepítő segédjét (`install-helper.py`) és a T1 tesztkészletet változtatja, prompt és skill nem változik. A futtató a helper miatt a **teljes mátrixot** számolja („a telepítő magja”); szűkebb terv nem adható, a bővebb fut. A kör viselkedését viszont a T0 (a 144 telepítés referencia-jegyzéke — a kiírt fájlok nem változnak, `--accept` nem kell) és a T1/T1′ (`T1-085`, `T1-087`, `T1-094`, és a hat platform életútja: `T1-095`, bats és Pester) bizonyítja. A `T1-095` platformonként öt-hat telepítő-hívás, összesen ~35 — a T1 és a T1′ ideje néhány tíz másodperccel nő, LLM-hívás nélkül. A T2–T3 a skillek betöltését és viselkedését méri, ehhez a kör nem nyúl: a helper csak a terv és az eltávolítás ágában változik, a kiírt fájlok tartalmában nem.

**A 2. téma** sok skillbe és ágensbe emel be egy közös blokkot, és a `phase-commit.py`-t minden fázis hívja — a számolt hatókör ettől is a teljes mátrix. A kapu viselkedését a T0 script-esetei (`list-format-check`, `phase-commit/list-format`) determinisztikusan mérik; a blokk telepített jelenlétét és a quick-flow méretét a T0 (a referencia-jegyzék: a telepített skillek változnak → `--type smoke --level 0 --accept`, az `accept.md` a Naplóba) és az `E10`. A kiinduló állapotokat nem kell frissíteni: a kapu csak az új sorokat méri, az állapotok meglévő artefaktumai nem állítanak meg (`refresh_states: []`).

**A 3. téma** négy tervezési skillt, két közös blokkot és két scriptet változtat. A gépi részt (`NX1`, a `cycle-status` kiírása) a T0 script-esetei mérik; a skillek szövegét az `E12`, `E14` `grep`-mérése. A visszaküldés valódi viselkedését (egy `03b` futás, amely beír és parancsot ad; egy `02` újranyitás) csak T3 mérné — ez LLM-hívás, ezért **csak a Felhasználó kérésére**, szűken (`claude`, egy nyelvpár, a `03b` és a `02` egy-egy esete). A kiinduló állapotokat nem kell frissíteni: új fájl csak visszaküldéskor keletkezik, a meglévő állapotok szerkezete nem változik.

**A záró teszt ezért token nélküli** (a Felhasználó állandó szabálya, a `list23` zárásával egyezően): `python3 tests/run-framework-test.py --type full --level 0 --level 1 --level 1p` (T0 + T1 + T1′, ~6 perc, LLM-hívás nélkül). Ez `dev` futás, a `can-merge` zöld `--auto` futást kér — **a beolvasztáskor ezt a feltételt a Felhasználó oldja fel**, a Naplóban rögzítve. A teljes `--auto` (T2/T3-mal) csak a Felhasználó kifejezett kérésére fut.

```framework-test
type: auto
paths:
  - prompts/scripts/install-helper.py
  - prompts/scripts/list-format-check.py
  - prompts/scripts/analyze-gate-check.py
  - prompts/scripts/cycle-status.py
  - prompts/shared-hu/input-from-next.md
  - prompts/shared-en/input-from-next.md
  - prompts/shared-hu/reopen-on-input.md
  - prompts/shared-en/reopen-on-input.md
  - prompts/shared-hu/write-boundary.md
  - prompts/shared-en/write-boundary.md
  - prompts/shared-hu/input-from-prev.md
  - prompts/shared-en/input-from-prev.md
  - prompts/lang/
  - prompts/scripts/phase-commit.py
  - prompts/shared-hu/list-format.md
  - prompts/shared-en/list-format.md
  - prompts/shared-hu/validate-round.md
  - prompts/shared-en/validate-round.md
  - prompts/skills-hu/
  - prompts/skills-en/
  - prompts/agents-hu/
  - prompts/agents-en/
  - tests/lib/t0scripts.py
  - tests/bats/install.bats
  - tests/pester/install.Tests.ps1
  - docs/hu/installation.md
  - docs/en/installation.md
  - docs/hu/upgrade.md
  - docs/en/upgrade.md
  - docs/hu/centralized-ci.md
  - docs/en/centralized-ci.md
  - docs/hu/quality-gates.md
  - docs/en/quality-gates.md
  - docs/hu/skills-and-agents.md
  - docs/en/skills-and-agents.md
  - docs/hu/full-flow.md
  - docs/en/full-flow.md
  - docs/hu/cycle-artifacts.md
  - docs/en/cycle-artifacts.md
  - docs/hu/troubleshooting.md
  - docs/en/troubleshooting.md
  - ale-spec-directory-structure.md
  - improvements/framework-development.md
  - improvements/meta-improve-prompts.md
extra: []
skip_exemptions: []
refresh_states: []
```

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list23.1.md` kimenete (2026-10-13, a felvételkor):

```
a futtató számolta hatókör: teljes mátrix (T0–T3 minden skillre, minden platformon, a négy nyelvpáron)
a terv hatóköre: T0; T1; T1′
a terv szűkebb a számoltnál → a bővebb fut
esetek: 1138; becsült idő: 38.0 perc
okok: prompts/scripts/install-helper.py: a telepítő magja → teljes mátrix;
      (a 2. témával a prompts/skills-*, shared-*, agents-* és a phase-commit.py is: teljes mátrix, 1138 eset, 37,8 perc);
      tests/bats/install.bats, tests/pester/install.Tests.ps1: T0/T1 (a „mindig” sor);
      a docs/…, ale-spec-directory-structure.md, improvements/…: dokumentáció → a „mindig” sor
```

## 7. Napló

- 2026-10-13 — felvéve a `brainstorm: 01`-ből (`improvements/brainstorm/01-regi-telepites-utkozokent.md`), a `main` `9e9652e`-ről; a sorszám a Felhasználó döntése (`23.1`). A brainstorm tényei újramérve: a `de10faf`-os telepítésre a mai telepítő claude-on és antigravity-n is `conflicts=39`, `legacy=0`; az `--uninstall` „nincs telepítés”-t mond. A felvétel előtt a `main`-re került a `list24` / `list25` tervezete és a jegyzet (`9e9652e`, a Felhasználó kérésére); a `21-bugfix` ág (`6b65b10`, `ebf86e9`) nincs beolvasztva — hat fájlban ütközik, a Felhasználó dönt róla.
- 2026-10-13 — Q1, Q2, Q3 lezárva (`L23.1-D1`, `L23.1-D3`, `L23.1-D4`).
- 2026-10-13 — **2. téma** felvéve a Felhasználó kérésére (az egybeírt felsorolások). Mérve egy ügyfélprojekt artefaktumain (2.6) és a keretben: szabály nincs, a promptok maguk is így írnak, a lezárás a `phase-commit.py`-ban egy ponton fut, a quick-flow-ban 4–6 sor hely van. Q4, Q5 lezárva → `L23.1-D7`–`D11`, `P3`–`P5`.
- 2026-10-13 — **3. téma** felvéve (a visszaküldés oka). Mérve (2.7): a küldő csak a csevegésben szól, a fogadó RO-kapuja lezárt dokumentumon megáll, a `04` a `plan.md` státuszát írja. Q6 (külön fájl), Q7 (`*-input-from-next.md`) lezárva; a Felhasználó kérése: a küldő a felhasználónak is szóljon, példa-paranccsal → `L23.1-D12`–`D16`, `P6`–`P7`. Az `LF1` azonosító foglaltnak bizonyult (az `05` párhuzamos javító kötege) → a 2. téma blokkja `LS1`.
- 2026-10-13 — a Felhasználó kérése: minden támogatott platformon üres telepítés, újratelepítés, eltávolítás meglévő és nem létező telepítésre. Mérve a mai lefedettség (2.5): a változatlan újratelepítés csak copiloton, az eltávolítás codexen, cursoron és `antigravity-legacy`-n egyáltalán nincs; → `L23.1-D6`, `T1-095`, `E7`.

## 8. Végrehajtási utasítás

1. Csak validálás után (`/asdev-validate-improvement improve-list23.1`) és a Felhasználó jelére.
2. Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8` → `P9`; csomagonként egy commit (`feat|fix|docs: improve-list23.1 Pk — …`), a `-tasks.md` pipája ugyanabban.
3. Minden commit előtt a `framework-development.md` 1. szakaszának kötelező ellenőrzései; a `P1` után az `E1`–`E4`, a `P2` után az `E7` kézi része a scratchpadben (a `de10faf`-os telepítéshez: `git worktree add --detach <scratch>/old de10faf`).
4. Ha a gyűjtés az `--uninstall` előtt a projektbe írna (`E3` piros), állj meg, és kérdezz — az `L23.1-D4` ekkor nem hajtható végre írás nélkül.
5. A `P3` előtt mérd meg a `list-format-check.py` tévedéseit a promptok szövegén és a fixture állapotainak artefaktumain (`tests/states/`): ha egy jelölő-alak sok hamis találatot ad, állj meg, és kérdezz a mintáról, mielőtt a kaput élesíted.
6. A `P6` előtt mérd meg, elfogadja-e a `02` az `input: @<fájl>` argumentumot (a belépője és az `argument-hints.json`); ha nem, a `P6` bővíti.
7. A `P9`-ben: a token nélküli záró teszt (6.1: `--type full --level 0 --level 1 --level 1p`); az azonosító, a számolt és a ténylegesen futott hatókör a Naplóba; piros futással nem zárható. A teljes `--auto` csak a Felhasználó kérésére.

## 9. Dokumentáció

Mérve: `grep -rn -i "régi telepítés\|fájllista nélkül\|old installation\|without a file list\|ütköző fájl\|conflicting file\|Nincs mit eltávolítani"` a `docs/hu`, `docs/en`, a nyitólapok, az `ale-spec-directory-structure.md`, a `framework-development.md` és a meta-prompt fölött (2026-10-13).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/installation.md`, `docs/en/installation.md` | „Újratelepítés: a fájllista, a módosított és az ütköző fájlok” — a „Régi, fájllista nélküli telepítésnél” bekezdés (`:93`) | a régi telepítés két alakja: van nyilvántartás fájllista nélkül, **vagy** nincs nyilvántartás, de legalább öt keretfájl a keret-mappákban; a figyelmeztetés a saját skillekről, ágensekről | `L23.1-D1`, `L23.1-D3` |
| ugyanott | az „ütköző fájl” felsorolás-pont (`:89`) | egy félmondat: ha nyilvántartás nincs, és öt vagy több ilyen fájl áll a keret-mappákban, a telepítő régi telepítésnek veszi | `L23.1-D1` |
| `docs/hu/upgrade.md`, `docs/en/upgrade.md` | Hibaelhárítás — a „Régi telepítés (nincs fájllista) …” sor (`:31`) | ok: a nyilvántartás nélküli régi telepítés is; teendő: a saját skillek, ágensek kimentése a törlés előtt | `L23.1-D1`, `L23.1-D3` |
| ugyanott | a „Nincs mit eltávolítani” sor (`:36`) | ok pontosítva: nincs telepítés **és** nincs keret-alakú régi telepítés sem; az utóbbira a régi telepítés sora | `L23.1-D4` |
| ugyanott | „Mit szeretnél?” — az eltávolítás sora | nem változik (mérve) | — |
| `docs/hu/centralized-ci.md`, `docs/en/centralized-ci.md` | „A `--force` nem ír felül mindent” (`:372`) | a régi telepítés meghatározása (zárójel: „a nyilvántartásban nincs `"schema": 2`”) a nyilvántartás nélküli esettel bővül | `L23.1-D1` |
| `ale-spec-directory-structure.md` | az `alespec-install.json` bekezdés (`:231`) — „an old registry without a file list stops the installation” | kiegészül: a nyilvántartás nélküli, keret-alakú telepítés (öt keretfájl a keret-mappákban) is; az `--uninstall` ugyanígy | `L23.1-D1`, `L23.1-D4` |
| `improvements/framework-development.md` | 4. szakasz, az `alespec-install.json` pont (`:86`) | nem változik — a régi telepítés kezelését nem írja le (mérve) | — |
| `improvements/meta-improve-prompts.md` | a scriptek bekezdése, `install-helper.py` (`:190`) — „a fájllista nélküli régi telepítésen megáll” | egy `list23.1` jelölésű félmondat: a nyilvántartás nélküli, keret-alakú telepítés is régi (küszöb 5), az `--uninstall` ugyanígy, a figyelmeztető sor | `L23.1-D1`–`D4` |
| `README.md`, `README-HU.md` | a dokumentáció-index sora (`:301`) | nem változik — csak az `upgrade.md`-re mutat (mérve) | — |
| `docs/hu/README.md`, `docs/en/README.md` | az oldalindex sora (`:13`) | nem változik (mérve) | — |
| `docs/*/alespec-sdlc.md`, `docs/*/conventions.md` | „ütköző fájl” a párhuzamos ciklusoknál | nem érintett — más jelentés (merge-ütközés), mérve | — |

**2. téma** — mérve: `grep -rn "write-scope-check\|secrets-check\|phase-commit\|artifact-voice\|AV1\|felsorolás\|bullet"` ugyanazon a fán (2026-10-13).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/quality-gates.md`, `docs/en/quality-gates.md` | az „Írás-hatókör kapu (write-scope-check.py)” után (`:135`) | új szakasz: „Felsorolások egymás alatt (list-format-check.py)” — mit mér, mikor fut (a fázis-záró commit előtt, csak az új sorokon), mit kell tenni egy megállásnál, egy ❌ / ✅ példa | `L23.1-D7`, `L23.1-D9`, `L23.1-D10` |
| `docs/hu/full-flow.md`, `docs/en/full-flow.md` | a fázis-záró `phase-commit.py` leírása (`:189` / `:188`) | a commit előtti ellenőrzések sora a felsorolás-kapuval bővül | `L23.1-D10` |
| `docs/hu/skills-and-agents.md`, `docs/en/skills-and-agents.md` | a skillek / ágensek `shared` oszlopa (`:98` körül) | a `list-format` blokk az érintett sorokban | `L23.1-D8` |
| `docs/hu/troubleshooting.md`, `docs/en/troubleshooting.md` | „Tünet, ok, teendő” és a Szójegyzék (`:7`, `:33`) | egy sor a `pcm_list_format` megállásra; ha a kimenet `LS1`-et mutat, a Szójegyzékbe is (`DG12`) | `L23.1-D10` |
| `ale-spec-directory-structure.md` | a közös blokkok táblája (`:107`, `artifact-voice.md` mellé) | új sor: `list-format.md` (`LS1`), a beemelők listájával | `L23.1-D8` |
| ugyanott | a scriptek táblája (`:151` `phase-commit.py`, `:157` `write-scope-check.py` mellé) | új sor: `list-format-check.py`; a `phase-commit.py` sora az új lépéssel | `L23.1-D9`, `L23.1-D10` |
| `docs/*/cycle-artifacts.md` | az artefaktumok leírása | nem változik — a formát nem írja le (mérve) | — |
| `improvements/meta-improve-prompts.md` | a scriptek bekezdése (`:136-190`) és a közös blokkok táblája (`:208`) | `list-format-check.py` és `list-format.md` (`LS1`) egy-egy sora, `list23.1` jelöléssel; a `phase-commit.py` leírásában az új lépés | `L23.1-D8`–`D10` |
| `improvements/framework-development.md` | — | nem változik (a keret fejlesztési folyamatát nem érinti; mérve) | — |
| `README.md`, `README-HU.md` | — | nem változik (mérve) | — |

**3. téma** — mérve: `grep -rn "input-from-prev\|újranyit\|reopen\|vissza a 02\|back to 02"` ugyanazon a fán (2026-10-13).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/cycle-artifacts.md`, `docs/en/cycle-artifacts.md` | „Fázisok közötti átadás (`*-input-from-prev.md`)” (`:46` és a tábla `:52-60`) | új alszakasz vagy két új sor: a `spec-input-from-next.md`, `plan-input-from-next.md` — ki írja, ki fogyasztja, mikor (csak a tervezési szakaszban), a tétel alakja, a küldő parancsa; a két csatorna határa (előre / vissza) | `L23.1-D12`–`D15` |
| ugyanott | a fájl-lista (`:18-21`) | a két új fájl | `L23.1-D12` |
| `docs/hu/full-flow.md`, `docs/en/full-flow.md` | az átadás leírása (`:217`) és a tervezési fázisok visszalépése | egy bekezdés: ha egy későbbi tervezési fázis hiányt talál, beírja a célfázis `*-input-from-next.md`-jébe, és parancsot ad; a célfázis újranyit, majd visszaküld | `L23.1-D14`, `L23.1-D15` |
| `docs/hu/skills-and-agents.md`, `docs/en/skills-and-agents.md` | a `shared` oszlop (`:98`), az átadás említése (`:12`) | az `input-from-next` blokk a `02`–`04` sorában | `L23.1-D13` |
| `docs/hu/troubleshooting.md`, `docs/en/troubleshooting.md` | „Tünet, ok, teendő” (`:65` körül) és a Szójegyzék | egy sor: „a fázis azt mondja, a dokumentum kész, de egy későbbi fázis visszaküldött” → a `*-input-from-next.md` nyitott tétele és a parancs; az `NX1` a Szójegyzékbe (a kapu kimenetében látszik) | `L23.1-D15`, `L23.1-D16` |
| `docs/hu/lightweight-flow.md`, `docs/en/lightweight-flow.md` | az átadás említése (`:72`) | nem változik — a quick-flow nem kap visszaküldést (mérve) | — |
| `ale-spec-directory-structure.md` | a ciklus mappájának fájljai (`:327-330`), a közös blokkok táblája (`:95` körül), a scriptek táblája (`analyze-gate-check.py`, `cycle-status.py`) | a két új fájl; az `input-from-next.md` blokk (`NX1`–`NX5`); a két script új ága | `L23.1-D12`, `L23.1-D13`, `L23.1-D16` |
| `improvements/meta-improve-prompts.md` | a skillek táblája (`:107-108`), a közös blokkok táblája (`:219`) | az `input-from-next.md` sora; a `02`–`04` sorában a visszaküldés, `list23.1` jelöléssel | `L23.1-D12`–`D16` |
