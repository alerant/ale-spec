# `list23.5` — Az `as-merge-deploy-test` felülvizsgálata: a PR nélküli (izolált) ciklusvég lépései és kapui

> **Állapot:** `Specifikáció alatt` (2026-10-14) — felvéve; a hatókör kérdése (Q1) nyitott
> **Branch:** `improve-list23.5`
>
> **A cél** (a Felhasználó, 2026-10-14): *„tovább vizsgáljuk a local sdd mód esetén a 'as-merge-deploy-tes' viselkedését és az ott használt kapukat”* · *„a 'as-merge-deploy-test' működését kell felül vizsgálni”*. A „local SDD mód” itt az izolált út PR nélkül (`PR submission: no`, `SDD mode: isolated`): a ciklusvég egyetlen skillje az `as-merge-deploy-test` (`09`). A sorszám (`23.5`) a Felhasználó döntése (a `next-number --under 23` is ezt adja). Kiinduló `main`: `c8f0eb3`.

## 1. A kör hatóköre

**Benne van** (a Q1 válasza szűkíti vagy bővíti):

1. az `as-merge-deploy-test` lépéseinek és kapuinak felülvizsgálata: melyiket méri script, melyiket csak a skill szövege írja elő, és hol tér el a PR-es ág (`09b`, a CI-belépő) ugyanazon lépésétől (2. szakasz);
2. a mérésből következő javítások — a Q1 szerint.

**Nincs benne:**

- a PR-es ág (`as-create-pr`, `as-merge`, a CI-belépő) változtatása — csak összevetési alap;
- a `07` validálás és a `08` doc-sync belső működése (a `09` csak a kimenetüket kéri számon);
- tokent használó élő próba (a Felhasználó állandó döntése a záró tesztekről).

## 2. A mért állapot (2026-10-14, `main` `c8f0eb3`)

### 2.1 A skill szerkezete

- `prompts/skills-{hu,en}/09-merge-deploy-test.md`: 417 – 417 sor; a nyelvi blokkok `prompts/lang/{hu,en}/09-merge.md` (138 sor).
- A belépő: a közös `context-check` (`main-ahead-check.py --skill as-merge-deploy-test`) — a skill az `EXEMPT` listán áll („a ciklusvég maga hozza be”, `prompts/scripts/main-ahead-check.py:118`), tehát a formátum, a felfüggesztés és a szükséges mezők (`review_and_merge`, `versioning`, `https` — `prompts/scripts/doc_parsers.py:1253`) fut, a fő ág előresietése nem; utána a `drift.md#drift-gate` (`drift-check.py`).
- Az előfeltételek (`:54–103`): 0. ciklus-beazonosítás · 1. `conventions.md` · 1.b topológia (`PR submission`: `no` → tovább, `yes` → STOP, `n/a` → No-VCS ág) · 2. munkafa (PC3) · 2.b worktree (W1) · 3. státusz-kapu · 4. review-kapu · 5. doc-sync kapu.
- A menet (`:107–417`): 1. a merge előtti doc-sync ellenőrzés (DS23.2) → 2. a fő ág behozása (W2/RM5) és a bizonyíték-sor → 2/b. verzió-léptetés → 3. deploy (3/a megerősítés · 3/b deploy · 3/c health-check · 3/d dev-teszt · 3/e riport-kapu és lezárás; a bukás javító hurka és a megállás) → 4. beolvasztás a `Merge típusa` szerint, megerősítés után, az ág törlése → 5. roadmap, `cycle-status.md`, záró üzenet (`phase-close.py --phase 09`).

### 2.2 Mit mér script, és mit csak a szöveg

A skill által hívott scriptek (`grep -oE '[a-z_-]+\.py'`): `run-tests.py` (a deploy állapota, a dev-teszt, `--deploy-skip` / `--deploy-success` / `--deploy-failure`), `version-bump.py` (a léptetés és a `--restore`), `report-gate-check.py`, `contract-guard.py`, `validate-gate-check.py --review-only`, `pr-round.py verdict` / `describe`, `failed-validation.py next` / `close` / `check`, `ds22-gate-check.py` (csak a javító hurok után), `notify.py`, `cycle-status.py --write`, `drift-check.py`, `roadmap-merge.py`.

| lépés | ma | a PR-es ág ugyanitt |
|---|---|---|
| 3. státusz-kapu (`tasks.md` / `plan.md` / `spec.md` = `Kész`, nincs `[validate-loop]`) | **szöveg** — a modell olvassa ki | `09b`: ugyanígy szöveg |
| 5. doc-sync kapu (a `doc-sync-plan.md` pipált, nincs nyitott kérdés, „a DS22 kapu zöld volt”) | **szöveg** — a DS22 kaput nem futtatja, csak „zöld volt”-at ír | `09b` `:54`: szöveg; javítás után a `ds22-gate-check.py` fut |
| 1. DS23.2 (változott-e kód a `08` óta) | **szöveg** — `git log --grep` + `git diff`, a modell ítéli meg | — |
| 2. a fő ág behozása (rebase vagy merge a push-állapot szerint; a `07` / `08` visszaküldés a változás jellege szerint) | **szöveg** — `git` parancsok, a modell sorolja be a változást | CI `CE4`: script (`git merge`, `roadmap-merge.py`) |
| 3/b. deploy | **szöveg** — a parancs szó szerint, `> deploy.log` | — |
| 3/c. health-check | **szöveg** — „ismételten, néhány másodperces szünetekkel, legfeljebb a `Rollout időkorlát`-ig”: a várakozást a modell végzi | — |
| 4. beolvasztás | **szöveg** — a `Merge típusa` három ágából egy | CI `CE8`: script (`gh pr merge`) |
| 5. roadmap-lezárás | **szöveg** — „jelöld a ciklust lezártként (`✅` / `(kész)`)”, a **beolvasztás UTÁN, a fő ágon** | `09b` `:155`, CI `CE7/b`: **`roadmap-close.py`**, a beolvasztás **ELŐTT**, a ciklus ágán |
| a commitok előtti titok-próba | **nincs** — a `09` egyik commitja előtt sem fut `secrets-check.py` (`grep -n 'secrets-check' prompts/skills-hu/09-merge-deploy-test.md` — 0 találat); a `phase-commit.py` a `09` családot kivételnek veszi | `09b` `:157`: `secrets-check.py` a lezáró commit előtt; CI `CE6`: `secrets-check.py` |

### 2.3 Mérési pontok

- **A roadmap-lezárás a fő ágra kerül, külön commitban.** A kiinduló állapot `after-09` (hu bundle, `git log --graph main`): `f6b3ff3 cycle-01: 09-merge - …` (merge), utána **`1dee8e6 cycle-01: 09 - roadmap lezárás, cycle-status`** közvetlenül a `main`-en. A `09b`-ben és a CI-ben a lezárás a ciklus ágán, a beolvasztás előtt történik (a merge így a lezárt roadmapot hozza).
- **A titok-próba hiánya.** A `09` a `test-report/dev-test/`-et commitolja (`:270–273`, a 4. lépés 0. pontja `:368–369`), benne a `deploy.log`-gal — a deploy parancsának teljes kimenetével (`:214–216`). Egy deploy-eszköz kimenete hordozhat tokent vagy jelszót; a `.alespec-secrets/` alatti követett fájlt és a privát kulcsot a `secrets-check.py` itt nem nézi.
- **A health-check várakozása.** A várakozó ciklust a modell hajtja végre; nincs rá script (`grep -n 'health' prompts/scripts/run-tests.py` — csak egy példa-sor, `:19`; a `--deploy-*` kapcsolók `:1388–1402` között nincs health-check mód). Egy platformon, amely az előtérben futó `sleep`-et tiltja, a várakozás nem kivitelezhető gépiesen.
- **Kettős commit a bizonyítékra.** A 3/e (`:270–273`) a zöld dev-teszt bizonyítékát commitolja; a 4. lépés 0. pontja (`:368–369`) ugyanazt a mappát újra commitolja („ha volt dev-teszt”) — a második rendszerint üres.
- **A keret tesztje.** A T3-eset (`tests/lib/t3cases.py:108–110`) az `after-08` állapotból fut, és a roadmap `✅`-ját, egy `09` commitot és a tiszta munkafát nézi. A fixture deploy-állapota `not-needed — egy könyvtár, amely sosem települ` (az `after-09` `conventions.md:112`): a deploy, a health-check, a dev-teszt és a javító hurok ágát **semmilyen eset nem futtatja**; a deploy-szakasz scriptjeinek (`run-tests.py --deploy-*`) vannak T0-esetei (`T0/scripts/run-tests/…`).

### 2.4 A dokumentáció lábnyoma

`git grep -c 'merge-deploy-test'`: a meta-prompt 6, `docs/{hu,en}/cycle-artifacts.md` 4–4, `ale-spec-directory-structure.md` 4, `full-flow.md` 3–3, `skills-and-agents.md`, `quick-start.md`, `conventions.md`, `alespec-sdlc.md` 2–2, `self-healing-loops.md`, `quality-gates.md`, `lightweight-flow.md`, `centralized-ci.md` 1–1, a két nyitólap 1–1.

## 3. Döntések

_(A Q1 lezárása után.)_

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| Q1 | Mely mért eltérések kerüljenek a körbe? (a) titok-próba a `09` commitjai előtt (`secrets-check.py`, a `09b` mintájára); (b) a roadmap-lezárás a beolvasztás elé, a ciklus ágára, `roadmap-close.py`-jal (a `09b` mintájára); (c) a státusz- és a doc-sync kapu gépi mérése (a DS22 kapu futtatása, nem „zöld volt”); (d) a deploy és a health-check scriptből (`run-tests.py` új módja, időkorláttal); (e) a deploy-ág T0/T3-esete egy deployt hordozó kiinduló állapottal; (f) a kettős bizonyíték-commit egybevonása | nyitva | — |

## 5. Végrehajtási csomagok

_(A Q1 lezárása után.)_

## 6. Elfogadási próbák

_(A Q1 lezárása után.)_

### 6.1 Tesztelés

Előzetes terv (a Q1 után pontosítva): token nélküli záró teszt (T0 + T1 + T1′, a Felhasználó állandó döntése); a T3 nem fut. A `paths:` a `09` skillje és nyelvi blokkja mindkét nyelven, a hívott scriptek és a doksi oldalai; kiinduló állapotot csak az (e) pont frissítene.

A `--auto --dry-run` számolt hatóköre (2026-10-14, ezzel az előzetes tervvel): T0; T1; T1′; T2 a `09-merge-deploy-test`, `09a-create-pr`, `09b-merge` skillre minden platformon; T3 ugyanerre a három skillre — 614 eset, becsült idő 16 perc (a `lang/09-merge.md` mindhárom skillbe beépül). A kör a token nélküli részhalmazt futtatja; ez `dev` futás, a `can-merge` feltételét a Felhasználó oldja fel.

```framework-test
type: auto
paths:
  - prompts/skills-hu/09-merge-deploy-test.md
  - prompts/skills-en/09-merge-deploy-test.md
  - prompts/lang/hu/09-merge.md
  - prompts/lang/en/09-merge.md
extra: []
skip_exemptions: []
refresh_states: []
```

## 7. Napló

- 2026-10-14 — a kör felvéve a Felhasználó kérésére, a `list23.4` beolvasztása után (`main` `c8f0eb3`); a sorszám `23.5` a Felhasználó döntése. Mérve: a `09` lépései és kapui, összevetve a `09b`-vel és a CI-belépővel (2.2); a roadmap-lezárás a fő ágra kerül (`after-09`), a `09` commitjai előtt nincs titok-próba, a health-check várakozása a modellé, a deploy-ágat egy teszt sem futtatja (2.3). Q1 (a hatókör) nyitott.

## 8. Végrehajtási utasítás

_(A Q1 lezárása után.)_

## 9. Dokumentáció

Mérve (2026-10-14): `git grep -c 'merge-deploy-test'` a `docs/hu`, `docs/en` fában, a nyitólapokon, az `ale-spec-directory-structure.md`-ben, a `framework-development.md`-ben és a meta-promptban (2.4). A sorok a Q1 után, a döntések szerint kerülnek ide; a `framework-development.md` 0 találat — nem érintett, mérve.
