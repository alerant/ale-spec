#!/usr/bin/env python3
"""A `.alespec-secrets/` mappa védelme a kódfázisok záró commitja előtt.

Ha a `.alespec-secrets/` alatt a `README.md`-n kívül követett (`git ls-files`) fájl van,
a fázis megáll (`exit 1`), és kiírja a teendőt. Csak a fájl NEVÉT írja ki,
a tartalmát soha. A párja: ha a követett `.alespec-env/` mappában titoknak látszó
név (`*_TOKEN`, `*_PASSWORD`, `*_KEY` — a `SONAR_PROJECT_KEY` kivételével) áll,
figyelmeztet (nem bukás). A projekt-tulajdonú `.alespec-hooks/` mappában a titoknak
látszó literál (egy `*_TOKEN` / `*_PASSWORD` / `*_SECRET` / `*_KEY` változónak adott
konkrét érték, `Bearer <token>`, privát kulcs-blokk) szintén figyelmeztetés: a hook a
titkot a `.alespec-secrets/` mappából olvassa.

  exit 0 — rendben (vagy nincs git / nincs `.alespec-secrets/`)
  exit 1 — követett titokfájl van, vagy egy követett fájl privát kulcsot tartalmaz

Használat (a projekt gyökeréből):

    python3 <platform-scripts-mappa>/secrets-check.py
"""

import os
import re
import subprocess
import sys
from pathlib import Path

try:
    from lang_keys import load_keys
    _LANG = load_keys().get("lang", "hu")
except (ImportError, SystemExit):
    _LANG = "hu"


def tracked_secret_files():
    try:
        proc = subprocess.run(["git", "ls-files", "--", ".alespec-secrets/"],
                              capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return []
    if proc.returncode != 0:
        return []
    return [p for p in proc.stdout.splitlines() if p and p != ".alespec-secrets/README.md"]


SECRET_LITERAL_RES = (
    re.compile(r"\b[A-Z0-9_]*(?:TOKEN|PASSWORD|PASSWD|SECRET|_KEY)\s*=\s*['\"]?(?![$'\"{<])[^\s'\"#]{8,}"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{16,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)


def literal_secret_hits(folder):
    """`fájl:sor` lista a mappa titoknak látszó literáljairól (az értéket nem adja vissza)."""
    hits = []
    base = Path(folder)
    if not base.is_dir():
        return hits
    for path in sorted(p for p in base.rglob("*") if p.is_file() and p.name != "README.md"):
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for no, line in enumerate(lines, 1):
            if line.lstrip().startswith("#") and "PRIVATE KEY" not in line:
                continue
            if any(r.search(line) for r in SECRET_LITERAL_RES):
                hits.append(f"{path.as_posix()}:{no}")
    return hits


PEM_KEY_RE = re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----\r?\n(?:[A-Za-z0-9-]+:[^\n]*\n)*[A-Za-z0-9+/=]{40,}")


def tracked_private_keys():
    """Követett fájlok, amelyek privát kulcsot tartalmaznak (`*.key`, `*.pem`, `*.p12`, `*.pfx`,
    vagy bármely fájl `-----BEGIN … PRIVATE KEY-----` blokkal) — `fájl` lista. Csak a NEVET adja."""
    try:
        proc = subprocess.run(["git", "ls-files", "-z"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return []
    if proc.returncode != 0:
        return []
    bad = []
    for name in (n for n in proc.stdout.split("\0") if n):
        low = name.lower()
        try:
            if os.path.getsize(name) > 1_000_000:
                continue
            with open(name, "rb") as fh:
                head = fh.read()
        except OSError:
            continue
        if PEM_KEY_RE.search(head):
            bad.append(name)
        elif low.endswith((".key", ".p12", ".pfx")):
            bad.append(name)
    return bad


def main():
    keys = tracked_private_keys()
    if keys:
        try:
            from lang_keys import ui
            print(ui("tls_private_key_tracked"), file=sys.stderr)
            for k in keys:
                print(f"  - {k}", file=sys.stderr)
            print(ui("tls_private_key_action"), file=sys.stderr)
        except (ImportError, SystemExit, KeyError):
            print("HIBA: privát kulcs követett fájlban: " + ", ".join(keys), file=sys.stderr)
        return 1
    try:
        from lang_keys import ui
        hits = literal_secret_hits(".alespec-hooks")
        if hits:
            print(ui("hook_secret_literal").format(where=", ".join(hits)), file=sys.stderr)
        hits = literal_secret_hits(".alespec-issues")
        if hits:
            print(ui("issue_secret_literal").format(where=", ".join(hits)), file=sys.stderr)
    except (ImportError, SystemExit, KeyError):
        pass
    try:
        from secrets_env import env_secret_names, find_root, msg
        suspicious = env_secret_names(find_root())
        if suspicious:
            print(msg("env_secret", _LANG).format(names=", ".join(suspicious)), file=sys.stderr)
    except ImportError:
        pass
    bad = tracked_secret_files()
    if not bad:
        return 0
    if _LANG == "en":
        print("ERROR: a file under `.alespec-secrets/` is tracked by git:", file=sys.stderr)
        for p in bad:
            print(f"  - {p}", file=sys.stderr)
        print("Action: `git rm --cached <file>` (the file stays on disk), then check `.gitignore` "
              "(`.alespec-secrets/*` and `!.alespec-secrets/README.md`). If the secret already went into a commit, "
              "replace it — git history keeps it.", file=sys.stderr)
        return 1
    print("HIBA: a `.alespec-secrets/` alatt követett (git által nyilvántartott) fájl van:", file=sys.stderr)
    for p in bad:
        print(f"  - {p}", file=sys.stderr)
    print("Teendő: `git rm --cached <fájl>` (a fájl a lemezen marad), majd a `.gitignore` "
          "ellenőrzése (`.alespec-secrets/*` és `!.alespec-secrets/README.md`). Ha a titok már bekerült egy "
          "commitba, cseréld le — a git-előzmény megőrzi.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
