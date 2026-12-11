#!/usr/bin/env python3
"""A gyakorló validálás elfogadása a körkorlát után — csak gyakorló telepítésben (`--training-mode`).

A gyakorló validálás legfeljebb két kört fut egy javítással. Ha a második kör után is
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
  training-accept.py <ciklus> [--folder validate] --stopped --failure <failed-validation-NN.md>
                     [--item <azonosító> …] --reason "<egy mondat>" --timestamp "YYYY-MM-DD HH:MM"
                     # a megállt validálás lezárása a Felhasználó igenje után (a rekordban `stopped: true`;
                     # kör nélkül is — ha a megállás az első kör előtt történt)
  training-accept.py <ciklus> [--folder validate] --show      # a rekord, ha van

Kilépő kód: 0 = a rekord kész (vagy `--show`); 1 = nincs lezárt kör (a `--stopped` nélkül); 2 = nem
gyakorló telepítés, vagy használati hiba (a `--stopped` mellett hiányzó hibaleírás).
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
    """The record, if it holds (training installation, the last closed round) — the common
    reader, `training_banner.training_accepted`."""
    return training_banner.training_accepted(cycle, folder, here)


def main(argv=None):
    ap = argparse.ArgumentParser(description=ui("ta_h_desc"))
    ap.add_argument("cycle_dir")
    ap.add_argument("--folder", default=rr.DEFAULT_BASE)
    ap.add_argument("--item", action="append", default=[])
    ap.add_argument("--reason", default="")
    ap.add_argument("--timestamp", default="")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--stopped", action="store_true")
    ap.add_argument("--failure", default="")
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
    record = {"round": num, "items": args.item, "reason": args.reason, "timestamp": args.timestamp}
    if args.stopped:
        # the stopped validation, closed with the User's yes: the failure description stays (open), the record
        # names it; a stop before the first round has no closed round (`round: null` — the reader matches it)
        failure = Path(args.failure) if args.failure else None
        if failure is None or not failure.is_file():
            print(ui("ta_need_failure", v1=args.failure or "—"), file=sys.stderr)
            return 2
        record.update({"stopped": True, "failure": failure.name})
    elif args.failure:
        print(ui("ta_failure_without_stopped"), file=sys.stderr)
        return 2
    elif num is None:
        print(ui("ta_no_round", folder=args.folder), file=sys.stderr)
        return 1
    out = record_path(args.cycle_dir, args.folder)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if args.stopped:
        print(ui("ta_written_stopped", path=out.as_posix(), failure=record["failure"],
                 round=num if num is not None else "—"))
    else:
        print(ui("ta_written", path=out.as_posix(), round=num, n=len(args.item)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
