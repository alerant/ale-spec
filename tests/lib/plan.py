"""Reading the round's test plan: the ```` ```framework-test ```` block of the list's
`### 6.1 Tesztelés` (Testing) subsection.

The block is a fixed, small YAML subset (read without an external dependency):

    type: targeted | e2e  # targeted = the cases the round's diff can affect (token-free); e2e = the same + the end-to-end run
    skip_exemptions:    # an exemption by name, with a reason
      - name: T1p/*
        reason: …

The reader tolerates the old keys (`paths`, `extra`, `refresh_states`) with a warning and
ignores them — the scope no longer depends on files. A missing or invalid block → `PlanError`
(the run is `fail`).
"""

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .config import ROOT

# `targeted` = the cases the round's diff can affect (tests/lib/targeted.py); `e2e` = the same + the
# end-to-end run. `auto` in a plan is the old name of the closing run: read as `targeted`, with a warning.
TYPES = ("targeted", "e2e")
OLD_TYPES = {"auto": "targeted"}
KEYS = ("type", "skip_exemptions")
# The plan keys from before the end-to-end run: tolerated, ignored.
OLD_KEYS = ("paths", "extra", "refresh_states")

_BLOCK = re.compile(r"^```framework-test[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)


class PlanError(Exception):
    pass


@dataclass
class Plan:
    path: str
    type: str
    skip_exemptions: list = field(default_factory=list)   # [{"name":…, "reason":…}]
    warnings: list = field(default_factory=list)


def _scalar(raw):
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
        return raw[1:-1]
    return raw


def parse_block(text):
    """A dict from the block's text; a schema violation is a `PlanError`."""
    data, current, item = {}, None, None
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        body = line.strip()
        if indent == 0:
            if ":" not in body:
                raise PlanError(f"line {lineno}: a key is needed (`key: value`): {body!r}")
            key, _, value = body.partition(":")
            key = key.strip()
            if key not in KEYS + OLD_KEYS:
                raise PlanError(f"line {lineno}: unknown key: {key!r} (possible: {', '.join(KEYS)})")
            if key in data:
                raise PlanError(f"line {lineno}: duplicate key: {key!r}")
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
            raise PlanError(f"line {lineno}: indented line without a list key: {body!r}")
        if body.startswith("- "):
            entry = body[2:].strip()
            if current == "skip_exemptions":
                if ":" not in entry:
                    raise PlanError(f"line {lineno}: the form of an exemption is `- name: …` + `reason: …`")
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
            raise PlanError(f"line {lineno}: unparsable line: {body!r}")
    return data


def validate(data, path):
    if "type" not in data:
        raise PlanError("the `type` key is missing")
    warnings = []
    if data["type"] in OLD_TYPES:
        warnings.append(f"`type: {data['type']}` is the old name of the closing run — read as "
                        f"`type: {OLD_TYPES[data['type']]}` (the full matrix is a manual run: --type auto)")
        data["type"] = OLD_TYPES[data["type"]]
    if data["type"] not in TYPES:
        raise PlanError(f"unknown `type`: {data['type']!r} (possible: {', '.join(TYPES)})")
    exemptions = data.get("skip_exemptions", [])
    if not isinstance(exemptions, list):
        raise PlanError("`skip_exemptions` must be a list")
    for ex in exemptions:
        if not ex.get("name") or not ex.get("reason"):
            raise PlanError(f"an exemption needs `name` and `reason`: {ex!r}")
    warnings += [f"the `{k}` key is obsolete, ignored (the scope comes from `type`)"
                for k in OLD_KEYS if k in data]
    return Plan(path=path, type=data["type"], skip_exemptions=exemptions, warnings=warnings)


def load(path):
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    if not p.is_file():
        raise PlanError(f"the plan does not exist: {path}")
    blocks = _BLOCK.findall(p.read_text(encoding="utf-8"))
    if not blocks:
        raise PlanError(f"the list has no ```framework-test block: {path}")
    if len(blocks) > 1:
        raise PlanError(f"the list has more than one ```framework-test block ({len(blocks)}): {path}")
    rel = p.resolve().relative_to(ROOT).as_posix() if p.resolve().is_relative_to(ROOT) else str(p)
    return validate(parse_block(blocks[0]), rel)


def current_branch():
    out = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=ROOT,
                         capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else ""


def discover(branch=None):
    """The plan's path from the branch name: `improve-listNN[.M]` → the list, `bugfix/<slug>` →
    the `bugfix-*-<slug>.md`. `None` if the branch is not a round branch."""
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
        return (cycles / f"bugfix-<date>-{m.group(1)}.md").relative_to(ROOT).as_posix()
    return None


def is_cycle_branch(branch=None):
    branch = branch if branch is not None else current_branch()
    return bool(re.fullmatch(r"(?:feature/)?improve-list\d+(?:\.\d+)?|bugfix/[a-z0-9-]+", branch))
