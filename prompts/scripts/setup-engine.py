#!/usr/bin/env python3
"""A projekt-beállítás motorja (`/as-project-setup`, `./alespec setup-engine`): állapotgép a lemezen.

    setup-engine.py next [--section <szó>…] [--update] [--json]   a következő kérdés (kontextus, lehetőségek,
                                                                 ajánlás és az oka) — vagy `done`
    setup-engine.py answer <id> <érték>                          ellenőrzi és elmenti a választ (`exit 2`: hibás)
    setup-engine.py table [--json]                               a javasolt értékes tábla (a T-sorok, egy jóváhagyásra)
    setup-engine.py render [--dry-run]                           a fájlok: `conventions.md`, `specs/test-conventions.md`,
                                                                 `VERSION`, `.gitignore`, `.alespec-env/…`, a példányok
    setup-engine.py check [--json]                               a minőségi ellenőrzés (csak gépi pontok)
    setup-engine.py finish [--no-commit]                         a commit, az állapotfájlok törlése, a nyitott sorok
    setup-engine.py status | reset

**Az állapot** a `.alespec-requests/setup-state.json`-ban (a válaszok, a hatókör, a mód), a modell javaslatai
(M1–M7: repó-felmérés, architektúra, LLD / HLD, teszt-konvenciók, nagy szabálydokumentum, `sandbox.sh`, szabad
szöveges válasz) a `.alespec-requests/setup-proposals.json`-ban — a skill írja, a motor sémához méri, és
alapértékként ajánlja. A jóváhagyásra váró tábla a `.alespec-requests/conventions-pending.md`-ben (a fázisok
belépője jelzi). Mindhárom a `finish`-nél törlődik. Megszakítás után a `next` ott folytat, ahol abbamaradt.

**A kérdések** sorrendje a skillé volt, most itt áll (`QUESTIONS`): a mag (git, tech stack, teszt-stack,
teszt-futtatás, gyors ellenőrzések, a tesztkulcsok kivétel-listája), a ciklusok előfeltétele (architektúra,
referenciák, teszt-konvenciók), végül a javasolt értékes tábla (T02–T15). A mag és az előfeltétel nem lehet
`undecided`; a tábla sorai igen.

Kilépő kód: `0` rendben · `1` a `check` hibát talált / a `next` szerint még van kérdés (`--strict`) · `2` hibás
hívás vagy válasz (semmi nem íródott).
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lang_keys import command_prefix, commands, fld, sec, st, ui  # noqa: E402
from lang_keys import lang as keys_lang  # noqa: E402

REQ_DIR = ".alespec-requests"
STATE_NAME = "setup-state.json"
PROPOSALS_NAME = "setup-proposals.json"
PENDING_NAME = "conventions-pending.md"
TEMPLATE_BLOCK = "conventions-template.md"
STATE_VERSION = 1
UNDECIDED = "undecided"
SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
PROVIDERS = {"github": "GitHub", "gitlab": "GitLab", "bitbucket-cloud": "Bitbucket Cloud",
             "bitbucket-server": "Bitbucket Server", "local": None}
DEPLOY_STATES = ("not-needed", "needed", "planned", "ready")    # az `undecided` megszűnt
# A `frissítés` / `update` soronként átírható sorai: a mostani érték az ajánlás, az `undecided` helyett az
# új alapérték; a „HTTPS mindenhol” ajánlása `nem`, a mostani érték az indokban.
UPDATE_ROWS = ("deploy_state", "trial_state", "https", "cycle_dev_test")

# A sablon nyelvenkénti címkéi, amelyeknek nincs `fld()` kulcsa (a sablon a projekt nyelvén áll).
LABELS = {
    "hu": {"vcs": "Verziókezelő", "language": "Nyelv", "runtime": "Runtime", "framework": "Framework",
           "package_manager": "Csomagkezelő", "build_tool": "Build eszköz", "containerization": "Konténerizáció",
           "hld": "HLD (High Level Design)", "lld": "LLD (Low Level Design)",
           "api": "API Specifikáció / API-leírók", "api_guideline": "API design guideline / API-szabályzat",
           "db": "Adatbázis Séma", "external": "Külső / üzleti referencia-doksik", "kb": "Céges tudásbázis",
           "confluence": "Generált dokumentumok a Confluence-ben", "repo_url": "Repository URL",
           "pr_target": "PR target branch", "access_test": "Access teszt parancs",
           "pr_submission": "PR submission", "sdd_mode": "SDD mode",
           "skip_pr": "Skip PR validation if unchanged", "version_sync": "Verzió-szinkron parancs",
           "trial_state": "Próba-telepítés állapota", "trial_mode": "Próba-telepítés módja",
           "backend_tests": "Backend tesztek", "test_categories": "Teszt-kategóriák",
           "no_vcs": "NINCS verziókezelő (se GIT, se más), és nem is lesz.", "yes": "igen", "no": "nem",
           "local_env": "lokális", "fast": "gyors", "heavy": "nehéz", "overview": "Projekt áttekintés",
           "structure": "Projekt struktúra", "run_table": "Projekt-szintű futtatási tábla",
           "file_locations": "Tesztfájl-helyek", "not_yet": "még nincs megadva", "status": "Állapot",
           "no_pr_provider": "Lokális (nincs PR)", "not_needed_pr": "a merge után a projekt CI/CD-je telepít"},
    "en": {"vcs": "Version control", "language": "Language", "runtime": "Runtime", "framework": "Framework",
           "package_manager": "Package manager", "build_tool": "Build tool", "containerization": "Containerization",
           "hld": "HLD (High Level Design)", "lld": "LLD (Low Level Design)",
           "api": "API specification / API descriptors", "api_guideline": "API design guideline / API policy",
           "db": "Database schema", "external": "External / business reference documents",
           "kb": "Company knowledge base", "confluence": "Generated docs in Confluence",
           "repo_url": "Repository URL", "pr_target": "PR target branch", "access_test": "Access test command",
           "pr_submission": "PR submission", "sdd_mode": "SDD mode",
           "skip_pr": "Skip PR validation if unchanged", "version_sync": "Version sync command",
           "trial_state": "Trial deploy status", "trial_mode": "Trial deploy mode",
           "backend_tests": "Backend tests", "test_categories": "Test categories",
           "no_vcs": "NO version control (neither GIT nor anything else), and none is planned.", "yes": "yes",
           "no": "no", "local_env": "local", "fast": "gyors", "heavy": "nehez", "overview": "Project overview",
           "structure": "Project structure", "run_table": "Project-level run table",
           "file_locations": "Test file locations", "not_yet": "not provided yet", "status": "Status",
           "no_pr_provider": "Local (no PR)", "not_needed_pr": "after the merge the project's CI/CD deploys"},
}

# A szakasz-szavak (a fázisok megállási üzenetei is ezeket adják) → a kérdések csoportja.
SECTION_WORDS = {
    "architecture": ("architecture",), "architektúra": ("architecture",),
    "test-report": ("report",), "teszt-riportolás": ("report",),
    "review-and-merge": ("pr_submission", "skip_pr_validation", "merge_type", "provider", "repo_url"),
    "deploy": ("deploy", "trial", "deploy_conditions", "dev_deploy"),
    "https": ("https",), "issue-report": ("issue",), "hibajelentés": ("issue",),
    "versioning": ("version",), "verziózás": ("version",),
    "references": ("refs",), "referenciák": ("refs",),
    "support-code": ("support_code",), "tesztelési-segédkód": ("support_code",),
    "secret-exceptions": ("secret_exceptions",), "titok-kivételek": ("secret_exceptions",),
    "test-conventions": ("test_conventions",), "teszt-konvenciók": ("test_conventions",),
    "test-execution": ("tests",), "teszt-futtatás": ("tests",),
}


class Bad(Exception):
    """Hibás válasz vagy hívás (`exit 2`)."""


# ── a környezet ────────────────────────────────────────────────────────────────

def project_root():
    env = os.environ.get("ALESPEC_PROJECT")
    if env:
        return Path(env).resolve()
    if (HERE.parent / "alespec-install.json").is_file():
        return HERE.parent.parent
    return Path.cwd().resolve()


def lang():
    value = keys_lang()
    return value if value in LABELS else "en"


def L(key):
    return LABELS[lang()][key]


def _git(root, *args):
    try:
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def _read(path):
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _no_credentials(url):
    if url and "://" in url and "@" in url.split("://", 1)[1].split("/", 1)[0]:
        scheme, rest = url.split("://", 1)
        return f"{scheme}://{rest.split('@', 1)[1]}"
    return url


# ── a felismerők (M1 előtt a gépies rész) ──────────────────────────────────────

# A stack-enkénti alapértékek: a parancs, a riport (eredményfájl a munkakönyvtárhoz képest, formátum), a
# teszt-glob és a verzió-szinkron. A `needs` a riportoló csomag: ha a modul nem hozza, a sor `planned — <parancs>`
# (a beállítás termékfájlt nem ír; az első ciklus építi meg).
STACK_DEFAULTS = {
    "maven": dict(language="Java", runtime="JVM", package_manager="Maven", build_tool="Maven", test_framework="JUnit 5",
                  command="mvn -q test", result="target/surefire-reports/TEST-*.xml", format="junit",
                  glob="src/test/java/**/*Test.java",
                  version_sync="mvn -q versions:set -DnewVersion={version} -DgenerateBackupPoms=false"),
    "gradle": dict(language="Java", runtime="JVM", package_manager="Gradle", build_tool="Gradle",
                   test_framework="JUnit 5", command="./gradlew test", result="build/test-results/test/TEST-*.xml",
                   format="junit", glob="src/test/**/*Test.*",
                   version_sync="sed -i 's/^version=.*/version={version}/' gradle.properties"),
    "angular": dict(language="TypeScript", runtime="Node.js", package_manager="npm", build_tool="Angular CLI",
                    framework="Angular", test_framework="Karma + Jasmine",
                    command="npx ng test --watch=false --browsers=ChromeHeadless --reporters=junit",
                    result="TESTS-*.xml", format="junit", glob="src/**/*.spec.ts", needs="karma-junit-reporter",
                    version_sync="npm version {version} --no-git-tag-version --allow-same-version"),
    "node": dict(language="JavaScript", runtime="Node.js", package_manager="npm", build_tool="npm",
                 test_framework="Jest", command="npx jest --ci --reporters=default --reporters=jest-junit",
                 result="junit.xml", format="junit", glob="**/*.test.*", needs="jest-junit",
                 version_sync="npm version {version} --no-git-tag-version --allow-same-version"),
    "python": dict(language="Python", runtime="CPython 3", package_manager="pip", build_tool="—",
                   test_framework="pytest", command="python3 -m pytest --junitxml=junit.xml", result="junit.xml",
                   format="junit", glob="tests/**/test_*.py",
                   version_sync="sed -i 's/^version = .*/version = \"{version}\"/' pyproject.toml"),
    "dotnet": dict(language="C#", runtime=".NET", package_manager="NuGet", build_tool="dotnet", test_framework="xUnit",
                   command="dotnet test", result="—", format="—", glob="**/*Tests.cs",
                   version_sync="sed -i 's#<Version>.*</Version>#<Version>{version}</Version>#' {csproj}"),
    "go": dict(language="Go", runtime="Go", package_manager="go modules", build_tool="go", test_framework="go test",
               command="go test ./...", result="—", format="—", glob="**/*_test.go", version_sync="—"),
    "rust": dict(language="Rust", runtime="native", package_manager="cargo", build_tool="cargo",
                 test_framework="cargo test", command="cargo test", result="—", format="—", glob="tests/**/*.rs",
                 version_sync="—"),
}
# a nyelv válaszából a stack (üres repóban: a sorok `planned`-ek a nyelv stackjének parancsával)
LANGUAGE_STACKS = {"java": "maven", "kotlin": "gradle", "typescript": "node", "javascript": "node",
                   "python": "python", "go": "go", "golang": "go", "c#": "dotnet", "csharp": "dotnet",
                   ".net": "dotnet", "rust": "rust", "angular": "angular"}
SKIP_DIRS = {"node_modules", "target", "build", "dist", "out", "venv", ".venv", "test-runs", "export", "specs",
             "docs", "docs-generated"}


def stack_of(d):
    """A mappa stackje a build-fájljaiból (kulcs, adatok) — vagy None."""
    if (d / "angular.json").is_file() and (d / "package.json").is_file():
        key = "angular"
    elif (d / "pom.xml").is_file():
        key = "maven"
    elif (d / "build.gradle").is_file() or (d / "build.gradle.kts").is_file():
        key = "gradle"
    elif (d / "package.json").is_file():
        key = "node"
    elif (d / "pyproject.toml").is_file() or (d / "requirements.txt").is_file():
        key = "python"
    elif any(d.glob("*.csproj")) or any(d.glob("*.sln")):
        key = "dotnet"
    elif (d / "go.mod").is_file():
        key = "go"
    elif (d / "Cargo.toml").is_file():
        key = "rust"
    else:
        return None
    st_ = dict(STACK_DEFAULTS[key], key=key)
    if key == "gradle" and (d / "build.gradle.kts").is_file():
        st_["language"] = "Kotlin"
    if key == "dotnet":
        proj = next(iter(sorted(d.glob("*.csproj"))), None)
        st_["version_sync"] = st_["version_sync"].replace("{csproj}", proj.name) if proj else "—"
    if key in ("node", "angular"):
        try:
            pkg = json.loads(_read(d / "package.json") or "{}")
        except ValueError:
            pkg = {}
        deps = {**(pkg.get("dependencies") or {}), **(pkg.get("devDependencies") or {})}
        if key == "node":
            if (d / "tsconfig.json").is_file() or "typescript" in deps:
                st_["language"] = "TypeScript"
            if "vitest" in deps:
                st_.update(test_framework="Vitest", command="npx vitest run --reporter=junit --outputFile=junit.xml",
                           needs=None)
            for dep, fw in (("next", "Next.js"), ("@nestjs/core", "NestJS"), ("express", "Express"),
                            ("react", "React"), ("vue", "Vue")):
                if dep in deps:
                    st_["framework"] = fw
                    break
        elif "jest" in deps:
            st_.update(test_framework="Jest", command="npx jest --ci --reporters=default --reporters=jest-junit",
                       result="junit.xml", needs="jest-junit")
        for lock, pm in (("pnpm-lock.yaml", "pnpm"), ("yarn.lock", "yarn")):
            if (d / lock).is_file():
                st_["package_manager"] = pm
        scripts = pkg.get("scripts") or {}
        st_["lint"] = "npm run lint" if "lint" in scripts else None
        st_["version"] = pkg.get("version")
        st_["missing"] = st_.get("needs") if st_.get("needs") and st_["needs"] not in deps else None
    elif key == "maven":
        pom = _read(d / "pom.xml")
        if "spring-boot" in pom:
            st_["framework"] = "Spring Boot"
        m = re.search(r"<artifactId>[^<]+</artifactId>\s*<version>([^<]+)</version>", pom)
        st_["version"] = m.group(1).replace("-SNAPSHOT", "") if m else None
    elif key == "python":
        text = (_read(d / "pyproject.toml") + _read(d / "requirements.txt")).lower()
        for dep, fw in (("fastapi", "FastAPI"), ("django", "Django"), ("flask", "Flask")):
            if dep in text:
                st_["framework"] = fw
                break
        if not (d / "pyproject.toml").is_file():
            st_["version_sync"] = "—"
    return st_


def detect_modules(root):
    """A modulok: a gyökér, ha build-fájlja van, különben egy szint mélyen a build-fájlos mappák."""
    top = stack_of(root)
    if top:
        return [{"dir": "", "stack": top}]
    out = []
    for d in sorted(p for p in root.iterdir() if p.is_dir()):
        if d.name.startswith(".") or d.name in SKIP_DIRS:
            continue
        st_ = stack_of(d)
        if st_:
            out.append({"dir": d.name, "stack": st_})
    return out


DEPLOY_GLOBS = (("deploy", "deploy/**"), ("k8s", "k8s/**"), ("helm", "helm/**"), ("charts", "charts/**"),
                ("manifests", "manifests/**"))
SUPPORT_DIRS = ("mocks", "mock-server", "stubs", "fixtures", "test-apps", "testdata")
KEY_PATTERNS = ("*.key", "*.p12", "*.pfx", "*.pem")


def detect(root):
    """A repó gépiesen felismerhető tényei — minden javaslat innen (és a modell javaslat-fájljából) jön."""
    f = {"git": _git(root, "rev-parse", "--is-inside-work-tree") == "true"}
    main = None
    if f["git"]:
        head = _git(root, "symbolic-ref", "--quiet", "refs/remotes/origin/HEAD")
        main = head.rsplit("/", 1)[-1] if head else None
        if not main:
            for cand in ("main", "master"):
                if _git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{cand}"):
                    main = cand
                    break
        f["origin"] = _no_credentials(_git(root, "remote", "get-url", "origin") or "")
    f["main"] = main or "main"
    f.setdefault("origin", "")
    f["provider_installed"] = None
    for base in (".claude", ".agents", ".codex", ".github", ".cursor"):
        try:
            reg = json.loads(_read(root / base / "alespec-install.json") or "{}")
        except ValueError:
            reg = {}
        if isinstance(reg, dict) and reg.get("git_provider"):
            f["provider_installed"] = reg["git_provider"]
            break
    ci = root / ".ci"
    f["sdd_mode"] = "centralized" if ci.is_dir() else "isolated"
    f["ci_rule_based"] = ci.is_dir() and not (ci / "ci-run-skill.sh").is_file()
    f["modules"] = detect_modules(root)
    stack = dict(f["modules"][0]["stack"]) if f["modules"] else None
    f["stack"] = stack or {}
    f["docker"] = any(root.glob("Dockerfile*"))
    f["compose"] = any(root.glob("docker-compose*")) or any(root.glob("compose.y*ml"))
    globs = [g for d, g in DEPLOY_GLOBS if (root / d).is_dir()]
    if f["docker"]:
        globs.append("Dockerfile*")
    if f["compose"]:
        globs.append("docker-compose*")
    if any(root.glob("*.tf")):
        globs.append("*.tf")
    if any(root.glob("src/main/resources/application*.y*ml")):
        globs.append("src/main/resources/application*.yml")
    f["deploy_globs"] = globs
    f["support_globs"] = sorted({f"{p.relative_to(root).as_posix()}/**" for d in SUPPORT_DIRS
                                 for p in list(root.glob(d)) + list(root.glob(f"*/{d}"))
                                 if p.is_dir() and ".git" not in p.parts and "node_modules" not in p.parts})
    gi = _read(root / ".gitignore").splitlines()
    f["gitignore_test_runs"] = "test-runs/" in [x.strip() for x in gi]
    f["version_file"] = _read(root / "VERSION").strip() or None
    keys = []
    if f["git"]:
        out = _git(root, "ls-files", "--", *KEY_PATTERNS) or ""
        keys = [x for x in out.splitlines() if x.strip()]
    f["tracked_keys"] = keys
    refs = {}
    for p in sorted(root.glob("docs/**/*")):
        name = p.name.lower()
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if "lld" in name or "low-level" in name:
            refs.setdefault("lld", rel)
        elif "hld" in name or "high-level" in name or "architecture" in name:
            refs.setdefault("hld", rel)
        elif ("openapi" in name or "swagger" in name) and name.endswith((".yaml", ".yml", ".json")):
            refs.setdefault("api", rel)            # a név közepén is (`time-service-openapi.yaml`, élő próba)
        elif name.endswith(".sql") or "schema" in name:
            refs.setdefault("db", rel)
    for p in sorted(list(root.glob("*openapi*.y*ml")) + list(root.glob("*openapi*.json"))
                    + list(root.glob("*swagger*.y*ml")) + list(root.glob("*swagger*.json"))):
        refs.setdefault("api", p.name)
    f["refs"] = refs
    # egy `knowledge-base` példány a `Company knowledge base` sorát olvassa: ilyenkor a sor nem `—`
    f["kb_instance"] = any('"knowledge-base"' in _read(c) for c in (root / ".alespec-plugins").glob("instance/*/config.json"))
    f["kb_instance_url"] = _kb_instance_root(root)
    # a meglévő `conventions.md` sorai (szakasz-módban és frissítéskor): a referencia-kérdések ezt ajánlják, ha
    # plugin-példány nem ad értéket, különben a `—` válasz felülírná
    conv = root / "conventions.md"
    f["conv_lines"] = {m.group(1).strip(): m.group(2).strip()
                       for m in re.finditer(r"^- \*\*([^*]+):\*\* (.+)$", _read(conv), re.M)} if conv.is_file() else {}
    f["conv_fields"] = {k: _conv_field(_read(conv), k) for k in
                        ("f_deploy_state", "f_trial_deploy_status", "f_https_everywhere", "f_cycle_dev_test")} \
        if conv.is_file() else {}
    # the plugin instances' own `conventions.md` lines (`to-conventions.json`): the reference questions recommend
    # them, and `render` writes them (`plugin_conventions.sync`)
    try:
        f["inst_lines"], f["inst_owners"], _p = __import__("plugin_conventions").collect(root)
    except Exception:       # a broken instance must not stop the setup: `plugin check` reports it
        f["inst_lines"], f["inst_owners"] = {}, {}
    f["top_dirs"] = sorted(p.name for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")
                           and p.name not in ("node_modules", "test-runs", "export"))
    readme = _read(root / "README.md")
    para = [b.strip() for b in re.split(r"\n\s*\n", re.sub(r"^#.*$", "", readme, flags=re.M)) if b.strip()]
    f["readme_first"] = para[0].replace("\n", " ")[:300] if para else None
    f["sonar_code"] = (__import__("plugin_loader").code_root() / "sonar-local").is_dir()
    return f


# ── a kérdések ─────────────────────────────────────────────────────────────────

def _yes(v):
    return v.strip().lower() in ("yes", "igen", "y", "i")


def _is_undecided(v):
    return isinstance(v, str) and v.strip().lower() == UNDECIDED


def _reason_form(v, heads):
    """`<fej> — <indok>` alak (a fej egy a `heads` közül), vagy None."""
    m = re.match(r"^\s*([\w-]+)\s+[—-]+\s+(.+)$", v or "")
    if m and m.group(1).lower() in heads and m.group(2).strip():
        return m.group(1).lower(), m.group(2).strip()
    return None


def v_choice(*options):
    def check(v, _a):
        val = v.strip()
        for o in options:
            if val.lower() == o.lower():
                return o
        raise Bad(ui("se_bad_choice", options=" · ".join(options)))
    return check


def v_text(required=True):
    def check(v, _a):
        val = v.strip()
        if required and not val:
            raise Bad(ui("se_bad_empty"))
        return val or "—"
    return check


def v_list(v, _a):
    """Lista: JSON-tömb, vagy vesszővel / pontosvesszővel tagolt szöveg; a `none` / `nincs` / `—` üres lista."""
    val = v.strip()
    if val.lower() in ("none", "nincs", "—", "-", "[]"):
        return []
    if val.startswith("["):
        try:
            data = json.loads(val)
        except ValueError as e:
            raise Bad(str(e))
        if not isinstance(data, list):
            raise Bad(ui("se_bad_list"))
        return [str(x).strip() for x in data if str(x).strip()]
    return [x.strip() for x in re.split(r"\s*;\s*|\n", val) if x.strip()] if ";" in val or "\n" in val \
        else [x.strip() for x in val.split(",") if x.strip()]


def v_reason_or(*plain, heads=("not-needed",), undecided=True):
    def check(v, _a):
        val = v.strip()
        if undecided and _is_undecided(val):
            return UNDECIDED
        for p in plain:
            if val.lower() == p.lower():
                return p
        rf = _reason_form(val, heads)
        if rf:
            return f"{rf[0]} — {rf[1]}"
        raise Bad(ui("se_bad_choice", options=" · ".join(list(plain) + [f"{h} — <…>" for h in heads]
                                                      + ([UNDECIDED] if undecided else []))))
    return check


def v_cycle_dev_test(v, a):
    """`Ciklusvégi dev-teszt`: `igen` / `nem` (en: `yes` / `no`); `igen` csak `ready` deploy mellett."""
    val = v.strip().strip("`").lower()
    if val in ("igen", "yes"):
        if a.get("deploy_state") not in (None, "ready") and not str(a.get("deploy_state")).startswith("ready"):
            raise Bad(ui("dp_cycle_dev_test_not_ready", v1=fld("f_cycle_dev_test"), v2=fld("f_deploy_state"),
                         state=a.get("deploy_state")))
        return L("yes")
    if val in ("nem", "no"):
        return L("no")
    raise Bad(ui("se_bad_choice", options=f"{L('yes')} · {L('no')}"))


def v_semver_or_undecided(v, _a):
    val = v.strip()
    if _is_undecided(val):
        return UNDECIDED
    if not SEMVER.match(val):
        raise Bad(ui("se_bad_semver"))
    return val


def v_branch(v, _a):
    val = v.strip().strip("`")
    if "cycle-NN" not in val:
        raise Bad(ui("se_bad_branch"))
    return val


def v_lld(v, a):
    val = v.strip()
    if not val or val in ("—", "-") or _is_undecided(val) or val.lower().startswith(("nincs", "none")):
        raise Bad(ui("se_bad_lld"))
    return val


def v_ref(v, _a):
    val = v.strip()
    if _is_undecided(val):
        raise Bad(ui("se_bad_ref_undecided"))
    return val or "—"


def v_arch(v, _a):
    """`none — <indok>` (a kimondott „nincs előírás”), vagy rétegek: `név: mit tartalmaz -> kit hívhat; …`."""
    val = v.strip()
    if _is_undecided(val) or not val:
        raise Bad(ui("se_bad_arch"))
    if val.lower() in ("none", "nincs", "nincs előírás", "none prescribed"):
        return {"none": True, "reason": None}
    rf = _reason_form(val, ("none", "nincs"))
    if rf:
        return {"none": True, "reason": rf[1]}
    layers = []
    for part in [p for p in re.split(r"\s*;\s*|\n", val) if p.strip()]:
        m = re.match(r"^\s*`?([\w.-]+)`?\s*:\s*(.*?)\s*(?:->|→)\s*(.*)$", part)
        if not m:
            raise Bad(ui("se_bad_arch"))
        layers.append({"name": m.group(1), "contains": m.group(2) or "—", "calls": m.group(3).strip() or "—"})
    return {"none": False, "layers": layers}


def v_checks(v, a):
    items = v_list(v, a)
    out = []
    for it in items:
        m = re.match(r"^\s*([a-z0-9][a-z0-9-]*)\s*[=:]\s*(.+)$", it)
        if not m:
            raise Bad(ui("se_bad_check"))
        out.append({"name": m.group(1), "cmd": m.group(2).strip().strip("`")})
    return out


def v_test_conventions(v, _a):
    val = v.strip()
    rf = _reason_form(val, ("not-yet", "later", "később"))
    if rf:
        return {"not_yet": rf[1]}
    if val.startswith("file:"):
        path = val[5:].strip()
        if not Path(path).is_file() and not (project_root() / path).is_file():
            raise Bad(ui("se_bad_file", path=path))
        return {"file": path}
    raise Bad(ui("se_bad_test_conventions"))


def v_report(v, a):
    """`undecided` · `no — <indok>` · sorok: `tesztkat | futtatási kategóriák | eszköz | parancs | artefaktum; …`."""
    val = v.strip()
    if _is_undecided(val):
        return UNDECIDED
    rf = _reason_form(val, ("no", "nem"))
    if rf:
        return {"required": False, "reason": rf[1]}
    rows = []
    for part in [p for p in re.split(r"\s*;\s*|\n", val) if p.strip()]:
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", part)]
        if len(cells) != 5 or not all(cells):
            raise Bad(ui("se_bad_report"))
        rows.append(cells)
    return {"required": True, "rows": rows}


def v_deploy_conditions(v, a):
    items = v_list(v, a)
    out = []
    for it in items:
        m = re.match(r"^\s*`?([^`—]+?)`?\s*(?:—|--)\s*(.+)$", it)
        out.append({"glob": (m.group(1) if m else it).strip(), "why": (m.group(2) if m else "—").strip()})
    return out


def v_issue_code(v, a):
    val = v.strip()
    if not re.match(r"^[A-Za-z0-9][A-Za-z0-9_.-]{1,31}$", val):
        raise Bad(ui("se_bad_project_code"))
    return val


def _cats(a):
    return a.get("test_categories") or []


def Q(qid, group, check, default=None, when=None, table=None, section=None, options=None, multi=False):
    return {"id": qid, "group": group, "check": check, "default": default, "when": when, "table": table,
            "section": section or group, "options": options, "multi": multi}


_STACK_ALIASES = {"unit_command": "command", "unit_glob": "glob"}


def lang_stack_key(a):
    """A nyelv válaszának stackje (`LANGUAGE_STACKS` kulcsa) — a válasz első szavából is („Java 21 (SQL)” → `java`,
    a kérdés maga kéri a zárójeles mellék-nyelveket); vagy None."""
    s = (a.get("language") or "").strip().lower()
    if s in LANGUAGE_STACKS:
        return LANGUAGE_STACKS[s]
    m = re.match(r"[a-z#.+]+", s)
    return LANGUAGE_STACKS.get(m.group(0)) if m else None


BUILD_TOOLS = {"mvn", "./mvnw", "gradle", "./gradlew", "npm", "npx", "yarn", "pnpm", "dotnet", "go", "cargo"}
LANGUAGE_DERIVED = ("runtime", "package_manager", "build_tool", "test_framework")


def _stack(f, key, fallback="—", a=None):
    """A felismert stack értéke; üres repóban (nincs modul) a nyelv válaszának stack-alapértéke; vagy `fallback`."""
    v = (f.get("stack") or {}).get(_STACK_ALIASES.get(key, key))
    if not v and a is not None and not f.get("modules"):
        k = lang_stack_key(a)
        v = STACK_DEFAULTS[k].get(key) if k else None
    return v or fallback


def _vcs(a):
    return a.get("vcs") == "git"


# a keret állandó alapértékei: az ajánlás indoka nem „a repóból felismerve” (élő próba: a `0.1.0` verzió és a
# `squash` is felismertnek látszott)
FIXED_DEFAULTS = {"branch_naming", "merge_type", "run_env", "https", "local_tls", "issue_target", "issue_repo",
                  "gitignore_test_runs", "skip_pr_validation", "trial_mode", "dev_deploy_route", "deploy_rollout",
                  "deploy_state", "trial_state", "dev_deploy_validate", "cycle_dev_test"}


def _fixed_default(qid, facts):
    base = qid.split(".", 1)[0]
    if base in FIXED_DEFAULTS:
        return True
    if base == "version":
        return not facts.get("version_file") and not (facts.get("stack") or {}).get("version")
    if base == "deploy_conditions":
        return not facts.get("deploy_globs")
    return False


def _conv_field(text, key):
    """Egy `**Mező:** érték` sor értéke a `conventions.md`-ből (a `_(…)_` súgó és a backtickek nélkül), vagy None."""
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*)$", text or "", re.M)
    if not m:
        return None
    v = re.sub(r"\s*_\(.*\)_\s*$", "", m.group(1)).replace("`", "").strip()
    return v or None


def _deploy_default(f, a):
    reason = L("not_needed_pr") if a.get("pr_submission") == "yes" else ui("rs_deploy_local")
    return f"not-needed — {reason}"


def _current_or(qid, key, default):
    """A frissítésben a mostani érték (az `undecided` helyett az alapérték); különben az alapérték."""
    def get(f, a):
        cur = (f.get("conv_fields") or {}).get(key) if f.get("update") else None
        if cur and not _is_undecided(cur):
            return cur
        return default(f, a)
    return get


CONV_REFS = {"ref_lld": "lld", "ref_hld": "hld", "ref_kb": "kb", "ref_confluence": "confluence"}
# the engine's label key → the plugin's line kind (`plugin_conventions.KINDS`)
INSTANCE_KIND = {"lld": "lld", "hld": "hld", "kb": "knowledge_base", "confluence": "publish"}


def _inst_ref(f, key):
    """The plugin instances' value for the reference line (comma-separated pointers), or None."""
    v = (f.get("inst_lines") or {}).get(INSTANCE_KIND.get(key, ""))
    return ", ".join(v) if v else None


def _kb_instance_root(root):
    """The root the `knowledge-base` instance points at, to recommend for the `Company knowledge base` line: the
    first address of its `standard_pages` — a Confluence page or space address becomes the space's root
    (`…/wiki/spaces/<KEY>/overview`); any other address as it is. None when there is no such instance or address."""
    for c in sorted((root / ".alespec-plugins").glob("instance/*/config.json")):
        try:
            cfg = json.loads(_read(c))
        except ValueError:
            continue
        if not isinstance(cfg, dict) or cfg.get("plugin") != "knowledge-base":
            continue
        for url in (cfg.get("plugin_settings") or {}).get("standard_pages") or []:
            m = re.match(r"^(https?://[^/?#]+(?:/wiki)?/spaces/[^/?#]+)", str(url))
            if m:
                return m.group(1) + "/overview"
            if re.match(r"^https?://\S+$", str(url)):
                return str(url)
    return None


def _conv_ref(f, key):
    """A plugin-példányok értéke (`_inst_ref`), különben a meglévő `conventions.md` referencia-sorának értéke, ha
    valódi mutató; vagy None."""
    inst = _inst_ref(f, key)
    if inst:
        return inst
    v = (f.get("conv_lines") or {}).get(L(key)) or ""
    if not v or v in ("—", "-", "`—`") or _is_undecided(v.strip("`")) or v.startswith(("<", "_")):
        return None
    return v


def static_questions():
    yes_no = lambda: (L("yes"), L("no"))  # noqa: E731
    return [
        # ── a mag ──
        Q("vcs", "git", v_choice("git", "none"), lambda f, a: "git" if f["git"] else "none", options=("git", "none")),
        Q("main_branch", "git", v_text(), lambda f, a: f["main"], when=_vcs),
        Q("branch_naming", "git", v_branch, lambda f, a: "feature/cycle-NN-<name>", when=_vcs),
        Q("provider", "provider", v_choice(*PROVIDERS), lambda f, a: f["provider_installed"] or _guess_provider(f),
          when=_vcs, options=tuple(PROVIDERS), section="review_and_merge"),
        Q("repo_url", "provider", v_text(False), lambda f, a: f.get("origin") or "—",
          when=lambda a: _vcs(a) and a.get("provider") != "local", section="review_and_merge"),
        Q("merge_type", "provider", v_choice("squash", "merge commit", "rebase"), lambda f, a: "squash",
          when=_vcs, options=("squash", "merge commit", "rebase"), section="review_and_merge"),
        Q("overview", "stack", v_text(), lambda f, a: f.get("readme_first")),
        Q("language", "stack", v_text(), lambda f, a: _stack(f, "language", None)),
        Q("runtime", "stack", v_text(), lambda f, a: _stack(f, "runtime", a=a)),
        Q("framework", "stack", v_text(), lambda f, a: _stack(f, "framework")),
        Q("package_manager", "stack", v_text(), lambda f, a: _stack(f, "package_manager", a=a)),
        Q("build_tool", "stack", v_text(), lambda f, a: _stack(f, "build_tool", a=a)),
        Q("containerization", "stack", v_text(),
          lambda f, a: "Docker" + (" + Docker Compose" if f["compose"] else "") if f["docker"] else "—"),
        Q("test_framework", "tests", v_text(), lambda f, a: _stack(f, "test_framework", None, a=a)),
        Q("test_categories", "tests", v_list, lambda f, a: ", ".join(default_categories(f)), multi=True),
        # (a kategóriánkénti parancs, környezet és glob a `dynamic_questions`-ben)
        Q("implement_checks", "checks", v_checks,
          lambda f, a: ("lint=" + _stack(f, "lint")) if _stack(f, "lint", None) else None, multi=True),
        Q("secret_exceptions", "secret_exceptions", v_list, lambda f, a: None,
          when=lambda a: bool(_FACTS.get("tracked_keys")), multi=True),
        # ── a ciklusok előfeltétele ──
        Q("architecture", "architecture", v_arch, lambda f, a: None),
        Q("arch_model", "architecture", v_text(False), lambda f, a: "—",
          when=lambda a: not (a.get("architecture") or {}).get("none")),
        Q("ref_lld", "refs", v_lld, lambda f, a: _conv_ref(f, "lld") or f["refs"].get("lld")),
        Q("ref_hld", "refs", v_ref, lambda f, a: _conv_ref(f, "hld") or f["refs"].get("hld") or "—"),
        Q("ref_api", "refs", v_ref, lambda f, a: f["refs"].get("api") or "—"),
        Q("ref_api_guideline", "refs", v_ref, lambda f, a: "—"),
        Q("ref_db", "refs", v_ref, lambda f, a: f["refs"].get("db") or "—"),
        Q("ref_external", "refs", v_ref, lambda f, a: "—"),
        Q("ref_kb", "refs", v_ref, lambda f, a: _conv_ref(f, "kb") or f.get("kb_instance_url")
          or (None if f.get("kb_instance") else "—")),
        Q("ref_confluence", "refs", v_ref, lambda f, a: _conv_ref(f, "confluence") or "—"),
        Q("test_conventions", "test_conventions", v_test_conventions, lambda f, a: None),
        # ── a javasolt értékes tábla (T-sorok; `undecided` mondható) ──
        Q("report", "report", v_report, lambda f, a: default_report(a), table="T02"),
        Q("pr_submission", "review_and_merge", v_choice("yes", "no", UNDECIDED),
          lambda f, a: "no" if a.get("provider") == "local" else ("yes" if f["sdd_mode"] == "centralized" else "no"),
          when=_vcs, table="T03", options=("yes", "no", UNDECIDED)),
        Q("skip_pr_validation", "review_and_merge", v_choice("yes", "no", UNDECIDED), lambda f, a: "yes",
          when=lambda a: _vcs(a) and a.get("pr_submission") == "yes", table="T04", options=("yes", "no", UNDECIDED)),
        Q("deploy_state", "deploy", v_reason_or("needed", "planned", "ready", undecided=False),
          _current_or("deploy_state", "f_deploy_state", _deploy_default), table="T06"),
        Q("deploy_env", "deploy", v_text(), None, when=lambda a: a.get("deploy_state") == "ready"),
        Q("deploy_command", "deploy", v_text(), None, when=lambda a: a.get("deploy_state") == "ready"),
        Q("deploy_tag", "deploy", v_text(False), lambda f, a: "—", when=lambda a: a.get("deploy_state") == "ready"),
        Q("deploy_registry", "deploy", v_text(False), lambda f, a: "—",
          when=lambda a: a.get("deploy_state") == "ready"),
        Q("deploy_health", "deploy", v_text(), None, when=lambda a: a.get("deploy_state") == "ready"),
        Q("deploy_rollout", "deploy", v_text(), lambda f, a: "5m", when=lambda a: a.get("deploy_state") == "ready"),
        Q("deploy_rollback", "deploy", v_text(), None, when=lambda a: a.get("deploy_state") == "ready"),
        Q("deploy_diagnostics", "deploy", v_text(False), lambda f, a: "—",
          when=lambda a: a.get("deploy_state") == "ready"),
        Q("deploy_package_smoke", "deploy", v_text(), None, when=lambda a: a.get("deploy_state") == "ready"),
        Q("cycle_dev_test", "deploy", v_cycle_dev_test,
          _current_or("cycle_dev_test", "f_cycle_dev_test", lambda f, a: L("no")), table="T06",
          options=(L("yes"), L("no"))),
        Q("trial_state", "trial", v_reason_or("needed", "planned", "ready", undecided=False),
          _current_or("trial_state", "f_trial_deploy_status", lambda f, a: f"not-needed — {ui('rs_trial_none')}"),
          table="T07"),
        Q("trial_mode", "trial", v_choice("sandbox", "local-cluster"), lambda f, a: "sandbox",
          when=lambda a: a.get("trial_state") in ("planned", "ready"), options=("sandbox", "local-cluster")),
        Q("https", "https", v_reason_or(L("yes"), heads=("nem", "no")),
          lambda f, a: f"{L('no')} — {ui('rs_https_local')}", table="T09"),
        Q("local_tls", "https", v_text(), lambda f, a: "`local-tls.py`", table="T09"),
        Q("issue_target", "issue", v_choice("alespec-repo", "command", "helyben", "local", UNDECIDED),
          lambda f, a: "alespec-repo", table="T10",
          options=("alespec-repo", "command", ui_status_local(), UNDECIDED)),
        Q("issue_project_code", "issue", v_issue_code, lambda f, a: None,
          when=lambda a: a.get("issue_target") not in (None, UNDECIDED), table="T10"),
        Q("issue_customer_terms", "issue", v_text(), lambda f, a: None,
          when=lambda a: a.get("issue_target") in ("alespec-repo", "command"), table="T10"),
        Q("issue_command", "issue", v_text(), None, when=lambda a: a.get("issue_target") == "command", table="T10"),
        Q("issue_repo", "issue", v_text(False), lambda f, a: "—",
          when=lambda a: a.get("issue_target") == "alespec-repo", table="T10"),
        Q("version", "version", v_semver_or_undecided,
          lambda f, a: f["version_file"] or _stack(f, "version", None) or "0.1.0", table="T11"),
        Q("version_sync", "version", v_version_sync,
          lambda f, a: UNDECIDED if a.get("version") == UNDECIDED else default_version_sync(f, a),
          when=lambda a: "version" in a, table="T11"),
        Q("gitignore_test_runs", "gitignore", v_choice("yes", "no"), lambda f, a: "yes",
          when=lambda a: _vcs(a) and not _FACTS.get("gitignore_test_runs"), table="T13", options=("yes", "no")),
        Q("deploy_conditions", "deploy_conditions", v_deploy_conditions,
          lambda f, a: "; ".join(f"{g} — {ui('se_why_deploy_file')}" for g in f["deploy_globs"]) or "none",
          table="T14", multi=True),
        Q("dev_deploy_validate", "dev_deploy", v_reason_or("yes", heads=("no",)),
          lambda f, a: f"no — {ui('rs_dev_deploy_no')}", table="T14"),
        Q("dev_deploy_route", "dev_deploy", v_choice("all", "no-pr"), lambda f, a: "no-pr",
          when=lambda a: a.get("dev_deploy_validate") == "yes", table="T14", options=("all", "no-pr")),
        Q("support_code", "support_code", v_list, lambda f, a: ", ".join(f["support_globs"]) or "none",
          table="T15", multi=True),
        # ── a `frissítés` / `update` ága: a régi formátum átvezetése (`conventions-check.py upgrade`) ──
        Q("upgrade", "upgrade", v_choice("yes", "no"), lambda f, a: "yes", options=("yes", "no")),
    ]


def ui_status_local():
    return "helyben" if lang() == "hu" else "local"


def _guess_provider(f):
    url = (f.get("origin") or "").lower()
    if "github.com" in url:
        return "github"
    if "gitlab" in url:
        return "gitlab"
    if "bitbucket.org" in url:
        return "bitbucket-cloud"
    return "local" if not url else None


def default_categories(f):
    """Modulonként egy gyors kategória (`unit`; több modulnál `unit-<mappa>`)."""
    mods = f.get("modules") or []
    if len(mods) <= 1:
        return ["unit"]
    return [f"unit-{m['dir']}" if m["dir"] else "unit" for m in mods]


def module_of(cat, a):
    """A kategória modulja: a `default_categories` szerinti párosítás; vagy None."""
    mods = _FACTS.get("modules") or []
    for m, name in zip(mods, default_categories(_FACTS)):
        if name == cat:
            return m
    return None


def stack_for(cat, a):
    """A kategória stackje: a moduljáé; üres repóban a nyelv válaszáé (`planned` sorokhoz); vagy None."""
    m = module_of(cat, a)
    if m:
        return m["stack"]
    if not _FACTS.get("modules") and cat == (_cats(a) or [None])[0]:
        key = lang_stack_key(a)
        if key:
            return dict(STACK_DEFAULTS[key], key=key, missing="build")
    return None


def default_command(cat, a):
    """A kategória ajánlott parancsa: a stack alapértéke; a hiányzó build vagy riportoló mellett `planned — …`."""
    st_ = stack_for(cat, a)
    if not st_:
        return None
    return f"planned — {st_['command']}" if st_.get("missing") else st_["command"]


def default_version_sync(f, a):
    """A verzió-szinkron ajánlása: modulonként `<mappa>: <parancs>` (`;`), egy gyökér-modulnál a parancs; üres
    repóban a nyelv stackjének parancsa `planned`-ként."""
    mods = f.get("modules") or []
    if not mods:
        st_ = stack_for((_cats(a) or ["unit"])[0], a)
        vs = st_["version_sync"] if st_ else "—"
        return f"planned — {vs}" if vs != "—" else "—"
    parts = [(m["dir"], m["stack"].get("version_sync") or "—") for m in mods]
    parts = [(d, c) for d, c in parts if c != "—"]
    if not parts:
        return "—"
    if len(parts) == 1 and not parts[0][0]:
        return parts[0][1]
    return "; ".join(f"{d or '.'}: {c}" for d, c in parts)


def v_version_sync(v, _a):
    """`—` · `undecided` · egy parancs (a gyökérből) · `<mappa>: <parancs>; …` (soronként egy modul; a parancs lehet
    `planned — <parancs>`). → [{"module", "wd", "cmd"}] vagy a két szó."""
    val = v.strip()
    if _is_undecided(val):
        return UNDECIDED
    if val in ("", "—", "-") or val.lower() in ("none", "nincs"):
        return "—"
    rows = []
    for part in [p.strip() for p in re.split(r"\s*;\s*|\n", val) if p.strip()]:
        m = re.match(r"^([\w./-]+):\s+(.+)$", part)
        if m and not m.group(1).lower().startswith(("planned", "http")):
            wd = "" if m.group(1) == "." else m.group(1).strip("/")
            rows.append({"module": wd or "—", "wd": wd, "cmd": m.group(2).strip().strip("`")})
        else:
            rows.append({"module": "—", "wd": "", "cmd": part.strip("`")})
    return rows


def dynamic_questions(a):
    """A kategóriánkénti kérdések (a `test_categories` válasza után)."""
    out = []
    f = _FACTS
    for i, cat in enumerate(_cats(a)):
        out.append(Q(f"run_command.{cat}", "tests", v_text(),
                     (lambda f, a, cat=cat: default_command(cat, a))))
        out.append(Q(f"run_workdir.{cat}", "tests", v_text(False),
                     (lambda f, a, cat=cat: (module_of(cat, a) or {}).get("dir") or "—")))
        out.append(Q(f"run_env.{cat}", "tests", v_choice("local", "remote"), lambda f, a: "local",
                     options=("local", "remote")))
        out.append(Q(f"run_target.{cat}", "tests", v_text(), None,
                     when=(lambda a, cat=cat: a.get(f"run_env.{cat}") == "remote")))
        out.append(Q(f"run_probe.{cat}", "tests", v_text(), None,
                     when=(lambda a, cat=cat: a.get(f"run_env.{cat}") == "remote")))
        out.append(Q(f"test_glob.{cat}", "tests", v_text(), (lambda f, a, cat=cat: default_glob(cat, a))))
    return out


def default_glob(cat, a):
    st_ = stack_for(cat, a)
    if not st_:
        return None
    wd = (module_of(cat, a) or {}).get("dir")
    return f"{wd}/{st_['glob']}" if wd else st_["glob"]


def run_result(cat, a):
    """(eredményfájl, formátum) a kategória sorához: a stack alapértéke, ha a parancs az ajánlott (vagy annak
    tervezett alakja); különben `—` (a szöveges kimenetet a futtató olvassa)."""
    st_ = stack_for(cat, a)
    cmd = (a.get(f"run_command.{cat}") or "").strip().strip("`")
    if st_ and cmd.split("—", 1)[-1].strip() == st_["command"]:
        return st_["result"], st_["format"]
    return "—", "—"


def default_report(a):
    """A T02 ajánlása: a kategóriák sorai, amelyeknek van riport-fájlja (`run_result`) — `kategória | kategória |
    eszköz | parancs | artefaktum; …` (a `planned` parancs a tervezett alakjával); ha egyiknek sincs, `undecided`
    (a kódterv belépője ezen megáll — az ok és a záró üzenet kimondja)."""
    from doc_parsers import planned_command
    rows = []
    found = [(cat, (a.get(f"run_command.{cat}") or "").strip().strip("`"), run_result(cat, a)[0],
              (stack_for(cat, a) or {}).get("test_framework") or (stack_for(cat, a) or {}).get("build_tool"))
             for cat in _cats(a)] or _conv_run_rows()
    for cat, cmd, result, tool in found:
        cmd = planned_command(cmd) if planned_command(cmd) is not None else cmd
        cells = [cat, cat, tool or "—", cmd, result]
        if result in ("", "—") or not cmd or any(("|" in c or ";" in c) for c in cells):
            continue
        rows.append(" | ".join(cells))
    return "; ".join(rows) if rows else UNDECIDED


def _conv_run_rows():
    """A szakasz-mód (`/as-project-setup test-report`) sorai, amikor a kategóriák nem válaszok: a meglévő
    `conventions.md` `## Teszt-futtatás` táblájából — [(kategória, parancs, eredményfájl, eszköz)]; az eszköz a
    `Backend tesztek` sor."""
    text = _read(project_root() / "conventions.md")
    s, e = section_span(text, sec("cv_test_execution")) if text else (0, 0)
    tool = (_FACTS.get("conv_lines") or {}).get(L("backend_tests"))
    out, head = [], None
    for line in text[s:e].splitlines():
        if not line.startswith("|") or re.match(r"^\|[\s|:-]+\|$", line):
            continue
        cells = [c.strip().strip("`") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if cells and cells[0] == fld("f_category"):
            head = len(cells)
            continue
        if head and head >= 8 and len(cells) == head and cells[0] and not cells[0].startswith("<"):
            out.append((cells[0], cells[3], cells[4], tool))
        elif head and len(cells) != head:
            head = None
    return out


_FACTS = {}


def all_questions(a):
    qs = static_questions()
    i = next(n for n, q in enumerate(qs) if q["id"] == "test_categories") + 1
    return qs[:i] + dynamic_questions(a) + qs[i:]


# ── az állapot ─────────────────────────────────────────────────────────────────

def req(root, name):
    return Path(root) / REQ_DIR / name


def load_state(root):
    try:
        data = json.loads(req(root, STATE_NAME).read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("version") == STATE_VERSION:
            return data
    except (OSError, ValueError):
        pass
    return {"version": STATE_VERSION, "answers": {}, "sections": None, "update": False,
            "started": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")}


def save_state(root, state):
    path = req(root, STATE_NAME)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def load_proposals(root):
    """A skill javaslat-fájlja (M1–M7): `{"<kérdés-id>": {"value": "<szöveg>", "reason": "<egy mondat>"}}`.
    A sémán kívüli kulcs vagy alak kimarad (figyelmeztetéssel); a motor a saját ellenőrzésén is átviszi."""
    path = req(root, PROPOSALS_NAME)
    if not path.is_file():
        return {}, []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        return {}, [ui("se_proposals_bad", err=e)]
    if not isinstance(data, dict):
        return {}, [ui("se_proposals_bad", err="{…}")]
    out, warns = {}, []
    for k, v in data.items():
        if isinstance(v, dict) and isinstance(v.get("value"), str) and isinstance(v.get("reason", ""), str):
            out[k] = {"value": v["value"], "reason": v.get("reason") or ""}
        else:
            warns.append(ui("se_proposals_skip", key=k))
    return out, warns


def in_scope(q, state):
    if state.get("update") or q["group"] == "upgrade":
        return bool(state.get("update")) and (q["group"] == "upgrade" or q["id"] in UPDATE_ROWS)
    sections = state.get("sections")
    if not sections:
        return True
    groups = {g for w in sections for g in SECTION_WORDS.get(w, ())}
    return q["group"] in groups or q["id"] in groups or q["section"] in groups


def applicable(q, answers):
    return q["when"] is None or q["when"](answers)


def recommend(q, facts, answers, proposals):
    """(ajánlott érték vagy None, az oka)."""
    p = proposals.get(q["id"])
    if p:
        try:
            q["check"](p["value"], answers)
            return p["value"], p["reason"] or ui("se_reason_model")
        except Bad:
            pass
    if q["default"] is None:
        return None, ui("se_reason_none")
    value = q["default"](facts, answers)
    if q["id"] == "ref_kb" and value is None:
        return None, ui("se_reason_kb_instance")
    if q["id"] == "ref_kb" and value == facts.get("kb_instance_url") and not _conv_ref(facts, "kb"):
        return value, ui("se_reason_kb_from_instance")
    if q["id"] in CONV_REFS and value and value == _inst_ref(facts, CONV_REFS[q["id"]]):
        kind = INSTANCE_KIND[CONV_REFS[q["id"]]]
        return value, ui("se_reason_from_instance", names=", ".join((facts.get("inst_owners") or {}).get(kind, [])))
    if q["id"] in CONV_REFS and value and value == _conv_ref(facts, CONV_REFS[q["id"]]):
        return value, ui("se_reason_conventions")
    if facts.get("update") and q["id"] in UPDATE_ROWS:
        cur = (facts.get("conv_fields") or {}).get({"deploy_state": "f_deploy_state", "trial_state":
                                                    "f_trial_deploy_status", "https": "f_https_everywhere",
                                                    "cycle_dev_test": "f_cycle_dev_test"}[q["id"]])
        return value, ui("se_reason_update_current", value=cur or "—")
    if q["id"] == "report":
        return value, ui("se_reason_report_undecided" if value == UNDECIDED else "se_reason_report_from_tests")
    if q["id"] == "deploy_state" and facts.get("deploy_globs"):
        return value, ui("se_reason_default_deploy_files", files=", ".join(facts["deploy_globs"]))
    if _fixed_default(q["id"], facts):
        return value, ui("se_reason_default")
    if q["id"] == "provider" and facts.get("provider_installed"):
        return value, ui("se_reason_provider_installed")
    derived = q["id"] in LANGUAGE_DERIVED and not (facts.get("stack") or {}).get(q["id"])
    planned = q["id"].split(".", 1)[0] in ("run_command", "test_glob", "version_sync") and not facts.get("modules")
    if (derived or planned) and value not in (None, "—", UNDECIDED):
        return value, ui("se_reason_language", language=answers.get("language") or "—")
    return value, (ui("se_reason_detected") if value not in (None, "—", UNDECIDED) else ui("se_reason_default"))


# Gyakorló telepítésben (`"training_mode": true`, `--training-mode`) a beállítás csak ezeket kérdezi; a többi
# ajánlását a motor maga fogadja el (`state["auto"][id] = "training"`), az ajánlás nélkülit a modell találja ki
# (`"invent": true` — a modell válaszol, nem kérdez). A szakasz-újraállítás és a frissítés a rendes úton megy.
TRAINING_ASK = ("overview", "language", "framework")


def training(state=None):
    if os.environ.get("ALESPEC_SETUP_TRAINING") in ("0", "1"):         # a tesztek kapcsolója
        return os.environ["ALESPEC_SETUP_TRAINING"] == "1"
    if state is not None and (state.get("sections") or state.get("update")):
        return False
    try:
        from training_banner import training_mode
    except ImportError:
        return False
    return training_mode(HERE)


def question_view(q, facts, answers, proposals, remaining, train=False):
    value, why = recommend(q, facts, answers, proposals)
    base = q["id"].split(".", 1)[0]
    cat = q["id"].split(".", 1)[1] if "." in q["id"] else None
    return {"id": q["id"], "group": q["group"], "table_row": q["table"],
            "question": ui(f"se_q_{base}", category=cat or ""),
            "context": ui(f"se_c_{base}", category=cat or ""),
            "options": list(q["options"]) if q["options"] else None,
            "recommendation": value, "reason": why,
            "undecided_allowed": bool(q["table"]), "remaining": remaining,
            **({"training": True, "ask": q["id"] in TRAINING_ASK, "invent": q["id"] not in TRAINING_ASK}
               if train else {})}


def next_question(root, state):
    facts = _FACTS
    proposals, _w = load_proposals(root)
    answers = state["answers"]
    # a telepítésből jövő értékek: nem kérdés
    if facts.get("provider_installed") and "provider" not in answers and \
            (state.get("sections") is None or "review-and-merge" in (state.get("sections") or ())):
        if answers.get("vcs", "git") == "git" and "vcs" in answers:
            answers["provider"] = facts["provider_installed"]
            state.setdefault("auto", {})["provider"] = "install"
    train = training(state)
    while True:
        pending = [q for q in all_questions(answers)
                   if in_scope(q, state) and applicable(q, answers) and q["id"] not in answers]
        if not pending:
            return None, 0
        q = pending[0]
        if not train or q["id"] in TRAINING_ASK:
            return q, len(pending)
        value, _why = recommend(q, facts, answers, proposals)
        if value is None:
            return q, len(pending)                 # a modell találja ki (`invent`)
        try:
            answers[q["id"]] = q["check"](value, answers)
        except Bad:
            return q, len(pending)
        state.setdefault("auto", {})[q["id"]] = "training"


# ── a renderelés ───────────────────────────────────────────────────────────────

def template_text(root):
    """A `conventions.md` sablonja a projekt nyelvén: a telepítő a scriptek mellé írja (`conventions-template.md`);
    a forrásfában (tesztek) a `prompts/lang/<nyelv>/00-project-setup.md` horgonya."""
    p = HERE / TEMPLATE_BLOCK
    if p.is_file():
        return commands(p.read_text(encoding="utf-8"))
    src = HERE.parent / "lang" / lang() / "00-project-setup.md"          # a forrásfa (tesztek)
    m = re.search(r"<!-- ANCHOR:conventions-sablon -->\n(.*?)<!-- ANCHOR:", _read(src), re.S)
    if m:
        return m.group(1).strip() + "\n"
    raise Bad(ui("se_no_template", block=TEMPLATE_BLOCK))


def _field_re(label):
    return re.compile(r"^(?P<pre>(?:- )?)\*\*(?P<label>" + re.escape(label) + r"(?: \([^)*]*\))?):\*\*.*$", re.M)


def put(text, label, value, required=True):
    rx = _field_re(label)
    if not rx.search(text):
        if required:
            raise Bad(ui("se_no_field", field=label))
        return text
    return rx.sub(lambda m: f"{m.group('pre')}**{m.group('label')}:** {value}", text, count=1)


def section_span(text, title):
    """A `## <title>` szakasz (start, end) indexe — a következő `## ` fejlécig."""
    m = re.search(r"^## " + re.escape(title) + r"[ \t]*$", text, re.M)
    if not m:
        raise Bad(ui("se_no_section", section=title))
    n = re.search(r"^## ", text[m.end():], re.M)
    return m.end(), (m.end() + n.start()) if n else len(text)


def replace_table_rows(text, header_first_cell, rows, within=None):
    """A `| <header_first_cell> | …` fejlécű tábla adatsorai helyett a `rows` (a fejléc és az elválasztó marad)."""
    start, end = within or (0, len(text))
    seg = text[start:end]
    m = re.search(r"^\| " + re.escape(header_first_cell) + r" \|.*\n\|[-| ]+\|\n((?:\|.*\n)*)", seg, re.M)
    if not m:
        raise Bad(ui("se_no_table", table=header_first_cell))
    body = "".join(r + "\n" for r in rows)
    seg = seg[:m.start(1)] + body + seg[m.end(1):]
    return text[:start] + seg + text[end:]


def replace_section_body(text, title, body):
    s, e = section_span(text, title)
    return text[:s] + "\n\n" + body.strip("\n") + "\n\n" + text[e:].lstrip("\n")


def _code(v):
    v = (v or "").strip()
    if not v or v in ("—", "-") or v.startswith("`"):
        return v or "—"
    return f"`{v}`"


def _cell(v):
    return (v or "—").replace("|", "\\|")


def _prefix_for(cat, used):
    base = cat.upper() if "-" in cat else cat[:1].upper()
    base = re.sub(r"[^A-Z0-9-]", "", base) or "T"
    p, n = base, 2
    while p in used:
        p, n = f"{base}{n}", n + 1
    used.add(p)
    return p


def render_conventions(root, a, base_text):
    text = base_text
    lg = lang()
    if "overview" in a:
        text = replace_section_body(text, L("overview"), a["overview"])
    for key in ("language", "runtime", "framework", "package_manager", "build_tool", "containerization"):
        if key in a:
            text = put(text, L(key), a[key])
    # a referenciák
    for qid, key in (("ref_hld", "hld"), ("ref_lld", "lld"), ("ref_api", "api"), ("ref_api_guideline",
                     "api_guideline"), ("ref_db", "db"), ("ref_external", "external"), ("ref_kb", "kb"),
                     ("ref_confluence", "confluence")):
        if qid in a and not _inst_ref(_FACTS, key):
            text = put(text, L(key), a[qid])
    # a projekt struktúrája (a repó gyökér-mappái)
    if "overview" in a and _FACTS.get("top_dirs"):
        s, e = section_span(text, L("structure"))
        lines = [f"- `{d}/`" for d in _FACTS["top_dirs"]]
        text = text[:s] + "\n\n" + "\n".join(lines) + "\n\n" + text[e:].lstrip("\n")
    # az architektúra
    if "architecture" in a:
        arch = a["architecture"]
        title = sec("cv_architecture")
        if arch.get("none"):
            none = _arch_none()
            line = none + (f" — {arch['reason']}" if arch.get("reason") else "")
            s, e = section_span(text, title)
            intro = re.match(r"\s*(_[^\n]*_\n)", text[s:e])
            body = (intro.group(1) + "\n" if intro else "") + line
            text = replace_section_body(text, title, body)
        else:
            rows = [f"| `{x['name']}` | {_cell(x['contains'])} | {_cell(x['calls'])} |" for x in arch["layers"]]
            text = replace_table_rows(text, fld("f_layer"), rows, within=section_span(text, title))
            text = put(text, fld("f_arch_processing_model"), a.get("arch_model") or "—")
            text = put(text, fld("f_arch_test_consequence"), "—")
    # git
    if a.get("vcs") == "none":
        text = put(text, L("vcs"), L("no_vcs"))
    elif a.get("vcs") == "git":
        text = put(text, L("vcs"), "git")
        if "main_branch" in a:
            text = put(text, fld("f_main_branch"), f"`{a['main_branch']}` — " + _keep_tail(text, fld("f_main_branch")))
        if "branch_naming" in a:
            text = put(text, fld("f_branch_naming"), f"`{a['branch_naming']}`")
    # merge stratégia
    if "provider" in a:
        name = PROVIDERS[a["provider"]] or L("no_pr_provider")
        text = put(text, fld("f_provider"), name)
    if "repo_url" in a:
        text = put(text, L("repo_url"), a["repo_url"])
    if "main_branch" in a:
        text = put(text, L("pr_target"), f"`{a['main_branch']}`")
    if "merge_type" in a:
        text = put(text, fld("f_merge_type"), a["merge_type"])
    if a.get("provider") in ("github", "gitlab"):
        tool = "gh" if a["provider"] == "github" else "glab"
        text = put(text, L("access_test"), f"`{tool} auth status`")
    # review and merge
    if a.get("vcs") == "none":
        for key in ("pr_submission", "skip_pr"):
            text = put(text, L(key), "n/a")
    else:
        if "pr_submission" in a:
            text = put(text, L("pr_submission"), a["pr_submission"])
        if "pr_submission" in a or "skip_pr_validation" in a:
            text = put(text, L("skip_pr"), a.get("skip_pr_validation", "n/a")
                       if a.get("pr_submission") == "yes" else "n/a")
    text = put(text, L("sdd_mode"), _FACTS.get("sdd_mode", "isolated"))
    # verziózás
    if "version_sync" in a:
        vs = a["version_sync"]
        vrows = [f"| — | — | {_code(vs)} |"] if isinstance(vs, str) else [
            f"| {r['module']} | {_code(r['wd']) if r['wd'] else '—'} | {_code(r['cmd'])} |" for r in vs]
        text = replace_table_rows(text, fld("f_vs_module"), vrows, within=section_span(text, sec("cv_versioning")))
    # deploy
    if "deploy_state" in a:
        text = put(text, fld("f_deploy_state"), _code(a["deploy_state"]))
        if a["deploy_state"] == "ready":
            for qid, key in (("deploy_env", "f_deploy_env"), ("deploy_command", "f_deploy_command"),
                             ("deploy_tag", "f_deploy_tag"), ("deploy_registry", "f_deploy_registry"),
                             ("deploy_health", "f_deploy_health_check"),
                             ("deploy_rollout", "f_deploy_rollout_timeout"),
                             ("deploy_rollback", "f_deploy_rollback_command"),
                             ("deploy_diagnostics", "f_deploy_diagnostics"),
                             ("deploy_package_smoke", "f_package_smoke")):
                if qid in a:
                    text = put(text, fld(key), _code(a[qid]) if key != "f_deploy_env" else a[qid])
    if "cycle_dev_test" in a:
        text = put(text, fld("f_cycle_dev_test"), a["cycle_dev_test"])
    if "trial_state" in a:
        text = put(text, L("trial_state"), _code(a["trial_state"]))
        text = put(text, L("trial_mode"), _code(a.get("trial_mode")) if a["trial_state"] in ("planned", "ready")
                   else "—")
    if "deploy_conditions" in a:
        title = sec("cv_deploy_conditions")
        rows = [f"| `files` | `{x['glob']}` | {_cell(x['why'])} |" for x in a["deploy_conditions"]]
        rows.append(f"| `config` | `deploy-source` | {_cell(ui('se_why_deploy_source'))} |")
        text = replace_table_rows(text, fld("f_dc_kind"), rows, within=section_span(text, title))
    if "dev_deploy_validate" in a:
        text = put(text, fld("f_dev_deploy_validate"), _code(a["dev_deploy_validate"]))
        text = put(text, fld("f_dev_deploy_route"), a.get("dev_deploy_route", "—")
                   if a["dev_deploy_validate"] == "yes" else "—")
    # segédkód
    if "support_code" in a:
        title = sec("cv_support_code")
        rows = [f"| `{g}` | {_cell(ui('se_why_support'))} |" for g in a["support_code"]]
        text = replace_table_rows(text, "Glob", rows, within=section_span(text, title))
    # HTTPS
    if "https" in a:
        text = put(text, fld("f_https_everywhere"), a["https"])
    if "local_tls" in a:
        text = put(text, fld("f_local_tls"), a["local_tls"])
    # hibajelentés
    if "issue_target" in a:
        tgt = a["issue_target"]
        tgt = ui_status_local() if tgt in ("helyben", "local") else tgt
        text = put(text, fld("f_ai_target"), _code(tgt))
        if "issue_project_code" in a:
            text = put(text, fld("f_ai_project_code"), f"`{a['issue_project_code']}`")
        if "issue_customer_terms" in a:
            text = put(text, fld("f_ai_customer_terms"), a["issue_customer_terms"])
        if a.get("issue_command"):
            title = sec("cv_alespec_issue")
            s, e = section_span(text, title)
            if not _field_re(fld("f_ai_command")).search(text[s:e]):
                anchor = _field_re(fld("f_ai_customer_terms")).search(text, s, e)
                text = text[:anchor.end()] + f"\n**{fld('f_ai_command')}:** `{a['issue_command']}`" + text[anchor.end():]
            else:
                text = put(text, fld("f_ai_command"), f"`{a['issue_command']}`")
    # teszt keretrendszer
    if "test_framework" in a:
        text = put(text, L("backend_tests"), a["test_framework"])
    # teszt-riportolás
    if "report" in a:
        rep = a["report"]
        title = sec("cv_test_reporting")
        if rep == UNDECIDED:
            text = replace_section_body(text, title, UNDECIDED)
        elif not rep["required"]:
            text = put(text, fld("f_report_required"), f"{L('no')} — {rep['reason']}")
            text = replace_table_rows(text, _report_head(), [], within=section_span(text, title))
        else:
            rows = ["| " + " | ".join(_cell(c) if i != 3 else _code(c) for i, c in enumerate(r)) + " | — |"
                    for r in rep["rows"]]
            text = replace_table_rows(text, _report_head(), rows, within=section_span(text, title))
    # teszt-futtatás
    cats = _cats(a)
    if cats:
        text = put(text, L("test_categories"), ", ".join(cats))
        title = sec("cv_test_execution")
        rows, loc_rows, used = [], [], set()
        for i, cat in enumerate(cats):
            remote = a.get(f"run_env.{cat}") == "remote"
            env = f"remote — {a.get(f'run_target.{cat}', '—')}" if remote else L("local_env")
            kind = L("heavy") if remote else L("fast")
            probe = _code(a.get(f"run_probe.{cat}")) if remote else "—"
            cmd = a.get(f"run_command.{cat}")
            result, fmt = run_result(cat, a)
            wd = (a.get(f"run_workdir.{cat}") or "—").strip().strip("`/") or "—"
            rows.append(f"| {cat} | {kind} | {probe} | {_code(cmd)} | {_code(result)} | {fmt} | — | {env} | — | — | "
                        f"{_code(wd) if wd != '—' else '—'} |")
            glob = a.get(f"test_glob.{cat}") or "—"
            loc_rows.append(f"| {cat} | {_code(glob) if glob != '—' else '—'} | `{_prefix_for(cat, used)}` |")
        span = section_span(text, title)
        text = replace_table_rows(text, fld("f_category"), rows, within=span)
        s, e = section_span(text, title)
        loc = text.find("### " + L("file_locations"), s, e)
        text = replace_table_rows(text, fld("f_category"), loc_rows, within=(loc, e))
    return text


def _report_head():
    return "Teszt-kategória" if lang() == "hu" else "Test category"


def _arch_none():
    return st("arch_none")


def _keep_tail(text, label):
    m = _field_re(label).search(text)
    tail = m.group(0).split(":**", 1)[1].strip() if m else ""
    return tail.split(" — ", 1)[1] if " — " in tail else tail


def test_conventions_text(a):
    tc = a.get("test_conventions") or {}
    if tc.get("not_yet"):
        return f"**{L('status')}:** {L('not_yet')} — {tc['not_yet']}\n"
    if tc.get("file"):
        p = Path(tc["file"])
        return _read(p if p.is_absolute() else project_root() / p)
    return None


def upgrade_plan(root):
    """A `conventions-check.py upgrade` terve, soronként (a `frissítés` kérdésének kontextusa és táblája)."""
    r = subprocess.run([sys.executable, str(HERE / "conventions-check.py"), "upgrade", "--conventions",
                        "conventions.md"], cwd=str(root), capture_output=True, text=True)
    return [x.rstrip() for x in (r.stdout + r.stderr).splitlines() if x.strip()]


def render(root, state, dry_run=False):
    """A fájlok írása a válaszokból; → [(útvonal, mi történt)]. `dry_run`: semmi nem íródik."""
    a = state["answers"]
    if state.get("update"):
        if a.get("upgrade") != "yes" or dry_run:
            return [("conventions.md", "—")], "\n".join(upgrade_plan(root))
        r = subprocess.run([sys.executable, str(HERE / "conventions-check.py"), "upgrade", "--apply",
                            "--conventions", "conventions.md"], cwd=str(root), capture_output=True, text=True)
        if r.returncode != 0:
            raise Bad((r.stdout + r.stderr).strip())
        conv = root / "conventions.md"
        text = _read(conv)
        for qid, key in (("deploy_state", "f_deploy_state"), ("trial_state", "f_trial_deploy_status"),
                         ("https", "f_https_everywhere"), ("cycle_dev_test", "f_cycle_dev_test")):
            if qid in a:
                text = put(text, fld(key), a[qid] if qid in ("https", "cycle_dev_test") else _code(a[qid]))
        conv.write_text(text, encoding="utf-8")
        state["rendered"] = True
        save_state(root, state)
        return [("conventions.md", "upgrade --apply")] + [(x.strip(), "") for x in r.stdout.splitlines()
                                                           if x.strip()], ""
    conv = root / "conventions.md"
    base = _read(conv) if conv.is_file() and state.get("sections") else template_text(root)
    text = render_conventions(root, a, base)
    done = [("conventions.md", "write")]
    writes = {conv: text}
    tc = test_conventions_text(a)
    if tc is not None:
        writes[root / "specs" / "test-conventions.md"] = tc
        done.append(("specs/test-conventions.md", "write"))
    v = a.get("version")
    if v and v != UNDECIDED and not (root / "VERSION").is_file():
        writes[root / "VERSION"] = v + "\n"
        done.append(("VERSION", "write"))
    if a.get("gitignore_test_runs") == "yes":
        gi = root / ".gitignore"
        old = _read(gi)
        if "test-runs/" not in old.splitlines():
            writes[gi] = (old.rstrip("\n") + "\n" if old.strip() else "") + "test-runs/\n"
            done.append((".gitignore", "test-runs/"))
    if a.get("secret_exceptions"):
        p = root / ".alespec-env" / "secret-exceptions.txt"
        old = _read(p).splitlines()
        new = [x for x in a["secret_exceptions"] if x not in old]
        if new:
            writes[p] = "\n".join(old + new).strip("\n") + "\n"
            done.append((".alespec-env/secret-exceptions.txt", f"+{len(new)}"))
    repo = a.get("issue_repo")
    if repo and repo not in ("—", "-"):
        p = root / ".alespec-env" / "alespec-issue.env"
        lines = [x for x in _read(p).splitlines() if not x.startswith("ALESPEC_ISSUE_REPO=")]
        writes[p] = "\n".join(lines + [f"ALESPEC_ISSUE_REPO={repo}"]).strip("\n") + "\n"
        done.append((".alespec-env/alespec-issue.env", "ALESPEC_ISSUE_REPO"))
    plugin_calls = plugin_plan(root, a)
    done += [(f".alespec-plugins/ ← {c['label']}", "plugin setup") for c in plugin_calls]
    if dry_run:
        return done, text
    for path, content in writes.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    sync_instance_lines(root, a)
    for c in plugin_calls:
        r = subprocess.run([sys.executable, str(HERE / "alespec_cli.py"), "plugin", *c["argv"]], cwd=str(root),
                           env=dict(os.environ, ALESPEC_PROJECT=str(root)), capture_output=True, text=True)
        c["rc"] = r.returncode
        c["out"] = (r.stdout + r.stderr).strip().splitlines()[-1:] or [""]
    state["rendered"] = True
    state["plugin_results"] = [{"label": c["label"], "rc": c.get("rc")} for c in plugin_calls]
    save_state(root, state)
    return done, text


def sync_instance_lines(root, a):
    """The plugin instances' own lines into the written `conventions.md` (`plugin_conventions.sync`). A reference
    answer that differs from the instances' value is the user's decision now: it goes into the instances' files
    first (an answer of `—` keeps the instances' value)."""
    pcv = __import__("plugin_conventions")
    import plugin_loader as pl
    want, owners, _p = pcv.collect(root)
    for qid, key in CONV_REFS.items():
        kind = INSTANCE_KIND[key]
        given = pcv.clean(a.get(qid) or "")
        if kind in want and given and given != want[kind]:
            for name in owners[kind]:
                folder = pl.instances_dir(root) / name
                lines = pcv.read(folder)
                lines[kind] = given
                pcv.write(folder, lines)
    pcv.sync(root, prefer="instances")


def plugin_plan(root, a):
    """A beállítás plugin-lépései (a `./alespec plugin setup` motorjával): az első futáson a `sonar-local`
    példány, ha a kódja telepítve van és még nincs példánya; a gyors ellenőrzések `command` példányai."""
    import plugin_loader as pl
    calls = []
    plugins = pl.instances_dir(root)
    existing = [p.name for p in plugins.iterdir() if p.is_dir()] if plugins.is_dir() else []
    if not state_sections_global() and _FACTS.get("sonar_code") and not any(n.endswith("-sonar-local")
                                                                              for n in existing):
        calls.append({"label": "sonar-local", "argv": ["setup", "sonar-local", "--yes", "--no-check", "--no-model"]})
    for c in a.get("implement_checks") or []:
        if any(n.endswith("-" + c["name"]) for n in existing):
            continue
        calls.append({"label": c["name"], "argv": ["setup", "command", "--name", c["name"], "--set",
                                                   f"cmd={c['cmd']}", "--set", "@run=implement_check", "--yes",
                                                   "--no-check", "--no-model"]})
    return calls


_SECTIONS_GLOBAL = {"value": None}


def state_sections_global():
    return _SECTIONS_GLOBAL["value"]


# ── a minőségi ellenőrzés ──────────────────────────────────────────────────────

def run_check(root, state):
    """A gépi minőségi pontok → [(jel, szöveg, javító parancs vagy None)]."""
    out = []

    def script(name, *args):
        r = subprocess.run([sys.executable, str(HERE / name), *args], cwd=str(root), capture_output=True,
                           text=True, env=dict(os.environ, ALESPEC_PROJECT=str(root)))
        return r.returncode, (r.stdout + r.stderr).strip()

    pre = command_prefix()
    conv = root / "conventions.md"
    if not conv.is_file():
        return [("✗", ui("se_chk_no_conventions"), f"setup-engine.py render")]
    text = _read(conv)
    rc, msg = script("conventions-check.py", "values")
    out.append(("✓" if rc == 0 else "✗", ui("se_chk_values", out=_last(msg)),
                None if rc == 0 else f"{pre}as-project-setup update"))
    rc, msg = script("run-tests.py", "--deploy-state", "--allow-undecided", "--conventions", "conventions.md")
    out.append(("✓" if rc == 0 else "✗", ui("se_chk_deploy_state", out=_last(msg)),
                None if rc == 0 else f"{pre}as-project-setup deploy"))
    if state["answers"].get("test_categories"):
        rc, msg = script("run-tests.py", "--lint", "--table-source", "conventions", "--conventions", "conventions.md")
        out.append(("✓" if rc == 0 else "✗", ui("se_chk_lint", out=_last(msg)), None))
    rc, msg = script("plugin_loader.py", "list")
    out.append(("✓" if "✗" not in msg else "✗", ui("se_chk_plugins"), None if "✗" not in msg else
                f"./alespec plugin list"))
    rc, msg = script("main-ahead-check.py", "--skill", "as-add-cycles")
    out.append(("✓" if rc == 0 else "⚠", ui("se_chk_add_cycles", out=_last(msg)), None))
    out += probes(root, state["answers"])
    out += contradictions(root, state["answers"])
    return out


def probes(root, a):
    """A próbák (a beállítás nem bukik rajtuk — figyelmeztetés a javító paranccsal): a provider CLI-je be van-e
    jelentkezve, a példányok `plugin check`-je, a központi CI önellenőrzése."""
    out = []
    tool = {"github": "gh", "gitlab": "glab"}.get(a.get("provider"))
    if tool:
        if shutil.which(tool) is None:
            out.append(("⚠", ui("se_probe_no_tool", tool=tool), None))
        else:
            r = subprocess.run([tool, "auth", "status"], capture_output=True, text=True)
            out.append(("✓" if r.returncode == 0 else "⚠", ui("se_probe_access", tool=tool),
                        None if r.returncode == 0 else f"{tool} auth login"))
    import plugin_loader as pl
    if pl.instances_dir(root).is_dir() and any(pl.instances_dir(root).iterdir()):
        r = subprocess.run([sys.executable, str(HERE / "alespec_cli.py"), "plugin", "check", "--all"], cwd=str(root),
                           capture_output=True, text=True, env=dict(os.environ, ALESPEC_PROJECT=str(root)))
        out.append(("✓" if r.returncode == 0 else "⚠", ui("se_probe_plugins", out=_last(r.stdout + r.stderr)),
                    None if r.returncode == 0 else "./alespec plugin check"))
    out += version_sync_probe(root, a)
    sh = root / ".ci" / "ci-run-skill.sh"
    if sh.is_file() and shutil.which("bash"):
        r = subprocess.run(["bash", str(sh), "--selftest"], cwd=str(root), capture_output=True, text=True)
        out.append(("✓" if r.returncode == 0 else "⚠", ui("se_probe_ci", out=_last(r.stdout + r.stderr)), None))
    return out


def _last(msg):
    """A kimenet utolsó érdemi sora. A titok-betöltés jelzése (`.alespec-secrets/: <nevek>` — a betöltött nevek,
    a stderr-en) nem az: élő próbán a modell üres titkoknak olvasta."""
    lines = [x for x in msg.splitlines() if x.strip() and not re.match(r"^\.alespec-(secrets|env)/: ", x.strip())]
    return lines[-1][:200] if lines else ""


def contradictions(root, a):
    out = []
    sdd = _FACTS.get("sdd_mode")
    if sdd == "centralized" and a.get("pr_submission") == "no":
        out.append(("✗", ui("se_x_centralized_no_pr"), None))
    if sdd == "centralized" and a.get("provider") not in (None, "github", "gitlab"):
        out.append(("✗", ui("se_x_centralized_provider"), None))
    if sdd == "isolated" and (root / ".ci").is_dir():
        out.append(("⚠", ui("se_x_isolated_ci"), None))
    if a.get("deploy_state") == "ready" and not a.get("deploy_rollback"):
        out.append(("✗", ui("se_x_no_rollback"), None))
    return out


# ── a záró lépés ───────────────────────────────────────────────────────────────

UNDECIDED_FIELDS = (("report", "test-report"), ("pr_submission", "review-and-merge"),
                    ("skip_pr_validation", "review-and-merge"), ("deploy_state", "deploy"),
                    ("trial_state", "deploy"), ("dev_deploy_validate", "deploy"), ("https", "https"),
                    ("issue_target", "issue-report"), ("version", "versioning"), ("version_sync", "versioning"))


def version_sync_probe(root, a):
    """A verzió-szinkron próbája (a régi 11. pont): soronként egyszer, a mostani `VERSION`-nel, a sor
    munkakönyvtárából — sikeresen kell futnia, és a natív verzió-fájl nem változhat (különben a kezdőérték nem
    egyezik). A `planned` sor kimarad (az első ciklus építi). A hiányzó eszköz (`exit 127`) csak figyelmeztetés."""
    from doc_parsers import planned_command
    vs = a.get("version_sync")
    version = _read(root / "VERSION").strip()
    if not isinstance(vs, list) or not version:
        return []
    out = []
    for r in vs:
        if planned_command(r["cmd"]) is not None or r["cmd"] in ("—", "-"):
            continue
        before = _git(root, "status", "--porcelain") if _FACTS.get("git") else None
        cwd = root / r["wd"] if r["wd"] else root
        proc = subprocess.run(r["cmd"].replace("{version}", version), shell=True, cwd=str(cwd), capture_output=True,
                              text=True, env=dict(os.environ, AS_VERSION=version), timeout=900)
        after = _git(root, "status", "--porcelain") if _FACTS.get("git") else None
        where = r["wd"] or "."
        if proc.returncode == 127:
            out.append(("⚠", ui("se_probe_vs_tool", wd=where, out=_last(proc.stdout + proc.stderr)), None))
        elif proc.returncode != 0:
            out.append(("✗", ui("se_probe_vs_fail", wd=where, out=_last(proc.stdout + proc.stderr)),
                        f"{command_prefix()}as-project-setup versioning"))
        elif before is not None and after != before:
            out.append(("✗", ui("se_probe_vs_changed", wd=where, version=version), None))
        else:
            out.append(("✓", ui("se_probe_vs_ok", wd=where), None))
    return out


def planned_rows(a):
    """A `planned` (az első ciklus építi) sorok: [(mi, a tervezett parancs)] — a záró üzenet sorolja fel."""
    from doc_parsers import planned_command
    out = []
    for cat in _cats(a):
        p = planned_command(a.get(f"run_command.{cat}") or "")
        if p is not None:
            out.append((cat, p))
    vs = a.get("version_sync")
    for r in vs if isinstance(vs, list) else []:
        p = planned_command(r["cmd"])
        if p is not None:
            out.append((f"{fld('f_version_sync_command')} ({r['wd'] or '.'})", p))
    return out


def open_rows(a):
    pre = command_prefix()
    rows = [(qid, f"{pre}as-project-setup {word}") for qid, word in UNDECIDED_FIELDS if a.get(qid) == UNDECIDED]
    for qid in ("deploy_state", "trial_state"):
        if a.get(qid) in ("needed", "planned"):
            rows.append((qid, f"{pre}as-project-setup deploy"))
    return rows


def finish(root, state, commit=True):
    a = state["answers"]
    files = ["conventions.md"] + [p for p in ("VERSION", ".gitignore", "specs/test-conventions.md", ".alespec-hooks",
                                              ".alespec-plugins", ".alespec-env/secret-exceptions.txt",
                                              ".alespec-env/alespec-issue.env", "specs/project-setup")
                                  if (root / p).exists()]
    committed = None
    # frissítéskor és egy szakasz újraállításakor a `vcs` nem kérdés (nincs a válaszok között): a tároló dönt
    in_git = _git(root, "rev-parse", "--is-inside-work-tree") == "true"
    if commit and a.get("vcs", "git" if in_git else "none") == "git" and in_git:
        # az ág: a beállítás soha nem a fő ágon commitol (BD12) — a `setup-branch.py` dönt, idempotensen
        r = subprocess.run([sys.executable, str(HERE / "setup-branch.py")], cwd=str(root), capture_output=True,
                           text=True)
        if r.returncode != 0:
            raise Bad((r.stdout + r.stderr).strip())
        tb = HERE / "training_banner.py"
        if tb.is_file():
            subprocess.run([sys.executable, str(tb), "conventions.md", "specs/test-conventions.md"], cwd=str(root),
                           capture_output=True)
        subprocess.run(["git", "-C", str(root), "add", "--", *files], capture_output=True)
        msg = "chore: project setup — update" if state.get("update") else \
            "cycle-01: 00-project-setup" if not state.get("sections") else \
            f"chore: project setup — {', '.join(state['sections'])}"
        r = subprocess.run(["git", "-C", str(root), "commit", "-q", "-m", msg], capture_output=True, text=True)
        committed = _git(root, "rev-parse", "--short", "HEAD") if r.returncode == 0 else None
    for name in (STATE_NAME, PROPOSALS_NAME, PENDING_NAME):
        try:
            req(root, name).unlink()
        except OSError:
            pass
    return committed, open_rows(a)


def write_pending(root, state, table_rows):
    """A jóváhagyásra váró javaslat a lemezen (a fázisok belépője jelzi)."""
    conv = root / "conventions.md"
    sha = hashlib.sha256(conv.read_bytes()).hexdigest() if conv.is_file() else "—"
    version = subprocess.run([sys.executable, str(HERE / "alespec-version.py")], cwd=str(root), capture_output=True,
                             text=True).stdout.strip() or "—"
    date = datetime.date.today().isoformat()
    mode = ui("se_mode_update") if state.get("update") else (
        ui("se_mode_section", sections=", ".join(state["sections"])) if state.get("sections") else ui("se_mode_table"))
    head = ui("se_pending_head", date=date, mode=mode, version=version, sha=sha)
    body = "\n".join(table_rows)
    p = req(root, PENDING_NAME)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(head + "\n\n" + body + "\n\n" + ui("se_not_applied") + "\n", encoding="utf-8")
    return p


def shown(value):
    """A tárolt válasz a válasz-alakjában (a tábla és a mentés üzenete — nem nyers JSON): a riport-sorok
    `a | b | c | d | e; …`, a verzió-szinkron `<mappa>: <parancs>; …`, a deploy-feltételek `<glob> — <ok>; …`,
    a gyors ellenőrzések `<név>=<parancs>, …`, egy üres lista `none`."""
    if isinstance(value, str):
        return value
    if isinstance(value, dict) and "required" in value:
        if not value["required"]:
            return f"no — {value.get('reason') or '—'}"
        return "; ".join(" | ".join(r) for r in value.get("rows") or [])
    if isinstance(value, list):
        if not value:
            return "none"
        parts = []
        for x in value:
            if isinstance(x, dict) and "name" in x and "cmd" in x:
                parts.append(f"{x['name']}={x['cmd']}")
            elif isinstance(x, dict) and "cmd" in x:
                parts.append(f"{x['wd']}: {x['cmd']}" if x.get("wd") else x["cmd"])
            elif isinstance(x, dict) and "glob" in x:
                parts.append(f"{x['glob']} — {x['why']}")
            else:
                parts.append(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False))
        return "; ".join(parts)
    return json.dumps(value, ensure_ascii=False)


def table_rows(state):
    facts, a = _FACTS, state["answers"]
    if state.get("update"):
        rows = [ui("se_table_head"), "|---|---|---|---|"] + [
            f"| — | {_cell(x.lstrip(' -'))} | {_cell(ui('se_upgrade_apply'))} | {_cell(ui('se_reason_upgrade'))} |"
            for x in upgrade_plan(project_root())[1:]]
        for q in all_questions(a):
            if q["id"] in UPDATE_ROWS and applicable(q, a):
                value, why = (a[q["id"]], ui("se_reason_answered")) if q["id"] in a else \
                    recommend(q, facts, a, {})
                rows.append(f"| {q['table']} | {ui('se_q_' + q['id'])} | {_cell(shown(value))} | {_cell(why)} |")
        return rows
    proposals, _w = load_proposals(project_root())
    rows = [ui("se_table_head"), "|---|---|---|---|"]
    for q in all_questions(a):
        if not q["table"] or not in_scope(q, state) or not applicable(q, a):
            continue
        if q["id"] in a:
            value, why = a[q["id"]], ui("se_reason_answered")
        else:
            value, why = recommend(q, facts, a, proposals)
        rows.append(f"| {q['table']} | {ui('se_q_' + q['id'].split('.', 1)[0], category='')} | "
                    f"{_cell(shown(value))} | {_cell(why)} |")
    return rows


# ── a parancsok ────────────────────────────────────────────────────────────────

def main(argv=None):
    p = argparse.ArgumentParser(prog="setup-engine.py", description=ui("se_desc"))
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("next")
    n.add_argument("--section", action="append", default=[])
    n.add_argument("--update", action="store_true")
    n.add_argument("--json", action="store_true")
    n.add_argument("--round", type=int, nargs="?", const=5, default=0, metavar="N")
    an = sub.add_parser("answer")
    an.add_argument("id", nargs="?", help=ui("se_h_id"))
    an.add_argument("value", nargs="?")
    an.add_argument("--answers", help=ui("se_h_answers"))
    an.add_argument("--json", action="store_true")
    t = sub.add_parser("table")
    t.add_argument("--json", action="store_true")
    r = sub.add_parser("render")
    r.add_argument("--dry-run", action="store_true")
    c = sub.add_parser("check")
    c.add_argument("--json", action="store_true")
    fi = sub.add_parser("finish")
    fi.add_argument("--no-commit", action="store_true")
    sub.add_parser("status")
    sub.add_parser("reset")
    args = p.parse_args(argv)
    root = project_root()
    _FACTS.clear()
    _FACTS.update(detect(root))
    state = load_state(root)
    _SECTIONS_GLOBAL["value"] = state.get("sections")
    _FACTS["update"] = bool(state.get("update"))
    try:
        return COMMANDS[args.cmd](root, state, args)
    except Bad as e:
        print(ui("se_error", err=e), file=sys.stderr)
        return 2


def cmd_next(root, state, args):
    words = [w.lower() for w in args.section]
    unknown = [w for w in words if w not in SECTION_WORDS]
    if unknown:
        known = sorted({w for w in SECTION_WORDS if w.isascii()})
        raise Bad(ui("se_unknown_section", word=", ".join(unknown), known=", ".join(known)))
    if words and state.get("sections") != words:
        state["sections"] = words
        _SECTIONS_GLOBAL["value"] = words
    if args.update:
        state["update"] = True
    if state.get("update"):
        _FACTS["update"] = True
    q, remaining = next_question(root, state)
    save_state(root, state)
    if q is None:
        data = {"done": True, "next": "table" if not state.get("rendered") else "check"}
        print(json.dumps(data, ensure_ascii=False) if args.json else ui("se_all_answered"))
        return 0
    proposals, warns = load_proposals(root)
    if args.round and args.round > 1:
        return print_round(root, state, args, proposals, warns)
    view = question_view(q, _FACTS, state["answers"], proposals, remaining, training(state))
    if q["id"] == "upgrade":
        view["context"] += "\n" + "\n".join(upgrade_plan(root))
    if args.json:
        print(json.dumps(view, ensure_ascii=False, indent=2))
    else:
        for w in warns:
            print("⚠ " + w)
        print(f"[{view['id']}] {view['question']}")
        print(f"  {view['context']}")
        if view["options"]:
            print("  " + ui("se_options", options=" · ".join(view["options"])))
        if view["recommendation"] is not None:
            print("  " + ui("se_recommend", value=view["recommendation"], why=view["reason"]))
        print("  " + ui("se_answer_how", id=view["id"], remaining=remaining))
    return 0


def next_round(root, state, proposals, size):
    """Egy kérdés-kör (`next --round N`): a soron következő legfeljebb N kérdés. A következőt úgy számolja, mintha az
    előző az ajánlásával lenne megválaszolva (egy másolaton — az állapot nem változik); ajánlás nélküli kérdésnél a
    kör véget ér. A modell a válaszokat sorban adja vissza (`answer`); ha egy válasz eltér az ajánlástól, a következő
    `next` a valódi válaszokból számol újra."""
    sim = json.loads(json.dumps(state))
    views = []
    while len(views) < size:
        q, remaining = next_question(root, sim)
        if q is None:
            break
        view = question_view(q, _FACTS, sim["answers"], proposals, remaining, training(sim))
        if q["id"] == "upgrade":
            view["context"] += "\n" + "\n".join(upgrade_plan(root))
        views.append(view)
        if view["recommendation"] is None:
            break
        try:                                  # a tárolt alak, mint az `answer` után (a lista lista, nem szöveg)
            sim["answers"][q["id"]] = q["check"](view["recommendation"], sim["answers"])
        except Bad:
            break
    return views


def print_round(root, state, args, proposals, warns):
    views = next_round(root, state, proposals, args.round)
    _q, remaining = next_question(root, json.loads(json.dumps(state)))
    if args.json:
        print(json.dumps({"round": views, "remaining": remaining}, ensure_ascii=False, indent=2))
        return 0
    for w in warns:
        print("⚠ " + w)
    for view in views:
        print(f"[{view['id']}] {view['question']}")
        print(f"  {view['context']}")
        if view["options"]:
            print("  " + ui("se_options", options=" · ".join(view["options"])))
        if view["recommendation"] is not None:
            print("  " + ui("se_recommend", value=view["recommendation"], why=view["reason"]))
    print(ui("se_round_how", count=len(views), remaining=remaining))
    return 0


def cmd_answer(root, state, args):
    if args.answers:
        return answer_file(root, state, args)
    if not args.id or args.value is None:
        raise Bad(ui("se_answer_usage"))
    if args.id == "table":
        return accept_table(root, state, args.value)
    return answer_one(root, state, args.id, args.value, args.json)


def accept_table(root, state, value):
    """`answer table ok`: a javasolt értékes tábla egy jóváhagyással — minden még nyitott T-sor az ajánlásával."""
    if value.strip().lower() not in ("ok", "elfogadom", "accept"):
        raise Bad(ui("se_answer_usage"))
    n = 0
    while True:
        q, _rem = next_question(root, state)
        if q is None or not q["table"]:
            break
        answer_one(root, state, q["id"], "ok", False, quiet=True)
        n += 1
    print(ui("se_table_accepted", n=n))
    return 0


def answer_file(root, state, args):
    """A válaszlap: a következő kérdésekre sorban, amíg a lapon van válasz; az első hiányzónál megáll
    (a kérdést kiírja, `exit 1`). Egy már megválaszolt kérdést nem ír felül (a folytatás így nem kérdez újra)."""
    try:
        sheet = json.loads(Path(args.answers).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise Bad(str(e))
    if not isinstance(sheet, dict):
        raise Bad(ui("se_bad_list"))
    n = 0
    while True:
        q, remaining = next_question(root, state)
        if q is None:
            print(ui("se_sheet_done", n=n))
            return 0
        if q["id"] not in sheet:
            print(ui("se_sheet_stopped", n=n, id=q["id"]))
            return 1
        answer_one(root, state, q["id"], str(sheet[q["id"]]) if not isinstance(sheet[q["id"]], str)
                   else sheet[q["id"]], False, quiet=True)
        n += 1


def keep_planned(root, q, a, raw):
    """Ha az ajánlás `planned — <parancs>` (a build még nincs), és a válasz maga a parancs (a `planned — ` előtag
    nélkül — élő próbán a modell így adta vissza az elfogadott ajánlást), a válasz a tervezett alak marad: a
    parancs nem futhat, amíg az első ciklus meg nem építi a buildet."""
    if q["id"].split(".", 1)[0] not in ("run_command", "version_sync"):
        return raw
    from doc_parsers import planned_command
    proposals, _w = load_proposals(root)
    rec, _why = recommend(q, _FACTS, a, proposals)
    plan = planned_command(rec) if isinstance(rec, str) else None
    cmd = raw.strip().strip("`")
    if plan and cmd == plan:
        return rec
    # üres repóban (nincs build-fájl) a build-eszköz parancsa nem futhat: tervezett sor (élő próba: az
    # `integration` kategória `mvn -q verify` válasza — ajánlás nélkül — valódi parancsként állt volna)
    if not _FACTS.get("modules") and planned_command(cmd) is None and cmd.split(" ", 1)[0] in BUILD_TOOLS:
        return f"planned — {cmd}"
    return raw


def answer_one(root, state, qid, raw, as_json, quiet=False):
    a = state["answers"]
    q = next((x for x in all_questions(a) if x["id"] == qid), None)
    if q is None:
        raise Bad(ui("se_unknown_question", id=qid))
    if raw.strip().lower() in ("ok", "elfogadom", "accept"):
        proposals, _w = load_proposals(root)
        raw, _why = recommend(q, _FACTS, a, proposals)
        if raw is None:
            raise Bad(ui("se_no_recommendation", id=qid))
    if _is_undecided(raw) and not q["table"]:
        raise Bad(ui("se_no_undecided", id=qid))
    raw = keep_planned(root, q, a, raw)
    value = q["check"](raw, a)
    a[q["id"]] = value
    # a változó válasz után a tőle függő, már nem alkalmazható válaszok kiesnek
    for other in list(a):
        oq = next((x for x in all_questions(a) if x["id"] == other), None)
        if oq is None and other.split(".", 1)[0] in ("run_command", "run_env", "run_target", "run_probe",
                                                      "test_glob"):
            del a[other]
        elif oq is not None and not applicable(oq, a):
            del a[other]
    save_state(root, state)
    if quiet:
        return 0
    if as_json:
        print(json.dumps({"id": q["id"], "value": value}, ensure_ascii=False))
    else:
        print(ui("se_saved", id=q["id"], value=shown(value)))
    return 0


def cmd_table(root, state, args):
    rows = table_rows(state)
    path = write_pending(root, state, rows)
    if args.json:
        print(json.dumps({"rows": rows[2:], "pending": path.relative_to(root).as_posix()}, ensure_ascii=False))
    else:
        print("\n".join(rows))
        print()
        print(ui("se_table_how"))
        print(ui("se_not_applied"))
    return 0


def cmd_render(root, state, args):
    q, remaining = next_question(root, state)
    if q is not None:
        raise Bad(ui("se_not_complete", id=q["id"], remaining=remaining))
    done, text = render(root, state, dry_run=args.dry_run)
    if args.dry_run:
        print(text)
        return 0
    for path, what in done:
        print(f"  ✓ {path} ({what})")
    for c in state.get("plugin_results") or []:
        print(("  ✓ " if c["rc"] in (0, 1) else "  ✗ ") + ui("se_plugin_made", label=c["label"], rc=c["rc"]))
    print(ui("se_rendered", entry="setup-engine.py check"))
    return 0


def cmd_check(root, state, args):
    res = run_check(root, state)
    bad = [x for x in res if x[0] == "✗"]
    if args.json:
        print(json.dumps([{"mark": m, "text": t, "fix": f} for m, t, f in res], ensure_ascii=False, indent=2))
    else:
        for m, t, f in res:
            print(f"  {m} {t}")
            if f:
                print("      → " + f)
        print(ui("se_check_bad", n=len(bad)) if bad else ui("se_check_ok"))
    return 1 if bad else 0


def cmd_finish(root, state, args):
    res = run_check(root, state)
    if [x for x in res if x[0] == "✗"]:
        print(ui("se_finish_blocked"), file=sys.stderr)
        return 1
    committed, rows = finish(root, state, commit=not args.no_commit)
    print(ui("se_committed", sha=committed) if committed else ui("se_not_committed"))
    for qid, cmd in rows:
        print("  · " + ui("se_open_row", field=ui("se_q_" + qid, category=""), cmd=cmd))
        if qid == "report":
            print("    " + ui("se_open_report_blocks", cmd=f"{command_prefix()}as-write-code-plan"))
    for what, cmd in planned_rows(state["answers"]):
        print("  · " + ui("se_planned_row", what=what, cmd=cmd or "—"))
    pc = HERE / "phase-close.py"
    if pc.is_file():
        r = subprocess.run([sys.executable, str(pc), "--phase", "00"], cwd=str(root), capture_output=True, text=True)
        if r.stdout.strip():
            print(r.stdout.rstrip())
    return 0


def cmd_status(root, state, args):
    q, remaining = next_question(root, state)
    print(ui("se_status", answered=len(state["answers"]), remaining=remaining,
             sections=", ".join(state.get("sections") or []) or "—", rendered=bool(state.get("rendered"))))
    return 0


def cmd_reset(root, state, args):
    for name in (STATE_NAME, PROPOSALS_NAME, PENDING_NAME):
        try:
            req(root, name).unlink()
        except OSError:
            pass
    print(ui("se_reset"))
    return 0


COMMANDS = {"next": cmd_next, "answer": cmd_answer, "table": cmd_table, "render": cmd_render, "check": cmd_check,
            "finish": cmd_finish, "status": cmd_status, "reset": cmd_reset}


if __name__ == "__main__":
    sys.exit(main())
