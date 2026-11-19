# `list26` — GitLab a GitHub mellett, a szolgáltató kiválasztása a telepítéskor: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list26.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list26` (a `main` `7fbec5c`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítése, sorszám (`next-number` → 26), ág `improve-list26`
- [x] a brainstorm (`improvements/brainstorm/14-gitlab-azure-szolgaltato-valasztas.md`) tényei újramérve a `main` `7fbec5c`-n
- [x] a lista és a `-tasks.md`, a Dokumentáció (9.) és a Tesztelés (6.1) szakasszal
- [x] felvételi commit (`docs: improve-list26 — felvétel`)

## B. Specifikáció

- [x] `Q1` — a kapcsoló nélküli telepítés és az újratelepítés szolgáltatója (2026-11-19: (a), nincs érték, a 00 kérdez — `L26-D1`, `D2`, `D4`)
- [x] `Q2` — a kör teszt-típusa (2026-11-19: (b), `type: e2e` a meglévő ágakkal — `L26-D10`, `D11`, 6.1)
- [x] `Q3` — az izolált út elfogadása valódi GitLabon (2026-11-19: (a), E8 is — `L26-D13`)
- [ ] validálás (`/asdev-validate-improvement improve-list26`)

## C. Végrehajtás

- [ ] P1 — telepítő: menü (2/c), `--git-provider`, a `centralized` kereszt-hibája, `git_provider` a nyilvántartásban, `CI_PROVIDER` a `.ci/`-ben; T1 + T1′ + T0 esetek; `--level 0 --accept`
- [ ] P2 — 00: a szolgáltató a telepítésből, a `frissítés` ága, a kereszt-ellenőrzés (hu + en)
- [ ] P3 — izolált út: `09a` (`glab auth status`, `glab mr create … --yes`), `09b` (`detailed_merge_status`, `glab mr merge`), `lang/*/09-merge.md#glab-belepes`
- [ ] P4 — `tests/tools/glab` csonk
- [ ] P5 — CI-scriptek GitLab-ága, `ui` kulcsok, T0 `gitlab-*` esetek, a GitHub-összevető eset, T1-070 + pár
- [ ] P6 — GitLab pipeline-minta, dokumentáció (9. szakasz), `framework-development.md`, meta-prompt
- [ ] E1 — GitHub-regresszió
- [ ] E2 — a telepítő
- [ ] E3 — a `.ci/` bedrótozás
- [ ] E4 — a 00
- [ ] E5 — a `glab`-csonk és a GitLab-ágak
- [ ] E6 — kapuk és söprés
- [ ] E7 — valódi GitLab, `--local` (a Felhasználó)
- [ ] E8 — valódi GitLab, izolált út (a Felhasználó)
- [ ] E9 — valódi GitLab pipeline (a Felhasználó)
- [ ] E10 — a kör tesztje (`--auto --plan`)

## D. Beolvasztás

- [ ] `can-merge` kapu, merge a `main`-be
- [ ] `chore: improvement-status` a `main`-en
- [ ] release-döntés
