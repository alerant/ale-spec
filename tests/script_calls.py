#!/usr/bin/env python3
"""A fixed call list of the installed scripts — for checking the language of the output.

In a fresh installation (`claude`, the given language pair, centralized mode for `.ci/`)
every installed script — the hooks of the built-in plugins too — gets a call with a bad
argument and a `--help`; besides these, `cycle-status.py` on the sample project,
`.ci/ci-run-skill.sh --selftest` and `.ci/ci-run-review-merge.sh --local --dry-run`. In the
output the installation path, the timestamp, the date and the commit ID are replaced with
placeholders.

  tests/script_calls.py record  --prompt-lang hu --project-lang hu --out <file>
  tests/script_calls.py compare --prompt-lang hu --project-lang hu --against <file>

`compare` exits with `exit 1` if the output differs (the diff is printed).
"""

import argparse
import difflib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "tests" / "script-calls"
TIMEOUT = 30
BOGUS = "--no-such-option-xyz"


def install(dest, prompt_lang, project_lang):
    subprocess.run(["git", "init", "-q", "-b", "main", str(dest)], check=True)
    shutil.copytree(HERE / f"project-{project_lang}", dest, dirs_exist_ok=True)
    env = dict(os.environ, GIT_AUTHOR_DATE="2026-01-01T00:00:00Z",
               GIT_COMMITTER_DATE="2026-01-01T00:00:00Z")
    subprocess.run(["git", "-C", str(dest), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(dest), "-c", "user.name=t", "-c", "user.email=t@t",
                    "commit", "-q", "-m", "init"], check=True, env=env)
    out = subprocess.run([str(ROOT / "install.sh"), "--platform", "claude",
                          "--prompt-lang", prompt_lang, "--project-lang", project_lang,
                          "--path", str(dest), "--force", "--sdd-mode", "centralized",
                          "--ci-agent", "claude-code"],
                         capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if out.returncode != 0:
        sys.exit(f"the installation failed (rc={out.returncode}):\n{out.stdout}\n{out.stderr}")


def normalise(text, dest):
    text = text.replace(str(dest), "<PROJ>")
    text = text.replace(str(ROOT), "<SRC>")
    text = re.sub(r"/tmp/[A-Za-z0-9_./-]+", "<TMP>", text)
    text = re.sub(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:\d{2})?(\.\d+)?(Z|[+-]\d{2}:?\d{2})?", "<TIME>", text)
    text = re.sub(r"\d{8}T\d{6}Z", "<TIME>", text)
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", "<DATE>", text)
    text = re.sub(r"\b[0-9a-f]{7,40}\b", "<SHA>", text)
    text = re.sub(r"\b\d+(\.\d+)?\s?(ms|s)\b", "<DUR>", text)
    return text


def calls(dest):
    scripts = sorted((dest / ".claude" / "scripts").glob("*.py")) + \
        sorted((dest / ".claude" / "scripts").glob("*.sh")) + \
        sorted((dest / ".claude" / "scripts" / "plugins").glob("*/*/hooks/*.py"))
    out = []
    for s in scripts:
        rel = s.relative_to(dest).as_posix()
        runner = ["python3", rel] if s.suffix == ".py" else ["bash", rel]
        out.append((f"{rel} {BOGUS}", runner + [BOGUS]))
        out.append((f"{rel} --help", runner + ["--help"]))
    out.append(("cycle-status.py specs/cycle-01-hello",
                ["python3", ".claude/scripts/cycle-status.py", "specs/cycle-01-hello"]))
    out.append((".ci/ci-run-skill.sh --selftest", ["bash", ".ci/ci-run-skill.sh", "--selftest"]))
    out.append((".ci/ci-run-review-merge.sh --local --dry-run",
                ["bash", ".ci/ci-run-review-merge.sh", "--local", "--dry-run"]))
    return out


def record(prompt_lang, project_lang):
    tmp = Path(tempfile.mkdtemp(prefix="alespec-calls-"))
    dest = tmp / "proj"
    dest.mkdir()
    try:
        install(dest, prompt_lang, project_lang)
        env = dict(os.environ, NO_COLOR="1", TERM="dumb", LANG="C.UTF-8", LC_ALL="C.UTF-8")
        env.pop("CI", None)
        parts = []
        for label, argv in calls(dest):
            try:
                res = subprocess.run(argv, cwd=dest, capture_output=True, text=True,
                                     stdin=subprocess.DEVNULL, timeout=TIMEOUT, env=env)
                body = f"[rc={res.returncode}]\n--- stdout\n{res.stdout}--- stderr\n{res.stderr}"
            except subprocess.TimeoutExpired:
                body = "[timeout]\n"
            parts.append(f"=== {label}\n{normalise(body, dest)}")
        return "\n".join(parts)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("record", "compare"))
    p.add_argument("--prompt-lang", default="hu")
    p.add_argument("--project-lang", default="hu")
    p.add_argument("--out")
    p.add_argument("--against")
    a = p.parse_args()
    text = record(a.prompt_lang, a.project_lang)
    if a.mode == "record":
        if a.out:
            Path(a.out).write_text(text, encoding="utf-8")
        else:
            sys.stdout.write(text)
        return 0
    ref = Path(a.against).read_text(encoding="utf-8")
    if ref == text:
        print(f"✓ the output matches byte for byte: {a.against}")
        return 0
    sys.stdout.writelines(difflib.unified_diff(ref.splitlines(True), text.splitlines(True),
                                               a.against, "current"))
    return 1


if __name__ == "__main__":
    sys.exit(main())
