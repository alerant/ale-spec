<!--
  KÖZÖS git-preflight leírás a BRANCH-NYITÓ fázisokhoz (00, 01) — BD13. Ez NEM
  önálló skill/agent, hanem egy megosztott szövegblokk, amelyet a telepítő
  (install-helper.py) build-time INLINE beágyaz a hivatkozó skill telepített
  változatába (a `INCLUDE:shared/git-preflight.md` marker helyére).
  Csak a 00 és a 01 hivatkozik rá (ők hoznak létre branch-et); a 02–09 fázisok
  NEM — nekik a saját, rövid munkafa-ellenőrzésük elég (a 02 ezen felül a 01-ben
  létrehozott branch meglétét ellenőrzi, a 09 a merge-nél vált branch-et).
  Nincs frontmattere: a tartalma szó szerint bemásolódik. Itt szerkeszd.
-->

### Git-preflight (branch-nyitó fázis — `00` / `01`)

> Ez a leírás a **branch-nyitó** fázisokra (`00-project-setup`, `01-add-cycles`) vonatkozik — ők ágaznak le `main`-ről. A `02`–`09` fázisok ezt **nem** használják.

#### Egy hívás, a kimenet dönt

Futtasd (a `00` a `--cycle feature/project-setup`-pal, az `01` a ciklus mappájával, ha már ismert):

```bash
python3 <platform-scripts-mappa>/git-preflight.py --json [--cycle <a ciklus mappája vagy ága>]
```

A script egyszer, gépiesen méri a munkafát (a No-VCS jelölőt, a worktree-helyzetet, a HEAD-et, a piszkos fát, a push-olatlan commitot, a fő branch frissességét `git fetch` után, és linked worktree-ben az eszköz-mappát), és **nem húz, nem vált ágat**. A JSON `next` mezője mondja meg a lépést, a `message` a javaslatot a pontos paranccsal — azt add tovább a felhasználónak:

| `next` | mit jelent | mit teszel |
|---|---|---|
| `no-vcs` | a `conventions.md` szerint nincs verziókezelő | **minden git-lépés kimarad** ebben a fázisban (nincs ágnyitás, `git pull`, commit); a fázis csak a nem-git teendőit végzi |
| `dirty` | commitolatlan változás a munkafában (a `dirty` lista) | sorold fel a fájlokat, és kérdezd meg **egy körben**: <!-- INCLUDE:lang/git-preflight.md#BD13-commit-vagy-folytas --> — a válasz után futtasd újra a scriptet |
| `tools-missing` | linked worktree, az eszköz-mappa hiányzik (PW4) | futtasd a `message`-ben álló `worktree-setup.py` parancsot, utána újra a scriptet |
| `foreign-cycle` | a HEAD egy másik, le nem zárt ciklus ágán áll | **döntési kapu (PW3)** — lent |
| `resume` | a HEAD már a saját ciklus ágán áll | folytatás: `git switch -c`, `git switch` és `git pull` **tilos**, nem figyelmeztetsz |
| `push-first` | push-olatlan commit a fő ágon | kérd meg a felhasználót, hogy rendezze (push / áthelyezés), és várd meg; `git pull` és leágazás csak utána |
| `pull` | a fő ág nem friss | `python3 <platform-scripts-mappa>/git-preflight.py --pull` (`git pull --ff-only`, amely visszaírja a helyi titokfájlt, ha a pull törölné), utána mehet a leágazás |
| `branch` | tiszta, friss fő ág (vagy linked worktree leválasztott HEAD-del, friss `origin/<fő ág>`-on) | mehet a leágazás — a ciklus ágát a fázis nyitja meg a saját logikája szerint (a `00` azonnal, az `01` a ciklusnév meghatározása UTÁN — BD5) |
| `detached` | leválasztott HEAD idegen helyen | add tovább a javaslatot, és várd meg a felhasználó döntését |

**Az ale-spec telepítés fájljai (csak a `00`-ban).** A `00` hívásában (`--cycle feature/project-setup`) a telepítő által írt, commitolatlan fájlok — a `.alespec-*/` és a `.ci/` fájljai, a `.gitignore` keret-sorai, a platform-mappa nyilvántartott fájljai — nem a `dirty`, hanem az `install_files` listában vannak: **nem akadályok**, a fő ágra **nem** commitolod őket, és nem kérdezel rájuk. A beállítás ágára kerülnek, és ott a `setup-branch.py` commitolja őket (`chore: ale-spec install files`).

#### Döntési kapu (PW3) — `foreign-cycle`

Már az **első válaszodban**, **egyetlen** kérdésben ajánld fel mindkét utat, és várd meg a választ — addig ne kezdj tervezni. Linked worktree-ben az **A)** ág nem járható (a fő ág a fő worktree-ben áll): ott a felhasználó vagy lezárja a másik ciklust és visszaköltözik a fő worktree-be, vagy a **B)** szerint új worktree nyílik.

<!-- INCLUDE:lang/git-preflight.md#PW3-soros-vagy-parhuzamos -->

- **A) Soros folytatás** — a felhasználó lezárja a jelenlegi ciklust (merge vagy PR a `## <sec:cv_merge_strategy>` szerint), majd **ő vált `main`-re** (a váltást az esetleges nyitott munka miatt ő végzi). Várj, amíg rendezi, aztán futtasd újra a scriptet.
- **B) Párhuzamos tervezés worktree-ben** — a másik ciklus nyitva marad, ez a fázis egy **linked worktree**-ben fut. A ciklusszám a `cycle-open.py --next`-ből (BQ2) adódik, a ciklusnév viszont még nincs meg, ezért a worktree **detached** HEAD-del jön létre friss `origin/main`-en; a branch-et a fázis később, a BD5 szerint nyitja meg benne:
  ```bash
  git fetch origin
  git worktree add --detach ../<projekt>-cNN origin/main
  python3 <platform-scripts-mappa>/worktree-setup.py ../<projekt>-cNN   # PW4
  ```
  **PW4 — az eszköz-mappák pótlása (kötelező lépés).** A worktree csak a **git által követett** fájlokat kapja meg; az agentic eszközök konfigurációja (`.claude/`, `.agents/`, `.codex/`, `.cursor/`, `.github/`, `AGENTS.md`, `CLAUDE.md`, …) projektenként lehet gitignore-olt, a telepített dokumentáció (`.alespec-docs/`) pedig mindig az — ilyenkor az új worktree-ben **nincsenek meg az `as-*` skillek, a subagentek és a kapu-scriptek**, és az ott induló ágens vakon áll. A `worktree-setup.py` ezt pótolja: a fő worktree gyökeréből a **hiányzó** fájlokat másolja át (meglévőt soha nem ír felül és nem töröl, tehát idempotens). Ha valami mást is át kell hozni, `--extra <útvonal>` kapcsolóval bővíthető.

  **PW5 — átköltözés és STOP (a fázis itt véget ér).** Az ágens a jelenlegi mappához van kötve: a worktree létrehozása után ebben a munkamenetben **NE tervezz tovább**, ne hozz létre ciklusmappát és ne írj a roadmap-be. Add ki a lenti üzenetet — a **worktree ABSZOLÚT útvonalával** és az éppen használt eszköz **indítóparancsával** kitöltve —, majd **állj meg**:

  <!-- INCLUDE:lang/git-preflight.md#PW3-worktree-ujrainditas -->

  Az újraindítás után a fázis a **worktree-ben** fut le elölről: ott a `main`-re váltás elmarad (az a fő worktree-ben marad kicsekkolva), és a script ott `branch`-et ad (a leválasztott HEAD a friss `origin/main`-en áll).

**Melyiket ajánld:** ha a másik ciklus még **nem zárható le** (nyitott munka, folyamatban lévő implementáció, `06`–`09` szakasz), a **B)** az ajánlott — a párhuzamosság határa a *Párhuzamos ciklusok* blokkban van leírva (a `06` nem indul, amíg egy másik ciklus worktree-je nyitva van, PW1/PW2). Ha a másik ciklus gyakorlatilag kész, az **A)** az egyszerűbb.

A branch-név a `conventions.md` `## <sec:cv_git_conventions>` **<field:f_branch_naming>** mezőjének sablonja szerint áll össze; alapból `feature/cycle-NN-<name>` (a **mappanév** ettől függetlenül mindig tisztán `cycle-NN-<name>`, prefix nélkül — BD3).
