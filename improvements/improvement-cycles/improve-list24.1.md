# `list24.1` — A ciklusvég megállási oka: az ujjlenyomat nélküli kör

> **Állapot:** `Specifikáció alatt` (2026-10-20) — a specifikáció kész, validálásra vár
> **Branch:** `improve-list24.1`
>
> **A cél** (a Felhasználó, 2026-10-20): *„a pr-round.py fresh/skip megállási üzenete ismerje fel az
> ujjlenyomat nélküli (régebbi keret-verzióval készült) kört, és mondja ki, hogy az újratelepítés után
> egyszer újra kell validálni.”* Forrás: a `flowx-token-exchange-java` projekt
> `cycle-10-dev-e2e-rest-tests` ciklusa — a list24 újratelepítése (`main` `b10e609`) után is „a helyi
> kör nem tiszta munkafán futott (dirty: true, ef9ae2731591)” üzenettel állt meg, mert a `round-01`…`05`
> `results.json`-ja `code_fingerprint` nélkül készült (a gitignore-olt `test-runs/` miatt a régi
> `framework_files.py` nem számolt ujjlenyomatot — a list24 javította). Az újratelepítés a scriptet
> javította, a már elkészült köröket nem.
>
> Kiinduló pont: `main` `b10e609`.

## 1. A kör hatóköre

**Benne van:**

- a `pr-round.py` megállási oka, ha a zöld kör `results.json`-ja **ujjlenyomat nélküli** — a `fresh`
  (PR nélküli ciklusvég, `09`) és a `skip` (a PR-kör kihagyása, `09b`, CI) mindkét ága: a `dirty: true`
  kör és a kör óta változott kód;
- a megállás mellé egy sor arról, hogy a mostani telepítés számol-e ujjlenyomatot (és így a következő
  validálás után a ciklusvég átmegy-e);
- a `07` belépője (`validate-gate-check.py --stage start`) figyelmeztet (nem állít meg), ha a ciklus
  legutóbbi zöld köre ujjlenyomat nélküli (Q1);
- T0-esetek, a nyelvi tábla (hu, en), a dokumentáció (9. szakasz).

**Nincs benne:**

- a döntés maga — mikor érvényes egy kör — **nem változik**: ujjlenyomat nélkül a ciklusvég továbbra is
  a régi szabállyal mér, és megáll; csak az ok és a teendő szövege pontosabb;
- a régi körök utólagos „érvényesítése” (egy ujjlenyomat utólag nem állítható elő a kör kódjáról);
- a `07` belépőjének megállítása — a belépő csak figyelmeztet (Q1, `L24.1-D4`).

## 2. A mért állapot (2026-10-20, `main` `b10e609`)

**A megállás két útja** (`prompts/scripts/pr-round.py`):

- `_round_clean()` (`:235–242`): `data.get("dirty") and not _round_fingerprint(data)` →
  `prr_run_dirty` — „RUN: a helyi kör nem tiszta munkafán futott (dirty: true, {v1})”; a `skip`
  (`cmd_skip`, `:282–285`) és a `fresh` (`fresh_decision`, `:440–442`) is ezt hívja;
- a kör óta változott kód, ujjlenyomat nélkül: `fresh` → `prr_fresh_code_changed` (`:465–468`), `skip`
  → `prr_run_code_changed` (`:296–300`) — ez a javító hurok utáni, a `07` commitjával behozott
  javításokra is így áll meg, ha a kör tiszta munkafán futott;
- ujjlenyomatos körnél (`_round_fingerprint` nem `None`) a döntést az ujjlenyomat hozza (`:459–464`,
  `:288–295`) — ez a list23.9 (#11) szabálya, nem változik.

A `fresh` a megállást `prr_fresh_validate`-tel adja: „STOP: a fő ág be van hozva, de utána nincs
érvényes zöld validálás: {reason}” + a teendő-lista (`/as-validate` → `/as-doc-sync` →
`/as-merge-deploy-test`).

**A reprodukció** (a projektben, a `main` `b10e609`-ből telepítve, csak olvasva): `pr-round.py fresh
specs/cycle-10-dev-e2e-rest-tests` → „STOP: … a helyi kör nem tiszta munkafán futott (dirty: true,
ef9ae2731591)”; a `round-05/results.json` `dirty: true`, `code_fingerprint: null`; a projekt munkafáján
a telepített `framework_files.worktree_fingerprint()` **most már** számol (`383bb8ec530b…`). A teendő
helyes, de az ok félrevezető: a Felhasználó az újratelepítés után a hiba javulását várta.

**A doksi már tudja a teendőt:** `docs/hu/troubleshooting.md:26` (és az `en` párja): „Régi keretnél a
javító hurok utáni megállásra: telepítsd újra a keretet — a következő validálás már ujjlenyomatot ír.”
— az üzenet ezt nem mondja ki, így a Felhasználó nem tudja, hogy ez az ő esete.

**A T0:** `T0/scripts/pr-round/fresh-after-fix-loop` (`tests/lib/t0scripts.py:1207–1236`) utolsó esete
az ujjlenyomat nélküli, `dirty: true` kör — ma a `dirty: true` szöveget várja; a `skip-after-fix-loop`
a `skip` ágat méri.

**A `07` belépője** (`validate-gate-check.py --stage start`, `:151`, `:483`, `:524`, `:590`, `:665`)
a kör-mappák állapotát nézi; nem-megállító sora a `Report.info` (`:126`) — az ujjlenyomatról ma nem
mond semmit.

**A `run-tests.py`** a list24 óta figyelmeztet, ha egy git-tárolóban nem számolható ujjlenyomat
(`rt_no_fingerprint`) — ez a következő körökre szól, a már elkészült körre nem.

## 3. Döntések

- **`L24.1-D1` — Az ujjlenyomat nélküli kör saját okot kap.** Ha a zöld kör `results.json`-jában
  nincs `code_fingerprint`, a megállás oka ezt mondja ki, a régi szöveg helyett:
  - `dirty: true` mellett: a kör ujjlenyomat nélkül készült (régebbi keret-verzióval, vagy az
    ujjlenyomat nem volt számolható), és nem tiszta munkafán futott — ujjlenyomat nélkül nem
    dönthető el, hogy a validált kód a mostani-e (a javító hurok commitolatlan javításai sem
    igazolhatók); **egyszer újra kell validálni**;
  - a kör óta változott kód mellett: ugyanez az ok, kiegészítve, hogy a változás lehet a javító
    hurok javítása is, de ujjlenyomat nélkül ez nem igazolható.

  A `fresh` és a `skip` ugyanazt a két új kulcsot használja (a `skip` `RUN:` előtaggal, mint ma); a
  teendő-lista nem változik.
- **`L24.1-D2` — A mostani telepítés állapota egy sorban.** A megállás alatt egy sor: ha a mostani
  `framework_files.worktree_fingerprint()` a munkafán számol, „a mostani keret számol ujjlenyomatot: a
  következő validálás után a ciklusvég ezen nem áll meg”; ha nem, „a mostani keret sem számol
  ujjlenyomatot — jelentsd: `/as-report-alespec-issue`” (a list24 `rt_no_fingerprint` párja).
- **`L24.1-D4` — A `07` belépője figyelmeztet (Q1).** A `validate-gate-check.py --stage start` a kör
  mappájában (`--folder`, alapból `validate`) a legutóbbi lezárt zöld teljes kör `results.json`-ját
  nézi: ha nincs benne `code_fingerprint`, egy `info` sort ad (nem állít meg) — a kör ujjlenyomat
  nélkül készült, a ciklusvég nem fogadja el; ez a validálás új, ujjlenyomatos kört ír (a D2 sora
  szerint: ha a mostani keret számol). Ujjlenyomatos vagy hiányzó kör mellett nincs sor.
- **`L24.1-D3` — A döntés nem változik.** Csak a megállás szövege; az exit-kódok, a `kind`
  (`validate`) és a teendő-lista ugyanaz. Ujjlenyomatos körnél semmi nem változik.

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| Q1 | Jelezze-e már a `07` belépője (`validate-gate-check.py --stage start`), hogy a ciklus korábbi zöld köre ujjlenyomat nélküli? | lezárva (2026-10-20) | **(b) igen, figyelmeztessen**, ne állítson meg; az ajánlás (a: csak a ciklusvég) elutasítva | `L24.1-D4`, `P1`, `E7` |

## 5. Végrehajtási csomagok

- **`P1` — A megállási ok és a `07` belépője** (`L24.1-D1`–`D4`). `pr-round.py`: az ujjlenyomat nélküli kör két útjának
  saját kulcsai (`_round_clean` és a `fresh`/`skip` kódváltozás-ága), a D2 sora; `status-keys.json`
  (hu, en). T0: a `fresh-after-fix-loop` utolsó esete az új okot várja (és a régi szöveg nem áll
  benne), új eset a `skip` ujjlenyomat nélküli `dirty: true` körére és a kód-változásos útra, a D2 két
  ágára (számol / nem számol — egy gitignore-olt, létező kizárt mappával a régi viselkedés nem
  állítható elő, ezért a „nem számol” ág egy nem git-tárolóban vagy egy `None`-t adó csonkkal).
  `validate-gate-check.py --stage start`: a D4 `info` sora; T0-eset (ujjlenyomat nélküli zöld kör →
  a sor, `exit 0`; ujjlenyomatos kör → nincs sor).
- **`P2` — Dokumentáció** (9. szakasz) és a meta-prompt összefoglalója.
- **`P3` — Záró futás.** `python3 tests/run-framework-test.py --auto --plan
  improvements/improvement-cycles/improve-list24.1.md`.

## 6. Elfogadási próbák

- **`E1`** — ujjlenyomat nélküli, `dirty: true` zöld kör: a `fresh` `exit 1`, a kimenetben az új ok
  (a kör ujjlenyomat nélkül készült, egyszer újra kell validálni) és a teendő-lista; a régi „nem tiszta
  munkafán futott” mondat egyedül nem áll; ugyanez a `skip`-re (`RUN:`).
- **`E2`** — ujjlenyomat nélküli, tiszta kör, utána kódváltozás: a `fresh` és a `skip` az új okot adja.
- **`E3`** — ujjlenyomatos körnél a kimenet változatlan (a meglévő `pr-round/*` T0-esetek zöldek).
- **`E4`** — a D2 sora: számoló munkafán „számol”, nem számolón a jelentés parancsa.
- **`E7`** — a `07` belépője: ujjlenyomat nélküli legutóbbi zöld kör mellett a `--stage start` kimenetében
  a D4 sora, és nem állít meg (`exit 0`, ha más nem bukik); ujjlenyomatos körnél nincs sor.
- **`E5`** — a projekt reprodukciója a forrás scriptjével (csak olvasva): a `flowx-token-exchange-java`
  `cycle-10-dev-e2e-rest-tests`-en a `pr-round.py fresh` az új okot és a „számol” sort adja, a
  `validate-gate-check.py --stage start` a D4 sorát.
- **`E6`** — a kötelező ellenőrzések zöldek: `lang-parity-check.py` (+ `--strict`), `docs-tree-check.py`,
  `product-text-check.py --check`, `improvement-status.py --check`.

### 6.1 Tesztelés

A kör egy script üzenetét és a hozzá tartozó T0-eseteket változtatja; a döntés nem változik. A
tokenmentes rétegek (T0 + T1 + T1′) bizonyítják: a T0 `pr-round/*` esetei mérik a két utat és a D2
sorát, a referencia-jegyzék a script és a `lang-keys.json` szándékolt változását. A végigfutás nem
kell: a ciklusvég ujjlenyomatos körrel fut, amelyet ez a kör nem érint. Skip-felmentés nincs.

```framework-test
type: auto
skip_exemptions: []
```

`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list24.1.md`
(2026-10-20):

```text
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list24.1.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 608; becsült idő: 4.6 perc
```

## 7. Napló

- 2026-10-20 — felvétel a `main` `b10e609`-ről; a mérések (2. szakasz) és a reprodukció a projekten
  (csak olvasva); Q1 nyitva.
- 2026-10-20 — Q1 lezárva: (b) — a `07` belépője figyelmeztet, nem állít meg (`L24.1-D4`, `P1`, `E7`, a 9.
  szakasz egy sora); a dry-run ideje kiigazítva (4,6 perc).

## 8. Végrehajtási utasítás

1. Csak validálás (`/asdev-validate-improvement improve-list24.1`) és a Felhasználó jele után.
2. Sorrend: `P1` → `P2` → `P3`; csomagonként egy commit (`fix|docs: improve-list24.1 Pk — …`), a
   `-tasks.md` pipája és a Napló sora ugyanabban.
3. Csomagonként a tokenmentes szintek zöldek (`--type auto --level 0|1|1p`); a referencia-jegyzék
   szándékolt változása `--type auto --level 0 --accept`, a Naplóban megindokolva.
4. **Megállás:** ha egy próba szerint a döntés (L24.1-D3) mégis változna, vagy egy `L24.1-D*`-on kívüli
   döntés kell.
5. A zárás: `Végrehajtás kész`, az állapot-tábla újragenerálva.

## 9. Dokumentáció

Mérés: `grep -rnE 'pr-round.py fresh|nem tiszta munkafán|clean worktree|ujjlenyomat|fingerprint'` a
`docs/hu`, `docs/en` fán, a nyitólapokon, az `ale-spec-directory-structure.md`-ben, a
`framework-development.md`-ben és a meta-promptban (2026-10-20).

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/troubleshooting.md`, `docs/en/troubleshooting.md` | `:26` — „Az `/as-merge-deploy-test` a deploy előtt megáll” sor | a tünet oszlopba az új ok szövege („a kör ujjlenyomat nélkül készült”); a teendőben: az újratelepítés után egyszer újra kell validálni, a régi körök nem érvényesíthetők utólag | `L24.1-D1`, `D2` |
| `docs/hu/conventions.md`, `docs/en/conventions.md` | `:97` — a PR nélküli ciklusvég mérése | egy mondat: ujjlenyomat nélküli körnél a megállás ezt nevezi meg, és a mostani telepítés állapotát | `L24.1-D1`, `D2` |
| `docs/hu/self-healing-loops.md`, `docs/en/self-healing-loops.md` vagy a `07` belépőjét leíró oldal | a `07` belépő-kapuja | egy mondat: a belépő figyelmeztet, ha a legutóbbi zöld kör ujjlenyomat nélküli — a végrehajtáskor a pontos helyet `grep`-pel kell kijelölni (a mérés a `pr-round.py fresh`-re szólt) | `L24.1-D4` |
| `docs/hu/centralized-ci.md`, `docs/en/centralized-ci.md` | `:357` — a PR-kör kihagyása | **nem érintett, mérve**: a kihagyás szabálya nem változik, az ok szövegét nem idézi | — |
| `docs/*/full-flow.md`, `quality-gates.md`, `alespec-sdlc.md`, `skills-and-agents.md`, `cycle-artifacts.md` | — | **nem érintett, mérve**: a `pr-round.py fresh`-t említik, az okok szövegét nem | — |
| `ale-spec-directory-structure.md` | — | **nem érintett, mérve** | — |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” | egy `list24.1` összefoglaló bekezdés | — |
| `improvements/framework-development.md`, `README.md`, `README-HU.md` | — | **nem érintett, mérve** | — |
