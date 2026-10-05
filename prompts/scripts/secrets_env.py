#!/usr/bin/env python3
"""A `secrets/` mappa betöltője — a kapu-scriptek az indulásukkor hívják.

A célprojekt gyökerének `secrets/` mappájában `NÉV=érték` sorok állnak (a
`README.md` kivételével minden fájl). A betöltő SZÖVEGKÉNT olvassa őket — nem
`source`-ol, tehát idézőjel, `$(…)` vagy `set -x` nem hajt végre és nem naplóz
semmit — és csak a folyamat környezetébe exportál.

Szabályok:
  1. Az env var nyer: a már beállított változót a fájl nem írja felül (CI-ben
     a titok-tár injektál, ott a fájl nincs is).
  2. Csak a NEVET írja ki (stderr), az értéket soha.
  3. Hiányzó mappa vagy fájl nem hiba.

Használat:

    from secrets_env import load_secrets
    load_secrets()
"""

import os
import re
import sys
from pathlib import Path

_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def find_secrets_dir(start=None):
    """A `secrets/` mappa a munkakönyvtárból felfelé, a git-gyökérig; None, ha nincs."""
    here = Path(start or Path.cwd()).resolve()
    for d in (here, *here.parents):
        if (d / "secrets").is_dir():
            return d / "secrets"
        if (d / ".git").exists():
            break
    return None


def parse_line(line):
    """(név, érték) vagy None. Üres sor, megjegyzés és érvénytelen név kimarad."""
    line = line.strip()
    if not line or line.startswith("#") or "=" not in line:
        return None
    name, value = line.split("=", 1)
    name = name.strip()
    if name.startswith("export "):
        name = name[len("export "):].strip()
    if not _NAME.match(name):
        return None
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return name, value


def load_secrets(start=None, quiet=False):
    """Exportálja a `secrets/` fájljait az `os.environ`-ba; a BETÖLTÖTT nevek listáját adja."""
    root = find_secrets_dir(start)
    if root is None:
        return []
    loaded = []
    for path in sorted(root.iterdir()):
        if not path.is_file() or path.name == "README.md":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for line in text.splitlines():
            parsed = parse_line(line)
            if parsed and parsed[0] not in os.environ:
                os.environ[parsed[0]] = parsed[1]
                loaded.append(parsed[0])
    if loaded and not quiet:
        print("secrets/: " + ", ".join(loaded), file=sys.stderr)
    return loaded


if __name__ == "__main__":
    names = load_secrets(quiet=True)
    print("\n".join(names))
