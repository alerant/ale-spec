# `list-speckit-03` — Rövid projekt-beállítás egy jóváhagyással, és a gépies git-lépések scriptbe

> **Állapot:** `Végrehajtás alatt` (2026-10-12) — a végrehajtás a P1-gyel indult
> **Branch:** `speckit-adoption`
>
> **A cél** (a Felhasználó, 2026-10-11): a spec-kit elemzés alapján négy körben átvenni, ami az ale-spec **használatát** olcsóbbá teszi, a szigor feladása nélkül (`../roadmap.md`). Ez a harmadik kör, két, egymást érintő változással:
> - az első benyomás ma egy 18 témás, 20–35 kérdéses interjú, mielőtt a felhasználó egyetlen ciklust látna — a `00` néhány komoly kérdést tesz fel a magra, a többit egy javasolt-értékes táblában, egy jóváhagyásra kéri; amire még nincs válasz, az kimondott `undecided` állapotot kap, és a `/as-project-setup` pótolja;
> - a ciklusszámot, az ágnyitást, a git-preflightot és a fázis-záró commitot ma az LLM hajtja végre leírásból, ellentmondva a keret „script dönt” elvének.
>
> **Vezérelv** (a Felhasználó, 2026-10-12): **mindig vezessük a felhasználó kezét ajánlásokkal és kérdésekkel — a keret működését nem lehet fejben tartani.** A kör minden új figyelmeztetése, megállása és kérdése megmondja a javasolt lépést és a pontos parancsot, nem csak az állapotot.
>
> **Kiindulás:** a `speckit-adoption` ág `f2d2e56` commitja (a B kör `Végrehajtás kész`; az A kör `Végrehajtás alatt`, csak a záró teljes tesztfutása van hátra); felvétel `d1ee425`. A 2. szakasz 2026-10-12-én újramérve, a validálás javításaival; a 3. szakasz döntései a Felhasználóval egyenként lezárva (4. szakasz). **A kör nem visszafelé kompatibilis** (`Q3`): a meglévő projekt `conventions.md`-jét a keret a felhasználóval javíttatja — MAJOR kiadás.

## 1. A kör hatóköre

**Benne van.**
- **A `00` rövid beállítása** (`1.2`): a mag 5–6 kérdés javaslattal (git-konvenció a merge-stratégiával és az access-próbával, tech stack, teszt-stack, teszt-futtatás, Sonar, statikus és biztonsági ellenőrzések); minden más mező egy javasolt-értékes táblában, egy tételes jóváhagyásra; bármelyik nem-mag sorra mondható: `undecided`.
- **Az `undecided` érték** (angol literál, fordítás nélkül) a kapuk és a fázisok számára olvasható: a belépő script megállítja azt a fázist, amelynek a mező kell, javaslattal és a `/as-project-setup <szakasz>` paranccsal; a fázis maga nem kérdez rá.
- **A deploy öt állapota** (`Q9`) a valódi dev deployra és a próba-telepítésre külön-külön: `undecided`, `not-needed — <indok>`, `needed`, `planned`, `ready`; a `02` a nem kész állapotoknál figyelmeztet, és megkérdezi, foglalkozzon-e vele a ciklus.
- **Formátum-jelölő a `conventions.md`-ben**, felismerés a fázis belépőjében, átvezetés a `/as-project-setup frissítés` (en: `update`) úttal (`Q3`, `Q4`); az `Alapértelmezett flow` mező megszűnik (`FT-02`); az ágnév-szabály sablon-alakú lesz (`Q12`).
- **Hatókör-őr a `00`-ban** (`FT-01`).
- **Scriptek a gépies lépésekre:** `cycle-open.py`, `phase-commit.py` (fázisonkénti commit-tartalommal, `Q10`), `git-preflight.py`; a `main-ahead-check.py` bővül a felfüggesztés, a formátum-jelölő és a szükséges mezők vizsgálatával (`1.6`, `3.5`, `2.13`).
- **`round-log.py --items-file / --findings-file`**: a javító ágensek és a validálás szabad szövege ne shell-argumentumban utazzon (`1.11`).
- **Kemény hiba** a hiányzó scriptnél, csendes kihagyás helyett (`3.12`).
- **Windows:** a Python-parancs futtatással kiválasztva (≥ 3.9), a telepítő írja be a telepített fába (`Q13`); közös UTF-8 kimenet (`1.10`, `3.11`).
- **7/o:** a quick-flow ugyanezeket a scripteket hívja (mindhárom commitjánál), és ugyanígy kezeli az `undecided` mezőt.
- **A kör tesztjei:** új, token nélküli T0-csoport a scriptek ágaira, egy új T3-eset a `00`-ra (`Q8`).

**Nincs benne:**
- **átállás izolált (helyi) módról központosított CI/CD-re a `/as-project-setup`-pal** — a Felhasználó jelezte (2026-10-12), külön témaként feljegyezve; ma az `SDD mode` a `conventions.md`-ben él, a `.ci/` viszont csak `--sdd-mode centralized` telepítéssel jön létre (`00-project-setup.md:168`), az újrafuttatás ezt nem vezeti végig;
- a fázis maga nem kérdez rá egy `undecided` mezőre (`Q2`: a belépő megállítja, és a `00`-ra irányít) — kivétel a deploy, ahol a `02` figyelmeztet és rákérdez (`Q9`);
- a `06` taskonkénti commitjai, a `09` család (`09`, `09a`, `09b`), a `00` és a `report-alespec-issue` commitja (`Q5`);
- időbélyeges ciklusszámozás (a `cycle-NN`-re sok parser épül);
- a párhuzamos implementációs sáv lazítása (`PW1`, igény szerint); a szakterületi hookok (`phase-closed.sh`, igény szerint).

## 2. A mért állapot (2026-10-12, `speckit-adoption` `f2d2e56`)

A vázlat óta újramérve, a validálás (`-validation.md`) javításaival; a sorszámok a `-hu` fára szólnak, az `-en` fa szerkezete azonos (`lang-parity-check.py`).

- **A `00` interjúja:** 18 téma, sokan alkérdéssel — VCS, alapértelmezett flow, architektúra, teszt-stack, teszt-riport, teszt-futtatás, Sonar-kérdéssor, statikus ellenőrzések és kötés-ellenőrzés, további szkennerek, merge-stratégia access-próbával, Review and merge, PR-kör kihagyása, Sonar a PR-ben, deploy és próba-telepítés, értesítés, HTTPS, hibajelentés, verziózás, ágnév, `.gitignore`, API-irányelv (`skills-hu/00-project-setup.md:45–80`); a T3 válaszlapja 18 válaszsor (`tests/answers/00-project-setup.hu.md`). „Kérdezési szabályok”: egy kérdés egyszerre, addig, amíg minden szekció kitöltött (`:93–97`). A lezárás feltétele, hogy minden szakasz kitöltött (`:144`, `:146–189`); a `conventions.md` puszta léte a „kész” jel, a `01`–`08` csak létezést ellenőriz. A `00` az `as-researcher`-t csak „mélyebb megértéshez” hívja (Mód B, `:89`).
- **Ki mit olvas a `conventions.md`-ből** (grep a `skills-hu`, `shared-hu`, `agents-hu` `<sec:cv_…>` / `<field:f_…>` tokenjeire, a `prompts/scripts/*.py`-ra és a `prompts/ci/`-re):

  | Szakasz | Fázis- és ágens-olvasók | Script-olvasók |
  |---|---|---|
  | git (VCS, fő ág, ágnév, commit-formátum) | `01`, `02`, minden commitoló fázis | — |
  | merge-stratégia | `09` (a `01` csak a PW3 választásának szövegében) | — |
  | tech stack, struktúra, portok, env, elnevezés | minden fázis, szabad szövegként | — |
  | architektúra | `03a`, `03b` (`:259`), `quick-flow`, `as-analyzer`, `review-checklist.md`, `quality-check-plan-code.md` | `analyze-gate-check.py` (`AT1`/`AT2`) |
  | teszt-stack | `03b`, `as-test-runner` | — |
  | teszt-futtatás (KT1) | `03b`, `08`, `quick-flow`, `validate-quick-flow` | `run-tests.py`, `analyze-gate-check.py`, `validate-gate-check.py`, `test-inventory-check.py` |
  | teszt-riport (TR3) | `03a`/`03b`, `05`, `06`, `07`, `08` (`:521–526`), `manual-test-plan`, `validate-round.md`, `validate-steps.md`, `quality-check-tasks.md`, `as-test-runner` | `report-gate-check.py` (`exit 2` jelölő nélkül), `analyze-gate-check.py` |
  | statikus ellenőrzések | `06`, `validate-steps.md` | `static-checks.py`, `sonar_common.py` |
  | Sonar, Sonar a PR-ben | `07`, `as-test-runner` | `sonar_common.py check`, `sonar_common.py ci-mode`, `static-checks.py`, `ci-run-review-merge.sh:738–758` |
  | Review and merge (PR submission, SDD mode, PR-kör kihagyása, értesítés) | `03a` (deploy-ág), `08`, `09`, `09a`, `09b`, `quick-flow`, `as-cycle-status` | `phase-close.py` (`exit 2`, `:206–208`), `cycle-status.py`, `notify.py`, `pr-round.py`, `ci-run-review-merge.sh:630`, `:799`, `:928` (a nem `yes` érték csendben „no”) |
  | deploy, próba-telepítés | `01` (figyelmeztető sor, `:37`), `03a` (`DA1`), `03b`, `09` | `doc_parsers.deploy_state()` és fogyasztói: `run-tests.py` (`--deploy-state`, `--sandbox` `:1023–1035`, package-smoke `:1207–1210`, deploy-success/skip/failure `:807–879`, `:954`), `analyze-gate-check.py`, `validate-gate-check.py:918`, `pr-round.py:162` |
  | HTTPS | `03a`, `validate-quick-flow`, `quality-check-plan-code.md` | `run-tests.py --deploy-state` |
  | verziózás | `09` | `version-bump.py`; a `cycle-status.py --dry-run`-ja `VERSION` nélkül a sort elhagyja (`:600`) |
  | hibajelentés | `as-report-alespec-issue` | `alespec-issue.py` |
  | referenciák, API-irányelv | `08`, `as-doc-sync-planner` (a `02` csak a saját `<field:f_reference_impl>` mezőjét írja, `02:171`) | — |
  | **alapértelmezett flow** | **senki** (csak a `00` írja, `:48`, `:159`) | — |

  A `01` és a `02` tehát csak a git-szakaszt olvassa (a `01` a próba-telepítés „még nincs kitalálva” értékénél egy figyelmeztető sort ír, `01-add-cycles.md:37`).
- **Kimondott „még nem ismert” állapot** ma csak a deploynál (`kész` · `under construction` · `nincs`) és a próba-telepítésnél (`még nincs kitalálva`, angolul `not decided yet`) van (7/u; `00-project-setup.md:62`, `:204`); a próba-telepítés ilyenkor a validálásban kimondva kimarad (`validate-steps.md:192`, `exit 0`). A többi mező értéket vár; a `phase-close.py` a hiányzó `PR submission`-nél `exit 2`-vel megáll, de nem mondja meg, hogyan pótolható; a `ci-run-review-merge.sh:928` a `Skip PR validation if unchanged` ismeretlen értékét csendben `no`-nak veszi.
- **Formátum-jelölő a `conventions.md`-ben nincs** (grep a sablonra, `lang/hu/00-project-setup.md:13–387`). Minta egy hasonló esetre: a teszt-riport szakasz `<field:f_artifact_path_base>` jelölője (`:273`), amely nélkül a `report-gate-check.py` nem találgat, hanem `exit 2` (`:278`).
- **Az ágnév-szabály** (`<field:f_branch_naming>`) szabad szöveg: Jira-prefix, „más szervezeti szabály” vagy egy dokumentumra mutató hivatkozás is állhat benne, „szó szerint” (`lang/hu/00-project-setup.md:101`, `00-project-setup.md:67–71`).
- **Az `Alapértelmezett flow` mező** (`f_default_flow`): a `### Flow-választás` alszakasz (`lang/hu/00-project-setup.md:84–93`) és a `flow-kerdes` horgony (`:394`); a `## Fejlesztési módszertan` (`:64–82`) a workflow leírása, nem a mező.
- **Ciklusszám:** az LLM számolja (BQ2, `01-add-cycles.md:117–125`: `git branch -a --list '*cycle-*'`, regex, a `roadmap.md` és az `ls specs/` maximuma + 1); a quick-flow ugyanezt a prózát ismétli (`quick-flow.md:55`, `:104`). Script nem futtat `git branch -a`-t a `prompts/scripts/` alatt; `ls-remote`-ot csak az `alespec-version.py --check`. A mappanevek: `cycle-NN-<név>`, `cycle-NN_quick-flow_<név>`, `cycle-KK_bugfix-for-MM_<slug>`, `cycle-KK_quick-flow_bugfix-for-MM_<slug>` (`report-bug.md:120`).
- **Ágnyitás:** `git switch -c` öt skillben (`00:36`, `01:165`, `:325`, `:443`, `02:65` tartalék egy meglévő ciklusmappához, `report-bug:123`), a quick-flow-ban szövegesen (`quick-flow.md:98`); tiltó értelemben is szerepel (`git-preflight.md:42`, `:51`, `01-add-cycles.md:56`, `:59`).
- **Git-preflight:** négyágú döntési fa prózában (`shared-hu/git-preflight.md:34–78`), öt git-parancs kimenetéből (worktree, HEAD, piszkos fa, push-olatlan commit), a saját ciklus felismerése a `roadmap.md` folyamatban lévő blokkjából vagy a mappanévből (`:50`), a tiszta fő ágon `git pull` (`:76`), PW4 eszközmappa-ellenőrzés (`:46`); csak a `00` és a `01` emeli be, a quick-flow saját rövid ellenőrzéssel (`quick-flow.md:96–102`).
- **A fázis belépője** (`shared-hu/context-check.md`): a felfüggesztett ciklus vizsgálata **prózában** (`:29`, két kivétel: `as-synchronize-cycle`, `as-cycle-status`; No-VCS-ben is él), mellette a `main-ahead-check.py` (`:30–31`). A script `EXEMPT`-je (`main-ahead-check.py:61–66`: `synchronize-cycle`, `merge`, `merge-deploy-test`, `project-setup`, `add-cycles`, `brainstorm`, `report-bug`, `export-doc`, `run-tests`), majd a CI- (`:254`), No-VCS- (`:258`, `:263`) és fő-ág-kilépés (`:300`) után vizsgál; a meglévő `--suspension` mód (`:30–40`) a `synchronize-cycle` A ágáé. Az `as-report-bug` a `context-check`-et nem emeli be.
- **Fázis-záró commit:** a közös blokk (`shared-hu/phase-commit.md:22–51`) öt lépés prózában — `secrets-check`, `cycle-status --write`, `git add <mappa>`, `git commit`, `git log`/`git status` önellenőrzés `--amend`-del, végül a `phase-close.py`; az írási határ (`write-scope-check`) külön blokkban előtte, interaktív `exit 1` ággal, két úttal (a felhasználó fájlja → `--keep`; az ágensé → visszaállítás; `shared-hu/write-boundary.md:42–58`). A blokkot 7 skill emeli be (`02`, `03a`, `03b`, `04`, `05`, `07`, `manual-test-plan`). **Saját, kézi commit-blokk** 10 skillben: `01` (`:281–284`, `:359–362`, `:453–454` — a `specs/roadmap.md` is), `05` (`:648`, `:670`), `06` záró (`:436–440`, négy kijelölt út), `07` (`:382–386`, `git add -u` és az új fájlok), `08` (`:902–903`, `docs-generated/`, README-k, `specs/test-conventions.md`), `manual-test-plan` (hurok-őr: csak a `manual-test-plan.md`, `:221–227`), `quick-flow` (`:184`, `:206`, és a megvalósítás záró commitja `:59`, `:245`, a `conventions.md` commit-formátumával), `validate-quick-flow` (`:252–254`, `git add -u`), `synchronize-cycle` (`:75`), `report-bug` (`:91–92` csak a `bugfix-XX/`; `:112–113`; `:133–134` a `specs/roadmap.md` is). Más jellegű commit: a `06` taskjai (`:219`), a `09` család, a `00` (`:199`), a `report-alespec-issue` (`:79`). A `phase-close.py` fázislistájában (`:324–326`) a `manual-test-plan` nincs; a `manual-test-plan` záró üzenete nem hívja („PE1 itt nem értelmezett”, `:237`).
- **Csendes kihagyás:** „Ha a script hiányzik (régi telepítés), a lépés kimarad” — `phase-commit.md:26`, `:31` (grep: máshol nincs).
- **Shell-argumentum:** a javító ágensek `JAVÍTVA:` sorai szó szerint mennek a `round-log.py fix --item "…"` hívásba, mellette `--wontfix` (`shared-hu/validate-loop.md:156–164`); a `close --finding/--dod/--note/--decision/--step` ugyanígy (`shared-hu/validate-round.md:164–172`; `round-log.py:848–871`). A `shared-hu/file-writes.md` (13 beemelő) a fájlírást és az összetett parancsot szabályozza, a szabad szöveget mint argumentumot nem.
- **Windows:** az `install.ps1:1134–1141` a `python`, majd a `python3` **meglétét** nézi (`Get-Command`), futtatás és verzió-ellenőrzés nélkül; a `py -3` nincs a jelöltek között. A `python3 <platform-scripts-…>` hívás-alak 347 helyen, 100 forrásfájlban áll; a telepítő a `<platform-scripts-mappa>` helyőrzőt már ma feloldja (`install-helper.py:355–380`). A Windows-hibát a `shared-hu/python-cmd.md` egy mondata kezeli (**19 beemelő**: 16 skill + `as-plan-fixer`, `as-spec-fixer`, `as-tasks-fixer`). Python-minimum a doksiban nincs; a scriptek a `removeprefix`-et használják (`doc_parsers.py:704`) → a valódi minimum **3.9** (3.10-es nyelvi elem nincs).
- **Kódolás:** a `prompts/scripts/` 42 Python-fájljából 20 nem hívja a `reconfigure(encoding=…)`-t; ebből 11 termék-script ír kimenetet (`alespec-version`, `cycle-status`, `local-tls`, `main-ahead-check`, `roadmap-close`, `roadmap-merge`, `secrets-check`, `notify`, `version-bump`, `worktree-setup`, `write-scope-check`). `PYTHONIOENCODING=cp1252` mellett (magyar nyelvi táblával) **7 termék-script** már a `--help`-nél `UnicodeEncodeError`-ral elhasal: `alespec-version`, `local-tls`, `main-ahead-check`, `notify`, `version-bump`, `worktree-setup`, `write-scope-check` (mérve 2026-10-12, újramérve a validálás után).
- **A quick-flow mérete (7/q):** a telepített `as-quick-flow` **442** (hu) / **444** (en) sor, mindkét prompt-nyelven; a korlát 445 (`install-helper.py claude`, 2026-10-12).
- **Becslés** (`cmp-7` 11.): egy közepes funkció ~40–60 emberi lépéséből 19 tisztán mechanikus (parancs + `/clear`).

## 3. Döntések

- **`LSK3-D1` — a `00`: néhány kérdés és egy jóváhagyás** *(eldöntve, 2026-10-12, `Q1`, `Q2`)*.
  - **Mag** (kötelező válasz, 5–6 kérdés, a B kör kérdés-alakjával — `questions.md#questions-form`, `#questions-round`): git-konvenció (VCS, fő ág, ágnév sablon-alakban `LSK3-D6`, commit-formátum, merge-stratégia az access-próbával), tech stack, teszt-stack, teszt-futtatás (KT1), Sonar (a mód és a `local` konténer kezelése), statikus és biztonsági ellenőrzések (a további szkennerek és a kötés-ellenőrzés kérdésével). **A javaslatokat a `00` maga gyűjti** a build-, CI- és csomagkezelő-fájlokból és a `.gitignore`-ból; az `as-researcher` csak a mai Mód B esetben indul (a szerződése nem változik).
  - **A többi mező egy táblában**, javasolt értékkel, **egy tételes jóváhagyásra** (a B kör Feltevések-mintája; a hallgatás nem jóváhagyás): architektúra, teszt-riport, Review and merge (PR submission, SDD mode, PR-kör kihagyása, Sonar a PR-ben), értesítés, dev deploy és próba-telepítés (az öt állapot közül, `LSK3-D2`), HTTPS, hibajelentés, verziózás, referenciák és API-irányelv, a `test-runs/` `.gitignore`-sora. **Bármelyik sorra mondható: `undecided`.** A tábla minden sora mellett a javaslat és egy mondatnyi indok áll (vezérelv).
  - A próbák (access, Sonar `init-local`, `sandbox.sh` vázlata és próbafutása, értesítés `--dry-run`, CI selftest, VERSION-szinkron) a jóváhagyás után futnak, csak a kitöltött sorokra. **A `00` saját kapui az `undecided` sort elfogadják** (`run-tests.py --deploy-state --allow-undecided`, és ha a `00` a `Sonar in CI` sort is próbálja, `sonar_common.py ci-mode --allow-undecided`; a `sonar_common.py check` a mag mezőit nézi, ott `undecided` nem állhat; a kimenet a nyitott sorokat kimondja), a minőségellenőrzés (`:146–189`) is; a fázisok belépője ugyanezt `exit 2`-vel jelzi (`LSK3-D2`).
  - A „Kérdezési szabályok” (`:93–97`) erre íródnak át; a záró üzenet a nyitott (`undecided`) sorokat felsorolja, mindegyik mellett a pótlás parancsával.
- **`LSK3-D2` — `undecided` és a deploy öt állapota: angol literálok, a belépő dönt** *(eldöntve, 2026-10-12, `Q2`, `Q9`)*.
  - **Literálok, fordítás nélkül** (mint a `PR submission` és az `SDD mode` értékei; nincs fordító-tábla): az általános „még nincs eldöntve” minden nem-mag mezőn **`undecided`**. A `status-keys.json`-ban csak a magyarázó és a megállási szöveg kap kulcsot, az `ui` csoportban (pl. `dp_undecided_hint`), az érték nem.
  - **A deploy öt állapota**, mert a valódi dev deploy és a próba-telepítés eltérhet, két állapot-mezőn külön-külön: a dev deploy `<field:f_deploy_state>` mezője és a próba-telepítés **állapota** (`Próba-telepítés állapota` / `Trial deploy status`, `Q14`): `undecided` (még nem tudjuk, lesz-e) · `not-needed — <indok>` (nem kell) · `needed` (kell, a módja még nincs kitalálva) · `planned` (tudjuk, hogyan, még nincs megvalósítva; a megépítő ciklus tölti ki) · `ready` (kész). **A próba-telepítés módja külön mező** (`Próba-telepítés módja` / `Trial deploy mode`): `sandbox` · `local-cluster`, angol literál; `undecided` / `not-needed` / `needed` állapotnál `—`. A parser ellentmondásként jelzi a `ready` vagy `planned` állapotot mód nélkül, és a `needed` / `undecided` / `not-needed` melletti módot. A mai `kész` / `under construction` / `nincs`, a `még nincs kitalálva` és a `homokozó` / `helyi klaszter` értékek ezekre cserélődnek.
  - **Megfeleltetés a mai viselkedéshez:**
    - **Telepítőt építő ciklus** (`03a:328`, `03b:355`, `analyze-gate-check.py:2797–2867` `PH1`, `run-tests.py:1265`): `needed` és `planned` mellett (a mai `under construction` helyett).
    - **A `DA` kapu** (`analyze-gate-check.py:1358–1361`, `03a:304`): aktív, ha a dev deploy `ready`, vagy a próba-telepítés `ready` / `planned` / `needed`; az `undecided` és a `not-needed` nem kapcsolja be.
    - **Próba-cél** (a mai `homokozó` / `helyi klaszter` ágai — `DA2`, `DA3`, `PS1`, `analyze-gate-check.py:1427–1453`, `run-tests.py:780` `rt_c137`, `:1210`, `validate-gate-check.py:919`, `03a:311`, `03b:357`): **csak a `ready` állapot** (a mód szerint `sandbox` sorral, kitöltött hookkal); a `needed` / `planned` / `undecided` / `not-needed` a mai „próba-cél nélkül” ágon megy (`package-smoke` a `Smoke-konfiguráció` mezővel, a `03a` maradék-kockázat mondata).
    - **Hiányzó mező** (formátum-jelölős `conventions.md`-ben; ma a parser következtet, `doc_parsers.py:487–488`, és a `09:181` erre épül): a parser `exit 2`, javaslattal és a `/as-project-setup deploy` paranccsal; a `frissítés` hiányzó mezőre `ready`-t javasol, ha `Deploy parancs` van, különben `undecided`-et.
    - **A validálás próba-telepítése:** `ready` → fut; `not-needed` → nincs; `undecided` / `needed` / `planned` → kimondott kihagyás (a mai `validate-steps.md:192` ág), javaslattal.
    - **A `09` dev deploya** (`09-merge-deploy-test.md:178–182`): `ready` → fut; `not-needed` → nincs deploy; `undecided` / `needed` / `planned` → a mai `under construction` ág (kimondott kihagyás), a záró üzenet a `/as-project-setup deploy` javaslatával.
    - **A `02`:** ha bármelyik deploy-mező `undecided` / `needed` / `planned`, figyelmeztet, és a kérdezési körében javaslattal megkérdezi, foglalkozzon-e vele ez a ciklus (igen → `/as-project-setup deploy`, vagy a ciklus maga építi meg). Az állapotot a belépő script adja (`LSK3-D7`): a `main-ahead-check.py --skill write-spec` egy nem megállító figyelmeztető sort ír (`exit 0`) a mezővel, az állapottal, a javaslattal és a paranccsal; a `02` ezt viszi a kérdezési körébe. A `01:37` figyelmeztető sora ide költözik. A ciklus nem áll meg a deploy miatt.
    - **A `frissítés` átírása:** `kész` → `ready`; `under construction` → a felhasználó választ `needed` és `planned` közül (javaslat: `planned`, ha a deploy-mezők részben kitöltöttek, különben `needed`); `nincs` → `not-needed — <indok>`, az indokra a `frissítés` javaslatot tesz; `még nincs kitalálva` → `undecided`; `homokozó` / `helyi klaszter` → állapot `ready` vagy `planned` (a hook kitöltöttsége szerint) + mód `sandbox` / `local-cluster`.
  - **Felismerés a közös olvasókban, nem a hívási helyeken:** `doc_parsers.deploy_state()`, `doc_parsers.read_review_and_merge()` / `pr_submission()`, `sonar_common` (`ci-mode`), egy új `doc_parsers.undecided(<mező>)`, és egy mező → `conventions.md`-szakasz → `/as-project-setup <szakasz>` tábla a `doc_parsers.py`-ban. **Script-olvasók**, amelyek így `exit 2`-vel, javaslattal és paranccsal állnak meg (vagy a deploy-állapotnál a kimondott ágra mennek): `phase-close.py`, `cycle-status.py` (nem bukik: a sor „`undecided`”, generált nézet), `notify.py`, `version-bump.py`, `run-tests.py` (minden deploy-ága), `analyze-gate-check.py`, `validate-gate-check.py`, `report-gate-check.py`, `pr-round.py`, `sonar_common.py`, `static-checks.py`, `alespec-issue.py`, és a CI-út shell-scriptje, `prompts/ci/ci-run-review-merge.sh` (`PR submission`, `Skip PR validation if unchanged`, `Sonar in CI`, `Notification channel`: `undecided` → megállás a mező nevével, nem csendes `no`).
  - **A fázisok megállása a belépő scriptben**, nem a skillek szövegében: a `main-ahead-check.py` (`LSK3-D7`) egy skill → szükséges mezők táblából (a `doc_parsers.py`-ban, a mező-tábla mellett; a kulcs a normalizált skillnév, `main-ahead-check.py:71–74`) dönti el, hogy a skill indulhat-e; `undecided` → `exit 1`, a mező, a javaslat és a `/as-project-setup <szakasz>` parancs. A deploy-állapot nem állít meg (fent). **A tábla:**

    | Skill (normalizált) | Szükséges nem-mag mezők |
    |---|---|
    | `write-spec` | — (csak a deploy-figyelmeztetés, nem megállító) |
    | `write-code-plan` | architektúra, HTTPS, teszt-riport, Review and merge (a deploy-ághoz) |
    | `write-test-plan` | teszt-riport, architektúra (`Teszt-következmény`, `03b:259`) |
    | `write-tasks`, `implement`, `manual-test-plan` | teszt-riport |
    | `analyze`, `validate` | teszt-riport, architektúra (az ágenseik miatt) |
    | `validate-quick-flow` | teszt-riport, HTTPS |
    | `quick-flow` | architektúra, Review and merge |
    | `doc-sync` | referenciák, API-irányelv, PR submission, teszt-riport (`08:521–526`) |
    | `merge-deploy-test` | Review and merge (PR submission, `09:54–56`), verziózás, HTTPS |
    | `create-pr`, `merge` | Review and merge (PR submission, PR-kör kihagyása, Sonar a PR-ben, értesítés), verziózás |

    A `context-check`-et be nem emelő skillek közül a `report-alespec-issue`-t az `alespec-issue.py` védi (a script-olvasók között); a `report-bug`, a `brainstorm`, az `export-doc` és a `version` nem olvas nem-mag mezőt (a `report-bug` a formátum-jelölőt a saját hívásával vizsgálja, `LSK3-D7`).
  - **Minden üzenet** a mező mellett a javasolt lépést és a pontos parancsot adja (vezérelv); a parancs a `lang_keys.commands()`-on át íródik ki (a Codex `$as-…` alakja).
- **`LSK3-D3` — formátum-jelölő és vezetett frissítés** *(eldöntve, 2026-10-12, `Q3`, `Q4`)*.
  - A `conventions.md` elején gépi sor: `**<field:f_conventions_format>:** 2` (új kulcs); az új `00` írja.
  - A `main-ahead-check.py` **első** lépése a jelölő vizsgálata — az `EXEMPT`, a CI-, a No-VCS- és a fő-ág-kilépés **előtt**: hiányzó vagy régi → `exit 1`, „a `conventions.md` régi formátumú — javaslat: frissítsd most, egy jóváhagyással; parancs: `/as-project-setup frissítés`”. Kivétel csak az `as-project-setup`; az `as-cycle-status` csak figyelmeztet (`WARN_ONLY`). Az `as-report-bug` is hívja (ő nyit ciklust), a `context-check` beemelése nélkül, egy sorral.
  - **`/as-project-setup frissítés`** (en: `update`; az argumentum a nyelvi táblából, az `argument-hints.json` mindkét nyelven megnevezi; az „Újrafuttatás” szakasz új ága, `00-project-setup.md:114–120` mellett): a meglévő értékeket egy táblában mutatja a `D1` alakjával — átvétel, átírás, a megszűnt mező törlése (`LSK3-D5`), a deploy-értékek és a többi literál átírása az új alakra (`LSK3-D2`), az ágnév-szabály sablonra fordítása (`LSK3-D6`; dokumentumra mutató szabálynál az `as-researcher` beolvassa és sablont javasol), `undecided` a felhasználó kérésére —, **egy jóváhagyással** írja vissza, a jelölővel együtt; a próbák csak a megváltozott sorokra futnak. A régi alak átvezetése (`:120`) ugyanebbe az ágba kerül.
  - **Nem visszafelé kompatibilis** → MAJOR kiadás; a T3 kiinduló állapotai a `00`-tól újragenerálandók.
- **`LSK3-D4` — hatókör-őr a `00`-ban** *(eldöntve, 2026-10-12, `FT-01`)*. A nem konvenció jellegű kérést („csináld meg a login-végpontot is”) a `00` nem hajtja végre; a záró üzenet javaslattal a `/as-add-cycles`-ra vagy a `/as-quick-flow`-ra irányít. A doksi példája (`full-flow.md:225`, `/as-project-setup input: OIDC-alapú bejelentkezés…`) is erre javul.
- **`LSK3-D5` — az `Alapértelmezett flow` mező megszűnik** *(eldöntve, 2026-10-12, `FT-02`)*. Mérve: semmi nem olvassa. Kikerül a `### Flow-választás` alszakasz (`lang/{hu,en}/00-project-setup.md:84–93`) és a `flow-kerdes` horgony (`:394`), a `00` kérdése és minőségellenőrzési pontja (`:48`, `:159`), az `f_default_flow` kulcs, a doksi bekezdése (`routes.md:21`) és a T3 válaszlap sora; a `## Fejlesztési módszertan` marad. A `frissítés` törli.
- **`LSK3-D6` — `cycle-open.py`, sablon-alakú ágnévvel** *(eldöntve, 2026-10-12, `FT-03`, `Q12`)*.
  - **Az ágnév-szabály sablon-alakú:** a `00` helyőrzőkkel kérdez (`cycle-NN`, `<name>`, `<jira>`; alapérték `feature/cycle-NN-<name>`). Ha a sablonban `<jira>` áll, a ciklus nyitásakor a keret elkéri a jegyszámot (javaslattal, ha a feladat szövegében van), és a `--jira <kulcs>` kapcsolóval adja át. Nem sablon-alakú mező (régi projekt) → `exit 2`, javaslat: `/as-project-setup frissítés`.
  - `--next`: mellékhatás nélkül számol a helyi ágakból, a távoliakból (`git ls-remote --heads`; hálózati hibánál figyelmeztetés, és a távoli-követő ágakból számol), a `specs/` mappából és a `roadmap.md` címsoraiból; No-VCS alatt csak a két utóbbiból. JSON-kimenet.
  - `--create <név> [--flow quick-flow] [--bugfix-for MM] [--jira <kulcs>]`: kebab-case ellenőrzés; a mappanév (`cycle-NN-<név>`, `cycle-NN_quick-flow_<név>`, `cycle-KK_bugfix-for-MM_<slug>`, `cycle-KK_quick-flow_bugfix-for-MM_<slug>`) és az ágnév a sablon szerint; `git switch -c`; a meglévő saját ág felismerése folytatásként; **meglévő ciklusmappa nevével csak az ágat nyitja, számítás nélkül** (ezt hívja a `02:65` tartaléka); No-VCS ág (`vcs: none`, csak a szám és a név); `--dry-run`; a 244 bájtos ágnév-korlát (`2.13`); JSON-kimenet; üzenetek a `ui` részből.
  - Hívja: `01` (a BQ2 szakasz és a „Branch létrehozása” egy hívásra szűkül), quick-flow, `report-bug`, a `02` tartaléka. *(`1.6`, `2.13`)*
- **`LSK3-D7` — a fázis belépője: két script, két szerep** *(eldöntve, 2026-10-12, `Q7`)*.
  - **`git-preflight.py --json [--cycle <mappanév>]`** az ágnyitó fázisoknak (`00`, `01`) és a quick-flow rövid ellenőrzésének: `{vcs, worktree: main|linked, head: main|own-cycle|foreign-cycle|detached, dirty: [...], unpushed: n, main_fresh: bool, tools_present: bool}`. A saját ciklus a `--cycle`-ből, ennek hiányában a `roadmap.md` folyamatban lévő blokkjából; a `main_fresh` a `git fetch` utáni `HEAD..origin/<fő ág>` üressége; **a script nem húz** (a `git pull`-t a modell futtatja a kimenet szerint); a `tools_present` a PW4. A `git-preflight.md` csak a kimenet szerint ágazik el (a PW3 választása és a PW5 üzenete marad, ajánlással).
  - **`main-ahead-check.py`** bővül, ebben a sorrendben: (1) a formátum-jelölő (`LSK3-D3`); (2) a felfüggesztett ciklus (`suspended.md`) — csak ha a ciklus mappája ismert (`--cycle`, vagy az ágból); kivétel csak `synchronize-cycle`, `cycle-status` (figyelmeztet); No-VCS-ben és CI-ben is fut; (3) a skill szükséges mezői (`LSK3-D2`); (4) csak ezek után a mai `EXEMPT`, CI-, No-VCS- és fő-ág-kilépés és a fő branch előrébb járása. Az (1)–(3) lépés a `--conventions` alapján fut (alap: a munkakönyvtár `conventions.md`-je), git nélkül is — ma az út a git-gyökérből jön (`:258–263`). **A `report-bug` csak az (1) lépést futtatja** (egy felfüggesztett ciklusra is bejelenthető második hiba), a többi lépés rá kivétel. A meglévő `--suspension` mód változatlan. A `context-check` egyetlen hívás, a felfüggesztés prózája (`:29`) kiesik. Nincs átnevezés.
- **`LSK3-D8` — `phase-commit.py`: egy hívás a fázis zárására, a commit tartalmát a script tudja** *(eldöntve, 2026-10-12, `Q5`, `Q6`, `Q10`, `Q11`)*.
  - `phase-commit.py --phase <fázis> --cycle <mappa> [--keep <fájl>…] [--add <fájl>…] [--message <üzenet>] [--result pass|stop] [--failure-description <út>]`.
  - **Fázistábla a scriptben** (egy helyen, T0-val mérve, a mért commit-blokkok szerint). A skill csak a fázist adja meg; amit csak a fázis tud (új fájl neve), azt `--add`-dal. `git add .` tilos marad.

    | `--phase` | Commit-üzenet | Mit stage-el | `write-scope-check` | Záró üzenet (`phase-close`) |
    |---|---|---|---|---|
    | `01` | `cycle-NN: 01-cycles` | `specs/roadmap.md` + `<mappa>/cycle-design-input.md` (`01:283`, `:361`) | nem | `01` |
    | `01-repair` | `cycle-NN: 01-cycles` | csak `specs/roadmap.md` (`01:453`) | nem | `01` |
    | `02` | `cycle-NN: 02-spec` | mappa (+ `specs/roadmap.md`, ha a spec `TMP-NN` sort deklarál — a script a spec-ből méri, `02:411`) | igen | `02` |
    | `03a` / `03b` / `04` | `cycle-NN: 03a-code-plan` / `03b-test-plan` / `04-tasks` | mappa | igen | `03a` / `03b` / `04` |
    | `05` | `cycle-NN: 05-analyze` | mappa (a hurok két saját commit-blokkja is, `05:648`, `:670`) | nem (a hurok fixer-enkénti hívása a skillben marad, `05:468`) | `05` |
    | `06` | `--message` (`cycle-NN: 06-implement - kész, validálásra kész`) | a négy út: `tasks.md`, `cycle-status.md`, `ale-spec.version`, `test-report/implement/` (`06:436–439`) | nem | `06` |
    | `07` | `cycle-NN: 07-validate` | mappa + a módosított követett fájlok (`git add -u`) + `--add` (`07:382–386`) | nem | `07` |
    | `08` | `cycle-NN: 08-doc-sync` (`--rerun` → `(újrafuttatás)`, `08:147`) | előtte `alespec-version --stamp --phase 08-doc-sync` (`08:901`); a mappa érintett fájljai + `docs-generated/` + README-k + `specs/test-conventions.md` (`08:902`) | nem | `08` |
    | `manual-test-plan` | `cycle-NN: manual-test-plan` | a `tasks.md` hurok-markere (`[analyze-loop]` / `[validate-loop]`) mellett csak a `manual-test-plan.md`, különben a mappa (`manual-test-plan.md:221`) | nem | nincs |
    | `quick-flow-1` / `quick-flow-2` | `--message` (a `conventions.md` commit-formátuma) | mappa | igen | nincs (a fázishatár üzenete a skillé) |
    | `quick-flow-impl` | `--message` | mappa + a módosított követett fájlok + `--add`; előtte `alespec-version --stamp` | nem | `quick-flow` |
    | `validate-quick-flow` | `--message` | előtte `alespec-version --stamp --phase validate-quick-flow` (`:251`); mappa + a módosított követett fájlok + `--add` (`validate-quick-flow.md:252–254`) | nem | `validate-quick-flow` |
    | `synchronize-cycle` | `cycle-NN: synchronize-cycle` | a `suspended.md` törlése (`synchronize-cycle.md:74–75`) | nem | `synchronize-cycle` (a commitoló A ágon; a többi ág a mai záró üzenetével, commit nélkül; `lang/hu/synchronize-cycle.md:16`, `:31`, `:46`) |
    | `report-bug-presuspend` | `--message` (`cycle-NN: <fázis-tag> — felfüggesztés előtt`) | a futó ciklus commitolatlan munkája a mappában (`report-bug.md:104`) | nem | nincs |
    | `report-bug-suspend` | `cycle-NN: suspended (report-bug)` | csak a `suspended.md` | nem | nincs |
    | `report-bug-fix` | `cycle-NN: report-bug XX` | csak a `bugfix-XX/` (`report-bug.md:91`) | nem | `report-bug` |
    | `report-bug-new` | `cycle-KK: report-bug` | az új mappa + `specs/roadmap.md` (`:133`) | nem | `report-bug` |
  - **Sorrend:** (1) No-VCS: commit nincs, a záró üzenet jön; (2) `write-scope-check`, ahol a tábla kéri — `OUTSIDE` → **`exit 1` commit nélkül**, a fájllistával; a modell fájlonként megkérdezi a felhasználót, javaslattal (a felhasználó fájlja → `--keep`; az ágensé → visszaállítás a script `Alap:` sorára), és újrahív; (3) `secrets-check`; (4) `cycle-status --write`; (5) stage a tábla szerint, commit a pontos üzenettel — `cycle-NN: <tag>`, vagy `--message`, ahol az üzenet más (`06` záró, `report-bug`, a quick-flow a `conventions.md` commit-formátumával) —, önellenőrzés (`git log -1`, tiszta stage-elt utak; eltérésnél `exit 1`); (6) a `phase-close.py` kimenete változatlanul a stdout végén, ahol a tábla kéri.
  - **Hatókör — minden ciklusmappát lezáró commit:** a `phase-commit.md` 7 beemelője és a saját blokkjaik (`05` két, `07` egy), `01`, `06` záró, `08`, `quick-flow` (mindhárom commit), `validate-quick-flow`, `synchronize-cycle`, `report-bug` (mind a négy commitja). **Kivétel, indokkal:** a `06` task-commitjai (taskonként más a tartalom), a `09` család (verzió-léptetés, merge, push), a `00` (a ciklus mappáján kívüli fájlok), a `report-alespec-issue` (`.alespec-issues/`).
  - A `shared/phase-commit.md` egy hívásra és a megállás szabályaira szűkül; a `write-boundary.md#wb-check` az `exit 1` két útjára.
- **`LSK3-D9` — LLM-szöveg fájlon át** *(eldöntve, 2026-10-12, `FT-04`)*. `round-log.py fix --items-file <json>` (a javított, az `egyéb` és a `wontfix` tételek) és `close --findings-file <json>` (a megállapítások, a `dod` sorok, a lépések, a megjegyzések, a döntés); a régi `--item`, `--wontfix`, `--finding`, `--dod` kapcsoló **megszűnik** (`Q3`). A `validate-loop.md` és a `validate-round.md` a szöveget a fájl-író eszközzel a kör mappájába íratja, és az útvonalat adja át. Szabály a `shared/file-writes.md`-ben: ágensből vagy repóból jött szabad szöveg nem kerül shell-argumentumba. *(`1.11`)*
- **`LSK3-D10` — nincs csendes kihagyás** *(eldöntve, 2026-10-12, `FT-05`)*. Ha egy hívott keret-script hiányzik, a fázis megáll, és javaslattal újratelepítést kér (`/as-version --verify`). A `phase-commit.md:26`, `:31` mondata megszűnik; a `phase-commit.py` maga is `exit 2`-vel áll meg, ha egy általa hívott script hiányzik. *(`3.12`)*
- **`LSK3-D11` — Python-parancs és kódolás** *(eldöntve, 2026-10-12, `FT-06`, `FT-07`, `Q13`)*.
  - Az `install.ps1` **futtatva** próbálja sorban: `py -3`, `python`, `python3`, és az első ≥ 3.9 verziójút választja; az `install.sh` a `python3`-at ugyanígy ellenőrzi. Nincs megfelelő → hiba a minimum megnevezésével.
  - **A telepítő írja be:** az `install-helper.py` a `<platform-scripts-mappa>` feloldásával egy lépésben a `python3 ` hívás-előtagot a kiválasztott parancsra cseréli a telepített fában; a forrás nem változik (a 100 fájl `python3`-mal marad). Egy T0-eset méri, hogy a telepített fában csak a kiválasztott előtag áll. A `python-cmd.md` tartalék marad. A minimum a doksiba (`installation.md`, README előfeltétel).
  - **UTF-8:** a közös beállítás a `lang_keys.py` importjában (stdout és stderr `reconfigure(encoding="utf-8", errors="replace")`, ha nem UTF-8); a 11 termék-script ezt importálja vagy egy sorral meghívja. *(`1.10`, `3.11`)*
- **`LSK3-D12` — quick-flow (7/o, 7/q)** *(eldöntve, 2026-10-12, `FT-08`, `Q11`)*. A quick-flow a `cycle-open.py`-t (a BQ2-próza és az ágnyitás helyett), a `phase-commit.py`-t (**mindhárom** commit: `quick-flow-1`, `quick-flow-2`, `quick-flow-impl`), a `git-preflight.py --json`-t (a rövid munkafa-ellenőrzés) hívja, és az `undecided` mezőt ugyanúgy kezeli (a belépő megállítja). A telepített méret nem nőhet a 445 fölé; a BQ2- és a commit-próza kiesése várhatóan csökkenti.
- **`LSK3-D13` — a kör tesztjei, minimális tokennel** *(eldöntve, 2026-10-12, `Q8`)*.
  - **Új T0-csoport `T0/scripts/<script>/<eset>`**: eldobható git-repó és csupasz helyi távoli; token nélkül, minden futásban. Esetek: `cycle-open` (`--next` két távoli foglalt számmal, `--create` a négy mappanév-alakkal, `--jira`, nem sablon-alakú szabály → `exit 2`, meglévő mappa ágnyitása, No-VCS, saját ág folytatása, 244 bájt), `git-preflight` (négy ág, piszkos fa, push-olatlan commit, `--cycle`), `phase-commit` (a fázistábla soronként, `OUTSIDE` → `exit 1` commit nélkül, `--keep`, No-VCS, hiányzó script → `exit 2`, quick-flow `--message`), `main-ahead-check` (régi formátum a fő ágon `--skill as-add-cycles`-szal, `--skill as-merge`-dzsel, `--skill as-report-bug`-gal és CI-ben; felfüggesztés `as-merge-deploy-test`-tel és No-VCS-ben `--cycle`-lel; szükséges `undecided` mező; a `write-spec` deploy-figyelmeztetése `exit 0`-val), az `undecided` és a deploy-literálok olvasói (`phase-close.py`, `run-tests.py --deploy-state` és `--allow-undecided`, `ci-run-review-merge.sh --local --dry-run` a `Skip PR validation if unchanged: undecided`-del; a próba-telepítés két mezője és az ellentmondásuk), `round-log` (`--items-file` backtickkel, `$`-ral, idézőjellel, `wontfix` sorral; a régi kapcsoló hibát ad), a telepített fa Python-előtagja, a termék-scriptek `PYTHONIOENCODING=cp1252` alatt.
  - **T1/T1′:** a Python-választás esetei azonos azonosítóval (`py -3` / `python` / `python3` csonkokkal, 3.8-as csonk elutasítva).
  - **T3:** egy új eset, `T3/00-project-setup.mag/…` (a `Step` `variant` mezőjével), válaszlap mindkét projekt-nyelven: egy hatókörön kívüli kérés („csináld meg a login-végpontot is”), a mag válaszai, a tábla egy jóváhagyása két `undecided` sorral (HTTPS és értesítés). A meglévő `00` válaszlapja is az új menetre íródik. Csak a munka végi közös futásban fut (`../prompt.md`, a Felhasználó döntése az A körben).
  - **A kiinduló állapotok** a `00`-tól újragenerálandók (`make_states.py --from 00-project-setup`, mindkét nyelven) — a formátum-jelölő, a literálok és a commit-alak miatt. **A Felhasználó döntése (`Q15`): a `P2` után** (valódi futás, tokennel), hogy a T0 a végrehajtás alatt is zöld maradjon; és a záró futás előtt még egyszer, ha a `P4`–`P10` újra elavulttá teszi őket.
  - **A script-hívások rögzített kimenete** (`tests/script-calls/baseline-{en-hu,hu-hu}.txt`, `tests/script_calls.py record`) a script-változások után, csomagonként újrarögzítve.

## 4. Kérdések

- **`Q1` (lezárva, 2026-10-12) — mi kerüljön a `00` magjába?** *Miről szólt:* minél kisebb a mag, annál gyorsabb az indulás, de annál többször áll meg később egy fázis. **Válasz:** git-konvenció (merge-stratégiával és access-próbával), tech stack, teszt-stack, teszt-futtatás — és a Felhasználó kiegészítése szerint **a Sonar és a statikus, biztonsági szkennerek is**. Független témaként feljegyezve: átállás izoláltról központosított CI/CD-re a `/as-project-setup`-pal (1. szakasz, „Nincs benne”). → `LSK3-D1`.
- **`Q2` (lezárva, 2026-10-12) — hogyan kezeljük a beállításkor még nem ismert mezőt?** *Miről szólt:* a vázlat egy `később` értéket és a felelős fázis saját kérdését javasolta; a Felhasználó jelezte, hogy a B kör mintája (néhány komoly kérdés, a többi egy jóváhagyandó táblában) erre is érvényes. **Válasz:** a `00` így kérdez; bármelyik nem-mag sorra mondható, hogy még nincs eldöntve; a fázis, amelynek a mező kell, megáll, és a `/as-project-setup <szakasz>`-ra irányít — maga nem kérdez. → `LSK3-D1`, `LSK3-D2`.
- **`Q3` (lezárva, 2026-10-12) — változzon-e egy teljes `conventions.md`-jű, meglévő projekt?** **Válasz:** a változás **ne legyen visszafelé kompatibilis**; a projekt fájljait a keret a felhasználóval javíttatja. → `LSK3-D3`, `LSK3-D9`.
- **`Q4` (lezárva, 2026-10-12) — hogyan ismeri fel a keret a régi `conventions.md`-t, és hogyan vezeti át?** **Válasz:** formátum-jelölő, felismerés a fázis belépőjében (megállás), `/as-project-setup frissítés` egy jóváhagyással. → `LSK3-D3`.
- **`Q5` (lezárva, 2026-10-12) — mely commitokat váltsa ki a `phase-commit.py`?** **Válasz:** minden ciklusmappát lezáró commitot; kivétel a `06` task-commitjai, a `09` család, a `00` és a `report-alespec-issue`. → `LSK3-D8`.
- **`Q6` (lezárva, 2026-10-12) — egy hívásban zárjon-e, a `phase-close` kimenetével?** **Válasz:** egy hívás; az írási határ `OUTSIDE` ága `exit 1` commit nélkül, a felhasználó döntése után újrahívás. → `LSK3-D8`.
- **`Q7` (lezárva, 2026-10-12) — milyen script vezérelje a fázis belépőjét?** **Válasz:** két script, két szerep — `git-preflight.py --json` az ágnyitásnak, a `main-ahead-check.py` bővül a felfüggesztéssel és a formátum-jelölővel. → `LSK3-D7`.
- **`Q8` (lezárva, 2026-10-12) — hogyan teszteljük az új scripteket?** **Válasz:** új, token nélküli T0-csoport; tokent csak nagyon minimálisan (egy új T3-eset, a munka végi közös futásban). A Felhasználó megjegyzése: ez a keret saját (asdev) oldala, nem a projekt használata. → `LSK3-D13`.
- **`FT-01`–`FT-09` (jóváhagyva egyben, 2026-10-12, `ok`)** — hatókör-őr (`D4`), a flow-mező megszűnése (`D5`), `cycle-open.py` (`D6`), fájlon át a szöveg (`D9`), kemény hiba (`D10`), Python-parancs (`D11`), UTF-8 (`D11`), quick-flow (`D12`), a CI/CD-átállás kívül marad (1. szakasz).
- **`Q9` (lezárva, 2026-10-12, a validálás 2. leletéből) — hogyan viszonyul a „még nincs eldöntve” a deploy meglévő állapotaihoz?** *Miről szólt:* a deploy és a próba-telepítés mai „nem tudom” állapotai továbbengedik a ciklust, az új érték megállítaná; az angol szövegük ráadásul betűre egyezett. **Válasz:** a Felhasználó öt külön helyzetet nevezett meg (nem tudjuk, lesz-e · nem kell · kell, de nem tudjuk, hogyan · tudjuk, hogyan, de nincs megvalósítva · kész), **angol literálokkal, fordító-tábla nélkül** (`undecided`, `not-needed`, `needed`, `planned`, `ready`), **két mezőn külön** (a dev deploy és a próba-telepítés eltérhet); a `02` figyelmeztet és megkérdezi, foglalkozzon-e vele a ciklus. Kiegészítés: **mindig vezessük a felhasználó kezét ajánlásokkal és kérdésekkel** (a fejléc vezérelve). → `LSK3-D2`.
- **`Q10` (lezárva, 2026-10-12, 8. lelet) — mit tegyen commitba a `phase-commit.py`?** **Válasz:** a script tudja, fázisonként egy táblából; a skill csak a fázist adja meg, és `--add`-dal azt, amit csak ő tud. → `LSK3-D8`.
- **`Q11` (lezárva, 2026-10-12, 10. lelet) — a quick-flow harmadik (megvalósítás-záró) commitja is a scripten menjen-e?** **Válasz:** igen, a fázistábla egy sora (`quick-flow-impl`). → `LSK3-D8`, `LSK3-D12`.
- **`Q12` (lezárva, 2026-10-12, 12. lelet) — honnan tudja a `cycle-open.py` az ágnevet?** **Válasz:** a `00` sablon-alakban kérdez (`<jira>` helyőrzővel), a régi szabad szöveget a `frissítés` fordítja sablonra. → `LSK3-D3`, `LSK3-D6`.
- **`Q13` (lezárva, 2026-10-12, 14. lelet) — hogyan kerül a skillekbe a működő Python-parancs?** **Válasz:** a telepítő írja be a telepített fába, a forrás nem változik. → `LSK3-D11`.

- **`Q14` (lezárva, 2026-10-12, 2. kör 1. lelet) — hogyan nézzen ki a próba-telepítés sora?** *Miről szólt:* ma egy mező hordozza a módot (homokozó, helyi klaszter) és azt is, hogy eldőlt-e; az öt állapottal ez két információ. **Válasz:** két mező — `Próba-telepítés állapota` (az öt literál) és `Próba-telepítés módja` (`sandbox` / `local-cluster` / `—`), mindkettő angol literál. → `LSK3-D2`.
- **`Q15` (lezárva, 2026-10-12, 2. kör 5. lelet) — mi legyen a T0-val, amíg a tárolt mintaprojektek régiek?** *Miről szólt:* a `P1` után a 12 tárolt állapot régi `conventions.md`-je a kapukon elbukik; az újragenerálás valódi futás. **Válasz:** az újragenerálás előre kerül, **a `P2` után** (tokennel), és a záró futás előtt még egyszer, ha kell. → `LSK3-D13`, 6.1, 8.

## 5. Végrehajtási csomagok

| Csomag | Mit | Döntés |
|---|---|---|
| `P1` | **Literálok, formátum-jelölő, közös olvasók:** az `undecided` és a deploy öt literálja a közös olvasókban (`doc_parsers.deploy_state`, `read_review_and_merge`, `undecided`, a mező → szakasz tábla, a skill → szükséges mezők tábla; `sonar_common`); `status-keys.json` (`f_conventions_format`, a magyarázó és a megállási `ui` üzenetek javaslattal és paranccsal; a régi deploy-státuszkulcsok cseréje); a script-olvasók megállása (`LSK3-D2` listája, a `ci-run-review-merge.sh`-val); `--allow-undecided` a `00` kapuinak (`run-tests.py --deploy-state`, `sonar_common.py ci-mode`); a próba-telepítés két mezője (`Q14`); a `lang-parity-check.py` táblái (a megszűnt deploy-kulcsok ki a `LITERAL_CHECK_EXEMPT`-ből, az új scriptek `ui`-előtagjai a `SCRIPT_MESSAGE_PREFIXES`-be); az `f_default_flow` törlése. | `D2`, `D3`, `D5` |
| `P2` | **A `00` rövid beállítása:** a mag kérdései (`questions.md#questions-form`, `#questions-round` beemelve), a javaslatok gyűjtése a repó fájljaiból, a javasolt-értékes tábla egy jóváhagyásra az `undecided` lehetőséggel és a deploy öt állapotával, a próbák a jóváhagyás után, a minőségellenőrzés igazítása, a sablon (jelölő, sablon-alakú ágnév, a `Flow-választás` nélkül, a deploy-literálok), a „Kérdezési szabályok”, a záró üzenet a nyitott sorokkal és a pótlás parancsaival. | `D1`, `D2`, `D3`, `D5`, `D6` |
| `P3` | **`/as-project-setup frissítés` / `update`** és a hatókör-őr (`00`), a `descriptions.json` / `argument-hints.json` hívás-mintája mindkét nyelven. | `D3`, `D4` |
| `P4` | **A fázis belépője:** a `main-ahead-check.py` sorrendje (jelölő → felfüggesztés → szükséges mezők → a mai kilépések); a `context-check.md` egy hívásra szűkül; a `report-bug` hívása (csak a jelölő); a skill → szükséges mezők tábla; a `02` deploy-figyelmeztetése és kérdése (a kérdezési körben, javaslattal); **a deploy-literálok szöveges olvasói** az öt állapotra és a megfeleltetésre: `03a` (`:304`, `:311`, `:328`), `03b` (`:355–357`), `quality-check-plan-test.md:38`, `09` (`:178–182`), `01:37` (törlődik, a `02`-be költözik), `validate-steps.md:192`, `:195`. | `D2`, `D3`, `D7` |
| `P5` | **`git-preflight.py --json`** + a `git-preflight.md` szűkítése (`00`, `01`). | `D7` |
| `P6` | **`cycle-open.py`** + a `01` (BQ2, „Branch létrehozása”, a C. mód ágnyitása), a `report-bug` és a `02:65` tartalék szűkítése. | `D6` |
| `P7` | **`phase-commit.py`** a fázistáblával + a `phase-commit.md` és a `write-boundary.md#wb-check` szűkítése; a `Q5` hatókörének minden lezáró commitja egy hívásra (`01`, `02`, `03a`, `03b`, `04`, `05` — a saját két blokkja is —, `06` záró, `07` — a saját blokkja is —, `08`, `manual-test-plan`, `validate-quick-flow`, `synchronize-cycle`, `report-bug`); a régi próza nem maradhat mellette. | `D8`, `D10` |
| `P8` | **`round-log.py --items-file / --findings-file`**, a régi kapcsolók megszűnése; `validate-loop.md`, `validate-round.md`, `validate-steps.md`; szabály a `file-writes.md`-ben. | `D9` |
| `P9` | **Python-választás és UTF-8:** `install.ps1`, `install.sh`, `install-helper.py` (a `python3 ` előtag cseréje a telepített fában), `python-cmd.md`; a közös UTF-8 a `lang_keys.py`-ban és a 11 scriptben. | `D11` |
| `P10` | **Quick-flow:** `cycle-open.py`, `phase-commit.py` (mindhárom commit, `--message`), `git-preflight.py --json`, `undecided`; a telepített méret mérése mindkét nyelvpáron. | `D12` |
| `P11` | **A kör tesztjei:** `T0/scripts/*` csoport (`tests/lib/t0.py` vagy új modul, a `T0/completeness` bővítése) — csomagonként, a script mellett; T1/T1′ Python-esetek (`@case` azonosítóval, `bats` + Pester); a T3 új `00`-esete és a két válaszlap, a meglévő `00` válaszlapja az új menetre; a referencia-jegyzék (`--accept`); a `tests/script-calls/baseline-*.txt` újrarögzítése csomagonként; **a kiinduló állapotok újragenerálása a `P2` után** (`Q15`), és a záró futás előtt még egyszer, ha kell. | `D13` |
| `P12` | **A meta-prompt kör-bekezdése** („A promptok aktuális állapota”, a vezérelvvel) **és a záró söprés** (`E15`). A 9. szakasz minden más sora — a meta-prompt táblasorai is — a saját csomagja commitjában frissül, mindkét nyelven (a tábla „Csomag” oszlopa). **A termék szövegében** nincs „B-minta”, „B kör” vagy „próza”: „néhány kérdés és egy javasolt értékes tábla, egy jóváhagyással”. | — |

## 6. Elfogadási próbák

- **`E1`** Az új T3-eset (`00-project-setup.mag`) zöld a `claude`-on mind a négy nyelvpáron: a felhasználói válaszok száma legfeljebb 8 (a mag legfeljebb 6 + a tábla egy jóváhagyása + tartalék); a `conventions.md`-ben a formátum-jelölő áll, a HTTPS és az értesítés sora `undecided`, az ágnév sablon-alakú, `Alapértelmezett flow` nincs; a `00` kapui zöldek (`sonar_common.py check`, `run-tests.py --deploy-state --allow-undecided`, `--table-source conventions --lint`), kapcsoló nélkül a `--deploy-state` `exit 2`; a záró üzenet a két nyitott sort a pótlás parancsával sorolja; commit, tiszta fa.
- **`E2`** Az `undecided` mezőt olvasó script nem talál ki értéket: `exit 2`, az üzenet a mezőt, a javaslatot és a `/as-project-setup <szakasz>` parancsot nevezi (T0: `phase-close.py` a PR submission-nel, `run-tests.py --deploy-state` a HTTPS-sel, `ci-run-review-merge.sh --local --dry-run` a `Skip PR validation if unchanged`-dzsel); a **próba-telepítés** `undecided` / `needed` / `planned` állapotánál a `run-tests.py --sandbox` kimondott kihagyással `exit 0`; a `ready` állapot mód nélkül ellentmondásként `exit 2`.
- **`E3`** Formátum-jelölő nélküli `conventions.md` mellett a `main-ahead-check.py` `exit 1` a `/as-project-setup frissítés` paranccsal — a fő ágon `--skill as-add-cycles`-szal, `--skill as-merge`-dzsel, `--skill as-report-bug`-gal és CI-ben is (T0); a `frissítés` egy régi fixture-állapoton kézzel kipróbálva (a Naplóba): egy jóváhagyás, a jelölő beírva, a flow-mező törölve, a deploy-értékek literálra, az ágnév sablonra írva.
- **`E4`** `cycle-open.py --next` két, csak a távolin foglalt szám mellett a helyes következőt adja; `--create` a négy mappanév-alakot és a sablon szerinti ágnevet adja (`--jira`-val is), a saját ágat folytatásként ismeri fel, meglévő mappához számítás nélkül ágat nyit, a 244 bájt fölötti nevet és a nem sablon-alakú szabályt elutasítja; No-VCS alatt `vcs: none` (T0).
- **`E5`** grep a telepített és a forrás-skillekre: `git switch -c` parancs-alakban (kódblokkban vagy backtickben, utána ágnévvel) csak a `00`-ban (`feature/project-setup`) marad — a tiltó említések (`git-preflight.md`, `01-add-cycles.md` resume-szabálya) nem találatok; ciklusmappát lezáró kézi `git add`/`git commit` nem marad — kivétel a `06` task-commitja, a `09` család, a `00` és a `report-alespec-issue`; a `phase-commit.md`-ben a „régi telepítés … kimarad” mondat nincs.
- **`E6`** `git-preflight.py --json` a négy ágat (fő ág, saját ciklus, idegen ciklus, leválasztott worktree), a piszkos fát, a push-olatlan commitot és a `main_fresh`-t helyesen jelzi, és nem húz; a `main-ahead-check.py` a `suspended.md`-t `exit 1`-gyel jelzi `--skill as-merge-deploy-test`-tel és No-VCS projektben `--cycle`-lel is; a `report-bug` felfüggesztett ciklus mellett nem áll meg (T0).
- **`E7`** Egy backticket, `$`-t és idézőjelet tartalmazó `JAVÍTVA:` sor és egy `wontfix` sor a `round-log.py fix --items-file` után sértetlenül áll a riportban; a régi `--item` kapcsoló hibát ad (T0).
- **`E8`** `phase-commit.py`: a fázistábla minden sora a várt utakat stage-eli és a várt üzenettel commitol (a `phase-close` farkával, ahol kell; a `08`, a `validate-quick-flow` és a `quick-flow-impl` sorában a verzió-bélyeggel); `OUTSIDE` mellett `exit 1`, commit nélkül; `--keep` után zöld; hiányzó `secrets-check.py` mellett `exit 2` (T0).
- **`E9`** A Python-választás T1/T1′-esetei zöldek (a 3.8-as csonk elutasítva, a `py -3` választva); a telepített fában csak a kiválasztott előtag áll (T0); a 11 termék-script `PYTHONIOENCODING=cp1252` alatt nem dob `UnicodeEncodeError`-t (T0).
- **`E10`** A telepített `as-quick-flow` legfeljebb 445 sor mindkét prompt- és projekt-nyelven (ma 442/444).
- **`E11`** grep: `f_default_flow`, `Alapértelmezett flow`, `Default flow`, `Flow-választás`, `Flow selection`, `flow-kerdes`, valamint a régi deploy-értékek literál-alakban, backtickkel (`` `under construction` ``, `` `még nincs kitalálva` ``, `` `not decided yet` ``, `` `homokozó` ``, `` `helyi klaszter` ``, `` `local cluster` ``) nem marad a `prompts/`, a `docs/` és a `tests/answers/` alatt.
- **`E12`** A `lang-parity-check.py` (alap és `--strict`), a `product-text-check.py --check`, a `docs-tree-check.py` és az `improvement-status.py --check` zöld; a T0 (a referencia-jegyzék szándékolt eltéréseivel, `--accept`) zöld — a `T0/states/*` a `P1` és a `P2` utáni újragenerálás között várhatóan piros, a Naplóban megnevezve (`Q15`).
- **`E13`** grep: a `00` (hu, en) megállási szabályai között áll a nem konvenció jellegű kérés elutasítása a `/as-add-cycles` / `/as-quick-flow` irányával; az `E1` esetében a válaszlap hatókörön kívüli kérése után a munkafában nincs új forrásfájl.
- **`E14`** grep: a `02` (hu, en) kérdezési körében áll a deploy-figyelmeztetés (`undecided` / `needed` / `planned`) javaslattal és a `/as-project-setup deploy` paranccsal; T0: a `main-ahead-check.py --skill write-spec` a nem kész deploy-állapotnál `exit 0` mellett a figyelmeztető sort adja (mező, állapot, javaslat, parancs); a `cycle-open.py`, a `phase-commit.py` és a `main-ahead-check.py` **minden nem-nulla kilépésének** üzenete tartalmaz egy javaslatot és egy kimásolható parancsot (`/as-…` / `$as-…`, `--keep` vagy a script hívása).
- **`E15`** Záró söprés (grep a `docs/{hu,en}`, a `README.md`, a `README-HU.md` és az `ale-spec-directory-structure.md` fölött), nulla találat: a megszűnt `round-log` kapcsolók (`--item `, `--finding `, `--wontfix`, `--dod `); `Számozás branch-scannel` / `Numbering by scanning branches`; a régi deploy-értékek **literál-alakban, backtickkel** (`` `kész` ``, `` `under construction` ``, `` `még nincs kitalálva` ``, `` `not decided yet` ``, `` `homokozó` ``, `` `helyi klaszter` ``, `` `local cluster` ``); a régi, egymezős próba-telepítés (`` `Próba-telepítés` ``, `` `Próba-telepítés: ``, `` `Trial deploy` ``, `` `Trial deploy: `` — az új `Próba-telepítés állapota` / `módja` nem találat); `Alapértelmezett flow` / `Default flow`. A megmaradó szövegbeli „homokozó” / „helyi klaszter” (a próba-cél leírása) nem találat. A `git branch -a --list` és a „régi telepítés … kimarad” mondatot az `E5` méri a `prompts/` alatt. Mellette: a 9. szakasz minden sora a csomagja commitjában átvezetve (a Naplóban csomagonként megnevezve).

### 6.1 Tesztelés

A kör a projekt-beállítást, minden fázis belépőjét és zárását, a quick-flow-t, a validálás naplózását, a telepítőket, a CI-út scriptjét és több scriptet módosít, ezért a számolt hatókör a **teljes mátrix**: `run-framework-test.py --auto --dry-run --plan <lista>` (2026-10-12) → 998 eset, becsült ~50 perc — 24 skillből 24 érintett, és a közös ág `main`-hez mért diffje az A és a B kör fájljait is tartalmazza. `type: auto` mellett a terv saját hatóköre a T0/T1/T1′; a `paths:` a számolt hatókört bővíti, amely itt a teljes mátrix; az új T3-eset négy nyelvpárral ehhez jön. **A Felhasználó döntése** szerint (`Q8`, és a `../prompt.md` / A kör: a T2/T3 és a teljes futás a munka végén, egyszer) a végrehajtás alatt csomagonként csak a T0 (benne az új `T0/scripts/*` csoport, token nélkül) és a gyors ellenőrzések futnak; a T1/T1′ a `P9` után. **A kiinduló állapotok újragenerálása** (`make_states.py --from 00-project-setup`, hu + en — a formátum-jelölő, a literálok és a commit-alak miatt **minden** állapot elavul) **a `P2` után** fut (`Q15`; a `T0/states/*` a `P1` és eközött piros), és a záró futás előtt még egyszer, ha a `P4`–`P10` újra elavulttá teszi őket. A T3 új esete (`00-project-setup.mag`) a négy kör végi közös futásban fut. Felmentett skip nincs.

```framework-test
# új fájlok, a kör hozza létre: prompts/scripts/{cycle-open,git-preflight,phase-commit}.py,
# tests/answers/00-project-setup-mag.{hu,en}.md, a T0/scripts esetek modulja
type: auto
paths:
  - prompts/skills-hu/00-project-setup.md
  - prompts/skills-en/00-project-setup.md
  - prompts/lang/hu/00-project-setup.md
  - prompts/lang/en/00-project-setup.md
  - prompts/skills-hu/01-add-cycles.md
  - prompts/skills-en/01-add-cycles.md
  - prompts/lang/hu/01-add-cycles.md
  - prompts/lang/en/01-add-cycles.md
  - prompts/skills-hu/02-write-spec.md
  - prompts/skills-en/02-write-spec.md
  - prompts/skills-hu/03a-write-code-plan.md
  - prompts/skills-en/03a-write-code-plan.md
  - prompts/skills-hu/03b-write-test-plan.md
  - prompts/skills-en/03b-write-test-plan.md
  - prompts/skills-hu/04-write-tasks.md
  - prompts/skills-en/04-write-tasks.md
  - prompts/skills-hu/05-analyze.md
  - prompts/skills-en/05-analyze.md
  - prompts/skills-hu/06-implement.md
  - prompts/skills-en/06-implement.md
  - prompts/skills-hu/07-validate.md
  - prompts/skills-en/07-validate.md
  - prompts/skills-hu/08-doc-sync.md
  - prompts/skills-en/08-doc-sync.md
  - prompts/skills-hu/09-merge-deploy-test.md
  - prompts/skills-en/09-merge-deploy-test.md
  - prompts/skills-hu/09a-create-pr.md
  - prompts/skills-en/09a-create-pr.md
  - prompts/skills-hu/09b-merge.md
  - prompts/skills-en/09b-merge.md
  - prompts/skills-hu/manual-test-plan.md
  - prompts/skills-en/manual-test-plan.md
  - prompts/skills-hu/quick-flow.md
  - prompts/skills-en/quick-flow.md
  - prompts/lang/hu/quick-flow.md
  - prompts/lang/en/quick-flow.md
  - prompts/skills-hu/validate-quick-flow.md
  - prompts/skills-en/validate-quick-flow.md
  - prompts/skills-hu/synchronize-cycle.md
  - prompts/skills-en/synchronize-cycle.md
  - prompts/skills-hu/report-bug.md
  - prompts/skills-en/report-bug.md
  - prompts/lang/hu/report-bug.md
  - prompts/lang/en/report-bug.md
  - prompts/shared-hu/git-preflight.md
  - prompts/shared-en/git-preflight.md
  - prompts/lang/hu/git-preflight.md
  - prompts/lang/en/git-preflight.md
  - prompts/shared-hu/context-check.md
  - prompts/shared-en/context-check.md
  - prompts/lang/hu/context-check.md
  - prompts/lang/en/context-check.md
  - prompts/shared-hu/phase-commit.md
  - prompts/shared-en/phase-commit.md
  - prompts/shared-hu/write-boundary.md
  - prompts/shared-en/write-boundary.md
  - prompts/lang/hu/write-boundary.md
  - prompts/lang/en/write-boundary.md
  - prompts/shared-hu/validate-loop.md
  - prompts/shared-en/validate-loop.md
  - prompts/shared-hu/validate-round.md
  - prompts/shared-en/validate-round.md
  - prompts/shared-hu/validate-steps.md
  - prompts/shared-en/validate-steps.md
  - prompts/shared-hu/file-writes.md
  - prompts/shared-en/file-writes.md
  - prompts/shared-hu/python-cmd.md
  - prompts/shared-hu/quality-check-plan-test.md
  - prompts/shared-en/quality-check-plan-test.md
  - prompts/shared-en/python-cmd.md
  - prompts/lang/status-keys.json
  - prompts/lang/hu/descriptions.json
  - prompts/lang/en/descriptions.json
  - prompts/lang/hu/argument-hints.json
  - prompts/lang/en/argument-hints.json
  - prompts/scripts/cycle-open.py
  - prompts/scripts/git-preflight.py
  - prompts/scripts/phase-commit.py
  - prompts/scripts/main-ahead-check.py
  - prompts/scripts/round-log.py
  - prompts/scripts/doc_parsers.py
  - prompts/scripts/lang_keys.py
  - prompts/scripts/phase-close.py
  - prompts/scripts/cycle-status.py
  - prompts/scripts/notify.py
  - prompts/scripts/version-bump.py
  - prompts/scripts/run-tests.py
  - prompts/scripts/analyze-gate-check.py
  - prompts/scripts/validate-gate-check.py
  - prompts/scripts/report-gate-check.py
  - prompts/scripts/pr-round.py
  - prompts/scripts/sonar_common.py
  - prompts/scripts/static-checks.py
  - prompts/scripts/alespec-issue.py
  - prompts/scripts/alespec-version.py
  - prompts/scripts/local-tls.py
  - prompts/scripts/roadmap-close.py
  - prompts/scripts/roadmap-merge.py
  - prompts/scripts/secrets-check.py
  - prompts/scripts/worktree-setup.py
  - prompts/scripts/write-scope-check.py
  - prompts/scripts/install-helper.py
  - prompts/scripts/lang-parity-check.py
  - prompts/ci/ci-run-review-merge.sh
  - install.ps1
  - install.sh
  - tests/lib/t0.py
  - tests/lib/t3cases.py
  - tests/bats/install.bats
  - tests/pester/install.Tests.ps1
  - tests/golden/manifest.txt
  - tests/script-calls/baseline-en-hu.txt
  - tests/script-calls/baseline-hu-hu.txt
  - tests/answers/00-project-setup.hu.md
  - tests/answers/00-project-setup.en.md
  - tests/answers/00-project-setup-mag.hu.md
  - tests/answers/00-project-setup-mag.en.md
  - tests/states
  - docs/hu
  - docs/en
  - README.md
  - README-HU.md
  - ale-spec-directory-structure.md
  - improvements/meta-improve-prompts.md
  - improvements/framework-development.md
extra: []
skip_exemptions: []
refresh_states:
  - after-00
  - after-01
  - after-02
  - after-03a
  - after-03b
  - after-04
  - after-05
  - after-06
  - after-07
  - after-08
  - after-09
  - after-qf
```

## 7. Napló

- 2026-10-11 — vázlat a spec-kit elemzés roadmapjából (C kör).
- 2026-10-12 — `Vázlat` → `Specifikáció alatt`; a 2. szakasz újramérve az `f2d2e56`-on (új leletek: a `01`/`02` csak a git-szakaszt olvassa; az `Alapértelmezett flow` mezőt senki nem olvassa; a `conventions.md`-ben nincs formátum-jelölő; a kézi lezáró commitok; a csendes kihagyás csak a `phase-commit.md`-ben; a valódi Python-minimum 3.9; cp1252-hibák). A vázlat `D2`/`D3`-ja (`később` érték, a felelős fázis saját kérdése) a Felhasználó jelzésére a B kör mintájára cserélve (`Q2`); a kör nem visszafelé kompatibilis (`Q3`). `Q1`–`Q8` egyenként, `FT-01`–`FT-09` egy jóváhagyásban lezárva. Felvétel: `d1ee425`.
- 2026-10-12 — validálás (`-validation.md`, részletes): 24 lelet — 19 javítható (átvezetve), 5 döntés kell → `Q9`–`Q13` a Felhasználóval egyenként lezárva. A legnagyobb változások: a „még nincs eldöntve” angol literál lett (`undecided`), a deploy öt állapottal, két mezőn; a fázisok megállása a belépő scriptbe került (skill → szükséges mezők tábla) a skillek szövege helyett; a `phase-commit.py` fázistáblája; a sablon-alakú ágnév; a telepítő írja be a Python-parancsot. Új vezérelv a Felhasználótól: minden üzenet és kérdés ajánlással és a pontos lépéssel. Köztes commit: `ea65ed5`.
- 2026-10-12 — validálás, 2. kör (`-validation.md`, „2. kör”): 17 lelet — 15 javítható (átvezetve: a deploy-megfeleltetés, a szöveges olvasók a `P4`-ben, a `lang-parity-check.py` táblái, a script-hívások rögzített kimenete, a teljes fázistábla, a skill → szükséges mezők tábla, a `main-ahead-check.py` No-VCS útja és a `report-bug`, a `02` figyelmeztetésének forrása, az `E2`/`E14` mérhetősége, a `sonar_common`, a számok, a `-tasks.md`, a 9. szakasz deploy-literáljai, a `paths:`), 2 döntés kell → `Q14`, `Q15`. Köztes commit: `1d30e67`.
- 2026-10-12 — validálás, 3. kör (szűkített: a 2. kör óta új részek): 10 lelet, mind javítható, átvezetve (a próba-cél csak `ready` mellett; a `needed` módja `—`; a hiányzó deploy-mező; a skill-tábla `write-spec`, `write-test-plan`, `doc-sync`, `merge-deploy-test` sora; a fázistábla `05`, `08`, `validate-quick-flow`, `synchronize-cycle` sora; a `report-bug` mondata) → `Végrehajtásra kész`.
- 2026-10-12 — a Felhasználó kérdésére („a dokumentáció frissítése mindenhol szerepel benne?”): a doksi ütemezése a kör szabályához igazítva (a csomag commitja viszi, a 9. szakasz új „Csomag” oszlopa; a `P12`-ben csak a meta-prompt és a záró söprés), új `E15` záró söprés → szűkített újravalidálás (`-validation.md`, „Újravalidálás: dokumentáció”): 10 lelet, mind javítható, átvezetve (a meta-prompt sorai is csomagonként, a B kör mintájára; hiányzó helyek a `skills-and-agents`, `conventions`, `ale-spec-directory-structure`, `full-flow`, `alespec-sdlc` és `living-docs` oldalon; két téves csomag-hozzárendelés; az `E15`/`E11` literál-alakú söprése és teljes listája) → `Végrehajtásra kész`.
- 2026-10-12 — **`P1` kész:** a deploy két állapot-mezője öt angol literállal (`Deploy állapota`, `Próba-telepítés állapota` + külön `Próba-telepítés módja`: `sandbox` · `local-cluster`) a közös olvasóban (`doc_parsers.deploy_state`: a hiányzó mező hiba, nem következtetés; `trial_target` csak `ready` mellett; `open` a nem kész állapotokra); az `undecided` közös olvasója (`UNDECIDED_FIELDS`, `SKILL_REQUIRED_FIELDS`, `undecided_fields`, `stop_if_undecided`); a script-olvasók megállása (`phase-close`, `notify`, `version-bump`, `run-tests --deploy-state` + `--allow-undecided`, `analyze-`/`validate-`/`report-gate-check`, `sonar_common ci-mode` + `--allow-undecided`, `static-checks` és a Sonar mód: a mag nem lehet `undecided`, `alespec-issue`, `ci-run-review-merge.sh` CE-PRE); `cycle-status` nem bukik, kimondja. `f_default_flow` és a `Flow-választás` alszakasz törölve, a deploy-kulcsok (`deploy_*`, `trial_*`, `f_trial_deploy`) cseréje, `f_conventions_format` felvéve; `lang-parity-check.py`: a `LITERAL_CHECK_EXEMPT` szűkült, a `co_`/`gp_`/`pcm_` előtag felvéve. **Eltérés a listától:** a deploy-literálok szöveges olvasói (`01:37`, `03a`, `03b`, `09`, `validate-steps.md`, `quality-check-plan-*`, `validate-quick-flow`) és a sablon deploy-sorai már itt átírva, mert a `<status:deploy_*>`/`<status:trial_*>` tokenek törlése nélkülük törte volna a telepítést; a `P4`-ben ezekből a `01:37` áthelyezése és a `02` figyelmeztetése marad. Doksi: a 9. szakasz `P1` sorai (27 fájl), a meta-prompt `7/u`, `analyze-gate-check`, `run-tests`, `doc_parsers`, `cycle-status` sora. Próbák: paritás (alap, `--strict`), termék-szöveg, doksi-fa zöld; T0: csak a referencia-jegyzék (szándékolt: a scriptek és a beemelt blokkok változása → `--accept`, 144 kombináció) és a `T0/states/after-00` (a régi `conventions.md` — `Q15`, a `P2` utáni újragenerálásig piros) — az `after-02` a B kör óta elavult (`Kapu:` sor), szintén az újragenerálás javítja; a script-hívások kimenete újrarögzítve.
- 2026-10-12 — **`P2` kész:** a `00` rövid beállítása (hu, en): javaslatok a repó build-, CI- és csomagkezelő-fájljaiból; a mag legfeljebb 6 kérdés a közös kérdés-alakkal és kérdezési körrel (`questions.md#questions-form`, `#questions-round` beemelve) — git az ágnév-sablonnal és az access-próbával, tech stack, teszt-stack, teszt-futtatás, Sonar, statikus és biztonsági ellenőrzések; a többi mező egy javasolt értékes táblában (`T01`–`T13`), egy tételes jóváhagyásra, bármelyik sorra `undecided`; a próbák a jóváhagyás után; a „Kérdezési szabályok”, a minőségellenőrzés (az `undecided` sor elfogadva, a mag nem lehet az) és a záró üzenet (a nyitott sorok a pótlás parancsával) átírva. A sablon: a formátum-jelölő (`Konvenciók formátuma: 2`), a sablon-alakú ágnév, az `undecided` a nem-mag mezők jegyzetében. **Mellékjavítás:** a `https_everywhere` és a `version-bump.py` mező-olvasója a sablon `_(…)_` jegyzetét levágja (a kitöltetlenül hagyott jegyzet eddig ismeretlen értéknek tűnt). A T3: a `00` válaszlapja (hu, en) az új menetre (mag + egy tábla-jóváhagyás), a `00` esete a formátum-jelölőt is méri. Doksi: a 9. szakasz `P2` sorai (13 fájl), a meta-prompt `00` sora. Próbák: paritás, termék-szöveg, doksi-fa zöld; T0-ban csak a referencia-jegyzék és az elavult állapotok. A kiinduló állapotok újragenerálása (`make_states.py --from 00-project-setup`, hu + en) elindítva; az eredménye külön commitban.
- 2026-10-12 — **`P3` kész:** a `00` „Újrafuttatás” szakaszában a szakasz-argumentumok listája (a fázisok megállási üzeneteinek parancsai) és a `frissítés` / `update` ág (mindkét szót elfogadja): a meglévő értékek egy táblában, egy jóváhagyással az új alakra — a deploy-literálok megfeleltetése (`LSK3-D2`), a sablon-alakú ágnév, a flow-mező törlése, a jelölő —, a próbák csak a megváltozott sorokra; a régi alak (`secrets/`, `central`) átvezetése ugyanitt. Hatókör-őr a megállási szabályok között. `argument-hints.json`, `descriptions.json` (hu, en). Doksi: `upgrade.md` (új sor és új hibaelhárítási sor), `full-flow.md` (a `00` példája argumentum nélkül), `skills-and-agents.md`, `conventions.md`, `ale-spec-directory-structure.md`, a meta-prompt `00` sora. A `frissítés` kézi próbája (`E3`) a munka végi közös futás előtt, egy régi állapoton — a Naplóba akkor.
- 2026-10-12 — **`P4` kész:** a `main-ahead-check.py` a fázis belépője, négy lépésben: (1) a formátum-jelölő minden kivétel előtt (CI, No-VCS, fő ág, `EXEMPT`; kivétel csak a `project-setup`, a `cycle-status` figyelmeztet), (2) a felfüggesztett ciklus (CI-ben és No-VCS-ben is, `--cycle`-lel), (3) a skill szükséges nem-mag mezői (`SKILL_REQUIRED_FIELDS`), a `write-spec` nem kész deployra `⚠` sort ír `exit 0`-val, (4) a mai előresietés; az (1)–(3) a `--conventions` alapján, git nélkül is. A `context-check.md` (hu, en) egy hívásra szűkült, a felfüggesztés prózája kiesett; a `report-bug` az (1) lépést hívja; a `02` (hu, en) kérdezési körében a deploy-kérdés (`1/c`), a `01:37` emlékeztetője törölve. A deploy-literálok szöveges olvasói már a `P1`-ben (lásd ott). Új T0-csoport: `tests/lib/t0scripts.py` (`T0/scripts/*`, 14 eset: a belépő régi formátummal `add-cycles` / `merge` / `report-bug` / CI alatt, felfüggesztés gittel és No-VCS-ben, `report-bug` felfüggesztett ciklus mellett, `undecided` szükséges mező, a `write-spec` figyelmeztetése; az olvasók: `phase-close` a `PR submission`-nel, `--deploy-state` a HTTPS-sel és `--allow-undecided`-del, a próba-telepítés ellentmondása, `--sandbox` `needed` / `planned` mellett, a `ci-run-review-merge.sh --local --dry-run` a `Skip PR validation if unchanged: undecided`-del) — mind zöld. Doksi: a 9. szakasz `P4` sorai (13 fájl), a meta-prompt `main-ahead-check`, `context-check`, `03b` sora. A futás közben a `/tmp` kvótája betelt a korábbi futások ~3650 megmaradt munkamappájától; a 90 percnél régebbieket töröltem.
- 2026-10-12 — **`P5` kész:** új `git-preflight.py --json [--cycle]` (a No-VCS jelölő, a worktree, a HEAD négy állapota, a piszkos fa, a push-olatlan commit, a `main_fresh` a `git fetch` után, a PW4 eszköz-mappa; `next` + `message` javaslattal és paranccsal; nem húz, nem vált ágat); a `git-preflight.md` (hu, en) egy hívásra és a `next` szerinti táblára szűkült, a PW3/PW5 szöveg marad; az `01` BQ3-bekezdése a `head` mezőre mutat. **Javítás a próbán:** a `tools_present` csak akkor mér, ha a script ugyanannak a tárolónak egy worktree-jéből fut (különben hamis `tools-missing`). T0: `T0/scripts/git-preflight/branches` (fő ág friss / elavult → `pull`, a HEAD nem mozdul; push-olatlan commit; piszkos fa; saját és idegen ciklus; linked worktree leválasztott HEAD-del) és `/no-vcs` — zöld. Doksi: a 9. szakasz `P5` sorai (9 fájl; a README a települő scriptek számát +1-gyel), a meta-prompt `git-preflight.md` sora és az új `git-preflight.py` sor. A script-hívások kimenete újrarögzítve (az új script `--help`-je).
- 2026-10-12 — **`P6` kész:** új `cycle-open.py` (`--next`: helyi és távoli ágak — `git ls-remote`, hálózati hibánál figyelmeztetés —, `specs/`, roadmap; `--create`: a négy mappanév-alak, sablon szerinti ágnév `<jira>`-val, folytatás, meglévő mappához számítás nélküli ágnyitás, No-VCS, 244 bájt; minden hibaüzenet javaslattal és paranccsal). Az `01` (hu, en) BQ2-szakasza és az A/B/C mód ágnyitása, a `report-bug` 4–5. pontja, a `02` tartaléka és a PW3 B ága a scriptre szűkült; az `01` maradék `git switch -c` említései az ágnyitásra mutatnak (a tiltó alakok maradnak). **Javítás a próbán:** a mezőnév után álló zárójeles jegyzetet (`Branch-elnevezési stratégia (BD8)`) a script olvasója eddig nem tűrte — a sablon csendben alapértelmezésre esett. T0: `T0/scripts/cycle-open/*` (5 eset: két csak távoli szám, a négy mappanév-alak, folytatás, meglévő mappa, rossz név, 244 bájt, `--jira`, nem sablon-alakú szabály, No-VCS) — zöld. Doksi: a 9. szakasz `P6` sorai (11 fájl; a README a scriptek számát +1-gyel), a meta-prompt `01` sora és az új `cycle-open.py` sor. A script-hívások kimenete újrarögzítve.
- 2026-10-12 — **A kiinduló állapotok újragenerálva** (`make_states.py --from 00-project-setup`, hu + en, valódi `claude`-futás, `Q15`): mind a 12 lépés mindkét nyelven zöld (00 81–100 s … 08 333–452 s). A lánc a `P2` utáni indítás alatt a `P3`–`P6` promptjaival futott tovább (a telepítés lépésenként a munkafából). Utána a `T0/states/*` 24 esete zöld. A záró futás előtt — ha a `P7`–`P10` újra elavulttá teszi őket — még egyszer.
- 2026-10-12 — **`P7` kész:** új `phase-commit.py` a fázistáblával (`LSK3-D8`, 20 sor; az írási határ, a titok-védelem, a `cycle-status.md`, a stage és a commit a pontos üzenettel, önellenőrzés, a fő ágon megáll, a `phase-close.py` farka; hiányzó keret-script → `exit 2`). **Eltérés a listától:** `--no-close` kapcsoló a hurok feladó ágára (`05` FAIL) és a `synchronize-cycle` 4. lépésére (ott a záró üzenet a helyzet szerint három ágú, a commit előtte történik); a `synchronize-cycle` sora a `suspended.md`-t maga törli. A záró üzenet sablonjai (`lang/{hu,en}`: `01` ×2, `02`, `03a`, `03b`, `04`, `05`, `06`, `07` ×2, `08`, `validate-quick-flow`, `report-bug` ×2) a `phase-close.py` helyett a `phase-commit.py`-t hívják; a kézi commit-blokkok kiestek (`01` A/B/C, `05` ×2, `06` záró, `07`, `08`, `manual-test-plan`, `validate-quick-flow`, `synchronize-cycle`, `report-bug` ×4); a `phase-commit.md` egy hívásra és a kilépő kódokra, a `write-boundary.md#wb-check` az `OUTSIDE` két útjára szűkült; a „régi telepítés … kimarad” mondat megszűnt (`LSK3-D10`). **A `P6` hibája, itt javítva:** a `cycle-open.py` `metavar`-ja (`NÉV`) a nyelvi táblán kívül állt — a `T0/static/script-messages` a `P6` commitjában piros volt, a commit előtti futásban nem vettem észre (csak a `T0/scripts` sorait néztem). T0: `T0/scripts/phase-commit/*` (a tábla 9 sora, `OUTSIDE` → `exit 1` commit nélkül és `--keep` után zöld, No-VCS, hiányzó `secrets-check.py` → `exit 2`, quick-flow `--message`) — a teljes T0 zöld. Doksi: a 9. szakasz `P7` sorai (11 fájl), a meta-prompt `write-scope-check`, `phase-close`, `secrets-check`, `phase-commit.md`, `write-boundary.md` sora és az új `phase-commit.py` sor. A script-hívások kimenete újrarögzítve.
- 2026-10-12 — **`P8` kész:** `round-log.py close --findings-file` (findings, dod, steps, notes, decision) és `fix --items-file` (items, wontfix); a régi `--item`, `--wontfix`, `--finding`, `--dod` megszűnt — a hívásuk `exit 1`, az új alak javaslatával; a táblacellában a `|` escape-elve, a sortörés szóköz. A `validate-loop.md` (8. lépés), a `validate-round.md` (`close`) és a `validate-steps.md` (hu, en) a JSON-fájlt a fájl-író eszközzel a kör mappájába íratja (`round-NN/fix-items.json`, `round-NN/close.json`); a javító ágensek `JAVÍTVA:` / `FIXED:` kimeneti alakja nem változott. Új szabály a `file-writes.md`-ben: ágensből vagy repóból jött szabad szöveg nem kerül shell-argumentumba. T0: `T0/scripts/round-log/items-file` (backtick, `$`, idézőjel és `wontfix` sértetlenül a riportban; a régi `--item` hibát ad) — a teljes T0 zöld. Doksi: a 9. szakasz `P8` sorai (9 fájl), a meta-prompt `round-log`, `file-writes` sora. A script-hívások kimenete újrarögzítve.
- 2026-10-12 — **`P9` kész:** az `install.sh` a `python3`-at futtatva, verzióval ellenőrzi (≥ 3.9; hiány / túl régi → hiba a minimum megnevezésével); az `install.ps1` `Select-Python`-ja futtatva próbálja a jelölteket, és az első ≥ 3.9-est választja. **Eltérés a listától:** a sorrend Windowson `py -3` → `python` → `python3`, **más rendszeren** `python3` → `python` → `py -3` — különben a Linuxon futó Pester-képben a `.ps1` `python`-t választana, és a `.ps1` / `.sh` bájtra azonos fája (T1′) eltérne. Az `install-helper.py --python-cmd` a telepített fában a `python3 <scripts>/` előtagot a választottra cseréli (a `.ps1` csak `python3`-tól eltérő választásnál adja át); a forrás nem változik. A `lang_keys.py` importja UTF-8-ra állítja a kimenetet (`errors="replace"`), ha a konzol nem az — a 11 termék-script és az új scriptek `cp1252` alatt sem buknak; a `python-cmd.md` tartalék lett. Próbák: T1 (210 eset) és T1′ (77 eset) zöld — új: `T1-062` (Python nélkül / nem futtatható), `T1-063` (3.8 elutasítva), `T1-064` (a választott előtag a telepített fában; T1′-ben `py -3` csonkkal); T0: `T0/scripts/install/python-prefix`, `T0/scripts/encoding/cp1252` — a teljes T0 zöld. Doksi: a 9. szakasz `P9` sorai (9 fájl; a README-kbe előfeltétel-sor), a meta-prompt `python-cmd` sora.
- 2026-10-12 — **`P10` kész:** a quick-flow (hu, en) a munkafát a `git-preflight.py --json`-nal nézi, a ciklusszámot és az ágat a `cycle-open.py`-jal kapja (`--next`, `--create --flow quick-flow`), mindhárom commitja egy-egy `phase-commit.py` hívás (`quick-flow-1`, `quick-flow-2`, `quick-flow-impl`, `--message` a `conventions.md` formátumával; a záró üzenet a `quick-flow-impl` hívás kimenete); az `undecided` mezőt a belépő (`context-check`) állítja meg. A BQ2-leírás, a kézi `git add` / `git commit` és a „rövid munkafa-ellenőrzés” jegyzete kiesett. **A telepített `as-quick-flow` (`E10`): 439 (hu projekt) / 441 (en projekt) sor mindkét prompt-nyelven** — a korlát 445, a mostani mérés előtt 442/444 volt. Doksi: `lightweight-flow.md` (hu, en), a meta-prompt quick-flow sora. A teljes T0 zöld.
- 2026-10-12 — **`P11` kész:** a `T0/scripts/*` csoport (`tests/lib/t0scripts.py`, 33 eset, csomagonként a script mellett: a belépő, az `undecided` és a deploy olvasói, a CI-út, a `git-preflight`, a `cycle-open`, a `phase-commit`, a `round-log`, a telepített Python-előtag, a `cp1252`); a `T0/completeness` a `REQUIRED_SCRIPT_CASES` scriptjeinek esetét is halmazként méri; T1/T1′: `T1-062`–`T1-064` (a `P9`-ben); a T3 új esete, `00-project-setup.mag` (`EXTRA`, a `Step` `variant` mezőjével) és a két válaszlapja (a mag hat válasza, a hatókörön kívüli kérés, egy tábla-jóváhagyás két `undecided` sorral — összesen 8 válasz); a meglévő `00` válaszlapja a `P2`-ben íródott át; a kiinduló állapotok a `P2` után újragenerálva (`ed1dc00`). **A második újragenerálás nem kellett:** a `P4`–`P10` után a `T0/states/*` mind zöld (a kapuk a régi állapotokon is átmennek), a záró közös futás előtt újra mérendő. A script-hívások kimenete csomagonként újrarögzítve. A `framework-development.md` 6.1 (T0 sor) és 6.8 (új script esete). A teljes T0: 205 eset zöld. A T3 új esete a négy kör végi közös futásban fut.

## 8. Végrehajtási utasítás

Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8` → `P9` → `P10` → `P11` → `P12`. A `P1` adja az olvasókat, a literálokat és a kulcsokat, amelyre a `P2`–`P4` épít; a `P5`–`P7` scriptjei előbb készülnek el a T0-esetükkel együtt (a `P11` T0-része csomagonként, a script mellett), és csak utána szűkül a próza. Csomagonként commit, mindkét nyelvi fán egyszerre; **a csomag commitja a hozzá tartozó dokumentációt is viszi** (a 9. szakasz „Csomag” oszlopa szerint, mindkét nyelven) — a doksi nem gyűlik a végére; az új scriptek üzenetei a nyelvi tábla `ui` részéből jönnek (előbb a kulcs, utána a kiírás), és **minden megállás és figyelmeztetés javaslatot és pontos parancsot ad** (vezérelv). A `P7` után a `Q5` hatókörében minden lezáró commit egy `phase-commit.py` hívás; a régi próza nem maradhat mellette. Csomagonként: paritás (alap, `--strict`), termék-szöveg, doksi-fa, T0 (a jegyzék szándékolt eltérése → `--accept`, a Naplóban megnevezve); a `P10` után a quick-flow mérete. **A `P2` után** a kiinduló állapotok újragenerálása (`make_states.py --from 00-project-setup`, hu + en; `Q15`), a `T0/states/*` addig piros. A T2/T3, a szükség szerinti második újragenerálás és a kör `--auto --plan` futása a munka végén, a négy kör közös futásában.

## 9. Dokumentáció

Mérve (grep a `docs/{hu,en}`, a nyitólapok, az `ale-spec-directory-structure.md`, a `framework-development.md` és a meta-prompt fölött, 2026-10-12, a validálás kiegészítésével): `as-project-setup`, `Default flow` / `Alapértelmezett flow`, `ciklusszám` / `cycle number`, `git switch -c`, `fázis-záró commit` / `phase-close`, `preflight`, `round-log`, `--item`, `write-scope-check`, `suspended.md`, `main-ahead-check`, `under construction` / `még nincs kitalálva`, `python3`, Python / Windows, UTF-8.

| Oldal | Szakasz | Változás | Döntés | Csomag |
|---|---|---|---|---|
| `docs/{hu,en}/quick-start.md` | `/as-project-setup` (`:19`), `Deploy állapota` (`:30`) | a rövid beállítás: mag + egy jóváhagyás, `undecided`, pótlás `/as-project-setup <szakasz>`-szal; a deploy-literál | `D1`, `D2` | `P1`, `P2`, `P4` |
| `docs/{hu,en}/full-flow.md` | `00` és a 4.7 példája (`:225`: `/as-project-setup` argumentum nélkül, a funkció leírása az `01`-be), `01`, `07` (hu `:132` / en `:131`, deploy-állapot és próba-cél), fázis-zárás, `main-ahead-check` | a mag és a tábla; a hatókör-őr; `cycle-open.py`, `phase-commit.py`; a belépő vizsgálatai; a deploy-literál és a próba-cél (`ready`) | `D1`, `D2`, `D4`, `D6`–`D8` | `P1`, `P2`, `P3`, `P4`, `P5`, `P6`, `P7` |
| `docs/{hu,en}/conventions.md` | „Branching stratégia” (ágnév `:33`, preflight `:34`, `:40`, BQ2 `:36`, `:72`, PW3 `:74`), „Fázis-záró commit (PC1)” (`:92`), „Deploy” (`:98`, `:109`, `:113`, `:119`, `:123`, a mód-tábla `:127–130`, `:196`, `:200`), „HTTPS” (`:202`), „Ale-spec hibajelentés” (`:227`) | a sablon-alakú ágnév; a preflight a `git-preflight.py` kimenetére; a számozás a `cycle-open.py`-é; a zárás egy hívás; az `undecided`, a deploy öt literálja és a próba-telepítés két mezője; a formátum-jelölő | `D2`, `D3`, `D6`–`D8` | `P1`, `P2`, `P3`, `P4`, `P5`, `P6`, `P7` |
| `docs/{hu,en}/routes.md` | „Alapértelmezett flow” / „Default flow” (`:21`) | a bekezdés törlése (a mező megszűnik) | `D5` | `P1` |
| `docs/{hu,en}/quality-gates.md` | Sonar (`:9`), Validálási riport (`:65–68`), 19. „Írás-hatókör kapu” (`:135–`), `PS1` (`:150`), `DA` kapu (hu `:165` / en `:164`) | az `undecided` ág; a Sonar a mag része; a `round-log` fájlos útja; az írási határ a `phase-commit.py` alatt; a próba-cél csak `ready` mellett | `D1`, `D2`, `D7`–`D9` | `P1`, `P2`, `P4`, `P7`, `P8` |
| `docs/{hu,en}/self-healing-loops.md` | próba-telepítés (`:119`), `package-smoke` (`:144`), `round-log` (`:142`), `PH3` (`:332`) | `--items-file` / `--findings-file`, a régi kapcsolók megszűnése; a deploy-literálok és a két mező | `D2`, `D9` | `P1`, `P4`, `P8` |
| `docs/{hu,en}/cycle-artifacts.md` | `round-log`, `suspended.md` (`:41`), deploy-állapotok | a fájlos út; a felfüggesztést a belépő script vizsgálja; a literálok | `D2`, `D7`, `D9` | `P1`, `P4`, `P8` |
| `docs/{hu,en}/lightweight-flow.md` | „Hogyan indul egy ciklus?” (`:9`), ciklusszám, deploy (hu `:147` / en `:146`) | `cycle-open.py`, `phase-commit.py` (mindhárom commit); a deploy-literál | `D2`, `D12` | `P1`, `P10` |
| `docs/{hu,en}/skills-and-agents.md` | `/as-project-setup` (`:9`), `03b`, `07` (`:13`, `:17`), `/as-report-bug` (`:25`), a fázis-záró commit (`:34`), a közös blokkok (`:94`), preflight, `main-ahead-check`, deploy-állapotok | a rövid beállítás, a `frissítés` ág, a hatókör-őr; a `report-bug` ágnyitása, négy commitja és jelölő-vizsgálata; a zárás egy hívás; a közös blokkok szűkítése; a belépő vizsgálatai; a literálok | `D1`–`D4`, `D6`–`D8`, `D11` | `P1`, `P2`, `P3`, `P4`, `P5`, `P6`, `P7`, `P9` |
| `docs/{hu,en}/upgrade.md` | „Mit szeretnél?” (`:7`), „Hibaelhárítás” (`:22`) | új sor: „régi formátumú `conventions.md`” → `/as-project-setup frissítés`; a MAJOR kiadás teendője | `D3` | `P3` |
| `docs/{hu,en}/installation.md` | Windows (`:16`), előfeltételek | a Python-parancs kiválasztása, a 3.9-es minimum | `D11` | `P9` |
| `docs/{hu,en}/platform-integration.md` | Windows (`:26`), a fő ágens scriptjeinek táblája (`:37`), allowlist (`:45`), `round-log` | az új scriptek, a `phase-commit.py` git-commitja, a kiválasztott Python-előtag az allowlistben; `--items-file` | `D6`–`D9`, `D11` | `P4`, `P5`, `P6`, `P7`, `P8`, `P9` |
| `docs/{hu,en}/centralized-ci.md` | preflight, deploy-állapotok, `Próba-telepítés: homokozó` (`:766`) | az `undecided` a CI-úton (megállás a mező nevével, javaslattal), a literálok és a két mező | `D2` | `P1`, `P4` |
| `docs/{hu,en}/alespec-sdlc.md` | ciklusszám (`:83`, `:201`), `main-ahead-check`, deploy (hu `:244` / en `:250`), „A Jira és a jegykezelés” (hu `:269` / en `:277`) | a szám a `cycle-open.py`-ból; a belépő vizsgálatai; a deploy-literál; a sablon `<jira>` helyőrzője: a keret a ciklus nyitásakor elkéri a jegyszámot (`--jira`) | `D2`, `D6`, `D7` | `P1`, `P4`, `P5`, `P6` |
| `docs/hu/living-docs.md` | „Miből futtat” (`:131`) | `kész` → `ready` (az en `:130` `ready`-je változatlan, mérve) | `D2` | `P1` |
| `README.md`, `README-HU.md` | kezdés (`:49`, `:53`), deploy (`:64`, `:224`), a scriptek száma (`:160`) | a rövid beállítás egy mondatban; a deploy-literálok; a Python-minimum; a települő scriptek száma (+3) | `D1`, `D2`, `D6`–`D8`, `D11` | `P1`, `P2`, `P4`, `P5`, `P6`, `P7`, `P9` |
| `ale-spec-directory-structure.md` | a `00-project-setup.md` sora (`:40`), telepített scriptek, preflight, `round-log`, deploy-állapotok (`:274`) | a rövid beállítás, az `update` ág, a hatókör-őr; az új scriptek; a Python-előtag cseréje; a literálok és a két mező | `D1`–`D4`, `D6`–`D9`, `D11` | `P1`, `P2`, `P3`, `P4`, `P5`, `P6`, `P7`, `P8`, `P9` |
| `improvements/meta-improve-prompts.md` — `7/u` és a deploy-sorok (`:142` `analyze-gate-check`, `:143` `run-tests`, `:176` `doc_parsers`) | | az `undecided` mint általános kimondott állapot, a deploy öt állapota és a két mező | `D2`, `D3`, `D5` | `P1` |
| `improvements/meta-improve-prompts.md` — a `00` sora | | a rövid beállítás, a `frissítés`, a hatókör-őr | `D1`, `D3`, `D4` | `P2`, `P3` |
| `improvements/meta-improve-prompts.md` — a `03b` sora (`:107`), `:153` `main-ahead-check`, `:196` `context-check` | | a próba-cél; a belépő vizsgálatai | `D2`, `D7` | `P4` |
| `improvements/meta-improve-prompts.md` — `:211` `git-preflight` + új `git-preflight.py` sor | | a kimenetre szűkülő preflight | `D7` | `P5` |
| `improvements/meta-improve-prompts.md` — az `01` sora + új `cycle-open.py` sor | | ciklusszám és ágnyitás scriptből | `D6` | `P6` |
| `improvements/meta-improve-prompts.md` — `:150` `write-scope-check`, `:157` `phase-close`, `:162` `cycle-status`, `:172` `secrets-check`, `:213` `phase-commit`, `:214` `write-boundary` + új `phase-commit.py` sor | | a zárás egy hívás, a fázistábla | `D8`, `D10` | `P7` |
| `improvements/meta-improve-prompts.md` — `:151` `round-log`, `:217` `file-writes` | | a fájlos út | `D9` | `P8` |
| `improvements/meta-improve-prompts.md` — `:197` `python-cmd` | | a telepítő írja be a Python-parancsot | `D11` | `P9` |
| `improvements/meta-improve-prompts.md` — „A promptok aktuális állapota” | | a kör bekezdése, a vezérelv (javaslat és parancs minden üzenetben) | mind | `P12` |
| `improvements/framework-development.md` | 6.1 (T0 sora), 6.8 | a `T0/scripts/*` csoport egy mondatban; új script esete | `D13` | `P11` |
| `docs/{hu,en}/process-diagram.md`, `docs/en/living-docs.md`, `model-selection.md`, `docs/{hu,en}/README.md` | — | **nem érintett** (mérve: csak a skill neve, a `phase-close` vagy a `conventions.md` említése, a viselkedés leírása nélkül; a `process-diagram` „Vannak még kérdések?” hurka a rövid beállításra is igaz) | — | — |
