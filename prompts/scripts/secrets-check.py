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

A szándékosan követett tesztkulcs (fejlesztői / teszt tanúsítvány kulcsa) a követett
`.alespec-env/secret-exceptions.txt` kivétel-listán állhat — soronként
`<útvonal> # <eredet>: <a felhasználó indoka>`; a listán álló privát kulcs figyelmeztetés, nem
bukás. A kivétel csak a követett (vagy stage-elt) privát kulcsra hat: a `.alespec-secrets/`
alatti követett fájlra és a `--paths` literáljaira nem. A listán kívüli privát kulcsnál a
megállás kulcsonként az eredetet kéri (helyben generált / közös fejlesztői környezet / külső
szolgáltatás), és két utat ad: a kivétel-listát (a felhasználó igenje után, egy sor és egy
külön, a listára szűkített commit), vagy a fájl kivételét a követésből — külön, cikluson kívüli
commitban. A lista csak ennek a scriptnek szól: a platform engedély-rendszerét, a szerver
push-védelmét és a git-történetet nem kerüli meg.

`--paths <mappa>…`: a megadott mappákban (a hibaanyag: `bugfix-XX/`, illetve az elemzés
commitjánál a `.alespec-issues/`) a titoknak látszó literál nem figyelmeztetés, hanem
megállás (`exit 1`), a `fájl:sor` listával és a teendővel (kitakarás, majd újra a commit).
Paraméter nélkül a `.alespec-hooks/` és a `.alespec-issues/` találata figyelmeztetés marad.

  exit 0 — rendben (vagy nincs git / nincs `.alespec-secrets/`)
  exit 1 — követett titokfájl van, egy követett fájl privát kulcsot tartalmaz (és nincs a
           kivétel-listán), vagy a `--paths` egy mappájában titoknak látszó literál áll

Használat (a projekt gyökeréből):

    python3 <platform-scripts-mappa>/secrets-check.py [--paths <mappa>…]
"""

import argparse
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


PROBE = ".alespec-secrets/local.env"


def secrets_not_ignored():
    """True when the `.alespec-secrets/` folder exists but git would NOT ignore a secret file in it — the
    `.gitignore` rule (`.alespec-secrets/*`) is missing or commented out (`#.alespec-secrets/*`): the next
    `git add` would put the tokens into the history."""
    if not Path(".alespec-secrets").is_dir():
        return False
    try:
        inside = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], capture_output=True, text=True,
                                timeout=60)
        if inside.returncode != 0:
            return False
        proc = subprocess.run(["git", "check-ignore", "-q", "--no-index", PROBE], capture_output=True, text=True,
                              timeout=60)
    except (OSError, subprocess.SubprocessError):
        return False
    return proc.returncode == 1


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


EXCEPTIONS = ".alespec-env/secret-exceptions.txt"


def secret_exceptions(root="."):
    """A kivétel-lista útvonalai (`<útvonal> # <indok>` soronként; az üres és a `#`-tel
    kezdődő sor kimarad). Hiányzó fájl → üres halmaz."""
    try:
        text = (Path(root) / EXCEPTIONS).read_text(encoding="utf-8")
    except OSError:
        return set()
    out = set()
    for line in text.splitlines():
        path = line.split("#", 1)[0].strip()
        if path:
            out.add(re.sub(r"^\./", "", path.replace("\\", "/")))
    return out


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
    try:
        from lang_keys import doc, ui as _ui
        ap = argparse.ArgumentParser(description=doc(__doc__.splitlines()[0], "sx_doc"))
        ap.add_argument("--paths", nargs="+", default=[], metavar=_ui("sx_metavar_dir"),
                        help=_ui("sx_h_paths"))
    except (ImportError, SystemExit):
        ap = argparse.ArgumentParser()
        ap.add_argument("--paths", nargs="+", default=[])
    args = ap.parse_args()
    strict = [p.rstrip("/") for p in args.paths]
    allowed = secret_exceptions()
    keys = tracked_private_keys()
    listed = [k for k in keys if k in allowed]
    keys = [k for k in keys if k not in allowed]
    if listed:
        try:
            from lang_keys import ui
            print(ui("sx_exception_listed", where=", ".join(listed), file=EXCEPTIONS), file=sys.stderr)
        except (ImportError, SystemExit, KeyError):
            pass
    if keys:
        try:
            from lang_keys import ui
            print(ui("tls_private_key_tracked"), file=sys.stderr)
            for k in keys:
                print(f"  - {k}", file=sys.stderr)
            print(ui("tls_private_key_action", file=EXCEPTIONS), file=sys.stderr)
        except (ImportError, SystemExit, KeyError):
            print("ERROR: private key in a tracked file / privát kulcs követett fájlban: "
                  + ", ".join(keys), file=sys.stderr)
        return 1
    stopped = []
    for folder in strict:
        stopped += literal_secret_hits(folder)
    if stopped:
        try:
            from lang_keys import ui
            print(ui("sx_literal_stop"), file=sys.stderr)
            for h in stopped:
                print(f"  - {h}", file=sys.stderr)
            print(ui("sx_literal_stop_todo"), file=sys.stderr)
        except (ImportError, SystemExit, KeyError):
            print("ERROR: secret-like literal: " + ", ".join(stopped),
                  file=sys.stderr)
        return 1
    try:
        from lang_keys import ui
        if ".alespec-hooks" not in strict:
            hits = literal_secret_hits(".alespec-hooks")
            if hits:
                print(ui("hook_secret_literal").format(where=", ".join(hits)), file=sys.stderr)
        if ".alespec-issues" not in strict:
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
    unignored = secrets_not_ignored()
    if not bad and not unignored:
        return 0
    from lang_keys import ui
    if unignored:
        print(ui("sx_not_ignored"), file=sys.stderr)
    if bad:
        print(ui("sx_tracked"), file=sys.stderr)
        for p in bad:
            print(f"  - {p}", file=sys.stderr)
        print(ui("sx_tracked_todo"), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
