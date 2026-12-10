#!/usr/bin/env python3
"""MG kapu — a `manual-test-plan.md` determinisztikus minőségi kapuja
(`as-manual-test-plan` segédparancs, MT5).

Miért kell: a kézi tesztterv értéke azon áll vagy bukik, hogy KONKRÉT
(placeholder-mentes) értékekkel áll benne minden indító parancs, tesztadat,
hívás és elvárt eredmény, és hogy a ciklus minden `DoD-NN` pontja vissza van
vezetve vagy egy tesztcsoportra, vagy egy „kézzel nem tesztelhető" indoklásra.
Ezek gépiesen eldönthetők — egy gyengébb modell hibamódjait (placeholder az
érték helyén, üres cella, lefedetlen DoD, hiányzó `.http` blokk) csak
determinisztikusan lehet elkapni, ezért nem a promptra bízzuk.

Amit ellenőriz:

  MG1  a fájl létezik, és a fejléc <field:f_status> mezője a két megengedett
       mód egyike                                                  → exit 2
  MG2  mind a hat kötelező szekció megvan
  MG3  placeholder- és üres-cella-tilalom az 1-4. szekcióban
  MG4  minden `### TG-NN` csoport teljes (mit tesztelünk / előfeltétel /
       lépés-tábla / minden lépésnek elvárt eredménye)
  MG5  kétirányú DoD-lefedettség (csoport-fejléc ↔ spec Definition of done,
       a „nem kézzel tesztelhető" tábla indoklással elfogadott)
  MG6  az 1. szekció minden komponens-sorában van indító parancs
  MG7  a 3. szekció lefedi a plan gépi futtatási táblájának parancsait;
       as-built módban a felsorolt eredmény-útvonalak léteznek a lemezen
  MG8  útvonal-formátum (RP1): a repón belüli fájlra nincs abszolút és `file://`
       alak, és nincs repóból kifelé mutató `../` (a projekten kívüli fájl útvonala
       abszolút)
  MG9  ahol `curl` van a lépés-táblában, ott ```http blokk is van (és fordítva)
  MG10 a `TG-NN` azonosítók egyediek és hézagmentesek, és a lefedettségi tábla
       `DoD-NN → TG-NN` párjai megegyeznek a csoport-fejlécekkel
  MG11 a csoport-fejlécek `TS-NN` hivatkozásai léteznek a `plan.md`-ben
  MG12 a csoport-fejlécek `TI-<PREFIX>-NNNN` hivatkozásai létező, nem kivezetett leltár-tételek (egy
       meglévő teszt újrahasznosítása — a csoport nem írja le újra, amit a leltár már tartalmaz)
  MG13 kézi lépés nem futtat automatikus tesztet (`mvn test`/`verify`, `-Dtest=`, `gradle test`,
       `pytest`, `npm test`, `npx playwright test`, `jest`, `vitest`, `go test`, `dotnet test` …): az a
       gépi futtatás dolga (3. szekció); ami HTTP-n nem látszik, azt a csoport „Automatikusan fedi" sora
       nevezi meg, nem egy lépés

Kilépő kód: 0 = tiszta · 1 = legalább egy ✗ · 2 = használati/előfeltétel-hiba
            (nem létező ciklusmappa, hiányzó `manual-test-plan.md`, olvashatatlan
            vagy érvénytelen fejléc-státusz).

A script NYELVFÜGGETLEN: minden szekciónév, mezőnév és státusz-érték a
`lang_keys` (`sec()` / `fld()` / `st()`) hívásain keresztül, a telepített
`lang-keys.json`-ból jön.
"""
import argparse
import os
import re
import sys
from pathlib import Path

from lang_keys import fld, sec, st, ui, doc

# ── átvett minták (MT13: MÁSOLÁS, nem refaktor) ───────────────────────────────
# Az alábbi minták és a `section_span` / `check_path_format` logika az
# `analyze-gate-check.py`-ból származik, SZÓ SZERINT. Nem közös modulba emelve,
# mert (a) az `analyze-gate-check.py` fájlnevében kötőjel van, tehát normál
# `import`-tal nem érhető el, (b) egy `gate_common.py` bevezetése az 1200+ soros
# 05-kapu átírását jelentené — aránytalan regressziós kockázat. Ha egy harmadik
# kapunak is kellene, akkor érdemes kiemelni, külön ciklusban.

# forrás: analyze-gate-check.py HEADING_RE / TABLE_ROW_RE / SEPARATOR_ROW_RE /
#         PLACEHOLDER_CELL_RE (543-546. sor)
HEADING_RE = re.compile(r"^(#{2,4})\s+(.*)$")
TABLE_ROW_RE = re.compile(r"^\s*\|(.+)\|\s*$")
SEPARATOR_ROW_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
PLACEHOLDER_CELL_RE = re.compile(r"^\s*(_.*_|\.\.\.|—|-{1,3}|<.*>)\s*$")

# forrás: analyze-gate-check.py KO1_PLACEHOLDER_RE (814. sor) — az MG3 ugyanazt
# a hibát keresi, mint a C6: placeholder a konkrét érték helyén.
# nyelvfüggő ág — az analyze-gate-check.py C6-jával közös adósság: a magyar
# kulcsszavakra épülő ág angol projekt-nyelvnél gyengébben fog. SZÁNDÉKOSAN nem
# javítjuk itt: az egyoldalú „javítás" pont a két kapu eltéréséhez vezetne.
KO1_PLACEHOLDER_RE = re.compile(
    r"<[^>\n]*(?:ide\s+j|TODO|todo|kitölt|megadni|érték|url|URL|jelszó|password)[^>\n]*>"
    r"|(?<![\w-])(?:TODO|TBD|FIXME|XXX)(?![\w-])"
    r"|(?<![\w-])(?:pl\.\s*)?<\.\.\.>"
)

# forrás: analyze-gate-check.py FENCE_RE (907. sor)
FENCE_RE = re.compile(r"^\s*```([A-Za-z0-9_+-]*)\s*$")

# forrás: analyze-gate-check.py FILE_URI_RE … R1_MAX_PER_DOC, outside_target, outward_paths,
#         repo_root_variants (az `R1` blokk)
FILE_URI_RE = re.compile(r"file:///?[^\s`\)\]]+")
PLACEHOLDER_PATH_RE = re.compile(r"(?<![\w.])(?:/path/to/|<projekt>/|<project>/|/абс)[^\s`\)\]\|]*")
MD_ABS_LINK_RE = re.compile(r"\]\((/[^)\s]*|file://[^)\s]*|[A-Za-z]:[\\/][^)\s]*)\)")
ABS_REPO_PATH_RE = re.compile(r"(?<![\w.:/])/((?:[\w.-]+/)+[\w.-]+\.[A-Za-z0-9]{1,5})(?![\w/])")
REL_UP_RE = re.compile(r"(?<![\w./-])((?:\.\./)+[^\s`'\")\]|,;]*)")
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
MD_REL_UP_LINK_RE = re.compile(r"\]\((\.\./[^)\s#]*)")
COMMAND_FENCES = {"", "bash", "sh", "shell", "console", "zsh", "powershell", "ps1", "pwsh", "cmd", "bat"}
R1_MAX_PER_DOC = 10


def repo_root_variants(repo_root):
    """A repó gyökerének abszolút alakjai (posix + Windows backslash)."""
    try:
        absolute = repo_root.resolve()
    except OSError:
        return []
    text = str(absolute)
    if text in (".", "/", ""):
        return []
    variants = {text, text.replace("\\", "/")}
    if "/" in text:
        variants.add(text.replace("/", "\\"))
    return [v for v in variants if len(v) > 1]


def outside_target(repo_abs, base_abs, rel):
    """A `base_abs`-ból feloldott `rel` abszolút alakja, ha a repón kívül esik; különben None."""
    target = os.path.normpath(os.path.join(base_abs, rel.split(":", 1)[0]))
    try:
        inside = os.path.commonpath([repo_abs, target]) == repo_abs
    except ValueError:
        inside = False
    return None if inside else target


def outward_paths(line, in_fence, fence_lang, repo_abs, doc_dir):
    """A sor repóból kifelé mutató relatív útvonalai: [(érték, a feloldott abszolút alak)]."""
    hits = []
    if in_fence:
        spans = [line] if fence_lang in COMMAND_FENCES else []
    else:
        spans = INLINE_CODE_RE.findall(line)
    for span in spans:
        for m in REL_UP_RE.finditer(span):
            rel = m.group(1)
            target = outside_target(repo_abs, repo_abs, rel)
            if target is None:
                continue
            local = os.path.normpath(os.path.join(doc_dir, rel.split(":", 1)[0]))
            if outside_target(repo_abs, doc_dir, rel) is None and os.path.exists(local):
                continue
            hits.append((rel, target))
    if not in_fence:
        for m in MD_REL_UP_LINK_RE.finditer(line):
            target = outside_target(repo_abs, doc_dir, m.group(1))
            if target is not None:
                hits.append((m.group(1), target))
    return hits

# forrás: analyze-gate-check.py DOD_RE / DOD_BULLET_RE (123-124. sor)
DOD_RE = re.compile(r"DoD-(\d+[a-z]?)")
DOD_BULLET_RE = re.compile(r"^\s*-\s*\[[ xX]\]\s*(.+)$")

# ── saját minták ──────────────────────────────────────────────────────────────
# A tesztcsoport-fejléc kötött formája: `### TG-NN — <név>  (DoD-NN, DoD-NN)`
TG_HEADING_RE = re.compile(r"^###\s+(TG-(\d+))\b(.*)$")
TG_TOKEN_RE = re.compile(r"\bTG-(\d+)\b")
TS_TOKEN_RE = re.compile(r"\bTS-\d+\b")
from doc_parsers import INVENTORY_DIR, TI_ID_RE, read_inventory  # noqa: E402
# Az MG3 nyelvsemleges helyőrző-mintája. A generikus `<...>` alak KÉT esetben
# helyőrző (és nem pl. egy XML-tag a payloadban): ha a tartalma szóközt
# tartalmaz (`<a csoport neve>`), vagy ha CSUPA NAGYBETŰS/aláhúzásos
# (`<TOKEN>`, `<CYCLE_NAME>`). Egy `<user>` alakú XML-tag így nem bukik.
ANGLE_PLACEHOLDER_RE = re.compile(r"<[^<>\n]*\s[^<>\n]*>|<[A-Z][A-Z0-9_]*>")
WORD_PLACEHOLDER_RE = re.compile(r"(?<![\w-])(?:TODO|TBD|FIXME|XXX|xxx)(?![\w-])")
ELLIPSIS_CELL_RE = re.compile(r"^\s*(\.\.\.|…|`\.\.\.`|`…`)\s*$")
EMPTY_VALUES = {"", "-", "–", "—", "n/a", "na", "nincs", "none"}
MACHINE_TABLE_CMD_COL = 3  # forrás: run-tests.py parse_matrix — cells[3] = parancs


def _force_utf8_output():
    """Windows-kompatibilitás: a konzol örökölt kódlapja (cp852 / cp1250) nem
    tudja megjeleníteni a kimenet tipográfiai és ékezetes karaktereit (✓, →, ő),
    és a `print()` ilyenkor `UnicodeEncodeError`-t dobna. Forrás: ds22-gate-check.py."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


class Findings:
    """✗ gyűjtő. Az `add()` szignatúrája szándékosan azonos az
    `analyze-gate-check.py` gyűjtőjével, hogy az átvett `check_path_format`
    változtatás nélkül működjön (a `phase` argumentumot itt nem használjuk)."""

    def __init__(self):
        self.items = []

    def add(self, code, phase, msg):
        self.items.append((code, msg))

    def codes(self):
        return {code for code, _ in self.items}


# ── szekció- és táblakezelés ──────────────────────────────────────────────────
def section_span(lines, title_substr):
    """Egy címsor (`##`-`####`) törzsének (kezdő, végző) SORINDEXE; a törzs a
    következő, azonos vagy magasabb szintű címsorig tart. (None, None), ha a
    címsor nincs meg.

    forrás: analyze-gate-check.py section_body (564. sor) — ugyanaz a logika,
    csak sorindexet ad vissza, hogy a ✗ sorok fájl:sor bizonyítékot kaphassanak."""
    start = level = None
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if not m:
            continue
        if start is None:
            if title_substr in m.group(2):
                start, level = i + 1, len(m.group(1))
            continue
        if len(m.group(1)) <= level:
            return start, i
    if start is None:
        return None, None
    return start, len(lines)


def section_lines(lines, title_substr):
    """A szekció törzsének [(sorszám, sor)] listája (1-alapú sorszám)."""
    start, end = section_span(lines, title_substr)
    if start is None:
        return []
    return [(i + 1, lines[i]) for i in range(start, end)]


def parse_tables(numbered_lines):
    """A megadott sorokban álló MINDEN markdown tábla:
    [(fejléc-cellák, [(sorszám, cellák)])].

    A fejlécsor átugrása állapotgéppel megy (`seen_separator`) — amíg a
    `|---|---|` elválasztó nem jött, a sorokat nem adatnak tekintjük. A
    sablon-/példasorokat (minden cellája placeholder vagy üres) kihagyja.
    forrás: analyze-gate-check.py table_rows / check_env_coordinates (C6)."""
    tables = []
    header, rows, prev, seen_sep = None, [], None, False

    def flush():
        nonlocal header, rows, prev, seen_sep
        if header is not None:
            tables.append((header, rows))
        header, rows, prev, seen_sep = None, [], None, False

    for lineno, line in numbered_lines:
        m = TABLE_ROW_RE.match(line)
        if not m:
            flush()
            continue
        cells = [c.strip() for c in m.group(1).split("|")]
        if SEPARATOR_ROW_RE.match(line):
            seen_sep = True
            header = prev if prev is not None else []
            continue
        if not seen_sep:
            prev = cells
            continue
        if cells and all(PLACEHOLDER_CELL_RE.match(c) or not c for c in cells):
            continue  # sablon-/példasor
        rows.append((lineno, cells))
    flush()
    return tables


def col_index(header, field_name):
    """Az oszlop indexe, amelynek fejléce tartalmazza a mezőnevet (kisbetűs
    részillesztés). None, ha nincs ilyen oszlop."""
    needle = field_name.lower()
    for i, cell in enumerate(header):
        if needle in cell.lower():
            return i
    return None


def header_field(lines, field_key):
    """A dokumentum fejléc-blokkjának `**<mezőnév>:** érték` sora — az érték."""
    pattern = re.compile(r"^\s*\**\s*" + re.escape(fld(field_key)) + r"\s*:\s*\**\s*(.*)$",
                         re.IGNORECASE)
    for line in lines:
        clean = line.replace("**", "").strip()
        m = pattern.match(clean)
        if m:
            return m.group(1).strip()
    return None


# ── MG3 ───────────────────────────────────────────────────────────────────────
def check_placeholders(lines, f):
    """MG3 — placeholder- és üres-cella-tilalom az 1-4. szekcióban.

    Két szemantikai csapda, amit az `analyze-gate-check.py` C6-jából PONTOSAN így
    kell átvenni, különben a két kapu mást mond ugyanarra a szövegre:
      1. A CSUPA-placeholder sor NEM hiba: az sablonsor (`continue`). Csak abban
         a sorban hiba az üres cella, amelyikben legalább egy valódi érték is áll.
         A `—` tehát LEGÁLIS „nem értelmezhető" jelölés, nem hiányzó adat.
      2. A fejlécsor átugrása állapotgéppel megy (`seen_separator`)."""
    for key in ("mt_environment", "mt_test_data", "mt_automated_tests", "mt_manual_groups"):
        body = section_lines(lines, sec(key))
        if not body:
            continue
        in_fence = False
        for lineno, line in body:
            if FENCE_RE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue  # a `.http` / `curl` blokk tartalma konkrét adat
            for rx in (KO1_PLACEHOLDER_RE, ANGLE_PLACEHOLDER_RE, WORD_PLACEHOLDER_RE):
                m = rx.search(line)
                if m:
                    f.add("MG3", "—", ui("mtg_placeholder", lineno=lineno, v1=m.group(0)[:70], v2=sec(key)))
                    break
        for header, rows in parse_tables(body):
            for lineno, cells in rows:
                bad = [i for i, c in enumerate(cells)
                       if not c or ELLIPSIS_CELL_RE.match(c)]
                if bad:
                    name = cells[0] if cells and cells[0] else ui("mtg_c097")
                    label = header[bad[0]] if bad[0] < len(header) and header[bad[0]] else f"#{bad[0] + 1}"
                    f.add("MG3", "—", ui("mtg_empty_cells", lineno=lineno, name=name, v1=len(bad), label=label))


# ── tesztcsoportok ────────────────────────────────────────────────────────────
def test_groups(lines):
    """A `### TG-NN` csoportok: [{id, num, dods, start, end}] (sorindexek)."""
    start, end = section_span(lines, sec("mt_manual_groups"))
    if start is None:
        return []
    groups = []
    for i in range(start, end):
        m = TG_HEADING_RE.match(lines[i])
        if m:
            groups.append({
                "id": m.group(1),
                "num": int(m.group(2)),
                "lineno": i + 1,
                "dods": [f"DoD-{d}" for d in DOD_RE.findall(m.group(3))],
                "ts": TS_TOKEN_RE.findall(m.group(3)),
                "ti": TI_ID_RE.findall(m.group(3)),
                "start": i + 1,
                "end": end,
            })
    for a, b in zip(groups, groups[1:]):
        a["end"] = b["lineno"] - 1
    # A `Nem kézzel tesztelhető` alszekció a 4. szekció végén áll — az utolsó
    # csoport törzse ott véget ér, különben a tábláját a csoportjának hinnénk.
    nm_start, _ = section_span(lines, sec("mt_not_manual"))
    if groups and nm_start is not None and groups[-1]["lineno"] < nm_start <= groups[-1]["end"]:
        groups[-1]["end"] = nm_start - 1
    return groups


def group_lines(lines, group):
    return [(i + 1, lines[i]) for i in range(group["start"], group["end"])]


# MG13 — egy automatikus teszt futtatása (a kézi lépés helyett a gépi futtatás dolga)
AUTO_TEST_RE = re.compile(
    r"(?<![\w-])(?:"
    r"(?:mvn|mvnw|\./mvnw)\b[^|`]*?(?<![\w-])(?:test|verify|integration-test)(?![\w-])"
    r"|-D(?:it\.)?test="
    r"|(?:gradle|gradlew|\./gradlew)\b[^|`]*?(?<![\w-])(?:test|check|integrationTest)(?![\w-])"
    r"|pytest|python3?\s+-m\s+(?:pytest|unittest)"
    r"|(?:npm|yarn|pnpm)\s+(?:run\s+)?test(?![\w-])"
    r"|npx\s+(?:playwright\s+test|jest|vitest|mocha|cypress\s+run)"
    r"|go\s+test|dotnet\s+test|cargo\s+test"
    r")", re.IGNORECASE)


def check_groups(lines, f):
    """MG4 — minden csoport teljes; MG9 — `curl` ↔ ```http blokk szimmetria; MG13 — kézi lépés nem
    futtat automatikus tesztet."""
    groups = test_groups(lines)
    if not groups:
        f.add("MG4", "—", ui("mtg_no_groups", v1=sec('mt_manual_groups')))
        return groups

    for g in groups:
        body = group_lines(lines, g)
        text = "\n".join(line for _, line in body)
        missing = []
        for key in ("f_what_we_test", "f_prerequisite", "f_cleanup"):
            if not re.search(r"\*\*\s*" + re.escape(fld(key)) + r"\s*:", text, re.IGNORECASE):
                missing.append(f"`{fld(key)}`")
        if missing:
            f.add("MG4", "—", ui("mtg_missing_row", v1=g['id'], v2=g['lineno'], v3=', '.join(missing)))

        step_table = None
        for header, rows in parse_tables(body):
            if col_index(header, fld("f_steps")) is not None or \
               col_index(header, fld("f_expected_result")) is not None:
                step_table = (header, rows)
                break
        if step_table is None:
            f.add("MG4", "—", ui("mtg_no_step_table", v1=g['id'], v2=g['lineno'], v3=fld('f_steps'), v4=fld('f_expected_result')))
            continue
        header, rows = step_table
        if not rows:
            f.add("MG4", "—", ui("mtg_step_table_empty", v1=g['id'], v2=g['lineno']))
        idx = col_index(header, fld("f_expected_result"))
        if idx is None:
            f.add("MG4", "—", ui("mtg_step_col_missing", v1=g['id'], v2=g['lineno'], v3=fld('f_expected_result')))
        else:
            for lineno, cells in rows:
                value = cells[idx].strip() if idx < len(cells) else ""
                if not value or value.lower() in EMPTY_VALUES or ELLIPSIS_CELL_RE.match(value):
                    f.add("MG4", "—", ui("mtg_step_cell_empty", v1=g['id'], lineno=lineno, v2=fld('f_expected_result')))
        for lineno, cells in rows:
            for k, cell in enumerate(cells):
                if k == idx:
                    continue
                m = AUTO_TEST_RE.search(cell)
                if m:
                    f.add("MG13", "—", ui("mtg_auto_test_step", v1=g['id'], lineno=lineno, v2=m.group(0).strip()))
                    break

        # MG9 — a két hívási alak együtt jár: a `curl` a terminálnak, a `.http`
        # blokk a VSCode REST Client / IntelliJ felületének. Az egyik nélkül a
        # terv fél közönségnek szól.
        has_curl = re.search(r"(?<![\w-])curl(?![\w-])", text) is not None
        has_http = any(FENCE_RE.match(line) and FENCE_RE.match(line).group(1).lower() == "http"
                       for _, line in body)
        if has_curl and not has_http:
            f.add("MG9", "—", ui("mtg_curl_no_http", v1=g['id'], v2=g['lineno']))
        if has_http and not has_curl:
            f.add("MG9", "—", ui("mtg_http_no_curl", v1=g['id'], v2=g['lineno']))
    return groups


def check_group_ids(lines, groups, f):
    """MG10 — a `TG-NN` azonosítók egyediek és hézagmentesek, és a lefedettségi
    tábla párjai megegyeznek a csoport-fejlécekkel."""
    nums = [g["num"] for g in groups]
    dupes = sorted({n for n in nums if nums.count(n) > 1})
    if dupes:
        f.add("MG10", "—", ui("mtg_dup_group")
                           + ", ".join(f"TG-{n:02d}" for n in dupes))
    if nums:
        expected = list(range(1, len(nums) + 1))
        if sorted(nums) != expected:
            missing = [n for n in expected if n not in nums]
            f.add("MG10", "—", ui("mtg_tg_gap", v1=len(nums), v2=', '.join(f'TG-{n:02d}' for n in missing)))

    header_pairs = {(d, g["id"]) for g in groups for d in g["dods"]}
    table_pairs = set()
    for header, rows in parse_tables(section_lines(lines, sec("mt_coverage"))):
        for _, cells in rows:
            dods = [f"DoD-{d}" for d in DOD_RE.findall(cells[0] if cells else "")]
            tgs = [f"TG-{int(n):02d}" for n in TG_TOKEN_RE.findall(" ".join(cells[1:]))]
            for d in dods:
                for t in tgs:
                    table_pairs.add((d, t))
    if not table_pairs and header_pairs:
        f.add("MG10", "—", ui("mtg_empty_table", v1=sec('mt_coverage'), v2=len(header_pairs)))
    else:
        for pair in sorted(header_pairs - table_pairs):
            f.add("MG10", "—", ui("mtg_pair_not_in_table", v1=pair[0], v2=pair[1], v3=sec('mt_coverage')))
        for pair in sorted(table_pairs - header_pairs):
            f.add("MG10", "—", ui("mtg_pair_not_in_heading", v1=pair[0], v2=pair[1], v3=sec('mt_coverage')))


# ── MG11 ──────────────────────────────────────────────────────────────────────
def check_ts_refs(groups, plan_text, f):
    """MG11 — a csoport-fejlécek `TS-NN` hivatkozásai léteznek a `plan.md`-ben (a forgatókönyv a
    csoport forrása; a Testmo plugin ezzel köti a kézi esetet az automatához). `plan.md` nélkül
    (quick-flow) nincs mit mérni."""
    if plan_text is None:
        return
    known = set(TS_TOKEN_RE.findall(plan_text))
    for g in groups:
        for ts in g.get("ts") or []:
            if ts not in known:
                f.add("MG11", "—", ui("mtg_ts_unknown", v1=g["id"], v2=g["lineno"], v3=ts))


# ── MG12 ──────────────────────────────────────────────────────────────────────
def check_ti_refs(groups, repo_root, f):
    """MG12 — a csoport-fejlécek `TI-…` hivatkozásai létező, nem kivezetett leltár-tételek."""
    refs = [(g, ti) for g in groups for ti in g.get("ti") or []]
    if not refs:
        return
    items = {it["id"]: it for it in (read_inventory(repo_root) or [])}
    for g, ti in refs:
        it = items.get(ti)
        if it is None:
            f.add("MG12", "—", ui("mtg_ti_unknown", v1=g["id"], v2=g["lineno"], v3=ti, path=INVENTORY_DIR))
        elif it.get("retired"):
            f.add("MG12", "—", ui("mtg_ti_retired", v1=g["id"], v2=g["lineno"], v3=ti, v4=st("retired")))


# ── MG5 ───────────────────────────────────────────────────────────────────────
def dod_ids(spec_text):
    """A spec `Definition of done` szekciójának `DoD-NN` azonosítói, sorrendben.
    forrás: analyze-gate-check.py dod_ids (668. sor) — szó szerint, hogy a két
    kapu ugyanazt a halmazt lássa."""
    out = []
    spec_lines = spec_text.splitlines()
    for _, line in section_lines(spec_lines, sec("definition_of_done")):
        m = DOD_BULLET_RE.match(line)
        if not m:
            continue
        found = DOD_RE.search(m.group(1))
        if found and found.group(1) not in out:
            out.append(found.group(1))
    return out


def not_manual_dods(lines, f):
    """A `Nem kézzel tesztelhető` tábla `DoD-NN`-jei — CSAK azok, amelyek mellett
    indoklás is áll (MT10: azonosító + egy mondat indoklás + mi fedi)."""
    accepted = set()
    for header, rows in parse_tables(section_lines(lines, sec("mt_not_manual"))):
        for lineno, cells in rows:
            dods = [f"DoD-{d}" for d in DOD_RE.findall(cells[0] if cells else "")]
            if not dods:
                continue
            reason = cells[1].strip() if len(cells) > 1 else ""
            if not reason or reason.lower() in EMPTY_VALUES or ELLIPSIS_CELL_RE.match(reason):
                f.add("MG5", "—", ui("mtg_no_reason", lineno=lineno, v1=', '.join(dods), v2=sec('mt_not_manual')))
                continue
            accepted.update(dods)
    return accepted


def check_dod_coverage(lines, spec_text, groups, f, spec_name="spec.md"):
    """MG5 — kétirányú DoD-lefedettség."""
    for g in groups:
        if not g["dods"]:
            f.add("MG5", "—", ui("mtg_no_dod_in_heading", v1=g['id'], v2=g['lineno']))
    covered = {d for g in groups for d in g["dods"]} | not_manual_dods(lines, f)
    if spec_text is None:
        return ui("mtg_c088", spec_name=spec_name)
    ids = [f"DoD-{n}" for n in dod_ids(spec_text)]
    if not ids:
        return ui("mtg_c089", spec_name=spec_name, v1=sec('definition_of_done'))
    missing = [d for d in ids if d not in covered]
    for d in missing:
        f.add("MG5", "—", ui("mtg_dod_uncovered", spec_name=spec_name, d=d, v1=sec('mt_not_manual')))
    return f"{len(ids) - len(missing)}/{len(ids)} `DoD-NN` lefedve"


# ── MG6 / MG7 ─────────────────────────────────────────────────────────────────
def check_startup_commands(lines, f):
    """MG6 — az 1. szekció minden komponens-sorában van nem üres, nem placeholder
    indító parancs."""
    body = section_lines(lines, sec("mt_environment"))
    if not body:
        return ui("mtg_c090")
    checked = 0
    for header, rows in parse_tables(body):
        idx = col_index(header, fld("f_startup"))
        if idx is None:
            continue
        for lineno, cells in rows:
            checked += 1
            value = cells[idx].strip().strip("`").strip() if idx < len(cells) else ""
            name = cells[0] if cells and cells[0] else ui("mtg_c094")
            if (not value or value.lower() in EMPTY_VALUES
                    or ELLIPSIS_CELL_RE.match(value)
                    or ANGLE_PLACEHOLDER_RE.search(value)
                    or KO1_PLACEHOLDER_RE.search(value)):
                f.add("MG6", "—", ui("mtg_no_command", lineno=lineno, name=name, v1=fld('f_startup'), v2=value or ui("mtg_c101")))
    if not checked:
        f.add("MG6", "—", ui("mtg_no_component_col", v1=fld('f_startup')))
        return ui("mtg_c091")
    return ui("mtg_c085", checked=checked)


def machine_commands(plan_text):
    """A plan gépi futtatási táblájának parancsai.
    forrás: run-tests.py parse_matrix — a 4. oszlop (index 3) a parancs."""
    if plan_text is None:
        return []
    out = []
    for header, rows in parse_tables(section_lines(plan_text.splitlines(), sec("machine_run_table"))):
        for _, cells in rows:
            if len(cells) <= MACHINE_TABLE_CMD_COL:
                continue
            cmd = cells[MACHINE_TABLE_CMD_COL].strip().strip("`").strip()
            if cmd and cmd.lower() not in EMPTY_VALUES and cmd not in out:
                out.append(cmd)
    return out


def normalize_cmd(value):
    return " ".join(value.replace("`", " ").split()).lower()


def check_automated_tests(lines, plan_text, mode, cycle_path, f):
    """MG7 — a 3. szekció HALMAZKÉNT lefedi a plan gépi futtatási táblájának
    parancsait; as-built módban a felsorolt eredmény-útvonalak léteznek."""
    body = section_lines(lines, sec("mt_automated_tests"))
    if not body:
        return ui("mtg_c092")
    haystack = normalize_cmd("\n".join(line for _, line in body))
    commands = machine_commands(plan_text)
    for cmd in commands:
        if normalize_cmd(cmd) not in haystack:
            f.add("MG7", "—", ui("mtg_command_missing", v1=sec('machine_run_table'), cmd=cmd, v2=sec('mt_automated_tests')))

    note = ui("mtg_c086", v1=len(commands))
    if mode != st("mtp_as_built").lower():
        return ui("mtg_c093", note=note)

    results_line = None
    marker = re.compile(r"^\s*[-*]?\s*\**\s*`?" + re.escape(fld("f_test_results_so_far"))
                        + r"`?\s*\**\s*:\s*(.*)$", re.IGNORECASE)
    for lineno, line in body:
        m = marker.match(line.replace("**", ""))
        if m:
            results_line = (lineno, m.group(1))
            break
    if results_line is None:
        f.add("MG7", "—", ui("mtg_no_results_line", v1=sec('mt_automated_tests'), v2=fld('f_test_results_so_far')))
        return note
    lineno, value = results_line
    paths = re.findall(r"`([^`\n]+)`", value)
    checked = 0
    for raw in paths:
        candidate = raw.strip().rstrip("/")
        if "/" not in candidate and "." not in candidate:
            continue  # nem útvonal (pl. egy megjegyzés backtickben)
        checked += 1
        if not (cycle_path / candidate).exists() and not (Path(".") / candidate).exists():
            f.add("MG7", "—", ui("mtg_result_path_missing", lineno=lineno, candidate=candidate))
    return ui("mtg_c087", note=note, checked=checked)


# ── MG8 ───────────────────────────────────────────────────────────────────────
def check_path_format(docs, repo_root, f):
    """MG8 = R1 (RP1) — a dokumentum útvonalai.

    forrás: analyze-gate-check.py check_path_format (az `R1` blokk) — SZÓ SZERINT.
    A `docs` elemei: (név, szöveg, fázis, a dokumentum útja). A repó gyökerének
    abszolút alakja, a `file://` és a placeholder alak mindenhol hiba (kódblokkban
    is); a repó gyökerén kívüli abszolút útvonal nem (a projekten kívüli fájlé épp
    az); a repóból kifelé mutató `../` hiba; a „gyökér-abszolút repó-útvonal"
    alakot csak kódblokkon KÍVÜL jelezzük, mert egy parancsban a konténer-belső
    `/opt/app/...` útvonal jogos lehet."""
    roots = repo_root_variants(repo_root)
    repo_abs = str(repo_root.resolve())
    for doc, text, phase, *doc_path in docs:
        doc_dir = str(Path(doc_path[0]).resolve().parent) if doc_path else repo_abs
        hits, in_fence, fence_lang = 0, False, ""
        for lineno, line in enumerate(text.splitlines(), start=1):
            fm = FENCE_RE.match(line)
            if fm:
                in_fence = not in_fence
                fence_lang = fm.group(1).lower() if in_fence else ""
                continue
            found = []
            for root in roots:
                if root in line:
                    found.append((root[:70], ui("mtg_c105")))
                    break
            for m in FILE_URI_RE.finditer(line):
                found.append((m.group(0)[:70], ui("mtg_c098")))
            for m in PLACEHOLDER_PATH_RE.finditer(line):
                found.append((m.group(0)[:70], ui("mtg_c100")))
            for rel, target in outward_paths(line, in_fence, fence_lang, repo_abs, doc_dir):
                found.append((rel[:70], ui("mtg_c104", abs=target)))
            if not in_fence:
                for m in MD_ABS_LINK_RE.finditer(line):
                    found.append((m.group(1)[:70], ui("mtg_c102")))
                for m in ABS_REPO_PATH_RE.finditer(line):
                    if (repo_root / m.group(1)).is_file():
                        found.append((m.group(0)[:70], ui("mtg_c103", v1=m.group(1))))
            if found:
                value, why = found[0]
                extra = ui("mtg_c096", v1=len(found) - 1) if len(found) > 1 else ""
                hits += 1
                if hits <= R1_MAX_PER_DOC:
                    f.add("MG8", phase, ui("mtg_path_format", doc=doc, lineno=lineno, why=why, value=value, extra=extra))
        if hits > R1_MAX_PER_DOC:
            f.add("MG8", phase, ui("mtg_more_path_errors", doc=doc, v1=hits - R1_MAX_PER_DOC))


# ── main ──────────────────────────────────────────────────────────────────────
MANDATORY_SECTIONS = ("mt_environment", "mt_test_data", "mt_automated_tests",
                      "mt_manual_groups", "mt_coverage", "mt_changelog")


def read(path):
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return None


def main():
    _force_utf8_output()
    parser = argparse.ArgumentParser(description=doc(__doc__, "mtg_doc"),
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cycle_path", help=ui("mtg_h091"))
    parser.add_argument("--mode", choices=("planned", "as-built"), default=None,
                        help=ui("mtg_h092"))
    parser.add_argument("--repo-root", default=".",
                        help=ui("mtg_h093"))
    args = parser.parse_args()

    cycle = Path(args.cycle_path)
    if not cycle.is_dir():
        print(ui("mtg_no_cycle_dir", cycle=cycle), file=sys.stderr)
        return 2

    doc_path = cycle / "manual-test-plan.md"
    text = read(doc_path)
    if text is None:
        print(ui("mtg_no_doc", doc_path=doc_path), file=sys.stderr)
        return 2

    lines = text.splitlines()
    planned, as_built = st("mtp_planned").lower(), st("mtp_as_built").lower()
    raw_status = header_field(lines[:20], "f_status")
    status = (raw_status or "").split("|")[0].strip().lower() if raw_status else None
    if status not in (planned, as_built):
        print(ui("mtg_mg1_bad", doc_path=doc_path, v1=fld('f_status'), raw_status=raw_status, v2=st('mtp_planned'), v3=st('mtp_as_built')), file=sys.stderr)
        return 2
    mode = {"planned": planned, "as-built": as_built}.get(args.mode, status)

    # Teljes flow: `spec.md`. Quick-flow: a spec+terv összevont `spec-plan.md`
    # (az átnevezés előtt indult ciklusokban még `spec.md`) — mindkettőt elfogadjuk.
    spec_path = cycle / "spec.md"
    if not spec_path.is_file() and (cycle / "spec-plan.md").is_file():
        spec_path = cycle / "spec-plan.md"
    spec_text = read(spec_path)
    plan_text = read(cycle / "plan.md")

    f = Findings()
    print(ui("mtg_title", doc_path=doc_path))
    print(ui("mtg_mode", mode=mode, v1=ui("mtg_c095") if args.mode else ''))
    print(ui("mtg_mg1_ok", status=status))

    missing_sections = [sec(k) for k in MANDATORY_SECTIONS
                        if section_span(lines, sec(k))[0] is None]
    if missing_sections:
        f.add("MG2", "—", ui("mtg_missing_section") + ", ".join(f"`{s}`" for s in missing_sections))
        print(ui("mtg_mg2_bad", v1=len(missing_sections)))
    else:
        print(ui("mtg_mg2_ok", v1=len(MANDATORY_SECTIONS)))

    before = len(f.items)
    check_placeholders(lines, f)
    print(ui("mtg_mg3", v1='✓' if len(f.items) == before else '✗', v2=len(f.items) - before))

    before = len(f.items)
    groups = check_groups(lines, f)
    print(ui("mtg_mg4", v1='✓' if len(f.items) == before else '✗', v2=len(groups), v3=len(f.items) - before))

    before = len(f.items)
    note = check_dod_coverage(lines, spec_text, groups, f, spec_path.name)
    print(ui("mtg_mg5", v1='✓' if len(f.items) == before else '✗', note=note))
    if spec_text is None:
        print(ui("mtg_no_spec"))

    before = len(f.items)
    note = check_startup_commands(lines, f)
    print(ui("mtg_mg6", v1='✓' if len(f.items) == before else '✗', note=note))

    before = len(f.items)
    note = check_automated_tests(lines, plan_text, mode, cycle, f)
    print(ui("mtg_mg7", v1='✓' if len(f.items) == before else '✗', note=note))
    if plan_text is None:
        print(ui("mtg_no_plan"))

    before = len(f.items)
    check_path_format([("manual-test-plan.md", text, "—", doc_path)], Path(args.repo_root), f)
    print(ui("mtg_mg8", v1='✓' if len(f.items) == before else '✗', v2=len(f.items) - before))

    before = len(f.items)
    check_group_ids(lines, groups, f)
    print(ui("mtg_mg10", v1='✓' if len(f.items) == before else '✗', v2=len(f.items) - before))

    before = len(f.items)
    check_ts_refs(groups, plan_text, f)
    print(ui("mtg_mg11", v1='✓' if len(f.items) == before else '✗', v2=len(f.items) - before))

    before = len(f.items)
    check_ti_refs(groups, Path(args.repo_root), f)
    print(ui("mtg_mg12", v1='✓' if len(f.items) == before else '✗', v2=len(f.items) - before))

    if not f.items:
        print(ui("mtg_ok"))
        return 0

    print(ui("mtg_failed", v1=len(f.items)))
    for code, msg in f.items:
        print(f"  ✗ [{code}] {msg}")
    print(ui("mtg_failed_todo"))
    return 1


if __name__ == "__main__":
    sys.exit(main())
