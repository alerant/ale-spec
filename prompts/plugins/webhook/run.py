#!/usr/bin/env python3
"""webhook — a message to a Slack or Microsoft Teams incoming webhook (ale-spec plugin, contract 1).

Meant for the 09 anchors (`after_merge_deploy_test`, `after_create_pr`, `after_merge`); the
instance chooses the anchor, the plugin has no default binding. A notifier never stops a
phase: an unreachable webhook or a non-2xx answer is `SKIPPED` with the reason.

plugin_settings
    format        slack | teams
    url_env       the NAME of the secret that holds the webhook URL (never the URL itself),
                  e.g. TEAM_SLACK_WEBHOOK_URL; the value comes from the environment,
                  `.alespec-secrets/` or `.alespec-env/`
    text          the message template; placeholders: {cycle} {cycle_dir} {point} {phase}
                  {branch} {outcome} {where} {run_url} {instance}; an unknown placeholder
                  stays as it is
    title         the title template (Teams card title, bold first line on Slack); same
                  placeholders; empty = no title
    skip_in_ci    true = never runs on a CI runner (CI=true / AS_CI_RUN=1)
    only_in_ci    true = runs only on a CI runner
    http_timeout  seconds for the HTTP call (default 15)

Payloads
    slack   {"text": "*<title>*\\n<text>"}
    teams   a Workflows-style message with one Adaptive Card (a TextBlock title and a
            TextBlock body) — what a Teams "post to a channel when a webhook request is
            received" workflow accepts
The payload that was sent is written to `<out_dir>/message.json` (listed in `reports`).

{outcome} — what happened, guessed from the cycle's files (kept small on purpose):
    1. the folder of the anchor: after_merge_deploy_test -> test-report/dev-test/;
       after_create_pr and after_merge -> test-report/pr-validate/ (the PR round), and
       test-report/validate/ when the PR round has no folder;
    2. the newest `failed-validation-NN.md` in that folder (or its round-NN/ subfolders) that
       is newer than the folder's report (`validation-report.md` / `dev-test-report.md`)
       -> "stopped - human decision needed (<path of the failure description>)";
    3. otherwise a report in the folder -> "passed"; no report -> "finished";
    4. at `after_merge` on a CI runner the words "PR round closed (CI, no merge)" are put in
       front (in CI `after_merge` is the close of the PR round, no merge happened).
{where} is "CI" or "local"; {run_url} comes from the CI environment (GitHub Actions,
GitLab CI, Azure Pipelines, Jenkins BUILD_URL), empty locally.

action: check — `format` valid, `url_env` named and that secret set -> PASS, else FAIL_FATAL
with instructions naming the variable. With `skip_in_ci` on a CI runner the check passes
(the instance never runs there); with `only_in_ci` off a CI runner a missing secret is
allowed (it lives in the CI secret store). The check never contacts the webhook.

E-mail is not this plugin: use a `command` instance (e.g. `msmtp`).
"""

import json
import os
import re
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

import alespec_plugin as ap

FORMATS = ("slack", "teams")
POINT_FOLDERS = {"after_merge_deploy_test": ("dev-test",),
                 "after_create_pr": ("pr-validate", "validate"),
                 "after_merge": ("pr-validate", "validate")}
REPORT_NAMES = ("validation-report.md", "dev-test-report.md")


class _Keep(dict):
    def __missing__(self, key):
        return "{" + key + "}"


def render(template, values):
    try:
        return str(template or "").format_map(_Keep(values))
    except (ValueError, IndexError):
        return str(template or "")


def current_branch(root):
    for var in ("AS_BRANCH", "GITHUB_HEAD_REF", "CI_MERGE_REQUEST_SOURCE_BRANCH_NAME",
                "SYSTEM_PULLREQUEST_SOURCEBRANCH", "CHANGE_BRANCH", "BRANCH_NAME"):
        if os.environ.get(var):
            return re.sub(r"^refs/heads/", "", os.environ[var])
    try:
        r = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=str(root),
                           capture_output=True, text=True, timeout=30)
        name = r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        name = ""
    if name and name != "HEAD":
        return name
    for var in ("GITHUB_REF_NAME", "CI_COMMIT_REF_NAME", "BUILD_SOURCEBRANCHNAME"):
        if os.environ.get(var):
            return os.environ[var]
    return ""


def run_url():
    e = os.environ
    if e.get("GITHUB_SERVER_URL") and e.get("GITHUB_REPOSITORY") and e.get("GITHUB_RUN_ID"):
        return f"{e['GITHUB_SERVER_URL']}/{e['GITHUB_REPOSITORY']}/actions/runs/{e['GITHUB_RUN_ID']}"
    if e.get("CI_JOB_URL"):
        return e["CI_JOB_URL"]
    if e.get("SYSTEM_COLLECTIONURI") and e.get("SYSTEM_TEAMPROJECT") and e.get("BUILD_BUILDID"):
        return f"{e['SYSTEM_COLLECTIONURI'].rstrip('/')}/{e['SYSTEM_TEAMPROJECT']}/_build/results?buildId={e['BUILD_BUILDID']}"
    return e.get("BUILD_URL", "")


def outcome(root, cycle_dir, point):
    """What happened, from the cycle's files (see the module docstring)."""
    words = ""
    if cycle_dir:
        report_root = Path(root) / cycle_dir / "test-report"
        for name in POINT_FOLDERS.get(point, ("validate",)):
            folder = report_root / name
            if not folder.is_dir():
                continue
            failures = sorted(list(folder.glob("failed-validation-*.md"))
                              + list(folder.glob("round-*/failed-validation-*.md")),
                              key=lambda p: p.stat().st_mtime)
            reports = [folder / n for n in REPORT_NAMES if (folder / n).is_file()]
            newest_report = max((p.stat().st_mtime for p in reports), default=None)
            if failures and (newest_report is None or failures[-1].stat().st_mtime >= newest_report):
                rel = failures[-1].relative_to(Path(root)).as_posix()
                words = f"stopped - human decision needed ({rel})"
            elif reports:
                words = "passed"
            break
    words = words or "finished"
    if point == "after_merge" and ap.in_ci():
        words = "PR round closed (CI, no merge); " + words
    return words


def values(ctx):
    point = ctx.point or {}
    cycle = ctx.cycle or {}
    cdir = cycle.get("dir") or ""
    return {"cycle": cycle.get("id") or (Path(cdir).name if cdir else "-"), "cycle_dir": cdir or "-",
            "point": point.get("name") or "-", "phase": point.get("phase") or "-",
            "branch": current_branch(ctx.project_root) or "-",
            "outcome": outcome(ctx.project_root, cdir, point.get("name")),
            "where": "CI" if ap.in_ci() else "local", "run_url": run_url(), "instance": ctx.instance}


def payload(fmt, title, text):
    if fmt == "teams":
        body = []
        if title:
            body.append({"type": "TextBlock", "text": title, "weight": "Bolder", "size": "Medium", "wrap": True})
        body.append({"type": "TextBlock", "text": text or "-", "wrap": True})
        return {"type": "message",
                "attachments": [{"contentType": "application/vnd.microsoft.card.adaptive", "contentUrl": None,
                                 "content": {"$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
                                             "type": "AdaptiveCard", "version": "1.4", "body": body}}]}
    return {"text": (f"*{title}*\n" if title else "") + (text or "-")}


def ci_gate(ctx, s):
    """(status, message) when the instance must not run here, else None."""
    if s.get("skip_in_ci") and s.get("only_in_ci"):
        return ap.FAIL_FATAL, "skip_in_ci and only_in_ci are both true"
    if s.get("skip_in_ci") and ap.in_ci():
        return ap.SKIPPED, "skip_in_ci: true and this is a CI run - nothing sent"
    if s.get("only_in_ci") and not ap.in_ci():
        return ap.SKIPPED, "only_in_ci: true and this is not a CI run - nothing sent"
    return None


def setup_hint(ctx):
    return f"Run ./alespec plugin update {ctx.instance} to fix the settings in .alespec-plugins/{ctx.instance}/config.json."


def check(ctx, s):
    fmt = str(s.get("format") or "").strip().lower()
    env = str(s.get("url_env") or "").strip()
    if fmt not in FORMATS:
        ctx.finish(ap.FAIL_FATAL, f"format must be one of {' | '.join(FORMATS)}, got {fmt or 'nothing'!r}",
                   instructions=setup_hint(ctx))
    if not env:
        ctx.finish(ap.FAIL_FATAL, "url_env is empty - the name of the webhook URL secret is missing",
                   instructions=setup_hint(ctx))
    gate = ci_gate(ctx, s)
    if gate and gate[0] == ap.FAIL_FATAL:
        ctx.finish(gate[0], gate[1], instructions=setup_hint(ctx))
    if gate and s.get("skip_in_ci"):
        ctx.finish(ap.PASS, "skip_in_ci: true - this instance does not run on CI, the secret is not needed here")
    if not ctx.has_secret(env):
        if s.get("only_in_ci") and not ap.in_ci():
            ctx.finish(ap.PASS, f"settings complete; {env} is not set locally (only_in_ci: it must be in the CI secret store)")
        ctx.finish(ap.FAIL_FATAL, f"secret {env} (the {fmt} webhook URL) is not set",
                   instructions=f"Put the line {env}=<webhook URL> into .alespec-secrets/local.env (create the file if missing) "
                                f"(on CI: add {env} to the CI secret store / environment).")
    ctx.finish(ap.PASS, f"{fmt} webhook configured ({env} is set)")


def main():
    ctx = ap.context()
    s = ctx.settings()
    if ctx.action == "check":
        check(ctx, s)
    if ctx.action == "teardown":
        ctx.finish(ap.SKIPPED, "webhook has nothing to tear down")
    fmt = str(s.get("format") or "").strip().lower()
    env = str(s.get("url_env") or "").strip()
    gate = ci_gate(ctx, s)
    if gate:
        ctx.finish(gate[0], gate[1], instructions=setup_hint(ctx) if gate[0] == ap.FAIL_FATAL else None)
    if fmt not in FORMATS or not env:
        ctx.finish(ap.FAIL_FATAL, "webhook settings incomplete (format / url_env)", instructions=setup_hint(ctx))
    url = ctx.secret(env)
    if not url:
        ctx.finish(ap.SKIPPED, f"secret {env} is not set - nothing sent",
                   instructions=f"Put {env}=<webhook URL> into .alespec-secrets/local.env (on CI: the secret store).")
    if not re.match(r"^https?://", url):
        ctx.finish(ap.SKIPPED, f"the value of {env} is not an http(s) URL - nothing sent")
    v = values(ctx)
    text, title = render(s.get("text"), v), render(s.get("title"), v)
    data = payload(fmt, title, text)
    (ctx.out_dir / "message.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    try:
        timeout = float(s.get("http_timeout") or 15)
    except (TypeError, ValueError):
        timeout = 15.0
    req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json", "User-Agent": "ale-spec-webhook"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            code = resp.status
    except urllib.error.HTTPError as e:
        ctx.finish(ap.SKIPPED, f"{fmt} webhook answered HTTP {e.code} - message not delivered", reports=["message.json"])
    except (urllib.error.URLError, OSError, ValueError) as e:
        reason = getattr(e, "reason", e)
        ctx.finish(ap.SKIPPED, f"{fmt} webhook unreachable ({reason}) - message not delivered", reports=["message.json"])
    if not 200 <= code < 300:
        ctx.finish(ap.SKIPPED, f"{fmt} webhook answered HTTP {code} - message not delivered", reports=["message.json"])
    ctx.finish(ap.PASS, f"{fmt} message sent: {text}"[:300], reports=["message.json"])


if __name__ == "__main__":
    main()
