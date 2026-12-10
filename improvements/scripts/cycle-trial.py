#!/usr/bin/env python3
"""The cycle trial's helper (`asdev-cycle-trial`, `L38-D28`): a live development cycle of the framework, run with a
chosen agent on the throwaway `alerant/ale-spec-test` repository, from the test LLD (`tests/test-LLD.md`).

Subcommands:

- `reset`     — every branch and tag of the trial repository deleted (its open PRs close with them); the default
                branch, which GitHub does not let delete, force-reset to one empty commit; then checked with
                `GET /repos/<repo>/branches`. Run before the trial and after it (sweeping it back).
- `clone`     — a fresh clone into `--dir`; the test LLD copied to `docs/test-LLD.md`, committed and pushed to `main`.
- `seed`      — the artificial history before a late step: the recorded state of the step before it
                (`tests/cycle-trial/states/<step>/`, the state *after* `<step>`) copied into the trial project and
                committed. A state is recorded by `snapshot` after a live trial; the step's entry gate is the judge.
- `snapshot`  — records the trial project's state after a step (the project's own files, not the framework's).
- `run`       — one `/as-…` command (a step, or a helper of `HELPERS`) with the chosen agent's CLI, non-interactively: the command, the preamble of the
                end-to-end run and the step's answer sheet (`tests/cycle-trial/answers/<step>.<lang>.md`). The start,
                the duration, the exit code, the new commits and the tail of the output go into the trial's protocol
                (`<dir>/../cycle-trial-log.jsonl`, outside the trial repository).
- `merge-pr`  — the trial accepts the cycle's PR: merged on GitHub with the trial token (squash), as a reviewer would,
                before `09c-finish-pr`; the PR's author is the token's owner, so GitHub refuses an approval — none is asked.
- `report`    — the protocol as a Markdown table: which `/as-` command ran with which agent, how long it took, where
                it failed (the User's request, `L38-D28` 6.), and the total.

The token is the `ale-spec-test:` entry of `secrets/gh-api-key` (`asdev-common.md` 5.); it is never printed and
never put on a command line: `git` gets it through `GIT_ASKPASS`, `curl` through a config on standard input.
"""

import argparse
import datetime as dt
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TRIAL = ROOT / "tests" / "cycle-trial"
ANSWERS = TRIAL / "answers"
STATES = Path(os.environ.get("CYCLE_TRIAL_STATES") or TRIAL / "states")  # overridden only by the T0 cases
LLD = ROOT / "tests" / "test-LLD.md"
SECRETS = ROOT / "secrets" / "gh-api-key"
REPO = "alerant/ale-spec-test"
KEY = "ale-spec-test"

# The steps of a cycle trial, in order (the file names of `prompts/skills-<lang>/`).
# The helper commands a trial can run too (`run` only — they are not steps of the cycle, so `seed` and
# `snapshot` do not know them): a priority cycle before the running one, the external review of a draft.
HELPERS = ("add-cycle-before-current", "external-review-create", "external-review-process")
STEPS = ("00-project-setup", "01-add-cycles", "02-write-spec", "03a-write-code-plan", "03b-write-test-plan",
         "04-write-tasks", "05-analyze", "06-implement", "07-validate", "08-doc-sync", "09a-create-pr", "09c-finish-pr")
# What an answer sheet must name (`E28`): the setup's table rows (read from `setup-engine.py`), the cycle-1
# acceptance criteria of the test LLD, its test rows.
REQUIRED = {
    "02-write-spec": ("AC1", "AC2", "AC3", "AC4", "AC5"),
    "03b-write-test-plan": ("M1-1-01", "M1-1-02", "M1-1-03", "M1-1-04", "M1-1-05", "M1-1-06"),
}
# The framework's own files in a trial project — a recorded state leaves them out (the installer writes them).
FRAMEWORK = (".claude/", ".github/", ".cursor/", ".codex/", ".agents/", ".agent/", ".gemini/", ".alespec-env/",
             ".alespec-hooks/", ".alespec-secrets/", ".alespec-tls/", ".alespec-docs/", ".alespec-plugins/",
             ".alespec-issues/", ".alespec-requests/", ".ci/", "alespec", "alespec.cmd", "AGENTS.md", "CLAUDE.md",
             ".gitignore.alespec")
AGENTS = ("claude", "copilot", "codex", "cursor", "agy")
STEP_TIMEOUT = 3600


def shown(path):
    """A path relative to the repository when it is inside it."""
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def die(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


# ── the token ────────────────────────────────────────────────────────────────

def token(key=KEY):
    """The `api-key:` of the `<key>:` entry in `secrets/gh-api-key` (the `gh_token` of `asdev-common.md` 5.)."""
    if not SECRETS.is_file():
        die(f"{SECRETS.relative_to(ROOT)} is missing — the `{key}:` entry holds the trial repository's token")
    inside = False
    for line in SECRETS.read_text(encoding="utf-8").splitlines():
        if line and not line[0].isspace():
            inside = line.split()[0] == f"{key}:"
            continue
        if inside and "api-key:" in line:
            return line.split("api-key:", 1)[1].strip()
    die(f"no `{key}:` entry with an `api-key:` line in {SECRETS.relative_to(ROOT)}")


def git_env(tok):
    """`git` reads the token from `GIT_ASKPASS` (a throwaway script printing an environment variable)."""
    fd, path = tempfile.mkstemp(prefix="ct-askpass-", suffix=".sh")
    with os.fdopen(fd, "w") as f:
        f.write('#!/bin/sh\ncase "$1" in Username*) echo x-access-token ;; *) printf %s "$CT_TOKEN" ;; esac\n')
    os.chmod(path, stat.S_IRWXU)
    env = dict(os.environ, GIT_ASKPASS=path, CT_TOKEN=tok, GIT_TERMINAL_PROMPT="0")
    env.pop("GITHUB_TOKEN", None)
    return env, path


def api(tok, path, method="GET", data=None):
    """A GitHub REST call through `curl`; the header comes on standard input (`-K -`), not on the command line."""
    cfg = f'header = "Authorization: Bearer {tok}"\nheader = "Accept: application/vnd.github+json"\n'
    if data is not None:
        cfg += "data = " + json.dumps(json.dumps(data)) + "\n"
    r = subprocess.run(["curl", "-s", "-X", method, "-w", "\n%{http_code}", "-K", "-",
                        f"https://api.github.com/repos/{REPO}{path}"], input=cfg, capture_output=True, text=True)
    body, _, code = r.stdout.rpartition("\n")
    return int(code or 0), body


# A local remote (a bare repository) instead of GitHub: only for the token-free T0 cases — no token, no API call.
LOCAL_REMOTE = os.environ.get("CYCLE_TRIAL_REMOTE")


def remote(repo=REPO):
    return LOCAL_REMOTE or f"https://github.com/{repo}.git"


def credentials():
    """The `git` environment and the throwaway askpass file (`None` for a local remote)."""
    if LOCAL_REMOTE:
        return dict(os.environ), None, None
    tok = token()
    env, askpass = git_env(tok)
    return env, askpass, tok


# ── reset ────────────────────────────────────────────────────────────────────

def remote_refs(env):
    r = subprocess.run(["git", "ls-remote", "--heads", "--tags", remote()], env=env, capture_output=True, text=True)
    if r.returncode != 0:
        die(f"git ls-remote failed: {r.stderr.strip()[-300:]}")
    return [line.split("\t")[1] for line in r.stdout.splitlines()
            if "\t" in line and not line.endswith("^{}")]


def default_branch(env):
    """The remote's default branch (`HEAD`), or `None` in an empty repository."""
    r = subprocess.run(["git", "ls-remote", "--symref", remote(), "HEAD"], env=env, capture_output=True, text=True)
    for line in r.stdout.splitlines():
        if line.startswith("ref: ") and line.endswith("\tHEAD"):
            return line[5:].split("\t")[0]
    return None


def cmd_reset(args):
    """Back to the starting point. GitHub refuses to delete the default branch (and changing it needs the
    Administration right the token does not have), so after the first trial the starting point is: the default
    branch alone, on one fresh empty commit (`trial repository — reset`); every other branch and tag deleted. In a
    repository that was never pushed to, nothing exists — that is the same starting point."""
    env, askpass, tok = credentials()
    try:
        refs = remote_refs(env)
        main = default_branch(env) if refs else None
        others = [r for r in refs if r != main]
        with tempfile.TemporaryDirectory(prefix="ct-reset-") as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            if others:
                r = subprocess.run(["git", "push", remote(), "--delete", *others], cwd=d, env=env,
                                   capture_output=True, text=True)
                if r.returncode != 0:
                    die(f"deleting the refs failed: {r.stderr.strip()[-300:]}", 1)
            if main:
                ident = {"GIT_AUTHOR_NAME": "cycle-trial", "GIT_AUTHOR_EMAIL": "cycle-trial@example.invalid",
                         "GIT_COMMITTER_NAME": "cycle-trial", "GIT_COMMITTER_EMAIL": "cycle-trial@example.invalid"}
                subprocess.run(["git", "commit", "-q", "--allow-empty", "-m", "trial repository — reset"], cwd=d,
                               env=dict(env, **ident), check=True)
                r = subprocess.run(["git", "push", "-q", "--force", remote(), f"HEAD:{main}"], cwd=d, env=env,
                                   capture_output=True, text=True)
                if r.returncode != 0:
                    die(f"resetting {main} failed: {r.stderr.strip()[-300:]}", 1)
        left = [ref for ref in remote_refs(env) if ref != main]
        if tok:
            code, body = api(tok, "/branches")
            if code != 200:
                die(f"GET /branches: HTTP {code} — the token's rights (Contents: Read and write) or its expiry", 1)
            names = [b.get("name") for b in json.loads(body or "[]")]
            left += [n for n in names if f"refs/heads/{n}" != main]
        if left:
            print(f"BLOCKED: {remote()} still has refs: {', '.join(left)}")
            sys.exit(1)
        kept = f"; {main.rsplit('/', 1)[-1]} on one empty commit" if main else "; branches → []"
        print(f"OK: {remote()} is reset ({len(others)} refs deleted{kept})")
    finally:
        if askpass:
            os.unlink(askpass)


# ── clone ────────────────────────────────────────────────────────────────────

def git(cwd, *a, env=None, check=True):
    return subprocess.run(["git", *a], cwd=cwd, env=env, capture_output=True, text=True, check=check)


def cmd_clone(args):
    dest = Path(args.dir).resolve()
    if dest.exists() and any(dest.iterdir()):
        die(f"{dest} is not empty")
    env, askpass, _ = credentials()
    try:
        r = subprocess.run(["git", "clone", "-q", remote(), str(dest)], env=env, capture_output=True, text=True)
        if r.returncode != 0:
            die(f"git clone failed: {r.stderr.strip()[-300:]}", 1)
        git(dest, "checkout", "-q", "-B", "main")
        (dest / "docs").mkdir(exist_ok=True)
        shutil.copy2(LLD, dest / "docs" / "test-LLD.md")
        git(dest, "add", "docs/test-LLD.md")
        git(dest, "commit", "-q", "-m", "docs: the M1 order-service LLD (test input)")
        r = git(dest, "push", "-q", "-u", "origin", "main", env=env, check=False)
        if r.returncode != 0:
            die(f"git push failed: {r.stderr.strip()[-300:]}", 1)
        print(f"OK: {dest} — docs/test-LLD.md on `main`, pushed")
    finally:
        if askpass:
            os.unlink(askpass)


# ── seed / snapshot ──────────────────────────────────────────────────────────

def previous(step):
    if step not in STEPS:
        die(f"unknown step: {step} (one of: {', '.join(STEPS)})")
    i = STEPS.index(step)
    return STEPS[i - 1] if i else None


def own_files(project):
    """The trial project's own files: tracked and untracked (not ignored), without the framework's."""
    r = git(project, "ls-files", "--cached", "--others", "--exclude-standard")
    return [p for p in r.stdout.splitlines() if p and not p.startswith(FRAMEWORK)]


def cmd_snapshot(args):
    project, step = Path(args.dir).resolve(), args.step
    previous(step)
    dest = STATES / step
    if dest.exists():
        shutil.rmtree(dest)
    files = own_files(project)
    for rel in files:
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(project / rel, target)
    print(f"OK: the state after {step} recorded — {len(files)} files in {shown(dest)}")


def seed(project, step):
    """Copies the state after the step before `step` into `project`; returns the number of files."""
    before = previous(step)
    if before is None:
        return 0
    src = STATES / before
    if not src.is_dir():
        die(f"no recorded state after {before} ({shown(src)}) — record it with "
            f"`cycle-trial.py snapshot <dir> {before}` in a live trial that ran up to it", 1)
    n = 0
    for f in sorted(p for p in src.rglob("*") if p.is_file()):
        target = project / f.relative_to(src)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, target)
        n += 1
    return n


def cmd_seed(args):
    project = Path(args.dir).resolve()
    n = seed(project, args.until)
    if n:
        git(project, "add", "-A")
        git(project, "commit", "-q", "-m", f"cycle-trial: the state before {args.until} (seeded)")
    print(f"OK: {n} files seeded — the next step is {args.until}")


# ── run / report ─────────────────────────────────────────────────────────────

def command_name(step, lang):
    sys.path.insert(0, str(ROOT / "tests"))
    from lib import deps  # the skill's `/as-…` name, as the end-to-end run reads it
    return deps.skills()[step].name


def prompt(step, lang, args="", sheet_name=None):
    sys.path.insert(0, str(ROOT / "tests"))
    from lib.e2e import PREAMBLE
    sheet = ANSWERS / f"{sheet_name or step}.{lang}.md"
    if not sheet.is_file():
        die(f"no answer sheet: {sheet.relative_to(ROOT)}")
    head = f"/{command_name(step, lang)}" + (f" {args}" if args else "")
    return "\n\n".join((head, PREAMBLE[lang], sheet.read_text(encoding="utf-8").strip()))


def agent_argv(agent, text, model=None):
    """The launch line of each agent — the product's CI table (`prompts/ci/ci-run-skill.sh`, `ci_agent_command`)."""
    m = ["--model", model] if model else []
    return {
        "claude": ["claude", "-p", text, "--permission-mode", "acceptEdits", *(m or ["--model", "sonnet"])],
        "copilot": ["copilot", "-p", text, "--allow-all-tools", *m],
        "codex": ["codex", "exec", *m, text],
        "cursor": ["cursor-agent", "-p", text, "--force", *m],
        "agy": ["agy", "-p", text, "--output-format", "stream-json", *m],
    }[agent]


def gh_config(project, tok):
    """A `gh` configuration of the trial project's own (`GH_CONFIG_DIR`, next to the clone): the agent's `gh` calls
    (`gh auth status`, `gh pr create`) run with the trial token, while the agent's own login stays untouched."""
    d = project.parent / "gh-config"
    d.mkdir(mode=0o700, exist_ok=True)
    hosts = d / "hosts.yml"
    hosts.write_text(f"github.com:\n    oauth_token: {tok}\n    git_protocol: https\n    user: x-access-token\n",
                     encoding="utf-8")
    os.chmod(hosts, 0o600)
    return d


def log_path(project):
    return project.parent / "cycle-trial-log.jsonl"


def open_failures(project, since):
    """The `failed-validation-NN.md` files the step wrote with an open status: the validation stopped, even if the
    phase committed and exited 0 (a live trial: `07` closed with `exit 0` and a commit, and `08` refused it)."""
    r = git(project, "diff", "--name-only", f"{since}..HEAD", check=False) if since else None
    names = [n for n in (r.stdout.splitlines() if r else []) if "/failed-validation-" in n and n.endswith(".md")]
    out = []
    for n in names:
        f = project / n
        if f.is_file() and re.search(r"(?m)^\*\*(Status|Státusz):\*\*\s*(Open|Nyitott)", f.read_text(encoding="utf-8")):
            out.append(n)
    return out


def cmd_run(args):
    project = Path(args.dir).resolve()
    text = prompt(args.step, args.lang, args.args or "", args.sheet)
    head = git(project, "rev-parse", "HEAD", check=False).stdout.strip()
    started = dt.datetime.now(dt.timezone.utc)
    t0 = time.monotonic()
    env = {k: v for k, v in os.environ.items() if k not in ("GITHUB_TOKEN", "GH_TOKEN")}
    if not LOCAL_REMOTE:
        env["GH_CONFIG_DIR"] = str(gh_config(project, token()))
    try:
        r = subprocess.run(agent_argv(args.agent, text, args.model), cwd=project, capture_output=True, text=True,
                           timeout=STEP_TIMEOUT, stdin=subprocess.DEVNULL, env=env)
        code, out = r.returncode, (r.stdout + r.stderr)
    except subprocess.TimeoutExpired as e:
        code, out = "timeout", (e.stdout or "") if isinstance(e.stdout, str) else ""
    except FileNotFoundError:
        die(f"the `{args.agent}` CLI is not installed")
    took = round(time.monotonic() - t0)
    commits = git(project, "log", "--format=%s", f"{head}..HEAD", check=False).stdout.splitlines() if head else []
    error = None
    if code != 0:
        error = f"exit {code}"
    elif not commits and not args.no_commit:
        error = "no commit"
    elif commits and args.no_commit:
        error = f"{len(commits)} commits, none expected"
    else:
        stopped = open_failures(project, head)
        if stopped:
            error = f"stopped: {', '.join(stopped)}"
    entry = {"step": args.step, "command": f"/{command_name(args.step, args.lang)}", "agent": args.agent,
             "lang": args.lang, "started": started.isoformat(timespec="seconds"), "seconds": took,
             "exit": code, "commits": commits, "error": error, "tail": out.strip()[-1500:]}
    with log_path(project).open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"{'OK' if not error else 'FAILED'}: {entry['command']} with {args.agent} — {took} s"
          + (f" — {error}" if error else f" — {len(commits)} commits"))
    sys.exit(0 if not error else 1)


def cmd_merge_pr(args):
    tok = token()
    code, body = api(tok, "/pulls?state=open")
    if code != 200:
        die(f"GET /pulls: HTTP {code}", 1)
    pulls = json.loads(body or "[]")
    if len(pulls) != 1:
        die(f"{len(pulls)} open PRs — the trial expects exactly one", 1)
    n = pulls[0]["number"]
    code, body = api(tok, f"/pulls/{n}/merge", method="PUT", data={"merge_method": "squash"})
    if code != 200:
        die(f"merging PR #{n}: HTTP {code} {body[:200]}", 1)
    entry = {"step": "merge-pr", "command": f"(GitHub) merge PR #{n}", "agent": "—", "lang": "—",
             "started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "seconds": 0, "exit": 0,
             "commits": [f"PR #{n} merged"], "error": None, "tail": ""}
    if args.dir:
        with log_path(Path(args.dir).resolve()).open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"OK: PR #{n} merged (squash)")


def fmt(seconds):
    return f"{seconds // 60} min {seconds % 60:02d} s" if seconds >= 60 else f"{seconds} s"


def report(entries):
    rows = ["| # | Command | Agent | Started (UTC) | Duration | Result |", "|---|---|---|---|---|---|"]
    for i, e in enumerate(entries, 1):
        result = "✔ " + (e["commits"][0] if e["commits"] else "")  # `git log`: the newest first if not e["error"] else f"✘ {e['error']}"
        rows.append(f"| {i} | `{e['command']}` | {e['agent']} | {e['started'][11:19]} | {fmt(e['seconds'])} | "
                    f"{result.replace('|', '/')} |")
    total = sum(e["seconds"] for e in entries)
    failed = [e for e in entries if e["error"]]
    rows.append(f"| | **total** | | | **{fmt(total)}** | {len(entries) - len(failed)} ok, {len(failed)} failed |")
    out = "\n".join(rows)
    for e in failed:
        out += f"\n\n**{e['command']}** ({e['error']}):\n\n```\n{e['tail'][-800:]}\n```"
    return out


def cmd_report(args):
    path = Path(args.log).resolve() if args.log else log_path(Path(args.dir).resolve())
    if not path.is_file():
        die(f"no protocol: {path}")
    entries = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    print(report(entries))


def main():
    ap = argparse.ArgumentParser(description="The cycle trial's helper (asdev-cycle-trial): reset, clone, seed, "
                                             "snapshot, run, report.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("reset", help=f"delete every branch and tag of {REPO}, then check it is empty")
    p = sub.add_parser("clone", help="a fresh clone with docs/test-LLD.md pushed to main")
    p.add_argument("--dir", required=True, help="the clone's folder (empty or missing)")
    p = sub.add_parser("seed", help="the artificial history before a late step")
    p.add_argument("dir", help="the trial project")
    p.add_argument("--until", required=True, choices=STEPS, help="the step that runs next")
    p = sub.add_parser("snapshot", help="record the trial project's state after a step")
    p.add_argument("dir", help="the trial project")
    p.add_argument("step", choices=STEPS, help="the step that has just finished")
    p = sub.add_parser("run", help="one /as- command with the chosen agent, into the protocol")
    p.add_argument("dir", help="the trial project")
    p.add_argument("step", choices=STEPS + HELPERS)
    p.add_argument("--agent", required=True, choices=AGENTS)
    p.add_argument("--lang", default="en", choices=("en", "hu"), help="the prompt language of the installation")
    p.add_argument("--model", help="the agent's model (claude: sonnet by default)")
    p.add_argument("--args", help="the command's arguments (e.g. the cycle for 02)")
    p.add_argument("--no-commit", action="store_true",
                   help="the step must not commit (e.g. a phase that stops for an external review)")
    p.add_argument("--sheet", help="another answer sheet of the step (`<sheet>.<lang>.md`, e.g. 03b-write-test-plan-review)")
    p = sub.add_parser("merge-pr", help="merge the trial's one open PR on GitHub (squash)")
    p.add_argument("--dir", help="the trial project (the merge goes into its protocol)")
    p = sub.add_parser("report", help="the protocol as a Markdown table")
    p.add_argument("--dir", help="the trial project (the protocol is next to it)")
    p.add_argument("--log", help="the protocol file itself")
    args = ap.parse_args()
    {"reset": cmd_reset, "clone": cmd_clone, "seed": cmd_seed, "snapshot": cmd_snapshot, "run": cmd_run,
     "merge-pr": cmd_merge_pr, "report": cmd_report}[args.cmd](args)


if __name__ == "__main__":
    main()
