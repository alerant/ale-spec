"""T0/scripts — the `testmo` factory plugin, without a token and without Testmo (the pattern: `tests/lib/t0plugins_sonar.py`).

A stub Testmo server (local HTTP, started by the test) with the measured API shape: folders, cases (the
tags lowercased, `expands`, paging, batch limit 100, the full replacement of `PATCH`, the
`automation_links`), automation run, thread, append, complete, the run's tests. Every request goes into
`requests.jsonl` (the method, the path, the body, and whether the Bearer token matched — not the token's
value). For the `cli` path a fake `podman`: it logs the switches it got, the `--resources` JSON and the
presence of `TESTMO_TOKEN`, and writes a run id for `run:create`.
"""

import json
import os
import signal
import subprocess
import sys
import time

from .t0scripts import ROOT, done, expect
from .t0plugins import _instance, _project, _result, _run

PLUGINS = ROOT / "prompts" / "plugins"
CYCLE = "specs/cycle-01-x"
ROUND = CYCLE + "/test-report/validate/round-{:02d}"
TOKEN_NAME = "TESTMO_05_TOKEN"
TOKEN = "t0-testmo-token-value-XYZ"

STUB_PY = r'''
import json, os, sys, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def unescaped(case):
    """As Testmo stores a case: the HTML entities of the text fields resolved (`&#x27;` → `'`)."""
    import html as _html
    fix = lambda v: _html.unescape(v) if isinstance(v, str) else v  # noqa: E731
    out = {}
    for k, v in case.items():
        if k.startswith("custom_") and isinstance(v, list):
            v = [{kk: fix(vv) for kk, vv in s.items()} if isinstance(s, dict) else s for s in v]
        elif k.startswith("custom_"):
            v = fix(v)
        out[k] = v
    return out
d = Path(sys.argv[1])
lock = threading.Lock()
TEMPLATES = [{"id": 2, "name": "Case (steps)", "fields": [{"id": 3, "name": "Description", "type": 2},
                                                          {"id": 5, "name": "Steps", "type": 10}]},
             {"id": 3, "name": "Case (text)", "fields": [{"id": 3, "name": "Description", "type": 2}]}]

def conf():
    try:
        return json.loads((d / "conf.json").read_text())
    except (OSError, ValueError):
        return {}

def load():
    try:
        return json.loads((d / "state.json").read_text())
    except (OSError, ValueError):
        return {}

def save(st):
    (d / "state.json").write_text(json.dumps(st))

def nid(st, kind):
    st.setdefault("seq", {})
    st["seq"][kind] = st["seq"].get(kind, 0) + 1
    return st["seq"][kind]

def tag_ids(st, names):
    tags = st.setdefault("tags", {})
    out = []
    for n in names:
        n = str(n).lower()
        if n not in tags:
            tags[n] = len(tags) + 1
        out.append(tags[n])
    return out

def paged(q, items, expands=None):
    size = min(int(q.get("per_page") or 100), int(conf().get("page_size") or 100))
    page = int(q.get("page") or 1)
    last = max(1, (len(items) + size - 1) // size)
    body = {"page": page, "next_page": page + 1 if page < last else None, "last_page": last,
            "per_page": size, "total": len(items), "result": items[(page - 1) * size: page * size]}
    if expands is not None:
        body["expands"] = expands
    return body

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def answer(self, code, body=None):
        data = b"" if code == 204 else json.dumps(body if body is not None else {}).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def handle_any(self, method):
        c = conf()
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n).decode() if n else ""
        try:
            body = json.loads(raw) if raw else None
        except ValueError:
            body = None
        auth = self.headers.get("Authorization") or ""
        u = urllib.parse.urlparse(self.path)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        p = u.path[len("/api/v1/"):] if u.path.startswith("/api/v1/") else u.path
        with lock:
            with open(d / "requests.jsonl", "a") as fh:
                fh.write(json.dumps({"m": method, "path": p, "q": q, "body": body,
                                     "auth_ok": auth == "Bearer " + c.get("token", "")}) + "\n")
            if auth != "Bearer " + c.get("token", ""):
                msg = "Unauthenticated."
                if c.get("leak"):
                    msg += " Received: " + auth
                return self.answer(401, {"message": msg})
            if c.get("fail") and method != "GET":
                return self.answer(int(c["fail"]), {"message": "Server error."})
            st = load()
            return self.route(method, p, q, body or {}, st, c)

    def route(self, m, p, q, body, st, c):
        proj = "projects/1"
        if m == "GET" and p == proj:
            return self.answer(200, {"result": {"id": 1, "name": "t0-project"}})
        if not p.startswith(proj) and not p.startswith("automation/"):
            return self.answer(404, {"message": "The route could not be found."})
        if m == "GET" and p == proj + "/templates":
            return self.answer(200, {"result": TEMPLATES})
        if m == "GET" and p == proj + "/milestones":
            return self.answer(200, paged(q, st.get("milestones", [])))
        if p == proj + "/folders":
            if m == "GET":
                return self.answer(200, paged(q, st.get("folders", [])))
            made = []
            for f in body.get("folders", []):
                f = {"id": nid(st, "folder"), "name": f["name"], "parent_id": f.get("parent_id")}
                st.setdefault("folders", []).append(f)
                made.append(f)
            save(st)
            return self.answer(201, {"result": made})
        if p == proj + "/cases":
            cases = st.setdefault("cases", [])
            names = {v: k for k, v in st.get("tags", {}).items()}
            if m == "GET":
                items = [x for x in cases if not q.get("folder_id") or str(x["folder_id"]) == q["folder_id"]]
                out = [dict(x, automation_links=[{"automation_case_id": i} for i in x["links"]]) for x in items]
                used = sorted({t for x in items for t in x["tags"]})
                return self.answer(200, paged(q, out, {"tags": [{"id": t, "name": names[t]} for t in used],
                                                       "automation_links": []}))
            if m == "POST":
                if len(body.get("cases", [])) > 100:
                    return self.answer(422, {"message": "The cases may not have more than 100 items."})
                made = []
                for x in body["cases"]:
                    x = dict(unescaped(x), id=nid(st, "case"), tags=tag_ids(st, x.get("tags", [])), links=[])
                    cases.append(x)
                    made.append(x)
                st.setdefault("posts", []).append(len(made))
                save(st)
                return self.answer(201, {"result": made})
            if m == "PATCH":
                if len(body.get("ids", [])) > 100:
                    return self.answer(422, {"message": "The ids may not have more than 100 items."})
                if "automation_links" in body and c.get("linking_off"):
                    return self.answer(422, {"message": "Automation linking is disabled for this project."})
                for x in cases:
                    if x["id"] in body.get("ids", []):
                        for k, v in body.items():
                            if k == "ids":
                                continue
                            if k == "tags":
                                x["tags"] = tag_ids(st, v)
                            elif k == "automation_links":
                                x["links"] = list(v)
                            else:
                                x[k] = unescaped({k: v})[k]
                save(st)
                return self.answer(200, {"result": []})
        if m == "POST" and p == proj + "/automation/runs":
            if not body.get("name") or not body.get("source"):
                return self.answer(422, {"message": "The name and source fields are required."})
            if not all(ch.isalnum() or ch == "-" for ch in body["source"]) or body["source"] != body["source"].lower():
                return self.answer(422, {"message": "The source format is invalid."})
            run = dict(body, id=nid(st, "run"), threads=[], completed=False)
            st.setdefault("runs", []).append(run)
            save(st)
            return self.answer(201, {"id": run["id"]})
        parts = p.split("/")
        if m == "POST" and len(parts) == 4 and parts[:2] == ["automation", "runs"] and parts[3] == "threads":
            run = next((r for r in st.get("runs", []) if r["id"] == int(parts[2])), None)
            if not run:
                return self.answer(404, {"message": "The automation run does not exist."})
            th = {"id": nid(st, "thread"), "fields": body.get("fields", []), "appends": [], "completed": False}
            run["threads"].append(th)
            save(st)
            return self.answer(201, {"id": th["id"]})
        if m == "POST" and len(parts) == 5 and parts[:3] == ["automation", "runs", "threads"]:
            th = next((t for r in st.get("runs", []) for t in r["threads"] if t["id"] == int(parts[3])), None)
            if not th:
                return self.answer(404, {"message": "The thread does not exist."})
            if parts[4] == "append":
                keys = st.setdefault("keys", {})
                for t in body.get("tests", []):
                    if t["key"] not in keys:
                        keys[t["key"]] = len(keys) + 100
                    t["automation_case_id"] = keys[t["key"]]
                th["appends"].append(body.get("tests", []))
            else:
                if body and c.get("reject_timing"):
                    return self.answer(422, {"message": "Unknown field."})
                th["completed"] = True
                th["timing"] = body
            save(st)
            return self.answer(204)
        if m == "POST" and len(parts) == 4 and parts[:2] == ["automation", "runs"] and parts[3] == "complete":
            run = next((r for r in st.get("runs", []) if r["id"] == int(parts[2])), None)
            if not run:
                return self.answer(404, {"message": "The automation run does not exist."})
            if body and c.get("reject_timing"):
                return self.answer(422, {"message": "Unknown field."})
            run["completed"] = True
            run["timing"] = body
            save(st)
            return self.answer(204)
        if m == "GET" and len(parts) == 4 and parts[:2] == ["automation", "runs"] and parts[3] == "tests":
            run = next((r for r in st.get("runs", []) if r["id"] == int(parts[2])), None)
            if not run:
                return self.answer(404, {"message": "The automation run does not exist."})
            tests = [dict(automation_case_id=t["automation_case_id"], name=t["name"], folder=t.get("folder"))
                     for th in run["threads"] for a in th["appends"] for t in a]
            return self.answer(200, paged(q, tests))
        return self.answer(404, {"message": "The route could not be found."})

    def do_GET(self):
        self.handle_any("GET")

    def do_POST(self):
        self.handle_any("POST")

    def do_PATCH(self):
        self.handle_any("PATCH")

srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
(d / f"port-{os.getpid()}").write_text(str(srv.server_address[1]))
srv.serve_forever()
'''

FAKE_CLI = r'''#!{py}
"""Fake podman: logs the `npx … @testmo/testmo-cli@<v> <command>` call, writes an id for run:create."""
import json, os, sys
args = sys.argv[1:]
log = os.environ["FAKE_LOG"]
mounts, workdir = {}, "/"
for i, a in enumerate(args):
    if a == "-v":
        host, _, rest = args[i + 1].partition(":")
        mounts[rest.split(":")[0]] = (host, rest)
    if a == "-w":
        workdir = args[i + 1]
cli = next((i for i, a in enumerate(args) if a.startswith("@testmo/testmo-cli@")), None)
entry = {"runtime": args[:cli] if cli is not None else args, "cli": args[cli + 1:] if cli is not None else [],
         "version": args[cli].split("@")[-1] if cli is not None else None,
         "token_set": bool(os.environ.get("TESTMO_TOKEN")), "token_value_in_args": any(os.environ.get("T0_TOKEN", "#") in a for a in args)}
if "--resources" in entry["cli"]:
    res = entry["cli"][entry["cli"].index("--resources") + 1]
    path = res if res.startswith("/") else workdir.rstrip("/") + "/" + res
    best = max((c for c in mounts if path.startswith(c.rstrip("/") + "/")), key=len, default=None)
    if best is not None:
        host = os.path.join(mounts[best][0], path[len(best.rstrip("/")) + 1:])
        entry["resources"] = json.load(open(host, encoding="utf-8"))
with open(log, "a", encoding="utf-8") as fh:
    fh.write(json.dumps(entry) + "\n")
if entry["cli"][:1] == ["automation:run:create"]:
    print("Creating run ...")
    print("4242")
'''


class _Kit:
    """One case's props: the stub Testmo, the fake runtime, the cleanup."""

    def __init__(self, ctx):
        self.ctx = ctx
        self.dir = ctx.workdir / "testmo"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.stub = self.dir / "stub.py"
        self.stub.write_text(STUB_PY, encoding="utf-8")
        self.procs = []
        self.conf(token=TOKEN)
        self.port = None

    def conf(self, **c):
        (self.dir / "conf.json").write_text(json.dumps(c), encoding="utf-8")

    def seed(self, **st):
        (self.dir / "state.json").write_text(json.dumps(st), encoding="utf-8")

    def state(self):
        try:
            return json.loads((self.dir / "state.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def start(self):
        proc = subprocess.Popen([sys.executable, str(self.stub), str(self.dir)], stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        self.procs.append(proc.pid)
        f = self.dir / f"port-{proc.pid}"
        for _ in range(100):
            if f.is_file() and f.read_text().strip():
                self.port = int(f.read_text())
                return f"http://127.0.0.1:{self.port}"
            time.sleep(0.05)
        raise RuntimeError("the stub Testmo did not start")

    def requests(self, clear=False):
        p = self.dir / "requests.jsonl"
        out = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.is_file() else []
        if clear and p.is_file():
            p.unlink()
        return out

    def fake_cli(self):
        b = self.dir / "bin"
        b.mkdir(exist_ok=True)
        f = b / "podman"
        f.write_text(FAKE_CLI.replace("{py}", sys.executable), encoding="utf-8")
        f.chmod(0o755)
        return {"PATH": f"{b}{os.pathsep}{os.environ.get('PATH', '')}", "FAKE_LOG": str(self.dir / "cli.jsonl"),
                "T0_TOKEN": TOKEN}

    def cli_calls(self):
        p = self.dir / "cli.jsonl"
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.is_file() else []

    def close(self):
        for pid in self.procs:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass


def _kit_case(fn):
    def run(ctx):
        kit = _Kit(ctx)
        try:
            return fn(ctx, kit)
        finally:
            kit.close()
    run.__doc__ = fn.__doc__
    return run


# ── the props ─────────────────────────────────────────────────────────────────

def _settings(url, **extra):
    s = {"mode": "results", "instance": url, "project_id": "1", "token_env": TOKEN_NAME}
    s.update(extra)
    return s


def _junit(cases):
    """cases: [(classname, name, status, time)]"""
    rows = []
    for cls, name, status, t in cases:
        inner = {"failure": '<failure message="boom">trace line</failure>', "error": "<error message='err'/>",
                 "skipped": "<skipped/>"}.get(status, "")
        rows.append(f'<testcase classname="{cls}" name="{name}" time="{t}">{inner}</testcase>')
    return f'<?xml version="1.0"?><testsuites><testsuite name="s">{"".join(rows)}</testsuite></testsuites>'


def _round(root, n, entries, commit="abc1234", dirty=False):
    """The round's folder with `results.json`; entries: [(kategoria, formatum, result path or None, junit text)]."""
    rd = ROUND.format(n)
    (root / rd).mkdir(parents=True, exist_ok=True)
    results = []
    for cat, fmt, rel, text in entries:
        if rel and text is not None:
            p = rel if os.path.isabs(rel) else str(root / rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(text)
        results.append({"kategoria": cat, "formatum": fmt, "eredmeny": rel, "status": "PASS"})
    (root / rd / "results.json").write_text(json.dumps({"commit": commit, "dirty": dirty, "results": results}),
                                            encoding="utf-8")
    return rd


def _fresh(root, rel, point):
    """The point's state (`plugin-run.json`) deleted: the point runs again (like a new phase run)."""
    st = root / rel / "plugins" / point / "plugin-run.json"
    if st.is_file():
        st.unlink()


def _validate(ctx, root, rd, env=None, stopped=False):
    _fresh(root, rd, "after_validate")
    args = ["--point", "after_validate", "--round-dir", rd] + (["--stopped"] if stopped else [])
    return _run(ctx, root, PLUGINS, *args, env=dict({TOKEN_NAME: TOKEN}, **(env or {})))


def _plan_test(ctx, root, env=None, stopped=False):
    _fresh(root, CYCLE, "after_plan_test")
    args = ["--point", "after_plan_test", "--cycle-dir", CYCLE] + (["--stopped"] if stopped else [])
    return _run(ctx, root, PLUGINS, *args, env=dict({TOKEN_NAME: TOKEN}, **(env or {})))


def _answer(root, rel, inst, point=None):
    point = point or ("after_validate" if "round-" in rel else "after_doc_sync")
    try:
        return _result(root, f"{rel}/plugins/{point}/{inst}/result.json")
    except (OSError, ValueError):
        return {}


def _report(root, rel, inst, point=None):
    point = point or ("after_validate" if "round-" in rel else "after_doc_sync")
    p = root / rel / "plugins" / point / inst / "testmo-report.md"
    return p.read_text(encoding="utf-8") if p.is_file() else ""


def _runs(kit):
    return kit.state().get("runs", [])


PLAN = """# Terv

## Teszt-forgatókönyvek

{blocks}
## Teszt-fájlok

**Teszt-esetek:** {pairs}
"""

TS_BLOCK = """#### TS-{n:02d} [remote] — Forgatókönyv {n}  (DoD-01)

**Mit tesztelünk:** a {n}. viselkedés
**Előfeltétel:** a stack fut

| # | Lépés | Hívás | Elvárt eredmény |
|---|---|---|---|
| 1 | első lépés {n} | `curl -s http://localhost/{n}` | `200` |
| 2 | második lépés {n} | `curl -s http://localhost/{n}/b` | `204` |

**Takarítás:** nincs

"""


def _plan(root, nums, pairs="`test_login_ok` → `TS-01` · `test_hash` → `TC-01`"):
    blocks = "".join(TS_BLOCK.format(n=n) for n in nums)
    (root / CYCLE).mkdir(parents=True, exist_ok=True)
    (root / CYCLE / "plan.md").write_text(PLAN.format(blocks=blocks, pairs=pairs), encoding="utf-8")


# ── the cases ─────────────────────────────────────────────────────────────────

def _shape(ctx):
    """E1 — `plugin_loader.py validate` and `selftest` are green for the `testmo` code (the missing `mode` is a
    warning in the selftest, not a failure)."""
    problems = []
    r = _run(ctx, ctx.workdir, PLUGINS, "validate", str(PLUGINS / "testmo"), script="plugin_loader.py")
    expect(r, 0, "`testmo` (command,", problems=problems, label="validate")
    r = _run(ctx, ctx.workdir, PLUGINS, "selftest", str(PLUGINS / "testmo"), script="plugin_loader.py")
    expect(r, 0, "mode", problems=problems, label="selftest")
    return done(ctx, problems)


@_kit_case
def _results_rest(ctx, kit):
    """E3 — `results`, on the `rest` path, with a stub server."""
    problems = []
    url = kit.start()
    root, _ = _project(ctx)
    inst = "06-testmo-results"
    abs_api = str(ctx.workdir / "outside" / "api.xml")
    unit = _junit([("tests.test_a", "test_one", "passed", "0.5"), ("tests.test_a", "test_two", "failure", "1")])
    api = _junit([("tests.test_api", "test_get", "passed", "0.1"), ("tests.test_api", "test_skip", "skipped", "0")])
    rd = _round(root, 2, [("unit", "junit", ROUND.format(2) + "/unit.xml", unit),
                          ("api", "junit-xml", abs_api, api),
                          ("lint", "text", ROUND.format(2) + "/lint.txt", "ok")])
    _instance(root, inst, "testmo", run=[("after_validate", 50)],
              settings=_settings(url, extra_tags=["Team-A"], source_prefix="App"))
    r = _validate(ctx, root, rd)
    expect(r, 0, "PASS", problems=problems, label="two junit categories")
    runs = _runs(kit)
    # B: one run per category, the category is the source (it goes before `source_prefix`)
    by_src = {x.get("source"): x for x in runs}
    if sorted(by_src) != ["app-api", "app-unit"]:
        problems.append(f"the runs' sources (one per category): {sorted(by_src)}")
    for run in runs:
        if run.get("name") != "cycle-01-x · round-02":
            problems.append(f"the run's name: {run.get('name')!r}")
        cats = [f["value"] for th in run["threads"] for f in th["fields"] if f["name"] == "Category"]
        if len(cats) != 1 or "app-" + cats[0] != run.get("source"):
            problems.append(f"the run's threads ({run.get('source')}): {cats}")
        if run.get("timing") != {"measure_elapsed": True}:
            problems.append(f"the run's completion with the timing: {run.get('timing')}")
        for t in ("alespec", "cycle-01-x", "feature-cycle-01-x", "team-a"):
            if t not in run.get("tags", []):
                problems.append(f"{t!r} is not among the tags: {run.get('tags')}")
        fields = {f["name"]: f["value"] for f in run.get("fields", [])}
        for k, v in (("Cycle", "cycle-01-x"), ("Round", "2"), ("Commit", "abc1234"), ("Dirty", "false"),
                     ("Outcome", "closed")):
            if fields.get(k) != v:
                problems.append(f"the {k} field: {fields.get(k)!r} (expected {v!r})")
        if not run.get("completed") or not all(th["completed"] for th in run["threads"]):
            problems.append("the run or a thread is not completed")
    unit_th = next((th for th in by_src.get("app-unit", {}).get("threads", [])), {})
    if (unit_th.get("timing") or {}).get("elapsed_computed") != 1500000:
        problems.append(f"the unit thread's time (the sum of the tests, µs): {unit_th.get('timing')}")
    tests = [t for run in runs for th in run["threads"] for a in th["appends"] for t in a]
    st = {t["name"]: t["status"] for t in tests}
    if st != {"test_one": "passed", "test_two": "failure", "test_get": "passed", "test_skip": "skipped"}:
        problems.append(f"the tests: {st}")
    one = next((t for t in tests if t["name"] == "test_one"), {})
    if one.get("elapsed") != 500000 or one.get("folder") != "tests.test_a" or len(one.get("key", "")) != 64:
        problems.append(f"the test item's shape: {one}")
    two = next((t for t in tests if t["name"] == "test_two"), {})
    if not any(f.get("type") == 4 and "boom" in f.get("value", "") for f in two.get("fields", [])):
        problems.append(f"the error's text is not in the item: {two.get('fields')}")
    res = _answer(root, rd, inst)
    if "/automation/runs/view/1" not in res.get("message", ""):
        problems.append(f"the run's URL is not in the response: {res.get('message')!r}")
    if not all(x["auth_ok"] for x in kit.requests()):
        problems.append("a request did not go with the Bearer token")

    # --stopped → `· STOPPED`; missing junit file → warning; milestone; PR
    kit.seed(milestones=[{"id": 7, "name": "R1"}])
    rd3 = _round(root, 3, [("unit", "junit", ROUND.format(3) + "/unit.xml", unit),
                           ("api", "junit", ROUND.format(3) + "/missing.xml", None)])
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url, milestone="R1"))
    r = _validate(ctx, root, rd3, stopped=True,
                  env={"AS_PR_ID": "17", "GITHUB_REPOSITORY": "org/app", "GITHUB_RUN_ID": "99"})
    expect(r, 0, "PASS", problems=problems, label="--stopped, PR, milestone")
    run = (_runs(kit) or [{}])[-1]
    if run.get("name") != "cycle-01-x · round-03 · pr · STOPPED":
        problems.append(f"the name of the stop branch's run: {run.get('name')!r}")
    if run.get("milestone_id") != 7:
        problems.append(f"the milestone_id: {run.get('milestone_id')!r}")
    links = {l["name"]: l["url"] for l in run.get("links", [])}
    if links.get("Pull request") != "https://github.com/org/app/pull/17" or "CI run" not in links:
        problems.append(f"the links: {links}")
    if "missing.xml is missing" not in _report(root, rd3, inst):
        problems.append("the missing junit file is not a warning in the report")
    # missing milestone
    kit.seed()
    rd4 = _round(root, 4, [("unit", "junit", ROUND.format(4) + "/unit.xml", unit)])
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url, milestone="nope"))
    r = _validate(ctx, root, rd4)
    expect(r, 0, "PASS", problems=problems, label="missing milestone")
    if "milestone `nope` does not exist" not in _report(root, rd4, inst):
        problems.append("the missing milestone is not a warning")
    # 600 tests → three batches
    kit.seed()
    big = _junit([("tests.big", f"test_{i}", "passed", "0") for i in range(600)])
    rd5 = _round(root, 5, [("unit", "junit", ROUND.format(5) + "/unit.xml", big)])
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url))
    r = _validate(ctx, root, rd5)
    expect(r, 0, "PASS", problems=problems, label="600 tests")
    sizes = [len(a) for th in (_runs(kit) or [{"threads": []}])[-1]["threads"] for a in th["appends"]]
    if sizes != [250, 250, 100]:
        problems.append(f"the batches: {sizes} (expected [250, 250, 100])")
    # no junit at all → SKIPPED
    rd6 = _round(root, 6, [("lint", "text", ROUND.format(6) + "/lint.txt", "ok")])
    r = _validate(ctx, root, rd6)
    expect(r, 0, "SKIPPED", problems=problems, label="no junit")
    # only_in_ci locally → SKIPPED, without a Testmo call
    kit.requests(clear=True)
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url, only_in_ci=True))
    r = _validate(ctx, root, rd5)
    expect(r, 0, "SKIPPED", problems=problems, label="only_in_ci")
    # 401 → PASS with a warning; fail_on_upload_error → FAIL_FATAL
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url))
    r = _validate(ctx, root, rd5, env={TOKEN_NAME: "wrong-token"})
    expect(r, 0, "PASS", "HTTP 401", problems=problems, label="401")
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url, fail_on_upload_error=True))
    r = _validate(ctx, root, rd5, env={TOKEN_NAME: "wrong-token"})
    if r.returncode == 0 or _answer(root, rd5, inst).get("status") != "FAIL_FATAL":
        problems.append(f"401 with fail_on_upload_error: rc={r.returncode}, {_answer(root, rd5, inst).get('status')}")
    # unreachable server → PASS with a warning
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings("http://127.0.0.1:9"))
    r = _validate(ctx, root, rd5)
    expect(r, 0, "PASS", "unreachable", problems=problems, label="unreachable server")
    # missing setting and token → FAIL_FATAL with the instructions
    for label, s, env in (("instance", _settings(""), {}), ("project_id", _settings(url, project_id="x"), {}),
                          ("token", _settings(url), {TOKEN_NAME: ""})):
        _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=s)
        r = _validate(ctx, root, rd5, env=env)
        res = _answer(root, rd5, inst)
        if r.returncode == 0 or res.get("status") != "FAIL_FATAL" or not res.get("instructions"):
            problems.append(f"missing {label}: rc={r.returncode}, {res.get('status')}, {res.get('instructions')!r}")
    if any(f.get("name") == "automated" for f in kit.state().get("folders", [])):
        problems.append("a full-flow cycle got an `automated` folder (only a quick-flow cycle's tests go there)")
    return done(ctx, problems)


@_kit_case
def _results_cli(ctx, kit):
    """E4 — `results`, on the `cli` path, with a fake runtime and a fake CLI: the same run shape; the token only
    with `-e TESTMO_TOKEN`, the volume read-only; no runtime → `FAIL_FATAL`."""
    problems = []
    url = kit.start()
    root, _ = _project(ctx)
    inst = "06-testmo-results"
    unit = _junit([("tests.test_a", "test_one", "passed", "0.5")])
    rd = _round(root, 2, [("unit", "junit", ROUND.format(2) + "/unit.xml", unit),
                          ("api", "junit", ROUND.format(2) + "/api.xml", unit)])
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url, uploader="rest"))
    r = _validate(ctx, root, rd)
    expect(r, 0, "PASS", problems=problems, label="rest")
    rest_runs = {x.get("source"): x for x in _runs(kit)}
    _instance(root, inst, "testmo", run=[("after_validate", 50)],
              settings=_settings(url, uploader="cli", runtime="podman", cli_version="1.5.0"))
    r = _validate(ctx, root, rd, env=kit.fake_cli())
    expect(r, 0, "PASS", "4242", problems=problems, label="cli")
    calls = kit.cli_calls()
    cmds = [c["cli"][0] for c in calls if c["cli"]]
    # one run per category: two categories → two create / submit-thread / complete
    if cmds != ["automation:run:create", "automation:run:submit-thread", "automation:run:complete"] * 2:
        problems.append(f"the CLI's commands: {cmds}")
    if calls:
        create = calls[0]
        a = create["cli"]
        opt = {a[i]: a[i + 1] for i in range(1, len(a) - 1) if a[i].startswith("--")}
        tags = [a[i + 1] for i in range(len(a) - 1) if a[i] == "--tags"]
        rest = rest_runs.get(opt.get("--source"), {})
        if opt.get("--name") != rest.get("name") or opt.get("--source") != rest.get("source") \
                or tags != rest.get("tags"):
            problems.append(f"the run shape differs from the rest path: {opt}, {tags} ↔ {rest.get('name')}, "
                            f"{rest.get('source')}, {rest.get('tags')}")
        rf = sorted((f["name"], f["value"]) for f in (create.get("resources") or {}).get("fields", []))
        if rf != sorted((f["name"], f["value"]) for f in rest.get("fields", [])):
            problems.append(f"the --resources fields differ: {rf}")
        if create.get("version") != "1.5.0":
            problems.append(f"the CLI's version: {create.get('version')}")
    for c in calls:
        rt = c["runtime"]
        if not c["token_set"] or c["token_value_in_args"]:
            problems.append("the token did not go as an environment variable, or it stands in the command line")
        if "TESTMO_TOKEN" not in [rt[i + 1] for i in range(len(rt) - 1) if rt[i] == "-e"]:
            problems.append(f"no `-e TESTMO_TOKEN`: {rt}")
        vols = [rt[i + 1] for i in range(len(rt) - 1) if rt[i] == "-v"]
        if not vols or not all(":ro" in v for v in vols):
            problems.append(f"the volume is not read-only: {vols}")
    # no runtime → FAIL_FATAL
    empty = ctx.workdir / "emptybin"
    empty.mkdir(exist_ok=True)
    r = _validate(ctx, root, rd, env={"PATH": str(empty)})
    res = _answer(root, rd, inst)
    if r.returncode == 0 or res.get("status") != "FAIL_FATAL" or "podman or docker" not in res.get("instructions", ""):
        problems.append(f"without a runtime: rc={r.returncode}, {res.get('status')}, {res.get('instructions')!r}")
    return done(ctx, problems)


@_kit_case
def _all_rounds(ctx, kit):
    """E5/c — every round of the validation is a separate run: both the failed round 1 and round 2 after the fix are uploaded
    (`cycle-01-x · round-01`, `Outcome: superseded by round-02`); a later validation does not upload the already uploaded
    rounds again; `rounds: last` → only the last round."""
    problems = []
    url = kit.start()
    root, _ = _project(ctx)
    inst = "06-testmo-results"
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url))
    _round(root, 1, [("unit", "junit", ROUND.format(1) + "/unit.xml",
                      _junit([("tests.t", "test_a", "failure", "0.1")]))])
    rd2 = _round(root, 2, [("unit", "junit", ROUND.format(2) + "/unit.xml", _junit([("tests.t", "test_a", "passed", "0.1")]))])
    r = _validate(ctx, root, rd2)
    expect(r, 0, "PASS", "2 Testmo run(s) uploaded (2 round(s)", problems=problems, label="two rounds")
    runs = _runs(kit)
    names = [x.get("name") for x in runs]
    if names != ["cycle-01-x · round-01", "cycle-01-x · round-02"]:
        problems.append(f"the runs: {names}")
    else:
        f1 = {f["name"]: f["value"] for f in runs[0].get("fields", [])}
        if f1.get("Outcome") != "superseded by round-02" or f1.get("Round") != "1":
            problems.append(f"round 1's fields: {f1}")
        st = [t["status"] for th in runs[0]["threads"] for a in th["appends"] for t in a]
        if st != ["failure"]:
            problems.append(f"round 1's failed test: {st}")
    rd3 = _round(root, 3, [("unit", "junit", ROUND.format(3) + "/unit.xml", _junit([("tests.t", "test_a", "passed", "0.1")]))])
    _validate(ctx, root, rd3)
    names = [x.get("name") for x in _runs(kit)]
    if names[2:] != ["cycle-01-x · round-03"]:
        problems.append(f"a later validation uploaded the earlier rounds again: {names}")
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url, rounds="last"))
    rd5 = _round(root, 5, [("unit", "junit", ROUND.format(5) + "/unit.xml", _junit([("tests.t", "test_a", "passed", "0.1")]))])
    _round(root, 4, [("unit", "junit", ROUND.format(4) + "/unit.xml", _junit([("tests.t", "test_a", "failure", "0.1")]))])
    _validate(ctx, root, rd5)
    names = [x.get("name") for x in _runs(kit)]
    if names[3:] != ["cycle-01-x · round-05"]:
        problems.append(f"with `rounds: last` it uploaded the earlier round too: {names}")
    return done(ctx, problems)

def _inv_items(root, nums, cat="unit", prefix="U"):
    """The test inventory's `nums` items in the `cat` category folder (the old items' files deleted)."""
    base = root / "docs-generated" / "test-inventory" / cat
    if base.is_dir():
        for f in base.glob("TI-*.md"):
            f.unlink()
    base.mkdir(parents=True, exist_ok=True)
    for n in nums:
        (base / f"TI-{prefix}-{n:04d}.md").write_text(
            f"# TI-{prefix}-{n:04d} — Teszt {n}\n\n- **Környezet:** local\n- **Cél:** a {n}. \"viselkedés\" (it's)\n- **Lépések:**\n"
            f"  1. `pytest test/unit/test_{n}.py::test_{n}`\n  2. a válasz\n- **Elvárt eredmény:** `{n}`\n"
            f"- **Futtató parancs:** `pytest test/unit/test_{n}.py::test_{n}`\n- **Recept:** —\n"
            "- **Utolsó futás:** 2026-11-30 (local)\n- **Forrás-ciklus:** cycle-01\n", encoding="utf-8")


@_kit_case
def _cases(ctx, kit):
    """E6 — `cases` on `after_doc_sync`: the inventory's items into the `Test-inventory / <category>` folder, with
    the steps; a repeated run updates, no duplicate; the case of an item that left the inventory is `alespec-retired`;
    the plan's `TS-NN` scenarios do NOT become cases; 150 items → two batches; `--stopped` → `SKIPPED` without
    a call; `401` → `PASS` with a warning, `fail_on_upload_error` → `FAIL_FATAL`; unknown template →
    `FAIL_FATAL`; with `folder_root` the inventory folder under the parent."""
    problems = []
    url = kit.start()
    kit.conf(token=TOKEN, page_size=2)       # paging runs too
    root, _ = _project(ctx)
    inst = "05-testmo-cases"
    _plan(root, [1, 2, 3])
    _inv_items(root, [1, 2, 3])
    _instance(root, inst, "testmo", run=[("after_doc_sync", 50)], settings=_settings(url, mode="cases"))
    r = _doc_sync_point(ctx, root)
    expect(r, 0, "PASS", "3 created", problems=problems, label="first sync")
    st = kit.state()
    fs = {f["name"]: f for f in st.get("folders", [])}
    if sorted(fs) != ["Test-inventory", "unit"] or fs["unit"].get("parent_id") != fs["Test-inventory"]["id"] \
            or any(c.get("folder_id") != fs["unit"]["id"] for c in st.get("cases", [])):
        problems.append(f"the folders (Test-inventory / unit, without a cycle folder and a TS case): {st.get('folders')}")
    cases = st.get("cases", [])
    if sorted(c["name"] for c in cases) != [f"TI-U-000{i} — Teszt {i}" for i in (1, 2, 3)]:
        problems.append(f"the cases' names: {[c['name'] for c in cases]}")
    c1 = next((c for c in cases if c["name"].startswith("TI-U-0001")), {})
    if len(c1.get("custom_steps", [])) != 2 or c1.get("template_id") != 2:
        problems.append(f"the steps or template of TI-U-0001: {c1.get('custom_steps')}, {c1.get('template_id')}")
    kit.requests(clear=True)
    r = _doc_sync_point(ctx, root)
    expect(r, 0, "PASS", "0 created, 0 updated, 3 unchanged", problems=problems, label="repeated sync")
    if any(x["m"] == "PATCH" for x in kit.requests(clear=True)):
        problems.append("the repeated sync of the unchanged inventory sent a PATCH (a new case version in Testmo)")
    # one item's title changes → only that one is updated
    inv1 = next(root.glob("docs-generated/test-inventory/unit/TI-U-0001.md"))
    inv1.write_text(inv1.read_text(encoding="utf-8").replace("Teszt 1", "Teszt 1b"), encoding="utf-8")
    r = _doc_sync_point(ctx, root)
    expect(r, 0, "PASS", "0 created, 1 updated, 2 unchanged", problems=problems, label="one changed item")
    if len(kit.state().get("cases", [])) != 3:
        problems.append("the repeated run duplicated")
    # TI-U-0003 left the inventory → alespec-retired
    _inv_items(root, [1, 2])
    r = _doc_sync_point(ctx, root)
    expect(r, 0, "PASS", problems=problems, label="TI-U-0003 removed")
    st = kit.state()
    names = {v: k for k, v in st.get("tags", {}).items()}
    c3 = next((c for c in st["cases"] if c["name"].startswith("TI-U-0003")), {})
    if "alespec-retired" not in [names[t] for t in c3.get("tags", [])]:
        problems.append(f"TI-U-0003 did not get the alespec-retired tag: {[names[t] for t in c3.get('tags', [])]}")
    if "No longer in the inventory (`alespec-retired`): TI-U-0003" not in _report(root, CYCLE, inst):
        problems.append("the report does not list the removed TI-U-0003")
    # --stopped → SKIPPED, without a Testmo call
    kit.requests(clear=True)
    _fresh(root, CYCLE, "after_doc_sync")
    r = _run(ctx, root, PLUGINS, "--point", "after_doc_sync", "--cycle-dir", CYCLE, "--stopped", env={TOKEN_NAME: TOKEN})
    expect(r, 0, "SKIPPED", problems=problems, label="--stopped")
    if kit.requests():
        problems.append("on the stop branch a Testmo call happened")
    # folder_root + 150 items → two batches, the inventory folder under the parent
    kit.seed()
    kit.conf(token=TOKEN)
    _inv_items(root, list(range(1, 151)))
    _instance(root, inst, "testmo", run=[("after_doc_sync", 50)],
              settings=_settings(url, mode="cases", folder_root="e2e-T0"))
    r = _doc_sync_point(ctx, root)
    expect(r, 0, "PASS", "150 created", problems=problems, label="150 items")
    st = kit.state()
    if st.get("posts") != [100, 50]:
        problems.append(f"the batches: {st.get('posts')} (expected [100, 50])")
    fs = {f["name"]: f for f in st.get("folders", [])}
    if "e2e-T0" not in fs or fs.get("Test-inventory", {}).get("parent_id") != fs["e2e-T0"]["id"]:
        problems.append(f"the folder_root: {st.get('folders')}")
    # 401 → PASS with a warning; fail_on_upload_error → FAIL_FATAL
    _inv_items(root, [1])
    r = _doc_sync_point(ctx, root, env={TOKEN_NAME: "wrong-token"})
    expect(r, 0, "PASS", "HTTP 401", problems=problems, label="401")
    _instance(root, inst, "testmo", run=[("after_doc_sync", 50)],
              settings=_settings(url, mode="cases", fail_on_upload_error=True))
    r = _doc_sync_point(ctx, root, env={TOKEN_NAME: "wrong-token"})
    if r.returncode == 0 or _answer(root, CYCLE, inst).get("status") != "FAIL_FATAL":
        problems.append(f"401 with fail_on_upload_error: rc={r.returncode}")
    # unknown template → FAIL_FATAL
    _instance(root, inst, "testmo", run=[("after_doc_sync", 50)], settings=_settings(url, mode="cases", template="Nope"))
    r = _doc_sync_point(ctx, root)
    res = _answer(root, CYCLE, inst)
    if r.returncode == 0 or res.get("status") != "FAIL_FATAL" or "template" not in res.get("instructions", ""):
        problems.append(f"unknown template: rc={r.returncode}, {res.get('status')}, {res.get('instructions')!r}")
    return done(ctx, problems)


@_kit_case
def _check_mask(ctx, kit):
    """E7 — `check`: the settings and one reading call; the token's value is nowhere in the output,
    in `result.json` or in the report — not even if the server sends it back in its error message."""
    problems = []
    url = kit.start()
    root, _ = _project(ctx)
    inst = "06-testmo-results"
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url))
    r = _run(ctx, root, PLUGINS, "--check", inst, env={TOKEN_NAME: ""})
    expect(r, 2, TOKEN_NAME, problems=problems, label="--check without token")
    r = _run(ctx, root, PLUGINS, "--check", inst, env={TOKEN_NAME: TOKEN})
    expect(r, 0, "PASS", "t0-project", problems=problems, label="--check")
    reqs = kit.requests(clear=True)
    if [x["m"] for x in reqs] != ["GET"]:
        problems.append(f"the check did not only read: {[(x['m'], x['path']) for x in reqs]}")
    _instance(root, "05-testmo-cases", "testmo", run=[("after_plan_test", 50)],
              settings=_settings(url, mode="cases", template="Nope"))
    r = _run(ctx, root, PLUGINS, "--check", "05-testmo-cases", env={TOKEN_NAME: TOKEN})
    expect(r, 2, "Nope", problems=problems, label="--check unknown template")
    _instance(root, "07-testmo-cli", "testmo", run=[("after_validate", 50)],
              settings=_settings(url, uploader="cli", runtime="docker"))
    empty = ctx.workdir / "emptybin"
    empty.mkdir(exist_ok=True)
    r = _run(ctx, root, PLUGINS, "--check", "07-testmo-cli", env={TOKEN_NAME: TOKEN, "PATH": str(empty)})
    expect(r, 2, "no runtime", problems=problems, label="--check cli without runtime")
    # the server sends the token back in the error message
    kit.conf(token="other-token", leak=True)
    r = _run(ctx, root, PLUGINS, "--check", inst, env={TOKEN_NAME: TOKEN})
    expect(r, 2, "HTTP 401", problems=problems, label="--check 401")
    texts = [r.stdout + r.stderr]
    rd = _round(root, 1, [("unit", "junit", ROUND.format(1) + "/unit.xml",
                           _junit([("t", "test_a", "passed", "0")]))])
    r = _validate(ctx, root, rd)
    expect(r, 0, "PASS", "***", problems=problems, label="run with 401, masked")
    texts.append(r.stdout + r.stderr)
    out = root / rd / "plugins" / "after_validate" / inst
    texts += [p.read_text(encoding="utf-8", errors="replace") for p in out.rglob("*") if p.is_file()]
    if any(TOKEN in t for t in texts):
        problems.append("the token's value is in the output, in result.json or in the report")
    if not (out / "testmo-report.md").is_file() or "***" not in (out / "testmo-report.md").read_text(encoding="utf-8"):
        problems.append("the masked error message is not in the report")
    return done(ctx, problems)


MANUAL = """# Kézi tesztterv — cycle-01-x

**Státusz:** Megvalósult
**Mód:** tasks.md = Kész

## 1. Környezet és indítás

| Komponens | Port | Health végpont | Indítás | Leállítás |
|---|---|---|---|---|
| api | 8080 | `/health` | `./mvnw spring-boot:run` | `Ctrl+C` |
| e2e-csomag (Playwright) | — | — | `cd e2e && npm ci` | — |

## 4. Kézi tesztcsoportok

{groups}
### Nem kézzel tesztelhető

| DoD-NN | Miért nem tesztelhető kézzel | Mi fedi |
|---|---|---|
| DoD-09 | belső | unit |

## 5. Lefedettség
"""

TG_BLOCK = """### TG-{n:02d} — Kézi csoport {n}  (DoD-01 · TS-{n:02d} · TI-U-0001)

**Mit tesztelünk:** a {n}. kézi viselkedés (it's "quoted")
**Előfeltétel:** az api fut

| # | Lépések | Hívás / művelet | Elvárt eredmény |
|---|---|---|---|
| 1 | lekérés {n} | `curl -s http://localhost:8080/health` | `200`, `UP` |

```http
GET http://localhost:8080/health
```

```http
POST http://localhost:8080/extra
```

**Takarítás:** nincs
**Automatikusan fedi:** `HealthTest#up`

"""


def _manual(root, nums):
    (root / CYCLE).mkdir(parents=True, exist_ok=True)
    (root / CYCLE / "manual-test-plan.md").write_text(
        MANUAL.format(groups="".join(TG_BLOCK.format(n=n) for n in nums)), encoding="utf-8")


def _manual_point(ctx, root):
    return _run(ctx, root, PLUGINS, "--point", "after_manual_test_plan", "--cycle-dir", CYCLE,
                env={TOKEN_NAME: TOKEN})


@_kit_case
def _manual_cases(ctx, kit):
    """E7 — `cases` on `after_manual_test_plan`: the manual plan's `TG-NN` groups as manual cases in the
    `manual` subfolder of the cycle's folder (the step, the `curl` and the expected; in the description only the
    environment row the prerequisite names, only the `.http` block no step's `curl` holds, the automatically covered
    test, no plan status; tags `alespec-manual`, `tg-nn`, `from-ts-nn`, `ti-…`, without a bare `ts-nn`);
    every call is a new run (`run-NN`), a repeated run updates; a removed `TG` → `alespec-retired`; the
    sync of the `TS` cases does not see the `TG` cases; without a manual plan `SKIPPED`."""
    problems = []
    url = kit.start()
    kit.conf(token=TOKEN)
    root, _ = _project(ctx)
    inst = "05-testmo-cases"
    _plan(root, [1, 2])
    _instance(root, inst, "testmo", run=[("after_manual_test_plan", 50), ("after_doc_sync", 50)],
              settings=_settings(url, mode="cases"))
    r = _manual_point(ctx, root)
    expect(r, 0, "SKIPPED", problems=problems, label="without a manual plan")
    _manual(root, [1, 2])
    r = _manual_point(ctx, root)
    expect(r, 0, "PASS", "2 created", "/ manual", problems=problems, label="the manual cases")
    st = kit.state()
    fs = {f["name"]: f for f in st.get("folders", [])}
    if fs.get("manual", {}).get("parent_id") != fs.get("cycle-01-x", {}).get("id"):
        problems.append(f"the manual subfolder: {st.get('folders')}")
    names = {v: k for k, v in st.get("tags", {}).items()}
    g1 = next((c for c in st.get("cases", []) if c["name"].startswith("TG-01")), {})
    tags = sorted(names[t] for t in g1.get("tags", []))
    if tags != ["alespec", "alespec-manual", "cycle-01", "dod-01", "from-ts-01", "tg-01", "ti-u-0001"]:
        problems.append(f"TG-01's tags: {tags}")
    step = (g1.get("custom_steps") or [{}])[0]
    if "lekérés 1" not in step.get("text1", "") or "curl -s http://localhost:8080/health" not in step.get("text1", "") \
            or "UP" not in step.get("text3", ""):
        problems.append(f"TG-01's step: {step}")
    desc = g1.get("custom_description", "")
    for want in ("a 1. kézi viselkedés", "./mvnw spring-boot:run", "POST http://localhost:8080/extra",
                 "Automatically covered by:", "HealthTest#up", "DoD-01, TS-01"):
        if want not in desc:
            problems.append(f"missing from TG-01's description: {want!r}")
    # what the tester does not need: the plan's status, the environment row the group does not name, the
    # `.http` block whose request a step's `curl` already holds
    for unwanted in ("Megvalósult", "npm ci", "GET http://localhost:8080/health"):
        if unwanted in desc:
            problems.append(f"TG-01's description holds what it should not: {unwanted!r}")
    if "`" in desc or any("`" in st.get("text1", "") + st.get("text3", "") for st in g1.get("custom_steps") or []):
        problems.append("a raw backtick remained in TG-01's description or steps (code must be <code>)")
    if "<code>./mvnw spring-boot:run</code>" not in desc:
        problems.append(f"the environment's start command does not stand as code: {desc!r}")
    if not (root / CYCLE / "plugins" / "after_manual_test_plan" / "run-01").is_dir():
        problems.append("no run-01 folder")
    # again: a new run, an update; TG-02 goes away → retired
    _manual(root, [1])
    r = _manual_point(ctx, root)
    expect(r, 0, "PASS", "0 created, 0 updated, 1 unchanged, 1 retired", problems=problems, label="rerun")
    if not (root / CYCLE / "plugins" / "after_manual_test_plan" / "run-02").is_dir():
        problems.append("the rerun did not get a run-02 folder")
    # the TS-NN scenarios do not become cases: only the two TG cases exist
    if len(kit.state().get("cases", [])) != 2:
        problems.append(f"the number of cases: {len(kit.state().get('cases', []))} (expected 2)")
    return done(ctx, problems)


INV_UNIT = """# TI-U-0001 — Az egészség-végpont UP-ot ad

- **Környezet:** local
- **Cél:** a `/health` végpont `UP` állapotot ad
- **Lépések:**
  1. `python3 -m pytest test/unit/test_health.py::test_up -q`
  2. a válasz `status` mezője
- **Elvárt eredmény:** `UP`
- **Futtató parancs:** `python3 -m pytest test/unit/test_health.py::test_up -q`
- **Recept:** —
- **Utolsó futás:** 2026-11-30 (local)
- **Forrás-ciklus:** cycle-01
"""
INV_RETIRED = """# TI-U-0002 — Régi teszt — **Kivezetve**

- **Kivezetve:** cycle-02 (a végpont megszűnt)
- **Forrás-ciklus:** cycle-01
"""
INV_MANUAL = """# TI-M-0001 — Kiadás előtt a nyitólap betölt

- **Környezet:** remote
- **Cél:** a kiadott verzió nyitólapja hiba nélkül betölt
- **Lépések:**
  1. a böngészőben `https://app.example.local/` megnyitása → a fejlécben a verziószám
- **Elvárt eredmény:** a nyitólap betölt, a verziószám az új kiadásé
- **Utolsó futás:** 2026-11-30 (remote)
- **Forrás-ciklus:** cycle-01
- **Forrás-csoport:** TG-01
"""


def _inventory_file(root):
    (root / "test" / "unit").mkdir(parents=True, exist_ok=True)
    (root / "test" / "unit" / "test_health.py").write_text("def test_up():\n    assert True\n", encoding="utf-8")
    base = root / "docs-generated" / "test-inventory"
    for rel, body in (("unit/TI-U-0001.md", INV_UNIT), ("unit/TI-U-0002.md", INV_RETIRED),
                      ("manual/TI-M-0001.md", INV_MANUAL)):
        (base / rel).parent.mkdir(parents=True, exist_ok=True)
        (base / rel).write_text(body, encoding="utf-8")


def _doc_sync_point(ctx, root, env=None):
    _fresh(root, CYCLE, "after_doc_sync")
    return _run(ctx, root, PLUGINS, "--point", "after_doc_sync", "--cycle-dir", CYCLE,
                env=dict({TOKEN_NAME: TOKEN}, **(env or {})))


@_kit_case
def _inventory(ctx, kit):
    """E8 — the test inventory (`TI-<PREFIX>-NNNN`) in the `Test-inventory` folder, with one subfolder per category
    (`unit`, the manual `manual` too). Before the inventory `results` uploads but does not link (the report says so, the runs'
    ids in `testmo-runs.json`); `after_doc_sync` creates the cases (one case per `TI`, by the
    `ti-…` tag, with the steps and the runner command; the `Kivezetve` item is `alespec-retired`, its
    name without the marker), links the last validation round's result to `TI-U-0001` afterwards (by the runner command's
    selector and the file), and the manual case of `TI-M-0001`'s source group (`TG-01`) gets the `alespec-promoted`
    and `ti-m-0001` tags (`TG-02` does not); run again it updates, does not duplicate; the next validation
    already links at upload."""
    problems = []
    url = kit.start()
    kit.conf(token=TOKEN)
    root, _ = _project(ctx)
    _plan(root, [1])
    inst = "05-testmo-cases"
    _instance(root, inst, "testmo", run=[("after_manual_test_plan", 50), ("after_doc_sync", 50)],
              settings=_settings(url, mode="cases"))
    _instance(root, "06-testmo-results", "testmo", run=[("after_validate", 50)], settings=_settings(url))
    (root / "test" / "unit").mkdir(parents=True, exist_ok=True)
    (root / "test" / "unit" / "test_health.py").write_text("def test_up():\n    assert True\n", encoding="utf-8")
    junit = _junit([("test.unit.test_health", "test_up", "passed", "0"),
                    ("test.unit.test_other", "test_up", "passed", "0")])
    rd = _round(root, 1, [("unit", "junit", ROUND.format(1) + "/unit.xml", junit)])
    r = _validate(ctx, root, rd)
    expect(r, 0, "PASS", problems=problems, label="results before the inventory")
    if "No test inventory yet" not in _report(root, rd, "06-testmo-results"):
        problems.append("before the inventory the report does not say that the linking waits for the doc-sync")
    if not (root / rd / "plugins" / "after_validate" / "06-testmo-results" / "testmo-runs.json").is_file():
        problems.append("no testmo-runs.json")
    _manual(root, [1, 2])
    expect(_manual_point(ctx, root), 0, "PASS", "2 created", problems=problems, label="the manual cases")
    _inventory_file(root)
    r = _doc_sync_point(ctx, root)
    expect(r, 0, "PASS", "3 created", "1 linked to the last validation round", "1 manual group(s) promoted",
           problems=problems, label="after_doc_sync")
    st = kit.state()
    fs = {(f["name"], f.get("parent_id")): f for f in st.get("folders", [])}
    inv = next((f for (n, p), f in fs.items() if n == "Test-inventory"), {})
    unit = next((f for (n, p), f in fs.items() if n == "unit" and p == inv.get("id")), {})
    manual_inv = next((f for (n, p), f in fs.items() if n == "manual" and p == inv.get("id")), {})
    if not inv or inv.get("parent_id") or not unit or not manual_inv:
        problems.append(f"the Test-inventory / unit, manual folders: {st.get('folders')}")
    names = {v: k for k, v in st.get("tags", {}).items()}
    cases = st.get("cases", [])
    t1 = next((c for c in cases if c["name"].startswith("TI-U-0001")), {})
    t2 = next((c for c in cases if c["name"].startswith("TI-U-0002")), {})
    m1 = next((c for c in cases if c["name"].startswith("TI-M-0001")), {})
    tags1 = sorted(names[t] for t in t1.get("tags", []))
    if tags1 != ["alespec", "alespec-inventory", "cycle-01", "ti-u-0001", "unit"]:
        problems.append(f"TI-U-0001's tags: {tags1}")
    if t1.get("folder_id") != unit.get("id") or m1.get("folder_id") != manual_inv.get("id"):
        problems.append("the TI cases are not in their category's folder")
    if "alespec-retired" not in [names[t] for t in t2.get("tags", [])]:
        problems.append(f"the retired TI-U-0002 is not alespec-retired: {[names[t] for t in t2.get('tags', [])]}")
    if t2.get("name") != "TI-U-0002 — Régi teszt":
        problems.append(f"the retired case's name: {t2.get('name')!r}")
    steps = t1.get("custom_steps") or []
    if len(steps) != 2 or "UP" not in steps[-1].get("text3", ""):
        problems.append(f"TI-U-0001's steps: {steps}")
    if "<code>python3 -m pytest test/unit/test_health.py::test_up -q</code>" not in t1.get("custom_description", ""):
        problems.append(f"TI-U-0001's description: {t1.get('custom_description')!r}")
    if len(t1.get("links") or []) != 1:
        problems.append(f"TI-U-0001's later linking (only its own file's test): {t1.get('links')}")
    g1 = next((c for c in cases if c["name"].startswith("TG-01")), {})
    g2 = next((c for c in cases if c["name"].startswith("TG-02")), {})
    if not {"alespec-promoted", "ti-m-0001"} <= {names[t] for t in g1.get("tags", [])} \
            or "alespec-promoted" in {names[t] for t in g2.get("tags", [])}:
        problems.append(f"the promotion's marking: TG-01 {[names[t] for t in g1.get('tags', [])]}, "
                        f"TG-02 {[names[t] for t in g2.get('tags', [])]}")
    # again: it updates, does not duplicate, the link stays
    r = _doc_sync_point(ctx, root)
    expect(r, 0, "PASS", "0 created, 0 updated, 3 unchanged", problems=problems, label="repeated after_doc_sync")
    st = kit.state()
    if len([c for c in st.get("cases", []) if c["name"].startswith("TI-")]) != 3:
        problems.append("the repeated after_doc_sync created a duplicate TI case")
    # the next validation already links at upload
    rd2 = _round(root, 2, [("unit", "junit", ROUND.format(2) + "/unit.xml", junit)])
    r = _validate(ctx, root, rd2)
    expect(r, 0, "PASS", problems=problems, label="results with the inventory")
    if "- TI-U-0001 (case" not in _report(root, rd2, "06-testmo-results"):
        problems.append("with the inventory the upload does not link to TI-U-0001")
    return done(ctx, problems)


@_kit_case
def _inventory_link_kinds(ctx, kit):
    """E8/b — the harder cases of inventory linking: a run command selecting a whole class (`-Dtest=QuoteServiceTest`)
    links every test of the class; a selector that matches no test of the item's file is a warning, never silent;
    an item in the per-step form links by its steps' test names (`s1`, `s2`, not `s3`), each step with its own
    expected result and test names in the case; the Maven IT item (`-Dit.test=HealthIT#ok -Dtest=NONE`) links to
    its own test (`NONE` is not a test name), a test of a nested (`@Nested`) class
    (`HealthIT$NoServer#quiet`, JUnit `classname` `com.x.HealthIT$NoServer`) to the outer class's file; two E2E items from the same script, without a selector,
    each only to the test named in its text (`TS-01` and `TS-02` respectively); a single item on the script to every
    test of the file (its text does not list them all)."""
    problems = []
    url = kit.start()
    kit.conf(token=TOKEN)
    root, _ = _project(ctx)
    _plan(root, [1])
    (root / "src" / "test" / "java" / "com" / "x").mkdir(parents=True)
    for cls in ("HealthIT", "QuoteServiceTest", "OtherTest", "StepIT"):
        (root / "src" / "test" / "java" / "com" / "x" / f"{cls}.java").write_text(f"class {cls} {{}}\n", encoding="utf-8")
    (root / "test" / "e2e").mkdir(parents=True)
    (root / "test" / "e2e" / "run.sh").write_text("true\n", encoding="utf-8")
    base = root / "docs-generated" / "test-inventory" / "integration"
    base.mkdir(parents=True)
    item = ("# {ti} — {title}\n\n- **Környezet:** local\n- **Cél:** {goal}\n- **Lépések:**\n  1. `{cmd}`\n"
            "- **Elvárt eredmény:** {exp}\n- **Futtató parancs:** `{cmd}`\n- **Recept:** —\n"
            "- **Utolsó futás:** 2026-11-30 (local)\n- **Forrás-ciklus:** cycle-01\n")
    for ti, title, goal, cmd, exp in (
            ("TI-I-0001", "ok", "a health ok", "./mvnw -B verify -Dit.test=HealthIT#ok -Dtest=NONE", "zöld"),
            ("TI-I-0002", "E2E egy", "a szkript első forgatókönyve", "bash test/e2e/run.sh", "a `TS-01` eset zöld"),
            ("TI-I-0003", "E2E kettő", "a szkript második forgatókönyve", "bash test/e2e/run.sh", "a `TS-02` eset zöld"),
            ("TI-I-0004", "beágyazott", "a @Nested osztály tesztje",
             "./mvnw -B verify -Dit.test='HealthIT$NoServer#quiet' -Dtest=NONE", "zöld"),
            ("TI-I-0005", "osztály", "egy egész tesztosztály", "./mvnw -B test -Dtest=QuoteServiceTest "
             "src/test/java/com/x/QuoteServiceTest.java", "zöld"),
            ("TI-I-0006", "rossz szűrő", "a szűrő nem illik", "./mvnw -B test -Dtest=WrongNameTest "
             "src/test/java/com/x/OtherTest.java", "zöld")):
        (base / f"{ti}.md").write_text(item.format(ti=ti, title=title, goal=goal, cmd=cmd, exp=exp), encoding="utf-8")
    # the per-step form: the test names of the steps select, not the class selector of the run command
    (base / "TI-I-0007.md").write_text(
        "# TI-I-0007 — lépésenként\n\n- **Környezet:** local\n- **Cél:** lépésenkénti elvárás\n- **Lépések:**\n"
        "  1. `GET /a`\n     - **Elvárt eredmény:** `200`\n     - **Ellenőrző tesztek:** `s1`\n"
        "  2. `GET /b`\n     - **Elvárt eredmény:** `404`\n     - **Ellenőrző tesztek:** `s2`\n"
        "- **Futtató parancs:** `./mvnw -B verify -Dit.test=StepIT src/test/java/com/x/StepIT.java`\n- **Recept:** —\n"
        "- **Utolsó futás:** 2026-11-30 (local)\n- **Forrás-ciklus:** cycle-01\n", encoding="utf-8")
    _instance(root, "05-testmo-cases", "testmo", run=[("after_doc_sync", 50)], settings=_settings(url, mode="cases"))
    _instance(root, "06-testmo-results", "testmo", run=[("after_validate", 50)], settings=_settings(url))
    expect(_doc_sync_point(ctx, root), 0, "PASS", "7 created", problems=problems, label="the inventory")
    t7 = next((c for c in kit.state().get("cases", []) if c["name"].startswith("TI-I-0007")), {})
    s7 = t7.get("custom_steps") or []
    if len(s7) != 2 or "200" not in s7[0].get("text3", "") or "404" not in s7[1].get("text3", "") \
            or "<code>s1</code>" not in s7[0].get("text1", "") or "<code>s2</code>" not in s7[1].get("text1", ""):
        problems.append(f"TI-I-0007's per-step expectations and tests: {s7}")
    junit = _junit([("com.x.HealthIT", "ok", "passed", "0"), ("run", "TS-01", "passed", "0"),
                    ("run", "TS-02", "passed", "0"), ("com.x.HealthIT$NoServer", "quiet", "passed", "0"),
                    ("com.x.QuoteServiceTest", "quoteA", "passed", "0"), ("com.x.QuoteServiceTest", "quoteB", "passed", "0"),
                    ("com.x.OtherTest", "other", "passed", "0"),
                    ("com.x.StepIT", "s1", "passed", "0"), ("com.x.StepIT", "s2", "passed", "0"),
                    ("com.x.StepIT", "s3", "passed", "0")])
    rd = _round(root, 1, [("integration", "junit", ROUND.format(1) + "/it.xml", junit)])
    expect(_validate(ctx, root, rd), 0, "PASS", problems=problems, label="results")
    cases = {c["name"].split(" ")[0]: c for c in kit.state().get("cases", [])}
    keys = kit.state().get("keys", {})
    by_key = {v: k for k, v in keys.items()} if isinstance(keys, dict) else {}
    want = {"TI-I-0001": 1, "TI-I-0002": 1, "TI-I-0003": 1, "TI-I-0004": 1, "TI-I-0005": 2, "TI-I-0006": 0,
            "TI-I-0007": 2}
    counts = {ti: len(cases.get(ti, {}).get("links") or []) for ti in want}
    if counts != want:
        problems.append(f"the number of links per item: {counts} — {_report(root, rd, '06-testmo-results')[-600:]}")
    if "TI-I-0006: 1 test(s) of its file ran, none matches" not in _report(root, rd, "06-testmo-results"):
        problems.append("an item whose selector matches nothing was skipped silently (no warning)")
    l2, l3 = (cases.get("TI-I-0002", {}).get("links") or [None])[0], (cases.get("TI-I-0003", {}).get("links") or [None])[0]
    if l2 is not None and l2 == l3:
        problems.append("the two E2E items linked to the same test")
    # a single item on the script (its text names only the first and the last test): every test of the file is its own
    (base / "TI-I-0003.md").unlink()
    (base / "TI-I-0002.md").write_text(item.format(ti="TI-I-0002", title="E2E", goal="a szkript", cmd="bash test/e2e/run.sh",
                                                   exp="a `TS-01` … `TS-02` esetek zöldek"), encoding="utf-8")
    kit.seed()
    kit.conf(token=TOKEN)
    expect(_doc_sync_point(ctx, root), 0, "PASS", problems=problems, label="one E2E item")
    rd2 = _round(root, 2, [("integration", "junit", ROUND.format(2) + "/it.xml",
                            _junit([("run", "TS-01", "passed", "0"), ("run", "TS-02", "passed", "0"),
                                    ("run", "TS-03", "passed", "0")]))])
    expect(_validate(ctx, root, rd2), 0, "PASS", problems=problems, label="results, one E2E item")
    one = next((c for c in kit.state().get("cases", []) if c["name"].startswith("TI-I-0002")), {})
    if len(one.get("links") or []) != 3:
        problems.append(f"the single E2E item's links (expected 3): {one.get('links')}")
    return done(ctx, problems)



QF_CYCLE = "specs/cycle-02.1_bugfix_quick-flow_fix-rounding"
QF_ROUND = QF_CYCLE + "/test-report/validate/round-{:02d}"


@_kit_case
def _quick_flow_cases(ctx, kit):
    """E9 — a quick-flow cycle (here a bugfix quick-flow) adds nothing to the test inventory: the run is named after
    the FULL cycle folder (`cycle-02.1_bugfix_quick-flow_fix-rounding · round-01`, its tag too), and every uploaded
    test that no TI-… case links gets a case in `cycles / <cycle folder> / automated`, linked to the test; a second
    validation round finds the cases again (no second case) and links its own results. A full-flow cycle gets no
    `automated` folder."""
    problems = []
    url = kit.start()
    kit.conf(token=TOKEN)
    root, _ = _project(ctx)
    _instance(root, "06-testmo-results", "testmo", run=[("after_validate", 50)],
              settings=_settings(url, folder_root="pricing-service"))
    (root / QF_CYCLE).mkdir(parents=True, exist_ok=True)
    (root / QF_CYCLE / "spec-plan.md").write_text(
        "# Cycle 02.1: Fix rounding\n\n## Goal and behavior\n\nPrices round half up to two decimals.\n\n"
        "## Testing strategy\n\n- **[local] Rounding (DoD-01):** run `mvn -q -Dtest=PriceTest#rounds_half_up test`. "
        "The price 1.005 becomes 1.01.\n", encoding="utf-8")
    for n in (1, 2):
        rd = QF_ROUND.format(n)
        (root / rd).mkdir(parents=True, exist_ok=True)
        (root / rd / "unit.xml").write_text(_junit([("com.x.PriceTest", "rounds_half_up", "passed", "0.1"),
                                                    ("com.x.PriceTest", "keeps_currency", "passed", "0.1")]),
                                            encoding="utf-8")
        (root / rd / "results.json").write_text(json.dumps({"commit": "abc1234", "dirty": False, "results": [
            {"kategoria": "unit", "formatum": "junit", "eredmeny": rd + "/unit.xml", "status": "PASS"}]}),
            encoding="utf-8")
        expect(_validate(ctx, root, rd), 0, "PASS", problems=problems, label=f"quick-flow round {n}")
    names = [r.get("name") for r in _runs(kit)]
    if names != ["cycle-02.1_bugfix_quick-flow_fix-rounding · round-01",
                 "cycle-02.1_bugfix_quick-flow_fix-rounding · round-02"]:
        problems.append(f"the runs' names (the full cycle folder): {names}")
    if any("cycle-02.1_bugfix_quick-flow_fix-rounding" not in r.get("tags", []) for r in _runs(kit)):
        problems.append(f"the runs' tags (the full cycle folder): {[r.get('tags') for r in _runs(kit)]}")
    fs = {f["name"]: f for f in kit.state().get("folders", [])}
    auto, cyc = fs.get("automated", {}), fs.get("cycle-02.1_bugfix_quick-flow_fix-rounding", {})
    if not auto or auto.get("parent_id") != cyc.get("id") or fs.get("cycles", {}).get("parent_id") != \
            fs.get("pricing-service", {}).get("id"):
        problems.append(f"the folder `pricing-service / cycles / <cycle> / automated`: {sorted(fs)}")
    cases = [c for c in kit.state().get("cases", []) if c.get("folder_id") == auto.get("id")]
    if sorted(c["name"] for c in cases) != ["com.x.PriceTest.keeps_currency", "com.x.PriceTest.rounds_half_up"]:
        problems.append(f"the cases of the cycle's own tests (one per test, no second case): {[c['name'] for c in cases]}")
    if any(len(c.get("links") or []) != 1 for c in cases):
        problems.append(f"every case links its test (the same automation case across rounds): "
                        f"{[(c['name'], c.get('links')) for c in cases]}")
    if "automated" not in _report(root, QF_ROUND.format(2), "06-testmo-results"):
        problems.append("the report does not name the `automated` folder")
    # the case's content from `spec-plan.md` (adam-demo: the case held only its name and tags): the goal, the strategy
    # line, the step with the run command and the expected result, the `dod-nn` tag
    half = next((c for c in cases if c["name"].endswith("rounds_half_up")), {})
    desc = half.get("custom_description", "")
    step = (half.get("custom_steps") or [{}])[0]
    if "round half up" not in desc or "Rounding (DoD-01)" not in desc or "fix-rounding" not in desc:
        problems.append(f"the description of the cycle's own case: {desc!r}")
    if "PriceTest#rounds_half_up" not in step.get("text1", "") or "1.01" not in step.get("text3", ""):
        problems.append(f"the step of the cycle's own case: {step!r}")
    tag_names = {v: k for k, v in kit.state().get("tags", {}).items()}
    if "dod-01" not in [tag_names.get(t) for t in half.get("tags", [])]:
        problems.append(f"the DoD tag of the cycle's own case: {half.get('tags')}")
    return done(ctx, problems)

CASES = [("testmo/shape", _shape), ("testmo/results-rest", _results_rest), ("testmo/results-cli", _results_cli),
         ("testmo/all-rounds", _all_rounds), ("testmo/cases", _cases), ("testmo/check-mask", _check_mask),
         ("testmo/manual-cases", _manual_cases), ("testmo/inventory", _inventory),
         ("testmo/inventory-link-kinds", _inventory_link_kinds), ("testmo/quick-flow-cases", _quick_flow_cases)]
