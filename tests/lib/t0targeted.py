"""T0 cases of the targeted run (`tests/lib/targeted.py`), token-free.

The mapping is measured on the real case list (the cases of a full `auto` selection), with the
changed files given directly — so the cases do not depend on the state of the branch:

- `targeted/script-change`: a product script → its own cases and its importers' cases, not the
  installers' or an unrelated script's cases;
- `targeted/skill-change`: a skill → the static gates and the installation matrix, no script
  case; a training variant also `T0/training-mode/claude`;
- `targeted/installer-change`: a changed switch line → only the cases naming the switch (+ the
  equivalence check); a line inside a function → the whole T1 / T1′;
- `targeted/round-files-only`: only the round's own files → no case at all;
- `targeted/reasons`: every selected case has a reason (what `--dry-run` prints);
- `targeted/baseline-split`: a failure that the base gives with the same reason is inherited, a
  new one is the round's own; the temporary paths and numbers do not count.
"""

from . import targeted
from .cases import Result


class _Sel:
    """A full `auto` selection — every case of the token-free layers."""
    layers = set()
    skills = set()
    prompt_langs = set()
    project_langs = set()
    accept = False
    e2e_lang = None
    model = None
    testmo_live = False
    base = "main"
    plan = None

    def lang_pairs(self):
        from . import matrix
        return matrix.lang_pairs()

    def combos(self):
        from . import matrix
        return matrix.full_matrix()


_ALL = []


def all_cases():
    if not _ALL:
        from . import cases
        got, _ = cases.collect({"T0", "T1", "T1p"}, _Sel())
        _ALL.extend(got)
    return _ALL


def pick(files, lines=None):
    """The selected case IDs for the given changed files; `lines` replaces the diff of a file."""
    sel = targeted.Selection(base="BASE", head="HEAD", files=list(files))
    orig = targeted.changed_lines
    if lines is not None:
        targeted.changed_lines = lambda base, path: lines.get(path, [])
    try:
        for f in files:
            targeted.map_file(sel, "BASE", f)
    finally:
        targeted.changed_lines = orig
    picked = sel.apply(all_cases())
    return {c.id for c in picked}, sel


def _done(problems):
    return Result("fail", problems[0][:300]) if problems else Result("pass")


def _script_change(ctx):
    ids, _ = pick(["prompts/scripts/cycle-status.py"])
    problems = []
    if not any(i.startswith("T0/scripts/cycle-status/") for i in ids):
        problems.append("no T0/scripts/cycle-status/* case selected")
    for bad in ("T1/", "T1p/", "T0/scripts/jira/", "T0/gates/"):
        if any(i.startswith(bad) for i in ids):
            problems.append(f"unrelated cases selected: {bad}*")
    ids2, _ = pick(["prompts/scripts/doc_parsers.py"])
    if not any(i.startswith("T0/scripts/analyze-gate-check/") for i in ids2):
        problems.append("doc_parsers.py: the importer analyze-gate-check.py's cases are missing")
    ctx.log(f"cycle-status.py → {len(ids)} cases; doc_parsers.py → {len(ids2)} cases")
    return _done(problems)


def _skill_change(ctx):
    ids, _ = pick(["prompts/skills-hu/02-write-spec.md"])
    problems = []
    for want in ("T0/gates/lang-parity", "T0/gates/lang-parity-strict", "T0/gates/product-text",
                 "T0/gates/docs-tree", "T0/install/claude/hu-hu/isolated", "T0/install/claude/en-en/isolated"):
        if want not in ids:
            problems.append(f"skill change: {want} missing")
    if any(i.startswith(("T0/scripts/", "T1/", "T1p/")) for i in ids):
        problems.append("skill change: script or installer cases selected")
    if "T0/training-mode/claude" in ids:
        problems.append("skill change outside training/: T0/training-mode/claude selected")
    ids2, _ = pick(["prompts/skills-en/training/05-analyze.md"])
    if "T0/training-mode/claude" not in ids2:
        problems.append("training change: T0/training-mode/claude missing")
    ctx.log(f"02-write-spec → {len(ids)} cases; training/05 → {len(ids2)} cases")
    return _done(problems)


def _installer_change(ctx):
    problems = []
    ids, _ = pick(["install.sh"], {"install.sh": ['    --training-mode) TRAINING_MODE=1; shift ;;']})
    t1 = {i for i in ids if i.startswith("T1/bats/")}
    if not t1:
        problems.append("switch line: no T1 case selected")
    total = sum(1 for c in all_cases() if c.id.startswith("T1/bats/"))
    if len(t1) >= total:
        problems.append(f"switch line: the whole T1 selected ({len(t1)}/{total})")
    if "T1p/equal" not in ids:
        problems.append("switch line: T1p/equal missing")
    ids2, sel2 = pick(["install.sh"], {"install.sh": ['  local tmp_dir="$1"']})
    t1b = {i for i in ids2 if i.startswith("T1/bats/")}
    if len(t1b) != total:
        problems.append(f"line inside a function: {len(t1b)}/{total} T1 cases (expected all)")
    if not any("inside a function" in r for rs in sel2.patterns.values() for r in rs):
        problems.append("line inside a function: the reason does not say so")
    ctx.log(f"switch line → {len(t1)} T1 cases; function line → {len(t1b)}")
    return _done(problems)


def _round_files_only(ctx):
    ids, _ = pick(["improvements/improvement-cycles/improve-list99.md",
                   "improvements/improvement-cycles/improve-list99-tasks.md",
                   "improvements/improvement-status.md"])
    return _done([f"round files only: {len(ids)} cases selected (expected 0)"] if ids else [])


def _reasons(ctx):
    ids, sel = pick(["prompts/scripts/phase-close.py", "docs/en/full-flow.md", "install.ps1"],
                    {"install.ps1": ["  [switch]$TrainingMode,"]})
    missing = [i for i in ids if not sel.reasons.get(i)]
    problems = [f"{len(missing)} selected case(s) without a reason, e.g. {missing[0]}"] if missing else []
    if "T0/gates/docs-tree" not in ids:
        problems.append("documentation change: T0/gates/docs-tree missing")
    if "T0/completeness" not in ids:
        problems.append("T0/completeness is not in the targeted run")
    ids2, sel2 = pick(["docs/en/full-flow.md"])
    if "T0/completeness" not in ids2 or not sel2.reasons.get("T0/completeness"):
        problems.append("documentation change only: T0/completeness missing (every non-empty run has it)")
    return _done(problems)


def _baseline_split(ctx):
    head = [{"id": "a", "status": "fail", "reason": "rc=1 in /tmp/alespec-ft-x1/proj: 3 hits"},
            {"id": "b", "status": "fail", "reason": "new check failed"},
            {"id": "c", "status": "pass", "reason": ""}]
    base = [{"id": "a", "status": "fail", "reason": "rc=1 in /tmp/alespec-ft-zz9/proj: 5 hits"},
            {"id": "b", "status": "fail", "reason": "script not found"}]
    own, inherited = targeted.split_failures(head, base)
    if own != ["b"] or inherited != ["a"]:
        return Result("fail", f"split: own={own}, inherited={inherited} (expected ['b'] / ['a'])")
    return Result("pass")


CASES = [
    ("targeted/script-change", _script_change),
    ("targeted/skill-change", _skill_change),
    ("targeted/installer-change", _installer_change),
    ("targeted/round-files-only", _round_files_only),
    ("targeted/reasons", _reasons),
    ("targeted/baseline-split", _baseline_split),
]
