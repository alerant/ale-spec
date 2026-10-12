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
  alespec-version.py --stamp <ciklus-mappa> --phase <fázis>
      # a ciklus mappájának `ale-spec.version` fájlja: az első hívás írja az első sort
      # (`<fázis>: <a verzió sora>`), a későbbi csak akkor fűz hozzá, ha a verzió
      # (branch, commit, `dirty`, platform) eltér az utolsó sortól

Kilépő kód: 0 = rendben; 2 = a telepítés verziója nem ismert (hiányzó vagy hibás
`alespec-install.json`) — a `--stamp` ilyenkor is 0, a sor `ismeretlen verzió`.
"""
import argparse
import json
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


def head_of(info):
    """A sor első fele: a forrás (verzió, branch, commit) — a platform és a dátum nélkül."""
    t = _text(info.get("project_lang"))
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


def format_line(info):
    """A telepített verzió egy sora — ezt írja ki az `as-version`, a telepítő és a stamp."""
    t = _text(info.get("project_lang"))
    date = (info.get("installed_at") or "")[:10] or "?"
    tail = (f"{t['installed']} {date}, {info.get('platform') or '?'}, "
            f"prompt: {info.get('prompt_lang') or '?'}, {t['project']}: {info.get('project_lang') or '?'}")
    line = f"{head_of(info)} — {tail}"
    if info.get("dirty"):
        line += f", {t['dirty']}"
    return line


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
    print(format_line(info))
    return 0


if __name__ == "__main__":
    sys.exit(main())
