---
phase: 09c
name: as-finish-pr
description: "(descriptions.json)"
prerequisites:
  - "Megnyitott PR a ciklus ágára (as-create-pr lefutott), és a szolgáltatónál beolvasztották"
  - "conventions.md `## <sec:cv_review_and_merge>` — `PR submission: yes`"
output:
  - "A fő branch behozva a fejlesztő gépére; a ciklus lezárva (a roadmap `✅`-je a PR-rel jött)"
prev: as-create-pr
next: as-write-spec
scripts:
  - "scripts/finish-pr.py — a PR állapota a szolgáltatótól, a fő branch behozása, a roadmap lezárásának ellenőrzése"
  - "scripts/plugin-run.py — az after_merge pont (izolált úton)"
shared:
  - "shared/file-writes.md"
---
# 09c — A PR lezárása (a szolgáltatónál beolvasztott PR után)
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/file-writes.md -->

---

Ez a PR-es ciklusvég **záró lépése, ha a PR-t a szolgáltató felületén olvasztották be**: 9a-create-pr · (9b-merge) · **9c-finish-pr ←**.

> **Mikor kell.** A PR-t sokszor a szolgáltató felületén olvasztja be valaki (a PR elfogadója, a fejlesztő maga), és a CI-ben nem fut alespec — vagy fut, de a beolvasztás ott is emberi gombnyomás. Ilyenkor a fejlesztő gépén semmi nem veszi észre a beolvasztást: ez a skill zárja le a ciklust. Ha a beolvasztást a gépedről indítod, az az `/as-merge` (9b) dolga — utána ez a skill nem kell.

> **Mit NEM csinál.** Nem validál, nem léptet verziót, nem kéri a jóváhagyást, és nem olvaszt be: a PR körét a CI végzi úgy, ahogy a projekt akarja (ágenssel vagy anélkül), a beolvaszthatóságot a szolgáltató policy-je mondja ki. A ciklus lezárása (`✅` a roadmapban) a PR-rel együtt jött be — az `/as-create-pr` írta a ciklus ágára.

Ebben a fázisban **nincs önjavító hurok, nincs subagent, és nincs commit**.

---

## A beállítás PR-je — ciklus nélkül

Ha a parancs **ciklus nélkül** jön (`/as-finish-pr`, `input:` nélkül), a munkafa a beállítás ágán áll (az `/as-project-setup` nyitotta, az `/as-create-pr` nyitotta rá a PR-t): a `finish-pr.py` ciklus-argumentum nélkül a mostani ág PR-jét nézi, a roadmap-ellenőrzés kimarad, és az `after_merge` pont sem fut. A kilépő kódok és a teendők ugyanazok (lent, 1. lépés); a záró üzenet: `phase-close.py --phase 09c --result pass` (ciklus nélkül — a roadmap első nyitott ciklusa, vagy az `/as-add-cycles`).

---

## <field:f_prerequisite>

0. **Ciklus-beazonosítás** (a beállítás ágán, ciklus nélkül nem — lásd fent): ha a felhasználó megadott ciklust/fájlt, azt használd, és ne kérdezz vissza megerősítésért; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz.

1. **`conventions.md`:** olvasd be a `## <sec:cv_merge_strategy>` és a `## <sec:cv_review_and_merge>` szekciót. Ha a fájl nem létezik, STOP — térjenek vissza a `00` fázishoz. Ha a `PR submission` mezője `no`, ebben a projektben nincs PR: a ciklusvég az `/as-merge-deploy-test` — mondd ki, és állj meg.

---

## Feladatod

### 1. A PR állapota és a fő branch behozása

<!-- INCLUDE:shared/python-cmd.md -->
```bash
python3 <platform-scripts-mappa>/finish-pr.py specs/cycle-NN-<cycle-name>
```

A script a `conventions.md` szolgáltatójától kérdezi meg a ciklus ágának PR-jét (GitHub: `gh pr list`, GitLab: `glab mr list`), és csak **beolvasztott** PR után hozza be a fő branch-et (`git fetch`, `git switch <fő branch>`, `git merge --ff-only`). A kimenetét írd ki **szó szerint**. A belépő-kapu (`main-ahead-check.py`) és ez a script **két külön hívás**: ha a kapu megáll, ez nem fut.

- **`exit 0`** → a PR beolvadt, a fő branch friss — tovább a 2. lépésre. Ha a kimenetben a `⚠` sor áll (a fő branch roadmapján a ciklus nincs lezárva — a PR egy korábbi keret-verzióval nyílt), írd ki a teendőjét a felhasználónak; a lezárást a következő ciklus első commitja hozza, ez a skill nem commitol a fő branch-re.
- **`exit 1`** → **STOP**: a kimenet mondja az okot és a teendőt (a PR még nyitott, beolvasztás nélkül lezárult, nincs PR, a lekérdezés bukott — például nem vagy belépve a `gh` / `glab` CLI-vel —, a munkafa nem tiszta, vagy a fő branch behozása bukott). Ne találj ki kerülőutat, ne válts ágat kézzel.
- **`exit 3`** → a szolgáltatótól a script nem tud kérdezni (például Bitbucket). Kérdezd meg a felhasználót, és várj a válaszra:
  > *"A PR állapotát a `<szolgáltató>` szolgáltatótól nem tudom lekérdezni. Megnéznéd a szolgáltató felületén: beolvadt a `<ág>` ág PR-je? (igen / nem)"*

  **Igen** → futtasd újra `--merged`-del (`finish-pr.py specs/cycle-NN-<cycle-name> --merged`), és értékeld ugyanígy. **Nem** → STOP: előbb a beolvasztás a szolgáltatónál.

### 2. Az `after_merge` pont — csak izolált úton

Ha a `conventions.md` `SDD mode` mezője `isolated`, a beolvasztás utáni plugin-pont most fut — egyszer; a plugin-példányai (például egy `webhook` értesítés, egy `jira` komment) a ciklus fájljaiból tudják, mi történt:

```bash
python3 <platform-scripts-mappa>/plugin-run.py --point after_merge --cycle-dir specs/cycle-NN-<cycle-name>
```

A `FAIL_*` itt csak figyelmeztető sor a záró üzenetben; `exit 3` → egy `mcp` / `agent` példány hívása, utána a kiírt `--resume`. Nincs bekötött példány → egy sor mondja ki.

**Központosított úton (`SDD mode: centralized`) nem fut:** a PR körének végén a CI már lefuttatta.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

---

## 3. Lezárás

Egy mondat: a PR beolvadt (a linkjével), a fő branch a gépeden friss, a ciklus lezárult. **A cikluson kívüli DoD-pontok** (a spec `[cikluson kívül: …]` jelölésű pontjai): sorold fel őket, mindegyiknél azzal, ki ellenőrzi (CI / kiadás / kézzel) — a ciklus nem igazolta őket, ezek a beolvasztás után maradnak nyitva. Ha nincs ilyen pont, ez a sor elmarad. Utána a `phase-close.py` kimenete, **szó szerint** — a következő lépést a script a roadmapból választja (van-e következő, még nyitott ciklus; hibajavító ciklusnál, ha egy felfüggesztett ciklus vár rá, annak a folytatását). Ha a kimenet utolsó sora a visszaváltás kérdése, várd meg a választ: igenre, ha a munkafa tiszta (`git status --porcelain` üres), futtasd a `git switch <ág>`-at, és mondd ki, hogy most `/clear`, majd a farok parancsa következik; nemre nem váltasz.

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase 09c --result pass --cycle specs/cycle-NN-<cycle-name>
```
