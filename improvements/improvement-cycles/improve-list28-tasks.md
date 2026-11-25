# `improve-list28` — A spec és a plan külső review-ja PR/MR-rel, kérésre: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list28.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list28` (a `main` 748461e-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] A 18-as brainstorm (`brainstorm: 18`) átvéve: a cél, a 14 döntés, a kör-vágás
- [x] A tények újramérve a mai `main`-en (748461e) — a lista 2. és 2/b. szakasza
- [x] A Dokumentáció szakasz grep-méréssel (9.)
- [x] A tesztelés terve és a `--dry-run` kimenete (6.1)
- [x] Ág `improve-list28`, felvételi commit

## B. Specifikáció

- [x] Q1 — kapjon-e a review-út végigfutás-ágat → C: új ág, a kör `type: e2e` (`L28-D15`)
- [x] Q2 — GitLab „Pipelines must succeed” mellett beolvasztható-e a pipeline nélküli review-MR → nem; A: GitLabon a futtató korai kilépése a zöld job, GitHubon szűrő (`L28-D14`)
- [ ] Validálás (`/asdev-validate-improvement improve-list28`)

## C. Végrehajtás

- [ ] P1 — a kivonat-fájl alakja és a fogadó szabálya (`status-keys.json`, sablon, `shared/external-review-input.md`)
- [ ] P2 — `external-review-check.py`, a `gh` / `glab` csonk bővítése, T0-esetek
- [ ] P3 — `phase-commit.py`: az `external-review` sor és a `02` / `03a` / `03b` záró commitjának tiltása
- [ ] P4 — `main-ahead-check.py`: a review terelése a belépőn
- [ ] P5 — `as-external-review-create` (hu / en, leírás, argumentum-minta)
- [ ] P6 — `as-external-review-process` (hu / en, leírás, argumentum-minta)
- [ ] P7 — a fogadó oldal a `02` / `03a` / `03b`-ben
- [ ] P8 — a CI: a GitHub-minták cél-ág szűrése, a futtató korai kilépése (GitLabon ez a zöld job), T1-eset
- [ ] P9 — dokumentáció (9. szakasz), `help.md`, a referencia-jegyzék, a meta-prompt
- [ ] P10 — a végigfutás review-ága (`tests/lib/e2e.py`, válaszlapok, `framework-development.md` 6.6)
- [ ] P11 — a kör keret-tesztje (`--auto --plan`, `type: e2e`) zöld, a 2,00 USD-s kereten belül, a Naplóba írva

## D. Beolvasztás

- [ ] `can-merge` kapu, merge a `main`-be
- [ ] `chore: improvement-status`
- [ ] Release-döntés (új képesség → MINOR; a CI-minta szűrése a meglévő pipeline-ok átírását kéri — a jegyzet „frissítés” szakaszában)
