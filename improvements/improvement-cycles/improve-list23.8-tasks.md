# `list23.8` — a PR megnyitása: egyetlen CI-futás, és centralizált úton nincs helyi `/as-merge`: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.8.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23.8` (a `main` `4b5f9bb`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítve, a sorszám (`next-number --under 23` → `23.8`), az ág (2026-10-16)
- [x] a lista és a `-tasks.md` a két demó-futásból, a `09a` és a `cycle-status.py` mérésével (2026-10-16)
- [x] a felvételi commit (`docs: improve-list23.8 — felvétel`), benne a Felhasználó `improvements/jegyzet.md`-je

## B. Specifikáció

- [x] `Q1` — a javítás iránya → (a): a commit a PR-nyitás elé (2026-10-16)
- [x] a döntések, a csomagok, a próbák, a tesztelés és a dokumentáció kitöltése (2026-10-16)
- [x] bővítés: az issue #10 (`D4`, `D5`, `P1b`, `E1b`), a fejléc `Forrás:` sora (2026-10-16)
- [ ] az issue #10 `in-progress` címkéje és „felvéve” kommentje (kifelé ható lépés, megerősítés után)
- [x] `Q2` — a záró teszt hatóköre → (a): a token nélküli T0 + T1 + T1′ (a Felhasználó állandó szabálya) (2026-10-16)
- [x] a validálás (`/asdev-validate-improvement improve-list23.8`): 10 lelet, 9 javítva, 1 → `Q2` (2026-10-16)

## C. Végrehajtás

- [x] `P1` — a `09a` sorrendje (a ciklus-státusz commitja a push előtt, egy push, a PR után nincs commit) + `T0/static/pr-open-single-push` — (`E1`)
- [x] `P1b` — az issue #10: a `phase-close.py` `09a` ága az `SDD mode` szerint, a `09a` mondata + T0 `phase-close/09a-sdd-mode` — (`E1b`)
- [x] `P3` — a dokumentáció (9. szakasz, mindkét nyelven) és a meta-prompt — (`E2`)
- [x] `P2` — a referencia-jegyzék elfogadása
- [x] `P4` — a záró keret-teszt (T0 + T1 + T1′) — (`E4`)

## D. Beolvasztás

- [x] `can-merge`, merge a `main`-be, `chore: improvement-status`; az issue #10 lezárása (`completed`, komment a merge-SHA-val) — a `can-merge` `--auto` feltételét a Felhasználó oldotta fel (2026-10-19)
- [x] release-döntés — nincs kiadás (a Felhasználó, 2026-10-19)
- [ ] **a Felhasználó lépése:** a demó workflow-ja (`ALESPEC_REPO_REF: main`, „A PR ciklusa” a kör elé) és a helyi újratelepítés; egy PR-nyitás egyetlen futással, a záró üzenet végén `/clear` és `/as-merge` nélkül — (`E3`)
