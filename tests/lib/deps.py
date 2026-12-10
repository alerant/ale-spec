"""The inventory of the prompt set and its dependencies — the scope rule counts from this.

A skill depends on:
- the included shared blocks (`<!-- INCLUDE:shared/… -->`, `lang/…`), transitively;
- the subagents it calls (frontmatter `subagents:`, `agents/<name>.md`, `` `<agent>` ``);
- the scripts it references (`<name>.py` / `<name>.sh` under `prompts/scripts/`, `prompts/ci/`,
  `prompts/hooks/`), and their imports (`from lang_keys import …`), transitively.

It reads both language trees; the dependency is the union of the two.
"""

import re
from dataclasses import dataclass, field
from functools import lru_cache

from .config import ROOT

PROMPTS = ROOT / "prompts"
# both the build-time and the on-demand marker are dependencies: a change of a block loaded on
# demand belongs to the skill just like a built-in one
_INCLUDE = re.compile(r"<!--\s*INCLUDE(?:-ON-DEMAND)?:\s*((?:shared|lang)/[A-Za-z0-9_.-]+\.md)(?:#[A-Za-z0-9_-]+)?\s*(?:\|[^>]*)?-->")
_NAME = re.compile(r"^name:\s*\"?([A-Za-z0-9_-]+)\"?\s*$", re.MULTILINE)
_AGENT_REF = re.compile(r"agents/([a-z0-9-]+)\.md")
_SCRIPT_REF = re.compile(r"([A-Za-z0-9_-]+\.(?:py|sh))\b")
_IMPORT = re.compile(r"^\s*(?:from\s+([a-z_]+)\s+import|import\s+([a-z_]+))", re.MULTILINE)


@dataclass
class Item:
    kind: str                  # skill | agent
    stem: str                  # the source file's name without extension (`02-write-spec`)
    name: str                  # the frontmatter's `name` field (`as-write-spec`)
    shared: set = field(default_factory=set)     # `shared/x.md`, `lang/x.md`
    agents: set = field(default_factory=set)     # agent stems
    scripts: set = field(default_factory=set)    # script file names


def _read(path):
    return path.read_text(encoding="utf-8") if path.is_file() else ""


@lru_cache(maxsize=1)
def agent_stems():
    return tuple(sorted(p.stem for p in (PROMPTS / "agents-hu").glob("*.md")))


@lru_cache(maxsize=1)
def script_names():
    names = set()
    for sub in ("scripts", "ci"):
        names |= {p.name for p in (PROMPTS / sub).glob("*.py")}
        names |= {p.name for p in (PROMPTS / sub).glob("*.sh")}
    names |= {p.name for p in (PROMPTS / "hooks").rglob("*.sh")}
    return frozenset(names)


def _shared_closure(text, lang):
    """The `shared/…` and `lang/…` blocks included from the text, transitively."""
    seen, todo = set(), list(_INCLUDE.findall(text))
    while todo:
        rel = todo.pop()
        if rel in seen:
            continue
        seen.add(rel)
        if rel.startswith("shared/"):
            todo += _INCLUDE.findall(_read(PROMPTS / f"shared-{lang}" / rel[len("shared/"):]))
    return seen


def _expand_text(text, shared, lang):
    """The skill's text together with the included shared blocks (references there count too)."""
    parts = [text]
    for rel in shared:
        if rel.startswith("shared/"):
            parts.append(_read(PROMPTS / f"shared-{lang}" / rel[len("shared/"):]))
        else:
            parts.append(_read(PROMPTS / "lang" / lang / rel[len("lang/"):]))
    return "\n".join(parts)


@lru_cache(maxsize=None)
def script_closure(name):
    """The file names of the script and of the helper modules it imports, transitively."""
    seen, todo = set(), [name]
    while todo:
        cur = todo.pop()
        if cur in seen:
            continue
        seen.add(cur)
        path = PROMPTS / "scripts" / cur
        if not path.is_file() or not cur.endswith(".py"):
            continue
        for a, b in _IMPORT.findall(_read(path)):
            mod = f"{a or b}.py"
            if (PROMPTS / "scripts" / mod).is_file():
                todo.append(mod)
    return frozenset(seen)


def _scan(kind, stem):
    item = None
    for lang in ("hu", "en"):
        path = PROMPTS / f"{kind}s-{lang}" / f"{stem}.md"
        text = _read(path)
        if not text:
            continue
        if item is None:
            m = _NAME.search(text)
            item = Item(kind=kind, stem=stem, name=m.group(1) if m else stem)
        shared = _shared_closure(text, lang)
        item.shared |= shared
        full = _expand_text(text, shared, lang)
        item.agents |= {a for a in _AGENT_REF.findall(full) if a in agent_stems()}
        item.agents |= {a for a in agent_stems() if f"`{a}`" in full}
        refs = {s for s in _SCRIPT_REF.findall(full) if s in script_names()}
        for s in refs:
            item.scripts |= script_closure(s)
    if item is not None and kind == "agent":
        item.agents.discard(stem)
    return item


@lru_cache(maxsize=1)
def skills():
    stems = sorted(p.stem for p in (PROMPTS / "skills-hu").glob("*.md"))
    return {s: _scan("skill", s) for s in stems}


@lru_cache(maxsize=1)
def agents():
    return {s: _scan("agent", s) for s in agent_stems()}


def skill_by_ref(ref):
    """Skill stem by the stem or the `name` (`02-write-spec` / `as-write-spec`)."""
    for stem, item in skills().items():
        if ref in (stem, item.name):
            return stem
    return None


def agent_by_ref(ref):
    return ref if ref in agents() else None


def skills_using_shared(rel):
    return {s for s, it in skills().items() if rel in it.shared}


def agents_using_shared(rel):
    return {a for a, it in agents().items() if rel in it.shared}


def skills_using_agent(agent):
    return {s for s, it in skills().items() if agent in it.agents}


def skills_using_script(name):
    return {s for s, it in skills().items() if name in it.scripts}


def agents_using_script(name):
    return {a for a, it in agents().items() if name in it.scripts}
