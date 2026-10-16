# `list23.8` — a PR megnyitása egyetlen CI-futást indítson

> **Állapot:** `Specifikáció alatt` (2026-10-16) — a `09a` PR utáni commitja második CI-futást indít
> **Branch:** `improve-list23.8`
>
> A kör célja a Felhasználó szavaival (2026-10-16): *„két action is elindult most az egy szem PR-re”* — javító kör a `list23.7` után. A kiváltó eset: az `alespec-demo` PR #2 (`cycle-02: startup-log`) megnyitásakor két futás jött létre: `38881798008` (`opened`, fej `f0b1527` `cycle-02: 08-doc-sync`, 09:38:06) és `38881876338` (`synchronize`, fej `61e8675` `cycle-02: 09a-create-pr`, 09:38:49) — mindkettő indítója `berkiadamalerant`, nem a CI. A Felhasználó mindkettőt leállította. A kör ágába a Felhasználó kérésére a commitolatlan `improvements/jegyzet.md` is bekerült (a felvételi commitban). Kiinduló `main`: `4b5f9bb`.

## 1. A kör hatóköre

**Benne van:**

1. A `/as-create-pr` (`09a`) PR-nyitása egyetlen CI-futást indítson (a javítás iránya: `Q1`).
2. A `09a` hamis állítása, hogy a generált `cycle-status.md` „a PR linkjével” frissül (mérve: a `cycle-status.py` PR-linket nem ír, 2. szakasz).
3. A `cirm_078` / `cirm_079` (a CI-belépő CE1-ének „a PR head közben továbblépett” sora) igazítása, ha a `Q1` döntése szerint az „újabb push saját futást is indít” már nem igaz.
4. A dokumentáció, a T0 és a meta-prompt igazítása.

**Nincs benne:**

- a demó workflow-ja (`ALESPEC_REPO_REF: improve-list23.6` → `main`, „A PR ciklusa” lépés a kör elé) — a Felhasználó lépése (`-tasks.md` D.);
- a GitHub branch protection a demóban (mérve: privát repó ingyenes fiókon, `HTTP 403`: „Upgrade to GitHub Pro or make this repository public”) — a Felhasználó döntése, nem a keret dolga;
- a `09b` és a PR nélküli `09` push-ai (izolált úton nincs központi CI, ami indulna).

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

*(a `Q1` lezárása után)*

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| `Q1` | Hogyan nyíljon a PR egyetlen CI-futással? (a) a `cycle-status.py --write` és a commitja a push és a PR-nyitás **elé** kerül, a PR utáni commit megszűnik — egy push, egy `opened` esemény; a fej a fejlesztő valódi commitja marad, `[skip ci]` nélkül; (b) a PR utáni commit marad, `[skip ci]`-vel — a `synchronize` futás kimarad, de a PR feje egy `[skip ci]`-s commit, amelyen a projekt saját workflow-jai sem futnak; (c) mindkettő. | nyitva | | |

## 5. Végrehajtási csomagok

*(a `Q1` lezárása után)*

## 6. Elfogadási próbák

*(a `Q1` lezárása után)*

### 6.1 Tesztelés

*(a `Q1` lezárása után, a `framework-test` blokkal és a `--auto --dry-run` hatókörével)*

## 7. Napló

- 2026-10-16 — felvétel a Felhasználó kérésével, a `list23.7` beolvasztása után (`main` `4b5f9bb`); a két demó-futás, a `09a` sorrendje, a `cycle-status.py` és a demó PR utáni commitja mérve (2. szakasz). Új mérés: a `cycle-status.md` PR-linket nem tartalmaz — a `09a` PR utáni commitja csak a verzió-bélyeget vitte. A kör ágába a Felhasználó kérésére a commitolatlan `improvements/jegyzet.md` (+1 tétel) is bekerült.

## 8. Végrehajtási utasítás

*(a `Q1` lezárása után)*

## 9. Dokumentáció

*(a `Q1` lezárása után, `grep`-méréssel; az első mérés: `docs/hu/skills-and-agents.md:23` — az `/as-create-pr` sora: „frissített `cycle-status.md`”; `prompts/lang/{hu,en}/09-merge.md:115` — a záró üzenet: „a `cycle-status.md` frissítve”)*
