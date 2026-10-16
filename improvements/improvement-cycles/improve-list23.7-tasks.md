# `list23.7` — a PR-kör: a CI saját push-a nem indít új kört, és nincs automatikus beolvasztás: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.7.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23.7` (a `main` `fe00c11`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítve, a sorszám (`next-number --under 23` → `23.7`), az ág (2026-10-15)
- [x] a lista és a `-tasks.md` a Felhasználó két kéréséből, a két demó-futás és a kód mérve (2026-10-15)
- [x] a felvételi commit (`docs: improve-list23.7 — felvétel`)

## B. Specifikáció

- [x] `Q1` — a helyi `09b` → (a): marad, csak a CI nem olvaszt be (2026-10-15)
- [x] `Q2` — az `as-merge` a CI-ben → (a): kivesszük (`D7`) (2026-10-15)
- [x] `Q3` — a záró teszt hatóköre → (a): T0 + T1 + T1′ (a Felhasználó állandó szabálya) (2026-10-15)
- [x] a validálás (`/asdev-validate-improvement improve-list23.7`): három kör: 13 + 9 + 7 lelet, átvezetve (2026-10-15)

## C. Végrehajtás

- [x] `P1` — `[skip ci]` minden CI-commiton (a CE4, a `phase-commit.py` `AS_CI_RUN`-nal, a CE6 védőhálója) + T0 — (`E1`)
- [x] `P2` — a CE8 megszűnése (a záró sor, a CE9, a kulcsok, a minta-pipeline-ok) + T0 `no-merge`, a T3 várt állapota — (`E2`)
- [x] `P2b` — a ciklus feloldása beolvasztás után is (`--resolve-cycle`), az üzenet, a minta-pipeline lépésrendje + T0 — (`E2b`)
- [x] `P2c` — a CI nem futtat beolvasztó skillt (`ci-run-skill.sh` az `as-merge` nélkül, a ciklus feloldása előtti ellenőrzés, a `09b` `:42`, a `09a` `:40`, `:123` és a `09-merge.md:115`, a kommentek) + T0 `no-merge-skill` — (`E2c`)
- [x] `P3` — a `09b` duplikációs mondata (`D5`) — (`E3`)
- [x] `P4` — a referencia-jegyzék elfogadása
- [x] `P5` — a dokumentáció (9. szakasz, mindkét nyelven) és a meta-prompt — (`E3b`, `E4`)
- [x] `P6` — a záró keret-teszt (T0 + T1 + T1′) — (`E6`)

## D. Beolvasztás

- [x] `can-merge` (a `dev` futás feltételét a Felhasználó oldja fel), merge a `main`-be, `chore: improvement-status` (2026-10-16)
- [x] release-döntés — nincs kiadás (a Felhasználó, 2026-10-16)
- [ ] **a Felhasználó lépése:** a demó workflow-ja (`ALESPEC_REPO_REF`) az `improve-list23.7` ágra, egy PR-kör — a PR `OPEN` marad zöld pipával, nincs `github-actions[bot]` által indított második futás (`E5`), a „A PR ciklusa” lépés a PR-kör elé kerül, és a `pr-validate/` artefaktum feltöltődik; utána a `36e1d5e` „ideiglenes próba” visszavonása
