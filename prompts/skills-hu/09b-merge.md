---
phase: 09b
name: as-merge
description: "(descriptions.json)"
prerequisites:
  - "Megnyitott PR a ciklus ágára (as-create-pr lefutott)"
  - "specs/cycle-NN-<name>/test-report/validate/validation-report.md — a helyi validálás zöld teljes körrel zárult, nincs nyitott Must fix"
  - "conventions.md `## <sec:cv_review_and_merge>` — `PR submission: yes`"
output:
  - "specs/cycle-NN-<name>/test-report/pr-validate/ — a PR körének validálása (a riport, a számláló, körönként round-NN/, megálláskor failed-validation-NN.md), vagy kihagyáskor a skipped.md a bizonyítékkal"
  - "Beolvasztott ciklus-ág (a PR merge-elve a conventions.md Merge stratégiája szerint)"
  - "specs/cycle-NN-<name>/cycle-status.md — generált ciklus-státusz"
  - "specs/roadmap.md — a ciklus lezárva"
prev: as-create-pr
next: as-write-spec
scripts:
  - "scripts/version-bump.py — a VERSION léptetése a validálás előtt"
  - "scripts/pr-round.py — a PR-kör kihagyásának feltétele (skip), a generált dokumentáció kapujának hibaleírása (describe)"
  - "scripts/ds22-gate-check.py — a generált dokumentáció kapuja, ha a validálás javított"
  - "scripts/validate-gate-check.py --review-only --folder pr-validate — a merge-kapu"
  - "scripts/plugin-run.py — a fázis plugin-pontjai (before_merge, after_merge)"
  - "scripts/cycle-status.py — a generált cycle-status.md (--write)"
  - "scripts/roadmap-close.py — a ciklus lezárása a roadmapban (✅), a beolvasztás előtt"
  - "scripts/secrets-check.py — a lezáró commit előtt: nincs követett titokfájl a .alespec-secrets/ alatt"
shared:
  - "shared/training-stop-accept.md"
  - "shared/file-writes.md"
---
# 09b — Merge (a PR körének validálásával)
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/file-writes.md -->

---

Ez a ciklusvég **második, utolsó lépése a PR-es úton**: 9a-create-pr · **9b-merge ←**.

> **🔴 A validálás a fő branch-re juttatás ELŐTTI kapu.** A PR köre a **ciklus ágán** fut, a friss fő branch-csel egyesített és léptetett kódon — ugyanaz a validáló skill, mint a fejlesztő gépén (`/as-validate`, quick-flow ciklusban `/as-validate-quick-flow`), ugyanazokkal a tesztekkel, statikus ellenőrzésekkel és javító hurokkal, csak a kör mappája más: `test-report/pr-validate/`. Csak zöld eredmény után kerül a kód a fő branch-re. Megálláskor a közös fő branch **érintetlen marad**, a PR nyitva, a ciklus ága él.

> **A PR köre formális kapu, nem az elsődleges minőségi kapu.** Ha a ciklus ága a helyi validálás előtt a friss fő branch-csel szinkronban volt, a PR köre nem talál újat — ezért ilyenkor ki is hagyható (2/a). Ha mégis javít, a helyi validálás hiányos volt.

> **A megerősítés helye.** Izolált üzemmódban a merge előtt a felhasználó erősít meg (RD8). **Központosított üzemmódban ezt a skillt a CI nem futtatja:** a PR körét a CI végzi, beolvasztás nélkül, és a zöld pipa után a PR-t az ember olvasztja be a szolgáltatónál — az is emberi döntés, és **nyoma marad a szolgáltatónál**. A `/as-merge` a PR-es, központi CI nélküli projektek útja. A beolvaszthatóságot a szolgáltató policy-je mondja ki; ez a skill csak megkérdezi (3. lépés). _Ajánlás a branch policy-be:_ két kötelező jóváhagyás, egy Tesztelőtől és egy Fejlesztőtől, és a „régi jóváhagyások elvetése új commitnál" (GitHubon: *Dismiss stale pull request approvals*) — így a CI javító commitja előtt adott jóváhagyás nem számít.

---

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** a bemenet a ciklus mappája. Gépi futtatásban az adapter adja át — ne kérdezz vissza. Interaktív futtatásban: <!-- INCLUDE:lang/common.md#ciklus-beazonositas -->

1. **`conventions.md`:** `## <sec:cv_merge_strategy>` + `## <sec:cv_review_and_merge>`. Ha a `PR submission` nem `yes`, **STOP** — irány az `as-merge-deploy-test`.

2. **Státusz-kapu:** a teljes flow-ban `tasks.md` / `plan.md` / `spec.md` = `<status:done>`, quick-flow ciklusban a `tasks.md` = `<status:done>` — `[validate-loop]` marker nélkül. A helyi validálás riportja (`test-report/validate/validation-report.md`) zöld teljes körrel zárult.

3. **Doc-sync kapu (csak a teljes flow-ban):** a `doc-sync-plan.md` létezik, minden tétele pipált, nincs nyitott `doc-sync-questions.md` kérdés.

---

## Plugin-pontok

A fázis két pontján a projekt plugin-példányai futnak (`.alespec-plugins/`; a pont-futtató a `plugin-run.py`; a mappájuk a `test-report/merge/plugins/<pont>/`, a git elől rejtve). Nincs bekötött példány → egy sor, és tovább.

- **`before_merge`** — **most**, az előfeltételek után, a munka előtt:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point before_merge --cycle-dir specs/cycle-NN-<cycle-name>
  ```

  `exit 2` → megállás, ember dönt: a fázis nem kezd munkába, az `after_merge` `--stopped`-dal fut (ott minden `FAIL_*` csak figyelmeztet). A központi CI-ben a beolvasztó script is futtatja (modell nélkül), a fő ág behozása előtt.
- **`after_merge`** — a fázis munkája után, a záró üzenet előtt (lent); a `FAIL_*` itt csak figyelmeztet.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

---

## Feladatod — négy lépés

1. **A fő branch behozása és a verzió-léptetés.**
2. **A validálás a PR körének mappájába** (`test-report/pr-validate/`) — vagy a kimondott kihagyás, ha a helyi PASS ugyanerre a kódra szól.
3. **A beolvaszthatóság** — a szolgáltató policy-je szerint.
4. **A beolvasztás** — megálláskor a léptetés visszaállítása és az értesítés.

> **🔴 A `ci-run-review-merge.sh` ennek a skillnek az első három lépését hajtja végre** (`CE11` — a script fejlécének lépés-kód táblája: `CE4` + `CE4/b` · `CE5` · `CE7` + `CE7/b`, a bukás-ág `CE-FAIL`); a negyediket — a beolvasztást — nem: központosított úton a zöld pipa után a PR-t az ember olvasztja be. Ha ennek a skillnek a lépései változnak, a scriptet is módosítani kell, és fordítva. Izolált, PR-es úton a fejlesztő ugyanezt a skillt futtatja a gépén.

---

## 1. A fő branch behozása és a verzió-léptetés

```bash
git fetch origin
git log --oneline HEAD..origin/main
```

- **Üres lista →** a fő branch nem ment előre, nincs mit behozni.
- **Nem üres →** hozd be a fő branch-et a ciklus ágába. Az ág fel van küldve és PR van rá, ezért a helyes mechanika a **merge** (a rebase force-push-t kérne egy review alatt lévő ágon, és elszakítaná a fejlesztő helyi ágát):
  ```bash
  git merge origin/main
  ```
  **A roadmap ütközése nem kérdés:** ha az ütköző fájlok között ott a `specs/roadmap.md`, előbb futtasd: `python3 <platform-scripts-mappa>/roadmap-merge.py --file specs/roadmap.md` — a script a git három változatából (közös ős, a ciklus ága, a fő branch) ciklus-szakaszonként fésül össze, és `git add`-olja az eredményt (rebase közben is; ott minden megálló commitnál újra, utána `git rebase --continue`). `exit 0` → a roadmap feloldva; `exit 1` → ugyanazt a szakaszt mindkét oldal érdemben átírta: STOP, a script megnevezi a szakaszt. A többi ütköző fájlra a szabály változatlan.

  **A többi ütközésnél ne találd ki a feloldást** — ez nem javítható eset: **STOP**, a fő branch érintetlen, és mondd meg a felhasználónak, mely fájlok ütköznek. Gépi futtatásban a CI-belépő hibaleírást ír (`test-report/pr-validate/failed-validation-NN.md`), és `exit 2`-vel áll meg.

Utána a **verzió-léptetés**, egyetlen script-hívással — a validálás ELŐTT, hogy a kör azt mérje, ami landol:

```bash
python3 <platform-scripts-mappa>/version-bump.py specs/cycle-NN-<cycle-name> --base origin/main
```

- **A cél mindig a `main` `VERSION`-jéből számolódik, nem a munkafáéból** — az újrafuttatás sosem léptet kétszer. Lépés-típus: a `plan.md` (quick-flow ciklusban a `spec-plan.md`) **<field:f_version_step>** mezőjének `major` értéke → `MAJOR`; a ciklusnév `bugfix` tagje (`cycle-NN.M_bugfix_…`, a régi `bugfix-for-MM` is) → `PATCH`; egyébként `MINOR`.
- **`exit 0`** → a `VERSION` és a **<field:f_version_sync_command>** táblája (modulonként, a munkakönyvtárból) által módosított fájlok (a kimenet `CHANGED` sorai, a `version-bump.json` nyommal) a validálás bizonyítékával **együtt** kerülnek commitba és a ciklus ágára — így a léptetés a merge-commit része (PE1).
- **`exit 0` és `VERSION_STEP=NONE`** → **segédkód-ciklus:** a ciklusban nincs termék-változás (a `conventions.md` `## <sec:cv_support_code>` táblája szerint), **nincs léptetés** — a `VERSION` és a szinkron-parancs nem futott, a `CHANGED` sor csak a nyom, amely a validálás bizonyítékával együtt kerül commitba. A PR körének validálása ilyenkor a segédkód-kör (csak a gyors tesztek), ugyanannak a döntésnek az alapján; a beolvasztás a szokásos.
- **`exit 1`** → a szinkron-parancs bukott, a léptetés **visszaállítva**: **STOP** a kimenettel, a validálás és a merge nem fut.
- **`exit 2`** → nincs `VERSION` a `main`-en, vagy nem semver alak — **STOP** (a `VERSION`-t a `00` hozza létre).

---

## 2. A validálás a PR körének mappájába

### 2/a. Kihagyható-e?

Ha a `## <sec:cv_review_and_merge>` **`Skip PR validation if unchanged`** mezője `yes`, mérd meg, szól-e a helyi validálás zöld teljes köre ugyanerre a kódra:

<!-- INCLUDE:shared/python-cmd.md -->
```bash
python3 <platform-scripts-mappa>/pr-round.py skip specs/cycle-NN-<cycle-name> \
  --base origin/main --write
```

A feltétel: a helyi validálás utolsó lezárt köre zöld teljes kör, a `results.json`-ja tiszta munkafán készült, és a commitja (a) már tartalmazza a fő branch mostani csúcsát, (b) azóta nincs kódváltozás (a `specs/`, a `docs-generated/` és a keret fájljain — a telepített keretfájlokon, a `conventions.md`-n — kívül — így a validálás riport-commitja, a doc-sync, egy újratelepítés és a PR nyitása nem rontja el). Ha a kör `results.json`-ja a kód ujjlenyomatát is hordozza, a tiszta munkafa és a (b) helyett az dönt: a validált kód tartalma egyezik-e a `HEAD`-ével — így a javító hurok commitolatlan javításain zöldült kör is érvényes, ha a `07` commitja pontosan azt a kódot vitte.

- **`exit 0`** → a validálás **nem fut**: a script megírta a `test-report/pr-validate/skipped.md`-t (melyik helyi kör, melyik commit, a fő branch SHA-ja). Ugorj a 3. lépésre — a merge-kapu ilyenkor a helyi kör táblájából olvas.
- **`exit 1`** → a kimenet megmondja, miért nem hagyható ki: a validálás lefut (2/b). Ha az ok a commitból kimaradt, nem követett fájl (a validált kódban benne volt), a kimenet a commitot vagy a `.gitignore`-sort is megnevezi — ezt a felhasználónak továbbadod; javítás nélkül a validálás lefut.
- A mező `no` (vagy hiányzik) → a validálás mindig lefut.

### 2/b. A validálás

Futtasd a ciklus típusa szerinti validáló skillt a PR körének mappájával — ugyanazt, amit a fejlesztő a gépén futtatott:

```
/as-validate input: @specs/cycle-NN-<cycle-name> kör-mappa: pr-validate
```

_(quick-flow ciklusban — `spec-plan.md` van, `plan.md` nincs: `/as-validate-quick-flow input: @specs/cycle-NN_quick-flow_<cycle-name> kör-mappa: pr-validate`; hibajavító ciklusnál a mappa `cycle-NN.M_bugfix_quick-flow_<cycle-name>`.)_

- A skill a saját szabályai szerint fut: gyors tesztek → statikus réteg (a `validate_scan` pluginjai, kódreview) → nehéz tesztek; bukásnál javító hurok, legfeljebb **három javítási kísérlettel egy közös számlálón**; nem javítható esetben azonnal megáll, és hibaleírást ír (`test-report/pr-validate/failed-validation-NN.md`). A részletek a skillben.
- **Ha a platformod skillből nem tud skillt indítani**, állj meg, és add a felhasználónak a fenti parancsot; a validálás után futtasd újra ezt a skillt. Ha a `pr-validate/` utolsó lezárt köre zöld teljes kör, és utána csak a validálás saját lezáró commitja jött, a validálást **ne futtasd újra** — a 3. lépés kapuja ellenőrzi.
- **A validálás megállt** (hibaleírás készült) → a *Megállás* szakasz.

### 2/c. A generált dokumentáció kapuja — csak ha a validálás javított

Ha a PR körében **javítás történt** (a `pr-validate/failure-counter.json`-ban bukott kör áll a zöld teljes kör előtt), a kód változott, és a `docs-generated/` elavulhatott. A teljes flow-ban ilyenkor — és akkor is, ha a `pr-validate/` alatt egy korábbi PR-kör ebből a kapuból született, még nem lezárt hibaleírása áll — futtasd a gépi kaput:

```bash
python3 <platform-scripts-mappa>/ds22-gate-check.py docs-generated/ --marker cycle-NN \
  --spec-file specs/cycle-NN-<cycle-name>/spec.md --plan-file specs/cycle-NN-<cycle-name>/plan.md
```

- **`exit 0`** → tovább. Egy korábbi, ebből a kapuból született leírást most zárj le: `python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN-<cycle-name> --folder pr-validate --ds22 --timestamp "<ÉÉÉÉ-HH-NN ÓÓ:PP>"`.
- **`exit 1`** → a generált dokumentációt **nem javítod**: a doc-sync ember-vezérelt. A kimenetet tedd egy fájlba, és írass belőle hibaleírást a `08`-nak — `python3 <platform-scripts-mappa>/pr-round.py describe specs/cycle-NN-<cycle-name> --kind ds22 --details-file <a kimenet fájlja>` —, majd a *Megállás* szakasz.

---

## 3. A beolvaszthatóság

1. **A merge-kapu** — a PR körének utolsó lezárt köre, kihagyáskor a `skipped.md` mutatóján át a helyi validálás utolsó köre:
   ```bash
   python3 <platform-scripts-mappa>/validate-gate-check.py \
     specs/cycle-NN-<cycle-name> --review-only --folder pr-validate
   ```
   Nem lehet nyitott `<status:must_fix>` a kör „<sec:round_findings>” táblájában, és a kör review-ja nem lehet befejezetlen (RV-INC). Bukás → **STOP** (a validálás nem zárult zöld teljes körrel).

2. **A lezárás — a beolvasztás ELŐTT, a ciklus ágán** (a lezárás így a PR része, és a `main`-en is ott van). Csak a zöld merge-kapu után: <!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->
   ```bash
   python3 <platform-scripts-mappa>/roadmap-close.py specs/cycle-NN-<cycle-name>
   python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name> --write
   python3 <platform-scripts-mappa>/secrets-check.py
   # gyakorló telepítésben a figyelmeztetés a fájlok elejére (máskor nem ír semmit)
   python3 <platform-scripts-mappa>/training_banner.py specs/roadmap.md specs/cycle-NN-<cycle-name>/cycle-status.md
   git add specs/roadmap.md specs/cycle-NN-<cycle-name>/cycle-status.md \
           specs/cycle-NN-<cycle-name>/ale-spec.version \
     && git commit -m "cycle-NN: 09b-merge - roadmap lezárva" && git push
   ```
   A `roadmap-close.py` a ciklus címsorához `✅`-t ír (`exit 1`: nincs ilyen címsor — **STOP**, ne találgass); a `✅`-t rendszerint már az `/as-create-pr` beírta a PR-be — ilyenkor a script csak kimondja, és a commitba a frissített `cycle-status.md` kerül. A push új commitot ad a PR-re, ezért a szolgáltatónál a régi jóváhagyás elévülhet: ez a sorrend szándékos, a 3. lépés 3. pontja már az új állapotot méri. **Megálláskor a roadmap érintetlen marad** (az ebbe a pontba érkező megállások mind ez előtt vannak); ha a 3. pont áll meg (jóváhagyásra vár), a lezárás már a ciklus ágán van, a `main`-en viszont csak a beolvasztással jelenik meg.

3. **A PR állapota a szolgáltatónál** — elfogadott-e, és teljesülnek-e a branch-védelmi követelmények:
   ```bash
   gh pr view feature/cycle-NN-<cycle-name> --json state,reviewDecision,mergeStateStatus
   ```
   _(GitLab: a lenti blokk; Bitbucket: a `conventions.md` access-parancsa.)_
   - **`reviewDecision: APPROVED` + nincs blokkoló check** → tovább a 4. lépésre.
   - **`reviewDecision` üres** (a repóban nincs kötelező jóváhagyás: nincs ágvédelem, vagy az nem kér review-t) **és `mergeStateStatus` `CLEAN`, `HAS_HOOKS` vagy `UNSTABLE`** → tovább a 4. lépésre: a szolgáltató nem követel jóváhagyást, a beolvaszthatóságot ő mondta ki. (Ez a CI-belépő szabálya is. A saját PR-t egyébként sem lehet jóváhagyni.)
   - **`mergeStateStatus: UNKNOWN`** → a szolgáltató a push után még számol: kérdezd újra néhány másodpercenként, legfeljebb egy percig, és csak utána értékeld.
   - **bármi más** (nyitott change request, `REVIEW_REQUIRED`, `BLOCKED`, `DIRTY`, `BEHIND`, függő kötelező check, draft PR) → **STOP**: minden gépi kapu zöld, a PR jóváhagyásra vár. Enélkül az `RD8` nem áthelyeződne, hanem **eltűnne**.

   **GitLab** (saját üzemeltetésű GitLabnál a `GITLAB_HOST` szerinti hoszton) — a merge request állapota a REST API-ból (a `glab mr view -F json` a `merge_status`-t nem adja, a `detailed_merge_status`-t pedig csak a GitLab 15.6-tól — régebbin üresen):
   ```bash
   IID=$(glab mr view feature/cycle-NN-<cycle-name> -F json | python3 -c 'import json,sys; print(json.load(sys.stdin)["iid"])')
   glab api "projects/:id/merge_requests/$IID"   # state, draft, detailed_merge_status, merge_status, has_conflicts, blocking_discussions_resolved, head_pipeline
   ```
   - **`state` nem `opened`** → **STOP** (az MR lezárva vagy már beolvasztva).
   - **Van nem üres `detailed_merge_status`** (GitLab 15.6+): `mergeable` → tovább a 4. lépésre (a szolgáltató kimondta, hogy a jóváhagyás és a kötelező pipeline teljesül); `checking`, `unchecked`, `preparing` vagy `approvals_syncing` → a szolgáltató még számol: kérdezd újra néhány másodpercenként, legfeljebb egy percig; **bármi más** (`not_approved`, `requested_changes`, `ci_must_pass`, `ci_still_running`, `conflict`, `need_rebase`, `draft_status`, `discussions_not_resolved`, `blocked_status` …) → **STOP**.
   - **Nincs `detailed_merge_status`** (régebbi GitLab): tovább a 4. lépésre csak, ha **mind** teljesül — `draft: false`, `has_conflicts: false`, `merge_status: can_be_merged`, `blocking_discussions_resolved: true`, és a `head_pipeline` vagy nincs, vagy az állapota `success` / `skipped`. Ha a `merge_status` `unchecked` / `checking`, vagy a pipeline `created` / `pending` / `running` → kérdezd újra néhány másodpercenként, legfeljebb egy percig. **Bármi más** (draft, ütközés, `cannot_be_merged`, nyitott kötelező megbeszélés, bukott pipeline) → **STOP**. A kötelező jóváhagyást ilyenkor a szolgáltató a beolvasztáskor maga érvényesíti (4. lépés).
   - A STOP szövege mindkét esetben: minden gépi kapu zöld, a merge request jóváhagyásra (vagy javításra) vár, a kiváltó mezővel — a hallgatás nem enged tovább.

---

## 4. A beolvasztás

A `conventions.md` `## <sec:cv_merge_strategy>` **<field:f_provider>** és **<field:f_merge_type>** mezője szerint — a kapcsoló a <field:f_merge_type> értékéből: `squash` → `--squash`, `merge commit` → `--merge`, `rebase` → `--rebase`; hiányzó vagy ismeretlen értéknél a beolvasztás előtt állj meg, és kérdezz:

```bash
gh pr merge feature/cycle-NN-<cycle-name> <--squash | --merge | --rebase> --delete-branch=false
```

**GitLabon** a kapcsoló ugyanebből a mezőből: `squash` → `--squash`, `merge commit` → kapcsoló nélkül, `rebase` → `--rebase`; a forrás-ág törlését nem kéred (a branch policy dönt — a fenti `--delete-branch=false` párja); az `--auto-merge=false` nélkül a `glab` futó pipeline mellett beolvasztás helyett csak auto-merge-et állítana:

```bash
glab mr merge feature/cycle-NN-<cycle-name> --yes --auto-merge=false [--squash | --rebase]
```

Ha a `glab mr merge` hibát ad (például hiányzó kötelező jóváhagyás vagy bukott kötelező pipeline — régebbi GitLabon ezt a 3. lépés mezői nem mutatják), **STOP** a hibaüzenettel: a merge request jóváhagyásra (vagy javításra) vár.

_(Bitbucket: a `conventions.md` access-parancsa. A merge típusa ott is a <field:f_merge_type> mezőből jön.)_

> **A ciklus ágának törlése nem ennek a lépésnek a dolga** — a szolgáltató branch policy-je dönt róla. A merge után a ciklus lezárul; ami utána jön (dev deploy, dev-teszt, kiadás), az a projekt CI/CD-jéé, a kereten kívül.
>
> **Izolált üzemmódban (PR van, de a merge a te gépeden történik)** a merge előtt **kötelező a felhasználói megerősítés** (RD8):
> <!-- INCLUDE:lang/09-merge.md#RD8-merge-megerosites -->

### Megállás — a validálás vagy egy kapu nem engedte tovább

<!-- INCLUDE-TRAINING:shared/training-stop-accept.md -->

**A gyakorló elfogadás itt (csak gyakorló telepítésben):** ha a hibaleírás a `test-report/pr-validate/` alatt áll, a kérdés az 1. pont előtt jön. **Igen esetén:** az 1. pont (a léptetés visszaállítása) **kimarad**; a 2. pont commitja a rekorddal együtt kerül a ciklus ágára; a 3. pont (`after_merge --stopped`) nem fut; utána a *3. A beolvaszthatóság* lépés jön — a PR-kör scriptje a rekorddal a kört átengedettnek látja. **Nem esetén**, és ha a megállásnak nincs hibaleírása (egy kapu állt meg), a pontok sorrendben.

1. **A léptetést állítsd vissza** — a megállt kör nem viszi magával a `VERSION`-t, különben a közben előrelépő fő branch-csel ütközne; a javítás utáni újrafuttatás újraszámolja:
   ```bash
   python3 <platform-scripts-mappa>/version-bump.py specs/cycle-NN-<cycle-name> --restore
   ```
2. **A bizonyíték a helyén van — ne töröld, ne írd felül.** Commitold és küldd fel a ciklus ágára (a `test-report/pr-validate/` mappát és a hibaleírást): a PR-en így látszik. A fő branch érintetlen, a PR nyitva marad.
3. **Az `after_merge` pont a megállás ágán** — egyszer, a plugin-példányai (értesítés, Jira) a ciklus fájljaiból tudják, mi történt; a `FAIL_*` itt csak figyelmeztet:
   ```bash
   python3 <platform-scripts-mappa>/plugin-run.py --point after_merge --cycle-dir specs/cycle-NN-<cycle-name> --stopped
   ```
   `exit 3` → egy `mcp` / `agent` példány hívása (a kiírt szabály szerint), utána a kiírt `--resume`. Nincs bekötött példány → egy sor mondja ki.
4. **A folytatás a hibaleírásé:** a *Hogyan folytasd* szakasza adja a pontos parancsot (`input: @…/test-report/pr-validate/failed-validation-NN.md`). Írd ki a felhasználónak szó szerint. Kódhibánál a `06` folytatja, és a lánc onnan tér vissza ide; **drift-javaslatnál** (a PR köre egy tartalmi hiányt talált) a felhasználó dönt a `drift-NN`-ről — jóváhagyás után a helyi `/as-validate` viszi végig (beépítés, a drift taskjai, teljes kör), és a PR köre újra fut. Ha a bukás **nem ehhez a ciklushoz tartozik** (másik ciklus regressziója, környezeti hiba), a leírás nem javasol fázist: a döntés emberi (új ciklus indulhat rá).

Gépi futtatásban a CI-belépő ugyanezt teszi, és a folytatás a PR-kommentbe is bekerül.

---

## 5. Lezárás

**Az `after_merge` pont — a beolvasztás után, a záró üzenet előtt:** `python3 <platform-scripts-mappa>/plugin-run.py --point after_merge --cycle-dir specs/cycle-NN-<cycle-name>` — egyszer; a plugin-példányai (például egy `webhook` értesítés, egy `jira` komment) a ciklus fájljaiból tudják, mi történt. A `FAIL_*` itt csak figyelmeztető sor a záró üzenetben (a fázis munkája már megtörtént); `exit 3` → egy `mcp` / `agent` példány hívása, utána a kiírt `--resume`. A pont mappája (`test-report/<…>/plugins/`) elrejti magát a git elől — commit nem kell.

A roadmap és a `cycle-status.md` a beolvasztás előtt, a 3. lépés 2. pontjában lezárult (ott a helye: a lezárás a PR része). Itt már csak a következő lépés jelzése van:

1. Jelezd a következő lépést:
   **Hibajavító vagy előrevett ciklusnál** (a név `bugfix` vagy `priority` tagje — `cycle-NN.M_bugfix_…`, a régi `bugfix-for-MM` is, `cycle-NN_priority_…`) a felfüggesztett ciklusra való visszatérést a `phase-close.py` farka adja (a figyelmeztetés, az ág, a fázis, ahol megállt, a fő ágon állva a váltás parancsa, a szinkron parancsa és a várható folytatás) — ne írd át, és ne tegyél mellé saját `git switch` sort. Ha a farok utolsó sora a visszaváltás kérdése, várd meg a választ: igenre, ha a munkafa tiszta (`git status --porcelain` üres), futtasd a `git switch <ág>`-at, és mondd ki, hogy most `/clear`, majd a farok parancsa következik; ha a munkafa nem tiszta, ne válts — mondd meg, mely fájlok nem tiszták. Nemre nem váltasz. Ha a farokban `cd` sor áll (az ág egy másik munkafában van), kérdés nincs: a felhasználó ott, új munkamenetben folytat.

<!-- INCLUDE:lang/09-merge.md#zaro-uzenet-merge -->
