#!/usr/bin/env python3
"""A Sonar-plugin `teardown` hookja — a validálás végén (a PASS és a megállás ágán is).

`local` módban leállítja a keret konténerét, ha EZ a futás indította (a `.git/` alatti jelölő
szerint); más konténerhez nem nyúl. Mindig `0`."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sonar_common as sc  # noqa: E402  — a keret moduljait is ő teszi elérhetővé
from lang_keys import fld, ui  # noqa: E402


def main():
    ctx = sc.hook_context()
    mode, _err = sc.read_mode(ctx["conv"])
    if mode == "local":
        sc.stop_local_server(ctx["conv"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
