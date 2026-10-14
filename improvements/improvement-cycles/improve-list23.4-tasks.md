# `list23.4` — A `list23.3` lezárása: dokumentáció, mechanikus próbák, formátum-kapu, az `agy` telepítőjének zaja, a dev-teszt riport-kapuja: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.4.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23.4` (a `main` `dd39e51`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a kör felvéve (2026-10-14) a Felhasználó kérésére; a sorszám `23.4` a Felhasználó döntése
- [x] mérve: a doksi lábnyoma (2.1), az `agy` telepítőjének sorai (2.3), a demo futásának megállása (2.4)
- [x] bővítés: az issue #8 (a dev-teszt riport-kapuja) felvéve, a mai `main`-en mérve (2.5)
- [x] az issue #8 címkéi (`alespec-issue`, `project:FLOWX-JAVA`, `phase:as-09-merge-deploy-test`, `platform:claude`, `in-progress`; a `reported` nem volt rajta) és a „felvéve” komment — a Felhasználó megerősítésével (2026-10-14)

## B. Specifikáció

- [x] Q1 — a `CE-PRE` nézi a formátum-jelölőt (`L23.4-D5`)
- [x] Q2 — a riport-tábla sorai futtatási kategóriákhoz kötve (`L23.4-D7`–`D12`)
- [x] bővítés: a `gh` belépés próbája a PR előtt (`L23.4-D13`, a Felhasználó döntése)
- [x] bővítés: az `SDD mode` a `.ci/` mappából (`L23.4-D14`, a Felhasználó döntése)
- [x] bővítés: a három CI-script paraméter-referenciája és folyamatábrája (`L23.4-D15`)
- [x] bővítés: a CI-minták helye, `examples/CI-integration/` (`L23.4-D16`)
- [x] bővítés: a javított issue-k a kiadási jegyzetben (`L23.4-D17`)
- [x] Q3 — a `CE-PRE` a `main-ahead-check.py --format-only`-val (`L23.4-D5`, a validálás lelete)
- [x] Q4 — a `MÁSOLAT` csak HTML-es artefaktumnál (`L23.4-D9`, a validálás lelete)
- [x] Q5 — marad a `--format-only`, önálló módként (`L23.4-D5`, a validálás 2. körének lelete)
- [x] Q6 — a `CE-PRE` CI-re szabott szövege, `mac_old_format_ci` (`L23.4-D5`, a validálás 2. körének lelete)
- [x] validálás (2026-10-14, három kör, 36 lelet átvezetve; `improve-list23.4-validation.md`)

## C. Végrehajtás

- [x] P1 — dokumentáció (a `list23.3` 9. szakasza) és a meta-prompt (E1, E2, E16)
- [x] P2 — a CI-minták az `examples/CI-integration/` alá (az `antigravity`-minta a demóból, README-k), utána az `agy` telepítője csendben, bukáskor beszél (E3, E14)
- [x] P3 — a CI-belépő formátum-kapuja (E4)
- [x] P4 — a riport-kapu a futtatási kategóriákhoz kötve, `MÁSOLAT`-próba, jelölő `4`, a `09` bizonyíték-sora, a 24 bundle átírása (E7–E10)
- [x] P5 — az `as-create-pr` előfeltétele a `gh` belépés (E11)
- [x] P6 — az `SDD mode` a `.ci/` mappából (E12)
- [x] P7 — a három CI-script (`ci-run-review-merge.sh`, `ci-run-skill.sh`, `ci-status.sh`) paraméter-referenciája és részletes folyamatábrája a doksiban (E13)
- [x] P8 — a kiadási jegyzet „Javított issue-k” szakasza (`release-issues`, `asdev-merge-and-release`) (E15)
- [x] P9 — a mechanikus próbák: referencia-jegyzék, kiinduló állapotok, quick-flow mérete (E5)
- [x] a záró keret-teszt token nélkül (T0 + T1 + T1′), zöld (E6)

## D. Beolvasztás

- [x] merge a `main`-be, `chore: improvement-status`
- [x] az issue #8 zárása (`completed`, a merge-SHA-val; az `in-progress` le)
- [x] release-döntés — nincs kiadás (a Felhasználó, 2026-10-14); a `main` push-olva, az issue #8 lezárva (`completed`, a `65310aa`-val)
