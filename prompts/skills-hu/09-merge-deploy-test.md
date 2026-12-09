---
phase: 09
name: as-merge-deploy-test
description: "(descriptions.json)"
prerequisites:
  - "specs/cycle-NN-<name>/tasks.md státusz: <status:done>"
  - "specs/cycle-NN-<name>/plan.md státusz: <status:done> (quick-flow ciklusban nincs plan.md)"
  - "specs/cycle-NN-<name>/spec.md státusz: <status:done> (quick-flow ciklusban: spec-plan.md)"
  - "specs/cycle-NN-<name>/test-report/validate/validation-report.md — az utolsó lezárt kör zöld teljes kör, a táblájában nincs nyitott Must fix (a 07 review-kapuja)"
  - "conventions.md `## <sec:cv_review_and_merge>` — `PR submission: no` (különben STOP)"
output:
  - "specs/cycle-NN-<name>/test-report/dev-test/ — a dev-teszt bizonyítéka, ha van deploy-szekció (results.json, a tesztriportok, dev-test-report.md; bukáskor failed-validation-NN.md)"
  - "specs/cycle-NN-<name>/cycle-status.md — generált ciklus-státusz"
  - "Merged cycle branch (lokális merge a conventions.md Merge stratégiája szerint)"
  - "specs/roadmap.md — a ciklus lezártként jelölve"
prev: as-doc-sync
next: as-write-spec
scripts:
  - "scripts/version-bump.py — a VERSION léptetése a deploy előtt; bukáskor --restore"
  - "scripts/run-tests.py — a dev-teszt a plan gépi táblájából (--phase dev-test), quick-flow ciklusban a projekt-szintű táblából"
  - "scripts/report-gate-check.py — a dev-teszt riport-artefaktumai (TR3)"
  - "scripts/failed-validation.py — a dev-teszt hibaleírásának sorszáma és lezárása (--folder dev-test), és a dev-teszt kihagyásának feltétele (env-open)"
  - "scripts/pr-round.py — a fő ág ellenőrzése (fresh), a dev-teszt javító hurkának ítélete (verdict --folder dev-test) és a ds22 hibaleírása (describe)"
  - "scripts/ds22-gate-check.py — a generált dokumentáció kapuja a hurok javítása után"
  - "scripts/plugin-run.py — a fázis plugin-pontjai (before_merge_deploy_test, before_deploy, after_deploy, after_merge_deploy_test)"
  - "scripts/cycle-status.py — a generált cycle-status.md (--write)"
  - "scripts/drift-check.py — a függő drift kapuja és a beépítés ellenőrzése"
  - "scripts/contract-guard.py — a gépi tábla helyben javított cellája tényleg mechanikus-e"
  - "scripts/secrets-check.py — minden commit előtt: nincs követett titokfájl, privát kulcs; a dev-teszt bizonyítékában (--paths) nincs titoknak látszó sor"
  - "scripts/roadmap-close.py — a ciklus lezárása a roadmapban (✅), a beolvasztás előtt, a ciklus ágán"
shared:
  - "shared/training-stop-accept.md"
  - "shared/drift.md"
  - "shared/list-format.md"
---
# 09 — Merge, deploy és dev-teszt (izolált út, PR nélkül)
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

<!-- INCLUDE:shared/drift.md#drift-gate -->

---

Spec driven development-ben fejlesztünk szoftvert. A fejlesztés ciklusokra van bontva. Minden ciklus egy önállóan lefejleszthető, önállóan tesztelhető részegysége a teljes implementációnak.

Ez a folyamat **9. fázisa (0–9)**: 0-init · 1-ciklusok · 2-spec · 3-plan · 4-tasks · 5-analyze · 6-implement · 7-validate (tesztek + review) · 8-doc-sync · **9-merge-deploy-test ←**.

> **A kódreview NEM ebben a fázisban van (RV1).** Az `as-reviewer` subagent és a review önjavító hurka a **`07-validate`** fázisba került. Mire idejutsz, a review már tiszta — ebben a skillben a *review* az **emberi jóváhagyás** (RD8), nem egy újabb agent-futás.

> **🔴 PR nélkül a ciklus a helyi validálással zárul — és merge előtti tesztkör nincs.** Ez az út POC-ra, kísérleti vagy egyfejlesztős projektre való: a minőségi kapu a helyi `07` (a validálás), egy második tesztkör a beolvasztás előtt nem ad új információt. Ha a `conventions.md` deploy-szekciója `ready`, **és** a **<field:f_cycle_dev_test>** mezője `igen`, a ciklus a beolvasztás **előtt** a teszt-környezetre települ, és ott lefut a dev-teszt — az egyesített és léptetett ciklus-ágról, tehát pontosan azt méri, ami landol. Ilyenkor csak zöld dev-teszt után jön a beolvasztás; bukásnál a `main` **érintetlen**. **Egyetlen kivétel:** ha a dev-teszt környezeti hiba miatt bukott (a `dev-test/` mappa legutolsó, nyitott hibaleírása környezeti hibát mond), és a környezet nem javítható időben, a ciklusvég újrafuttatásakor a felhasználó okkal kihagyhatja a dev-tesztet — a ciklus ilyenkor kimondottan **dev-teszt nélkül** olvad be (*A dev-teszt kihagyása környezeti hiba után*, a 3/a után). Minden más esetben (az alapérték: **<field:f_cycle_dev_test>** `nem`) a ciklus a verzió-léptetés után beolvad — a dev deploy és a dev-teszt a cikluson kívül, a CI-ban vagy kézzel történik. Ha egy projekt több ellenőrzést kíván, a PR-es ág való neki (`PR submission: yes`).

---


<!-- INCLUDE:shared/list-format.md -->

## <field:f_prerequisite>

0. **Ciklus-beazonosítás:** ha a felhasználó megadott ciklust/fájlt, azt használd; különben a legfrissebb `specs/cycle-*` mappát ajánld fel megerősítésre — <!-- INCLUDE:lang/common.md#ciklus-beazonositas --> — és várj a válaszra, mielőtt továbblépsz. **Quick-flow ciklusban** (a mappában `spec-plan.md` van, `plan.md` nincs) a mappa `specs/cycle-NN_quick-flow_<cycle-name>/` (hibajavító ciklusnál `specs/cycle-NN.M_bugfix_quick-flow_<cycle-name>/`), és a ciklus ága ennek megfelelő: a lenti parancsokban ezzel helyettesítsd.

1. **`conventions.md` létezés-ellenőrzés:** olvasd be a projekt gyökerében a `conventions.md`-t — a `## <sec:cv_merge_strategy>`, a `## <sec:cv_review_and_merge>` és (ha van) a `## <sec:cv_deploy>` szekciót. Ha a fájl nem létezik, STOP — térjenek vissza a `00` fázishoz.

1.b **🔴 Topológia-kapu — ez az egyetlen kemény kikényszerítés ebben a családban.** A `## <sec:cv_review_and_merge>` szekció `PR submission` mezője dönt:
   - **`no`** → ez a helyes skill, folytasd.
   - **`yes`** → **STOP, hiba.** Ez a skill csak PR nélküli (osztatlan) üzemmódban használható: <!-- INCLUDE:lang/09-merge.md#pr-kotelezo --> Ne kerüld meg a PR-t — a `main`-re nyomott kód utólag nem vonható vissza, és a PR megkerülése **policy-sértés**, nem kényelmi kérdés.
   - **`n/a` (No-VCS projekt, BD11)** → ebben a projektben a ciklusvég ennek a skillnek ez az ága: a PR-es skillek, a deploy és a beolvasztás nem futnak. Jelezd; **a roadmap-lezárás előtt** léptesd a verziót: `python3 <platform-scripts-mappa>/version-bump.py specs/cycle-NN-<cycle-name> --no-vcs` (a helyi `VERSION`-ből lép, a ciklus mappájába írt `version-bump.json` nyom véd a kettős léptetés ellen; `exit 1`/`2` → STOP, mint a 2. lépésben). Utána zárd le a roadmap-en a ciklust (`✅`), majd add ki a záró farkat: a `python3 <platform-scripts-mappa>/phase-close.py --phase 09 --result pass --cycle specs/cycle-NN-<cycle-name>` kimenetét szó szerint (a roadmap következő ciklusa; hibajavító ciklusnál a felfüggesztett ciklus folytatása, kérdés nélkül), és állj meg.

2. **Munkafa-ellenőrzés:** futtasd `git status --short`. <!-- INCLUDE:shared/commit-no-ask.md#worktree-check --> A ciklus **saját feature branch-én** dolgozol; a fő branch-re váltás majd a Merge lépésben, felhasználói megerősítés után történik (RD8) — itt ne válts.

2.b **Worktree-helyzet (W1):** ez a fázis a fő branch-re vált, ezért **a `main`-t tartalmazó worktree-ben kell futnia**. Ellenőrizd:

   ```bash
   git worktree list
   git rev-parse --git-common-dir     # ha nem `.git`, linked worktree-ben vagyunk
   ```

   - **Egyetlen worktree** → nincs teendő, a lenti lépések változatlanul jók.
   - **Linked worktree-ben vagyunk** → **STOP.** A `git switch main` itt megtagadva lesz („already used by worktree"). A `06`–`09` szakasz a **fő** worktree-ben fut: a ciklust oda kell visszaköltöztetni (`git worktree remove ../<ciklus-worktree>`, majd a fő worktree-ben `git switch feature/cycle-NN-<cycle-name>`), és onnan folytatni. A commitálatlan tartalmat előbb commitold — `--force`-ot **ne** használj.
   - **Van egy MÁSIK worktree `cycle-*` branch-en** → az egy párhuzamosan tervezett ciklus. Ez a merge-et **nem** blokkolja (a másik ciklus a `05`-ig van), de a merge után szólj: a másik ciklusnak a `06` előtt be kell hoznia a friss `main`-t és újra kell futtatnia az `05`-öt (PW2).

3. **Státusz-kapu:** a validálás PASS esetén `<status:done>`-re állítja a ciklus dokumentumainak státuszát. Ellenőrizd:
   - `tasks.md` státusza: `<status:done>` — és **nincs rajta `[validate-loop]` marker** (a marker megrekedt hurkot jelent)
   - teljes flow-ban a `plan.md` és a `spec.md` státusza is `<status:done>` (quick-flow ciklusban ez a pont kimarad: ott a `tasks.md` státusza a belépő kapu)
   - gyakorló telepítésben a validálás gyakorló elfogadással is lezárulhat (nyitott tételekkel): ilyenkor is `<status:done>` a státusz, a `cycle-status.py` a validálást késznek mutatja, a nyitott tételek ⚠ sorként maradnak — ezt a kapuk egyetlen közös olvasóból (`training_banner.py`) tudják, a rekordot (`training-accept.json`) kézzel ne olvasd és ne írd

   Ha bármelyik nem `<status:done>`, a validálás még nem futott le sikeresen — térj vissza a `07` fázishoz (quick-flow ciklusban: `/as-validate-quick-flow`).

4. **Review-kapu (RV1):** a `validate-gate-check.py specs/cycle-NN-<cycle-name> --review-only` `exit 0`-t ad: a validálási riport utolsó lezárt köre teljes kör, a review-ja megvan (`test-report/validate/round-NN/code-review.md`), és a kör „<sec:round_findings>” táblájában nincs nyitott `<status:must_fix>`. Ha nem így van, a 07 review-kapuja nem zárult le — **STOP**, térj vissza a `07` fázishoz. **Ne merge-elj review nélkül**, és ne futtasd le itt a review-t „gyorsan": az a 07 dolga, a saját javító hurkával és leállási korlátaival.

5. **Doc-sync kapu (csak a teljes flow-ban):** a `08-doc-sync` fázisnak le kellett futnia a validált kódra. Ellenőrizd, hogy a ciklus `doc-sync-plan.md`-je létezik-e, nincs benne elvégzetlen `[ ]` tétel, nincs nyitott `doc-sync-questions.md` kérdés, és a DS22 kapu zöld volt. Ha ez nem igaz, térj vissza a `08-doc-sync` fázishoz. **Merge előtti doc-sync ellenőrzés (DS23.2):** hogy a `08` lezáró commitja óta nem változott kód, azt az 1. lépés gépileg méri (kódváltozásnál a validálás, utána a doc-sync parancsát adja) — itt kódot nem nézel. A `08-doc-sync` és a `07` review-kapuja független kapuk: az as-reviewer kizárólag kód-tételeket ad, a generált dokumentáció helyességét a `08` DS22 kapuja biztosítja. **Tilos** itt bármilyen kód-findingot gyártani vagy a doc-syncet review-vá alakítani.

---

## Plugin-pontok

A fázis négy pontján a projekt plugin-példányai futnak (`.alespec-plugins/`; a pont-futtató a `plugin-run.py`; a mappájuk a `test-report/merge-deploy-test/plugins/<pont>/`, a git elől rejtve). Nincs bekötött példány → egy sor, és tovább.

- **`before_merge_deploy_test`** — **most**, az előfeltételek után, a munka előtt:

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point before_merge_deploy_test --cycle-dir specs/cycle-NN-<cycle-name>
  ```

  `exit 2` → megállás, ember dönt: a ciklusvég nem indul (az `after_merge_deploy_test` `--stopped`-dal fut).
- **`before_deploy`** és **`after_deploy`** — **telepítésenként**, a 3/b deployja előtt és a 3/c zöld health-checkje után (lent), a dev-teszt riport aktuális `## Kísérlet N` számával (`--attempt <N>`: minden telepítés saját `attempt-NN/` almappát kap); a zöld javító hurok után az `after_deploy` még egyszer, a futó példány ellen (*A dev-teszt bukása* 5. pontja). `exit 2` → megállás, ember dönt: a `before_deploy` után nincs deploy, az `after_deploy` után nincs dev-teszt; a *Megállás* 4–6. lépése szerint zársz (commit a ciklus ágára, `after_merge_deploy_test --stopped`, a folytatás üzenete) — hibaleírás nélkül, a teendő a pont kiírt sorai. A 3/a kihagyott telepítésénél (`--deploy-skip`) a két pont nem fut.
- **`after_merge_deploy_test`** — a beolvasztás után, a záró üzenet előtt; a megállás-ágon `--stopped`-dal (lent). A `FAIL_*` itt csak figyelmeztet.

<!-- INCLUDE-ON-DEMAND:shared/plugin-point.md | egy `plugin-run.py` hívás nem `exit 0`-val tér vissza, vagy a kimenetét értelmezed (a kilépő kódok, a modell-hívás, a `--resume`, az újrafuttatás) -->

---

## Feladatod

A ciklus lezárása **három lépésben, kötött sorrendben**:

1. **A fő ág ellenőrzése** (1. szakasz) — egyetlen hívás: `pr-round.py fresh`. A fő ágat ez a skill **nem hozza be**: ha nem mozdult (vagy a behozása után zöld validálás futott), tovább, újratesztelés nélkül; ha mozdult, **STOP** a szinkron és a validálás parancsával.
2. **Verzió-léptetés és deploy a dev-környezetre a ciklus ágáról** (2–3/c szakasz) — a léptetés (`version-bump.py`), utána, ha a `conventions.md`-ben van deploy-szekció: megerősítés → deploy → health-check.
3. **Dev-teszt és beolvasztás** (3/d–5. szakasz) — a dev-teszt (csak a telepített példány elleni teszt) a `test-report/dev-test/` mappába; bukáskor **javító hurok** (a validáló skill a `dev-test/` mappába), utána újra deploy és dev-teszt; zölden a **beolvasztás** kötelező felhasználói megerősítés után (RD8) — előtte, a ciklus ágán a roadmap-lezárás és a generált `cycle-status.md` —, majd **a ciklus ágának törlése**. <!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

> **🔴 Minden commit előtt titok-próba** (a léptetés, a dev-teszt bizonyítéka, a bukás commitja, a roadmap-lezárás, a beolvasztás): `python3 <platform-scripts-mappa>/secrets-check.py` — a dev-teszt bizonyítékát hordozó commit előtt `--paths specs/cycle-NN-<cycle-name>/test-report/dev-test`-tel, mert a `deploy.log` a deploy-eszköz teljes kimenete, és hordozhat tokent vagy jelszót. `exit 1` → **STOP, commit nélkül**, a kimenet teendőjével: egy titoknak látszó sor a bizonyítékban (a kimenet `fájl:sor` listája) → a sort kitakarod (például a `deploy.log`-ban), utána újra a commit; követett titokfájl vagy privát kulcs → a kimenetben álló út. A kivétel-lista itt nem segít: az csak a követett privát kulcsra hat.

> **🔴 A sorrend nem felcserélhető.** A deploy és a dev-teszt a beolvasztás **előtt** fut, a ciklus ágáról. Ha fordítva tennénk, a bukás pillanatában a `main`-en már ott állna a ciklus teljes diffje, és a javítás visszavezetése egy **második** beolvasztás lenne. Így viszont bukásnál a `main` **érintetlen**, a teszt-környezet visszaáll az előző verzióra, a javítás a ciklus ágán megy, és a beolvasztás egyszer történik.

**A dev-teszt bukása javító hurkot indít** (a PR körének mintájára): a validáló skill (`/as-validate`, quick-flow ciklusban `/as-validate-quick-flow`) fut a `test-report/dev-test/` mappába, a saját javító ágenseivel és közös számlálójával — ez a skill maga subagentet nem indít. A kézi visszaút (hibaleírás → a fogadó fázis → `07` → `08` → ide) csak a hurok kimerülése, nem javítható eset vagy környezeti hiba után jön; környezeti hiba után a kihagyás is lehetséges út (a ciklusvég újrafuttatásakor, a felhasználó döntésére — a hibaleírást ekkor a kihagyás zárja). Minden más bukó ellenőrzésnél (a doc-sync, a review, a beolvasztás kapui) a visszairányítás marad.

---

## 1. A fő ág ellenőrzése — a ciklus ága a mai fő ágon validált-e

A `07` zöld tesztjei és a `08` doksija **azon az alapon** készültek, ahonnan a ciklus ága nőtt. Ha a fő ág időközben előrement, a beolvasztás egy **soha nem tesztelt kombinációt** hozna létre. **Ez a skill a fő ágat nem hozza be** — csak megméri, egyetlen hívással:

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/pr-round.py fresh specs/cycle-NN-<cycle-name>
```

A script a fő ág nevét a `conventions.md` `## <sec:cv_git_conventions>` **<field:f_main_branch>** mezőjéből veszi; ha van `origin`, maga futtatja a `git fetch`-et, és a helyi meg a távoli fő ág csúcsát is nézi (remote nélkül csak a helyit). A mérés: a `test-report/validate/` utolsó lezárt köre zöld teljes kör, tiszta munkafán futott, a commitja tartalmazza a fő ág mai csúcsát, és azóta nem változott kód — teljes flow-ban a ciklus utolsó `08-doc-sync` commitja óta (a `specs/`, a `docs-generated/` és a keret fájljai — a telepített keretfájlok, a `conventions.md` — nem számítanak). Ha a kör `results.json`-ja a kód ujjlenyomatát is hordozza, a tiszta munkafa és a kódváltozás helyett az dönt: a validált kód tartalma egyezik-e a `HEAD`-ével — így a javító hurok után zöldült kör a `07` és a `08` commitja után is érvényes.

- **`exit 0`** → a fő ág nem mozdult, vagy a behozása után zöld validálás futott: tovább a 2. lépéssel, **újratesztelés nélkül**. A kimenet `OK:` sorát jegyezd meg: a dev-teszt riportjába (*Fő ág-ellenőrzés*) és a záró üzenetbe kerül.
- **`exit 1`** → **STOP**: a léptetés, a deploy és a beolvasztás nem fut, a `main` és a ciklus ága érintetlen. A kimenet megnevezi az okot és a teendőt, a pontos parancsokkal, sorrendben — a fő ág előrement és nincs behozva: `/as-synchronize`, utána `/as-validate` (quick-flow ciklusban `/as-validate-quick-flow`), teljes flow-ban `/as-doc-sync`, utána újra ez a skill; be van hozva, de utána nincs zöld teljes kör, vagy azóta kód változott: ugyanez a szinkron nélkül; a validált kódban nem követett fájlok voltak, amelyeket a commit nem vitt: fájlonként a commit (ha a kód része) vagy egy `.gitignore`-sor és a commitja (ha egy tesztfutás terméke), utána újra ez a skill — `/as-validate` nélkül. Írd ki szó szerint, a kimenet sorait behelyettesítve:
<!-- INCLUDE:lang/09-merge.md#fo-ag-stop -->
- **`exit 2`** → a fetch hibája vagy használati hiba: **STOP** a kiírt okkal — nincs csendes visszaesés a helyi fő ágra.

**Ne hozd be kézzel a fő ágat** (`git rebase` / `git merge` a fő ágra), és ne kerüld meg a megállást: a behozás a szinkron dolga, a behozott kód mérése a validálásé — ez a skill csak a mai fő ágon zölden validált ciklust engedi tovább.

**Folytatásnál az 1. és a 2. lépés kimarad.** (Ha a nyom `"step": "NONE"` — segédkód-ciklus, nincs léptetés —, a 3. lépés is: folytasd a 4. lépéssel.) Ha a ciklus mappájában `version-bump.json` áll, a léptetés már commitolva van: egy megszakadt ciklusvég után futsz újra (például a dev-teszt javító hurka után). Az ellenőrzés a léptetés előtt zöld volt; a léptetés és a hurok javításai a ciklusvég saját változásai, ezeket a dev-teszt méri — folytasd a 3. lépéssel. (A *Megállás* visszaállítja a léptetést és törli a nyomot: a kézi út után az ellenőrzés újra fut.) **A dev-teszt kihagyásának folytatása:** ha a `version-bump.json` áll, **és** a `test-report/dev-test/dev-test-report.md` legutolsó kísérlet-blokkja `<!-- user-skip -->` jelölős, a kihagyás már megtörtént — a 3. lépés kimarad (a `--deploy-state` és a 3/a előfeltétel-ellenőrzése sem fut): a *A dev-teszt kihagyása környezeti hiba után* sorrendjének **hiányzó lépéseitől** folytatod — a (2) `close --user-skip` (újrafuttatva biztonságos: a lezárt leírást kihagyja, `exit 0`), a (3) riport-kapu, a (4) commit, ha még nincs meg —, majd az (5) 4. lépés. Az `env-open` ekkor már `exit 1`-et adhat (a leírás lezárult): ez nem akadály, a kihagyás megtörtént.

## 2. Verzió-léptetés — a deploy ELŐTT

A ciklus pontosan **egy** verziót termel — kivéve a segédkód-ciklust (csak tesztelési segédkód változott; lent, `VERSION_STEP=NONE`). A léptetés a fő ág ellenőrzése **után**, a deploy **előtt** történik — így a teszt-környezetre az a verzió kerül, ami landol, és a csomag címkéje a léptetett `VERSION`. **Egyetlen script-hívás**:

```bash
python3 <platform-scripts-mappa>/version-bump.py specs/cycle-NN-<cycle-name> --base origin/main
```

_Remote nélküli repóban `--base main`; a `main` helyére a `<field:f_main_branch>` mező kerül._

- **A cél mindig a `main` `VERSION`-jéből számolódik, nem a munkafáéból** — ezért az újrafuttatás (pl. egy dev-teszt javítása után) sosem léptet kétszer. A lépés-típus: a `plan.md` (quick-flow ciklusban a `spec-plan.md`) **<field:f_version_step>** mezőjének `major` értéke → `MAJOR`; a ciklusnév `bugfix` tagje (`cycle-NN.M_bugfix_…`, a régi `bugfix-for-MM` is) → `PATCH`; egyébként `MINOR`.
- **`exit 0`** → a `VERSION` és a `conventions.md` `## <sec:cv_versioning>` szekciójának **<field:f_version_sync_command>** táblája (modulonként egy sor, a munkakönyvtárából futva) által módosított fájlok a munkafában vannak; a kimenet `CHANGED` sorai sorolják fel őket, a ciklus mappájába írt `version-bump.json` nyommal együtt. **Commitold most, a ciklus ágára** — így a deploy egy commitolt állapotot telepít, és a dev-teszt riportja ennek a commitnak az azonosítóját rögzíti:
  ```bash
  python3 <platform-scripts-mappa>/secrets-check.py
  git add VERSION specs/cycle-NN-<cycle-name>/version-bump.json <a CHANGED sorok fájljai>
  git commit -m "cycle-NN: 09 - verzió <X.Y.Z>"
  ```
- **`exit 0` és `VERSION_STEP=NONE`** → **segédkód-ciklus:** a ciklusban nincs termék-változás (a `conventions.md` `## <sec:cv_support_code>` táblája szerint; ugyanaz a döntés, mint a validálás belépőjén), ezért **nincs léptetés** — a `VERSION` és a szinkron-parancs nem futott, a `CHANGED` sor csak a nyom. Commitold a nyomot (`secrets-check.py`, utána `git add specs/cycle-NN-<cycle-name>/version-bump.json` és `git commit -m "cycle-NN: 09 - verzió <X.Y.Z> (nincs léptetés)"`), és **a 3. lépés — a deploy és a dev-teszt — kimarad**: mondd ki a felhasználónak (nincs termék-változás, nincs mit telepíteni; a `DEPLOY_LAST_SUCCESS` nem változik), és folytasd a 4. lépéssel, a szokásos megerősítéssel.
- **`exit 1`** → a szinkron-parancs bukott, és a script **visszaállította** a léptetést. **STOP** a kimenettel: a deploy és a merge nem fut, a `main` érintetlen. A parancsot javítsátok (a `conventions.md` módosítása a ciklus része, GC1), és futtasd újra ezt a lépést.
- **`exit 2`** → nincs `VERSION` a `main`-en, nem semver alak, vagy ismeretlen <field:f_version_step> érték — **STOP** a hiba szövegével (a `VERSION`-t a `00` hozza létre).

---

## 3. Deploy a teszt-környezetre és dev-teszt

**A deploy-szakasz állapota dönt — egy helyről olvasva:** `python3 <platform-scripts-mappa>/run-tests.py --deploy-state --conventions conventions.md` (`exit 2` → a szakasz hiányos vagy ellentmondásos: STOP, a kiírt hibával és a benne álló paranccsal). A **<field:f_deploy_state>** négy értéke és a **<field:f_cycle_dev_test>** mező három ágra megy:
- **`ready` és <field:f_cycle_dev_test>: `igen`** → a lenti 3/a–3/e lépések futnak. **`ready` és `nem`** (az alapérték) → mondd ki egy mondatban: a dev deploy és a dev-teszt a cikluson kívül, a CI-ban vagy kézzel történik; ugorj a 4. lépésre. A kimenet két sorát jegyezd meg: **<field:f_deploy_diagnostics>** (a bukás-ág diagnosztikája, vagy hogy nincs megadva) és az **utolsó sikeres deploy** sora (a `.alespec-env/deploy.env` `DEPLOY_LAST_SUCCESS` nyoma; ha „még nem futott”, ez a deploy-lánc **első futása**).
- **`needed` · `planned`** → a távoli deploy még nincs kész (kell, de a módja nincs kitalálva · kitalált, de még nincs megvalósítva): mondd ki egy mondatban, hogy a telepítést és a dev-tesztet kihagyod, és miért (az állapot szó szerint), és ugorj a 4. lépésre; a záró üzenet a javaslatot és a pontos parancsot is adja — döntsétek el, illetve építsétek meg a telepítést: `/as-project-setup deploy` —, a `cycle-status.md`-ben pedig a nyitott deploy-állapot áll, nem „nincs deploy”. Quick-flow ciklusban ugyanígy.
- **`not-needed`** → mondd ki egy mondatban, hogy ebben a projektben nincs deploy (az indokkal), és ugorj a 4. lépésre. _(Ha ilyenkor a plan gépi táblájában `<status:phase_dev_test>` sor áll, az a terv hibája: az `05` kapuja és a `run-tests.py` is megállítja — `exit 3`.)_

A deploy-szekció mezői: **<field:f_deploy_env>** (név és elérés) · **<field:f_deploy_command>** (szó szerint; a `{version}` helyőrző a léptetett verzióra cserélődik) · **<field:f_deploy_tag>** (a léptetett `VERSION`) · **<field:f_deploy_health_check>** (parancs a cél-hostra) · **<field:f_deploy_rollout_timeout>** · **<field:f_deploy_rollback_command>** · opcionálisan **<field:f_deploy_running_version>**. A szekció al-címsorokkal csoportosított is lehet (`### <sec:cv_deploy_where>` · `<sec:cv_deploy_prereq>` · `<sec:cv_deploy_build>` · `<sec:cv_deploy_verify>` · `<sec:cv_deploy_rollback>`), és további **opcionális** mezőket hordozhat: **<field:f_deploy_allowed_targets>** (csak ezek érinthetők — más célra nem deployolsz) · **<field:f_deploy_access>** · **<field:f_deploy_precheck>** · **<field:f_deploy_tools>** · **<field:f_deploy_secrets>** (változónevek) · **<field:f_deploy_network>** · **<field:f_deploy_registry>** · **<field:f_deploy_when_to_use>**. A mezőket **név szerint** használd; **ha az új mezők hiányoznak (lapos, régi szekció), a viselkedés a régi.** **Ha a <field:f_deploy_rollback_command> mező üres, a deploy NEM indul:** STOP, és kérd a pótlását — visszaállítás nélkül egy bukott dev-teszt a teszt-környezetet hibás verzión hagyná.

> **Lokális futtatás — nem kötelező a konténerizáltság (RM10).** Ezen az úton minden a fejlesztő gépéről indul, tehát a dev-teszt tesztjeinek **nem** kell teljesen konténerizálhatónak lenniük.

### 3/a. Megerősítés — a ciklusvég deployja előtt, a javító hurok köreire is

**Előbb az előfeltétel-ellenőrzés** (csak ha a <field:f_deploy_precheck> ki van töltve): futtasd le a parancsát a megerősítés ELŐTT, és vesd össze az elvárt eredménnyel. Eltérés (nincs belépve, rossz névtér) → **STOP** a kimenettel, a megerősítést nem kéred: a deploy el sem indulhat, a gyors bukás olcsóbb a félbemaradt deploynál. **A dev-teszt kihagyása ilyenkor sem kínálható** — előbb a hozzáférést kell rendbe tenni; a negyedik választás csak sikeres előfeltétel-ellenőrzés után hangzik el.

**A futó verzió és a terv szándéka.** A kérdés előtt futtasd a **<field:f_deploy_running_version>** parancsát (ha ki van töltve), és írd ki a futó verziót. Olvasd ki a terv `<sec:plan_deployment>` alszakaszának **<field:f_self_deploys>** mezőjét. A megerősítés **három választást** ad: telepítés · nem (STOP) · **a deploy kimarad, a dev-teszt a futó példányon fut**. Ha a mező `igen`, a harmadikat ajánld alapértelmezésnek, a kérdés elején a terv sorát szó szerint idézve; mező nélkül a telepítés az ajánlott. A döntés a felhasználóé.

**A negyedik választás — csak környezeti hiba után: a dev-teszt kimarad, a ciklus dev-teszt nélkül olvad be.** A kérdés előtt futtasd:

```bash
python3 <platform-scripts-mappa>/failed-validation.py env-open specs/cycle-NN-<cycle-name> --folder dev-test
```

- **`exit 0`** → a `dev-test/` mappa legutolsó hibaleírása nyitott, és környezeti hibát mond: a negyedik választás elhangzik, a kimenet hibaleírásával és `Kiváltó ok` sorával. Ajánlásod a környezet javítása (a telepítés); a kihagyás a felhasználó döntése, **kötelező okkal**.
- **`exit 1`** → a negyedik választást **nem kínálod**, és ha a felhasználó magától kéri, sem fogadod el: kódhibánál, kimerült huroknál, nem javítható esetben vagy hibaleírás nélkül a dev-teszt nem hagyható ki — ott a mai út marad (a kimenet megnevezi az okot).

Kérdezd meg, és **várj explicit megerősítésre** — a deploy egy közös környezetet ír felül. **Ha a lánc még nem futott** (a `--deploy-state` szerint nincs utolsó sikeres deploy), a kérdés elején mondd ki: *ez a deploy-lánc első futása — a parancsot még senki nem próbálta ki ezen a környezeten, egy bukás nagy valószínűséggel a lánc hibája, nem a cikluséé*:
<!-- INCLUDE:lang/09-merge.md#deploy-megerosites -->

Ha a felhasználó a beolvasztást is jóváhagyta, a 4. lépésben **nem kérdezel újra**; ha csak a deployt, a beolvasztás előtt igen. **A kihagyás ágán ez a rövidítés nem érvényes:** a 4. lépés kérdése mindig elhangzik, a „dev-teszt nélkül” sorral. Nemleges válasznál állj meg: a ciklus ága a léptetett verzióval él, a `main` érintetlen.

### A dev-teszt kihagyása környezeti hiba után

Ha a felhasználó a negyedik választást kéri (és az `env-open` `exit 0`-t adott), kérd az **okot** (kötelező — üres ok nem fogadható el), és várj **kifejezett megerősítésre**. A deploy, a health-check és a dev-teszt nem fut; a `DEPLOY_LAST_SUCCESS` nem íródik; a verzió-léptetés marad (a ciklus a léptetett verzióval olvad be). A sorrend kötött, a commit egy:

1. **A kísérlet blokkja a kihagyással** — a script maga is ellenőrzi az `env-open` feltételt (`exit 2`, ha nem teljesül, vagy üres az ok; a riport nem változik):
   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md \
     --dev-test-attempt specs/cycle-NN-<cycle-name>/test-report/dev-test --user-skip "<az ok>"
   ```
2. **A hibaleírás lezárása** a kihagyással — a lezáró sor: „a dev-teszt a Felhasználó döntésére kimaradt — <ok> — <időpont>”:
   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN-<cycle-name> \
     --folder dev-test --timestamp "<ÉÉÉÉ-HH-NN ÓÓ:PP>" --user-skip "<az ok>"
   ```
3. **A riport-kapu** — ugyanaz a hívás, mint a 3/e-ben; a `<!-- user-skip -->` jelölős blokknál a dev-teszt artefaktumait nem kéri, az okot és a hibaleírás linkjét igen (`exit 1` → a kiírt hiányt pótold).
4. **Commit a ciklus ágára:**
   ```bash
   python3 <platform-scripts-mappa>/secrets-check.py --paths specs/cycle-NN-<cycle-name>/test-report/dev-test
   # gyakorló telepítésben a figyelmeztetés a fájlok elejére (máskor nem ír semmit)
   python3 <platform-scripts-mappa>/training_banner.py specs/cycle-NN-<cycle-name>/test-report/dev-test
   git add specs/cycle-NN-<cycle-name>/test-report/dev-test
   git commit -m "cycle-NN: 09 - dev-teszt kihagyva (<az ok>)"
   ```
5. **A 4. lépés** — a megerősítés kérdése itt **mindig** elhangzik (a 3/a közös jóváhagyása itt nem megerősítés), és kimondja, hogy a ciklus **dev-teszt nélkül** olvad be, idézve az okot és a hibaleírás `Kiváltó ok` sorát; a beolvasztó commit üzenete és a záró üzenet is kimondja.

**Ha a felhasználó a kihagyást választja:** a 3/b deployja kimarad. Előbb nyisd meg a kísérlet blokkját a dev-teszt riportjában (a 3/b első parancsa), utána a kihagyás sora a script írja a blokkba; a `DEPLOY_LAST_SUCCESS` nem íródik (a léptetett verzió nem települt):
```bash
python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md \
  --dev-test-attempt specs/cycle-NN-<cycle-name>/test-report/dev-test
python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md \
  --deploy-skip "<a terv mezője: idézet | a felhasználó döntése>" \
  --deploy-dir specs/cycle-NN-<cycle-name>/test-report/dev-test
```
Utána a 3/c (health-check) és a 3/d (dev-teszt) ugyanúgy fut, a futó példányon; a bukás a javító hurokba megy — a hurok körei a javított kódot a léptetett verzióval telepítik (a kihagyás a hurokra nem vonatkozik), és zöld hurok után a 3/e jön, a `--deploy-success`-szel (a léptetett verzió ekkor már települt). Bukás nélkül a 3/e-ben a `--deploy-success` hívás kimarad. A kihagyott telepítésnél a `before_deploy` és az `after_deploy` nem fut; a zöld hurok utáni `after_deploy` (*A dev-teszt bukása* 5. pontja) igen, mert a hurok telepített.

### 3/b. Deploy

**Előbb a kísérlet blokkja** a dev-teszt riportjában (`test-report/dev-test/dev-test-report.md`) — a script nyitja a `## Kísérlet N` blokkot, és frissíti a fejlécet (a jelenlegi eredmény, a kísérletek száma, az utolsó frissítés); a korábbi kísérlet blokkja nem változik:

```bash
python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md \
  --dev-test-attempt specs/cycle-NN-<cycle-name>/test-report/dev-test
```

**A `before_deploy` pont** — a kísérlet blokkja után, a deploy előtt (`<N>` a most megnyitott `## Kísérlet N` száma):

```bash
python3 <platform-scripts-mappa>/plugin-run.py --point before_deploy --cycle-dir specs/cycle-NN-<cycle-name> --attempt <N>
```

`exit 2` → nincs deploy: megállás (lásd *Plugin-pontok*).

Utána futtasd a **<field:f_deploy_command>** mezőt **szó szerint** (a `{version}` helyére a `VERSION` értéke), a projekt gyökeréből, a kimenetét a bizonyíték mappájába mentve:

```bash
<a build és deploy parancs> > specs/cycle-NN-<cycle-name>/test-report/dev-test/deploy.log 2>&1
```

Közben a blokk végére írd a **deploy-részt** — mit (a ciklus, a commit, a címke), hova (a cél-környezet), melyik paranccsal, mikor, milyen kilépő kóddal, a fő ág-ellenőrzés sorát, és utána a health-check eredményét. A riport többi része gépi: a fejlécet és a blokk címsorát a `--dev-test-attempt`, a **Dev-teszt** szakaszt a 3/d futása, a **Visszaállítás** sorát a `--deploy-failure` írja — ezeket **nem írod kézzel, és nem javítod**:
<!-- INCLUDE:lang/09-merge.md#dev-teszt-riport-sablon -->

Nem nulla kilépő kód → *A dev-teszt bukása* szakasz.

### 3/c. Health-check — amíg nem zöld, a dev-teszt nem indul

Futtasd a **<field:f_deploy_health_check>** parancsot ismételten (néhány másodperces szünetekkel), amíg zöld nem lesz, legfeljebb a **<field:f_deploy_rollout_timeout>** idejéig. Az eredményt (az első zöld válasz ideje, vagy az időkorlát lejárta az utolsó kimenettel) írd a kísérlet-blokk *Health-check* részébe. Ha a <field:f_deploy_health_check> megad **elvárt eredményt**, vesd össze vele a kimenetet. Ha a <field:f_deploy_running_version> ki van töltve, futtasd le, és rögzítsd: a futó verzió egyezik-e a címkével és a `VERSION`-nel (a rossz verzió a dev-teszt bukása előtt kiderül). **Lejárt időkorlát vagy eltérő futó verzió** → *A dev-teszt bukása*.

**Az `after_deploy` pont** — a zöld health-check után, a dev-teszt előtt, a futó példány ellen (például egy `zap` biztonsági szkenner), ugyanazzal a `<N>`-nel:

```bash
python3 <platform-scripts-mappa>/plugin-run.py --point after_deploy --cycle-dir specs/cycle-NN-<cycle-name> --attempt <N>
```

`exit 2` → nincs dev-teszt: megállás (lásd *Plugin-pontok*).

### 3/d. Dev-teszt

**Teljes flow-ban** a plan gépi táblájának `<status:phase_dev_test>` sorai **és** a `conventions.md` projekt-szintű táblájának állandó `<status:phase_dev_test>` készlete futnak, egy körben (a futtató maga fűzi hozzá a projekt-tábla sorait; azonos kategóriánál a ciklus sora nyer):

```bash
python3 <platform-scripts-mappa>/run-tests.py \
  specs/cycle-NN-<cycle-name>/plan.md \
  --round-dir specs/cycle-NN-<cycle-name>/test-report/dev-test \
  --phase <status:phase_dev_test>
```

**Quick-flow ciklusban** a `spec-plan.md` **<field:f_dev_test_categories>** mezőjének kategóriái futnak, a `conventions.md` projekt-szintű táblájából (kategóriánként egy `--only`):

```bash
python3 <platform-scripts-mappa>/run-tests.py --table-source conventions \
  --only <kategória-1> --only <kategória-2> \
  --round-dir specs/cycle-NN_quick-flow_<cycle-name>/test-report/dev-test \
  --phase <status:phase_dev_test>
```

_Ha a mező hiányzik, a dev-teszt nem tudja, mit futtasson: **STOP**, és kérdezd meg a felhasználót, mely kategóriák mérik a telepített rendszert — a válasz a `spec-plan.md` mezőjébe kerül; utána futtasd: `python3 <platform-scripts-mappa>/contract-guard.py specs/cycle-NN_quick-flow_<cycle-name>`, és a kimenet „a dev-teszt kategóriái változtak” sorát írd a kísérlet-blokkba (a terv itt drift nélkül változik, de látszania kell). Ha az értéke kimondottan `<status:dev_test_none>` (indokkal), a dev-teszt bizonyítéka a health-check: futtasd a fenti parancsot `--only` nélkül — a script nem futtat semmit, a **Dev-teszt** szakaszba a mező okával a kihagyás sorát írja (a fejléc `<ui:dtr_skipped>`) —, és folytasd a 3/e lépéssel._

A futás végén a script a kísérlet-blokk **Dev-teszt** szakaszát írja a saját `results.json`-jából (kategóriánként a környezet, a darabszám, a státusz, a bukott tételek, a kilépő kód és a link; `exit 2`/`3`/`4`-nél a kilépő kód és a hiba sora), és a fejlécet `PASS`-ra / `FAIL`-ra állítja. Ha nincs nyitott kísérlet-blokk, `exit 2` — előbb a 3/b első parancsa.

- **`exit 0`** → a dev-teszt zöld, a `results.json` és a riport-artefaktumok a `test-report/dev-test/` mappában.
- **`exit 1`** → bukás → *A dev-teszt bukása* szakasz.
- **`<ui:mk_note_ph1>` sor „nincs mit futtatni"** → sem a plan táblájának, sem a projekt-tábla állandó készletének nincs `<status:phase_dev_test>` sora, miközben a projektben van deploy (ha csak a ciklus saját sora hiányzik, az állandó készlet fut, és ez rendben van). Nézd meg a `plan.md` `<sec:plan_deployment>` alszakaszát: **ha indokkal kimondja** — `**<field:f_dev_test>:** <status:dev_test_none> — <indok>` —, a dev-teszt bizonyítéka a health-check: a **Dev-teszt** szakaszba a script már beírta a kihagyás sorát az indokkal (a fejléc `<ui:dtr_skipped>`) — folytasd a 3/e lépéssel. **Ha hallgat** (se sor, se kimondott `<status:dev_test_none>`, vagy indok nélküli), az a terv tartalmi hiánya: a `plan.md`-t **nem írod**, és nem kérdezed meg a felhasználót, mit írj bele — *A dev-teszt bukása* jön, a hibaleírásban `06` javasolt fázissal (a `06` a saját szabálya szerint `<status:drift_reason_missed>` driftet nyit, a felhasználó jóváhagyásával).
- **`exit 3` `<ui:mk_devtest_local>` sorral** → egy kiválasztott kategória környezete lokális: **a dev-teszt csak a telepített példány elleni tesztet futtathat.** Ez **nem cellahiba** — az alábbi helyben javítás erre a sorra **nem** vonatkozik —, hanem a terv döntése: **STOP** — a teszt-környezetet és a léptetést úgy állítod vissza, mint a *Megállás*-nál (a *Megállás* 1. pontjának `--deploy-failure` hívása, utána a `version-bump.py … --restore`, commit a ciklus ágára), hibaleírás nélkül —, és tedd a felhasználó elé a két utat: (a) a kategória a telepített példány ellen fut (nem lokális `<field:f_environment>`, a parancs célja a cél-host); (b) a kategória kikerül a dev-tesztből — quick-flow ciklusban a `spec-plan.md` **<field:f_dev_test_categories>** mezőjéből, teljes flow-ban a sor `Fázis`-ából. A választás a terv változása, nem mechanikus javítás; a terv a saját útján változik (teljes flow-ban drift a `06`-on át), utána ez a skill újra fut.
- **`exit 3`** (más sorral) → a tábla **cella- vagy helyőrző-hibás** (a szkript kiírja a sort és a mezőt). Ez a terv **mechanikus** hibája, nem kód-bug, és nem visz vissza tervezési fázisba: **helyben javítod**, kérdés nélkül, abban a táblában, amelyből a sor jött (a `plan.md` gépi táblája; quick-flow ciklusban és az állandó készlet sorainál a `conventions.md` projekt-szintű táblája) — csak a hibás cella változik, a sor többi oszlopa nem. Utána `run-tests.py <ugyanaz a tábla> --lint`, és ha a `plan.md`-t javítottad, `python3 <platform-scripts-mappa>/contract-guard.py specs/cycle-NN-<cycle-name>`. Zöld lint és `VERDICT: CLEAN` → a dev-teszt újra fut (a deploy nem ismétlődik, ezért nem új kísérlet: a script ugyanabba a blokkba írja a szakaszt, a hibasor helyére), a javítás a ciklusvég commitjába kerül. Ha a javításhoz a sor más oszlopa is változna, vagy a `contract-guard.py` tartalmi változást jelez → a javítást visszaállítod, és *A dev-teszt bukása* jön (a terv tartalmi hiánya, `06`).
- **`exit 4`** → **környezet-hiba**: egy cella `${…}` változója sehol nincs beállítva — a változót kell beállítani (környezet vagy a projekt `.alespec-secrets/` mappája), nem a tervet —, vagy egy nem-lokálisnak deklarált kategória lokális célra mutat. Ha a parancs célpontja téves, és a már deklarált `<field:f_environment>` javára feloldható, az mechanikus, mint az `exit 3`. Különben *A dev-teszt bukása*, javasolt fázis nélkül.
- **`exit 2`** → nincs gépi tábla: konfigurációs hiány → *A dev-teszt bukása*, javasolt fázis nélkül.

### 3/e. Riport-kapu és lezárás

```bash
python3 <platform-scripts-mappa>/report-gate-check.py \
  conventions.md specs/cycle-NN-<cycle-name> \
  --report-subdir test-report/dev-test
```

A kapu akkor kéri számon a `conventions.md` TR3 táblájának artefaktumait, ha a `**<field:f_report_phases>:**` mező felsorolja a `<status:phase_dev_test>` fázist (különben kihagyja magát) — és csak azokat a sorokat, amelyek `Futtatási kategóriák` oszlopa a dev-tesztben lefutott kategóriát nevez meg (a mappa `results.json`-ja szerint; egy csak távoli kategóriát futtató dev-teszt után a unit- és a lefedettségi sor kihagyva, okkal). Ha a kapu egy riportot hiányol, a sor riport-generáló parancsát futtasd le úgy, hogy a kimenete a `test-report/dev-test/` mappába kerüljön — **másik kör vagy fázis riportját nem másolod át**: az nem a dev-teszt bizonyítéka, és a kapu a bájtra azonos HTML-riportot `MÁSOLAT`-ként elutasítja. Bukás (hiányzó, elavult vagy kimásolt artefaktum) → *A dev-teszt bukása*.

A kapu **összegző sorát szó szerint** a kísérlet-blokk *Riport-kapu* részébe írod (a sablon szerint) — zöld és piros kapunál egyaránt.

Zöld dev-teszt után (ha a deploy nem maradt ki) **a sikeres deploy nyoma** a `.alespec-env/deploy.env`-be kerül (a `conventions.md`-be nem — az ember által szerkesztett szabály, állapotot nem tart), és a ciklus ágán commitolod a bizonyítékkal együtt:

```bash
python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md --deploy-success <X.Y.Z>
python3 <platform-scripts-mappa>/secrets-check.py --paths specs/cycle-NN-<cycle-name>/test-report/dev-test
# gyakorló telepítésben a figyelmeztetés a fájlok elejére (máskor nem ír semmit)
python3 <platform-scripts-mappa>/training_banner.py specs/cycle-NN-<cycle-name>/test-report/dev-test
git add .alespec-env/deploy.env specs/cycle-NN-<cycle-name>/test-report/dev-test
git commit -m "cycle-NN: 09 - dev-teszt zöld, deploy <X.Y.Z>"
```

Egy korábbi, ebből a mappából született hibaleírás lezárul:

```bash
python3 <platform-scripts-mappa>/failed-validation.py close specs/cycle-NN-<cycle-name> \
  --folder dev-test --timestamp "<ÉÉÉÉ-HH-NN ÓÓ:PP>"
```

### A dev-teszt bukása — a javító hurok

A bukás **nem visszanyitás**, hanem a még nyitott ciklus folytatása — és **nem kézi visszaút**: a dev-teszt bukása ugyanazt a javító hurkot indítja, mint a PR köre (`09b`), csak a kör mappája a `test-report/dev-test/`. Ebben a sorrendben:

1. **A bizonyíték marad** (`test-report/dev-test/`: a `dev-test-report.md`, a `deploy.log`, a `results.json`, a tesztriportok) — **ne töröld, ne írd felül**. Egy következő kísérlet (a javító hurok dev deployja, a 09 újrafuttatása) új blokkot nyit; a mostani blokk marad, ahogy van.
2. **Diagnosztika — visszaállítás nélkül** (a futó példány logja és a cél-környezet eseményei egy későbbi telepítés vagy visszaállítás után elvesznek):
   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md \
     --deploy-failure specs/cycle-NN-<cycle-name>/test-report/dev-test --no-rollback
   ```
   A script a **<field:f_deploy_diagnostics>** parancsát futtatja a `diagnostics.log`-ba, a kísérlet-blokkba maga írja a **Visszaállítás** sorát („a visszaállítás a hurok megállásakor fut”), a fejlécet pedig `FAIL`-ra állítja — akkor is, ha a deploy vagy a health-check bukott, és a dev-teszt nem futott. A kimenetét nem másolod át. **A visszaállító parancsot most nem futtatod** (se kézzel, se a scripttel): a javító hurok köre a javított kódot úgyis újra telepíti, a dev-környezet addig a bukott verzión áll — ez szándékos; a visszaállítás a hurok megállásakor fut (*Megállás*, 1. pont).
3. **Környezeti hiba vagy a ciklus hibája?** **Környezeti hiba** — nem kódhiba, a javító hurok nem segít rajta: az előfeltétel-ellenőrzés bukott; a cél-környezet nem érhető el (hozzáférés, hálózat, registry, névtér); a dev-teszt futtatója `exit 4`-et vagy `exit 2`-t adott; vagy ez a deploy-lánc **első futása** (a 3/a szerint), és a deploy vagy a health-check bukott (a lánc hibája, nem a cikluské). Ilyenkor a *Megállás* jön, `<field:f_fv_phase>`: nincs — környezeti hiba; hurok nincs, a számláló nem nő. **Minden más bukás** (a csomag nem indul, a health-check a ciklus kódja miatt piros, a dev-teszt tesztje bukik) a javító hurokba megy.
4. **A javító hurok — a validáló skill a `dev-test/` mappába.** A verzió-léptetés **marad** (a hurok teljes köre a léptetett verzióval próba-telepít). A bukott kísérlet blokkjának utolsó sora a hurok felé mutat (a sablon *Mi következett* sora: `Javító hurok — [validation-report.md](validation-report.md)`). Futtasd a ciklus típusa szerinti validáló skillt — **megállás nélkül**, a platform skill-hívásával; a 3/a megerősítése a hurok köreire is szól, a hurok dev deployjai nem kérdeznek:

   ```
   /as-validate input: @specs/cycle-NN-<cycle-name> kör-mappa: dev-test
   ```

   _(quick-flow ciklusban: `/as-validate-quick-flow input: @specs/cycle-NN_quick-flow_<cycle-name> kör-mappa: dev-test`.)_

   - A skill a saját szabályai szerint fut (a paramétertáblája a `dev-test` mappára): az **első kör a dev-teszt bukásának bizonyítékából indul** (a `test-report/dev-test/` `results.json`-jának bukott tételei, a health-check vagy a deploy hibája a `diagnostics.log`-gal — `DT-NN` tételként a kör megállapításai közé), a javító ágensek javítanak, a teljes kör a tesztek, a statikus réteg (a `validate_scan` pluginjaival) és a review után **próba-telepítést** futtat a léptetett verzióval (ha a projektnek van próba-célja), utána **dev deployt**: a ciklus javított kódját a léptetett verzióval a dev-környezetre telepíti, health-checket és dev-tesztet futtat — `Deploy állapota: ready` mellett mindig, a `## <sec:cv_deploy_conditions>` szakasztól függetlenül —, és minden ilyen telepítés új kísérlet-blokkot nyit a `dev-test-report.md`-ben (az eredmény a mappa gyökerébe is kerül); legfeljebb **három javítási kísérlet egy közös számlálón** (`test-report/dev-test/failure-counter.json`); nem javítható esetben azonnal megáll, és hibaleírást ír a `dev-test/` mappába.
   - **Ha a platformod skillből nem tud skillt indítani** (platform-korlát, nem döntés), állj meg, és a záró üzenet adja a felhasználónak a fenti parancsot; a validálás után futtasd újra ezt a skillt — a 3. lépéstől folytatja (a `dev-test/` utolsó lezárt köre zöld teljes kör → az 5. pont).
   - **A hurok ítélete** gépi:
     ```bash
     python3 <platform-scripts-mappa>/pr-round.py verdict specs/cycle-NN-<cycle-name> --folder dev-test
     ```
     `PASS` → az 5. pont; `exit 1` (elfogyott a három kísérlet) vagy `exit 2` (nem javítható, emberi döntés) → *Megállás*.
5. **Zöld hurok után:** a teljes flow-ban a generált dokumentáció kapuja (a kód változott) — `python3 <platform-scripts-mappa>/ds22-gate-check.py docs-generated/ --marker cycle-NN --spec-file specs/cycle-NN-<cycle-name>/spec.md --plan-file specs/cycle-NN-<cycle-name>/plan.md`; `exit 1` → a generált dokumentációt nem javítod: hibaleírás a `08`-nak (`python3 <platform-scripts-mappa>/pr-round.py describe specs/cycle-NN-<cycle-name> --kind ds22 --folder dev-test --details-file <a kimenet fájlja>`), és *Megállás* — a `08` a lezárt fázis utáni újrafuttatás ágán dolgozza fel. Zöld kapu után **a 3/e lépés** jön — újra-megerősítés és újra-deploy nélkül: a hurok utolsó, zöld köre már a javított kódot telepítette és dev-tesztelte (a `dev-test-report.md` legutolsó kísérlet-blokkja `PASS`, az eredmény a mappa gyökerében). **A 3/e előtt az `after_deploy` pont még egyszer**, a futó, javított példány ellen — a 09 itt nem telepít, ezért a `before_deploy` nem fut: `python3 <platform-scripts-mappa>/plugin-run.py --point after_deploy --cycle-dir specs/cycle-NN-<cycle-name> --attempt <N>`, ahol `<N>` a `dev-test-report.md` legutolsó `## Kísérlet N` száma (a hurok is új blokkot nyit; a `--deploy-skip` ágon ez az első deploy-pont futás); `exit 2` → megállás (lásd *Plugin-pontok*). A 3/e a riport-kapuval, a `DEPLOY_LAST_SUCCESS`-szel (a léptetett verzióval) és a `dev-test/` nyitott hibaleírásainak lezárásával folytat.

### Megállás — a hurok kimerült, nem javítható, vagy környezeti hiba

<!-- INCLUDE-TRAINING:shared/training-stop-accept.md -->

**A gyakorló elfogadás itt (csak gyakorló telepítésben):** a kérdés a 3. pont (a hibaleírás) után jön, a 2. pont előtt. **Igen esetén:** az 1. pont (a teszt-környezet visszaállítása) lefut, mint máskor; a 2. pont (a verzió-léptetés visszaállítása) **kimarad** — a ciklus a léptetett verzióval olvad be; a `DEPLOY_LAST_SUCCESS` nem íródik; a 4. pont commitja a rekorddal együtt; utána a 4. lépés (a beolvasztás) jön, a kérdése a „dev-teszt nélkül (gyakorló elfogadás)” sorral. **Nem esetén** a pontok sorrendben.

1. **A teszt-környezet visszaállítása** — diagnosztika, utána a **<field:f_deploy_rollback_command>** szó szerint, egy hívással (a kísérlet-blokkba a **Visszaállítás** sora, a fejléc `FAIL`):
   ```bash
   python3 <platform-scripts-mappa>/run-tests.py --conventions conventions.md \
     --deploy-failure specs/cycle-NN-<cycle-name>/test-report/dev-test
   ```
   **Ne futtasd kézzel a visszaállító parancsot a script előtt.** `exit 1` → a visszaállítás is bukott: mondd ki **hangsúlyosan** a záró üzenetben, hogy a teszt-környezet a hibás verzión áll.
2. **A verzió-léptetés visszaállítása** — a léptetés commitolva volt (2. lépés), a script a léptetés előtti állapotra állítja vissza a fájlokat a munkafában és az indexben:
   ```bash
   python3 <platform-scripts-mappa>/version-bump.py specs/cycle-NN-<cycle-name> --restore
   ```
3. **A hibaleírás:** ha a validáló skill már megírta (a hurok megállt), az az irányadó — ne írj másodikat. Környezeti hibánál és a hurok előtti megállásnál te írod; a sorszámot ne számold kézzel —
   ```bash
   python3 <platform-scripts-mappa>/failed-validation.py next specs/cycle-NN-<cycle-name> --folder dev-test
   ```
   — és írd meg a kiírt `test-report/dev-test/failed-validation-NN.md`-t ezzel a sablonnal (az **Ellenőrzés** a dev-teszt, a **Bizonyíték** a `test-report/dev-test/` és a `diagnostics.log`; a *Mi bukott* szakasz a dev-teszt riportjának kísérlet-blokkjára hivatkozik — `[dev-test-report.md](dev-test-report.md)`, `Kísérlet N` —, a darabszámot a szövegben nem ismétled meg — ha a <field:f_deploy_diagnostics> nincs megadva, írd ki, hogy az ok a visszaállítás után nem visszakereshető; a *Mit próbált a hurok* szakaszba a deploy és a health-check eredménye, és ha futott, a hurok köreinek összefoglalója; a *Melyik fázisban lehet a hiba*: kódhiba → `06`; a dev-teszt tesztjének vagy a tervnek a tartalmi hiánya → szintén `06`, a `06` a saját szabálya szerint driftet nyit; quick-flow ciklusban a `tasks.md`; környezeti hiba → nincs fázis, a hiba elhárítása után újrapróbálás). **Ha ez volt a lánc első futása**, a leírás a **deploy-lánc** hibáját írja le (a parancs, a csomag eljuttatása, a cél-környezet konfigurációja), nem a ciklusét:
   <!-- INCLUDE:lang/07-validate.md#failed-validation-sablon -->

   A leírás előtt az okot ellenőrzöd (a `Kiváltó ok` és az `Ellenőrzés módja` mező — a diagnosztika `deploy-snapshot.md`-je: mit kapott a telepített példány; kereséssel: olvassa-e a kód a konfiguráció kulcsát), az előzmény oka nem öröklődik; utána a kapu: `python3 <platform-scripts-mappa>/failed-validation.py check specs/cycle-NN-<cycle-name>/test-report/dev-test/failed-validation-NN.md` (`exit 1` → javítsd a hiányzó elemet).
   A bukott kísérlet blokkjának utolsó sora a hibaleírásra mutat (a sablon *Mi következett* sora: `Megállás — [failed-validation-NN.md](failed-validation-NN.md)`).
4. **Commit a ciklus ágára** — a bizonyíték, a visszaállított léptetés, a hibaleírás és a generált `cycle-status.md` együtt; a `main` érintetlen:
   ```bash
   python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name> --write
   python3 <platform-scripts-mappa>/secrets-check.py --paths specs/cycle-NN-<cycle-name>/test-report/dev-test
   # gyakorló telepítésben a figyelmeztetés a fájlok elejére (máskor nem ír semmit)
   python3 <platform-scripts-mappa>/training_banner.py specs/cycle-NN-<cycle-name>/test-report/dev-test specs/cycle-NN-<cycle-name>/cycle-status.md
   git add specs/cycle-NN-<cycle-name>/test-report/dev-test specs/cycle-NN-<cycle-name>/cycle-status.md VERSION <a 2. lépés CHANGED sorainak fájljai>
   git commit -m "cycle-NN: 09 - dev-teszt bukott (failed-validation-NN)"
   ```
5. **Az `after_merge_deploy_test` pont a megállás ágán** — egyszer, a plugin-példányai (értesítés, Jira) a ciklus fájljaiból tudják, mi történt; a `FAIL_*` itt csak figyelmeztet:
   ```bash
   python3 <platform-scripts-mappa>/plugin-run.py --point after_merge_deploy_test --cycle-dir specs/cycle-NN-<cycle-name> --stopped
   ```
   `exit 3` → egy `mcp` / `agent` példány hívása (a kiírt szabály szerint), utána a kiírt `--resume`. Nincs bekötött példány → egy sor mondja ki.
6. **A folytatás a felhasználó szeme elé:** írd ki szó szerint ezt az üzenetet, és állj meg:
   <!-- INCLUDE:lang/09-merge.md#dev-teszt-bukas-uzenet -->

A kézi út (a fogadó fázis a hibaleírással újra lefut, a lánc onnan a szokásos úton tér vissza ide: `07` → `08` → ez a skill, az 1. lépéstől) **csak a megállás után** jön: a léptetés újraszámolódik, a deploy és a dev-teszt újra fut, és zöld dev-teszt után a 3/e lépés lezárja a hibaleírást. Ha a bukás **nem ehhez a ciklushoz tartozik** (másik ciklus regressziója, környezeti hiba), a leírás nem javasol fázist: a döntés emberi (új ciklus indulhat rá, `/as-add-cycles`). Környezeti hibánál a kézi út helyett a kihagyás is lehetséges: a `/as-merge-deploy-test` újrafuttatásakor a 3/a negyedik választása — a hibaleírást ekkor a kihagyás zárja.

---

## 4. Beolvasztás — a conventions.md Merge stratégiája szerint

Csak akkor, ha a dev-teszt **zöld volt** — vagy deploy-szekció híján nem futott, vagy a felhasználó környezeti hiba után kihagyta (*A dev-teszt kihagyása környezeti hiba után*).

Olvasd be a `conventions.md` `## <sec:cv_merge_strategy>` szekcióját, és a **<field:f_provider>** mező alapján járj el. **A beolvasztás módját a <field:f_merge_type> mező dönti el** (`squash` · `merge commit` · `rebase`): a lenti parancsblokkból pontosan az az ág fut, amelyik a mező értéke. **Ha a mező hiányzik, vagy értéke nem e három egyike, a beolvasztás előtt állj meg**, és kérdezd meg a felhasználót, melyik módon olvasszunk be (javasold a mező felvételét a `conventions.md`-be) — csendes alapérték nincs. **A merge előtt KÖTELEZŐ a felhasználói megerősítés** (RD8) — a fő branch-be merge és a branch törlése destruktív, megerősítés nélkül nem hajtható végre. Ha a 3/a lépésben a felhasználó a beolvasztást is jóváhagyta, az a megerősítés — **a kihagyás ágán nem**: ott a lenti kérdés mindig elhangzik, a „dev-teszt nélkül” sorral.

### Megerősítés (kötelező)

Kérdezd meg, és **várj explicit megerősítésre**:
<!-- INCLUDE:lang/09-merge.md#RD8-merge-megerosites -->
> **A válasz végén helyezd el a `test-report/validate/validation-report.md`, az utolsó kör review-ja (`test-report/validate/round-NN/code-review.md`) és — ha volt dev-teszt — a `test-report/dev-test/dev-test-report.md` közvetlen, kattintható linkjét.**

Ne lépj tovább a megerősítés előtt.

### A beolvasztás

Megerősítés után:
```bash
# 0. A munkafa: a léptetés (2. lépés) és a dev-teszt bizonyítéka (3/e) már commitolva. CSAK HA A MUNKAFA
#    NEM TISZTA (például a 3/d helyben javított cellája), egy commit a ciklus ágára — előtte a titok-próba:
python3 <platform-scripts-mappa>/secrets-check.py --paths specs/cycle-NN-<cycle-name>/test-report
git add <a javított fájlok> && git commit -m "cycle-NN: 09 - a ciklusvég javításai"   # csak ha nem tiszta

# 0/b. A roadmap-lezárás és a generált cycle-status — a beolvasztás ELŐTT, a ciklus ágán (a merge így a
#      lezárt roadmapot hozza; a fő ágra nem kerül külön lezáró commit). `roadmap-close.py` exit 1 → STOP:
#      nincs a ciklusnak címsora a roadmapban, ne találgass.
python3 <platform-scripts-mappa>/roadmap-close.py specs/cycle-NN-<cycle-name>
python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name> --write
python3 <platform-scripts-mappa>/secrets-check.py
# gyakorló telepítésben a figyelmeztetés a fájlok elejére (máskor nem ír semmit)
python3 <platform-scripts-mappa>/training_banner.py specs/roadmap.md specs/cycle-NN-<cycle-name>/cycle-status.md
git add specs/roadmap.md specs/cycle-NN-<cycle-name>/cycle-status.md specs/cycle-NN-<cycle-name>/ale-spec.version
git commit -m "cycle-NN: 09 - roadmap lezárás, cycle-status"

# 1. Válts át a fő branch-re (a conventions.md `## <sec:cv_git_conventions>`
#    <field:f_main_branch> mezője, ill. a `## <sec:cv_merge_strategy>` PR target — alapból `main`)
git switch main

# 2–3. Beolvasztás a <field:f_merge_type> szerint — PONTOSAN EGY ág fut. Az üzenet a ciklus címe és
#      a plan célkitűzése (quick-flow ciklusban a spec-plan.md-ből). A dev-teszt kihagyásának ágán egy harmadik
#      bekezdés is kell: -m "Dev-teszt nélkül: <az ok> (kiváltó ok: <a hibaleírás Kiváltó ok sora>)".
#   squash — egy commit a fő branch-en, a ciklus ágának commitjai nélkül:
git merge --squash feature/cycle-NN-<cycle-name>
python3 <platform-scripts-mappa>/secrets-check.py
git commit -m "cycle-NN: 09-merge - <cím>" -m "<cél és megközelítés a plan.md-ből>"
#   merge commit — két szülős merge commit, a ciklus ágának commitjaival:
git merge --no-ff feature/cycle-NN-<cycle-name> -m "cycle-NN: 09-merge - <cím>" -m "<cél és megközelítés a plan.md-ből>"
#   rebase — a ciklus ága a fő branch tetejére (ütközésnél a lenti szabály), utána fast-forward:
git switch feature/cycle-NN-<cycle-name> && git rebase main && git switch main
git merge --ff-only feature/cycle-NN-<cycle-name>

# 4. A lokális ciklus ág törlése — CSAK a zöld dev-teszt UTÁN
git branch -D feature/cycle-NN-<cycle-name>
```

> **🔴 A ciklus ágát a verifikáció mögött töröld.** Az izolált úton a dev-teszt és minden javítása **ugyanazon az ágon** fut — ha a merge után azonnal törölnénk, a bukás bizonyítékának és a javításnak nem maradna járműve. A törlés ezért az utolsó lépés.

> **W3 — ha a ciklus ága még ki van csekkolva egy worktree-ben**, a `git branch -D` megtagadja („used by worktree"). Ilyenkor előbb `git worktree remove <útvonal>` (commitálatlan tartalom esetén előbb commit, `--force` nélkül), és csak utána töröld a branch-et. Elhagyott bejegyzést a `git worktree prune` rendez.

### Merge conflict kezelése

Ha a merge során ütközés (merge conflict) lép fel:

**A roadmap ütközése nem kérdés:** ha az ütköző fájlok között ott a `specs/roadmap.md`, előbb futtasd: `python3 <platform-scripts-mappa>/roadmap-merge.py --file specs/roadmap.md` — a script a git három változatából (közös ős, a ciklus ága, a fő branch) ciklus-szakaszonként fésül össze, és `git add`-olja az eredményt (rebase közben is; ott minden megálló commitnál újra, utána `git rebase --continue`). `exit 0` → a roadmap feloldva; `exit 1` → ugyanazt a szakaszt mindkét oldal érdemben átírta: STOP, a script megnevezi a szakaszt. A többi ütköző fájlra a szabály változatlan.

1. **NE találd ki a feloldást.** Listázd ki az ütköző fájlokat (`git status`).
2. Minden ütköző fájlnál nézd meg mindkét oldalt (a fő branch és a cycle branch verzióját), és a `plan.md` / `spec.md` alapján döntsd el, melyik a helyes — vagy hogy a kettő összefésülése kell-e.
3. Ha a feloldás egyértelmű a ciklus szándéka alapján, oldd fel, futtasd újra a releváns ellenőrzést, majd commitold.
4. **Ha a feloldás nem egyértelmű** (mindkét oldal érdemi, ütköző logikát tartalmaz), STOP — jelezd a felhasználónak az ütköző fájlokat és a két oldalt, és kérj döntést.

---

## 5. Záró üzenet

**Az `after_merge_deploy_test` pont — a beolvasztás után, a záró üzenet előtt:** `python3 <platform-scripts-mappa>/plugin-run.py --point after_merge_deploy_test --cycle-dir specs/cycle-NN-<cycle-name>` — egyszer; a plugin-példányai (például egy `webhook` értesítés, egy `jira` komment) a ciklus fájljaiból tudják, mi történt. A `FAIL_*` itt csak figyelmeztető sor a záró üzenetben (a fázis munkája már megtörtént); `exit 3` → egy `mcp` / `agent` példány hívása, utána a kiírt `--resume`. A pont mappája (`test-report/<…>/plugins/`) elrejti magát a git elől — commit nem kell.

**A ciklust PR nélkül a zöld dev-teszt és a merge zárja** (deploy-szekció nélkül a merge): a roadmap-lezárás és a `cycle-status.md` a beolvasztás előtt, a ciklus ágán már megtörtént (4. lépés, 0/b), a merge a lezárt roadmapot hozta. A `cycle-status.md` **generált fájl, nem kézzel írt**: rendering a bizonyítékból, sosem forrás — kapu soha nem olvassa.

Jelezd a felhasználónak a ciklus lezárását és a következő ciklus indító promptját. **A cikluson kívüli DoD-pontok** (a spec `[cikluson kívül: …]` jelölésű pontjai): sorold fel őket, mindegyiknél azzal, ki ellenőrzi (CI / kiadás / kézzel) — a ciklus nem igazolta őket, ezek a beolvasztás után maradnak nyitva. Ha nincs ilyen pont, ez a sor elmarad. **Hibajavító vagy előrevett ciklusnál** (a név `bugfix` vagy `priority` tagje — `cycle-NN.M_bugfix_…`, a régi `bugfix-for-MM` is, `cycle-NN_priority_…`) a felfüggesztett ciklusra való visszatérést a `phase-close.py` farka adja (a figyelmeztetés, az ág, a fázis, ahol megállt, a fő ágon állva a váltás parancsa, a szinkron parancsa és a várható folytatás) — ne írd át, és ne tegyél mellé saját `git switch` sort. Ha a farok utolsó sora a visszaváltás kérdése, várd meg a választ: igenre, ha a munkafa tiszta (`git status --porcelain` üres), futtasd a `git switch <ág>`-at, és mondd ki, hogy most `/clear`, majd a farok parancsa következik; ha a munkafa nem tiszta, ne válts — mondd meg, mely fájlok nem tiszták. Nemre nem váltasz. Ha a farokban `cd` sor áll (az ág egy másik munkafában van), kérdés nincs: a felhasználó ott, új munkamenetben folytat.

<!-- INCLUDE:lang/09-merge.md#zaro-uzenet -->
