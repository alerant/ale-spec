#!/usr/bin/env python3
"""A keret fejlesztési köreinek állapot-táblája: a `prompts/improvement-status.md` generálása.

Források, elsőbbségi sorrendben:
  1. a kör listájának fejléce, ha az új, gépileg olvasható alakú:
       > **Állapot:** `<státusz>` (<ÉÉÉÉ-HH-NN>) — <szabad megjegyzés>
       > **Branch:** `<ág>`
  2. a rögzített történeti tábla (`prompts/improvement-history.json`) — a régi
     (szabad szövegű) fejlécű, lezárt körökhöz; a régi fejlécet a script nem értelmezi;
  3. a git: a kezdet (a lista fájlját létrehozó commit), a merge (az első fő-ági
     commit, amely az ág csúcsát tartalmazza — csak `Master merge kész` státusznál),
     a release (az első `v*` címke, amely a merge commitot tartalmazza).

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
import json
import re
import subprocess
import sys
from pathlib import Path

STATUSES = ["Specifikáció alatt", "Végrehajtásra kész", "Végrehajtás alatt",
            "Végrehajtás kész", "Master merge kész"]
MERGED = "Master merge kész"

STATUS_RE = re.compile(r"^>\s*\*\*Állapot:\*\*[ \t]*`([^`]+)`\s*\((\d{4}-\d{2}-\d{2})\)\s*(?:—\s*(.*?))?\s*$")
BRANCH_RE = re.compile(r"^>\s*\*\*Branch:\*\*[ \t]*`([^`]+)`\s*$")
LIST_RE = re.compile(r"^improve-list(\d+(?:\.\d+)?)?\.md$")
HEADER_LINES = 12

OUT_REL = "prompts/improvement-status.md"
HISTORY_REL = "prompts/improvement-history.json"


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
    for p in (root / "prompts").glob("improve-list*.md"):
        k = round_key(p.name)
        if k:
            out.append((k[1], k[0], p))
    return sorted(out)


def title_of(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return "—"


def parse_header(path):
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
    if status[0] not in STATUSES:
        raise DataError(f"{path.name}: ismeretlen státusz a fejlécben: `{status[0]}` "
                        f"(megengedett: {', '.join(STATUSES)})")
    return {"status": status[0], "date": status[1], "note": status[2], "branch": branch}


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
        if row.get("status") not in STATUSES:
            raise DataError(f"{HISTORY_REL}: `{key}`: ismeretlen státusz `{row.get('status')}`")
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
        out = git(self.root, "log", "--diff-filter=A", "--format=%H", "--", rel).stdout.split()
        return out[-1] if out else None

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
    rows, warnings = [], []
    for _, key, path in list_files(root):
        rel = path.relative_to(root).as_posix()
        header = parse_header(path)
        hist = history.get(key)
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
            start = g.date(c) if c and c not in g.root_commits else "—"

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
                        merge += " *(git-kezdet)*"
                    t = g.first_tag_containing(mc)
                    if t:
                        release = f"`{t[0]}` ({t[1]})"

        if header:
            ex = tasks_execution_state(path)
            if ex and src["status"] == "Végrehajtásra kész" and ex[0] > 0:
                warnings.append(f"{key}: a fejléc `Végrehajtásra kész`, de a `-tasks.md` végrehajtási "
                                f"szakaszában már {ex[0]} pipa áll — elavult fejléc?")
            if ex and src["status"] == "Végrehajtás alatt" and ex[0] == ex[1]:
                warnings.append(f"{key}: a fejléc `Végrehajtás alatt`, de a végrehajtási szakasz "
                                f"minden tétele pipált — elavult fejléc?")

        status = f"`{src['status']}`" + (f" ({src['date']})" if src.get("date") else "")
        rows.append([f"[`{key}`]({path.name})", title_of(path), status,
                     f"`{branch}`" if branch else "—", start, merge, release,
                     src.get("note") or "—"])
    return rows, warnings


def cell(s):
    return s.replace("|", "\\|").replace("\n", " ")


def render(rows):
    out = [
        "# A keret fejlesztési köreinek állapota",
        "",
        "> **Generált fájl — kézzel ne szerkeszd.** Írója: `prompts/scripts/improvement-status.py`;",
        "> ellenőrzés: `improvement-status.py --check`. A folyamat leírása: `framework-development.md`.",
        "",
        "| kör | cím | státusz | branch | kezdet | merge | release | megjegyzés |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        out.append("| " + " | ".join(cell(c) for c in r) + " |")
    out += [
        "",
        "**Jelmagyarázat.**",
        "",
        "- **státusz** — a kör listájának fejlécéből (``> **Állapot:** `<státusz>` (<dátum>) — <megjegyzés>``);"
        " a régi, szabad szövegű fejlécű körökét a `prompts/improvement-history.json` rögzíti."
        " Az öt érték: " + " → ".join(f"`{s}`" for s in STATUSES) + ".",
        "- **branch** — a kör ága (a fejléc `Branch:` sorából vagy a történeti táblából); `—`, ha a kör nem saját ágon futott.",
        "- **kezdet** — a lista fájlját létrehozó commit dátuma; `—`, ha a fájl a git-történet kezdete"
        " (az init commit) előtt keletkezett, és dátumot sem a lista, sem a történeti tábla nem nevez meg.",
        "- **merge** — csak `Master merge kész` státusznál: az első fő-ági commit, amely a kör ágának csúcsát"
        " (saját ág nélkül a záró commitját) tartalmazza. *(git-kezdet)*: a kör a git-történet kezdete előtt"
        " zárult — a tényleges beolvasztás korábbi, a git csak az init commitot ismeri.",
        "- **release** — az első `v*` címke, amely a merge commitot tartalmazza, a címke dátumával;"
        " `—`: beolvasztva, de még kiadatlan (vagy nincs beolvasztva).",
        "- **megjegyzés** — a fejléc szabad megjegyzése (a régi köröknél a történeti tábláé).",
        "",
    ]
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
        rows, warnings = build(root, args.main)
    except DataError as e:
        print(f"HIBA: {e}", file=sys.stderr)
        return 2
    text = render(rows)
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
        print(f"OK: {OUT_REL} naprakész ({len(rows)} kör)")
        return 0
    out.write_text(text, encoding="utf-8")
    print(f"megírva: {OUT_REL} ({len(rows)} kör)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
