#!/usr/bin/env python3
"""A Sonar-plugin `forget-cycle` hookja — egy ciklus azonosítójának visszavonásakor (a ciklus
lezárása, az átszámozás).

Effektív `local` módban a ciklus kulcsa (`<projekt-kulcs>-<AS_CYCLE>`) törlődik a keret
szerveréről; ha a konténer nem fut, egy sor. Hibatűrő: a hibája a lezárást nem akasztja meg."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sonar_common as sc  # noqa: E402  — a keret moduljait is ő teszi elérhetővé
from lang_keys import fld, ui  # noqa: E402


def main():
    ctx = sc.hook_context()
    try:
        # az `AS_CYCLE` már a ciklus tokenje (`cycle-NN`, az előrevett ciklusé `cycle-NN-priority`)
        sc.delete_cycle_key(ctx["conv"], ctx["cycle"])
    except (SystemExit, Exception) as exc:  # noqa: BLE001 — a lezárást nem akasztja meg
        print(ui("rcl_sonar_key_kept", exc=exc), file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
