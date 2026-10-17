# `list23.8` — a PR megnyitása: egyetlen CI-futás, és centralizált úton nincs helyi `/as-merge`

> **Állapot:** `Végrehajtás alatt` (2026-10-17) — `P1`–`P3` kész; a záró keret-teszt hátra van
> **Branch:** `improve-list23.8`
> **Forrás:** https://github.com/berkiadamalerant/ale-spec/issues/10
>
> A kör célja a Felhasználó szavaival (2026-10-16): *„két action is elindult most az egy szem PR-re”* — javító kör a `list23.7` után. A kiváltó eset: az `alespec-demo` PR #2 (`cycle-02: startup-log`) megnyitásakor két futás jött létre: `38881798008` (`opened`, fej `f0b1527` `cycle-02: 08-doc-sync`, 09:38:06) és `38881876338` (`synchronize`, fej `61e8675` `cycle-02: 09a-create-pr`, 09:38:49) — mindkettő indítója `berkiadamalerant`, nem a CI. A Felhasználó mindkettőt leállította. A kör ágába a Felhasználó kérésére a commitolatlan `improvements/jegyzet.md` is bekerült (a felvételi commitban). **Bővítés** (a Felhasználó, 2026-10-16: *„vegyük bele ebbe a ciklusba ennek az issue-nak a javítását is”*): az issue #10 (`[DEMO-TIME]`, `alespec-issue`, `phase:as-create-pr`, `platform:antigravity`) — a `phase-close.py` a `09a` után centralizált SDD-ben is a `/clear` → `/as-merge` farkat adja, pedig ott a PR körét a CI viszi. Kiinduló `main`: `4b5f9bb`.

## 1. A kör hatóköre

**Benne van:**

1. A `/as-create-pr` (`09a`) PR-nyitása egyetlen CI-futást indítson: a generált `cycle-status.md` és az `ale-spec.version` commitja a push és a PR-nyitás **elé** kerül, a PR utáni commit és push megszűnik (`Q1` = (a), `L23.8-D1`).
2. A `09a` hamis állítása, hogy a generált `cycle-status.md` „a PR linkjével” frissül (mérve: a `cycle-status.py` PR-linket nem ír, 2. szakasz).
3. Egy token nélküli T0-eset, amely a sorrendet a forrás-promptokon őrzi (`L23.8-D3`).
4. **Az issue #10:** a `phase-close.py --phase 09a` az `SDD mode` szerint zár — `centralized` mellett parancs és `/clear` nélkül, egy tájékoztató sorral (a PR körét a CI viszi, a zöld pipa után a PR-t a fejlesztő olvasztja be); `isolated` mellett változatlanul `/as-merge` (`L23.8-D4`); a `09a` lezárásának szövege és a `09-merge.md` kézi tartalék-farka ezt kimondja (`L23.8-D5`).
5. A dokumentáció és a meta-prompt igazítása.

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
- a `09a` nem a `phase-commit.py`-on át commitol (a `PHASES` táblában, `prompts/scripts/phase-commit.py:118-141`, nincs `09` / `09a` / `09b` sor), így a `list23.7` `AS_CI_RUN` → `[skip ci]` szabálya ide nem ér el; a `push_evidence` védőhálója csak a CI-belépőé.

**A „PR linkjével” állítás hamis:** `grep -n -i "gh\b\|pr view\|url\|link" prompts/scripts/cycle-status.py` — a scriptben nincs `gh`-hívás és nincs PR-URL (a `link` találatok a validálási riport fájl-linkjei, `:890`, `:910`). A hamis mondat helyei: `prompts/skills-{hu,en}/09a-create-pr.md` `:13` (a frontmatter kimenet-listája), `:73` (a lépések áttekintése), `:131` (a 4/1. lépés címe).

**A demó PR utáni commitjának tartalma** (`gh api …/commits/61e8675`): egyetlen fájl, `specs/cycle-02-startup-log/ale-spec.version` +1 sor (`08-doc-sync: ale-spec v3.0.0+21 (snapshot, improve-list23.6 @ fc0d58f)`) — a `cycle-status.py --write` verzió-bélyege (`stamp_version`, `prompts/scripts/cycle-status.py:1039-1050`: a legutolsó lezárt fázis nevével, csak eltérő verziónál). A `cycle-status.md` nem változott. A PR utáni commitnak tehát nincs olyan tartalma, ami a PR megnyitásához kötődik. (A PR #1-ben nincs `09a` commit — az a PR kézzel nyílt.)

**A CI-belépő a továbblépett fejet tűri** (`prompts/ci/ci-run-review-merge.sh`, `ce1_workspace`): a `START_SHA` a távoli ág csúcsa; ha eltér az `AS_HEAD_SHA`-tól (a minta-pipeline-ok a `github.event.pull_request.head.sha`-t adják, `examples/CI-integration/github/github-pr-round.example.yml:86`, `…-antigravity.example.yml:104`), `cirm_078` + `cirm_079` figyelmeztetés: „ez a futás a frissebb állapotot értékeli; az újabb push saját futást is indít” — és fut tovább.

**A `[skip ci]` mellékhatása** (`docs/{hu,en}/centralized-ci.md`, a `list23.7` óta kimondva): a fej-commiton a repó **minden** workflow-ját kihagyja, a projekt saját CI-jét is — egy `[skip ci]`-s PR-fejen a projekt saját, kötelezőnek jelölt checkjei nem futnának.

**Az issue #10 a mai `main`-en** (a jelentés `v3.0.0+21`, `improve-list23.6 @ fc0d58f` verzióval készült; a mai `main`-en újramérve): a `prompts/scripts/phase-close.py` `main()` a `09a`-t egyik saját ágában sem kezeli, a végén a `full_flow_next` táblájára esik (`:471-474`), amelyben `"09a": (f"/as-merge input: @{c}", "as-merge")` áll (`:220`) — az `emit` ezzel a `pc_clear` sort és a parancs kódblokkját írja ki (`:357-367`). `grep -n "sdd\|SDD" prompts/scripts/phase-close.py` üres: az `SDD mode` mezőt a script nem olvassa. A `cycle_end_next` (`:226-237`) a `PR submission`-t olvassa (`doc_parsers.pr_submission`). Az `SDD mode` közös olvasója megvan: `doc_parsers.BOUND_FIELDS["sdd-mode"]` (`strict`, `isolated` · `centralized`, `:1503`) és `bound_field_value(key, conventions_path)` (`:1611`, `(érték, None)` vagy `(None, a hiba sora)`); a fázis belépője (`main-ahead-check.py` 1b., a `values_gate`) a hibás vagy hiányzó kötött értéken minden fázist megállít, tehát a `09a`-ig a mező érvényes. A `09a` záró üzenete (`prompts/lang/{hu,en}/09-merge.md` `zaro-uzenet-create-pr`, `:115`, a `list23.7` óta) szövegben már kimondja, hogy központosított úton a CI indítja a kört, és a beolvasztás a fejlesztőé — utána viszont a `phase-close.py` kimenetét **szó szerint** kéri (`:117-120`), és az a `/clear` → `/as-merge` farkat adja: a kettő ellentmond. A link-tábla (`install-helper.build_phase_close_links`, `:791-814`) a sablonok `<doc-link:…>` tokenjeiből és a `skills-and-agents` oldal `<a id="as-…">` horgonyaiból épül; `centralized-ci` link nincs (a `docs/{hu,en}/centralized-ci.md`-ben nincs `<a id>` horgony), az `skills-and-agents#as-merge` megvan (a cellája a `list23.7` óta: „központosított úton a `ci-run-review-merge.sh` az első három lépést hajtja végre, a beolvasztás a PR-en az emberé”). A `phase-close.py` T0-esetei: `tests/lib/t0scripts.py` (`phase-close/synchronize-validated`, `after-merge`, `report-bug-not-a-bug`, `copilot-effort` …); `09a`-eset nincs.

**Tesztek:** a `09a`-nak token nélküli esete nincs (prompt, nem script); a T3-esete `tests/lib/t3cases.py:265` (`09a-create-pr`, `after-08`, a PR `OPEN` a csonkon) — a `claude` CLI-t hívja.

## 3. Döntések

- **`L23.8-D1` — a `09a` egyetlen push-sal nyitja a PR-t** (`Q1` = (a), a Felhasználó, 2026-10-16). A `prompts/skills-{hu,en}/09a-create-pr.md` 3. lépése („A PR megnyitása”) új sorrendben: **(1)** a generált ciklus-státusz — `cycle-status.py specs/cycle-NN-<cycle-name> --write` (a `python-cmd` blokkal, a mai 4/1. lépés szövegéből átemelve), és ha a `cycle-status.md` vagy az `ale-spec.version` változott, commit a ciklus ágára (`git commit -m "cycle-NN: 09a-create-pr"`, csak ez a két fájl; ha nincs változás, nincs commit) — a `git add` és a `git commit` **kódblokkban**, nem inline kódként; **(2)** az ág felküldése (`git push -u origin feature/cycle-NN-<cycle-name>`) — **egyetlen push**; **(3)** a PR létrehozása (`gh pr create` …, a mai 3/2.); **(4)** a mai 3/3. tilalom („A PR-t NE merge-eld …”), kiegészítve: a PR megnyitása után **ne commitolj és ne pusholj** a ciklus ágára — a PR-en minden push egy új CI-kört indít. A 4. lépés („Lezárás és átadás”) 1. pontja (a ciklus-státusz, a commit és a második `git push`) megszűnik; a 2–3. pont (a roadmap-hez nem nyúl; a PR linkje és a következő lépés) marad, újraszámozva. **A hamis állítás** („a `cycle-status.md` … a PR linkjével”) mindhárom helyen igazodik (`:13` a frontmatter kimenet-listája: „generált ciklus-státusz”; `:73` a lépések áttekintése: a 4. lépés „Átadás az `as-merge`-nek”, a 3. lépés a ciklus-státusszal; `:131` megszűnik a 4/1. ponttal). A `09-merge.md` `zaro-uzenet-create-pr` horgonya („A ciklus ága felküldve, a `cycle-status.md` frissítve”) igaz marad — nem változik. **Indok:** a GitHub a PR megnyitásakor az `opened`, minden további push-ra a `synchronize` eseménnyel indítja a workflow-t; a PR utáni commitnak nincs a PR-hez kötődő tartalma (2. szakasz), ezért a helye a push előtt van — így a PR feje a fejlesztő valódi commitja, és a projekt saját workflow-jai is lefutnak rajta (a `[skip ci]` ezt elvenné).
- **`L23.8-D2` — a CI-belépő nem változik.** A CE1 a továbblépett fejet ma is tűri (`cirm_078` / `cirm_079`), és a szövege a fejlesztő valódi push-ára igaz marad. A CI-ben futó `09a` (`ci-run-skill.sh as-create-pr`) ugyanazt a skill-szöveget kapja, tehát ott is egy push lesz.
- **`L23.8-D3` — token nélküli őr a sorrendre:** új `T0/static/pr-open-single-push` (`tests/lib/t0.py`, a `T0/static/*` mellé): mindkét forrás-fán (`prompts/skills-{hu,en}/09a-create-pr.md`) a `## 3.` és a `## 4.` szakasz teljes szövegében (kódblokk **és** inline kód) a `git commit` és a `git push` minden előfordulása az első PR-nyitó parancs (`gh pr create` vagy `glab mr create`) **előtt** áll, és utána nincs `git commit` / `git push`; a „PR linkjével” / „PR link” állítás a `cycle-status.md`-ről nem szerepel. A `09a` T3-esete (`tests/lib/t3cases.py:265`) változatlan (a PR `OPEN`), és nem fut (token).
- **`L23.8-D4` — a `09a` záró farka az `SDD mode` szerint** (issue #10). A `phase-close.py` `main()`-je a `09a` sikeres zárását (`--result pass`) a `full_flow_next` előtt külön kezeli: az `SDD mode`-ot a közös olvasóval méri (`doc_parsers.bound_field_value("sdd-mode", ARGS.conventions)`; hiba → `fail(<a hiba sora>)`, `exit 2`, a `cycle_end_next` mintájára); **`centralized`** → `emit(links, None, "as-merge", note_key="pc_09a_centralized")` — a commit sora, a link (`skills-and-agents#as-merge`), és egy új `ui` kulcs (hu + en): „A PR köre a CI-ben fut — a PR megnyitása indítja; nincs helyi parancs, és `/clear` sem kell. A zöld pipa után a PR-t a szolgáltatónál te olvasztod be (a beolvaszthatóságot a branch policy mondja ki).” — parancs-kódblokk és `pc_clear` / effort-sor nélkül (az `emit` `command=None` ága ezt ma is így adja); **`isolated`** → változatlanul a `full_flow_next` `09a` sora (`/clear` → `/as-merge input: @<ciklus>`). A docstring (`:23` környéke, a választás forrásai) kimondja: a `09a` után az `SDD mode`. Új T0: `T0/scripts/phase-close/09a-sdd-mode` — `SDD mode: centralized` mellett a kimenetben nincs `/as-merge` és nincs a `pc_clear` sora, megvan a `pc_09a_centralized` szövege; `isolated` mellett az `/as-merge input: @specs/<ciklus>` kódblokk és a `pc_clear` sora; a hibás érték `exit 2`.
- **`L23.8-D5` — a `09a` lezárásának szövege** (issue #10, második sor): a `prompts/skills-{hu,en}/09a-create-pr.md` 4. lépése (a `D1` utáni „Átadás”) egy mondattal kimondja, hogy a záró farkat a `phase-close.py` az `SDD mode` szerint adja — izolált úton a következő parancs az `/as-merge`, központosított úton nincs helyi parancs; a `09-merge.md` `zaro-uzenet-create-pr` horgonyának idézett mondata (hu + en) változatlan (mérve: a két út már külön áll benne), a horgony alatti **kézi tartalék-farok** („Ha a script nem futtatható …”, `prompts/lang/{hu,en}/09-merge.md:123-129`, ma minden SDD mode mellett `/clear` + `/as-merge`) viszont két ágra bomlik: izolált SDD — a commit sora, a link, a `/clear` sora, a `/as-merge` kódblokk; központosított SDD — a commit sora, a link és a `pc_09a_centralized` mondata, `/clear` és parancs nélkül.

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| `Q1` | Hogyan nyíljon a PR egyetlen CI-futással? (a) a `cycle-status.py --write` és a commitja a push és a PR-nyitás **elé** kerül, a PR utáni commit megszűnik — egy push, egy `opened` esemény; a fej a fejlesztő valódi commitja marad, `[skip ci]` nélkül; (b) a PR utáni commit marad, `[skip ci]`-vel — a `synchronize` futás kimarad, de a PR feje egy `[skip ci]`-s commit, amelyen a projekt saját workflow-jai sem futnak; (c) mindkettő. | lezárva (2026-10-16) | (a) — a Felhasználó: „(a)” | `L23.8-D1`, 1. szakasz, `P1`, `E1` |
| `Q2` | (a validálás 8. lelete) A számolt `--auto` hatókör a teljes mátrix (tokenekkel), a terv T0 + T1 + T1′. (a) a token nélküli részhalmaz fut, a `can-merge` `--auto` feltételét a Felhasználó oldja fel; (b) a teljes `--auto` futás; (c) T0 + T1 + T1′ és szűken a `09a` T3-esete. | lezárva (2026-10-16) | (a) — a Felhasználó állandó szabálya (a záró teszt T0 + T1 + T1′; T2/T3 csak kifejezett kérésre), a `list23.7` `Q3`-jával egyezően | 6.1, 8. szakasz 4., `E4` |

## 5. Végrehajtási csomagok

- **`P1` — a `09a` sorrendje** (`D1`, `D3`): `prompts/skills-{hu,en}/09a-create-pr.md` (a 3. lépés új sorrendje, a 3/4. tilalom kiegészítése, a 4. lépés 1. pontjának törlése és az újraszámozás, a `:13` és a `:73` mondata); `tests/lib/t0.py` — `T0/static/pr-open-single-push` (a modul docstringjének listájában is).
- **`P1b` — az issue #10: a `09a` záró farka** (`D4`, `D5`): `prompts/scripts/phase-close.py` (a `09a` ága, a docstring), `prompts/lang/status-keys.json` (`pc_09a_centralized`, hu + en), `prompts/skills-{hu,en}/09a-create-pr.md` (a 4. lépés mondata), `prompts/lang/{hu,en}/09-merge.md` (a kézi tartalék-farok két ága); `tests/lib/t0scripts.py` — `phase-close/09a-sdd-mode`.
- **`P2` — a referencia-jegyzék** (`python3 tests/run-framework-test.py --type smoke --level 0 --accept`; a telepített `as-09a-create-pr` és a `.alespec-docs/` változott oldalai) — a `P3` **után**, a `list23.7` tanulsága szerint (a doksi is települ).
- **`P3` — a dokumentáció** (9. szakasz, mindkét nyelven) és a meta-prompt.
- **`P4` — a próbák:** a záró keret-teszt (6.1); a demón a Felhasználó PR-nyitása (`-tasks.md` D.).

## 6. Elfogadási próbák

- **`E1`** — a `09a` (hu + en) 3. lépésében a sorrend: `cycle-status.py --write` → commit → `git push -u` → `gh pr create`; a `gh pr create` / `glab mr create` után nincs `git commit` / `git push` a kódblokkokban és az inline kódban sem (`awk` a két fájl 3–4. szakaszán, és a `T0/static/pr-open-single-push` zöld); a ciklus-státusz commitja kódblokkban áll; `grep -n "PR linkjével\|PR link" prompts/skills-{hu,en}/09a-create-pr.md` csak a 4. lépés „a PR linkje a felhasználónak” sorát adja; `lang-parity-check.py` default és `--strict` zöld.
- **`E1b`** (issue #10) — `T0/scripts/phase-close/09a-sdd-mode` zöld: `SDD mode: centralized` + `PR submission: yes` mellett a `phase-close.py --phase 09a --result pass --cycle <ciklus>` kimenetében nincs `/as-merge` és nincs `/clear`-sor (a jelentés 1. elfogadási kritériuma), `isolated` mellett az `/as-merge` parancs (a 2. kritérium); `grep -n '"pc_09a_centralized"' prompts/lang/status-keys.json` két találat (hu + en); `grep -n "SDD mode" prompts/skills-{hu,en}/09a-create-pr.md` a 4. lépésben fájlonként egy találat (izolált → `/as-merge`, központosított → nincs helyi parancs, `D5`); a `prompts/lang/{hu,en}/09-merge.md` kézi farka két ágú (`D5`).
- **`E2`** — a doksi söprése (9. szakasz): a `docs/{hu,en}/skills-and-agents.md` `/as-create-pr` sora, a `troubleshooting.md` új sora, a `quick-start.md` `:174` és a `full-flow.md` `:282` két útja mindkét nyelven, az `ale-spec-directory-structure.md` `phase-close.py` sora; `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check` zöld.
- **`E3`** — a demón (a Felhasználó lépése, a keret `main`-re állítása után): egy `/as-create-pr` → a PR-en **egy** futás (`opened`), `synchronize` futás nincs; a záró üzenet végén nincs `/clear` és `/as-merge` (a demó `SDD mode: centralized`).
- **`E4`** — a záró keret-teszt zöld (6.1); a CI-belépő érintetlen: `git diff --quiet main -- prompts/ci/` → `exit 0` (`D2`).

### 6.1 Tesztelés

A kör egy skill-prompt (`09a`, mindkét nyelven), egy script (`phase-close.py`) és a nyelvi tábla, a tesztkészlet két T0-modulja (`tests/lib/t0.py`, `tests/lib/t0scripts.py`) és a dokumentáció változása. A javasolt terv **token nélküli**: T0 + T1 + T1′ (`--type full --level 0 --level 1 --level 1p`), a `list23.4`–`23.7` mintájára és a Felhasználó állandó szabálya szerint (a záró teszt T0 + T1 + T1′; T2/T3 csak kifejezett kérésre; `Q2` = (a)). A sorrendet az új `T0/static/pr-open-single-push`, a záró farkat a `T0/scripts/phase-close/09a-sdd-mode` méri; a `09a` T3-esete (`09a-create-pr`, a `claude` CLI) nem fut, a viselkedés valódi próbája a demó PR-nyitása (`E3`, a Felhasználó lépése). A számolt `--auto` hatókör bővebb — a token nélküli részhalmaz fut, a Napló a számolt és a futott hatókört is rögzíti, a `can-merge` `--auto` feltételét a Felhasználó oldja fel. **A `--auto --dry-run` hatóköre** (`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list23.8.md`, 2026-10-16, a validálás utáni `paths:`-szal újramérve): a **teljes mátrix** (a `prompts/lang/status-keys.json` és a `phase-close.py` minden skill függősége) — **1213 eset, ~37,8 perc**; a bővítés előtt (csak a `09a` és a `tests/lib/t0.py`) 638 eset, ~4,4 perc volt. A terv token nélküli részhalmaza (T0 + T1 + T1′) fut, a T2 és a T3 (tokenek) nem.

```framework-test
type: auto
paths:
  - prompts/skills-hu/09a-create-pr.md
  - prompts/skills-en/09a-create-pr.md
  - tests/lib/t0.py
  - prompts/scripts/phase-close.py
  - prompts/lang/status-keys.json
  - tests/lib/t0scripts.py
  - tests/golden/manifest.txt
  - docs/hu/skills-and-agents.md
  - docs/en/skills-and-agents.md
  - docs/hu/troubleshooting.md
  - docs/en/troubleshooting.md
  - docs/hu/centralized-ci.md
  - docs/en/centralized-ci.md
  - improvements/meta-improve-prompts.md
  - prompts/lang/hu/09-merge.md
  - prompts/lang/en/09-merge.md
  - ale-spec-directory-structure.md
  - docs/hu/quick-start.md
  - docs/en/quick-start.md
  - docs/hu/full-flow.md
  - docs/en/full-flow.md
extra: []
skip_exemptions: []
refresh_states: []
```

## 7. Napló

- 2026-10-16 — felvétel a Felhasználó kérésével, a `list23.7` beolvasztása után (`main` `4b5f9bb`); a két demó-futás, a `09a` sorrendje, a `cycle-status.py` és a demó PR utáni commitja mérve (2. szakasz). Új mérés: a `cycle-status.md` PR-linket nem tartalmaz — a `09a` PR utáni commitja csak a verzió-bélyeget vitte. A kör ágába a Felhasználó kérésére a commitolatlan `improvements/jegyzet.md` (+1 tétel) is bekerült.
- 2026-10-16 — `Q1` lezárva: (a) — a commit a PR-nyitás elé kerül (`D1`); a CI-belépő nem változik (`D2`); token nélküli őr a sorrendre (`D3`); a csomagok, a próbák, a tesztelés és a dokumentáció kitöltve.
- 2026-10-16 — bővítés (a Felhasználó kérése): az issue #10 (`phase-close.py` a `09a` után centralizált úton is `/clear` → `/as-merge`) → `D4`, `D5`, `P1b`, `E1b`; a mai `main`-en újramérve (2. szakasz: a `full_flow_next` `09a` sora, az `SDD mode` olvasatlan, a `zaro-uzenet-create-pr` ellentmondása); a fejlécbe a `Forrás:` sor.
- 2026-10-16 — validálás (`improve-list23.8-validation.md`): 10 lelet — 9 javítva (a `09-merge.md` kézi tartalék-farka az SDD mode szerint, a `D5`-be és a `P1b`-be; a `D3` őre a teljes szövegen, a `glab mr create`-tel, a ciklus-státusz commitja kódblokkban; a 9. szakasz új sorai: `quick-start.md`, `full-flow.md` `:282`, `ale-spec-directory-structure.md`; az `E1b` és az `E4` a `D5`-re és a `D2`-re; a `phase-commit.py` forrása; a `paths:` és a dry-run újramérve: 1213 eset, ~37,8 perc; az `E3` a `-tasks.md`-ben), 1 kérdésből döntés: `Q2` → a token nélküli záró teszt marad (a Felhasználó állandó szabálya).
- 2026-10-17 — `P1` kész: a `09a` (hu + en) 3. lépése új sorrendben (a ciklus-státusz `--write`, a commit kódblokkban, csak a két fájl, egyetlen `git push -u`, a PR; a PR után nincs commit / push), a 4. lépés 1. pontja megszűnt, a „PR linkjével” állítás a frontmatterből és az áttekintésből kikerült; az áttekintés 4. pontja egyelőre „Átadás az `as-merge`-nek” (a `P1b` bővíti). Új `T0/static/pr-open-single-push` (`tests/lib/t0.py`): a régi szövegen négy hibát ad (a 136. sor commitja és push-a, a 13. és 73. sor PR-link állítása), az újon zöld. Próbák: `lang-parity-check.py` default + `--strict`, `product-text-check.py --check`, `docs-tree-check.py` zöld; T0 (`--type smoke --level 0`, `20261017T213350Z-dev`): 161 pass, 144 fail — mind a várt referencia-eltérés (`as-09a-create-pr/SKILL.md`, a `P2` fogadja el).
- 2026-10-17 — `P1b` kész (issue #10): a `phase-close.py` `09a` ága (`create_pr_tail`) az `SDD mode`-ot a `doc_parsers.bound_field_value`-val méri — `centralized` → parancs, `/clear` és effort-sor nélkül a `pc_09a_centralized` mondata (új `ui` kulcs, hu + en), `isolated` → változatlanul `/clear` + `/as-merge`, hibás érték → `exit 2` a hiba sorával; a docstring a választás forrásai között. **Eltérés a `D4`-től (mérve):** a `D4` a központosított farok linkjének a `skills-and-agents#as-merge`-et írta, de a link-tábla ehhez a horgonyhoz a `` `/as-merge` `` címkét adja („A(z) `/as-merge` leírása: …”) — ez ütközött az `E1b`-vel és az issue 1. elfogadási feltételével (nincs `/as-merge`). A link ezért a `centralized-ci` oldalra mutat (horgony nélkül), saját címkével: a `09-merge.md` kézi farkának központosított ága hordozza a tokent (`<doc-link:a PR köre a központi CI-ben|centralized-ci>`, en: `the PR round in the central CI`), a telepítő ebből építi a `phase-close-links.json` `centralized-ci` sorát (scratch-telepítésen mérve). A `09a` (hu + en) 4. lépése egy mondattal kimondja a két utat (`SDD mode`), az áttekintés 4. pontja: „Átadás: izolált úton az `as-merge`-nek, központosított úton a CI-nek”; a `prompts/lang/{hu,en}/09-merge.md` kézi tartalék-farka két ágra bomlott (izolált: `/clear` + `/as-merge`; központosított: link + a `<ui:pc_09a_centralized>` mondat, parancs nélkül). Új `T0/scripts/phase-close/09a-sdd-mode` (`centralized` / `isolated` / `n/a` → `exit 2`). Próbák: `lang-parity-check.py` default + `--strict`, `product-text-check.py --check`, `docs-tree-check.py` zöld; T0 (`20261017T214312Z-dev`): 162 pass, 144 fail — mind a várt referencia-eltérés (a telepített `as-09a-create-pr`, `phase-close.py`, `phase-close-links.json`, `lang-keys.json`).
- 2026-10-17 — `P3` kész: a 9. szakasz minden sora átvezetve, mindkét nyelven — `skills-and-agents.md` (az `/as-create-pr` sora: a push előtti commit, egy push, egy CI-futás; a két út következő lépése), `troubleshooting.md` (új sor: „A PR megnyitásakor két futás indult”, a `list23.7` sora után), `centralized-ci.md` (a bevezető: egyetlen push, egy kör, helyi parancs nem következik), `quick-start.md` (a ciklusvég két útja), `full-flow.md` (a ⑪ címsor két útja), `ale-spec-directory-structure.md` (a `phase-close.py` sora: az `SDD mode` a `09a` után); a meta-prompt `09a` és `phase-close.py` sora (`list23.8`-bejegyzés). A „A promptok aktuális állapota” összefoglaló a `P2` commitjába kerül (az az utolsó csomag a záró teszt előtt). Söprés: `grep -rn -i "PR linkjével\|with the PR link"` a `docs/`, a nyitólapok, az `ale-spec-directory-structure.md` és a `prompts/` fán — nincs találat. Próbák: `docs-tree-check.py`, `product-text-check.py --check`, `lang-parity-check.py` zöld.
- 2026-10-17 — `P2` kész: a referencia-jegyzék elfogadva (`--type smoke --level 0 --accept`, `latest`): 144 kombináció, mindegyikben 9 fájl — a telepített `as-09a-create-pr` (`P1`, `P1b`), `phase-close.py`, `phase-close-links.json` (az új `centralized-ci` sor) és `lang-keys.json` (`pc_09a_centralized`), valamint a `.alespec-docs/` öt oldala (`centralized-ci`, `full-flow`, `quick-start`, `skills-and-agents`, `troubleshooting` — `P3`); más eltérés nincs. Ebben a commitban a meta-prompt „A promptok aktuális állapota” `list23.8`-bekezdése is (az utolsó csomag a záró teszt előtt).

## 8. Végrehajtási utasítás

1. A sorrend: `P1` → `P1b` → `P3` → `P2` → `P4` (a referencia-jegyzék a doksi után, mert a `.alespec-docs/` is települ); csomagonként egy commit (`feat|fix|docs: improve-list23.8 Pk — <félmondat>`), a `-tasks.md` pipájával és egy Napló-sorral.
2. Minden commit előtt a kötelező ellenőrzések (`improvements/framework-development.md` 1.); a `P1` után a T0 (`--type smoke --level 0`; a `P2` előtt a referencia-jegyzék eltérése várt); a bukott T0-esetek munkamappáit (`/tmp/alespec-ft-*`) minden futás után törölni kell.
3. Az új kiírt szöveg (`pc_09a_centralized`) `ui` kulcs, mindkét nyelven; a T0-esetek hibaüzenete a tesztkészleté, nem a terméké.
4. Tokent használó próba nem fut; a demó PR-nyitása a Felhasználóé.

## 9. Dokumentáció

Mérés (2026-10-16): `grep -rn "as-create-pr\|09a\|cycle-status.md" docs/hu docs/en README.md README-HU.md ale-spec-directory-structure.md improvements/framework-development.md improvements/meta-improve-prompts.md`, és `grep -rn "PR link"` ugyanott.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/skills-and-agents.md` · `docs/en/skills-and-agents.md` | az `/as-create-pr` sora (`:23`) | a kimenet mellé: a `cycle-status.md` a push előtt commitolva, a PR egyetlen push-sal nyílik (egy CI-futás); a következő lépés izolált úton `/as-merge`, központosított úton nincs helyi parancs (a CI viszi a kört) | `D1`, `D4` |
| `docs/hu/troubleshooting.md` · `docs/en/troubleshooting.md` | a CI-sorok mellé (a `list23.7` „második, jobok nélküli futás” sora után) | új sor: „A PR megnyitásakor két futás indult (mindkettő indítója te)” → régi keret: a `/as-create-pr` a PR után még egyszer pusholt; újratelepítés, a fölösleges futás leállítható | `D1` |
| `docs/hu/centralized-ci.md` · `docs/en/centralized-ci.md` | a bevezető (`:22`, a `/as-create-pr` mondata) | „felküldi az ágat és megnyitja a PR-t” → egyetlen push-sal (a ciklus-státusz a push előtt commitolva), így a PR megnyitása egy kört indít | `D1` |
| `prompts/lang/{hu,en}/09-merge.md` | `zaro-uzenet-create-pr` (`:115`, az idézett mondat) · a kézi tartalék-farok (`:123-129`) | a mondat **nem érintett** (mérve: „a `cycle-status.md` frissítve” a push előtt is igaz); a kézi farok az SDD mode szerint két ágra bomlik (izolált: `/clear` + `/as-merge`; központosított: a `pc_09a_centralized` mondata, parancs nélkül) | `D5` |
| `docs/hu/quick-start.md` · `docs/en/quick-start.md` | a ciklusvég bekezdése (`:174`, „PR-es projektben két lépés: `/as-create-pr`, majd `/as-merge`”) | izolált úton `/as-create-pr`, majd `/as-merge`; központosított úton a `/as-create-pr` után a PR körét a CI viszi | `D4` |
| `docs/hu/full-flow.md` · `docs/en/full-flow.md` | a ⑪ címsor (`:282`, „PR esetén: /as-create-pr → /as-merge”) | a két út: izolált úton `/as-create-pr` → `/as-merge`, központosított úton `/as-create-pr` → a CI; a `:132` mérve már helyes, nem változik | `D4` |
| `ale-spec-directory-structure.md` | a `phase-close.py` sora (`:155`, a választás forrásai) | a források közé: „the `SDD mode` field after `09a` (centralized: no command and no `/clear`, a note that the CI runs the PR round)” | `D4` |
| `docs/{hu,en}/process-diagram.md`, `cycle-artifacts.md`, `conventions.md`, `quality-gates.md` · `README.md` · `README-HU.md` | — | **nem érintett** (mérve: a `09a` lépéseinek sorrendjét és a PR utáni commitot nem írják le; a `process-diagram.md:165` a központi utat már kimondja) | — |
| `improvements/framework-development.md` | — | **nem érintett** (mérve) | — |
| `improvements/meta-improve-prompts.md` | a `09a` sora (`:117`), a `phase-close.py` sora (`:165`), „A promptok aktuális állapota” | `list23.8`-bejegyzés: egy push, a PR utáni commit megszűnt, a „PR linkjével” állítás javítva, `T0/static/pr-open-single-push`; a `09a` záró farka az `SDD mode` szerint (`pc_09a_centralized`, `T0/scripts/phase-close/09a-sdd-mode`) | mind |
