---
name: as-synchronize
description: "(descriptions.json)"
output:
  - "a ciklus ága a friss fő branch-csel (A és C ág)"
  - "a specs/cycle-NN-<name>/suspended.md törlése, commitolva (A ág)"
  - "az újrajárandó fázisok listája és az első parancs (B ág)"
next: as-analyze
scripts:
  - "scripts/phase-commit.py"
  - "scripts/cycle-status.py — hol tart a ciklus, és melyik hibajegy vár bedolgozásra"
---
# Synchronize — szinkronizálás (a ciklus ága, a felfüggesztés, a hibajavítás)
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->

Ez **nem fázis**, hanem segédparancs: **irányít és könyvel**, a fázisokat a felhasználó futtatja. **Egy belépő, három ág** — a helyzetet a lemezről és a gitből olvasod, nem a beszélgetésből:

| Amit találsz | Ág |
|---|---|
| `suspended.md` a ciklus mappájában (az `as-report-bug` egy külön hibajavító, vagy az `as-add-cycle-before-current` egy előrevett ciklus miatt felfüggesztette a ciklust) | **A** |
| `bugfix-XX/bug-report.md` `<status:bugfix_recorded>` státusszal, és a ciklus már túl van az olvasó fázison | **B** |
| jelölő nincs, de a fő branch előrébb jár: a ciklus ágának elágazása óta új commit került rá (lásd lent, *A fő branch előrébb jár-e*) | **C** |
| `suspended.md` és hibajegy | előbb **A**, utána **B** |
| hibajegy, és a fő branch előrébb jár | előbb **C**, utána **B** — a hibajegy már a friss alapon kerül a tervbe |
| egyik sem | nincs teendő |

<!-- INCLUDE:lang/synchronize-cycle.md#nincs-teendo -->

> **A `context-check` felfüggesztés-szabálya erre a skillre NEM vonatkozik** — a jelölőt épp ez a skill oldja fel. A formátum-jelölő és a kötött értékű mezők kapuja sem állítja meg: a fő ág frissített `conventions.md`-jét épp a behozás hozza át; ha utána is régi, a következő fázis belépője kéri a `/as-project-setup frissítés`-t — a ciklus ágán ne futtasd előtte.

<!-- INCLUDE:shared/context-check.md -->

**A fő branch előrébb jár-e** (csak VCS esetén; No-VCS projektben a C ág nem létezik):

```bash
git fetch origin
git log --oneline HEAD..origin/main
git log --oneline HEAD..main
```

_Remote nélkül csak a második sor, `git fetch` nélkül; a `main` helyére a `conventions.md` `<field:f_main_branch>` mezője kerül. Bármelyik nem üres kimenet → a fő branch előrébb jár — a helyi fő ág is számít: egy másik ciklus PR nélkül beolvadhatott, és még nincs push-olva._

**A behozás célja** (a lenti lépésekben `<cél>`):
- remote nélkül a helyi `main`;
- a helyi `main`, ha az `origin/main` az őse (`git merge-base --is-ancestor origin/main main` → `exit 0`): a helyi jár előrébb;
- az `origin/main`, ha a helyi `main` az ő őse (`git merge-base --is-ancestor main origin/main` → `exit 0`);
- ha egyik sem őse a másiknak, a kettő elágazott: **STOP** — előbb a fő ágat kell rendbe tenni, és utána futtasd újra ezt a skillt:
  ```bash
  git switch main && python3 <platform-scripts-mappa>/git-preflight.py --pull
  ```

---

## Amit NEM csinálsz

- **Nem írsz felül jóváhagyott, commitolt artefaktumot.** A `spec.md` → `plan.md` → `tasks.md` újraírása elvesztené a jóváhagyás nyomát, és a `DoD` megírt kód alatt változna meg. Helyette a ciklus a friss alapon megy tovább: ha már túl van az elemzésen, az `05` a friss fő branch-en megmondja, kell-e bármit módosítani — a legtöbb esetben `PASS`.
- **Nem futtatsz fázist** (`PE1`). A fázisok külön skillek, saját belépő kapuval, jóváhagyással és `/clear`-határral. Te megmondod, mi következik, és átadod a szót.
- **Nem keresel bugfix-ágat.** A hibajavító ciklus ága a merge után jellemzően törlődik, és közben több is landolhatott — a referenciapont a **fő branch** (lásd A/2).

<!-- INCLUDE:shared/python-cmd.md -->

---

## A ág — a felfüggesztést okozó ciklus landolt, visszatérünk a felfüggesztett ciklusba

0. **Landolt-e valóban a felfüggesztést okozó (hibajavító vagy előrevett) ciklus** — gépi ellenőrzés, a jelölő törlése előtt:
   ```bash
   python3 <platform-scripts-mappa>/main-ahead-check.py --suspension specs/cycle-NN-<cycle-name>
   ```
   A script a `suspended.md`-ből kiolvassa a felfüggesztést okozó ciklust (a `<field:f_bugfix_cycle>` vagy a `<field:f_priority_cycle>` mezőből), és a fő branch `specs/roadmap.md`-jében megnézi, lezárt-e (`✅` — a `09b` írja a beolvasztás előtt). `exit 0` → tovább; `exit 1` → **STOP**: a hibajavító ciklus még nincs a fő branch-en, a felfüggesztett ciklus nélküle folytatódna — mondd ki, és add meg a hibajavító ciklus következő parancsát (`/as-cycle-status`); `exit 3` → a script nem tudta eldönteni (nincs ciklusnév a jelölőben, nincs roadmap) — kérdezd meg a felhasználót, beolvadt-e már.
1. **A ciklus ága.** Ha nem a ciklus ágán állsz, válts rá: `git switch <a ciklus ága>` — a név a `conventions.md` `## <sec:cv_git_conventions>` szekciójának `<field:f_branch_naming>` mezője szerint (a hibajavító ciklus hibajegyének `<field:f_suspended_cycle>` mezője is megnevezi). Csak tiszta munkafa mellett válts; commitolatlan munkánál előbb kérdezz.
2. **Mi változott a fő branch-en az elágazás óta** — a referenciapont a `main`, nem a bugfix-ág:
   ```bash
   git fetch origin
   git diff --name-only "$(git merge-base HEAD <cél>)" <cél>
   ```
   _(A `<cél>` a fenti *A behozás célja* szerint: `main` vagy `origin/main`; a `main` helyére a `conventions.md` `<field:f_main_branch>` mezője kerül.)_
3. **A friss fő branch behozása — a push-állapot szerint, nem hardkódolt rebase-zel:**
   - az ág **nincs pusholva, és nincs rá PR** (`git ls-remote --heads origin <a ciklus ága>` üres — **és `origin` nélkül is**: a remote nélküli ág nincs pusholva) → `git rebase <cél>`;
   - az ág **pusholva van, vagy PR van rá** → `git merge <cél>` (egy pusholt ág átírása mások munkáját rontaná el).
   **A roadmap ütközése nem kérdés:** ha az ütköző fájlok között ott a `specs/roadmap.md`, előbb futtasd: `python3 <platform-scripts-mappa>/roadmap-merge.py --file specs/roadmap.md` — a script a git három változatából (közös ős, a ciklus ága, a fő branch) ciklus-szakaszonként fésül össze, és `git add`-olja az eredményt (rebase közben is; ott minden megálló commitnál újra, utána `git rebase --continue`). `exit 0` → a roadmap feloldva; `exit 1` → ugyanazt a szakaszt mindkét oldal érdemben átírta: STOP, a script megnevezi a szakaszt. A többi ütköző fájlra a szabály változatlan.
   A többi ütközésnél **ne találd ki a feloldást**: listázd az ütköző fájlokat, és nem egyértelmű esetben STOP, a felhasználó dönt.
4. **A jelölő törlése — commitolva**, ettől kezdve a fázis-skillek nem állnak meg: <!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->
   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase synchronize-cycle --cycle specs/cycle-NN-<cycle-name> --no-close
   ```
   A script törli a `suspended.md`-t, és commitolja (`cycle-NN: synchronize-cycle`); a záró üzenetet az 5. pont adja. `exit 1` → commit nélkül állt meg: a kimenet teendőjét hajtsd végre (egy idegen, nem követett `specs/` útnál törlés; `--keep <út>` csak a felhasználó jóváhagyásával), és hívd újra.
5. **Átadás** — a lenti *Átadás a ciklus helyzete szerint* szakasz szerint.

<!-- INCLUDE:lang/synchronize-cycle.md#zaro-uzenet-a -->

---

## C ág — a fő branch előrébb jár, felfüggesztés nélkül

Akkor fut, ha a ciklus nincs felfüggesztve, de a fő branch-re az elágazás óta új commit került (egy másik ciklus beolvadt, egy kolléga javítást vitt be). Ezt a fázis-skillek belépő ellenőrzése jelzi, és ide küld; a felhasználó közvetlenül is hívhatja.

1. **A ciklus ága** — mint az A/1.
2. **Mi változott a fő branch-en** — mint az A/2.
3. **A friss fő branch behozása** — mint az A/3: nincs pusholva és nincs rá PR → `rebase`; pusholva van vagy PR van rá → `merge`; a roadmap ütközését a `roadmap-merge.py` oldja fel, minden más ütközésnél STOP, a felhasználó dönt.
4. **Jelölő nincs, nincs mit törölni.** A `rebase` vagy a `merge` maga a nyom; külön commit nem kell.
5. **Átadás** — a lenti *Átadás a ciklus helyzete szerint* szakasz szerint.

<!-- INCLUDE:lang/synchronize-cycle.md#zaro-uzenet-c -->

---

## Átadás a ciklus helyzete szerint (A és C ág)

A ciklus eddigi munkája a régi alapon készült. Hogy mi jön, az attól függ, hol tart — olvasd ki a bizonyítékból:

```bash
python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name>
```

| A ciklus helyzete | A következő lépés |
|---|---|
| **túl van a validáláson** (a `test-report/validate/` utolsó lezárt köre zöld teljes kör — a `07` lezárva; teljes flow-ban és quick-flow-ban is) | a **validálás** (`/as-validate`, quick-flow ciklusban `/as-validate-quick-flow`): a behozott kód változását a validálás méri, az újraelemzés (`/as-analyze`) elmarad. A teljes flow-ban utána `/as-doc-sync`, majd a ciklusvég. A PR nélküli ciklusvég (`/as-merge-deploy-test`) ugyanezt kéri: a fő ág-ellenőrzése (`pr-round.py fresh`) csak a mai fő ágon zölden validált ciklust enged tovább. |
| **túl van az elemzésen** (van `analyze/analyze-report.md`, `PASS`-szal) | az **`05-analyze`** (`/as-analyze`): a terv a régi alapon ment át, az újraelemzés a friss alapon nézi meg. `PASS` után a ciklus ott folytatódik, ahol állt. Ha kimaradna, a `06` észreveszi (az `analyze-report.md` `<field:f_analyzed_state>` mezője régebbi fő branch SHA-t mutat), a PR nélküli ciklusvég pedig a saját fő ág-ellenőrzésével (`pr-round.py fresh`) megáll. |
| **még a tervezésben tart** (`02`–`04`, elemzés még nem volt) | a **soron következő tervezési fázis**, a szokásos paranccsal — az elemzés úgyis a friss alapon fut majd. |
| **quick-flow ciklus** (a mappa neve `cycle-NN_quick-flow_…`, nincs `plan.md`) | a **quick-flow folytatása** ott, ahol tartott (`/as-quick-flow input: @specs/<a ciklus mappája>`) — a záró ellenőrzései úgyis a friss alapon futnak. |

---

## B ág — a hibajegy a futó ciklusba került, de a ciklus már túl van az olvasó fázison

A tervezésben (`02`–`04`) a `bugfix-XX/` mappa egyszerűen **bemenet**: a soron következő `02` / `03a` a normál menetben olvassa és dolgozza be. Az olvasó fázis **lezárt**, ha a dokumentuma már nem piszkozat (`02`: a `spec.md` nem `<status:draft>`; `03a`: a `plan.md` túl van a kód-felén). A B ág a **felülbírálás** esete — amikor a hibajegyet olvasó fázis a dokumentumát már lezárta, vagy a felhasználó a tervezés után is a futó ciklusba kérte a javítást.

1. **A be nem dolgozott hibajegyek:** minden `specs/cycle-NN-<cycle-name>/bugfix-*/bug-report.md`, amelynek **<field:f_status>** mezője `<status:bugfix_recorded>`.
2. **Hol tart a ciklus:**
   ```bash
   python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name>
   ```
3. **Honnan kell újrajárni:** ha a hibajegy **viselkedést** változtat (új vagy módosított elfogadási feltétel), a `02`-től; ha csak a megvalósítást érinti, a `03a`-tól — és onnan minden fázis a szokásos sorrendben (`03a` → `03b` → `04` → `05` → `06` → …), a szokásos belépő kapukkal és jóváhagyásokkal. **A kész dokumentumú fázis újranyitja a sajátját:** a fázis-skillek közös szabálya szerint a `<status:bugfix_recorded>` hibajegy újranyitási ok, a fázis bedolgozza, és a szokásos jóváhagyással, záró committal lezárja; a következő fázis azért nyit újra, mert az előtte álló dokumentum az ő lezárása után újra lezárult. A fázis a jóváhagyott artefaktumot **kiegészíti**, nem írja újra.
4. **A bedolgozás nyoma:** a hibajegyet olvasó fázis a bedolgozáskor a státuszát `<status:bugfix_incorporated> (cycle-NN, <fázis>)`-ra írja, a saját fázis-záró commitjában. Te a végén csak ellenőrzöd: maradt-e `<status:bugfix_recorded>` hibajegy.

<!-- INCLUDE:lang/synchronize-cycle.md#zaro-uzenet-b -->

> **Fájl-metszet kapu nincs:** az `05` a teljes munkát elvégzi; egy fájl-metszet csak a **kód**-ütközést mérné, a **spec**-ütközést nem.
