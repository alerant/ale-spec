"""T0/scripts — the `gitleaks` factory plugin, without a token (the pattern: `tests/lib/t0plugins_factory.py`).

The container comes from a fake `podman` (at the front of `PATH`): from the `-v <host>:<container>` mounts and the
output switch (`--report-path`, `--output`, `-J`) it works out where the tool would write, and copies the
`FAKE_OUT_<MODE>` file there (the mode is the command's `dir` / `git` / `fs` word, otherwise `DEFAULT`).
The `trivy-fs` and `zap` cases use the same runtime.
"""

import json
import os
import sys

from .t0scripts import ROOT, done, expect, git
from .t0plugins import ROUND, _instance, _project, _result, _run

PLUGINS = ROOT / "prompts" / "plugins"
PY = sys.executable

FAKE_RUNTIME = r'''#!{py}
"""Fake podman / docker: copies the FAKE_OUT_<MODE> content into the requested output file."""
import os, sys, shutil
args = sys.argv[1:]
with open(os.environ["FAKE_LOG"], "a", encoding="utf-8") as fh:
    fh.write(" ".join(args) + "\n")
mounts, workdir = {}, "/"
for i, a in enumerate(args):
    if a == "-v":
        host, _, rest = args[i + 1].partition(":")
        mounts[rest.split(":")[0]] = host
    if a == "-w":
        workdir = args[i + 1]
out = None
for flag in ("--report-path", "--output", "-J"):
    if flag in args:
        out = args[args.index(flag) + 1]
if out and not out.startswith("/"):
    out = workdir.rstrip("/") + "/" + out
mode = next((m for m in ("dir", "git", "fs") if m in args), "DEFAULT").upper()
src = os.environ.get("FAKE_OUT_" + mode) or os.environ.get("FAKE_OUT_DEFAULT")
if out and src and os.path.isfile(src):
    best = max((c for c in mounts if out.startswith(c.rstrip("/") + "/")), key=len, default=None)
    if best is not None:
        dest = os.path.join(mounts[best], out[len(best.rstrip("/")) + 1:])
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(src, dest)
print(os.environ.get("FAKE_STDOUT", "fake scan done"))
sys.exit(int(os.environ.get("FAKE_RC", "0")))
'''


def fakebin(ctx, name="fakebin"):
    d = ctx.workdir / name
    d.mkdir(parents=True, exist_ok=True)
    p = d / "podman"
    p.write_text(FAKE_RUNTIME.replace("{py}", PY), encoding="utf-8")
    p.chmod(0o755)
    return d


def fake_env(ctx, fake, **outs):
    env = {"PATH": f"{fake}{os.pathsep}{os.environ.get('PATH', '')}", "FAKE_LOG": str(ctx.workdir / "runtime.log")}
    for key, path in outs.items():
        env[f"FAKE_OUT_{key.upper()}"] = str(path)
    return env


def no_runtime_env(ctx):
    empty = ctx.workdir / "emptybin"
    empty.mkdir(exist_ok=True)
    return {"PATH": str(empty)}


def run_point(ctx, root, point, n, env, round_dir=None):
    rd = round_dir or ROUND.replace("round-01", f"round-{n:02d}")
    (root / rd).mkdir(parents=True, exist_ok=True)
    return _run(ctx, root, PLUGINS, "--point", point, "--round-dir", rd, env=env), rd


def shape(ctx, name, problems):
    """`plugin_loader.py validate` and `selftest`."""
    r = _run(ctx, ctx.workdir, PLUGINS, "validate", str(PLUGINS / name), script="plugin_loader.py")
    expect(r, 0, f"`{name}` (command,", problems=problems, label=f"validate {name}")
    r = _run(ctx, ctx.workdir, PLUGINS, "selftest", str(PLUGINS / name), script="plugin_loader.py")
    expect(r, 0, problems=problems, label=f"selftest {name}")


def _leak(rule, file, secret, line, commit=""):
    return {"RuleID": rule, "Description": f"{rule} detected", "File": file, "StartLine": line,
            "Secret": secret, "Match": f"token = {secret}", "Line": f"token = {secret}", "Commit": commit,
            "Fingerprint": f"{commit}:{file}:{rule}:{line}"}


def _gitleaks(ctx):
    """E9 — `gitleaks`: `validate` and `selftest` are green; both the working tree and the cycle's commits are
    scanned (two scans, the commit range is the cycle's base and head commit); the same secret in the
    working tree and in a commit is one item, a hit in a gitignored file (`.alespec-secrets/`) is no item, with the same `id` after the line moves
    (`gitleaks:<rule>:<file>:<fingerprint>`), two different secrets are two items; the secret's value
    is neither in the response nor in the output folder; clean → `PASS`; without a runtime
    `FAIL_FATAL` (`check` too); unreadable report → `FAIL_FATAL`."""
    problems = []
    shape(ctx, "gitleaks", problems)
    root, _ = _project(ctx)
    fake = fakebin(ctx)
    secret_a, secret_b = "ghp_t0SecretValueAAAA1111", "AKIAT0SECRETBBBB2222"
    dir_json, git_json = ctx.workdir / "dir.json", ctx.workdir / "git.json"
    env = fake_env(ctx, fake, dir=dir_json, git=git_json)
    _instance(root, "03-gitleaks", "gitleaks", run=[("validate_scan", 25)])
    (root / "conf.py").write_text("x = 1\n", encoding="utf-8")
    (root / ".gitignore").write_text(".alespec-secrets/\n", encoding="utf-8")
    (root / ".alespec-secrets").mkdir()
    (root / ".alespec-secrets" / "x.env").write_text("GH=x\n", encoding="utf-8")
    ids = []
    for n, line in ((1, 3), (2, 9)):
        dir_json.write_text(json.dumps([_leak("github-pat", "app.py", secret_a, line),
                                        _leak("aws-access-token", "conf.py", secret_b, 1),
                                        _leak("github-pat", ".alespec-secrets/x.env", "ghp_t0IgnoredCCCC3333", 1)]),
                            encoding="utf-8")
        git_json.write_text(json.dumps([_leak("github-pat", "app.py", secret_a, line + 1, commit="abcdef1234567")]),
                            encoding="utf-8")
        r, rd = run_point(ctx, root, "validate_scan", n, env)
        expect(r, 1, "03-gitleaks (gitleaks, command): FAIL_FIXABLE", "rotate", problems=problems, label=f"round {n}")
        out = root / rd / "plugins/validate_scan/03-gitleaks"
        try:
            res = _result(root, f"{rd}/plugins/validate_scan/03-gitleaks/result.json")
            ids.append(sorted(it["id"] for it in res.get("items", [])))
        except (OSError, ValueError) as e:
            problems.append(f"round {n}: the response is not readable: {e}")
        text = r.stdout + r.stderr + "".join(p.read_text(encoding="utf-8", errors="replace")
                                             for p in out.rglob("*") if p.is_file())
        if secret_a in text or secret_b in text:
            problems.append(f"round {n}: the secret's value is in the response or in the output folder")
    if len(ids) == 2 and (len(ids[0]) != 2 or ids[0] != ids[1]
                          or not all(i.startswith(("gitleaks:github-pat:app.py:", "gitleaks:aws-access-token:conf.py:"))
                                     for i in ids[0])):
        problems.append(f"the items: not two items, or the id is not stable when the line moves: {ids}")
    log = (ctx.workdir / "runtime.log").read_text(encoding="utf-8") if (ctx.workdir / "runtime.log").is_file() else ""
    base = git(root, "merge-base", "main", "HEAD").stdout.strip()
    if " dir " not in log or " git " not in log or f"{base}.." not in log:
        problems.append(f"the two scans (working tree and the cycle's commits) did not run: {log[-300:]}")
    # clean
    dir_json.write_text("[]", encoding="utf-8")
    git_json.write_text("[]", encoding="utf-8")
    r, _ = run_point(ctx, root, "validate_scan", 3, env)
    expect(r, 0, "03-gitleaks (gitleaks, command): PASS", problems=problems, label="clean")
    # unreadable report
    dir_json.write_text("{not json", encoding="utf-8")
    r, _ = run_point(ctx, root, "validate_scan", 4, env)
    expect(r, 2, "FAIL_FATAL", "no readable report", problems=problems, label="unreadable report")
    # without a runtime
    r, _ = run_point(ctx, root, "validate_scan", 5, no_runtime_env(ctx))
    expect(r, 2, "03-gitleaks (gitleaks, command): FAIL_FATAL", "Install podman or docker", problems=problems,
           label="no runtime")
    r = _run(ctx, root, PLUGINS, "--check", "03-gitleaks", env=no_runtime_env(ctx))
    expect(r, 2, "FAIL_FATAL", problems=problems, label="check, no runtime")
    r = _run(ctx, root, PLUGINS, "--check", "03-gitleaks", env=env)
    expect(r, 0, "03-gitleaks: PASS", problems=problems, label="check, runtime present")
    return done(ctx, problems)


CASES = [("gitleaks/scan", _gitleaks)]
