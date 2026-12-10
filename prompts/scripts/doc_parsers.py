#!/usr/bin/env python3
"""Közös parser-modul a tervezési dokumentumokhoz — a kapuk és a futtatók EGY
olvasója.

Miért kell: a `run-tests.py` és az `analyze-gate-check.py` ugyanazt a gépi
futtatási táblát két külön parserrel olvasta, és egy escape-elt pipe-ot
(`\\|`, egy `curl … | jq …` parancs-cellában) különböző cellahatárnak látott:
a kapu helyesen egy cellát, a futtató kettőt — az oszlopok csendben
elcsúsztak. Ezért a tábla bontása, a cellák `;`-darabolása és a cellák
statikus ellenőrzése (lint) itt él, és minden olvasó innen importál.

Tartalom:
  · `section_body`, `parse_ts_blocks`, `ts_step_rows`, `ts_expected_results` —
    a terv szakaszai és `TS-NN` forgatókönyvei (a kapu, a `contract-guard.py`
    és a `drift-check.py` közös olvasója); `ts_scenarios` — ugyanezek mezőkre és
    lépésekre bontva, nyelvfüggetlen kulcsokkal (a `plugin-run.py` bemenete);
  · `dod_key`, `dod_rows` — a spec `DoD-NN` sorai;
  · `parse_drift_file`, `cycle_drifts` — a drift-fájlok (`spec-drift-NN.md`,
    `plan-drift-NN.md`, a `tasks.md` `## drift-NN` szekciói);
  · `split_cells`, `strip_cell`, `parse_matrix` — a gépi futtatási tábla;
  · `lld_pointer`, `knowledge_base_pointer`, `confluence_publish_target` — a `conventions.md`
    `## Projekt referenciák` szakaszának mutatói (az LLD, a céges tudásbázis, a közzétételi cél);
  · `cycle_sources` — a ciklus forrásfájlja (`cycle-sources.md`): a *Jira-jegyek* és a
    *Megadott oldalak* táblája (a `jira` plugin, a forrás-pontok és a fázisok közös olvasója);
  · `split_commands` — egy cella parancsai `;` mentén, idézőjel-tudatosan;
  · `lint_run_table` — a cellák statikus ellenőrzése futtatás nélkül
    (`G1`–`G6`, `S1`), a tábla MINDEN során, fázis-szűrés nélkül;
  · `cell_variables` — a cellák `${VAR}` / `$VAR` hivatkozásai;
  · `read_review_and_merge`, `flag_on`, `pr_submission` — a `conventions.md`
    `## Review and merge` szekciója (a `cycle-status.py`, az `analyze-gate-check.py`,
    és a `phase-close.py` közös olvasója);
  · `support_code`, `support_code_globs`, `support_code_errors` — a `conventions.md`
    `## Tesztelési segédkód` táblája; `conventions_changed_outside` — két `conventions.md`
    szakaszonkénti összevetése (a termék-változás döntésének bemenete, `run-tests.py`
    `cycle_product_change`).

A lint szabályai:
  biztos (kötelező javítás):
    G1  backtick-maradvány a cellában (a cella belsejében magyarázat áll)
    G2  önálló zárójel — zárójeles megjegyzés a parancs mellett
    G6  a sor cellaszáma eltér a fejlécétől (elcsúszott oszlopok)
    S1  a cella nem érvényes shell-parancs (`sh -n`; Windowson a `shlex`
        hibája helyettesíti)
    G7  Sonar-parancs a gépi tesztfuttatási táblában (`sonar`, `sonar-scanner`,
        `sonar:sonar`, `-Dsonar.…`) — a Sonar egy plugin-példány (`sonar-local`,
        `sonar-remote`), a tesztfuttatásba nem kerül
  heurisztika (javaslat):
    G3  idézőjelen kívüli ékezetes szó (útvonalnak látszó token nem számít)
    G4  stopszó (`zöld`, `kész`, `pl.`, `green`, `ready` …)
    G5  az első token nem parancs (szöveg-szó, pl. `pl.`)
"""

import os
import re
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

from lang_keys import commands, fld, sec, st, ui

TABLE_ROW_RE = re.compile(r"^\|(?!\s*-)(.+)\|\s*$")
SEPARATOR_ROW_RE = re.compile(r"^\|[\s:|-]+\|$")
# Másodlagos fejléc-felismerés: elválasztó sor NÉLKÜL, kézzel írt táblákra.
HEADER_FIRST_CELL_WORDS = ("kategória", "kategoria", "category")
EMPTY = ("", "-", "—", "n/a", "na", "nincs")
CELL_SPLIT_RE = re.compile(r"(?<!\\)\|")

# A cellák, amelyeket parancsként futtatunk — a lint ezeket nézi.
COMMAND_CELLS = ("elokeszites", "elofeltetel", "parancs", "takaritas")
# Az opcionális `Előkészítés` oszlop fejléce mindkét projekt-nyelven (nyelvfüggetlenül
# felismerve — a tábla a projekt nyelvén áll, a kulcs-szelet csak az egyiket ismeri).
PREP_HEADER_WORDS = ("előkészítés", "elokeszites", "preparation")
# Az opcionális `Munkakönyvtár` oszlop (a `9`-es formátum): a sor parancsai innen futnak
# (a repó gyökeréhez képest; üres = a gyökér). Ugyanúgy a fejlécéből, nyelvfüggetlenül.
WORKDIR_HEADER_WORDS = ("munkakönyvtár", "munkakonyvtar", "working directory", "workdir")

# A még meg nem épített build sora: `planned — <a tervezett parancs>` — az első ciklus
# építi meg, és írja át a valódi parancsra. A próba nem fut rá; a `07` / `09` megáll rajta.
PLANNED_RE = re.compile(r"^\s*`?planned`?\s*(?:[—–-]+\s*(?P<cmd>.*?))?\s*$", re.IGNORECASE)


def planned_command(value):
    """A `planned — <parancs>` cella tervezett parancsa (lehet üres szöveg), vagy None, ha a cella nem
    tervezett."""
    v = (value or "").strip()
    if v.startswith("`") and v.endswith("`") and v.count("`") == 2:
        v = v[1:-1]
    m = PLANNED_RE.match(v)
    if not m:
        return None
    return (m.group("cmd") or "").strip().strip("`")


def row_workdir(row, repo="."):
    """A sor munkakönyvtára: `<repo>/<cella>`, vagy a repó gyökere (üres cella)."""
    from pathlib import Path as _P
    wd = (row.get("munkakonyvtar") or "").strip().strip("`")
    return _P(repo) / wd if wd and wd.lower() not in EMPTY else _P(repo)


# A `Környezet` cella lokális szavai — egy helyen (a futtató és a terv kapuja is innen olvas).
LOCAL_ENV_WORDS = {"lokális", "lokalis", "local", "localhost", "helyi", "—", "-", "n/a", "na"}


def env_words(value):
    """A `Környezet` cella szavai (a `[,;/+ ]` mentén, kisbetűvel)."""
    v = (value or "").strip().lower().strip("`*")
    return [w for w in re.split(r"[,;/+ ]+", v) if w]


def env_is_local(value, empty_is_local=True):
    """A sor kizárólag lokális-e: minden szava a `LOCAL_ENV_WORDS`-ben áll. Az üres cella a
    hívó szerint: a futtató lokálisnak veszi (`empty_is_local=True`), a terv kapuja nem."""
    words = env_words(value)
    if not words:
        return empty_is_local
    return all(w in LOCAL_ENV_WORDS for w in words)


def dev_test_env_local(value):
    """Egy `dev-test` fázisú sor környezete hibás-e: a dev-teszt csak a telepített példány
    ellen futhat, ezért a cella nem lehet üres, és EGYETLEN szava sem lehet lokális (a vegyes
    `lokális + remote` alak is hiba). → a hibás szavak listája (üres cellánál `["—"]`), vagy []."""
    words = env_words(value)
    if not words:
        return ["—"]
    return [w for w in words if w in LOCAL_ENV_WORDS]


def split_cells(row_body):
    """Markdown-táblasor cellái. A `\\|` ESCAPE-elt függőleges vonal (tipikusan
    shell-pipe egy parancs-cellában) nem cellahatár: `|`-ként marad a cellában."""
    return [c.replace("\\|", "|").strip() for c in CELL_SPLIT_RE.split(row_body)]


def strip_cell(cell):
    return cell.strip().strip("`").strip()


def _has_run_table_header(block):
    """Van-e a blokkban fejléces (elválasztó sorral követett), legalább 8 oszlopos
    tábla — a gépi futtatási tábla alakja."""
    lines = [l.strip() for l in block.splitlines()]
    for i, line in enumerate(lines):
        if i > 0 and SEPARATOR_ROW_RE.match(line) and TABLE_ROW_RE.match(lines[i - 1]):
            if len(split_cells(TABLE_ROW_RE.match(lines[i - 1]).group(1))) >= 8:
                return True
    return False


def _run_table_block(text, section):
    """(a tábla blokkja, a blokk első sorának 1-alapú sorszáma) vagy (None, 0)."""
    m = re.search(r"^#+\s*" + re.escape(section) + r".*$", text, re.MULTILINE | re.IGNORECASE)
    if not m:
        return None, 0
    tail_start = m.end()
    tail = text[tail_start:]
    nxt = re.search(r"^#+\s", tail, re.MULTILINE)
    block_start, block = tail_start, (tail[: nxt.start()] if nxt else tail)
    if not any(TABLE_ROW_RE.match(l.strip()) for l in block.splitlines()):
        # A tábla a szekció egy ALFEJEZETÉBEN is állhat (a `conventions.md`
        # sablonja: `## Teszt-futtatás` → `### Projekt-szintű futtatási tábla`).
        # A szekció határán (azonos vagy magasabb szintű címsor) túl nem keres.
        level = len(m.group(0)) - len(m.group(0).lstrip("#"))
        for sub in re.finditer(r"^(#+)\s.*$", tail, re.MULTILINE):
            if len(sub.group(1)) <= level:
                break
            rest = tail[sub.end():]
            nxt2 = re.search(r"^#+\s", rest, re.MULTILINE)
            candidate = rest[: nxt2.start()] if nxt2 else rest
            if _has_run_table_header(candidate):
                block_start, block = tail_start + sub.end(), candidate
                break
    return block, text.count("\n", 0, block_start) + 1


def parse_matrix(text, section=None, with_meta=False):
    """A gépi futtatási tábla sorai dict-ként. Üres lista = nincs tábla.

    A `section` a tábla szekció-címsora; alapból a plan `Gépi futtatási tábla`
    szekciója. A `conventions.md` projekt-szintű táblája ugyanezzel az
    oszlop-sémával él, ezért ugyanez a parser olvassa.

    `with_meta=True` mellett minden sor kap egy `_sor` (a dokumentum 1-alapú
    sorszáma), egy `_cellak` (a sor cellaszáma) és egy `_fejlec` (a fejléc
    cellaszáma, vagy None) kulcsot — a lint ebből dolgozik. A sorrend és a
    kiszűrt sorok a két módban azonosak."""
    if section is None:
        section = sec("machine_run_table")
    block, first_line = _run_table_block(text, section)
    if block is None:
        return []
    # A fejléc az a sor, amelyet KÖZVETLENÜL elválasztó sor követ — nyelvfüggetlen.
    lines = [l.strip() for l in block.splitlines()]
    header_idx = None
    for i, line in enumerate(lines):
        if SEPARATOR_ROW_RE.match(line) and i > 0 and TABLE_ROW_RE.match(lines[i - 1]):
            header_idx = i - 1
            break
    header_cells = ([strip_cell(c) for c in split_cells(TABLE_ROW_RE.match(lines[header_idx]).group(1))]
                    if header_idx is not None else [])
    header_len = len(header_cells) if header_idx is not None else None
    # Az opcionális `Előkészítés` oszlop a tábla VÉGÉN, a fejlécéből felismerve (a régi,
    # kilenc oszlopos tábla érvényes marad, a régi jelentéssel). A pozíció szerinti
    # olvasók (a `Fázis` a 9. cella) így változatlanok.
    prep_idx = next((i for i, h in enumerate(header_cells)
                     if i >= 9 and h.strip().lower() in PREP_HEADER_WORDS), None)
    wd_idx = next((i for i, h in enumerate(header_cells)
                   if i >= 9 and h.strip().lower() in WORKDIR_HEADER_WORDS), None)

    rows = []
    for i, line in enumerate(lines):
        if header_idx is not None and i == header_idx:
            continue
        mm = TABLE_ROW_RE.match(line)
        if not mm:
            continue
        cells = [strip_cell(c) for c in split_cells(mm.group(1))]
        if not cells or cells[0].lower() in HEADER_FIRST_CELL_WORDS:
            continue
        n_cells = len(cells)
        while len(cells) < 9:
            cells.append("")
        row = {
            "kategoria": cells[0],
            "tipus": cells[1].lower(),
            "elofeltetel": cells[2],
            "parancs": cells[3],
            "eredmeny": cells[4],
            "formatum": (cells[5] or "junit").lower(),
            "takaritas": cells[6],
            "kornyezet": cells[7],
            "fazis": cells[8].strip().lower().strip("`*"),
            "elokeszites": cells[prep_idx] if prep_idx is not None and prep_idx < len(cells) else "",
            "_has_prep": prep_idx is not None,
            "munkakonyvtar": cells[wd_idx] if wd_idx is not None and wd_idx < len(cells) else "",
        }
        row["planned"] = planned_command(row["parancs"])
        if with_meta:
            row["_sor"] = first_line + i
            row["_cellak"] = n_cells
            row["_fejlec"] = header_len
        rows.append(row)
    return [r for r in rows if r["kategoria"] and r["parancs"] not in EMPTY]


def is_empty(value):
    return (value or "").strip().lower() in EMPTY


# ── markdown-szerkezet: szakaszok, forgatókönyvek, DoD ─────────────────────

HEADING_RE = re.compile(r"^(#{2,4})\s+(.*)$")
MD_ROW_RE = re.compile(r"^\s*\|(.+)\|\s*$")
MD_SEPARATOR_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
PLACEHOLDER_CELL_RE = re.compile(r"^\s*(_.*_|\.\.\.|—|-{1,3}|<.*>)\s*$")


def section_body(text, title_substr, exclude=None):
    """Egy címsor (`##`–`####`) törzse a következő, azonos vagy magasabb szintű
    címsorig. A kódblokkon belüli `###` sor nem címsor. Az `exclude` címrészletet hordozó
    címsor nem találat (a `HTTP-kivételek` a `HTTP-kivételek (teszt)` címében is benne áll)."""
    lines = text.splitlines()
    start = level = None
    in_fence = False
    for i, line in enumerate(lines):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING_RE.match(line)
        if not m:
            continue
        if start is None:
            if title_substr in m.group(2) and not (exclude and exclude in m.group(2)):
                start, level = i + 1, len(m.group(1))
            continue
        if len(m.group(1)) <= level:
            return "\n".join(lines[start:i])
    if start is None:
        return ""
    return "\n".join(lines[start:])


# A hatókör-címke (`[local]`/`[remote]`) OPCIONÁLIS a regexben, mert a régi
# tervek nem hordozzák — a meglétét a kapu méri, nem a parse. A címke
# nyelvfüggetlen literál; a kis/nagybetű-tűrés CSAK a címkére szól.
TS_HEADING_RE = re.compile(
    r"^#{3,5}\s*(TS-(\d+))\s*(?:\[(?i:(local|remote))\])?\s*[—–-]\s*(.+?)\s*$")


def parse_ts_blocks(plan_text):
    """A `Teszt-forgatókönyvek` szekció `TS-NN` blokkjai → [{id, num, scope, cim, lines}].

    A `scope` a fejléc hatókör-címkéje (`"local"` / `"remote"`), címke nélkül `None`."""
    body = section_body(plan_text, sec("plan_test_scenarios"))
    blocks, cur, level = [], None, 0
    in_fence = False
    for line in body.splitlines():
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
        m = None if in_fence else TS_HEADING_RE.match(line.strip())
        if m:
            cur = {"id": m.group(1), "num": int(m.group(2)),
                   "scope": (m.group(3) or "").lower() or None,
                   "cim": m.group(4), "lines": []}
            level = len(line.strip()) - len(line.strip().lstrip("#"))
            blocks.append(cur)
            continue
        if cur is not None and not in_fence and re.match(r"^#{1,6}\s", line.strip()):
            # a blokk az azonos vagy magasabb szintű, nem `TS-NN` címsorig tart — a
            # szakasz egy későbbi alfejezete (pl. a közös előkészítés) már nem a blokké
            hashes = len(line.strip()) - len(line.strip().lstrip("#"))
            if hashes <= level:
                cur = None
                continue
        if cur is not None:
            cur["lines"].append(line)
    return blocks


def _first_table(lines):
    """(fejléc-cellák, adatsorok) a blokk ELSŐ táblájából; a sablonsorok nélkül."""
    header, rows, seen_separator, prev = [], [], False, None
    for line in lines:
        m = MD_ROW_RE.match(line)
        if not m:
            if rows:
                break
            prev = None
            continue
        if MD_SEPARATOR_RE.match(line):
            seen_separator = True
            header = split_cells(prev.group(1)) if prev is not None else []
            continue
        prev = m
        if not seen_separator:
            continue
        cells = split_cells(m.group(1))
        if cells and all(PLACEHOLDER_CELL_RE.match(c) or not c for c in cells):
            continue
        rows.append(cells)
    return header, rows


def ts_step_rows(lines):
    """A blokk ELSŐ táblájának adatsorai. A sablonsorokat kihagyja."""
    return _first_table(lines)[1]


def ts_expected_results(block):
    """Egy `TS-NN` blokk lépés-táblájának `Elvárt eredmény` oszlopa, soronként.
    Ha a fejlécben nincs ilyen oszlop, az utolsó oszlop számít."""
    header, rows = _first_table(block["lines"])
    want = fld("f_expected_result").lower()
    col = next((i for i, h in enumerate(header) if h.strip("*` ").lower() == want), None)
    out = []
    for cells in rows:
        idx = col if col is not None and col < len(cells) else len(cells) - 1
        out.append(cells[idx].strip() if cells else "")
    return out


def _ts_field(lines, key):
    """Egy `**<mező>:** <érték>` sor értéke a blokkban (az első előfordulás), vagy ""."""
    pat = re.compile(r"^\s*\*\*" + re.escape(fld(key)) + r":?\*\*:?\s*(.*)$")
    for line in lines:
        m = pat.match(line)
        if m:
            return m.group(1).strip()
    return ""


def _ts_col(header, names, default):
    want = [n.lower() for n in names]
    for i, h in enumerate(header):
        if h.strip("*` ").lower() in want:
            return i
    return default


def ts_scenarios(plan_text):
    """A terv `TS-NN` forgatókönyvei nyelvfüggetlen kulcsokkal (a pluginok bemenete):
    [{id, scope, name, dods, what, prerequisite, cleanup, steps: [{step, call, expected}]}].

    A `parse_ts_blocks` blokkjaira épül; a mezőket a projekt nyelvén olvassa (`fld`), a
    lépés-tábla oszlopait a fejléc szerint (`f_step`, `f_expected_result`; a hívás oszlopa a
    kettő között), fejléc nélkül a sablon sorrendje szerint (`#`, lépés, hívás, elvárt)."""
    out = []
    for b in parse_ts_blocks(plan_text):
        name = re.sub(r"\s*\((?:\s*DoD-[^)]*)\)\s*$", "", b["cim"]).strip()
        header, rows = _first_table(b["lines"])
        n = len(header) or (len(rows[0]) if rows else 0)
        first = 1 if n >= 4 else 0
        i_step = _ts_col(header, [fld("f_step")], first)
        i_exp = _ts_col(header, [fld("f_expected_result")], n - 1 if n else 0)
        i_call = i_step + 1 if i_step + 1 < i_exp else None
        steps = []
        for cells in rows:
            def cell(i):
                return cells[i].strip() if i is not None and i < len(cells) else ""
            steps.append({"step": cell(i_step), "call": cell(i_call), "expected": cell(i_exp)})
        out.append({"id": b["id"], "scope": b["scope"], "name": name,
                    "dods": DOD_ID_RE.findall(b["cim"]),
                    "what": _ts_field(b["lines"], "f_what_we_test"),
                    "prerequisite": _ts_field(b["lines"], "f_prerequisite"),
                    "cleanup": _ts_field(b["lines"], "f_cleanup"),
                    "steps": steps})
    return out



TG_HEAD_RE = re.compile(r"^###\s+(TG-\d+)\b\s*[—–-]?\s*(.*)$")
TS_ID_RE = re.compile(r"\bTS-\d+\b")
TI_ID_RE = re.compile(r"\bTI-(?:[A-Z][A-Z0-9]*-)+?\d{4}\b")  # a leltár azonosítója (doc_parsers.TI_PATTERN)


def manual_test_groups(text):
    """A `manual-test-plan.md` gépi adatai (a pluginok bemenete):
    {status, environment: [{component, startup}], groups: [{id, name, dods, ts, tl, what,
    prerequisite, cleanup, auto_covered, steps: [{step, call, expected}], http: [<a ```http blokkok szövege>]}]}.

    A csoport fejléce `### TG-NN — <név>  (DoD-NN[, …][ · TS-NN[, …]][ · TI-<PREFIX>-NNNN[, …]])`; a csoport
    a következő `###`/`##` címsorig tart (a `Nem kézzel tesztelhető` alszakasz nem csoport). A
    mezőket és a lépés-tábla oszlopait a projekt nyelvén olvassa, mint a `ts_scenarios`."""
    lines = text.splitlines()
    status = ""
    pat = re.compile(r"^\s*\*\*" + re.escape(fld("f_status")) + r":?\*\*:?\s*(.*)$")
    for line in lines[:15]:
        m = pat.match(line)
        if m:
            status = m.group(1).strip()
            break
    env = []
    env_lines = section_body(text, sec("mt_environment")).splitlines()
    header, rows = _first_table(env_lines)
    i_start = _ts_col(header, [fld("f_startup")], 3)
    for cells in rows:
        comp = cells[0].strip() if cells else ""
        if comp and comp not in ("...", "…"):
            env.append({"component": comp, "startup": cells[i_start].strip() if i_start < len(cells) else ""})
    groups, cur, fence, in_fence = [], None, None, False
    for line in lines:
        if re.match(r"^\s*(```|~~~)", line):
            if cur is not None:
                if not in_fence and line.strip().lower().lstrip("`~") == "http":
                    fence = []
                elif in_fence and fence is not None:
                    cur["http"].append("\n".join(fence))
                    fence = None
            in_fence = not in_fence
            continue
        if in_fence:
            if fence is not None:
                fence.append(line)
            elif cur is not None:
                cur["lines"].append(line)
            continue
        m = TG_HEAD_RE.match(line)
        if m:
            cur = {"id": m.group(1), "head": m.group(2), "lines": [], "http": []}
            groups.append(cur)
            continue
        if HEADING_RE.match(line):
            cur = None
            continue
        if cur is not None:
            cur["lines"].append(line)
    out = []
    for g in groups:
        refs = re.search(r"\(([^()]*)\)\s*$", g["head"])
        ref_text = refs.group(1) if refs else ""
        name = g["head"][:refs.start()].strip() if refs else g["head"].strip()
        header, rows = _first_table(g["lines"])
        n = len(header) or (len(rows[0]) if rows else 0)
        first = 1 if n >= 4 else 0
        i_step = _ts_col(header, [fld("f_steps"), fld("f_step")], first)
        i_exp = _ts_col(header, [fld("f_expected_result")], n - 1 if n else 0)
        i_call = i_step + 1 if i_step + 1 < i_exp else None
        steps = []
        for cells in rows:
            def cell(i):
                return cells[i].strip() if i is not None and i < len(cells) else ""
            steps.append({"step": cell(i_step), "call": cell(i_call), "expected": cell(i_exp)})
        out.append({"id": g["id"], "name": name, "dods": DOD_ID_RE.findall(ref_text),
                    "ts": TS_ID_RE.findall(ref_text), "ti": TI_ID_RE.findall(ref_text),
                    "what": _ts_field(g["lines"], "f_what_we_test"),
                    "prerequisite": _ts_field(g["lines"], "f_prerequisite"),
                    "cleanup": _ts_field(g["lines"], "f_cleanup"),
                    "auto_covered": _ts_field(g["lines"], "f_auto_covered"),
                    "steps": steps, "http": g["http"]})
    return {"status": status, "environment": env, "groups": out}

DOD_ID_RE = re.compile(r"DoD-\d+[a-z]?")
_CHECKBOX_RE = re.compile(r"^\s*- \[[ xX]\]\s*")
# listaelem jelölőnégyzettel vagy anélkül — a sort az azonosítója kulcsolja, a puszta
# alakcsere (`- **DoD-01:** …` → `- [ ] **DoD-01:** …`) így nem tartalmi változás
_DOD_ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(?:\[[ xX]\]\s*)?")


def dod_key(line):
    """(a DoD-sor azonosítója, a listajeltől és a jelölőnégyzettől megtisztított
    szövege) vagy (None, None)."""
    m = DOD_ID_RE.search(line)
    if not m:
        return None, None
    return m.group(0), _DOD_ITEM_RE.sub("", line).strip()


# A „cikluson kívül” DoD-pont: csak a beolvasztás vagy a deploy után igazolható (futó környezet, kiadási folyamat),
# a specben `[cikluson kívül: <ki ellenőrzi>]` (en `[outside the cycle: <who verifies>]`). A TS5 nem kér hozzá
# forgatókönyvet, a C1 / C3 nem kér hozzá `[P-…]`-t, a `dod-check.py` és a `07` nem kér bizonyítékot.
_OUTSIDE_RE = re.compile(r"\[\s*(?:cikluson kívül|outside the cycle)\s*:\s*([^\]]*)\]", re.IGNORECASE)


def dod_outside_cycle(spec_text):
    """{DoD-NN: ki ellenőrzi} a jelölt pontokra; üres ok esetén az érték `""` (a hívó hibának veheti)."""
    out = {}
    for line in section_body(spec_text or "", sec("definition_of_done")).splitlines():
        m = _OUTSIDE_RE.search(line)
        key = DOD_ID_RE.search(line)
        if m and key:
            out.setdefault(key.group(0), m.group(1).strip())
    return out


def outside_cycle_mark(line):
    """A sor „cikluson kívül” jelölése: (jelölt?, ki ellenőrzi)."""
    m = _OUTSIDE_RE.search(line or "")
    return (True, m.group(1).strip()) if m else (False, "")


# A TLS-sor „nem tesztelhető” jelölése a `Helyben` cellában: `— (nem tesztelhető: <ok>)` (en `— (not exercisable:
# <reason>)`) — a kapcsolatot nem a projekt készíti (a platform saját komponense). A HT3 ilyen sorhoz nem kér tesztpárt.
_NOT_EXERCISABLE_RE = re.compile(r"\(\s*(?:nem tesztelhető|not exercisable)\s*:?\s*([^)]*)\)", re.IGNORECASE)


def tls_not_exercisable(cell):
    """(jelölt?, az ok) a TLS-tábla egy cellájából."""
    m = _NOT_EXERCISABLE_RE.search(cell or "")
    return (True, m.group(1).strip()) if m else (False, "")


# A gyakorló mód „nincs használva” jelölése egy szakasz törzsében (a gyakorló utasítás írja a kötelező, de
# gyakorló módban nem kellő szakasz üres táblája alá) — mindkét nyelven, hogy a vegyes nyelvű projekt is olvassa.
_TRAINING_UNUSED_RE = re.compile(r"Gyakorló módban nincs használva|Not used in training mode", re.IGNORECASE)
_HEADING_RE = re.compile(r"^(#{2,5})\s+(.+?)\s*$")


def training_unused_sections(text):
    """A „nincs használva” jelölésű szakaszok címei (kisbetűvel). Csak a szakasz saját törzse számít,
    az alszakaszaié nem."""
    out, cur, body = set(), None, []
    def flush():
        if cur and _TRAINING_UNUSED_RE.search("\n".join(body)):
            out.add(cur.lower())
    for line in (text or "").splitlines():
        m = _HEADING_RE.match(line.strip())
        if m:
            flush()
            cur, body = m.group(2).strip(), []
        else:
            body.append(line)
    flush()
    return out


def dod_rows(spec_text):
    """{DoD-NN: a sor szövege a listajel és a jelölőnégyzet nélkül} a spec
    `Definition of done` szakaszából — a jelölőnégyzettől függetlenül (a hiányát a
    `02` kapuja, az `analyze-gate-check.py` D1-e jelzi)."""
    out = {}
    for line in section_body(spec_text, sec("definition_of_done")).splitlines():
        # jelölőnégyzetes sor bármilyen behúzással (a régi szabály), jelölőnégyzet
        # nélküli csak a felső szinten — egy beágyazott „lásd DoD-03” nem DoD-sor
        if not (_CHECKBOX_RE.match(line) or (_DOD_ITEM_RE.match(line) and not line[:1].isspace())):
            continue
        key, text = dod_key(line)
        if key and key not in out:
            out[key] = text
    return out


# ── a terv teszt-leképezései ────────────────────────────────────────────────
# A `03b` tesztfájl-adatlapjának `f_test_cases` sora a teszt-függvényt köti a `TC-NN`/`TS-NN`
# azonosítóhoz (`**Teszt-esetek:** \`<teszt-függvény>\` → \`TC-01\` · …`), a `Spec-lefedettség`
# tábla a DoD-pontot az azonosítókhoz. A kettő együtt a DoD → teszt-függvény lánc.
TEST_CASE_MAP_RE = re.compile(r"`([^`]{4,})`\s*(?:→|->|=>)\s*`?(T[CS]-\d+)`?")
_TEST_ID_RE = re.compile(r"\bT[CS]-\d+\b")


def plan_test_case_map(plan_text):
    """{teszt-függvény neve: [TC-ID, …]} a plan adatlapjainak `f_test_cases` soraiból."""
    field = fld("f_test_cases")
    out = {}
    for line in plan_text.splitlines():
        clean = line.strip()
        if field.lower() not in clean.lower():
            continue
        if clean.lstrip("*_ ").lower().startswith("_<"):
            continue                # a sablon dőlt helyőrző-sora, nem adat
        for name, tid in TEST_CASE_MAP_RE.findall(clean):
            name = name.strip().strip("`*_")
            if len(name) < 4 or name.startswith("<"):
                continue
            out.setdefault(name, []).append(tid)
    return out



def plan_tc_ts_map(plan_text):
    """{TC-NN: [TS-NN, …]} a plan `Spec-lefedettség` táblájából: ugyanabban a sorban álló `TC` és `TS`
    ugyanazt a követelményt bizonyítja (a Testmo plugin ezzel köti a TC-teszt eredményét a TS-esethez)."""
    out = {}
    for line in section_body(plan_text, sec("spec_coverage")).splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = split_cells(line.strip().strip("|"))
        ids = _TEST_ID_RE.findall(" ".join(cells[1:])) if cells else []
        ts = [i for i in ids if i.startswith("TS-")]
        for tc in (i for i in ids if i.startswith("TC-")):
            for t in ts:
                if t not in out.setdefault(tc, []):
                    out[tc].append(t)
    return out

def plan_dod_test_ids(plan_text):
    """{DoD-NN: {TC-/TS-/TI-azonosítók}} a plan `Spec-lefedettség` táblájának soraiból (a `TI-…` egy
    meglévő, újrahasznált teszt a leltárból)."""
    out = {}
    for line in section_body(plan_text, sec("spec_coverage")).splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = split_cells(line.strip().strip("|"))
        if not cells:
            continue
        rest = " ".join(cells[1:])
        ids = set(_TEST_ID_RE.findall(rest)) | set(TI_ID_RE.findall(rest))
        for key in DOD_ID_RE.findall(cells[0]):
            out.setdefault(key, set()).update(ids)
    return out


# ── drift-fájlok ────────────────────────────────────────────────────────────
# A formátum kötött, mert gép olvassa: a `drift-check.py` az állapotot, a láncot és
# a beépítést, a `contract-guard.py` a tételesen megnevezett azonosítókat. A
# mezőnevek és az állapot-értékek a nyelvi kulcsokon át íródnak és olvasódnak.

DRIFT_FILE_RE = re.compile(r"^(spec|plan)-drift-(\d{2})\.md$")
DRIFT_ID_RE = re.compile(r"\bdrift-(\d{2})\b")
DRIFT_SECTION_RE = re.compile(r"^##\s+drift-(\d{2})\b.*$", re.MULTILINE)
DRIFT_STATES = ("drift_pending", "drift_approved", "drift_applied", "drift_rejected")
AFFECTED_ID_RE = re.compile(r"DoD-\d+[a-z]?|TS-\d+|TC-\d+|\[P-[A-Za-z0-9-]+\]|run-table:\s*[^,;`|]+")


def _field(text, key):
    m = re.search(r"^\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*?)\s*$", text, re.MULTILINE)
    return m.group(1).strip() if m else None


def drift_state_key(value):
    """Az állapot-mező értéke → a kulcs (`drift_pending` …), vagy None."""
    v = (value or "").strip().strip("`*").lower()
    for key in DRIFT_STATES:
        if v.startswith(st(key).lower()):
            return key
    return None


def parse_affected(value):
    """Az `Érintett dokumentumok` sor → {spec|plan|tasks: True (érintett) / False}."""
    out = {}
    for part in re.split(r"\s+·\s+", value or ""):
        name = part.strip().split(":")[0].strip().strip("`").lower()
        if name in ("spec", "plan", "tasks"):
            out[name] = st("drift_not_affected").lower() not in part.lower()
    return out


def parse_drift_file(text):
    """Egy `spec-drift-NN.md` / `plan-drift-NN.md` → dict, vagy None (nincs fejléc)."""
    head = re.search(r"^#\s+drift-(\d{2})\b", text, re.MULTILINE)
    if not head:
        return None
    items = []
    _hdr, rows = _first_table(section_body(text, sec("drift_items")).splitlines())
    for cells in rows:
        ids = AFFECTED_ID_RE.findall(cells[-1]) if cells else []
        items.append({"hely": cells[1] if len(cells) > 1 else "",
                      "ids": [i.replace("run-table: ", "run-table:").strip() for i in ids],
                      "cells": cells})
    affected = _field(text, "f_drift_affected")
    return {
        "num": head.group(1),
        "state_raw": _field(text, "f_drift_state"),
        "state": drift_state_key(_field(text, "f_drift_state")),
        "document": (_field(text, "f_drift_document") or "").strip("`").lower(),
        "created_by": _field(text, "f_drift_created_by") or "",
        "reason": _field(text, "f_drift_reason") or "",
        "affected_raw": affected,
        "affected": parse_affected(affected) if affected else None,
        "weakening": _field(text, "f_drift_dod_weakening") or "",
        "approved_by": _field(text, "f_drift_approved_by") or "",
        "items": items,
    }


def cycle_drifts(cycle):
    """{"NN": {"spec": dict|None, "plan": dict|None, "tasks": bool, "files": [..],
    "errors": [..]}} — a ciklus mappájának drift-fájljai és a `tasks.md` szekciói."""
    from pathlib import Path
    cycle = Path(cycle)
    out = {}
    for path in sorted(cycle.glob("*-drift-*.md")):
        m = DRIFT_FILE_RE.match(path.name)
        if not m:
            continue
        entry = out.setdefault(m.group(2), {"spec": None, "plan": None, "tasks": False,
                                            "files": [], "errors": []})
        try:
            parsed = parse_drift_file(path.read_text(encoding="utf-8"))
        except OSError:
            parsed = None
        entry["files"].append(path.name)
        if parsed is None:
            entry["errors"].append(ui("dp_c055", name=path.name))
            continue
        entry[m.group(1)] = parsed
    tasks = cycle / "tasks.md"
    if tasks.is_file():
        for m in DRIFT_SECTION_RE.finditer(tasks.read_text(encoding="utf-8")):
            out.setdefault(m.group(1), {"spec": None, "plan": None, "tasks": False,
                                        "files": [], "errors": []})["tasks"] = True
    return out


def approved_drift_ids(cycle):
    """A `jóváhagyva` / `bedolgozva` driftek által tételesen megnevezett azonosítók
    (`DoD-NN`, `TS-NN`, `TC-NN`, `[P-…]`, `run-table:<Kategória>/<Fázis>`) — a
    `contract-guard.py` kivétel-listája."""
    ids = set()
    for entry in cycle_drifts(cycle).values():
        for part in ("spec", "plan"):
            d = entry.get(part)
            if d and d["state"] in ("drift_approved", "drift_applied"):
                for item in d["items"]:
                    ids.update(item["ids"])
    return ids


# ── a deploy-szakasz állapota (a `conventions.md` `Deploy a teszt-környezetre`) ──
# Egy olvasó, egy szabály: a `run-tests.py` (`dev-test` fázis, `--deploy-state`, `--sandbox`),
# az `analyze-gate-check.py` (PH1, DA), a `validate-gate-check.py`, a `pr-round.py`, a
# `cycle-status.py`, a belépő (`main-ahead-check.py`) és a ciklusvég ebből dönt.
# Két állapot-mező, mindkettő ugyanazzal a négy angol literállal (fordítás nélkül, mint a
# `PR submission` értékei): a valódi dev deployé (`Deploy állapota`) és a próba-telepítésé
# (`Próba-telepítés állapota`) — a kettő eltérhet. Az alapérték mindkettőnél `not-needed — <indok>`
# (az `undecided` megszűnt, a régi értéket a `10`-es formátum-lépés vezeti át).
#   `not-needed — <indok>`   nem kell
#   `needed`                 kell, de a módja még nincs kitalálva
#   `planned`                tudjuk, hogyan, még nincs megvalósítva (a megépítő ciklus tölti ki)
#   `ready`                  kész (a dev deploynál valós parancs, health-check, visszaállító parancs)
# A próba-telepítés módja külön mező (`Próba-telepítés módja`): `sandbox` · `local-cluster`,
# `not-needed` / `needed` állapotnál `—`. A hiányzó mező nem következtetés
# tárgya: hiba, a pótlás parancsával.

UNDECIDED = "undecided"
DEPLOY_VALUES = ("not-needed", "needed", "planned", "ready")
# A nem kész állapotok: a `02` ezekre figyelmeztet, a ciklusvég és a validálás kihagyja.
DEPLOY_OPEN = ("needed", "planned")
TRIAL_MODES = ("sandbox", "local-cluster")
_FIELD_HINT_RE = re.compile(r"\s*_\(.*\)_\s*$")


def _literal_field(body, key):
    """Egy literál-mező nyers értéke (a záró `_(…)_` jegyzet és a backtickek nélkül);
    `None`, ha a mező nincs a szövegben, `""`, ha üres."""
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*)$", body or "",
                  re.MULTILINE | re.IGNORECASE)
    if not m:
        return None
    raw = _FIELD_HINT_RE.sub("", m.group(1)).replace("`", "").strip()
    return "" if raw.startswith("_") else raw


def _split_literal(raw):
    """`not-needed — <indok>` → (`not-needed`, `<indok>`); a szó kisbetűsítve."""
    parts = re.split(r"\s+[—–-]\s+", raw.strip(), maxsplit=1)
    reason = parts[1] if len(parts) > 1 else ""
    return parts[0].strip().lower(), reason.strip()


def _deploy_value(body, key, errors, setup_cmd="/as-project-setup deploy"):
    """Egy állapot-mező: (literál, indok, nyers). Hiányzó vagy ismeretlen érték → hiba a
    pótlás parancsával, és `undecided` (a hívó a hibán áll meg, nem az értéken)."""
    raw = _literal_field(body, key)
    if raw is None or raw == "" or raw in ("—", "-"):
        errors.append(ui("dp_state_missing", v1=fld(key), v2=" · ".join(f"`{v}`" for v in DEPLOY_VALUES),
                         cmd=setup_cmd))
        return UNDECIDED, "", raw
    word, reason = _split_literal(raw)
    if word not in DEPLOY_VALUES:
        errors.append(ui("dp_c056", v1=fld(key), raw=raw, v2=" · ".join(f"`{v}`" for v in DEPLOY_VALUES),
                         cmd=setup_cmd))
        return UNDECIDED, "", raw
    if word == "not-needed" and not reason:
        errors.append(ui("dp_c061", v1=fld(key), v2="not-needed", v3="needed", cmd=setup_cmd))
    return word, reason, raw


def _deploy_field(body, key):
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*)$", body,
                  re.MULTILINE | re.IGNORECASE)
    if not m:
        return None
    value = m.group(1).strip().strip("`").strip()
    return None if value.lower() in EMPTY or value.startswith("_") else value


def _deploy_command(body, key):
    """Egy futtatandó parancs-mező (`Hiba-diagnosztika`, `Visszaállító parancs`, `Futó verzió
    lekérdezése`): ha az érték backtickes szakasszal kezdődik (például `echo 1` — megjegyzés),
    csak az a parancs — a mögötte álló magyarázat nem kerülhet a shellbe."""
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*)$", body or "",
                  re.MULTILINE | re.IGNORECASE)
    if not m:
        return None
    raw = m.group(1).strip()
    span = re.match(r"^(`+)(.+?)\1", raw)
    if span:
        value = span.group(2).strip()
        return None if value.lower() in EMPTY else value
    return _deploy_field(body, key)


def deploy_state(conventions_text):
    """A deploy-szakasz olvasata:
    {"state": a dev deploy literálja, "reason": a `not-needed` indoka,
     "command": str|None (csak `ready` mellett), "errors": [..],
     "trial_status": a próba-telepítés literálja, "trial_reason": a `not-needed` indoka,
     "trial_mode": `sandbox` | `local-cluster` | None,
     "trial_target": True, ha van próba-cél (`ready` állapot, kitöltött móddal),
     "open": [(mező, literál)] a nem kész állapotok (`undecided` · `needed` · `planned`),
     ...}. Hiányzó vagy ismeretlen mező → hiba a `/as-project-setup deploy` paranccsal."""
    body = section_body(conventions_text or "", sec("cv_deploy"))
    errors = []
    command = _deploy_field(body, "f_deploy_command") if body else None
    state, reason, raw = _deploy_value(body, "f_deploy_state", errors)
    if state == "ready":
        missing = [fld(k) for k in ("f_deploy_command", "f_deploy_health_check",
                                    "f_deploy_rollback_command") if not _deploy_field(body or "", k)]
        if missing:
            errors.append(ui("dp_c057", v1=fld('f_deploy_state'), v2="ready", v3=", ".join(f"`{m}`" for m in missing)))
    elif command:
        errors.append(ui("dp_c058", v1=fld('f_deploy_state'), v2=state, v3=fld('f_deploy_command'), v4="ready"))
    tag = _deploy_field(body or "", "f_deploy_tag")
    registry = _deploy_field(body or "", "f_deploy_registry")
    if state == "ready" and tag_names_registry(tag) and not registry:
        errors.append(ui("dp_c048", v1=fld('f_deploy_tag'), tag=tag, v2=fld('f_deploy_registry')))
    smoke = _deploy_field(body or "", "f_package_smoke")
    smoke_none = bool(smoke) and smoke.lower().startswith("none")
    smoke_reasoned = smoke_none and bool(re.match(r"none\s*[—–-]\s*\S", smoke, re.IGNORECASE))
    if smoke_none and not smoke_reasoned:
        errors.append(ui("dp_c049", v1=fld('f_package_smoke')))
    conditions = deploy_conditions(conventions_text)
    errors.extend(conditions["errors"])
    deploy_files = conditions["files"]
    trial, trial_reason, trial_mode, trial_errors = _trial_deploy(body or "")
    errors.extend(trial_errors)
    if state == "ready" and conditions["declared"] and not deploy_files:
        errors.append(ui("dp_c060", v1=fld('f_deploy_state'), v2="ready", v3=sec('cv_deploy_conditions')))
    trial_target = trial == "ready" and trial_mode is not None
    if trial_target and conditions["declared"] and not deploy_files:
        errors.append(ui("dp_c050", v1=fld('f_trial_deploy_status'), v2=trial, v3=sec('cv_deploy_conditions')))
    open_fields = [(fld(k), v) for k, v in (("f_deploy_state", state), ("f_trial_deploy_status", trial))
                   if v in DEPLOY_OPEN]
    if state == "ready" and conditions["declared"] and conditions["dev_deploy"] == UNDECIDED:
        open_fields.append((fld("f_dev_deploy_validate"), UNDECIDED))
    cycle_dev_test = _cycle_dev_test(body or "")
    if cycle_dev_test and state != "ready":
        errors.append(ui("dp_cycle_dev_test_not_ready", v1=fld("f_cycle_dev_test"), v2=fld("f_deploy_state"),
                         state=state))
    return {"state": state, "reason": reason, "command": command if state == "ready" else None,
            "declared": raw is not None, "errors": errors,
            "tag": tag, "registry": registry,
            "diagnostics": _deploy_command(body or "", "f_deploy_diagnostics"),
            "rollback": _deploy_command(body or "", "f_deploy_rollback_command"),
            "running_version": _deploy_command(body or "", "f_deploy_running_version"),
            "health": _deploy_command(body or "", "f_deploy_health_check"),
            "precheck": _deploy_command(body or "", "f_deploy_precheck"),
            "rollout": _deploy_field(body or "", "f_deploy_rollout_timeout"),
            "env": _deploy_field(body or "", "f_deploy_env"),
            "package_smoke_none": smoke if smoke_reasoned else None,
            "deploy_files": deploy_files, "conditions": conditions,
            "trial_status": trial, "trial_reason": trial_reason, "trial_mode": trial_mode,
            "trial_target": trial_target, "open": open_fields,
            "cycle_dev_test": cycle_dev_test, "cycle_dev_test_run": cycle_dev_test and state == "ready"}


def no_running_env(plan_text):
    """Igaz, ha a terv `Környezeti koordináták` szakasza a `nincs futó környezet ebben a ciklusban` sort hordozza: a
    ciklus semmit nem futtat címmel, a koordináta-tábla ilyenkor nem kell."""
    body = section_body(plan_text or "", sec("environment_coords")) or ""
    return st("no_running_env").lower() in body.lower()


def _cycle_dev_test(body):
    """A `Ciklusvégi dev-teszt` mező: igaz, ha `igen` / `yes`. Hiányzó mező = `nem`
    (a régi formátumot a formátum-kapu állítja meg, nem ez)."""
    raw = _literal_field(body, "f_cycle_dev_test")
    if not raw:
        return False
    w = re.match(r"([\wáéíóöőúüű]+)", raw, re.IGNORECASE)
    return bool(w) and w.group(1).lower() in YES_WORDS


def _trial_deploy(body):
    """A próba-telepítés két mezője: (állapot, indok, mód | None, hibák). A mód csak `ready`
    és `planned` mellett állhat, és ott kötelező; a többi állapot mellett `—`."""
    errors = []
    status, reason, _ = _deploy_value(body, "f_trial_deploy_status", errors)
    raw_mode = _literal_field(body, "f_trial_deploy_mode")
    mode = None
    if raw_mode is None:
        errors.append(ui("dp_state_missing", v1=fld("f_trial_deploy_mode"),
                         v2=" · ".join(f"`{v}`" for v in TRIAL_MODES + ("—",)), cmd="/as-project-setup deploy"))
    elif raw_mode not in ("", "—", "-"):
        word = _split_literal(raw_mode)[0]
        if word in TRIAL_MODES:
            mode = word
        else:
            errors.append(ui("dp_c046", v1=fld("f_trial_deploy_mode"), raw=raw_mode,
                             v2=" · ".join(f"`{v}`" for v in TRIAL_MODES + ("—",))))
    if status in ("ready", "planned") and mode is None and raw_mode is not None:
        errors.append(ui("dp_trial_mode_missing", v1=fld("f_trial_deploy_status"), v2=status,
                         v3=fld("f_trial_deploy_mode"), v4=" · ".join(f"`{v}`" for v in TRIAL_MODES)))
    if status in ("not-needed", "needed") and mode is not None:
        errors.append(ui("dp_trial_mode_conflict", v1=fld("f_trial_deploy_status"), v2=status,
                         v3=fld("f_trial_deploy_mode"), v4=mode))
    return status, reason, mode, errors


# ── A telepítést érintő változások (`## Telepítést érintő változások`) ───────
# Az egyetlen forrás arra, hogy egy ciklus a telepítést érinti: a feltétel-tábla soronként egy
# feltétel — `files` (glob-minta: a változott fájlok) vagy `config` (`any` · `env` ·
# `deploy-source`: a terv konfigurációs táblájának sorai) —, alatta két kötött mező: kér-e a
# projekt a validálásban valódi dev deployt (`yes` · `no — <indok>` · `undecided`), és melyik
# ciklusvég-úton (`all`: PR-rel is · `no-pr`: csak PR nélkül; csak `yes` mellett).
DEPLOY_CONDITION_KINDS = ("files", "config")
CONFIG_CONDITIONS = ("any", "env", "deploy-source")
DEV_DEPLOY_VALIDATE = ("yes", "no", "undecided")
DEV_DEPLOY_ROUTES = ("all", "no-pr")


def _conditions_rows(text, title):
    """A feltétel-tábla sorai a fejléc és az elválasztó nélkül: [(sorszám, [cellák])]."""
    out, inside, in_fence, seen_header = [], False, False, False
    for i, line in enumerate((text or "").splitlines(), 1):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        h = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if h and len(h.group(1)) <= 2:
            inside = title.lower() in h.group(2).lower()
            seen_header = False
            continue
        if not inside or not MD_ROW_RE.match(line) or MD_SEPARATOR_RE.match(line):
            continue
        cells = [strip_cell(c) for c in split_cells(MD_ROW_RE.match(line).group(1))]
        if not seen_header:
            seen_header = True
            continue
        out.append((i, cells))
    return out


def deploy_conditions(conventions_text):
    """A feltétel-tábla és a két mező olvasata:
    {"declared": áll-e a szakasz, "files": [glob], "config": [érték], "rows": [(sor, fajta, minta)],
     "dev_deploy": `yes` | `no` | `undecided`, "dev_deploy_reason": a `no` indoka,
     "route": `all` | `no-pr` | None, "errors": [..], "items": [a kötött-mező tételek]}.
    A hiányzó szakasz, az üres vagy ismeretlen sor és az ellentmondó mező hiba, a pótlás
    parancsával (`/as-project-setup deploy`)."""
    title = sec("cv_deploy_conditions")
    cmd = "/as-project-setup deploy"
    out = {"declared": _has_heading(conventions_text or "", title), "files": [], "config": [], "rows": [],
           "dev_deploy": UNDECIDED, "dev_deploy_reason": "", "route": None, "errors": [], "items": []}
    if not out["declared"]:
        out["errors"].append(ui("dp_dc_missing", v1=title, cmd=cmd))
        return out

    def item(line, field, found, allowed, msg):
        out["items"].append({"key": "deploy-conditions", "field": field, "section": title, "line": line,
                             "found": found, "allowed": list(allowed), "suggestion": None,
                             "command": commands(cmd), "message": msg})
        out["errors"].append(msg)

    for line, cells in _conditions_rows(conventions_text, title):
        kind = (cells[0] if cells else "").replace("`", "").strip().lower()
        pattern = (cells[1] if len(cells) > 1 else "").replace("`", "").strip()
        if not kind or not pattern or pattern.lower() in EMPTY:
            found = " | ".join(cells)
            item(line, fld("f_dc_pattern"), found, DEPLOY_CONDITION_KINDS,
                 ui("dp_dc_row_empty", v1=title, line=line, found=found, cmd=commands(cmd)))
            continue
        if kind not in DEPLOY_CONDITION_KINDS:
            allowed = " · ".join(f"`{v}`" for v in DEPLOY_CONDITION_KINDS)
            item(line, fld("f_dc_kind"), kind, DEPLOY_CONDITION_KINDS,
                 ui("dp_dc_bad_kind", v1=title, line=line, found=kind, allowed=allowed, cmd=commands(cmd)))
            continue
        if kind == "config" and pattern.lower() not in CONFIG_CONDITIONS:
            allowed = " · ".join(f"`{v}`" for v in CONFIG_CONDITIONS)
            item(line, fld("f_dc_pattern"), pattern, CONFIG_CONDITIONS,
                 ui("dp_dc_bad_config", v1=title, line=line, found=pattern, allowed=allowed, cmd=commands(cmd)))
            continue
        out["rows"].append((line, kind, pattern))
        if kind == "files":
            out["files"].append(pattern)
        elif pattern.lower() not in out["config"]:
            out["config"].append(pattern.lower())
    body = section_body(conventions_text or "", title)
    raw = _literal_field(body, "f_dev_deploy_validate")
    if raw is None or raw in ("", "—", "-"):
        out["errors"].append(ui("dp_state_missing", v1=fld("f_dev_deploy_validate"),
                                v2=" · ".join(f"`{v}`" for v in ("undecided", "no — <indok>", "yes")), cmd=cmd))
    else:
        word, reason = _split_literal(raw)
        if word not in DEV_DEPLOY_VALIDATE:
            out["errors"].append(ui("dp_c056", v1=fld("f_dev_deploy_validate"), raw=raw,
                                    v2=" · ".join(f"`{v}`" for v in DEV_DEPLOY_VALIDATE), cmd=cmd))
        elif word == "no" and not reason:
            out["errors"].append(ui("dp_c061", v1=fld("f_dev_deploy_validate"), v2="no", v3=UNDECIDED, cmd=cmd))
        else:
            out["dev_deploy"], out["dev_deploy_reason"] = word, reason
    route_raw = _literal_field(body, "f_dev_deploy_route")
    route = (route_raw or "").strip().lower()
    allowed = " · ".join(f"`{v}`" for v in DEV_DEPLOY_ROUTES)
    if route in DEV_DEPLOY_ROUTES:
        out["route"] = route
    if out["dev_deploy"] == "yes" and route not in DEV_DEPLOY_ROUTES and route in ("", "—", "-"):
        out["errors"].append(ui("dp_dc_route_missing", v1=fld("f_dev_deploy_validate"), v2=fld("f_dev_deploy_route"),
                                allowed=allowed, cmd=cmd))
    elif out["dev_deploy"] != "yes" and route in DEV_DEPLOY_ROUTES:
        out["errors"].append(ui("dp_dc_route_conflict", v1=fld("f_dev_deploy_validate"), v2=fld("f_dev_deploy_route"),
                                v3=out["dev_deploy"], found=route, cmd=cmd))
        out["route"] = None
    return out


def deploy_condition_errors(conventions_text):
    """A feltétel-tábla sor-hibái kötött-mező tételként (a `conventions-check.py values` listájába)."""
    if not _has_heading(conventions_text or "", sec("cv_deploy_conditions")):
        return []
    return deploy_conditions(conventions_text)["items"]


def _glob_regex(pattern):
    """Útvonal-minta → regex: `**` bármennyi mappa, `*` / `?` egy útvonal-elemen belül.
    A minta a repó gyökeréhez képest értendő; `/` nélküli minta bármely mappában illeszkedik."""
    pat = pattern.strip().lstrip("./")
    out, i = [], 0
    while i < len(pat):
        if pat.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pat.startswith("**", i):
            out.append(".*")
            i += 2
        elif pat[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pat[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pat[i]))
            i += 1
    body = "".join(out)
    if "/" not in pat:
        body = "(?:.*/)?" + body
    return re.compile("^" + body + "(?:/.*)?$")


SANDBOX_HOOK = Path(".alespec-hooks") / "sandbox.sh"
SKELETON_MARKER = "ALESPEC-SKELETON"


def sandbox_hook_state(root):
    """A próba-telepítés hookjának állapota a projekt gyökeréhez képest:
    `missing` (nincs fájl) · `skeleton` (a telepítő váza, a jelölő sorral) · `filled`."""
    path = Path(root) / SANDBOX_HOOK
    if not path.is_file():
        return "missing"
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return "missing"
    return "skeleton" if SKELETON_MARKER in text else "filled"


YES_WORDS = ("igen", "yes", "true")
NO_WORDS = ("nem", "no", "false")


def deploy_affected_field(plan_text):
    """A terv `Telepítést érint: igen | nem — <indok>` mezője:
    {"value": "yes" | "no" | None, "reason": str, "line": int} — `None`, ha nincs
    a mező, vagy az értéke nem ismert szó (a hívó jelzi)."""
    return _yes_no_field(plan_text, "f_deploy_affected")


def deploy_trial_field(plan_text):
    """A terv `Telepítés kipróbálása a validálásban: igen | nem — <indok>` mezője (a
    telepítési alszakaszban, `Telepítést érint: igen` mellett): a ciklus döntése, hogy a
    fejlesztő gépén futó validálás próba-telepít-e (próba-telepítés vagy `package-smoke`, és ha
    a projekt kéri, dev deploy). Ugyanaz az alak, mint a `deploy_affected_field`-é."""
    return _yes_no_field(plan_text, "f_deploy_trial")


def self_deploys_field(plan_text):
    """A terv opcionális `A ciklus maga telepít: igen — <mikor, hogyan, melyik verziót>`
    mezője (a telepítési alszakaszban): ugyanaz az alak, mint a `deploy_affected_field`-é;
    hiányzó mező = a ciklusvég telepít."""
    return _yes_no_field(plan_text, "f_self_deploys")


def _yes_no_field(plan_text, key):
    pattern = re.compile(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*)$",
                         re.MULTILINE | re.IGNORECASE)
    m = pattern.search(plan_text or "")
    if not m:
        return {"value": None, "reason": "", "line": 0, "raw": None}
    raw = m.group(1).strip()
    word = re.match(r"`?([\wáéíóöőúüű]+)`?\s*(?:[—–:-]+\s*(.*))?$", raw, re.IGNORECASE)
    value, reason = None, ""
    if word:
        w = word.group(1).lower()
        value = "yes" if w in YES_WORDS else "no" if w in NO_WORDS else None
        reason = (word.group(2) or "").strip()
    return {"value": value, "reason": reason, "line": plan_text.count("\n", 0, m.start()) + 1, "raw": raw}


def smoke_config_field(plan_text):
    """A terv `Smoke-konfiguráció: `<fájl>` — <a lefedett paraméterek>` mezője:
    {"file": str|None, "params": [..], "line": int} vagy None, ha nincs mező. Az első
    backtickes token a fájl, a többi a lefedett paraméterek neve."""
    return _config_place_field(plan_text, "f_smoke_config")


def dev_config_field(plan_text):
    """A terv `Dev-konfiguráció: `<fájl | ConfigMap / Secret>` — <a lefedett paraméterek>`
    mezője (a dev-környezet értékeinek helye): ugyanaz az alak, mint a `smoke_config_field`-é."""
    return _config_place_field(plan_text, "f_dev_config")


def plan_dev_deploy_field(plan_text):
    """A terv `Dev deploy a validálásban: igen — <mely feltétel>` mezője (a telepítési
    alszakaszban): ugyanaz az alak, mint a `deploy_affected_field`-é."""
    return _yes_no_field(plan_text, "f_dev_deploy_validate")


def dev_deploy_route_fits(route, pr_on):
    """A `Dev deploy útvonala` illik-e a projekt ciklusvég-útjára: `all` mindig, `no-pr` csak
    `PR submission: no` mellett (el nem döntött `PR submission` mellett nem)."""
    return route == "all" or (route == "no-pr" and pr_on is False)


def _config_place_field(plan_text, key):
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*)$",
                  plan_text or "", re.MULTILINE | re.IGNORECASE)
    if not m:
        return None
    toks = re.findall(r"`([^`]+)`", m.group(1))
    return {"file": toks[0] if toks else None, "params": toks[1:],
            "line": plan_text.count("\n", 0, m.start()) + 1}


# ── HTTPS mindenhol, a HTTP-kivételek és a TLS-kapcsolatok ───────────────────────

def https_everywhere(conventions_text):
    """A `conventions.md` `HTTPS mindenhol` mezője (bárhol a dokumentumban):
    {"value": "yes" | "no" | "undecided" | None, "reason": str, "errors": [..]}. Hiányzó
    mező: `None` (a projekt-beállítás pótolja — a kapuk ilyenkor nem mérnek). A `nem` indok
    nélkül hiba. Az `undecided` (még nincs eldöntve) nem hiba itt: a hívó áll meg rajta
    (`run-tests.py --deploy-state`), vagy a fázis belépője."""
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_https_everywhere")) + r":\*\*[ \t]*(.*)$",
                  conventions_text or "", re.MULTILINE | re.IGNORECASE)
    if not m:
        return {"value": None, "reason": "", "errors": []}
    raw = _FIELD_HINT_RE.sub("", m.group(1)).strip()
    w = re.match(r"`?([\wáéíóöőúüű]+)`?\s*(?:[—–:-]+\s*(.*))?$", raw, re.IGNORECASE)
    word = (w.group(1).lower() if w else "")
    reason = ((w.group(2) or "").strip() if w else "")
    if word in YES_WORDS:
        return {"value": "yes", "reason": reason, "errors": []}
    if word in NO_WORDS:
        errors = [] if reason else [ui("dp_c047", v1=fld('f_https_everywhere'))]
        return {"value": "no", "reason": reason, "errors": errors}
    if word == UNDECIDED:
        return {"value": UNDECIDED, "reason": reason, "errors": []}
    return {"value": None, "reason": "", "errors": [ui("dp_d_yes_no", v1=fld('f_https_everywhere'), raw=raw)]}


HTTP_URL_RE = re.compile(r"http://([^/\s`'\"|)>\]]+)([^\s`'\"|)>\]]*)", re.IGNORECASE)


def http_urls(text):
    """A szöveg `http://` címei: [(url, host:port, sor)] — a `HT1` kapu és a `--lint` közös
    olvasója. A `host:port` kisbetűs, port nélküli címnél a host."""
    out = []
    for no, line in enumerate((text or "").splitlines(), 1):
        for m in HTTP_URL_RE.finditer(line):
            out.append((m.group(0), m.group(1).lower(), no))
    return out


def http_exception_bodies(plan_text):
    """A két kivétel-lista törzse: (a kód-terv `HTTP-kivételek` listája, a teszt-terv
    `HTTP-kivételek (teszt)` listája). A kód-lista címe a teszt-listáéban is benne áll,
    ezért a kód-lista keresése a teszt-lista címét kizárja."""
    text = plan_text or ""
    return (section_body(text, sec("plan_http_exceptions"), exclude=sec("plan_http_exceptions_test")),
            section_body(text, sec("plan_http_exceptions_test")))


def http_exceptions(plan_text):
    """A terv két `HTTP-kivételek` listájának (a kód-terv és a teszt-terv saját listája)
    sorai együtt: {kulcs: indok}, a kulcs `host:port`, `host` vagy komponens-név
    (kisbetűvel). Indok nélküli sor nem kivétel."""
    body = "\n".join(http_exception_bodies(plan_text))
    out = {}
    for line in body.splitlines():
        m = re.match(r"^\s*[-*]\s*`?([^`\s—–]+)`?\s*[—–-]+\s*(\S.*)$", line)
        if m:
            out[m.group(1).lower().removeprefix("http://")] = m.group(2).strip()
    return out


def section_line_ranges(text, title_substr):
    """A címsorok (`##`–`####`), amelyek címében a részlet áll: [(első, utolsó)] 1-alapú
    sorszám-tartomány a címsortól a következő azonos vagy magasabb szintű címsorig."""
    lines = (text or "").splitlines()
    out, start, level, in_fence = [], None, None, False
    for i, line in enumerate(lines, 1):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        m = None if in_fence else HEADING_RE.match(line)
        if not m:
            continue
        if start is not None and len(m.group(1)) <= level:
            out.append((start, i - 1))
            start = None
        if start is None and title_substr in m.group(2):
            start, level = i, len(m.group(1))
    if start is not None:
        out.append((start, len(lines)))
    return out


def http_exempt(hostport, exceptions):
    host = hostport.split(":")[0]
    return hostport in exceptions or host in exceptions


def tls_connections(plan_text):
    """A terv `TLS-kapcsolatok` táblája: (fejléc, [{oszlop: cella}], [sorszámok])."""
    body = section_body(plan_text or "", sec("plan_tls_connections"))
    if not body:
        return [], [], []
    lines = body.splitlines()
    header, rows, nums = [], [], []
    base = (plan_text or "").splitlines()
    for line in lines:
        mm = TABLE_ROW_RE.match(line.strip())
        if not mm:
            continue
        cells = split_cells(mm.group(1))
        if not header:
            header = [strip_cell(c) for c in cells]
            continue
        if all(set(c.strip()) <= set("-: ") for c in cells):
            continue
        rows.append({header[i] if i < len(header) else str(i): strip_cell(c) for i, c in enumerate(cells)})
        try:
            nums.append(base.index(line) + 1)
        except ValueError:
            nums.append(0)
    return header, rows, nums


AI_FIELD_KEYS = {"target": "f_ai_target", "code": "f_ai_project_code", "repo": "f_ai_repo",
                 "command": "f_ai_command"}


def alespec_issue_settings(conventions_text):
    """A `conventions.md` „Ale-spec hibajelentés” szakasza: {"present": bool, kulcs: érték|None}
    (a kulcsok: `target`, `code`, `repo`, `command`)."""
    body = section_body(conventions_text or "", sec("cv_alespec_issue"))
    out = {"present": bool(body)}
    for key, fk in AI_FIELD_KEYS.items():
        m = re.search(r"^[ \t]*[-*]?[ \t]*\*\*" + re.escape(fld(fk)) + r":\*\*[ \t]*(.*)$", body or "",
                      re.MULTILINE | re.IGNORECASE)
        value = m.group(1).strip().strip("`").strip() if m else None
        out[key] = None if not value or value.lower() in EMPTY or value.startswith("_") else value
    return out


PATH_TOKEN_RE = re.compile(r"`([^`\s]+)`")


def planned_change_paths(plan_text):
    """A `[P-…]` címsorú szakaszok backtickes, útvonalnak látszó tokenjei (`a/b.yaml`,
    `Dockerfile`, `x.py:12-40` → `x.py`) — a telepítést érintés fájl-jelének bemenete."""
    out, inside, level = [], False, 0
    for line in (plan_text or "").splitlines():
        h = HEADING_RE.match(line)
        if h:
            hashes = len(line) - len(line.lstrip("#"))
            if re.search(r"\[P-[^\]]+\]", line):
                inside, level = True, hashes
                continue
            if inside and hashes <= level:
                inside = False
            continue
        if not inside or line.lstrip().startswith("|"):
            continue
        for tok in PATH_TOKEN_RE.findall(line):
            tok = re.sub(r":[\d,\-–]+$", "", tok)
            if "/" in tok or re.search(r"\.[A-Za-z0-9]{1,8}$", tok) or re.match(r"^[A-Z][\w.-]*file", tok):
                if not tok.startswith(("http://", "https://", "$", "{", "<")):
                    out.append(tok)
    return out


def deploy_affected_by_paths(paths, globs):
    """A telepítést érintés fájl-jele: a `paths` közül azok, amelyek a `Telepítési
    fájlok` valamelyik mintájára illeszkednek (rendezett lista). Üres mintalista → []."""
    regexes = [_glob_regex(g) for g in globs or [] if g.strip()]
    hits = []
    for p in paths or []:
        norm = str(p).strip().strip("`").lstrip("./")
        if norm and any(r.match(norm) for r in regexes):
            hits.append(norm)
    return sorted(set(hits))


# ── A tesztelési segédkód (`## Tesztelési segédkód`) ─────────────────────────
# A projekt mock-, stub-, teszt-app- és segédscript-mappái egy `| Glob | Miért |` táblában; ami
# nincs felsorolva, termék. A szakasz opcionális: hiánya vagy üres táblája a mai viselkedés (minden
# változás termék-változás). A termék-változás döntése a `run-tests.py` `cycle_product_change`-é.
SUPPORT_CODE_CMD = "/as-project-setup support-code"


def support_code(conventions_text):
    """A segédkód-tábla olvasata: {"declared": áll-e a szakasz, "globs": [minta], "rows": [(sor, minta)],
    "errors": [üzenet], "items": [kötött-mező tétel]}. Hiba: üres `Glob` cella, abszolút út, `..`-t
    tartalmazó minta, ismétlődő sor — a sor helyével és a pótlás parancsával."""
    title = sec("cv_support_code")
    out = {"declared": _has_heading(conventions_text or "", title), "globs": [], "rows": [], "errors": [],
           "items": []}
    if not out["declared"]:
        return out
    cmd = commands(SUPPORT_CODE_CMD)

    def item(line, found, msg):
        out["items"].append({"key": "support-code", "field": fld("f_sc_glob"), "section": title, "line": line,
                             "found": found, "allowed": [], "suggestion": None, "command": cmd, "message": msg})
        out["errors"].append(msg)

    seen = {}
    for line, cells in _conditions_rows(conventions_text, title):
        pattern = (cells[0] if cells else "").replace("`", "").strip()
        if not pattern or pattern.lower() in EMPTY:
            item(line, " | ".join(cells), ui("dp_sc_empty", v1=title, line=line, cmd=cmd))
            continue
        norm = pattern.replace("\\", "/")
        if norm.startswith("/") or re.match(r"^[A-Za-z]:/", norm):
            item(line, pattern, ui("dp_sc_absolute", v1=title, line=line, found=pattern, cmd=cmd))
            continue
        if ".." in norm.split("/"):
            item(line, pattern, ui("dp_sc_dotdot", v1=title, line=line, found=pattern, cmd=cmd))
            continue
        key = norm.lstrip("./")
        if key in seen:
            item(line, pattern, ui("dp_sc_duplicate", v1=title, line=line, found=pattern, first=seen[key], cmd=cmd))
            continue
        seen[key] = line
        out["rows"].append((line, pattern))
        out["globs"].append(pattern)
    return out


def support_code_globs(conventions_text):
    """A segédkód-tábla érvényes mintái (a hibás sorok nélkül)."""
    return support_code(conventions_text)["globs"]


def support_code_errors(conventions_text):
    """A segédkód-tábla sor-hibái kötött-mező tételként (a `conventions-check.py values` listájába)."""
    return support_code(conventions_text)["items"]


def _level2_sections(text):
    """A szöveg `## ` szakaszai: {cím: törzs} (a cím előtti rész kulcsa ""); kódblokkon belül nem bont.
    A törzs sorvégi szóközei és a széleken álló üres sorok nem számítanak."""
    out, key, buf, in_fence = {}, "", [], False

    def flush():
        lines = [l.rstrip() for l in buf]
        while lines and not lines[0]:
            lines.pop(0)
        while lines and not lines[-1]:
            lines.pop()
        out[key] = out.get(key, "") + "\n".join(lines)

    for line in (text or "").splitlines():
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
        m = None if in_fence else re.match(r"^##\s+(.*?)\s*$", line)
        if m:
            flush()
            key, buf = m.group(1), []
            continue
        buf.append(line)
    flush()
    return out


def conventions_changed_outside(old_text, new_text, keep=("cv_support_code",)):
    """A két `conventions.md` mely `## ` szakaszaiban tér el — a `keep` kulcsok szakaszai nélkül.
    Rendezett címlista (üres: csak a megtartott szakaszok változtak, vagy semmi). Hiányzó régi szöveg
    (a fájl a fő ágon nem állt) → minden nem megtartott szakasz eltérés."""
    titles = [sec(k).lower() for k in keep]

    def kept(title):
        return any(t and t in title.lower() for t in titles)

    old = _level2_sections(old_text) if old_text is not None else {}
    new = _level2_sections(new_text)
    return sorted(t or "—" for t in set(old) | set(new) if not kept(t) and old.get(t) != new.get(t))


def tag_names_registry(tag):
    """A csomag-címke tárolót nevez-e: `host.tld[:port]/…` vagy `localhost[:port]/…`
    (konténer-registry, artefakt-tár) — egy puszta `app:1.2.3` nem az."""
    if not tag or "/" not in tag:
        return False
    first = tag.split("/", 1)[0]
    return "." in first or ":" in first or first == "localhost"


def builds_deployer(plan_text):
    """A terv kimondja-e, hogy a ciklus a telepítőt építi (`**<A ciklus a telepítőt
    építi>:** igen`). Csak ebben a ciklusban állhat `dev-test` sor `needed` / `planned`
    deploy mellett: a `06` tervezett taskként tölti ki a deploy-szakaszt."""
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_builds_deploy")) + r":\*\*[ \t]*`?(\w+)",
                  plan_text or "", re.MULTILINE | re.IGNORECASE)
    return bool(m) and m.group(1).lower() in ("igen", "yes", "true")


# ── egy cella parancsai ─────────────────────────────────────────────────────

def split_commands(cell):
    """Egy cella parancsai `;` mentén — idézőjelen, `$(…)`-on és backticken
    BELÜL a `;` nem vág (`a "x;y" ; b` → két parancs). A darabok az eredeti
    szövegből jönnek (nem a tokenekből), így a futtatott parancs bájtra az,
    ami a cellában áll. A `;;` (case-ág) nem határ."""
    out, cur = [], []
    quote = None
    depth = 0
    i, n = 0, len(cell or "")
    text = cell or ""
    while i < n:
        ch = text[i]
        if ch == "\\" and quote != "'" and i + 1 < n:
            cur.append(text[i:i + 2])
            i += 2
            continue
        if quote:
            if ch == quote:
                quote = None
            cur.append(ch)
        elif ch in ("'", '"', "`"):
            quote = ch
            cur.append(ch)
        elif ch == "$" and i + 1 < n and text[i + 1] == "(":
            depth += 1
            cur.append("$(")
            i += 2
            continue
        elif ch == "(" and depth:
            depth += 1
            cur.append(ch)
        elif ch == ")" and depth:
            depth -= 1
            cur.append(ch)
        elif ch == ";" and not depth:
            if i + 1 < n and text[i + 1] == ";":
                cur.append(";;")
                i += 2
                continue
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
        i += 1
    out.append("".join(cur).strip())
    return [c for c in out if c]


# ── változók ────────────────────────────────────────────────────────────────

VAR_REF_RE = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)[^}]*\}|\$([A-Za-z_][A-Za-z0-9_]*)")
VAR_ASSIGN_RE = re.compile(r"(?:^|[\s;&|(])(?:export\s+|local\s+|readonly\s+)?([A-Za-z_][A-Za-z0-9_]*)=")
_SINGLE_QUOTED_RE = re.compile(r"'[^']*'")


def cell_variables(row):
    """A sor parancs-celláinak hivatkozott változói, amelyeket a sor maga NEM
    állít be (`export X=…`, `X=… cmd`). Egyszeres idézőjelen belül nincs
    behelyettesítés, az kimarad. Sorrendtartó, ismétlés nélkül."""
    refs, assigned = [], set()
    for key in COMMAND_CELLS:
        value = row.get(key) or ""
        if is_empty(value):
            continue
        assigned.update(VAR_ASSIGN_RE.findall(value))
        for a, b in VAR_REF_RE.findall(_SINGLE_QUOTED_RE.sub("", value)):
            name = a or b
            if name not in refs:
                refs.append(name)
    return [v for v in refs if v not in assigned]


def unresolved_variables(rows, environ=None):
    """{változó: [kategóriák]} — a sorok hivatkozott, sehol be nem állított
    változói (a hívó előbb a `.alespec-secrets/` mappát tölti be)."""
    env = os.environ if environ is None else environ
    missing = {}
    for row in rows:
        for name in cell_variables(row):
            if name not in env:
                missing.setdefault(name, [])
                if row["kategoria"] not in missing[name]:
                    missing[name].append(row["kategoria"])
    return missing


# ── lint ────────────────────────────────────────────────────────────────────

MUST, SUGGESTED = "must", "suggested"
STOPWORDS = {"zöld", "zold", "kész", "kesz", "pl.", "pl", "green", "ready", "vagy",
             "után", "utan", "e.g.", "eg.", "or", "after", "when", "ha", "lásd", "see"}
ACCENT_RE = re.compile(r"[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]")
PATH_LIKE_RE = re.compile(r"/|\.[A-Za-z0-9]{1,5}$")
PROSE_FIRST_RE = re.compile(r"[a-záéíóöőúüű]+\.")
CELL_LABELS = {"elofeltetel": ui("dp_col_precondition"), "parancs": ui("dp_col_command"),
               "takaritas": ui("dp_col_cleanup"), "elokeszites": ui("dp_col_preparation")}
SONAR_ADVICE = ui("dp_sonar_advice")
ADVICE = ui("dp_cell_advice")


def _prep(cell):
    """A helyőrzők és a behelyettesítések semleges tokenre cserélve — a `{round}`
    és a `$(…)` ne adjon hamis jelzést a szó-szintű szabályoknak."""
    c = cell.replace("{round}", "ROUND").replace("{phase}", "PHASE").replace("{cycle}", "CYCLE")
    prev = None
    while prev != c:
        prev = c
        c = re.sub(r"\$\([^()]*\)", "SUBST", c)
    return re.sub(r"\$\{[A-Za-z_][A-Za-z0-9_]*[^}]*\}", "VAR", c)


def _tokens(cell):
    """[(token, idézőjeles-e)] parancsonként, `shlex`-szel; ValueError a hibás idézésre."""
    lex = shlex.shlex(cell, posix=False, punctuation_chars=";&|")
    lex.whitespace_split = True
    commands, cur = [], []
    for tok in lex:
        if tok in (";", "&&", "||", "|", "&", ";;"):
            if cur:
                commands.append(cur)
            cur = []
            continue
        quoted = len(tok) >= 2 and tok[0] == tok[-1] and tok[0] in "\"'"
        cur.append((tok, quoted))
    if cur:
        commands.append(cur)
    return commands


def _sh_syntax(cell):
    """Az `sh -n` hibaüzenete, vagy None. Windowson (nincs `sh`) None."""
    if os.name == "nt" or not shutil.which("sh"):
        return None
    try:
        proc = subprocess.run(["sh", "-n", "-c", cell], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode == 0:
        return None
    lines = (proc.stderr or "").strip().splitlines() or [ui("dp_w_syntax")]
    return lines[-1][:120]


SONAR_TOKENS = {"sonar", "sonar-scanner", "sonar:sonar", "sonarqube"}


def _is_sonar_token(tok):
    t = tok.strip("\"'").lower()
    return (t in SONAR_TOKENS or t.endswith("/sonar-scanner") or t.startswith("-dsonar.")
            or t.endswith("sonar-scanner-cli"))


def lint_cell(value):
    """Egy parancs-cella megállapításai: [(szabály, súlyosság, üzenet)]."""
    out = []
    if is_empty(value):
        return out
    if "`" in value:
        out.append(("G1", MUST, ui("dp_c051")))
    bare = _SINGLE_QUOTED_RE.sub("''", value)
    bare = re.sub(r'"(?:\\.|[^"\\])*"', '""', bare)
    bare = _prep(bare)
    if re.search(r"(^|\s)\((?!\()", bare):
        out.append(("G2", MUST, ui("dp_c052")))
    syntax = _sh_syntax(value)
    if syntax:
        out.append(("S1", MUST, ui("dp_c053", syntax=syntax)))
    try:
        commands = _tokens(_prep(value))
    except ValueError as exc:
        if not syntax:
            out.append(("S1", MUST, ui("dp_c063", exc=exc)))
        return out
    sonar = sorted({tok for cmd in commands for tok, _q in cmd if _is_sonar_token(tok)})
    if sonar:
        out.append(("G7", MUST, ui("dp_c054", v1="`, `".join(sonar))))
    for cmd in commands:
        for tok, quoted in cmd:
            if quoted:
                continue
            if ACCENT_RE.search(tok) and not PATH_LIKE_RE.search(tok):
                out.append(("G3", SUGGESTED, ui("dp_c064", v1=tok[:30])))
            if tok.lower() in STOPWORDS:
                out.append(("G4", SUGGESTED, ui("dp_c065", tok=tok)))
        first = cmd[0][0] if cmd else ""
        if first and (PROSE_FIRST_RE.fullmatch(first.lower()) or first.lower() in STOPWORDS):
            out.append(("G5", SUGGESTED, ui("dp_c062", first=first)))
    return out


def lint_run_table(text, section=None):
    """A gépi futtatási tábla MINDEN sorának statikus ellenőrzése, futtatás és
    fázis-szűrés nélkül.

    Visszaad: (sorok, megállapítások); egy megállapítás dict: `sor` (a
    dokumentum sorszáma), `kategoria`, `oszlop`, `szabaly`, `sulyossag`
    (`must` / `suggested`), `uzenet`, `javaslat`. Üres sorlista = nincs tábla."""
    rows = parse_matrix(text, section, with_meta=True)
    findings = []
    for row in rows:
        if row["_fejlec"] is not None and row["_cellak"] != row["_fejlec"]:
            findings.append({
                "sor": row["_sor"], "kategoria": row["kategoria"], "oszlop": "—",
                "szabaly": "G6", "sulyossag": MUST,
                "uzenet": ui("dp_d_cells", v1=row['_cellak'], v2=row['_fejlec']),
                "javaslat": ui("dp_d_pipe")})
        if row.get("planned") is not None:
            continue            # a tervezett sor parancsát az építő ciklus írja; a munkakönyvtár is akkor jön létre
        wd = (row.get("munkakonyvtar") or "").strip().strip("`")
        if wd and wd.lower() not in EMPTY and not Path(wd).is_dir():
            findings.append({
                "sor": row["_sor"], "kategoria": row["kategoria"], "oszlop": fld("f_workdir"),
                "szabaly": "WD1", "sulyossag": MUST, "uzenet": ui("rt_d_wd1_msg", wd=wd),
                "javaslat": ui("rt_d_wd1_fix")})
        for key in COMMAND_CELLS:
            for code, severity, message in lint_cell(row[key]):
                findings.append({
                    "sor": row["_sor"], "kategoria": row["kategoria"],
                    "oszlop": CELL_LABELS[key], "szabaly": code, "sulyossag": severity,
                    "uzenet": message, "javaslat": SONAR_ADVICE if code == "G7" else ADVICE})
        # PR1 — az `Előkészítés` / `Takarítás` cellában hivatkozott szkript létezik és futtatható
        for key in ("elokeszites", "takaritas"):
            for script, kind, problem in _script_problems(row.get(key) or ""):
                findings.append({
                    "sor": row["_sor"], "kategoria": row["kategoria"], "oszlop": CELL_LABELS[key],
                    "szabaly": "PR1", "sulyossag": MUST, "szkript": script,
                    "hianyzik": kind == "missing",
                    "uzenet": ui("dp_w_script", script=script, problem=problem),
                    "javaslat": ui("dp_d_stack_script")})
        # PR2 — régi, `Előkészítés` oszlop nélküli tábla, az `Előfeltétel` stacket indít
        if not row.get("_has_prep") and STACK_START_RE.search(row.get("elofeltetel") or ""):
            findings.append({
                "sor": row["_sor"], "kategoria": row["kategoria"], "oszlop": CELL_LABELS["elofeltetel"],
                "szabaly": "PR2", "sulyossag": SUGGESTED,
                "uzenet": ui("dp_d_prereq_starts"),
                "javaslat": ui("dp_d_prereq_fix")})
    return rows, findings


STACK_START_RE = re.compile(r"(docker|podman)[- ]compose\b[^;|]*\bup\b|\bcompose\s+up\b|\bkubectl\s+apply\b|"
                            r"\b(start|up)[-_]?(stack|env)\b|\bnpm\s+run\s+start\b", re.IGNORECASE)


def _script_problems(cell):
    """[(szkript, fajta, probléma)] — a cella szkript-hivatkozásai, amelyek nem léteznek, vagy
    közvetlen hívásnál nem futtathatók. A `fajta` nyelvfüggetlen (`missing` · `not_executable`),
    a `probléma` a felület nyelvén. Csak a kérdésesen fájl-útvonalú tokeneket nézi."""
    out = []
    for cmd in split_commands(cell):
        try:
            toks = shlex.split(cmd)
        except ValueError:
            continue
        for pos, tok in enumerate(toks):
            if not re.search(r"\.(sh|py|ps1|bash)$", tok) and not tok.startswith("./"):
                continue
            if tok.startswith(("$", "{", "<")) or "*" in tok:
                continue
            path = Path(tok)
            if not path.exists():
                out.append((tok, "missing", ui("dp_c066")))
            elif pos == 0 and not os.access(path, os.X_OK):
                out.append((tok, "not_executable", ui("dp_c067")))
    return out


def format_finding(item):
    weight = "Must fix" if item["sulyossag"] == MUST else "Suggested"
    return (ui("dp_w_finding", v1=item['szabaly'], weight=weight, v2=item['sor'], v3=item['kategoria'], v4=item['oszlop'], v5=item['uzenet'], v6=item['javaslat']))


if __name__ == "__main__":
    print(ui("dp_module_only"), file=sys.stderr)
    sys.exit(2)


# ── a `conventions.md` `## Review and merge` szekciója ─────────────────────────
# A mezőnevek és az értékek ANGOL literálok (a ciklusvégi skillek erre illesztenek),
# ezért itt nincs nyelvi kulcs. Egy olvasó, négy hívó.
_RM_SECTION = "review and merge"
_RM_FIELD_RE = re.compile(r"^\s*-?\s*\*\*(?P<key>[^:*]+):\*\*[ \t]*(?P<val>.*?)\s*$", re.MULTILINE)


def read_review_and_merge(conventions_path="conventions.md"):
    """A `## Review and merge` szekció mezői {kisbetűs kulcs: érték} alakban.

    Hiányzó fájl vagy szekció → üres dict; a sablon kitöltetlen sora (`yes | no`)
    nem érték."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except (OSError, TypeError):
        return {}
    section = None
    for block in re.split(r"^##\s+", text, flags=re.MULTILINE)[1:]:
        head, _, body = block.partition("\n")
        if head.strip().lower() == _RM_SECTION:
            section = body
            break
    if section is None:
        return {}
    out = {}
    for m in _RM_FIELD_RE.finditer(section):
        val = m.group("val").strip().strip("`")
        if "|" in val:
            continue
        out[m.group("key").strip().lower()] = val
    return out


def flag_on(value):
    return (value or "").strip().lower() in ("yes", "igen", "true", "on")


def pr_submission(conventions_path="conventions.md"):
    """A `PR submission` mező: True / False, vagy None, ha hiányzik vagy érvénytelen."""
    value = (read_review_and_merge(conventions_path).get("pr submission") or "").strip().lower()
    value = value.split()[0].strip("`") if value else ""
    if value in ("yes", "igen", "true", "on"):
        return True
    if value in ("no", "nem", "false", "off"):
        return False
    return None



# ── `undecided` — a még el nem döntött, nem-mag mező ─────────────────────────
# A `00` javasolt-értékes táblájában bármelyik nem-mag sorra mondható: `undecided` (angol
# literál, fordítás nélkül, mint a `PR submission` értékei). A script nem talál ki helyette
# értéket: a mező nevével, a javaslattal és a `/as-project-setup <szakasz>` paranccsal áll
# meg (`exit 2`); a fázis belépője (`main-ahead-check.py`) pedig a skill szükséges mezői
# szerint nem engedi tovább. A deploy két állapot-mezője külön úton megy (`deploy_state`):
# ott az `undecided` egy az öt állapotból, és nem állít meg.

# mező-kulcs → (a `/as-project-setup` szakasz-argumentuma, [(szakasz, mező | None)]).
# A szakasz `sec`-kulcs, vagy `=`-vel kezdve literál cím; a `None` mező: a szakasz bármely
# sora (`undecided` önálló sorként, vagy `**Mező:** undecided`).
UNDECIDED_FIELDS = {
    "architecture": ("architecture", [("cv_architecture", None)]),
    "test_report": ("test-report", [("cv_test_reporting", None)]),
    "review_and_merge": ("review-and-merge", [("cv_review_and_merge", "PR submission"),
                                              ("cv_review_and_merge", "Skip PR validation if unchanged")]),
    "https": ("https", [("cv_tls", None)]),
    "issue_report": ("issue-report", [("cv_alespec_issue", None)]),
    "versioning": ("versioning", [("cv_versioning", None)]),
    "references": ("references", [("cv_references", None)]),
}

# A skill (normalizált név, `as-` nélkül) → a szükséges nem-mag mezők. A belépő ebből dönti
# el, hogy a skill indulhat-e: egy `undecided` szükséges mező → `exit 1`, a pótlás
# parancsával. A deploy nem állít meg (a `write-spec` csak figyelmeztet).
SKILL_REQUIRED_FIELDS = {
    # a ciklusok előfeltétele: az architektúra és a projekt-dokumentációk a `00`-ban megadva (vagy
    # kimondva, hogy még nem — indokkal); a teszt-konvenciókat a `test_conventions_state` méri
    "add-cycles": ("architecture", "references"),
    "add-cycle-before-current": ("architecture", "references"),
    "write-spec": (),
    "write-code-plan": ("architecture", "https", "test_report", "review_and_merge"),
    "write-test-plan": ("test_report", "architecture"),
    "write-tasks": ("test_report",),
    "implement": ("test_report",),
    "manual-test-plan": ("test_report",),
    "analyze": ("test_report", "architecture"),
    "validate": ("test_report", "architecture"),
    "validate-quick-flow": ("test_report", "https"),
    "quick-flow": ("architecture", "review_and_merge"),
    "small-change": ("review_and_merge",),
    "doc-sync": ("references", "review_and_merge", "test_report"),
    "merge-deploy-test": ("review_and_merge", "versioning", "https"),
    "create-pr": ("review_and_merge", "versioning"),
    "merge": ("review_and_merge", "versioning"),
    "external-review-create": ("review_and_merge",),     # a `Szolgáltató` a Merge stratégia mezője, a PR-é
    "external-review-process": ("review_and_merge",),
}

# A `specs/test-conventions.md` „még nincs megadva” nyilatkozata (a `00` írja, ha a felhasználó még nem
# adja meg): egy `**Állapot:** még nincs megadva — <indok>` / `**Status:** not provided yet — <reason>`
# sor. A fájl ilyenkor csak a döntés nyoma — a TC8 kapu és az olvasók úgy kezelik, mint a hiányzót.
TEST_CONVENTIONS = "specs/test-conventions.md"
_TC_NOT_YET_RE = re.compile(r"^\s*\*\*(?:Állapot|Status):\*\*\s*(?:még nincs megadva|not provided yet)\b",
                            re.IGNORECASE | re.MULTILINE)


def deploy_gate_active(info):
    """A projekt kezel-e telepítést: `ready` dev deploy, vagy a próba-telepítés `ready` / `planned` /
    `needed` (az `undecided` és a `not-needed` nem). Csak ekkor él a telepítést érintő ciklus kipróbálása —
    a tervezés kapuja (`analyze-gate-check.py` DA) és a validálás (`run-tests.py`: PS1, `package-smoke`,
    próba-telepítés) ugyanezt a szabályt hívja."""
    return bool(info) and (info.get("state") == "ready"
                           or info.get("trial_status") in ("ready", "planned", "needed"))




def lld_pointer(conventions_text):
    """A `## Projekt referenciák` (`cv_references`) szakasz `LLD` sorának mutatója — vagy None, ha a sor
    hiányzik, üres, sablon-helyőrző (`_(…)_`), `—`, `undecided`, vagy „nincs / még nincs”. Az
    `/as-add-cycles` addig nem indul, amíg nincs megadva: a ciklusok tervezése ebből indul. A sor alatti
    felsorolás (több Confluence-oldal) is mutató: ilyenkor az első eleme."""
    return _reference_pointer(conventions_text, "lld")


def _reference_pointer(conventions_text, kind):
    """A `cv_references` szakasz egy mutató-sora; az olvasó az `alespec_plugin`-é (a `command` plugin
    csak azt importálhatja), a keret a szakasz törzsét adja át neki."""
    import alespec_plugin
    body = section_body(conventions_text or "", _section_title("cv_references"))
    return alespec_plugin.reference_pointer(body, kind)


def knowledge_base_pointer(conventions_text):
    """A `## Projekt referenciák` szakasz *Céges tudásbázis* / *Company knowledge base* sorának mutatója
    (egy Confluence-tér vagy -oldal, wiki, SharePoint-webhely URL-je, vagy egy útvonal) — vagy None (hiányzó sor, helyőrző, `—`,
    `undecided`, „nincs”). A `knowledge-base` plugin (a forrás-pontok és a review) innen veszi a címet."""
    return _reference_pointer(conventions_text, "knowledge_base")


def confluence_publish_target(conventions_text):
    """A `## Projekt referenciák` szakasz *Generált dokumentumok a Confluence-ben* / *Generated docs in
    Confluence* sorának mutatója (a projekt Confluence-mappájának vagy szülőoldalának URL-je) — vagy None.
    A `confluence-docbridge` plugin `doc-sync` példánya e mappa alatti saját mappáiba teszi fel a `docs-generated/` dokumentumait."""
    return _reference_pointer(conventions_text, "publish")


def test_conventions_state(root="."):
    """A `specs/test-conventions.md` állapota: `missing` (nincs fájl) · `not-yet` (a „még nincs
    megadva” nyilatkozat) · `present` (a regiszter)."""
    path = Path(root) / TEST_CONVENTIONS
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return "missing"
    return "not-yet" if _TC_NOT_YET_RE.search(text) else "present"


_UNDECIDED_LINE_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*\*(?P<key>[^*]+?):\*\*\s*)?`?undecided`?(?:\s|$|[—–])",
    re.IGNORECASE)


def is_undecided(value):
    """Igaz, ha az érték az `undecided` literál (backtickkel vagy anélkül, utána indokkal is)."""
    word = (value or "").replace("`", "").strip().lower()
    return word == UNDECIDED or word.startswith(UNDECIDED + " ")


def _section_title(ref):
    return ref[1:] if ref.startswith("=") else sec(ref)


def _has_heading(text, title):
    """Áll-e a szövegben (kódblokkon kívül) a `title`-t tartalmazó címsor."""
    in_fence = False
    for line in (text or "").splitlines():
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        m = None if in_fence else HEADING_RE.match(line)
        if m and title in m.group(2):
            return True
    return False


_FORMAT_LABELS = ("Konvenciók formátuma", "Conventions format")
# A mai `conventions.md` formátuma (a jelölő értéke). A jelölő mondja meg, melyik alak áll a
# fájlban, ha egy kapu által olvasott szerkezet jelentése változik: `3` — a két Sonar-mező
# (`Sonar mode in cycle`, `Sonar mode in CI`) a régi `Sonar mode` / `Sonar in CI` helyén; `4` — a
# `## Teszt-riportolás` tábla `Futtatási kategóriák` oszlopa (a riport-kapu csak a lefutott
# kategóriák sorait kéri számon); `5` — a `## Telepítést érintő változások` feltétel-táblája és a
# két dev-deploy mező (a `Telepítési fájlok` mező helyén); `6` — a `## Kódelemzés` szakasz
# (`Kódelemző`) és a statikus tábla `plugin: <név>` cellája — a plugin-modell újraírásával ez a
# tartalom megszűnt (a plugin-példányok a `.alespec-plugins/`-ben); `7` — a `## Statikus és
# biztonsági ellenőrzések` tábla megszűnt: a gyors ellenőrzések az `implement_check` pont
# `command` példányai (a `conventions-check.py upgrade --apply` a tábla soraiból példányt hoz
# létre, és törli a szakaszt).
# `9` — a futtatási és a riport-tábla `Munkakönyvtár` oszlopa, a verzió-szinkron kis táblája (modul ·
# munkakönyvtár · parancs) a mező helyén, a `planned — <parancs>` sor.
# `10` — a `Ciklusvégi dev-teszt` mező (`nem` alapértékkel); a deploy- és a próba-állapot `undecided` értéke
# megszűnt (`not-needed — <indok>` lesz belőle); a frissítés soronként átírható táblát kérdez.
CONVENTIONS_FORMAT = 10

# A félkész `conventions.md` állapotmezője — mindig angolul, a projekt nyelvétől függetlenül: egy
# üres projektben a plugin-beállítás (`./alespec plugin setup <kód>`) hozza létre a fájlt
# a saját soraival, ezzel a mezővel; a projekt-beállítás a minőségi ellenőrzés után törli. Amíg áll,
# a `main-ahead-check.py` minden fázist megállít (a `/as-project-setup` átmegy).
SETUP_STATE_FIELD = "Setup state"
SETUP_PLUGINS_ONLY = "plugins-only"
_SETUP_STATE_RE = re.compile(r"^\s*[-*]?\s*\*\*" + re.escape(SETUP_STATE_FIELD) + r":\*\*[ \t]*`?([\w-]+)",
                             re.MULTILINE)


def setup_state(conventions_text):
    """A `**Setup state:**` mező értéke (pl. `plugins-only`), vagy None, ha a mező nincs (a kész fájl)."""
    m = _SETUP_STATE_RE.search(conventions_text or "")
    return m.group(1) if m else None


def format_marker(conventions_text):
    """A formátum-jelölő értéke (szám), vagy None, ha nincs jelölő."""
    labels = set(_FORMAT_LABELS) | {fld("f_conventions_format")}
    rx = re.compile(r"\*\*(?:" + "|".join(re.escape(x) for x in labels) + r"):\*\*[ \t]*`?(\d+)?")
    m = rx.search(conventions_text or "")
    if not m:
        return None
    return int(m.group(1)) if m.group(1) else 0


def has_format_marker(conventions_text):
    """Igaz, ha a `conventions.md` a mai formátum-jelölőt hordozza (a régebbi érték régi alak)."""
    value = format_marker(conventions_text)
    return value is not None and value >= CONVENTIONS_FORMAT


# ── A visszaküldött tételek (`*-input-from-next.md`) ─────────────────────────
# Egy későbbi tervezési fázis a korábbi fázis dokumentumában talált hiányt egy átadó fájlba
# írja; a tétel fejsora: `- [ ] Nnn — forrás: <fázis> … · célfázis: <fázis>` (angol projektben
# `source:` / `target phase:`). A spec-fájl tételének célfázisa mindig a `02`; a terv-fájlé a
# fejsor szerint `03a` vagy `03b` (hiányzó mezőnél `03a` — a kapu így sem enged át nyitott
# tételt). Az `analyze-gate-check.py` (`NX4`) és a `cycle-status.py` olvassa.
SEND_BACK_FILES = (("spec-input-from-next.md", "02"), ("plan-input-from-next.md", "03a"))
_SEND_BACK_ITEM_RE = re.compile(r"^- \[ \] (N\d+)\b(.*)$", re.MULTILINE)
_SEND_BACK_TARGET_RE = re.compile(r"(?:célfázis|target phase)\s*:\s*`?(02|03a|03b)\b", re.IGNORECASE)
_SEND_BACK_SOURCE_RE = re.compile(r"(?:forrás|source)\s*:\s*`?(03a|03b|04)\b", re.IGNORECASE)


_SEND_BACK_ANY_RE = re.compile(r"^- \[([ xX])\] (N\d+)\b(.*)$", re.MULTILINE)
# The machine line `input-from-next.py add` writes under every item: the pair and the batch number.
_SEND_BACK_NX_RE = re.compile(r"<!--\s*nx:\s*(03a|03b|04)\s*→\s*(02|03a|03b)\s+batch=(\d+)\s*-->")


def send_back_items(cycle_dir):
    """Every sent-back item of the cycle: [{file, id, status (open/closed), source, target, pair, batch}], in
    the order of the files. `batch` is the number of the machine line (`<!-- nx: <sender>→<target>
    batch=<n> -->`), or None if the item has none (a hand-written item — the gate's `NX6`)."""
    out = []
    for name, default in SEND_BACK_FILES:
        try:
            text = (Path(cycle_dir) / name).read_text(encoding="utf-8")
        except OSError:
            continue
        heads = list(_SEND_BACK_ANY_RE.finditer(text))
        for i, m in enumerate(heads):
            body = text[m.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
            target = _SEND_BACK_TARGET_RE.search(m.group(3))
            source = _SEND_BACK_SOURCE_RE.search(m.group(3))
            nx = _SEND_BACK_NX_RE.search(body)
            tgt = default if default == "02" or not target else target.group(1).lower()
            src = source.group(1).lower() if source else "?"
            out.append({"file": name, "id": m.group(2), "status": "open" if m.group(1) == " " else "closed",
                        "target": tgt, "source": src,
                        "pair": f"{nx.group(1)}→{nx.group(2)}" if nx else f"{src}→{tgt}",
                        "batch": int(nx.group(3)) if nx else None})
    return out


def open_send_back_items(cycle_dir):
    """A ciklus nyitott visszaküldött tételei: [{file, id, source, target, pair, batch}], a fájlok sorrendjében."""
    return [{k: v for k, v in it.items() if k != "status"} for it in send_back_items(cycle_dir)
            if it["status"] == "open"]


def send_back_command(target, cycle_dir):
    """A célfázis parancsa a mai argumentum-alakjával (a platform előtagjával)."""
    cyc = Path(cycle_dir).as_posix().rstrip("/")
    return commands({"02": f"/as-write-spec {Path(cyc).name}",
                     "03a": f"/as-write-code-plan input: @{cyc}",
                     "03b": f"/as-write-test-plan input: @{cyc}"}[target])


def missing_sections(conventions_text):
    """A jelölővel bíró `conventions.md`-ből hiányzó nem-mag szakaszok: {mező-kulcs: a
    szakasz címe}. A hiányzó szakasz el nem döntött — nem „nincs előírás”: egy régi
    beállításból kimaradt szakaszt a keret nem tölthet ki hallgatólagos értékkel. A jelölő
    nélküli (régi) fájlt a belépő formátum-kapuja állítja meg, itt üres a válasz."""
    if not has_format_marker(conventions_text):
        return {}
    out = {}
    for key, (_arg, places) in UNDECIDED_FIELDS.items():
        title = _section_title(places[0][0])
        if not _has_heading(conventions_text, title):
            out[key] = title
    return out


def undecided_fields(conventions_text):
    """A `conventions.md` el nem döntött nem-mag mezői: {mező-kulcs: (a mező / szakasz
    neve, a pótlás parancsa)} — a parancs a `lang_keys.commands()`-on át, a platform
    alakjában. A jelölővel bíró fájlból hiányzó szakasz is el nem döntött
    (`missing_sections`)."""
    out = {}
    for key, (arg, places) in UNDECIDED_FIELDS.items():
        for ref, field in places:
            body = section_body(conventions_text or "", _section_title(ref))
            hit = None
            for line in body.splitlines():
                if field is None and line.strip().startswith("|") and any(
                        c.strip().strip("`").lower() == UNDECIDED for c in split_cells(line.strip().strip("|"))):
                    hit = _section_title(ref)       # egy táblacella (a verzió-szinkron táblája)
                    break
                m = _UNDECIDED_LINE_RE.match(line)
                if not m:
                    continue
                name = (m.group("key") or "").strip()
                if field is None or name.lower() == field.lower():
                    hit = name or _section_title(ref)
                    break
            if hit:
                out[key] = (hit, commands(f"/as-project-setup {arg}"))
                break
    for key, title in missing_sections(conventions_text).items():
        if key not in out:
            out[key] = (ui("dp_section_missing", v1=title),
                        commands(f"/as-project-setup {UNDECIDED_FIELDS[key][0]}"))
    return out


def undecided_message(key, conventions_text=None, name=None):
    """Az `undecided` mező megállási üzenete: a mező, a javaslat és a pontos parancs."""
    arg = UNDECIDED_FIELDS[key][0]
    if name is None:
        name = undecided_fields(conventions_text).get(key, (key, None))[0]
    return ui("dp_undecided_stop", v1=name, cmd=f"/as-project-setup {arg}")


def stop_if_undecided(key, conventions_path="conventions.md", stream=None, allow=False):
    """A script-olvasók közös megállása: ha a `key` mező `undecided`, kiírja az üzenetet
    (a mező, a javaslat, a parancs), és `True`-t ad (a hívó `exit 2`-vel lép ki); az
    `allow` (a `00` saját kapuinak `--allow-undecided`-je) mellett csak kimondja."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except (OSError, TypeError):
        return False
    hit = undecided_fields(text).get(key)
    if not hit:
        return False
    msg = undecided_message(key, name=hit[0])
    if allow:
        print(ui("dp_undecided_allowed", v1=hit[0], cmd=f"/as-project-setup {UNDECIDED_FIELDS[key][0]}"),
              file=stream or sys.stdout)
        return False
    print(msg, file=stream or sys.stderr)
    return True


def rm_field(conventions_path, name):
    """A `## Review and merge` egy mezőjének nyers értéke (kisbetűs kulcs), vagy ''."""
    return (read_review_and_merge(conventions_path).get(name.lower()) or "").strip()


# ── A `Verzió-lépés` mező (a plan.md / spec-plan.md) ──────────────────────────
# Gépi mező: a `version-bump.py` olvassa a ciklusvégen, és csak a `major` értéket
# érti (a hiánya vagy az üres jel = a mechanikus lépés). Magyarázó szöveg itt a 09-et
# állítja meg — ezért a tervezési kapu (`analyze-gate-check.py`) is ugyanezzel méri.
VERSION_STEP_EMPTY = {"", "—", "-", "–", "n/a", "na", "nincs", "none"}


def version_step_field(lines, label):
    """A mező első előfordulásának értéke (backtick nélkül), vagy None, ha nincs."""
    rx = re.compile(r"^\s*-?\s*\*\*" + re.escape(label) + r":\*\*[ \t]*(.*?)\s*$")
    for line in lines:
        m = rx.match(line)
        if m:
            return m.group(1).strip().strip("`").strip()
    return None


def version_step_valid(value):
    """Igaz, ha az érték a `version-bump.py` számára értelmes: hiányzik, üres jel, vagy `major`."""
    return value is None or value.lower() in VERSION_STEP_EMPTY or value.lower() == "major"


# ── A kötött értékű mezők — egy lista, egy ellenőrző ──────────────────────────
# A `conventions.md` azon mezői, amelyeknek az értéke egy rögzített készletből való. Egy
# farok (`merge commit, hogy …`) a három olvasónál háromféleképpen csúszott el — egyik
# hibát adott, másik csendben mást értett, a harmadik az első szót vette —, ezért a mezőben
# csak az érték áll (legfeljebb a sablon saját `_(…)_` súgójával), a megjegyzés a mező alatti
# külön sorba kerül. A fázis belépője (`main-ahead-check.py`), a `conventions-check.py` és
# a CI ugyanebből a listából mér.
#
# A Sonar két mezője nincs itt: a Sonar a keret beépített pluginja, a mezői értékét a plugin
# `check` hookja méri (a `00` lezáró kapuja, a CI előellenőrzése és a futás eleje).

# A mező fajtája:
#   strict  — csak az érték (kis-nagybetűtől és a backticktől függetlenül), `n/a` is, ha `na`
#   own     — a mezőnek saját, szigorú olvasója van, és az a saját farkát (`nem — <indok>`)
#             értelmezi: itt csak az ismeretlen szó hiba, a farok-tűrés marad
# mező-kulcs → (fajta, a szakasz `sec`-kulcsa, a mezőnév — `fld`-kulcs vagy `=`-vel kezdve
#               angol literál —, a megengedett értékek, `n/a` elfogadott-e, a
#               `/as-project-setup` szakasz-argumentuma, a szó kiolvasása)
_PROVIDER_VALUES = ("GitHub", "Bitbucket Cloud", "Bitbucket Server", "GitLab",
                    "Lokális (nincs PR)", "Local (no PR)")
BOUND_FIELDS = {
    "provider": ("strict", "cv_merge_strategy", "f_provider", _PROVIDER_VALUES, True, "review-and-merge", None),
    "merge-type": ("strict", "cv_merge_strategy", "f_merge_type", ("squash", "merge commit", "rebase"),
                   True, "review-and-merge", None),
    "pr-submission": ("strict", "cv_review_and_merge", "=PR submission", ("yes", "no", "undecided"),
                      True, "review-and-merge", None),
    "sdd-mode": ("strict", "cv_review_and_merge", "=SDD mode", ("isolated", "centralized"),
                 False, "review-and-merge", None),
    "skip-pr-validation": ("strict", "cv_review_and_merge", "=Skip PR validation if unchanged",
                           ("yes", "no", "undecided"), True, "review-and-merge", None),
    "issue-target": ("strict", "cv_alespec_issue", "f_ai_target",
                     ("alespec-repo", "command", "helyben", "local", "undecided"), False,
                     "issue-report", None),
    "deploy-state": ("own", "cv_deploy", "f_deploy_state", DEPLOY_VALUES, False, "deploy", "split"),
    "trial-deploy-state": ("own", "cv_deploy", "f_trial_deploy_status", DEPLOY_VALUES, False, "deploy", "split"),
    "trial-deploy-mode": ("own", "cv_deploy", "f_trial_deploy_mode", TRIAL_MODES + ("—", "-"), False,
                          "deploy", "split"),
    "dev-deploy-validate": ("own", "cv_deploy_conditions", "f_dev_deploy_validate", DEV_DEPLOY_VALIDATE, False,
                            "deploy", "split"),
    "dev-deploy-route": ("strict", "cv_deploy_conditions", "f_dev_deploy_route", DEV_DEPLOY_ROUTES, False,
                         "deploy", None),
    "cycle-dev-test": ("own", "cv_deploy", "f_cycle_dev_test", YES_WORDS + NO_WORDS, False, "deploy", "word"),
    "https-everywhere": ("own", "cv_tls", "f_https_everywhere", YES_WORDS + NO_WORDS + (UNDECIDED,), False,
                         "https", "word"),
}

_BOUND_LINE_RE = re.compile(r"^\s*[-*]?\s*\*\*(?P<name>[^*]+?):\*\*[ \t]*(?P<val>.*)$")


def _bound_name(ref):
    return ref[1:] if ref.startswith("=") else fld(ref)


def _bound_lines(text, title, name):
    """A `title` című `##` szakaszban (az alszakaszaival) a `name` mező sorai: [(sorszám, nyers érték)]."""
    out, inside, in_fence = [], False, False
    for i, line in enumerate((text or "").splitlines(), 1):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        h = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if h and len(h.group(1)) <= 2:
            inside = title.lower() in h.group(2).lower()
            continue
        if not inside:
            continue
        m = _BOUND_LINE_RE.match(line)
        if m and m.group("name").strip().lower() == name.lower():
            out.append((i, m.group("val")))
    return out


def _bound_word(raw, how):
    """A mező szava a saját olvasója szerint (`own`), vagy a teljes érték (`strict`)."""
    value = _FIELD_HINT_RE.sub("", raw).strip()
    if how == "token":
        m = re.match(r"`?([^\s`]*)`?", value)
        return (m.group(1) if m else "").strip().lower()
    value = value.replace("`", "").strip()
    if how == "split":
        return _split_literal(value)[0] if value else ""
    if how == "word":
        w = re.match(r"([\wáéíóöőúüű]+)", value, re.IGNORECASE)
        return w.group(1).lower() if w else value.lower()
    return value


def bound_suggestion(found, allowed):
    """A javasolt érték: a megengedettek közül a leghosszabb, amellyel a talált szöveg kezdődik
    (szóhatárral); különben None."""
    low = (found or "").strip().lower()
    best = None
    for v in allowed:
        lv = v.lower()
        if low.startswith(lv) and (len(low) == len(lv) or not low[len(lv)].isalnum()):
            if best is None or len(lv) > len(best):
                best = v
    return best


def bound_field_errors(conventions_path="conventions.md"):
    """A `conventions.md` kötött értékű mezőinek hibái, tételenként:
    {"key", "field", "section", "line", "found", "allowed", "suggestion", "command"}.
    Hiányzó fájlnál None (a hívó dönt: a belépő más kapuja méri, a `conventions-check.py`
    `exit 2`). A hiányzó vagy üres mező nem hiba itt — azt a `missing_sections`, az
    `undecided` útja és a saját olvasók mérik; a kitöltetlen sablon-sor (`a | b`) sem érték."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except (OSError, TypeError):
        return None
    out = []
    for key, (kind, sec_key, name_ref, allowed, na_ok, arg, how) in BOUND_FIELDS.items():
        title, name = sec(sec_key), _bound_name(name_ref)
        for line, raw in _bound_lines(text, title, name):
            shown = _FIELD_HINT_RE.sub("", raw).replace("`", "").strip()
            if not shown or "|" in shown or (kind == "strict" and shown in ("—", "-")):
                continue
            word = _bound_word(raw, how or "strict")
            if kind == "own" and not word:
                continue
            ok = {v.lower() for v in allowed}
            if na_ok:
                ok |= {"n/a"}
            if word.lower() in ok:
                continue
            out.append({"key": key, "field": name, "section": title, "line": line, "found": shown,
                        "allowed": list(allowed) + (["n/a"] if na_ok else []),
                        "suggestion": bound_suggestion(shown, allowed) if kind == "strict" else None,
                        "command": commands(f"/as-project-setup {arg}")})
    out.extend(deploy_condition_errors(text))
    return out


def bound_field_value(key, conventions_path="conventions.md"):
    """Egy kötött mező normalizált értéke (kisbetűs, a megengedett készlet szerinti alakban):
    (érték, None), vagy (None, a hiba sora) — hiányzó fájl, mező vagy hibás érték."""
    kind, sec_key, name_ref, allowed, na_ok, arg, how = BOUND_FIELDS[key]
    name = _bound_name(name_ref)
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except (OSError, TypeError):
        return None, ui("cc_no_conventions", path=conventions_path)
    lines = _bound_lines(text, sec(sec_key), name)
    if not lines:
        return None, ui("cc_field_missing", v1=name, v2=sec(sec_key), cmd=commands(f"/as-project-setup {arg}"))
    for err in bound_field_errors(conventions_path) or []:
        if err["key"] == key:
            return None, bound_error_line(err)
    raw = lines[0][1]
    word = _bound_word(raw, how or "strict").lower()
    if not word or "|" in word or word in ("—", "-"):
        return None, ui("cc_field_missing", v1=name, v2=sec(sec_key), cmd=commands(f"/as-project-setup {arg}"))
    return next((v for v in allowed if v.lower() == word), word), None


def bound_error_line(err):
    """Egy tétel egy sorban: mező · szakasz · talált · megengedett · javaslat · parancs."""
    if err.get("message"):
        return err["message"]
    allowed = " · ".join(f"`{v}`" for v in err["allowed"])
    if err["suggestion"]:
        return ui("dp_bound_bad_suggest", v1=err["field"], v2=err["section"], line=err["line"], found=err["found"],
                  allowed=allowed, suggestion=err["suggestion"], cmd=err["command"])
    return ui("dp_bound_bad", v1=err["field"], v2=err["section"], line=err["line"], found=err["found"],
              allowed=allowed, cmd=err["command"])


# ── a dev-teszt riportja (`test-report/dev-test/dev-test-report.md`) ─────────
# A PR nélküli ciklusvég dev-tesztjének egyetlen, ember által olvasható riportja: egy fejléc (a
# jelenlegi eredmény, a kísérletek száma, az utolsó frissítés) és kísérletenként egy
# `## Kísérlet N — <időpont> — <eredmény>` blokk. A blokkot és a gépi részeket a `run-tests.py`
# írja, a riport-kapu (`report-gate-check.py`) a legutolsó blokkot olvassa.
DEV_TEST_REPORT = "dev-test-report.md"
DEPLOY_SKIP_MARK = "<!-- deploy-skip -->"
USER_SKIP_MARK = "<!-- user-skip -->"


def dev_test_report_path(folder):
    """A riport útja a `dev-test` mappában (egy `round-NN` alkönyvtárból is a mappáé)."""
    folder = Path(folder)
    if re.fullmatch(r"round-\d+", folder.name):
        folder = folder.parent
    return folder / DEV_TEST_REPORT


def dev_test_attempts(text):
    """A kísérlet-blokkok a fájl sorrendjében: [(sorszám, kezdet, vég, a fejléc sora)]."""
    pat = re.compile(r"^## " + re.escape(ui("dtr_attempt_word")) + r" (\d+) — .*$", re.MULTILINE)
    found = list(pat.finditer(text or ""))
    return [(int(m.group(1)), m.start(), found[i + 1].start() if i + 1 < len(found) else len(text), m.group(0))
            for i, m in enumerate(found)]


def last_dev_test_attempt(text):
    """A legutolsó kísérlet-blokk (sorszám, kezdet, vég, fejléc), vagy None."""
    blocks = dev_test_attempts(text)
    return blocks[-1] if blocks else None


# ── a hibaleírás `Javasolt fázis` mezőjének besorolása ───────────────────────
def fv_phase_kind(phase):
    """A hibaleírás `Javasolt fázis` mezője → `06` · `08` · `quick-flow` · `drift` (a mező elején egy
    `drift-NN` — javasolt drift) · `drift-limit` (a `drift` szó máshol: a drift-korlát, vagy a sablon
    ki nem töltött „környezeti hiba vagy a drift-korlát” értéke) · `env` (`környezeti` /
    `environment`) · `other`. A sorrend a döntés: egy közös hely a záró üzenetnek (`phase-close.py`)
    és a dev-teszt kihagyásának feltételének (`failed-validation.py env-open`)."""
    low = (phase or "").lower().strip().strip("`")
    if re.match(r"^`?0?6\b", low):
        return "06"
    if re.match(r"^`?0?8\b", low):
        return "08"
    if "quick-flow" in low or "tasks.md" in low:
        return "quick-flow"
    if re.match(r"^`?(?:spec-|plan-)?drift-\d{2}\b", low):
        return "drift"
    if "drift" in low:
        return "drift-limit"
    if re.search(r"környezeti|environment", low):
        return "env"
    return "other"


# ── a teszt-leltár (`docs-generated/test-inventory/`, LD1–LD8) ─────────────────
# A leltár egyetlen olvasója: a `test-inventory-check.py` (LD5), a terv kapujának
# újrahasznosítási szabályai (`analyze-gate-check.py`, TR1–TR4), a `dod-check.py`
# (egy `TI-…`-vel bizonyított DoD) és a `plugin-run.py` (a Testmo leltár-mappája).
#
# Szerkezet: kategóriánként egy mappa (a `conventions.md` kategória-neve), benne tételenként egy
# fájl (`TI-<PREFIX>-NNNN.md`) és a generált index (`<kategória>-inventory.md`). A `PREFIX` a kategória
# rövid neve (a `conventions.md` `Tesztfájl-helyek` táblájának `Prefix` oszlopa, a felhasználóval
# megállapodva), a sorszám kategóriánként 0001-től.

INVENTORY_DIR = "docs-generated/test-inventory"
INVENTORY_PATH = INVENTORY_DIR  # a hibaüzenetek útvonala
LEGACY_INVENTORY = "docs-generated/test-description.md"
TI_PATTERN = r"TI-(?:[A-Z][A-Z0-9]*-)+?\d{4}"
TI_NUM_RE = re.compile(r"\b" + TI_PATTERN + r"\b")
TI_ID_FULL_RE = re.compile(r"^TI-((?:[A-Z][A-Z0-9]*-)*?[A-Z][A-Z0-9]*)-(\d{4})$")
PREFIX_RE = re.compile(r"^[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*$")
_INV_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
# a régi, egyfájlos leltár tétele (`### TI-NNN` / `### TL-NNN`) — csak az átalakítás olvassa
_INV_ITEM_RE = re.compile(r"^###\s+(T[IL]-\d{3})\b\s*(?:[—–-]\s*(.*))?$")
_INV_FILE_ITEM_RE = re.compile(r"^#\s+(" + TI_PATTERN + r")\b\s*(?:[—–-]\s*(.*))?$")
_INV_STEP_DETAIL_RE = re.compile(r"^\s{3,}[-*]\s+\*\*(?P<name>[^:*]+?)\s*:?\s*\*\*\s*:?\s*(?P<value>.*)$")
_INV_FIELD_RE = re.compile(r"^\s*[-*]?\s*\*\*(?P<name>[^:*]+?)\s*:?\s*\*\*\s*:?\s*(?P<value>.*)$")
# A parancsban / lépésekben szereplő ÚTVONAL-jelöltek. A `::`-t előbb levágjuk
# (`pytest test/unit/test_a.py::test_b`), a `#`-et is (`file.ts#L3`).
_PATH_TOKEN_RE = re.compile(r"[\w@.\-/]*[\w\-]/[\w@.\-/]*|[\w@.\-]+\.[A-Za-z][\w]{0,5}")
_CODE_FENCE_RE = re.compile(r"^\s*`{3,}")


def in_fence(lines):
    """Sorindex → benne van-e kódblokkban (a fence-sorok maguk NEM)."""
    flags, inside = [], False
    for line in lines:
        if _CODE_FENCE_RE.match(line):
            flags.append(False)
            inside = not inside
            continue
        flags.append(inside)
    return flags



def ti_parts(ti):
    """`TI-E2E-DEV-0007` → (`E2E-DEV`, 7), vagy None."""
    m = TI_ID_FULL_RE.match(str(ti or ""))
    return (m.group(1), int(m.group(2))) if m else None


def parse_inventory(text):
    """A RÉGI, egyfájlos leltár (`test-description.md`) tételei: [{id, title, category, fields, line,
    retired, body}] — az átalakítás (`test-inventory-check.py --migrate`) olvassa."""
    lines = text.splitlines()
    fenced = in_fence(lines)
    items, category, current = [], None, None
    for i, line in enumerate(lines):
        if fenced[i]:
            if current is not None:
                current["body"].append(line)
            continue
        h = _INV_HEADING_RE.match(line)
        if h and len(h.group(1)) == 2:
            category = h.group(2).strip().strip("`*_")
            current = None
            continue
        m = _INV_ITEM_RE.match(line)
        if m:
            current = {"id": m.group(1), "title": (m.group(2) or "").strip(),
                       "category": category, "fields": {}, "line": i + 1,
                       "body": [], "steps": []}
            items.append(current)
            continue
        if current is None:
            continue
        current["body"].append(line)
        f = _INV_FIELD_RE.match(line)
        if f:
            name = f.group("name").strip().strip("`*_")
            current["fields"].setdefault(name, f.group("value").strip())
            current["_last_field"] = name
            continue
        if re.match(r"^\s+\d+\.\s+\S", line) and current.get("_last_field") == fld("f_steps"):
            current["steps"].append(line.strip())
    for it in items:
        it.pop("_last_field", None)
        blob = "\n".join(it["body"])
        it["retired"] = bool(re.search(r"\b" + re.escape(st("retired")) + r"\b", blob)
                             or re.search(r"\bretired\b", blob, re.IGNORECASE))
        it["blob"] = blob
    return items


def item_paths(item, project_root):
    """A tétel `Futtató parancs`-ában (és lépéseiben) szereplő LÉTEZŐ fájlok."""
    haystack = " ".join([item["fields"].get(fld("f_run_command"), "")] + item["steps"])
    existing, candidates = set(), set()
    for raw in _PATH_TOKEN_RE.findall(haystack):
        token = raw.split("::")[0].split("#")[0].strip("`\"'").rstrip("/,;)")
        token = token.lstrip("./")
        if not token or token.startswith("-") or "/" not in token and "." not in token:
            continue
        candidates.add(token)
        p = project_root / token
        if p.is_file():
            existing.add(p.relative_to(project_root).as_posix())
    files, modules = unittest_files(haystack)
    for token in files:
        candidates.add(token)
        if (project_root / token).is_file():
            existing.add(token)
    hit = next((m for m in modules if (project_root / m).is_file()), None)
    if hit:
        existing.add(hit)
    for cls in jvm_test_classes(haystack):
        candidates.add(cls)
        existing |= jvm_class_files(cls, project_root)
    return existing, candidates


# A JVM-es szelektor (Maven `-Dtest=` / `-Dit.test=`, Gradle `--tests`) osztályt nevez, nem fájlt: a fájlt az
# osztály neve adja (`HealthEndpointIT#m` → `**/HealthEndpointIT.java`; a teljes név a csomag-útvonalat is).
JVM_SELECTOR_RE = re.compile(r"(?:-Dtest|-Dit\.test|--tests)[ =][\"']?([^\s\"']+)")
JVM_EXTS = (".java", ".kt", ".groovy", ".scala")
JVM_SKIP_DIRS = {"target", "build", "out", "node_modules", ".git", ".gradle", ".idea", "bin"}


def jvm_test_classes(command):
    """A JVM-es szelektorok osztálynevei (a `#metódus`, a `*` mintás és a `NONE` nélkül)."""
    out = []
    for m in JVM_SELECTOR_RE.finditer(command or ""):
        for part in re.split(r"[,+]", m.group(1)):
            cls = part.split("#")[0].strip().strip("`")
            if not cls or "*" in cls or cls.upper() == "NONE" or not re.match(r"^[A-Za-z_][\w.$]*$", cls):
                continue
            # Gradle `--tests com.x.FooTest.method`: a nagybetűs utolsó előtti tag az osztály
            parts = cls.split(".")
            if len(parts) > 1 and parts[-1][:1].islower() and parts[-2][:1].isupper():
                cls = ".".join(parts[:-1])
            if cls not in out:
                out.append(cls.split("$")[0])
    return out


def jvm_class_files(cls, project_root):
    """Az osztály forrásfájljai a projektben (repo-relatív), a build-mappák nélkül."""
    root = Path(project_root)
    simple = cls.split(".")[-1]
    suffix = "/".join(cls.split(".")[:-1])
    names = {simple + e for e in JVM_EXTS}
    found = set()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in JVM_SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            if fn in names:
                rel = (Path(dirpath) / fn).relative_to(root).as_posix()
                if not suffix or rel.rsplit("/", 1)[0].endswith(suffix):
                    found.add(rel)
    return found


UNITTEST_PATTERN_RE = re.compile(r"(?:^|\s)(?:-p|--pattern)\s+[\"']?([^\s\"']+)")
UNITTEST_START_RE = re.compile(r"(?:^|\s)(?:-s|--start-directory)\s+[\"']?([^\s\"']+)")
UNITTEST_MODULE_RE = re.compile(r"-m\s+unittest\s+(?:-\S+\s+)*([A-Za-z_][\w]*(?:\.[A-Za-z_]\w*)+)")


def unittest_files(command):
    """(fájlok, modul-jelöltek) a `unittest` parancsból: a `discover -s <mappa> -p <minta>`
    mintája a `-s` mappára vonatkozik (nem a gyökérre); a `-m unittest csomag.modul[.Osztály.teszt]`
    alak a `csomag/modul.py`-ra mutat — a jelöltek közül az első létező számít."""
    files, modules = [], []
    if "unittest" not in command:
        return files, modules
    if "discover" in command:
        pat = UNITTEST_PATTERN_RE.search(command)
        start = UNITTEST_START_RE.search(command)
        if pat and not re.search(r"[*?\[]", pat.group(1)):
            files.append((Path(start.group(1) if start else ".") / pat.group(1)).as_posix().lstrip("./"))
    m = UNITTEST_MODULE_RE.search(command)
    if m:
        parts = m.group(1).split(".")
        modules = ["/".join(parts[:k]) + ".py" for k in range(len(parts), 1, -1)]
    return files, modules


def parse_item_file(text, category, path=None):
    """Egy tétel-fájl (`# TI-<PREFIX>-NNNN — <cím>` + a mezők) → tétel, vagy None (nincs tétel-címsor)."""
    lines = text.splitlines()
    fenced = in_fence(lines)
    item = None
    for i, line in enumerate(lines):
        if item is None:
            m = _INV_FILE_ITEM_RE.match(line)
            if m and not fenced[i]:
                item = {"id": m.group(1), "title": (m.group(2) or "").strip(), "category": category,
                        "fields": {}, "line": i + 1, "body": [], "steps": [], "step_details": [], "path": path}
            continue
        item["body"].append(line)
        if fenced[i]:
            continue
        # a lépés alatti, mélyebbre húzott `- **Elvárt eredmény:** …` / `- **Ellenőrző tesztek:** …` sor a lépésé
        # (lépésenkénti elvárás és a lépést ellenőrző tesztmetódusok), nem a tételé
        d = _INV_STEP_DETAIL_RE.match(line)
        if d and item["steps"] and item.get("_last_field") == fld("f_steps"):
            name, value = d.group("name").strip().strip("`*_"), d.group("value").strip()
            detail = item["step_details"][-1]
            if name.lower() == fld("f_expected_result").lower():
                detail["expected"] = value
            elif name.lower() == fld("f_step_tests").lower():
                quoted = re.findall(r"`([^`]+)`", value)        # a JS/Playwright teszt címe szóközös is lehet
                detail["tests"] = [x.strip() for x in (quoted or value.split(",")) if x.strip()]
            continue
        f = _INV_FIELD_RE.match(line)
        if f:
            name = f.group("name").strip().strip("`*_")
            item["fields"].setdefault(name, f.group("value").strip())
            item["_last_field"] = name
            continue
        if re.match(r"^\s+\d+\.\s+\S", line) and item.get("_last_field") == fld("f_steps"):
            item["steps"].append(line.strip())
            item["step_details"].append({"expected": "", "tests": []})
    if item is None:
        return None
    item.pop("_last_field", None)
    blob = "\n".join(item["body"])
    head = item["title"]
    item["retired"] = bool(re.search(r"\b" + re.escape(st("retired")) + r"\b", blob + " " + head)
                           or re.search(r"\bretired\b", blob + " " + head, re.IGNORECASE))
    item["title"] = re.sub(r"\s*[—–-]\s*\**\s*(" + re.escape(st("retired")) + r"|retired)\s*\**\s*$", "",
                           head, flags=re.IGNORECASE).strip()
    item["blob"] = blob
    return item


def step_expected_complete(item):
    """Minden lépésnek van-e saját elvárt eredménye (a lépésenkénti alak)."""
    det = item.get("step_details") or []
    return bool(det) and all(d.get("expected") and not is_empty_value(d["expected"]) for d in det)


def is_empty_value(text):
    return str(text or "").strip() in ("", "—", "-", "...", "…")


# Egy tesztfájl tesztmetódusai — a leltár-tétel lépéseinek teljességi ellenőrzéséhez és a Testmo
# linkeléséhez (a JUnit-eredmény neve a metódus neve). Java/Kotlin/C#: az annotált/attribútumos
# metódus; Python: `def test_…`; JS/TS: az `it("…")` / `test("…")` címe; Go: `func TestX(`.
_JVM_TEST_ANNOT_RE = re.compile(r"@(?:Test|ParameterizedTest|RepeatedTest|TestFactory|TestTemplate)\b"
                                r"|\[(?:Fact|Theory|Test|TestMethod|TestCase(?:Source)?)\b")
_JVM_METHOD_RE = re.compile(r"(?:\bvoid|\bfun|\bdef|\bTask|\bpublic\s+async\s+Task)\s+`?([A-Za-z_][\w ]*?)`?\s*\(")
_CS_METHOD_RE = re.compile(r"\bpublic\s+(?:async\s+)?(?:void|Task)\s+(\w+)\s*\(")


def test_methods(text, suffix):
    """[a tesztek neve] egy tesztfájlból, a forrás sorrendjében (ismétlés nélkül)."""
    suffix = str(suffix or "").lower().lstrip(".")
    out = []
    if suffix in ("java", "kt", "kts", "groovy", "scala", "cs"):
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if not _JVM_TEST_ANNOT_RE.search(line):
                continue
            for nxt in lines[i:i + 8]:
                m = (_CS_METHOD_RE if suffix == "cs" else _JVM_METHOD_RE).search(nxt)
                if m:
                    out.append(m.group(1).strip())
                    break
    elif suffix == "py":
        out = re.findall(r"^\s*(?:async\s+)?def\s+(test_\w+)\s*\(", text, re.MULTILINE)
    elif suffix in ("js", "jsx", "ts", "tsx", "mjs", "cjs"):
        for m in re.finditer(r"\b(?:it|test)(\.\w+)?\s*\(\s*(['\"`])(.+?)\2\s*,", text):
            if m.group(1) and m.group(1)[1:] in ("step", "describe", "beforeEach", "afterEach",
                                                  "beforeAll", "afterAll"):
                continue
            out.append(m.group(3))
    elif suffix == "go":
        out = re.findall(r"^func\s+(Test\w+)\s*\(", text, re.MULTILINE)
    seen = []
    for n in out:
        if n not in seen:
            seen.append(n)
    return seen


QUICK_FLOW_TESTS = "quick-flow-tests.md"
_QF_LINE_RE = re.compile(r"^\s*-\s+`([^`]+)`(?:\s+[—-]+\s+(.*))?$")


def quick_flow_tests(text):
    """{test file: set of methods} of one `quick-flow-tests.md`; an empty set = the whole file is the
    cycle's (a new file), a non-empty set = only these methods (new methods in an inventoried file)."""
    out = {}
    for line in (text or "").splitlines():
        m = _QF_LINE_RE.match(line)
        if not m:
            continue
        names = set(re.findall(r"`([^`]+)`", m.group(2) or ""))
        out.setdefault(m.group(1).strip(), set()).update(names)
    return out


def quick_flow_exempt(project_root="."):
    """(files, methods): what the quick-flow cycles wrote and the test inventory never takes in — the union
    of every `specs/*_quick-flow_*/quick-flow-tests.md` (the narrow doc-sync writes it from the cycle's diff).
    files = whole test files, methods = {file: set of method names}."""
    files, methods = set(), {}
    for f in sorted(Path(project_root).glob(f"specs/*_quick-flow_*/{QUICK_FLOW_TESTS}")):
        try:
            entries = quick_flow_tests(f.read_text(encoding="utf-8"))
        except OSError:
            continue
        for path, names in entries.items():
            if names:
                methods.setdefault(path, set()).update(names)
            else:
                files.add(path)
    return files, methods


def inventory_index_name(category):
    return f"{category}-inventory.md"


def read_inventory(project_root=".", with_strays=False):
    """A leltár tételei (kategória-mappánként a `TI-*.md` fájlok), vagy None, ha a mappa nincs meg.
    `with_strays`: (tételek, [a mappában álló, de tételnek nem olvasható fájlok])."""
    base = Path(project_root) / INVENTORY_DIR
    if not base.is_dir():
        return (None, []) if with_strays else None
    items, strays = [], []
    for cat_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        for f in sorted(cat_dir.glob("*.md")):
            if f.name == inventory_index_name(cat_dir.name):
                continue
            rel = f.relative_to(Path(project_root)).as_posix()
            try:
                it = parse_item_file(f.read_text(encoding="utf-8"), cat_dir.name, rel)
            except OSError:
                it = None
            if it is None:
                strays.append(rel)
            else:
                items.append(it)
    for f in sorted(base.glob("*.md")):
        strays.append(f.relative_to(Path(project_root)).as_posix())
    return (items, strays) if with_strays else items


# A futtató parancs szelektora → a teszt neve (amit a JUnit / a `-v` kimenet kiír):
# `file.py::Class::test_x`, `-k test_x`, `-t "name"`, `--tests Class.method`, `-Dtest=Class#method`,
# `--grep "name"`, `file.java#method`.
_SEL_RES = (
    re.compile(r"::([\w\[\]\-.:]+)"),
    re.compile(r"(?:^|\s)-k\s+[\"']?([^\"'\s]+(?:\s+(?!-)[^\"'\s]+)*)[\"']?"),
    re.compile(r"(?:^|\s)(?:-t|--testNamePattern|--grep|-g)[ =][\"']([^\"']+)[\"']"),
    re.compile(r"(?:^|\s)(?:-t|--testNamePattern|--grep|-g)[ =]([^\s\"']+)"),
    re.compile(r"--tests[ =][\"']?([\w.*#$]+)"),
    re.compile(r"-D(?:it\.)?test=[\"']?([\w.*#$,+]+)"),
    re.compile(r"\.\w{1,6}#(\w+)"),
)


def inventory_selectors(item):
    """A tétel futtató parancsának teszt-név jelöltjei (a legszűkebb előbb): a `Class#method`,
    `Class.method`, `a::b::c` alakból a metódus és a teljes alak is. Üres, ha a parancs nem szűkít."""
    cmd = str(item.get("fields", {}).get(fld("f_run_command"), "") or "").strip("`")
    out = []
    for rx in _SEL_RES:
        for m in rx.finditer(cmd):
            raw = m.group(1).strip().strip("`")
            for part in re.split(r"[,+]", raw):
                part = part.strip()
                if not part or part.startswith("-") or "*" in part or part.upper() == "NONE":
                    continue
                for cand in (part, re.split(r"[#.:]+", part)[-1]):
                    cand = cand.replace("::", ".").replace("#", ".")
                    if len(cand) >= 3 and cand not in out:
                        out.append(cand)
    return out


def inventory_index(items, project_root="."):
    """{repo-relatív fájl: [TI-…, …]} a nem `retired` tételekre."""
    out = {}
    for it in items or []:
        if it.get("retired"):
            continue
        existing, _ = item_paths(it, Path(project_root))
        for f in existing:
            out.setdefault(f, []).append(it["id"])
    return out


def plan_ti_refs(plan_text):
    """{TI-…: [a terv szakaszai, ahol áll]} — a teszt-oldal hivatkozásai egy meglévő leltár-tételre
    (`Regressziós hatás`, `Spec-lefedettség`, a teszt-szakaszok fájl-fejlécei és adatlapjai)."""
    out = {}
    for key in ("regression_impact", "spec_coverage", "unit_tests", "integration_tests", "e2e_tests",
                "plan_test_scenarios"):
        for ti in TI_NUM_RE.findall(section_body(plan_text, sec(key))):
            if key not in out.setdefault(ti, []):
                out[ti].append(key)
    return out


def inventory_categories(conventions_text):
    """{kategória: {"globs": [glob, …], "prefix": "U" | ""}} a `conventions.md` `## Teszt-futtatás`
    szekciójának `### Tesztfájl-helyek` táblájából — a táblát a `Glob` fejléc-cella azonosítja (mindkét
    nyelven ugyanaz), a prefixet a `Prefix` oszlop. **Minta nélküli kategória (`—`) = kézi teszt**: a
    felderítés nem keres hozzá fájlt, a tételeit a doc-sync a felhasználó jóváhagyásával veszi fel."""
    out = {}
    body = section_body(conventions_text or "", sec("cv_test_execution"))
    header = None
    for line in body.splitlines():
        m = MD_ROW_RE.match(line)
        if not m:
            header = None
            continue
        if MD_SEPARATOR_RE.match(line):
            continue
        cells = [c.strip().strip("`").strip("*_").strip() for c in split_cells(m.group(1))]
        low = [c.lower() for c in cells]
        if "glob" in low:
            header = low
            continue
        if header is None or not cells:
            continue
        cat = cells[0]
        if not cat or cat.lower() in EMPTY or cat.startswith("<"):
            continue
        gi = header.index("glob")
        pi = header.index("prefix") if "prefix" in header else None
        glob = cells[gi] if gi < len(cells) else ""
        prefix = cells[pi] if pi is not None and pi < len(cells) else ""
        entry = out.setdefault(cat, {"globs": [], "prefix": ""})
        if glob and glob.lower() not in EMPTY and not glob.startswith("<") and glob not in ("–",):
            entry["globs"].append(glob)
        if prefix and prefix.lower() not in EMPTY and not prefix.startswith("<"):
            entry["prefix"] = entry["prefix"] or prefix
    return out


def manual_categories(conventions_text):
    """A minta nélküli (kézi) kategóriák nevei."""
    return {c for c, v in inventory_categories(conventions_text).items() if not v["globs"]}


# ── a ciklus forrásfájlja: `cycle-sources.md` ─────────────────────────────────
def cycle_sources(source):
    """A ciklus forrásfájlja (`specs/cycle-NN-<név>/cycle-sources.md`, a mappája vagy a szövege) →
    `{"jira": [{"key", "type", "title", "role"}], "pages": [{"url", "title", "purpose",
    "phase"}]}`; a `role` nyelvfüggetlen kulcs (`main` · `child` · `linked` · `given`). Hiányzó
    fájl → None. Az olvasó az `alespec_plugin`-é (a `command` plugin csak azt importálhatja);
    a keret ugyanezt hívja, így a pluginok és a fázisok ugyanazt a táblát látják."""
    import alespec_plugin
    return alespec_plugin.cycle_sources(source)
