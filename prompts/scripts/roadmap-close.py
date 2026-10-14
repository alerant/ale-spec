#!/usr/bin/env python3
"""A ciklus lezárása a `specs/roadmap.md`-ben: a ciklus címsora mögé `✅` kerül.

A `09b` a merge-kapu zöld eredménye UTÁN, a beolvasztás ELŐTT hívja, hogy a lezárás
a PR része legyen (és a `main`-en is ott legyen). Idempotens: a már lezárt
címsort nem írja át. Ha a futás effektív Sonar-módja `local` (a keret konténere —
`sonar_common.effective_mode`: a központi CI-ben a `Sonar mode in CI`, máshol a
`Sonar mode in cycle`), a lezárás a ciklus Sonar-kulcsát is törli a keret szerveréről
(`sonar_common.delete_cycle_key`; ha a konténer nem fut, egy sor — a lezárást nem
akasztja meg).

  exit 0 — a címsor lezárva (most, vagy már korábban)
  exit 1 — a roadmapban nincs a ciklushoz tartozó címsor (a hívó jelzi, nem találgat)
  exit 2 — használati hiba

Használat (a projekt gyökeréből):

    python3 <platform-scripts-mappa>/roadmap-close.py specs/cycle-NN-<cycle-name>
"""

import re
import sys
from pathlib import Path
from lang_keys import ui, doc  # noqa: E402


def _delete_sonar_key(num):
    """Effektív `local` módban a lezárt ciklus Sonar-kulcsa törlődik (best-effort)."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from sonar_common import delete_cycle_key
        if Path("conventions.md").is_file():
            delete_cycle_key("conventions.md", f"cycle-{num:02d}")
    except (ImportError, SystemExit, Exception) as exc:   # a lezárást nem akasztja meg
        print(ui("rcl_sonar_key_kept", exc=exc))


def main(argv):
    if len(argv) != 2:
        print(doc(__doc__, "rcl_doc"), file=sys.stderr)
        return 2
    m = re.search(r"cycle-(\d+)", Path(argv[1]).name)
    roadmap = Path("specs/roadmap.md")
    if not m or not roadmap.is_file():
        print(ui("rcl_no_number"), file=sys.stderr)
        return 2
    num = int(m.group(1))
    lines = roadmap.read_text(encoding="utf-8").splitlines(keepends=True)
    pat = re.compile(rf"cycle[-\s]*0*{num}\b", re.IGNORECASE)
    for i, line in enumerate(lines):
        if not line.lstrip().startswith("#") or not pat.search(line):
            continue
        if "✅" in line or re.search(r"\((?:kész|done|lezárva|closed)\)", line, re.IGNORECASE):
            print(ui("rcl_already_closed", v1=line.strip()))
            return 0
        nl = "\n" if line.endswith("\n") else ""
        lines[i] = line.rstrip("\r\n") + " ✅" + nl
        roadmap.write_text("".join(lines), encoding="utf-8")
        print(ui("rcl_closed", v1=lines[i].strip()))
        _delete_sonar_key(num)
        return 0
    print(ui("rcl_no_heading", num=num), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
