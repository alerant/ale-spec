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
- [x] `Q4` — (validálás, 2. lelet) az Enter a szolgáltató-menüben (2026-11-19: (a), nincs döntés, a 00 kérdez — `L26-D1`, `D10`, `D11`)
- [x] `Q5` — (validálás, 14. lelet) kapcsoló nélküli újratelepítés (2026-11-19: (b), öröklődik — `L26-D1`, `D2`, `D10`)
- [x] `Q6` — (validálás 2. kör, 1. lelet) az örökölt érték a shellben (2026-11-19: (b), `--print-git-provider` a menü előtt — `L26-D1`–`D3`, `D10`)
- [x] `Q7` — (validálás 2. kör, 7. lelet) visszalépés a „nincs döntés”-re (2026-11-19: (a), nincs — `L26-D1`, 9.)
- [x] `Q8` — (validálás 3. kör, 1. lelet) a szolgáltató platformonként rögzített, a `.ci/` közös (2026-11-19: (a), minden nyilvántartásba — `L26-D2`, `D10`)
- [x] `Q9` — (validálás 4. kör, 1. lelet) a közös `.ci/` izolált telepítésnél (2026-11-19: (b), eltérésnél `exit 2` — `L26-D2`, `D10`)
- [x] `Q10` — (validálás 5. kör, 4. lelet) a `Q9` interaktív útja (2026-11-19: (a), azonnali ellenőrzés, `exit 2` — `L26-D2`, `D10`)
- [x] validálás (`/asdev-validate-improvement improve-list26`; hat kör, 39 lelet: 32 javítva, 7 → `Q4`–`Q10`; a 6. kör 0 lelet)

## C. Végrehajtás

- [x] P1 — telepítő: menü (2/c, Enter = nincs döntés), `--git-provider`, a `centralized` kereszt-hibája és az izolált `.ci/`-őr (`Q9`, `Q10`), `git_provider` a nyilvántartásban (feltételes kulcs), az öröklés és a `--print-git-provider` mód, `CI_PROVIDER` (`__BS_`) a `.ci/`-ben; T1 + T1′ esetek; a meglévő interaktív esetek `''` bemenete; `--level 0 --accept`
- [x] P2 — 00: a szolgáltató a telepítésből, a `frissítés` ága, a kereszt-ellenőrzés (hu + en)
- [x] P3 — izolált út: `09a` (`glab auth status`, `glab mr create … --yes`), `09b` (`detailed_merge_status`, `glab mr merge`), `lang/*/09-merge.md#glab-belepes`
- [x] P4 — `tests/tools/glab` csonk
- [x] P5 — CI-scriptek GitLab-ága (a `--local` szolgáltató-szabálya is), `ui` kulcsok, T0 `gitlab-*` és `local-provider` esetek, a GitHub-összevető eset, T1-070 + pár
- [x] P6 — GitLab pipeline-minta, dokumentáció (9. szakasz), `framework-development.md`, meta-prompt
- [x] E1 — GitHub-regresszió
- [x] E2 — a telepítő
- [x] E3 — a `.ci/` bedrótozás
- [x] E4 — a 00
- [x] E5 — a `glab`-csonk és a GitLab-ágak
- [x] E6 — kapuk és söprés
- [x] E7 — valódi GitLab, `--local` (a Felhasználó)
- [x] E8 — valódi GitLab, izolált út (a Felhasználó)
- [x] E9 — valódi GitLab pipeline (a Felhasználó)
- [x] E10 — a kör tesztje (`--auto --plan`)

## D. Beolvasztás

- [x] `can-merge` kapu, merge a `main`-be (PR #18, `5c61ab0`)
- [x] `chore: improvement-status` a `main`-en (követő PR, `chore/list26-status`)
- [x] release-döntés (2026-11-20: most nincs kiadás — a `v3.2.0` óta kiadatlan: `list25`, `bugfix-e2e-haiku-flaky`, `list26`; ajánlás volt: `v3.3.0`)
