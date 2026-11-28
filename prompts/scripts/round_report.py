#!/usr/bin/env python3
"""A validálási riport és a kör-mappák közös olvasója (nem önálló kapu).

A `round-log.py` (író), a `validate-gate-check.py`, a `contract-guard.py` és a
`cycle-status.py` (olvasók) ugyanazt a szerkezetet látják — ez a modul az
egyetlen hely, ahol a szerkezet olvasása le van írva:

  · a riport helye: `test-report/<mappa>/validation-report.md`, ha létezik,
    különben a régebbi `test-report/validation-report.md`;
  · a bukás-számláló: `test-report/<mappa>/failure-counter.json`
    (a `failure-counter.py` írja; a riportban nincs gépi napló);
  · a kör-blokkok: `## <Kör> N — <időbélyeg> — <kör-típus> — <eredmény>`;
  · a kör „Megállapítások" táblája: `Azonosító | Súlyosság | Mi a baj | Mi lett vele`;
  · a kör review-ja: `test-report/<mappa>/round-NN/code-review.md`, a három
    címke szerinti szakaszokkal (`MF-NN` · `SG-NN` · `NH-NN`);
  · a tesztek átnézése (az `as-test-reviewer`, csak zöld teljes körben):
    `test-report/<mappa>/round-NN/test-review.md` (`TMF-NN` · `TSG-NN` · `TNH-NN`);
  · a kör javítási munkalistája: `test-report/<mappa>/round-NN/validate-task.md`.

`<mappa>` = `validate` (helyben) vagy `pr-validate` (a PR körében). A régebbi
riporthely (`test-report/validation-report.md`) csak a `validate` mappánál él.
"""
import json
import re
from pathlib import Path

from lang_keys import fld, sec, st, ui

DEFAULT_BASE = "validate"
REVIEW_ID_RE = re.compile(r"\b(MF|SG|NH)-\d+\b")
TEST_REVIEW_ID_RE = re.compile(r"\bT(MF|SG|NH)-\d+\b")
REVIEW_FILE = "code-review.md"
TEST_REVIEW_FILE = "test-review.md"
WORKLIST_FILE = "validate-task.md"


def report_path(cycle, base=DEFAULT_BASE):
    """A validálási riport útvonala: előbb a mappa saját riportja, aztán a régi hely."""
    cycle = Path(cycle)
    own = cycle / "test-report" / base / "validation-report.md"
    legacy = cycle / "test-report" / "validation-report.md"
    if own.exists() or base != DEFAULT_BASE or not legacy.exists():
        return own
    return legacy


def counter_path(cycle, base=DEFAULT_BASE):
    return Path(cycle) / "test-report" / base / "failure-counter.json"


def round_dir(cycle, n, base=DEFAULT_BASE):
    return Path(cycle) / "test-report" / base / f"round-{int(n):02d}"


def review_path(cycle, n, base=DEFAULT_BASE):
    return round_dir(cycle, n, base) / REVIEW_FILE


def test_review_path(cycle, n, base=DEFAULT_BASE):
    return round_dir(cycle, n, base) / TEST_REVIEW_FILE


def worklist_path(cycle, n, base=DEFAULT_BASE):
    return round_dir(cycle, n, base) / WORKLIST_FILE


def base_of_report(path):
    """A riport mappája (`validate` / `pr-validate`) a riport útvonalából; a régi,
    a `test-report/` gyökerében álló riportnál `validate`."""
    path = Path(path)
    return path.parent.name if path.parent.name != "test-report" else DEFAULT_BASE


def _words(*values):
    return [v for v in dict.fromkeys(values) if v]


def full_words():
    # a régebbi riportok szavai is (mindkét nyelven)
    return _words(st("round_type_full"), "teljes kör", "full round", "TELJES", "FULL")


def light_words():
    return _words(st("round_type_light"), "gyors kör", "quick round", "KÖNNYŰ", "LIGHT")


def support_words():
    # a segédkód-kör: termék-változás nélküli ciklusban csak a gyors tesztek — PASS-képes
    return _words(st("round_type_support"), "segédkód-kör", "support-code round", "SUPPORT")


def interrupted_words():
    return [w.lower() for w in _words(st("round_interrupted"), "megszakadt", "interrupted")]


def round_header_re():
    return re.compile(r"^## " + re.escape(sec("round")) + r" (\d+) — (.*)$", re.MULTILINE)


def rounds(text):
    """A riport kör-blokkjai sorrendben: [{num, type, result, header, block}, ...].

    A `type` normalizált: `full` / `light` / `support` / None; a `result` a fejléc utolsó
    mezője, kisbetűvel (`pass`, `fail`, `folyamatban`, `megszakadt`, …)."""
    if not text:
        return []
    matches = list(round_header_re().finditer(text))
    fulls = [w.lower() for w in full_words()]
    lights = [w.lower() for w in light_words()]
    supports = [w.lower() for w in support_words()]
    out = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        block = text[m.start():end]
        # a blokk a következő `## ` szintű fejlécig tart (pl. az Összegzés előtt)
        nxt = re.search(r"^## (?!#)", block[3:], re.MULTILINE)
        if nxt:
            block = block[:nxt.start() + 3]
        parts = [p.strip() for p in m.group(2).split(" — ")]
        rtype = None
        for p in parts:
            if p.lower() in fulls:
                rtype = "full"
            elif p.lower() in lights:
                rtype = "light"
            elif p.lower() in supports:
                rtype = "support"
        out.append({"num": int(m.group(1)), "type": rtype,
                    "result": parts[-1].lower() if parts else "",
                    "header": m.group(0), "block": block,
                    "start": m.start(), "end": m.start() + len(block)})
    return out


def is_open_round(r):
    return r["result"] == st("in_progress").lower()


def is_interrupted(r):
    """Megszakadt kör: a fejléc eredménye `megszakadt`, vagy (régi riportban) a
    blokkban egy `**Megszakadt**` / `Interrupted` sor áll."""
    if r["result"] in interrupted_words():
        return True
    low = r["block"].lower()
    return any(f"**{w}**" in low for w in interrupted_words())


def closed_rounds(text):
    """A lezárt (nem nyitott, nem megszakadt) körök."""
    return [r for r in rounds(text) if not is_open_round(r) and not is_interrupted(r)]


def _section(block, title):
    m = re.search(r"^###\s+" + re.escape(title) + r"\s*$", block, re.MULTILINE)
    if not m:
        return None
    tail = block[m.end():]
    nxt = re.search(r"^#{2,3}\s", tail, re.MULTILINE)
    return tail[:nxt.start()] if nxt else tail


def _cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def findings(block):
    """A kör „Megállapítások" táblájának sorai: [{id, severity, what, fate}, ...]."""
    body = _section(block, sec("round_findings"))
    if body is None:
        return []
    rows = []
    for line in body.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = _cells(line)
        if len(cells) < 4 or set(cells[0]) <= set("-: ") or cells[0] == fld("f_an_id"):
            continue
        rows.append({"id": cells[0].strip("`"), "severity": cells[1],
                     "what": cells[2], "fate": cells[3]})
    return rows


def steps(block):
    """A kör lépés-táblájának sorai: [{num, time, name, ran, result}, ...] — az új
    (`Teszt lépések`) és a régi (`Lépések (végrehajtási sorrendben)`) címmel is."""
    body = _section(block, sec("round_steps"))
    if body is None:
        body = _section(block, sec("steps_execution_order"))
    if body is None:
        return []
    rows = []
    for line in body.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = _cells(line)
        if len(cells) < 5 or set(cells[0]) <= set("-: ") or cells[0] == "#":
            continue
        rows.append({"num": cells[0], "time": cells[1], "name": cells[2],
                     "ran": cells[3], "result": cells[4]})
    return rows


def failed_steps(block):
    """A bukott lépések neve: az eredmény-cella `✗`-gel kezdődik."""
    return [r["name"] for r in steps(block) if r["result"].lstrip().startswith("✗")]


def spec_conflict_re():
    """A spec-ütközés jelölése (`[spec-ütközés: DoD-NN]`) — mindkét nyelv szavával."""
    words = _words(st("spec_conflict_marker"), "spec-ütközés", "spec-conflict")
    return re.compile(r"\[\s*(?:" + "|".join(re.escape(w) for w in words) + r")\s*:\s*([^\]]+)\]",
                      re.IGNORECASE)


def marked_open_must_fix(block, review_text=None, test_review_text=None):
    """A kör nyitott `Must fix` tételei, amelyeket a review / a tesztek átnézése (vagy a
    kör táblájának mondata) spec-ütközéssel jelölt: [(azonosító, a jelölés tárgya)]."""
    rx = spec_conflict_re()
    marks = {}
    for text in (review_text, test_review_text):
        for line in (text or "").splitlines():
            m = re.match(r"^\s*-\s*\*\*((?:T)?MF-\d+)\*\*", line)
            c = rx.search(line)
            if m and c:
                marks[m.group(1)] = c.group(1).strip()
    out = []
    for row in findings(block):
        if not (is_must_fix(row) and is_open(row)):
            continue
        c = rx.search(row["what"])
        if c:
            out.append((row["id"], c.group(1).strip()))
        elif row["id"] in marks:
            out.append((row["id"], marks[row["id"]]))
    return out


def fixed_rows(block):
    """A kör „Javított tételek” táblájának sorai: [{id, what, files}, ...]."""
    body = _section(block, sec("round_fixed_items"))
    if body is None:
        return []
    rows = []
    for line in body.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = _cells(line)
        if len(cells) < 3 or set(cells[0]) <= set("-: ") or cells[0] == fld("f_fixed_item"):
            continue
        rows.append({"id": cells[0].strip("`"), "what": cells[1],
                     "files": [f.strip().strip("`") for f in cells[2].split(",") if f.strip()]})
    return rows


def has_fixed_section(block):
    return _section(block, sec("round_fixed_items")) is not None


def verdict_text(block):
    """A kör „A kör döntése” szakaszának szövege (a magyarázó dőlt sor nélkül)."""
    body = _section(block, sec("round_verdict")) or ""
    return "\n".join(l for l in body.splitlines()
                     if l.strip() and not (l.strip().startswith("_") and l.strip().endswith("_")))


def gates_verdict_re():
    """A javítás utáni kapuk ítéletének mintája a döntésben (a `vr_gates_after_fix`
    szövegéből, a két érték zárt halmazával)."""
    tpl = re.escape(ui("vr_gates_after_fix"))
    tpl = tpl.replace(re.escape("{ws}"), r"(CLEAN|OUTSIDE)").replace(re.escape("{cg}"),
                                                                      r"(CLEAN|REVIEW|SUSPECT)")
    return re.compile(tpl)


def is_must_fix(row):
    return row["severity"].strip().lower() in (st("must_fix").lower(), "must fix")


def open_words():
    """A nyitott tétel állapot-szavai: `új` (a kör találta) és `nyitva` (korábbi körből
    átjött, most is bukik) — mindkét nyelven. Az `új` is nyitott: különben egy friss
    `Must fix` mellett az RV1 hamisan átengedné a PASS-t."""
    return [w.lower() for w in _words(st("finding_new"), st("finding_open"),
                                      "új", "nyitva", "new", "open")]


def is_open(row):
    """Nyitott-e a tétel: az `Állapot` (régi riportban a `Mi lett vele`) cella az
    `új` vagy a `nyitva` szóval kezdődik."""
    fate = row["fate"].strip().lower()
    return any(fate == w or fate.startswith(w + " ") or fate.startswith(w + "—")
               or fate.startswith(w + " —") for w in open_words())


def open_must_fix(block):
    return [r["id"] for r in findings(block) if is_must_fix(r) and is_open(r)]


# ── a kör review-ja ─────────────────────────────────────────────────────────

def review_state(text):
    """A review fejlécének állapota (kisbetűvel), vagy None.

    Az új fejléc a `Review állapota:` mező; a régi `Státusz:` mezőt is olvassa."""
    for line in (text or "").splitlines()[:30]:
        clean = line.strip().replace("**", "").replace("`", "").strip()
        for key in _words(fld("f_review_state"), fld("f_status")):
            if re.match(r"^" + re.escape(key) + r"\s*:", clean, re.IGNORECASE):
                return clean.split(":", 1)[1].strip().lower()
    return None


def review_unfinished(text):
    state = review_state(text)
    if state is None:
        return False
    head = state.split("|")[0].strip()
    return head in _words(st("review_running").lower(), st("in_progress").lower())


def review_section_ids(text, label, pattern=None):
    """Egy címke-szakasz (`## Must fix` / `## Suggested` / `## Nice to have`) azonosítói."""
    m = re.search(r"^##\s+" + re.escape(label) + r"\s*$", text or "", re.MULTILINE | re.IGNORECASE)
    if not m:
        return []
    tail = text[m.end():]
    nxt = re.search(r"^##\s", tail, re.MULTILINE)
    body = tail[:nxt.start()] if nxt else tail
    return list(dict.fromkeys(x.group(0) for x in (pattern or REVIEW_ID_RE).finditer(body)))


def review_must_fix_ids(text):
    """A review `Must fix` szakaszának azonosítói; régi alakú (pipás) riportnál a
    nyitott `- [ ] **MF-NN**` sorok."""
    ids = review_section_ids(text, st("must_fix"))
    if ids:
        return ids
    legacy = re.findall(r"^\s*- \[ \].*?(MF-\d+)", text or "", re.MULTILINE)
    return list(dict.fromkeys(legacy))


def test_review_must_fix_ids(text):
    """A tesztek átnézésének `Must fix` szakasza: `TMF-NN` azonosítók."""
    return review_section_ids(text, st("must_fix"), TEST_REVIEW_ID_RE)


_ITEM_MF_RE = re.compile(r"^\s*-\s*(?:\[[ xX]\]\s*)?\*\*(MF-\d+)\*\*", re.MULTILINE)


def _section_body(text, label):
    m = re.search(r"^##\s+" + re.escape(label) + r"\s*$", text or "", re.MULTILINE | re.IGNORECASE)
    if not m:
        return None
    tail = text[m.end():]
    nxt = re.search(r"^##\s", tail, re.MULTILINE)
    return tail[:nxt.start()] if nxt else tail


def review_all_mf_ids(text):
    """A review `MF-NN` TÉTELEI: a `Must fix` szakasz és az „Az előző kör tételei”
    szakasz tételsorai (`- **MF-NN** …`). A szabad szöveg (összefoglaló, indoklás)
    egy azonosító-említése nem tétel — különben egy „a korábbi MF-01..05 regresszióját
    nem találtam” mondat eltűnt tételnek látszana. Régi alakú (szakasz nélküli)
    review-nál a `review_must_fix_ids` olvasása."""
    found, any_section = [], False
    for label in (st("must_fix"), sec("review_prev_items")):
        body = _section_body(text, label)
        if body is None:
            continue
        any_section = True
        found += _ITEM_MF_RE.findall(body)
    if not any_section:
        return review_must_fix_ids(text)
    return list(dict.fromkeys(found))


# ── a bukás-számláló ────────────────────────────────────────────────────────

def load_counter(path):
    """A `failure-counter.json` futásai: [{run, timestamp, result, failed_items, details}]."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return []
    return data.get("runs", []) if isinstance(data, dict) else []


def consecutive_failures(runs, item):
    count = 0
    for run in reversed(runs):
        if run.get("result") == "FAIL" and item in run.get("failed_items", []):
            count += 1
        else:
            break
    return count
