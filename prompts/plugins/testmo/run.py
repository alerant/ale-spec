#!/usr/bin/env python3
"""testmo — the validation's test results as a Testmo automation run, and the test plan's
scenarios as Testmo test cases linked to those results. Contract 1.

One mode per instance (`mode`):

  results  bind to `after_validate`. Reads the last round's `results.json` (cycle.round.dir), takes
           the categories run with a `junit*` format, and uploads their JUnit files as one Testmo
           automation run: one thread per category. Run name `{cycle} · {round}{suffix}` (suffix
           ` · pr` in the PR round, ` · STOPPED` on the stop path), tags `alespec`, `cycle-NN`, the
           branch and `extra_tags`, fields (cycle, round, commit, branch, dirty, outcome) and links
           (the PR and the CI run, when known). Then it links the uploaded automated tests to the
           `TS-NN` test cases of the cycle folder, by the plan's test function -> TS-NN pairs
           (`cycle.test_cases`; a `TC-NN` through the Spec coverage table, `cycle.tc_ts`; a JUnit test
           whose name carries a `TS-NN`).
  cases    bind to `after_plan_test` (and `after_manual_test_plan`, `after_doc_sync`). Writes the plan's `TS-NN` scenarios (`cycle.scenarios`) as
           test cases into a folder named after the cycle folder (under `folder_root`, if set):
           new TS-NN -> created, existing -> updated (no duplicates), gone -> tagged
           `alespec-retired`, back again -> the tag comes off. Nothing is ever deleted. On the stop
           path (`point.stopped`) the plan is not approved: SKIPPED, no Testmo call.
           Bound to `after_manual_test_plan` too, it writes the `TG-NN` groups of
           `manual-test-plan.md` (`cycle.manual`) as manual test cases into the `manual` subfolder of
           the cycle folder: the steps with their calls and expected results, the description with
           the prerequisite, the environment, the `.http` blocks and the cleanup; tags
           `alespec-manual`, `tg-nn`, `dod-nn`, `from-ts-nn`. Same sync rules (by TG-NN).
           The project's test inventory (`cycle.inventory`, the `TI-NNN` items of
           `docs-generated/test-description.md`) goes into ONE project-level folder (`inventory_folder`,
           next to the cycle folders): one case per `TI-NNN`, found by its `ti-nnn` tag, so a reused test
           is never a second case. The `cases` mode syncs it with the scenarios; bound to
           `after_doc_sync`, it syncs only the inventory (the doc-sync updates it at the end of a cycle).
           The `results` mode links an uploaded test to its `TI-NNN` case too (the item's run command
           names the test; its file the class), so a reused test collects its results across cycles.

Settings (`plugin_settings`, defaults in plugin.json):
  mode                  results | cases (required)
  instance              the Testmo address, e.g. https://example.testmo.net
  project_id            the Testmo project's numeric id
  token_env             the NAME of the secret holding the API token (in CI also TESTMO_TOKEN)
  uploader              rest (default: the plugin converts JUnit itself) | cli (the official
                        Testmo CLI in a container, `cli_version`, `runtime`, `image`)
  cli_version           the @testmo/testmo-cli version for `cli` (default 1.5.0)
  runtime               auto (podman, then docker) | podman | docker | local (npx on PATH)
  image                 the Node image for the container (default docker.io/library/node:22-alpine)
  source_prefix         put before the Testmo source name (the test category: one source and one run per
                        category, `unit`, `integration` …)
  rounds                all (default): every round of the validation not yet in Testmo is its own run
                        (a failed round too) | last: only the last round
  run_name              the run name template: {cycle} {round} {suffix} {cycle_dir} {branch}
  milestone             an existing milestone's name ("" = none; a missing one is a warning)
  extra_tags            more tags for the run and the cases (list)
  folder_root           a parent folder above the cycle folder ("" = none)
  inventory_folder      the folder of the test inventory's TI-NNN cases (default "Test-inventory"),
                        next to the cycle folders
  template              the case template's name (default "Case (steps)")
  only_in_ci / skip_in_ci
  fail_on_upload_error  false (default): a Testmo error is a warning and the answer PASS;
                        true: FAIL_FATAL
  http_timeout          seconds per HTTP call (default 30)

Answer: PASS (uploaded, or a Testmo error as a warning) · SKIPPED (nothing to upload, the stop
path of `cases`, only_in_ci / skip_in_ci) · FAIL_FATAL (settings, a missing secret, an unknown
template, no container runtime for `cli`; a Testmo error with fail_on_upload_error). No
FAIL_FIXABLE: no fix loop consumes the items at these anchors.

The token goes only into the `Authorization: Bearer` header (REST) or the TESTMO_TOKEN environment
variable of the CLI (`-e TESTMO_TOKEN` without a value); never on a command line, in a log or a report.
"""

import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import alespec_plugin as ap

MODES = ("results", "cases")
UPLOADERS = ("rest", "cli")
RUNTIMES = ("podman", "docker")
REPORT_NAME = "testmo-report.md"
LOG_NAME = "testmo-cli.log"
RESOURCES_NAME = "testmo-resources.json"
TESTS_PER_BATCH = 250       # the Testmo CLI's batch size (append)
CASES_PER_BATCH = 100       # the API's limit for POST/PATCH cases (measured)
PER_PAGE = 100              # the largest page size the API accepts (15/25/50/100)
RETIRED = "alespec-retired"
TS_RE = re.compile(r"\bTS-\d+\b", re.IGNORECASE)
TI_RE = re.compile(r"\bTI-\d{3}\b", re.IGNORECASE)
INVENTORY_TAG = "alespec-inventory"
DOC_SYNC_POINT = "after_doc_sync"
LINKING_OFF = "automation linking is disabled"


class Fatal(Exception):
    """A settings or environment problem: FAIL_FATAL with instructions."""

    def __init__(self, message, instructions=""):
        super().__init__(message)
        self.instructions = instructions


class Upload(Exception):
    """A Testmo error during the run: a warning, or FAIL_FATAL with fail_on_upload_error."""

    def __init__(self, message, code=None):
        super().__init__(message)
        self.code = code


# ── small helpers ─────────────────────────────────────────────────────────────

def as_list(value):
    if value is None or value == "":
        return []
    if isinstance(value, (list, tuple)):
        return [str(v).strip() for v in value if str(v).strip()]
    return [str(value).strip()]


def as_bool(value):
    return value is True or str(value).strip().lower() in ("1", "true", "yes")


def slug(text):
    """lower-case [a-z0-9-] (Testmo's source format; also used for tags)."""
    return re.sub(r"-{2,}", "-", re.sub(r"[^a-z0-9-]+", "-", str(text or "").lower())).strip("-")


def uniq(items):
    out = []
    for i in items:
        if i and i not in out:
            out.append(i)
    return out


def tag(text):
    return re.sub(r"[^a-z0-9._-]+", "-", str(text or "").strip().lower()).strip("-")


def setup_hint(ctx):
    return f"/as-project-setup {ctx.instance}" if ctx.instance else "/as-project-setup plugins"


def git(root, *args):
    try:
        r = subprocess.run(["git", *args], cwd=str(root), capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def current_branch(root):
    for var in ("AS_HEAD_REF", "AS_BRANCH", "GITHUB_HEAD_REF", "CI_MERGE_REQUEST_SOURCE_BRANCH_NAME",
                "SYSTEM_PULLREQUEST_SOURCEBRANCH", "CHANGE_BRANCH", "BRANCH_NAME"):
        if os.environ.get(var):
            return re.sub(r"^refs/heads/", "", os.environ[var])
    name = git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if name and name != "HEAD":
        return name
    for var in ("GITHUB_REF_NAME", "CI_COMMIT_REF_NAME", "BUILD_SOURCEBRANCHNAME"):
        if os.environ.get(var):
            return os.environ[var]
    return ""


def ci_links():
    """[(name, url)]: the PR and the CI run, from the usual CI variables."""
    env, links = os.environ, []
    pr = env.get("AS_PR_ID", "").strip()
    if env.get("AS_PR_URL"):
        links.append(("Pull request", env["AS_PR_URL"]))
    elif pr and env.get("GITHUB_REPOSITORY"):
        server = env.get("GITHUB_SERVER_URL", "https://github.com").rstrip("/")
        links.append(("Pull request", f"{server}/{env['GITHUB_REPOSITORY']}/pull/{pr}"))
    elif env.get("CI_MERGE_REQUEST_PROJECT_URL") and env.get("CI_MERGE_REQUEST_IID"):
        links.append(("Merge request", f"{env['CI_MERGE_REQUEST_PROJECT_URL']}/-/merge_requests/"
                                       f"{env['CI_MERGE_REQUEST_IID']}"))
    if env.get("GITHUB_REPOSITORY") and env.get("GITHUB_RUN_ID"):
        server = env.get("GITHUB_SERVER_URL", "https://github.com").rstrip("/")
        links.append(("CI run", f"{server}/{env['GITHUB_REPOSITORY']}/actions/runs/{env['GITHUB_RUN_ID']}"))
    elif env.get("CI_PIPELINE_URL"):
        links.append(("CI run", env["CI_PIPELINE_URL"]))
    elif env.get("SYSTEM_COLLECTIONURI") and env.get("SYSTEM_TEAMPROJECT") and env.get("BUILD_BUILDID"):
        links.append(("CI run", f"{env['SYSTEM_COLLECTIONURI'].rstrip('/')}/{env['SYSTEM_TEAMPROJECT']}"
                                f"/_build/results?buildId={env['BUILD_BUILDID']}"))
    return [(n, u) for n, u in links if u.startswith(("http://", "https://"))]


def cycle_label(cycle):
    name = Path(cycle.get("dir") or "").name or str(cycle.get("id") or "")
    m = re.search(r"cycle-\d+", name)
    return (m.group(0) if m else name) or "cycle"


# ── settings ──────────────────────────────────────────────────────────────────

def settings_problem(ctx, s):
    """(message, instructions) of the first settings problem, or None."""
    hint = setup_hint(ctx)
    mode = str(s.get("mode") or "").strip()
    if mode not in MODES:
        return (f"setting `mode` is {mode!r}, not one of {', '.join(MODES)}",
                f"Set `mode` to `results` (bind to after_validate) or `cases` (bind to after_plan_test, "
                f"after_manual_test_plan and after_doc_sync) "
                f"with {hint}.")
    if not re.match(r"^https?://[^/\s]+", str(s.get("instance") or "").strip()):
        return ("setting `instance` is not a Testmo address",
                f"Set `instance` to the Testmo address, e.g. https://example.testmo.net, with {hint}.")
    if not str(s.get("project_id") or "").strip().isdigit():
        return ("setting `project_id` is not a number",
                f"Set `project_id` to the numeric id of the Testmo project (in the project's URL) with {hint}.")
    if not str(s.get("token_env") or "").strip():
        return ("setting `token_env` is empty",
                f"Set `token_env` to the NAME of the token variable (e.g. TESTMO_05_TOKEN) with {hint}.")
    if mode == "results" and str(s.get("uploader") or "rest").strip() not in UPLOADERS:
        return (f"setting `uploader` is {s.get('uploader')!r}, not one of {', '.join(UPLOADERS)}",
                f"Set `uploader` to `rest` or `cli` with {hint}.")
    if str(s.get("runtime") or "auto").strip().lower() not in ("auto", "local") + RUNTIMES:
        return (f"setting `runtime` is {s.get('runtime')!r}",
                f"Set `runtime` to auto, podman, docker or local with {hint}.")
    return None


def token_of(ctx, s):
    name = str(s.get("token_env") or "").strip()
    value = ctx.secret(name)
    if not value and ap.in_ci():
        value = ctx.secret("TESTMO_TOKEN")
    if not value:
        raise Fatal(f"secret {name} is not set",
                    f"Put {name}=<Testmo API token> into .alespec-secrets/local.env (one line; create the file if missing; in CI: the secret "
                    f"store, as {name} or TESTMO_TOKEN). The token is created in Testmo under your "
                    "profile, API access.")
    return value


# ── the Testmo REST client ────────────────────────────────────────────────────

class Testmo:
    def __init__(self, ctx, s, token):
        self.ctx = ctx
        self.web = str(s["instance"]).strip().rstrip("/")
        self.base = self.web + "/api/v1/"
        self.project = int(str(s["project_id"]).strip())
        self.timeout = float(s.get("http_timeout") or 30)
        self.auth = "Bearer " + token
        self.calls = 0

    def call(self, method, path, body=None):
        url = self.base + path.lstrip("/")
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(url, data=data, method=method,
                                     headers={"Authorization": self.auth, "Accept": "application/json",
                                              "Content-Type": "application/json",
                                              "User-Agent": "ale-spec-testmo"})
        self.calls += 1
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            try:
                detail = json.loads(e.read().decode("utf-8", "replace")).get("message") or ""
            except (ValueError, OSError, AttributeError):
                detail = ""
            hint = " (check the token and its permissions)" if e.code in (401, 403) else ""
            text = f"Testmo answered HTTP {e.code} on {method} {path.split('?')[0]}{hint}"
            raise Upload(text + (f": {str(detail)[:300]}" if detail else ""), e.code)
        except (urllib.error.URLError, OSError, ValueError) as e:
            raise Upload(f"Testmo unreachable at {self.web} ({getattr(e, 'reason', e)})")
        try:
            return json.loads(raw) if raw.strip() else {}
        except ValueError:
            raise Upload(f"Testmo answered non-JSON on {method} {path.split('?')[0]}")

    def pages(self, path, params=None):
        """Every item of a paged list."""
        out, page = [], 1
        while True:
            q = dict(params or {}, page=page, per_page=PER_PAGE)
            data = self.call("GET", f"{path}?{urllib.parse.urlencode(q)}")
            out.extend(data.get("result") or [])
            nxt = data.get("next_page")
            if not nxt or nxt == page:
                return out, data.get("expands") or {}
            page = nxt

    # the project's objects
    def project_info(self):
        return self.call("GET", f"projects/{self.project}").get("result") or {}

    def templates(self):
        return self.call("GET", f"projects/{self.project}/templates").get("result") or []

    def milestone_id(self, name):
        items, _ = self.pages(f"projects/{self.project}/milestones")
        for m in items:
            if str(m.get("name") or "").strip().lower() == name.strip().lower():
                return m.get("id")
        return None

    def folders(self):
        items, _ = self.pages(f"projects/{self.project}/folders")
        return items

    def folder(self, name, parent_id, existing, create):
        for f in existing:
            if f.get("name") == name and (f.get("parent_id") or None) == (parent_id or None):
                return f.get("id")
        if not create:
            return None
        body = {"name": name}
        if parent_id:
            body["parent_id"] = parent_id
        made = (self.call("POST", f"projects/{self.project}/folders", {"folders": [body]}).get("result") or [{}])[0]
        existing.append(made)
        return made.get("id")

    def cycle_folder(self, s, cycle, create):
        """The id of the cycle's folder (under folder_root), or None."""
        existing = self.folders()
        parent = None
        root = str(s.get("folder_root") or "").strip()
        if root:
            parent = self.folder(root, None, existing, create)
            if not parent:
                return None
        name = Path(cycle.get("dir") or "").name or str(cycle.get("id") or "cycle")
        return self.folder(name, parent, existing, create)

    def inventory_folder(self, s, create):
        """The id of the project-level test inventory folder (next to the cycle folders), or None."""
        existing = self.folders()
        parent = None
        root = str(s.get("folder_root") or "").strip()
        if root:
            parent = self.folder(root, None, existing, create)
            if not parent:
                return None
        name = str(s.get("inventory_folder") or "Test-inventory").strip() or "Test-inventory"
        return self.folder(name, parent, existing, create)

    def cases_in(self, folder_id):
        """[case] of a folder, each with `tag_names` (lower case) and `link_ids`."""
        items, expands = self.pages(f"projects/{self.project}/cases",
                                    {"folder_id": folder_id, "expands": "tags,automation_links"})
        names = {t.get("id"): str(t.get("name") or "").lower() for t in expands.get("tags") or []}
        for c in items:
            tags = c.get("tags") or []
            c["tag_names"] = [names.get(t, "") if not isinstance(t, dict) else str(t.get("name") or "").lower()
                              for t in tags]
            links = c.get("automation_links") or []
            c["link_ids"] = [l if not isinstance(l, dict) else l.get("automation_case_id") for l in links]
        return items


# ── results: JUnit -> Testmo tests ────────────────────────────────────────────

def _float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def junit_tests(path):
    """[Testmo test] from a JUnit XML file (the CLI's conversion: key = sha256 of `<classname>.<name>`,
    elapsed in microseconds, the failure text as a highlighted console field)."""
    root = ET.parse(str(path)).getroot()
    out = []
    for tc in root.iter("testcase"):
        name = tc.get("name")
        if not name:
            continue
        folder = tc.get("classname") or tc.get("class") or ""
        test = {"key": hashlib.sha256(((folder + "." if folder else "") + name).encode("utf-8")).hexdigest(),
                "name": name[:750], "status": "passed", "folder": (folder or "Unnamed folder")[:750],
                "fields": [], "artifacts": []}
        t = _float(tc.get("time"))
        if t is None:
            t = _float(tc.get("duration"))
        if t is not None:
            test["elapsed"] = int(round(t * 1000000))
        if tc.get("file"):
            test["file"] = tc.get("file")[:750]
        if str(tc.get("line") or "").isdigit():
            test["line"] = int(tc.get("line"))
        for status in ("skipped", "failure", "error"):
            for el in tc.findall(status):
                text = (el.text or "").strip()
                value = text or el.get("message") or el.get("type")
                if value:
                    if text and el.get("message"):
                        value = el.get("message") + "\n\n" + text
                    test["fields"].append({"type": 4, "name": status.capitalize(),
                                           "value": value[:16 * 1024], "is_highlight": True})
                test["status"] = status
        out.append(test)
    return out


def junit_entries(ctx, round_dir, warnings):
    """(results.json, [(category, Path)]) — the junit categories with an existing result file."""
    rj = round_dir / "results.json"
    try:
        data = json.loads(rj.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None, []
    files = []
    for e in data.get("results") or []:
        if not str(e.get("formatum") or "").strip().lower().startswith("junit"):
            continue
        cat = str(e.get("kategoria") or "tests")
        rel = e.get("eredmeny")
        if not rel:
            warnings.append(f"category `{cat}`: no result file recorded in results.json")
            continue
        observed = e.get("elapsed_s")
        if any(ch in str(rel) for ch in "*?["):
            # several result files of one category: `run-tests.py` records the pattern (`TEST-*.xml`)
            base = Path("/") if Path(rel).is_absolute() else ctx.project_root
            hits = sorted(x for x in base.glob(str(rel).lstrip("/")) if x.is_file())
            if not hits:
                warnings.append(f"category `{cat}`: no JUnit file matches {rel}")
            files += [(cat, x, None) for x in hits]    # one wall time for several files: not split
            continue
        p = Path(rel)
        p = p if p.is_absolute() else ctx.project_root / p
        if not p.is_file():
            warnings.append(f"category `{cat}`: the JUnit file {rel} is missing")
            continue
        files.append((cat, p, observed))
    return data, files


def run_shape(ctx, s, data, cats, branch, number=None, last_number=None):
    """name, source, tags, fields, links — the same for both uploaders. `number`: an earlier round of the
    same validation (uploaded before the last one); its outcome is `superseded by round-NN`."""
    cycle, point = ctx.cycle, ctx.point
    rnd = dict(cycle.get("round") or {})
    earlier = number is not None and number != rnd.get("number")
    if earlier:
        rnd["number"] = number
    stopped = bool(point.get("stopped")) and not earlier
    pr = bool(os.environ.get("AS_PR_ID")) or "pr-validate" in Path(rnd.get("dir") or "").parts
    label = cycle_label(cycle)
    round_label = f"round-{int(rnd.get('number') or 0):02d}"
    suffix = (" · pr" if pr else "") + (" · STOPPED" if stopped else "")
    template = str(s.get("run_name") or "{cycle} · {round}{suffix}")
    name = template
    for k, v in (("{cycle_dir}", Path(cycle.get("dir") or "").name), ("{cycle}", label),
                 ("{round}", round_label), ("{suffix}", suffix), ("{branch}", branch or "-")):
        name = name.replace(k, v)
    # one source per test category (`unit`, `integration` …): Testmo groups the runs and their trends by
    # source, as it groups the test suites of a CI pipeline; every category is its own run
    prefix = str(s.get("source_prefix") or "").strip()
    source = slug("-".join(([prefix] if prefix else []) + sorted(set(cats))[:1])) or "alespec"
    tags = ["alespec", tag(label)]
    if branch:
        tags.append(tag(branch))
    tags = uniq(tags + [tag(t) for t in as_list(s.get("extra_tags"))])
    commit = (data or {}).get("commit") or cycle.get("head_commit") or ""
    fields = [("Cycle", Path(cycle.get("dir") or "").name or label), ("Round", str(rnd.get("number") or "")),
              ("Commit", commit), ("Branch", branch), ("Dirty", str((data or {}).get("dirty")).lower()
                                                       if (data or {}).get("dirty") is not None else ""),
              ("Outcome", f"superseded by round-{int(last_number or 0):02d}" if earlier
               else ("stopped" if stopped else "closed")), ("Anchor", point.get("name") or "")]
    if os.environ.get("AS_PR_ID"):
        fields.append(("Pull request", os.environ["AS_PR_ID"]))
    fields = [(n, v) for n, v in fields if v]
    return {"name": name[:200], "source": source, "tags": tags, "fields": fields, "links": ci_links()}


def complete(api, path, timing):
    """Closing a thread or the run with its timing (microseconds; the run measures its own from the
    threads). A server that refuses the timing fields still gets the run closed — without a duration."""
    try:
        api.call("POST", path, timing)
    except Upload:
        api.call("POST", path, {})


def upload_rest(api, s, shape, files, warnings):
    """(run id, tests per category) through the REST API."""
    body = {"name": shape["name"], "source": shape["source"], "tags": shape["tags"],
            "fields": [{"type": 1, "name": n, "value": v[:750]} for n, v in shape["fields"]],
            "links": [{"name": n, "url": u} for n, u in shape["links"]]}
    ms = str(s.get("milestone") or "").strip()
    if ms:
        mid = api.milestone_id(ms)
        if mid:
            body["milestone_id"] = mid
        else:
            warnings.append(f"milestone `{ms}` does not exist in the Testmo project; the run has none")
    run_id = api.call("POST", f"projects/{api.project}/automation/runs", body).get("id")
    if not run_id:
        raise Upload("Testmo did not return the new run's id")
    counts = {}
    for cat, path, observed in files:
        try:
            tests = junit_tests(path)
        except (ET.ParseError, OSError) as e:
            warnings.append(f"category `{cat}`: the JUnit file is not readable ({e})")
            continue
        thread = api.call("POST", f"automation/runs/{run_id}/threads",
                          {"fields": [{"type": 1, "name": "Category", "value": cat}]}).get("id")
        for i in range(0, len(tests), TESTS_PER_BATCH):
            api.call("POST", f"automation/runs/threads/{thread}/append", {"tests": tests[i:i + TESTS_PER_BATCH]})
        timing = {"elapsed_computed": sum(int(t.get("elapsed") or 0) for t in tests)}
        if observed:
            timing["elapsed_observed"] = int(round(float(observed) * 1000000))
        complete(api, f"automation/runs/threads/{thread}/complete", timing)
        counts[cat] = counts.get(cat, 0) + len(tests)   # two result files of one category add up
    complete(api, f"automation/runs/{run_id}/complete", {"measure_elapsed": True})
    return run_id, counts


def find_runtime(choice):
    choice = (choice or "auto").strip().lower()
    if choice == "local":
        path = shutil.which("npx")
        return ("local", path) if path else (None, None)
    names = RUNTIMES if choice in ("", "auto") else (choice,)
    for name in names:
        path = shutil.which(name)
        if path:
            return name, path
    return None, None


def no_runtime(ctx, s):
    raise Fatal(f"no runtime found for the Testmo CLI (runtime: {s.get('runtime') or 'auto'})",
                "Install podman or docker (or Node.js with npx for runtime `local`) and make sure it is on "
                f"PATH, or set `uploader` to `rest` with {setup_hint(ctx)}. Then run the check again.")


def upload_cli(ctx, s, token, shape, files, warnings):
    """(run id, tests per category) through the official CLI."""
    name, path = find_runtime(s.get("runtime"))
    if not name:
        no_runtime(ctx, s)
    version = str(s.get("cli_version") or "1.5.0").strip()
    root = ctx.project_root.resolve()
    res = ctx.out(RESOURCES_NAME)
    res.write_text(json.dumps({"fields": [{"type": "string", "name": n, "value": v} for n, v in shape["fields"]],
                               "links": [{"name": n, "url": u} for n, u in shape["links"]],
                               "artifacts": []}, indent=2), encoding="utf-8")
    env = dict(os.environ, TESTMO_TOKEN=token)
    log = []

    def rel(p):
        try:
            return Path(p).resolve().relative_to(root).as_posix()
        except ValueError:
            return None

    def cli(args, mounts=()):
        if name == "local":
            cmd = [path, "-y", f"@testmo/testmo-cli@{version}"] + args
        else:
            cmd = [path, "run", "--rm", "-e", "TESTMO_TOKEN", "-v", f"{root.as_posix()}:/src:ro,z", "-w", "/src"]
            for i, m in enumerate(mounts):
                cmd += ["-v", f"{m.parent.as_posix()}:/ext{i}:ro,z"]
            cmd += [str(s.get("image") or "docker.io/library/node:22-alpine"),
                    "npx", "-y", f"@testmo/testmo-cli@{version}"] + args
        try:
            p = subprocess.run(cmd, cwd=str(root), env=env, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
            out, code = p.stdout or "", p.returncode
            log.append(f"$ testmo {' '.join(args)}\n[exit {code}]\n{out}{p.stderr or ''}")
        except OSError as e:
            out, code = "", -1
            log.append(f"$ testmo {' '.join(args)}\n{e}")
        ctx.out(LOG_NAME).write_text(ctx.mask("\n".join(log)), encoding="utf-8")
        if code != 0:
            raise Upload(f"the Testmo CLI failed on {args[0]} (exit {code}); see {LOG_NAME}")
        return out

    def where(p):
        """the path of a file as the CLI sees it (+ an extra mount when outside the project)."""
        r = rel(p)
        if r is not None:
            return r, []
        if name == "local":
            return str(p), []
        return f"/ext0/{p.name}", [p]

    instance = str(s["instance"]).strip().rstrip("/")
    res_path, _ = where(res)
    args = ["automation:run:create", "--instance", instance, "--project-id", str(s["project_id"]).strip(),
            "--name", shape["name"], "--source", shape["source"], "--resources", res_path]
    ms = str(s.get("milestone") or "").strip()
    if ms:
        args += ["--milestone", ms]
    for t in shape["tags"]:
        args += ["--tags", t]
    out = cli(args)
    ids = re.findall(r"^\s*(\d+)\s*$", out, re.MULTILINE)
    if not ids:
        raise Upload(f"the Testmo CLI did not print the new run's id; see {LOG_NAME}")
    run_id = int(ids[-1])
    counts = {}
    for cat, p, _observed in files:
        try:
            n = len(junit_tests(p))
        except (ET.ParseError, OSError) as e:
            warnings.append(f"category `{cat}`: the JUnit file is not readable ({e})")
            continue
        tres = ctx.out(f"testmo-thread-{slug(cat) or 'tests'}.json")
        tres.write_text(json.dumps({"fields": [{"type": "string", "name": "Category", "value": cat}]}),
                        encoding="utf-8")
        result_path, mounts = where(p)
        tres_path, _ = where(tres)
        cli(["automation:run:submit-thread", "--instance", instance, "--run-id", str(run_id),
             "--thread-resources", tres_path, "--results", result_path], mounts)
        counts[cat] = counts.get(cat, 0) + n
    cli(["automation:run:complete", "--instance", instance, "--run-id", str(run_id)])
    return run_id, counts


# ── results: linking the automated tests to the TS-NN cases ───────────────────

def base_name(name):
    return re.split(r"[\[(]", str(name or ""), 1)[0].strip()


def matches(func, test):
    """The plan's test function names this JUnit test: the name before `[`/`(` is the function, or
    `<classname>.<name>` ends with it (also `Class.test_x`, `module::test_x`)."""
    func = str(func or "").strip()
    if not func:
        return False
    norm = func.replace("::", ".").replace("/", ".")
    norm = re.sub(r"\.py\b", "", norm)
    name = base_name(test.get("name"))
    if name == norm:
        return True
    full = f"{test.get('folder') or ''}.{name}".replace("::", ".").replace("/", ".")
    return full == norm or full.endswith("." + norm)


def run_tests(api, run_ids):
    tests = []
    for run_id in run_ids if isinstance(run_ids, (list, tuple)) else [run_ids]:
        tests += api.pages(f"automation/runs/{run_id}/tests")[0]
    return tests


def patch_links(api, case, ids):
    merged = sorted(set(i for i in case["link_ids"] if i) | set(ids))
    api.call("PATCH", f"projects/{api.project}/cases", {"ids": [case["id"]], "automation_links": merged})


def link(api, s, cycle, tests, warnings):
    """[(TS-NN, case id, [automation case ids])] linked; problems become warnings.

    Three ways a test of the run belongs to a `TS-NN` case: the plan's test function names a `TS-NN`
    (`cycle.test_cases`); it names a `TC-NN` that stands in the same row of the plan's Spec coverage table
    as a `TS-NN` (`cycle.tc_ts`); or the JUnit test itself carries the id (an E2E script's `TS-03`)."""
    tc_ts = {k.upper(): [t.upper() for t in v] for k, v in (cycle.get("tc_ts") or {}).items()}
    pairs = {}
    for func, ids in (cycle.get("test_cases") or {}).items():
        ts = []
        for i in ids:
            i = str(i).upper()
            for t in ([i] if i.startswith("TS-") else tc_ts.get(i, [])):
                if t not in ts:
                    ts.append(t)
        if ts:
            pairs[func] = ts
    named = {}
    for t in tests:
        for ts in TS_RE.findall(f"{t.get('folder') or ''} {t.get('name') or ''}"):
            named.setdefault(ts.upper(), []).append(t)
    if not pairs and not named:
        warnings.append("no uploaded test is tied to a TS-NN scenario (the plan's test functions name no TS-NN or "
                        "TC-NN of the Spec coverage table, and no test name carries one): nothing to link")
        return []
    folder = api.cycle_folder(s, cycle, create=False)
    if not folder:
        warnings.append("no Testmo folder of this cycle (no `cases` upload yet): the results are not linked "
                        "to TS-NN cases")
        return []
    cases = {}
    for c in api.cases_in(folder):
        for t in c["tag_names"]:
            if TS_RE.fullmatch(t or ""):
                cases[t.upper()] = c
    if not cases:
        warnings.append("the cycle's Testmo folder has no TS-NN case: the results are not linked")
        return []
    want = {}
    for func, ts_ids in sorted(pairs.items()):
        hits = [t for t in tests if matches(func, t)]
        if not hits:
            warnings.append(f"`{func}` ({', '.join(ts_ids)}): no uploaded test matches it")
            continue
        for ts in ts_ids:
            if ts not in cases:
                warnings.append(f"`{func}`: {ts} has no case in the cycle's Testmo folder")
                continue
            want.setdefault(ts, set()).update(t.get("automation_case_id") for t in hits
                                              if t.get("automation_case_id"))
    for ts, hits in sorted(named.items()):
        if ts not in cases:
            warnings.append(f"the test `{hits[0].get('name')}`: {ts} has no case in the cycle's Testmo folder")
            continue
        want.setdefault(ts, set()).update(t.get("automation_case_id") for t in hits if t.get("automation_case_id"))
    done = []
    for ts, ids in sorted(want.items()):
        case = cases[ts]
        try:
            patch_links(api, case, ids)
        except Upload as e:
            if LINKING_OFF in str(e).lower():
                warnings.append("automation linking is disabled in the Testmo project (project settings): "
                                "the results are uploaded but not linked to the TS-NN cases")
                return done
            raise
        done.append((ts, case["id"], sorted(ids)))
    return done


def file_matches(path, test):
    """The JUnit test comes from this test file: its class (`folder`) is the file's module path
    (`src/test/java/com/x/AppTest.java` -> `com.x.AppTest`; `test/unit/test_a.py` -> `test.unit.test_a`)
    or names the file's stem as one of its parts."""
    folder = str(test.get("folder") or "").replace("::", ".").replace("/", ".").strip(".")
    if not folder:
        return False
    mod = re.sub(r"\.[A-Za-z0-9]{1,6}$", "", str(path)).replace("/", ".").strip(".")
    stem = mod.rsplit(".", 1)[-1]
    return (folder == mod or mod.endswith("." + folder) or folder.startswith(mod + ".")
            or f".{stem}." in f".{folder}.")


def inventory_tests(item, tests):
    """The uploaded tests of one `TI-NNN` item: by the selector of its run command (and its file, when
    known), else every test of its file."""
    files, sels = item.get("files") or [], item.get("selectors") or []
    in_file = [t for t in tests if any(file_matches(f, t) for f in files)] if files else list(tests)
    if sels:
        return [t for t in in_file if any(matches(sel, t) for sel in sels)]
    return in_file if files else []


def link_inventory(api, s, cycle, tests, warnings):
    """[(TI-NNN, case id, [automation case ids])]: the uploaded tests linked to the `TI-NNN` cases of the
    test inventory folder — a reused test collects its results across cycles in one case."""
    items = [i for i in cycle.get("inventory") or [] if i.get("id") and not i.get("retired")]
    if not items or not tests:
        return []
    want = {}
    for it in items:
        ids = {t.get("automation_case_id") for t in inventory_tests(it, tests) if t.get("automation_case_id")}
        if ids:
            want[it["id"].upper()] = ids
    if not want:
        return []
    folder = api.inventory_folder(s, create=False)
    if not folder:
        warnings.append("no test inventory folder in Testmo yet (the `cases` sync makes it): the results are "
                        "not linked to the TI-NNN cases")
        return []
    cases = inventory_cases(api, folder, warnings)
    done = []
    for ti, ids in sorted(want.items()):
        case = cases.get(ti)
        if not case:
            warnings.append(f"{ti} has no case in the test inventory folder: its results are not linked")
            continue
        try:
            patch_links(api, case, ids)
        except Upload as e:
            if LINKING_OFF in str(e).lower():
                return done
            raise
        done.append((ti, case["id"], sorted(ids)))
    return done


def earlier_rounds(ctx, s, round_dir):
    """The rounds of this validation before the last one that are not in Testmo yet: every `round-NN`
    folder next to the last one, after the newest round where this instance already ran `after_validate`
    (an earlier validation of the same folder uploaded those). `rounds: last` → none."""
    if str(s.get("rounds") or "all").strip().lower() == "last":
        return []
    m = re.search(r"round-0*(\d+)$", round_dir.name)
    if not m:
        return []
    cur = int(m.group(1))
    found = []
    for d in round_dir.parent.glob("round-*"):
        k = re.search(r"round-0*(\d+)$", d.name)
        if k and d.is_dir() and int(k.group(1)) < cur:
            found.append((int(k.group(1)), d))
    done = [n for n, d in found if (d / "plugins" / "after_validate" / (ctx.instance or "") / "result.json").is_file()]
    start = max(done) if done else 0
    return sorted((n, d) for n, d in found if n > start)


def upload_one(ctx, s, api, token, shape, files, warnings):
    uploader = str(s.get("uploader") or "rest").strip()
    if uploader == "cli":
        return upload_cli(ctx, s, token, shape, files, warnings)
    return upload_rest(api, s, shape, files, warnings)


def mode_results(ctx, s, warnings, lines):
    cycle = ctx.cycle
    rnd = cycle.get("round") or {}
    if not rnd.get("dir"):
        ctx.finish(ap.SKIPPED, "no validation round in the input — bind the `results` mode to after_validate")
    round_dir = ctx.project_root / rnd["dir"]
    data, files = junit_entries(ctx, round_dir, warnings)
    if data is None:
        ctx.finish(ap.SKIPPED, f"no results.json in {rnd['dir']} — nothing to upload")
    if not files:
        write_report(ctx, ["No JUnit result file in this round; nothing was uploaded."], warnings)
        ctx.finish(ap.SKIPPED, "no JUnit result file in this round (no category with a junit format, or "
                               "its file is missing)", reports=[REPORT_NAME])
    token = token_of(ctx, s)
    api = Testmo(ctx, s, token)
    branch = current_branch(ctx.project_root)
    uploader = str(s.get("uploader") or "rest").strip()
    last_no = int((cycle.get("round") or {}).get("number") or 0)
    # every round of this validation not yet in Testmo (the earlier ones first, a failed round too), and in
    # a round every test category its own run with its own source
    rounds = [(n, d) for n, d in earlier_rounds(ctx, s, round_dir)] + [(last_no, round_dir)]
    total, last_ids, cats_seen, runs, last_urls, done_rounds = 0, [], set(), 0, [], set()
    for n, d in rounds:
        r_data, r_files = (data, files) if d == round_dir else junit_entries(ctx, d, warnings)
        if not r_files:
            continue
        by_cat = {}
        for f in r_files:
            by_cat.setdefault(f[0], []).append(f)
        for cat, cat_files in by_cat.items():
            shape = run_shape(ctx, s, r_data, [cat], branch, number=n, last_number=last_no)
            run_id, counts = upload_one(ctx, s, api, token, shape, cat_files, warnings)
            url = f"{api.web}/automation/runs/view/{run_id}"
            k = sum(counts.values())
            total += k if d == round_dir else 0
            runs += 1
            cats_seen.add(cat)
            done_rounds.add(n)
            if d == round_dir:
                last_ids.append(run_id)
                last_urls.append(url)
            lines += [f"Run: [{shape['name']}]({url}) (id {run_id}, source `{shape['source']}`, uploader "
                      f"`{uploader}`) — {k} test(s)"]
    shape = run_shape(ctx, s, data, sorted(cats_seen)[:1], branch)
    lines += ["", f"- tags: {', '.join(f'`{t}`' for t in shape['tags'])}"]
    lines += [f"- {n}: {v}" for n, v in shape["fields"]]
    lines += [f"- link: {n} {u}" for n, u in shape["links"]] + [""]
    linked = []
    try:
        tests = run_tests(api, last_ids)
        linked = link(api, s, cycle, tests, warnings)
        linked += link_inventory(api, s, cycle, tests, warnings)
    except Upload as e:
        warnings.append(f"linking the results to the TS-NN / TI-NNN cases failed: {e}")
    if linked:
        lines += ["Linked to test cases:", ""] + [f"- {ts} (case {cid}): automated test(s) {', '.join(map(str, ids))}"
                                                 for ts, cid, ids in linked] + [""]
    write_report(ctx, lines, warnings)
    note = f"; {len(warnings)} warning(s), see {REPORT_NAME}" if warnings else ""
    ctx.finish(ap.PASS, f"{runs} Testmo run(s) uploaded ({len(done_rounds)} round(s), one run per test category); "
                        f"the last round `{shape['name']}`, {total} test(s): {', '.join(last_urls)}{note}",
               reports=[REPORT_NAME])


# ── cases: TS-NN scenarios -> test cases ──────────────────────────────────────

def template_of(api, s):
    want = str(s.get("template") or "Case (steps)").strip()
    for t in api.templates():
        if str(t.get("name") or "").strip().lower() == want.lower():
            return t
    raise Fatal(f"the Testmo case template `{want}` does not exist in project {api.project}",
                f"Set `template` to an existing case template's name (Testmo: project settings, templates; "
                f"e.g. `Case (steps)`) with /as-project-setup <instance>.")


def field_key(name):
    return "custom_" + re.sub(r"[^a-z0-9]+", "_", str(name).lower()).strip("_")


def md(text):
    """A terv cellájának markdownja a Testmo HTML-mezőjébe: `kód` → <code>, **félkövér** → <strong>
    (különben a backtick nyersen, és ha a cella kódon túl szöveget is tartalmaz, elcsúszva látszik)."""
    t = html.escape(str(text or ""))
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)


def call_html(call):
    call = str(call or "").strip()
    if not call or call in ("—", "-"):
        return ""
    return f"<p>{md(call)}</p>" if "`" in call else f"<p><code>{html.escape(call)}</code></p>"


def case_body(scn, label, s, template):
    fields = template.get("fields") or []
    steps_field = next((f for f in fields if f.get("type") == 10), None)
    text_fields = [f for f in fields if f.get("type") in (2, 3) or str(f.get("name")).lower() == "description"]
    desc_field = next((f for f in text_fields if str(f.get("name")).lower() == "description"),
                      text_fields[0] if text_fields else None)
    esc = html.escape
    parts = []
    for title, key in (("What is tested", "what"), ("Prerequisite", "prerequisite"), ("Cleanup", "cleanup")):
        if scn.get(key):
            parts.append(f"<p><strong>{title}:</strong> {md(scn[key])}</p>")
    if scn.get("dods"):
        parts.append(f"<p><strong>DoD:</strong> {esc(', '.join(scn['dods']))}</p>")
    if scn.get("scope"):
        parts.append(f"<p><strong>Scope:</strong> {esc(scn['scope'])}</p>")
    ts = scn["id"].upper()
    body = {"name": f"{ts} — {scn.get('name') or ''}".strip(" —")[:250],
            "tags": uniq(["alespec", tag(label), ts.lower()] + [tag(t) for t in as_list(s.get("extra_tags"))])}
    if desc_field:
        body[field_key(desc_field["name"])] = "".join(parts)
    if steps_field:
        steps = []
        for st in scn.get("steps") or []:
            text = f"<p>{md(st.get('step'))}</p>" + call_html(st.get("call"))
            steps.append({"text1": text, "text3": f"<p>{md(st.get('expected'))}</p>"})
        body[field_key(steps_field["name"])] = steps
    return body


def mode_cases(ctx, s, warnings, lines):
    if ctx.point.get("stopped"):
        ctx.finish(ap.SKIPPED, "the test plan is not approved (stop path) — no case sync")
    scenarios = [x for x in (ctx.cycle.get("scenarios") or []) if x.get("id")]
    if not scenarios:
        ctx.finish(ap.SKIPPED, "the cycle has no plan.md with TS-NN scenarios — nothing to sync")
    api = Testmo(ctx, s, token_of(ctx, s))
    template = template_of(api, s)
    label = cycle_label(ctx.cycle)
    folder = api.cycle_folder(s, ctx.cycle, create=True)
    existing = {}
    for c in api.cases_in(folder):
        ts = next((t.upper() for t in c["tag_names"] if TS_RE.fullmatch(t or "")), None)
        if not ts:
            m = TS_RE.match(str(c.get("name") or ""))
            ts = m.group(0).upper() if m else None
        if ts and ts not in existing:
            existing[ts] = c
    created, updated, retired, revived = [], [], [], []
    new = []
    for scn in scenarios:
        ts = scn["id"].upper()
        body = case_body(scn, label, s, template)
        case = existing.get(ts)
        if case is None:
            new.append(dict(body, folder_id=folder, template_id=template["id"]))
            continue
        if RETIRED in case["tag_names"]:
            revived.append(ts)
        extra = [t for t in case["tag_names"] if t and t != RETIRED and t not in body["tags"]]
        body["tags"] = body["tags"] + extra
        api.call("PATCH", f"projects/{api.project}/cases", dict(body, ids=[case["id"]]))
        updated.append(ts)
    for i in range(0, len(new), CASES_PER_BATCH):
        api.call("POST", f"projects/{api.project}/cases", {"cases": new[i:i + CASES_PER_BATCH]})
    created = [b["name"].split(" ")[0] for b in new]
    live = {x["id"].upper() for x in scenarios}
    for ts, case in sorted(existing.items()):
        if ts in live or RETIRED in case["tag_names"]:
            continue
        api.call("PATCH", f"projects/{api.project}/cases",
                 {"ids": [case["id"]], "tags": [t for t in case["tag_names"] if t] + [RETIRED]})
        retired.append(ts)
    root = str(s.get("folder_root") or "").strip()
    where = (root + " / " if root else "") + (Path(ctx.cycle.get("dir") or "").name or label)
    lines += [f"Folder: `{where}` (id {folder}) in project {api.project}, template `{template.get('name')}`", ""]
    for title, ids in (("Created", created), ("Updated", updated), ("Tagged `alespec-retired` (no longer in "
                                                                     "the plan)", retired),
                       ("`alespec-retired` removed (back in the plan)", revived)):
        lines.append(f"- {title}: {', '.join(ids) if ids else 'none'}")
    lines.append("")
    inv = sync_inventory(ctx, s, api, template, warnings, lines)
    write_report(ctx, lines, warnings)
    note = f", {len(retired)} retired" if retired else ""
    inv_note = f"; test inventory `{inv[3]}`: {len(inv[0])} created, {len(inv[1])} updated" if inv else ""
    ctx.finish(ap.PASS, f"{len(scenarios)} TS-NN scenario(s) synced to Testmo folder `{where}`: {len(created)} "
                        f"created, {len(updated)} updated{note}{inv_note}", reports=[REPORT_NAME])


# ── the test inventory: TI-NNN items -> one project-level folder ──────────────

def inventory_cases(api, folder, warnings):
    """{TI-NNN: case} of the inventory folder, by the `ti-nnn` tag (else the name); a second case of the
    same TI-NNN (made by hand) is a warning, the first one is kept."""
    out = {}
    for c in api.cases_in(folder):
        ti = next((t.upper() for t in c["tag_names"] if TI_RE.fullmatch(t or "")), None)
        if not ti:
            m = TI_RE.match(str(c.get("name") or ""))
            ti = m.group(0).upper() if m else None
        if not ti:
            continue
        if ti in out:
            warnings.append(f"{ti} has more than one case in the test inventory folder (ids {out[ti]['id']}, "
                            f"{c.get('id')}): the plugin updates the first; delete the other in Testmo")
            continue
        out[ti] = c
    return out


def inventory_body(item, s, template):
    """The Testmo case of one `TI-NNN` item: the steps (the expected result on the last one), the
    description with the goal, the environment, the run command, the recipe, the last run and the source
    cycle; tags `alespec`, `alespec-inventory`, `ti-nnn`, the category and the source cycle."""
    fields = template.get("fields") or []
    steps_field = next((f for f in fields if f.get("type") == 10), None)
    text_fields = [f for f in fields if f.get("type") in (2, 3) or str(f.get("name")).lower() == "description"]
    desc_field = next((f for f in text_fields if str(f.get("name")).lower() == "description"),
                      text_fields[0] if text_fields else None)
    parts = []
    for title, key in (("Goal", "goal"), ("Category", "category"), ("Environment", "environment"),
                       ("Run command", "run_command"), ("Expected result", "expected"), ("Recipe", "recipe"),
                       ("Last run", "last_run"), ("Source cycle", "source_cycle")):
        if item.get(key):
            parts.append(f"<p><strong>{title}:</strong> {md(item[key])}</p>")
    ti = item["id"].upper()
    tags = ["alespec", INVENTORY_TAG, ti.lower()] + [tag(item[k]) for k in ("category", "source_cycle")
                                                     if item.get(k)] \
        + [tag(t) for t in as_list(s.get("extra_tags"))]
    body = {"name": f"{ti} — {item.get('title') or ''}".strip(" —")[:250], "tags": uniq(tags)}
    if desc_field:
        body[field_key(desc_field["name"])] = "".join(parts)
    if steps_field:
        steps = [{"text1": f"<p>{md(x)}</p>", "text3": ""} for x in item.get("steps") or []]
        if steps and item.get("expected"):
            steps[-1]["text3"] = f"<p>{md(item['expected'])}</p>"
        body[field_key(steps_field["name"])] = steps
    return body


def sync_inventory(ctx, s, api, template, warnings, lines):
    """The `TI-NNN` items into the inventory folder: new -> created, existing -> updated (one case per
    TI-NNN, never a second), `retired` in the inventory -> tagged `alespec-retired`. None without an
    inventory; else (created, updated, retired)."""
    items = [i for i in ctx.cycle.get("inventory") or [] if i.get("id")]
    if not items:
        return None
    folder = api.inventory_folder(s, create=True)
    existing = inventory_cases(api, folder, warnings)
    new, updated, retired = [], [], []
    for it in items:
        ti = it["id"].upper()
        body = inventory_body(it, s, template)
        if it.get("retired"):
            body["tags"] = uniq(body["tags"] + [RETIRED])
        case = existing.get(ti)
        if case is None:
            new.append(dict(body, folder_id=folder, template_id=template["id"]))
        else:
            extra = [t for t in case["tag_names"] if t and t != RETIRED and t not in body["tags"]]
            body["tags"] = body["tags"] + extra
            api.call("PATCH", f"projects/{api.project}/cases", dict(body, ids=[case["id"]]))
            updated.append(ti)
        if it.get("retired"):
            retired.append(ti)
    for i in range(0, len(new), CASES_PER_BATCH):
        api.call("POST", f"projects/{api.project}/cases", {"cases": new[i:i + CASES_PER_BATCH]})
    created = [b["name"].split(" ")[0] for b in new]
    name = str(s.get("inventory_folder") or "Test-inventory").strip() or "Test-inventory"
    root = str(s.get("folder_root") or "").strip()
    where = (root + " / " if root else "") + name
    lines += [f"Test inventory folder: `{where}` (id {folder}) — {len(items)} TI-NNN item(s)", "",
              f"- Created: {', '.join(created) if created else 'none'}",
              f"- Updated: {', '.join(updated) if updated else 'none'}",
              f"- Retired in the inventory (`alespec-retired`): {', '.join(retired) if retired else 'none'}", ""]
    return created, updated, retired, where


def mode_inventory(ctx, s, warnings, lines):
    """`cases` at `after_doc_sync`: only the test inventory (the doc-sync has just updated it)."""
    if not [i for i in ctx.cycle.get("inventory") or [] if i.get("id")]:
        ctx.finish(ap.SKIPPED, "no docs-generated/test-description.md with TI-NNN items — nothing to sync")
    api = Testmo(ctx, s, token_of(ctx, s))
    template = template_of(api, s)
    created, updated, retired, where = sync_inventory(ctx, s, api, template, warnings, lines)
    write_report(ctx, lines, warnings)
    note = f", {len(retired)} retired" if retired else ""
    ctx.finish(ap.PASS, f"{len(created) + len(updated)} TI-NNN inventory item(s) synced to Testmo folder `{where}`: "
                        f"{len(created)} created, {len(updated)} updated{note}", reports=[REPORT_NAME])


MANUAL_POINT = "after_manual_test_plan"
MANUAL_FOLDER = "manual"
MANUAL_TAG = "alespec-manual"
TG_RE = re.compile(r"\bTG-\d+\b", re.IGNORECASE)


def manual_body(grp, label, s, template, manual):
    """The Testmo case of one `TG-NN` group: the steps of the manual test plan (step, call, expected),
    the description with what it tests, the prerequisite, the environment, the `.http` blocks and the
    cleanup; tags `alespec`, `alespec-manual`, the cycle, `tg-nn`, `dod-nn` and `from-ts-nn` (never a
    bare `ts-nn`: that tag marks the automated case of the scenario)."""
    fields = template.get("fields") or []
    steps_field = next((f for f in fields if f.get("type") == 10), None)
    text_fields = [f for f in fields if f.get("type") in (2, 3) or str(f.get("name")).lower() == "description"]
    desc_field = next((f for f in text_fields if str(f.get("name")).lower() == "description"),
                      text_fields[0] if text_fields else None)
    esc = html.escape
    parts = []
    if manual.get("status"):
        parts.append(f"<p><strong>Manual test plan:</strong> {esc(manual['status'])}</p>")
    for title, key in (("What is tested", "what"), ("Prerequisite", "prerequisite")):
        if grp.get(key):
            parts.append(f"<p><strong>{title}:</strong> {md(grp[key])}</p>")
    env = [e for e in manual.get("environment") or [] if e.get("startup")]
    if env:
        parts.append("<p><strong>Environment:</strong></p><ul>" + "".join(
            f"<li>{md(e['component'])}: {call_html(e['startup'])[3:-4]}</li>" for e in env) + "</ul>")
    for block in grp.get("http") or []:
        parts.append(f"<pre><code>{esc(block)}</code></pre>")
    if grp.get("cleanup"):
        parts.append(f"<p><strong>Cleanup:</strong> {md(grp['cleanup'])}</p>")
    refs = list(grp.get("dods") or []) + list(grp.get("ts") or []) + list(grp.get("ti") or [])
    if refs:
        parts.append(f"<p><strong>Covers:</strong> {esc(', '.join(refs))}</p>")
    tg = grp["id"].upper()
    tags = ["alespec", MANUAL_TAG, tag(label), tg.lower()] + [tag(d) for d in grp.get("dods") or []] \
        + ["from-" + tag(t) for t in grp.get("ts") or []] + [tag(t) for t in as_list(s.get("extra_tags"))]
    body = {"name": f"{tg} — {grp.get('name') or ''}".strip(" —")[:250], "tags": uniq(tags)}
    if desc_field:
        body[field_key(desc_field["name"])] = "".join(parts)
    if steps_field:
        steps = []
        for st in grp.get("steps") or []:
            text = f"<p>{md(st.get('step'))}</p>" + call_html(st.get("call"))
            steps.append({"text1": text, "text3": f"<p>{md(st.get('expected'))}</p>"})
        body[field_key(steps_field["name"])] = steps
    return body


def mode_manual(ctx, s, warnings, lines):
    """`cases` at `after_manual_test_plan`: the `TG-NN` groups of `manual-test-plan.md` as manual test
    cases in the `manual` subfolder of the cycle folder — new -> created, existing -> updated, gone ->
    tagged `alespec-retired`; nothing is deleted."""
    manual = ctx.cycle.get("manual") or {}
    groups = [g for g in manual.get("groups") or [] if g.get("id")]
    if not groups:
        ctx.finish(ap.SKIPPED, "the cycle has no manual-test-plan.md with TG-NN groups — nothing to sync")
    api = Testmo(ctx, s, token_of(ctx, s))
    template = template_of(api, s)
    label = cycle_label(ctx.cycle)
    parent = api.cycle_folder(s, ctx.cycle, create=True)
    folder = api.folder(MANUAL_FOLDER, parent, api.folders(), True)
    existing = {}
    for c in api.cases_in(folder):
        tg = next((t.upper() for t in c["tag_names"] if TG_RE.fullmatch(t or "")), None)
        if not tg:
            m = TG_RE.match(str(c.get("name") or ""))
            tg = m.group(0).upper() if m else None
        if tg and tg not in existing:
            existing[tg] = c
    new, updated, retired, revived = [], [], [], []
    for grp in groups:
        tg = grp["id"].upper()
        body = manual_body(grp, label, s, template, manual)
        case = existing.get(tg)
        if case is None:
            new.append(dict(body, folder_id=folder, template_id=template["id"]))
            continue
        if RETIRED in case["tag_names"]:
            revived.append(tg)
        extra = [t for t in case["tag_names"] if t and t != RETIRED and t not in body["tags"]]
        body["tags"] = body["tags"] + extra
        api.call("PATCH", f"projects/{api.project}/cases", dict(body, ids=[case["id"]]))
        updated.append(tg)
    for i in range(0, len(new), CASES_PER_BATCH):
        api.call("POST", f"projects/{api.project}/cases", {"cases": new[i:i + CASES_PER_BATCH]})
    created = [b["name"].split(" ")[0] for b in new]
    live = {g["id"].upper() for g in groups}
    for tg, case in sorted(existing.items()):
        if tg in live or RETIRED in case["tag_names"]:
            continue
        api.call("PATCH", f"projects/{api.project}/cases",
                 {"ids": [case["id"]], "tags": [t for t in case["tag_names"] if t] + [RETIRED]})
        retired.append(tg)
    root = str(s.get("folder_root") or "").strip()
    where = (root + " / " if root else "") + (Path(ctx.cycle.get("dir") or "").name or label) + " / " \
        + MANUAL_FOLDER
    lines += [f"Folder: `{where}` (id {folder}) in project {api.project}, template `{template.get('name')}`",
              f"Manual test plan: {manual.get('status') or '—'}", ""]
    for title, ids in (("Created", created), ("Updated", updated), ("Tagged `alespec-retired` (no longer in "
                                                                     "the manual test plan)", retired),
                       ("`alespec-retired` removed (back in the manual test plan)", revived)):
        lines.append(f"- {title}: {', '.join(ids) if ids else 'none'}")
    lines.append("")
    write_report(ctx, lines, warnings)
    note = f", {len(retired)} retired" if retired else ""
    ctx.finish(ap.PASS, f"{len(groups)} TG-NN manual test group(s) synced to Testmo folder `{where}`: "
                        f"{len(created)} created, {len(updated)} updated{note}", reports=[REPORT_NAME])

# ── report, check, main ───────────────────────────────────────────────────────

def write_report(ctx, lines, warnings):
    out = [f"# Testmo report ({ctx.instance or 'testmo'})", ""] + list(lines)
    if warnings:
        out += ["## Warnings", ""] + [f"- {w}" for w in warnings] + [""]
    ctx.out(REPORT_NAME).write_text("\n".join(out), encoding="utf-8")


def check(ctx, s):
    token = token_of(ctx, s)
    api = Testmo(ctx, s, token)
    try:
        project = api.project_info()
        notes = [f"project `{project.get('name') or api.project}` reachable"]
        if s["mode"] == "cases":
            notes.append(f"template `{template_of(api, s).get('name')}` found")
    except Upload as e:
        raise Fatal(str(e), f"Check `instance`, `project_id` and the token ({s['token_env']}), then run the "
                            "check again.")
    if s["mode"] == "results" and str(s.get("uploader") or "rest").strip() == "cli":
        name, _ = find_runtime(s.get("runtime"))
        if not name:
            no_runtime(ctx, s)
        notes.append(f"CLI runtime: {name}")
    ctx.finish(ap.PASS, f"settings fine; {'; '.join(notes)}")


def main():
    ctx = ap.context()
    s = ctx.settings()
    if ctx.action == "teardown":
        ctx.finish(ap.PASS, "nothing to tear down")
    if as_bool(s.get("skip_in_ci")) and ap.in_ci():
        ctx.finish(ap.SKIPPED, "skip_in_ci is set and this is a CI run")
    if as_bool(s.get("only_in_ci")) and not ap.in_ci():
        ctx.finish(ap.SKIPPED, "only_in_ci is set and this is not a CI run")
    problem = settings_problem(ctx, s)
    if problem:
        ctx.finish(ap.FAIL_FATAL, problem[0], instructions=problem[1])
    s["mode"] = str(s["mode"]).strip()
    warnings, lines = [], []
    try:
        if ctx.action == "check":
            check(ctx, s)
        if s["mode"] == "results":
            mode_results(ctx, s, warnings, lines)
        if (ctx.point or {}).get("name") == MANUAL_POINT:
            mode_manual(ctx, s, warnings, lines)
        if (ctx.point or {}).get("name") == DOC_SYNC_POINT:
            mode_inventory(ctx, s, warnings, lines)
        mode_cases(ctx, s, warnings, lines)
    except Fatal as e:
        ctx.finish(ap.FAIL_FATAL, str(e), instructions=e.instructions)
    except Upload as e:
        warnings.insert(0, str(e))
        lines.insert(0, "**The upload did not finish.**\n")
        write_report(ctx, lines, warnings)
        reports = [REPORT_NAME] + ([LOG_NAME] if ctx.out(LOG_NAME).is_file() else [])
        if as_bool(s.get("fail_on_upload_error")):
            ctx.finish(ap.FAIL_FATAL, f"Testmo upload failed: {e}", reports=reports,
                       instructions=("Check the Testmo instance, the project and the token "
                                     f"({s.get('token_env')}); then run the anchor again. To let the phase "
                                     f"continue on such errors, set `fail_on_upload_error` to false with "
                                     f"{setup_hint(ctx)}."))
        ctx.finish(ap.PASS, f"Testmo upload failed, the phase continues (warning): {e}", reports=reports)


if __name__ == "__main__":
    try:
        main()
    except ap.PluginInputError as e:
        print(f"testmo: {e}", file=sys.stderr)
        sys.exit(2)
