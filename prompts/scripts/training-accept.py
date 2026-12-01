#!/usr/bin/env python3
"""A gyakorló validálás elfogadása a körkorlát után — csak gyakorló telepítésben (`--training-mode`).

A gyakorló validálás rövid javító hurokkal fut (legfeljebb három kör). Ha a harmadik kör után is
maradt bukott tétel, a validálás nem áll meg: a skill ezzel a scripttel rögzíti, hogy a ciklus a
nyitott tételekkel együtt tovább mehet. A rekord a kör-mappa gyökerében áll
(`test-report/<mappa>/training-accept.json`: az utolsó lezárt kör száma, a tételek, az ok, az
időpont), és a `validate-gate-check.py` záró kapuja ebből tudja, hogy a maradék ✗ sorai
figyelmeztetéssé válnak (`⚠ … — gyakorló elfogadás`). A rekord csak arra a körre érvényes,
amelyre íródott: egy újabb kör után a kapu újra szigorú.

Nem gyakorló telepítésben (a platform-mappa `alespec-install.json`-jában nincs
`"training_mode": true`) a script megtagadja a rekordot (`exit 2`) — éles projektben nincs
elfogadás nyitott tétellel.

Használat:
  training-accept.py <ciklus> [--folder validate] --item <azonosító> [--item …]
                     --reason "<egy mondat>" --timestamp "YYYY-MM-DD HH:MM"
  training-accept.py <ciklus> [--folder validate] --show      # a rekord, ha van

Kilépő kód: 0 = a rekord kész (vagy `--show`); 1 = nincs lezárt kör; 2 = nem gyakorló telepítés,
vagy használati hiba.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from lang_keys import ui  # noqa: E402
import round_report as rr  # noqa: E402
import training_banner  # noqa: E402

RECORD = "training-accept.json"


def record_path(cycle, folder):
    return Path(cycle) / "test-report" / folder / RECORD


def last_closed_round(cycle, folder):
    p = rr.report_path(Path(cycle), folder)
    if not p.is_file():
        return None
    closed = rr.closed_rounds(p.read_text(encoding="utf-8"))
    return closed[-1]["num"] if closed else None


def active(cycle, folder, here=HERE):
    """A rekord, ha gyakorló telepítésben az utolsó lezárt körre szól; egyébként None."""
    if not training_banner.training_mode(here):
        return None
    try:
        data = json.loads(record_path(cycle, folder).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or data.get("round") != last_closed_round(cycle, folder):
        return None
    return data


def main(argv=None):
    ap = argparse.ArgumentParser(description=ui("ta_h_desc"))
    ap.add_argument("cycle_dir")
    ap.add_argument("--folder", default=rr.DEFAULT_BASE)
    ap.add_argument("--item", action="append", default=[])
    ap.add_argument("--reason", default="")
    ap.add_argument("--timestamp", default="")
    ap.add_argument("--show", action="store_true")
    args = ap.parse_args(argv)
    if args.show:
        data = active(args.cycle_dir, args.folder)
        print(json.dumps(data, ensure_ascii=False, indent=1) if data else ui("ta_none"))
        return 0
    if not training_banner.training_mode(HERE):
        print(ui("ta_not_training"), file=sys.stderr)
        return 2
    if not args.reason or not args.timestamp:
        print(ui("ta_need_args"), file=sys.stderr)
        return 2
    num = last_closed_round(args.cycle_dir, args.folder)
    if num is None:
        print(ui("ta_no_round", folder=args.folder), file=sys.stderr)
        return 1
    out = record_path(args.cycle_dir, args.folder)
    out.write_text(json.dumps({"round": num, "items": args.item, "reason": args.reason,
                               "timestamp": args.timestamp}, ensure_ascii=False, indent=1) + "\n",
                   encoding="utf-8")
    print(ui("ta_written", path=out.as_posix(), round=num, n=len(args.item)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
