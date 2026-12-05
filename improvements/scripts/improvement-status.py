#!/usr/bin/env python3
"""A keret fejlesztési köreinek állapot-táblája: az `improvements/improvement-status.md` generálása.

Források, elsőbbségi sorrendben:
  1. a kör listájának fejléce, ha az új, gépileg olvasható alakú — magyarul vagy angolul (a kör
     nyelvét az első fejlécsor mezőneve rögzíti):
       > **Állapot:** `<státusz>` (<ÉÉÉÉ-HH-NN>) — <szabad megjegyzés>     (angolul: `Status:`)
       > **Branch:** `<ág>`
     A státusz magyar vagy angol értéke egyaránt érvényes (`STATUS_PAIRS`); a tábla az angol
     alakot mutatja.
  2. a rögzített történeti tábla (`improvements/improvement-history.json`) — a régi
     (szabad szövegű) fejlécű, lezárt körökhöz; a régi fejlécet a script nem értelmezi;
  3. a git: a kezdet (a lista fájlját létrehozó commit, áthelyezésen át követve), a merge (az első fő-ági
     commit, amely az ág csúcsát tartalmazza — csak `Master merge kész` státusznál),
     a release (az első `v*` címke, amely a merge commitot tartalmazza).

A körök listái az `improvements/improvement-cycles/` mappában állnak: `improve-listNN[.M].md`
(sorszámozott körök) és `bugfix-<ÉÉÉÉ-HH-NN>-<slug>.md` (hibajavítások — külön részben,
dátum szerint, sorszám nélkül). A spec-kit átvétel körei (`list-speckit-0N`) a
`spec-kit-analysis/improvement-cycles/` almappában állnak, és a tábla külön részében jelennek
meg; náluk a `Vázlat` állapot is érvényes (a specifikáció előtti vázlat).

A tábla nem tartalmaz generálási időbélyeget: a `--check` csak tartalmi eltérésre bukik.

Figyelmeztetés (nem hiba, a kilépő kódot nem érinti):
  - `Master merge kész`, de az ág csúcsa nincs a fő ágban;
  - `Végrehajtásra kész`, de a `-tasks.md` végrehajtási szakaszában már van pipa;
  - `Végrehajtás alatt`, de a végrehajtási szakasz minden tétele pipált.

Használat:
  improvement-status.py                 # a tábla újragenerálása (írja a fájlt)
  improvement-status.py --check         # összevetés a meglévő fájllal, nem ír
  improvement-status.py --stdout        # a tábla a kimenetre, nem ír
  improvement-status.py --root <repó>   # a repó gyökere (alap: a szkript helyéből)
  improvement-status.py --main <ág>     # a fő ág neve (alap: main)

Kilépő kód: 0 = rendben (vagy megírva), 1 = `--check`: a fájl elavult vagy hiányzik,
2 = használati vagy adathiba (ismeretlen státusz, hibás történeti tábla, git nélkül).

REPÓ-KARBANTARTÓ eszköz: a célprojektbe NEM települ.
"""
import argparse
from datetime import date
import json
import re
import subprocess
import sys
from pathlib import Path

# a kör öt státusza sorrendben: (magyar, angol) — a tábla és a kapuk az angol alakkal számolnak
STATUS_PAIRS = [("Specifikáció alatt", "In specification"),
                ("Végrehajtásra kész", "Ready for implementation"),
                ("Végrehajtás alatt", "In implementation"),
                ("Végrehajtás kész", "Implementation done"),
                ("Master merge kész", "Merged to main")]
DRAFT_PAIR = ("Vázlat", "Draft")
STATUSES = [en for _, en in STATUS_PAIRS]
MERGED = "Merged to main"
DRAFT = "Draft"
CANON = {hu: en for hu, en in STATUS_PAIRS + [DRAFT_PAIR]}
CANON.update({en: en for _, en in STATUS_PAIRS + [DRAFT_PAIR]})


def canon(status):
    """A státusz angol alakja (a magyar és az angol érték egyaránt); ismeretlennél None."""
    return CANON.get(status)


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
    """`improve-list.md` → list1; `improve-list20.1.md` → list20.1. Rendezési kulcs: (20, 1)."""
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
    """A hibajavító listák (`bugfix-<dátum>-<slug>.md`) dátum, majd név szerint."""
    out = []
    for p in (root / CYCLES_REL).glob("bugfix-*.md"):
        if p.name.endswith(BUGFIX_EXCLUDE):
            continue
        m = BUGFIX_RE.match(p.name)
        if m:
            out.append((m.group(1), p.stem, p))
    return sorted(out)


def speckit_files(root):
    """A spec-kit átvétel körei (`improve-list-speckit-0N.md`) sorszám szerint."""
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
    """Az új alakú fejléc (státusz, dátum, megjegyzés, branch) — vagy None."""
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
        raise DataError(f"{path.name}: ismeretlen státusz a fejlécben: `{status[0]}` "
                        f"(megengedett: {', '.join(f'{hu[a]} / {a}' for a in allowed)})")
    return {"status": value, "date": status[1], "note": status[2], "branch": branch,
            "raw_status": status[0]}


def load_history(root):
    p = root / HISTORY_REL
    if not p.is_file():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise DataError(f"{HISTORY_REL}: hibás JSON — {e}")
    rounds = data.get("rounds", {})
    for key, row in rounds.items():
        if canon(row.get("status")) not in STATUSES:
            raise DataError(f"{HISTORY_REL}: `{key}`: ismeretlen státusz `{row.get('status')}`")
        row["status"] = canon(row["status"])
    return rounds


class Git:
    def __init__(self, root, main):
        self.root = root
        self.main = main
        if git(root, "rev-parse", "--verify", "--quiet", main, check=False).returncode != 0:
            raise DataError(f"a fő ág (`{main}`) nem található")
        self.root_commits = set(git(root, "rev-list", "--max-parents=0", main).stdout.split())
        self.main_line = git(root, "rev-list", "--first-parent", "--reverse", main).stdout.split()
        self.tags = []  # (verzió-kulcs, címke) — verzió szerint rendezve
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
        # --follow: a `git mv` utáni útvonalon is a valódi létrehozó commitot adja; a még
        # commitolatlan (staged) áthelyezésnél a régi útvonalon keres, hogy a tábla a
        # commit előtt és után ugyanaz legyen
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
    """A `-tasks.md` végrehajtási szakaszának (pipált, összes) tételszáma — vagy None."""
    tasks = list_path.with_name(list_path.stem + "-tasks.md")
    if not tasks.is_file():
        return None
    in_exec = False
    done = total = 0
    for line in tasks.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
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
            raise DataError(f"{rel}: nincs új alakú fejléc, és a történeti táblában sincs `{key}` sor")

        # kezdet: a fájlt létrehozó commit — a git-történet kezdete előtti körnél nem ismert
        start = (hist or {}).get("start") if not header else None
        if not start:
            c = g.created(rel)
            if c:
                start = g.date(c) if c not in g.root_commits else "—"
            elif not g.in_head(rel):
                # új, még nem commitolt lista: a kezdete a felvételi commit napja, azaz ma —
                # így a felvételi commitban generált tábla a commit után is naprakész
                start = date.today().isoformat()
            else:
                start = "—"

        merge = release = "—"
        if src["status"] == MERGED:
            tip = g.resolve(branch) if branch else (g.resolve(commit) if commit else None)
            if tip is None:
                warnings.append(f"{key}: `{MERGED}`, de az ág / commit nem található "
                                f"(`{branch or commit}`)")
            else:
                mc = g.first_main_containing(tip)
                if mc is None:
                    warnings.append(f"{key}: `{MERGED}`, de az ág csúcsa (`{branch or commit}`) "
                                    f"nincs a `{main}` ágban")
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
                warnings.append(f"{key}: a fejléc `Végrehajtásra kész`, de a `-tasks.md` végrehajtási "
                                f"szakaszában már {ex[0]} pipa áll — elavult fejléc?")
            if ex and src["status"] == "In implementation" and ex[0] == ex[1]:
                warnings.append(f"{key}: a fejléc `Végrehajtás alatt`, de a végrehajtási szakasz "
                                f"minden tétele pipált — elavult fejléc?")

        status = f"`{src['status']}`" + (f" ({src['date']})" if src.get("date") else "")
        # a tábla az `improvements/` gyökerében áll: a link a listához onnan relatív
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
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    ap.add_argument("--main", default="main")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--stdout", action="store_true")
    args = ap.parse_args()
    root = Path(args.root).resolve()

    try:
        rows, bugfix_rows, speckit_rows, warnings = build(root, args.main)
    except DataError as e:
        print(f"HIBA: {e}", file=sys.stderr)
        return 2
    text = render(rows, bugfix_rows, speckit_rows)
    for w in warnings:
        print(f"FIGYELMEZTETÉS: {w}", file=sys.stderr)

    out = root / OUT_REL
    if args.stdout:
        sys.stdout.write(text)
        return 0
    if args.check:
        if not out.is_file():
            print(f"ELAVULT: {OUT_REL} hiányzik — futtasd: improvement-status.py")
            return 1
        if out.read_text(encoding="utf-8") != text:
            print(f"ELAVULT: {OUT_REL} eltér a generálttól — futtasd: improvement-status.py")
            return 1
        print(f"OK: {OUT_REL} naprakész ({len(rows)} kör{f', {len(bugfix_rows)} hibajavítás' if bugfix_rows else ''})")
        return 0
    out.write_text(text, encoding="utf-8")
    print(f"megírva: {OUT_REL} ({len(rows)} kör{f', {len(bugfix_rows)} hibajavítás' if bugfix_rows else ''})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
