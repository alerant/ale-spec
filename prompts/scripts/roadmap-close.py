#!/usr/bin/env python3
"""A ciklus lezárása a `specs/roadmap.md`-ben: a ciklus címsora mögé `✅` kerül.

A `09b` a merge-kapu zöld eredménye UTÁN, a beolvasztás ELŐTT hívja, hogy a lezárás
a PR része legyen (és a `main`-en is ott legyen). Idempotens: a már lezárt
címsort nem írja át. A lezárás után a bekötött pluginok ciklus-adatai is törlődnek
(`static-checks.py --forget-cycle <ciklus>` — a pluginok `forget-cycle` hookja; a Sonar-plugin
effektív `local` módban a ciklus kulcsát törli a keret szerveréről). Hibatűrő: a hibája
egy sor, a lezárást nem akasztja meg.

  exit 0 — a címsor lezárva (most, vagy már korábban)
  exit 1 — a roadmapban nincs a ciklushoz tartozó címsor (a hívó jelzi, nem találgat)
  exit 2 — használati hiba

Használat (a projekt gyökeréből):

    python3 <platform-scripts-mappa>/roadmap-close.py specs/cycle-NN-<cycle-name>
"""

import re
import subprocess
import sys
from pathlib import Path
from lang_keys import ui, doc  # noqa: E402


def forget_cycle(name, cwd=None):
    """A bekötött pluginok ciklus-adatainak törlése (`static-checks.py --forget-cycle`; a
    ciklus a mappanévből — az előrevett ciklusé `cycle-NN-priority`). Best-effort: a kimenet
    sorai a hívónak, a hiba egy sor."""
    script = Path(__file__).resolve().parent / "static-checks.py"
    if not script.is_file() or not Path(cwd or ".", "conventions.md").is_file():
        return []
    try:
        r = subprocess.run([sys.executable, str(script), "--forget-cycle", name], cwd=cwd,
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
        return [ln for ln in ((r.stdout or "") + (r.stderr or "")).splitlines() if ln.strip()]
    except (OSError, subprocess.SubprocessError) as exc:   # a lezárást nem akasztja meg
        return [ui("rcl_forget_failed", exc=exc)]


def main(argv):
    if len(argv) != 2:
        print(doc(__doc__, "rcl_doc"), file=sys.stderr)
        return 2
    from cycle_ids import heading_matches, parse
    cid = parse(Path(argv[1]).name)
    roadmap = Path("specs/roadmap.md")
    if not cid or not roadmap.is_file():
        print(ui("rcl_no_number"), file=sys.stderr)
        return 2
    num = cid
    lines = roadmap.read_text(encoding="utf-8").splitlines(keepends=True)
    for i, line in enumerate(lines):
        # a pontos azonosító (`cycle_ids`): a `12` címsora nem a `12.1`-é, és fordítva
        if not line.lstrip().startswith("#") or not heading_matches(line.strip(), cid):
            continue
        if "✅" in line or re.search(r"\((?:kész|done|lezárva|closed)\)", line, re.IGNORECASE):
            print(ui("rcl_already_closed", v1=line.strip()))
            return 0
        nl = "\n" if line.endswith("\n") else ""
        lines[i] = line.rstrip("\r\n") + " ✅" + nl
        roadmap.write_text("".join(lines), encoding="utf-8")
        print(ui("rcl_closed", v1=lines[i].strip()))
        for line in forget_cycle(Path(argv[1]).name):
            print(line)
        return 0
    print(ui("rcl_no_heading", num=num), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
