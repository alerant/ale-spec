#!/usr/bin/env python3
"""A telepített ale-spec verziója — a telepítő által írt `alespec-install.json`-ból.

A verzió kiadásnál a `v*` címke (`ale-spec v1.0.0 (main @ 0b3dac1)`); minden más
telepítés snapshot, a legközelebbi kiadáshoz mérve: `ale-spec v1.0.0+27 (snapshot,
feature-x @ 350e898)` — a `v1.0.0` után 27 committal.

A fájl a platform saját mappájában él (`.claude/`, `.cursor/`, `.codex/`, `.agents/`,
`.github/`), eggyel a scriptek mappája fölött. A script CSAK a saját platformjának
fájlját olvassa, a saját helyéhez képest: nem keres, és nem nézi a többi platformot —
ugyanabban a projektben a különböző ágensek más-más verzióból lehetnek telepítve.

Használat:
  alespec-version.py                                   # egy sor: a telepített verzió
  alespec-version.py --json                            # a fájl nyers tartalma
  alespec-version.py --verify                          # a telepített keretfájlok a fájllistához
      # mérve: hiányzó és helyben módosított fájl (exit 1, ha eltér; exit 2, ha nincs lista)
  alespec-version.py --check                           # van-e újabb `v*` kiadás a forrás
      # repójában (`git ls-remote --tags` a `source_url`-re); csak tájékoztat, mindig exit 0
  alespec-version.py --stamp <ciklus-mappa> --phase <fázis>
      # a ciklus mappájának `ale-spec.version` fájlja: az első hívás írja az első sort
      # (`<fázis>: <a verzió sora>`), a későbbi csak akkor fűz hozzá, ha a verzió
      # (branch, commit, `dirty`, platform) eltér az utolsó sortól

Kilépő kód: 0 = rendben; 1 = a `--verify` eltérést talált; 2 = a telepítés verziója nem
ismert (hiányzó vagy hibás `alespec-install.json`), vagy a `--verify`-nak nincs fájllistája —
a `--stamp` ilyenkor is 0, a sor `ismeretlen verzió`.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from lang_keys import ui, doc  # noqa: E402

INSTALL_FILE = "alespec-install.json"
STAMP_FILE = "ale-spec.version"

TEXT = {
    "hu": {"installed": "telepítve", "project": "projekt", "dirty": "a forrás commitolatlan változásokkal",
           "no_git": "(ismeretlen forrás, git nélkül)", "detached": "(leválasztott HEAD)",
           "unknown": "ismeretlen verzió",
           "missing": "a telepítés verziója nem ismert — a telepítő ennél régebbi; telepíts újra"},
    "en": {"installed": "installed", "project": "project", "dirty": "the source with uncommitted changes",
           "no_git": "(unknown source, without git)", "detached": "(detached HEAD)",
           "unknown": "unknown version",
           "missing": "the version of the installation is not known — the installer is older than this; reinstall"},
}


def _text(lang):
    return TEXT.get(lang or "", TEXT["hu"])


def project_lang():
    try:
        from lang_keys import lang
        return lang()
    except Exception:
        return "hu"


def install_file(here=None):
    return Path(here or Path(__file__).resolve().parent).parent / INSTALL_FILE


def load_info(path=None):
    """A telepítés adatai, vagy None (hiányzó / hibás fájl)."""
    path = path or install_file()
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def version_label(info):
    """A verzió rövid alakja: kiadásnál a címke (`v1.0.0`), snapshotnál a kiadás és a
    commitok száma utána (`v1.0.0+27 (snapshot)`), címke nélkül `untagged (snapshot)`.
    A régi, `snapshot` mező nélküli fájlban a `null` verzió is snapshot (ágról telepítve):
    ilyenkor `<ág> @ <commit> (snapshot)`. Git nélküli forrásnál None."""
    if info.get("source") == "no-git" or not info.get("commit"):
        return None
    version, snapshot = info.get("version"), info.get("snapshot")
    if version and not snapshot:
        return version
    if info.get("base_version") is not None and info.get("commits_since") is not None:
        return f"{info['base_version']}+{info['commits_since']} (snapshot)"
    if version and version.startswith("untagged"):
        return "untagged (snapshot)"
    return f"{info.get('branch') or info['commit'][:7]} @ {info['commit'][:7]} (snapshot)"


def head_of(info, lang=None):
    """A sor első fele: a forrás (verzió, branch, commit) — a platform és a dátum nélkül.
    A `lang` a projekt nyelve helyett egy adott nyelvet kér (a telepítő mindig angolul ír)."""
    t = _text(lang or info.get("project_lang"))
    if info.get("source") == "no-git" or not info.get("commit"):
        version = info.get("version")
        if version and version != "unknown":
            return f"ale-spec {version} {t['no_git']}"
        return f"ale-spec {t['no_git']}"
    sha = info["commit"][:7]
    branch = info.get("branch")
    where = f"{branch} @ {sha}" if branch else f"{sha} {t['detached']}"
    inner = f"{branch} @ {sha}" if branch else f"{sha}, {t['detached'].strip('()')}"
    if info.get("version") and not info.get("snapshot"):
        return f"ale-spec {info['version']} ({inner})"
    if info.get("snapshot"):
        label = version_label(info).replace(" (snapshot)", "")
        return f"ale-spec {label} (snapshot, {inner})"
    return f"ale-spec {where}"


def format_line(info, lang=None):
    """A telepített verzió egy sora — ezt írja ki az `as-version`, a telepítő és a stamp.
    `lang` nélkül a projekt nyelvén; a telepítő `lang="en"`-nel hívja."""
    t = _text(lang or info.get("project_lang"))
    date = (info.get("installed_at") or "")[:10] or "?"
    tail = (f"{t['installed']} {date}, {info.get('platform') or '?'}, "
            f"prompt: {info.get('prompt_lang') or '?'}, {t['project']}: {info.get('project_lang') or '?'}")
    line = f"{head_of(info, lang)} — {tail}"
    if info.get("training_mode"):
        # gyakorló telepítés (`--training-mode`): a jelölés nyelvfüggetlen, a telepítő kapcsolójának neve
        line += " (training mode)"
    if info.get("dirty"):
        line += f", {t['dirty']}"
    return line


def verify(info, path):
    """A fájllista (`files`, sha256) összevetése a telepített fával. Visszaad: exit-kód."""
    files = info.get("files")
    if info.get("schema") != 2 or not isinstance(files, dict):
        print(ui("av_verify_no_list"), file=sys.stderr)
        return 2
    root = Path(path).resolve().parent.parent
    missing, modified = [], []
    for rel, digest in sorted(files.items()):
        target = root / rel
        if not target.is_file():
            missing.append(rel)
        elif hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            modified.append(rel)
    displaced = sorted(info.get("displaced") or [])
    for rel in missing:
        print(ui("av_verify_missing", path=rel))
    for rel in displaced:
        print(ui("av_verify_displaced", path=rel))
    for rel in modified:
        print(ui("av_verify_modified", path=rel))
    if not (missing or displaced or modified):
        print(ui("av_verify_ok", n=len(files)))
        return 0
    print(ui("av_verify_summary", missing=len(missing) + len(displaced), modified=len(modified)))
    return 1


_RELEASE_TAG = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")


def _release(tag):
    m = _RELEASE_TAG.match(tag or "")
    return tuple(int(x) for x in m.groups()) if m else None


def check(info, timeout=30):
    """Van-e újabb `v*` kiadás a forrás repójában. Csak tájékoztat: mindig 0."""
    url = info.get("source_url")
    if not url:
        print(ui("av_check_no_url"))
        return 0
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        r = subprocess.run(["git", "ls-remote", "--tags", "--refs", url], capture_output=True,
                           text=True, timeout=timeout, env=env)
    except (OSError, subprocess.SubprocessError):
        r = None
    if r is None or r.returncode != 0:
        print(ui("av_check_failed", url=url))
        return 0
    tags = [line.split("refs/tags/", 1)[1] for line in r.stdout.splitlines() if "refs/tags/" in line]
    releases = sorted((t for t in tags if _release(t)), key=_release)
    if not releases:
        print(ui("av_check_no_tags", url=url))
        return 0
    latest = releases[-1]
    base = info.get("version") if info.get("snapshot") is False else (info.get("base_version")
                                                                       or info.get("version"))
    installed = version_label(info) or info.get("version") or "?"
    if _release(base) is None or _release(latest) > _release(base):
        print(ui("av_check_newer", latest=latest, installed=installed, url=url))
    else:
        print(ui("av_check_current", latest=latest, installed=installed))
    return 0


def version_key(info):
    """Mikor számít a verzió eltérőnek: a forrás (verzió, branch, commit), a `dirty` és a
    platform — a telepítés dátuma nem (ugyanannak a commitnak az újratelepítése nem új sor)."""
    if info is None:
        return ("?",)
    return (head_of(info), info.get("platform") or "?", bool(info.get("dirty")))


def line_key(line):
    """Ugyanez a kulcs egy `ale-spec.version` sorból (`<fázis>: <a verzió sora>`)."""
    rest = line.split(": ", 1)[1] if ": " in line else line
    if " — " not in rest:
        return ("?",)
    head, tail = rest.split(" — ", 1)
    parts = tail.split(", ")
    platform = parts[1] if len(parts) > 1 else "?"
    dirty = any(tail.endswith(", " + t["dirty"]) for t in TEXT.values())
    return (head, platform, dirty)


def stamp(cycle_dir, phase, info=None, path=None):
    """Az `ale-spec.version` sor írása. Visszaad: True, ha írt (új sor), False, ha nem kellett."""
    info = load_info(path) if info is None else info
    cycle_dir = Path(cycle_dir)
    if not cycle_dir.is_dir():
        raise SystemExit(ui("av_cycle_dir_missing", cycle_dir=cycle_dir))
    stamp_path = cycle_dir / STAMP_FILE
    try:
        lines = [l for l in stamp_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    except OSError:
        lines = []
    if lines and line_key(lines[-1]) == version_key(info):
        return False
    line = format_line(info) if info else _text(project_lang())["unknown"]
    with open(stamp_path, "a", encoding="utf-8") as f:
        f.write(f"{phase}: {line}\n")
    return True


def main():
    ap = argparse.ArgumentParser(description=doc(__doc__.split("\n")[0], "av_doc"))
    ap.add_argument("--json", action="store_true", help=ui("av_h006"))
    ap.add_argument("--verify", action="store_true", help=ui("av_h009"))
    ap.add_argument("--check", action="store_true", help=ui("av_h010"))
    ap.add_argument("--stamp", metavar=ui("av_h_cycle"), help=ui("av_h007"))
    ap.add_argument("--phase", help=ui("av_h008"))
    ap.add_argument("--file", help=argparse.SUPPRESS)  # próbához: más `alespec-install.json`
    args = ap.parse_args()

    if args.stamp:
        if not args.phase:
            ap.error(ui("av_stamp_needs_phase"))
        wrote = stamp(args.stamp, args.phase, path=args.file)
        print((ui("av_written") if wrote else ui("av_unchanged")) + f": {Path(args.stamp) / STAMP_FILE}")
        return 0

    info = load_info(args.file)
    if info is None:
        print(_text(project_lang())["missing"], file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0
    if args.verify:
        print(format_line(info))
        return verify(info, args.file or install_file())
    if args.check:
        print(format_line(info))
        return check(info)
    print(format_line(info))
    return 0


if __name__ == "__main__":
    sys.exit(main())
