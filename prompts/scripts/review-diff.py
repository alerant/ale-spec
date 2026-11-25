#!/usr/bin/env python3
"""A validálási kör kódreview-jának bemenete: a ciklus diffje egy fájlba, a keret fájljai nélkül.

Miért kell: a reviewer a ciklus diffjét kapja, és a „terven kívüli” ítéletet ehhez méri. A
keret telepítőjének fájljai (az `alespec-install.json`-ok `files` listái, a `conventions.md`,
a `.alespec-*/` mappák a `.alespec-hooks/` és a `.alespec-plugins/` kivételével) nem a ciklus munkái — a lista
fájlokból jön, ezért nem a modell rakja össze egy `git diff` sorba, hanem ez a script
(`framework_files.py`). A diff a fájlba megy, nem a kimenetre: a fő kontextusba sem kerül.

  review-diff.py --target <ág> --out <…/round-NN/review-input/review.diff>
                 [--since <rev>] [--exclude <minta>]…

  --target   a fő ág (a `conventions.md` Merge stratégiájának célága); a diff alapja a célág és
             a `HEAD` merge-bázisa, a másik oldala a MUNKAFA — a követett fájlok és a nem
             gitignore-olt új fájlok —, így a javító hurok commitolatlan javításai is benne vannak;
  --since    gyors körben a javítás diffje: az alap ez a revízió (a kör pillanatképe — a
             `scope-before.json` `stash`, ennek híján `head` értéke), nem a merge-bázis;
  --exclude  a `conventions.md`-ben generáltként megnevezett könyvtárak (`dist/`, `build/` …),
             ismételhető; a `specs/`, a `*.lock`, a `package-lock.json` és a `.gitignore` fájlok
             mindig kimaradnak (a `.gitignore` nem kód — egy tesztfutás termékének kizárása nem
             terven kívüli kódváltozás);
  --out      a diff fájlja egy `review-input/` mappában — a mappa elrejti magát a git elől
             (`.gitignore` = `*`): nem commitolódik, a commitokból újra előállítható.

Kimenet: egy összesítő sor (a fájlok száma a diffben, a kimaradt keretfájlok és a többi
kimaradt fájl száma) — ez kerül a review fejlécébe; olvashatatlan nyilvántartásnál
figyelmeztetés. Kilépő kód: 0 = kész (üres diffnél is) · 2 = nincs git, ismeretlen
`--target` / `--since`, rossz `--out`, vagy a git hibája.
"""
import argparse
import fnmatch
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import ui  # noqa: E402
import framework_files as ff  # noqa: E402

OUT_DIR_NAME = "review-input"
ALWAYS_EXCLUDED = ("specs/",)
LOCK_PATTERNS = ("*.lock", "package-lock.json", ".gitignore")
CHUNK = 200


def git(*args, env=None):
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", env=env, timeout=300)
    except (OSError, subprocess.SubprocessError):
        return None


def rev(ref):
    r = git("rev-parse", "--verify", "-q", f"{ref}^{{commit}}")
    return r.stdout.strip() if r is not None and r.returncode == 0 else None


def matches(path, pattern):
    """Egy `--exclude` minta: mappa (`dist/`, `dist/**`), fájl vagy `fnmatch`-minta."""
    pattern = pattern.strip().replace("\\", "/")
    pattern = pattern[2:] if pattern.startswith("./") else pattern
    if pattern.endswith("/**"):
        pattern = pattern[:-2]
    if not pattern:
        return False
    if pattern.endswith("/"):
        return path.startswith(pattern)
    return path == pattern or path.startswith(pattern + "/") or fnmatch.fnmatchcase(path, pattern)


def other_excluded(path, patterns):
    name = path.rsplit("/", 1)[-1]
    return (path.startswith(ALWAYS_EXCLUDED) or any(fnmatch.fnmatchcase(name, p) for p in LOCK_PATTERNS)
            or any(matches(path, p) for p in patterns))


def main():
    ap = argparse.ArgumentParser(description=ui("rdf_h_desc"))
    ap.add_argument("--target", required=True, help=ui("rdf_h_target"))
    ap.add_argument("--out", required=True, help=ui("rdf_h_out"))
    ap.add_argument("--since", help=ui("rdf_h_since"))
    ap.add_argument("--exclude", action="append", default=[], help=ui("rdf_h_exclude"))
    args = ap.parse_args()

    top = git("rev-parse", "--show-toplevel")
    if top is None or top.returncode != 0:
        print(ui("rdf_no_git"), file=sys.stderr)
        return 2
    root = Path(top.stdout.strip())
    out = Path(args.out)
    if out.parent.name != OUT_DIR_NAME:
        print(ui("rdf_bad_out", out=args.out, folder=OUT_DIR_NAME), file=sys.stderr)
        return 2
    target = rev(args.target)
    if not target:
        print(ui("rdf_bad_target", target=args.target), file=sys.stderr)
        return 2
    if args.since:
        base = rev(args.since)
        if not base:
            print(ui("rdf_bad_since", since=args.since), file=sys.stderr)
            return 2
    else:
        mb = git("merge-base", target, "HEAD")
        base = mb.stdout.strip() if mb is not None and mb.returncode == 0 else ""
        if not base:
            print(ui("rdf_bad_target", target=args.target), file=sys.stderr)
            return 2

    tree = ff.worktree_tree(root, skip=ALWAYS_EXCLUDED)
    if not tree:
        print(ui("rdf_diff_failed", v1="write-tree"), file=sys.stderr)
        return 2
    frame = ff.FrameworkFiles(root, revs=("HEAD", target, base))
    for where in frame.warnings:
        print(ui("rdf_registry_unreadable", v1=where), file=sys.stderr)

    names = git("-C", str(root), "diff", "--name-only", "--no-renames", "-z", base, tree)
    if names is None or names.returncode != 0:
        print(ui("rdf_diff_failed", v1=(names.stderr if names else "").strip()[-300:]), file=sys.stderr)
        return 2
    kept, framework, other = [], 0, 0
    for path in (p for p in names.stdout.split("\0") if p):
        if frame.excluded(path):
            framework += 1
        elif other_excluded(path, args.exclude):
            other += 1
        else:
            kept.append(path)

    env = dict(os.environ, GIT_LITERAL_PATHSPECS="1")
    parts = []
    for i in range(0, len(kept), CHUNK):
        r = git("-C", str(root), "diff", "--no-renames", "--no-color", "--no-ext-diff", base, tree,
                "--", *kept[i:i + CHUNK], env=env)
        if r is None or r.returncode != 0:
            print(ui("rdf_diff_failed", v1=(r.stderr if r else "").strip()[-300:]), file=sys.stderr)
            return 2
        parts.append(r.stdout)

    out.parent.mkdir(parents=True, exist_ok=True)
    (out.parent / ".gitignore").write_text("*\n", encoding="utf-8")
    out.write_text("".join(parts), encoding="utf-8")
    print(ui("rdf_summary", files=len(kept), framework=framework, other=other, out=out.as_posix(),
             base=base[:12]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
