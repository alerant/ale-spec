"""T1 — az `install.sh` ágai (`bats`), és a CI-belépők tokenköltség nélküli esetei.

- `T1/bats/<T1-NNN>` — a `tests/bats/install.bats` esetei, egyenként (`bats -f`); a
  lefedettséget a `# @case` sor mondja meg (kapcsolók, hibaüzenetek, platformok,
  CI-ágensek);
- `T1/selftest/<kombináció>` — minden centralizált telepítésen a
  `.ci/ci-run-skill.sh --selftest` (a parancs-összeállítás, a végrehajtható fájl és a
  kapu-scriptek, hitelesítés nélkül).
"""

import os
import re
import shutil
from pathlib import Path

from . import layout, matrix
from .cases import Case, Result
from .config import TESTS

BATS_DIR = TESTS / "bats"
_CASE = re.compile(r"^# @case (T1-\d{3})(.*)$", re.MULTILINE)
_ATTR = re.compile(r'(\w+)=("[^"]*"|\S+)')


def parse_annotations(path):
    """{eset: {"switches": set, "errors": set, "platforms": set, "ci": set}}."""
    out = {}
    for m in _CASE.finditer(path.read_text(encoding="utf-8")):
        attrs = {"switches": set(), "errors": set(), "platforms": set(), "ci": set()}
        for key, raw in _ATTR.findall(m.group(2)):
            raw = raw.strip('"')
            if key == "errors":
                attrs["errors"] |= {x for x in raw.split("|") if x}
            elif key in attrs:
                attrs[key] |= {x for x in raw.split(",") if x}
        out[m.group(1)] = attrs
    return out


def catalog():
    ann = parse_annotations(BATS_DIR / "install.bats")
    cat = {"switches": set(), "errors": set(), "platforms": set(), "ci_agents": set(), "cases": set(ann)}
    for a in ann.values():
        cat["switches"] |= a["switches"]
        cat["errors"] |= a["errors"]
        cat["platforms"] |= a["platforms"]
        cat["ci_agents"] |= a["ci"]
    # a selftest minden platform × CI-ágens kombinációt lefed
    cat["ci_agents"] |= set(matrix.ci_agents())
    return cat


def _bats_case(case_id):
    def run(ctx):
        if not shutil.which("bats"):
            return Result("fail", "a `bats` nincs telepítve (dnf/apt install bats)")
        r = ctx.run(["bats", "--tap", "-f", f"^{case_id} ", str(BATS_DIR / "install.bats")],
                    cwd=TESTS, stdin_devnull=True)
        if r.returncode == 0 and re.search(r"^ok \d+ ", r.stdout, re.MULTILINE):
            return Result("pass")
        failed = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith(("not ok", "#"))]
        return Result("fail", " | ".join(failed[:4])[:300] or f"rc={r.returncode}")
    return run


# A CI-ágens a skillt név szerint hívja, a látott telepítésből. A `copilot` ág selftestje
# ezt ellenőrzi is (`copilot skill list`): ha a projekt telepítése olyan platformé, amelynek
# a skilljeit a Copilot nem olvassa (mérve: a `.cursor/skills/`-et nem; a `.claude/` és az
# `.agents/` alattit igen), a helyes eredmény a piros selftest, az újratelepítés parancsával.
COPILOT_MISMATCH_MARK = "--platform copilot"


def _selftest_case(combo):
    def run(ctx):
        dest = ctx.workdir / "proj"
        dest.mkdir()
        res = layout.install(combo, dest)
        if res.returncode != 0:
            return Result("fail", f"a telepítés bukott (rc={res.returncode})")
        env = dict(os.environ)
        if combo.ci_agent == "antigravity" and not env.get("GEMINI_API_KEY"):
            # a T1 tokenköltség nélküli: a selftest csak a kulcs MEGLÉTÉT nézi, a
            # valódi hitelesítést a T2 CI-esete méri
            env["GEMINI_API_KEY"] = "t1-selftest-dummy"
        r = ctx.run(["bash", ".ci/ci-run-skill.sh", "--selftest"], cwd=dest, stdin_devnull=True,
                    timeout=120, env=env)
        out = r.stdout + r.stderr
        bad = [l.strip() for l in out.splitlines() if "✗" in l]
        if r.returncode == 0:
            return Result("pass")
        if r.returncode == 2 and combo.ci_agent == "copilot" and combo.platform != "copilot" \
                and COPILOT_MISMATCH_MARK in out and len(bad) == 1:
            return Result("pass", "", {"expected": "a Copilot nem látja ennek a platformnak a skilljeit — "
                                                   "a selftest ezt jelzi"})
        return Result("fail", f"--selftest rc={r.returncode}: {' | '.join(bad[:3])}"[:300])
    return run


def cases(scope, selection):
    out = []
    for case_id in sorted(parse_annotations(BATS_DIR / "install.bats")):
        out.append(Case(id=f"T1/bats/{case_id}", layer="T1", run=_bats_case(case_id)))
    for combo in selection.combos():
        if combo.ci_agent:
            out.append(Case(id=f"T1/selftest/{combo.key}", layer="T1", run=_selftest_case(combo),
                            tags={"combo": combo.key, "platform": combo.platform,
                                  "ci_agent": combo.ci_agent}))
    return out
