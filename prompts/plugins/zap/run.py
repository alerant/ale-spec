#!/usr/bin/env python3
"""zap — an OWASP ZAP baseline scan (passive: spidering and passive rules, no attack) in a
container, against a running instance — by default at the `after_deploy` anchor, after the deployment
of the merge-deploy-test phase.

Settings (`plugin_settings`, defaults in plugin.json):
  runtime         "auto" (podman, then docker) | "podman" | "docker"
  image           the ZAP image (default ghcr.io/zaproxy/zaproxy:stable)
  target_url      the address of the running instance (required; for example the dev URL of the
                  project's conventions.md)
  fail_risk       high | medium | low | informational | none — an alert at or above this risk is
                  FAIL-level even without a rules file (default high; `none` = only the rules file)
  rules_file      optional: the path of a ZAP baseline rules file in the project (`<rule id> TAB <IGNORE|WARN|FAIL>`
                  lines, `zap-baseline.py -c`); its FAIL rules are items, its IGNORE rules never
  spider_minutes  the spider's time limit in minutes (default 1)
  network         the container network (default host, so a localhost target is reachable; empty =
                  the runtime's default)
  command         optional: a shell command that replaces the container scan (a local ZAP, a wrapper
                  script); it runs in the project root and must write the ZAP JSON report to the path
                  in AS_ZAP_REPORT (AS_ZAP_TARGET holds the target)

Answer: PASS (no FAIL-level alert; the rest in the report) · FAIL_FIXABLE (one item per FAIL-level
alert) · FAIL_FATAL (no target_url, no container runtime, the scan did not produce a readable report).
At `after_deploy` every FAIL_* stops the phase: a human decides.

Stable id: `zap:<plugin id>` — the ZAP rule; the item lists the first affected URLs.
"""

import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

import alespec_plugin as ap

RISKS = ("informational", "low", "medium", "high")
RUNTIMES = ("podman", "docker")
JSON_NAME = "zap.json"
REPORT_NAME = "zap-report.md"
LOG_NAME = "zap-output.log"
LEVEL_RE = re.compile(r"^(FAIL|WARN)-(?:NEW|INPROG):.*\[(\d+)\]", re.MULTILINE)


def find_runtime(choice):
    """(name, path) of the container runtime, or (None, None)."""
    choice = (choice or "auto").strip().lower()
    names = RUNTIMES if choice in ("", "auto") else (choice,)
    for name in names:
        path = shutil.which(name)
        if path:
            return name, path
    return None, None


def setup_hint(ctx):
    return f"./alespec plugin update {ctx.instance}" if ctx.instance else "./alespec plugin setup zap"


def no_runtime(ctx, s):
    ctx.finish(ap.FAIL_FATAL, "no container runtime found (podman or docker) for the ZAP scan",
               instructions=("Install podman or docker and make sure it is on PATH (runtime setting: "
                             f"{s.get('runtime') or 'auto'}), or set `command` to a local ZAP call with "
                             f"{setup_hint(ctx)}. Then run the check again."))


def no_target(ctx):
    ctx.finish(ap.FAIL_FATAL, "the instance has no target address (`target_url`)",
               instructions=(f"Set `target_url` to the address of the running instance (for example the dev URL "
                             f"in conventions.md) with {setup_hint(ctx)}."))


def tail(text, n=20):
    return "\n".join((text or "").strip().splitlines()[-n:])


def rules(path):
    """{rule id: IGNORE|WARN|FAIL} from a ZAP baseline rules file."""
    out = {}
    try:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
    except OSError:
        return out
    for line in lines:
        parts = line.split("\t") if "\t" in line else line.split()
        if len(parts) >= 2 and parts[0].strip().isdigit():
            out[parts[0].strip()] = parts[1].strip().upper()
    return out


def alerts(path):
    """[{id, name, risk, riskcode, uris}] from a ZAP JSON report; None if unreadable."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    out = {}
    for site in data.get("site") or []:
        for a in (site or {}).get("alerts") or []:
            pid = str(a.get("pluginid") or "?")
            try:
                code = int(a.get("riskcode") or 0)
            except (TypeError, ValueError):
                code = 0
            e = out.setdefault(pid, {"id": pid, "name": str(a.get("alert") or a.get("name") or "?"),
                                     "risk": RISKS[max(0, min(code, 3))], "riskcode": code, "uris": []})
            for inst in a.get("instances") or []:
                uri = str((inst or {}).get("uri") or "")
                if uri and uri not in e["uris"]:
                    e["uris"].append(uri)
    return list(out.values())


def write_report(ctx, failing, rest, target, fail_risk):
    lines = ["# ZAP baseline report", "", f"Target: `{target}`. FAIL-level: the rules file's FAIL rules and the "
             f"alerts at or above `{fail_risk}`.", f"{len(failing)} FAIL-level alert(s), {len(rest)} other.", "",
             f"JSON: `{JSON_NAME}`", ""]
    for title, rows in (("FAIL-level alerts", failing), ("Other alerts (not items)", rest)):
        lines += [f"## {title}", ""]
        if not rows:
            lines += ["None.", ""]
            continue
        lines += ["| risk | rule | alert | URLs |", "|---|---|---|---|"]
        for a in rows:
            lines.append(f"| {a['risk']} | `{a['id']}` | {a['name'].replace('|', chr(92) + '|')} | "
                         f"{len(a['uris'])} ({', '.join(a['uris'][:3])}) |")
        lines.append("")
    ctx.out(REPORT_NAME).write_text("\n".join(lines), encoding="utf-8")


def main():
    ctx = ap.context()
    s = ctx.settings()
    target = str(s.get("target_url") or "").strip()
    fail_risk = str(s.get("fail_risk") or "high").strip().lower()
    if fail_risk not in RISKS + ("none",):
        ctx.finish(ap.FAIL_FATAL, f"invalid fail_risk `{fail_risk}`",
                   instructions=f"Set fail_risk to one of {', '.join(RISKS + ('none',))} with {setup_hint(ctx)}.")
    custom = str(s.get("command") or "").strip()

    if ctx.action == "teardown":
        ctx.finish(ap.PASS, "nothing to tear down")
    if not target:
        no_target(ctx)
    if ctx.action == "check":
        if custom:
            ctx.finish(ap.PASS, f"a custom scan command is set; target {target}")
        name, _ = find_runtime(s.get("runtime"))
        if not name:
            no_runtime(ctx, s)
        ctx.finish(ap.PASS, f"container runtime found: {name} (image {s.get('image')}); target {target}")

    rules_rel = str(s.get("rules_file") or "").strip()
    table = rules(ctx.project_root / rules_rel) if rules_rel else {}
    wrk = Path(tempfile.mkdtemp(prefix="alespec-zap-"))
    try:
        # ZAP runs as its own user in the container: the work folder must be writable for it
        wrk.chmod(wrk.stat().st_mode | stat.S_IWOTH | stat.S_IXOTH | stat.S_IROTH)
        raw = wrk / JSON_NAME
        if custom:
            env = dict(os.environ, AS_ZAP_REPORT=str(raw), AS_ZAP_TARGET=target)
            cmd, shell = custom, True
        else:
            name, path = find_runtime(s.get("runtime"))
            if not name:
                no_runtime(ctx, s)
            cmd = [path, "run", "--rm", "-v", f"{wrk.as_posix()}:/zap/wrk:z", "-w", "/zap/wrk"]
            network = str(s.get("network") or "").strip()
            if network:
                cmd += ["--network", network]
            if rules_rel:
                shutil.copyfile(ctx.project_root / rules_rel, wrk / "rules.tsv")
            cmd += [str(s.get("image") or "ghcr.io/zaproxy/zaproxy:stable"), "zap-baseline.py", "-t", target,
                    "-m", str(int(s.get("spider_minutes") or 1)), "-J", JSON_NAME, "-I"]
            if rules_rel:
                cmd += ["-c", "rules.tsv"]
            env, shell = dict(os.environ), False
        try:
            proc = subprocess.run(cmd, shell=shell, cwd=str(ctx.project_root), env=env, capture_output=True,
                                  text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
            output, code = (proc.stdout or "") + (proc.stderr or ""), proc.returncode
        except OSError as e:
            output, code = str(e), -1
        found = alerts(raw) if raw.is_file() else None
        if found is not None:
            shutil.copyfile(raw, ctx.out(JSON_NAME))
    finally:
        shutil.rmtree(wrk, ignore_errors=True)
    ctx.out(LOG_NAME).write_text(output, encoding="utf-8")
    if found is None:
        ctx.finish(ap.FAIL_FATAL, f"the ZAP scan produced no readable report (exit code {code})", reports=[LOG_NAME],
                   instructions=(f"See {LOG_NAME} in this folder for the scanner output:\n{tail(output, 10)}\n"
                                 f"Check that {target} is reachable from the container (network setting: "
                                 f"{s.get('network') or 'default'}), the image and the container runtime, or adjust "
                                 f"the settings with {setup_hint(ctx)}."))
    levels = {pid: lvl for lvl, pid in LEVEL_RE.findall(output)}
    limit = RISKS.index(fail_risk) if fail_risk != "none" else None

    def is_fail(a):
        rule = table.get(a["id"])
        if rule == "IGNORE":
            return False
        if rule == "FAIL" or levels.get(a["id"]) == "FAIL":
            return True
        return limit is not None and a["riskcode"] >= limit

    failing = [a for a in found if is_fail(a)]
    rest = [a for a in found if a not in failing]
    write_report(ctx, failing, rest, target, fail_risk)
    reports = [REPORT_NAME, JSON_NAME]
    if not failing:
        ctx.finish(ap.PASS, f"no FAIL-level alert on {target} ({len(rest)} other, see the report)", reports=reports)
    items = [{"id": f"zap:{a['id']}",
              "text": f"{a['name']} ({a['risk']}) on {len(a['uris'])} URL(s): {', '.join(a['uris'][:5])}"}
             for a in failing]
    ctx.finish(ap.FAIL_FIXABLE, f"{len(failing)} FAIL-level ZAP alert(s) on {target}", items=items, reports=reports,
               instructions=("Each item is a security weakness of the running application (a missing header, an "
                             "unsafe cookie, an information leak). Fix it in the code or the deployment "
                             "configuration, then deploy again. Do not add IGNORE rules or raise fail_risk to "
                             f"silence an item. The full list is in {REPORT_NAME}."))


if __name__ == "__main__":
    try:
        main()
    except ap.PluginInputError as e:
        print(f"zap: {e}", file=sys.stderr)
        sys.exit(2)
