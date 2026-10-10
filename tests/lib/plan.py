"""A kör teszttervének beolvasása: a lista `### 6.1 Tesztelés` alszakaszának
```` ```framework-test ```` blokkja.

A blokk egy kötött, kis YAML-részhalmaz (külső függőség nélkül olvassuk):

    type: auto | smoke | regression | full
    paths:              # a kör várható módosításai (fájl vagy mappa, a csomagokból)
      - prompts/skills-hu/02-write-spec.md
    extra:              # a számolt hatókörön felül futó esetek: <réteg>:<skill|ágens|*>
      - T3:as-write-spec
    skip_exemptions:    # névre szóló felmentés indokkal
      - name: T2/copilot/*
        reason: …
    refresh_states:     # a frissítendő kiinduló állapotok
      - write-spec

Hiányzó vagy hibás blokk → `PlanError` (a futás `fail`).
"""

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .config import ROOT

TYPES = ("auto", "smoke", "regression", "full")
KEYS = ("type", "paths", "extra", "skip_exemptions", "refresh_states")
LAYERS = ("T0", "T1", "T1p", "T2", "T3")

_BLOCK = re.compile(r"^```framework-test[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
_EXTRA = re.compile(r"^(T0|T1|T1p|T2|T3):([A-Za-z0-9_.*/-]+)$")


class PlanError(Exception):
    pass


@dataclass
class Plan:
    path: str
    type: str
    paths: list = field(default_factory=list)
    extra: list = field(default_factory=list)
    skip_exemptions: list = field(default_factory=list)   # [{"name":…, "reason":…}]
    refresh_states: list = field(default_factory=list)


def _scalar(raw):
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
        return raw[1:-1]
    return raw


def parse_block(text):
    """A blokk szövegéből szótár; a séma megsértése `PlanError`."""
    data, current, item = {}, None, None
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        body = line.strip()
        if indent == 0:
            if ":" not in body:
                raise PlanError(f"{lineno}. sor: kulcs kell (`kulcs: érték`): {body!r}")
            key, _, value = body.partition(":")
            key = key.strip()
            if key not in KEYS:
                raise PlanError(f"{lineno}. sor: ismeretlen kulcs: {key!r} (lehetséges: {', '.join(KEYS)})")
            if key in data:
                raise PlanError(f"{lineno}. sor: ismétlődő kulcs: {key!r}")
            value = value.strip()
            if value == "[]":
                data[key] = []
            elif value:
                data[key] = _scalar(value)
            else:
                data[key] = []
            current, item = key, None
            continue
        if current is None or not isinstance(data.get(current), list):
            raise PlanError(f"{lineno}. sor: behúzott sor lista-kulcs nélkül: {body!r}")
        if body.startswith("- "):
            entry = body[2:].strip()
            if current == "skip_exemptions":
                if ":" not in entry:
                    raise PlanError(f"{lineno}. sor: a felmentés alakja `- name: …` + `reason: …`")
                k, _, v = entry.partition(":")
                item = {k.strip(): _scalar(v)}
                data[current].append(item)
            else:
                data[current].append(_scalar(entry))
                item = None
        elif current == "skip_exemptions" and item is not None and ":" in body:
            k, _, v = body.partition(":")
            item[k.strip()] = _scalar(v)
        else:
            raise PlanError(f"{lineno}. sor: értelmezhetetlen sor: {body!r}")
    return data


def validate(data, path):
    if "type" not in data:
        raise PlanError("hiányzik a `type` kulcs")
    if data["type"] not in TYPES:
        raise PlanError(f"ismeretlen `type`: {data['type']!r} (lehetséges: {', '.join(TYPES)})")
    for key in ("paths", "extra", "skip_exemptions", "refresh_states"):
        value = data.get(key, [])
        if not isinstance(value, list):
            raise PlanError(f"a `{key}` lista kell legyen")
        data[key] = value
    if not data["paths"]:
        raise PlanError("a `paths` üres: a kör várható módosításait meg kell nevezni")
    for entry in data["extra"]:
        if not _EXTRA.match(entry):
            raise PlanError(f"hibás `extra` tétel: {entry!r} (alak: <réteg>:<skill|ágens|*>, "
                            f"réteg: {', '.join(LAYERS)})")
    for ex in data["skip_exemptions"]:
        if not ex.get("name") or not ex.get("reason"):
            raise PlanError(f"a felmentéshez `name` és `reason` kell: {ex!r}")
    return Plan(path=path, type=data["type"], paths=data["paths"], extra=data["extra"],
                skip_exemptions=data["skip_exemptions"], refresh_states=data["refresh_states"])


def load(path):
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    if not p.is_file():
        raise PlanError(f"a terv nem létezik: {path}")
    blocks = _BLOCK.findall(p.read_text(encoding="utf-8"))
    if not blocks:
        raise PlanError(f"a listában nincs ```framework-test blokk: {path}")
    if len(blocks) > 1:
        raise PlanError(f"a listában több ```framework-test blokk van ({len(blocks)}): {path}")
    rel = p.resolve().relative_to(ROOT).as_posix() if p.resolve().is_relative_to(ROOT) else str(p)
    return validate(parse_block(blocks[0]), rel)


def current_branch():
    out = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=ROOT,
                         capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else ""


def discover(branch=None):
    """A terv útja a branch nevéből: `improve-listNN[.M]` → a lista, `bugfix/<slug>` →
    a `bugfix-*-<slug>.md`. `None`, ha a branch nem kör-ág."""
    branch = branch if branch is not None else current_branch()
    cycles = ROOT / "improvements" / "improvement-cycles"
    m = re.fullmatch(r"(?:feature/)?(improve-list\d+(?:\.\d+)?)", branch)
    if m:
        return (cycles / f"{m.group(1)}.md").relative_to(ROOT).as_posix()
    m = re.fullmatch(r"bugfix/([a-z0-9-]+)", branch)
    if m:
        hits = sorted(cycles.glob(f"bugfix-*-{m.group(1)}.md"))
        hits = [h for h in hits if not h.name.endswith(("-tasks.md", "-validation.md"))]
        if hits:
            return hits[-1].relative_to(ROOT).as_posix()
        return (cycles / f"bugfix-<dátum>-{m.group(1)}.md").relative_to(ROOT).as_posix()
    return None


def is_cycle_branch(branch=None):
    branch = branch if branch is not None else current_branch()
    return bool(re.fullmatch(r"(?:feature/)?improve-list\d+(?:\.\d+)?|bugfix/[a-z0-9-]+", branch))
