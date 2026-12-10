#!/usr/bin/env python3
"""jira — one Jira operation per instance (ale-spec plugin, contract 1).

Which issues (`issues_from`):
    branch         (default, the 1.0.0 behaviour) the issue key comes from the cycle's branch name
                   (the branch template's `<jira>` placeholder, see `cycle-open.py --jira`): the
                   first match of `issue_pattern` in the current branch; when the branch has none
                   (or HEAD is detached on CI), the cycle folder's name is tried. No key ->
                   `SKIPPED` with the reason.
    cycle-sources  the rows of the `Jira-jegyek` / `Jira issues` table of the cycle's
                   `cycle-sources.md` (read by `alespec_plugin.cycle_sources`). A missing file or an
                   empty table -> `SKIPPED` with the reason. `comment` always uses the branch key.
A question of `/as-brainstorm` (the `brainstorm_sources` anchor, no cycle, the question in `point.query`), only
for a `read` instance (any other operation -> `SKIPPED`): the issue keys in the question are read as
`cycle-sources` reads them (one key with its neighbours, several keys exactly those); otherwise a JQL search
(`text ~ "<question>"` within `project_key` when set, newest first — or the question's own JQL after `jql:`)
reads at most `search_limit` issues. Reports: `issues.json`, `issues.md`. There a failure only warns.
Jira REST API v2.

plugin_settings
    operation      read | comment | transition
                     read        branch: GET the issue; writes `<out_dir>/issue.json` (key, self and
                                 the fields) and `<out_dir>/issue.md`, both listed in `reports`.
                                 cycle-sources: ONE row -> that issue and its neighbours: an epic's
                                 children (JQL `parent = <key>`: Cloud `GET /rest/api/2/search/jql`,
                                 datacenter `GET /rest/api/2/search`, there `"Epic Link" = <key>`
                                 too when `parent` finds none), another issue's linked issues
                                 (issue links); SEVERAL rows -> exactly those issues. Writes
                                 `<out_dir>/issues.json` (`{"issues": [{key, role, type, title,
                                 status, fields}]}`, role main | given | child | linked) and
                                 `<out_dir>/issues.md`. A neighbour that cannot be read is a
                                 `warnings` line; the first issue unreadable -> `SKIPPED`.
                     comment     POST a comment rendered from `text`
                     transition  look up the transition by NAME (case-insensitive, also matching the
                                 target status name) on the transitions endpoint, then POST its id.
                                 The name: `transition_map[<point>]` when `transition_map` is set
                                 (a point not in the map -> `SKIPPED`), else `transition`.
                                 cycle-sources: ONE row -> that issue and its neighbours, found as
                                 `read` finds them; SEVERAL rows -> exactly those issues.
    base_url       e.g. https://example.atlassian.net (no trailing /rest/...)
    deployment     cloud      -> Basic auth with `<e-mail>:<API token>`
                   datacenter -> Bearer auth with a personal access token (PAT)
    user_env       cloud only: the NAME of the variable that holds the account e-mail
    token_env      the NAME of the secret that holds the API token / PAT, e.g. JIRA_COMMENT_TOKEN
    issue_pattern  regex for the issue key (default `[A-Z][A-Z0-9]+-\\d+`)
    issues_from    branch | cycle-sources (see above; default branch)
    text           comment template; placeholders: {issue} {cycle} {cycle_dir} {point} {phase}
                   {branch} {outcome} {where} {instance}; an unknown placeholder stays as it is
    transition     the transition name for `operation: transition` (e.g. "In Progress", "Done")
    transition_map {point: transition or target status name}, e.g. {"after_cycle_open":
                   "In Sdd Spec", "before_implement": "In Sdd Impl", "before_validate":
                   "In Sdd Validate", "after_create_pr": "In Human Review"}; needs `project_key`
    project_key    the Jira project key (e.g. AD); the check reads the project's statuses with it
    skip_issue_types  issue types left out of the transition (e.g. ["Epic"]: its workflow has no
                   such status); named in the report
    fields         comma-separated field list for `read`
    skip_in_ci     true = never runs on a CI runner (CI=true / AS_CI_RUN=1) — set it for a
                   merge-bound transition at `after_merge` (on CI that anchor closes the PR
                   round, no merge happened)
    only_in_ci     true = runs only on a CI runner
    search_limit   the most issues one brainstorm question reads, 1-50 (default 10)
    http_timeout   seconds per HTTP call (default 20)

Transition of several issues: an issue already in the target status is a success without a POST;
an issue whose workflow has no such transition now, or whose call fails, is left out and named in
`warnings` with the reason. At least one moved or already there -> `PASS`; none -> `SKIPPED`.
A stopped run (`point.stopped`, e.g. `after_create_pr --stopped`) -> `SKIPPED` (`stopped run - no
transition`). On a CI runner `before_validate` -> `SKIPPED` (the PR round reruns the validation
anchors; the issue already in review must not move back).

{outcome}: the newest `failed-validation-NN.md` of the anchor's folder under
`<cycle>/test-report/` (dev-test/ for after_merge_deploy_test, pr-validate/ then validate/ for
the others) that is newer than the folder's report -> "stopped - human decision needed (...)";
a report -> "passed"; nothing -> "finished"; at `after_merge` on CI "PR round closed (CI, no
merge); " is put in front.

Errors: the server unreachable, an HTTP error, no key, an unknown transition name -> `SKIPPED`
with the reason (the token is never printed; every secret read is masked in the answer and the
reports). Missing or invalid settings -> `FAIL_FATAL` with `./alespec plugin update <instance>`.

action: check — the settings complete and the secrets set -> PASS, else FAIL_FATAL naming the
variable. With `skip_in_ci` on a CI runner it passes; with `only_in_ci` off a CI runner a
missing secret is allowed (it lives in the CI secret store). On a CI runner the check never
calls Jira. Off a CI runner, for a `transition` instance with `transition_map`, it calls
`GET /rest/api/2/project/<project_key>/statuses`: a status of the map missing for an issue type
(not in `skip_issue_types`) -> FAIL_FATAL naming the type, the missing status and the available
ones; HTTP 401/403, or a 404 while /myself refuses the login (Atlassian answers a wrong login anonymously),
-> FAIL_FATAL with the token's next step. Every other instance off a CI runner (and not in the preflight,
`AS_PLUGIN_PREFLIGHT=1`) tries the connection:
`GET /rest/api/2/myself` (401/403/404 -> FAIL_FATAL with the token's next step), then, with a
`project_key`, `GET /rest/api/2/project/<key>` (404 -> FAIL_FATAL: the project not found).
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
ISSUES_FROM = ("branch", "cycle-sources")
BRAINSTORM = "brainstorm_sources"
SEARCH_LIMIT = 10
POINT_FOLDERS = {"after_merge_deploy_test": ("dev-test",)}
REPORT_NAMES = ("validation-report.md", "dev-test-report.md")


class Skip(Exception):
    pass


class JiraHTTPError(Exception):
    def __init__(self, code):
        super().__init__(f"HTTP {code}")
        self.code = code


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
    return f"Run ./alespec plugin update {ctx.instance} to fix the settings in {ctx.instance_dir}/config.json."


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
    src = str(s.get("issues_from") or "branch").strip().lower()
    if src not in ISSUES_FROM:
        return f"issues_from must be one of {' | '.join(ISSUES_FROM)}, got {src!r}"
    tmap = s.get("transition_map") or {}
    if not isinstance(tmap, dict) or not all(isinstance(k, str) and re.match(r"^[a-z][a-z_]*$", k)
                                             and isinstance(v, str) and v.strip() for k, v in tmap.items()):
        return "transition_map must be an object of point name -> transition / status name (non-empty)"
    if tmap and not re.match(r"^[A-Z][A-Z0-9_]*$", str(s.get("project_key") or "").strip()):
        return "project_key is missing or not a Jira project key - transition_map needs it"
    skips = s.get("skip_issue_types") or []
    if not isinstance(skips, list) or not all(isinstance(x, str) for x in skips):
        return "skip_issue_types must be a list of issue type names"
    if op == "transition" and not tmap and not str(s.get("transition") or "").strip():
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
    limit = s.get("search_limit", SEARCH_LIMIT)
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 50:
        return "search_limit must be a whole number from 1 to 50"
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
    if str(s["operation"]).strip().lower() == "transition" and s.get("transition_map") and not ap.in_ci():
        check_statuses(ctx, s)
    if not ap.in_ci() and not os.environ.get("AS_PLUGIN_PREFLIGHT"):
        check_connection(ctx, s)
    ctx.finish(ap.PASS, f"jira {s['operation']} configured ({s['deployment']}, {', '.join(needed_secrets(s))} set)")


def check_connection(ctx, s):
    """Off CI, every instance: the login (`/myself`), then the project if one is set."""
    jira = Jira(ctx, s)
    try:
        me = jira.call("GET", "/rest/api/2/myself", raise_http=True) or {}
    except JiraHTTPError as e:
        if e.code in (401, 403, 404):
            ctx.finish(ap.FAIL_FATAL, f"Jira answered HTTP {e.code} on the login - the token or the e-mail is not accepted",
                       instructions=auth_hint(s))
        ctx.finish(ap.FAIL_FATAL, f"Jira answered HTTP {e.code} on the login",
                   instructions="Check base_url (the Jira root, e.g. https://yourcompany.atlassian.net), then run the check again.")
    except Skip as e:
        ctx.finish(ap.FAIL_FATAL, str(e), instructions="Check base_url and the network, then run the check again.")
    who = (me.get("displayName") if isinstance(me, dict) else "") or "the account"
    key = str(s.get("project_key") or "").strip()
    if key:
        try:
            jira.call("GET", f"/rest/api/2/project/{urllib.parse.quote(key)}", raise_http=True)
        except JiraHTTPError as e:
            if e.code == 404:
                ctx.finish(ap.FAIL_FATAL, f"Jira project {key} not found for {who} (HTTP 404)", instructions=setup_hint(ctx))
            ctx.finish(ap.FAIL_FATAL, f"Jira answered HTTP {e.code} on project {key}",
                       instructions="Check the account's access to the project, then run the check again.")
        except Skip as e:
            ctx.finish(ap.FAIL_FATAL, str(e), instructions="Check base_url and the network, then run the check again.")
    ctx.finish(ap.PASS, f"jira {s['operation']} configured ({s['deployment']}); connected as {who}"
               + (f", project {key} reachable" if key else ""))


def auth_hint(s):
    names = needed_secrets(s)
    return ("Check " + " and ".join(names) + " in .alespec-secrets/local.env: "
            + ("the _USER line holds the account's e-mail, the _TOKEN line an API token of the same account"
               " (id.atlassian.com, Security, Create API token - not the scoped variant)"
               if len(names) > 1 else "the token must be a valid personal access token")
            + ", then run the check again.")


def check_statuses(ctx, s):
    """Off CI, a transition_map instance: the project's statuses per issue type hold every target."""
    key = str(s["project_key"]).strip()
    jira = Jira(ctx, s)
    try:
        data = jira.call("GET", f"/rest/api/2/project/{urllib.parse.quote(key)}/statuses", raise_http=True)
    except JiraHTTPError as e:
        if e.code in (401, 403):
            ctx.finish(ap.FAIL_FATAL, f"Jira answered HTTP {e.code} - the token or the e-mail is not accepted",
                       instructions=auth_hint(s))
        if e.code == 404:
            if not jira.signed_in():
                ctx.finish(ap.FAIL_FATAL, "Jira does not accept the e-mail and token, so project " + key
                           + " looks missing (HTTP 404 to an anonymous caller)", instructions=auth_hint(s))
            ctx.finish(ap.FAIL_FATAL, f"Jira project {key} not found (HTTP 404)", instructions=setup_hint(ctx))
        ctx.finish(ap.FAIL_FATAL, f"Jira answered HTTP {e.code} on the statuses of project {key}",
                   instructions="Check base_url and the account's access to the project, then run the check again.")
    except Skip as e:
        ctx.finish(ap.FAIL_FATAL, str(e), instructions="Check base_url and the network, then run the check again.")
    skip_types = {str(x).strip().lower() for x in s.get("skip_issue_types") or []}
    targets = list(dict.fromkeys(str(v).strip() for v in (s.get("transition_map") or {}).values()))
    items, skipped = [], []
    for it in data if isinstance(data, list) else []:
        tname = str(it.get("name") or "")
        have = [str(x.get("name") or "") for x in it.get("statuses") or []]
        missing = [t for t in targets if t.lower() not in {h.lower() for h in have}]
        if not missing:
            continue
        if tname.lower() in skip_types:
            skipped.append(tname)
            continue
        items.append({"id": "jira-status-" + re.sub(r"[^a-z0-9]+", "-", tname.lower()).strip("-"),
                      "text": f"issue type {tname}: missing {', '.join(missing)} (available: {', '.join(have) or 'none'})"})
    if items:
        ctx.finish(ap.FAIL_FATAL, f"project {key}: {len(items)} issue type(s) lack a status of transition_map",
                   items=items, instructions="; ".join(i["text"] for i in items) + ". Ask again only the transition_map rows with a missing status (or accept"
                   " the issue type into skip_issue_types), then run /as-project-setup " + ctx.instance + " to check again.")
    note = f"; skipped issue types: {', '.join(skipped)}" if skipped else ""
    ctx.finish(ap.PASS, f"jira transition configured; project {key} has every status of transition_map{note}")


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

    def signed_in(self):
        """Atlassian answers a wrong login as an anonymous caller: a 404 then hides a bad e-mail or token."""
        try:
            self.call("GET", "/rest/api/2/myself", raise_http=True)
            return True
        except (JiraHTTPError, Skip):
            return False

    def call(self, method, path, body=None, raise_http=False):
        url = self.base + path
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(url, data=data, method=method,
                                     headers={"Authorization": self.auth, "Accept": "application/json",
                                              "Content-Type": "application/json", "User-Agent": "ale-spec-jira"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if raise_http:
                raise JiraHTTPError(e.code)
            hint = " (check the token and its permissions)" if e.code in (401, 403) else ""
            raise Skip(f"Jira answered HTTP {e.code} on {method} {path}{hint}")
        except (urllib.error.URLError, OSError, ValueError) as e:
            raise Skip(f"Jira unreachable at {self.base} ({getattr(e, 'reason', e)})")
        try:
            return json.loads(raw) if raw.strip() else {}
        except ValueError:
            raise Skip(f"Jira answered non-JSON on {method} {path}{self._page_hint()}")

    def _page_hint(self):
        """`base_url` is the address of a Jira page (board, backlog, issue), not the root: then the answer is HTML."""
        u = urllib.parse.urlsplit(self.base)
        root = f"{u.scheme}://{u.netloc}"
        if u.path.strip("/") and (u.netloc.lower().endswith(".atlassian.net")
                                  or re.search(r"/(browse|projects|jira|secure|software)/", u.path + "/")):
            return f" — base_url is a page address, not the Jira root; set it to {root}"
        return ""


_WIKI_FENCE_RE = re.compile(r"\{(code|noformat)(?::([^}]*))?\}(.*?)\{\1\}", re.DOTALL)


def wiki_to_md(text):
    """Jira wiki markup (the REST v2 `description`) -> markdown, for the reports the phases read:
    `{{x}}`, `{code}` / `{noformat}`, `hN.`, `*bold*`, `#` lists, `[text|url]`, `||header||`.
    Unknown markup stays as it is."""
    if not isinstance(text, str):
        return json.dumps(text, ensure_ascii=False) if text is not None else ""
    fences = []

    def keep(m):
        lang = (m.group(2) or "").split("|")[0].replace("language=", "").strip()
        fences.append(f"```{lang}\n{m.group(3).strip(chr(10))}\n```")
        return f"\x00{len(fences) - 1}\x00"

    text = _WIKI_FENCE_RE.sub(keep, text.replace("\r\n", "\n"))
    out = []
    for line in text.split("\n"):
        m = re.match(r"^h([1-6])\.\s+(.*)$", line)
        if m:
            line = "#" * min(6, int(m.group(1)) + 2) + " " + m.group(2)
        m = re.match(r"^(#+)\s+(.*)$", line) if not m else None
        if m:
            line = "   " * (len(m.group(1)) - 1) + "1. " + m.group(2)
        m = re.match(r"^(\*+)\s+(.*)$", line)
        if m:
            line = "  " * (len(m.group(1)) - 1) + "- " + m.group(2)
        if line.startswith("||"):
            cells = [c.strip() for c in line.strip().strip("|").split("||")]
            line = "| " + " | ".join(cells) + " |\n|" + "---|" * len(cells)
        line = re.sub(r"\{\{(.+?)\}\}", r"`\1`", line)
        line = re.sub(r"(?<![\w*])\*(\S(?:[^*\n]*?\S)?)\*(?![\w*])", r"**\1**", line)
        line = re.sub(r"\[([^|\]\n]+)\|([^\]\n]+)\]", r"[\1](\2)", line)
        out.append(line)
    text = "\n".join(out)
    return re.sub("\x00(\\d+)\x00", lambda m: fences[int(m.group(1))], text)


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
        lines += ["", "## Description", "", wiki_to_md(f["description"])]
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


# ── issues_from: cycle-sources ─────────────────────────────────────────────────

def cycle_rows(ctx):
    """The Jira rows of the cycle's `cycle-sources.md` (list of dicts); finishes SKIPPED if none."""
    cdir = (ctx.cycle or {}).get("dir") or ""
    if not cdir:
        ctx.finish(ap.SKIPPED, "no cycle folder in the input - cycle-sources.md cannot be read, Jira not called")
    data = ctx.cycle_sources()
    if data is None:
        ctx.finish(ap.SKIPPED, f"no {cdir}/cycle-sources.md (no Jira input for this cycle) - Jira not called")
    rows = [r for r in data.get("jira") or [] if r.get("key")]
    if not rows:
        ctx.finish(ap.SKIPPED, f"the Jira table of {cdir}/cycle-sources.md is empty - Jira not called")
    return rows


def _fields_param(s, extra=()):
    names = [f.strip() for f in str(s.get("fields") or "").split(",") if f.strip()]
    for e in extra:
        if e not in names:
            names.append(e)
    return "?fields=" + urllib.parse.quote(",".join(names), safe=",") if names else ""


def _issue_entry(data, role):
    f = data.get("fields") or {}
    return {"key": data.get("key"), "role": role, "type": _name(f.get("issuetype")),
            "title": _name(f.get("summary")), "status": _name(f.get("status")), "fields": f}


def _search(jira, s, jql, fields, limit=None):
    """Every issue of a JQL search (Cloud: /search/jql with nextPageToken; datacenter: /search); with `limit`
    at most that many (one page)."""
    out = []
    cloud = str(s["deployment"]).strip().lower() == "cloud"
    token, start = None, 0
    for _ in range(50):
        q = {"jql": jql, "fields": fields, "maxResults": str(limit or 100)}
        if cloud:
            if token:
                q["nextPageToken"] = token
            data = jira.call("GET", "/rest/api/2/search/jql?" + urllib.parse.urlencode(q))
        else:
            q["startAt"] = str(start)
            data = jira.call("GET", "/rest/api/2/search?" + urllib.parse.urlencode(q))
        page = data.get("issues") or []
        out += page
        if limit:
            return out[:limit]
        if cloud:
            token = data.get("nextPageToken")
            if not token:
                break
        else:
            start += len(page)
            if not page or start >= int(data.get("total") or 0):
                break
    return out


def neighbours(jira, s, main_data, seen, plain_fields, warnings):
    """One cycle-sources row: an epic's children (JQL `parent`, on datacenter also `"Epic Link"`),
    another issue's linked issues. Yields `(data, "child")` for a child found by the search and
    `(None, ("linked", key))` for a linked issue still to be read; keys in `seen` are skipped."""
    key = main_data.get("key")
    mf = main_data.get("fields") or {}
    if _name(mf.get("issuetype")).lower() == "epic":
        try:
            found = _search(jira, s, f"parent = {key}", plain_fields)
            if not found and str(s["deployment"]).strip().lower() == "datacenter":
                try:
                    found = _search(jira, s, f'"Epic Link" = {key}', plain_fields)
                except Skip:
                    found = []
        except Skip as e:
            warnings.append(f"children of epic {key} not read: {e}")
            found = []
        for d in found:
            if d.get("key") and d.get("key") not in seen:
                seen.add(d.get("key"))
                yield d, "child"
        return
    for link in mf.get("issuelinks") or []:
        other = link.get("outwardIssue") or link.get("inwardIssue") or {}
        lk = other.get("key")
        if lk and lk not in seen:
            seen.add(lk)
            yield None, ("linked", lk)


def op_read_many(ctx, s, jira, rows, heading="Jira issues of the cycle"):
    fields_q = _fields_param(s, ("summary", "status", "issuetype", "issuelinks"))
    plain_fields = urllib.parse.unquote(fields_q[len("?fields="):]) if fields_q else "summary,status,issuetype"
    issues, warnings, seen = [], [], set()

    def get(key, role):
        data = jira.call("GET", f"/rest/api/2/issue/{urllib.parse.quote(key)}{fields_q}")
        issues.append(_issue_entry(data, role))
        seen.add(data.get("key") or key)
        return data

    first = rows[0]
    try:
        main_data = get(first["key"], first.get("role") or "main")
    except Skip as e:
        ctx.finish(ap.SKIPPED, f"jira read on {first['key']}: {e}")
    if len(rows) > 1:
        for r in rows[1:]:
            try:
                get(r["key"], r.get("role") or "given")
            except Skip as e:
                warnings.append(f"{r['key']} not read: {e}")
    else:
        for d, role in neighbours(jira, s, main_data, seen, plain_fields, warnings):
            if d is not None:
                issues.append(_issue_entry(d, role))
                seen.add(d.get("key"))
                continue
            try:
                get(role[1], "linked")
            except Skip as e:
                warnings.append(f"linked issue {role[1]} not read: {e}")
    (ctx.out_dir / "issues.json").write_text(json.dumps({"issues": issues}, ensure_ascii=False, indent=2) + "\n",
                                             encoding="utf-8")
    lines = [f"# {heading}", ""]
    lines += ["| key | role | type | status | title |", "|---|---|---|---|---|"]
    lines += [f"| {i['key']} | {i['role']} | {i['type']} | {i['status']} | {i['title']} |" for i in issues]
    for i in issues:
        desc = (i["fields"] or {}).get("description")
        if desc:
            lines += ["", f"## {i['key']}: {i['title']}", "", wiki_to_md(desc)]
    (ctx.out_dir / "issues.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    roles = {}
    for i in issues:
        roles[i["role"]] = roles.get(i["role"], 0) + 1
    summary = ", ".join(f"{n} {r}" for r, n in roles.items())
    ctx.finish(ap.PASS, f"read {len(issues)} issue(s) from {first['key']} ({summary})"[:300],
               reports=["issues.json", "issues.md"], warnings=warnings)


# A JQL that names its own scope: a project, an issue key or a parent — `jql:` keeps it as it is.
OWN_SCOPE_RE = re.compile(r"\b(project|key|issuekey|issue|parent)\s*(=|!=|\bin\b|\bnot\s+in\b)", re.IGNORECASE)


def search_jql(s, query):
    """The JQL of a brainstorm question: `jql: <query>` is taken as it is — within `project_key` when it is set
    and the JQL names no scope of its own (a project, an issue key, a parent); other text is a full-text search,
    within `project_key` when it is set, the newest first."""
    project = str(s.get("project_key") or "").strip()
    if query.lower().startswith("jql:"):
        jql = query[4:].strip()
        if not project or OWN_SCOPE_RE.search(jql):
            return jql
        m = re.search(r"(?i)\border\s+by\b", jql)
        where, order = (jql[:m.start()], jql[m.start():]) if m else (jql, "")
        where = where.strip()
        scoped = f'project = "{project}"' + (f" AND ({where})" if where else "")
        return f"{scoped} {order.strip()}".strip()
    terms = " ".join(query.replace("\\", " ").replace('"', " ").split())
    scope = f'project = "{project}" AND ' if project else ""
    return f'{scope}text ~ "{terms}" ORDER BY updated DESC'


def brainstorm(ctx, s, jira):
    """`brainstorm_sources`: a question of `/as-brainstorm` (`point.query`). The issue keys in the question are read
    (one key with its neighbours, as `read` reads a cycle's issue; several keys exactly those); otherwise a JQL
    search reads at most `search_limit` issues. The reports are those of `read`: `issues.json`, `issues.md`."""
    query = ctx.query
    keys = list(dict.fromkeys(re.findall(str(s["issue_pattern"]), query)))
    if keys and not query.lower().startswith("jql:"):
        op_read_many(ctx, s, jira, [{"key": k, "role": "main" if i == 0 else "given"} for i, k in enumerate(keys)],
                     heading=f"Jira: {query}")
    jql = search_jql(s, query)
    limit = int(s.get("search_limit") or SEARCH_LIMIT)
    try:
        found = _search(jira, s, jql, "key", limit)
    except Skip as e:
        ctx.finish(ap.FAIL_FATAL, f"the Jira search failed: {e}"[:300],
                   instructions="Rephrase the question (a few search terms, an issue key, or jql: <JQL>) and ask again.")
    if not found:
        ctx.finish(ap.SKIPPED, f"Jira found no issue for {jql!r}"[:300])
    rows = [{"key": d.get("key"), "role": "found"} for d in found[:limit] if d.get("key")]
    op_read_many(ctx, s, jira, rows, heading=f"Jira: {query}")


def transition_target(ctx, s):
    point = (ctx.point or {}).get("name") or ""
    tmap = s.get("transition_map") or {}
    if tmap:
        want = str(tmap.get(point) or "").strip()
        if not want:
            ctx.finish(ap.SKIPPED, f"transition_map has no status for {point or 'this point'} - Jira not called")
        return want
    return str(s.get("transition")).strip()


def transition_keys(s, jira, rows):
    """The issues a transition moves: several rows -> exactly those; ONE row -> that issue and its
    neighbours, as `read` finds them (so the issues follow the cycle even when the phase did not
    write the children into `cycle-sources.md`)."""
    keys = [(r["key"], r.get("role")) for r in rows]
    if len(rows) != 1:
        return keys
    try:
        main = jira.call("GET", f"/rest/api/2/issue/{urllib.parse.quote(rows[0]['key'])}?fields=issuetype,issuelinks")
    except Skip:
        return keys
    seen = {rows[0]["key"], main.get("key")}
    for d, role in neighbours(jira, s, main, seen, "summary,status,issuetype", []):
        keys.append((d.get("key"), "child") if d is not None else (role[1], "linked"))
    return keys


def op_transition_many(ctx, s, jira, keys, want):
    """keys: [(key, role)]; moves each to `want`, reports per issue."""
    skip_types = {str(x).strip().lower() for x in s.get("skip_issue_types") or []}
    rows, warnings, ok = [], [], 0
    for key, _role in keys:
        try:
            data = jira.call("GET", f"/rest/api/2/issue/{urllib.parse.quote(key)}?fields=status,issuetype")
            f = data.get("fields") or {}
            status, itype = _name(f.get("status")), _name(f.get("issuetype"))
            if itype.lower() in skip_types:
                rows.append((key, itype, status, f"left out: issue type {itype} is in skip_issue_types"))
                continue
            if status.lower() == want.lower():
                rows.append((key, itype, status, "already there"))
                ok += 1
                continue
            path = f"/rest/api/2/issue/{urllib.parse.quote(key)}/transitions"
            ts = jira.call("GET", path).get("transitions") or []
            found = next((t for t in ts if want.lower() in (str(t.get("name", "")).lower(),
                                                              str((t.get("to") or {}).get("name", "")).lower())), None)
            if not found:
                why = (f"no transition to {want!r} from {status!r} "
                       f"(available: {', '.join(str(t.get('name')) for t in ts) or 'none'})")
                rows.append((key, itype, status, "left out: " + why))
                warnings.append(f"{key} ({itype}) not moved: {why}")
                continue
            jira.call("POST", path, {"transition": {"id": str(found.get("id"))}})
            rows.append((key, itype, status, f"moved by {found.get('name')!r}"))
            ok += 1
        except Skip as e:
            rows.append((key, "?", "?", f"left out: {e}"))
            warnings.append(f"{key} not moved: {e}")
    lines = [f"# Jira transition to {want}", "", "| key | type | status before | result |", "|---|---|---|---|"]
    lines += [f"| {k} | {t} | {st} | {res} |" for k, t, st, res in rows]
    (ctx.out_dir / "transitions.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if ok:
        ctx.finish(ap.PASS, f"{ok} of {len(keys)} issue(s) in {want!r}"[:300], reports=["transitions.md"],
                   warnings=warnings)
    reason = "; ".join(f"{k}: {r}" for k, _t, _st, r in rows)[:240]
    ctx.finish(ap.SKIPPED, f"no issue moved to {want!r}: {reason}", reports=["transitions.md"])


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
    op = str(s["operation"]).strip().lower()
    if point.get("name") == BRAINSTORM:
        if op != "read":
            ctx.finish(ap.SKIPPED, f"a brainstorm question is answered by a read instance, not by {op} - Jira not called")
        if not ctx.query:
            ctx.finish(ap.SKIPPED, "no question in the input (point.query) - Jira not called")
        brainstorm(ctx, s, Jira(ctx, s))
    src = str(s.get("issues_from") or "branch").strip().lower()
    if op == "transition":
        if point.get("stopped"):
            ctx.finish(ap.SKIPPED, "stopped run - no transition")
        if ap.in_ci() and point.get("name") == "before_validate":
            ctx.finish(ap.SKIPPED, "CI run - no transition on before_validate")
    if src == "cycle-sources" and op in ("read", "transition"):
        rows = cycle_rows(ctx)
        jira = Jira(ctx, s)
        if op == "read":
            op_read_many(ctx, s, jira, rows)
        op_transition_many(ctx, s, jira, transition_keys(s, jira, rows), transition_target(ctx, s))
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
    try:
        if op == "read":
            op_read(ctx, s, jira, key)
        elif op == "comment":
            op_comment(ctx, s, jira, key, values)
        elif s.get("transition_map"):
            op_transition_many(ctx, s, jira, [(key, "main")], transition_target(ctx, s))
        else:
            op_transition(ctx, s, jira, key)
    except Skip as e:
        ctx.finish(ap.SKIPPED, f"jira {op} on {key}: {e}")


if __name__ == "__main__":
    main()
