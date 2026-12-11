#!/usr/bin/env python3
"""Status table of the framework's development rounds: generates `improvements/improvement-status.md`.

Sources, in order of precedence:
  1. the header of the round's list, if it has the new, machine-readable form — in Hungarian or in
     English (the round's language is fixed by the field name of the first header line):
       > **Status:** `<status>` (<YYYY-MM-DD>) — <free note>     (in Hungarian: `Állapot:`)
       > **Branch:** `<branch>`
     The Hungarian and the English value of the status are equally valid (`STATUS_PAIRS`); the
     table shows the English form.
  2. the recorded history table (`improvements/improvement-history.json`) — for the closed rounds
     with an old (free-text) header; the script does not parse the old header;
  3. git: the start (the commit that created the list file, followed across renames), the merge
     (the first main-line commit that contains the branch tip — only for the `Merged to main`
     status), the release (the first `v*` tag that contains the merge commit).

The round lists live in the `improvements/improvement-cycles/` folder: `improve-listNN[.M].md`
(numbered rounds) and `bugfix-<YYYY-MM-DD>-<slug>.md` (bug fixes — in a separate part, by date,
without a number). The rounds of the spec-kit adoption (`list-speckit-0N`) live in the
`spec-kit-analysis/improvement-cycles/` subfolder and appear in a separate part of the table;
for them the `Draft` status is also valid (the draft before the specification).

The table carries no generation timestamp: `--check` fails only on a difference in content.

Warnings (not errors, they do not affect the exit code):
  - `Merged to main`, but the branch tip is not on the main branch;
  - `Ready for implementation`, but the execution section of the `-tasks.md` already has a tick;
  - `In implementation`, but every item of the execution section is ticked.

Usage:
  improvement-status.py                 # regenerate the table (writes the file)
  improvement-status.py --check         # compare with the existing file, do not write
  improvement-status.py --stdout        # the table to stdout, do not write
  improvement-status.py --root <repo>   # the repository root (default: from the script's location)
  improvement-status.py --main <branch> # the name of the main branch (default: main)

Exit code: 0 = fine (or written), 1 = `--check`: the file is outdated or missing,
2 = usage or data error (unknown status, broken history table, no git).

REPOSITORY-MAINTAINER tool: it is NOT installed into the target project.
"""
import argparse
from datetime import date
import json
import re
import subprocess
import sys
from pathlib import Path

# the round's five statuses in order: (Hungarian, English) — the table and the gates count with the
# English form; the Hungarian half is round vocabulary, read from Hungarian lists
STATUS_PAIRS = [("Specifikáció alatt", "In specification"),
                ("Végrehajtásra kész", "Ready for implementation"),
                ("Végrehajtás alatt", "In implementation"),
                ("Végrehajtás kész", "Implementation done"),
                ("Master merge kész", "Merged to main")]
DRAFT_PAIR = ("Vázlat", "Draft")  # Hungarian round vocabulary, read from the list
STATUSES = [en for _, en in STATUS_PAIRS]
MERGED = "Merged to main"
DRAFT = "Draft"
CANON = {hu: en for hu, en in STATUS_PAIRS + [DRAFT_PAIR]}
CANON.update({en: en for _, en in STATUS_PAIRS + [DRAFT_PAIR]})


def canon(status):
    """The English form of the status (for the Hungarian and the English value alike); None if unknown."""
    return CANON.get(status)


# Hungarian round vocabulary (`Állapot:`), read from the list next to its English pair
STATUS_RE = re.compile(r"^>\s*\*\*(?:Állapot|Status):\*\*[ \t]*`([^`]+)`\s*\((\d{4}-\d{2}-\d{2})\)\s*(?:—\s*(.*?))?\s*$")
BRANCH_RE = re.compile(r"^>\s*\*\*Branch:\*\*[ \t]*`([^`]+)`\s*$")
LIST_RE = re.compile(r"^improve-list(\d+(?:\.\d+)?)?\.md$")
BUGFIX_RE = re.compile(r"^bugfix-(\d{4}-\d{2}-\d{2})-([a-z0-9-]+?)\.md$")
SPECKIT_RE = re.compile(r"^improve-list-speckit-(\d{2})\.md$")
BUGFIX_EXCLUDE = ("-tasks.md", "-validation.md", "-notes.md")
HEADER_LINES = 12

CYCLES_REL = "improvements/improvement-cycles"
SPECKIT_REL = "improvements/improvement-cycles/spec-kit-analysis/improvement-cycles"
OUT_REL = "improvements/improvement-status.md"
HISTORY_REL = "improvements/improvement-history.json"


class DataError(Exception):
    pass


def git(root, *args, check=True):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise DataError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


def round_key(name):
    """`improve-list.md` → list1; `improve-list20.1.md` → list20.1. Sort key: (20, 1)."""
    m = LIST_RE.match(name)
    if not m:
        return None
    num = m.group(1) or "1"
    parts = tuple(int(p) for p in num.split("."))
    return f"list{num}", parts + (0,) * (2 - len(parts))


def list_files(root):
    out = []
    for p in (root / CYCLES_REL).glob("improve-list*.md"):
        k = round_key(p.name)
        if k:
            out.append((k[1], k[0], p))
    return sorted(out)


def bugfix_files(root):
    """The bug-fix lists (`bugfix-<date>-<slug>.md`) by date, then by name."""
    out = []
    for p in (root / CYCLES_REL).glob("bugfix-*.md"):
        if p.name.endswith(BUGFIX_EXCLUDE):
            continue
        m = BUGFIX_RE.match(p.name)
        if m:
            out.append((m.group(1), p.stem, p))
    return sorted(out)


def speckit_files(root):
    """The rounds of the spec-kit adoption (`improve-list-speckit-0N.md`) by number."""
    out = []
    for p in (root / SPECKIT_REL).glob("improve-list-speckit-*.md"):
        m = SPECKIT_RE.match(p.name)
        if m:
            out.append((m.group(1), f"list-speckit-{m.group(1)}", p))
    return sorted(out)


def title_of(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return "—"


def parse_header(path, allowed=STATUSES):
    """The new-form header (status, date, note, branch) — or None."""
    lines = path.read_text(encoding="utf-8").splitlines()[:HEADER_LINES]
    status = branch = None
    for line in lines:
        m = STATUS_RE.match(line)
        if m and status is None:
            status = (m.group(1), m.group(2), (m.group(3) or "").strip())
        b = BRANCH_RE.match(line)
        if b and branch is None:
            branch = b.group(1)
    if status is None:
        return None
    value = canon(status[0])
    if value not in allowed:
        hu = {en: hu for hu, en in STATUS_PAIRS + [DRAFT_PAIR]}
        raise DataError(f"{path.name}: unknown status in the header: `{status[0]}` "
                        f"(allowed: {', '.join(f'{hu[a]} / {a}' for a in allowed)})")
    return {"status": value, "date": status[1], "note": status[2], "branch": branch,
            "raw_status": status[0]}


def load_history(root):
    p = root / HISTORY_REL
    if not p.is_file():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise DataError(f"{HISTORY_REL}: invalid JSON — {e}")
    rounds = data.get("rounds", {})
    for key, row in rounds.items():
        if canon(row.get("status")) not in STATUSES:
            raise DataError(f"{HISTORY_REL}: `{key}`: unknown status `{row.get('status')}`")
        row["status"] = canon(row["status"])
    return rounds


class Git:
    def __init__(self, root, main):
        self.root = root
        self.main = main
        if git(root, "rev-parse", "--verify", "--quiet", main, check=False).returncode != 0:
            raise DataError(f"the main branch (`{main}`) was not found")
        self.root_commits = set(git(root, "rev-list", "--max-parents=0", main).stdout.split())
        self.main_line = git(root, "rev-list", "--first-parent", "--reverse", main).stdout.split()
        self.tags = []  # (version key, tag) — sorted by version
        for t in git(root, "tag", "-l", "v*").stdout.split():
            m = re.match(r"^v(\d+)\.(\d+)\.(\d+)$", t)
            if m:
                self.tags.append((tuple(int(x) for x in m.groups()), t))
        self.tags.sort()

    def resolve(self, ref):
        r = git(self.root, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}", check=False)
        if r.returncode == 0:
            return r.stdout.strip()
        r = git(self.root, "rev-parse", "--verify", "--quiet", f"origin/{ref}^{{commit}}", check=False)
        return r.stdout.strip() if r.returncode == 0 else None

    def is_ancestor(self, a, b):
        return git(self.root, "merge-base", "--is-ancestor", a, b, check=False).returncode == 0

    def date(self, commit):
        return git(self.root, "log", "-1", "--format=%ad", "--date=short", commit).stdout.strip()

    def short(self, commit):
        return git(self.root, "rev-parse", "--short=7", commit).stdout.strip()

    def created(self, rel):
        # --follow: gives the real creating commit on the path after a `git mv` too; for a rename
        # not committed yet (staged) it searches on the old path, so that the table is the same
        # before and after the commit
        for path in (rel, self.staged_renames().get(rel)):
            if not path:
                continue
            out = git(self.root, "log", "--follow", "--diff-filter=A", "--format=%H",
                      "--", path).stdout.split()
            if out:
                return out[-1]
        return None

    def in_head(self, rel):
        return git(self.root, "cat-file", "-e", f"HEAD:{rel}", check=False).returncode == 0

    def staged_renames(self):
        if not hasattr(self, "_renames"):
            self._renames = {}
            r = git(self.root, "diff", "--cached", "--name-status", "-M", "HEAD", check=False)
            for line in r.stdout.splitlines():
                parts = line.split("\t")
                if len(parts) == 3 and parts[0].startswith("R"):
                    self._renames[parts[2]] = parts[1]
        return self._renames

    def first_main_containing(self, commit):
        if not self.is_ancestor(commit, self.main):
            return None
        for c in self.main_line:
            if self.is_ancestor(commit, c):
                return c
        return None

    def first_tag_containing(self, commit):
        for _, t in self.tags:
            if self.is_ancestor(commit, t):
                return t, git(self.root, "log", "-1", "--format=%ad", "--date=short", t).stdout.strip()
        return None


def tasks_execution_state(list_path):
    """The (ticked, total) item count of the execution section of the `-tasks.md` — or None."""
    tasks = list_path.with_name(list_path.stem + "-tasks.md")
    if not tasks.is_file():
        return None
    in_exec = False
    done = total = 0
    for line in tasks.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            # Hungarian round vocabulary (section title), read from the list next to its English pair
            in_exec = "Végrehajtás" in line or "Execution" in line
            continue
        if in_exec:
            m = re.match(r"^\s*- \[([ xX])\]", line)
            if m:
                total += 1
                done += m.group(1) != " "
    return (done, total) if total else None


def build(root, main):
    g = Git(root, main)
    history = load_history(root)
    rows, bugfix_rows, speckit_rows, warnings = [], [], [], []
    entries = [(rows, key, path, history.get(key)) for _, key, path in list_files(root)]
    entries += [(bugfix_rows, key, path, None) for _, key, path in bugfix_files(root)]
    entries += [(speckit_rows, key, path, None) for _, key, path in speckit_files(root)]
    for target, key, path, hist in entries:
        rel = path.relative_to(root).as_posix()
        speckit = target is speckit_rows
        header = parse_header(path, [DRAFT] + STATUSES if speckit else STATUSES)
        if header:
            src = header
            branch, commit = header["branch"], None
        elif hist:
            src = {"status": hist["status"], "date": hist.get("date"), "note": hist.get("note", ""),
                   "branch": hist.get("branch")}
            branch, commit = hist.get("branch"), hist.get("commit")
        else:
            raise DataError(f"{rel}: no new-form header, and no `{key}` row in the history table either")

        # start: the commit that created the file — unknown for a round before the start of the git history
        start = (hist or {}).get("start") if not header else None
        if not start:
            c = g.created(rel)
            if c:
                start = g.date(c) if c not in g.root_commits else "—"
            elif not g.in_head(rel):
                # a new list not committed yet: its start is the day of the intake commit, i.e. today —
                # so the table generated in the intake commit is up to date after the commit too
                start = date.today().isoformat()
            else:
                start = "—"

        merge = release = "—"
        if src["status"] == MERGED:
            tip = g.resolve(branch) if branch else (g.resolve(commit) if commit else None)
            if tip is None:
                warnings.append(f"{key}: `{MERGED}`, but the branch / commit was not found "
                                f"(`{branch or commit}`)")
            else:
                mc = g.first_main_containing(tip)
                if mc is None:
                    warnings.append(f"{key}: `{MERGED}`, but the branch tip (`{branch or commit}`) "
                                    f"is not on the `{main}` branch")
                else:
                    merge = f"{g.date(mc)} `{g.short(mc)}`"
                    if mc in g.root_commits:
                        merge += " *(git start)*"
                    t = g.first_tag_containing(mc)
                    if t:
                        release = f"`{t[0]}` ({t[1]})"

        if header:
            ex = tasks_execution_state(path)
            if ex and src["status"] == "Ready for implementation" and ex[0] > 0:
                warnings.append(f"{key}: the header is `{header['raw_status']}`, but the execution section "
                                f"of the `-tasks.md` already has {ex[0]} tick(s) — outdated header?")
            if ex and src["status"] == "In implementation" and ex[0] == ex[1]:
                warnings.append(f"{key}: the header is `{header['raw_status']}`, but every item of the "
                                f"execution section is ticked — outdated header?")

        status = f"`{src['status']}`" + (f" ({src['date']})" if src.get("date") else "")
        # the table lives in the root of `improvements/`: the link to the list is relative to it
        link = path.relative_to(root / "improvements").as_posix()
        target.append([f"[`{key}`]({link})", title_of(path), status,
                       f"`{branch}`" if branch else "—", start, merge, release,
                       src.get("note") or "—"])
    return rows, bugfix_rows, speckit_rows, warnings


def cell(s):
    return s.replace("|", "\\|").replace("\n", " ")


def render(rows, bugfix_rows=(), speckit_rows=()):
    head = "| {} | title | status | branch | start | merge | release | note |"
    rule = "|---|---|---|---|---|---|---|---|"
    out = [
        "# Framework improvement rounds — status",
        "",
        "> **Generated file — do not edit by hand.** Written by `improvements/scripts/improvement-status.py`;",
        "> check: `improvement-status.py --check`. The process: `improvements/framework-development.md`.",
        "",
        head.format("round"),
        rule,
    ]
    for r in rows:
        out.append("| " + " | ".join(cell(c) for c in r) + " |")
    if bugfix_rows:
        out += ["", "## Bug fixes", "", head.format("fix"), rule]
        for r in bugfix_rows:
            out.append("| " + " | ".join(cell(c) for c in r) + " |")
    if speckit_rows:
        out += ["", "## spec-kit adoption", "", head.format("round"), rule]
        for r in speckit_rows:
            out.append("| " + " | ".join(cell(c) for c in r) + " |")
    out += [
        "",
        "**Legend.**",
        "",
        "- **status** — from the header of the round's list (``> **Status:** `<status>` (<date>) — <note>``,"
        " in a Hungarian list ``> **Állapot:** …``; a Hungarian status is shown as its English pair);"
        " for old rounds with a free-text header, `improvements/improvement-history.json` records it."
        " The five values: " + " → ".join(f"`{s}`" for s in STATUSES) + ".",
        "- **branch** — the round's branch (from the header's `Branch:` line or the history table); `—` if the"
        " round did not run on its own branch.",
        "- **start** — the date of the commit that created the list file; `—` if the file predates the start of"
        " the git history (the init commit) and neither the list nor the history table names a date.",
        "- **merge** — only for `Merged to main`: the first main-line commit that contains the tip of the round's"
        " branch (without an own branch, its closing commit). *(git start)*: the round closed before the git"
        " history began — the actual merge is earlier, git only knows the init commit.",
        "- **release** — the first `v*` tag that contains the merge commit, with the tag's date;"
        " `—`: merged but not yet released (or not merged).",
        "- **note** — the free-text note of the header (for old rounds, the history table's).",
    ]
    if bugfix_rows:
        out.append("- **Bug fixes** — the `bugfix-<date>-<slug>.md` lists, by date; they get no number, the"
                   " columns mean the same.")
    if speckit_rows:
        out.append("- **spec-kit adoption** — the `spec-kit-analysis/improvement-cycles/improve-list-speckit-0N.md`"
                   " rounds; `spec-kit-analysis/prompt.md` drives them, the shared branch is `speckit-adoption`."
                   " Here `Draft` is also a valid status (before the specification).")
    out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]),
                    help="the repository root (default: from the script's location)")
    ap.add_argument("--main", default="main", help="the name of the main branch (default: main)")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true",
                      help="compare with the existing file, do not write (exit 1 if outdated)")
    mode.add_argument("--stdout", action="store_true", help="print the table to stdout, do not write")
    args = ap.parse_args()
    root = Path(args.root).resolve()

    try:
        rows, bugfix_rows, speckit_rows, warnings = build(root, args.main)
    except DataError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    text = render(rows, bugfix_rows, speckit_rows)
    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)

    out = root / OUT_REL
    counts = f"{len(rows)} round{'s' if len(rows) != 1 else ''}" + (
        f", {len(bugfix_rows)} bug fix{'es' if len(bugfix_rows) != 1 else ''}" if bugfix_rows else "")
    if args.stdout:
        sys.stdout.write(text)
        return 0
    if args.check:
        if not out.is_file():
            print(f"OUTDATED: {OUT_REL} is missing — run: improvement-status.py")
            return 1
        if out.read_text(encoding="utf-8") != text:
            print(f"OUTDATED: {OUT_REL} differs from the generated table — run: improvement-status.py")
            return 1
        print(f"OK: {OUT_REL} is up to date ({counts})")
        return 0
    out.write_text(text, encoding="utf-8")
    print(f"written: {OUT_REL} ({counts})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
