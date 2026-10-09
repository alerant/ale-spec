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
    és a `drift-check.py` közös olvasója);
  · `dod_key`, `dod_rows` — a spec `DoD-NN` sorai;
  · `parse_drift_file`, `cycle_drifts` — a drift-fájlok (`spec-drift-NN.md`,
    `plan-drift-NN.md`, a `tasks.md` `## drift-NN` szekciói);
  · `split_cells`, `strip_cell`, `parse_matrix` — a gépi futtatási tábla;
  · `split_commands` — egy cella parancsai `;` mentén, idézőjel-tudatosan;
  · `lint_run_table` — a cellák statikus ellenőrzése futtatás nélkül
    (`G1`–`G6`, `S1`), a tábla MINDEN során, fázis-szűrés nélkül;
  · `cell_variables` — a cellák `${VAR}` / `$VAR` hivatkozásai;
  · `read_review_and_merge`, `flag_on`, `pr_submission` — a `conventions.md`
    `## Review and merge` szekciója (a `cycle-status.py`, az `analyze-gate-check.py`,
    a `notify.py` és a `phase-close.py` közös olvasója).

A lint szabályai:
  biztos (kötelező javítás):
    G1  backtick-maradvány a cellában (a cella belsejében magyarázat áll)
    G2  önálló zárójel — zárójeles megjegyzés a parancs mellett
    G6  a sor cellaszáma eltér a fejlécétől (elcsúszott oszlopok)
    S1  a cella nem érvényes shell-parancs (`sh -n`; Windowson a `shlex`
        hibája helyettesíti)
    G7  Sonar-parancs a gépi tesztfuttatási táblában (`sonar`, `sonar-scanner`,
        `sonar:sonar`, `-Dsonar.…`) — a Sonar a statikus ellenőrzések útján fut
        (`static-checks.py` + `sonar-gate.py`), a tesztfuttatásba nem kerül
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

from lang_keys import fld, sec, st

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
        }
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


def section_body(text, title_substr):
    """Egy címsor (`##`–`####`) törzse a következő, azonos vagy magasabb szintű
    címsorig. A kódblokkon belüli `###` sor nem címsor."""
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
            if title_substr in m.group(2):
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
            entry["errors"].append(f"{path.name}: olvashatatlan fejléc (`# drift-NN — …`)")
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
# Egy olvasó, egy szabály: a `run-tests.py` (`dev-test` fázis, `--deploy-state`), az
# `analyze-gate-check.py` (PH1) és a ciklusvég ebből dönt. Három állapot: `kész` (valós
# parancs, health-check és visszaállító parancs), `under construction` (lesz deploy, de a
# részletek még nem ismertek — parancs nélkül; a telepítőt építő ciklus tölti ki), `nincs`.
# A mező hiánya (régi projekt): valós parancs → `kész`, `—` → `nincs`.

DEPLOY_STATES = ("deploy_ready", "deploy_under_construction", "deploy_none")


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
    """{"state": "deploy_ready" | "deploy_under_construction" | "deploy_none",
    "command": str|None, "declared": bool, "errors": [..]} — a deploy-szakaszból."""
    body = section_body(conventions_text or "", sec("cv_deploy"))
    command = _deploy_field(body, "f_deploy_command") if body else None
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_deploy_state")) + r":\*\*[ \t]*(.*)$",
                  body or "", re.MULTILINE | re.IGNORECASE)
    raw = m.group(1).strip().strip("`").strip() if m else None
    raw = raw if raw and not raw.startswith("_") else None
    errors, state = [], None
    if raw:
        low = raw.lower()
        state = next((k for k in DEPLOY_STATES if low.startswith(st(k).lower())), None)
        if state is None:
            errors.append(f"a `{fld('f_deploy_state')}` mező értéke ismeretlen (`{raw}`) — érvényes: "
                          + " · ".join(f"`{st(k)}`" for k in DEPLOY_STATES))
    if state is None:
        state = "deploy_ready" if command else "deploy_none"
    if state == "deploy_ready":
        missing = [fld(k) for k in ("f_deploy_command", "f_deploy_health_check",
                                    "f_deploy_rollback_command") if not _deploy_field(body or "", k)]
        if missing:
            errors.append(f"`{fld('f_deploy_state')}: {st('deploy_ready')}`, de hiányzik: "
                          + ", ".join(f"`{m}`" for m in missing)
                          + " — a `kész` állapot csak valós parancsokkal írható")
    elif command:
        errors.append(f"`{fld('f_deploy_state')}: {st(state)}`, mégis van "
                      f"`{fld('f_deploy_command')}` — parancs csak `{st('deploy_ready')}` "
                      "állapotban állhat (a parancs nélküli állapot nem állíthat működő deployt)")
    tag = _deploy_field(body or "", "f_deploy_tag")
    registry = _deploy_field(body or "", "f_deploy_registry")
    if state == "deploy_ready" and tag_names_registry(tag) and not registry:
        errors.append(f"a `{fld('f_deploy_tag')}` tárolót nevez (`{tag}`), de a "
                      f"`{fld('f_deploy_registry')}` üres — a cél-környezet onnan tölti le a csomagot: "
                      "a mező mondja ki, hogy a parancs feltölti-e, vagy más úton kerül oda")
    smoke = _deploy_field(body or "", "f_package_smoke")
    smoke_none = bool(smoke) and smoke.lower().startswith("none")
    smoke_reasoned = smoke_none and bool(re.match(r"none\s*[—–-]\s*\S", smoke, re.IGNORECASE))
    if smoke_none and not smoke_reasoned:
        errors.append(f"`{fld('f_package_smoke')}: none` indok nélkül — a kivétel alakja "
                      f"`{fld('f_package_smoke')}: none — <ki, mikor, miért>`")
    deploy_files = deploy_file_globs(body or "")
    trial, trial_raw, trial_errors = _trial_deploy(body or "")
    errors.extend(trial_errors)
    if state == "deploy_ready":
        if trial is None and not trial_errors:
            errors.append(f"`{fld('f_deploy_state')}: {st('deploy_ready')}`, de hiányzik: "
                          f"`{fld('f_trial_deploy')}` — a próba-telepítés módja "
                          f"(`{st('trial_sandbox')}` · `{st('trial_local_cluster')}` · "
                          f"`{st('trial_none')} — <indok>` · `{st('trial_undecided')}`)")
        if not deploy_files:
            errors.append(f"`{fld('f_deploy_state')}: {st('deploy_ready')}`, de hiányzik: "
                          f"`{fld('f_deploy_files')}` — a telepítő készlet fájljainak mintái "
                          "(pl. `deploy/**`, `helm/**`, `Dockerfile*`)")
    if trial in ("trial_sandbox", "trial_local_cluster") and not deploy_files:
        errors.append(f"`{fld('f_trial_deploy')}: {st(trial)}`, de a `{fld('f_deploy_files')}` "
                      "üres — a keret ebből ismeri fel a telepítést érintő ciklust")
    return {"state": state, "command": command if state == "deploy_ready" else None,
            "declared": raw is not None, "errors": errors,
            "tag": tag, "registry": registry,
            "diagnostics": _deploy_command(body or "", "f_deploy_diagnostics"),
            "rollback": _deploy_command(body or "", "f_deploy_rollback_command"),
            "running_version": _deploy_command(body or "", "f_deploy_running_version"),
            "package_smoke_none": smoke if smoke_reasoned else None,
            "deploy_files": deploy_files,
            "trial_deploy": trial, "trial_deploy_raw": trial_raw}


TRIAL_MODES = ("trial_sandbox", "trial_local_cluster", "trial_none", "trial_undecided")


def _trial_deploy(body):
    """A `Próba-telepítés` mező: (kulcs | None, nyers érték | None, hibák).
    A `nincs` csak indokkal érvényes (`nincs — <indok>`); a `még nincs kitalálva`
    a nyitott állapot, a `nincs` ágán viselkedik."""
    raw = _deploy_field(body, "f_trial_deploy")
    if raw is None:
        m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_trial_deploy")) + r":\*\*[ \t]*`?(\S.*)$",
                      body, re.MULTILINE | re.IGNORECASE)
        # a `_deploy_field` az üres-szótár `nincs`-ét elnyeli — itt a `nincs` érték
        raw = m.group(1).strip().strip("`").strip() if m and not m.group(1).startswith("_") else None
        if raw and raw.lower() in ("—", "-", "n/a"):
            raw = None
    if not raw:
        return None, None, []
    # `\`helyi klaszter\` — <indok>`: a backtickes érték kibontva, a kiírás ne csonkuljon
    mode_part, sep, rest = raw.strip().partition(" — ")
    raw = mode_part.replace("`", "").strip() + (sep + rest if sep else "")
    low = raw.lower()
    # a hosszabb érték előre: a `még nincs kitalálva` ne essen a `nincs`-re
    for key in sorted(TRIAL_MODES, key=lambda k: -len(st(k))):
        word = st(key).lower()
        if low.startswith(word):
            if key == "trial_none" and not re.match(re.escape(word) + r"\s*[—–-]\s*\S", low):
                return None, raw, [f"`{fld('f_trial_deploy')}: {st('trial_none')}` indok nélkül — az alak "
                                   f"`{fld('f_trial_deploy')}: {st('trial_none')} — <indok>` (ha még nem "
                                   f"tudod: `{st('trial_undecided')}`)"]
            return key, raw, []
    return None, raw, [f"a `{fld('f_trial_deploy')}` mező értéke ismeretlen (`{raw}`) — érvényes: "
                       + " · ".join(f"`{st(k)}`" for k in TRIAL_MODES)]


def deploy_file_globs(body):
    """A `Telepítési fájlok` mező mintái listaként (backtickes tokenek, vagy vesszővel
    / szóközzel elválasztva). Üres / `—` → []."""
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_deploy_files")) + r":\*\*[ \t]*(.*)$",
                  body or "", re.MULTILINE | re.IGNORECASE)
    if not m:
        return []
    value = re.sub(r"_\(.*?\)_", "", m.group(1)).strip()
    ticks = re.findall(r"`([^`]+)`", value)
    items = ticks if ticks else re.split(r"[,\s]+", value)
    return [i.strip() for i in items if i.strip() and i.strip().lower() not in EMPTY]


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
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_smoke_config")) + r":\*\*[ \t]*(.*)$",
                  plan_text or "", re.MULTILINE | re.IGNORECASE)
    if not m:
        return None
    toks = re.findall(r"`([^`]+)`", m.group(1))
    return {"file": toks[0] if toks else None, "params": toks[1:],
            "line": plan_text.count("\n", 0, m.start()) + 1}


# ── HTTPS mindenhol, a HTTP-kivételek és a TLS-kapcsolatok ───────────────────────

def https_everywhere(conventions_text):
    """A `conventions.md` `HTTPS mindenhol` mezője (bárhol a dokumentumban):
    {"value": "yes" | "no" | None, "reason": str, "errors": [..]}. Hiányzó mező: `None`
    (a projekt-beállítás pótolja — a kapuk ilyenkor nem mérnek). A `nem` indok nélkül hiba."""
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_https_everywhere")) + r":\*\*[ \t]*(.*)$",
                  conventions_text or "", re.MULTILINE | re.IGNORECASE)
    if not m:
        return {"value": None, "reason": "", "errors": []}
    raw = m.group(1).strip()
    w = re.match(r"`?([\wáéíóöőúüű]+)`?\s*(?:[—–:-]+\s*(.*))?$", raw, re.IGNORECASE)
    word = (w.group(1).lower() if w else "")
    reason = ((w.group(2) or "").strip() if w else "")
    if word in YES_WORDS:
        return {"value": "yes", "reason": reason, "errors": []}
    if word in NO_WORDS:
        errors = [] if reason else [f"`{fld('f_https_everywhere')}: nem` indok nélkül — az alak "
                                    f"`{fld('f_https_everywhere')}: nem — <indok>`"]
        return {"value": "no", "reason": reason, "errors": errors}
    return {"value": None, "reason": "", "errors": [f"a `{fld('f_https_everywhere')}` mező értéke "
                                                    f"ismeretlen (`{raw}`) — `igen` vagy `nem — <indok>`"]}


HTTP_URL_RE = re.compile(r"http://([^/\s`'\"|)>\]]+)([^\s`'\"|)>\]]*)", re.IGNORECASE)


def http_urls(text):
    """A szöveg `http://` címei: [(url, host:port, sor)] — a `HT1` kapu és a `--lint` közös
    olvasója. A `host:port` kisbetűs, port nélküli címnél a host."""
    out = []
    for no, line in enumerate((text or "").splitlines(), 1):
        for m in HTTP_URL_RE.finditer(line):
            out.append((m.group(0), m.group(1).lower(), no))
    return out


def http_exceptions(plan_text):
    """A terv `HTTP-kivételek` szakaszának sorai: {kulcs: indok}, a kulcs `host:port`,
    `host` vagy komponens-név (kisbetűvel). Indok nélküli sor nem kivétel."""
    body = section_body(plan_text or "", sec("plan_http_exceptions"))
    out = {}
    for line in body.splitlines():
        m = re.match(r"^\s*[-*]\s*`?([^`\s—–]+)`?\s*[—–-]+\s*(\S.*)$", line)
        if m:
            out[m.group(1).lower().removeprefix("http://")] = m.group(2).strip()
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
                 "jira_project": "f_ai_jira_project", "jira_url": "f_ai_jira_url",
                 "jira_token": "f_ai_jira_token", "command": "f_ai_command"}


def alespec_issue_settings(conventions_text):
    """A `conventions.md` „Ale-spec hibajelentés” szakasza: {"present": bool, kulcs: érték|None}
    (a kulcsok: `target`, `code`, `repo`, `jira_project`, `jira_url`, `jira_token`, `command`)."""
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


def tag_names_registry(tag):
    """A csomag-címke tárolót nevez-e: `host.tld[:port]/…` vagy `localhost[:port]/…`
    (konténer-registry, artefakt-tár) — egy puszta `app:1.2.3` nem az."""
    if not tag or "/" not in tag:
        return False
    first = tag.split("/", 1)[0]
    return "." in first or ":" in first or first == "localhost"


def builds_deployer(plan_text):
    """A terv kimondja-e, hogy a ciklus a telepítőt építi (`**<A ciklus a telepítőt
    építi>:** igen`). Csak ebben a ciklusban állhat `dev-test` sor `under construction`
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
CELL_LABELS = {"elofeltetel": "Előfeltétel", "parancs": "Parancs", "takaritas": "Takarítás", "elokeszites": "Előkészítés"}
SONAR_ADVICE = ("a Sonar-elemzés a `conventions.md` statikus és biztonsági ellenőrzéseinek "
                "`sonar` sorába való (`validate` fázis); a sorból a Sonar-parancs kikerül")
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
    sonar = sorted({tok for cmd in commands for tok, _q in cmd if _is_sonar_token(tok)})
    if sonar:
        out.append(("G7", MUST, "Sonar-parancs a tesztfuttatási táblában (`" + "`, `".join(sonar)
                    + "`) — a Sonar a statikus ellenőrzések útján fut, a riportot a "
                      "`sonar-gate.py` adja"))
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
                    "uzenet": message, "javaslat": SONAR_ADVICE if code == "G7" else ADVICE})
        # PR1 — az `Előkészítés` / `Takarítás` cellában hivatkozott szkript létezik és futtatható
        for key in ("elokeszites", "takaritas"):
            for script, problem in _script_problems(row.get(key) or ""):
                findings.append({
                    "sor": row["_sor"], "kategoria": row["kategoria"], "oszlop": CELL_LABELS[key],
                    "szabaly": "PR1", "sulyossag": MUST, "szkript": script,
                    "hianyzik": problem == "nem létezik",
                    "uzenet": f"a hivatkozott szkript (`{script}`) {problem}",
                    "javaslat": "a stack-indító / -leállító egyetlen futtatható szkript a repóban (a terv "
                                "`[P-…]` bejegyzése hozza létre), kézi parancssor helyett"})
        # PR2 — régi, `Előkészítés` oszlop nélküli tábla, az `Előfeltétel` stacket indít
        if not row.get("_has_prep") and STACK_START_RE.search(row.get("elofeltetel") or ""):
            findings.append({
                "sor": row["_sor"], "kategoria": row["kategoria"], "oszlop": CELL_LABELS["elofeltetel"],
                "szabaly": "PR2", "sulyossag": SUGGESTED,
                "uzenet": "az `Előfeltétel` stacket indít — az `Előfeltétel` csak ellenőriz (elérhetőségi "
                          "próba); az indítás bukása így környezeti hiba helyett tesztbukásnak számít",
                "javaslat": "tedd az indítást az `Előkészítés` oszlopba (a tábla végén, a fejléccel)"})
    return rows, findings


STACK_START_RE = re.compile(r"(docker|podman)[- ]compose\b[^;|]*\bup\b|\bcompose\s+up\b|\bkubectl\s+apply\b|"
                            r"\b(start|up)[-_]?(stack|env)\b|\bnpm\s+run\s+start\b", re.IGNORECASE)


def _script_problems(cell):
    """[(szkript, probléma)] — a cella szkript-hivatkozásai, amelyek nem léteznek, vagy
    közvetlen hívásnál nem futtathatók. Csak a kérdésesen fájl-útvonalú tokeneket nézi."""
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
                out.append((tok, "nem létezik"))
            elif pos == 0 and not os.access(path, os.X_OK):
                out.append((tok, "nem futtatható (közvetlen hívás, futtatható bit nélkül)"))
    return out


def format_finding(item):
    weight = "Must fix" if item["sulyossag"] == MUST else "Suggested"
    return (f"{item['szabaly']} [{weight}] {item['sor']}. sor · `{item['kategoria']}` / "
            f"{item['oszlop']}: {item['uzenet']} → {item['javaslat']}")


if __name__ == "__main__":
    print("doc_parsers: modul, nem önálló parancs — a `run-tests.py --lint` és az "
          "`analyze-gate-check.py` importálja.", file=sys.stderr)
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

