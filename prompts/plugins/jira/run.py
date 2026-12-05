#!/usr/bin/env python3
"""jira — one Jira operation per instance (ale-spec plugin, contract 1).

The issue key comes from the cycle's branch name (the branch template's `<jira>` placeholder,
see `cycle-open.py --jira`): the first match of `issue_pattern` in the current branch; when
the branch has none (or HEAD is detached on CI), the cycle folder's name is tried. No key ->
`SKIPPED` with the reason. Jira REST API v2.

plugin_settings
    operation      read | comment | transition
                     read        GET the issue; writes `<out_dir>/issue.json` (key, self and the
                                 fields) and `<out_dir>/issue.md` (a short summary), both listed in
                                 `reports`, so a later plugin can read them
                     comment     POST a comment rendered from `text`
                     transition  look up the transition by NAME (`transition`, case-insensitive,
                                 also matching the target status name) on the transitions
                                 endpoint, then POST its id
    base_url       e.g. https://example.atlassian.net (no trailing /rest/...)
    deployment     cloud      -> Basic auth with `<e-mail>:<API token>`
                   datacenter -> Bearer auth with a personal access token (PAT)
    user_env       cloud only: the NAME of the variable that holds the account e-mail
    token_env      the NAME of the secret that holds the API token / PAT, e.g. JIRA_COMMENT_02_TOKEN
    issue_pattern  regex for the issue key (default `[A-Z][A-Z0-9]+-\\d+`)
    text           comment template; placeholders: {issue} {cycle} {cycle_dir} {point} {phase}
                   {branch} {outcome} {where} {instance}; an unknown placeholder stays as it is
    transition     the transition name for `operation: transition` (e.g. "In Progress", "Done")
    fields         comma-separated field list for `read`
    skip_in_ci     true = never runs on a CI runner (CI=true / AS_CI_RUN=1) — set it for a
                   merge-bound transition at `after_merge` (on CI that anchor closes the PR
                   round, no merge happened)
    only_in_ci     true = runs only on a CI runner
    http_timeout   seconds per HTTP call (default 20)

{outcome}: the newest `failed-validation-NN.md` of the anchor's folder under
`<cycle>/test-report/` (dev-test/ for after_merge_deploy_test, pr-validate/ then validate/ for
the others) that is newer than the folder's report -> "stopped - human decision needed (...)";
a report -> "passed"; nothing -> "finished"; at `after_merge` on CI "PR round closed (CI, no
merge); " is put in front.

Errors: the server unreachable, an HTTP error, no key, an unknown transition name -> `SKIPPED`
with the reason (the token is never printed; every secret read is masked in the answer and the
reports). Missing or invalid settings -> `FAIL_FATAL` with `/as-project-setup <instance>`.

action: check — the settings complete and the secrets set -> PASS, else FAIL_FATAL naming the
variable. With `skip_in_ci` on a CI runner it passes; with `only_in_ci` off a CI runner a
missing secret is allowed (it lives in the CI secret store). The check never calls Jira.
"""

import base64
import json
import os
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import alespec_plugin as ap

OPERATIONS = ("read", "comment", "transition")
DEPLOYMENTS = ("cloud", "datacenter")
POINT_FOLDERS = {"after_merge_deploy_test": ("dev-test",)}
REPORT_NAMES = ("validation-report.md", "dev-test-report.md")


class Skip(Exception):
    pass


class _Keep(dict):
    def __missing__(self, key):
        return "{" + key + "}"


def render(template, values):
    try:
        return str(template or "").format_map(_Keep(values))
    except (ValueError, IndexError):
        return str(template or "")


def git_branch(root):
    try:
        r = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=str(root),
                           capture_output=True, text=True, timeout=30)
        name = r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        name = ""
    return "" if name == "HEAD" else name


def current_branch(root):
    for var in ("AS_BRANCH", "GITHUB_HEAD_REF", "CI_MERGE_REQUEST_SOURCE_BRANCH_NAME",
                "SYSTEM_PULLREQUEST_SOURCEBRANCH", "CHANGE_BRANCH", "BRANCH_NAME"):
        if os.environ.get(var):
            return re.sub(r"^refs/heads/", "", os.environ[var])
    name = git_branch(root)
    if name:
        return name
    for var in ("GITHUB_REF_NAME", "CI_COMMIT_REF_NAME", "BUILD_SOURCEBRANCHNAME"):
        if os.environ.get(var):
            return os.environ[var]
    return ""


def outcome(root, cycle_dir, point):
    words = ""
    if cycle_dir:
        base = Path(root) / cycle_dir / "test-report"
        for name in POINT_FOLDERS.get(point, ("pr-validate", "validate")):
            folder = base / name
            if not folder.is_dir():
                continue
            fails = sorted(list(folder.glob("failed-validation-*.md")) + list(folder.glob("round-*/failed-validation-*.md")),
                           key=lambda p: p.stat().st_mtime)
            reps = [folder / n for n in REPORT_NAMES if (folder / n).is_file()]
            newest = max((p.stat().st_mtime for p in reps), default=None)
            if fails and (newest is None or fails[-1].stat().st_mtime >= newest):
                words = f"stopped - human decision needed ({fails[-1].relative_to(Path(root)).as_posix()})"
            elif reps:
                words = "passed"
            break
    words = words or "finished"
    if point == "after_merge" and ap.in_ci():
        words = "PR round closed (CI, no merge); " + words
    return words


def setup_hint(ctx):
    return f"Run /as-project-setup {ctx.instance} to fix the settings in .alespec-plugins/{ctx.instance}/config.json."


def settings_problem(s):
    """The first problem of the settings (text), or None."""
    op = str(s.get("operation") or "").strip().lower()
    if op not in OPERATIONS:
        return f"operation must be one of {' | '.join(OPERATIONS)}, got {op or 'nothing'!r}"
    if not re.match(r"^https?://\S+$", str(s.get("base_url") or "").strip()):
        return "base_url is missing or not an http(s) URL"
    dep = str(s.get("deployment") or "").strip().lower()
    if dep not in DEPLOYMENTS:
        return f"deployment must be one of {' | '.join(DEPLOYMENTS)}, got {dep or 'nothing'!r}"
    if not str(s.get("token_env") or "").strip():
        return "token_env is empty - the name of the token secret is missing"
    if dep == "cloud" and not str(s.get("user_env") or "").strip():
        return "user_env is empty - Jira Cloud needs the name of the variable holding the account e-mail"
    if op == "transition" and not str(s.get("transition") or "").strip():
        return "transition is empty - the name of the transition to perform is missing"
    if op == "comment" and not str(s.get("text") or "").strip():
        return "text is empty - the comment template is missing"
    try:
        re.compile(str(s.get("issue_pattern") or ""))
    except re.error as e:
        return f"issue_pattern is not a valid regex ({e})"
    if not str(s.get("issue_pattern") or "").strip():
        return "issue_pattern is empty"
    if s.get("skip_in_ci") and s.get("only_in_ci"):
        return "skip_in_ci and only_in_ci are both true"
    return None


def needed_secrets(s):
    names = [str(s["token_env"]).strip()]
    if str(s.get("deployment")).strip().lower() == "cloud":
        names.insert(0, str(s["user_env"]).strip())
    return names


def check(ctx, s):
    problem = settings_problem(s)
    if problem:
        ctx.finish(ap.FAIL_FATAL, problem, instructions=setup_hint(ctx))
    if s.get("skip_in_ci") and ap.in_ci():
        ctx.finish(ap.PASS, "skip_in_ci: true - this instance does not run on CI, the secrets are not needed here")
    missing = [n for n in needed_secrets(s) if not ctx.has_secret(n)]
    if missing:
        names = ", ".join(missing)
        if s.get("only_in_ci") and not ap.in_ci():
            ctx.finish(ap.PASS, f"settings complete; {names} not set locally (only_in_ci: must be in the CI secret store)")
        ctx.finish(ap.FAIL_FATAL, f"secret {names} is not set (jira {s['operation']})",
                   instructions="Put " + " and ".join(f"{n}=..." for n in missing)
                                + " into .alespec-secrets/local.env (create the file if missing; on CI: add them to the CI secret store / environment).")
    ctx.finish(ap.PASS, f"jira {s['operation']} configured ({s['deployment']}, {', '.join(needed_secrets(s))} set)")


class Jira:
    def __init__(self, ctx, s):
        self.base = str(s["base_url"]).strip().rstrip("/")
        self.timeout = float(s.get("http_timeout") or 20)
        token = ctx.secret(str(s["token_env"]).strip())
        if str(s["deployment"]).strip().lower() == "cloud":
            user = ctx.secret(str(s["user_env"]).strip())
            self.auth = "Basic " + base64.b64encode(f"{user}:{token}".encode("utf-8")).decode("ascii")
        else:
            self.auth = "Bearer " + token

    def call(self, method, path, body=None):
        url = self.base + path
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(url, data=data, method=method,
                                     headers={"Authorization": self.auth, "Accept": "application/json",
                                              "Content-Type": "application/json", "User-Agent": "ale-spec-jira"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            hint = " (check the token and its permissions)" if e.code in (401, 403) else ""
            raise Skip(f"Jira answered HTTP {e.code} on {method} {path}{hint}")
        except (urllib.error.URLError, OSError, ValueError) as e:
            raise Skip(f"Jira unreachable at {self.base} ({getattr(e, 'reason', e)})")
        try:
            return json.loads(raw) if raw.strip() else {}
        except ValueError:
            raise Skip(f"Jira answered non-JSON on {method} {path}")


def _name(v):
    if isinstance(v, dict):
        return v.get("displayName") or v.get("name") or v.get("value") or v.get("key") or ""
    if isinstance(v, list):
        return ", ".join(_name(x) for x in v)
    return "" if v is None else str(v)


def op_read(ctx, s, jira, key):
    fields = ",".join(f.strip() for f in str(s.get("fields") or "").split(",") if f.strip())
    q = "?fields=" + urllib.parse.quote(fields, safe=",") if fields else ""
    data = jira.call("GET", f"/rest/api/2/issue/{urllib.parse.quote(key)}{q}")
    f = data.get("fields") or {}
    (ctx.out_dir / "issue.json").write_text(json.dumps({"key": data.get("key", key), "self": data.get("self"),
                                                        "fields": f}, ensure_ascii=False, indent=2) + "\n",
                                            encoding="utf-8")
    lines = [f"# {data.get('key', key)}: {_name(f.get('summary'))}", ""]
    for label, name in (("Status", "status"), ("Type", "issuetype"), ("Priority", "priority"),
                        ("Assignee", "assignee"), ("Reporter", "reporter"), ("Labels", "labels")):
        if f.get(name):
            lines.append(f"- **{label}:** {_name(f[name])}")
    if f.get("description"):
        lines += ["", "## Description", "", str(f["description"]) if not isinstance(f["description"], dict)
                  else json.dumps(f["description"], ensure_ascii=False)]
    (ctx.out_dir / "issue.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    ctx.finish(ap.PASS, f"read {key}: {_name(f.get('summary'))}"[:300], reports=["issue.json", "issue.md"])


def op_comment(ctx, s, jira, key, values):
    text = render(s.get("text"), values)
    jira.call("POST", f"/rest/api/2/issue/{urllib.parse.quote(key)}/comment", {"body": text})
    ctx.finish(ap.PASS, f"comment added to {key}")


def op_transition(ctx, s, jira, key):
    want = str(s.get("transition")).strip()
    path = f"/rest/api/2/issue/{urllib.parse.quote(key)}/transitions"
    data = jira.call("GET", path)
    found = None
    names = []
    for t in data.get("transitions") or []:
        names.append(str(t.get("name")))
        if want.lower() in (str(t.get("name", "")).lower(), str((t.get("to") or {}).get("name", "")).lower()):
            found = t
            break
    if not found:
        raise Skip(f"no transition named {want!r} on {key} now (available: {', '.join(names) or 'none'})")
    jira.call("POST", path, {"transition": {"id": str(found.get("id"))}})
    ctx.finish(ap.PASS, f"{key} moved by transition {found.get('name')!r}")


def main():
    ctx = ap.context()
    s = ctx.settings()
    if ctx.action == "check":
        check(ctx, s)
    if ctx.action == "teardown":
        ctx.finish(ap.SKIPPED, "jira has nothing to tear down")
    problem = settings_problem(s)
    if problem:
        ctx.finish(ap.FAIL_FATAL, problem, instructions=setup_hint(ctx))
    if s.get("skip_in_ci") and ap.in_ci():
        ctx.finish(ap.SKIPPED, "skip_in_ci: true and this is a CI run - Jira not called")
    if s.get("only_in_ci") and not ap.in_ci():
        ctx.finish(ap.SKIPPED, "only_in_ci: true and this is not a CI run - Jira not called")
    missing = [n for n in needed_secrets(s) if not ctx.has_secret(n)]
    if missing:
        ctx.finish(ap.SKIPPED, f"secret {', '.join(missing)} is not set - Jira not called",
                   instructions="Put " + " and ".join(f"{n}=..." for n in missing) + " into .alespec-secrets/local.env "
                                "(on CI: the secret store).")
    cycle = ctx.cycle or {}
    point = ctx.point or {}
    branch = current_branch(ctx.project_root)
    pattern = re.compile(str(s["issue_pattern"]))
    m = pattern.search(branch or "") or pattern.search(Path(cycle.get("dir") or "").name)
    if not m:
        ctx.finish(ap.SKIPPED, f"no Jira issue key ({s['issue_pattern']}) in the branch name {branch or '(none)'!r}"
                               " - Jira not called")
    key = m.group(0)
    cdir = cycle.get("dir") or ""
    values = {"issue": key, "cycle": cycle.get("id") or (Path(cdir).name if cdir else "-"),
              "cycle_dir": cdir or "-", "point": point.get("name") or "-", "phase": point.get("phase") or "-",
              "branch": branch or "-", "outcome": outcome(ctx.project_root, cdir, point.get("name")),
              "where": "CI" if ap.in_ci() else "local", "instance": ctx.instance}
    jira = Jira(ctx, s)
    op = str(s["operation"]).strip().lower()
    try:
        if op == "read":
            op_read(ctx, s, jira, key)
        elif op == "comment":
            op_comment(ctx, s, jira, key, values)
        else:
            op_transition(ctx, s, jira, key)
    except Skip as e:
        ctx.finish(ap.SKIPPED, f"jira {op} on {key}: {e}")


if __name__ == "__main__":
    main()
