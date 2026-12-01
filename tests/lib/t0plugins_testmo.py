"""T0/scripts — a `testmo` gyári plugin, token és Testmo nélkül (a minta: `tests/lib/t0plugins_sonar.py`).

Egy csonk Testmo-szerver (helyi HTTP, a teszt indítja) a mért API-alakkal: mappák, esetek (a
címkék kisbetűsítve, `expands`, lapozás, kötegkorlát 100, a `PATCH` teljes cseréje, az
`automation_links`), automation run, thread, append, complete, a futás tesztjei. Minden kérés a
`requests.jsonl`-be kerül (a módszer, az út, a törzs, és hogy a Bearer-token egyezett-e — a token
értéke nem). A `cli` úthoz egy hamis `podman`: a kapott kapcsolókat, a `--resources` JSON-t és a
`TESTMO_TOKEN` jelenlétét naplózza, a `run:create`-re egy futás-azonosítót ír.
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
                    x = dict(x, id=nid(st, "case"), tags=tag_ids(st, x.get("tags", [])), links=[])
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
                                x[k] = v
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
"""Hamis podman: a `npx … @testmo/testmo-cli@<v> <parancs>` hívást naplózza, a run:create-re egy azonosítót ír."""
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
    """Egy eset kellékei: a csonk Testmo, a hamis futtató, a takarítás."""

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
        raise RuntimeError("a csonk Testmo nem indult el")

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


# ── a kellékek ────────────────────────────────────────────────────────────────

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
    """A kör mappája a `results.json`-nal; entries: [(kategoria, formatum, eredmeny-út vagy None, junit-szöveg)]."""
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
    """A pont állapota (`plugin-run.json`) törölve: a pont újra fut (mint egy új fázis-futás)."""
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


def _answer(root, rel, inst):
    try:
        return _result(root, f"{rel}/plugins/{'after_validate' if 'round-' in rel else 'after_plan_test'}/{inst}/result.json")
    except (OSError, ValueError):
        return {}


def _report(root, rel, inst):
    point = "after_validate" if "round-" in rel else "after_plan_test"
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


# ── az esetek ─────────────────────────────────────────────────────────────────

def _shape(ctx):
    """E1 — `plugin_loader.py validate` és `selftest` zöld a `testmo` kódra (a hiányzó `mode` a
    selftestben figyelmeztetés, nem bukás)."""
    problems = []
    r = _run(ctx, ctx.workdir, PLUGINS, "validate", str(PLUGINS / "testmo"), script="plugin_loader.py")
    expect(r, 0, "`testmo` (command,", problems=problems, label="validate")
    r = _run(ctx, ctx.workdir, PLUGINS, "selftest", str(PLUGINS / "testmo"), script="plugin_loader.py")
    expect(r, 0, "mode", problems=problems, label="selftest")
    return done(ctx, problems)


@_kit_case
def _results_rest(ctx, kit):
    """E3 — `results`, `rest` úton, csonk szerverrel."""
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
    expect(r, 0, "PASS", problems=problems, label="két junit kategória")
    runs = _runs(kit)
    # B: kategóriánként egy futás, a kategória a forrás (a `source_prefix` elé kerül)
    by_src = {x.get("source"): x for x in runs}
    if sorted(by_src) != ["app-api", "app-unit"]:
        problems.append(f"a futások forrásai (kategóriánként egy): {sorted(by_src)}")
    for run in runs:
        if run.get("name") != "cycle-01 · round-02":
            problems.append(f"a futás neve: {run.get('name')!r}")
        cats = [f["value"] for th in run["threads"] for f in th["fields"] if f["name"] == "Category"]
        if len(cats) != 1 or "app-" + cats[0] != run.get("source"):
            problems.append(f"a futás szálai ({run.get('source')}): {cats}")
        if run.get("timing") != {"measure_elapsed": True}:
            problems.append(f"a futás lezárása az idő mérésével: {run.get('timing')}")
        for t in ("alespec", "cycle-01", "feature-cycle-01-x", "team-a"):
            if t not in run.get("tags", []):
                problems.append(f"a címkék közt nincs {t!r}: {run.get('tags')}")
        fields = {f["name"]: f["value"] for f in run.get("fields", [])}
        for k, v in (("Cycle", "cycle-01-x"), ("Round", "2"), ("Commit", "abc1234"), ("Dirty", "false"),
                     ("Outcome", "closed")):
            if fields.get(k) != v:
                problems.append(f"a {k} mező: {fields.get(k)!r} (várt {v!r})")
        if not run.get("completed") or not all(th["completed"] for th in run["threads"]):
            problems.append("a futás vagy egy thread nincs lezárva")
    unit_th = next((th for th in by_src.get("app-unit", {}).get("threads", [])), {})
    if (unit_th.get("timing") or {}).get("elapsed_computed") != 1500000:
        problems.append(f"a unit szál ideje (a tesztek összege, µs): {unit_th.get('timing')}")
    tests = [t for run in runs for th in run["threads"] for a in th["appends"] for t in a]
    st = {t["name"]: t["status"] for t in tests}
    if st != {"test_one": "passed", "test_two": "failure", "test_get": "passed", "test_skip": "skipped"}:
        problems.append(f"a tesztek: {st}")
    one = next((t for t in tests if t["name"] == "test_one"), {})
    if one.get("elapsed") != 500000 or one.get("folder") != "tests.test_a" or len(one.get("key", "")) != 64:
        problems.append(f"a teszt-tétel alakja: {one}")
    two = next((t for t in tests if t["name"] == "test_two"), {})
    if not any(f.get("type") == 4 and "boom" in f.get("value", "") for f in two.get("fields", [])):
        problems.append(f"a hiba szövege nincs a tételben: {two.get('fields')}")
    res = _answer(root, rd, inst)
    if "/automation/runs/view/1" not in res.get("message", ""):
        problems.append(f"a válaszban nincs a futás URL-je: {res.get('message')!r}")
    if not all(x["auth_ok"] for x in kit.requests()):
        problems.append("egy kérés nem a Bearer-tokennel ment")

    # --stopped → `· STOPPED`; hiányzó junit fájl → figyelmeztetés; milestone; PR
    kit.seed(milestones=[{"id": 7, "name": "R1"}])
    rd3 = _round(root, 3, [("unit", "junit", ROUND.format(3) + "/unit.xml", unit),
                           ("api", "junit", ROUND.format(3) + "/missing.xml", None)])
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url, milestone="R1"))
    r = _validate(ctx, root, rd3, stopped=True,
                  env={"AS_PR_ID": "17", "GITHUB_REPOSITORY": "org/app", "GITHUB_RUN_ID": "99"})
    expect(r, 0, "PASS", problems=problems, label="--stopped, PR, milestone")
    run = (_runs(kit) or [{}])[-1]
    if run.get("name") != "cycle-01 · round-03 · pr · STOPPED":
        problems.append(f"a megállás-ág futásának neve: {run.get('name')!r}")
    if run.get("milestone_id") != 7:
        problems.append(f"a milestone_id: {run.get('milestone_id')!r}")
    links = {l["name"]: l["url"] for l in run.get("links", [])}
    if links.get("Pull request") != "https://github.com/org/app/pull/17" or "CI run" not in links:
        problems.append(f"a linkek: {links}")
    if "missing.xml is missing" not in _report(root, rd3, inst):
        problems.append("a hiányzó junit fájl nem figyelmeztetés a riportban")
    # hiányzó milestone
    kit.seed()
    rd4 = _round(root, 4, [("unit", "junit", ROUND.format(4) + "/unit.xml", unit)])
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url, milestone="nope"))
    r = _validate(ctx, root, rd4)
    expect(r, 0, "PASS", problems=problems, label="hiányzó milestone")
    if "milestone `nope` does not exist" not in _report(root, rd4, inst):
        problems.append("a hiányzó milestone nem figyelmeztetés")
    # 600 teszt → három köteg
    kit.seed()
    big = _junit([("tests.big", f"test_{i}", "passed", "0") for i in range(600)])
    rd5 = _round(root, 5, [("unit", "junit", ROUND.format(5) + "/unit.xml", big)])
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url))
    r = _validate(ctx, root, rd5)
    expect(r, 0, "PASS", problems=problems, label="600 teszt")
    sizes = [len(a) for th in (_runs(kit) or [{"threads": []}])[-1]["threads"] for a in th["appends"]]
    if sizes != [250, 250, 100]:
        problems.append(f"a kötegek: {sizes} (várt [250, 250, 100])")
    # egy junit sincs → SKIPPED
    rd6 = _round(root, 6, [("lint", "text", ROUND.format(6) + "/lint.txt", "ok")])
    r = _validate(ctx, root, rd6)
    expect(r, 0, "SKIPPED", problems=problems, label="nincs junit")
    # only_in_ci helyben → SKIPPED, Testmo-hívás nélkül
    kit.requests(clear=True)
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url, only_in_ci=True))
    r = _validate(ctx, root, rd5)
    expect(r, 0, "SKIPPED", problems=problems, label="only_in_ci")
    # 401 → PASS figyelmeztetéssel; fail_on_upload_error → FAIL_FATAL
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url))
    r = _validate(ctx, root, rd5, env={TOKEN_NAME: "wrong-token"})
    expect(r, 0, "PASS", "HTTP 401", problems=problems, label="401")
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url, fail_on_upload_error=True))
    r = _validate(ctx, root, rd5, env={TOKEN_NAME: "wrong-token"})
    if r.returncode == 0 or _answer(root, rd5, inst).get("status") != "FAIL_FATAL":
        problems.append(f"401 fail_on_upload_error mellett: rc={r.returncode}, {_answer(root, rd5, inst).get('status')}")
    # elérhetetlen szerver → PASS figyelmeztetéssel
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings("http://127.0.0.1:9"))
    r = _validate(ctx, root, rd5)
    expect(r, 0, "PASS", "unreachable", problems=problems, label="elérhetetlen szerver")
    # hiányzó beállítás és token → FAIL_FATAL az instructions-szel
    for label, s, env in (("instance", _settings(""), {}), ("project_id", _settings(url, project_id="x"), {}),
                          ("token", _settings(url), {TOKEN_NAME: ""})):
        _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=s)
        r = _validate(ctx, root, rd5, env=env)
        res = _answer(root, rd5, inst)
        if r.returncode == 0 or res.get("status") != "FAIL_FATAL" or not res.get("instructions"):
            problems.append(f"hiányzó {label}: rc={r.returncode}, {res.get('status')}, {res.get('instructions')!r}")
    return done(ctx, problems)


@_kit_case
def _results_cli(ctx, kit):
    """E4 — `results`, `cli` úton, hamis futtatóval és hamis CLI-vel: ugyanaz a futás-alak; a token csak
    `-e TESTMO_TOKEN`-nel, a kötet csak olvasható; nincs futtató → `FAIL_FATAL`."""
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
    # kategóriánként egy futás: két kategória → két create / submit-thread / complete
    if cmds != ["automation:run:create", "automation:run:submit-thread", "automation:run:complete"] * 2:
        problems.append(f"a CLI parancsai: {cmds}")
    if calls:
        create = calls[0]
        a = create["cli"]
        opt = {a[i]: a[i + 1] for i in range(1, len(a) - 1) if a[i].startswith("--")}
        tags = [a[i + 1] for i in range(len(a) - 1) if a[i] == "--tags"]
        rest = rest_runs.get(opt.get("--source"), {})
        if opt.get("--name") != rest.get("name") or opt.get("--source") != rest.get("source") \
                or tags != rest.get("tags"):
            problems.append(f"a futás-alak eltér a rest úttól: {opt}, {tags} ↔ {rest.get('name')}, "
                            f"{rest.get('source')}, {rest.get('tags')}")
        rf = sorted((f["name"], f["value"]) for f in (create.get("resources") or {}).get("fields", []))
        if rf != sorted((f["name"], f["value"]) for f in rest.get("fields", [])):
            problems.append(f"a --resources mezői eltérnek: {rf}")
        if create.get("version") != "1.5.0":
            problems.append(f"a CLI verziója: {create.get('version')}")
    for c in calls:
        rt = c["runtime"]
        if not c["token_set"] or c["token_value_in_args"]:
            problems.append("a token nem környezeti változóként ment, vagy a parancssorban áll")
        if "TESTMO_TOKEN" not in [rt[i + 1] for i in range(len(rt) - 1) if rt[i] == "-e"]:
            problems.append(f"nincs `-e TESTMO_TOKEN`: {rt}")
        vols = [rt[i + 1] for i in range(len(rt) - 1) if rt[i] == "-v"]
        if not vols or not all(":ro" in v for v in vols):
            problems.append(f"a kötet nem csak olvasható: {vols}")
    # nincs futtató → FAIL_FATAL
    empty = ctx.workdir / "emptybin"
    empty.mkdir(exist_ok=True)
    r = _validate(ctx, root, rd, env={"PATH": str(empty)})
    res = _answer(root, rd, inst)
    if r.returncode == 0 or res.get("status") != "FAIL_FATAL" or "podman or docker" not in res.get("instructions", ""):
        problems.append(f"futtató nélkül: rc={r.returncode}, {res.get('status')}, {res.get('instructions')!r}")
    return done(ctx, problems)


@_kit_case
def _linking(ctx, kit):
    """E5 — az összekötés a `cycle.test_cases` párjai szerint: paraméterezett és osztályon belüli teszt is;
    találat nélküli pár → figyelmeztetés; nincs `TS-NN` eset → figyelmeztetés; kikapcsolt összekötés →
    `PASS` figyelmeztetéssel."""
    problems = []
    url = kit.start()
    root, _ = _project(ctx)
    _plan(root, [1, 2, 3], pairs="`test_login_ok` → `TS-01` · `TestAuth.test_logout` → `TS-02` · "
                                 "`test_missing` → `TS-03` · `test_hash` → `TC-01`")
    junit = _junit([("tests.test_auth", "test_login_ok[a]", "passed", "0"),
                    ("tests.test_auth", "test_login_ok[b]", "passed", "0"),
                    ("tests.test_auth.TestAuth", "test_logout", "failure", "0"),
                    ("tests.test_auth", "test_hash", "passed", "0")])
    rd = _round(root, 1, [("unit", "junit", ROUND.format(1) + "/unit.xml", junit)])
    # előbb nincs eset → figyelmeztetés
    _instance(root, "06-testmo-results", "testmo", run=[("after_validate", 50)], settings=_settings(url))
    r = _validate(ctx, root, rd)
    expect(r, 0, "PASS", problems=problems, label="eset nélkül")
    if "no Testmo folder of this cycle" not in _report(root, rd, "06-testmo-results"):
        problems.append("a hiányzó esetek nem figyelmeztetés")
    # a cases mód, majd a results
    _instance(root, "05-testmo-cases", "testmo", run=[("after_plan_test", 50)], settings=_settings(url, mode="cases"))
    r = _plan_test(ctx, root)
    expect(r, 0, "PASS", problems=problems, label="cases")
    r = _validate(ctx, root, rd)
    expect(r, 0, "PASS", problems=problems, label="összekötés")
    st = kit.state()
    names = {v: k for k, v in st.get("tags", {}).items()}
    by_ts = {next((names[t] for t in c["tags"] if names[t].startswith("ts-")), "?"): c for c in st.get("cases", [])}
    keys = st.get("keys", {})
    if len(by_ts.get("ts-01", {}).get("links", [])) != 2:
        problems.append(f"TS-01 összekötései (két paraméterezett teszt): {by_ts.get('ts-01', {}).get('links')}")
    if len(by_ts.get("ts-02", {}).get("links", [])) != 1:
        problems.append(f"TS-02 összekötése (osztályon belüli teszt): {by_ts.get('ts-02', {}).get('links')}")
    if by_ts.get("ts-03", {}).get("links"):
        problems.append("TS-03 össze van kötve, pedig nincs hozzá teszt")
    if not keys:
        problems.append("a csonk nem kapott tesztet")
    if "`test_missing` (TS-03): no uploaded test matches it" not in _report(root, rd, "06-testmo-results"):
        problems.append("a találat nélküli pár nem figyelmeztetés")
    # ismételt futás: a meglévő összekötés megmarad (összefésülés)
    before = sorted(by_ts.get("ts-01", {}).get("links", []))
    r = _validate(ctx, root, rd)
    after = sorted(next((c for c in kit.state().get("cases", []) if c["id"] == by_ts.get("ts-01", {}).get("id")),
                        {}).get("links", []))
    if before != after:
        problems.append(f"az ismételt futás elrontotta az összekötést: {before} → {after}")
    # kikapcsolt összekötés
    kit.conf(token=TOKEN, linking_off=True)
    r = _validate(ctx, root, rd)
    expect(r, 0, "PASS", problems=problems, label="kikapcsolt összekötés")
    if "automation linking is disabled" not in _report(root, rd, "06-testmo-results"):
        problems.append("a kikapcsolt összekötés nem figyelmeztetés")
    return done(ctx, problems)



@_kit_case
def _linking_tc_ts(ctx, kit):
    """E5/b — az összekötés két további útja: a `TC-NN` teszt a Spec-lefedettség sorában álló `TS-NN`
    esethez (`cycle.tc_ts`), és a nevében `TS-NN`-t viselő JUnit-teszt (egy E2E script) közvetlenül;
    semmihez nem köthető futás → figyelmeztetés (nem csendes kihagyás)."""
    problems = []
    url = kit.start()
    root, _ = _project(ctx)
    _plan(root, [1, 2, 3], pairs="`test_hash` → `TC-01`")
    plan = root / CYCLE / "plan.md"
    plan.write_text(plan.read_text(encoding="utf-8") + "\n## Spec-lefedettség\n\n| Forrás | Terv | Típus |\n"
                    "|---|---|---|\n| DoD-01 | TS-02, TC-01 | unit |\n", encoding="utf-8")
    # két eredményfájl ugyanabban a kategóriában (mint a `mvn verify` és egy E2E script): a darabszám összeadódik
    rd = _round(root, 1, [("unit", "junit", ROUND.format(1) + "/TEST-a.xml",
                           _junit([("tests.test_auth", "test_hash", "passed", "0")])),
                          ("unit", "junit", ROUND.format(1) + "/e2e.xml",
                           _junit([("health-e2e", "TS-03", "passed", "0")]))])
    # a unit kategória egyik fájlja mintával áll a results.json-ban (a run-tests.py így rögzíti a több fájlt)
    res = json.loads((root / rd / "results.json").read_text(encoding="utf-8"))
    res["results"][0]["eredmeny"] = ROUND.format(1) + "/TEST-*.xml"
    (root / rd / "results.json").write_text(json.dumps(res), encoding="utf-8")
    _instance(root, "05-testmo-cases", "testmo", run=[("after_plan_test", 50)], settings=_settings(url, mode="cases"))
    expect(_plan_test(ctx, root), 0, "PASS", problems=problems, label="cases")
    _instance(root, "06-testmo-results", "testmo", run=[("after_validate", 50)], settings=_settings(url))
    expect(_validate(ctx, root, rd), 0, "PASS", problems=problems, label="összekötés")
    st = kit.state()
    names = {v: k for k, v in st.get("tags", {}).items()}
    by_ts = {next((names[t] for t in c["tags"] if names[t].startswith("ts-")), "?"): c for c in st.get("cases", [])}
    if len(by_ts.get("ts-02", {}).get("links", [])) != 1:
        problems.append(f"TS-02 (a TC-01 a Spec-lefedettségen át): {by_ts.get('ts-02', {}).get('links')}")
    if len(by_ts.get("ts-03", {}).get("links", [])) != 1:
        problems.append(f"TS-03 (a TS-03 nevű E2E-teszt): {by_ts.get('ts-03', {}).get('links')}")
    if by_ts.get("ts-01", {}).get("links"):
        problems.append("TS-01 össze van kötve, pedig nincs hozzá teszt")
    if "source `unit`, uploader `rest`) — 2 test(s)" not in _report(root, rd, "06-testmo-results"):
        problems.append("a két azonos kategóriájú fájl darabszáma nem adódott össze a riportban")
    # egy szerver, amely az időmezőket nem fogadja el: a futás akkor is lezárul (idő nélkül)
    kit.conf(token=TOKEN, reject_timing=True)
    expect(_validate(ctx, root, rd), 0, "PASS", problems=problems, label="időmezők nélküli szerver")
    last = _runs(kit)[-1]
    if not last.get("completed") or not all(th["completed"] for th in last["threads"]) or last.get("timing"):
        problems.append(f"az időmezőket elutasító szervernél a futás nem zárult le rendben: {last.get('completed')}")
    kit.conf(token=TOKEN)
    _plan(root, [1], pairs="`test_other` → `TC-09`")
    junit = _junit([("tests.test_auth", "test_other", "passed", "0")])
    rd = _round(root, 2, [("unit", "junit", ROUND.format(2) + "/unit.xml", junit)])
    expect(_validate(ctx, root, rd), 0, "PASS", problems=problems, label="semmihez nem köthető")
    if "no uploaded test is tied to a TS-NN scenario" not in _report(root, rd, "06-testmo-results"):
        problems.append("a semmihez nem köthető futás nem figyelmeztetés")
    return done(ctx, problems)


@_kit_case
def _all_rounds(ctx, kit):
    """E5/c — a validálás minden köre külön futás: a bukott 1. kör és a javítás utáni 2. kör is felkerül
    (`cycle-01 · round-01`, `Outcome: superseded by round-02`); egy későbbi validálás a már feltöltött
    köröket nem tölti fel újra; `rounds: last` → csak az utolsó kör."""
    problems = []
    url = kit.start()
    root, _ = _project(ctx)
    inst = "06-testmo-results"
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url))
    _round(root, 1, [("unit", "junit", ROUND.format(1) + "/unit.xml",
                      _junit([("tests.t", "test_a", "failure", "0.1")]))])
    rd2 = _round(root, 2, [("unit", "junit", ROUND.format(2) + "/unit.xml", _junit([("tests.t", "test_a", "passed", "0.1")]))])
    r = _validate(ctx, root, rd2)
    expect(r, 0, "PASS", "2 Testmo run(s) uploaded (2 round(s)", problems=problems, label="két kör")
    runs = _runs(kit)
    names = [x.get("name") for x in runs]
    if names != ["cycle-01 · round-01", "cycle-01 · round-02"]:
        problems.append(f"a futások: {names}")
    else:
        f1 = {f["name"]: f["value"] for f in runs[0].get("fields", [])}
        if f1.get("Outcome") != "superseded by round-02" or f1.get("Round") != "1":
            problems.append(f"az 1. kör mezői: {f1}")
        st = [t["status"] for th in runs[0]["threads"] for a in th["appends"] for t in a]
        if st != ["failure"]:
            problems.append(f"az 1. kör bukott tesztje: {st}")
    rd3 = _round(root, 3, [("unit", "junit", ROUND.format(3) + "/unit.xml", _junit([("tests.t", "test_a", "passed", "0.1")]))])
    _validate(ctx, root, rd3)
    names = [x.get("name") for x in _runs(kit)]
    if names[2:] != ["cycle-01 · round-03"]:
        problems.append(f"egy későbbi validálás újra feltöltötte a korábbi köröket: {names}")
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url, rounds="last"))
    rd5 = _round(root, 5, [("unit", "junit", ROUND.format(5) + "/unit.xml", _junit([("tests.t", "test_a", "passed", "0.1")]))])
    _round(root, 4, [("unit", "junit", ROUND.format(4) + "/unit.xml", _junit([("tests.t", "test_a", "failure", "0.1")]))])
    _validate(ctx, root, rd5)
    names = [x.get("name") for x in _runs(kit)]
    if names[3:] != ["cycle-01 · round-05"]:
        problems.append(f"`rounds: last` mellett is feltöltötte a korábbi kört: {names}")
    return done(ctx, problems)

@_kit_case
def _cases(ctx, kit):
    """E6 — `cases`: létrehozás a lépésekkel; ismételt futás frissít; megszűnt → `alespec-retired`,
    visszajövő → le; 150 eset → két köteg; `--stopped` → `SKIPPED` hívás nélkül; `401` → `PASS`
    figyelmeztetéssel, `fail_on_upload_error` → `FAIL_FATAL`; ismeretlen sablon → `FAIL_FATAL`;
    `folder_root` mellett a ciklus mappája a szülő alatt."""
    problems = []
    url = kit.start()
    kit.conf(token=TOKEN, page_size=2)       # a lapozás is fut
    root, _ = _project(ctx)
    inst = "05-testmo-cases"
    _plan(root, [1, 2, 3])
    _instance(root, inst, "testmo", run=[("after_plan_test", 50)], settings=_settings(url, mode="cases"))
    r = _plan_test(ctx, root)
    expect(r, 0, "PASS", "3 created", problems=problems, label="első szinkron")
    st = kit.state()
    folders = st.get("folders", [])
    if [f["name"] for f in folders] != ["cycle-01-x"]:
        problems.append(f"a mappák: {folders}")
    cases = st.get("cases", [])
    names = {v: k for k, v in st.get("tags", {}).items()}
    if sorted(c["name"] for c in cases) != [f"TS-0{i} — Forgatókönyv {i}" for i in (1, 2, 3)]:
        problems.append(f"az esetek nevei: {[c['name'] for c in cases]}")
    c1 = next((c for c in cases if c["name"].startswith("TS-01")), {})
    if len(c1.get("custom_steps", [])) != 2 or "első lépés 1" not in c1["custom_steps"][0].get("text1", "") \
            or "200" not in c1["custom_steps"][0].get("text3", "") or c1.get("template_id") != 2:
        problems.append(f"a TS-01 lépései vagy sablonja: {c1.get('custom_steps')}, {c1.get('template_id')}")
    if "a 1. viselkedés" not in c1.get("custom_description", ""):
        problems.append(f"a leírás: {c1.get('custom_description')!r}")
    if sorted(names[t] for t in c1.get("tags", [])) != ["alespec", "cycle-01", "ts-01"]:
        problems.append(f"a TS-01 címkéi: {[names[t] for t in c1.get('tags', [])]}")
    # ismételt futás: nincs duplikátum, frissítés
    r = _plan_test(ctx, root)
    expect(r, 0, "PASS", "0 created, 3 updated", problems=problems, label="ismételt szinkron")
    if len(kit.state().get("cases", [])) != 3:
        problems.append("az ismételt futás duplikált")
    # megszűnt TS-03 → alespec-retired
    _plan(root, [1, 2])
    r = _plan_test(ctx, root)
    expect(r, 0, "PASS", "1 retired", problems=problems, label="megszűnt TS-03")
    st = kit.state()
    names = {v: k for k, v in st.get("tags", {}).items()}
    c3 = next((c for c in st["cases"] if c["name"].startswith("TS-03")), {})
    if "alespec-retired" not in [names[t] for t in c3.get("tags", [])]:
        problems.append(f"a TS-03 nem kapott alespec-retired címkét: {[names[t] for t in c3.get('tags', [])]}")
    # visszajön → a címke lekerül
    _plan(root, [1, 2, 3])
    r = _plan_test(ctx, root)
    expect(r, 0, "PASS", problems=problems, label="visszajövő TS-03")
    st = kit.state()
    names = {v: k for k, v in st.get("tags", {}).items()}
    c3 = next((c for c in st["cases"] if c["name"].startswith("TS-03")), {})
    if "alespec-retired" in [names[t] for t in c3.get("tags", [])] or len(st["cases"]) != 3:
        problems.append("a visszajövő TS-03-ról nem került le a címke, vagy új eset jött létre")
    if "back in the plan): TS-03" not in _report(root, CYCLE, inst):
        problems.append("a riport nem sorolja a visszajövő TS-03-at")
    # --stopped → SKIPPED, Testmo-hívás nélkül
    kit.requests(clear=True)
    r = _plan_test(ctx, root, stopped=True)
    expect(r, 0, "SKIPPED", problems=problems, label="--stopped")
    if kit.requests():
        problems.append("a megállás-ágon Testmo-hívás történt")
    # folder_root + 150 eset → két köteg, a ciklus mappája a szülő alatt
    kit.seed()
    kit.conf(token=TOKEN)
    _plan(root, list(range(1, 151)))
    _instance(root, inst, "testmo", run=[("after_plan_test", 50)],
              settings=_settings(url, mode="cases", folder_root="e2e-T0"))
    r = _plan_test(ctx, root)
    expect(r, 0, "PASS", "150 created", problems=problems, label="150 eset")
    st = kit.state()
    if st.get("posts") != [100, 50]:
        problems.append(f"a kötegek: {st.get('posts')} (várt [100, 50])")
    fs = {f["name"]: f for f in st.get("folders", [])}
    if "e2e-T0" not in fs or fs.get("cycle-01-x", {}).get("parent_id") != fs["e2e-T0"]["id"]:
        problems.append(f"a folder_root: {st.get('folders')}")
    # 401 → PASS figyelmeztetéssel; fail_on_upload_error → FAIL_FATAL
    _plan(root, [1])
    r = _plan_test(ctx, root, env={TOKEN_NAME: "wrong-token"})
    expect(r, 0, "PASS", "HTTP 401", problems=problems, label="401")
    _instance(root, inst, "testmo", run=[("after_plan_test", 50)],
              settings=_settings(url, mode="cases", fail_on_upload_error=True))
    r = _plan_test(ctx, root, env={TOKEN_NAME: "wrong-token"})
    if r.returncode == 0 or _answer(root, CYCLE, inst).get("status") != "FAIL_FATAL":
        problems.append(f"401 fail_on_upload_error mellett: rc={r.returncode}")
    # ismeretlen sablon → FAIL_FATAL
    _instance(root, inst, "testmo", run=[("after_plan_test", 50)], settings=_settings(url, mode="cases", template="Nope"))
    r = _plan_test(ctx, root)
    res = _answer(root, CYCLE, inst)
    if r.returncode == 0 or res.get("status") != "FAIL_FATAL" or "template" not in res.get("instructions", ""):
        problems.append(f"ismeretlen sablon: rc={r.returncode}, {res.get('status')}, {res.get('instructions')!r}")
    return done(ctx, problems)


@_kit_case
def _check_mask(ctx, kit):
    """E7 — a `check`: a beállítások és egy olvasó hívás; a token értéke sehol nincs a kimenetben, a
    `result.json`-ban és a riportban — akkor sem, ha a szerver a hibaüzenetébe visszaküldi."""
    problems = []
    url = kit.start()
    root, _ = _project(ctx)
    inst = "06-testmo-results"
    _instance(root, inst, "testmo", run=[("after_validate", 50)], settings=_settings(url))
    r = _run(ctx, root, PLUGINS, "--check", inst, env={TOKEN_NAME: ""})
    expect(r, 2, TOKEN_NAME, problems=problems, label="--check token nélkül")
    r = _run(ctx, root, PLUGINS, "--check", inst, env={TOKEN_NAME: TOKEN})
    expect(r, 0, "PASS", "t0-project", problems=problems, label="--check")
    reqs = kit.requests(clear=True)
    if [x["m"] for x in reqs] != ["GET"]:
        problems.append(f"a check nem csak olvasott: {[(x['m'], x['path']) for x in reqs]}")
    _instance(root, "05-testmo-cases", "testmo", run=[("after_plan_test", 50)],
              settings=_settings(url, mode="cases", template="Nope"))
    r = _run(ctx, root, PLUGINS, "--check", "05-testmo-cases", env={TOKEN_NAME: TOKEN})
    expect(r, 2, "Nope", problems=problems, label="--check ismeretlen sablon")
    _instance(root, "07-testmo-cli", "testmo", run=[("after_validate", 50)],
              settings=_settings(url, uploader="cli", runtime="docker"))
    empty = ctx.workdir / "emptybin"
    empty.mkdir(exist_ok=True)
    r = _run(ctx, root, PLUGINS, "--check", "07-testmo-cli", env={TOKEN_NAME: TOKEN, "PATH": str(empty)})
    expect(r, 2, "no runtime", problems=problems, label="--check cli futtató nélkül")
    # a szerver a tokent visszaküldi a hibaüzenetben
    kit.conf(token="other-token", leak=True)
    r = _run(ctx, root, PLUGINS, "--check", inst, env={TOKEN_NAME: TOKEN})
    expect(r, 2, "HTTP 401", problems=problems, label="--check 401")
    texts = [r.stdout + r.stderr]
    rd = _round(root, 1, [("unit", "junit", ROUND.format(1) + "/unit.xml",
                           _junit([("t", "test_a", "passed", "0")]))])
    r = _validate(ctx, root, rd)
    expect(r, 0, "PASS", "***", problems=problems, label="futás 401-gyel, maszkolva")
    texts.append(r.stdout + r.stderr)
    out = root / rd / "plugins" / "after_validate" / inst
    texts += [p.read_text(encoding="utf-8", errors="replace") for p in out.rglob("*") if p.is_file()]
    if any(TOKEN in t for t in texts):
        problems.append("a token értéke a kimenetben, a result.json-ban vagy a riportban")
    if not (out / "testmo-report.md").is_file() or "***" not in (out / "testmo-report.md").read_text(encoding="utf-8"):
        problems.append("a riportban nincs a maszkolt hibaüzenet")
    return done(ctx, problems)


MANUAL = """# Kézi tesztterv — cycle-01-x

**Státusz:** Megvalósult
**Mód:** tasks.md = Kész

## 1. Környezet és indítás

| Komponens | Port | Health végpont | Indítás | Leállítás |
|---|---|---|---|---|
| api | 8080 | `/health` | `./mvnw spring-boot:run` | `Ctrl+C` |

## 4. Kézi tesztcsoportok

{groups}
### Nem kézzel tesztelhető

| DoD-NN | Miért nem tesztelhető kézzel | Mi fedi |
|---|---|---|
| DoD-09 | belső | unit |

## 5. Lefedettség
"""

TG_BLOCK = """### TG-{n:02d} — Kézi csoport {n}  (DoD-01 · TS-{n:02d})

**Mit tesztelünk:** a {n}. kézi viselkedés
**Előfeltétel:** az api fut

| # | Lépések | Hívás / művelet | Elvárt eredmény |
|---|---|---|---|
| 1 | lekérés {n} | `curl -s http://localhost:8080/health` | `200`, `UP` |

```http
GET http://localhost:8080/health
```

**Takarítás:** nincs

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
    """E7 — `cases` az `after_manual_test_plan`-en: a kézi terv `TG-NN` csoportjai kézi esetként a
    ciklus mappájának `manual` almappájában (a lépés, a `curl` és az elvárt; a leírásban a mód, a
    környezet, a `.http` blokk; címkék `alespec-manual`, `tg-nn`, `from-ts-nn`, puszta `ts-nn` nélkül);
    minden hívás új futás (`run-NN`), ismételt futás frissít; megszűnt `TG` → `alespec-retired`; a
    `TS` esetek szinkronja a `TG` eseteket nem látja; kézi terv nélkül `SKIPPED`."""
    problems = []
    url = kit.start()
    kit.conf(token=TOKEN)
    root, _ = _project(ctx)
    inst = "05-testmo-cases"
    _plan(root, [1, 2])
    _instance(root, inst, "testmo", run=[("after_plan_test", 50), ("after_manual_test_plan", 50)],
              settings=_settings(url, mode="cases"))
    r = _manual_point(ctx, root)
    expect(r, 0, "SKIPPED", problems=problems, label="kézi terv nélkül")
    r = _plan_test(ctx, root)
    expect(r, 0, "PASS", "2 created", problems=problems, label="a TS-esetek")
    _manual(root, [1, 2])
    r = _manual_point(ctx, root)
    expect(r, 0, "PASS", "2 created", "/ manual", problems=problems, label="a kézi esetek")
    st = kit.state()
    fs = {f["name"]: f for f in st.get("folders", [])}
    if fs.get("manual", {}).get("parent_id") != fs.get("cycle-01-x", {}).get("id"):
        problems.append(f"a manual almappa: {st.get('folders')}")
    names = {v: k for k, v in st.get("tags", {}).items()}
    g1 = next((c for c in st.get("cases", []) if c["name"].startswith("TG-01")), {})
    tags = sorted(names[t] for t in g1.get("tags", []))
    if tags != ["alespec", "alespec-manual", "cycle-01", "dod-01", "from-ts-01", "tg-01"]:
        problems.append(f"a TG-01 címkéi: {tags}")
    step = (g1.get("custom_steps") or [{}])[0]
    if "lekérés 1" not in step.get("text1", "") or "curl -s http://localhost:8080/health" not in step.get("text1", "") \
            or "UP" not in step.get("text3", ""):
        problems.append(f"a TG-01 lépése: {step}")
    desc = g1.get("custom_description", "")
    for want in ("Megvalósult", "a 1. kézi viselkedés", "./mvnw spring-boot:run", "GET http://localhost:8080/health",
                 "DoD-01, TS-01"):
        if want not in desc:
            problems.append(f"a TG-01 leírásából hiányzik: {want!r}")
    if "`" in desc or any("`" in st.get("text1", "") + st.get("text3", "") for st in g1.get("custom_steps") or []):
        problems.append("nyers backtick maradt a TG-01 leírásában vagy lépéseiben (a kód <code>-ként kell)")
    if "<code>./mvnw spring-boot:run</code>" not in desc:
        problems.append(f"a környezet indító parancsa nem kódként áll: {desc!r}")
    if not (root / CYCLE / "plugins" / "after_manual_test_plan" / "run-01").is_dir():
        problems.append("nincs run-01 mappa")
    # újra: új futás, frissítés; TG-02 megszűnik → retired
    _manual(root, [1])
    r = _manual_point(ctx, root)
    expect(r, 0, "PASS", "0 created, 1 updated, 1 retired", problems=problems, label="újrafuttatás")
    if not (root / CYCLE / "plugins" / "after_manual_test_plan" / "run-02").is_dir():
        problems.append("az újrafuttatás nem kapott run-02 mappát")
    # a TS-szinkron nem nyúl a TG-esetekhez
    _fresh(root, CYCLE, "after_plan_test")
    r = _plan_test(ctx, root)
    expect(r, 0, "PASS", "0 created, 2 updated", problems=problems, label="TS-szinkron a TG-esetek mellett")
    if len(kit.state().get("cases", [])) != 4:
        problems.append(f"az esetek száma: {len(kit.state().get('cases', []))} (várt 4)")
    return done(ctx, problems)


INVENTORY = """# Teszt-leltár

## unit

### TI-001 — Az egészség-végpont UP-ot ad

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

### TI-002 — Régi teszt

- **Állapot:** Kivezetve — cycle-02 (a végpont megszűnt)
- **Forrás-ciklus:** cycle-01
"""


def _inventory_file(root):
    (root / "test" / "unit").mkdir(parents=True, exist_ok=True)
    (root / "test" / "unit" / "test_health.py").write_text("def test_up():\n    assert True\n", encoding="utf-8")
    (root / "docs-generated").mkdir(exist_ok=True)
    (root / "docs-generated" / "test-description.md").write_text(INVENTORY, encoding="utf-8")


def _doc_sync_point(ctx, root):
    _fresh(root, CYCLE, "after_doc_sync")
    return _run(ctx, root, PLUGINS, "--point", "after_doc_sync", "--cycle-dir", CYCLE, env={TOKEN_NAME: TOKEN})


@_kit_case
def _inventory(ctx, kit):
    """E8 — a teszt-leltár (`TI-NNN`) egy projektszintű `Test-inventory` mappában: a `cases` szinkron a
    `TS` esetek mellett ezt is írja (egy eset `TI`-nként, a `ti-nnn` címke szerint, a lépésekkel és a
    futtató paranccsal; a `Kivezetve` tétel `alespec-retired`); az `after_doc_sync` pont csak a leltárt
    szinkronizálja, újra futva frissít, nem duplikál; a `results` mód a feltöltött tesztet a futtató
    parancs szelektora szerint a `TI-NNN` esethez köti."""
    problems = []
    url = kit.start()
    kit.conf(token=TOKEN)
    root, _ = _project(ctx)
    _plan(root, [1])
    _inventory_file(root)
    inst = "05-testmo-cases"
    _instance(root, inst, "testmo", run=[("after_plan_test", 50), ("after_doc_sync", 50)],
              settings=_settings(url, mode="cases"))
    r = _plan_test(ctx, root)
    expect(r, 0, "PASS", "test inventory `Test-inventory`: 2 created", problems=problems, label="TS + leltár")
    st = kit.state()
    fs = [f for f in st.get("folders", []) if f["name"] == "Test-inventory"]
    if len(fs) != 1 or fs[0].get("parent_id"):
        problems.append(f"a Test-inventory mappa (egy, a gyökérben): {st.get('folders')}")
    names = {v: k for k, v in st.get("tags", {}).items()}
    t1 = next((c for c in st.get("cases", []) if c["name"].startswith("TI-001")), {})
    t2 = next((c for c in st.get("cases", []) if c["name"].startswith("TI-002")), {})
    tags1 = sorted(names[t] for t in t1.get("tags", []))
    if tags1 != ["alespec", "alespec-inventory", "cycle-01", "ti-001", "unit"]:
        problems.append(f"a TI-001 címkéi: {tags1}")
    if "alespec-retired" not in [names[t] for t in t2.get("tags", [])]:
        problems.append(f"a kivezetett TI-002 nem alespec-retired: {[names[t] for t in t2.get('tags', [])]}")
    steps = t1.get("custom_steps") or []
    if len(steps) != 2 or "UP" not in steps[-1].get("text3", ""):
        problems.append(f"a TI-001 lépései: {steps}")
    if "<code>python3 -m pytest test/unit/test_health.py::test_up -q</code>" not in t1.get("custom_description", ""):
        problems.append(f"a TI-001 leírása: {t1.get('custom_description')!r}")
    # az after_doc_sync csak a leltárt: frissít, nem duplikál
    r = _doc_sync_point(ctx, root)
    expect(r, 0, "PASS", "0 created, 2 updated", "Test-inventory", problems=problems, label="after_doc_sync")
    if len([c for c in kit.state().get("cases", []) if c["name"].startswith("TI-")]) != 2:
        problems.append("az after_doc_sync duplikált TI-esetet hozott létre")
    # results: a teszt a TI-001 esethez kötődik
    junit = _junit([("test.unit.test_health", "test_up", "passed", "0"),
                    ("test.unit.test_other", "test_up", "passed", "0")])
    rd = _round(root, 1, [("unit", "junit", ROUND.format(1) + "/unit.xml", junit)])
    _instance(root, "06-testmo-results", "testmo", run=[("after_validate", 50)], settings=_settings(url))
    r = _validate(ctx, root, rd)
    expect(r, 0, "PASS", problems=problems, label="results")
    t1 = next((c for c in kit.state().get("cases", []) if c["name"].startswith("TI-001")), {})
    if len(t1.get("links") or []) != 1:
        problems.append(f"a TI-001 összekötése (csak a saját fájl tesztje): {t1.get('links')}")
    if "- TI-001 (case" not in _report(root, rd, "06-testmo-results"):
        problems.append("a riport nem sorolja a TI-001 összekötést")
    return done(ctx, problems)


CASES = [("testmo/shape", _shape), ("testmo/results-rest", _results_rest), ("testmo/results-cli", _results_cli),
         ("testmo/linking", _linking), ("testmo/linking-tc-ts", _linking_tc_ts), ("testmo/all-rounds", _all_rounds), ("testmo/cases", _cases), ("testmo/check-mask", _check_mask),
         ("testmo/manual-cases", _manual_cases), ("testmo/inventory", _inventory)]
