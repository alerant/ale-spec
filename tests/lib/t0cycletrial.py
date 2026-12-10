"""`improvements/scripts/cycle-trial.py` — the cycle trial's helper (`L38-D28`, `E28`), token-free.

- `cycle-trial/reset-local`: against a local bare repository (`CYCLE_TRIAL_REMOTE`), `reset` deletes every branch and
  tag but the default one, and resets that to one empty commit (GitHub refuses to delete the default branch); a
  second `reset` deletes nothing.
- `cycle-trial/seed-gate`: a state recorded with `snapshot` (here from the `after-03b-hu` fixture) seeded into an empty
  project is accepted by the next step's entry gate (the planning gate of `04`, `--plan-only`); a step without a
  recorded state before it is refused (`exit 1`); every state recorded under `tests/cycle-trial/states/` passes the
  same check.
- `cycle-trial/answer-sheets`: every step has its answer sheet in both languages; the setup's sheet names every table
  row of `setup-engine.py`, the spec's and the test plan's sheet the test LLD's acceptance criteria and test rows.
"""

import json
import os
import re
import shutil
import sys

from .cases import Result
from .config import ROOT
from .t0scripts import GIT_ENV, SCRIPTS, _nx_state, git

TOOL = ROOT / "improvements" / "scripts" / "cycle-trial.py"
TRIAL = ROOT / "tests" / "cycle-trial"
# The entry gate of a step, run on the seeded project: (step, the gate's arguments after the cycle folder).
ENTRY_GATES = {"04-write-tasks": ("--plan-only",), "05-analyze": ("--plan-only",)}


def _load():
    import importlib.util
    spec = importlib.util.spec_from_file_location("cycle_trial", TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _ct(ctx, *args, env=None):
    full = {k: v for k, v in os.environ.items() if not k.startswith("CYCLE_TRIAL_")}
    full.update(GIT_ENV, **(env or {}))
    return ctx.run([sys.executable, str(TOOL), *args], cwd=ROOT, env=full, stdin_devnull=True, timeout=120)


def _reset_local(ctx):
    problems = []
    bare = ctx.workdir / "remote.git"
    git(ctx.workdir, "init", "-q", "--bare", "-b", "main", str(bare))
    work = ctx.workdir / "work"
    git(ctx.workdir, "init", "-q", "-b", "main", str(work))
    (work / "a.txt").write_text("a\n", encoding="utf-8")
    git(work, "add", "-A")
    git(work, "commit", "-q", "-m", "a")
    git(work, "branch", "feature/cycle-01-core")
    git(work, "tag", "v0.1.0")
    git(work, "push", "-q", str(bare), "main", "feature/cycle-01-core", "v0.1.0")
    env = {"CYCLE_TRIAL_REMOTE": str(bare)}
    r = _ct(ctx, "reset", env=env)
    if r.returncode != 0 or "is reset (2 refs deleted; main on one empty commit)" not in r.stdout:
        problems.append(f"first reset: rc={r.returncode} {(r.stdout + r.stderr).strip()[-200:]}")
    left = [line.split("\t")[1] for line in git(ctx.workdir, "ls-remote", str(bare)).stdout.splitlines()]
    if left != ["HEAD", "refs/heads/main"] and left != ["refs/heads/main"]:
        problems.append(f"refs on the remote: {left}")
    log = git(ctx.workdir, "--git-dir", str(bare), "log", "--format=%s", "main").stdout.split("\n")
    if [l for l in log if l] != ["trial repository — reset"]:
        problems.append(f"main is not one empty commit: {log[:3]}")
    r = _ct(ctx, "reset", env=env)
    if r.returncode != 0 or "(0 refs deleted" not in r.stdout:
        problems.append(f"second reset: rc={r.returncode} {(r.stdout + r.stderr).strip()[-200:]}")
    return Result("fail", "; ".join(problems)) if problems else Result("pass")


def _tools(ctx, lang):
    """A copy of the product's scripts with the project language's keys (`lang-keys.json`), as an installation has."""
    d = ctx.workdir / f"tools-{lang}"
    if not d.is_dir():
        shutil.copytree(SCRIPTS, d / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(SCRIPTS.parent / "lang", d / "lang")
        status = json.loads((SCRIPTS.parent / "lang" / "status-keys.json").read_text(encoding="utf-8"))[lang]
        (d / "scripts" / "lang-keys.json").write_text(json.dumps(dict({"lang": lang}, **status), ensure_ascii=False),
                                                      encoding="utf-8")
        (d / "alespec-install.json").write_text(json.dumps({"schema": 2, "platform": "claude", "files": {}}) + "\n",
                                                encoding="utf-8")
    return d / "scripts"


def _lang(root):
    conv = root / "conventions.md"
    text = conv.read_text(encoding="utf-8") if conv.is_file() else ""
    return "en" if re.search(r"(?m)^## (Architecture|Test execution)\b", text) else "hu"


def _cycle(root):
    plans = sorted(root.glob("specs/cycle-*/plan.md"))
    return plans[0].parent.relative_to(root).as_posix() if plans else None


def _seed_and_gate(ctx, states, until, name, problems):
    proj = ctx.workdir / name
    git(ctx.workdir, "init", "-q", "-b", "main", str(proj))
    (proj / "README.md").write_text("trial\n", encoding="utf-8")
    git(proj, "add", "-A")
    git(proj, "commit", "-q", "-m", "init")
    r = _ct(ctx, "seed", str(proj), "--until", until, env={"CYCLE_TRIAL_STATES": str(states)})
    if r.returncode != 0:
        problems.append(f"seed --until {until}: rc={r.returncode} {(r.stdout + r.stderr).strip()[-200:]}")
        return
    if git(proj, "status", "--porcelain").stdout.strip():
        problems.append(f"seed --until {until}: the seeded state is not committed")
    cycle = _cycle(proj)
    gate = ENTRY_GATES.get(until)
    if gate and not cycle:
        problems.append(f"seed --until {until}: no cycle folder with a plan")
    elif gate:
        tools = _tools(ctx, _lang(proj))
        r = ctx.run([sys.executable, str(tools / "analyze-gate-check.py"), cycle, *gate], cwd=proj,
                    stdin_devnull=True, timeout=120)
        if r.returncode != 0:
            problems.append(f"the entry gate of {until} refuses the seeded state: "
                            f"{(r.stdout + r.stderr).strip()[-300:]}")


def _seed_gate(ctx):
    problems = []
    fixture, _ = _nx_state(ctx)
    states = ctx.workdir / "states"
    r = _ct(ctx, "snapshot", str(fixture), "03b-write-test-plan", env={"CYCLE_TRIAL_STATES": str(states)})
    if r.returncode != 0 or not (states / "03b-write-test-plan").is_dir():
        return Result("fail", f"snapshot: rc={r.returncode} {(r.stdout + r.stderr).strip()[-200:]}")
    if any(p.name.startswith(".claude") for p in (states / "03b-write-test-plan").iterdir()):
        problems.append("the snapshot holds the framework's own files")
    _seed_and_gate(ctx, states, "04-write-tasks", "seeded-fixture", problems)
    proj = ctx.workdir / "no-state"
    git(ctx.workdir, "init", "-q", "-b", "main", str(proj))
    r = _ct(ctx, "seed", str(proj), "--until", "06-implement", env={"CYCLE_TRIAL_STATES": str(states)})
    if r.returncode != 1 or "no recorded state after 05-analyze" not in r.stderr:
        problems.append(f"seed without a recorded state: rc={r.returncode} {r.stderr.strip()[-200:]}")
    steps = _load().STEPS
    recorded = TRIAL / "states"
    for d in sorted(p for p in recorded.iterdir() if p.is_dir()) if recorded.is_dir() else []:
        if d.name not in steps:
            problems.append(f"tests/cycle-trial/states/{d.name}: not a step")
            continue
        i = steps.index(d.name)
        if i + 1 < len(steps):
            _seed_and_gate(ctx, recorded, steps[i + 1], f"seeded-{d.name}", problems)
    return Result("fail", "; ".join(problems)) if problems else Result("pass")


def _answer_sheets(ctx):
    problems = []
    mod = _load()
    table_rows = sorted(set(re.findall(r'table="(T\d+)"', (SCRIPTS / "setup-engine.py").read_text(encoding="utf-8"))))
    for step in mod.STEPS:
        for lang in ("en", "hu"):
            sheet = TRIAL / "answers" / f"{step}.{lang}.md"
            if not sheet.is_file():
                problems.append(f"missing: {sheet.relative_to(ROOT)}")
                continue
            text = sheet.read_text(encoding="utf-8")
            need = list(mod.REQUIRED.get(step, ()))
            if step == "00-project-setup":
                need += table_rows
            missing = [t for t in need if not re.search(rf"(?<![\w-]){re.escape(t)}(?![\w-])", text)]
            if missing:
                problems.append(f"{sheet.relative_to(ROOT)}: does not name {', '.join(missing)}")
    if not table_rows:
        problems.append("no table row found in setup-engine.py")
    return Result("fail", "; ".join(problems)) if problems else Result("pass")


CASES = [
    ("cycle-trial/reset-local", _reset_local),
    ("cycle-trial/seed-gate", _seed_gate),
    ("cycle-trial/answer-sheets", _answer_sheets),
]
