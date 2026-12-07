#!/usr/bin/env python3
"""Az `/as-project-setup` ága — determinisztikusan: hova kerül a beállítás változása.

Miért kell: a `conventions.md` (és a beállítás többi fájlja) változása is a projekt
története; PR-es projektben PR-rel kerül a fő ágra, ugyanúgy, mint egy ciklus. Ezért a
beállítás soha nem a fő ágon fut:

  · a munkafa egy ciklus ágán áll (az ág neve `cycle-NN`-t hordoz) → a ciklus ágán marad:
    a változás a ciklus része, a ciklus PR-jével (vagy beolvasztásával) kerül a fő ágra;
  · a fő ágon áll → új ág: `feature/project-setup`, ha a név már foglalt (helyben vagy az
    `origin`-on), `feature/project-setup-2`, `-3` …; a script létrehozza és átvált rá;
  · egy korábbi, még be nem olvasztott `…project-setup…` ágon áll → ott folytatja;
  · más ágon (vagy leválasztott HEAD-en) → STOP: a teendő a fő ágra vagy a ciklus ágára váltás.

A telepítő saját, commitolatlan fájljai (`install_files.py`: a `.alespec-*/` és a `.ci/`
fájljai, a `.gitignore` keret-sorai, a platform-mappa nyilvántartott fájljai) az új (vagy a
folytatott) beállítás-ágon egy `chore: ale-spec install files` commitba kerülnek — a fő ágra
soha; a felhasználó más változásához nem nyúl.

A fő ág neve a `conventions.md` `Fő branch` mezőjéből; ha még nincs `conventions.md` (az
első beállítás), az `origin/HEAD`-ből, különben a `main` / `master` / `develop` / `trunk`
közül az első létező.

Kimenet: egy `SETUP-BRANCH: <ág> (<mód>)` sor — a mód `cycle` · `new` · `continued` ·
`no-vcs` —, utána a magyarázat a projekt nyelvén.

Kilépő kód: 0 = az ág rendben (szükség esetén létrehozva és átváltva) · 1 = STOP (más ág,
leválasztott HEAD, az ág nem hozható létre) · 2 = használati hiba.

Használat (a projekt gyökeréből):

    python3 <platform-scripts-mappa>/setup-branch.py [--conventions conventions.md] [--dry-run]
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))

import install_files  # noqa: E402
from lang_keys import doc, fld, ui  # noqa: E402

SETUP_BASE = "feature/project-setup"
CYCLE_RE = re.compile(r"cycle-\d+(?:\.\d+)?")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def main_branch(conventions):
    try:
        text = Path(conventions).read_text(encoding="utf-8")
    except OSError:
        text = ""
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_main_branch")) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    if m:
        v = re.match(r"[\w./-]+", m.group(1).strip().strip("`"))
        if v and not v.group(0).startswith("_"):
            return v.group(0)
    head = git("symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD").stdout.strip()
    if head.startswith("origin/"):
        return head[len("origin/"):]
    for cand in ("main", "master", "develop", "trunk"):
        if git("rev-parse", "--verify", "--quiet", f"refs/heads/{cand}").returncode == 0:
            return cand
    return "main"


def taken(name):
    return any(git("rev-parse", "--verify", "--quiet", ref).returncode == 0
               for ref in (f"refs/heads/{name}", f"refs/remotes/origin/{name}"))


def free_name():
    if not taken(SETUP_BASE):
        return SETUP_BASE
    n = 2
    while taken(f"{SETUP_BASE}-{n}"):
        n += 1
    return f"{SETUP_BASE}-{n}"


def commit_install_files(dry_run):
    """A telepítő saját fájljai egy commitba az aktuális (beállítás-) ágon."""
    root = git("rev-parse", "--show-toplevel").stdout.strip()
    own, _ = install_files.split_dirty(root)
    if not own:
        return 0
    if dry_run:
        print(ui("sb_install_pending", n=len(own)))
        return 0
    r = git("add", "-A", "--", *own)
    if r.returncode == 0:
        r = git("commit", "-q", "-m", "chore: ale-spec install files", "--", *own)
    if r.returncode != 0:
        print(ui("sb_install_failed", err=(r.stderr or r.stdout).strip()[-300:]))
        return 1
    print(ui("sb_install_committed", n=len(own)))
    return 0


def main():
    ap = argparse.ArgumentParser(description=doc(__doc__.split("\n")[0], "sb_doc"))
    ap.add_argument("--conventions", default="conventions.md")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if git("rev-parse", "--is-inside-work-tree").stdout.strip() != "true":
        print("SETUP-BRANCH: — (no-vcs)")
        print(ui("sb_no_vcs"))
        return 0
    cur = git("symbolic-ref", "--quiet", "--short", "HEAD").stdout.strip()
    if not cur:
        print(ui("sb_detached"))
        return 1
    if CYCLE_RE.search(cur):
        print(f"SETUP-BRANCH: {cur} (cycle)")
        print(ui("sb_cycle", branch=cur))
        return 0
    if "project-setup" in cur:
        print(f"SETUP-BRANCH: {cur} (continued)")
        print(ui("sb_continued", branch=cur))
        return commit_install_files(a.dry_run)
    main_b = main_branch(a.conventions)
    if cur != main_b:
        print(ui("sb_other", branch=cur, main=main_b))
        return 1
    name = free_name()
    if not a.dry_run:
        r = git("switch", "-c", name)
        if r.returncode != 0:
            print(ui("sb_create_failed", branch=name, err=(r.stderr or r.stdout).strip()[-300:]))
            return 1
    print(f"SETUP-BRANCH: {name} (new)")
    print(ui("sb_new", branch=name, main=main_b))
    return commit_install_files(a.dry_run)


if __name__ == "__main__":
    sys.exit(main())
