"""T0 — the working directory, the `planned` build rows and format `9` (improve-list36 P10: L36-D12, L36-D13).

E12 (Angular + Maven in subfolders), E13 (empty repo, `planned` rows and gates), E14 (`8` → `9` migration), E18
(single-module fixture per stack), E19 (the `Munkakönyvtár` column of `plan.md`), and the `cwd` setting of the
`command` plugin.
"""
import json
import os
import shutil
from pathlib import Path

from .cases import Result
from .config import ROOT
from .t0scripts import (DT_HEAD, REST, RG_HEAD, conventions, done, expect, git, project, script, set_marker)
from .t0cli import alespec, install

# ── format `9` table pieces ──────────────────────────────────────────────────

WD_HEAD = ("| Kategória | Típus | Előfeltétel | Parancs | Eredményfájl | Formátum | Takarítás | Környezet | Fázis "
           "| Előkészítés | Munkakönyvtár |\n|---|---|---|---|---|---|---|---|---|---|---|\n")
WHERE = "import os; open('where.txt', 'w').write(os.getcwd())\n"


def _stub_bin(ctx, names):
    """Fake tools (`mvn`, `npm`, …) in a `bin` dir: they write the call location (`pwd`) and their arguments
    to `calls.log`, `exit 0`. Returns (PATH, the log's path)."""
    d = ctx.workdir / "bin"
    d.mkdir(parents=True, exist_ok=True)
    log = ctx.workdir / "calls.log"
    for n in names:
        p = d / n
        p.write_text(f'#!/bin/sh\necho "{n} $(pwd) $*" >> "{log}"\nexit 0\n', encoding="utf-8")
        p.chmod(0o755)
    return f"{d}{os.pathsep}{os.environ.get('PATH', '')}", log


def _walk(ctx, root, overrides, env=None, limit=160):
    """Walk the engine's question sequence (`next --json` → `answer`): the `overrides` value, otherwise the
    recommendation (`ok`). Returns (recommendations {id: value}, error text or None)."""
    recs = {}
    for _ in range(limit):
        r = alespec(ctx, root, "setup-engine", "next", "--json", env=env)
        if r.returncode != 0:
            return recs, f"next: rc={r.returncode} {(r.stdout + r.stderr)[-300:]}"
        try:
            q = json.loads(r.stdout)
        except ValueError:
            return recs, None                    # every question answered (the output is not JSON)
        if not isinstance(q, dict) or not q.get("id"):
            return recs, None
        qid = q["id"]
        recs[qid] = q.get("recommendation")
        if qid in overrides:
            value = overrides[qid]
        elif q.get("recommendation") not in (None, ""):
            value = "ok"
        else:
            return recs, f"no recommendation and no answer: {qid}"
        a = alespec(ctx, root, "setup-engine", "answer", qid, value, env=env)
        if a.returncode != 0:
            return recs, f"answer {qid}={value!r}: rc={a.returncode} {(a.stdout + a.stderr)[-300:]}"
    return recs, "the question sequence did not end"


BASE_ANSWERS = {"overview": "Egy kis demó.", "architecture": "none — egyetlen modul", "ref_lld": "docs/lld.md",
                "test_conventions": "not-yet — később", "report": "undecided", "issue_target": "undecided",
                "implement_checks": "none", "containerization": "—"}


def _files(root, files):
    for rel, text in files.items():
        f = root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")


# ── E12 — Angular + Maven in subfolders ──────────────────────────────────────

def _engine_two_modules(ctx):
    """E12 — `frontend/` (Angular, without `karma-junit-reporter`) and `backend/` (Maven), no build file in the
    root: the engine recommends per module (`unit-frontend`, `unit-backend`), the rows' working directory is
    `frontend` / `backend`; the Angular row is `planned — <the planned command>` (the reporter is missing), the
    Maven row is the real command; the version-sync table gets two rows, its probe runs from the modules' dirs
    (it does not look for a build file in the root); `run-tests.py` runs the Maven row from `backend` and stops
    on the Angular row."""
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    _files(root, {"frontend/angular.json": "{}\n",
                  "frontend/package.json": json.dumps({"name": "fe", "version": "0.3.0",
                                                       "devDependencies": {"karma": "6"}}) + "\n",
                  "backend/pom.xml": "<project><artifactId>be</artifactId>\n<version>0.3.0</version></project>\n",
                  "VERSION": "0.3.0\n"})
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "modulok")
    path, log = _stub_bin(ctx, ("mvn", "npm", "npx"))
    env = {"PATH": path}
    recs, err = _walk(ctx, root, dict(BASE_ANSWERS, vcs="git", provider="local"), env=env)
    if err:
        problems.append(err)
    if recs.get("test_categories") not in ("unit-frontend, unit-backend", "unit-backend, unit-frontend") and \
            "unit-frontend" not in str(recs.get("test_categories")):
        problems.append(f"the category recommendation is not per module: {recs.get('test_categories')!r}")
    if recs.get("run_workdir.unit-frontend") != "frontend" or recs.get("run_workdir.unit-backend") != "backend":
        problems.append(f"the working-directory recommendation: {recs.get('run_workdir.unit-frontend')!r}, "
                        f"{recs.get('run_workdir.unit-backend')!r}")
    if not str(recs.get("run_command.unit-frontend") or "").startswith("planned — npx ng test"):
        problems.append(f"the Angular row is not `planned` for the missing reporter: {recs.get('run_command.unit-frontend')!r}")
    if recs.get("run_command.unit-backend") != "mvn -q test":
        problems.append(f"the Maven command recommendation: {recs.get('run_command.unit-backend')!r}")
    vs = str(recs.get("version_sync") or "")
    if "frontend: npm version" not in vs or "backend: mvn" not in vs:
        problems.append(f"the version-sync recommendation is not per module: {vs!r}")
    r = alespec(ctx, root, "setup-engine", "render", env=env)
    expect(r, 0, problems=problems, label="render")
    conv = (root / "conventions.md").read_text(encoding="utf-8") if (root / "conventions.md").is_file() else ""
    for needle in ("| Munkakönyvtár |", "| `frontend` |", "| `backend` |",
                   "| Modul | Munkakönyvtár | Verzió-szinkron parancs |"):
        if needle not in conv:
            problems.append(f"missing from conventions.md: {needle}")
    vs_rows = [l for l in conv.splitlines() if l.startswith(("| frontend |", "| backend |", "| `frontend` |",
                                                              "| `backend` |")) and ("npm version" in l or "mvn" in l)]
    if len(vs_rows) != 2:
        problems.append(f"the version-sync table is not two rows: {vs_rows}")
    log.write_text("", encoding="utf-8")
    r = alespec(ctx, root, "setup-engine", "check", env=env)
    calls = log.read_text(encoding="utf-8")
    if f"npm {root}/frontend version 0.3.0" not in calls or f"mvn {root}/backend" not in calls:
        problems.append(f"the version-sync probe did not run from the modules' dirs: {calls!r}")
    if "pom.xml" in (r.stdout + r.stderr) and "nem található" in (r.stdout + r.stderr):
        problems.append("the probe looked for a build file in the root")
    scripts = root / ".claude" / "scripts"
    log.write_text("", encoding="utf-8")
    full = dict(os.environ, PATH=path)
    r = ctx.run(["python3", str(scripts / "run-tests.py"), "--table-source", "conventions", "--conventions",
                 "conventions.md", "--only", "unit-backend", "--round-dir", "test-runs/r1"], cwd=root, env=full)
    if f"mvn {root}/backend -q test" not in log.read_text(encoding="utf-8"):
        problems.append(f"the Maven row did not run from backend: {log.read_text(encoding='utf-8')!r} "
                        f"{(r.stdout + r.stderr)[-200:]}")
    r = ctx.run(["python3", str(scripts / "run-tests.py"), "--table-source", "conventions", "--conventions",
                 "conventions.md", "--round-dir", "test-runs/r2"], cwd=root, env=full)
    expect(r, 2, "planned", "unit-frontend", problems=problems, label="the planned Angular row")
    return done(ctx, problems)


# ── E13 — empty repo ─────────────────────────────────────────────────────────

def _round_lists(ctx, root, env, problems):
    """The round (`next --round`) continues from the list answer in its stored form (live trial: the
    `test_categories` text was split per character, giving `run_command.u`); the reason of the `planned` row is
    the language answer. At the end the state is reset (the caller walks again)."""
    alespec(ctx, root, "setup-engine", "reset", env=env)
    for qid, val in (("vcs", "git"), ("main_branch", "main"), ("branch_naming", "ok"), ("provider", "local"),
                     ("merge_type", "squash"), ("overview", "x"), ("language", "Java 21"), ("runtime", "ok"),
                     ("framework", "Spring Boot"), ("package_manager", "ok"), ("build_tool", "ok"),
                     ("containerization", "—"), ("test_framework", "ok")):
        alespec(ctx, root, "setup-engine", "answer", qid, val, env=env)
    r = alespec(ctx, root, "setup-engine", "next", "--json", "--round", env=env)
    try:
        views = json.loads(r.stdout)["round"]
    except (ValueError, KeyError):
        problems.append(f"the round output is not JSON: {r.stdout[:160]}")
        return
    ids = [v["id"] for v in views]
    if "run_command.unit" not in ids or any(i in ("run_command.u", "run_command.n") for i in ids):
        problems.append(f"the round did not compute the category list from the stored form: {ids}")
    row = next((v for v in views if v["id"] == "run_command.unit"), {})
    if row.get("recommendation") != "planned — mvn -q test" or "Java 21" not in (row.get("reason") or ""):
        problems.append(f"the round's `planned` row or its reason is wrong: {row}")
    alespec(ctx, root, "setup-engine", "reset", env=env)


def _engine_empty_repo(ctx):
    """E13 — empty repo (only `README.md`), language `Java`: the setup completes, the test row and the version
    sync are `planned — <the Maven command>`, no probe runs on them, the closing message lists them;
    `conventions-check.py planned` lists them; the phase entry (`main-ahead-check.py --skill as-add-cycles`) is
    `exit 0`; `07` (`run-tests.py`) and `09` (`version-bump.py`) stop with the fix command; the installed `01` /
    `03a` / `03b` carry the build-building cycle item, `as-quick-flow` is ≤ 445 lines in both languages."""
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    (root / "VERSION").write_text("0.1.0\n", encoding="utf-8")
    (root / "docs").mkdir(exist_ok=True)                 # the API description has "openapi" mid-name (live trial)
    (root / "docs" / "time-service-openapi.yaml").write_text("openapi: 3.0.3\n", encoding="utf-8")
    path, log = _stub_bin(ctx, ("mvn",))
    env = {"PATH": path}
    # the language in the form the question asks for (the main language, the others in parentheses) — live
    # trial: "Java 21" was not recognized; the runtime, package manager, build and test-framework recommendations
    # come from the language's stack
    # accepting the planned row is the command itself (live trial: the model returned it without the `planned — `
    # prefix) — the engine stores the planned form, otherwise the probe would run without `pom.xml` and `check`
    # would fail
    answers = dict(BASE_ANSWERS, vcs="git", provider="local", language="Java 21 (SQL)", framework="Spring Boot",
                   test_categories="unit, integration", **{"run_command.integration": "mvn -q verify",
                                                           "test_glob.integration": "src/test/java/**/*IT.java",
                                                           "run_command.unit": "mvn -q test",
                      "version_sync": "mvn -q versions:set -DnewVersion={version} -DgenerateBackupPoms=false"})
    recs, err = _walk(ctx, root, answers, env=env)
    if err:
        problems.append(err)
    want = {"runtime": "JVM", "package_manager": "Maven", "build_tool": "Maven", "test_framework": "JUnit 5"}
    got = {k: recs.get(k) for k in want}
    if got != want:
        problems.append(f"in an empty repo the stack-question recommendations did not come from the language: {got}")
    st = json.loads((root / ".alespec-requests" / "setup-state.json").read_text(encoding="utf-8"))["answers"]
    if st.get("run_command.unit") != "planned — mvn -q test":
        problems.append(f"accepting the planned row was not stored in the planned form: {st.get('run_command.unit')!r}")
    if st.get("run_command.integration") != "planned — mvn -q verify":
        problems.append(f"in an empty repo the build tool's command is not a planned row: {st.get('run_command.integration')!r}")
    if recs.get("ref_api") != "docs/time-service-openapi.yaml":
        problems.append(f"the API description was not recognized: {recs.get('ref_api')!r}")
    if recs.get("run_command.unit") != "planned — mvn -q test":
        problems.append(f"the empty repo's test row is not `planned`: {recs.get('run_command.unit')!r}")
    if not str(recs.get("version_sync") or "").startswith("planned — mvn"):
        problems.append(f"the empty repo's version sync is not `planned`: {recs.get('version_sync')!r}")
    _round_lists(ctx, root, env, problems)
    _walk(ctx, root, answers, env=env)
    r = alespec(ctx, root, "setup-engine", "render", env=env)
    expect(r, 0, problems=problems, label="render")
    (root / ".alespec-secrets").mkdir(exist_ok=True)      # the secret-loading notice is not a detail of the ✓ row
    (root / ".alespec-secrets" / "local.env").write_text("DEMO_TOKEN=x\n", encoding="utf-8")
    r = alespec(ctx, root, "setup-engine", "check", env=env)
    if ".alespec-secrets/:" in (r.stdout or ""):
        problems.append("check shows the loaded secrets' names as a detail of a ✓ row (live trial: it was read as empty)")
    if log.is_file() and log.read_text(encoding="utf-8").strip():
        problems.append(f"the probe ran on the planned row too: {log.read_text(encoding='utf-8')!r}")
    r = alespec(ctx, root, "setup-engine", "finish", env=env)
    expect(r, 0, "az első ciklus építi: unit → mvn -q test", "mvn -q versions:set", problems=problems,
           label="finish")
    scripts = root / ".claude" / "scripts"
    run = lambda name, *a: ctx.run(["python3", str(scripts / name), *a], cwd=root,  # noqa: E731
                                   env=dict(os.environ, PATH=path))
    r = run("conventions-check.py", "planned")
    expect(r, 0, "tervezett (`planned`) sor", "mvn -q test", problems=problems, label="conventions-check planned")
    r = run("main-ahead-check.py", "--skill", "as-add-cycles")
    expect(r, 0, problems=problems, label="the phase entry")
    r = run("run-tests.py", "--table-source", "conventions", "--conventions", "conventions.md",
            "--round-dir", "test-runs/r1")
    expect(r, 2, "planned", "/as-project-setup test-execution", problems=problems, label="the 07 gate")
    git(root, "switch", "-q", "main")
    git(root, "merge", "-q", "--ff-only", "feature/project-setup")
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    (root / "specs" / "cycle-01-x").mkdir(parents=True, exist_ok=True)
    (root / "specs" / "cycle-01-x" / "plan.md").write_text("# Terv\n", encoding="utf-8")
    (root / "src.txt").write_text("x\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "ciklus")
    r = run("version-bump.py", "specs/cycle-01-x")
    expect(r, 1, "planned", "/as-project-setup versioning", problems=problems, label="the 09 gate")
    if (root / "VERSION").read_text(encoding="utf-8").strip() != "0.1.0":
        problems.append("VERSION was bumped despite the planned row")
    # with a `knowledge-base` instance the knowledge-base row is not `—`: the engine does not recommend, it asks for the root page
    kb = root / ".alespec-plugins" / "instance" / "09-knowledge-base"
    kb.mkdir(parents=True, exist_ok=True)
    (kb / "config.json").write_text('{"plugin": "knowledge-base", "enabled": true}\n', encoding="utf-8")
    alespec(ctx, root, "setup-engine", "next", "--section", "references", env=env)
    for qid in ("ref_lld", "ref_hld", "ref_api", "ref_api_guideline", "ref_db", "ref_external"):
        alespec(ctx, root, "setup-engine", "answer", qid, "docs/lld.md" if qid == "ref_lld" else "—", env=env)
    r = alespec(ctx, root, "setup-engine", "next", "--json", env=env)
    try:
        view = json.loads(r.stdout)
        if view.get("id") != "ref_kb" or view.get("recommendation") is not None or \
                "knowledge-base" not in (view.get("reason") or ""):
            problems.append(f"the knowledge-base row is recommended despite the knowledge-base instance: {view}")
    except ValueError:
        problems.append(f"the knowledge-base question is not JSON: {r.stdout[:160]}")
    alespec(ctx, root, "setup-engine", "reset", env=env)
    shutil.rmtree(kb)
    for lang in ("hu", "en"):
        skills = ROOT / "prompts" / f"skills-{lang}"
        if "conventions-check.py planned" not in (skills / "01-add-cycles.md").read_text(encoding="utf-8"):
            problems.append(f"{lang}: `01` does not carry the planned-rows item")
        for name in ("03a-write-code-plan.md", "03b-write-test-plan.md"):
            if "<field:f_builds_build>" not in (skills / name).read_text(encoding="utf-8"):
                problems.append(f"{lang}: `{name}` does not carry the `f_builds_build` field")
    for lang in ("hu", "en"):
        sub = "qf" + lang
        dest, err = install(ctx, lang, sub=sub)
        if err:
            problems.append(err)
            continue
        qf = next(iter(sorted(dest.glob(".claude/skills/as-quick-flow/SKILL.md"))), None)
        n = len(qf.read_text(encoding="utf-8").splitlines()) if qf else 0
        if not qf or n > 445:
            problems.append(f"{lang}: the installed as-quick-flow is {n} lines (> 445, or missing)")
    return done(ctx, problems)


def _engine_instance_refs(ctx):
    """The plugin instances' own lines (`to-conventions.json`: LLD, HLD, knowledge base, Confluence folder) are
    the engine's recommendations for the reference rows, with the reason naming the instance — without any
    `conventions.md` (adam-demo: the plugins were set up before the project setup, and the setup asked the LLD
    again)."""
    problems = []
    root, err = install(ctx, "en")
    if err:
        return Result("fail", err)
    lld, hld = "https://x.atlassian.net/wiki/spaces/D/pages/1/LLD", "https://x.atlassian.net/wiki/spaces/D/pages/2/HLD"
    kb, pub = "https://x.atlassian.net/wiki/spaces/KB/overview", "https://x.atlassian.net/wiki/spaces/D/folder/3/demo"
    base = root / ".alespec-plugins" / "instance"
    for name, lines in (("01-docbridge-design-input", {"lld": [lld], "hld": [hld]}),
                        ("02-docbridge-doc-sync", {"publish": [pub]}), ("03-knowledge-base", {"knowledge_base": [kb]})):
        (base / name).mkdir(parents=True, exist_ok=True)
        (base / name / "config.json").write_text('{"plugin": "x", "plugin_settings": {}}\n', encoding="utf-8")
        (base / name / "to-conventions.json").write_text(json.dumps({"schema": 1, "lines": lines}), encoding="utf-8")
    alespec(ctx, root, "setup-engine", "next", "--section", "references")
    got = {}
    for _ in range(3):
        r = alespec(ctx, root, "setup-engine", "next", "--json", "--round")
        try:
            views = json.loads(r.stdout).get("round") or []
        except ValueError:
            break
        for v in views:
            got[v["id"]] = (v["recommendation"], v["reason"])
            alespec(ctx, root, "setup-engine", "answer", v["id"], "ok")
        if not views:
            break
    for qid, want, inst in (("ref_lld", lld, "01-docbridge"), ("ref_hld", hld, "01-docbridge"),
                            ("ref_kb", kb, "03-knowledge-base"), ("ref_confluence", pub, "02-docbridge")):
        rec, why = got.get(qid, (None, ""))
        if rec != want or inst not in (why or ""):
            problems.append(f"{qid}: the recommendation is not the instance's line: {rec!r} ({why!r})")
    return done(ctx, problems)


# ── E18 — single-module fixture per stack ───────────────────────────────────

STACK_FIXTURES = {
    "maven": ({"pom.xml": "<project><artifactId>a</artifactId>\n<version>1.0.0</version></project>\n"},
              "mvn -q test", "target/surefire-reports/TEST-*.xml", "mvn -q versions:set"),
    "gradle": ({"build.gradle": "plugins { id 'java' }\n"}, "./gradlew test", "build/test-results/test/TEST-*.xml",
               "gradle.properties"),
    "node": ({"package.json": json.dumps({"name": "a", "version": "1.0.0",
                                          "devDependencies": {"jest": "29", "jest-junit": "16"}}) + "\n"},
             "npx jest --ci --reporters=default --reporters=jest-junit", "junit.xml", "npm version"),
    "python": ({"pyproject.toml": "[project]\nname = \"a\"\nversion = \"1.0.0\"\n"},
               "python3 -m pytest --junitxml=junit.xml", "junit.xml", "pyproject.toml"),
    "dotnet": ({"App.csproj": "<Project><PropertyGroup><Version>1.0.0</Version></PropertyGroup></Project>\n"},
               "dotnet test", "—", "App.csproj"),
    "go": ({"go.mod": "module example.com/a\n\ngo 1.22\n"}, "go test ./...", "—", "—"),
}


def _engine_stacks(ctx):
    """E18 — one single-module fixture per stack (Maven, Gradle, Node, Python, .NET, Go): the detector's command,
    result-file and sync suggestions are the stack's defaults, the working directory is the root; for an unknown
    stack (only `README.md` + a `.txt`) the command is a question without a recommendation."""
    problems = []
    import importlib.util
    spec = importlib.util.spec_from_file_location("setup_engine_t0", ROOT / "prompts" / "scripts" / "setup-engine.py")
    import sys
    sys.path.insert(0, str(ROOT / "prompts" / "scripts"))
    try:
        eng = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(eng)
    finally:
        sys.path.pop(0)
    for key, (files, cmd, result, vs) in STACK_FIXTURES.items():
        d = ctx.workdir / f"stack-{key}"
        _files(d, files)
        mods = eng.detect_modules(d)
        if len(mods) != 1 or mods[0]["dir"] != "" or mods[0]["stack"]["key"] != key:
            problems.append(f"{key}: the detected modules: {[(m['dir'], m['stack']['key']) for m in mods]}")
            continue
        st_ = mods[0]["stack"]
        if st_["command"] != cmd or st_["result"] != result:
            problems.append(f"{key}: the command / result-file suggestion: {st_['command']!r}, {st_['result']!r}")
        if vs not in (st_.get("version_sync") or "—"):
            problems.append(f"{key}: the sync suggestion: {st_.get('version_sync')!r} (expected: …{vs}…)")
    d = ctx.workdir / "stack-unknown"
    _files(d, {"README.md": "# x\n", "notes.txt": "x\n"})
    if eng.detect_modules(d):
        problems.append("detected a module even for an unknown stack")
    root, err = install(ctx, "hu", sub="unknown")
    if err:
        return Result("fail", err)
    (root / "notes.txt").write_text("x\n", encoding="utf-8")
    answers = dict(BASE_ANSWERS, vcs="git", provider="local", language="COBOL", runtime="—", framework="—",
                   package_manager="—", build_tool="—", test_framework="—")
    recs, err = _walk(ctx, root, answers)
    if not err or "run_command.unit" not in err:
        problems.append(f"for an unknown stack the command is not a question without a recommendation: {err!r}")
    if recs.get("run_command.unit") is not None:
        problems.append(f"recommendation for an unknown stack: {recs.get('run_command.unit')!r}")
    return done(ctx, problems)


# ── E14 — `8` → `9` ──────────────────────────────────────────────────────────

RG_TABLE5 = ("| Teszt-kategória | Futtatási kategóriák | Eszköz | Riport-generáló parancs | Artefaktum a kör-mappában |\n"
             "|---|---|---|---|---|\n| Unit | unit | pytest | `pytest --html=r.html` | `r.html` |\n\n")


def _conventions_8():
    conv = conventions(rest=REST.replace("## Teszt-riportolás\n\nnincs előírás\n\n", RG_HEAD + RG_TABLE5).replace(
        "| Modul | Munkakönyvtár | Verzió-szinkron parancs |\n|---|---|---|\n| — | — | — |\n",
        "**Verzió-szinkron parancs:** `sed -i 's/x/{version}/' pom.xml`\n"))
    conv = conv.replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD
                        + "| unit | gyors | — | `python3 -c pass` | — | text | — | lokális | — |\n\n")
    return set_marker(conv, 8)


def _cc_upgrade_9(ctx):
    """E14 — a format-`8` `conventions.md` (the run and report tables without `Munkakönyvtár`, with the
    version-sync field): the phase entry is `exit 1` with the `frissítés` command (`0` for the warning-only
    `as-run-tests`); `upgrade` lists the three items; after `--apply` the marker is `9`, both tables get an empty
    `Munkakönyvtár` column, the field becomes a one-row table with the command verbatim; a second run has no
    items."""
    problems = []
    root = project(ctx, _conventions_8())
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    expect(r, 1, "/as-project-setup frissítés", problems=problems, label="the format-8 file at the entry")
    r = script(ctx, "conventions-check.py", "upgrade", "--conventions", "conventions.md", cwd=root)
    expect(r, 1, "8 → 10", "Munkakönyvtár", "kis táblává", problems=problems, label="the items")
    r = script(ctx, "conventions-check.py", "upgrade", "--apply", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, problems=problems, label="--apply")
    text = (root / "conventions.md").read_text(encoding="utf-8")
    for want in ("**Konvenciók formátuma:** 10",
                 "| Fázis | Munkakönyvtár |\n|---|---|---|---|---|---|---|---|---|---|",
                 "| `python3 -c pass` | — | text | — | lokális | — | — |",
                 "| Artefaktum a kör-mappában | Munkakönyvtár |", "| `r.html` | — |",
                 "| Modul | Munkakönyvtár | Verzió-szinkron parancs |\n|---|---|---|\n"
                 "| — | — | `sed -i 's/x/{version}/' pom.xml` |"):
        if want not in text:
            problems.append(f"missing after the migration: {want!r}")
    if "**Verzió-szinkron parancs:**" in text:
        problems.append("the old version-sync field remained")
    r = script(ctx, "conventions-check.py", "upgrade", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, "már a `10` formátumban", problems=problems, label="second run")
    r = script(ctx, "conventions-check.py", "values", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, problems=problems, label="values")
    r = script(ctx, "run-tests.py", "--table-source", "conventions", "--conventions", "conventions.md", "--lint",
               cwd=root)
    expect(r, 0, problems=problems, label="--lint")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    if "frissítés" in (r.stdout or "") + (r.stderr or ""):
        problems.append(f"the format-9 file at the entry: {(r.stdout or '')[-200:]}")
    return done(ctx, problems)


# ── E19 — the `Munkakönyvtár` column of `plan.md` ────────────────────────────

def _plan_with(row, head=WD_HEAD):
    return "# Terv\n\n## Gépi futtatási tábla\n\n" + head + row + "\n"


def _rt_workdir(ctx):
    """E19 — the row of the `plan.md` machine table with `Munkakönyvtár` = `backend` runs from there (the command
    and the result-file path are both relative to `backend`; `{round}` resolves to an absolute path), `--lint` is
    green, the TP4/b rule of `analyze-gate-check.py` does not fire; for a non-existent working directory `--lint`
    reports `WD1`; an old `plan.md` without the column runs from the root, unchanged."""
    problems = []
    cyc = "specs/cycle-01-x"
    row = ("| unit | gyors | — | `python3 w.py && cp r.xml {round}/r.xml` | `r.xml` | junit | — | lokális | validate "
           "| — | backend |")
    junit = '<testsuite tests="1" failures="0"><testcase name="t"/></testsuite>'
    bw = WHERE + f"open('r.xml', 'w').write({junit!r})\n"
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={f"{cyc}/plan.md": _plan_with(row), f"{cyc}/spec.md": "# Spec\n", "backend/w.py": bw,
                          "w.py": WHERE, ".gitignore": "where.txt\nr.xml\n"})
    rd = f"{cyc}/test-report/validate/round-01"
    r = script(ctx, "run-tests.py", f"{cyc}/plan.md", "--round-dir", rd, cwd=root)
    expect(r, 0, "PASS", problems=problems, label="the backend row")
    if not (root / "backend" / "where.txt").is_file() or (root / "where.txt").exists():
        problems.append("the row did not run from the backend dir")
    if not (root / rd / "r.xml").is_file():
        problems.append("`{round}` did not resolve to the round's dir (as an absolute path)")
    r = script(ctx, "run-tests.py", f"{cyc}/plan.md", "--lint", cwd=root)
    expect(r, 0, problems=problems, label="--lint")
    r = script(ctx, "analyze-gate-check.py", cyc, "--plan-only", "--verbose", cwd=root)
    if r.returncode == 2 or "TP4/b" in (r.stdout or "") + (r.stderr or ""):
        problems.append(f"TP4/b fires on the Munkakönyvtár column: {(r.stdout or '')[-300:]}")
    (root / cyc / "plan.md").write_text(_plan_with(row.replace("| backend |", "| nincs-ilyen |")), encoding="utf-8")
    r = script(ctx, "run-tests.py", f"{cyc}/plan.md", "--lint", cwd=root)
    expect(r, r.returncode, "WD1", "nincs-ilyen", problems=problems, label="non-existent working directory")
    (root / "backend" / "where.txt").unlink()
    old = _plan_with("| unit | gyors | — | `python3 w.py` | — | text | — | lokális | validate |", head=DT_HEAD)
    (root / cyc / "plan.md").write_text(old, encoding="utf-8")
    r = script(ctx, "run-tests.py", f"{cyc}/plan.md", "--round-dir", rd.replace("round-01", "round-02"), cwd=root)
    expect(r, 0, "PASS", problems=problems, label="the old plan")
    if not (root / "where.txt").is_file() or (root / "backend" / "where.txt").exists():
        problems.append("the old plan without the column did not run from the root")
    return done(ctx, problems)


# ── the gates of `planned` rows (E13, script level) ─────────────────────────

def _planned_gates(ctx):
    """The `planned — <command>` row: `run-tests.py` is `exit 2` with the fix command (before acting), `--lint`
    does not flag it; `report-gate-check.py` is `exit 1` on the planned report row of a category that ran;
    `version-bump.py` is `exit 1` on the planned sync row, `VERSION` is not bumped; `conventions-check.py
    planned` lists the three rows (`--json` too), and "none" without a planned row."""
    problems = []
    conv = conventions(rest=REST.replace("## Teszt-riportolás\n\nnincs előírás\n\n", RG_HEAD + (
        "| Teszt-kategória | Futtatási kategóriák | Eszköz | Riport-generáló parancs | Artefaktum a kör-mappában "
        "| Munkakönyvtár |\n|---|---|---|---|---|---|\n"
        "| Unit | unit | jest | planned — npx jest --ci | `junit.xml` | frontend |\n\n")).replace(
        "| — | — | — |\n", "| frontend | frontend | planned — npm version {version} --no-git-tag-version |\n"))
    conv = conv.replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + WD_HEAD
                        + "| unit | gyors | — | planned — npx jest --ci | — | text | — | lokális | — | — | frontend |\n\n")
    root = project(ctx, conv, files={"VERSION": "1.0.0\n"})
    r = script(ctx, "run-tests.py", "--table-source", "conventions", "--conventions", "conventions.md",
               "--round-dir", "test-runs/r1", cwd=root)
    expect(r, 2, "planned", "unit", "/as-project-setup test-execution", problems=problems, label="run-tests")
    if (root / "test-runs" / "r1" / "results.json").exists():
        problems.append("results.json was created despite the planned row")
    r = script(ctx, "run-tests.py", "--table-source", "conventions", "--conventions", "conventions.md", "--lint",
               cwd=root)
    if "WD1" in (r.stdout or "") + (r.stderr or ""):
        problems.append("--lint flagged the (not yet existing) working directory of the planned row")
    r = script(ctx, "conventions-check.py", "planned", cwd=root)
    expect(r, 0, "3 tervezett", "npx jest --ci", "npm version", problems=problems, label="planned")
    r = script(ctx, "conventions-check.py", "planned", "--json", cwd=root)
    try:
        if len(json.loads(r.stdout)) != 3:
            problems.append(f"--json is not three rows: {r.stdout[:200]}")
    except ValueError:
        problems.append(f"--json is not JSON: {r.stdout[:200]}")
    d = root / "specs" / "cycle-01-x" / "test-report" / "validate"
    d.mkdir(parents=True)
    import time
    (d / "results.json").write_text(json.dumps({"started_at": time.time() - 60, "results": [
        {"kategoria": "unit", "status": "PASS"}]}), encoding="utf-8")
    r = script(ctx, "report-gate-check.py", "conventions.md", "specs/cycle-01-x", "--report-subdir",
               "test-report/validate", cwd=root)
    expect(r, 1, "planned", "Unit", problems=problems, label="report-gate")
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    (root / "specs" / "cycle-01-x" / "plan.md").write_text("# Terv\n", encoding="utf-8")
    (root / "src.txt").write_text("x\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "ciklus")
    r = script(ctx, "version-bump.py", "specs/cycle-01-x", cwd=root)
    expect(r, 1, "planned", "frontend", "/as-project-setup versioning", problems=problems, label="version-bump")
    if (root / "VERSION").read_text(encoding="utf-8").strip() != "1.0.0":
        problems.append("VERSION was bumped despite the planned row")
    (root / "conventions.md").write_text(conventions(), encoding="utf-8")
    r = script(ctx, "conventions-check.py", "planned", cwd=root)
    expect(r, 0, "Nincs tervezett", problems=problems, label="no planned row")
    return done(ctx, problems)


def _vb_workdir_rows(ctx):
    """The version-sync table with two modules: `version-bump.py` runs each row from the module's working
    directory (`{version}` is the target version), in row order; a failing row stops it."""
    problems = []
    conv = conventions(rest=REST.replace(
        "| — | — | — |\n", "| fe | frontend | `pwd > v.txt; echo {version} >> v.txt` |\n"
                           "| be | backend | `pwd > v.txt; echo {version} >> v.txt` |\n"))
    root = project(ctx, conv, cycle="cycle-01-x",
                   files={"VERSION": "1.0.0\n", "frontend/.keep": "", "backend/.keep": ""})
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    (root / "specs" / "cycle-01-x" / "plan.md").write_text("# Terv\n", encoding="utf-8")
    (root / "src.txt").write_text("x\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "ciklus")
    r = script(ctx, "version-bump.py", "specs/cycle-01-x", cwd=root)
    expect(r, 0, "VERSION_NEXT=1.1.0", problems=problems, label="bump")
    for mod in ("frontend", "backend"):
        f = root / mod / "v.txt"
        got = f.read_text(encoding="utf-8").split() if f.is_file() else []
        if got != [str((root / mod).resolve()), "1.1.0"] and got[-1:] != ["1.1.0"]:
            problems.append(f"{mod}: the sync row did not run from there / with the target version: {got}")
        elif not got[0].endswith(mod):
            problems.append(f"{mod}: the working directory: {got[0]}")
    return done(ctx, problems)


# ── the `cwd` setting of the `command` plugin ───────────────────────────────

def _command_cwd(ctx):
    """The `cwd` of the `command` plugin: the command runs from the dir relative to the project root, `{out_dir}`
    resolves to an absolute path; a non-existent `cwd` → `FAIL_FATAL` with the fix command (a warning at the
    `implement_check` point); with a `planned — …` `cmd`, `check` is PASS and the run is `FAIL_FATAL`."""
    problems = []
    root = project(ctx, conventions(), files={"frontend/.keep": ""})
    inst = root / ".alespec-plugins" / "instance" / "02-fe"

    def cfg(settings):
        inst.mkdir(parents=True, exist_ok=True)
        (inst / "config.json").write_text(json.dumps({"plugin": "command", "enabled": True,
                                                       "run": [{"point": "implement_check", "priority": 10}],
                                                       "plugin_settings": settings}), encoding="utf-8")
    env = dict(os.environ, AS_PLUGIN_CODE_DIR=str(ROOT / "prompts" / "plugins"))
    rd = "specs/cycle-01-x/test-report/implement"
    cfg({"cmd": "pwd > {out_dir}/pwd.txt", "cwd": "frontend"})
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "plugin")
    r = script(ctx, "plugin-run.py", "--point", "implement_check", "--round-dir", rd, cwd=root, env=env)
    expect(r, 0, "02-fe (command, command): PASS", problems=problems, label="cwd")
    out = list((root / rd).rglob("pwd.txt"))
    got = out[0].read_text(encoding="utf-8").strip() if out else ""
    if not got.endswith("/frontend"):
        problems.append(f"the command did not run from the frontend dir (or there is no pwd.txt): {got!r}")
    cfg({"cmd": "true", "cwd": "nincs-ilyen"})
    r = script(ctx, "plugin-run.py", "--point", "implement_check", "--round-dir", rd + "2", cwd=root, env=env)
    expect(r, r.returncode, "FAIL_FATAL", "`nincs-ilyen` does not exist", problems=problems, label="non-existent cwd")
    cfg({"cmd": "planned — npm test", "cwd": "frontend"})
    r = script(ctx, "plugin-run.py", "--point", "implement_check", "--round-dir", rd + "3", cwd=root, env=env)
    expect(r, r.returncode, "FAIL_FATAL", "planned", problems=problems, label="running the planned cmd")
    r = script(ctx, "plugin-run.py", "--check", "02-fe", cwd=root, env=env)
    expect(r, 0, "planned", problems=problems, label="check on the planned cmd")
    return done(ctx, problems)


# ── the contract guard: changing the working directory ──────────────────────

def _cg_workdir(ctx):
    """`contract-guard.py` treats a working-directory change (`backend` → `frontend`) of an approved plan's machine
    row as a contract change; extending an old table without the column by a column with a `—` working directory
    is not a change."""
    problems = []
    root = project(ctx, conventions(), branch="feature/cycle-01-x")
    cyc = root / "specs" / "cycle-01-x"
    cyc.mkdir(parents=True, exist_ok=True)
    row = "| unit | gyors | — | `python3 w.py` | — | text | — | lokális | validate | — | {wd} |"
    old = _plan_with("| unit | gyors | — | `python3 w.py` | — | text | — | lokális | validate |", head=DT_HEAD)
    (cyc / "plan.md").write_text(old, encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 05-analyze")
    base = git(root, "rev-parse", "HEAD").stdout.strip()
    (cyc / "plan.md").write_text(_plan_with(row.format(wd="—")), encoding="utf-8")
    r = script(ctx, "contract-guard.py", "specs/cycle-01-x", "--base", base, cwd=root)
    if "run-table:unit" in (r.stdout or "") + (r.stderr or ""):
        problems.append(f"adding the column (with an empty working directory) counted as a change: {r.stdout[-300:]}")
    (cyc / "plan.md").write_text(_plan_with(row.format(wd="backend")), encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 05-analyze")
    base = git(root, "rev-parse", "HEAD").stdout.strip()
    (cyc / "plan.md").write_text(_plan_with(row.format(wd="frontend")), encoding="utf-8")
    r = script(ctx, "contract-guard.py", "specs/cycle-01-x", "--base", base, cwd=root)
    out = (r.stdout or "") + (r.stderr or "")
    if "run-table:unit" not in out or "Munkakönyvtár" not in out:
        problems.append(f"the working-directory change is not visible: rc={r.returncode} {out[-300:]}")
    return done(ctx, problems)


CASES = [
    ("setup-engine/two-modules", _engine_two_modules),
    ("setup-engine/empty-repo", _engine_empty_repo),
    ("setup-engine/instance-refs", _engine_instance_refs),
    ("setup-engine/stacks", _engine_stacks),
    ("conventions-check/upgrade-9", _cc_upgrade_9),
    ("run-tests/workdir", _rt_workdir),
    ("run-tests/planned-gates", _planned_gates),
    ("version-bump/workdir-rows", _vb_workdir_rows),
    ("plugin-run/command-cwd", _command_cwd),
    ("contract-guard/workdir", _cg_workdir),
]
