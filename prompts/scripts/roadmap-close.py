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


def _delete_sonar_key(name):
    """Effektív `local` módban a lezárt ciklus Sonar-kulcsa törlődik (best-effort). A kulcs a
    mappanévből (`sonar_common.cycle_token`): az előrevett ciklusé `cycle-NN-priority`."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from sonar_common import cycle_token, delete_cycle_key
        if Path("conventions.md").is_file():
            delete_cycle_key("conventions.md", cycle_token(name))
    except (ImportError, SystemExit, Exception) as exc:   # a lezárást nem akasztja meg
        print(ui("rcl_sonar_key_kept", exc=exc))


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
        _delete_sonar_key(Path(argv[1]).name)
        return 0
    print(ui("rcl_no_heading", num=num), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
