#!/usr/bin/env python3
"""command — the general plugin: one command line from the instance settings.

Settings (`plugin_settings`, defaults in plugin.json):
  cmd           the command line, run by the system shell in the project root (required);
                two placeholders: `{out_dir}` = the instance's output folder (relative to the
                project root), `{cycle}` = the cycle id from the input (`cycle-NN`; empty
                outside a cycle, e.g. in a small change)
  teardown_cmd  optional: the command line for `action: teardown` (empty: nothing to tear down)
  cwd           optional: the working directory relative to the project root (empty: the root) — one
                instance per module (`frontend`, `backend`); `{out_dir}` is then an absolute path
                A `cmd` of `planned — <command>` is a build not built yet (the first cycle builds it):
                `check` passes with that note, a run is FAIL_FATAL until the cycle rewrites `cmd`.
  skip_in_ci    true: SKIPPED on a CI runner (CI=true or AS_CI_RUN=1)
  only_in_ci    true: SKIPPED outside CI

Answer: exit code 0 -> PASS; any other exit code -> FAIL_FIXABLE with one item and the full
output in `command-output.log`; no `cmd` -> FAIL_FATAL (`./alespec plugin update <instance>`).
`action: check`: `cmd` is set and its program is found (on PATH, or as a path) -> PASS.

Stable id: `cmd:<instance>:<8 hex of the command line's sha1>` — it depends on the instance
and the command as configured (before the placeholders are filled in), never on the output, so the same failing command keeps its id in every round.
Two instances of this plugin (e.g. 03-lint and 04-typecheck) are independent: each has its own
config, out_dir, id and report.
"""

import hashlib
import re
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import alespec_plugin as ap

LOG_NAME = "command-output.log"
TAIL_LINES = 30
# shell words that are not programs on PATH
BUILTINS = {"cd", "exit", "true", "false", "test", "[", "echo", "export", "set", "source", ".",
            "exec", "eval", "if", "for", "while", "case", "{", "(", "!", "call", "dir", "type"}


def setup_hint(ctx):
    return f"./alespec plugin update {ctx.instance}" if ctx.instance else "./alespec plugin setup command"


def flag(value):
    if isinstance(value, bool):
        return value
    return str(value or "").strip().lower() in ("1", "true", "yes", "on")


def program(cmd):
    """The command line's program (the first word after `NAME=value` assignments), or None."""
    try:
        words = shlex.split(cmd, posix=os.name != "nt")
    except ValueError:
        words = cmd.split()
    for w in words:
        if "=" in w and not w.startswith(("=", "/", ".")) and w.split("=", 1)[0].isidentifier():
            continue
        return w
    return None


def program_found(ctx, prog):
    if prog in BUILTINS:
        return True
    if "/" in prog or "\\" in prog:
        p = Path(prog)
        return (p if p.is_absolute() else ctx.project_root / p).exists()
    return shutil.which(prog) is not None


def workdir(ctx):
    """The instance's working directory: `<project root>/<cwd>`, or the project root."""
    sub = str(ctx.settings().get("cwd") or "").strip().strip("/")
    return Path(ctx.project_root) / sub if sub else Path(ctx.project_root)


def run_line(ctx, cmd):
    """(exit code, output) — the command line in its working directory, stdout and stderr together."""
    try:
        proc = subprocess.run(cmd, shell=True, cwd=str(workdir(ctx)), stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                              stdin=subprocess.DEVNULL)
        return proc.returncode, proc.stdout or ""
    except OSError as e:
        return -1, str(e)


def expand(ctx, cmd):
    """The two placeholders of the command line: `{out_dir}` and `{cycle}`."""
    out_dir = ctx.out_dir_rel or "."
    if workdir(ctx) != Path(ctx.project_root):
        out_dir = str((Path(ctx.project_root) / out_dir).resolve())
    return (cmd.replace("{out_dir}", out_dir)
               .replace("{cycle}", str((ctx.cycle or {}).get("id") or "")))


def item_id(ctx, cmd):
    return f"cmd:{ctx.instance or 'command'}:{hashlib.sha1(cmd.encode('utf-8')).hexdigest()[:8]}"


def main():
    ctx = ap.context()
    s = ctx.settings()
    key = "teardown_cmd" if ctx.action == "teardown" else "cmd"
    cmd = str(s.get(key) or "").strip()

    if ctx.action == "teardown" and not cmd:
        ctx.finish(ap.PASS, "nothing to tear down")
    if not cmd:
        ctx.finish(ap.FAIL_FATAL, "the instance has no command line (`cmd`)",
                   instructions=f"Set the command line (`cmd`) with {setup_hint(ctx)}.")

    planned = re.match(r"^`?planned`?\s*(?:[—–-]+\s*(.*))?$", cmd, re.IGNORECASE)
    if planned:
        if ctx.action == "check":
            ctx.finish(ap.PASS, f"planned — the first cycle builds it: {planned.group(1) or '—'}")
        ctx.finish(ap.FAIL_FATAL, "the command line is planned: the build does not exist yet",
                   instructions=("The cycle that builds the build system rewrites `cmd` to the real command "
                                 f"({setup_hint(ctx)})."))
    if workdir(ctx) != Path(ctx.project_root) and not workdir(ctx).is_dir():
        ctx.finish(ap.FAIL_FATAL, f"the working directory `{s.get('cwd')}` does not exist",
                   instructions=f"Fix `cwd` with {setup_hint(ctx)}.")

    if ctx.action == "check":
        prog = program(cmd)
        if not prog or not program_found(ctx, prog):
            ctx.finish(ap.FAIL_FATAL, f"the program `{prog or cmd}` of the command line was not found",
                       instructions=(f"Install `{prog}` or put it on PATH, or change the command line "
                                     f"with {setup_hint(ctx)}."))
        ctx.finish(ap.PASS, f"command line set, `{prog}` found")

    raw, cmd = cmd, expand(ctx, cmd)
    if flag(s.get("skip_in_ci")) and ap.in_ci():
        ctx.finish(ap.SKIPPED, "skipped in CI (skip_in_ci)")
    if flag(s.get("only_in_ci")) and not ap.in_ci():
        ctx.finish(ap.SKIPPED, "runs only in CI (only_in_ci)")

    code, output = run_line(ctx, cmd)
    ctx.out(LOG_NAME).write_text(f"$ {cmd}\n{output}\n[exit code {code}]\n", encoding="utf-8")
    if code == 0:
        ctx.finish(ap.PASS, "command succeeded", reports=[LOG_NAME])
    tail = "\n".join(output.rstrip().splitlines()[-TAIL_LINES:])
    text = f"`{cmd}` exited with code {code}." + (f" Last lines of the output:\n{tail}" if tail else "")
    ctx.finish(ap.FAIL_FIXABLE, f"command failed with exit code {code}",
               items=[{"id": item_id(ctx, raw), "text": text}], reports=[LOG_NAME],
               instructions=(f"The full output is in {LOG_NAME}. Fix the code so that `{cmd}` exits "
                             "with 0; do not change the command, its configuration or the checks it runs."))


if __name__ == "__main__":
    try:
        main()
    except ap.PluginInputError as e:
        print(f"command: {e}", file=sys.stderr)
        sys.exit(2)
