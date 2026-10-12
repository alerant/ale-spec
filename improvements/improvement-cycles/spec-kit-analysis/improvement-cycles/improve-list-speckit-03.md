# `list-speckit-03` — Rövid projekt-beállítás egy jóváhagyással, és a gépies git-lépések scriptbe

> **Állapot:** `Specifikáció alatt` (2026-10-12) — a döntések a Felhasználóval lezárva, validálásra vár
> **Branch:** `speckit-adoption`
>
> **A cél** (a Felhasználó, 2026-10-11): a spec-kit elemzés alapján négy körben átvenni, ami az ale-spec **használatát** olcsóbbá teszi, a szigor feladása nélkül (`../roadmap.md`). Ez a harmadik kör, két, egymást érintő változással:
> - az első benyomás ma egy 18 témás, 20–35 kérdéses interjú, mielőtt a felhasználó egyetlen ciklust látna — a `00` a B kör mintáját kapja: néhány komoly kérdés a magra, a többi egy javasolt-értékes táblában, egy jóváhagyásra; amire még nincs válasz, az kimondott „még nincs eldöntve” állapotot kap, és a `/as-project-setup` pótolja;
> - a ciklusszámot, az ágnyitást, a git-preflightot és a fázis-záró commitot ma az LLM hajtja végre leírásból, ellentmondva a keret „script dönt” elvének.
>
> **Kiindulás:** a `speckit-adoption` ág `f2d2e56` commitja (a B kör `Végrehajtás kész`; az A kör `Végrehajtás alatt`, csak a záró teljes tesztfutása van hátra). A 2. szakasz 2026-10-12-én újramérve; a 3. szakasz döntései a Felhasználóval egyenként lezárva (4. szakasz). **A kör nem visszafelé kompatibilis** (`Q3`): a meglévő projekt `conventions.md`-jét a keret a felhasználóval javíttatja — MAJOR kiadás.

## 1. A kör hatóköre

**Benne van.**
- **A `00` a B-mintával** (`1.2`): a mag 5–6 kérdés javaslattal (git-konvenció a merge-stratégiával és az access-próbával, tech stack, teszt-stack, teszt-futtatás, Sonar, statikus és biztonsági ellenőrzések); minden más mező egy javasolt-értékes táblában, egy tételes jóváhagyásra; bármelyik nem-mag sorra mondható, hogy „még nincs eldöntve”.
- **A „még nincs eldöntve” érték** a kapuk és a fázisok számára olvasható: a fázis, amelynek a mező kell, megáll, és a `/as-project-setup <szakasz>` parancsot adja; maga nem kérdez rá.
- **Formátum-jelölő a `conventions.md`-ben**, felismerés a fázis belépőjében, átvezetés a `/as-project-setup frissítés` úttal (`Q3`, `Q4`); az `Alapértelmezett munkamód` mező megszűnik (`FT-02`).
- **Hatókör-őr a `00`-ban** (`FT-01`).
- **Scriptek a gépies lépésekre:** `cycle-open.py`, `phase-commit.py`, `git-preflight.py`; a `main-ahead-check.py` bővül a felfüggesztés és a formátum-jelölő vizsgálatával (`1.6`, `3.5`, `2.13`).
- **`round-log.py --items-file / --findings-file`**: a javító ágensek szövege ne shell-argumentumban utazzon (`1.11`).
- **Kemény hiba** a hiányzó scriptnél, csendes kihagyás helyett (`3.12`).
- **Windows:** a Python-parancs futtatással kiválasztva (≥ 3.9) és a skillekbe beégetve, közös UTF-8 kimenet (`1.10`, `3.11`).
- **7/o:** a quick-flow ugyanezeket a scripteket hívja, és ugyanígy kezeli a „még nincs eldöntve” mezőt.
- **A kör tesztjei:** új, token nélküli T0-csoport a scriptek ágaira, egy új T3-eset a `00`-ra (`Q8`).

**Nincs benne:**
- **átállás izolált (helyi) módról központosított CI/CD-re a `/as-project-setup`-pal** — a Felhasználó jelezte (2026-10-12), külön témaként feljegyezve; ma az `SDD mode` a `conventions.md`-ben él, a `.ci/` viszont csak `--sdd-mode centralized` telepítéssel jön létre (`00-project-setup.md:168`), az újrafuttatás ezt nem vezeti végig;
- a fázis maga nem kérdez rá egy „még nincs eldöntve” mezőre (`Q2`: megáll, és a `00`-ra irányít);
- a `06` taskonkénti commitjai, a `09` család (`09`, `09a`, `09b`), a `00` és a `report-alespec-issue` commitja (`Q5`);
- időbélyeges ciklusszámozás (a `cycle-NN`-re sok parser épül);
- a párhuzamos implementációs sáv lazítása (`PW1`, igény szerint); a szakterületi hookok (`phase-closed.sh`, igény szerint).

## 2. A mért állapot (2026-10-12, `speckit-adoption` `f2d2e56`)

A vázlat óta újramérve; a sorszámok a `-hu` fára szólnak, az `-en` fa szerkezete azonos (`lang-parity-check.py`).

- **A `00` interjúja:** 18 téma, sokan alkérdéssel — VCS, munkamód, architektúra, teszt-stack, teszt-riport, teszt-futtatás, Sonar-kérdéssor, statikus ellenőrzések és kötés-ellenőrzés, további szkennerek, merge-stratégia access-próbával, Review and merge, PR-kör kihagyása, Sonar a PR-ben, deploy és próba-telepítés, értesítés, HTTPS, hibajelentés, verziózás, ágnév, `.gitignore`, API-irányelv (`skills-hu/00-project-setup.md:45–80`); a T3 válaszlapja 18 sor (`tests/answers/00-project-setup.hu.md`). „Kérdezési szabályok”: egy kérdés egyszerre, addig, amíg minden szekció kitöltött (`:93–97`). A lezárás feltétele, hogy minden szakasz kitöltött (`:144`, `:146–189`); a `conventions.md` puszta léte a „kész” jel, a `01`–`08` csak létezést ellenőriz.
- **Ki mit olvas a `conventions.md`-ből** (grep a `skills-hu`, `shared-hu`, `agents-hu` `<sec:cv_…>` tokenjeire és a `prompts/scripts/*.py`-ra):

  | Szakasz | Első olvasó | Script |
  |---|---|---|
  | git (VCS, fő ág, ágnév, commit-formátum) | `01`, `02` | — (próza) |
  | merge-stratégia | `09` (a `01` csak a PW3 választásának szövegében) | — |
  | tech stack, struktúra, portok, env, elnevezés | minden fázis, szabad szövegként | — |
  | architektúra | `03a` | `analyze-gate-check.py` (`AT1`/`AT2`) |
  | teszt-stack | `03b`, `as-test-runner` | — |
  | teszt-futtatás (KT1) | `03b` | `run-tests.py`, `analyze-gate-check.py`, `validate-gate-check.py`, `test-inventory-check.py` |
  | teszt-riport (TR3) | `03a`/`03b` | `report-gate-check.py` (`exit 2` jelölő nélkül), `analyze-gate-check.py` |
  | statikus ellenőrzések | `06` | `static-checks.py`, `sonar_common.py` |
  | Sonar | `07` | `sonar_common.py check` |
  | Review and merge (PR submission, SDD mode, értesítés) | `03a` (deploy-ág), `08` záró üzenete | `phase-close.py` (`exit 2`, `:206–208`), `cycle-status.py`, `notify.py` |
  | deploy, próba-telepítés | `01` (figyelmeztető sor), `03a` (`DA1`) | `run-tests.py --deploy-state`, `analyze-gate-check.py` |
  | HTTPS | `03a` | `run-tests.py --deploy-state` |
  | verziózás | `09` | `version-bump.py`; a `cycle-status.py --dry-run`-ja `VERSION` nélkül a sort elhagyja (`:600`) |
  | hibajelentés | `as-report-alespec-issue` | `alespec-issue.py` |
  | referenciák, API-irányelv | `02`/`03`, `08` | — |
  | **alapértelmezett munkamód** | **senki** (csak a `00` írja, `:48`, `:159`) | — |

  A `01` és a `02` tehát csak a git-szakaszt olvassa (a `01` a `<field:f_trial_deploy>` „még nincs kitalálva” értékénél egy figyelmeztető sort ír, `01-add-cycles.md:37`).
- **Kimondott „még nem ismert” állapot** ma csak a deploynál (`under construction`, `nincs`) és a próba-telepítésnél (`még nincs kitalálva`) van (7/u; `00-project-setup.md:62`, `:204`). A többi mező értéket vár; a `phase-close.py` a hiányzó `PR submission`-nél `exit 2`-vel megáll, de nem mondja meg, hogyan pótolható.
- **Formátum-jelölő a `conventions.md`-ben nincs** (grep a sablonra, `lang/hu/00-project-setup.md:13–387`). Minta egy hasonló esetre: a teszt-riport szakasz `<field:f_artifact_path_base>` jelölője, amely nélkül a `report-gate-check.py` nem találgat, hanem `exit 2` (`:278`).
- **Ciklusszám:** az LLM számolja (BQ2, `01-add-cycles.md:117–125`: `git branch -a --list '*cycle-*'`, regex, a `roadmap.md` és az `ls specs/` maximuma + 1); a quick-flow ugyanezt a prózát ismétli (`quick-flow.md:55`, `:103`). Script nem futtat `git branch -a`-t a `prompts/scripts/` alatt; `ls-remote`-ot csak az `alespec-version.py --check`.
- **Ágnyitás:** `git switch -c` öt skillben (`00:36`, `01:165`, `:325`, `:443`, `02:65` tartalék, `report-bug:123`), a quick-flow-ban szövegesen (`quick-flow.md:98`).
- **Git-preflight:** négyágú döntési fa prózában (`shared-hu/git-preflight.md:34–78`), öt git-parancs kimenetéből (worktree, HEAD, piszkos fa, push-olatlan commit); csak a `00` és a `01` emeli be, a quick-flow saját rövid ellenőrzéssel (`quick-flow.md:96–102`).
- **A fázis belépője** (`shared-hu/context-check.md`): a felfüggesztett ciklus vizsgálata **prózában** (`:29`), mellette a `main-ahead-check.py` (`:30–31`).
- **Fázis-záró commit:** a közös blokk (`shared-hu/phase-commit.md:22–51`) öt lépés prózában — `secrets-check`, `cycle-status --write`, `git add <mappa>`, `git commit`, `git log`/`git status` önellenőrzés `--amend`-del, végül a `phase-close.py`; az írási határ (`write-scope-check`) külön blokkban előtte, interaktív `exit 1` ággal (`shared-hu/write-boundary.md:42–58`). A blokkot 7 skill emeli be (`02`, `03a`, `03b`, `04`, `05`, `07`, `manual-test-plan`). **Kézi, ciklusmappát lezáró commit** ezen felül: `01` (`:281–284`, `:359–362`, `:454`), `06` záró (`:440`), `08` (`:903`), `quick-flow` (`:184` és a 2. fázis zárása, a `conventions.md` commit-formátumával), `validate-quick-flow` (`:254`), `synchronize-cycle` (`:75`), `report-bug` (`:92`, `:113`, `:134`). Más jellegű commit: a `06` taskjai (`:219`), a `09` család, a `00` (`:199`), a `report-alespec-issue` (`:79`).
- **Csendes kihagyás:** „Ha a script hiányzik (régi telepítés), a lépés kimarad” — `phase-commit.md:26`, `:31` (grep: máshol nincs).
- **Shell-argumentum:** a javító ágensek `JAVÍTVA:` sorai szó szerint mennek a `round-log.py fix --item "…"` hívásba (`shared-hu/validate-loop.md:156–164`); ugyanígy a `close --finding/--note/--decision/--step` (`shared-hu/validate-round.md:164–172`; `round-log.py:848–871`). A `shared-hu/file-writes.md` (13 beemelő) a fájlírást és az összetett parancsot szabályozza, a szabad szöveget mint argumentumot nem.
- **Windows:** az `install.ps1:1134–1141` a `python`, majd a `python3` **meglétét** nézi (`Get-Command`), futtatás és verzió-ellenőrzés nélkül; a `py -3` nincs a jelöltek között. A skillek `python3`-mal indulnak, a hibát a `shared-hu/python-cmd.md` egy mondata kezeli (16 beemelő). Python-minimum a doksiban nincs; a scriptek a `removeprefix`-et használják (`doc_parsers.py`) → a valódi minimum **3.9**.
- **Kódolás:** a `prompts/scripts/` 42 Python-fájljából 20 nem hívja a `reconfigure(encoding=…)`-t; ebből 11 termék-script ír kimenetet (`alespec-version`, `cycle-status`, `local-tls`, `main-ahead-check`, `roadmap-close`, `roadmap-merge`, `secrets-check`, `notify`, `version-bump`, `worktree-setup`, `write-scope-check`), a többi modul vagy karbantartó eszköz. `PYTHONIOENCODING=cp1252` mellett a `write-scope-check`, a `main-ahead-check`, a `version-bump` és az `alespec-version` már a `--help`-nél `UnicodeEncodeError`-ral elhasal (mérve 2026-10-12).
- **A quick-flow mérete (7/q):** a telepített `as-quick-flow` **442** (hu) / **444** (en) sor, a korlát 445 (`install-helper.py claude`, 2026-10-12).
- **Becslés** (`cmp-7` 11.): egy közepes funkció ~40–60 emberi lépéséből 19 tisztán mechanikus (parancs + `/clear`).

## 3. Döntések

- **`LSK3-D1` — a `00` a B-mintával** *(eldöntve, 2026-10-12, `Q1`, `Q2`)*.
  - **Mag** (kötelező válasz, 5–6 kérdés, a B kör kérdés-alakjával — `questions.md#questions-form`, `#questions-round` —, a repó felderítéséből javaslattal): git-konvenció (VCS, fő ág, ágnév, commit-formátum, merge-stratégia az access-próbával), tech stack, teszt-stack, teszt-futtatás (KT1), Sonar (a mód és a `local` konténer kezelése), statikus és biztonsági ellenőrzések (a további szkennerek és a kötés-ellenőrzés kérdésével).
  - **A többi mező egy táblában**, javasolt értékkel, **egy tételes jóváhagyásra** (a B kör Feltevések-mintája; a hallgatás nem jóváhagyás): architektúra, teszt-riport, Review and merge (PR submission, SDD mode, PR-kör kihagyása, Sonar a PR-ben), értesítés, deploy és próba-telepítés, HTTPS, hibajelentés, verziózás, referenciák és API-irányelv, a `test-runs/` `.gitignore`-sora. **Bármelyik sorra mondható: „még nincs eldöntve”.**
  - A próbák (access, Sonar `init-local`, `sandbox.sh` vázlata és próbafutása, értesítés `--dry-run`, CI selftest, VERSION-szinkron) a jóváhagyás után futnak, csak a kitöltött sorokra; a minőségellenőrzés (`:146–189`) a „még nincs eldöntve” sort elfogadja.
  - A „Kérdezési szabályok” (`:93–97`) erre íródnak át. *(`1.2`)*
- **`LSK3-D2` — „még nincs eldöntve”: kimondott érték, a fázis megáll és a `00`-ra irányít** *(eldöntve, 2026-10-12, `Q2`)*.
  - Új kulcs a `status-keys.json`-ban (`cv_undecided`: „még nincs eldöntve” / „not decided yet”); a meglévő deploy- és próba-telepítési állapotok maradnak.
  - Egy helyen, gépileg olvasható táblában (a `doc_parsers.py`-ban): mező → `conventions.md`-szakasz → az `/as-project-setup <szakasz>` argumentuma. Közös olvasó (`doc_parsers.undecided(...)`) és egy `ui` üzenet: „a `<mező>` még nincs eldöntve — pótlás: `/as-project-setup <szakasz>`”, `exit 2`.
  - **Script-olvasók**, amelyek így állnak meg: `phase-close.py` (PR submission), `cycle-status.py` (VP2: a sor „még nincs eldöntve”, nem bukás — generált nézet), `notify.py`, `version-bump.py`, `run-tests.py --deploy-state`, `analyze-gate-check.py` (architektúra, teszt-riport, deploy, TLS), `report-gate-check.py`, `alespec-issue.py`.
  - **Próza-olvasók** (`03a` architektúra és HTTPS, `03b` teszt-riport, `08` referenciák, `09` merge-típus): a fázis a belépőjében kimondja és megáll ugyanazzal az üzenettel. A fázis **maga nem kérdez rá**.
- **`LSK3-D3` — formátum-jelölő és vezetett frissítés** *(eldöntve, 2026-10-12, `Q3`, `Q4`)*.
  - A `conventions.md` elején gépi sor: `**<field:f_conventions_format>:** 2` (új kulcs); az új `00` írja.
  - A `main-ahead-check.py` (a `context-check` meglévő hívása, `LSK3-D7`) a jelölőt is nézi: hiányzó vagy régi → `exit 1`, „a `conventions.md` régi formátumú — frissítés: `/as-project-setup frissítés`” (kivétel: maga az `as-project-setup`, és ami a kivétel-listán ma is áll).
  - **`/as-project-setup frissítés`** (az „Újrafuttatás” szakasz új ága, `00-project-setup.md:114–120` mellett): a meglévő értékeket egy táblában mutatja a B-alakkal — átvétel, átírás, a megszűnt mező törlése (`LSK3-D5`), „még nincs eldöntve” a felhasználó kérésére —, **egy jóváhagyással** írja vissza, a jelölővel együtt; a próbák csak a megváltozott sorokra futnak. A régi alak átvezetése (`:120`) ugyanebbe az ágba kerül.
  - **Nem visszafelé kompatibilis** → MAJOR kiadás; a T3 kiinduló állapotai a `00`-tól újragenerálandók.
- **`LSK3-D4` — hatókör-őr a `00`-ban** *(eldöntve, 2026-10-12, `FT-01`)*. A nem konvenció jellegű kérést („csináld meg a login-végpontot is”) a `00` nem hajtja végre; a záró üzenet a `/as-add-cycles`-ra vagy a `/as-quick-flow`-ra irányít.
- **`LSK3-D5` — az `Alapértelmezett munkamód` mező megszűnik** *(eldöntve, 2026-10-12, `FT-02`)*. Mérve: semmi nem olvassa. Kikerül a sablonból (`## Fejlesztési módszertan` / `### Flow-választás`), a `00` kérdései és minőségellenőrzése közül (`:48`, `:159`), a `status-keys.json`-ból (`f_default_flow`) és a doksiból (`routes.md`); a `frissítés` törli.
- **`LSK3-D6` — `cycle-open.py`** *(eldöntve, 2026-10-12, `FT-03`)*.
  - `--next`: mellékhatás nélkül számol a helyi ágakból, a távoliakból (`git ls-remote --heads`; hálózati hibánál figyelmeztetés, és a távoli-követő ágakból számol), a `specs/` mappából és a `roadmap.md` címsoraiból; No-VCS alatt csak a két utóbbiból. JSON-kimenet.
  - `--create <név> [--flow quick-flow] [--bugfix-for MM]`: kebab-case ellenőrzés, a mappanév (`cycle-NN-<név>`, `cycle-NN_quick-flow_<név>`, `cycle-KK_bugfix-for-MM_<slug>`) és az ágnév a `conventions.md` `<field:f_branch_naming>` szerint, `git switch -c`; a meglévő saját ág felismerése folytatásként; No-VCS ág (`vcs: none`, csak a szám és a név); `--dry-run`; a 244 bájtos ágnév-korlát (`2.13`); JSON-kimenet; üzenetek a `ui` részből.
  - Hívja: `01` (a BQ2 szakasz és a „Branch létrehozása” egy hívásra szűkül), quick-flow, `report-bug`; a `02:65` tartaléka is. *(`1.6`, `2.13`)*
- **`LSK3-D7` — a fázis belépője: két script, két szerep** *(eldöntve, 2026-10-12, `Q7`)*.
  - **`git-preflight.py --json`** az ágnyitó fázisoknak (`00`, `01`): `{vcs, worktree: main|linked, head: main|own-cycle|foreign-cycle|detached, dirty: [...], unpushed: n, main_fresh: bool}`; a `git-preflight.md` csak a kimenet szerint ágazik el (a PW3 választása és a PW5 üzenete marad). A quick-flow rövid munkafa-ellenőrzése is ezt olvassa.
  - **`main-ahead-check.py`** bővül: a felfüggesztett ciklus (`suspended.md`) és a formátum-jelölő (`LSK3-D3`) vizsgálata; a `context-check` egyetlen hívás, a felfüggesztés prózája (`:29`) kiesik. Nincs átnevezés.
- **`LSK3-D8` — `phase-commit.py`: egy hívás a fázis zárására** *(eldöntve, 2026-10-12, `Q5`, `Q6`)*.
  - `phase-commit.py --phase <tag> --cycle <mappa> [--keep <fájl>…] [--message <üzenet>] [--result pass|stop] [--failure-description <út>]`, sorrendben: (1) No-VCS: commit nincs, a záró üzenet jön; (2) `write-scope-check` ott, ahol ma is fut (tervezési fázisok, quick-flow) — `OUTSIDE` → **`exit 1` commit nélkül**, a fájllistával; a modell megkérdezi a felhasználót, és `--keep`-pel újrahívja; (3) `secrets-check`, (4) `cycle-status --write`, (5) a ciklus mappájának stage-elése (a `02`-nél a saját roadmap-sora), commit a pontos üzenettel (`cycle-NN: <tag>`, a quick-flow-ban a `conventions.md` commit-formátuma szerint `--message`-dzsel), önellenőrzés (`git log -1`, tiszta mappa; eltérésnél `exit 1`), (6) a `phase-close.py` kimenete változatlanul a stdout végén. `git add .` tilos marad.
  - **Hatókör — minden ciklusmappát lezáró commit:** a `phase-commit.md` 7 beemelője, és `01`, `06` záró, `08`, `quick-flow` (mindkét fázis), `validate-quick-flow`, `synchronize-cycle`, `report-bug` (a felfüggesztett és az új ciklus mappája). **Kivétel, indokkal:** a `06` task-commitjai (forráskód, a task fájljai szerint), a `09` család (verzió-léptetés, merge, push), a `00` (a ciklus mappáján kívüli fájlok), a `report-alespec-issue` (`.alespec-issues/`).
  - A `shared/phase-commit.md` egy hívásra és a megállás szabályaira szűkül; a `write-boundary.md#wb-check` az `exit 1` kérdésére.
- **`LSK3-D9` — LLM-szöveg fájlon át** *(eldöntve, 2026-10-12, `FT-04`)*. `round-log.py fix --items-file <json>` és `close --findings-file <json>` (a `--step`, `--note`, `--decision` is fájlból jöhet); a régi `--item` / `--finding` kapcsoló **megszűnik** (`Q3`). A `validate-loop.md` a `JAVÍTVA:` sorokat a fájl-író eszközzel a kör mappájába íratja, és az útvonalat adja át. Szabály a `shared/file-writes.md`-ben: ágensből vagy repóból jött szabad szöveg nem kerül shell-argumentumba. *(`1.11`)*
- **`LSK3-D10` — nincs csendes kihagyás** *(eldöntve, 2026-10-12, `FT-05`)*. Ha egy hívott keret-script hiányzik, a fázis megáll, és újratelepítést javasol (`/as-version --verify`). A `phase-commit.md:26`, `:31` mondata megszűnik; a `phase-commit.py` maga is `exit 2`-vel áll meg, ha egy általa hívott script hiányzik. *(`3.12`)*
- **`LSK3-D11` — Python-parancs és kódolás** *(eldöntve, 2026-10-12, `FT-06`, `FT-07`)*.
  - Az `install.ps1` **futtatva** próbálja sorban: `py -3`, `python`, `python3`, és az első ≥ 3.9 verziójút választja; az `install.sh` a `python3`-at ugyanígy ellenőrzi. Nincs megfelelő → hiba a minimum megnevezésével.
  - A választott parancs `<python-cmd>` helyőrzővel kerül a skillekbe (a telepítő oldja fel, mint a `<platform-scripts-mappa>`-t); a `python-cmd.md` tartalék marad. A minimum a doksiba (`installation.md`, README előfeltétel).
  - **UTF-8:** a közös beállítás a `lang_keys.py` importjában (stdout és stderr `reconfigure(encoding="utf-8", errors="replace")`, ha nem UTF-8); a 11 érintett script ezt importálja vagy egy sorral meghívja. *(`1.10`, `3.11`)*
- **`LSK3-D12` — quick-flow (7/o, 7/q)** *(eldöntve, 2026-10-12, `FT-08`)*. A quick-flow a `cycle-open.py`-t (a BQ2-próza és az ágnyitás helyett), a `phase-commit.py`-t (mindkét fázis-zárás), a `git-preflight.py --json`-t (a rövid munkafa-ellenőrzés) hívja, és a „még nincs eldöntve” mezőt ugyanúgy kezeli. A telepített méret nem nőhet a 445 fölé; a BQ2- és a commit-próza kiesése várhatóan csökkenti.
- **`LSK3-D13` — a kör tesztjei, minimális tokennel** *(eldöntve, 2026-10-12, `Q8`)*.
  - **Új T0-csoport `T0/scripts/<script>/<eset>`**: eldobható git-repó és csupasz helyi távoli; token nélkül, minden futásban. Esetek: `cycle-open` (`--next` két távoli foglalt számmal, `--create`, No-VCS, saját ág folytatása, 244 bájt), `git-preflight` (négy ág, piszkos fa, push-olatlan commit), `phase-commit` (tiszta zárás, `OUTSIDE` → `exit 1` commit nélkül, `--keep`, No-VCS, hiányzó script → `exit 2`, quick-flow `--message`), `main-ahead-check` (felfüggesztve, régi formátum), a „még nincs eldöntve” olvasó (`phase-close.py`, `run-tests.py --deploy-state`), `round-log` (`--items-file` backtickkel, `$`-ral, idézőjellel), a termék-scriptek `PYTHONIOENCODING=cp1252` alatt.
  - **T1/T1′:** a Python-választás esetei azonos azonosítóval (`py -3` / `python` / `python3` csonkokkal, 3.8-as csonk elutasítva).
  - **T3:** egy új eset, `T3/00-project-setup.mag/…` (a `Step` `variant` mezőjével), válaszlap mindkét projekt-nyelven: a mag válaszai és a tábla egy jóváhagyása, két sor „még nincs eldöntve”-vel. A meglévő `00` válaszlapja is az új menetre íródik. Csak a munka végi közös futásban fut (`../prompt.md`, a Felhasználó döntése az A körben).
  - **A kiinduló állapotok** a `00`-tól újragenerálandók (`make_states.py --from 00-project-setup`, mindkét nyelven) — a formátum-jelölő és a commit-alak miatt —, a záró futás előtt, egyszer.

## 4. Kérdések

- **`Q1` (lezárva, 2026-10-12) — mi kerüljön a `00` magjába?** *Miről szólt:* minél kisebb a mag, annál gyorsabb az indulás, de annál többször áll meg később egy fázis. **Válasz:** git-konvenció (merge-stratégiával és access-próbával), tech stack, teszt-stack, teszt-futtatás — és a Felhasználó kiegészítése szerint **a Sonar és a statikus, biztonsági szkennerek is**. Független témaként feljegyezve: átállás izoláltról központosított CI/CD-re a `/as-project-setup`-pal (1. szakasz, „Nincs benne”). → `LSK3-D1`.
- **`Q2` (lezárva, 2026-10-12) — hogyan kezeljük a beállításkor még nem ismert mezőt?** *Miről szólt:* a vázlat egy `később` értéket és a felelős fázis saját kérdését javasolta; a Felhasználó jelezte, hogy a B kör mintája (néhány komoly kérdés, a többi egy jóváhagyandó táblában) erre is érvényes. **Válasz:** B-minta a `00`-ban; bármelyik nem-mag sorra mondható, hogy „még nincs eldöntve”; a fázis, amelynek a mező kell, megáll, és a `/as-project-setup <szakasz>`-ra irányít — maga nem kérdez. → `LSK3-D1`, `LSK3-D2`.
- **`Q3` (lezárva, 2026-10-12) — változzon-e egy teljes `conventions.md`-jű, meglévő projekt?** **Válasz:** a változás **ne legyen visszafelé kompatibilis**; a projekt fájljait a keret a felhasználóval javíttatja. → `LSK3-D3`, `LSK3-D9`.
- **`Q4` (lezárva, 2026-10-12) — hogyan ismeri fel a keret a régi `conventions.md`-t, és hogyan vezeti át?** **Válasz:** formátum-jelölő, felismerés a fázis belépőjében (megállás), `/as-project-setup frissítés` egy jóváhagyással. → `LSK3-D3`.
- **`Q5` (lezárva, 2026-10-12) — mely commitokat váltsa ki a `phase-commit.py`?** **Válasz:** minden ciklusmappát lezáró commitot; kivétel a `06` task-commitjai, a `09` család, a `00` és a `report-alespec-issue`. → `LSK3-D8`.
- **`Q6` (lezárva, 2026-10-12) — egy hívásban zárjon-e, a `phase-close` kimenetével?** **Válasz:** egy hívás; az írási határ `OUTSIDE` ága `exit 1` commit nélkül, a felhasználó döntése után `--keep`-pel újrahívás. → `LSK3-D8`.
- **`Q7` (lezárva, 2026-10-12) — milyen script vezérelje a fázis belépőjét?** **Válasz:** két script, két szerep — `git-preflight.py --json` az ágnyitásnak, a `main-ahead-check.py` bővül a felfüggesztéssel és a formátum-jelölővel. → `LSK3-D7`.
- **`Q8` (lezárva, 2026-10-12) — hogyan teszteljük az új scripteket?** **Válasz:** új, token nélküli T0-csoport; tokent csak nagyon minimálisan (egy új T3-eset, a munka végi közös futásban). A Felhasználó megjegyzése: ez a keret saját (asdev) oldala, nem a projekt használata. → `LSK3-D13`.
- **`FT-01`–`FT-09` (jóváhagyva egyben, 2026-10-12, `ok`)** — hatókör-őr (`D4`), a munkamód-mező megszűnése (`D5`), `cycle-open.py` (`D6`), fájlon át a szöveg (`D9`), kemény hiba (`D10`), Python-parancs (`D11`), UTF-8 (`D11`), quick-flow (`D12`), a CI/CD-átállás kívül marad (1. szakasz).

## 5. Végrehajtási csomagok

| Csomag | Mit | Döntés |
|---|---|---|
| `P1` | **A „még nincs eldöntve” érték és a formátum-jelölő:** `status-keys.json` (`cv_undecided`, `f_conventions_format`, a `ui` üzenetek); a `doc_parsers.py` mező → szakasz táblája és közös olvasója; a script-olvasók megállása (`phase-close`, `cycle-status`, `notify`, `version-bump`, `run-tests --deploy-state`, `analyze-gate-check`, `report-gate-check`, `alespec-issue`); az `f_default_flow` törlése. | `D2`, `D3`, `D5` |
| `P2` | **A `00` B-mintával:** a mag kérdései (`questions.md#questions-form`, `#questions-round` beemelve), a javasolt-értékes tábla egy jóváhagyásra a „még nincs eldöntve” lehetőséggel, a próbák a jóváhagyás után, a minőségellenőrzés igazítása, a sablon (jelölő, a `Flow-választás` nélkül), a „Kérdezési szabályok”, a záró üzenet a nyitott sorokkal. | `D1`, `D3`, `D5` |
| `P3` | **`/as-project-setup frissítés`** és a hatókör-őr (`00`), a `descriptions.json` / `argument-hints.json` hívás-mintája. | `D3`, `D4` |
| `P4` | **A fázis belépője:** a `main-ahead-check.py` felfüggesztés- és jelölő-vizsgálata; a `context-check.md` egy hívásra szűkül; a próza-olvasó fázisok (`03a`, `03b`, `08`, `09`) „még nincs eldöntve” megállása. | `D2`, `D3`, `D7` |
| `P5` | **`git-preflight.py --json`** + a `git-preflight.md` szűkítése (`00`, `01`). | `D7` |
| `P6` | **`cycle-open.py`** + a `01` (BQ2, „Branch létrehozása”, a C. mód ágnyitása), a `report-bug` és a `02:65` tartalék szűkítése. | `D6` |
| `P7` | **`phase-commit.py`** + a `phase-commit.md` és a `write-boundary.md#wb-check` szűkítése; a `Q5` hatókörének minden lezáró commitja egy hívásra (`01`, `02`, `03a`, `03b`, `04`, `05`, `06` záró, `07`, `08`, `manual-test-plan`, `validate-quick-flow`, `synchronize-cycle`, `report-bug`); a régi próza nem maradhat mellette. | `D8`, `D10` |
| `P8` | **`round-log.py --items-file / --findings-file`**, a régi kapcsolók megszűnése; `validate-loop.md`, `validate-round.md`, `validate-steps.md`; szabály a `file-writes.md`-ben. | `D9` |
| `P9` | **Python-választás és UTF-8:** `install.ps1`, `install.sh`, `install-helper.py` (`<python-cmd>`), `python-cmd.md`; a közös UTF-8 a `lang_keys.py`-ban és a 11 scriptben. | `D11` |
| `P10` | **Quick-flow:** `cycle-open.py`, `phase-commit.py` (mindkét fázis, `--message`), `git-preflight.py --json`, „még nincs eldöntve”; a telepített méret mérése mindkét nyelvpáron. | `D12` |
| `P11` | **A kör tesztjei:** `T0/scripts/*` csoport (`tests/lib/t0.py` vagy új modul, a `T0/completeness` bővítése); T1/T1′ Python-esetek (`@case` azonosítóval); a T3 új `00`-esete és a két válaszlap, a meglévő `00` válaszlapja az új menetre; a kiinduló állapotok újragenerálása **a munka végi közös futás előtt**. | `D13` |
| `P12` | **Dokumentáció** a 9. szakasz szerint, mindkét nyelven; a meta-prompt (`00` sora, a script-tábla új sorai, 7/u kiegészítése: a „még nincs eldöntve” mint általános kimondott állapot). | — |

## 6. Elfogadási próbák

- **`E1`** Az új T3-eset (`00-project-setup.mag`) zöld a `claude`-on mind a négy nyelvpáron: a felhasználói válaszok száma legfeljebb 8 (a mag legfeljebb 6 + a tábla egy jóváhagyása + tartalék); a `conventions.md`-ben a formátum-jelölő áll, a két kiválasztott sor „még nincs eldöntve”, az `Alapértelmezett munkamód` nincs; a `00` kapui (`sonar_common.py check`, `run-tests.py --deploy-state`, `--table-source conventions --lint`) zöldek; commit, tiszta fa.
- **`E2`** Egy „még nincs eldöntve” mezőt olvasó script nem talál ki értéket és nem bukik érthetetlenül: `exit 2`, az üzenet a mezőt és a `/as-project-setup <szakasz>` parancsot nevezi (T0: `phase-close.py` a PR submission-nel, `run-tests.py --deploy-state` a HTTPS-sel).
- **`E3`** Formátum-jelölő nélküli `conventions.md` mellett a `main-ahead-check.py` `exit 1` a `/as-project-setup frissítés` paranccsal (T0); a `frissítés` egy régi fixture-állapoton kézzel kipróbálva (a Naplóba): egy jóváhagyás, a jelölő beírva, a munkamód-mező törölve.
- **`E4`** `cycle-open.py --next` két, csak a távolin foglalt szám mellett a helyes következőt adja; `--create` a `conventions.md` elnevezésével nyit ágat, a saját ágat folytatásként ismeri fel, a 244 bájt fölötti nevet elutasítja; No-VCS alatt `vcs: none` (T0).
- **`E5`** grep: a skillekben `git switch -c` csak a `00`-ban (`feature/project-setup`) marad; ciklusmappát lezáró kézi `git add`/`git commit` nem marad — kivétel a `06` task-commitja, a `09` család, a `00` és a `report-alespec-issue`; a `phase-commit.md`-ben a „régi telepítés … kimarad” mondat nincs.
- **`E6`** `git-preflight.py --json` a négy ágat (fő ág, saját ciklus, idegen ciklus, leválasztott worktree), a piszkos fát és a push-olatlan commitot helyesen jelzi; a `main-ahead-check.py` a `suspended.md`-t `exit 1`-gyel (T0).
- **`E7`** Egy backticket, `$`-t és idézőjelet tartalmazó `JAVÍTVA:` sor a `round-log.py fix --items-file` után sértetlenül áll a riportban; a régi `--item` kapcsoló hibát ad (T0).
- **`E8`** `phase-commit.py`: tiszta zárás egy commit a pontos üzenettel és a `phase-close` farkával; `OUTSIDE` mellett `exit 1`, commit nélkül; `--keep` után zöld; hiányzó `secrets-check.py` mellett `exit 2` (T0).
- **`E9`** A Python-választás T1/T1′-esetei zöldek (a 3.8-as csonk elutasítva, a `py -3` választva); a telepített skillekben a választott parancs áll; a termék-scriptek `PYTHONIOENCODING=cp1252` alatt nem dobnak `UnicodeEncodeError`-t (T0).
- **`E10`** A telepített `as-quick-flow` legfeljebb 445 sor mindkét prompt- és projekt-nyelven (ma 442/444).
- **`E11`** grep: `f_default_flow`, `Alapértelmezett munkamód` / `Default flow` nem marad a `prompts/` és a `docs/` alatt.
- **`E12`** A `lang-parity-check.py` (alap és `--strict`), a `product-text-check.py --check`, a `docs-tree-check.py` és az `improvement-status.py --check` zöld; a T0 (a referencia-jegyzék szándékolt eltéréseivel, `--accept`) zöld.

### 6.1 Tesztelés

A kör a projekt-beállítást, minden fázis belépőjét és zárását, a quick-flow-t, a validálás naplózását, a telepítőket és több scriptet módosít, ezért a számolt hatókör a **teljes mátrix**: `run-framework-test.py --auto --dry-run --plan <lista>` (2026-10-12) → 998 eset, becsült ~34,1 perc — 24 skillből 24 érintett, és a közös ág `main`-hez mért diffje az A és a B kör fájljait is tartalmazza (a terv `paths:`-a önmagában T0/T1/T1′-et adna, mert az új fájlok még nem léteznek); az új T3-eset négy nyelvpárral ehhez jön. **A Felhasználó döntése** szerint (`Q8`, és a `../prompt.md` / A kör: a T2/T3 és a teljes futás a munka végén, egyszer) a végrehajtás alatt csomagonként csak a T0 (benne az új `T0/scripts/*` csoport, token nélkül) és a gyors ellenőrzések futnak; a T1/T1′ a `P9` után. A T3 új esete (`00-project-setup.mag`) és a kiinduló állapotok újragenerálása (`make_states.py --from 00-project-setup`, hu + en — a formátum-jelölő és a commit-alak miatt **minden** állapot elavul) a négy kör végi közös futás előtt fut. Felmentett skip nincs.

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
  - prompts/skills-hu/02-write-spec.md
  - prompts/skills-en/02-write-spec.md
  - prompts/skills-hu/03a-write-code-plan.md
  - prompts/skills-en/03a-write-code-plan.md
  - prompts/skills-hu/03b-write-test-plan.md
  - prompts/skills-en/03b-write-test-plan.md
  - prompts/skills-hu/06-implement.md
  - prompts/skills-en/06-implement.md
  - prompts/skills-hu/08-doc-sync.md
  - prompts/skills-en/08-doc-sync.md
  - prompts/skills-hu/09-merge-deploy-test.md
  - prompts/skills-en/09-merge-deploy-test.md
  - prompts/skills-hu/quick-flow.md
  - prompts/skills-en/quick-flow.md
  - prompts/skills-hu/validate-quick-flow.md
  - prompts/skills-en/validate-quick-flow.md
  - prompts/skills-hu/synchronize-cycle.md
  - prompts/skills-en/synchronize-cycle.md
  - prompts/skills-hu/report-bug.md
  - prompts/skills-en/report-bug.md
  - prompts/shared-hu/git-preflight.md
  - prompts/shared-en/git-preflight.md
  - prompts/shared-hu/context-check.md
  - prompts/shared-en/context-check.md
  - prompts/shared-hu/phase-commit.md
  - prompts/shared-en/phase-commit.md
  - prompts/shared-hu/write-boundary.md
  - prompts/shared-en/write-boundary.md
  - prompts/shared-hu/validate-loop.md
  - prompts/shared-en/validate-loop.md
  - prompts/shared-hu/validate-round.md
  - prompts/shared-en/validate-round.md
  - prompts/shared-hu/validate-steps.md
  - prompts/shared-en/validate-steps.md
  - prompts/shared-hu/file-writes.md
  - prompts/shared-en/file-writes.md
  - prompts/shared-hu/python-cmd.md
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
  - prompts/scripts/report-gate-check.py
  - prompts/scripts/alespec-issue.py
  - prompts/scripts/install-helper.py
  - install.ps1
  - install.sh
  - tests/lib/t0.py
  - tests/lib/t3cases.py
  - tests/bats/install.bats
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
- 2026-10-12 — `Vázlat` → `Specifikáció alatt`; a 2. szakasz újramérve az `f2d2e56`-on (új leletek: a `01`/`02` csak a git-szakaszt olvassa; az `Alapértelmezett munkamód` mezőt senki nem olvassa; a `conventions.md`-ben nincs formátum-jelölő; a kézi lezáró commit 13 skillben; a csendes kihagyás csak a `phase-commit.md`-ben; a valódi Python-minimum 3.9; négy script cp1252 alatt már a `--help`-nél elhasal). A vázlat `D2`/`D3`-ja (`később` érték, a felelős fázis saját kérdése) a Felhasználó jelzésére a B-mintára cserélve (`Q2`); a kör nem visszafelé kompatibilis (`Q3`). `Q1`–`Q8` egyenként, `FT-01`–`FT-09` egy jóváhagyásban lezárva.

## 8. Végrehajtási utasítás

Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8` → `P9` → `P10` → `P11` → `P12`. A `P1` adja az olvasót és a kulcsokat, amelyre a `P2`–`P4` épít; a `P5`–`P7` scriptjei előbb készülnek el a T0-esetükkel együtt (a `P11` T0-része csomagonként, a script mellett), és csak utána szűkül a próza. Csomagonként commit, mindkét nyelvi fán egyszerre; az új scriptek üzenetei a nyelvi tábla `ui` részéből jönnek (előbb a kulcs, utána a kiírás). A `P7` után a `Q5` hatókörében minden lezáró commit egy `phase-commit.py` hívás; a régi próza nem maradhat mellette. Csomagonként: paritás (alap, `--strict`), termék-szöveg, doksi-fa, T0 (a jegyzék szándékolt eltérése → `--accept`, a Naplóban megnevezve); a `P10` után a quick-flow mérete. A T2/T3, az állapotok újragenerálása és a kör `--auto --plan` futása a munka végén, a négy kör közös futásában.

## 9. Dokumentáció

Mérve (grep a `docs/{hu,en}`, a nyitólapok, az `ale-spec-directory-structure.md`, a `framework-development.md` és a meta-prompt fölött, 2026-10-12): `as-project-setup`, `Default flow` / `Alapértelmezett flow`, `ciklusszám` / `cycle number`, `git switch -c`, `fázis-záró commit` / `phase-close`, `preflight`, `round-log`, `main-ahead-check`, `under construction` / `még nincs kitalálva`, Python / Windows, UTF-8.

| Oldal | Szakasz | Változás | Döntés |
|---|---|---|---|
| `docs/{hu,en}/quick-start.md` | `/as-project-setup` (`:19`) | a rövid beállítás: mag + egy jóváhagyás, „még nincs eldöntve”, pótlás `/as-project-setup <szakasz>`-szal | `D1`, `D2` |
| `docs/{hu,en}/full-flow.md` | `00` (`:225` környéke), `01`, fázis-zárás, `main-ahead-check` | a mag és a tábla; `cycle-open.py`, `phase-commit.py`; a belépő felfüggesztés- és formátum-vizsgálata | `D1`, `D6`–`D8` |
| `docs/{hu,en}/conventions.md` | „Branching stratégia” (`:29`, BQ2 `:36`, `:72`), „Fázis-záró commit (PC1)” (`:92`), „Deploy” (`:98`), „HTTPS” (`:202`), „Ale-spec hibajelentés” (`:227`) | a számozás a `cycle-open.py`-é; a zárás egy hívás; a „még nincs eldöntve” érték és a pótlás útja; a formátum-jelölő | `D2`, `D3`, `D6`, `D8` |
| `docs/{hu,en}/routes.md` | „Alapértelmezett flow” / „Default flow” (`:21`) | a bekezdés törlése (a mező megszűnik) | `D5` |
| `docs/{hu,en}/quality-gates.md` | script-lista, Sonar (`:9`) | az új scriptek; a „még nincs eldöntve” ág; a Sonar a mag része | `D1`, `D2`, `D6`–`D8` |
| `docs/{hu,en}/self-healing-loops.md`, `cycle-artifacts.md` | `round-log` | `--items-file` / `--findings-file`, a régi kapcsolók megszűnése | `D9` |
| `docs/{hu,en}/lightweight-flow.md` | „Hogyan indul egy ciklus?” (`:9`), ciklusszám | `cycle-open.py`, `phase-commit.py` | `D12` |
| `docs/{hu,en}/skills-and-agents.md` | `/as-project-setup` (`:9`), preflight, `main-ahead-check` | a `frissítés` ág, a hatókör-őr; a belépő vizsgálatai | `D3`, `D4`, `D7` |
| `docs/{hu,en}/upgrade.md` | „Mit szeretnél?” (`:7`), „Hibaelhárítás” (`:22`) | új sor: „régi formátumú `conventions.md`” → `/as-project-setup frissítés`; a MAJOR kiadás teendője | `D3` |
| `docs/{hu,en}/installation.md`, `platform-integration.md` | Windows (`:16`, `:26`), előfeltételek | a Python-parancs kiválasztása, a 3.9-es minimum | `D11` |
| `docs/{hu,en}/centralized-ci.md` | preflight, deploy-állapotok | a „még nincs eldöntve” a CI-úton (megállás, a mező nevével) | `D2` |
| `docs/{hu,en}/alespec-sdlc.md` | ciklusszám (`:83`, `:201`), `main-ahead-check` | a szám a `cycle-open.py`-ból | `D6`, `D7` |
| `docs/{hu,en}/platform-integration.md` | `round-log` | `--items-file` | `D9` |
| `README.md`, `README-HU.md` | kezdés (`:49`, `:53`), a scriptek száma (`:160`) | a rövid beállítás egy mondatban; a Python-minimum; a települő scriptek száma (+3) | `D1`, `D6`–`D8`, `D11` |
| `ale-spec-directory-structure.md` | telepített scriptek, preflight, `round-log` | az új scriptek; `<python-cmd>` | `D6`–`D9`, `D11` |
| `improvements/meta-improve-prompts.md` | a `00` és `01` sora, a script-tábla, `7/u`, „A promptok aktuális állapota” | az új menet, a három új script, a „még nincs eldöntve” mint általános kimondott állapot, a kör bekezdése | mind |
| `docs/{hu,en}/process-diagram.md`, `living-docs.md`, `model-selection.md`, `docs/{hu,en}/README.md` | — | **nem érintett** (mérve: csak a skill neve vagy a `phase-close` említése, a viselkedés leírása nélkül) | — |
| `improvements/framework-development.md` | 6.1 (T0 sora), 6.8 | a `T0/scripts/*` csoport egy mondatban; új script esete | `D13` |
