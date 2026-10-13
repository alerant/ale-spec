# `list23.1` — A régi telepítés felismerése; felsorolások egymás alatt; a visszaküldés oka fájlban (`*-input-from-next.md`)

> **Állapot:** `Végrehajtás alatt` (2026-10-14) — P1–P6 kész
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
- A keret-mappák listája: `framework_folders(platform)` (`:1737`) — `<base>/agents`, a skillek mappája (codexnél `.agents/skills`), `<base>/scripts` és a nyilvántartás.
- A nyilvántartás 2026-10-07-én jelent meg (`75e38ef`), a fájllista 2026-10-12-én (`0075888`) — a brainstorm mérése; az előtte készült telepítésnek nincs jelölője.

### 2.2 Reprodukálás a mai `main`-en

A `de10faf` (2026-09-30) telepítője egy friss git-tárolóba (scratchpad, `--sdd-mode isolated --force`), utána a mai `./install.sh` ugyanarra:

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
- A centralizált `--force`-os újratelepítés a `legacy=1`-en ma is megáll (`T1-085`, `tests/bats/install.bats:719-744`, Pester-párja `tests/pester/install.Tests.ps1:774-796`).

### 2.5 A tesztek

- Az utolsó T1-azonosító: `T1-093` (bats és Pester). A régi telepítést ma a `T1-085` (telepítés) és a `T1-087` (eltávolítás) méri, mindkettő csak a „van nyilvántartás, nincs fájllista” alakon.
- A `compute_plan`-nek nincs saját T0-esete; a `t0scripts.py:1287` csak egy telepítést hív.
- **A telepítés életútja platformonként** (a `tests/bats/install.bats` `# @case` sorai és `--uninstall` hívásai, 2026-10-13):

| eset | claude | codex | antigravity | antigravity-legacy | cursor | copilot |
|---|---|---|---|---|---|---|
| üres projektbe telepítés | `T1-001` | `T1-004` | `T1-005` | `T1-009` | `T1-006` | `T1-007` |
| újratelepítés ugyanarra a platformra (egyik sem változatlan) | `T1-082` (változott forrással), `T1-086` (másik CI-ágenssel) | `T1-086` (az antigravity eltávolítása után) | — | — | — | `T1-091` (változott keret-értékkel) |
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
- **A kérdés-sablon maga írja elő az egybeírt alakot** (a validálás mérése): `prompts/lang/{hu,en}/questions.md:15-17` — `- [ ] K01 — …? — Miért számít: … · (a) … · (b) … · javaslat: (a), mert …`; ezt használja minden kérdés-fájl (`spec-`, `plan-`, `tasks-`, `doc-sync-questions.md`, a roadmap). Más sablon a `(1) …` alakot nem írja elő; a `03b` sablona a „Tesztelési stratégia” `**Szint:**` mezőjét szabad szövegként hagyja, ott az ágens maga tömörít.
- **A minták:** a promptok maguk is így írnak — a `skills-*`, `agents-*`, `shared-*` fákon `(1) … (2)` 3 sor, `(a) … (b)` 42 sor; a `prompts/lang/{hu,en}` fán (ahol az artefaktum-sablonok jórészt állnak, `INCLUDE:lang/…`) további `(1) … (2)` 3 és `(a) … (b)` 6 sor (pl. `lang/hu/questions.md:15-17`, `08-doc-sync.md:240`, `00-project-setup.md:420`, `:439`) — mindkét nyelvi fán azonos számmal (a validálás mérése). Közülük artefaktum-mintát ad például a `prompts/skills-hu/03b-write-test-plan.md:179` (a három infrastruktúra-szint egy mondatban: az ágens így írja tovább a plan-be); a többi nagyrészt az ágensnek szóló utasítás (pl. `04-write-tasks.md:267`).
- **A lezárás egy ponton fut:** a `phase-commit.py` minden író fázis commitját végzi — `01`, `01-repair`, `02`, `03a`, `03b`, `04`, `05`, `06`, `07`, `08`, `manual-test-plan`, `quick-flow-1`/`-2`/`-impl`, `validate-quick-flow`, `synchronize-cycle`, `report-bug-*`, `small-change` (`phase-commit.py:103-123`). A `09-merge-deploy-test` nem ezen át commitol (saját `git commit`, `09-merge-deploy-test.md:169`). A commit előtti kapuk mintája: `write-scope-check.py` (`:353-364`, `exit 1` → a fájllista és `pcm_outside`), utána a `secrets-check.py` (`:371-380`). Az üzenetek a `prompts/lang/status-keys.json` `pcm_*` kulcsai.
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

- A `reopen-on-input.md` (RO1, `:20-30`) háromféle nyitott bemenetre nyit újra: hibajegy, validálási hibaleírás (csak a `06`), újra lezárt előző dokumentum. A visszaküldés nincs köztük.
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
- **`L23.1-D3` — a törlendő: az egész keret-mappák, és egy figyelmeztető sor.** A régi telepítés üzenete (telepítésnél és eltávolításnál, mindkét régi ágon) a mappák után kiírja: *„Ha ezekben a mappákban a projekt saját skilljei vagy ágensei is állnak, előbb mentsd ki őket.”* A pontos fájllista nem elég, mert a régi ágensek és a megszűnt skillek nevét a mai keret nem ismeri (2.2). *(Q2)* **Copilot régi ágán** a mappák mellett a `.github/instructions/as-*.instructions.md` fájlok is a törlendők közé kerülnek, **név szerint** (fájlmintaként), nem az egész mappa: a `de10faf` ide tette a 22 skillt, és a Copilot magától betölti őket, de a `.github/instructions` a projekt saját instrukcióinak szokásos helye is (mérve a validáláskor: a `framework_folders("copilot")` ezt a mappát nem sorolja, `install-helper.py:1737-1741`). *(Q8)* **Közös mappa:** ha egy törlendő keret-mappa fájljait egy másik platform mai nyilvántartása is ismeri (codex és antigravity: `.agents/skills`), a `legacy_folders` ezt a mappát kihagyja, és helyette egy sort ír: *„A `.agents/skills` egy másik telepített platformé is (antigravity) — ezt ne töröld.”* A telepítő így élő, nyilvántartott telepítés törlését soha nem kéri. *(Q9)* **A törlendők listáját egy függvény adja** (a meglévő keret-mappák, a más nyilvántartásban is szereplő mappa nélkül; copilotnál a `.github/instructions/as-*.instructions.md` minta, ha van ilyen fájl — a minta sora akkor jelenik meg, ha van legalább egy `.github/instructions/as-*.instructions.md`, amelyet a meglévő `_is_framework_skill` (`install-helper.py:1077`) keretfájlnak ismer fel — a `de10faf` mind a 22 fájlja ilyen, mérve). Ezt hívja a `compute_plan` és az `uninstall` mindkét régi ága (`:2047-2053` is); a `print_plan` tartalék ága (`:1942`, `or framework_folders(platform)`) törlődik, mert elérhetetlen (a `legacy_folders` sosem üres, és a `print_plan`-nek nincs projekt-útja).
- **`L23.1-D4` — az eltávolítás ugyanezzel a jellel.** Nyilvántartás nélkül az `--uninstall` is lefuttatja a gyűjtést (írás nélkül — a `COLLECT` alatt a `write_tracked` nem ír, `install-helper.py:1676-1686`), és az `L23.1-D1` jelére `PLAN missing=0 legacy=1` (a mappákkal és a figyelmeztetéssel); a jel nélkül marad a `missing=1`. A végrehajtásnak mérnie kell, hogy a gyűjtés a projekt egyetlen fájlját sem írja (`E3`). *(Q3)*
- **`L23.1-D5` — a tesztek.** Új T1-eset `T1-094` (bats + Pester, azonos azonosítóval, `# @case` sorral): (a) egy nyilvántartás nélküli, keret-alakú projekt (a mai telepítés után a nyilvántartás törölve, és 5+ keretfájl a helyén) → telepítés `exit 1` a régi telepítés üzenetével és a figyelmeztetéssel, semmit nem ír; (b) ugyanez `--uninstall`-lal → `legacy`, semmit nem töröl; (c) egy-négy saját, keret-nevű fájl nyilvántartás nélkül → a mostani ütközés-ág. (d) egy nyilvántartás nélküli régi codex-telepítés egy mai antigravity-telepítés mellett → `legacy`, a `.agents/skills` nincs a törlendők között, a „másik platformé is” sor kiírva (`L23.1-D3`, Q9). (e) copilot nyilvántartás nélkül, legalább öt scripttel, két `as-x.instructions.md`-vel (a leírásukban `alespec`, hogy a `_is_framework_skill` felismerje) és egy saját instruction-fájllal → a `.github/instructions/as-*.instructions.md` minta a listában, a saját fájl nincs (Q8). A `T1-085` és a `T1-087` elvárt kimenete a figyelmeztető sorral bővül.
- **`L23.1-D6` — az életút minden támogatott platformon** (a Felhasználó kérése, 2026-10-13: *„az összes támogatott platformra kipróbáld a zöld mezős, üres telepítést, az újratelepítést és az uninstall-t is létező és nem létező telepítésre”*). A hat platform (`claude`, `codex`, `antigravity`, `antigravity-legacy` `--force`-szal, `cursor`, `copilot`) mindegyikén, platformonként külön, friss git-tárolóban, öt lépés:
  1. **üres projektbe telepítés** → `exit 0`, a nyilvántartás `"schema": 2` fájllistával, az `alespec-version.py --verify` `exit 0`;
  2. **változatlan újratelepítés** (nem interaktív, `--force` nélkül; az `antigravity-legacy`-n `--force`-szal, mert nélküle nem telepíthető — `T1-008` —, ott a kimenetben nem lehet felülírt módosított fájl) → `exit 0`, kérdés, módosított és ütköző fájl nélkül, a projekt fájljainak `sha256`-a és a nyilvántartás `files` mezője változatlan;
  3. **eltávolítás meglévő telepítésről** → `exit 0`, a fájllista minden fájlja és a nyilvántartás eltűnt, a projekt fájljai (`specs/`, `.alespec-*` saját fájljai) megmaradtak;
  4. **eltávolítás, ahol nincs telepítés** (a 3. után, és egy érintetlen üres projektben is) → `exit 1`, „Nincs mit eltávolítani”, semmit nem ír;
  5. **régi telepítés nyilvántartás nélkül** (az 1. lépés telepítése, a nyilvántartás törölve) → a telepítés és az eltávolítás is `legacy`, a figyelmeztető sorral, semmit nem ír és nem töröl (`L23.1-D1`, `L23.1-D4`).

  **Automatikusan:** egy új, platformonként ciklusban futó T1-eset, `T1-095` (bats + Pester, azonos azonosítóval, `# @case T1-095 switches=--uninstall,--force platforms=claude,codex,antigravity,antigravity-legacy,cursor,copilot`). **Kézzel is** (`E7`): a valódi régi telepítővel (`de10faf`) a scratchpadben az öt akkori platformon (`antigravity-legacy` akkor még nem volt), majd a mai telepítő telepítése, újratelepítése és eltávolítása — az eredmény platformonként egy sor a Naplóba.

- **`L23.1-D7` — a szabály (2. téma).** A ciklus-artefaktumokban egy felsorolás — két vagy több egyenrangú tétel, lépés, eset, alternatíva — **mindig egymás alatti lista**: számozott (`1.`), ha a sorrend számít, különben `-`. Egy bekezdésbe írt `(1) … (2) …`, `(a) … (b) …`, `1) … 2) …` nem áll. A bevezető mondat maradhat („**Szint:** négy szint:”), a tételek alatta, egy szinttel beljebb. **Táblacellában**, ahol lista nem állhat, a tételeket `<br>` választja el, egy tétel egy sor; ha a cella így is hosszú, a részlet a tábla alá kerül, a cellában hivatkozással. *(Q4)*
- **`L23.1-D8` — a szabály helye: egy új közös blokk.** `prompts/shared-{hu,en}/list-format.md` (`LS1`, néhány sor, egy ❌ / ✅ példával — a ✅ a Felhasználó példájának egymás alatti alakja, ügyfél-név nélkül). Beemeli minden skill és ágens, amely a ciklus mappájába markdownt ír: `01` (a `cycle-design-input.md`, a `spec-input-from-prev.md`), `02`, `03a`, `03b`, `04`, `05`, `06` (a `test-report/implement/`), `07` (a `validate-round.md`-n át), `08`, `09-merge-deploy-test` (a `deploy-log.md` — a kapu az ő saját `git commit`-jét nem méri, rajta csak a blokk szövege dolgozik), `manual-test-plan`, `report-bug`, `synchronize-cycle`, `small-change`, `validate-quick-flow`, és az `as-reviewer`, `as-test-reviewer`, `as-doc-sync-planner`, `as-spec-fixer`, `as-plan-fixer`, `as-tasks-fixer` (mérve: a `phase-commit.py` hívói + a riportot író ágensek, a validálás után). Ha a végrehajtáskor valamelyik mégsem ír markdownt a ciklus mappájába, kimondott indokkal a Naplóban marad ki. **A quick-flow nem kap blokkot** (a 445 soros korlát, 2.6) — rajta az `L23.1-D9` kapuja és annak üzenete dolgozik.
- **`L23.1-D9` — a mérés: egy megállító script.** Új `prompts/scripts/list-format-check.py <fájl>… [--lines <fájl>:<tól>-<ig>…]`: jelzi azt a sort, amelyben kódblokkon és `` `kód` ``-on kívül ugyanabból a sorozatból legalább két egymást követő jelölő áll — `(1)` `(2)`, `(a)` `(b)`, `1)` `2)` (a cellákat is, `|`-tól `|`-ig). Kimenet: `fájl:sor: <részlet>`, `exit 1` találatnál, `exit 0` tisztán, `exit 2` hibánál. A teendő a kimenetben: a sor egymás alatti listává bontása (`LS1`). *(Q5)*
- **`L23.1-D10` — a kapu helye: a `phase-commit.py`, csak az új sorokra.** A `write-scope-check` után, a `secrets-check` előtt egy új lépés: a commitba kerülő, a ciklus mappájában álló `.md` fájlok **hozzáadott sorai** (`git diff` a `HEAD`-hez, a munkafa és az új fájlok is) mennek a scriptbe. Találatnál `exit 1`, commit nélkül, a sorokkal és egy új `pcm_list_format` üzenettel (`status-keys.json`, hu + en): *a jelölt sorokat bontsd egymás alatti listává, és hívd újra*. Így a régi artefaktum és a riport append-only régi része nem állít meg, a quick-flow commitja is mérve van, és a skill a mostani `pcm_outside` mintáját követi. A `NEEDED_SCRIPTS` (`phase-commit.py:126`) bővül. **No-VCS projektben** a `phase-commit.py` nem commitol (`phase-commit.py:29`), ezért a kapu sem fut (nincs mihez mérni az új sorokat); ott az `LS1` blokk szövege a szabály.
- **`L23.1-D11` — a minták átírása.** A promptok egybeírt felsorolásai közül (fánként a `skills-*`, `agents-*`, `shared-*`: `(1) … (2)` 3, `(a) … (b)` 42 sor; a `lang/*`: 3 / 6 sor) azok, amelyek **artefaktumba kerülő szöveget mintáznak** — sablon-blokk, példa-sor, vagy olyan utasítás, amelynek tételei egy az egyben az artefaktumba kerülnek (pl. `03b-write-test-plan.md:179`) —, egymás alatti listára írva, mindkét nyelven. **A kérdés-sablon** (`prompts/lang/{hu,en}/questions.md:15-17`) is átíródik *(Q10)*:
  - a fejsor `- [ ] K01 — <kérdés>? — Miért számít: <egy mondat>`; lezáráskor a `→ <döntés>` és a `_(…-ből merült fel)_` a fejsor végén marad (a `[ ]` → `[x] … → jegyzet` alak, amelyet a `roadmap-merge.py:18` és a `write-scope-check.py:38-42` is ismer);
  - alatta, egy szinttel beljebb `- (a) …`, `- (b) …`, `- javaslat: (a), mert …`;
  - a javaslat sora csak a saját betűjét nevezi meg (a „mint a (b)” a D9 kapuján megállna) — ezt a sablon ki is mondja;
  - a válasz alakja („sorszám + betű”, `ok`, `mind ok`) nem változik.

  Az ágensnek szóló utasítás-szöveg marad. A besorolás soronként a végrehajtás Naplójába kerül (mi lett átírva, mi maradt és miért).

- **`L23.1-D12` — a csatorna: két új fájl (3. téma).** `spec-input-from-next.md` — írja a `03a` és a `03b`, fogyasztja a `02`; `plan-input-from-next.md` — írja a `03b` (a kód-félnek) és a `04` (bármelyik félnek), fogyasztja a `03a` vagy a `03b`, a tétel `célfázis` mezője szerint. Csak a tervezési szakaszban (az `05` lezárásáig); utána drift. Csak tétellel jön létre (az IP4 mintájára). A tétel nem törlődik: lezáráskor `[x]` + `→ beépítve: <hova>` / `→ elvetve: <miért>`. *(Q6, Q7)*
- **`L23.1-D13` — a tétel alakja és a szabály helye.** Új közös blokk: `prompts/shared-{hu,en}/input-from-next.md`, öt szabállyal:

  - **NX1** — a csatorna és a hatókör: ki írja, ki fogyasztja, csak a tervezési szakaszban (`L23.1-D12`);
  - **NX2** — a tétel alakja (lent);
  - **NX3** — a küldő: beír, szól, parancsot ad, megáll (`L23.1-D14`);
  - **NX4** — a nyitott tétel blokkol: amíg nyitott, a célfázis utáni kapu megáll — ezt méri a gépi őr, ugyanezzel a kóddal (`L23.1-D16`);
  - **NX5** — a fogadó: újranyit, bedolgoz, a zárókapu előtt lezár, visszaküld (`L23.1-D15`).

  A tétel-formátum: `prompts/lang/{hu,en}/input-from-next.md` (az `input-from-prev` mintájára, `INCLUDE:lang/…#…`). A tétel (a 2. téma szerint egymás alatti listával):

  ```md
  - [ ] N01 — forrás: 03b (teszt-terv), 2026-10-13 · célfázis: 02
    - **Mi hiányzik:**
      - a `DoD-07`-hez nincs teszteset a spec-ben;
      - a `TS-12` elvárt eredménye nem eldönthető („sikeresen lefut”).
    - **Hivatkozások:** `DoD-07`, `TS-12`
    - **Mire vár a küldő:** a két teszteset a `spec.md` „Teszt specifikáció” szakaszában, konkrét elvárt értékkel.
  ```

  Beemeli: `02`, `03a`, `03b`, `04`, a meglévő `input-from-prev` marker mellett, ugyanolyan fajtájú markerrel: a `02`, a `03a` és a `03b`-ben `INCLUDE-ON-DEMAND` (kiváltó szöveg: „egy `*-input-from-next.md` tételt írsz vagy olvasol”), a `04`-ben `INCLUDE`.
- **`L23.1-D14` — a küldő: beír, szól, parancsot ad, megáll.** A `03a` (→ `02`), a `03b` (→ `02`, → `03a`) és a `04` (→ `03a` / `03b`) a mostani „irányítsd vissza … jelezd” helyein (2.7):
  1. beírja a tételt a célfájlba;
  2. a felhasználónak megmondja, melyik fájlba (kattintható úttal), melyik azonosítóval írta, és miért;
  3. egy **bemásolható parancsot** ad, a fogadó **mai argumentum-alakjával**: `/as-write-spec <a ciklus neve>`, illetve `/as-write-code-plan input: @specs/cycle-NN-<név>` (`/as-write-test-plan` ugyanígy) — a tételt a fogadó az RO1 szerint magától megtalálja (`L23.1-D15`), ezért a `02` belépője és az `argument-hints.json` nem változik *(Q11)*;
  4. megáll; a saját félkész dokumentuma (`plan.md` / `tasks.md`) commitolatlanul a munkafában marad, ahol volt *(Q14)*.

  **A másik fázis artefaktumához nem nyúl:** a `04` a `plan.md` státuszát nem írja át (`04-write-tasks.md:282-283` erre módosul). A tételt a küldő nem commitolja külön: a munkafában marad, és a fogadó fázis-záró commitja viszi (a `phase-commit.py` a ciklus mappáját adja hozzá). Ehhez **a PC3 kivételt kap** (`prompts/shared-{hu,en}/commit-no-ask.md:12`), általánosan, minden PC3-at futtató fázisra (a fogadó és a küldő belépőjére is): amíg a ciklusban nyitott `[ ]` tétel áll egy `*-input-from-next.md`-ben, a ciklus mappájának commitolatlan változásait — a tétel fájlját és a küldő félkész dokumentumát — a belépő nem commitolja, hanem a munkafában hagyja; különben egy le nem zárt fázis tagjével (pl. `cycle-NN: 03b-test-plan`) állna commit a történetben *(Q13, Q14)*. A fogadó zárócommitja így a küldő félkész változását is viszi; ezt vállaljuk, mert a küldő újrafuttatáskor a saját zárócommitjával lezárja *(Q14)*. **A belépő kapu `NX4` tételeiből nem lesz új tétel:** ha a `03b` (`03b:129-133`) vagy a `04` (`04:54`, `:58`) belépő kapuja egy még nyitott visszaküldött tétel miatt bukik, a felhasználót a tétel `célfázis`-ához küldi (a `03b:133` és a `04:58` szövege erre módosul). A kód-terv kapujának bukása (`03b:121`, `:133`) a kapu kimenetét írja a tételbe, mert a `03a` újrafuttatásakor a lezárt kód-tervet a kapu nélkül nem nyitná újra.
- **`L23.1-D15` — a fogadó: újranyit, bedolgoz, zár, visszaküld.** A `reopen-on-input.md` RO1 negyedik bemenete: **visszaküldött tétel** — nyitott `[ ]` tétel a fázis `*-input-from-next.md`-jében, a `plan-input-from-next.md`-nél a saját `célfázis`-ával. Mivel a `02`, a `03a` és a `03b` a `reopen-on-input.md`-t igény szerint tölti be (`INCLUDE-ON-DEMAND`, `02-write-spec.md:73`, `03a:116`, `03b:140`), a marker kiváltó szövege mindhárom skillben, mindkét nyelven bővül: „… (hibaleírás, hibajegy, drift, **visszaküldött tétel** — `*-input-from-next.md`)”. A `02`, a `03a` és a `03b` erre az RO3 szerint újranyit (a tábla meglévő sorai), bedolgozza, és a tételt **a saját zárókapujának futtatása előtt** `[x]`-re zárja (`→ beépítve` / `→ elvetve`, az elvetés indokkal és a felhasználó jóváhagyásával); a lezárt tétel a fázis-záró commitban megy át. A záró üzenete megnevezi a küldőt, és annak a parancsát adja a következő lépésként (a tétel `forrás` mezőjéből). Ha a fogadó maga is hiányt talál egy korábbi fázisban (pl. a `03a` a spec-ben), ugyanígy továbbküld. A küldő újrafuttatáskor a belépőjén, **a belépő kapu előtt** megnézi a saját nyitott tételeit: ha van még nyitott, újra megadja a parancsot, és megáll.
- **`L23.1-D16` — a gépi őr.** (1) Az `analyze-gate-check.py` új ellenőrzése (`NX4`): nyitott tétel a `spec-input-from-next.md`-ben vagy a `plan-input-from-next.md`-ben → `must_fix`, `célfázis` = a tétel célfázisa. **Módonként szűr**, különben a fogadót is megállítaná: `--plan-code-only` (a `03a` zárása, a `03b` belépője — `03a:638`, `03b:129`) csak a `02`-nek és a `03a`-nak szóló nyitott tételt nézi; `--plan-only` (a `03b` zárása, a `04` belépője — `03b:711`, `04:54`) és a teljes mód (a `04` zárása `04:301`, az `05` `--emit-slices`-szel `05-analyze.md:284`, a három fixer-ágens) minden nyitott tételt. Mivel a `--plan-code-only` a `plan_only`-t is igazra állítja (`analyze-gate-check.py:4307-4309`), a szűrés előbb a `code_only`-t nézi. A `--paths-only`, `--temp-only`, `--report-only`, `--rerun-check` mód korán visszatér (`:4327-4420`), ezekben az `NX4` nem fut. (2) A `cycle-status.py` a nyitott visszaküldött tételt kiírja (a hibajegyek mintájára): célfázis, azonosító, és a parancs. A `T0/scripts/analyze-gate-check/*` és a `cycle-status` esetei bővülnek.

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
| Q8 | A régi Copilot-telepítés skilljei (`.github/instructions/as-*.instructions.md`, 22 db) a keret-mappákon kívül állnak: mit soroljon a telepítő törlendőként? (név szerint a fájlokat / az egész mappát / semmit, kézi lépés) — a validálás 4. lelete | lezárva (2026-10-13) | név szerint, fájlmintaként; az egész mappa a projekt saját instrukcióit is vinné | `L23.1-D3`, `E7` |
| Q9 | Régi codex mellett mai antigravity: a közös `.agents/skills` törlését kérje-e a régi telepítés üzenete? (kihagyja és megnevezi / marad, figyelmeztet / nem foglalkozunk vele) — a validálás 5. lelete | lezárva (2026-10-13) | kihagyja, és egy sorban megnevezi: a mappa egy másik telepített platformé is | `L23.1-D3`, `L23.1-D5`, `E5` |
| Q10 | A kérdés-sablon (`lang/*/questions.md:15-17`) maga írja elő az egybeírt `· (a) … · (b) …` alakot, a D10 kapuja minden új kérdés-sort megállítana: átírjuk, vagy kivétel a scriptben? — a validálás 6. lelete | lezárva (2026-10-13) | a sablon átírva: a lehetőségek és a javaslat a kérdés alatt, egymás alatt; a válasz alakja marad | 2.6, `L23.1-D11`, `P5`, `E11` |
| Q11 | A küldő parancsa a `/as-write-spec`-re: kapjon-e a `02` új `input: @<fájl>` argumentum-alakot? (a mai alak marad, a tételt az RO1 találja meg / új alak a `02` belépőjében) — a validálás 11. lelete | lezárva (2026-10-13) | a mai alak marad; az üzenet a fájl útját külön sorban adja | `L23.1-D14`, `P6`, `E12`, 8. |
| Q12 | A záró teszt elég-e token nélkül (T0 + T1 + T1′), miközben a kör 26 skill szövegét és a `phase-commit.py` kapuját változtatja? (token nélkül / token nélkül + szűk T3 / teljes `--auto`) — a validálás 15. lelete | lezárva (2026-10-13) | token nélkül; a `can-merge` `--auto` feltételét a Felhasználó a beolvasztáskor oldja fel | 6.1, 8. (6. pont), `P9` |
| Q13 | A küldő commitolatlan tételét a fogadó belépője (PC3) a küldő tagjével commitolná, egy le nem zárt fázis nevében: mi legyen vele? (PC3-kivétel, a fogadó zárócommitja viszi / a küldő commitol, új fázis-kulccsal / marad a PC3, a D14 átírva) — a 2. validálási kör 1. lelete | lezárva (2026-10-13) | PC3-kivétel: a `*-input-from-next.md` a munkafában marad, a fogadó zárócommitja viszi | `L23.1-D14`, `P6`, `E14` |
| Q14 | A küldő (`03b`, `04`) munka közben áll meg: a saját félkész dokumentuma (`plan.md` / `tasks.md`) mi legyen? (a munkafában marad, a PC3 kivétele általános, a fogadó zárócommitja viszi / a küldő `git stash`-sel félreteszi / keveredés, a PC3 kivétele csak a tétel fájljára) — a 3. validálási kör 1. lelete | lezárva (2026-10-14) | a munkafában marad; a PC3 kivétele általános: nyitott `*-input-from-next.md` tétel mellett egyik belépő sem commitolja a ciklus-mappa változásait; a fogadó commitja a küldő félkész munkáját is viszi | `L23.1-D14`, `P6`, `E14`, 9. |

## 5. Végrehajtási csomagok

- **`P1` — a helper** (`L23.1-D1`, `L23.1-D2`, `L23.1-D3`, `L23.1-D4`): `prompts/scripts/install-helper.py` — az állandó és a segédfüggvény; a `compute_plan` új ága; a törlendők listáját adó függvény (a közös mappa kihagyása, a copilot fájlmintája — `L23.1-D3`, Q8, Q9), amelyet a `compute_plan` és az `uninstall` mindkét régi ága hív; a `print_plan` tartalék ága törlődik; a `print_plan` és az `uninstall` figyelmeztető sora; a `main()`-ben nyilvántartás nélküli eltávolításnál a gyűjtés az `uninstall()` előtt, és a gyűjtött lista átadása. A modul elején álló docstring / a `compute_plan` docstringje a jellel bővül.
- **`P2` — a tesztek** (`L23.1-D5`, `L23.1-D6`): `tests/bats/install.bats` (`T1-094`, `T1-095`, a `T1-085` és a `T1-087` elvárt kimenete), `tests/pester/install.Tests.ps1` (ugyanez); utána a kézi próba (`E7`) a scratchpadben, az eredmény a Naplóba.
- **`P3` — a script és a kapu** (`L23.1-D9`, `L23.1-D10`): `prompts/scripts/list-format-check.py` (új); `prompts/scripts/phase-commit.py` (az új lépés, a `NEEDED_SCRIPTS`, a modul-docstring „Sorrend” listája); `prompts/lang/status-keys.json` (`pcm_list_format`, hu + en; és a `list-format-check.py` saját `ui` kulcsai — a teendő sora, a súgó, az `exit 2` hibaüzenete —, mert a telepített script minden kiírt szövege a nyelvi táblából jön, `T0/static/script-messages`); `tests/lib/t0scripts.py` — `T0/scripts/list-format-check/*` (a három jelölő-sorozat; kódblokk, `` `kód` ``, táblacella; egy tétel nem találat; `exit 2`) és `T0/scripts/phase-commit/list-format` (egy új egybeírt sor megállít, egy régi nem; a javítás után a commit átmegy); a `REQUIRED_SCRIPT_CASES` bővül a `list-format-check`-kel.
- **`P4` — a szabály** (`L23.1-D7`, `L23.1-D8`): `prompts/shared-{hu,en}/list-format.md` (új); az `INCLUDE:shared/list-format.md` marker az `L23.1-D8` íróiban, mindkét nyelvi fán, és a frontmatter `shared:` listája a `shared/list-format.md`-vel; ha egy ágens beemeli, a `called_by`/szerződés nem változik (csak írási szabály).
- **`P5` — a minták** (`L23.1-D11`): a `03b-write-test-plan.md:179` és a mérés szerint a többi artefaktum-minta a `prompts/skills-*`, `agents-*`, `shared-*` és a `prompts/lang/{hu,en}/*.md` fán, `-hu` és `-en`, köztük a kérdés-sablon (`questions.md:15-17`, Q10); előtte mérve, hogy a kérdés-sorokat olvasó scriptek (`grep -rn "K[0-9]" prompts/scripts`) és a `tests/answers` válaszlapjai az alsorokkal is működnek; a `tests/lib/t3cases.py:164` a javaslatot a kérdés alatti sorokban keresi (pl. a `^\s+- (javaslat|proposal):` sorok száma egyenlő a `Q_ROW` sorok számával, `:124`), mert a token nélküli záró teszt (Q12) ezt nem fogná meg; a besorolás a Naplóba.
- **`P6` — a visszaküldés: a szabály és a fázisok** (`L23.1-D12`–`D15`): `prompts/shared-{hu,en}/input-from-next.md` (új, `NX1`–`NX5`, `L23.1-D13`); `prompts/lang/{hu,en}/input-from-next.md` (új, a tétel-formátum); `prompts/shared-{hu,en}/reopen-on-input.md` (RO1 negyedik bemenete, RO3 a zárásról és a visszaküldésről); `prompts/skills-{hu,en}/02-write-spec.md`, `03a-write-code-plan.md`, `03b-write-test-plan.md`, `04-write-tasks.md` (a marker; a frontmatter `shared:` listája a `shared/input-from-next.md`-vel, a küldőknél az `output:` lista a célfájllal; a `02`, `03a`, `03b`-ben a `reopen-on-input` marker kiváltó szövege; a `03b:133` és a `04:58` a célfázis szerint irányít; a 2.7 helyein a küldés és a felhasználó értesítése a paranccsal; a `04` nem írja a `plan.md` státuszát); `prompts/shared-{hu,en}/write-boundary.md` (`:32-33`); `prompts/shared-{hu,en}/commit-no-ask.md` (a PC3 általános kivétele, Q13, Q14); `prompts/lang/{hu,en}/02-write-spec.md`, `03a-write-code-plan.md`, `03b-write-test-plan.md`, `04-write-tasks.md` (a `#zaro-uzenet` visszaküldési ága — `02:399`, `03a:680`, `03b:751` —, a küldő értesítése); `prompts/shared-{hu,en}/input-from-prev.md` egy mondata (a két csatorna határa: előre vs. vissza).
- **`P7` — a visszaküldés gépi őre** (`L23.1-D16`): `prompts/scripts/analyze-gate-check.py` (`NX4`, módonként szűrve), `prompts/scripts/cycle-status.py`, `prompts/lang/status-keys.json` (az új üzenetek, hu + en); `tests/lib/t0scripts.py` (az esetek).
- **`P8` — a dokumentáció** (9. szakasz): mindhárom téma, mindkét nyelven, a P1, a P3–P4 és a P6–P7 viselkedése szerint.
- **`P9` — a kör zárása:** a keret-teszt a kör tervével (6.1), a Napló, a záró söprés, `Végrehajtás kész`.

## 6. Elfogadási próbák

- **`E1`** — a `de10faf`-os telepítésre (scratchpad, claude és antigravity) a mai `install-helper.py … --plan` összesítője `legacy=1 … conflicts=0`, a kimenet a meglévő keret-mappákat és a figyelmeztető sort sorolja; az `install.sh` `exit 1` a „Régi telepítés …” üzenettel.
- **`E2`** — egy friss projektben, nyilvántartás nélkül, egyetlen saját `.claude/agents/as-reviewer.md` mellett a terv `legacy=0 conflicts=1` (a küszöb alatt a mostani ág; a `T1-085` második fele zöld marad).
- **`E3`** — az `--uninstall` a `de10faf`-os telepítésen `legacy=1`-et ad, nem `missing=1`-et; a projekt fájljainak `sha256`-a a futás előtt és után azonos (a gyűjtés nem ír). A közös függvény (`L23.1-D2`): `grep -c "unregistered_framework_files(" prompts/scripts/install-helper.py` = 3 (a definíció és két hívás: `compute_plan`, `uninstall`), és a `LEGACY_MIN_FRAMEWORK_FILES = 5` a modul elején, megjegyzéssel; a törlendők listáját adó függvény (`L23.1-D3`) hívása a `compute_plan`-ben és az `uninstall` két régi ágán; a `print_plan`-ben nincs `framework_folders(` hívás.
- **`E4`** — egy üres projektben az `--uninstall` továbbra is „Nincs mit eltávolítani” (`missing=1`).
- **`E5`** — `T1-094` (a (d) esettel: a közös mappa nincs a törlendők között), `T1-085`, `T1-087` zöld a bats-ban és a Pesterben; a `T0/completeness` zöld (az új eset a `# @case` sorral fedett).
- **`E6`** — a záró söprés: `grep -rn 'nincs \`"schema": 2\`)\|no \`"schema": 2\` in the registry' docs/` (ma 4 találat: `installation.md:93`, `centralized-ci.md:372`, mindkét nyelven) — a régi telepítés meghatározása mindenütt a nyilvántartás nélküli esetet is említi; a kötelező ellenőrzések (`lang-parity-check.py` + `--strict`, `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check`) zöldek.
- **`E7`** — az életút minden platformon (`L23.1-D6`): a `T1-095` zöld a bats-ban és a Pesterben mind a hat platformon, mind az öt lépéssel; a kézi próba a `de10faf`-os telepítésre az öt akkori platformon (`claude`, `codex`, `antigravity`, `cursor`, `copilot`): a mai telepítés `legacy`-vel megáll, a keret-mappák törlése után üresként települ, a változatlan újratelepítés csendes, az eltávolítás után nem marad keretfájl, a második eltávolítás „Nincs mit eltávolítani”. Copilotnál a régi telepítés kimenetében ott a `.github/instructions/as-*.instructions.md` sor; a törlés után az `ls .github/instructions/as-*.instructions.md` üres, egy saját `.github/instructions/*.md` megmaradt. Platformonként egy Napló-sor a mért kilépő kódokkal.
- **`E8`** — a `list-format-check.py` a 2.6 példa-sorára (egy sorban `(1) … (4)`) `exit 1`-et ad a sor számával; ugyanennek egymás alatti alakjára, egy kódblokkba tett `(1) … (2)`-re és egy `` `f(a)` `` / `(b)`-t nem tartalmazó sorra `exit 0`; táblacellában az egybeírt `(a) … (b)` találat, a `<br>`-rel tagolt nem; a `- javaslat: (a), mert gyorsabb, mint a (b)` sor `exit 1`, a `- javaslat: (a), mert gyorsabb` `exit 0`.
- **`E9`** — egy scratch-ciklusban a `phase-commit.py --phase 02`: egy új egybeírt sor a `spec.md`-ben → `exit 1`, commit nélkül, a `pcm_list_format` üzenettel; a sor bontása után → commit. Egy előző commitban már meglévő egybeírt sor nem állít meg.
- **`E10`** — a `list-format.md` blokk az `L23.1-D8` minden írójának telepített változatában benne van (claude, hu + en; `grep -l "LS1"`); a telepített `as-quick-flow` mindkét nyelven legfeljebb 445 sor.
- **`E11`** — a minták: a `03b-write-test-plan.md:179` és a `questions.md:15-17` mindkét nyelven egymás alatti lista; a `(1) … (2)` / `(a) … (b)` találatok minden maradó sora — a `prompts/lang/{hu,en}` fán is — a Naplóban, indokkal.
- **`E12`** — egy scratch-ciklusban (a `03b` a `DoD-07` hiányán): a `spec-input-from-next.md` létrejön egy `N01` tétellel, a `03b` záró üzenete megnevezi a fájlt, az azonosítót, és a `/as-write-spec <a ciklus neve>` parancsot adja (a mai argumentum-alak, Q11); a `spec.md` és a `plan.md` nem változik. (Prompt-szintű próba: a `03b` szövegének és a parancs alakjának mérése `grep`-pel; viselkedési futás csak kérésre — 6.1.)
- **`E13`** — az `analyze-gate-check.py` egy nyitott `N01`-re `exit 1`, `NX4`, `célfázis: 02`; lezárt (`[x] … → beépítve: …`) tételre nincs `NX4`; egy a `03b`-nek szóló nyitott tétel mellett a `--plan-code-only` `exit 0`, a `--plan-only` `exit 1`. A `cycle-status.py` kiírja a nyitott tételt a paranccsal. (T0-esetek.)
- **`E14`** — a `reopen-on-input.md` RO1 négy bemenetet sorol, mindkét nyelven; a `04-write-tasks.md`-ben nem áll, hogy a `plan.md` státuszát a `04` írja; az `input-from-next` blokk a telepített változatban (claude, hu + en): a `04` `SKILL.md`-jében és a `.claude/alespec-blocks/input-from-next*.md`-ben `grep NX1` talál, a `02`, `03a`, `03b` `SKILL.md`-jében az `INCLUDE-ON-DEMAND` marker sora áll, és a `reopen-on-input` markerük kiváltó szövege a visszaküldött tételt is említi; a `commit-no-ask.md` PC3 bekezdése (hu + en) a `*-input-from-next.md` kivételét kimondja (`grep input-from-next`), általánosan — nem csak a fogadó belépőjére, és a küldő félkész dokumentumára is (Q14); a `02`, `03a`, `03b` záró üzenetének `lang` blokkjában (hu + en) a visszaküldés ága a tétel `forrás` mezőjéből vett paranccsal (`L23.1-D15`).

### 6.1 Tesztelés

Az **1. téma** a telepítő segédjét (`install-helper.py`) és a T1 tesztkészletet változtatja. A futtató a helper miatt a **teljes mátrixot** számolja („a telepítő magja”); szűkebb terv nem adható, a bővebb fut. Az 1. téma viselkedését viszont a T0 (a 144 telepítés referencia-jegyzéke; az 1. téma a kiírt fájlokat nem változtatja) és a T1/T1′ (`T1-085`, `T1-087`, `T1-094`, és a hat platform életútja: `T1-095`, bats és Pester) bizonyítja. A `T1-095` platformonként öt-hat telepítő-hívás, összesen ~35 — a T1 és a T1′ ideje néhány tíz másodperccel nő, LLM-hívás nélkül. A T2–T3 a skillek betöltését és viselkedését méri, ehhez az 1. téma nem nyúl: a helper csak a terv és az eltávolítás ágában változik, a kiírt fájlok tartalmában nem.

**A 2. téma** sok skillbe és ágensbe emel be egy közös blokkot, és a `phase-commit.py`-t minden fázis hívja — a számolt hatókör ettől is a teljes mátrix. A kapu viselkedését a T0 script-esetei (`list-format-check`, `phase-commit/list-format`) determinisztikusan mérik; a blokk telepített jelenlétét és a quick-flow méretét a T0 (a referencia-jegyzék: a telepített skillek változnak → `--type smoke --level 0 --accept`, az `accept.md` a Naplóba) és az `E10`. A kiinduló állapotokat nem kell frissíteni: a kapu csak az új sorokat méri, az állapotok meglévő artefaktumai nem állítanak meg (`refresh_states: []`).

**A 3. téma** négy tervezési skillt, két közös blokkot és két scriptet változtat. A gépi részt (`NX4`, a `cycle-status` kiírása) a T0 script-esetei mérik; a skillek szövegét az `E12`, `E14` `grep`-mérése. A visszaküldés valódi viselkedését (egy `03b` futás, amely beír és parancsot ad; egy `02` újranyitás) csak T3 mérné — ez LLM-hívás, ezért **csak a Felhasználó kérésére**, szűken (`claude`, egy nyelvpár, a `03b` és a `02` egy-egy esete). A kiinduló állapotokat nem kell frissíteni: új fájl csak visszaküldéskor keletkezik, a meglévő állapotok szerkezete nem változik.

**A záró teszt ezért token nélküli** (a Felhasználó állandó szabálya, a `list23` zárásával egyezően): `python3 tests/run-framework-test.py --type full --level 0 --level 1 --level 1p` (T0 + T1 + T1′, ~6 perc, LLM-hívás nélkül). Ez `dev` futás, a `can-merge` zöld `--auto` futást kér — **a beolvasztáskor ezt a feltételt a Felhasználó oldja fel**, a Naplóban rögzítve. A teljes `--auto` (T2/T3-mal) csak a Felhasználó kifejezett kérésére fut. A validálás után a Felhasználó ezt a kör egészére megerősítette (Q12): a 26 skill szövegének és a `phase-commit.py` kapujának valódi hatását a token nélküli futás nem méri, ezt a kockázatot a T0 script-esetei és az `E10`–`E14` `grep`-mérései fedik.

```framework-test
type: auto
paths:
  - prompts/scripts/install-helper.py
  - prompts/scripts/list-format-check.py
  - prompts/scripts/analyze-gate-check.py
  - prompts/scripts/cycle-status.py
  - prompts/shared-hu/
  - prompts/shared-en/
  - prompts/lang/
  - prompts/scripts/phase-commit.py
  - prompts/skills-hu/
  - prompts/skills-en/
  - prompts/agents-hu/
  - prompts/agents-en/
  - tests/lib/t0scripts.py
  - tests/lib/t3cases.py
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
  - README.md
  - README-HU.md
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
- 2026-10-13 — a Felhasználó kérése: minden támogatott platformon üres telepítés, újratelepítés, eltávolítás meglévő és nem létező telepítésre. Mérve a mai lefedettség (2.5): változatlan újratelepítést egyik platformon sem mér eset (csak változott forrással vagy beállítással — a validálás javította), az eltávolítás codexen, cursoron és `antigravity-legacy`-n egyáltalán nincs; → `L23.1-D6`, `T1-095`, `E7`.
- 2026-10-13 — validálva (`improvement-validator`, `improve-list23.1-validation.md`): 21 lelet — 16 javítva a listában és a feladatlistában (köztük: a `02`/`03a`/`03b` igény szerinti markerei, az `NX4` kapu módonkénti szűrése, a `lang/*` minták, a D8 írói, a nyitólapok script-száma, az elfogadási próbák a feladatlistában), 5 kérdésből döntés (Q8–Q12). A `09-merge-deploy-test` nem a `phase-commit.py`-n át commitol — a 8. lelet ebben pontatlan volt; a blokkot megkapja, a kapu rajta nem fut.
- 2026-10-13 — 2. validálási kör (`improve-list23.1-validation.md`, „2. kör”): 15 lelet — 14 javítva (köztük: a belépő kapu a nyitott tételt a célfázishoz irányítja, a törlendők listáját egy függvény adja mindhárom kiírási helyen, a Q8-nak próba, a kérdés-sablon pontos alakja és a `t3cases.py`, a doksi-sorok Q8–Q10-re, a D16 módjai, a `P4`/`P6` fájllistája, a `paths:`), 1 kérdésből döntés (Q13: PC3-kivétel).
- 2026-10-13 — 3. validálási kör (`improve-list23.1-validation.md`, „3. kör”): 4 lelet — 3 javítva (a D14 hamis `write-scope-check` indoklása törölve, a PC3 a 9. szakaszban két új sorral, a D3 `print_plan` tartalék ága és a `_is_framework_skill` helye), 1 nyitva maradt a három kör határán.
- 2026-10-14 — a 3. kör nyitott lelete kérdésből döntés (Q14: a küldő félkész dokumentuma a munkafában marad, a PC3 kivétele általános) → `L23.1-D14`, `P6`, `E14`, 9. szakasz. Negyedik validálási kör nem futott (a skill háromkörös határa); a változás a D14 egy bekezdésére és a hozzá tartozó sorokra szűkül. Nyitott kérdés nincs → `Végrehajtásra kész`.
- 2026-10-14 — **P1 kész** (`install-helper.py`): `LEGACY_MIN_FRAMEWORK_FILES = 5` és `COPILOT_LEGACY_INSTRUCTIONS` a keret-mappák mellett, indokló megjegyzéssel; `unregistered_framework_files` (a `compute_plan` és az `uninstall` hívja — `grep -c` = 3), `legacy_removal` (a közös mappa kihagyása a másik platform nevével, a copilot fájlmintája a `_is_framework_skill`-lel) és `print_legacy_removal` (a figyelmeztető sor); a `print_plan` tartalék `framework_folders(` hívása törölve; a nyilvántartás nélküli `--uninstall` előtt a `main()` lefuttatja a gyűjtést (írás nélkül), az `antigravity-legacy` figyelmeztetése csak telepítésnél. Eltérés a listától: az `uninstall` két régi ága egy közös `legacy_removal` hívásra fut (a két ág csak a bevezető mondatban tér el). Mérve a `de10faf` telepítésén (scratchpad): **E1** claude és antigravity `PLAN legacy=1 modified=0 conflicts=0`, a három keret-mappa és a figyelmeztető sor, az `install.sh` `exit 1` a „Régi telepítés …” sorral; **E2** egy saját `.claude/agents/as-reviewer.md` → `legacy=0 conflicts=1`; **E3** `--uninstall` `PLAN missing=0 legacy=1`, a projekt fájljainak `sha256`-a előtte és utána azonos; **E4** üres projektben `missing=1`, „Nincs mit eltávolítani”, a mappában csak a `.git`. Kötelező ellenőrzések zöldek; T0 (`--type smoke --level 0`) 237 pass, a referencia-jegyzék változatlan.
- 2026-10-14 — **P2 kész** (`tests/bats/install.bats`, `tests/pester/install.Tests.ps1`): `T1-094` (a)–(e) és `T1-095` (a hat platform, öt lépés) mindkét készletben azonos azonosítóval, `# @case` sorral; a `T1-085` és a `T1-087` a figyelmeztető sort is várja. Kiderült: a (d) esetben a mai antigravity mellett az `install.sh` a codexet a közös-mappa kizárás miatt `--force` nélkül el sem indítja (`T1-086`), ezért az eset `--force`-szal hív — a régi telepítést a `--force` sem lépi át. T1 + T1′ (`--type smoke --level 1 --level 1p`, `20261013T231657Z-dev`): 301 pass, 1 fail — a `T1p/equal` egy kombinációjában (`antigravity-legacy/hu-en/antigravity`) a konténeres `pwsh` `rc=139`-cel összeomlott; az újrafutás (`--level 1p`, `20261013T232253Z-dev`) 84 pass, 0 fail. T0 (`20261013T232715Z-dev`) 237 pass, a `T0/completeness` az új eseteket fedettnek látja. **E7 kézi próba** a `de10faf` telepítőjével (scratchpad, platformonként friss git-tároló, egy saját `specs/x.md`): `claude` — a mai telepítés `exit 1` (`.claude/agents`, `.claude/skills`, `.claude/scripts`), a mappák törlése után `exit 0`, a változatlan újratelepítés `exit 0` csendben, az eltávolítás `exit 0`, a második eltávolítás „Nincs mit eltávolítani”, maradt: a `.claude/settings.json` (a közös fájl keret-sorai, szándékosan); `codex` — `exit 1` (`.codex/agents`, `.agents/skills`, `.codex/scripts`), utána `0` / `0` csendben / `0` / „Nincs mit eltávolítani”, keretfájl nem maradt; `antigravity` — `exit 1` (`.agents/agents`, `.agents/skills`, `.agents/scripts`), utána ugyanígy, keretfájl nem maradt; `cursor` — `exit 1` (`.cursor/agents`, `.cursor/skills`, `.cursor/scripts`), utána ugyanígy, keretfájl nem maradt; `copilot` — `exit 1` (`.github/agents`, `.github/scripts`, `.github/instructions/as-*.instructions.md`), a törlés után `ls .github/instructions/as-*.instructions.md` üres, a saját `sajat.instructions.md` megmaradt; utána ugyanígy, keretfájl nem maradt.
- 2026-10-14 — **P3 előtti mérés** (8. utasítás, 5. pont): a `list-format-check.py` a `prompts/**/*.md` fölött 98 sort jelöl (hu 49, en 49: `skills` 34, `shared` 36, `agents` 12, `lang` 16), a 26 kiinduló állapot (`tests/states/*/*.bundle`, a `specs/**/*.md`) fölött 73-at; mindet átnézve egyik sem hamis találat — mind valódi egy sorba írt felsorolás (a promptokban az ágensnek szóló utasítás, az állapotokban főleg a régi kérdés-sablon `· (a) … · (b) …` sora és egy-egy `(1) … (2) …` bekezdés). A `status-keys.json` `ui` szövegei közül három (`mac_qf_outside`, `tls_private_key_action`, `tc8_ways_out`) egybeírt, de mind konzolra megy, artefaktumba nem. Megállásra nincs ok, a kapu élesíthető.
- 2026-10-14 — **P3 kész**: `prompts/scripts/list-format-check.py` (új; a három sorozat, kódblokk és `` `kód` `` kívül, táblacellánként és a `<br>` darabjain; `--lines <fájl>:<tól>-<ig>`; `exit 0/1/2`; minden kiírt szöveg `lfc_*` `ui` kulcs, hu + en); `phase-commit.py` 2/b. lépés a `write-scope-check` után, a `secrets-check` előtt — a ciklus mappájának commitolatlan `.md` fájljai (`git status -z`), a követettek `git diff -U0 HEAD` hozzáadott sorai, az új fájl egészében, a generált `cycle-status.md` nélkül; találatnál `exit 1` a `pcm_list_format` üzenettel; a `NEEDED_SCRIPTS` és a docstring „Sorrend” listája bővült. T0-esetek: `list-format-check/series` (**E8**: a jelölt sorok pontosan a `(1)…(4)`, `(a)(b)`, `1)2)`, a táblacella és a „mint a (b)” javaslat; a kódblokk, a `` `f(a)` ``, a magányos `(a)`, a `lásd (a), (j)`, a `<br>` és a „mert gyorsabb” javaslat nem), `list-format-check/errors`, `phase-commit/list-format` (**E9**: a korábban commitolt egybeírt sor nem állít meg, az új a `spec.md`-ben és egy új kérdés-fájlban igen, commit nélkül; a bontás után a commit átmegy); `REQUIRED_SCRIPT_CASES` + `list-format-check`. A referencia-jegyzék szándékolt változása (`--level 0 --accept`, `20261013T233330Z-dev`): mind a 144 kombinációban 3 fájl — `scripts/list-format-check.py` (új), `scripts/phase-commit.py`, `scripts/lang-keys.json` (az új `ui` kulcsok). T0 utána 240 pass; a kötelező ellenőrzések zöldek.
- 2026-10-14 — **P4 kész**: `prompts/shared-{hu,en}/list-format.md` (`LS1`: a szabály, a táblacella `<br>`-je, egy ❌ / ✅ példa a négy tesztszintről ügyfél-név nélkül, és a kapu megállásának teendője); az `INCLUDE:shared/list-format.md` marker és a frontmatter `shared:` sora mindkét nyelvi fán 13 skillben (`01`, `02`, `03a`, `03b`, `04`, `05`, `06`, `07`, `08`, `09-merge-deploy-test`, `manual-test-plan`, `report-bug` — ennek eddig nem volt `shared:` listája —, `validate-quick-flow`) és 6 ágensben (`as-reviewer`, `as-test-reviewer`, `as-doc-sync-planner`, `as-spec-fixer`, `as-plan-fixer`, `as-tasks-fixer`); a `02`–`04`-ben az `artifact-voice` marker után, másutt az első `## ` szakasz előtt. Eltérések az `L23.1-D8` listájától: a `07` a blokkot közvetlenül kapja, nem a `validate-round.md`-n át (az horgonyonként épül be; az eredmény ugyanaz, és a `validate-quick-flow` is közvetlenül kapja); **kimaradt** a `small-change` (a saját szabálya szerint a `specs/` alá nem ír, ciklusmappája nincs) és a `synchronize-cycle` (csak a `suspended.md`-t törli, markdownt nem ír — a B ág listája a felhasználónak szól). Az ágensek szerződése (`called_by`) nem változott. **E10**: claude-telepítés hu és en (`--force --sdd-mode isolated`, scratchpad) — `grep LS1` mind a 13 skill `SKILL.md`-jében és mind a 6 ágensben talál; a telepített `as-quick-flow` 439 (hu) / 441 (en) sor, `LS1` nélkül. A referencia-jegyzék szándékolt változása (`--level 0 --accept`, `20261013T233718Z-dev`): mind a 144 kombinációban pontosan a 19 fájl (13 skill + 6 ágens). T0 utána 240 pass; a kötelező ellenőrzések zöldek.
- 2026-10-14 — **P5 kész** (a minták). **Átírva, mindkét nyelven:** a kérdés-sablon (`prompts/lang/{hu,en}/questions.md`, Q10 — a fejsor `- [ ] K01 — <kérdés>? — Miért számít: <egy mondat>`, lezáráskor a `→ <döntés>` és a `_(…-ből merült fel)_` a fejsor végén; alatta `- (a) …`, `- (b) …`, `- javaslat: (a), mert …`); a `shared/questions.md#questions-form` szövege (a fejsor és az alsorok, a javaslat sora csak a saját betűjét nevezi meg, a lezárás a fejsor végére); a `03b-write-test-plan.md` „három lehetséges szint” sora számozott listára. Mérve a kérdés-sorok olvasói: a `write-scope-check.py` (`:38-42`) és a `roadmap-merge.py` (`:18`) a `- [ ]` → `- [x] … → jegyzet` fejsort nézi, az alsorok változatlanok — működik; a `ci-run-skill.sh` kérdésfájl-kapuja ellenőrzőösszeget hasonlít, alakot nem; a `tests/answers` válaszlapjai a sorszám + betű / `mind ok` alakot használják, nem változnak. A `tests/lib/t3cases.py` `02-write-spec.mind-ok` esetében a „javaslat a fejsorban” `grep` helyett `QUESTION_PROPOSALS`: a `spec-questions.md` javaslat-sorainak (`^\s+- (javaslat|proposal):`) száma egyenlő a kérdés-fejsorokéval (scratch-próbán: egyenlőnél `exit 0`, egy egysoros kérdés mellett `exit 1`). **Besorolás (E11)** — a `list-format-check.py` a promptokon 98 → 90 sor (hu 49 → 46, en 48 → 44; az en `08-doc-sync` két sora eleve nem egybeírt). **Maradt, mert az ágensnek szóló utasítás, nem artefaktum-minta:** `agents-*/as-analyzer-exec.md` (6.b, 6.f, 6.i), `as-analyzer.md` (az architektúra-pont), `as-doc-sync-planner.md` (a promóció TC3-feltételei), `as-test-runner.md` (a fallback-szerep); `shared-*/fix-mode-{spec,plan,tasks}.md` (az orchestrátornak adott összefoglaló és a teljességi elszámolás — ágens-válasz, nem fájl), `fix-mode-implement.md`, `parallel-cycles.md` (PW1), `quality-check-{spec,plan-code,plan-test,tasks}.md` (ellenőrző pontok), `validate-loop.md` (a teszt-írás határa, a javító kimenete), `validate-round.md` (a kör-típusok táblája), `validate-steps.md`; `skills-*/00-project-setup.md` (T10), `02-write-spec.md` (a tételek sorsa, a nem kész deploy), `03b-write-test-plan.md` (a teszt-leltár két használata, a `Smoke-konfiguráció` két feltétele), `04-write-tasks.md` (a task mérete), `05-analyze.md` (a fixer rendszerpromptja és kimenete), `06-implement.md` (a visszatérés két útja), `08-doc-sync.md` (a planner bemenete, a forrás-prioritás — csak hu), `09b-merge.md` (a kihagyás feltétele), `brainstorm.md` (a párhuzamos kérdések példája), `manual-test-plan.md` (a két belépő), `quick-flow.md` (QT1 és a két fázis-zárás — a 445 soros korlát miatt sem nyúlunk hozzá). **Maradt, mert csevegésbeli kérdés, nem a ciklus mappájába kerül:** `lang/*/00-project-setup.md` (a Sonar-, a ciklusvég-, a deploy- és a próba-telepítés-kérdés, `:394`, `:420`, `:431`, `:439`), `lang/*/08-doc-sync.md:240` (a bootstrap-választás). A referencia-jegyzék szándékolt változása (`--level 0 --accept`, `20261013T234138Z-dev`): mind a 144 kombinációban 10 fájl — a kérdés-alakot beemelő 7 skill (`00`, `01`, `02`, `03a`, `03b`, `04`, `08`) és a 3 dokumentum-fixer. T0 utána 240 pass; a kötelező ellenőrzések zöldek.
- 2026-10-14 — **P6 kész** (a visszaküldés: szabály és fázisok, hu + en). Új: `prompts/shared-{hu,en}/input-from-next.md` (`NX1`–`NX5`: a két fájl és a hatókör, a tétel alakja, a küldő négy lépése, a nyitott tétel blokkol, a fogadó menete) és `prompts/lang/{hu,en}/input-from-next.md` (`#NX2-tetel-formatum` — a D13 példája egymás alatti listával; `#NX3-uzenet` — a fájl kattintható úttal, az azonosító, a miért, a félkész munka sorsa, és a három célfázis-parancs a mai argumentum-alakkal, Q11). `reopen-on-input.md`: RO1 „Négyféle”, negyedik bemenet a visszaküldött tétel (a `célfázis` szerint); RO3 4. pontja: a tétel a zárókapu előtt `[x]`, a záró üzenet a küldő parancsával. `commit-no-ask.md` PC3 (egy bekezdésben marad): általános kivétel — nyitott `*-input-from-next.md` tétel mellett a ciklus-mappa változásai (a tétel és a küldő félkész dokumentuma) a munkafában maradnak (Q13, Q14). `write-boundary.md` WB2 tábla `03b` / `04` sora: „visszanyissátok-e” helyett visszaküldés a `03a`-nak. `input-from-prev.md`: egy mondat a két csatorna határáról. A négy skill: frontmatter `shared:` + `shared/input-from-next.md`, a küldőknél (`03a`, `03b`, `04`) az `output:` a célfájllal; marker a `02`, `03a`, `03b`-ben `INCLUDE-ON-DEMAND` („egy `*-input-from-next.md` tételt írsz vagy olvasol”), a `04`-ben `INCLUDE`; a `reopen-on-input` marker kiváltó szövege a `02`, `03a`, `03b`-ben a visszaküldött tétellel bővült; a küldők belépőjén új lépés a saját nyitott tételekre (a `03a`/`03b` `2/b.`, a `04` `1/b.`, a belépő kapu előtt). A 2.7 helyei: `03a` (Scope-kapu és Spec kritika sora, a reverse-coverage `1.` pontja, a „hiányosság” mondat, a Megállási szabályok „Spec hiányosság” pontja, a kapu `exit 1` ága, és a lista által nem sorolt `:417` „vissza a 02-be” is), `03b` (Spec kritika sora, a négy megengedett bővítés 1. pontja, a belépő kapu `exit 1` ága — csupa `NX4` → a célfázishoz küld, különben a kapu kimenete egy `célfázis: 03a` tételbe —, a DI-varrat pontja, a spec-hiány mondata, a koordináta-határ, a Megállási szabály és a lezáró kapu `exit 1` ága), `04` (a belépő kapu `exit 1` ága az `NX4`-ágal, az alulspecifikált task bekezdése és a két Megállási szabály: a `plan.md` státuszát a `04` már nem írja); a `shared/quality-check-plan-test.md` egy „visszairányítás” mondata is (a lista nem sorolta, mérve). Záró üzenetek (`lang/{hu,en}/{02,03a,03b,04}#zaro-uzenet`): a fogadó (`02`, `03a`, `03b`) ága — visszaküldött tétel lezárásakor a `phase-commit.py` `--no-close`-szal fut, a farok kézzel, a küldő parancsával (linkkel); a küldő (`03a`, `03b`, `04`) ága — visszaküldéskor nincs commit és farok, az üzenet az NX3 értesítése. **Eltérés:** a `phase-close.py` a parancsot a fázis kódjából választja, a visszaküldést nem ismeri — a lista ezt nem írja elő, ezért nem nyúltam hozzá; a fogadó ága a `--no-close` + kézi farok úton megy (egy későbbi kör gépiesítheti a tétel `forrás` mezőjéből). A `docs-tree-check.py` `DOC_LINK_REQUIRED` listája a `input-from-next.md#NX3-uzenet`-tel bővült (új, következő lépést ajánló üzenet — a meta-prompt szabálya szerint linket hordoz). **E12** (prompt-szintű, `grep`): a `03b` spec-hiány mondata a `spec-input-from-next.md` tételét, a fájl útját, az azonosítót és a `02` parancsát írja elő; a telepített `alespec-blocks/input-from-next.md` (claude, hu + en) a `/as-write-spec cycle-NN-<cycle-name>` parancsot hordozza; a `spec.md`-t és a `plan.md`-t a küldő nem írja (NX3 4.). **E14** (claude-telepítés hu + en, scratchpad): a `04` `SKILL.md`-jében `grep NX1` = 3, az `alespec-blocks/input-from-next.md`-ben is; a `02`, `03a`, `03b` `SKILL.md`-jében az igény szerinti sor („Ha egy `*-input-from-next.md` tételt írsz vagy olvasol: olvasd be …”), és a `reopen-on-input` sora a visszaküldött tételt is említi; az `alespec-blocks/reopen-on-input.md` „Négyféle” / „Four kinds”; a PC3 kivétele mind a 10 munkafa-ellenőrző skillben (általánosan, a küldő félkész dokumentumára is); a `04`-ben nincs „a `plan.md` státuszát vissza”; a fogadók `lang` záró blokkja a küldő parancsával. A telepített `as-quick-flow` 439 / 441 sor (változatlan). A referencia-jegyzék szándékolt változása (`--level 0 --accept`, `20261013T235050Z-dev`): kombinációnként 16 fájl (a négy tervezési skill, az `01` és a többi PC3-beemelő skill, az `alespec-blocks/` `input-from-next.md`, `input-from-prev.md`, `reopen-on-input.md`, `quality-check-plan-test.md`). T0 utána 240 pass; a kötelező ellenőrzések zöldek.

## 8. Végrehajtási utasítás

1. Csak validálás után (`/asdev-validate-improvement improve-list23.1`) és a Felhasználó jelére.
2. Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8` → `P9`; csomagonként egy commit (`feat|fix|docs: improve-list23.1 Pk — …`), a `-tasks.md` pipája ugyanabban.
3. Minden commit előtt a `framework-development.md` 1. szakaszának kötelező ellenőrzései; a `P1` után az `E1`–`E4`, a `P2` után az `E7` kézi része a scratchpadben (a `de10faf`-os telepítéshez: `git worktree add --detach <scratch>/old de10faf`).
4. Ha a gyűjtés az `--uninstall` előtt a projektbe írna (`E3` piros), állj meg, és kérdezz — az `L23.1-D4` ekkor nem hajtható végre írás nélkül.
5. A `P3` előtt mérd meg a `list-format-check.py` tévedéseit a promptok szövegén és a fixture állapotainak artefaktumain (`tests/states/`): ha egy jelölő-alak sok hamis találatot ad, állj meg, és kérdezz a mintáról, mielőtt a kaput élesíted.
6. A `P9`-ben: a token nélküli záró teszt (6.1: `--type full --level 0 --level 1 --level 1p`); az azonosító, a számolt és a ténylegesen futott hatókör a Naplóba; piros futással nem zárható. A teljes `--auto` csak a Felhasználó kérésére.

## 9. Dokumentáció

Mérve: `grep -rn -i "régi telepítés\|fájllista nélkül\|old installation\|without a file list\|ütköző fájl\|conflicting file\|Nincs mit eltávolítani\|github/instructions\|instruction list\|agents/skills"` (az utolsó három minta a 2. validálási kör bővítése) a `docs/hu`, `docs/en`, a nyitólapok, az `ale-spec-directory-structure.md`, a `framework-development.md` és a meta-prompt fölött (2026-10-13).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/installation.md`, `docs/en/installation.md` | „Újratelepítés: a fájllista, a módosított és az ütköző fájlok” — a „Régi, fájllista nélküli telepítésnél” bekezdés (`:93`) | a régi telepítés két alakja: van nyilvántartás fájllista nélkül, **vagy** nincs nyilvántartás, de legalább öt keretfájl a keret-mappákban; a figyelmeztetés a saját skillekről, ágensekről; copilotnál a `.github/instructions/as-*.instructions.md` fájlok is; a másik platformmal közös `.agents/skills` nincs a törlendők között, ezt egy sor jelzi | `L23.1-D1`, `L23.1-D3` |
| ugyanott | az „ütköző fájl” felsorolás-pont (`:89`) | egy félmondat: ha nyilvántartás nincs, és öt vagy több ilyen fájl áll a keret-mappákban, a telepítő régi telepítésnek veszi | `L23.1-D1` |
| `docs/hu/upgrade.md`, `docs/en/upgrade.md` | Hibaelhárítás — a „Régi telepítés (nincs fájllista) …” sor (`:31`) | ok: a nyilvántartás nélküli régi telepítés is; teendő: a saját skillek, ágensek kimentése a törlés előtt; copilotnál a `.github/instructions/as-*.instructions.md` fájlok is; a közös `.agents/skills` egy másik telepített platformé is lehet, ilyenkor nem törlendő | `L23.1-D1`, `L23.1-D3` |
| `docs/hu/installation.md`, `docs/en/installation.md` | a Copilot-pont: a `copilot instruction list` ellenőrzés (`:132` hu, `:131` en) | nem változik — a telepítés utáni ellenőrzés; a régi alak felismerése a `:93` bekezdésbe kerül (mérve) | — |
| ugyanott, és `ale-spec-directory-structure.md` | a Codex és az Antigravity közös `.agents/skills` mappája (`installation.md:137` hu, `:136` en; `ale-spec-directory-structure.md:229`) | egy félmondat: a régi telepítés üzenete a másik, telepített platform közös mappáját nem sorolja törlendőként, csak megnevezi | `L23.1-D3` |
| `docs/hu/centralized-ci.md`, `docs/en/centralized-ci.md` | a `--selftest` Copilot-ellenőrzése (`:505`) | nem változik — a statikusan betöltött instruction-fájlt a CI-ágens önellenőrzése keresi, a telepítő régi ágától független (mérve) | — |
| ugyanott | a „Nincs mit eltávolítani” sor (`:36`) | ok pontosítva: nincs telepítés **és** nincs keret-alakú régi telepítés sem; az utóbbira a régi telepítés sora | `L23.1-D4` |
| ugyanott | Hibaelhárítás — „a centralizált pipeline megállt a telepítésnél” sor (`:32`) | a teendő a saját skillek, ágensek kimentésével bővül („a régi keret-mappák törlése” előtt) — a validálás mérése | `L23.1-D3` |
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
| `docs/hu/quality-gates.md`, `docs/en/quality-gates.md` | az „Írás-hatókör kapu (write-scope-check.py)” után (`:135` hu, `:134` en) | új szakasz: „Felsorolások egymás alatt (list-format-check.py)” — mit mér, mikor fut (a fázis-záró commit előtt, csak az új sorokon), mit kell tenni egy megállásnál, egy ❌ / ✅ példa; No-VCS projektben a kapu nem fut, ott a blokk szövege a szabály | `L23.1-D7`, `L23.1-D9`, `L23.1-D10` |
| `docs/hu/full-flow.md`, `docs/en/full-flow.md` | a fázis-záró `phase-commit.py` leírása (`:189` / `:188`) | a commit előtti ellenőrzések sora a felsorolás-kapuval bővül | `L23.1-D10` |
| `docs/hu/skills-and-agents.md`, `docs/en/skills-and-agents.md` | — | nem változik — skillenkénti blokklista nincs, a `:98` a frontmatter `shared` mezőjének általános leírása (mérve, a 2. validálási kör) | — |
| `docs/hu/troubleshooting.md`, `docs/en/troubleshooting.md` | „Tünet, ok, teendő” és a Szójegyzék (`:7`, `:33`) | egy sor a `pcm_list_format` megállásra; ha a kimenet `LS1`-et mutat, a Szójegyzékbe is (`DG12`) | `L23.1-D10` |
| `ale-spec-directory-structure.md` | a közös blokkok táblája (`:107`, `artifact-voice.md` mellé) | új sor: `list-format.md` (`LS1`), a beemelők listájával | `L23.1-D8` |
| ugyanott | a scriptek táblája (`:151` `phase-commit.py`, `:157` `write-scope-check.py` mellé) | új sor: `list-format-check.py`; a `phase-commit.py` sora az új lépéssel | `L23.1-D9`, `L23.1-D10` |
| `docs/hu/cycle-artifacts.md`, `docs/en/cycle-artifacts.md` | a kérdés-nyilvántartó mintája (`:237-239`) | az új, egymás alatti kérdés-alak (a fejsor, alatta a lehetőségek és a javaslat) | `L23.1-D11` (Q10) |
| ugyanott | az artefaktumok leírása, a kérdés-minta kivételével | nem változik — a formát nem írja le (mérve) | — |
| `improvements/meta-improve-prompts.md` | a `lang` blokkok táblája, a `questions.md` sora (`:230`) | `list23.1` jelöléssel: a lehetőségek és a javaslat a kérdés alatt, egymás alatt | `L23.1-D11` (Q10) |
| `improvements/meta-improve-prompts.md` | a scriptek bekezdése (`:136-190`) és a közös blokkok táblája (`:208`) | `list-format-check.py` és `list-format.md` (`LS1`) egy-egy sora, `list23.1` jelöléssel; a `phase-commit.py` leírásában az új lépés | `L23.1-D8`–`D10` |
| `improvements/framework-development.md` | — | nem változik (a keret fejlesztési folyamatát nem érinti; mérve) | — |
| `README.md`, `README-HU.md` | a telepített scriptek bekezdése (`:166`, „42 Python-fájl … 37 önálló script”) | „43 Python-fájl (38 önálló script)” — az új `list-format-check.py` települ (a validálás mérése) | `L23.1-D9` |

**3. téma** — mérve: `grep -rn "input-from-prev\|újranyit\|reopen\|vissza a 02\|back to 02\|analyze-gate-check\|cycle-status"` ugyanazon a fán (2026-10-13; az utolsó két minta a validálás bővítése).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/cycle-artifacts.md`, `docs/en/cycle-artifacts.md` | „Fázisok közötti átadás (`*-input-from-prev.md`)” (`:46` és a tábla `:52-60`) | új alszakasz vagy két új sor: a `spec-input-from-next.md`, `plan-input-from-next.md` — ki írja, ki fogyasztja, mikor (csak a tervezési szakaszban), a tétel alakja, a küldő parancsa; a két csatorna határa (előre / vissza); a küldő a tételt és a saját félkész dokumentumát nem commitolja, a fogadó zárócommitja viszi — addig ne commitold és ne dobd el (Q14) | `L23.1-D12`–`D15` |
| ugyanott | a fájl-lista (`:18-21`) | a két új fájl | `L23.1-D12` |
| `docs/hu/full-flow.md`, `docs/en/full-flow.md` | az átadás leírása (`:217` hu, `:216` en) és a tervezési fázisok visszalépése | egy bekezdés: ha egy későbbi tervezési fázis hiányt talál, beírja a célfázis `*-input-from-next.md`-jébe, és parancsot ad; a célfázis újranyit, majd visszaküld | `L23.1-D14`, `L23.1-D15` |
| `docs/hu/skills-and-agents.md`, `docs/en/skills-and-agents.md` | a skillek táblája, a `/as-write-spec` … `/as-write-tasks` sor Bemenet és Kimenet cellája (`:13-16`) | a `spec-input-from-next.md` / `plan-input-from-next.md` a küldő kimenetében és a fogadó bemenetében | `L23.1-D12`, `L23.1-D13` |
| `docs/hu/troubleshooting.md`, `docs/en/troubleshooting.md` | „Tünet, ok, teendő” tábla (`:7-32`) és a Szójegyzék | egy sor: „a fázis azt mondja, a dokumentum kész, de egy későbbi fázis visszaküldött” → a `*-input-from-next.md` nyitott tétele és a parancs; az `NX4` a Szójegyzékbe (a kapu kimenetében látszik) | `L23.1-D15`, `L23.1-D16` |
| `docs/hu/quality-gates.md`, `docs/en/quality-gates.md` | „A terv kapui és a drift őrei” (`:148` hu / `:147` en; az `analyze-gate-check.py` módonkénti ellenőrzései, pl. `:183`, `:186` hu / `:182`, `:185` en) | a visszaküldött tétel kapuja (`NX4`): mikor állít meg, melyik módban (`--plan-code-only`: a `02`-nek és a `03a`-nak szóló tétel; `--plan-only` és a teljes mód: minden; a `--paths-only`, `--temp-only`, `--report-only`, `--rerun-check` módban nem fut), mi a teendő | `L23.1-D16` |
| `docs/hu/lightweight-flow.md`, `docs/en/lightweight-flow.md` | az átadás említése (`:72`) | nem változik — a quick-flow nem kap visszaküldést (mérve) | — |
| `ale-spec-directory-structure.md` | a ciklus mappájának fájljai (`:327-330`), a közös blokkok táblája (`:95` körül), a scriptek táblája (`analyze-gate-check.py`, `cycle-status.py`) | a két új fájl; az `input-from-next.md` blokk (`NX1`–`NX5`); a két script új ága | `L23.1-D12`, `L23.1-D13`, `L23.1-D16` |
| `improvements/meta-improve-prompts.md` | a közös blokkok táblája, a `commit-no-ask.md` sora (`:218`, „PC3: …”) | `list23.1` jelöléssel: a PC3 kivétele — nyitott `*-input-from-next.md` tétel mellett a ciklus-mappa változásai (a tétel és a küldő félkész dokumentuma) a munkafában maradnak | `L23.1-D14` (Q13, Q14) |
| `ale-spec-directory-structure.md` | a közös blokkok táblája, a `commit-no-ask.md` sora (`:105`) | egy félmondat: a PC3 kivétele nyitott `*-input-from-next.md` tétel mellett (a tétel és a küldő félkész dokumentuma) | `L23.1-D14` (Q13, Q14) |
| `improvements/meta-improve-prompts.md` | a skillek táblája (`:107-108`), a közös blokkok táblája (`:219`) | az `input-from-next.md` sora; a `02`–`04` sorában a visszaküldés, `list23.1` jelöléssel | `L23.1-D12`–`D16` |
