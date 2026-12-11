"""T0/scripts — the two factory Sonar plugins (`sonar-local`, `sonar-remote`), without a token.

The plugins run through the point runner (`plugin-run.py`), in a throwaway git project (on `main`
`version.txt` is "base", on the cycle's branch "head"), their code copied into a temporary plugin folder
(`AS_PLUGIN_CODE_DIR`). The props are standalone scripts in the work folder:

  · fake Sonar (`stub.py`) — the part of the Web API the plugins call (`system/status`,
    `ce/component`, `qualitygates/project_status`, `issues/search`, `components/show`,
    `users/current`, `permissions/add_group`, `projects/delete`); its behaviour comes from `conf.json`
    (re-read per request), its projects and the anonymous permission are kept in `state.json` (the
    "persistent volume"), the requests are logged in `requests.jsonl`;
  · fake scanner (`scanner.py`) — writes its `-D` switches, its work folder and `version.txt` into
    `scans.jsonl`, and "creates" the project on the fake Sonar;
  · fake `podman` — the containers' state in a JSON file; `run` / `start` starts a fake Sonar on the
    requested `127.0.0.1:<port>`, `stop` stops it.
"""

import hashlib
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

from .config import ROOT
from .t0scripts import CI_ENV_KEYS, GIT_ENV, SCRIPTS, done, expect, git
from .t0plugins import _instance, _result

PLUGINS = ROOT / "prompts" / "plugins"
ROUND = "specs/cycle-01-x/test-report/validate/round-{:02d}"
LOCAL = "01-sonar-local"
REMOTE = "02-sonar-remote"
TOKEN_NAME = "SONAR_REMOTE_02_TOKEN"
TOKEN = "t0-secret-token-value"

STUB_PY = r'''
import base64, json, os, sys, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
conf_dir = Path(sys.argv[1]); port = int(sys.argv[2])
lock = threading.Lock()

def conf():
    try:
        return json.loads((conf_dir / "conf.json").read_text())
    except (OSError, ValueError):
        return {}

def state(update=None):
    p = conf_dir / "state.json"
    with lock:
        try:
            st = json.loads(p.read_text())
        except (OSError, ValueError):
            st = {"projects": [], "anon": [], "deleted": []}
        if update:
            update(st)
            p.write_text(json.dumps(st))
        return st

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def answer(self, code, body=None):
        data = json.dumps(body if body is not None else {}).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def handle_any(self, method):
        c = conf()
        auth = self.headers.get("Authorization") or ""
        user = base64.b64decode(auth[6:]).decode() if auth.startswith("Basic ") else None
        length = int(self.headers.get("Content-Length") or 0)
        form = urllib.parse.parse_qs(self.rfile.read(length).decode()) if length else {}
        with lock:
            with open(conf_dir / "requests.jsonl", "a") as fh:
                fh.write(json.dumps({"m": method, "path": self.path, "user": user,
                                     "form": {k: v[0] for k, v in form.items()}}) + "\n")
        prefix = c.get("prefix") or ""
        if prefix and not self.path.startswith(prefix + "/"):
            return self.answer(404)
        u = urllib.parse.urlparse(self.path[len(prefix):])
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        path = u.path
        if path == "/api/system/status":
            return self.answer(200, {"status": "UP"})
        if path == "/t0/register":
            return self.answer(200, state(lambda st: st["projects"].append(q["key"])))
        admin = user == "admin:admin"
        if c.get("token") and not admin and user != c["token"] + ":":
            return self.answer(401)
        # `analysis_token`: a SonarQube analysis token — it may analyse and read the quality gate, the
        # issues and its own task (`/api/ce/task`), but `/api/components/show` and `/api/ce/component` → 403
        if c.get("analysis_token") and path in ("/api/components/show", "/api/ce/component"):
            return self.answer(403)
        if path == "/api/ce/task":
            return self.answer(200, {"task": {"id": q.get("id"), "status": "SUCCESS"}})
        if path == "/api/ce/component":
            return self.answer(200, {"queue": []})
        if path == "/api/navigation/global":
            return self.answer(200, {"edition": c["edition"]} if c.get("edition") else {})
        if path == "/api/qualitygates/project_status":
            if c.get("gate_status", 200) != 200:
                return self.answer(c["gate_status"])
            if q.get("projectKey") not in state()["projects"]:
                return self.answer(404)
            return self.answer(200, {"projectStatus": {"status": c.get("gate", "OK"),
                                                       "conditions": c.get("conditions", []),
                                                       "ignoredConditions": c.get("ignored", False)}})
        if path == "/api/issues/search":
            issues = c.get("issues", [])
            return self.answer(200, {"issues": issues, "total": len(issues)})
        if path == "/api/components/show":
            return self.answer(200 if q.get("component") in state()["projects"] else 404, {"component": {}})
        if path == "/api/users/current":
            return self.answer(200, {"permissions": {"global": state()["anon"]}})
        if path == "/api/permissions/add_group" and method == "POST":
            if not admin:
                return self.answer(401)
            return self.answer(204, state(lambda st: st["anon"].append(form["permission"][0])))
        if path == "/api/projects/delete" and method == "POST":
            if not admin:
                return self.answer(401)
            key = form["project"][0]
            if key not in state()["projects"]:
                return self.answer(404)
            def drop(st):
                st["projects"] = [p for p in st["projects"] if p != key]
                st["deleted"].append(key)
            state(drop)
            return self.answer(204)
        return self.answer(404)

    def do_GET(self):
        self.handle_any("GET")

    def do_POST(self):
        self.handle_any("POST")

srv = ThreadingHTTPServer(("127.0.0.1", port), H)
(conf_dir / f"port-{os.getpid()}").write_text(str(srv.server_address[1]))
srv.serve_forever()
'''

SCANNER_PY = r'''
import json, os, sys, urllib.parse, urllib.request
from pathlib import Path
log = Path(sys.argv[1])
props = dict(a[2:].split("=", 1) for a in sys.argv[2:] if a.startswith("-D") and "=" in a)
version = Path("version.txt").read_text().strip() if Path("version.txt").is_file() else None
with open(log / "scans.jsonl", "a") as fh:
    fh.write(json.dumps({"props": props, "cwd": os.getcwd(), "version": version,
                         "token": os.environ.get("SONAR_TOKEN")}) + "\n")
rc = int((log / "scanner-rc").read_text()) if (log / "scanner-rc").is_file() else 0
if rc:
    print("ERROR: the scanner failed on purpose")
    sys.exit(rc)
key = urllib.parse.quote(props["sonar.projectKey"])
urllib.request.urlopen(props["sonar.host.url"].rstrip("/") + "/t0/register?key=" + key, timeout=10).read()
if (log / "no-coverage").is_file():
    print("INFO  No report imported, no coverage information will be imported by JaCoCo XML Report Importer")
print("ANALYSIS SUCCESSFUL")
print("INFO  More about the report processing at " + props["sonar.host.url"].rstrip("/") + "/api/ce/task?id=T0-TASK-1")
'''

RUNTIME_PY = r'''
import json, subprocess, sys, os, signal
from pathlib import Path
base = Path(__BASE__)
stub, conf_dir = __STUB__, __CONF__
st_path = base / "runtime.json"
st = json.loads(st_path.read_text()) if st_path.is_file() else {"containers": {}}
args = sys.argv[1:]
with open(base / "runtime-calls.log", "a") as fh:
    fh.write(" ".join(args) + "\n")

def spawn(port):
    p = subprocess.Popen([sys.executable, stub, conf_dir, str(port)], stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return p.pid

def save():
    st_path.write_text(json.dumps(st, indent=1))

cs = st["containers"]
if args[:2] == ["container", "inspect"]:
    c = cs.get(args[2])
    if not c:
        print("Error: no such container " + args[2], file=sys.stderr)
        sys.exit(125)
    print(json.dumps([{"Config": {"Labels": c["labels"]}, "State": {"Running": c["running"]}}]))
elif args[:1] == ["run"]:
    name = args[args.index("--name") + 1]
    labels = dict(args[i + 1].split("=", 1) for i, a in enumerate(args) if a == "--label")
    port = int(args[args.index("-p") + 1].split(":")[1])
    cs[name] = {"labels": labels, "running": True, "port": port, "pid": spawn(port), "args": args}
    save()
    print("0123456789ab")
elif args[:1] == ["start"]:
    c = cs[args[1]]
    c.update(running=True, pid=spawn(c["port"]))
    save()
elif args[:1] == ["stop"]:
    c = cs[args[1]]
    if c.get("pid"):
        try:
            os.kill(c["pid"], signal.SIGTERM)
        except OSError:
            pass
    c.update(running=False, pid=None)
    save()
'''


# ── the props ───────────────────────────────────────────────────────────────────

def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class _Kit:
    """One case's props: the work folder's scripts, the fake Sonar(s) and the cleanup."""

    def __init__(self, ctx):
        self.ctx = ctx
        self.dir = ctx.workdir / "kit"
        self.conf = self.dir / "sonar"
        self.conf.mkdir(parents=True, exist_ok=True)
        self.stub = self.dir / "stub.py"
        self.stub.write_text(STUB_PY, encoding="utf-8")
        self.scanner = self.dir / "scanner.py"
        self.scanner.write_text(SCANNER_PY, encoding="utf-8")
        self.procs = []
        self.set_conf()

    def set_conf(self, **conf):
        (self.conf / "conf.json").write_text(json.dumps(conf), encoding="utf-8")

    def set_state(self, **st):
        base = {"projects": [], "anon": [], "deleted": []}
        base.update(st)
        (self.conf / "state.json").write_text(json.dumps(base), encoding="utf-8")

    def state(self):
        try:
            return json.loads((self.conf / "state.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {"projects": [], "anon": [], "deleted": []}

    def start_stub(self):
        """A fake Sonar started by the test (the `sonar-remote` cases): its port."""
        proc = subprocess.Popen([sys.executable, str(self.stub), str(self.conf), "0"], stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        self.procs.append(proc.pid)
        f = self.conf / f"port-{proc.pid}"
        for _ in range(100):
            if f.is_file() and f.read_text().strip():
                return int(f.read_text())
            time.sleep(0.05)
        raise RuntimeError("the fake Sonar did not start")

    def fake_runtime(self, name="podman"):
        """A fake `podman` in its own bin folder: (the front of PATH)."""
        b = self.dir / "bin"
        b.mkdir(exist_ok=True)
        code = RUNTIME_PY.replace("__BASE__", repr(str(self.dir))).replace("__STUB__", repr(str(self.stub))) \
            .replace("__CONF__", repr(str(self.conf)))
        f = b / name
        f.write_text(f"#!{sys.executable}\n" + code, encoding="utf-8")
        f.chmod(0o755)
        return str(b)

    def runtime_state(self):
        p = self.dir / "runtime.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {"containers": {}}

    def seed_runtime(self, containers):
        (self.dir / "runtime.json").write_text(json.dumps({"containers": containers}), encoding="utf-8")

    def calls(self):
        p = self.dir / "runtime-calls.log"
        return p.read_text(encoding="utf-8").splitlines() if p.is_file() else []

    def scans(self):
        p = self.dir / "scans.jsonl"
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.is_file() else []

    def requests(self):
        p = self.conf / "requests.jsonl"
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.is_file() else []

    def scanner_cmd(self):
        return (f'"{sys.executable}" "{self.scanner}" "{self.dir}" -Dsonar.projectKey={{sonar_key}} '
                f'-Dsonar.host.url={{sonar_url}} -Dt0.scandir={{scan_dir}}')

    def close(self):
        pids = list(self.procs) + [c.get("pid") for c in self.runtime_state()["containers"].values()]
        for pid in pids:
            if pid:
                try:
                    os.kill(pid, signal.SIGKILL)
                except OSError:
                    pass


def _project(ctx, name, cycle_dir="cycle-01-x"):
    """A trial project: (root, code folder). `main`'s `version.txt` is "base", the cycle branch's "head"."""
    root = ctx.workdir / name
    root.mkdir(parents=True, exist_ok=True)
    (root / "conventions.md").write_text("# Projekt konvenciók\n\n- **Fő branch:** `main`\n", encoding="utf-8")
    (root / ".gitignore").write_text("specs/*/test-report/\n.alespec-secrets/\n", encoding="utf-8")
    git(root, "init", "-q", "-b", "main")
    (root / "version.txt").write_text("base\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "base")
    git(root, "switch", "-q", "-c", f"feature/{cycle_dir}")
    (root / "version.txt").write_text("head\n", encoding="utf-8")
    git(root, "commit", "-q", "-am", "head")
    codes = ctx.workdir / f"{name}-codes"
    for code in ("sonar-local", "sonar-remote"):
        shutil.copytree(PLUGINS / code, codes / code)
    return root, codes


def _plugin_run(ctx, root, codes, *args, env=None, path=None):
    full = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS + ("SONAR_TOKEN", "SONAR_HOST_URL", "SONAR_PROJECT_KEY", "SONAR_ORGANIZATION",
                            "AS_PR_ID", "AS_HEAD_REF", "AS_BASE_REF", TOKEN_NAME):
        full.pop(k, None)
    full["AS_PLUGIN_CODE_DIR"] = str(codes)
    if path:
        full["PATH"] = path
    full.update(env or {})
    return ctx.run([sys.executable, str(SCRIPTS / "plugin-run.py"), *args], cwd=root, env=full,
                   stdin_devnull=True, timeout=120)


def _scan(ctx, root, codes, n, env=None, path=None, cycle_dir="cycle-01-x"):
    rd = f"specs/{cycle_dir}/test-report/validate/round-{n:02d}"
    (root / rd).mkdir(parents=True, exist_ok=True)
    return _plugin_run(ctx, root, codes, "--point", "validate_scan", "--round-dir", rd, env=env, path=path), rd


def _teardown(ctx, root, codes, n, env=None, path=None):
    rd = ROUND.format(n)
    (root / rd).mkdir(parents=True, exist_ok=True)
    return _plugin_run(ctx, root, codes, "--point", "after_validate", "--round-dir", rd, env=env, path=path), rd


def _res(root, rd, inst, point="validate_scan", sub=""):
    p = root / rd / "plugins" / point / inst / sub / "result.json"
    return _result(root, p.relative_to(root).as_posix()) if p.is_file() else {}


def _only_git_path(ctx):
    """A PATH holding only `git` (no `podman` / `docker`)."""
    b = ctx.workdir / "only-git"
    b.mkdir(exist_ok=True)
    real = shutil.which("git")
    if real and not (b / "git").exists():
        (b / "git").symlink_to(real)
    return str(b)


def _local_instance(root, kit, **settings):
    s = {"project_key": "acme", "scanner_command": kit.scanner_cmd(), "startup_timeout": 30, "analysis_wait": 5}
    s.update(settings)
    _instance(root, LOCAL, "sonar-local", run=[("validate_scan", 10)], teardown=[("after_validate", 10)], settings=s)


def _remote_instance(root, kit, server_port, **settings):
    s = {"scheme": "http", "host": "127.0.0.1", "port": str(server_port), "path_prefix": "", "project_key": "acme",
         "organization": "", "token_env": TOKEN_NAME, "scanner_command": kit.scanner_cmd(), "analysis_wait": 5}
    s.update(settings)
    _instance(root, REMOTE, "sonar-remote", run=[("validate_scan", 10)], settings=s)


def _secret(root, value=TOKEN):
    d = root / ".alespec-secrets"
    d.mkdir(exist_ok=True)
    (d / "sonar.env").write_text(f"{TOKEN_NAME}={value}\n", encoding="utf-8")


def _out(r):
    return (r.stdout or "") + (r.stderr or "")


def _cfg_bytes(root, inst):
    return (root / ".alespec-plugins" / "instance" / inst / "config.json").read_bytes()


# ── sonar-local ─────────────────────────────────────────────────────────────────

def _sl_no_runtime(ctx):
    """E6 / E5e — without a container runtime (only `git` on PATH) `sonar-local` on
    `validate_scan` is `FAIL_FATAL` (`exit 2`), the `instructions` with the action (podman / docker or
    `sonar-remote`); `--check` the same; the config unchanged, no machine state is created."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sl-noruntime")
    _local_instance(root, kit)
    before = _cfg_bytes(root, LOCAL)
    path = _only_git_path(ctx)
    r, rd = _scan(ctx, root, codes, 1, path=path)
    expect(r, 2, "FAIL_FATAL", "no container runtime", "sonar-remote", problems=problems, label="validate_scan")
    res = _res(root, rd, LOCAL)
    if res.get("status") != "FAIL_FATAL" or "podman" not in (res.get("instructions") or "") \
            or "sonar-remote" not in (res.get("instructions") or ""):
        problems.append(f"the response: {res!r}")
    r = _plugin_run(ctx, root, codes, "--check", LOCAL, path=path)
    expect(r, 2, "FAIL_FATAL", "podman", "sonar-remote", problems=problems, label="--check")
    if _cfg_bytes(root, LOCAL) != before:
        problems.append("the config changed")
    if (root / ".alespec-env" / "local" / f"{LOCAL}.json").exists():
        problems.append("without a runtime machine state was created")
    return done(ctx, problems)


def _sl_lifecycle(ctx):
    """E6 / E2b — the container's life cycle with a fake `podman`: the first round picks a free port
    (9100–9399), creates the labelled container (`127.0.0.1:<port>`, persistent volume), allows
    analysis without a token (`admin:admin`), the base scan runs on the cycle's starting commit in a separate
    clone (`-Dsonar.scm.disabled=true`, `sonar.projectVersion=cycle-01`), then the analysis in the
    project; the machine state in `.alespec-env/`, the config unchanged. The second round uses the running
    container, without a base scan. The cleanup (`after_validate`) deletes the `acme-cycle-01`
    project and stops the container; the next round starts it with `start`, and again with a base scan."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sl-life")
    try:
        path = kit.fake_runtime() + os.pathsep + os.environ.get("PATH", "")
        _local_instance(root, kit)
        before = _cfg_bytes(root, LOCAL)
        r, rd = _scan(ctx, root, codes, 1, path=path)
        expect(r, 0, "PASS", "Quality Gate OK on acme-cycle-01", problems=problems, label="round 1")
        st_file = root / ".alespec-env" / "local" / f"{LOCAL}.json"
        st = json.loads(st_file.read_text(encoding="utf-8")) if st_file.is_file() else {}
        name = "ale-spec-sonar-sl-life"
        port = st.get("port")
        if st.get("container") != name or st.get("volume") != f"{name}-data" or not (
                isinstance(port, int) and 9100 <= port <= 9399):
            problems.append(f"the machine state: {st!r}")
        runs = [c for c in kit.calls() if c.startswith("run ")]
        want = f"run -d --name {name} --label ale-spec.managed=local -p 127.0.0.1:{port}:9000"
        if len(runs) != 1 or not runs[0].startswith(want) or f"-v {name}-data:/opt/sonarqube/data" not in runs[0]:
            problems.append(f"the `run` call: {runs!r}")
        grants = [q for q in kit.requests() if q["path"].startswith("/api/permissions/add_group")]
        if len(grants) != 2 or any(q["user"] != "admin:admin" for q in grants):
            problems.append(f"the permission for analysis without a token: {grants!r}")
        scans = kit.scans()
        if len(scans) != 2:
            problems.append(f"round 1's scans: {len(scans)} (expected 2: base + analysis)")
        else:
            b, a = scans
            for label, sc, ver, in_root in (("base scan", b, "base", False), ("analysis", a, "head", True)):
                p = sc["props"]
                if sc["version"] != ver or (Path(sc["cwd"]).resolve() == root.resolve()) != in_root \
                        or p.get("sonar.projectKey") != "acme-cycle-01" \
                        or p.get("sonar.host.url") != f"http://127.0.0.1:{port}" \
                        or p.get("sonar.scm.disabled") != "true" or p.get("sonar.projectVersion") != "cycle-01" \
                        or sc.get("token") or p.get("t0.scandir") != sc["cwd"]:
                    problems.append(f"{label}: {sc!r}")
        if not (root / rd / "plugins/validate_scan" / LOCAL / "sonar-report.md").is_file():
            problems.append("no sonar-report.md")
        if _cfg_bytes(root, LOCAL) != before:
            problems.append("the config changed")
        # round 2: the running container, without a base scan
        n_calls = len(kit.calls())
        r, rd = _scan(ctx, root, codes, 2, path=path)
        expect(r, 0, "PASS", problems=problems, label="round 2")
        new = [c for c in kit.calls()[n_calls:] if c.split()[0] in ("run", "start", "stop")]
        if new or len(kit.scans()) != 3:
            problems.append(f"round 2: calls {new!r}, scans {len(kit.scans())} (expected 3)")
        # cleanup
        r, rd = _teardown(ctx, root, codes, 2, path=path)
        expect(r, 0, "[teardown]", "deleted", "stopped", problems=problems, label="cleanup")
        dels = [q for q in kit.requests() if q["path"].startswith("/api/projects/delete")]
        if len(dels) != 1 or dels[0]["user"] != "admin:admin" or dels[0]["form"].get("project") != "acme-cycle-01":
            problems.append(f"the key's deletion: {dels!r}")
        if f"stop {name}" not in kit.calls():
            problems.append(f"the container did not stop: {kit.calls()[-3:]!r}")
        if _res(root, rd, LOCAL, "after_validate", "teardown").get("status") != "PASS":
            problems.append("the cleanup's response is not PASS (in the teardown/ subfolder)")
        # round 3: start + base scan again
        r, rd = _scan(ctx, root, codes, 3, path=path)
        expect(r, 0, "PASS", problems=problems, label="round 3")
        if f"start {name}" not in kit.calls() or len(kit.scans()) != 5:
            problems.append(f"round 3: start? {kit.calls()[-4:]!r}, scans {len(kit.scans())} (expected 5)")
    finally:
        kit.close()
    return done(ctx, problems)


def _sl_unlabelled(ctx):
    """`sonar-local` never touches an unlabelled container: it skips the taken name
    (`<name>-2`), and the cleanup stops only its own; if an unlabelled container stands under the
    remembered name, `FAIL_FATAL` with the action, and the cleanup leaves it untouched."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sl-foreign")
    try:
        path = kit.fake_runtime() + os.pathsep + os.environ.get("PATH", "")
        name = "ale-spec-sonar-sl-foreign"
        kit.seed_runtime({name: {"labels": {}, "running": True, "port": 9000, "pid": None}})
        _local_instance(root, kit)
        (root / ".alespec-env" / "local").mkdir(parents=True, exist_ok=True)
        (root / ".alespec-env" / "local" / f"{LOCAL}.json").write_text(json.dumps({"port": _free_port()}), encoding="utf-8")
        r, rd = _scan(ctx, root, codes, 1, path=path)
        expect(r, 0, "PASS", problems=problems, label="taken name")
        st = json.loads((root / ".alespec-env" / "local" / f"{LOCAL}.json").read_text(encoding="utf-8"))
        if st.get("container") != f"{name}-2":
            problems.append(f"the chosen name: {st.get('container')!r}")
        r, _ = _teardown(ctx, root, codes, 1, path=path)
        expect(r, 0, f"stopped", problems=problems, label="cleanup")
        touched = [c for c in kit.calls() if c.split()[0] in ("start", "stop", "rm") and c.split()[-1] == name]
        if touched or f"stop {name}-2" not in kit.calls():
            problems.append(f"calls: {kit.calls()!r}")
        # an unlabelled container under the remembered name
        (root / ".alespec-env" / "local" / f"{LOCAL}.json").write_text(
            json.dumps({"container": name, "volume": f"{name}-data", "port": _free_port(), "started": True}),
            encoding="utf-8")
        n = len(kit.calls())
        r, rd = _scan(ctx, root, codes, 2, path=path)
        expect(r, 2, "FAIL_FATAL", "without the ale-spec.managed=local label", problems=problems, label="unlabelled")
        r, _ = _teardown(ctx, root, codes, 2, path=path)
        expect(r, 0, "left untouched", problems=problems, label="cleanup, unlabelled")
        touched = [c for c in kit.calls()[n:] if c.split()[0] in ("run", "start", "stop", "rm")]
        if touched:
            problems.append(f"it touched the unlabelled container: {touched!r}")
    finally:
        kit.close()
    return done(ctx, problems)


def _sl_fixable(ctx):
    """The verdict of `sonar-local`: the failed Quality Gate is `FAIL_FIXABLE` (`exit 1`), the blocking finding
    and the failed condition as items, with a stable identifier; the MINOR is no item; `sonar-report.md` is in
    `reports`."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sl-fix")
    try:
        path = kit.fake_runtime() + os.pathsep + os.environ.get("PATH", "")
        kit.set_conf(gate="ERROR", conditions=[COND], issues=[MAJOR, MINOR])
        _local_instance(root, kit)
        (root / ".alespec-env" / "local").mkdir(parents=True, exist_ok=True)
        (root / ".alespec-env" / "local" / f"{LOCAL}.json").write_text(json.dumps({"port": _free_port()}), encoding="utf-8")
        r, rd = _scan(ctx, root, codes, 1, path=path)
        expect(r, 1, f'failure-counter --failed-item: "{LOCAL}: {MAJOR_ID}"',
               f'failure-counter --failed-item: "{LOCAL}: qg:new_coverage"', problems=problems, label="QG failure")
        res = _res(root, rd, LOCAL)
        if [i["id"] for i in res.get("items", [])] != [MAJOR_ID, "qg:new_coverage"] \
                or "sonar-report.md" not in res.get("reports", []) or "NOSONAR" not in (res.get("instructions") or ""):
            problems.append(f"the response: {res!r}")
    finally:
        kit.close()
    return done(ctx, problems)


def _sl_skip_in_ci(ctx):
    """`Q10` — `sonar-local` is `skip_in_ci: true` by default: on CI (`CI=true`) `SKIPPED` with the reason,
    without a container call; `--check` is `SKIPPED` too (`exit 0`)."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sl-ci")
    path = kit.fake_runtime() + os.pathsep + os.environ.get("PATH", "")
    _instance(root, LOCAL, "sonar-local", run=[("validate_scan", 10)], teardown=[("after_validate", 10)])
    r, rd = _scan(ctx, root, codes, 1, env={"CI": "true"}, path=path)
    expect(r, 0, "SKIPPED", "skip_in_ci", problems=problems, label="CI")
    r = _plugin_run(ctx, root, codes, "--check", LOCAL, env={"CI": "true"}, path=path)
    expect(r, 0, "SKIPPED", "skip_in_ci", problems=problems, label="--check on CI")
    if kit.calls():
        problems.append(f"container call on CI: {kit.calls()!r}")
    return done(ctx, problems)


# ── sonar-remote ────────────────────────────────────────────────────────────────

COND = {"status": "ERROR", "metricKey": "new_coverage", "actualValue": "71.2", "comparator": "LT",
        "errorThreshold": "80"}
MAJOR = {"severity": "MAJOR", "component": "acme:src/a.py", "project": "acme", "line": 3, "message": "bad",
         "rule": "py:S1", "hash": "abc123def4567890ffff"}
MAJOR_ID = "py:S1:src/a.py:abc123def456"
MINOR = {"severity": "MINOR", "component": "acme:src/b.py", "line": 9, "message": "tiny", "rule": "py:S2",
         "hash": "0000"}


def _sr_path_prefix(ctx):
    """E6 — `sonar-remote` with a path prefix (`path_prefix: "sonar/"` → `/sonar`): `{sonar_url}`
    and EVERY Web API request under the prefix; the target and the key (`acme` — the marked project, it does not change per cycle) from the config; before the cycle's
    first analysis a base scan (`Q5`) from the starting commit, in a separate clone; the token from
    `.alespec-secrets/`, the scanner gets it in the `SONAR_TOKEN` variable, masked in the response and the reports;
    it deletes nothing on the server. The second round without a base scan."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sr-prefix")
    try:
        kit.set_conf(prefix="/sonar", token=TOKEN)
        port = kit.start_stub()
        _remote_instance(root, kit, port, path_prefix="sonar/")
        _secret(root)
        r, rd = _scan(ctx, root, codes, 1)
        expect(r, 0, "PASS", "Quality Gate OK on acme", problems=problems, label="round 1")
        scans = kit.scans()
        url = f"http://127.0.0.1:{port}/sonar"
        if len(scans) != 2 or [s["version"] for s in scans] != ["base", "head"] \
                or any(s["props"].get("sonar.host.url") != url or s["props"].get("sonar.projectKey") != "acme"
                       or s["props"].get("sonar.scm.disabled") != "true" or s.get("token") != TOKEN for s in scans):
            problems.append(f"the scans: {scans!r}")
        reqs = kit.requests()
        bad = [q["path"] for q in reqs if not q["path"].startswith("/sonar/")]
        if not reqs or bad:
            problems.append(f"request without the prefix: {bad[:4]!r}")
        if any("/api/projects/delete" in q["path"] for q in reqs):
            problems.append("sonar-remote deleted on the server")
        out_dir = root / rd / "plugins/validate_scan" / REMOTE
        leaked = [p.name for p in out_dir.rglob("*") if p.is_file() and TOKEN in p.read_text(encoding="utf-8")]
        if leaked or TOKEN in _out(r):
            problems.append(f"the token's value leaked: {leaked!r}")
        if not (out_dir / "sonar-report.md").is_file():
            problems.append("no sonar-report.md")
        r, rd = _scan(ctx, root, codes, 2)
        expect(r, 0, "PASS", problems=problems, label="round 2")
        if len(kit.scans()) != 3:
            problems.append(f"round 2: {len(kit.scans())} scans (expected 3 — without a base scan)")
    finally:
        kit.close()
    return done(ctx, problems)


def _sr_missing_prefix(ctx):
    """`sonar-remote` without the path prefix of a server under `/sonar`: the 404 on `/api/system/status` is not a
    server error — `--check` is `FAIL_FATAL` naming the prefix where the server answers, and the setting to fix."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sr-noprefix")
    try:
        kit.set_conf(prefix="/sonar", token=TOKEN)
        port = kit.start_stub()
        _remote_instance(root, kit, port)
        _secret(root)
        r = _plugin_run(ctx, root, codes, "--check", REMOTE)
        expect(r, 2, "FAIL_FATAL", "/sonar", f"plugin update {REMOTE} --set path_prefix=/sonar", problems=problems,
               label="--check without the prefix")
        if "server-side error" in _out(r):
            problems.append("a missing path prefix is reported as a server error")
    finally:
        kit.close()
    return done(ctx, problems)


def _sr_default_port(ctx):
    """Building the address (`--check`): the missing port from the scheme (`https` → 443, `http` → 80), also
    with the prefix; a given port stays; the missing `host` and the bad `scheme` are `FAIL_FATAL` with
    their name; the missing token with the secret's name."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sr-port")
    _secret(root)
    host = "sonar.example.invalid"
    cases = (({"scheme": "https", "port": "", "path_prefix": "/sonar"}, f"https://{host}:443/sonar"),
             ({"scheme": "http", "port": ""}, f"http://{host}:80"),
             ({"scheme": "https", "port": "8443"}, f"https://{host}:8443"),
             ({"host": ""}, "`host`"),
             ({"scheme": "ftp"}, "`scheme`"))
    for settings, want in cases:
        _remote_instance(root, kit, "", **dict({"host": host}, **settings))
        r = _plugin_run(ctx, root, codes, "--check", REMOTE)
        expect(r, 2, want, problems=problems, label=f"{settings}")
    (root / ".alespec-secrets" / "sonar.env").unlink()
    _remote_instance(root, kit, "", host=host)
    r = _plugin_run(ctx, root, codes, "--check", REMOTE)
    expect(r, 2, f"`{TOKEN_NAME}` has no value", ".alespec-secrets/", problems=problems, label="without token")
    return done(ctx, problems)


CI_ENV = {"CI": "true", "SONAR_PROJECT_KEY": "acme_demo", "SONAR_ORGANIZATION": "acme",
          "SONAR_TOKEN": "t0-ci-token-value", "AS_PR_ID": "7", "AS_HEAD_REF": "feature/cycle-01-x",
          "AS_BASE_REF": "main"}


def _sr_ci_pr(ctx):
    """The CI branch (`CI=true`): the CI variables (`SONAR_HOST_URL`, `SONAR_PROJECT_KEY`,
    `SONAR_ORGANIZATION`, `SONAR_TOKEN`) override the config; with the CONSTANT key a PR analysis — the
    organization and the three `sonar.pullrequest.*` switches in the command, without a base scan, `scm.disabled` and
    `-cycle-`; the gate and the findings are the PR's (`pullRequest=7`, `organization=acme`). The missing
    token and `AS_PR_ID` are `FAIL_FATAL` with their name; an address written into the command is `FAIL_FATAL`."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sr-ci")
    try:
        kit.set_conf(token=CI_ENV["SONAR_TOKEN"])
        kit.set_state(projects=["acme_demo"])
        port = kit.start_stub()
        _remote_instance(root, kit, 1, project_key="filekey")
        env = dict(CI_ENV, SONAR_HOST_URL=f"http://127.0.0.1:{port}")
        r, rd = _scan(ctx, root, codes, 1, env=env)
        expect(r, 0, "PASS", "pull request 7", problems=problems, label="CI PR")
        scans = kit.scans()
        want = {"sonar.projectKey": "acme_demo", "sonar.host.url": f"http://127.0.0.1:{port}",
                "sonar.organization": "acme", "sonar.pullrequest.key": "7",
                "sonar.pullrequest.branch": "feature/cycle-01-x", "sonar.pullrequest.base": "main"}
        if len(scans) != 1 or any(scans[0]["props"].get(k) != v for k, v in want.items()) \
                or "sonar.scm.disabled" in scans[0]["props"] or "sonar.projectVersion" in scans[0]["props"]:
            problems.append(f"the scan: {scans!r}")
        gate = [q["path"] for q in kit.requests() if q["path"].startswith("/api/qualitygates/project_status")]
        issues = [q["path"] for q in kit.requests() if q["path"].startswith("/api/issues/search")]
        if not gate or "projectKey=acme_demo" not in gate[-1] or "pullRequest=7" not in gate[-1]:
            problems.append(f"the gate request: {gate!r}")
        if not issues or "pullRequest=7" not in issues[0] or "organization=acme" not in issues[0] \
                or "inNewCodePeriod" in issues[0]:
            problems.append(f"the findings request: {issues!r}")
        for n, drop in ((2, "SONAR_TOKEN"), (3, "AS_PR_ID")):
            r, _ = _scan(ctx, root, codes, n, env={k: v for k, v in env.items() if k != drop})
            expect(r, 2, "FAIL_FATAL", drop, problems=problems, label=f"without {drop}")
        _remote_instance(root, kit, 1, scanner_command=kit.scanner_cmd().replace(
            "{sonar_url}", "http://127.0.0.1:9123"))
        r, _ = _scan(ctx, root, codes, 4, env=env)
        expect(r, 2, "FAIL_FATAL", "{sonar_url}", problems=problems, label="address written in")
    finally:
        kit.close()
    return done(ctx, problems)


def _sr_ci_community(ctx):
    """E8 — the CI branch by the server's edition: with the `community` edition, instead of the PR analysis,
    the cycle's analysis goes into the instance's `project_key` (— even with a different
    `SONAR_PROJECT_KEY`), without a PR switch, preceded by a base scan (the project is not yet on the
    server), and the response says so; with the `developer` edition the PR analysis stays."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sr-cc")
    try:
        kit.set_conf(token=CI_ENV["SONAR_TOKEN"], edition="community")
        kit.set_state(projects=["acme_demo"])
        port = kit.start_stub()
        _remote_instance(root, kit, 1, project_key="filekey")
        env = dict(CI_ENV, SONAR_HOST_URL=f"http://127.0.0.1:{port}")
        r, rd = _scan(ctx, root, codes, 1, env=env)
        expect(r, 0, "PASS", "filekey",
               "Community edition: cycle analysis instead of pull request analysis",
               problems=problems, label="community")
        scans = kit.scans()
        keys = [s["props"].get("sonar.projectKey") for s in scans]
        if keys != ["filekey", "filekey"]:
            problems.append(f"community: the key of the base scan and of the analysis: {keys}")
        if any(k.startswith("sonar.pullrequest") for s in scans for k in s["props"]) \
                or any(s["props"].get("sonar.scm.disabled") != "true" for s in scans):
            problems.append(f"community: PR switch, or missing scm.disabled: {scans!r}")
        kit.set_conf(token=CI_ENV["SONAR_TOKEN"], edition="developer")
        before = len(kit.scans())
        r, _ = _scan(ctx, root, codes, 2, env=env)
        expect(r, 0, "PASS", "pull request 7", problems=problems, label="developer")
        new = kit.scans()[before:]
        if len(new) != 1 or new[0]["props"].get("sonar.projectKey") != "acme_demo" \
                or new[0]["props"].get("sonar.pullrequest.key") != "7":
            problems.append(f"developer: the scan: {new!r}")
        if "Community edition" in (r.stdout or ""):
            problems.append("developer: the response tells the Community branch")
    finally:
        kit.close()
    return done(ctx, problems)


def _sr_verdicts(ctx):
    """The Quality Gate verdicts: failure with a blocking finding → `FAIL_FIXABLE`, the items
    `<rule>:<file>:<fingerprint>` and `qg:<metric>` (the MINOR is no item); the same finding on another
    line gets the same identifier; without `hash` the message's fingerprint; failure without a blocking
    finding → only the condition item (if the scanner imported no coverage report, the coverage
    item says so: a configuration gap, not a missing test); the paths git ignores (`target/**`)
    go into `sonar.exclusions` together with the project's own `sonar.exclusions` and `specs/**`, hidden ones do not; a coverage
    report older than the round's start is named by the coverage item; API error (500) and the scanner's failure → `FAIL_FATAL`; `OK` → `PASS`."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sr-verdicts")
    try:
        kit.set_state(projects=["acme-cycle-01"])
        kit.set_conf(gate="ERROR", conditions=[COND], issues=[MAJOR, MINOR])
        port = kit.start_stub()
        _remote_instance(root, kit, port)
        _secret(root)
        (root / ".gitignore").write_text((root / ".gitignore").read_text(encoding="utf-8") + "target/\n",
                                         encoding="utf-8")
        (root / "target" / "site").mkdir(parents=True)
        (root / "target" / "site" / "prettify.js").write_text("var i;\n", encoding="utf-8")
        (root / "sonar-project.properties").write_text("sonar.exclusions=legacy/**\n", encoding="utf-8")
        r, rd = _scan(ctx, root, codes, 1)
        (root / "sonar-project.properties").unlink()
        excl = ((kit.scans() or [{}])[-1].get("props") or {}).get("sonar.exclusions", "")
        parts = excl.split(",")
        if not {"target/**", "specs/**", "legacy/**"} <= set(parts) or any(x.startswith(".") for x in parts if x):
            problems.append(f"the exclusions (the project's own, specs/**, the build output git ignores; without a hidden "
                            f"path): {excl!r}")
        expect(r, 1, f'failure-counter --failed-item: "{REMOTE}: {MAJOR_ID}"',
               f'failure-counter --failed-item: "{REMOTE}: qg:new_coverage"', problems=problems, label="finding")
        res = _res(root, rd, REMOTE)
        if res.get("status") != "FAIL_FIXABLE" or [i["id"] for i in res.get("items", [])] != [MAJOR_ID, "qg:new_coverage"]:
            problems.append(f"finding: {res!r}")
        if "sonar-report.md" not in res.get("reports", []):
            problems.append("the report is not in reports")
        moved = dict(MAJOR, line=30)
        nohash = {"severity": "CRITICAL", "component": "acme:src/c.py", "line": 1, "message": "no hash", "rule": "py:S3"}
        kit.set_conf(gate="ERROR", conditions=[COND], issues=[moved, nohash])
        # an earlier run's coverage report (older than the round's start): the coverage item says so
        old_rep = root / "target" / "site" / "jacoco" / "jacoco.xml"
        old_rep.parent.mkdir(parents=True, exist_ok=True)
        old_rep.write_text("<report/>\n", encoding="utf-8")
        os.utime(old_rep, (time.time() - 3600, time.time() - 3600))
        rd2 = root / "specs" / "cycle-01-x" / "test-report" / "validate" / "round-02"
        rd2.mkdir(parents=True, exist_ok=True)
        (rd2 / "results.json").write_text(json.dumps({"started_at": time.time(), "results": []}), encoding="utf-8")
        r, rd = _scan(ctx, root, codes, 2)
        cov = [i for i in _res(root, rd, REMOTE).get("items", []) if i["id"] == "qg:new_coverage"]
        if not cov or "older than this round" not in cov[0].get("text", "") \
                or "target/site/jacoco/jacoco.xml" not in cov[0].get("text", ""):
            problems.append(f"stale coverage report: the item does not say so: {cov!r}")
        old_rep.unlink()
        want = [MAJOR_ID, "py:S3:src/c.py:" + hashlib.sha1(b"no hash").hexdigest()[:12], "qg:new_coverage"]
        got = [i["id"] for i in _res(root, rd, REMOTE).get("items", [])]
        if got != want:
            problems.append(f"stable identifier: {got!r} ≠ {want!r}")
        if any("NO coverage report" in i.get("text", "") for i in _res(root, rd, REMOTE).get("items", [])):
            problems.append("with a report import too the 'NO coverage report' text stands")
        kit.set_conf(gate="ERROR", conditions=[COND], issues=[MINOR])
        (kit.dir / "no-coverage").write_text("1")
        (root / "pom.xml").write_text("<project><plugin><artifactId>jacoco-maven-plugin</artifactId>"
                                      "</plugin></project>", encoding="utf-8")
        r, rd = _scan(ctx, root, codes, 3)
        (root / "pom.xml").unlink()
        (kit.dir / "no-coverage").unlink()
        expect(r, 1, f'"{REMOTE}: qg:new_coverage"', problems=problems, label="threshold")
        items = _res(root, rd, REMOTE).get("items", [])
        if [i["id"] for i in items] != ["qg:new_coverage"]:
            problems.append(f"threshold: {_res(root, rd, REMOTE)!r}")
        elif "imported NO coverage report" not in items[0].get("text", "") \
                or "sonar.coverage.jacoco.xmlReportPaths" not in items[0].get("text", "") \
                or "in this project: jacoco-maven-plugin does not write its report in the `test` phase" \
                not in items[0].get("text", ""):
            problems.append(f"coverage without a report: the item does not state the configuration gap: {items[0]!r}")
        kit.set_conf(gate_status=500)
        r, rd = _scan(ctx, root, codes, 4)
        expect(r, 2, "FAIL_FATAL", "HTTP 500", problems=problems, label="API error")
        kit.set_conf(gate="OK")
        (kit.dir / "scanner-rc").write_text("3")
        r, rd = _scan(ctx, root, codes, 5)
        expect(r, 2, "FAIL_FATAL", "scanner failed (exit 3)", problems=problems, label="the scanner's failure")
        if "scanner.log" not in _res(root, rd, REMOTE).get("reports", []):
            problems.append("on the scanner's failure there is no scanner.log in reports")
        (kit.dir / "scanner-rc").unlink()
        r, rd = _scan(ctx, root, codes, 6)
        expect(r, 0, "PASS", "Quality Gate OK", problems=problems, label="OK")
        if "ignored the coverage" in _res(root, rd, REMOTE).get("message", ""):
            problems.append("OK: it mentions an ignored condition even without one")
        kit.set_conf(gate="OK", ignored=True)
        r, rd = _scan(ctx, root, codes, 7)
        expect(r, 0, "PASS", "ignored the coverage and duplication conditions", problems=problems,
               label="OK, small change: the server did not apply the coverage condition")
        kit.set_conf(gate="OK")
    finally:
        kit.close()
    return done(ctx, problems)


def _sr_analysis_token(ctx):
    """The User's case: a SonarQube *analysis token* gets 403 on `/api/components/show` and
    `/api/ce/component`. The plugin measures the project's existence with the quality gate endpoint, and waits
    for the processing with the task id from the scanner's output (`/api/ce/task?id=…`) — the base scan and
    the analysis run, the verdict is PASS, it does not call the two forbidden endpoints."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sr-analysis-token")
    try:
        kit.set_conf(token=TOKEN, analysis_token=True)
        port = kit.start_stub()
        _remote_instance(root, kit, port)
        _secret(root)
        r, rd = _scan(ctx, root, codes, 1)
        expect(r, 0, "PASS", problems=problems, label="analysis token")
        if len(kit.scans()) != 2:
            problems.append(f"{len(kit.scans())} scans (expected 2: base scan and analysis)")
        paths = [q["path"] for q in kit.requests()]
        if any(p.startswith(("/api/components/show", "/api/ce/component")) for p in paths):
            problems.append(f"it called a forbidden endpoint: {[p for p in paths if 'components/show' in p or 'ce/component' in p][:3]}")
        if not any(p.startswith("/api/ce/task?id=T0-TASK-1") for p in paths):
            problems.append("it did not wait with the task id (`/api/ce/task`)")
        labels = [sc["props"].get("sonar.buildString") for sc in kit.scans()]
        if len(labels) != 2 or not (labels[0] or "").startswith("cycle-01/base/") \
                or labels[1] != "cycle-01/validate/round-01":
            problems.append(f"the Sonar Activity labels (`sonar.buildString`): {labels!r}")
    finally:
        kit.close()
    return done(ctx, problems)


def _sr_unreachable(ctx):
    """E6 — unreachable server (closed port) → the run and `--check` are `FAIL_FATAL` with the `instructions`
    action; `401` (bad token) → `FAIL_FATAL` with the secret's name, the bad value masked."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sr-down")
    try:
        _secret(root)
        _remote_instance(root, kit, _free_port())
        r, rd = _scan(ctx, root, codes, 1)
        expect(r, 2, "FAIL_FATAL", "not reachable", "curl", problems=problems, label="closed port")
        if not _res(root, rd, REMOTE).get("instructions"):
            problems.append("unreachable: no instructions")
        r = _plugin_run(ctx, root, codes, "--check", REMOTE)
        expect(r, 2, "FAIL_FATAL", "not reachable", problems=problems, label="--check, closed port")
        kit.set_conf(token="the-right-token")
        port = kit.start_stub()
        _remote_instance(root, kit, port)
        r, rd = _scan(ctx, root, codes, 2)
        expect(r, 2, "FAIL_FATAL", "HTTP 401", TOKEN_NAME, problems=problems, label="401")
        if TOKEN in _out(r) or TOKEN in json.dumps(_res(root, rd, REMOTE)):
            problems.append("401: the token's value is in the output")
        if kit.scans():
            problems.append("401: the scanner started anyway")
    finally:
        kit.close()
    return done(ctx, problems)


def _sr_where(ctx):
    """`Q10` — `only_in_ci: true` on the developer's machine is `SKIPPED` with the reason (`--check` too, looking
    only at the setting's shape); `skip_in_ci: true` on CI is `SKIPPED`; neither runs the scanner."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sr-where")
    _secret(root)
    _remote_instance(root, kit, 1, only_in_ci=True)
    r, _ = _scan(ctx, root, codes, 1)
    expect(r, 0, "SKIPPED", "only_in_ci", problems=problems, label="only_in_ci locally")
    r = _plugin_run(ctx, root, codes, "--check", REMOTE)
    expect(r, 0, "SKIPPED", "only_in_ci", problems=problems, label="--check only_in_ci locally")
    _remote_instance(root, kit, 1, only_in_ci=True, project_key="")
    r = _plugin_run(ctx, root, codes, "--check", REMOTE)
    expect(r, 2, "`project_key`", problems=problems, label="--check only_in_ci, incomplete setting")
    _remote_instance(root, kit, 1, skip_in_ci=True)
    r, _ = _scan(ctx, root, codes, 2, env=dict(CI_ENV, SONAR_HOST_URL="http://127.0.0.1:1"))
    expect(r, 0, "SKIPPED", "skip_in_ci", problems=problems, label="skip_in_ci on CI")
    if kit.scans():
        problems.append("the scanner started")
    return done(ctx, problems)


def _sr_subcycle(ctx):
    """The subcycle (`specs/cycle-12.1_bugfix_x/`): the key is the marked `acme`, the version and the label come from
    `cycle.id` (`cycle-12.1`, `cycle-12.1/validate/round-01`) — the successor of the old `sonar_common/subcycle-folder`
    case."""
    problems = []
    kit = _Kit(ctx)
    root, codes = _project(ctx, "sr-sub", cycle_dir="cycle-12.1_bugfix_x")
    try:
        port = kit.start_stub()
        _remote_instance(root, kit, port)
        _secret(root)
        r, _ = _scan(ctx, root, codes, 1, cycle_dir="cycle-12.1_bugfix_x")
        expect(r, 0, "PASS", problems=problems, label="subcycle")
        scans = kit.scans()
        if {sc["props"].get("sonar.projectKey") for sc in scans} != {"acme"} \
                or {sc["props"].get("sonar.projectVersion") for sc in scans} != {"cycle-12.1"} \
                or scans[-1]["props"].get("sonar.buildString") != "cycle-12.1/validate/round-01":
            problems.append(f"the key / version / label: {[sc['props'] for sc in scans]!r}")
    finally:
        kit.close()
    return done(ctx, problems)


# ── the two codes: validation and self-test ─────────────────────────────────────

def _codes_selftest(ctx):
    """E4 — both codes pass `plugin_loader.py validate` and `selftest`; the self-test of `sonar-local`
    without a container runtime is an environmental `FAIL_FATAL`, but all right (a warning line); the two
    plugins do not import each other, they have no `lang/` folder, the old `command/sonar/` is gone."""
    problems = []
    loader = [sys.executable, str(SCRIPTS / "plugin_loader.py")]
    for code in ("sonar-local", "sonar-remote"):
        d = PLUGINS / code
        for cmd in ("validate", "selftest"):
            r = ctx.run(loader + [cmd, str(d)], stdin_devnull=True, timeout=150)
            if r.returncode != 0:
                problems.append(f"{code} {cmd}: rc={r.returncode} — {_out(r)[-300:]}")
        stray = [f for f in (d / "lang").rglob("*") if f.is_file() and f.name != "setup.json"] \
            if (d / "lang").exists() else []
        if stray:
            problems.append(f"{code}: the lang/ folder holds something besides the setting text: {stray[0]}")
        other = "sonar_remote" if code == "sonar-local" else "sonar_local"
        src = (d / "run.py").read_text(encoding="utf-8")
        if other in src or "sonar_common" in src:
            problems.append(f"{code}: it refers to the other plugin / the old module")
    env = dict(os.environ, PATH=_only_git_path(ctx))
    r = ctx.run(loader + ["selftest", str(PLUGINS / "sonar-local")], env=env, stdin_devnull=True, timeout=150)
    expect(r, 0, "no container runtime", "sonar-remote", problems=problems, label="self-test without runtime")
    if (PLUGINS / "command" / "sonar").exists():
        problems.append("the old prompts/plugins/command/sonar/ still exists")
    return done(ctx, problems)


def _coverage_setup(ctx):
    """The setup-time coverage check (`--check`, both Sonar plugins): the quick test run has to
    write the report, because the analysis runs right after it — `prepare-agent` on its own,
    a `verify`-phase `report` and a project without a build file → `⚠ coverage:`; a `report` bound to the `test` phase,
    the quick row asking for `jacoco:report` and Gradle `finalizedBy jacocoTestReport` → silence, if
    `sonar-project.properties` gives `sonar.tests`; without it the scanner takes the test code for product code →
    `⚠ coverage:` with the source/test split."""
    import importlib.util
    problems = []
    sys.path.insert(0, str(SCRIPTS))
    pom = ('<project><build><plugins><plugin><artifactId>jacoco-maven-plugin</artifactId><executions>'
           '<execution><goals><goal>prepare-agent</goal></goals></execution>{}</executions></plugin>'
           '</plugins></build></project>')
    report = '<execution><id>report</id>{}<goals><goal>report</goal></goals></execution>'
    split = "sonar.sources=src/main/java\nsonar.tests=src/test/java\n"
    for name in ("sonar-remote", "sonar-local"):
        spec = importlib.util.spec_from_file_location(f"cov_{name}", PLUGINS / name / "run.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for label, files, warn in (
                ("no build file", {}, "no build file yet"),
                ("prepare-agent only", {"pom.xml": pom.format("")}, "`test` phase"),
                ("verify-phase report", {"pom.xml": pom.format(report.format("<phase>verify</phase>"))},
                 "`test` phase"),
                ("test-phase report", {"pom.xml": pom.format(report.format("<phase>test</phase>")),
                                        "sonar-project.properties": split}, None),
                ("no sonar.tests", {"pom.xml": pom.format(report.format("<phase>test</phase>"))},
                 "`sonar.tests=src/test/java`"),
                ("the quick row asks for it", {"pom.xml": pom.format(""), "sonar-project.properties": split,
                                      "conventions.md":
                                      "| unit | gyors | — | `./mvnw -B test jacoco:report` | x | junit |\n"}, None),
                ("gradle finalizedBy", {"build.gradle": "plugins { id 'jacoco' }\n"
                                        "test { finalizedBy jacocoTestReport }\n",
                                        "sonar-project.properties": split}, None)):
            d = ctx.workdir / f"cov-{name}-{len(problems)}-{label.replace(' ', '-')}"
            d.mkdir(parents=True, exist_ok=True)
            for f, body in files.items():
                (d / f).write_text(body, encoding="utf-8")
            note = mod.coverage_note(d)
            if warn and (not note.startswith("; ⚠ coverage:") or warn not in note):
                problems.append(f"{name} / {label}: missing warning: {note!r}")
            if not warn and note:
                problems.append(f"{name} / {label}: superfluous warning: {note!r}")
    return done(ctx, problems)


CASES = [
    ("sonar-local/no-runtime", _sl_no_runtime),
    ("sonar-local/lifecycle", _sl_lifecycle),
    ("sonar-local/unlabelled-container", _sl_unlabelled),
    ("sonar-local/fixable", _sl_fixable),
    ("sonar-local/skip-in-ci", _sl_skip_in_ci),
    ("sonar-remote/path-prefix-baseline", _sr_path_prefix),
    ("sonar-remote/missing-prefix", _sr_missing_prefix),
    ("sonar-remote/default-port", _sr_default_port),
    ("sonar-remote/ci-pr", _sr_ci_pr),
    ("sonar-remote/ci-community", _sr_ci_community),
    ("sonar-remote/verdicts", _sr_verdicts),
    ("sonar-remote/analysis-token", _sr_analysis_token),
    ("sonar-remote/unreachable", _sr_unreachable),
    ("sonar-remote/only-skip-ci", _sr_where),
    ("sonar-remote/subcycle-key", _sr_subcycle),
    ("sonar-plugins/selftest", _codes_selftest),
    ("sonar-plugins/coverage-setup", _coverage_setup),
]
