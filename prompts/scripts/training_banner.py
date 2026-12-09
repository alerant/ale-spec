#!/usr/bin/env python3
"""A gyakorló mód figyelmeztetése a ciklus fájljainak elején (`--training-mode`).

Egy gyakorló telepítésben (a platform-mappa `alespec-install.json`-jában `"training_mode": true`)
minden commitba kerülő, hatókörbeli Markdown-fájl első sora elé egy piros riasztás-blokk kerül —
a GitHub, a GitLab és a VS Code előnézete a `> [!CAUTION]` blokkot pirosan mutatja:

    > [!CAUTION]
    > ❗ **GYAKORLÓ MÓD — ÉLES (PRODUCTION) HASZNÁLATRA TILOS.** …

A szöveg a projekt nyelvén (`lang-keys.json`, `tb_banner`). A blokkot az első két sora azonosítja
(`> [!CAUTION]`, majd `> ❗ `), nyelvtől függetlenül: a beírás idempotens, egy kitörölt blokk a
következő commitnál visszakerül. Nem gyakorló telepítésben a modul semmit nem ír.

**Hatókör:** a `specs/cycle-*/**/*.md` (a hibajavító és a quick-flow ciklusok mappái is), a
`specs/roadmap.md` és a `conventions.md`. Nem kap jelzést: a `docs-generated/`, a
`specs/test-conventions.md`, a projekt kódja és README-je, a nem Markdown fájl, és a git által
figyelmen kívül hagyott fájl (pl. az elemzés szeletei).

**Hívók:** a `phase-commit.py` (a `cycle-status.py --write` után, a stage előtt), és a fázis-záró
commitjukat maguk író skillek (a `conventions.md` commitja előtt a `00`, a ciklusvég lépései).
A fejlécet olvasó scriptek a blokkot a `strip_banner()`-rel ugorják át.

Használat:
  training_banner.py [--root <projekt>] <út> [<út> …]   # a hatókörbeli fájlokba beírja a blokkot
  training_banner.py --status                           # `training mode: on|off`

Kilépő kód: 0 = rendben (nem gyakorló telepítésben is); 2 = használati hiba.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
INSTALL_FILE = "alespec-install.json"
FIRST_LINE = "> [!CAUTION]"
SECOND_PREFIX = "> ❗ "
DEFAULT_TEXT = ("❗ **TRAINING MODE — DO NOT USE IN PRODUCTION.** This file was made in a framework "
                "installed with `--training-mode`: the analysis and the validation are shortened: the validation "
                "runs at most two rounds with one fix, and it may go on with open items.")


def training_mode(here=HERE):
    """Igaz, ha a scriptek melletti platform-mappa nyilvántartása gyakorló telepítést mond."""
    try:
        data = json.loads((Path(here).parent / INSTALL_FILE).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return isinstance(data, dict) and data.get("training_mode") is True


IMPLEMENT_INPUT = "implement-input-from-prev.md"


def is_training_pass(value):
    """True if an analyze report's status value is the training acceptance
    (`<status:pass_training>`, e.g. `PASS (training acceptance)`), in either language."""
    norm = " ".join(str(value or "").replace("*", "").replace("`", "").split()).lower()
    if not norm.startswith("pass") or norm == "pass":
        return False
    try:
        from lang_keys import st
        words = {st("pass_training").lower()}
    except Exception:
        words = set()
    words |= {"pass (training acceptance)", "pass (gyakorló elfogadás)"}
    return norm in words


def analyze_passed(value, here=HERE):
    """The analyze verdict for the readers (`06`, `manual-test-plan`, `cycle-status.py`,
    `phase-close.py`): True for `PASS`; for the training acceptance only in a training
    installation — in a production installation it is an unknown status, so not passed."""
    if is_training_pass(value):
        return training_mode(here)
    return "pass" in str(value or "").lower()


ACCEPT_RECORD = "training-accept.json"


def training_accepted(cycle, folder="validate", here=HERE):
    """The training acceptance of a round folder (`test-report/<folder>/training-accept.json`,
    written by `training-accept.py`), or None.

    The one reader every gate uses: a script that decides from the verdict of `validate/`,
    `dev-test/` or `pr-validate/` asks this function, it does not load the record itself. Not in a
    training installation → always None. The record holds for the last closed round it was written
    for; after a newer round the gate is strict again."""
    if not training_mode(here):
        return None
    path = Path(cycle) / "test-report" / folder / ACCEPT_RECORD
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    try:
        import round_report as rr
        report = rr.report_path(Path(cycle), folder)
        closed = rr.closed_rounds(report.read_text(encoding="utf-8")) if report.is_file() else []
    except Exception:
        closed = []
    last = closed[-1]["num"] if closed else None
    if data.get("round") != last:
        return None
    return data


def banner_block():
    """A blokk a projekt nyelvén, utána egy üres sor."""
    try:
        from lang_keys import ui
        text = ui("tb_banner", DEFAULT_TEXT)
    except Exception:
        text = DEFAULT_TEXT
    return f"{FIRST_LINE}\n> {text}\n\n"


def has_banner(text):
    lines = text.lstrip("﻿").split("\n", 2)
    return len(lines) >= 2 and lines[0].rstrip() == FIRST_LINE and lines[1].startswith(SECOND_PREFIX)


def strip_banner(text):
    """A szöveg a blokk nélkül (a blokk sorai és az utánuk álló üres sorok); blokk nélkül változatlan."""
    if not has_banner(text):
        return text
    lines = text.lstrip("﻿").split("\n")
    i = 0
    while i < len(lines) and lines[i].startswith(">"):
        i += 1
    while i < len(lines) and not lines[i].strip():
        i += 1
    return "\n".join(lines[i:])


def in_scope(rel):
    rel = Path(rel).as_posix()
    if not rel.endswith(".md"):
        return False
    if rel in ("specs/roadmap.md", "conventions.md"):
        return True
    parts = rel.split("/")
    return len(parts) >= 3 and parts[0] == "specs" and parts[1].startswith("cycle-")


def _git_files(root, paths):
    """A megadott utak követett és nem követett, nem ignorált fájljai; None, ha nincs git."""
    try:
        r = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", *paths],
                           cwd=root, capture_output=True, text=True)
    except OSError:
        return None
    if r.returncode != 0:
        return None
    return [p for p in r.stdout.split("\0") if p]


def candidates(root, paths):
    root = Path(root)
    files = _git_files(root, paths)
    if files is None:
        files = []
        for p in paths:
            path = root / p
            if path.is_dir():
                files += [f.relative_to(root).as_posix() for f in path.rglob("*.md") if f.is_file()]
            elif path.is_file():
                files.append(Path(p).as_posix())
    return sorted({f for f in files if in_scope(f) and (root / f).is_file()})


def apply(root, paths):
    """A blokk beírása a hatókörbeli fájlokba, ahol még nincs. Visszaadja a módosított utakat."""
    block, changed = banner_block(), []
    for rel in candidates(root, paths):
        path = Path(root) / rel
        text = path.read_text(encoding="utf-8")
        if has_banner(text):
            continue
        path.write_text(block + text.lstrip("﻿"), encoding="utf-8")
        changed.append(rel)
    return changed


def main(argv=None):
    from lang_keys import ui
    ap = argparse.ArgumentParser(description=ui("tb_h_desc"))
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--root", default=".")
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args(argv)
    on = training_mode()
    if args.status:
        print(f"training mode: {'on' if on else 'off'}")
        return 0
    if not args.paths:
        ap.print_usage(sys.stderr)
        return 2
    if not on:
        return 0
    for rel in apply(args.root, args.paths):
        print(ui("tb_written", rel=rel))
    return 0


if __name__ == "__main__":
    sys.exit(main())
