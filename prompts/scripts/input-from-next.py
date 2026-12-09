#!/usr/bin/env python3
"""The one writer of the sent-back items (`spec-input-from-next.md`, `plan-input-from-next.md`).

A later planning phase sends a gap back to an earlier one only through this script: the model does not
write the items itself. Every `add` is one batch — all the gaps the sender found, in one call — and each
item gets a machine line (`<!-- nx: <sender>→<target> batch=<n> -->`). The limit is counted from these
lines, not by the model: per sender → target pair at most two batches (the first, and one more after the
target phase's fix), and a new batch only once every item of the previous one is closed. In a training
installation there is no sending back: every `add` is refused — the phase decides itself.

Usage:
  input-from-next.py add    --cycle <folder> --from <03a|03b|04> --to <02|03a|03b> --items-file <json> [--date YYYY-MM-DD]
  input-from-next.py close  --cycle <folder> --id <Nnn> --note <text> [--rejected]
  input-from-next.py check  --cycle <folder>
  input-from-next.py status --cycle <folder>

The items file: a JSON list, one object per gap:
  [{"missing": ["…", "…"], "refs": ["DoD-07", "TS-12"], "waits": "…"}]

Exit code: 0 = done; 1 = refused (the limit, an open previous batch, training mode, a problem found by
`check`); 2 = usage error.
"""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from lang_keys import ui, force_utf8_output  # noqa: E402
import cycle_ids  # noqa: E402
import doc_parsers as dp  # noqa: E402
import training_banner  # noqa: E402

MAX_BATCHES = 2
PAIRS = (("03a", "02"), ("03b", "02"), ("03b", "03a"), ("04", "03a"), ("04", "03b"))


def target_file(target):
    return dp.SEND_BACK_FILES[0][0] if target == "02" else dp.SEND_BACK_FILES[1][0]


def _pair(src, tgt):
    return f"{src}→{tgt}"


def _cycle_title(cycle):
    parts = cycle_ids.split(Path(cycle).name)
    if parts:
        return ui("nx_file_title", num=cycle_ids.fmt(parts["id"]), slug=parts["slug"])
    return ui("nx_file_title", num="?", slug=Path(cycle).name)


def problems(cycle):
    """The `check` findings: [(item or None, message key, format)] — an item without a machine line, and a
    pair over the limit."""
    out = []
    items = dp.send_back_items(cycle)
    for it in items:
        if it["status"] == "open" and it["batch"] is None:
            out.append((it, "manual"))
    counts = {}
    for it in items:
        if it["batch"] is not None:
            counts.setdefault(it["pair"], set()).add(it["batch"])
    for pair, batches in sorted(counts.items()):
        if len(batches) > MAX_BATCHES:
            out.append(({"pair": pair, "batches": len(batches)}, "over"))
    return out


def _load_items(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise ValueError(str(e))
    if not isinstance(data, list) or not data:
        raise ValueError(ui("nx_items_shape"))
    out = []
    for i, row in enumerate(data, 1):
        if not isinstance(row, dict):
            raise ValueError(ui("nx_items_row", n=i))
        missing = row.get("missing")
        if isinstance(missing, str):
            missing = [missing]
        if not missing or not all(isinstance(m, str) and m.strip() for m in missing):
            raise ValueError(ui("nx_items_missing", n=i))
        refs = row.get("refs") or []
        waits = row.get("waits")
        if not isinstance(refs, list) or not isinstance(waits, str) or not waits.strip():
            raise ValueError(ui("nx_items_waits", n=i))
        out.append({"missing": [m.strip() for m in missing], "refs": [str(r) for r in refs],
                    "waits": waits.strip()})
    return out


def cmd_add(args):
    if training_banner.training_mode(HERE):
        print(ui("nx_training"), file=sys.stderr)
        return 1
    src, tgt = args.src, args.to
    if (src, tgt) not in PAIRS:
        print(ui("nx_bad_pair", pair=_pair(src, tgt), valid=", ".join(_pair(*p) for p in PAIRS)), file=sys.stderr)
        return 2
    try:
        rows = _load_items(args.items_file)
    except ValueError as e:
        print(ui("nx_items_bad", why=str(e)), file=sys.stderr)
        return 2
    cycle = Path(args.cycle)
    if not cycle.is_dir():
        print(ui("nx_no_cycle", cycle=args.cycle), file=sys.stderr)
        return 2
    pair = _pair(src, tgt)
    items = dp.send_back_items(cycle)
    mine = [it for it in items if it["pair"] == pair and it["batch"] is not None]
    batches = sorted({it["batch"] for it in mine})
    if len(batches) >= MAX_BATCHES:
        print(ui("nx_limit", pair=pair, max=MAX_BATCHES), file=sys.stderr)
        return 1
    if batches:
        still = [it["id"] for it in mine if it["batch"] == batches[-1] and it["status"] == "open"]
        if still:
            print(ui("nx_prev_open", pair=pair, ids=", ".join(still),
                     cmd=dp.send_back_command(tgt, cycle)), file=sys.stderr)
            return 1
    batch = (batches[-1] if batches else 0) + 1
    path = cycle / target_file(tgt)
    text = path.read_text(encoding="utf-8") if path.is_file() else f"# {_cycle_title(cycle)}\n"
    used = [int(n) for n in re.findall(r"^- \[[ xX]\] N(\d+)\b", text, re.M)]
    nxt = max(used, default=0) + 1
    date = args.date or datetime.date.today().isoformat()
    lines, ids = [], []
    for row in rows:
        nid = f"N{nxt:02d}"
        nxt += 1
        ids.append(nid)
        lines.append("- [ ] " + ui("nx_item_head", id=nid, src=src, src_name=ui(f"nx_phase_{src}"), date=date, tgt=tgt))
        lines.append(f"  - **{ui('nx_missing')}:**")
        lines += [f"    - {m}" for m in row["missing"]]
        if row["refs"]:
            lines.append(f"  - **{ui('nx_refs')}:** " + ", ".join(f"`{r.strip('`')}`" for r in row["refs"]))
        lines.append(f"  - **{ui('nx_waits')}:** {row['waits']}")
        lines.append(f"  <!-- nx: {pair} batch={batch} -->")
    if not text.endswith("\n"):
        text += "\n"
    if not text.endswith("\n\n"):
        text += "\n"
    path.write_text(text + "\n".join(lines) + "\n", encoding="utf-8")
    print(ui("nx_added", n=len(ids), ids=", ".join(ids), file=path.name, batch=batch, max=MAX_BATCHES, pair=pair))
    print(ui("nx_next", cmd=dp.send_back_command(tgt, cycle)))
    return 0


def cmd_close(args):
    cycle = Path(args.cycle)
    for name, _ in dp.SEND_BACK_FILES:
        path = cycle / name
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        m = re.search(rf"^- \[ \] ({re.escape(args.id)})\b(.*)$", text, re.M)
        if not m:
            continue
        mark = ui("nx_rejected" if args.rejected else "nx_incorporated")
        line = f"- [x] {m.group(1)}{m.group(2).rstrip()} → {mark}: {args.note.strip()}"
        path.write_text(text[:m.start()] + line + text[m.end():], encoding="utf-8")
        print(ui("nx_closed", id=args.id, file=name, mark=mark))
        return 0
    print(ui("nx_close_missing", id=args.id), file=sys.stderr)
    return 1


def problem_text(cycle, prob):
    obj, kind = prob
    if kind == "manual":
        return ui("nx_manual", file=obj["file"], id=obj["id"])
    return ui("nx_over", pair=obj["pair"], n=obj["batches"], max=MAX_BATCHES)


def cmd_check(args):
    found = problems(Path(args.cycle))
    for p in found:
        print("✗ " + problem_text(args.cycle, p))
    if not found:
        print(ui("nx_check_ok"))
    return 1 if found else 0


def cmd_status(args):
    items = dp.send_back_items(Path(args.cycle))
    if not items:
        print(ui("nx_status_none"))
        return 0
    pairs = {}
    for it in items:
        pairs.setdefault(it["pair"], []).append(it)
    for pair, rows in pairs.items():
        batches = {it["batch"] for it in rows if it["batch"] is not None}
        open_ids = [it["id"] for it in rows if it["status"] == "open"]
        print(ui("nx_status_row", pair=pair, batches=len(batches), max=MAX_BATCHES,
                 open=", ".join(open_ids) or "—"))
    return 0


def main(argv=None):
    force_utf8_output()
    ap = argparse.ArgumentParser(description=ui("nx_h_desc"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("--cycle", required=True)
    a.add_argument("--from", dest="src", required=True)
    a.add_argument("--to", required=True)
    a.add_argument("--items-file", required=True)
    a.add_argument("--date", default="")
    c = sub.add_parser("close")
    c.add_argument("--cycle", required=True)
    c.add_argument("--id", required=True)
    c.add_argument("--note", required=True)
    c.add_argument("--rejected", action="store_true")
    for name in ("check", "status"):
        s = sub.add_parser(name)
        s.add_argument("--cycle", required=True)
    args = ap.parse_args(argv)
    return {"add": cmd_add, "close": cmd_close, "check": cmd_check, "status": cmd_status}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
