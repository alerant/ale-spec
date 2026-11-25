# `list28` — A spec és a plan külső review-ja PR/MR-rel, kérésre

> **Állapot:** `Master merge kész` (2026-11-25) — beolvasztva a main-be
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
6. **Tesztek:** a `gh` / `glab` csonk bővítése, T0-esetek, a végigfutás egy új ága.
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
  feltevés `[x]` és a minőségellenőrzés átment, a `02` rákérdez (`:382`, a szöveg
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
  státusz-szöveg két nyelven: `prompts/lang/status-keys.json:358-362`, `:3428-3432`.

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
  (`prompts/shared-hu/untrusted-input.md:1-7`; ma a `report-bug`, a `brainstorm`, a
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
  `:803`).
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
- A futtató a cél-ágat a környezetből veszi (`AS_BASE_REF`, `prompts/ci/ci-run-review-merge.sh:1251-1268`),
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
  `install-helper.py:697-703`; a `lang-parity-check` 11.4, `:344-402`; a `product-text-check`
  PT12 ≤ 150 karakter, PT7: minden `as-…` token létező skill — `product-text-check.py:131-132`,
  `:186-245`; az „alespec” szó kell a Copilot-ellenőrzéshez, `install-helper.py:1163-1170`) és
  `argument-hints.json` (nem üres, 11.4/b, `lang-parity-check.py:405-434`; a T0 a claude / copilot
  frontmatterén méri, `tests/lib/t0.py:222-226`).
- **A segéd-skill frontmattere** a `report-bug.md:1-16` mintája (`name`, `description`, `output`,
  `next`, `scripts`, `shared`); a `scripts:` csak dokumentáció, a T0 a törzsben hivatkozott
  `scripts/<x>.py` létezését méri (`tests/lib/t0.py:81`, `:425-431`).
- **A skill-index:** `docs/{hu,en}/skills-and-agents.md:11-37` — soronként egy `<a id="as-…">`
  horgony; ebből épül a `phase-close-links.json` (`install-helper.py:838-870`); a `help.md`
  „A térkép” táblája (`prompts/skills-hu/help.md:23-38`); az
  `ale-spec-directory-structure.md` minden skillt (`:35-68`) és minden scriptet a hívóival
  (`:137-192`) sorol.
- **A belépő:** a `main-ahead-check.py` a skill nevét normalizálja, és a kivétel-listákon
  (`EXEMPT` / `WARN_ONLY` / `VALUES_EXEMPT` / `SUSPENSION_EXEMPT`) kívül minden belépő-ellenőrzést
  futtat (`prompts/scripts/main-ahead-check.py:137-161`).
- **A `phase-commit.py` `--phase` választásai a `PHASES` táblából jönnek** (`:139-164`,
  `choices=sorted(PHASES)` `:510`) — egy új sor magától érvényes; a docstring használati táblája
  (`:70-110`) kap egy sort. A `phase-close.py` `--phase` listája beégetett (`:60-61`,
  `:631-633`), de az `external-review` sor `--no-close`, ezért oda nem kell új érték.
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
  (GET), `…/discussions` („unsupported api”, `exit 1`, `:295-296`). A csonkok saját próbája
  `T0/scripts/glab-stub/subcommands` (`tests/lib/t0scripts.py:7905-8007`).

## 3. Döntések

A 18-as brainstorm döntései (a Felhasználó szavaival ott rögzítve), a mai `main`-en újramérve.

- **`L28-D1` — Két új, nem-fázis skill, opt-in.** `as-external-review-create` és
  `as-external-review-process`; review-kérés nélkül minden a mai úton megy (a `02`/`03a`/`03b`
  menete, a státuszok, a commitok változatlanok).
- **`L28-D2` — A `create` belépője gépi feltételeket ellenőriz, különben elutasít, okkal.** A
  ciklus a teljes folyamaté (`cycle_ids.is_quick_flow(<mappanév>)` hamis — `cycle_ids.py:137`,
  ez a `priority` és a `bugfix` quick-flow neveket is fedi —, és van `plan.md` vagy nincs
  `spec-plan.md` — `validate-gate-check.py:1340`, az átnevezés előtti quick-flow ciklusok miatt); a projekt VCS-es, a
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
  `phase-commit.py` új sorával, `L28-D13`), felküldi a ciklus ágát fast-forwarddal (ha nincs
  fent, vagy ha a távoli mögötte jár; ha a távoli előrébb jár vagy elágazott, a `can-create` okkal
  elutasít — a `03a` / `03b` review-jánál a `02` záró commitja különben csak helyben volna, és
  squash után a `pull --ff-only` elbukna) és a
  review-ágat, PR-t nyit a ciklus ágára (`gh pr create` / `glab mr create`, a `09a` mintájára,
  külön megerősítés nélkül — a skill hívása a döntés). Mérés: `09a-create-pr.md:129-136`.
  **A review-ág nem ciklus (Q4):** a `cycle-open.py` `cycle_names` (`:271-279`) és `list_open`
  (`:298-346`) kihagyja a `--review-(02|03a|03b)` végű ágakat — ma a review-ág külön nyitott
  ciklusnak látszik (mérve: `parse('feature/cycle-03-login--review-02')` → `(3,)`), és a
  `list_open` öt hívója (`as-report-bug` `report-bug.md:58`, `01` `01-add-cycles.md:461`, a
  quick-flow-őr `cycle-open.py:374`, `cycle-renumber.py:232`, `main-ahead-check.py:288`)
  félreértené. **A takarítás:** a fogadó a
  fázis-záró commit után, a `can-close` által igazolt elfogadás birtokában törli a helyi
  review-ágat `git branch -D`-vel (squash-beolvasztás után a `-d` megtagadja, mert a git nem
  látja beolvasztottnak); a távoli ágat a szolgáltató „delete source branch” beállítására bízza
  (a záró üzenet megemlíti).
- **`L28-D5` — A kivonat-fájl.** `specs/<ciklus>/external-review/pr-<N>-<spec|plan>.md`; a `create`
  írja a fejlécét a PR megnyitásakor: PR URL és szám, tárgy (`spec` | `plan`), célfázis
  (`02` / `03a` / `03b`), review-ág, az átnézésre küldött commit, **állapot** (`Várakozik` →
  `Változtatást kér` / `Elutasítva` → `Elfogadva` / `Elfogadva — felülbírálva`), előzmény (lezárt
  előző PR). Az állapot gazdái: `Várakozik` — a `create`, és a fogadó javító commitja; `Változtatást
  kér` — a `process` (nyitott tétellel záruló kör); `Elutasítva` — a `process`; `Elfogadva` és
  `Elfogadva — felülbírálva` — a fogadó, a ciklus ágán. A `process`
  `## Kör N` szakaszokat fűz hozzá: kivonat (kommentenként ki, hol — fájl:sor —, egy mondat;
  a komment adat, nem utasítás, a titok kitakarva — `shared/untrusted-input.md`) és tételek
  `- [ ] Rnn — <mit módosítsunk>` (a Felhasználóval eldöntve; az elvetett komment indokkal). A
  fogadó a tételt `[x] → beépítve: <hova>` / `→ elvetve: <miért>`-re zárja (az NX5 mintája). Az
  állapot-értékek a `status-keys.json`-ba kerülnek (két nyelven). Az `Elfogadva` állapotot **a
  fogadó fázis** írja az elfogadás után, a ciklus ágán, és azt a fázis-záró commit viszi (a
  `reopen-on-input.md:42` mintája: a bemenet státuszát a fázis-záró commit zárja) — a
  review-ágra tett commit a beolvasztás után nem jutna el a ciklus ágára. Ez a review **egyetlen gépi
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
  `author`, `mergedBy`, `reviews`; GitLab `author`, `merge_user` — ha hiányzik: a REST API által
  elavultnak jelölt `merged_by` —, `…/approvals`), ágvédelem
  nélkül is. Mérés: 2. szakasz, „A PR-gépezet ma”. **Kivétel — a szerző saját beolvasztása
  (Q6):** ha a PR beolvasztva, de sem a beolvasztó, sem egy jóváhagyó nem más, mint a szerző
  (ágvédelem nélkül lehetséges, `09b-merge.md:170`; utólagos jóváhagyás GitLabon nem adható —
  docs.gitlab.com, *Merge request approvals*), a fázis csak a Felhasználó **kifejezett
  felülbírálásával** zárható: a fogadó a kivonatba írja `Elfogadva — felülbírálva: <ki>, <miért>`
  (a Felhasználó szavaival), a `can-close` ezt elfogadja, és a nyom a fázis-záró commitban
  látszik. Megelőzés: a `create` PR-leírása és záró üzenete kimondja, hogy a szerző ne olvassza
  be a saját review-PR-jét.
- **`L28-D9` — A kapu két rétegű.** (1) **A belépő terel:** a `02` / `03a` / `03b` belépőjén a
  `main-ahead-check.py` az `external-review-check.py status --phase <a fázis>`-t hívja (a fázist a
  skill nevéből adja át); csak **a fázis saját kivonat-fájljai** számítanak (a fejléc célfázisa
  szerint), és a fázis érvényes review-ja a legutolsó közülük. Ha a fázisnak nincs kivonat-fájlja,
  vagy a legutolsó lezárt (`Elfogadva` / `Elfogadva — felülbírálva`) és nincs nyitott tétel, a
  szolgáltatót nem hívja, és a mai kimenetet adja (`L28-D1`). Egyébként **ebben a sorrendben**
  (az első illeszkedő dönt; zárójelben a `status` kódja — `exit 0` + `⚠` sor: a fázis a saját
  szabálya szerint viszi tovább, `prompts/shared-hu/context-check.md:30`; `exit 1`: STOP):
  - (a) beolvasztva és elfogadva (a szolgáltatónál, vagy a kivonatban érvényes `Elfogadva —
    felülbírálva` sor) → váltás a ciklus ágára, `pull --ff-only`, a fejléc `Elfogadva`, a nyitott
    tételek `[x] → elvetve: a PR javítás nélkül elfogadva` (`L28-D10`); a fázis a megerősítéssel
    folytatódik (`exit 0`, `⚠`);
  - (b) beolvasztva, de nem elfogadva (a szerző saját beolvasztása) → a fogadó egyszer
    megkérdezi a Felhasználót; kifejezett felülbírálásnál (ki, miért, a Felhasználó szavaival) a
    ciklus ágára vált, beírja az `Elfogadva — felülbírálva: <ki>, <miért>` sort, és innen (a)
    szerint halad; különben STOP (`exit 0`, `⚠`; `L28-D8`, Q6);
  - (b′) lezárva beolvasztás nélkül, a kivonat még nem `Elutasítva` → `/as-external-review-process
    pr: <N>` (`exit 1`);
  - (c) nyitott `Rnn` tétel → bedolgozás **a review-ágon** (`<ciklus-ág>--review-<fázis>`; ha a
    `HEAD` nem az, előbb átvált) (`exit 0`, `⚠`);
  - (d) a legutóbbi `## Kör N` óta új visszajelzés → `/as-external-review-process pr: <N>`
    (`exit 1`); **visszajelzés** = a szerzőtől különböző felhasználó nem-rendszer kommentje
    (GitLab `system: false`) vagy változtatást kérő / kommentelő review-ja; a jóváhagyás nem
    visszajelzés;
  - (d′) `Elutasítva`, minden tétel `[x]` → `/as-external-review-create` (új PR), vagy a ciklus
    elhagyása / újratervezése a `01` eszközeivel (`exit 1`);
  - (e) minden tétel `[x]`, új visszajelzés nincs → várakozás, a PR URL-je; jóváhagyva, de még
    nincs beolvasztva → „jóváhagyva, beolvasztásra vár” (`exit 1`).

  (2) **A záró commit tilt:** a `phase-commit.py` a `02` / `03a` / `03b` záró commitja előtt (a 2/b3
  mintájára, **a 2/b3 előtt**) az `external-review-check.py can-close --phase <a fázis>`-t hívja;
  a fázis kivonat-fájlja nélkül a mai út, szolgáltató-hívás nélkül. A fájl mellett zöld, ha
  mind teljesül: (i) a review elfogadva a szolgáltatónál (`L28-D8`) **vagy** a kivonatban érvényes
  `Elfogadva — felülbírálva: <ki>, <miért>` sor áll; (ii) a fejléc állapota `Elfogadva` /
  `Elfogadva — felülbírálva`; (iii) a `HEAD` a ciklus ága; (iv) a PR **beolvasztó commitja** a
  `HEAD` őse (GitHub `mergeCommit.oid`; GitLab `merge_commit_sha`, squash-nál
  `squash_commit_sha`, fast-forwardnál `sha` — a review-ág feje squash- és rebase-beolvasztásnál
  nem kerül a ciklus ágára); (v) **a fázis dokumentuma a beolvasztó commit óta csak a fejléc
  lezáró soraiban változott** (Q7: `git diff <beolvasztó commit> HEAD -- <dokumentum>`;
  megengedett a státusz-sor és a fázis saját bélyeg-sora — `02`: `f_gate` a `spec.md`-ben; `03a`:
  `f_gate_code`; `03b`: `f_gate` a `plan.md`-ben, az `f_gate_code` alatt; a mezőnevek a
  `status-keys.json`-ból: `f_status` `:155`, `f_gate` `:236`, `f_gate_code` `:237`; más változásnál
  `exit 1`, egy új review-kör parancsával — a ciklus ágára csak átnézett tartalom kerül,
  `L28-D10`); (vi) nincs nyitott `Rnn` tétel (`L28-D10`, Q3); a korábbi `Elutasítva` kivonat
  csak nyitott tétellel állít meg. A szolgáltató elérhetetlenségénél a kapu `exit 2`, okkal —
  nem enged át. Mérés: `phase-commit.py:613-618`, `main-ahead-check.py:2`,
  `context-check.md:30`, `03a-write-code-plan.md:675`, `03b-write-test-plan.md:749-752`.
- **`L28-D10` — Elfogadott PR után nincs javítás; beolvasztás nélkül lezárt PR = elutasítás.** A
  változtatást kérő, nyitva maradó PR a rendes `process`-út (kivonat → fogadó javít → push
  ugyanarra a review-ágra → újranézés). A lezárt PR: a tiltás marad; a `process` „elutasítva”
  jelöléssel dolgozza fel (a kommentek és a lezárás oka); a fogadó átdolgoz; a `create`
  újrahívása **új PR-t** nyit ugyanarról a review-ágról, új kivonat-fájllal és hivatkozással az
  előzőre; a szerző tévedéséből lezárt PR újranyitható. A záró üzenet a másik utat is megemlíti:
  a ciklus elhagyása / újratervezése a `01` eszközeivel. **A határeset (Q3):** ha a PR elfogadva
  (beolvasztva), de a kivonatban még nyitott `Rnn` tétel áll (a reviewer a javítás előtt
  olvasztott be), a fogadó a ciklus ágán, a záró commit előtt zárja a tételeket: `[x] → elvetve:
  a PR javítás nélkül elfogadva` — a ciklus ágára így csak átnézett tartalom kerül; ha a
  Felhasználó mégis változtatna, az új review-kör (`/as-external-review-create`). A `can-close`
  nyitott tétel mellett nem enged.
- **`L28-D11` — A quick-flow nincs benne.** A `create` quick-flow ciklusban elutasít, és a teljes
  folyamatra váltást ajánlja (a `quick-flow.md:31-38` mintájára). Indok (7/o, 7/q): a quick-flow
  egy-ülés modell; ha valaki külső review-t akar rá, az a túlnövés jele — és a quick-flow mérete
  korlát, ebbe a körbe nem kerül szabály.
- **`L28-D12` — Szolgáltatók: GitHub és GitLab.** Bitbucket, Lokális szolgáltató és No-VCS
  projektben a `create` elutasít, okkal (mérés: `doc_parsers.py:1669-1670`,
  `09a-create-pr.md:134-136`, `centralized-ci.md:14`).
- **`L28-D13` — A commitok a `phase-commit.py`-on át.** A `create` piszkozat-commitja és a fogadó
  javító commitja egy új fázistábla-sorral (munkanév `external-review`, `--no-close`; az írási
  határ be, a stage-szabály `cycle` — `phase-commit.py:136-137`; a titok-védelem a scriptből; két
  új kapcsoló: `--review-of <02|03a|03b>` és `--pr <N>`; a commit-üzenet a **fázisszámmal**, nem a taggal: a PR előtti első commit `cycle-NN:
  02-review` (a szám ekkor még nem ismert), a többi `cycle-NN: 02-review (PR #<N>)`; ugyanígy
  `03a-review` / `03b-review` — a `cycle-NN: 02-spec` alakú záró commitokkal így nem
  téveszthető össze: a `cycle_ids.find_commits` regexe a tag után nem zár (`cycle_ids.py:241`),
  egy `02-spec-review` tárgyat záró commitnak találna). Mérés: `phase-commit.py:139-163`, 12. elv.
- **`L28-D14` — A CI: GitHubon minta-szűrés, mindenütt korai kilépés** (a Q2 után pontosítva). A
  GitHub-minta (és az antigravity-változat) `on: pull_request: branches: [<PR target branch>]`;
  **a GitLab-minta nem szűr a cél-ágra** (Q2: a „Pipelines must succeed” a pipeline nélküli MR
  beolvasztását is tiltja — a review-MR-re futnia kell egy zöld jobnak); a
  `ci-run-review-merge.sh` a belépés elején a **review-PR-t ismeri fel** (Q5): ha a forrás-ág
  (`HEAD_REF`) `--review-(02|03a|03b)`-re végződik, **és** a cél-ág (`BASE`) pontosan ez az ág a
  végződés nélkül (a ciklus ága), kiírja, hogy ez egy spec / terv review-PR, nem a ciklus PR-je,
  majd `exit 0` — ágens, pipa, komment és értesítés nélkül. A `PR target branch` mezőt nem
  használja (szabad szöveg, nem kötött mező, a sablon alapértéke `master` —
  `00-project-setup.md:112`, `doc_parsers.py:1671`; egy hibás érték minden ciklus-PR-t
  validálatlanul engedne át); egy tévesen a fő ágra nyitott review-PR a teljes validálást kapja; GitLabon ez adja a review-MR zöld pipeline-ját, GitHubon
  biztosíték a nem frissített pipeline-ra. A frissítési útmutató kimondja: GitHubon a szűrő
  beírása (vagy a YAML újramásolása), GitLabon csak a `.ci/` frissítése (újratelepítés). A draft review-PR nem kiút: az elfogadás
  beolvasztás (`L28-D8`), a draft nem olvasztható be, a „ready” jelölés pedig indítja a mintát
  (`github-pr-round.example.yml:65`).
- **`L28-D15` — A review-út végigfutás-ágat kap, és a kör `type: e2e`-vel zár** (Q1, „C legyen”).
  A `tests/lib/e2e.py` egy új ága az `01-add-cycles` kimenetéről (`workspace="review"`): a `02`
  egy változata, amely a megerősítés kérdésénél megáll (piszkozat kész, nincs lezárás) → az
  `external-review-create` (PR nyitva, a kivonat-fájl `Várakozik`, a `phase-commit.py --phase 02`
  `exit 1`) → előkészítés: a csonkban egy másik felhasználó változtatást kér, egy kommenttel →
  az `external-review-process` (`## Kör 1`, legalább egy `Rnn`) → a `02` fogadó-lépése (Q3: a
  tétel bedolgozva, `[x] → beépítve`, javító commit és push a review-ágra, a fázis nem zár) →
  előkészítés: a csonkban a másik felhasználó jóváhagy és beolvaszt → a `02` lezár a ciklus ágán
  (`ready_for_plan`, `cycle-NN: 02-spec`, a kivonat-fájl `Elfogadva`). Mérés: a lépés-szerkezet (`tests/lib/e2e.py:82-121`, az
  ágak `:225-266`, az előkészítés `pr_mode` mintája `:644-667`, a válaszlapok `tests/answers/`).
  **A költségkeret szoros:** a mai végigfutás 1,88 USD a 2,00-ból (`tests/results/20261125T112215Z-e2e/summary.md:34`
  a fő checkoutban), a `02` lépés 0,02, a `09a` / `09b` 0,01 USD (`:19`, `:28-29`) — az új ág
  becsült 0,10–0,12 USD-je (öt lépés, a Q3 fogadó-lépésével) a keret határán van; ha a kör futása a keretet túllépi, a
  végrehajtás megáll, és a keret emelése a Felhasználó döntése (a 2,00 USD az ő döntése,
  `framework-development.md` 6.4).

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| Q1 | Kapjon-e a review-út végigfutás-ágat (a `tests/lib/e2e.py` egy új ága — a meta-prompt ellenőrzési listájának 13. pontja: „egy új fázis-skill vagy ág a végigfutás egy lépése”), vagy elég a T0 (a script és a csonkok) — a tervezett `type: auto` mellett? | lezárva (2026-11-25) | „C legyen” — új végigfutás-ág, és a kör `type: e2e`-vel zár → `L28-D15`, P10, 6.1 |
| Q2 | GitLabon a projekt „Pipelines must succeed” beállítása mellett beolvasztható-e egy review-MR, amelyre a `L28-D14` szerint **nem indul** pipeline? Ha nem, a GitLab-minta cél-ág szűrése (`rules`) helyett a futtató korai kilépése (zöld job) kell. | lezárva (2026-11-25) | Mérve: **nem** — a GitLab dokumentációja szerint a beállítás a pipeline nélküli MR beolvasztását is tiltja, a „Skipped pipelines are considered successful” csak a kihagyott pipeline-ra szól (docs.gitlab.com: *Auto-merge*, *Customize pipeline configuration*, *Troubleshooting merge request pipelines*). Döntés: „A legyen” — GitLabon nincs cél-ág szűrés, a futtató korai kilépése adja a zöld jobot; GitHubon marad a szűrő → `L28-D14`, P8, `E7` |
| Q3 | (validálás, 10. lelet) Ha a PR elfogadva (beolvasztva), de a kivonatban még nyitott `Rnn` tétel áll — a végigfutás így tervezte (`L28-D15`), és a valóságban is előfordul, ha a reviewer a javítás előtt beolvaszt —, mi a szabály? (a) a végigfutás kap egy fogadó-lépést a beolvasztás előtt (a valódi út, de ~+0,02 USD a szoros keretben); (b) új szabály: a fogadó a ciklus ágán, a záró commit előtt zárja a tételeket (bedolgozás vagy „elvetve: a PR elfogadva”), az `L28-D10` „nincs javítás” mondata pontosítva. | lezárva (2026-11-25) | „c” — mindkettő: a végigfutás fogadó-lépést kap a beolvasztás előtt (`L28-D15`, P10, `E10`), és a határeset szabálya: elfogadott PR mellett a nyitott tétel `elvetve: a PR javítás nélkül elfogadva`, a változtatás új review-kör; a `can-close` nyitott tétel mellett nem enged (`L28-D10`, P1, P2, `E4`) |
| Q4 | (validálás, 12. lelet) A review-ág a `cycle-open.py --list-open` listájában külön nyitott ciklusnak látszik (mérve: `parse('feature/cycle-03-login--review-02')` → `(3,)`, `cycle-open.py:271`, `:298-347`) — az `as-report-bug`, az `01` és a quick-flow-őr félreérti. (a) a `list_open` / `cycle_names` kihagyja a `--review-(02\|03a\|03b)` végű ágakat (T0-esettel); (b) a fogadó az elfogadás után törli a helyi review-ágat; (c) mindkettő. | lezárva (2026-11-25) | „C” — szűrés a `cycle_names` / `list_open`-ban (T0) és a helyi review-ág törlése `git branch -D`-vel a fázis-záró commit után (squash miatt nem `-d`); a távoli ág a szolgáltatóé → `L28-D4`, P1, P4, P7, `E10`, `E12` |
| Q5 | (validálás, 13. lelet) A CI korai kilépése a szabad szövegű, nem kötött `PR target branch` mezőre épül (`00-project-setup.md:112`, nincs a `BOUND_FIELDS`-ben, `doc_parsers.py:1671`) — rossz vagy hiányzó értéknél minden valódi ciklus-PR validálás nélkül zöld. (a) a kilépés feltétele a forrás-ág `--review-(02\|03a\|03b)` végződése; (b) marad a cél-ág összevetése, de hiányzó / helyőrző / `undecided` mezőnél `exit 2`; (c) mindkettő. | lezárva (2026-11-25) | „c” — a forrás-ág `--review-<fázis>` végződése **és** a cél-ág a végződés nélküli ciklus-ág; a `PR target branch` mezőt a futtató nem használja (mérve: a futtatóban a `HEAD_REF` és a `BASE` a `resolve_cycle` / `ce_pre` előtt ismert, `ci-run-review-merge.sh:1251-1270`) → `L28-D14`, P8, `E7` |
| Q6 | (validálás 2. kör, 7. lelet) A szerző maga olvasztja be a review-PR-t jóváhagyó nélkül (ágvédelem nélkül lehetséges, `09b-merge.md:170`): a `can-close` nem enged, ugyanarról a review-ágról új PR nem nyitható (nincs eltérés). Mi a kiút? Mérve: GitLabon beolvasztás után a jóváhagyás nem módosítható (docs.gitlab.com, *Merge request approvals*); GitHubra hivatalos állítás nincs. | lezárva (2026-11-25) | „A” — kifejezett felülbírálás nyommal: `Elfogadva — felülbírálva: <ki>, <miért>` a kivonatban, a `can-close` elfogadja, a záró commitban látszik; megelőzés a `create` PR-leírásában → `L28-D8`, `L28-D9` (1) (b), P1, P2, P5, `E3` |
| Q7 | (validálás 2. kör, 11. lelet) „A ciklus ágára csak átnézett tartalom kerül” (`L28-D10`) — gépi őr méri-e: (a) a `can-close` a dokumentum diffjét a beolvasztó commit óta (csak a státusz- és a `Kapu`-sor változhat), vagy (b) szövegszabály marad, őr nélkül? | lezárva (2026-11-25) | „A” — a `can-close` gépi őre: a `git diff <beolvasztó commit> HEAD -- <dokumentum>` csak a státusz- és a bélyeg-sorokban mutathat változást, különben `exit 1` az új review-kör parancsával → `L28-D9` (2), P1, P2, `E4` |

## 5. Végrehajtási csomagok

Minden csomag mindkét prompt-nyelvi fán (`-hu` és `-en`), a hozzá tartozó dokumentációval
(9. szakasz) és tesztekkel, egy commitban.

- **P1 — A kivonat-fájl alakja és a fogadó szabálya** (`L28-D5`, `L28-D6`, `L28-D9`, `L28-D10`).
  Az állapot-értékek (`Várakozik` · `Változtatást kér` · `Elutasítva` · `Elfogadva` · `Elfogadva —
  felülbírálva` (ki, miért; `L28-D8`, Q6); a tételek `beépítve` / `elvetve`; a mezők: PR, tárgy,
  célfázis, review-ág, az átnézésre küldött commit, előzmény) a `prompts/lang/status-keys.json`-ba,
  két nyelven; a fájl sablonja a `prompts/lang/{hu,en}/` alá (horgonyokkal — a `create` és a
  `process` emeli be). Új közös blokk `prompts/shared-{hu,en}/external-review-input.md` — a fogadó
  (`02` / `03a` / `03b`) szabálya, a `L28-D9` (1) eseteinek folytatása:
  - (c) a nyitott kivonat a fázis saját bemenete (nem újranyitás — a dokumentum még nem kész),
    **a review-ágon**; a tételek bedolgozása a fázis szabályai szerint, lezárás `[x] → beépítve /
    elvetve` (elvetés indokkal és a Felhasználó jóváhagyásával); a javító commit a fejlécet
    `Várakozik`-ra írja (ugyanabban a commitban, `phase-commit.py --phase external-review
    --review-of <fázis> --pr <N>`), push a review-ágra; a záró üzenet a PR URL-je és a
    várakozás;
  - (a) elfogadás után a ciklus ágán: a fejléc `Elfogadva`, a nyitott tételek `elvetve: a PR
    javítás nélkül elfogadva` (Q3); a dokumentum tartalmán ekkor már nem változtat — csak a
    fejléc lezáró sorain; a változtatás új review-kör (`L28-D9` (2) (v), Q7); ezt a fázis-záró
    commit viszi;
  - (b) a szerző saját beolvasztásánál egy kérdés a felülbírálásról (`L28-D8`);
  - (d′) `Elutasítva` állapotban a záró üzenet a `create` parancsát adja (új PR), és a ciklus
    elhagyásának útját — nem a várakozást;
  - a fázis-záró commit után a helyi review-ág törlése (`git branch -D`, `L28-D4`, Q4) — előtte
    a helyi review-ág feje és a beolvasztott PR feje (GitHub `headRefOid`, GitLab `sha`)
    összevetve; eltérésnél megáll, és a hiányzó kivonatot a ciklus ágára veszi át.

  A beemelt szöveg szabálya (`shared/untrusted-input.md`) a kivonatra is érvényes.
- **P2 — `external-review-check.py`** (`L28-D2`, `L28-D7`–`L28-D10`). Módok (munkanevek):
  - `status --cycle <út> --phase <02|03a|03b> [--pr <N>]` — a `L28-D9` (1) eseteit adja, a
    kódjaival: `exit 0` (nincs review vagy lezárt, kimenet nélkül; (a), (b), (c) egy `⚠` sorral) ·
    `exit 1` ((b′), (d), (d′), (e), egy sorral és a parancssal) · `exit 2` (szolgáltató
    elérhetetlen, hibás fájl, idegen PR). Csak a fázis saját kivonat-fájljai számítanak; lezárt
    vagy hiányzó fájlnál nincs szolgáltató-hívás (Bitbucket-, Lokális, No-VCS projektben és
    hálózat nélkül is). **A feldolgozott visszajelzés jele:** a `## Kör N` rögzíti az utolsó
    feldolgozott review / komment azonosítóját (GitHub review- és komment-`id`, GitLab
    note-`id`); a „visszajelzés” a `L28-D9` (1) (d) szerint (a szerzőé, a rendszer-jegyzet és a
    jóváhagyás nem az). **Több kivonat-fájl:** a legutolsó dönt; a korábbi `Elutasítva` csak
    nyitott tétellel állít meg.
  - `can-create --cycle <út> --phase <02|03a|03b>` — a `create` belépő-feltételei (`L28-D2`),
    okkal; elutasít, ha az előző, lezárt kivonatban nyitott `Rnn` áll, vagy a távoli ciklus-ág
    előrébb jár / elágazott (`L28-D4`).
  - `can-close --cycle <út> --phase <02|03a|03b>` — a `phase-commit.py` hívja; a feltételei a
    `L28-D9` (2) (i)–(vi) pontjai.

  A szolgáltató: GitHub `gh pr view --json
  state,author,mergedBy,reviews,url,baseRefName,headRefName,headRefOid,mergeCommit` és `gh api` a
  kommentekhez; GitLab `glab api projects/:id/merge_requests/<iid>` (`author`, `merge_user` —
  hiányában `merged_by` —, `merge_commit_sha`, `squash_commit_sha`, `sha`), `…/approvals`,
  `…/notes` (`system` mező). Az üzenetek `ui()`-kulcsokon.

  **Csonkok:** a `tests/tools/gh` `pr view` mezői (`author`, `mergedBy`, `reviews`,
  `latestReviews`, `comments`, `mergeCommit`, `headRefOid`), `pr close`, `pr review
  --approve|--request-changes`, `api …/pulls/<n>/reviews|comments`, és az ismeretlen `api` út
  hibával (ne `{}` / `exit 0`); a `tests/tools/glab` `author`, `merge_user`, `merged_by`,
  `merge_commit_sha`, `squash_commit_sha`, `mr close`, `mr approve`, `api …/approvals`, `…/notes`
  (GET, rendszer-jegyzettel is) — a „másik felhasználó” a csonk állapotában állítható.

  **T0** (`T0/scripts/external-review-check/<eset>`, GitHub és GitLab, a
  `REQUIRED_SCRIPT_CASES`-be felvéve): a `status` minden esete (a)–(e) a kódjával; a `process`
  után a bedolgozás (c), a javító commit után a várakozás (e) és a fejléc `Várakozik`; GitLab
  rendszer-jegyzet a javító push után → (e), nem (d); GitHub `APPROVED` beolvasztás nélkül → (e)
  „jóváhagyva, beolvasztásra vár”; a szerző saját beolvasztása → (b), `exit 0` `⚠`-tel, a
  felülbírálás sora után (a); egy `Elfogadva` `02`-kivonat mellett a `--phase 03a` szolgáltató
  nélkül `exit 0`; kivonat-fájl nélkül, `gh` / `glab` nélküli `PATH`-szal `exit 0`, kimenet
  nélkül; a `can-close` (i)–(vi) minden tagadó ága `exit 1` (köztük: a felülbírálás ki / miért
  nélkül; a fejléc még `Változtatást kér`; egy tartalmi mondat változott; egy `f_gate` sor a
  `03a`-review után), és zöld squash- és merge-commit beolvasztással, valamint két kivonat-fájl
  (`Elutasítva` + `Elfogadva`) mellett; a `can-create` elutasít nyitott tétellel az `Elutasítva`
  fájlban és elágazott távoli ciklus-ágnál; idegen PR és szolgáltató-hiba → `exit 2`. A csonkok
  saját próbája (`T0/scripts/glab-stub/subcommands` + egy `gh`-párja).
- **P3 — `phase-commit.py`** (`L28-D9` (2), `L28-D13`). Új fázistábla-sor
  `"external-review": ("{review}-review{pr}", True, "cycle", None, None)` és két új kapcsoló:
  `--review-of <02|03a|03b>` (ennél a sornál kötelező) és `--pr <N>` (megadva: ` (PR #<N>)`) —
  a tárgy-sablon ma csak a `{bugfix}`-et ismeri (`phase-commit.py:718`, `:158`); a
  docstring használati táblája (`:70-110`) egy sort kap. Az `external-review` sor `exit 1`-gyel
  megáll, ha a `HEAD` nem `<ciklus-ág>--review-<fázis>`. A `02` / `03a` / `03b` záró commitja
  előtt — **a 2/b3 előtt** — az `external-review-check.py can-close --phase <fázis>` (`exit 1`,
  commit nélkül, az okkal és a parancssal; a szolgáltató hibája → `exit 2`). T0-esetek: tiltás
  nyitott review mellett, a `can-close` saját üzenetével (a spec érvényes `Kapu` bélyeggel, hogy
  csak a review-kapu állíthasson meg); `Kapu` bélyeg nélküli spec nyitott review mellett → a
  `can-close` üzenete, nem a 2/b3-é; átengedés elfogadott review mellett; átengedés a fázis
  kivonat-fájlja nélkül (a mai út változatlan); a review-commitok tárgya `cycle-NN: 02-review`
  és `cycle-NN: 02-review (PR #1)`, és a `cycle_ids.py --commit <mappa> 02-spec` egyiket sem
  találja; `--phase external-review` a ciklus ágán → `exit 1`.
- **P4 — `main-ahead-check.py`** (`L28-D9` (1)). A `02` / `03a` / `03b` belépőjén az
  `external-review-check.py status --phase <a fázis>` hívása (a fázist a skill nevéből adja át) és
  a terelés sora, a `L28-D9` (1) sorrendjében: (a), (b), (b′), (c), (d), (d′), (e). A két új
  skill normalizált neve a kivétel-listák szerint (`main-ahead-check.py:137-161`): a `create` a
  teljes belépőt futtatja; a `process` a review-ágon is fusson. A közös `context-check` blokk
  (`prompts/shared-{hu,en}/context-check.md:29-30`: ma hat vizsgálat, `exit 1` → STOP, „a kiírt
  parancs munkáját… nem végzed el”) a hetedik vizsgálattal bővül — **egy tagmondat a meglévő
  felsorolásban, új sor nélkül**, mert a quick-flow is beemeli (`quick-flow.md:20`; a telepített
  quick-flow ma 440 / 442 sor, a korlát 445); a kimenetek és a folytatás szabálya (a ciklus ágára
  váltás, a `pull`, a tételek bedolgozása vagy `elvetve` zárása a fogadó saját lépése) a
  `shared/external-review-input.md`-be kerül, amelyet csak a `02` / `03a` / `03b` emel be; a
  `main-ahead-check.py` docstringje („Hat vizsgálat”) ugyanígy. **A `cycle-open.py`** (`L28-D4`,
  Q4): a `cycle_names` és a `list_open` kihagyja a `--review-(02|03a|03b)` végű ágakat (helyi és
  távoli-követő), a docstring kimondja. T0-esetek (a belépő terelése; a `--list-open` egy
  review-ág mellett egyetlen nyitott ciklust ad).
- **P5 — `as-external-review-create`** (`L28-D1`–`L28-D4`, `L28-D10`–`L28-D12`). Új skill
  (`prompts/skills-{hu,en}/external-review-create.md`, a `report-bug.md` frontmatter-mintájára),
  `descriptions.json` (≤ 150 karakter, „alespec” szóval) és `argument-hints.json` két nyelven;
  `doc_parsers.SKILL_REQUIRED_FIELDS` (`doc_parsers.py:1442-1458`) két új sora:
  `external-review-create` és `external-review-process` → `review_and_merge` (a `Szolgáltató` ott
  áll), T0-esettel. A menet: a belépő (`main-ahead-check.py`) → `external-review-check.py can-create` (elutasításkor
  az ok; quick-flow-nál a flow-váltás, Bitbucket / Lokális / No-VCS-nél a szolgáltató) → a
  review-ág (`<ciklus-ág>--review-<fázis>`; lezárt előző PR után ugyanaz az ág) → (1) a
  piszkozat commitja (`phase-commit.py --phase external-review --review-of <fázis>`, tárgy
  `cycle-NN: <fázis>-review`)
  → push (a ciklus ága fast-forwarddal, `L28-D4`; a review-ág) → `gh pr create` / `glab mr create` a ciklus ágára (a leírás egy rövid
  útmutató a reviewernek: mit nézzen, hogyan fogadja el — és hogy a szerző nem olvaszthatja be
  maga, `L28-D8`; a leírás egy horgonyos szöveg a `prompts/lang/{hu,en}/external-review-create.md`-ben,
  nem a modell saját szövege) → (2) a `pr-<N>-<spec|plan>.md` fejléce
  (`Várakozik`, előzménnyel) egy második commitban (`--review-of <fázis> --pr <N>`), push a
  review-ágra — a PR száma csak a
  létrehozás után ismert, ideiglenes fájlnév nincs → záró üzenet: a PR URL-je, a teendők
  (a reviewer jóváhagy / beolvaszt; változtatáskor `/as-external-review-process pr: <N>`;
  elfogadás után a fázis parancsa).
- **P6 — `as-external-review-process`** (`L28-D5`–`L28-D7`, `L28-D10`). Új skill, ugyanígy
  regisztrálva. A menet: a belépő → `external-review-check.py status --phase <a kivonat
  célfázisa> [--pr <N>]` (idegen PR elutasítva) → a kommentek és az állapot a szolgáltatótól →
  kivonat (adat, titok kitakarva; csak a `L28-D9` (1) (d) szerinti visszajelzés) → a kérdések a
  Felhasználónak (egyszerre egy, kontextussal, ajánlással) → `## Kör N` a kivonat-fájlban (az
  utolsó feldolgozott azonosítóval; `- [ ] Rnn`; ha nincs mit tételesíteni, tétel nélkül is) →
  a fejléc: nyitott tétellel záruló körnél `Változtatást kér`, lezárt PR-nél `Elutasítva`;
  elfogadott PR-nél nem ír, hanem a fogadó parancsát adja (az `Elfogadva` a fogadóé, `L28-D5`) →
  commit és push a review-ágra (`--phase external-review --review-of <fázis> --pr <N>`) → záró
  üzenet: `/clear` + a fogadó parancsa; lezárt PR-nél a ciklus elhagyásának útja is.
- **P7 — A fogadó oldal a `02` / `03a` / `03b`-ben** (`L28-D6`, `L28-D9`). A három skill (és a
  `prompts/lang/{hu,en}/` szövegei) beemelik a `shared/external-review-input.md`-t; a
  megerősítés előtti lépésben (`02-write-spec.md:382`, a `03a` / `03b` megfelelője) egy mondat:
  a review kérhető a `/as-external-review-create`-tel (opt-in; a mai út a megerősítés);
  elfogadott review után a ciklus ágán a mai lezárás, utána a helyi review-ág törlése
  (`git branch -D`, a `shared/external-review-input.md` szerint), a záró üzenetben egy sor a
  távoli ágról. Az ágensek (`as-spec-fixer`,
  `as-plan-fixer`) `called_by`-ja nem változik (a kivonat a fő fázis bemenete) — a végrehajtás
  méri.
- **P8 — A CI** (`L28-D14`). A `github-pr-round.example.yml` és az antigravity-változat
  `on: pull_request: branches: [<PR target branch>]`; a `gitlab-pr-round.example.yml` **nem**
  kap cél-ág szűrést (egy megjegyzés-sor a mintában: miért — a „Pipelines must succeed”); a
  `ci-run-review-merge.sh` belépője a review-PR-t a forrás- és a cél-ág párjából ismeri fel
  (`<ciklus-ág>--review-<fázis>` → `<ciklus-ág>`, `L28-D14`, Q5), ekkor `exit 0` egy sorral, ágens,
  pipa, komment és értesítés nélkül
  (`ui`-kulcs) — a lépés a cél-ág feloldása után (`ci-run-review-merge.sh:1251-1268`), a
  `resolve_cycle` (`:1269`) és a `ce_pre` (`:1271`, a token és az ágens ellenőrzése) előtt fut,
  hogy a GitLab review-MR job ágens és token nélkül is zöld legyen (a `load_secrets` `:1242` token
  nélkül nem áll meg; a forrás-ág a `ce1_workspace`-ben, `:557-568`, a cél-ág a `:1251-1268`
  blokkban dől el — a `conventions.md` a felismeréshez nem kell). T0-eset (a futtató csonkos esetei a T0-ban élnek: `T0/scripts/ci-run-review-merge/<eset>`,
  `tests/lib/t0scripts.py:8411-8589`): `review-pr-skip` (GitHub és GitLab — a review-PR → `exit 0`,
  a `gh` / `glab`-csonk naplójában nincs írás, ágens-hívás nincs); `review-pr-wrong-base` (a
  review-ág a fő ágra nyitva — nincs korai kilépés); `cycle-pr-bad-target-field` (valódi
  ciklus-PR hibás `PR target branch` mezővel — nincs korai kilépés).
- **P9 — Dokumentáció, regisztráció, referencia-jegyzék.** A 9. szakasz minden sora, mindkét
  nyelven; a `help.md` térképe; a `skills-and-agents` két új sora (és az `as-cycle-status` sor
  javítása — mellék-lelet, ugyanabban a táblában: a 4. és az 5. cella összevonása, záró `|`); `tests/golden/manifest.txt` újraírva
  (`--type auto --level 0 --accept`, a Naplóban megnevezve, mi magyarázza); a meta-prompt.
- **P10 — A végigfutás review-ága** (`L28-D15`). Az ág a `tests/lib/e2e.py`-ban, az
  `01-add-cycles` kimenetéről (`workspace="review"`):
  - **előkészítés `review_mode`** az ág első lépése elé, a `pr_mode` mintájára (`e2e.py:644-667`):
    `Szolgáltató` GitHub, `Repository URL`, `PR target branch` `main`, `Merge típusa` squash, a
    ciklus ágának push-a — a `00` utáni projekt távoli szolgáltató nélküli
    (`tests/answers/00-project-setup.hu.md:2`), és enélkül a `create` elutasít;
  - **lépések:** `02-write-spec.review` (a megerősítés kérdésénél megáll) →
    `external-review-create` → előkészítés „változtatást kér” (egy másik felhasználó, egy
    kommenttel, a csonk állapotában) → `external-review-process` → `02-write-spec.review-fix`
    (Q3: bedolgozás, javító commit és push a review-ágra, a fázis nem zár) → előkészítés
    „jóváhagy és beolvaszt” (a másik felhasználó, squash) → `02-write-spec.review-close`;
  - **ellenőrzések:** a PR állapota és ágai, a kivonat-fájl állapota és tételei, a review-commitok
    tárgya, a `phase-commit.py --phase 02` kódja és üzenete nyitott és elfogadott review mellett,
    a záró commit, tiszta munkafa (`E10`);
  - **válaszlapok** mindkét projekt-nyelven: `tests/answers/02-write-spec-review.*.md`,
    `02-write-spec-review-fix.*.md`, `02-write-spec-review-close.*.md` (a megerősítésre „igen”),
    `external-review-create.*.md`, `external-review-process.*.md`;
  - a `framework-development.md` 6.6 „Az ágak” listája (a hatodik ág) — a keret fejlesztői
    dokumentációja, a 9. szakasz sora.
- **P11 — A kör zárása.** `python3 tests/run-framework-test.py --auto --plan
  improvements/improvement-cycles/improve-list28.md` (`type: e2e`) zöld; az azonosító, a
  költség, az idő és az ismételt lépések a Naplóba. Ha a fő keret (2,00 USD) elfogy: megállás,
  a Felhasználó dönt (`L28-D15`).

## 6. Elfogadási próbák

- **E1** — `lang-parity-check.py` és `--strict`, a `docs-tree-check.py`, a
  `product-text-check.py --check` zöld.
- **E2** — a telepítés (`./install.sh --platform claude --prompt-lang hu --project-lang hu --path
  <scratch> --force --sdd-mode isolated`, majd `en`) a
  `<scratch>/.claude/skills/as-external-review-{create,process}/SKILL.md` és a
  `<scratch>/.claude/scripts/external-review-check.py` fájlt adja; a frontmatterben a
  `description` és az `argument-hint` kitöltve.
- **E3** — az `external-review-check.py` T0-esetei zöldek mindkét szolgáltatóra; köztük: a
  szerző saját beolvasztása jóváhagyó nélkül **nem** elfogadott, `Elfogadva — felülbírálva: <ki>,
  <miért>` sorral elfogadott, ki / miért nélkül nem; a szolgáltató hibája `exit 2`.
- **E4** — `phase-commit.py --phase 02` (a spec érvényes `Kapu` bélyeggel) nyitott review
  mellett `exit 1`, commit nélkül, a `can-close` saját üzenetével; elfogadott review, de a `HEAD` a
  review-ágon → `exit 1`; a beolvasztó commit nem őse a `HEAD`-nek → `exit 1`; elfogadva, de
  nyitott `Rnn` tétel → `exit 1`; a dokumentum tartalma a beolvasztás óta változott (nem csak a
  fejléc lezáró sorai) → `exit 1`; elfogadott review, de a fejléc még `Változtatást kér` → `exit 1`; elfogadott review
  után, a ciklus ágán zöld (squash- és merge-commit beolvasztással is); kivonat-fájl nélkül a mai viselkedés (a meglévő
  `phase-commit` T0-esetek változatlanul zöldek).
- **E5** — `main-ahead-check.py --skill as-write-spec` a `L28-D9` (1) minden esetében a terelés
  sorát írja: (a) elfogadva, a `HEAD` a review-ágon → a váltás; elfogadva, nyitott tétellel → a
  tételek zárásának módja; (b) a szerző saját beolvasztása → a felülbírálás felajánlása
  (`exit 0`, `⚠`), a felülbírálás sora után (a); (b′) lezárt PR → a `process` parancsa; (c)
  nyitott tétel → bedolgozás, a `HEAD` a ciklus ágán → előbb a váltás a review-ágra; (d) új
  visszajelzés → a `process` parancsa; (d′) `Elutasítva`, minden tétel `[x]` → a `create`
  parancsa; (e) várakozás → a PR URL-je. Kivonat-fájl nélkül, és egy `Elfogadva` `02`-kivonat
  mellett a `--skill as-write-code-plan` is, `gh` / `glab` nélküli `PATH`-szal a mai kimenet; a
  meglévő belépő-esetek változatlanul zöldek.
- **E6** — `external-review-check.py can-create` elutasít: quick-flow ciklusban, Bitbucket /
  Lokális / No-VCS projektben, nyitott kérdés mellett, bukó zárókapu mellett, már nyitott
  review mellett, készre állított dokumentumnál; enged és a célfázist adja (a spec nem kész →
  `02`; a spec kész, a plan piszkozat → `03a`; a plan `ready_for_test_plan` → `03b`); elutasított
  előző PR mellett enged, de nem, ha annak kivonatában nyitott `Rnn` áll; elágazott távoli
  ciklus-ág mellett `exit 1`.
- **E7** — a `ci-run-review-merge.sh` review-PR-en (forrás `<ciklus-ág>--review-02`, cél a ciklus
  ága) `exit 0`-val, pipa, komment és ágens-hívás nélkül lép ki, a token és az ágens hiányában is
  (T0, `review-pr-skip`); ugyanez a review-ág a fő ágra nyitva **nem** lép ki korán, és egy
  valódi ciklus-PR egy hibás `PR target branch` mező mellett sem (T0, `review-pr-wrong-base`,
  `cycle-pr-bad-target-field`); `grep -n 'branches:'
  examples/CI-integration/github/github-pr-round*.example.yml` → mindkét fájlban egy sor a
  `pull_request:` alatt; `grep -n 'CI_MERGE_REQUEST_TARGET_BRANCH_NAME'
  examples/CI-integration/gitlab/gitlab-pr-round.example.yml` → csak a `variables:` `AS_BASE_REF`
  sora, `rules:` feltételben nem.
- **E8** — a dokumentáció söprése: a 9. tábla minden `docs/` oldala mindkét nyelven tartalmazza
  az `external-review` szót (`grep -rlc "external-review" docs/hu docs/en` → a tábla oldalai,
  mindkét fán ugyanazok), a `skills-and-agents.md` mindkét új horgonya megvan; őrként `grep -rn
  "spec-review\|plan-review" docs prompts` → üres (a végleges ágnév `--review-<fázis>`).
- **E9** — a quick-flow telepített mérete ≤ 445 sor mindkét nyelven (7/q; ma 440 / 442), a `P4`
  (a `context-check.md` bővítése) után is mérve.
- **E10** — a végigfutás review-ága zöld: a `create` után a PR `OPEN`, `gh pr view 1 --json
  baseRefName,headRefName` → a ciklus ága, illetve `<ciklus-ág>--review-02`; két review-commit
  (`cycle-NN: 02-review` és `cycle-NN: 02-review (PR #1)`); a `gh pr view 1 --json body` a
  sablon tilalom-mondatát tartalmazza (a szerző nem olvasztja be); a `phase-commit.py --phase 02` `exit 1` a `can-close`
  üzenetével; a `process` után a kivonat-fájlban `## Kör 1` és legalább egy `Rnn`; a fogadó-lépés
  után a tétel `[x] → beépítve`, egy javító review-commit a review-ágon (a távolin is), a
  `spec.md` nem `ready_for_plan`; a beolvasztás
  után a `spec.md` `ready_for_plan`, a `cycle-NN: 02-spec` commit a ciklus ágán, a tételek `[x]`,
  a kivonat-fájl állapota `Elfogadva` (a záró commitban), a helyi review-ág törölve (`git branch
  --list '*--review-02'` üres), tiszta munkafa.
- **E11** — a kör terve szerinti keret-teszt futás (`type: e2e`) zöld, a 2,00 USD-s fő kereten
  belül (P11).
- **E12** — `cycle-open.py --list-open --json` egy nyitott review-ág (helyi és távoli-követő)
  mellett egyetlen nyitott ciklust ad, a review-ág nincs benne (T0).

### 6.1 Tesztelés

**Típus: `e2e`** — a Felhasználó kérésére (Q1, „C legyen”, `L28-D15`). A gépezet
tokenmentesen mérhető: az új script és a két módosult script (`phase-commit.py`,
`main-ahead-check.py`) T0-esetekkel, a bővített `gh` / `glab` csonkokon (P2–P4); a két új skill
telepítése, frontmattere és a hivatkozott script létezése a T0 mátrixában magától (2/b); a
`ci-run-review-merge.sh` korai kilépése T0-esettel (P8); a referencia-jegyzék újraírva (P9). A
két új skill **viselkedését** (a modell a skill szövegét követi-e, a fogadó `02` bedolgozza-e a
kivonatot) csak a végigfutás méri — ezért kap a review-út egy hatodik ágat (P10), és ezért zár
a kör `e2e`-vel. Felmentett `skip` nincs. A költségkeret szoros (`L28-D15`).

```framework-test
type: auto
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
`external-review-create` → `external-review-process` → `02-write-spec.review-fix` →
`02-write-spec.review-close`.

**A becslés ebben a futásban nem mérvadó:** a futtató a korábbi futásidőkből becsül
(`tests/results/case-times.json`, gitignore-olt); a felvétel egy friss worktree-ben futott, ahol
ez a fájl nincs (`ls tests/results` → nincs ilyen mappa; a fő checkoutban megvan), ezért
alapértékekkel számolt. Ugyanez a készlet a `list27`-ben 825 esettel 17,8 percet becsült
(`improve-list27.md:543`), és a mért `e2e` futások 15,5–20,3 perc falióra alatt zártak
(`:799`, `:828`, `:851`); a mai futás 17,6 perc falióra (a végigfutás lépéseinek összege 20,9 perc), 1,88 USD (a fő
checkout `tests/results/20261125T112215Z-e2e/summary.md:9`, `:34`). A végrehajtás a P11 előtt a fő checkoutban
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
- 2026-11-25 — validálás (1. kör, `improve-list28-validation.md`): 29 lelet — 26 javítható,
  átvezetve (a mérések közül a 4., 8., 12., 20., 27. és az 5. egy része újramérve); 3 döntés kell →
  Q3 (10.), Q4 (12.), Q5 (13.).
- 2026-11-25 — Q3 lezárva: „c” → a végigfutás fogadó-lépése (`02-write-spec.review-fix`) és a
  határeset szabálya (elfogadott PR mellett a nyitott tétel `elvetve`, a `can-close` nyitott tételnél
  nem enged); `L28-D10`, `L28-D15`, P1, P2, P10, `E4`, `E10`; a végigfutás-ág becslése 0,10–0,12 USD.
- 2026-11-25 — Q4 lezárva: „C” → a `cycle-open.py` kiszűri a review-ágakat (öt hívó: `report-bug`,
  `01`, a quick-flow-őr, `cycle-renumber.py`, `main-ahead-check.py`), a fogadó a záró commit után `git branch -D`-vel
  törli a helyi review-ágat; `L28-D4`, P1, P4, P7, `E10`, `E12`, a 9. szakasz egy sora.
- 2026-11-25 — Q5 lezárva: „c” → a futtató a review-PR-t a forrás- és a cél-ág párjából ismeri
  fel (`<ciklus-ág>--review-<fázis>` → `<ciklus-ág>`), a `PR target branch` mezőt nem olvassa;
  `L28-D14`, P8, `E7` (két új T0-eset), a 9. szakasz két sora. Nyitott kérdés nincs.
- 2026-11-25 — validálás, 2. kör: 19 lelet — 17 javítható, átvezetve (újramérve: a futtató
  sorszámai `:1251-1271`, az ötödik `list_open`-hívó `cycle-open.py:374`, a quick-flow
  `context-check` beemelése `quick-flow.md:20`); 2 döntés kell → Q6 (7.), Q7 (11.).
- 2026-11-25 — Q6 lezárva: „A” → a szerző saját beolvasztása után a fázis a Felhasználó kifejezett
  felülbírálásával zárható (`Elfogadva — felülbírálva: <ki>, <miért>`), megelőzés a PR-leírásban;
  `L28-D8`, `L28-D9` (1) (b), P1, P2, P5, `E3`, a 9. szakasz egy sora.
- 2026-11-25 — Q7 lezárva: „A” → a `can-close` a dokumentum diffjét a beolvasztó commit óta méri
  (csak a fejléc lezáró sorai változhatnak); `L28-D9` (2), P1, P2, `E4`. Nyitott kérdés nincs.
- 2026-11-25 — validálás, 3. kör: 14 lelet, mind javítható, átvezetve (újramérve: `status-keys.json:155`,
  `:236`, `:237`; `phase-commit.py:718`; `03b-write-test-plan.md:749-752`; `context-check.md:30`);
  a `L28-D9`, a `P1`, `P2`, `P3`, `P6` egészben újraírva (a terelés (a)–(e) a (b′) és (d′)
  esettel, a kódokkal; a `status --phase`; a `can-close` (i)–(vi); a `--review-of` / `--pr`
  kapcsoló). Döntést igénylő lelet nincs.
- 2026-11-25 — **Validálva** (`improve-list28-validation.md`, három kör): 62 lelet — 1. kör 29
  (26 javítva, 3 kérdés → Q3–Q5), 2. kör 19 (17 javítva, 2 kérdés → Q6–Q7), 3. kör 14 (mind
  javítva); nyitott kérdés nincs. Állapot: `Végrehajtásra kész`.
- 2026-11-25 — **P1** (végrehajtás): a `status-keys.json` két nyelven — mezők (`f_er_pr`, `f_er_subject`,
  `f_er_phase`, `f_er_branch`, `f_er_commit`, `f_er_previous`, `f_er_processed`, `f_er_pr_state`),
  állapotok (`er_waiting` … `er_accepted_override`, `er_dropped_accepted`), szakaszok (`er_digest`,
  `er_items`; a kör címe a meglévő `round`); `prompts/lang/{hu,en}/external-review.md` (a
  felülbírálás kérdése); `prompts/shared-{hu,en}/external-review-input.md` (a fogadó szabálya: (a)
  elfogadva, (b) a szerző saját beolvasztása, (c) nyitott tétel a review-ágon, az `exit 1` esetek;
  a helyi review-ág törlése `git branch -D`-vel, fej-összevetés után). **Eltérés a listától, mérés
  szerint:** (1) a tétel-lezáró szavak literálok, a visszaküldés (NX5) mintájára (`beépítve` /
  `elvetve`, angolul `incorporated` / `discarded`) — külön állapot-kulcsként a `lang-parity-check`
  11.5 a meglévő `drift_rejected` („elvetve”) miatt ütközést jelzett; (2) a mező neve `Előző PR` /
  `Previous PR` (az „Előzmény” a `07-validate` szövegében ütközött, 11.5); (3) a kivonat-fejléc és
  a kör-blokk horgonya a P5 / P6-tal kerül a sablonba, az első hivatkozójukkal (hivatkozás nélkül
  11.3 „árva horgony”). Próbák: `lang-parity-check` (default, `--strict`), `product-text-check
  --check`, `docs-tree-check` zöld; T0 (`--type auto --level 0`, `tests/results/20261125T153756Z-dev`):
  332 pass, 144 fail — mind a referencia-jegyzék egyetlen várt eltérése
  (`<platform>/scripts/lang-keys.json`, az új kulcsok); az elfogadás a P9-ben.
- 2026-11-25 — **P2**: `prompts/scripts/external-review-check.py` (`status` · `can-create` · `can-close` ·
  `feedback`, `--json`; üzenetek az `erc_*` `ui`-kulcsokon, két nyelven); a `gh`-csonk (`GH_STUB_USER`,
  a `pr view` `author` / `mergedBy` / `reviews` / `latestReviews` / `comments` / `mergeCommit` /
  `headRefOid` mezői, `pr close`, `pr review`, `api …/pulls|issues/<n>/comments|reviews`, az
  ismeretlen `api` út `HTTP 404`-gyel `exit 1`) és a `glab`-csonk (`GLAB_STUB_USER`, `author`,
  `merge_user` / `merged_by`, `merge_commit_sha` / `squash_commit_sha` / `sha`, `mr close`,
  `mr approve`, `…/approvals`, `…/notes` `system` mezővel; a jóváhagyás, a lezárás és a
  beolvasztás rendszer-jegyzetet ír); 11 T0-eset (`external-review-check/flow-github|flow-gitlab|
  self-merge-*|rejected-*|can-create|no-provider|phase-03a-gitlab`, `gh-stub/review`,
  `glab-stub/review`), a `REQUIRED_SCRIPT_CASES`-ben; doksi: a nyitólapok script-száma (49 / 41),
  `platform-integration.md:41` (két nyelven), `ale-spec-directory-structure.md` 1.6. **Mérés
  szerinti kiegészítések:** (1) a kivonat a review-ágon születik — a script a ciklus helyi
  review-ágán álló kivonatot is beolvassa (`git show`), különben a ciklus ágára váltva a nyitott
  review eltűnne a belépő és a záró kapu elől; (2) a feldolgozott visszajelzés jele a `## Kör N`
  `Feldolgozott visszajelzés` sorában a kör összes azonosítója (halmaz — a GitHub review-, komment-
  és inline-azonosítók nem rendezhetők egy sorba); (3) új `feedback` mód: a `process` ebből olvassa
  a még fel nem dolgozott visszajelzést (a csonkon mérhetően, platformfüggetlenül); (4) a `can-close`
  (v) a beolvasztó commitot a munkafához méri (`git diff <commit> -- <dok>`): a záró commit előtt a
  státusz és a bélyeg még commitolatlan; az üres sor nem tartalmi változás. A
  `glab-stub/subcommands` és a `ci-run-review-merge/gitlab-mr-comment` eset a jegyzetek közül csak a
  nem-rendszer jegyzetet / a `mr` + `body` mezőt méri (a csonk új mezői miatt). Próbák: paritás
  (default, `--strict`), termék-szöveg, doksi-fa zöld; T0 (`tests/results/20261125T155001Z-dev`):
  342 pass, 145 fail — 144 a referencia-jegyzék várt eltérése (az új script, a `lang-keys.json`, a
  `platform-integration.md`), 1 a `gitlab-mr-comment` (javítva, újrafuttatva zöld).
- 2026-11-25 — **P3**: `phase-commit.py` — új sor `external-review` (`{review}-review{pr}`, a fázis írási
  határa — a `write-scope-check` a `--review-of` fázis tagjével fut —, stage `cycle`, záró üzenet
  nélkül), `--review-of 02|03a|03b` (ennél a sornál kötelező, `exit 2`) és `--pr N`; a review-ágon
  kívül `exit 1`; a `02` / `03a` / `03b` záró commitja előtt, a 2/b3 előtt az
  `external-review-check.py can-close` (`exit 1` commit nélkül, a `can-close` sorával; más kód →
  `exit 2`); a docstring fázistáblája és a kapu leírása; 5 új `ui`-kulcs (`pcm_h_review_of`,
  `pcm_h_pr`, `pcm_review_of_required`, `pcm_review_branch`, `pcm_review_open`). Doksi:
  `conventions.md` „Fázis-záró commit” (hu, en), `ale-spec-directory-structure.md` 1.6
  (`phase-commit.py` sora). T0: `phase-commit/external-review-github|-gitlab` (a review-commitok
  tárgya, a `cycle_ids.py --commit … 02-spec` egyiket sem találja, a ciklus ágán `exit 1`, a tiltás
  érvényes `Kapu` bélyeggel és bélyeg nélkül is a `can-close` üzenetével, elfogadás után a ciklus ágán
  `cycle-01: 02-spec`, a kivonat a záró commitban). Próbák: paritás (default, `--strict`),
  termék-szöveg, doksi-fa zöld; T0 (`tests/results/20261125T155457Z-dev`): 345 pass, 144 fail — mind a
  referencia-jegyzék várt eltérése; a meglévő `phase-commit` esetek zöldek.
- 2026-11-25 — **P4**: `main-ahead-check.py` — új 4b. lépés (`review_gate`): a `write-spec` / `write-code-plan`
  / `write-test-plan` belépőjén az `external-review-check.py status --phase <fázis>` (CI-ben elmarad;
  `exit 1` → `exit 1`, `exit 0` ⚠ → tovább, más → `exit 2`), a docstring „Hét vizsgálat”; az
  `external-review-process` a fő-ág-előresietés alól kivéve (`EXEMPT` — a review-ágon fut), a `create`
  a teljes belépőt futtatja; 2 új `ui`-kulcs. `cycle-open.py`: a `cycle_names` és a `list_open`
  kihagyja a `--review-(02|03a|03b)` végű ágakat (`REVIEW_BRANCH_RE`, docstring). A közös
  `context-check` (hu, en) „hét dolgot néz” — egy tagmondat a meglévő felsorolásban, új sor nélkül;
  a telepített quick-flow 440 / 442 sor (változatlan, `E9`). Doksi: `skills-and-agents.md:41` (a
  belépő bekezdése), `alespec-sdlc.md:188` (en `:195`), `ale-spec-directory-structure.md` 1.4
  (`context-check.md`), 1.6 (`main-ahead-check.py`, `cycle-open.py`). T0:
  `main-ahead-check/external-review` (kivonat nélkül néma; (e), (d), (c) a review-ágon és a ciklus
  ágán, (a) nyitott tétellel a review-ágon, elfogadva-lezárva néma; egy `Elfogadva` `02`-kivonat
  mellett a `03a` belépője `gh` nélkül néma), `main-ahead-check/external-review-rejected` ((b′), (d′),
  (b)), `cycle-open/review-branch` (`E12`; a fixture a ciklus mappáját a `main`-re teszi, ezért az
  eset saját tárolót épít, ahol a mappa csak a ciklus ágán áll). Próbák: paritás, termék-szöveg,
  doksi-fa zöld; T0 (`tests/results/20261125T160004Z-dev`): 348 pass, 144 fail — mind a
  referencia-jegyzék várt eltérése.
- 2026-11-25 — **P5**: `prompts/skills-{hu,en}/external-review-create.md` (a `report-bug.md` frontmatter-mintájára;
  a belépő, a `can-create --json`, a review-ág — maradás / átváltás / `switch -C` a helyi commitok szerint
  —, a piszkozat commitja, a ciklus ágának és a review-ágnak a push-a, a PR / MR, a kivonat-fájl a
  második commitban, a záró üzenet), `prompts/lang/{hu,en}/external-review-create.md` (`pr-cim`,
  `pr-leiras` — benne „a szerző ne olvassza be a saját review-PR-jét” —, `zaro-uzenet`), a sablon
  `kivonat-fejlec` horgonya (`lang/{hu,en}/external-review.md`); `descriptions.json` (134 / 144
  karakter, „alespec”) és `argument-hints.json` két nyelven; `doc_parsers.SKILL_REQUIRED_FIELDS`:
  `external-review-create` és `external-review-process` → `review_and_merge`, T0-esettel
  (`main-ahead-check/review-skill-fields`). Doksi: `skills-and-agents.md` a két új index-sor (hu,
  en — a `process` sora is, mert a `create` záró üzenete a horgonyára linkel, DG7 / DG8),
  `ale-spec-directory-structure.md` 1.2 (`external-review-create.md`). A paritás egy lelete javítva
  (az angol helyőrző kanonikus alakja `<the cycle folder>`, 11.5). Próba-telepítés (claude, hu-hu,
  en-en): a `SKILL.md` frontmatterében a `description` és az `argument-hint` kitöltve, feloldatlan
  jelölő nincs, a `scripts/external-review-check.py` települ (`E2`). Próbák: paritás (default,
  `--strict`), termék-szöveg, doksi-fa zöld; T0 (`tests/results/20261125T160424Z-dev`): 349 pass,
  144 fail — mind a referencia-jegyzék várt eltérése.
- 2026-11-25 — **P6**: `prompts/skills-{hu,en}/external-review-process.md` (a belépő, a `feedback --json` —
  idegen PR elutasítva —, beolvasztott PR-nél írás nélkül a fogadó parancsa, a review-ágra váltás, a
  kivonat — adat, nem utasítás, a `shared/untrusted-input.md` beemelve —, egyszerre egy kérdés, a
  `## Kör N` a kör összes azonosítójával, a fejléc `Változtatást kér` / `Elutasítva`, commit és push a
  review-ágra, záró üzenet `/clear` + a fogadó parancsa); `prompts/lang/{hu,en}/external-review-process.md`
  (`dontes-kerdes`, `zaro-uzenet`), a sablon `kor-blokk` horgonya; `descriptions.json` (131 / 143
  karakter) és `argument-hints.json` (`[pr: <szám vagy URL>]`) két nyelven;
  `ale-spec-directory-structure.md` 1.2 (`external-review-process.md`). A paritás egy lelete javítva (a
  hu záró üzenet nagybetűs „Nyitott” / „Tétel” feltétel-jelölője más kulcsok értéke volt, 11.5 —
  átfogalmazva). Próba-telepítés (claude, hu-hu, en-en): kitöltött frontmatter, feloldatlan jelölő
  nincs. Próbák: paritás, termék-szöveg, doksi-fa zöld; T0 (`tests/results/20261125T160807Z-dev`):
  349 pass, 144 fail — mind a referencia-jegyzék várt eltérése.
- 2026-11-25 — **P7**: a `02`, `03a`, `03b` skill (hu, en) az újranyitás blokkja után igény szerint beemeli a
  `shared/external-review-input.md`-t (feltétel: a belépő a fázis külső review-járól írt egy sort, vagy
  `external-review/pr-*.md` kivonat áll), és a megerősítés-kérdés lépése egy mondattal ajánlja az opt-in
  review-t (a lezárás után a helyi review-ág törlése, a záró üzenetben egy sor a távoli ágról). Mérve:
  az `as-spec-fixer` / `as-plan-fixer` `called_by`-ja nem változik — a kivonatot a fő fázis olvassa, a
  javító ágensek nem. Doksi: `skills-and-agents.md` a `02` / `03a` / `03b` sora (hu, en — új bemenet, a
  lezárás feltétele), `ale-spec-directory-structure.md` 1.4 (`external-review-input.md`). Próba-telepítés:
  az `alespec-blocks/external-review-input.md` létrejön, a `02` a feltételével hivatkozik rá. Próbák:
  paritás, termék-szöveg, doksi-fa zöld; T0 (`tests/results/20261125T161213Z-dev`): 349 pass, 144 fail —
  mind a referencia-jegyzék várt eltérése.
- 2026-11-25 — **P8**: `ci-run-review-merge.sh` — a cél-ág feloldása után, a `resolve_cycle` és a `ce_pre` előtt a
  review-PR felismerése (a forrás-ág `--review-(02|03a|03b)` végű, **és** a cél-ág pontosan a végződés
  nélküli ág) → egy sor (`cirm_review_pr_skip`, két nyelven) és `exit 0`, ágens, pipa, komment és
  értesítés nélkül; a `PR target branch` mezőt nem olvassa. A két GitHub-minta `on: pull_request:` alatt
  `branches: [<PR target branch>]` (kétnyelvű megjegyzéssel); a GitLab-minta szűrő nélkül, egy
  megjegyzéssel (*Pipelines must succeed*). T0: `ci-run-review-merge/review-pr-skip` (GitHub és
  GitLab, token és ágens nélkül `exit 0`, a csonk naplójában írás nincs, a hamis `claude` nem indul),
  `review-pr-wrong-base` (a fő ágra nyitott review-PR a `--dry-run` tervéig jut), `cycle-pr-bad-target-field`
  (hibás `PR target branch` mező mellett sincs korai kilépés). `E7` grep-próbái: a `branches:` mindkét
  GitHub-mintában egy sor a `pull_request:` alatt; a GitLab-mintában a `CI_MERGE_REQUEST_TARGET_BRANCH_NAME`
  csak a `variables:` `AS_BASE_REF` sorában. Doksi: `centralized-ci.md` (hu, en: a lánc bekezdése, az
  `AS_HEAD_REF` paraméter, a lépés-tábla „PR-cél szűrő” sora, a GitLab merge request pipeline, a minták
  szűrője, a kilépő kódok, a hibakeresés sora), `upgrade.md` (új sor), `conventions.md` Merge stratégia
  (a `PR target branch` szerepe), `examples/CI-integration/README.md`, `github/README.md`,
  `gitlab/README.md` (en + hu), `ale-spec-directory-structure.md` 1.6.a. Próbák: paritás, termék-szöveg,
  doksi-fa zöld; T0 + T1 (`tests/results/20261125T161621Z-dev`): 567 pass, 168 fail — 144 a
  referencia-jegyzék várt eltérése, 24 a `T1/selftest/*/copilot` „a `copilot` parancs nem található a
  PATH-on”: **környezeti** — a `copilot` CLI telepítve van (`~/.nvm/versions/node/v26.13.0/bin`), csak a
  háttér-munkamenet `PATH`-ján nincs; a további futások a felhasználói shell `PATH`-jával (nvm bin elöl).
- 2026-11-25 — **P9**: a 9. szakasz hátralévő sorai, mindkét nyelven — `cycle-artifacts.md` (a fájltábla
  `external-review/` sora, a kérdés-fájlok lezárási feltétele, új alszakasz *Külső review a piszkozatra*
  a lépés-táblával, az elfogadás szabályával, az őrökkel és egy kivonat-mintával, a státusz-tábla és a
  `Kész` lifecycle feltétele), `full-flow.md` (a diagram `RV` csomópontja, a tervezési írási határ
  bekezdése, a jóváhagyás definíciója, a példa prompt-folyam opcionális lépése), `process-diagram.md`
  (az `ExtRev` csomópont), `quick-start.md`, `concepts.md`, `alespec-sdlc.md` (*Emberi review a
  tervezésben*), `quality-gates.md` (a belépő hét lépése — az új 6. —, a skill → mező tábla sora, *A
  külső review kapuja* bekezdés), `troubleshooting.md` (négy új tünet-sor; új szabály-azonosító nincs,
  a szójegyzék nem változik), `conventions.md` Branching (a review-ág), `help.md` térképe (hu, en), a
  ciklusfa (`ale-spec-directory-structure.md` 2.3), a meta-prompt (segédparancsok, skill-tábla, a
  `02` / `03a` / `03b` sora, a script-tábla `external-review-check.py` sora és a `main-ahead-check.py` /
  `cycle-open.py` / `phase-commit.py` / `ci-run-review-merge.sh` / `context-check.md` sorai, a közös
  blokk sora — a meta-promptban nincs `reopen-on-input.md` sor, az új sor az `input-from-next.md` után
  áll). `E8`: az `external-review` szó a 9. tábla mind a 13 `docs/` oldalán, mindkét fán (az
  `upgrade.md` és a `process-diagram.md` a parancs nevét kapta), a két új horgony megvan, `grep -rn
  "spec-review\|plan-review" docs prompts` üres. A referencia-jegyzék elfogadva (`--type auto --level 0
  --accept`, `tests/results/20261125T163004Z-dev`, 144 kombináció, egyenként 43–44 fájl): mind a kör
  változása — az új `external-review-check.py`, a két új skill és a közös blokk
  (`alespec-blocks/external-review-input.md`), a módosult `phase-commit.py` / `main-ahead-check.py` /
  `cycle-open.py` / `doc_parsers.py`, a `lang-keys.json` (az új kulcsok), a `phase-close-links.json` (a két
  új horgony), a `02` / `03a` / `03b` és a `context-check`-et beemelő skillek, a `.alespec-docs/` oldalai, a
  centralizált telepítésben a `.ci/ci-run-review-merge.sh`. Próbák: paritás (default, `--strict`),
  termék-szöveg, doksi-fa zöld; T0 + T1 (`tests/results/20261125T163122Z-dev`, a felhasználói
  `PATH`-szal): 735 pass, 0 fail.
- 2026-11-25 — **P10**: `tests/lib/e2e.py` — a hatodik ág (`review`, az `01-add-cycles` után):
  `02-write-spec.review` (a megerősítésnél megáll; ellenőrzés: a spec nem kész, a `can-create` zöld) →
  `external-review-create` (a PR `OPEN`, bázisa a ciklus ága, feje a `--review-02` ág, a leírásban a
  tilalom-mondat, a kivonat `Várakozik`, a két review-commit, a `phase-commit.py --phase 02` a
  review-kapun áll meg, az utolsó commit a fejlécé, tiszta munkafa) → `external-review-process`
  (`## Kör 1`, nyitott `Rnn`, `Változtatást kér`, a spec nem kész, push) → `02-write-spec.review-fix` (nincs
  nyitott tétel, `[x] → beépítve`, `Várakozik`, a review-ágon, push, legalább két `02-review (PR #1)` commit
  a távolin) → `02-write-spec.review-close` (`Tervezésre kész`, a kivonat `Elfogadva`, nyitott tétel
  nélkül, `cycle-NN: 02-spec`, a ciklus ágán, a helyi review-ág törölve, tiszta munkafa); három
  előkészítés: `review_mode` (GitHub, squash, `PR target branch: main`, a ciklus ágának push-a),
  `review_changes` (a `reviewer` változtatást kér a csonkon), `review_merge` (a `reviewer` jóváhagy és
  squash-sal beolvaszt). Válaszlapok mindkét nyelven: `02-write-spec-review`, `external-review-create`,
  `external-review-process`, `02-write-spec-review-fix`, `02-write-spec-review-close` (a review-lépés
  válaszlapja a megerősítést kifejezetten kiveszi az előszó „minden megerősítést magad hagyj jóvá”
  szabálya alól). Doksi: `framework-development.md` 6.1 („hat ággal”), 6.4 (a 2–4. és a 6. ág
  párhuzamosan), 6.6 (a hatodik ág); a meta-prompt („hat ággal”) és „A promptok aktuális állapota”
  összefoglalója. A `--dry-run` a hatodik ágat mutatja; a becslés a munkafa `case-times.json`-jával 66
  perc volt (a T1′ és az új lépések mért ideje nélkül), a fő checkout mért idejeivel **17,4 perc** (862
  eset). Próbák: termék-szöveg, doksi-fa zöld; T0 (`tests/results/20261125T163636Z-dev`): 496 pass, 0 fail.
- 2026-11-25 — **P11, megállás — a záró keret-teszt piros** (`tests/results/20261125T163930Z-e2e`, `type: e2e`,
  tiszta munkafán, `71df03a`, a felhasználói `PATH`-szal): 860 pass, 2 fail, 17,9 perc falióra (a lépések
  összege 23,0 perc), **1,81 USD** (ebből ismétlés 0,05; keret 2,00 + 1,00). A T0, T1, T1′ zöld; a
  végigfutás review-ágának mind az öt lépése zöld (együtt 0,08 USD: 0,02 + 0,01 + 0,01 + 0,02 + 0,02).
  **A bukás:** `validate-quick-flow` (ismételve, 0,13 + 0,05 USD) — a megelőző, zöld `quick-flow` lépés a
  `spec-plan.md`-be a `Validálási kategóriák` mezőt listaelemként írta (`- Validálási kategóriák: `unit``),
  nem a kötelező `**Validálási kategóriák:**` alakban; a `validate-gate-check.py --stage start` ezen áll meg,
  és a lépés-ismétlés a `quick-flow` kimenetét nem írja újra, ezért a 2. kísérlet is piros. **Nem a kör
  változása:** a `quick-flow` skill ebben a körben nem változott (csak a beemelt `context-check` egy
  tagmondata), és a mezőt a quick-flow 1. fázisának zárásán ma semmi nem méri (csak a validálás belépője) —
  egy meglévő rés, a Haiku nem-determinizmusával. A javítása a kör hatókörén kívül esik (a quick-flow
  kizárva, 1. szakasz), ezért a Felhasználó dönt: újrafuttatás változatlanul, vagy a rés javítása (külön
  hibajavító körben, vagy a hatókör bővítésével).
- 2026-11-25 — A Felhasználó döntése: „a — futtasd újra a keret-tesztet”. **A második záró futás is piros**
  (`tests/results/20261125T170203Z-e2e`, `088b3c0`, tiszta munkafán): 858 pass, 4 fail, 24,5 perc falióra,
  **2,43 USD** (ebből ismétlés 0,48; a fő keret 1,95 / 2,00). A T0, T1, T1′ zöld; a review-ág mind az öt
  lépése ismét zöld (0,09 USD); a `validate-quick-flow` most zöld. Ismételt lépések: `01-add-cycles` (zöld a
  2. kísérlettel, 0,02 + 0,01), `07-validate` (zöld a 2. kísérlettel, 0,30 + 0,44), `09-merge-deploy-test` és
  `09a-create-pr` (mindkettő piros, 0,02 + 0,01, illetve 0,01 + 0,01); a `09b-merge` nem futott. **A bukás:**
  a megelőző, zöld `08-doc-sync` lépés nem írta meg és nem commitolta a ciklus `doc-sync-plan.md`-jét, és
  a `09` / `09a` doc-sync kapuja ezen helyesen megáll; a lépés-ismétlés a `08` kimenetét nem írja újra. A
  kör kapui ezekben a lépésekben zöldek (`main-ahead-check`, drift, RV1); a `08` / `09` / `09a` ebben a
  körben nem változott, és a `08` lépés ellenőrzése a `doc-sync-plan.md`-t ma nem méri — ugyanaz a
  mintázat, mint az első futásban (egy korábbi lépés Haiku-kimenetének hiánya, amelyet a saját
  ellenőrzése nem fog meg). Megállás: a Felhasználó dönt.
- 2026-11-25 — A Felhasználó döntése: „b — bővítsd a tesztkészletet, aztán futtasd újra”. **Javítás (a P10
  mintájára, új commitban):** `tests/lib/e2e.py` — a `quick-flow` lépés ellenőrzése a `spec-plan.md`
  `**Validálási kategóriák:**` mezőjét (`grep`, a `{field:f_validation_categories}` kulcson; a listaelemes
  alakot elveti, mérve), a `08-doc-sync` lépésé a ciklus `doc-sync-plan.md`-jét (`file`) is méri — a hiány
  ott bukik és ott ismétlődik, ahol keletkezik; `framework-development.md` 6.6: az elv egy mondatban. T0
  (`tests/results/20261125T182940Z-dev`): 496 pass, 0 fail.
- 2026-11-25 — **A harmadik záró futás is piros** (`tests/results/20261125T183205Z-e2e`, `4e0bed8`, tiszta
  munkafán): 856 pass, 6 fail, 15,0 perc falióra, **1,96 USD** (ebből ismétlés 0,34). A T0, T1, T1′ zöld; a
  review-ág mind az öt lépése harmadszor is zöld (0,08 USD); a `quick-flow` (az új mező-ellenőrzéssel) és a
  `validate-quick-flow` zöld. **A bukás:** `07-validate` (0,60 + 0,34 USD), utána a `08`–`09b` nem futott. Az
  1. kísérletben a hurok a bukott 3. körben is lefuttatta a teszt-átnézést (`round-03/test-review.md`), és a
  záró kapu (`validate-gate-check --stage close`) ezt helyesen elutasította; a 2. kísérletben a modell a
  kör-naplót rossz sorrendben vezette (a 2. kört a javítás rögzítése előtt nyitotta), és megállt. A `07`
  skill és a záró kapuja ebben a körben nem változott, a kör kapui (a belépő, a drift) zöldek voltak — a
  harmadik, mindháromszor más lépésben jelentkező Haiku-nem-determinizmus, most a fő javító hurokban, amelyet
  a lépés-szintű kimenet-ellenőrzés nem fog meg. A három futás együtt 6,20 USD. Megállás: a Felhasználó dönt.
- 2026-11-25 — **A Felhasználó döntése: „b — zárd le a kört type: auto-val”.** A 6.1 `framework-test` blokkja
  `type: e2e` → `type: auto` (a Felhasználó kifejezett döntésével; a 6.1 indoklása és a `L28-D15` szövege a
  felvételkori tervet rögzíti, változatlanul). A review-út viselkedésének bizonyítéka a három végigfutás:
  a `review` ág mind az öt lépése mindháromszor zöld (`20261125T163930Z-e2e`, `20261125T170203Z-e2e`,
  `20261125T183205Z-e2e`); a bukások (`validate-quick-flow`, a ciklusvég, `07-validate`) a kör hatókörén
  kívüli, meglévő stabilitási rés jelei — a végigfutás stabilitása (a `07` hurok-lépéseinek ellenőrzése, a
  lépés-ismétlés kiterjesztése a hibát okozó korábbi lépésre) egy külön kör tárgya.
- 2026-11-25 — **P11 — a kör keret-tesztje zöld** (`tests/results/20261125T185031Z-auto`, `type: auto`, a
  `71166c6` commiton, tiszta munkafán, a felhasználói `PATH`-szal): T0 + T1 + T1′, 836 pass, 0 fail, 0 skip,
  8,1 perc. Az elfogadási próbák: `E1` (paritás, doksi-fa, termék-szöveg) és `E2` (telepítés, frontmatter)
  P5–P6; `E3` P2; `E4` P3; `E5` és `E12` P4; `E6` P2; `E7` P8; `E8` és `E9` P9 / P4; `E10` — a végigfutás
  review-ága mindhárom `e2e` futásban zöld; `E11` a Felhasználó döntésével `type: auto` záró futás (fent).
  **Végrehajtás kész.**
- 2026-11-25 — **Beolvasztás:** a `can-merge` kapu zöld (`71166c6` futása, azóta csak a kör saját fájljai);
  `git merge --no-ff improve-list28` egy ideiglenes `merge/improve-list28` ágon a `main` (`748461e`) csúcsáról,
  mert a `main` a fő checkoutban van kikérve (ütközés nincs); a fő checkout `main`-je fast-forwarddal kerül
  rá. Állapot: `Master merge kész`.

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
| `docs/{hu,en}/skills-and-agents.md:11-37` | Skill-index | 2 új sor (`<a id="as-external-review-create">`, `…-process`), a `:28` (`as-report-bug`) sor mintájára; az `as-cycle-status` sor (`:35`) javítása (mellék-lelet: ma 5 cella a 4 oszlopos táblában, záró `\|` nélkül): a 4. és az 5. cella összevonása (az „A `--write` módban…” előtti `\|` helyére szóköz) és a záró `\|` | D1, P9 |
| `docs/{hu,en}/skills-and-agents.md:13-15` | `as-write-spec` / `-code-plan` / `-test-plan` sora | új bemenet: `external-review/pr-<N>-*.md`; a lezárás feltétele: elfogadott review | D5, D9 |
| `docs/{hu,en}/skills-and-agents.md:41` | a `main-ahead-check.py` bekezdés | a review terelése | D9 |
| `docs/{hu,en}/cycle-artifacts.md:7-46` | a ciklus fájljai (tábla) | új sor `external-review/pr-<N>-<spec\|plan>.md` a `:23-24` után | D5 |
| `docs/{hu,en}/cycle-artifacts.md:100-118` | Visszaküldés | mellé új alszakasz: a külső review kivonata (`Rnn`, ki írja, ki fogyasztja, az állapotok) | D5, D6 |
| `docs/{hu,en}/cycle-artifacts.md:12`, `:14` | a fájltábla `spec-questions.md` / `plan-questions.md` sora („csak akkor `Tervezésre kész`, ha…”) | a lezárás feltételében az elfogadott review (ha kért) | D9 |
| `docs/{hu,en}/cycle-artifacts.md:302-304` | Kérdéskezelés (a státusz-tábla) | ugyanez a feltétel | D9 |
| `docs/{hu,en}/cycle-artifacts.md:315-321` | Egységes `Kész` státusz-lifecycle | a `Tervezésre kész` / `Teszt-tervezésre kész` / `Task írásra kész` feltételében az elfogadott review | D9 |
| `docs/{hu,en}/full-flow.md:31-32`, `:66-70` | Magas szintű összefoglalás (diagram) | opcionális külső review a `02` és a `03a` / `03b` mellett | D1 |
| `docs/{hu,en}/full-flow.md:204-220` | A tervezési fázisok írási határa | a review-ág, a javító commit és a push | D4, D13 |
| `docs/{hu,en}/full-flow.md:233-242` | A jóváhagyott spec és terv változása | a jóváhagyás: a felhasználó megerősítése + (ha kért) az elfogadott review; az elfogadás után a dokumentum tartalma nem változik (csak a fejléc lezáró sorai), a változás új review-kör; a szerző saját beolvasztása csak kifejezett felülbírálással zárható | D8, D9 |
| `docs/{hu,en}/full-flow.md:262-276` | Példa prompt-folyam ③④⑤ | opcionális `/as-external-review-create` → `/as-external-review-process` lépés | D1, D6 |
| `docs/{hu,en}/process-diagram.md:30-40`, `:96-104` | Tervezési fázis | külső review csomópont | D1 |
| `docs/{hu,en}/quick-start.md:55-96` | Specifikáció; a terv két oldala | egy mondat az opcionális külső review-ról | D1 |
| `docs/{hu,en}/conventions.md:24` | Merge stratégia | a `PR target branch` a GitHub-minta szűrőjébe kerül (a futtató nem olvassa); a review-PR célja a ciklus ága | D14 |
| `docs/{hu,en}/conventions.md:36-49` | Branching stratégia | a review-ág neve `<ciklus-ág>--review-<fázis>`; nem ciklus-ág (a nyitott ciklusok listája kihagyja); a fogadó az elfogadás után törli a helyit, a távolit a szolgáltató „delete source branch” beállítása | D4 |
| `docs/{hu,en}/conventions.md:100-104` | Fázis-záró commit | a review-commit (`cycle-NN: 02-review` a PR megnyitása előtt, utána `cycle-NN: 02-review (PR #N)`; ugyanígy `03a-review` / `03b-review`) és a záró commit tiltása | D9, D13 |
| `docs/hu/quality-gates.md:200-239` (en `:199-238`) | A terv kapui és a drift őrei | új bekezdés az `external-review-check.py`-ról (a `:239` visszaküldés mintájára) — a záró commit review-kapuja: elfogadás vagy felülbírálás, a beolvasztó commit, a dokumentum diffje; a belépő (`:204-226`) terelése; a skill → mező tábla (`:211-222`) két új sora | D2, D9 |
| `docs/{hu,en}/troubleshooting.md:7-58` | Tünet, ok, teendő | új sorok: a fázis nem zár (a review nincs elfogadva / a szerző maga olvasztotta be — a kiút a kifejezett felülbírálás, nyommal); a `create` elutasít (quick-flow, szolgáltató, nyitott kérdés); a CI a review-PR-en kilép | D2, D8, D14 |
| `docs/{hu,en}/troubleshooting.md:63-103` | Szójegyzék | csak ha a végrehajtás új, a felhasználónak látszó szabály-azonosítót vezet be | — |
| `docs/{hu,en}/centralized-ci.md:32-78` | A lánc végig | a ciklus ágára nyitott review-PR nem indít PR-kört | D14 |
| `docs/{hu,en}/centralized-ci.md:149-150` | Paraméterek (`AS_BASE_REF`, `AS_HEAD_REF`) | a review-PR (forrás `<ciklus-ág>--review-<fázis>`, cél a ciklus ága) → korai `exit 0` | D14 |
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
| `improvements/framework-development.md` 6.6 (`:187-197`, „Az ágak”), 6.1 (`:130`, „öt ággal”), 6.4 (`:165`, „a 2–4. ág a közös pontjáról párhuzamosan”; `:171`, a mért értékek) | A végigfutás | a hatodik ág (a review-út); „hat ággal”; a párhuzamos ágak száma; a mért értékek a kör futása után | D15, P10 |
| `improvements/meta-improve-prompts.md:530` | Feladatod (a tesztek elve) | „öt ággal” → „hat ággal” | D15, P10 |
| `ale-spec-directory-structure.md` 1.4 `:92` | `context-check.md` | hét vizsgálat, a review terelése | D9, P4 |
| `ale-spec-directory-structure.md` 1.6 `:183` | `cycle-open.py` | a review-ág nem nyitott ciklus | D4, P4 |
| `docs/hu/alespec-sdlc.md:188` (en `:195`) | „Megkeresi a futó ciklust” | a review-ág nem szerepel a nyitott ciklusok között | D4 |
| `docs/{hu,en}/platform-integration.md:41` | a fő ágens által futtatott, gitet és hálózatot hívó scriptek | az `external-review-check.py` (`gh pr view`, `glab api`; a `phase-commit.py` is hívja) | D9, P2 |
| `improvements/meta-improve-prompts.md` `:19-31`, `:96-122` (`:112-114`, `:121`), `:140-200` (`:161`, `:168`, `:184`), `:204-240`, `:408-500` | segédparancsok; skill-fájlok; scriptek; shared; az állapot | a két skill, a script, a shared blokk, a módosult scriptek; a `list28` bejegyzése | P9 |

**Nem érintett, mérve** (a fenti grep és `grep -n -E 'as-report-bug|as-cycle-status|as-create-pr|create-pr'`): `docs/{hu,en}/installation.md`, `living-docs.md`, `plugins.md`, `sonar-plugin.md`, `existing-project.md`, `self-healing-loops.md` (a PR-kör javító hurka nem változik), `docs/{hu,en}/README.md` (új oldal nincs), `model-selection.md` (a két skill a `default` sorba esik), `routes.md` és `lightweight-flow.md` (a quick-flow nem kap review-t — `L28-D11`; legfeljebb egy mondat, ha a végrehajtás szükségesnek méri), `examples/README.md`, `examples/CI-integration/azure-devops/README.md`, `README*.md:66-81` (a leggyakoribb parancsok).
