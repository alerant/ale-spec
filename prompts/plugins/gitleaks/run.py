#!/usr/bin/env python3
"""gitleaks — a secret scan with Gitleaks, in a container.

Two scans: the working tree (`gitleaks dir`) and the commits of the cycle (`gitleaks git` over
`cycle.base_commit..cycle.head_commit`). Of the working tree only the files git tracks or could track
count (`git ls-files --cached --others --exclude-standard`): a gitignored file — the project's own
`.alespec-secrets/`, for example — is where a secret belongs, not a finding. A secret that reached a commit is compromised even if a
later commit removes it: it stays in the history.

Settings (`plugin_settings`, defaults in plugin.json):
  runtime       "auto" (podman, then docker) | "podman" | "docker"
  image         the Gitleaks image (default docker.io/zricethezav/gitleaks)
  config        optional: the path of a `.gitleaks.toml` in the project (rules, allowlist); empty =
                Gitleaks' own default (it also picks up a `.gitleaks.toml` in the project root)
  scan_commits  true (default): the commits of the cycle are scanned too; false: the working tree only
  command       optional: a shell command that replaces the container scans (a local gitleaks, a
                wrapper script); it runs in the project root and must write the Gitleaks JSON report
                to the path in AS_GITLEAKS_REPORT (AS_GITLEAKS_LOG_OPTS holds the commit range)

Answer: PASS (no finding) · FAIL_FIXABLE (one item per finding: remove the secret and rotate it) ·
FAIL_FATAL (no container runtime, the scan did not produce a readable report, invalid settings).

Stable id: `gitleaks:<rule>:<file>:<fingerprint>` — the fingerprint is the first 12 hex digits of the
sha1 of the secret itself (never the secret), so it does not depend on the line or on the commit;
the same secret found in the working tree and in a commit is one item. The secret never appears in
the answer or in the output folder: Gitleaks writes its raw report into a temporary folder outside
the project, and only a copy without the secret (`Secret`, `Match` and `Line` removed) is kept.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import alespec_plugin as ap

RUNTIMES = ("podman", "docker")
DIR_NAME = "gitleaks-dir.json"
GIT_NAME = "gitleaks-git.json"
REPORT_NAME = "gitleaks-report.md"
LOG_NAME = "gitleaks-output.log"


def flag(value):
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ("1", "true", "yes", "on")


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
    return f"./alespec plugin update {ctx.instance}" if ctx.instance else "./alespec plugin setup gitleaks"


def no_runtime(ctx, s):
    ctx.finish(ap.FAIL_FATAL, "no container runtime found (podman or docker) for the Gitleaks scan",
               instructions=("Install podman or docker and make sure it is on PATH (runtime setting: "
                             f"{s.get('runtime') or 'auto'}), or set `command` to a local gitleaks call with "
                             f"{setup_hint(ctx)}. Then run the check again."))


def tail(text, n=20):
    return "\n".join((text or "").strip().splitlines()[-n:])


def findings(path):
    """[{rule, file, line, commit, id, description}] from a Gitleaks JSON report; None if unreadable."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8") or "[]")
    except (OSError, ValueError):
        return None
    if not isinstance(data, list):
        return None
    out = []
    for f in data:
        if not isinstance(f, dict):
            continue
        rule = str(f.get("RuleID") or "?")
        file = str(f.get("File") or "?")
        if file.startswith("/src/"):
            file = file[len("/src/"):]
        secret = str(f.get("Secret") or f.get("Match") or "")
        fp = hashlib.sha1(secret.encode("utf-8")).hexdigest()[:12] if secret else \
            hashlib.sha1(f"{rule}:{file}".encode("utf-8")).hexdigest()[:12]
        out.append({"rule": rule, "file": file, "line": f.get("StartLine") or "?",
                    "commit": str(f.get("Commit") or "")[:10],
                    "description": str(f.get("Description") or "").strip()[:160],
                    "id": f"gitleaks:{rule}:{file}:{fp}"})
    return out


def committable(root):
    """The files git tracks or could track (not ignored); None if git cannot tell."""
    try:
        proc = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                              cwd=str(root), capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    return {p for p in proc.stdout.decode("utf-8", errors="replace").split("\0") if p}


def merge(found):
    """One entry per id; the places where the same secret was found are collected."""
    by_id = {}
    for f in found:
        e = by_id.setdefault(f["id"], dict(f, places=[]))
        place = f"{f['file']}:{f['line']}" + (f" (commit {f['commit']})" if f["commit"] else " (working tree)")
        if place not in e["places"]:
            e["places"].append(place)
    return list(by_id.values())


def write_report(ctx, items, scanned):
    lines = ["# Gitleaks report", "", f"Scanned: {', '.join(scanned)}.", "",
             f"{len(items)} secret(s) found. The secret values are not repeated here.", ""]
    if items:
        lines += ["| rule | where | description |", "|---|---|---|"]
        for f in items:
            lines.append(f"| `{f['rule']}` | {'<br>'.join(f'`{p}`' for p in f['places'])} | "
                         f"{f['description'].replace('|', chr(92) + '|')} |")
        lines.append("")
    ctx.out(REPORT_NAME).write_text("\n".join(lines), encoding="utf-8")


def sanitize(raw, dest):
    """The report without the secret values, into the output folder."""
    try:
        data = json.loads(Path(raw).read_text(encoding="utf-8") or "[]")
    except (OSError, ValueError):
        return
    clean = [{k: v for k, v in f.items() if k not in ("Secret", "Match", "Line")} for f in data
             if isinstance(f, dict)] if isinstance(data, list) else []
    Path(dest).write_text(json.dumps(clean, indent=2) + "\n", encoding="utf-8")


def container_cmd(ctx, s, runtime, mode, raw_dir, report, log_opts):
    name, path = runtime
    root = ctx.project_root.resolve()
    cmd = [path, "run", "--rm", "-v", f"{root.as_posix()}:/src:z", "-v", f"{Path(raw_dir).as_posix()}:/out:z",
           "-w", "/src",
           "-e", "GIT_CONFIG_COUNT=1", "-e", "GIT_CONFIG_KEY_0=safe.directory", "-e", "GIT_CONFIG_VALUE_0=*"]
    if name == "docker" and hasattr(os, "getuid"):
        cmd += ["-u", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp"]
    cmd += [str(s.get("image") or "docker.io/zricethezav/gitleaks"), mode]
    if mode == "git":
        cmd += ["--log-opts", log_opts]
    config = str(s.get("config") or "").strip()
    if config:
        cmd += ["--config", f"/src/{config.lstrip('./')}"]
    cmd += ["--report-format", "json", "--report-path", f"/out/{report}", "--exit-code", "0",
            "--no-banner", "/src"]
    return cmd


def run(cmd, ctx, env=None, shell=False):
    try:
        proc = subprocess.run(cmd, shell=shell, cwd=str(ctx.project_root), env=env or dict(os.environ),
                              capture_output=True, text=True, encoding="utf-8", errors="replace",
                              stdin=subprocess.DEVNULL)
        return proc.returncode, (proc.stdout or "") + (proc.stderr or "")
    except OSError as e:
        return -1, str(e)


def main():
    ctx = ap.context()
    s = ctx.settings()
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

    cycle = ctx.cycle or {}
    base, head = cycle.get("base_commit"), cycle.get("head_commit")
    log_opts = f"{base}..{head}" if base and head and base != head else ""
    scans = [("dir", DIR_NAME, "the working tree")]
    if flag(s.get("scan_commits", True)) and log_opts:
        scans.append(("git", GIT_NAME, f"the commits {base[:10]}..{head[:10]}"))
    runtime = None if custom else find_runtime(s.get("runtime"))
    if not custom and not runtime[0]:
        no_runtime(ctx, s)
    found, logs, scanned = [], [], []
    raw_dir = Path(tempfile.mkdtemp(prefix="alespec-gitleaks-"))
    try:
        for mode, report, label in scans:
            raw = raw_dir / report
            if custom:
                env = dict(os.environ, AS_GITLEAKS_REPORT=str(raw), AS_GITLEAKS_MODE=mode,
                           AS_GITLEAKS_LOG_OPTS=log_opts if mode == "git" else "")
                code, output = run(custom, ctx, env=env, shell=True)
            else:
                code, output = run(container_cmd(ctx, s, runtime, mode, raw_dir, report, log_opts), ctx)
            logs.append(f"$ gitleaks {mode}\n{output}\n[exit code {code}]")
            part = findings(raw) if raw.is_file() else None
            if part is not None:
                sanitize(raw, ctx.out(report))
            scanned.append(label)
            if part is None:
                break
            if mode == "dir":
                allowed = committable(ctx.project_root)
                if allowed is not None:
                    part = [f for f in part if f["file"] in allowed]
            found += part
    finally:
        shutil.rmtree(raw_dir, ignore_errors=True)
    if part is None:
        ctx.out(LOG_NAME).write_text("\n".join(logs), encoding="utf-8")
        ctx.finish(ap.FAIL_FATAL, f"the Gitleaks scan of {label} produced no readable report (exit code {code})",
                   reports=[LOG_NAME],
                   instructions=(f"See {LOG_NAME} in this folder for the scanner output:\n{tail(output, 10)}\n"
                                 f"Check the image, the config file and the container runtime, or adjust the "
                                 f"settings with {setup_hint(ctx)}."))
    ctx.out(LOG_NAME).write_text("\n".join(logs), encoding="utf-8")
    items = merge(found)
    write_report(ctx, items, scanned)
    reports = [REPORT_NAME]
    if not items:
        ctx.finish(ap.PASS, f"no secret found ({', '.join(scanned)})", reports=reports)
    answer = [{"id": f["id"],
               "text": f"{f['rule']} secret at {', '.join(f['places'][:5])}"
                       + (f": {f['description']}" if f["description"] else "")}
              for f in items]
    ctx.finish(ap.FAIL_FIXABLE, f"{len(items)} secret(s) found by Gitleaks", items=answer, reports=reports,
               instructions=("Every item is a real secret until proven otherwise. Remove it from the code AND "
                             "rotate it (revoke the old value, issue a new one): a secret that reached a commit "
                             "stays in the history and is compromised. Put the new value into .alespec-secrets/ "
                             "or the platform's secret store, never into the code. If the item is a commit of "
                             "this cycle, the secret must also leave the cycle's history (rewrite the cycle "
                             "branch before the merge) - otherwise the item stays. Do not add allowlist entries "
                             f"to silence a finding. The list is in {REPORT_NAME}."))


if __name__ == "__main__":
    try:
        main()
    except ap.PluginInputError as e:
        print(f"gitleaks: {e}", file=sys.stderr)
        sys.exit(2)
