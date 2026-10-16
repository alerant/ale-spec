# `list23.8` — a PR megnyitása egyetlen CI-futást indítson

> **Állapot:** `Specifikáció alatt` (2026-10-16) — `Q1` → (a): a `09a` commitja a PR-nyitás elé kerül
> **Branch:** `improve-list23.8`
>
> A kör célja a Felhasználó szavaival (2026-10-16): *„két action is elindult most az egy szem PR-re”* — javító kör a `list23.7` után. A kiváltó eset: az `alespec-demo` PR #2 (`cycle-02: startup-log`) megnyitásakor két futás jött létre: `38881798008` (`opened`, fej `f0b1527` `cycle-02: 08-doc-sync`, 09:38:06) és `38881876338` (`synchronize`, fej `61e8675` `cycle-02: 09a-create-pr`, 09:38:49) — mindkettő indítója `berkiadamalerant`, nem a CI. A Felhasználó mindkettőt leállította. A kör ágába a Felhasználó kérésére a commitolatlan `improvements/jegyzet.md` is bekerült (a felvételi commitban). Kiinduló `main`: `4b5f9bb`.

## 1. A kör hatóköre

**Benne van:**

1. A `/as-create-pr` (`09a`) PR-nyitása egyetlen CI-futást indítson: a generált `cycle-status.md` és az `ale-spec.version` commitja a push és a PR-nyitás **elé** kerül, a PR utáni commit és push megszűnik (`Q1` = (a), `L23.8-D1`).
2. A `09a` hamis állítása, hogy a generált `cycle-status.md` „a PR linkjével” frissül (mérve: a `cycle-status.py` PR-linket nem ír, 2. szakasz).
3. Egy token nélküli T0-eset, amely a sorrendet a forrás-promptokon őrzi (`L23.8-D3`).
4. A dokumentáció és a meta-prompt igazítása.

**Nincs benne:**

- a demó workflow-ja (`ALESPEC_REPO_REF: improve-list23.6` → `main`, „A PR ciklusa” lépés a kör elé) — a Felhasználó lépése (`-tasks.md` D.);
- a GitHub branch protection a demóban (mérve: privát repó ingyenes fiókon, `HTTP 403`: „Upgrade to GitHub Pro or make this repository public”) — a Felhasználó döntése, nem a keret dolga;
- a `09b` és a PR nélküli `09` push-ai (izolált úton nincs központi CI, ami indulna);
- a `cirm_078` / `cirm_079` (a CE1 „a PR head közben továbblépett” sora) — mérve: az „újabb push saját futást is indít” a fejlesztő valódi push-ára továbbra is igaz, a `Q1` = (a) után a `09a` nem ad ilyen push-t (`L23.8-D2`);
- a `[skip ci]` a `09a`-ban — a `Q1` (b) / (c) útja, elvetve.

## 2. A mért állapot (2026-10-16, `main` `4b5f9bb`)

**A két futás** (`gh api repos/berkiadamalerant/alespec-demo/actions/runs`): `38881798008` `pull_request`, fej `f0b1527`, 09:38:06 (a PR 09:38:03-kor nyílt), indító `berkiadamalerant`; `38881876338` `pull_request`, fej `61e8675`, 09:38:49, indító `berkiadamalerant`, a workflow `concurrency` csoportja (`alespec-${{ github.event.pull_request.number }}`, `cancel-in-progress: false`) miatt `pending` volt. Mindkettő `cancelled`; a PR `OPEN`, a fején a workflow `always()` lépésének piros pipája (`alespec/review-and-test-runner failure`, 09:42:08). A demó workflow-ja még `ALESPEC_REPO_REF: improve-list23.6`-ről telepít — a futások a `list23.7` előtti CI-belépővel indultak (a 2. ok nem ebből jön).

**A `09a` sorrendje** (`prompts/skills-hu/09a-create-pr.md`, 140 sor; az `-en` pár azonos szerkezetű):

- 3. lépés (`:115-123`): `git push -u origin feature/cycle-NN-<cycle-name>`, majd `gh pr create …` → a GitHub `opened` eseménye (1. futás);
- 4/1. lépés (`:131-136`): `cycle-status.py … --write`, `git commit -m "cycle-NN: 09a-create-pr"` (a `cycle-status.md` és az `ale-spec.version`), `git push` → a nyitott PR-en `synchronize` (2. futás);
- a `09a` nem a `phase-commit.py`-on át commitol (a fázistábla kivétele: „a `09` család”, `prompts/scripts/phase-commit.py` docstring), így a `list23.7` `AS_CI_RUN` → `[skip ci]` szabálya ide nem ér el; a `push_evidence` védőhálója csak a CI-belépőé.

**A „PR linkjével” állítás hamis:** `grep -n -i "gh\b\|pr view\|url\|link" prompts/scripts/cycle-status.py` — a scriptben nincs `gh`-hívás és nincs PR-URL (a `link` találatok a validálási riport fájl-linkjei, `:890`, `:910`). A hamis mondat helyei: `prompts/skills-{hu,en}/09a-create-pr.md` `:13` (a frontmatter kimenet-listája), `:73` (a lépések áttekintése), `:131` (a 4/1. lépés címe).

**A demó PR utáni commitjának tartalma** (`gh api …/commits/61e8675`): egyetlen fájl, `specs/cycle-02-startup-log/ale-spec.version` +1 sor (`08-doc-sync: ale-spec v3.0.0+21 (snapshot, improve-list23.6 @ fc0d58f)`) — a `cycle-status.py --write` verzió-bélyege (`stamp_version`, `prompts/scripts/cycle-status.py:1039-1050`: a legutolsó lezárt fázis nevével, csak eltérő verziónál). A `cycle-status.md` nem változott. A PR utáni commitnak tehát nincs olyan tartalma, ami a PR megnyitásához kötődik. (A PR #1-ben nincs `09a` commit — az a PR kézzel nyílt.)

**A CI-belépő a továbblépett fejet tűri** (`prompts/ci/ci-run-review-merge.sh`, `ce1_workspace`): a `START_SHA` a távoli ág csúcsa; ha eltér az `AS_HEAD_SHA`-tól (a minta-pipeline-ok a `github.event.pull_request.head.sha`-t adják, `examples/CI-integration/github/github-pr-round.example.yml:86`, `…-antigravity.example.yml:104`), `cirm_078` + `cirm_079` figyelmeztetés: „ez a futás a frissebb állapotot értékeli; az újabb push saját futást is indít” — és fut tovább.

**A `[skip ci]` mellékhatása** (`docs/{hu,en}/centralized-ci.md`, a `list23.7` óta kimondva): a fej-commiton a repó **minden** workflow-ját kihagyja, a projekt saját CI-jét is — egy `[skip ci]`-s PR-fejen a projekt saját, kötelezőnek jelölt checkjei nem futnának.

**Tesztek:** a `09a`-nak token nélküli esete nincs (prompt, nem script); a T3-esete `tests/lib/t3cases.py:265` (`09a-create-pr`, `after-08`, a PR `OPEN` a csonkon) — a `claude` CLI-t hívja.

## 3. Döntések

- **`L23.8-D1` — a `09a` egyetlen push-sal nyitja a PR-t** (`Q1` = (a), a Felhasználó, 2026-10-16). A `prompts/skills-{hu,en}/09a-create-pr.md` 3. lépése („A PR megnyitása”) új sorrendben: **(1)** a generált ciklus-státusz — `cycle-status.py specs/cycle-NN-<cycle-name> --write` (a `python-cmd` blokkal, a mai 4/1. lépés szövegéből átemelve), és ha a `cycle-status.md` vagy az `ale-spec.version` változott, commit a ciklus ágára (`git commit -m "cycle-NN: 09a-create-pr"`, csak ez a két fájl; ha nincs változás, nincs commit); **(2)** az ág felküldése (`git push -u origin feature/cycle-NN-<cycle-name>`) — **egyetlen push**; **(3)** a PR létrehozása (`gh pr create` …, a mai 3/2.); **(4)** a mai 3/3. tilalom („A PR-t NE merge-eld …”), kiegészítve: a PR megnyitása után **ne commitolj és ne pusholj** a ciklus ágára — a PR-en minden push egy új CI-kört indít. A 4. lépés („Lezárás és átadás”) 1. pontja (a ciklus-státusz, a commit és a második `git push`) megszűnik; a 2–3. pont (a roadmap-hez nem nyúl; a PR linkje és a következő lépés) marad, újraszámozva. **A hamis állítás** („a `cycle-status.md` … a PR linkjével”) mindhárom helyen igazodik (`:13` a frontmatter kimenet-listája: „generált ciklus-státusz”; `:73` a lépések áttekintése: a 4. lépés „Átadás az `as-merge`-nek”, a 3. lépés a ciklus-státusszal; `:131` megszűnik a 4/1. ponttal). A `09-merge.md` `zaro-uzenet-create-pr` horgonya („A ciklus ága felküldve, a `cycle-status.md` frissítve”) igaz marad — nem változik. **Indok:** a GitHub a PR megnyitásakor az `opened`, minden további push-ra a `synchronize` eseménnyel indítja a workflow-t; a PR utáni commitnak nincs a PR-hez kötődő tartalma (2. szakasz), ezért a helye a push előtt van — így a PR feje a fejlesztő valódi commitja, és a projekt saját workflow-jai is lefutnak rajta (a `[skip ci]` ezt elvenné).
- **`L23.8-D2` — a CI-belépő nem változik.** A CE1 a továbblépett fejet ma is tűri (`cirm_078` / `cirm_079`), és a szövege a fejlesztő valódi push-ára igaz marad. A CI-ben futó `09a` (`ci-run-skill.sh as-create-pr`) ugyanazt a skill-szöveget kapja, tehát ott is egy push lesz.
- **`L23.8-D3` — token nélküli őr a sorrendre:** új `T0/static/pr-open-single-push` (`tests/lib/t0.py`, a `T0/static/*` mellé): mindkét forrás-fán (`prompts/skills-{hu,en}/09a-create-pr.md`) a kódblokkokban álló `git push` és `git commit` minden előfordulása a `gh pr create` sora **előtt** áll, és a `gh pr create` után nincs `git push` / `git commit`; a „PR linkjével” / „PR link” állítás a `cycle-status.md`-ről nem szerepel. A `09a` T3-esete (`tests/lib/t3cases.py:265`) változatlan (a PR `OPEN`), és nem fut (token).

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| `Q1` | Hogyan nyíljon a PR egyetlen CI-futással? (a) a `cycle-status.py --write` és a commitja a push és a PR-nyitás **elé** kerül, a PR utáni commit megszűnik — egy push, egy `opened` esemény; a fej a fejlesztő valódi commitja marad, `[skip ci]` nélkül; (b) a PR utáni commit marad, `[skip ci]`-vel — a `synchronize` futás kimarad, de a PR feje egy `[skip ci]`-s commit, amelyen a projekt saját workflow-jai sem futnak; (c) mindkettő. | lezárva (2026-10-16) | (a) — a Felhasználó: „(a)” | `L23.8-D1`, 1. szakasz, `P1`, `E1` |

## 5. Végrehajtási csomagok

- **`P1` — a `09a` sorrendje** (`D1`, `D3`): `prompts/skills-{hu,en}/09a-create-pr.md` (a 3. lépés új sorrendje, a 3/4. tilalom kiegészítése, a 4. lépés 1. pontjának törlése és az újraszámozás, a `:13` és a `:73` mondata); `tests/lib/t0.py` — `T0/static/pr-open-single-push` (a modul docstringjének listájában is).
- **`P2` — a referencia-jegyzék** (`python3 tests/run-framework-test.py --type smoke --level 0 --accept`; a telepített `as-09a-create-pr` és a `.alespec-docs/` változott oldalai) — a `P3` **után**, a `list23.7` tanulsága szerint (a doksi is települ).
- **`P3` — a dokumentáció** (9. szakasz, mindkét nyelven) és a meta-prompt.
- **`P4` — a próbák:** a záró keret-teszt (6.1); a demón a Felhasználó PR-nyitása (`-tasks.md` D.).

## 6. Elfogadási próbák

- **`E1`** — a `09a` (hu + en) 3. lépésében a sorrend: `cycle-status.py --write` → commit → `git push -u` → `gh pr create`; a `gh pr create` után nincs `git commit` / `git push` (`awk` a két fájlon, és a `T0/static/pr-open-single-push` zöld); `grep -n "PR linkjével\|PR link" prompts/skills-{hu,en}/09a-create-pr.md` csak a 4. lépés „a PR linkje a felhasználónak” sorát adja; `lang-parity-check.py` default és `--strict` zöld.
- **`E2`** — a doksi söprése (9. szakasz): a `docs/{hu,en}/skills-and-agents.md` `/as-create-pr` sora és a `troubleshooting.md` új sora mindkét nyelven; `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check` zöld.
- **`E3`** — a demón (a Felhasználó lépése, a keret `main`-re állítása után): egy `/as-create-pr` → a PR-en **egy** futás (`opened`), `synchronize` futás nincs.
- **`E4`** — a záró keret-teszt zöld (6.1).

### 6.1 Tesztelés

A kör egy skill-prompt (`09a`, mindkét nyelven), a tesztkészlet egy T0-modulja (`tests/lib/t0.py`) és a dokumentáció változása. A javasolt terv **token nélküli**: T0 + T1 + T1′ (`--type full --level 0 --level 1 --level 1p`), a `list23.4`–`23.7` mintájára és a Felhasználó állandó szabálya szerint (a záró teszt T0 + T1 + T1′; T2/T3 csak kifejezett kérésre). A sorrendet az új `T0/static/pr-open-single-push` méri; a `09a` T3-esete (`09a-create-pr`, a `claude` CLI) nem fut, a viselkedés valódi próbája a demó PR-nyitása (`E3`, a Felhasználó lépése). A számolt `--auto` hatókör (a `tests/lib/t0.py` a teljes T0-t kéri, a `09a` a T2/T3-at) bővebb — a token nélküli részhalmaz fut, a Napló a számolt és a futott hatókört is rögzíti, a `can-merge` `--auto` feltételét a Felhasználó oldja fel. **A `--auto --dry-run` hatóköre** (`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list23.8.md`, 2026-10-16): T0; T1; T1′; T2: 1 skill (`09a-create-pr`), 0 subagent, öt platformon (`antigravity`, `claude`, `codex`, `copilot`, `cursor`); T3: 1 skill (`09a-create-pr`) — **638 eset, ~4,4 perc**; a terv token nélküli részhalmaza (T0 + T1 + T1′) fut, a T2 és a T3 `09a`-esetei (tokenek) nem.

```framework-test
type: auto
paths:
  - prompts/skills-hu/09a-create-pr.md
  - prompts/skills-en/09a-create-pr.md
  - tests/lib/t0.py
  - tests/golden/manifest.txt
  - docs/hu/skills-and-agents.md
  - docs/en/skills-and-agents.md
  - docs/hu/troubleshooting.md
  - docs/en/troubleshooting.md
  - docs/hu/centralized-ci.md
  - docs/en/centralized-ci.md
  - improvements/meta-improve-prompts.md
extra: []
skip_exemptions: []
refresh_states: []
```

## 7. Napló

- 2026-10-16 — felvétel a Felhasználó kérésével, a `list23.7` beolvasztása után (`main` `4b5f9bb`); a két demó-futás, a `09a` sorrendje, a `cycle-status.py` és a demó PR utáni commitja mérve (2. szakasz). Új mérés: a `cycle-status.md` PR-linket nem tartalmaz — a `09a` PR utáni commitja csak a verzió-bélyeget vitte. A kör ágába a Felhasználó kérésére a commitolatlan `improvements/jegyzet.md` (+1 tétel) is bekerült.
- 2026-10-16 — `Q1` lezárva: (a) — a commit a PR-nyitás elé kerül (`D1`); a CI-belépő nem változik (`D2`); token nélküli őr a sorrendre (`D3`); a csomagok, a próbák, a tesztelés és a dokumentáció kitöltve.

## 8. Végrehajtási utasítás

1. A sorrend: `P1` → `P3` → `P2` → `P4` (a referencia-jegyzék a doksi után, mert a `.alespec-docs/` is települ); csomagonként egy commit (`feat|fix|docs: improve-list23.8 Pk — <félmondat>`), a `-tasks.md` pipájával és egy Napló-sorral.
2. Minden commit előtt a kötelező ellenőrzések (`improvements/framework-development.md` 1.); a `P1` után a T0 (`--type smoke --level 0`; a `P2` előtt a referencia-jegyzék eltérése várt); a bukott T0-esetek munkamappáit (`/tmp/alespec-ft-*`) minden futás után törölni kell.
3. Új kiírt szöveg nincs (a T0-eset hibaüzenete a tesztkészleté, nem a terméké).
4. Tokent használó próba nem fut; a demó PR-nyitása a Felhasználóé.

## 9. Dokumentáció

Mérés (2026-10-16): `grep -rn "as-create-pr\|09a\|cycle-status.md" docs/hu docs/en README.md README-HU.md ale-spec-directory-structure.md improvements/framework-development.md improvements/meta-improve-prompts.md`, és `grep -rn "PR link"` ugyanott.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/skills-and-agents.md` · `docs/en/skills-and-agents.md` | az `/as-create-pr` sora (`:23`) | a kimenet mellé: a `cycle-status.md` a push előtt commitolva, a PR egyetlen push-sal nyílik (egy CI-futás) | `D1` |
| `docs/hu/troubleshooting.md` · `docs/en/troubleshooting.md` | a CI-sorok mellé (a `list23.7` „második, jobok nélküli futás” sora után) | új sor: „A PR megnyitásakor két futás indult (mindkettő indítója te)” → régi keret: a `/as-create-pr` a PR után még egyszer pusholt; újratelepítés, a fölösleges futás leállítható | `D1` |
| `docs/hu/centralized-ci.md` · `docs/en/centralized-ci.md` | a bevezető (`:22`, a `/as-create-pr` mondata) | „felküldi az ágat és megnyitja a PR-t” → egyetlen push-sal (a ciklus-státusz a push előtt commitolva), így a PR megnyitása egy kört indít | `D1` |
| `prompts/lang/{hu,en}/09-merge.md` | `zaro-uzenet-create-pr` (`:115`) | **nem érintett** (mérve: „a `cycle-status.md` frissítve” a push előtt is igaz) | — |
| `docs/{hu,en}/full-flow.md`, `process-diagram.md`, `cycle-artifacts.md`, `conventions.md`, `quality-gates.md` · `README.md` · `README-HU.md` · `ale-spec-directory-structure.md` | — | **nem érintett** (mérve: a `09a` lépéseinek sorrendjét és a PR utáni commitot nem írják le) | — |
| `improvements/framework-development.md` | — | **nem érintett** (mérve) | — |
| `improvements/meta-improve-prompts.md` | a `09a` sora (`:117`), „A promptok aktuális állapota” | `list23.8`-bejegyzés: egy push, a PR utáni commit megszűnt, a „PR linkjével” állítás javítva, `T0/static/pr-open-single-push` | mind |
