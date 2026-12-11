#!/usr/bin/env python3
"""A keret két beállítás-mappájának betöltője — a kapu-scriptek az indulásukkor hívják.

A célprojekt gyökerében két mappa áll, mindkettőben `NÉV=érték` sorok (a
`README.md` kivételével minden fájl):

  `.alespec-secrets/`  a TITKOK (token, jelszó, webhook) — gitignore-olt, Claude
                       Code-on `permissions.deny` alatt
  `.alespec-env/`      a keret gép által olvasott, NEM titkos beállításai (pl. a
                       hibajelentés célja, az utolsó sikeres deploy nyoma; a
                       `local/` almappa a plugin-példányok gépenkénti, rejtett
                       állapota) — követett, a repóba kerül

A betöltő SZÖVEGKÉNT olvassa őket — nem `source`-ol, tehát idézőjel, `$(…)` vagy
`set -x` nem hajt végre és nem naplóz semmit — és csak a folyamat környezetébe
exportál.

Szabályok:
  1. A sorrend: a környezeti változó nyer → `.alespec-secrets/` → `.alespec-env/`
     (a már beállított változót egyik fájl sem írja felül; CI-ben a titok-tár
     injektál, ott a titok-mappa nincs is).
  2. Csak a NEVET írja ki (stderr), az értéket soha.
  3. Hiányzó mappa vagy fájl nem hiba.
  4. A `.alespec-env/`-ben ismert titok-név (`*_TOKEN`, `*_PASSWORD`, `*_KEY` — a
     `SONAR_PROJECT_KEY` kivételével) figyelmeztetést ad: a hitelesítő adat a
     `.alespec-secrets/`-be való.
  5. A régi alak (a keret régi `secrets/` mappája az új nélkül) nem olvasódik:
     a betöltő `exit 2`-vel megáll, és felsorolja a kézi lépéseket.
  6. A fájlból betöltött nevek az `AS_ENV_FROM_FILES` változóba kerülnek (vesszővel
     elválasztva; a CI-belépő shell-betöltője ugyanígy). Ami csak a futás környezetéből
     jöhet (a CI-ben futó Sonar-elemzés adatai), azt az `env_only()` olvassa: a fájlból
     jött érték ott nem számít.

Használat:

    from secrets_env import load_secrets
    load_secrets()
"""

import os
import re
import sys
from pathlib import Path

SECRETS_DIR = ".alespec-secrets"
ENV_DIR = ".alespec-env"
LEGACY_DIR = "secrets"
FROM_FILES = "AS_ENV_FROM_FILES"

_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_SECRET_NAME = re.compile(r"(_TOKEN|_PASSWORD|_KEY)$")
_NOT_SECRET = {"SONAR_PROJECT_KEY"}
# a keret régi `secrets/` mappájának ismertetőjelei: a telepítő README-je és
# `.gitignore`-szabálya — egy projekt saját, más célú `secrets/` mappáját nem
# tekintjük a keret régi alakjának
_LEGACY_README = re.compile(r"^#\s*`secrets/`", re.M)
_LEGACY_GITIGNORE = "!secrets/README.md"

_MSG = {
    "hu": {
        "title": "HIBA: a keret régi beállítás-alakja — a scriptek a régi helyről nem olvasnak:",
        "secrets": "  - létező `secrets/` mappa a `.alespec-secrets/` titkai nélkül",
        "steps": (
            "Kézi lépések (egyszer, a projekt gyökerében):\n"
            "  1. a titokfájlok áthelyezése: `mkdir -p .alespec-secrets && mv secrets/*.env .alespec-secrets/`\n"
            "     (a `secrets/README.md` törölhető — a telepítő a `.alespec-secrets/README.md`-t írja)\n"
            "  2. a `.gitignore`-ban a `secrets/*` és a `!secrets/README.md` sor helyett:\n"
            "     `.alespec-secrets/*` és `!.alespec-secrets/README.md`\n"
            "  3. Claude Code-on a `.claude/settings.json` `permissions.deny` listájában:\n"
            "     `Read(./.alespec-secrets/**)` és `Edit(./.alespec-secrets/**)`\n"

            "  — vagy futtasd a `/as-project-setup` skillt, amely végigvezet ezeken."
        ),
        "env_secret": ("FIGYELEM: a `.alespec-env/` követett mappa, de titoknak látszó nevet "
                       "tartalmaz: {names} — a hitelesítő adat a `.alespec-secrets/`-be való."),
        "steps_update": ("Teendő: a `conventions.md` frissítése egy jóváhagyással — a meglévő értékeket egy "
                         "táblában mutatja a mai alakkal. Parancs:\n\n    /as-project-setup frissítés"),
    },
    "en": {
        "title": "ERROR: the old settings layout of the framework — the scripts do not read the old place:",
        "secrets": "  - an existing `secrets/` folder without the secrets of `.alespec-secrets/`",
        "steps": (
            "Manual steps (once, at the project root):\n"
            "  1. move the secret files: `mkdir -p .alespec-secrets && mv secrets/*.env .alespec-secrets/`\n"
            "     (`secrets/README.md` can be deleted — the installer writes `.alespec-secrets/README.md`)\n"
            "  2. in `.gitignore`, instead of the `secrets/*` and `!secrets/README.md` lines:\n"
            "     `.alespec-secrets/*` and `!.alespec-secrets/README.md`\n"
            "  3. on Claude Code, in the `permissions.deny` list of `.claude/settings.json`:\n"
            "     `Read(./.alespec-secrets/**)` and `Edit(./.alespec-secrets/**)`\n"

            "  — or run the `/as-project-setup` skill, which walks you through these."
        ),
        "env_secret": ("WARNING: `.alespec-env/` is a tracked folder, but it holds names that look "
                       "like secrets: {names} — credentials belong in `.alespec-secrets/`."),
        "steps_update": ("To do: update `conventions.md` with one approval — it shows the existing values in one "
                         "table with today's form. Command:\n\n    /as-project-setup update"),
    },
}


def _lang():
    try:
        from lang_keys import load_keys
        return load_keys().get("lang") or "hu"
    except (ImportError, SystemExit):
        return "hu"


def msg(key, lang=None):
    """A régi alak és a figyelmeztetések szövege a projekt nyelvén (egy hely); a skill-hívás
    a platform előtagjával (Codexen `$as-…`)."""
    text = _MSG.get(lang or _lang(), _MSG["hu"])[key]
    try:
        from lang_keys import commands
        return commands(text)
    except ImportError:
        return text


def find_root(start=None):
    """A projekt gyökere: a munkakönyvtárból felfelé az első mappa, amelyben a két
    beállítás-mappa egyike, a régi `secrets/` vagy a `.git` áll; None, ha nincs."""
    here = Path(start or Path.cwd()).resolve()
    for d in (here, *here.parents):
        if any((d / n).is_dir() for n in (SECRETS_DIR, ENV_DIR, LEGACY_DIR)) or (d / ".git").exists():
            return d
    return None


def find_secrets_dir(start=None):
    """A `.alespec-secrets/` mappa; None, ha nincs."""
    root = find_root(start)
    return root / SECRETS_DIR if root and (root / SECRETS_DIR).is_dir() else None


def _data_files(folder):
    if not folder.is_dir():
        return []
    # a `secret-exceptions.txt` útvonal-lista (`<útvonal> # <indok>`), nem `NÉV=érték` beállítás
    return [p for p in sorted(folder.iterdir())
            if p.is_file() and p.name not in ("README.md", "secret-exceptions.txt")]


def legacy_secrets(root):
    """Igaz, ha a projektben a keret régi `secrets/` mappája áll, és az új
    `.alespec-secrets/` mappában még nincs titokfájl."""
    if root is None:
        return False
    old = root / LEGACY_DIR
    if not old.is_dir() or _data_files(root / SECRETS_DIR):
        return False
    readme = old / "README.md"
    try:
        if readme.is_file() and _LEGACY_README.search(readme.read_text(encoding="utf-8")):
            return True
    except (OSError, UnicodeDecodeError):
        pass
    gitignore = root / ".gitignore"
    try:
        lines = gitignore.read_text(encoding="utf-8").splitlines() if gitignore.is_file() else []
    except (OSError, UnicodeDecodeError):
        lines = []
    return _LEGACY_GITIGNORE in (ln.strip() for ln in lines)


def legacy_exit(problems, lang=None, steps="steps"):
    """A régi alak hibaüzenete és `exit 2` — a problémák listája a hívó felől
    (a titok-mappa); a `steps` a teendő
    szövegének kulcsa (a régi mezőneveknél a `frissítés` parancsa)."""
    print(msg("title", lang), file=sys.stderr)
    for p in problems:
        print(p, file=sys.stderr)
    print(msg(steps, lang), file=sys.stderr)
    sys.exit(2)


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


def read_folder(folder):
    """A mappa `NÉV=érték` sorai fájlonként, sorrendben: [(név, érték), …]."""
    pairs = []
    for path in _data_files(folder):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for line in text.splitlines():
            parsed = parse_line(line)
            if parsed:
                pairs.append(parsed)
    return pairs


def env_secret_names(root):
    """A `.alespec-env/` titoknak látszó nevei (a figyelmeztetéshez)."""
    if root is None:
        return []
    return sorted({n for n, _ in read_folder(root / ENV_DIR)
                   if _SECRET_NAME.search(n) and n not in _NOT_SECRET})


def load_secrets(start=None, quiet=False):
    """Exportálja a `.alespec-secrets/`, majd a `.alespec-env/` sorait az
    `os.environ`-ba (a már beállított változót nem írja felül); a BETÖLTÖTT nevek
    listáját adja. Régi alaknál `exit 2` a kézi lépésekkel."""
    root = find_root(start)
    if root is None:
        return []
    if legacy_secrets(root):
        legacy_exit([msg("secrets")])
    loaded = {SECRETS_DIR: [], ENV_DIR: []}
    for folder in (SECRETS_DIR, ENV_DIR):
        for name, value in read_folder(root / folder):
            # az üres érték (`NÉV=` — a `check` által előkészített hely) nem megadott érték: nem
            # takarhatja el egy másik fájl vagy mappa értékét
            if value == "":
                continue
            if name not in os.environ:
                os.environ[name] = value
                loaded[folder].append(name)
    names = loaded[SECRETS_DIR] + loaded[ENV_DIR]
    if names:
        os.environ[FROM_FILES] = ",".join(sorted(files_loaded() | set(names)))
    suspicious = env_secret_names(root)
    if suspicious:
        print(msg("env_secret").format(names=", ".join(suspicious)), file=sys.stderr)
    if not quiet:
        parts = [f"{k}/: {', '.join(v)}" for k, v in loaded.items() if v]
        if parts:
            print(" · ".join(parts), file=sys.stderr)
    return loaded[SECRETS_DIR] + loaded[ENV_DIR]


def files_loaded():
    """A fájlból (nem a futás környezetéből) betöltött nevek halmaza."""
    return {n for n in os.environ.get(FROM_FILES, "").split(",") if n}


def env_only(name):
    """A változó értéke, ha a futás környezete adta (nem a `.alespec-secrets/` vagy a
    `.alespec-env/` betöltése); különben None."""
    if name in files_loaded():
        return None
    return (os.environ.get(name) or "").strip() or None


def read_env_value(name, start=None):
    """Egy beállítás értéke a betöltési sorrend szerint (env var → `.alespec-secrets/`
    → `.alespec-env/`), az `os.environ` módosítása nélkül; None, ha sehol nincs."""
    if os.environ.get(name):
        return os.environ[name]
    root = find_root(start)
    if root is None:
        return None
    for folder in (SECRETS_DIR, ENV_DIR):
        for n, v in read_folder(root / folder):
            if n == name:
                return v
    return None


if __name__ == "__main__":
    names = load_secrets(quiet=True)
    print("\n".join(names))


# ── the local files across a git operation ────────────────────────────────────
# A pull / merge / switch DELETES a file from the disk when the file was tracked on the old commit and the new
# one takes it out of tracking (`git rm --cached` on another machine): the developer's own secrets would go
# with it. The framework's own git operations (`git-preflight.py --pull`, `finish-pr.py`) run under this
# guard: what was there before and is gone after is written back (readable only by its owner). Values are
# never printed.
LOCAL_FILES_EXTRA = (".alespec-env/agent.local.env",)


def local_files(root):
    """{relative path: bytes} — every file under `.alespec-secrets/` (except the README) and the local agent
    choice."""
    root = Path(root)
    found = {}
    folder = root / SECRETS_DIR
    if folder.is_dir():
        for f in folder.rglob("*"):
            if f.is_file() and f.name != "README.md":
                try:
                    found[f.relative_to(root).as_posix()] = f.read_bytes()
                except OSError:
                    pass
    for rel in LOCAL_FILES_EXTRA:
        f = root / rel
        if f.is_file():
            try:
                found[rel] = f.read_bytes()
            except OSError:
                pass
    return found


def restore_local_files(root, before):
    """Writes back the files of `before` (`local_files`) that are gone now. → [the restored paths]."""
    root = Path(root)
    restored = []
    for rel, data in sorted(before.items()):
        f = root / rel
        if f.exists():
            continue
        try:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(data)
            try:
                os.chmod(f, 0o600)
            except OSError:
                pass
            restored.append(rel)
        except OSError:
            pass
    return restored

