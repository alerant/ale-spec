#!/usr/bin/env python3
"""semgrep — a code-level security scan with Semgrep, in a container.

Settings (`plugin_settings`, defaults in plugin.json):
  runtime    "auto" (podman, then docker) | "podman" | "docker"
  image      the Semgrep image (default docker.io/semgrep/semgrep)
  config     the ruleset(s): a string or a list (default p/owasp-top-ten)
  threshold  critical | high | medium | low | info — findings at or above it are items (default high)
  exclude    paths / globs passed to `--exclude` (list)
  command    optional: a shell command that replaces the container scan (a local semgrep, a
             wrapper script); it runs in the project root and must write SARIF to the path in
             the AS_SEMGREP_SARIF environment variable (AS_SEMGREP_CONFIG holds the rulesets)

Answer: PASS (nothing at or above the threshold; the rest in the report) · FAIL_FIXABLE (one item
per finding at or above the threshold, with a stable id) · FAIL_FATAL (no container runtime, the
scan did not produce a readable SARIF, invalid settings).

Stable id: `semgrep:<rule>:<path>:<fingerprint>` when the SARIF result carries a usable
`partialFingerprints` / `fingerprints` value (it does not depend on the line), otherwise
`semgrep:<rule>:<path>:<line>`.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import alespec_plugin as ap

SEVERITIES = ("info", "low", "medium", "high", "critical")
SARIF_NAME = "semgrep.sarif"
REPORT_NAME = "semgrep-report.md"
LOG_NAME = "semgrep-output.log"
RUNTIMES = ("podman", "docker")


def as_list(value):
    if value is None or value == "":
        return []
    if isinstance(value, (list, tuple)):
        return [str(v) for v in value if str(v).strip()]
    return [str(value)]


def find_runtime(choice):
    """(name, path) of the container runtime, or (None, None)."""
    choice = (choice or "auto").strip().lower()
    names = RUNTIMES if choice in ("", "auto") else (choice,)
    for name in names:
        path = shutil.which(name)
        if path:
            return name, path
    return None, None


def severity(result, rules):
    """critical / high / medium / low / info — `security-severity` first, then `level`."""
    props = result.get("properties") or {}
    rule = rules.get(result.get("ruleId"), {})
    score = props.get("security-severity") or (rule.get("properties") or {}).get("security-severity")
    try:
        score = float(score) if score is not None else None
    except (TypeError, ValueError):
        score = None
    if score is not None:
        return ("critical" if score >= 9 else "high" if score >= 7 else
                "medium" if score >= 4 else "low" if score > 0 else "info")
    level = (result.get("level") or (rule.get("defaultConfiguration") or {}).get("level")
             or "warning").lower()
    return {"error": "high", "warning": "medium", "note": "low", "none": "info"}.get(level, "medium")


def fingerprint(result):
    """A line-independent fingerprint from the SARIF result, or None."""
    for field in ("partialFingerprints", "fingerprints"):
        fps = result.get(field) or {}
        if not isinstance(fps, dict):
            continue
        for key in sorted(fps):
            value = str(fps[key] or "").strip()
            # Semgrep without a login writes a placeholder ("requires login") — not an id
            if value and " " not in value and "login" not in value.lower():
                return hashlib.sha1(value.encode("utf-8")).hexdigest()[:12]
    return None


def findings(path):
    """[{rule, path, line, severity, message, id}] from a SARIF file; None if unreadable."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("runs"), list):
        return None
    out, seen = [], {}
    for run in data["runs"]:
        driver = ((run or {}).get("tool") or {}).get("driver") or {}
        rules = {r.get("id"): r for r in (driver.get("rules") or []) if isinstance(r, dict)}
        for res in (run or {}).get("results") or []:
            loc = ((res.get("locations") or [{}])[0].get("physicalLocation") or {})
            uri = (loc.get("artifactLocation") or {}).get("uri") or "?"
            if uri.startswith("file://"):
                uri = uri[len("file://"):]
            if uri.startswith("/src/"):
                uri = uri[len("/src/"):]
            line = (loc.get("region") or {}).get("startLine") or "?"
            rule = res.get("ruleId") or "?"
            text = ((res.get("message") or {}).get("text") or "").strip().splitlines()
            fp = fingerprint(res)
            fid = f"semgrep:{rule}:{uri}:{fp}" if fp else f"semgrep:{rule}:{uri}:{line}"
            seen[fid] = seen.get(fid, 0) + 1
            if seen[fid] > 1:
                fid += f"#{seen[fid]}"
            out.append({"rule": rule, "path": uri, "line": line, "severity": severity(res, rules),
                        "message": (text[0] if text else "")[:200], "id": fid})
    return out


def write_report(ctx, found, threshold, limit):
    above = [f for f in found if SEVERITIES.index(f["severity"]) >= limit]
    below = [f for f in found if SEVERITIES.index(f["severity"]) < limit]
    lines = ["# Semgrep report", "",
             f"Threshold: `{threshold}` - {len(above)} finding(s) at or above it, "
             f"{len(below)} below it.", "", f"SARIF: `{SARIF_NAME}`", ""]
    for title, rows in (("At or above the threshold", above), ("Below the threshold (not items)", below)):
        lines += [f"## {title}", ""]
        if not rows:
            lines += ["None.", ""]
            continue
        lines += ["| severity | rule | location | message |", "|---|---|---|---|"]
        for f in rows:
            msg = f["message"].replace("|", "\\|")
            lines.append(f"| {f['severity']} | `{f['rule']}` | `{f['path']}:{f['line']}` | {msg} |")
        lines.append("")
    ctx.out(REPORT_NAME).write_text("\n".join(lines), encoding="utf-8")
    return above, below


def setup_hint(ctx):
    return f"./alespec plugin update {ctx.instance}" if ctx.instance else "./alespec plugin setup semgrep"


def no_runtime(ctx, s):
    ctx.finish(ap.FAIL_FATAL, "no container runtime found (podman or docker) for the Semgrep scan",
               instructions=("Install podman or docker and make sure it is on PATH (runtime setting: "
                             f"{s.get('runtime') or 'auto'}), or set `command` to a local semgrep call with "
                             f"{setup_hint(ctx)}. Then run the check again."))


def tail(text, n=20):
    return "\n".join((text or "").strip().splitlines()[-n:])


def main():
    ctx = ap.context()
    s = ctx.settings()
    threshold = str(s.get("threshold") or "high").strip().lower()
    if threshold not in SEVERITIES:
        ctx.finish(ap.FAIL_FATAL, f"invalid threshold `{threshold}`",
                   instructions=f"Set threshold to one of {', '.join(SEVERITIES)} with {setup_hint(ctx)}.")
    limit = SEVERITIES.index(threshold)
    configs = as_list(s.get("config")) or ["p/owasp-top-ten"]
    custom = str(s.get("command") or "").strip()

    if ctx.action == "teardown":
        ctx.finish(ap.PASS, "nothing to tear down")
    if ctx.action == "check":
        if custom:
            ctx.finish(ap.PASS, "a custom scan command is set")
        name, _ = find_runtime(s.get("runtime"))
        if not name:
            no_runtime(ctx, s)
        ctx.finish(ap.PASS, f"container runtime found: {name} (image {s.get('image')})")

    sarif = ctx.out(SARIF_NAME)
    if sarif.exists():
        sarif.unlink()
    if custom:
        env = dict(os.environ, AS_SEMGREP_SARIF=str(sarif.resolve()), AS_SEMGREP_CONFIG=" ".join(configs))
        cmd, shell = custom, True
    else:
        name, path = find_runtime(s.get("runtime"))
        if not name:
            no_runtime(ctx, s)
        root = ctx.project_root.resolve()
        out_rel = Path(ctx.out_dir_rel).as_posix().strip("/")
        cmd = [path, "run", "--rm", "-v", f"{root.as_posix()}:/src:z", "-w", "/src",
               "-e", "SEMGREP_SEND_METRICS=off"]
        if name == "docker" and hasattr(os, "getuid"):
            cmd += ["-u", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp"]
        cmd += [str(s.get("image") or "docker.io/semgrep/semgrep"), "semgrep", "scan"]
        for c in configs:
            cmd += ["--config", c]
        for e in as_list(s.get("exclude")):
            cmd += ["--exclude", e]
        cmd += ["--sarif", "--output", f"/src/{out_rel}/{SARIF_NAME}", "--metrics=off",
                "--disable-version-check", "."]
        env, shell = dict(os.environ), False
    try:
        proc = subprocess.run(cmd, shell=shell, cwd=str(ctx.project_root), env=env, capture_output=True,
                              text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
        output, code = (proc.stdout or "") + (proc.stderr or ""), proc.returncode
    except OSError as e:
        output, code = str(e), -1
    ctx.out(LOG_NAME).write_text(output, encoding="utf-8")
    found = findings(sarif) if sarif.is_file() else None
    if found is None:
        ctx.finish(ap.FAIL_FATAL, f"the Semgrep scan produced no readable SARIF (exit code {code})",
                   reports=[LOG_NAME],
                   instructions=(f"See {LOG_NAME} in this folder for the scanner output:\n{tail(output, 10)}\n"
                                 f"Check the image, the ruleset ({', '.join(configs)}) and the network, "
                                 f"or adjust the settings with {setup_hint(ctx)}."))
    above, below = write_report(ctx, found, threshold, limit)
    reports = [REPORT_NAME, SARIF_NAME]
    if not above:
        ctx.finish(ap.PASS, f"no finding at or above `{threshold}` ({len(below)} below it, see the report)",
                   reports=reports)
    items = [{"id": f["id"],
              "text": f"{f['rule']} ({f['severity']}) at {f['path']}:{f['line']}: {f['message']}".rstrip(": ")}
             for f in above]
    ctx.finish(ap.FAIL_FIXABLE, f"{len(above)} Semgrep finding(s) at or above `{threshold}`",
               items=items, reports=reports,
               instructions=("Fix the code at each location so the rule no longer matches. Do not add "
                             "nosemgrep comments, exclude paths or lower the threshold. The full list, "
                             f"with the findings below the threshold, is in {REPORT_NAME}."))


if __name__ == "__main__":
    try:
        main()
    except ap.PluginInputError as e:
        print(f"semgrep: {e}", file=sys.stderr)
        sys.exit(2)
