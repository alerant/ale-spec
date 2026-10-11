# `list-speckit-03` — Fokozatos projekt-beállítás és a gépies lépések scriptbe

> **Állapot:** `Vázlat` (2026-10-11) — a spec-kit elemzés roadmapjának C köre; még nem kör; a menetet a `../prompt.md` írja le
> **Branch:** `speckit-adoption` (közös ág a négy körnek, a `main`-ről; lásd `../prompt.md`)
>
> **A cél** (a Felhasználó, 2026-10-11): a spec-kit elemzés alapján négy körben átvenni, ami az ale-spec **használatát** olcsóbbá teszi, a szigor feladása nélkül (`../roadmap.md`). Ez a harmadik kör, két, egymást érintő változással:
> - az első benyomás ma egy 20–35 kérdéses interjú, mielőtt a felhasználó egyetlen ciklust látna;
> - a ciklusszámot, a branch-nyitást, a git-preflightot és a fázis-záró commitot ma az LLM hajtja végre prózából, ellentmondva a keret „script dönt” elvének.
>
> Mindkettő a fázisok belépőjét és zárását módosítja. **Előfeltétel:** a B kör (a fokozatos beállítás a B kérdés-alakjával kérdez).
>
> **Ez vázlat.** A 2. szakasz mérései az elemzés pillanatképei (`../00-osszesito.md`, `../cmp-2-scripts.md`, `../cmp-7-hasznalat.md`); a kör indításakor a mai `main`-en újra kell mérni őket. A 3. szakasz döntései **javaslatok**, a 4. szakasz kérdései nyitottak.

## 1. A kör hatóköre

**Benne van.**
- **Fokozatos `00`:** minimális mag, a többi mező lehet `később`; az első fázis, amelynek szüksége van rá, kérdez rá; hatókör-őr (`1.2`).
- **Scriptek a gépies lépésekre:** `cycle-open.py`, `phase-commit.py`, `git-preflight.py` (`1.6`, `3.5`, `2.13`).
- **`round-log.py --items-file / --findings-file`:** a javító ágensek szövege ne shell-argumentumban utazzon (`1.11`).
- **Kemény hiba** a hiányzó scriptnél, csendes kihagyás helyett (`3.12`).
- **Windows:** a Python-hívás futtatással kiválasztva és a skillekbe beégetve, közös UTF-8 kimenet (`1.10`, `3.11`).
- **7/o:** a quick-flow ugyanezeket a scripteket hívja, és ugyanígy kezeli a `később` mezőket.

**Nincs benne:**
- időbélyeges ciklusszámozás (a `cycle-NN`-re sok parser épül);
- a párhuzamos implementációs sáv lazítása (`PW1`, igény szerint);
- a szakterületi hookok (`phase-closed.sh`, igény szerint).

## 2. A mért állapot (2026-10-11, az elemzés pillanatképe — újramérendő)

- **A `00` interjúja:** 20–35 kérdés egyenként (Sonar, deploy, értesítés, verziózás, HTTPS, hibajelentés), próbafutásokkal (`00-project-setup.md:45–80`, `:146–189`; `cmp-7` 1. és 11.). A spec-kit egyetlen `/speckit-constitution` parancsot kér.
- **A `conventions.md` teljességére épülő kapuk:** a kör méri fel (`Q2`), melyik kapu és fázis melyik mezőt olvassa.
- **Ciklusszám:** az LLM számolja (BQ2, `01-add-cycles.md:116–125`): `git branch -a --list '*cycle-*'`, regex, a `roadmap.md` és az `ls specs/` maximuma + 1. Script nem futtat `git branch -a`-t vagy `ls-remote`-ot a `prompts/scripts/` alatt.
- **Branch-nyitás:** az LLM végzi (`01-add-cycles.md:318`, `:164`, `:436`: `git switch -c feature/cycle-NN-<name>`).
- **Git-preflight:** négyágú döntési fa prózában (`shared-hu/git-preflight.md:34–78`), öt git-parancs kimenetéből; a felfüggesztett ciklus vizsgálata is próza (`shared-hu/context-check.md:29`).
- **Fázis-záró commit:** öt lépés prózában (`shared-hu/phase-commit.md:24–44`: `secrets-check`, `cycle-status --write`, `git add`, `git commit`, `git log`/`git status` ellenőrzés `--amend`-del); csak a farok (`phase-close.py`) script.
- **Csendes kihagyás:** „Ha a script hiányzik (régi telepítés), a lépés kimarad” (`phase-commit.md:26`, `:31`).
- **Shell-argumentum:** a `JAVÍTVA:` sorok szó szerint mennek a `round-log.py fix --item "…"` hívásba (`shared-hu/validate-loop.md:156–164`); ugyanígy a `close --finding/--note/--decision` (`round-log.py:850–857`).
- **Windows:** az `install.ps1:1230–1241` a Pythont a jelenlétéből választja ki, futtatás és verzió-ellenőrzés nélkül, és a `py -3` nincs a jelöltek között. A skillek beégetett `python3`-mal indulnak, a hibát a `shared-hu/python-cmd.md` prózája kezeli (20 skill emeli be). A `prompts/scripts/` alatt 20 Python-fájl nem hívja a `reconfigure(encoding="utf-8")`-t, köztük olyanok, amelyek `→`/`✅` jelet írnak (pl. `cycle-status.py`).
- **Becslés** (`cmp-7` 11.): egy közepes funkció ~40–60 emberi lépéséből 19 tisztán mechanikus (parancs + `/clear`).

## 3. Döntések (javaslatok)

- **`LSK3-D1` — a `00` minimális magja.** A projekt-beállítás a magban kérdez: nyelv, tech stack, git-konvenció (fő branch, elnevezés, commit-formátum, merge-típus), teszt-futtatás. Minden más mező felvehet `később` értéket: Sonar, statikus ellenőrzések, deploy, próba-telepítés, értesítés, HTTPS, hibajelentés, verzió-szinkron. *(`1.2`)*
- **`LSK3-D2` — a `később` a kapuk számára olvasható állapot.** Új státusz-érték a `status-keys.json`-ban. A kapu, amely egy `később` mezőt olvas, nem bukik el, hanem a felelős fázisra mutat (exit kód + üzenet).
- **`LSK3-D3` — a kérdést az első igénylő fázis teszi fel.** Mezőnként egy felelős fázis (pl. Sonar → `07` belépője, deploy → `03a` `Telepítést érint` mezője vagy a `09`, értesítés → az első hurok, amely értesítene). A kérdés a B kör alakjával megy, a válasz a meglévő `conventions-change` szabály szerint kerül a `conventions.md`-be, és egyszer kérdeződik meg. A felelős-táblát a kör méri fel (`Q2`).
- **`LSK3-D4` — hatókör-őr a `00`-ban.** A nem konvenció jellegű kérést (pl. „csináld meg a login-végpontot is”) a `00` nem hajtja végre, hanem a záró üzenetben az `/as-add-cycles`-ra vagy az `/as-quick-flow`-ra irányítja.
- **`LSK3-D5` — `cycle-open.py`.**
  - `--next`: mellékhatás nélkül számol a helyi és a távoli branchekből (`ls-remote`), a `specs/` mappából és a `roadmap.md` címsoraiból.
  - `--create <név>`: kebab-case ellenőrzés, branch-elnevezés a `conventions.md` szerint, `git switch -c`, a meglévő saját branch felismerése folytatásként, No-VCS ág (`vcs: none`), `--dry-run`, a 244 bájtos branch-név korlát, JSON-kimenet.

  A `01` BQ2/BD5 szakaszai a script hívására szűkülnek. *(`1.6`, `2.13`)*
- **`LSK3-D6` — `phase-commit.py --phase <tag> --cycle <mappa>`.** Sorrendben: `write-scope-check`, `secrets-check`, `cycle-status --write`, csak a ciklus mappája és a fázisnak engedélyezett roadmap-sor stage-elése, commit a pontos üzenettel, önellenőrzés, végül a `phase-close.py` kimenetének továbbadása. A `shared/phase-commit.md` egy hívásra szűkül. A `git add .` tilos marad.
- **`LSK3-D7` — `git-preflight.py --json`.** Kimenet: `{vcs, worktree: main|linked, head: main|own-cycle|foreign-cycle|detached, dirty: [...], unpushed: n, suspended: bool}`. A `git-preflight.md` és a `context-check.md` prózája csak a kimenet alapján ágazik el.
- **`LSK3-D8` — LLM-szöveg fájlon át.** `round-log.py --items-file <json>` és `--findings-file <json>`; a `validate-loop.md` a javító ágensek sorait fájlba íratja (fájl-író eszközzel), és az útvonalat adja át. Szabály a `shared/file-writes.md`-ben: repóból vagy ágensből származó szabad szöveg nem kerül shell-argumentumba. *(`1.11`)*
- **`LSK3-D9` — nincs csendes kihagyás.** Ha egy hívott script hiányzik, a fázis megáll, és újratelepítést javasol (az A kör `--verify`-jára mutatva). *(`3.12`)*
- **`LSK3-D10` — Python-hívás és kódolás.**
  - A telepítő futtatással választja ki a működő parancsot (`python3`, `python`, `py -3`, verzió ≥ a deklarált minimum), és `<python-cmd>` helyőrzővel beégeti a skillekbe.
  - A `python-cmd.md` csak tartalék marad.
  - Közös UTF-8 beállítás egy helyen (a `lang_keys.py` importjában vagy egy `_io.py`-ban), ASCII-tartalékkal.

  *(`1.10`, `3.11`)*

## 4. Kérdések

- **`Q1` (nyitott) — mi tartozzon a `00` magjába?** *Miről szól:* minél kisebb a mag, annál gyorsabb az indulás, de annál több fázis kérdez később. A teszt-futtatás például kell a `03b`-hez, a merge-típus csak a `09`-hez. *Javaslat:* a `LSK3-D1` listája; a merge-típus és a verzió-szinkron is lehet `később`.
- **`Q2` (nyitott) — melyik fázis legyen felelős az egyes mezőkért?** *Miről szól:* ha egy kapu már a `05`-ben olvas egy mezőt, amelyet a `07` kérdezne, akkor a `05` megáll. A kör első csomagja ezért felméri, melyik kapu és fázis melyik mezőt olvassa. *Javaslat:* mindig a legkorábbi olvasó fázis kérdez.
- **`Q3` (nyitott) — egy meglévő projekt, amelynek a `conventions.md`-je teljes, kapjon-e bármilyen változást?** *Javaslat:* nem; a `később` csak új vagy hiányos beállításnál jelenik meg, a teljes `conventions.md` változatlanul érvényes.
- **`Q4` (nyitott) — a `phase-commit.py` hívja-e maga a `phase-close.py`-t, vagy maradjon két hívás?** *Miről szól:* egy hívás kevesebb lépés, de a záró üzenetet a modell továbbra is szó szerint kiírja. *Javaslat:* egy hívás, a `phase-close` kimenete változatlanul a stdout végén.

## 5. Végrehajtási csomagok

| Csomag | Mit | Döntés |
|---|---|---|
| `P1` | felmérés: mezők → olvasó kapuk és fázisok → felelős-tábla | `LSK3-D3` (`Q2`) |
| `P2` | `00` mag, `később` státusz, a kapuk `később`-ágai | `LSK3-D1`, `LSK3-D2` |
| `P3` | a felelős fázisok kérdései (B-alakkal), `conventions-change` | `LSK3-D3` |
| `P4` | hatókör-őr a `00`-ban | `LSK3-D4` |
| `P5` | `cycle-open.py` + a `01` szűkítése | `LSK3-D5` |
| `P6` | `git-preflight.py --json` + a `git-preflight` és a `context-check` szűkítése | `LSK3-D7` |
| `P7` | `phase-commit.py` + a `phase-commit` blokk szűkítése minden fázisban | `LSK3-D6` |
| `P8` | `round-log.py --items-file/--findings-file`, `validate-loop`, `file-writes` | `LSK3-D8` |
| `P9` | kemény hiba hiányzó scriptnél | `LSK3-D9` |
| `P10` | Python-választás, `<python-cmd>`, közös UTF-8 | `LSK3-D10` |
| `P11` | quick-flow (7/o) a méretkorláton belül | mind |
| `P12` | doksi a 9. szakasz szerint | — |

## 6. Elfogadási próbák

- **`E1`** Egy üres projekt a `00` után legfeljebb ~8 kérdéssel eljut az első `02`-ig (T3, mérve).
- **`E2`** Egy `később` mezőt olvasó kapu nem bukik el, hanem a felelős fázist nevezi meg; a felelős fázis egyszer, egy kérdéssel bekéri a mezőt, és az bekerül a `conventions.md`-be.
- **`E3`** Egy teljes `conventions.md`-jű projekt viselkedése változatlan (a meglévő T3 esetek zöldek).
- **`E4`** A `cycle-open.py --next` két párhuzamos, távoli branchen már foglalt szám mellett a helyes következő számot adja; a `--create` a `conventions.md` elnevezésével nyit branchet; No-VCS alatt `vcs: none`.
- **`E5`** A skillekben nem marad `git switch -c` és kézi `git add` / `git commit` lépéssor (grep); minden fázis-zárás egy `phase-commit.py` hívás.
- **`E6`** A `git-preflight.py --json` a négy ágat (fő ág, saját ciklus, idegen ciklus, felfüggesztett) helyesen ismeri fel.
- **`E7`** Egy backticket, `$`-t és idézőjelet tartalmazó `JAVÍTVA:` sor a `round-log.py`-ban sértetlenül megjelenik.
- **`E8`** Egy hiányzó script mellett a fázis megáll, és nem lép tovább csendben.
- **`E9`** A telepített skillekben a működő Python-parancs áll; a scriptek kimenete pipe-on, cp1252 környezetben sem dob `UnicodeEncodeError`-t (szimulálva: `PYTHONIOENCODING=cp1252`).
- **`E10`** A quick-flow telepített mérete a 7/q korláton belül marad.

### 6.1 Tesztelés

A kör új scripteket hoz, és minden fázis belépőjét és zárását módosítja, ezért a teljes T0 és a T3 minden fázis-esete fut. A T1 is fut, mert a telepítő a Python-parancsot választja ki. Az új scriptekhez a T3 esetei mellett célzott, valódi, eldobható git-repón futó esetek kellenek (`cycle-open`, `git-preflight`, `phase-commit`). A kiinduló állapotok frissülnek, mert a fázis-záró commit alakja változik.

```framework-test
type: full
paths:
  - prompts/skills-hu/00-project-setup.md
  - prompts/skills-en/00-project-setup.md
  - prompts/lang/hu/00-project-setup.md
  - prompts/lang/en/00-project-setup.md
  - prompts/skills-hu/01-add-cycles.md
  - prompts/skills-en/01-add-cycles.md
  - prompts/shared-hu/git-preflight.md
  - prompts/shared-en/git-preflight.md
  - prompts/shared-hu/context-check.md
  - prompts/shared-en/context-check.md
  - prompts/shared-hu/phase-commit.md
  - prompts/shared-en/phase-commit.md
  - prompts/shared-hu/validate-loop.md
  - prompts/shared-en/validate-loop.md
  - prompts/shared-hu/file-writes.md
  - prompts/shared-en/file-writes.md
  - prompts/shared-hu/python-cmd.md
  - prompts/shared-en/python-cmd.md
  - prompts/lang/status-keys.json
  - prompts/scripts/cycle-open.py
  - prompts/scripts/git-preflight.py
  - prompts/scripts/phase-commit.py
  - prompts/scripts/round-log.py
  - prompts/scripts/lang_keys.py
  - prompts/scripts/install-helper.py
  - install.ps1
  - install.sh
extra: []
skip_exemptions: []
refresh_states: []   # a kör méri fel: a fázis-záró commit alakja miatt várhatóan mind
```

## 7. Napló

- 2026-10-11 — vázlat a spec-kit elemzés roadmapjából (C kör).

## 8. Végrehajtási utasítás

Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8` → `P9` → `P10` → `P11` → `P12`. A `P1` felmérés, kódot nem ír; a döntéseit a lista 3. szakaszába vezeti, mielőtt a `P2` indul. Csomagonként commit, mindkét nyelvi fán egyszerre. Az új scriptek üzenetei a nyelvi tábla `ui` részéből jönnek (előbb a kulcs, utána a kiírás). A `P7` után minden fázis-skill zárása egy hívás; a régi próza nem maradhat mellette.

## 9. Dokumentáció

| Oldal | Szakasz | Változás | Döntés |
|---|---|---|---|
| `docs/{hu,en}/conventions.md` | a mezők | a `később` érték, a felelős fázisok táblája | `LSK3-D1`–`D3` |
| `docs/{hu,en}/quick-start.md`, `full-flow.md` | `00` | a minimális mag | `LSK3-D1` |
| `docs/{hu,en}/full-flow.md` | `01`, fázis-zárás | `cycle-open.py`, `phase-commit.py` | `LSK3-D5`, `D6` |
| `docs/{hu,en}/quality-gates.md` | script-lista | az új scriptek, a `később` ág | `LSK3-D2`, `D5`–`D7` |
| `docs/{hu,en}/routes.md` | párhuzamos ciklusok | a preflight JSON-ja | `LSK3-D7` |
| `docs/{hu,en}/installation.md`, `platform-integration.md` | Windows | a Python-parancs kiválasztása | `LSK3-D10` |
| `ale-spec-directory-structure.md` | telepített scriptek | az új scriptek | `LSK3-D5`–`D7` |
