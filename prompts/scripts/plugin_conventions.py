"""The plugin instances' own `conventions.md` lines — the LLD / HLD, the company knowledge base, the Confluence
folder of the generated documents.

**The source is the instance.** Its folder holds `to-conventions.json`:

    {"schema": 1, "lines": {"lld": ["https://…/pages/111/LLD"], "publish": ["https://…/folder/222"]}}

`lines` maps a kind (`lld` · `hld` · `knowledge_base` · `publish`) to its pointers, in order. A plugin never
writes `conventions.md` itself: one writer, `sync`, writes the lines from the instances — called by
`./alespec plugin setup | update | unset`, by the project setup's `render`, and by `./alespec plugin conventions`.
Without `conventions.md` nothing is written: the project setup takes the lines from the instances when it makes the
file. So an instance carries its lines with it (copied over, or set up before the project setup).

A line that differs from the instances' value is a **conflict**: `sync` never overwrites it silently — `prefer`
says which side wins (`instances`: the line is rewritten; `conventions`: the instances' files take the line's
value).
"""
import json
import re
from pathlib import Path

import plugin_loader as pl
from alespec_plugin import _REFERENCE_LINE_RES, reference_pointers
from lang_keys import sec, ui

FILE = "to-conventions.json"
SCHEMA = 1
CONVENTIONS = "conventions.md"
# the kind → the status key of its `conventions.md` label (the same label in both languages as `reference_pointers`)
KINDS = {"lld": "plc_line_lld", "hld": "plc_line_hld", "knowledge_base": "plc_line_knowledge_base",
         "publish": "plc_line_publish"}
_NONE = {"", "-", "—", "none", "nincs", "undecided"}


def clean(value):
    """The pointers of a value (a string — separated by commas or spaces — or a list), without the empty ones."""
    items = re.split(r"[,\s]+", value) if isinstance(value, str) else list(value or [])
    return [str(x).strip().strip("`") for x in items if str(x).strip().strip("`").lower() not in _NONE]


def read(folder):
    """{kind: [pointer, …]} of an instance folder; {} without the file. A malformed file → `ValueError`."""
    path = Path(folder) / FILE
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ValueError(ui("pcv_bad_file", path=path.as_posix(), err=e))
    lines = data.get("lines") if isinstance(data, dict) else None
    if not isinstance(data, dict) or data.get("schema") != SCHEMA or not isinstance(lines, dict) \
            or any(k not in KINDS for k in lines) \
            or any(not isinstance(v, list) or not all(isinstance(x, str) for x in v) for v in lines.values()):
        raise ValueError(ui("pcv_bad_file", path=path.as_posix(),
                            err=f'{{"schema": {SCHEMA}, "lines": {{"<{" | ".join(KINDS)}>": ["…"]}}}}'))
    return {k: clean(v) for k, v in lines.items() if clean(v)}


def write(folder, lines):
    """Write the instance's lines (the empty kinds left out; without any line the file is removed)."""
    path = Path(folder) / FILE
    lines = {k: clean(lines[k]) for k in KINDS if k in lines and clean(lines[k])}
    if not lines:
        if path.is_file():
            path.unlink()
        return
    path.write_text(json.dumps({"schema": SCHEMA, "lines": lines}, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")


def _folders(root):
    base = pl.instances_dir(root)
    return [d for d in sorted(base.iterdir()) if (d / pl.CONFIG_NAME).is_file()] if base.is_dir() else []


def collect(root):
    """({kind: [pointer, …]}, {kind: [instance, …]}, [problem, …]) over every instance of the project. Two
    instances with different values for one kind is a problem (the first one's value is kept)."""
    want, owners, problems = {}, {}, []
    for d in _folders(root):
        try:
            lines = read(d)
        except ValueError as e:
            problems.append(str(e))
            continue
        for kind, value in lines.items():
            if kind in want and want[kind] != value:
                problems.append(ui("pcv_instances_differ", label=ui(KINDS[kind]),
                                   a=", ".join(owners[kind]), b=d.name))
                continue
            want[kind] = value
            owners.setdefault(kind, []).append(d.name)
    return want, owners, problems


def state(root):
    """[{kind, label, want, have, owners, status}] — `status`: `same` · `missing` (no line, or no pointer in it) ·
    `differs`; None without `conventions.md`."""
    path = Path(root) / CONVENTIONS
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8")
    want, owners, _ = collect(root)
    out = []
    for kind in KINDS:
        if kind not in want:
            continue
        have = reference_pointers(text, kind)
        status = "same" if have == want[kind] else "missing" if not have else "differs"
        out.append({"kind": kind, "label": ui(KINDS[kind]), "want": want[kind], "have": have,
                    "owners": owners[kind], "status": status})
    return out


def _block(kind, value):
    label = ui(KINDS[kind])
    if len(value) == 1:
        return [f"- **{label}:** {value[0]}"]
    return [f"- **{label}:**"] + [f"  - {x}" for x in value]


def _line_span(rows, kind):
    """(start, end) of the kind's line with the list under it, or None."""
    rx = _REFERENCE_LINE_RES[kind]
    at = next((i for i, r in enumerate(rows) if rx.match(r)), None)
    if at is None:
        return None
    indent = len(re.match(r"[ \t]*", rows[at]).group(0))
    end = at + 1
    while end < len(rows) and rows[end].strip() and len(re.match(r"[ \t]*", rows[end]).group(0)) > indent \
            and re.match(r"^[ \t]*[-*][ \t]", rows[end]):
        end += 1
    return at, end


def write_lines(text, lines):
    """`conventions.md` text with the kinds' lines written: the existing line replaced (with the list under it), a
    new one added at the end of the references section (the section made at the end if it is missing)."""
    rows = text.split("\n")
    head = f"## {sec('cv_references')}"
    for kind in KINDS:
        if kind not in lines:
            continue
        block = _block(kind, lines[kind])
        span = _line_span(rows, kind)
        if span:
            rows[span[0]:span[1]] = block
            continue
        start = next((i for i, r in enumerate(rows) if r.strip() == head), None)
        if start is None:
            while rows and not rows[-1].strip():
                rows.pop()
            rows += ["", head, ""] + block + [""]
            continue
        end = next((i for i in range(start + 1, len(rows)) if rows[i].startswith("## ")), len(rows))
        last = end
        while last > start + 1 and not rows[last - 1].strip():
            last -= 1
        rows[last:last] = block
    return "\n".join(rows)


def sync(root, prefer=None, kinds=None):
    """Write the instances' lines into `conventions.md`. Returns (changed labels, conflicts) — a conflict is a
    `state` item with `differs` that `prefer` did not decide. Without `conventions.md`: ([], [])."""
    root = Path(root)
    items = state(root)
    if items is None:
        return [], []
    path = root / CONVENTIONS
    write_now, changed, conflicts = {}, [], []
    for it in items:
        if (kinds is not None and it["kind"] not in kinds) or it["status"] == "same":
            continue
        if it["status"] == "missing" or prefer == "instances":
            write_now[it["kind"]] = it["want"]
            changed.append(it["label"])
        elif prefer == "conventions":
            for name in it["owners"]:
                folder = pl.instances_dir(root) / name
                lines = read(folder)
                lines[it["kind"]] = it["have"]
                write(folder, lines)
            changed.append(ui("pcv_taken_back", label=it["label"], names=", ".join(it["owners"])))
        else:
            conflicts.append(it)
    if write_now:
        path.write_text(write_lines(path.read_text(encoding="utf-8"), write_now), encoding="utf-8")
    return changed, conflicts


def drop(root, removed):
    """After instances are taken off: the lines of `removed` ({kind: [pointer, …]}) that no instance gives any
    more, and that still hold exactly that value, are emptied in `conventions.md` (`—`: the template's line stays,
    the pointer is gone). Returns the labels."""
    path = Path(root) / CONVENTIONS
    if not path.is_file() or not removed:
        return []
    want, _, _ = collect(root)
    text = path.read_text(encoding="utf-8")
    rows = text.split("\n")
    gone = []
    for kind, value in removed.items():
        if kind in want or reference_pointers("\n".join(rows), kind) != value:
            continue
        span = _line_span(rows, kind)
        if span:
            rows[span[0]:span[1]] = [f"- **{ui(KINDS[kind])}:** —"]
            gone.append(ui(KINDS[kind]))
    if gone:
        path.write_text("\n".join(rows), encoding="utf-8")
    return gone


def conflict_lines(conflicts, entry):
    """The message lines of the conflicts, with the two commands that decide them."""
    out = []
    for it in conflicts:
        out.append(ui("pcv_conflict", label=it["label"], have=", ".join(it["have"]), want=", ".join(it["want"]),
                      names=", ".join(it["owners"])))
    if conflicts:
        out.append(ui("pcv_conflict_fix", entry=entry))
    return out
