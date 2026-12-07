#!/usr/bin/env python3
"""A munkafa commitolatlan útjai közül az ale-spec telepítő saját fájljai — LLM nélkül.

Miért kell: egy friss (vagy `--force`-szal megismételt) telepítés után a projektben
commitolatlan keret-fájlok állnak (a `.alespec-*/README.md`-k, a `.ci/README.md`, a
`.alespec-hooks/` scriptjei, a `.gitignore` keret-sorai). Ha a `00` git-preflightja ezeket
piszkos fának veszi, a modell a fő ágra commitolja őket, és utána a push-olatlan commit
miatt áll meg — a beállítás el sem indul. Ezek a fájlok a beállítás részei: a beállítás
ágára kerülnek, és ott kerülnek commitba (`setup-branch.py`).

A telepítő saját útja:
  · a `.alespec-<valami>/` és a `.ci/` mappa bármely fájlja (ezeket a keret írja);
  · egy platform-mappa `alespec-install.json` nyilvántartásában szereplő fájl, maga a
    nyilvántartás, a telepítő `settings.json`-ja és egy `__pycache__/` fájl;
  · a `.gitignore`, ha a `HEAD`-hez képest minden hozzáadott (nem üres) sora keret-sor:
    `# ale-spec…` megjegyzés, vagy egy `.alespec-…` / ágens-mappa (`.claude/`, `.cursor/`,
    `.codex/`, `.agents/`, `.github/`) útja, `!`-tagadással is. Törölt sor esetén nem az.

Csak olvas; a `git` parancsait a projekt gyökeréből futtatja.
"""
import json
import re
import subprocess
from pathlib import Path

PLATFORM_DIRS = (".claude", ".cursor", ".codex", ".agents", ".github")
_GITIGNORE_LINE_RE = re.compile(
    r"^!?/?(?:\.alespec-[\w.-]+|\.ci|" + "|".join(re.escape(d) for d in PLATFORM_DIRS) + r")(?:/|$)")


def _git(root, *args):
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.stdout if r.returncode == 0 else None


def dirty_paths(root):
    """A commitolatlan útvonalak fájlonként (a követetlen mappák kibontva)."""
    out = _git(root, "status", "--porcelain", "--untracked-files=all") or ""
    paths = []
    for line in out.splitlines():
        if not line.strip():
            continue
        p = line[3:]
        if " -> " in p:  # átnevezés: a cél számít
            p = p.split(" -> ", 1)[1]
        paths.append(p.strip('"'))
    return paths


def _registry(root):
    files = set()
    for d in PLATFORM_DIRS:
        f = Path(root) / d / "alespec-install.json"
        try:
            files.update((json.loads(f.read_text(encoding="utf-8")).get("files") or {}).keys())
        except (OSError, ValueError, AttributeError):
            continue
    return files


def _gitignore_is_framework(root):
    try:
        now = (Path(root) / ".gitignore").read_text(encoding="utf-8").splitlines()
    except OSError:
        return False
    before = (_git(root, "show", "HEAD:.gitignore") or "").splitlines()
    if any(line not in now for line in before if line.strip()):
        return False  # a felhasználó (vagy más) törölt belőle
    added = [line.strip() for line in now if line.strip() and line not in before]
    return all(line.startswith("# ale-spec") or _GITIGNORE_LINE_RE.match(line) for line in added)


# a platform-mappa telepítő írta, nyilvántartáson kívüli fájljai
_PLATFORM_OWN = {f"{d}/alespec-install.json" for d in PLATFORM_DIRS} | {
    ".github/copilot/settings.json", ".claude/settings.json"}


def is_install_path(root, path, registry=None):
    top = path.split("/", 1)[0]
    if (top.startswith(".alespec-") or top == ".ci") and "/" in path:
        return True
    if top in PLATFORM_DIRS and (path in _PLATFORM_OWN or "/__pycache__/" in path):
        return True
    if path == ".gitignore":
        return _gitignore_is_framework(root)
    return path in (registry if registry is not None else _registry(root))


def split_dirty(root):
    """(a telepítő saját útjai, minden más) — fájlonként."""
    reg = _registry(root)
    own, other = [], []
    for p in dirty_paths(root):
        (own if is_install_path(root, p, reg) else other).append(p)
    return own, other
