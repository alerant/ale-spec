"""T1 — az `install.sh` ágai (`bats`), és a CI-belépők tokenköltség nélküli esetei.

- `T1/bats/<T1-NNN>` — a `tests/bats/install.bats` és az `install-plugin.bats` (az
  `install-plugin.sh`) esetei, egyenként (`bats -f`); a lefedettséget a `# @case` sor mondja
  meg (kapcsolók, hibaüzenetek, platformok, CI-ágensek);
- `T1/bash32/<T1-NNN>` — a telepítőt a standard bemenetről hajtó (interaktív) esetek még
  egyszer, a `tests/Containerfile.bash32` képében: a telepítőt bash 3.2 futtatja (a macOS
  gyári bash-e), a `bats` a kép bash 5-ével fut;
- `T1/selftest/<kombináció>` — minden centralizált telepítésen a
  `.ci/ci-run-skill.sh --selftest` (a parancs-összeállítás, a végrehajtható fájl és a
  kapu-scriptek, hitelesítés nélkül).
"""

import os
import re
import shutil
from pathlib import Path

from . import layout, matrix, t1p
from .cases import Case, Result
from .config import ROOT, TESTS

BATS_DIR = TESTS / "bats"
# a telepítő-szkript → a bats-fájlja (az eset-azonosítók a fájlok közt egyediek)
BATS_FILES = {"install.sh": BATS_DIR / "install.bats",
              "install-plugin.sh": BATS_DIR / "install-plugin.bats"}
BASH32_CONTAINERFILE = TESTS / "Containerfile.bash32"
BASH32_IMAGE = "alespec-bash32"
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


def case_files():
    """{eset: a bats-fájlja}."""
    out = {}
    for path in BATS_FILES.values():
        for case_id in parse_annotations(path):
            out[case_id] = path
    return out


def catalog():
    """Az `install.sh` lefedettsége a fő kulcsokon; az `install-plugin.sh`-é a
    `plugin_switches` / `plugin_errors` kulcson."""
    ann = parse_annotations(BATS_FILES["install.sh"])
    pann = parse_annotations(BATS_FILES["install-plugin.sh"])
    cat = {"switches": set(), "errors": set(), "platforms": set(), "ci_agents": set(),
           "cases": set(ann) | set(pann), "plugin_switches": set(), "plugin_errors": set()}
    for a in ann.values():
        cat["switches"] |= a["switches"]
        cat["errors"] |= a["errors"]
        cat["platforms"] |= a["platforms"]
        cat["ci_agents"] |= a["ci"]
    for a in pann.values():
        cat["plugin_switches"] |= a["switches"]
        cat["plugin_errors"] |= a["errors"]
    # a selftest minden platform × CI-ágens kombinációt lefed
    cat["ci_agents"] |= set(matrix.ci_agents())
    return cat


def _bats_case(case_id, path):
    def run(ctx):
        if not shutil.which("bats"):
            return Result("fail", "a `bats` nincs telepítve (dnf/apt install bats)")
        r = ctx.run(["bats", "--tap", "-f", f"^{case_id} ", str(path)],
                    cwd=TESTS, stdin_devnull=True)
        if r.returncode == 0 and re.search(r"^ok \d+ ", r.stdout, re.MULTILINE):
            return Result("pass")
        failed = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith(("not ok", "#"))]
        return Result("fail", " | ".join(failed[:4])[:300] or f"rc={r.returncode}")
    return run


def interactive_cases(path=None):
    """Az esetek, amelyek a telepítőt a standard bemenetről hajtják (`… | '$INSTALL'`,
    `… | '$PLUGIN'`)."""
    out = []
    for p in ([path] if path else BATS_FILES.values()):
        text = p.read_text(encoding="utf-8")
        marks = list(_CASE.finditer(text))
        for i, m in enumerate(marks):
            body = text[m.end():marks[i + 1].start() if i + 1 < len(marks) else len(text)]
            if "| '$INSTALL'" in body or "| '$PLUGIN'" in body:
                out.append(m.group(1))
    return out


def _bash32_case(case_id, path):
    def run(ctx):
        err = t1p.ensure_image(ctx, BASH32_CONTAINERFILE, BASH32_IMAGE)
        if err:
            return Result("fail", err)
        base = ["podman", "run", "--rm", "--network=none", "--security-opt", "label=disable",
                "--entrypoint", "/usr/bin/env", "-v", f"{ROOT}:/repo:ro",
                t1p.image_tag(BASH32_CONTAINERFILE, BASH32_IMAGE)]
        v = ctx.run(base + ["/usr/local/bin/bash", "-c", "echo $BASH_VERSION"], stdin_devnull=True)
        if not v.stdout.startswith("3.2"):
            return Result("fail", f"a kép bash-e nem 3.2: {v.stdout.strip() or v.stderr.strip()}"[:300])
        r = ctx.run(base + ["PATH=/bin:/usr/bin:/sbin:/usr/sbin", "ALESPEC_TEST_BASH=/usr/local/bin/bash",
                            "bats", "--tap", "-f", f"^{case_id} ", f"/repo/tests/bats/{path.name}"],
                    stdin_devnull=True)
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
            # valódi hitelesítést a tesztkészlet nem méri (a CI-ágensek viselkedése nincs tesztelve)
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


def cases(selection):
    out = []
    files = case_files()
    for case_id in sorted(files):
        out.append(Case(id=f"T1/bats/{case_id}", layer="T1", run=_bats_case(case_id, files[case_id])))
    for case_id in interactive_cases():
        out.append(Case(id=f"T1/bash32/{case_id}", layer="T1", run=_bash32_case(case_id, files[case_id])))
    for combo in selection.combos():
        if combo.ci_agent:
            out.append(Case(id=f"T1/selftest/{combo.key}", layer="T1", run=_selftest_case(combo),
                            tags={"combo": combo.key, "platform": combo.platform,
                                  "ci_agent": combo.ci_agent}))
    return out
