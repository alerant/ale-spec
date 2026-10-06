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
  · `split_cells`, `strip_cell`, `parse_matrix` — a gépi futtatási tábla;
  · `split_commands` — egy cella parancsai `;` mentén, idézőjel-tudatosan;
  · `lint_run_table` — a cellák statikus ellenőrzése futtatás nélkül
    (`G1`–`G6`, `S1`), a tábla MINDEN során, fázis-szűrés nélkül;
  · `cell_variables` — a cellák `${VAR}` / `$VAR` hivatkozásai.

A lint szabályai:
  biztos (kötelező javítás):
    G1  backtick-maradvány a cellában (a cella belsejében magyarázat áll)
    G2  önálló zárójel — zárójeles megjegyzés a parancs mellett
    G6  a sor cellaszáma eltér a fejlécétől (elcsúszott oszlopok)
    S1  a cella nem érvényes shell-parancs (`sh -n`; Windowson a `shlex`
        hibája helyettesíti)
  heurisztika (javaslat):
    G3  idézőjelen kívüli ékezetes szó (útvonalnak látszó token nem számít)
    G4  stopszó (`zöld`, `kész`, `pl.`, `green`, `ready` …)
    G5  az első token nem parancs (szöveg-szó, pl. `pl.`)
"""

import os
import re
import shlex
import shutil
import subprocess
import sys

from lang_keys import sec

TABLE_ROW_RE = re.compile(r"^\|(?!\s*-)(.+)\|\s*$")
SEPARATOR_ROW_RE = re.compile(r"^\|[\s:|-]+\|$")
# Másodlagos fejléc-felismerés: elválasztó sor NÉLKÜL, kézzel írt táblákra.
HEADER_FIRST_CELL_WORDS = ("kategória", "kategoria", "category")
EMPTY = ("", "-", "—", "n/a", "na", "nincs")
CELL_SPLIT_RE = re.compile(r"(?<!\\)\|")

# A cellák, amelyeket parancsként futtatunk — a lint ezeket nézi.
COMMAND_CELLS = ("elofeltetel", "parancs", "takaritas")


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
    header_len = (len(split_cells(TABLE_ROW_RE.match(lines[header_idx]).group(1)))
                  if header_idx is not None else None)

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
        }
        if with_meta:
            row["_sor"] = first_line + i
            row["_cellak"] = n_cells
            row["_fejlec"] = header_len
        rows.append(row)
    return [r for r in rows if r["kategoria"] and r["parancs"] not in EMPTY]


def is_empty(value):
    return (value or "").strip().lower() in EMPTY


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
    változói (a hívó előbb a `secrets/` mappát tölti be)."""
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
CELL_LABELS = {"elofeltetel": "Előfeltétel", "parancs": "Parancs", "takaritas": "Takarítás"}
ADVICE = ("a cellában csak parancs állhat (több parancs `;` / `&&` mentén); a magyarázat "
          "a táblán kívülre való, a terv E2E-infrastruktúra szakaszába")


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
    lines = (proc.stderr or "").strip().splitlines() or ["szintaxis-hiba"]
    return lines[-1][:120]


def lint_cell(value):
    """Egy parancs-cella megállapításai: [(szabály, súlyosság, üzenet)]."""
    out = []
    if is_empty(value):
        return out
    if "`" in value:
        out.append(("G1", MUST, "backtick-maradvány a cellában — a parancs mellett magyarázat áll"))
    bare = _SINGLE_QUOTED_RE.sub("''", value)
    bare = re.sub(r'"(?:\\.|[^"\\])*"', '""', bare)
    bare = _prep(bare)
    if re.search(r"(^|\s)\((?!\()", bare):
        out.append(("G2", MUST, "önálló zárójel — zárójeles megjegyzés a parancs mellett"))
    syntax = _sh_syntax(value)
    if syntax:
        out.append(("S1", MUST, f"nem érvényes shell-parancs (sh -n: {syntax})"))
    try:
        commands = _tokens(_prep(value))
    except ValueError as exc:
        if not syntax:
            out.append(("S1", MUST, f"nem érvényes shell-parancs (shlex: {exc})"))
        return out
    for cmd in commands:
        for tok, quoted in cmd:
            if quoted:
                continue
            if ACCENT_RE.search(tok) and not PATH_LIKE_RE.search(tok):
                out.append(("G3", SUGGESTED, f"ékezetes szó a parancsban: `{tok[:30]}`"))
            if tok.lower() in STOPWORDS:
                out.append(("G4", SUGGESTED, f"stopszó a parancsban: `{tok}`"))
        first = cmd[0][0] if cmd else ""
        if first and (PROSE_FIRST_RE.fullmatch(first.lower()) or first.lower() in STOPWORDS):
            out.append(("G5", SUGGESTED, f"az első token nem parancs: `{first}`"))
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
                "uzenet": f"a sor {row['_cellak']} cellás, a fejléc {row['_fejlec']} — az "
                          "oszlopok elcsúsztak",
                "javaslat": "a parancsban álló `|` jelet `\\|` alakban kell írni; a sor "
                            "cellaszáma egyezzen a fejlécével"})
        for key in COMMAND_CELLS:
            for code, severity, message in lint_cell(row[key]):
                findings.append({
                    "sor": row["_sor"], "kategoria": row["kategoria"],
                    "oszlop": CELL_LABELS[key], "szabaly": code, "sulyossag": severity,
                    "uzenet": message, "javaslat": ADVICE})
    return rows, findings


def format_finding(item):
    weight = "Must fix" if item["sulyossag"] == MUST else "Suggested"
    return (f"{item['szabaly']} [{weight}] {item['sor']}. sor · `{item['kategoria']}` / "
            f"{item['oszlop']}: {item['uzenet']} → {item['javaslat']}")


if __name__ == "__main__":
    print("doc_parsers: modul, nem önálló parancs — a `run-tests.py --lint` és az "
          "`analyze-gate-check.py` importálja.", file=sys.stderr)
    sys.exit(2)
