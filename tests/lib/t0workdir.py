"""T0 — a munkakönyvtár, a `planned` build-sorok és a `9`-es formátum (improve-list36 P10: L36-D12, L36-D13).

E12 (almappás Angular + Maven), E13 (üres repó, `planned` sorok és kapuk), E14 (`8` → `9` átvezetés), E18 (egymodulos
fixture stackenként), E19 (a `plan.md` `Munkakönyvtár` oszlopa), és a `command` plugin `cwd` beállítása.
"""
import json
import os
import shutil
from pathlib import Path

from .cases import Result
from .config import ROOT
from .t0scripts import (DT_HEAD, REST, RG_HEAD, conventions, done, expect, git, project, script, set_marker)
from .t0cli import alespec, install

# ── a `9`-es tábla-darabok ───────────────────────────────────────────────────

WD_HEAD = ("| Kategória | Típus | Előfeltétel | Parancs | Eredményfájl | Formátum | Takarítás | Környezet | Fázis "
           "| Előkészítés | Munkakönyvtár |\n|---|---|---|---|---|---|---|---|---|---|---|\n")
WHERE = "import os; open('where.txt', 'w').write(os.getcwd())\n"


def _stub_bin(ctx, names):
    """Ál-eszközök (`mvn`, `npm`, …) egy `bin` mappában: a hívás helyét (`pwd`) és az argumentumait a
    `calls.log`-ba írják, `exit 0`. (PATH, a napló útja)."""
    d = ctx.workdir / "bin"
    d.mkdir(parents=True, exist_ok=True)
    log = ctx.workdir / "calls.log"
    for n in names:
        p = d / n
        p.write_text(f'#!/bin/sh\necho "{n} $(pwd) $*" >> "{log}"\nexit 0\n', encoding="utf-8")
        p.chmod(0o755)
    return f"{d}{os.pathsep}{os.environ.get('PATH', '')}", log


def _walk(ctx, root, overrides, env=None, limit=160):
    """A motor kérdéssorát végigjárja (`next --json` → `answer`): az `overrides` értéke, különben az ajánlás
    (`ok`). (ajánlások {id: érték}, hibaszöveg vagy None)."""
    recs = {}
    for _ in range(limit):
        r = alespec(ctx, root, "setup-engine", "next", "--json", env=env)
        if r.returncode != 0:
            return recs, f"next: rc={r.returncode} {(r.stdout + r.stderr)[-300:]}"
        try:
            q = json.loads(r.stdout)
        except ValueError:
            return recs, None                    # minden kérdés megválaszolva (nem JSON a kimenet)
        if not isinstance(q, dict) or not q.get("id"):
            return recs, None
        qid = q["id"]
        recs[qid] = q.get("recommendation")
        if qid in overrides:
            value = overrides[qid]
        elif q.get("recommendation") not in (None, ""):
            value = "ok"
        else:
            return recs, f"nincs ajánlás és válasz: {qid}"
        a = alespec(ctx, root, "setup-engine", "answer", qid, value, env=env)
        if a.returncode != 0:
            return recs, f"answer {qid}={value!r}: rc={a.returncode} {(a.stdout + a.stderr)[-300:]}"
    return recs, "a kérdéssor nem ért véget"


BASE_ANSWERS = {"overview": "Egy kis demó.", "architecture": "none — egyetlen modul", "ref_lld": "docs/lld.md",
                "test_conventions": "not-yet — később", "report": "undecided", "issue_target": "undecided",
                "implement_checks": "none", "containerization": "—"}


def _files(root, files):
    for rel, text in files.items():
        f = root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")


# ── E12 — almappás Angular + Maven ───────────────────────────────────────────

def _engine_two_modules(ctx):
    """E12 — `frontend/` (Angular, a `karma-junit-reporter` nélkül) és `backend/` (Maven), a gyökérben egyik
    build-fájl sincs: a motor modulonként javasol (`unit-frontend`, `unit-backend`), a sorok munkakönyvtára
    `frontend` / `backend`; az Angular sora `planned — <a tervezett parancs>` (a riportoló hiányzik), a Maven sora
    a valódi parancs; a verzió-szinkron táblája két sort kap, a próbája a modulok mappájából fut (a gyökérben
    nem keres build-fájlt); a `run-tests.py` a Maven sort a `backend`-ből futtatja, az Angular soron megáll."""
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
        problems.append(f"a kategória-ajánlás nem modulonkénti: {recs.get('test_categories')!r}")
    if recs.get("run_workdir.unit-frontend") != "frontend" or recs.get("run_workdir.unit-backend") != "backend":
        problems.append(f"a munkakönyvtár-ajánlás: {recs.get('run_workdir.unit-frontend')!r}, "
                        f"{recs.get('run_workdir.unit-backend')!r}")
    if not str(recs.get("run_command.unit-frontend") or "").startswith("planned — npx ng test"):
        problems.append(f"az Angular sora nem `planned` a riportoló hiányával: {recs.get('run_command.unit-frontend')!r}")
    if recs.get("run_command.unit-backend") != "mvn -q test":
        problems.append(f"a Maven parancs-ajánlása: {recs.get('run_command.unit-backend')!r}")
    vs = str(recs.get("version_sync") or "")
    if "frontend: npm version" not in vs or "backend: mvn" not in vs:
        problems.append(f"a verzió-szinkron ajánlása nem modulonkénti: {vs!r}")
    r = alespec(ctx, root, "setup-engine", "render", env=env)
    expect(r, 0, problems=problems, label="render")
    conv = (root / "conventions.md").read_text(encoding="utf-8") if (root / "conventions.md").is_file() else ""
    for needle in ("| Munkakönyvtár |", "| `frontend` |", "| `backend` |",
                   "| Modul | Munkakönyvtár | Verzió-szinkron parancs |"):
        if needle not in conv:
            problems.append(f"a conventions.md-ből hiányzik: {needle}")
    vs_rows = [l for l in conv.splitlines() if l.startswith(("| frontend |", "| backend |", "| `frontend` |",
                                                              "| `backend` |")) and ("npm version" in l or "mvn" in l)]
    if len(vs_rows) != 2:
        problems.append(f"a verzió-szinkron táblája nem két sor: {vs_rows}")
    log.write_text("", encoding="utf-8")
    r = alespec(ctx, root, "setup-engine", "check", env=env)
    calls = log.read_text(encoding="utf-8")
    if f"npm {root}/frontend version 0.3.0" not in calls or f"mvn {root}/backend" not in calls:
        problems.append(f"a verzió-szinkron próbája nem a modulok mappájából futott: {calls!r}")
    if "pom.xml" in (r.stdout + r.stderr) and "nem található" in (r.stdout + r.stderr):
        problems.append("a próba a gyökérben keresett build-fájlt")
    scripts = root / ".claude" / "scripts"
    log.write_text("", encoding="utf-8")
    full = dict(os.environ, PATH=path)
    r = ctx.run(["python3", str(scripts / "run-tests.py"), "--table-source", "conventions", "--conventions",
                 "conventions.md", "--only", "unit-backend", "--round-dir", "test-runs/r1"], cwd=root, env=full)
    if f"mvn {root}/backend -q test" not in log.read_text(encoding="utf-8"):
        problems.append(f"a Maven sor nem a backend-ből futott: {log.read_text(encoding='utf-8')!r} "
                        f"{(r.stdout + r.stderr)[-200:]}")
    r = ctx.run(["python3", str(scripts / "run-tests.py"), "--table-source", "conventions", "--conventions",
                 "conventions.md", "--round-dir", "test-runs/r2"], cwd=root, env=full)
    expect(r, 2, "planned", "unit-frontend", problems=problems, label="a tervezett Angular sor")
    return done(ctx, problems)


# ── E13 — üres repó ──────────────────────────────────────────────────────────

def _round_lists(ctx, root, env, problems):
    """A kör (`next --round`) a lista-választ a tárolt alakjában számolja tovább (élő próba: a `test_categories`
    szövege karakterenként bomlott, `run_command.u` lett); a `planned` sor indoka a nyelv válasza. A végén az
    állapot törölve (a hívó újra végigjár)."""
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
        problems.append(f"a kör kimenete nem JSON: {r.stdout[:160]}")
        return
    ids = [v["id"] for v in views]
    if "run_command.unit" not in ids or any(i in ("run_command.u", "run_command.n") for i in ids):
        problems.append(f"a kör a kategória-listát nem a tárolt alakban számolta: {ids}")
    row = next((v for v in views if v["id"] == "run_command.unit"), {})
    if row.get("recommendation") != "planned — mvn -q test" or "Java 21" not in (row.get("reason") or ""):
        problems.append(f"a kör `planned` sora vagy indoka hibás: {row}")
    alespec(ctx, root, "setup-engine", "reset", env=env)


def _engine_empty_repo(ctx):
    """E13 — üres repó (csak `README.md`), a nyelv `Java`: a beállítás végigér, a teszt-sor és a verzió-szinkron
    `planned — <a Maven parancs>`, próba nem fut rájuk, a záró üzenet felsorolja; a `conventions-check.py planned`
    listázza; a fázisok belépője (`main-ahead-check.py --skill as-add-cycles`) `exit 0`; a `07` (`run-tests.py`)
    és a `09` (`version-bump.py`) megáll a javító paranccsal; a telepített `01` / `03a` / `03b` hordozza a
    buildet építő ciklus tételét, az `as-quick-flow` ≤ 445 sor mindkét nyelven."""
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    (root / "VERSION").write_text("0.1.0\n", encoding="utf-8")
    (root / "docs").mkdir(exist_ok=True)                 # az API-leíró a név közepén „openapi” (élő próba)
    (root / "docs" / "time-service-openapi.yaml").write_text("openapi: 3.0.3\n", encoding="utf-8")
    path, log = _stub_bin(ctx, ("mvn",))
    env = {"PATH": path}
    # a nyelv a kérdés kérte alakban (a fő nyelv, a többi zárójelben) — élő próba: a „Java 21” nem ismerte fel;
    # a futtatókörnyezet, a csomagkezelő, a build és a teszt-keret ajánlása a nyelv stackjéből jön
    # a tervezett sor elfogadása a parancs maga (élő próba: a modell a `planned — ` előtag nélkül adta vissza) —
    # a motor a tervezett alakot tárolja, különben a próba `pom.xml` nélkül futna, és a `check` bukna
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
        problems.append(f"üres repóban a stack-kérdések ajánlása nem a nyelvből jött: {got}")
    st = json.loads((root / ".alespec-requests" / "setup-state.json").read_text(encoding="utf-8"))["answers"]
    if st.get("run_command.unit") != "planned — mvn -q test":
        problems.append(f"a tervezett sor elfogadása nem a tervezett alakban tárolódott: {st.get('run_command.unit')!r}")
    if st.get("run_command.integration") != "planned — mvn -q verify":
        problems.append(f"üres repóban a build-eszköz parancsa nem tervezett sor: {st.get('run_command.integration')!r}")
    if recs.get("ref_api") != "docs/time-service-openapi.yaml":
        problems.append(f"az API-leírót nem ismerte fel: {recs.get('ref_api')!r}")
    if recs.get("run_command.unit") != "planned — mvn -q test":
        problems.append(f"az üres repó teszt-sora nem `planned`: {recs.get('run_command.unit')!r}")
    if not str(recs.get("version_sync") or "").startswith("planned — mvn"):
        problems.append(f"az üres repó verzió-szinkronja nem `planned`: {recs.get('version_sync')!r}")
    _round_lists(ctx, root, env, problems)
    _walk(ctx, root, answers, env=env)
    r = alespec(ctx, root, "setup-engine", "render", env=env)
    expect(r, 0, problems=problems, label="render")
    (root / ".alespec-secrets").mkdir(exist_ok=True)      # a titok-betöltés jelzése nem a ✓ sor részlete
    (root / ".alespec-secrets" / "local.env").write_text("DEMO_TOKEN=x\n", encoding="utf-8")
    r = alespec(ctx, root, "setup-engine", "check", env=env)
    if ".alespec-secrets/:" in (r.stdout or ""):
        problems.append("a check egy ✓ sor részleteként a betöltött titkok neveit mutatja (élő próba: üresnek olvasták)")
    if log.is_file() and log.read_text(encoding="utf-8").strip():
        problems.append(f"a próba a tervezett sorra is futott: {log.read_text(encoding='utf-8')!r}")
    r = alespec(ctx, root, "setup-engine", "finish", env=env)
    expect(r, 0, "az első ciklus építi: unit → mvn -q test", "mvn -q versions:set", problems=problems,
           label="finish")
    scripts = root / ".claude" / "scripts"
    run = lambda name, *a: ctx.run(["python3", str(scripts / name), *a], cwd=root,  # noqa: E731
                                   env=dict(os.environ, PATH=path))
    r = run("conventions-check.py", "planned")
    expect(r, 0, "tervezett (`planned`) sor", "mvn -q test", problems=problems, label="conventions-check planned")
    r = run("main-ahead-check.py", "--skill", "as-add-cycles")
    expect(r, 0, problems=problems, label="a fázis belépője")
    r = run("run-tests.py", "--table-source", "conventions", "--conventions", "conventions.md",
            "--round-dir", "test-runs/r1")
    expect(r, 2, "planned", "/as-project-setup test-execution", problems=problems, label="a 07 kapuja")
    git(root, "switch", "-q", "main")
    git(root, "merge", "-q", "--ff-only", "feature/project-setup")
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    (root / "specs" / "cycle-01-x").mkdir(parents=True, exist_ok=True)
    (root / "specs" / "cycle-01-x" / "plan.md").write_text("# Terv\n", encoding="utf-8")
    (root / "src.txt").write_text("x\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "ciklus")
    r = run("version-bump.py", "specs/cycle-01-x")
    expect(r, 1, "planned", "/as-project-setup versioning", problems=problems, label="a 09 kapuja")
    if (root / "VERSION").read_text(encoding="utf-8").strip() != "0.1.0":
        problems.append("a tervezett sor mellett a VERSION mégis lépett")
    # egy `knowledge-base` példány mellett a tudásbázis sora nem `—`: a motor nem ajánl, a gyökéroldalt kéri
    kb = root / ".alespec-plugins" / "09-knowledge-base"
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
            problems.append(f"a knowledge-base példány mellett a tudásbázis sora mégis ajánlott: {view}")
    except ValueError:
        problems.append(f"a tudásbázis kérdése nem JSON: {r.stdout[:160]}")
    alespec(ctx, root, "setup-engine", "reset", env=env)
    shutil.rmtree(kb)
    for lang in ("hu", "en"):
        skills = ROOT / "prompts" / f"skills-{lang}"
        if "conventions-check.py planned" not in (skills / "01-add-cycles.md").read_text(encoding="utf-8"):
            problems.append(f"{lang}: az `01` nem hordozza a tervezett sorok tételét")
        for name in ("03a-write-code-plan.md", "03b-write-test-plan.md"):
            if "<field:f_builds_build>" not in (skills / name).read_text(encoding="utf-8"):
                problems.append(f"{lang}: a `{name}` nem hordozza az `f_builds_build` mezőt")
    for lang in ("hu", "en"):
        sub = "qf" + lang
        dest, err = install(ctx, lang, sub=sub)
        if err:
            problems.append(err)
            continue
        qf = next(iter(sorted(dest.glob(".claude/skills/as-quick-flow/SKILL.md"))), None)
        n = len(qf.read_text(encoding="utf-8").splitlines()) if qf else 0
        if not qf or n > 445:
            problems.append(f"{lang}: a telepített as-quick-flow {n} sor (> 445, vagy hiányzik)")
    return done(ctx, problems)


def _engine_plugins_only_refs(ctx):
    """A `plugins-only` félkész `conventions.md` referencia-sorai (a `plugin setup` írta: LLD, HLD, tudásbázis,
    Confluence-mappa) a motor ajánlásai, „a meglévő conventions.md sorából” indokkal — élő próba: a motor `—`-t
    ajánlott, ami a renderben felülírta volna a plugin sorát."""
    problems = []
    root, err = install(ctx, "en")
    if err:
        return Result("fail", err)
    lld, hld = "https://x.atlassian.net/wiki/spaces/D/pages/1/LLD", "https://x.atlassian.net/wiki/spaces/D/pages/2/HLD"
    kb, pub = "https://x.atlassian.net/wiki/spaces/KB/overview", "https://x.atlassian.net/wiki/spaces/D/folder/3/demo"
    (root / "conventions.md").write_text(
        "# Project conventions\n\n**Conventions format:** 10\n**Setup state:** plugins-only\n\n## Project references\n\n"
        f"- **LLD (Low Level Design):** {lld}\n- **HLD (High Level Design):** {hld}\n"
        f"- **Company knowledge base:** {kb}\n- **Generated docs in Confluence:** {pub}\n", encoding="utf-8")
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
    for qid, want in (("ref_lld", lld), ("ref_hld", hld), ("ref_kb", kb), ("ref_confluence", pub)):
        rec, why = got.get(qid, (None, ""))
        if rec != want or "conventions.md" not in (why or ""):
            problems.append(f"{qid}: az ajánlás nem a meglévő sor: {rec!r} ({why!r})")
    return done(ctx, problems)


# ── E18 — egymodulos fixture stackenként ────────────────────────────────────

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
    """E18 — egy-egy egymodulos fixture stackenként (Maven, Gradle, Node, Python, .NET, Go): a felismerő parancs-,
    eredményfájl- és szinkron-javaslata a stack alapértéke, a munkakönyvtár a gyökér; ismeretlen stacknél
    (csak `README.md` + egy `.txt`) a parancs ajánlás nélküli kérdés."""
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
            problems.append(f"{key}: a felismert modulok: {[(m['dir'], m['stack']['key']) for m in mods]}")
            continue
        st_ = mods[0]["stack"]
        if st_["command"] != cmd or st_["result"] != result:
            problems.append(f"{key}: a parancs / eredményfájl javaslata: {st_['command']!r}, {st_['result']!r}")
        if vs not in (st_.get("version_sync") or "—"):
            problems.append(f"{key}: a szinkron-javaslat: {st_.get('version_sync')!r} (várt: …{vs}…)")
    d = ctx.workdir / "stack-unknown"
    _files(d, {"README.md": "# x\n", "notes.txt": "x\n"})
    if eng.detect_modules(d):
        problems.append("ismeretlen stacknél is felismert modult")
    root, err = install(ctx, "hu", sub="unknown")
    if err:
        return Result("fail", err)
    (root / "notes.txt").write_text("x\n", encoding="utf-8")
    answers = dict(BASE_ANSWERS, vcs="git", provider="local", language="COBOL", runtime="—", framework="—",
                   package_manager="—", build_tool="—", test_framework="—")
    recs, err = _walk(ctx, root, answers)
    if not err or "run_command.unit" not in err:
        problems.append(f"ismeretlen stacknél a parancs nem ajánlás nélküli kérdés: {err!r}")
    if recs.get("run_command.unit") is not None:
        problems.append(f"ismeretlen stacknél ajánlás: {recs.get('run_command.unit')!r}")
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
    """E14 — egy `8`-as `conventions.md` (a futtatási és a riport-tábla `Munkakönyvtár` nélkül, a verzió-szinkron
    mezővel): a fázisok belépője `exit 1` a `frissítés` paranccsal (a figyelmeztető `as-run-tests`-nél `0`); az
    `upgrade` a három tételt sorolja; az `--apply` után a jelölő `9`, mindkét tábla üres `Munkakönyvtár` oszlopot
    kap, a mezőből egysoros tábla lesz a parancs szó szerint; a második futás tétel nélküli."""
    problems = []
    root = project(ctx, _conventions_8())
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    expect(r, 1, "/as-project-setup frissítés", problems=problems, label="a 8-as fájl a belépőn")
    r = script(ctx, "conventions-check.py", "upgrade", "--conventions", "conventions.md", cwd=root)
    expect(r, 1, "8 → 10", "Munkakönyvtár", "kis táblává", problems=problems, label="a tételek")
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
            problems.append(f"az átvezetés után hiányzik: {want!r}")
    if "**Verzió-szinkron parancs:**" in text:
        problems.append("a régi verzió-szinkron mező megmaradt")
    r = script(ctx, "conventions-check.py", "upgrade", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, "már a `10` formátumban", problems=problems, label="második futás")
    r = script(ctx, "conventions-check.py", "values", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, problems=problems, label="values")
    r = script(ctx, "run-tests.py", "--table-source", "conventions", "--conventions", "conventions.md", "--lint",
               cwd=root)
    expect(r, 0, problems=problems, label="--lint")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    if "frissítés" in (r.stdout or "") + (r.stderr or ""):
        problems.append(f"a 9-es fájl a belépőn: {(r.stdout or '')[-200:]}")
    return done(ctx, problems)


# ── E19 — a `plan.md` `Munkakönyvtár` oszlopa ────────────────────────────────

def _plan_with(row, head=WD_HEAD):
    return "# Terv\n\n## Gépi futtatási tábla\n\n" + head + row + "\n"


def _rt_workdir(ctx):
    """E19 — a `plan.md` gépi táblájának `Munkakönyvtár` = `backend` sora onnan fut (a parancs és az
    eredményfájl útja is a `backend`-hez képest; a `{round}` abszolút útra oldódik), a `--lint` zöld, az
    `analyze-gate-check.py` TP4/b szabálya nem jelez; nem létező munkakönyvtárra a `--lint` `WD1`; egy régi,
    oszlop nélküli `plan.md` a gyökérből változatlanul fut."""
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
    expect(r, 0, "PASS", problems=problems, label="a backend sor")
    if not (root / "backend" / "where.txt").is_file() or (root / "where.txt").exists():
        problems.append("a sor nem a backend mappából futott")
    if not (root / rd / "r.xml").is_file():
        problems.append("a `{round}` nem a kör mappájára oldódott (abszolút útként)")
    r = script(ctx, "run-tests.py", f"{cyc}/plan.md", "--lint", cwd=root)
    expect(r, 0, problems=problems, label="--lint")
    r = script(ctx, "analyze-gate-check.py", cyc, "--plan-only", "--verbose", cwd=root)
    if r.returncode == 2 or "TP4/b" in (r.stdout or "") + (r.stderr or ""):
        problems.append(f"a TP4/b jelez a Munkakönyvtár oszlopra: {(r.stdout or '')[-300:]}")
    (root / cyc / "plan.md").write_text(_plan_with(row.replace("| backend |", "| nincs-ilyen |")), encoding="utf-8")
    r = script(ctx, "run-tests.py", f"{cyc}/plan.md", "--lint", cwd=root)
    expect(r, r.returncode, "WD1", "nincs-ilyen", problems=problems, label="nem létező munkakönyvtár")
    (root / "backend" / "where.txt").unlink()
    old = _plan_with("| unit | gyors | — | `python3 w.py` | — | text | — | lokális | validate |", head=DT_HEAD)
    (root / cyc / "plan.md").write_text(old, encoding="utf-8")
    r = script(ctx, "run-tests.py", f"{cyc}/plan.md", "--round-dir", rd.replace("round-01", "round-02"), cwd=root)
    expect(r, 0, "PASS", problems=problems, label="a régi terv")
    if not (root / "where.txt").is_file() or (root / "backend" / "where.txt").exists():
        problems.append("a régi, oszlop nélküli terv nem a gyökérből futott")
    return done(ctx, problems)


# ── a `planned` sorok kapui (E13, script-szinten) ───────────────────────────

def _planned_gates(ctx):
    """A `planned — <parancs>` sor: a `run-tests.py` `exit 2` a javító paranccsal (a cselekvés előtt), a `--lint`
    nem jelez rá; a `report-gate-check.py` a lefutott kategória tervezett riport-során `exit 1`; a
    `version-bump.py` a tervezett szinkron-soron `exit 1`, a `VERSION` nem lép; a `conventions-check.py
    planned` a három sort listázza (`--json` is), tervezett sor nélkül „nincs”."""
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
        problems.append("a tervezett sor mellett results.json keletkezett")
    r = script(ctx, "run-tests.py", "--table-source", "conventions", "--conventions", "conventions.md", "--lint",
               cwd=root)
    if "WD1" in (r.stdout or "") + (r.stderr or ""):
        problems.append("a --lint a tervezett sor (még nem létező) munkakönyvtárára jelzett")
    r = script(ctx, "conventions-check.py", "planned", cwd=root)
    expect(r, 0, "3 tervezett", "npx jest --ci", "npm version", problems=problems, label="planned")
    r = script(ctx, "conventions-check.py", "planned", "--json", cwd=root)
    try:
        if len(json.loads(r.stdout)) != 3:
            problems.append(f"a --json nem három sor: {r.stdout[:200]}")
    except ValueError:
        problems.append(f"a --json nem JSON: {r.stdout[:200]}")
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
        problems.append("a tervezett sor mellett a VERSION lépett")
    (root / "conventions.md").write_text(conventions(), encoding="utf-8")
    r = script(ctx, "conventions-check.py", "planned", cwd=root)
    expect(r, 0, "Nincs tervezett", problems=problems, label="nincs tervezett sor")
    return done(ctx, problems)


def _vb_workdir_rows(ctx):
    """A verzió-szinkron táblája két modullal: a `version-bump.py` soronként a modul munkakönyvtárából futtat
    (a `{version}` a célverzió), a sorok sorrendjében; egy sor hibája megállítja."""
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
    expect(r, 0, "VERSION_NEXT=1.1.0", problems=problems, label="léptetés")
    for mod in ("frontend", "backend"):
        f = root / mod / "v.txt"
        got = f.read_text(encoding="utf-8").split() if f.is_file() else []
        if got != [str((root / mod).resolve()), "1.1.0"] and got[-1:] != ["1.1.0"]:
            problems.append(f"{mod}: a szinkron-sor nem onnan / nem a célverzióval futott: {got}")
        elif not got[0].endswith(mod):
            problems.append(f"{mod}: a munkakönyvtár: {got[0]}")
    return done(ctx, problems)


# ── a `command` plugin `cwd` beállítása ──────────────────────────────────────

def _command_cwd(ctx):
    """A `command` plugin `cwd`-je: a parancs a projekt gyökeréhez képesti mappából fut, a `{out_dir}` abszolút
    útra oldódik; nem létező `cwd` → `FAIL_FATAL` a javító paranccsal (az `implement_check` ponton figyelmeztetés);
    `planned — …` `cmd` mellett a `check` PASS, a futás `FAIL_FATAL`."""
    problems = []
    root = project(ctx, conventions(), files={"frontend/.keep": ""})
    inst = root / ".alespec-plugins" / "02-fe"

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
        problems.append(f"a parancs nem a frontend mappából futott (vagy nincs pwd.txt): {got!r}")
    cfg({"cmd": "true", "cwd": "nincs-ilyen"})
    r = script(ctx, "plugin-run.py", "--point", "implement_check", "--round-dir", rd + "2", cwd=root, env=env)
    expect(r, r.returncode, "FAIL_FATAL", "`nincs-ilyen` does not exist", problems=problems, label="nem létező cwd")
    cfg({"cmd": "planned — npm test", "cwd": "frontend"})
    r = script(ctx, "plugin-run.py", "--point", "implement_check", "--round-dir", rd + "3", cwd=root, env=env)
    expect(r, r.returncode, "FAIL_FATAL", "planned", problems=problems, label="a tervezett cmd futása")
    r = script(ctx, "plugin-run.py", "--check", "02-fe", cwd=root, env=env)
    expect(r, 0, "planned", problems=problems, label="check a tervezett cmd-re")
    return done(ctx, problems)


# ── a szerződés-őr: a munkakönyvtár váltása ─────────────────────────────────

def _cg_workdir(ctx):
    """A `contract-guard.py` a jóváhagyott terv gépi sorának munkakönyvtár-váltását (`backend` → `frontend`)
    szerződés-változásnak veszi; a régi, oszlop nélküli tábla `—` munkakönyvtárú oszloppal bővítése nem változás."""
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
        problems.append(f"az oszlop hozzáadása (üres munkakönyvtárral) változásnak számított: {r.stdout[-300:]}")
    (cyc / "plan.md").write_text(_plan_with(row.format(wd="backend")), encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 05-analyze")
    base = git(root, "rev-parse", "HEAD").stdout.strip()
    (cyc / "plan.md").write_text(_plan_with(row.format(wd="frontend")), encoding="utf-8")
    r = script(ctx, "contract-guard.py", "specs/cycle-01-x", "--base", base, cwd=root)
    out = (r.stdout or "") + (r.stderr or "")
    if "run-table:unit" not in out or "Munkakönyvtár" not in out:
        problems.append(f"a munkakönyvtár-váltás nem látszik: rc={r.returncode} {out[-300:]}")
    return done(ctx, problems)


CASES = [
    ("setup-engine/two-modules", _engine_two_modules),
    ("setup-engine/empty-repo", _engine_empty_repo),
    ("setup-engine/plugins-only-refs", _engine_plugins_only_refs),
    ("setup-engine/stacks", _engine_stacks),
    ("conventions-check/upgrade-9", _cc_upgrade_9),
    ("run-tests/workdir", _rt_workdir),
    ("run-tests/planned-gates", _planned_gates),
    ("version-bump/workdir-rows", _vb_workdir_rows),
    ("plugin-run/command-cwd", _command_cwd),
    ("contract-guard/workdir", _cg_workdir),
]
