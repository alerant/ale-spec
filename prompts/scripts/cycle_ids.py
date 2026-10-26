#!/usr/bin/env python3
"""A ciklusazonosító közös olvasója — `cycle-12`, `cycle-12.1` — LLM nélkül.

Miért kell: a futó ciklus elé beszúrt hibajavító ciklus a helyét a számában hordozza
(`cycle-12.1_bugfix_<név>` a 12-es és a 13-as között). Ha egy script a számot egész számként
olvassa (`cycle-(\\d+)`), a `cycle-12.1_…` mappát némán `12`-nek érti, és a lezárt 12-essel
keveri. Ezért minden script innen olvassa a ciklus azonosítóját: egy számsor (`(12,)`,
`(12, 1)`), amely rendezhető (`(11,) < (11, 1) < (11, 2) < (12,)`), egy kiírás (`12`, `12.1`,
az egész rész kétjegyű) és a mappanév bontása.

A mappanév két alakja:

  új:     cycle-<azonosító>[_bugfix][_quick-flow]_<név>   (cycle-12.1_bugfix_quick-flow_x)
          cycle-<azonosító>-<név>                          (teljes flow)
  régi:   cycle-<szám>[_quick-flow][_bugfix-for-MM]_<név>  (cycle-34_quick-flow_bugfix-for-32_x)

A tagok után kötelező az `_`: egy teljes flow-s hibajavító ciklus `quick-flow-…` kezdetű neve
(`cycle-14_bugfix_quick-flow-ui`) nem bomlik flow-tagra.

Modul — a scriptek importálják; önállóan nem fut.
"""
import re

# Az azonosító: egész rész, opcionálisan egy szintű alsorszám (`12.1`). A pont után számjegy
# kell: a `cycle-12.md` a 12-es.
CYCLE_ID_RE = re.compile(r"cycle-0*(\d+)(?:\.(\d+))?(?!\d)", re.IGNORECASE)
FOLDER_RE = re.compile(
    r"^cycle-0*(?P<id>\d+(?:\.\d+)?)"
    r"(?:(?P<bugfix>_bugfix)(?=_))?"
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
            "quick_flow": bool(m.group("quick")), "slug": m.group("slug"), "ident": head}


def is_bugfix(name):
    s = split(name)
    return bool(s and s["bugfix"])


def is_quick_flow(name):
    s = split(name)
    return bool(s and s["quick_flow"])


def folder(cid, slug, quick_flow=False, bugfix=False):
    """Az új mappanév: `cycle-12-x` · `cycle-12_quick-flow_x` · `cycle-12.1_bugfix_x` ·
    `cycle-12.1_bugfix_quick-flow_x`."""
    head = ident(cid)
    tags = ("_bugfix" if bugfix else "") + ("_quick-flow" if quick_flow else "")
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

