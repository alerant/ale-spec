# `list23.6` — a `conventions.md` kötött értékű mezői: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list23.6.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list23.6` (a `main` `8c4cc61`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a `main` frissítve, a sorszám (`next-number --under 23` → `23.6`), az ág (2026-10-15)
- [x] a lista és a `-tasks.md` a `brainstorm: 04` munkafájlból, a tények újramérve (2026-10-15)
- [x] a felvételi commit (`docs: improve-list23.6 — felvétel`)

## B. Specifikáció

- [x] `Q1` — a belépő hatóköre → (a): minden fázis megáll (2026-10-15)
- [x] `Q2` — a CI-gyorsítás helye → a `list23.6` (2026-10-15)
- [x] `Q3` — a roadmap sorszámai → ebben a körben (2026-10-15)
- [x] `Q4` — a `ci_agent` alapértékei → claude sonnet/medium, copilot haiku/high, cursor @inherit (2026-10-15)
- [x] `Q5` — a törölt ciklus → szám nélkül, `DELETED`, „Törölt ciklusok” szakasz (2026-10-15)
- [x] `Q6` — a függő frissítés-javaslat → ebben a körben (2026-10-15)
- [x] `Q7` — a `--create` hibás roadmapon → (b): a `planned_behind`-et maga rendezi (2026-10-15)
- [x] `Q8` — az elvetett ciklus távoli ága → (b): nem foglal számot (2026-10-15)
- [x] `Q9` — a saját olvasójú mezők hibái → (a): csak az ismeretlen literál (2026-10-15)
- [x] `Q10` — a `claude` CI-modell → (a): `claude-sonnet-5-5`, a `_model_values` bővítésével (2026-10-15)
- [x] `Q11` — a záró teszt → (c): T0 + T1 + T1′ + a T2 CI-esetei ágensenként (2026-10-15)
- [x] `Q12` — a négy valódi CI-hívás → (c): kézi próba, `E19` (2026-10-15)
- [x] a validálás (`/asdev-validate-improvement improve-list23.6`; két kör, 23 + 9 lelet, `-validation.md`) (2026-10-15)

## C. Végrehajtás

- [x] `P1` — a közös lista és ellenőrző (`doc_parsers.BOUND_FIELDS`, `bound_field_errors`; a sablon felmérése) — (`E1`)
- [x] `P2` — `conventions-check.py` (`values`, `--json`, `get`) + T0-esetek — (`E1`, `E2`)
- [x] `P3` — a belépő (`main-ahead-check.py` `values_gate`, `--format-only`) + T0-esetek, a `CE-PRE` esete — (`E3`, `E4`)
- [x] `P6a` — a 24 kiinduló állapot gépi átírása és az `after-00` `conventions-check.py` gate-je (közvetlenül a `P3` után) — (`E6`)
- [x] `P4` — a `00` (új lezáró pont, a `frissítés` tétele) és a sablon (csak az érték) — (`E18`)
- [x] `P5` — a CE8 (`get merge-type`, `ce8_stop`, a `CE2` lista) + a csonk `GH_STUB_MERGE_STATE`-je + a CE8-eset — (`E5`)
- [x] `P9` — a két rossz hívás (`round-log.py open`, `run-tests.py --phase`) a pontos helyes paranccsal + T0-esetek — (`E10`)
- [x] `P10` — a CI fő ágense `gemini-3.8-flash-medium` (`models.json`, súgó, pipeline-minta) — (`E11`)
- [x] `P13` — `ci_agent` (modell + effort) a `claude`, `cursor`, `copilot` szakaszban; a telepítő és a `ci-run-skill.sh` átadja + T0 — (`E14`)
- [x] `P11` — `cycle-open.py`: az elkezdett ciklusokból számol, a tervezetteket átszámozza (hivatkozásokkal), `--planned`, a roadmap invariánsa (`--check-roadmap`, `--renumber`, `--drop-planned`) + T0-esetek — (`E12`, `E15`)
- [x] `P14` — a törölt ciklus: `cycle-open.py --abandon`, `phase-commit.py --phase abandon`, a `01` D. módja, `cycle-status.py` + T0 — (`E16`)
- [x] `P12` — a `01` (új / tervezett indítása), a `report-bug` és a quick-flow szövege (a quick-flow ≤ 445 sor) — (`E13`)
- [ ] `P15` — a függő javaslat a lemezen (`.alespec-requests/conventions-pending.md`), a belépő sora, a `context-check` átvállalási tilalma + T0 — (`E17`)
- [ ] `P6b` — a referencia-jegyzék elfogadása — (`E6`)
- [ ] `P7` — a dokumentáció (9. szakasz, mindkét nyelven) és a meta-prompt — (`E8`)
- [ ] `P8` — a próbák: `E7` (a demó-bizonyíték, token nélkül), a záró keret-teszt (T0 + T1 + T1′), a valódi CI-hívás ágensenként (kézi próba) — (`E7`, `E9`, `E19`)

## D. Beolvasztás

- [ ] `can-merge` (a `dev` futás feltételét a Felhasználó oldja fel), merge a `main`-be, `chore: improvement-status`
- [ ] release-döntés (a belépő új megállása a régi, farkos mezőértéken → frissítés kell a meglévő projektekben)
- [ ] **a Felhasználó lépése:** a demó (`alespec-demo`, `feature/cycle-01-health`) `conventions.md:82` javítása (`/as-project-setup frissítés` vagy a javasolt `merge commit` + megjegyzés-sor), push, és a PR #1 köre az új keret-`main`-nel — a CE-PRE zöld, a CE8 beolvaszt; a futásidő a Flash-sel (a CE5 ideje, a lassú válaszok száma) a Naplóba
