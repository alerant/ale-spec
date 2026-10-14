"""A futás hatóköre: mely rétegek, mely skillek, subagentek és platformok.

Két forrásból áll össze:
- a **típusból** (`smoke`, `regression`, `full`), és
- a **módosításból** (`--auto`): `git diff <base>...` + a munkafa + a terv `paths:` mezője
  (a kettő uniója). A szabály itt él, nem az ágens mérlegelésén múlik:

  - mindig: T0 és T1/T1′;
  - T2: az érintett skillek és subagentek, minden platformon, a négy nyelvpáron; ha a
    telepítő, a `models.json` vagy egy platform-ág változott, az összes skill és subagent
    az érintett platformokon;
  - T3: az érintett skillek (közvetlenül, vagy egy beemelt blokk, subagent, script miatt);
  - teljes mátrix: ha a skillek legalább harmada érintett, vagy a telepítő magja változott;
  - `tests/`: az érintett réteg teljes futása (fixture / kiinduló állapot → a skillek T3-ja);
  - csak dokumentáció: a „mindig” sor;
  - `prompts/ci/`: a CI-esetek (T1, T2 minden CI-ágensre, a `ci-run-review-merge.sh` T3-ja).

A `paths:` egy megnevezett fájlja vagy mappája teljes egészében változottnak számít.
"""

import fnmatch
import math
import re
import subprocess
from dataclasses import dataclass, field

from . import deps, matrix
from .config import LEGACY_PLATFORM, ROOT, WIDE_SKILL_FRACTION

ALL_LAYERS = ("T0", "T1", "T1p", "T2", "T3")
ALWAYS = {"T0", "T1", "T1p"}

# Az `install-helper.py` platform-ágai: ha csak ezek változtak, a T2 csak az érintett
# platformon fut; minden más függvény a telepítő magja (→ teljes mátrix).
_PLATFORM_FUNCS = {
    "claude": ("process_claude",),
    "codex": ("process_codex", "_build_codex_agent_toml", "_toml_basic_string",
              "_toml_multiline_string", "_split_agent_markdown"),
    "antigravity": ("process_antigravity", "antigravity_tools", "_antigravity_agent_files",
                    "_frontmatter_tools"),
    LEGACY_PLATFORM: ("write_antigravity_legacy_agent",),
    "cursor": ("process_cursor", "inject_cursor_agent", "cursor_available_models",
               "check_cursor_models"),
    "copilot": ("process_copilot",
                "copilot_instruction_list", "check_copilot_instructions"),
}

DOC_PATTERNS = ("docs/*", "README.md", "README-HU.md", "improvements/*", "*.md",
                ".gitignore", "LICENSE", "demo/*", "history/*")


@dataclass
class Scope:
    layers: set = field(default_factory=set)
    t2_skills: set = field(default_factory=set)
    t2_agents: set = field(default_factory=set)
    t2_platforms: set = field(default_factory=set)
    t3_skills: set = field(default_factory=set)
    ci: bool = False
    full: bool = False
    reasons: list = field(default_factory=list)     # (fájl, hatás)
    outside_plan: list = field(default_factory=list)

    def union(self, other):
        out = Scope()
        out.layers = self.layers | other.layers
        out.t2_skills = self.t2_skills | other.t2_skills
        out.t2_agents = self.t2_agents | other.t2_agents
        out.t2_platforms = self.t2_platforms | other.t2_platforms
        out.t3_skills = self.t3_skills | other.t3_skills
        out.ci = self.ci or other.ci
        out.full = self.full or other.full
        out.reasons = self.reasons + other.reasons
        out.outside_plan = self.outside_plan + other.outside_plan
        if out.full:
            out.expand_full()
        return out

    def expand_full(self):
        self.full = True
        self.layers = set(ALL_LAYERS)
        self.t2_skills = set(deps.skills())
        self.t2_agents = set(deps.agents())
        self.t2_platforms = set(behaviour_platforms())
        self.t3_skills = set(deps.skills())
        self.ci = True
        return self

    def covers(self, other):
        """Igaz, ha ez a hatókör az `other` minden elemét tartalmazza."""
        return (other.layers <= self.layers and other.t2_skills <= self.t2_skills
                and other.t2_agents <= self.t2_agents and other.t2_platforms <= self.t2_platforms
                and other.t3_skills <= self.t3_skills and (self.ci or not other.ci))

    def describe(self):
        if self.full:
            return "teljes mátrix (T0–T3 minden skillre, minden platformon, a négy nyelvpáron)"
        parts = [x for x in ("T0", "T1", "T1p") if x in self.layers]
        parts = [p.replace("T1p", "T1′") for p in parts]
        if "T2" in self.layers:
            parts.append(f"T2: {len(self.t2_skills)} skill, {len(self.t2_agents)} subagent, "
                         f"platform: {', '.join(sorted(self.t2_platforms)) or '—'}")
        if "T3" in self.layers:
            parts.append(f"T3: {len(self.t3_skills)} skill ({', '.join(sorted(self.t3_skills))})")
        if self.ci and self.layers & {"T1", "T2", "T3"}:
            parts.append("CI-esetek")
        return "; ".join(parts) or "—"

    def as_dict(self):
        return {
            "full": self.full,
            "layers": sorted(self.layers),
            "t2_skills": sorted(self.t2_skills),
            "t2_agents": sorted(self.t2_agents),
            "t2_platforms": sorted(self.t2_platforms),
            "t3_skills": sorted(self.t3_skills),
            "ci": self.ci,
            "reasons": [list(r) for r in self.reasons],
            "outside_plan": list(self.outside_plan),
        }


def behaviour_platforms():
    """A T2–T3 platformjai: minden platform, a legacy sor nélkül (az egyetlen kivétel)."""
    return tuple(p for p in matrix.platforms() if p != LEGACY_PLATFORM)


def by_type(kind):
    """A kézi típusok hatóköre."""
    s = Scope(layers=set(ALWAYS))
    if kind in ("smoke", "regression"):
        s.layers.add("T2")
        s.t2_skills = set(deps.skills())
        s.t2_agents = set(deps.agents())
        s.t2_platforms = set(behaviour_platforms())
        s.ci = True
        if kind == "regression":
            s.layers.add("T3")      # a T3-at az --auto szabálya adja (a hívó uniózza)
        return s
    if kind == "full":
        return s.expand_full()
    return s


# ── a módosítás ───────────────────────────────────────────────────────────────

def _git(*args):
    out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"git {' '.join(args)}: {out.stderr.strip()}")
    return out.stdout


def changed_files(base):
    """A kör teljes módosítása: `git diff <base>...` + a munkafa + a követetlen fájlok."""
    files = set(_git("diff", "--name-only", f"{base}...HEAD").split())
    files |= set(_git("diff", "--name-only", "HEAD").split())
    files |= set(_git("ls-files", "--others", "--exclude-standard").split())
    return sorted(files)


def dirty_files():
    out = _git("status", "--porcelain", "--untracked-files=all")
    return sorted(line[3:].split(" -> ")[-1] for line in out.splitlines() if line.strip())


def _changed_functions(base, path):
    """Az `install-helper.py` diffjének érintett függvényei (a hunk-fejlécekből és a
    hozzáadott/törölt `def` sorokból). `None`, ha nem állapítható meg."""
    try:
        diff = _git("diff", "-U0", f"{base}", "--", path)
    except SystemExit:
        return None
    funcs = set()
    for line in diff.splitlines():
        m = re.match(r"^@@ .* @@\s*def\s+([A-Za-z0-9_]+)", line)
        if m:
            funcs.add(m.group(1))
            continue
        m = re.match(r"^@@ .* @@(.*)$", line)
        if m and line.startswith("@@") and "def " not in m.group(1):
            funcs.add("<modul-szint>")
        m = re.match(r"^[+-]def\s+([A-Za-z0-9_]+)", line)
        if m:
            funcs.add(m.group(1))
    return funcs


def expand_plan_paths(paths):
    """A `paths:` minták fájljai (a megnevezett mappa minden fájlja); a még nem létező
    fájl a nevével marad (új fájl)."""
    tracked = _git("ls-files").split()
    out = set()
    for pattern in paths:
        pat = pattern.rstrip("/")
        hits = [f for f in tracked
                if f == pat or f.startswith(pat + "/") or fnmatch.fnmatch(f, pattern)]
        out |= set(hits) if hits else {pat}
    return sorted(out)


def _skills_of(rel_shared):
    return deps.skills_using_shared(rel_shared)


def analyse(files, plan_files=(), base="main"):
    """A módosított fájlokból a hatókör, okokkal."""
    s = Scope(layers=set(ALWAYS))
    plan_set = set(plan_files)
    all_files = sorted(set(files) | plan_set)
    t2_all_platforms = set()

    def touch_skills(stems, why, path, t3=True):
        stems = set(stems)
        if not stems:
            return
        s.layers.add("T2")
        s.t2_skills |= stems
        s.t2_platforms |= set(behaviour_platforms())
        if t3:
            s.layers.add("T3")
            s.t3_skills |= stems
        s.reasons.append((path, f"{why}: {', '.join(sorted(stems))}"))

    def touch_agents(stems, path):
        stems = set(stems)
        if not stems:
            return
        s.layers.add("T2")
        s.t2_agents |= stems
        s.t2_platforms |= set(behaviour_platforms())
        s.reasons.append((path, f"subagent T2: {', '.join(sorted(stems))}"))

    def all_t2(platforms, path, why):
        s.layers.add("T2")
        s.t2_skills |= set(deps.skills())
        s.t2_agents |= set(deps.agents())
        s.t2_platforms |= set(platforms)
        t2_all_platforms.update(platforms)
        s.reasons.append((path, why))

    for path in all_files:
        whole = path in plan_set and path not in files
        m = re.fullmatch(r"prompts/skills-(?:hu|en)/([A-Za-z0-9_-]+)\.md", path)
        if m:
            touch_skills({m.group(1)} & set(deps.skills()), "skill", path)
            continue
        m = re.fullmatch(r"prompts/agents-(?:hu|en)/([A-Za-z0-9_-]+)\.md", path)
        if m:
            agent = m.group(1)
            touch_agents({agent} & set(deps.agents()), path)
            touch_skills(deps.skills_using_agent(agent), f"a(z) `{agent}` subagentet hívja", path)
            continue
        m = re.fullmatch(r"prompts/shared-(?:hu|en)/([A-Za-z0-9_.-]+\.md)", path)
        if m:
            rel = f"shared/{m.group(1)}"
            touch_skills(_skills_of(rel), f"beemeli a(z) `{rel}` blokkot", path)
            touch_agents(deps.agents_using_shared(rel), path)
            continue
        m = re.fullmatch(r"prompts/lang/(?:hu|en)/([A-Za-z0-9_.-]+)", path)
        if m:
            name = m.group(1)
            if name == "descriptions.json":
                all_t2(behaviour_platforms(), path, "a leírások minden skill és subagent "
                       "frontmatterébe kerülnek → T2 minden skillre és subagentre")
                continue
            rel = f"lang/{name}"
            touch_skills(_skills_of(rel), f"beemeli a(z) `{rel}` blokkot", path)
            touch_agents(deps.agents_using_shared(rel), path)
            if not _skills_of(rel) and not deps.agents_using_shared(rel):
                s.reasons.append((path, "projekt-nyelvi sablon (T0)"))
            continue
        if path == "prompts/lang/status-keys.json":
            # a tokenek minden skillben feloldódnak, az `ui` szelet a scriptekben
            touch_skills(deps.skills(), "a nyelvi tokenek és az üzenetek táblája", path)
            continue
        if path == "prompts/models.json":
            all_t2(behaviour_platforms(), path, "a modell-beosztás → T2 minden skillre és "
                   "subagentre, minden platformon")
            continue
        if path in ("install.sh", "install.ps1"):
            all_t2(behaviour_platforms(), path, "a telepítő → T2 minden skillre és subagentre")
            continue
        if path == "prompts/scripts/install-helper.py":
            funcs = None if whole else _changed_functions(base, path)
            plats = set()
            core = funcs is None or not funcs
            for f in (funcs or ()):
                hit = [p for p, names in _PLATFORM_FUNCS.items() if f in names]
                if hit:
                    plats.update(hit)
                else:
                    core = True
            if core:
                s.full = True
                s.reasons.append((path, "a telepítő magja → teljes mátrix"))
            else:
                all_t2([p for p in plats if p in behaviour_platforms()], path,
                       f"platform-ág: {', '.join(sorted(plats))}")
            continue
        m = re.fullmatch(r"prompts/(?:scripts|ci)/([A-Za-z0-9_.-]+)", path) or \
            re.fullmatch(r"prompts/hooks/(?:hu|en)/([A-Za-z0-9_.-]+)", path)
        if m:
            name = m.group(1)
            if path.startswith("prompts/ci/"):
                s.ci = True
                s.layers.add("T2")
                s.reasons.append((path, "CI-script → a CI-esetek (T1, T2 minden CI-ágensre)"))
                if name == "ci-run-review-merge.sh":
                    s.layers.add("T3")
            users = {sk for sk, it in deps.skills().items()
                     if name in it.scripts or any(name in deps.script_closure(x) for x in it.scripts)}
            touch_skills(users, f"a(z) `{name}` scriptet hívja", path)
            touch_agents(deps.agents_using_script(name), path)
            if not users and not path.startswith("prompts/ci/"):
                s.reasons.append((path, "egyetlen skill sem hivatkozza (T0)"))
            continue
        # a minták az `examples/CI-integration/<szolgáltató>/` alatt (a régi, áthelyezett
        # útjuk a kör diffjében törlésként jelenik meg — a kiterjesztés dönt, nem a mappa)
        if path.endswith(".example.yml"):
            s.reasons.append((path, "pipeline-minta (T0)"))
            continue
        if path.startswith("tests/"):
            _tests_effect(path, s, touch_skills)
            continue
        if path.startswith("prompts/"):
            s.full = True
            s.reasons.append((path, "ismeretlen prompt-fájl → óvatosan a teljes mátrix"))
            continue
        if any(fnmatch.fnmatch(path, p) for p in DOC_PATTERNS):
            s.reasons.append((path, "dokumentáció / nem települ → a „mindig” sor"))
            continue
        s.reasons.append((path, "nem települ → a „mindig” sor"))

    n_skills = len(deps.skills())
    if len(s.t3_skills) >= math.ceil(n_skills * WIDE_SKILL_FRACTION):
        s.full = True
        s.reasons.append(("—", f"{len(s.t3_skills)} skill érintett (≥ {WIDE_SKILL_FRACTION:.0%} "
                               f"a {n_skills}-ból) → teljes mátrix"))
    if s.full:
        s.expand_full()
    return s


def in_plan(path, patterns):
    """Igaz, ha a fájl a terv `paths:` mintáinak valamelyikébe esik."""
    for pattern in patterns:
        pat = pattern.rstrip("/")
        if path == pat or path.startswith(pat + "/") or fnmatch.fnmatch(path, pattern):
            return True
    return False


def _tests_effect(path, s, touch_skills):
    """A tesztkészlet saját változása: az érintett réteg teljes futása."""
    if path.startswith("tests/fixture/"):
        touch_skills(deps.skills(), "a fixture alapja", path)
        return
    m = re.match(r"tests/states/([A-Za-z0-9_-]+)/", path)
    if m:
        stem = deps.skill_by_ref(m.group(1))
        touch_skills({stem} if stem else set(), "a kiinduló állapot", path)
        return
    if path.startswith(("tests/bats/", "tests/pester/", "tests/golden/", "tests/Containerfile",
                        "tests/lib/t0", "tests/lib/t1", "tests/script-calls")):
        s.reasons.append((path, "T0/T1 (a „mindig” sor)"))
        return
    if path.startswith("tests/lib/t2"):
        s.layers.add("T2")
        s.t2_skills |= set(deps.skills())
        s.t2_agents |= set(deps.agents())
        s.t2_platforms |= set(behaviour_platforms())
        s.ci = True
        s.reasons.append((path, "a T2 réteg teljes futása"))
        return
    if path.startswith("tests/lib/t3") or path.startswith("tests/answers/"):
        touch_skills(deps.skills(), "a T3 réteg", path)
        return
    if path.startswith("tests/results/"):
        return
    s.full = True
    s.reasons.append((path, "a futtató magja → teljes mátrix"))
