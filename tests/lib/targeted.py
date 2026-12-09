"""The targeted run: only the cases that the round's changes can affect.

A round closes with a **targeted** run (`type: targeted`): the runner takes the round's diff —
`git diff <base>` (the working tree too, untracked files included), where the base is the
round's starting commit (`git merge-base HEAD main`, or `--since <rev>`) — and maps every
changed file to the cases that measure it, with the reasons. The full matrix (`--type auto`) and
the end-to-end run (`--type e2e`) stay manual tools; a round does not need them to close.

The mapping (one table, `RULES`, in order — the first matching rule of a file decides):

- the round's own files (`improvements/improvement-cycles/`, the status table, the brainstorm
  folder) → nothing;
- a product script (`prompts/scripts/`) → its own `T0/scripts/<script>/*` cases, the cases whose
  code names it, and the same for every script that imports it (transitively); the script
  message table, the installation matrix and completeness;
- a CI script (`prompts/ci/`) → its cases, the `T1/selftest/*` of the centralized installations
  (only of the CI agents named in the changed lines, if any), the installation matrix;
- a factory plugin (`prompts/plugins/<name>/`) → the plugin's cases and the shared plugin cases;
- a skill, agent, shared block or language file (`prompts/skills-*`, `agents-*`, `shared-*`,
  `lang/`) → the static gates (`T0/gates/*`, `T0/static/*`) and the installation matrix — the 144
  installations are compared with the reference manifest (they take about a minute, under the
  5-minute threshold, so the manifest stays complete); a `training/` change also
  `T0/training-mode/claude`; a language table (`lang/*.json`) also the cases of every script
  that reads it (`lang_keys.py` and its importers);
- the installers (`install.sh`, `install.ps1`) → the T1 / T1′ cases whose `# @case` line names a
  switch or message of the changed lines, `T1p/equal`, the shell-compatibility check and the
  installation matrix; a changed line that names no switch or message (a change inside a
  function) → the whole T1 / T1′;
- the documentation (`docs/`, the landing pages, `ale-spec-directory-structure.md`) → the
  documentation-tree and product-text gates;
- the test suite (`tests/`) → the cases of the changed test module (a case belongs to the module
  of its `run` function), the test data → the cases that read it;
- the developer toolkit (`improvements/scripts/`) → its `T0/scripts/<script>/*` cases;
- anything else → the static gates and completeness, marked `unmapped` in the reasons.

If a targeted run has failures, the runner reruns the failed cases on the round's starting
commit (the base's source extracted with `git archive` into a temporary folder, with today's
test code — no worktree is registered) and splits the failures: **inherited** (the base fails
the same way) and **own**. The verdict does not change: a round closes only with a green run.
"""

import fnmatch
import inspect
import re
import subprocess
from dataclasses import dataclass, field

from . import deps
from .config import ROOT

ROUND_FILES = ("improvements/improvement-cycles/*", "improvements/improvement-status.md",
               "improvements/brainstorm/*")
DOC_FILES = ("docs/*", "README.md", "README-HU.md", "ale-spec-directory-structure.md")
GATES = ("T0/gates/*", "T0/static/*")
INSTALLS = ("T0/install/*",)


@dataclass
class Selection:
    base: str
    head: str
    files: list = field(default_factory=list)
    reasons: dict = field(default_factory=dict)      # case id -> [reason, …]
    patterns: dict = field(default_factory=dict)     # pattern -> [reason, …]
    unmapped: list = field(default_factory=list)

    def want(self, patterns, reason):
        for p in patterns:
            self.patterns.setdefault(p, [])
            if reason not in self.patterns[p]:
                self.patterns[p].append(reason)

    def apply(self, cases):
        """The cases matching the collected patterns, each with its reasons."""
        picked = []
        for case in cases:
            why = []
            for pattern, reasons in self.patterns.items():
                if _match(case, pattern):
                    why += [r for r in reasons if r not in why]
            if why:
                self.reasons[case.id] = why
                picked.append(case)
        if picked:
            for case in cases:
                if case.id == "T0/completeness" and case not in picked:
                    self.reasons[case.id] = ["every targeted run: completeness"]
                    picked.append(case)
        return picked

    def as_dict(self):
        return {"base": self.base, "head": self.head, "files": self.files,
                "unmapped": self.unmapped, "reasons": self.reasons}


def _match(case, pattern):
    if pattern.startswith("module:"):
        return getattr(case.run, "__module__", "") == pattern[len("module:"):]
    if pattern.startswith("mentions:"):
        return case.id.startswith("T0/scripts/") and pattern[len("mentions:"):] in _source(case)
    return fnmatch.fnmatchcase(case.id, pattern)


_SOURCES = {}


def _source(case):
    if case.id not in _SOURCES:
        try:
            _SOURCES[case.id] = inspect.getsource(case.run)
        except (OSError, TypeError):
            _SOURCES[case.id] = ""
    return _SOURCES[case.id]


# ── git ─────────────────────────────────────────────────────────────────────

def _git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def round_base(since=None):
    """The round's starting commit: `--since`, or the merge base of `HEAD` and `main`
    (`origin/main` if there is no local `main`)."""
    if since:
        return _git("rev-parse", "--verify", f"{since}^{{commit}}").strip()
    for main in ("main", "origin/main"):
        base = _git("merge-base", "HEAD", main).strip()
        if base:
            return base
    return ""


def changed_files(base):
    """The files changed since the base: committed, staged, unstaged and untracked."""
    names = set(_git("diff", "--name-only", base).split("\n"))
    names |= set(_git("ls-files", "--others", "--exclude-standard").split("\n"))
    return sorted(n for n in names if n)


def changed_lines(base, path):
    """The added and removed lines of one file since the base (without the diff markers)."""
    out = _git("diff", "--unified=0", base, "--", path)
    if not out and not _git("ls-files", "--", path).strip():
        p = ROOT / path
        return p.read_text(encoding="utf-8", errors="replace").splitlines() if p.is_file() else []
    return [l[1:] for l in out.splitlines()
            if l[:1] in "+-" and not l.startswith(("+++", "---"))]


# ── the mapping ─────────────────────────────────────────────────────────────

def _group(stem):
    return stem.replace("_", "-")


def _importers(name):
    """The product scripts that import `name` (transitively), the script itself included."""
    out = {name}
    for p in (ROOT / "prompts" / "scripts").glob("*.py"):
        if name in deps.script_closure(p.name):
            out.add(p.name)
    return out


def _script_patterns(sel, filename, reason):
    for s in sorted(_importers(filename)):
        stem = s.rsplit(".", 1)[0]
        why = reason if s == filename else f"{reason} (imported by {s})"
        sel.want([f"T0/scripts/{_group(stem)}/*", f"T0/scripts/training-banner/gates-{_group(stem)}",
                  f"mentions:{s}"], why)


CASE_LINE = re.compile(r"^#\s*@case\s+(\S+)\s*(.*)$")
SWITCH = re.compile(r"(?<![\w-])(--[a-z][a-z0-9-]+|-[A-Z][A-Za-z]+)")
QUOTED = re.compile(r"\"([^\"]{6,})\"|'([^']{6,})'")


def _installer_cases():
    """The `# @case` lines of the bats file: id -> (switches, errors)."""
    out = {}
    path = ROOT / "tests" / "bats" / "install.bats"
    for line in path.read_text(encoding="utf-8").splitlines() if path.is_file() else []:
        m = CASE_LINE.match(line)
        if not m:
            continue
        rest = m.group(2)
        sw = re.search(r"switches=(\S+)", rest)
        er = re.search(r'errors="([^"]*)"', rest)
        out[m.group(1)] = (set(sw.group(1).split(",")) if sw else set(),
                           [e for e in (er.group(1).split("|") if er else []) if e])
    return out


def _installer(sel, base, path):
    reason = f"installer changed: {path}"
    lines = [l for l in changed_lines(base, path) if l.strip() and not l.strip().startswith("#")]
    table = _installer_cases()
    hit, uncovered = set(), []
    for line in lines:
        tokens = {_ps_to_sh(t) for t in SWITCH.findall(line)}
        texts = [a or b for a, b in QUOTED.findall(line)]
        ids = {cid for cid, (sw, errs) in table.items()
               if tokens & sw or any(e in t or t in e for e in errs for t in texts)}
        if ids:
            hit |= ids
        else:
            uncovered.append(line.strip())
    if uncovered or not lines:
        sel.want(["T1/*", "T1p/*"], f"{reason} — a change inside a function "
                                    f"(e.g. `{uncovered[0][:60] if uncovered else '…'}`): the whole T1 / T1′")
    else:
        for cid in sorted(hit):
            sel.want([f"T1/bats/{cid}", f"T1/bash32/{cid}", f"T1p/pester/{cid}"],
                     f"{reason} — the case names a changed switch or message")
        sel.want(["T1p/equal"], f"{reason} — the .sh and .ps1 trees stay byte-identical")
    sel.want(["T0/static/shell-compat"] + list(INSTALLS), reason)


def _ps_to_sh(token):
    """`-TrainingMode` → `--training-mode`, so the PowerShell lines match the bats table."""
    if token.startswith("--"):
        return token
    return "--" + re.sub(r"(?<!^)([A-Z])", r"-\1", token[1:]).lower()


def _ci_agents_named(base, path):
    from . import matrix
    text = "\n".join(changed_lines(base, path))
    return sorted(a for a in matrix.ci_agents() if a and a in text) if hasattr(matrix, "ci_agents") else []


def map_file(sel, base, path):
    """Adds the patterns of one changed file to the selection."""
    p = path
    if any(fnmatch.fnmatchcase(p, g) for g in ROUND_FILES):
        return
    if p.startswith("prompts/scripts/"):
        name = p.rsplit("/", 1)[-1]
        if name.endswith((".py", ".sh")):
            _script_patterns(sel, name, f"script changed: {p}")
        sel.want(["T0/static/script-messages", "T0/completeness"] + list(INSTALLS),
                 f"installed script changed: {p}")
        return
    if p.startswith("prompts/ci/"):
        name = p.rsplit("/", 1)[-1]
        stem = name.rsplit(".", 1)[0]
        agents = _ci_agents_named(base, p)
        sel.want([f"T0/scripts/{stem}/*", f"mentions:{name}"], f"CI script changed: {p}")
        sel.want([f"T1/selftest/*/{a}" for a in agents] if agents else ["T1/selftest/*"],
                 f"CI script changed: {p}" + (f" (CI agents named: {', '.join(agents)})" if agents else ""))
        sel.want(list(INSTALLS), f"installed CI script changed: {p}")
        return
    if p.startswith("prompts/plugins/"):
        plugin = p.split("/")[2]
        g = _group(plugin)
        sel.want([f"T0/scripts/{g}/*", f"T0/scripts/{g}-*/*", f"module:lib.t0plugins_{plugin.replace('-', '_')}",
                  "T0/scripts/plugins/*", "T0/scripts/factory-plugins/*", "T0/scripts/plugin-loader/*",
                  f"mentions:plugins/{plugin}"], f"factory plugin changed: {p}")
        sel.want(list(INSTALLS), f"installed plugin changed: {p}")
        return
    if p.startswith(("prompts/skills-", "prompts/agents-", "prompts/shared-", "prompts/lang/",
                     "prompts/hooks/", "prompts/cli/", "prompts/models.json")):
        reason = f"prompt changed: {p}"
        sel.want(list(GATES) + list(INSTALLS) + ["T0/codex-commands", "T0/readme-templates"], reason)
        if "/training/" in p:
            sel.want(["T0/training-mode/claude"], f"training variant changed: {p}")
        if p.startswith("prompts/lang/") and p.endswith(".json"):
            _script_patterns(sel, "lang_keys.py", f"language table changed: {p}")
        return
    if p in ("install.sh", "install.ps1"):
        _installer(sel, base, p)
        return
    if p in ("install-plugin.sh", "install-plugin.ps1"):
        sel.want(["T0/scripts/factory-plugins/*", "mentions:install-plugin"] + list(INSTALLS),
                 f"plugin installer changed: {p}")
        return
    if p == "VERSION":
        sel.want(["T0/version-verify", "T0/scripts/alespec-version/*"] + list(INSTALLS), f"version changed: {p}")
        return
    if any(fnmatch.fnmatchcase(p, g) for g in DOC_FILES):
        sel.want(["T0/gates/docs-tree", "T0/gates/product-text"], f"documentation changed: {p}")
        return
    if p.startswith("tests/"):
        _tests(sel, p)
        return
    if p.startswith("improvements/scripts/"):
        stem = p.rsplit("/", 1)[-1].rsplit(".", 1)[0]
        sel.want([f"T0/scripts/{_group(stem)}/*", f"mentions:{stem}"], f"developer script changed: {p}")
        return
    if p.startswith("improvements/"):
        sel.want(["T0/static/asdev-english"], f"developer toolkit text changed: {p}")
        return
    sel.unmapped.append(p)
    sel.want(list(GATES) + ["T0/completeness"], f"unmapped file changed: {p}")


# test modules that are the runner itself: their change is measured by the runner's own cases
RUNNER_MODULES = ("tests/run-framework-test.py", "tests/lib/runner.py", "tests/lib/cases.py",
                  "tests/lib/config.py", "tests/lib/plan.py", "tests/lib/targeted.py",
                  "tests/lib/deps.py", "tests/lib/catalog.py", "tests/lib/matrix.py")


def _tests(sel, p):
    reason = f"test suite changed: {p}"
    if p in RUNNER_MODULES:
        sel.want(["T0/scripts/targeted/*", "T0/scripts/framework-test/*", "T0/e2e-retry/*",
                  "T0/completeness"], reason)
        if p == "tests/lib/matrix.py":
            sel.want(list(INSTALLS), reason)
        return
    if p.startswith("tests/lib/") and p.endswith(".py"):
        mod = p[len("tests/"):-len(".py")].replace("/", ".")
        sel.want([f"module:{mod}"], reason)
        if mod == "lib.layout":
            sel.want(list(INSTALLS) + ["T1p/equal"], reason)
        return
    if p.startswith("tests/bats/"):
        sel.want(["T1/*"], reason)
        return
    if p.startswith("tests/pester/") or p.startswith("tests/Containerfile"):
        sel.want(["T1p/*"] if "pester" in p or p == "tests/Containerfile" else ["T1/bash32/*"], reason)
        return
    if p.startswith("tests/golden/"):
        sel.want(list(INSTALLS), reason)
        return
    if p.startswith("tests/t0-data/"):
        sel.want(["module:lib.t0scripts"], reason)
        return
    if p.startswith(("tests/answers/", "tests/fixture/", "tests/tools/")):
        sel.want(["T0/e2e-retry/*", "T0/scripts/gh-stub/*", "T0/scripts/glab-stub/*"], reason)
        return
    if p.startswith(("tests/cycle-trial/", "tests/test-LLD.md")):
        sel.want(["T0/scripts/cycle-trial/*"], reason)
        return
    if p.startswith(("tests/script-calls", "tests/script_calls.py")):
        sel.want(["T0/gates/docs-tree", "mentions:script_calls"], reason)
        return
    sel.unmapped.append(p)
    sel.want(list(GATES) + ["T0/completeness"], f"unmapped test file changed: {p}")


def select(since=None):
    """The selection for the round's diff (before applying it to the cases)."""
    base = round_base(since)
    head = _git("rev-parse", "HEAD").strip()
    sel = Selection(base=base, head=head)
    if not base:
        sel.unmapped.append("<no base: neither `main` nor `origin/main`>")
        sel.want(list(GATES) + ["T0/completeness"], "no base commit found")
        return sel
    sel.files = changed_files(base)
    for path in sel.files:
        map_file(sel, base, path)
    return sel


# ── the baseline run (inherited failures) ───────────────────────────────────

_NOISE = re.compile(r"/tmp/[^\s:'\"`)]+|alespec-ft-\w+|\b\d+(?:\.\d+)?\b")


def normalise_reason(text):
    """The failure reason without temporary paths and numbers — so the base and the head can be
    compared."""
    return _NOISE.sub("#", (text or "").strip().splitlines()[0] if (text or "").strip() else "")


def split_failures(own_records, base_records):
    """(own, inherited): a failure is inherited if the same case fails on the base with the same
    (normalised) reason."""
    base_fail = {r["id"]: normalise_reason(r.get("reason")) for r in base_records if r["status"] == "fail"}
    own, inherited = [], []
    for r in own_records:
        if r["status"] != "fail":
            continue
        if r["id"] in base_fail and base_fail[r["id"]] == normalise_reason(r.get("reason")):
            inherited.append(r["id"])
        else:
            own.append(r["id"])
    return own, inherited
