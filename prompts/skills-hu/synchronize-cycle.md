---
name: as-synchronize-cycle
description: "alespec - segédparancs. Egy ciklus szinkronizálása egy soron kívüli hibajavítás után (L16-D12) — EGY belépő, két ág. A ág: a felfüggesztett ciklusba visszatérve behozza a friss fő branch-et (rebase, ha nincs pusholva; merge, ha PR van rá), törli a felfüggesztés jelölőjét, és az újravalidálásra (05-analyze) adja át a szót. B ág: a be nem dolgozott 'bugfix-XX/' hibajegyekhez megmondja, melyik fázistól kell a ciklust újrajárni. Nem ír felül jóváhagyott artefaktumot, és fázist maga nem futtat."
output:
  - "a ciklus ága a friss fő branch-csel (A ág)"
  - "a specs/cycle-NN-<name>/suspended.md törlése, commitolva (A ág, L16-D31)"
  - "az újrajárandó fázisok listája és az első parancs (B ág)"
next: as-analyze
scripts:
  - "scripts/cycle-status.py — hol tart a ciklus, és melyik hibajegy vár bedolgozásra"
---
# Synchronize cycle — a ciklus szinkronizálása egy soron kívüli hibajavítás után
<!-- INCLUDE:lang/output-language.md#output-language -->

Ez **nem fázis**, hanem segédparancs (L16-D12): **irányít és könyvel**, a fázisokat a felhasználó futtatja. **Egy belépő, két ág** — a helyzetet a lemezről olvasod, nem a beszélgetésből:

| Amit a ciklus mappájában találsz | Ág |
|---|---|
| `suspended.md` (az `as-report-bug` felfüggesztette a ciklust egy külön hibajavító ciklus miatt) | **A** |
| `bugfix-XX/bug-report.md` `<status:bugfix_recorded>` státusszal, és a ciklus már túl van az olvasó fázison | **B** |
| mindkettő | előbb **A**, utána **B** |
| egyik sem | nincs teendő |

<!-- INCLUDE:lang/synchronize-cycle.md#nincs-teendo -->

> **A `context-check` felfüggesztés-szabálya erre a skillre NEM vonatkozik** — a jelölőt épp ez a skill oldja fel.

<!-- INCLUDE:shared/context-check.md -->

---

## Amit NEM csinálsz

- **Nem írsz felül jóváhagyott, commitolt artefaktumot** (L16-D12/1). A `spec.md` → `plan.md` → `tasks.md` újraírása elvesztené a jóváhagyás nyomát, és a `DoD` megírt kód alatt változna meg. Helyette **újravalidálás**: az `05` a friss fő branch-en megmondja, kell-e bármit módosítani — a legtöbb hibajavítás után `PASS`.
- **Nem futtatsz fázist** (L16-D12/2, `PE1`). A fázisok külön skillek, saját belépő kapuval, jóváhagyással és `/clear`-határral. Te megmondod, mi következik, és átadod a szót.
- **Nem keresel bugfix-ágat.** A hibajavító ciklus ága a merge után jellemzően törlődik, és közben több is landolhatott — a referenciapont a **fő branch** (lásd A/2).

<!-- INCLUDE:shared/python-cmd.md -->

---

## A ág — a hibajavító ciklus landolt, visszatérünk a felfüggesztett ciklusba

1. **A ciklus ága.** Ha nem a ciklus ágán állsz, válts rá (`git switch feature/cycle-NN-<cycle-name>`) — tiszta munkafa mellett; commitolatlan munkánál előbb kérdezz.
2. **Mi változott a fő branch-en az elágazás óta** — a referenciapont a `main`, nem a bugfix-ág:
   ```bash
   git fetch origin
   git diff --name-only "$(git merge-base HEAD origin/main)" origin/main
   ```
   _(Remote nélkül `main`; a `main` helyére a `conventions.md` `<field:f_main_branch>` mezője kerül.)_
3. **A friss fő branch behozása — a `BR1` szerint, nem hardkódolt rebase-zel:**
   - az ág **nincs pusholva / nincs rá PR** → `git rebase origin/main`;
   - az ág **pusholva van** → `git merge origin/main` (egy pusholt ág átírása mások munkáját rontaná el).
   Ütközésnél **ne találd ki a feloldást**: listázd az ütköző fájlokat, és nem egyértelmű esetben STOP, a felhasználó dönt.
4. **A jelölő törlése — commitolva** (L16-D31), ettől kezdve a fázis-skillek nem állnak meg:
   ```bash
   git rm specs/cycle-NN-<cycle-name>/suspended.md
   git commit -m "cycle-NN: synchronize-cycle"
   ```
5. **Átadás az újravalidálásnak.** A ciklus terve a régi alapon készült (a `PW2` logikája): a következő lépés **mindig** az `05-analyze`, **függetlenül attól, hol tart a ciklus**. Ha kimaradna, a `09` belépője észreveszi — az `analyze-report.md` `<field:f_validated_base>` mezője régebbi fő branch SHA-t mutat.

<!-- INCLUDE:lang/synchronize-cycle.md#zaro-uzenet-a -->

---

## B ág — a hibajegy a futó ciklusba került, de a ciklus már túl van az olvasó fázison

A tervezésben (`02`–`04`) a `bugfix-XX/` mappa egyszerűen **bemenet**: a soron következő `02` / `03a` a normál menetben olvassa és dolgozza be. A B ág a **felülbírálás** esete — amikor a felhasználó a tervezés után is a futó ciklusba kérte a javítást.

1. **A be nem dolgozott hibajegyek:** minden `specs/cycle-NN-<cycle-name>/bugfix-*/bug-report.md`, amelynek **Státusz** mezője `<status:bugfix_recorded>`.
2. **Hol tart a ciklus:**
   ```bash
   python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name>
   ```
3. **Honnan kell újrajárni:** ha a hibajegy **viselkedést** változtat (új vagy módosított elfogadási feltétel), a `02`-től; ha csak a megvalósítást érinti, a `03a`-tól — és onnan minden fázis a szokásos sorrendben (`03a` → `03b` → `04` → `05` → `06` → …), a szokásos belépő kapukkal és jóváhagyásokkal. A jóváhagyott artefaktumot a fázis **kiegészíti**, nem írja újra — a fázis-skill saját szabályai szerint.
4. **A bedolgozás nyoma:** a hibajegyet olvasó fázis a bedolgozáskor a státuszát `<status:bugfix_incorporated> (cycle-NN, <fázis>)`-ra írja, a saját fázis-záró commitjában. Te a végén csak ellenőrzöd: maradt-e `<status:bugfix_recorded>` hibajegy.

<!-- INCLUDE:lang/synchronize-cycle.md#zaro-uzenet-b -->

> **Fájl-metszet kapu nincs** (L16-D15): az `05` a teljes munkát elvégzi; egy fájl-metszet csak a **kód**-ütközést mérné, a **spec**-ütközést nem.
