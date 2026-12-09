#!/usr/bin/env python3
"""trivy-fs — a dependency vulnerability scan with Trivy (`trivy fs`, vulnerabilities only), in a
container. Trivy reads the lock files of the project (package-lock.json, poetry.lock, go.sum,
pom.xml, Cargo.lock …).

Settings (`plugin_settings`, defaults in plugin.json):
  runtime         "auto" (podman, then docker) | "podman" | "docker"
  image           the Trivy image (default docker.io/aquasec/trivy)
  threshold       critical | high | medium | low | unknown — vulnerabilities at or above it are
                  items (default high)
  ignore_unfixed  true (default): only vulnerabilities that have a fixed version are items (the rest
                  appear in the report)
  skip_dirs       paths passed to `--skip-dirs` (list)
  cache_volume    the named container volume of Trivy's vulnerability database (default
                  alespec-trivy-cache; empty = no cache, the database is downloaded on every run)
  command         optional: a shell command that replaces the container scan (a local trivy, a
                  wrapper script); it runs in the project root and must write the Trivy JSON report
                  to the path in AS_TRIVY_REPORT

Answer: PASS (no item; the rest in the report) · FAIL_FIXABLE (one item per vulnerability at or above
the threshold) · FAIL_FATAL (no container runtime, the scan did not produce a readable report,
invalid settings).

Stable id: `trivy:<vulnerability id>:<package>:<lock file>` — it does not depend on the installed
version, so the item keeps its id until the upgrade removes the vulnerability.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import alespec_plugin as ap

SEVERITIES = ("unknown", "low", "medium", "high", "critical")
RUNTIMES = ("podman", "docker")
JSON_NAME = "trivy.json"
REPORT_NAME = "trivy-report.md"
LOG_NAME = "trivy-output.log"


def flag(value):
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ("1", "true", "yes", "on")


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


def setup_hint(ctx):
    return f"./alespec plugin update {ctx.instance}" if ctx.instance else "./alespec plugin setup trivy-fs"


def no_runtime(ctx, s):
    ctx.finish(ap.FAIL_FATAL, "no container runtime found (podman or docker) for the Trivy scan",
               instructions=("Install podman or docker and make sure it is on PATH (runtime setting: "
                             f"{s.get('runtime') or 'auto'}), or set `command` to a local trivy call with "
                             f"{setup_hint(ctx)}. Then run the check again."))


def tail(text, n=20):
    return "\n".join((text or "").strip().splitlines()[-n:])


def vulnerabilities(path):
    """[{id, pkg, installed, fixed, severity, title, target, key}] from a Trivy JSON report; None if
    unreadable."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    out, seen = [], set()
    for res in data.get("Results") or []:
        target = str((res or {}).get("Target") or "?")
        for v in (res or {}).get("Vulnerabilities") or []:
            vid = str(v.get("VulnerabilityID") or "?")
            pkg = str(v.get("PkgName") or "?")
            key = f"trivy:{vid}:{pkg}:{target}"
            if key in seen:
                continue
            seen.add(key)
            sev = str(v.get("Severity") or "UNKNOWN").lower()
            out.append({"id": vid, "pkg": pkg, "installed": str(v.get("InstalledVersion") or ""),
                        "fixed": str(v.get("FixedVersion") or ""),
                        "severity": sev if sev in SEVERITIES else "unknown",
                        "title": str(v.get("Title") or "").strip()[:160], "target": target, "key": key})
    return out


def write_report(ctx, items, rest, threshold, unfixed):
    lines = ["# Trivy report (dependencies)", "",
             f"Threshold: `{threshold}`; only fixable vulnerabilities are items: {'yes' if unfixed else 'no'}. "
             f"{len(items)} item(s), {len(rest)} other vulnerability(ies).", "", f"JSON: `{JSON_NAME}`", ""]
    for title, rows in (("Items", items), ("Other vulnerabilities (not items)", rest)):
        lines += [f"## {title}", ""]
        if not rows:
            lines += ["None.", ""]
            continue
        lines += ["| severity | id | package | installed | fixed in | lock file |", "|---|---|---|---|---|---|"]
        for v in rows:
            lines.append(f"| {v['severity']} | `{v['id']}` | `{v['pkg']}` | {v['installed']} | "
                         f"{v['fixed'] or '—'} | `{v['target']}` |")
        lines.append("")
    ctx.out(REPORT_NAME).write_text("\n".join(lines), encoding="utf-8")


def main():
    ctx = ap.context()
    s = ctx.settings()
    threshold = str(s.get("threshold") or "high").strip().lower()
    if threshold not in SEVERITIES:
        ctx.finish(ap.FAIL_FATAL, f"invalid threshold `{threshold}`",
                   instructions=f"Set threshold to one of {', '.join(SEVERITIES)} with {setup_hint(ctx)}.")
    limit = SEVERITIES.index(threshold)
    unfixed = flag(s.get("ignore_unfixed", True))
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

    report = ctx.out(JSON_NAME)
    if report.exists():
        report.unlink()
    if custom:
        env = dict(os.environ, AS_TRIVY_REPORT=str(report.resolve()))
        cmd, shell = custom, True
    else:
        name, path = find_runtime(s.get("runtime"))
        if not name:
            no_runtime(ctx, s)
        root = ctx.project_root.resolve()
        out_rel = Path(ctx.out_dir_rel).as_posix().strip("/")
        cmd = [path, "run", "--rm", "-v", f"{root.as_posix()}:/src:z", "-w", "/src"]
        volume = str(s.get("cache_volume") or "").strip()
        if volume:
            cmd += ["-v", f"{volume}:/root/.cache/trivy"]
        if name == "docker" and hasattr(os, "getuid") and not volume:
            cmd += ["-u", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp"]
        cmd += [str(s.get("image") or "docker.io/aquasec/trivy"), "fs", "--scanners", "vuln",
                "--format", "json", "--output", f"/src/{out_rel}/{JSON_NAME}", "--quiet"]
        for d in as_list(s.get("skip_dirs")):
            cmd += ["--skip-dirs", d]
        cmd += ["/src"]
        env, shell = dict(os.environ), False
    try:
        proc = subprocess.run(cmd, shell=shell, cwd=str(ctx.project_root), env=env, capture_output=True,
                              text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
        output, code = (proc.stdout or "") + (proc.stderr or ""), proc.returncode
    except OSError as e:
        output, code = str(e), -1
    ctx.out(LOG_NAME).write_text(output, encoding="utf-8")
    found = vulnerabilities(report) if report.is_file() else None
    if found is None:
        ctx.finish(ap.FAIL_FATAL, f"the Trivy scan produced no readable report (exit code {code})",
                   reports=[LOG_NAME],
                   instructions=(f"See {LOG_NAME} in this folder for the scanner output:\n{tail(output, 10)}\n"
                                 f"Check the image, the network (Trivy downloads its vulnerability database) and "
                                 f"the container runtime, or adjust the settings with {setup_hint(ctx)}."))
    items = [v for v in found if SEVERITIES.index(v["severity"]) >= limit and (v["fixed"] or not unfixed)]
    rest = [v for v in found if v not in items]
    write_report(ctx, items, rest, threshold, unfixed)
    reports = [REPORT_NAME, JSON_NAME]
    if not items:
        ctx.finish(ap.PASS, f"no fixable dependency vulnerability at or above `{threshold}` "
                            f"({len(rest)} other, see the report)", reports=reports)
    answer = [{"id": v["key"],
               "text": f"{v['id']} ({v['severity']}) in {v['pkg']} {v['installed']} ({v['target']})"
                       + (f", fixed in {v['fixed']}" if v["fixed"] else ", no fixed version yet")
                       + (f": {v['title']}" if v["title"] else "")}
              for v in items]
    ctx.finish(ap.FAIL_FIXABLE, f"{len(items)} dependency vulnerability(ies) at or above `{threshold}`",
               items=answer, reports=reports,
               instructions=("Upgrade each package to (at least) the version in `fixed in`, through the project's "
                             "package manager, so the lock file changes too; check that the build and the tests "
                             "stay green. Do not pin an older version, skip a lock file or raise the threshold to "
                             f"silence an item. The full list is in {REPORT_NAME}."))


if __name__ == "__main__":
    try:
        main()
    except ap.PluginInputError as e:
        print(f"trivy-fs: {e}", file=sys.stderr)
        sys.exit(2)
