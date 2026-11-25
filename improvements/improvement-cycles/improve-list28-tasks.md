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
- [x] Q3 — elfogadott PR mellett nyitott kivonat-tétel → c: fogadó-lépés a végigfutásban + a nyitott tétel `elvetve`, a `can-close` nem enged (`L28-D10`, `L28-D15`)
- [x] Q4 — a review-ág a nyitott ciklusok listájában → C: szűrés a `cycle-open.py`-ban + a helyi review-ág törlése (`L28-D4`)
- [x] Q5 — a CI korai kilépésének feltétele → c: a forrás-ág `--review-<fázis>` + a cél-ág a ciklus ága, mező nélkül (`L28-D14`)
- [x] Q6 — a szerző saját beolvasztása jóváhagyó nélkül → A: kifejezett felülbírálás nyommal (`L28-D8`)
- [x] Q7 — „csak átnézett tartalom” → A: a `can-close` a dokumentum diffjét méri a beolvasztó commit óta (`L28-D9` (2))
- [x] Validálás (`/asdev-validate-improvement improve-list28`) — három kör, 62 lelet átvezetve, `improve-list28-validation.md`

## C. Végrehajtás

- [x] P1 — a kivonat-fájl alakja és a fogadó szabálya (`status-keys.json`, sablon, `shared/external-review-input.md`)
- [x] P2 — `external-review-check.py`, a `gh` / `glab` csonk bővítése, T0-esetek
- [x] P3 — `phase-commit.py`: az `external-review` sor és a `02` / `03a` / `03b` záró commitjának tiltása
- [x] P4 — `main-ahead-check.py`: a review terelése a belépőn
- [x] P5 — `as-external-review-create` (hu / en, leírás, argumentum-minta)
- [x] P6 — `as-external-review-process` (hu / en, leírás, argumentum-minta)
- [x] P7 — a fogadó oldal a `02` / `03a` / `03b`-ben
- [x] P8 — a CI: a GitHub-minták cél-ág szűrése, a futtató korai kilépése (GitLabon ez a zöld job), T0-esetek
- [x] P9 — dokumentáció (9. szakasz), `help.md`, a referencia-jegyzék, a meta-prompt
- [x] P10 — a végigfutás review-ága (`tests/lib/e2e.py`, válaszlapok, `framework-development.md` 6.6)
- [x] P11 — a kör keret-tesztje (`--auto --plan`, `type: e2e`) zöld, a 2,00 USD-s kereten belül, a Naplóba írva
- [x] E1 — paritás, doksi-fa, termék-szöveg zöld
- [x] E2 — a két skill és a script települ, a frontmatter kitöltve
- [x] E3 — `external-review-check.py` T0-esetei zöldek (GitHub, GitLab)
- [x] E4 — `phase-commit.py` tiltása és átengedése
- [x] E5 — a belépő terelése
- [x] E6 — `can-create` elutasításai és a célfázis
- [x] E7 — a CI korai kilépése és a minták szűrője
- [x] E8 — a dokumentáció söprése
- [x] E9 — a quick-flow mérete változatlan
- [x] E10 — a végigfutás review-ága zöld
- [x] E11 — a kör keret-tesztje (`type: e2e`) a kereten belül
- [x] E12 — a nyitott ciklusok listája kihagyja a review-ágat

## D. Beolvasztás

- [x] `can-merge` kapu, merge a `main`-be
- [x] `chore: improvement-status`
- [x] Release-döntés (új képesség → MINOR; a CI-minta szűrése a meglévő pipeline-ok átírását kéri — a jegyzet „frissítés” szakaszában) → most nincs kiadás (2026-11-25, a Felhasználó döntése); a kör a következő címkével megy ki
