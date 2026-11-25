#!/usr/bin/env python3
"""A Sonar-plugin `setup` hookja — az alap-scan (csak `local` módban).

A stdin-en a futtatandó parancs (a `command` hook kimenete). Ha a ciklus kulcsa még nincs a keret
szerverén, egy alap-scan fut a ciklus kiinduló állapotán (a fő ággal közös pont, önálló helyi
klónban) — enélkül a ciklus korábbi commitjai „régi kódnak” számítanának. A konténert a `check`
hook már elindította. Az alap-scan bukása `4` (környezeti hiba)."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sonar_common as sc  # noqa: E402  — a keret moduljait is ő teszi elérhetővé
from lang_keys import fld, ui  # noqa: E402


import re  # noqa: E402


def main():
    ctx = sc.hook_context()
    conv, ci, cycle = ctx["conv"], ctx["ci"], ctx["cycle"]
    cmd = sys.stdin.read().strip()
    mode, _field, err = sc.effective_mode(conv, ci=ci)
    if err or mode != "local":
        return 0
    st = sc.settings(conv, "local")
    km = re.search(r"sonar\.projectKey=(\S+)", cmd)
    key = km.group(1).strip("'\"") if km else sc.project_key_for(st["key"], cycle)
    try:
        known = sc.project_exists(st["url"], key)
    except Exception:
        known = True
    if known:
        return 0
    timeout = int(os.environ.get("AS_TIMEOUT") or 1800)
    ok, msg = sc.base_scan(cmd, Path.cwd(), log=print, timeout=timeout)
    if not ok:
        print(ui("stc_d_base_scan", msg=msg), file=sys.stderr)
        return 4
    print(f"· {msg}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
