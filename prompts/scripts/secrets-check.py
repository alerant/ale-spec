#!/usr/bin/env python3
"""A `secrets/` mappa védelme a kódfázisok záró commitja előtt.

Ha a `secrets/` alatt a `README.md`-n kívül követett (`git ls-files`) fájl van,
a fázis megáll (`exit 1`), és kiírja a teendőt. Csak a fájl NEVÉT írja ki,
a tartalmát soha.

  exit 0 — rendben (vagy nincs git / nincs `secrets/`)
  exit 1 — követett titokfájl van

Használat (a projekt gyökeréből):

    python3 <platform-scripts-mappa>/secrets-check.py
"""

import subprocess
import sys

try:
    from lang_keys import load_keys
    _LANG = load_keys().get("lang", "hu")
except (ImportError, SystemExit):
    _LANG = "hu"


def tracked_secret_files():
    try:
        proc = subprocess.run(["git", "ls-files", "--", "secrets/"],
                              capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return []
    if proc.returncode != 0:
        return []
    return [p for p in proc.stdout.splitlines() if p and p != "secrets/README.md"]


def main():
    bad = tracked_secret_files()
    if not bad:
        return 0
    if _LANG == "en":
        print("ERROR: a file under `secrets/` is tracked by git:", file=sys.stderr)
        for p in bad:
            print(f"  - {p}", file=sys.stderr)
        print("Action: `git rm --cached <file>` (the file stays on disk), then check `.gitignore` "
              "(`secrets/*` and `!secrets/README.md`). If the secret already went into a commit, "
              "replace it — git history keeps it.", file=sys.stderr)
        return 1
    print("HIBA: a `secrets/` alatt követett (git által nyilvántartott) fájl van:", file=sys.stderr)
    for p in bad:
        print(f"  - {p}", file=sys.stderr)
    print("Teendő: `git rm --cached <fájl>` (a fájl a lemezen marad), majd a `.gitignore` "
          "ellenőrzése (`secrets/*` és `!secrets/README.md`). Ha a titok már bekerült egy "
          "commitba, cseréld le — a git-előzmény megőrzi.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
