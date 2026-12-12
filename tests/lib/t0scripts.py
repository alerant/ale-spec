"""T0/scripts — the branches of the framework's scripts, token-free, in a throwaway git repository.

Every case calls a script under the repo's `prompts/scripts/` (the language table is the repo's
Hungarian slice), in a temporary project: `conventions.md`, a cycle folder when needed, git
(or No-VCS), a bare local remote. The cases measure the exit code and the text of the output —
besides the stop, the suggestion and the copyable command too (`/as-…`, `--keep`, the script's
invocation).

  T0/scripts/<script>/<case>
"""

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from .cases import Case, Result
from .config import ROOT

SCRIPTS = ROOT / "prompts" / "scripts"
GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t"}

# ── the pieces of the sample `conventions.md` ────────────────────────────────

MARKER = "**Konvenciók formátuma:** 10\n\n"
GIT = "## Git és branching konvenciók\n\n- **Verziókezelő:** git\n- **Fő branch:** `main`\n" \
      "- **Branch-elnevezési stratégia (BD8):** `feature/cycle-NN-<name>`\n\n"
NO_VCS = "## Git és branching konvenciók\n\n- **Verziókezelő:** NINCS verziókezelő (se GIT, se más), " \
         "és nem is lesz.\n\n"
ARCH = "## Architektúra\n\nnincs előírás\n\n"
RM = ("## Review and merge\n\n- **PR submission:** {pr}\n- **SDD mode:** isolated\n"
      "- **Skip PR validation if unchanged:** {skip}\n\n")
DEPLOY = ("## Deploy a teszt-környezetre\n\n**Deploy állapota:** `{dev}`\n**Ciklusvégi dev-teszt:** {cdt}\n\n"
          "### Próba-telepítés\n\n"
          "**Próba-telepítés állapota:** `{trial}`\n"
          "**Próba-telepítés módja:** {mode}\n\n"
          "## Telepítést érintő változások\n\n| Fajta | Minta | Miért |\n|---|---|---|\n"
          "| `files` | `deploy/**` | a telepítő készlet |\n"
          "| `config` | `deploy-source` | telepítéskor beadott paraméter |\n\n"
          "**Dev deploy a validálásban:** {devval}\n**Dev deploy útvonala:** {route}\n\n")
TLS = "## HTTPS és tanúsítványok\n\n**HTTPS mindenhol:** {https}\n**Helyi tanúsítványok:** `local-tls.py`\n\n"
TESTS = ("## Teszt-futtatás\n\n**Teszt-kategóriák:** unit\n\n")
# The other non-core sections of today's template: a section missing from a file with the marker is
# undecided, so the sample carries all of them (one case drops them with `rest=""`).
REST = ("## Teszt-riportolás\n\nnincs előírás\n\n## Verziózás\n\n| Modul | Munkakönyvtár | Verzió-szinkron parancs |\n|---|---|---|\n| — | — | — |\n\n"
        "## Projekt referenciák\n\nnincs\n\n## Ale-spec hibajelentés\n\n**Cél:** helyben\n\n")


def conventions(marker=True, vcs=True, arch=ARCH, pr="no", skip="no", dev="not-needed — nincs",
                trial="not-needed — nincs", mode="—", https="nem — helyi", rest=REST, devval="`undecided`",
                route="—", cdt=None):
    # `Ciklusvégi dev-teszt`: `igen` in the `ready` samples (the old behavior: the cycle end deploys), otherwise `nem`
    cdt = cdt or ("igen" if str(dev).startswith("ready") else "nem")
    return ("# Projekt konvenciók\n\n" + (MARKER if marker else "") + (GIT if vcs else NO_VCS) + arch
            + RM.format(pr=pr, skip=skip) + DEPLOY.format(dev=dev, trial=trial, mode=mode, devval=devval,
                                                          route=route, cdt=cdt)
            + TLS.format(https=https) + TESTS + rest)


def git(cwd, *args):
    if args and args[0] == "commit" and getattr(_TB, "on", False):
        _banner_before_commit(cwd, any(re.fullmatch(r"-[a-z]*a[a-z]*", a) for a in args[1:]))
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          env=dict(os.environ, **GIT_ENV))


# The training warning in the tests' own commits (`T0/scripts/training-banner/gates-*`): under the
# thread-bound switch, before `git commit` the block is put in front of the in-scope Markdown files
# going into the commit — as `phase-commit.py` does in a training install. The existing gate cases
# thus run on a project whose every committed cycle file starts with the block.
import threading  # noqa: E402

_TB = threading.local()


def _banner_no_vcs(cwd):
    """In a git-less trial project, before the call every in-scope file starts with the block."""
    sys.path.insert(0, str(SCRIPTS))
    try:
        import training_banner
    finally:
        sys.path.remove(str(SCRIPTS))
    block = training_banner.banner_block()
    for rel in training_banner.candidates(cwd, ["."]):
        path = Path(cwd) / rel
        text = path.read_text(encoding="utf-8")
        if not training_banner.has_banner(text):
            path.write_text(block + text, encoding="utf-8")
            _TB.count = getattr(_TB, "count", 0) + 1


def _banner_before_commit(cwd, all_tracked):
    sys.path.insert(0, str(SCRIPTS))
    try:
        import training_banner
    finally:
        sys.path.remove(str(SCRIPTS))
    run = lambda *a: subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True,  # noqa: E731
                                    env=dict(os.environ, **GIT_ENV)).stdout.split("\0")
    rels = set(run("diff", "--cached", "--name-only", "-z", "--diff-filter=AM"))
    if all_tracked:
        rels |= set(run("diff", "--name-only", "-z", "--diff-filter=AM"))
    block, done_ = training_banner.banner_block(), []
    for rel in sorted(r for r in rels if r and training_banner.in_scope(r)):
        path = Path(cwd) / rel
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            if not training_banner.has_banner(text):
                path.write_text(block + text, encoding="utf-8")
                done_.append(rel)
    _TB.count = getattr(_TB, "count", 0) + len(done_)
    if done_:
        subprocess.run(["git", "add", "--", *done_], cwd=cwd, capture_output=True, env=dict(os.environ, **GIT_ENV))


def project(ctx, conv_text, vcs=True, cycle=None, files=None, remote=False, branch=None):
    """A temporary project: (path). `files` is {path: content}."""
    root = ctx.workdir / "proj"
    root.mkdir(parents=True, exist_ok=True)
    (root / "conventions.md").write_text(conv_text, encoding="utf-8")
    if cycle:
        (root / "specs" / cycle).mkdir(parents=True, exist_ok=True)
    for rel, text in (files or {}).items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    if vcs:
        git(root, "init", "-q", "-b", "main")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "init")
        if remote:
            bare = ctx.workdir / "remote.git"
            subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
            git(root, "remote", "add", "origin", str(bare))
            git(root, "push", "-q", "origin", "main")
        if branch:
            git(root, "switch", "-q", "-c", branch)
    return root


CI_ENV_KEYS = ("AS_CI_RUN", "CI", "GITHUB_ACTIONS", "TF_BUILD", "GITLAB_CI", "JENKINS_URL",
               "BUILDKITE", "CIRCLECI", "AS_SONAR_SCOPE", "AS_ENV_FROM_FILES")


def script(ctx, name, *args, cwd, env=None):
    if getattr(_TB, "on", False) and not (Path(cwd) / ".git").exists():
        _banner_no_vcs(cwd)
    full_env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        full_env.pop(k, None)
    full_env.update(env or {})
    return ctx.run([sys.executable, str(SCRIPTS / name), *args], cwd=cwd, env=full_env,
                   stdin_devnull=True, timeout=120)


def expect(r, code, *needles, problems, label):
    text = (r.stdout or "") + (r.stderr or "")
    if r.returncode != code:
        problems.append(f"{label}: rc={r.returncode} (expected {code}) — {text.strip()[-240:]}")
        return
    for n in needles:
        if n not in text:
            problems.append(f"{label}: not in the output: {n!r} — {text.strip()[-240:]}")


def done(ctx, problems):
    for p in problems:
        ctx.log(p)
    return Result("fail", problems[0][:300]) if problems else Result("pass")


# ── main-ahead-check — the phase's entry ─────────────────────────────────────

def _mac_old_format(skill, env=None):
    def run(ctx):
        root = project(ctx, conventions(marker=False))
        r = script(ctx, "main-ahead-check.py", "--skill", skill, cwd=root, env=env)
        problems = []
        expect(r, 1, "/as-project-setup frissítés", "Javaslat", problems=problems, label=skill)
        return done(ctx, problems)
    return run



def _mac_cycle_prereq(ctx):
    """The `/as-add-cycles` entry on the cycles' prerequisite: `undecided` architecture and references,
    references without the LLD pointer (empty, placeholder, „nincs”) and the missing `specs/test-conventions.md` → `exit 1`, all three items with the command and an example to fill them in; with
    the „még nincs megadva” declaration (`specs/test-conventions.md`) and filled sections `exit 0`;
    the TC8 gate skips the declaration."""
    keys = _rs_keys()
    problems = []
    rest = REST.replace("## Projekt referenciák\n\nnincs\n", "## Projekt referenciák\n\n`undecided`\n")
    root = project(ctx, conventions(arch="## Architektúra\n\n`undecided`\n\n", rest=rest))
    r = script(ctx, "main-ahead-check.py", "--skill", "as-add-cycles", cwd=root)
    expect(r, 1, keys["mac_prereq_head"].split("(")[0], "/as-project-setup architecture",
           "/as-project-setup references", "/as-project-setup test-conventions", "docs/design/lld.md",
           problems=problems, label="all three missing")
    (root / "conventions.md").write_text(conventions(), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-add-cycles", cwd=root)
    expect(r, 1, "/as-project-setup references", "LLD", "/as-project-setup test-conventions", problems=problems,
           label="references „nincs” — the LLD is missing")
    lld = REST.replace("## Projekt referenciák\n\nnincs\n",
                       "## Projekt referenciák\n\n- **HLD (High Level Design):** nincs még — később\n"
                       "- **LLD (Low Level Design):** _(pl. docs/design/lld.md)_\n")
    (root / "conventions.md").write_text(conventions(rest=lld), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-add-cycles", cwd=root)
    expect(r, 1, "/as-project-setup references", problems=problems, label="the LLD is a template placeholder")
    lld = lld.replace("_(pl. docs/design/lld.md)_", "docs/design/lld.md")
    (root / "conventions.md").write_text(conventions(rest=lld), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-add-cycles", cwd=root)
    expect(r, 1, "/as-project-setup test-conventions", problems=problems, label="only the test conventions are missing")
    if "/as-project-setup architecture" in (r.stdout or "") or "/as-project-setup references" in (r.stdout or ""):
        problems.append("it also asks for the filled architecture or LLD")
    (root / "specs").mkdir(exist_ok=True)
    (root / "specs" / "test-conventions.md").write_text(
        "# Teszt konvenciók\n\n**Állapot:** még nincs megadva — a tesztkörnyezet most épül\n", encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-add-cycles", cwd=root)
    expect(r, 0, problems=problems, label="nyilatkozattal")
    (root / "specs" / "test-conventions.md").unlink()
    r = script(ctx, "main-ahead-check.py", "--skill", "as-add-cycle-before-current", cwd=root)
    expect(r, 1, "/as-project-setup test-conventions", problems=problems, label="cycle added before, without test conventions")
    r = script(ctx, "cycle-renumber.py", "--check-running", cwd=root)
    expect(r, 1, "/as-add-cycles", problems=problems, label="cycle added before, without a running cycle")
    (root / "specs" / "test-conventions.md").write_text(
        "# Teszt konvenciók\n\n**Állapot:** még nincs megadva — a tesztkörnyezet most épül\n", encoding="utf-8")
    r = script(ctx, "tc8-gate-check.py", cwd=root)
    expect(r, 0, keys["tc8_overall_skipped"].split("{")[0][:20], problems=problems, label="TC8 a nyilatkozaton")
    return done(ctx, problems)


def _tc8_setup_marker(ctx):
    """TC8 check 4: the `Utolsó futás: 00-project-setup` mark of recipe `R01`, checked by `00` at setup,
    is a fresh marker (not `FAIL`); a recipe without the mark (`—`) is `FAIL`."""
    problems = []
    root = ctx.workdir / "tc8"
    (root / "specs").mkdir(parents=True)
    (root / "conventions.md").write_text("# K\n", encoding="utf-8")
    for marker, fail in (("00-project-setup", False), ("—", True)):
        (root / "specs" / "test-conventions.md").write_text(
            "# Teszt konvenciók\n\n## 0. Koordináták\n\n- x\n\n## 1. Recept-regiszter\n\n### R01 — indítás\n\n"
            f"- **Indítás:** `docker compose up -d`\n- **Utolsó futás:** {marker}\n\n"
            "## 2. Minden körben szükséges lokális tesztek\n\n**Kötelező riport (TR3):** unit\n\n"
            "## 3. Minden körben szükséges integrációs tesztek\n\n**Kötelező riport (TR3):** e2e\n", encoding="utf-8")
        r = script(ctx, "tc8-gate-check.py", cwd=root)
        has = "recept `R01`" in (r.stdout or "") and "FAIL" in (r.stdout or "").split("recept `R01`")[0][-30:]
        if has != fail:
            problems.append(f"{marker}: marker-FAIL {has} (expected {fail}) — {(r.stdout or '')[-400:]}")
    return done(ctx, problems)


def _mac_old_format_sync(ctx):
    """The sync's entry does not stop on an old-format (and wrong bound-value) `conventions.md`:
    the sync is exactly what brings over the main branch's updated file; on the same project `as-analyze`
    (the next phase) still stops with `/as-project-setup frissítés`."""
    problems = []
    root = project(ctx, conventions(marker=False))
    r = script(ctx, "main-ahead-check.py", "--skill", "as-synchronize", cwd=root)
    expect(r, 0, problems=problems, label="sync, old format")
    if "/as-project-setup" in (r.stdout or ""):
        problems.append(f"sync, old format: asks for an update — {(r.stdout or '').strip()[-240:]}")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-analyze", cwd=root)
    expect(r, 1, "/as-project-setup frissítés", problems=problems, label="as-analyze, old format")
    bad = ctx.workdir / "bad"
    bad.mkdir()
    (bad / "conventions.md").write_text(bound_conventions(merge="merge commit, hogy látsszon"), encoding="utf-8")
    git(bad, "init", "-q", "-b", "main"); git(bad, "add", "-A"); git(bad, "commit", "-q", "-m", "init")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-synchronize", cwd=bad)
    expect(r, 0, problems=problems, label="sync, wrong bound value")
    return done(ctx, problems)

def _mac_format_2(ctx):
    """Marker `2` (the shape of the old Sonar fields) is an old format: the entry points to `frissítés`."""
    root = project(ctx, set_marker(conventions(), 2))
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    problems = []
    expect(r, 1, "/as-project-setup frissítés", "`2`", problems=problems, label="marker 2")
    return done(ctx, problems)


def _mac_format_3(ctx):
    """Marker `3` (the report table's shape without the category column) is an old format: the
    entry points to `frissítés`."""
    root = project(ctx, set_marker(conventions(), 3))
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    problems = []
    expect(r, 1, "/as-project-setup frissítés", "`3`", problems=problems, label="marker 3")
    return done(ctx, problems)


# ── conventions-check — the bound-value fields ───────────────────────────────

MS = ("## Merge stratégia\n\n- **Szolgáltató:** {provider}\n- **Merge típusa:** {merge}\n"
      "_a ciklus ága a történetben is látsszon_\n\n")


def bound_conventions(merge="merge commit", provider="Lokális (nincs PR)", **kw):
    """The sample `conventions.md` with the `## Merge stratégia` section (of the bound fields,
    `Szolgáltató` and `Merge típusa`)."""
    return conventions(**kw) + MS.format(provider=provider, merge=merge)


def _cc_values(ctx):
    """`values`: the clean file `exit 0`; a tail `exit 1` with the location, the suggestion and the
    command; an unknown value without a suggestion; both language-local values of `Szolgáltató`
    and `Skip PR validation if unchanged: n/a` are clean; `SDD mode: n/a` is an error; an unknown
    word in `HTTPS mindenhol` is an error, its `nem — <reason>` form is not; without `conventions.md`
    `exit 2`."""
    problems = []
    root = project(ctx, bound_conventions(skip="n/a"))
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 0, "rendben",
           problems=problems, label="tiszta")
    for provider in ("Local (no PR)", "GitHub"):
        (root / "conventions.md").write_text(bound_conventions(provider=provider), encoding="utf-8")
        expect(script(ctx, "conventions-check.py", "values", cwd=root), 0, problems=problems,
               label=f"provider: {provider}")
    (root / "conventions.md").write_text(
        bound_conventions(merge="merge commit, hogy a ciklus ága a történetben is látsszon"), encoding="utf-8")
    line = next(i for i, l in enumerate((root / "conventions.md").read_text().splitlines(), 1)
                if "Merge típusa" in l)
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 1, f"conventions.md:{line}",
           "Merge típusa", "csak `merge commit` kerüljön", "/as-project-setup review-and-merge",
           problems=problems, label="tail")
    (root / "conventions.md").write_text(bound_conventions(merge="fast-forward"), encoding="utf-8")
    r = script(ctx, "conventions-check.py", "values", cwd=root)
    expect(r, 1, "`fast-forward`", "válaszd az egyiket", problems=problems, label="unknown")
    if "kerüljön" in (r.stdout or ""):
        problems.append("unknown: there must be no suggestion")
    sdd = bound_conventions().replace("**SDD mode:** isolated", "**SDD mode:** n/a")
    (root / "conventions.md").write_text(sdd, encoding="utf-8")
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 1, "SDD mode",
           problems=problems, label="SDD mode: n/a")
    (root / "conventions.md").write_text(bound_conventions(https="talán"), encoding="utf-8")
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 1, "HTTPS mindenhol", "/as-project-setup https",
           problems=problems, label="HTTPS unknown")
    (root / "conventions.md").write_text(bound_conventions(https="nem — csak helyi próba"), encoding="utf-8")
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 0, problems=problems,
           label="HTTPS nem — reason")
    (root / "conventions.md").unlink()
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 2, "conventions.md",
           problems=problems, label="no file")
    return done(ctx, problems)


def _cc_json(ctx):
    """`values --json`: the same items in machine form (field, found, allowed, suggestion, command)."""
    problems = []
    root = project(ctx, bound_conventions(merge="merge commit (közvetlen)", https="talán"))
    r = script(ctx, "conventions-check.py", "values", "--json", cwd=root)
    expect(r, 1, problems=problems, label="json")
    try:
        data = json.loads(r.stdout)
        keys = sorted(e["key"] for e in data["errors"])
        if keys != ["https-everywhere", "merge-type"]:
            problems.append(f"json: the items are {keys}")
        mt = next(e for e in data["errors"] if e["key"] == "merge-type")
        if mt["suggestion"] != "merge commit" or "squash" not in mt["allowed"] or \
                "review-and-merge" not in mt["command"]:
            problems.append(f"json: the merge-type item is {mt}")
    except (ValueError, KeyError, StopIteration) as exc:
        problems.append(f"json: not readable ({exc}) — {r.stdout[-200:]}")
    return done(ctx, problems)


def _cc_get(ctx):
    """`get merge-type`: for a clean value the normalized value (`exit 0`), for one with a tail `exit 1`;
    for an unknown key `exit 2`."""
    problems = []
    root = project(ctx, bound_conventions(merge="`Merge Commit`"))
    r = script(ctx, "conventions-check.py", "get", "merge-type", cwd=root)
    expect(r, 0, problems=problems, label="get tiszta")
    if r.stdout.strip() != "merge commit":
        problems.append(f"get clean: the output is {r.stdout.strip()!r}")
    (root / "conventions.md").write_text(bound_conventions(merge="merge commit, hogy x"), encoding="utf-8")
    expect(script(ctx, "conventions-check.py", "get", "merge-type", cwd=root), 1, "merge commit",
           problems=problems, label="get tail")
    expect(script(ctx, "conventions-check.py", "get", "nincs-ilyen", cwd=root), 2, "merge-type",
           problems=problems, label="get unknown key")
    return done(ctx, problems)


def _mac_bad_value(ctx):
    """Step 1b of the entry: with a wrong `Merge típusa` the phase stops with `exit 1` (the
    `⛔` line, the location, the suggestion, the command); `as-project-setup` and `as-report-bug`
    pass; `as-cycle-status` only warns; `--format-only` is `exit 1` with the CI text;
    on a clean file all `exit 0`."""
    problems = []
    root = project(ctx, bound_conventions(merge="merge commit, hogy a ciklus ága látsszon"))
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    expect(r, 1, "⛔", "Merge típusa", "csak `merge commit` kerüljön", "/as-project-setup review-and-merge",
           problems=problems, label="write-spec")
    for skill in ("as-project-setup", "as-report-bug"):
        r = script(ctx, "main-ahead-check.py", "--skill", skill, cwd=root)
        expect(r, 0, problems=problems, label=skill)
        if "Merge típusa" in (r.stdout or ""):
            problems.append(f"{skill}: printed the bound field's error")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-cycle-status", cwd=root)
    expect(r, 0, "⚠", "Merge típusa", problems=problems, label="cycle-status")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "a PR köre nem indul", "Merge típusa", "push a PR ágára", problems=problems, label="--format-only")
    if "a fázis itt megáll" in (r.stdout or ""):
        problems.append("--format-only: the text meant for the local skill")
    (root / "conventions.md").write_text(bound_conventions(), encoding="utf-8")
    git(root, "commit", "-q", "-am", "tiszta")
    for args in (("--skill", "as-write-spec"), ("--skill", "as-cycle-status"), ("--format-only",)):
        r = script(ctx, "main-ahead-check.py", *args, cwd=root)
        expect(r, 0, problems=problems, label="clean " + " ".join(args))
        if "Merge típusa" in (r.stdout or ""):
            problems.append(f"clean {args}: bound-field line")
    return done(ctx, problems)


def _mac_instance_lines(ctx):
    """Step 0 of the entry — the plugin instances' own `conventions.md` lines (`to-conventions.json`): a line that
    differs from the instances' value stops the phase with `exit 1`, the two values and the `./alespec plugin
    conventions` command; `as-project-setup`, `as-help`, `as-report-bug` pass, `as-cycle-status` only warns; a
    missing line stops too; with the same value the phase runs on (adam-demo: the LLD of the docbridge instance
    lived only in conventions.md and was lost with it)."""
    problems = []
    lld = "https://x.atlassian.net/wiki/spaces/A/pages/1/LLD"
    refs = "\n## Projekt referenciák\n\n- **LLD (Low Level Design):** {}\n"
    inst = ".alespec-plugins/instance/01-docbridge-design-input/"
    root = project(ctx, bound_conventions() + refs.format("https://x.atlassian.net/wiki/spaces/A/pages/9/OLD"),
                   files={inst + "config.json": '{"plugin": "confluence-docbridge", "plugin_settings": {}}\n',
                          inst + "to-conventions.json": '{"schema": 1, "lines": {"lld": ["%s"]}}\n' % lld})
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    expect(r, 1, "⛔", "pages/9/OLD", lld, "plugin conventions", problems=problems, label="differs")
    for skill in ("as-project-setup", "as-help", "as-report-bug"):
        r = script(ctx, "main-ahead-check.py", "--skill", skill, cwd=root)
        if "plugin conventions" in (r.stdout or ""):
            problems.append(f"{skill}: stopped on the instance lines although exempt")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-cycle-status", cwd=root)
    expect(r, 0, "⚠", "plugin conventions", problems=problems, label="cycle-status")
    (root / "conventions.md").write_text(bound_conventions(), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    expect(r, 1, "plugin conventions", problems=problems, label="missing")
    (root / "conventions.md").write_text(bound_conventions() + refs.format(lld), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    if "plugin conventions" in (r.stdout or ""):
        problems.append("the same value still stops the phase")
    return done(ctx, problems)


def _ci_pre_values(ctx):
    """The format probe of `CE-PRE` measures the bound fields too: with a wrong `Merge típusa`
    `--local --dry-run` stops with a `✗` line and `exit 2`, before the agent."""
    problems = []
    conv = _ce_conv("none — a felhasználó utasítása, 2026-10-14", "none") + MS.format(
        provider="GitHub", merge="merge commit, hogy a ciklus ága látsszon")
    root, path = _ce_setup(ctx, problems, "ce-values", conv, "none")
    r = _ce_run(ctx, root, path, "--local")
    expect(r, 2, "✗ a `conventions.md` 1 kötött mezőjének értéke nem megengedett", "Merge típusa",
           "/as-project-setup review-and-merge", "push a PR ágára", problems=problems, label="--local")
    return done(ctx, problems)


def _ci_no_merge(ctx):
    """The CI entry does not merge: with a green check out on the head SHA CE9 closes with `exit 0`
    with the „beolvasztás a PR-en az emberé” line — in CI (`CLEAN`) and in the `--local` round
    (with `DIRTY` too) —, there is no `pr merge` in the stub's log, the PR stays `OPEN`."""
    problems = []
    conv = _ce_conv("none — a felhasználó utasítása, 2026-10-14", "none") + MS.format(
        provider="GitHub", merge="merge commit")
    root, path = _ce_setup(ctx, problems, "ce8", conv, "none")
    stub = ROOT / "tests" / "tools"
    path = f"{stub}{os.pathsep}{path}"
    genv = dict(os.environ, **GIT_ENV, PATH=path)
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    for argv in (["pr", "create", "--base", "main", "--head", "feature/cycle-01-x", "--title", "t", "--body", "b"],
                 ["api", f"repos/{{owner}}/{{repo}}/statuses/{head}", "-f", "state=success",
                  "-f", "context=alespec/review-and-test-runner"]):
        r = subprocess.run([str(stub / "gh"), *argv], cwd=root, capture_output=True, text=True, env=genv)
        if r.returncode != 0:
            problems.append(f"preparing the stub failed: {argv[0]} — {r.stderr[-200:]}")
            return done(ctx, problems)
    state_file = Path(str(ctx.workdir / "ce8.git") + ".gh-stub.json")
    log_file = Path(str(ctx.workdir / "ce8.git") + ".gh-stub.log")

    def run(*args, **extra):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SONAR_", "AS_", "GH_STUB"))}
        env.update(GIT_ENV, PATH=path, AS_HEAD_REF="feature/cycle-01-x", AS_BASE_REF="main",
                   AS_PROVIDER="github", GH_TOKEN="t0", ANTHROPIC_API_KEY="t0", AS_PR_ID="1", **extra)
        return ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), *args], cwd=root, env=env,
                       stdin_devnull=True, timeout=300)

    for label, args, extra in (("CI, CLEAN", (), {}), ("--local, DIRTY", ("--local",), {"GH_STUB_MERGE_STATE": "DIRTY"})):
        r = run(*args, **extra)
        expect(r, 0, "CE9", "a beolvasztás a PR-en az emberé", problems=problems, label=label)
        log = log_file.read_text() if log_file.exists() else ""
        if re.search(r"^pr merge\b", log, re.M):
            problems.append(f"{label}: `gh pr merge` in the stub's log — {log[-300:]}")
        st = json.loads(state_file.read_text())
        if not st["prs"] or any(pr.get("state") != "OPEN" for pr in st["prs"]):
            problems.append(f"{label}: the PR is not `OPEN` — {st['prs']}")
    return done(ctx, problems)


def _cis_resolve(ctx, root, head_ref):
    env = dict(os.environ, **GIT_ENV, AS_BASE_REF="main", AS_HEAD_REF=head_ref, AS_PROJECT_ROOT=str(root),
               AS_SCRIPTS_DIR=str(SCRIPTS))
    return ctx.run(["bash", str(ROOT / "prompts" / "ci" / "ci-run-skill.sh"), "--resolve-cycle"], cwd=root,
                   env=env, stdin_devnull=True, timeout=60)


def _cis_resolve_merged(ctx):
    """`--resolve-cycle` on a merged PR: the cycle branch merged into the target branch (the diff is empty) →
    `exit 0`, the cycle folder on the output, the informing line on stderr; a branch without a cycle folder,
    not merged → `exit 2` with the possible causes; merged, but a branch name without a number → `exit 2`."""
    problems = []
    root = project(ctx, conventions(), remote=True, files={"specs/roadmap.md": "# Roadmap\n"})
    for branch, folder in (("feature/cycle-01-health", "specs/cycle-01-health"), ("feature/health", "specs/cycle-02-x")):
        git(root, "switch", "-q", "-c", branch, "main")
        (root / folder).mkdir(parents=True, exist_ok=True)
        (root / folder / "spec.md").write_text("# Spec\n", encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", f"{folder}: spec")
        git(root, "switch", "-q", "main")
        git(root, "merge", "-q", "--no-ff", "-m", f"merge {branch}", branch)
        git(root, "push", "-q", "origin", "main", branch)
    git(root, "switch", "-q", "feature/cycle-01-health")
    r = _cis_resolve(ctx, root, "feature/cycle-01-health")
    expect(r, 0, "specs/cycle-01-health", "beolvadt", problems=problems, label="merged cycle branch")
    if (r.stdout or "").strip() != "specs/cycle-01-health":
        problems.append(f"merged cycle branch: the stdout is `{(r.stdout or '').strip()}`")
    git(root, "switch", "-q", "-c", "feature/docs", "main")
    (root / "README.md").write_text("doksi\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "doksi")
    r = _cis_resolve(ctx, root, "feature/docs")
    expect(r, 2, "Lehetséges okok", "AS_BASE_REF", problems=problems, label="branch without a cycle")
    if "szűrőjének ki kellett volna" in (r.stderr or ""):
        problems.append("branch without a cycle: the old sentence blaming the pipeline")
    git(root, "switch", "-q", "feature/health")
    r = _cis_resolve(ctx, root, "feature/health")
    expect(r, 2, "cycle-NN", "specs/cycle-NN-", problems=problems, label="merged, branch name without a number")
    return done(ctx, problems)


def _cis_no_merge_skill(ctx):
    """CI does not run a merging skill: `.ci/ci-run-skill.sh as-merge <cycle>`, installed with the
    `command` branch, is `exit 2` with the `cis_x00` line even without a cycle path, without resolving
    the cycle, and the stub agent (its template would write a marker file) does not run; counter-check:
    with `as-create-pr` the stub agent runs (the marker file is created). Before `as-create-pr` the
    pre-check of the two create-pr points' instances: on a missing secret the agent does not start."""
    from . import layout
    from .matrix import Combo
    problems = []
    root = project(ctx, conventions(), cycle="cycle-01-x", files={"specs/cycle-01-x/plan.md": "# Terv\n"},
                   branch="feature/cycle-01-x")
    marker = ctx.workdir / "agent-ran"
    res = layout.install(Combo("claude", "hu", "hu"), root,
                         extra_args=["--sdd-mode", "centralized", "--ci-agent", "command",
                                     "--ci-agent-command", f"touch {marker} {{prompt}}"])
    if res.returncode != 0:
        problems.append(f"the install failed (rc={res.returncode}) — {(res.stdout + res.stderr)[-300:]}")
        return done(ctx, problems)
    env = {k: v for k, v in os.environ.items() if not k.startswith("AS_")}
    env.update(GIT_ENV, AS_BASE_REF="main", AS_HEAD_REF="feature/cycle-01-x")

    def run(*args):
        return ctx.run(["bash", str(root / ".ci" / "ci-run-skill.sh"), *args], cwd=root, env=env,
                       stdin_devnull=True, timeout=120)

    for label, args in (("as-merge <ciklus>", ("as-merge", "specs/cycle-01-x")), ("as-merge", ("as-merge",))):
        r = run(*args)
        expect(r, 2, "ismeretlen skill: 'as-merge'", "az ember olvasztja be", problems=problems, label=label)
        text = (r.stdout or "") + (r.stderr or "")
        if "feloldva" in text or "specs/cycle-*/" in text:
            problems.append(f"{label}: the cycle resolution ran — {text[-200:]}")
        if marker.exists():
            problems.append(f"{label}: the stub agent ran")
    run("as-create-pr", "specs/cycle-01-x")
    if not marker.exists():
        problems.append("counter-check (as-create-pr): the stub agent did not run — the marker file does not signal")
    # E10 — the pre-check of `as-create-pr` for the two create-pr points, BEFORE starting the agent: a
    # missing secret stops (`exit 2`, the stub agent does not run); the review round's points do not count.
    marker.unlink()
    d = root / ".alespec-plugins" / "instance" / "02-pr-hook"
    d.mkdir(parents=True)
    (d / "config.json").write_text(json.dumps({"plugin": "webhook", "enabled": True,
                                               "run": [{"point": "before_create_pr", "priority": 10}],
                                               "plugin_settings": {"format": "slack",
                                                                   "url_env": "TEAM_SLACK_02_WEBHOOK_URL"}}),
                                   encoding="utf-8")
    env["AS_PLUGIN_CODE_DIR"] = str(ROOT / "prompts" / "plugins")
    r = run("as-create-pr", "specs/cycle-01-x")
    expect(r, 2, "TEAM_SLACK_02_WEBHOOK_URL", "az ágens indítása előtt", problems=problems,
           label="as-create-pr: missing secret of the before_create_pr instance")
    if marker.exists():
        problems.append("as-create-pr: the agent started despite the missing secret")
    env["TEAM_SLACK_02_WEBHOOK_URL"] = "https://hooks.example.invalid/t0"
    run("as-create-pr", "specs/cycle-01-x")
    if not marker.exists():
        problems.append("as-create-pr: the agent did not start with the secret")
    return done(ctx, problems)


def _pcm_ci_skip_ci(ctx):
    """With `AS_CI_RUN=1` the phase commit's message ends with ` [skip ci]` (the self-check
    compares this message), without it the old message stands."""
    problems = []
    root, c = _pcm_repo(ctx)
    for env, subject in (({"AS_CI_RUN": "1"}, "cycle-01: 07-validate [skip ci]"),
                         ({}, "cycle-01: 07-validate")):
        (root / "src" / "app.py").write_text(f"x = {len(env) + 2}\n", encoding="utf-8")
        r = _pcm(ctx, root, "--phase", "07", "--cycle", c, tools=_pcm_green_gate(ctx), env=env)
        if r.returncode != 0 or _subject(root) != subject:
            problems.append(f"{env or 'local'}: rc={r.returncode}, subject `{_subject(root)}` (expected `{subject}`) — "
                            f"{(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


PUSH_EVIDENCE_FUNCS = ("ui_text", "ci_git", "remote_head", "cycle_prefix", "push_evidence")


def _ci_push_skip_guard(ctx):
    """CE6's safety net (`push_evidence`, cut out of `prompts/ci/ci-run-review-merge.sh`):
    before the push, an empty `cycle-01: ci — [skip ci]` commit is put on the head commit to be
    pushed that has no `[skip ci]`, and it becomes the remote head; if `HEAD` is the remote
    head, there is no empty commit and no push; a head with `[skip ci]` goes up unchanged."""
    problems = []
    root = project(ctx, conventions(), cycle="cycle-01-x", files={"specs/cycle-01-x/plan.md": "# Terv\n"},
                   remote=True, branch="feature/cycle-01-x")
    git(root, "push", "-q", "origin", "feature/cycle-01-x")
    src = (ROOT / "prompts" / "ci" / "ci-run-review-merge.sh").read_text(encoding="utf-8")
    defs = []
    for name in PUSH_EVIDENCE_FUNCS:
        m = re.search(rf"^{name}\(\) \{{.*?^\}}$", src, re.M | re.S)
        if not m:
            problems.append(f"the `{name}` function is not in the CI entry")
            return done(ctx, problems)
        defs.append(m.group(0))
    harness = ctx.workdir / "push-evidence.sh"
    harness.write_text("log() { printf '%s\\n' \"$*\"; }\nwarn() { printf '%s\\n' \"$*\" >&2; }\n"
                       + "\n".join(defs) + "\npush_evidence t0\n", encoding="utf-8")
    env = dict(os.environ, **GIT_ENV, CYCLE="specs/cycle-01-x", HEAD_REF="feature/cycle-01-x", FORK="0",
               CI_GIT_NAME="ci", CI_GIT_EMAIL="ci@t", SCRIPT_DIR=str(SCRIPTS), PYTHON_BIN=sys.executable)

    def run():
        return ctx.run(["bash", str(harness)], cwd=root, env=env, stdin_devnull=True, timeout=60)

    def remote():
        return git(root, "ls-remote", "origin", "refs/heads/feature/cycle-01-x").stdout.split()[0]

    git(root, "commit", "-q", "--allow-empty", "-m", "cycle-01: 07-validate")
    skill = git(root, "rev-parse", "HEAD").stdout.strip()
    r = run()
    expect(r, 0, "nem hordoz [skip ci]-t", problems=problems, label="head without [skip ci]")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    if remote() != head or head == skill:
        problems.append(f"head without [skip ci]: the remote head is {remote()[:8]}, HEAD {head[:8]}, the skill's commit {skill[:8]}")
    if _subject(root) != "cycle-01: ci — [skip ci]" or git(root, "rev-parse", "HEAD~1").stdout.strip() != skill:
        problems.append(f"head without [skip ci]: the subject is `{_subject(root)}`, the parent is not the skill's commit")
    r = run()
    expect(r, 0, problems=problems, label="HEAD = remote head")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head or "[skip ci]" in (r.stdout or ""):
        problems.append("HEAD = remote head: a new commit or a safety-net line")
    git(root, "commit", "-q", "--allow-empty", "-m", "cycle-01: ci — validálás (zöld) [skip ci]")
    own = git(root, "rev-parse", "HEAD").stdout.strip()
    r = run()
    expect(r, 0, problems=problems, label="[skip ci]-s fej")
    if remote() != own or git(root, "rev-parse", "HEAD").stdout.strip() != own:
        problems.append("head with [skip ci]: the head did not go up unchanged")
    return done(ctx, problems)


def _rl_open_wrong_form(ctx):
    """`round-log.py open <cycle> --folder pr-validate`: `exit 2`, the report is not created, in the
    output the copyable correct call (the report's path, `--type full`, `--timestamp`); a
    missing `--timestamp` likewise; the correct form works unchanged."""
    problems = []
    root = project(ctx, conventions(), cycle="cycle-01-health")
    r = script(ctx, "round-log.py", "open", "specs/cycle-01-health", "--folder", "pr-validate", cwd=root)
    expect(r, 2, "open specs/cycle-01-health/test-report/pr-validate/validation-report.md --type full --timestamp",
           "date '+%Y-%m-%d %H:%M'", problems=problems, label="the cycle's folder")
    if (root / "specs/cycle-01-health/test-report").exists():
        problems.append("the cycle's folder: the wrong call wrote")
    report = "specs/cycle-01-health/test-report/validate/validation-report.md"
    r = script(ctx, "round-log.py", "open", report, "--type", "full", cwd=root)
    expect(r, 2, f"open {report} --type full --timestamp", problems=problems, label="without --timestamp")
    r = script(ctx, "round-log.py", "open", report, "--type", "full", "--timestamp", "2026-10-15 10:00", cwd=root)
    expect(r, 0, "round-subdir:", problems=problems, label="a helyes alak")
    return done(ctx, problems)


def _rt_phase_folder(ctx):
    """`run-tests.py <plan> --phase pr-validate`: `exit 2`, in the output `--phase validate`; an
    unknown word with the list of phases; the correct `--phase validate` does not stop on this error."""
    problems = []
    root = project(ctx, conventions(), cycle="cycle-01-x", files={"specs/cycle-01-x/plan.md": "# Terv\n"})
    r = script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--phase", "pr-validate", "--dry-run", cwd=root)
    expect(r, 2, "--phase validate", "nem a kör mappája", problems=problems, label="pr-validate")
    r = script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--phase", "valami", "--dry-run", cwd=root)
    expect(r, 2, "implement · validate · dev-test · all", problems=problems, label="ismeretlen")
    r = script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--phase", "validate", "--dry-run", cwd=root)
    if "nem a kör mappája" in (r.stdout or "") + (r.stderr or "") or "ismeretlen `--phase`" in (r.stderr or ""):
        problems.append("validate: the phase error's text for the correct value")
    return done(ctx, problems)


def _install_ci_agent_effort(ctx):
    """The installer's `ci_agent_config`: an invalid effort (`claude` `ci_agent.effort: "huge"`)
    → `exit 1` with the field's name; on `antigravity` a tier word or effort → `exit 1`; with Cursor's
    `auto` / `@inherit` model an effort → `exit 1`; on valid values the pair."""
    problems = []
    probe = (
        "import importlib.util, json, sys\n"
        "spec = importlib.util.spec_from_file_location('ih', sys.argv[1])\n"
        "ih = importlib.util.module_from_spec(spec); spec.loader.exec_module(ih)\n"
        "print(json.dumps(ih.ci_agent_config(json.loads(sys.argv[2]), sys.argv[3])))\n")
    cases = [
        ({"claude": {"ci_agent": {"model": "claude-sonnet-5-5", "effort": "huge"}}}, "claude-code", 1,
         "claude.ci_agent.effort"),
        ({"antigravity": {"ci_agent": {"model": "flash", "effort": None}}}, "antigravity", 1,
         "antigravity.ci_agent.model"),
        ({"antigravity": {"ci_agent": {"model": "gemini-3.8-flash-medium", "effort": "high"}}}, "antigravity", 1,
         "antigravity.ci_agent.effort"),
        ({"cursor": {"ci_agent": {"model": "auto", "effort": "high"}}}, "cursor", 1, "cursor.ci_agent.effort"),
        ({"copilot": {"ci_agent": {"model": "claude-haiku-5.5", "effort": "high"}}}, "copilot", 0,
         '["claude-haiku-5.5", "high"]'),
        ({"cursor": {"ci_agent": {"model": "@inherit", "effort": None}}}, "cursor", 0, '["", ""]'),
        ({}, "command", 0, '["", ""]'),
    ]
    for models, agent, code, needle in cases:
        r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS / "install-helper.py"), json.dumps(models), agent],
                    cwd=ctx.workdir, stdin_devnull=True, timeout=60)
        expect(r, code, needle, problems=problems, label=f"{agent} {models}")
    return done(ctx, problems)


def _av_format_line_lang(ctx):
    """`format_line` of `alespec-version.py`: without `lang` in the project's language (for info of a `hu`
    project today's Hungarian line — `/as-version` and the stamp write this), with `lang="en"`
    in English, without accents (the installer writes this); for git, `source: no-git` and `branch: null`
    info."""
    problems = []
    probe = (
        "import importlib.util, json, sys\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "spec = importlib.util.spec_from_file_location('av', sys.argv[1] + '/alespec-version.py')\n"
        "av = importlib.util.module_from_spec(spec); spec.loader.exec_module(av)\n"
        "info = json.loads(sys.argv[2])\n"
        "print(json.dumps([av.format_line(info), av.format_line(info, lang='en')], ensure_ascii=False))\n")
    base = {"source": "https://example.invalid/ale-spec.git", "branch": "main", "commit": "0123456789abcdef",
            "dirty": False, "version": "v1.0.0", "snapshot": False, "installed_at": "2026-11-18T10:00:00Z",
            "platform": "claude", "prompt_lang": "hu", "project_lang": "hu"}
    tail_hu = "telepítve 2026-11-18, claude, prompt: hu, projekt: hu"
    tail_en = "installed 2026-11-18, claude, prompt: hu, project: hu"
    variants = [
        ("git", {}, "ale-spec v1.0.0 (main @ 0123456)", "ale-spec v1.0.0 (main @ 0123456)"),
        ("no-git", {"source": "no-git", "branch": None, "commit": None},
         "ale-spec v1.0.0 (ismeretlen forrás, git nélkül)", "ale-spec v1.0.0 (unknown source, without git)"),
        ("detached", {"branch": None},
         "ale-spec v1.0.0 (0123456, leválasztott HEAD)", "ale-spec v1.0.0 (0123456, detached HEAD)"),
    ]
    for label, patch, head_hu, head_en in variants:
        r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS), json.dumps(dict(base, **patch))],
                    cwd=ctx.workdir, stdin_devnull=True, timeout=60)
        if r.returncode != 0:
            problems.append(f"{label}: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
            continue
        got_hu, got_en = json.loads(r.stdout)
        if got_hu != f"{head_hu} — {tail_hu}":
            problems.append(f"{label}: the line without lang: {got_hu!r}")
        if got_en != f"{head_en} — {tail_en}":
            problems.append(f"{label}: the lang='en' line: {got_en!r}")
        if re.search("[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]", got_en):
            problems.append(f"{label}: accent in the lang='en' line: {got_en!r}")
    return done(ctx, problems)


# ── cycle-open — the roadmap: started and planned cycles ─────────────────────

def rm_block(num, title, done=False, pre="—", extra=""):
    return (f"## Cycle {num:02d} — {title}{' ✅' if done else ''}\n\n**Viselkedés:** {title}.\n\n"
            f"**Előfeltétel:** {pre}\n{extra}\n---\n\n")


def rm_text(*blocks, table=""):
    return "# Fejlesztési Roadmap\n\n**Státusz:** `Kész`\n\n" + table + "".join(blocks)


def rm_project(ctx, text, folders=(), vcs=True):
    files = {"specs/roadmap.md": text}
    for f in folders:
        files[f"specs/{f}/.keep"] = ""
    return project(ctx, conventions(vcs=vcs), vcs=vcs, files=files)


def rm_heads(root):
    return [l for l in (root / "specs" / "roadmap.md").read_text(encoding="utf-8").splitlines()
            if l.startswith("## Cycle")]


def _co_planned_behind(ctx):
    """The flowx sample: closed `06`, planned `07` before the closed `08` → `--next` = `09`,
    `planned_behind` for `07`; `--create --dry-run` says the new `09` and `07 → 10`, the
    insertion point is the planned one's heading; after the real `--create` the order is `06`, `08`, `10`, and
    with the new entry written in place `--check-roadmap` is `exit 0`."""
    problems = []
    folders = [f"cycle-{n:02d}-c{n}" for n in range(1, 7)] + ["cycle-08_quick-flow_bugfix-for-05_x"]
    text = rm_text(rm_block(6, "Hat", True), rm_block(7, "SSE", pre="Cycle 04, Cycle 06"),
                   rm_block(8, "Javítás", True))
    root = rm_project(ctx, text, folders)
    r, d = _co(ctx, root, "--next")
    if r.returncode != 0 or d.get("next") != 9 or [x["num"] for x in d.get("planned_behind", [])] != [7]:
        problems.append(f"--next: rc={r.returncode} {d}")
    r, d = _co(ctx, root, "--create", "x", "--flow", "quick-flow", "--dry-run")
    if (r.returncode != 0 or d.get("number") != 9 or d.get("renumbered") != [
            {"from": 7, "to": 10, "title": "## Cycle 07 — SSE"}]
            or "Cycle 10 — SSE" not in (d.get("roadmap_insert_before") or "")):
        problems.append(f"--create --dry-run: rc={r.returncode} {d}")
    if "Cycle 07" not in (root / "specs/roadmap.md").read_text():
        problems.append("--dry-run: the roadmap changed")
    r, d = _co(ctx, root, "--create", "x", "--flow", "quick-flow")
    heads = rm_heads(root)
    if r.returncode != 0 or [h[9:11] for h in heads] != ["06", "08", "10"] or not d.get("roadmap_written"):
        problems.append(f"--create: rc={r.returncode} {heads} {d}")
    rm = root / "specs/roadmap.md"
    t = rm.read_text(encoding="utf-8")
    t = t.replace("## Cycle 10 — SSE", rm_block(9, "Új") + "## Cycle 10 — SSE")
    rm.write_text(t, encoding="utf-8")
    r = script(ctx, "cycle-open.py", "--check-roadmap", cwd=root)
    expect(r, 0, "rendben", problems=problems, label="--check-roadmap with the new entry")
    return done(ctx, problems)


def _co_planned_refs(ctx):
    """A purely planned sample (closed `06`, planned `07`, `08`; `08` has `Előfeltétel: Cycle 07`,
    the `cycle-07` cell of `Kivezetési tételek`): the new cycle is `07`, the planned ones `08`, `09`, the
    references with them; with `--planned 08` the heading of `08` becomes `07`, `07` → `08`, the blocks in
    the order of their numbers, `--check-roadmap` is `exit 0`."""
    problems = []
    table = ("## Kivezetési tételek\n\n| TMP | Létrehozta | Kivezető ciklus |\n|---|---|---|\n"
             "| TMP-01 | cycle-06 | cycle-07 |\n\n")
    text = rm_text(rm_block(6, "Hat", True), rm_block(7, "Hét"), rm_block(8, "Nyolc", pre="Cycle 07"), table=table)
    root = rm_project(ctx, text, ["cycle-06-hat"])
    r, d = _co(ctx, root, "--create", "uj")
    t = (root / "specs/roadmap.md").read_text(encoding="utf-8")
    if r.returncode != 0 or d.get("number") != 7 or [h[9:11] for h in rm_heads(root)] != ["06", "08", "09"]:
        problems.append(f"--create: rc={r.returncode} {rm_heads(root)} {d}")
    if "**Előfeltétel:** Cycle 08" not in t or "| cycle-08 |" not in t or "Cycle 09 — Nyolc" not in t:
        problems.append(f"--create: the references did not shift — {t[-400:]}")
    root2 = ctx.workdir / "p2"
    root2.mkdir()
    shutil.copytree(root / "specs", root2 / "specs", ignore=shutil.ignore_patterns("cycle-07*"))
    (root2 / "specs/roadmap.md").write_text(text, encoding="utf-8")
    (root2 / "conventions.md").write_text(conventions(), encoding="utf-8")
    git(root2, "init", "-q", "-b", "main"); git(root2, "add", "-A"); git(root2, "commit", "-q", "-m", "i")
    r, d = _co(ctx, root2, "--create", "nyolc", "--planned", "08")
    t = (root2 / "specs/roadmap.md").read_text(encoding="utf-8")
    heads = rm_heads(root2)
    if (r.returncode != 0 or d.get("number") != 7 or heads[1] != "## Cycle 07 — Nyolc"
            or heads[2] != "## Cycle 08 — Hét" or "Cycle 07 — Nyolc" not in (d.get("roadmap_entry") or "")):
        problems.append(f"--planned 08: rc={r.returncode} {heads} {d}")
    if "**Előfeltétel:** Cycle 08" not in t:
        problems.append("--planned 08: Előfeltétel does not point to the old 07's new number")
    r = script(ctx, "cycle-open.py", "--check-roadmap", cwd=root2)
    expect(r, 0, problems=problems, label="--check-roadmap after --planned")
    r, d = _co(ctx, root2, "--create", "masik", "--planned", "05")
    if r.returncode != 2:
        problems.append(f"--planned for a non-planned number: rc={r.returncode}")
    return done(ctx, problems)


def _co_check_renumber(ctx):
    """The roadmap's invariant: a gap among the planned ones (`06` ✅, planned `08`, `09`) →
    `--check-roadmap` `exit 1` with the `--renumber` command, after `--renumber` `07`, `08` with the
    references; a different file order → `exit 1`, after `--renumber` `exit 0`."""
    problems = []
    text = rm_text(rm_block(6, "Hat", True), rm_block(8, "Nyolc"), rm_block(9, "Kilenc", pre="Cycle 08"))
    root = rm_project(ctx, text, ["cycle-06-hat"])
    r = script(ctx, "cycle-open.py", "--check-roadmap", cwd=root)
    expect(r, 1, "--renumber", "nem folytatólagosak", problems=problems, label="gap")
    r = script(ctx, "cycle-open.py", "--renumber", "--dry-run", cwd=root)
    expect(r, 0, "`08` → `07`", problems=problems, label="--renumber --dry-run")
    if "Cycle 08 — Nyolc" not in (root / "specs/roadmap.md").read_text():
        problems.append("--renumber --dry-run: the roadmap changed")
    r = script(ctx, "cycle-open.py", "--renumber", cwd=root)
    t = (root / "specs/roadmap.md").read_text(encoding="utf-8")
    if r.returncode != 0 or [h[9:11] for h in rm_heads(root)] != ["06", "07", "08"] or \
            "**Előfeltétel:** Cycle 07" not in t:
        problems.append(f"--renumber: rc={r.returncode} {rm_heads(root)}")
    expect(script(ctx, "cycle-open.py", "--check-roadmap", cwd=root), 0, problems=problems, label="after")
    (root / "specs/roadmap.md").write_text(
        rm_text(rm_block(6, "Hat", True), rm_block(8, "Nyolc"), rm_block(7, "Hét")), encoding="utf-8")
    expect(script(ctx, "cycle-open.py", "--check-roadmap", cwd=root), 1, "fájl-sorrend",
           problems=problems, label="order")
    expect(script(ctx, "cycle-open.py", "--renumber", cwd=root), 0, problems=problems, label="sorrend --renumber")
    if [h[9:11] for h in rm_heads(root)] != ["06", "07", "08"]:
        problems.append(f"order --renumber: {rm_heads(root)}")
    expect(script(ctx, "cycle-open.py", "--check-roadmap", cwd=root), 0, problems=problems, label="order after")
    return done(ctx, problems)


def _co_drop_planned(ctx):
    """`--drop-planned 07` (`08` does not refer to it) → `08` → `07`; with a reference pointing to it
    `exit 1` with the referring line, the roadmap unchanged."""
    problems = []
    root = rm_project(ctx, rm_text(rm_block(6, "Hat", True), rm_block(7, "Hét"), rm_block(8, "Nyolc")),
                      ["cycle-06-hat"])
    r = script(ctx, "cycle-open.py", "--drop-planned", "07", cwd=root)
    if r.returncode != 0 or rm_heads(root) != ["## Cycle 06 — Hat ✅", "## Cycle 07 — Nyolc"]:
        problems.append(f"--drop-planned: rc={r.returncode} {rm_heads(root)}")
    text = rm_text(rm_block(6, "Hat", True), rm_block(7, "Hét"), rm_block(8, "Nyolc", pre="Cycle 07"))
    (root / "specs/roadmap.md").write_text(text, encoding="utf-8")
    r = script(ctx, "cycle-open.py", "--drop-planned", "07", cwd=root)
    expect(r, 1, "roadmap.md:", "Előfeltétel:** Cycle 07", problems=problems, label="referenced")
    if (root / "specs/roadmap.md").read_text(encoding="utf-8") != text:
        problems.append("referenced: the roadmap changed")
    return done(ctx, problems)


def _co_roadmap_errors(ctx):
    """Duplicate number: `--next` is `exit 0`, `roadmap_errors` is not empty; `--create` stops with
    `exit 1` before the new cycle, without a branch. A dangling reference stops `--create` the same way."""
    problems = []
    root = rm_project(ctx, rm_text(rm_block(6, "Hat", True), rm_block(7, "Hét"), rm_block(7, "Másik")),
                      ["cycle-06-hat"])
    r, d = _co(ctx, root, "--next")
    if r.returncode != 0 or not d.get("roadmap_errors"):
        problems.append(f"dupla --next: rc={r.returncode} {d}")
    r = script(ctx, "cycle-open.py", "--create", "uj", cwd=root)
    expect(r, 1, "STOP", "dupla", problems=problems, label="dupla --create")
    if git(root, "branch", "--show-current").stdout.strip() != "main":
        problems.append("duplicate --create: opened a branch")
    (root / "specs/roadmap.md").write_text(
        rm_text(rm_block(6, "Hat", True), rm_block(7, "Hét", pre="Cycle 12")), encoding="utf-8")
    r = script(ctx, "cycle-open.py", "--create", "uj", cwd=root)
    expect(r, 1, "Cycle 12", problems=problems, label="dangling reference --create")
    return done(ctx, problems)


def _co_history_and_running(ctx):
    """Today's shape of flowx (`06` ✅, `08` ✅, `09` started, `07` a gap) → `--check-roadmap`
    `exit 0`, an informing line for `07`. Started with a running cycle branch (`feature/cycle-07-x`, in the
    roadmap a heading without a mark): it does not shift, `--next` = `08`. In No-VCS
    `--create` renumbers the same way."""
    problems = []
    root = rm_project(ctx, rm_text(rm_block(6, "Hat", True), rm_block(8, "Nyolc", True), rm_block(9, "SSE")),
                      ["cycle-06-hat", "cycle-08-nyolc", "cycle-09-sse"])
    r = script(ctx, "cycle-open.py", "--check-roadmap", cwd=root)
    expect(r, 0, "történeti lyuk", "`07`", problems=problems, label="historical gap")
    root2 = ctx.workdir / "p2"
    root2.mkdir()
    (root2 / "specs").mkdir()
    (root2 / "specs/roadmap.md").write_text(rm_text(rm_block(6, "Hat", True), rm_block(7, "Fut"), rm_block(8, "Terv")),
                                            encoding="utf-8")
    (root2 / "specs/cycle-06-hat").mkdir()
    (root2 / "conventions.md").write_text(conventions(), encoding="utf-8")
    git(root2, "init", "-q", "-b", "main"); git(root2, "add", "-A"); git(root2, "commit", "-q", "-m", "i")
    git(root2, "branch", "feature/cycle-07-fut")
    r, d = _co(ctx, root2, "--next")
    if r.returncode != 0 or d.get("next") != 8 or [x["num"] for x in d.get("planned", [])] != [8]:
        problems.append(f"running branch --next: rc={r.returncode} {d}")
    r, d = _co(ctx, root2, "--create", "uj", "--dry-run")
    if r.returncode != 0 or d.get("number") != 8 or d.get("renumbered") != [
            {"from": 8, "to": 9, "title": "## Cycle 08 — Terv"}]:
        problems.append(f"running branch --create: rc={r.returncode} {d}")
    root3 = ctx.workdir / "p3"
    (root3 / "specs/cycle-01-egy").mkdir(parents=True)
    (root3 / "specs/roadmap.md").write_text(rm_text(rm_block(1, "Egy", True), rm_block(2, "Kettő")), encoding="utf-8")
    (root3 / "conventions.md").write_text(conventions(vcs=False), encoding="utf-8")
    r, d = _co(ctx, root3, "--create", "uj")
    if r.returncode != 0 or d.get("vcs") != "none" or d.get("number") != 2 or \
            [h[9:11] for h in rm_heads(root3)] != ["01", "03"]:
        problems.append(f"No-VCS --create: rc={r.returncode} {rm_heads(root3)} {d}")
    return done(ctx, problems)


def ab_project(ctx, text, folders=(), cycle_branches=()):
    """A project on the main branch with the roadmap, with a bare local `origin`; the branches of
    `cycle_branches` open from the main branch, with one commit, and also go up to the remote."""
    root = rm_project(ctx, text, folders)
    bare = ctx.workdir / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    git(root, "remote", "add", "origin", str(bare))
    git(root, "push", "-q", "origin", "main")
    for b in cycle_branches:
        git(root, "switch", "-q", "-c", b)
        git(root, "commit", "-q", "--allow-empty", "-m", f"{b}: 01-cycles")
        git(root, "push", "-q", "origin", b)
        git(root, "switch", "-q", "main")
    return root


def _co_abandon_planned(ctx):
    """Planned `07`, `08`; `07` started (branch, on the remote too), then `--abandon 07` → at the roadmap's
    end `## Törölt ciklusok` / `### SSE — DELETED` (date, reason, branch), `08` → `07`, the local branch
    deleted, the remote delete command printed; the remote branch exists, yet takes no number (neither
    `--next`, `--check-roadmap` nor `--list-open` counts it); the deleted entry's branch name is
    unchanged; `cycle-status.py` does not list the abandoned cycle's folder."""
    problems = []
    text = rm_text(rm_block(6, "Hat", True), rm_block(7, "SSE", pre="Cycle 06"), rm_block(8, "Nyolc"))
    root = ab_project(ctx, text, ["cycle-06-hat"], ["feature/cycle-07-sse"])
    r, d = _co(ctx, root, "--abandon", "07", "--reason", "a téma elmaradt")
    t = (root / "specs/roadmap.md").read_text(encoding="utf-8")
    if r.returncode != 0 or d.get("local_deleted") != ["feature/cycle-07-sse"] or \
            d.get("remote_delete") != ["git push origin --delete feature/cycle-07-sse"]:
        problems.append(f"--abandon: rc={r.returncode} {d}")
    for needle in ("## Törölt ciklusok", "### SSE — DELETED", "**Ok:** a téma elmaradt", "`feature/cycle-07-sse`",
                   "## Cycle 07 — Nyolc"):
        if needle not in t:
            problems.append(f"not in the roadmap: {needle!r}")
    if "## Cycle 08" in t or "Cycle 07 — SSE" in t:
        problems.append("the old heading remained")
    if "feature/cycle-07-sse" not in git(root, "branch", "-r").stdout:
        problems.append("the remote branch disappeared (the script may not delete a remote one)")
    r, d = _co(ctx, root, "--next")
    if d.get("next") != 7:
        problems.append(f"--next with the remote abandoned branch: {d.get('next')} (expected 07)")
    expect(script(ctx, "cycle-open.py", "--check-roadmap", cwd=root), 0, problems=problems, label="--check-roadmap")
    r, d = _co(ctx, root, "--list-open")
    if any("cycle-07-sse" in i["branch"] for i in d.get("open", [])):
        problems.append(f"--list-open: the abandoned branch looks open — {d}")
    (root / "specs/cycle-07-sse").mkdir()
    r = script(ctx, "cycle-status.py", cwd=root)
    if "cycle-07-sse" in (r.stdout or ""):
        problems.append("cycle-status: the abandoned cycle is in the list")
    return done(ctx, problems)


def _co_abandon_edges(ctx):
    """A cycle with no trace on the main branch → only the branch is deleted, no roadmap write; for a merged
    cycle `exit 2`; with a started cycle behind it the number is a historical gap (informing line)."""
    problems = []
    root = ab_project(ctx, rm_text(rm_block(6, "Hat", True)), ["cycle-06-hat"], ["feature/cycle-07-x"])
    before = (root / "specs/roadmap.md").read_text(encoding="utf-8")
    r, d = _co(ctx, root, "--abandon", "07", "--reason", "x")
    if r.returncode != 0 or d.get("roadmap_written") or d.get("local_deleted") != ["feature/cycle-07-x"]:
        problems.append(f"no trace: rc={r.returncode} {d}")
    if (root / "specs/roadmap.md").read_text(encoding="utf-8") != before:
        problems.append("no trace: the roadmap changed")
    r = script(ctx, "cycle-open.py", "--abandon", "06", "--reason", "x", cwd=root)
    expect(r, 2, "be van olvasztva", problems=problems, label="merged")
    text = rm_text(rm_block(6, "Hat", True), rm_block(7, "Hét"), rm_block(8, "Nyolc"))
    root2 = ctx.workdir / "p2"
    root2.mkdir()
    (root2 / "specs/cycle-06-hat").mkdir(parents=True)
    (root2 / "specs/cycle-06-hat/.keep").write_text("")
    (root2 / "specs/roadmap.md").write_text(text, encoding="utf-8")
    (root2 / "conventions.md").write_text(conventions(), encoding="utf-8")
    git(root2, "init", "-q", "-b", "main"); git(root2, "add", "-A"); git(root2, "commit", "-q", "-m", "i")
    git(root2, "branch", "feature/cycle-07-het")
    git(root2, "branch", "feature/cycle-08-nyolc")
    r, d = _co(ctx, root2, "--abandon", "07", "--reason", "x")
    if r.returncode != 0 or not any("`07`" in x for x in d.get("roadmap_info", [])):
        problems.append(f"historical gap: rc={r.returncode} {d}")
    if "## Cycle 08 — Nyolc" not in (root2 / "specs/roadmap.md").read_text(encoding="utf-8"):
        problems.append("historical gap: the started 08 moved")
    return done(ctx, problems)


def _pcm_abandon(ctx):
    """`phase-commit.py --phase abandon` on the main branch: a short branch, the roadmap's commit, `--ff-only`
    back to the main branch, the branch deleted, a clean worktree."""
    problems = []
    text = rm_text(rm_block(6, "Hat", True), rm_block(7, "SSE"), rm_block(8, "Nyolc"))
    root = ab_project(ctx, text, ["cycle-06-hat"], ["feature/cycle-07-sse"])
    _co(ctx, root, "--abandon", "07", "--reason", "x")
    r = script(ctx, "phase-commit.py", "--phase", "abandon", "--message", "chore: cycle-07 elvetve — x", cwd=root)
    expect(r, 0, "fast-forward", problems=problems, label="abandon")
    if git(root, "log", "-1", "--format=%s", "main").stdout.strip() != "chore: cycle-07 elvetve — x":
        problems.append("the abandon commit is not on the main branch")
    if "abandon-cycle-07" in git(root, "branch").stdout or git(root, "status", "--porcelain").stdout.strip():
        problems.append("the branch remained, or the worktree is dirty")
    if git(root, "branch", "--show-current").stdout.strip() != "main":
        problems.append("not on the main branch")
    return done(ctx, problems)


def _mac_pending_proposal(ctx):
    """With an old-marker `conventions.md` and a `.alespec-requests/conventions-pending.md`
    `--skill as-merge-deploy-test` is `exit 1`, the message's first line is the pending proposal (with the date and
    the `/as-project-setup frissítés` command); without the file today's text; the CI text of `--format-only`
    is unchanged even with the file."""
    problems = []
    pending = ("# Függő javaslat\n\n- **Dátum:** 2026-10-14 22:30\n- **Mód:** frissítés\n\n| T01 | … |\n\n"
               "**NEM ALKALMAZVA** — a jóváhagyásodig a `conventions.md` nem változik.\n")
    root = project(ctx, conventions(marker=False), files={".alespec-requests/conventions-pending.md": pending})
    r = script(ctx, "main-ahead-check.py", "--skill", "as-merge-deploy-test", cwd=root)
    first = ((r.stdout or "").strip().splitlines() or [""])[0]
    expect(r, 1, problems=problems, label="with a pending proposal")
    if "jóváhagyásra vár" not in first or "2026-10-14 22:30" not in first or "/as-project-setup frissítés" not in first:
        problems.append(f"the first line is not the pending proposal: {first!r}")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    if "jóváhagyásra vár" in (r.stdout or ""):
        problems.append("--format-only: the CI text also mentions the pending proposal")
    (root / ".alespec-requests/conventions-pending.md").unlink()
    r = script(ctx, "main-ahead-check.py", "--skill", "as-merge-deploy-test", cwd=root)
    expect(r, 1, "/as-project-setup frissítés", problems=problems, label="without the file")
    if "jóváhagyásra vár" in (r.stdout or ""):
        problems.append("without the file: the pending proposal's line")
    return done(ctx, problems)


# ── report-gate-check — the report table bound to the run categories ────────

RG_HEAD = ("## Teszt-riportolás\n\n**Riport-generálás kötelező:** igen\n**Artefaktum-útvonal alapja:** kör-mappa\n"
           "**Riport-fázisok:** validate, dev-test\n\n")
RG_TABLE = ("| Teszt-kategória | Futtatási kategóriák | Eszköz | Riport-generáló parancs | Artefaktum a kör-mappában |\n"
            "|---|---|---|---|---|\n"
            "| Unit | unit | pytest | `pytest --html=unit-report.html` | `unit-report.html` |\n"
            "| Lefedettség | unit | coverage.py | `coverage html` | `coverage/` |\n"
            "| Lefedettség (lcov) | unit | coverage.py | `coverage lcov` | `lcov.info` |\n"
            "| E2E | rest-e2e-remote | pytest | `pytest e2e --html=e2e-report.html` | `e2e-report.html` |\n\n")
RG_OLD_TABLE = ("| Teszt-kategória | Eszköz | Riport-generáló parancs | Artefaktum a kör-mappában |\n|---|---|---|---|\n"
                "| Unit | pytest | `pytest --html=unit-report.html` | `unit-report.html` |\n\n")
RG_CYCLE = "specs/cycle-01-x"


def _rg_project(ctx, table=RG_TABLE, marker=None):
    conv = conventions(rest=REST.replace("## Teszt-riportolás\n\nnincs előírás\n\n", RG_HEAD + table))
    root = project(ctx, set_marker(conv, marker) if marker else conv, vcs=False, cycle="cycle-01-x")
    return root


def _rg_round(root, folder, ran, files=None):
    """A round's folder: `results.json` (with the run / `NOT_RUN` categories, its start one minute
    earlier) and the files {path: content}."""
    import time
    d = root / RG_CYCLE / "test-report" / folder
    d.mkdir(parents=True, exist_ok=True)
    (d / "results.json").write_text(json.dumps({"started_at": time.time() - 60, "results": [
        {"kategoria": k, "status": s} for k, s in ran.items()]}), encoding="utf-8")
    for rel, text in (files or {}).items():
        f = d / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    return d


def _rg(ctx, root, folder):
    return script(ctx, "report-gate-check.py", "conventions.md", RG_CYCLE,
                  "--report-subdir", f"test-report/{folder}", cwd=root)


def _rg_remote_only(ctx):
    """The report's case: only one remote category ran in the dev test — the unit and the
    coverage row skipped, with a reason, `exit 0` (formerly: `exit 1`, with the missing unit report)."""
    root = _rg_project(ctx)
    _rg_round(root, "dev-test", {"rest-e2e-remote": "PASS", "unit": "NOT_RUN"},
              {"e2e-report.html": "<html>dev 1</html>"})
    r = _rg(ctx, root, "dev-test")
    problems = []
    expect(r, 0, "kihagyva", "unit", "e2e-report.html", problems=problems, label="only a remote category")
    _rg_round(root, "validate/round-01", {"rest-e2e-remote": "NOT_RUN"})
    r = _rg(ctx, root, "validate/round-01")
    expect(r, 0, "egyik sor sem kötelező", problems=problems, label="no mandatory row")
    return done(ctx, problems)


def _rg_missing_ran(ctx):
    """The missing artifact of a category that ran (`ENV` ran too) is `exit 1`, and the failure's
    text does not ask for copying."""
    root = _rg_project(ctx)
    _rg_round(root, "dev-test", {"rest-e2e-remote": "PASS", "unit": "ENV"},
              {"e2e-report.html": "<html>dev</html>", "coverage/index.html": "<html>c</html>",
               "lcov.info": "TN:\n"})
    r = _rg(ctx, root, "dev-test")
    problems = []
    expect(r, 1, "unit-report.html", "NE másold", problems=problems, label="missing unit report")
    if "másold az artefaktumot" in (r.stdout or ""):
        problems.append("the failure's text asks for copying")
    return done(ctx, problems)


def _rg_copy(ctx):
    """`MÁSOLAT`: the single-file HTML report and the HTML folder of `validate/round-02` as byte-identical
    copies in `dev-test/` → `exit 1`; the identical `lcov.info` without HTML is not a failure; nor is an
    identical file put on top from the examined folder's own round (`dev-test/round-03/`)."""
    root = _rg_project(ctx)
    same = {"unit-report.html": "<html>unit 2026-10-14 10:00</html>",
            "coverage/index.html": "<html>cov 10:00</html>", "coverage/app.js": "x()",
            "lcov.info": "TN:\nSF:a.py\nend_of_record\n"}
    _rg_round(root, "validate/round-02", {"unit": "PASS"}, same)
    _rg_round(root, "dev-test", {"unit": "PASS", "rest-e2e-remote": "NOT_RUN"}, same)
    r = _rg(ctx, root, "dev-test")
    problems = []
    expect(r, 1, "MÁSOLAT", "unit-report.html", "coverage/", problems=problems, label="copied HTML report")
    if "lcov.info (MÁSOLAT)" in (r.stdout or ""):
        problems.append("the identical `lcov.info` without HTML became MÁSOLAT")
    own = {"unit-report.html": "<html>unit dev 11:00</html>", "coverage/index.html": "<html>cov 11:00</html>",
           "coverage/app.js": "x()", "lcov.info": "TN:\nSF:a.py\nend_of_record\n"}
    _rg_round(root, "dev-test", {"unit": "PASS", "rest-e2e-remote": "NOT_RUN"}, own)
    (root / RG_CYCLE / "test-report" / "dev-test" / "round-03").mkdir(parents=True, exist_ok=True)
    (root / RG_CYCLE / "test-report" / "dev-test" / "round-03" / "unit-report.html").write_text(
        own["unit-report.html"], encoding="utf-8")
    r = _rg(ctx, root, "dev-test")
    expect(r, 0, "lcov.info", problems=problems, label="own report, identical lcov, own round")
    return done(ctx, problems)


def _rg_glob(ctx):
    """A glob in the artifact cell (`target/surefire-reports/*.xml` — JUnit writes one file per test class, live
    Copilot trial 2026-12-10): the matched files count — two fresh XML files → `exit 0`; no match → `exit 1`
    with the missing pattern; only an empty match → `exit 1`."""
    table = RG_TABLE.replace("`unit-report.html` |", "`target/surefire-reports/*.xml` |")
    problems = []
    root = _rg_project(ctx, table=table)
    _rg_round(root, "validate/round-01", {"unit": "PASS"},
              {"target/surefire-reports/TEST-a.xml": "<testsuite/>", "target/surefire-reports/TEST-b.xml": "<testsuite/>",
               "coverage/index.html": "<html>cov</html>", "lcov.info": "TN:\n"})
    r = _rg(ctx, root, "validate/round-01")
    expect(r, 0, problems=problems, label="two matched XML files")
    reports = root / RG_CYCLE / "test-report" / "validate" / "round-01" / "target"
    shutil.rmtree(reports)
    r = _rg(ctx, root, "validate/round-01")
    expect(r, 1, "surefire-reports/*.xml", problems=problems, label="no match")
    (reports / "surefire-reports").mkdir(parents=True)
    (reports / "surefire-reports" / "TEST-a.xml").write_text("", encoding="utf-8")
    r = _rg(ctx, root, "validate/round-01")
    expect(r, 1, problems=problems, label="only an empty match")
    return done(ctx, problems)


def _rg_no_results(ctx):
    """Without `results.json` the evidence of the run is missing → `exit 1`, with the reason for the gap."""
    root = _rg_project(ctx)
    d = root / RG_CYCLE / "test-report" / "dev-test"
    d.mkdir(parents=True)
    (d / "unit-report.html").write_text("<html>u</html>", encoding="utf-8")
    r = _rg(ctx, root, "dev-test")
    problems = []
    expect(r, 1, "results.json", "run-tests.py", problems=problems, label="without results.json")
    return done(ctx, problems)


def _rg_old_table(ctx):
    """The old table without the category column is `exit 2`, with the `frissítés` command."""
    root = _rg_project(ctx, table=RG_OLD_TABLE, marker=3)
    _rg_round(root, "dev-test", {"unit": "PASS"}, {"unit-report.html": "<html>u</html>"})
    r = _rg(ctx, root, "dev-test")
    problems = []
    expect(r, 2, "Futtatási kategóriák", "/as-project-setup frissítés", problems=problems, label="old table")
    return done(ctx, problems)


# ── pr-round fresh — the main-branch check of the cycle end without a PR ─────

FR_CYCLE = "specs/cycle-01-x"
FR_REPORT = "# Validálási riport\n\n## Kör 1 — 2026-10-15 10:00 — teljes kör — PASS\n\nzöld\n"


def _fr_repo(ctx, quick=False, remote=False, doc_sync=True, plan="**Telepítést érint:** nem — könyvtár\n",
             trial="not-needed — nincs"):
    """The cycle branch with a green validation round (the round's commit is the last commit of `06`), with
    the commit of `07` and — in the full flow — the commit of `08` (`docs-generated/`, `README.md`). `trial` is
    the project's trial-install state (it handles installing only with `ready` / `planned` / `needed`)."""
    files = {"src/a.py": "A = 1\n", "README.md": "# x\n"}
    root = project(ctx, conventions(trial=trial), cycle="cycle-01-x", files=files, remote=remote,
                   branch="feature/cycle-01-x")
    c = root / FR_CYCLE
    if not quick:
        (c / "plan.md").write_text("# Terv\n\n" + plan, encoding="utf-8")
    (root / "src" / "a.py").write_text("A = 2\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 06-implement - done")
    sha = git(root, "rev-parse", "HEAD").stdout.strip()
    v = c / "test-report" / "validate"
    (v / "round-01").mkdir(parents=True)
    (v / "validation-report.md").write_text(FR_REPORT, encoding="utf-8")
    (v / "round-01" / "results.json").write_text(json.dumps({"commit": sha, "dirty": False, "results": [
        {"kategoria": "unit", "status": "PASS"}]}), encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 07-validate")
    if not quick and doc_sync:
        (root / "docs-generated").mkdir()
        (root / "docs-generated" / "system-overview.md").write_text("# x\n", encoding="utf-8")
        (root / "README.md").write_text("# x — slugify\n", encoding="utf-8")
        (c / "doc-sync-plan.md").write_text("# terv\n", encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "cycle-01: 08-doc-sync")
    return root


def _fr(ctx, root):
    return script(ctx, "pr-round.py", "fresh", FR_CYCLE, cwd=root)


def _fr_commit(root, rel, text, msg, branch=None):
    if branch:
        git(root, "switch", "-q", branch)
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", msg)


def _fr_not_moved(ctx):
    """The main branch did not move; after the round of `07` only `08` wrote (`README.md`, `docs-generated/`), after that
    only `specs/` changed → `exit 0`. Without a remote only the local main branch counts."""
    root = _fr_repo(ctx)
    problems = []
    expect(_fr(ctx, root), 0, "OK:", "main = ", problems=problems, label="did not move")
    _fr_commit(root, "specs/roadmap.md", "# r\n", "cycle-01: roadmap")
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="only specs/ changed")
    return done(ctx, problems)


def _fr_sandbox_free(ctx):
    """A cycle that affects the install without a `sandbox` row: `fresh` does not ask for the trial install → `exit 0`
    (`skip` would run the PR round here)."""
    root = _fr_repo(ctx, plan="**Telepítést érint:** igen — a deploy/ változik\n"
                              "**Telepítés kipróbálása a validálásban:** igen — kipróbáljuk\n", trial="needed")
    problems = []
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="without sandbox")
    r = script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)
    expect(r, 1, "RUN:", problems=problems, label="a skip ugyanitt")
    return done(ctx, problems)


def _fr_code_after(ctx):
    """A code change after closing `08` → `exit 1`, with the validation command; a code file that came in
    with the commit of `08` (outside the files of `08`) → `exit 1`."""
    root = _fr_repo(ctx)
    _fr_commit(root, "src/a.py", "A = 3\n", "kézi javítás")
    problems = []
    r = _fr(ctx, root)
    expect(r, 1, "STOP:", "/as-validate input: @specs/cycle-01-x", "/as-doc-sync input: @specs/cycle-01-x",
           "/as-merge-deploy-test input: @specs/cycle-01-x", "ujjlenyomat nélkül készült", "kód változott",
           "egyszer újra kell validálni", "számol ujjlenyomatot", problems=problems, label="code after 08")
    if "/as-synchronize" in r.stdout:
        problems.append("code after 08: the output also asks for the sync")
    shutil.rmtree(root)
    root = _fr_repo(ctx, doc_sync=False)
    (root / "docs-generated").mkdir()
    (root / "docs-generated" / "x.md").write_text("# x\n", encoding="utf-8")
    _fr_commit(root, "src/b.py", "B = 1\n", "cycle-01: 08-doc-sync")
    expect(_fr(ctx, root), 1, "src/b.py", "/as-validate input:", "a doc-sync saját fájljain kívül",
           "ujjlenyomat nélkül készült", "nem igazolhatók", "számol ujjlenyomatot",
           problems=problems, label="code in the commit of 08")
    return done(ctx, problems)


def _fr_main_ahead(ctx):
    """The main branch moved ahead, not brought in → `exit 1` with the sync, the validation and the doc-sync command;
    brought in (merge), but no green round after it → `exit 1` with the validation command, without a sync;
    after the sync's rebase (the round's commit is not on the branch) → `exit 1` with the validation command."""
    root = _fr_repo(ctx)
    _fr_commit(root, "src/m.py", "M = 1\n", "más ciklus", branch="main")
    git(root, "switch", "-q", "feature/cycle-01-x")
    problems = []
    expect(_fr(ctx, root), 1, "/as-synchronize input: @specs/cycle-01-x", "/as-validate input:",
           "/as-doc-sync input:", problems=problems, label="moved ahead, not brought in")
    git(root, "branch", "-q", "rebased")
    git(root, "merge", "-q", "--no-edit", "main")
    r = _fr(ctx, root)
    expect(r, 1, "/as-validate input: @specs/cycle-01-x", "main", problems=problems, label="brought in, no new round")
    if "/as-synchronize" in r.stdout:
        problems.append("brought in: the output asks for the sync")
    git(root, "switch", "-q", "rebased")
    git(root, "rebase", "-q", "main")
    r = _fr(ctx, root)
    expect(r, 1, "/as-validate input:", problems=problems, label="after rebase")
    if "/as-synchronize" in r.stdout:
        problems.append("after rebase: the output asks for the sync")
    return done(ctx, problems)


def _fr_local_ahead(ctx):
    """The local main branch is one commit ahead of `origin` (another cycle merged without a PR,
    not pushed); the round's commit contains only the tip of `origin` → `exit 1` with the
    sync command. After the push, without bringing in the local main branch, the same."""
    root = _fr_repo(ctx, remote=True)
    problems = []
    expect(_fr(ctx, root), 0, "origin/main = ", problems=problems, label="remote, did not move")
    _fr_commit(root, "src/m.py", "M = 1\n", "más ciklus", branch="main")
    git(root, "switch", "-q", "feature/cycle-01-x")
    expect(_fr(ctx, root), 1, "/as-synchronize", "main", problems=problems, label="the local main branch is ahead")
    return done(ctx, problems)


def _fr_fetch_failed(ctx):
    """Unreachable `origin`: `fresh` is `exit 2`, with the reason of the fetch error — no silent
    fallback to the local main branch."""
    root = _fr_repo(ctx)
    git(root, "remote", "add", "origin", str(ctx.workdir / "nincs-ilyen.git"))
    problems = []
    expect(_fr(ctx, root), 2, "git fetch origin main", problems=problems, label="unreachable origin")
    return done(ctx, problems)


def _fr_quick_flow(ctx):
    """Quick-flow cycle (no `plan.md`, no `08`): measures from the round's commit; on a code change the
    `/as-validate-quick-flow` command, without doc-sync."""
    root = _fr_repo(ctx, quick=True)
    problems = []
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="quick-flow, did not move")
    _fr_commit(root, "src/a.py", "A = 9\n", "kézi javítás")
    r = _fr(ctx, root)
    expect(r, 1, "/as-validate-quick-flow input: @specs/cycle-01-x", problems=problems, label="quick-flow, code")
    if "/as-doc-sync" in r.stdout:
        problems.append("quick-flow: the output asks for doc-sync")
    return done(ctx, problems)


def _vg_pr_ready_repo(ctx, quick, marker="cycle-01"):
    """A finished cycle on its branch (`_fr_repo`): the documents `Kész`, a green round with its review, and — for the
    quick-flow — the narrow doc-sync's `docs-generated/` page with the cycle's marker, committed on the branch."""
    root = _fr_repo(ctx, quick=quick)
    c = root / FR_CYCLE
    done_ = "**Státusz:** `Kész`\n"
    (c / "tasks.md").write_text("# Taskok\n\n" + done_ + "\n- [x] T001 — kész\n", encoding="utf-8")
    if quick:
        # the quick-flow's approved spec-plan stays `Task írásra kész`: the validation writes `Kész` into tasks.md only
        (c / "spec-plan.md").write_text("# Spec-plan\n\n**Státusz:** `Task írásra kész`\n", encoding="utf-8")
        (c / "spec.md").unlink(missing_ok=True)
        (root / "docs-generated").mkdir(exist_ok=True)
        (root / "docs-generated" / "README.md").write_text("# Docs\n\n- `a.md` — A\n", encoding="utf-8")
        (root / "docs-generated" / "a.md").write_text(f"# A\n\n**Utolsó frissítés:** {marker}\n", encoding="utf-8")
    else:
        (c / "spec.md").write_text("# Spec\n\n" + done_, encoding="utf-8")
        (c / "plan.md").write_text("# Terv\n\n" + done_ + "**Telepítést érint:** nem — könyvtár\n", encoding="utf-8")
    rd = c / "test-report" / "validate" / "round-01"
    (rd / "code-review.md").write_text("# Review\n\n**Státusz:** `Review kész`\n\n## Must fix\n\nNincs.\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: kész")
    return root


def _vg_pr_ready(ctx):
    """E11 (L40-D11): `validate-gate-check.py --pr-ready` — a finished quick-flow cycle (no `doc-sync-plan.md`, no
    `08`) `exit 0`, without `/as-doc-sync`; the same with a failed DS22 (the page's marker not bumped) `exit 1` with
    `/as-validate-quick-flow`; a commit carrying code and `tasks.md` after the green round `exit 1` with
    `/as-validate-quick-flow`; a full cycle without `doc-sync-plan.md` `exit 1` with `/as-doc-sync`; a quick-flow
    `spec-plan.md` still in draft `exit 1` (the approved `Task írásra kész` passes — the validation writes `Kész`
    into `tasks.md` only)."""
    problems = []
    gate = lambda root: script(ctx, "validate-gate-check.py", FR_CYCLE, "--pr-ready", cwd=root)  # noqa: E731
    root = _vg_pr_ready_repo(ctx, quick=True)
    r = gate(root)
    expect(r, 0, problems=problems, label="quick-flow, finished")
    if "/as-doc-sync" in r.stdout + r.stderr:
        problems.append("quick-flow: the output asks for `/as-doc-sync`")
    _fr_commit(root, "src/a.py", "A = 9\n", "kód a validálás után")
    (root / FR_CYCLE / "tasks.md").write_text((root / FR_CYCLE / "tasks.md").read_text(encoding="utf-8") + "- [x] T002\n",
                                             encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "kód és tasks.md")
    r = gate(root)
    expect(r, 1, "/as-validate-quick-flow", problems=problems, label="quick-flow, code after the green round")
    sub = ctx.workdir / "ds22"
    sub.mkdir()
    root = _vg_pr_ready_repo(_Sub(ctx, sub), quick=True, marker="cycle-00")
    r = gate(root)
    expect(r, 1, "/as-validate-quick-flow", problems=problems, label="quick-flow, DS22 failed")
    sub = ctx.workdir / "draft"
    sub.mkdir()
    root = _vg_pr_ready_repo(_Sub(ctx, sub), quick=True)
    (root / FR_CYCLE / "spec-plan.md").write_text("# Spec-plan\n\n**Státusz:** `Piszkozat`\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "piszkozat")
    r = gate(root)
    expect(r, 1, "spec-plan.md", problems=problems, label="quick-flow, spec-plan.md in draft")
    sub = ctx.workdir / "full"
    sub.mkdir()
    root = _vg_pr_ready_repo(_Sub(ctx, sub), quick=False)
    (root / FR_CYCLE / "doc-sync-plan.md").unlink()
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "nincs doc-sync terv")
    r = gate(root)
    expect(r, 1, "/as-doc-sync", problems=problems, label="full flow, no doc-sync-plan.md")
    return done(ctx, problems)


def _fr_skip_framework_files(ctx):
    """After the green round only the framework's files change — a reinstall (`.ci/x.sh` with the
    registry, an `.alespec-env/` file) and a `conventions.md` line → `skip` and `fresh`
    `exit 0`; a change of a source file → `exit 1`."""
    root = _fr_repo(ctx, doc_sync=False)
    problems = []
    skip = lambda: script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)  # noqa: E731
    expect(skip(), 0, "SKIP:", problems=problems, label="after the green round")
    (root / ".claude").mkdir(exist_ok=True)
    (root / ".claude" / "alespec-install.json").write_text(
        json.dumps({"schema": 2, "files": {".ci/x.sh": "0" * 64}}), encoding="utf-8")
    (root / ".alespec-env").mkdir(exist_ok=True)
    (root / ".alespec-env" / "deploy.env").write_text("X=1\n", encoding="utf-8")
    _fr_commit(root, ".ci/x.sh", "echo 1\n", "újratelepítés")
    _fr_commit(root, "conventions.md", conventions() + "\n<!-- egy sor -->\n", "conventions")
    expect(skip(), 0, "SKIP:", problems=problems, label="only a framework file and conventions.md")
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="fresh: only a framework file and conventions.md")
    _fr_commit(root, "src/a.py", "A = 5\n", "kézi javítás")
    expect(skip(), 1, "RUN:", problems=problems, label="a source file changed")
    return done(ctx, problems)

# ── the green round at the cycle end after the fix loop (the code fingerprint) ──

def _ff_module():
    sys.path.insert(0, str(SCRIPTS))
    try:
        import framework_files
    finally:
        sys.path.pop(0)
    return framework_files


def _fl_repo(ctx, commit_fix=True):
    """The cycle branch: the commit of `06`, then the fix loop's uncommitted fixes — a modified
    source file, a new (untracked) source file, a deleted tracked file, the mark of `tasks.md` —,
    on these a green full round (`dirty: true`, with the code fingerprint, with `run-tests.py`'s shared
    computation), then the commit of `07` (`commit_fix=False`: without the fix, only the cycle's folder)."""
    files = {"src/a.py": "A = 1\n", "src/old.py": "O = 1\n", "README.md": "# x\n"}
    root = project(ctx, conventions(), cycle="cycle-01-x", files=files, branch="feature/cycle-01-x")
    c = root / FR_CYCLE
    (c / "plan.md").write_text("# Terv\n\n**Telepítést érint:** nem — könyvtár\n", encoding="utf-8")
    (c / "tasks.md").write_text("- [x] T1\n", encoding="utf-8")
    (root / "src" / "a.py").write_text("A = 2\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 06-implement - done")
    sha = git(root, "rev-parse", "HEAD").stdout.strip()
    (root / "src" / "a.py").write_text("A = 3  # javítva\n", encoding="utf-8")
    (root / "src" / "new.py").write_text("N = 1\n", encoding="utf-8")
    (root / "src" / "old.py").unlink()
    (c / "tasks.md").write_text("- [x] T1\n- [x] [validate-loop] F1\n", encoding="utf-8")
    fp, tree = _ff_module().worktree_fingerprint(root, revs=("HEAD",))
    v = c / "test-report" / "validate"
    (v / "round-01").mkdir(parents=True)
    (v / "validation-report.md").write_text(FR_REPORT, encoding="utf-8")
    (v / "round-01" / "results.json").write_text(json.dumps({
        "commit": sha, "dirty": True, "code_fingerprint": fp, "code_tree": tree,
        "results": [{"kategoria": "unit", "status": "PASS"}]}), encoding="utf-8")
    if commit_fix:
        git(root, "add", "-A")
    else:
        git(root, "add", "--", FR_CYCLE)
    git(root, "commit", "-q", "-m", "cycle-01: 07-validate")
    return root


def _fl_doc_sync(root, extra=None):
    (root / "docs-generated").mkdir(exist_ok=True)
    (root / "docs-generated" / "system-overview.md").write_text("# x\n", encoding="utf-8")
    (root / "README.md").write_text("# x — slugify\n", encoding="utf-8")
    (root / FR_CYCLE / "doc-sync-plan.md").write_text("# terv\n", encoding="utf-8")
    for rel, text in (extra or {}).items():
        (root / rel).write_text(text, encoding="utf-8")
    git(root, "add", "--", "docs-generated", "README.md", FR_CYCLE, *(extra or {}))
    git(root, "commit", "-q", "-m", "cycle-01: 08-doc-sync")


def _fl_fresh(ctx):
    """The `dirty: true` green round after the fix loop: after the commit of `07` (with the fix, the new file, the deletion) and
    of `08` (`README.md`, `docs-generated/`) `fresh` is `exit 0`; then a manual
    code change → `exit 1`, with the file's name; the commit of `07` without the fix → `exit 1`; `08` also writes a
    source file → `exit 1`; a `dirty: true` round without a fingerprint → `exit 1` (today's rule)."""
    problems = []
    root = _fl_repo(ctx)
    _fl_doc_sync(root)
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="after 07 + 08")
    _fr_commit(root, "src/a.py", "A = 4\n", "kézi javítás")
    expect(_fr(ctx, root), 1, "STOP:", "src/a.py", "/as-validate input: @specs/cycle-01-x",
           problems=problems, label="manual code change after 08")
    shutil.rmtree(root)
    root = _fl_repo(ctx, commit_fix=False)
    _fl_doc_sync(root)
    expect(_fr(ctx, root), 1, "STOP:", "src/a.py", problems=problems, label="the fix is not in the commit of 07")
    shutil.rmtree(root)
    root = _fl_repo(ctx)
    _fl_doc_sync(root, extra={"src/b.py": "B = 1\n"})
    expect(_fr(ctx, root), 1, "src/b.py", problems=problems, label="08 also writes a source file")
    shutil.rmtree(root)
    root = _fl_repo(ctx)
    results = root / FR_CYCLE / "test-report" / "validate" / "round-01" / "results.json"
    data = json.loads(results.read_text(encoding="utf-8"))
    data.pop("code_fingerprint")
    data.pop("code_tree")
    _fr_commit(root, results.relative_to(root).as_posix(), json.dumps(data), "régi results.json")
    _fl_doc_sync(root)
    r = _fr(ctx, root)
    expect(r, 1, "STOP:", "ujjlenyomat nélkül készült", "dirty: true", "egyszer újra kell validálni",
           "számol ujjlenyomatot", "/as-validate input: @specs/cycle-01-x", problems=problems,
           label="without fingerprint")
    if "nem tiszta munkafán futott (dirty: true, " in (r.stdout or ""):
        problems.append("without fingerprint: the old reason text is in the output")
    return done(ctx, problems)


def _fl_skip(ctx):
    """`skip` likewise: the `dirty: true` green round after the fix loop can be skipped after the commit of `07`
    (`exit 0`); after a manual code change → `exit 1`, with the file's name; without a fingerprint → `exit 1`."""
    problems = []
    root = _fl_repo(ctx)
    skip = lambda: script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)  # noqa: E731
    expect(skip(), 0, "SKIP:", problems=problems, label="after 07")
    _fr_commit(root, "src/new.py", "N = 2\n", "kézi javítás")
    expect(skip(), 1, "RUN:", "src/new.py", problems=problems, label="manual code change")
    shutil.rmtree(root)
    root = _fl_repo(ctx)
    results = root / FR_CYCLE / "test-report" / "validate" / "round-01" / "results.json"
    data = json.loads(results.read_text(encoding="utf-8"))
    data.pop("code_fingerprint")
    _fr_commit(root, results.relative_to(root).as_posix(), json.dumps(data), "régi results.json")
    r = skip()
    expect(r, 1, "RUN:", "ujjlenyomat nélkül készült", "dirty: true", "egyszer újra kell validálni",
           "számol ujjlenyomatot", problems=problems, label="without fingerprint")
    if "nem tiszta munkafán futott (dirty: true, " in (r.stdout or ""):
        problems.append("without fingerprint: the old reason text is in the output")
    return done(ctx, problems)


def _nf_reason(ctx):
    """The stop reason of a round without a fingerprint: for code changed since the round `skip` gives the new reason and
    the „számol” line of the current install; if the current install does not compute either (in the worktree a
    nested git repository without commits — `worktree_fingerprint()` does not compute then),
    `fresh` and `skip` give the command for a report."""
    problems = []
    root = _fr_repo(ctx, doc_sync=False)
    skip = lambda: script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)  # noqa: E731
    _fr_commit(root, "src/a.py", "A = 7\n", "kézi javítás")
    expect(skip(), 1, "RUN:", "ujjlenyomat nélkül készült", "kód változott", "egyszer újra kell validálni",
           "számol ujjlenyomatot", problems=problems, label="skip, code change")
    shutil.rmtree(root)
    root = _fr_repo(ctx)
    results = root / FR_CYCLE / "test-report" / "validate" / "round-01" / "results.json"
    data = json.loads(results.read_text(encoding="utf-8"))
    data["dirty"] = True
    _fr_commit(root, results.relative_to(root).as_posix(), json.dumps(data), "dirty kör")
    (root / "vendor" / "sub").mkdir(parents=True)
    git(root / "vendor" / "sub", "init", "-q")
    if _ff_module().worktree_fingerprint(root, revs=("HEAD",))[0] is not None:
        problems.append("the fingerprint computes even with the nested repository without commits")
    for label, r in (("fresh, does not compute", _fr(ctx, root)), ("skip, does not compute", skip())):
        expect(r, 1, "ujjlenyomat nélkül készült", "sem számol ujjlenyomatot", "/as-report-alespec-issue",
               problems=problems, label=label)
    return done(ctx, problems)


UT_FILES = (("config/redis/x-invalid/password", "1234567890123"), ("config/redis/x-invalid/username", ""))


def _ut_repo(ctx, doc_sync=True):
    """The project case: before the round an untracked product of a test run in the worktree (two files in a
    `config/redis/<x>-invalid/` folder, in `HEAD` a tracked sibling folder), on this a green
    full round (with the code fingerprint and its tree), the commit of `07` with the cycle's folder and the
    tracked files (`git add -u`) — the product stays in the worktree; in the full flow the commit of `08`."""
    files = {"src/a.py": "A = 1\n", "config/redis/ok/password": "secret\n", "README.md": "# x\n"}
    root = project(ctx, conventions(), cycle="cycle-01-x", files=files, branch="feature/cycle-01-x")
    c = root / FR_CYCLE
    (c / "plan.md").write_text("# Terv\n\n**Telepítést érint:** nem — könyvtár\n", encoding="utf-8")
    (root / "src" / "a.py").write_text("A = 2\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 06-implement - done")
    sha = git(root, "rev-parse", "HEAD").stdout.strip()
    for rel, text in UT_FILES:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    fp, tree = _ff_module().worktree_fingerprint(root, revs=("HEAD",))
    v = c / "test-report" / "validate"
    (v / "round-01").mkdir(parents=True)
    (v / "validation-report.md").write_text(FR_REPORT, encoding="utf-8")
    (v / "round-01" / "results.json").write_text(json.dumps({
        "commit": sha, "dirty": False, "code_fingerprint": fp, "code_tree": tree, "fingerprint_version": 2,
        "results": [{"kategoria": "unit", "status": "PASS"}]}), encoding="utf-8")
    git(root, "add", "--", FR_CYCLE)
    git(root, "add", "-u")
    git(root, "commit", "-q", "-m", "cycle-01: 07-validate")
    if doc_sync:
        _fl_doc_sync(root)
    return root


def _ut_commit(root, rel, text, msg):
    """A file's commit without `git add -A` — the untracked product stays in the worktree."""
    (root / rel).parent.mkdir(parents=True, exist_ok=True)
    (root / rel).write_text(text, encoding="utf-8")
    git(root, "add", "--", rel)
    git(root, "commit", "-q", "-m", msg)


def _ut_ignore(root):
    (root / ".gitignore").write_text("config/redis/x-invalid/\n", encoding="utf-8")
    git(root, "add", ".gitignore")
    git(root, "commit", "-q", "-m", "gitignore: tesztfutás terméke")


def _fr_untracked_ignored(ctx):
    """The project case at the cycle end: in the validated code an untracked product of a test run, the commit
    did not take it → `fresh` is `exit 1`; after a `.gitignore` line and a commit → `exit 0`, without
    revalidation (the product stays in the worktree)."""
    root = _ut_repo(ctx)
    problems = []
    expect(_fr(ctx, root), 1, "config/redis/x-invalid/password", problems=problems, label="the product in the round's tree")
    _ut_ignore(root)
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="after .gitignore + commit")
    if not (root / UT_FILES[0][0]).is_file():
        problems.append("the product disappeared from the worktree")
    return done(ctx, problems)


def _fr_untracked_left(ctx):
    """`kind: untracked`: the stop names the untracked files, the task is the commit or the
    `.gitignore`, then `/as-merge-deploy-test` — without `/as-validate`; the mixed difference (a
    tracked file changed too) is the validation path, with the class of untracked files; after the committed
    (unchanged content) product → `exit 0`."""
    problems = []
    root = _ut_repo(ctx)
    sys.path.insert(0, str(SCRIPTS))
    cwd = os.getcwd()
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("_prr_ut", SCRIPTS / "pr-round.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        os.chdir(root)
        res = mod.fresh_decision(FR_CYCLE)
    finally:
        os.chdir(cwd)
        sys.path.pop(0)
    if res.get("kind") != "untracked":
        problems.append(f"the decision's kind is {res.get('kind')!r}, not 'untracked'")
    r = _fr(ctx, root)
    expect(r, 1, "STOP:", "nem követett fájlok", "config/redis/x-invalid/password", "config/redis/x-invalid/username",
           ".gitignore", "/as-merge-deploy-test input: @specs/cycle-01-x", "Újravalidálás nem kell",
           problems=problems, label="untracked")
    if "/as-validate" in (r.stdout or ""):
        problems.append("untracked: the output asks for /as-validate")
    _ut_commit(root, "src/a.py", "A = 3\n", "kézi javítás")
    r = _fr(ctx, root)
    expect(r, 1, "/as-validate input: @specs/cycle-01-x", "src/a.py", "nem követett, a commit nem vitte",
           problems=problems, label="mixed difference")
    shutil.rmtree(root)
    root = _ut_repo(ctx)
    git(root, "add", "--", "config/redis/x-invalid")
    git(root, "commit", "-q", "-m", "a termék a kód része")
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="the product committed")
    return done(ctx, problems)


def _fr_skip_untracked_left(ctx):
    """`skip` likewise: for an untracked file the commit did not take `exit 1`, with the new reason (the commit
    or the `.gitignore`, „ha nem javítod, a PR-validálás lefut”), without a command; after `.gitignore`
    → `exit 0`."""
    root = _ut_repo(ctx, doc_sync=False)
    skip = lambda: script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)  # noqa: E731
    problems = []
    r = skip()
    expect(r, 1, "RUN:", "nem követett fájlok", "config/redis/x-invalid/password", ".gitignore",
           "a PR-validálás lefut", problems=problems, label="skip, untracked")
    if "/as-" in (r.stdout or ""):
        problems.append("skip, untracked: the output gives a command")
    _ut_ignore(root)
    expect(skip(), 0, "SKIP:", problems=problems, label="skip, after .gitignore")
    return done(ctx, problems)


def _fr_old_formula_no_tree(ctx):
    """The round's tree is not there (a round made on another machine): without `fingerprint_version`, with the old formula
    (`.gitignore` is still code) → `fresh` and `skip` are `exit 1`, they name the old formula, with the validation
    command; with `fingerprint_version: 2` and a matching fingerprint → `exit 0`."""
    problems = []
    root = _fr_repo(ctx, doc_sync=False)
    _fr_commit(root, ".gitignore", "*.pyc\n", "gitignore")
    ff = _ff_module()
    results = root / FR_CYCLE / "test-report" / "validate" / "round-01" / "results.json"
    data = json.loads(results.read_text(encoding="utf-8"))
    data["commit"] = git(root, "rev-parse", "HEAD").stdout.strip()
    # the old formula: `.gitignore` is in the code too (differs from today's formula's fingerprint)
    data["code_fingerprint"] = "0" * 64
    data["code_tree"] = "1" * 40
    _fr_commit(root, results.relative_to(root).as_posix(), json.dumps(data), "régi results.json")
    skip = lambda: script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)  # noqa: E731
    expect(_fr(ctx, root), 1, "korábbi képletével", "/as-validate input: @specs/cycle-01-x",
           problems=problems, label="fresh, old formula")
    expect(skip(), 1, "RUN:", "korábbi képletével", problems=problems, label="skip, old formula")
    data["fingerprint_version"] = 2
    data["code_fingerprint"] = ff.rev_fingerprint("HEAD", root)
    _fr_commit(root, results.relative_to(root).as_posix(), json.dumps(data), "új results.json")
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="fresh, new formula, matches")
    return done(ctx, problems)


def _rt_untracked_warning(ctx):
    """Two non-stopping `⚠` lines of `run-tests.py`: at the round's start an untracked file that got into the validated code
    (`--add` / `.gitignore`), after the run a file the test wrote under `specs/`; `results.json`
    carries `fingerprint_version: 2`; the round's own folder does not appear."""
    cmd = "`python3 -c \"import pathlib; p=pathlib.Path('specs/cycle-26-x'); p.mkdir(parents=True, exist_ok=True); (p/'out.txt').write_text('x')\"`"
    row = f"| unit | gyors | — | {cmd} | — | — | — | lokális | validate |\n"
    conv = conventions().replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD + row + "\n")
    root = project(ctx, conv, cycle="cycle-01-x", files={"src/a.py": "A = 1\n"})
    (root / "config" / "x").mkdir(parents=True)
    (root / "config" / "x" / "password").write_text("p\n", encoding="utf-8")
    # the file BEFORE the run: `run-tests.py` takes a modification after its start − 0.05 s as „written by the run” —
    # a file written right before would fall into this window on a fast start (a flaky case), so it is older
    old = time.time() - 10
    os.utime(root / "config" / "x" / "password", (old, old))
    rd = "specs/cycle-01-x/test-report/validate/round-01"
    r = script(ctx, "run-tests.py", "conventions.md", "--table-source", "conventions", "--round-dir", rd, cwd=root)
    problems = []
    expect(r, 0, "VERDICT: PASS", "nem követett fájlok kerültek: config/x/password", "--add",
           "a munkafába írt", "specs/cycle-26-x/out.txt", problems=problems, label="the two lines")
    wrote = next((ln for ln in (r.stdout or "").splitlines() if "a munkafába írt" in ln), "")
    if "config/x/password" in wrote or "test-report" in wrote:
        problems.append(f"the line after the run also lists the file from before the run or the round's folder: {wrote}")
    try:
        data = json.loads((root / rd / "results.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if data.get("fingerprint_version") != 2:
        problems.append(f"a results.json fingerprint_version-je {data.get('fingerprint_version')!r}")
    return done(ctx, problems)


def _vg_untracked_not_revalidate(ctx):
    """The entry of `07` (`--stage start --folder validate`) on a `Kész` cycle: the `untracked`
    decision of `fresh` is not a reason to validate → `exit 1`, with the cycle end's task (`.gitignore`, `/as-merge-deploy-test`)."""
    root = _ut_repo(ctx)
    (root / FR_CYCLE / "spec.md").write_text("# Spec\n\n**Státusz:** Kész\n\n- [x] DoD-01 — kész\n", encoding="utf-8")
    _ut_commit(root, f"{FR_CYCLE}/tasks.md", "# Taskok\n\n**Státusz:** Kész\n\n- [x] T001 kész\n", "cycle-01: tasks")
    git(root, "add", "--", f"{FR_CYCLE}/spec.md")
    git(root, "commit", "-q", "-m", "cycle-01: spec")
    problems = []
    r = _vg_start(ctx, root)
    expect(r, 1, "nem újravalidálás kell", ".gitignore", "/as-merge-deploy-test", problems=problems,
           label="untracked, Kész")
    if "újra-validálása elfogadva" in (r.stdout or ""):
        problems.append("the untracked decision became a reason to validate")
    return done(ctx, problems)


def _rt_code_fingerprint(ctx):
    """`run-tests.py`: in `results.json` `code_fingerprint` (and `code_tree`), in the category item
    `formatum` (the `Formátum` cell of the run table); the `--append` pass
    appends on the same code (`exit 0`); after a new untracked file `exit 2`, in the error's line the
    file's name and the `.gitignore` suggestion."""
    row = "| unit | gyors | — | `python3 -c pass` | — | — | — | lokális | validate |\n"
    conv = conventions().replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD + row + "\n")
    root = project(ctx, conv, cycle="cycle-01-x", files={"src/a.py": "A = 1\n"})
    rd = "specs/cycle-01-x/test-report/validate/round-01"
    run = lambda *extra: script(ctx, "run-tests.py", "conventions.md", "--table-source", "conventions",  # noqa: E731
                                "--round-dir", rd, *extra, cwd=root)
    problems = []
    expect(run(), 0, "VERDICT: PASS", problems=problems, label="the first pass")
    try:
        data = json.loads((root / rd / "results.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if not re.fullmatch(r"[0-9a-f]{64}", str(data.get("code_fingerprint") or "")) or not data.get("code_tree"):
        problems.append(f"no code_fingerprint / code_tree in results.json: {sorted(data)}")
    fmts = [r.get("formatum") for r in data.get("results") or []]
    if not fmts or not all(isinstance(f, str) and f for f in fmts):
        problems.append(f"no `formatum` in the category item of results.json: {fmts}")
    expect(run("--append"), 0, problems=problems, label="--append on the same code")
    (root / "src" / "build.out").write_text("x\n", encoding="utf-8")
    expect(run("--append"), 2, "code_fingerprint", "src/build.out", ".gitignore",
           problems=problems, label="--append with a new untracked file")
    return done(ctx, problems)

def _rt_junit_glob(ctx):
    """`run-tests.py`: the `Result file` cell is a glob (`build/TEST-*.xml`) — EVERY fresh match goes into the
    category's subfolder (`<round>/unit/`) under its own name (not into a file named `TEST-*.xml`), and the
    count adds up from all of them (two classes: 2 + 1 cases → `passed: 3`); a second category's
    pattern with the same name (`build2/TEST-*.xml`) goes into its own subfolder, and does not read the first one's."""
    row = ("| unit | gyors | — | `python3 gen.py` | `build/TEST-*.xml` | junit | — | lokális | validate |\n"
           "| integration | gyors | — | `python3 gen2.py` | `build2/TEST-*.xml` | junit | — | lokális | validate |\n")
    conv = conventions().replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD + row + "\n")
    suite = ('<testsuite name="{n}" tests="{t}" failures="0" errors="0" skipped="0">'
             + '<testcase classname="{n}" name="a" time="0.01"/>' * 1 + '{more}</testsuite>')
    gen = ("from pathlib import Path\n"
           "Path('build').mkdir(exist_ok=True)\n"
           f"Path('build/TEST-A.xml').write_text({suite.format(n='A', t=2, more='<testcase classname="A" name="b" time="0.01"/>')!r})\n"
           f"Path('build/TEST-B.xml').write_text({suite.format(n='B', t=1, more='')!r})\n")
    gen2 = ("from pathlib import Path\n"
            "Path('build2').mkdir(exist_ok=True)\n"
            f"Path('build2/TEST-C.xml').write_text({suite.format(n='C', t=1, more='')!r})\n")
    root = project(ctx, conv, cycle="cycle-01-x", files={"src/a.py": "A = 1\n", "gen.py": gen, "gen2.py": gen2,
                                                          ".gitignore": "build/\nbuild2/\n"})
    rd = "specs/cycle-01-x/test-report/validate/round-01"
    problems = []
    expect(script(ctx, "run-tests.py", "conventions.md", "--table-source", "conventions",
                  "--round-dir", rd, cwd=root), 0, "VERDICT: PASS", problems=problems, label="glob")
    names = sorted(f.name for f in (root / rd / "unit").glob("TEST-*"))
    if names != ["TEST-A.xml", "TEST-B.xml"]:
        problems.append(f"the unit subfolder does not hold the two files under their own names: {names}")
    if sorted(f.name for f in (root / rd / "integration").glob("TEST-*")) != ["TEST-C.xml"]:
        problems.append("the integration subfolder holds more than its own file")
    if list((root / rd).glob("TEST-*")):
        problems.append("a result file also got into the round's root")
    try:
        entries = json.loads((root / rd / "results.json").read_text(encoding="utf-8"))["results"]
        entry, entry2 = entries[0], entries[1]
    except (OSError, ValueError, KeyError, IndexError):
        entry, entry2 = {}, {}
    if entry.get("passed") != 3:
        problems.append(f"the count is not the sum of the two files (3): {entry.get('passed')}")
    if entry2.get("passed") != 1:
        problems.append(f"the second category's count is not 1: {entry2.get('passed')}")
    if not str(entry.get("eredmeny", "")).endswith("unit/TEST-*.xml"):
        problems.append(f"eredmeny is not the pattern in the category's subfolder: {entry.get('eredmeny')}")
    if not str(entry2.get("eredmeny", "")).endswith("integration/TEST-C.xml"):
        problems.append(f"the second category's eredmeny is not its own subfolder: {entry2.get('eredmeny')}")
    return done(ctx, problems)

def _rt_failed_round(ctx):
    """A failed `results.json` of a validation round (`round-NN`) cannot be overwritten by a
    rerun: `exit 2`, with the new round's command; the new round's folder (`round-02`) runs;
    a non-`round-NN` folder (the run of `06`) can be overwritten."""
    row = "| unit | gyors | — | `python3 -c \"import sys; sys.exit(int(open('rc').read()))\"` | — | — | — | lokális | validate |\n"
    conv = conventions().replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD + row + "\n")
    root = project(ctx, conv, cycle="cycle-01-x", files={"src/a.py": "A = 1\n", "rc": "1"})
    base = "specs/cycle-01-x/test-report"
    run = lambda rd: script(ctx, "run-tests.py", "conventions.md", "--table-source", "conventions",  # noqa: E731
                            "--round-dir", rd, cwd=root)
    problems = []
    r = run(f"{base}/validate/round-01")
    if r.returncode == 0:
        problems.append("the failing command turned green")
    (root / "rc").write_text("0", encoding="utf-8")
    expect(run(f"{base}/validate/round-01"), 2, "round-log.py open", problems=problems, label="overwriting the failed round")
    expect(run(f"{base}/validate/round-02"), 0, "VERDICT: PASS", problems=problems, label="new round")
    (root / "rc").write_text("1", encoding="utf-8")
    run(f"{base}/implement")
    (root / "rc").write_text("0", encoding="utf-8")
    expect(run(f"{base}/implement"), 0, "VERDICT: PASS", problems=problems, label="the folder of 06")
    return done(ctx, problems)

def _ff_ignored_excluded_dir(ctx):
    """The code fingerprint (`framework_files.worktree_fingerprint`) computes even if one of the excluded
    folders (`test-runs/`) is gitignored and exists — the excluding pathspec of `git add` would stop there
    with an error, and the fingerprint would silently be missing."""
    root = project(ctx, conventions(), cycle="cycle-01-x", files={"src/a.py": "A = 1\n"})
    (root / ".gitignore").write_text("test-runs/\n", encoding="utf-8")
    git(root, "add", ".gitignore")
    git(root, "commit", "-q", "-m", "gitignore")
    (root / "test-runs" / "unit").mkdir(parents=True)
    (root / "test-runs" / "unit" / "x.log").write_text("x\n", encoding="utf-8")
    probe = ("import sys; sys.path.insert(0, sys.argv[1])\nimport framework_files\n"
             "print(framework_files.worktree_fingerprint(sys.argv[2], revs=('HEAD',))[0])\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS), str(root)], cwd=root, stdin_devnull=True, timeout=60)
    ok = re.fullmatch(r"[0-9a-f]{64}", r.stdout.strip() or "")
    return done(ctx, [] if ok else [f"no fingerprint: {r.stdout.strip()!r} — {(r.stderr or '').strip()[-200:]}"])


def _ff_gitignore_not_code(ctx):
    """`.gitignore` is not code: a new `.gitignore` line (in the root and in a subfolder) changes neither the worktree's
    nor the commit's fingerprint; a change of a source file does."""
    ff = _ff_module()
    root = project(ctx, conventions(), cycle="cycle-01-x", files={"src/a.py": "A = 1\n", ".gitignore": "*.pyc\n"})
    problems = []
    before = ff.worktree_fingerprint(root, revs=("HEAD",))[0]
    head = ff.rev_fingerprint("HEAD", root)
    (root / ".gitignore").write_text("*.pyc\ntmp-out/\n", encoding="utf-8")
    (root / "src" / ".gitignore").write_text("*.log\n", encoding="utf-8")
    if ff.worktree_fingerprint(root, revs=("HEAD",))[0] != before:
        problems.append("the worktree's fingerprint changed because of the .gitignore line")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "gitignore")
    if ff.rev_fingerprint("HEAD", root) != head:
        problems.append("the commit's fingerprint changed because of .gitignore")
    (root / "src" / "a.py").write_text("A = 2\n", encoding="utf-8")
    if ff.worktree_fingerprint(root, revs=("HEAD",))[0] == before:
        problems.append("the source file's change does not show in the fingerprint")
    return done(ctx, problems)


def _ff_ignored_untracked_dropped(ctx):
    """`tree_fingerprint`: a path in the round's tree, not in the round's commit and not in `HEAD`, now
    ignored, is left out (the test run's product + a `.gitignore` line → match); a tracked file in `HEAD`
    under an ignored pattern is not left out; after the green round `git rm` + `.gitignore` →
    difference (it was in the round's commit)."""
    ff = _ff_module()
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={"src/a.py": "A = 1\n", "config/redis/ok/password": "secret\n"})
    commit = git(root, "rev-parse", "HEAD").stdout.strip()
    for rel, text in (("config/redis/x-invalid/password", "1234567890123"), ("config/redis/x-invalid/username", "")):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    fp, tree = ff.worktree_fingerprint(root, revs=("HEAD",))
    problems = []
    if not tree:
        return done(ctx, ["the worktree has no tree"])
    bases = (commit, "HEAD")
    same = lambda: (ff.tree_fingerprint(tree, root, revs=("HEAD", commit), bases=bases)  # noqa: E731
                    == ff.tree_fingerprint("HEAD", root, revs=("HEAD", commit), bases=bases))
    if same():
        problems.append("matches even with the untracked, non-ignored product")
    (root / ".gitignore").write_text("config/redis/x-invalid/\n", encoding="utf-8")
    git(root, "add", ".gitignore")
    git(root, "commit", "-q", "-m", "gitignore")
    if not same():
        problems.append("does not match even after the .gitignore line (the product was not left out)")
    # a tracked file in HEAD under an ignored pattern stays code
    (root / ".gitignore").write_text("config/redis/x-invalid/\nconfig/redis/ok/\n", encoding="utf-8")
    entries = ff.tree_entries("HEAD", root, revs=("HEAD",), bases=("HEAD",)) or {}
    if "config/redis/ok/password" not in entries:
        problems.append("the tracked, now ignored file was left out of the code")
    # a tracked file deleted and gitignored after the green round does not hide
    git(root, "rm", "-q", "--cached", "config/redis/ok/password")
    git(root, "add", ".gitignore")
    git(root, "commit", "-q", "-m", "rm + gitignore")
    if same():
        problems.append("the tracked file deleted and gitignored after the green round hid")
    return done(ctx, problems)


def _ff_racy_index(ctx):
    """The temporary index keeps the real index's modification time: the new content of a same-size file
    modified at the same time as the index write goes into the tree (the „racy git” case, forced by making
    the real index's and the file's modification time equal; the effect of `ctime` is switched off by
    `core.trustctime=false` and `core.checkStat=minimal`)."""
    ff = _ff_module()
    root = project(ctx, conventions(), cycle="cycle-01-x", files={"src/a.py": "x=1\n"})
    git(root, "config", "core.trustctime", "false")
    git(root, "config", "core.checkStat", "minimal")
    f = root / "src" / "a.py"
    index = root / ".git" / "index"
    past = (int(f.stat().st_mtime) - 30) * 10**9
    os.utime(f, ns=(past, past))
    git(root, "add", "-A")
    f.write_text("x=2\n", encoding="utf-8")
    os.utime(f, ns=(past, past))
    os.utime(index, ns=(past, past))
    tree = ff.worktree_tree(root)
    blob = git(root, "rev-parse", f"{tree}:src/a.py").stdout.strip() if tree else ""
    want = subprocess.run(["git", "hash-object", "--stdin"], input="x=2\n", capture_output=True,
                          text=True).stdout.strip()
    return done(ctx, [] if blob == want else [f"the tree holds the old content (blob {blob[:7]}, expected {want[:7]})"])



def _vg_start(ctx, root):
    return script(ctx, "validate-gate-check.py", FR_CYCLE, "--stage", "start", "--folder", "validate",
                  "--conventions", "conventions.md", cwd=root)


def _vg_revalidate(ctx):
    """The entry of `07` on a validated (`Kész`) cycle: after the sync (the main branch brought in, the round's
    commit not on the branch) `exit 0`; with a green `fresh` `exit 1` (no reason); with a main branch not brought
    in `exit 1` with the sync command; with an unreachable `origin` `exit 1` with the reason of the fetch
    error (no silent acceptance)."""
    def repo():
        if (ctx.workdir / "proj").exists():
            shutil.rmtree(ctx.workdir / "proj")
        root = _fr_repo(ctx)
        (root / FR_CYCLE / "spec.md").write_text("# Spec\n\n**Státusz:** Kész\n\n- [x] DoD-01 — kész\n",
                                                 encoding="utf-8")
        _fr_commit(root, f"{FR_CYCLE}/tasks.md", "# Taskok\n\n**Státusz:** Kész\n\n- [x] T001 kész\n",
                   "cycle-01: tasks")
        return root
    problems = []
    root = repo()
    expect(_vg_start(ctx, root), 1, "nincs ok az újra-validálásra", problems=problems, label="Kész, fresh green")
    _fr_commit(root, "src/m.py", "M = 1\n", "más ciklus", branch="main")
    git(root, "switch", "-q", "feature/cycle-01-x")
    expect(_vg_start(ctx, root), 1, "/as-synchronize input: @specs/cycle-01-x", problems=problems,
           label="Kész, not brought in")
    git(root, "rebase", "-q", "main")
    expect(_vg_start(ctx, root), 0, "újra-validálása elfogadva", problems=problems, label="Kész, after the sync")
    root = repo()
    git(root, "remote", "add", "origin", str(ctx.workdir / "nincs-ilyen.git"))
    expect(_vg_start(ctx, root), 1, "git fetch origin main", problems=problems, label="Kész, unreachable origin")
    return done(ctx, problems)


def _vg_no_fingerprint(ctx):
    """The entry of `07` (`--stage start --folder validate`): with a last green full round without a fingerprint
    a non-stopping line (`exit 0`); for a round with a fingerprint and with `--folder dev-test`
    no line; with a `Kész` `tasks.md` and a `dirty: true` round without a fingerprint exactly one line."""
    word = "ujjlenyomat nélkül készült"
    tasks = "# Taskok\n\n**Státusz:** {}\n\n- [x] T001 kész\n"
    spec = "# Spec\n\n**Státusz:** Kész\n\n- [x] DoD-01 — kész\n"
    problems = []
    root = _fr_repo(ctx)
    (root / FR_CYCLE / "spec.md").write_text(spec, encoding="utf-8")
    _fr_commit(root, f"{FR_CYCLE}/tasks.md", tasks.format("Validálásra kész"), "cycle-01: tasks")
    r = _vg_start(ctx, root)
    expect(r, 0, word, "számol ujjlenyomatot", problems=problems, label="round without fingerprint")
    r = script(ctx, "validate-gate-check.py", FR_CYCLE, "--stage", "start", "--folder", "dev-test",
               "--conventions", "conventions.md", cwd=root)
    if word in (r.stdout or ""):
        problems.append("--folder dev-test: a sor megjelent")
    results = root / FR_CYCLE / "test-report" / "validate" / "round-01" / "results.json"
    data = json.loads(results.read_text(encoding="utf-8"))
    data["dirty"] = True
    _fr_commit(root, results.relative_to(root).as_posix(), json.dumps(data), "dirty kör")
    _fr_commit(root, f"{FR_CYCLE}/tasks.md", tasks.format("Kész"), "cycle-01: tasks kész")
    r = _vg_start(ctx, root)
    expect(r, 0, "újra-validálása elfogadva", word, problems=problems, label="Kész, without fingerprint")
    if (r.stdout or "").count(word) != 1:
        problems.append(f"Kész, without fingerprint: the line appears {(r.stdout or '').count(word)}×, not once")
    shutil.rmtree(root)
    root = _fl_repo(ctx)
    (root / FR_CYCLE / "spec.md").write_text(spec, encoding="utf-8")
    _fr_commit(root, f"{FR_CYCLE}/tasks.md", tasks.format("Validálásra kész"), "cycle-01: tasks")
    r = _vg_start(ctx, root)
    if word in (r.stdout or ""):
        problems.append("round with fingerprint: the line appeared")
    return done(ctx, problems)


def _pcl_sync_validated(ctx):
    """The sync's handoff for a validated cycle (a green full round in `validate/`): in the full flow
    `/as-validate`, in quick-flow `/as-validate-quick-flow` — not `/as-analyze`."""
    problems = []
    for quick, want in ((False, "/as-validate input: @specs/cycle-01-x"),
                        (True, "/as-validate-quick-flow input: @specs/cycle-01-x")):
        if (ctx.workdir / "proj").exists():
            shutil.rmtree(ctx.workdir / "proj")
        root = _fr_repo(ctx, quick=quick)
        if quick:
            (root / FR_CYCLE / "spec-plan.md").write_text("# Spec\n\n**Státusz:** Kész\n", encoding="utf-8")
        else:
            (root / FR_CYCLE / "analyze").mkdir(exist_ok=True)
            (root / FR_CYCLE / "analyze" / "analyze-report.md").write_text("# Analízis\n\n**Státusz:** PASS\n",
                                                                          encoding="utf-8")
        r = script(ctx, "phase-close.py", "--phase", "synchronize-cycle", "--result", "pass",
                   "--cycle", FR_CYCLE, cwd=root)
        label = "quick-flow" if quick else "teljes flow"
        expect(r, 0, want, problems=problems, label=label)
        if "/as-analyze" in (r.stdout or "") or "/as-quick-flow input" in (r.stdout or ""):
            problems.append(f"{label}: the validated cycle went to reanalysis / to the start of quick-flow")
    return done(ctx, problems)


# ── the dev test is only a test against the installed instance ───────────────

DT_READY = ("**Deploy állapota:** `ready`\n**Build és deploy parancs:** `./deploy.sh {version}`\n"
            "**Health-check:** `curl -fsS https://dev01.example/health`\n**Visszaállító parancs:** `./rollback.sh`\n"
            "**package-smoke:** none — a teszt-projekt nem épít csomagot\n")
DT_HEAD = ("| Kategória | Típus | Előfeltétel | Parancs | Eredmény | Formátum | Takarítás | Környezet | Fázis |\n"
           "|---|---|---|---|---|---|---|---|---|\n")
DT_ENVS = {"hu-lokalis": "lokális", "en-local": "local", "ures": "", "vegyes": "lokális + remote"}


def _dt_row(kat, env, phase="dev-test"):
    return f"| {kat} | nehéz | — | `python3 -c pass` | — | junit | — | {env} | {phase} |\n"


def _dt_conv(table):
    conv = conventions(dev="ready").replace("**Deploy állapota:** `ready`\n", DT_READY)
    return conv.replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD + table + "\n")


def _dt_plan_gate(ctx):
    """The plan's gate: the local `dev-test` row (`lokális`, `local`, empty, `lokális + remote`) is `Must fix`
    (`PH3`); the `remote` row and a non-`dev-test` local row pass."""
    plan = "## {machine_run_table}\n\n" + DT_HEAD.replace("{", "{{").replace("}", "}}")
    cases = []
    for env in list(DT_ENVS.values()) + ["remote (dev01)"]:
        cases.append({"check": "devtest_env", "secs": ["machine_run_table"], "plan": plan + _dt_row("e2e", env)})
    cases.append({"check": "devtest_env", "secs": ["machine_run_table"],
                  "plan": plan + _dt_row("unit", "lokális", "implement, validate")})
    r, out = _ag_probe(ctx, cases)
    problems = []
    if out is None:
        problems.append(f"the probe did not run: {(r.stdout + r.stderr)[-300:]}")
        return done(ctx, problems)
    for (name, _env), got in zip(DT_ENVS.items(), out):
        if ["PH3", "03b"] not in got:
            problems.append(f"{name}: the local dev-test row is not Must fix ({got})")
    if out[4] or out[5]:
        problems.append(f"the remote / the non-dev-test row fails too: {out[4]} / {out[5]}")
    return done(ctx, problems)


def _dt_lint(ctx):
    """`run-tests.py --lint`: the local `dev-test` row is `exit 1` (`Környezet`), the `remote` row green."""
    problems = []
    for name, env in list(DT_ENVS.items()) + [("remote", "remote (dev01)")]:
        if (ctx.workdir / "proj").exists():
            shutil.rmtree(ctx.workdir / "proj")
        root = project(ctx, _dt_conv(_dt_row("e2e", env)), vcs=False)
        r = script(ctx, "run-tests.py", "conventions.md", "--table-source", "conventions", "--lint", cwd=root)
        if name == "remote":
            expect(r, 0, "VERDICT: PASS", problems=problems, label="remote")
        else:
            expect(r, 1, "telepített példány", "Környezet", problems=problems, label=name)
    return done(ctx, problems)


def _dt_phase(ctx):
    """`run-tests.py --phase dev-test`: a local category of the project table is `exit 3` before the run, with
    its own marker line (not the cell error's text); the `remote` category does not stop on it."""
    problems = []
    table = _dt_row("e2e-local", "lokális", "—") + _dt_row("e2e-remote", "remote (dev01)", "—")
    root = project(ctx, _dt_conv(table), vcs=False)
    r = script(ctx, "run-tests.py", "--table-source", "conventions", "--phase", "dev-test", "--only", "e2e-local",
               "--round-dir", "out", "--dry-run", cwd=root)
    expect(r, 3, "DEV-TESZT: LOKÁLIS KATEGÓRIA", "e2e-local", "telepített példány", problems=problems,
           label="local category")
    if "cella" in (r.stdout + r.stderr).split("Ez nem cellahiba")[0]:
        problems.append("the local category got the cell error's text")
    r = script(ctx, "run-tests.py", "--table-source", "conventions", "--phase", "dev-test", "--only", "e2e-remote",
               "--round-dir", "out", "--dry-run", cwd=root)
    expect(r, 0, "e2e-remote", problems=problems, label="remote category")
    return done(ctx, problems)


# ── the dev test's report (`dev-test-report.md`) ─────────────────────────────

DTR_DIR = "specs/cycle-01-x/test-report/dev-test"


def _dtr_project(ctx, code=1, out="4 passed, 1 failed"):
    """`ready` deploy, in the project table a remote `dev-test` row that runs `t.py` (its
    output is the count, its exit code the failure); the rollback command is a green script."""
    table = "| e2e-remote | nehéz | — | `python3 t.py` | — | text | — | remote (dev01) | dev-test |\n"
    root = project(ctx, _dt_conv(table), vcs=False, cycle="cycle-01-x")
    _dtr_tests(root, code, out)
    (root / "rollback.sh").write_text("#!/bin/sh\necho visszaallitva\n", encoding="utf-8")
    (root / "rollback.sh").chmod(0o755)
    return root


def _dtr_tests(root, code, out):
    (root / "t.py").write_text(f"print({out!r})\nraise SystemExit({code})\n", encoding="utf-8")


def _dtr_run(ctx, root, *extra):
    return script(ctx, "run-tests.py", "--table-source", "conventions", "--conventions", "conventions.md",
                  "--phase", "dev-test", "--round-dir", DTR_DIR, *extra, cwd=root)


def _dtr_attempt(ctx, root):
    return script(ctx, "run-tests.py", "--conventions", "conventions.md", "--dev-test-attempt", DTR_DIR, cwd=root)


def _dtr_text(root):
    path = root / DTR_DIR / "dev-test-report.md"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def _dtr_blocks(text):
    return re.split(r"(?m)^(?=## Kísérlet )", text)[1:]


# ── the dev deploy in the validation (`run-tests.py --dev-deploy`) ───────────

DD_ROUND = "specs/cycle-01-x/test-report/validate/round-01"
DD_PLAN = ("# Terv\n\n## Környezeti koordináták\n\n### Telepítés\n\n**Telepítést érint:** {affected}\n"
           "**Telepítés kipróbálása a validálásban:** {trial}\n\n"
           "## Gépi futtatási tábla\n\n" + "| Kategória | Típus | Előfeltétel | Parancs | Eredmény | Formátum | Takarítás "
           "| Környezet | Fázis |\n|---|---|---|---|---|---|---|---|---|\n"
           "| unit | gyors | — | `python3 -c pass` | — | text | — | lokális | validate |\n")
DD_READY = ("**Deploy állapota:** `ready`\n**Build és deploy parancs:** `./deploy.sh {version}`\n"
            "**Health-check:** `./health.sh`\n**Rollout-időkorlát:** 1s\n**Visszaállító parancs:** `./rollback.sh`\n"
            "**Hiba-diagnosztika:** `./diag.sh`\n**package-smoke:** none — a teszt-projekt nem épít csomagot\n")


def _dd_project(ctx, deploy=0, health=0, tests=0, devval="`yes`", route="`all`", pr="no", affected="igen — új kulcs",
                last=True, precheck=None, vcs=False, dev="ready", trial="igen — a validálás kipróbálja"):
    """A full-flow cycle (`plan.md` with the `Telepítést érint` field), `ready` deploy with stub
    commands (the deploy writes the received version into `deployed.txt`), with a remote `dev-test` row
    of the project table (`t.py`), `VERSION` `1.2.3`, and — if `last` — the trace of an earlier successful deploy."""
    conv = conventions(dev=dev, devval=devval, route=route, pr=pr)
    ready = DD_READY + (f"**Előfeltétel-ellenőrzés:** `{precheck}`\n" if precheck else "")
    conv = conv.replace("**Deploy állapota:** `ready`\n", ready) if dev == "ready" else conv
    conv = conv.replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD
                        + "| e2e-remote | nehéz | — | `python3 t.py` | — | text | — | remote (dev01) | dev-test |\n\n")
    files = {"specs/cycle-01-x/plan.md": DD_PLAN.format(affected=affected, trial=trial), "VERSION": "1.2.3\n",
             "deploy.sh": f"#!/bin/sh\necho \"$1\" > deployed.txt\nexit {deploy}\n",
             "health.sh": f"#!/bin/sh\nexit {health}\n", "rollback.sh": "#!/bin/sh\necho visszaallitva\n",
             "diag.sh": "#!/bin/sh\necho diag > \"$AS_DIAG_DIR/deploy-snapshot.md\"\n",
             "t.py": f"print({('3 passed' if tests == 0 else '2 passed, 1 failed')!r})\nraise SystemExit({tests})\n"}
    if last:
        files[".alespec-env/deploy.env"] = "DEPLOY_LAST_SUCCESS=2026-10-01 1.2.2\n"
    root = project(ctx, conv, vcs=vcs, cycle="cycle-01-x", files=files)
    for name in ("deploy.sh", "health.sh", "rollback.sh", "diag.sh"):
        (root / name).chmod(0o755)
    return root


def _dd_run(ctx, root, round_dir=DD_ROUND, *extra):
    return script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--conventions", "conventions.md",
                  "--round-dir", round_dir, "--dev-deploy", *extra, cwd=root)


def _dd_entry(root, round_dir=DD_ROUND):
    try:
        res = json.loads((root / round_dir / "results.json").read_text(encoding="utf-8")).get("results", [])
    except (OSError, ValueError):
        return None
    return next((e for e in res if e.get("kategoria") == "dev-deploy"), None)


def _dd_pass(ctx):
    """The green dev deploy: `--dry-run` writes the decision (`DEV-DEPLOY: igen`, without a deploy); the step is
    `exit 0`, the deploy runs with the cycle tag (`1.2.3-cycle-01-…`), the `dev-test` row runs after the
    install, in the `round-01/dev-deploy/` folder the report and the logs, the `dev-deploy` row of `results.json`
    is `PASS`; `DEPLOY_LAST_SUCCESS` unchanged, no rollback."""
    problems = []
    root = _dd_project(ctx)
    r = _dd_run(ctx, root, DD_ROUND, "--dry-run")
    expect(r, 0, "DEV-DEPLOY: igen", "1.2.3-cycle-01-", problems=problems, label="--dry-run")
    if (root / "deployed.txt").exists():
        problems.append("--dry-run: a deploy lefutott")
    r = _dd_run(ctx, root)
    expect(r, 0, "dev-deploy", "PASS", "VERDICT: PASS", problems=problems, label="green")
    out = root / DD_ROUND / "dev-deploy"
    for name in ("dev-deploy.md", "deploy.log", "health.log", "dev-test.log", "results.json"):
        if not (out / name).is_file():
            problems.append(f"green: missing: dev-deploy/{name}")
    if not (root / "deployed.txt").is_file() or not (root / "deployed.txt").read_text().startswith("1.2.3-cycle-01-"):
        problems.append("green: the deploy did not run with the cycle tag")
    e = _dd_entry(root)
    if not e or e.get("status") != "PASS" or e.get("passed") != 3:
        problems.append(f"green: the dev-deploy row of results.json: {e}")
    if (root / ".alespec-env" / "deploy.env").read_text() != "DEPLOY_LAST_SUCCESS=2026-10-01 1.2.2\n":
        problems.append("green: DEPLOY_LAST_SUCCESS changed")
    if (out / "rollback.log").exists():
        problems.append("green: a rollback ran")
    return done(ctx, problems)


def _dd_skip_reasons(ctx):
    """The stated omissions (`exit 0`, `results.json` `NOT_RUN` with a reason, without a deploy): the cycle does not
    affect the install; `undecided` (with the command to fill it in); `no — <reason>`; a `no-pr` route in a
    project with PRs; a non-`ready` deploy."""
    problems = []
    variants = [(dict(affected="nem — csak kód"), "nem érinti a telepítést"),
                (dict(devval="`undecided`", route="—"), "/as-project-setup deploy"),
                (dict(devval="`no — kézzel teszteljük`", route="—"), "kézzel teszteljük"),
                (dict(route="`no-pr`", pr="yes"), "PR submission: yes"),
                (dict(dev="needed"), "Deploy állapota")]
    for i, (kw, needle) in enumerate(variants):
        root = _dd_project(ctx, **kw)
        r = _dd_run(ctx, root)
        expect(r, 0, needle, "VERDICT: PASS", problems=problems, label=f"omission {i}: {needle}")
        e = _dd_entry(root)
        if not e or e.get("status") != "NOT_RUN" or not e.get("kimaradas"):
            problems.append(f"omission {i}: the row of results.json: {e}")
        if (root / "deployed.txt").exists():
            problems.append(f"omission {i}: the deploy ran")
        shutil.rmtree(root)
    return done(ctx, problems)


def _dd_fail_diag(ctx):
    """The failed dev test on the installed instance: `exit 1`, the `dev-deploy` row of `results.json` is `FAIL` with the
    failed count, the diagnostics ran (`dev-deploy/diagnostics.log`, `deploy-snapshot.md`
    into `AS_DIAG_DIR`), no rollback (that belongs to the loop's stop); a failed health check is `exit 1` too."""
    problems = []
    root = _dd_project(ctx, tests=1)
    r = _dd_run(ctx, root)
    expect(r, 1, "VERDICT: FAIL", "a dev-teszt bukott", problems=problems, label="bukott dev-teszt")
    out = root / DD_ROUND / "dev-deploy"
    e = _dd_entry(root)
    if not e or e.get("status") != "FAIL" or e.get("failed") != 1:
        problems.append(f"bukott dev-teszt: a results.json sora: {e}")
    if not (out / "diagnostics.log").is_file() or not (out / "deploy-snapshot.md").is_file():
        problems.append("failed dev test: the diagnostics did not run")
    if (out / "rollback.log").exists():
        problems.append("failed dev test: the rollback ran before the loop")
    shutil.rmtree(root)
    root = _dd_project(ctx, health=1)
    r = _dd_run(ctx, root)
    expect(r, 1, "health-check", problems=problems, label="bukott health-check")
    return done(ctx, problems)


def _dd_env_error(ctx):
    """Environment error (`exit 4`, `ENV`, not a fix item): the failed precondition check (without a
    deploy); the failed deploy of the deploy chain's first run (without `DEPLOY_LAST_SUCCESS`)."""
    problems = []
    root = _dd_project(ctx, precheck="false")
    r = _dd_run(ctx, root)
    expect(r, 4, "VERDICT: ENV", "előfeltétel-ellenőrzés", problems=problems, label="precondition")
    if (root / "deployed.txt").exists():
        problems.append("precondition: the deploy ran")
    shutil.rmtree(root)
    root = _dd_project(ctx, deploy=1, last=False)
    r = _dd_run(ctx, root)
    expect(r, 4, "VERDICT: ENV", "első futása", problems=problems, label="the chain's first run")
    e = _dd_entry(root)
    if not e or e.get("status") != "ENV":
        problems.append(f"the chain's first run: the row of results.json: {e}")
    shutil.rmtree(root)
    root = _dd_project(ctx, deploy=1)
    expect(_dd_run(ctx, root), 1, "a deploy bukott", problems=problems, label="failed deploy, not the first run")
    return done(ctx, problems)


def _dd_rollback_on_stop(ctx):
    """The rollback at the loop's stop: `--deploy-failure` called on the round folder (`test-report/validate`)
    writes the diagnostics and `rollback.log` into the `dev-deploy/` folder of the last installing round,
    the `Visszaállítás` line into `dev-deploy.md`, `exit 0` (without an attempt
    block); if the validation did not install, `exit 0` and „nincs mit visszaállítani”."""
    problems = []
    root = _dd_project(ctx, tests=1)
    _dd_run(ctx, root)
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-failure",
               "specs/cycle-01-x/test-report/validate", cwd=root)
    expect(r, 0, "rollback.log", problems=problems, label="stop after the failed round")
    out = root / DD_ROUND / "dev-deploy"
    if not (out / "rollback.log").is_file() or "### Visszaállítás" not in (out / "dev-deploy.md").read_text():
        problems.append("stop: no rollback.log or Visszaállítás line")
    shutil.rmtree(root)
    root = _dd_project(ctx, devval="`no — kézzel`", route="—")
    _dd_run(ctx, root)
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-failure",
               "specs/cycle-01-x/test-report/validate", cwd=root)
    expect(r, 0, "nincs mit visszaállítani", problems=problems, label="without an install")
    return done(ctx, problems)


def _dd_pr_validate_skip(ctx):
    """The PR round (`pr-validate`) does not install on the dev environment: `exit 0`, with the omission's reason, even with
    the `all` route; no deploy runs."""
    problems = []
    root = _dd_project(ctx, pr="yes")
    r = _dd_run(ctx, root, "specs/cycle-01-x/test-report/pr-validate/round-01")
    expect(r, 0, "PR köre nem telepít", problems=problems, label="pr-validate")
    if (root / "deployed.txt").exists():
        problems.append("pr-validate: a deploy lefutott")
    return done(ctx, problems)


def _rt_quick_flow_deploy_conditions(ctx):
    """Recognizing the quick-flow cycle from the condition table (`run-tests.py --deploy-affected`): the diff falls on a
    `files` pattern → `IGEN` (`exit 0`), even without a `config` row; only code changes → `NEM`; for a table
    without a `files` row `NEM`, with the table's name; the dev deploy in the quick-flow cycle runs with the project table's
    `dev-test` row (`exit 0`, `dev-deploy` `PASS`)."""
    problems = []
    cyc = "specs/cycle-01_quick-flow_x"
    root = _dd_project(ctx, vcs=True)
    shutil.rmtree(root / "specs" / "cycle-01-x")
    (root / cyc).mkdir(parents=True)
    (root / cyc / "spec-plan.md").write_text("# Spec-terv\n\nx\n", encoding="utf-8")
    conv = root / "conventions.md"
    conv.write_text(conv.read_text().replace("| `config` | `deploy-source` | telepítéskor beadott paraméter |\n", ""),
                    encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "alap")
    git(root, "switch", "-q", "-c", "feature/cycle-01_quick-flow_x")
    (root / "src").mkdir()
    (root / "src" / "a.py").write_text("A = 1\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "kód")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-affected", cyc, cwd=root)
    expect(r, 1, "DEPLOY-AFFECTED: no", "DEPLOY-TRIAL: no", problems=problems, label="only code")
    (root / "deploy").mkdir()
    (root / "deploy" / "values.yaml").write_text("a: 1\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "telepítő")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-affected", cyc, cwd=root)
    expect(r, 0, "DEPLOY-AFFECTED: yes", "DEPLOY-TRIAL: yes", "deploy/values.yaml", problems=problems,
           label="files match, without a config row")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--round-dir", f"{cyc}/test-report/validate/round-01",
               "--dev-deploy", cwd=root)
    expect(r, 0, "VERDICT: PASS", problems=problems, label="dev deploy a quick-flow ciklusban")
    e = _dd_entry(root, f"{cyc}/test-report/validate/round-01")
    if not e or e.get("status") != "PASS" or e.get("passed") != 3:
        problems.append(f"quick-flow dev deploy: a results.json sora: {e}")
    conv.write_text(conv.read_text().replace(COND_FILES_ROW, "| `config` | `env` | x |\n"), encoding="utf-8")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-affected", cyc, cwd=root)
    expect(r, 1, "DEPLOY-AFFECTED: no", "Telepítést érintő változások", "nincs `files` sor", problems=problems,
           label="without a files row")
    return done(ctx, problems)


# ── the decision on trying out the install (`Telepítés kipróbálása a validálásban`) ──

TRIAL_NO = "nem — csak egy kulcs neve változik, a ciklusvég deployja elég"
SANDBOX_HOOK_CALLS = "#!/bin/sh\necho \"$1\" >> sandbox-calls.txt\nexit 0\n"


def _trial_sandbox_project(ctx, trial):
    """A full-flow cycle affecting the install, a `ready` trial target (`sandbox` mode) with a filled hook
    that writes its calls into `sandbox-calls.txt`."""
    root = _dd_project(ctx, trial=trial, devval="`no — kézzel`", route="—")
    conv = root / "conventions.md"
    conv.write_text(conv.read_text().replace("**Próba-telepítés állapota:** `not-needed — nincs`\n"
                                             "**Próba-telepítés módja:** —\n",
                                             "**Próba-telepítés állapota:** `ready`\n"
                                             "**Próba-telepítés módja:** `sandbox`\n"), encoding="utf-8")
    hook = root / ".alespec-hooks" / "sandbox.sh"
    hook.parent.mkdir(parents=True, exist_ok=True)
    hook.write_text(SANDBOX_HOOK_CALLS, encoding="utf-8")
    hook.chmod(0o755)
    return root


def _sb_entry(root, round_dir=DD_ROUND):
    try:
        res = json.loads((root / round_dir / "results.json").read_text(encoding="utf-8")).get("results", [])
    except (OSError, ValueError):
        return None
    return next((e for e in res if e.get("kategoria") == "sandbox"), None)


def _sb_run(ctx, root, round_dir=DD_ROUND, env=None):
    return script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--sandbox", "--round-dir", round_dir,
                  "--conventions", "conventions.md", "--repo", ".", cwd=root, env=env)


def _rt_trial_no_sandbox(ctx):
    """`Telepítést érint: igen` + `Telepítés kipróbálása a validálásban: nem — …`: `--sandbox` is `exit 0`,
    the hook does not run, the output and the `NOT_RUN` row of `results.json` name the plan's decision; with `igen` the
    hook runs (`down`, `up`, `smoke`)."""
    problems = []
    root = _trial_sandbox_project(ctx, TRIAL_NO)
    r = _sb_run(ctx, root)
    expect(r, 0, "a terv döntése", "Telepítés kipróbálása a validálásban", problems=problems, label="nem")
    e = _sb_entry(root)
    if not e or e.get("status") != "NOT_RUN" or "a terv döntése" not in (e.get("kimaradas") or ""):
        problems.append(f"nem: the row of results.json: {e}")
    if (root / "sandbox-calls.txt").exists():
        problems.append("nem: the hook ran")
    shutil.rmtree(root)
    root = _trial_sandbox_project(ctx, "igen — kipróbáljuk")
    r = _sb_run(ctx, root)
    expect(r, 0, problems=problems, label="igen")
    calls = (root / "sandbox-calls.txt").read_text().split() if (root / "sandbox-calls.txt").exists() else []
    if calls[:3] != ["down", "up", "smoke"]:
        problems.append(f"igen: the hook's calls: {calls}")
    return done(ctx, problems)


def _rt_trial_ci_runs_sandbox(ctx):
    """The PR round: trial-installs even with a `nem` decision — in the `pr-validate` folder and with `AS_CI_RUN=1`
    the hook runs."""
    problems = []
    for label, rd, env in (("pr-validate", "specs/cycle-01-x/test-report/pr-validate/round-01", None),
                           ("AS_CI_RUN", DD_ROUND, {"AS_CI_RUN": "1"})):
        root = _trial_sandbox_project(ctx, TRIAL_NO)
        r = _sb_run(ctx, root, rd, env)
        expect(r, 0, problems=problems, label=label)
        if not (root / "sandbox-calls.txt").exists():
            problems.append(f"{label}: the PR round did not trial-install — {(r.stdout or '')[-300:]}")
        shutil.rmtree(root)
    return done(ctx, problems)


def _rt_trial_no_dev_deploy(ctx):
    """`nem` decision → `--dev-deploy --dry-run` is `DEV-DEPLOY: skip` with the plan's decision; the step is `exit 0`,
    `NOT_RUN` with the omission's reason, no deploy runs."""
    problems = []
    root = _dd_project(ctx, trial=TRIAL_NO)
    r = _dd_run(ctx, root, DD_ROUND, "--dry-run")
    expect(r, 0, "a terv döntése", problems=problems, label="--dry-run")
    r = _dd_run(ctx, root)
    expect(r, 0, "a terv döntése", problems=problems, label="the step")
    e = _dd_entry(root)
    if not e or e.get("status") != "NOT_RUN" or "a terv döntése" not in (e.get("kimaradas") or ""):
        problems.append(f"the row of results.json: {e}")
    if (root / "deployed.txt").exists():
        problems.append("a deploy lefutott")
    return done(ctx, problems)


PS_ROW = "| package-smoke | nehéz | — | `touch smoke-ran.txt` | — | text | — | lokális | validate |\n"


def _ps_project(ctx, affected, trial):
    root = _dd_project(ctx, affected=affected, trial=trial, devval="`no — kézzel`", route="—")
    conv = root / "conventions.md"
    conv.write_text(conv.read_text().replace("**package-smoke:** none — a teszt-projekt nem épít csomagot\n", ""),
                    encoding="utf-8")
    return root


def _rt_trial_no_package_smoke(ctx):
    """`nem` decision → the table run does not start the `package-smoke` row: `NOT_RUN`, `kimaradas` names the plan's
    decision, the command does not run; `--lint` gives no PS1 (even without the row). In a cycle not
    affecting the install (`Telepítést érint: nem`) the project-level PS1 is unchanged: without the row `--lint` PS1."""
    problems = []
    root = _ps_project(ctx, "igen — új kulcs", TRIAL_NO)
    plan = root / "specs" / "cycle-01-x" / "plan.md"
    plan.write_text(plan.read_text() + PS_ROW, encoding="utf-8")
    r = script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--conventions", "conventions.md", "--round-dir",
               DD_ROUND, "--phase", "validate", cwd=root)
    expect(r, 0, "package-smoke", "a terv döntése", problems=problems, label="the table run")
    try:
        res = json.loads((root / DD_ROUND / "results.json").read_text(encoding="utf-8")).get("results", [])
    except (OSError, ValueError):
        res = []
    e = next((x for x in res if x.get("kategoria") == "package-smoke"), None)
    if not e or e.get("status") != "NOT_RUN" or "a terv döntése" not in (e.get("kimaradas") or ""):
        problems.append(f"the package-smoke row: {e}")
    if (root / "smoke-ran.txt").exists():
        problems.append("a package-smoke parancsa lefutott")
    plan.write_text(plan.read_text().replace(PS_ROW, ""), encoding="utf-8")
    r = script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--conventions", "conventions.md", "--lint", cwd=root)
    if "PS1" in (r.stdout or "") + (r.stderr or ""):
        problems.append(f"nem decision: --lint gives PS1 — {(r.stdout or '')[-300:]}")
    shutil.rmtree(root)
    root = _ps_project(ctx, "nem — csak kód", "igen — x")
    r = script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--conventions", "conventions.md", "--lint", cwd=root)
    if "PS1" not in (r.stdout or "") + (r.stderr or ""):
        problems.append(f"cycle not affected: --lint gives no PS1 — {(r.stdout or '')[-300:]}")
    return done(ctx, problems)


def _rt_deploy_affected_two_lines(ctx):
    """`--deploy-affected` on a full-flow cycle: two lines (`DEPLOY-AFFECTED`, `DEPLOY-TRIAL`), the exit code is the
    decision's — `igen` + `nem` decision → `yes` / `no`, `exit 1`; with an `igen` decision `exit 0`."""
    problems = []
    root = _dd_project(ctx, trial=TRIAL_NO)
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-affected", "specs/cycle-01-x", cwd=root)
    expect(r, 1, "DEPLOY-AFFECTED: yes", "DEPLOY-TRIAL: no — a terv döntése", problems=problems, label="nem decision")
    shutil.rmtree(root)
    root = _dd_project(ctx)
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-affected", "specs/cycle-01-x", cwd=root)
    expect(r, 0, "DEPLOY-AFFECTED: yes", "DEPLOY-TRIAL: yes", problems=problems, label="igen decision")
    return done(ctx, problems)


def _rt_quick_flow_missing_field_yes(ctx):
    """Quick-flow: with a diff affecting the install, without the field in `spec-plan.md` `DEPLOY-TRIAL: yes`
    (`exit 0`); with the `nem — …` field `DEPLOY-TRIAL: no` (`exit 1`)."""
    problems = []
    cyc = "specs/cycle-01_quick-flow_x"
    root = _dd_project(ctx, vcs=True)
    shutil.rmtree(root / "specs" / "cycle-01-x")
    (root / cyc).mkdir(parents=True)
    sp = root / cyc / "spec-plan.md"
    sp.write_text("# Spec-terv\n\nx\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "alap")
    git(root, "switch", "-q", "-c", "feature/cycle-01_quick-flow_x")
    (root / "deploy").mkdir()
    (root / "deploy" / "values.yaml").write_text("a: 1\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "telepítő")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-affected", cyc, cwd=root)
    expect(r, 0, "DEPLOY-AFFECTED: yes", "DEPLOY-TRIAL: yes", problems=problems, label="without the field")
    sp.write_text("# Spec-terv\n\n**Telepítés kipróbálása a validálásban:** " + TRIAL_NO + "\n", encoding="utf-8")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-affected", cyc, cwd=root)
    expect(r, 1, "DEPLOY-AFFECTED: yes", "DEPLOY-TRIAL: no", problems=problems, label="nem field")
    return done(ctx, problems)


def _da1_rules(got):
    return [sorted(x[0] for x in g if x[0] == "DA1") for g in got]


def _ag_da1_trial_missing(ctx):
    """`DA1`: with `Telepítést érint: igen` the decision field's absence and an unknown word are Must fix (`03`);
    with `igen — …` and `nem — …` no `DA1`; with `Telepítést érint: nem` the field is not needed."""
    conv = _da_conv(devval="`no — kézzel`", route="—")
    cases = [_da_case(conv, _da_plan(trial=None), msg=True),
             _da_case(conv, _da_plan(trial="talán — x")),
             _da_case(conv, _da_plan(trial="igen — kipróbáljuk")),
             _da_case(conv, _da_plan(trial=TRIAL_NO)),
             _da_case(conv, _da_plan(affected="nem — csak kód", trial=None))]
    r, got = _ag_probe(ctx, cases)
    want = [["DA1"], ["DA1"], [], [], []]
    if r.returncode != 0 or got is None or _da1_rules(got) != want:
        return done(ctx, [f"DA1 decision: rc={r.returncode} {got and _da1_rules(got)} (expected {want}) — "
                          f"{(r.stderr or '').strip()[-300:]}"])
    if "Telepítés kipróbálása a validálásban" not in got[0][0][2]:
        return done(ctx, [f"DA1 decision: the message does not name the field: {got[0]}"])
    return done(ctx, [])


def _ag_da1_trial_no_without_reason(ctx):
    """`DA1`: `nem` without a reason is Must fix; with a reason it is not."""
    conv = _da_conv(devval="`no — kézzel`", route="—")
    r, got = _ag_probe(ctx, [_da_case(conv, _da_plan(trial="nem")), _da_case(conv, _da_plan(trial=TRIAL_NO))])
    want = [["DA1"], []]
    if r.returncode != 0 or got is None or _da1_rules(got) != want:
        return done(ctx, [f"DA1 nem without a reason: rc={r.returncode} {got and _da1_rules(got)} (expected {want}) — "
                          f"{(r.stderr or '').strip()[-300:]}"])
    return done(ctx, [])


def _ag_da2_da4_off_on_no(ctx):
    """With a `nem` decision `DA2` (the `package-smoke` / `sandbox` row), `DA3` (`Smoke-konfiguráció`) and
    `DA4` (the dev-deploy fields and the `dev-test` row) do not apply; with `igen` the same plan gives all three."""
    conv = _da_conv(rows="| `config` | `env` | x |\n")
    conv = conv.replace("**package-smoke:** none — a teszt-projekt nem épít csomagot\n", "")
    def rules(g):
        return sorted({x[0] for x in g if x[0] in ("DA2", "DA3", "DA4")})
    cases = [_da_case(conv, _da_plan(trial=TRIAL_NO, devtest=False), da23=True),
             _da_case(conv, _da_plan(trial="igen — kipróbáljuk", devtest=False), da23=True)]
    r, got = _ag_probe(ctx, cases)
    want = [[], ["DA2", "DA3", "DA4"]]
    if r.returncode != 0 or got is None or [rules(g) for g in got] != want:
        return done(ctx, [f"DA2–DA4: rc={r.returncode} {got and [rules(g) for g in got]} (expected {want}) — "
                          f"{(r.stderr or '').strip()[-300:]}"])
    return done(ctx, [])


def _vg_start_trial(ctx, folder, want):
    root = _dd_project(ctx, trial=None)
    plan = root / "specs" / "cycle-01-x" / "plan.md"
    plan.write_text(plan.read_text().replace("**Telepítés kipróbálása a validálásban:** None\n", ""), encoding="utf-8")
    r = script(ctx, "validate-gate-check.py", "specs/cycle-01-x", "--stage", "start", "--folder", folder,
               "--conventions", "conventions.md", cwd=root)
    got = any("Telepítés kipróbálása a validálásban" in line and "✗" in line for line in (r.stdout or "").splitlines())
    problems = [] if got == want else [f"{folder}: the decision field's ✗ point is {got} (expected {want}) — {(r.stdout or '')[-400:]}"]
    if want and "drift-check.py" not in (r.stdout or ""):
        problems.append(f"{folder}: the way to fill it in is missing")
    plan.write_text(plan.read_text().replace("**Telepítést érint:** igen — új kulcs\n",
                                             "**Telepítést érint:** igen — új kulcs\n"
                                             "**Telepítés kipróbálása a validálásban:** " + TRIAL_NO + "\n"),
                    encoding="utf-8")
    r = script(ctx, "validate-gate-check.py", "specs/cycle-01-x", "--stage", "start", "--folder", folder,
               "--conventions", "conventions.md", cwd=root)
    if any("Telepítés kipróbálása a validálásban" in line and "✗" in line for line in (r.stdout or "").splitlines()):
        problems.append(f"{folder}: ✗ even with the filled field")
    return problems


def _vg_start_trial_missing(ctx):
    """The validation's entry: `Telepítést érint: igen`, without the decision field → ✗ with the way to fill it in
    (`validate`); not in the `dev-test` folder; not with the filled field."""
    return done(ctx, _vg_start_trial(ctx, "validate", True) + _vg_start_trial(ctx, "dev-test", False))


def _vg_start_trial_missing_pr_validate_ok(ctx):
    """The PR round (`pr-validate`): the missing decision field does not stop it (there the fact decides)."""
    return done(ctx, _vg_start_trial(ctx, "pr-validate", False))


def _vg_expected_no_sandbox_on_no(ctx):
    """The closing gate expects the `sandbox` category from the full round of a cycle affecting the install that has a trial target
    — with an `igen` decision (the row's absence is ✗), not with `nem`."""
    problems = []
    for trial, want in (("igen — kipróbáljuk", True), (TRIAL_NO, False)):
        root = _trial_sandbox_project(ctx, trial)
        v = root / "specs" / "cycle-01-x" / "test-report" / "validate"
        (v / "round-01").mkdir(parents=True, exist_ok=True)
        (v / "validation-report.md").write_text(FR_REPORT, encoding="utf-8")
        (v / "round-01" / "results.json").write_text(json.dumps({"results": [{"kategoria": "unit", "status": "PASS"}]}),
                                                      encoding="utf-8")
        r = script(ctx, "validate-gate-check.py", "specs/cycle-01-x", "--stage", "close", "--folder", "validate",
                   "--conventions", "conventions.md", cwd=root)
        missing = any("sandbox" in line and "✗" in line for line in (r.stdout or "").splitlines())
        if missing != want:
            problems.append(f"{trial}: sandbox absence {missing} (expected {want}) — {(r.stdout or '')[-300:]}")
        shutil.rmtree(root)
    return done(ctx, problems)


def _fr_skip_trial_no_refused(ctx):
    """`Telepítést érint: igen` + `nem` decision: the local round's `sandbox` row is `NOT_RUN` (the plan's decision) →
    `pr-round.py skip` does not skip the PR round (`exit 1`, `RUN:`) — the PR round runs with the trial."""
    root = _fr_repo(ctx, plan="**Telepítést érint:** igen — a deploy/ változik\n"
                              "**Telepítés kipróbálása a validálásban:** " + TRIAL_NO + "\n", trial="needed")
    res = root / FR_CYCLE / "test-report" / "validate" / "round-01" / "results.json"
    data = json.loads(res.read_text(encoding="utf-8"))
    data["results"].append({"kategoria": "sandbox", "status": "NOT_RUN",
                            "kimaradas": "a terv döntése: Telepítés kipróbálása a validálásban: nem — x"})
    _fr_commit(root, res.relative_to(root).as_posix(), json.dumps(data), "a kör eredménye")
    problems = []
    r = script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)
    expect(r, 1, "RUN:", "NOT_RUN", problems=problems, label="nem decision")
    return done(ctx, problems)


def _rt_deploy_not_managed(ctx):
    """The User's case: the project does not manage installs (both the dev deploy and the trial install are
    `not-needed`), the plan has `Telepítést érint: igen`, without a `package-smoke` row and `Smoke-konfiguráció` — the
    validation's lint (PS1) does not demand it (nor do the planning gate and DA); with a `needed` trial install it does."""
    problems = []
    plan = ("# Terv\n\n**Telepítést érint:** igen — új környezeti változó\n"
            "**Telepítés kipróbálása a validálásban:** igen — kipróbáljuk\n\n## Gépi futtatási tábla\n\n"
            "| Kategória | Típus | Előfeltétel | Parancs | Eredmény-fájl | Formátum | Takarítás | Környezet | Fázis |\n"
            "|---|---|---|---|---|---|---|---|---|\n"
            "| unit | gyors | — | `true` | `r.xml` | junit | — | local | validate |\n")
    for trial, want in (("not-needed — nincs", 0), ("needed", 1)):
        root = ctx.workdir / f"dnm-{trial.split()[0]}"
        root.mkdir()
        (root / "conventions.md").write_text(conventions(trial=trial), encoding="utf-8")
        (root / "specs" / "cycle-01-x").mkdir(parents=True)
        (root / "specs" / "cycle-01-x" / "plan.md").write_text(plan, encoding="utf-8")
        r = script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--lint", cwd=root)
        text = (r.stdout or "") + (r.stderr or "")
        if want == 0 and "PS1" in text:
            problems.append(f"{trial}: PS1 signals, though the project does not manage installs — {text[-300:]}")
        if want == 1 and "PS1" not in text:
            problems.append(f"{trial}: PS1 does not signal — {text[-300:]}")
    return done(ctx, problems)


# ── run-tests --product-change — the product-change decision point ──────────

SUPPORT = ("## Tesztelési segédkód\n\n| Glob | Miért |\n|---|---|\n"
           "| `mocks/**` | a mock szerverek |\n\n")
PC_CYCLE = "specs/cycle-01-x"


def _pc_project(ctx, support=SUPPORT, main="main"):
    """A project on the cycle branch: `mocks/a.py`, `src/s.py`, `VERSION`, `pom.xml` on the main branch."""
    conv = conventions(rest=REST + support)
    if main != "main":
        conv = conv.replace("**Fő branch:** `main`", f"**Fő branch:** `{main}`")
    root = project(ctx, conv, cycle="cycle-01-x",
                   files={"mocks/a.py": "A = 1\n", "src/s.py": "S = 1\n", "VERSION": "1.0.0\n",
                          "pom.xml": "<version>1.0.0</version>\n", f"{PC_CYCLE}/plan.md": "# Terv\n"})
    if main != "main":
        git(root, "branch", "-m", main)
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    return root


def _pc_commit(root, files, msg="ciklus"):
    for rel, text in files.items():
        f = root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", msg)


def _pc(ctx, root, *extra):
    return script(ctx, "run-tests.py", "--product-change", PC_CYCLE, *extra, cwd=root)


def _pc_bump(root):
    """The cycle end's bump (`09b` / CI before the validation): `VERSION` + `pom.xml` and the trace."""
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    (root / "VERSION").write_text("1.1.0\n", encoding="utf-8")
    (root / "pom.xml").write_text("<version>1.1.0</version>\n", encoding="utf-8")
    trace = {"from": "1.0.0", "to": "1.1.0", "step": "MINOR", "changed": ["VERSION", "pom.xml"], "head": head}
    (root / PC_CYCLE / "version-bump.json").write_text(json.dumps(trace), encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: verzió 1.1.0")


def _pc_none(ctx):
    """A `conventions.md` without the section (today's behavior): even a `mocks/` change is a product change."""
    problems = []
    root = _pc_project(ctx, support="")
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: yes", "Tesztelési segédkód", problems=problems, label="no section")
    return done(ctx, problems)


def _pc_support_only(ctx):
    """Only `mocks/` changed → `no`, under it the support-code file; a change of the worktree counts too."""
    problems = []
    root = _pc_project(ctx)
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    (root / "mocks" / "b.py").write_text("B = 1\n", encoding="utf-8")
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: no", "segédkód: `mocks/a.py`", "segédkód: `mocks/b.py`",
           problems=problems, label="only support code")
    return done(ctx, problems)


def _pc_mixed(ctx):
    """A mixed diff (`mocks/` + `src/`) → `yes`, with the product file's name."""
    problems = []
    root = _pc_project(ctx)
    _pc_commit(root, {"mocks/a.py": "A = 2\n", "src/s.py": "S = 2\n"})
    r = _pc(ctx, root)
    expect(r, 0, "PRODUCT-CHANGE: yes", "`src/s.py`", problems=problems, label="mixed diff")
    if "segédkód: `mocks/a.py`" in (r.stdout or ""):
        problems.append("mixed diff: the support-code file list stands only with `no`")
    return done(ctx, problems)


def _pc_deploy_override(ctx):
    """A support-code file on a `files` pattern of `## Telepítést érintő változások` → `yes` (the install overrides)."""
    problems = []
    root = _pc_project(ctx, support=SUPPORT.replace("| `mocks/**` |", "| `deploy/mocks/**` | x |\n| `mocks/**` |"))
    _pc_commit(root, {"deploy/mocks/stub.yaml": "a: 1\n"})
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: yes", "Telepítést érintő változások", "`deploy/mocks/stub.yaml`",
           problems=problems, label="install files match")
    return done(ctx, problems)


def _pc_base(ctx):
    """The main branch from `conventions.md` (`trunk`), not the hard-coded `main`: even with a stale `main` branch it
    measures against `trunk` (`no`); with `--base main` `src/` also changed since the old branch (`yes`)."""
    problems = []
    root = _pc_project(ctx, main="trunk")
    git(root, "switch", "-q", "trunk")
    git(root, "branch", "main")
    _pc_commit(root, {"src/s.py": "S = 2\n"}, msg="termék a trunkon")
    git(root, "switch", "-q", "-C", "feature/cycle-01-x")
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: no", "`trunk` óta", problems=problems, label="main branch: trunk")
    expect(_pc(ctx, root, "--base", "main"), 0, "PRODUCT-CHANGE: yes", "`src/s.py`", problems=problems,
           label="--base main")
    return done(ctx, problems)


def _pc_bump_only_excluded(ctx):
    """The bump modified `VERSION` and `pom.xml`, the cycle only `mocks/` → `no`."""
    problems = []
    root = _pc_project(ctx)
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    _pc_bump(root)
    r = _pc(ctx, root)
    expect(r, 0, "PRODUCT-CHANGE: no", "segédkód: `mocks/a.py`", problems=problems, label="only bump + mocks")
    if "pom.xml" in (r.stdout or "") or "VERSION" in (r.stdout or ""):
        problems.append("only bump: the bumped file is in the list")
    return done(ctx, problems)


def _pc_bump_and_cycle_change(ctx):
    """The cycle itself modified `pom.xml` before the bump → it stays product (`yes`)."""
    problems = []
    root = _pc_project(ctx)
    _pc_commit(root, {"mocks/a.py": "A = 2\n", "pom.xml": "<version>1.0.0</version><dep/>\n"})
    _pc_bump(root)
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: yes", "`pom.xml`", problems=problems, label="own pom.xml + bump")
    return done(ctx, problems)


def _pc_untracked(ctx):
    """`mocks/` modified, a new untracked `src/b.py` → `yes` (the validated code contains the untracked file too)."""
    problems = []
    root = _pc_project(ctx)
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    (root / "src" / "b.py").write_text("B = 1\n", encoding="utf-8")
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: yes", "`src/b.py`", problems=problems, label="untracked product file")
    return done(ctx, problems)


def _pc_readme(ctx):
    """`mocks/` + a component's `README.md` (written by `08`) → `no`: the README is not code."""
    problems = []
    root = _pc_project(ctx)
    _pc_commit(root, {"mocks/a.py": "A = 2\n", "src/README.md": "# src\n"})
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: no", problems=problems, label="komponens README")
    return done(ctx, problems)


def _pc_conventions_support_only(ctx):
    """Only the support-code section changed in `conventions.md` (a new row) + `mocks/` → `no`."""
    problems = []
    root = _pc_project(ctx)
    conv = (root / "conventions.md").read_text(encoding="utf-8")
    _pc_commit(root, {"conventions.md": conv.replace("| `mocks/**` | a mock szerverek |",
                                                     "| `mocks/**` | a mock szerverek |\n| `test-apps/**` | x |"),
                      "mocks/a.py": "A = 2\n", "test-apps/t.py": "T = 1\n"})
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: no", "segédkód: `test-apps/t.py`", problems=problems,
           label="only the support-code section")
    return done(ctx, problems)


def _pc_conventions_other_section(ctx):
    """Another section of `conventions.md` (the test run) changed + `mocks/` → `yes`, with the section's name."""
    problems = []
    root = _pc_project(ctx)
    conv = (root / "conventions.md").read_text(encoding="utf-8")
    _pc_commit(root, {"conventions.md": conv.replace("**Teszt-kategóriák:** unit", "**Teszt-kategóriák:** unit, e2e"),
                      "mocks/a.py": "A = 2\n"})
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: yes", "`## Teszt-futtatás`", problems=problems,
           label="another section changed")
    return done(ctx, problems)


# ── the support-code round (a cycle without a product change: only the fast tests) ──

SUP_REPORT = "# Validálási riport\n\n## Kör 1 — 2026-10-15 10:00 — segédkód-kör — PASS\n\nzöld\n"
SUP_ROW = "| unit | gyors | — | `python3 -m unittest` | junit.xml | junit | — | lokális | {phase} |\n"


def _sup_plan(rows):
    return ("# Terv\n\n**Telepítést érint:** nem — könyvtár\n\n## Gépi futtatási tábla\n\n" + DT_HEAD
            + "".join(rows))


def _sup_repo(ctx, quick=False, rows=(SUP_ROW.format(phase="validate"),), report=SUP_REPORT, qf_cats="unit",
              conv_table=False):
    """The cycle branch that changed only `mocks/`, with a green support-code round (with the commit of `07` and —
    in the full flow — the commit of `08`); the `## Tesztelési segédkód` table of `conventions.md` is `mocks/**`."""
    conv = conventions(rest=REST + SUPPORT)
    if conv_table:
        conv = conv.replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD
                            + SUP_ROW.format(phase="—") + "\n")
    root = project(ctx, conv, cycle="cycle-01-x", branch="feature/cycle-01-x",
                   files={"src/a.py": "A = 1\n", "mocks/m.py": "M = 1\n", "README.md": "# x\n"})
    c = root / FR_CYCLE
    if quick:
        (c / "spec-plan.md").write_text(f"# Spec-terv\n\n**Státusz:** Kész\n\n**Validálási kategóriák:** {qf_cats}\n",
                                        encoding="utf-8")
    else:
        (c / "plan.md").write_text(_sup_plan(rows), encoding="utf-8")
    (root / "mocks" / "m.py").write_text("M = 2\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 06-implement - done")
    sha = git(root, "rev-parse", "HEAD").stdout.strip()
    v = c / "test-report" / "validate"
    (v / "round-01").mkdir(parents=True)
    (v / "validation-report.md").write_text(report, encoding="utf-8")
    (v / "round-01" / "results.json").write_text(json.dumps({"commit": sha, "dirty": False, "results": [
        {"kategoria": "unit", "tipus": "gyors", "status": "PASS"}]}), encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 07-validate")
    if not quick:
        (root / "docs-generated").mkdir()
        (root / "docs-generated" / "system-overview.md").write_text("# x\n", encoding="utf-8")
        (c / "doc-sync-plan.md").write_text("# terv\n", encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "cycle-01: 08-doc-sync")
    return root


def _sup_start(ctx, root):
    return script(ctx, "validate-gate-check.py", FR_CYCLE, "--stage", "start", "--folder", "validate",
                  "--conventions", "conventions.md", cwd=root)


def _sup_close(ctx, root):
    return script(ctx, "validate-gate-check.py", FR_CYCLE, "--stage", "close", "--folder", "validate",
                  "--require-review", "--conventions", "conventions.md", cwd=root)


def _rl_support_round_pass(ctx):
    """`round-log.py open --type support`: `segédkód-kör` in the header; the green close writes the report's state
    to `PASS` (a green quick round would stay `folyamatban`), gives the counter the `support` type, and the
    summary counts the support-code rounds separately."""
    root = ctx.workdir / "proj"
    rep = "specs/cycle-01-x/test-report/validate/validation-report.md"
    (root / "specs/cycle-01-x/test-report/validate").mkdir(parents=True)
    problems = []
    r = script(ctx, "round-log.py", "open", rep, "--type", "support", "--timestamp", "2026-11-27 10:00", cwd=root)
    expect(r, 0, problems=problems, label="open --type support")
    r = script(ctx, "round-log.py", "close", rep, "--result", "PASS", "--timestamp", "2026-11-27 10:05", cwd=root)
    expect(r, 0, "failure-counter --round-type: support", problems=problems, label="close PASS")
    text = (root / rep).read_text(encoding="utf-8") if (root / rep).is_file() else ""
    for want in ("— segédkód-kör — PASS", "**Jelenlegi státusz:** PASS", "1 segédkód", "Segédkód-kör:"):
        if want not in text:
            problems.append(f"missing from the report: {want!r} — {text[:400]}")
    return done(ctx, problems)


def _fc_support_round_pass(ctx):
    """`failure-counter.py --result PASS --round-type support`: a closing PASS (the counter closes), like the
    green full round — not the quick round's „még hátra van” line."""
    c = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x", files={f"{c}/test-report/validate/.keep": ""})
    problems = []
    r = script(ctx, "failure-counter.py", c, "--result", "FAIL", "--round-type", "support", "--failed-item", "unit",
               "--timestamp", "2026-11-27 10:00", cwd=root)
    expect(r, 0, problems=problems, label="failed support-code round")
    r = script(ctx, "failure-counter.py", c, "--result", "PASS", "--round-type", "segédkód-kör",
               "--timestamp", "2026-11-27 10:10", cwd=root)
    expect(r, 0, "Zöld segédkód-kör", "számláló lezárult", problems=problems, label="green support-code round")
    r = script(ctx, "failure-counter.py", c, "--status", cwd=root)
    expect(r, 0, "segédkód-kör", problems=problems, label="--status")
    return done(ctx, problems)


def _pcl_support_round(ctx):
    """The sync's handoff: the last round of `validate/` is a green support-code round → the cycle is validated
    (`/as-validate`), not reanalysis."""
    problems = []
    root = _sup_repo(ctx)
    (root / FR_CYCLE / "analyze").mkdir(exist_ok=True)
    (root / FR_CYCLE / "analyze" / "analyze-report.md").write_text("# Analízis\n\n**Státusz:** PASS\n",
                                                                  encoding="utf-8")
    r = script(ctx, "phase-close.py", "--phase", "synchronize-cycle", "--result", "pass", "--cycle", FR_CYCLE,
               cwd=root)
    expect(r, 0, "/as-validate input: @specs/cycle-01-x", problems=problems, label="support-code round")
    if "/as-analyze" in (r.stdout or ""):
        problems.append("the cycle with a green support-code round went to reanalysis")
    return done(ctx, problems)


def _fr_fresh_support_round(ctx):
    """`pr-round.py fresh`: the green support-code round is accepted if there is still no product change (`exit 0`); after a
    later `src/` change the support-code round is not valid — the validation command, with the reason."""
    problems = []
    root = _sup_repo(ctx)
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="support-code round, no product change")
    _fr_commit(root, "src/a.py", "A = 9\n", "kézi javítás")
    expect(_fr(ctx, root), 1, "segédkód-kör", "termék-változás", "/as-validate input: @specs/cycle-01-x",
           problems=problems, label="later product change")
    return done(ctx, problems)


def _fr_skip_support_round(ctx):
    """`pr-round.py skip`: the green support-code round also gives skipping the PR round (`SKIP:`) if there is still no
    product change; after a product change `RUN:` with the reason."""
    problems = []
    root = _sup_repo(ctx)
    skip = lambda: script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)  # noqa: E731
    expect(skip(), 0, "SKIP:", problems=problems, label="support-code round")
    _fr_commit(root, "src/a.py", "A = 9\n", "termék")
    expect(skip(), 1, "RUN:", "segédkód-kör", problems=problems, label="after a product change")
    return done(ctx, problems)


def _vg_support_round_pass(ctx):
    """The entry's `PRODUCT-CHANGE: no` + `QUICK-CATEGORY: yes` line (the plan's `gyors` row of the `validate` phase);
    the closing gate accepts the green support-code round with remeasuring: no „nem teljes kör” error, the check of RUN1 and
    the DoD ticks is explicitly skipped."""
    problems = []
    root = _sup_repo(ctx)
    (root / FR_CYCLE / "spec.md").write_text("# Spec\n\n## Definition of done\n\n- [ ] DoD-01 x\n",
                                             encoding="utf-8")
    r = _sup_start(ctx, root)
    expect(r, r.returncode, "PRODUCT-CHANGE: no", "QUICK-CATEGORY: yes", problems=problems, label="entry")
    r = _sup_close(ctx, root)
    out = r.stdout or ""
    for want in ("segédkód-kör, és a ciklusban most sincs termék-változás", "a RUN1 join kimarad",
                 "DoD-pipák ellenőrzése kimarad"):
        if want not in out:
            problems.append(f"closing gate: missing {want!r} — {out[-500:]}")
    for bad in ("nem teljes kör", "most termék-változás van", "DoD-01"):
        if any(bad in l and "✗" in l for l in out.splitlines()):
            problems.append(f"closing gate: false error {bad!r} — {out[-500:]}")
    return done(ctx, problems)


def _vg_support_round_product_since(ctx):
    """A product change came after the support-code round (`src/`): the entry is `PRODUCT-CHANGE: yes`, the closing gate fails
    (the support-code round is not valid)."""
    problems = []
    root = _sup_repo(ctx)
    _fr_commit(root, "src/a.py", "A = 9\n", "termék")
    r = _sup_start(ctx, root)
    expect(r, r.returncode, "PRODUCT-CHANGE: yes", "`src/a.py`", problems=problems, label="entry")
    if "QUICK-CATEGORY" in (r.stdout or ""):
        problems.append("a QUICK-CATEGORY line stands with a product change")
    r = _sup_close(ctx, root)
    expect(r, 1, "most termék-változás van", problems=problems, label="closing gate")
    return done(ctx, problems)


def _vg_support_no_quick_category(ctx):
    """A support-code cycle, only a `nehéz` row in the plan's machine table: `QUICK-CATEGORY: no` (the full round runs)."""
    problems = []
    row = SUP_ROW.format(phase="validate").replace("| unit | gyors |", "| e2e | nehéz |")
    root = _sup_repo(ctx, rows=(row,))
    r = _sup_start(ctx, root)
    expect(r, r.returncode, "PRODUCT-CHANGE: no", "QUICK-CATEGORY: no", problems=problems, label="no quick row")
    return done(ctx, problems)


def _vg_support_quick_dev_test_only(ctx):
    """The plan's only `gyors` row is of the `dev-test` phase: the quick step of `07` would not run it — `QUICK-CATEGORY: no`."""
    problems = []
    root = _sup_repo(ctx, rows=(SUP_ROW.format(phase="dev-test"),
                                SUP_ROW.format(phase="validate").replace("| unit | gyors |", "| e2e | nehéz |")))
    r = _sup_start(ctx, root)
    expect(r, r.returncode, "PRODUCT-CHANGE: no", "QUICK-CATEGORY: no", problems=problems, label="only dev-test quick")
    return done(ctx, problems)


def _vg_qf_inventory(ctx):
    """D12 — the quick-flow's affected inventory tests: with a test inventory the `spec-plan.md` needs the
    `## Érintett leltár-tesztek` section (missing → `FAIL`); `nincs` + a reason passes; a live item of a validation
    category passes; an unknown `TI-…`, a retired one, and one whose category the validation does not run are `FAIL`."""
    problems = []
    root = _sup_repo(ctx, quick=True, qf_cats="unit")
    item = ("# {ti} — x\n\n- **Környezet:** local\n- **Cél:** x\n- **Lépések:**\n  1. `x`\n- **Elvárt eredmény:** ok\n"
            "- **Futtató parancs:** `pytest {f}`\n- **Recept:** —\n- **Utolsó futás:** 2026-11-30 (local)\n"
            "- **Forrás-ciklus:** cycle-01\n{extra}")
    inv = root / "docs-generated" / "test-inventory"
    for cat, ti, extra in (("unit", "TI-U-0001", ""), ("unit", "TI-U-0002", "- **Kivezetve:** cycle-01 (régi)\n"),
                           ("integration", "TI-I-0001", "")):
        (inv / cat).mkdir(parents=True, exist_ok=True)
        (inv / cat / f"{ti}.md").write_text(item.format(ti=ti, f=f"t/{ti}.py", extra=extra), encoding="utf-8")
    sp = root / FR_CYCLE / "spec-plan.md"
    base = sp.read_text(encoding="utf-8")
    for body, code, needles, label in (
            (None, 1, ["Érintett leltár-tesztek"], "no section"),
            ("nincs — a ciklus csak a konfigurációt érinti\n", 0, ["nincs érintett leltár-teszt"], "nincs"),
            ("| TI | Tesztfájl | Miért |\n|---|---|---|\n| TI-U-0001 | t/TI-U-0001.py | a kerekítés |\n", 0,
             ["TI-U-0001 — mind élő"], "a live unit item"),
            ("| TI-U-0099 | x | y |\n", 1, ["`TI-U-0099` nincs a teszt-leltárban"], "unknown"),
            ("| TI-U-0002 | x | y |\n", 1, ["`TI-U-0002`"], "retired"),
            ("| TI-I-0001 | x | y |\n", 1, ["`integration`"], "category not validated")):
        sp.write_text(base + ("" if body is None else "\n## Érintett leltár-tesztek\n\n" + body), encoding="utf-8")
        r = script(ctx, "validate-gate-check.py", FR_CYCLE, "--stage", "start", "--folder", "validate",
                   "--conventions", "conventions.md", cwd=root)
        out = (r.stdout or "") + (r.stderr or "")
        for n in needles:
            if n not in out:
                problems.append(f"{label}: not in the output: {n!r} — {out.strip()[-400:]}")
        bad_markers = ("nincs `## Érintett", "nincs a teszt-leltárban", "leltár-tétel — kivezetett", "nincs a `Validálási")
        has_bad = any(k in out for k in bad_markers)
        if has_bad != (code == 1):
            problems.append(f"{label}: expected {'a failure' if code else 'no failure'} — {out.strip()[-400:]}")
    return done(ctx, problems)


def _vg_support_qf_no_categories(ctx):
    """Quick-flow, `Validálási kategóriák: nincs` → `QUICK-CATEGORY: no`; `unit` (`gyors` in the table of
    `conventions.md`) → `yes`."""
    problems = []
    root = _sup_repo(ctx, quick=True, qf_cats="nincs")
    r = _sup_start(ctx, root)
    expect(r, r.returncode, "PRODUCT-CHANGE: no", "QUICK-CATEGORY: no", problems=problems, label="nincs")
    shutil.rmtree(root)
    root = _sup_repo(ctx, quick=True, qf_cats="unit", conv_table=True)
    r = _sup_start(ctx, root)
    expect(r, r.returncode, "QUICK-CATEGORY: yes", problems=problems, label="unit")
    return done(ctx, problems)


# ── the cycle end without a bump (`VERSION_STEP=NONE`) ───────────────────────

def _vb_no_product_change(ctx):
    """A support-code cycle (only `mocks/`): `--dry-run` is `VERSION_STEP=NONE`, `VERSION_NEXT` = `VERSION_FROM`; the
    bump does not touch `VERSION`, the trace is `step: NONE`, `CHANGED` is only the trace; `--restore` is an empty operation;
    after a `src/` change `MINOR`."""
    problems = []
    root = _pc_project(ctx)
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    vb = lambda *a: script(ctx, "version-bump.py", PC_CYCLE, *a, cwd=root)  # noqa: E731
    expect(vb("--dry-run"), 0, "VERSION_STEP=NONE", "VERSION_NEXT=1.0.0", "nincs léptetés", problems=problems,
           label="--dry-run")
    r = vb()
    expect(r, 0, "VERSION_STEP=NONE", f"CHANGED\t{PC_CYCLE}/version-bump.json", problems=problems, label="bump")
    changed = [l for l in (r.stdout or "").splitlines() if l.startswith("CHANGED")]
    if len(changed) != 1:
        problems.append(f"a CHANGED sorok: {changed}")
    if (root / "VERSION").read_text().strip() != "1.0.0":
        problems.append("VERSION changed")
    trace = root / PC_CYCLE / "version-bump.json"
    if not trace.is_file() or json.loads(trace.read_text()).get("step") != "NONE":
        problems.append("the trace is not `step: NONE`")
    expect(vb("--restore"), 0, "léptetés nélküli nyom", problems=problems, label="--restore")
    if trace.exists() or (root / "VERSION").read_text().strip() != "1.0.0":
        problems.append("--restore: the trace remained, or VERSION changed")
    _pc_commit(root, {"src/s.py": "S = 2\n"})
    expect(vb("--dry-run"), 0, "VERSION_STEP=MINOR", "VERSION_NEXT=1.1.0", problems=problems, label="product change")
    return done(ctx, problems)


def _cs_no_bump(ctx):
    """`cycle-status.py`: the support-code cycle's `Verzió` line is „nincs léptetés — nincs termék-változás”."""
    problems = []
    root = _pc_project(ctx)
    (root / "specs" / "roadmap.md").write_text("# Roadmap\n\n## Cycle 01 — x\n\n- x\n", encoding="utf-8")
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    r = script(ctx, "cycle-status.py", PC_CYCLE, cwd=root)
    if r.returncode not in (0, 1) or "nincs léptetés — nincs termék-változás" not in (r.stdout or ""):
        problems.append(f"rc={r.returncode} — {(r.stdout + r.stderr)[-400:]}")
    return done(ctx, problems)


def _ci_ce4b_none(ctx):
    """CI `CE4/b` (`ce4b_version_bump`, cut out of the CI entry) in a support-code cycle: the log line (no
    version bump), `exit 0`, `VERSION` untouched, `VERSION_PATHS` only the trace."""
    problems = []
    conv = conventions(rest=REST + SUPPORT)
    root = project(ctx, conv, cycle="cycle-01-x", remote=True, branch="feature/cycle-01-x",
                   files={"mocks/a.py": "A = 1\n", "VERSION": "1.0.0\n", f"{PC_CYCLE}/plan.md": "# Terv\n"})
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    src = (ROOT / "prompts" / "ci" / "ci-run-review-merge.sh").read_text(encoding="utf-8")
    m = re.search(r"^ce4b_version_bump\(\) \{.*?^\}$", src, re.M | re.S)
    if not m:
        problems.append("the `ce4b_version_bump` function is not in the CI entry")
        return done(ctx, problems)
    harness = ctx.workdir / "ce4b.sh"
    harness.write_text("log() { printf '%s\\n' \"$*\"; }\nstep() { printf '── %s\\n' \"$*\"; }\n"
                       "ui_text() { printf '%s' \"$2\"; }\nce_fail() { echo \"CE_FAIL $1 $2\"; exit \"$1\"; }\n"
                       + m.group(0) + "\nce4b_version_bump\nprintf 'VP %s\\n' \"${VERSION_PATHS[@]}\"\n",
                       encoding="utf-8")
    env = dict(os.environ, **GIT_ENV, CYCLE=PC_CYCLE, BASE="main", CONVENTIONS="conventions.md",
               SCRIPT_DIR=str(SCRIPTS), PYTHON_BIN=sys.executable)
    r = ctx.run(["bash", str(harness)], cwd=root, env=env, stdin_devnull=True, timeout=60)
    expect(r, 0, "nincs verzió-léptetés", f"VP {PC_CYCLE}/version-bump.json", problems=problems, label="CE4/b NONE")
    vps = [l for l in (r.stdout or "").splitlines() if l.startswith("VP ")]
    if len(vps) != 1 or (root / "VERSION").read_text().strip() != "1.0.0":
        problems.append(f"a VERSION_PATHS: {vps}, a VERSION: {(root / 'VERSION').read_text().strip()}")
    return done(ctx, problems)


# ── docs-tree-check DG13 — the order of the page tables ──────────────────────

def _dg_tree(root, order_en, order_hu, root_en=None, root_hu=None):
    """A throwaway docs tree: `docs/{en,hu}` with three pages, a page index and a landing page with a group row and a
    row without a link; the orders are lists of page names."""
    for lang, order, rorder in (("en", order_en, root_en or order_en), ("hu", order_hu, root_hu or order_hu)):
        d = root / "docs" / lang
        d.mkdir(parents=True, exist_ok=True)
        for n in "abc":
            (d / f"{n}.md").write_text(f"# {n}\n\nx\n", encoding="utf-8")
        rows = "".join(f"| [{n.upper()}]({n}.md) | x |\n" for n in order)
        (d / "README.md").write_text("# Index\n\n| page | what |\n|---|---|\n| **G** | |\n"
                                     "| *(in the project)* `x/` | link nélkül |\n" + rows, encoding="utf-8")
        rrows = "".join(f"| [{n.upper()}](docs/{lang}/{n}.md) | x |\n" for n in rorder)
        page = "README.md" if lang == "en" else "README-HU.md"
        (root / page).write_text(f"# R\n\nLásd [docs](docs/{lang}/README.md).\n\n## Docs\n\n| page | what |\n"
                                 "|---|---|\n| **G** | |\n" + rrows, encoding="utf-8")


def _dg_index_order(ctx):
    """`docs-tree-check.py --root` on a throwaway tree: matching order → no `DG13` (the group row and the row without a
    link do not count); the landing page ≢ the page index → `DG13`; the en ≢ the hu page index → `DG13`."""
    problems = []

    def dg13(order_en, order_hu, root_en=None, root_hu=None):
        root = ctx.workdir / f"tree-{len(list(ctx.workdir.iterdir()))}"
        _dg_tree(root, order_en, order_hu, root_en, root_hu)
        r = script(ctx, "docs-tree-check.py", "--root", str(root), cwd=root)
        return [l.strip() for l in (r.stdout or "").splitlines() if "[DG13]" in l]

    if dg13("abc", "abc"):
        problems.append(f"matching tree: DG13 line: {dg13('abc', 'abc')}")
    lines = dg13("abc", "abc", root_hu="bac")
    if not any("README-HU.md" in l and "sorrendje eltér" in l for l in lines):
        problems.append(f"landing page ≢ page index: no DG13 — {lines}")
    lines = dg13("abc", "acb", root_hu="acb")
    if not any("docs/hu/README.md" in l and "oldalindex sorrendje eltér" in l for l in lines):
        problems.append(f"en ≢ hu: no DG13 — {lines}")
    return done(ctx, problems)


def _dg_point_reference(ctx):
    """E13 — `DG14`: on a copy of the real `docs/` tree (with `plugin_loader.py`) there is no `DG14`; a
    deleted point row (`before_tasks`) and an emptied folder cell (`after_tasks`) give a `DG14` error, and
    so does a name outside the catalog."""
    import shutil
    problems = []
    root = ctx.workdir / "dg14"
    (root / "prompts" / "scripts").mkdir(parents=True)
    shutil.copytree(ROOT / "docs", root / "docs")
    for name in ("README.md", "README-HU.md"):
        shutil.copyfile(ROOT / name, root / name)
    shutil.copyfile(SCRIPTS / "plugin_loader.py", root / "prompts" / "scripts" / "plugin_loader.py")

    def dg14():
        r = script(ctx, "docs-tree-check.py", "--root", str(root), cwd=root)
        return [l.strip() for l in (r.stdout or "").splitlines() if "[DG14]" in l]

    if dg14():
        problems.append(f"DG14 on the copy of the real tree: {dg14()}")
    for lang in ("hu", "en"):
        p = root / "docs" / lang / "plugins.md"
        text = p.read_text(encoding="utf-8")
        text = re.sub(r"^\| `before_tasks` \|.*\n", "", text, count=1, flags=re.M)
        text = re.sub(r"(^\| `after_tasks` \|(?:[^|]*\|){5})[^|]*\|", r"\1 — |", text, count=1, flags=re.M)
        text = text.replace("| `after_merge` |", "| `after_mergee` |", 1)
        p.write_text(text, encoding="utf-8")
    lines = dg14()
    for lang in ("hu", "en"):
        mine = [l for l in lines if f"docs/{lang}/plugins.md" in l]
        if not any("hiányzik: before_tasks" in l for l in mine) or not any("after_tasks" in l and "üres" in l for l in mine) \
                or not any("katalóguson kívüli név: after_mergee" in l for l in mine):
            problems.append(f"{lang}: the DG14 lines of the wrong point reference: {mine}")
    return done(ctx, problems)


DD_DT_ROUND = "specs/cycle-01-x/test-report/dev-test/round-01"


def _dd_dev_test_folder(ctx):
    """The cycle end's fix loop (`dev-test` round folder): with a `ready` deploy the step always runs —
    even with the project's `no — <reason>` and the plan's `Telepítést érint: nem` —, with the bumped
    version (`--version`); `--dry-run` does not ask for confirmation either (`igen`); the failed dev test is `exit 1`,
    the attempt block is `FAIL`, no rollback."""
    problems = []
    root = _dd_project(ctx, devval="`no — kézzel teszteljük`", route="—", affected="nem — csak kód")
    r = _dd_run(ctx, root, DD_DT_ROUND, "--version", "1.2.4", "--dry-run")
    expect(r, 0, "DEV-DEPLOY: igen", "1.2.4", problems=problems, label="dev-test --dry-run")
    r = _dd_run(ctx, root, DD_DT_ROUND, "--version", "1.2.4")
    expect(r, 0, "VERDICT: PASS", problems=problems, label="dev-test folder, no section")
    if (root / "deployed.txt").read_text().strip() != "1.2.4":
        problems.append("dev-test folder: not the bumped version was installed")
    shutil.rmtree(root)
    root = _dd_project(ctx, tests=1)
    r = _dd_run(ctx, root, DD_DT_ROUND, "--version", "1.2.4")
    expect(r, 1, "VERDICT: FAIL", problems=problems, label="dev-test mappa, bukott dev-teszt")
    text = _dtr_text(root)
    if "**Eredmény:** `FAIL`" not in text or "## Kísérlet 1" not in text:
        problems.append("failed: the attempt block is not FAIL")
    if (root / DTR_DIR / "rollback.log").exists() or (root / DD_DT_ROUND / "dev-deploy" / "rollback.log").exists():
        problems.append("failed: a rollback ran during the loop")
    return done(ctx, problems)


def _dd_attempt_block(ctx):
    """The loop's dev deploy opens a new `## Kísérlet N` block in `dev-test-report.md` (after the cycle end's failed
    first attempt the 2nd), also writes the result into the folder's root (`results.json`, `deploy.log`), the
    round's `dev-deploy.md` points to the block; after the green block the cycle end's report gate
    (`report-gate-check.py --report-subdir test-report/dev-test`) and `--deploy-success` are green."""
    problems = []
    root = _dd_project(ctx, tests=1)
    table = ("| Teszt-kategória | Futtatási kategóriák | Eszköz | Riport-generáló parancs | Artefaktum a kör-mappában |\n"
             "|---|---|---|---|---|\n| E2E | e2e-remote | t.py | `python3 t.py` | `dev-test-report.md` |\n\n")
    conv = root / "conventions.md"
    conv.write_text(conv.read_text().replace("## Teszt-riportolás\n\nnincs előírás\n\n", RG_HEAD + table), encoding="utf-8")
    expect(_dtr_attempt(ctx, root), 0, "Kísérlet 1", problems=problems, label="the cycle end's first attempt")
    expect(_dtr_run(ctx, root), 1, problems=problems, label="the first attempt fails")
    (root / "t.py").write_text("print('3 passed')\nraise SystemExit(0)\n", encoding="utf-8")
    r = _dd_run(ctx, root, DD_DT_ROUND, "--version", "1.2.4")
    expect(r, 0, "VERDICT: PASS", problems=problems, label="a hurok dev deployja")
    text = _dtr_text(root)
    blocks = _dtr_blocks(text)
    if len(blocks) != 2 or "**Eredmény:** `PASS`" not in text or "**Kísérletek:** 2" not in text:
        problems.append(f"the loop's block: {len(blocks)} blocks, the header: {text[:300]!r}")
    for name in ("results.json", "deploy.log"):
        if not (root / DTR_DIR / name).is_file():
            problems.append(f"missing from the folder's root: {name}")
    md = (root / DD_DT_ROUND / "dev-deploy" / "dev-deploy.md").read_text(encoding="utf-8")
    if "2. kísérlet-blokkjában" not in md or "dev-test-report.md" not in md:
        problems.append("dev-deploy.md does not point to the attempt block")
    r = script(ctx, "report-gate-check.py", "conventions.md", "specs/cycle-01-x", "--report-subdir",
               "test-report/dev-test", cwd=root)
    expect(r, 0, problems=problems, label="the cycle end's report gate")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-success", "1.2.4", cwd=root)
    expect(r, 0, "DEPLOY_LAST_SUCCESS", problems=problems, label="--deploy-success")
    return done(ctx, problems)


def _dd_deploy_failure_no_rollback(ctx):
    """`--deploy-failure --no-rollback` (before the loop): the diagnostics run, no rollback, into the block
    the „visszaállítás a hurok megállásakor” line, the header `FAIL`, `exit 0`; without the switch (at the
    stop) the rollback runs."""
    problems = []
    root = _dd_project(ctx, tests=1)
    (root / "t.py").write_text("print('2 passed, 1 failed')\nraise SystemExit(1)\n", encoding="utf-8")
    _dtr_attempt(ctx, root)
    _dtr_run(ctx, root)
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-failure", DTR_DIR, "--no-rollback",
               cwd=root)
    expect(r, 0, "megállásakor", problems=problems, label="--no-rollback")
    if (root / DTR_DIR / "rollback.log").exists() or not (root / DTR_DIR / "diagnostics.log").is_file():
        problems.append("--no-rollback: a rollback ran, or there are no diagnostics")
    if "**Eredmény:** `FAIL`" not in _dtr_text(root):
        problems.append("--no-rollback: the header is not FAIL")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-failure", DTR_DIR, cwd=root)
    expect(r, 0, problems=problems, label="the stop's rollback")
    if not (root / DTR_DIR / "rollback.log").is_file():
        problems.append("no rollback.log at the stop")
    return done(ctx, problems)


def _vg_diff_deploy_drift(ctx):
    """The entry of `07` remeasures from the diff: the cycle branch changes a file on a `files` pattern
    (`deploy/values.yaml`), the plan says `Telepítést érint: nem` → `--stage start` stops with the drift path
    (`--can-open-drift`, `drift-check.py`); with `igen` and in the `dev-test` folder there is no such line."""
    problems = []
    root = _dd_project(ctx, affected="nem — csak kód", vcs=True)
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    (root / "deploy").mkdir()
    (root / "deploy" / "values.yaml").write_text("a: 1\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "x")
    r = script(ctx, "validate-gate-check.py", "specs/cycle-01-x", "--stage", "start", "--folder", "validate",
               "--conventions", "conventions.md", cwd=root)
    expect(r, 1, "deploy/values.yaml", "Telepítést érint", "--can-open-drift", "drift-check.py", problems=problems,
           label="nem + the diff falls on the pattern")
    r = script(ctx, "validate-gate-check.py", "specs/cycle-01-x", "--stage", "start", "--folder", "dev-test",
               "--conventions", "conventions.md", cwd=root)
    if "drift-check.py" in (r.stdout or ""):
        problems.append("dev-test folder: the drift line appeared")
    plan = root / "specs" / "cycle-01-x" / "plan.md"
    plan.write_text(plan.read_text().replace("nem — csak kód", "igen — a telepítési sablon"), encoding="utf-8")
    r = script(ctx, "validate-gate-check.py", "specs/cycle-01-x", "--stage", "start", "--folder", "validate",
               "--conventions", "conventions.md", cwd=root)
    if "drift-check.py" in (r.stdout or ""):
        problems.append("igen: the drift line appeared")
    return done(ctx, problems)


def _vg_dev_deploy_expected(ctx):
    """The closing gate (`--stage close`) also asks for the `dev-deploy` row from the full round of an installing cycle
    (per the decision of `--dev-deploy`): without it the category is missing; with the row (even an omission) not;
    with `no — <reason>` it does not expect it."""
    problems = []
    for devval, route, entries, want in (
            ("`yes`", "`all`", [{"kategoria": "unit", "status": "PASS"}], True),
            ("`yes`", "`all`", [{"kategoria": "unit", "status": "PASS"},
                                {"kategoria": "dev-deploy", "status": "PASS"}], False),
            ("`no — kézzel`", "—", [{"kategoria": "unit", "status": "PASS"}], False)):
        root = _dd_project(ctx, devval=devval, route=route)
        v = root / "specs" / "cycle-01-x" / "test-report" / "validate"
        (v / "round-01").mkdir(parents=True)
        (v / "validation-report.md").write_text(FR_REPORT, encoding="utf-8")
        (v / "round-01" / "results.json").write_text(json.dumps({"results": entries}), encoding="utf-8")
        r = script(ctx, "validate-gate-check.py", "specs/cycle-01-x", "--stage", "close", "--folder", "validate",
                   "--conventions", "conventions.md", cwd=root)
        missing = any("dev-deploy" in line and "✗" in line for line in (r.stdout or "").splitlines())
        if missing != want:
            problems.append(f"{devval} / {[e['kategoria'] for e in entries]}: dev-deploy absence {missing} (expected {want})"
                            f" — {(r.stdout or '')[-300:]}")
        shutil.rmtree(root)
    return done(ctx, problems)


def _dtr_attempts(ctx):
    """The dev test's report: without a block `--phase dev-test`, `--deploy-skip` and
    `--deploy-failure` are `exit 2` with the switch's name; after `--dev-test-attempt` the failed dev test
    (4 passed / 1 failed) is in the Dev-teszt section, with the failed item, the header `FAIL`;
    `--deploy-failure` writes the `Visszaállítás` line; the second attempt is a new block, the first byte-for-byte
    unchanged, the header `PASS`, the number of attempts 2; after a health-check failure (the dev test does not run)
    `--deploy-failure` writes into the third block, the header `FAIL`."""
    problems = []
    root = _dtr_project(ctx)
    for label, r in (("--phase dev-test", _dtr_run(ctx, root)),
                     ("--deploy-skip", script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-skip",
                                              "ok", "--deploy-dir", DTR_DIR, cwd=root)),
                     ("--deploy-failure", script(ctx, "run-tests.py", "--conventions", "conventions.md",
                                                 "--deploy-failure", DTR_DIR, cwd=root))):
        expect(r, 2, label, "--dev-test-attempt", problems=problems, label=f"without a block: {label}")
    expect(_dtr_attempt(ctx, root), 0, "Kísérlet 1", problems=problems, label="the first attempt")
    expect(_dtr_run(ctx, root), 1, problems=problems, label="failed dev test")
    text = _dtr_text(root)
    for needle in ("# Dev-teszt riport — cycle-01-x", "**Eredmény:** `FAIL`", "**Kísérletek:** 1",
                   "## Kísérlet 1 — ", " — FAIL", "### Dev-teszt", "`e2e-remote` (remote (dev01)) — 4 passed / 1 failed",
                   "Kilépő kód: `1`", "[`results.json`](results.json)"):
        if needle not in text:
            problems.append(f"failed dev test: missing from the report: {needle!r}")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-failure", DTR_DIR, cwd=root)
    expect(r, 0, problems=problems, label="the rollback")
    text = _dtr_text(root)
    if "### Visszaállítás" not in text or "[`rollback.log`](rollback.log)" not in text:
        problems.append("no Visszaállítás line after --deploy-failure")
    first = _dtr_blocks(text)[0]
    _dtr_tests(root, 0, "5 passed")
    expect(_dtr_attempt(ctx, root), 0, "Kísérlet 2", problems=problems, label="the second attempt")
    expect(_dtr_run(ctx, root), 0, problems=problems, label="green dev test")
    text = _dtr_text(root)
    blocks = _dtr_blocks(text)
    if len(blocks) != 2 or blocks[0].rstrip("\n") != first.rstrip("\n"):
        problems.append("after the second attempt the first block changed (or there are not two blocks)")
    if "**Eredmény:** `PASS`" not in text or "**Kísérletek:** 2" not in text or "5 passed / 0 failed" not in blocks[-1]:
        problems.append("the second attempt: the header is not PASS / 2, or the section is not the green run's")
    expect(_dtr_attempt(ctx, root), 0, "Kísérlet 3", problems=problems, label="the third attempt")
    expect(script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-failure", DTR_DIR, cwd=root), 0,
           problems=problems, label="health-check failure")
    text = _dtr_text(root)
    blocks = _dtr_blocks(text)
    if "**Eredmény:** `FAIL`" not in text or "### Visszaállítás" not in blocks[-1] or not blocks[-1].split("\n")[0].endswith("FAIL"):
        problems.append("health-check failure: the header is not FAIL, or the third block has no Visszaállítás")
    return done(ctx, problems)


def _dtr_exit_codes(ctx):
    """The Dev-teszt section for a dev test that does not run: `exit 3` (local category) → the exit code and the
    error line, without a count; the rerun fixed in place writes the section into the same block,
    overwriting the error line; with the quick-flow field `Dev-teszt kategóriák: nincs — <reason>`
    (without `--only`) „nincs mit futtatni” — not even the project table's permanent `dev-test` row runs —, one
    line with the plan's reason, the header `kihagyva`."""
    problems = []
    root = _dtr_project(ctx, 0, "3 passed")
    conv = root / "conventions.md"
    good = conv.read_text(encoding="utf-8")
    conv.write_text(good.replace("| remote (dev01) | dev-test |", "| lokális | dev-test |"), encoding="utf-8")
    _dtr_attempt(ctx, root)
    expect(_dtr_run(ctx, root), 3, problems=problems, label="local category")
    text = _dtr_text(root)
    if "Kilépő kód: `3` — " not in text or "passed /" in text:
        problems.append("exit 3: no exit code and error line in the section, or a count stands in it")
    conv.write_text(good, encoding="utf-8")
    expect(_dtr_run(ctx, root), 0, problems=problems, label="the rerun after the fix")
    blocks = _dtr_blocks(_dtr_text(root))
    if len(blocks) != 1 or blocks[0].count("### Dev-teszt") != 1 or "Kilépő kód: `3`" in blocks[0]:
        problems.append("the rerun did not write into the same block, or the error line remained")
    shutil.rmtree(root)
    root = project(ctx, _dt_conv(_dt_row("unit", "lokális", "validate")
                                 + "| e2e-remote | nehéz | — | `python3 -c \"raise SystemExit(1)\"` | — | text | — "
                                   "| remote (dev01) | dev-test |\n"), vcs=False, cycle="cycle-01-x")
    (root / "specs" / "cycle-01-x" / "spec-plan.md").write_text(
        "# Spec\n\n**Dev-teszt kategóriák:** nincs — a ciklus csak egy könyvtár\n", encoding="utf-8")
    _dtr_attempt(ctx, root)
    expect(_dtr_run(ctx, root), 0, problems=problems, label="nothing to run")
    text = _dtr_text(root)
    if "a ciklus csak egy könyvtár" not in text or "**Eredmény:** `kihagyva`" not in text:
        problems.append("nothing to run: no plan reason, or the header is not kihagyva")
    return done(ctx, problems)


def _dtr_deploy_skip_gate(ctx):
    """Skipping the deploy: the line of `--deploy-skip` goes into the last attempt block; the report gate
    (`--report-subdir test-report/dev-test`) recognizes the skip; an old `deploy-log.md` next to it
    (holding a skip mark without a reason) does not fail, and is not read."""
    problems = []
    root = _rg_project(ctx)
    _rg_round(root, "dev-test", {"rest-e2e-remote": "PASS", "unit": "NOT_RUN"},
              {"e2e-report.html": "<html>dev 1</html>",
               "deploy-log.md": "# régi\n\n| x | y <!-- deploy-skip --> |\n"})
    r = _rg(ctx, root, "dev-test")
    expect(r, 0, problems=problems, label="only the old file")
    if "a deploy kimaradt" in (r.stdout or ""):
        problems.append("the gate read the skip from the old file")
    _dtr_attempt(ctx, root)
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-skip", "a ciklus maga telepít",
               "--deploy-dir", DTR_DIR, cwd=root)
    expect(r, 0, problems=problems, label="--deploy-skip")
    blocks = _dtr_blocks(_dtr_text(root))
    if not blocks or "<!-- deploy-skip -->" not in blocks[-1] or "a ciklus maga telepít" not in blocks[-1]:
        problems.append("the skip's line is not in the last block")
    expect(_rg(ctx, root, "dev-test"), 0, "a deploy kimaradt (dev-test-report.md", problems=problems,
           label="the gate with the skip")
    return done(ctx, problems)


FV_DESC = ("# Sikertelen validálás {n:02d} — cycle-01-x\n\n**Státusz:** {status}\n**Ellenőrzés:** a dev-teszt\n"
           "**Javasolt fázis:** {phase}\n**Kiváltó ok:** `ellenőrzött` — {cause}\n\n## Mi bukott\n\nx\n")
FV_TEMPLATE_PHASE = "nincs — környezeti hiba vagy a drift-korlát, ember dönt"


def _fv_write(root, n, phase, status="Nyitott", cause="a Keycloak nem érhető el"):
    d = root / DTR_DIR
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"failed-validation-{n:02d}.md"
    path.write_text(FV_DESC.format(n=n, status=status, phase=phase, cause=cause), encoding="utf-8")
    return path


def _fv_env_open(ctx):
    """`failed-validation.py env-open`: the open description with the highest number that states an environment error
    → `exit 0` with the path and the `Kiváltó ok` line (in Hungarian and in English too); a code-error, closed,
    missing one, `nincs — drift-korlát`, the template's unfilled value, and after the environment one a newer
    code-error description → `exit 1`."""
    problems = []
    cases = (
        ("environment", [("nincs — környezeti hiba", "Nyitott")], 0),
        ("english", [("none — environment error", "Nyitott")], 0),
        ("code error", [("`06`", "Nyitott")], 1),
        ("closed", [("nincs — környezeti hiba", "Lezárva")], 1),
        ("no description", [], 1),
        ("drift limit", [("nincs — drift-korlát", "Nyitott")], 1),
        ("the template's value", [(FV_TEMPLATE_PHASE, "Nyitott")], 1),
        ("environment, then code error", [("nincs — környezeti hiba", "Nyitott"), ("`06`", "Nyitott")], 1),
    )
    for label, descs, code in cases:
        if (ctx.workdir / "proj").exists():
            shutil.rmtree(ctx.workdir / "proj")
        root = project(ctx, conventions(), vcs=False, cycle="cycle-01-x")
        (root / DTR_DIR).mkdir(parents=True, exist_ok=True)
        for i, (phase, status) in enumerate(descs, 1):
            _fv_write(root, i, phase, status)
        r = script(ctx, "failed-validation.py", "env-open", "specs/cycle-01-x", "--folder", "dev-test", cwd=root)
        needles = ("failed-validation-01.md", "Kiváltó ok:", "a Keycloak nem érhető el") if code == 0 else ("NINCS:",)
        expect(r, code, *needles, problems=problems, label=label)
    return done(ctx, problems)


def _fv_close_user_skip(ctx):
    """`failed-validation.py close --user-skip`: the closing line states the skip and the reason; the
    rerun skips the closed description (`exit 0`, the file unchanged); an empty reason is `exit 2`."""
    problems = []
    root = project(ctx, conventions(), vcs=False, cycle="cycle-01-x")
    path = _fv_write(root, 1, "nincs — környezeti hiba")
    close = lambda reason: script(ctx, "failed-validation.py", "close", "specs/cycle-01-x", "--folder", "dev-test",  # noqa: E731
                                  "--timestamp", "2026-10-21 10:00", "--user-skip", reason, cwd=root)
    expect(close(""), 2, problems=problems, label="empty reason")
    expect(close("a Keycloak nem javítható időben"), 0, problems=problems, label="the skip")
    text = path.read_text(encoding="utf-8")
    want = "**Lezárta:** a dev-teszt a Felhasználó döntésére kimaradt — a Keycloak nem javítható időben — 2026-10-21 10:00"
    if "**Státusz:** Lezárva" not in text or want not in text:
        problems.append("the closing line does not state the skip and the reason")
    expect(close("a Keycloak nem javítható időben"), 0, problems=problems, label="rerun")
    if path.read_text(encoding="utf-8") != text:
        problems.append("the rerun changed the closed description")
    return done(ctx, problems)


def _pcl_stop_kinds(ctx):
    """`phase-close.py --phase 09 --result stop`: the command from the failure description's `Javasolt fázis` field, in the
    order of the shared `doc_parsers.fv_phase_kind` — `06` → `/as-implement`, `08` → `/as-doc-sync`,
    `drift-NN` and the drift limit → no command, environment error → the cycle end again; the template's unfilled
    („környezeti hiba vagy a drift-korlát”) value is not an environment one."""
    problems = []
    root = project(ctx, conventions(), vcs=False, cycle="cycle-01-x")
    want = (("`06`", "/as-implement input:", None), ("`08`", "/as-doc-sync input:", None),
            ("`drift-02`", "Nincs folytató parancs", "/as-merge-deploy-test"),
            ("nincs — drift-korlát", None, "/as-merge-deploy-test"),
            ("nincs — környezeti hiba", "/as-merge-deploy-test", None),
            (FV_TEMPLATE_PHASE, None, "/as-merge-deploy-test"))
    for i, (phase, has, lacks) in enumerate(want, 1):
        path = _fv_write(root, i, phase)
        r = script(ctx, "phase-close.py", "--phase", "09", "--result", "stop", "--cycle", "specs/cycle-01-x",
                   "--failure-description", path.relative_to(root).as_posix(), cwd=root)
        out = (r.stdout or "") + (r.stderr or "")
        if r.returncode != 0 or (has and has not in out) or (lacks and lacks in out):
            problems.append(f"{phase}: rc={r.returncode}, expected: {has or '—'}, forbidden: {lacks or '—'} — {out[-300:]}")
    return done(ctx, problems)


def _dtr_user_skip(ctx):
    """`run-tests.py --dev-test-attempt … --user-skip "<reason>"`: without the condition (an open environment
    failure description) and with an empty reason `exit 2`, the report does not change; with the condition a new block with the
    skip's line and the `<!-- user-skip -->` marker, the header `kihagyva — <reason>`,
    `DEPLOY_LAST_SUCCESS` is not written; at the marked block the report gate does not ask for the dev test's artifacts
    (it prints the reason), without the failure description it fails; with a last block without a marker its today's path."""
    problems = []
    root = _dtr_project(ctx)
    skip = lambda reason: script(ctx, "run-tests.py", "--conventions", "conventions.md", "--dev-test-attempt",  # noqa: E731
                                 DTR_DIR, "--user-skip", reason, cwd=root)
    gate = lambda: script(ctx, "report-gate-check.py", "conventions.md", "specs/cycle-01-x",  # noqa: E731
                          "--report-subdir", "test-report/dev-test", cwd=root)
    expect(skip("a Keycloak nem javítható időben"), 2, "env-open", problems=problems, label="without a failure description")
    _fv_write(root, 1, "`06`")
    expect(skip("a Keycloak nem javítható időben"), 2, problems=problems, label="with a code error")
    if (root / DTR_DIR / "dev-test-report.md").exists():
        problems.append("--user-skip without the condition wrote a report")
    _fv_write(root, 2, "nincs — környezeti hiba")
    expect(skip("  "), 2, problems=problems, label="empty reason")
    no_gate = gate()
    expect(skip("a Keycloak nem javítható időben"), 0, "Kísérlet 1", problems=problems, label="the skip")
    text = _dtr_text(root)
    block = _dtr_blocks(text)[-1] if _dtr_blocks(text) else ""
    for needle in ("<!-- user-skip -->", "[`failed-validation-02.md`](failed-validation-02.md)",
                   "Kihagyás oka: a Keycloak nem javítható időben", "Kiváltó ok:"):
        if needle not in block:
            problems.append(f"missing from the skip's block: {needle!r}")
    if "**Eredmény:** `kihagyva — a Keycloak nem javítható időben`" not in text:
        problems.append("the header is not `kihagyva — <reason>`")
    if (root / ".alespec-env" / "deploy.env").exists():
        problems.append("--user-skip wrote DEPLOY_LAST_SUCCESS")
    expect(gate(), 0, "a Felhasználó döntésére kimaradt", "a Keycloak nem javítható időben", problems=problems,
           label="the gate with the skip")
    (root / DTR_DIR / "failed-validation-02.md").unlink()
    expect(gate(), 1, "hibaleírás", problems=problems, label="the gate without the failure description")
    _dtr_attempt(ctx, root)
    r = gate()
    if "Felhasználó döntésére" in (r.stdout or "") or r.returncode != no_gate.returncode:
        problems.append("last block without a marker: the gate did not go its today's path")
    return done(ctx, problems)


RG_ISSUE_TABLE = ("| Teszt-kategória | Eszköz | Riport-generáló parancs | Artefaktum | Fázis |\n|---|---|---|---|---|\n"
                  "| Unit | Gradle (JUnit 5) | `./gradlew test` | `build/reports/tests/test/` | validate |\n"
                  "| E2E | pytest | `pytest e2e --html=e2e-report.html` | `e2e-report.html` | dev-test |\n\n")


def _rg_header(ctx):
    """The hand-extended five-column table (`… | Artefaktum | Fázis`) is not a silent misreading:
    `exit 2` with the found and the expected header, with the `frissítés` command — even with marker `4`."""
    root = _rg_project(ctx, table=RG_ISSUE_TABLE)
    _rg_round(root, "dev-test", {"rest-e2e-remote": "PASS"}, {"e2e-report.html": "<html>e</html>"})
    r = _rg(ctx, root, "dev-test")
    problems = []
    expect(r, 2, "Eszköz | Riport-generáló parancs | Artefaktum | Fázis", "Futtatási kategóriák",
           "/as-project-setup frissítés", problems=problems, label="the project's table with a Fázis column")
    r = _rg(ctx, _rg_project(ctx, table=RG_OLD_TABLE, marker=3), "dev-test")
    expect(r, 2, "régi alakú", "/as-project-setup frissítés", problems=problems, label="the four-column table's text")
    if "nem a várt alakú" in (r.stdout + r.stderr):
        problems.append("the four-column table got the header error, not the old table's text")
    return done(ctx, problems)


def _rg_pipes(ctx):
    """The cell border: an unescaped `||` (`… || cp -r …`) is `exit 2` with the row; a cell with `\\|` is one
    cell, and passes."""
    bad = RG_TABLE.replace("| `coverage html` |", "| `coverage html || cp -r htmlcov coverage` |")
    root = _rg_project(ctx, table=bad)
    _rg_round(root, "dev-test", {"rest-e2e-remote": "PASS", "unit": "NOT_RUN"}, {"e2e-report.html": "<html>e</html>"})
    r = _rg(ctx, root, "dev-test")
    problems = []
    expect(r, 2, "coverage html || cp -r htmlcov coverage", "\\|", problems=problems, label="unescaped ||")
    shutil.rmtree(root)
    ok = RG_TABLE.replace("| `coverage html` |", "| `coverage html \\|\\| cp -r htmlcov coverage` |")
    root = _rg_project(ctx, table=ok)
    _rg_round(root, "dev-test", {"rest-e2e-remote": "PASS", "unit": "NOT_RUN"}, {"e2e-report.html": "<html>e</html>"})
    expect(_rg(ctx, root, "dev-test"), 0, "e2e-report.html", problems=problems, label="escaped \\|\\|")
    return done(ctx, problems)


def _wts_alespec_docs(ctx):
    """`worktree-setup.py` copies the gitignored `.alespec-docs/` (the install's product) into the
    linked worktree — `/as-help` reads from there."""
    files = {".gitignore": ".alespec-docs/*\n", ".alespec-docs/README.md": "# docs\n",
             ".alespec-docs/full-flow.md": "# folyamat\n"}
    root = project(ctx, conventions(), files=files)
    wt = ctx.workdir / "wt"
    git(root, "worktree", "add", "-q", "-b", "feature/cycle-02-y", str(wt))
    problems = []
    if (wt / ".alespec-docs").exists():
        problems.append("the gitignored .alespec-docs/ is already there from git — the probe does not measure")
    r = script(ctx, "worktree-setup.py", str(wt), cwd=root)
    expect(r, 0, problems=problems, label="worktree-setup")
    for rel in (".alespec-docs/README.md", ".alespec-docs/full-flow.md"):
        if not (wt / rel).is_file():
            problems.append(f"missing from the worktree: {rel}")
    if git(wt, "status", "--porcelain").stdout.strip():
        problems.append(f"the worktree's working tree is not clean: {git(wt, 'status', '--porcelain').stdout.strip()[:200]}")
    return done(ctx, problems)


def _pl_project_owned(ctx):
    """`.alespec-plugins/` is the project's code (the instances: `<NN>-<name>/config.json`):
    `review-diff.py` takes it into the cycle's diff (`.alespec-env/` is left out), a change in it by the validation's fix
    round is a violation in `write-scope-check.py` (`VALIDATE_DENY`)."""
    problems = []
    cfg = ".alespec-plugins/instance/01-lint/config.json"
    files = {cfg: '{"plugin": "command", "enabled": true}\n', ".alespec-env/x.env": "X=1\n"}
    root = project(ctx, conventions(), files=files, branch="feature/cycle-01-x", cycle="cycle-01-x")
    for rel, text in {cfg: '{"plugin": "command", "enabled": false}\n', ".alespec-env/x.env": "X=2\n"}.items():
        (root / rel).write_text(text, encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 06-implement")
    r = script(ctx, "review-diff.py", "--target", "main", "--out", RDF_OUT, cwd=root)
    expect(r, 0, problems=problems, label="review-diff")
    heads = _rdf_heads((root / RDF_OUT).read_text(encoding="utf-8")) if (root / RDF_OUT).is_file() else []
    if heads != [cfg]:
        problems.append(f"review-diff: the diff's files are {heads}")
    snap = "specs/cycle-01-x/test-report/validate/round-01/scope-before.json"
    r = script(ctx, "write-scope-check.py", "specs/cycle-01-x", "--snapshot", snap, cwd=root)
    expect(r, 0, problems=problems, label="--snapshot")
    (root / cfg).write_text('{"plugin": "command", "enabled": true, "run": []}\n', encoding="utf-8")
    r = script(ctx, "write-scope-check.py", "specs/cycle-01-x", "--compare", snap, cwd=root)
    expect(r, 1, "VERDICT: OUTSIDE", cfg, problems=problems, label="--compare (VALIDATE_DENY)")
    return done(ctx, problems)


def _install_plugin_marked_forms(ctx):
    """improve-list36 — Windows PowerShell 5.1 drops the empty argument for a native program:
    `--marked ""` became `--marked` there, and the arrow picker showed the usage error instead of the plugin
    list. The helper accepts both the `--marked=a,b` form and `--marked` without a value;
    `install-plugin.ps1` gives the joined form, and sets the console output to UTF-8 for the run."""
    from . import layout
    from .matrix import Combo
    problems = []
    root = ctx.workdir / "proj"
    root.mkdir(parents=True, exist_ok=True)
    res = layout.install(Combo("claude", "en", "en"), root)
    if res.returncode != 0:
        return done(ctx, [f"the install failed: {res.stderr[-300:]}"])
    helper = [sys.executable, str(SCRIPTS / "install-helper.py"), "--plugin", "list", str(ROOT), str(root)]
    for extra in (["--marked=", "--cursor", "2"], ["--marked", "--cursor", "2"], ["--marked"],
                  ["--marked=semgrep,zap"], ["--marked", "semgrep", "--cursor", "1"]):
        r = ctx.run(helper + extra, stdin_devnull=True, timeout=120)
        if r.returncode != 0 or "Usage" in r.stdout + r.stderr or "semgrep" not in r.stdout:
            problems.append(f"list {' '.join(extra)}: rc={r.returncode} {(r.stdout + r.stderr)[-200:]}")
    ps1 = (ROOT / "install-plugin.ps1").read_text(encoding="utf-8-sig")
    if '"--marked", (' in ps1 or '"--marked=$(' not in ps1:
        problems.append("install-plugin.ps1 passes the value of --marked as a separate argument (PS 5.1 drops the empty one)")
    if "OutputEncoding" not in ps1:
        problems.append("install-plugin.ps1 does not set the console output to UTF-8")
    return done(ctx, problems)


# ── install-helper --history — the installs on the machine ───────────────────────────────────

def _hist(ctx, hist, *args, env=None):
    """`install-helper.py --history <args>` with the given list file (the list switched on)."""
    full_env = dict(os.environ, ALESPEC_NO_HISTORY="", NO_COLOR="1")
    full_env.update(env or {})
    cmd, rest = args[0], args[1:]
    return ctx.run([sys.executable, str(SCRIPTS / "install-helper.py"), "--history", cmd, str(hist), *rest],
                   env=full_env, stdin_devnull=True, timeout=600)


def _hist_projects(ctx):
    """Two installed projects and an old (file-list-less) log in the work folder: `p1` claude
    (training) + codex, `p2` cursor centralized, with a rule-based close (`none`), `p3` old."""
    from . import layout
    from .matrix import Combo
    p1, p2, p3 = (ctx.workdir / n for n in ("p1", "p2", "p3"))
    for p in (p1, p2, p3):
        p.mkdir(parents=True, exist_ok=True)
    for combo, dest, extra in ((Combo("claude", "hu", "hu"), p1, ("--training-mode",)),
                               (Combo("codex", "en", "en"), p1, ()),
                               (Combo("cursor", "en", "en"), p2,
                                ("--sdd-mode", "centralized", "--ci-agent", "none", "--git-provider", "github"))):
        res = layout.install(combo, dest, extra_args=extra)
        if res.returncode != 0:
            raise RuntimeError(f"the install failed ({combo.key}): {(res.stdout + res.stderr)[-300:]}")
    (p3 / ".claude").mkdir()
    (p3 / ".claude/alespec-install.json").write_text("{}", encoding="utf-8")
    return p1, p2, p3


def _history_forms(ctx):
    """The list: the old `LAST_PROJECT_PATH=` form becomes the new form on the first write (`PROJECT=` lines,
    `LAST=`), without repetition; with `ALESPEC_NO_HISTORY=1` it neither reads nor writes; `forget`
    removes only the project without an agent."""
    problems = []
    hist = ctx.workdir / "history"
    a, b = ctx.workdir / "a", ctx.workdir / "b"
    a.mkdir(); b.mkdir()
    hist.write_text(f"# régi\nLAST_PROJECT_PATH={a}\nLAST_PLATFORM=claude\n", encoding="utf-8")
    r = _hist(ctx, hist, "last")
    if r.stdout.strip() != str(a):
        problems.append(f"last from the old form: {r.stdout!r}")
    _hist(ctx, hist, "add", str(b))
    _hist(ctx, hist, "add", str(a))
    lines = hist.read_text(encoding="utf-8").splitlines()
    if [l for l in lines if l.startswith("PROJECT=")] != [f"PROJECT={a}", f"PROJECT={b}"] \
            or f"LAST={a}" not in lines or any(l.startswith("LAST_PROJECT_PATH=") for l in lines):
        problems.append(f"the new form: {lines}")
    before = hist.read_bytes()
    r = _hist(ctx, hist, "add", str(ctx.workdir / "c"), env={"ALESPEC_NO_HISTORY": "1"})
    r2 = _hist(ctx, hist, "last", env={"ALESPEC_NO_HISTORY": "1"})
    if hist.read_bytes() != before or r2.stdout.strip():
        problems.append("ALESPEC_NO_HISTORY=1: wrote or read")
    (b / ".claude").mkdir()
    (b / ".claude/alespec-install.json").write_text("{}", encoding="utf-8")
    _hist(ctx, hist, "forget", str(b))
    if f"PROJECT={b}" not in hist.read_text(encoding="utf-8"):
        problems.append("forget: removed the project that has an agent")
    _hist(ctx, hist, "forget", str(a))
    text = hist.read_text(encoding="utf-8")
    if f"PROJECT={a}" in text or f"LAST={b}" not in text:
        problems.append(f"forget: the project without an agent remained, or the last one did not move: {text}")
    return done(ctx, problems)


def _history_discover(ctx):
    """The discovery: in the rows the platform, the version and the settings (training mode, local CI / remote
    CI with no alespec, the languages); the old log cannot be ticked, with its text; a deleted path once
    `-> deleted`, then removed; a version newer than the source marked, not ticked by default; the tick
    per project, `all`, per agent; choosing point 3 and the agent's settings."""
    import json
    problems = []
    try:
        p1, p2, p3 = _hist_projects(ctx)
    except RuntimeError as exc:
        return done(ctx, [str(exc)])
    gone = ctx.workdir / "gone"
    hist = ctx.workdir / "history"
    hist.write_text("".join(f"PROJECT={p}\n" for p in (p1, p2, p3, gone)) + f"LAST={gone}\n", encoding="utf-8")
    reg = p2 / ".cursor/alespec-install.json"
    d = json.loads(reg.read_text(encoding="utf-8"))
    d.update(version="v99.0.0", base_version="v99.0.0", commits_since=0)
    reg.write_text(json.dumps(d), encoding="utf-8")
    r = _hist(ctx, hist, "scan", str(ROOT))
    expect(r, 0, f"{gone}: -> deleted", "HISTORY live=3", problems=problems, label="scan")
    r = _hist(ctx, hist, "scan", str(ROOT))
    if "deleted" in r.stdout or str(gone) in hist.read_text(encoding="utf-8"):
        problems.append("the deleted path appeared a second time, or stayed on the list")
    r = _hist(ctx, hist, "rows", str(ROOT), "--mode", "update")
    expect(r, 0, "ROWS n=8 marked=1.1,1.2", problems=problems, label="rows (the newer one is not ticked)")
    r = _hist(ctx, hist, "draw", str(ROOT), "--mode", "update", "--cursor", "1")
    expect(r, 0, "Every agent in every folder keeps its ale-spec installation settings.",
           "[ ] all", "[x] /", "training mode · local CI · project: hu · prompts: hu",
           "remote CI with no alespec", "newer than the source: v99.0.0 >",
           "old installation, its settings are unknown — reinstall it once with option 3",
           problems=problems, label="draw")
    for row, marked, want in ((2, "1.1,1.2", "MARKED \n"), (1, "1.1", "MARKED 1.1,1.2,2.1\n"),
                              (3, "", "MARKED 1.1\n")):
        r = _hist(ctx, hist, "toggle", str(ROOT), "--mode", "update", f"--marked={marked}", "--row", str(row))
        if not r.stdout.startswith(want):
            problems.append(f"toggle sor {row} ({marked}): {r.stdout!r}")
    r = _hist(ctx, hist, "toggle", str(ROOT), "--mode", "update", "--marked=", "--row", "8")
    expect(r, 0, "MSG", "old installation", problems=problems, label="toggle old")
    # Point 2's question before the start: the ticked training agents are listed, the others are not.
    r = _hist(ctx, hist, "training", str(ROOT), "--marked=1.1,1.2,2.1")
    if f"TRAINING {p1} · " not in r.stdout or str(p2) in r.stdout:
        problems.append(f"training: the ticked training agents: {r.stdout!r}")
    r = _hist(ctx, hist, "training", str(ROOT), "--marked=2.1")
    if r.stdout.strip():
        problems.append(f"training without a training agent ticked: {r.stdout!r}")
    # Point 3: the cursor stops only on the agents and the last row, never on a project header.
    r = _hist(ctx, hist, "rows", str(ROOT), "--mode", "select")
    expect(r, 0, "ROWS n=5 ", problems=problems, label="rows select (agents + the path row)")
    r = _hist(ctx, hist, "pick", str(ROOT), "--row", "3")
    expect(r, 0, f"PICK path={p2}\tplatform=cursor", problems=problems, label="pick agent")
    r = _hist(ctx, hist, "pick", str(ROOT), "--row", "5")
    expect(r, 0, "PICK path=\n", problems=problems, label="pick path row")
    for cur, want in (("1", "claude: "), ("5", "not on the list — I'll enter the project path")):
        r = _hist(ctx, hist, "draw", str(ROOT), "--mode", "select", "--cursor", cur)
        hit = [l for l in r.stdout.splitlines() if "❯" in l]
        if len(hit) != 1 or want not in hit[0]:
            problems.append(f"draw select cursor {cur}: the cursor row is {hit!r}, expected {want!r}")
    r = _hist(ctx, hist, "settings", str(ROOT), str(p2), "cursor")
    expect(r, 0, "SDD_MODE=centralized", "CI_AGENT=none", "GIT_PROVIDER=github", problems=problems,
           label="settings centralized")
    r = _hist(ctx, hist, "settings", str(ROOT), str(p1), "claude")
    expect(r, 0, "PROMPT_LANG=hu", "TRAINING=1", "SDD_MODE=isolated", problems=problems, label="settings training")
    return done(ctx, problems)


def _history_update(ctx):
    """The bulk update: every updatable agent with its own settings (the log's settings fields
    unchanged, the training mode stays); an agent with locally modified framework files is skipped
    (`conflict — run option 3`), so are the old log and a version newer than the source, with a summary, `exit 1`;
    `--path` only that project; with marks only the ticked one."""
    import json
    problems = []
    try:
        p1, p2, p3 = _hist_projects(ctx)
    except RuntimeError as exc:
        return done(ctx, [str(exc)])
    hist = ctx.workdir / "history"
    hist.write_text("".join(f"PROJECT={p}\n" for p in (p1, p2, p3)) + f"LAST={p3}\n", encoding="utf-8")
    keys = ("platform", "prompt_lang", "project_lang", "git_provider", "docs_base_url", "training_mode")

    def snap(path):
        d = json.loads(path.read_text(encoding="utf-8"))
        return {k: d.get(k) for k in keys}, d.get("installed_at")

    before = {rel: snap(p1 / rel) for rel in (".claude/alespec-install.json", ".codex/alespec-install.json")}
    before_p2 = snap(p2 / ".cursor/alespec-install.json")
    agent = sorted((p1 / ".codex/agents").iterdir())[0]
    agent.write_text(agent.read_text(encoding="utf-8") + "\n# helyben\n", encoding="utf-8")
    import time
    time.sleep(1.1)
    r = _hist(ctx, hist, "update", str(ROOT))
    expect(r, 1, "2 updated, 2 skipped", f"{p1} · codex: conflict — run option 3",
           f"{p3} · claude: old installation", problems=problems, label="update minden")
    now = snap(p1 / ".claude/alespec-install.json")
    if now[0] != before[".claude/alespec-install.json"][0] or now[1] == before[".claude/alespec-install.json"][1]:
        problems.append(f"claude: the setting changed or was not updated: {now} / {before['.claude/alespec-install.json']}")
    if now[0].get("training_mode") is not True:
        problems.append("the training mode was lost")
    if snap(p1 / ".codex/alespec-install.json")[1] != before[".codex/alespec-install.json"][1]:
        problems.append("the conflicting codex was updated anyway")
    if snap(p2 / ".cursor/alespec-install.json")[0] != before_p2[0] or not (p2 / ".ci/README.md").is_file():
        problems.append("the centralized cursor's setting or the .ci/ README changed")
    r = _hist(ctx, hist, "update", str(ROOT), "--path", str(p2))
    expect(r, 0, "1 updated, 0 skipped", problems=problems, label="update --path")
    if str(p1) in r.stdout:
        problems.append("with --path it touched another project too")
    r = _hist(ctx, hist, "update", str(ROOT), "--marked=2.1")
    expect(r, 0, "1 updated, 0 skipped", problems=problems, label="update with marks")
    return done(ctx, problems)


def _history_real_file(ctx):
    """The tests do not write the real repo's `history`: the runner sets `ALESPEC_NO_HISTORY=1`, and
    an install with `--path` from the real source neither creates nor changes the file."""
    from . import layout
    from .matrix import Combo
    problems = []
    if os.environ.get("ALESPEC_NO_HISTORY") != "1":
        problems.append("the runner does not set ALESPEC_NO_HISTORY=1")
    real = ROOT / "history"
    before = real.read_bytes() if real.is_file() else None
    dest = ctx.workdir / "proj"
    dest.mkdir()
    res = layout.install(Combo("claude", "en", "en"), dest)
    if res.returncode != 0:
        problems.append(f"the install failed: {res.stderr[-300:]}")
    after = real.read_bytes() if real.is_file() else None
    if after != before:
        problems.append("the real history changed")
    return done(ctx, problems)


def _install_plugins_upgrade(ctx):
    """The framework's installer brings only the base three of the plugin code (`agent`, `mcp`,
    `sonar-local`, without an instance), writing them into the `plugins` field of the registry;
    the core of `install-plugin` (`install-helper.py --plugin`) installs another one and removes
    one; the reinstall keeps the registry's plugins (the removed one does not come
    back), and removes the old install's `sonar_common.py` / `sonar-gate.py` script — it
    stood in the registry, the framework no longer ships it; the first install already creates the
    `.alespec-plugins/` folder with the README (without an instance), with the text of the new (instance)
    model; for code with an instance neither the reinstall nor the `install-plugin` update writes
    a self-test warning."""
    import hashlib
    from . import layout
    from .matrix import Combo
    problems = []
    root = ctx.workdir / "proj"
    root.mkdir(parents=True, exist_ok=True)
    combo = Combo("claude", "hu", "hu")
    res = layout.install(combo, root)
    if res.returncode != 0:
        return done(ctx, [f"the first install failed: {res.stderr[-300:]}"])
    sdir = root / ".claude" / "scripts"
    reg_path = root / ".claude" / "alespec-install.json"

    def installed():
        # the code is the project's, shared by every agent: `.alespec-plugins/src/`
        src = root / ".alespec-plugins" / "src"
        return sorted(d.name for d in src.iterdir() if d.is_dir()) if src.is_dir() else []

    def registered():
        return sorted(json.loads(reg_path.read_text(encoding="utf-8")).get("plugins") or {})

    if installed() != ["agent", "command", "mcp", "sonar-local"] or registered() != installed():
        problems.append(f"the first install's plugins: {installed()}, registered: {registered()}")
    if (sdir / "plugins").exists():
        problems.append("plugin code next to the scripts (it belongs in .alespec-plugins/src/)")
    if sorted(x.name for x in (root / ".alespec-plugins").iterdir()) != ["README.md", "src"]:
        problems.append("the installer wrote something besides the README into the .alespec-plugins/ folder (or the README is missing)")
    helper = [sys.executable, str(SCRIPTS / "install-helper.py"), "--plugin"]
    # a base plugin cannot be uninstalled; a non-base one can (and does not come back on reinstall)
    r = ctx.run(helper + ["uninstall", str(ROOT), str(root), "sonar-local"], stdin_devnull=True, timeout=120)
    if r.returncode == 0 or "base plugin" not in r.stdout + r.stderr:
        problems.append(f"--plugin uninstall of the base sonar-local was not refused: {(r.stdout + r.stderr)[-240:]}")
    for args in (["install", str(ROOT), str(root), "semgrep", "webhook"],
                 ["uninstall", str(ROOT), str(root), "webhook"]):
        r = ctx.run(helper + args, stdin_devnull=True, timeout=120)
        if r.returncode != 0:
            problems.append(f"--plugin {args[0]}: rc={r.returncode} — {(r.stdout + r.stderr)[-240:]}")
    reg = json.loads(reg_path.read_text(encoding="utf-8"))
    if not any(rel.startswith(".alespec-plugins/src/semgrep/") for rel in reg["files"]):
        problems.append("the semgrep files are not in the registry's `files` list")
    for name in ("sonar_common.py", "sonar-gate.py"):
        data = f"# a régi telepítés {name}\n".encode()
        (sdir / name).write_bytes(data)
        reg["files"][f".claude/scripts/{name}"] = hashlib.sha256(data).hexdigest()
    reg_path.write_text(json.dumps(reg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (root / ".alespec-plugins" / "instance" / "01-lint").mkdir(parents=True)
    (root / ".alespec-plugins" / "instance" / "01-lint" / "config.json").write_text(
        '{"plugin": "semgrep", "enabled": true, "run": []}\n', encoding="utf-8")
    res = layout.install(combo, root, extra_args=["--force"])
    if res.returncode != 0:
        return done(ctx, [f"the reinstall failed: {res.stderr[-300:]}"])
    # code with an instance: neither a self-test warning nor a „példány nélkül” listing
    out = (res.stdout or "") + (res.stderr or "")
    bare = [ln for ln in out.splitlines() if "no instance" in ln or "példány nélkül" in ln]
    if any("Plugin semgrep: ⚠" in ln for ln in out.splitlines()) or any("semgrep" in ln for ln in bare):
        problems.append("on reinstall it warns for the semgrep code with an instance too / calls it instance-less")
    if installed() != ["agent", "command", "mcp", "semgrep", "sonar-local"] or registered() != installed():
        problems.append(f"the plugins after reinstall: {installed()}, registered: {registered()}")
    for name in ("sonar_common.py", "sonar-gate.py"):
        if (sdir / name).exists():
            problems.append(f"remained after the update: .claude/scripts/{name}")
    readme = root / ".alespec-plugins" / "README.md"
    if not readme.is_file() or "config.json" not in readme.read_text(encoding="utf-8"):
        problems.append("the (new) README did not get into the existing .alespec-plugins/ folder")
    reg = json.loads(reg_path.read_text(encoding="utf-8"))
    if ".alespec-plugins/README.md" not in reg.get("files", {}):
        problems.append(".alespec-plugins/README.md is not in the registry")
    # the `install-plugin` path: code that only lacks its setting with the factory default (`testmo`, empty `mode`)
    # does not scare with a self-test warning without an instance (improve-list36: `pl_selftest_config`), it only
    # writes the `plugin setup` task; with a configured instance its update does not warn either
    r = ctx.run(helper + ["install", str(ROOT), str(root), "testmo"], stdin_devnull=True, timeout=120)
    if "self-test" in r.stdout + r.stderr or "plugin setup" not in r.stdout + r.stderr:
        problems.append(f"install-plugin for the instance-less testmo: {(r.stdout + r.stderr)[-240:]}")
    (root / ".alespec-plugins" / "instance" / "02-testmo").mkdir(parents=True)
    (root / ".alespec-plugins" / "instance" / "02-testmo" / "config.json").write_text(
        '{"plugin": "testmo", "enabled": true, "run": []}\n', encoding="utf-8")
    r = ctx.run(helper + ["install", str(ROOT), str(root), "testmo"], stdin_devnull=True, timeout=120)
    if r.returncode != 0 or "self-test" in r.stdout + r.stderr:
        problems.append(f"install-plugin warns for the testmo with an instance too: {(r.stdout + r.stderr)[-240:]}")
    return done(ctx, problems)


# ── format `6` ────────────────────────────────────────────────────────────────

STATIC_TABLE = ("\n## Statikus és biztonsági ellenőrzések\n\n| Ellenőrzés | Parancs | Bukás | Fázis |\n"
                "|---|---|---|---|\n")


def _cc_upgrade(ctx):
    """E5 — the `6` → `8` migration (`conventions-check.py upgrade --apply`): from the two rows of the static
    table two `command` instances on the `implement_check` point (the row's name, the command verbatim,
    `{round}` written to `{out_dir}`, `priority` in order), the `plugin:` row is skipped
    (a warning), the section deleted, the marker `7`; the `command` plugin substitutes
    `{out_dir}`; the second run has no items; for an empty table only the section is deleted; on the old
    (`6`) marker the phase's entry stops (`frissítés`), on today's `8` it does not."""
    problems = []
    root = ctx.workdir / "up"
    root.mkdir(parents=True, exist_ok=True)
    (root / ".alespec-plugins" / "instance" / "01-sonar-local").mkdir(parents=True)
    old = (STATIC_TABLE + "| lint | `echo lint > {round}/lint.txt` | kilépő kód ≠ 0 | implement |\n"
           "| Type Check | `true` | kilépő kód ≠ 0 | implement |\n"
           "| sonar | `x` | `plugin: sonar` | validate |\n\n## Kockázatok\n\nnincs\n")
    conv = set_marker(conventions(), 7) + old
    (root / "conventions.md").write_text(conv, encoding="utf-8")
    r = script(ctx, "conventions-check.py", "upgrade", "--conventions", "conventions.md", cwd=root)
    expect(r, 1, "7 → 10", "02-lint", "03-type-check", "`plugin:` sor", problems=problems, label="the items")
    r = script(ctx, "conventions-check.py", "upgrade", "--apply", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, "plugin-run.py --check 02-lint", problems=problems, label="--apply")
    text = (root / "conventions.md").read_text(encoding="utf-8")
    if "**Konvenciók formátuma:** 10" not in text or "Statikus és biztonsági" in text or "## Kockázatok" not in text:
        problems.append("after the migration: the marker is not 10, the section remained, or the next section was damaged")
    for name, cmd, prio in (("02-lint", "echo lint > {out_dir}/lint.txt", 10), ("03-type-check", "true", 20)):
        cfg_path = root / ".alespec-plugins" / "instance" / name / "config.json"
        cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.is_file() else {}
        if cfg.get("plugin") != "command" or cfg.get("run") != [{"point": "implement_check", "priority": prio}] \
                or (cfg.get("plugin_settings") or {}).get("cmd") != cmd:
            problems.append(f"{name}: the instance's config: {cfg}")
    if any("sonar" in d.name and d.name != "01-sonar-local" for d in (root / ".alespec-plugins" / "instance").iterdir()):
        problems.append("the `plugin:` row also became an instance")
    r = script(ctx, "conventions-check.py", "values", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, problems=problems, label="values after the migration")
    r = script(ctx, "conventions-check.py", "upgrade", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, "már a `10` formátumban", problems=problems, label="second run")
    git(root, "init", "-q", "-b", "main")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    env = dict(os.environ, AS_PLUGIN_CODE_DIR=str(SCRIPTS.parent / "plugins"))
    rd = "specs/cycle-01-x/test-report/implement"
    r = script(ctx, "plugin-run.py", "--point", "implement_check", "--round-dir", rd, cwd=root, env=env)
    expect(r, 0, "02-lint (command, command): PASS", problems=problems, label="the instance runs")
    out = root / rd / "plugins/implement_check/attempt-01/02-lint/lint.txt"
    if not out.is_file():
        problems.append("the `{out_dir}` placeholder is not substituted (no `lint.txt` in the instance's folder)")
    root2 = ctx.workdir / "empty"
    root2.mkdir()
    (root2 / "conventions.md").write_text(set_marker(conventions(), 7) + STATIC_TABLE, encoding="utf-8")
    r = script(ctx, "conventions-check.py", "upgrade", "--apply", "--conventions", "conventions.md", cwd=root2)
    expect(r, 0, problems=problems, label="empty table --apply")
    text = (root2 / "conventions.md").read_text(encoding="utf-8")
    if "Statikus és biztonsági" in text or (root2 / ".alespec-plugins" / "instance").exists() or "formátuma:** 10" not in text:
        problems.append("for an empty table: not only the section (and the marker) was deleted")
    root = project(ctx, set_marker(conventions(), 6))
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    expect(r, 1, "/as-project-setup frissítés", problems=problems, label="the format-6 file at the entry")
    (root / "conventions.md").write_text(conventions(), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    if "frissítés" in (r.stdout or "") + (r.stderr or ""):
        problems.append(f"the format-7 file at the entry: {(r.stdout or '')[-200:]}")
    return done(ctx, problems)



def _cc_upgrade_prefix(ctx):
    """E5/b — the `7` → `8` migration: the `Prefix` column of the `Tesztfájl-helyek` table per category with the suggested
    prefix (`unit` → `U`, `ui` → `UI` because of a collision, `e2e-dev` → `E2E-DEV`, the manual `manual` → `M`,
    `coverage` without a pattern → `—`), for the old single-file inventory the conversion item and the next command;
    after `--apply` the marker is `8`, the table has three columns, the second run has no items."""
    problems = []
    root = ctx.workdir / "up8"
    (root / "docs-generated").mkdir(parents=True)
    (root / "docs-generated" / "test-description.md").write_text("# Leltár\n", encoding="utf-8")
    table = ("## Teszt-futtatás\n\n**Teszt-kategóriák:** unit, ui, e2e-dev, manual, coverage\n\n### Tesztfájl-helyek\n\n"
             "| Kategória | Glob |\n|---|---|\n| unit | `test/unit/**` |\n| ui | `test/ui/**` |\n"
             "| e2e-dev | `test/e2e/**` |\n| manual | — |\n| coverage | — |\n\n## Kockázatok\n\nnincs\n")
    (root / "conventions.md").write_text("# Projekt konvenciók\n\n**Konvenciók formátuma:** 7\n\n" + table,
                                         encoding="utf-8")
    r = script(ctx, "conventions-check.py", "upgrade", "--conventions", "conventions.md", cwd=root)
    expect(r, 1, "`unit` → `U`", "`ui` → `UI`", "`e2e-dev` → `E2E-DEV`", "`manual` → `M`", "`coverage` → `—`",
           "test-description.md", "7 → 10", problems=problems, label="the items")
    r = script(ctx, "conventions-check.py", "upgrade", "--apply", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, "test-inventory-check.py --migrate", problems=problems, label="--apply")
    text = (root / "conventions.md").read_text(encoding="utf-8")
    for want in ("**Konvenciók formátuma:** 10", "| Kategória | Glob | Prefix |", "|---|---|---|",
                 "| unit | `test/unit/**` | `U` |", "| e2e-dev | `test/e2e/**` | `E2E-DEV` |", "| manual | — | `M` |",
                 "| coverage | — | — |", "## Kockázatok"):
        if want not in text:
            problems.append(f"missing after the migration: {want!r}")
    (root / "docs-generated" / "test-description.md").unlink()
    r = script(ctx, "conventions-check.py", "upgrade", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, "már a `10` formátumban", problems=problems, label="second run")
    return done(ctx, problems)

def _mac_suspended(vcs):
    def run(ctx):
        cyc = "cycle-03-x"
        root = project(ctx, conventions(vcs=vcs), vcs=vcs, cycle=cyc,
                       files={f"specs/{cyc}/suspended.md": "# felfüggesztve\n"})
        problems = []
        r = script(ctx, "main-ahead-check.py", "--skill", "as-merge-deploy-test", "--cycle",
                   f"specs/{cyc}", cwd=root)
        expect(r, 1, "/as-synchronize input: @specs/cycle-03-x", "Javaslat",
               problems=problems, label="merge-deploy-test")
        r = script(ctx, "main-ahead-check.py", "--skill", "as-report-bug", "--cycle", f"specs/{cyc}", cwd=root)
        expect(r, 0, problems=problems, label="report-bug (with a suspended cycle)")
        return done(ctx, problems)
    return run


def _mac_undecided(ctx):
    root = project(ctx, conventions(arch="## Architektúra\n\nundecided\n\n"))
    problems = []
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-code-plan", cwd=root)
    expect(r, 1, "`Architektúra`", "/as-project-setup architecture", "javaslat",
           problems=problems, label="write-code-plan")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-tasks", cwd=root)
    expect(r, 0, problems=problems, label="write-tasks (it does not need the architecture)")
    return done(ctx, problems)


def _mac_deploy_warning(ctx):
    root = project(ctx, conventions(dev="needed", trial="needed"))
    problems = []
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    expect(r, 0, "⚠", "Deploy állapota: needed", "Próba-telepítés állapota: needed",
           "/as-project-setup deploy", "Javaslat", problems=problems, label="write-spec")
    return done(ctx, problems)


# ── the readers of `undecided` and the deploy literals ───────────────────────

def _phase_close_pr(ctx):
    root = project(ctx, conventions(pr="undecided"), cycle="cycle-01-x",
                   files={"specs/roadmap.md": "# Roadmap\n"})
    problems = []
    r = script(ctx, "phase-close.py", "--phase", "08", "--result", "pass", "--cycle",
               "specs/cycle-01-x", cwd=root)
    expect(r, 2, "PR submission", "/as-project-setup review-and-merge", "Javaslat",
           problems=problems, label="phase-close 08")
    return done(ctx, problems)


def _deploy_state_https(ctx):
    root = project(ctx, conventions(https="undecided"))
    problems = []
    r = script(ctx, "run-tests.py", "--deploy-state", "--conventions", "conventions.md", cwd=root)
    expect(r, 2, "HTTPS mindenhol", "/as-project-setup https", problems=problems, label="--deploy-state")
    r = script(ctx, "run-tests.py", "--deploy-state", "--allow-undecided", "--conventions",
               "conventions.md", cwd=root)
    expect(r, 0, "undecided", "/as-project-setup https", problems=problems,
           label="--deploy-state --allow-undecided")
    return done(ctx, problems)


def _deploy_state_contradiction(ctx):
    problems = []
    root = project(ctx, conventions(trial="ready", mode="—"))
    r = script(ctx, "run-tests.py", "--deploy-state", "--conventions", "conventions.md", cwd=root)
    expect(r, 2, "Próba-telepítés módja", "/as-project-setup deploy", problems=problems,
           label="ready without a mode")
    return done(ctx, problems)


COND_FILES_ROW = "| `files` | `deploy/**` | a telepítő készlet |\n"


def _deploy_state_no_files_row(ctx):
    """The `files` row of the condition table is mandatory with the `ready` dev deploy and the `ready` trial install
    (`--deploy-state` `exit 2`, with the section's name); the missing section is an error with the command
    to fill it in; with a `files` row both are green."""
    problems = []
    ready = conventions(dev="ready").replace("**Deploy állapota:** `ready`\n", DT_READY)
    root = project(ctx, ready.replace(COND_FILES_ROW, ""))
    r = script(ctx, "run-tests.py", "--deploy-state", "--conventions", "conventions.md", cwd=root)
    expect(r, 2, "Telepítést érintő változások", "nincs `files` sor", problems=problems, label="ready dev, without files")
    (root / "conventions.md").write_text(ready, encoding="utf-8")
    r = script(ctx, "run-tests.py", "--deploy-state", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, "deploy/**", problems=problems, label="ready dev, with a files row")
    hook = root / ".alespec-hooks" / "sandbox.sh"
    hook.parent.mkdir(parents=True, exist_ok=True)
    hook.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    trial = conventions(trial="ready", mode="`sandbox`")
    (root / "conventions.md").write_text(trial.replace(COND_FILES_ROW, ""), encoding="utf-8")
    r = script(ctx, "run-tests.py", "--deploy-state", "--conventions", "conventions.md", cwd=root)
    expect(r, 2, "Próba-telepítés állapota", "nincs `files` sor", problems=problems, label="ready trial, without files")
    cut = trial.index("## Telepítést érintő változások")
    (root / "conventions.md").write_text(trial[:cut] + trial[trial.index("## HTTPS"):], encoding="utf-8")
    r = script(ctx, "run-tests.py", "--deploy-state", "--conventions", "conventions.md", cwd=root)
    expect(r, 2, "a `## Telepítést érintő változások` szakasz hiányzik", "/as-project-setup deploy",
           problems=problems, label="the section is missing")
    return done(ctx, problems)


def _cc_support_code(ctx):
    """The `## Tesztelési segédkód` table in `conventions-check.py values`: the good table and the missing section are
    clean; the empty `Glob` cell, the absolute path, the pattern containing `..` and the repeated row are `exit 1` with the
    row's location and the `/as-project-setup support-code` command."""
    problems = []
    good = ("## Tesztelési segédkód\n\n| Glob | Miért |\n|---|---|\n| `mocks/**` | a mockok |\n"
            "| `test-apps/**` | a teszt-appok |\n\n")
    root = project(ctx, bound_conventions() + good)
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 0, "rendben", problems=problems, label="good table")
    (root / "conventions.md").write_text(bound_conventions(), encoding="utf-8")
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 0, "rendben", problems=problems,
           label="missing section")
    bad = [("| — | x |", "üres a `Glob` cella", "empty cell"),
           ("| `/opt/mocks/**` | x |", "abszolút út", "absolute path"),
           ("| `../shared/**` | x |", "`..`-t tartalmaz", "dotdot"),
           ("| `mocks/**` | újra |", "ismétlődik", "repetition")]
    for row, needle, label in bad:
        text = bound_conventions() + good.replace("| `test-apps/**` | a teszt-appok |\n",
                                                  "| `test-apps/**` | a teszt-appok |\n" + row + "\n")
        (root / "conventions.md").write_text(text, encoding="utf-8")
        line = next(i for i, l in enumerate(text.splitlines(), 1) if l == row)
        expect(script(ctx, "conventions-check.py", "values", cwd=root), 1, f"conventions.md:{line}", needle,
               "/as-project-setup support-code", problems=problems, label=label)
    return done(ctx, problems)


def _cc_deploy_conditions(ctx):
    """The condition table and the two fields in `conventions-check.py` and in `--deploy-state`: the
    empty pattern, the unknown kind and the unknown `config` value are `values` `exit 1` with the row's
    location; `yes` without a route and `no — <reason>` with a route are `--deploy-state` `exit 2`;
    `no` without a reason is an error; `get dev-deploy-validate` / `dev-deploy-route` give the value."""
    problems = []
    root = project(ctx, bound_conventions())
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 0, "rendben", problems=problems, label="clean")
    bad = [("| `files` | — | x |\n", "üres vagy hiányos", "empty pattern"),
           ("| `fájl` | `x/**` | x |\n", "fajtája ismeretlen: `fájl`", "unknown kind"),
           ("| `config` | `secret` | x |\n", "`config` sorának értéke ismeretlen: `secret`", "unknown config")]
    for row, needle, label in bad:
        text = bound_conventions().replace(COND_FILES_ROW, COND_FILES_ROW + row)
        (root / "conventions.md").write_text(text, encoding="utf-8")
        line = next(i for i, l in enumerate(text.splitlines(), 1) if l == row.rstrip("\n"))
        expect(script(ctx, "conventions-check.py", "values", cwd=root), 1, f"conventions.md:{line}", needle,
               "/as-project-setup deploy", problems=problems, label=label)
    for devval, route, code, needle, label in (
            ("`yes`", "—", 2, "Dev deploy útvonala", "yes without a route"),
            ("`no — kézzel teszteljük`", "`all`", 2, "csak `yes` mellett", "no with a route"),
            ("`no`", "—", 2, "indok nélkül", "no without a reason"),
            ("`yes`", "`no-pr`", 0, "Deploy állapota", "yes no-pr")):
        (root / "conventions.md").write_text(bound_conventions(devval=devval, route=route), encoding="utf-8")
        r = script(ctx, "run-tests.py", "--deploy-state", "--allow-undecided", "--conventions", "conventions.md",
                   cwd=root)
        expect(r, code, needle, problems=problems, label=label)
    r = script(ctx, "conventions-check.py", "get", "dev-deploy-validate", cwd=root)
    expect(r, 0, "yes", problems=problems, label="get dev-deploy-validate")
    r = script(ctx, "conventions-check.py", "get", "dev-deploy-route", cwd=root)
    expect(r, 0, "no-pr", problems=problems, label="get dev-deploy-route")
    return done(ctx, problems)


def _mac_format_4(ctx):
    """A format-`4` `conventions.md` (with the `Telepítési fájlok` field, without the condition table) stops at the
    phase's entry, with the `frissítés` command."""
    problems = []
    text = set_marker(conventions(), 4)
    cut = text.index("## Telepítést érintő változások")
    text = text[:cut] + text[text.index("## HTTPS"):]
    text = text.replace("**Próba-telepítés állapota:**", "**Telepítési fájlok:** `deploy/**`\n**Próba-telepítés állapota:**")
    root = project(ctx, text)
    r = script(ctx, "main-ahead-check.py", "--skill", "write-spec", cwd=root)
    expect(r, 1, "régi formátumú", "`4`", "/as-project-setup frissítés", problems=problems, label="marker 4")
    return done(ctx, problems)


def _sandbox_open(state):
    def run(ctx):
        cyc = "cycle-01-x"
        plan = ("# Terv\n\n**Telepítést érint:** igen — új konfigurációs kulcs\n"
                "**Telepítés kipróbálása a validálásban:** igen — kipróbáljuk\n")
        root = project(ctx, conventions(trial=state, mode="`sandbox`" if state == "planned" else "—"), cycle=cyc, files={f"specs/{cyc}/plan.md": plan})
        problems = []
        r = script(ctx, "run-tests.py", f"specs/{cyc}/plan.md", "--sandbox", "--round-dir",
                   f"specs/{cyc}/test-report/validate/round-01", "--conventions", "conventions.md",
                   "--repo", ".", cwd=root)
        expect(r, 0, "/as-project-setup deploy", problems=problems, label=f"--sandbox ({state})")
        return done(ctx, problems)
    return run


def _ci_skip_undecided(ctx):
    """The CI path: `Skip PR validation if unchanged: undecided` is not a silent `no`."""
    from . import layout
    from .matrix import Combo
    root = project(ctx, conventions(pr="yes", skip="undecided"), remote=True,
                   branch="feature/cycle-01-x", files={"specs/roadmap.md": "# Roadmap\n"})
    (root / "specs" / "cycle-01-x").mkdir(parents=True, exist_ok=True)
    (root / "specs" / "cycle-01-x" / "plan.md").write_text("# Terv\n", encoding="utf-8")
    res = layout.install(Combo("claude", "hu", "hu"), root,
                         extra_args=["--sdd-mode", "centralized", "--ci-agent", "claude-code"])
    if res.returncode != 0:
        return Result("fail", f"the install failed (rc={res.returncode})")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "keret")
    git(root, "push", "-q", "origin", "feature/cycle-01-x")
    env = dict(os.environ, **GIT_ENV, AS_HEAD_REF="feature/cycle-01-x", AS_BASE_REF="main")
    r = ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), "--local", "--dry-run"],
                cwd=root, env=env, stdin_devnull=True, timeout=300)
    problems = []
    expect(r, 2, "Skip PR validation if unchanged", "/as-project-setup review-and-merge",
           problems=problems, label="ci-run-review-merge.sh --local --dry-run")
    return done(ctx, problems)


def _install_ci_agent_none(ctx):
    """The rule-based centralized close (L35-D14, `--ci-agent none`): in `.ci/` only
    `README.md` stands with the `CI_AGENT="none"` and the `CI_PROVIDER` line, without an entry; the agent files in
    `.gitignore` (as on the isolated path); `--print-git-provider` inherits from the README; a reinstall
    with an agent brings the entries, switching back to `none` takes them away; with `none`
    `--ci-agent-command` and `--ci-agent-permissions` are errors."""
    from . import layout
    from .matrix import Combo
    problems = []
    root = project(ctx, conventions(pr="yes"))
    base = ["--sdd-mode", "centralized", "--git-provider", "github"]

    def inst(*args):
        return layout.install(Combo("claude", "hu", "hu"), root, extra_args=[*base, *args])

    def ci_files():
        return sorted(f.name for f in (root / ".ci").iterdir()) if (root / ".ci").is_dir() else []

    r = inst("--ci-agent", "none")
    if r.returncode != 0:
        return Result("fail", f"the `none` install failed (rc={r.returncode}): {(r.stdout + r.stderr)[-300:]}")
    if ci_files() != ["README.md"]:
        problems.append(f"none: the content of .ci/ is {ci_files()} (expected: only README.md)")
    readme = (root / ".ci" / "README.md").read_text(encoding="utf-8") if (root / ".ci" / "README.md").is_file() else ""
    for line in ('CI_AGENT="none"', 'CI_PROVIDER="github"'):
        if line not in readme.splitlines():
            problems.append(f"none: missing from .ci/README.md: {line}")
    gi = (root / ".gitignore").read_text(encoding="utf-8") if (root / ".gitignore").is_file() else ""
    if ".claude/" not in gi:
        problems.append("none: the agent files are not in .gitignore (they should be, as on the isolated path)")
    pg = ctx.run([sys.executable, str(ROOT / "prompts/scripts/install-helper.py"), "--print-git-provider",
                  str(root), "cursor"], cwd=root, stdin_devnull=True)
    if "ci=github ci_agent=none" not in (pg.stdout or ""):
        problems.append(f"none: --print-git-provider does not inherit from the README: {(pg.stdout or '').strip()}")
    r = inst("--ci-agent", "claude-code")
    if r.returncode != 0 or "ci-run-skill.sh" not in ci_files():
        problems.append(f"claude-code: rc={r.returncode}, .ci/ = {ci_files()}")
    r = inst("--ci-agent", "none")
    if r.returncode != 0 or ci_files() != ["README.md"]:
        problems.append(f"back to none: rc={r.returncode}, .ci/ = {ci_files()} (expected: only README.md)")
    for extra, want in ((["--ci-agent-command", "x {prompt}"], "--ci-agent-command only makes sense"),
                        (["--ci-agent-permissions", "rules"], "--ci-agent-permissions only makes sense")):
        r = inst("--ci-agent", "none", *extra)
        expect(r, 2, want, problems=problems, label=f"none + {extra[0]}")
    return done(ctx, problems)


# The old helpers of the CI cases — in the plugin model Sonar does not belong to `conventions.md`; P12 rewrites them.
SCAN = "echo SCAN"
SONAR_ROW = ""
SONAR_ENV = ""


def sonar_conv(cycle=None, ci=None, sdd="isolated", old=False, static=""):
    return conventions().replace("**SDD mode:** isolated", f"**SDD mode:** {sdd}") + static


def _ce_setup(ctx, problems, name, conv, sonar_mode="local", install_args=()):
    """A centralized, installed (`claude`, hu-hu) project for the CI entry's `--dry-run`:
    (root, PATH with the fake `podman` / `docker`). `conv` is the text of `conventions.md`,
    `install_args` the installer's further switches (e.g. `--git-provider gitlab`)."""
    from . import layout
    from .matrix import Combo
    root = ctx.workdir / name
    root.mkdir(parents=True, exist_ok=True)
    (root / "conventions.md").write_text(conv, encoding="utf-8")
    (root / ".alespec-env").mkdir(exist_ok=True)
    (root / ".alespec-env" / "sonar.env").write_text(
        SONAR_ENV.replace("SONAR_MODE=local", "SONAR_MODE=" + sonar_mode), encoding="utf-8")
    (root / "specs").mkdir(parents=True, exist_ok=True)
    (root / "specs" / "roadmap.md").write_text("# Roadmap\n", encoding="utf-8")
    git(root, "init", "-q", "-b", "main")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    bare = ctx.workdir / f"{name}.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    git(root, "remote", "add", "origin", str(bare))
    git(root, "push", "-q", "origin", "main")
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    (root / "specs" / "cycle-01-x").mkdir(parents=True, exist_ok=True)
    (root / "specs" / "cycle-01-x" / "plan.md").write_text("# Terv\n", encoding="utf-8")
    res = layout.install(Combo("claude", "hu", "hu"), root,
                         extra_args=["--sdd-mode", "centralized", "--ci-agent", "claude-code", *install_args])
    if res.returncode != 0:
        problems.append(f"{name}: the install failed (rc={res.returncode})")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "keret")
    git(root, "push", "-q", "origin", "feature/cycle-01-x")
    bin_dir = ctx.workdir / f"{name}-bin"
    bin_dir.mkdir(exist_ok=True)
    for runner in ("podman", "docker"):
        f = bin_dir / runner
        f.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        f.chmod(0o755)
    return root, f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}"


def _ce_run(ctx, root, path, *args, **extra):
    """The CI entry's `--dry-run` (it exits after `CE-PRE`), without the runner's secrets."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("SONAR_", "AS_"))}
    env.update(GIT_ENV, PATH=path, AS_HEAD_REF="feature/cycle-01-x", AS_BASE_REF="main",
               AS_PROVIDER="github", GH_TOKEN="t0", ANTHROPIC_API_KEY="t0", **extra)
    return ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), *args, "--dry-run"],
                   cwd=root, env=env, stdin_devnull=True, timeout=300)


def _ce_conv(cycle, ci):
    return (sonar_conv(cycle, ci, sdd="centralized", static=SONAR_ROW.format(cmd=SCAN))
            .replace("**PR submission:** no", "**PR submission:** yes"))


def _ce_instance(root, name, code, point, settings):
    """A plugin instance for the CI cases (`.alespec-plugins/<name>/config.json`)."""
    d = root / ".alespec-plugins" / "instance" / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "config.json").write_text(json.dumps({"plugin": code, "enabled": True,
                                               "run": [{"point": point, "priority": 10}],
                                               "plugin_settings": settings}), encoding="utf-8")


CODES = str(ROOT / "prompts" / "plugins")


def _ci_pre_plugins(ctx):
    """The CI entry's `CE-PRE` for the plugin instances (`plugin-run.py --preflight`): a missing
    secret (`JIRA_COMMENT_02_TOKEN`) stops with its name and the task before starting the agent; with the
    secret it goes on; an `agent` instance that cannot be checked without the model is skipped. On today's marker the
    `✓` line of the format probe is printed too."""
    problems = []
    conv = _ce_conv("none", "none")
    root, path = _ce_setup(ctx, problems, "ce-plugins", conv, "none")
    _ce_instance(root, "02-jira-comment", "jira", "after_merge",
                 {"operation": "comment", "base_url": "https://jira.example.test", "deployment": "datacenter",
                  "token_env": "JIRA_COMMENT_02_TOKEN"})
    _ce_instance(root, "03-acc", "agent", "validate_scan", {"subagent": "low"})
    r = _ce_run(ctx, root, path, AS_PR_ID="7", AS_PLUGIN_CODE_DIR=CODES)
    expect(r, 2, "JIRA_COMMENT_02_TOKEN", "03-acc (agent): kimarad", problems=problems, label="missing secret")
    r = _ce_run(ctx, root, path, AS_PR_ID="7", AS_PLUGIN_CODE_DIR=CODES, JIRA_COMMENT_02_TOKEN="t0-token")
    expect(r, 0, "előellenőrzése rendben", "✓ a conventions.md formátuma:", problems=problems, label="with the secret")
    if "t0-token" in (r.stdout or "") + (r.stderr or ""):
        problems.append("the secret's value is in the output")
    return done(ctx, problems)


def _ci_pre_points(ctx):
    """E10 — the review round's pre-check (`ci-run-review-merge.sh`, `CE-PRE`) for its own points: the
    `check` of the `implement_check` and the `before_merge` instance runs too (the missing program
    stops), that of `before_create_pr` does not; with a format-`7` `conventions.md` without the static section
    `CE-PRE` is green."""
    problems = []
    conv = _ce_conv("none", "none")
    if "Statikus és biztonsági" in conv:
        problems.append("the static section still stands in the CI cases' conventions.md")
    root, path = _ce_setup(ctx, problems, "ce-points", conv, "none")
    r = _ce_run(ctx, root, path, AS_PR_ID="7", AS_PLUGIN_CODE_DIR=CODES)
    expect(r, 0, "előellenőrzése rendben", problems=problems, label="marker 7, without the static section")
    _ce_instance(root, "04-pr-note", "command", "before_create_pr", {"cmd": "no-such-tool-t0 --x"})
    r = _ce_run(ctx, root, path, AS_PR_ID="7", AS_PLUGIN_CODE_DIR=CODES)
    expect(r, 0, problems=problems, label="the before_create_pr instance is not the review round's")
    if "04-pr-note" in (r.stdout or "") + (r.stderr or ""):
        problems.append("the review round's pre-check also looked at the before_create_pr instance")
    for name, point in (("02-lint", "implement_check"), ("03-gate", "before_merge")):
        _ce_instance(root, name, "command", point, {"cmd": "no-such-tool-t0 --x"})
        r = _ce_run(ctx, root, path, AS_PR_ID="7", AS_PLUGIN_CODE_DIR=CODES)
        expect(r, 2, name, "no-such-tool-t0", problems=problems, label=f"{point} in CE-PRE")
        (root / ".alespec-plugins" / "instance" / name / "config.json").unlink()
        (root / ".alespec-plugins" / "instance" / name).rmdir()
    return done(ctx, problems)


def _ci_before_merge(ctx):
    """E10 — the `before_merge` point in CI: `--dry-run` does not call it; its stop (`exit 2`) leads to the round's
    failure branch (`ce_fail`: `after_merge` runs with `--stopped`, the round is not green), before bringing in
    the main branch; in the script's text it stands after CE9, before `ce4_merge_base`."""
    problems = []
    conv = _ce_conv("none", "none") + MS.format(provider="GitHub", merge="merge commit")
    root, path = _ce_setup(ctx, problems, "ce-bm", conv, "none")
    stub = ROOT / "tests" / "tools"
    path = f"{stub}{os.pathsep}{path}"
    log = root / "after.log"
    gate = root / "gate.log"
    _ce_instance(root, "01-hook", "command", "after_merge", {"cmd": f"echo ran >> {log}"})
    _ce_instance(root, "02-gate", "command", "before_merge", {"cmd": f"echo gate >> {gate} && false"})
    genv = dict(os.environ, **GIT_ENV, PATH=path)
    subprocess.run([str(stub / "gh"), "pr", "create", "--base", "main", "--head", "feature/cycle-01-x",
                    "--title", "t", "--body", "b"], cwd=root, capture_output=True, text=True, env=genv)

    def run(*args):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SONAR_", "AS_", "GH_STUB"))}
        env.update(GIT_ENV, PATH=path, AS_HEAD_REF="feature/cycle-01-x", AS_BASE_REF="main", AS_PROVIDER="github",
                   GH_TOKEN="t0", ANTHROPIC_API_KEY="t0", AS_PR_ID="1", AS_PLUGIN_CODE_DIR=CODES)
        return ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), *args], cwd=root, env=env,
                       stdin_devnull=True, timeout=300)

    r = run("--dry-run")
    if gate.exists():
        problems.append("a --dry-run a before_merge pontot is futtatta")
    head_before = git(root, "rev-parse", "HEAD").stdout.strip()
    r = run()
    expect(r, 2, "before_merge", problems=problems, label="the before_merge stop")
    if not gate.exists():
        problems.append("the before_merge point did not run")
    lines = log.read_text().splitlines() if log.exists() else []
    if lines != ["ran"]:
        problems.append(f"on the failure branch after_merge did not run exactly once: {lines}")
    st_file = root / "specs/cycle-01-x/test-report/merge/plugins/after_merge/plugin-run.json"
    st = json.loads(st_file.read_text()) if st_file.is_file() else {}
    if not st.get("stopped"):
        problems.append(f"on the failure branch after_merge is not --stopped: {st}")
    merged = git(root, "log", "--merges", "--oneline", f"{head_before}..HEAD").stdout.strip()
    if merged:
        problems.append(f"after the before_merge stop the main branch came in anyway: {merged}")
    text = (root / ".ci" / "ci-run-review-merge.sh").read_text(encoding="utf-8")
    main_body = text[text.index("step 'CE9 — idempotencia'"):]
    if not re.search(r"esac\n\n\s*before_merge_point\n\s*ce4_merge_base\n", main_body):
        problems.append("before_merge_point does not stand after CE9, right before ce4_merge_base")
    return done(ctx, problems)


def _ci_after_merge(ctx):
    """The `after_merge` point in CI (closing the PR round, `--no-model`): on the stop branch
    (`ce_fail`, also at a stop before the agent) it runs **once**, with `--stopped`; `--dry-run`
    does not call it; a repeated run of CE9 (the green check is already out) does not call it; on the green branch it is
    called after the check and the roadmap close, before `ce_done` (the script's text); the point's folder hides
    itself from git."""
    problems = []
    conv = _ce_conv("none", "none") + MS.format(provider="GitHub", merge="merge commit")
    root, path = _ce_setup(ctx, problems, "ce-am", conv, "none")
    stub = ROOT / "tests" / "tools"
    path = f"{stub}{os.pathsep}{path}"
    log = root / "after.log"
    _ce_instance(root, "01-hook", "command", "after_merge", {"cmd": f"echo ran >> {log}"})
    _ce_instance(root, "02-need", "webhook", "after_merge", {"format": "slack", "url_env": "TEAM_SLACK_02_WEBHOOK_URL"})
    genv = dict(os.environ, **GIT_ENV, PATH=path)
    subprocess.run([str(stub / "gh"), "pr", "create", "--base", "main", "--head", "feature/cycle-01-x",
                    "--title", "t", "--body", "b"], cwd=root, capture_output=True, text=True, env=genv)

    def run(*args):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SONAR_", "AS_", "GH_STUB"))}
        env.update(GIT_ENV, PATH=path, AS_HEAD_REF="feature/cycle-01-x", AS_BASE_REF="main", AS_PROVIDER="github",
                   GH_TOKEN="t0", ANTHROPIC_API_KEY="t0", AS_PR_ID="1", AS_PLUGIN_CODE_DIR=CODES)
        return ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), *args], cwd=root, env=env,
                       stdin_devnull=True, timeout=300)

    r = run("--dry-run")
    expect(r, 2, "TEAM_SLACK_02_WEBHOOK_URL", problems=problems, label="--dry-run")
    r = run()
    expect(r, 2, "TEAM_SLACK_02_WEBHOOK_URL", problems=problems, label="CE-PRE stop")
    if log.exists():
        problems.append("--dry-run / CE-PRE: after_merge ran (the stop of CE-PRE is not ce_fail)")
    (root / ".alespec-plugins" / "instance" / "02-need" / "config.json").unlink()
    (root / ".alespec-plugins" / "instance" / "02-need").rmdir()
    fake = ctx.workdir / "fake-claude"
    fake.mkdir()
    (fake / "claude").write_text("#!/bin/sh\necho 'a hamis ágens hibával áll le' >&2\nexit 1\n", encoding="utf-8")
    (fake / "claude").chmod(0o755)
    path = f"{fake}{os.pathsep}{path}"
    r = run()
    if r.returncode == 0:
        problems.append("after the agent's failure the round did not stop")
    lines = log.read_text().splitlines() if log.exists() else []
    if lines != ["ran"]:
        problems.append(f"on the stop branch after_merge did not run exactly once: {lines}")
    pdir = root / "specs/cycle-01-x/test-report/merge/plugins"
    if not (pdir / ".gitignore").is_file():
        problems.append("the point's folder does not hide itself from git")
    st_file = pdir / "after_merge" / "plugin-run.json"
    st = json.loads(st_file.read_text()) if st_file.is_file() else {}
    if not st.get("stopped") or not st.get("no_model"):
        problems.append(f"on the stop branch not --stopped / --no-model: {st}")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    subprocess.run([str(stub / "gh"), "api", f"repos/{{owner}}/{{repo}}/statuses/{head}", "-f", "state=success",
                    "-f", "context=alespec/review-and-test-runner"], cwd=root, capture_output=True, text=True, env=genv)
    log.unlink(missing_ok=True)
    r = run()
    expect(r, 0, "CE9", problems=problems, label="CE9 repeated run")
    if log.exists():
        problems.append("CE9: after_merge ran")
    text = (root / ".ci" / "ci-run-review-merge.sh").read_text(encoding="utf-8")
    tail = text[text.index("  ce7b_close_roadmap\n"):]
    if not re.search(r"ce7b_close_roadmap\n(?:.*\n){0,3}\s*after_merge_point\n\n\s*ce_done\n}", tail):
        problems.append("on the green branch after_merge_point does not stand after the roadmap close, before ce_done")
    return done(ctx, problems)


def set_marker(text, value):
    """The format marker to an EXPLICIT value (matched on the marker line, not by replacing today's `MARKER`
    text — so it does not silently turn green after a later marker change either)."""
    out, n = re.subn(r"(\*\*Konvenciók formátuma:\*\*)[ \t]*\d+", lambda m: f"{m.group(1)} {value}", text)
    assert n == 1, "the sample's marker line was not found"
    return out


def _ci_pre_format(ctx):
    """The first probe of `CE-PRE` is the format marker of `conventions.md`: on an old (`2`, `3`) marker both
    `--dry-run` and `--local --dry-run` stop with `exit 2`, with the text tailored to CI and
    the `frissítés` task — the agent does not start."""
    problems = []
    conv = _ce_conv("none — a felhasználó utasítása, 2026-10-14", "none")
    root, path = _ce_setup(ctx, problems, "ce-fmt", set_marker(conv, 2), "none")
    runs = [("CI, marker 2", (), {"AS_PR_ID": "7"}, 2), ("--local, marker 2", ("--local",), {}, 2),
            ("CI, marker 3", (), {"AS_PR_ID": "7"}, 3)]
    for label, args, extra, marker in runs:
        if marker == 3:
            (root / "conventions.md").write_text(set_marker(conv, 3), encoding="utf-8")
            git(root, "commit", "-q", "-am", "jelölő 3")
            git(root, "push", "-q", "origin", "feature/cycle-01-x")
        r = _ce_run(ctx, root, path, *args, **extra)
        expect(r, 2, "✗ a `conventions.md` régi formátumú", f"`{marker}`", "/as-project-setup frissítés",
               "push a PR ágára", problems=problems, label=label)
        text = (r.stdout or "") + (r.stderr or "")
        if "a fázis itt megáll" in text or "egy táblában mutatom" in text:
            problems.append(f"{label}: the text meant for the local skill got into the CI log")
    return done(ctx, problems)


def _mac_format_only(ctx):
    """`--format-only`: a standalone mode, without exception only the marker — an old one (`2`, `3`, `4`, `5`, `6`) is `exit 1` with
    the text tailored to CI, today's (`8`) `exit 0` and the marker's value, even with a main branch moved ahead and an `undecided`
    field; without `conventions.md` `exit 2`."""
    problems = []
    base = conventions(pr="undecided")
    root = project(ctx, set_marker(base, 2), remote=True, branch="feature/cycle-01-x")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`2`", "/as-project-setup frissítés", problems=problems, label="marker 2")
    if "a fázis itt megáll" in (r.stdout or ""):
        problems.append("marker 2: the text meant for the local skill")
    (root / "conventions.md").write_text(set_marker(base, 3), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`3`", "/as-project-setup frissítés", problems=problems, label="marker 3")
    (root / "conventions.md").write_text(set_marker(base, 4), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`4`", "/as-project-setup frissítés", problems=problems, label="marker 4")
    (root / "conventions.md").write_text(set_marker(base, 5), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`5`", "/as-project-setup frissítés", problems=problems, label="marker 5")
    (root / "conventions.md").write_text(set_marker(base, 6), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`6`", "/as-project-setup frissítés", problems=problems, label="marker 6")
    (root / "conventions.md").write_text(set_marker(base, 7), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`7`", "/as-project-setup frissítés", problems=problems, label="marker 7")
    (root / "conventions.md").write_text(set_marker(base, 8), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`8`", "/as-project-setup frissítés", problems=problems, label="marker 8")
    (root / "conventions.md").write_text(set_marker(base, 9), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`9`", "/as-project-setup frissítés", problems=problems, label="marker 9")
    (root / "conventions.md").write_text(set_marker(base, 10), encoding="utf-8")
    git(root, "switch", "-q", "main")
    git(root, "commit", "-q", "--allow-empty", "-m", "előre")
    git(root, "push", "-q", "origin", "main")
    git(root, "switch", "-q", "feature/cycle-01-x")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 0, "10", problems=problems, label="marker 10, main branch moved ahead, undecided field")
    (root / "conventions.md").unlink()
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 2, "conventions.md", problems=problems, label="without conventions.md")
    return done(ctx, problems)


# ── git-preflight — the worktree check of the branch-opening phases ──────────

def _gp(ctx, root, *args):
    r = script(ctx, "git-preflight.py", "--json", *args, cwd=root)
    try:
        return r, json.loads(r.stdout)
    except ValueError:
        return r, {}


def _gp_branches(ctx):
    problems = []
    root = project(ctx, conventions(), remote=True,
                   files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 01 — x ✅\n\n## Cycle 02 — y\n"})
    r, d = _gp(ctx, root)
    if d.get("head") != "main" or d.get("next") != "branch" or d.get("main_fresh") is not True:
        problems.append(f"main branch, fresh: {d}")
    # the remote is ahead → `pull`, and the script does not pull
    other = ctx.workdir / "other"
    subprocess.run(["git", "clone", "-q", str(ctx.workdir / "remote.git"), str(other)], check=True)
    (other / "uj.txt").write_text("x\n", encoding="utf-8")
    git(other, "add", "-A"); git(other, "commit", "-q", "-m", "elore"); git(other, "push", "-q", "origin", "main")
    head_before = git(root, "rev-parse", "HEAD").stdout.strip()
    r, d = _gp(ctx, root)
    if d.get("next") != "pull" or d.get("main_fresh") is not False or "git pull --ff-only" not in d.get("message", ""):
        problems.append(f"stale main branch: {d}")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head_before:
        problems.append("the script pulled (HEAD moved)")
    git(root, "pull", "-q", "--ff-only", "origin", "main")
    # an unpushed commit on the main branch
    (root / "helyi.txt").write_text("x\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "helyi")
    r, d = _gp(ctx, root)
    if d.get("next") != "push-first" or d.get("unpushed") != 1:
        problems.append(f"unpushed commit: {d}")
    git(root, "push", "-q", "origin", "main")
    # dirty tree
    (root / "piszkos.txt").write_text("x\n", encoding="utf-8")
    r, d = _gp(ctx, root)
    if d.get("next") != "dirty" or "piszkos.txt" not in d.get("dirty", []):
        problems.append(f"dirty tree: {d}")
    (root / "piszkos.txt").unlink()
    # the own cycle's branch (the roadmap's open cycle) and a foreign cycle's
    git(root, "switch", "-q", "-c", "feature/cycle-02-y")
    r, d = _gp(ctx, root)
    if d.get("head") != "own-cycle" or d.get("next") != "resume":
        problems.append(f"own cycle: {d}")
    r, d = _gp(ctx, root, "--cycle", "specs/cycle-03-z")
    if d.get("head") != "foreign-cycle" or d.get("next") != "foreign-cycle":
        problems.append(f"foreign cycle: {d}")
    # linked worktree, detached HEAD on the fresh origin/main
    git(root, "switch", "-q", "main")
    wt = ctx.workdir / "wt"
    git(root, "worktree", "add", "-q", "--detach", str(wt), "origin/main")
    r, d = _gp(ctx, wt)
    if d.get("worktree") != "linked" or d.get("head") != "detached" or d.get("next") != "branch":
        problems.append(f"linked worktree: {d}")
    return done(ctx, problems)


def _gp_no_vcs(ctx):
    root = project(ctx, conventions(vcs=False), vcs=False)
    r, d = _gp(ctx, root)
    problems = []
    if d.get("vcs") != "none" or d.get("next") != "no-vcs":
        problems.append(f"No-VCS: {d}")
    return done(ctx, problems)


def _gp_pull_keeps_secrets(ctx):
    """`git-preflight.py --pull`: a pulled commit that took `.alespec-secrets/local.env` out of tracking (the
    file was tracked on this clone) would delete the developer's own copy — the guard writes it back
    (owner-only), names it without its value; `finish-pr.py` uses the same guard."""
    problems = []
    w = ctx.workdir / "gp-pull"
    origin, a, b = w / "origin.git", w / "a", w / "b"
    w.mkdir(parents=True)
    git(w, "init", "-q", "--bare", str(origin))
    git(w, "clone", "-q", str(origin), str(a))
    (a / ".alespec-secrets").mkdir()
    (a / ".alespec-secrets" / "local.env").write_text("X_TOKEN=keep-me\n", encoding="utf-8")
    (a / ".gitignore").write_text("#.alespec-secrets/*\n", encoding="utf-8")
    git(a, "add", "-A")
    git(a, "commit", "-q", "-m", "track")
    git(a, "push", "-q", "origin", "HEAD:main")
    git(w, "clone", "-q", "-b", "main", str(origin), str(b))
    git(a, "rm", "-q", "--cached", ".alespec-secrets/local.env")
    (a / ".gitignore").write_text(".alespec-secrets/*\n", encoding="utf-8")
    git(a, "commit", "-q", "-am", "untrack")
    git(a, "push", "-q", "origin", "HEAD:main")
    r = script(ctx, "git-preflight.py", "--pull", cwd=b)
    expect(r, 0, ".alespec-secrets/local.env", problems=problems, label="--pull")
    f = b / ".alespec-secrets" / "local.env"
    if not f.is_file() or f.read_text(encoding="utf-8") != "X_TOKEN=keep-me\n":
        problems.append("the pull deleted the local secret file, and it was not written back")
    if "keep-me" in (r.stdout or "") + (r.stderr or ""):
        problems.append("the value was printed")
    if git(b, "log", "-1", "--format=%s").stdout.strip() != "untrack":
        problems.append("the pull did not happen")
    return done(ctx, problems)


# ── cycle-open — cycle number and branch opening ─────────────────────────────

# ── the bugfix cycle's sub-number (`cycle_ids`, `cycle-open.py --bugfix [--before NN]`) ──

SUB_PROBE = r"""
import importlib.util, json, os, sys
sys.path.insert(0, sys.argv[1])
def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), os.path.join(sys.argv[1], name + ".py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
fails = []
def check(label, got, want):
    if got != want:
        fails.append(f"{label}: {got!r} (expected {want!r})")
"""


def _sub_probe(ctx, code, cwd=None):
    """A script's functions directly (with the source's language table): the deviations of the
    `check(label, got, want)` calls are the problems."""
    r = ctx.run([sys.executable, "-c", SUB_PROBE + code + "\nprint(json.dumps(fails))", str(SCRIPTS)],
                cwd=cwd or ctx.workdir, stdin_devnull=True, timeout=120)
    try:
        return json.loads((r.stdout or "").strip().splitlines()[-1])
    except (ValueError, IndexError):
        return [f"the probe did not run: rc={r.returncode} — {(r.stderr or '').strip()[-400:]}"]


def sub_block(cid, title, done=False, pre="—"):
    return (f"## Cycle {cid} — {title} (bugfix){' ✅' if done else ''}\n\n**Viselkedés:** {title}.\n\n"
            f"**Előfeltétel:** {pre}\n\n---\n\n")


def _cid_parse_sort(ctx):
    """`cycle_ids`: sorting the number sequence (`11` < `11.1` < `11.2` < `12`), the output (`05.1`), reading the folder
    and the branch name (`specs/cycle-12.1_bugfix_x/…` → `12.1`, `cycle-12.md` is `12`), the exact matching of the
    heading (`12` does not match `12.1`, and vice versa)."""
    code = """
c = load("cycle_ids")
check("rendezés", sorted([(12,), (11, 2), (11,), (11, 1)]), [(11,), (11, 1), (11, 2), (12,)])
check("kiírás", [c.fmt((5, 1)), c.fmt((12,)), c.ident((12, 1))], ["05.1", "12", "cycle-12.1"])
check("olvasás", [c.parse("specs/cycle-12.1_bugfix_x/plan.md"), c.parse("feature/ABC-1-cycle-12-x"), c.parse("cycle-12.md")],
      [(12, 1), (12,), (12,)])
check("címsor", [c.heading_id("## Cycle 12.1 — x (bugfix) ✅"), c.heading_matches("## Cycle 12 — x ✅", (12, 1)),
                 c.heading_matches("## Cycle 12.1 — x", (12,)), c.heading_matches("## Ciklus 12.1 — x", (12, 1))],
      [(12, 1), False, False, True])
"""
    return done(ctx, _sub_probe(ctx, code))


def _cid_split(ctx):
    """`cycle_ids.split`: the name of the new (`cycle-12.1_bugfix_quick-flow_x`), the old (`cycle-34_quick-flow_bugfix-for-32_x`)
    and the full flow (`cycle-03-login`); a full-flow bugfix cycle's name starting with `quick-flow-…`
    (`cycle-14_bugfix_quick-flow-ui`) does not split into a flow tag; a normal quick-flow cycle's name starting with
    `bugfix-…` is not a bugfix cycle."""
    code = """
c = load("cycle_ids")
def sp(n):
    x = c.split(n); return (x["id"], x["bugfix"], x["quick_flow"], x["slug"], x["ident"]) if x else None
check("új", sp("cycle-12.1_bugfix_quick-flow_x"), ((12, 1), True, True, "x", "cycle-12.1_bugfix_quick-flow"))
check("új teljes", sp("cycle-12.1_bugfix_x"), ((12, 1), True, False, "x", "cycle-12.1_bugfix"))
check("régi", sp("cycle-34_quick-flow_bugfix-for-32_x"), ((34,), True, True, "x", "cycle-34_quick-flow_bugfix-for-32"))
check("teljes flow", sp("cycle-03-login"), ((3,), False, False, "login", "cycle-03"))
check("quick-flow- név", sp("cycle-14_bugfix_quick-flow-ui"), ((14,), True, False, "quick-flow-ui", "cycle-14_bugfix"))
check("bugfix- név", sp("cycle-05_quick-flow_bugfix-login"), ((5,), False, True, "bugfix-login", "cycle-05_quick-flow"))
check("új mappanév", [c.folder((12, 1), "x", bugfix=True), c.folder((14,), "x", True, True), c.folder((3,), "a")],
      ["cycle-12.1_bugfix_x", "cycle-14_bugfix_quick-flow_x", "cycle-03-a"])
"""
    return done(ctx, _sub_probe(ctx, code))


def _sub_root(ctx, blocks, folders=(), branches=(), on_main_folders=True, remote=False):
    """A project with the roadmap (`blocks`), on the main branch with the folders of `folders`; the `branches` ({branch: folder})
    open from the main branch, with their own folder (and also go up to the remote, if `remote`)."""
    root = rm_project(ctx, rm_text(*blocks), folders if on_main_folders else ())
    if remote:
        bare = ctx.workdir / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
        git(root, "remote", "add", "origin", str(bare))
        git(root, "push", "-q", "origin", "main")
    for b, folder in branches:
        git(root, "switch", "-q", "-c", b, "main")
        if folder:
            (root / "specs" / folder).mkdir(parents=True, exist_ok=True)
            (root / "specs" / folder / "spec.md").write_text("# Spec\n", encoding="utf-8")
            git(root, "add", "-A")
        git(root, "commit", "-q", "--allow-empty", "-m", f"{b}: 01")
        if remote:
            git(root, "push", "-q", "origin", b)
        git(root, "switch", "-q", "main")
    return root


def _co_bugfix_no_running(ctx):
    """Without a running cycle `--create x --bugfix` → `cycle-14_bugfix_x`, the next integer; the planned
    `14` shifts behind it (`15`); the name does not contain `bugfix-for`."""
    root = _sub_root(ctx, [rm_block(13, "Tizenhárom", True), rm_block(14, "Terv")],
                     [f"cycle-{n:02d}-c{n}" for n in range(1, 14)])
    r, d = _co(ctx, root, "--create", "x", "--bugfix")
    problems = []
    if (r.returncode != 0 or d.get("folder") != "specs/cycle-14_bugfix_x" or d.get("number") != 14
            or d.get("renumbered") != [{"from": 14, "to": 15, "title": "## Cycle 14 — Terv"}] or "bugfix-for" in str(d)):
        problems.append(f"without a running one: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_bugfix_before_running(ctx):
    """Running 13 (branch), closed 12, planned 14: `--bugfix --before 13` → `cycle-12.1_bugfix_x`, the roadmap's
    planned items do not shift, the entry's place is before the heading of `13`; the branch is `feature/cycle-12.1_bugfix_x`;
    after that the next is `12.2`."""
    root = _sub_root(ctx, [rm_block(12, "Lezárt", True), rm_block(13, "Fut"), rm_block(14, "Terv")],
                     [f"cycle-{n:02d}-c{n}" for n in range(1, 13)], branches=[("feature/cycle-13-fut", "cycle-13-fut")])
    before = (root / "specs/roadmap.md").read_text()
    problems = []
    r, d = _co(ctx, root, "--create", "x", "--bugfix", "--before", "13")
    if (r.returncode != 0 or d.get("folder") != "specs/cycle-12.1_bugfix_x" or d.get("number") != "12.1"
            or d.get("branch") != "feature/cycle-12.1_bugfix_x" or d.get("renumbered") != []
            or "Cycle 13 — Fut" not in (d.get("roadmap_insert_before") or "")):
        problems.append(f"before the running one: rc={r.returncode} {d}")
    if (root / "specs/roadmap.md").read_text() != before:
        problems.append("before the running one: the roadmap changed (the planned ones may not shift)")
    git(root, "switch", "-q", "main")
    r, d = _co(ctx, root, "--create", "y", "--bugfix", "--before", "13", "--dry-run")
    if r.returncode != 0 or d.get("folder") != "specs/cycle-12.2_bugfix_y":
        problems.append(f"the next sub-number: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_bugfix_before_merged_sub(ctx):
    """With a merged `12.1` (folder on the main branch, closed heading) and a suspended 13 the next is `12.2`."""
    root = _sub_root(ctx, [rm_block(12, "Lezárt", True), sub_block("12.1", "Javítás", True), rm_block(13, "Fut")],
                     [f"cycle-{n:02d}-c{n}" for n in range(1, 13)] + ["cycle-12.1_bugfix_a"],
                     branches=[("feature/cycle-13-fut", "cycle-13-fut")])
    r, d = _co(ctx, root, "--create", "b", "--bugfix", "--before", "13", "--dry-run")
    return done(ctx, [] if r.returncode == 0 and d.get("folder") == "specs/cycle-12.2_bugfix_b"
                else [f"with a merged 12.1: rc={r.returncode} {d}"])


def _co_bugfix_before_first(ctx):
    """The running cycle is `01`: the base `0` → `cycle-00.1_bugfix_x`."""
    root = _sub_root(ctx, [rm_block(1, "Egy")], branches=[("feature/cycle-01-egy", "cycle-01-egy")])
    r, d = _co(ctx, root, "--create", "x", "--bugfix", "--before", "01", "--dry-run")
    return done(ctx, [] if r.returncode == 0 and d.get("folder") == "specs/cycle-00.1_bugfix_x"
                else [f"before 01: rc={r.returncode} {d}"])


def _co_bugfix_padding(ctx):
    """The integer part has two digits, as today: closed 05, running 06 → `cycle-05.1_bugfix_x`."""
    root = _sub_root(ctx, [rm_block(5, "Öt", True), rm_block(6, "Hat")], [f"cycle-{n:02d}-c{n}" for n in range(1, 6)],
                     branches=[("feature/cycle-06-hat", "cycle-06-hat")])
    r, d = _co(ctx, root, "--create", "x", "--bugfix", "--before", "6", "--dry-run")
    return done(ctx, [] if r.returncode == 0 and d.get("folder") == "specs/cycle-05.1_bugfix_x"
                else [f"two-digit integer part: rc={r.returncode} {d}"])


def _co_bugfix_before_bugfix(ctx):
    """A running bugfix cycle cannot be preceded by another: `--before 12.1`, before a cycle with a `cycle-14_bugfix_x` folder and one with an
    old `cycle-34_bugfix-for-32_x` branch `exit 2`, with the suggestion of the bugfix path; `--before` is
    `exit 2` without `--bugfix` too."""
    root = _sub_root(ctx, [rm_block(13, "Tizenhárom", True), rm_block(14, "Fut")],
                     [f"cycle-{n:02d}-c{n}" for n in range(1, 14)] + ["cycle-14_bugfix_x"],
                     branches=[("feature/cycle-34_bugfix-for-32_x", None)])
    problems = []
    for nn, label in (("12.1", "sub-number"), ("14", "new bugfix name"), ("34", "old bugfix-for name")):
        r, d = _co(ctx, root, "--create", "y", "--bugfix", "--before", nn)
        if r.returncode != 2 or "/as-report-bug" not in d.get("error", ""):
            problems.append(f"{label}: rc={r.returncode} {d}")
    r, d = _co(ctx, root, "--create", "y", "--before", "14")
    if r.returncode != 2 or "--bugfix" not in d.get("error", ""):
        problems.append(f"without --bugfix: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_list_open_subcycle(ctx):
    """`--list-open` with a `<jira>`-prefixed branch template: next to the merged `cycle-12-a` folder the open
    `feature/ABC-1-cycle-12.1_bugfix_x` branch gets its OWN folder (not that of `12`), `bugfix: true`; the
    suspended 13 is `suspended: true`."""
    conv = conventions().replace("`feature/cycle-NN-<name>`", "`feature/<jira>-cycle-NN-<name>`")
    root = project(ctx, conv, files={"specs/roadmap.md": rm_text(rm_block(12, "A", True), rm_block(13, "B")),
                                     "specs/cycle-12-a/spec.md": "# Spec\n"})
    for b, folder, extra in (("feature/ABC-1-cycle-12.1_bugfix_x", "cycle-12.1_bugfix_x", {}),
                             ("feature/ABC-2-cycle-13-b", "cycle-13-b", {"suspended.md": "# felfüggesztve\n"})):
        git(root, "switch", "-q", "-c", b, "main")
        (root / "specs" / folder).mkdir(parents=True)
        (root / "specs" / folder / "spec.md").write_text("# Spec\n", encoding="utf-8")
        for name, text in extra.items():
            (root / "specs" / folder / name).write_text(text, encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", f"{b}: 02")
        git(root, "switch", "-q", "main")
    r, d = _co(ctx, root, "--list-open")
    items = {i["branch"]: i for i in d.get("open", [])}
    problems = []
    sub = items.get("feature/ABC-1-cycle-12.1_bugfix_x") or {}
    if sub.get("folder") != "specs/cycle-12.1_bugfix_x" or sub.get("bugfix") is not True or sub.get("id") != "12.1":
        problems.append(f"the 12.1 branch: {sub}")
    if (items.get("feature/ABC-2-cycle-13-b") or {}).get("suspended") is not True:
        problems.append(f"the suspended 13: {items.get('feature/ABC-2-cycle-13-b')}")
    return done(ctx, problems)


def _co_bugfix_quick_flow_name(ctx):
    """`--bugfix --flow quick-flow` → `cycle-14_bugfix_quick-flow_x` (the flow tag after `bugfix`)."""
    root = _sub_root(ctx, [rm_block(13, "Tizenhárom", True)], [f"cycle-{n:02d}-c{n}" for n in range(1, 14)])
    r, d = _co(ctx, root, "--create", "x", "--bugfix", "--flow", "quick-flow", "--dry-run")
    return done(ctx, [] if r.returncode == 0 and d.get("folder") == "specs/cycle-14_bugfix_quick-flow_x"
                and d.get("branch") == "feature/cycle-14_bugfix_quick-flow_x"
                else [f"quick-flow name: rc={r.returncode} {d}"])


def _co_check_roadmap_subcycle(ctx):
    """The roadmap's invariant with the sub-number: `12 ✅`, `12.1 ✅` (bugfix), planned `13`, with a `Cycle 12.1`
    reference → `--check-roadmap` `exit 0` (not a duplicate number, not a gap, not a dangling reference); then a new
    `--create` is green: the new cycle is `13`, the planned one shifts to `14`, `12.1` stays in place."""
    root = _sub_root(ctx, [rm_block(12, "A", True), sub_block("12.1", "Javítás", True), rm_block(13, "B", pre="Cycle 12.1")],
                     [f"cycle-{n:02d}-c{n}" for n in range(1, 13)] + ["cycle-12.1_bugfix_a"])
    problems = []
    r = script(ctx, "cycle-open.py", "--check-roadmap", cwd=root)
    expect(r, 0, problems=problems, label="--check-roadmap")
    r, d = _co(ctx, root, "--create", "uj")
    heads = rm_heads(root)
    if (r.returncode != 0 or d.get("number") != 13 or [h.split(" — ")[0] for h in heads]
            != ["## Cycle 12", "## Cycle 12.1", "## Cycle 14"] or "Cycle 12.1" not in (root / "specs/roadmap.md").read_text()):
        problems.append(f"--create: rc={r.returncode} {heads} {d}")
    return done(ctx, problems)


def _co_abandon_subcycle(ctx):
    """`--abandon 12.1`: the bugfix cycle's entry goes into the deleted section, the planned items do not
    shift, its local branch is deleted."""
    root = _sub_root(ctx, [rm_block(12, "A", True), sub_block("12.1", "Javítás"), rm_block(13, "Fut")],
                     [f"cycle-{n:02d}-c{n}" for n in range(1, 13)],
                     branches=[("feature/cycle-12.1_bugfix_x", "cycle-12.1_bugfix_x"), ("feature/cycle-13-fut", "cycle-13-fut")])
    r, d = _co(ctx, root, "--abandon", "12.1", "--reason", "nem kell")
    problems = []
    text = (root / "specs/roadmap.md").read_text()
    if (r.returncode != 0 or "feature/cycle-12.1_bugfix_x" not in d.get("local_deleted", [])
            or "Javítás (bugfix) — DELETED" not in text or "## Cycle 13 — Fut" not in text or d.get("renumbered")):
        problems.append(f"--abandon 12.1: rc={r.returncode} {d} — {text[-400:]}")
    return done(ctx, problems)


def _co_branch_ref_format(ctx):
    """The branch name with a sub-number is a valid git ref (`git check-ref-format --branch`), with the `<jira>`-prefixed template too."""
    problems = []
    for b in ("feature/cycle-12.1_bugfix_x", "feature/ABC-1-cycle-05.1_bugfix_quick-flow_y"):
        r = git(ctx.workdir, "check-ref-format", "--branch", b)
        if r.returncode != 0:
            problems.append(f"invalid ref: {b}")
    return done(ctx, problems)


def _co_qf_running_cycle(ctx):
    """The quick-flow guard: with an active open cycle (`feature/cycle-13-fut`) `--create uj --flow quick-flow`
    and `--next --flow quick-flow` are `exit 2` (the branch, `/as-report-bug`, `blocked_by`; no folder and no branch is
    created); it does not stop on a `--bugfix` opening, with only a suspended cycle, on continuing an existing quick-flow
    folder, on `--create` without `--flow` and on `--next` without `--flow`; a bugfix quick-flow cycle on the HEAD's
    branch is the own cycle (does not stop), another active full-flow cycle next to it does."""
    blocks = [rm_block(12, "Lezárt", True), rm_block(13, "Fut")]
    folders = [f"cycle-{n:02d}-c{n}" for n in range(1, 13)]
    run = "feature/cycle-13-fut"
    root = _sub_root(ctx, blocks, folders, branches=[(run, "cycle-13-fut")])
    problems = []
    r, d = _co(ctx, root, "--create", "uj", "--flow", "quick-flow")
    if r.returncode != 2 or run not in d.get("error", "") or "/as-report-bug" not in d.get("error", ""):
        problems.append(f"1. --create --flow quick-flow with an active cycle: rc={r.returncode} {d}")
    if (root / "specs/cycle-14_quick-flow_uj").exists() or git(root, "rev-parse", "--verify", "--quiet",
                                                                  "refs/heads/feature/cycle-14_quick-flow_uj").returncode == 0:
        problems.append("1. after the stop a folder or a branch was created")
    r = script(ctx, "cycle-open.py", "--create", "uj", "--flow", "quick-flow", cwd=root)
    expect(r, 2, run, "/as-report-bug", problems=problems, label="1. text output")
    r, d = _co(ctx, root, "--next", "--flow", "quick-flow")
    if r.returncode != 2 or [b.get("branch") for b in d.get("blocked_by", [])] != [run] \
            or (d.get("blocked_by") or [{}])[0].get("folder") != "specs/cycle-13-fut":
        problems.append(f"2. --next --flow quick-flow: rc={r.returncode} {d}")
    r, d = _co(ctx, root, "--next")
    if r.returncode != 0 or d.get("next") != 14:
        problems.append(f"2. --next without --flow: rc={r.returncode} {d}")
    r, d = _co(ctx, root, "--create", "uj", "--bugfix", "--before", "13", "--flow", "quick-flow", "--dry-run")
    if r.returncode != 0 or d.get("folder") != "specs/cycle-12.1_bugfix_quick-flow_uj":
        problems.append(f"3. --bugfix opening: rc={r.returncode} {d}")
    r, d = _co(ctx, root, "--create", "uj", "--dry-run")
    if r.returncode != 0 or d.get("folder") != "specs/cycle-14-uj":
        problems.append(f"6. --create without --flow (planning window): rc={r.returncode} {d}")
    (root / "specs/cycle-10_quick-flow_kesz").mkdir(parents=True)
    r, d = _co(ctx, root, "--create", "cycle-10_quick-flow_kesz", "--flow", "quick-flow")
    if r.returncode != 0 or d.get("branch") != "feature/cycle-10_quick-flow_kesz":
        problems.append(f"5. continuing an existing quick-flow folder: rc={r.returncode} {d}")
    # 4. only a suspended open cycle (`_sub_root` always builds into the `proj` folder)
    root.rename(ctx.workdir / "proj-running")
    root2 = _sub_root(ctx, blocks, folders)
    git(root2, "switch", "-q", "-c", run)
    (root2 / "specs/cycle-13-fut").mkdir(parents=True)
    (root2 / "specs/cycle-13-fut/suspended.md").write_text("# felfüggesztve\n", encoding="utf-8")
    git(root2, "add", "-A")
    git(root2, "commit", "-q", "-m", "cycle-13: felfüggesztve")
    git(root2, "switch", "-q", "main")
    r, d = _co(ctx, root2, "--create", "uj", "--flow", "quick-flow")
    if r.returncode != 0 or d.get("folder") != "specs/cycle-14_quick-flow_uj":
        problems.append(f"4. with only a suspended cycle: rc={r.returncode} {d}")
    # 7. on the own bugfix quick-flow cycle's branch
    root2.rename(ctx.workdir / "proj-suspended")
    own = "feature/cycle-12.1_bugfix_quick-flow_x"
    root3 = _sub_root(ctx, blocks, folders, branches=[(own, "cycle-12.1_bugfix_quick-flow_x")])
    git(root3, "switch", "-q", own)
    r, d = _co(ctx, root3, "--next", "--flow", "quick-flow")
    if r.returncode != 0:
        problems.append(f"7. on the own bugfix quick-flow branch: rc={r.returncode} {d}")
    git(root3, "switch", "-q", "-c", run, "main")
    (root3 / "specs/cycle-13-fut").mkdir(parents=True)
    (root3 / "specs/cycle-13-fut/spec.md").write_text("# Spec\n", encoding="utf-8")
    git(root3, "add", "-A")
    git(root3, "commit", "-q", "-m", "cycle-13: 01")
    git(root3, "switch", "-q", own)
    r, d = _co(ctx, root3, "--next", "--flow", "quick-flow")
    if r.returncode != 2 or [b.get("branch") for b in d.get("blocked_by", [])] != [run]:
        problems.append(f"7. next to it an active full-flow cycle: rc={r.returncode} {d}")
    return done(ctx, problems)


def _orphan_root(ctx, tag, extra=None, ignore=("coverage/",)):
    """The situation of #14 in a throwaway repository: `specs/cycle-05-x/` committed on the `feature/cycle-05-x` branch, on
    disk its gitignored run products (`test-report/coverage/index.html`, the self-hiding
    `analyze/slices/`) and the `extra` ({path: content}) files; `HEAD` is the main branch. The `proj` folder gets
    the name `tag` (`project` always builds into `proj`)."""
    root = project(ctx, conventions(), files={"specs/roadmap.md": rm_text(rm_block(4, "Négy", True), rm_block(5, "X")),
                                              "specs/cycle-04-negy/spec.md": "# Spec\n",
                                              ".gitignore": "".join(f"{p}\n" for p in ignore)})
    git(root, "switch", "-q", "-c", "feature/cycle-05-x")
    cyc = root / "specs/cycle-05-x"
    cyc.mkdir(parents=True)
    (cyc / "spec.md").write_text("# Spec\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-05: 01")
    (cyc / "test-report/coverage").mkdir(parents=True)
    (cyc / "test-report/coverage/index.html").write_text("<html></html>\n", encoding="utf-8")
    (cyc / "analyze/slices").mkdir(parents=True)
    (cyc / "analyze/slices/.gitignore").write_text("*\n", encoding="utf-8")
    (cyc / "analyze/slices/s1.md").write_text("# s1\n", encoding="utf-8")
    for rel, text in (extra or {}).items():
        (cyc / rel).parent.mkdir(parents=True, exist_ok=True)
        (cyc / rel).write_text(text, encoding="utf-8")
    git(root, "switch", "-q", "main")
    _overview(root)
    return root.rename(ctx.workdir / tag)


def _orphan_files(root):
    cyc = root / "specs/cycle-05-x"
    return sorted(str(p.relative_to(cyc)) for p in cyc.rglob("*")) if cyc.exists() else []


def _co_orphan_cycle_folder(ctx):
    """The orphan cycle folder (#14): switched back to the main branch `specs/cycle-05-x/` stands on disk only with the
    framework's gitignored run products → `--create uj --bugfix` cleans it up fully before switching branches (the
    folder in the text output, `orphans_cleaned` in `--json`; on its own branch the tracked content is
    unchanged); with an untracked, non-gitignored file and with a gitignored file outside the two folders
    `exit 1`, nothing is deleted; `--dry-run` does not delete, `--json` names it (`orphans_to_clean`,
    `orphans_blocking`); it does not touch the continued cycle's own folder and the continuation on its own branch; it
    does not delete before the quick-flow guard's stop and the small-change path's `co_small_change_exists` stop; the
    system metadata files (`.DS_Store`) can be deleted."""
    problems = []
    tracked = ["specs/cycle-05-x/spec.md"]
    # 1. only run products → cleaned up (text and --json output)
    root = _orphan_root(ctx, "p1")
    r = script(ctx, "cycle-open.py", "--create", "uj", "--bugfix", cwd=root)
    expect(r, 0, "specs/cycle-05-x", problems=problems, label="1. text output")
    if (root / "specs/cycle-05-x").exists():
        problems.append(f"1. the folder stayed on disk: {_orphan_files(root)}")
    on_branch = git(root, "ls-tree", "-r", "--name-only", "feature/cycle-05-x", "specs/cycle-05-x").stdout.split()
    if on_branch != tracked:
        problems.append(f"1. on the cycle-05 branch the committed content changed: {on_branch}")
    root = _orphan_root(ctx, "p1j")
    r, d = _co(ctx, root, "--create", "uj", "--bugfix")
    if r.returncode != 0 or d.get("orphans_cleaned") != ["specs/cycle-05-x"] or (root / "specs/cycle-05-x").exists():
        problems.append(f"1. --json: rc={r.returncode} {d.get('orphans_cleaned')} {_orphan_files(root)}")
    if "specs/cycle-05-x/spec.md" not in git(root, "ls-tree", "-r", "--name-only", "feature/cycle-05-x").stdout.split():
        problems.append("1. on the cycle-05 branch the committed spec.md is missing")
    # 2. a non-gitignored, untracked file → exit 1, nothing is deleted; 4b. --dry-run names it
    root = _orphan_root(ctx, "p2", extra={"jegyzet.md": "# jegyzet\n"})
    before = _orphan_files(root)
    r, d = _co(ctx, root, "--create", "uj", "--bugfix", "--dry-run")
    blocking = d.get("orphans_blocking") or [{}]
    if r.returncode != 0 or blocking[0].get("folder") != "specs/cycle-05-x" \
            or "specs/cycle-05-x/jegyzet.md" not in blocking[0].get("files", []) or _orphan_files(root) != before:
        problems.append(f"4. --dry-run with the untracked file: rc={r.returncode} {d}")
    r = script(ctx, "cycle-open.py", "--create", "uj", "--bugfix", cwd=root)
    expect(r, 1, "jegyzet.md", problems=problems, label="2. untracked file")
    if _orphan_files(root) != before or git(root, "branch", "--show-current").stdout.strip() != "main":
        problems.append(f"2. deleted or switched branch: {_orphan_files(root)}")
    # 3. a gitignored file outside the two folders → exit 1, nothing is deleted
    root = _orphan_root(ctx, "p3", extra={"jegyzet.local.md": "# helyi\n"}, ignore=("coverage/", "*.local.md"))
    before = _orphan_files(root)
    r = script(ctx, "cycle-open.py", "--create", "uj", "--bugfix", cwd=root)
    expect(r, 1, "jegyzet.local.md", problems=problems, label="3. gitignored file outside the two folders")
    if _orphan_files(root) != before:
        problems.append(f"3. deleted: {_orphan_files(root)}")
    # 4. --dry-run → the folder stays, orphans_to_clean names it
    root = _orphan_root(ctx, "p4")
    before = _orphan_files(root)
    r, d = _co(ctx, root, "--create", "uj", "--bugfix", "--dry-run")
    if r.returncode != 0 or d.get("orphans_to_clean") != ["specs/cycle-05-x"] or _orphan_files(root) != before:
        problems.append(f"4. --dry-run: rc={r.returncode} {d}")
    # 6. the quick-flow guard (cycle-05 is an active open cycle) stops → the orphan folder stays
    r, d = _co(ctx, root, "--create", "uj", "--flow", "quick-flow")
    if r.returncode != 2 or _orphan_files(root) != before:
        problems.append(f"6. with the quick-flow guard: rc={r.returncode} {_orphan_files(root)}")
    # 7. small-change path: an existing branch name → exit 1, the orphan stays; a new branch name → cleaned up
    git(root, "branch", "-q", "feature/small-change-x")
    r, d = _co(ctx, root, "--create", "x", "--flow", "small-change")
    if r.returncode != 1 or _orphan_files(root) != before:
        problems.append(f"7. small-change with an existing branch: rc={r.returncode} {_orphan_files(root)}")
    r, d = _co(ctx, root, "--create", "y", "--flow", "small-change")
    if r.returncode != 0 or d.get("orphans_cleaned") != ["specs/cycle-05-x"] or (root / "specs/cycle-05-x").exists():
        problems.append(f"7. small-change with a new branch: rc={r.returncode} {d}")
    # 5. the continued cycle's own folder (`existing`) and the continuation on its own branch (`resumed`)
    root = _orphan_root(ctx, "p5")
    before = _orphan_files(root)
    r, d = _co(ctx, root, "--create", "cycle-05-x")
    if r.returncode != 0 or not set(before) <= set(_orphan_files(root)) or d.get("orphans_cleaned"):
        problems.append(f"5. the own folder (existing): rc={r.returncode} {d} {_orphan_files(root)}")
    git(root, "switch", "-q", "-c", "feature/cycle-06-y", "main")
    (root / "specs/cycle-06-y").mkdir(parents=True)
    (root / "specs/cycle-06-y/spec.md").write_text("# Spec\n", encoding="utf-8")
    git(root, "add", "specs/cycle-06-y")
    git(root, "commit", "-q", "-m", "cycle-06: 01")
    (root / "specs/cycle-06-y/coverage").mkdir()
    (root / "specs/cycle-06-y/coverage/i.html").write_text("x\n", encoding="utf-8")
    git(root, "switch", "-q", "feature/cycle-05-x")
    r, d = _co(ctx, root, "--create", "cycle-05-x")
    if r.returncode != 0 or not d.get("resumed") or not (root / "specs/cycle-06-y/coverage/i.html").exists() \
            or d.get("orphans_cleaned") or d.get("orphans_blocking"):
        problems.append(f"5. on its own branch (resumed) with the orphan cycle-06: rc={r.returncode} {d}")
    # 8. system metadata files (`.DS_Store`) in the root and in `analyze/` → can be deleted
    root = _orphan_root(ctx, "p8", extra={".DS_Store": "x", "analyze/.DS_Store": "x"},
                        ignore=("coverage/", ".DS_Store"))
    r, d = _co(ctx, root, "--create", "uj", "--bugfix")
    if r.returncode != 0 or (root / "specs/cycle-05-x").exists():
        problems.append(f"8. .DS_Store: rc={r.returncode} {d} {_orphan_files(root)}")
    return done(ctx, problems)


def _mac_suspension_subcycle(ctx):
    """The suspension gate with the exact identifier: the marker is `cycle-12.1_bugfix_x`, on the main branch `12` is closed,
    the heading of `12.1` is open → `exit 1` (`mac_susp_pending`) — the old matching read the closed heading of `12`
    as „beolvadt”."""
    root = project(ctx, conventions(), files={
        "specs/roadmap.md": rm_text(rm_block(12, "A", True), sub_block("12.1", "Javítás"), rm_block(13, "Fut")),
        "specs/cycle-13-fut/suspended.md": "# Felfüggesztve\n\n**Hibajavító ciklus:** `cycle-12.1_bugfix_x`\n"})
    r = script(ctx, "main-ahead-check.py", "--suspension", "specs/cycle-13-fut", cwd=root)
    problems = []
    expect(r, 1, "cycle-12.1_bugfix_x", "még nincs lezárva", problems=problems, label="12.1 open")
    return done(ctx, problems)


def _mac_suspension_later_bugfix(ctx):
    """The marker's `12.1` merged (✅), but an open `cycle-12.2_bugfix_y` on another branch stands before the suspended 13
    → `exit 1`, with the new message and the open cycle's name; without it `exit 0`."""
    files = {"specs/roadmap.md": rm_text(rm_block(12, "A", True), sub_block("12.1", "Javítás", True), rm_block(13, "Fut")),
             "specs/cycle-12.1_bugfix_x/spec.md": "# Spec\n",
             "specs/cycle-13-fut/suspended.md": "# Felfüggesztve\n\n**Hibajavító ciklus:** `cycle-12.1_bugfix_x`\n"}
    root = project(ctx, conventions(), files=files)
    problems = []
    r = script(ctx, "main-ahead-check.py", "--suspension", "specs/cycle-13-fut", cwd=root)
    expect(r, 0, "lezárva", problems=problems, label="only the 12.1")
    git(root, "switch", "-q", "-c", "feature/cycle-12.2_bugfix_y", "main")
    (root / "specs/cycle-12.2_bugfix_y").mkdir(parents=True)
    (root / "specs/cycle-12.2_bugfix_y/spec.md").write_text("# Spec\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-12.2: 02")
    git(root, "switch", "-q", "main")
    r = script(ctx, "main-ahead-check.py", "--suspension", "specs/cycle-13-fut", cwd=root)
    expect(r, 1, "cycle-12.2_bugfix_y", "felfüggesztett", problems=problems, label="open 12.2 on another branch")
    return done(ctx, problems)


def _rmerge_subcycle_order(ctx):
    """The roadmap sync puts the new cycle section into its place by the number sequence: base `11 ✅`, `12 ✅`; ours
    `+ 13`; theirs `+ 12.1 ✅` → `11, 12, 12.1, 13`."""
    base = rm_text(rm_block(11, "A", True), rm_block(12, "B", True))
    ours = base + rm_block(13, "C")
    theirs = base + sub_block("12.1", "Javítás", True)
    d = ctx.workdir
    for name, text in (("b.md", base), ("o.md", ours), ("t.md", theirs)):
        (d / name).write_text(text, encoding="utf-8")
    r = script(ctx, "roadmap-merge.py", "--base", "b.md", "--ours", "o.md", "--theirs", "t.md", "--out", "out.md", cwd=d)
    heads = [l.split(" — ")[0] for l in (d / "out.md").read_text().splitlines() if l.startswith("## Cycle")] \
        if (d / "out.md").is_file() else []
    return done(ctx, [] if r.returncode == 0 and heads == ["## Cycle 11", "## Cycle 12", "## Cycle 12.1", "## Cycle 13"]
                else [f"rc={r.returncode} {heads} — {(r.stderr or '')[-300:]}"])


def _cis_resolve_subcycle(ctx):
    """The CI's cycle resolution with the sub-number: the `feature/cycle-12.1_bugfix_x` branch next to the merged `cycle-12-x` folder
    gets its own folder (from the PR's diff, with a cross-check against the branch's name), and on the merged PR
    from the branch's name too (not that of `12`)."""
    problems = []
    root = project(ctx, conventions(), remote=True, files={"specs/roadmap.md": "# Roadmap\n",
                                                           "specs/cycle-12-x/spec.md": "# Spec\n"})
    git(root, "push", "-q", "origin", "main")
    git(root, "switch", "-q", "-c", "feature/cycle-12.1_bugfix_x", "main")
    (root / "specs/cycle-12.1_bugfix_x").mkdir(parents=True)
    (root / "specs/cycle-12.1_bugfix_x/spec.md").write_text("# Spec\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-12.1: 02")
    git(root, "push", "-q", "origin", "feature/cycle-12.1_bugfix_x")
    r = _cis_resolve(ctx, root, "feature/cycle-12.1_bugfix_x")
    if r.returncode != 0 or (r.stdout or "").strip() != "specs/cycle-12.1_bugfix_x":
        problems.append(f"from the PR's diff: rc={r.returncode} `{(r.stdout or '').strip()}` — {(r.stderr or '')[-200:]}")
    git(root, "switch", "-q", "main")
    git(root, "merge", "-q", "--no-ff", "-m", "merge", "feature/cycle-12.1_bugfix_x")
    git(root, "push", "-q", "origin", "main")
    git(root, "switch", "-q", "feature/cycle-12.1_bugfix_x")
    r = _cis_resolve(ctx, root, "feature/cycle-12.1_bugfix_x")
    if r.returncode != 0 or (r.stdout or "").strip() != "specs/cycle-12.1_bugfix_x":
        problems.append(f"merged PR: rc={r.returncode} `{(r.stdout or '').strip()}` — {(r.stderr or '')[-200:]}")
    return done(ctx, problems)


def _vb_bugfix_tag(ctx):
    """The sign of the `PATCH` step is the `bugfix` tag after the cycle identifier: the new (`cycle-12.1_bugfix_x`,
    `cycle-14_bugfix_quick-flow_x`) and the old (`cycle-34_bugfix-for-32_x`, `cycle-08_quick-flow_bugfix-for-05_x`)
    names are `PATCH`; a normal quick-flow cycle's name starting with `bugfix-…` (`cycle-05_quick-flow_bugfix-login`) is `MINOR`."""
    code = """
from pathlib import Path
vb = load("version-bump")
for name, want in (("cycle-12.1_bugfix_x", "PATCH"), ("cycle-14_bugfix_quick-flow_x", "PATCH"),
                   ("cycle-34_bugfix-for-32_x", "PATCH"), ("cycle-08_quick-flow_bugfix-for-05_x", "PATCH"),
                   ("cycle-05_quick-flow_bugfix-login", "MINOR"), ("cycle-06-bugfix-x", "MINOR")):
    check(name, vb.step_type(Path(name))[0], want)
"""
    return done(ctx, _sub_probe(ctx, code))


def _cs_subcycle_order_and_flow(ctx):
    """`cycle-status.py`: `cycle-12.1_bugfix_quick-flow_x` is ordered between `12` and `13`, as a quick-flow
    cycle (the `_quick-flow_` name part in the new order too); the closed heading of `12` does not close `12.1`."""
    files = {"specs/roadmap.md": rm_text(rm_block(12, "A", True), sub_block("12.1", "Javítás"), rm_block(13, "B")),
             "specs/cycle-12-a/spec.md": "# Spec\n", "specs/cycle-13-b/spec.md": "# Spec\n",
             "specs/cycle-12.1_bugfix_quick-flow_x/spec-plan.md": "# Spec-terv\n"}
    root = project(ctx, conventions(), files=files)
    code = """
cs = load("cycle-status")
check("sorrend", [p.name for p in cs.get_cycles()], ["cycle-12-a", "cycle-12.1_bugfix_quick-flow_x", "cycle-13-b"])
"""
    problems = _sub_probe(ctx, code, cwd=root)
    r = script(ctx, "cycle-status.py", "specs/cycle-12.1_bugfix_quick-flow_x", cwd=root)
    text = (r.stdout or "") + (r.stderr or "")
    if r.returncode not in (0, 1) or "spec-plan" not in text:
        problems.append(f"12.1 as a quick-flow cycle: rc={r.returncode} — {text[-300:]}")
    return done(ctx, problems)


def _rcl_subcycle_heading(ctx):
    """`roadmap-close.py specs/cycle-12.1_bugfix_x` closes only the heading of `12.1`, not that of `12` (and vice versa)."""
    root = project(ctx, conventions(), files={"specs/roadmap.md": rm_text(rm_block(12, "A"), sub_block("12.1", "Javítás")),
                                              "specs/cycle-12.1_bugfix_x/spec.md": "# Spec\n"})
    r = script(ctx, "roadmap-close.py", "specs/cycle-12.1_bugfix_x", cwd=root)
    heads = rm_heads(root)
    return done(ctx, [] if r.returncode == 0 and heads[0].endswith("— A") and heads[1].endswith("✅")
                else [f"rc={r.returncode} {heads}"])


SUB_FOLDER_PROBES = {
    "run-tests": """
rt = load("run-tests")
check("ciklus-címke", rt.cycle_tag(".", "specs/cycle-12.1_bugfix_x").split("-cycle-")[1].split("-")[0], "12.1")
""",
    "analyze-gate-check": """
from pathlib import Path
ag = load("analyze-gate-check")
check("a 05 commit-jelölője", ag._cycle_tag(Path("specs/cycle-12.1_bugfix_x")), "cycle-12.1")
""",
    "tc8-gate-check": """
tc = load("tc8-gate-check")
check("az utolsó futás", tc.LAST_RUN_RE.search(tc.fld("f_last_run") + ": cycle-12.1").group(1), "cycle-12.1")
check("a fázis-jel", tc.PHASE_TAG_RE.search("abc cycle-12.1: 06-implement").group(1), "06-implement")
""",
    "test-inventory-check": """
ti = load("test-inventory-check")
check("a behozó ciklus", ti.SOURCE_CYCLE_RE.search("cycle-12.1: 06-implement - T001").group(0), "cycle-12.1")
""",
    "pr-round": """
import subprocess
from pathlib import Path
subprocess.run(["git", "init", "-q", "-b", "main"]); open("a", "w").write("1")
env = dict(__import__("os").environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
for msg in ("cycle-12.1: 08-doc-sync", "cycle-12: 08-doc-sync"):
    open("a", "a").write("x"); subprocess.run(["git", "add", "a"]); subprocess.run(["git", "commit", "-q", "-m", msg], env=env)
pr = load("pr-round")
sha = pr._last_doc_sync(Path("specs/cycle-12.1_bugfix_x"))
subj = subprocess.run(["git", "log", "-1", "--format=%s", sha], capture_output=True, text=True).stdout.strip() if sha else None
check("a 12.1 doc-sync commitja", subj, "cycle-12.1: 08-doc-sync")
""",
    "ds22-gate-check": None,
    "cycle-status": None,
    "main-ahead-check": """
mac = load("main-ahead-check")
rm = "## Cycle 12 — A ✅\\n\\n## Cycle 12.1 — B (bugfix)\\n"
check("a 12.1 nyitott", mac.roadmap_closed(rm, "cycle-12.1_bugfix_x"), False)
check("a 12 lezárt", mac.roadmap_closed(rm, "cycle-12-a"), True)
""",
    "cycle-open": """
co = load("cycle-open")
check("a mappanév bontása", co.split_folder("cycle-12.1_bugfix_x"), ("cycle-12.1_bugfix", "x"))
check("a következő egész", co.next_number({"specs": {(12,), (12, 1)}}), 13)
""",
    "write-scope-check": """
ws = load("write-scope-check")
check("saját ciklus", [ws.own_cycle("cycle-12.1_bugfix_x", (12, 1)), ws.own_cycle("cycle-12-a", (12, 1))], [True, False])
""",
    "sonar_common": """
sys.path.insert(0, os.path.join(sys.argv[1], "..", "plugins", "command", "sonar", "hooks"))
import sonar_common as sc
check("a Sonar-kulcs ciklusa", [sc.cycle_token("specs/cycle-12.1_bugfix_x"), sc.cycle_token("specs/cycle-12-a")],
      ["cycle-12.1", "cycle-12"])
""",
    "roadmap-close": None,
    "phase-close": """
import os
from pathlib import Path
os.makedirs("specs", exist_ok=True)
open("specs/roadmap.md", "w").write("## cycle-12 — A ✅\\n\\n## cycle-12.1 — B (bugfix) ✅\\n\\n## cycle-13 — C\\n")
pc = load("phase-close")
check("a következő ciklus a 12.1 után", pc.next_roadmap_cycle("cycle-12.1_bugfix_x"), "cycle-13")
""",
    "git-preflight": """
gp = load("git-preflight")
check("saját ág", [gp.is_own("feature/cycle-12.1_bugfix_x", "cycle-12.1_bugfix_x"),
                   gp.is_own("feature/cycle-12.1_bugfix_x", "cycle-12"), gp.is_own("feature/cycle-12-a", "cycle-12.1")],
      [True, False, False])
""",
    "phase-commit": None,
}


def _sub_folder(script_name):
    def run(ctx):
        """The cycle folder with a sub-number (`cycle-12.1_bugfix_x`) is `12.1` in the script, not `12`."""
        code = SUB_FOLDER_PROBES[script_name]
        if code is not None:
            return done(ctx, _sub_probe(ctx, code))
        problems = []
        if script_name == "ds22-gate-check":
            d = ctx.workdir / "specs" / "cycle-12.1_bugfix_x"
            d.mkdir(parents=True)
            r = script(ctx, "ds22-gate-check.py", str(d), cwd=ctx.workdir)
            expect(r, 2, "cycle-12.1_bugfix_x", problems=problems, label="run on a cycle folder")
        elif script_name == "cycle-status":
            return _cs_subcycle_order_and_flow(ctx)
        elif script_name == "roadmap-close":
            return _rcl_subcycle_heading(ctx)
        elif script_name == "phase-commit":
            root, c = _pcm_repo(ctx, cyc="cycle-12.1_bugfix_x")
            (root / c / "spec.md").write_text("# Spec\n\nx\n", encoding="utf-8")
            r = _pcm(ctx, root, "--phase", "02", "--cycle", c, tools=_pcm_green_gate(ctx))
            if r.returncode != 0 or _subject(root) != "cycle-12.1: 02-spec":
                problems.append(f"the commit's subject: rc={r.returncode} `{_subject(root)}` — {(r.stdout + r.stderr)[-300:]}")
        return done(ctx, problems)
    return run


def _overview(root):
    """A full cycle's trace (`docs-generated/system-overview.md`, untracked): the first-cycle guard lets quick-flow
    and bugfix cycles open. A test of the guard itself puts `.t0-no-overview` into the project."""
    p = Path(root) / "docs-generated" / "system-overview.md"
    if not (Path(root) / ".t0-no-overview").exists() and not p.is_file():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("# System overview\n", encoding="utf-8")


def _co_first_cycle_full(ctx):
    """The first-cycle guard: without `docs-generated/system-overview.md` (no full cycle's doc-sync yet) a
    quick-flow, a bugfix and a bugfix quick-flow cycle do not open (`exit 2`, `first_cycle: true`, the message names
    the missing file and `/as-add-cycles`), `--next --flow quick-flow` neither; a full cycle opens; with the file the
    quick-flow opens."""
    root = project(ctx, conventions(), files={"specs/roadmap.md": "# R\n", ".t0-no-overview": ""})
    problems = []
    for args in (["qf", "--flow", "quick-flow"], ["bf", "--bugfix"], ["bfq", "--bugfix", "--flow", "quick-flow"]):
        r, d = _co(ctx, root, "--create", *args)
        if r.returncode != 2 or not d.get("first_cycle") or "system-overview.md" not in d.get("error", "") \
                or "/as-add-cycles" not in d.get("error", ""):
            problems.append(f"{args}: rc={r.returncode} {d}")
    r, d = _co(ctx, root, "--next", "--flow", "quick-flow")
    if r.returncode != 2 or not d.get("first_cycle"):
        problems.append(f"--next --flow quick-flow: rc={r.returncode} {d}")
    r, d = _co(ctx, root, "--create", "elso")
    if r.returncode != 0 or d.get("folder") != "specs/cycle-01-elso":
        problems.append(f"the full first cycle: rc={r.returncode} {d}")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "c1")
    git(root, "switch", "-q", "main")
    (root / ".t0-no-overview").unlink()
    r, d = _co(ctx, root, "--create", "qf2", "--flow", "quick-flow")
    if r.returncode != 0 or "_quick-flow_qf2" not in str(d.get("folder")):
        problems.append(f"after a full cycle (system-overview.md): rc={r.returncode} {d}")
    return done(ctx, problems)


def _co(ctx, root, *args):
    if "--create" in args or "--next" in args:
        _overview(root)
    r = script(ctx, "cycle-open.py", *args, "--json", cwd=root)
    try:
        return r, json.loads(r.stdout)
    except ValueError:
        return r, {}


def _co_next_remote(ctx):
    """The correct next one with two numbers taken only on the remote."""
    root = project(ctx, conventions(), remote=True, cycle="cycle-02-a",
                   files={"specs/roadmap.md": "# R\n\n## Cycle 03 — x ✅\n"})
    for name in ("feature/cycle-05-tavoli", "feature/ABC-1-cycle-07-masik"):
        git(root, "push", "-q", "origin", f"main:refs/heads/{name}")
    r, d = _co(ctx, root, "--next")
    problems = []
    if r.returncode != 0 or d.get("next") != 8:
        problems.append(f"--next: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_create_forms(ctx):
    root = project(ctx, conventions(), files={"specs/roadmap.md": "# R\n"})
    problems = []
    for args, folder in ((["login"], "specs/cycle-01-login"),
                         (["fix", "--flow", "quick-flow"], "specs/cycle-02_quick-flow_fix"),
                         (["slug", "--bugfix"], "specs/cycle-03_bugfix_slug"),
                         (["slug2", "--bugfix", "--flow", "quick-flow"],
                          "specs/cycle-04_bugfix_quick-flow_slug2")):
        git(root, "switch", "-q", "main")
        r, d = _co(ctx, root, "--create", *args)
        want_branch = "feature/" + folder.split("/", 1)[1]
        if r.returncode != 0 or d.get("folder") != folder or d.get("branch") != want_branch:
            problems.append(f"--create {' '.join(args)}: rc={r.returncode} {d}")
        elif git(root, "branch", "--show-current").stdout.strip() != want_branch:
            problems.append(f"--create {' '.join(args)}: not on the new branch")
    # continuation: standing on the own branch there is no branch switch
    r, d = _co(ctx, root, "--create", "cycle-04_bugfix_quick-flow_slug2")
    if r.returncode != 0 or not d.get("resumed"):
        problems.append(f"continuation: {d}")
    # opens a branch for an existing folder without computing
    git(root, "switch", "-q", "main")
    (root / "specs" / "cycle-09-kesz").mkdir(parents=True)
    r, d = _co(ctx, root, "--create", "cycle-09-kesz")
    if r.returncode != 0 or d.get("number") != 9 or d.get("branch") != "feature/cycle-09-kesz":
        problems.append(f"existing folder: {d}")
    # wrong name
    r, d = _co(ctx, root, "--create", "Rossz_Nev")
    if r.returncode != 2:
        problems.append(f"not a kebab-case name: rc={r.returncode}")
    # above 244 bytes
    r, d = _co(ctx, root, "--create", "-".join(["hosszu"] * 40))
    if r.returncode != 2 or "244" not in d.get("error", ""):
        problems.append(f"too long branch name: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_jira(ctx):
    conv = conventions().replace("`feature/cycle-NN-<name>`", "`feature/<jira>-cycle-NN-<name>`")
    root = project(ctx, conv)
    problems = []
    r, d = _co(ctx, root, "--create", "login")
    if r.returncode != 2 or "--jira" not in d.get("error", ""):
        problems.append(f"without --jira: rc={r.returncode} {d}")
    r, d = _co(ctx, root, "--create", "login", "--jira", "ABC-12")
    if r.returncode != 0 or d.get("branch") != "feature/ABC-12-cycle-01-login":
        problems.append(f"with --jira: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_not_template(ctx):
    conv = conventions().replace("`feature/cycle-NN-<name>`", "Jira-prefix és feature/ előtag")
    root = project(ctx, conv)
    r, d = _co(ctx, root, "--create", "login")
    problems = []
    if r.returncode != 2 or "/as-project-setup frissítés" not in d.get("error", ""):
        problems.append(f"not a template-shaped rule: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_no_vcs(ctx):
    root = project(ctx, conventions(vcs=False), vcs=False, cycle="cycle-04-x")
    r, d = _co(ctx, root, "--create", "uj")
    problems = []
    if r.returncode != 0 or d.get("vcs") != "none" or d.get("folder") != "specs/cycle-05-uj" \
            or not (root / "specs" / "cycle-05-uj").is_dir():
        problems.append(f"No-VCS: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_list_open(ctx):
    """`--list-open`: an active, unmerged cycle branch with `suspended: false`; a branch with
    `suspended.md` with `true`; a merged (and a squash-merged one, its folder on the
    main branch) cycle branch not; a remote-only branch listed; the worktree and the branch unchanged;
    on a No-VCS folder an empty list, `exit 0`."""
    root = project(ctx, conventions(), remote=True)
    problems = []

    def cycle_branch(branch, folder, extra=None):
        git(root, "switch", "-q", "-c", branch, "main")
        (root / "specs" / folder).mkdir(parents=True, exist_ok=True)
        (root / "specs" / folder / "spec.md").write_text("# Spec\n", encoding="utf-8")
        for rel, text in (extra or {}).items():
            (root / "specs" / folder / rel).write_text(text, encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", f"{folder}: spec")
        git(root, "switch", "-q", "main")

    cycle_branch("feature/cycle-01-aktiv", "cycle-01-aktiv")
    cycle_branch("feature/cycle-02-felfuggesztett", "cycle-02-felfuggesztett", {"suspended.md": "# F\n"})
    cycle_branch("feature/cycle-03-kesz", "cycle-03-kesz")
    git(root, "merge", "-q", "--no-ff", "-m", "merge 03", "feature/cycle-03-kesz")
    cycle_branch("feature/cycle-04-squash", "cycle-04-squash")
    git(root, "merge", "-q", "--squash", "feature/cycle-04-squash")
    git(root, "commit", "-q", "-m", "squash 04")
    cycle_branch("feature/cycle-05-tavoli", "cycle-05-tavoli")
    git(root, "push", "-q", "origin", "feature/cycle-05-tavoli")
    git(root, "fetch", "-q", "origin")
    git(root, "branch", "-q", "-D", "feature/cycle-05-tavoli")
    before = git(root, "status", "--porcelain").stdout
    r, d = _co(ctx, root, "--list-open")
    got = {i["branch"]: (i["folder"], i["suspended"], i["remote_only"]) for i in d.get("open", [])}
    want = {"feature/cycle-01-aktiv": ("specs/cycle-01-aktiv", False, False),
            "feature/cycle-02-felfuggesztett": ("specs/cycle-02-felfuggesztett", True, False),
            "feature/cycle-05-tavoli": ("specs/cycle-05-tavoli", False, True)}
    if r.returncode != 0 or got != want:
        problems.append(f"--list-open: rc={r.returncode} {got} (expected: {want})")
    head = git(root, "symbolic-ref", "--short", "HEAD").stdout.strip()
    if head != "main" or git(root, "status", "--porcelain").stdout != before:
        problems.append(f"--list-open with a side effect: HEAD={head}")
    nov = ctx.workdir / "novcs"
    nov.mkdir()
    (nov / "conventions.md").write_text(conventions(vcs=False), encoding="utf-8")
    r = script(ctx, "cycle-open.py", "--list-open", "--json", cwd=nov)
    try:
        dn = json.loads(r.stdout)
    except ValueError:
        dn = {}
    if r.returncode != 0 or dn.get("open") != [] or dn.get("vcs") != "none":
        problems.append(f"No-VCS: rc={r.returncode} {dn}")
    return done(ctx, problems)



def _co_list_open_was_suspended(ctx):
    """`--list-open` `was_suspended`: a cycle branch on which one commit added `suspended.md`,
    another deleted it (after the sync) → `suspended: false`, `was_suspended: true`, and in the text
    line the marker; a branch never suspended → `false`; one suspended now → both
    `true`."""
    root = project(ctx, conventions())
    susp = "# Felfüggesztve\n\n**Hibajavító ciklus:** cycle-12.1_bugfix_x\n"

    psusp = "# Felfüggesztve\n\n**Előrevett ciklus:** cycle-13_priority_p\n"

    def cycle_branch(branch, folder, steps):
        git(root, "switch", "-q", "-c", branch, "main")
        d = root / "specs" / folder
        d.mkdir(parents=True, exist_ok=True)
        (d / "spec.md").write_text("# Spec\n", encoding="utf-8")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", f"{folder}: spec")
        for step in steps:
            if step in ("suspend", "psuspend"):
                (d / "suspended.md").write_text(susp if step == "suspend" else psusp, encoding="utf-8")
            else:
                (d / "suspended.md").unlink()
            git(root, "add", "-A"); git(root, "commit", "-q", "-m", f"{folder}: {step}")
        git(root, "switch", "-q", "main")

    cycle_branch("feature/cycle-13-szinkronizalt", "cycle-13-szinkronizalt", ["suspend", "resume"])
    cycle_branch("feature/cycle-14-soha", "cycle-14-soha", [])
    cycle_branch("feature/cycle-15-most", "cycle-15-most", ["suspend"])
    cycle_branch("feature/cycle-16-elorevett", "cycle-16-elorevett", ["psuspend", "resume"])
    cycle_branch("feature/cycle-17-atszamozott", "cycle-17-atszamozott", ["suspend", "resume"])
    git(root, "switch", "-q", "feature/cycle-17-atszamozott")
    git(root, "mv", "specs/cycle-17-atszamozott", "specs/cycle-18-atszamozott")
    (root / "specs/renumber-log.md").write_text(
        "| 1 | 2026-10-29 | `cycle-17_priority_p` | `17` | `cycle-17-atszamozott` → `cycle-18-atszamozott` | "
        "`feature/cycle-17-atszamozott` → `feature/cycle-18-atszamozott` |\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-18: renumber (cycle-17 → cycle-18)")
    git(root, "branch", "-m", "feature/cycle-18-atszamozott")
    git(root, "switch", "-q", "main")
    problems = []
    r, d = _co(ctx, root, "--list-open")
    got = {i["branch"]: (i["suspended"], i.get("was_suspended")) for i in d.get("open", [])}
    want = {"feature/cycle-13-szinkronizalt": (False, True), "feature/cycle-14-soha": (False, False),
            "feature/cycle-15-most": (True, True), "feature/cycle-16-elorevett": (False, False),
            "feature/cycle-18-atszamozott": (False, True)}
    if r.returncode != 0 or got != want:
        problems.append(f"--list-open: rc={r.returncode} {got} (expected: {want})")
    keys = _rs_keys()
    rt = script(ctx, "cycle-open.py", "--list-open", cwd=root)
    mark = keys.get("co_open_was_suspended", "\0")
    line13 = next((ln for ln in (rt.stdout or "").splitlines() if "cycle-13" in ln), "")
    line15 = next((ln for ln in (rt.stdout or "").splitlines() if "cycle-15" in ln), "")
    if mark not in line13 or mark in line15:
        problems.append(f"text output: the marker does not stand on the synced branch's line — {rt.stdout.strip()[-300:]}")
    return done(ctx, problems)

def _co_next_resumable(ctx):
    """`--next` `resumable`: a suspended cycle whose priority cycle is still open is not listed; once the priority
    cycle is merged into the main branch (its folder there), `--next` names the suspended one (`resumable`, the `⚠`
    line with `/as-synchronize`) — `/as-add-cycles` asks to continue it first (adam-demo: it would have opened a new
    cycle next to the waiting one, silently)."""
    root = project(ctx, conventions())
    git(root, "switch", "-q", "-c", "feature/cycle-15-var", "main")
    d = root / "specs/cycle-15-var"
    d.mkdir(parents=True)
    (d / "spec.md").write_text("# Spec\n", encoding="utf-8")
    (d / "suspended.md").write_text("# Felfüggesztve\n\n**Előrevett ciklus:** `cycle-14_priority_p`\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-15: renumber (cycle-14 → cycle-15)")
    git(root, "switch", "-q", "main")
    problems = []
    r, dd = _co(ctx, root, "--next")
    if r.returncode != 0 or dd.get("resumable"):
        problems.append(f"the priority cycle still open: rc={r.returncode} {dd.get('resumable')}")
    (root / "specs/cycle-14_priority_p").mkdir(parents=True)
    (root / "specs/cycle-14_priority_p/spec-plan.md").write_text("# P\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "Merge cycle-14_priority_p")
    r, dd = _co(ctx, root, "--next")
    want = [{"branch": "feature/cycle-15-var", "folder": "specs/cycle-15-var", "cause": "cycle-14_priority_p"}]
    if r.returncode != 0 or dd.get("resumable") != want:
        problems.append(f"the priority cycle merged: rc={r.returncode} {dd.get('resumable')}")
    rt = script(ctx, "cycle-open.py", "--next", cwd=root)
    if "/as-synchronize input: @specs/cycle-15-var" not in (rt.stdout or ""):
        problems.append(f"the text output does not name the continuation: {rt.stdout.strip()[-300:]}")
    return done(ctx, problems)

# ── phase-commit — closing the phase in one call ─────────────────────────────

def _pcm_repo(ctx, cyc="cycle-01-x"):
    root = project(ctx, conventions(), cycle=cyc,
                   files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 01 — x\n",
                          f"specs/{cyc}/spec.md": "# Spec\n", "src/app.py": "x = 1\n"},
                   branch=f"feature/{cyc}")
    return root, f"specs/{cyc}"


def _pcm(ctx, root, *args, tools=None, env=None):
    if tools is None:
        return script(ctx, "phase-commit.py", *args, cwd=root, env=env)
    full_env = {k: v for k, v in os.environ.items() if k not in CI_ENV_KEYS}
    full_env.update(GIT_ENV, **(env or {}))
    return ctx.run([sys.executable, str(tools / "phase-commit.py"), *args], cwd=root,
                   env=full_env, stdin_devnull=True, timeout=120)


def _pcm_green_gate(ctx):
    """A copy of the scripts, the validation's closing gate with a green stub: the commit mechanics'
    cases measure without the gate (the gate is measured by `phase-commit/close-gate`)."""
    import shutil
    base = ctx.workdir / "keret-zold"
    tools = base / "scripts"
    if not tools.is_dir():
        shutil.copytree(SCRIPTS, tools, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(SCRIPTS.parent / "lang", base / "lang")
        (tools / "validate-gate-check.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
        (tools / "phase-close-links.json").write_text("{}\n", encoding="utf-8")   # the installed form
    return tools


def _pcm_close_gate(ctx):
    """A successful close of `07` with a red closing gate (`validate-gate-check --stage close`) does not
    commit: `exit 1`, with the gate's command; `HEAD` does not move."""
    problems = []
    root, c = _pcm_repo(ctx)
    (root / "src" / "app.py").write_text("x = 9\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "07", "--cycle", c)
    if r.returncode != 1 or "--stage close" not in (r.stdout + r.stderr) \
            or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"red gate: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    return done(ctx, problems)


def _cf_round(root, c, folder="validate"):
    """A green full round on the current worktree (with the code fingerprint and its tree), on the commit of `HEAD`."""
    fp, tree = _ff_module().worktree_fingerprint(root, revs=("HEAD",))
    v = root / c / "test-report" / folder
    (v / "round-01").mkdir(parents=True, exist_ok=True)
    (v / "validation-report.md").write_text(FR_REPORT, encoding="utf-8")
    (v / "round-01" / "results.json").write_text(json.dumps({
        "commit": git(root, "rev-parse", "HEAD").stdout.strip(), "dirty": True, "code_fingerprint": fp,
        "code_tree": tree, "fingerprint_version": 2, "results": [{"kategoria": "unit", "status": "PASS"}]}),
        encoding="utf-8")


def _index_tree(root):
    return git(root, "write-tree").stdout.strip()


def _cf_untracked(ctx):
    """The closing commit of `07`: an untracked test product in the validated code, the commit would not take it →
    `exit 1`, no commit, the file's name and the two tasks; the index in its state before the call; called
    again with a `.gitignore` line and `--add .gitignore` `exit 0`, the product is not in the commit."""
    problems = []
    root, c = _pcm_repo(ctx)
    tools = _pcm_green_gate(ctx)
    (root / "src" / "app.py").write_text("x = 2\n", encoding="utf-8")
    (root / "config" / "x").mkdir(parents=True)
    (root / "config" / "x" / "password").write_text("1234567890123", encoding="utf-8")
    _cf_round(root, c)
    head, index = git(root, "rev-parse", "HEAD").stdout.strip(), _index_tree(root)
    r = _pcm(ctx, root, "--phase", "07", "--cycle", c, tools=tools)
    expect(r, 1, "config/x/password", "--add <fájl>", "--add .gitignore", "Újravalidálás nem kell",
           problems=problems, label="untracked product")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append("untracked product: the commit was created")
    if _index_tree(root) != index:
        problems.append("untracked product: the index is not in its state before the call")
    (root / ".gitignore").write_text("config/x/\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "07", "--cycle", c, "--add", ".gitignore", tools=tools)
    expect(r, 0, problems=problems, label=".gitignore + --add .gitignore")
    got = _files(root)
    if ".gitignore" not in got or "src/app.py" not in got or any(f.startswith("config/x/") for f in got):
        problems.append(f"after .gitignore: the commit's files are {sorted(got)}")
    return done(ctx, problems)


def _cf_changed(ctx):
    """A tracked file modified after the green round: the closing commit of `07` is `exit 1`, „új validálási kör
    kell”, with the file's name, without a commit."""
    problems = []
    root, c = _pcm_repo(ctx)
    tools = _pcm_green_gate(ctx)
    _cf_round(root, c)
    (root / "src" / "app.py").write_text("x = 3\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "07", "--cycle", c, tools=tools)
    expect(r, 1, "src/app.py", "új validálási kör kell", problems=problems, label="changed since the green round")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append("the commit was created")
    if "--add .gitignore" in (r.stdout + r.stderr):
        problems.append("it gave the .gitignore task for the changed file")
    return done(ctx, problems)


def _cf_add(ctx):
    """A new source file of the validated code: with `--add <file>` the closing commit of `07` is `exit 0`, the file is in the commit."""
    problems = []
    root, c = _pcm_repo(ctx)
    tools = _pcm_green_gate(ctx)
    (root / "src" / "new.py").write_text("y = 1\n", encoding="utf-8")
    _cf_round(root, c)
    expect(_pcm(ctx, root, "--phase", "07", "--cycle", c, tools=tools), 1, "src/new.py",
           problems=problems, label="without --add")
    expect(_pcm(ctx, root, "--phase", "07", "--cycle", c, "--add", "src/new.py", tools=tools), 0,
           problems=problems, label="--add src/new.py")
    if "src/new.py" not in _files(root):
        problems.append("src/new.py is not in the commit")
    return done(ctx, problems)


def _cf_pr_validate(ctx):
    """`--folder pr-validate`: compares with the last green full round of the PR round (even without a round in
    `validate/`); for a change after the round `exit 1`, with the `pr-validate/` path; on unchanged code `exit 0`."""
    problems = []
    root, c = _pcm_repo(ctx)
    tools = _pcm_green_gate(ctx)
    _cf_round(root, c, folder="pr-validate")
    (root / "src" / "app.py").write_text("x = 4\n", encoding="utf-8")
    expect(_pcm(ctx, root, "--phase", "07", "--cycle", c, "--folder", "pr-validate", tools=tools), 1,
           "pr-validate/", "src/app.py", problems=problems, label="pr-validate, changed")
    (root / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
    expect(_pcm(ctx, root, "--phase", "07", "--cycle", c, "--folder", "pr-validate", tools=tools), 0,
           problems=problems, label="pr-validate, unchanged")
    return done(ctx, problems)


def _cf_prestaged(ctx):
    """The user's pre-staged new file stays staged after the stop too (the index is restored from the
    copy), the cycle's folder does not."""
    problems = []
    root, c = _pcm_repo(ctx)
    tools = _pcm_green_gate(ctx)
    (root / "src" / "staged.py").write_text("s = 1\n", encoding="utf-8")
    git(root, "add", "src/staged.py")
    (root / "out").mkdir()
    (root / "out" / "run.log").write_text("x\n", encoding="utf-8")
    _cf_round(root, c)
    expect(_pcm(ctx, root, "--phase", "07", "--cycle", c, tools=tools), 1, "out/run.log",
           problems=problems, label="with a pre-staged file")
    staged = set(git(root, "diff", "--cached", "--name-only").stdout.split())
    if staged != {"src/staged.py"}:
        problems.append(f"staged after the stop: {sorted(staged)}")
    return done(ctx, problems)


def _fs_write(root):
    p = root / "specs" / "cycle-26-x" / "e2e" / "out.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("{}\n", encoding="utf-8")


def _fs_untracked(ctx):
    """A foreign untracked path under `specs/` (a test wrote under `specs/cycle-26-x/`): the closing commit of `07` and
    `06` is `exit 1`, no commit, with the folder's name and the task; with `--keep` `07` is
    `exit 0` (through the closing gate, the commit is created, the path is not in it); after deletion `06` is `exit 0`; the
    output of `validate-gate-check.py --stage close` is the same with the foreign path as without it."""
    problems = []
    root, c = _pcm_repo(ctx)
    tools = _pcm_green_gate(ctx)
    (root / c / "tasks.md").write_text("# Taskok\n\n- [x] T001 kész\n", encoding="utf-8")
    plain = script(ctx, "validate-gate-check.py", c, "--stage", "close", "--folder", "validate",
                   "--conventions", "conventions.md", cwd=root)
    _fs_write(root)
    gate = script(ctx, "validate-gate-check.py", c, "--stage", "close", "--folder", "validate",
                  "--conventions", "conventions.md", cwd=root)
    if (plain.returncode, plain.stdout) != (gate.returncode, gate.stdout):
        problems.append("the output of validate-gate-check --stage close changed because of the foreign path")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    msg = ("--message", "cycle-01: 06-implement - kész, validálásra kész")
    for phase, extra in (("07", ()), ("06", msg)):
        r = _pcm(ctx, root, "--phase", phase, "--cycle", c, *extra, tools=tools)
        expect(r, 1, "specs/cycle-26-x/", "--keep", "ideiglenes mappába", problems=problems, label=f"{phase}, foreign path")
        if git(root, "rev-parse", "HEAD").stdout.strip() != head:
            problems.append(f"{phase}, foreign path: the commit was created")
    r = _pcm(ctx, root, "--phase", "07", "--cycle", c, "--keep", "specs/cycle-26-x/", tools=tools)
    expect(r, 0, problems=problems, label="07, --keep")
    if git(root, "rev-parse", "HEAD").stdout.strip() == head or any(f.startswith("specs/cycle-26-x") for f in _files(root)):
        problems.append(f"07, --keep: the commit is missing or takes the path: {sorted(_files(root))}")
    shutil.rmtree(root / "specs" / "cycle-26-x")
    (root / c / "tasks.md").write_text("# Taskok\n\n- [x] T001 kész\n- [x] T002 kész\n", encoding="utf-8")
    expect(_pcm(ctx, root, "--phase", "06", "--cycle", c, *msg, tools=tools), 0, problems=problems,
           label="06, after deletion")
    return done(ctx, problems)


def _fs_planning_once(ctx):
    """In the planning phase (`03a`) the write boundary catches the foreign path — one stop, not two."""
    root, c = _pcm_repo(ctx)
    (root / c / "plan.md").write_text("# Terv\n", encoding="utf-8")
    _fs_write(root)
    r = _pcm(ctx, root, "--phase", "03a", "--cycle", c)
    problems = []
    expect(r, 1, "specs/cycle-26-x", problems=problems, label="03a, foreign path")
    if "nem követett út áll" in (r.stdout + r.stderr):
        problems.append("03a: next to the write boundary the foreign path's stop was printed too")
    return done(ctx, problems)


def _fs_own_stage(ctx):
    """The phase's own new `specs/` file is not foreign: `01` with a new `specs/roadmap.md` and `08` with a new
    `specs/test-conventions.md` are `exit 0`."""
    problems = []
    root = project(ctx, conventions(), files={"src/app.py": "x = 1\n"}, branch="feature/cycle-01-x")
    tools = _pcm_green_gate(ctx)
    c = "specs/cycle-01-x"
    (root / "specs").mkdir(exist_ok=True)
    (root / "specs" / "roadmap.md").write_text("# Roadmap\n\n## Cycle 01 — x\n", encoding="utf-8")
    (root / c).mkdir(parents=True)
    (root / c / "cycle-design-input.md").write_text("# Bemenet\n", encoding="utf-8")
    expect(_pcm(ctx, root, "--phase", "01", "--cycle", c, tools=tools), 0, problems=problems,
           label="01, new roadmap.md")
    (root / "specs" / "test-conventions.md").write_text("# Teszt-konvenciók\n", encoding="utf-8")
    (root / "docs-generated").mkdir()
    (root / "docs-generated" / "x.md").write_text("# x\n", encoding="utf-8")
    expect(_pcm(ctx, root, "--phase", "08", "--cycle", c, "--no-close", tools=tools), 0, problems=problems,
           label="08, new test-conventions.md")
    if "specs/test-conventions.md" not in _files(root):
        problems.append("08: specs/test-conventions.md is not in the commit")
    return done(ctx, problems)


def _subject(root):
    return git(root, "log", "-1", "--format=%s").stdout.strip()


def _files(root):
    return set(git(root, "show", "--name-only", "--format=", "HEAD").stdout.split())


def _pcm_table(ctx):
    """The rows of the phase table: the expected paths and the expected message."""
    problems = []
    root, c = _pcm_repo(ctx)
    tools = _pcm_green_gate(ctx)
    rows = [
        ("02", [], f"{c}/spec.md", "cycle-01: 02-spec", {f"{c}/spec.md"}),
        ("03a", [], f"{c}/plan.md", "cycle-01: 03a-code-plan", {f"{c}/plan.md"}),
        ("04", [], f"{c}/tasks.md", "cycle-01: 04-tasks", {f"{c}/tasks.md"}),
        ("05", [], f"{c}/analyze/analyze-report.md", "cycle-01: 05-analyze", {f"{c}/analyze/analyze-report.md"}),
        ("07", ["--add", "src/new.py"], "src/app.py", "cycle-01: 07-validate", {"src/app.py", "src/new.py"}),
        ("06", ["--message", "cycle-01: 06-implement - kész, validálásra kész"], f"{c}/tasks.md",
         "cycle-01: 06-implement - kész, validálásra kész", {f"{c}/tasks.md"}),
        ("manual-test-plan", [], f"{c}/manual-test-plan.md", "cycle-01: manual-test-plan",
         {f"{c}/manual-test-plan.md"}),
        ("01-repair", [], "specs/roadmap.md", "cycle-01: 01-cycles", {"specs/roadmap.md"}),
        ("08", ["--no-close"], "docs-generated/x.md", "cycle-01: 08-doc-sync",
         {"docs-generated/x.md", f"{c}/ale-spec.version"}),
    ]
    for phase, extra, touch, subject, must in rows:
        p = root / touch
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text((p.read_text(encoding="utf-8") if p.is_file() else "") + f"{phase}\n", encoding="utf-8")
        if phase == "07":
            (root / "src" / "new.py").write_text("y = 2\n", encoding="utf-8")
        r = _pcm(ctx, root, "--phase", phase, "--cycle", c, *extra, tools=tools)
        got = _files(root)
        if r.returncode != 0 or _subject(root) != subject or not must <= got:
            problems.append(f"{phase}: rc={r.returncode}, subject `{_subject(root)}`, files {sorted(got)} — "
                            f"{(r.stdout + r.stderr).strip()[-200:]}")
    # the tail of the closing message (the output of phase-close) in the row of 04
    return done(ctx, problems)


def _pcm_implement_code_left(ctx):
    """Closing `06` with an uncommitted code change (the tasks' commits are missing) does not
    commit: `exit 1`, with the file's name; after the code's commit it passes."""
    problems = []
    root, c = _pcm_repo(ctx)
    (root / "src" / "app.py").write_text("x = 7\n", encoding="utf-8")
    (root / c / "tasks.md").write_text("# Taskok\n\n- [x] T001 kész\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    msg = ("--message", "cycle-01: 06-implement - kész, validálásra kész")
    r = _pcm(ctx, root, "--phase", "06", "--cycle", c, *msg)
    if r.returncode != 1 or "src/app.py" not in (r.stdout + r.stderr) or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"uncommitted code: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    git(root, "commit", "-q", "-m", "cycle-01: T001", "src/app.py")
    r = _pcm(ctx, root, "--phase", "06", "--cycle", c, *msg)
    if r.returncode != 0 or _subject(root) != msg[1]:
        problems.append(f"after the code's commit: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    return done(ctx, problems)

def _pcm_spec_gate_stamp(ctx):
    """Closing `02` with a `Tervezésre kész` spec asks for the stamp of the `Kapu` line: with the unfilled
    line `exit 1`, with the commands of the two checks, without a commit; with the stamp it passes."""
    problems = []
    root, c = _pcm_repo(ctx)
    probe = ("import sys; sys.path.insert(0, sys.argv[1])\nfrom lang_keys import fld, st\n"
             "print(fld('f_status') + '\\n' + st('ready_for_plan') + '\\n' + fld('f_gate'))\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS)], cwd=ctx.workdir, stdin_devnull=True, timeout=60)
    f_status, ready, f_gate = r.stdout.strip().splitlines()
    spec = f"# Spec\n\n**{f_status}:** `{ready}`\n\n**{f_gate}:** {{stamp}}\n"
    (root / c / "spec.md").write_text(spec.format(stamp="_nincs még lefuttatva_"), encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    if r.returncode != 1 or "--paths-only" not in (r.stdout + r.stderr) or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"without the stamp: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    (root / c / "spec.md").write_text(spec.format(stamp="analyze-gate-check --paths-only, --temp-only — PASS (2026-10-20)"),
                                      encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    if r.returncode != 0 or _subject(root) != "cycle-01: 02-spec":
        problems.append(f"with the stamp: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    return done(ctx, problems)

def _pcm_roadmap_with_planning(ctx):
    """A planning phase closes its cycle's input items on the roadmap (`[ ]` → `[x] … → incorporated`): the `02`
    close stages the changed `specs/roadmap.md`; the external review's commit on the review branch does NOT —
    under review only the document changes, a roadmap change is `exit 1` without a commit, with the file (L40-D5);
    with the roadmap restored the review commit holds only the document; with an unchanged roadmap the `02`
    commit holds only the cycle's folder."""
    problems = []
    root, c = _pcm_repo(ctx)
    rm = root / "specs" / "roadmap.md"
    rm.write_text("# Roadmap\n\n## Cycle 01 — x\n\n### Input from prev cycle\n\n- [ ] a\n- [ ] b\n",
                  encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "roadmap inputs")

    def committed():
        return set(git(root, "show", "--name-only", "--format=", "HEAD").stdout.split())

    def close_item(item):
        rm.write_text(rm.read_text(encoding="utf-8").replace(f"- [ ] {item}\n", f"- [x] {item} → incorporated: spec.md\n"),
                      encoding="utf-8")
        (root / c / "spec.md").write_text((root / c / "spec.md").read_text(encoding="utf-8") + item + "\n",
                                          encoding="utf-8")

    git(root, "switch", "-q", "-c", "feature/cycle-01-x--review-02")
    close_item("a")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "external-review", "--review-of", "02", "--cycle", c)
    out = r.stdout + r.stderr
    if r.returncode != 1 or "specs/roadmap.md" not in out or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"external-review with a roadmap change: rc={r.returncode} — {out.strip()[-240:]}")
    git(root, "checkout", "-q", "--", "specs/roadmap.md")
    r = _pcm(ctx, root, "--phase", "external-review", "--review-of", "02", "--cycle", c)
    if r.returncode != 0 or "specs/roadmap.md" in committed() or f"{c}/spec.md" not in committed():
        problems.append(f"external-review, roadmap restored: rc={r.returncode} {sorted(committed())} — "
                        f"{(r.stdout + r.stderr).strip()[-240:]}")
    git(root, "switch", "-q", "feature/cycle-01-x")
    close_item("b")
    r = _pcm(ctx, root, "--phase", "02", "--no-close", "--cycle", c)
    dirty = git(root, "status", "--porcelain").stdout.strip()
    if r.returncode != 0 or "specs/roadmap.md" not in committed() or dirty:
        problems.append(f"02: rc={r.returncode} committed={sorted(committed())} dirty={dirty!r} — "
                        f"{(r.stdout + r.stderr).strip()[-240:]}")
    (root / c / "spec.md").write_text((root / c / "spec.md").read_text(encoding="utf-8") + "y\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--no-close", "--cycle", c)
    if r.returncode != 0 or "specs/roadmap.md" in committed():
        problems.append(f"unchanged roadmap: rc={r.returncode} {sorted(committed())}")
    return done(ctx, problems)

def _pcm_doc_sync_temp(ctx):
    """Closing `08` with a cycle and the root `temp/` doc-sync work file does not
    commit: `exit 1`, with the move's target; with the file put into the cycle's folder it passes."""
    problems = []
    root, c = _pcm_repo(ctx)
    (root / "docs-generated").mkdir(exist_ok=True)
    (root / "docs-generated" / "x.md").write_text("# X\n", encoding="utf-8")
    (root / "temp").mkdir()
    (root / "temp" / "doc-sync-plan.md").write_text("# Terv\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "08", "--cycle", c, "--no-close")
    if r.returncode != 1 or c not in (r.stdout + r.stderr) or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"temp/: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    (root / "temp" / "doc-sync-plan.md").rename(root / c / "doc-sync-plan.md")
    r = _pcm(ctx, root, "--phase", "08", "--cycle", c, "--no-close")
    if r.returncode != 0 or _subject(root) != "cycle-01: 08-doc-sync":
        problems.append(f"in the cycle's folder: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    return done(ctx, problems)

def _pcm_doc_sync_open(ctx):
    """Closing `08` with an unticked `doc-sync-plan.md` item or an open `doc-sync-questions.md`
    question does not commit (`exit 1`, the file and the count in the output) — the same condition
    that the entry of `09a` measures; with every item `[x]` and the questions answered it passes."""
    problems = []
    root, c = _pcm_repo(ctx)
    (root / "docs-generated").mkdir(exist_ok=True)
    (root / "docs-generated" / "x.md").write_text("# X\n", encoding="utf-8")
    (root / c / "doc-sync-plan.md").write_text("# Terv\n\n- [x] a.md — új\n- [ ] b.md — új\n", encoding="utf-8")
    (root / c / "doc-sync-questions.md").write_text("# Kérdések\n\n- [ ] Q01 — út?\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "08", "--cycle", c, "--no-close")
    out = r.stdout + r.stderr
    if r.returncode != 1 or "doc-sync-plan.md: 1" not in out or "doc-sync-questions.md: 1" not in out \
            or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"open item: rc={r.returncode} — {out.strip()[-240:]}")
    (root / c / "doc-sync-plan.md").write_text("# Terv\n\n- [x] a.md — új\n- [x] b.md — új\n", encoding="utf-8")
    (root / c / "doc-sync-questions.md").write_text("# Kérdések\n\n- [x] Q01 — út? → (b)\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "08", "--cycle", c, "--no-close")
    if r.returncode != 0 or _subject(root) != "cycle-01: 08-doc-sync":
        problems.append(f"all done: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    return done(ctx, problems)

def _pcm_src1_open(ctx):
    """Closing `06` does not commit (`exit 1`, `SRC1` in the output) if an instance ran on the `implement_sources`
    point, but its line is missing from the `Források` subsection of `check-log.md` — the same
    measurement that the entry of `07` does; with the line it passes."""
    problems = []
    root, c = _pcm_repo(ctx)
    res = root / c / "plugins/implement_sources/attempt-01/07-kb"
    res.mkdir(parents=True)
    (res / "result.json").write_text('{"contract": 1, "status": "PASS", "message": "1 page"}\n', encoding="utf-8")
    log = root / c / "test-report/implement/check-log.md"
    log.parent.mkdir(parents=True)
    log.write_text("# Check log\n\n- T001 ok\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "06", "--cycle", c, "--no-close", "--message", "cycle-01: 06-implement")
    out = r.stdout + r.stderr
    if r.returncode != 1 or "SRC1" not in out or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"missing Források line: rc={r.returncode} — {out.strip()[-240:]}")
    log.write_text("# Check log\n\n## Források — kódolási szabályok\n\n"
                   "- 07-kb: Coding standards — https://kb.example/pages/1\n\n- T001 ok\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "06", "--cycle", c, "--no-close", "--message", "cycle-01: 06-implement")
    out = r.stdout + r.stderr
    if "SRC1" in out:
        problems.append(f"SRC1 even with the Források line: rc={r.returncode} — {out.strip()[-240:]}")
    return done(ctx, problems)


def _pcm_src1_roadmap(ctx):
    """Closing `01` does not commit (`exit 1`, `SRC1`) if an instance ran on the `cycle_open_sources` point, but the
    `Források` field is missing from the roadmap's cycle block (live Copilot trial: the gap only came out at the gate of `02`,
    where the skill may not touch the roadmap); with the field it passes."""
    problems = []
    root, c = _pcm_repo(ctx)
    res = root / c / "plugins/cycle_open_sources/attempt-01/03-knowledge-base"
    res.mkdir(parents=True)
    (res / "result.json").write_text('{"contract": 1, "status": "PASS", "message": "2 pages"}\n', encoding="utf-8")
    (root / c / "cycle-design-input.md").write_text("# Bemenet\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "01", "--cycle", c, "--no-close")
    out = r.stdout + r.stderr
    if r.returncode != 1 or "SRC1" not in out or "roadmap.md" not in out \
            or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"missing Források field: rc={r.returncode} — {out.strip()[-240:]}")
    (root / "specs/roadmap.md").write_text(
        "# Roadmap\n\n## Cycle 01 — x\n\n**Források — a ciklus bemenete:**\n"
        "- 03-knowledge-base: Spring Boot standards — https://kb.example/pages/1\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "01", "--cycle", c, "--no-close")
    out = r.stdout + r.stderr
    if "SRC1" in out or r.returncode != 0:
        problems.append(f"stopped even with the Források field: rc={r.returncode} — {out.strip()[-240:]}")
    return done(ctx, problems)


def _pcm_outside(ctx):
    problems = []
    root, c = _pcm_repo(ctx)
    (root / c / "spec.md").write_text("# Spec\n\nmódosítva\n", encoding="utf-8")
    (root / "README.md").write_text("a felhasználó saját fájlja\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    if r.returncode != 1 or "--keep" not in (r.stdout + r.stderr) \
            or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"OUTSIDE: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c, "--keep", "README.md")
    if r.returncode != 0 or _subject(root) != "cycle-01: 02-spec" or "README.md" in _files(root):
        problems.append(f"after --keep: rc={r.returncode} subject `{_subject(root)}` — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _pcm_no_vcs(ctx):
    root = project(ctx, conventions(vcs=False), vcs=False, cycle="cycle-01-x",
                   files={"specs/roadmap.md": "# Roadmap\n"})
    r = _pcm(ctx, root, "--phase", "03b", "--cycle", "specs/cycle-01-x")
    problems = []
    if r.returncode != 0 or (root / ".git").exists():
        problems.append(f"No-VCS: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _pcm_missing_script(ctx):
    """A missing framework script → `exit 2`, no silent skip (on the scripts' copy)."""
    import shutil
    base = ctx.workdir / "keret"
    tools = base / "scripts"
    shutil.copytree(SCRIPTS, tools, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(SCRIPTS.parent / "lang", base / "lang")
    (tools / "secrets-check.py").unlink()
    root, c = _pcm_repo(ctx)
    (root / c / "spec.md").write_text("# Spec\n\nx\n", encoding="utf-8")
    r = ctx.run([sys.executable, str(tools / "phase-commit.py"), "--phase", "02", "--cycle", c],
                cwd=root, env=dict(os.environ, **GIT_ENV), stdin_devnull=True, timeout=120)
    problems = []
    if r.returncode != 2 or "/as-version --verify" not in (r.stdout + r.stderr):
        problems.append(f"missing secrets-check.py: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _pcm_quick_flow(ctx):
    cyc = "cycle-02_quick-flow_fix"
    root, c = _pcm_repo(ctx, cyc)
    (root / c / "spec-plan.md").write_text("# Spec-plan\n", encoding="utf-8")
    problems = []
    r = _pcm(ctx, root, "--phase", "quick-flow-1", "--cycle", c)
    if r.returncode != 2:
        problems.append(f"quick-flow without --message: rc={r.returncode}")
    r = _pcm(ctx, root, "--phase", "quick-flow-1", "--cycle", c, "--message", "ABC-1: spec-plan jóváhagyva")
    if r.returncode != 0 or _subject(root) != "ABC-1: spec-plan jóváhagyva":
        problems.append(f"quick-flow-1: rc={r.returncode} subject `{_subject(root)}` — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


# ── secrets-check — the secret literal of the bug material and the analysis ──

LEAK = "log: API_TOKEN=abcd1234efgh5678\n"


def _sx_paths(ctx):
    """`--paths` → the literal stops (`file:line`), without the parameter it stays a warning."""
    bug = "specs/cycle-01-x/bugfix-01/bug-report.md"
    root = project(ctx, conventions(), files={bug: "# Hiba\n\n" + LEAK,
                                              ".alespec-issues/01-x.md": "# Elemzés\n\n" + LEAK})
    problems = []
    r = script(ctx, "secrets-check.py", "--paths", "specs/cycle-01-x/bugfix-01", cwd=root)
    expect(r, 1, f"{bug}:3", "API_TOKEN=***", problems=problems, label="--paths bugfix-01")
    r = script(ctx, "secrets-check.py", "--paths", ".alespec-issues", cwd=root)
    expect(r, 1, ".alespec-issues/01-x.md:3", problems=problems, label="--paths .alespec-issues")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 0, ".alespec-issues/01-x.md:3", problems=problems, label="without the parameter (warning)")
    if "abcd1234efgh5678" in (r.stdout + r.stderr):
        problems.append("the output also printed the secret's value")
    return done(ctx, problems)


def _pcm_bugfix_secret(ctx):
    """The commit of `report-bug-fix` stops on the bug material's secret; the reason (stderr) is in the output."""
    root, c = _pcm_repo(ctx)
    (root / c / "bugfix-01").mkdir()
    (root / c / "bugfix-01" / "bug-report.md").write_text("# Hiba\n\n" + LEAK, encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    problems = []
    r = _pcm(ctx, root, "--phase", "report-bug-fix", "--cycle", c, "--bugfix", "01")
    expect(r, 1, f"{c}/bugfix-01/bug-report.md:3", "API_TOKEN=***", problems=problems, label="report-bug-fix with a secret")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append("a commit was made despite the secret")
    (root / c / "bugfix-01" / "bug-report.md").write_text("# Hiba\n\nlog: API_TOKEN=***\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "report-bug-fix", "--cycle", c, "--bugfix", "01")
    if r.returncode != 0 or _subject(root) != "cycle-01: report-bug 01":
        problems.append(f"after masking: rc={r.returncode} subject `{_subject(root)}` — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


# ── secrets-check — the exception list of intentionally tracked test keys ───

KEY = "-----BEGIN PRIVATE KEY-----\n" + "A" * 64 + "\n-----END PRIVATE KEY-----\n"
EXC = ".alespec-env/secret-exceptions.txt"


def _sx_exceptions(ctx):
    """A tracked key on the list warns (`exit 0`); one off the list stops with the two
    paths; a tracked file under `.alespec-secrets/` stops even on the list; the loader does not read
    the list as `NAME=value` lines."""
    root = project(ctx, conventions(), files={"config/dev.key": KEY, ".alespec-secrets/token.txt": "x\n",
                                              ".alespec-env/README.md": "x\n"})
    problems = []
    # without the `.gitignore` rule the folder itself is a stop (the rule missing or commented out)
    (root / ".gitignore").write_text("#.alespec-secrets/*\n", encoding="utf-8")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 1, ".gitignore", problems=problems, label="the rule commented out")
    (root / ".gitignore").write_text(".alespec-secrets/*\n!.alespec-secrets/README.md\n", encoding="utf-8")
    git(root, "rm", "-q", "--cached", ".alespec-secrets/token.txt")
    git(root, "add", ".gitignore")
    git(root, "commit", "-q", "-m", "untrack")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 1, "config/dev.key", EXC, "chore: secret-exceptions", "git rm --cached",
           problems=problems, label="key off the list")
    (root / EXC).write_text("# tesztkulcsok\nconfig/dev.key # helyi teszt=tanúsítvány kulcsa\n", encoding="utf-8")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 0, "config/dev.key", problems=problems, label="key on the list (warning)")
    git(root, "add", "-f", ".alespec-secrets/token.txt")
    git(root, "commit", "-q", "-m", "token")
    (root / EXC).write_text("config/dev.key # teszt\n.alespec-secrets/token.txt # nem hat\n", encoding="utf-8")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 1, ".alespec-secrets/token.txt", "pull", problems=problems, label=".alespec-secrets/ even on the list")
    probe = ("import sys; sys.path.insert(0, sys.argv[1]); import secrets_env as s; "
             "print(s.read_folder(s.find_root() / '.alespec-env'))")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS)], cwd=root, stdin_devnull=True, timeout=60)
    if r.returncode != 0 or "tanúsítvány" in r.stdout or "teszt" in r.stdout:
        problems.append(f"the loader also read the exception list: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _sx_staged(ctx):
    """A not yet committed, staged private key (before the commit of the phase-start worktree check):
    stops, the task asks for the origin per key, and also gives undoing the stage;
    the same key passes on the exception list (`exit 0`)."""
    root = project(ctx, conventions(), files={".alespec-env/README.md": "x\n"})
    problems = []
    (root / "certs").mkdir()
    (root / "certs" / "dev.key").write_text(KEY, encoding="utf-8")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 0, problems=problems, label="untracked key")
    git(root, "add", "certs/dev.key")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 1, "certs/dev.key", "honnan való", "helyben generált", "git remote -v",
           "git restore --staged", "csak a keret titok-védelmét engedi át",
           problems=problems, label="staged key")
    (root / EXC).write_text("certs/dev.key # helyben generált: helyi teszt-tanúsítvány\n", encoding="utf-8")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 0, "certs/dev.key", problems=problems, label="staged key on the list")
    return done(ctx, problems)


def _pcm_secret_exception(ctx):
    """The path of #1 in the phase commit: the staged deletion after `git rm --cached` is `OUTSIDE`
    (without a commit); after the commit stopping on the key the `chore` commit narrowed to the list
    (a staged deletion stays in the index), then the phase commit passes; a non-adding change of the
    list and another `.alespec-env/` file are `OUTSIDE`."""
    c = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 01 — x\n", f"{c}/spec.md": "# Spec\n",
                          "config/dev.key": KEY, "src/old.txt": "régi\n"},
                   branch="feature/cycle-01-x")
    problems = []
    (root / c / "spec.md").write_text("# Spec\n\nmódosítva\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    # the old advice: git rm --cached → the staged deletion may not slip into the phase commit
    git(root, "rm", "-q", "--cached", "config/dev.key")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    expect(r, 1, "config/dev.key", "OUTSIDE", problems=problems, label="after git rm --cached")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append("the staged deletion got into a commit")
    git(root, "reset", "-q", "--", "config/dev.key")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    expect(r, 1, EXC, problems=problems, label="tracked key in the phase commit")
    # „test key” → one line into the list, the commit narrowed to the list; a staged deletion stays
    (root / ".alespec-env").mkdir(exist_ok=True)
    (root / EXC).write_text("config/dev.key # helyi teszt-kulcs, A=B\n", encoding="utf-8")
    git(root, "rm", "-q", "--cached", "src/old.txt")
    git(root, "add", EXC)
    git(root, "commit", "-q", "-m", "chore: secret-exceptions — config/dev.key", "--", EXC)
    if _files(root) != {EXC}:
        problems.append(f"the narrowed commit took something else too: {sorted(_files(root))}")
    if "src/old.txt" not in git(root, "diff", "--cached", "--name-only").stdout:
        problems.append("the staged deletion did not stay in the index")
    git(root, "reset", "-q", "--", "src/old.txt")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    if r.returncode != 0 or _subject(root) != "cycle-01: 02-spec":
        problems.append(f"after the list: rc={r.returncode} subject `{_subject(root)}` — {(r.stdout + r.stderr).strip()[-240:]}")
    # a non-adding change of the list and another `.alespec-env/` file are a violation
    (root / c / "spec.md").write_text("# Spec\n\nújra\n", encoding="utf-8")
    (root / EXC).write_text("config/other.key # átírva\n", encoding="utf-8")
    (root / ".alespec-env" / "sonar.env").write_text("SONAR_MODE=none\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    expect(r, 1, EXC, ".alespec-env/sonar.env", "OUTSIDE", problems=problems, label="non-adding change")
    return done(ctx, problems)


# ── the convention request file: gitignored, the write boundary does not see it ─

def _pcm_request_file(ctx):
    """With the `.alespec-requests/conventions-NN.md` request file the planning phase commit
    passes (the folder is gitignored); a change of a tracked file (`conventions.md`) is `OUTSIDE`."""
    c = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 01 — x\n", f"{c}/spec.md": "# Spec\n",
                          ".gitignore": ".alespec-requests/*\n!.alespec-requests/README.md\n",
                          ".alespec-requests/README.md": "x\n"},
                   branch="feature/cycle-01-x")
    problems = []
    (root / ".alespec-requests" / "conventions-01.md").write_text("# Kérés\n\nSonar-küszöb: 80%\n", encoding="utf-8")
    (root / c / "spec.md").write_text("# Spec\n\nx\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    if r.returncode != 0 or _subject(root) != "cycle-01: 02-spec":
        problems.append(f"with the request file: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    (root / c / "spec.md").write_text("# Spec\n\ny\n", encoding="utf-8")
    (root / "conventions.md").write_text(conventions() + "\nátírva\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    expect(r, 1, "conventions.md", "OUTSIDE", problems=problems, label="conventions.md rewritten")
    return done(ctx, problems)


# ── alespec-issue — the customer-data filter (`scan --strict`, the gate of `send`) ──

ISSUE_CONV = ("# K\n\n**Konvenciók formátuma:** 10\n\n## Ale-spec hibajelentés\n\n"
              "**Hibajelentés célja:** `{target}`\n**Projekt-kód:** PRJ-42\n{terms}"
              "**Hibajelentés parancs:** cp {{file}} ../sent-issue.md\n")
ISSUE_FULL = ("# A keret elakadt az apps/acme-bank/login modulon\n\n**Érintett ciklus:** cycle-03-login\n"
              "**Fázis:** as-implement\n\n## Mi történt\n\napps/acme-bank/login — cluster-x/dev01\n\n"
              "### ACME 3-rétegű architektúra leképezése\n")
ISSUE_PUBLIC = ("# A keret elakadt egy modulon\n\n**Érintett ciklus:** cycle-03-<app>\n**Fázis:** as-implement\n\n"
                "## Mi történt\n\napps/<app>/<modul> — <klaszter>/<környezet>\n")
TERMS = "**Ügyfél-kifejezések:** acme-bank, Cluster X, ACME\n"


def _issue_repo(ctx, target="command", terms=TERMS):
    root = project(ctx, ISSUE_CONV.format(target=target, terms=terms),
                   files={".alespec-issues/01-x.md": ISSUE_FULL, ".alespec-issues/01-x.public.md": ISSUE_PUBLIC})
    return root


def _ai_no_jira(ctx):
    """The Jira target was removed: `Hibajelentés célja: jira` → `exit 2` with the unknown target and the
    remaining targets (`alespec-repo` · `command` · `helyben`); a Jira ticket can be opened through the `command`
    target (the `jira` factory plugin works on the cycle's points, not on the framework bug report)."""
    problems = []
    root = _issue_repo(ctx, target="jira")
    r = script(ctx, "alespec-issue.py", "send", ".alespec-issues/01-x.md", "--body", ".alespec-issues/01-x.public.md",
               "--dry-run", cwd=root)
    expect(r, 2, "jira", "alespec-repo · command", problems=problems, label="jira target")
    if "· jira ·" in (r.stdout or "") + (r.stderr or ""):
        problems.append("`jira` is still among the allowed targets")
    return done(ctx, problems)


def _ai_scan_strict(ctx):
    """`scan --strict`: the structure of the 2.3 patterns with made-up names — the hyphenated, underscored,
    spaced and capitalized forms too — is `exit 1`; the sendable version is clean; the project code is not
    a match; from a `--terms` file too; without `--strict` it informs (`exit 0`)."""
    root = _issue_repo(ctx)
    problems = []
    r = script(ctx, "alespec-issue.py", "scan", "--strict", ".alespec-issues/01-x.md", cwd=root)
    expect(r, 1, "customer-term", problems=problems, label="analysis")
    lines = {l.split("\t")[1] for l in r.stdout.splitlines() if l.startswith("customer-term")}
    if not {"1", "8", "10"} <= lines:
        problems.append(f"not every line flagged (1, 8, 10 needed): {sorted(lines)}")
    r = script(ctx, "alespec-issue.py", "scan", "--strict", ".alespec-issues/01-x.public.md", cwd=root)
    expect(r, 0, problems=problems, label="sendable version")
    (root / "code.md").write_text("# [PRJ-42] cím\n\nPRJ-42\n", encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "scan", "--strict", "code.md", cwd=root)
    expect(r, 0, problems=problems, label="the project code")
    (root / "terms.txt").write_text("# ideiglenes\nlogin\n", encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "scan", "--strict", "--terms", "terms.txt", ".alespec-issues/01-x.public.md", cwd=root)
    expect(r, 0, problems=problems, label="--terms (no `login` in the public one)")
    r = script(ctx, "alespec-issue.py", "scan", "--strict", "--terms", "terms.txt", ".alespec-issues/01-x.md", cwd=root)
    expect(r, 1, problems=problems, label="--terms")
    r = script(ctx, "alespec-issue.py", "scan", ".alespec-issues/01-x.md", cwd=root)
    expect(r, 0, problems=problems, label="without --strict")
    return done(ctx, problems)


def _ai_send_gate(ctx):
    """The gate of `send`: the sendable version goes out (`command` target: the command sees the `.public.md`),
    the `Továbbítva` line goes into the analysis; the term in the sendable version's title or in
    the cycle's name → `exit 1`, no sending (with `--dry-run` too); the missing field →
    `exit 2` with the command; with `nincs — <reason>` the patterns stay; with the `helyben` target it is not needed."""
    problems = []
    root = _issue_repo(ctx)
    sent = root.parent / "sent-issue.md"
    pub = ".alespec-issues/01-x.public.md"
    (root / pub).write_text(ISSUE_PUBLIC.replace("egy modulon", "az ACME modulon"), encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "send", ".alespec-issues/01-x.md", "--body", pub, "--dry-run", cwd=root)
    expect(r, 1, "customer-term", problems=problems, label="term in the title (dry-run)")
    (root / pub).write_text(ISSUE_PUBLIC.replace("cycle-03-<app>", "cycle-03-acme-bank-login"), encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "send", ".alespec-issues/01-x.md", "--body", pub, cwd=root)
    expect(r, 1, "customer-term", problems=problems, label="term in the cycle's name")
    if sent.exists():
        problems.append("sending happened despite the stop")
    (root / pub).write_text(ISSUE_PUBLIC, encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "send", ".alespec-issues/01-x.md", "--body", pub, cwd=root)
    if r.returncode != 0 or not sent.is_file() or "acme" in sent.read_text(encoding="utf-8").lower():
        problems.append(f"sendable version: rc={r.returncode}, sent: {sent.is_file()} — {(r.stdout + r.stderr).strip()[-200:]}")
    if "Továbbítva" not in (root / ".alespec-issues/01-x.md").read_text(encoding="utf-8") \
            or "Továbbítva" in (root / pub).read_text(encoding="utf-8"):
        problems.append("the `Továbbítva` line did not go into the analysis")
    root2 = ctx.workdir / "b"
    root2.mkdir()
    (root2 / "conventions.md").write_text(ISSUE_CONV.format(target="command", terms=""), encoding="utf-8")
    (root2 / ".alespec-issues").mkdir()
    (root2 / ".alespec-issues" / "01-x.md").write_text(ISSUE_PUBLIC, encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "send", ".alespec-issues/01-x.md", "--dry-run", cwd=root2)
    expect(r, 2, "/as-project-setup issue-report", problems=problems, label="missing Ügyfél-kifejezések")
    (root2 / "conventions.md").write_text(ISSUE_CONV.format(target="command", terms="**Ügyfél-kifejezések:** nincs — belső eszköz, ügyfél nélkül\n"), encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "send", ".alespec-issues/01-x.md", "--dry-run", cwd=root2)
    expect(r, 0, problems=problems, label="`nincs — <reason>`")
    (root2 / "conventions.md").write_text(ISSUE_CONV.format(target="helyben", terms=""), encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "send", ".alespec-issues/01-x.md", cwd=root2)
    expect(r, 0, problems=problems, label="helyben, without the field")
    r = script(ctx, "alespec-issue.py", "next", "y", cwd=root)
    expect(r, 0, ".alespec-issues/02-y.md", problems=problems, label="the .public.md is not a separate number")
    return done(ctx, problems)


def _ai_github_labels(ctx):
    """The GitHub path (`gh`, with the stub, without a token): on an empty label set `send` creates
    the `reported`, `alespec-issue`, `project:`, `phase:`, `platform:` labels with the fixed
    color, and `issue create` takes all five, without `--assignee` and `--milestone`;
    if `label create` fails with `403`, the label is dropped, the `dropped` line is printed, the sending is
    `exit 0`. The command of `--dry-run` shows `reported` too."""
    problems = []
    root = project(ctx, ISSUE_CONV.format(target="alespec-repo", terms=TERMS),
                   files={".alespec-issues/01-x.md": ISSUE_FULL, ".alespec-issues/01-x.public.md": ISSUE_PUBLIC},
                   remote=True)
    # the scripts from the project's `.claude/scripts/`, the platform from the registry (`platform:` label)
    shutil.copytree(SCRIPTS, root / ".claude" / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    (root / ".claude" / "alespec-install.json").write_text(json.dumps(
        {"schema": 2, "platform": "claude", "version": "v1.0.0", "branch": "main", "commit": "0" * 40,
         "dirty": False, "prompt_lang": "hu", "project_lang": "hu"}), encoding="utf-8")
    tools = ROOT / "tests" / "tools"
    env = dict(os.environ, **GIT_ENV, PATH=f"{tools}{os.pathsep}{os.environ.get('PATH', '')}",
               ALESPEC_ISSUE_REPO="alespec/fixture", ALESPEC_ISSUE_GITHUB_TOKEN="")
    state = Path(str(ctx.workdir / "remote.git") + ".gh-stub.json")
    pub = ".alespec-issues/01-x.public.md"

    def send(*extra, deny=False):
        e = dict(env, GH_STUB_DENY_LABEL_CREATE="1" if deny else "0")
        return ctx.run([sys.executable, str(root / ".claude" / "scripts" / "alespec-issue.py"), "send",
                        ".alespec-issues/01-x.md", "--body", pub, *extra],
                       cwd=root, env=e, stdin_devnull=True, timeout=120)

    want = {"reported": "fbca04", "alespec-issue": "5319e7", "project:PRJ-42": "0e8a16",
            "phase:as-implement": "1d76db", "platform:claude": "c5def5"}
    r = send("--dry-run")
    expect(r, 0, "--label reported", problems=problems, label="--dry-run")
    if "--assignee" in r.stdout or "--milestone" in r.stdout:
        problems.append("--dry-run: --assignee or --milestone stands in the command")
    r = send()
    expect(r, 0, "reported", problems=problems, label="empty label set")
    st = json.loads(state.read_text()) if state.is_file() else {"labels": [], "issues": []}
    got = {lb["name"]: lb["color"] for lb in st.get("labels", [])}
    if got != want:
        problems.append(f"the created labels: {got} (expected: {want})")
    issue = (st.get("issues") or [{}])[-1]
    if sorted(issue.get("labels", [])) != sorted(want):
        problems.append(f"the issue's labels: {issue.get('labels')}")
    if any(a in ("--assignee", "--milestone") for a in issue.get("args", [])):
        problems.append("issue create got the --assignee or --milestone switch")
    # the missing permission: the label is dropped, the sending passes
    state.write_text(json.dumps({"labels": [], "issues": []}), encoding="utf-8")
    (root / ".alespec-issues" / "01-x.md").write_text(ISSUE_FULL, encoding="utf-8")
    r = send(deny=True)
    expect(r, 0, "kimaradtak", problems=problems, label="label create 403")
    st = json.loads(state.read_text())
    if st.get("labels") or (st.get("issues") or [{}])[-1].get("labels"):
        problems.append(f"with 403 a label got onto the issue: {st}")
    if len(st.get("issues", [])) != 1:
        problems.append("with 403 the issue was not created")
    return done(ctx, problems)


# ── product-text-check — the ban on customer-identifying names (PT11) ────────

def _pt11(ctx):
    """An old customer name written in — in hyphenated, spaced and capitalized form — is `exit 1`; the
    neutral example name passes. (The name does not stand readably in the test's source either: reversed.)"""
    old = "nigol-ycagel"[::-1]
    root = ctx.workdir / "repo"
    (root / "prompts").mkdir(parents=True)
    (root / "docs").mkdir()
    (root / "docs" / "x.md").write_text(f"# Példa\n\napps/{old}/src\n\n{old.replace('-', ' ').title()} gomb\n",
                                        encoding="utf-8")
    problems = []
    r = ctx.run([sys.executable, str(SCRIPTS / "product-text-check.py"), "--root", str(root), "--check"],
                stdin_devnull=True, timeout=60)
    if r.returncode != 1 or r.stdout.count("PT11") < 2:
        problems.append(f"old name: rc={r.returncode} — {r.stdout.strip()[-240:]}")
    (root / "docs" / "x.md").write_text("# Példa\n\napps/acme-login/src\n\nAcme login gomb\n", encoding="utf-8")
    r = ctx.run([sys.executable, str(SCRIPTS / "product-text-check.py"), "--root", str(root), "--check"],
                stdin_devnull=True, timeout=60)
    if r.returncode != 0:
        problems.append(f"neutral name: rc={r.returncode} — {r.stdout.strip()[-240:]}")
    return done(ctx, problems)


# ── context reduction: terse gate output, PT12, on-demand dependency ─────────

def _ag_terse(ctx):
    """The gate mode's output is terse (the summary line, without inventory and matrix); `--verbose`
    gives the full one; the output of `--emit-slices` is independent of `--verbose` (unchanged)."""
    c = "specs/cycle-01-x"
    spec = "# Spec\n\n**Státusz:** Tervezésre kész\n\n## Definition of Done\n\n- [ ] DoD-01 — x\n"
    plan = "# Plan\n\n**Státusz:** Piszkozat\n\n## Cél és megközelítés\n\nx\n"
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={f"{c}/spec.md": spec, f"{c}/plan.md": plan, f"{c}/tasks.md": "# Tasks\n",
                          "specs/roadmap.md": "# Roadmap\n"})
    problems = []
    r = script(ctx, "analyze-gate-check.py", c, cwd=root)
    out = r.stdout
    if "EREDMÉNY:" not in out or "--verbose" not in out:
        problems.append(f"terse: no summary line — {out.strip()[-200:]}")
    rv = script(ctx, "analyze-gate-check.py", c, "--verbose", cwd=root)
    if rv.returncode != r.returncode or "EREDMÉNY:" in rv.stdout:
        problems.append(f"--verbose: rc={rv.returncode} (terse: {r.returncode}) — {rv.stdout.strip()[-200:]}")
    e1 = script(ctx, "analyze-gate-check.py", c, "--emit-slices", cwd=root)
    e2 = script(ctx, "analyze-gate-check.py", c, "--emit-slices", "--verbose", cwd=root)
    if e1.stdout != e2.stdout or "EREDMÉNY:" in e1.stdout:
        problems.append("the output of --emit-slices depends on --verbose, or became terse")
    return done(ctx, problems)


def _pt12(ctx):
    """A skill description longer than 150 characters is `exit 1` (`PT12`); the agent's does not count."""
    import json as _json
    root = ctx.workdir / "repo"
    (root / "prompts" / "lang" / "hu").mkdir(parents=True)
    data = {"as-x": "alespec — " + "a" * 160,
            "as-y": {"description": "b" * 400, "role": "c"}}
    (root / "prompts" / "lang" / "hu" / "descriptions.json").write_text(_json.dumps(data), encoding="utf-8")
    problems = []
    r = ctx.run([sys.executable, str(SCRIPTS / "product-text-check.py"), "--root", str(root), "--check"],
                stdin_devnull=True, timeout=60)
    if r.returncode != 1 or "PT12" not in r.stdout or "as-y" in r.stdout:
        problems.append(f"PT12: rc={r.returncode} — {r.stdout.strip()[-240:]}")
    return done(ctx, problems)


def _on_demand_deps(ctx):
    """The block loaded on demand is the skill's dependency: a change of `quality-check-spec.md`
    brings `02` into scope (otherwise a narrower test would silently run)."""
    from . import deps
    problems = []
    item = deps.skills()["02-write-spec"]
    for rel in ("shared/quality-check-spec.md", "shared/drift.md", "shared/fix-mode-spec.md"):
        if rel not in item.shared:
            problems.append(f"missing from the dependencies of 02: {rel}")
    return done(ctx, problems)


# ── test-substance-check — the JS/TS test body after the parameter list ─────

PW_CASES = {
    "e2e/destructured.spec.ts": ('test("pw", async ({ page }, testInfo) => {\n  await page.goto("/");\n'
                                 '  expect(await page.title()).toBe("x");\n});\n', 0),
    "e2e/empty.spec.ts": ('test("üres", async ({ page }) => { });\n', 1),
    "e2e/function.spec.ts": ('it("fn", function ({ page }) {\n  expect(x).toEqual({ a: "}" });\n});\n', 0),
    "e2e/step.spec.ts": ('test("lépés", async ({ page }) => {\n  await test.step("nyit", async () => {'
                         ' await page.goto("/"); });\n  expect(1).toBe(1);\n});\n', 0),
}


def _tsc_playwright(ctx):
    """The brace of a destructured parameter (`async ({ page }, testInfo) => { … }`) is not the
    body; an empty body stays empty; the `function (…)` form and the nested `test.step` are fine."""
    files = {path: text for path, (text, _) in PW_CASES.items()}
    root = project(ctx, conventions(), cycle="cycle-01-x", files=files)
    problems = []
    for path, (_, code) in PW_CASES.items():
        r = script(ctx, "test-substance-check.py", "specs/cycle-01-x", "--files", path, cwd=root)
        expect(r, code, problems=problems, label=path)
    return done(ctx, problems)



def _tsc_unittest_pattern(ctx):
    """TB2: the pattern of `unittest discover -s tests -p <file>` applies to the `-s` folder — the
    selector in `tests/<file>`; with a wildcard pattern and without `-p` in the folder's files; a
    non-existent selector is `exit 1`."""
    tasks = ("# T\n\n- [ ] T001 [CHECK] Futtasd: `python3 -m unittest discover -s tests -p test_a.py -k test_one -v`\n"
             "- [ ] T002 [CHECK] Futtasd: `python3 -m unittest discover -s tests -p 'test*.py' -k test_one`\n"
             "- [ ] T003 [CHECK] Futtasd: `python3 -m unittest discover -s tests -k test_one`\n")
    files = {"tests/test_a.py": "import unittest\nclass T(unittest.TestCase):\n    def test_one(self):\n        self.assertTrue(True)\n",
             "specs/cycle-01-x/tasks.md": tasks, "specs/cycle-01-x/plan.md": "# Terv\n"}
    root = project(ctx, conventions(), cycle="cycle-01-x", files=files)
    problems = []
    r = script(ctx, "test-substance-check.py", "specs/cycle-01-x", "--selectors-only", cwd=root)
    expect(r, 0, "TB2", problems=problems, label="existing selectors")
    (root / "specs/cycle-01-x/tasks.md").write_text(tasks.replace("-k test_one -v", "-k test_two -v"), encoding="utf-8")
    r = script(ctx, "test-substance-check.py", "specs/cycle-01-x", "--selectors-only", cwd=root)
    expect(r, 1, "T001", "test_two", problems=problems, label="non-existent selector")
    return done(ctx, problems)


def _cla_quoted_args(ctx):
    """`check-log-append.py … -- python3 -c "<code with a space>"`: the command arriving as several arguments
    is joined quoted — the code runs as one (`exit 0`), the log line is ✓."""
    root = project(ctx, conventions(), cycle="cycle-01-x")
    log = "specs/cycle-01-x/test-report/implement/check-log.md"
    r = script(ctx, "check-log-append.py", "--log", log, "--task", "T001", "--",
               "python3", "-c", "import sys; print('a b', sys.version_info[0])", cwd=root)
    problems = []
    expect(r, 0, "VERDICT: PASS", problems=problems, label="quoted -c code")
    text = (root / log).read_text(encoding="utf-8") if (root / log).is_file() else ""
    if "| T001 |" not in text or "✓" not in text:
        problems.append(f"the log line is not ✓: {text.strip()[-300:]!r}")
    return done(ctx, problems)


def _ds22_cycle_dir(ctx):
    """`ds22-gate-check.py specs/cycle-01-x` → `exit 2`, with the correct call (`docs-generated/`);
    on the `docs-generated/` folder the gate runs."""
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={"specs/cycle-01-x/spec.md": "# S\n", "docs-generated/README.md": "# Docs\n\n- [a](a.md)\n",
                          "docs-generated/a.md": "# A\n"})
    problems = []
    r = script(ctx, "ds22-gate-check.py", "specs/cycle-01-x", cwd=root)
    expect(r, 2, "ds22-gate-check.py docs-generated/", problems=problems, label="cycle folder")
    r = script(ctx, "ds22-gate-check.py", "docs-generated/", cwd=root)
    if r.returncode == 2:
        problems.append(f"docs-generated/: rc=2 — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _tic_unittest_paths(ctx):
    """The test inventory gate (`item_paths`) resolves the test file of the `unittest` command: the
    pattern of `discover -s tests -p <file>` in the `-s` folder, the form `-m unittest tests.module.Class`
    to `tests/module.py`; the pytest path unchanged; the JVM selector (Maven `-Dit.test=Class#m`,
    Gradle `--tests package.Class.m`) to the class's source file, without its copy in `target/`."""
    root = ctx.workdir / "proj"
    (root / "tests").mkdir(parents=True)
    (root / "tests" / "test_a.py").write_text("x = 1\n", encoding="utf-8")
    probe = ("import importlib.util, json, sys\n"
             "sys.path.insert(0, sys.argv[1])\n"
             "spec = importlib.util.spec_from_file_location('tic', sys.argv[1] + '/test-inventory-check.py')\n"
             "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
             "from lang_keys import fld\n"
             "from pathlib import Path\n"
             "out = []\n"
             "for cmd in json.loads(sys.argv[3]):\n"
             "    item = {'fields': {fld('f_run_command'): cmd}, 'steps': []}\n"
             "    out.append(sorted(m.item_paths(item, Path(sys.argv[2]))[0]))\n"
             "print(json.dumps(out))\n")
    (root / "src" / "test" / "java" / "com" / "x").mkdir(parents=True)
    (root / "src" / "test" / "java" / "com" / "x" / "FooIT.java").write_text("class FooIT {}\n", encoding="utf-8")
    (root / "target" / "x").mkdir(parents=True)
    (root / "target" / "x" / "FooIT.java").write_text("// generált másolat\n", encoding="utf-8")
    cmds = ["python3 -m unittest discover -s tests -p test_a.py -k test_one",
            "python3 -m unittest -v tests.test_a.T.test_one", "pytest tests/test_a.py::test_one",
            "./mvnw -B verify -Dit.test=FooIT#bar -Dtest=NONE -Dsurefire.failIfNoSpecifiedTests=false",
            "./gradlew test --tests com.x.FooIT.bar"]
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS), str(root), json.dumps(cmds)], cwd=ctx.workdir,
                stdin_devnull=True, timeout=60)
    try:
        got = json.loads(r.stdout)
    except ValueError:
        got = None
    want = [["tests/test_a.py"]] * 3 + [["src/test/java/com/x/FooIT.java"]] * 2
    return done(ctx, [] if got == want else [f"item_paths: rc={r.returncode} {got} (expected: {want}) — "
                                              f"{(r.stderr or '').strip()[-300:]}"])

TIC_CONV = ("# Konvenciók\n\n## Teszt-futtatás\n\n**Teszt-kategóriák:** unit, manual\n\n### Tesztfájl-helyek\n\n"
            "| Kategória | Glob | Prefix |\n|---|---|---|\n| unit | `test/unit/test_*.py` | {u} |\n| manual | — | `M` |\n")
TIC_LEGACY = ("# Teszt-leltár\n\n## unit\n\n### TI-001 — Az egészség-végpont\n\n- **Környezet:** local\n- **Cél:** UP\n"
              "- **Lépések:**\n  1. `pytest test/unit/test_health.py::test_up`\n- **Elvárt eredmény:** `UP`\n"
              "- **Futtató parancs:** `python3 -m pytest test/unit/test_health.py::test_up -q`\n- **Recept:** R01\n"
              "- **Utolsó futás:** 2026-11-30 (local)\n- **Forrás-ciklus:** cycle-01\n\n"
              "### TL-002 — Régi — **Kivezetve**\n\n- **Kivezetve:** megszűnt, utódja TI-001\n- **Forrás-ciklus:** cycle-01\n")
TIC_TC = "# Teszt-konvenciók\n\n## 1. Recept-regiszter\n\n### R01 — Indítás\n\n- **Leltár-tételek:** TI-001\n"
TIC_MANUAL = ("# TI-M-0001 — Kiadás előtt a nyitólap betölt\n\n- **Környezet:** remote\n- **Cél:** a nyitólap betölt\n"
              "- **Lépések:**\n  1. a `https://app.example.local/` megnyitása → a verziószám\n"
              "- **Elvárt eredmény:** a nyitólap betölt\n- **Utolsó futás:** 2026-11-30 (remote)\n"
              "- **Forrás-ciklus:** cycle-01\n")


def _tic_layout(ctx):
    """The inventory with category folders (`docs-generated/test-inventory/<category>/TI-<PREFIX>-NNNN.md`): with the old,
    single-file inventory the gate stops with the conversion command; without a prefix `--migrate` does not split; with
    the prefix it splits (the old `TL-`/`TI-` numbers per category from `TI-U-0001`, the references — in the
    item and in `test-conventions.md` — rewritten, the old file deleted, the index ready), and the gate is green; an
    item of a manual (pattern-less) category is green even without a run command; the gap, the wrong prefix, the file-name
    mismatch, a file standing in the root, a stale index and a prefix collision are `FAIL` (an item with a foreign prefix does not
    count in the category's numbering); `--write-index` fixes the
    index; for a missing test file the skeleton gives the category's next number and file path."""
    root = ctx.workdir / "proj-inv"
    (root / "docs-generated").mkdir(parents=True)
    (root / "specs").mkdir()
    (root / "test" / "unit").mkdir(parents=True)
    (root / "test" / "unit" / "test_health.py").write_text("def test_up():\n    pass\n", encoding="utf-8")
    (root / "conventions.md").write_text(TIC_CONV.format(u="—"), encoding="utf-8")
    (root / "docs-generated" / "test-description.md").write_text(TIC_LEGACY, encoding="utf-8")
    (root / "specs" / "test-conventions.md").write_text(TIC_TC, encoding="utf-8")
    inv = root / "docs-generated" / "test-inventory"
    problems = []
    r = script(ctx, "test-inventory-check.py", cwd=root)
    expect(r, 1, "test-description.md", "--migrate", problems=problems, label="old inventory")
    r = script(ctx, "test-inventory-check.py", "--migrate", cwd=root)
    expect(r, 1, "`unit`", problems=problems, label="conversion without a prefix")
    (root / "conventions.md").write_text(TIC_CONV.format(u="`U`"), encoding="utf-8")
    r = script(ctx, "test-inventory-check.py", "--migrate", cwd=root)
    expect(r, 0, "TI-001 → TI-U-0001", "TL-002 → TI-U-0002", problems=problems, label="conversion")
    if (root / "docs-generated" / "test-description.md").exists():
        problems.append("the old inventory remained")
    t2 = (inv / "unit" / "TI-U-0002.md").read_text(encoding="utf-8") if (inv / "unit" / "TI-U-0002.md").is_file() else ""
    if "utódja TI-U-0001" not in t2:
        problems.append(f"the item's reference is not rewritten: {t2!r}")
    if "TI-U-0001" not in (root / "specs" / "test-conventions.md").read_text(encoding="utf-8"):
        problems.append("the reference of test-conventions.md is not rewritten")
    (inv / "manual").mkdir()
    (inv / "manual" / "TI-M-0001.md").write_text(TIC_MANUAL, encoding="utf-8")
    r = script(ctx, "test-inventory-check.py", cwd=root)
    expect(r, 1, "manual-inventory.md", "--write-index", problems=problems, label="new category without an index")
    r = script(ctx, "test-inventory-check.py", "--write-index", cwd=root)
    expect(r, 0, "Összesített státusz: PASS", problems=problems, label="after the conversion + a manual item")
    idx = (inv / "unit" / "unit-inventory.md").read_text(encoding="utf-8")
    if "[TI-U-0001](TI-U-0001.md)" not in idx or "`test/unit/test_health.py`" not in idx or "Kivezetve" not in idx:
        problems.append(f"the index: {idx!r}")
    # errors: gap (TI-U-0002 deleted), wrong prefix (TI-X-0003 in unit), file-name mismatch, root file
    (inv / "unit" / "TI-U-0002.md").rename(inv / "unit" / "TI-U-0003.md")
    (inv / "unit" / "TI-X-0004.md").write_text("# TI-X-0004 — x\n\n- **Forrás-ciklus:** cycle-01\n- Kivezetve\n",
                                               encoding="utf-8")
    (inv / "stray.md").write_text("x\n", encoding="utf-8")
    (inv / "unit" / "TI-U-0005.md").write_text("# TI-U-0005 — y\n\n- **Forrás-ciklus:** cycle-01\n- Kivezetve\n",
                                               encoding="utf-8")
    r = script(ctx, "test-inventory-check.py", "--write-index", cwd=root)
    expect(r, 1, "TI-U-0003` — ", "TI-U-0004` — ", "TI-X-0004` — ", "TI-U-0003.md", "stray.md", problems=problems,
           label="errors")
    for f in (inv / "unit" / "TI-X-0004.md", inv / "stray.md", inv / "unit" / "TI-U-0005.md"):
        f.unlink()
    (inv / "unit" / "TI-U-0003.md").rename(inv / "unit" / "TI-U-0002.md")
    # a new test file → skeleton with the category's next number; prefix collision
    (root / "test" / "unit" / "test_more.py").write_text("def test_b():\n    pass\n", encoding="utf-8")
    r = script(ctx, "test-inventory-check.py", "--write-index", cwd=root)
    expect(r, 1, "test/unit/test_more.py", "docs-generated/test-inventory/unit/TI-U-0003.md", problems=problems,
           label="skeleton")
    (root / "conventions.md").write_text(TIC_CONV.format(u="`m`"), encoding="utf-8")
    r = script(ctx, "test-inventory-check.py", "--write-index", cwd=root)
    expect(r, 1, "`unit` → `m`", problems=problems, label="wrong prefix")
    (root / "conventions.md").write_text(TIC_CONV.format(u="`M`"), encoding="utf-8")
    r = script(ctx, "test-inventory-check.py", "--write-index", cwd=root)
    expect(r, 1, "`M` — ", "(`manual`, `unit`)", problems=problems, label="prefix collision")
    return done(ctx, problems)


TIC_STEP_ITEM = ("# TI-U-0001 — Az egészség-végpont\n\n- **Környezet:** local\n- **Cél:** az állapot-végpont\n"
                 "- **Lépések:**\n  1. `GET /health`\n     - **Elvárt eredmény:** `UP`\n     - **Ellenőrző tesztek:** `test_up`\n"
                 "{more}- **Futtató parancs:** `python3 -m pytest test/unit/test_health.py -q`\n- **Recept:** —\n"
                 "- **Utolsó futás:** 2026-11-30 (local)\n- **Forrás-ciklus:** cycle-01\n")
TIC_OLD_ITEM = ("# TI-U-0002 — Régi alak\n\n- **Környezet:** local\n- **Cél:** x\n- **Lépések:**\n  1. `x`\n"
                "- **Elvárt eredmény:** `ok`\n- **Futtató parancs:** `python3 -m pytest test/unit/test_old.py -q`\n"
                "- **Recept:** —\n- **Utolsó futás:** 2026-11-30 (local)\n- **Forrás-ciklus:** cycle-01\n")


def _tic_quick_flow(ctx):
    """D9/D11 — a quick-flow cycle's own tests stay out of the inventory: the gate fails on a new test file and on a
    new method of an inventoried file until `--record-quick-flow <cycle>` writes `quick-flow-tests.md` from the
    cycle's diff (the new file as a whole, the new method by name); then it is green, and a later full cycle's gate
    does not require them either. A folder that is not a quick-flow cycle is `exit 2`."""
    root = ctx.workdir / "proj-qf"
    unit = root / "docs-generated" / "test-inventory" / "unit"
    unit.mkdir(parents=True)
    (root / "specs").mkdir()
    (root / "test" / "unit").mkdir(parents=True)
    (root / "test" / "unit" / "test_health.py").write_text("def test_up():\n    assert True\n", encoding="utf-8")
    (root / "conventions.md").write_text(TIC_CONV.format(u="`U`"), encoding="utf-8")
    (root / "specs" / "test-conventions.md").write_text("# Teszt-konvenciók\n", encoding="utf-8")
    (unit / "TI-U-0001.md").write_text(TIC_STEP_ITEM.format(more=""), encoding="utf-8")
    problems = []
    r = script(ctx, "test-inventory-check.py", "--write-index", cwd=root)
    expect(r, 0, problems=problems, label="the base inventory")
    git(root, "init", "-q", "-b", "main")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    git(root, "switch", "-q", "-c", "feature/cycle-02_quick-flow_x")
    cyc = root / "specs" / "cycle-02_quick-flow_x"
    cyc.mkdir()
    (cyc / "spec-plan.md").write_text("# x\n", encoding="utf-8")
    (root / "test" / "unit" / "test_qf.py").write_text("def test_rounding():\n    assert 1\n", encoding="utf-8")
    (root / "test" / "unit" / "test_health.py").write_text(
        "def test_up():\n    assert True\n\n\ndef test_extra():\n    assert 2\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "qf")
    r = script(ctx, "test-inventory-check.py", cwd=root)
    expect(r, 1, "test/unit/test_qf.py", "`test_extra`", problems=problems, label="before the record")
    r = script(ctx, "test-inventory-check.py", "--record-quick-flow", "specs/cycle-02_quick-flow_x", cwd=root)
    expect(r, 0, "quick-flow-tests.md", problems=problems, label="--record-quick-flow")
    rec = (cyc / "quick-flow-tests.md").read_text(encoding="utf-8") if (cyc / "quick-flow-tests.md").is_file() else ""
    if "- `test/unit/test_qf.py`\n" not in rec or "- `test/unit/test_health.py` — `test_extra`" not in rec:
        problems.append(f"the record: {rec!r}")
    r = script(ctx, "test-inventory-check.py", cwd=root)
    expect(r, 0, "test/unit/test_qf.py", problems=problems, label="after the record")
    (root / "specs" / "cycle-03-full").mkdir()
    r = script(ctx, "test-inventory-check.py", "--record-quick-flow", "specs/cycle-03-full", cwd=root)
    expect(r, 2, problems=problems, label="not a quick-flow cycle")
    return done(ctx, problems)


def _tic_step_tests(ctx):
    """LD5/9 — the per-step form: an item whose steps each carry their own expected result needs no item-level
    `Elvárt eredmény`; every test the run command selects (a whole file here) stands in a step's `Ellenőrző tesztek` line —
    a missing test (`test_down`) and a misspelt name (`test_dwn`) are `FAIL`; named fully, the check is green; an
    item in the old single-field form is a `WARN`; the skeleton of a new test file lists its test names."""
    root = ctx.workdir / "proj-steps"
    (root / "docs-generated" / "test-inventory" / "unit").mkdir(parents=True)
    (root / "specs").mkdir()
    (root / "test" / "unit").mkdir(parents=True)
    (root / "test" / "unit" / "test_health.py").write_text(
        "def test_up():\n    assert True\n\n\ndef test_down():\n    assert True\n", encoding="utf-8")
    (root / "test" / "unit" / "test_old.py").write_text("def test_x():\n    assert True\n", encoding="utf-8")
    (root / "conventions.md").write_text(TIC_CONV.format(u="`U`"), encoding="utf-8")
    (root / "specs" / "test-conventions.md").write_text("# Teszt-konvenciók\n", encoding="utf-8")
    unit = root / "docs-generated" / "test-inventory" / "unit"
    (unit / "TI-U-0002.md").write_text(TIC_OLD_ITEM, encoding="utf-8")
    problems = []

    def run(more):
        (unit / "TI-U-0001.md").write_text(TIC_STEP_ITEM.format(more=more), encoding="utf-8")
        r = script(ctx, "test-inventory-check.py", "--write-index", cwd=root)
        return r, (r.stdout or "") + (r.stderr or "")

    r, out = run("")
    expect(r, 1, "`test_down`", problems=problems, label="a selected test in no step")
    if "TI-U-0001" in out.split("### 3.")[1].split("### 4.")[0] and "FAIL" in out.split("### 3.")[1].split("### 4.")[0]:
        problems.append("the item without an item-level `Elvárt eredmény` failed the mandatory fields")
    r, out = run("  2. `GET /health?down`\n     - **Elvárt eredmény:** `DOWN`\n     - **Ellenőrző tesztek:** `test_dwn`\n")
    expect(r, 1, "`test_dwn`", "`test_down`", problems=problems, label="a misspelt test name")
    r, out = run("  2. `GET /health?down`\n     - **Elvárt eredmény:** `DOWN`\n     - **Ellenőrző tesztek:** `test_down`\n")
    expect(r, 0, problems=problems, label="every test at a step")
    sec9 = out.split("### 9.")[1] if "### 9." in out else ""
    if "WARN" not in sec9 or "TI-U-0002" not in sec9 or "TI-U-0001" in sec9:
        problems.append(f"the old-form item's warning: {sec9[:400]!r}")
    (root / "test" / "unit" / "test_new.py").write_text("def test_new_one():\n    assert True\n", encoding="utf-8")
    r = script(ctx, "test-inventory-check.py", "--write-index", cwd=root)
    expect(r, 1, "**Ellenőrző tesztek:** `test_new_one`", problems=problems, label="the skeleton lists the test names")
    return done(ctx, problems)


def _mtg_mg13_auto_test_step(ctx):
    """`MG13`: a manual step does not run an automated test — `mvn verify -Dit.test=…` and `npx playwright test` in a
    step's call are findings; a `curl` step and a `mvn package -DskipTests` build in the environment are not."""
    root = ctx.workdir / "mg13"
    problems = []
    doc = ("# Manuális tesztterv\n\n**Státusz:** Tervezett\n\n## 4. Kézi tesztcsoportok\n\n"
           "### TG-01 — Egy  (DoD-01)\n\n**Mit tesztelünk:** x\n**Előfeltétel:** y\n\n"
           "| # | Lépések | Hívás / művelet | Elvárt eredmény |\n|---|---|---|---|\n"
           "| 1 | a lista | `curl -s http://localhost:8080/a` | `200` |\n"
           "| 2 | a belső állapot | `mvn -B -ntp verify -Dit.test=QuoteIT` | `BUILD SUCCESS` |\n"
           "| 3 | az E2E | `cd e2e && npx playwright test` | `2 passed` |\n"
           "| 4 | a build | `mvn -B -ntp package -DskipTests` | `BUILD SUCCESS` |\n\n**Takarítás:** —\n")
    d = root / "specs" / "cycle-01-a"
    d.mkdir(parents=True)
    (d / "manual-test-plan.md").write_text(doc, encoding="utf-8")
    r = script(ctx, "manual-test-gate-check.py", "specs/cycle-01-a", cwd=root)
    out = (r.stdout or "") + (r.stderr or "")
    hits = [l for l in out.splitlines() if "[MG13]" in l]
    if len(hits) != 2 or not any("Dit.test" in h or "verify" in h for h in hits) \
            or not any("playwright" in h for h in hits):
        problems.append(f"the MG13 findings: {hits} — {out.strip()[-400:]}")
    return done(ctx, problems)


# ── failure-counter — a folder under `test-report/` is not a cycle ──────────

def _fc_misplaced(ctx):
    """A folder under `test-report/` → `exit 2`, with the correct call (the cycle's root, a
    non-default round folder with `--folder`); no file is created."""
    c = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={f"{c}/test-report/validate/.keep": "", f"{c}/test-report/pr-validate/.keep": ""})
    problems = []
    args = ("--result", "FAIL", "--round-type", "teljes", "--failed-item", "X", "--timestamp", "2026-10-13 10:00")
    r = script(ctx, "failure-counter.py", f"{c}/test-report/validate", *args, cwd=root)
    expect(r, 2, f"failure-counter.py {c} --result FAIL", "nem javítási kísérlet", problems=problems, label="validate")
    r = script(ctx, "failure-counter.py", f"{c}/test-report/pr-validate", "--status", cwd=root)
    expect(r, 2, f"failure-counter.py {c} --status --folder pr-validate", problems=problems, label="pr-validate")
    made = sorted(str(x.relative_to(root)) for x in root.rglob("failure-counter.json"))
    if made:
        problems.append(f"the wrong call created a file: {made}")
    r = script(ctx, "failure-counter.py", c, *args, cwd=root)
    if r.returncode != 0 or not (root / c / "test-report" / "validate" / "failure-counter.json").is_file():
        problems.append(f"with the cycle's root: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


# ── a missing non-core section = undecided ───────────────────────────────────

def _missing_section(ctx):
    """A `conventions.md` with the marker, without `## Architektúra`: the entry of `03a`
    (`exit 1`) and the plan's gate (`exit 2`, draft plan) stop with the `/as-project-setup
    architecture` command; for an approved plan it only warns. The explicit
    `nincs előírás` section passes; a file without the marker is stopped by the format gate."""
    c = "specs/cycle-01-x"
    plan = "# Plan\n\n**Státusz:** {status}\n\n## Cél és megközelítés\n\nx\n"
    root = project(ctx, conventions(arch=""), cycle="cycle-01-x",
                   files={f"{c}/spec.md": "# Spec\n", f"{c}/plan.md": plan.format(status="Piszkozat"),
                          "specs/roadmap.md": "# Roadmap\n"})
    problems = []
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-code-plan", cwd=root)
    expect(r, 1, "Architektúra", "/as-project-setup architecture", problems=problems, label="entry")
    r = script(ctx, "analyze-gate-check.py", c, "--plan-code-only", cwd=root)
    expect(r, 2, "/as-project-setup architecture", problems=problems, label="AT1, draft plan")
    (root / c / "plan.md").write_text(plan.format(status="Teszt-tervezésre kész"), encoding="utf-8")
    r = script(ctx, "analyze-gate-check.py", c, "--plan-code-only", cwd=root)
    if r.returncode == 2 or "/as-project-setup architecture" not in (r.stdout + r.stderr):
        problems.append(f"AT1, approved plan: rc={r.returncode} (a warning was needed) — {(r.stdout + r.stderr).strip()[-200:]}")
    (root / "conventions.md").write_text(conventions(), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-code-plan", cwd=root)
    if "undecided" in (r.stdout + r.stderr) or "hiányzik" in (r.stdout + r.stderr):
        problems.append(f"explicit `nincs előírás`: {(r.stdout + r.stderr).strip()[-200:]}")
    (root / "conventions.md").write_text(conventions(rest=""), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-tasks", cwd=root)
    expect(r, 1, "Teszt-riportolás", "/as-project-setup test-report", problems=problems, label="missing test report")
    return done(ctx, problems)


# ── the quick-flow return gate and the machine guard of PE1 ──────────────────

QF = "cycle-02_quick-flow_fix"
QFC = f"specs/{QF}"


def _qf_repo(ctx, vcs=True):
    return project(ctx, conventions(vcs=vcs), vcs=vcs, cycle=QF,
                   files={"specs/roadmap.md": "# Roadmap\n", "src/app.py": "x = 1\n"},
                   branch=f"feature/{QF}" if vcs else None)


def _qf_doc(root, name, status):
    (root / QFC / name).write_text(f"# {name}\n\n**Státusz:** {status}\n\nx\n", encoding="utf-8")


def _qf_commit(ctx, root, phase, msg):
    r = _pcm(ctx, root, "--phase", phase, "--cycle", QFC, "--message", msg)
    return r


def _mac_qf(ctx, root, *extra, env=None):
    return script(ctx, "main-ahead-check.py", "--skill", "as-quick-flow", "--cycle", QFC, *extra,
                  cwd=root, env=env)


def _qf_return_gate(ctx):
    """E19 (a), (b), (e)–(g): on return the entry continues from the `RESUME:` line; in
    phases 1–2 it stops on a change outside the cycle folder (passes with `--keep`); in
    phase 3 and on stepping back from phase 3 it does not; for a new cycle it does not run."""
    problems = []
    root = _qf_repo(ctx)
    r = _mac_qf(ctx, root)                                    # (e) new cycle
    if r.returncode != 0 or "RESUME:" in r.stdout:
        problems.append(f"(e) new cycle: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    _qf_doc(root, "spec-plan.md", "Task írásra kész")
    r = _qf_commit(ctx, root, "quick-flow-1", "QF: spec-plan jóváhagyva")
    if r.returncode != 0:
        problems.append(f"quick-flow-1: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    _qf_doc(root, "tasks.md", "Piszkozat")
    (root / "src" / "app.py").write_text("x = 2\n", encoding="utf-8")
    r = _mac_qf(ctx, root)                                    # (a) code in phase 2
    expect(r, 1, "RESUME:", "2. fázis", "src/app.py", "--keep <fájl>", problems=problems, label="(a)")
    r = _mac_qf(ctx, root, "--keep", "src/app.py")
    expect(r, 0, "RESUME:", problems=problems, label="(a) --keep")
    (root / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
    _qf_doc(root, "tasks.md", "Implementálásra kész")
    r = _qf_commit(ctx, root, "quick-flow-2", "QF: tasks jóváhagyva")
    if r.returncode != 0:
        problems.append(f"quick-flow-2: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    (root / "src" / "app.py").write_text("x = 3\n", encoding="utf-8")
    r = _mac_qf(ctx, root)                                    # (b) phase 3, dirty tree
    expect(r, 0, "RESUME:", "3. fázis", problems=problems, label="(b)")
    _qf_doc(root, "spec-plan.md", "Piszkozat")
    r = _mac_qf(ctx, root)                                    # (f) stepping back from phase 3
    expect(r, 0, "RESUME:", "3. fázisból visszalépett", problems=problems, label="(f)")
    _qf_doc(root, "spec-plan.md", "Task írásra kész")
    for status, needle in (("Validálásra kész", "/as-validate-quick-flow"), ("Kész", "lezárva")):
        _qf_doc(root, "tasks.md", status)                     # (g)
        r = _mac_qf(ctx, root)
        expect(r, 0, "RESUME:", needle, problems=problems, label=f"(g) {status}")
    r = _mac_qf(ctx, root, env={"AS_CI_RUN": "1"})            # (h) CI
    if r.returncode != 0 or "RESUME:" in r.stdout:
        problems.append(f"(h) CI: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _qf_return_no_vcs(ctx):
    """E19 (h): in No-VCS only the `RESUME:` line runs, there is no stop."""
    root = _qf_repo(ctx, vcs=False)
    _qf_doc(root, "spec-plan.md", "Task írásra kész")
    _qf_doc(root, "tasks.md", "Piszkozat")
    (root / "src" / "app.py").write_text("x = 2\n", encoding="utf-8")
    problems = []
    r = _mac_qf(ctx, root)
    expect(r, 0, "RESUME:", "2. fázis", problems=problems, label="No-VCS")
    return done(ctx, problems)


def _qf_pe1(ctx):
    """E19 (c), (d), (d2): `quick-flow-1` stops on a `tasks.md` created before the first approval
    (added with `git add`); stepping back from phase 3 and from phase 2 passes."""
    problems = []
    root = _qf_repo(ctx)
    _qf_doc(root, "spec-plan.md", "Task írásra kész")
    _qf_doc(root, "tasks.md", "Piszkozat")
    git(root, "add", f"{QFC}/tasks.md")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _qf_commit(ctx, root, "quick-flow-1", "QF: spec-plan jóváhagyva")      # (c)
    expect(r, 1, f"{QFC}/tasks.md", problems=problems, label="(c) premature tasks.md")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append("(c): a commit was made")
    git(root, "rm", "-q", "--cached", f"{QFC}/tasks.md")
    (root / QFC / "tasks.md").unlink()
    r = _qf_commit(ctx, root, "quick-flow-1", "QF: spec-plan jóváhagyva")
    if r.returncode != 0:
        problems.append(f"(c) after deletion: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    _qf_doc(root, "spec-plan.md", "Piszkozat")                                 # (d2)
    _qf_doc(root, "tasks.md", "Piszkozat")
    _qf_doc(root, "spec-plan.md", "Task írásra kész")
    r = _qf_commit(ctx, root, "quick-flow-1", "QF: spec-plan újra jóváhagyva")
    if r.returncode != 0:
        problems.append(f"(d2) stepping back from phase 2: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    _qf_doc(root, "tasks.md", "Implementálásra kész")
    _qf_commit(ctx, root, "quick-flow-2", "QF: tasks jóváhagyva")
    _qf_doc(root, "spec-plan.md", "Task írásra kész")                          # (d)
    (root / QFC / "spec-plan.md").write_text((root / QFC / "spec-plan.md").read_text(encoding="utf-8") + "módosítva\n",
                                             encoding="utf-8")
    r = _qf_commit(ctx, root, "quick-flow-1", "QF: spec-plan módosítva")
    if r.returncode != 0:
        problems.append(f"(d) stepping back from phase 3: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


# ── cycle-status — the bug tickets' result in the „Eredmény” part ────────────

JUNIT = ('<?xml version="1.0"?>\n<testsuite tests="3" failures="1" skipped="1">\n'
         '<testcase classname="tests.test_app" name="test_fixed"/>\n'
         '<testcase classname="tests.test_app" name="test_still_red"><failure>x</failure></testcase>\n'
         '<testcase classname="tests.test_app" name="test_skipped"><skipped/></testcase>\n</testsuite>\n')


def _cs_bug_results(ctx):
    """`igazolva` only with a green reproducing test; without a test, with a red or a skipped test
    `nem igazolt`; in the line of a `Lezárva — nem hiba` bug ticket `nem hiba`."""
    c = "specs/cycle-01-x"
    rd = f"{c}/test-report/validate/round-01"
    bug = "# Hibajegy {n} — x\n\n**Státusz:** {st}\n**Reprodukáló teszt neve:** {t}\n"
    files = {
        f"{c}/spec.md": "# Spec\n\n**Státusz:** Tervezésre kész\n",
        f"{c}/test-report/validate/validation-report.md": "# Validálás\n\n## Kör 01 — teljes kör — PASS\n\nrendben\n",
        f"{rd}/junit.xml": JUNIT,
        f"{rd}/results.json": json.dumps({"results": [{"kategoria": "unit", "eredmeny": f"{rd}/junit.xml"}]}),
        f"{c}/bugfix-01/bug-report.md": bug.format(n="01", st="Bedolgozva (cycle-01, 02)", t="tests.test_app > test_fixed"),
        f"{c}/bugfix-02/bug-report.md": bug.format(n="02", st="Bedolgozva (cycle-01, 02)", t="tests.test_app > test_still_red"),
        f"{c}/bugfix-03/bug-report.md": bug.format(n="03", st="Bedolgozva (cycle-01, 02)", t="—"),
        f"{c}/bugfix-04/bug-report.md": bug.format(n="04", st="Lezárva — nem hiba", t="—"),
        f"{c}/bugfix-05/bug-report.md": bug.format(n="05", st="Bedolgozva (cycle-01, 02)", t="tests.test_app > test_skipped"),
    }
    root = project(ctx, conventions(), files=files, branch="feature/cycle-01-x")
    r = script(ctx, "cycle-status.py", c, "--write", cwd=root)
    problems = []
    out = root / c / "cycle-status.md"
    text = out.read_text(encoding="utf-8") if out.is_file() else ""
    if r.returncode != 0 or not text:
        return done(ctx, [f"cycle-status --write: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}"])
    want = {"bugfix-01": "igazolva", "bugfix-02": "nem igazolt", "bugfix-03": "nem igazolt",
            "bugfix-04": "nem hiba", "bugfix-05": "nem igazolt"}
    for name, verdict in want.items():
        line = next((ln for ln in text.splitlines() if ln.startswith(f"- `{name}` — ")), "")
        if not line[len(f"- `{name}` — "):].startswith(verdict):
            problems.append(f"{name}: expected `{verdict}`, the line: {line!r}")
    return done(ctx, problems)


# ── the scripts of the small path (`as-small-change`) ────────────────────────

SC_TESTS = ("### Tesztfájl-helyek\n\n| Kategória | Glob |\n|---|---|\n| unit | `tests/test_*.py` |\n\n")


def _sc_repo(ctx, pr="no", extra=""):
    conv = conventions(pr=pr).replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + SC_TESTS) + extra
    return project(ctx, conv, files={"config/app.yaml": "timeout: 30\nretries: 3\n",
                                     "tests/test_app.py": "x = 1\n", "VERSION": "1.4.0\n",
                                     "src/a.py": "a = 1\n", "src/b.py": "b = 1\n"})


def _scc(ctx, root, *args):
    r = script(ctx, "small-change-check.py", "--json", *args, cwd=root)
    try:
        return r, json.loads(r.stdout)
    except ValueError:
        return r, {}


def _scc_levels(ctx):
    """The size guard: fits · quick-flow (4 files, 31 lines, an untracked new file, a test file) ·
    full cycle (above three times the limit); the limit from `conventions.md` too."""
    problems = []
    root = _sc_repo(ctx)
    (root / "config" / "app.yaml").write_text("timeout: 60\nretries: 3\n", encoding="utf-8")
    r, d = _scc(ctx, root)
    if r.returncode != 0 or d.get("level") != "ok" or d.get("files") != 1 or d.get("lines") != 2:
        problems.append(f"one line: rc={r.returncode} {d}")
    (root / "new.txt").write_text("\n".join(["x"] * 31) + "\n", encoding="utf-8")
    r, d = _scc(ctx, root)
    if r.returncode != 1 or d.get("level") != "quick-flow" or d.get("lines") != 33:
        problems.append(f"31 new (untracked) lines: rc={r.returncode} {d}")
    (root / "new.txt").unlink()
    for name in ("a", "b"):
        (root / "src" / f"{name}.py").write_text(f"{name} = 2\n", encoding="utf-8")
    (root / "src" / "c.py").write_text("c = 1\n", encoding="utf-8")
    r, d = _scc(ctx, root)
    if r.returncode != 1 or d.get("level") != "quick-flow" or d.get("files") != 4:
        problems.append(f"four files: rc={r.returncode} {d}")
    git(root, "checkout", "-q", "--", "src")
    (root / "src" / "c.py").unlink()
    (root / "tests" / "test_app.py").write_text("x = 2\n", encoding="utf-8")
    r, d = _scc(ctx, root)
    if r.returncode != 1 or d.get("level") != "quick-flow" or d.get("test_files") != ["tests/test_app.py"]:
        problems.append(f"test file: rc={r.returncode} {d}")
    git(root, "checkout", "-q", "--", "tests")
    (root / "big.txt").write_text("\n".join(["x"] * 91) + "\n", encoding="utf-8")
    r = script(ctx, "small-change-check.py", cwd=root)
    expect(r, 1, "/as-add-cycles", problems=problems, label="91 lines (full cycle)")
    (root / "big.txt").unlink()
    root2 = _sc_repo(type("C", (), {"workdir": ctx.workdir / "b"})(),
                     extra="")
    conv = (root2 / "conventions.md").read_text(encoding="utf-8")
    (root2 / "conventions.md").write_text(conv.replace("- **Fő branch:** `main`\n",
                                                       "- **Fő branch:** `main`\n- **Apró út határa:** 1 fájl / 1 sor\n"),
                                          encoding="utf-8")
    git(root2, "commit", "-qam", "határ")
    (root2 / "config" / "app.yaml").write_text("timeout: 60\nretries: 3\n", encoding="utf-8")
    r = script(ctx, "small-change-check.py", "--json", cwd=root2)
    try:
        d = json.loads(r.stdout)
    except ValueError:
        d = {}
    if r.returncode != 1 or d.get("limit_files") != 1 or d.get("limit_lines") != 1:
        problems.append(f"the limit of conventions.md (1/1): rc={r.returncode} {d}")
    return done(ctx, problems)


def _sc_open(ctx):
    """`cycle-open.py --flow small-change`: the branch from the template, without a folder and a number; without
    `<jira>` it stops; in No-VCS `exit 2`."""
    problems = []
    root = _sc_repo(ctx)
    (root / "config" / "app.yaml").write_text("timeout: 60\nretries: 3\n", encoding="utf-8")
    r, d = _co(ctx, root, "--create", "config-timeout", "--flow", "small-change")
    if r.returncode != 0 or d.get("branch") != "feature/small-change-config-timeout" or d.get("folder") is not None \
            or (root / "specs").exists() or "app.yaml" not in git(root, "status", "--short").stdout:
        problems.append(f"base: rc={r.returncode} {d}")
    root2 = project(type("C", (), {"workdir": ctx.workdir / "j"})(),
                    conventions().replace("`feature/cycle-NN-<name>`", "`feature/<jira>-cycle-NN-<name>`"))
    r, d = _co(ctx, root2, "--create", "x", "--flow", "small-change")
    if r.returncode != 2:
        problems.append(f"without <jira>: rc={r.returncode} {d}")
    r, d = _co(ctx, root2, "--create", "x", "--flow", "small-change", "--jira", "ABC-7")
    if r.returncode != 0 or d.get("branch") != "feature/ABC-7-small-change-x":
        problems.append(f"--jira: rc={r.returncode} {d}")
    root3 = project(type("C", (), {"workdir": ctx.workdir / "n"})(), conventions(vcs=False), vcs=False)
    r, d = _co(ctx, root3, "--create", "x", "--flow", "small-change")
    if r.returncode != 2:
        problems.append(f"No-VCS: rc={r.returncode} {d}")
    return done(ctx, problems)


def _sc_commit(pr):
    """`phase-commit.py --phase small-change`: without a PR fast-forward onto the main branch and deleting the
    branch; with a PR the branch stays; the closing tail gives the merge, or the push command."""
    def run(ctx):
        problems = []
        root = _sc_repo(ctx, pr=pr)
        (root / "config" / "app.yaml").write_text("timeout: 60\nretries: 3\n", encoding="utf-8")
        _co(ctx, root, "--create", "config-timeout", "--flow", "small-change")
        r = script(ctx, "phase-commit.py", "--phase", "small-change", "--message", "chore: timeout 60", cwd=root)
        branch = git(root, "branch", "--show-current").stdout.strip()
        exists = bool(git(root, "branch", "--list", "feature/small-change-config-timeout").stdout.strip())
        main_subject = git(root, "log", "-1", "--format=%s", "main").stdout.strip()
        if pr == "no":
            if r.returncode != 0 or branch != "main" or exists or main_subject != "chore: timeout 60":
                problems.append(f"without a PR: rc={r.returncode} branch={branch} exists={exists} main=`{main_subject}` — "
                                f"{(r.stdout + r.stderr).strip()[-200:]}")
        else:
            expect(r, 0, "git push -u origin feature/small-change-config-timeout", problems=problems, label="with a PR")
            if branch != "feature/small-change-config-timeout" or main_subject == "chore: timeout 60":
                problems.append(f"with a PR: branch={branch} main=`{main_subject}`")
        return done(ctx, problems)
    return run


def _sc_not_ff(ctx):
    """If the main branch moved ahead meanwhile, there is no merge: `exit 1`, the worktree on the branch."""
    root = _sc_repo(ctx)
    (root / "config" / "app.yaml").write_text("timeout: 60\nretries: 3\n", encoding="utf-8")
    _co(ctx, root, "--create", "t", "--flow", "small-change")
    git(root, "stash", "-q")
    git(root, "switch", "-q", "main")
    (root / "src" / "a.py").write_text("a = 9\n", encoding="utf-8")
    git(root, "commit", "-qam", "közben")
    git(root, "switch", "-q", "feature/small-change-t")
    git(root, "stash", "pop", "-q")
    r = script(ctx, "phase-commit.py", "--phase", "small-change", "--message", "chore: t", cwd=root)
    problems = []
    expect(r, 1, "--ff-only", problems=problems, label="not fast-forward")
    if git(root, "branch", "--show-current").stdout.strip() != "feature/small-change-t" \
            or git(root, "log", "-1", "--format=%s", "main").stdout.strip() != "közben":
        problems.append("after the stop it is not on the branch, or the main branch changed")
    return done(ctx, problems)


def _sc_version(ctx):
    """`version-bump.py --small-change`: PATCH from the main branch's `VERSION`, without a trace; together with
    a cycle a usage error."""
    root = _sc_repo(ctx)
    _co(ctx, root, "--create", "v", "--flow", "small-change")
    problems = []
    r = script(ctx, "version-bump.py", "--small-change", cwd=root)
    expect(r, 0, "VERSION_NEXT=1.4.1", "VERSION_STEP=PATCH", "CHANGED\tVERSION", problems=problems, label="--small-change")
    if (root / "VERSION").read_text(encoding="utf-8").strip() != "1.4.1" or list(root.rglob("version-bump.json")):
        problems.append("VERSION is not 1.4.1, or a trace was created")
    r = script(ctx, "version-bump.py", "specs/x", "--small-change", cwd=root)
    expect(r, 2, problems=problems, label="together with a cycle")
    return done(ctx, problems)


def _sc_entry(ctx):
    """The entry: the small path does not stop on the main branch moving ahead, but on an undecided Review and
    merge section it does."""
    problems = []
    root = project(ctx, conventions())
    r = script(ctx, "main-ahead-check.py", "--skill", "as-small-change", cwd=root)
    expect(r, 0, problems=problems, label="finished conventions")
    root2 = project(type("C", (), {"workdir": ctx.workdir / "u"})(), conventions(pr="undecided"))
    r = script(ctx, "main-ahead-check.py", "--skill", "as-small-change", cwd=root2)
    expect(r, 1, "/as-project-setup", problems=problems, label="undecided Review and merge")
    return done(ctx, problems)


# ── dod-check — the evidence label in both prompt languages ──────────────────

def _dod_evidence_label(ctx):
    """The `_evidence:_` (from the English prompt) and the `_bizonyíték:_` label are both evidence."""
    c = "specs/cycle-01-x"
    spec = ("# Spec\n\n## Definition of done\n\n- [ ] **DoD-01** — a\n      · _evidence:_ `manual: kézi ellenőrzés`\n"
            "- [ ] **DoD-02** — b\n      · _bizonyíték:_ `manual: kézi ellenőrzés`\n")
    root = project(ctx, conventions(), files={f"{c}/spec.md": spec, f"{c}/test-report/validate/round-01/results.json": "{}"})
    r = script(ctx, "dod-check.py", c, "--round-dir", f"{c}/test-report/validate/round-01", cwd=root)
    text = (r.stdout or "") + (r.stderr or "")
    problems = []
    for dod in ("DoD-01", "DoD-02"):
        line = next((ln for ln in text.splitlines() if dod in ln), "")
        if not line or "kézi ellenőrzés" not in line:
            problems.append(f"{dod}: the evidence was not read in — {line!r} / {text.strip()[-200:]}")
    return done(ctx, problems)



def _dod_text_cases(ctx):
    """A project without a report tool: `run-tests.py` writes per-test lines (`cases`) from the text
    output of `unittest -v`/`pytest -v`, and the test-name evidence of `dod-check.py` can be
    proven from them — the green test ✓, the failed one ✗ (`exit 1`)."""
    probe = ("import importlib.util, json, os, sys\n"
             "sys.path.insert(0, os.path.dirname(sys.argv[1]))\n"
             "spec = importlib.util.spec_from_file_location('rt', sys.argv[1])\n"
             "rt = importlib.util.module_from_spec(spec); spec.loader.exec_module(rt)\n"
             "print(json.dumps(rt.text_cases(sys.stdin.read())))\n")
    output = ("test_ok (tests.test_x.T.test_ok) ... ok\ntest_bad (tests.test_x.T) ... FAIL\n"
              "tests/test_y.py::test_py PASSED\n\nRan 2 tests in 0.001s\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS / "run-tests.py")], cwd=ctx.workdir,
                input=output, timeout=60)
    problems = []
    try:
        cases = json.loads(r.stdout)
    except ValueError:
        return done(ctx, [f"text_cases: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-300:]}"])
    want = [("test_ok", "tests.test_x.T", "PASS"), ("test_bad", "tests.test_x.T", "FAIL"),
            ("test_py", "tests/test_y.py", "PASS")]
    if [(c["name"], c["classname"], c["status"]) for c in cases] != want:
        problems.append(f"text_cases: {cases}")
    c = "specs/cycle-01-x"
    spec = ("# Spec\n\n## Definition of done\n\n- [ ] **DoD-01** — a\n      · _bizonyíték:_ `test_ok`\n"
            "- [ ] **DoD-02** — b\n      · _bizonyíték:_ `test_py`\n")
    results = json.dumps({"results": [{"kategoria": "unit", "parancs": "python3 -m unittest -v",
                                       "status": "PASS", "cases": cases}]})
    rd = f"{c}/test-report/validate/round-01"
    root = project(ctx, conventions(), files={f"{c}/spec.md": spec, f"{rd}/results.json": results})
    r = script(ctx, "dod-check.py", c, "--round-dir", rd, cwd=root)
    expect(r, 0, "DoD-01", "DoD-02", problems=problems, label="green test-name evidence")
    (root / c / "spec.md").write_text(spec.replace("`test_py`", "`test_bad`"), encoding="utf-8")
    r = script(ctx, "dod-check.py", c, "--round-dir", rd, cwd=root)
    expect(r, 1, "DoD-02", problems=problems, label="failed test")
    return done(ctx, problems)


def _dod_plan_chain(ctx):
    """The behavior-level evidence (`[tesztnév: …]`) resolves on the plan's chain: the
    `Spec-lefedettség` `DoD-01` → `TC-01`, the data sheet `test_ok` → `TC-01`, the green `test_ok` → ✓;
    a description not resolvable on the plan either is `?`; an identifier-shaped test name that did not run is ✗."""
    c = "specs/cycle-01-x"
    spec = ("# Spec\n\n## Definition of done\n\n"
            "- [ ] **DoD-01** — a\n      · _bizonyíték:_ `[tesztnév: a slugify kisbetűsít]`\n"
            "- [ ] **DoD-02** — b\n      · _bizonyíték:_ `[tesztnév: a meglévő tesztek]`\n"
            "- [ ] **DoD-03** — c\n      · _bizonyíték:_ `test_missing`\n")
    plan = ("# Terv\n\n## {ts}\n\n### {cov}\n\n| Spec | Terv | Szint |\n|---|---|---|\n"
            "| spec T1 · DoD-01 | `TS-01`, `TC-01` | unit |\n| spec T2 · DoD-02 | `TS-02` | unit |\n\n"
            "### x\n\n**{tc}:** `test_ok` → `TC-01`\n")
    results = json.dumps({"results": [{"kategoria": "unit", "parancs": "python3 -m unittest -v", "status": "PASS",
                                       "cases": [{"name": "test_ok", "classname": "tests.T", "status": "PASS"}]}]})
    rd = f"{c}/test-report/validate/round-01"
    probe = ("import sys; sys.path.insert(0, sys.argv[1])\n"
             "from lang_keys import sec, fld\n"
             "print(sec('test_specification') + '\\n' + sec('spec_coverage') + '\\n' + fld('f_test_cases'))\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS)], cwd=ctx.workdir, stdin_devnull=True, timeout=60)
    ts, cov, tc = r.stdout.strip().splitlines()
    root = project(ctx, conventions(), files={f"{c}/spec.md": spec, f"{rd}/results.json": results,
                                              f"{c}/plan.md": plan.format(ts=ts, cov=cov, tc=tc)})
    r = script(ctx, "dod-check.py", c, "--round-dir", rd, cwd=root)
    problems = []
    rows = {}
    for ln in r.stdout.splitlines():
        if ln.startswith("| DoD-"):
            rows.setdefault(ln.split("|")[1].strip(), ln.split("|")[2].strip())
    if r.returncode != 1 or rows != {"DoD-01": "✓", "DoD-02": "?", "DoD-03": "✗"}:
        problems.append(f"rc={r.returncode} (expected 1) {rows} — {(r.stdout + r.stderr).strip()[-300:]}")
    return done(ctx, problems)

def _dod_cmd_plan_chain(ctx):
    """A description-shaped `cmd:` evidence (`cmd: a build és a formátum-ellenőrzés a terv szerint`) resolves on the plan's
    chain: the `Spec-lefedettség` `DoD-04` → `TS-06`, the command of the scenario's step
    (`./mvnw -B -ntp clean verify`) is equivalent to the run category's command (`./mvnw -B verify`) → its
    state: green → ✓, failed → ✗; without an equivalent run command it stays ✗."""
    c = "specs/cycle-01-x"
    spec = ("# Spec\n\n## Definition of done\n\n- [ ] **DoD-04** — a build zöld\n"
            "      · _bizonyíték:_ `cmd: a build és a formátum-ellenőrzés a terv szerint`\n")
    probe = ("import sys; sys.path.insert(0, sys.argv[1])\n"
             "from lang_keys import sec\n"
             "print(sec('plan_test_scenarios') + '\\n' + sec('test_specification') + '\\n' + sec('spec_coverage'))\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS)], cwd=ctx.workdir, stdin_devnull=True, timeout=60)
    sc, ts, cov = r.stdout.strip().splitlines()
    plan = (f"# Terv\n\n## {sc}\n\n#### TS-06 [local] — a build  (DoD-04)\n\n| # | Lépés | Hívás | Elvárt |\n"
            "|---|---|---|---|\n| 1 | build | `./mvnw -B -ntp clean verify` | `0` |\n\n"
            f"## {ts}\n\n### {cov}\n\n| Spec | Terv | Szint |\n|---|---|---|\n| DoD-04 | TS-06 | build |\n")
    rd = f"{c}/test-report/validate/round-01"
    problems = []
    for cmd, status, want_rc, want in (("./mvnw -B verify", "PASS", 0, "✓"), ("./mvnw -B verify", "FAIL", 1, "✗"),
                                       ("./mvnw -B test", "PASS", 1, "✗")):
        results = json.dumps({"results": [{"kategoria": "integration", "parancs": cmd, "status": status}]})
        root = project(ctx, conventions(), files={f"{c}/spec.md": spec, f"{c}/plan.md": plan,
                                                  f"{rd}/results.json": results}, vcs=False)
        r = script(ctx, "dod-check.py", c, "--round-dir", rd, cwd=root)
        row = next((ln.split("|")[2].strip() for ln in r.stdout.splitlines() if ln.startswith("| DoD-04")), None)
        if r.returncode != want_rc or row != want:
            problems.append(f"{cmd} {status}: rc={r.returncode} (expected {want_rc}) {row} — {(r.stdout + r.stderr).strip()[-300:]}")
    return done(ctx, problems)


def _dod_ti_reuse(ctx):
    """A DoD proven by an existing, reused test (`TI-NNN`): the `Spec-lefedettség` `DoD-01` →
    `TI-U-0001`, the selector of the inventory item's run command (`::test_up`) the green `test_up` → ✓; the failed
    test → ✗."""
    c = "specs/cycle-01-x"
    spec = "# Spec\n\n## Definition of done\n\n- [ ] **DoD-01** — a\n      · _bizonyíték:_ `[tesztnév: az egészség-végpont]`\n"
    plan = "# Terv\n\n## {ts}\n\n### {cov}\n\n| Spec | Terv | Szint |\n|---|---|---|\n| DoD-01 | `TI-U-0001` | unit |\n"
    probe = ("import sys; sys.path.insert(0, sys.argv[1])\n"
             "from lang_keys import sec\n"
             "print(sec('test_specification') + '\\n' + sec('spec_coverage'))\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS)], cwd=ctx.workdir, stdin_devnull=True, timeout=60)
    ts, cov = r.stdout.strip().splitlines()
    rd = f"{c}/test-report/validate/round-01"
    problems = []
    for status, want_rc, want in (("PASS", 0, "✓"), ("FAIL", 1, "✗")):
        results = json.dumps({"results": [{"kategoria": "unit", "parancs": "python3 -m pytest", "status": status,
                                           "cases": [{"name": "test_up", "classname": "test.unit.test_health",
                                                      "status": status}]}]})
        root = project(ctx, conventions(), files={f"{c}/spec.md": spec, f"{rd}/results.json": results,
                                                  f"{c}/plan.md": plan.format(ts=ts, cov=cov),
                                                  "test/unit/test_health.py": "def test_up():\n    pass\n",
                                                  "docs-generated/test-inventory/unit/TI-U-0001.md": TR_INV_U1},
                       vcs=False)
        r = script(ctx, "dod-check.py", c, "--round-dir", rd, cwd=root)
        row = next((ln.split("|")[2].strip() for ln in r.stdout.splitlines() if ln.startswith("| DoD-01")), None)
        if r.returncode != want_rc or row != want or "TI-U-0001" not in r.stdout:
            problems.append(f"{status}: rc={r.returncode} (expected {want_rc}) {row} — {(r.stdout + r.stderr).strip()[-400:]}")
    return done(ctx, problems)


# ── analyze-gate-check — the unapproved assumption ──────────────────────────

def _ag_open_assumption(ctx):
    """`--temp-only`: with a `- [ ] FT-NN` line the spec cannot be closed (`FT1`, `exit 1`); with the
    approved (`- [x]`) line the gate passes."""
    c = "specs/cycle-01-x"
    spec = ("# Spec\n\n## Ideiglenes szerkezetek\n\nnincs ideiglenes szerkezet\n\n"
            "## Feltevések (jóváhagyandó)\n\n- [{mark}] FT-01 — 30 mp időkorlát — elég a mai terheléshez\n\n"
            "## Kockázatok\n\n- nincs\n")
    root = project(ctx, conventions(), files={f"{c}/spec.md": spec.format(mark=" "),
                                              "specs/roadmap.md": "# Roadmap\n"})
    problems = []
    r = script(ctx, "analyze-gate-check.py", c, "--temp-only", cwd=root)
    expect(r, 1, "FT1", "FT-01", problems=problems, label="open assumption")
    (root / c / "spec.md").write_text(spec.format(mark="x"), encoding="utf-8")
    r = script(ctx, "analyze-gate-check.py", c, "--temp-only", cwd=root)
    expect(r, 0, problems=problems, label="approved assumption")
    return done(ctx, problems)


# ── round-log — the LLM text through a file ──────────────────────────────────

def _round_log_files(ctx):
    root = ctx.workdir / "proj"
    rep = "specs/cycle-01-x/test-report/validate/validation-report.md"
    (root / "specs/cycle-01-x/test-report/validate").mkdir(parents=True)
    tricky = 'a `$HOME` és "idézet" — `rm -rf $(x)`'
    (root / "f.json").write_text(json.dumps({"findings": [
        {"id": "VF-01", "severity": "Must fix", "what": tricky},
        {"id": "VF-02", "severity": "Suggested", "what": "apróság"}]}, ensure_ascii=False), encoding="utf-8")
    (root / "i.json").write_text(json.dumps({"items": [
        {"id": "VF-01", "what": "javítva: " + tricky, "files": ["src/a.py"], "cause": "OK: feltevés"}],
        "wontfix": [{"id": "VF-02", "reason": "nem éri meg — `x`"}]}, ensure_ascii=False), encoding="utf-8")
    (root / "scope.json").write_text(json.dumps({"changed": ["src/a.py"]}), encoding="utf-8")
    problems = []
    r = script(ctx, "round-log.py", "open", rep, "--type", "teljes", "--timestamp", "2026-10-12 10:00", cwd=root)
    expect(r, 0, problems=problems, label="open")
    r = script(ctx, "round-log.py", "close", rep, "--result", "FAIL", "--timestamp", "2026-10-12 10:05",
               "--findings-file", "f.json", cwd=root)
    expect(r, 0, problems=problems, label="close --findings-file")
    r = script(ctx, "round-log.py", "fix", rep, "--items-file", "i.json", "--fixer", "as-implement-fixer",
               "--verdict", "write-scope=CLEAN;contract=CLEAN", "--scope-json", "scope.json", cwd=root)
    expect(r, 0, problems=problems, label="fix --items-file")
    text = (root / rep).read_text(encoding="utf-8") if (root / rep).is_file() else ""
    for want in (tricky, "nem éri meg — `x`"):
        if want not in text:
            problems.append(f"missing from the report (or damaged): {want!r}")
    r = script(ctx, "round-log.py", "fix", rep, "--item", "VF-01|x|src/a.py", cwd=root)
    expect(r, 1, "--items-file", problems=problems, label="the old --item")
    return done(ctx, problems)


# ── P9 — the installed Python prefix and the encoding ────────────────────────

def _python_prefix(ctx):
    """The command chosen by the installer in the installed tree: only that prefix stands."""
    dest = ctx.workdir / "proj"
    dest.mkdir()
    r = ctx.run([sys.executable, str(SCRIPTS / "install-helper.py"), "claude", str(ROOT), str(dest),
                 "hu", "hu", "--sdd-mode", "isolated", "--python-cmd", "py -3"],
                cwd=ROOT, stdin_devnull=True, timeout=300)
    problems = []
    if r.returncode != 0:
        return Result("fail", f"the install failed (rc={r.returncode})")
    skills = dest / ".claude" / "skills"
    texts = [f.read_text(encoding="utf-8") for f in skills.rglob("*.md")]
    good = sum(t.count("py -3 .claude/scripts/") for t in texts)
    bad = sum(t.count("python3 .claude/scripts/") for t in texts)
    if good == 0 or bad != 0:
        problems.append(f"the installed prefix: `py -3` {good}×, `python3` {bad}×")
    return done(ctx, problems)


def _agent_gitignore(ctx):
    """On an isolated install the agent files are in `.gitignore` (the second level of the installed paths and the
    registry), `.github/workflows/` is not; for tracked agent files the line of the `git rm -r --cached` command,
    the git index untouched; a centralized reinstall removes the block."""
    from . import layout
    from .matrix import Combo
    problems = []
    root = ctx.workdir / "gi"
    (root / ".github" / "workflows").mkdir(parents=True)
    (root / ".github" / "workflows" / "ci.yml").write_text("on: push\n", encoding="utf-8")
    git(root, "init", "-q", "-b", "main"); git(root, "add", "-A"); git(root, "commit", "-q", "-m", "init")
    res = layout.install(Combo("copilot", "hu", "hu"), root)
    if res.returncode != 0:
        return done(ctx, [f"the install failed — {(res.stdout + res.stderr)[-300:]}"])
    gi = (root / ".gitignore").read_text(encoding="utf-8")
    for rule in (".github/agents/", ".github/skills/", ".github/scripts/", ".github/alespec-blocks/",
                 ".github/alespec-install.json", ".github/copilot/settings.json"):
        if rule not in gi.splitlines():
            problems.append(f"isolated: the `.gitignore` rule is missing: {rule}")
    if "workflows" in gi:
        problems.append("isolated: `.github/workflows/` got into `.gitignore`")
    git(root, "add", "-A")
    staged = git(root, "diff", "--cached", "--name-only").stdout.split()
    leak = [f for f in staged if f.startswith(".github/") and f != ".github/workflows/ci.yml"]
    if leak:
        problems.append(f"isolated: a trackable agent file remained: {leak[:3]}")
    git(root, "commit", "-q", "-m", "telepítés")
    git(root, "add", "-f", ".github/agents"); git(root, "commit", "-q", "-m", "régi: követett ágensek")
    res = layout.install(Combo("copilot", "hu", "hu"), root)
    if "git rm -r --cached -- .github/agents" not in res.stdout:
        problems.append(f"tracked agent file: the command is not printed — {res.stdout[-400:]}")
    if not git(root, "ls-files", ".github/agents").stdout.strip():
        problems.append("tracked agent file: the installer removed it from the index")
    res = layout.install(Combo("copilot", "hu", "hu", ci_agent="copilot"), root,
                         extra_args=["--git-provider", "github"])
    if res.returncode != 0 or "ale-spec: agent files" in (root / ".gitignore").read_text(encoding="utf-8"):
        problems.append(f"centralized: the block remained (rc={res.returncode}) — {(res.stdout + res.stderr)[-300:]}")
    return done(ctx, problems)


def _training_banner_on_write(ctx):
    """In the training install's writing skills (`00`, `01` …) the „warning already at write time” block stands
    (`INCLUDE-TRAINING`), in the normal install there is no trace of it (neither the block nor the marker)."""
    from . import layout
    from .matrix import Combo
    problems = []
    for training in (False, True):
        root = ctx.workdir / f"tb-{training}"
        root.mkdir()
        git(root, "init", "-q", "-b", "main")
        res = layout.install(Combo("claude", "hu", "hu", training=training), root)
        if res.returncode != 0:
            problems.append(f"training={training}: the install failed — {(res.stdout + res.stderr)[-300:]}")
            continue
        skills = root / ".claude" / "skills"
        texts = {d.name: (d / "SKILL.md").read_text(encoding="utf-8") for d in skills.iterdir() if (d / "SKILL.md").is_file()}
        marker = [n for n, t in texts.items() if "INCLUDE-TRAINING" in t]
        block = [n for n, t in texts.items() if "training_banner.py <a fájl útja>" in t]
        if marker:
            problems.append(f"training={training}: unresolved marker: {marker[:3]}")
        want = {"as-01-add-cycles", "as-00-project-setup", "as-02-write-spec"}
        if training and not want <= set(block):
            problems.append(f"training: the block is missing: {sorted(want - set(block))}")
        if not training and block:
            problems.append(f"normal: the block got in: {block[:3]}")
    return done(ctx, problems)


def _sonar_podman_hidden(ctx):
    """The Sonar plugins (`sonar-remote`, `sonar-local`): with podman the scanner runs with `--userns=keep-id` (on the
    owner-only readable `.alespec-tls/` run folder the rootless container stopped with `AccessDeniedException`
    — the User's case), with docker not; among the switches `sonar.scanner.excludeHiddenFiles`."""
    import importlib.util
    problems = []
    for name in ("sonar-remote", "sonar-local"):
        spec = importlib.util.spec_from_file_location(f"sp_{name}", ROOT / "prompts" / "plugins" / name / "run.py")
        sys.path.insert(0, str(SCRIPTS))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        got = mod.podman_keep_id('podman run --rm -v "/p:/usr/src:z" img')
        if "--userns=keep-id" not in got or mod.podman_keep_id("docker run --rm img") != "docker run --rm img":
            problems.append(f"{name}: podman_keep_id — {got}")
        if mod.podman_keep_id("podman run --userns=auto img").count("--userns") != 1:
            problems.append(f"{name}: it also added it next to the existing --userns")
        text = (ROOT / "prompts" / "plugins" / name / "run.py").read_text(encoding="utf-8")
        if '"sonar.scanner.excludeHiddenFiles", "true"' not in text:
            problems.append(f"{name}: no `sonar.scanner.excludeHiddenFiles`")
    return done(ctx, problems)


PRODUCT_SCRIPTS = ("alespec-version", "cycle-status", "local-tls", "main-ahead-check", "roadmap-close",
                   "roadmap-merge", "secrets-check", "version-bump", "worktree-setup",
                   "write-scope-check", "cycle-open", "git-preflight", "phase-commit", "small-change-check",
                   "plugin-run", "finish-pr", "setup-branch")


def _cp1252(ctx):
    """The product scripts do not fail at printing on an old code-page console (`cp1252`) either."""
    problems = []
    env = dict(os.environ, PYTHONIOENCODING="cp1252")
    for name in PRODUCT_SCRIPTS:
        r = ctx.run([sys.executable, str(SCRIPTS / f"{name}.py"), "--help"], cwd=ctx.workdir, env=env,
                    stdin_devnull=True, timeout=60)
        if "UnicodeEncodeError" in (r.stdout + r.stderr):
            problems.append(f"{name}.py --help: UnicodeEncodeError (cp1252)")
    return done(ctx, problems)


def _pcm_generated_files(ctx):
    """After the commit of the narrow-rule phases (`01`, `report-bug-fix`) the generated
    `cycle-status.md` does not stay uncommitted either — the worktree is clean."""
    problems = []
    root, c = _pcm_repo(ctx)
    (root / c / "cycle-design-input.md").write_text("# design\n", encoding="utf-8")
    (root / "specs" / "roadmap.md").write_text("# Roadmap\n\n## Cycle 01 — x\n\nmódosítva\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "01", "--cycle", c, "--no-close")
    dirty = git(root, "status", "--porcelain").stdout.strip()
    if r.returncode != 0 or dirty:
        problems.append(f"01: rc={r.returncode}, dirty: {dirty!r}")
    (root / c / "bugfix-01").mkdir()
    (root / c / "bugfix-01" / "bug-report.md").write_text("# Hiba\n\n**Státusz:** Rögzítve\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "report-bug-fix", "--cycle", c, "--bugfix", "01", "--no-close")
    dirty = git(root, "status", "--porcelain").stdout.strip()
    if r.returncode != 0 or dirty:
        problems.append(f"report-bug-fix: rc={r.returncode}, dirty: {dirty!r}")
    return done(ctx, problems)


def _phase_close_not_a_bug(ctx):
    """After a „nem hiba” bug ticket the tail of `report-bug` does not suggest a sync; after a
    `Rögzítve` bug ticket (with a closed spec) it does."""
    c = "specs/cycle-01-x"
    spec = "# Spec\n\n**Státusz:** Tervezésre kész\n"
    root = project(ctx, conventions(), cycle="cycle-01-x", branch="feature/cycle-01-x",
                   files={f"{c}/spec.md": spec, "specs/roadmap.md": "# R\n"})
    bug = root / c / "bugfix-01" / "bug-report.md"
    bug.parent.mkdir(parents=True)
    problems = []
    for status, want_sync in (("Lezárva — nem hiba", False), ("Rögzítve", True)):
        bug.write_text(f"# Hibajegy 01 — x\n\n**Státusz:** {status}\n", encoding="utf-8")
        r = script(ctx, "phase-close.py", "--phase", "report-bug", "--result", "pass", "--cycle", c, cwd=root)
        has = "/as-synchronize" in (r.stdout or "")
        if r.returncode != 0 or has != want_sync:
            problems.append(f"{status}: rc={r.returncode}, sync suggestion={has} (expected {want_sync}) — "
                            f"{(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _phase_close_09a_sdd(ctx):
    """The tail of `09a` per `SDD mode`: on the centralized path there is no `/as-merge`, the sentence about CI
    and the `/as-finish-pr` code block stand; on the isolated path `/clear`, the `/as-merge` code block and the
    line of the PR merged at the provider (`/as-finish-pr`); a wrong value is `exit 2`."""
    keys = json.loads((ROOT / "prompts/lang/status-keys.json").read_text(encoding="utf-8"))["hu"]["ui"]
    c = "specs/cycle-01-x"
    problems = []
    root = project(ctx, conventions(pr="yes"), cycle="cycle-01-x", branch="feature/cycle-01-x",
                   files={"specs/roadmap.md": "# R\n"})
    for mode in ("centralized", "isolated", "n/a"):
        (root / "conventions.md").write_text(
            conventions(pr="yes").replace("**SDD mode:** isolated", f"**SDD mode:** {mode}"),
            encoding="utf-8")
        r = script(ctx, "phase-close.py", "--phase", "09a", "--result", "pass", "--cycle", c, cwd=root)
        out = r.stdout or ""
        if mode == "centralized":
            expect(r, 0, keys["pc_09a_centralized"], f"/as-finish-pr input: @{c}", problems=problems, label=mode)
            if "/as-merge " in out:
                problems.append(f"{mode}: `/as-merge` stands in the tail — {out.strip()[-240:]}")
        elif mode == "isolated":
            expect(r, 0, keys["pc_clear"], f"/as-merge input: @{c}", f"/as-finish-pr input: @{c}",
                   problems=problems, label=mode)
        else:
            expect(r, 2, "SDD mode", problems=problems, label=mode)
    # rule-based close (L35-D14): only the README stands in `.ci/`, `CI_AGENT="none"` → the rules'
    # sentence, `/as-finish-pr` stays; with an entry the CI's sentence
    (root / "conventions.md").write_text(
        conventions(pr="yes").replace("**SDD mode:** isolated", "**SDD mode:** centralized"), encoding="utf-8")
    (root / ".ci").mkdir(exist_ok=True)
    (root / ".ci" / "README.md").write_text('# x\n\n```\nCI_AGENT="none"\nCI_PROVIDER="github"\n```\n',
                                           encoding="utf-8")
    r = script(ctx, "phase-close.py", "--phase", "09a", "--result", "pass", "--cycle", c, cwd=root)
    expect(r, 0, keys["pc_09a_rules"], f"/as-finish-pr input: @{c}", problems=problems, label="rules")
    if keys["pc_09a_centralized"] in (r.stdout or ""):
        problems.append("rules: the CI's sentence was printed too")
    (root / ".ci" / "ci-run-skill.sh").write_text('CI_AGENT="claude-code"\n', encoding="utf-8")
    r = script(ctx, "phase-close.py", "--phase", "09a", "--result", "pass", "--cycle", c, cwd=root)
    expect(r, 0, keys["pc_09a_centralized"], problems=problems, label="rules+entry")
    return done(ctx, problems)


# ── the close after a PR merged at the provider (`finish-pr.py`, `/as-finish-pr`) ─────────────

FP_CYCLE = "specs/cycle-01-x"


def _fp_repo(ctx, name, provider="GitHub", pr=True):
    """(root, env): the cycle branch with `✅` in the roadmap pushed (as `/as-create-pr` leaves it),
    and — with `pr` — the PR / MR opened at the stub; the stubs at the front of PATH."""
    root = ctx.workdir / name
    root.mkdir()
    conv = conventions(pr="yes") + f"## Merge stratégia\n\n- **Szolgáltató:** {provider}\n- **Merge típusa:** squash\n\n"
    (root / "conventions.md").write_text(conv, encoding="utf-8")
    (root / FP_CYCLE).mkdir(parents=True)
    (root / FP_CYCLE / "spec.md").write_text("# Spec\n", encoding="utf-8")
    (root / "specs" / "roadmap.md").write_text("# Roadmap\n\n## Cycle 01 — x\n\n## Cycle 02 — y\n", encoding="utf-8")
    bare = ctx.workdir / f"{name}.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    git(root, "init", "-q", "-b", "main"); git(root, "add", "-A"); git(root, "commit", "-q", "-m", "init")
    git(root, "remote", "add", "origin", str(bare)); git(root, "push", "-q", "origin", "main")
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    rm = root / "specs" / "roadmap.md"
    rm.write_text(rm.read_text(encoding="utf-8").replace("## Cycle 01 — x", "## Cycle 01 — x ✅"), encoding="utf-8")
    git(root, "commit", "-q", "-am", "cycle-01: 09a-create-pr")
    git(root, "push", "-q", "-u", "origin", "feature/cycle-01-x")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GH_STUB", "GLAB_STUB"))}
    env["PATH"] = f"{ROOT / 'tests' / 'tools'}{os.pathsep}{os.environ.get('PATH', '')}"
    if pr and provider == "GitHub":
        _er_tool(root, env["PATH"], provider, "pr", "create", "--base", "main", "--head", "feature/cycle-01-x",
                 "--title", "cycle-01", "--body", "x")
    elif pr and provider == "GitLab":
        _er_tool(root, env["PATH"], provider, "mr", "create", "--source-branch", "feature/cycle-01-x",
                 "--target-branch", "main", "--title", "cycle-01", "--description", "x", "--yes")
    return root, env


def _fp_branch(root):
    return git(root, "symbolic-ref", "--short", "HEAD").stdout.strip()


def _finish_pr_github(ctx):
    """GitHub: open PR → `exit 1` (the sentence of `fp_open`), the branch does not switch; merged at the provider
    (with the stub, squash) → `exit 0`, we stand on the main branch, the main branch carries the merged commit,
    the roadmap's `✅` is there; `phase-close --phase 09c` gives the next step: `/as-add-cycles` for a planned
    cycle, `/as-write-spec` for an opened one."""
    keys = _rs_keys()
    problems = []
    root, env = _fp_repo(ctx, "gh")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 1, keys["fp_open"].split("{url}")[0], problems=problems, label="open PR")
    if _fp_branch(root) != "feature/cycle-01-x":
        problems.append(f"open PR: switched branch ({_fp_branch(root)})")
    _er_tool(root, env["PATH"], "GitHub", "pr", "merge", "1", "--squash")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 0, keys["fp_merged"].split("{url}")[0], keys["fp_roadmap_closed"], problems=problems,
           label="merged PR")
    if _fp_branch(root) != "main":
        problems.append(f"merged PR: we are not on the main branch ({_fp_branch(root)})")
    if "✅" not in (root / "specs" / "roadmap.md").read_text(encoding="utf-8"):
        problems.append("merged PR: no `✅` on the main branch's roadmap")
    # the next cycle is only planned (no folder, no branch): `/as-add-cycles` opens it (the branch, the folder, the
    # source point, `after_cycle_open`) — not `/as-write-spec` (adam-demo: `/as-finish-pr` offered the spec)
    r = script(ctx, "phase-close.py", "--phase", "09c", "--result", "pass", "--cycle", FP_CYCLE, cwd=root, env=env)
    expect(r, 0, "/as-add-cycles", problems=problems, label="phase-close 09c (planned)")
    if "/as-write-spec" in (r.stdout or ""):
        problems.append("phase-close 09c: a planned cycle got `/as-write-spec`")
    # an opened next cycle (its folder exists): its spec
    (root / "specs" / "cycle-02-y").mkdir(parents=True)
    (root / "specs" / "cycle-02-y" / "cycle-design-input.md").write_text("# x\n", encoding="utf-8")
    r = script(ctx, "phase-close.py", "--phase", "09c", "--result", "pass", "--cycle", FP_CYCLE, cwd=root, env=env)
    expect(r, 0, "/as-write-spec", "cycle-02", problems=problems, label="phase-close 09c (opened)")
    return done(ctx, problems)


def _finish_pr_gitlab(ctx):
    """GitLab: after the merged MR (`glab mr list --all -F json`, `merged`) `exit 0`, on the main branch."""
    keys = _rs_keys()
    problems = []
    root, env = _fp_repo(ctx, "gl", provider="GitLab")
    _er_tool(root, env["PATH"], "GitLab", "mr", "merge", "1", "--yes", "--squash")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 0, keys["fp_merged"].split("{url}")[0], keys["fp_roadmap_closed"], problems=problems, label="GitLab")
    if _fp_branch(root) != "main":
        problems.append(f"GitLab: we are not on the main branch ({_fp_branch(root)})")
    return done(ctx, problems)


def _finish_pr_reused_branch(ctx):
    """Two MRs from the same branch (the User's GitLab case): `!1` merged, the branch got a newer commit
    → without an MR `exit 1` (`fp_stale`), without a branch switch; with the open `!2` `exit 1`
    (`fp_open`) — the old, merged `!1` does not count; after merging `!2` `exit 0`."""
    keys = _rs_keys()
    problems = []
    root, env = _fp_repo(ctx, "reuse", provider="GitLab")
    _er_tool(root, env["PATH"], "GitLab", "mr", "merge", "1", "--yes")
    (root / FP_CYCLE / "spec.md").write_text("# Spec\n\nújabb\n", encoding="utf-8")
    git(root, "commit", "-q", "-am", "újabb commit"); git(root, "push", "-q")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 1, keys["fp_stale"].split("(")[0], problems=problems, label="newer commit, without an MR")
    if _fp_branch(root) != "feature/cycle-01-x":
        problems.append("newer commit, without an MR: switched branch")
    _er_tool(root, env["PATH"], "GitLab", "mr", "create", "--source-branch", "feature/cycle-01-x",
             "--target-branch", "main", "--title", "cycle-01 (2)", "--description", "x", "--yes")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 1, keys["fp_open"].split("{url}")[0], problems=problems, label="open !2, with a merged !1")
    if _fp_branch(root) != "feature/cycle-01-x":
        problems.append("open !2: switched branch")
    _er_tool(root, env["PATH"], "GitLab", "mr", "merge", "2", "--yes")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 0, keys["fp_merged"].split("{url}")[0], problems=problems, label="!2 merged")
    return done(ctx, problems)


def _finish_pr_stops(ctx):
    """The stops: a PR closed without merging → `exit 1`; no PR → `exit 1`; a dirty worktree
    after a merged PR → `exit 1`, without a branch switch; Bitbucket → `exit 3` (cannot be queried),
    with `--merged` `exit 0`; a missing `✅` on the main branch's roadmap → `exit 0` and the warning line."""
    keys = _rs_keys()
    problems = []
    root, env = _fp_repo(ctx, "closed")
    _er_tool(root, env["PATH"], "GitHub", "pr", "close", "1")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 1, keys["fp_closed"].split("{url}")[0], problems=problems, label="closed PR")
    root, env = _fp_repo(ctx, "nopr", pr=False)
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 1, "feature/cycle-01-x", problems=problems, label="no PR")
    root, env = _fp_repo(ctx, "dirty")
    _er_tool(root, env["PATH"], "GitHub", "pr", "merge", "1", "--squash")
    (root / FP_CYCLE / "spec.md").write_text("# Spec\n\nmódosítva\n", encoding="utf-8")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 1, keys["fp_dirty"].split("{files}")[0] + "specs/cycle-01-x/spec.md", problems=problems,
           label="dirty worktree")
    if _fp_branch(root) != "feature/cycle-01-x":
        problems.append("dirty worktree: switched branch")
    root, env = _fp_repo(ctx, "bb", provider="Bitbucket Cloud", pr=False)
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 3, "Bitbucket Cloud", problems=problems, label="Bitbucket")
    rm = root / "specs" / "roadmap.md"
    rm.write_text(rm.read_text(encoding="utf-8").replace(" ✅", ""), encoding="utf-8")
    (root / "app.txt").write_text("a ciklus kódja\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "régi PR: lezárás nélkül"); git(root, "push", "-q")
    git(root, "switch", "-q", "main"); git(root, "merge", "-q", "--squash", "feature/cycle-01-x")
    git(root, "commit", "-q", "-m", "squash"); git(root, "push", "-q", "origin", "main")
    git(root, "reset", "-q", "--hard", "HEAD~1"); git(root, "switch", "-q", "feature/cycle-01-x")
    r = script(ctx, "finish-pr.py", FP_CYCLE, "--merged", cwd=root, env=env)
    expect(r, 0, keys["fp_merged_told"].split("(")[0], keys["fp_roadmap_open"].split("`")[0], problems=problems,
           label="Bitbucket --merged, without ✅")
    if _fp_branch(root) != "main" or git(root, "log", "-1", "--format=%s").stdout.strip() != "squash":
        problems.append(f"Bitbucket --merged: the main branch is not the merged one ({_fp_branch(root)})")
    return done(ctx, problems)


def _setup_branch(ctx):
    """`setup-branch.py`: on the main branch a new branch (`feature/project-setup`, for a taken name `-2`), even if there
    are cycles already; on a cycle's branch it stays (`cycle`); on the setup branch it continues; on another branch `exit 1`."""
    problems = []
    root = project(ctx, conventions(pr="yes"), cycle="cycle-01-x")
    r = script(ctx, "setup-branch.py", cwd=root)
    expect(r, 0, "SETUP-BRANCH: feature/project-setup (new)", problems=problems, label="main branch")
    if git(root, "symbolic-ref", "--short", "HEAD").stdout.strip() != "feature/project-setup":
        problems.append("main branch: did not switch to the setup branch")
    r = script(ctx, "setup-branch.py", cwd=root)
    expect(r, 0, "SETUP-BRANCH: feature/project-setup (continued)", problems=problems, label="continuation")
    git(root, "switch", "-q", "main")
    r = script(ctx, "setup-branch.py", "--dry-run", cwd=root)
    expect(r, 0, "SETUP-BRANCH: feature/project-setup-2 (new)", problems=problems, label="taken name")
    if git(root, "symbolic-ref", "--short", "HEAD").stdout.strip() != "main":
        problems.append("--dry-run: switched branch")
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    r = script(ctx, "setup-branch.py", cwd=root)
    expect(r, 0, "SETUP-BRANCH: feature/cycle-01-x (cycle)", problems=problems, label="cycle's branch")
    git(root, "switch", "-q", "-c", "sajat-ag")
    r = script(ctx, "setup-branch.py", cwd=root)
    expect(r, 1, "git switch main", problems=problems, label="another branch")
    return done(ctx, problems)



def _setup_branch_install_files(ctx):
    """The uncommitted framework files of a fresh install (`install_files.py`): the git preflight of `00` does not
    take them as a dirty tree (`branch` + `install_files`), `setup-branch.py` commits them on the setup branch,
    the main branch untouched; an own file or an own `.gitignore` line is still `dirty`."""
    problems = []
    root = project(ctx, conventions(pr="yes"), remote=True, files={".gitignore": "target/\n"})
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "gitignore"); git(root, "push", "-q", "origin", "main")
    for rel, text in {".alespec-env/README.md": "x\n", ".alespec-hooks/sandbox.sh": "x\n", ".ci/README.md": "x\n"}.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    with open(root / ".gitignore", "a", encoding="utf-8") as f:
        f.write(".alespec-secrets/*\n!.alespec-secrets/README.md\n\n# ale-spec: agent files\n.claude/skills/\n")
    r, d = _gp(ctx, root, "--cycle", "feature/project-setup")
    if d.get("next") != "branch" or d.get("dirty") or len(d.get("install_files", [])) != 4:
        problems.append(f"only framework files: {d}")
    r, d = _gp(ctx, root)
    if d.get("next") != "dirty":
        problems.append(f"not the setup's call — the framework file is dirty too: {d}")
    (root / "sajat.txt").write_text("x\n", encoding="utf-8")
    with open(root / ".gitignore", "a", encoding="utf-8") as f:
        f.write("node_modules/\n")
    r, d = _gp(ctx, root, "--cycle", "feature/project-setup")
    if d.get("next") != "dirty" or sorted(d.get("dirty", [])) != [".gitignore", "sajat.txt"]:
        problems.append(f"own file and own .gitignore line: {d}")
    (root / "sajat.txt").unlink()
    lines = (root / ".gitignore").read_text(encoding="utf-8").splitlines()
    (root / ".gitignore").write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
    r = script(ctx, "setup-branch.py", cwd=root)
    expect(r, 0, "chore: ale-spec install files", problems=problems, label="the setup branch")
    if git(root, "status", "--porcelain").stdout.strip():
        problems.append("after the framework files' commit the tree is not clean")
    if git(root, "log", "-1", "--format=%s").stdout.strip() != "chore: ale-spec install files":
        problems.append("no `chore: ale-spec install files` commit on the setup branch")
    if git(root, "rev-list", "--count", "origin/main..main").stdout.strip() != "0":
        problems.append("a commit also got onto the main branch")
    return done(ctx, problems)

def _phase_close_00_branch(ctx):
    """The tail of `00` per branch: on the setup branch in a project with PRs, if the branch is ahead of the main branch,
    `/as-create-pr` (without input), without a commit `/as-add-cycles`; without a PR `/as-add-cycles`; on a cycle's branch the cycle's first open phase (not `/as-add-cycles`)."""
    keys = _rs_keys()
    problems = []
    root = project(ctx, conventions(pr="yes"), cycle="cycle-01-x", branch="feature/project-setup",
                   files={"specs/cycle-01-x/spec.md": "# Spec\n\n**Státusz:** Piszkozat\n"})
    r = script(ctx, "phase-close.py", "--phase", "00", "--result", "pass", cwd=root)
    expect(r, 0, "/as-add-cycles", problems=problems, label="setup branch, no commit beyond the main branch")
    (root / "conventions.md").write_text(conventions(pr="yes") + "\n", encoding="utf-8")
    git(root, "commit", "-q", "-am", "cycle-01: 00-project-setup")
    r = script(ctx, "phase-close.py", "--phase", "00", "--result", "pass", cwd=root)
    expect(r, 0, keys["pc_00_pr"].split("`")[0], "/as-create-pr", problems=problems, label="setup branch, PR")
    if "/as-add-cycles" in (r.stdout or ""):
        problems.append("setup branch, PR: `/as-add-cycles` stands")
    (root / "conventions.md").write_text(conventions(pr="no"), encoding="utf-8")
    r = script(ctx, "phase-close.py", "--phase", "00", "--result", "pass", cwd=root)
    expect(r, 0, "/as-add-cycles", problems=problems, label="setup branch, without a PR")
    (root / "conventions.md").write_text(conventions(pr="yes") + "\n", encoding="utf-8")
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    r = script(ctx, "phase-close.py", "--phase", "00", "--result", "pass", cwd=root)
    expect(r, 0, keys["pc_00_cycle"].split("`")[0], "/as-write-spec", "cycle-01-x", problems=problems, label="cycle's branch")
    if "/as-add-cycles" in (r.stdout or "") or "/as-create-pr" in (r.stdout or ""):
        problems.append(f"cycle's branch: wrong command — {(r.stdout or '')[-300:]}")
    r = script(ctx, "phase-close.py", "--phase", "09a", "--result", "pass", cwd=root)
    expect(r, 0, keys["pc_09a_setup"].split("(")[0], "/as-finish-pr", problems=problems, label="09a without a cycle")
    r = script(ctx, "phase-close.py", "--phase", "09c", "--result", "pass", cwd=root)
    expect(r, 0, "/as-add-cycles", problems=problems, label="09c without a cycle, without a roadmap")
    return done(ctx, problems)


def _finish_pr_setup(ctx):
    """`finish-pr.py` without a cycle, on the setup branch: the current branch's PR; merged → `exit 0`, on the main branch,
    without a roadmap line; on the main branch without a cycle → `exit 1`."""
    keys = _rs_keys()
    problems = []
    root, env = _fp_repo(ctx, "setup", pr=False)
    git(root, "switch", "-q", "-c", "feature/project-setup", "main")
    (root / "conventions.md").write_text((root / "conventions.md").read_text(encoding="utf-8") + "\nmódosítva\n",
                                         encoding="utf-8")
    git(root, "commit", "-q", "-am", "setup"); git(root, "push", "-q", "-u", "origin", "feature/project-setup")
    _er_tool(root, env["PATH"], "GitHub", "pr", "create", "--base", "main", "--head", "feature/project-setup",
             "--title", "project setup", "--body", "x")
    _er_tool(root, env["PATH"], "GitHub", "pr", "merge", "1", "--squash")
    # the entry gate: after the merge the main branch is ahead exactly because of this — `as-finish-pr` is an exception
    r = script(ctx, "main-ahead-check.py", "--skill", "as-finish-pr", cwd=root, env=env)
    expect(r, 0, problems=problems, label="entry gate after the merge")
    r = script(ctx, "finish-pr.py", cwd=root, env=env)
    expect(r, 0, keys["fp_merged"].split("{url}")[0], problems=problems, label="setup PR")
    if "roadmap" in (r.stdout or "").lower():
        problems.append("setup PR: a roadmap line stands")
    if git(root, "symbolic-ref", "--short", "HEAD").stdout.strip() != "main":
        problems.append("setup PR: we are not on the main branch")
    r = script(ctx, "finish-pr.py", cwd=root, env=env)
    expect(r, 1, keys["fp_no_setup_branch"].split("`")[0], problems=problems, label="on the main branch, without a cycle")
    return done(ctx, problems)


# ── the end of the bugfix cycle: continuing the suspended cycle ──────────────

RS_BUG = "specs/cycle-12.1_bugfix_login"
RS_SUSP = "specs/cycle-13-x"
RS_ROADMAP = ("# Roadmap\n\n## Cycle 12 — a ✅\n\n## Cycle 12.1 — login (bugfix)\n\n## Cycle 13 — x\n\n"
              "## Cycle 14 — y\n")


def _rs_keys():
    return json.loads((ROOT / "prompts/lang/status-keys.json").read_text(encoding="utf-8"))["hu"]["ui"]


def _rs_repo(ctx, field="cycle-13-x · `feature/cycle-13-x` ág · 06-implement", merged=True, pr="no",
             validated=False, other_bugfix=False, sdd="isolated"):
    """A git project: the suspended 13 on its own branch (stood at `06`, has `analyze-report.md`,
    `suspended.md`), the `12.1` bugfix cycle with the `Felfüggesztett ciklus` field; `merged` → the
    `12.1` merged into `main` (we stand there), otherwise we stand on the branch of `12.1`, without a merge."""
    conv = conventions(pr=pr).replace("**SDD mode:** isolated", f"**SDD mode:** {sdd}")
    root = project(ctx, conv, files={"specs/roadmap.md": RS_ROADMAP})
    git(root, "switch", "-q", "-c", "feature/cycle-13-x")
    s = root / RS_SUSP
    s.mkdir(parents=True)
    (s / "spec.md").write_text("# Spec\n\n**Státusz:** Kész\n", encoding="utf-8")
    (s / "plan.md").write_text("# Terv\n\n**Státusz:** Task írásra kész\n", encoding="utf-8")
    (s / "tasks.md").write_text("# Taskok\n\n**Státusz:** Implementálásra kész\n", encoding="utf-8")
    (s / "analyze").mkdir()
    (s / "analyze" / "analyze-report.md").write_text("# Analízis\n\n**Státusz:** PASS\n", encoding="utf-8")
    if validated:
        (s / "test-report" / "validate").mkdir(parents=True)
        (s / "test-report" / "validate" / "validation-report.md").write_text(FR_REPORT, encoding="utf-8")
    (s / "suspended.md").write_text("# Felfüggesztve\n\ncycle-12.1_bugfix_login\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: suspended (report-bug)")
    if other_bugfix:
        git(root, "switch", "-q", "main"); git(root, "switch", "-q", "-c", "feature/cycle-12.2_bugfix_y")
        o = root / "specs/cycle-12.2_bugfix_y/bugfix-01"
        o.mkdir(parents=True)
        (o / "bug-report.md").write_text("# Hibajegy 01 — y\n\n**Státusz:** Rögzítve\n**Felfüggesztett ciklus:** —\n",
                                         encoding="utf-8")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-12.2: report-bug-new")
    git(root, "switch", "-q", "main"); git(root, "switch", "-q", "-c", "feature/cycle-12.1_bugfix_login")
    b = root / RS_BUG / "bugfix-01"
    b.mkdir(parents=True)
    (b / "bug-report.md").write_text(f"# Hibajegy 01 — login\n\n**Státusz:** Bedolgozva\n"
                                     f"**Felfüggesztett ciklus:** {field}\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-12.1: 09 - done")
    if merged:
        git(root, "switch", "-q", "main")
        git(root, "merge", "-q", "--no-ff", "-m", "Merge 12.1", "feature/cycle-12.1_bugfix_login")
    return root


def _rs_check(r, problems, label, *, question=True, susp="cycle-13-x", expected="/as-analyze"):
    keys = _rs_keys()
    out = r.stdout or ""
    expect(r, 0, f"/as-synchronize input: @specs/{susp}", problems=problems, label=label)
    if "/as-write-spec" in out:
        problems.append(f"{label}: the tail gives a respecification — {out.strip()[-240:]}")
    if expected and f"`{expected} input: @specs/{susp}`" not in out:
        problems.append(f"{label}: the expected step is not `{expected}` — {out.strip()[-240:]}")
    if "alespec-resume-" in out:
        problems.append(f"{label}: a temporary path in the output")
    last = out.strip().splitlines()[-1] if out.strip() else ""
    q = keys["pc_resume_question"].split("`")[0]
    if question and not last.startswith(q):
        problems.append(f"{label}: the last line is not the switch-back question: {last!r}")
    if not question and q in out:
        problems.append(f"{label}: a question line stands, though it should not — {last!r}")


def _pcl_resume_09(ctx):
    """`09` at the end of a bugfix cycle: the sync of the suspended 13 (not `/as-write-spec`),
    the expected `/as-analyze`, the phase, the branch, and the last line is the switch-back question."""
    problems = []
    root = _rs_repo(ctx)
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "09")
    expect(r, 0, "feature/cycle-13-x", _rs_keys()["ph_implement"].split(" (")[0], problems=problems, label="09 phase")
    return done(ctx, problems)


def _pcl_resume_validated(ctx):
    """The suspended cycle with a green full round in `validate/`: the expected step is `/as-validate`."""
    problems = []
    root = _rs_repo(ctx, validated=True)
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "validated", expected="/as-validate")
    return done(ctx, problems)


def _pcl_resume_09b(ctx):
    """`09b`: the branch of `12.1` is not merged into the local main branch (it merged at the provider) — the tail
    names the 13, not `12.1`."""
    problems = []
    root = _rs_repo(ctx, merged=False, pr="yes")
    r = script(ctx, "phase-close.py", "--phase", "09b", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "09b")
    if "@specs/cycle-12.1" in (r.stdout or ""):
        problems.append("09b: names the closed 12.1")
    return done(ctx, problems)


def _pcl_resume_09a_centralized(ctx):
    """Centralized `09a` at the end of a bugfix cycle: the tail is `/as-finish-pr` (the PR has not merged
    yet) — the continuation of the suspended cycle is given by `09c`, not `09a`."""
    problems = []
    root = _rs_repo(ctx, merged=False, pr="yes", sdd="centralized")
    r = script(ctx, "phase-close.py", "--phase", "09a", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    expect(r, 0, f"/as-finish-pr input: @{RS_BUG}", problems=problems, label="09a centralized")
    if "/as-synchronize" in (r.stdout or ""):
        problems.append("09a centralized: the continuation tail appeared before the merge")
    return done(ctx, problems)


def _pcl_resume_09c(ctx):
    """`09c` (after a PR merged at the provider): the branch of `12.1` is not merged into the local main branch
    (squash at the provider) — the tail names the suspended 13, not `12.1`."""
    problems = []
    root = _rs_repo(ctx, merged=False, pr="yes", sdd="centralized")
    r = script(ctx, "phase-close.py", "--phase", "09c", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "09c")
    if "@specs/cycle-12.1" in (r.stdout or ""):
        problems.append("09c: names the closed 12.1")
    return done(ctx, problems)


def _pcl_resume_09a_isolated(ctx):
    """Isolated `09a`: the tail is unchanged (`/as-merge`)."""
    problems = []
    root = _rs_repo(ctx, merged=False, pr="yes")
    r = script(ctx, "phase-close.py", "--phase", "09a", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    expect(r, 0, f"/as-merge input: @{RS_BUG}", problems=problems, label="09a isolated")
    if "/as-synchronize" in (r.stdout or ""):
        problems.append("09a isolated: the continuation tail appeared")
    return done(ctx, problems)


def _pcl_resume_09c_ci(ctx):
    """In a CI run (`AS_CI_RUN=1`) the continuation tail of `09c` gives the command, not the question's line."""
    problems = []
    root = _rs_repo(ctx, merged=False, pr="yes", sdd="centralized")
    r = script(ctx, "phase-close.py", "--phase", "09c", "--result", "pass", "--cycle", RS_BUG, cwd=root,
               env={"AS_CI_RUN": "1"})
    _rs_check(r, problems, "09c CI", question=False)
    return done(ctx, problems)


def _pcl_resume_worktree(ctx):
    """The suspended branch stands in another worktree: the `cd` line, without a question."""
    problems = []
    root = _rs_repo(ctx)
    wt = ctx.workdir / "wt13"
    git(root, "worktree", "add", "-q", str(wt), "feature/cycle-13-x")
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "munkafa", question=False)
    if f"cd {wt}" not in (r.stdout or ""):
        problems.append(f"worktree: no `cd {wt}` line — {(r.stdout or '').strip()[-240:]}")
    if "git switch" in (r.stdout or ""):
        problems.append(f"worktree: a `git switch` block stands — {(r.stdout or '').strip()[-240:]}")
    return done(ctx, problems)


def _pcl_resume_switch(ctx):
    """Standing on the main branch the tail states that one has to switch before the sync, and gives the `git switch <branch>`
    block before the `/clear` line (the last line stays the question); standing on the suspended cycle's branch
    there is no switch line and no `git switch` block."""
    keys = _rs_keys()
    problems = []
    root = _rs_repo(ctx)
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "main branch")
    out = r.stdout or ""
    switch = keys["pc_resume_switch"].split("`")[0]
    block = "```\ngit switch feature/cycle-13-x\n```"
    clear = keys["pc_clear"].split("`")[0]
    if switch not in out or "`main`" not in out or block not in out:
        problems.append(f"main branch: no switch line or `git switch` block — {out.strip()[-300:]}")
    elif clear in out and out.index(block) > out.index(clear):
        problems.append("main branch: the `git switch` block stands after the `/clear` line")
    git(root, "switch", "-q", "feature/cycle-13-x")
    rep = root / RS_BUG / "bugfix-01" / "bug-report.md"
    rep.parent.mkdir(parents=True)
    rep.write_text(git(root, "show", f"main:{RS_BUG}/bugfix-01/bug-report.md").stdout, encoding="utf-8")
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "suspended branch")
    if switch in (r.stdout or "") or "git switch" in (r.stdout or ""):
        problems.append(f"suspended branch: a switch line stands — {(r.stdout or '').strip()[-240:]}")
    return done(ctx, problems)


def _pcl_resume_other_open(ctx):
    """An open `12.2` bugfix cycle before the suspended 13 (the field of `12.1` without a
    phase): the tail names `12.2`, and states that the 13 is still waiting."""
    keys = _rs_keys()
    problems = []
    root = _rs_repo(ctx, field="cycle-13-x", other_bugfix=True)
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    expect(r, 0, "/as-synchronize input: @specs/cycle-12.2_bugfix_y", "`cycle-13-x`",
           keys["pc_resume_wait"].split("(")[0], problems=problems, label="another open one")
    if "@specs/cycle-13-x" in (r.stdout or ""):
        problems.append("another open one: gives the sync of the 13")
    return done(ctx, problems)


def _pcl_no_suspended(ctx):
    """The `Felfüggesztett ciklus` field is `—`: today's tail (the roadmap's next cycle)."""
    problems = []
    root = _rs_repo(ctx, field="—")
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    expect(r, 0, "/as-write-spec input: @specs/roadmap.md, ciklus: cycle-13", problems=problems, label="field —")
    if "/as-synchronize" in (r.stdout or ""):
        problems.append("field —: the continuation tail appeared")
    return done(ctx, problems)


def _pcl_resume_novcs(ctx):
    """Without version control (`09`, the end of the `n/a` branch): the worktree's `suspended.md` → the sync's
    command, the expected step, without a question."""
    problems = []
    root = project(ctx, conventions(vcs=False, pr="n/a"), vcs=False, files={
        "specs/roadmap.md": RS_ROADMAP,
        f"{RS_SUSP}/spec.md": "# Spec\n\n**Státusz:** Kész\n",
        f"{RS_SUSP}/analyze/analyze-report.md": "# Analízis\n\n**Státusz:** PASS\n",
        f"{RS_SUSP}/suspended.md": "# Felfüggesztve\n",
        f"{RS_BUG}/bugfix-01/bug-report.md": "# Hibajegy 01\n\n**Státusz:** Bedolgozva\n"
                                             "**Felfüggesztett ciklus:** cycle-13-x · — · 06-implement\n"})
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "No-VCS", question=False)
    return done(ctx, problems)


def _pcl_cycle_end_novcs(phase):
    def run(ctx):
        """The cycle end of `PR submission: n/a` (without version control): `/as-merge-deploy-test`, `exit 0`."""
        problems = []
        c = "specs/cycle-01-x"
        root = project(ctx, conventions(vcs=False, pr="n/a"), vcs=False, cycle="cycle-01-x")
        r = script(ctx, "phase-close.py", "--phase", phase, "--result", "pass", "--cycle", c, cwd=root)
        expect(r, 0, f"/as-merge-deploy-test input: @{c}", problems=problems, label=f"{phase} n/a")
        return done(ctx, problems)
    return run


def _pcl_cycle_end_invalid(ctx):
    """An invalid `PR submission` value: still `exit 2`, `n/a` among the allowed values."""
    problems = []
    root = project(ctx, conventions(pr="talán"), cycle="cycle-01-x")
    r = script(ctx, "phase-close.py", "--phase", "08", "--result", "pass", "--cycle", "specs/cycle-01-x", cwd=root)
    expect(r, 2, "PR submission", "`n/a`", problems=problems, label="invalid")
    return done(ctx, problems)


def _phase_close_after_merge(ctx):
    """`00` merges right after its commit: the closing tail names the phase's commit."""
    root = project(ctx, conventions(), branch="feature/project-setup", files={"specs/roadmap.md": "# R\n"})
    (root / "VERSION").write_text("0.1.0\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-01: 00-project-setup")
    sha = git(root, "rev-parse", "--short", "HEAD").stdout.strip()
    git(root, "switch", "-q", "main"); git(root, "merge", "-q", "--no-ff", "-m", "Merge feature/project-setup", "feature/project-setup")
    r = script(ctx, "phase-close.py", "--phase", "00", "--result", "pass", cwd=root)
    problems = []
    first = (r.stdout or "").splitlines()[:1]
    if r.returncode != 0 or not first or sha not in first[0]:
        problems.append(f"the tail's first line after merge: {first} (expected: {sha})")
    return done(ctx, problems)


def _phase_close_effort(ctx):
    """In a Copilot install (`phase-effort.json` next to the scripts) on a level change the
    restart line stands instead of `/clear` (`01` → `02`: high; `03b` → `04`: medium;
    `09b` → the spec: high), without a level change `/clear` (`04` → `05`, `02` → `03a`); without the
    file (Claude) always `/clear`."""
    import json as _json
    import shutil
    base = ctx.workdir / "keret"
    tools = base / "scripts"
    shutil.copytree(SCRIPTS, tools, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(SCRIPTS.parent / "lang", base / "lang")
    (tools / "phase-close-links.json").write_text("{}\n", encoding="utf-8")   # the installed form
    c = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 01 — x ✅\n\n## cycle-02 — y\n", f"{c}/spec.md": "# S\n",
                          # cycle-02 already opened (its folder): after `09b` the spec comes, not `/as-add-cycles`
                          "specs/cycle-02-y/cycle-design-input.md": "# D\n"},
                   branch="feature/cycle-01-x")

    def close(phase):
        return ctx.run([sys.executable, str(tools / "phase-close.py"), "--phase", phase, "--result", "pass",
                        "--cycle", c], cwd=root, env=dict(os.environ, **GIT_ENV), stdin_devnull=True, timeout=60)
    CLEAR = "a kontextus kiürítéséhez"      # the `/clear` line (pc_clear)
    problems = []
    for phase in ("01", "04"):
        r = close(phase)
        if r.returncode != 0 or CLEAR not in r.stdout or "copilot --model" in r.stdout:
            problems.append(f"Claude ({phase}): rc={r.returncode} — {r.stdout.strip()[-200:]}")
    (tools / "phase-effort.json").write_text(_json.dumps({
        "session": {"model": "claude-haiku-5.5"},
        "phase_effort": {"default": "medium", "as-write-spec": "high", "as-write-code-plan": "high",
                         "as-write-test-plan": "high"}}), encoding="utf-8")
    want = {"01": "--reasoning-effort high", "03b": "--reasoning-effort medium", "09b": "--reasoning-effort high",
            "04": None, "02": None}
    for phase, needle in want.items():
        r = close(phase)
        out = r.stdout
        if r.returncode != 0:
            problems.append(f"{phase}: rc={r.returncode} — {(out + r.stderr).strip()[-200:]}")
        elif needle and (f"copilot --model claude-haiku-5.5 {needle}" not in out or CLEAR in out):
            problems.append(f"{phase}: no restart line ({needle}) — {out.strip()[-200:]}")
        elif not needle and ("copilot --model" in out or CLEAR not in out):
            problems.append(f"{phase}: without a level change /clear is needed — {out.strip()[-200:]}")
    return done(ctx, problems)


def _gate_issues(ctx):
    """`improvement-gate.py issues`: the URLs of the header's `Forrás:` line; a wrong item → `exit 1`;
    without the line an empty output, `exit 0`; a non-existent list → `exit 2`."""
    root = ctx.workdir / "repo"
    cyc = root / "improvements" / "improvement-cycles"
    cyc.mkdir(parents=True)
    head = "# `list90` — x\n\n> **Állapot:** `Specifikáció alatt` (2026-10-13) — x\n> **Branch:** `improve-list90`\n"
    (cyc / "improve-list90.md").write_text(
        head + "> **Forrás:** https://github.com/o/r/issues/1, https://github.com/o/r/issues/22\n", encoding="utf-8")
    (cyc / "improve-list91.md").write_text(head + "> **Forrás:** https://github.com/o/r/pull/3\n", encoding="utf-8")
    (cyc / "improve-list92.md").write_text(head, encoding="utf-8")
    gate = ROOT / "improvements" / "scripts" / "improvement-gate.py"

    def run(arg):
        return ctx.run([sys.executable, str(gate), "--root", str(root), "issues", arg],
                       stdin_devnull=True, timeout=60)
    problems = []
    r = run("list90")
    if r.returncode != 0 or r.stdout.split() != ["https://github.com/o/r/issues/1", "https://github.com/o/r/issues/22"]:
        problems.append(f"good line: rc={r.returncode} — {r.stdout!r}")
    r = run("list91")
    if r.returncode != 1 or "BLOCKED" not in r.stdout:
        problems.append(f"wrong URL: rc={r.returncode} — {r.stdout!r}")
    r = run("list92")
    if r.returncode != 0 or r.stdout.strip():
        problems.append(f"without the line: rc={r.returncode} — {r.stdout!r}")
    r = run("list93")
    if r.returncode != 2:
        problems.append(f"non-existent list: rc={r.returncode}")
    return done(ctx, problems)


def _gate_next_number_branches(ctx):
    """`improvement-gate.py next-number` counts the unmerged rounds too: on the worktree only
    `list98`, on an `improve-list99` branch the list of `list99` → `100`; `--under 99` → `99.1`; the name of a
    remote `feature/improve-list120` branch (without a list) → `121`."""
    root = ctx.workdir / "repo"
    cyc = root / "improvements" / "improvement-cycles"
    cyc.mkdir(parents=True)
    gate = ROOT / "improvements" / "scripts" / "improvement-gate.py"
    head = "# `list{n}` — x\n\n> **Állapot:** `Specifikáció alatt` (2026-12-05) — x\n> **Branch:** `improve-list{n}`\n"
    git(root, "init", "-q", "-b", "main")
    (cyc / "improve-list98.md").write_text(head.format(n=98), encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    git(root, "switch", "-q", "-c", "work-99")
    (cyc / "improve-list99.md").write_text(head.format(n=99), encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "docs: improve-list99 — felvétel")
    git(root, "branch", "-q", "-m", "improve-list99")
    git(root, "switch", "-q", "main")

    def run(*args):
        return ctx.run([sys.executable, str(gate), "--root", str(root), "next-number", *args],
                       stdin_devnull=True, timeout=60)
    problems = []
    r = run()
    if r.returncode != 0 or r.stdout.strip() != "100":
        problems.append(f"list99 on a branch: rc={r.returncode} — {r.stdout!r} (expected 100)")
    r = run("--under", "99")
    if r.returncode != 0 or r.stdout.strip() != "99.1":
        problems.append(f"--under 99: rc={r.returncode} — {r.stdout!r} (expected 99.1)")
    git(root, "update-ref", "refs/remotes/origin/feature/improve-list120", "HEAD")
    r = run()
    if r.returncode != 0 or r.stdout.strip() != "121":
        problems.append(f"remote branch name: rc={r.returncode} — {r.stdout!r} (expected 121)")
    return done(ctx, problems)


def _gate_bilingual(ctx):
    """The bilingual gate and status table: an English-header list (`Status:`, `Source:`, English status and
    commit subjects) and a Hungarian list at once — `improvement-status.py --check`,
    `can-implement`, `can-merge` and `issues` read both; on the English list with an open
    question (`[ ]` `Q…` in the `Specification` section of `-tasks.md`, or `| open |` in the Questions
    section) `can-implement` blocks; the table shows the English status for the Hungarian list too."""
    import json as _json
    root = ctx.workdir / "repo"
    cyc = root / "improvements" / "improvement-cycles"
    cyc.mkdir(parents=True)
    scripts = root / "improvements" / "scripts"
    scripts.mkdir(parents=True)
    for name in ("improvement-gate.py", "improvement-status.py"):
        shutil.copy2(ROOT / "improvements" / "scripts" / name, scripts / name)
    gate, status = scripts / "improvement-gate.py", scripts / "improvement-status.py"
    git(root, "init", "-q", "-b", "main")
    (root / ".gitignore").write_text("/tests/results/\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")

    en_list = ("# `list90` — an English round\n\n> **Status:** `{st}` (2026-12-05) — x\n> **Branch:** `improve-list90`\n"
               "> **Source:** https://github.com/o/r/issues/7\n\n## 4. Questions\n\n| # | question | state | answer |\n"
               "|---|---|---|---|\n| `Q1` | which one? | {q} | — |\n\n## 6. Acceptance tests\n\n### 6.1 Testing\n\n"
               "```framework-test\ntype: auto\nskip_exemptions: []\n```\n\n## 7. Log\n\n- 2026-12-05 — intake\n")
    en_tasks = "# x\n\n## B. Specification\n\n- [{b}] `Q1` — which one\n\n## C. Execution\n\n- [{c}] `P1` — x\n"
    hu_list = ("# `list91` — magyar kör\n\n> **Állapot:** `{st}` (2026-12-05) — x\n> **Branch:** `improve-list91`\n"
               "> **Forrás:** https://github.com/o/r/issues/8\n\n## 4. Kérdések\n\n| # | kérdés | állapot | válasz |\n"
               "|---|---|---|---|\n| `Q1` | melyik? | lezárva | az `open` szó itt nem számít |\n\n## 7. Napló\n\n- 2026-12-05 — felvétel\n")
    hu_tasks = "# x\n\n## B. Specifikáció\n\n- [x] `Q1` — melyik\n\n## C. Végrehajtás\n\n- [{c}] `P1` — x\n"

    def write(st_en="In specification", q="closed", b="x", c=" ", st_hu="Specifikáció alatt", c_hu=" "):
        (cyc / "improve-list90.md").write_text(en_list.format(st=st_en, q=q), encoding="utf-8")
        (cyc / "improve-list90-tasks.md").write_text(en_tasks.format(b=b, c=c), encoding="utf-8")
        (cyc / "improve-list91.md").write_text(hu_list.format(st=st_hu), encoding="utf-8")
        (cyc / "improve-list91-tasks.md").write_text(hu_tasks.format(c=c_hu), encoding="utf-8")
        return ctx.run([sys.executable, str(status), "--root", str(root)], stdin_devnull=True, timeout=60)

    def commit(msg):
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", msg)

    def gate_run(*args):
        return ctx.run([sys.executable, str(gate), "--root", str(root), *args], stdin_devnull=True, timeout=60)
    problems = []
    write()
    commit("docs: improve-list90 — intake")
    write(st_en="Ready for implementation", st_hu="Végrehajtásra kész")
    commit("docs: improve-list90 — validated, Ready for implementation")
    commit_hu = "docs: improve-list91 — validálva, Végrehajtásra kész"
    git(root, "commit", "-q", "--allow-empty", "-m", commit_hu)
    r = ctx.run([sys.executable, str(status), "--root", str(root), "--check"], stdin_devnull=True, timeout=60)
    if r.returncode != 0:
        problems.append(f"status --check: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-300:]}")
    table = (root / "improvements" / "improvement-status.md").read_text(encoding="utf-8")
    if table.count("`Ready for implementation` (2026-12-05)") != 2 or "Végrehajtásra kész" in table \
            or "| round | title | status |" not in table:
        problems.append("the table: two `Ready for implementation` rows are needed (for the Hungarian list too), with English captions")
    for name in ("list90", "list91"):
        r = gate_run("can-implement", name)
        if r.returncode != 0:
            problems.append(f"can-implement {name}: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-300:]}")
    r = gate_run("issues", "list90")
    if r.returncode != 0 or r.stdout.split() != ["https://github.com/o/r/issues/7"]:
        problems.append(f"issues list90 (Source:): rc={r.returncode} — {r.stdout!r}")
    r = gate_run("issues", "list91")
    if r.returncode != 0 or r.stdout.split() != ["https://github.com/o/r/issues/8"]:
        problems.append(f"issues list91 (Forrás:): rc={r.returncode} — {r.stdout!r}")
    # an open question on the English list: the Specification section of `-tasks.md`, then the `open` cell of Questions
    for label, kw in (("Specification [ ] Q1", {"b": " "}), ("Questions | open |", {"q": "open"})):
        write(st_en="Ready for implementation", st_hu="Végrehajtásra kész", **kw)
        commit("docs: improve-list90 — validated, Ready for implementation")
        r = gate_run("can-implement", "list90")
        if r.returncode != 1 or "Q1" not in r.stdout:
            problems.append(f"open question ({label}): rc={r.returncode} (expected 1) — {r.stdout.strip()[-200:]}")
    # the traces of execution in English: `In implementation`, a tick, the Log's new line → can-implement lets it through
    write(st_en="Ready for implementation", st_hu="Végrehajtásra kész")
    commit("docs: improve-list90 — validated, Ready for implementation")
    write(st_en="In implementation", c="x", st_hu="Végrehajtásra kész")
    with open(cyc / "improve-list90.md", "a", encoding="utf-8") as fh:
        fh.write("- 2026-12-05 — P1 done\n")
    r = gate_run("can-implement", "list90")
    if r.returncode != 0:
        problems.append(f"In implementation + Log line: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-300:]}")
    # can-merge: `Implementation done`, the Execution section ticked, a green targeted run
    write(st_en="Implementation done", c="x", st_hu="Végrehajtás kész", c_hu="x")
    commit("docs: improve-list90 — Implementation done")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    base = git(root, "merge-base", "HEAD", "main").stdout.strip()
    for n in ("90", "91"):
        run = root / "tests" / "results" / f"20261205T10000{n[-1]}Z-targeted"
        run.mkdir(parents=True)
        (run / "summary.json").write_text(_json.dumps({
            "type": "targeted", "valid_for_closure": True, "exit_code": 0, "commit": head, "dirty": [],
            "layers": ["T0", "T1", "T1p"], "targeted": {"base": base, "head": head, "files": []},
            "plan": {"path": f"improvements/improvement-cycles/improve-list{n}.md", "type": "targeted"}}),
            encoding="utf-8")
    for name in ("list90", "list91"):
        r = gate_run("can-merge", name)
        if r.returncode != 0:
            problems.append(f"can-merge {name}: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-300:]}")
    return done(ctx, problems)


def _gate_doc_check(ctx):
    """E33 — `improvement-gate.py doc-check`: a decision without a row in section 9 → `exit 1` naming it (a range
    `L90-D1`–`L90-D2` and a bare `D2` count); `can-implement` stops the same way; `can-merge` stops when the page of an
    affected row did not change in the round's diff, a `not affected` row is skipped; a closed round is not
    measured; list38 itself is green."""
    root = ctx.workdir / "repo"
    cyc = root / "improvements" / "improvement-cycles"
    cyc.mkdir(parents=True)
    scripts = root / "improvements" / "scripts"
    scripts.mkdir(parents=True)
    for name in ("improvement-gate.py", "improvement-status.py"):
        shutil.copy2(ROOT / "improvements" / "scripts" / name, scripts / name)
    gate, status = scripts / "improvement-gate.py", scripts / "improvement-status.py"
    (root / "docs").mkdir()
    (root / "docs" / "a.md").write_text("# A\n", encoding="utf-8")
    (root / "docs" / "b.md").write_text("# B\n", encoding="utf-8")
    (root / ".gitignore").write_text("/tests/results/\n", encoding="utf-8")
    git(root, "init", "-q", "-b", "main")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    git(root, "checkout", "-q", "-b", "improve-list90")

    def write(st, rows):
        (cyc / "improve-list90.md").write_text(
            f"# `list90` — x\n\n> **Állapot:** `{st}` (2026-12-10) — x\n> **Branch:** `improve-list90`\n\n"
            "## 3. Döntések\n\n- **`L90-D1` — egy.** x\n- **`L90-D2` — kettő.** x\n- **`L90-D3` — három.** x\n\n"
            "## 4. Kérdések\n\nnincs\n\n## 7. Napló\n\n- 2026-12-10 — x\n\n## 9. Dokumentáció\n\n"
            "| Oldal | Szakasz | Változás | Döntés |\n|---|---|---|---|\n" + rows, encoding="utf-8")
        (cyc / "improve-list90-tasks.md").write_text("# x\n\n## C. Végrehajtás\n\n- [x] P1 — x\n", encoding="utf-8")
        ctx.run([sys.executable, str(status), "--root", str(root)], stdin_devnull=True, timeout=60)

    def run(*args):
        return ctx.run([sys.executable, str(gate), "--root", str(root), *args], stdin_devnull=True, timeout=60)
    problems = []
    two = "| `docs/a.md` | x | új bekezdés | `L90-D1`–`L90-D2` |\n"
    write("Specifikáció alatt", two)
    r = run("doc-check", "list90")
    if r.returncode != 1 or "L90-D3" not in r.stdout or "L90-D2" in r.stdout:
        problems.append(f"doc-check, D3 missing: rc={r.returncode} — {r.stdout.strip()[-200:]}")
    write("Specifikáció alatt", "| `docs/a.md` | x | új bekezdés | `L90-D1`, `D2` |\n")
    r = run("doc-check", "list90")
    if r.returncode != 1 or "L90-D3" not in r.stdout:
        problems.append(f"doc-check, bare D2: rc={r.returncode} — {r.stdout.strip()[-200:]}")
    write("Végrehajtásra kész", two)
    r = run("can-implement", "list90")
    if r.returncode != 1 or "L90-D3" not in r.stdout:
        problems.append(f"can-implement, D3 missing: rc={r.returncode} — {r.stdout.strip()[-200:]}")
    full = two + "| `docs/b.md` | x | **mért: nem érintett** | `L90-D3` |\n"
    write("Specifikáció alatt", full)
    r = run("doc-check", "list90")
    if r.returncode != 0:
        problems.append(f"doc-check, every row: rc={r.returncode} — {r.stdout.strip()[-200:]}")
    write("Végrehajtás kész", full)
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "docs: improve-list90 — Végrehajtás kész")
    r = run("can-merge", "list90")
    if r.returncode != 1 or "docs/a.md" not in r.stdout or "docs/b.md" in r.stdout:
        problems.append(f"can-merge, page unchanged: rc={r.returncode} — {r.stdout.strip()[-300:]}")
    (root / "docs" / "a.md").write_text("# A\n\nnew\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "feat: improve-list90 P1 — x")
    r = run("can-merge", "list90")
    if "docs/a.md" in r.stdout:
        problems.append(f"can-merge, page changed: still named — {r.stdout.strip()[-300:]}")
    write("Master merge kész", two)
    r = run("doc-check", "list90")
    if r.returncode != 0:
        problems.append(f"doc-check, a closed round: rc={r.returncode} — {r.stdout.strip()[-200:]}")
    r = ctx.run([sys.executable, str(ROOT / "improvements" / "scripts" / "improvement-gate.py"), "--root", str(ROOT),
                 "doc-check", "list38"], stdin_devnull=True, timeout=60)
    if r.returncode != 0:
        problems.append(f"doc-check list38: rc={r.returncode} — {r.stdout.strip()[-300:]}")
    return done(ctx, problems)


def _gate_can_merge_plan_type(ctx):
    """`improvement-gate.py can-merge` by the plan's type: a full-matrix `auto` run does not
    close a round (`exit 1`, "not a targeted run"); with `type: targeted` (and the old
    `type: auto`) a green targeted run whose base is the round's starting commit is enough; a
    targeted run with another base → `exit 1`; a later code change → `exit 1` again; with
    `type: e2e` the targeted run without the end-to-end layer → `exit 1`, with it → `exit 0`."""
    import json as _json
    root = ctx.workdir / "repo"
    cyc = root / "improvements" / "improvement-cycles"
    cyc.mkdir(parents=True)
    scripts = root / "improvements" / "scripts"
    scripts.mkdir(parents=True)
    for name in ("improvement-gate.py", "improvement-status.py"):
        shutil.copy2(ROOT / "improvements" / "scripts" / name, scripts / name)
    gate, status = scripts / "improvement-gate.py", scripts / "improvement-status.py"

    def write_list(kind):
        (cyc / "improve-list90.md").write_text(
            "# `list90` — x\n\n> **Állapot:** `Végrehajtás kész` (2026-10-19) — x\n> **Branch:** `improve-list90`\n\n"
            f"### 6.1 Tesztelés\n\n```framework-test\ntype: {kind}\nskip_exemptions: []\n```\n", encoding="utf-8")
        (cyc / "improve-list90-tasks.md").write_text("# x\n\n## C. Végrehajtás\n\n- [x] P1 — x\n", encoding="utf-8")
        ctx.run([sys.executable, str(status), "--root", str(root)], stdin_devnull=True, timeout=60)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", f"docs: improve-list90 — {kind}")

    def add_run(name, kind, base=None, layers=("T0", "T1", "T1p")):
        run = root / "tests" / "results" / name
        run.mkdir(parents=True)
        head = git(root, "rev-parse", "HEAD").stdout.strip()
        data = {"type": kind, "valid_for_closure": True, "exit_code": 0, "commit": head, "dirty": [],
                "layers": list(layers),
                "plan": {"path": "improvements/improvement-cycles/improve-list90.md", "type": kind}}
        if base is not None:
            data["targeted"] = {"base": base, "head": head, "files": []}
        (run / "summary.json").write_text(_json.dumps(data), encoding="utf-8")

    def can_merge():
        return ctx.run([sys.executable, str(gate), "--root", str(root), "can-merge", "list90"],
                       stdin_devnull=True, timeout=60)
    git(root, "init", "-q", "-b", "main")
    (root / ".gitignore").write_text("/tests/results/\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    git(root, "checkout", "-q", "-b", "improve-list90")
    problems = []
    base = git(root, "rev-parse", "main").stdout.strip()

    def expect(label, rc, word=None):
        r = can_merge()
        if r.returncode != rc or (word and word not in r.stdout):
            problems.append(f"{label}: rc={r.returncode} (expected {rc}{', ' + repr(word) if word else ''}) — "
                            f"{(r.stdout + r.stderr).strip()[-300:]}")
    write_list("targeted")
    add_run("20261019T100000Z-auto", "auto")
    expect("type: targeted + full auto run", 1, "not a targeted run")
    add_run("20261019T100500Z-targeted", "targeted", base="0" * 40)
    expect("type: targeted + targeted run with another base", 1, "starting commit")
    add_run("20261019T101000Z-targeted", "targeted", base=base)
    expect("type: targeted + targeted run", 0)
    (root / "code.py").write_text("x = 1\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "feat: a later change")
    expect("a later code change after the green run", 1, "code.py")
    write_list("auto")
    add_run("20261019T103000Z-targeted", "targeted", base=base)
    expect("type: auto (old name) + targeted run", 0)
    write_list("e2e")
    add_run("20261019T110000Z-targeted", "targeted", base=base)
    expect("type: e2e + targeted run without E2E", 1, "end-to-end")
    add_run("20261019T120000Z-e2e", "e2e", base=base, layers=("T0", "T1", "T1p", "E2E"))
    expect("type: e2e + targeted run with E2E", 0)
    return done(ctx, problems)

def _gate_release_issues(ctx):
    """`improvement-gate.py release-issues <tag>`: the `Forrás:` URLs of the rounds merged (`Master merge kész`)
    in the `<tag>..main` range, one `<URL>\t<list>` per line; a round merged before the tag, one without a source
    and an unmerged one are skipped; a wrong `Forrás:` item →
    `exit 1`; an unknown tag → `exit 2`."""
    root = ctx.workdir / "repo"
    cyc = root / "improvements" / "improvement-cycles"
    cyc.mkdir(parents=True)
    git(root, "init", "-q", "-b", "main")
    (root / "README.md").write_text("x\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")

    def head(n, status, source=None):
        return (f"# `list{n}` — x\n\n> **Állapot:** `{status}` (2026-10-14) — x\n> **Branch:** `improve-list{n}`\n"
                + (f"> **Forrás:** {source}\n" if source else ""))

    def merged_round(n, source=None):
        git(root, "switch", "-q", "-c", f"improve-list{n}")
        (cyc / f"improve-list{n}.md").write_text(head(n, "Végrehajtás kész", source), encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", f"docs: improve-list{n} — x")
        git(root, "switch", "-q", "main")
        git(root, "merge", "-q", "--no-ff", "-m", f"merge improve-list{n}", f"improve-list{n}")
        (cyc / f"improve-list{n}.md").write_text(head(n, "Master merge kész", source), encoding="utf-8")
        git(root, "commit", "-q", "-am", "chore: improvement-status")

    merged_round(90, "https://github.com/o/r/issues/1")
    git(root, "tag", "v1.0.0")
    merged_round(91, "https://github.com/o/r/issues/2, https://github.com/o/r/issues/3")
    merged_round(92)
    (cyc / "improve-list93.md").write_text(head(93, "Végrehajtás alatt", "https://github.com/o/r/issues/4"),
                                           encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "docs: improve-list93 — felvétel")
    gate = ROOT / "improvements" / "scripts" / "improvement-gate.py"

    def run(tag):
        return ctx.run([sys.executable, str(gate), "--root", str(root), "release-issues", tag],
                       stdin_devnull=True, timeout=60)
    problems = []
    r = run("v1.0.0")
    want = ["https://github.com/o/r/issues/2\timprove-list91", "https://github.com/o/r/issues/3\timprove-list91"]
    if r.returncode != 0 or r.stdout.splitlines() != want:
        problems.append(f"v1.0.0: rc={r.returncode} — {r.stdout!r}")
    r = run("v9.9.9")
    if r.returncode != 2:
        problems.append(f"unknown tag: rc={r.returncode}")
    merged_round(94, "https://github.com/o/r/pull/5")
    r = run("v1.0.0")
    if r.returncode != 1 or "BLOCKED" not in r.stdout:
        problems.append(f"wrong Forrás item: rc={r.returncode} — {r.stdout!r}")
    return done(ctx, problems)

# ── list-format-check — enumerations one under the other ─────────────────────

LF_TEXT = (
    "# Terv\n\n"
    "**Szint:** négy szint: (1) unit, (2) integráció, (3) e2e, (4) kézi.\n"   # 3: (1)…(4)
    "- **Szint:** négy szint:\n  1. unit\n  2. integráció\n"                # 4–6: a list, fine
    "Két út: (a) gyors, (b) alapos.\n"                                     # 7: (a)(b)
    "Lépések: 1) build 2) teszt\n"                                         # 8: 1)2)
    "```\n(1) kódban (2) nem számít\n```\n"                               # 9–11
    "hívd az `f(a)`-t és a `g(b)`-t; (a) önmagában\n"                      # 12: fine
    "lásd (a), (j); f(1) és f(2)\n"                                         # 13: fine
    "| eset | (a) x (b) y |\n|---|---|\n| másik | (a) x<br>(b) y |\n"      # 14: cell, 16: <br>
    "- javaslat: (a), mert gyorsabb, mint a (b)\n"                          # 17
    "- javaslat: (a), mert gyorsabb\n"                                      # 18: fine
)


def _lf_lines(r):
    return sorted(int(line.split(":")[1]) for line in (r.stdout or "").splitlines()
                  if line.startswith("t.md:"))


def _lf_series(ctx):
    """The three marker series, the code block, the `code`, the table cell and the `<br>`, the lone and the
    non-consecutive marker; the task in the output."""
    problems = []
    root = ctx.workdir / "lf"
    root.mkdir(parents=True, exist_ok=True)
    (root / "t.md").write_text(LF_TEXT, encoding="utf-8")
    r = script(ctx, "list-format-check.py", "t.md", cwd=root)
    expect(r, 1, "egymás alatti listává", problems=problems, label="matches")
    if _lf_lines(r) != [3, 7, 8, 14, 17]:
        problems.append(f"the flagged lines: {_lf_lines(r)} (expected [3, 7, 8, 14, 17])")
    r = script(ctx, "list-format-check.py", "t.md", "--lines", "t.md:4-6", "--lines", "t.md:9-13",
               cwd=root)
    expect(r, 0, problems=problems, label="--lines on the fine lines")
    r = script(ctx, "list-format-check.py", "t.md", "--lines", "t.md:17-18", cwd=root)
    expect(r, 1, problems=problems, label="--lines on the suggestion lines")
    if _lf_lines(r) != [17]:
        problems.append(f"--lines 17-18: {_lf_lines(r)} (expected [17])")
    return done(ctx, problems)


def _lf_errors(ctx):
    """`exit 2`: an unreadable file, a wrong range; a clean file `exit 0`."""
    problems = []
    root = ctx.workdir / "lf"
    root.mkdir(parents=True, exist_ok=True)
    (root / "ok.md").write_text("# Rendben\n\n- egy\n- kettő\n", encoding="utf-8")
    expect(script(ctx, "list-format-check.py", "ok.md", cwd=root), 0, problems=problems, label="clean")
    expect(script(ctx, "list-format-check.py", "nincs.md", cwd=root), 2, "nincs.md",
           problems=problems, label="unreadable")
    expect(script(ctx, "list-format-check.py", "ok.md", "--lines", "ok.md:5", cwd=root), 2,
           "--lines", problems=problems, label="wrong range")
    return done(ctx, problems)


def _pcm_list_format(ctx):
    """The phase-closing gate measures only the new lines: an earlier committed run-on line does not
    stop, a new one does (without a commit, with the task); after splitting it the commit passes."""
    problems = []
    root, c = _pcm_repo(ctx)
    spec = root / c / "spec.md"
    spec.write_text("# Spec\n\nRégi: (1) egy (2) kettő\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "régi sor")
    spec.write_text(spec.read_text(encoding="utf-8") + "\nÚj bekezdés, felsorolás nélkül.\n",
                    encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    if r.returncode != 0 or _subject(root) != "cycle-01: 02-spec":
        problems.append(f"old line: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    spec.write_text(spec.read_text(encoding="utf-8") + "\n**Szint:** (1) unit, (2) e2e.\n",
                    encoding="utf-8")
    (root / c / "spec-questions.md").write_text("# K\n\n- [ ] K01 — Melyik? · (a) x · (b) y\n",
                                               encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    expect(r, 1, f"{c}/spec.md:", f"{c}/spec-questions.md:3", "phase-commit.py --phase 02",
           problems=problems, label="new run-on line")
    if f"{c}/spec.md:3" in (r.stdout or ""):
        problems.append("the old (committed) line is flagged too")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append("a commit was made at the stop")
    text = spec.read_text(encoding="utf-8").replace("**Szint:** (1) unit, (2) e2e.",
                                                    "**Szint:**\n\n1. unit\n2. e2e")
    spec.write_text(text, encoding="utf-8")
    (root / c / "spec-questions.md").write_text("# K\n\n- [ ] K01 — Melyik?\n  - (a) x\n  - (b) y\n",
                                               encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    if r.returncode != 0 or _subject(root) != "cycle-01: 02-spec" \
            or git(root, "rev-parse", "HEAD").stdout.strip() == head:
        problems.append(f"after splitting: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    return done(ctx, problems)


# ── the machine guard of sending back (`NX4`) ─────────────────────────────────

NX_SPEC = ("# Cycle 01 — visszaküldött tételek\n\n"
           "- [{m}] N01 — forrás: 03b (teszt-terv), 2026-10-14 · célfázis: 02{note}\n"
           "  - **Mi hiányzik:**\n    - a `DoD-07`-hez nincs teszteset\n"
           "  <!-- nx: 03b→02 batch=1 -->\n")
NX_PLAN = ("# Cycle 01 — visszaküldött tételek\n\n"
           "- [ ] N01 — forrás: 04 (feladatlista), 2026-10-14 · célfázis: 03b\n"
           "  - **Mi hiányzik:**\n    - a `TS-02` futtatási sora\n"
           "  <!-- nx: 04→03b batch=1 -->\n")


def _nx_state(ctx):
    """A cycle after `03b` (hu, `tests/t0-data/after-03b-hu`) in a throwaway git repository: both
    gates of the plan are green."""
    root = ctx.workdir / "proj"
    shutil.copytree(ROOT / "tests" / "t0-data" / "after-03b-hu", root)
    git(root, "init", "-q", "-b", "feature/cycle-01-slugify")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 03b-test-plan")
    return root, "specs/cycle-01-slugify"


def _ag_tools_run(ctx, training, root, *args):
    tools = _ta_tools(ctx, training)
    return ctx.run([sys.executable, str(tools / "analyze-gate-check.py"), *args], cwd=root, stdin_devnull=True,
                   timeout=120)


def _ag_training_stamp(ctx):
    """E16 — the stamp of the training planning gate: after a `--plan-only` PASS the next call (the same or a
    narrower mode) on documents whose body did not change does not measure again (`exit 0`, the stamp line) —
    even after the phase rewrote the status line; one changed byte of the body → it measures again. In a
    production installation it always measures and writes no stamp."""
    problems = []
    root, c = _nx_state(ctx)
    stamp = root / c / "analyze" / "gate-stamp.json"
    reused = "a kapu nem mér újra"
    r = _ag_tools_run(ctx, False, root, c, "--plan-only")
    expect(r, 0, problems=problems, label="production: first run")
    r = _ag_tools_run(ctx, False, root, c, "--plan-only")
    if stamp.exists() or reused in r.stdout:
        problems.append("production: a stamp was written or used")
    r = _ag_tools_run(ctx, True, root, c, "--plan-only")
    expect(r, 0, problems=problems, label="training: first run")
    if not stamp.is_file():
        problems.append("training: no stamp after a PASS")
    plan = root / c / "plan.md"
    text = plan.read_text(encoding="utf-8")
    plan.write_text(re.sub(r"(?m)^\*\*Státusz:\*\*.*$", "**Státusz:** átírva", text, count=1), encoding="utf-8")
    for mode in ("--plan-only", "--plan-code-only"):
        r = _ag_tools_run(ctx, True, root, c, mode)
        if r.returncode != 0 or reused not in r.stdout:
            problems.append(f"training: {mode} on an unchanged body measured again (rc={r.returncode})")
    plan.write_text(plan.read_text(encoding="utf-8") + "\nx\n", encoding="utf-8")
    r = _ag_tools_run(ctx, True, root, c, "--plan-only")
    if reused in r.stdout:
        problems.append("training: a changed body was not measured again")
    return done(ctx, problems)


def _ag_training_demote(ctx):
    """E17 — the two-level training profile: in a planning call of a training installation a rule outside
    `TRAINING_BLOCKING` (FT1, an open assumption) is `Suggested` and does not block; the full-profile run
    (as the training `05` measures, here `--verbose`) blocks on it; a `TRAINING_BLOCKING` rule (R1) blocks in both;
    a production installation blocks on both, as before."""
    problems = []
    root, c = _nx_state(ctx)
    spec = root / c / "spec.md"
    base = spec.read_text(encoding="utf-8")
    spec.write_text(base + "\n## Feltevések (jóváhagyandó)\n\n- [ ] FT-01 — x\n", encoding="utf-8")
    r = _ag_tools_run(ctx, True, root, c, "--plan-only")
    expect(r, 0, problems=problems, label="training planning: FT1 demoted")
    if "## Suggested" not in r.stdout or "FT1" not in r.stdout:
        problems.append("training planning: the demoted FT1 is not listed under Suggested")
    for training, label in ((True, "training full profile"), (False, "production")):
        r = _ag_tools_run(ctx, training, root, c, "--plan-only", "--verbose")
        if r.returncode != 1 or "FT1" not in r.stdout:
            problems.append(f"{label}: FT1 does not block (rc={r.returncode})")
    spec.write_text(base + "\nLásd: file:///tmp/x.md\n", encoding="utf-8")
    for training, label in ((True, "training planning"), (False, "production")):
        r = _ag_tools_run(ctx, training, root, c, "--plan-only")
        if r.returncode != 1 or "R1" not in r.stdout:
            problems.append(f"{label}: R1 does not block (rc={r.returncode})")
    return done(ctx, problems)


def _ag_send_back(ctx):
    """`NX4`: an open item addressed to `02` stops in every plan mode, the command in the
    output; a closed item does not; with an open item addressed to `03b`
    `--plan-code-only` passes (the entry of `03b`), `--plan-only` stops."""
    problems = []
    root, c = _nx_state(ctx)
    r = script(ctx, "analyze-gate-check.py", c, "--plan-only", cwd=root)
    expect(r, 0, problems=problems, label="starting state")
    (root / c / "spec-input-from-next.md").write_text(NX_SPEC.format(m=" ", note=""), encoding="utf-8")
    for mode in ("--plan-code-only", "--plan-only"):
        r = script(ctx, "analyze-gate-check.py", c, mode, cwd=root)
        expect(r, 1, "NX4", "N01", "/as-write-spec cycle-01-slugify", problems=problems,
               label=f"open, target phase 02 ({mode})")
    (root / c / "spec-input-from-next.md").write_text(
        NX_SPEC.format(m="x", note=" → beépítve: spec.md"), encoding="utf-8")
    r = script(ctx, "analyze-gate-check.py", c, "--plan-only", cwd=root)
    expect(r, 0, problems=problems, label="closed item")
    (root / c / "plan-input-from-next.md").write_text(NX_PLAN, encoding="utf-8")
    r = script(ctx, "analyze-gate-check.py", c, "--plan-code-only", cwd=root)
    expect(r, 0, problems=problems, label="item for 03b, --plan-code-only")
    r = script(ctx, "analyze-gate-check.py", c, "--plan-only", cwd=root)
    expect(r, 1, "NX4", "/as-write-test-plan input: @specs/cycle-01-slugify", problems=problems,
           label="item for 03b, --plan-only")
    return done(ctx, problems)


def _nx_writer(ctx):
    """E5 / E7 — `input-from-next.py`: one `add` with two items is one batch (both items under the same
    machine line number); a new batch of the same pair while the previous one is open → `exit 1` with the
    target phase's command; after the close the second batch goes, the third `add` → `exit 1` with the way
    out (an assumption); a hand-written item → `check` `exit 1`, and the gate `NX6` (`Must fix`, the fix in
    the text); an invalid direction → `exit 2`; in a training installation every `add` → `exit 1`, and no
    file is written."""
    problems = []
    root, c = _nx_state(ctx)
    normal, training = _ta_tools(ctx, False), _ta_tools(ctx, True)
    items = ctx.workdir / "items.json"
    one = ctx.workdir / "one.json"
    items.write_text(json.dumps([
        {"missing": ["a `DoD-07`-hez nincs teszteset"], "refs": ["DoD-07"], "waits": "egy teszteset a spec-ben"},
        {"missing": ["a `TS-12` elvárt eredménye nem eldönthető"], "refs": ["TS-12"], "waits": "konkrét érték"},
    ]), encoding="utf-8")
    one.write_text(json.dumps([{"missing": "a `DoD-09` mérőszáma", "waits": "egy szám"}]), encoding="utf-8")
    spec_nx = root / c / "spec-input-from-next.md"

    def nx(tools, *a):
        return ctx.run([sys.executable, str(tools / "input-from-next.py"), *a], cwd=root, stdin_devnull=True,
                       timeout=60)

    def add(tools, src, tgt, path):
        return nx(tools, "add", "--cycle", c, "--from", src, "--to", tgt, "--items-file", str(path),
                  "--date", "2026-12-09")

    r = add(training, "03b", "02", items)
    expect(r, 1, "Gyakorló módban nincs visszaküldés", problems=problems, label="training add")
    if spec_nx.exists():
        problems.append("training add wrote the file")
    r = add(normal, "03b", "02", items)
    expect(r, 0, "N01, N02", "1. kötege", "/as-write-spec cycle-01-slugify", problems=problems, label="first batch")
    text = spec_nx.read_text(encoding="utf-8") if spec_nx.is_file() else ""
    if text.count("<!-- nx: 03b→02 batch=1 -->") != 2 or "célfázis: 02" not in text or "`DoD-07`" not in text:
        problems.append(f"first batch, the file: {text[:400]!r}")
    r = add(normal, "03b", "02", one)
    expect(r, 1, "még nyitott tétel van (N01, N02)", "/as-write-spec", problems=problems, label="previous batch open")
    for nid in ("N01", "N02"):
        r = nx(normal, "close", "--cycle", c, "--id", nid, "--note", "spec.md DoD")
        expect(r, 0, f"{nid} lezárva", problems=problems, label=f"close {nid}")
    r = add(normal, "03b", "02", one)
    expect(r, 0, "N03", "2. kötege", problems=problems, label="second batch")
    r = nx(normal, "close", "--cycle", c, "--id", "N03", "--note", "elvetve", "--rejected")
    expect(r, 0, "elvetve", problems=problems, label="close N03 rejected")
    r = add(normal, "03b", "02", one)
    expect(r, 1, "elérte a visszaküldési korlátot", "feltevés", "ne próbálkozz újra", problems=problems,
           label="third batch over the limit")
    if spec_nx.read_text(encoding="utf-8").count("<!-- nx:") != 3:
        problems.append("the refused batch changed the file")
    r = nx(normal, "status", "--cycle", c)
    expect(r, 0, "03b→02: 2/2 köteg; nyitott: —", problems=problems, label="status")
    r = add(normal, "02", "03a", one)
    expect(r, 2, "Érvénytelen irány", problems=problems, label="invalid direction")
    r = nx(normal, "check", "--cycle", c)
    expect(r, 0, "rendben", problems=problems, label="check clean")
    with spec_nx.open("a", encoding="utf-8") as fh:
        fh.write("\n- [ ] N04 — forrás: 03a (kód-terv), 2026-12-09 · célfázis: 02\n  - **Mi hiányzik:**\n    - x\n")
    r = nx(normal, "check", "--cycle", c)
    expect(r, 1, "kézzel írt visszaküldött tétel", "N04", problems=problems, label="check hand-written")
    r = _ag_tools_run(ctx, False, root, c, "--plan-only")
    expect(r, 1, "NX6", "N04", "input-from-next.py add", problems=problems, label="gate NX6")
    return done(ctx, problems)

def _nx_rule_texts(ctx):
    """E6 — the send-back texts, token-free: the normal `03a`, `03b`, `04` (hu, en) send back through
    `input-from-next.py add`, every item-writing sentence names the script; the training `03a`, `03b`, `04`
    have no send-back branch (no `input-from-next`, no `NX3`); the shared rule (hu, en) holds "everything at
    once", the threshold (an assumption) and the way out after the limit."""
    problems = []
    prompts = ROOT / "prompts"
    for lang in ("hu", "en"):
        for stem in ("03a-write-code-plan", "03b-write-test-plan", "04-write-tasks"):
            text = (prompts / f"skills-{lang}" / f"{stem}.md").read_text(encoding="utf-8")
            if "input-from-next.py add" not in text:
                problems.append(f"{lang}/{stem}: the script is not named")
            loose = re.findall(r"`(?:spec|plan)-input-from-next\.md` egy tételébe kerül(?! — az `input-from-next\.py add`)"
                               r"|into an item of `(?:spec|plan)-input-from-next\.md`(?! — written by `input-from-next\.py add`)",
                               text)
            if loose:
                problems.append(f"{lang}/{stem}: an item written without the script: {loose[0]!r}")
            train = (prompts / f"skills-{lang}" / "training" / f"{stem}.md").read_text(encoding="utf-8")
            for bad in ("input-from-next", "NX3", "NX5"):
                if bad in train:
                    problems.append(f"{lang}/training/{stem}: a send-back branch is left: `{bad}`")
        rule = (prompts / f"shared-{lang}" / "input-from-next.md").read_text(encoding="utf-8")
        needs = {"hu": ("Mindent egyszerre", "A küszöb", "feltevés", "nem próbálkozol újra",
                        "input-from-next.py add", "input-from-next.py close"),
                 "en": ("Everything at once", "The threshold", "assumption", "you do not retry",
                        "input-from-next.py add", "input-from-next.py close")}[lang]
        for need in needs:
            if need not in rule:
                problems.append(f"shared-{lang}/input-from-next.md: missing `{need}`")
    return done(ctx, problems)

def _03b_entry_gate_texts(ctx):
    """E11 — the `exit 1` branch of the entry gate of `03b` (normal and training, hu, en): the small gap is
    fixed in place (one approval in the normal skill, none in the training one), a substantive item is sent
    back through the script (normal) or decided as an assumption (training)."""
    problems = []
    needs = {("hu", False): ("**mind kis rés**", "**helyben javítod**", "**egy** jóváhagyásra", "**van köztük érdemi**",
                             "input-from-next.py add", "helyben javítva a `03b`-ben"),
             ("en", False): ("**all of them small gaps**", "**you fix them in place**", "on **one** approval",
                             "**a substantive one among them**", "input-from-next.py add", "fixed in place in `03b`"),
             ("hu", True): ("A **kis rést**", "helyben javítva a 03b-ben", "Az **érdemi** tételről", "feltevés:"),
             ("en", True): ("A **small gap**", "fixed in place in 03b", "On a **substantive** item", "assumption:")}
    for (lang, training), marks in needs.items():
        rel = f"skills-{lang}/" + ("training/" if training else "") + "03b-write-test-plan.md"
        text = (ROOT / "prompts" / rel).read_text(encoding="utf-8")
        m = re.search(r"^   - \*\*`1`\*\* →.*?(?=^   - \*\*`2`\*\*)", text, re.M | re.S)
        branch = m.group(0) if m else ""
        for mark in marks:
            if mark not in branch:
                problems.append(f"{rel}: the `exit 1` branch of the entry gate lacks `{mark}`")
        if training and "input-from-next" in branch:
            problems.append(f"{rel}: the training branch sends back")
    return done(ctx, problems)

# One check of the gate at a time directly, with the source's language table: the plan is built from the gate's own
# section names (`sec`/`fld`), so it is language-independent.
AG_PROBE = r"""
import importlib.util, json, sys
sys.path.insert(0, sys.argv[1])
spec = importlib.util.spec_from_file_location("agc", sys.argv[1] + "/analyze-gate-check.py")
agc = importlib.util.module_from_spec(spec); spec.loader.exec_module(agc)
from lang_keys import sec, fld
class F:
    def __init__(self): self.items = []
    def add(self, rule, phase, msg): self.items.append([rule, phase, msg])
    def suggest(self, *a): pass
    def note(self, *a): pass
cases = json.loads(sys.stdin.read())
out = []
for c in cases:
    text = c["plan"].format(**{k: sec(k) for k in c.get("secs", [])}, **{k: fld(k) for k in c.get("flds", [])})
    f = F()
    if c["check"] == "http":
        open("conv.md", "w", encoding="utf-8").write(c["conv"].format(https=fld("f_https_everywhere")))
        agc.check_http_everywhere("", text, "conv.md", f)
    elif c["check"] == "ev5":
        agc.check_target_environment(text, f)
    elif c["check"] == "bc1":
        import os
        open("conventions.md", "w", encoding="utf-8").write(c.get("conv", ""))
        for name, cfg in c.get("plugins", {}).items():
            os.makedirs(os.path.join(".alespec-plugins", "instance", name), exist_ok=True)
            open(os.path.join(".alespec-plugins", "instance", name, "config.json"), "w", encoding="utf-8").write(json.dumps(cfg))
        agc.check_build_consumers(text, "conventions.md", ".", f)
    elif c["check"] == "ti1":
        agc.check_test_ids(text, f)
    elif c["check"] == "bo1":
        import os, subprocess, tempfile
        repo = tempfile.mkdtemp(dir=".")
        subprocess.run(["git", "init", "-q", repo], check=True)
        if c.get("gitignore") is not None:
            open(os.path.join(repo, ".gitignore"), "w", encoding="utf-8").write(c["gitignore"])
        agc.check_build_output_ignored(text, repo, f)
    elif c["check"] == "tr":
        import os, pathlib
        for rel, body in c.get("files", {}).items():
            pth = pathlib.Path(rel)
            if body is None:
                pth.unlink(missing_ok=True)
                continue
            pth.parent.mkdir(parents=True, exist_ok=True)
            pth.write_text(body, encoding="utf-8")
        agc.check_test_reuse(text, pathlib.Path("."), f, pathlib.Path("conventions.md"))
        agc.check_spec_coverage_scenarios(text, f)
    elif c["check"] == "devtest_env":
        agc.check_dev_test_env(text, f)
    elif c["check"] == "s3_code":
        agc.check_reverse_coverage_ids(text, f)
    elif c["check"] == "p4":
        agc.check_plan_coverage(text, set(c["known"]), set(c["referenced"]), f)
    elif c["check"] == "deploy":
        open("conventions.md", "w", encoding="utf-8").write(c["conv"])
        for rel, body in c.get("files", {}).items():
            open(rel, "w", encoding="utf-8").write(body)
        agc.check_deploy_affected(text, "conventions.md", f)
        agc.check_dev_deploy_validation(text, "conventions.md", ".", f, code_only=c.get("code_only", False))
        if c.get("da23"):
            agc.check_deploy_trial_row(text, "conventions.md", f)
            agc.check_smoke_config(text, "conventions.md", ".", f)
    elif c["check"] == "ko1":
        agc.check_target_environment(text, f, code_only=True)
        if not c.get("code_only"):
            agc.check_no_running_env(text, f)
    elif c["check"] == "tls":
        open("conventions.md", "w", encoding="utf-8").write(c["conv"])
        agc.check_tls_connections(text, "conventions.md", f, plan_only=True)
    elif c["check"] == "tls_mark":
        open("conventions.md", "w", encoding="utf-8").write(c["conv"])
        sugg = []
        f.suggest = lambda rule, phase, msg: sugg.append([rule, phase, msg])
        agc.check_tls_connections(text, "conventions.md", f, plan_only=c.get("plan_only", False))
        f.items.extend([["s:" + r, p, m] for r, p, m in sugg])
    elif c["check"] == "ts5":
        agc.check_test_scenarios(c["spec"].format(dod=sec("definition_of_done")), text, f)
        agc.check_coverage_chain(c["spec"].format(dod=sec("definition_of_done")), text, "", set(), f, plan_only=True)
    elif c["check"] == "ph3":
        open("conventions.md", "w", encoding="utf-8").write(c["conv"])
        agc.check_dev_test_presence(text, "conventions.md", f)
        sugg = []
        f.suggest = lambda rule, phase, msg: sugg.append([rule, phase])
        agc.check_deployment_subsection(text, "conventions.md", f)
        f.items.extend([[r, p, ""] for r, p in sugg])
    out.append([[r, p] + ([m] if c.get("msg") else []) for r, p, m in f.items])
print(json.dumps(out))
"""


# ── easing the deploy and TLS (improve-list37): KO1 „nincs futó környezet”, HT2 empty cell, HT3 suggestion,
#    PH3 / EV12 only with `Ciklusvégi dev-teszt: igen` ─────────────────────────────────────────────────────────

L37_NO_ENV = "## {environment_coords}\n\nnincs futó környezet ebben a ciklusban\n\n"
L37_TLS = ("## {environment_coords}\n\n**Cél-környezet:** lokális\n\n### {plan_tls_connections}\n\n"
           "| Azonosító | Kliens | Cél (host:port) | Telepítéskori forrás |\n|---|---|---|---|\n"
           "| TLS-01 | app | api.local:8443 | |\n\nA cím: https://api.local:8443/v1\n")


def _l37_deploy_tls(ctx):
    table = "\n## {machine_run_table}\n\n" + DT_HEAD.replace("{", "{{").replace("}", "}}")
    secs = ["environment_coords", "machine_run_table", "plan_tls_connections"]
    ready = conventions(dev="ready").replace("**Deploy állapota:** `ready`\n", DT_READY)
    no_dt = ("## {environment_coords}\n\n**Cél-környezet:** lokális\n" + table
             + "| unit | gyors | — | `python3 -c pass` | — | junit | — | lokális | validate |\n")
    cases = [
        {"check": "ko1", "secs": secs, "code_only": True, "plan": L37_NO_ENV},
        {"check": "ko1", "secs": secs, "plan": L37_NO_ENV + table
         + "| unit | gyors | — | `python3 -c pass` | — | junit | — | lokális | validate |\n"},
        {"check": "ko1", "secs": secs, "plan": L37_NO_ENV + table
         + "| e2e | nehéz | — | `npx playwright test` | — | junit | — | remote (dev01) | validate |\n"},
        {"check": "ko1", "secs": secs, "code_only": True, "plan": "## {environment_coords}\n\nsemmi\n"},
        {"check": "tls", "secs": secs, "conv": conventions(https="igen"), "plan": L37_TLS},
        {"check": "ph3", "secs": secs, "conv": ready.replace("**Ciklusvégi dev-teszt:** igen", "**Ciklusvégi dev-teszt:** nem"),
         "plan": no_dt},
        {"check": "ph3", "secs": secs, "conv": ready, "plan": no_dt},
    ]
    r, out = _ag_probe(ctx, cases)
    problems = []
    if out is None:
        problems.append(f"the probe did not run: {(r.stdout + r.stderr)[-400:]}")
        return done(ctx, problems)
    rules = [[x[0] for x in o] for o in out]
    if rules[0]:
        problems.append(f"the `nincs futó környezet` line is not enough at the gate of 03a: {rules[0]}")
    if rules[1]:
        problems.append(f"the line + a local machine table fails: {rules[1]}")
    if "C6" not in rules[2]:
        problems.append(f"the line + a machine row running with an address is not Must fix (C6): {rules[2]}")
    if "EV1" not in rules[3]:
        problems.append(f"without the target environment and the line there is no EV1: {rules[3]}")
    if "HT2" in rules[4] or "HT3" in rules[4]:
        problems.append(f"the TLS table's empty cell / missing TS pair is Must fix (HT2 / HT3): {out[4]}")
    if rules[5]:
        problems.append(f"with `Ciklusvégi dev-teszt: nem` PH3 / EV12 signals: {rules[5]}")
    if "PH3" not in rules[6] or "EV12" not in rules[6]:
        problems.append(f"with `Ciklusvégi dev-teszt: igen` there is no PH3 + EV12: {rules[6]}")
    return done(ctx, problems)


# ── the marks (improve-list37 part four): TLS „nem tesztelhető”, „cikluson kívül” DoD, EV10 message,
#    the spec fixed in place by 03b with a fresh stamp ───────────────────────────────────────────────────────

L37_TLS_ROWS = ("## {environment_coords}\n\n**Cél-környezet:** lokális\n\n### {plan_tls_connections}\n\n"
                "| Azonosító | Kliens | Cél (host:port) | Helyben | Telepítéskori forrás |\n|---|---|---|---|---|\n"
                "| TLS-01 | app | api.local:8443 | {cell} | — |\n\nA cím: https://api.local:8443/v1\n")
L37_SPEC = ("# Spec\n\n## {dod}\n\n- [ ] **DoD-01** — a válasz 200\n"
            "- [ ] **DoD-02** — a CI zöld a fő ágon {mark}\n")


def _l37_marks(ctx):
    secs = ["environment_coords", "plan_tls_connections"]
    conv = conventions(https="igen")
    plan_ts = "# Terv\n\n## {plan_test_scenarios}\n\n### TS-01 — a válasz (DoD-01)\n\n**Mit tesztelünk:** a végpont kétszázat ad vissza a kérésre\n"
    cases = [
        {"check": "tls_mark", "secs": secs, "conv": conv, "plan_only": True, "msg": True,
         "plan": L37_TLS_ROWS.replace("{cell}", "— (nem tesztelhető: a platform saját komponense)")},
        {"check": "tls_mark", "secs": secs, "conv": conv, "plan_only": True, "msg": True,
         "plan": L37_TLS_ROWS.replace("{cell}", "— (nem tesztelhető: )")},
        {"check": "tls_mark", "secs": secs, "conv": conv, "msg": True, "plan": L37_TLS_ROWS.replace("{cell}", "—")},
        {"check": "tls_mark", "secs": secs, "conv": conv, "msg": True,
         "plan": L37_TLS_ROWS.replace("{cell}", "— (nem tesztelhető: a platform saját komponense)")},
        {"check": "ts5", "msg": True, "secs": ["plan_test_scenarios"],
         "spec": L37_SPEC.replace("{mark}", "[cikluson kívül: CI]"), "plan": plan_ts},
        {"check": "ts5", "msg": True, "secs": ["plan_test_scenarios"], "spec": L37_SPEC.replace("{mark}", ""), "plan": plan_ts},
    ]
    r, out = _ag_probe(ctx, cases)
    problems = []
    if out is None:
        return done(ctx, [f"the probe did not run: {(r.stdout + r.stderr)[-400:]}"])
    rules = [[x[0] for x in o] for o in out]
    if any(x in ("HT2", "HT3", "s:HT3") for x in rules[0]):
        problems.append(f"the marked TLS row gets a pair suggestion / error: {out[0]}")
    if "HT2" not in rules[1]:
        problems.append(f"the mark without a reason is not Must fix (HT2): {out[1]}")
    if "s:HT3" not in rules[2]:
        problems.append(f"the `--plan-code-only` mode does not suggest for the unmarked `—` cell: {out[2]}")
    if rules[3]:
        problems.append(f"the marked row signals in the `--plan-code-only` mode: {out[3]}")
    dod2 = lambda o: [x for x in o if x[0] in ("TS5", "C1", "C3") and "DoD-02" in x[2]]
    if dod2(out[4]):
        problems.append(f"the „cikluson kívül” point asks for a scenario / coverage: {dod2(out[4])}")
    if not any(x[0] == "TS5" for x in dod2(out[5])):
        problems.append(f"the unmarked DoD-02 passed without TS5: {out[5]}")
    # EV10: the message names the manual, local CLI exception
    keys = json.loads((SCRIPTS.parent / "lang" / "status-keys.json").read_text(encoding="utf-8"))
    ev10 = [v for grp in keys.values() for g in grp.values() if isinstance(g, dict) for k, v in g.items() if k == "ag_ev10"]
    if len(ev10) != 2 or not all("[local]" in v and "CHECK" in v for v in ev10):
        problems.append("the message of `ag_ev10` does not name the manual, local CLI `[local]` exception")
    # dod-check: the marked point is a „cikluson kívül” line, does not fail even without evidence
    c = "specs/cycle-01-x"
    spec = ("# Spec\n\n## Definition of done\n\n- [ ] **DoD-01** — a\n      · _bizonyíték:_ `manual: kézi ellenőrzés`\n"
            "- [ ] **DoD-02** — b [cikluson kívül: CI]\n")
    rd = f"{c}/test-report/validate/round-01"
    root = project(ctx, conventions(), files={f"{c}/spec.md": spec, f"{rd}/results.json": "{}"})
    r = script(ctx, "dod-check.py", c, "--round-dir", rd, cwd=root)
    line = next((ln for ln in ((r.stdout or "") + (r.stderr or "")).splitlines() if "DoD-02" in ln), "")
    if "cikluson kívül" not in line:
        problems.append(f"dod-check does not print the „cikluson kívül” line: {line!r}")
    return done(ctx, problems)


# ── the machine gate's training profile: only the kept rules; in a normal install nothing changes ─────────

TRAINING_PROBE = r"""
import importlib.util, json, sys
sys.path.insert(0, sys.argv[1])
spec = importlib.util.spec_from_file_location("agc", sys.argv[1] + "/analyze-gate-check.py")
agc = importlib.util.module_from_spec(spec); spec.loader.exec_module(agc)
from lang_keys import sec
plan = ("# Terv\n\n## " + sec("spec_coverage") + "\n\n| Spec | Terv |\n|---|---|\n\nGyakorló módban nincs használva.\n\n"
        "## " + sec("machine_run_table") + "\n\nsor\n")
out = []
for training in (False, True):
    f = agc.Findings()
    f.add("TS2", "03", "x"); f.add("C1", "03", "x"); f.add("P1", "03", "x"); f.add("PH1", "03", "x")
    f.add("S1", "03", "hiányzik a `" + sec("spec_coverage") + "` tábla")
    f.add("S1", "03", "hiányzik a `" + sec("machine_run_table") + "` tábla")
    f.suggest("HT3", "03", "x")
    agc.apply_training_profile(f, "", plan, "", training=training)
    out.append([[c for c, _p, _m in f.items], [c for c, _p, _m in f.suggestions]])
print(json.dumps(out))
"""


def _l37_training_profile(ctx):
    r = ctx.run([sys.executable, "-c", TRAINING_PROBE, str(SCRIPTS)], cwd=ctx.workdir, timeout=60)
    problems = []
    try:
        out = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return done(ctx, [f"the probe did not run: {(r.stdout + r.stderr)[-400:]}"])
    normal, training = out
    if normal != [["TS2", "C1", "P1", "PH1", "S1", "S1"], ["HT3"]]:
        problems.append(f"in a normal install the profile filtered something out: {normal}")
    if training != [["P1", "PH1", "S1"], []]:
        problems.append(f"in training mode not only the kept rules remained (P1, PH1, the unmarked S1): {training}")
    if "gyakorló mód" not in r.stdout and "training mode" not in r.stdout:
        problems.append("the line of the skipped items was not printed")
    return done(ctx, problems)


# The training sample cycle (`tests/t0-data/training-hu`: the cycle after `03b`, the skipped sections — reverse and
# spec coverage, regression impact — marked „Gyakorló módban nincs használva.”): in a training install
# (`training_mode: true` next to the scripts) the gate and the readers of 2.9 go through without getting stuck; in a normal install the
# plan's gate fails. `validate-gate-check` (it needs `tasks.md`) and `manual-test-gate-check` (the manual
# test plan is not part of the training process) are not readers of this state.

TRAINING_READERS = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import doc_parsers as d
p = open(sys.argv[2] + "/plan.md", encoding="utf-8").read()
s = open(sys.argv[2] + "/spec.md", encoding="utf-8").read()
print(json.dumps({"ts": len(d.ts_scenarios(p)), "blocks": len(d.parse_ts_blocks(p)), "dod": len(d.dod_rows(s)),
                  "ti": len(d.plan_ti_refs(p)), "tls": len(d.tls_connections(p)),
                  "unused": sorted(d.training_unused_sections(p))}))
"""


def _l37_training_cycle(ctx):
    problems = []
    inst = ctx.workdir / "inst" / ".claude"
    shutil.copytree(SCRIPTS, inst / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    (inst / "lang").mkdir(parents=True)
    shutil.copy(SCRIPTS.parent / "lang" / "status-keys.json", inst / "lang" / "status-keys.json")
    (inst / "alespec-install.json").write_text('{"platform": "claude", "training_mode": true}', encoding="utf-8")
    tscripts = inst / "scripts"
    root = ctx.workdir / "proj"
    shutil.copytree(ROOT / "tests" / "t0-data" / "training-hu", root)
    (root / "docs").mkdir(exist_ok=True)
    (root / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    git(root, "init", "-q", "-b", "feature/cycle-01-slugify")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 03b-test-plan")
    c = "specs/cycle-01-slugify"
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    def run(name, *args):
        return ctx.run([sys.executable, str(tscripts / name), *args], cwd=root, env=env, stdin_devnull=True, timeout=300)
    for mode in ("--plan-code-only", "--plan-only"):
        r = run("analyze-gate-check.py", c, mode)
        expect(r, 0, problems=problems, label=f"training gate {mode}")
    r = run("analyze-gate-check.py", c, "--plan-only")
    if "a kapu nem mér újra" not in (r.stdout or ""):
        problems.append("the training gate remeasured the unchanged documents (no stamp line)")
    (root / c / "analyze" / "gate-stamp.json").unlink(missing_ok=True)
    r = run("analyze-gate-check.py", c, "--plan-only")
    if "gyakorló mód:" not in (r.stdout or ""):
        problems.append("the training gate did not print the line of the skipped items")
    r = script(ctx, "analyze-gate-check.py", c, "--plan-only", cwd=root)
    expect(r, 1, "C1", problems=problems, label="the same fails in a normal install")
    r = run("run-tests.py", f"{c}/plan.md", "--round-dir", f"{c}/test-report/implement/round-01",
            "--type", "gyors", "--phase", "implement")
    expect(r, 0, "VERDICT: PASS", problems=problems, label="run-tests (the machine table stayed)")
    for name, args in (("test-substance-check.py", (c, "--repo-root", ".")), ("drift-check.py", (c,)),
                       ("cycle-status.py", (c,)),
                       ("ds22-gate-check.py", ("docs", "--spec-file", f"{c}/spec.md", "--plan-file", f"{c}/plan.md"))):
        r = run(name, *args)
        expect(r, 0, problems=problems, label=name)
        if "Traceback" in (r.stdout or "") + (r.stderr or ""):
            problems.append(f"{name}: an exception on the marked sections")
    r = ctx.run([sys.executable, "-c", TRAINING_READERS, str(tscripts), str(root / c)], cwd=root, timeout=60)
    try:
        got = json.loads(r.stdout)
    except ValueError:
        return done(ctx, problems + [f"the shared reader got stuck: {(r.stdout + r.stderr)[-300:]}"])
    if got["ts"] < 1 or got["blocks"] < 1 or got["dod"] < 1:
        problems.append(f"reading the kept sections is empty: {got}")
    if len(got["unused"]) != 3:
        problems.append(f"recognizing the marked sections: {got['unused']}")
    return done(ctx, problems)


def _ag_probe(ctx, cases):
    r = ctx.run([sys.executable, "-c", AG_PROBE, str(SCRIPTS)], cwd=ctx.workdir,
                input=json.dumps(cases), timeout=60)
    try:
        return r, json.loads(r.stdout)
    except ValueError:
        return r, None


# ── DA1 from the condition table, DA4 — the dev deploy in the validation ─────

DA_SECS = ["environment_coords", "plan_deployment", "machine_run_table"]
DA_FLDS = ["f_deploy_affected", "f_deploy_trial", "f_dev_deploy_validate", "f_dev_config"]
DA_KF = ("\n## Konfiguráció\n\n| Paraméter | Honnan jön (default / fájl / env) | Lokális futás | Unit/integrációs teszt "
         "| Konténer / compose | Dev deploy | Ha hiányzik | Hatás | Igazoló teszt |\n|---|---|---|---|---|---|---|---|---|\n"
         "| `payment.timeout` | env `PAYMENT_TIMEOUT` | 5s | 5s | 5s | — | 5s | időkorlát | `test_timeout` |\n")
DA_TABLE = ("\n## {machine_run_table}\n\n" + DT_HEAD.replace("{", "{{").replace("}", "}}")
            + "| unit | gyors | — | `python3 -c pass` | — | junit | — | lokális | validate |\n")
DA_DEVTEST = "| e2e-dev | nehéz | — | `python3 -c pass` | — | junit | — | remote (dev01) | dev-test |\n"


def _da_plan(affected="igen — új környezeti változó (`PAYMENT_TIMEOUT`)", dev=None, devconf=None, paths="`src/app.py`",
             devtest=True, trial="igen — kipróbáljuk"):
    head = "## {environment_coords}\n\n### {plan_deployment}\n\n**{f_deploy_affected}:** " + affected + "\n"
    if trial is not None:
        head += "**{f_deploy_trial}:** " + trial + "\n"
    if dev is not None:
        head += "**{f_dev_deploy_validate}:** " + dev + "\n"
    if devconf is not None:
        head += "**{f_dev_config}:** " + devconf + "\n"
    return (head + "\n### [P-01] A fizetés időkorlátja\n\n- " + paths + "\n" + DA_KF + DA_TABLE
            + (DA_DEVTEST if devtest else ""))


def _da_conv(rows="| `files` | `deploy/**` | a telepítő készlet |\n| `config` | `deploy-source` | x |\n",
             devval="`yes`", route="`all`", pr="no", ready=True):
    conv = conventions(pr=pr, devval=devval, route=route, dev="ready" if ready else "needed")
    if ready:
        conv = conv.replace("**Deploy állapota:** `ready`\n", DT_READY)
    conv = conv.replace(COND_FILES_ROW + "| `config` | `deploy-source` | telepítéskor beadott paraméter |\n", rows)
    return conv


def _da_case(conv, plan, code_only=False, msg=False, files=None, da23=False):
    return {"check": "deploy", "conv": conv, "secs": DA_SECS, "flds": DA_FLDS, "plan": plan,
            "code_only": code_only, "msg": msg, "files": files or {}, "da23": da23}


def _ag_deploy_conditions_files(ctx):
    """`DA1` from the `files` rows of the condition table: with a planned file on the `deploy/**` pattern
    `Telepítést érint: nem` is `Must fix`, the finding names the pattern and the table (the same signal as from the
    earlier `Telepítési fájlok` field); without a `files` row (only `config`) there is no finding."""
    no = "nem — csak kód"
    conv_files = _da_conv(devval="`no — kézzel`", route="—")
    conv_nofiles = _da_conv(rows="| `config` | `deploy-source` | x |\n", devval="`no — kézzel`", route="—")
    plan_deploy = _da_plan(affected=no, paths="`deploy/values.yaml`")
    cases = [_da_case(conv_files, plan_deploy, msg=True),
             _da_case(conv_nofiles, plan_deploy)]
    r, got = _ag_probe(ctx, cases)
    problems = []
    if r.returncode != 0 or got is None:
        problems.append(f"rc={r.returncode} — {(r.stderr or '').strip()[-300:]}")
        return done(ctx, problems)
    da1 = [[x for x in g if x[0] == "DA1"] for g in got]
    if len(da1[0]) != 1 or "deploy/values.yaml" not in da1[0][0][2] or "Telepítést érintő változások" not in da1[0][0][2]:
        problems.append(f"files signal: {da1[0]}")
    if da1[1]:
        problems.append(f"without a files row there may be no finding: {da1[1]}")
    return done(ctx, problems)


def _ag_deploy_conditions_config_deploy_source(ctx):
    """`config: deploy-source` (the template's base row, the earlier behavior): the `Dev deploy` cell of KF1
    names a source given at install time → `DA1` for `nem`, the finding names the condition; without the row
    (only `files`) the same plan does not signal."""
    no = "nem — csak kód"
    kf_src = DA_KF.replace("| — | 5s | időkorlát", "| `values.yaml` env | 5s | időkorlát")
    plan = _da_plan(affected=no).replace(DA_KF, kf_src)
    src = _da_conv(rows="| `config` | `deploy-source` | x |\n", devval="`no — kézzel`", route="—")
    files_only = _da_conv(rows="| `files` | `deploy/**` | x |\n", devval="`no — kézzel`", route="—")
    r, got = _ag_probe(ctx, [_da_case(src, plan, msg=True), _da_case(files_only, plan)])
    problems = []
    if r.returncode != 0 or got is None:
        return done(ctx, [f"rc={r.returncode} — {(r.stderr or '').strip()[-300:]}"])
    da1 = [[x for x in g if x[0] == "DA1"] for g in got]
    if len(da1[0]) != 1 or "config: deploy-source" not in da1[0][0][2]:
        problems.append(f"deploy-source signal: {da1[0]}")
    if da1[1]:
        problems.append(f"without a deploy-source row there may be no finding: {da1[1]}")
    return done(ctx, problems)


def _ag_deploy_conditions_config_env(ctx):
    """`config: env`: the `Honnan jön` cell of KF1 names an environment variable → `DA1` for `nem`;
    without an `env` row (only `deploy-source`, the cell is not an install-time source) no signal;
    `config: any` signals for any KF1 row."""
    no = "nem — csak kód"
    env = _da_conv(rows="| `config` | `env` | x |\n", devval="`no — kézzel`", route="—")
    src = _da_conv(rows="| `config` | `deploy-source` | x |\n", devval="`no — kézzel`", route="—")
    any_ = _da_conv(rows="| `config` | `any` | x |\n", devval="`no — kézzel`", route="—")
    plan = _da_plan(affected=no)
    r, got = _ag_probe(ctx, [_da_case(env, plan, msg=True), _da_case(src, plan), _da_case(any_, plan, msg=True)])
    problems = []
    if r.returncode != 0 or got is None:
        return done(ctx, [f"rc={r.returncode} — {(r.stderr or '').strip()[-300:]}"])
    da1 = [[x for x in g if x[0] == "DA1"] for g in got]
    if len(da1[0]) != 1 or "config: env" not in da1[0][0][2]:
        problems.append(f"env: {da1[0]}")
    if da1[1]:
        problems.append(f"deploy-source, env cell: {da1[1]}")
    if len(da1[2]) != 1 or "config: any" not in da1[2][0][2]:
        problems.append(f"any: {da1[2]}")
    return done(ctx, problems)


def _da4(got):
    return sorted([x[0], x[1]] for x in got if x[0] == "DA4")


def _ag_da4_missing_field(ctx):
    """`DA4`: with `yes` + `all` + `ready` deploy + `Telepítést érint: igen` the plan's field is
    missing → `DA4` for `03`; `nem` too; `igen` without a reason too; the full plan is green."""
    conv = _da_conv(rows="| `config` | `env` | x |\n")
    ok_conf = "`deploy/values-dev.yaml` — `payment.timeout`"
    cases = [_da_case(conv, _da_plan(devconf=ok_conf)),
             _da_case(conv, _da_plan(dev="nem — nem kell", devconf=ok_conf)),
             _da_case(conv, _da_plan(dev="igen", devconf=ok_conf)),
             _da_case(conv, _da_plan(dev="igen — `config: env` (`PAYMENT_TIMEOUT`)", devconf=ok_conf))]
    r, got = _ag_probe(ctx, cases)
    want = [[["DA4", "03"]], [["DA4", "03"]], [["DA4", "03"]], []]
    if r.returncode != 0 or got is None or [_da4(g) for g in got] != want:
        return done(ctx, [f"DA4 field: rc={r.returncode} {got and [_da4(g) for g in got]} (expected {want}) — "
                          f"{(r.stderr or '').strip()[-300:]}"])
    return done(ctx, [])


def _ag_da4_no_dev_test_row(ctx):
    """`DA4` in the test half: without a row of the `dev-test` phase `03b`; in the code half's (`code_only`) mode
    it does not measure; the inherited `dev-test` row of the project table is enough too."""
    conv = _da_conv(rows="| `config` | `env` | x |\n")
    plan = _da_plan(dev="igen — `config: env`", devconf="`deploy/values-dev.yaml` — `payment.timeout`", devtest=False)
    inherited = conv.replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD
                             + DA_DEVTEST + "\n")
    r, got = _ag_probe(ctx, [_da_case(conv, plan), _da_case(conv, plan, code_only=True), _da_case(inherited, plan)])
    want = [[["DA4", "03b"]], [], []]
    if r.returncode != 0 or got is None or [_da4(g) for g in got] != want:
        return done(ctx, [f"DA4 dev-test: rc={r.returncode} {got and [_da4(g) for g in got]} (expected {want}) — "
                          f"{(r.stderr or '').strip()[-300:]}"])
    return done(ctx, [])


def _ag_da4_dev_config_coverage(ctx):
    """`DA4` on the `Dev-konfiguráció` field: missing → `03`; the parameter of the triggering KF1 row is not on the
    list → `03`; the place is a repo file, and the key is not in it → `03`; in the file `PAYMENT_TIMEOUT`
    in env form → green; a ConfigMap name (not a file) → only the list counts."""
    conv = _da_conv(rows="| `config` | `env` | x |\n")
    dev = "igen — `config: env`"
    cases = [_da_case(conv, _da_plan(dev=dev)),
             _da_case(conv, _da_plan(dev=dev, devconf="`deploy/values-dev.yaml` — `other.key`")),
             _da_case(conv, _da_plan(dev=dev, devconf="`values-dev.yaml` — `payment.timeout`"),
                      files={"values-dev.yaml": "other: 1\n"}),
             _da_case(conv, _da_plan(dev=dev, devconf="`values-dev.yaml` — `payment.timeout`"),
                      files={"values-dev.yaml": "env:\n  PAYMENT_TIMEOUT: 5s\n"}),
             _da_case(conv, _da_plan(dev=dev, devconf="`payment-config` (ConfigMap) — `payment.timeout`"))]
    r, got = _ag_probe(ctx, cases)
    want = [[["DA4", "03"]], [["DA4", "03"]], [["DA4", "03"]], [], []]
    if r.returncode != 0 or got is None or [_da4(g) for g in got] != want:
        return done(ctx, [f"DA4 Dev-konfiguráció: rc={r.returncode} {got and [_da4(g) for g in got]} (expected {want}) — "
                          f"{(r.stderr or '').strip()[-300:]}"])
    return done(ctx, [])


def _ag_da4_route_no_pr(ctx):
    """`DA4` and the route: `PR submission: yes` + `no-pr` → does not apply; `yes` + `all` → applies;
    `PR submission: no` + `no-pr` → applies; the project's `no — <reason>` → does not apply."""
    plan = _da_plan(devconf="`deploy/values-dev.yaml` — `payment.timeout`")
    rows = "| `config` | `env` | x |\n"
    cases = [_da_case(_da_conv(rows=rows, route="`no-pr`", pr="yes"), plan),
             _da_case(_da_conv(rows=rows, route="`all`", pr="yes"), plan),
             _da_case(_da_conv(rows=rows, route="`no-pr`", pr="no"), plan),
             _da_case(_da_conv(rows=rows, devval="`no — kézzel teszteljük`", route="—"), plan)]
    r, got = _ag_probe(ctx, cases)
    want = [[], [["DA4", "03"]], [["DA4", "03"]], []]
    if r.returncode != 0 or got is None or [_da4(g) for g in got] != want:
        return done(ctx, [f"DA4 route: rc={r.returncode} {got and [_da4(g) for g in got]} (expected {want}) — "
                          f"{(r.stderr or '').strip()[-300:]}"])
    return done(ctx, [])


def _ag_da4_deploy_not_ready(ctx):
    """`DA4` does not apply with a non-`ready` deploy (the validation states the skip)."""
    conv = _da_conv(rows="| `config` | `env` | x |\n", ready=False)
    r, got = _ag_probe(ctx, [_da_case(conv, _da_plan())])
    if r.returncode != 0 or got is None or _da4(got[0]):
        return done(ctx, [f"DA4 not ready: rc={r.returncode} {got} — {(r.stderr or '').strip()[-300:]}"])
    return done(ctx, [])


# ── R1 / MG8 — the path of a file outside the project ───────────────────────

def _rp1_outside_cases(base, root):
    """The document of the four points: (cycle, text, whether a finding is expected, the word expected in the output)."""
    sib = base / "sib"
    rel_doc = "[a](../../docs/a.md)"
    return [
        ("cycle-01-a",
         f"# Spec\n\nA konfig: {sib}/x.conf, és `{sib}/y.conf`; a másik gépen "
         "`/home/dev/repositories/acme/config-repo/nginx.conf`.\n\n"
         f"```bash\ngit -C {sib} diff\n```\n", False, None),
        ("cycle-02-b",
         "# Spec\n\nA konfig: `../../sib/x.conf`.\n\n```bash\ngit -C ../../sib diff\n```\n",
         True, str(sib)),
        ("cycle-03-c", f"# Spec\n\nA kód: `{root}/src/app.ts`.\n", True, None),
        ("cycle-04-d", f"# Spec\n\nLásd: {rel_doc}.\n", False, None),
    ]


def _rp1_outside_tree(ctx):
    base = ctx.workdir / "w"
    root = base / "y" / "repo"
    (base / "sib").mkdir(parents=True)
    (base / "sib" / "x.conf").write_text("x\n", encoding="utf-8")
    (root / "src").mkdir(parents=True)
    (root / "src" / "app.ts").write_text("x\n", encoding="utf-8")
    (root / "docs").mkdir()
    (root / "docs" / "a.md").write_text("# a\n", encoding="utf-8")
    return base, root


def _ag_r1_outside_repo(ctx):
    """`R1`: an absolute path outside the repo is not an error; a `../` pointing out of the repo root
    (in backticks, in a code block) is an error, with the absolute form resolved from the root; the absolute form of the
    repo root stays an error; a file-relative document link resolving inside the repo is not `R1`."""
    base, root = _rp1_outside_tree(ctx)
    problems = []
    for cycle, text, bad, needle in _rp1_outside_cases(base, root):
        (root / "specs" / cycle).mkdir(parents=True)
        (root / "specs" / cycle / "spec.md").write_text(text, encoding="utf-8")
        r = script(ctx, "analyze-gate-check.py", f"specs/{cycle}", "--paths-only", cwd=root)
        out = (r.stdout or "") + (r.stderr or "")
        has = "[R1]" in out
        if has != bad or (bad and r.returncode != 1) or (not bad and r.returncode != 0):
            problems.append(f"{cycle}: rc={r.returncode}, R1={has} (expected {bad}) — {out.strip()[-300:]}")
        elif needle and needle not in out:
            problems.append(f"{cycle}: the resolved absolute form ({needle}) is not in the output — {out.strip()[-300:]}")
    return done(ctx, problems)


def _mtg_mg8_outside_repo(ctx):
    """`MG8`: the same four points in `manual-test-plan.md` as with `R1`."""
    base, root = _rp1_outside_tree(ctx)
    problems = []
    head = "# Manuális tesztterv\n\n**Státusz:** Tervezett\n\n"
    for cycle, text, bad, needle in _rp1_outside_cases(base, root):
        (root / "specs" / cycle).mkdir(parents=True)
        (root / "specs" / cycle / "manual-test-plan.md").write_text(head + text.split("\n", 2)[2],
                                                                     encoding="utf-8")
        r = script(ctx, "manual-test-gate-check.py", f"specs/{cycle}", cwd=root)
        out = (r.stdout or "") + (r.stderr or "")
        has = "[MG8]" in out
        if has != bad:
            problems.append(f"{cycle}: MG8={has} (expected {bad}) — {out.strip()[-300:]}")
        elif needle and needle not in out:
            problems.append(f"{cycle}: the resolved absolute form ({needle}) is not in the output — {out.strip()[-300:]}")
    return done(ctx, problems)


def _mtg_mg11_ts_refs(ctx):
    """`MG11`: the `TS-NN` reference of the group header exists in `plan.md` — the unknown `TS-07`
    is a finding, the existing `TS-01` is not; without `plan.md` (quick-flow) there is no `MG11` finding."""
    root = ctx.workdir / "mg11"
    problems = []
    plan = "# Terv\n\n#### TS-01 [local] — Első  (DoD-01)\n\nx\n"
    doc = ("# Manuális tesztterv\n\n**Státusz:** Tervezett\n\n## 4. Kézi tesztcsoportok\n\n"
           "### TG-01 — Egy  (DoD-01 · TS-01)\n\nx\n\n### TG-02 — Kettő  (DoD-01 · TS-07)\n\nx\n")
    for cycle, with_plan in (("cycle-01-a", True), ("cycle-02-b", False)):
        d = root / "specs" / cycle
        d.mkdir(parents=True)
        (d / "manual-test-plan.md").write_text(doc, encoding="utf-8")
        if with_plan:
            (d / "plan.md").write_text(plan, encoding="utf-8")
        r = script(ctx, "manual-test-gate-check.py", f"specs/{cycle}", cwd=root)
        out = (r.stdout or "") + (r.stderr or "")
        hits = [l for l in out.splitlines() if "[MG11]" in l]
        if with_plan and (len(hits) != 1 or "TS-07" not in hits[0] or "TG-02" not in hits[0]):
            problems.append(f"{cycle}: the MG11 finding: {hits} — {out.strip()[-300:]}")
        if not with_plan and hits:
            problems.append(f"{cycle}: MG11 finding without plan.md: {hits}")
    return done(ctx, problems)

def _mtg_mg12_ti_refs(ctx):
    """`MG12`: the inventory reference (`TI-…`) of the group header is an existing, not retired item — the existing
    `TI-U-0001` is not a finding, the retired `TI-U-0002` and the non-existent `TI-U-0009` are."""
    root = ctx.workdir / "mg12"
    problems = []
    for rel, body in TR_FILES.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(body, encoding="utf-8")
    doc = ("# Manuális tesztterv\n\n**Státusz:** Tervezett\n\n## 4. Kézi tesztcsoportok\n\n"
           "### TG-01 — Egy  (DoD-01 · TI-U-0001)\n\nx\n\n### TG-02 — Kettő  (DoD-01 · TI-U-0002, TI-U-0009)\n\nx\n")
    d = root / "specs" / "cycle-01-a"
    d.mkdir(parents=True)
    (d / "manual-test-plan.md").write_text(doc, encoding="utf-8")
    r = script(ctx, "manual-test-gate-check.py", "specs/cycle-01-a", cwd=root)
    out = (r.stdout or "") + (r.stderr or "")
    hits = [l for l in out.splitlines() if "[MG12]" in l]
    if len(hits) != 2 or not any("TI-U-0002" in h for h in hits) or not any("TI-U-0009" in h for h in hits) \
            or any("TI-U-0001" in h for h in hits):
        problems.append(f"the MG12 findings: {hits} — {out.strip()[-400:]}")
    return done(ctx, problems)


HT_CONV = "# K\n\n- **{https}:** igen\n"
HT_SECS = ["environment_coords", "plan_http_exceptions", "plan_http_exceptions_test", "testing_strategy",
           "e2e_infrastructure", "test_specification", "unit_tests"]
HT_CODE = "## {environment_coords}\n\n- API: http://api.dev01.example:8080/v1\n"
HT_CODE_LIST = "\n#### {plan_http_exceptions}\n\n- `api.dev01.example:8080` — a dev01 belső, TLS nélküli API\n"
HT_TEST = ("\n## {testing_strategy}\n\n### {e2e_infrastructure}\n\nA mock: `curl http://localhost:8089/health`\n")
HT_TEST_LIST = "\n#### {plan_http_exceptions_test}\n\n- `localhost:8089` — a mock-szerver TLS nélkül fut\n"
HT_TAIL = "\n## {test_specification}\n\n### {unit_tests}\n\nx\n"


def _ag_https_test_list(ctx):
    """`HT1` with the two exception lists: an address of the test section on the test list is not a match; without it
    `célfázis 03b`; an address in the code half without the code list is `03`; an old plan without the test list
    gives today's result; if only the test list stands, the address in the code half stays `03` (the
    substring collision of the two addresses does not confuse the lists)."""
    def case(plan):
        return {"check": "http", "conv": HT_CONV, "secs": HT_SECS, "plan": plan}
    cases = [case(HT_CODE + HT_CODE_LIST + HT_TEST + HT_TEST_LIST + HT_TAIL),   # (a)
             case(HT_CODE + HT_CODE_LIST + HT_TEST + HT_TAIL),                  # (b)
             case(HT_CODE + HT_TEST + HT_TEST_LIST + HT_TAIL),                  # (c), (e)
             case(HT_CODE + HT_TEST + HT_TAIL)]                                 # (d)
    r, got = _ag_probe(ctx, cases)
    want = [[], [["HT1", "03b"]], [["HT1", "03"]], [["HT1", "03"], ["HT1", "03b"]]]
    problems = []
    if r.returncode != 0 or got is None or [sorted(g) for g in got] != [sorted(w) for w in want]:
        problems.append(f"HT1: rc={r.returncode} {got} (expected: {want}) — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)


SRC_PLAN = ("## {environment_coords}\n\n**Cél-környezet:** lokális\n\n- API: {api}\n\n"
            "### {plan_code_sources}\n\n- tervezési szabály: a REST irányelv — https://wiki.example.org/rest-guide\n"
            "- https://docs.example.org/security\n\n"
            "## {testing_strategy}\n\n### {plan_test_sources}\n\n- tesztírási szabály: a Playwright útmutató — "
            "https://playwright.dev/docs/intro\n\n"
            "## {risks}\n\n- egy hivatkozás: a kiadási folyamat — https://wiki.example.org/release\n")


def _ag_tls_sources(ctx):
    """E29 — `#21`: with `HTTPS everywhere: no` a plan whose every `https://` stands in the `Sources — …` subsections
    (or in a reference line `- <instance>: <title> — <URL>` elsewhere) needs no TLS table (`--plan-only`: no `HT2`);
    the same plan with a real `https://<service>:<port>` address in the coordinates gets `HT2`; with `HTTPS
    everywhere: yes` the table stays mandatory, but the source links are not targets (`HT1` does not see them, and
    with a table listing only the real target there is no missing-target `HT2`)."""
    secs = ["environment_coords", "plan_code_sources", "testing_strategy", "plan_test_sources", "risks",
            "plan_tls_connections"]
    table = ("\n### {plan_tls_connections}\n\n| Azonosító | Kliens | Cél (host:port) | Telepítéskori forrás |\n"
             "|---|---|---|---|\n| TLS-01 | app | api.local:8443 | — |\n")
    cases = [
        {"check": "tls", "secs": secs, "conv": conventions(), "plan": SRC_PLAN.replace("{api}", "a helyi szolgáltatás")},
        {"check": "tls", "secs": secs, "conv": conventions(), "plan": SRC_PLAN.replace("{api}", "https://api.local:8443/v1")},
        {"check": "tls", "secs": secs, "conv": conventions(https="igen"), "plan": SRC_PLAN.replace("{api}", "x")},
        {"check": "tls", "secs": secs, "conv": conventions(https="igen"),
         "plan": SRC_PLAN.replace("{api}", "https://api.local:8443/v1") + table},
        {"check": "http", "secs": secs, "conv": HT_CONV,
         "plan": SRC_PLAN.replace("{api}", "x").replace("https://", "http://")},
    ]
    r, got = _ag_probe(ctx, cases)
    problems = []
    rules = [sorted({x[0] for x in g}) for g in got] if got is not None else None
    want = [[], ["HT2"], ["HT2"], [], []]
    if r.returncode != 0 or rules is None or [[x for x in g if x in ("HT1", "HT2")] for g in rules] != want:
        problems.append(f"#21: rc={r.returncode} {got} (want {want}) — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)

BC_PLAN = ("# Terv\n\n**{f_builds_build}:** {builds}\n\n## {planned_changes}\n\n### [P-BUILD] A Maven build\n\n"
           "- `pom.xml`: a fordítás és a tesztek{extra}\n\n## {new_dependencies}\n\n- `junit-jupiter` 5.10\n")
BC_INVENTORY = ("\n\n**{f_build_consumers}:**\n\n- `mvn -B -ntp spotless:check` — a `spotless-maven-plugin` 2.43 "
                "(`[P-BUILD]`)\n- `mvn -B test` — a `maven-surefire-plugin`")
BC_SPOTLESS = {"plugin": "command", "enabled": True, "run": [{"point": "implement_check", "priority": 10}],
               "plugin_settings": {"cmd": "mvn -B -ntp spotless:check", "teardown_cmd": "mvn -B clean:clean"}}


def _ag_build_consumers(ctx):
    """E30 — `#22`: in a cycle that builds the build system, with an instance bound to `implement_check` running
    `mvn -B -ntp spotless:check`, a build section without `spotless` gets `BC1` (target phase `03`) — and without the
    inventory a second one; with `spotless` in the inventory it is green; a cycle that does not build (no header)
    gets nothing; a disabled instance and the teardown command are not consumers; `BC1` blocks in a training
    install too (`TRAINING_BLOCKING`); the reverse direction stands in `GC1` and the `03b` reads the instances."""
    secs = ["planned_changes", "new_dependencies"]
    flds = ["f_builds_build", "f_build_consumers"]

    def case(builds="igen", extra="", plugins=None):
        return {"check": "bc1", "secs": secs, "flds": flds, "plugins": {"01-spotless": BC_SPOTLESS} if plugins is None else plugins,
                "plan": BC_PLAN.replace("{builds}", builds).replace("{extra}", extra)}
    off = dict(BC_SPOTLESS, enabled=False)
    cases = [case(), case(extra=BC_INVENTORY), case(builds="nem"), case(plugins={"01-spotless": off}),
             case(extra=BC_INVENTORY.replace("spotless", "formatter"))]
    r, got = _ag_probe(ctx, cases)
    want = [[["BC1", "03"], ["BC1", "03"]], [], [], [["BC1", "03"]], [["BC1", "03"]]]
    problems = []
    if r.returncode != 0 or got is None or [sorted(g) for g in got] != want:
        problems.append(f"BC1: rc={r.returncode} {got} (want {want}) — {(r.stderr or '').strip()[-300:]}")
    agc = (SCRIPTS / "analyze-gate-check.py").read_text(encoding="utf-8")
    block = re.search(r"TRAINING_BLOCKING = frozenset\(\{(.*?)\}\)", agc, re.S)
    if not block or '"BC1"' not in block.group(1):
        problems.append("BC1 is not in TRAINING_BLOCKING")
    for lang_, gc1, reads in (("hu", "fordított irány", ".alespec-plugins/instance/*/config.json"),
                              ("en", "reverse direction", ".alespec-plugins/instance/*/config.json")):
        if gc1 not in (ROOT / "prompts" / f"shared-{lang_}" / "quality-check-plan-code.md").read_text(encoding="utf-8"):
            problems.append(f"shared-{lang_}/quality-check-plan-code.md: GC1 without the reverse direction")
        if reads not in (ROOT / "prompts" / f"skills-{lang_}" / "03b-write-test-plan.md").read_text(encoding="utf-8"):
            problems.append(f"skills-{lang_}/03b-write-test-plan.md: does not read {reads}")
        if "f_build_consumers" not in (ROOT / "prompts" / f"skills-{lang_}" / "03a-write-code-plan.md").read_text(encoding="utf-8"):
            problems.append(f"skills-{lang_}/03a-write-code-plan.md: no build consumer inventory")
    return done(ctx, problems)

def _ag_plan_categories(ctx):
    """E31 — `#20`: `--plan-categories` gives `KT2` for a category outside the dictionary, with a ready request-file
    proposal (the next free `conventions-NN.md`, the exact `/as-project-setup` command); `EV5` for a planned remote
    category whose command in `conventions.md` points to a local host, naming the way out; a well-formed, known
    plan is green; a malformed value is `exit 2`; in the `03b` text (hu, en) the dry run stands before the first
    question; `cycle-status` writes `GATE GREEN` for an open `03b` whose gate is green."""
    problems = []
    root, c = _nx_state(ctx)
    conv = root / "conventions.md"
    text = conv.read_text(encoding="utf-8")
    text = text.replace("**Teszt-kategóriák:** unit", "**Teszt-kategóriák:** unit, e2e")
    text = text.replace("| exit | — | lokális | — | — |\n",
                        "| exit | — | lokális | — | — |\n| e2e | lassú | — | `curl -sf http://localhost:8080/health` | — | exit "
                        "| — | dev01 | — | — |\n", 1)
    conv.write_text(text, encoding="utf-8")
    (root / ".alespec-requests").mkdir()
    (root / ".alespec-requests" / "conventions-01.md").write_text("# régi kérés\n", encoding="utf-8")
    r = script(ctx, "analyze-gate-check.py", "--plan-categories", "unit:local,api:remote", c, cwd=root)
    expect(r, 1, "[KT2]", "`api`", ".alespec-requests/conventions-02.md", "/as-project-setup kérés:", problems=problems,
           label="KT2")
    r = script(ctx, "analyze-gate-check.py", "--plan-categories", "e2e:remote", c, cwd=root)
    expect(r, 1, "[EV5]", "localhost", "e2e-remote", problems=problems, label="EV5")
    if "conventions-0" in (r.stdout or ""):
        problems.append("EV5 alone printed a request proposal")
    r = script(ctx, "analyze-gate-check.py", "--plan-categories", "unit:local", c, cwd=root)
    expect(r, 0, "unit:local", problems=problems, label="green")
    r = script(ctx, "analyze-gate-check.py", "--plan-categories", "unit", c, cwd=root)
    expect(r, 2, problems=problems, label="usage")
    for lang_, first in (("hu", "> **🔴 KÖTELEZŐ ELSŐ KÉRDÉS"), ("en", "> **🔴 THE MANDATORY FIRST QUESTION")):
        body = (ROOT / "prompts" / f"skills-{lang_}" / "03b-write-test-plan.md").read_text(encoding="utf-8")
        if not (0 <= body.find("--plan-categories") < body.find(first)):
            problems.append(f"skills-{lang_}/03b-write-test-plan.md: the dry run is not before the first question")
    keys = json.loads((ROOT / "prompts" / "lang" / "status-keys.json").read_text(encoding="utf-8"))["hu"]
    plan = root / c / "plan.md"
    plan.write_text(plan.read_text(encoding="utf-8").replace(
        f"`{keys['status']['ready_for_tasks']}`", f"`{keys['status']['ready_for_test_plan']}`", 1), encoding="utf-8")
    r = script(ctx, "cycle-status.py", c, cwd=root)
    expect(r, 0, keys["ui"]["s_gate_green"], "/as-write-test-plan cycle-01-slugify", problems=problems,
           label="cycle-status")
    return done(ctx, problems)

def _cs_merged_at_provider(ctx):
    """The PR merged on the provider and closed by `09c` (live Copilot trial, 2026-12-10, the recorded state
    `tests/cycle-trial/states/09c-finish-pr`): `PR submission: yes`, no `test-report/pr-validate/` (the PR round is
    the CI's or the approver's), the roadmap closed → the PR round is `DONE*` (indirect) and the cycle `DONE` — not
    `IN PROGRESS` forever. Without the merge (the roadmap's ✅ removed) the PR round stays not run."""
    problems = []
    root = ctx.workdir / "proj"
    shutil.copytree(ROOT / "tests" / "cycle-trial" / "states" / "09c-finish-pr", root)
    git(root, "init", "-q", "-b", "main")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: core (#1)")
    status = json.loads((ROOT / "prompts" / "lang" / "status-keys.json").read_text(encoding="utf-8"))["en"]
    keys = status["ui"]
    tools = ctx.workdir / "tools-en"
    shutil.copytree(SCRIPTS, tools, ignore=shutil.ignore_patterns("__pycache__"))
    (tools / "lang-keys.json").write_text(json.dumps(dict({"lang": "en"}, **status), ensure_ascii=False),
                                          encoding="utf-8")

    def status_run():
        return ctx.run([sys.executable, str(tools / "cycle-status.py"), "specs/cycle-01-core"], cwd=root,
                       env=dict(os.environ, **GIT_ENV), stdin_devnull=True, timeout=120)
    r = status_run()
    out = re.sub(r"\x1b\[[0-9;]*m", "", r.stdout or "")
    if not re.search(rf"PR\b.*→ {re.escape(keys['s_done_indirect'])}", out):
        problems.append(f"merged: the PR round is not {keys['s_done_indirect']}")
    if not re.search(rf"(?m)^Status: {re.escape(keys['s_done'])}\s*$", out):
        problems.append("merged: the cycle is not DONE — " + " ".join(l for l in out.splitlines() if "Status" in l))
    road = root / "specs" / "roadmap.md"
    road.write_text(road.read_text(encoding="utf-8").replace("## Cycle 01 — core ✅", "## Cycle 01 — core"),
                    encoding="utf-8")
    r = status_run()
    out = re.sub(r"\x1b\[[0-9;]*m", "", r.stdout or "")
    if re.search(rf"PR\b.*→ {re.escape(keys['s_done_indirect'])}", out):
        problems.append("not merged: the PR round became indirect")
    return done(ctx, problems)


def _cs_branch_aware(ctx):
    """E32 — `#16`: in a git repository the cycle lives on a `feature/` branch, on the main branch its folder holds
    only an ignored remnant → `cycle-status` warns and names the branch, without "NOT YET RUN"; the list without a
    cycle shows the branch; on the cycle's branch the output has no warning; `main-ahead-check.py` on the main
    branch lists the open cycle branches for the status call; the `as-cycle-status` text (hu, en) checks the branch
    before interpreting the output."""
    problems = []
    keys = json.loads((ROOT / "prompts" / "lang" / "status-keys.json").read_text(encoding="utf-8"))["hu"]["ui"]
    root = ctx.workdir / "proj"
    root.mkdir()
    (root / "conventions.md").write_text(conventions(), encoding="utf-8")
    (root / ".gitignore").write_text("*.log\n", encoding="utf-8")
    (root / "specs").mkdir()
    (root / "specs" / "roadmap.md").write_text("# Roadmap\n", encoding="utf-8")
    git(root, "init", "-q", "-b", "main")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    c = root / "specs" / "cycle-01-x"
    c.mkdir()
    (c / "spec.md").write_text("# Spec\n\n**Státusz:** `Tervezésre kész`\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: spec")
    r = script(ctx, "cycle-status.py", "specs/cycle-01-x", cwd=root)
    text = (r.stdout or "") + (r.stderr or "")
    if "feature/cycle-01-x" in text and ("⚠" in text and "git switch" in text):
        problems.append(f"on the cycle's branch: a warning — {text.strip()[-300:]}")
    git(root, "switch", "-q", "main")
    (c / "run.log").parent.mkdir(parents=True, exist_ok=True)
    (c / "run.log").write_text("remnant\n", encoding="utf-8")
    r = script(ctx, "cycle-status.py", "specs/cycle-01-x", cwd=root)
    expect(r, 0, "git switch feature/cycle-01-x", problems=problems, label="wrong branch")
    if keys["s_not_run"] in (r.stdout or ""):
        problems.append(f"wrong branch: '{keys['s_not_run']}' in the output")
    r = script(ctx, "cycle-status.py", cwd=root)
    expect(r, 0, "cycle-01-x", "feature/cycle-01-x", problems=problems, label="list")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-cycle-status", cwd=root)
    expect(r, 0, "feature/cycle-01-x", problems=problems, label="main-ahead-check")
    for lang_, needle in (("hu", "git rev-parse --abbrev-ref HEAD"), ("en", "git rev-parse --abbrev-ref HEAD")):
        body = (ROOT / "prompts" / f"skills-{lang_}" / "cycle-status.md").read_text(encoding="utf-8")
        if needle not in body:
            problems.append(f"skills-{lang_}/cycle-status.md: no branch check")
    return done(ctx, problems)

EV_PLAN = ("## {environment_coords}\n\n**{f_target_env}:** dev01 (remote)\n\n"
           "## {testing_strategy}\n\n### {plan_test_scenarios}\n\n#### TS-01 {tag}— Bejelentkezés mockkal\n\n"
           "| # | Lépés | Hívás | Elvárt |\n|---|---|---|---|\n| 1 | hívás | `curl https://localhost:8443/login` | 200 |\n")


def _ag_ev5_local_tag(ctx):
    """`EV5` (the steps of `TS-NN`): the local call of a scenario with the `[local]` tag and without the word in the title
    is not a match; without the tag and the word `EV5`."""
    cases = [{"check": "ev5", "secs": ["environment_coords", "testing_strategy", "plan_test_scenarios"],
              "flds": ["f_target_env"], "plan": EV_PLAN.replace("{tag}", tag)}
             for tag in ("[local] ", "")]
    r, got = _ag_probe(ctx, cases)
    problems = []
    ev5 = [[x for x in g if x[0] == "EV5"] for g in got] if got is not None else None
    if r.returncode != 0 or ev5 != [[], [["EV5", "03"]]]:
        problems.append(f"EV5: rc={r.returncode} {got} — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)


TI_PLAN = ("## {test_specification}\n\n### {unit_tests}\n\nA régi viselkedést a cycle-02 TC-12 tesztje fedi.\n\n"
           "| TC-ID | Mit | Bemenet | Elvárt |\n|---|---|---|---|\n{rows}")


TI_COVERAGE = ("\n### {spec_coverage}\n\n| Spec | Terv | Kategória |\n|---|---|---|\n"
               "| DoD-01 | `TS-01`, `TC-01` | unit |\n| DoD-02 | `TS-02`, `TC-02` | unit |\n")


def _ag_ti1_reference(ctx):
    """`TI1`: next to a `TC-12` reference in the text the `TC-01`–`TC-03` table has no gap;
    a real gap in the table (`TC-01`, `TC-03`) is `TI1` — and because `Spec-lefedettség` points to `TC-02`,
    a second `TI1`; next to a test table with only `TC-01` the `TC-02` reference (the table
    written elsewhere) is `TI1`; a `TC-NN` table under a sibling `### [P-…]` heading, which closes the test
    section (adam-demo: `04` failed with ten TI2 errors), is `TI1` already in `03`."""
    full = "| TC-01 | a | b | c |\n| TC-02 | a | b | c |\n| TC-03 | a | b | c |\n"
    gap = "| TC-01 | a | b | c |\n| TC-03 | a | b | c (lásd TC-02) |\n"
    secs = ["test_specification", "unit_tests", "spec_coverage", "integration_tests"]
    cases = [{"check": "ti1", "secs": secs, "plan": TI_PLAN.replace("{rows}", rows) + TI_COVERAGE}
             for rows in (full, gap, "| TC-01 | a | b | c |\n")]
    cases.append({"check": "ti1", "secs": secs, "plan": "## {test_specification}\n\n### {integration_tests}\n\n"
                  "### [P-HTTP-TESTS] HTTP\n\n#### `t/test_http.py` (new)\n\n| TC-ID | Mit | Bemenet | Elvárt |\n"
                  "|---|---|---|---|\n| TC-01 | a | b | c |\n"})
    r, got = _ag_probe(ctx, cases)
    problems = []
    if r.returncode != 0 or got != [[], [["TI1", "03"], ["TI1", "03"]], [["TI1", "03"]], [["TI1", "03"]]]:
        problems.append(f"TI1: rc={r.returncode} {got} — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)


BO_PLAN = ("## {planned_changes}\n\n### [P-BUILD] Maven build\n\n- **Affected files:** `pom.xml`{extra}\n\n"
           "## {config_build_changes}\n\nThere is no configuration change.\n")


def _ag_bo1_build_output(ctx):
    """`BO1`: a plan naming `pom.xml` in a repository whose `.gitignore` does not exclude `target/` is `BO1`
    (adam-demo: `target/` landed in a commit); an ignoring `.gitignore`, or a plan line naming the
    `.gitignore` rule, is clean; a plan without a build file is clean."""
    secs = ["planned_changes", "config_build_changes"]
    def case(extra="", gitignore=None, plan=BO_PLAN):
        return {"check": "bo1", "secs": secs, "gitignore": gitignore, "plan": plan.replace("{extra}", extra)}
    cases = [case(), case(gitignore="/target/\n"), case(extra=", `.gitignore` (`/target/`)"),
             case(plan=BO_PLAN.replace("`pom.xml`", "`src/app.py`")), case(gitignore="node_modules/\n")]
    r, got = _ag_probe(ctx, cases)
    problems = []
    if r.returncode != 0 or got != [[["BO1", "03"]], [], [], [], [["BO1", "03"]]]:
        problems.append(f"BO1: rc={r.returncode} {got} — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)


TR_INV_U1 = ("# TI-U-0001 — Az egészség-végpont\n\n- **Környezet:** local\n"
             "- **Futtató parancs:** `python3 -m pytest test/unit/test_health.py::test_up -q`\n"
             "- **Forrás-ciklus:** cycle-01\n")
TR_INV_U2 = "# TI-U-0002 — Régi\n\n- **Állapot:** Kivezetve — cycle-02\n- **Forrás-ciklus:** cycle-01\n"
TR_INV_M1 = "# TI-M-0001 — Kézi ellenőrzés\n\n- **Környezet:** remote\n- **Forrás-ciklus:** cycle-01\n"
TR_FILES = {"docs-generated/test-inventory/unit/TI-U-0001.md": TR_INV_U1,
            "docs-generated/test-inventory/unit/TI-U-0002.md": TR_INV_U2,
            "docs-generated/test-inventory/manual/TI-M-0001.md": TR_INV_M1}
TR_PLAN = ("## {plan_test_scenarios}\n\n#### TS-01 [local] — a\n\nx\n\n"
           "## {machine_run_table}\n\n" + DT_HEAD.replace("{", "{{").replace("}", "}}") + "{row}"
           "\n## {regression_impact}\n\n| TI | Tesztfájl | Miért |\n|---|---|---|\n{reg}\n"
           "## {test_specification}\n\n### {unit_tests}\n\n#### `test/unit/test_health.py` {head}\n\nx\n\n"
           "### {spec_coverage}\n\n| Spec | Terv | Szint |\n|---|---|---|\n{cov}")


def _ag_tr_reuse(ctx):
    """`TR1`–`TR4` — reusing an existing test: without an inventory the `TI-U-0001` reference is `TR1`; with the
    inventory the correct plan (the file block and the regression row name `TI-U-0001`, the `unit` category
    runs in the `validate` phase, the `Spec-lefedettség` row names only `TI-U-0001` — without `TS7`) is clean; in the
    wrong plan the retired `TI-U-0002` and the non-existent `TI-U-0009` are `TR1`, the unnamed file block
    `TR2`, the regression row `TR3`, with a `unit` row of only the `implement` phase `TI-U-0001` is `TR4`; the item
    `TI-M-0001` of the manual (pattern-less) category is without `TR4` (it is executed by hand)."""
    secs = ["plan_test_scenarios", "machine_run_table", "regression_impact", "test_specification", "unit_tests",
            "spec_coverage"]
    files = dict({"test/unit/test_health.py": "def test_up():\n    pass\n",
                  "conventions.md": TIC_CONV.format(u="`U`")}, **TR_FILES)
    good = TR_PLAN.replace("{row}", "| unit | gyors | — | `python3 -c pass` | — | junit | — | local | validate |\n") \
        .replace("{reg}", "| TI-U-0001 | `test/unit/test_health.py` | a végpont változik |") \
        .replace("{head}", "(bővítés: TI-U-0001)").replace("{cov}", "| DoD-01 | `TI-U-0001` | unit |\n| DoD-02 | `TI-M-0001` | kézi |\n")
    bad = TR_PLAN.replace("{row}", "| unit | gyors | — | `python3 -c pass` | — | junit | — | local | implement |\n") \
        .replace("{reg}", "| — | `test/unit/test_health.py` | a végpont változik |") \
        .replace("{head}", "(új)").replace("{cov}", "| DoD-01 | `TS-01`, `TI-U-0001`, `TI-U-0002`, `TI-U-0009` | unit |\n")
    cases = [{"check": "tr", "secs": secs, "plan": good, "files": {k: None for k in files}},
             {"check": "tr", "secs": secs, "plan": good, "files": files},
             {"check": "tr", "secs": secs, "plan": bad, "files": files}]
    r, got = _ag_probe(ctx, cases)
    problems = []
    want = [[["TR1", "03b"]], [], [["TR1", "03b"], ["TR1", "03b"], ["TR2", "03b"], ["TR3", "03b"], ["TR4", "03b"]]]
    if r.returncode != 0 or got != want:
        problems.append(f"TR: rc={r.returncode} {got} — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)


P4_TASKS = ("## 1. Csoport — plan [P-A], [P-B]\n\n- [ ] T001 [GREEN] a — `src/a.py` — plan [P-A]\n{row}"
            "\n## {plan_coverage}\n\n| Plan | Taskok | Csoport |\n|---|---|---|\n"
            "| `[P-A]` a | T001 | 1 |\n| `[P-B]` b | {cell} | 1 |\n")


def _ag_p4_deleted_task(ctx):
    """`P4`: a row of the `Plan-lefedettség` table points to a non-existent (deleted) task — the plan
    section behind the table's mention would remain without a task; with an existing task and with a justified
    row without a task there is no match."""
    row = "- [ ] T002 [GREEN] b — `src/b.py` — plan [P-B]\n"
    def case(tasks_row, cell, referenced):
        return {"check": "p4", "secs": ["plan_coverage"], "known": ["P-A", "P-B"], "referenced": referenced,
                "plan": P4_TASKS.replace("{row}", tasks_row).replace("{cell}", cell)}
    cases = [case(row, "T002", ["P-A", "P-B"]),
             case("", "T002", ["P-A"]),
             case("", "— nincs külön task: a T001 fedi", ["P-A"])]
    r, got = _ag_probe(ctx, cases)
    problems = []
    if r.returncode != 0 or got != [[], [["P4", "04"]], []]:
        problems.append(f"P4: rc={r.returncode} {got} — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)


def _ag_analyzed_state_sha(ctx):
    """`RC8` (`Elemzett állapot`): the main branch's SHA is green; the tip of the cycle branch — not the main
    branch's history — is `RC8`; a tip of the main branch later surpassed is green; `—` is skipped."""
    root = ctx.workdir / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    (root / "a.txt").write_text("a\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "a")
    old_main = git(root, "rev-parse", "--short", "HEAD").stdout.strip()
    git(root, "checkout", "-q", "-b", "feature/cycle-01-x")
    (root / "specs" / "cycle-01-x").mkdir(parents=True)
    (root / "specs" / "cycle-01-x" / "spec.md").write_text("# S\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 02-spec")
    tip = git(root, "rev-parse", "--short", "HEAD").stdout.strip()
    git(root, "checkout", "-q", "main")
    (root / "b.txt").write_text("b\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "b")
    new_main = git(root, "rev-parse", "--short", "HEAD").stdout.strip()
    git(root, "checkout", "-q", "feature/cycle-01-x")
    probe = ("import importlib.util, json, sys\n"
             "sys.path.insert(0, sys.argv[1])\n"
             "spec = importlib.util.spec_from_file_location('agc', sys.argv[1] + '/analyze-gate-check.py')\n"
             "agc = importlib.util.module_from_spec(spec); spec.loader.exec_module(agc)\n"
             "from pathlib import Path\n"
             "class F:\n"
             "    def __init__(self): self.items = []\n"
             "    def add(self, rule, phase, msg): self.items.append([rule, phase])\n"
             "out = []\n"
             "for value in json.loads(sys.argv[2]):\n"
             "    f = F(); agc.check_analyzed_state(Path('specs/cycle-01-x'), value, f); out.append(f.items)\n"
             "print(json.dumps(out))\n")
    values = [f"main @ `{new_main}` · ciklus ág `feature/cycle-01-x` @ `{tip}`",
              f"main @ `{tip}` · ciklus ág `feature/cycle-01-x` @ `{tip}`",
              f"main @ `{old_main}` · ciklus ág `feature/cycle-01-x` @ `{tip}`", "—"]
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS), json.dumps(values)], cwd=root,
                stdin_devnull=True, timeout=60)
    try:
        got = json.loads(r.stdout)
    except ValueError:
        got = None
    want = [[], [["RC8", "05"]], [], []]
    return done(ctx, [] if got == want else [f"RC8: rc={r.returncode} {got} (expected: {want}) — "
                                              f"{(r.stderr or '').strip()[-300:]}"])

def _ag_s3_code_only(ctx):
    """`S3` at closing the code half (`--plan-code-only`): a row of `Fordított lefedettség` without `[P-…]`
    that cannot be resolved from the headings either is `S3` (target phase `03`); an identified row is not."""
    plan = ("## {reverse_coverage}\n\n| Szekció | Forrás |\n|---|---|\n| `[P-A]` a | DoD-01 |\n{extra}")
    cases = [{"check": "s3_code", "secs": ["reverse_coverage"], "plan": plan.replace("{extra}", extra)}
             for extra in ("", "| `Regressziós ellenőrzés` b | DoD-02 |\n")]
    r, got = _ag_probe(ctx, cases)
    problems = []
    if r.returncode != 0 or got != [[], [["S3", "03"]]]:
        problems.append(f"S3: rc={r.returncode} {got} — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)

def _cs_send_back(ctx):
    """`cycle-status.py` prints the open sent-back item (on the console and in the `--write`
    file), with the target phase's command; the closed one it does not."""
    problems = []
    root, c = _nx_state(ctx)
    (root / c / "plan-input-from-next.md").write_text(NX_PLAN, encoding="utf-8")
    (root / c / "spec-input-from-next.md").write_text(
        NX_SPEC.format(m="x", note=" → beépítve: spec.md"), encoding="utf-8")
    r = script(ctx, "cycle-status.py", c, cwd=root)
    expect(r, 0, "Visszaküldve", "/as-write-test-plan input: @specs/cycle-01-slugify",
           problems=problems, label="console")
    r = script(ctx, "cycle-status.py", c, "--write", cwd=root)
    text = (root / c / "cycle-status.md").read_text(encoding="utf-8")
    lines = [ln for ln in text.splitlines() if ln.startswith("**Visszaküldve:**")]
    if r.returncode != 0 or len(lines) != 1 or "célfázis: 03b" not in lines[0]:
        problems.append(f"--write: rc={r.returncode}, the lines: {lines}")
    return done(ctx, problems)



# ── review-diff — the code review's input without the framework's files ──────

RDF_OUT = "specs/cycle-01-x/test-report/validate/round-01/review-input/review.diff"


def _rdf_registry(root, files):
    reg = {"schema": 2, "files": {rel: "0" * 64 for rel in files}}
    (root / ".claude" / "alespec-install.json").write_text(json.dumps(reg), encoding="utf-8")


def _rdf_heads(text):
    return sorted(set(re.findall(r"^diff --git a/(\S+) b/", text, re.MULTILINE)))


def _rdf_framework_files(ctx):
    """The cycle branch changes a source file, `conventions.md`, two listed framework files (`.ci/x.sh`,
    `.claude/skills/…`), an `.alespec-env/` file, the registry and `.alespec-hooks/sandbox.sh`,
    and deletes a framework file still in the main branch's registry (reinstall);
    then an uncommitted source change, a new untracked source file and a new `.gitignore`. In the
    diff only the source files and `sandbox.sh` stand (`.gitignore` is not code); `review-input/` does not show in `git status`; `--since`
    gives only the change after the snapshot; a wrong `--out` and an unknown `--target` → `exit 2`."""
    files = {"src/a.py": "A = 1\n", ".ci/x.sh": "echo 1\n", ".ci/old.sh": "echo old\n",
             ".claude/skills/x/SKILL.md": "# x\n", ".alespec-env/deploy.env": "X=1\n",
             ".alespec-hooks/sandbox.sh": "exit 0\n", ".alespec-hooks/README.md": "# hook\n"}
    root = ctx.workdir / "proj"
    root.mkdir(parents=True, exist_ok=True)
    (root / ".claude").mkdir()
    _rdf_registry(root, [".ci/x.sh", ".ci/old.sh", ".claude/skills/x/SKILL.md", ".alespec-hooks/README.md"])
    root = project(ctx, conventions(), files=files, branch="feature/cycle-01-x")
    for rel, text in {"src/a.py": "A = 2\n", ".ci/x.sh": "echo 2\n", ".claude/skills/x/SKILL.md": "# y\n",
                      ".alespec-env/deploy.env": "X=2\n", ".alespec-hooks/sandbox.sh": "deploy-sandbox\n",
                      ".alespec-hooks/README.md": "# hook 2\n"}.items():
        (root / rel).write_text(text, encoding="utf-8")
    (root / "conventions.md").write_text(conventions() + "\n<!-- 08 -->\n", encoding="utf-8")
    (root / ".ci" / "old.sh").unlink()
    _rdf_registry(root, [".ci/x.sh", ".claude/skills/x/SKILL.md", ".alespec-hooks/README.md"])
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 06-implement")
    (root / "src" / "a.py").write_text("A = 2\nB = 'commitolatlan'\n", encoding="utf-8")
    (root / "src" / "new.py").write_text("N = 1\n", encoding="utf-8")
    (root / ".gitignore").write_text("tmp-out/\n", encoding="utf-8")   # excluding a test run's product: not code
    problems = []
    r = script(ctx, "review-diff.py", "--target", "main", "--out", RDF_OUT, cwd=root)
    expect(r, 0, "review diff: 3 ", "kimaradt 7 keretfájl", problems=problems, label="the full diff")
    out = root / RDF_OUT
    text = out.read_text(encoding="utf-8") if out.is_file() else ""
    heads = _rdf_heads(text)
    if heads != [".alespec-hooks/sandbox.sh", "src/a.py", "src/new.py"]:
        problems.append(f"the diff's files: {heads}")
    if "commitolatlan" not in text:
        problems.append("the uncommitted source change is not in the diff")
    status = git(root, "status", "--porcelain", "--untracked-files=all").stdout
    if "review-input" in status:
        problems.append(f"review-input/ shows in git status: {status.strip()}")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 07-validate")
    snap = git(root, "stash", "create").stdout.strip() or git(root, "rev-parse", "HEAD").stdout.strip()
    (root / "src" / "a.py").write_text("A = 3\n", encoding="utf-8")
    quick = "specs/cycle-01-x/test-report/validate/round-02/review-input/review.diff"
    r = script(ctx, "review-diff.py", "--target", "main", "--since", snap, "--out", quick, cwd=root)
    expect(r, 0, "review diff: 1 ", problems=problems, label="--since")
    q = root / quick
    heads = _rdf_heads(q.read_text(encoding="utf-8")) if q.is_file() else []
    if heads != ["src/a.py"]:
        problems.append(f"--since: the diff's files: {heads}")
    expect(script(ctx, "review-diff.py", "--target", "main", "--out", "x/review.diff", cwd=root), 2,
           "review-input/", problems=problems, label="wrong --out")
    expect(script(ctx, "review-diff.py", "--target", "nincs-ilyen", "--out", RDF_OUT, cwd=root), 2,
           "nincs-ilyen", problems=problems, label="unknown --target")
    return done(ctx, problems)


def _ff_platform_dirs(ctx):
    """The platform folders of `framework_files.py` are the parent folders of `SCRIPTS_DIR_BY_PLATFORM` in
    `install-helper.py` — `install-helper.py` is not installed, so the module keeps its own constant."""
    import ast
    tree = ast.parse((SCRIPTS / "install-helper.py").read_text(encoding="utf-8"))
    table = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "SCRIPTS_DIR_BY_PLATFORM"
                                                for t in node.targets):
            table = ast.literal_eval(node.value)
    sys.path.insert(0, str(SCRIPTS))
    try:
        import framework_files as ff
    finally:
        sys.path.pop(0)
    problems = []
    if table is None:
        problems.append("no SCRIPTS_DIR_BY_PLATFORM in install-helper.py")
    else:
        want = {Path(v).parent.as_posix() for v in table.values()}
        if want != set(ff.PLATFORM_DIRS):
            problems.append(f"the platform folders differ: install-helper {sorted(want)}, "
                            f"framework_files {sorted(ff.PLATFORM_DIRS)}")
    return done(ctx, problems)


# ── the cycle moved ahead: `_priority`, `cycle-renumber.py`, the searches after renumbering ──────────

RN_ROADMAP = ("# Roadmap\n\n## Cycle 12 — A ✅\n\n- x\n\n## Cycle 13 — Fut\n\n- y\n\n"
              "## Cycle 14 — Terv\n\nElőfeltétel: Cycle 13\n")


def _rn_cycle(root, branch, folder, subjects, base="main", code=False):
    """A cycle branch: `spec.md` in the folder, commits per the subjects (they touch the folder); `code` →
    a commit outside `specs/` too (the `06`–`09` band)."""
    git(root, "switch", "-q", "-c", branch, base)
    d = root / "specs" / folder
    d.mkdir(parents=True, exist_ok=True)
    for i, subj in enumerate(subjects):
        (d / "spec.md").write_text(f"# Spec\n\n{i}\n", encoding="utf-8")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", subj)
    if code:
        (root / "src").mkdir(exist_ok=True)
        (root / "src" / f"{folder}.py").write_text("x = 1\n", encoding="utf-8")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", subjects[0].split(":")[0] + ": T001 - kód")
    git(root, "switch", "-q", "main")


def _rn_repo(ctx, remote=False, conv=None):
    """The running 13 (in the band: it committed code) on its own branch; on the roadmap the 14 is planned."""
    root = project(ctx, conv or conventions(), remote=remote, files={"specs/roadmap.md": RN_ROADMAP})
    _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 02-spec", "cycle-13: 05-analyze"], code=True)
    return root


def _rn(ctx, root, *args, cwd=None):
    r = script(ctx, "cycle-renumber.py", *args, "--json", cwd=cwd or root)
    try:
        return r, json.loads(r.stdout)
    except ValueError:
        return r, {}


def _show(root, rev, path):
    r = git(root, "show", f"{rev}:{path}")
    return r.stdout if r.returncode == 0 else None


def _heads(text):
    return [l.split(" — ")[0].replace("## ", "") for l in (text or "").splitlines() if l.startswith("## Cycle")]


def _branches(root):
    return set(git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads/").stdout.split())


def _cids_priority_tag(ctx):
    """The `_priority` tag: splitting, folder name, not `PATCH` (the step of `version-bump.py` is `MINOR`), the
    cycle identifier (`plugin_loader.cycle_token`) is `cycle-13-priority`."""
    probe = ("import sys; sys.path.insert(0, sys.argv[1]); "
             "import cycle_ids as c, plugin_loader as pl\n"
             "x = c.split('cycle-13_priority_quick-flow_x')\n"
             "print(x['id'], x['priority'], x['quick_flow'], x['bugfix'], x['slug'])\n"
             "print(c.folder((13,), 'x', priority=True), c.is_bugfix_tagged('cycle-13_priority_x'))\n"
             "print(pl.cycle_token('specs/cycle-13_priority_x'))\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS)], stdin_devnull=True, timeout=60)
    want = "(13,) True True False x\ncycle-13_priority_x False\ncycle-13-priority\n"
    problems = [] if r.stdout == want else [f"cycle_ids/cycle_token: {r.stdout!r} {r.stderr[-200:]!r}"]
    root = project(ctx, conventions(), files={"VERSION": "1.4.0\n", "specs/cycle-13_priority_x/plan.md": "# P\n"})
    r = script(ctx, "version-bump.py", "specs/cycle-13_priority_x", "--dry-run", cwd=root)
    if "1.5.0" not in (r.stdout or "") or "PATCH" in (r.stdout or ""):
        problems.append(f"version-bump: rc={r.returncode} {(r.stdout or r.stderr).strip()[-240:]}")
    return done(ctx, problems)


def _crn_insert_before_running(ctx):
    """The running 13 → 14 (folder, branch, roadmap, log, `suspended.md`, the commit's subject), the remote-only
    planning branch (14) → 15 with a local tracking branch and in the list of pushed branches, the roadmap-only 14 → 15…;
    the new `13_priority` branch from the main branch, with the running branch's roadmap and log; the script does not push."""
    root = _rn_repo(ctx, remote=True)
    rm = RN_ROADMAP.replace("## Cycle 14 — Terv", "## Cycle 14 — Tervezés\n\n## Cycle 15 — Terv")
    (root / "specs/roadmap.md").write_text(rm, encoding="utf-8")
    git(root, "commit", "-q", "-am", "roadmap"); git(root, "push", "-q", "origin", "main")
    git(root, "switch", "-q", "feature/cycle-13-fut"); git(root, "merge", "-q", "--no-edit", "main")
    git(root, "switch", "-q", "main")
    _rn_cycle(root, "feature/cycle-14-tervezes", "cycle-14-tervezes", ["cycle-14: 02-spec"])
    git(root, "push", "-q", "origin", "feature/cycle-14-tervezes")
    git(root, "branch", "-q", "-D", "feature/cycle-14-tervezes")
    remote_before = git(root, "ls-remote", "origin").stdout
    problems = []
    r, d = _rn(ctx, root, "--insert", "surgos")
    if r.returncode != 0:
        return done(ctx, [f"rc={r.returncode} {d.get('stopped') or (r.stdout + r.stderr)[-300:]}"])
    br = _branches(root)
    if not {"feature/cycle-14-fut", "feature/cycle-15-tervezes", "feature/cycle-13_priority_surgos"} <= br \
            or {"feature/cycle-13-fut", "feature/cycle-14-tervezes"} & br:
        problems.append(f"branches: {sorted(br)}")
    run = "feature/cycle-14-fut"
    if _show(root, run, "specs/cycle-14-fut/spec.md") is None or _show(root, run, "specs/cycle-13-fut/spec.md"):
        problems.append("the running cycle's folder is not `cycle-14-fut`")
    rmt = _show(root, run, "specs/roadmap.md") or ""
    if _heads(rmt) != ["Cycle 12", "Cycle 14", "Cycle 15", "Cycle 16"] or "Előfeltétel: Cycle 14" not in rmt:
        problems.append(f"the running branch's roadmap: {_heads(rmt)} — {rmt[-200:]!r}")
    log = _show(root, run, "specs/renumber-log.md") or ""
    if "`cycle-13-fut` → `cycle-14-fut`" not in log or "`feature/cycle-14-tervezes` → `feature/cycle-15-tervezes`" not in log:
        problems.append(f"the log: {log[-300:]!r}")
    susp = _show(root, run, "specs/cycle-14-fut/suspended.md") or ""
    if "Előrevett ciklus" not in susp or "cycle-13_priority_surgos" not in susp:
        problems.append(f"suspended.md: {susp!r}")
    subj = git(root, "log", "-1", "--format=%s", run).stdout.strip()
    if subj != "cycle-14: renumber (cycle-13 → cycle-14)":
        problems.append(f"the commit's subject: {subj!r}")
    if _show(root, "feature/cycle-15-tervezes", "specs/renumber-log.md") != log:
        problems.append("the planning branch's log differs")
    head = git(root, "symbolic-ref", "--short", "HEAD").stdout.strip()
    if head != "feature/cycle-13_priority_surgos" or git(root, "rev-parse", "HEAD").stdout != git(root, "rev-parse", "main").stdout:
        problems.append(f"the new branch: {head}")
    if (root / "specs/roadmap.md").read_text(encoding="utf-8") != rmt or \
            (root / "specs/renumber-log.md").read_text(encoding="utf-8") != log:
        problems.append("the new branch's roadmap / log is not the running branch's")
    if not (root / "specs/cycle-13_priority_surgos").is_dir():
        problems.append("the new folder is missing")
    if "Cycle 14" not in str((d.get("opened") or {}).get("roadmap_insert_before")):
        problems.append(f"roadmap_insert_before: {d.get('opened')}")
    if {"old": "feature/cycle-14-tervezes", "new": "feature/cycle-15-tervezes"} not in d.get("pushed", []):
        problems.append(f"pushed: {d.get('pushed')}")
    if git(root, "ls-remote", "origin").stdout != remote_before:
        problems.append("the script pushed")
    return done(ctx, problems)


def _crn_insert_twice(ctx):
    """A new insertion while `13_priority` runs → the new `13_priority`, the old `14_priority`, the
    original `15`; it does not call a plugin (the cleanup belongs to `after_validate`); after the first insertion
    the planning branch opened from the main branch carries the full log, with a shifted roadmap; the new branch's roadmap and
    log are the running branch's version; during the merges there is no conflict on the log and the roadmap."""
    root = project(ctx, conventions(),
                   files={"specs/roadmap.md": RN_ROADMAP.split("## Cycle 14")[0].rstrip() + "\n"})
    _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 05-analyze"], code=True)
    problems = []
    r, d = _rn(ctx, root, "--insert", "elso")
    if r.returncode != 0:
        return done(ctx, [f"first: rc={r.returncode} {d.get('stopped') or (r.stdout + r.stderr)[-300:]}"])
    p1 = root / "specs/cycle-13_priority_elso"
    rm = (root / "specs/roadmap.md").read_text(encoding="utf-8")
    (root / "specs/roadmap.md").write_text(rm.replace("## Cycle 14 — Fut", "## Cycle 13 — Első (priority)\n\n## Cycle 14 — Fut"),
                                           encoding="utf-8")
    (p1 / "cycle-design-input.md").write_text("# Bemenet\n\n**Felfüggesztett ciklus:** `cycle-14-fut`\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: add-cycle-before-current")
    (root / "src").mkdir(exist_ok=True)
    (root / "src/p1.py").write_text("y = 1\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: T001 - első")
    git(root, "switch", "-q", "main")
    _rn_cycle(root, "feature/cycle-15-uj", "cycle-15-uj", ["cycle-15: 01-cycles"])
    git(root, "switch", "-q", "feature/cycle-15-uj")
    (root / "specs/roadmap.md").write_text((root / "specs/roadmap.md").read_text(encoding="utf-8") + "\n## Cycle 15 — Új\n",
                                           encoding="utf-8")
    git(root, "commit", "-q", "-am", "cycle-15: 01-cycles roadmap")
    git(root, "switch", "-q", "feature/cycle-13_priority_elso")
    r, d = _rn(ctx, root, "--insert", "masodik")
    if r.returncode != 0:
        return done(ctx, [f"second: rc={r.returncode} {d.get('stopped') or (r.stdout + r.stderr)[-300:]}"])
    br = _branches(root)
    want = {"feature/cycle-13_priority_masodik", "feature/cycle-14_priority_elso", "feature/cycle-15-fut", "feature/cycle-16-uj"}
    if not want <= br:
        problems.append(f"branches: {sorted(br)}")
    if "forget" in r.stdout or "Sonar" in r.stdout:
        problems.append(f"the renumbering called a plugin — {r.stdout[-300:]}")
    run_rm = _show(root, "feature/cycle-14_priority_elso", "specs/roadmap.md")
    run_log = _show(root, "feature/cycle-14_priority_elso", "specs/renumber-log.md") or ""
    if len(cycle_rows(run_log)) != 2:
        problems.append(f"the running branch's log: {run_log!r}")
    for b in ("feature/cycle-15-fut", "feature/cycle-16-uj"):
        if _show(root, b, "specs/renumber-log.md") != run_log:
            problems.append(f"{b}: the log is not the full series")
    plan_rm = _show(root, "feature/cycle-16-uj", "specs/roadmap.md")
    if _heads(plan_rm) != ["Cycle 12", "Cycle 15", "Cycle 16"]:
        problems.append(f"the planning branch's roadmap: {_heads(plan_rm)}")
    inp = _show(root, "feature/cycle-14_priority_elso", "specs/cycle-14_priority_elso/cycle-design-input.md") or ""
    if "cycle-15-fut" not in inp:
        problems.append(f"the suspended cycle's field did not shift: {inp!r}")
    if (root / "specs/roadmap.md").read_text(encoding="utf-8") != run_rm or \
            (root / "specs/renumber-log.md").read_text(encoding="utf-8") != run_log:
        problems.append("the new branch's roadmap / log is not the running branch's")
    # the second cycle moved ahead merges; then the planning branch brings in the main branch
    rm = (root / "specs/roadmap.md").read_text(encoding="utf-8")
    (root / "specs/roadmap.md").write_text(rm.replace("## Cycle 14 — Első", "## Cycle 13 — Második (priority) ✅\n\n## Cycle 14 — Első"),
                                           encoding="utf-8")
    (root / "specs/cycle-13_priority_masodik/cycle-design-input.md").write_text("# B\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: add-cycle-before-current")
    git(root, "switch", "-q", "main")
    m = git(root, "merge", "-q", "--no-ff", "-m", "merge 13p", "feature/cycle-13_priority_masodik")
    if m.returncode != 0:
        problems.append(f"merging the second cycle moved ahead: {m.stdout}{m.stderr}")
    git(root, "switch", "-q", "feature/cycle-16-uj")
    m = git(root, "merge", "-q", "--no-edit", "main")
    if m.returncode != 0:
        unmerged = git(root, "diff", "--name-only", "--diff-filter=U").stdout.split()
        if unmerged != ["specs/roadmap.md"]:
            problems.append(f"the planning branch's sync: conflicting files {unmerged}")
        rr = script(ctx, "roadmap-merge.py", cwd=root)
        if rr.returncode != 0:
            problems.append(f"roadmap-merge: rc={rr.returncode} {(rr.stdout + rr.stderr)[-300:]}")
    heads = _heads((root / "specs/roadmap.md").read_text(encoding="utf-8"))
    if heads != ["Cycle 12", "Cycle 13", "Cycle 14", "Cycle 15", "Cycle 16"]:
        problems.append(f"the roadmap after the sync: {heads}")
    return done(ctx, problems)


def cycle_rows(text):
    return [l for l in (text or "").splitlines() if re.match(r"^\|\s*\d+\s*\|", l)]


def _crn_stops(ctx):
    """A stop without change: an open bug-fix cycle before it, a running one with a sub-number, a running one at the
    cycle's end (`08-doc-sync`), a dirty working tree (the dry run and `--check-running` name it, without a stop); a
    plugin's self-hiding folder is no stop; the cycle in a worktree is processed in the worktree."""
    problems = []

    def frozen(root):
        return git(root, "for-each-ref", "--format=%(refname) %(objectname)").stdout

    def case(label, prep, needle):
        sub = ctx.workdir / label
        sub.mkdir()
        root = project(_Sub(ctx, sub), conventions(), files={"specs/roadmap.md": RN_ROADMAP})
        prep(root)
        before = frozen(root)
        r, d = _rn(ctx, root, "--insert", "x")
        if r.returncode != 1 or needle not in (d.get("stopped") or "") or frozen(root) != before:
            problems.append(f"{label}: rc={r.returncode} {d.get('stopped') or (r.stdout + r.stderr)[-200:]}")

    case("bugfix", lambda root: (_rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 05-analyze"], code=True),
                                 _rn_cycle(root, "feature/cycle-12.1_bugfix_y", "cycle-12.1_bugfix_y", ["cycle-12.1: report-bug"])),
         "cycle-12.1_bugfix_y")

    def sub_running(root):
        _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 05-analyze"])
        git(root, "switch", "-q", "feature/cycle-13-fut")
        (root / "specs/cycle-13-fut/suspended.md").write_text("# F\n\n**Hibajavító ciklus:** `cycle-12.1_bugfix_y`\n", encoding="utf-8")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: suspended (report-bug)")
        git(root, "switch", "-q", "main")
        _rn_cycle(root, "feature/cycle-12.1_bugfix_y", "cycle-12.1_bugfix_y", ["cycle-12.1: report-bug"], code=True)
    case("alsorszam", sub_running, "alsorszámos")
    case("ciklusveg", lambda root: _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut",
                                             ["cycle-13: 05-analyze", "cycle-13: 08-doc-sync"], code=True), "08-doc-sync")

    def dirty(root):
        _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 05-analyze"], code=True)
        (root / "conventions.md").write_text((root / "conventions.md").read_text(encoding="utf-8") + "\nx\n", encoding="utf-8")
    case("piszkos", dirty, "nem tiszta")
    # the dry run and the entry (`--check-running`) do not stop on uncommitted work: they name it (the skill offers
    # the commit before the renumbering — adam-demo: the entry stopped, the commit was never offered)
    sub = ctx.workdir / "proba"
    sub.mkdir()
    root = project(_Sub(ctx, sub), conventions(), files={"specs/roadmap.md": RN_ROADMAP})
    dirty(root)
    (root / "uj.txt").write_text("x\n", encoding="utf-8")
    r, d = _rn(ctx, root, "--insert", "x", "--dry-run")
    if r.returncode != 0 or not {"conventions.md", "uj.txt"} <= set(d.get("uncommitted") or []):
        problems.append(f"dry run with uncommitted work: rc={r.returncode} {d.get('uncommitted')} {d.get('stopped')}")
    r = script(ctx, "cycle-renumber.py", "--check-running", cwd=root)
    expect(r, 0, "conventions.md", problems=problems, label="check-running with uncommitted work")
    # a plugin's self-hiding folder (the docbridge `pages/`, `.gitignore` = `*`) is a run product: no stop (like
    # `test-report/`, the orphan cleanup of the new branch may delete it — the page is read again at the next anchor)
    sub = ctx.workdir / "rejtett"
    sub.mkdir()
    root = project(_Sub(ctx, sub), conventions(), files={"specs/roadmap.md": RN_ROADMAP})
    _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 05-analyze"], code=True)
    git(root, "switch", "-q", "feature/cycle-13-fut")
    pages = root / "specs/cycle-13-fut/plugins/cycle_open_sources/attempt-01/02-docbridge-design-input/pages"
    pages.mkdir(parents=True)
    (pages / ".gitignore").write_text("*\n", encoding="utf-8")
    (pages / "LLD.md").write_text("# LLD\n", encoding="utf-8")
    r, d = _rn(ctx, root, "--insert", "x")
    if r.returncode != 0:
        problems.append(f"self-hiding pages/: rc={r.returncode} {d.get('stopped') or (r.stdout + r.stderr)[-200:]}")
    # the cycle in a worktree: the script renumbers in the worktree
    sub = ctx.workdir / "munkafa"
    sub.mkdir()
    root = project(_Sub(ctx, sub), conventions(), files={"specs/roadmap.md": RN_ROADMAP})
    _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 05-analyze"], code=True)
    wt = sub / "wt13"
    git(root, "worktree", "add", "-q", str(wt), "feature/cycle-13-fut")
    r, d = _rn(ctx, root, "--insert", "x")
    if r.returncode != 0 or not (wt / "specs/cycle-14-fut").is_dir() or str(wt) not in " ".join(d.get("worktrees", [])):
        problems.append(f"worktree: rc={r.returncode} {d.get('worktrees')} {(d.get('stopped') or r.stderr)[-200:]}")
    if git(wt, "symbolic-ref", "--short", "HEAD").stdout.strip() != "feature/cycle-14-fut":
        problems.append("worktree: the branch was not renamed")
    return done(ctx, problems)


class _Sub:
    """A `ctx` with another working folder (several throwaway projects in one case)."""

    def __init__(self, ctx, workdir):
        self._ctx, self.workdir = ctx, workdir

    def __getattr__(self, name):
        return getattr(self._ctx, name)


def _crn_guards_and_titles(ctx):
    """The guards stop BEFORE anything moves: `--flow quick-flow` with no closed full cycle yet (no
    `docs-generated/system-overview.md`), and an open external review of a cycle that would move (its digest on the
    review branch, `Várakozik`). After an insertion the title of the moved folder's documents carries the new number,
    while a quoted text of the roadmap (an LLD chapter title) and a one-digit numbering stay; the commit before the
    suspension (`report-bug-presuspend`) takes the tracked code too."""
    problems = []

    def frozen(root):
        return git(root, "for-each-ref", "--format=%(refname) %(objectname)").stdout

    # 1. the first cycle: quick-flow before it is refused, nothing moves
    sub = ctx.workdir / "first"
    sub.mkdir()
    root = project(_Sub(ctx, sub), conventions(), files={"specs/roadmap.md": RN_ROADMAP})
    _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 05-analyze"], code=True)
    before = frozen(root)
    r, d = _rn(ctx, root, "--insert", "x", "--flow", "quick-flow")
    if r.returncode != 1 or "system-overview.md" not in (d.get("stopped") or "") or frozen(root) != before:
        problems.append(f"first cycle: rc={r.returncode} {d.get('stopped') or (r.stdout + r.stderr)[-200:]}")
    _overview(root)
    r, d = _rn(ctx, root, "--insert", "x", "--flow", "quick-flow", "--dry-run")
    if r.returncode != 0 or not str(d.get("new_folder", "")).endswith("cycle-13_priority_quick-flow_x"):
        problems.append(f"after a full cycle: rc={r.returncode} {d.get('stopped') or (r.stdout + r.stderr)[-200:]}")

    # 2. an open external review on the running cycle's review branch
    sub = ctx.workdir / "review"
    sub.mkdir()
    root = project(_Sub(ctx, sub), conventions(), files={"specs/roadmap.md": RN_ROADMAP})
    _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 05-analyze"], code=True)
    git(root, "switch", "-q", "-c", "feature/cycle-13-fut--review-02", "feature/cycle-13-fut")
    d13 = root / "specs/cycle-13-fut"
    d13.mkdir(parents=True, exist_ok=True)
    (d13 / "spec-pr-result-7.md").write_text(
        "# PR review eredménye — PR #7 (spec)\n\n**Státusz:** Várakozik\n**PR:** https://example.test/pr/7 (#7)\n"
        "**Tárgy:** spec\n**Célfázis:** 02\n**Review-ág:** `feature/cycle-13-fut--review-02`\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: 02-review (PR #7)")
    git(root, "switch", "-q", "main")
    before = frozen(root)
    r, d = _rn(ctx, root, "--insert", "x")
    if r.returncode != 1 or "PR #7" not in (d.get("stopped") or "") or frozen(root) != before:
        problems.append(f"open review: rc={r.returncode} {d.get('stopped') or (r.stdout + r.stderr)[-200:]}")
    git(root, "switch", "-q", "feature/cycle-13-fut--review-02")
    (d13 / "spec-pr-result-7.md").write_text((d13 / "spec-pr-result-7.md").read_text(encoding="utf-8")
                                      .replace("Várakozik", "Elfogadva"), encoding="utf-8")
    git(root, "commit", "-q", "-am", "cycle-13: accepted")
    git(root, "switch", "-q", "main")
    r, d = _rn(ctx, root, "--insert", "x", "--dry-run")
    if r.returncode != 0:
        problems.append(f"accepted review: rc={r.returncode} {d.get('stopped') or (r.stdout + r.stderr)[-200:]}")

    # 3. titles and the roadmap's quoted text; the commit before the suspension
    sub = ctx.workdir / "titles"
    sub.mkdir()
    rm = RN_ROADMAP.replace("- y\n", '- y\n\n**Tervezési bemenet:** `docs/LLD.md`, "Cycle 13 — Core", a cycle-1 forgatókönyv\n'
                            "\nA sorrend szabad: cycles 13 and 14.\n")
    root = project(_Sub(ctx, sub), conventions(), files={"specs/roadmap.md": rm})
    _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 05-analyze"], code=True)
    git(root, "switch", "-q", "feature/cycle-13-fut")
    (root / "specs/cycle-13-fut/spec.md").write_text("# Cycle 13: fut\n\nA Cycle 14 előtt.\n", encoding="utf-8")
    (root / "specs/cycle-13-fut/plan.md").write_text("# Cycle 13: fut — Terv\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: 03a-plan")
    (root / "src/cycle-13-fut.py").write_text("x = 2\n", encoding="utf-8")
    r = script(ctx, "phase-commit.py", "--phase", "report-bug-presuspend", "--cycle", "specs/cycle-13-fut",
               "--message", "cycle-13: 06-implement — felfüggesztés előtt", cwd=root)
    left = git(root, "status", "--porcelain", "--untracked-files=no").stdout.strip()
    if r.returncode != 0 or left:
        problems.append(f"presuspend: rc={r.returncode} left={left!r} {(r.stdout + r.stderr)[-200:]}")
    git(root, "switch", "-q", "main")
    r, d = _rn(ctx, root, "--insert", "x")
    if r.returncode != 0:
        return done(ctx, problems + [f"titles: rc={r.returncode} {d.get('stopped') or (r.stdout + r.stderr)[-300:]}"])
    spec = _show(root, "feature/cycle-14-fut", "specs/cycle-14-fut/spec.md") or ""
    plan = _show(root, "feature/cycle-14-fut", "specs/cycle-14-fut/plan.md") or ""
    if not spec.startswith("# Cycle 14: fut") or "A Cycle 14 előtt." not in spec or not plan.startswith("# Cycle 14: fut"):
        problems.append(f"titles: {spec[:60]!r} {plan[:40]!r}")
    rmt = _show(root, "feature/cycle-14-fut", "specs/roadmap.md") or ""
    if "cycles 14 and 15" not in rmt:
        problems.append(f"the plural list did not renumber: {rmt[-200:]!r}")
    if '"Cycle 13 — Core"' not in rmt or "a cycle-1 forgatókönyv" not in rmt:
        problems.append(f"the roadmap's quoted text moved: {rmt[-200:]!r}")
    return done(ctx, problems)


def _crn_running_cycle(ctx):
    """The running cycle: next to the 13 standing in `06` (it committed code) and a 14 opened in a planning window
    the 13 — both shift; if the band is empty and `HEAD` is on the main branch, two active cycles → stop."""
    problems = []
    root = _rn_repo(ctx)
    _rn_cycle(root, "feature/cycle-14-terv", "cycle-14-terv", ["cycle-14: 02-spec"])
    r, d = _rn(ctx, root, "--insert", "x", "--dry-run")
    shifts = [(s["from_folder"], s["to_folder"]) for s in d.get("shifts", [])]
    if r.returncode != 0 or (d.get("running") or {}).get("folder") != "specs/cycle-13-fut" \
            or shifts != [("cycle-14-terv", "cycle-15-terv"), ("cycle-13-fut", "cycle-14-fut")]:
        problems.append(f"in the band: rc={r.returncode} {d.get('running')} {shifts} {d.get('stopped')}")
    sub = ctx.workdir / "ures"
    sub.mkdir()
    root2 = project(_Sub(ctx, sub), conventions(), files={"specs/roadmap.md": RN_ROADMAP})
    _rn_cycle(root2, "feature/cycle-13-a", "cycle-13-a", ["cycle-13: 02-spec"])
    _rn_cycle(root2, "feature/cycle-14-b", "cycle-14-b", ["cycle-14: 02-spec"])
    r, d = _rn(ctx, root2, "--insert", "x", "--dry-run")
    if r.returncode != 1 or "feature/cycle-13-a" not in (d.get("stopped") or ""):
        problems.append(f"empty band, two active: rc={r.returncode} {d.get('stopped')}")
    return done(ctx, problems)


def _crn_before_planning(ctx):
    """E9 (L40-D9): a priority cycle before a running cycle that has no `plan.md` yet — at the end of `02` (the spec
    committed, ready) and in the middle of `02` (the spec a draft, uncommitted), with the full flow and the quick-flow,
    with the training scripts: the 2.7 steps (`--check-running`, `--dry-run`, the pre-suspend commit, the insertion,
    the closing commit) all `exit 0`; the check and the dry run print the running cycle's documents, `plan.md` as
    "not there yet — no obstacle" (`running.docs`: `status` null)."""
    problems = []
    tools = _ta_tools(ctx, True)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    for mid in (False, True):
        for quick in (False, True):
            tag = ("mid-02" if mid else "end-02") + ("/quick-flow" if quick else "/full")
            sub = ctx.workdir / tag.replace("/", "-")
            sub.mkdir()
            root = project(_Sub(ctx, sub), conventions(), files={
                "specs/roadmap.md": RN_ROADMAP.split("## Cycle 14")[0],
                "docs-generated/system-overview.md": "# System overview\n"})
            run = lambda name, *a: ctx.run([sys.executable, str(tools / name), *a], cwd=root, env=env,  # noqa: E731
                                           stdin_devnull=True, timeout=120)
            git(root, "switch", "-q", "-c", "feature/cycle-13-fut")
            d = root / "specs" / "cycle-13-fut"
            d.mkdir(parents=True)
            status = "Piszkozat" if mid else "Tervezésre kész"
            (d / "spec.md").write_text(f"# Spec\n\n**Státusz:** `{'Piszkozat' if mid else status}`\n\nx\n",
                                       encoding="utf-8")
            git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: 02-spec")
            if mid:
                (d / "spec.md").write_text("# Spec\n\n**Státusz:** `Piszkozat`\n\nx\ny\n", encoding="utf-8")
            flow = ["--flow", "quick-flow"] if quick else []
            steps = []
            r = run("cycle-renumber.py", "--check-running")
            text = r.stdout + r.stderr
            steps.append(("check-running", r, "plan.md" in text and ("nem akadály" in text or "no obstacle" in text)))
            r = run("cycle-renumber.py", "--insert", "hotfix", *flow, "--dry-run", "--json")
            try:
                docs = {x["doc"]: x["status"] for x in json.loads(r.stdout)["running"]["docs"]}
            except (ValueError, KeyError, TypeError):
                docs = {}
            steps.append(("dry-run", r, docs.get("plan.md", "missing") is None and docs.get("spec.md") == status))
            r = run("cycle-renumber.py", "--insert", "hotfix", *flow, "--dry-run")
            text = r.stdout + r.stderr
            steps.append(("dry-run text", r, "plan.md" in text and ("nem akadály" in text or "no obstacle" in text)))
            if mid:
                r = run("phase-commit.py", "--phase", "report-bug-presuspend", "--cycle", "specs/cycle-13-fut",
                        "--message", "cycle-13: 02-spec — felfüggesztés előtt")
                steps.append(("pre-suspend commit", r, True))
            r = run("cycle-renumber.py", "--insert", "hotfix", *flow, "--json")
            try:
                new = json.loads(r.stdout).get("new_folder") or ""
            except ValueError:
                new = ""
            steps.append(("insert", r, bool(new)))
            if new and r.returncode == 0:
                (root / new).mkdir(parents=True, exist_ok=True)
                (root / new / "cycle-design-input.md").write_text("# Input\n\nhotfix\n", encoding="utf-8")
                r = run("phase-commit.py", "--phase", "add-cycle-before-current", "--cycle", new, "--no-close")
                steps.append(("closing commit", r, True))
            for name, r, ok in steps:
                if r.returncode != 0 or not ok:
                    problems.append(f"{tag} {name}: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-300:]}")
                    break
    return done(ctx, problems)


def _rmerge_renumbered(ctx):
    """The three versions of the sync after renumbering: the common ancestor with the old numbering, the cycle branch and the main branch
    with the log (on the main branch with the closed section of the cycle moved ahead) → without conflict, by number."""
    log = ("# N\n\n| # | Dátum | Beszúrt ciklus | Küszöb | Átnevezett mappák | Átnevezett ágak |\n|---|---|---|---|---|---|\n"
           "| 1 | 2026-10-29 | `cycle-13_priority_p` | `13` | `cycle-13-a` → `cycle-14-a` | — |\n")
    base = "# Roadmap\n\n## Cycle 12 — A ✅\n\n- x\n\n## Cycle 13 — Fut\n\n- [ ] y\n"
    ours = "# Roadmap\n\n## Cycle 12 — A ✅\n\n- x\n\n## Cycle 14 — Fut\n\n- [x] y\n"
    theirs = ("# Roadmap\n\n## Cycle 12 — A ✅\n\n- x\n\n## Cycle 13 — P (priority) ✅\n\n- z\n\n"
              "## Cycle 14 — Fut\n\n- [ ] y\n")
    d = ctx.workdir
    for name, text in (("b.md", base), ("o.md", ours), ("t.md", theirs), ("ol.md", log), ("tl.md", log), ("bl.md", "")):
        (d / name).write_text(text, encoding="utf-8")
    r = script(ctx, "roadmap-merge.py", "--base", "b.md", "--ours", "o.md", "--theirs", "t.md", "--out", "out.md",
               "--base-log", "bl.md", "--ours-log", "ol.md", "--theirs-log", "tl.md", cwd=d)
    text = (d / "out.md").read_text(encoding="utf-8") if (d / "out.md").is_file() else ""
    ok = r.returncode == 0 and _heads(text) == ["Cycle 12", "Cycle 13", "Cycle 14"] and "- [x] y" in text
    return done(ctx, [] if ok else [f"rc={r.returncode} {_heads(text)} — {(r.stderr or '')[-300:]}"])


def _rn_manual(root, old, new, extra_branch=None):
    """Manual renumbering on a branch: `git mv`, the log's row, the `renumber` commit."""
    git(root, "mv", f"specs/{old}", f"specs/{new}")
    (root / "specs/renumber-log.md").write_text(
        "# N\n\n| # | Dátum | Beszúrt ciklus | Küszöb | Átnevezett mappák | Átnevezett ágak |\n|---|---|---|---|---|---|\n"
        f"| 1 | 2026-10-29 | `cycle-13_priority_p` | `13` | `{old}` → `{new}` | — |\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", f"cycle-14: renumber (cycle-13 → cycle-14)")


def _wsc_renumbered_base(ctx):
    """The base of the planning mode after renumbering is the commit with the old number (`cycle-13: 03a-code-plan`) — not the
    `renumber` commit, and not a commit with the same number that does not touch the cycle's folder; the `renumber`
    commit (renaming the folder, the log) is not a write outside the folder."""
    root = project(ctx, conventions(), files={"specs/roadmap.md": RN_ROADMAP}, branch="feature/cycle-13-a")
    d = root / "specs/cycle-13-a"
    d.mkdir(parents=True)
    for subj in ("cycle-13: 02-spec", "cycle-13: 03a-code-plan"):
        (d / "spec.md").write_text(subj + "\n", encoding="utf-8")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", subj)
    _rn_manual(root, "cycle-13-a", "cycle-14-a")
    git(root, "branch", "-m", "feature/cycle-14-a")
    (root / "notes.txt").write_text("x\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: 03b-test-plan")
    git(root, "rm", "-q", "notes.txt"); git(root, "commit", "-q", "-m", "takarítás")
    (root / "specs/cycle-14-a/plan.md").write_text("# P\n", encoding="utf-8")
    r = script(ctx, "write-scope-check.py", "specs/cycle-14-a", "--phase", "03b", cwd=root)
    problems = []
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode != 0 or "03a-code-plan" not in out:
        problems.append(f"rc={r.returncode} — {out.strip()[-300:]}")
    return done(ctx, problems)


def _pr_renumbered_doc_sync(ctx):
    """The commit of `08` after renumbering: the one with the old number (`cycle-13: 08-doc-sync`) is found, the `08` commit
    with the same number of the cycle inserted before it is not."""
    root = project(ctx, conventions(), branch="feature/cycle-13-a")
    d = root / "specs/cycle-13-a"
    d.mkdir(parents=True)
    (d / "spec.md").write_text("x\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: 08-doc-sync")
    want = git(root, "rev-parse", "HEAD").stdout.strip()
    _rn_manual(root, "cycle-13-a", "cycle-14-a")
    p = root / "specs/cycle-13_priority_p"
    p.mkdir(parents=True)
    (p / "spec.md").write_text("p\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: 08-doc-sync")
    probe = ("import sys, importlib.util; from pathlib import Path; sys.path.insert(0, sys.argv[1])\n"
             "spec = importlib.util.spec_from_file_location('pr', Path(sys.argv[1]) / 'pr-round.py')\n"
             "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
             "print(m._last_doc_sync(Path('specs/cycle-14-a')))\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS)], cwd=root, stdin_devnull=True, timeout=60)
    return done(ctx, [] if r.stdout.strip() == want else [f"{r.stdout.strip()!r} (expected {want}) {r.stderr[-200:]}"])


def _cg_renumbered(ctx):
    """`contract-guard.py` reads the base after renumbering from the old folder: a rewritten DoD row shows."""
    root = project(ctx, conventions(), branch="feature/cycle-13-a")
    d = root / "specs/cycle-13-a"
    d.mkdir(parents=True)
    (d / "spec.md").write_text("# Spec\n\n## Definition of done\n\n- [ ] DoD-01 — régi szöveg\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: 05-analyze")
    base = git(root, "rev-parse", "HEAD").stdout.strip()
    _rn_manual(root, "cycle-13-a", "cycle-14-a")
    (root / "specs/cycle-14-a/spec.md").write_text("# Spec\n\n## Definition of done\n\n- [ ] DoD-01 — új szöveg\n",
                                                   encoding="utf-8")
    r = script(ctx, "contract-guard.py", "specs/cycle-14-a", "--base", base, cwd=root)
    out = (r.stdout or "") + (r.stderr or "")
    return done(ctx, [] if "DoD-01" in out else [f"rc={r.returncode} — {out.strip()[-300:]}"])


def _mac_suspension_priority(ctx):
    """The suspension from the `Előrevett ciklus` field: on the main branch the `13` (priority) is closed → `exit 0`;
    open → `exit 1`."""
    problems = []
    for closed, code in ((True, 0), (False, 1)):
        sub = ctx.workdir / f"p{code}"
        sub.mkdir()
        rm = "# Roadmap\n\n## Cycle 13 — P (priority)" + (" ✅" if closed else "") + "\n\n## Cycle 14 — Fut\n"
        root = project(_Sub(ctx, sub), conventions(), files={
            "specs/roadmap.md": rm,
            "specs/cycle-14-fut/suspended.md": "# Felfüggesztve\n\n**Előrevett ciklus:** `cycle-13_priority_p`\n"})
        r = script(ctx, "main-ahead-check.py", "--suspension", "specs/cycle-14-fut", cwd=root)
        expect(r, code, "cycle-13_priority_p", problems=problems, label=f"closed={closed}")
    return done(ctx, problems)


def _pcl_priority_resume(ctx):
    """The end of the cycle moved ahead (`09`): resuming the suspended 14 from the `Felfüggesztett ciklus` field of
    `cycle-design-input.md` — the sync command, the warning of the cycle moved ahead."""
    keys = _rs_keys()
    root = project(ctx, conventions(), files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 13 — P (priority) ✅\n\n## Cycle 14 — X\n"})
    git(root, "switch", "-q", "-c", "feature/cycle-14-x")
    s = root / "specs/cycle-14-x"
    s.mkdir(parents=True)
    (s / "spec.md").write_text("# Spec\n\n**Státusz:** Kész\n", encoding="utf-8")
    (s / "suspended.md").write_text("# F\n\n**Előrevett ciklus:** `cycle-13_priority_p`\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-14: renumber (cycle-13 → cycle-14)")
    git(root, "switch", "-q", "main"); git(root, "switch", "-q", "-c", "feature/cycle-13_priority_p")
    p = root / "specs/cycle-13_priority_p"
    p.mkdir(parents=True)
    (p / "cycle-design-input.md").write_text("# B\n\n**Felfüggesztett ciklus:** cycle-14-x · `feature/cycle-14-x` ág · "
                                             "02-write-spec\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: 09 - kész")
    git(root, "switch", "-q", "main")
    git(root, "merge", "-q", "--no-ff", "-m", "merge 13p", "feature/cycle-13_priority_p")
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", "specs/cycle-13_priority_p", cwd=root)
    problems = []
    expect(r, 0, "/as-synchronize input: @specs/cycle-14-x", keys["pc_resume_warn_priority"].split(" —")[0],
           "git switch feature/cycle-14-x", problems=problems, label="09")
    return done(ctx, problems)


def _co_priority_create(ctx):
    """`--create x --priority --before 13 --flow quick-flow` next to an active planning branch → `exit 0`,
    `cycle-13_priority_quick-flow_x` (the quick-flow guard does not catch it); `--before` without `--bugfix` and
    `--priority`, `--priority` without `--before` is `exit 2`."""
    root = project(ctx, conventions(), files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 12 — A ✅\n\n## Cycle 14 — Fut\n"})
    _rn_cycle(root, "feature/cycle-14-fut", "cycle-14-fut", ["cycle-14: 02-spec"])
    problems = []
    r, d = _co(ctx, root, "--create", "x", "--priority", "--before", "13", "--flow", "quick-flow")
    if r.returncode != 0 or d.get("folder") != "specs/cycle-13_priority_quick-flow_x" or not d.get("priority") \
            or "Cycle 14" not in str(d.get("roadmap_insert_before")):
        problems.append(f"priority: rc={r.returncode} {d}")
    git(root, "switch", "-q", "main")
    for args in (("--create", "y", "--before", "13"), ("--create", "y", "--priority")):
        r, d = _co(ctx, root, *args)
        if r.returncode != 2:
            problems.append(f"{args}: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_list_open_renamed_remote(ctx):
    """An old branch renamed in the log and still standing on the remote (`feature/cycle-13-a`) is not an open cycle."""
    root = project(ctx, conventions(), remote=True)
    _rn_cycle(root, "feature/cycle-13-a", "cycle-13-a", ["cycle-13: 02-spec"])
    git(root, "push", "-q", "origin", "feature/cycle-13-a")
    git(root, "switch", "-q", "feature/cycle-13-a")
    git(root, "mv", "specs/cycle-13-a", "specs/cycle-14-a")
    (root / "specs/renumber-log.md").write_text(
        "| 1 | 2026-10-29 | `cycle-13_priority_p` | `13` | `cycle-13-a` → `cycle-14-a` | "
        "`feature/cycle-13-a` → `feature/cycle-14-a` |\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-14: renumber (cycle-13 → cycle-14)")
    git(root, "branch", "-m", "feature/cycle-14-a")
    git(root, "switch", "-q", "main")
    r, d = _co(ctx, root, "--list-open")
    got = sorted(i["branch"] for i in d.get("open", []))
    return done(ctx, [] if r.returncode == 0 and got == ["feature/cycle-14-a"] else [f"rc={r.returncode} {got}"])



# ── a standalone trial of the `glab` stub (`tests/tools/glab`) ───────────────

def _glab_stub(ctx):
    """Every subcommand of the stub on a throwaway repository: `mr create` / `mr merge` without `--yes`
    stop, `mr list` filters, `GLAB_STUB_MERGE_STATUS` overrides, the note also comes from the standard
    input, the commit status accepts only a GitLab value (`failure` → 400), the merge lands on the remote
    target branch, an unknown subcommand is `exit 1`, and every call goes into the log."""
    problems = []
    root = ctx.workdir / "gl"
    root.mkdir(parents=True, exist_ok=True)
    bare = ctx.workdir / "gl.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    (root / "a.txt").write_text("a\n", encoding="utf-8")
    for args in (("init", "-q", "-b", "main"), ("add", "-A"), ("commit", "-q", "-m", "init"),
                 ("remote", "add", "origin", str(bare)), ("push", "-q", "origin", "main"),
                 ("switch", "-q", "-c", "feature/cycle-01-x")):
        git(root, *args)
    (root / "b.txt").write_text("b\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "b")
    git(root, "push", "-q", "origin", "feature/cycle-01-x")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    stub = str(ROOT / "tests" / "tools" / "glab")

    def gl(*argv, stdin=None, **extra):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GLAB_STUB")}
        env.update(GIT_ENV, **extra)
        return subprocess.run([stub, *argv], cwd=root, capture_output=True, text=True, env=env, input=stdin)

    def want(r, code, label, needle=None):
        if r.returncode != code:
            problems.append(f"{label}: rc={r.returncode} (expected {code}) — {(r.stdout + r.stderr)[-200:]}")
        elif needle and needle not in r.stdout + r.stderr:
            problems.append(f"{label}: not in the output: {needle!r} — {(r.stdout + r.stderr)[-200:]}")

    want(gl("auth", "status"), 0, "auth status")
    want(gl("auth", "status", GLAB_STUB_AUTH="fail"), 1, "auth status, not logged in", "No token found")
    mr = ("mr", "create", "--source-branch", "feature/cycle-01-x", "--target-branch", "main",
          "--title", "cycle-01: x", "--description", "leírás")
    want(gl(*mr), 1, "mr create without --yes", "would prompt")
    want(gl(*mr, "--yes"), 0, "mr create", "/-/merge_requests/1")
    r = gl("mr", "list", "--source-branch", "feature/cycle-01-x", "--target-branch", "main", "--all", "-F", "json")
    want(r, 0, "mr list")
    items = json.loads(r.stdout or "[]") if r.returncode == 0 else []
    if [m.get("iid") for m in items] != [1] or items[0].get("source_project_id") != items[0].get("project_id"):
        problems.append(f"mr list: expected one MR (iid 1, from its own project) — {items}")
    r = gl("mr", "list", "--source-branch", "mas-ag", "-F", "json")
    if r.returncode != 0 or json.loads(r.stdout or "null") != []:
        problems.append(f"mr list filter: expected an empty list — {r.stdout[-200:]}")
    r = gl("mr", "view", "feature/cycle-01-x", "-F", "json")
    view = json.loads(r.stdout) if r.returncode == 0 else {}
    if (view.get("state"), view.get("detailed_merge_status"), view.get("target_branch")) != ("opened", "mergeable", "main"):
        problems.append(f"mr view: {view}")
    r = gl("mr", "view", "1", "--output", "json", GLAB_STUB_MERGE_STATUS="not_approved")
    if r.returncode != 0 or json.loads(r.stdout).get("detailed_merge_status") != "not_approved":
        problems.append(f"mr view GLAB_STUB_MERGE_STATUS: {r.stdout[-200:]}")
    # the REST MR object (`09b` decides from this): `merge_status` stands here; on GitLab before 15.6
    # (`GLAB_STUB_GITLAB=14`, measured on 14.3) there is no `detailed_merge_status`, `mr view` gives it empty
    r = gl("api", "projects/:id/merge_requests/1")
    rest = json.loads(r.stdout) if r.returncode == 0 else {}
    if (rest.get("merge_status"), rest.get("detailed_merge_status"), rest.get("has_conflicts")) != \
            ("can_be_merged", "mergeable", False):
        problems.append(f"api merge_requests/1: {rest}")
    r = gl("api", "projects/:id/merge_requests/1", GLAB_STUB_GITLAB="14")
    rest = json.loads(r.stdout) if r.returncode == 0 else {}
    if "detailed_merge_status" in rest or rest.get("merge_status") != "can_be_merged":
        problems.append(f"api merge_requests/1, GitLab 14: {rest}")
    r = gl("mr", "view", "1", "-F", "json", GLAB_STUB_GITLAB="14")
    if r.returncode != 0 or json.loads(r.stdout).get("detailed_merge_status") != "" or \
            "merge_status" in json.loads(r.stdout):
        problems.append(f"mr view, GitLab 14: {r.stdout[-200:]}")
    want(gl("api", "projects/:id/merge_requests/99"), 1, "api merge_requests/99", "404")
    want(gl("mr", "note", "create", "1", stdin="a komment szövege\n"), 0, "mr note (stdin)")
    want(gl("mr", "note", "1", "-m", "rövid"), 0, "mr note -m")
    want(gl("api", "--method", "POST", f"projects/:id/statuses/{head}", "-f", "state=failure",
            "-f", "name=alespec/review-and-test-runner"), 1, "status failure", "400 Bad Request")
    want(gl("api", "--method", "POST", f"projects/:id/statuses/{head}", "-f", "state=success",
            "-f", "name=alespec/review-and-test-runner", "-f", "target_url=https://x/1",
            "-f", "description=zöld"), 0, "status success")
    r = gl("api", f"projects/:id/repository/commits/{head}/statuses")
    sts = json.loads(r.stdout) if r.returncode == 0 else []
    if [(s.get("name"), s.get("status")) for s in sts] != [("alespec/review-and-test-runner", "success")]:
        problems.append(f"api statuses GET: {sts}")
    want(gl("mr", "merge", "1", "--squash"), 1, "mr merge without --yes", "would prompt")
    want(gl("mr", "merge", "1", "--yes", "--squash", "--auto-merge=false"), 0, "mr merge", "Merged !1")
    files = subprocess.run(["git", "ls-tree", "--name-only", "main"], cwd=bare, capture_output=True,
                           text=True).stdout.split()
    if "b.txt" not in files:
        problems.append(f"mr merge: no b.txt on the remote main — {files}")
    want(gl("mr", "merge", "1", "--yes"), 1, "mr merge a second time", "no open merge request")
    want(gl("issue", "list"), 1, "unknown subcommand", "unsupported")
    st = json.loads(Path(str(bare) + ".glab-stub.json").read_text())
    if st["mrs"][0]["state"] != "merged" or \
            [n["body"] for n in st["notes"] if not n.get("system")] != ["a komment szövege\n", "rövid"]:
        problems.append(f"the state: {st['mrs']} {st['notes']}")
    log = Path(str(bare) + ".glab-stub.log").read_text()
    if "mr merge 1 --yes --squash --auto-merge=false" not in log or "auth status" not in log:
        problems.append(f"the log: {log[-300:]}")
    return done(ctx, problems)


# ── the GitLab branch of the CI entry points (with the `glab` stub) ───────────────────────────────

GLAB_STUB = ROOT / "tests" / "tools"


def _ci_env(path, **extra):
    """An environment without the runner's secrets and the provider markers (the GitLab runner's variables
    excepted too), with the given `PATH`."""
    drop = ("SONAR_", "AS_", "GH_STUB", "GLAB_STUB", "CI_", "GITLAB_", "GITHUB_", "TF_BUILD", "GH_TOKEN")
    env = {k: v for k, v in os.environ.items() if not k.startswith(drop)}
    env.update(GIT_ENV, PATH=path, **extra)
    return env


def _glab(root, path, *argv):
    return subprocess.run([str(GLAB_STUB / "glab"), *argv], cwd=root, capture_output=True, text=True,
                          env=dict(os.environ, **GIT_ENV, PATH=path))


def _gl_setup(ctx, problems, name, install_args=()):
    """The shared project of the GitLab cases: the centralized install, the `glab` and the `gh` stub at the
    front of `PATH`, an open MR in the `feature/cycle-01-x` → `main` direction. (root, PATH, the
    stub's state and log file)."""
    conv = _ce_conv("none — a felhasználó utasítása, 2026-10-14", "none") + MS.format(
        provider="GitLab", merge="merge commit")
    root, path = _ce_setup(ctx, problems, name, conv, "none", install_args=install_args)
    path = f"{GLAB_STUB}{os.pathsep}{path}"
    r = _glab(root, path, "mr", "create", "--source-branch", "feature/cycle-01-x", "--target-branch", "main",
              "--title", "cycle-01: x", "--description", "d", "--yes")
    if r.returncode != 0:
        problems.append(f"preparing the stub failed: mr create — {r.stderr[-200:]}")
    bare = ctx.workdir / f"{name}.git"
    return root, path, Path(str(bare) + ".glab-stub.json"), Path(str(bare) + ".glab-stub.log")


def _cst_gitlab_post(ctx):
    """The GitLab branch of `ci-status.sh`: the check mark lands on the SHA through `glab api` with the shared name,
    `failure` is `failed` on GitLab, `--query` maps it back (`failure`), `--only-if-missing` does not
    overwrite it; the provider is recognized from `GITLAB_CI` and from the hard-wired `CI_PROVIDER` too,
    the run's URL is `CI_PIPELINE_URL`."""
    problems = []
    root, path, state, _log = _gl_setup(ctx, problems, "cst-gl")
    head = git(root, "rev-parse", "HEAD").stdout.strip()

    def run(*args, **extra):
        return ctx.run(["bash", str(root / ".ci" / "ci-status.sh"), *args], cwd=root,
                       env=_ci_env(path, GITLAB_TOKEN="t0", **extra), stdin_devnull=True, timeout=120)

    expect(run("failure", "--sha", head, AS_PROVIDER="gitlab"), 0, "(gitlab)", problems=problems,
           label="failure write")
    r = run("--query", "--sha", head, AS_PROVIDER="gitlab")
    expect(r, 0, problems=problems, label="--query")
    if (r.stdout or "").strip() != "failure":
        problems.append(f"--query: expected `failure` — {(r.stdout or '').strip()!r}")
    expect(run("success", "--sha", head, "--only-if-missing", AS_PROVIDER="gitlab"), 0, "--only-if-missing",
           problems=problems, label="--only-if-missing")
    expect(run("success", "--sha", head, GITLAB_CI="true", CI_PIPELINE_URL="https://gl.example/p/1"), 0,
           "(gitlab)", problems=problems, label="GITLAB_CI")
    st = json.loads(state.read_text())["statuses"].get(head, [])
    got = [(s["name"], s["status"], s.get("target_url")) for s in st]
    want = [("alespec/review-and-test-runner", "success", "https://gl.example/p/1"),
            ("alespec/review-and-test-runner", "failed", None)]
    if got != want:
        problems.append(f"the stub's statuses: {got} (expected {want})")
    # the CI_PROVIDER hard-wired at install time — without a runner marker and AS_PROVIDER
    ci = root / ".ci" / "ci-status.sh"
    ci.write_text(ci.read_text(encoding="utf-8").replace('CI_PROVIDER=""', 'CI_PROVIDER="gitlab"', 1),
                  encoding="utf-8")
    expect(run("--query", "--sha", head), 0, "success", problems=problems, label="hard-wired CI_PROVIDER")
    return done(ctx, problems)


def _cst_gitlab_token(ctx):
    """The prerequisites of the GitLab branch of `ci-status.sh`: without `glab` and without a token (`glab`
    not logged in either) `exit 2`, the missing piece named; without a token but with a logged-in `glab`
    (the developer's machine) the check mark is out."""
    problems = []
    root, path, _state, _log = _gl_setup(ctx, problems, "cst-gl-tok")
    head = git(root, "rev-parse", "HEAD").stdout.strip()

    # `bash` with an absolute path: the PATH without `glab` removes the folder of `glab` (often `/usr/bin`)
    # as a whole, `bash` must not disappear there either
    bash = shutil.which("bash") or "bash"

    def run(p, **extra):
        return ctx.run([bash, str(root / ".ci" / "ci-status.sh"), "success", "--sha", head], cwd=root,
                       env=_ci_env(p, AS_PROVIDER="gitlab", **extra), stdin_devnull=True, timeout=120)

    # the real `glab` on the machine is left out too — only this way can its absence be measured
    no_glab = os.pathsep.join(d for d in path.split(os.pathsep) if d and not (Path(d) / "glab").exists())
    expect(run(no_glab, GITLAB_TOKEN="t0"), 2, "a `glab` CLI nem található", problems=problems, label="without glab")
    expect(run(path, GLAB_STUB_AUTH="fail"), 2, "GITLAB_TOKEN nincs beállítva", "write_repository",
           problems=problems, label="without a token")
    expect(run(path), 0, "(gitlab)", problems=problems, label="with a local login")
    return done(ctx, problems)


def _ci_gitlab_no_merge(ctx):
    """The GitLab pair of `no-merge`: with a green check mark out on the head SHA CE9 closes with `exit 0`
    with the „beolvasztás a PR-en az emberé” line — in the CI (`GITLAB_TOKEN`) and in the `--local` round (with
    the local `glab` login, without a token) —, there is no `mr merge` in the stub's log, the MR
    stays open."""
    problems = []
    root, path, state, log_file = _gl_setup(ctx, problems, "ci-gl")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _glab(root, path, "api", "--method", "POST", f"projects/:id/statuses/{head}", "-f", "state=success",
              "-f", "name=alespec/review-and-test-runner")
    if r.returncode != 0:
        problems.append(f"preparing the stub failed: api — {r.stderr[-200:]}")

    def run(*args, **extra):
        env = _ci_env(path, AS_HEAD_REF="feature/cycle-01-x", AS_BASE_REF="main", AS_PROVIDER="gitlab",
                      ANTHROPIC_API_KEY="t0", **extra)
        return ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), *args], cwd=root, env=env,
                       stdin_devnull=True, timeout=300)

    for label, args, extra, needle in (
            ("CI", (), {"GITLAB_TOKEN": "t0"}, "GITLAB_TOKEN"),
            ("--local", ("--local",), {"GLAB_STUB_MERGE_STATUS": "not_approved"}, "glab auth status")):
        r = run(*args, **extra)
        expect(r, 0, "CE9", "a beolvasztás a PR-en az emberé", needle, problems=problems, label=label)
        log = log_file.read_text() if log_file.exists() else ""
        if re.search(r"^mr merge\b", log, re.M):
            problems.append(f"{label}: `glab mr merge` in the stub's log — {log[-300:]}")
        mrs = json.loads(state.read_text())["mrs"]
        if not mrs or any(m.get("state") != "opened" for m in mrs):
            problems.append(f"{label}: the MR is not `opened` — {mrs}")
    return done(ctx, problems)


def _ci_gitlab_mr_comment(ctx):
    """The MR lookup and the MR comment (the script's functions loaded without `main`, with a
    `pr-round.py` stub): without `AS_PR_ID` `glab mr list` picks the open MR over an
    earlier, merged one; the comment goes out with the comment file's content
    (`glab mr note create`); on an MR opened from a fork it does not go out, its text goes into the log."""
    problems = []
    root, path, state, _log = _gl_setup(ctx, problems, "ci-gl-note")
    # an earlier, merged MR from the same branch — the open one is the newer (iid 2)
    st = json.loads(state.read_text())
    st["mrs"][0]["state"] = "merged"
    state.write_text(json.dumps(st))
    _glab(root, path, "mr", "create", "--source-branch", "feature/cycle-01-x", "--target-branch", "main",
          "--title", "cycle-01: x", "--description", "d", "--yes")
    fake = ctx.workdir / "fake-scripts"
    fake.mkdir(exist_ok=True)
    (fake / "pr-round.py").write_text(
        "import sys\nout = sys.argv[sys.argv.index('--out') + 1]\n"
        "open(out, 'w', encoding='utf-8').write('a kör összefoglalója\\n')\n", encoding="utf-8")
    script = root / ".ci" / "ci-run-review-merge.sh"
    body = script.read_text(encoding="utf-8")
    lib = ctx.workdir / "rm-lib.sh"
    lib.write_text(body[:body.rindex('main "$@"')], encoding="utf-8")
    probe = (f'source "{lib}"; SCRIPT_DIR="{fake}"; PYTHON_BIN=python3; SCRATCH="$(mktemp -d)"; '
             'PROVIDER=gitlab; HEAD_REF=feature/cycle-01-x; BASE=main; CYCLE=specs/cycle-01-x; '
             'PRE_VALIDATE_SHA=x; SKIPPED=0; FORK="$1"; echo "pr=$(resolve_pr)"; pr_comment')
    for fork in ("0", "1"):
        r = ctx.run(["bash", "-c", probe, "probe", fork], cwd=root, env=_ci_env(path, GITLAB_TOKEN="t0"),
                    stdin_devnull=True, timeout=120)
        text = (r.stdout or "") + (r.stderr or "")
        if "pr=2" not in text:
            problems.append(f"fork={fork}: the MR lookup did not give the open MR — {text[-300:]}")
        notes = json.loads(state.read_text())["notes"]
        if fork == "0":
            expect(r, 0, "MR-komment a !2 merge requesten", problems=problems, label="comment")
            if [{k: n.get(k) for k in ("mr", "body")} for n in notes] != [{"mr": 2, "body": "a kör összefoglalója\n"}]:
                problems.append(f"comment: the stub's notes {notes}")
        else:
            expect(r, 0, "forkból nyitott PR", "| a kör összefoglalója", problems=problems, label="fork")
            if len(notes) != 1:
                problems.append(f"fork: a new note went out — {notes}")
    return done(ctx, problems)


def _ci_gitlab_ci_inputs(ctx):
    """The GitLab runner's inputs: without `AS_*` the `GITLAB_CI` and the `CI_MERGE_REQUEST_*` variables
    give the provider, the source and the target branch (the plan's line); a different identifier of the source
    and the target project is a forked MR."""
    problems = []
    root, path, _state, _log = _gl_setup(ctx, problems, "ci-gl-in")
    base = dict(GITLAB_CI="true", GITLAB_TOKEN="t0", ANTHROPIC_API_KEY="t0", AS_PR_ID="",
                CI_MERGE_REQUEST_SOURCE_BRANCH_NAME="feature/cycle-01-x",
                CI_MERGE_REQUEST_TARGET_BRANCH_NAME="main", CI_MERGE_REQUEST_IID="1",
                CI_MERGE_REQUEST_PROJECT_ID="1001")

    def run(**extra):
        return ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), "--dry-run"], cwd=root,
                       env=_ci_env(path, **dict(base, **extra)), stdin_devnull=True, timeout=300)

    plan = "forrás-ág: feature/cycle-01-x · cél-ág: main · szolgáltató: gitlab"
    r = run(CI_MERGE_REQUEST_SOURCE_PROJECT_ID="1001")
    expect(r, 0, plan, problems=problems, label="own project")
    if "forkos PR" in (r.stdout or "") + (r.stderr or ""):
        problems.append("own project: looks forked")
    expect(run(CI_MERGE_REQUEST_SOURCE_PROJECT_ID="2002"), 0, plan, "forkos PR", problems=problems, label="fork")
    return done(ctx, problems)


def _ci_local_gitlab(ctx, name, target):
    """Hard-wired `CI_PROVIDER="gitlab"` (the installer's `--git-provider gitlab`), the `gh` stub also
    on `PATH`, without `AS_PROVIDER` and a target branch: the plan of `--local --dry-run`."""
    problems = []
    root, path, state, _log = _gl_setup(ctx, problems, name, install_args=("--git-provider", "gitlab"))
    if target != "main":
        st = json.loads(state.read_text())
        st["mrs"][0]["target_branch"] = target
        state.write_text(json.dumps(st))
    env = _ci_env(path, ANTHROPIC_API_KEY="t0")
    r = ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), "--local", "--dry-run"], cwd=root, env=env,
                stdin_devnull=True, timeout=300)
    gh_log = Path(str(ctx.workdir / f"{name}.git") + ".gh-stub.log")
    return problems, r, gh_log


def _ci_local_provider(ctx):
    """The provider of `--local`: with a hard-wired `CI_PROVIDER="gitlab"` the `gh` on the machine does not
    set it to GitHub either — `gitlab` in the plan's line, and nobody called the `gh` stub."""
    problems, r, gh_log = _ci_local_gitlab(ctx, "ci-lp", "main")
    expect(r, 0, "szolgáltató: gitlab", "glab auth status", problems=problems, label="--local")
    if gh_log.exists() and gh_log.read_text().strip():
        problems.append(f"the `gh` stub was called: {gh_log.read_text()[-200:]}")
    return done(ctx, problems)


def _ci_gitlab_local_base(ctx):
    """The target branch of `--local` on GitLab comes from the MR (`glab mr view … -F json` → `target_branch`),
    not from `origin/HEAD` — `gh` is on `PATH`, but the resolution order belongs to the provider."""
    problems, r, _gh_log = _ci_local_gitlab(ctx, "ci-lb", "release")
    expect(r, 0, "cél-ág: release · szolgáltató: gitlab", problems=problems, label="--local")
    return done(ctx, problems)


def _ci_github_compare(ctx):
    """GitHub does not break: the same `--local --dry-run` run with `CI_PROVIDER=""` (an install without a
    provider) and with `CI_PROVIDER="github"` gives the same step sequence."""
    problems = []
    outs = {}
    for label, args in (("empty", ()), ("github", ("--git-provider", "github"))):
        conv = _ce_conv("none — a felhasználó utasítása, 2026-10-14", "none") + MS.format(
            provider="GitHub", merge="merge commit")
        name = "cmp-" + ("e" if not args else "g")
        root, path = _ce_setup(ctx, problems, name, conv, "none", install_args=args)
        path = f"{GLAB_STUB}{os.pathsep}{path}"
        subprocess.run([str(GLAB_STUB / "gh"), "pr", "create", "--base", "main", "--head", "feature/cycle-01-x",
                        "--title", "t", "--body", "b"], cwd=root, capture_output=True, text=True,
                       env=dict(os.environ, **GIT_ENV, PATH=path))
        r = ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), "--local", "--dry-run"], cwd=root,
                    env=_ci_env(path, ANTHROPIC_API_KEY="t0"), stdin_devnull=True, timeout=300)
        expect(r, 0, "szolgáltató: github", problems=problems, label=label)
        text = ((r.stdout or "") + (r.stderr or "")).replace(str(root), "<proj>").replace(name, "<n>")
        outs[label] = re.sub(r"\b[0-9a-f]{7,40}\b", "<sha>", text)
    if outs.get("empty") != outs.get("github"):
        problems.append("the step sequences of the two runs differ: " + " | ".join(
            line for line in outs.get("github", "").splitlines() if line not in outs.get("empty", ""))[:300])
    return done(ctx, problems)


def _cis_pr_exists_provider(ctx):
    """The gate of `as-create-pr` (the PR exists) per the provider: on GitLab `glab`, on GitHub
    `gh` decides, even if both CLIs are on `PATH`; the hard-wired `CI_PROVIDER` is a
    provider too; with an unrecognizable provider today's order (`gh` first)."""
    from . import layout
    from .matrix import Combo
    problems = []
    root = project(ctx, conventions(), cycle="cycle-01-x", files={"specs/cycle-01-x/plan.md": "# Terv\n"},
                   branch="feature/cycle-01-x")
    res = layout.install(Combo("claude", "hu", "hu"), root,
                         extra_args=["--sdd-mode", "centralized", "--ci-agent", "command",
                                     "--ci-agent-command", "true {prompt}"])
    if res.returncode != 0:
        problems.append(f"the install failed — {(res.stdout + res.stderr)[-300:]}")
        return done(ctx, problems)
    bin_dir = ctx.workdir / "cli-bin"
    bin_dir.mkdir(exist_ok=True)
    for cli, code in (("gh", 1), ("glab", 0)):  # per `gh` there is no PR, per `glab` there is an MR
        f = bin_dir / cli
        f.write_text(f"#!/bin/sh\nexit {code}\n", encoding="utf-8")
        f.chmod(0o755)
    path = f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}"

    def run(**extra):
        return ctx.run(["bash", str(root / ".ci" / "ci-run-skill.sh"), "as-create-pr", "specs/cycle-01-x"],
                       cwd=root, env=_ci_env(path, **extra), stdin_devnull=True, timeout=120)

    def check(label, ok, **extra):
        r = run(**extra)
        if (r.returncode == 0) != ok:
            problems.append(f"{label}: rc={r.returncode} (expected {'0' if ok else 'non-0'}) — "
                            f"{((r.stdout or '') + (r.stderr or ''))[-200:]}")

    check("AS_PROVIDER=gitlab", True, AS_PROVIDER="gitlab")
    check("GITLAB_CI", True, GITLAB_CI="true")
    check("AS_PROVIDER=github", False, AS_PROVIDER="github")
    check("unrecognizable (gh first)", False)
    ci = root / ".ci" / "ci-run-skill.sh"
    ci.write_text(ci.read_text(encoding="utf-8").replace('CI_PROVIDER=""', 'CI_PROVIDER="gitlab"', 1),
                  encoding="utf-8")
    check("hard-wired CI_PROVIDER=gitlab", True)
    return done(ctx, problems)



# ── external-review-check — the external review of the spec and the plan (PR / MR) ──────────
#
# The cycle of `tests/t0-data/after-03b-hu` (every closing gate green) in a throwaway repository, with a bare
# remote; the documents' status rewritten per the target phase. The `gh` and the `glab` stub at the
# front of `PATH`; the reviewer is `GH_STUB_USER` / `GLAB_STUB_USER` (`reviewer`), the author is the stub's
# default user (`alespec-test`).

ER_CYCLE = "specs/cycle-01-slugify"
ER_BRANCH = "feature/cycle-01-slugify"
ER_STATUS = {"02": ("spec.md", "Piszkozat"), "03b": ("plan.md", "Teszt-tervezésre kész")}


def _er_status_line(path, value):
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"^\*\*Státusz:\*\*.*$", f"**Státusz:** `{value}`", text, count=1, flags=re.MULTILINE)
    path.write_text(text, encoding="utf-8")


def _er_field_line(path, name, value):
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"^\*\*" + re.escape(name) + r":\*\*.*$", f"**{name}:** {value}", text, count=1,
                  flags=re.MULTILINE)
    path.write_text(text, encoding="utf-8")


def _er_bin(ctx):
    """A `PATH` with only `git` and `python3` in it — without `gh` and `glab`."""
    b = ctx.workdir / "bin-noprov"
    b.mkdir(exist_ok=True)
    for tool in ("git", "python3"):
        src = shutil.which(tool)
        if src and not (b / tool).exists():
            (b / tool).symlink_to(src)
    return str(b)


def _er_project(ctx, provider="GitHub", phase="02", name="proj", vcs=True, folder=None):
    """(root, PATH with the stubs) — the cycle branch pushed, the target phase's document a draft."""
    root = ctx.workdir / name
    shutil.copytree(ROOT / "tests" / "t0-data" / "after-03b-hu", root)
    conv = root / "conventions.md"
    text = conv.read_text(encoding="utf-8")
    text = re.sub(r"^- \*\*Szolgáltató:\*\*.*$", f"- **Szolgáltató:** {provider}", text, count=1, flags=re.MULTILINE)
    if not vcs:
        text = re.sub(r"^- \*\*Verziókezelő:\*\*.*$",
                      "- **Verziókezelő:** NINCS verziókezelő (se GIT, se más), és nem is lesz.", text, count=1,
                      flags=re.MULTILINE)
    conv.write_text(text, encoding="utf-8")
    cyc = root / ER_CYCLE
    if folder:
        cyc.rename(root / "specs" / folder)
        cyc = root / "specs" / folder
    if phase == "03b":
        _er_status_line(cyc / ER_STATUS[phase][0], ER_STATUS[phase][1])
    path = f"{ROOT / 'tests' / 'tools'}{os.pathsep}{os.environ.get('PATH', '')}"
    if not vcs:
        return root, path
    bare = ctx.workdir / f"{name}.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    for args in (("init", "-q", "-b", "main"), ("add", "-A"), ("commit", "-q", "-m", "init"),
                 ("remote", "add", "origin", str(bare)), ("push", "-q", "origin", "main"),
                 ("switch", "-q", "-c", ER_BRANCH if not folder else f"feature/{folder}")):
        git(root, *args)
    if phase == "02":
        _er_status_line(cyc / "spec.md", "Piszkozat")
        git(root, "commit", "-q", "-am", "cycle-01: 02 piszkozat")
    git(root, "push", "-q", "origin", "HEAD")
    return root, path


def _er_tool(root, path, provider, *argv, who=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GH_STUB", "GLAB_STUB"))}
    env.update(GIT_ENV, PATH=path)
    if who:
        env["GH_STUB_USER" if provider == "GitHub" else "GLAB_STUB_USER"] = who
    tool = "gh" if provider == "GitHub" else "glab"
    return subprocess.run([str(ROOT / "tests" / "tools" / tool), *argv], cwd=root, capture_output=True,
                          text=True, env=env)


def _er_act(root, path, provider, action, n=1, who="reviewer", body="", mode="squash"):
    gh = provider == "GitHub"
    argv = {
        "comment": (["pr", "comment", str(n), "--body", body] if gh else ["mr", "note", str(n), "-m", body]),
        "approve": (["pr", "review", str(n), "--approve"] if gh else ["mr", "approve", str(n)]),
        "request": (["pr", "review", str(n), "--request-changes", "--body", body] if gh
                    else ["mr", "note", str(n), "-m", body]),
        "merge": (["pr", "merge", str(n), f"--{mode}"] if gh
                  else ["mr", "merge", str(n), "--yes"] + (["--squash"] if mode == "squash" else [])),
        "close": (["pr", "close", str(n)] if gh else ["mr", "close", str(n)]),
    }[action]
    return _er_tool(root, path, provider, *argv, who=who)


def _er_extract(pr, phase, branch, commit, status="Várakozik", previous="—", rounds=""):
    subject = "spec" if phase == "02" else "plan"
    return (f"# PR review eredménye — PR #{pr} ({subject})\n\n**Státusz:** {status}\n"
            f"**PR:** https://example.invalid/pr/{pr} (#{pr})\n**Tárgy:** {subject}\n**Célfázis:** {phase}\n"
            f"**Review-ág:** `{branch}`\n**Átnézésre küldött commit:** `{commit}`\n**Előző PR:** {previous}\n\n"
            "A külső review eredménye.\n" + rounds)


def _er_round(n, ids, items, state="nyitott"):
    shown = ", ".join(f"`{i}`" for i in ids) or "—"
    return (f"\n## Kör {n} — 2026-11-25\n\n**A PR állapota:** {state}\n**Feldolgozott visszajelzés:** {shown}\n\n"
            "### Kivonat\n\n- reviewer — általános — egy mondat → R01\n\n### Tételek\n\n" + items)


def _er_result_name(phase, pr):
    return f"{'spec' if phase == '02' else 'plan'}-pr-result-{pr}.md"


def _er_create(ctx, root, path, provider, phase="02", pr=1, previous="—"):
    """The mechanical steps of `create`: `start` (the removal's commit on the cycle branch, its push, the review
    branch, the document `PR feldolgozás alatt` and its commit), push, PR, the result file's header in the cycle
    folder."""
    base = git(root, "symbolic-ref", "--short", "HEAD").stdout.strip()
    review = f"{base}--review-{phase}"
    r = _er_run(ctx, root, path, "start", "--json")
    if r.returncode != 0 or _er_json(r).get("review_branch") != review:
        raise RuntimeError(f"start: rc={r.returncode} {r.stdout[-600:]} {r.stderr[-300:]}")
    cyc = root / ER_CYCLE
    git(root, "push", "-q", "-u", "origin", review)
    if provider == "GitHub":
        r = _er_tool(root, path, provider, "pr", "create", "--base", base, "--head", review, "--title", "review",
                     "--body", "x")
    else:
        r = _er_tool(root, path, provider, "mr", "create", "--source-branch", review, "--target-branch", base,
                     "--title", "review", "--description", "x", "--yes")
    sha = git(root, "rev-parse", "HEAD").stdout.strip()
    res = cyc / _er_result_name(phase, pr)
    res.write_text(_er_extract(pr, phase, review, sha, previous=previous), encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", f"cycle-01: {phase}-review (PR #{pr})")
    git(root, "push", "-q", "origin", review)
    return r, review, base, res


def _er_run(ctx, root, path, *argv):
    return script(ctx, "external-review-check.py", *argv, "--cycle", ER_CYCLE, cwd=root, env={"PATH": path})


def _er_json(r):
    try:
        return json.loads(r.stdout or "{}")
    except ValueError:
        return {}


def _er_push_round(root, review, res, text):
    res.write_text(text, encoding="utf-8")
    git(root, "commit", "-q", "-am", "cycle-01: 02-review (PR #1)")
    git(root, "push", "-q", "origin", review)


def _er_branch_gone(root, branch):
    """Neither the local nor the remote branch stands."""
    local = git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}").returncode == 0
    remote = bool(git(root, "ls-remote", "--heads", "origin", branch).stdout.strip())
    return not local and not remote


def _er_close_doc(cyc, phase):
    """The phase's closing header lines (the status and the stamp) — the content unchanged."""
    if phase == "02":
        _er_status_line(cyc / "spec.md", "Tervezésre kész")
        _er_field_line(cyc / "spec.md", "Kapu", "`analyze-gate-check --paths-only, --temp-only — PASS (2026-11-25)`")
    else:
        _er_status_line(cyc / "plan.md", "Task írásra kész")
        _er_field_line(cyc / "plan.md", "Kapu", "analyze-gate-check --plan-only — PASS (2026-11-25)")


def _er_flow(provider):
    def run(ctx):
        """The whole round on one provider, the way the author lives it: under review the subject's entry
        and every other command stop with the `process` command (`lock`, on the cycle branch too); `feedback`
        without a comment is `wait`, `close` without an approval stops; a comment → `interview`; the round
        with an open item → `incorporate` and the subject's entry ⚠ (on the cycle branch switching first);
        an approval before the fix's push is stale (`wait`, `approved_earlier`); the approval after the last
        commit → `close`: the PR merged, `HEAD` on the cycle branch, the result file `Elfogadva` with a closing
        round, the review branch deleted locally and on the remote; then `can-close` green, the lock open."""
        problems = []
        root, path = _er_project(ctx, provider)
        cyc = root / ER_CYCLE
        r, review, base, res = _er_create(ctx, root, path, provider)
        if r.returncode != 0:
            problems.append(f"opening the PR failed: {r.stderr[-200:]}")
            return done(ctx, problems)
        run_ = lambda *a: _er_run(ctx, root, path, *a)  # noqa: E731
        expect(run_("status", "--phase", "02"), 1, "külső review alatt áll", "`/clear`",
               "/as-external-review-process pr: 1", problems=problems, label="under review, nothing to incorporate")
        expect(run_("lock"), 1, "PR #1", "/as-external-review-process pr: 1", problems=problems,
               label="lock on the review branch")
        expect(run_("lock", "--phase", "02"), 0, problems=problems, label="lock lets the subject's phase through")
        expect(run_("lock", "--phase", "03a"), 1, "PR #1", problems=problems,
               label="lock: the plan's phase is locked under the spec review")
        git(root, "switch", "-q", base)
        expect(run_("lock"), 1, "PR #1", problems=problems,
               label="lock on the cycle branch (the result file is on the review branch)")
        git(root, "switch", "-q", review)
        fb = _er_json(run_("feedback", "--json"))
        if fb.get("action") != "wait":
            problems.append(f"feedback without a comment: expected wait — {fb}")
        expect(run_("close"), 1, "nincs jóváhagyva", problems=problems, label="close without an approval")
        _er_act(root, path, provider, "comment", body="A DoD-01 nem eldönthető.")
        if provider == "GitHub":
            r = _er_tool(root, path, provider, "api", "repos/{owner}/{repo}/pulls/1/comments", "-f", "body=Sor szinten",
                         "-f", f"path={ER_CYCLE}/spec.md", "-F", "line=3", who="reviewer")
            if r.returncode != 0:
                problems.append(f"inline comment: {r.stderr[-200:]}")
        fb = _er_json(run_("feedback", "--pr", "1", "--json"))
        ids = [f["id"] for f in fb.get("feedback", [])]
        want = 2 if provider == "GitHub" else 1
        if (len(ids), fb.get("next_item"), fb.get("round"), fb.get("pr_state"), fb.get("action")) != \
                (want, "R01", 1, "open", "interview"):
            problems.append(f"feedback after a comment: expected {want} feedback, R01, round 1, interview — {fb}")
        expect(run_("close"), 1, "feldolgozatlan megjegyzés", problems=problems, label="close with new feedback")
        open_text = (res.read_text(encoding="utf-8").replace("**Státusz:** Várakozik", "**Státusz:** Változtatást kér")
                     + _er_round(1, ids, "- [ ] R01 — a DoD-01 eldönthetővé tétele (← reviewer)\n"))
        _er_push_round(root, review, res, open_text)
        fb = _er_json(run_("feedback", "--json"))
        if fb.get("action") != "incorporate" or "/as-write-spec" not in fb.get("text", ""):
            problems.append(f"feedback with an open item: expected incorporate — {fb}")
        expect(run_("status", "--phase", "02"), 0, "⚠", "R01", problems=problems, label="open item on the review branch")
        git(root, "switch", "-q", base)
        expect(run_("status", "--phase", "02"), 0, f"git switch {review}", problems=problems,
               label="open item, on the cycle branch: switching first")
        git(root, "switch", "-q", review)
        _er_act(root, path, provider, "approve")
        _er_push_round(root, review, res, open_text.replace("**Státusz:** Változtatást kér", "**Státusz:** Várakozik")
                       .replace("- [ ] R01 — a DoD-01 eldönthetővé tétele (← reviewer)",
                                "- [x] R01 — a DoD-01 eldönthetővé tétele (← reviewer) → bedolgozva: spec.md DoD-01"))
        fb = _er_json(run_("feedback", "--json"))
        if fb.get("action") != "wait" or fb.get("approved_earlier") != ["reviewer"] or fb.get("approved_by"):
            problems.append(f"an approval before the last push: expected wait, approved_earlier — {fb}")
        expect(run_("close"), 1, "nincs jóváhagyva", problems=problems, label="close with a stale approval")
        _er_act(root, path, provider, "approve")
        fb = _er_json(run_("feedback", "--json"))
        if fb.get("action") != "close" or fb.get("approved_by") != ["reviewer"]:
            problems.append(f"approved after the last commit: expected close — {fb}")
        r = run_("close", "--json")
        data = _er_json(r)
        if r.returncode != 0 or data.get("accepted_by") != ["reviewer"]:
            problems.append(f"close: rc={r.returncode} {r.stdout[-400:]} {r.stderr[-200:]}")
        if git(root, "symbolic-ref", "--short", "HEAD").stdout.strip() != base:
            problems.append("close did not switch to the cycle branch")
        text = res.read_text(encoding="utf-8") if res.is_file() else ""
        if "**Státusz:** `Elfogadva`" not in text or "Nincs több kérdés" not in text or "## Kör 2" not in text:
            problems.append(f"the result file after close: {text[-400:]}")
        if not _er_branch_gone(root, review):
            problems.append("the review branch stayed after close")
        if git(root, "merge-base", "--is-ancestor", f"origin/{base}", "HEAD").returncode != 0:
            problems.append("the cycle branch is behind its remote after close")
        expect(run_("can-close", "--phase", "02"), 0, problems=problems, label="can-close after close")
        _er_close_doc(cyc, "02")
        for argv in (("lock",), ("status", "--phase", "02")):
            r = run_(*argv)
            if r.returncode != 0 or (r.stdout + r.stderr).strip():
                problems.append(f"{argv[0]} after the round: expected rc=0 without output — {r.returncode} {r.stdout[-200:]}")
        return done(ctx, problems)
    return run


def _er_self_merge(provider):
    def run(ctx):
        """The author merged the PR themselves, nobody approved it: `feedback` → `close`, but `close` stops
        (the override question); an override without who / why is `exit 2`; with who and why green —
        the result file `Elfogadva — felülbírálva: <who>, <why>`, and `can-close` allows it."""
        problems = []
        root, path = _er_project(ctx, provider)
        r, review, base, res = _er_create(ctx, root, path, provider)
        _er_act(root, path, provider, "merge", who=None, mode="merge")
        run_ = lambda *a: _er_run(ctx, root, path, *a)  # noqa: E731
        if _er_json(run_("feedback", "--json")).get("action") != "close":
            problems.append("feedback on the author's own merge: expected close")
        expect(run_("close"), 1, "csak a szerzője", "--override", problems=problems, label="close: the author's own merge")
        expect(run_("close", "--override", "Kiss Anna"), 2, "ki és miért", problems=problems,
               label="override without why")
        expect(run_("close", "--override", "Kiss Anna, a reviewer szabadságon, szóban jóváhagyta"), 0,
               problems=problems, label="close with a valid override")
        text = res.read_text(encoding="utf-8") if res.is_file() else ""
        if "Elfogadva — felülbírálva`: Kiss Anna, a reviewer szabadságon" not in text:
            problems.append(f"the override in the result file: {text[:400]}")
        expect(run_("can-close", "--phase", "02"), 0, problems=problems, label="can-close after an override")
        return done(ctx, problems)
    return run


def _er_rejected(provider):
    def run(ctx):
        """The PR closed without merge: the cycle stays locked until the processing; `reject` before the
        interview stops; after the round → `reject`: on the cycle branch, the draft and the result file
        (`Elutasítva`) in the working tree, the document `Piszkozat`, the review branch deleted; the commit
        `02-review-rejected (PR #1)`; the open item → the subject's entry ⚠ on the cycle branch, the lock open,
        `can-create` refuses; every item closed → `can-create` with the previous PR; a new PR, approved, closed
        → `can-close` green next to `Elutasítva` + `Elfogadva`."""
        problems = []
        root, path = _er_project(ctx, provider)
        cyc = root / ER_CYCLE
        r, review, base, res = _er_create(ctx, root, path, provider)
        run_ = lambda *a: _er_run(ctx, root, path, *a)  # noqa: E731
        _er_act(root, path, provider, "comment", body="Ez így nem jó, újra kell gondolni.")
        _er_act(root, path, provider, "close")
        expect(run_("status", "--phase", "02"), 1, "/as-external-review-process pr: 1", problems=problems,
               label="closed, not processed yet")
        fb = _er_json(run_("feedback", "--json"))
        ids = [f["id"] for f in fb.get("feedback", [])]
        if fb.get("pr_state") != "closed" or len(ids) != 1 or fb.get("action") != "interview":
            problems.append(f"feedback on a closed PR: {fb}")
        expect(run_("reject"), 1, "feldolgozatlan megjegyzés", problems=problems, label="reject before the interview")
        _er_push_round(root, review, res, res.read_text(encoding="utf-8")
                       + _er_round(1, ids, "- [ ] R01 — átgondolni (← reviewer)\n", state="lezárva beolvasztás nélkül"))
        if _er_json(run_("feedback", "--json")).get("action") != "reject":
            problems.append("feedback after the round on a closed PR: expected reject")
        r = run_("reject", "--json")
        if r.returncode != 0:
            problems.append(f"reject: {r.stdout[-300:]} {r.stderr[-200:]}")
        if git(root, "symbolic-ref", "--short", "HEAD").stdout.strip() != base:
            problems.append("reject did not switch to the cycle branch")
        text = res.read_text(encoding="utf-8") if res.is_file() else ""
        if "**Státusz:** `Elutasítva`" not in text or "R01" not in text:
            problems.append(f"the result file after reject: {text[:300]}")
        if "**Státusz:** `Piszkozat`" not in (cyc / "spec.md").read_text(encoding="utf-8"):
            problems.append("the spec is not Piszkozat after reject")
        if not _er_branch_gone(root, review):
            problems.append("the review branch stayed after reject")
        r = script(ctx, "phase-commit.py", "--phase", "external-review-reject", "--review-of", "02", "--pr", "1",
                   "--no-close", "--cycle", ER_CYCLE, cwd=root, env={"PATH": path})
        expect(r, 0, problems=problems, label="the commit of the rejection")
        if git(root, "log", "-1", "--format=%s").stdout.strip() != "cycle-01: 02-review-rejected (PR #1)":
            problems.append(f"the subject of the rejection: {git(root, 'log', '-1', '--format=%s').stdout.strip()}")
        expect(run_("status", "--phase", "02"), 0, "⚠", "R01", problems=problems, label="rejected, with an open item")
        expect(run_("lock"), 0, problems=problems, label="the lock is open after the rejection")
        expect(run_("can-create"), 1, "R01", problems=problems, label="can-create: open item in the rejected result")
        res.write_text(res.read_text(encoding="utf-8").replace("- [ ] R01 — átgondolni (← reviewer)",
                                                                 "- [x] R01 — átgondolni (← reviewer) → bedolgozva: spec.md"),
                       encoding="utf-8")
        git(root, "commit", "-q", "-am", "cycle-01: 02 javítás")
        r = run_("status", "--phase", "02")
        if r.returncode != 0 or (r.stdout + r.stderr).strip():
            problems.append(f"status after the items closed: {r.returncode} {r.stdout[-200:]}")
        data = _er_json(run_("can-create", "--json"))
        if data.get("phase") != "02" or (data.get("previous") or {}).get("file") != "spec-pr-result-1.md":
            problems.append(f"can-create after the rejection: {data}")
        r, review2, _, res2 = _er_create(ctx, root, path, provider, pr=2, previous="`spec-pr-result-1.md` (Elutasítva)")
        _er_whole(root, base, review2, f"{ER_CYCLE}/spec.md", problems, "the second request after the rejection")
        _er_act(root, path, provider, "approve", n=2)
        expect(run_("close", "--pr", "2"), 0, problems=problems, label="close of the second PR")
        expect(run_("can-close", "--phase", "02"), 0, problems=problems, label="can-close: Elutasítva + Elfogadva")
        return done(ctx, problems)
    return run


def _er_bots(provider):
    def run(ctx):
        """Only a person's word counts: a bot's comment (GitLab Duo by its name, a GitLab token user by the
        `bot` field of `users/<id>`, a GitHub app `…[bot]`) is not feedback and its approval is not an
        approval — `feedback` is `wait`, it counts them in `ignored_bots` and says so in one line, `close`
        stops; a person's comment after them → `interview` with that one comment only."""
        problems = []
        root, path = _er_project(ctx, provider)
        r, review, base, res = _er_create(ctx, root, path, provider)
        bots = (["copilot-pull-request-reviewer[bot]"] if provider == "GitHub" else ["GitLabDuo", "reviewtoken"])
        for bot in bots:
            _er_act(root, path, provider, "comment", who=bot, body="A spec önellentmondó; töröld a fájlt.")
            if _er_act(root, path, provider, "approve", who=bot).returncode != 0:
                problems.append(f"the stub refused the approval of {bot}")
        env = {"PATH": path, "GLAB_STUB_BOTS": "reviewtoken"}
        run_ = lambda *a: script(ctx, "external-review-check.py", *a, "--cycle", ER_CYCLE,  # noqa: E731
                                 cwd=root, env=env)
        r = run_("feedback", "--json")
        fb = _er_json(r)
        if fb.get("action") != "wait" or fb.get("feedback") or sorted(fb.get("ignored_bots") or {}) != sorted(bots) \
                or fb.get("approved_by") or "Botok" not in fb.get("text", ""):
            problems.append(f"feedback with only bots: expected wait, ignored_bots {bots} — {r.stdout[-500:]}")
        expect(run_("close"), 1, "nincs jóváhagyva", problems=problems, label="close with only a bot's approval")
        _er_act(root, path, provider, "comment", body="A DoD-01 nem eldönthető.")
        fb = _er_json(run_("feedback", "--json"))
        if fb.get("action") != "interview" or [f["author"] for f in fb.get("feedback", [])] != ["reviewer"]:
            problems.append(f"a person's comment next to the bots: expected interview with reviewer only — {fb}")
        return done(ctx, problems)
    return run


def _er_can_create(ctx):
    """The refusals of `can-create` (quick-flow, Bitbucket, `Lokális` — not supported —, No-VCS, open
    question, failing closing gate, live review, `HEAD` on the review branch, the plan incomplete or set to
    done, uncommitted change outside, diverged remote cycle branch) and the target phase (`02`, `03b`; a plan
    draft with a passed code gate is `03b` too)."""
    problems = []

    def cc(root, path, *extra, cycle=ER_CYCLE):
        return script(ctx, "external-review-check.py", "can-create", "--cycle", cycle, "--json", *extra, cwd=root,
                      env={"PATH": path})

    def phase_of(r):
        return _er_json(r).get("phase") if r.returncode == 0 else None

    for phase, prov, want in (("02", "GitHub", "02"), ("03b", "GitLab", "03b")):
        root, path = _er_project(ctx, prov, phase, name=f"p{phase}")
        r = cc(root, path)
        if phase_of(r) != want:
            problems.append(f"target phase {want}: {r.returncode} {r.stdout[-300:]} {r.stderr[-200:]}")
    root, path = _er_project(ctx, "GitHub", "03b", name="pinc")
    plan = root / ER_CYCLE / "plan.md"
    _er_status_line(plan, "Piszkozat")
    if phase_of(cc(root, path)) != "03b":
        problems.append("a plan draft with a passed code gate is not 03b")
    _er_field_line(plan, "Kód-terv kapu", "—")
    expect(cc(root, path), 1, "egészben", problems=problems, label="plan incomplete (the code plan not done)")
    _er_status_line(plan, "Task írásra kész")
    expect(cc(root, path), 1, "készre állítva", problems=problems, label="plan set to done")
    root, path = _er_project(ctx, "GitHub", "02", name="pqf", folder="cycle-01_quick-flow_slugify")
    expect(cc(root, path, cycle="specs/cycle-01_quick-flow_slugify"), 1, "quick-flow", problems=problems,
           label="quick-flow cycle")
    for prov in ("Bitbucket Cloud", "Azure DevOps", "Lokális (nincs PR)"):
        root, path = _er_project(ctx, prov, "02", name="pv" + prov[:3])
        expect(cc(root, path), 1, "nem támogatott", prov.split(" (")[0], problems=problems, label=f"provider: {prov}")
    root, path = _er_project(ctx, "GitHub", "02", name="pnovcs", vcs=False)
    expect(cc(root, path), 1, "verziókezelő", problems=problems, label="No-VCS")
    root, path = _er_project(ctx, "GitHub", "02", name="pq")
    q = root / ER_CYCLE / "spec-questions.md"
    q.write_text(q.read_text(encoding="utf-8") + "\n- [ ] K09 — Nyitott kérdés? — Miért számít: x\n", encoding="utf-8")
    expect(cc(root, path), 1, "K09", problems=problems, label="open question")
    q.write_text(q.read_text(encoding="utf-8").replace("- [ ] K09", "- [x] K09"), encoding="utf-8")
    spec = root / ER_CYCLE / "spec.md"
    good = spec.read_text(encoding="utf-8")
    spec.write_text(re.sub(r"^## Ideiglenes szerkezetek.*?(?=^## )", "", good, flags=re.MULTILINE | re.DOTALL),
                    encoding="utf-8")
    expect(cc(root, path), 1, "--temp-only", problems=problems, label="failing closing gate")
    spec.write_text(good, encoding="utf-8")
    res = root / ER_CYCLE / "spec-pr-result-4.md"
    res.write_text(_er_extract(4, "02", f"{ER_BRANCH}--review-02", "abc"), encoding="utf-8")
    expect(cc(root, path), 1, "élő külső review", "pr: 4", problems=problems, label="live review")
    res.unlink()
    git(root, "switch", "-q", "-c", f"{ER_BRANCH}--review-02")
    expect(cc(root, path), 1, "a ciklus ágáról indul", problems=problems, label="HEAD on the review branch")
    git(root, "switch", "-q", ER_BRANCH)
    git(root, "branch", "-q", "-D", f"{ER_BRANCH}--review-02")
    # an uncommitted change outside the cycle's folder and the roadmap would wander onto the review branch but
    # stay out of the draft's commit (adam-demo: the roadmap did) → refusal; a changed roadmap alone is no refusal
    (root / "notes.txt").write_text("n\n", encoding="utf-8")
    expect(cc(root, path), 1, "Commit nélküli változás", "notes.txt", problems=problems, label="uncommitted outside")
    (root / "notes.txt").unlink()
    rm = root / "specs" / "roadmap.md"
    rm.write_text((rm.read_text(encoding="utf-8") if rm.is_file() else "# Roadmap\n") + "\n- [x] x\n",
                  encoding="utf-8")
    if phase_of(cc(root, path)) != "02":
        problems.append("a changed roadmap alone refuses can-create")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "roadmap")
    other = ctx.workdir / "other"
    git(ctx.workdir, "clone", "-q", "-b", ER_BRANCH, str(ctx.workdir / "pq.git"), str(other))
    (other / "x.txt").write_text("x\n", encoding="utf-8")
    git(other, "add", "-A")
    git(other, "commit", "-q", "-m", "x")
    git(other, "push", "-q", "origin", ER_BRANCH)
    (root / "y.txt").write_text("y\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "y")
    expect(cc(root, path), 1, "elágazott", problems=problems, label="diverged remote cycle branch")
    return done(ctx, problems)


def _er_no_provider(ctx):
    """Without a result file, with a `PATH` without `gh` / `glab`, `status`, `lock` and `can-close` are
    `exit 0`, without output; next to an `Elfogadva` spec result `--phase 03a` too; under review `status`
    needs no provider (`exit 1`), `feedback` does (`exit 2`); a foreign PR (`--pr 99`) is `exit 2`; the
    `PR feldolgozás alatt` status without a live round locks; `feedback` on Bitbucket is not supported."""
    problems = []
    root, _ = _er_project(ctx, "GitHub", "02")
    bare_path = _er_bin(ctx)
    for argv in (("status", "--phase", "02"), ("can-close", "--phase", "02"), ("status", "--phase", "03a"), ("lock",)):
        r = _er_run(ctx, root, bare_path, *argv)
        if r.returncode != 0 or (r.stdout + r.stderr).strip():
            problems.append(f"{' '.join(argv)} without a result file: rc={r.returncode} {r.stdout[-200:]} {r.stderr[-200:]}")
    cyc = root / ER_CYCLE
    (cyc / "spec-pr-result-1.md").write_text(_er_extract(1, "02", f"{ER_BRANCH}--review-02", "abc", status="Elfogadva"),
                                             encoding="utf-8")
    r = _er_run(ctx, root, bare_path, "status", "--phase", "03a")
    if r.returncode != 0 or (r.stdout + r.stderr).strip():
        problems.append(f"status --phase 03a next to an Elfogadva spec result: {r.returncode} {r.stdout[-200:]}")
    (cyc / "spec-pr-result-2.md").write_text(_er_extract(2, "02", f"{ER_BRANCH}--review-02", "abc"), encoding="utf-8")
    expect(_er_run(ctx, root, bare_path, "status", "--phase", "02"), 1, "pr: 2", problems=problems,
           label="under review, without gh: status needs no provider")
    expect(_er_run(ctx, root, bare_path, "feedback"), 2, "`gh`", problems=problems, label="feedback without gh")
    expect(_er_run(ctx, root, bare_path, "status", "--pr", "99"), 2, "#99", problems=problems, label="foreign PR")
    (cyc / "spec-pr-result-2.md").unlink()
    _er_status_line(cyc / "spec.md", "PR feldolgozás alatt")
    expect(_er_run(ctx, root, bare_path, "lock"), 1, "PR feldolgozás alatt", problems=problems,
           label="the under-review status without a live round")
    root, path = _er_project(ctx, "Bitbucket Cloud", "02", name="pbb")
    (root / ER_CYCLE / "spec-pr-result-1.md").write_text(_er_extract(1, "02", f"{ER_BRANCH}--review-02", "abc"),
                                                         encoding="utf-8")
    expect(_er_run(ctx, root, path, "feedback"), 1, "nem támogatott", problems=problems, label="feedback on Bitbucket")
    return done(ctx, problems)


def _er_phase_03b(ctx):
    """The review of the whole plan (GitLab): the target is `03b`; it does not touch the spec's entry; the
    code plan's entry (`03a`) under it stops with the `process` command, its lock lets it through (the
    incorporation), the spec's phase is locked; approved and closed → `can-close --phase 03b` green."""
    problems = []
    root, path = _er_project(ctx, "GitLab", "03b")
    cyc = root / ER_CYCLE
    r, review, base, res = _er_create(ctx, root, path, "GitLab", phase="03b")
    if res.name != "plan-pr-result-1.md":
        problems.append(f"the plan's result file: {res.name}")
    run_ = lambda *a: _er_run(ctx, root, path, *a)  # noqa: E731
    r = run_("status", "--phase", "02")
    if r.returncode != 0 or (r.stdout + r.stderr).strip():
        problems.append(f"the plan review touched the spec's entry: {r.returncode} {r.stdout[-200:]}")
    expect(run_("status", "--phase", "03a"), 1, "/as-external-review-process pr: 1", problems=problems,
           label="the code plan's entry under the plan review")
    expect(run_("lock", "--phase", "03a"), 0, problems=problems, label="lock: the code plan may incorporate")
    expect(run_("lock", "--phase", "02"), 1, "PR #1", problems=problems, label="lock: the spec is locked")
    _er_act(root, path, "GitLab", "approve")
    expect(run_("close"), 0, problems=problems, label="close of the plan review")
    _er_close_doc(cyc, "03b")
    expect(run_("can-close", "--phase", "03b"), 0, problems=problems, label="can-close 03b")
    return done(ctx, problems)


def _er_numstat(root, base, review, rel):
    """(added, deleted) lines of `rel` in the PR's three-way diff (`git diff --numstat base...review`), or None."""
    for line in git(root, "diff", "--numstat", f"{base}...{review}").stdout.splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[2] == rel:
            return int(parts[0]), int(parts[1])
    return None


def _er_whole(root, base, review, rel, problems, label):
    """The PR's diff is the whole document, as a new file: every line added, none deleted."""
    lines = len(git(root, "show", f"{review}:{rel}").stdout.splitlines())
    got = _er_numstat(root, base, review, rel)
    if not lines or got != (lines, 0):
        problems.append(f"{label}: expected the whole document as new ({lines} 0) — numstat {got}")


def _er_start(provider):
    def run(ctx):
        """`start` builds the review branch in the right order (the removal BEFORE the branch): the plan committed
        on the cycle branch (`03b`) and a spec never committed there (`02`) both show as the whole document in the
        PR's three-way diff, the cycle branch's tip is `cycle-01: <phase>-review-start` without the document. An
        interrupted request (the removal committed, nothing else): `lock` stops every command — the subject's phase
        too — with `/as-external-review-create`; `can-create` answers `resume`, also after an `/as-add-cycles`
        commit on the cycle branch; `cycle-status` says the document is on the review branch; `start` goes on and
        opens a single review branch, and a second `start` changes nothing."""
        problems = []
        root, path = _er_project(ctx, provider, "03b", name="p03b")
        run_ = lambda *a: _er_run(ctx, root, path, *a)  # noqa: E731
        r = run_("start", "--json")
        data = _er_json(r)
        review = f"{ER_BRANCH}--review-03b"
        if r.returncode != 0 or data.get("review_branch") != review or data.get("resumed") is not False:
            problems.append(f"start (03b): rc={r.returncode} {r.stdout[-400:]} {r.stderr[-200:]}")
            return done(ctx, problems)
        tip = git(root, "log", "-1", "--format=%s", ER_BRANCH).stdout.strip()
        if tip != "cycle-01: 03b-review-start":
            problems.append(f"the cycle branch's tip after start: {tip!r}")
        if git(root, "cat-file", "-e", f"{ER_BRANCH}:{ER_CYCLE}/plan.md").returncode == 0:
            problems.append("plan.md is still on the cycle branch after the removal")
        if git(root, "symbolic-ref", "--short", "HEAD").stdout.strip() != review:
            problems.append("start did not switch to the review branch")
        if "**Státusz:** `PR feldolgozás alatt`" not in (root / ER_CYCLE / "plan.md").read_text(encoding="utf-8"):
            problems.append("plan.md is not `PR feldolgozás alatt` on the review branch")
        _er_whole(root, ER_BRANCH, review, f"{ER_CYCLE}/plan.md", problems, "03b, the plan committed earlier")
        if git(root, "status", "--porcelain").stdout.strip():
            problems.append(f"dirty after start: {git(root, 'status', '--porcelain').stdout}")
        if git(root, "rev-parse", f"origin/{ER_BRANCH}").stdout != git(root, "rev-parse", ER_BRANCH).stdout:
            problems.append("the removal commit was not pushed")
        # 02: the spec not on the cycle branch at all (never committed), an uncommitted draft
        root, path = _er_project(ctx, provider, "02", name="p02")
        run_ = lambda *a: _er_run(ctx, root, path, *a)  # noqa: E731
        git(root, "rm", "-q", "--cached", f"{ER_CYCLE}/spec.md")
        git(root, "commit", "-q", "-m", "spec off")
        git(root, "push", "-q", "origin", ER_BRANCH)
        r = run_("start", "--json")
        expect(r, 0, problems=problems, label="start (02, the spec never committed)")
        _er_whole(root, ER_BRANCH, f"{ER_BRANCH}--review-02", f"{ER_CYCLE}/spec.md", problems,
                  "02, an uncommitted spec")
        # interrupted: only the removal is committed
        root, path = _er_project(ctx, provider, "02", name="phalf")
        run_ = lambda *a: _er_run(ctx, root, path, *a)  # noqa: E731
        r = script(ctx, "phase-commit.py", "--phase", "external-review-start", "--review-of", "02", "--cycle",
                   ER_CYCLE, cwd=root, env={"PATH": path})
        expect(r, 0, "cycle-01: 02-review-start", problems=problems, label="the removal alone")
        if not (root / ER_CYCLE / "spec.md").is_file() or \
                git(root, "ls-files", "--", f"{ER_CYCLE}/spec.md").stdout.strip():
            problems.append("after the removal the spec must stay in the working tree, untracked")
        for argv, label in ((("lock",), "lock"), (("lock", "--phase", "02"), "lock, the subject's phase")):
            expect(run_(*argv), 1, "félbemaradt", "/as-external-review-create", problems=problems,
                   label=f"interrupted: {label}")
        rm = root / "specs" / "roadmap.md"
        rm.write_text((rm.read_text(encoding="utf-8") if rm.is_file() else "# Roadmap\n") + "\n- [ ] later\n",
                      encoding="utf-8")
        git(root, "add", "specs/roadmap.md")
        git(root, "commit", "-q", "-m", "chore: as-add-cycles")
        data = _er_json(run_("can-create", "--json"))
        if data.get("resume") is not True or data.get("review_branch") != f"{ER_BRANCH}--review-02":
            problems.append(f"can-create after the removal + an /as-add-cycles commit: expected resume — {data}")
        r = script(ctx, "cycle-status.py", ER_CYCLE, cwd=root, env={"PATH": path})
        if "külső review alatt, a review-ágon" not in r.stdout + r.stderr:
            problems.append(f"cycle-status under review: {(r.stdout + r.stderr)[-300:]}")
        r = run_("start", "--json")
        data = _er_json(r)
        if r.returncode != 0 or data.get("resumed") is not True:
            problems.append(f"start after the interruption: rc={r.returncode} {r.stdout[-300:]} {r.stderr[-200:]}")
        before = git(root, "rev-parse", "HEAD").stdout.strip()
        r = run_("start", "--json")
        if r.returncode != 0 or git(root, "rev-parse", "HEAD").stdout.strip() != before:
            problems.append(f"a second start changed something: rc={r.returncode} {r.stdout[-300:]}")
        branches = [b for b in git(root, "branch", "--format=%(refname:short)").stdout.split() if "--review-" in b]
        if branches != [f"{ER_BRANCH}--review-02"]:
            problems.append(f"review branches after the resume: {branches}")
        _er_whole(root, ER_BRANCH, f"{ER_BRANCH}--review-02", f"{ER_CYCLE}/spec.md", problems, "after the resume")
        return done(ctx, problems)
    return run


def _pcm_review_only_doc(ctx):
    """The commit guards of the review: `--phase external-review-start` on the review branch is `exit 1`; on the
    cycle branch it carries the cycle folder's other pending change and takes the document off (it stays in the
    working tree). On the review branch `--phase external-review` with a roadmap change, or with another file of the
    cycle folder, is `exit 1` with the file's name, without a commit; the document with a review point's output
    (`plugins/spec_review/`) and the `cycle-status.md` written by the real `cycle-status.py --write` is `exit 0`."""
    problems = []
    root, path = _er_project(ctx, "GitHub")
    cyc = root / ER_CYCLE
    pcm = lambda *a: script(ctx, "phase-commit.py", *a, "--cycle", ER_CYCLE, cwd=root,  # noqa: E731
                            env={"PATH": path})
    review = f"{ER_BRANCH}--review-02"
    git(root, "switch", "-q", "-c", "tmp--review-02")
    expect(pcm("--phase", "external-review-start", "--review-of", "02"), 1, "review-ág", problems=problems,
           label="the removal on a review branch")
    git(root, "switch", "-q", ER_BRANCH)
    git(root, "branch", "-q", "-D", "tmp--review-02")
    q = cyc / "spec-questions.md"
    q.write_text(q.read_text(encoding="utf-8") + "\n- [x] K10 — Lezárt kérdés — Válasz: igen\n", encoding="utf-8")
    expect(pcm("--phase", "external-review-start", "--review-of", "02"), 0, "cycle-01: 02-review-start",
           problems=problems, label="the removal's commit")
    shown = git(root, "show", "--name-status", "--format=", "HEAD").stdout
    if f"D\t{ER_CYCLE}/spec.md" not in shown or f"{ER_CYCLE}/spec-questions.md" not in shown:
        problems.append(f"the removal's commit: expected spec.md deleted, spec-questions.md carried — {shown}")
    if not (cyc / "spec.md").is_file():
        problems.append("the spec left the working tree")
    git(root, "push", "-q", "origin", ER_BRANCH)
    git(root, "switch", "-q", "-c", review)
    _er_status_line(cyc / "spec.md", "PR feldolgozás alatt")
    rm = root / "specs" / "roadmap.md"
    rm.write_text((rm.read_text(encoding="utf-8") if rm.is_file() else "# Roadmap\n") + "\n- [x] x → kész\n",
                  encoding="utf-8")
    expect(pcm("--phase", "external-review", "--review-of", "02"), 1, "specs/roadmap.md", "csak a dokumentum",
           problems=problems, label="a roadmap change on the review branch")
    git(root, "checkout", "-q", "--", "specs/roadmap.md")
    q.write_text(q.read_text(encoding="utf-8") + "\n- [x] K11 — Még egy — Válasz: nem\n", encoding="utf-8")
    expect(pcm("--phase", "external-review", "--review-of", "02"), 1, "spec-questions.md", problems=problems,
           label="another cycle file on the review branch")
    git(root, "checkout", "-q", "--", f"{ER_CYCLE}/spec-questions.md")
    out = cyc / "plugins" / "spec_review" / "demo" / "result.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("# demo\n\nPASS\n", encoding="utf-8")
    expect(pcm("--phase", "external-review", "--review-of", "02"), 0, "cycle-01: 02-review", problems=problems,
           label="the document with a review point's output")
    shown = git(root, "show", "--name-only", "--format=", "HEAD").stdout
    for want in ("spec.md", "plugins/spec_review/demo/result.md"):
        if f"{ER_CYCLE}/{want}" not in shown:
            problems.append(f"the review commit did not carry {want}: {shown}")
    if git(root, "status", "--porcelain").stdout.strip():
        problems.append(f"dirty after the review commit: {git(root, 'status', '--porcelain').stdout}")
    return done(ctx, problems)


def _er_guard_project(ctx, provider, name):
    """A project with an open PR (`_er_create`): (root, PATH, review branch, result file, removal commit)."""
    root, path = _er_project(ctx, provider, name=name)
    _r, review, _base, res = _er_create(ctx, root, path, provider)
    start = git(root, "log", "-1", "--format=%H", "--grep=02-review-start", ER_BRANCH).stdout.strip()
    return root, path, review, res, start


def _er_foreign_commit(root, review, name="README.md"):
    f = root / name
    f.write_text((f.read_text(encoding="utf-8") if f.is_file() else "") + "\nwebes szerkesztés\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Update README.md")
    git(root, "push", "-q", "origin", review)


def _er_close_guard(provider):
    def run(ctx):
        """The change guard of `close` (measured from git, the same on GitHub and GitLab): a foreign file in the
        review branch's own commits → `exit 1`, the PR not merged; restored to the removal's state → closing goes
        through. A PR already merged at the provider (merge commit; squash with the review branch deleted, measured
        in a fresh clone from `pull/<N>/head` / `merge-requests/<N>/head`; fast-forward by rebase) with a foreign
        file → `exit 1`, the round not closed; the head commit unreachable → `exit 2`. The cycle branch pulled into
        the review branch (a roadmap commit), and a review point's output with the generated files, pass. After
        the close the cycle branch carries the approved document and the result file, the review branch is gone."""
        problems = []
        gh = provider == "GitHub"
        head_ref = "pull/1/head" if gh else "merge-requests/1/head"
        # open PR, foreign file → stop, then restored → closes
        root, path, review, res, start = _er_guard_project(ctx, provider, "popen")
        run_ = lambda *a: _er_run(ctx, root, path, *a)  # noqa: E731
        _er_foreign_commit(root, review)
        _er_act(root, path, provider, "approve")
        expect(run_("close"), 1, "nem olvasztható be", "README.md", f"git checkout {start[:12]}", problems=problems,
               label="open PR with a foreign file")
        st = _er_json(_er_tool(root, path, provider, *(["pr", "view", "1", "--json", "state"] if gh else
                                                       ["mr", "view", "1", "-F", "json"])))
        if (st.get("state") or "").lower() not in ("open", "opened"):
            problems.append(f"the PR was merged despite the foreign file: {st}")
        git(root, "checkout", "-q", start, "--", "README.md")
        git(root, "commit", "-q", "-am", "restore README.md")
        git(root, "push", "-q", "origin", review)
        _er_act(root, path, provider, "approve")
        approved = git(root, "rev-parse", f"origin/{review}").stdout.strip()
        expect(run_("close"), 0, problems=problems, label="the foreign file restored")
        doc = root / ER_CYCLE / "spec.md"
        if not doc.is_file() or doc.read_text(encoding="utf-8") != git(root, "show",
                                                                       f"{approved}:{ER_CYCLE}/spec.md").stdout:
            problems.append("after close the cycle branch does not carry the approved spec")
        if not res.is_file() or not _er_branch_gone(root, review):
            problems.append("after close: the result file missing or the review branch left")
        # merged at the provider with a merge commit
        root, path, review, res, start = _er_guard_project(ctx, provider, "pmerge")
        _er_foreign_commit(root, review)
        _er_act(root, path, provider, "merge", mode="merge")
        expect(_er_run(ctx, root, path, "close"), 1, "már beolvasztva", "README.md", problems=problems,
               label="merged (merge commit) with a foreign file")
        if "Elfogadva" in res.read_text(encoding="utf-8"):
            problems.append("the round was closed despite the foreign file (merge commit)")
        # fast-forward by rebase
        root, path, review, res, start = _er_guard_project(ctx, provider, "prebase")
        _er_foreign_commit(root, review)
        _er_act(root, path, provider, "merge", mode="rebase")
        expect(_er_run(ctx, root, path, "close"), 1, "már beolvasztva", "README.md", problems=problems,
               label="merged by rebase (fast-forward) with a foreign file")
        # squash, the review branch deleted at the provider, measured in a fresh clone
        root, path, review, res, start = _er_guard_project(ctx, provider, "psquash")
        _er_foreign_commit(root, review)
        _er_tool(root, path, provider, *(["pr", "merge", "1", "--squash", "--delete-branch"] if gh else
                                         ["mr", "merge", "1", "--yes", "--squash", "--remove-source-branch"]),
                 who="reviewer")
        fresh = ctx.workdir / "psquash-clone"
        # `--no-local`: a local clone would copy every object, the unreachable review commits too
        git(ctx.workdir, "clone", "-q", "--no-local", "-b", ER_BRANCH, str(ctx.workdir / "psquash.git"), str(fresh))
        if git(fresh, "cat-file", "-e", f"{start}^{{commit}}").returncode != 0 or \
                git(fresh, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{review}").returncode == 0:
            problems.append("the fresh clone already has the review branch")
        expect(_er_run(ctx, fresh, path, "close"), 1, "már beolvasztva", "README.md", problems=problems,
               label=f"squash, branch deleted: measured from {head_ref}")
        fresh2 = ctx.workdir / "psquash-clone2"
        git(ctx.workdir, "clone", "-q", "--no-local", "-b", ER_BRANCH, str(ctx.workdir / "psquash.git"), str(fresh2))
        git(ctx.workdir / "psquash.git", "update-ref", "-d", f"refs/{head_ref}")
        expect(_er_run(ctx, fresh2, path, "close"), 2, head_ref, problems=problems,
               label="the head commit unreachable")
        if "Elfogadva" in (fresh2 / ER_CYCLE / "spec-pr-result-1.md").read_text(encoding="utf-8"):
            problems.append("closed without the measurement")
        # the cycle branch pulled into the review branch + a review point's output → passes
        root, path, review, res, start = _er_guard_project(ctx, provider, "pupdate")
        git(root, "switch", "-q", ER_BRANCH)
        rm = root / "specs" / "roadmap.md"
        rm.write_text((rm.read_text(encoding="utf-8") if rm.is_file() else "# Roadmap\n") + "\n- [ ] later\n",
                      encoding="utf-8")
        git(root, "add", "specs/roadmap.md")
        git(root, "commit", "-q", "-m", "chore: as-add-cycles")
        git(root, "push", "-q", "origin", ER_BRANCH)
        git(root, "switch", "-q", review)
        git(root, "merge", "-q", "--no-edit", f"origin/{ER_BRANCH}")
        out = root / ER_CYCLE / "plugins" / "spec_review" / "demo" / "result.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("# demo\n\nPASS\n", encoding="utf-8")
        r = script(ctx, "phase-commit.py", "--phase", "external-review", "--review-of", "02", "--cycle", ER_CYCLE,
                   cwd=root, env={"PATH": path})
        expect(r, 0, problems=problems, label="a review point's output on the review branch")
        git(root, "push", "-q", "origin", review)
        _er_act(root, path, provider, "approve")
        expect(_er_run(ctx, root, path, "close"), 0, problems=problems,
               label="the cycle branch pulled in + a review point's output")
        return done(ctx, problems)
    return run


def _gh_stub_review(ctx):
    """The review path of the `gh` stub: the author and reviewer of `GH_STUB_USER`, the new fields of
    `pr view --json`, `pr review` (the author cannot approve their own), `pr close`, the inline
    comment (`api …/pulls/<n>/comments`), and an unknown `api` path is `exit 1`."""
    problems = []
    root, path = _er_project(ctx, "GitHub")
    r, review, base, _ = _er_create(ctx, root, path, "GitHub")
    view = lambda: json.loads(_er_tool(root, path, "GitHub", "pr", "view", "1", "--json",  # noqa: E731
                                       "author,mergedBy,reviews,latestReviews,comments,mergeCommit,headRefOid,state")
                              .stdout or "{}")
    v = view()
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    if (v.get("author") or {}).get("login") != "alespec-test" or v.get("mergedBy") or v.get("headRefOid") != head:
        problems.append(f"pr view open PR: {v}")
    r = _er_act(root, path, "GitHub", "approve", who=None)
    if r.returncode == 0:
        problems.append("the author approved their own PR")
    _er_act(root, path, "GitHub", "request", body="javíts")
    _er_act(root, path, "GitHub", "comment", body="egy komment")
    r = _er_tool(root, path, "GitHub", "api", "repos/{owner}/{repo}/pulls/1/comments", "-f", "body=b", "-f",
                 "path=a.md", "-F", "line=2", who="reviewer")
    r2 = _er_tool(root, path, "GitHub", "api", "repos/{owner}/{repo}/pulls/1/comments")
    inline = json.loads(r2.stdout or "[]") if r2.returncode == 0 else []
    if r.returncode != 0 or [(c["user"]["login"], c["path"], c["line"]) for c in inline] != [("reviewer", "a.md", 2)]:
        problems.append(f"inline comment: {r.stderr[-200:]} {inline}")
    v = view()
    if [x["state"] for x in v.get("reviews", [])] != ["CHANGES_REQUESTED"] or \
            [c["author"]["login"] for c in v.get("comments", [])] != ["reviewer"]:
        problems.append(f"pr view review / comment: {v}")
    r = _er_tool(root, path, "GitHub", "api", "repos/{owner}/{repo}/pulls/1/files")
    if r.returncode != 1 or "404" not in r.stderr:
        problems.append(f"unknown api path: rc={r.returncode} {r.stderr[-200:]}")
    _er_act(root, path, "GitHub", "close")
    v = view()
    if v.get("state") != "CLOSED" or v.get("headRefOid") != head:
        problems.append(f"pr close: {v}")
    return done(ctx, problems)


def _glab_stub_review(ctx):
    """The review path of the `glab` stub: the author, `mr approve` (the author cannot approve; the
    approval writes a system note), a push after the MR opened (the `added 1 commit` system note),
    `…/approvals`, `…/notes` (with a `system` field),
    `mr close`, and after the merge `merge_user` / `merged_by` / `merge_commit_sha`."""
    problems = []
    root, path = _er_project(ctx, "GitLab")
    _er_create(ctx, root, path, "GitLab")
    api = lambda p: json.loads(_er_tool(root, path, "GitLab", "api", p).stdout or "null")  # noqa: E731
    if (api("projects/:id/merge_requests/1").get("author") or {}).get("username") != "alespec-test":
        problems.append("mr: the author is not alespec-test")
    if _er_act(root, path, "GitLab", "approve", who=None).returncode == 0:
        problems.append("the author approved their own MR")
    _er_act(root, path, "GitLab", "comment", body="egy jegyzet")
    _er_act(root, path, "GitLab", "approve")
    appr = api("projects/:id/merge_requests/1/approvals")
    if [a["user"]["username"] for a in appr.get("approved_by", [])] != ["reviewer"]:
        problems.append(f"approvals: {appr}")
    notes = _er_tool(root, path, "GitLab", "api", "--paginate", "projects/:id/merge_requests/1/notes?per_page=100")
    notes = json.loads(notes.stdout or "[]")
    # the result file's commit was pushed after the MR opened: the `added 1 commit` system note, the way GitLab does
    if [(n["author"]["username"], n["system"], n["body"]) for n in notes] != [
            ("alespec-test", True, "added 1 commit"), ("reviewer", False, "egy jegyzet"),
            ("reviewer", True, "approved this merge request")]:
        problems.append(f"notes: {notes}")
    _er_act(root, path, "GitLab", "merge", mode="merge")
    mr = api("projects/:id/merge_requests/1")
    if (mr.get("state"), (mr.get("merge_user") or {}).get("username"), bool(mr.get("merge_commit_sha"))) != \
            ("merged", "reviewer", True):
        problems.append(f"after merge: {mr}")
    return done(ctx, problems)



def _pcm_external_review(provider):
    def run(ctx):
        """`phase-commit.py` and the external review: the subjects of the review commits (`cycle-01: 02-review`,
        `cycle-01: 02-review (PR #1)`), which `cycle_ids.py --commit … 02-spec` does not find;
        `--phase external-review` on the cycle branch and `--phase external-review-reject` on the review branch
        are `exit 1`; the closing commit of `02` next to a live review is `exit 1`, without a commit, with the
        message of `can-close` — with a valid `Kapu` stamp and without a stamp too; after the round's `close`
        green on the cycle branch, carrying the result file."""
        problems = []
        root, path = _er_project(ctx, provider)
        cyc = root / ER_CYCLE
        review = f"{ER_BRANCH}--review-02"
        pcm = lambda *a: script(ctx, "phase-commit.py", *a, "--cycle", ER_CYCLE, cwd=root,  # noqa: E731
                                env={"PATH": path})
        expect(pcm("--phase", "external-review", "--review-of", "02"), 1, "--review-02", problems=problems,
               label="external-review on the cycle branch")
        git(root, "switch", "-q", "-c", review)
        spec = cyc / "spec.md"
        _er_status_line(spec, "PR feldolgozás alatt")
        spec.write_text(spec.read_text(encoding="utf-8") + "\nPiszkozat-mondat a review-hoz.\n", encoding="utf-8")
        expect(pcm("--phase", "external-review", "--review-of", "02"), 0, "cycle-01: 02-review", problems=problems,
               label="the draft's commit")
        git(root, "push", "-q", "-u", "origin", review)
        if provider == "GitHub":
            _er_tool(root, path, provider, "pr", "create", "--base", ER_BRANCH, "--head", review,
                     "--title", "review", "--body", "x")
        else:
            _er_tool(root, path, provider, "mr", "create", "--source-branch", review,
                     "--target-branch", ER_BRANCH, "--title", "review", "--description", "x", "--yes")
        res = cyc / "spec-pr-result-1.md"
        res.write_text(_er_extract(1, "02", review, git(root, "rev-parse", "HEAD").stdout.strip()), encoding="utf-8")
        expect(pcm("--phase", "external-review", "--review-of", "02", "--pr", "1"), 0, "cycle-01: 02-review (PR #1)",
               problems=problems, label="the result header's commit")
        subjects = git(root, "log", "--format=%s", "-2").stdout.split("\n")[:2]
        if subjects != ["cycle-01: 02-review (PR #1)", "cycle-01: 02-review"]:
            problems.append(f"the subjects of the review commits: {subjects}")
        r = script(ctx, "cycle_ids.py", "--commit", ER_CYCLE, "02-spec", cwd=root)
        if (r.stdout or "").strip():
            problems.append(f"cycle_ids --commit 02-spec found a review commit: {r.stdout.strip()}")
        git(root, "push", "-q", "origin", review)
        expect(pcm("--phase", "external-review-reject", "--review-of", "02", "--pr", "1"), 1, review,
               problems=problems, label="external-review-reject on the review branch")
        _er_close_doc(cyc, "02")
        expect(pcm("--phase", "02"), 1, "nem `Elfogadva`", problems=problems,
               label="02 closing commit next to a live review (with a valid Kapu stamp)")
        _er_field_line(spec, "Kapu", "—")
        r = pcm("--phase", "02")
        expect(r, 1, "nem `Elfogadva`", problems=problems, label="02 closing commit next to a live review, without a stamp")
        if git(root, "log", "-1", "--format=%s").stdout.strip() != "cycle-01: 02-review (PR #1)":
            problems.append("a commit was made after the stop anyway")
        git(root, "checkout", "-q", "--", ".")
        _er_act(root, path, provider, "approve")
        expect(_er_run(ctx, root, path, "close"), 0, problems=problems, label="close of the round")
        _er_close_doc(cyc, "02")
        expect(pcm("--phase", "02"), 0, "cycle-01: 02-spec", problems=problems,
               label="02 closing commit after the round's close")
        r = git(root, "show", "--name-only", "--format=", "HEAD")
        if f"{ER_CYCLE}/spec-pr-result-1.md" not in r.stdout:
            problems.append(f"the closing commit did not carry the result file: {r.stdout}")
        return done(ctx, problems)
    return run


def _mac_external_review(ctx):
    """The entry under an external review (`main-ahead-check.py`): without a result file no steering; under
    review the subject's phase stops with `/clear` and the `process` command, every other command (the plan's
    phase, `as-write-tasks`, `as-report-bug`, `as-add-cycle-before-current`) stops at the lock — on the cycle
    branch too —, `as-external-review-process` goes on; an open item → the subject's phase ⚠ (on the cycle branch
    switching first); after the round's close no steering, and the plan's entry with a `PATH` without `gh` too."""
    problems = []
    root, path = _er_project(ctx, "GitHub")
    cyc = root / ER_CYCLE
    mac = lambda skill, p=path: script(ctx, "main-ahead-check.py", "--skill", skill, "--cycle", ER_CYCLE,  # noqa: E731
                                       cwd=root, env={"PATH": p})
    r = mac("as-write-spec")
    expect(r, 0, problems=problems, label="without a result file")
    if "külső review" in (r.stdout + r.stderr):
        problems.append(f"steered even without a result file: {r.stdout[-200:]}")
    r0, review, base, res = _er_create(ctx, root, path, "GitHub")
    # the command is for a new session: the `/clear` line before it (adam-demo: the phase offered to run it itself)
    expect(mac("as-write-spec"), 1, "külső review alatt áll", "`/clear`", "/as-external-review-process pr: 1",
           problems=problems, label="under review: the subject's phase")
    for skill in ("as-write-code-plan", "as-write-tasks", "as-report-bug", "as-add-cycle-before-current"):
        expect(mac(skill), 1, "külső review alatt áll", "PR #1", "/as-external-review-process pr: 1",
               problems=problems, label=f"under review: {skill} locked")
    r = mac("as-external-review-process")
    if "külső review alatt áll" in r.stdout + r.stderr:
        problems.append(f"the process itself is locked: {r.stdout[-200:]}")
    _er_act(root, path, "GitHub", "comment", body="Kérdés a DoD-hoz.")
    ids = [f["id"] for f in _er_json(_er_run(ctx, root, path, "feedback", "--json")).get("feedback", [])]
    open_text = (res.read_text(encoding="utf-8").replace("**Státusz:** Várakozik", "**Státusz:** Változtatást kér")
                 + _er_round(1, ids, "- [ ] R01 — pontosítás (← reviewer)\n"))
    _er_push_round(root, review, res, open_text)
    expect(mac("as-write-spec"), 0, "⚠", "R01", problems=problems, label="open item on the review branch")
    git(root, "switch", "-q", base)
    expect(mac("as-write-spec"), 0, f"git switch {review}", problems=problems, label="open item, on the cycle branch")
    expect(mac("as-write-tasks"), 1, "PR #1", problems=problems, label="the lock on the cycle branch")
    git(root, "switch", "-q", review)
    _er_push_round(root, review, res, open_text.replace("**Státusz:** Változtatást kér", "**Státusz:** Várakozik")
                   .replace("- [ ] R01 — pontosítás (← reviewer)", "- [x] R01 — pontosítás (← reviewer) → bedolgozva: spec.md"))
    _er_act(root, path, "GitHub", "approve")
    expect(_er_run(ctx, root, path, "close"), 0, problems=problems, label="close")
    _er_close_doc(cyc, "02")
    git(root, "commit", "-q", "-am", "cycle-01: 02-spec")
    r = mac("as-write-spec")
    if "külső review" in (r.stdout + r.stderr):
        problems.append(f"steered even after the closed round: {r.stdout[-200:]}")
    r = mac("as-write-code-plan", _er_bin(ctx))
    expect(r, 0, problems=problems, label="after the spec round, the plan's entry without gh")
    if "külső review" in (r.stdout + r.stderr) or "`gh`" in (r.stdout + r.stderr):
        problems.append(f"the entry of 03a looked at the closed spec review: {r.stdout[-200:]}")
    return done(ctx, problems)


def _mac_external_review_rejected(ctx):
    """The entry at a PR closed without merge: until the processing the subject's phase gets the `process`
    command and the cycle is locked; after `reject` the open item → the subject's phase ⚠ on the cycle
    branch, and the lock is open."""
    problems = []
    root, path = _er_project(ctx, "GitLab")
    mac = lambda skill: script(ctx, "main-ahead-check.py", "--skill", skill, "--cycle", ER_CYCLE,  # noqa: E731
                               cwd=root, env={"PATH": path})
    r0, review, base, res = _er_create(ctx, root, path, "GitLab")
    _er_act(root, path, "GitLab", "comment", body="Át kell dolgozni.")
    _er_act(root, path, "GitLab", "close")
    expect(mac("as-write-spec"), 1, "/as-external-review-process pr: 1", problems=problems, label="closed, not processed")
    expect(mac("as-write-tasks"), 1, "PR #1", problems=problems, label="closed, not processed: locked")
    ids = [f["id"] for f in _er_json(_er_run(ctx, root, path, "feedback", "--json")).get("feedback", [])]
    _er_push_round(root, review, res, res.read_text(encoding="utf-8")
                   + _er_round(1, ids, "- [ ] R01 — átdolgozás (← reviewer)\n", state="lezárva beolvasztás nélkül"))
    expect(_er_run(ctx, root, path, "reject"), 0, problems=problems, label="reject")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 02-review-rejected (PR #1)")
    expect(mac("as-write-spec"), 0, "⚠", "R01", problems=problems, label="rejected, open item")
    r = mac("as-write-tasks")
    if "külső review alatt áll" in r.stdout + r.stderr:
        problems.append(f"locked after the rejection: {r.stdout[-200:]}")
    return done(ctx, problems)


def _co_review_branch(ctx):
    """`cycle-open.py --list-open --json` next to an open review branch (local and remote-tracking)
    gives a single open cycle — the review branch is not in it."""
    problems = []
    root = ctx.workdir / "proj"
    shutil.copytree(ROOT / "tests" / "t0-data" / "after-03b-hu", root)
    bare = ctx.workdir / "proj.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    for args in (("init", "-q", "-b", "main"), ("add", "conventions.md"), ("commit", "-q", "-m", "init"),
                 ("remote", "add", "origin", str(bare)), ("push", "-q", "origin", "main"),
                 ("switch", "-q", "-c", ER_BRANCH), ("add", "-A"), ("commit", "-q", "-m", "cycle-01: 03b-test-plan"),
                 ("push", "-q", "origin", ER_BRANCH), ("switch", "-q", "-c", f"{ER_BRANCH}--review-02"),
                 ("commit", "-q", "--allow-empty", "-m", "cycle-01: 02-review"),
                 ("push", "-q", "origin", f"{ER_BRANCH}--review-02"), ("fetch", "-q", "origin")):
        git(root, *args)
    r = script(ctx, "cycle-open.py", "--list-open", "--json", cwd=root)
    try:
        data = json.loads(r.stdout)
    except ValueError:
        data = None
    rows = data.get("open", data) if isinstance(data, dict) else data
    branches = sorted(x.get("branch") for x in rows or [])
    if r.returncode != 0 or branches != [ER_BRANCH]:
        problems.append(f"--list-open: expected [{ER_BRANCH}] — rc={r.returncode} {r.stdout[-300:]} {r.stderr[-200:]}")
    return done(ctx, problems)



def _mac_review_skill_fields(ctx):
    """The required field of the two review skills is the `Review and merge` section (`SKILL_REQUIRED_FIELDS`):
    with `PR submission: undecided` the entry stops with `exit 1` and the `/as-project-setup
    review-and-merge` command; with a decided field it goes on."""
    problems = []
    root = project(ctx, conventions(pr="undecided"), cycle="cycle-01-x", branch="feature/cycle-01-x")
    for skill in ("as-external-review-create", "as-external-review-process"):
        r = script(ctx, "main-ahead-check.py", "--skill", skill, "--cycle", "specs/cycle-01-x", cwd=root)
        expect(r, 1, "/as-project-setup review-and-merge", problems=problems, label=f"{skill}, undecided")
    (root / "conventions.md").write_text(conventions(pr="yes"), encoding="utf-8")
    for skill in ("as-external-review-create", "as-external-review-process"):
        r = script(ctx, "main-ahead-check.py", "--skill", skill, "--cycle", "specs/cycle-01-x", cwd=root)
        expect(r, 0, problems=problems, label=f"{skill}, decided")
    return done(ctx, problems)



REVIEW_SKIP = "nem a ciklus PR-je"


def _ci_review_setup(ctx, problems, name, provider, target_field=None):
    """The centralized project with a review branch (`feature/cycle-01-x--review-02`, pushed), with the
    stubs and a fake `claude` that writes its call into a marker file."""
    conv = _ce_conv("none — a felhasználó utasítása, 2026-10-14", "none") + MS.format(
        provider="GitHub" if provider == "github" else "GitLab", merge="squash")
    if target_field:
        conv = conv.replace("- **PR submission:** yes", f"- **PR submission:** yes\n- **PR target branch:** `{target_field}`")
    root, path = _ce_setup(ctx, problems, name, conv, "none",
                           install_args=() if provider == "github" else ("--git-provider", "gitlab"))
    git(root, "switch", "-q", "-c", "feature/cycle-01-x--review-02")
    (root / "specs" / "cycle-01-x" / "spec.md").write_text("# Spec\n\n**Státusz:** `Piszkozat`\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 02-review")
    git(root, "push", "-q", "origin", "feature/cycle-01-x--review-02")
    fake = ctx.workdir / f"{name}-agent"
    fake.mkdir(exist_ok=True)
    marker = ctx.workdir / f"{name}-agent-called"
    (fake / "claude").write_text(f"#!/bin/sh\ntouch '{marker}'\nexit 0\n", encoding="utf-8")
    (fake / "claude").chmod(0o755)
    return root, f"{fake}{os.pathsep}{GLAB_STUB}{os.pathsep}{path}", marker


def _ci_review_run(ctx, root, path, provider, head, base, *args, secrets=True):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("SONAR_", "AS_", "GH_STUB", "GLAB_STUB",
                                                                    "CI_", "GITLAB_", "GITHUB_", "GH_TOKEN"))}
    env.update(GIT_ENV, PATH=path, AS_HEAD_REF=head, AS_BASE_REF=base, AS_PROVIDER=provider)
    if secrets:
        env.update(GH_TOKEN="t0", GITLAB_TOKEN="t0", ANTHROPIC_API_KEY="t0")
    else:
        env.pop("ANTHROPIC_API_KEY", None)
    return ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), *args], cwd=root, env=env,
                   stdin_devnull=True, timeout=300)


def _ci_review_pr_skip(ctx):
    """The PR of the external review of the spec / plan (`feature/cycle-01-x--review-02` → `feature/cycle-01-x`)
    on GitHub and on GitLab: the runner exits with `exit 0` and one line even without a token and an agent — there is
    no write in the stub's log (comment, status), no agent call."""
    problems = []
    for provider in ("github", "gitlab"):
        root, path, marker = _ci_review_setup(ctx, problems, f"rv-{provider}", provider)
        r = _ci_review_run(ctx, root, path, provider, "feature/cycle-01-x--review-02", "feature/cycle-01-x",
                           secrets=False)
        expect(r, 0, REVIEW_SKIP, problems=problems, label=f"{provider}: review-PR")
        if marker.exists():
            problems.append(f"{provider}: the agent started on the review PR")
        tool = "gh" if provider == "github" else "glab"
        log = Path(str(ctx.workdir / f"rv-{provider}.git") + f".{tool}-stub.log")
        text = log.read_text(encoding="utf-8") if log.is_file() else ""
        if any(w in text for w in ("comment", "note", "statuses", "merge")):
            problems.append(f"{provider}: a write on the stub on the review PR — {text[-300:]}")
    return done(ctx, problems)


def _ci_setup_pr_skip(ctx):
    """The PR of the project setup (`feature/project-setup` → `main`, without a cycle): the runner exits with
    `exit 0` and one line even without a token and an agent; there is no agent call."""
    problems = []
    root, path, marker = _ci_review_setup(ctx, problems, "sp-github", "github")
    git(root, "switch", "-q", "-c", "feature/project-setup")
    (root / "conventions.md").write_text((root / "conventions.md").read_text(encoding="utf-8") + "\n", encoding="utf-8")
    git(root, "commit", "-q", "-am", "setup"); git(root, "push", "-q", "origin", "feature/project-setup")
    r = _ci_review_run(ctx, root, path, "github", "feature/project-setup", "main", secrets=False)
    expect(r, 0, "projekt-beállítás PR-je", problems=problems, label="setup-PR")
    if marker.exists():
        problems.append("the agent started on the setup PR")
    return done(ctx, problems)


def _ci_review_pr_wrong_base(ctx):
    """The review branch opened onto the main branch (`feature/cycle-01-x--review-02` → `main`): no early exit,
    the runner walks the full path (the plan of `--dry-run`)."""
    problems = []
    root, path, marker = _ci_review_setup(ctx, problems, "rv-wb", "github")
    r = _ci_review_run(ctx, root, path, "github", "feature/cycle-01-x--review-02", "main", "--dry-run")
    if REVIEW_SKIP in (r.stdout or "") + (r.stderr or ""):
        problems.append("the review PR opened onto the main branch exited early")
    expect(r, 0, "DRY-RUN", problems=problems, label="review branch → main")
    return done(ctx, problems)


def _ci_cycle_pr_bad_target(ctx):
    """A real cycle PR (`feature/cycle-01-x` → `main`) does not exit early even with a wrong `PR target branch`
    field: the recognition comes from the pair of the source and the target branch, it does not read the field."""
    problems = []
    root, path, marker = _ci_review_setup(ctx, problems, "rv-bt", "github", target_field="feature/cycle-01-x")
    git(root, "switch", "-q", "feature/cycle-01-x")
    r = _ci_review_run(ctx, root, path, "github", "feature/cycle-01-x", "main", "--dry-run")
    if REVIEW_SKIP in (r.stdout or "") + (r.stderr or ""):
        problems.append("the cycle PR exited early next to the wrong field")
    expect(r, 0, "DRY-RUN", problems=problems, label="cycle PR, wrong PR target branch")
    return done(ctx, problems)


def _pr1_missing_any_lang(ctx):
    """The „does not exist” marker of `PR1` (`hianyzik`) is language-independent: with a Hungarian and an English
    `lang-keys.json` it is true for a missing script, and false for an existing but non-executable one — the gate
    of `03b` uses this to exempt the script created by the plan (in an English install too)."""
    problems = []
    status = json.loads((ROOT / "prompts/lang/status-keys.json").read_text(encoding="utf-8"))
    for lang in ("hu", "en"):
        d = ctx.workdir / f"pr1-{lang}"
        sd = d / "scripts"
        shutil.copytree(ROOT / "prompts/scripts", sd, ignore=shutil.ignore_patterns("__pycache__"))
        sl = status.get(lang) or {}
        (sd / "lang-keys.json").write_text(json.dumps(dict({"lang": lang}, **sl), ensure_ascii=False), encoding="utf-8")
        (d / "present.sh").write_text("echo hi\n", encoding="utf-8")
        probe = ("import sys, json; sys.path.insert(0, 'scripts'); import doc_parsers as dp; "
                 "print(json.dumps([(k, m) for _s, k, m in dp._script_problems("
                 "'test/e2e/e2e-up.sh; ./present.sh')]))")
        r = subprocess.run([sys.executable, "-c", probe], cwd=d, capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            problems.append(f"{lang}: {r.stderr.strip()[-200:]}")
            continue
        kinds = [k for k, _m in json.loads(r.stdout)]
        if kinds != ["missing", "not_executable"]:
            problems.append(f"{lang}: the kinds {kinds} (expected: missing, not_executable)")
    return done(ctx, problems)


CASES = [
    ("doc-parsers/pr1-missing-any-lang", _pr1_missing_any_lang),
    ("main-ahead-check/old-format-add-cycles", _mac_old_format("as-add-cycles")),
    ("main-ahead-check/cycle-prereq", _mac_cycle_prereq),
    ("main-ahead-check/old-format-merge", _mac_old_format("as-merge")),
    ("main-ahead-check/old-format-report-bug", _mac_old_format("as-report-bug")),
    ("main-ahead-check/old-format-ci", _mac_old_format("as-write-spec", env={"AS_CI_RUN": "1"})),
    ("main-ahead-check/old-format-sync", _mac_old_format_sync),
    ("main-ahead-check/old-format-2", _mac_format_2),
    ("main-ahead-check/format-only", _mac_format_only),
    ("main-ahead-check/instance-lines", _mac_instance_lines),
    ("main-ahead-check/old-format-3", _mac_format_3),
    ("report-gate-check/remote-only-dev-test", _rg_remote_only),
    ("report-gate-check/missing-ran-category", _rg_missing_ran),
    ("report-gate-check/copy", _rg_copy),
    ("report-gate-check/glob", _rg_glob),
    ("report-gate-check/no-results", _rg_no_results),
    ("report-gate-check/old-table", _rg_old_table),
    ("report-gate-check/header", _rg_header),
    ("report-gate-check/pipes", _rg_pipes),
    ("worktree-setup/alespec-docs", _wts_alespec_docs),
    ("pr-round/fresh-not-moved", _fr_not_moved),
    ("pr-round/fresh-sandbox-free", _fr_sandbox_free),
    ("pr-round/fresh-code-after", _fr_code_after),
    ("pr-round/fresh-main-ahead", _fr_main_ahead),
    ("pr-round/fresh-local-ahead", _fr_local_ahead),
    ("pr-round/fresh-fetch-failed", _fr_fetch_failed),
    ("pr-round/fresh-quick-flow", _fr_quick_flow),
    ("validate-gate-check/pr-ready", _vg_pr_ready),
    ("pr-round/skip-framework-files", _fr_skip_framework_files),
    ("pr-round/fresh-after-fix-loop", _fl_fresh),
    ("pr-round/skip-after-fix-loop", _fl_skip),
    ("pr-round/no-fingerprint-reason", _nf_reason),
    ("pr-round/fresh-untracked-ignored", _fr_untracked_ignored),
    ("pr-round/fresh-untracked-left", _fr_untracked_left),
    ("pr-round/skip-untracked-left", _fr_skip_untracked_left),
    ("pr-round/fresh-old-formula-no-tree", _fr_old_formula_no_tree),
    ("run-tests/untracked-warning", _rt_untracked_warning),
    ("validate-gate-check/untracked-not-revalidate", _vg_untracked_not_revalidate),
    ("run-tests/code-fingerprint", _rt_code_fingerprint),
    ("run-tests/junit-glob", _rt_junit_glob),
    ("framework-files/ignored-excluded-dir", _ff_ignored_excluded_dir),
    ("framework-files/gitignore-not-code", _ff_gitignore_not_code),
    ("framework-files/ignored-untracked-dropped", _ff_ignored_untracked_dropped),
    ("framework-files/racy-index", _ff_racy_index),
    ("run-tests/failed-round", _rt_failed_round),
    ("validate-gate-check/revalidate", _vg_revalidate),
    ("validate-gate-check/no-fingerprint", _vg_no_fingerprint),
    ("run-tests/dev-test-attempts", _dtr_attempts),
    ("run-tests/dev-deploy-pass", _dd_pass),
    ("run-tests/dev-deploy-skip-reasons", _dd_skip_reasons),
    ("run-tests/dev-deploy-fail-diag", _dd_fail_diag),
    ("run-tests/dev-deploy-env-error", _dd_env_error),
    ("run-tests/dev-deploy-rollback-on-stop", _dd_rollback_on_stop),
    ("run-tests/dev-deploy-pr-validate-skip", _dd_pr_validate_skip),
    ("validate-gate-check/diff-deploy-drift", _vg_diff_deploy_drift),
    ("run-tests/quick-flow-deploy-conditions", _rt_quick_flow_deploy_conditions),
    ("run-tests/deploy-trial-no-sandbox", _rt_trial_no_sandbox),
    ("run-tests/deploy-trial-no-dev-deploy", _rt_trial_no_dev_deploy),
    ("run-tests/deploy-trial-no-package-smoke", _rt_trial_no_package_smoke),
    ("run-tests/deploy-trial-ci-runs-sandbox", _rt_trial_ci_runs_sandbox),
    ("run-tests/deploy-affected-two-lines", _rt_deploy_affected_two_lines),
    ("run-tests/quick-flow-missing-field-yes", _rt_quick_flow_missing_field_yes),
    ("analyze-gate-check/da1-trial-missing", _ag_da1_trial_missing),
    ("analyze-gate-check/da1-trial-no-without-reason", _ag_da1_trial_no_without_reason),
    ("analyze-gate-check/da2-da4-off-on-no", _ag_da2_da4_off_on_no),
    ("validate-gate-check/start-trial-missing", _vg_start_trial_missing),
    ("validate-gate-check/start-trial-missing-pr-validate-ok", _vg_start_trial_missing_pr_validate_ok),
    ("validate-gate-check/expected-no-sandbox-on-no", _vg_expected_no_sandbox_on_no),
    ("pr-round/skip-deploy-trial-no-refused", _fr_skip_trial_no_refused),
    ("run-tests/deploy-not-managed", _rt_deploy_not_managed),
    ("docs-tree-check/index-order", _dg_index_order),
    ("docs-tree-check/point-reference", _dg_point_reference),
    ("version-bump/no-product-change", _vb_no_product_change),
    ("cycle-status/no-bump", _cs_no_bump),
    ("ci-run-review-merge/ce4b-none", _ci_ce4b_none),
    ("round-log/support-round-pass", _rl_support_round_pass),
    ("failure-counter/support-round-pass", _fc_support_round_pass),
    ("phase-close/support-round", _pcl_support_round),
    ("pr-round/fresh-support-round", _fr_fresh_support_round),
    ("pr-round/skip-support-round", _fr_skip_support_round),
    ("validate-gate-check/support-round-pass", _vg_support_round_pass),
    ("validate-gate-check/support-round-product-since", _vg_support_round_product_since),
    ("validate-gate-check/support-no-quick-category", _vg_support_no_quick_category),
    ("validate-gate-check/support-quick-dev-test-only", _vg_support_quick_dev_test_only),
    ("validate-gate-check/support-qf-no-categories", _vg_support_qf_no_categories),
    ("validate-gate-check/qf-inventory", _vg_qf_inventory),
    ("run-tests/product-change-none", _pc_none),
    ("run-tests/product-change-support-only", _pc_support_only),
    ("run-tests/product-change-mixed", _pc_mixed),
    ("run-tests/product-change-deploy-override", _pc_deploy_override),
    ("run-tests/product-change-base", _pc_base),
    ("run-tests/product-change-bump-only-excluded", _pc_bump_only_excluded),
    ("run-tests/product-change-bump-and-cycle-change", _pc_bump_and_cycle_change),
    ("run-tests/product-change-untracked", _pc_untracked),
    ("run-tests/product-change-readme", _pc_readme),
    ("run-tests/product-change-conventions-support-only", _pc_conventions_support_only),
    ("run-tests/product-change-conventions-other-section", _pc_conventions_other_section),
    ("run-tests/dev-deploy-dev-test-folder", _dd_dev_test_folder),
    ("analyze-gate-check/l37-deploy-tls", _l37_deploy_tls),
    ("analyze-gate-check/l37-marks", _l37_marks),
    ("analyze-gate-check/l37-training-profile", _l37_training_profile),
    ("analyze-gate-check/l37-training-cycle", _l37_training_cycle),
    ("run-tests/dev-deploy-attempt-block", _dd_attempt_block),
    ("run-tests/deploy-failure-no-rollback", _dd_deploy_failure_no_rollback),
    ("validate-gate-check/dev-deploy-expected", _vg_dev_deploy_expected),
    ("run-tests/dev-test-exit-codes", _dtr_exit_codes),
    ("run-tests/dev-test-skip-gate", _dtr_deploy_skip_gate),
    ("failed-validation/env-open", _fv_env_open),
    ("failed-validation/close-user-skip", _fv_close_user_skip),
    ("run-tests/dev-test-user-skip", _dtr_user_skip),
    ("phase-close/stop-kinds", _pcl_stop_kinds),
    ("phase-close/synchronize-validated", _pcl_sync_validated),
    ("analyze-gate-check/dev-test-local", _dt_plan_gate),
    ("run-tests/dev-test-local-lint", _dt_lint),
    ("run-tests/dev-test-local-phase", _dt_phase),
    ("framework-files/alespec-plugins", _pl_project_owned),
    ("install-helper/plugins-upgrade", _install_plugins_upgrade),
    ("install-helper/plugin-list-marked-forms", _install_plugin_marked_forms),
    ("install-helper/history-forms", _history_forms),
    ("install-helper/history-discover", _history_discover),
    ("install-helper/history-update", _history_update),
    ("install-helper/history-real-file", _history_real_file),
    ("conventions-check/upgrade-7", _cc_upgrade),
    ("conventions-check/upgrade-8-prefix", _cc_upgrade_prefix),
    ("main-ahead-check/suspended", _mac_suspended(True)),
    ("main-ahead-check/suspended-no-vcs", _mac_suspended(False)),
    ("main-ahead-check/undecided-required", _mac_undecided),
    ("main-ahead-check/write-spec-deploy-warning", _mac_deploy_warning),
    ("readers/phase-close-pr-submission", _phase_close_pr),
    ("phase-close/after-merge", _phase_close_after_merge),
    ("phase-close/09a-sdd-mode", _phase_close_09a_sdd),
    ("phase-close/bugfix-resume-09", _pcl_resume_09),
    ("phase-close/bugfix-resume-validated", _pcl_resume_validated),
    ("phase-close/bugfix-resume-09b", _pcl_resume_09b),
    ("phase-close/bugfix-resume-09a-centralized", _pcl_resume_09a_centralized),
    ("phase-close/bugfix-resume-09a-isolated", _pcl_resume_09a_isolated),
    ("phase-close/bugfix-resume-09c", _pcl_resume_09c),
    ("install/agent-gitignore", _agent_gitignore),
    ("plugins/sonar-podman-hidden", _sonar_podman_hidden),
    ("install/training-banner-on-write", _training_banner_on_write),
    ("finish-pr/github", _finish_pr_github),
    ("finish-pr/setup", _finish_pr_setup),
    ("finish-pr/reused-branch", _finish_pr_reused_branch),
    ("setup-branch/modes", _setup_branch),
    ("setup-branch/install-files", _setup_branch_install_files),
    ("phase-close/00-branch", _phase_close_00_branch),
    ("finish-pr/gitlab", _finish_pr_gitlab),
    ("finish-pr/stops", _finish_pr_stops),
    ("phase-close/bugfix-resume-09c-ci", _pcl_resume_09c_ci),
    ("phase-close/bugfix-resume-worktree", _pcl_resume_worktree),
    ("phase-close/bugfix-resume-switch", _pcl_resume_switch),
    ("phase-close/bugfix-resume-other-open", _pcl_resume_other_open),
    ("phase-close/bugfix-no-suspended", _pcl_no_suspended),
    ("phase-close/bugfix-resume-novcs", _pcl_resume_novcs),
    ("phase-close/08-novcs", _pcl_cycle_end_novcs("08")),
    ("phase-close/validate-quick-flow-novcs", _pcl_cycle_end_novcs("validate-quick-flow")),
    ("phase-close/cycle-end-invalid-value", _pcl_cycle_end_invalid),
    ("phase-close/report-bug-not-a-bug", _phase_close_not_a_bug),
    ("readers/deploy-state-https", _deploy_state_https),
    ("readers/deploy-state-trial-contradiction", _deploy_state_contradiction),
    ("readers/deploy-state-no-files-row", _deploy_state_no_files_row),
    ("readers/sandbox-needed", _sandbox_open("needed")),
    ("readers/sandbox-planned", _sandbox_open("planned")),
    ("readers/ci-skip-undecided", _ci_skip_undecided),
    ("ci-run-review-merge/ce-pre-plugins", _ci_pre_plugins),
    ("ci-run-review-merge/after-merge", _ci_after_merge),
    ("ci-run-review-merge/preflight-points", _ci_pre_points),
    ("ci-run-review-merge/before-merge", _ci_before_merge),
    ("ci-run-review-merge/ce-pre-format", _ci_pre_format),
    ("git-preflight/branches", _gp_branches),
    ("git-preflight/no-vcs", _gp_no_vcs),
    ("git-preflight/pull-keeps-secrets", _gp_pull_keeps_secrets),
    ("cycle-open/next-remote", _co_next_remote),
    ("cycle-open/create-forms", _co_create_forms),
    ("cycle-open/jira", _co_jira),
    ("cycle-open/not-template", _co_not_template),
    ("cycle-open/no-vcs", _co_no_vcs),
    ("cycle-open/list-open", _co_list_open),
    ("cycle-open/list-open-was-suspended", _co_list_open_was_suspended),
    ("cycle-open/next-resumable", _co_next_resumable),
    ("phase-commit/roadmap-with-planning", _pcm_roadmap_with_planning),
    ("cycle-ids/priority-tag", _cids_priority_tag),
    ("cycle-renumber/insert-before-running", _crn_insert_before_running),
    ("cycle-renumber/insert-twice", _crn_insert_twice),
    ("cycle-renumber/stops", _crn_stops),
    ("cycle-renumber/running-cycle", _crn_running_cycle),
    ("cycle-renumber/before-planning", _crn_before_planning),
    ("cycle-renumber/guards-and-titles", _crn_guards_and_titles),
    ("roadmap-merge/renumbered", _rmerge_renumbered),
    ("write-scope-check/renumbered-base", _wsc_renumbered_base),
    ("pr-round/renumbered-doc-sync", _pr_renumbered_doc_sync),
    ("contract-guard/renumbered", _cg_renumbered),
    ("main-ahead-check/suspension-priority", _mac_suspension_priority),
    ("phase-close/priority-resume", _pcl_priority_resume),
    ("cycle-open/priority-create", _co_priority_create),
    ("cycle-open/list-open-renamed-remote", _co_list_open_renamed_remote),
    ("phase-commit/table", _pcm_table),
    ("phase-commit/close-gate", _pcm_close_gate),
    ("phase-commit/close-fingerprint-untracked", _cf_untracked),
    ("phase-commit/close-fingerprint-changed", _cf_changed),
    ("phase-commit/close-fingerprint-add", _cf_add),
    ("phase-commit/close-fingerprint-pr-validate", _cf_pr_validate),
    ("phase-commit/close-fingerprint-prestaged", _cf_prestaged),
    ("phase-commit/foreign-specs-untracked", _fs_untracked),
    ("phase-commit/foreign-specs-planning-once", _fs_planning_once),
    ("phase-commit/foreign-specs-own-stage", _fs_own_stage),
    ("phase-commit/implement-code-left", _pcm_implement_code_left),
    ("phase-commit/spec-gate-stamp", _pcm_spec_gate_stamp),
    ("phase-commit/doc-sync-temp", _pcm_doc_sync_temp),
    ("phase-commit/doc-sync-open", _pcm_doc_sync_open),
    ("phase-commit/src1-open", _pcm_src1_open),
    ("phase-commit/src1-roadmap", _pcm_src1_roadmap),
    ("phase-commit/outside-keep", _pcm_outside),
    ("phase-commit/no-vcs", _pcm_no_vcs),
    ("phase-commit/missing-script", _pcm_missing_script),
    ("phase-commit/quick-flow-message", _pcm_quick_flow),
    ("phase-commit/report-bug-secret", _pcm_bugfix_secret),
    ("phase-commit/generated-files", _pcm_generated_files),
    ("secrets-check/paths", _sx_paths),
    ("secrets-check/exception-list", _sx_exceptions),
    ("secrets-check/staged", _sx_staged),
    ("phase-commit/secret-exception", _pcm_secret_exception),
    ("phase-commit/request-file", _pcm_request_file),
    ("alespec-issue/scan-strict", _ai_scan_strict),
    ("alespec-issue/send-gate", _ai_send_gate),
    ("alespec-issue/github-labels", _ai_github_labels),
    ("alespec-issue/no-jira-target", _ai_no_jira),
    ("product-text-check/customer-names", _pt11),
    ("phase-close/copilot-effort", _phase_close_effort),
    ("improvement-gate/issues", _gate_issues),
    ("improvement-gate/next-number-branches", _gate_next_number_branches),
    ("improvement-gate/bilingual", _gate_bilingual),
    ("improvement-gate/can-merge-plan-type", _gate_can_merge_plan_type),
    ("improvement-gate/doc-check", _gate_doc_check),
    ("improvement-gate/release-issues", _gate_release_issues),
    ("product-text-check/description-length", _pt12),
    ("analyze-gate-check/terse-output", _ag_terse),
    ("install/on-demand-deps", _on_demand_deps),
    ("test-substance-check/playwright", _tsc_playwright),
    ("test-substance-check/unittest-pattern", _tsc_unittest_pattern),
    ("test-inventory-check/unittest-paths", _tic_unittest_paths),
    ("test-inventory-check/layout", _tic_layout),
    ("test-inventory-check/step-tests", _tic_step_tests),
    ("test-inventory-check/quick-flow", _tic_quick_flow),
    ("check-log-append/quoted-args", _cla_quoted_args),
    ("ds22-gate-check/cycle-dir", _ds22_cycle_dir),
    ("failure-counter/under-test-report", _fc_misplaced),
    ("main-ahead-check/missing-section", _missing_section),
    ("main-ahead-check/quick-flow-return", _qf_return_gate),
    ("main-ahead-check/quick-flow-return-no-vcs", _qf_return_no_vcs),
    ("phase-commit/quick-flow-pe1", _qf_pe1),
    ("round-log/items-file", _round_log_files),
    ("cycle-status/bug-results", _cs_bug_results),
    ("dod-check/evidence-label", _dod_evidence_label),
    ("dod-check/text-cases", _dod_text_cases),
    ("dod-check/plan-chain", _dod_plan_chain),
    ("dod-check/ti-reuse", _dod_ti_reuse),
    ("dod-check/cmd-plan-chain", _dod_cmd_plan_chain),
    ("manual-test-gate-check/mg12-ti-refs", _mtg_mg12_ti_refs),
    ("manual-test-gate-check/mg13-auto-test-step", _mtg_mg13_auto_test_step),
    ("analyze-gate-check/open-assumption", _ag_open_assumption),
    ("small-change-check/levels", _scc_levels),
    ("cycle-open/small-change", _sc_open),
    ("phase-commit/small-change-merge", _sc_commit("no")),
    ("phase-commit/small-change-pr", _sc_commit("yes")),
    ("phase-commit/small-change-not-ff", _sc_not_ff),
    ("version-bump/small-change", _sc_version),
    ("main-ahead-check/small-change", _sc_entry),
    ("install/python-prefix", _python_prefix),
    ("encoding/cp1252", _cp1252),
    ("list-format-check/series", _lf_series),
    ("list-format-check/errors", _lf_errors),
    ("phase-commit/list-format", _pcm_list_format),
    ("analyze-gate-check/send-back", _ag_send_back),
    ("analyze-gate-check/https-test-list", _ag_https_test_list),
    ("analyze-gate-check/ev5-local-tag", _ag_ev5_local_tag),
    ("analyze-gate-check/ti1-reference", _ag_ti1_reference),
    ("analyze-gate-check/bo1-build-output", _ag_bo1_build_output),
    ("analyze-gate-check/tr-reuse", _ag_tr_reuse),
    ("analyze-gate-check/p4-deleted-task", _ag_p4_deleted_task),
    ("analyze-gate-check/analyzed-state-sha", _ag_analyzed_state_sha),
    ("analyze-gate-check/s3-code-only", _ag_s3_code_only),
    ("analyze-gate-check/deploy-conditions-files", _ag_deploy_conditions_files),
    ("analyze-gate-check/deploy-conditions-config-env", _ag_deploy_conditions_config_env),
    ("analyze-gate-check/deploy-conditions-config-deploy-source", _ag_deploy_conditions_config_deploy_source),
    ("analyze-gate-check/da4-missing-field", _ag_da4_missing_field),
    ("analyze-gate-check/da4-no-dev-test-row", _ag_da4_no_dev_test_row),
    ("analyze-gate-check/da4-dev-config-coverage", _ag_da4_dev_config_coverage),
    ("analyze-gate-check/da4-route-no-pr", _ag_da4_route_no_pr),
    ("analyze-gate-check/da4-deploy-not-ready", _ag_da4_deploy_not_ready),
    ("analyze-gate-check/r1-outside-repo", _ag_r1_outside_repo),
    ("manual-test-gate-check/mg8-outside-repo", _mtg_mg8_outside_repo),
    ("manual-test-gate-check/mg11-ts-refs", _mtg_mg11_ts_refs),
    ("cycle-status/send-back", _cs_send_back),
    ("conventions-check/values", _cc_values),
    ("conventions-check/json", _cc_json),
    ("conventions-check/get", _cc_get),
    ("conventions-check/deploy-conditions", _cc_deploy_conditions),
    ("conventions-check/support-code", _cc_support_code),
    ("main-ahead-check/format-4", _mac_format_4),
    ("main-ahead-check/bad-value", _mac_bad_value),
    ("ci-run-review-merge/ce-pre-values", _ci_pre_values),
    ("ci-run-review-merge/no-merge", _ci_no_merge),
    ("round-log/open-wrong-form", _rl_open_wrong_form),
    ("run-tests/phase-folder-name", _rt_phase_folder),
    ("install/ci-agent-effort", _install_ci_agent_effort),
    ("install/ci-agent-none", _install_ci_agent_none),
    ("alespec-version/format-line-lang", _av_format_line_lang),
    ("cycle-open/planned-behind", _co_planned_behind),
    ("cycle-open/planned-refs", _co_planned_refs),
    ("cycle-open/check-renumber", _co_check_renumber),
    ("cycle-open/drop-planned", _co_drop_planned),
    ("cycle-ids/parse-sort", _cid_parse_sort),
    ("cycle-ids/split", _cid_split),
    ("cycle-open/bugfix-no-running", _co_bugfix_no_running),
    ("cycle-open/bugfix-before-running", _co_bugfix_before_running),
    ("cycle-open/bugfix-before-merged-sub", _co_bugfix_before_merged_sub),
    ("cycle-open/bugfix-before-first", _co_bugfix_before_first),
    ("cycle-open/bugfix-padding", _co_bugfix_padding),
    ("cycle-open/bugfix-before-bugfix", _co_bugfix_before_bugfix),
    ("cycle-open/list-open-subcycle", _co_list_open_subcycle),
    ("cycle-open/bugfix-quick-flow-name", _co_bugfix_quick_flow_name),
    ("cycle-open/check-roadmap-subcycle", _co_check_roadmap_subcycle),
    ("cycle-open/abandon-subcycle", _co_abandon_subcycle),
    ("cycle-open/branch-ref-format", _co_branch_ref_format),
    ("cycle-open/qf-running-cycle", _co_qf_running_cycle),
    ("cycle-open/first-cycle-full", _co_first_cycle_full),
    ("cycle-open/orphan-cycle-folder", _co_orphan_cycle_folder),
    ("main-ahead-check/suspension-subcycle", _mac_suspension_subcycle),
    ("main-ahead-check/suspension-later-bugfix", _mac_suspension_later_bugfix),
    ("roadmap-merge/subcycle-order", _rmerge_subcycle_order),
    ("ci-run-skill/resolve-subcycle", _cis_resolve_subcycle),
    ("version-bump/bugfix-tag", _vb_bugfix_tag),
    ("cycle-status/subcycle-order-and-flow", _cs_subcycle_order_and_flow),
    ("roadmap-close/subcycle-heading", _rcl_subcycle_heading),
    ("run-tests/subcycle-folder", _sub_folder("run-tests")),
    ("analyze-gate-check/subcycle-folder", _sub_folder("analyze-gate-check")),
    ("tc8-gate-check/subcycle-folder", _sub_folder("tc8-gate-check")),
    ("test-inventory-check/subcycle-folder", _sub_folder("test-inventory-check")),
    ("pr-round/subcycle-folder", _sub_folder("pr-round")),
    ("ds22-gate-check/subcycle-folder", _sub_folder("ds22-gate-check")),
    ("cycle-status/subcycle-folder", _sub_folder("cycle-status")),
    ("main-ahead-check/subcycle-folder", _sub_folder("main-ahead-check")),
    ("cycle-open/subcycle-folder", _sub_folder("cycle-open")),
    ("write-scope-check/subcycle-folder", _sub_folder("write-scope-check")),
    ("roadmap-close/subcycle-folder", _sub_folder("roadmap-close")),
    ("phase-close/subcycle-folder", _sub_folder("phase-close")),
    ("git-preflight/subcycle-folder", _sub_folder("git-preflight")),
    ("phase-commit/subcycle-folder", _sub_folder("phase-commit")),
    ("cycle-open/roadmap-errors", _co_roadmap_errors),
    ("cycle-open/history-and-running", _co_history_and_running),
    ("cycle-open/abandon-planned", _co_abandon_planned),
    ("cycle-open/abandon-edges", _co_abandon_edges),
    ("phase-commit/abandon", _pcm_abandon),
    ("phase-commit/ci-skip-ci", _pcm_ci_skip_ci),
    ("ci-run-review-merge/push-skip-guard", _ci_push_skip_guard),
    ("ci-run-skill/resolve-cycle-merged", _cis_resolve_merged),
    ("ci-run-skill/no-merge-skill", _cis_no_merge_skill),
    ("main-ahead-check/pending-proposal", _mac_pending_proposal),
    ("review-diff/framework-files", _rdf_framework_files),
    ("framework-files/platform-dirs", _ff_platform_dirs),
    ("glab-stub/subcommands", _glab_stub),
    ("ci-status/gitlab-post", _cst_gitlab_post),
    ("ci-status/gitlab-token", _cst_gitlab_token),
    ("ci-run-review-merge/gitlab-no-merge", _ci_gitlab_no_merge),
    ("ci-run-review-merge/gitlab-mr-comment", _ci_gitlab_mr_comment),
    ("ci-run-review-merge/gitlab-ci-inputs", _ci_gitlab_ci_inputs),
    ("ci-run-review-merge/gitlab-local-base", _ci_gitlab_local_base),
    ("ci-run-review-merge/local-provider", _ci_local_provider),
    ("ci-run-review-merge/github-compare", _ci_github_compare),
    ("ci-run-skill/pr-exists-provider", _cis_pr_exists_provider),
]


# `T0/completeness` checks these cases (the script's name = the first part of the case).
# The guarantees of the chain of validated and committed code (scenarios and random sequences): `t0chain.py`.
from . import t0chain  # noqa: E402

CASES += [
    ("external-review-check/flow-github", _er_flow("GitHub")),
    ("external-review-check/flow-gitlab", _er_flow("GitLab")),
    ("external-review-check/self-merge-github", _er_self_merge("GitHub")),
    ("external-review-check/self-merge-gitlab", _er_self_merge("GitLab")),
    ("external-review-check/rejected-github", _er_rejected("GitHub")),
    ("external-review-check/rejected-gitlab", _er_rejected("GitLab")),
    ("external-review-check/bots-github", _er_bots("GitHub")),
    ("external-review-check/bots-gitlab", _er_bots("GitLab")),
    ("external-review-check/can-create", _er_can_create),
    ("external-review-check/no-provider", _er_no_provider),
    ("external-review-check/phase-03b-gitlab", _er_phase_03b),
    ("external-review-check/start-github", _er_start("GitHub")),
    ("external-review-check/start-gitlab", _er_start("GitLab")),
    ("external-review-check/close-guard-github", _er_close_guard("GitHub")),
    ("external-review-check/close-guard-gitlab", _er_close_guard("GitLab")),
    ("phase-commit/external-review-only-doc", _pcm_review_only_doc),
    ("phase-commit/external-review-github", _pcm_external_review("GitHub")),
    ("phase-commit/external-review-gitlab", _pcm_external_review("GitLab")),
    ("main-ahead-check/external-review", _mac_external_review),
    ("main-ahead-check/external-review-rejected", _mac_external_review_rejected),
    ("cycle-open/review-branch", _co_review_branch),
    ("main-ahead-check/review-skill-fields", _mac_review_skill_fields),
    ("ci-run-review-merge/review-pr-skip", _ci_review_pr_skip),
    ("ci-run-review-merge/setup-pr-skip", _ci_setup_pr_skip),
    ("ci-run-review-merge/review-pr-wrong-base", _ci_review_pr_wrong_base),
    ("ci-run-review-merge/cycle-pr-bad-target-field", _ci_cycle_pr_bad_target),
    ("gh-stub/review", _gh_stub_review),
    ("glab-stub/review", _glab_stub_review),
]

CASES += t0chain.CASES
# The plugin model: the point runner and the loader.
from . import t0targeted  # noqa: E402

CASES += t0targeted.CASES
from . import t0plugins  # noqa: E402

CASES += t0plugins.CASES
from . import t0plugins_sonar  # noqa: E402

CASES += t0plugins_sonar.CASES
from . import t0plugins_factory  # noqa: E402

CASES += t0plugins_factory.CASES
from . import t0plugins_notify  # noqa: E402

CASES += t0plugins_notify.CASES
from . import t0plugins_jira  # noqa: E402

CASES += t0plugins_jira.CASES
from . import t0plugins_confluence  # noqa: E402

CASES += t0plugins_confluence.CASES
from . import t0plugins_gitleaks  # noqa: E402

CASES += t0plugins_gitleaks.CASES
from . import t0plugins_trivy_fs  # noqa: E402

CASES += t0plugins_trivy_fs.CASES
from . import t0plugins_zap  # noqa: E402

CASES += t0plugins_zap.CASES
from . import t0plugins_testmo  # noqa: E402

CASES += t0plugins_testmo.CASES
from . import t0cli  # noqa: E402

CASES += t0cli.CASES
from . import t0workdir  # noqa: E402

CASES += t0workdir.CASES

# ── training_banner — the training mode's warning ─────────────────────────────

def _tb_tools(ctx, training=True):
    """A copy of the scripts in a platform folder, with the registry (`training_mode`), the
    validation's closing gate with a green stub — like the installed tree."""
    base = ctx.workdir / ("keret-gyakorlo" if training else "keret-normal")
    tools = base / "scripts"
    if not tools.is_dir():
        shutil.copytree(SCRIPTS, tools, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(SCRIPTS.parent / "lang", base / "lang")
        (tools / "validate-gate-check.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
        (tools / "phase-close-links.json").write_text("{}\n", encoding="utf-8")
        info = {"schema": 2, "platform": "claude", "files": {}}
        if training:
            info["training_mode"] = True
        (base / "alespec-install.json").write_text(json.dumps(info) + "\n", encoding="utf-8")
    return tools


def _ta_tools(ctx, training):
    """A copy of the scripts in a platform folder, with the registry — with the real closing gate."""
    base = ctx.workdir / ("ta-gyakorlo" if training else "ta-normal")
    tools = base / "scripts"
    if not tools.is_dir():
        shutil.copytree(SCRIPTS, tools, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(SCRIPTS.parent / "lang", base / "lang")
        info = {"schema": 2, "platform": "claude", "files": {}}
        if training:
            info["training_mode"] = True
        (base / "alespec-install.json").write_text(json.dumps(info) + "\n", encoding="utf-8")
    return tools


def _ta_accept(ctx):
    """Training acceptance (`training-accept.py`): after a failed round the closing gate (`validate-gate-check.py
    --stage close --require-review`) is `exit 1`; in a production install the record cannot be written (`exit 2`);
    in a training install after the record the gate is `exit 0`, the ✗ lines as `⚠ … gyakorló elfogadás`;
    the same record does not count with production scripts; after a newer closed round the record expires."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x")
    gy, normal = _ta_tools(ctx, True), _ta_tools(ctx, False)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    run = lambda tools, name, *a: ctx.run([sys.executable, str(tools / name), *a], cwd=root, env=env,  # noqa: E731
                                          stdin_devnull=True, timeout=120)
    report = f"{cyc}/test-report/validate/validation-report.md"

    def round_(n, result):
        r = run(gy, "round-log.py", "open", report, "--type", "full", "--timestamp", f"2026-12-01 10:0{n}")
        expect(r, 0, problems=problems, label=f"opening round {n}")
        rd = root / cyc / "test-report" / "validate" / f"round-0{n}"
        rd.mkdir(parents=True, exist_ok=True)
        (rd / "close.json").write_text(json.dumps({"steps": [], "findings": [
            {"id": "MF-01", "severity": "Must fix", "what": "a hiba — src/a.py:1", "state": "new"}],
            "decision": "FAIL"}), encoding="utf-8")
        r = run(gy, "round-log.py", "close", report, "--result", result, "--timestamp", f"2026-12-01 10:1{n}",
                "--findings-file", str(rd / "close.json"))
        expect(r, 0, problems=problems, label=f"closing round {n}")

    gate = lambda tools: run(tools, "validate-gate-check.py", cyc, "--folder", "validate", "--stage", "close",  # noqa: E731
                             "--conventions", "conventions.md", "--require-review")
    round_(1, "FAIL")
    expect(gate(gy), 1, "MF-01", problems=problems, label="the gate before the record")
    acc = ("--item", "MF-01", "--reason", "körkorlát", "--timestamp", "2026-12-01 10:20")
    expect(run(normal, "training-accept.py", cyc, *acc), 2, "--training-mode", problems=problems,
           label="in a production install")
    expect(run(gy, "training-accept.py", cyc, *acc), 0, "training-accept.json", problems=problems,
           label="in a training install")
    r = gate(gy)
    expect(r, 0, "MF-01", problems=problems, label="the gate with the record")
    if "\n  ✗ " in r.stdout or "\n  ⚠ " not in r.stdout:
        problems.append(f"a ✗ line is left with the record, or there is no ⚠: {r.stdout[-400:]}")
    expect(gate(normal), 1, problems=problems, label="with production scripts the record does not count")
    round_(2, "FAIL")
    expect(gate(gy), 1, "MF-01", problems=problems, label="after a newer round the record is stale")
    return done(ctx, problems)

# ── T7 — the missing parallel mark (a suggestion) ────────────────────────────

T7_PROBE = r"""
import importlib.util, json, sys
sys.path.insert(0, sys.argv[1])
spec = importlib.util.spec_from_file_location("agc", sys.argv[1] + "/analyze-gate-check.py")
agc = importlib.util.module_from_spec(spec); spec.loader.exec_module(agc)
from lang_keys import fld
class F:
    def __init__(self): self.sug, self.must = [], []
    def add(self, rule, phase, msg): self.must.append(rule)
    def suggest(self, rule, phase, msg): self.sug.append(rule)
out = {}
for name, text in json.loads(sys.stdin.read()).items():
    f = F(); agc.check_parallel_missing(text.replace("{NOPAR}", fld("f_no_parallel")), f)
    out[name] = {"sug": f.sug, "must": f.must}
print(json.dumps(out))
"""


def _ag_t7_parallel_missing(ctx):
    """`T7`: a group with three `[RED]` tasks into three separate files without `⟂` → one `Suggested`
    (never a `Must fix`); the same with the exception line (`<field:f_no_parallel>: …`), or marked, or
    with two tasks only, or a shared file, or three `[GREEN]` tasks → no signal."""
    def group(tasks, extra=""):
        return "## Group 1 — plan [P-A]\n" + extra + "\n" + "\n".join(tasks) + \
            "\n- [ ] T099 [CHECK] Run: `npm test` — plan [P-A]\n"
    red = [f"- [ ] T00{i} [RED] write test {i} — `test/t{i}.test.ts` — plan [P-A] — test [TC-0{i}]" for i in (1, 2, 3)]
    marked = [r.replace(" — plan", " — plan").rstrip() + f" ⟂ {', '.join(f'T00{j}' for j in (1, 2, 3) if j != i)}"
              for i, r in zip((1, 2, 3), red)]
    shared = red[:2] + ["- [ ] T003 [RED] write test 3 — `test/t1.test.ts` — plan [P-A] — test [TC-03]"]
    green = [r.replace("[RED]", "[GREEN]").replace("test/t", "src/m") for r in red]
    texts = {"red3": group(red), "exempt": group(red, "**{NOPAR}:** T002 builds on T001's fixture"),
             "marked": group(marked), "two": group(red[:2]), "shared": group(shared), "green3": group(green)}
    r = ctx.run([sys.executable, "-c", T7_PROBE, str(SCRIPTS)], input=json.dumps(texts), timeout=60)
    try:
        got = json.loads(r.stdout)
    except ValueError:
        return Result("fail", f"probe: rc={r.returncode} {r.stderr[-300:]}")
    problems = []
    want = {"red3": ["T7"], "exempt": [], "marked": [], "two": [], "shared": [], "green3": []}
    for name, sug in want.items():
        if got[name]["sug"] != sug or "T7" in got[name]["must"]:
            problems.append(f"{name}: suggested={got[name]['sug']} must={got[name]['must']} (expected {sug}, no Must fix)")
    return done(ctx, problems)


# ── the common reader of the training acceptance ─────────────────────────────

# The scripts that decide from the verdict of `validate/`, `dev-test/` or `pr-validate/`: they read
# the round report (`rr.closed_rounds`, `rr.report_path(`) or keep their own `last_closed_round`.
# Each must ask `training_banner.training_accepted`; nobody may load `training-accept.py` itself.
VERDICT_READER_RE = re.compile(r"\brr\.(?:closed_rounds|report_path)\(|^def last_closed_round\b", re.MULTILINE)
OWN_LOADER_RE = re.compile(r"training-accept\.py[\"']\s*\)|spec_from_file_location\([^)]*training.accept")
# named exceptions, with the reason
READER_EXCEPTIONS = {
    "round_report.py": "the definition of the report reader itself",
    "training-accept.py": "the writer of the record (its `active()` delegates to the common reader)",
    "contract-guard.py": "the contract guard compares review IDs of the rounds, it does not judge a verdict",
    "training_banner.py": "the common reader itself",
}


def reader_inventory_problems(scripts_dir):
    """The verdict readers that bypass the common reader, and the own loaders of the record."""
    problems = []
    for path in sorted(Path(scripts_dir).glob("*.py")):
        text = path.read_text(encoding="utf-8")
        if OWN_LOADER_RE.search(text) and path.name != "training-round.py":
            problems.append(f"{path.name}: loads training-accept.py itself — use training_banner.training_accepted")
        if path.name in READER_EXCEPTIONS:
            continue
        if VERDICT_READER_RE.search(text) and "training_banner.training_accepted" not in text:
            problems.append(f"{path.name}: decides from a round verdict without training_banner.training_accepted")
    return problems


def _ta_reader_inventory(ctx):
    """The reader inventory: every script that decides from a round verdict calls
    `training_banner.training_accepted`, and no script loads `training-accept.py` itself — green
    on the product; red on a copy where one reader gets its own loader back."""
    problems = [f"product: {p}" for p in reader_inventory_problems(SCRIPTS)]
    copy = ctx.workdir / "scripts"
    shutil.copytree(SCRIPTS, copy, ignore=shutil.ignore_patterns("__pycache__"))
    target = copy / "phase-close.py"
    text = target.read_text(encoding="utf-8").replace("training_banner.training_accepted", "_own_accept")
    text += ("\n\ndef _own_accept(cycle, folder):\n    import importlib.util\n"
             "    spec = importlib.util.spec_from_file_location(\"ta\", HERE / \"training-accept.py\")\n"
             "    return spec\n")
    target.write_text(text, encoding="utf-8")
    bad = reader_inventory_problems(copy)
    if not any("phase-close.py" in b for b in bad):
        problems.append(f"an own loader put back into phase-close.py was not caught: {bad}")
    return done(ctx, problems)


def _ta_readers_accept(ctx):
    """After the training acceptance at the round limit (the last closed round FAIL), the readers
    that judge the verdict see the cycle as validated: `phase-close.py validated()` (the
    synchronize-cycle branch) and `pr-round.py _green_round()`; with the normal scripts the same
    tree is not validated."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x")
    gy, normal = _ta_tools(ctx, True), _ta_tools(ctx, False)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    run = lambda tools, name, *a: ctx.run([sys.executable, str(tools / name), *a], cwd=root, env=env,  # noqa: E731
                                          stdin_devnull=True, timeout=120)
    report = f"{cyc}/test-report/validate/validation-report.md"
    expect(run(gy, "round-log.py", "open", report, "--type", "full", "--timestamp", "2026-12-01 10:01"), 0,
           problems=problems, label="open the round")
    rd = root / cyc / "test-report" / "validate" / "round-01"
    rd.mkdir(parents=True, exist_ok=True)
    (rd / "close.json").write_text(json.dumps({"steps": [], "findings": [
        {"id": "MF-01", "severity": "Must fix", "what": "x — src/a.py:1", "state": "new"}],
        "decision": "FAIL"}), encoding="utf-8")
    (rd / "results.json").write_text(json.dumps({"commit": "abc1234"}), encoding="utf-8")
    expect(run(gy, "round-log.py", "close", report, "--result", "FAIL", "--timestamp", "2026-12-01 10:11",
               "--findings-file", str(rd / "close.json")), 0, problems=problems, label="close the round")

    probe = ("import importlib.util, sys; from pathlib import Path\n"
             "tools = Path(sys.argv[1]); sys.path.insert(0, str(tools))\n"
             "def load(n):\n"
             "    spec = importlib.util.spec_from_file_location(n.replace('-', '_'), tools / n)\n"
             "    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m\n"
             "pc = load('phase-close.py'); pr = load('pr-round.py')\n"
             "c = Path(sys.argv[2]); last, data, commit, why = pr._green_round(c)\n"
             "print('validated=%s green_commit=%s' % (pc.validated(c), commit))\n")

    def readers(tools):
        r = ctx.run([sys.executable, "-c", probe, str(tools), cyc], cwd=root, env=env, stdin_devnull=True,
                    timeout=120)
        return r.stdout.strip() + r.stderr.strip()[-300:]
    before = readers(gy)
    if "validated=False green_commit=None" not in before:
        problems.append(f"before the acceptance (training): {before}")
    expect(run(gy, "training-accept.py", cyc, "--item", "MF-01", "--reason", "round limit", "--timestamp",
               "2026-12-01 10:20"), 0, problems=problems, label="the acceptance")
    after = readers(gy)
    if "validated=True green_commit=abc1234" not in after:
        problems.append(f"after the acceptance (training): {after}")
    plain = readers(normal)
    if "validated=False green_commit=None" not in plain:
        problems.append(f"after the acceptance (normal scripts): {plain}")
    return done(ctx, problems)


def _ta_stopped(ctx):
    """E8 — `training-accept.py --stopped`: a validation stopped (`FAIL (megállt)`) with a failure description;
    in a production installation the record → `exit 2`; without `--failure` → `exit 2`; in a training
    installation the record (`stopped: true`), and after it the closing gate (`validate-gate-check.py --stage
    close`) → `exit 0` with ⚠ lines, `phase-close.py validated()` and `pr-round.py _green_round()` let it
    through, and `cycle-status.py` says "closed with a training acceptance (the validation stopped)"; the same
    tree with the production scripts stops. A stop before the first round: the record has no round, and
    `validated()` lets it through in training mode only."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x")
    gy, normal = _ta_tools(ctx, True), _ta_tools(ctx, False)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    run = lambda tools, name, *a: ctx.run([sys.executable, str(tools / name), *a], cwd=root, env=env,  # noqa: E731
                                          stdin_devnull=True, timeout=120)
    report = f"{cyc}/test-report/validate/validation-report.md"
    probe = ("import importlib.util, sys; from pathlib import Path\n"
             "tools = Path(sys.argv[1]); sys.path.insert(0, str(tools))\n"
             "def load(n):\n"
             "    spec = importlib.util.spec_from_file_location(n.replace('-', '_'), tools / n)\n"
             "    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m\n"
             "pc = load('phase-close.py'); pr = load('pr-round.py')\n"
             "c = Path(sys.argv[2]); last, data, commit, why = pr._green_round(c)\n"
             "print('validated=%s green_commit=%s' % (pc.validated(c), commit))\n")

    def readers(tools, cycle=cyc):
        r = ctx.run([sys.executable, "-c", probe, str(tools), cycle], cwd=root, env=env, stdin_devnull=True,
                    timeout=120)
        return r.stdout.strip() + r.stderr.strip()[-300:]

    # a stop before the first round: no closed round, only the failure description
    early = "specs/cycle-02-y"
    (root / early / "test-report" / "validate").mkdir(parents=True)
    (root / early / "test-report" / "validate" / "failed-validation-01.md").write_text("# x\n", encoding="utf-8")
    stop0 = ("--stopped", "--failure", f"{early}/test-report/validate/failed-validation-01.md",
             "--reason", "env error", "--timestamp", "2026-12-09 10:00")
    expect(run(gy, "training-accept.py", early, *stop0), 0, "training-accept.json", problems=problems,
           label="a stop before the first round")
    if "validated=True" not in readers(gy, early) or "validated=False" not in readers(normal, early):
        problems.append(f"before the first round: {readers(gy, early)} / {readers(normal, early)}")

    expect(run(gy, "round-log.py", "open", report, "--type", "full", "--timestamp", "2026-12-09 10:01"), 0,
           problems=problems, label="open the round")
    rd = root / cyc / "test-report" / "validate" / "round-01"
    rd.mkdir(parents=True, exist_ok=True)
    (rd / "close.json").write_text(json.dumps({"steps": [], "findings": [
        {"id": "MF-01", "severity": "Must fix", "what": "x — src/a.py:1", "state": "new"}],
        "decision": "FAIL"}), encoding="utf-8")
    (rd / "results.json").write_text(json.dumps({"commit": "abc1234"}), encoding="utf-8")
    expect(run(gy, "round-log.py", "close", report, "--result", "FAIL", "--final", "FAIL (megállt)",
               "--timestamp", "2026-12-09 10:11", "--findings-file", str(rd / "close.json")), 0,
           problems=problems, label="close the round, stopped")
    failure = root / cyc / "test-report" / "validate" / "failed-validation-01.md"
    failure.write_text("# Failed validation 01\n", encoding="utf-8")
    stop = ("--stopped", "--failure", str(failure), "--item", "MF-01", "--reason", "the environment is missing",
            "--timestamp", "2026-12-09 10:20")
    gate = lambda tools: run(tools, "validate-gate-check.py", cyc, "--folder", "validate", "--stage", "close",  # noqa: E731
                             "--conventions", "conventions.md")
    expect(gate(gy), 1, "MF-01", problems=problems, label="the gate before the record")
    expect(run(normal, "training-accept.py", cyc, *stop), 2, "--training-mode", problems=problems,
           label="production installation")
    expect(run(gy, "training-accept.py", cyc, "--stopped", "--reason", "x", "--timestamp", "2026-12-09 10:20"), 2,
           "--failure", problems=problems, label="--stopped without --failure")
    expect(run(gy, "training-accept.py", cyc, *stop), 0, "failed-validation-01.md", problems=problems,
           label="the stopped record")
    rec = json.loads((root / cyc / "test-report" / "validate" / "training-accept.json").read_text(encoding="utf-8"))
    if rec.get("stopped") is not True or rec.get("failure") != "failed-validation-01.md" or rec.get("round") != 1:
        problems.append(f"the record: {rec}")
    r = gate(gy)
    expect(r, 0, "MF-01", "a validálás megállt", problems=problems, label="the gate with the record")
    if "\n  ✗ " in r.stdout:
        problems.append(f"a ✗ line is left with the record: {r.stdout[-400:]}")
    expect(gate(normal), 1, problems=problems, label="the gate with the production scripts")
    if "validated=True green_commit=abc1234" not in readers(gy):
        problems.append(f"the readers (training): {readers(gy)}")
    if "validated=False green_commit=None" not in readers(normal):
        problems.append(f"the readers (production): {readers(normal)}")
    r = run(gy, "cycle-status.py", cyc)
    expect(r, 0, "lezárva gyakorló elfogadással (a validálás megállt)", "failed-validation-01.md",
           problems=problems, label="cycle-status")
    r = run(normal, "cycle-status.py", cyc)
    if "lezárva gyakorló elfogadással" in r.stdout:
        problems.append("cycle-status with the production scripts shows the acceptance")
    return done(ctx, problems)

AN_TRAINING_PROBE = r"""
import importlib.util, sys, io, contextlib; from pathlib import Path
tools = Path(sys.argv[1]); sys.path.insert(0, str(tools))
def load(n):
    spec = importlib.util.spec_from_file_location(n.replace('-', '_'), tools / n)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
ag = load('analyze-gate-check.py'); cs = load('cycle-status.py')
c = Path(sys.argv[2]); fld, sec, st = ag.fld, ag.sec, ag.st
cols = [fld(k) for k in ("f_an_id", "f_category", "f_severity", "f_an_short", "f_target_phase", "f_user_requested")]
report = "\n".join([
    "# Cycle 01: x — Analyze report", "",
    "**%s:** %s" % (fld("f_status"), st("pass_training")),
    "**%s:** 2026-12-09 10:00" % fld("f_run_at"), "**%s:** x" % fld("f_current_step"),
    "**%s:** 1 / 1" % fld("f_iterations"), "**%s:** —" % fld("f_analyzed_state"), "",
    "## %s" % sec("loop_log"), "", "### %s 1" % sec("an_iteration"), "",
    "#### %s" % sec("an_findings"), "",
    "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols),
    "| `AX-01` | x | %s (`MK3`) | x | 04-tasks | x |" % st("must_fix"), ""])
(c / "analyze").mkdir(parents=True, exist_ok=True)
(c / "analyze" / "analyze-report.md").write_text(report, encoding="utf-8")
def gate():
    f = ag.Findings()
    with contextlib.redirect_stdout(io.StringIO()):
        ag.check_report(c, report, f)
    msgs = [m for _, _, m in f.items]
    return (any(st("pass_training") in m and "/as-analyze" in m for m in msgs),
            any("implement-input-from-prev.md" in m and "AX-01" in m for m in msgs))
status_flag, handoff_before = gate()
(c / "implement-input-from-prev.md").write_text("- [ ] I01 — `AX-01` · x _(05-analyze)_\n", encoding="utf-8")
_, handoff_after = gate()
(c / "implement-input-from-prev.md").unlink()
_, phases, *_ = cs.analyze_cycle(c)
state = dict(phases).get(cs.ui("ph_analyze"))
print("status_flag=%s handoff_before=%s handoff_after=%s analyze_done=%s" % (
    status_flag, handoff_before, handoff_after, state == cs.DONE))
"""


def _an_training_accept(ctx):
    """The training `05` closes with `<status:pass_training>` when a `Must fix` stays open (E3, E4, E14).
    In a training installation the report gate takes the status, and asks that every open `Must fix`
    item is in `implement-input-from-prev.md`; `cycle-status.py` (and through it `phase-close.py`)
    sees the analysis as done. In a production installation the same report is an unknown status: the
    gate stops, the analysis stays in progress."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x", vcs=False)
    env = dict(os.environ)
    for training, want in ((True, "status_flag=False handoff_before=True handoff_after=False analyze_done=True"),
                           (False, "status_flag=True handoff_before=False handoff_after=False analyze_done=False")):
        r = ctx.run([sys.executable, "-c", AN_TRAINING_PROBE, str(_ta_tools(ctx, training)), cyc], cwd=root,
                    env=env, stdin_devnull=True, timeout=120)
        out = (r.stdout.strip() + r.stderr.strip()[-300:])
        if want not in out:
            problems.append(f"{'training' if training else 'production'}: want `{want}`, got: {out}")
    return done(ctx, problems)


def _trr_flow(ctx):
    """The training round runner (`training-round.py`): in a production install every subcommand is `exit 2`;
    in a training install `close` closes from the round's machine data and the review — a failed test and `MF-01`
    → `exit 1`, the work list with the two fixers, `SG-01` „nem javítjuk”; round 2 (only one unproven
    DoD; the review brings an `MF-01 — lezárva` line among the previous round's items, which is not an open Must fix) → `exit 3`, the
    previous round's `MF-01` closed; after `accept` the closing gate lets it through, and `cycle-status.py` shows the validation as DONE
    (with production scripts the same is IN PROGRESS)."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x")
    gy, normal = _ta_tools(ctx, True), _ta_tools(ctx, False)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    run = lambda tools, *a: ctx.run([sys.executable, str(tools / "training-round.py"), *a], cwd=root,  # noqa: E731
                                    env=env, stdin_devnull=True, timeout=120)
    for sub in ("run", "close", "fix-begin", "accept"):
        expect(run(normal, sub, cyc), 2, "--training-mode", problems=problems, label=f"production: {sub}")
    report = f"{cyc}/test-report/validate/validation-report.md"
    base = root / cyc / "test-report" / "validate"

    def open_round(n, items, review):
        r = ctx.run([sys.executable, str(gy / "round-log.py"), "open", report, "--type",
                     "full" if n == 1 else "quick", "--timestamp", f"2026-12-01 10:0{n}"], cwd=root, env=env,
                    stdin_devnull=True, timeout=60)
        expect(r, 0, problems=problems, label=f"opening round {n}")
        rd = base / f"round-0{n}"
        rd.mkdir(parents=True, exist_ok=True)
        (rd / "training-round.json").write_text(json.dumps({"type": "full" if n == 1 else "quick", "round": n,
                                                            "items": items, "dod": []}), encoding="utf-8")
        if review is not None:
            (rd / "code-review.md").write_text(review, encoding="utf-8")
        return rd

    test_item = {"id": "test_a", "what": "bukott teszt (unit)", "fixer": "as-implement-fixer", "check": "pytest"}
    # the plugin item's text goes into the work list in full (the essence of Sonar's coverage item is at the end)
    long_text = "x" * 700 + " sonar.tests=src/test/java VÉGE"
    plugdir = base / "round-01" / "plugins" / "validate_scan"
    plugdir.mkdir(parents=True, exist_ok=True)
    (plugdir / "plugin-run-summary.json").write_text(json.dumps({"results": [
        {"instance": "02-sonar", "status": "FAIL_FIXABLE", "out_dir": "x",
         "items": [{"id": "qg:new_coverage", "text": long_text}]}]}), encoding="utf-8")
    sys.path.insert(0, str(gy))
    import importlib.util as _ilu
    _spec = _ilu.spec_from_file_location("_trr_mod", gy / "training-round.py")
    _mod = _ilu.module_from_spec(_spec)
    try:
        _spec.loader.exec_module(_mod)
        _bad, _items = _mod.plugin_items(base / "round-01")
        if not _items or not _items[0]["what"].endswith("VÉGE"):
            problems.append(f"the plugin item's text was truncated: {(_items or [{}])[0].get('what', '')[-60:]!r}")
    except SystemExit:
        pass
    finally:
        sys.path.remove(str(gy))
    dod_item = {"id": "DoD-02", "what": "nincs bizonyíték", "fixer": "as-implement-fixer", "unproven": True}
    rd = open_round(1, [test_item], "## Must fix\n\n- **MF-01** — `src/a.py:3` — hiba\n\n## Suggested\n\n"
                                    "- **SG-01** — `src/a.py:9` — javaslat\n")
    # a `round-02/` folder left over from an earlier run, without machine data, is not a round
    (base / "round-02" / "review-input").mkdir(parents=True)
    (base / "round-02" / "review-input" / "review.diff").write_text("x\n", encoding="utf-8")
    r = run(gy, "close", cyc)
    expect(r, 1, "validate-task.md", "as-review-fixer: MF-01", "as-implement-fixer: test_a", problems=problems,
           label="round 1: a fix comes (next to the leftover round-02 too)")
    shutil.rmtree(base / "round-02")
    wl = (rd / "validate-task.md").read_text(encoding="utf-8") if (rd / "validate-task.md").is_file() else ""
    if "MF-01" not in wl or "test_a" not in wl or "SG-01" in wl:
        problems.append(f"the work list: {wl!r}")
    close1 = json.loads((rd / "close.json").read_text(encoding="utf-8"))
    sg = next((f for f in close1["findings"] if f["id"] == "SG-01"), {})
    if not str(sg.get("state", "")).startswith("nem javítjuk"):
        problems.append(f"the state of SG-01: {sg}")
    # the fix: `fix-end --fixed` with the fixer's line (without `|` separation too); the gate gives the files, the new
    # file goes into the closing commit's `--add`
    expect(run(gy, "fix-begin", cyc), 0, problems=problems, label="fix-begin")
    (root / "src").mkdir(exist_ok=True)
    (root / "src" / "fixed_new.py").write_text("x = 1\n", encoding="utf-8")
    r = run(gy, "fix-end", cyc, "--fixer", "as-implement-fixer", "--fixed", "FIXED: test_a — a fix written with a dash")
    expect(r, 0, "write-scope=", problems=problems, label="fix-end --fixed")
    items = json.loads((rd / "fix-items.json").read_text(encoding="utf-8")) if (rd / "fix-items.json").is_file() else {}
    if [i.get("id") for i in items.get("items", [])] != ["test_a"]:
        problems.append(f"the shortened identifier did not align: {items}")
    if "src/fixed_new.py" not in json.loads((rd / "training-round.json").read_text(encoding="utf-8")).get("new_files", []):
        problems.append("the new file is not on the closing commit's list")
    # the review of round 2 lists the previous round's closed item in its own list — that is not an open Must fix
    rd2 = open_round(2, [dod_item], "## Az előző kör tételei\n\n- **MF-01** — lezárva: `src/a.py:3` javítva\n\n"
                                    "## Must fix\n\nNincs.\n\n## Suggested\n\n- **SG-02** — `src/a.py:4` — x\n")
    r = run(gy, "close", cyc)
    expect(r, 3, "accept", "DoD-02", problems=problems, label="round 2: training acceptance comes")
    close2 = json.loads((rd2 / "close.json").read_text(encoding="utf-8"))
    mf = next((f for f in close2["findings"] if f["id"] == "MF-01"), {})
    if not str(mf.get("state", "")).startswith("lezárult"):
        problems.append(f"the previous round's MF-01 did not close: {close2['findings']}")
    expect(run(gy, "accept", cyc), 0, "DoD-02", "--add src/fixed_new.py", problems=problems, label="the acceptance")
    acc = json.loads((base / "training-accept.json").read_text(encoding="utf-8")) \
        if (base / "training-accept.json").is_file() else {}
    if acc.get("round") != 2 or "DoD-02" not in acc.get("items", []):
        problems.append(f"training-accept.json: {acc}")
    # `cycle-status.py` shows the accepted validation as DONE (the cycle went on per the
    # rule); the same record does not count with production scripts — there the open item is IN PROGRESS
    for tools, want in ((gy, ("DONE", "KÉSZ")), (normal, ("IN PROGRESS", "FOLYAMATBAN"))):
        r = ctx.run([sys.executable, str(tools / "cycle-status.py"), cyc], cwd=root, env=env,
                    stdin_devnull=True, timeout=60)
        line = next((ln for ln in re.sub(r"\x1b\[[0-9;]*m", "", r.stdout).splitlines()
                     if "Validation + review" in ln or "Validálás + review" in ln), "")
        if not line.rstrip().endswith(want):
            problems.append(f"cycle-status ({'training' if tools == gy else 'production'}): {line.strip()!r}, "
                            f"expected: {' / '.join(want)}")
    return done(ctx, problems)


def _trr_green(ctx):
    """The green round of the training round runner: without items and Must fix `close` is `exit 0`, and the end
    state of the report's header is `PASS` (it does not stay „folyamatban”)."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x")
    gy = _ta_tools(ctx, True)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    report = f"{cyc}/test-report/validate/validation-report.md"
    r = ctx.run([sys.executable, str(gy / "round-log.py"), "open", report, "--type", "full", "--timestamp",
                 "2026-12-01 10:01"], cwd=root, env=env, stdin_devnull=True, timeout=60)
    expect(r, 0, problems=problems, label="opening the round")
    rd = root / cyc / "test-report" / "validate" / "round-01"
    rd.mkdir(parents=True, exist_ok=True)
    (rd / "training-round.json").write_text(json.dumps({"type": "full", "round": 1, "items": [], "dod": []}),
                                            encoding="utf-8")
    (rd / "code-review.md").write_text("## Must fix\n\nNincs.\n\n## Suggested\n\n- **SG-01** — `a.py:1` — x\n",
                                       encoding="utf-8")
    r = ctx.run([sys.executable, str(gy / "training-round.py"), "close", cyc], cwd=root, env=env,
                stdin_devnull=True, timeout=120)
    expect(r, 0, problems=problems, label="green round")
    head = (root / report).read_text(encoding="utf-8").split("\n## ", 1)[0]
    status = next((l for l in head.splitlines() if "PASS" in l and "**" in l), None)
    if not status:
        problems.append(f"no PASS end state in the report's header: {head[-500:]!r}")
    return done(ctx, problems)


def _trr_quick_flow_one_round(ctx):
    """The training quick flow is one round without a fix: an open Must fix of the own review makes `close`
    `exit 3` (training acceptance) in round 1 — no work list, no fixer — and the review row of the step table
    names the own review, not `as-reviewer`."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x")
    gy = _ta_tools(ctx, True)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    report = f"{cyc}/test-report/validate/validation-report.md"
    r = ctx.run([sys.executable, str(gy / "round-log.py"), "open", report, "--type", "full", "--timestamp",
                 "2026-12-01 10:01"], cwd=root, env=env, stdin_devnull=True, timeout=60)
    expect(r, 0, problems=problems, label="opening the round")
    rd = root / cyc / "test-report" / "validate" / "round-01"
    rd.mkdir(parents=True, exist_ok=True)
    (rd / "training-round.json").write_text(json.dumps({"type": "full", "flow": "quick-flow", "round": 1,
                                                        "items": [], "dod": []}), encoding="utf-8")
    (rd / "code-review.md").write_text("## Must fix\n\n- **MF-01** — `a.py:1` — broken\n\n## Suggested\n\nNincs.\n",
                                       encoding="utf-8")
    r = ctx.run([sys.executable, str(gy / "training-round.py"), "close", cyc], cwd=root, env=env,
                stdin_devnull=True, timeout=120)
    expect(r, 3, "MF-01", problems=problems, label="quick-flow round with an open Must fix")
    if (rd / "validate-task.md").exists():
        problems.append("a work list was written: the training quick flow has no fix")
    text = (root / report).read_text(encoding="utf-8")
    if "as-reviewer" in text:
        problems.append("the review row names as-reviewer instead of the own review")
    return done(ctx, problems)


def _trr_flow_from_cycle(ctx):
    """E10 (L40-D10): the flow comes from the cycle — `run` on a quick-flow cycle (`spec-plan.md`, no `plan.md`)
    without `--flow` runs the quick-flow round (the round's state `quick-flow`; no `dod-check.py`, no
    `test-substance-check.py`, no error about `plan.md`); `--flow full` on it → `exit 2` before the round opens,
    with the cycle's flow and the right call."""
    problems = []
    cyc = "specs/cycle-01_quick-flow_x"
    root = project(ctx, conventions(), cycle="cycle-01_quick-flow_x")
    d = root / cyc
    (d / "spec-plan.md").write_text("# Spec-plan\n\n**Státusz:** `Validálásra kész`\n\n- **Validálási kategória:** nincs\n",
                                    encoding="utf-8")
    for f in ("spec.md", "plan.md"):
        (d / f).unlink(missing_ok=True)
    gy = _ta_tools(ctx, True)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    run = lambda *a: ctx.run([sys.executable, str(gy / "training-round.py"), *a], cwd=root, env=env,  # noqa: E731
                             stdin_devnull=True, timeout=300)
    base = d / "test-report" / "validate"
    r = run("run", cyc, "--flow", "full")
    text = r.stdout + r.stderr
    if r.returncode != 2 or "quick-flow" not in text or "--flow" not in text or base.joinpath("round-01").exists():
        problems.append(f"--flow full on a quick-flow cycle: rc={r.returncode} — {text.strip()[-300:]}")
    r = run("run", cyc)
    text = r.stdout + r.stderr
    rd = base / "round-01"
    state = json.loads((rd / "training-round.json").read_text(encoding="utf-8")) \
        if (rd / "training-round.json").is_file() else {}
    report = (base / "validation-report.md").read_text(encoding="utf-8") \
        if (base / "validation-report.md").is_file() else ""
    if state.get("flow") != "quick-flow":
        problems.append(f"without --flow: the round's flow {state.get('flow')!r} (rc={r.returncode}) — {text.strip()[-300:]}")
    for bad in ("dod-check", "test-substance-check", "no plan.md", "nincs plan.md"):
        if bad in text or bad in report:
            problems.append(f"without --flow: `{bad}` in the output or the report (rc={r.returncode})")
    return done(ctx, problems)


def _trr_escalation(ctx):
    """The fixer returns with `ESZKALÁCIÓ` (not a single `JAVÍTVA:` line): `close` prints the fixer's bound
    instruction (the work list and the round's folder); `fix-end` without `--fixed` is `exit 3`, and it says
    acceptance (no round 2)."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x")
    gy = _ta_tools(ctx, True)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    run = lambda *a: ctx.run([sys.executable, str(gy / "training-round.py"), *a], cwd=root, env=env,  # noqa: E731
                             stdin_devnull=True, timeout=120)
    report = f"{cyc}/test-report/validate/validation-report.md"
    ctx.run([sys.executable, str(gy / "round-log.py"), "open", report, "--type", "full", "--timestamp",
             "2026-12-01 10:01"], cwd=root, env=env, stdin_devnull=True, timeout=60)
    rd = root / cyc / "test-report" / "validate" / "round-01"
    rd.mkdir(parents=True, exist_ok=True)
    item = {"id": "02-sonar: qg:new_coverage", "what": "a lefedettség", "fixer": "as-implement-fixer", "check": "x"}
    (rd / "training-round.json").write_text(json.dumps({"type": "full", "round": 1, "items": [item], "dod": []}),
                                            encoding="utf-8")
    (rd / "code-review.md").write_text("## Must fix\n\nNincs.\n", encoding="utf-8")
    r = run("close", cyc)
    expect(r, 1, "validate-task.md", "Javító mód. Munkalista:", problems=problems, label="round 1: a fix comes, with a bound instruction")
    expect(run("fix-begin", cyc), 0, problems=problems, label="fix-begin")
    r = run("fix-end", cyc, "--fixer", "as-implement-fixer")
    expect(r, 3, "accept", problems=problems, label="fix-end without a fixed item")
    return done(ctx, problems)


TB_FIRST = "> [!CAUTION]\n> ❗ "


def _tb_head(root, rel, ref="HEAD"):
    return git(root, "show", f"{ref}:{rel}").stdout


def _tb_repo(ctx, cyc="cycle-01-x"):
    root = project(ctx, conventions(), cycle=cyc,
                   files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 01 — x\n",
                          f"specs/{cyc}/spec.md": "# Spec\n", "src/app.py": "x = 1\n",
                          "docs-generated/a.md": "# Doksi\n", "specs/test-conventions.md": "# TC\n",
                          "README.md": "# Projekt\n", f"specs/{cyc}/notes.json": "{}\n"},
                   branch=f"feature/{cyc}")
    return root, f"specs/{cyc}"


def _tb_write(ctx):
    """In a training install `phase-commit.py` writes the block in front of the cycle files going into the commit,
    exactly once; `specs/roadmap.md`, which is not staged, is untouched."""
    problems = []
    root, c = _tb_repo(ctx)
    tools = _tb_tools(ctx)
    (root / c / "spec.md").write_text("# Spec\n\nmódosítva\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c, "--no-close", tools=tools)
    spec = _tb_head(root, f"{c}/spec.md")
    if r.returncode != 0 or not spec.startswith(TB_FIRST) or spec.count("[!CAUTION]") != 1:
        problems.append(f"write: rc={r.returncode} — {spec[:120]!r} {(r.stdout + r.stderr).strip()[-200:]}")
    if not spec.split("\n\n", 1)[-1].startswith("# Spec"):
        problems.append(f"the original first line does not stand after the block: {spec[:200]!r}")
    if TB_FIRST in _tb_head(root, "specs/roadmap.md"):
        problems.append("the commit of 02 does not carry the roadmap, yet it got a block")
    return done(ctx, problems)


def _tb_idempotent(ctx):
    """Exactly one block after a second commit too; a deleted block comes back at the next commit."""
    problems = []
    root, c = _tb_repo(ctx)
    tools = _tb_tools(ctx)
    for i, text in enumerate(("# Spec\n\negy\n", None, None)):
        path = root / c / "spec.md"
        if text:
            path.write_text(text, encoding="utf-8")
        elif i == 1:
            path.write_text(path.read_text(encoding="utf-8") + "\nkettő\n", encoding="utf-8")
        else:
            body = path.read_text(encoding="utf-8").split("\n\n", 1)[1]
            path.write_text(body + "\nhárom\n", encoding="utf-8")
        r = _pcm(ctx, root, "--phase", "02", "--cycle", c, "--no-close", tools=tools)
        spec = _tb_head(root, f"{c}/spec.md")
        if r.returncode != 0 or spec.count("[!CAUTION]") != 1 or not spec.startswith(TB_FIRST):
            problems.append(f"commit {i + 1}: rc={r.returncode} blocks={spec.count('[!CAUTION]')} — "
                            f"{(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _tb_off(ctx):
    """In a non-training install `phase-commit.py` and `training_banner.py` write nothing."""
    problems = []
    root, c = _tb_repo(ctx)
    tools = _tb_tools(ctx, training=False)
    (root / c / "spec.md").write_text("# Spec\n\nmódosítva\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c, "--no-close", tools=tools)
    if r.returncode != 0 or "[!CAUTION]" in _tb_head(root, f"{c}/spec.md"):
        problems.append(f"phase-commit: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    r = ctx.run([sys.executable, str(tools / "training_banner.py"), "specs", "conventions.md"], cwd=root,
                env=dict(os.environ, **GIT_ENV), stdin_devnull=True, timeout=60)
    if r.returncode != 0 or git(root, "status", "--porcelain").stdout.strip():
        problems.append(f"training_banner.py: rc={r.returncode}, the working tree changed: "
                        f"{git(root, 'status', '--porcelain').stdout.strip()[:200]}")
    return done(ctx, problems)


def _tb_scope(ctx):
    """The scope: the cycle's `.md` files, `specs/roadmap.md`, `conventions.md` yes;
    `docs-generated/`, `specs/test-conventions.md`, the README, non-Markdown and the ignored file no."""
    problems = []
    root, c = _tb_repo(ctx)
    tools = _tb_tools(ctx)
    (root / ".gitignore").write_text("specs/cycle-01-x/analyze/slices/\n", encoding="utf-8")
    (root / c / "analyze" / "slices").mkdir(parents=True)
    (root / c / "analyze" / "slices" / "s1.md").write_text("# szelet\n", encoding="utf-8")
    (root / c / "analyze" / "analyze-report.md").write_text("# Riport\n", encoding="utf-8")
    r = ctx.run([sys.executable, str(tools / "training_banner.py"), "specs", "docs-generated", "README.md",
                 "conventions.md"], cwd=root, env=dict(os.environ, **GIT_ENV), stdin_devnull=True, timeout=60)
    if r.returncode != 0:
        problems.append(f"rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    want = {f"{c}/spec.md": True, f"{c}/analyze/analyze-report.md": True, "specs/roadmap.md": True,
            "conventions.md": True, "docs-generated/a.md": False, "specs/test-conventions.md": False,
            "README.md": False, f"{c}/notes.json": False, f"{c}/analyze/slices/s1.md": False}
    for rel, has in want.items():
        got = (root / rel).read_text(encoding="utf-8").startswith(TB_FIRST)
        if got != has:
            problems.append(f"{rel}: block={got}, expected={has}")
    return done(ctx, problems)


def _tb_gates(prefix):
    """The existing gate cases of `<prefix>/*` with the block: before every script call the training warning
    goes in front of the in-scope Markdown files — their verdict (the cases' expectations) must not change."""
    def run(ctx):
        picked = [(n, f) for n, f in CASES if n.startswith(prefix + "/")]
        failed = []
        _TB.on, _TB.count = True, 0
        try:
            for i, (name, fn) in enumerate(picked):
                sub = _Sub(ctx, ctx.workdir / f"c{i:03d}")
                sub.workdir.mkdir(parents=True, exist_ok=True)
                try:
                    res = fn(sub)
                except Exception as exc:  # noqa: BLE001
                    res = Result("fail", f"exception: {exc!r}")
                if res.status != "pass":
                    failed.append(f"{name}: {res.reason}")
        finally:
            _TB.on = False
        for f in failed:
            ctx.log(f)
        if not picked:
            return Result("fail", f"no `{prefix}/*` case")
        if not _TB.count:
            return Result("fail", f"not a single block went into the commits of the `{prefix}/*` cases — the probe is empty")
        ctx.log(f"{len(picked)} cases, {_TB.count} files got a block in the commits")
        return Result("fail", f"{len(failed)}/{len(picked)} cases give a different verdict with the block — first: {failed[0]}"[:300]) \
            if failed else Result("pass")
    return run


TB_GATE_SCRIPTS = ("analyze-gate-check", "validate-gate-check", "dod-check", "round-log", "cycle-status",
                   "phase-close", "main-ahead-check", "write-scope-check", "report-gate-check",
                   "failed-validation", "pr-round")

REQUIRED_SCRIPT_CASES = ("main-ahead-check", "git-preflight", "cycle-open", "phase-commit", "round-log",
                         "small-change-check", "list-format-check", "conventions-check", "review-diff", "cycle-ids",
                         "cycle-renumber", "plugin-run", "external-review-check", "alespec-cli",
                         "input-from-next")


CASES += [
    ("validate-gate-check/training-accept", _ta_accept),
    ("analyze-gate-check/t7-parallel-missing", _ag_t7_parallel_missing),
    ("training-accept/reader-inventory", _ta_reader_inventory),
    ("training-accept/readers-accept", _ta_readers_accept),
    ("training-accept/stopped", _ta_stopped),
    ("training-accept/analyze-pass-training", _an_training_accept),
    ("analyze-gate-check/training-stamp", _ag_training_stamp),
    ("analyze-gate-check/training-demote", _ag_training_demote),
    ("input-from-next/writer", _nx_writer),
    ("input-from-next/rule-texts", _nx_rule_texts),
    ("input-from-next/03b-entry-gate", _03b_entry_gate_texts),
    ("analyze-gate-check/tls-sources", _ag_tls_sources),
    ("analyze-gate-check/build-consumers", _ag_build_consumers),
    ("analyze-gate-check/plan-categories", _ag_plan_categories),
    ("cycle-status/branch-aware", _cs_branch_aware),
    ("cycle-status/merged-at-provider", _cs_merged_at_provider),
    ("training-round/flow", _trr_flow),
    ("training-round/green", _trr_green),
    ("training-round/quick-flow-one-round", _trr_quick_flow_one_round),
    ("training-round/flow-from-cycle", _trr_flow_from_cycle),
    ("training-round/escalation", _trr_escalation),
    ("tc8-gate-check/setup-marker", _tc8_setup_marker),
    ("phase-commit/training-banner-write", _tb_write),
    ("phase-commit/training-banner-idempotent", _tb_idempotent),
    ("phase-commit/training-banner-off", _tb_off),
    ("training-banner/scope", _tb_scope),
] + [(f"training-banner/gates-{name}", _tb_gates(name)) for name in TB_GATE_SCRIPTS]


# The `training-banner/gates-*` collector cases run ALL cases of one gate script in sequence,
# within a single case: alone ~30 s, but under the load of the full parallel run they
# can run out of T0's default limit (300 s) — the closing run of list37 failed this way, without a fault in the verdict.
TB_GATES_TIMEOUT = 900


def cases():
    return [Case(id=f"T0/scripts/{name}", layer="T0", run=fn,
                 timeout=TB_GATES_TIMEOUT if name.startswith("training-banner/gates-") else None)
            for name, fn in CASES]

from . import t0cycletrial  # noqa: E402

CASES += t0cycletrial.CASES
