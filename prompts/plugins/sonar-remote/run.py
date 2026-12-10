#!/usr/bin/env python3
"""sonar-remote — Sonar analysis on an existing server (company SonarQube, SonarCloud, a server
under a path prefix such as `https://k8s.example.com/sonar`). Contract 1.

The plugin neither starts nor deletes anything on the server.

Settings (`plugin_settings`, defaults in plugin.json):
  scheme              http | https (default https)
  host                the server's host name (no scheme, no path)
  port                empty = the scheme's default (http 80, https 443)
  path_prefix         the path the server runs under, e.g. /sonar (empty = none)
  project_key         the project key — every analysis goes into this project (on a developer
                      machine and in CI alike); the rounds are told apart by their label
  organization        SonarCloud organization (empty = none)
  token_env           the NAME of the secret holding the token (e.g. SONAR_REMOTE_TOKEN);
                      the value comes from the environment, .alespec-secrets/ or .alespec-env/
  scanner_command     the scanner command; placeholders: {sonar_url} {sonar_key} {scan_dir} {runtime}
                      ({runtime} = podman or docker, whichever is installed). The scanner gets the
                      token in the SONAR_TOKEN environment variable, never on the command line.
  only_in_ci          true: SKIPPED outside CI
  skip_in_ci          true: SKIPPED in CI
  blocking_severities the severities that make a finding an item (default BLOCKER, CRITICAL, MAJOR)
  analysis_wait       seconds to wait for the server to process the analysis (default 300)

In CI (`CI=true` or `AS_CI_RUN=1`) the CI variables override the settings: SONAR_HOST_URL,
SONAR_PROJECT_KEY, SONAR_ORGANIZATION, SONAR_TOKEN; the analysis is a pull request analysis
(AS_PR_ID, AS_HEAD_REF, AS_BASE_REF -> the three sonar.pullrequest.* switches) with the constant key.
The plugin first asks the server for its edition (`/api/navigation/global`, `edition`): a Community
server cannot analyse a pull request, so there the CI run analyses the cycle as on a developer
machine — into the instance's `project_key` (SONAR_PROJECT_KEY does not count on this branch), with a
baseline scan first for a new cycle; the answer's message says so ("Community edition: cycle analysis
instead of pull request analysis"). On a paid edition (or an unknown answer) the pull request
analysis stays.

Every analysis goes into the configured project. On a server without branch analysis (Community)
this means: while a cycle runs, the project shows the cycle's branch, not the main branch; two
cycles analysed in parallel overwrite each other's last analysis.

Outside CI, before the first analysis of a cycle (no `baseline.json` marker of this instance in an
earlier round folder of the cycle), a baseline scan runs from `cycle.base_commit` in a separate local
clone; every such scan runs with `-Dsonar.scm.disabled=true` and a fixed `sonar.projectVersion` (the
cycle id), so that "new code" is exactly the change of the cycle. Every analysis carries a label on the
Activity page (`sonar.buildString`: `<cycle>/<folder>/round-NN`, the baseline `<cycle>/base/<commit>`).

Answer: PASS (Quality Gate OK) · FAIL_FIXABLE (Quality Gate failed: one item per blocking finding
on new code and per failed condition) · FAIL_FATAL (settings, unreachable server, 401, scanner
failure) · SKIPPED (only_in_ci / skip_in_ci).

Stable ids: `<rule>:<file>:<fingerprint>` for a finding (the fingerprint is Sonar's line hash, which
does not depend on the line number; without it a hash of the message), `qg:<metric>` for a failed
Quality Gate condition.
"""

import base64
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import alespec_plugin as ap

SEVERITIES = ("BLOCKER", "CRITICAL", "MAJOR", "MINOR", "INFO")
DEFAULT_PORTS = {"http": "80", "https": "443"}
PR_VARS = (("AS_PR_ID", "sonar.pullrequest.key"), ("AS_HEAD_REF", "sonar.pullrequest.branch"),
           ("AS_BASE_REF", "sonar.pullrequest.base"))
RUNTIMES = ("podman", "docker")
COMMUNITY_NOTE = "Community edition: cycle analysis instead of pull request analysis"
REPORT_NAME = "sonar-report.md"
LOG_NAME = "scanner.log"


class Fatal(Exception):
    """An environment or settings problem: the answer is FAIL_FATAL with instructions."""

    def __init__(self, message, instructions=None):
        super().__init__(message)
        self.message = message
        self.instructions = instructions


# ── settings ────────────────────────────────────────────────────────────────────

def setup_hint(ctx):
    return f"Fix the settings with `./alespec plugin update {ctx.instance}` (never edit the value of a secret into the config)."


def flag(s, name):
    v = s.get(name)
    if isinstance(v, str):
        return v.strip().lower() in ("1", "true", "yes")
    return bool(v)


def text(s, name):
    v = s.get(name)
    return "" if v is None else str(v).strip()


def blocking_set(s):
    v = s.get("blocking_severities") or ["BLOCKER", "CRITICAL", "MAJOR"]
    if isinstance(v, str):
        v = [x for x in re.split(r"[,\s]+", v) if x]
    return {str(x).upper() for x in v}


def build_url(ctx, s):
    scheme = (text(s, "scheme") or "https").lower()
    if scheme not in DEFAULT_PORTS:
        raise Fatal(f"setting `scheme` is `{scheme}`; it must be http or https", setup_hint(ctx))
    host = text(s, "host")
    if not host:
        raise Fatal("setting `host` is empty: the Sonar server's host name is missing", setup_hint(ctx))
    if "://" in host or "/" in host:
        raise Fatal(f"setting `host` must be a bare host name, not `{host}` (the scheme and the path "
                    "prefix have their own settings)", setup_hint(ctx))
    port = text(s, "port") or DEFAULT_PORTS[scheme]
    prefix = text(s, "path_prefix").strip("/")
    return f"{scheme}://{host}:{port}" + (f"/{prefix}" if prefix else "")


def resolve(ctx, s, need_cycle, community=False):
    """The target of this run: {url, key, base_key, organization, token, token_name, pr, ci, community}.
    `community`: a CI run against a Community server — the cycle project of the instance's
    `project_key` instead of the pull request analysis."""
    ci = ap.in_ci()
    env = lambda n: (os.environ.get(n) or "").strip()  # noqa: E731
    url = (env("SONAR_HOST_URL") if ci else "") or build_url(ctx, s)
    base_key = (env("SONAR_PROJECT_KEY") if ci and not community else "") or text(s, "project_key")
    if not base_key:
        raise Fatal("setting `project_key` is empty" + (" and SONAR_PROJECT_KEY is not set" if ci and not community
                                                        else ""), setup_hint(ctx))
    organization = (env("SONAR_ORGANIZATION") if ci else "") or text(s, "organization") or None
    token_name = text(s, "token_env")
    token = ctx.secret(token_name) if token_name else None
    if not token and ci:
        token = ctx.secret("SONAR_TOKEN")
        if token:
            token_name = "SONAR_TOKEN"
    if not token:
        if not token_name and not ci:
            raise Fatal("setting `token_env` (the name of the token's secret) is empty", setup_hint(ctx))
        names = " or ".join(f"`{n}`" for n in dict.fromkeys([token_name, "SONAR_TOKEN" if ci else ""]) if n)
        raise Fatal(f"the Sonar token is not set: {names} has no value",
                    f"Put `{token_name or 'SONAR_TOKEN'}=<token>` into .alespec-secrets/local.env (one line; create the file if missing) on this "
                    "machine (in CI: a secret of the CI platform, exported as an environment variable). "
                    "Generate the token on the Sonar UI: My Account -> Security.")
    pr = None
    key = base_key
    if ci and not community:
        pr = {n: env(n) for n, _ in PR_VARS}
        missing = [n for n, v in pr.items() if not v]
        if missing and need_cycle:
            raise Fatal("pull request analysis in CI needs " + ", ".join(f"`{n}`" for n in missing),
                        "The CI entry point exports AS_PR_ID, AS_HEAD_REF and AS_BASE_REF; run the round through "
                        "it, or export them in the job.")
    elif need_cycle:
        cycle_id = (ctx.cycle or {}).get("id")
        if not cycle_id:
            raise Fatal("the input has no cycle id; the version of the analysis (the new code of the cycle) "
                        "cannot be set", "Run the plugin through plugin-run.py with the round folder of a cycle.")
    return {"url": url, "key": key, "base_key": base_key, "organization": organization, "token": token,
            "token_name": token_name, "pr": pr, "ci": ci, "community": community, "instance": ctx.instance,
            "wait": int(s.get("analysis_wait") or 300)}


def server_edition(t):
    """The server's edition (`community`, `developer`, `enterprise`, `datacenter` …), lower case;
    None when the server does not tell (SonarCloud, an old server, an error)."""
    try:
        data = http(t["url"], "/api/navigation/global", token=t["token"], timeout=15)
    except Exception:  # noqa: BLE001 — no answer: the pull request analysis stays
        return None
    edition = data.get("edition") if isinstance(data, dict) else None
    return str(edition).strip().lower() if edition else None


# ── HTTP ────────────────────────────────────────────────────────────────────────

def http(url, path, params=None, token=None, method="GET", data=None, timeout=30):
    full = url.rstrip("/") + path + ("?" + urllib.parse.urlencode(params) if params else "")
    body = urllib.parse.urlencode(data or {}).encode() if method == "POST" else None
    req = urllib.request.Request(full, data=body, method=method)
    if token:
        # Sonar accepts the token as the user name with an empty password (basic auth).
        req.add_header("Authorization", "Basic " + base64.b64encode(f"{token}:".encode()).decode())
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
    return json.loads(raw) if raw.strip() else {}


def unreachable(t, why):
    return Fatal(f"the Sonar server at {t['url']} is not reachable ({why})",
                 "Check the address (scheme, host, port, path prefix) and the network / VPN; "
                 f"`curl {t['url'].rstrip('/')}/api/system/status` must answer UP. If this server is gone, "
                 "use the sonar-local plugin instead.")


def server_error(t, code, path):
    return Fatal(f"the Sonar server at {t['url']} answered HTTP {code} on {path}",
                 "A server-side error, not a code finding: look at the server's state (or ask its "
                 "administrator), then run the validation again.")


# Where a Sonar server usually runs under a path (behind a reverse proxy): tried when the configured URL
# answers 404 on `/api/system/status`, to name the `path_prefix` instead of a server error.
USUAL_PREFIXES = ("sonar", "sonarqube")


def not_found(t):
    """HTTP 404 on `/api/system/status`: nothing is at this path — the URL is wrong, not the server. If Sonar
    answers UP under a usual prefix of the same host, that prefix is named."""
    base = re.match(r"^[a-z]+://[^/]+", t["url"]).group(0)
    inst = t.get("instance") or "<instance>"
    for prefix in USUAL_PREFIXES:
        url = f"{base}/{prefix}"
        if url == t["url"].rstrip("/"):
            continue
        try:
            if http(url, "/api/system/status", timeout=10).get("status"):
                return Fatal(f"nothing answers at {t['url']}/api/system/status (HTTP 404), but a Sonar server "
                             f"answers at {url}: it runs under the path /{prefix}",
                             f"Set the instance's `path_prefix` setting to `/{prefix}`: `./alespec plugin update "
                             f"{inst} --set path_prefix=/{prefix}` — it checks the instance again at its end.")
        except Exception:  # noqa: BLE001 — a probe only: any failure means "not here"
            continue
    return Fatal(f"nothing answers at {t['url']}/api/system/status (HTTP 404): no Sonar server at this URL",
                 "The URL is wrong, not the server: open it in a browser. If Sonar runs under a path (e.g. "
                 f"/sonar), set it in the instance's `path_prefix` setting (`./alespec plugin update {inst}`); "
                 "the host, the scheme and the port have their own settings.")


def refused(t, code):
    return Fatal(f"the Sonar server refused the token (HTTP {code})",
                 f"The token in `{t['token_name']}` is wrong, expired, or lacks the Browse / Execute Analysis "
                 "permission on the project. Generate a new one on the Sonar UI (My Account -> Security) and put "
                 f"it into .alespec-secrets/local.env as `{t['token_name']}=<token>`.")


def probe(t, strict):
    """The server is UP and the token is accepted. `strict` (CI, constant key): the project must exist."""
    try:
        status = http(t["url"], "/api/system/status", token=t["token"], timeout=15).get("status")
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise refused(t, e.code)
        if e.code == 404:
            raise not_found(t)
        raise server_error(t, e.code, "/api/system/status")
    except Exception as e:  # noqa: BLE001 — every network error is the same answer
        raise unreachable(t, getattr(e, "reason", None) or e)
    if status != "UP":
        raise Fatal(f"the Sonar server at {t['url']} is {status}, not UP",
                    "Wait until the server is up, or ask its administrator.")
    params = {"projectKey": t["key"]}
    try:
        http(t["url"], "/api/qualitygates/project_status", params, t["token"], timeout=15)
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise refused(t, e.code)
        if e.code == 404:
            if strict:
                raise Fatal(f"project `{t['key']}` does not exist on {t['url']} (or the token cannot see it)",
                            "In CI the key is constant: create the project on the server first, and check "
                            "SONAR_PROJECT_KEY and the token's permissions.")
            return
        raise server_error(t, e.code, "/api/qualitygates/project_status")
    except Exception as e:  # noqa: BLE001
        raise unreachable(t, getattr(e, "reason", None) or e)


def project_exists(t):
    """Whether the project exists on the server. Measured with the quality gate endpoint (200 → yes,
    404 → no): an *analysis token* may call it, `/api/components/show` it may not (403)."""
    params = {"projectKey": t["key"]}
    try:
        http(t["url"], "/api/qualitygates/project_status", params, t["token"])
        return True
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        if e.code in (401, 403):
            raise refused(t, e.code)
        raise server_error(t, e.code, "/api/qualitygates/project_status")
    except Exception as e:  # noqa: BLE001
        raise unreachable(t, getattr(e, "reason", None) or e)


CE_TASK_RE = re.compile(r"api/ce/task\?id=([A-Za-z0-9_-]+)")


def ce_task_id(output):
    """The last `api/ce/task?id=<id>` reference of the scanner output — or None."""
    found = CE_TASK_RE.findall(output or "")
    return found[-1] if found else None


def wait_for_task(t, task_id, seconds):
    """Wait for the processing of the scanner's upload by its task id (`/api/ce/task`) — an *analysis
    token* may call it, `/api/ce/component` it may not. True: done (or gave up on an error), False: deadline."""
    deadline = time.time() + seconds
    while True:
        try:
            status = (http(t["url"], "/api/ce/task", {"id": task_id}, t["token"]).get("task") or {}).get("status")
        except Exception:  # noqa: BLE001
            return wait_for_analysis(t, max(0, deadline - time.time()))
        if status not in ("PENDING", "IN_PROGRESS"):
            return True
        if time.time() >= deadline:
            return False
        time.sleep(3)


def wait_for_analysis(t, seconds):
    """Wait until the server's compute engine has processed the upload (before that the Quality Gate
    would be stale or NONE). Gives up silently on an error or at the deadline."""
    deadline = time.time() + seconds
    while True:
        try:
            data = http(t["url"], "/api/ce/component", {"component": t["key"]}, t["token"])
        except Exception:  # noqa: BLE001
            return True
        if not data.get("queue"):
            return True
        if time.time() >= deadline:
            return False
        time.sleep(3)


# ── the scanner ─────────────────────────────────────────────────────────────────

def find_runtime(choice="auto"):
    choice = (choice or "auto").strip().lower()
    for name in (RUNTIMES if choice in ("", "auto") else (choice,)):
        if shutil.which(name):
            return name
    return None


def check_template(ctx, s, need_runtime=True):
    tpl = text(s, "scanner_command")
    if not tpl:
        raise Fatal("setting `scanner_command` is empty", setup_hint(ctx))
    for prop, ph in (("sonar.host.url", "{sonar_url}"), ("sonar.projectKey", "{sonar_key}")):
        if prop in tpl and ph not in tpl:
            raise Fatal(f"`scanner_command` sets {prop} itself; the plugin computes it — write `{ph}` instead",
                        setup_hint(ctx))
    if re.search(r"sonar\.(token|login)\s*=\s*[^\s$%{]", tpl):
        raise Fatal("`scanner_command` holds a token value; the scanner gets the token in the SONAR_TOKEN "
                    "environment variable", setup_hint(ctx))
    if need_runtime and "{runtime}" in tpl and not find_runtime():
        raise Fatal("`scanner_command` runs the scanner in a container ({runtime}), but neither podman nor "
                    "docker is installed",
                    "Install podman or docker, or set `scanner_command` to a scanner installed on this machine "
                    "(e.g. `mvn sonar:sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}`) "
                    f"with `./alespec plugin update {ctx.instance}`.")
    return tpl


def podman_keep_id(cmd):
    """In rootless podman the container user is not the owner of the project: a folder readable only by
    its owner (e.g. a run folder of `.alespec-tls/`, mode 700) cannot be read by the scanner, and the whole
    analysis stops with `AccessDeniedException`. `--userns=keep-id` maps the host user."""
    if re.match(r"^\s*podman\s+run\b", cmd) and "--userns" not in cmd:
        return re.sub(r"^(\s*podman\s+run)\b", r"\1 --userns=keep-id", cmd, count=1)
    return cmd


BASELINE_MARK = "baseline.json"


def baseline_done(ctx):
    """Whether this cycle already has a baseline scan of this instance: a `baseline.json` in a round
    folder of the cycle (`test-report/*/round-*/plugins/*/<instance>/`)."""
    cycle_dir = (ctx.cycle or {}).get("dir")
    if not cycle_dir:
        return False
    instance = ctx.instance or Path(str(ctx.out_dir)).name
    root = Path(ctx.project_root) / cycle_dir / "test-report"
    return any(root.glob(f"*/round-*/plugins/*/{instance}/{BASELINE_MARK}"))


def build_string(ctx, what=None):
    """The label of the analysis on the Sonar Activity page (`sonar.buildString`), without spaces (the
    command runs in a shell): `<cycle>/<folder>/round-NN` for the round, `<cycle>/base/<commit>` for the
    baseline scan — so the rounds can be told apart on the server."""
    cycle = ctx.cycle or {}
    cid = cycle.get("id") or "cycle"
    if what:
        return f"{cid}/base/{what[:10]}"
    rnd = cycle.get("round") or {}
    folder = Path(rnd.get("dir") or "").parent.name or "validate"
    num = rnd.get("number")
    return f"{cid}/{folder}/round-{int(num):02d}" if num else f"{cid}/{folder}"


def quote_arg(arg):
    """One switch for the shell of `shell=True`: POSIX quoting, on Windows the cmd.exe double quotes
    (a `target/**` pattern must reach the scanner as written)."""
    return subprocess.list2cmdline([arg]) if os.name == "nt" else shlex.quote(arg)


def scanner_command(tpl, t, scan_dir, extra):
    values = {"sonar_url": t["url"], "sonar_key": t["key"], "scan_dir": str(scan_dir)}
    if "{runtime}" in tpl:
        values["runtime"] = find_runtime()
    cmd = tpl
    for k, v in values.items():
        cmd = cmd.replace("{" + k + "}", v)
    cmd = podman_keep_id(cmd)
    adds = []
    if "sonar.host.url" not in cmd:
        adds.append(f"-Dsonar.host.url={t['url']}")
    if "sonar.projectKey" not in cmd:
        adds.append(f"-Dsonar.projectKey={t['key']}")
    for prop, value in extra:
        if value and prop not in cmd:
            adds.append(quote_arg(f"-D{prop}={value}"))
    return cmd + "".join(" " + a for a in adds)


def scan_switches(t, cycle_id):
    """The switches this plugin adds: the organization; in CI the pull request switches; outside CI
    the fixed version and the disabled SCM (the baseline semantics)."""
    # hidden folders (`.alespec-*`, `.github/`, `.claude/` …) are not product code — the scanner does not
    # even walk the keys of `.alespec-tls/` (in the PR round and on the machine alike)
    out = [("sonar.organization", t["organization"]), ("sonar.scanner.excludeHiddenFiles", "true")]
    if t["pr"]:
        out += [(prop, t["pr"].get(name)) for name, prop in PR_VARS]
    else:
        out += [("sonar.scm.disabled", "true"), ("sonar.projectVersion", cycle_id)]
    return out


def run_scanner(ctx, cmd, cwd, token, label):
    env = dict(os.environ)
    env["SONAR_TOKEN"] = token
    log = ctx.out(LOG_NAME)
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(f"$ ({label}, in {cwd}) {ctx.mask(cmd)}\n")
    try:
        proc = subprocess.run(cmd, shell=True, cwd=str(cwd), env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
        out, rc = (proc.stdout or "") + (proc.stderr or ""), proc.returncode
    except OSError as e:
        out, rc = str(e), 127
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(ctx.mask(out) + f"\n[exit {rc}]\n\n")
    return rc, out


def git(*args, cwd=None):
    try:
        p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", stdin=subprocess.DEVNULL)
    except OSError as e:
        return 127, str(e)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


IGNORED_CAP = 300


def ignored_exclusions(root):
    """The git-ignored paths of the working tree as Sonar exclusion patterns (`target/**`, `dist/**` …).

    Without SCM (`sonar.scm.disabled=true`, the baseline semantics) the scanner does not honour
    `.gitignore`, and it would analyse the build output (a JaCoCo HTML report, a bundled `.js`) as
    product code. `scan_exclusions` merges them into `sonar.exclusions`. Hidden paths are left out: the
    `sonar.scanner.excludeHiddenFiles` switch covers them."""
    rc, out = git("ls-files", "--others", "--ignored", "--exclude-standard", "--directory", "-z", cwd=str(root))
    if rc:
        return ""
    pats = []
    for p in out.split("\0"):
        p = p.strip()
        if not p or any(part.startswith(".") for part in p.rstrip("/").split("/")):
            continue
        pats.append(p)
    dirs = [p for p in pats if p.endswith("/")]
    # a folder with its own `.gitignore` is listed with its files too: the folder pattern covers them
    pats = [p for p in pats if p in dirs or not any(p.startswith(d) for d in dirs)]
    return ",".join(sorted(p + "**" if p.endswith("/") else p for p in pats)[:IGNORED_CAP])



# never product code: the cycle folders (the design documents, the evidence and the copied reports of the
# rounds — a JaCoCo HTML report under `test-report/` is not the code of the project)
FRAMEWORK_EXCLUSIONS = ("specs/**",)
EXCLUSIONS_PROP_RE = re.compile(r"(?m)^\s*sonar\.exclusions\s*[=:]\s*(.+?)\s*$")
EXCLUSIONS_SWITCH_RE = re.compile(r"-Dsonar\.exclusions=(\"[^\"]*\"|'[^']*'|\S+)")


def scan_exclusions(root, tpl=""):
    """The value of `sonar.exclusions` for the analysis: the project's own (its `sonar-project.properties`
    and a `-Dsonar.exclusions=` of the scanner command — the switch of the plugin overrides both, so they are
    carried over), the framework's folders and the git-ignored paths. The server-side
    `sonar.global.exclusions` is not honoured from the command line (measured: the scanner indexed
    `target/site/jacoco/` with it), so the plugin does not use it."""
    own = []
    props = Path(root) / "sonar-project.properties"
    if props.is_file():
        for m in EXCLUSIONS_PROP_RE.finditer(props.read_text(encoding="utf-8", errors="replace")):
            own += [p.strip() for p in m.group(1).split(",")]
    for m in EXCLUSIONS_SWITCH_RE.finditer(tpl or ""):
        own += [p.strip() for p in m.group(1).strip("'\"").split(",")]
    pats = []
    for p in own + list(FRAMEWORK_EXCLUSIONS) + ignored_exclusions(root).split(","):
        if p and p not in pats:
            pats.append(p)
    return ",".join(pats)

def baseline_scan(ctx, tpl, t, switches):
    base = (ctx.cycle or {}).get("base_commit")
    if not base:
        raise Fatal("the cycle has no base commit; the baseline scan (the cycle's starting state) cannot run",
                    "The base commit is the merge base of the main branch and HEAD; check that the main branch "
                    "exists locally (git fetch).")
    tmp = Path(tempfile.mkdtemp(prefix="alespec-sonar-base-"))
    clone = tmp / "base"
    try:
        for args in (("clone", "-q", str(ctx.project_root), str(clone)),
                     ("-C", str(clone), "checkout", "-q", "--detach", base)):
            rc, out = git(*args)
            if rc:
                raise Fatal(f"the baseline clone failed: {out.strip()[-200:]}",
                            "Check that the base commit exists in the local repository.")
        cmd = scanner_command(tpl, t, clone, switches + [("sonar.buildString", build_string(ctx, base))])
        rc, out = run_scanner(ctx, cmd, clone, t["token"], f"baseline scan of {base[:10]}")
        if rc:
            raise Fatal(f"the baseline scan failed (exit {rc}): {last_line(out)}",
                        f"See {LOG_NAME} in the output folder; run the scanner command by hand in a clean "
                        "checkout of the base commit to reproduce.")
        task = ce_task_id(out)
        wait_for_task(t, task, t["wait"]) if task else wait_for_analysis(t, t["wait"])
        return base
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def last_line(out):
    lines = [ln.strip() for ln in (out or "").splitlines() if ln.strip()]
    return (lines[-1] if lines else "no output")[:200]


# ── the verdict ─────────────────────────────────────────────────────────────────

def file_of(issue):
    comp = issue.get("component") or ""
    project = issue.get("project")
    if project and comp.startswith(project + ":"):
        return comp[len(project) + 1:]
    return comp.split(":", 1)[1] if ":" in comp else comp


def fingerprint(issue):
    h = str(issue.get("hash") or "").strip()
    if h:
        return h[:12]
    return hashlib.sha1((issue.get("message") or "").encode("utf-8")).hexdigest()[:12]


def finding_items(issues):
    items, seen = [], {}
    for i in sorted(issues, key=lambda x: (x.get("rule") or "", file_of(x), x.get("line") or 0)):
        base = f"{i.get('rule') or '?'}:{file_of(i)}:{fingerprint(i)}"
        seen[base] = seen.get(base, 0) + 1
        iid = base if seen[base] == 1 else f"{base}#{seen[base]}"
        items.append({"id": iid, "text": f"{i.get('severity')} {file_of(i)}:{i.get('line', '?')} — "
                                         f"{i.get('message') or ''} ({i.get('rule') or '?'})"})
    return items


def plural(n, word):
    return f"{n} {word}" + ("" if n == 1 else "s")


def fmt_condition(c):
    op = {"GT": ">", "LT": "<"}.get(c.get("comparator", ""), c.get("comparator", ""))
    unit = "%" if any(w in str(c.get("metricKey", "")) for w in ("coverage", "density")) else ""
    return (f"{c.get('metricKey', '?')} = {c.get('actualValue', '?')}{unit} "
            f"(fails when {op} {c.get('errorThreshold', '?')}{unit})")


# the scanner's own words when it imported no coverage report (JaCoCo, generic, and the other importers)
NO_COVERAGE_RE = re.compile(r"No report imported|no coverage information will be imported|"
                            r"No coverage report can be found|Coverage report .* not found", re.I)
NO_COVERAGE_NOTE = (" — the scanner imported NO coverage report, so this is a project-configuration gap, not "
                    "missing tests: the FAST test command itself must write the report, because the scan runs "
                    "right after it (Maven: bind the JaCoCo `report` goal to the `test` phase — its own phase, "
                    "`verify`, is too late; or the fast row runs `./mvnw -B -ntp test jacoco:report`), and point "
                    "the scanner at it in the project's `sonar-project.properties` or build file (e.g. "
                    "`sonar.coverage.jacoco.xmlReportPaths=target/site/jacoco/jacoco.xml`, for Java also "
                    "`sonar.java.binaries=target/classes`); check with the fast test command alone (e.g. "
                    "`./mvnw -B -ntp test`): it must leave the report. The coverage then counts only the tests "
                    "that run before the scan (the fast ones)")


# where the scanner looks for coverage reports when the project names none (its own defaults), and the
# switches that name them
COVERAGE_DEFAULTS = ("target/site/jacoco/jacoco.xml", "target/site/jacoco-it/jacoco.xml",
                     "build/reports/jacoco/test/jacocoTestReport.xml", "coverage.xml", "coverage/lcov.info")
COVERAGE_PROP_RE = re.compile(r"(sonar\.[\w.]*(?:coverage|lcov)[\w.]*\.(?:xmlReportPaths|reportPaths?))\s*[=:]\s*"
                              r"([^\s'\"]+)")


# ── the coverage setup (checked at setup time) ─────────────────────────────────────

REPORT_BIND_MAVEN = ("<execution><id>report</id><phase>test</phase><goals><goal>report</goal></goals>"
                     "</execution>")
BUILD_FILES = ("pom.xml", "build.gradle", "build.gradle.kts", "package.json", "pyproject.toml", "setup.cfg",
               "go.mod", "Cargo.toml")


def _report_gaps(root):
    """What keeps the coverage report from being ready when the scan runs — right after the fast tests,
    so the fast test command itself must write the report. Read from the build file only (no build runs);
    an unknown stack says nothing."""
    root = Path(root)
    pom = root / "pom.xml"
    if pom.is_file():
        x = re.sub(r"<!--.*?-->", "", pom.read_text(encoding="utf-8", errors="replace"), flags=re.S)
        if "jacoco-maven-plugin" not in x:
            return ["pom.xml has no jacoco-maven-plugin, so no coverage report is made: add it with the "
                    f"`prepare-agent` goal and the `report` goal bound to the `test` phase ({REPORT_BIND_MAVEN})"]
        execs = re.findall(r"<execution>.*?</execution>", x, flags=re.S)
        if not any("<goal>report</goal>" in e and re.search(r"<phase>\s*test\s*</phase>", e) for e in execs) \
                and not fast_row_writes_report(root):
            return ["jacoco-maven-plugin does not write its report in the `test` phase, so the fast test run "
                    "(`mvn test`) leaves only `target/jacoco.exec` and the scan finds no `jacoco.xml` (the "
                    "`report` goal's own phase is `verify`): bind `report` to `test` in pom.xml "
                    f"({REPORT_BIND_MAVEN})"]
        return []
    for name in ("build.gradle", "build.gradle.kts"):
        g = root / name
        if g.is_file():
            x = g.read_text(encoding="utf-8", errors="replace")
            if "jacoco" not in x:
                return [f"{name} does not apply the `jacoco` plugin, so no coverage report is made"]
            if not re.search(r"finalizedBy\s*\(?\s*['\"]?(tasks\.)?jacocoTestReport", x):
                return [f"in {name} the `test` task is not finalized by `jacocoTestReport`, so the fast test run "
                        "writes no XML report for the scan: add `test { finalizedBy jacocoTestReport }` and "
                        "`jacocoTestReport { reports { xml.required = true } }`"]
            return []
    if not any((root / n).is_file() for n in BUILD_FILES):
        return ["the project has no build file yet: the cycle that creates it must make the fast test command "
                "write the coverage report too (for Maven the JaCoCo `report` goal bound to `test`), because the "
                "scan runs right after the fast tests"]
    return []


SPLIT_DEFAULTS = {"pom.xml": ("src/main/java", "src/test/java", "target/classes", "target/site/jacoco/jacoco.xml"),
                  "build.gradle": ("src/main/java", "src/test/java", "build/classes/java/main",
                                   "build/reports/jacoco/test/jacocoTestReport.xml"),
                  "build.gradle.kts": ("src/main/java", "src/test/java", "build/classes/java/main",
                                       "build/reports/jacoco/test/jacocoTestReport.xml")}


def source_split_gap(root, tpl=""):
    """The scanner CLI (not `mvn sonar:sonar` / `gradle sonar`) does not read the build file: without
    `sonar.tests` it analyses the test code as product code, whose lines no test covers — the coverage
    stays low even with a report (measured: 6.7% on new code with two test classes counted as product)."""
    root = Path(root)
    build = next((b for b in SPLIT_DEFAULTS if (root / b).is_file()), None)
    if not build or re.search(r"sonar:sonar|gradlew?\s+sonar\b", tpl or ""):
        return []
    text = tpl or ""
    props = root / "sonar-project.properties"
    if props.is_file():
        text += "\n" + props.read_text(encoding="utf-8", errors="replace")
    if re.search(r"sonar\.tests\s*[=:]", text):
        return []
    src, tests, binaries, report = SPLIT_DEFAULTS[build]
    return [f"the scanner does not know the test folders (no `sonar.tests`), so it counts the test code as "
            f"uncovered product code and the coverage stays low — the scanner CLI does not read the `sonar.*` "
            f"properties of {build}: write `sonar-project.properties` with `sonar.sources={src}`, "
            f"`sonar.tests={tests}`, `sonar.java.binaries={binaries}` and "
            f"`sonar.coverage.jacoco.xmlReportPaths={report}`"]


def coverage_setup_gaps(root, tpl=""):
    """The report gaps (below) and the missing source / test split of the scanner."""
    return _report_gaps(root) + source_split_gap(root, tpl)


def fast_row_writes_report(root):
    """The project's fast test row asks for the report itself (`… test jacoco:report`)."""
    try:
        conv = (Path(root) / "conventions.md").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    return any(re.search(r"\|\s*gyors\s*\|", ln) and "jacoco:report" in ln for ln in conv.splitlines())


def coverage_note(root, tpl=""):
    gaps = coverage_setup_gaps(root, tpl)
    return ("; ⚠ coverage: " + "; ".join(gaps) + " — until then the new-code coverage condition of the "
            "Quality Gate fails") if gaps else ""


def stale_coverage_reports(ctx, cmd):
    """The coverage reports the scanner may have loaded that are older than the round itself (an earlier
    run's file: the coverage it shows is not this code's). The paths come from the scanner command and the
    project's `sonar-project.properties`, else the scanner's defaults; the round's start is the
    `started_at` of its `results.json` (no start → nothing is said)."""
    root = Path(ctx.project_root)
    rnd = ((ctx.cycle or {}).get("round") or {}).get("dir")
    try:
        started = float(json.loads((root / rnd / "results.json").read_text(encoding="utf-8"))["started_at"])
    except (TypeError, OSError, ValueError, KeyError):
        return []
    text = cmd
    props = root / "sonar-project.properties"
    if props.is_file():
        text += "\n" + props.read_text(encoding="utf-8", errors="replace")
    named = [p.strip() for m in COVERAGE_PROP_RE.finditer(text) for p in m.group(2).split(",") if p.strip()]
    stale = []
    for rel in named or COVERAGE_DEFAULTS:
        f = root / rel
        if f.is_file() and f.stat().st_mtime < started - 2:
            stale.append(rel)
    return stale


def stale_note(stale):
    return (f" — the coverage report the scanner read is older than this round ({', '.join(stale)}): an "
            f"earlier run's file, not this code's coverage; the fast test row of the run table must produce it "
            f"before the scan (e.g. `./mvnw -B -ntp test jacoco:report`)") if stale else ""


# Sonar does not apply the coverage and duplication conditions to a small change (fewer than 20 new lines):
# the Quality Gate is OK then whatever the coverage is — the answer says so, so that a green gate is not
# read as covered code
IGNORED_SHORT = "the server ignored the coverage and duplication conditions (a small change: fewer than 20 new lines)"
IGNORED_NOTE = ("The server ignored the coverage and duplication conditions of the Quality Gate: the new code is "
                "smaller than Sonar's limit (20 new lines), so the gate is OK whatever the coverage is.")

def condition_items(conditions, scan_out="", stale=(), gaps=()):
    no_report = bool(NO_COVERAGE_RE.search(scan_out or ""))
    def extra(c):
        if "coverage" not in str(c.get("metricKey", "")):
            return ""
        note = NO_COVERAGE_NOTE if no_report else stale_note(stale)
        if gaps:
            note += " — in this project: " + "; ".join(gaps)
        return note
    return [{"id": f"qg:{c.get('metricKey', '?')}", "text": "Quality Gate condition failed: " + fmt_condition(c)
             + extra(c)} for c in conditions]


FIX_INSTRUCTIONS = (
    "Fix the items in the code; sonar-report.md lists every finding with its severity and location.\n"
    "- A finding item (`<rule>:<file>:<fingerprint>`) is an open BLOCKER / CRITICAL / MAJOR finding on the new "
    "code: fix it according to the rule. Never switch the rule off, never add NOSONAR, never change the Sonar "
    "settings or the plugin's config.\n"
    "- A Quality Gate item (`qg:<metric>`) is a failed condition. If it is fixable in the cycle's own code "
    "(missing tests for the new branches, duplication in the new code), fix it without weakening existing "
    "tests. If it is outside the cycle's scope (inherited code, a project-level threshold), do not touch the "
    "code: report it back as not fixable in this cycle, so that a human decides.\n"
    "- A coverage item that says the scanner imported NO coverage report is a project-configuration gap: "
    "set up the report and the scanner's report path in the project (its `sonar-project.properties` or build "
    "file — project-side scanner settings, not the Sonar server or the plugin's config), as the item says. "
    "The report must exist after the FAST test command alone (the scan runs right after it): a goal bound to "
    "`verify` or a report made only by the heavy tests does not reach the scan. Check it with the fast test "
    "command, not with `verify`.\n"
    "- MINOR and INFO findings are not items; leave them.")


def write_report(ctx, t, status, failed, issues, blocking, notes):
    counts = {sev: sum(1 for i in issues if i.get("severity") == sev) for sev in SEVERITIES}
    lines = [f"# Sonar Quality Gate — {t['key']}", "",
             f"- **Server:** {t['url']}",
             f"- **Quality Gate:** {status}"]
    if t["pr"]:
        lines.append(f"- **Pull request:** {t['pr'].get('AS_PR_ID')} "
                     f"({t['pr'].get('AS_HEAD_REF')} -> {t['pr'].get('AS_BASE_REF')})")
    lines += [f"- {n}" for n in notes] + [""]
    if failed:
        lines += ["## Failed conditions", ""] + [f"- {fmt_condition(c)}" for c in failed] + [""]
    lines += ["## Open findings by severity" + ("" if t["pr"] else " (new code)"), "",
              "| Severity | Count |", "|---|---|"]
    lines += [f"| {sev} | {counts[sev]} |" for sev in SEVERITIES] + [""]
    if blocking:
        lines += ["## Blocking findings", "", "| Severity | Location | Message | Rule |", "|---|---|---|---|"]
        for i in blocking:
            msg = (i.get("message") or "").replace("|", "\\|")
            lines.append(f"| {i.get('severity')} | `{file_of(i)}:{i.get('line', '?')}` | {msg} | {i.get('rule')} |")
        lines.append("")
    rest = [i for i in issues if i not in blocking]
    if rest:
        lines += ["## Other findings (not items)", ""]
        lines += [f"- {i.get('severity')} `{file_of(i)}:{i.get('line', '?')}` — {i.get('message') or ''} "
                  f"({i.get('rule')})" for i in rest] + [""]
    ctx.out(REPORT_NAME).write_text("\n".join(lines), encoding="utf-8")


def verdict(ctx, s, t, notes, task=None, scan_out="", stale=()):
    if not (wait_for_task(t, task, t["wait"]) if task else wait_for_analysis(t, t["wait"])):
        notes.append("the server was still processing the analysis at the deadline")
    params = {"projectKey": t["key"]}
    if t["pr"]:
        params["pullRequest"] = t["pr"]["AS_PR_ID"]
    try:
        qg = http(t["url"], "/api/qualitygates/project_status", params, t["token"])
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise refused(t, e.code)
        raise Fatal(f"the Quality Gate query answered HTTP {e.code}",
                    f"Check the server and project `{t['key']}`; the scanner output is in {LOG_NAME}.")
    except Exception as e:  # noqa: BLE001
        raise unreachable(t, getattr(e, "reason", None) or e)
    ps = qg.get("projectStatus") or {}
    status = ps.get("status") or "NONE"
    failed = [c for c in ps.get("conditions") or [] if c.get("status") == "ERROR"]
    ignored = bool(ps.get("ignoredConditions"))
    if ignored:
        notes.append(IGNORED_NOTE)
    iparams = {"componentKeys": t["key"], "resolved": "false", "ps": "500", "severities": ",".join(SEVERITIES)}
    if t["pr"]:
        iparams["pullRequest"] = t["pr"]["AS_PR_ID"]
    else:
        iparams["inNewCodePeriod"] = "true"
    if t["organization"]:
        iparams["organization"] = t["organization"]
    try:
        issues = http(t["url"], "/api/issues/search", iparams, t["token"]).get("issues") or []
    except Exception as e:  # noqa: BLE001 — the gate still decides; the report says it
        issues = []
        notes.append(f"the findings could not be queried: {getattr(e, 'reason', None) or e}")
    blocking_sev = blocking_set(s)
    blocking = [i for i in issues if str(i.get("severity") or "").upper() in blocking_sev]
    if stale:
        notes.append("the coverage report the scanner read is older than this round: " + ", ".join(stale))
    write_report(ctx, t, status, failed, issues, blocking, notes)
    reports = [REPORT_NAME, LOG_NAME]
    where = f"{t['key']}" + (f" (pull request {t['pr']['AS_PR_ID']})" if t["pr"] else "") + \
        (f" — {COMMUNITY_NOTE}" if t.get("community") else "")
    if status == "OK":
        ctx.finish(ap.PASS, f"Quality Gate OK on {where}: {plural(len(blocking), 'blocking finding')}, "
                            f"{plural(len(issues) - len(blocking), 'other open finding')}" + (f" — {IGNORED_SHORT}" if ignored else ""), reports=reports)
    if status == "NONE":
        raise Fatal(f"no Quality Gate result for {where} (status NONE)",
                    "The server has not finished the analysis, or no Quality Gate is assigned to the project; "
                    "check the project on the Sonar UI.")
    items = finding_items(blocking) + condition_items(failed, scan_out, stale,
                                                      coverage_setup_gaps(ctx.project_root, text(s, "scanner_command")))
    if not items:
        raise Fatal(f"Quality Gate {status} on {where}, but the server reports no failed condition",
                    "Look at the project on the Sonar UI; a human decides.")
    ctx.finish(ap.FAIL_FIXABLE, f"Quality Gate {status} on {where}: {plural(len(blocking), 'blocking finding')}, "
                                f"{plural(len(failed), 'failed condition')}", items=items, reports=reports,
               instructions=FIX_INSTRUCTIONS)


# ── the actions ─────────────────────────────────────────────────────────────────

def skip_reason(s):
    ci = ap.in_ci()
    if flag(s, "only_in_ci") and not ci:
        return "only_in_ci is set and this is not a CI run"
    if flag(s, "skip_in_ci") and ci:
        return "skip_in_ci is set and this is a CI run"
    return None


def do_check(ctx, s):
    reason = skip_reason(s)
    if reason:
        check_template(ctx, s, need_runtime=False)
        if not ap.in_ci():
            # only_in_ci on a developer machine: the shape of the settings only
            build_url(ctx, s)
            for name in ("project_key", "token_env"):
                if not text(s, name):
                    raise Fatal(f"setting `{name}` is empty", setup_hint(ctx))
        ctx.finish(ap.SKIPPED, f"settings look complete; the server is not checked here: {reason}"
                               + coverage_note(ctx.project_root, text(s, "scanner_command")))
    check_template(ctx, s)
    t = resolve(ctx, s, need_cycle=False)
    probe(t, strict=t["ci"])
    ctx.finish(ap.PASS, f"the Sonar server at {t['url']} is UP and accepts the token `{t['token_name']}`; "
                        f"project key `{t['base_key']}`" + coverage_note(ctx.project_root, text(s, "scanner_command")))


def do_run(ctx, s):
    reason = skip_reason(s)
    if reason:
        ctx.finish(ap.SKIPPED, f"Sonar (remote) did not run: {reason}")
    tpl = check_template(ctx, s)
    community = False
    if ap.in_ci():
        community = server_edition(resolve(ctx, s, need_cycle=False)) == "community"
    t = resolve(ctx, s, need_cycle=True, community=community)
    probe(t, strict=t["ci"] and not community)
    cycle_id = (ctx.cycle or {}).get("id")
    switches = scan_switches(t, cycle_id)
    notes = [COMMUNITY_NOTE] if community else []
    if not t["pr"] and not baseline_done(ctx):
        base = baseline_scan(ctx, tpl, t, switches)
        ctx.out(BASELINE_MARK).write_text(json.dumps({"base_commit": base, "key": t["key"]}) + "\n", encoding="utf-8")
        notes.append(f"baseline scan of the cycle's base commit {base[:10]} ran first (the cycle's first analysis "
                     f"in `{t['key']}`)")
    cmd = scanner_command(tpl, t, ctx.project_root, switches + [("sonar.buildString", build_string(ctx)),
                                      ("sonar.exclusions", scan_exclusions(ctx.project_root, tpl))])
    rc, out = run_scanner(ctx, cmd, ctx.project_root, t["token"], "analysis")
    if rc:
        ctx.finish(ap.FAIL_FATAL, f"the Sonar scanner failed (exit {rc}): {last_line(out)}", reports=[LOG_NAME],
                   instructions=f"The analysis did not run — an environment or scanner problem, not a code finding. "
                                f"See {LOG_NAME} in the output folder; run the scanner command by hand to reproduce. "
                                f"If the server refused a pull request analysis, its plan may not allow it.")
    verdict(ctx, s, t, notes, task=ce_task_id(out), scan_out=out, stale=stale_coverage_reports(ctx, cmd))


def main():
    ctx = ap.context()
    s = ctx.settings()
    try:
        if ctx.action == "teardown":
            ctx.finish(ap.PASS, "sonar-remote creates nothing, so there is nothing to tear down")
        if ctx.action == "check":
            do_check(ctx, s)
        do_run(ctx, s)
    except Fatal as e:
        reports = [LOG_NAME] if ctx.out(LOG_NAME).is_file() else []
        ctx.finish(ap.FAIL_FATAL, e.message, reports=reports, instructions=e.instructions)


if __name__ == "__main__":
    main()
