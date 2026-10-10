"""A fixture-projekt és a kiinduló állapotok.

- `tests/fixture/` — egy apró, futtatható, függőség nélküli projekt (Python + `unittest`);
- `tests/states/<név>/<projekt-nyelv>/` — egy skill kiinduló állapota: a fixture-re
  másolandó fájlok (`files/`) és a `state.json`:

      {"skill": "<skill stem>",          # melyik skill indul innen
       "cycle": "specs/cycle-01-…",       # a ciklus mappája (ha van)
       "gates": [{"cmd": ["analyze-gate-check.py", "{cycle}", "--plan-only"],
                  "expect": 0}],          # a keret szerkezeti kapui az állapot szintjén
       "prompt": "…"}                     # a T3 esetének feladata (a skill hívása)

A T0 minden állapotot lefuttat a saját kapuin: az elavult állapot (a keret szerkezete
közben változott) `fail` — így a régi szerkezeten nem lehet hamisan zöld a T3.
"""

import json
import shutil
import subprocess
from pathlib import Path

from . import layout, matrix
from .cases import Result
from .config import FIXTURE


def load_state(state_dir):
    return json.loads((Path(state_dir) / "state.json").read_text(encoding="utf-8"))


def materialise(ctx, state_dir, combo, dest=None, git=True):
    """A fixture + az állapot fájljai + a keret telepítése egy friss mappába."""
    dest = Path(dest or (ctx.workdir / "proj"))
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(FIXTURE, dest)
    files = Path(state_dir) / "files"
    if files.is_dir():
        shutil.copytree(files, dest, dirs_exist_ok=True)
    if git:
        env = {"GIT_AUTHOR_NAME": "fixture", "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
               "GIT_COMMITTER_NAME": "fixture", "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
               "GIT_AUTHOR_DATE": "2026-01-01T00:00:00Z", "GIT_COMMITTER_DATE": "2026-01-01T00:00:00Z"}
        for cmd in (["git", "init", "-q", "-b", "main"], ["git", "add", "-A"],
                    ["git", "commit", "-q", "-m", "fixture"]):
            r = subprocess.run(cmd, cwd=dest, capture_output=True, text=True,
                               env={**__import__("os").environ, **env})
            if r.returncode != 0:
                raise RuntimeError(f"{' '.join(cmd)}: {r.stderr.strip()}")
    res = layout.install(combo, dest)
    if res.returncode != 0:
        raise RuntimeError(f"a telepítés bukott (rc={res.returncode}): {res.stderr[-500:]}")
    return dest


def run_gates(ctx, dest, combo, state):
    """Az állapot kapui a telepített scriptekkel; a problémák listája."""
    problems = []
    sdir = dest / layout.SCRIPTS_DIR[combo.platform]
    cycle = state.get("cycle", "")
    for gate in state.get("gates", []):
        cmd = [part.replace("{cycle}", cycle) for part in gate["cmd"]]
        script = sdir / cmd[0]
        argv = (["python3", str(script)] if script.suffix == ".py" else ["bash", str(script)]) + cmd[1:]
        r = ctx.run(argv, cwd=dest, stdin_devnull=True, timeout=120)
        want = gate.get("expect", 0)
        if r.returncode != want:
            tail = (r.stdout + r.stderr).strip().splitlines()[-3:]
            problems.append(f"{' '.join(cmd)}: rc={r.returncode} (várt {want}) — {' | '.join(tail)}")
    return problems


def check_state(ctx, state_dir):
    state = load_state(state_dir)
    lang = Path(state_dir).name
    combo = matrix.Combo("claude", "en", lang)
    try:
        dest = materialise(ctx, state_dir, combo)
    except RuntimeError as exc:
        return Result("fail", str(exc))
    problems = run_gates(ctx, dest, combo, state)
    for p in problems:
        ctx.log("✗ " + p)
    if problems:
        return Result("fail", f"az állapot elavult vagy hibás — {problems[0]}")
    return Result("pass")
