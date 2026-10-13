# `list-speckit-02` — validálás (2026-10-12, szűkített)

> Takarékos, szűkített ellenőrzés (szúrópróba); nem futott teszt. Összesen: 2 lelet — 2 javítható, 0 döntés kell.

| # | súly | hely | lelet | javaslat |
|---|---|---|---|---|
| 1 | `javítható` | 9. Dokumentáció | A `docs/hu/conventions.md:130` (`még nincs kitalálva` sor, `as-cycle-status` emlékeztető) és a `docs/hu/centralized-ci.md:132` (`CE7/b`, `cycle-status.md` commit) a „cycle-status” szóra találat, de nincs sora a táblában, és „nem érintett” sem. Az „Eredmény” rész ezeket valószínűleg nem érinti. | Két „nem érintett (mérve)” sor, vagy — ha a sor szövege az összefoglaló tartalmát leírja — változás-sor (`docs/{hu,en}`). |
| 2 | `javítható` | 6.1 `framework-test` `paths:` | Az új fájlokat (`lang/{hu,en}/questions.md`, `shared-{hu,en}/questions.md`, `tests/answers/02-write-spec-mind-ok.{hu,en}.md`) a kör hozza létre (ma nem léteznek) — a blokk ezt nem jelzi; a `tests/states/after-*` mappák a fixture-állapotok, nem a repó gyökerében lévő útvonalak. | Egy mondat a blokk fölött: „az új fájlokat a `P1`/`P10` hozza létre”; a `paths:` a végrehajtás utáni állapotra szól. A `tests/lib/t3*.py` és a scriptek (`analyze-gate-check.py`, `cycle-status.py`) szerepeltetése a `paths:`-ban, ha még nincs (a blokk itt csonka a kivonatban — a teljes blokkot a `--dry-run` hatóköre dönti el, amit nem futtattam). |

## Ami átment

- 2. szakasz, ~14 fájl:sor hivatkozás mérve, mind egyezik: `02-write-spec.md:14–16`, `03a:14–16` (lang), `01-add-cycles.md:18`, `skills-hu/03b:164`, `skills-hu/02:356`, `skills-hu/quick-flow.md:102`, `as-analyzer.md:102` és `:122` (`MK2`), `quality-check-spec.md:34`, `analyze-gate-check.py:3332/3343` (a `spec.md` szakaszlista), `tests/lib/t3.py:163` (`Case(id=…)`), `meta-improve-prompts.md:215`, `:23`; `docs/hu/cycle-artifacts.md:11`, `:225` (12. Kérdéskezelés), `:271`.
- Döntések–csomagok–próbák: `D1`…`D11` mind szerepel az 5. szakasz `Döntés` oszlopában (`P1`…`P10`), `P11` a Dokumentáció; `E1`…`E11` lefedi őket (D6→E5, D7→E6, D8→E7, D9→E10, D10→E8, D11→E9, D1–D4→E1–E4, D5→E1/E2 szövegpróba).
- `-tasks.md`: a `P1`…`P11` és `E1`…`E11` sorai megvannak, a fejléc `Branch:` (`speckit-adoption`) megvan; nincs nyitott `Q` (`Q1`…`Q4` lezárva, a B szakasz `[x]`); az egyetlen `[ ]` a B-ben a validálás maga.
- Dokumentáció-sorok ellenőrizve: `cycle-artifacts.md` (10./12./13. szakasz), `full-flow.md`, `skills-and-agents.md`, `meta-improve-prompts.md` léteznek és a szakaszok egyeznek; a `process-diagram`, `quick-start`, `self-healing-loops`, README „nem érintett” sorai megalapozottak.
- A `framework-test` blokk meglévő útvonalai (a `prompts/lang/*/0x-*.md`, `skills-*`, `status-keys.json`, `questions-tasks.md`) léteznek.

## Összegzés

Két kisebb, javítható lelet (hiányzó „nem érintett” sorok két docs-oldalra; az újonnan létrehozott fájlok jelölése a tesztterv körül). Döntést igénylő lelet nincs, nyitott kérdés nincs, a mért sorszámok egyeznek.

## Átvezetés

- 1. lelet (doksi-tábla) — javítva: a `conventions.md:130` és a `centralized-ci.md:132` „nem érintett, mérve” sorként a 9. szakaszban.
- 2. lelet (új fájlok a `paths:`-ban) — javítva: megjegyzés a `framework-test` blokk elején a kör által létrehozott és törölt fájlokról.
