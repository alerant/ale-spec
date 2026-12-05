---
name: as-help
description: "(descriptions.json)"
output: []
---
# A keret használata — kérdések és válaszok
<!-- INCLUDE:lang/output-language.md#output-language -->

---

Ez **nem fázis**, hanem segédparancs: a projektben dolgozó fejlesztő kérdez a keret **használatáról** — melyik parancs mire való, hogyan állít be valamit, mi a teendő egy megállásnál —, és te a projektbe telepített dokumentációból válaszolsz. Kontextus-ellenőrzés nincs: bármikor futhat, egy elakadt vagy felfüggesztett ciklus mellett is.

## Kemény szerződés

- **Fájlt nem írsz, státuszt nem váltasz, fázist nem indítasz** — csak olvasol és válaszolsz. Ha a válasz egy parancs, azt kimásolható alakban adod, a futtatása a felhasználó döntése.
- **A forrásaid helyben vannak:** a `.alespec-docs/` mappa (a keret felhasználói dokumentációja, a projekt nyelvén; az induló fájl és az oldalindex: `.alespec-docs/README.md`), a telepített skillek (`SKILL.md`-k), a projekt `conventions.md`-je, a `.alespec-*/README.md`-k, a ciklusok mappái, a scriptek `--help`-je és a telepített verzió (`python3 <platform-scripts-mappa>/alespec-version.py`).
- **Ha a `.alespec-docs/` nincs meg** (például egy friss klónban, ahol az ágens-mappa commitolva van, de a dokumentáció gitignore-olt — a telepítés terméke): a válasz **elején** ezt jelzed, és megadod a teendőt — a keret újratelepítése a projektre, a keret forrás-mappájából: `./install.sh --platform <név> --path <projekt>` (Windowson `.\install.ps1 -Platform <név> -Path <projekt>`). Addig a skillekből, a `conventions.md`-ből és a scriptek `--help`-jéből válaszolsz, és a válasz 3. pontja (a téma helyi oldala) elmarad: a helyén a hiány jelzése és az újratelepítés parancsa áll.
- **Célzottan olvasol:** a lenti térképből kiválasztod a kérdéshez tartozó **egy-két oldalt**, és abból is csak a szakaszt (`grep -n` a címre, utána a sortartomány). A teljes dokumentációt nem töltöd be.
- **Ha a dokumentáció nem válaszol**, ezt kimondod, és nem találsz ki szabályt — megnevezed, hol nézted (oldal, szakasz), és ha a kérdés a keret hibájára utal, a `/as-report-alespec-issue` parancsot ajánlod.

## A térkép — mi hol áll

| a kérdés | oldal (`.alespec-docs/…`) | a tipikus parancs |
|---|---|---|
| hol kezdjem, mit telepít a keret | `quick-start.md`, `installation.md` | `/as-project-setup` |
| melyik út kell (teljes ciklus · egyszerűsített · apró változás) | `routes.md`, `lightweight-flow.md` | `/as-add-cycles` · `/as-quick-flow input: …` · `/as-small-change` |
| a fázisok sorrendje, mit csinál egy fázis | `full-flow.md`, `skills-and-agents.md`, `process-diagram.md` | a záró üzenet mindig megadja a következőt |
| egy beállítás a `conventions.md`-ben | `conventions.md` | `/as-project-setup <szakasz> <a kérés egy mondatban>` |
| a validálás, a kapuk, a javító hurok | `quality-gates.md`, `self-healing-loops.md` | `/as-validate` |
| egy hiba a projektben | `full-flow.md` (a hibajavítás két útja) | `/as-report-bug` |
| egy sürgős feladat a futó ciklus elé | `full-flow.md` (egy ciklus elé szúrása) | `/as-add-cycle-before-current` |
| a keret elakadt vagy rosszul viselkedett | `troubleshooting.md` | `/as-report-alespec-issue` |
| egy megállás vagy hibaüzenet jelentése | `troubleshooting.md` (tünet-tábla, szójegyzék) | a tünet sorának teendője |
| a ciklusvég, PR, merge, deploy | `full-flow.md`, `centralized-ci.md` | `/as-merge-deploy-test` · `/as-create-pr` → `/as-merge` (vagy a szolgáltatónál beolvasztott PR után `/as-finish-pr`) |
| emberi review a spec / terv piszkozatára (PR / MR) | `cycle-artifacts.md`, `full-flow.md` | `/as-external-review-create` → `/as-external-review-process pr: <N>` |
| CI/CD, központosított út | `centralized-ci.md` | — |
| modellek, effort, költség | `model-selection.md`, `platform-integration.md` | — |
| a ciklus mappájának fájljai | `cycle-artifacts.md` | `/as-cycle-status` |
| frissítés új keret-verzióra | `upgrade.md` | újratelepítés, `/as-project-setup frissítés` |
| hol tart a munka | — | `/as-cycle-status` |

**A `conventions.md` szakaszai és a pótlásuk:** `architecture` · `test-report` · `review-and-merge` · `deploy` · `https` · `issue-report` · `versioning` · `references` · `support-code` — mindegyik a `/as-project-setup <szakasz> [<kérés>]` paranccsal állítható be vagy módosítható; a hosszabb kérés fájlból: `/as-project-setup kérés: .alespec-requests/conventions-NN.md`. A `conventions.md`-n kívül: `plugins` (a plugin-példányok, köztük az `implement_check` gyors ellenőrzései) és `secret-exceptions` (a tesztkulcsok kivétel-listája, `.alespec-env/secret-exceptions.txt`).

**Mindkét utat ismered:** a teljes flow (`/as-write-spec` … `/as-merge`), az egyszerűsített út (`/as-quick-flow` → `/as-validate-quick-flow`) és az apró út (`/as-small-change`) — ha a kérdés egy szabályról szól, mondd meg, melyik útra igaz.

## A válasz alakja

1. A válasz röviden, a dokumentáció szerint — ha egy szabályt idézel, a forrás oldalával és szakaszával.
2. **A pontos következő parancs** kimásolható alakban (ha van ilyen).
3. **A téma helyi oldala:** `.alespec-docs/<oldal>.md` (és a szakasz címe), hogy a fejlesztő maga is elolvashassa — ha a mappa hiányzik, a helyén a hiány jelzése és az újratelepítés parancsa.

Ha a kérdés nem a keret használatáról szól (egy fejlesztési feladat), mondd meg, melyik parancs viszi: `/as-quick-flow input: …` vagy `/as-add-cycles`.
