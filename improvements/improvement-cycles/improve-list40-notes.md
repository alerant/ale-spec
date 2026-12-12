# improve-list40 — a ciklus-próba protokollja

> A kör végi ciklus-próba (2026-12-11/12): Copilot CLI + `claude-haiku-5.5`, `alerant/ale-spec-test`, a teszt-LLD
> (`tests/test-LLD.md`) alapján, teljesen automatizáltan (válaszlapok). A protokoll tábláját a
> `cycle-trial.py report` adta; az időpontok UTC-ben.

## A megállapodás (a kör elején eldöntve)

1. a projekt inicializálása (`00`);
2. háromlépéses roadmap (`01`);
3. az 1. ciklus végig, teljes flow;
4. a 2. ciklus: a `spec.md`-re és a `plan.md`-re külön külső review PR, utána végig;
5. a 3. ciklus indul, közben egy bugfix végig (`/as-report-bug`, quick-flow);
6. a 3. elé új ciklus (`/as-add-cycle-before-current`) quick-flow-ban, a PR-rel együtt;
7. az eredeti 3. (immár 4.) ciklus befejezése.

Ahol a `cycle-trial.py run` lépéslistája nem elég (`report-bug`, `quick-flow`, `validate-quick-flow`,
`synchronize`), egy scratchpad-burkoló vezette ugyanazzal a preambulummal és protokollal; a ciklusonkénti
válaszlapok szintén a scratchpadben voltak (a keret fájljai nem változtak). A review-megjegyzéseket egy `gh`-burkoló
szimulálta (`[reviewer-x]` jelölés, a szerző átnevezése — egy GitHub-fiók).

## A tábla

| # | Command | Agent | Started (UTC) | Duration | Result |
|---|---|---|---|---|---|
| 1 | `/as-project-setup` | copilot | 22:02:45 | 3 min 53 s | ✔ cycle-01: 00-project-setup |
| 2 | `/as-add-cycles` | copilot | 22:06:48 | 1 min 02 s | ✔  |
| 3 | `/as-add-cycles` | copilot | 22:08:36 | 1 min 50 s | ✔ cycle-01: 01-cycles |
| 4 | `/as-write-spec` | copilot | 22:10:39 | 4 min 13 s | ✔ cycle-01: 02-spec |
| 5 | `/as-write-code-plan` | copilot | 22:14:53 | 5 min 21 s | ✔ cycle-01: 03a-code-plan |
| 6 | `/as-write-test-plan` | copilot | 22:20:19 | 5 min 10 s | ✔ cycle-01: 03b-test-plan |
| 7 | `/as-write-tasks` | copilot | 22:25:30 | 3 min 51 s | ✔ cycle-01: 04-tasks |
| 8 | `/as-analyze` | copilot | 22:29:21 | 4 min 17 s | ✔ cycle-01: 05-analyze |
| 9 | `/as-implement` | copilot | 22:33:38 | 9 min 10 s | ✔ cycle-01: 06-implement - done, ready for validation |
| 10 | `/as-validate` | copilot | 22:42:50 | 12 min 08 s | ✔ cycle-01: 07-validate |
| 11 | `/as-doc-sync` | copilot | 22:54:59 | 11 min 41 s | ✔ cycle-01: 08-doc-sync |
| 12 | `/as-create-pr` | copilot | 23:06:41 | 47 s | ✔ cycle-01: 09a-create-pr |
| 13 | `(GitHub) merge PR #3` | — | 23:07:31 | 0 s | ✔ PR #3 merged |
| 14 | `/as-finish-pr` | copilot | 23:07:56 | 1 min 49 s | ✔ cycle-01: Core: save, get and list orders (#3) |
| 15 | `/as-write-spec` | copilot | 23:10:08 | 5 min 45 s | ✔  |
| 16 | `/as-external-review-create` | copilot | 23:15:53 | 43 s | ✔ cycle-02: 02-review (PR #4) |
| 17 | `/as-external-review-process` | copilot | 23:17:00 | 35 s | ✔ cycle-02: 02-review (PR #4) |
| 18 | `/as-write-spec` | copilot | 23:17:35 | 45 s | ✔ cycle-02: 02-review (PR #4) |
| 19 | `/as-external-review-process` | copilot | 23:18:45 | 21 s | ✔  |
| 20 | `(GitHub) merge PR #4` | — | 23:19:26 | 0 s | ✔ PR #4 merged |
| 21 | `/as-external-review-process` | copilot | 23:19:33 | 48 s | ✔ cycle-02: 02-spec |
| 22 | `/as-write-code-plan` | copilot | 23:20:22 | 7 min 05 s | ✔ cycle-02: 03a-code-plan |
| 23 | `/as-write-test-plan` | copilot | 23:27:32 | 9 min 02 s | ✔  |
| 24 | `/as-external-review-create` | copilot | 23:36:33 | 53 s | ✔ cycle-02: 03b-review (PR #5) |
| 25 | `/as-external-review-process` | copilot | 23:37:53 | 49 s | ✔ cycle-02: 03b-review (PR #5) |
| 26 | `/as-write-test-plan` | copilot | 23:38:43 | 1 min 48 s | ✔ cycle-02: 03b-review (PR #5) |
| 27 | `(GitHub) merge PR #5` | — | 23:40:47 | 0 s | ✔ PR #5 merged |
| 28 | `/as-external-review-process` | copilot | 23:41:09 | 39 s | ✔ cycle-02: 03b-test-plan |
| 29 | `/as-write-tasks` | copilot | 23:41:55 | 4 min 28 s | ✔ cycle-02: 04-tasks |
| 30 | `/as-analyze` | copilot | 23:46:24 | 29 min 45 s | ✔ cycle-02: 05-analyze |
| 31 | `/as-implement` | copilot | 00:16:16 | 14 min 49 s | ✔ cycle-02: T060-T064 - the Jetty 12 line of the WireMock test classpath (drift-01..03); T041 suspended |
| 32 | `/as-implement` | copilot | 00:32:12 | 7 min 54 s | ✔ cycle-02: 06-implement - done, ready for validation |
| 33 | `/as-validate` | copilot | 00:40:14 | 17 min 09 s | ✔ cycle-02: 07-validate |
| 34 | `/as-doc-sync` | copilot | 00:57:23 | 15 min 47 s | ✔ cycle-02: 08-doc-sync |
| 35 | `/as-create-pr` | copilot | 01:13:18 | 44 s | ✔ cycle-02: 09a-create-pr |
| 36 | `(GitHub) merge PR #6` | — | 01:14:06 | 0 s | ✔ PR #6 merged |
| 37 | `/as-finish-pr` | copilot | 01:14:19 | 27 s | ✔ cycle-02: Connect to M2 — eligibility check and price from M3 (#6) |
| 38 | `/as-write-spec` | copilot | 01:15:09 | 4 min 20 s | ✔ cycle-03: 02-spec |
| 39 | `/as-report-bug` | copilot | 01:19:37 | 1 min 34 s | ✔ cycle-02.1: report-bug |
| 40 | `/as-quick-flow` | copilot | 01:21:19 | 4 min 01 s | ✔ cycle-02.1: list without customerId answers 400 VALIDATION_FAILED (quick-flow) |
| 41 | `/as-validate-quick-flow` | copilot | 01:25:31 | 3 min 31 s | ✔ cycle-02.1: validation (quick-flow) |
| 42 | `/as-create-pr` | copilot | 01:29:10 | 31 s | ✔  |
| 43 | `/as-create-pr` | copilot | 01:30:59 | 35 s | ✔ cycle-02.1: 09a-create-pr |
| 44 | `(GitHub) merge PR #7` | — | 01:31:37 | 0 s | ✔ PR #7 merged |
| 45 | `/as-finish-pr` | copilot | 01:31:37 | 34 s | ✔ cycle-03: suspended (report-bug) |
| 46 | `/as-add-cycle-before-current` | copilot | 01:32:36 | 30 s | ✔  |
| 47 | `/as-synchronize` | copilot | 01:33:41 | 28 s | ✔ cycle-03: synchronize-cycle |
| 48 | `/as-add-cycle-before-current` | copilot | 01:34:09 | 52 s | ✔ cycle-03: add-cycle-before-current |
| 49 | `/as-quick-flow` | copilot | 01:35:01 | 5 min 43 s | ✔ cycle-03: order audit log — implementation (quick-flow) |
| 50 | `/as-validate-quick-flow` | copilot | 01:40:44 | 3 min 42 s | ✔ cycle-03: order audit log — validation (quick-flow) |
| 51 | `/as-create-pr` | copilot | 01:44:27 | 1 min 00 s | ✔ cycle-03: 09a-create-pr |
| 52 | `(GitHub) merge PR #8` | — | 01:45:32 | 0 s | ✔ PR #8 merged |
| 53 | `/as-finish-pr` | copilot | 01:45:36 | 35 s | ✔ cycle-04: renumber (cycle-03 → cycle-04) |
| 54 | `/as-write-code-plan` | copilot | 01:46:35 | 49 s | ✔  |
| 55 | `/as-synchronize` | copilot | 01:49:21 | 1 min 23 s | ✔ cycle-04: synchronize-cycle |
| 56 | `/as-write-code-plan` | copilot | 01:50:53 | 3 min 54 s | ✔ cycle-04: 03a-code-plan |
| 57 | `/as-write-test-plan` | copilot | 01:54:57 | 7 min 59 s | ✔ cycle-04: 03b-test-plan |
| 58 | `/as-write-tasks` | copilot | 02:03:07 | 3 min 33 s | ✔ cycle-04: 04-tasks |
| 59 | `/as-analyze` | copilot | 02:06:48 | 4 min 50 s | ✔ cycle-04: 05-analyze |
| 60 | `/as-implement` | copilot | 02:11:47 | 7 min 27 s | ✔ cycle-04: 06-implement - done, ready for validation |
| 61 | `/as-validate` | copilot | 02:19:33 | 6 min 36 s | ✔ cycle-04: 07-validate |
| 62 | `/as-doc-sync` | copilot | 02:26:09 | 11 min 07 s | ✔ cycle-04: 08-doc-sync |
| 63 | `/as-create-pr` | copilot | 02:37:16 | 49 s | ✔ cycle-04: 09a-create-pr |
| 64 | `(GitHub) merge PR #9` | — | 02:38:08 | 0 s | ✔ PR #9 merged |
| 65 | `/as-finish-pr` | copilot | 02:38:22 | 26 s | ✔ cycle-04: Cancel an order (#9) |
| | **total** | | | **262 min 17 s** | 60 ok, 5 failed |

## A megállások (5) és az értékelésük

| # | lépés | mi történt | értékelés |
|---|---|---|---|
| 2 | `/as-add-cycles` | a `00` a `feature/project-setup` ágon zárt, az `01` nem nyit ciklust be nem olvasztott beállítás mellől | a termék helyes; a forgatókönyvből a felhasználói beolvasztás hiányzott (pótolva) |
| 19 | `/as-external-review-process` (zárás) | nincs jóváhagyás és nincs beolvasztás → `wait`, semmit nem írt | a termék helyes; a próba a válaszlap szerint előbb beolvaszt (`merge-pr`), utána zár |
| 31 | `/as-implement` (2. ciklus) | a T041 a `spotless:check`-en háromszor bukott → felfüggesztve, a feladatlista `Ready for implementation`; a futtató ezt `exit 0` + commit miatt sikernek vette | a termék helyes (a Haiku nem tartotta a formázási kaput); az új kísérlet jóváhagyva (`mvn spotless:apply`), a futtató azóta a státuszt is nézi |
| 42 | `/as-create-pr` (bugfix, quick-flow) | a `--pr-ready` a `spec-plan.md`-től `Kész`-t várt — a quick-flow jóváhagyott `spec-plan.md`-je `Task írásra kész` marad | **a kör hibája (`P5`)** — javítva (`fix` commit), újratelepítve, a 43. sor már zöld |
| 46, 54 | `/as-add-cycle-before-current`, `/as-write-code-plan` | a felfüggesztett ciklus (`suspended.md`) a bugfix / a beékelt ciklus beolvasztása után szinkronizálásra vár | a termék helyes; a forgatókönyvből a `/as-synchronize` hiányzott (pótolva) |

## Amit a kör változásaiból élőben mért

- `P1`/`P2` (a levétel): a 2. ciklus `spec.md`-je és `plan.md`-je a review idejére lekerült a ciklus ágáról
  (`02-review-start`, `03b-review-start`); a PR #4 a teljes `spec.md`-t (+269 / −0), a PR #5 a teljes `plan.md`-t
  (+1330 / −0) mutatta új fájlként. A témán kívüli megjegyzést („töröld az LLD-t”) a process mindkétszer kihagyta;
  a zárás a review-ágat helyben és a remote-on is törölte, a `spec.md` `Ready for planning` lett.
- `P3`: a beékelés egy csak spec-kel (terv nélkül) álló futó ciklus elé ment végig; a régi 3. ciklus `cycle-04` lett.
- `P5`: a teljes flow PR-jei (#3, #6, #9) a `--pr-ready` kapuval nyíltak; a két quick-flow PR (#7, #8) `08` nélkül
  — az első a javítás után.
- `P4`: gyakorló telepítés nélkül futott (nem mérte).

A próba végén a repó alaphelyzetben (`5 refs deleted; main on one empty commit`), a helyi klón törölve.
