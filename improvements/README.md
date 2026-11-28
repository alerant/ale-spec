# `improvements/` — a keret fejlesztésének eszköztára

Ez a mappa a keret (ale-spec) **saját fejlesztéséhez** kell: a fejlesztési körök fájljai, a
kört vezető skillek és ágens, a scriptjeik és a telepítőjük. **Nem a termék része:** nem
települ a célprojektbe, a termék telepítője (`install.sh`, `install.ps1` a repó gyökerében)
nem nyúl hozzá, és kívül esik a `lang-parity-check.py` és a `product-text-check.py`
hatókörén. Csak magyarul van, és csak Claude Code-ra.

## A mappa szerkezete

```
improvements/
  improvement-cycles/          a körök fájljai: improve-listNN[.M].md + -tasks.md (+ -notes, -validation),
                               és a hibajavítások: bugfix-<dátum>-<slug>.md + -tasks.md
  improvement-prompts/
    asdev-common.md            a nyolc skill közös szabályai (modell-őr, commit-alakok, token, sablon)
    skills/asdev-*/SKILL.md    a nyolc fejlesztői skill forrása
    agents/improvement-validator.md   az ellenőrző ágens forrása
  scripts/
    improvement-status.py      az állapot-tábla generálása és ellenőrzése
    improvement-gate.py        a kapuk: next-number, can-implement, can-merge (zöld keret-teszt futással), issues (a Forrás: sor), release-issues (a kiadás javított issue-i)
  meta-improve-prompts.md      a tudásbázis: a workflow, a prompt-fájlok, a tervezési elvek, a szabályok
  framework-development.md     a fejlesztési folyamat: a két szakasz, az ellenőrzések, a státuszok, a kiadás, a keret tesztjei
  improvement-status.md        generált tábla: melyik kör hol tart
  improvement-history.json     a régi, szabad szövegű fejlécű körök rögzített sorai
  install.sh                   a skillek és az ágens telepítője
  README.md                    ez a fájl
```

## A nyolc skill és a sorrendjük

```
  /asdev-create-improvement-spec ─┐
  /asdev-create-plugin ───────────┤
  /asdev-report-bug ──────────────┼─→ /asdev-validate-improvement ─→ /clear ─→ /asdev-impl-improvement-from-spec ─→ /asdev-merge-and-release
  /asdev-create-spec-from-issue ──┘        (mindig a második lépés)

  /asdev-brainstorm  — bármikor, a kör előtt: beszélgetés a keretről; ha kör lesz belőle,
                       a felvétel parancsát adja (/asdev-create-improvement-spec brainstorm: NN)
```

| skill | mit csinál | státusz utána |
|---|---|---|
| `/asdev-create-improvement-spec [cél]` | frissíti a `main`-t, felajánlja a következő sorszámot (vagy egy alsorszámot), ágat nyit (`improve-listNN`), megírja a listát és a `-tasks.md`-t a Dokumentáció szakasszal, commitol | `Specifikáció alatt` |
| `/asdev-create-plugin [név és cél]` | új gyári plugin: egy kör felvétele plugin-szabásra — csak `command` típus (egy `mcp` / `agent` igény a gyári plugin egy példánya, egy parancssor a `command` példánya); a plugin kérdései (név, pont, a négy státusz szabálya, a stabil `id`, a `check`, a `plugin_settings`, a titkok nevei), a lista szokásos csomagjai (a plugin fájljai a `templates/` mintájára, T0-esetek, a `plugins.md` sora); a végrehajtás a szokásos úton | `Specifikáció alatt` |
| `/asdev-report-bug [leírás]` | bekéri a hiba adatait, reprodukálja a mai `main`-en, `bugfix/<slug>` ágat nyit, javítási listát ír, commitol | `Specifikáció alatt` |
| `/asdev-create-spec-from-issue <URL\|fájl>` | egy GitHub-issue-ból (vagy issue-fájlból) ugyanezt; a jelentés verzióját a mai `main`-nel veti össze; megerősítés után felteszi az issue címkéit és az `in-progress` címkét egy „felvéve” kommenttel; a fejlécbe a `Forrás:` sor kerül | `Specifikáció alatt` |
| `/asdev-brainstorm [téma \| NN]` | beszélgetés a keretről: ötletelés, kérdés, hogy mi hogyan működik — a forrásból, `fájl:sor`-ral; csak a gitignore-olt munkafájlját írja (`improvements/brainstorm/NN-<slug>.md`), nem commitol; ha kör lesz belőle, kész `/asdev-create-improvement-spec` parancsot ad | — |
| `/asdev-validate-improvement <lista>` | az `improvement-validator` ágenssel friss szemmel ellenőrizteti a listát, a javíthatót javítja, a többit megkérdezi, commitol | `Végrehajtásra kész` |
| `/asdev-impl-improvement-from-spec <lista>` | a kapu (`can-implement`) után csomagonként végrehajt, pipál, commitol; a kör végén a keret tesztjét futtatja a kör tervével (piros futással megáll); megszakadás után ugyanez a parancs folytatja | `Végrehajtás alatt` → `Végrehajtás kész` |
| `/asdev-merge-and-release <lista>` | a kapu (`can-merge`, zöld keret-teszt futást is kér) után a `main`-be olvaszt, frissíti a táblát; a lista `Forrás:` sorának issue-it lezárja (`completed`, komment a merge-SHA-val); kérésre kiadást készít verziószám-ajánlással; push, release és az issue-lépések csak megerősítéssel | `Master merge kész` |

A skillek **csak kézi hívásra** futnak (`disable-model-invocation: true`) — magától egyik sem
indul. A specifikáló skillek (`create`, `create-plugin`, `report-bug`, `from-issue`, `validate`) csak a kör
fájljait és az állapot-táblát írják, a beszélgető `brainstorm` csak a saját munkafájlját. A validálás után, a végrehajtás előtt `/clear` kell, hogy
az `impl` friss kontextussal induljon.

## Telepítés

```bash
improvements/install.sh            # szimbolikus linkkel: a forrás szerkesztése azonnal él
improvements/install.sh --copy     # másolással
improvements/install.sh --force    # egy idegen, azonos nevű skillt / ágenst is felülír
```

A telepítő a repó `.claude/skills/` és `.claude/agents/` mappájába telepít (a `.gitignore`
kizárja őket), a saját korábbi telepítését mindig frissíti, és a munkamenet modelljét a
`.claude/settings.local.json`-ba írja. A skillek egy **új** Claude Code munkamenetben jelennek meg.

## A modell: mindig Opus 5.5

A skillek és az ágens frontmatterében `model: claude-opus-5-5` áll — a skillnél ez csak az első
körre szól, ezért a telepítő a munkamenet modelljét is beállítja (`"model": "claude-opus-5-5"`
a `.claude/settings.local.json`-ban), és minden skill minden lépése előtt ellenőrzi a saját
modelljét: ha nem Opus 5.5, megáll, és a `/model claude-opus-5-5` parancsot ajánlja.

## A kapuk és a tábla

```bash
python3 improvements/scripts/improvement-status.py           # a tábla újragenerálása
python3 improvements/scripts/improvement-status.py --check   # minden kör-commit előtt
python3 improvements/scripts/improvement-gate.py next-number [--under N]
python3 improvements/scripts/improvement-gate.py can-implement <lista>
python3 improvements/scripts/improvement-gate.py can-merge <lista>      # a terv típusa szerinti zöld tests/run-framework-test.py futást is kér
python3 improvements/scripts/improvement-gate.py issues <lista>         # a fejléc `Forrás:` sorának issue-URL-jei
python3 improvements/scripts/improvement-gate.py release-issues <címke> # a címke óta beolvasztott körök issue-i (a kiadási jegyzethez)
```

A folyamat részletei: `framework-development.md`; a szabályok és a tudásbázis:
`meta-improve-prompts.md`.
