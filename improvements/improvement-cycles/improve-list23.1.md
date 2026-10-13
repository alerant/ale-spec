# `list23.1` — A nyilvántartás nélküli régi telepítést a telepítő régi telepítésnek ismeri fel, ne idegen ütközésnek

> **Állapot:** `Specifikáció alatt` (2026-10-13) — a három kérdés lezárva, validálásra vár
> **Branch:** `improve-list23.1`
>
> **A cél** (a Felhasználó, 2026-10-13, a `brainstorm: 01` beszélgetésből): az `ale-spec-demo` újratelepítésekor 43 keretfájl *„Ütköző fájlok — nem a keret telepítette őket”* címmel jelent meg — *„Mi ez, és mit kellene tennie a telepítőnek.”* A beszélgetés vágása: *„a nyilvántartás nélküli régi telepítést a telepítő régi telepítésnek ismerje fel, ne idegen ütközésnek.”*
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
- a dokumentáció mindkét nyelven (9. szakasz).

**Nincs benne:**

- automatikus átvétel vagy migrálás, hash nélküli felülírás (a brainstorm 2. alternatívája — a keret elve szerint helyben módosított fájlt hash nélkül nem írunk felül);
- a régi keret neveinek (`analyzer.md`, `as-00-init-project` …) nyilvántartása a forrásban;
- az `install.sh` / `install.ps1` üzenetei — a shell az összesítő sor `legacy` mezőjéből dönt, a listát és a figyelmeztetést a helper írja ki (mérve, 2.4).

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

## 3. Döntések

- **`L23.1-D1` — a jel: nyilvántartás nélkül, legalább 5 keret-nevű fájl a keret-mappákban → régi telepítés.** Ha a platform saját nyilvántartása hiányzik (`own is None`), és a telepítendő keretfájlok (`new_files`) közül legalább `LEGACY_MIN_FRAMEWORK_FILES = 5` már létezik a projektben, egyik másik nyilvántartás sem ismeri, és a `framework_folders(platform)` valamelyik mappájában áll (`agents`, skillek, `scripts`), a terv `legacy=True`, a `legacy_folders` a létező keret-mappák. Küszöb alatt marad a mostani ütközés-ág. *(Q1; mérve: a régi telepítés 39, a doksi saját-fájl példája 1.)*
- **`L23.1-D2` — egy közös segédfüggvény.** A számolás egy helyen áll (pl. `unregistered_framework_files(dest, platform, new_files, others)`), a `compute_plan` és az `uninstall` is ezt hívja; a küszöb egy nevesített állandó a helper elején, indokló megjegyzéssel.
- **`L23.1-D3` — a törlendő: az egész keret-mappák, és egy figyelmeztető sor.** A régi telepítés üzenete (telepítésnél és eltávolításnál, mindkét régi ágon) a mappák után kiírja: *„Ha ezekben a mappákban a projekt saját skilljei vagy ágensei is állnak, előbb mentsd ki őket.”* A pontos fájllista nem elég, mert a régi ágensek és a megszűnt skillek nevét a mai keret nem ismeri (2.2). *(Q2)*
- **`L23.1-D4` — az eltávolítás ugyanezzel a jellel.** Nyilvántartás nélkül az `--uninstall` is lefuttatja a gyűjtést (írás nélkül — a `COLLECT` alatt a `write_tracked` nem ír, `install-helper.py:1676-1686`), és a `L23.1-D1` jelére `PLAN missing=0 legacy=1` (a mappákkal és a figyelmeztetéssel); a jel nélkül marad a `missing=1`. A végrehajtásnak mérnie kell, hogy a gyűjtés a projekt egyetlen fájlját sem írja (`E3`). *(Q3)*
- **`L23.1-D5` — a tesztek.** Új T1-eset `T1-094` (bats + Pester, azonos azonosítóval, `# @case` sorral): (a) egy nyilvántartás nélküli, keret-alakú projekt (a mai telepítés után a nyilvántartás törölve, és 5+ keretfájl a helyén) → telepítés `exit 1` a régi telepítés üzenetével és a figyelmeztetéssel, semmit nem ír; (b) ugyanez `--uninstall`-lal → `legacy`, semmit nem töröl; (c) egy-négy saját, keret-nevű fájl nyilvántartás nélkül → a mostani ütközés-ág. A `T1-085` és a `T1-087` elvárt kimenete a figyelmeztető sorral bővül.

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| Q1 | Nyilvántartás nélkül miből ismerje fel a telepítő a régi keret-telepítést? (küszöb ≥ 5 / bármely script-egyezés / minden ütközés) | lezárva (2026-10-13) | küszöb: legalább 5 ütköző fájl a keret-mappákban | `L23.1-D1` |
| Q2 | A felismert régi telepítésnél mit soroljon fel törlendőként? (mappák + figyelmeztetés / pontos fájllista / mappák figyelmeztetés nélkül) | lezárva (2026-10-13) | a mappák, és egy figyelmeztető sor a saját skillekről, ágensekről | `L23.1-D3` |
| Q3 | Az `--uninstall` is ismerje fel? (igen, ugyanazzal a jellel / külön körben) | lezárva (2026-10-13) | igen, ugyanazzal a jellel | `L23.1-D4` |

## 5. Végrehajtási csomagok

- **`P1` — a helper** (`L23.1-D1`, `L23.1-D2`, `L23.1-D3`, `L23.1-D4`): `prompts/scripts/install-helper.py` — az állandó és a segédfüggvény; a `compute_plan` új ága; a `print_plan` és az `uninstall` figyelmeztető sora; a `main()`-ben nyilvántartás nélküli eltávolításnál a gyűjtés az `uninstall()` előtt, és a gyűjtött lista átadása. A modul elején álló docstring / a `compute_plan` docstringje a jellel bővül.
- **`P2` — a tesztek** (`L23.1-D5`): `tests/bats/install.bats` (`T1-094`, a `T1-085` és a `T1-087` elvárt kimenete), `tests/pester/install.Tests.ps1` (ugyanez).
- **`P3` — a dokumentáció** (9. szakasz): mindkét nyelven, a P1 viselkedése szerint.
- **`P4` — a kör zárása:** a keret-teszt a kör tervével (6.1), a Napló, a záró söprés, `Végrehajtás kész`.

## 6. Elfogadási próbák

- **`E1`** — a `de10faf`-os telepítésre (scratchpad, claude és antigravity) a mai `install-helper.py … --plan` összesítője `legacy=1 … conflicts=0`, a kimenet a meglévő keret-mappákat és a figyelmeztető sort sorolja; az `install.sh` `exit 1` a „Régi telepítés …” üzenettel.
- **`E2`** — egy friss projektben, nyilvántartás nélkül, egyetlen saját `.claude/agents/as-reviewer.md` mellett a terv `legacy=0 conflicts=1` (a küszöb alatt a mostani ág; a `T1-085` második fele zöld marad).
- **`E3`** — az `--uninstall` a `de10faf`-os telepítésen `legacy=1`-et ad, nem `missing=1`-et; a projekt fájljainak `sha256`-a a futás előtt és után azonos (a gyűjtés nem ír).
- **`E4`** — egy üres projektben az `--uninstall` továbbra is „Nincs mit eltávolítani” (`missing=1`).
- **`E5`** — `T1-094`, `T1-085`, `T1-087` zöld a bats-ban és a Pesterben; a `T0/completeness` zöld (az új eset a `# @case` sorral fedett).
- **`E6`** — a záró söprés: `grep -rn "nincs \`\"schema\": 2\`)\|no \`\"schema\": 2\`)" docs/` — a régi telepítés meghatározása mindenütt a nyilvántartás nélküli esetet is említi; a kötelező ellenőrzések (`lang-parity-check.py` + `--strict`, `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check`) zöldek.

### 6.1 Tesztelés

A kör a telepítő segédjét (`install-helper.py`) és a T1 tesztkészletet változtatja, prompt és skill nem változik. A futtató a helper miatt a **teljes mátrixot** számolja („a telepítő magja”); szűkebb terv nem adható, a bővebb fut. A kör viselkedését viszont a T0 (a 144 telepítés referencia-jegyzéke — a kiírt fájlok nem változnak, `--accept` nem kell) és a T1/T1′ (`T1-085`, `T1-087`, `T1-094`, bats és Pester) bizonyítja. A T2–T3 a skillek betöltését és viselkedését méri, ehhez a kör nem nyúl: a helper csak a terv és az eltávolítás ágában változik, a kiírt fájlok tartalmában nem.

**A záró teszt ezért token nélküli** (a Felhasználó állandó szabálya, a `list23` zárásával egyezően): `python3 tests/run-framework-test.py --type full --level 0 --level 1 --level 1p` (T0 + T1 + T1′, ~6 perc, LLM-hívás nélkül). Ez `dev` futás, a `can-merge` zöld `--auto` futást kér — **a beolvasztáskor ezt a feltételt a Felhasználó oldja fel**, a Naplóban rögzítve. A teljes `--auto` (T2/T3-mal) csak a Felhasználó kifejezett kérésére fut.

```framework-test
type: auto
paths:
  - prompts/scripts/install-helper.py
  - tests/bats/install.bats
  - tests/pester/install.Tests.ps1
  - docs/hu/installation.md
  - docs/en/installation.md
  - docs/hu/upgrade.md
  - docs/en/upgrade.md
  - docs/hu/centralized-ci.md
  - docs/en/centralized-ci.md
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
      tests/bats/install.bats, tests/pester/install.Tests.ps1: T0/T1 (a „mindig” sor);
      a docs/…, ale-spec-directory-structure.md, improvements/…: dokumentáció → a „mindig” sor
```

## 7. Napló

- 2026-10-13 — felvéve a `brainstorm: 01`-ből (`improvements/brainstorm/01-regi-telepites-utkozokent.md`), a `main` `9e9652e`-ről; a sorszám a Felhasználó döntése (`23.1`). A brainstorm tényei újramérve: a `de10faf`-os telepítésre a mai telepítő claude-on és antigravity-n is `conflicts=39`, `legacy=0`; az `--uninstall` „nincs telepítés”-t mond. A felvétel előtt a `main`-re került a `list24` / `list25` tervezete és a jegyzet (`9e9652e`, a Felhasználó kérésére); a `21-bugfix` ág (`6b65b10`, `ebf86e9`) nincs beolvasztva — hat fájlban ütközik, a Felhasználó dönt róla.
- 2026-10-13 — Q1, Q2, Q3 lezárva (`L23.1-D1`, `L23.1-D3`, `L23.1-D4`).

## 8. Végrehajtási utasítás

1. Csak validálás után (`/asdev-validate-improvement improve-list23.1`) és a Felhasználó jelére.
2. Sorrend: `P1` → `P2` → `P3` → `P4`; csomagonként egy commit (`fix: improve-list23.1 Pk — …`, a doksié `docs: …`), a `-tasks.md` pipája ugyanabban.
3. Minden commit előtt a `framework-development.md` 1. szakaszának kötelező ellenőrzései; a `P1` után az `E1`–`E4` próba a scratchpadben (a `de10faf`-os telepítéshez: `git worktree add --detach <scratch>/old de10faf`).
4. Ha a gyűjtés az `--uninstall` előtt a projektbe írna (`E3` piros), állj meg, és kérdezz — az `L23.1-D4` ekkor nem hajtható végre írás nélkül.
5. A `P4`-ben: a token nélküli záró teszt (6.1: `--type full --level 0 --level 1 --level 1p`); az azonosító, a számolt és a ténylegesen futott hatókör a Naplóba; piros futással nem zárható. A teljes `--auto` csak a Felhasználó kérésére.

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
