#!/usr/bin/env python3
"""TR3 kapu — a ciklus `test-report/` mappájában kötelező teszt-riportok
determinisztikus ellenőrzése (07-validate).

Miért kell: a teszt-futtatás eredménye a chatben él, a chat pedig `/clear`
után nincs. A projekt teszt-eszközének SAJÁT riportja (Allure, Playwright
HTML, pytest-html, JUnit XML, coverage) az egyetlen utólag megnyitható
bizonyíték arról, mi futott le és hogyan — ezért minden ciklusban ott kell
lennie a `specs/cycle-NN-<name>/test-report/` mappában.

Hol keresi (TR5): a riportok KÖRÖNKÉNTI almappákban élnek, hogy egy önjavító
hurok minden körének megmaradjon a saját bizonyítéka:

  specs/cycle-NN-<name>/test-report/
  ├── implement/check-log.md          (a 06 [CHECK]-naplója — nem a kapu dolga)
  ├── validate/round-01/ round-02/    (a 07 validálási körei; mellettük a riport,
  │                                    a számláló és a hibaleírások — nem a kapu dolga)
  ├── pr-validate/round-01/ …         (ugyanez a PR körében — a `validate` fázis
  │                                    riport-kötelezettségével)
  ├── dev-test/                       (a PR nélküli ciklusvég dev-tesztje a deploy után:
  │                                    results.json, a tesztriportok, a dev-teszt riportja)
  ├── post-merge/                     (régi ciklusok merge előtti köre — legacy)

A vizsgált mappát a hívó adja meg a `--report-subdir` kapcsolóval, pl.
`--report-subdir test-report/validate/round-02`. Az alapérték (`test-report`)
csak visszafelé kompatibilitás a körönkénti bontás bevezetése előtti
ciklusokhoz — új futásban MINDIG add meg a kör-mappát.

Mit ellenőriz: a `conventions.md` `## Teszt-riportolás` szekciójának
táblázatában DEKLARÁLT artefaktumok tényleg léteznek-e a megadott
kör-mappában, és nem üresek-e — de csak azokét a sorokét, amelyeknek a futtatási
kategóriája EBBEN a körben lefutott. A táblázat a single source of truth (a
00-project-setup a felhasználóval együtt tölti ki) — a script nem találgat eszközt,
csak azt kéri számon, amit a projekt maga vállalt.

FUTTATÁSI KATEGÓRIÁK — a tábla második oszlopa (`Futtatási kategóriák` / `Run
categories`) soronként megmondja, mely futtatási kategóriák (a `## Teszt-futtatás`
szótárának azonosítói, vesszővel; `*` = bármely kategória futása) állítják elő az
artefaktumot. A lefutott kategóriákat a kör mappájának `results.json`-ja adja (a
`run-tests.py` írja; `status` ≠ `NOT_RUN` — az `ENV` és az `ERROR` is lefutott). Egy
sor csak akkor kötelező, ha a kategóriái közül legalább egy lefutott; a kihagyott sor
egy tájékoztató sorban, okkal. Egy szűk kör (például a dev-teszt csak egy távoli
kategóriával) így nem kér unit- vagy lefedettségi riportot, amelyet nem is állíthatott
elő. Ha egyik sor sem kötelező → `exit 0`, okkal. `results.json` nélkül a futás
bizonyítéka hiányzik → `exit 1`. A régi, kategória-oszlop nélküli tábla (négy oszlop),
vagy egy üres kategória-cella → `exit 2`, a `/as-project-setup frissítés` paranccsal.

MÁSOLAT — egy artefaktum nem bizonyíték, ha bájtra azonos egy MÁSIK fázis-mappa
(a ciklus `implement/`, `validate/round-*`, `pr-validate/round-*`, `dev-test/` mappái
közül nem a vizsgált, és nem a vizsgált mappa saját alkönyvtára) ugyanazon útvonalú
artefaktumával, ÉS HTML-t tartalmaz: egyfájlos artefaktumnál a fájl `.html` / `.htm`,
mappánál minden fájlja azonos, és van köztük HTML. Egy HTML-riport időbélyeget hordoz,
a bájtra azonos HTML tehát kimásolt régi riport; egy determinisztikus szöveges riport
(`lcov.info`, JUnit-XML) változatlan kódon jogosan is azonos lehet, ezért az nem bukás.
A részleges egyezés (például az Allure közös `app.js`-e) sem bukás. A régi `mtime`-ú
másolatot (`cp -p`) a frissesség-padló (TR7) fogja meg.

Mikor hívd: csak TELJES körben. Könnyű körben (VD10) szándékosan nem fut
minden tesztkategória, így a teljes tábla nem is teljesíthető — ott a kapu
kimarad (a 07 skill szabálya).

A táblázat várt formája (a fejléc szövege nem számít, az OSZLOPSORREND igen):

  ## Teszt-riportolás

  **Riport-generálás kötelező:** igen

  | Teszt-kategória | Futtatási kategóriák | Eszköz | Riport-generáló parancs | Artefaktum a kör-mappában |
  |---|---|---|---|---|
  | E2E | ui, rest-e2e | Playwright + Allure | `npm run e2e:report` | `allure-report.html` |
  | Unit | unit | Vitest | `npm run test:report` | `unit-report.html` |

Az utolsó oszlop a vizsgált KÖR-MAPPÁHOZ képest relatív útvonal (fájl vagy
mappa). A `-` / `N/A` / üres érték = nincs artefaktum ehhez a
sorhoz (kihagyva). Ha a szekcióban `**Riport-generálás kötelező:** nem`
szerepel, a kapu tudatos projekt-döntés alapján kihagyódik (exit 0).

MIGRÁCIÓS ŐR (TR5/b) — az utolsó oszlop JELENTÉSE 2026-08-07-én megváltozott:
korábban a ciklus `test-report/` gyökeréhez, ma a KÖR-MAPPÁHOZ képest relatív.
A formátum nem változott, ezért egy régi tábla csendben félreértelmeződik. Emiatt
a szekcióban KÖTELEZŐ egy jelölő, ami kimondja, mihez képest relatív az oszlop:

  **Artefaktum-útvonal alapja:** kör-mappa        ← mai (TR5) séma
  **Artefaktum-útvonal alapja:** test-report      ← régi, flat séma (támogatott)

Ha a jelölő hiányzik, a kapu NEM találgat: exit 2, és kiírja a pótlandó sort.
Ha `test-report`, a kapu a ciklus `test-report/` mappájához oldja fel az
útvonalakat (a `--report-subdir` ilyenkor csak tájékoztató) — így egy régi
projekt a migráció előtt sem kap hamis bukást.

RIPORT-FÁZISOK (TR6) — a `**Riport-fázisok:**` mező sorolja fel, MELY fázisok
kötelesek a teljes artefaktum-készletet előállítani. Elfogadott értékek:
`implement` (a 06-implement záró állapota), `validate` (a 07 teljes körei —
a PR köre, a `pr-validate/` is ezzel a kötelezettséggel) és `dev-test` (a PR
nélküli ciklusvég dev-tesztje, `test-report/dev-test/`). A megszűnt
`post-merge` érték egy régi mezőben nem hiba: a kapu figyelmen kívül hagyja.
A mező hiányában az alapérték `validate` — ez a korábbi viselkedés. Ha a kapu
olyan fázis-mappára fut, amit a mező nem sorol fel, a kapu **kihagyja magát**
(exit 0, magyarázó sorral): így a hívó fázis feltétel nélkül meghívhatja.

A `--phases` mód csak kiírja a deklarált riport-fázisokat és kilép (exit 0) —
ebből tudja a 06-implement, hogy kell-e neki riportot generálnia.

ÚTVONAL-ALAKOK (TR5/c) — ugyanannak a kör-/fázis-mappának három alakja van a
rendszerben, és a leggyakoribb hiba a bázisok összekeverése (a másik alak
beragasztása egy harmadik bázisra rekurzív `test-report/test-report/…` és
`test-report/specs/…` fákat hoz létre). A kapu ezért **mind a hármat elfogadja**
a `--report-subdir`-ben, és normalizál:

  specs/cycle-NN-<name>/test-report/validate/round-02   (repó-gyökér bázis)
  test-report/validate/round-02                         (ciklus-mappa bázis)
  validate/round-02                                     (test-report bázis)

LAYOUT-ŐR (TR5/c) — a kapu ellenőrzi a ciklus `test-report/` mappájának felső
szintjét is: ott csak `implement/`, `validate/`, `pr-validate/`, `dev-test/` és
(legacy) `post-merge/` meg `review/` mappa lehet,
a `validate/` és a `pr-validate/` alatt pedig csak `round-NN/`. Bármi más útvonal-hiba (elrontott
bázis), nem megőrzendő bizonyíték → exit 1, a mappa nevéből következtetett okkal.

Kilépő kód: 0 = minden kötelező artefaktum megvan (vagy a kapu kihagyva, vagy egyik
                sor sem kötelező, mert a kategóriái nem futottak)
            1 = hiányzó, üres vagy kimásolt (`MÁSOLAT`) artefaktum, hiányzó
                `results.json`, vagy idegen mappa a `test-report/` alatt → a kör
                NEM zárható PASS-ra
            2 = használati hiba (nem létező conventions.md / ciklusmappa,
                hiányzó `## Teszt-riportolás` szekció, régi — kategória-oszlop
                nélküli — tábla, nem a várt fejlécű tábla — öt oszlop, a második
                a `Futtatási kategóriák` —, vagy egy sor, amely escape nélküli
                `|` / `||` miatt nem a fejléc cellaszámára bomlik)
"""
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

from lang_keys import fld, sec, ui, doc
from doc_parsers import WORKDIR_HEADER_WORDS, planned_command, split_cells

_SEC_REPORTING = sec("cv_test_reporting")
_F_REQUIRED = fld("f_report_required")
_F_PATH_BASE = fld("f_artifact_path_base")
_F_PHASES = fld("f_report_phases")

SECTION_RE = re.compile(r"^##\s+" + re.escape(_SEC_REPORTING) + r"\s*$", re.IGNORECASE)
NEXT_SECTION_RE = re.compile(r"^##\s+")
REQUIRED_FLAG_RE = re.compile(r"\*\*" + re.escape(_F_REQUIRED) + r":\*\*[ \t]*(\w+)",
                              re.IGNORECASE)
SEPARATOR_ROW_RE = re.compile(r"^\|[\s:|-]+\|$")
PATH_BASE_RE = re.compile(r"\*\*" + re.escape(_F_PATH_BASE) + r":\*\*[ \t]*([\w-]+)",
                          re.IGNORECASE)
BASE_ROUND = {"kör-mappa", "kor-mappa", "körmappa", "round", "kör",
              "round-folder", "roundfolder"}
BASE_FLAT = {"test-report", "testreport", "flat", "gyökér", "gyoker"}
EMPTY_VALUES = {"", "-", "–", "—", "n/a", "na", "nincs", "none"}
PHASES_RE = re.compile(r"\*\*" + re.escape(_F_PHASES) + r":\*\*[ \t]*(.+)")
DEFAULT_PHASES = ("validate",)
# A riport-fázisok. A régi `post-merge` (a merge előtti, master-egyesített kör)
# megszűnt: a PR köre a `validate` kötelezettségével fut (`pr-validate/`), a PR
# nélküli ágon nincs merge előtti tesztkör. Egy régi mezőben az érték kiesik.
KNOWN_PHASES = {"implement", "validate", "dev-test"}

# TR5/c — a `test-report/` felső szintjén megengedett mappák, és a `validate/`
# alatt megengedett mappanév. A `review/` legacy: régi ciklusok 09-review köre.
# A `post-merge/` legacy: a régi ciklusok merge előtti köre. A `dev-test/` a PR
# nélküli ciklusvég dev-tesztjéé (a deploy után; kör-almappák nélkül).
ALLOWED_ROOT_DIRS = {"implement", "validate", "pr-validate", "dev-test", "post-merge", "review"}
# A PR körének mappája (`pr-validate/`) ugyanazokat a teszteket futtatja, mint a
# helyi validálás — a riport-kötelezettsége is a `validate` fázisé.
ROUND_PHASE_ALIASES = {"pr-validate": "validate"}
ROUND_DIR_RE = re.compile(r"^round-\d{2,}$")


def extract_section(text):
    """A `## Teszt-riportolás` szekció sorai (a következő `## ` fejlécig)."""
    lines = text.splitlines()
    out, inside = [], False
    for line in lines:
        if SECTION_RE.match(line):
            inside = True
            continue
        if inside and NEXT_SECTION_RE.match(line):
            break
        if inside:
            out.append(line)
    return out if inside else None


UNESCAPED_DOUBLE_PIPE_RE = re.compile(r"(?<!\\)\|\|")


def _cells(line):
    """Egy táblasor cellái a közös `doc_parsers.split_cells` szabályával: a `\\|` egy cella
    része (mint a gépi táblában), nem cellahatár."""
    return [c.strip().strip("`").strip().replace("\\|", "|") for c in split_cells(line.strip().strip("|"))]


def parse_table(section_lines):
    """(fejléc-cellák, adatsorok, hibás sorok) — az adatsor (kategória, futtatási kategóriák,
    eszköz, parancs, artefaktum); a régi, négyoszlopos táblánál a futtatási kategóriák helyén
    `None` áll (`table_is_old`). Hibás az a sor, amelyben escape nélküli `||` áll, vagy amely nem
    a fejléc cellaszámára bomlik (egy cellában escape nélküli `|`) — a kapu ezt nem találgatja."""
    header, rows, bad = None, [], []
    seen_separator = False
    for line in section_lines:
        s = line.strip()
        if not s.startswith("|"):
            continue
        if SEPARATOR_ROW_RE.match(s):
            seen_separator = True
            continue
        if not seen_separator:
            if header is None:
                header = _cells(s)
            continue
        cells = _cells(s)
        if UNESCAPED_DOUBLE_PIPE_RE.search(s) or (header and len(header) >= 4 and len(cells) != len(header)):
            bad.append(s)
            continue
        if len(cells) < 4:
            continue
        if len(cells) == 4:
            rows.append((cells[0], None, cells[1], cells[2], cells[-1]))
        else:
            # az ötödik cella az artefaktum; a hatodik (ha van) a `Munkakönyvtár` (a `9`-es formátum)
            rows.append((cells[0], cells[1], cells[2], cells[3], cells[4]))
    return header or [], rows, bad


def parse_rows(section_lines):
    """A táblázat adatsorai (lásd `parse_table`)."""
    return parse_table(section_lines)[1]


def header_problem(header):
    """A fejléc a várt alakú-e: öt oszlop, a második a `Futtatási kategóriák`. A négyoszlopos
    régi tábla nem ide tartozik (`table_is_old`). → None, vagy a talált fejléc szövege."""
    if len(header) == 4:
        return None
    if len(header) in (5, 6) and header[1].strip().lower() == fld("f_run_categories").lower() and (
            len(header) == 5 or header[5].strip().lower() in WORKDIR_HEADER_WORDS):
        return None
    return " | ".join(header) or "—"


def run_categories(cell):
    """A `Futtatási kategóriák` cella → kisbetűs azonosítók halmaza (`*` = bármely), vagy
    None, ha a cella üres."""
    if cell is None:
        return None
    parts = {w.strip().strip("`").lower() for w in re.split(r"[,;\s]+", cell) if w.strip().strip("`")}
    parts -= {"-", "–", "—"}
    return parts or None


def table_is_old(rows):
    """Igaz, ha a tábla régi alakú: nincs `Futtatási kategóriák` oszlop, vagy egy sorban
    üres a cellája."""
    return any(run_categories(r[1]) is None for r in rows)


def ran_categories(results_dir):
    """A kör `results.json`-jából a lefutott kategóriák (`status` ≠ `NOT_RUN`), kisbetűvel —
    vagy None, ha nincs (olvasható) `results.json`."""
    try:
        data = json.loads((results_dir / "results.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return {(e.get("kategoria") or "").strip().lower() for e in data.get("results", [])
            if e.get("status") != "NOT_RUN" and (e.get("kategoria") or "").strip()}


def row_required(cats, ran):
    """Kötelező-e a sor: a kategóriái közül legalább egy lefutott (`*` → bármely)."""
    if "*" in cats:
        return bool(ran)
    return bool(cats & ran)


HTML_SUFFIXES = {".html", ".htm"}


def phase_dirs(cycle):
    """A ciklus fázis-mappái, amelyekkel a `MÁSOLAT`-próba összevet."""
    root = cycle / "test-report"
    dirs = [root / "implement", root / "dev-test"]
    for folder in ("validate", "pr-validate"):
        if (root / folder).is_dir():
            dirs += sorted(d for d in (root / folder).iterdir() if d.is_dir() and ROUND_DIR_RE.match(d.name))
    return [d for d in dirs if d.is_dir()]


def _same_bytes(a, b):
    import filecmp
    try:
        return a.stat().st_size == b.stat().st_size and filecmp.cmp(a, b, shallow=False)
    except OSError:
        return False


def is_copy(target, other):
    """Igaz, ha a `target` artefaktum a másik mappa `other` artefaktumának bájtra azonos,
    HTML-t hordozó másolata (fájl: `.html` / `.htm`; mappa: minden fájlja azonos, és van
    köztük HTML)."""
    if target.is_file():
        return (target.suffix.lower() in HTML_SUFFIXES and other.is_file()
                and _same_bytes(target, other))
    if not (target.is_dir() and other.is_dir()):
        return False
    mine = {p.relative_to(target): p for p in target.rglob("*") if p.is_file()}
    theirs = {p.relative_to(other): p for p in other.rglob("*") if p.is_file()}
    if not mine or set(mine) != set(theirs):
        return False
    if not any(k.suffix.lower() in HTML_SUFFIXES for k in mine):
        return False
    return all(_same_bytes(mine[k], theirs[k]) for k in mine)


def copy_source(cycle, report_dir, rel):
    """A másik fázis-mappa artefaktuma, amelynek a vizsgált artefaktum a másolata — vagy None.
    A vizsgált mappa saját alkönyvtárai (pl. `dev-test/round-NN/`) nem számítanak."""
    here = report_dir.resolve()
    target = report_dir / rel
    for d in phase_dirs(cycle):
        r = d.resolve()
        if r == here or here in r.parents:
            continue
        other = d / rel
        if other.exists() and is_copy(target, other):
            return other
    return None


def parse_phases(section_lines):
    """A deklarált riport-fázisok (TR6). Hiányzó mező → alapérték: `validate`."""
    m = PHASES_RE.search("\n".join(section_lines))
    if not m:
        return list(DEFAULT_PHASES), False
    raw = m.group(1).strip().strip("`")
    parts = [w.strip().strip("`").lower() for w in re.split(r"[,;/ ]+", raw) if w.strip()]
    return [w for w in parts if w in KNOWN_PHASES], True


def normalize_subdir(raw, cycle):
    """A kör-/fázis-mappa háromféle alakját EGY ciklus-relatív alakra hozza (TR5/c).

    Elfogadja a repó-gyökérhez relatív teljes útvonalat, a ciklus-mappához
    relatív `test-report/...` alakot és a puszta fázis-mappát (`validate/round-02`,
    `implement`). Visszaadja: (normalizált, eredeti-volt-e már jó)."""
    parts = [x for x in str(raw).replace("\\", "/").strip("/").split("/") if x and x != "."]
    if cycle.name in parts:                      # repó-gyökér bázis
        parts = parts[parts.index(cycle.name) + 1:]
    if not parts:
        parts = ["test-report"]
    if parts[0] != "test-report":                # test-report bázis (fázis-mappa)
        parts = ["test-report"] + parts
    norm = "/".join(parts)
    return norm, norm == str(raw).replace("\\", "/").strip("/")


def phase_of(report_subdir):
    """A normalizált ciklus-relatív útvonalból a fázis neve
    (`implement` / `validate` / `dev-test`; a `pr-validate` a `validate`-é)."""
    parts = report_subdir.split("/")
    name = parts[1] if len(parts) > 1 else None
    return ROUND_PHASE_ALIASES.get(name, name)


def check_layout(cycle):
    """Idegen mappák a `test-report/` alatt (TR5/c) → [(útvonal, ok), ...].

    Egy idegen mappa sosem elfelejtett bizonyíték, hanem elrontott útvonal-bázis:
    a `test-report/` és a `specs/` nevű gyerek pont a másik két alak beragasztása."""
    root = cycle / "test-report"
    problems = []
    if not root.is_dir():
        return problems
    for entry in sorted(root.iterdir()):
        if entry.is_dir() and entry.name not in ALLOWED_ROOT_DIRS:
            problems.append((entry, _layout_reason(entry.name)))
    for folder in ("validate", "pr-validate"):
        vdir = root / folder
        if vdir.is_dir():
            for entry in sorted(vdir.iterdir()):
                if entry.is_dir() and not ROUND_DIR_RE.match(entry.name):
                    problems.append((entry, _layout_reason(entry.name)))
    return problems


def _layout_reason(name):
    if name == "test-report":
        return (ui("rg_c112"))
    if name == "specs":
        return (ui("rg_c113"))
    return ui("rg_c111")


# Tolerancia a kör kezdetének BECSLÉSÉHEZ (csak `started_at` nélküli, régi köröknél).
# A padló ilyenkor közelítés, ezért egy nappal visszább tesszük: egy kör órák alatt
# lefut, az örökölt artefaktum viszont jellemzően hetekkel/hónapokkal régebbi —
# a hamis pozitív (egy valódi, friss fájl „elavultnak" minősítése) drágább, mint
# egy kihagyott eset, mert a fejlesztő kikapcsolja a kaput.
STALE_TOLERANCE_S = 24 * 3600


def round_reference_time(report_dir):
    """(referencia-idő, honnan) — mikor kezdődött a vizsgált kör (TR7).

    Sorrend:
      1. a kör-mappa `results.json`-jának `started_at` mezője — a `run-tests.py`
         a futás ELEJÉN vett időbélyeg (ez a pontos padló);
      2. `started_at` nélkül (régi kör): `min(results.json mtime, kör-mappa mtime)`
         mínusz egy napos tolerancia — a `results.json` a futás VÉGÉN íródik, tehát
         a saját mtime-ja padlóként a körben keletkezett fájlokat is elavultnak
         minősítené;
      3. ha egyik sem megállapítható → `(None, None)`: a frissesség-check
         **kimarad** (BD6 — nem találgat és nem bukat).
    """
    results = report_dir / "results.json"
    try:
        if results.is_file():
            try:
                data = json.loads(results.read_text(encoding="utf-8"))
                started = data.get("started_at")
                if isinstance(started, (int, float)) and started > 0:
                    return float(started), "results.json `started_at`"
            except (ValueError, OSError):
                pass
            candidates = [results.stat().st_mtime]
            if report_dir.is_dir():
                candidates.append(report_dir.stat().st_mtime)
            return min(candidates) - STALE_TOLERANCE_S, ui("rg_c119")
        if report_dir.is_dir():
            return report_dir.stat().st_mtime - STALE_TOLERANCE_S, ui("rg_c120")
    except OSError:
        pass
    return None, None


def check_artifact(report_dir, rel, since=None):
    """(ok, üzenet) — létezik-e, nem üres-e, és a KÖRBEN keletkezett-e az artefaktum.

    A `since` (TR7) az artefaktum-frissesség padlója: egy előző körből ottmaradt
    fájl a puszta „létezik és nem üres" próbának **megfelel**, tehát a riport
    telinek látszik anélkül, hogy bármi történt volna. Egy éles ciklusban 50
    örökölt REST-napló adott hamis teltséget. `since=None` → a padló kimarad.
    """
    target = report_dir / rel
    pattern = any(ch in rel for ch in "*?[")
    if pattern:
        # Egy glob (`target/surefire-reports/*.xml`) az illesztett fájlokat jelenti — a JUnit-futtatók
        # tesztosztályonként egy fájlt írnak. Legalább egy, nem üres, a körben keletkezett fájl kell.
        matched = [p for p in sorted(report_dir.glob(rel)) if p.is_file()]
        if not matched:
            return False, ui("rg_c114", target=target)
    elif not target.exists():
        return False, ui("rg_c114", target=target)
    if pattern or target.is_dir():
        files = ([p for p in matched if p.stat().st_size > 0] if pattern
                 else [p for p in target.rglob("*") if p.is_file() and p.stat().st_size > 0])
        if not files:
            return False, ui("rg_c121", target=target)
        if since is not None:
            fresh = [p for p in files if p.stat().st_mtime >= since]
            if not fresh:
                return False, (ui("rg_c123", target=target, v1=len(files)))
            files = fresh
        total = sum(p.stat().st_size for p in files)
        return True, ui("rg_c115", target=target, v1=len(files), v2=total // 1024)
    if target.stat().st_size == 0:
        return False, ui("rg_c116", target=target)
    if since is not None and target.stat().st_mtime < since:
        return False, ui("rg_c117", target=target)
    return True, f"ok: {target} ({target.stat().st_size // 1024} KB)"



# ── KT6/b — BIZONYÍTÉK-TŰZFAL ──────────────────────────────────────────
# A `test-runs/` a `/as-run-tests` cikluson kívüli, kényelmi futtatásának
# gyökere. Az ott keletkező eredmény SOHA nem ciklus-bizonyíték: a keret
# bizonyíték-logikája `DoD-NN`/`TS-NN` joinra, TR7 frissességre és RUN1
# kör-lefedettségre épül — egy cikluson kívüli futásnak nincs mihez joinolnia.
# Enélkül az első dolog, amit egy gyengébb modell tenni fog: lefuttatja a
# központi szvitet, és ráállítja ezt a kaput. Ezért a kapu itt `exit 2`-vel
# MEGÁLL, nem FAIL-t ad: ez használati hiba, nem bukott teszt.
CENTRAL_RUN_ROOT = "test-runs"


def check_sandbox_evidence(report_dir):
    """A kör próba-telepítésének bizonyítéka: ha a `results.json` `sandbox` sora lefutott
    (`PASS` / `FAIL`), a kör mappájában ott a `sandbox-log.md`; bukásnál a diagnosztika
    (`sandbox/diag/`) sem üres. A kimondott kimaradás (`NOT_RUN`) okkal áll a sorban."""
    import json
    problems = []
    try:
        entries = json.loads((report_dir / "results.json").read_text(encoding="utf-8")).get("results", [])
    except (OSError, ValueError):
        return problems
    for e in entries:
        if (e.get("kategoria") or "").lower() != "sandbox":
            continue
        status = e.get("status")
        if status in ("PASS", "FAIL") and not (report_dir / "sandbox-log.md").is_file():
            problems.append(("sandbox", "sandbox.sh", "sandbox-log.md"))
        if status == "FAIL":
            diag = report_dir / "sandbox" / "diag"
            if not diag.is_dir() or not any(diag.iterdir()):
                problems.append(("sandbox", "sandbox.sh diag", "sandbox/diag/"))
            elif not (diag / "deploy-snapshot.md").is_file():
                problems.append(("sandbox", "sandbox.sh diag", "sandbox/diag/deploy-snapshot.md"))
        if status == "NOT_RUN" and not e.get("kimaradas"):
            problems.append(("sandbox", "—", ui("rg_c124")))
    return problems


def check_dev_deploy_evidence(report_dir):
    """A kör dev deployjának bizonyítéka: ha a `results.json` `dev-deploy` sora lefutott
    (`PASS` / `FAIL` / `ENV`), a kör mappájában ott a `dev-deploy/dev-deploy.md` és a deploy
    kimenete (`dev-deploy/deploy.log`, a bukott előfeltétel-ellenőrzésnél a `precheck.log`). A
    kimondott kimaradás (`NOT_RUN`) okkal áll a sorban."""
    import json
    problems = []
    try:
        entries = json.loads((report_dir / "results.json").read_text(encoding="utf-8")).get("results", [])
    except (OSError, ValueError):
        return problems
    for e in entries:
        if (e.get("kategoria") or "").lower() != "dev-deploy":
            continue
        status = e.get("status")
        out = report_dir / "dev-deploy"
        if status in ("PASS", "FAIL", "ENV"):
            if not (out / "dev-deploy.md").is_file():
                problems.append(("dev-deploy", "run-tests.py --dev-deploy", "dev-deploy/dev-deploy.md"))
            if not ((out / "deploy.log").is_file() or (out / "precheck.log").is_file()):
                problems.append(("dev-deploy", "run-tests.py --dev-deploy", "dev-deploy/deploy.log"))
        if status == "NOT_RUN" and not e.get("kimaradas"):
            problems.append(("dev-deploy", "—", ui("rg_c124")))
    return problems


def check_deploy_skip(report_dir):
    """A `dev-test` mappa kihagyott deployja (a `09` 3/a harmadik választása, a
    `run-tests.py --deploy-skip` sora a `dev-test-report.md` legutolsó kísérlet-blokkjában): a
    deploy kimenete (`deploy.log`) ilyenkor nem kell, de a kihagyás sora az okkal igen, és a
    dev-teszt bizonyítéka (a táblázat sorai) ugyanúgy. A korábbi, régi nevű riport-fájl nem számít.
    Visszaad: (kihagyott-e, hibák)."""
    from doc_parsers import DEPLOY_SKIP_MARK, dev_test_report_path, last_dev_test_attempt
    report = dev_test_report_path(report_dir)
    if report_dir.name != "dev-test" or not report.is_file():
        return False, []
    text = report.read_text(encoding="utf-8", errors="replace")
    last = last_dev_test_attempt(text)
    block = text[last[1]:last[2]] if last else ""
    if DEPLOY_SKIP_MARK not in block:
        return False, []
    label = re.escape(ui("ds_skip_reason"))
    problems = []
    if not re.search(label + r":\s*[^\s·|]", block):
        problems.append(("dev-test", "deploy-skip", ui("rg_c122", v1=ui('ds_skip_reason'))))
    print(ui("rg_deploy_skipped"))
    return True, problems


def check_user_skip(report_dir):
    """A dev-teszt kihagyása környezeti hiba után (a `09` 3/a negyedik választása, a
    `run-tests.py --dev-test-attempt … --user-skip` blokkja): ha a `dev-test-report.md` legutolsó
    kísérlet-blokkja `<!-- user-skip -->` jelölős, a dev-teszt artefaktumai nem kellenek, az ok és
    a hibaleírás linkje igen. A jelölőre épít, nem a fejléc szövegére. → None (nem ez az ág), vagy a
    kilépő kód (0 / 1)."""
    from doc_parsers import USER_SKIP_MARK, dev_test_report_path, last_dev_test_attempt
    report = dev_test_report_path(report_dir)
    if report_dir.name != "dev-test" or not report.is_file():
        return None
    text = report.read_text(encoding="utf-8", errors="replace")
    last = last_dev_test_attempt(text)
    block = text[last[1]:last[2]] if last else ""
    if USER_SKIP_MARK not in block:
        return None
    reason = re.search(re.escape(ui("ds_skip_reason")) + r":\s*([^·|\n]*[^\s·|])", block)
    link = re.search(r"\]\((failed-validation-\d+\.md)\)", block)
    print(ui("rg_user_skipped", reason=(reason.group(1).strip() if reason else "—")))
    problems = []
    if not reason:
        problems.append(ui("rg_c122", v1=ui("ds_skip_reason")))
    if not link or not (report_dir / link.group(1)).is_file():
        problems.append(ui("rg_user_skip_no_link"))
    if problems:
        print(ui("rg_failed"))
        for p_ in problems:
            print(f"  ✗ dev-test (user-skip) → {p_}")
        return 1
    print(ui("rg_user_skip_ok"))
    return 0


def check_deploy_snapshot(report_dir, conventions_text):
    """A `dev-test` mappa telepítési bukásánál a diagnosztika pillanatképe: ha a
    `Hiba-diagnosztika` parancs ki van töltve és lefutott (`diagnostics.log`), a
    `deploy-snapshot.md` kötelező (bukás); ha nincs kitöltve, figyelmeztetés."""
    if report_dir.name != "dev-test" or not (report_dir / "rollback.log").is_file():
        return [], []
    try:
        from doc_parsers import deploy_state
        diag_cmd = deploy_state(conventions_text)["diagnostics"]
    except Exception:          # noqa: BLE001
        diag_cmd = None
    if not diag_cmd:
        return [], [ui("rg_c118")]
    if not (report_dir / "deploy-snapshot.md").is_file():
        return [("dev-test", "Hiba-diagnosztika", "deploy-snapshot.md")], []
    return [], []


def reject_central_run(raw, flag):
    """`True`, ha a kapott útvonal a `test-runs/` fa alá mutat."""
    parts = [x for x in str(raw or "").replace("\\", "/").strip("/").split("/")
             if x and x != "."]
    if not parts or CENTRAL_RUN_ROOT not in parts:
        return False
    print(ui("rg_central_run_root", flag=flag, CENTRAL_RUN_ROOT=CENTRAL_RUN_ROOT, raw=raw), file=sys.stderr)
    return True


def _force_utf8_output():
    """Windows-kompatibilitás: a konzol örökölt kódlapja (cp852 / cp1250 / cp1252)
    nem tudja megjeleníteni a kimenet tipográfiai és ékezetes karaktereit (—, →, ő, ű),
    és a `print()` ilyenkor `UnicodeEncodeError`-t dob. Ez azért veszélyes, mert a
    kivétel AZUTÁN keletkezne, hogy a szkript a fájlműveletet már elvégezte: a hívó
    ágens hibás kilépő kódot látna egy sikeres művelet után. Ezért a kimenetet
    UTF-8-ra kapcsoljuk, hibatűrő módban (Python 3.7+; régebbin csendben kimarad)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

def main():
    _force_utf8_output()
    parser = argparse.ArgumentParser(description=doc(__doc__, "rg_doc"),
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("conventions", help=ui("rg_h108"))
    parser.add_argument("cycle_dir", help=ui("rg_h109"))
    parser.add_argument("--report-subdir", default="test-report",
                        help=ui("rg_h110"))
    parser.add_argument("--phases", action="store_true",
                        help=ui("rg_h111"))
    args = parser.parse_args()

    if reject_central_run(args.report_subdir, "--report-subdir"):
        return 2

    conv = Path(args.conventions)
    if not conv.exists():
        print(ui("rg_no_file", conv=conv), file=sys.stderr)
        return 2
    cycle = Path(args.cycle_dir)
    if not cycle.is_dir():
        print(ui("rg_no_cycle_dir", cycle=cycle), file=sys.stderr)
        return 2
    # A dev-teszt kihagyása környezeti hiba után: a dev-teszt artefaktumai nem kellenek — a
    # „nincs mit futtatni” `kihagyva` blokkra a mai szabály marad (ott nincs jelölő).
    skip_code = check_user_skip(cycle / normalize_subdir(args.report_subdir, cycle)[0])
    if skip_code is not None:
        return skip_code

    # Az el nem döntött (`undecided`) teszt-riport: a kapu nem talál ki helyette értéket.
    from doc_parsers import stop_if_undecided
    if stop_if_undecided("test_report", conv):
        return 2
    section = extract_section(conv.read_text(encoding="utf-8"))
    if section is None:
        print(ui("rg_no_section", conv=conv, p_SEC_REPORTING=_SEC_REPORTING), file=sys.stderr)
        return 2

    flag = REQUIRED_FLAG_RE.search("\n".join(section))
    if flag and flag.group(1).lower() in {"nem", "no", "false"}:
        print(ui("rg_not_required"))
        return 0

    base = PATH_BASE_RE.search("\n".join(section))
    base_value = base.group(1).lower() if base else None
    if base_value is None:
        print(
            ui("rg_migration_guard", p_SEC_REPORTING=_SEC_REPORTING, p_F_PATH_BASE=_F_PATH_BASE, conv=conv, p_F_REQUIRED=_F_REQUIRED),
            file=sys.stderr,
        )
        return 2
    phases, phases_declared = parse_phases(section)
    if args.phases:
        print(" ".join(phases) if phases else ui("rg_no_report_phase"))
        if not phases_declared:
            print(ui("rg_note_no_phases", p_F_PHASES=_F_PHASES, v1=' '.join(DEFAULT_PHASES)))
        return 0

    subdir, unchanged = normalize_subdir(args.report_subdir, cycle)
    if not unchanged:
        print(ui("rg_note_subdir", report_subdir=args.report_subdir, subdir=subdir))
    args.report_subdir = subdir

    if base_value in BASE_FLAT:
        args.report_subdir = "test-report"
        print(ui("rg_note_flat", p_F_PATH_BASE=_F_PATH_BASE))
    elif base_value not in BASE_ROUND:
        print(ui("rg_unknown_base", p_F_PATH_BASE=_F_PATH_BASE, base_value=base_value), file=sys.stderr)
        return 2

    phase = phase_of(args.report_subdir)
    if base_value in BASE_ROUND and phase and phase not in phases:
        print(ui("rg_not_report_phase", phase=phase, p_F_PHASES=_F_PHASES, v1=' '.join(phases) or '—'))
        return 0

    header, rows, bad_rows = parse_table(section)
    if not rows and not bad_rows:
        print(ui("rg_no_table", p_SEC_REPORTING=_SEC_REPORTING, p_F_REQUIRED=_F_REQUIRED), file=sys.stderr)
        return 2
    found = header_problem(header)
    if found is not None:
        print(ui("rg_bad_header", p_SEC_REPORTING=_SEC_REPORTING, conv=conv, found=found,
                 run_cats=fld("f_run_categories")), file=sys.stderr)
        return 2
    if bad_rows:
        print(ui("rg_bad_row", p_SEC_REPORTING=_SEC_REPORTING, conv=conv,
                 rows="\n".join(f"  {r}" for r in bad_rows)), file=sys.stderr)
        return 2
    if table_is_old(rows):
        print(ui("rg_old_table", p_SEC_REPORTING=_SEC_REPORTING, conv=conv), file=sys.stderr)
        return 2

    report_dir = cycle / args.report_subdir
    print(ui("rg_title", report_dir=report_dir))
    # A lefutott kategóriák a kör saját mappájából (a lapos, régi alapnál is a megadott
    # kör-mappából, nem a `test-report/` gyökeréből).
    results_dir = cycle / subdir
    ran = ran_categories(results_dir)
    if ran is None:
        print(ui("rg_no_results", path=results_dir / "results.json"))
        return 1
    print(ui("rg_ran", cats=", ".join(sorted(ran)) or "—"))
    since, since_from = round_reference_time(report_dir)
    if since is None:
        print(ui("rg_freshness_skipped"))
    else:
        print(ui("rg_freshness_floor", since_from=since_from, v1=datetime.fromtimestamp(since).strftime('%Y-%m-%d %H:%M')))
    # a tervezett (`planned`) riport-sor, amelynek kategóriája a körben lefutott: a build még nincs kész
    planned = [f"`{k}`" for k, fut, _e, par, _a in rows
               if planned_command(par) is not None and row_required(run_categories(fut), ran)]
    if planned:
        from lang_keys import commands
        print(ui("rg_planned", rows=", ".join(planned), cmd=commands("/as-project-setup test-report")),
              file=sys.stderr)
        return 1
    failures = []
    checked = declared = 0
    for kategoria, futtatasi, eszkoz, _parancs, artefakt in rows:
        if artefakt.lower() in EMPTY_VALUES:
            print(ui("rg_no_artifact", kategoria=kategoria, eszkoz=eszkoz))
            continue
        declared += 1
        cats = run_categories(futtatasi)
        if not row_required(cats, ran):
            print(ui("rg_row_skipped", kategoria=kategoria, eszkoz=eszkoz, cats=", ".join(sorted(cats))))
            continue
        checked += 1
        ok, msg = check_artifact(report_dir, artefakt, since=since)
        if ok:
            source = copy_source(cycle, report_dir, artefakt)
            if source is not None:
                print(ui("rg_copy", kategoria=kategoria, eszkoz=eszkoz, artefakt=artefakt, other=source))
                failures.append((kategoria, eszkoz, ui("rg_copy_short", artefakt=artefakt)))
                continue
        print(f"  - {kategoria} ({eszkoz}): {msg}")
        if not ok:
            failures.append((kategoria, eszkoz, artefakt))

    for item in check_sandbox_evidence(report_dir) + check_dev_deploy_evidence(report_dir):
        print(ui("rg_missing", v1=item[0], v2=item[1], v3=item[2]))
        failures.append(item)
    _skipped, skip_fail = check_deploy_skip(report_dir)
    for item in skip_fail:
        print(ui("rg_missing", v1=item[0], v2=item[1], v3=item[2]))
        failures.append(item)
    snap_fail, snap_warn = check_deploy_snapshot(report_dir, conv.read_text(encoding="utf-8"))
    for item in snap_fail:
        print(ui("rg_missing", v1=item[0], v2=item[1], v3=item[2]))
        failures.append(item)
    for w in snap_warn:
        print(f"  ⚠ {w}")

    if not declared:
        print(ui("rg_all_empty", p_F_REQUIRED=_F_REQUIRED), file=sys.stderr)
        return 2

    layout = check_layout(cycle) if base_value in BASE_ROUND else []
    if layout:
        print(ui("rg_foreign_dir"))
        for path, reason in layout:
            print(f"  ✗ {path}  ← {reason}")
        print(ui("rg_foreign_todo"))

    if failures:
        print(ui("rg_failed"))
        for kategoria, eszkoz, artefakt in failures:
            print(f"  ✗ {kategoria} ({eszkoz}) → {artefakt}")
        print(ui("rg_failed_todo", p_SEC_REPORTING=_SEC_REPORTING, report_dir=report_dir))
        return 1
    if layout:
        return 1

    if not checked:
        print(ui("rg_none_required", cats=", ".join(sorted(ran)) or "—"))
        return 0
    print(ui("rg_ok", checked=checked))
    return 0


if __name__ == "__main__":
    sys.exit(main())
