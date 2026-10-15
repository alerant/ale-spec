# `list23.7` — a PR-kör: a CI saját push-a nem indít új kört, és nincs automatikus beolvasztás

> **Állapot:** `Specifikáció alatt` (2026-10-15) — `Q1` lezárva; bővítve a ciklus-feloldás beolvasztás utáni hibájával (`D6`); jöhet a validálás
> **Branch:** `improve-list23.7`
>
> A kör célja a Felhasználó szavaival (2026-10-15, a `list23.6` demó-próbája után): *„ne induljon el még egy action az action commit-jára”* és *„ne legyen automatikus merge, csak kapjon pipát az ágens által a PR”*. A kiváltó eset: az `alespec-demo` PR #1 zöld köre (`38759289957`) a CE6-ban feltolta a skill saját `cycle-01: 07-validate` commitját (`d9d21a4`), ez a PR-en egy `synchronize` eseményt váltott ki, és egy második futás jött létre (`38760244032`, indító `github-actions[bot]`, 0 job, `failure`); ugyanez a zöld kör a CE8-ban emberi döntés nélkül beolvasztotta a PR-t (`5643a35`). A kör a `list23` családba tartozik (a `list23.4`–`23.6` PR-körének folytatása). Kiinduló `main`: `fe00c11`.

## 1. A kör hatóköre

**Benne van:**

1. **A CI push-a nem indít új PR-kört:** a PR-kör futása alatt keletkező **minden** commit — a fő ág behozása (CE4), a CI-ben futó skill saját fázis-commitja (a `phase-commit.py`-on át), a bizonyíték (CE6) és a roadmap lezárása (CE7/b) — `[skip ci]`-t hordoz, így a feltolt fej-commit mindig kihagyja a workflow-t.
2. **Nincs automatikus beolvasztás a központi CI-ben:** a PR-kör vége a zöld pipa a PR fej-commitján (CE7) és a roadmap lezárása (CE7/b); a CE8 (`gh pr merge`) megszűnik, a beolvasztás a PR-en az emberé. A CE9 rövidítése (zöld pipa a fejen → „kész, beolvasztásra vár”, `exit 0`).
3. **A PR ciklusának feloldása beolvasztás után is működik** (a Felhasználó, 2026-10-15: *„de ha lenne automatikus beolvasztás, akkor se jöjjön ilyen üzenet, ezt javítsuk”*): a `ci-run-skill.sh --resolve-cycle` egy közben beolvadt PR-en is megtalálja a ciklust, a valódi „nincs ciklus” üzenete pedig a lehetséges okokat mondja; a minta-pipeline a ciklust a PR-kör előtt oldja fel.
4. A dokumentáció, a minta-pipeline-ok, a T0/T3 tesztek és a meta-prompt igazítása.

**Nincs benne:**

- a projekt saját CI-jének viszonya a `[skip ci]`-hez (a GitHub a `[skip ci]` fej-commitra a repó **minden** workflow-ját kihagyja — ez ma is így van a CE6/CE7/b commitjainál; mérve a 2. szakaszban, a doksi kimondja);
- az Azure-ág (a CE8 Azure-ága ma is UNDER DEVELOPMENT);
- a PR nélküli ciklusvég (`/as-merge-deploy-test`, helyi beolvasztás a `Merge típusa` szerint) — nem változik;
- a helyi `09b` (`/as-merge`) beolvasztása — marad (`Q1` = (a), `L23.7-D5`): a fejlesztő kifejezett hívására fut, izolált módban megerősítés után olvaszt be, tehát nem automatikus.

## 2. A mért állapot (2026-10-15, `main` `fe00c11`)

**A második futás** (`gh run view 38760244032 -R berkiadamalerant/alespec-demo`, `gh api …/actions/runs/38760244032`): `event: pull_request`, indító `github-actions[bot]`, fej `d9d21a4` „cycle-01: 07-validate” (szerző `alespec CI`), 15:25:49 → 15:25:56, `latest_check_runs_count: 0`, `conclusion: failure`. A kiváltó zöld futás (`38759289957`) naplója: `CE6 — … · nincs új bizonyíték a commitoláshoz` → `✓ push → origin/feature/cycle-01-health (d9d21a4)`; a `CE7/b` nem commitolt (a roadmap a délelőtti futásban már lezárult); `CE8 … ✓ a PR #1 beolvasztva (merge commit)` 15:25:57-kor. A délelőtti futásnál (`38711203105`) a CE7/b `[skip ci]` commitja (`2162a86`) lett a fej — ott nem jött létre második futás.

**A `[skip ci]` útjai** (`prompts/ci/ci-run-review-merge.sh`):

- van: a CE6 bizonyíték-commitja (`push_evidence`, `:310`), a CE7/b roadmap-commitja (`:1146`);
- nincs: a CE4 fő-ág behozó merge-commitja (`:902`, `cycle-NN: ci — origin/<base> behozása (CE4)`); a CI-ben futó skill saját commitja (`phase-commit.py`, a `cycle-NN: 07-validate` alak — a `ci-run-skill.sh` `AS_CI_RUN=1`-et ad a skillnek, `prompts/ci/ci-run-skill.sh:926-945`, de a `phase-commit.py` nem olvassa: `grep -n AS_CI_RUN prompts/scripts/phase-commit.py` üres).
- A fejléc kommentje (`:267`): „A `[skip ci]` optimalizáció, nem teherhordó: a hurkot a CE9 töri meg” — a CE9 a fantom-futást valóban nem engedi kárt tenni, de a futás létrejön, és `failure`-ként áll a PR-en.

**A beolvasztás** (`prompts/ci/ci-run-review-merge.sh`):

- a fő menet: `… → ce7b_close_roadmap` (`:1374`) `→ ce8_merge` (`:1376`); a CE9 zöld pipánál egyenesen a CE8-ra ugrik (`:1331-1332`);
- a CE8 (`ce8_merge`, `:1190-`, a `list23.6` óta `ce8_stop`-pal, `:1161-`) a `conventions-check.py get merge-type` szerint `gh pr merge --squash|--merge|--rebase --match-head-commit`;
- a minta-pipeline-ok jogai: `pull-requests: write   # a PR-komment és a CE8 gh pr merge` (`examples/CI-integration/github/github-pr-round.example.yml:69`, `…-antigravity.example.yml:89`).

**A helyi PR-es út** (`prompts/skills-hu/09b-merge.md`, 216 sor; az `-en` pár azonos): a `09b` maga olvaszt be (`:178-184`, `gh pr merge … --delete-branch=false`), izolált üzemmódban a felhasználó megerősítése után (`:42`), és a `:65` kimondja, hogy a `ci-run-review-merge.sh` „pontosan ezt a négy lépést hajtja végre” (`CE11`, a vállalt duplikáció).

**A ciklus feloldása beolvasztás után** (a zöld futás `38759289957` utolsó lépései, 15:25:58): a workflow `if: always()` lépése, „A PR ciklusa” (`echo "PR_CYCLE=$(bash .ci/ci-run-skill.sh --resolve-cycle)" >> "$GITHUB_ENV"`, a demó workflow-ja `:96-99`, a minta `examples/CI-integration/github/github-pr-round-antigravity.example.yml:190`) a CE8 beolvasztása **után** futott; a `resolve_cycle` (`prompts/ci/ci-run-skill.sh:220-262`) az `origin/<base>...HEAD` különbségéből keres, ami a beolvasztás után üres → `cis_004` + `cis_005`: „HIBA: a(z) origin/main...HEAD diff egyetlen specs/cycle-*/ mappát sem érint. Ez nem alespec-ciklus PR-je — a pipeline szűrőjének ki kellett volna zárnia.” A lépés nem bukott (az `echo` sikeres), de a `PR_CYCLE` üres maradt, ezért a következő lépés (`if: always() && env.PR_CYCLE != ''`, a `pr-validate/` artefaktumként) kimaradt — a futás bizonyítéka nem került fel artefaktumként (a CE6 az ágra commitolta). A `ci-run-review-merge.sh` a kör elején ugyanezt hívja (`:565-568`), ott a különbség még nem üres. Ugyanez történik, ha a PR-t a futás közben valaki kézzel beolvasztja — a `D2` után is.

**Tesztek:** `T0/scripts/ci-run-review-merge/ce8-stop` (`tests/lib/t0scripts.py:277-`, a `list23.6` CE8-esete: `DIRTY` → komment, `CLEAN` → `gh pr merge 1 --merge`); a T3 PR-köre (`tests/lib/t3.py:94`: „a PR nem olvadt be a csonkon” — `MERGED` állapotot vár); a `gh`-csonk `pr merge` alparancsa (`tests/tools/gh`).

**A doksi és a szöveg** (`grep -rlnE 'CE8|ce8_|gh pr merge|skip ci|beolvaszt' …`, 9. szakasz): `docs/{hu,en}/centralized-ci.md`, `troubleshooting.md`, `skills-and-agents.md`, `conventions.md`, `full-flow.md`, `ale-spec-directory-structure.md`, a két minta-pipeline, a `00` sablonjának `Review and merge` szakasza, a `09b` (hu + en), a meta-prompt.

## 3. Döntések

- **`L23.7-D1` — minden CI-commit `[skip ci]`-vel.** A PR-kör futása alatt keletkező commitok üzenetének végén `[skip ci]`: (1) a CE4 behozó merge-commitja (`:902`); (2) a `phase-commit.py` — ha `AS_CI_RUN=1` (a `ci-run-skill.sh` adja), a commit-üzenet végére ` [skip ci]` kerül (az önellenőrzés az így képzett üzenetet veti össze); (3) a CE6 és a CE7/b változatlan. **Védőháló:** a CE6 push előtt megnézi a feltolandó fej-commit üzenetét; ha nem hordoz `[skip ci]`-t (például egy ágens a `phase-commit.py`-t megkerülve commitolt), egy üres `cycle-NN: ci — [skip ci]` commitot tesz a tetejére (`git commit --allow-empty`), és ezt a naplóban kimondja. **Indok:** a GitHub a `pull_request` eseménynél a fej-commit üzenetét nézi; ami a fejen áll, az dönt (mérve: a délelőtti futásnál a CE7/b `[skip ci]` commitja volt a fej, ott nem jött létre második futás). A fejléc kommentje (`:267`) az új szabályt mondja: a `[skip ci]` a fantom-futást előzi meg, a hurkot továbbra is a CE9 töri meg.
- **`L23.7-D2` — a CE8 megszűnik a központi CI-ben.** A fő menet a CE7/b után `exit 0`-val zár, egy sorral: „minden gépi kapu zöld, a pipa kint van — a beolvasztás a PR-en az emberé” (`ui` kulcs); a CE9 zöld pipánál ugyanezt mondja, `exit 0` (a régi „egyenesen a CE8-ra” helyett). Törlődik: `ce8_merge`, `ce8_stop` és a hozzájuk tartozó `cirm_ce8_*` / `cirm_17x`–`cirm_187`, `cirm_x15` kulcsok, ha más nem használja őket (a `product-text-check.py` / `lang-parity-check.py` és egy `grep` dönti el); a fejléc lépés-táblájának CE8-sora („a kör vége: a pipa; a beolvasztás az emberé”). A `CE2` kötelező scriptjei közül a `conventions-check.py` marad (a `CE-PRE` használja). A forkos PR ága (`FORK=1`) változatlan értelmű (ott sem olvaszt be). A minta-pipeline-ok `pull-requests: write` joga marad (a PR-komment kéri), a megjegyzése a CE8 nélkül.
- **`L23.7-D3` — a `Merge típusa` szerepe:** a mező marad (a PR nélküli ciklusvég helyi beolvasztása és — `Q1` szerint — a `09b` olvassa); a `conventions-check.py get merge-type` és a `BOUND_FIELDS` sora marad; a `CE-PRE` továbbra is méri (a mező a projekt-konvenció része, a belépő minden fázisban nézi). A doksi kimondja: központi úton a beolvasztás módját a PR-en az ember választja.
- **`L23.7-D5` — a `/as-merge` (09b) marad, ahogy van** (`Q1` = (a), a Felhasználó, 2026-10-15): ez a PR-es, központi CI nélküli (`SDD mode: isolated`) projektek PR-köre, a fejlesztő kézzel hívja, és izolált módban a beolvasztás előtt megerősítést kér — nem automatikus. A beolvasztó lépése (`09b-merge.md:178-184`) nem változik. Csak a duplikációs mondat (`:65`, hu + en) igazodik: a `ci-run-review-merge.sh` az első három lépést hajtja végre (`CE4` + `CE4/b` · `CE5` · `CE7` + `CE7/b`), a negyediket — a beolvasztást — központi úton nem: ott a PR-en az ember olvaszt be (`:42` „a PR elfogadása veszi át” ezzel egyezik). A `Merge típusa` a `09b`-nek továbbra is kell (`D3`).
- **`L23.7-D6` — a ciklus feloldása beolvasztás után is** (a Felhasználó, 2026-10-15): (1) a `resolve_cycle`, ha a `<base>...HEAD` különbség üres **és** a `HEAD` már a cél-ág őse (`git merge-base --is-ancestor HEAD origin/<base>` — a PR beolvadt), a ciklust az ág nevéből oldja fel: a `cycle-NN` szám, és a `specs/` alatt pontosan egy ilyen számú mappa → azt adja vissza (`exit 0`), a stderr-re egy tájékoztató sorral („a PR már beolvadt; a ciklus az ág nevéből: …”, `ui` kulcs); ha az ág neve nem hordoz számot, vagy nem egyértelmű, `exit 2` a pontos okkal; (2) a valódi „nincs ciklus” eset (üres különbség, nem beolvadt PR) üzenete a lehetséges okokat sorolja (a PR nem ciklus-PR; a cél-ág rossz) — a „a pipeline szűrőjének ki kellett volna zárnia” állítás csak egy a lehetséges okok közül; (3) a két minta-pipeline-ban (és a doksi példáiban) „A PR ciklusa” lépés a PR-kör **elé** kerül (a kör előtt a különbség biztosan nem üres; az artefaktum-lépés a végén ugyanúgy `if: always()`), és a demó workflow-jának igazítása a Felhasználó lépése (`-tasks.md` D.). **Indok:** a ciklus a PR-é, nem a különbségé — egy beolvadt PR ciklusa ugyanaz marad; a hibaüzenet ne hibáztassa a pipeline-t ott, ahol nem az a hiba.
- **`L23.7-D4` — tesztek, token nélkül:** a `T0/scripts/ci-run-review-merge/ce8-stop` helyett `…/no-merge`: a head SHA-n zöld pipa → a CE9 `exit 0`, a csonk naplójában **nincs** `pr merge`, a PR `OPEN`; egy teljes `--local` kör a csonkon (`DIRTY` állapot mellett is `exit 0`, mert beolvasztás nincs) — a `GH_STUB_MERGE_STATE` megmarad a csonkban (a `09b` T3-ja és a T0 használhatja). Új `T0/scripts/phase-commit/ci-skip-ci`: `AS_CI_RUN=1` mellett a commit üzenete `… [skip ci]`-vel végződik, nélküle nem. A CE6 védőhálója: egy T0-eset, ahol a fej-commit `[skip ci]` nélküli → a push előtt egy üres `[skip ci]` commit kerül rá. A T3 PR-köre (`tests/lib/t3.py:94`): a várt állapot `OPEN` + a fej SHA-n `success` státusz, nem `MERGED`. Új `T0/scripts/ci-run-skill/resolve-cycle-merged` (`D6`): egy ciklus-ág a csupasz helyi távolin, a cél-ágba beolvasztva → `--resolve-cycle` `exit 0`, a ciklus mappája a kimeneten, a tájékoztató sor a stderr-en; egy ciklus nélküli, nem beolvadt ág → `exit 2`, a lehetséges okokkal; beolvadt, de szám nélküli ágnév → `exit 2`.

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| `Q1` | A helyi PR-es út (`/as-merge`, `09b`) is hagyja abba a beolvasztást, vagy csak a központi CI? (a) csak a CI: a `09b` a fejlesztő kifejezett hívására fut, izolált módban megerősítés után olvaszt — ez nem automatikus; a `09b` `:65` duplikációs mondata kimondja, hogy a CI a beolvasztás nélkül fut; (b) a `09b` is csak pipát/összefoglalót ad, a beolvasztás mindkét úton a PR-en az emberé (a `09b` beolvasztó lépése és a `Merge típusa` PR-es szerepe megszűnik); (c) a `/as-merge` megszűnik, a PR-es út csak központi CI-vel. | lezárva (2026-10-15) | (a) — a Felhasználó: „amit javasoltál” (a `/as-merge` a PR-es, CI nélküli projektek PR-köre; kézzel hívják, megerősítést kér) | `L23.7-D5`, 1. szakasz, `P3`, `E3`, 9. szakasz |

## 5. Végrehajtási csomagok

- **`P1` — `[skip ci]` minden CI-commiton** (`D1`): `prompts/ci/ci-run-review-merge.sh` (a CE4 merge-üzenete, a CE6 védőhálója, a fejléc kommentje), `prompts/scripts/phase-commit.py` (`AS_CI_RUN` → ` [skip ci]`, a docstring), `ui` kulcsok; `tests/lib/t0scripts.py` — `phase-commit/ci-skip-ci` és a CE6 védőháló esete.
- **`P2` — a CE8 megszűnése** (`D2`, `D3`): `prompts/ci/ci-run-review-merge.sh` (`ce8_merge`, `ce8_stop` törlése, a záró sor, a CE9, a fejléc táblája), `prompts/lang/status-keys.json` (a megszűnt kulcsok, az új záró sor), a két minta-pipeline megjegyzése; `tests/lib/t0scripts.py` (`ce8-stop` → `no-merge`), `tests/lib/t3.py` (a PR-kör várt állapota).
- **`P2b` — a ciklus feloldása** (`D6`): `prompts/ci/ci-run-skill.sh` (`resolve_cycle`, a docstring/súgó), `prompts/lang/status-keys.json` (`cis_004`, `cis_005` átírva, új tájékoztató kulcs), a két minta-pipeline (a lépés sorrendje); `tests/lib/t0scripts.py` — `ci-run-skill/resolve-cycle-merged`.
- **`P3` — a `09b` duplikációs mondata** (`D5`): `prompts/skills-{hu,en}/09b-merge.md` (`:65`: a CI az első három lépést hajtja végre, a beolvasztás központi úton az emberé); a `prompts/lang/{hu,en}/00-project-setup.md` `Review and merge` magyarázata (`:138` környéke: „Csak zöld eredmény után történik a beolvasztás” — központi úton a pipa után, kézzel). A beolvasztó lépés nem változik.
- **`P4` — a referencia-jegyzék** (`python3 tests/run-framework-test.py --type smoke --level 0 --accept`).
- **`P5` — a dokumentáció** (9. szakasz, mindkét nyelven) és a meta-prompt.
- **`P6` — a próbák:** a záró keret-teszt (6.1); a demón a Felhasználó PR-köre (`-tasks.md` D.).

## 6. Elfogadási próbák

- **`E1`** — `grep -n "commit -q -m" prompts/ci/ci-run-review-merge.sh` minden CI-commit üzenete `[skip ci]`-vel végződik; `T0/scripts/phase-commit/ci-skip-ci` zöld (`AS_CI_RUN=1` → `… [skip ci]`; nélküle a régi üzenet); a CE6 védőháló esete zöld.
- **`E2`** — `grep -n "ce8_merge\|ce8_stop\|gh pr merge" prompts/ci/ci-run-review-merge.sh` üres; `T0/scripts/ci-run-review-merge/no-merge` zöld (zöld pipa → `exit 0`, a záró sor, nincs `pr merge` a csonk naplójában, a PR `OPEN`).
- **`E2b`** — `T0/scripts/ci-run-skill/resolve-cycle-merged` zöld; `grep -n 'szűrőjének ki kellett volna' prompts/lang/status-keys.json` üres; a két minta-pipeline-ban „A PR ciklusa” lépés a PR-kör előtt áll.
- **`E3`** — a `09b` (hu + en) `:65` mondata a CI három lépését mondja, a beolvasztó lépés (`gh pr merge`) változatlan; `lang-parity-check.py --strict` zöld.
- **`E4`** — a doksi söprése: `grep -rn "CE8\|gh pr merge" docs README.md README-HU.md ale-spec-directory-structure.md examples` csak a `/as-merge` (09b) leírásában talál; `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check` zöld.
- **`E5`** — a demó PR-köre az új kerettel (a Felhasználó lépése): a zöld kör után a PR `OPEN`, a fejen zöld pipa, a futások listájában nincs `github-actions[bot]` által indított második futás.
- **`E6`** — a záró keret-teszt zöld (6.1).

### 6.1 Tesztelés

A kör a CI-belépőt (`prompts/ci/ci-run-review-merge.sh`), a `phase-commit.py`-t, a `09b` szövegét és a tesztkészletet (`tests/lib/t0scripts.py`, `tests/lib/t3.py`) érinti. A javasolt terv **token nélküli**: T0 + T1 + T1′ (`--type full --level 0 --level 1 --level 1p`), a `list23.4`–`23.6` mintájára — a változás determinisztikus script-viselkedés, és minden új ága token nélküli T0-esetet kap; a T3 PR-köre (`T3/ci-review-merge/*`) a `claude` CLI-t hívja, ezért nem fut, a várt állapotának változását a T0 `no-merge` esete méri. A valódi próba a demó PR-köre (`E5`, a Felhasználó lépése). A számolt `--auto` hatókör ennél bővebb (a `status-keys.json` és a `tests/tools/gh` miatt a teljes mátrix); a `can-merge` `--auto` feltételét a Felhasználó oldja fel. **A `--auto --dry-run` hatóköre** (`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list23.7.md`, 2026-10-15, a felvételi tervvel): a teljes mátrix (a `status-keys.json` 26 skill függősége, a `prompts/ci/ci-run-review-merge.sh` a CI-eseteket kéri, a `tests/tools/gh` a futtató magja) — **1209 eset, ~38 perc**; a terv token nélküli részhalmaza (T0 + T1 + T1′) fut. A `Q1` = (a) a `09b` viselkedését nem változtatja, a T3-ját nem érinti.

```framework-test
type: auto
paths:
  - prompts/ci/ci-run-review-merge.sh
  - prompts/scripts/phase-commit.py
  - prompts/ci/ci-run-skill.sh
  - prompts/lang/status-keys.json
  - prompts/skills-hu/09b-merge.md
  - prompts/skills-en/09b-merge.md
  - prompts/lang/hu/09-merge.md
  - prompts/lang/en/09-merge.md
  - prompts/lang/hu/00-project-setup.md
  - prompts/lang/en/00-project-setup.md
  - examples/CI-integration/github/github-pr-round.example.yml
  - examples/CI-integration/github/github-pr-round-antigravity.example.yml
  - tests/lib/t0scripts.py
  - tests/lib/t3.py
  - tests/golden/manifest.txt
  - docs/hu/centralized-ci.md
  - docs/en/centralized-ci.md
  - docs/hu/troubleshooting.md
  - docs/en/troubleshooting.md
  - docs/hu/skills-and-agents.md
  - docs/en/skills-and-agents.md
  - docs/hu/conventions.md
  - docs/en/conventions.md
  - docs/hu/full-flow.md
  - docs/en/full-flow.md
  - ale-spec-directory-structure.md
  - improvements/meta-improve-prompts.md
extra: []
skip_exemptions: []
refresh_states: []
```

## 7. Napló

- 2026-10-15 — felvétel a Felhasználó két kérésével, a `list23.6` demó-próbája után (a `main` `fe00c11`); a két futás (`38759289957`, `38760244032`) és a kód mérve (2. szakasz). Új mérés: a fantom-futás oka nem a CE6 bizonyíték-commitja (az `[skip ci]`-s), hanem hogy aznap nem keletkezett bizonyíték-commit, és a fej a skill saját, `[skip ci]` nélküli `07-validate` commitja maradt; a CE4 behozó commitja sem hordoz `[skip ci]`-t.
- 2026-10-15 — `Q1` lezárva: (a) — a `/as-merge` marad (`D5`); a Felhasználó kérdésére elmagyarázva, mire való: a PR-es, központi CI nélküli projekt PR-köre, ugyanaz a négy lépés, amit központi úton a CI végez.
- 2026-10-15 — bővítés (a Felhasználó kérése): a `--resolve-cycle` hibája a beolvasztás utáni `if: always()` lépésben (a zöld futás végén, az artefaktum ezért kimaradt) → `D6`, `P2b`, `E2b`; mérve (2. szakasz).

## 8. Végrehajtási utasítás

1. A sorrend: `P1` → `P2` → `P2b` → `P3` → `P4` → `P5` → `P6`; csomagonként egy commit (`feat|fix|docs: improve-list23.7 Pk — <félmondat>`), a `-tasks.md` pipájával és egy Napló-sorral.
2. Minden commit előtt a kötelező ellenőrzések (`improvements/framework-development.md` 1.); script-csomagnál a saját T0-esetek (`python3 tests/run-framework-test.py --type smoke --level 0`; a `P4` előtt a referencia-jegyzék eltérése várt); a bukott T0-esetek munkamappáit (`/tmp/alespec-ft-*`) minden futás után törölni kell (a `list23.6` tanulsága: a `/tmp` kvótája betelik).
3. Minden új kiírt szöveg `ui` kulcs, mindkét nyelven.
4. Tokent használó próba nem fut; a demó PR-köre a Felhasználóé.

## 9. Dokumentáció

Mérés: `grep -rlnE 'CE8|ce8_|gh pr merge|skip ci|beolvaszt'` a `docs/hu`, `docs/en`, `README.md`, `README-HU.md`, `ale-spec-directory-structure.md`, `improvements/framework-development.md`, `examples/` és a meta-prompt fájljaiban (2026-10-15). A `Q1` = (a) után a `/as-merge`-et leíró oldalak tartalma nem változik, csak ahol a CI-t és a `/as-merge`-et egy mondatban írják le.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/centralized-ci.md` · `docs/en/centralized-ci.md` | a bevezető (`:22`, `:28` „Az SDD a PR beolvasztásáig tart”), a sávok (`:71`), az `AS_PR_ID` sora (`:150`, „a beolvasztás”), a lépések táblája (`:178` idempotencia, `:182` bizonyíték), a lánc ábrája és a CE8 leírása, a beolvasztás megállásának bekezdése (`list23.6`) | a kör vége a zöld pipa; a beolvasztás az emberé; a CE9 zöld pipánál `exit 0`; minden CI-commit `[skip ci]` (miért: a fej-commit dönt), és hogy a `[skip ci]` a repó minden workflow-ját kihagyja | `D1`, `D2` |
| `docs/hu/troubleshooting.md` · `docs/en/troubleshooting.md` | `:14` („A PR köre zöld pipával megállt a beolvasztásnál”) | a sor megszűnik; új sor: „a CI saját commitjára egy második, jobok nélküli futás jött létre” → régi keret, újratelepítés | `D1`, `D2` |
| `docs/hu/skills-and-agents.md` · `docs/en/skills-and-agents.md` | az `/as-merge` sora (`:24`) | **nem érintett** a lépéseiben (`Q1` = (a)); ha a sor a CI-re is utal, a CI a beolvasztás nélkül | `D5` |
| `docs/hu/conventions.md` · `docs/en/conventions.md` | `Merge stratégia` (`:23`: „a ciklusvég mindkét ágon ez szerint olvaszt be”) | központi úton a beolvasztás módját a PR-en az ember választja; a `/as-merge` és a PR nélküli ciklusvég e szerint olvaszt be | `D3`, `D5` |
| `docs/hu/full-flow.md` · `docs/en/full-flow.md` | `:132` (a PR köre, `as-merge`) | a `/as-merge` beolvaszt (megerősítés után), központi úton a CI csak a pipáig megy | `D5` |
| `ale-spec-directory-structure.md` | `:157` (`conventions-check.py` — „a CI-belépő CE8-a”), `:197` (`ci-run-review-merge.sh`) | a CE8 nélkül; a `[skip ci]` | `D1`, `D2`, `D3` |
| `examples/CI-integration/github/*.example.yml` | a jogok megjegyzése (`:69`, `:89`); „A PR ciklusa” lépés (`:190` környéke) | a CE8 nélkül; a ciklus feloldása a PR-kör előtt | `D2`, `D6` |
| `docs/hu/centralized-ci.md` · `docs/en/centralized-ci.md` | a `--resolve-cycle` leírása (a kapcsolók táblája, `:125` környéke) és a pipeline-példák lépésrendje | beolvadt PR-en az ág nevéből; a példákban a feloldás a kör előtt | `D6` |
| `docs/hu/cycle-artifacts.md` · `docs/en/cycle-artifacts.md` | `:317` | **nem érintett** (mérve: a dokumentum-státusz és a ciklus állapota, nem a CI) | — |
| `improvements/meta-improve-prompts.md` | a `ci-run-review-merge.sh`, a `phase-commit.py` és a `09b` sora; „A promptok aktuális állapota” | `list23.7`-bejegyzések | mind |
| `README.md` · `README-HU.md` · `improvements/framework-development.md` | — | **nem érintett** (mérve: a CE8-at és a beolvasztást nem írják le) | — |
