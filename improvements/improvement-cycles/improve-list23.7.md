# `list23.7` — a PR-kör: a CI saját push-a nem indít új kört, és nincs automatikus beolvasztás

> **Állapot:** `Végrehajtásra kész` (2026-10-15) — validálva három körben (13 + 9 + 7 lelet átvezetve), `Q2` → `D7` (a CI nem futtat beolvasztó skillt)
> **Branch:** `improve-list23.7`
>
> A kör célja a Felhasználó szavaival (2026-10-15, a `list23.6` demó-próbája után): *„ne induljon el még egy action az action commit-jára”* és *„ne legyen automatikus merge, csak kapjon pipát az ágens által a PR”*. A kiváltó eset: az `alespec-demo` PR #1 zöld köre (`38759289957`) a CE6-ban feltolta a skill saját `cycle-01: 07-validate` commitját (`d9d21a4`), ez a PR-en egy `synchronize` eseményt váltott ki, és egy második futás jött létre (`38760244032`, indító `github-actions[bot]`, 0 job, `failure`); ugyanez a zöld kör a CE8-ban emberi döntés nélkül beolvasztotta a PR-t (`5643a35`). A kör a `list23` családba tartozik (a `list23.4`–`23.6` PR-körének folytatása). Kiinduló `main`: `fe00c11`.

## 1. A kör hatóköre

**Benne van:**

1. **A CI push-a nem indít új PR-kört:** a PR-kör futása alatt keletkező **minden** commit — a fő ág behozása (CE4), a CI-ben futó skill saját fázis-commitja (a `phase-commit.py`-on át), a bizonyíték (CE6) és a roadmap lezárása (CE7/b) — `[skip ci]`-t hordoz, így a feltolt fej-commit mindig kihagyja a workflow-t.
2. **Nincs automatikus beolvasztás a központi CI-ben:** a PR-kör vége a zöld pipa a PR fej-commitján (CE7) és a roadmap lezárása (CE7/b); a CE8 (`gh pr merge`) megszűnik, a beolvasztás a PR-en az emberé. A CE9 rövidítése (zöld pipa a fejen → „kész, beolvasztásra vár”, `exit 0`).
3. **A PR ciklusának feloldása beolvasztás után is működik** (a Felhasználó, 2026-10-15: *„de ha lenne automatikus beolvasztás, akkor se jöjjön ilyen üzenet, ezt javítsuk”*): a `ci-run-skill.sh --resolve-cycle` egy közben beolvadt PR-en is megtalálja a ciklust, a valódi „nincs ciklus” üzenete pedig a lehetséges okokat mondja; a minta-pipeline a ciklust a PR-kör előtt oldja fel.
4. **A CI nem futtat beolvasztó skillt** (`Q2`, `L23.7-D7`): a `ci-run-skill.sh` nem fogadja el többé az `as-merge`-et — a központi úton nem marad ágensi beolvasztás.
5. A dokumentáció, a minta-pipeline-ok, a T0/T3 tesztek és a meta-prompt igazítása.

**Nincs benne:**

- a projekt saját CI-jének viszonya a `[skip ci]`-hez (a GitHub a `[skip ci]` fej-commitra a repó **minden** workflow-ját kihagyja — ez ma is így van a CE6/CE7/b commitjainál; mérve a 2. szakaszban, a doksi kimondja);
- az Azure-ág (a CE8 Azure-ága ma is UNDER DEVELOPMENT);
- a PR nélküli ciklusvég (`/as-merge-deploy-test`, helyi beolvasztás a `Merge típusa` szerint) — nem változik;
- a helyi `09b` (`/as-merge`) beolvasztása — marad (`Q1` = (a), `L23.7-D5`): a fejlesztő kifejezett hívására fut, izolált módban megerősítés után olvaszt be, tehát nem automatikus; a CI-ben a `ci-run-skill.sh` nem futtatja többé (`D7`).

## 2. A mért állapot (2026-10-15, `main` `fe00c11`)

**A második futás** (`gh run view 38760244032 -R berkiadamalerant/alespec-demo`, `gh api …/actions/runs/38760244032`): `event: pull_request`, indító `github-actions[bot]`, fej `d9d21a4` „cycle-01: 07-validate” (szerző `alespec CI`), 15:25:49 → 15:25:56, `latest_check_runs_count: 0`, `conclusion: failure`. A kiváltó zöld futás (`38759289957`) naplója: `CE6 — … · nincs új bizonyíték a commitoláshoz` → `✓ push → origin/feature/cycle-01-health (d9d21a4)`; a `CE7/b` nem commitolt (a roadmap a délelőtti futásban már lezárult); `CE8 … ✓ a PR #1 beolvasztva (merge commit)` 15:25:57-kor. A délelőtti futásnál (`38711203105`) a CE7/b `[skip ci]` commitja (`2162a86`) lett a fej — ott nem jött létre második futás.

**A `[skip ci]` útjai** (`prompts/ci/ci-run-review-merge.sh`):

- van: a CE6 bizonyíték-commitja (`push_evidence`, `:310`), a CE7/b roadmap-commitja (`:1146`);
- nincs: a CE4 fő-ág behozó merge-commitja (`:902`, `cycle-NN: ci — origin/<base> behozása (CE4)`); a CI-ben futó skill saját commitja (`phase-commit.py`, a `cycle-NN: 07-validate` alak — a `ci-run-skill.sh` `AS_CI_RUN=1`-et ad a skillnek, `prompts/ci/ci-run-skill.sh:926-945`, de a `phase-commit.py` nem olvassa: `grep -n AS_CI_RUN prompts/scripts/phase-commit.py` üres).
- A fejléc kommentje (`:267`): „A `[skip ci]` optimalizáció, nem teherhordó: a hurkot a CE9 töri meg” — a CE9 a fantom-futást valóban nem engedi kárt tenni, de a futás létrejön, és `failure`-ként áll a PR-en.

**A beolvasztás** (`prompts/ci/ci-run-review-merge.sh`):

- a fő menet: `… → ce7b_close_roadmap` (`:1374`) `→ ce8_merge` (`:1376`); a CE9 zöld pipánál egyenesen a CE8-ra ugrik (`:1331-1332`);
- a CE8 (`ce8_merge`, `:1190-`, a `list23.6` óta `ce8_stop`-pal, `:1161-`) a `conventions-check.py get merge-type` szerint `gh pr merge --squash|--merge|--rebase --match-head-commit`;
- a minta-pipeline-ok jogai: `pull-requests: write   # a PR-komment és a CE8 gh pr merge` (`examples/CI-integration/github/github-pr-round.example.yml:69`, `…-antigravity.example.yml:89`);
- a CE8 türelmi ideje: `AS_MERGE_WAIT` (`:105` fejléc, `:139` `MERGE_WAIT=`, `:1253`); a doksiban `centralized-ci.md` `:166` (a változók táblája), `:317` (ábra), hu `:848` / en `:849` (példa);
- a `conventions-check.py` a CI-belépőben csak a CE8-ban fut (`:1212`, `get merge-type`), és a `CE2` kötelező listájában áll (`:546`); a `CE-PRE` a `main-ahead-check.py --format-only`-t hívja (`:636`) — a CE8 nélkül a `conventions-check.py`-nak nincs hívója a CI-belépőben;
- a beolvasztást ígérő további szövegek: a fejléc (`:6` kilépő kód, `:17`, `:64-65`, `:86`, `:88-92` CE11, `:126` „…pipa, BEOLVASZTÁS” — a `--local` kör is), a `usage` kilépő kódja (`:175`), a `cirm_084` (`:522`), `cirm_097` (`:675`), `cirm_101` (`:696`), `cirm_103` (`:702`), `cirm_193` (`:1323`, a `--dry-run` terve), a `ce9_state` `merge` kimenete (`:866`, `:875`);
- a CI-commitok üzenetei: `grep -nE '(commit|merge) -q' prompts/ci/ci-run-review-merge.sh` → `:310` (CE6, `[skip ci]`), `:902` (CE4 `git merge -q --no-edit -m`, `[skip ci]` nélkül), `:919` (a roadmap-ütközés ága, `commit -q --no-edit`, a merge `-m` üzenetét örökli), `:1146` (CE7/b, `[skip ci]`); a push a `push_evidence`-ben (`:299-`), amelyet a CE6 (`:1347`) és a CE-FAIL (`:431`) is hív, és amely a pusht kihagyja, ha a `HEAD` = a távoli fej (`:321`).

**A CI másik beolvasztó útja** (`prompts/ci/ci-run-skill.sh`): a súgó (`:133`) és a kapuk (`run_gates`, `:710` `as-merge)`) elfogadják az `as-merge` skillt; a `09b` központosított üzemmódban nem kér megerősítést (`09b-merge.md:42`: „a PR elfogadása veszi át”), és `gh pr merge`-et hív (`:181`). Az ágens a kapuk **előtt** fut (a skill-név `case`-e `:889-`, az ágens futása, utána `run_gates`) — egy ismeretlen skillt a kapu (`cis_x00`, `:730`) csak a futás után utasít el. A doksi a skillt felsorolja: `centralized-ci.md` hu `:406` / en `:407`, az ábra `:459`/`:460`, `:499`/`:500`. A minta-pipeline-ok nem hívják.

**A minta-pipeline-ok és a ciklus:** „A PR ciklusa” lépés (`--resolve-cycle` → `PR_CYCLE`) **csak az antigravity-mintában** van (`github-pr-round-antigravity.example.yml:188-197`, a PR-kör `:179` után); a `github-pr-round.example.yml` a ciklust nem oldja fel (az artefaktuma glob-útvonal, `:136-141`).

**A helyi PR-es út** (`prompts/skills-hu/09b-merge.md`, 216 sor; az `-en` pár azonos): a `09b` maga olvaszt be (`:178-184`, `gh pr merge … --delete-branch=false`), izolált üzemmódban a felhasználó megerősítése után (`:42`), és a `:65` kimondja, hogy a `ci-run-review-merge.sh` „pontosan ezt a négy lépést hajtja végre” (`CE11`, a vállalt duplikáció).

**A ciklus feloldása beolvasztás után** (a zöld futás `38759289957` utolsó lépései, 15:25:58): a workflow `if: always()` lépése, „A PR ciklusa” (`echo "PR_CYCLE=$(bash .ci/ci-run-skill.sh --resolve-cycle)" >> "$GITHUB_ENV"`, a demó workflow-ja `:96-99`, a minta `examples/CI-integration/github/github-pr-round-antigravity.example.yml:190`) a CE8 beolvasztása **után** futott; a `resolve_cycle` (`prompts/ci/ci-run-skill.sh:220-262`) az `origin/<base>...HEAD` különbségéből keres, ami a beolvasztás után üres → `cis_004` + `cis_005`: „HIBA: a(z) origin/main...HEAD diff egyetlen specs/cycle-*/ mappát sem érint. Ez nem alespec-ciklus PR-je — a pipeline szűrőjének ki kellett volna zárnia.” A lépés nem bukott (az `echo` sikeres), de a `PR_CYCLE` üres maradt, ezért a következő lépés (`if: always() && env.PR_CYCLE != ''`, a `pr-validate/` artefaktumként) kimaradt — a futás bizonyítéka nem került fel artefaktumként (a CE6 az ágra commitolta). A `ci-run-review-merge.sh` a kör elején ugyanezt hívja (`:565-568`), ott a különbség még nem üres. Ugyanez történik, ha a PR-t a futás közben valaki kézzel beolvasztja — a `D2` után is.

**Tesztek:** `T0/scripts/ci-run-review-merge/ce8-stop` (`tests/lib/t0scripts.py:277-`, a `list23.6` CE8-esete: `DIRTY` → komment, `CLEAN` → `gh pr merge 1 --merge`); a T3 PR-köre (`tests/lib/t3.py:94`: „a PR nem olvadt be a csonkon” — `MERGED` állapotot vár); a `gh`-csonk `pr merge` alparancsa (`tests/tools/gh`).

**A doksi és a szöveg** (`grep -rlnE 'CE8|ce8_|gh pr merge|skip ci|beolvaszt' …`, 9. szakasz): `docs/{hu,en}/centralized-ci.md`, `troubleshooting.md`, `skills-and-agents.md`, `conventions.md`, `full-flow.md`, `ale-spec-directory-structure.md`, a két minta-pipeline, a `00` sablonjának `Review and merge` szakasza, a `09b` (hu + en), a meta-prompt.

## 3. Döntések

- **`L23.7-D1` — minden CI-commit `[skip ci]`-vel.** A PR-kör futása alatt keletkező commitok üzenetének végén `[skip ci]`: (1) a CE4 behozó merge-commitja (`:902`); (2) a `phase-commit.py` — ha `AS_CI_RUN=1` (a `ci-run-skill.sh` adja), a commit-üzenet végére ` [skip ci]` kerül (az önellenőrzés az így képzett üzenetet veti össze); (3) a CE6 és a CE7/b változatlan. **Védőháló:** a `push_evidence` (`:299-`, a CE6 és a CE-FAIL egyaránt hívja) a `git push` előtt — a `HEAD` = távoli fej kilépés (`:321`) **után**, tehát csak ha a push új commitot vinne fel — megnézi a `HEAD` üzenetét; ha nem hordoz `[skip ci]`-t (például egy ágens a `phase-commit.py`-t megkerülve commitolt), egy üres `cycle-NN: ci — [skip ci]` commitot tesz a tetejére (`git commit --allow-empty`), és ezt a naplóban kimondja (`ui` kulcs). Ha a `HEAD` a távoli fej (nincs új commit — a fejlesztő saját, már feltolt commitja), nincs üres commit. **Indok:** a GitHub a `pull_request` eseménynél a fej-commit üzenetét nézi; ami a fejen áll, az dönt (mérve: a délelőtti futásnál a CE7/b `[skip ci]` commitja volt a fej, ott nem jött létre második futás). A fejléc kommentje (`:267`) az új szabályt mondja: a `[skip ci]` a fantom-futást előzi meg, a hurkot továbbra is a CE9 töri meg.
- **`L23.7-D2` — a CE8 megszűnik a központi CI-ben.** A fő menet a CE7/b után `exit 0`-val zár, egy sorral: „minden gépi kapu zöld, a pipa kint van — a beolvasztás a PR-en az emberé” (`ui` kulcs); a CE9 zöld pipánál ugyanezt mondja, `exit 0` (a régi „egyenesen a CE8-ra” helyett). Törlődik: `ce8_merge`, `ce8_stop` és a hozzájuk tartozó `cirm_ce8_*` / `cirm_17x`–`cirm_187`, `cirm_x15` kulcsok, ha más nem használja őket (a `product-text-check.py` / `lang-parity-check.py` és egy `grep` dönti el); a fejléc lépés-táblájának CE8-sora („a kör vége: a pipa; a beolvasztás az emberé”). Törlődik az `AS_MERGE_WAIT` is (`:105`, `:139`). A `conventions-check.py` kikerül a `CE2` kötelező scriptjei közül (`:546`): a CI-belépőben a CE8 volt az egyetlen hívója; a `CE-PRE` a `main-ahead-check.py`-on át méri a kötött mezőket (`:636`). **Igazodik** minden szöveg, amely a beolvasztást ígéri: a fejléc (`:6`, `:17`, `:64-65`, `:86`, `:88-92` — a CE11 duplikáció a `09b` első három lépésére —, `:126`), a `usage` kilépő kódja (`:175`: `0 = zöld, minden gépi kapu zöld — a beolvasztás a PR-en az emberé`), a `cirm_084`, `cirm_097`, `cirm_101`, `cirm_103`, `cirm_193` kulcs (hu + en), a `ce9_state` `merge` kimenete (`done` lesz, a hívója `exit 0`); a `--local` kör sem olvaszt be. A forkos PR ága (`FORK=1`) változatlan értelmű (ott sem olvaszt be). A minta-pipeline-ok `pull-requests: write` joga marad (a PR-komment kéri), a megjegyzése a CE8 nélkül.
- **`L23.7-D3` — a `Merge típusa` szerepe:** a mező marad (a PR nélküli ciklusvég helyi beolvasztása és — `Q1` szerint — a `09b` olvassa); a `conventions-check.py get merge-type` és a `BOUND_FIELDS` sora marad; a `CE-PRE` továbbra is méri (a mező a projekt-konvenció része, a belépő minden fázisban nézi). A doksi kimondja: központi úton a beolvasztás módját a PR-en az ember választja.
- **`L23.7-D5` — a `/as-merge` (09b) marad, ahogy van** (`Q1` = (a), a Felhasználó, 2026-10-15): ez a PR-es, központi CI nélküli (`SDD mode: isolated`) projektek PR-köre, a fejlesztő kézzel hívja, és izolált módban a beolvasztás előtt megerősítést kér — nem automatikus. A beolvasztó lépése (`09b-merge.md:178-184`) nem változik. Csak a duplikációs mondat (`:65`, hu + en) igazodik: a `ci-run-review-merge.sh` az első három lépést hajtja végre (`CE4` + `CE4/b` · `CE5` · `CE7` + `CE7/b`), a negyediket — a beolvasztást — központi úton nem: ott a PR-en az ember olvaszt be (`:42` „a PR elfogadása veszi át” ezzel egyezik). A `Merge típusa` a `09b`-nek továbbra is kell (`D3`).
- **`L23.7-D6` — a ciklus feloldása beolvasztás után is** (a Felhasználó, 2026-10-15): (1) a `resolve_cycle`, ha a `<base>...HEAD` különbség üres **és** a `HEAD` már a cél-ág őse (`git merge-base --is-ancestor HEAD origin/<base>` — a PR beolvadt), a ciklust az ág nevéből oldja fel: a `cycle-NN` szám, és a `specs/` alatt pontosan egy ilyen számú mappa → azt adja vissza (`exit 0`), a stderr-re egy tájékoztató sorral („a PR már beolvadt; a ciklus az ág nevéből: …”, `ui` kulcs); ha az ág neve nem hordoz számot, vagy nem egyértelmű, `exit 2` a pontos okkal; (2) a valódi „nincs ciklus” eset (üres különbség, nem beolvadt PR) üzenete a lehetséges okokat sorolja (a PR nem ciklus-PR; a cél-ág rossz) — a „a pipeline szűrőjének ki kellett volna zárnia” állítás csak egy a lehetséges okok közül; (3) az antigravity-mintában (`github-pr-round-antigravity.example.yml:188-190`) „A PR ciklusa” lépés a PR-kör (`:179`) **elé** kerül (a kör előtt a különbség biztosan nem üres; az artefaktum-lépés a végén ugyanúgy `if: always()`); a `github-pr-round.example.yml` a ciklust nem oldja fel (glob-útvonal, `:141`) — nem érintett; a demó workflow-jának igazítása a Felhasználó lépése (`-tasks.md` D.). **Indok:** a ciklus a PR-é, nem a különbségé — egy beolvadt PR ciklusa ugyanaz marad; a hibaüzenet ne hibáztassa a pipeline-t ott, ahol nem az a hiba.
- **`L23.7-D7` — a CI nem futtat beolvasztó skillt** (`Q2` = (a), a Felhasználó, 2026-10-15): a `ci-run-skill.sh` az `as-merge`-et nem fogadja el többé — a skill-név ellenőrzése az argumentumok feldolgozása után, a ciklus feloldása (`:883`) **előtt** történik: `as-validate|as-validate-quick-flow` · `as-create-pr` · minden más → `cis_x00`, `exit 2` — ciklus-feloldás és ágens nélkül; a `run_gates` `as-merge)` ága (`:710-715`) és a súgó (`:133`, `cis_usage` hu + en) is kikerül; a kommentek igazodnak: `:326` és `:454` („a push, a pipa és a merge a pipeline-é” → a merge az emberé), `:926-` (az `AS_CI_RUN`: a `phase-commit.py` ebből teszi a ` [skip ci]`-t — `D1`). A `09b` `:42` mondata (hu + en): központosított üzemmódban a beolvasztás a PR-en az emberé — a `/as-merge` a PR-es, központi CI nélküli projektek útja (a termék szövegében belső hivatkozás nélkül; vö. `D5`). A `validate-gate-check.py --review-only` és a `vg_h191` súgója nem változik (mérve: a `09b`-t nevezi meg hívónak, a CI-t nem). **Igazodik** a `09a` két mondata (hu + en), amely a CI-beolvasztást ígéri: a záró üzenet egésze (`prompts/lang/{hu,en}/09-merge.md:115`: „A ciklus még nyitott: a PR körének validálása és a merge zárja, az `as-merge` lépésben. … és a beolvasztás. Központosított SDD-ben ezt a CI/CD indítja automatikusan … nincs teendőd” → „A ciklus még nyitott: a PR köre zárja — a fő branch behozása, a validálás a `test-report/pr-validate/` mappába, és a beolvasztás. Izolált SDD-ben ezt az `as-merge` végzi. Központosított SDD-ben a CI/CD indítja automatikusan a PR megnyitására, a beolvasztás nélkül: a zöld pipa után a PR-t te (vagy a PR elfogadója) olvasztod be a szolgáltatónál.”, en ugyanígy) a 3. tilalom (`prompts/skills-{hu,en}/09a-create-pr.md:123`: „a beolvasztás az `as-merge` dolga” → izolált úton az `as-merge` dolga, központosított úton a PR-en az emberé) és a topológia-mondat (`prompts/skills-{hu,en}/09a-create-pr.md:40`: „az `as-merge` a fejlesztő gépén vagy a CI/CD-n fut” → izolált úton a fejlesztő futtatja a PR körét az `as-merge`-dzsel, központosított úton a CI, beolvasztás nélkül). **Indok:** a kör célja, hogy központi úton ne olvasszon be ágens; a minta-pipeline-ok nem hívják, de a script engedte, és az ágens a kapu előtt futott volna.
- **`L23.7-D4` — tesztek, token nélkül:** a `T0/scripts/ci-run-review-merge/ce8-stop` helyett `…/no-merge`: a head SHA-n zöld pipa → a CE9 `exit 0`, a csonk naplójában **nincs** `pr merge`, a PR `OPEN`; egy teljes `--local` kör a csonkon (`DIRTY` állapot mellett is `exit 0`, mert beolvasztás nincs) — a `GH_STUB_MERGE_STATE` megmarad a csonkban (a `09b` T3-ja és a T0 használhatja). Új `T0/scripts/phase-commit/ci-skip-ci`: `AS_CI_RUN=1` mellett a commit üzenete `… [skip ci]`-vel végződik, nélküle nem. A CE6 védőhálója: egy T0-eset két ággal — a feltolandó fej-commit `[skip ci]` nélküli → a push előtt egy üres `[skip ci]` commit kerül rá; a `HEAD` = a távoli fej → nincs üres commit, nincs push. A T3 PR-köre (`tests/lib/t3.py:94`): a várt állapot `OPEN` + a fej SHA-n `success` státusz, nem `MERGED`. Új `T0/scripts/ci-run-skill/resolve-cycle-merged` (`D6`): egy ciklus-ág a csupasz helyi távolin, a cél-ágba beolvasztva → `--resolve-cycle` `exit 0`, a ciklus mappája a kimeneten, a tájékoztató sor a stderr-en; egy ciklus nélküli, nem beolvadt ág → `exit 2`, a lehetséges okokkal; beolvadt, de szám nélküli ágnév → `exit 2`. Új `T0/scripts/ci-run-skill/no-merge-skill` (`D7`): `ci-run-skill.sh as-merge <ciklus>` és ciklus-út nélkül is → `exit 2`, `cis_x00` (a ciklus feloldása sem fut), és a csonk-ágens **nem** fut (a `command` ágens egy jelzőfájlt írna — nem jön létre).

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| `Q1` | A helyi PR-es út (`/as-merge`, `09b`) is hagyja abba a beolvasztást, vagy csak a központi CI? (a) csak a CI: a `09b` a fejlesztő kifejezett hívására fut, izolált módban megerősítés után olvaszt — ez nem automatikus; a `09b` `:65` duplikációs mondata kimondja, hogy a CI a beolvasztás nélkül fut; (b) a `09b` is csak pipát/összefoglalót ad, a beolvasztás mindkét úton a PR-en az emberé (a `09b` beolvasztó lépése és a `Merge típusa` PR-es szerepe megszűnik); (c) a `/as-merge` megszűnik, a PR-es út csak központi CI-vel. | lezárva (2026-10-15) | (a) — a Felhasználó: „amit javasoltál” (a `/as-merge` a PR-es, CI nélküli projektek PR-köre; kézzel hívják, megerősítést kér) | `L23.7-D5`, 1. szakasz, `P3`, `E3`, 9. szakasz |
| `Q2` | (a validálás 5. lelete) A `ci-run-skill.sh` elfogadja az `as-merge`-et, és a `09b` központosított üzemmódban megerősítés nélkül olvaszt be — egy pipeline így ágenssel, ember nélkül olvaszthat be. (a) kivesszük: a `ci-run-skill.sh` nem fogadja el (`exit 2`, ágens nélkül), a `09b` `:42` kimondja, hogy központi úton a beolvasztás az emberé; (b) marad, a lista kimondja, hogy ez a projekt választása. | lezárva (2026-10-15) | (a) — a Felhasználó: „Kivesszük” | `L23.7-D7`, 1. szakasz, `P2c`, `E2c`, 9. szakasz |
| `Q3` | (a validálás 13. lelete) A számolt `--auto` hatókör a teljes mátrix (1209 eset, ~38 perc, tokenekkel), a terv T0 + T1 + T1′. (a) a token nélküli részhalmaz fut, a `can-merge` feltételét a Felhasználó oldja fel; (b) a teljes `--auto` futás. | lezárva (2026-10-15) | (a) — a Felhasználó állandó szabálya (a záró teszt T0 + T1 + T1′; T2/T3 csak kifejezett kérésre) | 6.1, 8. szakasz 4., `E6` |

## 5. Végrehajtási csomagok

- **`P1` — `[skip ci]` minden CI-commiton** (`D1`): `prompts/ci/ci-run-review-merge.sh` (a CE4 merge-üzenete, a `push_evidence` védőhálója, a fejléc kommentje), `prompts/scripts/phase-commit.py` (`AS_CI_RUN` → ` [skip ci]`, a docstring), `ui` kulcsok; `tests/lib/t0scripts.py` — `phase-commit/ci-skip-ci` és a CE6 védőháló esete.
- **`P2` — a CE8 megszűnése** (`D2`, `D3`): `prompts/ci/ci-run-review-merge.sh` (`ce8_merge`, `ce8_stop` és az `AS_MERGE_WAIT` törlése, a `CE2` listája, a záró sor, a CE9 és a `ce9_state`, a fejléc és a `usage`, a `--local` kör), `prompts/lang/status-keys.json` (a megszűnt kulcsok, a `cirm_084`/`097`/`101`/`103`/`193` igazítása, az új záró sor), a két minta-pipeline megjegyzése; `tests/lib/t0scripts.py` (`ce8-stop` → `no-merge`), `tests/lib/t3.py` (a PR-kör várt állapota).
- **`P2b` — a ciklus feloldása** (`D6`): `prompts/ci/ci-run-skill.sh` (`resolve_cycle`, a docstring/súgó), `prompts/lang/status-keys.json` (`cis_004`, `cis_005` átírva, új tájékoztató kulcs), az antigravity-minta (a lépés sorrendje); `tests/lib/t0scripts.py` — `ci-run-skill/resolve-cycle-merged`.
- **`P2c` — a CI nem futtat beolvasztó skillt** (`D7`): `prompts/ci/ci-run-skill.sh` (a skill-név ellenőrzése a ciklus feloldása előtt, a `run_gates` `as-merge)` ága, a súgó, a `:326`/`:454`/`:926` kommentje), `prompts/lang/status-keys.json` (`cis_usage`), `prompts/skills-{hu,en}/09b-merge.md` `:42`, `prompts/skills-{hu,en}/09a-create-pr.md` `:40`, `:123`, `prompts/lang/{hu,en}/09-merge.md` `:115`; `tests/lib/t0scripts.py` — `ci-run-skill/no-merge-skill`.
- **`P3` — a `09b` duplikációs mondata** (`D5`): `prompts/skills-{hu,en}/09b-merge.md` (`:65`: a CI az első három lépést hajtja végre, a beolvasztás központi úton az emberé); a `prompts/lang/{hu,en}/00-project-setup.md` `Review and merge` magyarázata (`:138` környéke: „Csak zöld eredmény után történik a beolvasztás” — központi úton a pipa után, kézzel). A beolvasztó lépés nem változik.
- **`P4` — a referencia-jegyzék** (`python3 tests/run-framework-test.py --type smoke --level 0 --accept`).
- **`P5` — a dokumentáció** (9. szakasz, mindkét nyelven) és a meta-prompt.
- **`P6` — a próbák:** a záró keret-teszt (6.1); a demón a Felhasználó PR-köre (`-tasks.md` D.).

## 6. Elfogadási próbák

- **`E1`** — `grep -nE '(commit|merge) -q[^|]*-m' prompts/ci/ci-run-review-merge.sh` minden találata `[skip ci]`-vel végződő üzenetet ad (a `:902` CE4-merge is; a `:919` `--no-edit` ág a merge `-m` üzenetét örökli); `T0/scripts/phase-commit/ci-skip-ci` zöld (`AS_CI_RUN=1` → `… [skip ci]`; nélküle a régi üzenet); a CE6 védőháló esete zöld.
- **`E2`** — `grep -n "ce8_merge\|ce8_stop\|gh pr merge\|MERGE_WAIT" prompts/ci/ci-run-review-merge.sh` üres; `grep -n "BEOLVASZT\|CE8" prompts/ci/ci-run-review-merge.sh` csak a fejléc „a beolvasztás a PR-en az emberé” sorát adja; `T0/scripts/ci-run-review-merge/no-merge` zöld (zöld pipa → `exit 0`, a záró sor, nincs `pr merge` a csonk naplójában, a PR `OPEN`).
- **`E2b`** — `T0/scripts/ci-run-skill/resolve-cycle-merged` zöld; `grep -n 'szűrőjének ki kellett volna' prompts/lang/status-keys.json` üres; az antigravity-mintában „A PR ciklusa” lépés a „A PR köre” lépés előtt áll.
- **`E2c`** — `T0/scripts/ci-run-skill/no-merge-skill` zöld (`as-merge` → `exit 2`, az ágens nem fut); `grep -n "as-merge" prompts/ci/ci-run-skill.sh` és `grep -n '"cis_usage".*as-merge' prompts/lang/status-keys.json` üres; a `09b` `:42` (hu + en) kimondja, hogy központi úton a beolvasztás a PR-en az emberé; `grep -n "automatikusan\|CI/CD-n fut" prompts/lang/hu/09-merge.md prompts/skills-hu/09a-create-pr.md` (en: `automatically`, `on the CI/CD`) nem ígér CI-beolvasztást.
- **`E3b`** (`D3`) — a `python3 prompts/scripts/conventions-check.py get merge-type --conventions <próba>` változatlanul működik; `grep -n "merge-type" prompts/scripts/doc_parsers.py` megvan (`BOUND_FIELDS`); a `docs/{hu,en}/conventions.md` `Merge stratégia` sora kimondja, hogy központi úton a beolvasztás módját a PR-en az ember választja.
- **`E3`** — a `09b` (hu + en) `:65` mondata a CI három lépését mondja, a beolvasztó lépés (`gh pr merge`) változatlan; `lang-parity-check.py --strict` zöld.
- **`E4`** — a doksi söprése: `grep -rn "CE8\|gh pr merge\|AS_MERGE_WAIT" docs README.md README-HU.md ale-spec-directory-structure.md examples` csak a `/as-merge` (09b) leírásában talál; `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check` zöld.
- **`E5`** — a demó PR-köre az új kerettel (a Felhasználó lépése): a zöld kör után a PR `OPEN`, a fejen zöld pipa, a futások listájában nincs `github-actions[bot]` által indított második futás.
- **`E6`** — a záró keret-teszt zöld (6.1).

### 6.1 Tesztelés

A kör a CI-belépőt (`prompts/ci/ci-run-review-merge.sh`), a `phase-commit.py`-t, a `09b` szövegét és a tesztkészletet (`tests/lib/t0scripts.py`, `tests/lib/t3.py`) érinti. A javasolt terv **token nélküli**: T0 + T1 + T1′ (`--type full --level 0 --level 1 --level 1p`), a `list23.4`–`23.6` mintájára — a változás determinisztikus script-viselkedés, és minden új ága token nélküli T0-esetet kap; a T3 PR-köre (`T3/ci-review-merge/*`) a `claude` CLI-t hívja, ezért nem fut, a várt állapotának változását a T0 `no-merge` esete méri. A valódi próba a demó PR-köre (`E5`, a Felhasználó lépése). A számolt `--auto` hatókör ennél bővebb (a `status-keys.json` 26 skill függősége, a `prompts/ci/*.sh` CI-esetei és a `phase-commit.py` miatt a teljes mátrix); a `Q3` = (a) szerint a token nélküli részhalmaz fut, a Napló a számolt és a futott hatókört is rögzíti, a `can-merge` `--auto` feltételét a Felhasználó oldja fel. A `tests/tools/gh` nem változik (`D4`: a `GH_STUB_MERGE_STATE` marad). **A `--auto --dry-run` hatóköre** (`python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list23.7.md`, 2026-10-15, a validálás utáni `paths:`-szal újramérve): a teljes mátrix (a `status-keys.json` 26 skill függősége, a `prompts/ci/ci-run-review-merge.sh` a CI-eseteket kéri, a `tests/tools/gh` a futtató magja) — **1209 eset, ~38 perc**; a terv token nélküli részhalmaza (T0 + T1 + T1′) fut. A `Q1` = (a) a `09b` viselkedését nem változtatja, a T3-ját nem érinti.

```framework-test
type: auto
paths:
  - prompts/ci/ci-run-review-merge.sh
  - prompts/scripts/phase-commit.py
  - prompts/ci/ci-run-skill.sh
  - prompts/lang/status-keys.json
  - prompts/skills-hu/09b-merge.md
  - prompts/skills-en/09b-merge.md
  - prompts/skills-hu/09a-create-pr.md
  - prompts/skills-en/09a-create-pr.md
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
  - docs/hu/process-diagram.md
  - docs/en/process-diagram.md
  - README.md
  - README-HU.md
  - examples/CI-integration/README.md
  - examples/CI-integration/azure-devops/README.md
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
- 2026-10-15 — validálás (`improve-list23.7-validation.md`): 13 lelet — 11 javítva (a `D1` védőhálójának helye és feltétele, a `D2` kiegészítései: `AS_MERGE_WAIT`, a `CE2` listája, a beolvasztást ígérő szövegek; a `D6` csak az antigravity-mintát érinti; az `E1` mérése, új `E3b`; a 9. szakasz öt új oldala és a sorszámok; a `paths:`), 2 kérdésből döntés: `Q2` → `L23.7-D7`, `P2c`, `E2c` (a CI nem futtat beolvasztó skillt); `Q3` → a token nélküli záró teszt marad (a Felhasználó állandó szabálya).
- 2026-10-15 — a validálás 2. köre: 9 lelet, mind javítva (a `09a` két CI-beolvasztást ígérő mondata a `P2c`-be, a `09-merge.md` vissza a `paths:`-ba; a `D7` ellenőrzése a ciklus feloldása elé; a `vg_h191` nem változik; az `E2c` a `cis_usage`-t is méri; a 9. szakasz: a meta-prompt `:45`, a `skills-and-agents.md:24` kimondva, az Azure-README, a folyamatábra élei, a nem érintett oldalak sora).
- 2026-10-15 — a validálás 3. köre: 7 lelet, mind javítva (az ábra új éle a `PARSE`-ra; a `D6` doksi-helyei: `RC`, `CYCR`, a példasor; a meta-prompt `:174` a `D6`-tal; a `09-merge.md:115` teljes új szövege; a `09a` `:123` tilalma; a `ci-run-skill.sh` elavult kommentjei a `P2c`-be; a fejléc). Döntést kérő lelet a három kör után nem maradt.

## 8. Végrehajtási utasítás

1. A sorrend: `P1` → `P2` → `P2b` → `P2c` → `P3` → `P4` → `P5` → `P6`; csomagonként egy commit (`feat|fix|docs: improve-list23.7 Pk — <félmondat>`), a `-tasks.md` pipájával és egy Napló-sorral.
2. Minden commit előtt a kötelező ellenőrzések (`improvements/framework-development.md` 1.); script-csomagnál a saját T0-esetek (`python3 tests/run-framework-test.py --type smoke --level 0`; a `P4` előtt a referencia-jegyzék eltérése várt); a bukott T0-esetek munkamappáit (`/tmp/alespec-ft-*`) minden futás után törölni kell (a `list23.6` tanulsága: a `/tmp` kvótája betelik).
3. Minden új kiírt szöveg `ui` kulcs, mindkét nyelven.
4. Tokent használó próba nem fut; a demó PR-köre a Felhasználóé.

## 9. Dokumentáció

Mérés: `grep -rlnE 'CE8|ce8_|gh pr merge|skip ci|beolvaszt'` a `docs/hu`, `docs/en`, `README.md`, `README-HU.md`, `ale-spec-directory-structure.md`, `improvements/framework-development.md`, `examples/` és a meta-prompt fájljaiban (2026-10-15). A `Q1` = (a) után a `/as-merge`-et leíró oldalak tartalma nem változik, csak ahol a CI-t és a `/as-merge`-et egy mondatban írják le.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/centralized-ci.md` · `docs/en/centralized-ci.md` | a bevezető (`:22`, `:28` „Az SDD a PR beolvasztásáig tart”), a sávok (`:71`), az `AS_PR_ID` sora (`:150`, „a beolvasztás”), a lépések táblája (`:178` idempotencia, `:182` bizonyíték), a lánc ábrája és a CE8 leírása, a beolvasztás megállásának bekezdése (`list23.6`) | a kör vége a zöld pipa; a beolvasztás az emberé; a CE9 zöld pipánál `exit 0`; minden CI-commit `[skip ci]` (miért: a fej-commit dönt), és hogy a `[skip ci]` a repó minden workflow-ját kihagyja; a környezeti változók táblájából az `AS_MERGE_WAIT` sora (`:166`), a CE8 ábrája (`:317`), a példa (hu `:848` / en `:849`); az `AS_CI_RUN` jelentése (hu `:427` / en `:428`): a `phase-commit.py` ebből teszi a ` [skip ci]`-t | `D1`, `D2` |
| `docs/hu/troubleshooting.md` · `docs/en/troubleshooting.md` | `:14` („A PR köre zöld pipával megállt a beolvasztásnál”) | a sor megszűnik; új sor: „a CI saját commitjára egy második, jobok nélküli futás jött létre” → régi keret, újratelepítés | `D1`, `D2` |
| `docs/hu/skills-and-agents.md` · `docs/en/skills-and-agents.md` | az `/as-merge` sora (`:24`), a cella utolsó mondata („Központosított úton a `ci-run-review-merge.sh` ugyanezt a négy lépést hajtja végre”) | a lépései nem változnak (`Q1` = (a)); az utolsó mondat: központosított úton a `ci-run-review-merge.sh` az első három lépést hajtja végre, a beolvasztás a PR-en az emberé | `D2`, `D5` |
| `docs/hu/conventions.md` · `docs/en/conventions.md` | `Merge stratégia` (`:23`: „a ciklusvég mindkét ágon ez szerint olvaszt be”) | központi úton a beolvasztás módját a PR-en az ember választja; a `/as-merge` és a PR nélküli ciklusvég e szerint olvaszt be | `D3`, `D5` |
| `docs/hu/full-flow.md` · `docs/en/full-flow.md` | `:132` (a PR köre, `as-merge`) | a `/as-merge` beolvaszt (megerősítés után), központi úton a CI csak a pipáig megy | `D5` |
| `ale-spec-directory-structure.md` | `:157` (`conventions-check.py` — „a CI-belépő CE8-a”), `:196` (`ci-run-skill.sh` — a skill-nevek, a `--resolve-cycle`), `:197` (`ci-run-review-merge.sh`, „exit `0` merged or waiting for approval”) | a CE8 nélkül; a `[skip ci]`; beolvadt PR-en a ciklus az ág nevéből; az `as-merge` nélkül | `D1`, `D2`, `D3`, `D6`, `D7` |
| `examples/CI-integration/github/*.example.yml` | a jogok megjegyzése (`:69`, `:89`); az antigravity-mintában „A PR ciklusa” lépés (`:188-190`) | a CE8 nélkül; a ciklus feloldása a PR-kör előtt (csak az antigravity-minta) | `D2`, `D6` |
| `examples/CI-integration/README.md` | `:3`, `:15` (en), `:24`, `:36` (hu): „…a pipa és a beolvasztás”, „exit `0` beolvasztva vagy jóváhagyásra vár” | a beolvasztás nélkül; `exit 0` = minden gépi kapu zöld, a beolvasztás a PR-en az emberé | `D2` |
| `README.md` · `README-HU.md` | `:107` („a validálás … és a merge távoli gépen, gépi futtatásban”), `:230` (a 9. fázis sora: „9b: validálás önjavító hurokkal → merge, a CI/CD-ben”) | központosított úton a CI a pipáig visz, a beolvasztás a PR-en az emberé | `D2` |
| `docs/hu/process-diagram.md` · `docs/en/process-diagram.md` | `:165` (a `09a → 09b` csomópont, „…a CI-ben is … → beolvasztás”) | a `09b` beolvaszt; központi úton a CI a pipáig megy, a beolvasztás az emberé | `D2`, `D5` |
| `docs/hu/centralized-ci.md` · `docs/en/centralized-ci.md` | a `--resolve-cycle` sora a kapcsolók táblájában (hu `:410` / en `:411`), a `--cycle` sora (`:137`), az ábra (`:283`), az adapter leírása (`:388`); a `ci-run-skill.sh` folyamatábrája: az `RC` csomópont (hu `:441` / en `:442`) és a `CYCR` hibaéle (hu `:480` / en `:481`); a példasor (hu `:875` / en `:876`) | beolvadt PR-en az ág nevéből; a minta-pipeline-ban a feloldás a kör előtt | `D6` |
| `docs/hu/centralized-ci.md` · `docs/en/centralized-ci.md` | a `<skill>` sora (hu `:406` / en `:407`); a `ci-run-skill.sh` folyamatábrája: a `GM` csomópont (`:459`/`:460`), a `G2 --> GM` (`:464`/`:465`) és a `GM --> E0` él (`:495`/`:496`), a `PARSE` csomópont (hu `:477` / en `:478`) új éle („ismeretlen skill” → `E2`, a ciklus feloldása és az ágens előtt); a magyarázat (`:499`/`:500`) | az `as-merge` kikerül: a CI nem futtat beolvasztó skillt | `D7` |
| `examples/CI-integration/azure-devops/README.md` | `:3` (en), `:11` (hu): „a keret PR-kezelése (a PR megnyitása és beolvasztása) nincs kész … nem zárulhat beolvasztással” | a PR-kezelés (a PR megnyitása, a komment és a pipa) nincs kész — a beolvasztás nélkül; az Azure-ág viselkedése nincs a körben | `D2` |
| `docs/hu/cycle-artifacts.md` · `docs/en/cycle-artifacts.md` | `:317` | **nem érintett** (mérve: a dokumentum-státusz és a ciklus állapota, nem a CI) | — |
| `improvements/meta-improve-prompts.md` | a `09` család leírása (`:45`: „a `ci-run-review-merge.sh`, ugyanezzel a négy lépéssel” → központi úton a CI az első három lépést végzi, a beolvasztás a PR-en az emberé), a `ci-run-review-merge.sh` (`:175`), a `ci-run-skill.sh` (`:174`: a hívók közül a `09b` kikerül — `D7`; a `--resolve-cycle` beolvadt PR-en az ág nevéből — `D6`), a `conventions-check.py` (`:158`, a CE8 nélkül), a `phase-commit.py` (`:161`) és a `09b` (`:118`) sora; „A promptok aktuális állapota” | `list23.7`-bejegyzések | mind |
| `improvements/framework-development.md` | — | **nem érintett** (mérve: a CE8-at és a beolvasztást nem írja le) | — |
| `docs/{hu,en}/alespec-sdlc.md` (hu `:263` / en `:269`) · `docs/{hu,en}/quality-gates.md` (`:9`, `:177`, hu `:192` / en `:191`) · `docs/{hu,en}/quick-start.md` (`:168-196`) · `docs/hu/concepts.md` (`:35`) · `docs/hu/platform-integration.md` (`:41`) · `docs/{hu,en}/conventions.md` (`:151`, az `AS_CI_RUN` a hook bemenetén) · `examples/CI-integration/github/README.md` (`:9`, `:38`) · `examples/CI-integration/github/github-test-management.example.yml` (`:4`, `:31`) | — | **nem érintett** (mérve, `grep -rlnE 'CE8\|ce8_\|gh pr merge\|skip ci\|beolvaszt\|as-merge[^-]'`: a beolvaszthatóságot a szolgáltatóra bízzák, a PR nélküli vagy az izolált utat írják, a hook `AS_CI_RUN`-ja nem változik) | — |
