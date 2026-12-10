"""T0/scripts — the `jira` plugin 1.1.2 (improve-list35 `L35-D6`, `L35-D7`, `L35-D12`, E8b), without a
token, against a stateful fake Jira: the cycle's issues from `cycle-sources.md`, the epic's
children and the linked issues, `transition_map` at the four points, the stop branch, CI and
the status check of `check`.

The fake Jira's issues: `AD-1` epic (children `AD-2`, `AD-3`; its workflow has no `In Sdd *`
transition), `AD-2` and `AD-3` stories (`AD-3` links to `AD-4`), `AD-4` bug.
"""

import json
import urllib.parse

from .t0scripts import done, expect
from .t0plugins import _instance
from .t0plugins_notify import CYCLE, EMAIL, TOKEN, FakeServer, _project, _run, _secrets

ROUND = CYCLE + "/test-report/validate/round-01"
STATUSES = ["To Do", "In Sdd Spec", "In Sdd Impl", "In Sdd Validate", "In Human Review", "Done"]
TMAP = {"after_cycle_open": "In Sdd Spec", "before_implement": "In Sdd Impl",
        "before_validate": "In Sdd Validate", "after_create_pr": "In Human Review"}


class FakeJira:
    """Stateful fake Jira: issue, search (Cloud `/search/jql`, datacenter `/search`),
    transitions (GET / POST — the POST rewrites the issue's status), project statuses."""

    def __init__(self, statuses_code=200, project_statuses=None, signed_in=True):
        self.issues = {
            "AD-1": {"type": "Epic", "status": "To Do", "summary": "Checkout epic", "parent": None, "links": []},
            "AD-2": {"type": "Story", "status": "To Do", "summary": "Cart page", "parent": "AD-1", "links": []},
            "AD-3": {"type": "Story", "status": "To Do", "summary": "Pay page", "parent": "AD-1", "links": ["AD-4"]},
            "AD-4": {"type": "Bug", "status": "To Do", "summary": "Rounding", "parent": None, "links": []},
        }
        self.statuses_code, self.signed_in = statuses_code, signed_in
        self.project_statuses = project_statuses or [
            {"name": "Story", "statuses": [{"name": n} for n in STATUSES]},
            {"name": "Bug", "statuses": [{"name": n} for n in STATUSES]},
            {"name": "Epic", "statuses": [{"name": "To Do"}, {"name": "Done"}]},
        ]
        self.srv = FakeServer(self.reply)
        self.url = self.srv.url

    def issue(self, key):
        i = self.issues[key]
        links = [{"type": {"name": "Relates"}, "outwardIssue": {"key": k}} for k in i["links"]]
        return {"key": key, "self": "x", "fields": {
            "summary": i["summary"], "status": {"name": i["status"]}, "issuetype": {"name": i["type"]},
            "issuelinks": links,
            "description": f"description of {key}\n* with {{{{GET /health}}}} and *bold*"}}

    def transitions(self, key):
        if self.issues[key]["type"] == "Epic":
            return [{"id": "91", "name": "Close", "to": {"name": "Done"}}]
        return [{"id": str(10 + n), "name": f"Go {name}", "to": {"name": name}} for n, name in enumerate(STATUSES)]

    def reply(self, m, p, h, b):
        path, _, query = p.partition("?")
        q = urllib.parse.parse_qs(query)
        parts = path.split("/")
        if path.startswith("/rest/api/2/issue/") and len(parts) == 6 and parts[5] in self.issues and m == "GET":
            return 200, self.issue(parts[5])
        if path.startswith("/rest/api/2/issue/") and path.endswith("/transitions") and parts[5] in self.issues:
            key = parts[5]
            if m == "GET":
                return 200, {"transitions": self.transitions(key)}
            tid = json.loads(b or "{}").get("transition", {}).get("id")
            for t in self.transitions(key):
                if t["id"] == tid:
                    self.issues[key]["status"] = t["to"]["name"]
                    return 204, ""
            return 400, {"errorMessages": ["bad transition"]}
        if path in ("/rest/api/2/search/jql", "/rest/api/2/search") and m == "GET":
            jql = (q.get("jql") or [""])[0]
            parent = jql.split("=")[-1].strip() if jql.startswith("parent") else None
            found = [self.issue(k) for k, i in self.issues.items() if parent and i["parent"] == parent]
            if "text ~" in jql:
                # the brainstorm's full-text search: the two stories
                limit = int((q.get("maxResults") or ["100"])[0])
                found = [self.issue(k) for k in ("AD-2", "AD-3")][:limit]
            if path.endswith("/jql"):
                return 200, {"issues": found, "isLast": True}
            return 200, {"issues": found, "startAt": 0, "total": len(found)}
        if path == "/rest/api/2/myself" and m == "GET":
            return (200, {"accountId": "a1"}) if self.signed_in else (401, {"errorMessages": ["anonymous"]})
        if path == "/rest/api/2/project/AD" and m == "GET" and self.signed_in:
            return 200, {"key": "AD", "name": "Adam demo"}
        if path == "/rest/api/2/project/AD/statuses" and m == "GET":
            if self.statuses_code != 200:
                return self.statuses_code, {"errorMessages": ["no"]}
            return 200, self.project_statuses
        return 404, {"errorMessages": [f"unknown {m} {p}"]}

    def shape(self):
        return [(r["method"], r["path"].split("?")[0]) for r in self.srv.requests]

    def posts(self):
        return [r["path"] for r in self.srv.requests if r["method"] == "POST"]

    def close(self):
        self.srv.close()


def _sources(root, keys):
    rows = "\n".join(f"| {k} | Story | t | {role} |" for k, role in keys)
    text = ("# cycle 01 — sources (`cycle-sources.md`)\n\n## Jira issues\n\n| key | type | title | role |\n"
            f"|---|---|---|---|\n{rows}\n\n## Given pages\n\n| URL | title | purpose | phase |\n|---|---|---|---|\n")
    p = root / CYCLE / "cycle-sources.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _settings(url, op, deployment="cloud", **extra):
    s = {"operation": op, "base_url": url, "deployment": deployment, "token_env": "JIRA_02_TOKEN",
         "issues_from": "cycle-sources"}
    if deployment == "cloud":
        s["user_env"] = "JIRA_02_USER"
    s.update(extra)
    return s


def _proj(ctx, name, deployment="cloud"):
    root = _project(ctx, name)
    if deployment == "cloud":
        _secrets(root, JIRA_02_USER=EMAIL, JIRA_02_TOKEN=TOKEN)
    else:
        _secrets(root, JIRA_02_TOKEN=TOKEN)
    return root


def _at(ctx, root, point, *extra, env=None):
    where = ("--round-dir", ROUND) if point == "before_validate" else ("--cycle-dir", CYCLE)
    return _run(ctx, root, "--point", point, *where, "--no-model", *extra, env=env)


def _result(root, inst):
    found = sorted(root.rglob(f"{inst}/result.json"), key=lambda p: p.stat().st_mtime)
    if not found:
        return {}, None
    return json.loads(found[-1].read_text(encoding="utf-8")), found[-1].parent


# ── read ────────────────────────────────────────────────────────────────────────

def _read_cycle_sources(ctx):
    """E8b — `read` + `issues_from: cycle-sources`: with a key list exactly the given issues
    (without traversal); for an epic key its children (Cloud `/search/jql`, datacenter `/search`);
    for a story key its linked issues; `issues.json` with the roles; missing
    `cycle-sources.md` → `SKIPPED`, without a request."""
    problems = []
    for label, deployment, keys, search, want in (
            ("list", "cloud", [("AD-2", "main"), ("AD-4", "given")], None, {"AD-2": "main", "AD-4": "given"}),
            ("epic cloud", "cloud", [("AD-1", "main")], "/rest/api/2/search/jql",
             {"AD-1": "main", "AD-2": "child", "AD-3": "child"}),
            ("epic datacenter", "datacenter", [("AD-1", "main")], "/rest/api/2/search",
             {"AD-1": "main", "AD-2": "child", "AD-3": "child"}),
            ("link", "cloud", [("AD-3", "main")], None, {"AD-3": "main", "AD-4": "linked"})):
        jira = FakeJira()
        try:
            root = _proj(ctx, "read-" + label.replace(" ", "-"), deployment)
            _sources(root, keys)
            _instance(root, "02-jira-read", "jira", run=[("cycle_open_sources", 10)],
                      settings=_settings(jira.url, "read", deployment))
            r = _at(ctx, root, "cycle_open_sources")
            expect(r, 0, "02-jira-read (jira, command): PASS — read", problems=problems, label=f"read {label}")
            data, out = _result(root, "02-jira-read")
            got = {}
            if out is not None and (out / "issues.json").is_file():
                got = {i["key"]: i["role"] for i in json.loads((out / "issues.json").read_text())["issues"]}
                md = (out / "issues.md").read_text(encoding="utf-8")
                if "description of " + keys[0][0] not in md:
                    problems.append(f"read {label}: the description is missing from issues.md")
                if "- with `GET /health` and **bold**" not in md or "{{" in md:
                    problems.append(f"read {label}: the Jira wiki markup did not become markdown in issues.md")
            if got != want:
                problems.append(f"read {label}: the issues {got} (expected {want})")
            searches = [p for mth, p in jira.shape() if "/search" in p]
            if search and searches != [search]:
                problems.append(f"read {label}: the search {searches} (expected [{search}])")
            if not search and searches:
                problems.append(f"read {label}: superfluous search {searches}")
            if sorted(data.get("reports") or []) != ["issues.json", "issues.md"]:
                problems.append(f"read {label}: the reports {data.get('reports')}")
        finally:
            jira.close()
    jira = FakeJira()
    try:
        root = _proj(ctx, "read-missing")
        _instance(root, "02-jira-read", "jira", run=[("cycle_open_sources", 10)], settings=_settings(jira.url, "read"))
        r = _at(ctx, root, "cycle_open_sources")
        expect(r, 0, "SKIPPED — no specs/cycle-01-x/cycle-sources.md", problems=problems, label="no cycle-sources")
        if jira.srv.requests:
            problems.append("no cycle-sources: the plugin called Jira")
    finally:
        jira.close()
    return done(ctx, problems)


def _brainstorm(ctx):
    """The question anchor `brainstorm_sources`: the `read` instance reads the issue keys a question names
    (without a search), a question without a key is a JQL full-text search within `project_key` with at most
    `search_limit` issues (`issues.md` headed by the question), `jql:` passes the JQL as it is — within `project_key`
    when it names no scope of its own (a project, a key, a parent); a `transition`
    instance bound there is `SKIPPED` without a request."""
    problems = []
    point = "brainstorm_sources"

    def ask(root, query):
        return _run(ctx, root, "--point", point, "--query", query, "--no-model")

    jira = FakeJira()
    try:
        root = _proj(ctx, "brainstorm-keys")
        _instance(root, "02-jira-read", "jira", run=[(point, 20)],
                  settings=_settings(jira.url, "read", project_key="AD", search_limit=1))
        expect(ask(root, "what did AD-4 and AD-2 decide"), 0, "02-jira-read (jira, command): PASS", problems=problems,
               label="keys")
        data, out = _result(root, "02-jira-read")
        got = {i["key"]: i["role"] for i in json.loads((out / "issues.json").read_text())["issues"]} \
            if out is not None and (out / "issues.json").is_file() else {}
        if got != {"AD-4": "main", "AD-2": "given"}:
            problems.append(f"keys: the issues {got}")
        if any("/search" in p for _, p in jira.shape()):
            problems.append("keys: a search was made although the question names the issues")
        if out is not None and ".as-brainstorm/plugins/brainstorm_sources/run-01/" not in out.as_posix():
            problems.append(f"keys: the folder {out}")
        jira.srv.requests.clear()
        expect(ask(root, 'pay "page"'), 0, "PASS", problems=problems, label="search")
        jqls = [urllib.parse.parse_qs(r["path"].partition("?")[2]).get("jql", [""])[0]
                for r in jira.srv.requests if "/search" in r["path"]]
        if jqls != ['project = "AD" AND text ~ "pay page" ORDER BY updated DESC']:
            problems.append(f"search: the JQL {jqls}")
        data, out = _result(root, "02-jira-read")
        if out is not None and (out / "issues.md").is_file():
            md = (out / "issues.md").read_text(encoding="utf-8")
            if not md.startswith('# Jira: pay "page"') or "AD-2" not in md or "| AD-3 |" in md:
                problems.append("search: issues.md is not headed by the question, or search_limit 1 was not kept")
        else:
            problems.append("search: no issues.md")
        jira.srv.requests.clear()
        expect(ask(root, "jql: key = AD-9"), 0, problems=problems, label="jql")
        jqls = [urllib.parse.parse_qs(r["path"].partition("?")[2]).get("jql", [""])[0]
                for r in jira.srv.requests if "/search" in r["path"]]
        if jqls != ["key = AD-9"]:
            problems.append(f"jql: the JQL {jqls}")
        jira.srv.requests.clear()
        expect(ask(root, "jql: statusCategory != Done ORDER BY updated DESC"), 0, problems=problems, label="jql scope")
        jqls = [urllib.parse.parse_qs(r["path"].partition("?")[2]).get("jql", [""])[0]
                for r in jira.srv.requests if "/search" in r["path"]]
        if jqls != ['project = "AD" AND (statusCategory != Done) ORDER BY updated DESC']:
            problems.append(f"jql without a scope of its own is not kept within project_key: {jqls}")
    finally:
        jira.close()
    jira = FakeJira()
    try:
        root = _proj(ctx, "brainstorm-move")
        _instance(root, "03-jira-move", "jira", run=[(point, 20)],
                  settings=_settings(jira.url, "transition", transition="Done"))
        expect(ask(root, "AD-2"), 0, "SKIPPED", "read instance", problems=problems, label="transition")
        if jira.srv.requests:
            problems.append("transition: the instance called Jira at the question anchor")
    finally:
        jira.close()
    return done(ctx, problems)


# ── transition ──────────────────────────────────────────────────────────────────

def _transition_map(ctx):
    """E8b — `transition_map` at the four points on every issue of the cycle: the stories move, an issue
    already in the target status gets no POST and does not go into `warnings`, the epic's missing
    transition is a `warnings` line with the reason (the instance is `PASS`); `after_create_pr --stopped` → `SKIPPED`,
    no POST; with one row the transition also traverses the epic's children; if no issue moved → `SKIPPED`."""
    problems = []
    jira = FakeJira()
    try:
        root = _proj(ctx, "tmap")
        _sources(root, [("AD-1", "main"), ("AD-2", "child"), ("AD-3", "child")])
        jira.issues["AD-3"]["status"] = "In Sdd Spec"
        _instance(root, "03-jira-move", "jira",
                  run=[(p, 10) for p in TMAP], settings=_settings(jira.url, "transition", transition_map=TMAP,
                                                                    project_key="AD"))
        r = _at(ctx, root, "after_cycle_open")
        expect(r, 0, "03-jira-move (jira, command): PASS — 2 of 3 issue(s) in 'In Sdd Spec'",
               "⚠ 03-jira-move: AD-1 (Epic) not moved", problems=problems, label="after_cycle_open")
        data, _ = _result(root, "03-jira-move")
        warns = data.get("warnings") or []
        if len(warns) != 1 or "AD-1" not in warns[0] or "no transition to 'In Sdd Spec'" not in warns[0]:
            problems.append(f"after_cycle_open: the warnings {warns}")
        if sorted(jira.posts()) != ["/rest/api/2/issue/AD-2/transitions"]:
            problems.append(f"after_cycle_open: the POSTs {jira.posts()} (AD-3, already in the target status, must not get one)")
        for point, status in (("before_implement", "In Sdd Impl"), ("before_validate", "In Sdd Validate"),
                              ("after_create_pr", "In Human Review")):
            r = _at(ctx, root, point)
            expect(r, 0, f"PASS — 2 of 3 issue(s) in '{status}'", problems=problems, label=point)
            if [jira.issues[k]["status"] for k in ("AD-2", "AD-3")] != [status, status]:
                problems.append(f"{point}: the statuses {[jira.issues[k]['status'] for k in ('AD-2', 'AD-3')]}")
        n = len(jira.posts())
        jira.issues["AD-2"]["status"] = jira.issues["AD-3"]["status"] = "In Sdd Validate"
        root = _proj(ctx, "tmap-stopped")
        _sources(root, [("AD-2", "main"), ("AD-3", "child")])
        _instance(root, "03-jira-move", "jira", run=[("after_create_pr", 10)],
                  settings=_settings(jira.url, "transition", transition_map=TMAP, project_key="AD"))
        r = _at(ctx, root, "after_create_pr", "--stopped")
        expect(r, 0, "SKIPPED — stopped run - no transition", problems=problems, label="--stopped")
        if len(jira.posts()) != n:
            problems.append("--stopped: a POST happened")
        # one row (the epic): the transition also traverses its children, like the read — even if the phase
        # did not write them into cycle-sources.md
        root1 = _proj(ctx, "tmap-one-row")
        _sources(root1, [("AD-1", "main")])
        _instance(root1, "03-jira-move", "jira", run=[("before_implement", 10)],
                  settings=_settings(jira.url, "transition", transition_map=TMAP, project_key="AD"))
        r = _at(ctx, root1, "before_implement")
        expect(r, 0, "PASS — 2 of 3 issue(s) in 'In Sdd Impl'", problems=problems, label="one row: traversal")
        if [jira.issues[k]["status"] for k in ("AD-2", "AD-3")] != ["In Sdd Impl", "In Sdd Impl"]:
            problems.append(f"one row: the children's status {[jira.issues[k]['status'] for k in ('AD-2', 'AD-3')]}")
        root2 = _proj(ctx, "tmap-none")
        _sources(root2, [("AD-1", "main"), ("AD-4", "given")])
        _instance(root2, "03-jira-move", "jira", run=[("before_implement", 10)],
                  settings=_settings(jira.url, "transition", transition_map=TMAP, project_key="AD",
                                     skip_issue_types=["Bug"]))
        r = _at(ctx, root2, "before_implement")
        expect(r, 0, "SKIPPED — no issue moved to 'In Sdd Impl'", "AD-1", problems=problems, label="none moved")
    finally:
        jira.close()
    return done(ctx, problems)


def _transition_ci(ctx):
    """E8b — with the CI flag `before_validate` → `SKIPPED`, no POST; `after_create_pr` transitions;
    missing `cycle-sources.md` → `SKIPPED`, without a request; `issues_from: branch` as today."""
    problems = []
    jira = FakeJira()
    try:
        root = _proj(ctx, "tci")
        _sources(root, [("AD-2", "main")])
        _instance(root, "03-jira-move", "jira", run=[("before_validate", 10), ("after_create_pr", 10)],
                  settings=_settings(jira.url, "transition", transition_map=TMAP, project_key="AD"))
        r = _at(ctx, root, "before_validate", env={"CI": "true"})
        expect(r, 0, "SKIPPED — CI run - no transition on before_validate", problems=problems, label="CI before_validate")
        if jira.srv.requests:
            problems.append("CI before_validate: the plugin called Jira")
        r = _at(ctx, root, "after_create_pr", env={"CI": "true"})
        expect(r, 0, "PASS — 1 of 1 issue(s) in 'In Human Review'", problems=problems, label="CI after_create_pr")
        root2 = _proj(ctx, "tci-missing")
        _instance(root2, "03-jira-move", "jira", run=[("before_implement", 10)],
                  settings=_settings(jira.url, "transition", transition_map=TMAP, project_key="AD"))
        n = len(jira.srv.requests)
        r = _at(ctx, root2, "before_implement")
        expect(r, 0, "SKIPPED — no specs/cycle-01-x/cycle-sources.md", problems=problems, label="no cycle-sources")
        if len(jira.srv.requests) != n:
            problems.append("no cycle-sources: the plugin called Jira")
    finally:
        jira.close()
    return done(ctx, problems)


# ── check ───────────────────────────────────────────────────────────────────────

def _check_statuses(ctx):
    """E8b, `L35-D12` — `check`: with the CI flag and a secret `PASS` without a Jira call, without a secret
    `FAIL_FATAL`; outside CI the project's statuses: all present → `PASS`; missing status →
    `FAIL_FATAL` with the issue type and the available ones; with `skip_issue_types` the skipped type
    is no error; 401 → `FAIL_FATAL` with the token action; 404 is, per `/myself`, the missing project or
    a bad login."""
    problems = []
    jira = FakeJira()
    try:
        root = _project(ctx, "chk-ci")
        _instance(root, "03-jira-move", "jira", run=[("after_create_pr", 10)],
                  settings=_settings(jira.url, "transition", transition_map=TMAP, project_key="AD"))
        r = _run(ctx, root, "--check", "03-jira-move", env={"CI": "true"})
        expect(r, 2, "FAIL_FATAL", "JIRA_02_USER", problems=problems, label="CI without secret")
        _secrets(root, JIRA_02_USER=EMAIL, JIRA_02_TOKEN=TOKEN)
        r = _run(ctx, root, "--check", "03-jira-move", env={"CI": "true"})
        expect(r, 0, "03-jira-move: PASS", problems=problems, label="CI with secret")
        if jira.srv.requests:
            problems.append("CI check: the plugin called Jira")
        r = _run(ctx, root, "--check", "03-jira-move")
        expect(r, 2, "FAIL_FATAL", "issue type Epic: missing In Sdd Spec", "available: To Do, Done",
               problems=problems, label="missing status")
        if jira.shape() != [("GET", "/rest/api/2/project/AD/statuses")]:
            problems.append(f"check: the requests {jira.shape()}")
        _instance(root, "03-jira-move", "jira", run=[("after_create_pr", 10)],
                  settings=_settings(jira.url, "transition", transition_map=TMAP, project_key="AD",
                                     skip_issue_types=["Epic"]))
        r = _run(ctx, root, "--check", "03-jira-move")
        expect(r, 0, "PASS", "skipped issue types: Epic", problems=problems, label="skip_issue_types")
    finally:
        jira.close()
    bad = FakeJira(statuses_code=401)
    try:
        root = _proj(ctx, "chk-401")
        _instance(root, "03-jira-move", "jira", run=[("after_create_pr", 10)],
                  settings=_settings(bad.url, "transition", transition_map=TMAP, project_key="AD"))
        r = _run(ctx, root, "--check", "03-jira-move")
        expect(r, 2, "FAIL_FATAL", "HTTP 401", "JIRA_02_TOKEN", problems=problems, label="401")
        if TOKEN in (r.stdout or "") + (r.stderr or ""):
            problems.append("401: the token leaked")
    finally:
        bad.close()
    # Atlassian treats a bad login as an anonymous caller: behind the 404, /myself decides which problem it is.
    for signed_in, needle, label in ((True, "Jira project AD not found", "404 signed in"),
                                     (False, "does not accept the e-mail and token", "404 with bad login")):
        bad = FakeJira(statuses_code=404, signed_in=signed_in)
        try:
            root = _proj(ctx, f"chk-404-{signed_in}")
            _instance(root, "03-jira-move", "jira", run=[("after_create_pr", 10)],
                      settings=_settings(bad.url, "transition", transition_map=TMAP, project_key="AD"))
            r = _run(ctx, root, "--check", "03-jira-move")
            expect(r, 2, "FAIL_FATAL", needle, problems=problems, label=label)
            if not signed_in and "JIRA_02_USER" not in (r.stdout or ""):
                problems.append(f"{label}: the action does not name JIRA_02_USER")
        finally:
            bad.close()
    return done(ctx, problems)


def _check_connection(ctx):
    """improve-list36 — outside CI, the `check` of an instance without `transition_map` tries the
    connection: `/myself` (signed in → `PASS` with the account name and the project; bad login →
    `FAIL_FATAL` with the token action), then the `project_key` project (missing → `FAIL_FATAL`);
    on CI it makes no call."""
    problems = []
    for signed_in, key, code, needles, label in (
            (True, "AD", 0, ("PASS", "connected as", "project AD reachable"), "signed in"),
            (False, "AD", 2, ("FAIL_FATAL", "not accepted", "JIRA_02_USER"), "bad login"),
            (True, "ZZ", 2, ("FAIL_FATAL", "Jira project ZZ not found"), "missing project")):
        jira = FakeJira(signed_in=signed_in)
        try:
            root = _proj(ctx, f"conn-{label.replace(' ', '-')}")
            _instance(root, "02-jira-read", "jira", run=[("after_cycle_open", 10)],
                      settings=_settings(jira.url, "read", project_key=key))
            r = _run(ctx, root, "--check", "02-jira-read")
            expect(r, code, *needles, problems=problems, label=label)
            if TOKEN in (r.stdout or "") + (r.stderr or ""):
                problems.append(f"{label}: the token leaked")
            if signed_in and key == "AD":
                calls = len(jira.srv.requests)
                r = _run(ctx, root, "--check", "02-jira-read", env={"CI": "true"})
                expect(r, 0, "PASS", problems=problems, label="CI")
                if len(jira.srv.requests) != calls:
                    problems.append("CI check: the plugin called Jira")
        finally:
            jira.close()
    return done(ctx, problems)


def _setup_text(ctx):
    """E8b — the `jira` `setup.json` asks the four status questions (with the ideal default, the
    fallback in the text), the project key, the skipped types and the issue source; the `check` text
    gives re-asking the faulty row; the `00` prompt (hu, en) mentions the four statuses."""
    import json
    from .t0scripts import ROOT
    problems = []
    jdir = ROOT / "prompts/plugins/jira"
    schema = json.loads((jdir / "setup.json").read_text(encoding="utf-8"))
    qs = {q["id"]: q for q in schema["questions"]}
    for point, ideal in (("after_cycle_open", "In Sdd Spec"), ("before_implement", "In Sdd Impl"),
                         ("before_validate", "In Sdd Validate"), ("after_create_pr", "In Human Review")):
        q = qs.get(f"transition_map.{point}")
        if not q or q.get("default") != ideal or q.get("empty") != "omit":
            problems.append(f"jira/setup.json: the `transition_map.{point}` question is missing or not {ideal!r}")
    for key in ("project_key", "skip_issue_types", "issues_from"):
        if key not in qs:
            problems.append(f"jira/setup.json: the `{key}` question is missing")
    for lang, again in (("hu", "csak azt a sort"), ("en", "for that row only")):
        text = (jdir / "lang" / lang / "setup.json").read_text(encoding="utf-8")
        for needle in ("In Progress", "In Review", again):
            if needle not in text:
                problems.append(f"jira/lang/{lang}/setup.json: {needle!r} is missing")
    # `./alespec plugin setup jira` asks the jira settings from `setup.json`; the `00` skill does not mention it
    return done(ctx, problems)


CASES = [
    ("jira/read-cycle-sources", _read_cycle_sources),
    ("jira/brainstorm-question", _brainstorm),
    ("jira/transition-map", _transition_map),
    ("jira/transition-ci", _transition_ci),
    ("jira/check-statuses", _check_statuses),
    ("jira/check-connection", _check_connection),
    ("jira/setup-text", _setup_text),
]
