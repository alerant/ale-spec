# `list28` — A spec és a plan külső review-ja PR/MR-rel, kérésre

> **Állapot:** `Specifikáció alatt` (2026-11-25) — két új skill a spec / plan külső review-jára
> **Branch:** `improve-list28`
>
> A Felhasználó szavaival (2026-11-25, a 18-as beszélgetésben): „2 db új skillt kellene
> létrehozni: as-external-review-create és as-external-review-process. A create arra van, hogy
> PR-t (vagy MR továbbiakban ekvivalens) lehessen kérni a spec vagy a plan reviewra. Ezt csak a
> spec írás és a plan írás szakaszban lehet kérni, amikor a spec/plan piszkozat kész, de még
> nincs készre állítva. HA ekkor nyitunk PR-t, akkor addig nem lehet tovább menni, amíg azt
> valaki más el nem fogadta. A többi fázisban nem lehet meghívni ezt a skillt, el kell utasítani
> a review kérést! Ha kész a PR írjuk ki az url-t és a további teendőket. Ha nem nyitunk PR-t a
> skillel, akkor megy tovább minden ahogy eddig.” — és a `process`-ről: „a gitlabon vagy githubon
> lévő kommenteket összefoglalja, készít egy kivonatot és a felmerülő kérdéseket felteszi, hogy mi
> kerüljön módosításra a review kommentek alapján. Ebből csinál egy artifactot a pr sorszámával és
> jelzi benne hogy spec vagy plan. A spec és plan író tudja olvasni ezt az elkészült artifactot és
> abból javítsa ki a specet vagy tervet.”
>
> Kiinduló bemenet: a 18-as brainstorm munkafájl (`improvements/brainstorm/18-pr-mr-review-uj-megkozelites.md`,
> lezárva, 14 döntéssel). Indul: `main` 748461e (az `origin/main`; a brainstorm 1a8c617-en mért,
> azóta csak az `improvements/jegyzet.md` változott — a tények újramérve, 2. szakasz).
> A 17-es brainstorm (`Spec review: peer` projekt-kapcsoló, a jóváhagyás utáni spec-MR) terve
> **elvetve** — ez a kör váltja ki.

## 1. A kör hatóköre

**Benne van:**

1. **`as-external-review-create`** — új, nem-fázis skill (`hu` / `en`): a teljes folyamat `02`,
   `03a` vagy `03b` fázisában, kész, de még nem készre állított piszkozatra PR / MR-t nyit egy
   review-ágról a ciklus ágára; minden más helyzetben okkal elutasít.
2. **`as-external-review-process`** — új, nem-fázis skill: a review-kommentekből és a PR
   állapotából kivonat-fájlt ír, a módosítandókat a Felhasználóval eldönti, és a fogadó fázis
   parancsát adja.
3. **A fogadó oldal** a `02`, `03a`, `03b` fázisban: a nyitott kivonat bedolgozása, a javítás
   commitja és push a review-ágra, elfogadás után a ciklus ágán a mai lezárás.
4. **A kapu:** új `external-review-check.py`; a közös belépő (`main-ahead-check.py`) terelése; a
   `phase-commit.py` tiltása a `02` / `03a` / `03b` záró commitja előtt.
5. **A CI:** a GitHub PR-kör minták cél-ág szűrése; a `ci-run-review-merge.sh` korai kilépése
   (GitLabon ez adja a review-MR zöld jobját).
6. **Tesztek:** a `gh` / `glab` csonk bővítése, T0- és T1-esetek.
7. **Dokumentáció** mindkét nyelven (9. szakasz).

**Nincs benne:** a quick-flow és az apró út (`L28-D11`); a Bitbucket, az Azure, a Lokális
szolgáltató és a No-VCS projekt (`L28-D12`); projekt-szintű kötelező review-kapcsoló (a 17-es
`Spec review: peer` — elvetve); a jóváhagyott spec / plan driftjének review-ja; a keret általi
automatikus beolvasztás a jóváhagyás után; a ciklusvégi kód-PR (`09a` / `09b`) review-jának
változása; a `tasks.md` review-ja; a szolgáltató ágvédelmének beállítása.

## 2. A mért állapot (2026-11-25, `main` 748461e)

**A fázisok lezárása — ma nincs „kész a piszkozat” állapot.**

- A `spec.md` státuszai `draft` → `open_questions` → `ready_for_plan`
  (`prompts/skills-hu/02-write-spec.md:177`, `:366-370`, tábla `:413-417`). Ha minden kérdés és
  feltevés `[x]` és a minőségellenőrzés átment, a `02` rákérdez (`:381`, a szöveg
  `prompts/lang/hu/02-write-spec.md:15`), és csak az explicit „igen” után írja a
  `ready_for_plan`-t, a `Kapu` bélyeget és commitol (`02-write-spec.md:383`). A kérdés
  pillanatában a státusz `draft` / `open_questions`.
- A `plan.md` két fázisban zár: `03a` → `ready_for_test_plan` (`03a-write-code-plan.md:74`,
  `:641-645`, `:684`, `:694`; „NEM a ciklus plan-fázisának a vége”, `:645`); `03b` →
  `ready_for_tasks` (`03b-write-test-plan.md:58`, `:76`). A `03b` közben a státusz újra
  `open_questions` lehet; a fázist a fejléc `f_gate_code` bélyege különbözteti meg (`:124`).
- A fázisok mechanikus zárókapuja: `02` — `analyze-gate-check --paths-only, --temp-only`
  (`02-write-spec.md:383`); `03a` — `--plan-code-only` (`03a:74`); `03b` — `--plan-only`
  (`03b:76`).
- A következő fázis belépője a `ready_for_*`-ra megáll: `03a-write-code-plan.md:114`,
  `03b-write-test-plan.md:123-125`.
- Újrafuttatáskor a fázis a meglévő dokumentumot beolvassa és folytatja: `02-write-spec.md:81`,
  `03a-write-code-plan.md:84`, `03b-write-test-plan.md:104`.
- A dokumentum-státuszt hat script olvassa (`phase-commit.py`, `analyze-gate-check.py`,
  `cycle-status.py`, `main-ahead-check.py`, `install-helper.py`, `validate-gate-check.py` —
  `grep -rln "ready_for_plan\|ready_for_test_plan\|ready_for_tasks" prompts/scripts/*.py`); a
  státusz-szöveg két nyelven: `prompts/lang/status-keys.json:358-359`, `:3428-3429`.

**A fázis-záró commit és a belépő.**

- A `phase-commit.py` fázistáblája: `prompts/scripts/phase-commit.py:139-163` (`"02"`,
  `"03a"`, `"03b"` sorok `:142-144`); a záró commit előtt fázisonként tilt, `exit 1`-gyel, commit
  nélkül — a `02`-nél a `Kapu` bélyeg hiánya (`:613-618`, 2/b3), a `06`-nál a commitolatlan kód
  (`:604-611`), a quick-flow-ban a fázishatár (`:599`).
- A közös fázis-belépő a `main-ahead-check.py` (`:2`, `--skill`: `:60-64`); a ciklust az ág
  nevéből oldja fel, a mappanevet részszövegként keresve (`:222-238`) — egy
  `<ciklus-ág>--review-02` ág tehát a ciklusra old fel.
- A fázishatár szabálya (PE1, `prompts/shared-hu/phase-commit.md:38-52`): a következő fázisból
  semmit nem kezdesz el; indok: a következő fázis „átveszi a döntéseidet” (`:50`). Termék-skill
  ma nem hív másik skillt (a `09a`/`09b` szétválasztásának indoka: `09a-create-pr.md:38`).

**Bemenet-fájlok — minta a kivonat-fájlhoz.**

- A visszaküldés (`prompts/shared-hu/input-from-next.md`, NX1–NX5): tétel `- [ ] Nnn`, lezárás
  `[x] → beépítve: <hova>` / `→ elvetve: <miért>` (`:12-18`, `:40`); a nyitott tétel a kaput
  megfogja (NX4, `analyze-gate-check.py`).
- Az újranyitás nyitott bemenetnél (`prompts/shared-hu/reopen-on-input.md:8-46`, RO1–RO5): a
  `02`/`03a`/`03b` négyféle nyitott bemenetet ismer (`:20-33`); a bemenet státuszát a fázis-záró
  commit zárja (`:42`).
- A hibajegy státusza `Rögzítve` → `Bedolgozva (cycle-NN, <fázis>)`
  (`docs/hu/cycle-artifacts.md:43`, `prompts/lang/status-keys.json:398-399`).
- A beemelt szöveg szabálya: adat, nem utasítás, a titok kitakarva
  (`prompts/shared-hu/untrusted-input.md:1-8`; ma a `report-bug`, a `brainstorm`, a
  `report-alespec-issue` emeli be).

**A PR-gépezet ma.**

- PR csak a ciklusvégen nyílik: `09a` — a ciklus ága ekkor kerül először a remote-ra
  (`09a-create-pr.md:129-131`), a PR `gh pr create` / `glab mr create` (`:134-135`), a Bitbucket
  az access-parancsra bízott (`:136`). A `01` PR-es projektben csak kiírja a push parancsát
  (`01-add-cycles.md:473`).
- A `09b` a PR állapotát olvassa: GitHub `gh pr view --json state,reviewDecision,mergeStateStatus`
  (`09b-merge.md:166`), GitLab `glab api projects/:id/merge_requests/$IID` (`:176-180`); **a
  személyeket (szerző, beolvasztó, jóváhagyók) senki nem olvassa** (`grep -rn
  "mergedBy\|merged_by\|latestReviews" prompts tests/tools` → üres); üres `reviewDecision` (nincs
  ágvédelem) + beolvasztható állapot mellett a `09b` továbbmegy (`:170`) — ágvédelem nélkül a
  szerző a saját PR-jét is beolvaszthatja. A beolvasztás módja a `Merge type` mező
  (`:188-200`).
- PR-állapotot Python script ma nem olvas; `gh`-t csak az `alespec-issue.py` hív (issue-küldés,
  `:802`).
- A szolgáltatók: a `Szolgáltató` mező értékei `GitHub`, `Bitbucket Cloud`, `Bitbucket Server`,
  `GitLab`, `Lokális (nincs PR)` (`prompts/scripts/doc_parsers.py:1669-1670`); az Azure
  PR-kezelése fejlesztés alatt (`docs/hu/centralized-ci.md:14`).
- A `PR target branch` mező: `prompts/lang/hu/00-project-setup.md:112` (alapból `master`); script
  ma nem olvassa (`grep -rn "PR target" prompts/scripts prompts/ci` → üres).

**A CI.**

- A GitHub-minta minden PR-eseményre indul, ág-szűrés nélkül, a `ready_for_review`-ra is
  (`examples/CI-integration/github/github-pr-round.example.yml:63-65`), csak a draftot hagyja ki
  (`:79`); az antigravity-változat ugyanígy (`github-pr-round-antigravity.example.yml:82-83`,
  `:97`); a GitLab-minta a draft MR-t hagyja ki (`gitlab-pr-round.example.yml:83-85`).
- A futtató a cél-ágat a környezetből veszi (`AS_BASE_REF`, `prompts/ci/ci-run-review-merge.sh:1251-1267`),
  a `PR target branch`-csel nem veti össze; a ciklust a PR diffjéből oldja fel — pontosan egy
  `specs/cycle-*/` mappa változhat (`:651`, `ci-run-skill.sh --resolve-cycle`). Egy review-PR
  (csak `spec.md` / `plan.md`) így ciklus-PR-nek látszana, és a teljes validálás indulna
  (következtetés).

**A quick-flow.** Egy skill, három fázis egy ülésben; az 1. fázis a `spec-plan.md`
(`prompts/skills-hu/quick-flow.md:69`, zárás `:181-182`); a flow ismérve „3-4 lépésben, egy
ülésben/menetben megbízhatóan megoldható”, túlnövéskor a teljes folyamatra váltást javasolja
(`:26-38`).

### 2/b. Az új skill és script bekötési pontjai (mérve, 748461e)

- **A telepítés automatikus:** az `install.sh` / `install.ps1` nem sorol skillt és scriptet; a
  telepített mappa neve a fájlnévből jön (`as-{stem}/SKILL.md`, `prompts/scripts/install-helper.py:1220`;
  a platformok globja `:242-244`, `:1214-1220`, `:1323-1324`, `:1522-1525`, `:1553`, `:1709`) —
  ezért a fájlnév egyezzen a `name:`-mel: `external-review-create.md` → `as-external-review-create`.
  Minden `prompts/scripts/*.py` települ (kivétel öt karbantartó eszköz, `:255-268`).
- **Kötelező, két nyelven:** `prompts/lang/{hu,en}/descriptions.json` (a kulcs a `name`, a
  forrás-frontmatter `description: "(descriptions.json)"`; hiányzó kulcsnál a telepítés megáll,
  `install-helper.py:704-709`; a `lang-parity-check` 11.4, `:344-402`; a `product-text-check`
  PT12 ≤ 150 karakter, PT7: minden `as-…` token létező skill — `product-text-check.py:131-132`,
  `:186-245`; az „alespec” szó kell a Copilot-ellenőrzéshez, `install-helper.py:1163-1170`) és
  `argument-hints.json` (nem üres, 11.4/b, `lang-parity-check.py:405-434`; a T0 a claude / copilot
  frontmatterén méri, `tests/lib/t0.py:222-226`).
- **A segéd-skill frontmattere** a `report-bug.md:1-16` mintája (`name`, `description`, `output`,
  `next`, `scripts`, `shared`); a `scripts:` csak dokumentáció, a T0 a törzsben hivatkozott
  `scripts/<x>.py` létezését méri (`tests/lib/t0.py:81`, `:425-431`).
- **A skill-index:** `docs/{hu,en}/skills-and-agents.md:5-37` — soronként egy `<a id="as-…">`
  horgony; ebből épül a `phase-close-links.json` (`install-helper.py:838-870`); a `help.md`
  „A térkép” táblája (`prompts/skills-hu/help.md:23-38`); az
  `ale-spec-directory-structure.md` minden skillt (`:35-62`) és minden scriptet a hívóival
  (`:137-192`) sorol.
- **A belépő:** a `main-ahead-check.py` a skill nevét normalizálja, és a kivétel-listákon
  (`EXEMPT` / `WARN_ONLY` / `VALUES_EXEMPT` / `SUSPENSION_EXEMPT`) kívül minden belépő-ellenőrzést
  futtat (`prompts/scripts/main-ahead-check.py:137-161`).
- **A `phase-commit.py` / `phase-close.py`** `--phase` választásai beégetettek
  (`phase-close.py:60-61`, `:631-633`; `phase-commit.py:94-98`, `:156-159`).
- **Az új script üzenetei** `ui("<kulcs>")`-on át, a kulcs mindkét nyelvi szeletben
  (`prompts/lang/status-keys.json:458` hu, `:3528` en); a `T0/static_text` az ékezetes literálon
  bukik (`tests/lib/static_text.py:1-14`, `:67-74`).
- **Tesztek:** a T0 telepítési teljessége automatikus (`tests/lib/deps.py:124-127`); a
  referencia-jegyzék (`tests/golden/manifest.txt`) változik — `--type auto --level 0 --accept`;
  a `T0/completeness` csak a `REQUIRED_SCRIPT_CASES`-ben (ma 11) sorolt scriptekre kér T0-esetet
  (`tests/lib/t0scripts.py:8299`, `:8594-8606`); a `tests/script-calls/baseline-*.txt` kézi
  eszköz (`tests/script_calls.py:1-14`).
- **A `gh`-csonk** (`tests/tools/gh`, állapot `<origin>.gh-stub.json`, `:63`): van `pr create`
  (`:217-228`), `pr list` (`:230-237`), `pr view --json` (`:238-244`, a mezők `:190-201` — a nem
  létező kulcs `null`), `pr merge` (`:245-270`), `pr comment` (csak írás, `:272-279`), `api` csak a
  státuszokra (`:336-349`); **hiányzik:** `author`, `mergedBy`, `reviews` / `latestReviews`,
  `comments` a `pr view`-ban, `pr close`, `pr review`, a kommentek visszaolvasása, `api
  …/pulls/<n>/reviews|comments`, `issues/<n>/comments`; **csapda:** minden más `gh api` út `{}`-t
  ad `exit 0`-val (`:352`).
- **A `glab`-csonk** (`tests/tools/glab`, állapot `mrs, statuses, notes`, `:72`): van `mr create`
  (`:158-175`), `mr list` (`:176-193`), `mr view -F json` (`:194-201`), `mr merge` (`:202-234`),
  `mr note` (csak írás, `:235-248`), `api GET …/merge_requests/<iid>` (`:132-144`, `:282-289`);
  **hiányzik:** `author`, `merged_by`, `mr close`, `mr approve`, `api …/approvals`, `…/notes`
  (GET), `…/discussions` („unsupported api”, `exit 1`, `:294`). A csonkok saját próbája
  `T0/scripts/glab-stub/subcommands` (`tests/lib/t0scripts.py:7903-8035`).

## 3. Döntések

A 18-as brainstorm döntései (a Felhasználó szavaival ott rögzítve), a mai `main`-en újramérve.

- **`L28-D1` — Két új, nem-fázis skill, opt-in.** `as-external-review-create` és
  `as-external-review-process`; review-kérés nélkül minden a mai úton megy (a `02`/`03a`/`03b`
  menete, a státuszok, a commitok változatlanok).
- **`L28-D2` — A `create` belépője gépi feltételeket ellenőriz, különben elutasít, okkal.** A
  ciklus a teljes folyamaté (van `spec.md`; nem `cycle-NN_quick-flow_…`); a projekt VCS-es, a
  `Szolgáltató` `GitHub` vagy `GitLab`; a célfázis `02` / `03a` / `03b`, és a dokumentuma nem
  készre állított (`spec.md` nem `ready_for_plan` / `done`; `03a`-nál a `plan.md` nem
  `ready_for_test_plan` / `ready_for_tasks` / `done`; `03b`-nél `ready_for_test_plan` vagy
  `open_questions` PASS-os `f_gate_code` bélyeggel, és nem `ready_for_tasks` / `done`); a
  fázis minden `Knn` kérdése (a `02`-ben az `FT` feltevései is) `[x]`; a fázis mechanikus
  zárókapuja zöld (`02`: `--paths-only, --temp-only`; `03a`: `--plan-code-only`; `03b`:
  `--plan-only`); nincs a fázisnak már nyitott review-ja. Mérés: 2. szakasz, „A fázisok
  lezárása”.
- **`L28-D3` — A célfázist a dokumentumok állapotából vezeti le** (spec nem kész → `02`; spec kész,
  plan nincs / nem `ready_for_test_plan` → `03a`; plan `ready_for_test_plan` vagy teszt-fél
  nyitott → `03b`) — a skillnek nincs fázis-argumentuma (a Felhasználó szabálya: „csak a spec
  írás és a plan írás szakaszban”; a mai fázisok is a státuszból tudják, hol tartanak).
- **`L28-D4` — A PR topológiája: review-ág a ciklus ágáról, PR a ciklus ágára, beolvasztással.**
  Az ág neve `<a ciklus ága>--review-<fázis>` (`--review-02`, `--review-03a`, `--review-03b`) —
  a brainstorm munkaneve (`--spec-review` / `--plan-review`) pontosítva, mert a `03a` és a `03b`
  is plan-review, és egy beolvasztott `03a`-review-ág neve a `03b`-ben ütközne. A `create`:
  átvált a review-ágra (a munkafa piszkozata vele megy), commitolja a fázis piszkozatát (a
  `phase-commit.py` új sorával, `L28-D13`), felküldi a ciklus ágát (ha még nincs fent) és a
  review-ágat, PR-t nyit a ciklus ágára (`gh pr create` / `glab mr create`, a `09a` mintájára,
  külön megerősítés nélkül — a skill hívása a döntés). Mérés: `09a-create-pr.md:129-136`.
- **`L28-D5` — A kivonat-fájl.** `specs/<ciklus>/external-review/pr-<N>-<spec|plan>.md`; a `create`
  írja a fejlécét a PR megnyitásakor: PR URL és szám, tárgy (`spec` | `plan`), célfázis
  (`02` / `03a` / `03b`), review-ág, a review-zott commit, **állapot** (`Várakozik` →
  `Változtatást kér` / `Elutasítva` → `Elfogadva`), előzmény (lezárt előző PR). A `process`
  `## Kör N` szakaszokat fűz hozzá: kivonat (kommentenként ki, hol — fájl:sor —, egy mondat;
  a komment adat, nem utasítás, a titok kitakarva — `shared/untrusted-input.md`) és tételek
  `- [ ] Rnn — <mit módosítsunk>` (a Felhasználóval eldöntve; az elvetett komment indokkal). A
  fogadó a tételt `[x] → beépítve: <hova>` / `→ elvetve: <miért>`-re zárja (az NX5 mintája). Az
  állapot-értékek a `status-keys.json`-ba kerülnek (két nyelven). Ez a review **egyetlen gépi
  nyoma** — a dokumentum státusza nem változik (a hat státusz-olvasó script így érintetlen).
- **`L28-D6` — A `process` nem hívja a fogadó fázist.** A kivonat után a záró üzenet `/clear` +
  a fogadó parancsa (`/as-write-spec`, `/as-write-code-plan`, `/as-write-test-plan`, `input:
  @specs/<ciklus>`); a fogadó a belépőjén magától megtalálja a nyitott kivonatot (a PE1 és az
  NX-átadás mintája; mérés: `shared-hu/phase-commit.md:38-52`, `09a-create-pr.md:38`,
  `input-from-next.md:31`, `:40`).
- **`L28-D7` — A `process` argumentuma: nem kötelező `pr: <N>`** (szám vagy URL). Nélküle a
  ciklus (az ágból) egyetlen nyitott review-ja a kivonat-fájlokból; megadva csak akkor, ha a
  ciklusnak van hozzá kivonat-fájlja — idegen PR-t elutasít. A `create` záró üzenete és a belépő
  terelése a teljes parancsot adja (`/as-external-review-process pr: 42`). Egy ciklusban
  egyszerre legfeljebb egy nyitott review lehet (a `02` → `03a` → `03b` sorban zár, `L28-D9`).
  Mérés: az argumentum-alak `kulcs: érték` (`quick-flow.md:46`).
- **`L28-D8` — „Valaki más elfogadta”:** a PR beolvasztva a ciklus ágára, **és** (a beolvasztó ≠ a
  szerző **vagy** van a szerzőtől különböző jóváhagyó) — a szolgáltató adataiból (GitHub
  `author`, `mergedBy`, `reviews`; GitLab `author`, `merged_by`, `…/approvals`), ágvédelem
  nélkül is. Mérés: 2. szakasz, „A PR-gépezet ma”.
- **`L28-D9` — A kapu két rétegű.** (1) **A belépő terel:** a `02` / `03a` / `03b` belépőjén a
  `main-ahead-check.py` (az `external-review-check.py`-on át) kimondja a fázis review-jának
  állapotát: `Várakozik` → a PR URL-je, STOP; változtatást kér vagy lezárva →
  `/as-external-review-process pr: <N>`; nyitott kivonat-tétel → bedolgozás; beolvasztva és
  elfogadva → váltás a ciklus ágára, `pull --ff-only`, a fázis a megerősítéssel folytatódik. (2)
  **A záró commit tilt:** a `phase-commit.py` a `02` / `03a` / `03b` záró commitja előtt (a 2/b3
  mintájára) megáll, ha a fázisnak van kivonat-fájlja, és a review nincs elfogadva (`L28-D8`),
  vagy a `HEAD` nem a ciklus ága, vagy a beolvasztott PR feje nem őse a `HEAD`-nek. A szolgáltató
  elérhetetlenségénél a kapu `exit 2`, okkal — nem enged át. Mérés: `phase-commit.py:613-618`,
  `main-ahead-check.py:2`.
- **`L28-D10` — Elfogadott PR után nincs javítás; beolvasztás nélkül lezárt PR = elutasítás.** A
  változtatást kérő, nyitva maradó PR a rendes `process`-út (kivonat → fogadó javít → push
  ugyanarra a review-ágra → újranézés). A lezárt PR: a tiltás marad; a `process` „elutasítva”
  jelöléssel dolgozza fel (a kommentek és a lezárás oka); a fogadó átdolgoz; a `create`
  újrahívása **új PR-t** nyit ugyanarról a review-ágról, új kivonat-fájllal és hivatkozással az
  előzőre; a szerző tévedéséből lezárt PR újranyitható. A záró üzenet a másik utat is megemlíti:
  a ciklus elhagyása / újratervezése a `01` eszközeivel.
- **`L28-D11` — A quick-flow nincs benne.** A `create` quick-flow ciklusban elutasít, és a teljes
  folyamatra váltást ajánlja (a `quick-flow.md:31-38` mintájára). Indok (7/o, 7/q): a quick-flow
  egy-ülés modell; ha valaki külső review-t akar rá, az a túlnövés jele — és a quick-flow mérete
  korlát, ebbe a körbe nem kerül szabály.
- **`L28-D12` — Szolgáltatók: GitHub és GitLab.** Bitbucket, Lokális szolgáltató és No-VCS
  projektben a `create` elutasít, okkal (mérés: `doc_parsers.py:1669-1670`,
  `09a-create-pr.md:134-136`, `centralized-ci.md:14`).
- **`L28-D13` — A commitok a `phase-commit.py`-on át.** A `create` piszkozat-commitja és a fogadó
  javító commitja egy új fázistábla-sorral (munkanév `external-review`, `--no-close`, az írási
  határ `cycle`, a titok-védelem a scriptből; a commit-üzenet `cycle-NN: <fázis>-review
  (PR #<N>)` — a `cycle-NN: <fázis-tag>` záró commitokkal nem téveszthető össze, a `07`/`09`
  ezekre nem keres vissza). Mérés: `phase-commit.py:139-163`, 12. elv.
- **`L28-D14` — A CI: GitHubon minta-szűrés, mindenütt korai kilépés** (a Q2 után pontosítva). A
  GitHub-minta (és az antigravity-változat) `on: pull_request: branches: [<PR target branch>]`;
  **a GitLab-minta nem szűr a cél-ágra** (Q2: a „Pipelines must succeed” a pipeline nélküli MR
  beolvasztását is tiltja — a review-MR-re futnia kell egy zöld jobnak); a
  `ci-run-review-merge.sh` a belépés elején összeveti a cél-ágat a `conventions.md` `PR target
  branch` mezőjével, és eltérésnél kiírja, hogy ez nem a ciklus PR-je, majd `exit 0` — ágens,
  pipa, komment és értesítés nélkül; GitLabon ez adja a review-MR zöld pipeline-ját, GitHubon
  biztosíték a nem frissített pipeline-ra. A frissítési útmutató kimondja: GitHubon a szűrő
  beírása (vagy a YAML újramásolása), GitLabon csak a `.ci/` frissítése (újratelepítés). A draft review-PR nem kiút: az elfogadás
  beolvasztás (`L28-D8`), a draft nem olvasztható be, a „ready” jelölés pedig indítja a mintát
  (`github-pr-round.example.yml:65`).
- **`L28-D15` — A review-út végigfutás-ágat kap, és a kör `type: e2e`-vel zár** (Q1, „C legyen”).
  A `tests/lib/e2e.py` egy új ága az `01-add-cycles` kimenetéről (`workspace="review"`): a `02`
  egy változata, amely a megerősítés kérdésénél megáll (piszkozat kész, nincs lezárás) → az
  `external-review-create` (PR nyitva, a kivonat-fájl `Várakozik`, a `phase-commit.py --phase 02`
  `exit 1`) → előkészítés: a csonkban egy másik felhasználó változtatást kér, egy kommenttel →
  az `external-review-process` (`## Kör 1`, legalább egy `Rnn`) → előkészítés: a csonkban a másik
  felhasználó jóváhagy és beolvaszt → a `02` lezár a ciklus ágán (`ready_for_plan`,
  `cycle-NN: 02-spec`, a tétel `[x]`). Mérés: a lépés-szerkezet (`tests/lib/e2e.py:82-121`, az
  ágak `:225-266`, az előkészítés `pr_mode` mintája `:644-667`, a válaszlapok `tests/answers/`).
  **A költségkeret szoros:** a mai végigfutás 1,88 USD a 2,00-ból (`tests/results/20261125T112215Z-e2e/summary.md:34`
  a fő checkoutban), a `02` lépés 0,02, a `09a` / `09b` 0,01 USD (`:19`, `:28-29`) — az új ág
  becsült 0,08–0,10 USD-je belefér, de tartalék alig marad; ha a kör futása a keretet túllépi, a
  végrehajtás megáll, és a keret emelése a Felhasználó döntése (a 2,00 USD az ő döntése,
  `framework-development.md` 6.4).

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| Q1 | Kapjon-e a review-út végigfutás-ágat (a `tests/lib/e2e.py` egy új ága — a meta-prompt ellenőrzési listájának 13. pontja: „egy új fázis-skill vagy ág a végigfutás egy lépése”), vagy elég a T0 (a script és a csonkok) — a tervezett `type: auto` mellett? | lezárva (2026-11-25) | „C legyen” — új végigfutás-ág, és a kör `type: e2e`-vel zár → `L28-D15`, P10, 6.1 |
| Q2 | GitLabon a projekt „Pipelines must succeed” beállítása mellett beolvasztható-e egy review-MR, amelyre a `L28-D14` szerint **nem indul** pipeline? Ha nem, a GitLab-minta cél-ág szűrése (`rules`) helyett a futtató korai kilépése (zöld job) kell. | lezárva (2026-11-25) | Mérve: **nem** — a GitLab dokumentációja szerint a beállítás a pipeline nélküli MR beolvasztását is tiltja, a „Skipped pipelines are considered successful” csak a kihagyott pipeline-ra szól (docs.gitlab.com: *Auto-merge*, *Customize pipeline configuration*, *Troubleshooting merge request pipelines*). Döntés: „A legyen” — GitLabon nincs cél-ág szűrés, a futtató korai kilépése adja a zöld jobot; GitHubon marad a szűrő → `L28-D14`, P8, `E7` |

## 5. Végrehajtási csomagok

Minden csomag mindkét prompt-nyelvi fán (`-hu` és `-en`), a hozzá tartozó dokumentációval
(9. szakasz) és tesztekkel, egy commitban.

- **P1 — A kivonat-fájl alakja és a fogadó szabálya** (`L28-D5`, `L28-D6`). Az állapot-értékek
  (`Várakozik` · `Változtatást kér` · `Elutasítva` · `Elfogadva`; a tételek `beépítve` /
  `elvetve`; a mezők: PR, tárgy, célfázis, review-ág, review-zott commit, előzmény) a
  `prompts/lang/status-keys.json`-ba, két nyelven; a fájl sablonja a `prompts/lang/{hu,en}/`
  alá (horgonyokkal — a `create` és a `process` emeli be); új közös blokk
  `prompts/shared-{hu,en}/external-review-input.md` — a fogadó (`02` / `03a` / `03b`) szabálya az
  NX5 mintájára: a nyitott kivonat a fázis saját bemenete (nem újranyitás — a dokumentum még nem
  kész), a tételek bedolgozása a fázis szabályai szerint, a lezárás `[x] → beépítve / elvetve`
  (elvetés indokkal és a Felhasználó jóváhagyásával), utána a javító commit (`L28-D13`) és push
  a review-ágra; a záró üzenet a PR URL-je és a várakozás. A beemelt szöveg szabálya
  (`shared/untrusted-input.md`) a kivonatra is érvényes.
- **P2 — `external-review-check.py`** (`L28-D2`, `L28-D7`–`L28-D10`). Módok (munkanevek):
  `status --cycle <út> [--pr <N>]` (a ciklus review-jai a kivonat-fájlokból + a szolgáltatótól:
  állapot, célfázis, a teendő parancsa; `exit 0` nincs nyitott / elfogadva · `1` vár /
  változtatást kér / elutasítva · `2` szolgáltató elérhetetlen, hibás fájl, idegen PR);
  `can-create --cycle <út> --phase <02|03a|03b>` (a `create` belépő-feltételei, okkal);
  `can-close --cycle <út> --phase <…>` (a `phase-commit.py` hívja: elfogadva + a `HEAD` a ciklus
  ága + a beolvasztott fej a `HEAD` őse). GitHub: `gh pr view --json
  state,author,mergedBy,reviews,url,baseRefName,headRefName,mergeCommit` és `gh api` a
  kommentekhez; GitLab: `glab api projects/:id/merge_requests/<iid>` (`author`, `merged_by`),
  `…/approvals`, `…/notes`. Az üzenetek `ui()`-kulcsokon. **Csonkok:** a `tests/tools/gh`
  `pr view` mezői (`author`, `mergedBy`, `reviews`, `latestReviews`, `comments`, `mergeCommit`),
  `pr close`, `pr review --approve|--request-changes`, `api …/pulls/<n>/reviews|comments`, és az
  ismeretlen `api` út hibával (ne `{}` / `exit 0`); a `tests/tools/glab` `author`, `merged_by`,
  `mr close`, `mr approve`, `api …/approvals`, `…/notes` (GET) — a „másik felhasználó” a
  csonk állapotában állítható. **T0:** `T0/scripts/external-review-check/<eset>` (nincs review ·
  vár · változtatást kér · elutasítva · elfogadva más jóváhagyóval · a szerző saját
  beolvasztása jóváhagyó nélkül → nem elfogadott · idegen PR · szolgáltató hiba → `exit 2` ·
  GitHub és GitLab), a `REQUIRED_SCRIPT_CASES`-be felvéve; a csonkok saját próbája
  (`T0/scripts/glab-stub/subcommands` + egy `gh`-párja).
- **P3 — `phase-commit.py`** (`L28-D9` (2), `L28-D13`). Új fázistábla-sor (`external-review`,
  `--no-close`, írási határ `cycle`, a commit-üzenet `cycle-NN: <fázis>-review (PR #<N>)`); a
  `02` / `03a` / `03b` záró commitja előtt, a 2/b3 mintájára, az `external-review-check.py
  can-close` (`exit 1`, commit nélkül, az okkal és a parancssal; a szolgáltató hibája →
  `exit 2`). T0-esetek: tiltás nyitott review mellett, átengedés elfogadott review mellett,
  átengedés kivonat-fájl nélkül (a mai út változatlan).
- **P4 — `main-ahead-check.py`** (`L28-D9` (1)). A `02` / `03a` / `03b` belépőjén az
  `external-review-check.py status` hívása és a terelés sora (vár → URL, STOP; változtatást kér
  / elutasítva → `/as-external-review-process pr: <N>`; nyitott kivonat-tétel → bedolgozás;
  elfogadva, de a `HEAD` a review-ágon → váltás a ciklus ágára és `pull --ff-only`). A két új
  skill normalizált neve a kivétel-listák szerint (`main-ahead-check.py:137-161`): a `create` a
  teljes belépőt futtatja; a `process` a review-ágon is fusson. T0-esetek.
- **P5 — `as-external-review-create`** (`L28-D1`–`L28-D4`, `L28-D10`–`L28-D12`). Új skill
  (`prompts/skills-{hu,en}/external-review-create.md`, a `report-bug.md` frontmatter-mintájára),
  `descriptions.json` (≤ 150 karakter, „alespec” szóval) és `argument-hints.json` két nyelven. A
  menet: a belépő (`main-ahead-check.py`) → `external-review-check.py can-create` (elutasításkor
  az ok; quick-flow-nál a flow-váltás, Bitbucket / Lokális / No-VCS-nél a szolgáltató) → a
  review-ág (`<ciklus-ág>--review-<fázis>`; lezárt előző PR után ugyanaz az ág) → a piszkozat
  és a kivonat-fájl fejléce (`Várakozik`, előzménnyel) egy commitban
  (`phase-commit.py --phase external-review`) → push (a ciklus ága, ha nincs fent; a review-ág)
  → `gh pr create` / `glab mr create` a ciklus ágára (a leírás egy rövid útmutató a reviewernek:
  mit nézzen, hogyan fogadja el) → a PR száma a kivonat-fájl nevébe és fejlécébe (a PR szám a
  létrehozás után ismert: a fájl a commit előtt ideiglenes névvel, utána átnevezve, egy második
  commitban — a végrehajtás méri, melyik az egyszerűbb) → záró üzenet: a PR URL-je, a teendők
  (a reviewer jóváhagy / beolvaszt; változtatáskor `/as-external-review-process pr: <N>`;
  elfogadás után a fázis parancsa).
- **P6 — `as-external-review-process`** (`L28-D5`–`L28-D7`, `L28-D10`). Új skill, ugyanígy
  regisztrálva. A menet: a belépő → `external-review-check.py status [--pr <N>]` (idegen PR
  elutasítva) → a kommentek és az állapot a szolgáltatótól → kivonat (adat, titok kitakarva) →
  a kérdések a Felhasználónak (egyszerre egy, kontextussal, ajánlással) → `## Kör N` a
  kivonat-fájlban (`- [ ] Rnn`; lezárt PR-nél `Elutasítva`; elfogadottnál `Elfogadva`, tétel
  nélkül) → commit a review-ágon (`--phase external-review`) → záró üzenet: `/clear` + a
  fogadó parancsa; lezárt PR-nél a ciklus elhagyásának útja is.
- **P7 — A fogadó oldal a `02` / `03a` / `03b`-ben** (`L28-D6`, `L28-D9`). A három skill (és a
  `prompts/lang/{hu,en}/` szövegei) beemelik a `shared/external-review-input.md`-t; a
  megerősítés előtti lépésben (`02-write-spec.md:381`, a `03a` / `03b` megfelelője) egy mondat:
  a review kérhető a `/as-external-review-create`-tel (opt-in; a mai út a megerősítés);
  elfogadott review után a ciklus ágán a mai lezárás. Az ágensek (`as-spec-fixer`,
  `as-plan-fixer`) `called_by`-ja nem változik (a kivonat a fő fázis bemenete) — a végrehajtás
  méri.
- **P8 — A CI** (`L28-D14`). A `github-pr-round.example.yml` és az antigravity-változat
  `on: pull_request: branches: [<PR target branch>]`; a `gitlab-pr-round.example.yml` **nem**
  kap cél-ág szűrést (egy megjegyzés-sor a mintában: miért — a „Pipelines must succeed”); a
  `ci-run-review-merge.sh` belépője a `conventions.md` `PR target branch` mezőjével veti össze a
  cél-ágat, eltérésnél `exit 0` egy sorral, ágens, pipa, komment és értesítés nélkül
  (`ui`-kulcs) — a lépés minden előfeltétel-ellenőrzés előtt fut, hogy a GitLab review-MR job
  titkok és ágens nélkül is zöld legyen. T1-eset (a CI-scriptek determinisztikus esetei között):
  a cél-ág ≠ `PR target branch` → `exit 0`, az ágens- és a szolgáltató-csonk hívása nélkül.
- **P9 — Dokumentáció, regisztráció, referencia-jegyzék.** A 9. szakasz minden sora, mindkét
  nyelven; a `help.md` térképe; a `skills-and-agents` két új sora (és az `as-cycle-status` sor
  záró `|`-a — mellék-lelet, ugyanabban a táblában); `tests/golden/manifest.txt` újraírva
  (`--type auto --level 0 --accept`, a Naplóban megnevezve, mi magyarázza); a meta-prompt.
- **P10 — A végigfutás review-ága** (`L28-D15`). Az ág a `tests/lib/e2e.py`-ban (a lépések, a
  két előkészítés — „változtatást kér” és „jóváhagy és beolvaszt” egy másik felhasználó nevében,
  a csonk állapotában —, az ellenőrzések: a PR állapota, a kivonat-fájl állapota és tételei, a
  `phase-commit.py --phase 02` kódja nyitott és elfogadott review mellett, a záró commit, tiszta
  munkafa); a válaszlapok mindkét projekt-nyelven (`tests/answers/02-write-spec-review.*.md`,
  `external-review-create.*.md`, `external-review-process.*.md`); a `framework-development.md`
  6.6 „Az ágak” listája (a hatodik ág) — ez a keret fejlesztői dokumentációja, a 9. szakasz
  sora.
- **P11 — A kör zárása.** `python3 tests/run-framework-test.py --auto --plan
  improvements/improvement-cycles/improve-list28.md` (`type: e2e`) zöld; az azonosító, a
  költség, az idő és az ismételt lépések a Naplóba. Ha a fő keret (2,00 USD) elfogy: megállás,
  a Felhasználó dönt (`L28-D15`).

## 6. Elfogadási próbák

- **E1** — `lang-parity-check.py` és `--strict`, a `docs-tree-check.py`, a
  `product-text-check.py --check` zöld.
- **E2** — a telepítés (`install.sh --platform claude --prompt-lang hu --project-lang hu`, majd
  `en`) a `.claude/skills/as-external-review-create/SKILL.md`,
  `…/as-external-review-process/SKILL.md` és a `scripts/external-review-check.py` fájlt adja; a
  frontmatterben a `description` és az `argument-hint` kitöltve.
- **E3** — az `external-review-check.py` T0-esetei zöldek mindkét szolgáltatóra; köztük: a
  szerző saját beolvasztása jóváhagyó nélkül **nem** elfogadott; a szolgáltató hibája `exit 2`.
- **E4** — `phase-commit.py --phase 02` nyitott review mellett `exit 1`, commit nélkül;
  elfogadott review után, a ciklus ágán zöld; kivonat-fájl nélkül a mai viselkedés (a meglévő
  `phase-commit` T0-esetek változatlanul zöldek).
- **E5** — `main-ahead-check.py --skill as-write-spec` nyitott review mellett a terelés sorát
  írja (a PR URL-jével, illetve a `process` parancsával).
- **E6** — `external-review-check.py can-create` elutasít: quick-flow ciklusban, Bitbucket /
  Lokális / No-VCS projektben, nyitott kérdés mellett, bukó zárókapu mellett, már nyitott
  review mellett, készre állított dokumentumnál.
- **E7** — a `ci-run-review-merge.sh` olyan PR-en, amelynek cél-ága nem a `PR target branch`,
  `exit 0`-val, pipa, komment és ágens-hívás nélkül lép ki, az előfeltételek (token, ágens)
  hiányában is (T1); a GitHub-minták `branches:` szűrője megvan, a GitLab-mintában nincs
  cél-ág szűrő (`grep -n 'branches:\|TARGET_BRANCH' examples/CI-integration/*/*.yml`).
- **E8** — a régi fogalmak söprése: a 9. szakasz minden sora átvezetve, mindkét nyelven; `grep
  -rn "spec-review\|plan-review" docs prompts` → üres (a végleges ágnév `--review-<fázis>`).
- **E9** — a quick-flow telepített mérete változatlan (≤ 445 sor, mindkét nyelven; 7/q).
- **E10** — a végigfutás review-ága zöld: a `create` után a PR `OPEN` és a `phase-commit.py
  --phase 02` `exit 1`; a `process` után a kivonat-fájlban `## Kör 1` és legalább egy `Rnn`; a
  beolvasztás után a `spec.md` `ready_for_plan`, a `cycle-NN: 02-spec` commit a ciklus ágán, a
  tételek `[x]`, tiszta munkafa.
- **E11** — a kör terve szerinti keret-teszt futás (`type: e2e`) zöld, a 2,00 USD-s fő kereten
  belül (P11).

### 6.1 Tesztelés

**Típus: `e2e`** — a Felhasználó kérésére (Q1, „C legyen”, `L28-D15`). A gépezet
tokenmentesen mérhető: az új script és a két módosult script (`phase-commit.py`,
`main-ahead-check.py`) T0-esetekkel, a bővített `gh` / `glab` csonkokon (P2–P4); a két új skill
telepítése, frontmattere és a hivatkozott script létezése a T0 mátrixában magától (2/b); a
`ci-run-review-merge.sh` korai kilépése T1-esettel (P8); a referencia-jegyzék újraírva (P9). A
két új skill **viselkedését** (a modell a skill szövegét követi-e, a fogadó `02` bedolgozza-e a
kivonatot) csak a végigfutás méri — ezért kap a review-út egy hatodik ágat (P10), és ezért zár
a kör `e2e`-vel. Felmentett `skip` nincs. A költségkeret szoros (`L28-D15`).

```framework-test
type: e2e
skip_exemptions: []
```

A `type: e2e` csak a Felhasználó kérésére: a végigfutás tokenbe kerül (legfeljebb 2 USD, egy
lépés ismétlésére további legfeljebb 1 USD, ~20 perc), ezért a kör alapból a tokenmentes
rétegekkel zár.

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list28.md` kimenete (`type: e2e`, a review-ág még nélkül — azt a P10 adja hozzá):

```
Keret-teszt — típus: e2e; terv: improvements/improvement-cycles/improve-list28.md (type: e2e)
  rétegek: T0; T1; T1′; végigfutás (E2E)
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 837; becsült idő: 286.6 perc
  ⚠ a becslés meghaladja a 60 percet — a futás a határidőnél leáll
  végigfutás: hu-hu · modell: haiku, effort: low (a subagentek is) · keret: 2.00 USD a teljes futásra + 1.00 USD a lépés-ismétlésekre
    1. fő lánc: 00-project-setup → run-tests → 01-add-cycles → 02-write-spec → 03a-write-code-plan → 03b-write-test-plan → 04-write-tasks → 05-analyze → 06-implement → 07-validate → 08-doc-sync → 09-merge-deploy-test
    ág `pr` (a `08-doc-sync` után): 09a-create-pr → 09b-merge
    ág `qf` (a `00-project-setup` után): quick-flow → validate-quick-flow
    ág `sc` (a `00-project-setup` után): small-change
    ág `sc-size` (a `00-project-setup` után): small-change.size
```

A P10 után egy hatodik ág jelenik meg: `review` (az `01-add-cycles` után): `02-write-spec.review` →
`external-review-create` → `external-review-process` → `02-write-spec.review-close`.

**A becslés ebben a futásban nem mérvadó:** a futtató a korábbi futásidőkből becsül
(`tests/results/case-times.json`, gitignore-olt); a felvétel egy friss worktree-ben futott, ahol
ez a fájl nincs (`ls tests/results` → nincs ilyen mappa; a fő checkoutban megvan), ezért
alapértékekkel számolt. Ugyanez a készlet a `list27`-ben 825 esettel 17,8 percet becsült
(`improve-list27.md:543`), és a mért `e2e` futások 15,5–20,3 perc falióra alatt zártak
(`:799`, `:828`, `:851`); a mai végigfutás 20,9 perc, 1,88 USD (a fő checkout
`tests/results/20261125T112215Z-e2e/summary.md:34`). A végrehajtás a P11 előtt a fő checkoutban
(vagy a `case-times.json` mellett) újrafuttatja a `--dry-run`-t, és a valós becslést a Naplóba
írja.

## 7. Napló

- 2026-11-25 — felvétel a 18-as brainstormból (`brainstorm: 18`); ág `improve-list28` az
  `origin/main` 748461e-ről (a helyi `main` a fő checkoutban, ebből a munkamenetből nem
  léptethető — fast-forward, csak az `improvements/jegyzet.md` változott).
- 2026-11-25 — Q1 lezárva: „C legyen” → `L28-D15` (a review-út végigfutás-ága, a kör `type:
  e2e`); mérve a lépés-szerkezet és a mai végigfutás költsége (1,88 / 2,00 USD); P10 (az ág),
  P11 (a zárás), `E10`–`E11`, a 6.1 és a 9. szakasz egy sora.
- 2026-11-25 — Q2 lezárva: mérve (a GitLab dokumentációja) — a „Pipelines must succeed” a
  pipeline nélküli MR-t sem engedi beolvasztani; „A legyen” → `L28-D14` pontosítva (GitLabon
  nincs cél-ág szűrés, a futtató korai kilépése a zöld job; GitHubon marad a szűrő), P8, `E7`,
  a 9. szakasz három sora. Nyitott kérdés nincs.

## 8. Végrehajtási utasítás

1. Csak `Végrehajtásra kész` listán, a `can-implement` kapu után, a Felhasználó jelére.
2. Sorrend: **P1 → P2 → P3 → P4 → P5 → P6 → P7 → P8 → P9 → P10 → P11** (a formátum előbb,
   mert a script olvassa; a script előbb, mert a `phase-commit`, a belépő és a skillek hívják;
   a végigfutás-ág a skillek után).
3. Csomagonként egy commit: `feat|fix|docs: improve-list28 Pk — <egy félmondat>`; előtte a
   kötelező ellenőrzések (`framework-development.md` 1.) és a csomag T0-szintje.
4. Megállás: ha egy mérés a döntésnek ellentmond (pl. a szolgáltató a jóváhagyókat nem adja
   mérhető mezőben), ha egy csomag egy másik kör fájljába írna, vagy ha a keret-teszt piros, és
   a javítás döntést kér.
5. A Napló minden csomagnál egy sort kap (a commit, a próbák).

## 9. Dokumentáció

Mérve (2026-11-25, 748461e): `grep -rnc -E 'spec-questions|plan-questions|input-from-next|újranyit|reopen|Tervezésre kész|Ready for plan|ready_for_plan|ready_for_test_plan|ready_for_tasks|PR target branch|pull_request|as-create-pr|phase-commit|main-ahead-check|gh pr|glab mr|ci-run-review-merge|pr-round' docs/hu docs/en README.md README-HU.md ale-spec-directory-structure.md improvements/*.md examples/**/README.md`, majd fájlonként `grep -n` és `grep -n '^#'`. A `hu` / `en` sorszámok azonosak, kivéve: `alespec-sdlc` (en +7), `quality-gates` (en −1), `centralized-ci` (en +1 a 600. sor körül).

| oldal (hu + en) | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/skills-and-agents.md:5-38` | Skill-index | 2 új sor (`<a id="as-external-review-create">`, `…-process`), a `:28` (`as-report-bug`) sor mintájára; az `as-cycle-status` sor (`:35`) záró `\|`-a (mellék-lelet: ma 5 cella a 4 oszlopos táblában) | D1, P9 |
| `docs/{hu,en}/skills-and-agents.md:13-15` | `as-write-spec` / `-code-plan` / `-test-plan` sora | új bemenet: `external-review/pr-<N>-*.md`; a lezárás feltétele: elfogadott review | D5, D9 |
| `docs/{hu,en}/skills-and-agents.md:41` | a `main-ahead-check.py` bekezdés | a review terelése | D9 |
| `docs/{hu,en}/cycle-artifacts.md:7-46` | a ciklus fájljai (tábla) | új sor `external-review/pr-<N>-<spec\|plan>.md` a `:23-24` után | D5 |
| `docs/{hu,en}/cycle-artifacts.md:100-118` | Visszaküldés | mellé új alszakasz: a külső review kivonata (`Rnn`, ki írja, ki fogyasztja, az állapotok) | D5, D6 |
| `docs/{hu,en}/cycle-artifacts.md:302-317` | a `Kész` státusz-lifecycle | a `Tervezésre kész` / `Teszt-tervezésre kész` / `Task írásra kész` feltételében az elfogadott review | D9 |
| `docs/{hu,en}/full-flow.md:31-32`, `:66-70` | Magas szintű összefoglalás (diagram) | opcionális külső review a `02` és a `03a` / `03b` mellett | D1 |
| `docs/{hu,en}/full-flow.md:204-220` | A tervezési fázisok írási határa | a review-ág, a javító commit és a push | D4, D13 |
| `docs/{hu,en}/full-flow.md:233-242` | A jóváhagyott spec és terv változása | a jóváhagyás: a felhasználó megerősítése + (ha kért) az elfogadott review | D9 |
| `docs/{hu,en}/full-flow.md:262-276` | Példa prompt-folyam ③④⑤ | opcionális `/as-external-review-create` → `/as-external-review-process` lépés | D1, D6 |
| `docs/{hu,en}/process-diagram.md:30-40`, `:96-104` | Tervezési fázis | külső review csomópont | D1 |
| `docs/{hu,en}/quick-start.md:55-96` | Specifikáció; a terv két oldala | egy mondat az opcionális külső review-ról | D1 |
| `docs/{hu,en}/conventions.md:24` | Merge stratégia | a `PR target branch` a CI szűrője; a review-PR célja a ciklus ága | D14 |
| `docs/{hu,en}/conventions.md:36-49` | Branching stratégia | a review-ág neve `<ciklus-ág>--review-<fázis>` | D4 |
| `docs/{hu,en}/conventions.md:100-104` | Fázis-záró commit | a review-commit (`cycle-NN: <fázis>-review (PR #N)`) és a záró commit tiltása | D9, D13 |
| `docs/hu/quality-gates.md:200-239` (en `:199-238`) | A terv kapui és a drift őrei | új bekezdés az `external-review-check.py`-ról (a `:239` visszaküldés mintájára); a belépő (`:204-226`) terelése; a skill → mező tábla (`:211-222`) két új sora | D2, D9 |
| `docs/{hu,en}/troubleshooting.md:7-58` | Tünet, ok, teendő | új sorok: a fázis nem zár (a review nincs elfogadva / a szerző maga olvasztotta be); a `create` elutasít (quick-flow, szolgáltató, nyitott kérdés); a CI a review-PR-en kilép | D2, D8, D14 |
| `docs/{hu,en}/troubleshooting.md:63-103` | Szójegyzék | csak ha a végrehajtás új, a felhasználónak látszó szabály-azonosítót vezet be | — |
| `docs/{hu,en}/centralized-ci.md:32-78` | A lánc végig | a ciklus ágára nyitott review-PR nem indít PR-kört | D14 |
| `docs/{hu,en}/centralized-ci.md:149` | Paraméterek (`AS_BASE_REF`) | a cél-ág ≠ `PR target branch` → korai `exit 0` | D14 |
| `docs/{hu,en}/centralized-ci.md:176-195`, `:265+` | a lépés-tábla; a lépésről lépésre diagram | új „PR-cél szűrő” lépés az előfeltételek előtt | D14 |
| `docs/{hu,en}/centralized-ci.md:629`, `:659`, `:663` | Amit a szolgáltatónál be kell állítani | GitLabon a review-MR-re is fut a job (a „Pipelines must succeed” miatt), a futtató azonnal zölden kilép; a jóváhagyás ajánlása a review-PR-re | D14, Q2 |
| `docs/{hu,en}/centralized-ci.md:739-758`, `:901-925`, `:1040`, `:1067`, `:1130` | A pipeline-minták; GitHub job; kilépő kódok; antigravity; Hibakeresés | a `branches:` szűrő; a korai `0` jelentése; új hibakeresési sor | D14 |
| `docs/{hu,en}/upgrade.md:7-22` | Mit szeretnél? | új sor: GitHubon a PR-kör pipeline cél-ág szűrése (a YAML újramásolása vagy a `branches:` beírása), GitLabon csak a `.ci/` frissítése — ma a pipeline-frissítésről nincs útmutatás (`:41` csak a telepítési megállásról szól) | D14 |
| `docs/hu/alespec-sdlc.md:258-281` (en `:265-288`) | Hol van kódreview és hol vannak tesztek | emberi spec / terv review PR-en, a tervezés közben (opt-in) | D1 |
| `docs/{hu,en}/concepts.md:34-35` | Mit nem állít az ale-spec | a „nem helyettesíti az emberi review-t” sor kiegészítése: a tervezésben kérhető | D1 |
| `README.md:168`, `README-HU.md:168` | A determinisztikus gép | a script-szám (48 / 40 → 49 / 41) | P2 |
| `ale-spec-directory-structure.md` 1.2 (`:62-64` minta), 1.4 (`:98`), 1.6 (új sor; `:157` `phase-commit.py`, `:159` `main-ahead-check.py`), 1.6.a (`:202`, `:205`), 2.3 (`:352-362`, `:408-431`) | skill-tábla; shared; scriptek; CI; a ciklusfa | +2 skill, +1 shared blokk, +1 script, a módosult scriptek és a CI-minták; az `external-review/` mappa | P1–P8 |
| `examples/CI-integration/README.md:3-17` (en), `:23+` (hu) | az öt lépés | a korai `exit 0` | D14 |
| `examples/CI-integration/github/README.md:3-9`, `:26-32` (en), `:40-46`, `:63-69` (hu) | fájltábla; Branch protection | a szűrő; a review-PR a ciklus ágára megy, a szerzőn kívüli elfogadást a keret ellenőrzi | D8, D14 |
| `examples/CI-integration/gitlab/README.md:7`, `:24-30` (en), `:42`, `:59-65` (hu) | merge_request_event; Merging | a review-MR-re is fut a job, és azonnal zöld (a futtató korai kilépése) — a „Pipelines must succeed” így nem blokkolja; cél-ág szűrést ne írjanak a `rules`-ba | D14, Q2 |
| `prompts/skills-{hu,en}/help.md:23-38` | A térkép | a két új parancs | D1 |
| `improvements/framework-development.md` 6.6 (`:187-197`, „Az ágak”) és 6.4 (`:171`, a mért értékek) | A végigfutás | a hatodik ág (a review-út); a mért értékek a kör futása után | D15, P10 |
| `improvements/meta-improve-prompts.md` `:19-31`, `:96-122` (`:112-114`, `:121`), `:140-200` (`:161`, `:168`, `:184`), `:204-240`, `:408-500` | segédparancsok; skill-fájlok; scriptek; shared; az állapot | a két skill, a script, a shared blokk, a módosult scriptek; a `list28` bejegyzése | P9 |

**Nem érintett, mérve** (a fenti grep és `grep -n -E 'as-report-bug|as-cycle-status|as-create-pr|create-pr'`): `docs/{hu,en}/installation.md`, `living-docs.md`, `platform-integration.md`, `plugins.md`, `sonar-plugin.md`, `existing-project.md`, `self-healing-loops.md` (a PR-kör javító hurka nem változik), `docs/{hu,en}/README.md` (új oldal nincs), `model-selection.md` (a két skill a `default` sorba esik), `routes.md` és `lightweight-flow.md` (a quick-flow nem kap review-t — `L28-D11`; legfeljebb egy mondat, ha a végrehajtás szükségesnek méri), `examples/README.md`, `examples/CI-integration/azure-devops/README.md`, `README*.md:66-81` (a leggyakoribb parancsok).
