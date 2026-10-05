#!/usr/bin/env python3
"""A ciklus lezárása a `specs/roadmap.md`-ben: a ciklus címsora mögé `✅` kerül.

A `09b` a merge-kapu zöld eredménye UTÁN, a beolvasztás ELŐTT hívja, hogy a lezárás
a PR része legyen (és a `main`-en is ott legyen). Idempotens: a már lezárt
címsort nem írja át.

  exit 0 — a címsor lezárva (most, vagy már korábban)
  exit 1 — a roadmapban nincs a ciklushoz tartozó címsor (a hívó jelzi, nem találgat)
  exit 2 — használati hiba

Használat (a projekt gyökeréből):

    python3 <platform-scripts-mappa>/roadmap-close.py specs/cycle-NN-<cycle-name>
"""

import re
import sys
from pathlib import Path


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    m = re.search(r"cycle-(\d+)", Path(argv[1]).name)
    roadmap = Path("specs/roadmap.md")
    if not m or not roadmap.is_file():
        print("HIBA: nincs ciklusszám a névben vagy nincs specs/roadmap.md", file=sys.stderr)
        return 2
    num = int(m.group(1))
    lines = roadmap.read_text(encoding="utf-8").splitlines(keepends=True)
    pat = re.compile(rf"cycle[-\s]*0*{num}\b", re.IGNORECASE)
    for i, line in enumerate(lines):
        if not line.lstrip().startswith("#") or not pat.search(line):
            continue
        if "✅" in line or re.search(r"\((?:kész|done|lezárva|closed)\)", line, re.IGNORECASE):
            print(f"· a roadmap címsora már lezárt: {line.strip()}")
            return 0
        nl = "\n" if line.endswith("\n") else ""
        lines[i] = line.rstrip("\r\n") + " ✅" + nl
        roadmap.write_text("".join(lines), encoding="utf-8")
        print(f"✓ lezárva: {lines[i].strip()}")
        return 0
    print(f"HIBA: a roadmapban nincs a cycle-{num:02d} címsora", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
