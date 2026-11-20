# `list26` — GitLab a GitHub mellett, a szolgáltató kiválasztása a telepítéskor

> **Állapot:** `Master merge kész` (2026-11-20) — GitLab a GitHub mellett, a szolgáltató a telepítéskor választható
> **Branch:** `improve-list26`
>
> **A cél** (a Felhasználó, 2026-11-19): a keret a GitHub mellett GitLabon is teljes értékűen működjön; a
> git-szolgáltatót a telepítéskor lehessen kiválasztani; az Azure DevOps a menüben látszik, de szürke (nem
> választható) — ahogy most a Gemini CLI a platform-menüben. A beszélgetés
> (`improvements/brainstorm/14-gitlab-azure-szolgaltato-valasztas.md`, lezárva) döntései: *„A legyen”* (a
> telepítő kérdez, a 00 átveszi), *„Jó lenne egyszerre a teljes Gitlab támogatást lefedni.”*, *„A Github
> támogatás semmiképp nem törhet el”*, a menü *„a) legyen”* (GitHub, GitLab, Bitbucket Cloud, Bitbucket Server,
> Lokális; Azure szürke), az elfogadás *„a) legyen”* (a céges GitLab personal próbaprojektjén `--local` futás
> és egy valódi pipeline, ezen a gépen regisztrált, csak a projekthez kötött runnerrel; projekt-token van).
> A kör a `main` `7fbec5c`-ről indul; a beszélgetés tényeit a felvétel újramérte (2. szakasz), az eltéréseket
> ott jelöli.

## 1. A kör hatóköre

**Benne van:**

- a telepítő (`install.sh`, `install.ps1`, `prompts/scripts/install-helper.py`): szolgáltató-menü (GitHub,
  GitLab, Bitbucket Cloud, Bitbucket Server, Local; az Azure DevOps szürke), `--git-provider` / `-GitProvider`
  kapcsoló, a választás a telepítés nyilvántartásába (`alespec-install.json`) és központosított úton a `.ci/`
  belépőkbe; a központosított út csak PR-es, CI-támogatott szolgáltatóval (`L26-D1`–`D3`, `D14`);
- a `00-project-setup`: a szolgáltatót a telepítésből veszi, nem kérdezi újra, a hozzáférést kipróbálja
  (`L26-D4`);
- az izolált út GitLabra: a `09a` belépés-ellenőrzése és MR-nyitása, a `09b` MR-állapot-értelmezése és
  beolvasztása, a `lang/*/09-merge.md` belépési üzenete (`L26-D5`–`D7`);
- a központosított út GitLabra: `AS_PROVIDER=gitlab` a `ci-status.sh`-ban, a `ci-run-review-merge.sh`-ban és a
  `ci-run-skill.sh`-ban (felismerés, token, pipa, MR-keresés, MR-komment, fork, cél-ág, `--local`), saját
  üzemeltetésű GitLab (`L26-D8`, `D9`);
- a `glab`-csonk (`tests/tools/glab`) és a T0/T1/T1′ esetek (`L26-D10`); a GitHub-regresszió őre (`L26-D11`);
- a GitLab pipeline-minta (`examples/CI-integration/gitlab/`) és a dokumentáció mindkét nyelven (`L26-D12`);
- elfogadás valódi GitLabon (`L26-D13`).

**Nincs benne:**

- az Azure DevOps kidolgozása — csak szürke menüpont; a CI-scriptek meglévő, félkész `azure` ága érintetlen
  (`L26-D14`);
- a Bitbucket fejlesztése — választható marad, a mai szinten (izolált út a `conventions.md` access-parancsával,
  központosított út nincs);
- a keret saját hibajelentője (`alespec-issue.py`) — a keret GitHub-repójába ír, a projekt szolgáltatójától
  független;
- a GitHub Copilot mint AI-platform (`.github/agents`, `.github/skills`, `.github/copilot/`) — nem
  git-szolgáltató;
- a T0/T1 mátrix új dimenziója — a szolgáltató célzott esetekkel mérve, nem szorzóként (`L26-D10`).

## 2. A mért állapot (2026-11-19, `main` `7fbec5c`)

A beszélgetés a `32b1ac7`-on mért; azóta a `list25` beolvadt, és átírta a két telepítőt és a helpert (a felület
angol). A `prompts/ci/`, a `09a`, a `09b` és a `09` nem változott.

### 2.1 Kétféle „GitHub” a kódban

1. **GitHub Copilot mint AI-platform** — a telepítő GitHub-találatainak nagy része ez (`.github/agents`,
   `.github/skills`, `.github/copilot/settings.json`). A témához nem tartozik.
2. **GitHub mint git-szolgáltató** (PR, merge, pipa, PR-komment) — ez a téma.

### 2.2 A telepítő ma

- **Szolgáltatót nem kérdez.** Az egyetlen GitLab-említés a dokumentáció-link sablonjának súgója
  (`install.sh:1011`, `install-helper.py:203`).
- **A lépések** (`install.sh:1168-1194`, `main`): célmappa → platform (`ask_agent_platform`) → nyelvek
  (`ask_languages`) → a ciklusvég üzemmódja (`ask_sdd_mode`, „Step 2/c”, `:447-533`) → `build_helper_ci_args`
  (`:538-546`) → telepítés.
- **A szürke menüpont mintája:** `install.sh:294` (`${GRAY}○${RESET} Google Gemini CLI`), választáskor
  `:342-353` („🚧  Not implemented yet.”, a támogatott platformok sora, **`exit 0`, telepítés nélkül** — a
  T1-054 ezt méri; `install.ps1:401-412`).
- **A build-time elv** (`install-helper.py:172-178`, `install.sh:59-65`): ami a telepítéskor eldől, az nem marad
  futásidejű `conventions.md`-mezőként — egy átformázott markdown-szekció némán üres értéket adna. A CI-ágens
  ezért a `.ci/` belépőkbe drótozódik: `_CI_AGENT_PLACEHOLDER` és társai (`install-helper.py:280-290`),
  `copy_ci_scripts` (`:343-377`; izolált módban a `.ci/` nem jön létre).
- **Az `SDD mode` átadása a 00-nak:** a 00 a `.ci/` megléte szerint írja a mezőt, nem kérdez
  (`prompts/skills-hu/00-project-setup.md:88,108`); eltérésnél kereszt-ellenőrzés (`:246-249`: `centralized` +
  nincs `.ci/` → STOP; fordítva figyelmeztetés); a `frissítés` ága a `.ci/`-ből javasol (`:187`).
- **A telepítés nyilvántartása:** `alespec-install.json` a platform mappájában (`write_install_info`,
  `install-helper.py:2331-2356`: `platform`, `prompt_lang`, `project_lang`, `docs_base_url` …; a kiírt kulcsokat
  egy explicit sorrend szűri, `:2347-2351` — ami nincs benne, némán kimarad; a `copilot_settings` csak
  értékkel kerül be); olvasója az `alespec-version.py` (`--json` a nyers tartalom, `alespec-version.py:15,258-259`).
  A telepítő minden futáskor újraírja; a korábbi nyilvántartást a helper már ma beolvassa
  (`load_registries`, `:1753`, a `main` `:2781`).
- **A `.ci/` helyőrzői ma** csak a `ci-run-skill.sh`-ban élnek (`:100-114`): a forrásban `__BS_…__` jelölő, amit
  a script üresnek vesz (`case … __BS_*)`); a `ci-status.sh` és a `ci-run-review-merge.sh` ma nem tartalmaz
  helyőrzőt.
- **Nem interaktív alapértékek** (`install.sh:1113-1119`): a nyelvek `en`/`hu`, az `SDD mode` `isolated` („a
  biztonságos irány az alapértelmezés”); a kereszt-hibák a parse-ban (`:1121-1140`, pl. `--ci-agent` csak
  `centralized` mellett, `exit 2`).
- **A helper kapcsolói:** `install-helper.py:2582-2600` (`--sdd-mode`, `--ci-agent` …).
- Méret: `install.sh` 1196, `install.ps1` 1251, `install-helper.py` 2806 sor (`wc -l`).

### 2.3 A 00 és a `conventions.md`

- A kötött mező: `prompts/lang/hu/00-project-setup.md:107` — `Szolgáltató: GitHub | Bitbucket Cloud |
  Bitbucket Server | GitLab | Lokális (nincs PR)`; hozzáférés-próba szolgáltatónként (`:115-120`, GitLab:
  `glab auth status` + `glab repo view <repo>`); `Authentication: CLI (gh / glab / bb) | token | SSH` (`:109`).
- A 00 ma kérdezi a szolgáltatót (`prompts/skills-hu/00-project-setup.md:71`, a T01 git-kérdés része) és
  kipróbálja a hozzáférést.
- A mező kötött értékkészlete gépi: `doc_parsers.py:1670-1673` (`_PROVIDER_VALUES`, `strict`); a
  `conventions-check.py` ellenőrzi (`:30`); a kulcs `status-keys.json` `f_provider` (`:181` hu, `:3167` en).
- Olvasói a promptokban: `09-merge-deploy-test.md:374` (a PR nélküli beolvasztás — helyi `git merge`, a
  szolgáltatótól független), `09b-merge.md:178` (a beolvasztás), `09a-create-pr.md:54,130-132`.

### 2.4 Az izolált út (a fejlesztő gépén)

- **`09a` belépés:** `09a-create-pr.md:54-56` — csak GitHubra (`gh auth status`, STOP, `lang/*/09-merge.md#gh-belepes`
  `:56-58` `gh auth login`); „Más szolgáltatónál ez a pont kimarad.”
- **`09a` PR-nyitás:** `:130-132` — GitHub `gh pr create --base … --head … --title … --body-file …`; GitLab
  `glab mr create --target-branch <target> --title … --description "$(cat …)"` — **a forrás-ág (`--source-branch`)
  és a nem-interaktív kapcsoló (`--yes`) hiányzik**; a `glab mr create` ezek nélkül interaktívan kérdezne
  (következtetés — az E-próba igazolja); Bitbucket a `conventions.md` access-parancsa szerint.
- **`09b` állapot:** `09b-merge.md:164-173` — a döntés GitHub-mezőkre épül (`reviewDecision`,
  `mergeStateStatus: CLEAN|HAS_HOOKS|UNSTABLE|UNKNOWN|BLOCKED|DIRTY|BEHIND`); GitLabra egy zárójeles
  `glab mr view` (`:168`), mezők és értékek nélkül.
- **`09b` beolvasztás:** `:178-184` — `gh pr merge … <--squash|--merge|--rebase> --delete-branch=false`;
  GitLabra zárójeles `glab mr merge` (`:184`), a kapcsolók leképezése nélkül.
- A `09` (PR nélkül) helyi `git merge`-dzsel olvaszt (`09-merge-deploy-test.md:374-392`) — nem érintett.

### 2.5 A központosított út (CI)

- **`AS_PROVIDER` = `github | azure`**: `ci-status.sh:40-42,106,111-117,276-282`;
  `ci-run-review-merge.sh:102,230-236,689-716`. A felismerés sorrendje: `AS_PROVIDER` → `TF_BUILD` (azure) →
  `GITHUB_ACTIONS` (github) → `gh` + token (github). **`--local` módban** a `:689` a felismerés (`:701`) előtt
  `AS_PROVIDER=github`-ot állít, ha a gépen van `gh` — egy bedrótozott szolgáltatót ez felülírna; a `:1198`
  `--local` cél-ága is a `command -v gh`-ra kapuz.
- **GitHub-hívások:** pipa `gh api … -X POST …/statuses` (`gh_post`, `ci-status.sh:172-180`), lekérdezés
  (`gh_query`) `:161`; PR-keresés
  `gh pr list --head --base --state all` (`ci-run-review-merge.sh:359`); PR-komment `gh pr comment`
  (`:385`, más szolgáltatón a szöveg csak a naplóba, `:391-393`); fork az eseményfájlból (`GITHUB_EVENT_PATH`,
  `:406-418`); `--local` cél-ág `gh pr view --json baseRefName` (`:1198-1202`); `--local` token
  `gh auth token` (`:689-697`); a futás URL-je `GITHUB_RUN_ID` (`ci-status.sh:123-125`, `ci-run-review-merge.sh:241-243`).
- **A szolgáltató-független bemenetek:** `AS_HEAD_REF`, `AS_BASE_REF`, `AS_HEAD_SHA`, `AS_PR_ID`,
  `AS_PR_FROM_FORK` (`ci-run-review-merge.sh:98-101,484-494,1196`) — a pipeline adja.
- **Azure:** `ci-run-review-merge.sh:711-714` („UNDER DEVELOPMENT — a PR-kezelés … nem készült el”),
  `ci-status.sh:183-251` (REST, `SYSTEM_ACCESSTOKEN`).
- **`ci-run-skill.sh:756-763`:** a PR megléte `gh`, ennek hiányában `glab` alapján — a sorrend nem a
  szolgáltatóból jön.
- **Üzenetek:** a CI-scriptek minden kiírása a `status-keys.json` `ui` részéből (`ui_text`); a szolgáltatót
  nevező kulcsok: `cist_215`, `cist_216`, `cist_usage` (`AS_PROVIDER (github|azure)`), `cirm_105`, `cirm_067`
  (`prompts/lang/status-keys.json:1850,1888,1980-1991`, és az `en` szeletben).
- **Minták:** `examples/CI-integration/github/` (3 yml + README), `azure-devops/README.md` (nincs minta),
  **GitLab-mappa nincs**; a gyűjtő README szolgáltató-táblája `examples/CI-integration/README.md:5,26`.
- Méret: `ci-run-review-merge.sh` 1276, `ci-run-skill.sh` 1008, `ci-status.sh` 323 sor.

### 2.6 A tesztek

- **`gh`-csonk:** `tests/tools/gh` (390 sor) — PR, komment, commit-státusz, címke, issue; állapot
  `<origin>.gh-stub.json`, napló `<origin>.gh-stub.log`; `GH_STUB_MERGE_STATE` a megállási ágakhoz. A
  végigfutás a `PATH` elejére teszi (`tests/lib/e2e.py:7`), a PR-ág GitHubra állítja a projektet
  (`e2e.py:624-636`, `f_provider` = `GitHub`).
- **`glab`-csonk nincs**; a tesztekben a `glab` csak a PR-nyitó parancs mintájában (`tests/lib/t0.py:572,587`).
- **CI-esetek GitHubra kötve:** T0 `ci-run-review-merge/*` (5 eset: `ce-pre-sonar`, `ce-pre-format`,
  `ce-pre-values`, `no-merge`, `push-skip-guard`; `t0scripts.py:7323-7487`; pl. `no-merge` `:307-345`,
  `AS_PROVIDER="github"` `:332,3066`) és `ci-run-skill/*` (3 eset); a `ci-status.sh`-nak T0-esete nincs, a
  T1-070–072 méri (`install.bats:510-533`; T1-070: `AS_PROVIDER=github|azure` a kimenetben) és a Pester-pár
  (`install.Tests.ps1:584,591`).
- **A nyilvántartás esetei** a T1-ben vannak (T1-080–088); a T0 a telepítést a mátrixból, kapcsoló nélkül méri
  (`tests/lib/t0.py:192-200`); `install-helper/*` T0-esetcsalád nincs.
- **Az interaktív esetek bemenete:** a standard bemenetről a nyelveken túl is válaszoló esetek
  (`install.bats:357, 367, 374, 382, 388, 403, 411, 419, 427, 438, 442, 445, 456, 466, 469, 710, 713, 734, 904,
  907, 911, 1069` — T1-050–053, 055–060, 084, 085, 092, 098), a Pester-párjuk és a `T1/bash32/*` változatuk egy
  új menülépésnél egy sorral több bemenetet kérnek (pl. a T1-057 `'$PROJ' 1 '' '' 2 4 2`).
- **Teljesség:** a `T0/completeness` halmazként méri, hogy minden telepítő-kapcsolót és hibaüzenetet lefed egy
  T1/T1′-eset (`# @case … switches=… errors=…`), és hogy a gépies lépést átvevő scriptnek van T0-esete
  (`framework-development.md` 6.7).
- **A gépen** nincs `glab` (`command -v glab` üres), a `gh` 2.45.0.

### 2.7 A dokumentáció

`grep -i 'gitlab|glab|AS_PROVIDER|szolgáltató|provider'` (a 9. szakasz mérése): `docs/{hu,en}/centralized-ci.md`
42–42 találat (a paraméter-táblák `:154,527`, a felismerés ábrája `:548`, a titkok `:681`, a futtatási példák
`:792,850,878,911`, a „Amit a szolgáltatónál be kell állítani” szakasz `:622`; továbbá `:156` token-sor, `:287`
lépés-ábra, `:454,492` az `as-create-pr` kapuja, `:534` a futtató változói, `:666,699` a titkok, `:740` a
pipeline által hordozott kapcsolók); `installation.md` a lépések (`:30-36`), a flag-tábla (`:44-58`), „A
ciklusvég üzemmódja” (`:64-75`), „A telepített verzió: `alespec-install.json`” (`:77-79`); `conventions.md:23,26`;
`quality-gates.md:197` (en `:196`); `existing-project.md:9`; `skills-and-agents.md:23` (az `/as-create-pr` sora,
GitHub-specifikus); `concepts.md:35`; `examples/CI-integration/README.md:5,14,26,35`;
`ale-spec-directory-structure.md:27,30,189,198,203-204,206,242`; a meta-prompt `:178,199`. (A validálás grep-je
egészítette ki: `--sdd-mode`, `alespec-install.json`, `alespec-version` is.)

### 2.8 Kockázatok

| # | kockázat | súly | kezelés |
|---|---|---|---|
| K1 | **Valódi GitLab nélkül a szemantika nem ellenőrizhető** — az MR-állapot (`detailed_merge_status`), a `glab` JSON-kimenete és kapcsolói verziónként eltérhetnek; a csonk csak azt tudja, amit beleírunk | magas | elfogadás valódi GitLabon a beolvasztás feltételeként (`L26-D13`); a GitLab-mezők a döntésekben `(következtetés)`-ként jelölve |
| K2 | **GitHub-regresszió** a szolgáltató-ágakra bontáskor | közepes | `L26-D11` |
| K3 | **Tokenmodell:** a `CI_JOB_TOKEN` (következtetés) nem ír commit-státuszt és MR-kommentet, és alapból nem pusholhat — projekt-token kell (`api`, `write_repository`) | közepes | a token-ellenőrzés a `CE-PRE`-ben, a minta és a doksi megnevezi (`L26-D8`, `D12`) |
| K4 | **Méret:** 3 shell-script + 2 telepítő + helper + 00/09a/09b két nyelven + ~2×1100 soros doksi + új csonk | közepes | hat csomag (5. szakasz), csomagonként tokenmentes szint |
| K5 | Saját üzemeltetésű GitLab (`GITLAB_HOST`, saját tanúsítvány) | közepes (a céges GitLab ilyen) | minden hívás a `glab`-on át (`L26-D9`); a 00 hozzáférés-próbája és az elfogadás lefedi |

## 3. Döntések

**`L26-D1` — A szolgáltató a telepítéskor dől el** (a beszélgetés A döntése és a menü a) döntése).

- Új lépés a nyelvek után, az `SDD mode` előtt: *„Step 2/c: Where is the git repository hosted?”* (az `SDD
  mode` lépése 2/d lesz). A menü: `1) GitHub` · `2) GitLab` · `3) Bitbucket Cloud` · `4) Bitbucket Server` ·
  `5) Local (no PR)` · `6) ${GRAY}○${RESET} Azure DevOps`. A 6-os választásra a Gemini-minta szövege
  (`install.sh:342-352`): „🚧  Not implemented yet.”, a támogatott szolgáltatók sora — de **az `exit 0` helyett
  újrakérdezés**: a szürke sor nem választható, a korábbi lépések válaszai nem vesznek el (ez a Gemini-sortól
  szándékos eltérés). A felület angol (a T1/T1′ őre méri).
- **Az Enter** (`Q4` → (a), 2026-11-19): a menü egy `[default]` jelölésű sorral kimondja, hogy Enterre a
  szolgáltató most nem dől el — nincs `git_provider`, a 00 kérdez (a `Q1` (a) interaktív párja). Ha az
  újratelepítés örököl egy korábbi értéket (`L26-D2`, `Q5`), az Enter azt tartja meg, és a `[default]` sor ezt
  nevezi meg (pl. `[default: keep gitlab]`) — a shell az értéket a menü előtt kérdezi le (`Q6`, `L26-D2`).
- **Visszalépés nincs** (`Q7` → (a), 2026-11-19): egy rögzített szolgáltató újratelepítéssel nem állítható
  vissza „nincs döntés”-re; ez csak az eltávolítással áll vissza — többplatformos projektben **a projekt minden
  platformjának** eltávolításával, mert az eltávolítás csak a saját nyilvántartást törli (`install-helper.py:2241`),
  és az újratelepítés a többi platform nyilvántartásából örököl (`L26-D2`). Egy rossz érték a helyes kapcsolóval
  mindig javítható.
- Kapcsoló: `--git-provider github|gitlab|bitbucket-cloud|bitbucket-server|local`, PowerShellben
  `-GitProvider`; a helperé `--git-provider`. `--git-provider azure` → `exit 2`, *„Azure DevOps is not
  implemented yet.”*; ismeretlen érték → `exit 2` a lehetséges értékekkel (a `--sdd-mode` mintájára,
  `install.sh:1073-1078`). Flaggel megadott értéket a menü nem kérdez újra. **PowerShellben** a `-GitProvider`
  `[ValidateSet]`-je (`install.ps1:18-48` mintája) az `azure`-t is tartalmazza, különben a paraméter-kötés hibája
  megelőzné az „Azure DevOps is not implemented yet.” üzenetet és az `exit 2`-t; az ismeretlen értéket a
  `ValidateSet` utasítja el (a T1′ a `T1-022` mintájára a `does not belong to the set` szöveget várja, nem
  `exit 2`-t).
- A záró összefoglaló egy sorban kiírja a választást (a nyelvek mintájára, `install.sh:868-875`).
- **A kapcsoló nélküli, nem interaktív telepítés** (`Q1` → (a), 2026-11-19): ha korábbi érték sincs
  (`Q5`), nincs érték — a nyilvántartásba nem kerül `git_provider`, a `.ci/`-be üres `CI_PROVIDER`; a 00 kérdez,
  mint ma (`L26-D4`). Így a meglévő projektek, a pipeline-ok és a tesztek viselkedése nem változik, és a „még
  nem ismert” kimondott állapot (7/u). Interaktív futásban a menü mindig kérdez.
- **Az újratelepítés kapcsoló nélkül** (`Q5` → (b), 2026-11-19): a korábban rögzített szolgáltató
  **öröklődik** (`L26-D2`) — egy frissítés nem ejti el a `gitlab`-ot, és a `.ci/`-ben sem lesz üres a
  `CI_PROVIDER`. Más értékhez a kapcsolót kell megadni.

**`L26-D2` — A választás helye: a telepítés nyilvántartása és a `.ci/` belépők.**

- `alespec-install.json`: új `git_provider` mező (`github` · `gitlab` · `bitbucket-cloud` · `bitbucket-server`
  · `local`), a `prompt_lang` mellé (`install-helper.py:2341-2344`), **és a kulcs-sorrendbe** (`:2347-2350`, a
  `project_lang` után) a `copilot_settings` feltételének mintájára (`:2351`): **csak ha van értéke** —
  különben a kulcs nincs a fájlban (egy csak az `info.update`-be tett kulcs a sorrend-szűrőn némán kiesne,
  feltétel nélkül a sorrendbe téve a hiánya `KeyError`). A `schema` értéke nem változik (új, elhagyható mező; a
  hiánya: a szolgáltató nincs eldöntve — `Q1` (a)). Az `/as-version` sora nem változik.
- **Öröklés** (`Q5` → (b)): kapcsoló nélkül (és interaktívan Enterre) az érték ugyanannak a platformnak a
  korábbi nyilvántartásából jön (a meglévő `load_registries`-szel, `:1753`); ha annak nincs, de a projekt többi
  nyilvántartásában **egyetlen különböző** érték áll (akárhány fájlban), az (a `.ci/` közös, egy második
  platform kapcsoló nélküli telepítése ne írja üresre); ellentmondó értékeknél nem örököl, és egy sorban
  figyelmeztet. A kapcsoló mindig felülírja. Az öröklés forrása csak a megmaradt nyilvántartás:
  platformváltáskor (eltávolítás, majd telepítés — az eltávolítás a nyilvántartást törli, `install-helper.py:2241`)
  a `--git-provider`-t újra meg kell adni.
- **Egy projekt, egy szolgáltató** (`Q8` → (a), 2026-11-19): a végső érték (a kapcsolóé vagy az örökölt) a
  projekt **minden** meglévő nyilvántartásába beíródik, nem csak a telepített platforméba — a helper a többi
  platform nyilvántartását ma is írja (`install-helper.py:2138-2160`, a `plan["others"]` ciklusa), ide kerül a
  `git_provider` frissítése is. Így a közös `.ci/` és minden platform `00`-ja ugyanazt látja, és egy kapcsoló
  nélküli frissítés nem írhatja vissza csendben egy korábbi értékre. Ha egy másik nyilvántartásban eltérő érték
  állt, a felülírásról egy kimeneti sor szól (`  <nyilvántartás>: git_provider <régi> → <új>`, a `:2157` sorának
  mintájára). Az ellentmondó értékek esete (fent) a telepítővel nem áll elő, csak kézi szerkesztéssel vagy két ág
  összeolvasztásával (a nyilvántartás commitolódik). Szolgáltató nélküli futásnál (nincs kapcsoló, nincs
  örökölt érték) a többi nyilvántartáshoz nem nyúl.
- **A közös `.ci/` és az izolált telepítés** (`Q9` → (b), 2026-11-19): izolált módban a helper a `.ci/`-hez nem
  nyúl (`copy_ci_scripts`, `install-helper.py:349-350`). **A feltétel:** a projektben van `.ci/`, **amelyet egy
  másik platform nyilvántartása is tart** (a `compute_plan` `drop`-feltétele, `:1918`) — ha csak a most
  telepített platform tartja, az izolált újratelepítés a `.ci/`-t amúgy is törli (`:1916-1921`), és nincs mitől
  eltérni. Ilyen `.ci/` mellett egy izolált telepítés **`exit 2`**-vel megáll, mielőtt bármit írna, ha
  (1) a végső értéke `github` / `gitlab`, és eltér a `.ci/` nem üres `CI_PROVIDER` sorától; vagy
  (2) a végső értéke `bitbucket-*` / `local` — ez minden ilyen `.ci/` mellett hiba, a sor nélküli vagy üres
  `CI_PROVIDER` mellett is (különben a `L26-D3` őre megkerülhető volna). A sor nélküli (list26 előtti) vagy üres
  `CI_PROVIDER` csak az (1) alól ment fel. Az üres végső érték (nincs kapcsoló, nincs öröklés) nem eltérés: a
  telepítés ilyenkor sem a többi nyilvántartáshoz, sem a `.ci/`-hez nem nyúl.
- **Az üzenet két ága:** (1)-nél a központosított újratelepítést javasolja a `.ci/` **mostani ágensével** (a
  `--print-git-provider` a `ci-run-skill.sh` `CI_AGENT` értékét is visszaadja; `command` ágensnél a
  `--ci-agent-command` is kell): `--sdd-mode centralized --ci-agent <ágens> --git-provider <érték>`; (2)-nél
  kimondja, hogy egy másik platform központosított `.ci/`-je mellett ez az érték nem választható, és a kiutat
  adja: `--git-provider github|gitlab`, vagy előbb a `.ci/`-t tartó platform(ok) izolált újratelepítése vagy
  eltávolítása (ez a `.ci/`-t megszünteti). Az üzenet az `install.sh` `error` és az `install.ps1` `Write-Error`
  hívása (a `T0/completeness` gyűjti), PowerShellben a `-SddMode centralized -CiAgent … -GitProvider …` alakkal
  (a `L26-D3` mintája, `install.ps1:1164`).
- **Interaktívan** (`Q10` → (a), 2026-11-19): az ellenőrzés azonnal fut, amint a válaszból biztos a hiba — a 2/c
  `bitbucket-*` / `local` választásánál rögtön (a (2) ág), egy eltérő `github` / `gitlab` választásnál a 2/d
  izolált válasza (az Enter is) után (az (1) ág) —, ugyanazzal az üzenettel és `exit 2`-vel; az addigi válaszok
  elvesznek (ritka eset: többplatformos, központosított projekt szolgáltató-váltással). Ez az Azure-sor
  újrakérdezésétől (`L26-D1`) szándékosan eltér: ott a sor nem választható, itt a kombináció hibás.
- **A shell a menü előtt kérdezi le** (`Q6` → (b), 2026-11-19): a helper új, csak olvasó módja
  (`--print-git-provider <célmappa> <platform>`; a kimenete egyetlen sor a standard kimeneten:
  `PROVIDER inherited=<érték> ci=<érték> ci_agent=<érték>`, üres értékkel is kiírva, a `plan_value` mintájára
  bontva — `install.sh:568-570`, bash 3.2 alatt és PowerShellben is; a `ci=` és a `ci_agent=` a
  `.ci/ci-run-review-merge.sh` `CI_PROVIDER` és a `.ci/ci-run-skill.sh` `CI_AGENT` sora, csak egy másik platform
  által tartott `.ci/` esetén, különben üres — `Q9`; **a „más platform tartja a `.ci/`-t” jele a nem üres
  `ci_agent=`**, mert a `ci=` egy sor nélküli vagy üres `CI_PROVIDER` mellett is üres, a `CI_AGENT` sor viszont
  minden központosított telepítésben kitöltött, `install.sh:1122-1125`; az ellentmondás figyelmeztetése a
  hibakimenetre) a célmappa és a platform kiválasztása után, a 2/c lépés előtt fut, az `install.sh`-ban és az
  `install.ps1`-ben is. Ebből dolgozik a `[default]` sor (`L26-D1`), a 2/d lépés szürkítése és a kereszt-hiba
  (`L26-D3`), és a záró összefoglaló „(kept from the previous installation)” jelölése. A shell a végső értéket
  (a kapcsolóét vagy az örököltet) **mindig** `--git-provider`-ként adja tovább a helpernek, így a helper telepítő
  ága nem örököl maga, csak a kapott értéket írja — a `.ci/` (`copy_ci_scripts`, `:2771`) és a nyilvántartás
  (`:2781` után) ugyanazt kapja, a sorrendjüktől függetlenül.
- Központosított úton a `.ci/` három belépőjébe egy új helyőrző bedrótozódik, mindhárom scriptbe **új
  sorként**: a forrásban `CI_PROVIDER="__BS_CI_PROVIDER__"` + `case "$CI_PROVIDER" in __BS_*) CI_PROVIDER="" ;;
  esac` (a `ci-run-skill.sh:100-114` mintája), a telepítés után `CI_PROVIDER="gitlab"`, szolgáltató nélkül
  `CI_PROVIDER=""` (a `_CI_AGENT_PLACEHOLDER` mintájára, `install-helper.py:280-288,357-369`). A
  felismerés sorrendje a scriptekben: `AS_PROVIDER` → `CI_PROVIDER` (a telepítésé) → `TF_BUILD` →
  `GITHUB_ACTIONS` → `GITLAB_CI` → `gh` + token. Üres `CI_PROVIDER` mellett a mai sorrend változatlan
  (`L26-D11`); a `--local` mód is ezt a sorrendet követi (`L26-D8`).
- **Miért nem a `lang-keys.json`** (a beszélgetés javaslata): az a projekt-nyelv szelete, más a jelentése; a
  nyilvántartás viszont már ma rögzíti a telepítés döntéseit, és van olvasója (`alespec-version.py --json`).

**`L26-D3` — A központosított út csak PR-es, CI-támogatott szolgáltatóval.** `--sdd-mode centralized` mellett
a `--git-provider` csak `github` vagy `gitlab` lehet; `bitbucket-*` és `local` → `exit 2` (*„Centralized SDD
needs GitHub or GitLab …”*) — a hibát a telepítéskor kapjuk el, nem egy éles PR-en (`install.sh:1121`
elve). Interaktívan a 2/d lépés központosított opciója ilyenkor nem választható (a sor szürke, magyarázattal).
A szolgáltató nélküli központosított telepítés (`Q1` (a)) a mai módon működik: a scriptek a futtatóból
ismerik fel a szolgáltatót. **Az örökölt érték ugyanígy számít:** `--sdd-mode centralized` mellett egy örökölt
`bitbucket-*` / `local` érték → `exit 2` a shellben (a `Q6` lekérdezése után), és az üzenet a
`--git-provider github|gitlab` kapcsolót javasolja (PowerShellben `-GitProvider github|gitlab`, a
`-SddMode` / `-CiAgent` alak mintájára, `install.ps1:1164`); az üzenet az `install.sh` `error` / az
`install.ps1` `Write-Error` hívása, így a `T0/completeness` is gyűjti.

**`L26-D4` — A 00 a telepítésből veszi a szolgáltatót** (az `SDD mode` mintájára, `00-project-setup.md:108`).

- A T01 git-kérdésben a szolgáltató-kérdés kimarad, ha az `alespec-version.py --json` kimenetében van
  `git_provider`: a 00 a kötött mező értékére képezi (`github` → `GitHub`, `gitlab` → `GitLab`,
  `bitbucket-cloud` → `Bitbucket Cloud`, `bitbucket-server` → `Bitbucket Server`, `local` → `Lokális (nincs PR)`
  / `Local (no PR)` — a `f_provider` értékei a projekt nyelvén), a mezőbe írja, egy mondatban közli, honnan
  jött, és hogy más szolgáltatóhoz újratelepítés kell (`--git-provider <érték>`). A hozzáférés-próba
  változatlanul fut (`lang/*/00-project-setup.md:115-120`); bukásnál a mai szabály (`:71`).
- `git_provider` nélkül (`Q1` (a)): a 00 kérdez, mint ma (`:71`), és javasol — a `conventions.md` meglévő
  `Szolgáltató` mezőjéből, ennek híján az `origin` URL-jének hostjából (`github.com` → GitHub, `gitlab` a
  hostban → GitLab, `bitbucket.org` → Bitbucket Cloud; más hostnál javaslat nélkül).
- A `frissítés` ága (`:187` mintájára): a meglévő mezőt a telepítés értéke szerint javasolja; eltérésnél is.
- Kereszt-ellenőrzés (a `:246-249` mellé): `SDD mode: centralized` + a `Szolgáltató` nem `GitHub`/`GitLab` →
  STOP, az újratelepítés parancsával.
- A `00` sablon a `lang/*/00-project-setup.md`-ben; a skill mindkét prompt-nyelven.

**`L26-D5` — A `09a` GitLabon.**

- Az 1.c pont (`09a-create-pr.md:54-56`) GitLab-ága: `glab auth status` (saját hostnál a `GITLAB_HOST`
  szerint); nem nulla kód → STOP minden más munka előtt, az új `lang/*/09-merge.md#glab-belepes` horgony
  szövegével (`glab auth login`, új terminálban, majd újrafuttatás — a `#gh-belepes` párja). A GitHub-ág
  szövege bájtra változatlan; a Bitbucket-ág továbbra is kimarad.
- A PR-nyitás (`:131`) GitLab-sora: `glab mr create --source-branch feature/cycle-NN-<cycle-name>
  --target-branch <target> --title "cycle-NN: <cím>" --description "$(cat …/code-review.md)" --yes` (a
  `--yes` a nem-interaktív futás feltétele; következtetés — az E8 igazolja).

**`L26-D6` — A `09b` 3. lépése GitLabon** — a GitHub-blokk (`09b-merge.md:164-173`) alá egy GitLab-blokk,
saját mezőkkel (következtetés a GitLab API-ja alapján — az E8 igazolja; ha a valódi kimenet eltér, a blokk a
mért értékekre javul):

```bash
glab mr view feature/cycle-NN-<cycle-name> -F json   # state, draft, detailed_merge_status
```

- `state: opened` + `detailed_merge_status: mergeable` → tovább a 4. lépésre (a szolgáltató kimondta: a
  jóváhagyás és a kötelező pipeline teljesül);
- `checking` · `unchecked` · `preparing` · `approvals_syncing` → a szolgáltató még számol: újra néhány
  másodpercenként, legfeljebb egy percig (a `UNKNOWN` párja);
- bármi más (`not_approved`, `requested_changes`, `ci_must_pass`, `ci_still_running`, `conflict`,
  `need_rebase`, `draft_status`, `discussions_not_resolved`, `blocked_status`, `not_open` …) → STOP: a PR
  jóváhagyásra vár (a „bármi más” sor párja — a hallgatás nem enged tovább).

**`L26-D7` — A `09b` 4. lépése GitLabon:** `glab mr merge feature/cycle-NN-<cycle-name> --yes` + a
`Merge típusa` leképezése: `squash` → `--squash`, `merge commit` → kapcsoló nélkül, `rebase` → `--rebase`;
forrás-ág-törlés nincs (a branch policy dönt — a GitHub `--delete-branch=false` párja). A GitHub-sor
(`:181`) bájtra változatlan.

**`L26-D8` — A CI-scriptek GitLab-ága** (`AS_PROVIDER=gitlab`; minden hívás a `glab`-on át — `L26-D9`).

- **Felismerés:** `L26-D2` sorrendje; `GITLAB_CI=true` → `gitlab`. **A `--local` alapérték** (`:689`): üres
  `AS_PROVIDER` mellett előbb a `CI_PROVIDER` (ha nem üres, `export AS_PROVIDER="$CI_PROVIDER"`), csak ennek
  híján a mai `gh`-szabály; a `:690-699` token-ága és a `:1198-1202` cél-ága a `PROVIDER` szerint választ
  (`github` → `gh`, `gitlab` → `glab`), nem a `command -v gh` szerint. Így egy GitLab-projekt `--local` futása a
  gépen lévő `gh` mellett is GitLabon marad; üres `CI_PROVIDER` mellett a GitHub-út a mai. **A sorrend:** a
  szolgáltató feloldása — a `--local` alapérték (`:689`) és a `detect_provider` (`:701`) — a `ce_pre`-ből
  (`:638`, hívása `:1210`) a `main`-be kerül, a `BASE` kiszámítása (`:1196`) elé; a `ce_pre` a kész `PROVIDER`-t
  használja. Ma a `--local` cél-ág (`:1198-1202`) a `ce_pre` előtt fut, amikor `PROVIDER=""` (`:150`).
- **Bemenetek a GitLab-futtatóból**, ha az `AS_*` üres (a fork-felismerés Azure-mintájára,
  `ci-run-review-merge.sh:401-403`): `AS_HEAD_REF` ← `CI_MERGE_REQUEST_SOURCE_BRANCH_NAME`, `AS_BASE_REF` ←
  `CI_MERGE_REQUEST_TARGET_BRANCH_NAME`, `AS_PR_ID` ← `CI_MERGE_REQUEST_IID`, fork ←
  `CI_MERGE_REQUEST_SOURCE_PROJECT_ID` ≠ `CI_MERGE_REQUEST_PROJECT_ID`; a futás URL-je ← `CI_PIPELINE_URL`
  (következtetés — a GitLab előre definiált változói; az E9 igazolja).
- **Token:** `GITLAB_TOKEN` (csak környezeti változóból, CE14); `--local` módban, ha nincs, a helyi `glab`
  bejelentkezésből (a `gh auth token` párja; a pontos parancs a végrehajtáskor mérve a `glab --help`-ből, és
  az E7 igazolja). Hiánya a `CE-PRE`-ben `exit 2`, megnevezve.
- **Pipa** (`ci-status.sh`): `glab api --method POST projects/:id/statuses/<sha>` (`state`, `name`
  `alespec/review-and-test-runner`, `target_url`, `description`); a `failure` → `failed` leképezés; a
  `--query` a `projects/:id/repository/commits/<sha>/statuses` válaszából, visszaképezve. A `--only-if-missing`
  és a távoli csúcs-szabály (`ci-status.sh:33-38`) változatlan.
- **MR-keresés** (`resolve_pr`): `AS_PR_ID` → `glab mr list --source-branch H --target-branch B` (minden
  állapot, a nyitott előre — a `:359` párja); **MR-komment** (`pr_comment`): `glab mr note <iid>` a komment
  fájl tartalmával; fork-MR-en a mai szabály (a szöveg a naplóba).
- **`--local` cél-ág** (`:1198-1202` párja): `glab mr view <ág> -F json` → `target_branch`.
- **`ci-run-skill.sh:756-763`:** a scriptben ma nincs szolgáltató-felismerés (`AS_PROVIDER`: 0 találat), ezért
  új `detect_provider` kerül bele, a másik kettő mintájára (`ci-status.sh:111`, `ci-run-review-merge.sh:230`), a
  `L26-D2` sorrendjével; a PR megléte ennek eredménye szerint (`gh` / `glab`), üres eredménynél a mai `gh` →
  `glab` sorrend.
- **Hibaüzenetek, tippek:** a `fetch-depth` tipp (`:481`) és a push-jog tipp (`:862`) GitLab-sorral
  (`GIT_DEPTH: 0`; a push a projekt-tokennel); a szolgáltatót felsoroló üzenetek `github|gitlab|azure`-ra.
  Minden új szöveg kulcs a `status-keys.json` `ui` részében, mindkét nyelven (a T0 statikus kapuja méri).
- A `[skip ci]` a GitLabon is kihagyja a pipeline-t (következtetés — az E9 igazolja); a `push_evidence`
  változatlan.

**`L26-D9` — Egy eszköz: `glab`.** A CI-scriptek GitLab-ága is `glab`-ot hív (`glab api`, `glab mr …`), nem
`curl`-t: egy hitelesítés (`GITLAB_TOKEN`), egy host-kezelés (`GITLAB_HOST`), egy tanúsítvány-beállítás
(a `glab` konfigurációja) a 00-ban, a 09a/09b-ben és a CI-ben; a csonk a `gh`-csonk mintájára. Ára: a
futtató image-ében `glab` kell — a minta ezt adja (`L26-D12`). A saját üzemeltetésű host és tanúsítvány a
`glab` beállítása, a doksi megnevezi; a 00 hozzáférés-próbája ezt próbálja ki.

**`L26-D10` — A tesztek.**

- **`tests/tools/glab`** (a `tests/tools/gh` mintájára, hálózat és token nélkül): `auth status`, a token-lekérés
  (`L26-D8` mért alakja), `repo view`, `mr create|list|view|merge|note`, `api` (statuses POST/GET); állapot
  `<origin>.glab-stub.json`, napló `<origin>.glab-stub.log`; `GLAB_STUB_MERGE_STATUS` a
  `detailed_merge_status` felülírására; ismeretlen alparancs → `exit 1`.
- **T0** (`tests/lib/t0scripts.py`): `ci-status/gitlab-*` (a pipa ki, `--query`, token hiánya, `failed`
  leképezés), `ci-run-review-merge/gitlab-*` (`no-merge` párja: a csonk naplójában nincs `mr merge`;
  MR-keresés; MR-komment; fork; a GitLab-futtató változóiból vett bemenetek; `--local` cél-ág),
  `ci-run-skill/pr-exists-provider`; `ci-run-review-merge/local-provider` (`CI_PROVIDER="gitlab"` + `gh` a
  `PATH`-on, `--local --dry-run` → a terv sorában `gitlab`, `L26-D8`) — a `--local` cél-ág esete is így, a `gh`
  a `PATH`-on, mert csak így méri a feloldás sorrendjét. A `ci-status.sh` GitLab-ágának T0-esetei
  új esetcsaládot nyitnak (`ci-status/*`), a `t0scripts.py`-ban.
- **T1 + T1′** (azonos azonosítóval, `# @case` sorral, a nyilvántartás T1-080–088 esetei mellé): a
  `--git-provider` minden értéke → `"git_provider"` a nyilvántartásban; kapcsoló nélkül nincs `git_provider`
  kulcs és `CI_PROVIDER=""`; centralizáltan `grep '^CI_PROVIDER="gitlab"' .ci/*.sh` = 3; az öröklés (`Q5`:
  `gitlab`-bal, majd kapcsoló nélkül újratelepítve → a mező és a `.ci/` `gitlab` marad; kapcsolóval felülírva;
  másik platform `gitlab`-bal, majd ez a platform kapcsoló nélkül → `gitlab`; két platform eltérő értékkel, majd
  egy harmadik kapcsoló nélkül → nincs `git_provider`, a figyelmeztetés sora; (az első telepítés minden
  többplatformos esetben központosított, ha a `.ci/` része az esetnek); interaktív Enter örökölt érték
  mellett → az érték marad, a `[default]` sor megnevezi; az összefoglalóban a „(kept from the previous
  installation)” jelölés); a `--print-git-provider` mód (`Q6`: üres / örökölt érték); `--uninstall` után
  (egyplatformos projekt) kapcsoló nélkül újratelepítve → nincs `git_provider`; kétplatformos projektben az egyik
  eltávolítása után az újratelepítése a másikból örököl; két platform (`gitlab`-bal, a második örököl), majd a
  második `--git-provider github`-bal → **mindkét** nyilvántartásban `github`, és az első kapcsoló nélküli
  frissítése után is `github` marad a `.ci/`-ben (`Q8`; **minden lépés `--sdd-mode centralized --ci-agent
  claude-code`-dal**, különben egy izolált frissítés a `.ci/`-t törölné); saját `X`, egy másik nyilvántartásban
  kézzel átírt `Y`, kapcsoló nélküli frissítés → mindenhol `X`, a felülírás kimeneti sorával; szolgáltató nélküli
  futás után a többi nyilvántartás bájtra változatlan; az ellentmondás-eset (a figyelmeztetéssel) **kézzel
  átírt** nyilvántartással épül fel, mert a telepítő nem hoz létre ilyet; központosított `.ci/` (`gitlab`) mellett
  egy másik platform izolált `--git-provider github`-bal, illetve `--git-provider local`-lal → `exit 2`, semmi nem
  íródik, az üzenet a központosított újratelepítést javasolja a `.ci/` ágensével; a `local` ága a kiutat adja
  (`Q9`); sor nélküli és `CI_PROVIDER=""` `.ci/` mellett izolált `--git-provider github` → nincs hiba, ugyanott
  `--git-provider local` → `exit 2`; egyplatformos, központosított `gitlab`, majd ugyanez izoláltan
  `--git-provider bitbucket-cloud`-dal → `exit 0`, a `.ci/` törölve, a nyilvántartásban `bitbucket-cloud`;
  **központosított `gitlab` `.ci/` mellett egy másik platform kapcsolók nélkül (az `upgrade.md:16` parancsa) →
  `exit 0`**, a nyilvántartásában `gitlab` (örökölt, egyezik a `.ci/` értékével), a `.ci/` bájtra változatlan;
  a `--print-git-provider` sora: `inherited=` üres / örökölt, `ci=` üres `.ci/` nélkül, saját `.ci/` mellett és
  sor nélküli `.ci/` mellett, `ci=gitlab ci_agent=claude-code` egy másik platform központosított `.ci/`-je
  mellett; interaktívan (`Q10`) egy másik platform `.ci/`-je mellett a 2/c `local` → azonnal `exit 2`, a 2/c
  eltérő `github` + 2/d Enter → `exit 2`, a 2/c eltérő `github` + 2/d központosított → átmegy; `--git-provider local`
  után `--sdd-mode centralized --ci-agent claude-code`, kapcsoló nélkül → `exit 2` (`L26-D3`);
  az `azure` és az ismeretlen érték hibája (a T1′-ben az ismeretlen érték a `ValidateSet` `does not belong to the
  set` hibája, a `T1-022` mintájára), a `centralized` × `bitbucket-*` / `local` hibája; az interaktív
  menü (Enter → nincs érték, `Q4`; a szürke Azure újrakérdez; a 2/d lépés szürke központosított sora); a
  T1-070/T1′-pár elvárt szövege a bővített felsorolásra. A meglévő interaktív esetek (2.6) bemenete egy `''`
  sorral bővül (Enter = nincs döntés), az elvárásuk változatlan (`L26-D11`).
- A referencia-jegyzék (`tests/golden/manifest.txt`) a `.ci/` új helyőrzője miatt változik:
  `--level 0 --accept`, az `accept.md` összegzése a Naplóba.
- **A végigfutás** (`Q2` → (b), 2026-11-19): a kör `type: e2e`-vel zár; a meglévő öt ág változatlan, a PR-ág
  (`09a` → `09b`, `gh`-csonkkal) a GitHub-utat a módosított skillekkel méri. Új GitLab-ág nincs — a skillek
  GitLab-ágát a valódi GitLab méri (`L26-D13`).

**`L26-D11` — A GitHub nem törhet el** (a Felhasználó kemény feltétele).

- A GitHub-ágak szövege, parancsai, kimenete és hibaüzenetei változatlanok: a `09a`/`09b` GitHub-sorai
  bájtra azonosak (E1 méri a `git diff`-fel), a CI-scriptek GitHub-hívásai (`gh …`) változatlanok.
- Minden meglévő T0/T1/T1′ eset változatlan elvárással zöld; kivétel csak a szolgáltatót felsoroló hibaüzenet
  (T1-070 és párja: `github|azure` → `github|gitlab|azure`), a Naplóban megnevezve. **Kimondott kivétel még:**
  az interaktív T1/T1′-esetek (és a `T1/bash32/*`) standard bemenete egy `''` sorral bővül, a szolgáltató-menü
  válaszával (`Q4`); az elvárásuk változatlan, a Napló sorolja őket.
- Új T0-eset: ugyanaz a `ci-run-review-merge.sh --local --dry-run` futás `CI_PROVIDER=""`-rel és
  `CI_PROVIDER="github"`-bal ugyanazt a lépés-sort adja (a bedrótozás nem vált ki eltérést).
- Csomagonként a tokenmentes szint zöld (8. szakasz); a kör végén a végigfutás (`type: e2e`, `Q2`) — a PR-ága a
  `09a`/`09b` GitHub-útját a módosított szöveggel futtatja.

**`L26-D12` — Minta és dokumentáció.**

- `examples/CI-integration/gitlab/gitlab-pr-round.example.yml` + `README.md` (a `github/` mintájára): MR-pipeline
  (`rules: - if: $CI_PIPELINE_SOURCE == "merge_request_event"`), `GIT_DEPTH: 0`, `glab` a job image-ében,
  `GITLAB_TOKEN` maszkolt CI-változóként (projekt-token, `api` + `write_repository`, legalább Developer szerep),
  a push-cél beállítása a tokennel, a telepítő hívása `--git-provider gitlab`-bal; az
  `always()`-ág párja (`when: always`) a piros pipához. A gyűjtő README szolgáltató-táblájában a GitLab-sor.
- A dokumentáció a 9. szakasz szerint, mindkét nyelven.

**`L26-D13` — Elfogadás valódi GitLabon** (a beszélgetés a) döntése; a beolvasztás feltétele): a céges
(saját üzemeltetésű) GitLab personal próbaprojektjén, projekt-tokennel —
(1) `ci-run-review-merge.sh --local` (MR-keresés, pipa, MR-komment, cél-ág) — E7;
(2) egy pipeline a mintával, ezen a gépen regisztrált, csak a projekthez kötött runnerrel — E9.
(3) az izolált út: egy kis ciklus végén `/as-create-pr` → `/as-merge` izolált módban — E8 (`Q3` → (a),
2026-11-19: a `09a`/`09b` GitLab-ága máshol nem fut valódi GitLab ellen). Ezeket a Felhasználó
futtatja (a céges hálózat, a token és a runner az övé); az eredmény a Naplóba.

**`L26-D14` — Az Azure DevOps csak szürke menüpont.** `--git-provider azure` → `exit 2`; a CI-scriptek
`azure` ága, az `AS_PROVIDER=azure` futásidejű útja és az `examples/CI-integration/azure-devops/` érintetlen.

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| `Q1` | A kapcsoló nélküli (nem interaktív) telepítés és a meglévő projekt újratelepítése: mi a szolgáltató, ha nincs `--git-provider`? (a) nincs érték: a nyilvántartásba nem kerül `git_provider`, a `.ci/`-be üres `CI_PROVIDER`, a 00 kérdez, mint ma (javaslat a `conventions.md` mezőjéből, ennek híján a `origin` URL-jéből) — **ajánlás**: a mai projektek, a pipeline-ok és a tesztek viselkedése nem változik, és a 7/u elve szerint a „még nem ismert” kimondott állapot; (b) a beszélgetés javaslata: a `conventions.md` mezőjéből, ennek híján GitHub, kérdés nélkül — a hallgatás GitHubot jelent, egy GitLab-projekt nem interaktív telepítése csendben GitHubra áll | lezárva (2026-11-19) | **(a)** — „(a) Nincs érték” → `L26-D1`, `D2`, `D4` |
| `Q2` | A kör teszt-típusa. (a) `type: auto` (T0 + T1 + T1′, token nélkül); (b) `type: e2e` — a végigfutás PR-ága (`09a` → `09b`, `gh`-csonkkal) a GitHub-utat a skillek szintjén is méri, ≤ 2 USD, ~20 perc — **ajánlás**: a kör a `09a`/`09b` promptját írja, és a „GitHub nem törhet el” feltételt csak a végigfutás méri skill-szinten; (c) `e2e` + új GitLab PR-ág `glab`-csonkkal — a mért 1,59 USD-hez kb. +0,3 USD (következtetés), a 2 USD-s keret közelébe ér | lezárva (2026-11-19) | **(b)** — „(b) e2e” → `L26-D10`, `D11`, 6.1 |
| `Q3` | Az elfogadás kiterjesztése az izolált útra: a céges GitLab próbaprojektjén egy kis ciklus `/as-create-pr` → `/as-merge` (izolált mód) — E8. (a) igen — **ajánlás**: a `09a`/`09b` GitLab-ága (`L26-D5`–`D7`) máshol nem fut valódi GitLab ellen, a K1 itt a legnagyobb; (b) nem — a két CI-próba marad | lezárva (2026-11-19) | **(a)** — „(a) Igen, E8 is” → `L26-D13`, E8 |
| `Q4` | (validálás, 2. lelet) Mit jelent az Enter a szolgáltató-menüben? (a) „most nem döntöm el”: nincs `git_provider`, a 00 kérdez — a `Q1` (a) interaktív párja, `[default]` sorral; a meglévő interaktív esetek egy `''` sort kapnak, elvárásuk változatlan — **ajánlás**; (b) nincs alapérték, újrakérdez; (c) Enter = GitHub — a hallgatás GitHubot jelentene | lezárva (2026-11-19) | **(a)** — „(a) Most nem döntöm el” → `L26-D1`, `D10`, `D11` |
| `Q5` | (validálás, 14. lelet) Kapcsoló nélküli újratelepítés, ha korábban volt szolgáltató: (a) elvész, a doksi kimondja, hogy a kapcsolót újra meg kell adni; (b) öröklődik a korábbi nyilvántartásból (és a `.ci/`-be is az kerül) — **ajánlás**: a frissítés ne ejtse el a `gitlab`-ot, és a `--local` ne álljon a gépen lévő `gh` miatt GitHubra | lezárva (2026-11-19) | **(b)** — „(b) Öröklődik” → `L26-D1`, `D2`, `D10`; 9. (`upgrade.md`, `installation.md`) |
| `Q6` | (validálás 2. kör, 1. lelet) A shell (`install.sh` / `install.ps1`) a menüket a helper előtt futtatja, és a nyilvántartást nem olvassa — honnan tudja az örökölt értéket (`[default]` sor, „(kept …)”, a központosított × örökölt `bitbucket`/`local` hiba)? (a) a helper `PLAN` sora viszi, a menü nem nevezi meg; (b) a helper új, csak olvasó módja a menü előtt — **ajánlás**: a menü megnevezi, a 2/d szürkül, a hiba a shellben (a teljesség-kapu látja) | lezárva (2026-11-19) | **(b)** — „(b) Lekérdezés a menü előtt” → `L26-D1`, `D2`, `D3`, `D10`, P1 |
| `Q7` | (validálás 2. kör, 7. lelet) Visszaállítható-e újratelepítéssel a „nincs döntés” állapot? (a) nem, kimondva — csak az eltávolítással; rossz érték a helyes kapcsolóval javítható — **ajánlás**; (b) új `--git-provider none` érték | lezárva (2026-11-19) | **(a)** — „(a) Nincs visszalépés” → `L26-D1`, 9. (`installation.md`) |
| `Q8` | (validálás 3. kör, 1. lelet) A szolgáltató platformonként rögzített (`alespec-install.json`), a `.ci/` viszont közös: A `gitlab`-bal, B örököl, B-t `--git-provider github`-bal újratelepítik — A következő kapcsoló nélküli frissítése a `.ci/`-t csendben `gitlab`-ra írja vissza, és a két platform `00`-ja más szolgáltatót vesz át (az `alespec-version.py` csak a saját fájlt olvassa). (a) a végső érték a projekt **minden** nyilvántartásába beíródik (a helper a többit ma is írja, `install-helper.py:2138-2160`) — **ajánlás**: egy projekt, egy szolgáltató; (b) eltérő értéknél nincs öröklés, csak figyelmeztetés — a `Q5` céljával ellentétes; (c) a doksi kimondja, hogy szolgáltató-váltáskor minden platformot a kapcsolóval kell újratelepíteni | lezárva (2026-11-19) | **(a)** — „a) legyen” → `L26-D2`, `D10`, E2, 9. (`installation.md:100`) |
| `Q9` | (validálás 4. kör, 1. lelet) Izolált módban a helper a `.ci/`-hez nem nyúl (`install-helper.py:349-350`): egy központosított platform `.ci/`-je (`gitlab`) mellett egy másik platform izolált `--git-provider github`-bal minden nyilvántartásba `github`-ot írna, a `.ci/` `gitlab` maradna, és egy izolált `local` a `L26-D3` őrét is megkerülné. (a) a helper izoláltan is átírja a `.ci/` `CI_PROVIDER` sorát és a hash-eket; (b) eltérésnél (vagy központosítottan nem támogatott értéknél) `exit 2`, a központosított újratelepítés javaslatával — **ajánlás**: kevés kód, a hiba a telepítéskor; (c) kimondva marad, a `L26-D2` szűkül | lezárva (2026-11-19) | **(b)** — „(b) Eltérésnél exit 2” → `L26-D2`, `D10`, E2, 9. (`installation.md:100`, `upgrade.md` „Hibaelhárítás”) |
| `Q10` | (validálás 5. kör, 4. lelet) A `Q9` interaktív útja: egy másik platform központosított `.ci/`-je mellett a 2/c `local` / `bitbucket` választás után a 2/d-ben nincs érvényes sor, egy eltérő `github` / `gitlab` csak központosítottan választható. (a) az ellenőrzés azonnal fut, amint a hiba biztos, `exit 2` ugyanazzal az üzenettel — **ajánlás**: kevés kód, ritka eset; (b) a menük előre kizárják (szürke sorok) — több menükód és interaktív eset | lezárva (2026-11-19) | **(a)** — „(a) Ellenőrzés, majd exit 2” → `L26-D2`, `D10`, E2 |

## 5. Végrehajtási csomagok

| csomag | tartalom | döntés |
|---|---|---|
| **P1** — telepítő | `install.sh`, `install.ps1`, `install-helper.py`: menü (2/c), `--git-provider`, a `centralized` kereszt-hibája és az izolált telepítés `.ci/`-őre (`Q9`, `Q10`), az összefoglaló sora, a `git_provider` a nyilvántartásban (feltételes kulcs), az öröklés és a `--print-git-provider` mód (a menü előtt), a `CI_PROVIDER` helyőrző a `.ci/`-ben (a három scriptben is a helyőrző sora, `__BS_` jelölővel); T1 + T1′ esetek; a meglévő interaktív T1/T1′/`bash32` esetek bemenete (`''` sor); `--level 0 --accept`; a 9. szakasz P1-sorai | `L26-D1`–`D3`, `D14`, `D10`, `D11` |
| **P2** — 00 | `prompts/skills-{hu,en}/00-project-setup.md`, `prompts/lang/{hu,en}/00-project-setup.md`: a szolgáltató a telepítésből, a `frissítés` ága, a kereszt-ellenőrzés; a 9. szakasz P2-sorai | `L26-D4` |
| **P3** — izolált út | `09a-create-pr.md`, `09b-merge.md` (hu + en), `lang/{hu,en}/09-merge.md` (`#glab-belepes`); a 9. szakasz P3-sorai | `L26-D5`–`D7` |
| **P4** — `glab`-csonk | `tests/tools/glab` + önálló próbája (a csonk alparancsai egy eldobható tárolón) | `L26-D10` |
| **P5** — CI-scriptek | `ci-status.sh`, `ci-run-review-merge.sh`, `ci-run-skill.sh`: a GitLab-ág; `status-keys.json` `ui` kulcsok (hu + en); a T0 `gitlab-*` esetek és a `L26-D11` összevető esete; T1-070 + Pester-pár | `L26-D8`, `D9`, `D10`, `D11` |
| **P6** — minta + doksi | `examples/CI-integration/gitlab/`, a gyűjtő README; a 9. szakasz többi sora; `framework-development.md`, a meta-prompt; a végrehajtás végén az E7–E9 kérése (8.7), a mért tények a doksiba | `L26-D12`, `D13` |

## 6. Elfogadási próbák

| # | próba | mérés |
|---|---|---|
| E1 | **GitHub-regresszió** | `git diff main -- prompts/skills-{hu,en}/09a-create-pr.md prompts/skills-{hu,en}/09b-merge.md`: a GitHub-sorok változatlanok, csak GitLab-sorok jöttek; a meglévő T0 `ci-run-review-merge/*` és `ci-run-skill/*`, a T1-070–072 (`ci-status.sh`) és a T1/T1′ CI-esetek zöldek (a T1-070 elvárása és az interaktív esetek `''` bemenete a Naplóban nevezett eltéréssel); a `L26-D11` összevető esete zöld |
| E2 | **A telepítő** | próba-telepítések egy scratch-projektbe: minden `--git-provider` érték → a `git_provider` mező; `azure` és ismeretlen érték → `exit 2`, az üzenettel; `--sdd-mode centralized --git-provider local` → `exit 2`; kapcsoló nélkül (korábbi érték nélkül) a nyilvántartásban nincs `git_provider` kulcs; `gitlab` után kapcsoló nélkül újratelepítve a mező `gitlab` marad (`Q5`), egy másik platformé is örököl, ellentmondó értékeknél nincs öröklés és figyelmeztet; örökölt `local` + `--sdd-mode centralized` → `exit 2`; a záró összefoglalóban a szolgáltató sora (örökölt értéknél „(kept from the previous installation)”); interaktívan a 2/d központosított sora `local` mellett szürke; `--uninstall` után (egy platform) kapcsoló nélkül nincs `git_provider`, két platformnál a másikból örököl; két platformnál a második `--git-provider github`-bal → mindkét nyilvántartásban `github`, az első kapcsoló nélküli frissítése nem írja vissza (`Q8`, központosítottan); kézzel átírt eltérő érték felülírása a kimeneti sorral; központosított `.ci/` mellett izolált, eltérő vagy `local` érték → `exit 2`, írás nélkül (`Q9`), sor nélküli / üres `CI_PROVIDER` mellett az eltérő `github` átmegy, a `local` nem; a „még egy platform” út (`upgrade.md:16`) központosított projektben `exit 0`, a `.ci/` változatlan; interaktívan a `Q10` két megállása; a T1/T1′ interaktív esete: Enter → nincs érték (`Q4`), a szürke Azure újrakérdez |
| E3 | **A `.ci/` bedrótozás** | `--sdd-mode centralized --ci-agent claude-code --git-provider gitlab` → `grep '^CI_PROVIDER="gitlab"' .ci/*.sh` 3 találat; kapcsoló nélkül `CI_PROVIDER=""` |
| E4 | **A 00** | a telepített `as-project-setup` (hu és en) a szolgáltatót az `alespec-version.py --json`-ból veszi; a `git_provider` nélküli ág (kérdez, javaslattal — `Q1` (a)) és a kereszt-ellenőrzés szövege megvan (`grep` a build kimenetén) |
| E5 | **A `glab`-csonk és a GitLab-ágak** | a T0 `gitlab-*` esetek és a `ci-run-skill/pr-exists-provider` zöld (köztük a `ci-run-review-merge/local-provider`); a csonk naplójában `mr merge` nincs; a `git diff main -- prompts/ci/` hozzáadott sorai között nincs `curl` (`L26-D9`); a `git diff main -- prompts/ci/` az `azure` ágak sorait nem érinti (`L26-D14`) |
| E6 | **Kapuk és söprés** | `lang-parity-check.py` (+ `--strict`), `docs-tree-check.py` (`DG10`: az új `AS_*` hivatkozások; a doksiba került `CI_*` / `GITLAB_*` nevek mindegyike előfordul a `prompts/ci/*.sh`-ban — `grep -ohE` a `centralized-ci.md`-ből, nevenként egy `grep -q` a scriptekben, mert a `DG10` csak az `AS_*`-ot méri, `docs-tree-check.py:530`), `product-text-check.py --check`, `improvement-status.py --check` zöld; a `docs`, `prompts`, `examples` fán a régi, kételemű felsorolás (`github` és `azure` egymás mellett: `github\|azure`, `github \| azure`, `` `github` / `azure` ``) a szolgáltatót felsoroló helyeken 0 (`grep -rnE`); a telepített `as-quick-flow` ≤ 445 sor (nem érintett, mérve) |
| E7 | **Valódi GitLab, `--local`** (a Felhasználó) | a próbaprojekten egy MR-rel: `.ci/ci-run-review-merge.sh --local` (`AS_PROVIDER` nélkül, a gépen lévő `gh` mellett is `gitlab`-ként fut) → az MR megtalálva, a pipa kint (`alespec/review-and-test-runner`), az MR-komment kint, a cél-ág az MR-ből; a kimenet a Naplóba |
| E8 | **Valódi GitLab, izolált út** (a Felhasználó; `Q3` → (a)) | `/as-create-pr` → MR nyílik kérdés nélkül; `/as-merge` → a `detailed_merge_status` értelmezése, megállás jóváhagyás nélkül, beolvasztás után `merged`; a mért mezők a Naplóba (eltérésnél a `L26-D6` blokk javul) |
| E9 | **Valódi GitLab pipeline** (a Felhasználó) | a minta a próbaprojektben, helyi, projekthez kötött runnerrel: MR-pipeline fut, a pipa kint, az MR-komment kint, a bizonyíték push-a `[skip ci]`-vel nem indít új pipeline-t, a beolvasztás az emberé |
| E10 | **A kör tesztje** | `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list26.md` (`type: e2e`) zöld — a végigfutás PR-ága (`09a` → `09b`) is; az azonosító, a költség és az idő a Naplóba |

### 6.1 Tesztelés

A kör a két telepítőt, a helpert, három CI-scriptet és négy skillt (`00`, `09a`, `09b` két nyelven) ír, és új
csonkot vezet be. A telepítők ágait a T1/T1′, a telepített fát és a scriptek ágait (a `glab`-csonkkal) a T0
méri, token nélkül. A `09a`/`09b` szövegét csak a végigfutás PR-ága futtatja (`09a` → `09b`, `gh`-csonkkal),
és a Felhasználó kemény feltétele, hogy a GitHub-út nem törhet el — ezért a kör **`type: e2e`**-vel zár (`Q2` →
(b), a Felhasználó kérése, 2026-11-19): legfeljebb 2 USD, ~20 perc. GitLab-ág a végigfutásban nincs; a skillek
GitLab-ágát a valódi GitLab méri (E7–E9). Felmentett skip nincs.

```framework-test
type: e2e
skip_exemptions: []
```

A `type: e2e` csak a Felhasználó kérésére: a végigfutás tokenbe kerül (legfeljebb 2 USD, ~20
perc), ezért a kör alapból a tokenmentes rétegekkel zár.

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list26.md`
kimenete (2026-11-19):

```
Keret-teszt — típus: e2e; terv: improvements/improvement-cycles/improve-list26.md (type: e2e)
  rétegek: T0; T1; T1′; végigfutás (E2E)
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 781; becsült idő: 264.8 perc
  ⚠ a becslés meghaladja a 60 percet — a futás a határidőnél leáll
  végigfutás: hu-hu · modell: haiku, effort: low (a subagentek is) · keret: 2.00 USD a teljes futásra
    1. fő lánc: 00-project-setup → run-tests → 01-add-cycles → 02-write-spec → 03a-write-code-plan → 03b-write-test-plan → 04-write-tasks → 05-analyze → 06-implement → 07-validate → 08-doc-sync → 09-merge-deploy-test
    ág `pr` (a `08-doc-sync` után): 09a-create-pr → 09b-merge
    ág `qf` (a `00-project-setup` után): quick-flow → validate-quick-flow
    ág `sc` (a `00-project-setup` után): small-change
    ág `sc-size` (a `00-project-setup` után): small-change.size
```

A T0/T1/T1′ becslése a kör munkafájában **korábbi futásidők nélkül** készült (a gitignore-olt `tests/results/` és a
`case-times.json` csak a fő munkapéldányban van), ezért az alapértékekkel számol. Ugyanezen a gépen a
`list25` záró `auto` futása (760 eset) mért időkkel 4,7 perc becslés mellett **7,1 perc** volt
(`tests/results/latest/summary.md`, 2026-11-18). A kör ~20–30 új esete ezt érdemben nem növeli
(következtetés); a végigfutás ehhez ~20 percet és legfeljebb 2,00 USD-t ad (`framework-development.md` 6.4:
mérve 17,4 perc, 1,59 USD). A végrehajtás első szint-futása után a becslés újra kérhető (8. szakasz, 8. pont).

## 7. Napló

- 2026-11-19 — felvétel a `brainstorm: 14`-ből; a tények újramérve a `main` `7fbec5c`-n. Eltérés a
  beszélgetéstől: a telepítő sorai a `list25` óta eltolódtak (2.2); a `09a` GitLab-parancsából hiányzik a
  `--source-branch` és a `--yes` (2.4); a választás helye a `lang-keys.json` helyett a telepítés nyilvántartása
  (`L26-D2`). Nyitott kérdés: `Q1`, `Q2`, `Q3`.
- 2026-11-19 — `Q1` lezárva: (a) — kapcsoló nélkül nincs érték, a 00 kérdez, mint ma (`L26-D1`, `D2`, `D4`, a 9.
  szakasz két sora).
- 2026-11-19 — `Q2` lezárva: (b) — `type: e2e`, a meglévő ágakkal (`L26-D10`, `D11`, 6.1, E10).
- 2026-11-19 — `Q3` lezárva: (a) — az elfogadás az izolált útra is kiterjed (`L26-D13`, E8). Nyitott kérdés nincs.
- 2026-11-19 — validálás (`improvement-validator`, 1. kör): 14 lelet — 12 javítható, mind javítva (a mérések
  újramérve: a Gemini-ág `exit 0`-ja, a `--local` `gh`-szabálya, a nyilvántartás kulcs-sorrendje, a `__BS_`
  helyőrző); 2 döntés → `Q4` (a) (Enter = nincs döntés), `Q5` (b) (az újratelepítés örököl). Érintett: `L26-D1`,
  `D2`, `D8`, `D10`, `D11`, P1, P5, P6, E1, E2, E5–E7, 2.2, 2.5–2.7, 6.1, 8., 9.
- 2026-11-19 — validálás, 2. kör: 11 lelet — 9 javítható, mind javítva (újramérve: a shell a helper előtt fut
  és csak a `PLAN` sort olvassa, `install.sh:634-635`; a `copy_ci_scripts` `:2771` a `load_registries` `:2781`
  előtt; a `ce_pre` `:1210` a `--local` cél-ág `:1198-1202` után; az eltávolítás a nyilvántartást törli
  `:2241`); 2 döntés → `Q6` (b) (a shell a menü előtt kérdez le), `Q7` (a) (nincs visszalépés). Érintett:
  `L26-D1`–`D3`, `D8`, `D10`, P1, E2, E6, 9.
- 2026-11-19 — validálás, 3. kör: 4 lelet — 3 javítható, javítva (a `Q7` mondata többplatformos projektre, az
  eltávolítás esetei; a PowerShell `ValidateSet` és üzenet-alak, mérve `install.ps1:18-48,1164`; három
  doksi-hely); **1 döntés kell** (a szolgáltató platformonként rögzített, a `.ci/` közös — mérve: a helper a
  többi nyilvántartást ma is írja, `install-helper.py:2138-2160`). A skill három körös korlátja miatt a
  validálás itt megállt; a kör `Specifikáció alatt` marad.
- 2026-11-19 — `Q8` lezárva: (a) — a végső szolgáltató a projekt minden nyilvántartásába beíródik (`L26-D2`,
  `D10`, E2, 9.). Nyitott kérdés nincs; a `L26-D2` változása miatt újravalidálás kell.
- 2026-11-19 — újravalidálás (4. kör): 2 lelet — 1 javítható, javítva (az ellentmondás-eset kézzel épül, a
  felülírás kimeneti sora, a szolgáltató nélküli futás esete, a `Q8`-eset központosítottan); 1 döntés → `Q9` (b)
  (mérve: `copy_ci_scripts` izoláltan visszatér, `install-helper.py:349-350`). Érintett: `L26-D2`, `D10`, E2.
- 2026-11-19 — újravalidálás, 5. kör: 8 lelet — 7 javítható, javítva (a `Q9` feltétele a más platform által tartott
  `.ci/`-re szűkítve, mérve `install-helper.py:1916-1921`; az üzenet két ága és az ágens forrása; a felmentés
  hatóköre; a `--print-git-provider` kimeneti sora; a hibát nem adó ágak esetei; a 9. szakasz és a P1; a
  körszám); 1 döntés → `Q10` (a) (interaktívan azonnali ellenőrzés, `exit 2`). Érintett: `L26-D2`, `D10`, P1,
  E2, 9.
- 2026-11-19 — újravalidálás, 6. kör: 0 lelet; a validátor megjegyzése (a `.ci/` tartásának jele a nem üres
  `ci_agent=`) egy félmondatként a `L26-D2`-be került. **Összesen hat kör, 39 lelet: 32 javítva, 7 kérdésből
  döntés (`Q4`–`Q10`, a `Q8` a validálás megállása után).** Állapot: `Végrehajtásra kész`.
- 2026-11-19 — **P1 kész** (telepítő). `install.sh` / `install.ps1`: a 2/c szolgáltató-menü (a szürke Azure
  újrakérdez, Enter = nincs döntés / a korábbi érték, `[default: keep …]`), a ciklusvég lépése 2/d lett (a
  központosított sora `bitbucket-*` / `local` mellett szürke), `--git-provider` / `-GitProvider` (`azure` → `exit 2`,
  a `ValidateSet` az `azure`-t is tartja), a `--print-git-provider` lekérdezés a menük előtt, a kereszt-ellenőrzés
  (`L26-D3`, `Q9` két ága, `Q10`: interaktívan a 2/c után és a 2/d után), az összefoglaló „Git provider:” sora. A
  helper: `--git-provider`, `--print-git-provider`, a `CI_PROVIDER` helyőrző (a három `.ci/` belépőben új sorként,
  `__BS_` jelölővel), a feltételes `git_provider` kulcs a `project_lang` után, a `sync_git_provider` (minden más
  nyilvántartásba, a felülírás sorával). Új T1/T1′-esetek: T1-099–T1-112 (azonos azonosítóval, `# @case` sorral). A
  meglévő interaktív esetek bemenete egy `''` sorral bővült (a lista kimondott kivétele, az elvárásuk változatlan):
  T1-050–053, 055–061, 084, 085, 092, 098 — a T1′-ben és a `T1/bash32/*` alatt ugyanezek. Próbák: T1 239 pass
  (`tests/results/20261119T133411Z-dev`), T1′ 101 pass (`…133533Z-dev`, a `.ps1` ↔ `.sh` fa-egyezéssel), T0
  `--accept` (`…134028Z-dev`): 144-ből 120 kombináció változott, mind pontosan a három `.ci/*.sh` (a `CI_PROVIDER`
  sor) — az izolált 24 változatlan; utána T0 451 pass (`…134109Z-dev`, a `T0/completeness` az új kapcsolókat és
  üzeneteket lefedettnek látja); nyelvi paritás (+ `--strict`), doksi-fa, termék szövege zöld. **Kiderült:** a
  háttér-munkamenet `PATH`-jából hiányzik az nvm Node-mappája (`~/.nvm/versions/node/v26.13.0/bin`), ahol a `copilot`
  CLI áll — az első T1-futás 24 `T1/selftest/*/copilot` esete ezen bukott (`--selftest rc=2`, a `copilot` nincs a
  `PATH`-on); a mappát a `PATH` elejére téve zöld. Ez környezeti, nem a kör hibája; a további futások így mennek.
- 2026-11-19 — **P2 kész** (00). `skills-{hu,en}/00-project-setup.md`: a git-kérdésben a szolgáltató az
  `alespec-version.py --json` `git_provider`-éből (a kötött értékre képezve, a projekt nyelvén), kérdés nélkül, egy
  mondattal és az újratelepítés parancsával; `git_provider` nélkül kérdez, javaslattal (a meglévő mező, majd az
  `origin` hostja); a `frissítés` új sora (a mező a telepítés értéke szerint); a 9. pont új STOP-ja (`centralized` +
  nem GitHub/GitLab). `lang/{hu,en}/00-project-setup.md`: a Merge stratégia szakasz egy dőlt mondattal (a mező a
  telepítésből jön). Doksi: `conventions.md` (hu + en) „Merge stratégia” és a kereszt-ellenőrzés;
  `ale-spec-directory-structure.md` az `alespec-version.py` sora. Próbák: a telepített `as-00-project-setup` hu és en
  fáján a négy szöveg megvan (E4 előpróba), a quick-flow 440 / 442 sor; T0 `--accept` (`…135029Z-dev`): mind a 144
  kombinációban pontosan négy fájl — a platform `as-00-project-setup/SKILL.md`-je és a `.alespec-docs/`
  `conventions.md`, `installation.md`, `upgrade.md`; utána T0 451 pass (`…135109Z-dev`); paritás, doksi-fa, termék
  szövege zöld. **Kiderült (a lista 8.3 pontja pontatlan):** a referencia-jegyzék a telepített doksit
  (`.alespec-docs/`) és a skilleket is méri, ezért minden csomag, amely telepített skillt vagy doksi-oldalt ír, saját
  `--accept`-et kér — nem csak a P1. A P1 `--accept`-je a P1 doksi-szerkesztése előtt futott, így a P1 commitjában az
  `installation.md` / `upgrade.md` jegyzék-sora hiányzott; ezt ez az elfogadás pótolja. A további csomagok
  ugyanígy: a csomag végén `--accept`, az `accept.md` összegzése ide.
- 2026-11-19 — **P3 kész** (izolált út). `09a` (hu + en): új 1.d pont — GitLab-belépés (`glab auth status`, a
  `GITLAB_HOST` szerint), STOP az új `lang/{hu,en}/09-merge.md#glab-belepes` szövegével (`glab auth login`, saját
  hostnál `--hostname`); a GitLab PR-nyitó sora `--source-branch` és `--yes` kapcsolóval. `09b` (hu + en): a 3. lépés
  GitHub-blokkja alatt saját GitLab-blokk (`glab mr view … -F json`, `detailed_merge_status`: `mergeable` → tovább;
  `checking` / `unchecked` / `preparing` / `approvals_syncing` → újrakérdez legfeljebb egy percig; bármi más → STOP);
  a 4. lépésben `glab mr merge … --yes` a `Merge típusa` leképezésével, forrás-ág-törlés nélkül. A GitLab-mezők
  következtetések — az E8 igazolja. Doksi: `full-flow.md` (a PR-es ág), `skills-and-agents.md` (`/as-create-pr` sora),
  mindkét nyelven. Próbák: **E1** — `git diff main -- …09a… …09b…` törölt sorai csak a három GitLab-sor nyelvenként (a
  PR-nyitó sor, a 3. és a 4. lépés zárójeles GitLab-utalása), GitHub-sor nem változott; T0 `--accept`
  (`…135508Z-dev`): mind a 144 kombinációban pontosan négy fájl — `as-09a-create-pr`, `as-09b-merge`, `.alespec-docs/`
  `full-flow.md`, `skills-and-agents.md`; utána T0 451 pass (`…135545Z-dev`); paritás, doksi-fa, termék szövege zöld.
- 2026-11-19 — **Megállás a P4 előtt** (8.5): a gépen nincs `glab` (`command -v glab` üres, `find` sem talál; az apt
  jelöltje `1.36.0-1ubuntu0.3`, telepítve nincs, a telepítéshez `sudo` kell). A csonk és a P5 GitLab-ága a valódi
  `glab` kapcsolóiból készül (a token-lekérés, az `mr view` / `mr list` JSON-kimenete, az `api`, a `note`) — ezek
  nem találhatók ki, ezért a Felhasználótól a `glab` telepítését kérem (azt a verziót, amellyel az E7–E9 is fut).
- 2026-11-19 — a Felhasználó telepítette a `glab`-ot: **`glab 1.131.0 (206ebab4f)`**, `~/.local/bin/glab`; folytatás.
  **A `--help`-mérés (8.5):** `mr list` `-s/--source-branch`, `-t/--target-branch`, `-A/--all`, `-M`, `-c`,
  `-F/--output json`; `mr view [<id|branch>] -F json`; `mr create` `-s/--source-branch`, `-b/--target-branch`,
  `--title`, `--description`, `-y/--yes` („Skip submission confirmation prompt”); `mr merge [<id|branch>]` `-y/--yes`,
  `-s/--squash`, `-r/--rebase`, `-d/--remove-source-branch`, `--sha`, és **`--auto-merge` alapból `true`: ha pipeline
  fut, a `glab` beolvasztás helyett auto-merge-et állít** („Pass `--auto-merge=false` to merge immediately”); `mr note`
  alapból `create` (`glab mr note create <id|branch> -m …`, `-m` nélkül a szöveg a standard bemenetről); `api`
  `-X/--method`, `-f/--raw-field`, `-F/--field` (`@fájl` a fájlból olvas), a `:id` helyőrző a munkakönyvtár tárolójából,
  `--hostname`; `auth status` `--hostname`, `-t/--show-token`, `-F json` (a kettő nem kombinálható). **A token-lekérés:**
  `glab auth token` alparancs nincs; a `glab auth login` alapból az OS kulcstartójába ment, onnan a `glab config get
  token --host H` nem ad vissza semmit (eldobható `GLAB_CONFIG_DIR`-rel mérve: a konfig-fájlban tárolt tokent
  visszaadja, a `--show-token` csak szövegesen, „Token found in …: <token>” alakban írja). Ezért a `--local` mód a
  tokent **nem olvassa ki**: a `glab auth status` sikere igazolja a helyi bejelentkezést, és — mert minden hívás a
  `glab`-on megy (`L26-D9`) — a token változóba sem kerül (a `gh auth token` párja így a `glab auth status`). A gépen a
  `glab` nincs bejelentkezve (gitlab.com: „No token found”), így a valódi JSON-kimenet (`detailed_merge_status`,
  `source_project_id`) itt nem mérhető — az E7–E9 igazolja.
- 2026-11-19 — **P4 kész** (`glab`-csonk). `tests/tools/glab` (a `gh`-csonk mintájára, a mért kapcsolókkal): `auth
  status` (`GLAB_STUB_AUTH=fail`), `repo view`, `mr create|list|view|merge|note`, `api` (statuses POST / GET); állapot
  `<origin>.glab-stub.json`, napló `<origin>.glab-stub.log`; `GLAB_STUB_MERGE_STATUS`; a `--yes` nélküli `mr create` /
  `mr merge` `exit 1` (a valódi megerősítést kérne); a commit-státusz csak GitLab-értéket fogad (`failure` → `400`);
  ismeretlen alparancs `exit 1`. Önálló próbája: `T0/scripts/glab-stub/subcommands` (minden alparancs, a hibaágak, a
  beolvasztás a távoli `main`-re). Próbák: T0 452 pass (`…141108Z-dev`); az előző futásban (`…140911Z-dev`) a
  `T0/scripts/run-tests/untracked-warning` egyszer bukott (a futás előtti fájlt a futás utáni sor is sorolta), újra
  futtatva zöld — a `run-tests.py` a körben nem változott, ingadozó eset. A referencia-jegyzék nem változik (a csonk
  nem települ).
- 2026-11-19 — **javítás a mérés szerint (`L26-D7`, a 8.7 mintájára):** a `09b` GitLab-beolvasztása
  `glab mr merge … --yes --auto-merge=false [--squash | --rebase]` lett (hu + en, egy félmondat indokkal) — a mért
  `--auto-merge` alapértéke `true`, és futó pipeline mellett a `glab` beolvasztás helyett csak auto-merge-et állítana,
  a skill pedig beolvasztottnak hinné. T0 `--accept` (`…141353Z-dev`): mind a 144 kombinációban egyetlen fájl, az
  `as-09b-merge/SKILL.md`; utána T0 452 pass (`…141430Z-dev`).
- 2026-11-19 — **P5 kész** (CI-scriptek). `ci-status.sh`: a felismerés `AS_PROVIDER` → `CI_PROVIDER` → `TF_BUILD` →
  `GITHUB_ACTIONS` → `GITLAB_CI` → `gh` + token; GitLab-ág a `glab api`-n át (`projects/:id/statuses/<sha>`, a közös
  `alespec/review-and-test-runner` névvel; `failure` → `failed`, a `--query` a `…/repository/commits/<sha>/statuses`
  legfrissebb saját bejegyzéséből visszaképezve, `failed` / `canceled` → `failure`, `running` → `pending`); a futás
  URL-je `CI_PIPELINE_URL`; a token: `GITLAB_TOKEN`, ennek híján a helyi `glab` bejelentkezés (`glab auth status`).
  `ci-run-review-merge.sh`: a szolgáltató feloldása (`resolve_provider`, a `--local` alapértéke a bedrótozott
  `CI_PROVIDER`, ennek híján a `gh`) a `ce_pre`-ből a `main`-be került, a `BASE` elé; a GitLab-futtató bemenetei
  (`CI_MERGE_REQUEST_SOURCE_BRANCH_NAME` / `TARGET_BRANCH_NAME` / `IID`), a fork (`CI_MERGE_REQUEST_SOURCE_PROJECT_ID`
  ≠ `CI_MERGE_REQUEST_PROJECT_ID`), az MR-keresés (`glab mr list --source-branch --target-branch --all -F json`, a
  nyitott előre), az MR-komment (`glab mr note create <iid> < fájl`), a `--local` cél-ág (`glab mr view <ág> -F json` →
  `target_branch`), a `CE-PRE` token-ága (`GITLAB_TOKEN`; `--local` alatt a `glab auth status`, a token változóba nem
  kerül), a `GIT_DEPTH: 0` és a push-jog GitLab-tippje. `ci-run-skill.sh`: új `detect_provider` (azonos sorrend), az
  `as-create-pr` kapuja a szolgáltató CLI-jével, felismerhetetlen szolgáltatónál a mai `gh` → `glab` sorrend.
  `status-keys.json` (hu + en): `cist_219`–`223`, `cirm_203`–`210`; a `cist_215`, `cist_216`, `cist_usage`,
  `cirm_105` felsorolása `github|gitlab|azure`. Új T0-esetek: `ci-status/gitlab-post`, `ci-status/gitlab-token`,
  `ci-run-review-merge/gitlab-no-merge` (a csonk naplójában nincs `mr merge`), `…/gitlab-mr-comment` (a script
  függvényei a `main` nélkül betöltve, `pr-round.py`-csonkkal — a kommentet csak a bukás-ág írja, oda olcsó T0-út
  nincs), `…/gitlab-ci-inputs`, `…/gitlab-local-base`, `…/local-provider`, `…/github-compare` (`L26-D11`: `CI_PROVIDER=""`
  és `"github"` ugyanazt a lépés-sort adja, a SHA-k normalizálva), `ci-run-skill/pr-exists-provider`. A T1-070 és a
  Pester-párja: `AS_PROVIDER=github|gitlab|azure` (a lista kimondott kivétele). Próbák: **E5** — a
  `git diff main -- prompts/ci/` hozzáadott soraiban nincs `curl`; az `az_*` hívó sorok bájtra változatlanok (a
  `ci-status.sh` diszpécsere ezért `if/elif` maradt, nem `case`); az `azure`-t tartalmazó törölt sorok csak a
  szolgáltató-felsorolások és megjegyzések. T0 `--accept` (`…142636Z-dev`, majd a diszpécser visszaírása után
  újra): az izolált 24 kombinációban csak a `<platform>/scripts/lang-keys.json` (az új kulcsok), a központosított
  120-ban a három `.ci/*.sh` és a `lang-keys.json`; T0 461 pass (`…143626Z-dev`), T1 239 pass (`…143816Z-dev`), T1′
  101 pass (`…143029Z-dev`); paritás, doksi-fa, termék szövege zöld.
- 2026-11-19 — **P6 kész** (minta + doksi). `examples/CI-integration/gitlab/gitlab-pr-round.example.yml` + `README.md`
  (merge request pipeline, `GIT_DEPTH: "0"`, `glab` a futtatóképben, `GITLAB_TOKEN` maszkolt projekt-token, a push-cél
  a tokennel, a telepítő `--git-provider gitlab`-bal, `alespec-red-check` job `when: always`-szel); a gyűjtő README
  GitLab-sora és a telepítés lépése (`--git-provider`), két nyelven. `centralized-ci.md` (hu + en): a paraméter-táblák
  (`AS_PROVIDER`, `GITLAB_TOKEN`), a GitLab-futtató bemenetei, a ④ lépés és a `ci-status.sh` ábrái, az `as-create-pr`
  kapuja, a szolgáltatónál beállítandók GitLab-sora és -bekezdése, a titkok és a `--local` tábla, a pipeline-minták és a
  telepítő-kapcsolók, a 7a. futtatási példa, a „Korlátok és mért tények” GitLab-bekezdése, négy hibakeresési sor.
  `ale-spec-directory-structure.md` (`examples/`, a három CI-script, a minták), `framework-development.md` (6.6, 6.7: a
  `glab`-csonk), a meta-prompt (a scriptek táblája, az `install-helper.py` bekezdése, a `00` / `09a` / `09b` sora, a kör
  összefoglalója). A `troubleshooting.md` nem változott: a 9. szakasz szerint csak a valódi pipeline (E9) mért hibájával
  kap sort. A futtatási példa címkéje `7a` lett (a `7/b` alakot a termék-szöveg kapuja, `PT4`, belső hivatkozásnak
  látja). Próbák: T0 `--accept` (`…144631Z-dev`): mind a 144 kombinációban egyetlen fájl, a `.alespec-docs/centralized-ci.md`;
  **a teljes tokenmentes készlet `--type auto`: 801 pass, 0 fail, 7,8 perc (`tests/results/20261119T144709Z-auto`)**.
  **E1–E6 mérve:** E1 — a `09a` / `09b` GitHub-sorai bájtra változatlanok (P3), a meglévő CI-esetek és a T1-070–072 zöldek
  (a T1-070 elvárása és a `''` bemenet a nevezett kivétel), az összevető eset zöld; E2 — T1-099–T1-112 (+ T1′) és a
  P1 kézi próbái; E3 — `grep '^CI_PROVIDER="gitlab"' .ci/*.sh` 3 (T1-100), kapcsoló nélkül `CI_PROVIDER=""`; E4 — a
  telepített `as-00-project-setup` hu / en: a négy szöveg megvan; E5 — a `gitlab-*`, `local-provider`,
  `pr-exists-provider` zöld, a csonk naplójában nincs `mr merge`, a `prompts/ci/` hozzáadott soraiban nincs `curl`, az
  `az_*` sorok változatlanok; E6 — paritás (+ `--strict`), doksi-fa, termék szövege, tábla zöld; a `centralized-ci.md`
  minden `CI_*` / `GITLAB_*` neve előfordul a `prompts/ci/*.sh`-ban; a `github|azure`, `github | azure`,
  `` `github` / `azure` `` felsorolás a `docs`, `prompts`, `examples` fán 0; a telepített `as-quick-flow` 440 (hu) /
  442 (en) sor.
- 2026-11-19 — **Megállás az E7–E9 előtt** (8.7): a valódi GitLab elleni próbák a Felhasználó kezét kérik (a céges
  GitLab, a projekt-token, a gépen regisztrált runner); a pontos parancsokat a záró üzenet adja. A kör tesztje (E10,
  `type: e2e`, legfeljebb 2 USD) ezek **után** fut, mert egy GitLab-eltérés javítása (`fix: improve-list26 — …`) a
  végigfutás újrafuttatását kérné.
- 2026-11-19 — **E8, parancs-szinten** (a Felhasználó kérdésére quick-flow ciklus nélkül, a céges GitLabon, a
  `sdd-gitlab-test` próbaprojekten; a `00` a saját `feature/project-setup` ágát MR-rel integrálta vissza — !1, a
  `Merge stratégia` szerint, tervezetten). Két próba (`e8-probe.sh`, `e8-probe2.sh`). **Igazolva:** a `glab` 1.131.0
  bejelentkezve; a `09a` MR-nyitása (`--source-branch … --yes`, `</dev/null` mellett is, rc=0); a `09b` 4. lépése
  (`glab mr merge 1 --yes --auto-merge=false` → `state: merged`); a `draft` mező vált; az MR-keresés (`glab mr list …
  --all -F json`, `source_project_id` = `target_project_id` = 1032); az MR-komment a standard bemenetről (`glab mr note
  create`); a commit-státusz POST / GET a `glab api`-n át (`id`, `name`, `status: failed`), és a kör pipája az MR
  pipeline-jához kapcsolódik (a `head_pipeline.status` `skipped` → `failed`). **Cáfolva (K1):** a céges GitLab
  **14.3.0** — a `detailed_merge_status` csak a 15.6-tól létezik: a REST MR-objektumban nincs ilyen kulcs, a `glab mr view
  -F json` üresen (`''`) adja, és `merge_status` kulcsot sem hoz; a REST-ben van `merge_status: can_be_merged`,
  `has_conflicts`, `draft` / `work_in_progress`, `blocking_discussions_resolved`, `head_pipeline`; a
  `with_merge_status_recheck` nem változtat. A `L26-D6` blokk így GitLab 14-en minden MR-en STOP-ot adott volna.
- 2026-11-19 — **javítás a mérés szerint (`L26-D6`, a 8.7 mintájára):** a `09b` 3. lépése (hu + en) a REST-ből olvas
  (`IID` a `glab mr view`-ból, `glab api projects/:id/merge_requests/$IID`); nem `opened` → STOP; van nem üres
  `detailed_merge_status` → a régi szabály; nincs (15.6 előtt) → tovább csak `draft: false`, `has_conflicts: false`,
  `merge_status: can_be_merged`, `blocking_discussions_resolved: true` és `head_pipeline` nincs / `success` / `skipped`
  mellett, `unchecked` / `checking` és `created` / `pending` / `running` → újrakérdez ≤ 1 perc, minden más STOP; a 4.
  lépésben a `glab mr merge` hibája STOP (a kötelező jóváhagyást 14-en a szolgáltató a beolvasztáskor érvényesíti). A
  `glab`-csonk: REST MR-végpont, `GLAB_STUB_GITLAB=14` (nincs `detailed_merge_status`, a `mr view` üresen adja), a
  `T0/scripts/glab-stub/subcommands` ezeket is méri. Doksi: `full-flow.md`, `centralized-ci.md` „Korlátok és mért
  tények” (hu + en), a meta-prompt `09b` sora és összefoglalója. **Ingadozó T0-eset javítva (csak a teszt):** a
  `T0/scripts/run-tests/untracked-warning` közvetlenül a futás előtt írta a „futás előtti” fájlt, és a `run-tests.py`
  a kezdete − 0,05 s utáni módosítást „a futás írta”-nak veszi (szándékosan) — gyors indulásnál a fájl az ablakba
  esett (kétszer bukott ebben a körben); a teszt most 10 s-mal korábbra állítja az időbélyegét. Próbák: E1 újramérve (a
  `09a` / `09b` törölt sorai továbbra is csak a GitLab-sorok); T0 `--accept` (`…153930Z-dev`): mind a 144
  kombinációban három fájl — `as-09b-merge`, `.alespec-docs/centralized-ci.md`, `full-flow.md`; T0 461 pass kétszer
  egymás után (`…154236Z-dev`, `…154503Z-dev`); paritás, doksi-fa, termék szövege, az E6 söprése zöld. **Az E8 nincs
  pipálva:** a javított döntési logikát valódi GitLabon skill-szinten még nem futtatta senki.
- 2026-11-20 — **E8 kész, skill-szinten** (a Felhasználó, a céges GitLab 14.3-on, a `sdd-gitlab-test` próbaprojekten, a
  `be92c14` állapotból újratelepítve, izolált módban): `/as-quick-flow` → `/as-validate-quick-flow` → `/as-create-pr`
  (az MR, !4, kérdés nélkül nyílt) → `glab mr update 4 --draft` → `/as-merge`: **STOP** — „a merge request (!4) még
  piszkozat (draft), ezért nem olvasztottam be. Ezen kívül minden gépi kapu zöld.” → `glab mr update 4 --ready` →
  `/as-merge`: az állapotot a `glab api`-val (a REST MR-objektumból) kérdezte le, és a megerősítés után beolvasztott.
  A javított `09b` mindkét ága (a 15.6 előtti mezőkből vett STOP és a tovább-engedés) valódi GitLabon igazolva.
- 2026-11-20 — **E7 kész** (a Felhasználó, ugyanazon a próbaprojekten, központosított újratelepítéssel — a `gitlab`
  öröklődött —, `/as-project-setup review-and-merge`, egy új quick-flow ciklus `/as-create-pr`-ig, MR !6; a gépen a
  `gh` is ott van). `bash .ci/ci-run-review-merge.sh --local --dry-run`: a terv sora „… cél-ág: main · szolgáltató:
  gitlab”, a `CE-PRE`-ben „lokális mód: a helyi `glab` bejelentkezéssel (glab auth status)”, a kihagyás feltétele
  `skip`, `exit 0`. A valódi `--local` kör: CE4 (a fő ág be van hozva), CE4/b (0.1.0 → 0.2.0), CE5 kihagyva
  (`skipped.md`, a helyi zöld kör ugyanerre a kódra szól), CE6 bizonyíték-push (`8b5b181`), **CE7: `ci-status.sh —
  alespec/review-and-test-runner: success → 8b5b181e9c0a (gitlab)`**, `exit 0` („a beolvasztás a PR-en az emberé”). A
  `glab api …/commits/8b5b181…/statuses`: egy bejegyzés, `name: alespec/review-and-test-runner`, `status: success`,
  `ref: refs/merge-requests/6/head`, `description: a PR körének validálása zöld`. Az MR-komment zöld körön tervezetten
  nem megy ki (a komment parancsát az E8 első próbája igazolta). A CE7/b figyelmeztetett („nincs ciklusszám a névben
  vagy nincs specs/roadmap.md” → kézzel pótolandó): ez a `roadmap-close.py`, szolgáltató-független, a kör nem
  változtatta; a ciklusszám megvan a névben, tehát a projektben valószínűleg nincs `specs/roadmap.md` (quick-flow
  projekt) — ha mégis van, külön hibajelentés tárgya.
- 2026-11-20 — **javítás az E9 előtt (a mért 14.3-as példány miatt):** a GitLab-minta push-célja a
  `CI_SERVER_FQDN` helyett `${CI_SERVER_HOST}:${CI_SERVER_PORT}`-ot használ (a `CI_SERVER_FQDN` csak a GitLab 16.10-től
  létezik, 14.3-on üres lenne); a `CI_MERGE_REQUEST_DRAFT` szabálya megjegyzést kapott (ahol a változó nincs, a job a
  draft MR-en is fut). A minta nem települ, a referencia-jegyzék nem változik; doksi-fa, termék szövege zöld, a YAML
  érvényes.
- 2026-11-20 — **E9, 1. futás — piros, a minta hibája** (a Felhasználó: saját shell runner a gépén, `gitlab-runner`
  19.6.0, `sdd-local` tag, a közös runnerek kikapcsolva; `GITLAB_TOKEN` projekt-token és `CLAUDE_CODE_OAUTH_TOKEN`
  maszkolt változóként; a minta a shell runnerhez igazítva — `tags`, az nvm-es `PATH`, a klón `file:///…ale-spec`
  `--branch improve-list26-wt`; MR !7, pipeline a `refs/merge-requests/7/head`-en). **Igazolva valódi pipeline-ban:** a
  keret a munkafa ágáról települt (`Git provider: GitLab`, `6330482`); a CE1 átállt a forrás-ágra; a `CE-PRE`
  elfogadta a `GITLAB_TOKEN`-t és az ágens OAuth-tokenjét (`Sonar mode in CI: none`); a kihagyás helyesen döntött; a
  **push a projekt-tokennel** működött (`d06c94f`); a bukás-ág (`CE-FAIL`) végigment, a bizonyíték artefaktumként
  felkerült. **A hiba:** a CE7 pipája, a `CE-FAIL` piros pipája és az MR-komment is elbukott — „unable to expand
  placeholder in path: none of the git remotes configured for this repository correspond to the GITLAB_HOST
  environment variable … GITLAB_HOST is currently set to gitlab.alerant.hu … Configured remotes: gitlab.alerant.hu:443”.
  Az ok a minta `before_script`-je: a `6330482` óta az `origin` `${CI_SERVER_HOST}:${CI_SERVER_PORT}` alakú (`:443`), a
  `GITLAB_HOST` (`$CI_SERVER_URL`) viszont port nélküli — a `glab` a kettőt nem párosítja, a `:id`-t nem oldja fel.
- 2026-11-20 — **javítás a mérés szerint:** a minta az `origin`-t a GitLab saját `CI_REPOSITORY_URL`-jéből állítja,
  csak a hitelesítő részt cserélve (`sed "s#//[^@]*@#//oauth2:${GITLAB_TOKEN}@#"`), így a host pontosan olyan alakú,
  mint a `GITLAB_HOST` (port csak nem alapértelmezettnél, mindkettőben) — minden verzión. A mért hiba a 9. szakasz
  szerint a `troubleshooting.md`-be (hu + en, egy sor) és a `centralized-ci.md` „Hibakeresés” táblájába került (ott a
  `CI_REPOSITORY_URL` neve nélkül, mert az E6 szerint a `centralized-ci.md` csak a scriptek által olvasott `CI_*`
  neveket hordozhatja). Próbák: a helyettesítés kézzel kipróbálva (`https://ci-token:…@host/…` →
  `https://oauth2:<token>@host/…`); YAML érvényes; T0 `--accept` (`…100055Z-dev`): mind a 144 kombinációban a
  `.alespec-docs/centralized-ci.md` és a `troubleshooting.md`; T0 461 pass (`…100144Z-dev`); doksi-fa, termék szövege,
  paritás, az E6 söprése zöld.
- 2026-11-20 — **E9, 2. futás — a GitLab-ág végig működik, a kör a projekt környezete miatt állt meg** (az `origin`
  már a `CI_REPOSITORY_URL`-ből; a javítás a `main`-en, a `main` behozva a !7 ágába): a `glab` feloldotta a `:id`-t;
  **a pipa kint** (`ci-status.sh — alespec/review-and-test-runner: failure → 51e58b01a854 (gitlab)`), **az
  MR-komment kint** (`✓ MR-komment a !7 merge requesten`), a bizonyíték-push a projekt-tokennel; a kihagyás
  helyesen `RUN`-t mondott (a fő ág előrement), a CI-ben elindult az ágens (`claude -p … --model claude-sonnet-5-5`,
  `CLAUDE_CODE_OAUTH_TOKEN`). A validálás megállt: a runner munkamappájában a Poetry friss virtualenvet hozott létre
  függőségek nélkül (`Command not found: pytest`) — az ágens helyesen környezeti hibának vette, nem javított, `exit 2`.
  Ez a pipeline dolga (a projekt függőségei), nem a keret hibája.
- 2026-11-20 — **E9 kész — 3. futás zöld** (a próbaprojekt `.gitlab-ci.yml`-je `poetry install`-lal; a `main`
  behozva a !7 ágába). A fej-commit (`eaca2b4`, a `[skip ci]`-s bizonyíték) státusza: egyetlen
  `alespec/review-and-test-runner: success` („a PR körének validálása zöld”) — a `when: always` piros-pipa job nem írta
  felül; **az MR `head_pipeline`-ja: 10132 `success` `eaca2b44`**. Az MR pipeline-jai: 10132 success `eaca2b44`,
  10130 success `91e07a5e` (a 3. futás jobja), 10129 failed `51e58b01`, 10127 failed `1a2625f1` (a 2. futás jobja),
  10126 failed `f6803c94`, 10124 skipped `d06c94f1`, 10122 failed `050743ab` (az 1. futás jobja), 10131 skipped
  `eaca2b44`. **A `[skip ci]` működik:** a bizonyíték-commitok jobot nem indítottak — a `d06c94f` és az `eaca2b4`
  `skipped` pipeline-t kapott, a `f6803c9` és az `51e58b0` „failed”-je a kiírt piros státuszból jött (a commit-státusz
  egy külső pipeline-t hoz létre), nem futó jobból; a kör zöld státusza az `eaca2b4`-re egy külső, `success`
  pipeline-t adott (10132), és ez lett az MR feje — a *Pipelines must succeed* így a kör verdiktjét látja. A minta: a
  `before_script` végén helyőrző sor a projekt függőségeinek (pl. `poetry install --no-interaction`), a README
  egy mondattal; a `centralized-ci.md` (hu + en) mért tényei a pipeline-ról; a meta-prompt összefoglalója a valódi
  GitLab-elfogadással és a két további tanulsággal (a 14.3 `detailed_merge_status`-a, a `GITLAB_HOST` és a remote
  hostjának egyezése). Próbák: T0 `--accept` (`…102118Z-dev`): mind a 144 kombinációban a
  `.alespec-docs/centralized-ci.md`; doksi-fa, termék szövege, paritás (+ `--strict`), az E6 söprése zöld, a YAML
  érvényes.
- 2026-11-20 — **E10, 1. futás — piros** (`tests/results/20261120T102243Z-e2e`, a `5232d73`-on, tiszta munkafán; a
  becslés 32,5 perc, a tényleges 12,2 perc; a végigfutás 1,13 USD, 16,1 perc): **814 pass, 8 fail**. A T0, a T1 és a
  T1′ mind zöld; a végigfutásban a `00` → `04`, a quick-flow, a `validate-quick-flow`, a `small-change` és a
  `small-change.size` zöld. **Bukott a `05-analyze`** (0,44 USD, 6,8 perc): a beültetett hibára a hurok három iterációt
  futott, de a Haiku egyikben sem írt teljes riportot (`[RC5]` hiányzik a `##### Executability checks` tábla, `[RC4]`
  az `AF-03`-nak nincs részletes blokkja, `[RC6]` az `AC-01` `Must fix` bizonyíték nélkül) — az `analyze-gate-check.py
  --report-only` `rc=1`, a riportban nincs `PASS`; a lánc többi lépése (`06`–`09`, `09a`, `09b`) emiatt nem futott. A
  `05` skill, az ágensei és a kapuja a körben nem változott; a kör `00`-módosítása sem érinti (a `00` és a róla induló
  ágak zöldek) — a modell riport-pontossága egy változatlan fázisban. **Megállás:** az újrafuttatás újabb költség
  (legfeljebb 2 USD), ezért a Felhasználó döntése.
- 2026-11-20 — **E10, 2. futás (a Felhasználó kérésére, változtatás nélkül, az `ffc66d0`-n) — piros**
  (`tests/results/20261120T103717Z-e2e`; 14,6 perc; a végigfutás 1,59 USD, 17,7 perc): **816 pass, 6 fail**. A
  `05-analyze` most zöld (0,36 USD), a `06-implement` zöld; **bukott a `07-validate`** (0,46 USD, 2,7 perc): a
  beültetett `slugify`-hibát az 1. kör megtalálta és a javító kijavította, a 2. (gyors) kör PASS, a 3. (teljes) körben
  a kódreview egy spec-szintű kérdést vetett fel, és a Haiku a kört nem zárta, hanem a felhasználótól kért döntést —
  a `spec.md` / `plan.md` / `tasks.md` státusza nem `kész`; a `08`, a `09`, a `09a` és a `09b` nem futott. A `07` skill,
  az ágensei és a kapui a körben nem változtak. **Két egymás utáni futás két különböző, változatlan fázisban bukott
  (a `05` és a `07` önjavító hurkában) — a modell viselkedése, nem a kör változása.** Az E10 eddig 2,72 USD. **Megállás:**
  a következő lépés (harmadik futás, vagy a végigfutás ingadozásának külön kezelése) a Felhasználó döntése.
- 2026-11-20 — **E10, 3. futás (a Felhasználó kérésére, változtatás nélkül, a `089eb00`-n) — piros**
  (`tests/results/20261120T114454Z-e2e`; 7,8 perc; a végigfutás 0,47 USD): **811 pass, 11 fail**. **Bukott a
  `03a-write-code-plan`** (0,02 USD): a Haiku a `plan.md` gépi `Verzió-lépés` mezőjébe magyarázatot írt
  (`_(elmarad — nem MAJOR)_`), a terv kapuja (`analyze-gate-check.py --plan-code-only`, `[VS1]`) helyesen `Must fix`-et
  adott; a lánc a `03b`-től nem futott. A `03a` skill és a kapuja a körben nem változott. **Három futás, három különböző,
  a körben változatlan fázis** (`05-analyze` riport-pontosság, `07-validate` a kör zárása helyett döntés-kérés, `03a` egy
  gépi mező) — a végigfutás Haikuval ingadozik; a kör saját változásai (a telepítő, a `00`, a CI-scriptek a T0 / T1 /
  T1′-ben, a `00` és a róla induló ágak a végigfutásban) mindhárom futásban zöldek. Az E10 összesen 3,19 USD.
  **Megállás:** a kör `Végrehajtás alatt` marad; a végigfutás ingadozása külön hibajelentés tárgya (javaslat:
  `/asdev-report-bug`, a három futás azonosítójával); egy zöld E10 után ez a kör zárható.
- 2026-11-20 — a `main` (`ca90e2b`) beolvasztva az ágba: benne a `bugfix-2026-11-20-e2e-haiku-flaky` (a végigfutás lépés-ismétlése külön 1 USD-s kerettel, a `small-change` ellenőrzése a `HEAD` / `origin/main` szerint) — ütközés nélkül (a validálója előre mérte); az állapot-tábla újragenerálva; `lang-parity-check` (+ `--strict`), `docs-tree-check`, `product-text-check --check`, `improvement-status.py --check` zöld. Utána az E10 újra.
- 2026-11-20 — **E10, 4. futás — zöld** — **a kör záró futása** `tests/results/20261120T144753Z-e2e` (`4dd690f`, tiszta munkafán; `--auto --plan`, `type: e2e`): a futott rétegek T0 (464), T1 (239), T1′ (101), végigfutás (21) — 825 pass, 0 fail, 0 skip; 18,0 perc (a becslés 17,8). **A végigfutás költsége 1,66 USD** (a fő keret 2,00 USD-ből 1,66; az ismétlési kerete 1,00 USD-ből 0,00), a lépések ideje együtt 20,8 perc; **ismételt lépés nem volt**. A drága lépések: `07-validate` 0,48, `05-analyze` 0,40, `validate-quick-flow` 0,21. Az E10 négy futása együtt 3,19 + 1,66 = 4,85 USD. A futás a `PATH` elején a `~/.nvm/versions/node/v26.13.0/bin`-nel indult (a T1 `copilot`-selftestjéhez — az `nvm`-et nem töltő munkamenetben a `copilot` nincs a `PATH`-on). **Végrehajtás kész.**
- 2026-11-20 — beolvasztás a `main`-be **PR-rel** (a Felhasználó kérése): a `can-merge` zöld volt (a záró futás `20261120T144753Z-e2e`, `4dd690f`); https://github.com/berkiadamalerant/ale-spec/pull/18, merge committal (`5c61ab0`). A `Master merge kész` fejléc, ez a sor és az állapot-tábla egy követő PR-ben (`chore/list26-status`), mert a GitHub merge commitja nem hordozhatja őket. Issue-forrás nincs (nincs `Forrás:` sor). Kiadás most nincs (a Felhasználó döntése; a `v3.2.0` óta kiadatlan: `list25`, `bugfix-e2e-haiku-flaky`, `list26` — az ajánlás `v3.3.0` volt).

## 8. Végrehajtási utasítás

1. `can-implement` kapu; a sorrend **P1 → P2 → P3 → P4 → P5 → P6** (a telepítő előbb, mert a `CI_PROVIDER`
   helyőrzőt és a nyilvántartást a P2 és a P5 olvassa; a csonk a CI-ág előtt, mert annak T0-esetei rá épülnek).
2. Csomagonként egy commit (`feat: improve-list26 Pk — <félmondat>`), benne a 9. szakasz csomaghoz tartozó
   doksi-sorai, mindkét nyelven; commit előtt a kötelező ellenőrzések (`framework-development.md` 1.) és a
   csomag tokenmentes szintje: P1 után `--type auto --level 1` és `--level 1p`, P2/P3 után `--level 0`, P4 után
   `--level 0`, P5 után `--level 0`, `--level 1` és `--level 1p`, P6 után a teljes `--type auto`.
3. A P1 commitja előtt `python3 tests/run-framework-test.py --type auto --level 0 --accept`; az `accept.md`
   összegzése a Naplóba (csak a `.ci/` helyőrző-sora és a telepített skillek P1-es változása magyarázhatja).
4. **A GitHub-őr** (`L26-D11`): minden csomag után a meglévő T0/T1/T1′ esetek változatlan elvárással zöldek; ha
   egy GitHub-eset elvárását módosítani kellene (a T1-070 és az interaktív esetek `''` bemenet-bővítésének
   kivételén túl), **állj meg és kérdezz**.
5. A `glab` pontos kapcsolóit (a token-lekérés, a `mr view`/`mr list` JSON-kimenete) a végrehajtáskor egy
   `glab --help`-mérés rögzíti a Naplóban; ha a gépen nincs `glab`, a Felhasználótól kérd a telepítését
   (vagy a `--help` kimenetét) — a csonk nem találhat ki kapcsolót.
6. A kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list26.md`;
   a futás azonosítója, a költsége és az ideje a Naplóba; piros futással nincs zárás. A végigfutás
   `claude -p … --dangerously-skip-permissions` hívásait egy, az ágens parancsait engedélyeztető munkamenet
   nem indíthatja magától — ilyenkor a Felhasználó futtatja (`framework-development.md` 6.2). A futás
   ugyanabban a klónban (munkafában) legyen, ahol a végrehajtás és a `can-merge` (a `tests/results/`
   gitignore-olt, 6.5).
7. Az E7–E9 a Felhasználóé: a végrehajtás végén a pontos parancsokkal kérd; az eredmény a Naplóba. Ha a
   valódi GitLab egy döntés feltevését cáfolja (`L26-D6` mezői, `L26-D8` változói, a token-lekérés), a javítás
   ugyanebben a körben, egy `fix: improve-list26 — <mi>` commitban, és az érintett T0-eset a mért alakra.
8. **Megállás:** a 4. pont; ha a `--auto --dry-run --plan` becslése mért időkkel 60 perc fölött van; ha a
   `glab` egy szükséges művelete (`L26-D8`) nem érhető el `glab`-bal — kérdezz, mielőtt `curl`-re váltanál
   (`L26-D9`).

## 9. Dokumentáció

Mérés (2026-11-19, `main` `7fbec5c`): `grep -i 'gitlab|glab|AS_PROVIDER|Szolgáltató|provider|szolgáltató'` és
`grep -- '--sdd-mode'` a `docs/hu`, `docs/en`, `README.md`, `README-HU.md`, `ale-spec-directory-structure.md`,
`examples/CI-integration/` fájlokon, az `improvements/framework-development.md`-ben és a meta-promptban; a
validálás kiegészítette (`alespec-install.json`, `alespec-version` is) — a sorszámok a `hu` fán, ahol az `en`
eltér, ott jelölve.

| oldal | szakasz | változás | döntés | csomag |
|---|---|---|---|---|
| `docs/{hu,en}/installation.md` | „Telepítés lépései” (`:30-36`) | új lépés a nyelvek után: a szolgáltató-menü (a szürke Azure, az Enter = most nem dől el / a korábbi érték megtartása) | `L26-D1` | P1 |
| `docs/{hu,en}/installation.md` | a flag-tábla (`:44-58`) | új sor: `--git-provider` / `-GitProvider`, az értékek, az `azure` „not implemented”, alapérték: „— (interaktívan kérdezi; Enterre és nem interaktív futásban a korábbi telepítés értéke marad, ha nincs ilyen, nincs érték, és a `/as-project-setup` kérdez; a „nincs döntés” állapot csak az eltávolítással áll vissza)” | `L26-D1`, `D2`, `D14`, `Q7` | P1 |
| `docs/{hu,en}/installation.md` | „A ciklusvég üzemmódja és a CI-ágens” (`:64-75`) | egy bekezdés: a szolgáltató a telepítéskor dől el (menü, a nyilvántartás, a 00 átveszi); a központosított út csak GitHub/GitLab mellett; a példa-parancs `--git-provider`-rel | `L26-D1`–`D3` | P1 |
| `docs/{hu,en}/installation.md` | „A telepített verzió: `alespec-install.json`” (`:77-79`) | a `git_provider` mező (csak ha eldőlt), és hogy kapcsoló nélküli újratelepítéskor öröklődik | `L26-D2` | P1 |
| `docs/{hu,en}/upgrade.md` | a teendők táblája: frissítés (`:13`), még egy platform (`:16`), platformváltás (`:20`) | `:13`: kapcsoló nélkül a korábban rögzített szolgáltató megmarad (öröklődik), ha nem volt, nincs (a `conventions.md` mezője marad); `--git-provider`-rel felülírható, a `/as-project-setup frissítés` a telepítés értékét javasolja; `:16`: a második platform a többi nyilvántartásból örököl; `:20`: platformváltáskor a `--git-provider` is kell (az eltávolítás a nyilvántartást törli) | `L26-D2`, `D4`, `Q5` | P1 |
| `docs/{hu,en}/installation.md` | „Eltávolítás” (`:102`) | a nyilvántartással együtt a rögzített szolgáltató is törlődik; a „nincs döntés” állapot csak a projekt minden platformjának eltávolításával áll vissza (egy megmaradt platform nyilvántartásából az újratelepítés örököl) | `L26-D2`, `Q7` | P1 |
| `docs/{hu,en}/installation.md` | „Több platform egy projektben” (`:100`) | egy projektnek egy szolgáltatója van: a választás minden platform nyilvántartásába beíródik, a második platform örököl, és bármelyik platform `--git-provider`-es újratelepítése mindegyiknél átírja; ha a `.ci/`-t egy másik platform központosított telepítése tartja, az izolált telepítés eltérő vagy `bitbucket-*` / `local` értékkel megáll (a központosított újratelepítés vagy a `.ci/` megszüntetése a kiút) | `L26-D2`, `Q8`, `Q9` | P1 |
| `docs/{hu,en}/upgrade.md` | „Hibaelhárítás” (`:24-28`) | két új sor (tünet = az üzenet, ok, teendő): a közös `.ci/` melletti izolált megállás és a „Centralized SDD needs GitHub or GitLab …” megállás | `L26-D2`, `D3`, `Q9` | P1 |
| `ale-spec-directory-structure.md` | a telepítők sora (`:27`), a `.ci/` (`:198`), a nyilvántartás (`:242`) | a szolgáltató-kérdés, a `CI_PROVIDER` bedrótozás és a `git_provider` mező egy-egy félmondata | `L26-D1`, `D2` | P1 |
| `ale-spec-directory-structure.md` | az `install-helper.py` sora (`:143`) | `--git-provider`, `--print-git-provider` (az örökölt érték és a `.ci/` értéke), a `CI_PROVIDER` helyőrző | `L26-D1`, `D2` | P1 |
| `ale-spec-directory-structure.md` | az `alespec-version.py` sora (`:189`) | olvasói közé a `00` | `L26-D4` | P2 |
| `ale-spec-directory-structure.md` | az `examples/` sora (`:30`), a CI-scriptek leírása (`:203-204`), a pipeline-minták bekezdése (`:206`) | `gitlab/`; „GitHub Commit Status API through `gh`; Azure …” mellé a GitLab (`glab`) | `L26-D8`, `D12` | P6 |
| `docs/{hu,en}/conventions.md` | „Merge stratégia” (`:23`), „Review and merge” (`:26`) | a `Szolgáltató` a telepítésből jön (a `SDD mode` mintájára), más szolgáltatóhoz újratelepítés; a központosított út szolgáltatói | `L26-D4`, `D3` | P2 |
| `docs/{hu,en}/quality-gates.md` | a kötött mezők (`:197`, en `:196`) | nem érintett, mérve (az értékkészlet nem változik) | — | — |
| `docs/{hu,en}/existing-project.md` | `:9` (a `.gitlab-ci.yml` mint javaslat-forrás) | nem érintett, mérve | — | — |
| `docs/{hu,en}/full-flow.md` | a PR-es ág (`:133-137`) | egy félmondat: a PR GitLabon MR, a beolvaszthatóságot a szolgáltató mondja ki (`detailed_merge_status` / branch policy) | `L26-D6` | P3 |
| `docs/{hu,en}/skills-and-agents.md` | `/as-create-pr` (`:23`, ma GitHub-specifikus: „GitHubon `gh` belépés …”) | a belépés GitLabon is (`glab auth status`, `glab auth login`) | `L26-D5` | P3 |
| `docs/{hu,en}/skills-and-agents.md` | `/as-merge` (`:24`) | nem érintett, mérve (szolgáltató-semleges) | — | — |
| `docs/{hu,en}/alespec-sdlc.md`, `process-diagram.md` | a PR-es ág (`:273`, en `:280`; `:167`) | nem érintett, mérve (szolgáltató-semleges szöveg) | — | — |
| `docs/{hu,en}/concepts.md` | `:35` („a beolvaszthatóságot … a szolgáltató”) | nem érintett, mérve (szolgáltató-semleges) | — | — |
| `docs/{hu,en}/centralized-ci.md` | a paraméter-táblák (`:154`, `:156` token-sor, `:527`), a futtató változói (`:534`), a felismerés ábrája (`:548`), a lépés-ábra ④ (`:287`) | `AS_PROVIDER` értékei `github`/`gitlab`/`azure`, a felismerés új sorrendje (`CI_PROVIDER`, `GITLAB_CI`), a `--local` szabálya, a `GITLAB_TOKEN`, a GitLab-futtató változói | `L26-D2`, `D8` | P6 |
| `docs/{hu,en}/centralized-ci.md` | az `as-create-pr` kapuja (`:454`, `:492`) | a `gh`/`glab` választás a szolgáltató szerint | `L26-D8` | P6 |
| `docs/{hu,en}/centralized-ci.md` | a pipeline által hordozott telepítő-kapcsolók (`:740`) | + `--git-provider` | `L26-D1`, `D12` | P6 |
| `docs/{hu,en}/centralized-ci.md` | „Amit a szolgáltatónál be kell állítani” (`:622`), „Titkok” (`:658`, `:666` a token-sor, `:681`, `:699` a legszűkebb jog) | GitLab-alszakasz: projekt-token (`api`, `write_repository`), maszkolt `GITLAB_TOKEN`, MR-pipeline, ágvédelem / kötelező pipeline, saját host és tanúsítvány (`GITLAB_HOST`, a `glab` beállítása); `--local` a `glab` bejelentkezéssel | `L26-D8`, `D9`, `D12` | P6 |
| `docs/{hu,en}/centralized-ci.md` | „A pipeline-minták” (`:723`), „Futtatási példák” (`:776`, `:792`, `:850`) | a GitLab-minta; egy GitLab futtatási példa (`AS_PROVIDER=gitlab`) | `L26-D12` | P6 |
| `docs/{hu,en}/centralized-ci.md` | „Korlátok és mért tények” (`:1077`), „Hibakeresés” (`:1095`) | a GitLab mért tényei (E7, E9) és a tipikus hibák (token-jog, `GIT_DEPTH`, push) | `L26-D13` | P6 |
| `examples/CI-integration/README.md` | a szolgáltató-tábla (`:5`, `:26`, két nyelven), a telepítés lépése (`:14`, `:35`) | GitLab-sor: mappa, állapot „kész”; a telepítés lépésében + `--git-provider` | `L26-D12` | P6 |
| `examples/CI-integration/github/*.yml` | `AS_PROVIDER: github` | nem érintett, mérve (a GitHub-minta változatlan, `L26-D11`) | — | — |
| `examples/CI-integration/gitlab/` | új | `gitlab-pr-round.example.yml` + `README.md` | `L26-D12` | P6 |
| `docs/{hu,en}/platform-integration.md` | `:78` | nem érintett, mérve (az `agy` CI-ágens) | — | — |
| `README.md`, `README-HU.md` | `:53`, a CICD sor (`:308`) | nem érintett, mérve (nincs szolgáltató-felsorolás; a `:53` a mappát, a platformot és a két nyelvet sorolja) | — | — |
| `docs/{hu,en}/troubleshooting.md` | `:14` (GitHub-specifikus tünet) | egy GitLab-sor csak az E9 mért hibájával; különben nem érintett | `L26-D13` | P6 |
| `improvements/framework-development.md` | 6.6 (a végigfutás, a `gh`-csonk), 6.7 (új teszteset) | a `glab`-csonk megemlítése a `gh`-csonk mellett (a T0 CI-esetei használják; a végigfutás ága nem változik, `Q2` → (b)) | `L26-D10` | P6 |
| `improvements/meta-improve-prompts.md` | a scriptek táblája (`ci/ci-status.sh`, `ci/ci-run-review-merge.sh`, `ci/ci-run-skill.sh` sorai; az `alespec-version.py` sora `:178` — új olvasó, `00`), az `install-helper.py` bekezdése (`:199` — `--git-provider`, `--print-git-provider` (az örökölt és a `.ci/` értéke), `CI_PROVIDER`, öröklés), a `09a`/`09b`/`00` sorai, „A promptok aktuális állapota” | a GitLab-ág, a `--git-provider`, a `list26` összefoglalója | mind | P6 |
