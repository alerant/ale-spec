"""T0/scripts — the two factory notifier / writer plugins, `webhook` and `jira` (`L30-D16`, E10, E18),
without a token, against a fake HTTP server.

The fake server (`http.server` on one thread, on 127.0.0.1) records every request (method,
path, headers, body) and replies by a function given per case. The plugins are called by the
point runner (`plugin-run.py`), with the factory code (`AS_PLUGIN_CODE_DIR=<repo>/prompts/plugins`);
the trial project's branch is `feature/cycle-01-ABC-123-x` (the issue key comes from the branch name).
"""

import base64
import json
import os
import socket
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .t0scripts import SCRIPTS, GIT_ENV, CI_ENV_KEYS, done, expect, git
from .t0plugins import _instance

CODES = SCRIPTS.parent / "plugins"
CYCLE = "specs/cycle-01-x"
REPORT = CYCLE + "/test-report"
BRANCH = "feature/cycle-01-ABC-123-x"
# the plugins also read the branch name from the CI environment — they must not interfere in the trial
BRANCH_ENV = ("AS_BRANCH", "GITHUB_HEAD_REF", "CI_MERGE_REQUEST_SOURCE_BRANCH_NAME", "SYSTEM_PULLREQUEST_SOURCEBRANCH",
              "CHANGE_BRANCH", "BRANCH_NAME", "GITHUB_REF_NAME", "CI_COMMIT_REF_NAME", "BUILD_SOURCEBRANCHNAME",
              "http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY")

SLACK_SECRET = "s3cr3t-slack-path-9f8e7d"
TOKEN = "tok3n-jira-c0ffee-1234"
EMAIL = "dev@example.com"


# ── the fake HTTP server ────────────────────────────────────────────────────────

class FakeServer:
    """A recording HTTP server; `reply(method, path, headers, body)` → (code, body)."""

    def __init__(self, reply=None):
        self.requests = []
        self.reply = reply or (lambda m, p, h, b: (200, "ok"))
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def _any(self):
                n = int(self.headers.get("Content-Length") or 0)
                body = self.rfile.read(n).decode("utf-8") if n else ""
                headers = {k.lower(): v for k, v in self.headers.items()}
                outer.requests.append({"method": self.command, "path": self.path, "headers": headers, "body": body})
                code, text = outer.reply(self.command, self.path, headers, body)
                data = (text if isinstance(text, str) else json.dumps(text)).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            do_GET = do_POST = do_PUT = _any

            def log_message(self, *a):
                pass

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.httpd.server_address[1]
        self.url = f"http://127.0.0.1:{self.port}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()

    def json(self, i):
        return json.loads(self.requests[i]["body"] or "{}")


def closed_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


# ── the trial project ───────────────────────────────────────────────────────────

def _project(ctx, name="proj", branch=BRANCH):
    root = ctx.workdir / name
    (root / REPORT).mkdir(parents=True, exist_ok=True)
    (root / "conventions.md").write_text("# Projekt konvenciók\n\n- **Fő branch:** `main`\n", encoding="utf-8")
    git(root, "init", "-q", "-b", "main")
    (root / "app.py").write_text("print(1)\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    git(root, "switch", "-q", "-c", branch)
    return root


def _secrets(root, **values):
    d = root / ".alespec-secrets"
    d.mkdir(exist_ok=True)
    with open(d / "plugins.env", "a", encoding="utf-8") as fh:
        for k, v in values.items():
            fh.write(f"{k}={v}\n")


def _run(ctx, root, *args, env=None, script="plugin-run.py"):
    full = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS + BRANCH_ENV:
        full.pop(k, None)
    full["NO_PROXY"] = full["no_proxy"] = "127.0.0.1,localhost"
    full["AS_PLUGIN_CODE_DIR"] = str(CODES)
    full.update(env or {})
    return ctx.run([sys.executable, str(SCRIPTS / script), *args], cwd=root, env=full,
                   stdin_devnull=True, timeout=120)


def _point(ctx, root, point, env=None):
    return _run(ctx, root, "--point", point, "--cycle-dir", CYCLE, "--no-model", env=env)


def _out(root, point, inst):
    sub = {"after_merge_deploy_test": "merge-deploy-test", "after_create_pr": "create-pr",
           "after_merge": "merge"}[point]
    return root / REPORT / sub / "plugins" / point / inst


def _no_leak(root, r, secret, problems, label):
    """The secret's value is neither in the output nor in the instance's `out_dir`."""
    text = (r.stdout or "") + (r.stderr or "")
    for p in (root / REPORT).rglob("*"):
        if p.is_file():
            text += p.read_text(encoding="utf-8", errors="replace")
    if secret in text:
        problems.append(f"{label}: the secret's value leaked")


def _write(root, rel, text="x\n"):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


# ── webhook ─────────────────────────────────────────────────────────────────────

def _webhook_slack(ctx):
    """E10 — Slack shape: `POST` to the URL held in the secret, `{"text": …}` with the cycle, the point,
    the branch and the outcome (a fresh `failed-validation-01.md` → "stopped"); `message.json`
    among the reports; the secret nowhere."""
    problems = []
    srv = FakeServer()
    try:
        root = _project(ctx)
        _write(root, REPORT + "/pr-validate/failed-validation-01.md", "# stop\n")
        _secrets(root, TEAM_SLACK_03_WEBHOOK_URL=f"{srv.url}/hook/{SLACK_SECRET}")
        _instance(root, "03-team-slack", "webhook", run=[("after_merge", 10)],
                  settings={"format": "slack", "url_env": "TEAM_SLACK_03_WEBHOOK_URL"})
        r = _point(ctx, root, "after_merge")
        expect(r, 0, "03-team-slack (webhook, command): PASS", "message.json", problems=problems, label="slack")
        if len(srv.requests) != 1:
            problems.append(f"slack: {len(srv.requests)} requests (expected 1)")
        else:
            q = srv.requests[0]
            if q["method"] != "POST" or q["path"] != f"/hook/{SLACK_SECRET}":
                problems.append(f"slack: wrong request {q['method']} {q['path']}")
            if "application/json" not in q["headers"].get("content-type", ""):
                problems.append("slack: the Content-Type is not JSON")
            body = srv.json(0)
            text = body.get("text", "")
            if set(body) != {"text"}:
                problems.append(f"slack: the body's keys {sorted(body)} (expected: text)")
            for n in ("*ale-spec cycle-01*", "after_merge", BRANCH, "stopped - human decision needed",
                      "pr-validate/failed-validation-01.md"):
                if n not in text:
                    problems.append(f"slack: {n!r} is missing from the text: {text!r}")
        if not (_out(root, "after_merge", "03-team-slack") / "message.json").is_file():
            problems.append("slack: no message.json in the out_dir")
        _no_leak(root, r, SLACK_SECRET, problems, "slack")
    finally:
        srv.close()
    return done(ctx, problems)


def _webhook_teams(ctx):
    """E10 — Teams shape: an Adaptive Card (`type: message`, `attachments[0]`), the title and the
    text in a `TextBlock`; `validation-report.md` → "passed"; own `text` template."""
    problems = []
    srv = FakeServer(lambda m, p, h, b: (202, ""))
    try:
        root = _project(ctx)
        _write(root, REPORT + "/pr-validate/validation-report.md", "# PASS\n")
        _secrets(root, TEAMS_04_WEBHOOK_URL=f"{srv.url}/workflows/abc")
        _instance(root, "04-teams", "webhook", run=[("after_create_pr", 10)],
                  settings={"format": "teams", "url_env": "TEAMS_04_WEBHOOK_URL",
                            "text": "PR ready for {branch}: {outcome} ({where}) {unknown}"})
        r = _point(ctx, root, "after_create_pr")
        expect(r, 0, "04-teams (webhook, command): PASS", problems=problems, label="teams")
        if len(srv.requests) != 1:
            problems.append(f"teams: {len(srv.requests)} requests (expected 1)")
        else:
            body = srv.json(0)
            att = (body.get("attachments") or [{}])[0]
            card = att.get("content") or {}
            texts = [b.get("text") for b in card.get("body") or []]
            if body.get("type") != "message" or att.get("contentType") != "application/vnd.microsoft.card.adaptive" \
                    or card.get("type") != "AdaptiveCard":
                problems.append(f"teams: not an Adaptive Card shape: {body}")
            if texts != ["ale-spec cycle-01", f"PR ready for {BRANCH}: passed (local) {{unknown}}"]:
                problems.append(f"teams: the card's texts {texts}")
    finally:
        srv.close()
    return done(ctx, problems)


def _webhook_ci_gate(ctx):
    """E10 — `skip_in_ci: true` + `CI=true` → `SKIPPED` with the reason, without a request; `--preflight`
    lets through on CI even without the secret (the instance does not run there); `only_in_ci` locally → `SKIPPED`."""
    problems = []
    srv = FakeServer()
    try:
        root = _project(ctx)
        _instance(root, "03-team-slack", "webhook", run=[("after_merge", 10)],
                  settings={"format": "slack", "url_env": "TEAM_SLACK_03_WEBHOOK_URL", "skip_in_ci": True})
        _secrets(root, TEAM_SLACK_03_WEBHOOK_URL=f"{srv.url}/hook/{SLACK_SECRET}")
        r = _point(ctx, root, "after_merge", env={"CI": "true"})
        expect(r, 0, "SKIPPED — skip_in_ci: true and this is a CI run", problems=problems, label="skip_in_ci")
        (root / ".alespec-secrets" / "plugins.env").unlink()
        r = _run(ctx, root, "--preflight", env={"CI": "true"})
        expect(r, 0, "skip_in_ci: true", problems=problems, label="preflight on CI")
        _instance(root, "05-ci-only", "webhook", run=[("after_create_pr", 10)],
                  settings={"format": "slack", "url_env": "CI_ONLY_05_WEBHOOK_URL", "only_in_ci": True})
        r = _point(ctx, root, "after_create_pr")
        expect(r, 0, "SKIPPED — only_in_ci: true and this is not a CI run", problems=problems, label="only_in_ci")
        if srv.requests:
            problems.append(f"{len(srv.requests)} requests went out, although the instance could not run")
    finally:
        srv.close()
    return done(ctx, problems)


def _webhook_unreachable(ctx):
    """E10 — unreachable webhook and HTTP 500: `SKIPPED` with the reason, the point does not stop; the secret
    (the URL) nowhere."""
    problems = []
    root = _project(ctx)
    _secrets(root, TEAM_SLACK_03_WEBHOOK_URL=f"http://127.0.0.1:{closed_port()}/hook/{SLACK_SECRET}")
    _instance(root, "03-team-slack", "webhook", run=[("after_merge_deploy_test", 10)],
              settings={"format": "slack", "url_env": "TEAM_SLACK_03_WEBHOOK_URL"})
    r = _point(ctx, root, "after_merge_deploy_test")
    expect(r, 0, "SKIPPED — slack webhook unreachable", problems=problems, label="unreachable")
    _no_leak(root, r, SLACK_SECRET, problems, "unreachable")
    srv = FakeServer(lambda m, p, h, b: (500, f"boom {p}"))
    try:
        root = _project(ctx, "proj2")
        _secrets(root, TEAM_SLACK_03_WEBHOOK_URL=f"{srv.url}/hook/{SLACK_SECRET}")
        _instance(root, "03-team-slack", "webhook", run=[("after_merge", 10)],
                  settings={"format": "slack", "url_env": "TEAM_SLACK_03_WEBHOOK_URL"})
        r = _point(ctx, root, "after_merge")
        expect(r, 0, "SKIPPED — slack webhook answered HTTP 500", problems=problems, label="HTTP 500")
        _no_leak(root, r, SLACK_SECRET, problems, "HTTP 500")
    finally:
        srv.close()
    return done(ctx, problems)


def _webhook_check(ctx):
    """E13, E18 — `--check`: missing secret → `FAIL_FATAL` (exit 2) with the variable name and the
    `.alespec-secrets/` action; bad `format` → `FAIL_FATAL`; with an existing secret `PASS`."""
    problems = []
    root = _project(ctx)
    _instance(root, "03-team-slack", "webhook", run=[("after_merge", 10)],
              settings={"format": "slack", "url_env": "TEAM_SLACK_03_WEBHOOK_URL"})
    r = _run(ctx, root, "--check", "03-team-slack")
    expect(r, 2, "FAIL_FATAL", "TEAM_SLACK_03_WEBHOOK_URL", ".alespec-secrets/", problems=problems, label="missing secret")
    r = _run(ctx, root, "--preflight")
    expect(r, 2, "TEAM_SLACK_03_WEBHOOK_URL", problems=problems, label="preflight")
    _secrets(root, TEAM_SLACK_03_WEBHOOK_URL=f"https://hooks.example.com/{SLACK_SECRET}")
    r = _run(ctx, root, "--check", "03-team-slack")
    expect(r, 0, "03-team-slack: PASS", problems=problems, label="existing secret")
    if SLACK_SECRET in r.stdout + r.stderr:
        problems.append("the check printed the secret")
    _instance(root, "03-team-slack", "webhook", run=[("after_merge", 10)],
              settings={"format": "discord", "url_env": "TEAM_SLACK_03_WEBHOOK_URL"})
    r = _run(ctx, root, "--check", "03-team-slack")
    expect(r, 2, "FAIL_FATAL", "format must be one of slack | teams", "./alespec plugin update 03-team-slack",
           problems=problems, label="bad format")
    return done(ctx, problems)


# ── jira ────────────────────────────────────────────────────────────────────────

def _jira_settings(srv_url, op, deployment="cloud", name="JIRA_02", **extra):
    s = {"operation": op, "base_url": srv_url, "deployment": deployment, "token_env": f"{name}_TOKEN"}
    if deployment == "cloud":
        s["user_env"] = f"{name}_USER"
    s.update(extra)
    return s


def _issue_reply(m, p, h, b):
    if m == "GET" and p.startswith("/rest/api/2/issue/ABC-123?"):
        return 200, {"key": "ABC-123", "self": "x", "fields": {
            "summary": "Login page", "status": {"name": "In Progress"}, "issuetype": {"name": "Story"},
            "assignee": {"displayName": "Dev One"}, "labels": ["web"],
            "description": "seen auth: " + h.get("authorization", "")}}
    return 404, {"errorMessages": ["nope"]}


def _jira_read(ctx):
    """E10 — `read` (Cloud): `GET /rest/api/2/issue/ABC-123?fields=…`, Basic `<e-mail>:<token>`;
    `issue.json` and `issue.md` in the `out_dir`, among the `reports`; the issue key from the branch name."""
    problems = []
    srv = FakeServer(_issue_reply)
    try:
        root = _project(ctx)
        _secrets(root, JIRA_02_USER=EMAIL, JIRA_02_TOKEN=TOKEN)
        _instance(root, "02-jira-read", "jira", run=[("after_merge_deploy_test", 10)],
                  settings=_jira_settings(srv.url, "read"))
        r = _point(ctx, root, "after_merge_deploy_test")
        expect(r, 0, "02-jira-read (jira, command): PASS — read ABC-123: Login page", "issue.json", "issue.md",
               problems=problems, label="read")
        want = "Basic " + base64.b64encode(f"{EMAIL}:{TOKEN}".encode()).decode()
        if len(srv.requests) != 1:
            problems.append(f"read: {len(srv.requests)} requests (expected 1)")
        else:
            q = srv.requests[0]
            if q["method"] != "GET" or not q["path"].startswith("/rest/api/2/issue/ABC-123?fields=summary,status"):
                problems.append(f"read: wrong request {q['method']} {q['path']}")
            if q["headers"].get("authorization") != want:
                problems.append(f"read: wrong Authorization: {q['headers'].get('authorization')!r}")
        out = _out(root, "after_merge_deploy_test", "02-jira-read")
        try:
            data = json.loads((out / "issue.json").read_text(encoding="utf-8"))
            md = (out / "issue.md").read_text(encoding="utf-8")
            if data.get("key") != "ABC-123" or data["fields"]["status"]["name"] != "In Progress":
                problems.append(f"read: issue.json tartalma {data}")
            for n in ("# ABC-123: Login page", "**Status:** In Progress", "**Assignee:** Dev One"):
                if n not in md:
                    problems.append(f"read: {n!r} is missing from issue.md")
        except (OSError, ValueError, KeyError) as e:
            problems.append(f"read: missing / faulty issue.json / issue.md ({e})")
        _no_leak(root, r, TOKEN, problems, "read")
    finally:
        srv.close()
    return done(ctx, problems)


def _jira_mask(ctx):
    """E10, E13 — Data Center: Bearer PAT; the server sends the header back in the description — the token
    is `***` in `result.json`, `issue.json` and `issue.md`."""
    problems = []
    srv = FakeServer(_issue_reply)
    try:
        root = _project(ctx)
        _secrets(root, JIRA_02_TOKEN=TOKEN)
        _instance(root, "02-jira-read", "jira", run=[("after_merge", 10)],
                  settings=_jira_settings(srv.url, "read", deployment="datacenter"))
        r = _point(ctx, root, "after_merge")
        expect(r, 0, "PASS — read ABC-123", problems=problems, label="datacenter")
        if srv.requests and srv.requests[0]["headers"].get("authorization") != f"Bearer {TOKEN}":
            problems.append("datacenter: the Authorization is not a Bearer PAT")
        md = (_out(root, "after_merge", "02-jira-read") / "issue.md").read_text(encoding="utf-8")
        if "seen auth: Bearer ***" not in md:
            problems.append(f"datacenter: the token is not masked in issue.md: {md[-120:]!r}")
        _no_leak(root, r, TOKEN, problems, "datacenter")
    finally:
        srv.close()
    return done(ctx, problems)


def _jira_comment(ctx):
    """E10 — `comment` (Data Center): `POST /rest/api/2/issue/ABC-123/comment` `{"body": …}` from the
    template (`{issue}`, `{point}`, `{outcome}`), Bearer PAT."""
    problems = []
    srv = FakeServer(lambda m, p, h, b: (201, {"id": "1"}))
    try:
        root = _project(ctx)
        _write(root, REPORT + "/dev-test/dev-test-report.md", "# ok\n")
        _secrets(root, JIRA_COMMENT_02_TOKEN=TOKEN)
        _instance(root, "02-jira-comment", "jira", run=[("after_merge_deploy_test", 10)],
                  settings=_jira_settings(srv.url, "comment", deployment="datacenter", name="JIRA_COMMENT_02",
                                          text="{issue}: {point} {outcome}"))
        r = _point(ctx, root, "after_merge_deploy_test")
        expect(r, 0, "PASS — comment added to ABC-123", problems=problems, label="comment")
        if len(srv.requests) != 1:
            problems.append(f"comment: {len(srv.requests)} requests (expected 1)")
        else:
            q = srv.requests[0]
            if q["method"] != "POST" or q["path"] != "/rest/api/2/issue/ABC-123/comment":
                problems.append(f"comment: wrong request {q['method']} {q['path']}")
            if q["headers"].get("authorization") != f"Bearer {TOKEN}":
                problems.append("comment: not a Bearer PAT")
            if srv.json(0) != {"body": "ABC-123: after_merge_deploy_test passed"}:
                problems.append(f"comment: the body {srv.json(0)}")
    finally:
        srv.close()
    return done(ctx, problems)


def _transitions_reply(m, p, h, b):
    if p == "/rest/api/2/issue/ABC-123/transitions":
        if m == "GET":
            return 200, {"transitions": [{"id": "11", "name": "Start", "to": {"name": "In Progress"}},
                                         {"id": "31", "name": "Finish", "to": {"name": "Done"}}]}
        return 204, ""
    return 404, "{}"


def _jira_transition(ctx):
    """E10 — `transition` (Cloud): name → id at the transitions endpoint (it also matches the target
    status's name), then `POST {"transition": {"id": "31"}}`; unknown name → `SKIPPED` with the choices."""
    problems = []
    srv = FakeServer(_transitions_reply)
    try:
        root = _project(ctx)
        _secrets(root, JIRA_05_USER=EMAIL, JIRA_05_TOKEN=TOKEN)
        _instance(root, "05-jira-done", "jira", run=[("after_create_pr", 10)],
                  settings=_jira_settings(srv.url, "transition", name="JIRA_05", transition="done"))
        r = _point(ctx, root, "after_create_pr")
        expect(r, 0, "PASS — ABC-123 moved by transition 'Finish'", problems=problems, label="transition")
        shape = [(q["method"], q["path"]) for q in srv.requests]
        if shape != [("GET", "/rest/api/2/issue/ABC-123/transitions"), ("POST", "/rest/api/2/issue/ABC-123/transitions")]:
            problems.append(f"transition: the requests {shape}")
        elif srv.json(1) != {"transition": {"id": "31"}}:
            problems.append(f"transition: the body {srv.json(1)}")
        root = _project(ctx, "proj2")
        _secrets(root, JIRA_05_USER=EMAIL, JIRA_05_TOKEN=TOKEN)
        _instance(root, "05-jira-done", "jira", run=[("after_create_pr", 10)],
                  settings=_jira_settings(srv.url, "transition", name="JIRA_05", transition="Closed"))
        r = _point(ctx, root, "after_create_pr")
        expect(r, 0, "SKIPPED — jira transition on ABC-123: no transition named 'Closed'", "Start, Finish",
               problems=problems, label="unknown transition")
    finally:
        srv.close()
    return done(ctx, problems)


def _jira_skips(ctx):
    """E10 — `SKIPPED` with the reason, the point does not stop: no issue key in the branch (without a request);
    `skip_in_ci: true` + `CI=true` on `after_merge` (without a request); unreachable server;
    HTTP 401 — the token nowhere."""
    problems = []
    srv = FakeServer(lambda m, p, h, b: (401, {"errorMessages": ["bad " + h.get("authorization", "")]}))
    try:
        root = _project(ctx, "nokey", branch="feature/cycle-01-x")
        _secrets(root, JIRA_02_TOKEN=TOKEN)
        _instance(root, "02-jira-comment", "jira", run=[("after_merge", 10)],
                  settings=_jira_settings(srv.url, "comment", deployment="datacenter"))
        r = _point(ctx, root, "after_merge")
        expect(r, 0, "SKIPPED — no Jira issue key", "'feature/cycle-01-x'", problems=problems, label="no issue key")
        root = _project(ctx, "ci")
        _secrets(root, JIRA_02_TOKEN=TOKEN)
        _instance(root, "05-jira-done", "jira", run=[("after_merge", 10)],
                  settings=_jira_settings(srv.url, "transition", deployment="datacenter", transition="Done",
                                          skip_in_ci=True))
        r = _point(ctx, root, "after_merge", env={"CI": "true"})
        expect(r, 0, "SKIPPED — skip_in_ci: true and this is a CI run", problems=problems, label="skip_in_ci")
        if srv.requests:
            problems.append(f"{len(srv.requests)} requests went out on a skipped run")
        root = _project(ctx, "http401")
        _secrets(root, JIRA_02_TOKEN=TOKEN)
        _instance(root, "02-jira-comment", "jira", run=[("after_merge", 10)],
                  settings=_jira_settings(srv.url, "comment", deployment="datacenter"))
        r = _point(ctx, root, "after_merge")
        expect(r, 0, "SKIPPED — jira comment on ABC-123: Jira answered HTTP 401", "check the token",
               problems=problems, label="HTTP 401")
        _no_leak(root, r, TOKEN, problems, "HTTP 401")
    finally:
        srv.close()
    root = _project(ctx, "down")
    _secrets(root, JIRA_02_TOKEN=TOKEN)
    _instance(root, "02-jira-comment", "jira", run=[("after_merge", 10)],
              settings=_jira_settings(f"http://127.0.0.1:{closed_port()}", "comment", deployment="datacenter"))
    r = _point(ctx, root, "after_merge")
    expect(r, 0, "SKIPPED — jira comment on ABC-123: Jira unreachable", problems=problems, label="unreachable")
    _no_leak(root, r, TOKEN, problems, "unreachable")
    return done(ctx, problems)


def _jira_preflight(ctx):
    """E18 — with `JIRA_COMMENT_02_TOKEN` missing, `--preflight` stops (exit 2) with the name and the
    action, `--check` too; with an existing secret it lets through; incomplete settings → `FAIL_FATAL` with the
    `./alespec plugin update <instance>` action."""
    problems = []
    root = _project(ctx)
    _instance(root, "02-jira-comment", "jira", run=[("after_merge", 10)],
              settings=_jira_settings("https://jira.example.com", "comment", deployment="datacenter",
                                      name="JIRA_COMMENT_02"))
    r = _run(ctx, root, "--preflight")
    expect(r, 2, "JIRA_COMMENT_02_TOKEN", ".alespec-secrets/", problems=problems, label="preflight, missing secret")
    r = _run(ctx, root, "--check", "02-jira-comment")
    expect(r, 2, "FAIL_FATAL", "JIRA_COMMENT_02_TOKEN", problems=problems, label="check, missing secret")
    _secrets(root, JIRA_COMMENT_02_TOKEN=TOKEN)
    # the preflight does not try the connection (`AS_PLUGIN_PREFLIGHT`): jira.example.com need not be reachable
    r = _run(ctx, root, "--preflight")
    expect(r, 0, "02-jira-comment (jira): PASS", problems=problems, label="preflight, existing secret")
    if TOKEN in r.stdout + r.stderr:
        problems.append("the preflight printed the token")
    _instance(root, "03-jira-cloud", "jira", run=[("after_merge", 20)],
              settings={"operation": "transition", "base_url": "https://jira.example.com", "deployment": "cloud",
                        "token_env": "JIRA_CLOUD_03_TOKEN"})
    r = _run(ctx, root, "--check", "03-jira-cloud")
    expect(r, 2, "FAIL_FATAL", "user_env is empty", "./alespec plugin update 03-jira-cloud", problems=problems,
           label="incomplete settings")
    return done(ctx, problems)


def _validate_selftest(ctx):
    """L30-D12 — the two factory codes pass the loader's `validate` and `selftest` (with the defaults
    `check` is `FAIL_FATAL` — environmental, a warning line, not a failure)."""
    problems = []
    for name in ("webhook", "jira"):
        d = str(CODES / name)
        r = _run(ctx, ctx.workdir, "validate", d, script="plugin_loader.py")
        version = json.loads((CODES / name / "plugin.json").read_text(encoding="utf-8"))["version"]
        expect(r, 0, f"`{name}` (command, {version})", problems=problems, label=f"{name} validate")
        r = _run(ctx, ctx.workdir, "selftest", d, script="plugin_loader.py")
        expect(r, 0, f"`{name}`", problems=problems, label=f"{name} selftest")
        # only the setting questions (`setup.json`) may be in the `lang/` folder — the run's texts are English
        extra = sorted(p.relative_to(CODES / name).as_posix() for p in (CODES / name / "lang").rglob("*")
                       if p.is_file() and p.name != "setup.json") if (CODES / name / "lang").exists() else []
        if extra:
            problems.append(f"{name}: the lang/ folder holds more than setup.json: {extra}")
    return done(ctx, problems)


CASES = [
    ("webhook/slack-payload", _webhook_slack),
    ("webhook/teams-payload", _webhook_teams),
    ("webhook/ci-gate", _webhook_ci_gate),
    ("webhook/unreachable", _webhook_unreachable),
    ("webhook/check-secret", _webhook_check),
    ("jira/read-cloud", _jira_read),
    ("jira/mask-datacenter", _jira_mask),
    ("jira/comment", _jira_comment),
    ("jira/transition", _jira_transition),
    ("jira/skips", _jira_skips),
    ("jira/preflight-secret", _jira_preflight),
    ("notify-plugins/validate-selftest", _validate_selftest),
]
