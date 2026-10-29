#!/usr/bin/env python3
"""A ciklusazonosító közös olvasója — `cycle-12`, `cycle-12.1` — LLM nélkül.

Miért kell: a futó ciklus elé beszúrt hibajavító ciklus a helyét a számában hordozza
(`cycle-12.1_bugfix_<név>` a 12-es és a 13-as között). Ha egy script a számot egész számként
olvassa (`cycle-(\\d+)`), a `cycle-12.1_…` mappát némán `12`-nek érti, és a lezárt 12-essel
keveri. Ezért minden script innen olvassa a ciklus azonosítóját: egy számsor (`(12,)`,
`(12, 1)`), amely rendezhető (`(11,) < (11, 1) < (11, 2) < (12,)`), egy kiírás (`12`, `12.1`,
az egész rész kétjegyű) és a mappanév bontása.

A mappanév két alakja:

  új:     cycle-<azonosító>[_bugfix|_priority][_quick-flow]_<név>   (cycle-12.1_bugfix_quick-flow_x)
          cycle-<azonosító>-<név>                                    (teljes flow)
  régi:   cycle-<szám>[_quick-flow][_bugfix-for-MM]_<név>            (cycle-34_quick-flow_bugfix-for-32_x)

A `_priority` címke az előrevett ciklusé (`/as-add-cycle-before-current`): a futó ciklus elé
szúrt, nem hibajavító ciklus, amely a futó számát veszi át — a futó és a mögötte állók eggyel
hátrébb tolódnak (`cycle-renumber.py`). Nem `PATCH`-lépés: a `BUGFIX_TAG_RE` nem illeszkedik rá.

Az átszámozás nyoma a `specs/renumber-log.md` (csak hozzáfűzött napló, minden érintett ágon
ugyanaz): soronként a beszúrt ciklus, a küszöb és az átnevezett mappák és ágak. A ciklus
korábbi commitjai a régi számot viselik — a `commit_idents()` a mappához a napló alapján
visszaadja a korábbi mappaneveit, a `find_commits()` ezekre keres, csak a ciklus mappáját
érintő commitok közül (az elé szúrt ciklus azonos számú commitjai így nem keverednek bele).

Parancssorból (a skillek a commit-keresést ezzel végzik, nem `git log --grep`-pel):

  cycle_ids.py --commit <mappa> <fázis-tag regex> [--range <rev-tartomány>] [--all] [--subject]
      a ciklus legutóbbi (`--all`: minden, újabb elöl) `cycle-<azonosító>: <tag>` tárgyú commitja
      a ciklus bármely (régi vagy mai) azonosítójával — a hash (`--subject`: a hash és a tárgy),
      soronként; nincs → üres, `exit 1`

A tagok után kötelező az `_`: egy teljes flow-s hibajavító ciklus `quick-flow-…` kezdetű neve
(`cycle-14_bugfix_quick-flow-ui`) nem bomlik flow-tagra.

Modul — a scriptek importálják.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

# Az azonosító: egész rész, opcionálisan egy szintű alsorszám (`12.1`). A pont után számjegy
# kell: a `cycle-12.md` a 12-es.
CYCLE_ID_RE = re.compile(r"cycle-0*(\d+)(?:\.(\d+))?(?!\d)", re.IGNORECASE)
FOLDER_RE = re.compile(
    r"^cycle-0*(?P<id>\d+(?:\.\d+)?)"
    r"(?:(?P<bugfix>_bugfix)(?=_)|(?P<priority>_priority)(?=_))?"
    r"(?:(?P<quick>_quick-flow)(?=_))?"
    r"(?:_bugfix-for-(?P<for>\d+)(?=_))?"
    r"[-_](?P<slug>.+)$")
# A roadmap címsora: `## Cycle 12.1 — <cím> (bugfix)` / `## Ciklus 12 — …`.
HEADING_RE = re.compile(r"^#{2,4}\s+.*?\b(?:cycle|ciklus)[\s-]*0*(\d+(?:\.\d+)?)(?![\d.]\d)", re.IGNORECASE)
# A hibajavító ciklus jele a `PATCH`-lépéshez: a ciklus-azonosító utáni helyhez kötött `bugfix`
# tag — az új (`_bugfix_`, `_bugfix_quick-flow_`) és a régi (`_bugfix-for-MM_`,
# `_quick-flow_bugfix-for-MM_`) név; egy normál quick-flow ciklus `bugfix-…` kezdetű neve nem az.
BUGFIX_TAG_RE = re.compile(r"^cycle-0*\d+(?:\.\d+)?(?:_quick-flow)?_bugfix(?:_|-for-\d+_)")


def to_id(text):
    """`12` / `12.1` / `012.01` → számsor (`(12,)`, `(12, 1)`); olvashatatlan → None."""
    m = re.fullmatch(r"\s*0*(\d+)(?:\.0*(\d+))?\s*", str(text or ""))
    if not m:
        return None
    return (int(m.group(1)),) + ((int(m.group(2)),) if m.group(2) is not None else ())


def parse(text):
    """Az első ciklusazonosító a szövegben (`specs/cycle-12.1_bugfix_x/…` → `(12, 1)`), vagy None."""
    m = CYCLE_ID_RE.search(str(text or ""))
    if not m:
        return None
    return (int(m.group(1)),) + ((int(m.group(2)),) if m.group(2) is not None else ())


def parse_all(texts):
    """A szövegek ciklusazonosítóinak halmaza."""
    return {cid for t in texts for cid in [parse(t)] if cid is not None}


def sort_key(cid):
    """A rendezés kulcsa: maga a számsor (`(11,) < (11, 1) < (12,)`)."""
    return tuple(cid or ())


def fmt(cid):
    """`(12,)` → `12`, `(5, 1)` → `05.1` (az egész rész kétjegyű, mint a mappanévben)."""
    if not cid:
        return ""
    return f"{cid[0]:02d}" + "".join(f".{x}" for x in cid[1:])


def ident(cid):
    """`(12, 1)` → `cycle-12.1`."""
    return f"cycle-{fmt(cid)}"


def major(cid):
    return cid[0] if cid else None


def is_sub(cid):
    """Alsorszámos (beszúrt hibajavító) azonosító-e."""
    return bool(cid) and len(cid) > 1


def split(name):
    """A mappanév (vagy egy ágnév utolsó tagja) bontása: {id, bugfix, bugfix_for, quick_flow,
    slug, ident} — `id` számsor; `bugfix` igaz az új és a régi hibajavító névre is;
    `ident` a ciklus azonosítója a tagokkal (az ágnév-sablon `cycle-NN` helyőrzőjének értéke).
    Nem ciklusmappa → None."""
    base = str(name or "").rstrip("/").rsplit("/", 1)[-1]
    m = FOLDER_RE.match(base)
    if not m:
        return None
    cid = to_id(m.group("id"))
    head = base[:len(base) - len(m.group("slug")) - 1]
    return {"id": cid, "bugfix": bool(m.group("bugfix") or m.group("for")),
            "bugfix_for": int(m.group("for")) if m.group("for") else None,
            "priority": bool(m.group("priority")),
            "quick_flow": bool(m.group("quick")), "slug": m.group("slug"), "ident": head}


def is_bugfix(name):
    s = split(name)
    return bool(s and s["bugfix"])


def is_priority(name):
    """Előrevett ciklus-e (`cycle-NN_priority[_quick-flow]_<név>`)."""
    s = split(name)
    return bool(s and s["priority"])


def is_quick_flow(name):
    s = split(name)
    return bool(s and s["quick_flow"])


def folder(cid, slug, quick_flow=False, bugfix=False, priority=False):
    """Az új mappanév: `cycle-12-x` · `cycle-12_quick-flow_x` · `cycle-12.1_bugfix_x` ·
    `cycle-12.1_bugfix_quick-flow_x` · `cycle-13_priority_x`."""
    head = ident(cid)
    tags = ("_bugfix" if bugfix else "_priority" if priority else "") + ("_quick-flow" if quick_flow else "")
    return f"{head}{tags}_{slug}" if tags else f"{head}-{slug}"


def heading_id(line):
    """A roadmap-címsor ciklusazonosítója (`## Cycle 12.1 — …` → `(12, 1)`), vagy None."""
    m = HEADING_RE.match(str(line or ""))
    return to_id(m.group(1)) if m else None


def heading_matches(line, cid):
    """A címsor pontosan ennek a ciklusnak a címsora-e (a `12` nem egyezik a `12.1`-re, és fordítva)."""
    return cid is not None and heading_id(line) == tuple(cid)


def is_bugfix_tagged(name):
    """A `PATCH`-lépés jele: a hibajavító ciklus neve (az új és a régi alak)."""
    return bool(BUGFIX_TAG_RE.match(str(name or "").rstrip("/").rsplit("/", 1)[-1]))


def with_id(name, cid):
    """A mappanév (vagy egy ágnév) ciklusazonosítójának cseréje (`cycle-13-a` → `cycle-14-a`;
    `feature/cycle-13-a` → `feature/cycle-14-a`); a többi rész változatlan."""
    return CYCLE_ID_RE.sub(lambda m: ident(cid), str(name), count=1)


# ── az átszámozási napló (`specs/renumber-log.md`) ────────────────────────────
LOG_REL = "specs/renumber-log.md"
LOG_ROW_RE = re.compile(r"^\|\s*(\d+)\s*\|")
RENAME_RE = re.compile(r"`([^`]+)`\s*→\s*`([^`]+)`")


def parse_log(text):
    """A napló sorai: [{n, date, inserted, threshold, folders: [(régi, új)], branches: [(régi, új)]}],
    a sorszám szerint. A fejléc és a nem napló-sor kimarad."""
    rows = []
    for line in str(text or "").splitlines():
        if not LOG_ROW_RE.match(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6:
            continue
        rows.append({"n": int(cells[0]), "date": cells[1], "inserted": cells[2].strip("` "),
                     "threshold": to_id(cells[3].strip("` ").split()[0] if cells[3].strip("` ") else ""),
                     "folders": RENAME_RE.findall(cells[4]), "branches": RENAME_RE.findall(cells[5]),
                     "line": line})
    return sorted(rows, key=lambda r: r["n"])


def read_log(root):
    try:
        return (Path(root) / LOG_REL).read_text(encoding="utf-8")
    except OSError:
        return ""


def commit_idents(root, folder_name, log_text=None):
    """A ciklus mappanevei, a maival kezdve, visszafelé a napló szerint: [mai, előző, …] —
    egy átszámozott ciklus korábbi commitjai a régi névvel futottak."""
    name = str(folder_name).rstrip("/").rsplit("/", 1)[-1]
    rows = parse_log(read_log(root) if log_text is None else log_text)
    names = [name]
    for row in reversed(rows):
        old = next((a for a, b in row["folders"] if b == names[-1]), None)
        if old and old not in names:
            names.append(old)
    return names


def renamed_branches(log_text):
    """A naplóban átnevezett (régi) ágnevek halmaza."""
    return {a for row in parse_log(log_text) for a, _b in row["branches"]}


def _git_out(args, cwd):
    try:
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


RENUMBER_TAG = "renumber"


def find_commits(root, folder_name, tag_re, rev="HEAD", log_text=None):
    """A ciklus `cycle-<azonosító>: <tag>` tárgyú commitjai (újabb elöl): [(hash, tárgy)]. Az
    azonosító a ciklus bármely (régi vagy mai) mappanevéé; átszámozott ciklusnál csak a ciklus
    valamelyik mappáját érintő commit számít (`-- specs/<mappa>`: az elé szúrt ciklus azonos
    számú commitja így nem), és a `renumber` commit sosem fázis-commit."""
    names = commit_idents(root, folder_name, log_text)
    idents = sorted({ident(parse(n)) for n in names if parse(n)}, key=len, reverse=True)
    if not idents:
        return []
    rx = re.compile(r"^(?:" + "|".join(re.escape(i) for i in idents) + r"):\s*(?:" + tag_re + r")")
    paths = ["--", *[f"specs/{n}" for n in names]] if len(names) > 1 else []
    text = _git_out(["log", "--format=%H%x09%s", rev, *paths], root) or ""
    hits = []
    for line in text.splitlines():
        h, _, subj = line.partition("\t")
        if rx.match(subj) and not re.match(r"^cycle-[\d.]+:\s*" + RENUMBER_TAG + r"\b", subj):
            hits.append((h, subj))
    return hits


def _main(argv):
    ap = argparse.ArgumentParser(prog="cycle_ids.py")
    ap.add_argument("--commit", nargs=2, metavar=("FOLDER", "TAG"), required=True)
    ap.add_argument("--range", default="HEAD")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--subject", action="store_true")
    a = ap.parse_args(argv)
    top = (_git_out(["rev-parse", "--show-toplevel"], None) or "").strip()
    hits = find_commits(top or ".", a.commit[0], a.commit[1], a.range)
    for h, subj in (hits if a.all else hits[:1]):
        print(f"{h} {subj}" if a.subject else h)
    return 0 if hits else 1


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
